"""Bir sayının ön ve son sayfa içeriğini takvimden toplar; toplu üretim yapar.

Kullanım: python araclar/sayi_icerik.py --bas 5 --son 76
"""
import argparse
import csv
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarih import sayi_tarihi  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
IC = KOK / "icerik"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
         "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def takvim() -> dict[int, dict]:
    with open(KOK / "takvim.csv", encoding="utf-8-sig") as fh:
        return {int(r["sayi"]): r for r in csv.DictReader(fh)}


def kisa_tarih(d: date) -> str:
    return f"{d.day} {AYLAR[d.month - 1]} {GUNLER[d.weekday()]}"


def iki_satir(baslik: str) -> list[str]:
    """Uzun başlığı kelime sınırından dengeli iki satıra böl."""
    if len(baslik) <= 18:
        return [baslik]
    k = baslik.split(" ")
    en_iyi = min(range(1, len(k)), key=lambda i: abs(len(" ".join(k[:i])) - len(" ".join(k[i:]))))
    return [" ".join(k[:en_iyi]), " ".join(k[en_iyi:])]


def _hafta(kaynak: str) -> str:
    return re.search(r"hafta-(\d+)", kaynak).group(1)


def on_icerik(no: int, tk: dict) -> dict:
    r = tk[no]
    tur = r["tur"]
    if tur == "mevcut":
        return _json(IC / "on" / f"hafta-{_hafta(r['kaynak'])}.json")
    if tur in ("ozel", "ipucu"):
        o = _json(IC / "ozel" / f"sayi-{no:03d}.json")
        on = {"bolum": o["etiket"].replace("i", "İ").replace("ı", "I").upper(), "baslik": iki_satir(o["baslik"]), "metin": o["metin"],
              "alt": o.get("alt")}
        if o.get("buyuk"):
            on.update(buyuk=o["buyuk"], buyuk_alt=o.get("buyuk_alt", ""))
        return on
    ic = _json(IC / "ic" / f"hafta-{_hafta(r['kaynak'])}.json")
    if tur == "kose":
        k = ic["kose"]
        return {"bolum": k["etiket"], "baslik": iki_satir(k["baslik"]), "metin": k["metin"]}
    if tur == "tefrika":
        t = ic["tefrika"]
        sonraki = next((n for n in sorted(tk) if n > no and tk[n]["tur"] == "tefrika"), None)
        if t.get("son"):
            alt = "SON. Kişi ve olaylar kurgudur."
        else:
            alt = (f"Devamı {kisa_tarih(sayi_tarihi(sonraki))} sayısında." if sonraki
                   else "Hikâyenin devamı yakında.")
        return {"bolum": f"TEFRİKA · {t['bolum']}. BÖLÜM", "baslik": iki_satir(t["baslik"]),
                "metin": t["metin"], "alt": alt}
    if tur == "bulmaca":
        b = ic["bulmaca"]
        return {"bolum": f"BULMACA · {b['tur']}", "baslik": [_bas(b["tur"])],
                "spot": b["yonerge"], "bulmaca": b, "alt": "Cevabı yarınki sayıda!"}
    raise ValueError(f"Bilinmeyen tür: {tur}")


def _bas(m: str) -> str:
    kucuk = m.replace("I", "ı").replace("İ", "i").lower()
    return " ".join(k[:1].replace("i", "İ").replace("ı", "I").upper() + k[1:] for k in kucuk.split(" "))


def _deneme(gun: date) -> list[str] | None:
    for s in _json(IC / "deneme-takvimi.json")["sinavlar"]:
        d = date.fromisoformat(s["tarih"])
        if gun <= d <= gun + timedelta(days=6):
            on = "BUGÜN · " if d == gun else ""
            return [f"{on}{kisa_tarih(d)}: " + " · ".join(s["program"])]
    return None


def arka_icerik(no: int, tk: dict) -> dict:
    """Sayı 2-4 elle yazıldı; 5'ten itibaren bankadan sırayla."""
    elle = IC / "arka" / f"sayi-{no:03d}.json"
    if no <= 4 and elle.exists():  # Sayı 1-4 elle yazıldı
        return _json(elle)
    b = _json(IC / "arka-bankasi.json")
    soru, _ = b["sorular"][no - 4]
    onceki_soru, onceki_cevap = b["sorular"][no - 5]
    cevap = f"{onceki_cevap}"
    if tk.get(no - 1, {}).get("tur") == "bulmaca":
        dun = on_icerik(no - 1, tk)["bulmaca"]["cevap"]
        cevap += f"  ·  Dünkü bulmaca: {dun}"
    soz, kim = b["sozler"][(no - 5) % len(b["sozler"])]
    a = {"soru": soru, "dunun_cevabi": cevap, "kadro": b["kadro"][(no - 2) % len(b["kadro"])],
         "soz": soz, "soz_kimden": kim}
    dn = _deneme(sayi_tarihi(no))
    if dn:
        a["deneme"] = dn
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bas", type=int, required=True)
    ap.add_argument("--son", type=int, required=True)
    ap.add_argument("--cikti", type=Path, default=KOK / "medya")
    ap.add_argument("--kuru", action="store_true", help="sadece içerikleri kontrol et, video üretme")
    a = ap.parse_args()
    import uc_tasarim
    tk = takvim()
    for no in range(a.bas, a.son + 1):
        on, arka = on_icerik(no, tk), arka_icerik(no, tk)
        if a.kuru:
            print(no, uc_tasarim.tasarim(no), tk[no]["tur"], on["baslik"])
            continue
        try:
            t = uc_tasarim.uret(no, on, arka, a.cikti / f"sayi-{no:03d}.mp4")
            print("tamam", no, t, tk[no]["tur"], flush=True)
        except Exception as e:  # biri bozulursa diğerleri devam etsin
            print("HATA", no, tk[no]["tur"], e, flush=True)


if __name__ == "__main__":
    main()
