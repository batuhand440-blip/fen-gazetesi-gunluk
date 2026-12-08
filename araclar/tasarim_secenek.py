"""Tasarım seçenekleri B (Manşet) ve C (Modern): durağan ön/arka sayfa görselleri, karşılaştırma için."""
import json
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sablon import sar_metin  # noqa: E402
from tarih import SON_SAYI, sayi_tarihi, tarih_metni  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
FONT = Path("C:/Windows/Fonts")
W, H = 1080, 1920
SINAVLAR = [("BURSLULUK", date(2027, 1, 9)), ("LGS", date(2027, 6, 13)), ("YKS", date(2027, 6, 19))]


def tr_baslik(m):
    """Türkçe uyumlu baş harf büyütme (İ/ı doğru)."""
    kucuk = m.replace("I", "ı").replace("İ", "i").lower()
    return " ".join(k[:1].replace("i", "İ").replace("ı", "I").upper() + k[1:] for k in kucuk.split(" "))


def tr_kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()


def f(ad, boy):
    return ImageFont.truetype(str(FONT / ad), boy)


def orta(d, y, metin, font, renk, x0=0, x1=W):
    d.text((x0 + (x1 - x0 - d.textlength(metin, font=font)) / 2, y), metin, font=font, fill=renk)


def paragraf(d, x, y, metin, font, renk, gen, satir):
    for s in sar_metin(metin, font, gen):
        d.text((x, y), s, font=font, fill=renk)
        y += satir
    return y


# ------------------------------------------------------------------ B: MANŞET
B = dict(kagit=(255, 255, 255), kirmizi=(206, 17, 38), siyah=(17, 17, 17), gri=(90, 90, 90),
         renkler=[(206, 17, 38), (0, 102, 178), (0, 150, 90), (245, 150, 0), (120, 60, 160),
                  (0, 160, 190), (220, 70, 110), (110, 130, 40), (80, 80, 200)])


def b_kunye(d, no, arka=False):
    d.rectangle([0, 0, W, 250], fill=B["kirmizi"])
    orta(d, 26, "FEN BİLİMLERİ", f("FRAHV.TTF", 128), (255, 255, 255))
    orta(d, 168, "G  A  Z  E  T  E  S  İ", f("FRADM.TTF", 46), (255, 255, 255))
    d.rectangle([0, 250, W, 310], fill=B["siyah"])
    ust = f"{tarih_metni(sayi_tarihi(no))}   ·   SAYI {no}/{SON_SAYI}   ·   KEÇİÖREN"
    orta(d, 262, ust, f("FRADM.TTF", 28), (255, 255, 255))
    if arka:
        d.rectangle([0, 310, W, 318], fill=B["kirmizi"])
    # alt bant
    d.rectangle([0, 1730, W, H], fill=B["siyah"])
    orta(d, 1752, "HER GÜN 18.30'DA YENİ SAYI", f("FRAHV.TTF", 40), (255, 255, 255))
    orta(d, 1816, "0552 208 98 81  ·  0552 208 98 82", f("FRADM.TTF", 44), (255, 214, 0))
    orta(d, 1872, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f("FRABK.TTF", 30), (220, 220, 220))


