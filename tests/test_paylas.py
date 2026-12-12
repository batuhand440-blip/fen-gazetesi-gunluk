import csv
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paylas

ORTAM = {"IG_USER_ID": "111", "IG_TOKEN": "tok", "VIDEO_TABAN_URL": "https://ornek.github.io/gazete"}


class SahteHttp:
    def __init__(self, durumlar=("FINISHED",), olustur_hata=0):
        self.durumlar = list(durumlar)
        self.olustur_hata = olustur_hata
        self.postlar = []

    def post(self, url, data):
        self.postlar.append((url, data))
        if url.endswith("/media"):
            if self.olustur_hata:
                self.olustur_hata -= 1
                raise paylas.Hata("geçici")
            return {"id": "C1"}
        if url.endswith("/media_publish"):
            return {"id": "M99"}
        raise AssertionError(url)

    def get(self, url, params):
        d = self.durumlar.pop(0) if len(self.durumlar) > 1 else self.durumlar[0]
        return {"status_code": d}


def satirlar():
    return [
        {"sayi": "1", "tarih": "2026-12-08", "aciklama": "Sayı 1", "durum": "hazir", "medya_id": ""},
        {"sayi": "2", "tarih": "2026-12-10", "aciklama": "Sayı 2", "durum": "paylasildi", "medya_id": "X"},
        {"sayi": "3", "tarih": "2026-12-11", "aciklama": "", "durum": "bekliyor", "medya_id": ""},
    ]


def test_bugunun_satiri():
    assert paylas.bugunun_satiri(satirlar(), date(2026, 12, 8))["sayi"] == "1"
    assert paylas.bugunun_satiri(satirlar(), date(2027, 1, 1)) is None


def test_video_url():
    assert paylas.video_url({"sayi": "7"}, ORTAM) == "https://ornek.github.io/gazete/medya/sayi-007.mp4"


def test_yayinla_basarili():
    h = SahteHttp(durumlar=("IN_PROGRESS", "FINISHED"))
    mid = paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None)
    assert mid == "M99"
    url, data = h.postlar[0]
    assert data["media_type"] == "REELS" and data["share_to_feed"] == "true"
    assert data["video_url"].endswith("sayi-001.mp4") and data["caption"] == "Sayı 1"


def test_kapak_varsa_cover_url_gider(tmp_path, monkeypatch):
    k = tmp_path / "kapak-001.jpg"
    k.write_bytes(b"x")
    monkeypatch.setattr(paylas, "kapak_yolu", lambda satir: k)
    h = SahteHttp()
    paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None)
    assert h.postlar[0][1]["cover_url"] == "https://ornek.github.io/gazete/medya/kapak-001.jpg"


def test_kapak_yoksa_cover_url_yok(tmp_path, monkeypatch):
    monkeypatch.setattr(paylas, "kapak_yolu", lambda satir: tmp_path / "yok.jpg")
    h = SahteHttp()
    paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None)
    assert "cover_url" not in h.postlar[0][1]


def test_hikayede_cover_url_yok(tmp_path, monkeypatch):
    k = tmp_path / "kapak-001.jpg"
    k.write_bytes(b"x")
    monkeypatch.setattr(paylas, "kapak_yolu", lambda satir: k)
    h = SahteHttp()
    paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None, tur="STORIES")
    assert "cover_url" not in h.postlar[0][1]


def test_konteyner_error_uc_deneme_sonra_hata():
    h = SahteHttp(durumlar=("ERROR",))
    with pytest.raises(paylas.Hata):
        paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None)
    assert len([p for p in h.postlar if p[0].endswith("/media")]) == 3


def test_gecici_hata_sonra_basari():
    h = SahteHttp(olustur_hata=2)
    assert paylas.yayinla(satirlar()[0], ORTAM, h, bekle=lambda s: None) == "M99"


def test_istanbul_tarihi():
    # 15:30 UTC = 18:30 İstanbul; 21:30 UTC = ertesi gün 00:30 İstanbul
    assert paylas.istanbul_bugun(datetime(2026, 12, 9, 21, 30, tzinfo=timezone.utc)) == date(2026, 12, 10)


def _csv_yaz(yol, rows):
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def test_main_paylasilmis_gun_atlanir(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, satirlar())
    h = SahteHttp()
    assert paylas.main(["--tarih", "2026-12-10", "--takvim", str(yol)], http=h, ortam=ORTAM) == 0
    assert h.postlar == []


