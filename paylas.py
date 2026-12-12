"""Takvimdeki bugünün sayısını Instagram'a Reels olarak paylaşır.

Kullanım:
  python paylas.py              # bugünün sayısını paylaş
  python paylas.py --deneme     # hiçbir şey paylaşmadan ne olacağını göster
  python paylas.py --tarih 2026-12-08

Ortam değişkenleri (GitHub Secrets / Variables):
  IG_USER_ID, IG_TOKEN           Instagram hesap kimliği ve erişim anahtarı
  VIDEO_TABAN_URL                videoların herkese açık adresi (GitHub Pages)
  IG_API_HOST                    varsayılan graph.instagram.com
  IG_TOKEN_BITIS                 anahtarın bitiş tarihi (YYYY-MM-DD), uyarı için
"""
import argparse
import csv
import os
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

API_SURUM = "v27.0"
DENEME_SAYISI = 3
BEKLEME_SN = 10
EN_UZUN_BEKLEME_SN = 300
VARSAYILAN_TAKVIM = Path(__file__).resolve().parent / "takvim.csv"


class Hata(Exception):
    pass


class Http:
    """requests üzerinde ince sarmalayıcı; hata yanıtlarını Hata'ya çevirir."""

    def __init__(self):
        import requests
        self.s = requests.Session()

    def _cevap(self, r):
        try:
            veri = r.json()
        except ValueError:
            veri = {}
        if r.status_code >= 400 or "error" in veri:
            h = veri.get("error", {})
            mesaj = h.get("message", r.text[:300])
            ek = " · ".join(f"{k}={h[k]}" for k in ("type", "code", "error_subcode", "error_user_title",
                                                    "error_user_msg", "fbtrace_id") if h.get(k))
            raise Hata(f"HTTP {r.status_code}: {mesaj}" + (f" ({ek})" if ek else ""))
        return veri

    def post(self, url, data):
        return self._cevap(self.s.post(url, data=data, timeout=60))

    def get(self, url, params):
        return self._cevap(self.s.get(url, params=params, timeout=60))

    def delete(self, url, params):
        return self._cevap(self.s.delete(url, params=params, timeout=60))


def istanbul_bugun(simdi: datetime | None = None) -> date:
    simdi = simdi or datetime.now(timezone.utc)
    return simdi.astimezone(ZoneInfo("Europe/Istanbul")).date()


def bugunun_satiri(satirlar: list[dict], bugun: date) -> dict | None:
    for r in satirlar:
        if r["tarih"] == bugun.isoformat():
            return r
    return None


def video_url(satir: dict, ortam: dict) -> str:
    """Satırda 'video' sütunu doluysa medya/<video>, yoksa medya/sayi-NNN.mp4."""
    ad = satir.get("video") or f"sayi-{int(satir['sayi']):03d}.mp4"
    return f"{ortam['VIDEO_TABAN_URL'].rstrip('/')}/medya/{ad}"


def _kapak_adi(satir: dict) -> str:
    return satir.get("kapak") or f"kapak-{int(satir['sayi']):03d}.jpg"


def kapak_yolu(satir: dict) -> Path:
    return Path(__file__).resolve().parent / "medya" / _kapak_adi(satir)


def kapak_url(satir: dict, ortam: dict) -> str | None:
    """Sayının kapak fotoğrafı depoda varsa Pages adresi, yoksa None."""
    if not kapak_yolu(satir).exists():
        return None
    return f"{ortam['VIDEO_TABAN_URL'].rstrip('/')}/medya/{_kapak_adi(satir)}"


def _taban(ortam: dict) -> str:
    return f"https://{ortam.get('IG_API_HOST') or 'graph.instagram.com'}/{API_SURUM}"


def _bir_deneme(satir: dict, ortam: dict, http, bekle, tur: str = "REELS") -> str:
    taban = _taban(ortam)
    # Kasaya kopyalarken araya giren satır sonu / BOM gibi görünmez karakterleri at
    tok = "".join(ch for ch in ortam["IG_TOKEN"] if ch.isascii() and ch.isalnum())
    govde = {"media_type": tur, "video_url": video_url(satir, ortam), "access_token": tok}
    if tur == "REELS":
        govde.update(caption=satir["aciklama"], share_to_feed="true")
        kapak = kapak_url(satir, ortam)
        if kapak:
            govde["cover_url"] = kapak
    kap = http.post(f"{taban}/{ortam['IG_USER_ID']}/media", govde)["id"]
    gecen = 0
    while True:
        durum = http.get(f"{taban}/{kap}", {"fields": "status_code", "access_token": tok})["status_code"]
        if durum == "FINISHED":
            break
        if durum in ("ERROR", "EXPIRED"):
            raise Hata(f"Instagram videoyu işleyemedi: {durum}")
        if gecen >= EN_UZUN_BEKLEME_SN:
            raise Hata("Video 5 dakikada hazır olmadı")
        bekle(BEKLEME_SN)
        gecen += BEKLEME_SN
    return http.post(f"{taban}/{ortam['IG_USER_ID']}/media_publish",
                     {"creation_id": kap, "access_token": tok})["id"]