def b_on(no, ic):
    im = Image.new("RGB", (W, H), B["kagit"])
    d = ImageDraw.Draw(im)
    b_kunye(d, no)
    d.rectangle([64, 346, 64 + d.textlength(ic["bolum"], font=f("FRAHV.TTF", 32)) + 40, 396], fill=B["kirmizi"])
    d.text((84, 350), ic["bolum"], font=f("FRAHV.TTF", 32), fill=(255, 255, 255))
    y = 420
    for b in ic["baslik"]:
        for s in sar_metin(b.upper(), f("FRAHV.TTF", 108), W - 128):
            d.text((64, y), s, font=f("FRAHV.TTF", 108), fill=B["siyah"])
            y += 118
    y += 10
    y = paragraf(d, 64, y, ic["spot"], f("FRADM.TTF", 38), B["kirmizi"], W - 128, 48) + 24
    d.line([64, y, W - 64, y], fill=B["siyah"], width=3)
    y += 30
    # grafik kartı
    g = ic["grafik"]
    gx0, gx1 = 64, 500
    d.rectangle([gx0, y, gx1, y + 70 + 60 * len(g["veri"]) + 50], fill=(245, 245, 245))
    d.text((gx0 + 20, y + 18), g["baslik"], font=f("FRAHV.TTF", 28), fill=B["siyah"])
    yy = y + 76
    en = max(v for _, v in g["veri"])
    for i, (ad, v) in enumerate(g["veri"]):
        d.text((gx0 + 20, yy), ad, font=f("FRABK.TTF", 26), fill=B["siyah"])
        bx = gx0 + 240
        d.rectangle([bx, yy + 4, bx + (gx1 - 60 - bx) * v / en, yy + 30], fill=B["renkler"][i])
        d.text((gx1 - 40, yy), str(v), font=f("FRAHV.TTF", 28), fill=B["siyah"])
        yy += 60
    d.text((gx0 + 20, yy + 6), g["alt"], font=f("FRABK.TTF", 26), fill=B["gri"])
    sx = 530
    sy = y
    for i, (bas, metin) in enumerate(ic["bolumler"]):
        d.rectangle([sx, sy + 6, sx + 10, sy + 40], fill=B["renkler"][i + 1])
        d.text((sx + 22, sy), bas, font=f("FRAHV.TTF", 30), fill=B["siyah"])
        sy = paragraf(d, sx, sy + 48, metin, f("georgia.ttf", 31), B["siyah"], W - 64 - sx, 42) + 28
    return im


def b_arka(no, a):
    im = Image.new("RGB", (W, H), B["kagit"])
    d = ImageDraw.Draw(im)
    b_kunye(d, no, arka=True)
    orta(d, 344, "SON SAYFA", f("FRAHV.TTF", 44), B["kirmizi"])
    y = 420
    gen = (W - 128 - 40) // 3
    for i, (ad, gun) in enumerate(SINAVLAR):
        x = 64 + i * (gen + 20)
        d.ellipse([x + gen / 2 - 105, y, x + gen / 2 + 105, y + 210], fill=B["renkler"][i])
        orta(d, y + 30, ad, f("FRAHV.TTF", 24), (255, 255, 255), x, x + gen)
        orta(d, y + 62, str((gun - sayi_tarihi(no)).days), f("FRAHV.TTF", 88), (255, 255, 255), x, x + gen)
        orta(d, y + 160, "GÜN", f("FRAHV.TTF", 24), (255, 255, 255), x, x + gen)
    y += 250
    for (bas, metin), renk in zip([("GÜNÜN SORUSU", a["soru"]), ("DÜNKÜ CEVAP", a["dunun_cevabi"]),
                                   ("BU HAFTA DENEME", a["deneme"][0]), ("KADROMUZDAN", a["kadro"])],
                                  [B["kirmizi"], B["renkler"][1], B["renkler"][2], B["renkler"][4]]):
        d.rectangle([64, y, 76, y + 44], fill=renk)
        d.text((92, y), bas, font=f("FRAHV.TTF", 34), fill=renk)
        y = paragraf(d, 64, y + 56, metin, f("georgia.ttf", 33), B["siyah"], W - 128, 44) + 30
        d.line([64, y - 12, W - 64, y - 12], fill=(220, 220, 220), width=2)
    y += 10
    d.rectangle([64, y, W - 64, y + 150], fill=(255, 240, 200))
    paragraf(d, 100, y + 26, f"“{a['soz']}”", f("GeorgiaPro-BoldItalic.ttf", 36), B["siyah"], W - 200, 48)
    return im


# ------------------------------------------------------------------ C: MODERN
C = dict(kagit=(255, 255, 255), lacivert=(20, 36, 66), turuncu=(240, 110, 60), gri=(110, 115, 125),
         pastel=[(255, 236, 226), (226, 240, 255), (228, 246, 234), (243, 233, 252)],
         renkler=[(240, 110, 60), (60, 130, 220), (40, 170, 120), (150, 90, 210), (245, 180, 40),
                  (30, 170, 190), (230, 80, 120), (120, 150, 60), (100, 110, 220)])


