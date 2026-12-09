"""200 günlük yayın takvimini (takvim.csv) üretir. Tek gerçek kaynak budur.

Kullanım: python araclar/takvim_olustur.py
Not: Var olan takvim.csv'deki `durum`, `medya_id` ve elle yazılmış `aciklama` korunur.
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarih import ILK_GUN, SON_SAYI, sayi_no, sayi_tarihi, tr_baslik  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
CSV = KOK / "takvim.csv"
SUTUNLAR = ["sayi", "tarih", "tur", "konu", "kaynak", "muzik", "sayac",
            "aciklama", "durum", "medya_id", "not"]

BASLIKLAR = {
    1: "Yeni Bir Dönem Başlıyor", 2: "12 Kişilik Kadro Göreve Başladı",
    3: "Kurumun Pusulası: Altı İlke", 4: "Üç Sütun Üzerinde Bir Kurum",
    5: "İlk Deneme Heyecanı", 6: "Çalışma Masasında Beş Kural",
    7: "LGS'nin Haritası Çıkarıldı", 8: "TYT'nin Dört Kapısı Aralandı",
    9: "AYT'de Üç Yol, Bir Karar", 10: "İlimle Aydınlanan Bir Yol",
    11: "Veliler Bu Hafta Masada", 12: "Fen, Deneyle Anlaşılır",
    13: "Problem Çözmenin Dört Adımı", 14: "Okuyan Öğrenci Bir Adım Önde",
    15: "A1'den C1'e Merdiven Kuruldu", 16: "Her Öğrenciye Bir Yol Arkadaşı",
    17: "Etüt Saati: Sessiz Güç", 18: "Geçmişi Bilen, Geleceği Okur",
    19: "Dönemin Yarısı Geride Kaldı", 20: "Tatilde Dinlen, Ama Kopma",
    21: "İkinci Yarı Başladı", 22: "Meslek Seçerken Kendini Tanı",
    23: "Netini Gir, Puanını Gör", 24: "Bir Dakikalık Ayna",
    25: "Takvim Asıldı, Planlar Hazır", 26: "Farklı Deneme, Farklı Bakış",
    27: "Söz Öğrencide, Söz Velide", 28: "YKS'nin Şifresi Dokuz Slaytta",
    29: "LGS Yolunda Son Viraj", 30: "Mezunlar Sayfası",
    31: "Küçük Adımlar, Büyük Hedefler", 32: "Zamanın Sahibi Sen Ol",
    33: "Emeğe Saygı, Kurala Saygı", 34: "Son Düzlük: 30 Günlük Plan",
    35: "Heyecanı Dost Edin", 36: "Sınav Sabahı Kontrol Listesi",
    37: "Sınav Bitti, Şimdi Ne Olacak?", 38: "Başarı Burada Başlıyor",
}

# İlk 22 gün: mevcut videolar, tarihe bağlı olmayan sayılar
ILK_HABERLER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 22, 23, 24, 25, 26]

# Tarihe sabitlenen mevcut haber videoları
SABIT_HABER = {
    date(2027, 1, 22): (19, "Karne günü"),
    date(2027, 1, 25): (20, "Yarıyıl tatili başladı"),
    date(2027, 1, 29): (14, "Tatilde kitap"),
    date(2027, 2, 8): (21, "2. dönem ve Ramazan'ın ilk günü"),
    date(2027, 2, 17): (27, ""),
    date(2027, 3, 3): (28, ""),
    date(2027, 3, 24): (30, ""),
    date(2027, 4, 7): (31, ""),
    date(2027, 4, 14): (29, ""),
    date(2027, 4, 28): (32, ""),
    date(2027, 5, 5): (33, ""),
    date(2027, 5, 14): (34, "LGS'ye 30 gün"),
    date(2027, 6, 2): (35, ""),
    date(2027, 6, 12): (36, "LGS arifesi"),
    date(2027, 6, 21): (37, "Sınavlar bitti"),
    date(2027, 6, 25): (38, "Final sayısı · karne"),
}

D = date
OZEL = {
    D(2026, 12, 31): ("2026'ya veda: Bu yıl ne öğrendin?", "gazete"),
    D(2027, 1, 1): ("Yeni yıl, yeni sayfa: 2027 hedeflerin", "motivasyon"),
    **{D(2027, 1, 2 + i): (f"Bursluluk sınavına son {7 - i} gün", "motivasyon") for i in range(7)},
    D(2027, 1, 9): ("Bursluluk sınavı 1. gün: Bugün senin günün", "sinav"),
    D(2027, 1, 10): ("Bursluluk sınavı 2. gün · 10 Ocak Çalışan Gazeteciler Günü", "sinav"),
    D(2027, 1, 11): ("Sınav geride kaldı: Katılan herkese teşekkürler", "motivasyon"),
    D(2027, 2, 6): ("6 Şubat: Unutmadık (sade anma)", "sinav"),
    D(2027, 2, 27): ("Kurum denemesi günü: Başarılar!", "motivasyon"),
    D(2027, 3, 1): ("Yeşilay Haftası: Bağımlılığa değil, hayata evet", "gazete"),
    D(2027, 3, 8): ("8 Mart Dünya Kadınlar Günü · Bayram arifesi", "gazete"),
    D(2027, 3, 9): ("Ramazan Bayramınız mübarek olsun", "gazete"),
    D(2027, 3, 12): ("İstiklal Marşı'nın kabulü ve Mehmet Akif'i anma", "sinav"),
    D(2027, 3, 14): ("Pi Günü (3,14) ve Tıp Bayramı", "gazete"),
    D(2027, 3, 18): ("18 Mart Çanakkale Zaferi · 100. sayı", "sinav"),
    D(2027, 3, 27): ("Kurum denemesi günü: Başarılar!", "motivasyon"),
    D(2027, 3, 29): ("Kütüphane Haftası: Bir kitap, bir dünya", "gazete"),
    D(2027, 4, 23): ("23 Nisan Ulusal Egemenlik ve Çocuk Bayramı", "gazete"),
    D(2027, 4, 24): ("Kurum denemesi günü: Başarılar!", "motivasyon"),
    D(2027, 5, 9): ("Anneler Günü", "gazete"),
    D(2027, 5, 16): ("Kurban Bayramınız mübarek olsun", "gazete"),
    D(2027, 5, 19): ("19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramı", "sinav"),
    D(2027, 5, 20): ("YKS'ye 30 gün: Son düzlük planı", "motivasyon"),
    D(2027, 5, 22): ("Kurum denemesi günü: Başarılar!", "motivasyon"),
    D(2027, 6, 13): ("LGS günü: Başarılar 8. sınıflar!", "sinav"),
    D(2027, 6, 14): ("LGS bitti: Tebrikler, şimdi dinlen", "motivasyon"),
    D(2027, 6, 18): ("Yarın TYT: Sınav sabahı kontrol listesi", "motivasyon"),
    D(2027, 6, 19): ("YKS 1. oturum TYT: Başarılar!", "sinav"),
    D(2027, 6, 20): ("YKS AYT-YDT: Başarılar! · Babalar Günü", "sinav"),
}
DENEME_ONERISI = {D(2027, 2, 27), D(2027, 3, 27), D(2027, 4, 24), D(2027, 5, 22)}

LGS = D(2027, 6, 13)
YKS = D(2027, 6, 19)

# Son haftalardaki boşluklar için kısa sınav ipucu dizisi (gün aşırı LGS / YKS)
IPUCU = [
    "LGS: Paragraf sorularında önce soru kökünü oku",
    "YKS: TYT Türkçede süre yönetimi",
    "LGS: Fen'de deney sorularını çözme yolu",
    "YKS: Matematikte işlem hatasını azaltmanın 3 yolu",
    "LGS: Matematikte yeni nesil soruya yaklaşım",
    "YKS: Deneme analizi nasıl yapılır?",
    "LGS: Sözel derslerde son tekrar listesi",
    "YKS: AYT'de konu önceliği belirleme",
    "LGS: Uyku, beslenme ve sınav performansı",
    "YKS: Son haftada yeni konu çalışılır mı?",
    "LGS: Optik form ve kodlama hataları",
    "YKS: Sınav günü zaman planı",
]


def sayac(t: date) -> str:
    parca = []
    if D(2027, 5, 14) <= t < LGS:
        parca.append(f"LGS'ye {(LGS - t).days} gün")
    if D(2027, 5, 20) <= t < YKS:
        parca.append(f"YKS'ye {(YKS - t).days} gün")
    if D(2027, 1, 2) <= t < D(2027, 1, 9):
        parca.append(f"Bursluluğa {(D(2027, 1, 9) - t).days} gün")
    return " · ".join(parca)


def plan_satirlari() -> list[dict]:
    rows: dict[date, dict] = {}
    for i, h in enumerate(ILK_HABERLER):
        t = sayi_tarihi(i + 1)
        rows[t] = dict(tur="mevcut", konu=BASLIKLAR[h],
                       kaynak=f"hafta-{h:02d}.mp4 (ön sayfa videosu)", muzik="gazete")
    for t, (h, n) in SABIT_HABER.items():
        rows[t] = dict(tur="mevcut", konu=BASLIKLAR[h] + (f" · {n}" if n else ""),
                       kaynak=f"hafta-{h:02d}.mp4 (ön sayfa videosu)", muzik="gazete")
    for t, (k, m) in OZEL.items():
        rows[t] = dict(tur="ozel", konu=k, kaynak="yeni metin (Claude yazar)", muzik=m)

    # kalan günler: köşe → tefrika → bulmaca döngüsü, her biri 1..38 sırasıyla
    kuyruk = {"kose": list(range(1, 39)), "tefrika": list(range(1, 39)), "bulmaca": list(range(1, 39))}
    dongu = ["kose", "tefrika", "bulmaca"]
    ad = {"kose": "Köşe yazısı", "tefrika": "Tefrika · Defterin Son Sayfası", "bulmaca": "Bulmaca + günün sorusu"}
    k = 0
    ip = 0
    for no in range(1, SON_SAYI + 1):
        t = sayi_tarihi(no)
        if t in rows:
            continue
        tur = None
        for _ in range(3):
            aday = dongu[k % 3]
            k += 1
            if kuyruk[aday]:
                tur = aday
                break
        if tur:
            h = kuyruk[tur].pop(0)
            bolum = f" · {h}. bölüm" if tur == "tefrika" else ""
            rows[t] = dict(tur=tur, konu=f"{ad[tur]}{bolum} (Sayı {h} iç sayfa)",
                           kaynak=f"hafta-{h:02d}-2-ic-sayfa.png", muzik="gazete")
        else:
            rows[t] = dict(tur="ipucu", konu=IPUCU[ip % len(IPUCU)],
                           kaynak="yeni metin (Claude yazar)", muzik="motivasyon")
            ip += 1

    out = []
    for no in range(1, SON_SAYI + 1):
        t = sayi_tarihi(no)
        r = rows[t]
        icerik = icerik_oku(r, no)
        if icerik:
            r["konu"] = zengin_konu(r, icerik)
        hazir = video_var(no) and (r["tur"] == "mevcut" or icerik is not None)
        out.append(dict(
            sayi=no, tarih=t.isoformat(), tur=r["tur"], konu=r["konu"], kaynak=r["kaynak"],
            muzik=r["muzik"], sayac=sayac(t),
            aciklama=aciklama(no, r, icerik) if hazir else "",
            durum="hazir" if hazir else "bekliyor", medya_id="",
            not_="Deneme tarihi önerisi: gerçek tarihle değiştir" if t in DENEME_ONERISI
            else ("LGS tarihi MEB kılavuzuyla doğrulanacak" if t == LGS else ""),
        ))
    for r in out:
        r["not"] = r.pop("not_")
    return out


ETIKETLER = "#fenbilimleri #fenbilimlerigazetesi #keçiören #aktepe #lgs #yks"


def video_var(no: int) -> bool:
    return (KOK / "medya" / f"sayi-{no:03d}.mp4").exists()


def icerik_oku(r: dict, no: int) -> dict | None:
    import json
    import re
    if r["tur"] in ("kose", "tefrika", "bulmaca"):
        h = int(re.match(r"hafta-(\d+)", r["kaynak"]).group(1))
        p = KOK / "icerik" / "ic" / f"hafta-{h:02d}.json"
    elif r["tur"] in ("ozel", "ipucu"):
        p = KOK / "icerik" / "ozel" / f"sayi-{no:03d}.json"
    else:
        return None
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def zengin_konu(r: dict, ic: dict) -> str:
    if r["tur"] == "kose":
        return f"{tr_baslik(ic['kose']['etiket'])}: {ic['kose']['baslik']}"
    if r["tur"] == "tefrika":
        return f"Tefrika {ic['tefrika']['bolum']}. bölüm: {ic['tefrika']['baslik']}"
    if r["tur"] == "bulmaca":
        return f"Bulmaca ({tr_baslik(ic['bulmaca']['tur'])}) + günün sorusu"
    return r["konu"]


def gunun_sorusu(no: int) -> str:
    """Videonun son sayfasındaki soru (arka-bankasi, Sayı 5'ten itibaren sırayla)."""
    import json
    b = json.loads((KOK / "icerik" / "arka-bankasi.json").read_text(encoding="utf-8"))
    return b["sorular"][no - 4][0]


def guncelle() -> None:
    """Paylaşılmamış satırların açıklamasını yeniden üretir; videosu olanları 'hazir' yapar.
    Paylaşılmış satırlara ve not sütununa dokunmaz."""
    with CSV.open(encoding="utf-8-sig") as f:
        satirlar = list(csv.DictReader(f))
    for r in satirlar:
        if r["durum"] not in ("hazir", "bekliyor"):
            continue
        no = int(r["sayi"])
        ic = icerik_oku(r, no)
        if ic:
            r["konu"] = zengin_konu(r, ic)
        if video_var(no) and (r["tur"] == "mevcut" or ic is not None):
            r["aciklama"] = aciklama(no, r, ic)
            r["durum"] = "hazir"
    with CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        w.writeheader()
        w.writerows(satirlar)


def aciklama(no: int, r: dict, ic: dict | None = None) -> str:
    bas = f"📰 Fen Bilimleri Gazetesi · Sayı {no}/{SON_SAYI}\n\n"
    tur = r["tur"]
    if tur == "kose" and ic:
        govde = f"✍️ {r['konu']}\n\n“{ic['soz']}”"
    elif tur == "tefrika" and ic:
        son = ("Hikâyenin son bölümü. Kişi ve olaylar kurgudur." if ic["tefrika"].get("son")
               else "Devamı bir sonraki bölümde. Kişi ve olaylar kurgudur.")
        govde = f"📖 Defterin Son Sayfası · {ic['tefrika']['bolum']}. bölüm: {ic['tefrika']['baslik']}\n\n{son}"
    elif tur == "bulmaca" and ic:
        govde = (f"🧩 {tr_baslik(ic['bulmaca']['tur'])}\n❓ Günün sorusu: {gunun_sorusu(no)}\n\n"
                 "Cevabını yorumlara yaz! Bulmacanın ve sorunun cevabı yarınki sayıda.")
    elif ic:
        govde = f"{ic['baslik']}\n\n{ic['metin']}" + (f"\n\n{ic['alt']}" if ic.get("alt") else "")
    else:
        govde = r["konu"]
    return (bas + govde + "\n\nHer gün 18.30'da yeni sayı. Takipte kalın!\n"
            f"📞 0552 208 98 81 · 0552 208 98 82\n\n{ETIKETLER}")


def yaz(satirlar: list[dict]) -> None:
    eski = {}
    if CSV.exists():
        with CSV.open(encoding="utf-8-sig") as f:
            eski = {r["sayi"]: r for r in csv.DictReader(f)}
    for r in satirlar:
        e = eski.get(str(r["sayi"]))
        if e:
            for alan in ("durum", "medya_id"):
                if e.get(alan) and e[alan] not in ("hazir", "bekliyor"):
                    r[alan] = e[alan]
            if e.get("aciklama"):
                r["aciklama"] = e["aciklama"]
    with CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        w.writeheader()
        w.writerows(satirlar)


if __name__ == "__main__":
    if "--guncelle" in sys.argv:
        guncelle()
        sys.exit(0)
    s = plan_satirlari()
    yaz(s)
    from collections import Counter
    print(len(s), Counter(r["tur"] for r in s))