def test_main_hazir_degil_hata(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, satirlar())
    assert paylas.main(["--tarih", "2026-12-11", "--takvim", str(yol)], http=SahteHttp(), ortam=ORTAM) == 1
    assert paylas.main(["--tarih", "2027-12-11", "--takvim", str(yol)], http=SahteHttp(), ortam=ORTAM) == 1


def test_main_deneme_post_yapmaz(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, satirlar())
    h = SahteHttp()
    assert paylas.main(["--deneme", "--tarih", "2026-12-08", "--takvim", str(yol)], http=h, ortam=ORTAM) == 0
    assert h.postlar == []


def test_main_basarida_csv_guncellenir(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, satirlar())
    assert paylas.main(["--tarih", "2026-12-08", "--takvim", str(yol)], http=SahteHttp(), ortam=ORTAM,
                       bekle=lambda s: None) == 0
    r = list(csv.DictReader(open(yol, encoding="utf-8-sig")))[0]
    assert r["durum"] == "paylasildi" and r["medya_id"] == "M99"


def test_anahtar_uyarisi():
    assert paylas.anahtar_uyarisi("2026-12-15", date(2026, 12, 8))
    assert paylas.anahtar_uyarisi("2027-02-01", date(2026, 12, 8)) is None
    assert paylas.anahtar_uyarisi("", date(2026, 12, 8)) is None


def test_main_hikaye_de_paylasilir(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, [dict(r, **{"not": ""}) for r in satirlar()])
    h = SahteHttp()
    assert paylas.main(["--tarih", "2026-12-08", "--takvim", str(yol)], http=h, ortam=ORTAM,
                       bekle=lambda s: None) == 0
    turler = [d["media_type"] for u, d in h.postlar if u.endswith("/media")]
    assert turler == ["REELS", "STORIES"]
    hikaye = [d for u, d in h.postlar if u.endswith("/media") and d["media_type"] == "STORIES"][0]
    assert "caption" not in hikaye
    _, s = paylas._oku(yol)
    assert s[0]["durum"] == "paylasildi" and s[0]["not"].startswith("hikaye ")


def test_hikaye_hatasi_gonderiyi_bozmaz(tmp_path):
    yol = tmp_path / "t.csv"; _csv_yaz(yol, [dict(r, **{"not": ""}) for r in satirlar()])

    class HikayeHata(SahteHttp):
        def post(self, url, data):
            if data.get("media_type") == "STORIES":
                raise paylas.Hata("hikaye olmadı")
            return super().post(url, data)

    assert paylas.main(["--tarih", "2026-12-08", "--takvim", str(yol)], http=HikayeHata(), ortam=ORTAM,
                       bekle=lambda s: None) == 0
    _, s = paylas._oku(yol)
    assert s[0]["durum"] == "paylasildi" and s[0]["medya_id"] == "M99"
    assert "hikaye hata" in s[0]["not"]


SATIR = "sayi,tarih,durum,medya_id,aciklama,not" + chr(10) + "1,2026-12-08,paylasildi,111,x," + chr(10)


def test_yeniden_bayragi_olmadan_paylasilmis_atlanir(tmp_path):
    import paylas
    p = tmp_path / "t.csv"
    p.write_text(SATIR, encoding="utf-8")
    assert paylas.main(["--takvim", str(p), "--tarih", "2026-12-08", "--deneme"], ortam={}) == 0
    assert "paylasildi" in p.read_text(encoding="utf-8")


def test_yeniden_bayragi_deneme_modunda_takvimi_bozmaz(tmp_path, capsys):
    import paylas
    p = tmp_path / "t.csv"
    p.write_text(SATIR, encoding="utf-8")
    assert paylas.main(["--takvim", str(p), "--tarih", "2026-12-08", "--deneme", "--yeniden"], ortam={}) == 0
    assert "Yeniden paylaşım" in capsys.readouterr().out
    assert "paylasildi" in p.read_text(encoding="utf-8")


def test_ozel_video_ve_kapak_sutunu():
    s = {"sayi": "basvuru", "video": "basvuru-2026-12.mp4", "kapak": "yok.jpg"}
    assert paylas.video_url(s, ORTAM) == "https://ornek.github.io/gazete/medya/basvuru-2026-12.mp4"
    assert paylas.kapak_url(s, ORTAM) is None


def test_yoksa_gec(tmp_path):
    t = tmp_path / "ek.csv"
    t.write_text("sayi,tarih,video,kapak,aciklama,durum,medya_id,not\n", encoding="utf-8")
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-20", "--yoksa-gec"], ortam={}) == 0
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-20"], ortam={}) == 1