def c_kunye(d, no):
    d.text((64, 60), "Fen Bilimleri", font=f("GeorgiaPro-Bold.ttf", 96), fill=C["lacivert"])
    d.text((66, 172), "GAZETESİ", font=f("FRADM.TTF", 30), fill=C["turuncu"])
    sag = f"SAYI {no:03d}"
    d.text((W - 64 - d.textlength(sag, font=f("FRADM.TTF", 34)), 84), sag, font=f("FRADM.TTF", 34), fill=C["lacivert"])
    tm = tr_baslik(tarih_metni(sayi_tarihi(no)))
    d.text((W - 64 - d.textlength(tm, font=f("FRABK.TTF", 26)), 132), tm, font=f("FRABK.TTF", 26), fill=C["gri"])
    d.line([64, 230, W - 64, 230], fill=C["lacivert"], width=2)
    d.line([64, 1740, W - 64, 1740], fill=(220, 224, 230), width=2)
    orta(d, 1766, "Her gün 18.30'da yeni sayı", f("GeorgiaPro-Italic.ttf", 42), C["lacivert"])
    orta(d, 1826, "0552 208 98 81  ·  0552 208 98 82", f("FRADM.TTF", 38), C["turuncu"])
    orta(d, 1878, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f("FRABK.TTF", 28), C["gri"])


def c_on(no, ic):
    im = Image.new("RGB", (W, H), C["kagit"])
    d = ImageDraw.Draw(im)
    c_kunye(d, no)
    d.text((64, 272), tr_baslik(ic["bolum"]), font=f("FRADM.TTF", 32), fill=C["turuncu"])
    y = 322
    for b in ic["baslik"]:
        for s in sar_metin(b, f("GeorgiaPro-Bold.ttf", 110), W - 128):
            d.text((64, y), s, font=f("GeorgiaPro-Bold.ttf", 110), fill=C["lacivert"])
            y += 118
    y += 16
    y = paragraf(d, 64, y, ic["spot"], f("GeorgiaPro-Italic.ttf", 40), C["gri"], W - 160, 50) + 36
    g = ic["grafik"]
    d.rounded_rectangle([64, y, W - 64, y + 380], 28, fill=C["pastel"][1])
    d.text((100, y + 26), tr_baslik(g["baslik"]), font=f("FRADM.TTF", 30), fill=C["lacivert"])
    # dikey sütun grafik
    en = max(v for _, v in g["veri"])
    n = len(g["veri"])
    sg = (W - 200) / n
    for i, (ad, v) in enumerate(g["veri"]):
        x = 100 + i * sg
        h = 200 * v / en
        d.rounded_rectangle([x + 14, y + 300 - h, x + sg - 14, y + 300], 10, fill=C["renkler"][i])
        orta(d, y + 300 - h - 40, str(v), f("FRADM.TTF", 28), C["lacivert"], x, x + sg)
        kisa = ad.split("/")[0][:6] + ("." if len(ad) > 6 else "")
        orta(d, y + 316, kisa, f("FRABK.TTF", 20), C["gri"], x, x + sg)
    y += 410
    gen = (W - 128 - 30) // 2
    for i, (bas, metin) in enumerate(ic["bolumler"][:2]):
        x = 64 + i * (gen + 30)
        d.text((x, y), tr_baslik(bas), font=f("FRADM.TTF", 30), fill=C["turuncu"])
        paragraf(d, x, y + 48, metin, f("georgia.ttf", 29), C["lacivert"], gen, 40)
    return im


