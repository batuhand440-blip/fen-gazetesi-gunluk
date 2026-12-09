"""C · Modern tasarım (yenilenmiş): tırnaksız okunaklı yazı, halka grafik, numaralı kartlar."""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tasarim_secenek import KOK, SINAVLAR, H, W, f, orta  # noqa: E402
from sablon import sar_metin  # noqa: E402
from govde import govde_gorsel, rakam_kutusu  # noqa: E402
from tarih import SON_SAYI, sayi_tarihi, tarih_metni  # noqa: E402

LACI = (15, 23, 42)       # koyu yazı
ARDUVAZ = (71, 85, 105)   # ikincil yazı
ZEMIN = (255, 255, 255)
KART = (243, 245, 250)
INDIGO = (79, 70, 229)
FOSFOR = (190, 242, 100)  # fosforlu kalem vurgusu
RENK = [(79, 70, 229), (236, 72, 153), (14, 165, 233), (245, 158, 11), (16, 185, 129),
        (239, 68, 68), (139, 92, 246), (20, 184, 166), (100, 116, 139)]

SIYAH_F, KALIN_F, YARI_F, NORMAL_F = "seguibl.ttf", "segoeuib.ttf", "seguisb.ttf", "segoeui.ttf"


def yaz(d, x, y, metin, font, renk, gen, satir):
    for s in sar_metin(metin, font, gen):
        d.text((x, y), s, font=font, fill=renk)
        y += satir
    return y


def kunye(d, no):
    # yuvarlak logo
    d.ellipse([64, 52, 184, 172], fill=INDIGO)
    orta(d, 74, "FB", f(SIYAH_F, 60), ZEMIN, 64, 184)
    d.text((210, 50), "Fen Bilimleri", font=f(SIYAH_F, 64), fill=LACI)
    d.text((212, 132), f"GAZETESİ  ·  SAYI {no}/{SON_SAYI}", font=f(YARI_F, 28), fill=INDIGO)
    tm = tarih_metni(sayi_tarihi(no))
    gun, *kalan = tm.split(" ")
    ft = f(KALIN_F, 26)
    yazi = tm
    gw = d.textlength(yazi, font=ft) + 44
    d.rounded_rectangle([64, 206, 64 + gw, 254], 24, fill=KART)
    d.text((86, 212), yazi, font=ft, fill=ARDUVAZ)
    # alt blok
    d.rounded_rectangle([40, 1726, W - 40, 1896], 40, fill=INDIGO)
    orta(d, 1744, "Her gün 18.30'da yeni sayı", f(YARI_F, 36), (224, 231, 255))
    orta(d, 1792, "0552 208 98 81  ·  0552 208 98 82", f(SIYAH_F, 44), ZEMIN)
    orta(d, 1852, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f(NORMAL_F, 26), (199, 210, 254))


def cip(d, x, y, metin, renk):
    fc = f(KALIN_F, 28)
    w = d.textlength(metin, font=fc) + 48
    d.rounded_rectangle([x, y, x + w, y + 52], 26, fill=renk)
    d.text((x + 24, y + 7), metin, font=fc, fill=ZEMIN)


def halka(d, cx, cy, r, kal, veri):
    top = sum(v for _, v in veri)
    a = -90
    for i, (_, v) in enumerate(veri):
        b = a + 360 * v / top
        d.arc([cx - r, cy - r, cx + r, cy + r], a + 1, b - 1, fill=RENK[i % len(RENK)], width=kal)
        a = b
    orta(d, cy - 56, str(top), f(SIYAH_F, 72), LACI, cx - r, cx + r)
    orta(d, cy + 24, "öğretmen", f(YARI_F, 22), ARDUVAZ, cx - r, cx + r)