def test_onceki_kaldir():
    class H:
        silinen = []
        def delete(self, url, params): self.silinen.append(url); return {"success": True}
    satirlar = [{"tarih": "2026-12-09", "durum": "paylasildi", "medya_id": "M1"},
                {"tarih": "2026-12-10", "durum": "hazir", "medya_id": "", "sil_once": "1"}]
    h = H()
    paylas.onceki_kaldir(satirlar, satirlar[1], {"IG_TOKEN": "t", "IG_API_HOST": "x"}, h)
    assert h.silinen == ["https://x/v27.0/M1"] and satirlar[0]["durum"] == "kaldirildi"


def test_yalnizca_hikaye(tmp_path):
    t = tmp_path / "ek.csv"
    t.write_text("sayi,tarih,bicim,video,kapak,sil_once,aciklama,durum,medya_id,not\n"
                 "b,2026-12-10,hikaye,b.mp4,,,x,hazir,,\n", encoding="utf-8")
    turler = []
    class H:
        def post(self, url, data):
            if url.endswith("/media"):
                turler.append(data["media_type"]); return {"id": "K"}
            return {"id": "H1"}
        def get(self, url, params): return {"status_code": "FINISHED"}
    o = {"IG_USER_ID": "u", "IG_TOKEN": "t", "VIDEO_TABAN_URL": "https://v"}
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-10"], http=H(), ortam=o, bekle=lambda s: None) == 0
    assert turler == ["STORIES"] and "paylasildi" in t.read_text(encoding="utf-8-sig")


def _ek_csv(tmp_path, durum="paylasildi", medya="ESKI"):
    t = tmp_path / "ek.csv"
    t.write_text("sayi,tarih,bicim,video,kapak,sil_once,aciklama,durum,medya_id,not\n"
                 f"b,2026-12-10,hikaye,b.mp4,,,x,{durum},{medya},\n", encoding="utf-8")
    return t


class _YenileHttp:
    def __init__(self, silme_hatasi=False):
        self.silinen, self.turler, self.silme_hatasi = [], [], silme_hatasi
    def delete(self, url, params):
        if self.silme_hatasi:
            raise paylas.Hata("silinemedi")
        self.silinen.append(url); return {"success": True}
    def post(self, url, data):
        if url.endswith("/media"):
            self.turler.append(data["media_type"]); return {"id": "K"}
        return {"id": "YENI"}
    def get(self, url, params): return {"status_code": "FINISHED"}


_O = {"IG_USER_ID": "u", "IG_TOKEN": "t", "VIDEO_TABAN_URL": "https://v", "IG_API_HOST": "x"}


def test_yenile_paylasilmis_hikayeyi_silip_yeniden_paylasir(tmp_path):
    t = _ek_csv(tmp_path)
    h = _YenileHttp()
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-10", "--yenile"], http=h, ortam=_O, bekle=lambda s: None) == 0
    assert h.silinen == ["https://x/v27.0/ESKI"] and h.turler == ["STORIES"]
    metin = t.read_text(encoding="utf-8-sig")
    assert "YENI" in metin and "paylasildi" in metin


def test_yenile_silme_basarisizsa_yeniden_paylasmaz(tmp_path):
    t = _ek_csv(tmp_path)
    h = _YenileHttp(silme_hatasi=True)
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-10", "--yenile"], http=h, ortam=_O, bekle=lambda s: None) == 1
    assert h.turler == []
    metin = t.read_text(encoding="utf-8-sig")
    assert "ESKI" in metin and "paylasildi" in metin


def test_yenile_henuz_paylasilmamissa_normal_paylasir(tmp_path):
    t = _ek_csv(tmp_path, durum="hazir", medya="")
    h = _YenileHttp()
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-10", "--yenile"], http=h, ortam=_O, bekle=lambda s: None) == 0
    assert h.silinen == [] and h.turler == ["STORIES"]


def test_yenile_deneme_modunda_silmez(tmp_path):
    t = _ek_csv(tmp_path)
    h = _YenileHttp()
    assert paylas.main(["--takvim", str(t), "--tarih", "2026-12-10", "--yenile", "--deneme"], http=h, ortam=_O, bekle=lambda s: None) == 0
    assert h.silinen == [] and h.turler == []
    assert "ESKI" in t.read_text(encoding="utf-8-sig")