def c_arka(no, a):
    im = Image.new("RGB", (W, H), C["kagit"])
    d = ImageDraw.Draw(im)
    c_kunye(d, no)
    d.text((64, 272), "Son Sayfa", font=f("FRADM.TTF", 32), fill=C["turuncu"])
    y = 330
    gen = (W - 128 - 40) // 3
    for i, (ad, gun) in enumerate(SINAVLAR):
        x = 64 + i * (gen + 20)
        d.rounded_rectangle([x, y, x + gen, y + 200], 24, fill=C["pastel"][i])
        orta(d, y + 22, ad if len(ad) <= 3 else tr_baslik(ad), f("FRADM.TTF", 28), C["renkler"][i * 1 if i else 0], x, x + gen)
        orta(d, y + 58, str((gun - sayi_tarihi(no)).days), f("GeorgiaPro-Bold.ttf", 96), C["lacivert"], x, x + gen)
        orta(d, y + 158, "gün kaldı", f("FRABK.TTF", 24), C["gri"], x, x + gen)
    y += 240
    for i, (bas, metin) in enumerate([("Günün Sorusu", a["soru"]), ("Dünkü Cevap", a["dunun_cevabi"]),
                                      ("Bu Hafta Deneme", a["deneme"][0]), ("Kadromuzdan", a["kadro"])]):
        satirlar = sar_metin(metin, f("georgia.ttf", 31), W - 128 - 72)
        yuk = 76 + 42 * len(satirlar) + 26
        d.rounded_rectangle([64, y, W - 64, y + yuk], 24, fill=C["pastel"][i])
        d.text((100, y + 22), bas, font=f("FRADM.TTF", 30), fill=C["renkler"][[0, 1, 2, 3][i]])
        yy = y + 70
        for s in satirlar:
            d.text((100, yy), s, font=f("georgia.ttf", 31), fill=C["lacivert"])
            yy += 42
        y += yuk + 22
    y += 20
    paragraf(d, 100, y, f"“{a['soz']}”", f("GeorgiaPro-Italic.ttf", 44), C["lacivert"], W - 200, 54)
    return im



# ------------------------------------------------------------------ D: DEFTER
D = dict(kagit=(255, 255, 255), kare=(214, 230, 245), kalem=(30, 50, 120), kirmizi=(220, 50, 50),
         notlar=[(255, 240, 140), (255, 205, 220), (200, 240, 200), (200, 225, 255)],
         renkler=[(230, 70, 60), (40, 120, 220), (30, 160, 90), (240, 160, 20), (150, 80, 200),
                  (20, 170, 190), (230, 90, 150), (120, 150, 40), (90, 100, 210)])


def d_zemin(no):
    im = Image.new("RGB", (W, H), D["kagit"])
    d = ImageDraw.Draw(im)
    for x in range(0, W, 40):
        d.line([x, 0, x, H], fill=D["kare"], width=1)
    for y in range(0, H, 40):
        d.line([0, y, W, y], fill=D["kare"], width=1)
    d.line([110, 0, 110, H], fill=(240, 150, 150), width=3)  # kenar boşluğu çizgisi
    d.text((140, 50), "Fen Bilimleri Gazetesi", font=f("segoeprb.ttf", 76), fill=D["kalem"])
    d.line([140, 160, 930, 168], fill=D["kirmizi"], width=6)
    d.text((140, 182), f"Sayı {no}  ·  {tr_kucuk(tarih_metni(sayi_tarihi(no)))}", font=f("segoepr.ttf", 32), fill=D["kirmizi"])
    d.rounded_rectangle([60, 1730, W - 60, 1890], 26, fill=D["notlar"][0])
    orta(d, 1742, "Her gün 18.30'da yeni sayı!", f("segoeprb.ttf", 40), D["kalem"])
    orta(d, 1800, "0552 208 98 81  ·  0552 208 98 82", f("FRADM.TTF", 40), D["kirmizi"])
    orta(d, 1852, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f("FRABK.TTF", 26), D["kalem"])
    return im, d