def on_sayfa(no, ic):
    im = Image.new("RGB", (W, H), ZEMIN)
    d = ImageDraw.Draw(im)
    kunye(d, no)
    y = 300
    cip(d, 64, y, ic["bolum"].replace("İ", "İ"), RENK[1])
    y += 84
    fb = f(SIYAH_F, 88)
    ilk = True
    for b in ic["baslik"]:
        for s in sar_metin(b, fb, W - 128):
            if ilk:  # fosforlu kalem vurgusu
                d.rectangle([58, y + 62, 70 + d.textlength(s, font=fb), y + 104], fill=FOSFOR)
                ilk = False
            d.text((64, y), s, font=fb, fill=LACI)
            y += 108
    if ic.get("spot"):
        y = yaz(d, 64, y + 14, ic["spot"], f(NORMAL_F, 36), ARDUVAZ, W - 128, 48)
    y += 34
    if not (ic.get("grafik") or ic.get("liste") or ic.get("rakam")):
        stil = dict(metin=(NORMAL_F, 41), kalin=SIYAH_F, sayi=SIYAH_F, yazi=LACI, ikinci=ARDUVAZ,
                    vurgu=INDIGO, hucre=KART, kart=KART, ilk_harf=False)
        g = govde_gorsel(ic, W - 128, stil)
        im.paste(g, (64, y), g)
        return im
    if ic.get("grafik"):
        g = ic["grafik"]
        kart_yuk = 420
        d.rounded_rectangle([64, y, W - 64, y + kart_yuk], 36, fill=KART)
        d.text((100, y + 28), g["baslik"], font=f(KALIN_F, 28), fill=LACI)
        halka(d, 250, y + 236, 130, 40, g["veri"])
        lx, ly = 440, y + 90
        for i, (ad, v) in enumerate(g["veri"]):
            kol, sat = divmod(i, 5)
            x = lx + kol * 270
            yy = ly + sat * 58
            d.rounded_rectangle([x, yy + 8, x + 26, yy + 34], 8, fill=RENK[i % len(RENK)])
            d.text((x + 38, yy), f"{ad.split('/')[0]}  {v}", font=f(YARI_F, 28), fill=LACI)
    elif ic.get("rakam"):
        st = dict(metin=(NORMAL_F, 30), kalin=KALIN_F, sayi=SIYAH_F, yazi=LACI, ikinci=ARDUVAZ,
                  vurgu=INDIGO, hucre=KART, kart=KART)
        rk = rakam_kutusu(ic["rakam"], W - 128, st, yatay=True)
        im.paste(rk, (64, y), rk)
        kart_yuk = rk.height
    else:  # numaralı liste: iki sütunda renkli rozetler
        l = ic["liste"]
        m = l["maddeler"]
        sat_say = (len(m) + 1) // 2 if len(m) > 3 else len(m)
        kol_say = 2 if len(m) > 3 else 1
        kart_yuk = 96 + sat_say * 78
        d.rounded_rectangle([64, y, W - 64, y + kart_yuk], 36, fill=KART)
        d.text((100, y + 28), l["baslik"], font=f(KALIN_F, 28), fill=LACI)
        kg = (W - 128 - 72) // kol_say
        for i, md in enumerate(m):
            kol, sat = divmod(i, sat_say)
            x, yy = 100 + kol * kg, y + 88 + sat * 78
            d.rounded_rectangle([x, yy, x + 56, yy + 56], 18, fill=RENK[i % len(RENK)])
            orta(d, yy + 4, str(i + 1), f(SIYAH_F, 34), ZEMIN, x, x + 56)
            d.text((x + 76, yy + 6), md, font=f(YARI_F, 32), fill=LACI)
    y += kart_yuk + 34
    # numaralı kartlar
    for i, (bas, metin) in enumerate(ic["bolumler"]):
        d.text((64, y - 6), f"0{i + 1}", font=f(SIYAH_F, 56), fill=RENK[i % len(RENK)])
        d.text((160, y), bas.capitalize() if False else bas, font=f(KALIN_F, 32), fill=LACI)
        y = yaz(d, 160, y + 48, metin, f(NORMAL_F, 32), ARDUVAZ, W - 64 - 160, 44) + 26
    return im


def arka_sayfa(no, a):
    im = Image.new("RGB", (W, H), ZEMIN)
    d = ImageDraw.Draw(im)
    kunye(d, no)
    cip(d, 64, 300, "SON SAYFA", RENK[0])
    y = 384
    aktif = [(ad, gun) for ad, gun in SINAVLAR if (gun - sayi_tarihi(no)).days > 0]
    kayma = 3 - len(aktif)
    gen = (W - 128 - 20 * (len(aktif) - 1)) // max(1, len(aktif))
    for i, (ad, gun) in enumerate(aktif):
        i_r = i + kayma
        x = 64 + i * (gen + 20)
        kalan = (gun - sayi_tarihi(no)).days
        d.rounded_rectangle([x, y, x + gen, y + 300], 36, fill=KART)
        cx, cy, r = x + gen / 2, y + 140, 100
        d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(226, 232, 240), width=18)
        oran = max(0.04, 1 - kalan / 200)
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * oran, fill=RENK[[1, 0, 4][i_r]], width=18)
        orta(d, cy - 50, str(kalan), f(SIYAH_F, 66), LACI, x, x + gen)
        orta(d, cy + 22, "gün", f(YARI_F, 24), ARDUVAZ, x, x + gen)
        orta(d, y + 252, ad, f(KALIN_F, 28), RENK[[1, 0, 4][i_r]], x, x + gen)
    y += 336 if aktif else 0
    kartlar = [("Günün sorusu", a["soru"], RENK[1]), ("Dünkü cevap", a["dunun_cevabi"], RENK[2])]
    if a.get("deneme"):
        kartlar.append(("Bu hafta deneme", a["deneme"][0], RENK[4]))
    kartlar.append(("Kadromuzdan", a["kadro"], RENK[6]))
    for i, (bas, metin, renk) in enumerate(kartlar):
        satirlar = sar_metin(metin, f(NORMAL_F, 31), W - 128 - 140)
        yuk = 64 + 42 * len(satirlar) + 28
        d.rounded_rectangle([64, y, W - 64, y + yuk], 30, fill=KART)
        d.ellipse([92, y + 26, 152, y + 86], fill=renk)
        orta(d, y + 32, str(i + 1), f(SIYAH_F, 36), ZEMIN, 92, 152)
        d.text((176, y + 20), bas, font=f(KALIN_F, 30), fill=renk)
        yy = y + 64
        for s in satirlar:
            d.text((176, yy), s, font=f(NORMAL_F, 31), fill=LACI)
            yy += 42
        y += yuk + 20
    y += 14
    d.text((64, y - 30), "“", font=f(SIYAH_F, 140), fill=FOSFOR)
    yaz(d, 140, y + 10, a["soz"], f(KALIN_F, 40), INDIGO, W - 220, 52)
    return im


if __name__ == "__main__":
    ic = json.loads((KOK / "icerik/on/hafta-02.json").read_text(encoding="utf-8"))
    a = json.loads((KOK / "icerik/arka/sayi-002.json").read_text(encoding="utf-8"))
    cikis = Path(sys.argv[1])
    on_sayfa(2, ic).save(cikis / "C-on.png")
    arka_sayfa(2, a).save(cikis / "C-arka.png")
    print("tamam")