def yayinla(satir: dict, ortam: dict, http, bekle=time.sleep, tur: str = "REELS") -> str:
    son = None
    for i in range(DENEME_SAYISI):
        try:
            return _bir_deneme(satir, ortam, http, bekle, tur)
        except Hata as e:
            son = e
            print(f"Deneme {i + 1}/{DENEME_SAYISI} başarısız: {e}", file=sys.stderr)
            bekle(30)
    raise Hata(f"{DENEME_SAYISI} denemede paylaşılamadı: {son}")


def onceki_kaldir(satirlar: list[dict], satir: dict, ortam: dict, http) -> None:
    """Satırda sil_once=1 ise bir önceki paylaşılmış satırın gönderisini Instagram'dan siler."""
    if satir.get("sil_once") != "1":
        return
    onceki = [r for r in satirlar if r["tarih"] < satir["tarih"] and r["durum"] == "paylasildi" and r.get("medya_id")]
    if not onceki:
        return
    o = max(onceki, key=lambda r: r["tarih"])
    tok = "".join(ch for ch in ortam["IG_TOKEN"] if ch.isascii() and ch.isalnum())
    try:
        http.delete(f"{_taban(ortam)}/{o['medya_id']}", {"access_token": tok})
        o["durum"] = "kaldirildi"
        print(f"Önceki gönderi kaldırıldı: {o['tarih']} · medya {o['medya_id']}")
    except Hata as e:
        print(f"UYARI: Önceki gönderi kaldırılamadı ({o['medya_id']}): {e}", file=sys.stderr)


def anahtar_uyarisi(bitis: str, bugun: date) -> str | None:
    if not bitis:
        return None
    kalan = (date.fromisoformat(bitis) - bugun).days
    if kalan <= 10:
        return f"UYARI: Instagram erişim anahtarının süresi {kalan} gün içinde doluyor. KURULUM.md 'Anahtarı yenile' adımını uygula."
    return None


def _oku(yol: Path) -> tuple[list[str], list[dict]]:
    with yol.open(encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames), list(r)


def _yaz(yol: Path, alanlar: list[str], satirlar: list[dict]) -> None:
    with yol.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore")
        w.writeheader()
        w.writerows(satirlar)


def tani(ortam: dict, http) -> int:
    """Hesaba erişimi sınar; anahtarı asla yazdırmaz."""
    taban = _taban(ortam)
    print(f"API: {taban} · hesap kimliği uzunluğu {len(ortam.get('IG_USER_ID', ''))}")
    sonuc = 0
    for ad, yol, alanlar in (("Hesap", ortam.get("IG_USER_ID", ""), "id,username"),
                             ("Paylaşım kotası", f"{ortam.get('IG_USER_ID', '')}/content_publishing_limit",
                              "config,quota_usage"),
                             ("Yayındaki hikâyeler", f"{ortam.get('IG_USER_ID', '')}/stories",
                              "id,timestamp,media_type")):
        try:
            v = http.get(f"{taban}/{yol}", {"fields": alanlar, "access_token": "".join(ch for ch in ortam.get("IG_TOKEN", "") if ch.isascii() and ch.isalnum())})
            print(f"{ad}: TAMAM {v}")
        except Hata as e:
            print(f"{ad}: HATA {e}")
            sonuc = 1
    return sonuc