def d_not(im, x, y, gen, bas, metin, renk, aci=0):
    font = f("segoeui.ttf", 30)
    satir = sar_metin(metin, font, gen - 50)
    yuk = 80 + 40 * len(satir) + 24
    k = Image.new("RGBA", (gen, yuk), renk + (255,))
    kd = ImageDraw.Draw(k)
    kd.rectangle([gen / 2 - 60, 0, gen / 2 + 60, 18], fill=(255, 255, 255, 170))  # bant
    kd.text((24, 24), bas, font=f("segoeprb.ttf", 34), fill=D["kalem"])
    yy = 76
    for s_ in satir:
        kd.text((24, yy), s_, font=font, fill=(30, 30, 30))
        yy += 40
    if aci:
        k = k.rotate(aci, expand=True, resample=Image.BICUBIC)
    im.paste(k, (int(x), int(y)), k)
    return yuk


def d_on(no, ic):
    im, d = d_zemin(no)
    d.text((140, 258), tr_kucuk(ic["bolum"]), font=f("segoeprb.ttf", 36), fill=D["kirmizi"])
    y = 316
    for b in ic["baslik"]:
        for s_ in sar_metin(b, f("segoeprb.ttf", 82), W - 200):
            d.text((140, y), s_, font=f("segoeprb.ttf", 82), fill=D["kalem"])
            y += 108
    y = paragraf(d, 140, y + 6, ic["spot"], f("segoepr.ttf", 34), (80, 80, 80), W - 220, 46) + 24
    g = ic["grafik"]
    d.text((140, y), tr_kucuk(g["baslik"]) + ":", font=f("segoeprb.ttf", 34), fill=D["kalem"])
    y += 60
    en = max(v for _, v in g["veri"])
    for i, (ad, v) in enumerate(g["veri"]):
        d.text((140, y), ad, font=f("segoeui.ttf", 28), fill=(30, 30, 30))
        d.rounded_rectangle([420, y + 6, 420 + 440 * v / en, y + 34], 12, fill=D["renkler"][i])
        d.text((430 + 440 * v / en, y - 4), str(v), font=f("segoeprb.ttf", 32), fill=D["kalem"])
        y += 44
    y += 24
    gen = (W - 140 - 60 - 30) // 2
    for i, (bas, metin) in enumerate(ic["bolumler"][:2]):
        d_not(im, 140 + i * (gen + 30), y, gen, tr_baslik(bas), metin, D["notlar"][i + 1], aci=(-1.5 if i == 0 else 1.5))
    return im


def d_arka(no, a):
    im, d = d_zemin(no)
    d.text((140, 258), "son sayfa", font=f("segoeprb.ttf", 40), fill=D["kirmizi"])
    y = 330
    gen = (W - 140 - 60 - 40) // 3
    for i, (ad, gun) in enumerate(SINAVLAR):
        x = 140 + i * (gen + 20)
        d.ellipse([x + 10, y, x + gen - 10, y + gen - 20], outline=D["renkler"][i], width=7)
        orta(d, y + 26, ad, f("FRADM.TTF", 24), D["renkler"][i], x, x + gen)
        orta(d, y + 52, str((gun - sayi_tarihi(no)).days), f("segoeprb.ttf", 76), D["kalem"], x, x + gen)
        orta(d, y + 160, "gün", f("segoepr.ttf", 26), D["kalem"], x, x + gen)
    y += gen + 20
    for i, (bas, metin) in enumerate([("Günün sorusu", a["soru"]), ("Dünkü cevap", a["dunun_cevabi"]),
                                      ("Bu hafta deneme", a["deneme"][0]), ("Kadromuzdan", a["kadro"])]):
        y += d_not(im, 150 + (20 if i % 2 else 0), y, W - 230, bas, metin, D["notlar"][i], aci=(1 if i % 2 else -1)) + 22
    paragraf(d, 150, y + 10, f"“{a['soz']}”", f("segoeprb.ttf", 38), D["kirmizi"], W - 240, 52)
    return im


# ------------------------------------------------------------------ E: BÜLTEN
E = dict(kagit=(255, 255, 255), mavi=(0, 82, 160), sari=(255, 200, 0), siyah=(20, 20, 20), gri=(105, 105, 105),
         acik=(238, 243, 250),
         renkler=[(0, 82, 160), (255, 160, 0), (0, 160, 120), (220, 50, 60), (120, 80, 200),
                  (0, 170, 210), (230, 100, 150), (110, 140, 50), (80, 90, 200)])


def e_kunye(d, no):
    d.rectangle([0, 0, W, 200], fill=E["mavi"])
    d.text((64, 40), "FEN BİLİMLERİ", font=f("bahnschrift.ttf", 92), fill=(255, 255, 255))
    d.rectangle([64, 146, 330, 184], fill=E["sari"])
    d.text((76, 148), "GÜNLÜK BÜLTEN", font=f("FRADM.TTF", 28), fill=E["siyah"])
    sag = f"#{no:03d}"
    d.text((W - 64 - d.textlength(sag, font=f("FRAHV.TTF", 72)), 48), sag, font=f("FRAHV.TTF", 72), fill=E["sari"])
    tm = tarih_metni(sayi_tarihi(no))
    d.text((W - 64 - d.textlength(tm, font=f("FRADM.TTF", 24)), 148), tm, font=f("FRADM.TTF", 24), fill=(255, 255, 255))
    d.rectangle([0, 200, W, 212], fill=E["sari"])
    d.rectangle([0, 1740, W, H], fill=E["acik"])
    d.rectangle([0, 1740, W, 1752], fill=E["mavi"])
    orta(d, 1772, "HER GÜN 18.30'DA YENİ SAYI", f("FRAHV.TTF", 36), E["mavi"])
    orta(d, 1826, "0552 208 98 81  ·  0552 208 98 82", f("FRAHV.TTF", 40), E["siyah"])
    orta(d, 1878, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f("FRABK.TTF", 28), E["gri"])


def e_on(no, ic):
    im = Image.new("RGB", (W, H), E["kagit"])
    d = ImageDraw.Draw(im)
    e_kunye(d, no)
    d.rectangle([64, 250, 64 + d.textlength(ic["bolum"], font=f("FRAHV.TTF", 30)) + 36, 296], fill=E["siyah"])
    d.text((82, 254), ic["bolum"], font=f("FRAHV.TTF", 30), fill=E["sari"])
    y = 320
    for b in ic["baslik"]:
        for s_ in sar_metin(b, f("bahnschrift.ttf", 96), W - 128):
            d.text((64, y), s_, font=f("bahnschrift.ttf", 96), fill=E["siyah"])
            y += 104
    y = paragraf(d, 64, y + 8, ic["spot"], f("segoeui.ttf", 36), E["gri"], W - 128, 48) + 30
    # büyük rakam kartları
    g = ic["grafik"]
    toplam = sum(v for _, v in g["veri"])
    kart = [(str(toplam), "ÖĞRETMEN"), (str(len(g["veri"])), "BRANŞ"), (str(max(v for _, v in g["veri"])), "MATEMATİK")]
    gen = (W - 128 - 40) // 3
    for i, (r, e) in enumerate(kart):
        x = 64 + i * (gen + 20)
        d.rectangle([x, y, x + gen, y + 170], fill=E["renkler"][i])
        orta(d, y + 14, r, f("FRAHV.TTF", 96), (255, 255, 255), x, x + gen)
        orta(d, y + 124, e, f("FRADM.TTF", 28), (255, 255, 255), x, x + gen)
    y += 200
    # yatay yığılmış çubuk
    x = 64
    for i, (ad, v) in enumerate(g["veri"]):
        w_ = (W - 128) * v / toplam
        d.rectangle([x, y, x + w_ - 3, y + 40], fill=E["renkler"][i])
        x += w_
    y += 54
    x = 64
    for i, (ad, v) in enumerate(g["veri"]):
        t = ad.split("/")[0]
        tw = d.textlength(t, font=f("segoeui.ttf", 24)) + 40
        if x + tw > W - 64:
            x, y = 64, y + 34
        d.rectangle([x, y + 8, x + 16, y + 24], fill=E["renkler"][i])
        d.text((x + 22, y), t, font=f("segoeui.ttf", 24), fill=E["siyah"])
        x += tw + 10
    y += 60
    for i, (bas, metin) in enumerate(ic["bolumler"]):
        d.rectangle([64, y + 8, 82, y + 26], fill=E["renkler"][i])
        d.text((96, y), bas, font=f("FRAHV.TTF", 30), fill=E["mavi"])
        y = paragraf(d, 64, y + 44, metin, f("segoeui.ttf", 30), E["siyah"], W - 128, 40) + 22
    return im