def main(argv=None, http=None, ortam=None, bekle=time.sleep) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deneme", action="store_true")
    ap.add_argument("--tarih", type=date.fromisoformat)
    ap.add_argument("--takvim", type=Path, default=VARSAYILAN_TAKVIM)
    ap.add_argument("--tani", action="store_true",
                    help="Paylaşmadan yalnızca API erişimini sına")
    ap.add_argument("--yoksa-gec", action="store_true",
                    help="Takvimde bugün için satır yoksa hata vermeden çık (ek paylaşım takvimleri için)")
    ap.add_argument("--yeniden", action="store_true",
                    help="Paylaşılmış sayıyı yeni videosuyla bir kez daha paylaş (yalnızca elle)")
    ap.add_argument("--yenile", action="store_true",
                    help="Bugünün paylaşımı varsa önce Instagram'dan silip yeniden paylaş; silinemezse paylaşmaz")
    a = ap.parse_args(argv)
    ortam = ortam if ortam is not None else os.environ
    bugun = a.tarih or istanbul_bugun()

    uyari = anahtar_uyarisi(ortam.get("IG_TOKEN_BITIS", ""), bugun)
    if uyari:
        print(uyari)

    if a.tani:
        return tani(ortam, http or Http())

    alanlar, satirlar = _oku(a.takvim)
    satir = bugunun_satiri(satirlar, bugun)
    if satir is None and a.yoksa_gec:
        print(f"{bugun} için bu takvimde paylaşım yok.")
        return 0
    if satir is None:
        print(f"HATA: {bugun} için takvimde satır yok.", file=sys.stderr)
        return 1
    if satir["durum"] == "paylasildi" and a.yeniden:
        print(f"Yeniden paylaşım: Sayı {satir['sayi']} (önceki medya {satir['medya_id']}).")
        satir["not"] = f"onceki medya {satir['medya_id']}"
        satir["durum"] = "hazir"
    silinecek = None
    if satir["durum"] == "paylasildi" and a.yenile and satir.get("medya_id"):
        silinecek = satir["medya_id"]
        print(f"Yenileme: Sayı {satir['sayi']} için eski paylaşım (medya {silinecek}) silinip yeniden paylaşılacak.")
        satir["durum"] = "hazir"
    if satir["durum"] == "paylasildi":
        print(f"Sayı {satir['sayi']} zaten paylaşılmış (medya {satir['medya_id']}). Bir şey yapılmadı.")
        return 0
    if satir["durum"] != "hazir" or not satir.get("aciklama"):
        print(f"HATA: Sayı {satir['sayi']} hazır değil (durum: {satir['durum']}).", file=sys.stderr)
        return 1

    url = video_url(satir, ortam) if ortam.get("VIDEO_TABAN_URL") else "(VIDEO_TABAN_URL ayarlı değil)"
    print(f"Bugün: {bugun} · Sayı {satir['sayi']}\nVideo: {url}\nAçıklama:\n{satir['aciklama']}")
    if a.deneme:
        print("Deneme modu: paylaşım yapılmadı.")
        return 0

    for gerekli in ("IG_USER_ID", "IG_TOKEN", "VIDEO_TABAN_URL"):
        if not ortam.get(gerekli):
            print(f"HATA: {gerekli} ayarlı değil.", file=sys.stderr)
            return 1
    http = http or Http()
    if silinecek:
        tok = "".join(ch for ch in ortam["IG_TOKEN"] if ch.isascii() and ch.isalnum())
        try:
            http.delete(f"{_taban(ortam)}/{silinecek}", {"access_token": tok})
        except Hata as e:
            # Silinemediyse yeniden paylaşma: aynı hikâye iki kez görünmesin. Takvim değişmeden kalır.
            print(f"HATA: Eski paylaşım silinemedi ({silinecek}), yeniden paylaşılmadı: {e}", file=sys.stderr)
            return 1
        print(f"Eski paylaşım silindi: medya {silinecek}")
    onceki_kaldir(satirlar, satir, ortam, http)
    if satir.get("bicim") == "hikaye":
        # Yalnızca hikâye: gönderi (Reels) atılmaz.
        try:
            hid = yayinla(satir, ortam, http, bekle, tur="STORIES")
        except Hata as e:
            satir["durum"] = "hata"
            satir["not"] = str(e)[:200]
            _yaz(a.takvim, alanlar, satirlar)
            print(f"HATA: {e}", file=sys.stderr)
            return 1
        satir["durum"] = "paylasildi"
        satir["medya_id"] = hid
        satir["not"] = "yalnizca hikaye"
        _yaz(a.takvim, alanlar, satirlar)
        print(f"Hikâye paylaşıldı: medya {hid}")
        return 0
    try:
        mid = yayinla(satir, ortam, http, bekle)
    except Hata as e:
        satir["durum"] = "hata"
        satir["not"] = str(e)[:200]
        _yaz(a.takvim, alanlar, satirlar)
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    satir["durum"] = "paylasildi"
    satir["medya_id"] = mid
    _yaz(a.takvim, alanlar, satirlar)
    print(f"Paylaşıldı: Sayı {satir['sayi']} · medya {mid}")

    # Aynı video hikâye olarak da. Hikâye başarısız olursa gönderi yine paylaşılmış sayılır.
    try:
        hid = yayinla(satir, ortam, http, bekle, tur="STORIES")
        satir["not"] = f"hikaye {hid}"
        print(f"Hikâye paylaşıldı: medya {hid}")
    except Hata as e:
        satir["not"] = f"hikaye hata: {e}"[:200]
        print(f"UYARI: Hikâye paylaşılamadı: {e}", file=sys.stderr)
    _yaz(a.takvim, alanlar, satirlar)
    return 0


if __name__ == "__main__":
    sys.exit(main())