def e_arka(no, a):
    im = Image.new("RGB", (W, H), E["kagit"])
    d = ImageDraw.Draw(im)
    e_kunye(d, no)
    d.rectangle([64, 250, 300, 296], fill=E["siyah"])
    d.text((82, 254), "SON SAYFA", font=f("FRAHV.TTF", 30), fill=E["sari"])
    y = 330
    for i, (ad, gun) in enumerate(SINAVLAR):
        kalan = (gun - sayi_tarihi(no)).days
        d.rectangle([64, y, W - 64, y + 90], fill=E["acik"])
        d.rectangle([64, y, 64 + 14, y + 90], fill=E["renkler"][i])
        d.text((100, y + 22), ad, font=f("FRAHV.TTF", 40), fill=E["siyah"])
        r = f"{kalan} GÜN"
        d.text((W - 96 - d.textlength(r, font=f("FRAHV.TTF", 52)), y + 14), r, font=f("FRAHV.TTF", 52), fill=E["renkler"][i])
        y += 106
    y += 14
    for i, (bas, metin) in enumerate([("GÜNÜN SORUSU", a["soru"]), ("DÜNKÜ CEVAP", a["dunun_cevabi"]),
                                      ("BU HAFTA DENEME", a["deneme"][0]), ("KADROMUZDAN", a["kadro"])]):
        d.text((64, y), bas, font=f("FRAHV.TTF", 32), fill=E["renkler"][i])
        y = paragraf(d, 64, y + 46, metin, f("segoeui.ttf", 31), E["siyah"], W - 128, 42) + 12
        d.line([64, y, W - 64, y], fill=(225, 225, 225), width=2)
        y += 22
    d.rectangle([64, y, W - 64, y + 140], fill=E["sari"])
    paragraf(d, 96, y + 24, f"“{a['soz']}”", f("segoeuib.ttf", 34), E["siyah"], W - 192, 46)
    return im

# ------------------------------------------------------------------ karşılaştırma
def etiketli(im, etiket):
    k = im.resize((360, 640))
    c = Image.new("RGB", (380, 720), (235, 235, 235))
    c.paste(k, (10, 70))
    d = ImageDraw.Draw(c)
    orta(d, 16, etiket, f("FRAHV.TTF", 34), (20, 20, 20), 0, 380)
    return c


def main():
    ic = json.loads((KOK / "icerik/on/hafta-02.json").read_text(encoding="utf-8"))
    a = json.loads((KOK / "icerik/arka/sayi-002.json").read_text(encoding="utf-8"))
    cikis = Path(sys.argv[1])
    a_on, a_arka = Image.open(cikis / "k-on.png").convert("RGB"), Image.open(cikis / "k-26.png").convert("RGB")
    sayfalar = {"A": (a_on, a_arka), "B": (b_on(2, ic), b_arka(2, a)), "C": (c_on(2, ic), c_arka(2, a)),
                "D": (d_on(2, ic), d_arka(2, a)), "E": (e_on(2, ic), e_arka(2, a))}
    ad = {"A": "A · KLASİK", "B": "B · MANŞET", "C": "C · MODERN", "D": "D · DEFTER", "E": "E · BÜLTEN"}
    for k, (o, r) in sayfalar.items():
        o.save(cikis / f"secenek-{k}-on.png")
        r.save(cikis / f"secenek-{k}-arka.png")
    for yuz, idx in (("on", 0), ("arka", 1)):
        tuval = Image.new("RGB", (380 * 5, 720), (235, 235, 235))
        for i, k in enumerate("ABCDE"):
            tuval.paste(etiketli(sayfalar[k][idx], ad[k]), (380 * i, 0))
        tuval.save(cikis / f"karsilastirma-{yuz}.png")
    print("tamam")


if __name__ == "__main__":
    main()
