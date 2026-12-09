"""Manşet tarzının 5 renk/düzen çeşidi: ön ve son sayfa görselleri + karşılaştırma."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tasarim_secenek import KOK, SINAVLAR, H, W, f, orta, paragraf  # noqa: E402
from sablon import sar_metin  # noqa: E402
from govde import govde_gorsel, rakam_kutusu, tr_buyuk  # noqa: E402
from tarih import SON_SAYI, sayi_tarihi, tarih_metni  # noqa: E402

BEYAZ, SIYAH, GRI = (255, 255, 255), (17, 17, 17), (90, 90, 90)
CANLI = [(206, 17, 38), (0, 102, 178), (0, 150, 90), (245, 150, 0), (120, 60, 160),
         (0, 160, 190), (220, 70, 110), (110, 130, 40), (80, 80, 200)]

TEMALAR = {
    "M1": dict(ad="M1 · KIRMIZI", ana=(206, 17, 38), koyu=SIYAH, vurgu=(255, 214, 0), kunye="orta", sayac="daire"),
    "M2": dict(ad="M2 · LACİVERT", ana=(0, 51, 120), koyu=(255, 196, 0), vurgu=(255, 196, 0), kunye="sol", sayac="kare"),
    "M3": dict(ad="M3 · TURUNCU", ana=(240, 90, 20), koyu=SIYAH, vurgu=(255, 140, 50), kunye="orta", sayac="kare"),
    "M4": dict(ad="M4 · YEŞİL", ana=(0, 125, 85), koyu=(12, 45, 32), vurgu=(255, 210, 0), kunye="sol", sayac="daire"),
    "M5": dict(ad="M5 · SİYAH", ana=SIYAH, koyu=(206, 17, 38), vurgu=(206, 17, 38), kunye="sol", sayac="kare"),
}


def yazi_rengi(zemin):
    r, g, b = zemin
    return SIYAH if 0.299 * r + 0.587 * g + 0.114 * b > 150 else BEYAZ


def kunye(d, no, t):
    d.rectangle([0, 0, W, 250], fill=t["ana"])
    alt = f"{tarih_metni(sayi_tarihi(no))}   ·   SAYI {no}/{SON_SAYI}   ·   KEÇİÖREN"
    if t["kunye"] == "orta":
        orta(d, 26, "FEN BİLİMLERİ", f("FRAHV.TTF", 128), BEYAZ)
        orta(d, 168, "G  A  Z  E  T  E  S  İ", f("FRADM.TTF", 46), BEYAZ)
    else:
        d.text((56, 22), "FEN BİLİMLERİ", font=f("FRAHV.TTF", 116), fill=BEYAZ)
        gz = "GAZETESİ"
        fg = f("FRAHV.TTF", 44)
        gw = d.textlength(gz, font=fg)
        d.rectangle([60, 160, 60 + gw + 36, 222], fill=t["vurgu"] if t["ana"] != SIYAH else t["koyu"])
        d.text((78, 166), gz, font=fg, fill=yazi_rengi(t["vurgu"] if t["ana"] != SIYAH else t["koyu"]))
        no_m = f"{no:03d}"
        fn = f("FRAHV.TTF", 92)
        d.text((W - 60 - d.textlength(no_m, font=fn), 128), no_m, font=fn, fill=BEYAZ)
        d.text((W - 60 - d.textlength("SAYI", font=f("FRADM.TTF", 28)), 104), "SAYI",
               font=f("FRADM.TTF", 28), fill=BEYAZ)
    d.rectangle([0, 250, W, 310], fill=t["koyu"])
    orta(d, 262, alt, f("FRADM.TTF", 28), yazi_rengi(t["koyu"]))
    # alt bant
    d.rectangle([0, 1730, W, H], fill=SIYAH)
    if t["ana"] == SIYAH:
        d.rectangle([0, 1730, W, 1742], fill=t["koyu"])
    tel = t["vurgu"] if t["ana"] != SIYAH else (255, 214, 0)
    orta(d, 1752, "HER GÜN 18.30'DA YENİ SAYI", f("FRAHV.TTF", 40), BEYAZ)
    orta(d, 1816, "0552 208 98 81  ·  0552 208 98 82", f("FRADM.TTF", 44), tel)
    orta(d, 1872, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", f("FRABK.TTF", 30), (225, 225, 225))


def etiket(d, x, y, metin, t, boy=32):
    fe = f("FRAHV.TTF", boy)
    zemin = t["ana"]
    d.rectangle([x, y, x + d.textlength(metin, font=fe) + 40, y + boy + 18], fill=zemin)
    d.text((x + 20, y + 4), metin, font=fe, fill=BEYAZ)


def on_sayfa(no, ic, t):
    im = Image.new("RGB", (W, H), BEYAZ)
    d = ImageDraw.Draw(im)
    kunye(d, no, t)
    etiket(d, 64, 346, ic["bolum"], t)
    y = 420
    fb = f("FRAHV.TTF", 108)
    for b in ic["baslik"]:
        for s in sar_metin(tr_buyuk(b), fb, W - 128):
            d.text((64, y), s, font=fb, fill=SIYAH)
            y += 118
    y += 10
    spot_renk = t["ana"] if t["ana"] != SIYAH else t["koyu"]
    if ic.get("spot"):
        y = paragraf(d, 64, y, ic["spot"], f("FRADM.TTF", 38), spot_renk, W - 128, 48)
    y += 24
    d.line([64, y, W - 64, y], fill=SIYAH, width=3)
    y += 30
    gx0, gx1 = 64, 500
    if not (ic.get("grafik") or ic.get("liste") or ic.get("rakam")):
        stil = dict(metin=("georgia.ttf", 44), kalin="FRAHV.TTF", sayi="FRAHV.TTF", yazi=SIYAH, ikinci=GRI,
                    vurgu=spot_renk, hucre=(245, 245, 245), kart=None, ilk_harf=True)
        g = govde_gorsel(ic, W - 128, stil)
        im.paste(g, (64, y), g)
        return im
    if ic.get("grafik"):
        g = ic["grafik"]
        d.rectangle([gx0, y, gx1, y + 70 + 60 * len(g["veri"]) + 50], fill=(245, 245, 245))
        d.rectangle([gx0, y, gx1, y + 8], fill=spot_renk)
        d.text((gx0 + 20, y + 22), g["baslik"], font=f("FRAHV.TTF", 28), fill=SIYAH)
        yy = y + 80
        en = max(v for _, v in g["veri"])
        for i, (ad, v) in enumerate(g["veri"]):
            d.text((gx0 + 20, yy), ad, font=f("FRABK.TTF", 26), fill=SIYAH)
            bx = gx0 + 240
            d.rectangle([bx, yy + 4, bx + (gx1 - 60 - bx) * v / en, yy + 30], fill=CANLI[i])
            d.text((gx1 - 40, yy), str(v), font=f("FRAHV.TTF", 28), fill=SIYAH)
            yy += 60
        d.text((gx0 + 20, yy + 2), g["alt"], font=f("FRABK.TTF", 26), fill=GRI)
    elif ic.get("rakam"):
        st = dict(metin=("georgia.ttf", 30), kalin="FRAHV.TTF", sayi="FRAHV.TTF", yazi=SIYAH, ikinci=GRI,
                  vurgu=spot_renk, hucre=(245, 245, 245), kutu_zemin=(245, 245, 245))
        rk = rakam_kutusu(ic["rakam"], gx1 - gx0, st)
        d.rectangle([gx0, y, gx1, y + 8], fill=spot_renk)
        im.paste(rk, (gx0, y + 8), rk)
    else:
        l = ic["liste"]
        fm = f("FRADM.TTF", 30)
        sats = [sar_metin(m, fm, gx1 - gx0 - 110) for m in l["maddeler"]]
        kutu = 90 + sum(40 * len(x) + 34 for x in sats)
        d.rectangle([gx0, y, gx1, y + kutu], fill=(245, 245, 245))
        d.rectangle([gx0, y, gx1, y + 8], fill=spot_renk)
        d.text((gx0 + 20, y + 22), l["baslik"], font=f("FRAHV.TTF", 28), fill=SIYAH)
        yy = y + 80
        for i, sat in enumerate(sats):
            d.rectangle([gx0 + 20, yy, gx0 + 68, yy + 48], fill=CANLI[i % len(CANLI)])
            orta(d, yy + 2, str(i + 1), f("FRAHV.TTF", 34), BEYAZ, gx0 + 20, gx0 + 68)
            k = yy + 6 if len(sat) == 1 else yy - 2
            for satir in sat:
                d.text((gx0 + 86, k), satir, font=fm, fill=SIYAH)
                k += 40
            yy += 40 * len(sat) + 34
    sx, sy = 530, y
    for i, (bas, metin) in enumerate(ic["bolumler"]):
        d.rectangle([sx, sy + 6, sx + 10, sy + 40], fill=CANLI[i + 1])
        d.text((sx + 22, sy), bas, font=f("FRAHV.TTF", 30), fill=SIYAH)
        sy = paragraf(d, sx, sy + 48, metin, f("georgia.ttf", 31), SIYAH, W - 64 - sx, 42) + 28
    return im


def arka_sayfa(no, a, t):
    im = Image.new("RGB", (W, H), BEYAZ)
    d = ImageDraw.Draw(im)
    kunye(d, no, t)
    vurgu = t["ana"] if t["ana"] != SIYAH else t["koyu"]
    orta(d, 340, "SON SAYFA", f("FRAHV.TTF", 44), vurgu)
    y = 414
    aktif = [(ad, gun) for ad, gun in SINAVLAR if (gun - sayi_tarihi(no)).days > 0]
    gen = (W - 128 - 20 * (len(aktif) - 1)) // max(1, len(aktif))
    renkler = [vurgu, CANLI[1] if vurgu != CANLI[1] else CANLI[0], CANLI[2] if vurgu != CANLI[2] else CANLI[3]]
    if t["kunye"] == "sol" and t["vurgu"][0] == 255 and t["ana"] != SIYAH:
        renkler = [CANLI[0], t["ana"], CANLI[2]] if t["ana"][2] > t["ana"][0] else [t["ana"], CANLI[1], CANLI[2]]
    if len(aktif) < 3:
        renkler = renkler[3 - len(aktif):]
    for i, (ad, gun) in enumerate(aktif):
        x = 64 + i * (gen + 20)
        kalan = str((gun - sayi_tarihi(no)).days)
        if t["sayac"] == "daire" or False:
            d.ellipse([x + gen / 2 - 108, y, x + gen / 2 + 108, y + 216], fill=renkler[i])
            orta(d, y + 32, ad, f("FRAHV.TTF", 24), BEYAZ, x, x + gen)
            orta(d, y + 64, kalan, f("FRAHV.TTF", 88), BEYAZ, x, x + gen)
            orta(d, y + 164, "GÜN", f("FRAHV.TTF", 24), BEYAZ, x, x + gen)
        else:
            d.rectangle([x, y, x + gen, y + 216], fill=renkler[i])
            d.rectangle([x, y, x + gen, y + 50], fill=SIYAH)
            orta(d, y + 10, ad, f("FRAHV.TTF", 26), BEYAZ, x, x + gen)
            orta(d, y + 62, kalan, f("FRAHV.TTF", 96), BEYAZ, x, x + gen)
            orta(d, y + 172, "GÜN KALDI", f("FRAHV.TTF", 24), BEYAZ, x, x + gen)
    y += 256 if aktif else 0
    bloklar = [("GÜNÜN SORUSU", a["soru"], vurgu), ("DÜNKÜ CEVAP", a["dunun_cevabi"], CANLI[1])]
    if a.get("deneme"):
        bloklar.append(("BU HAFTA DENEME", a["deneme"][0], CANLI[2]))
    bloklar.append(("KADROMUZDAN", a["kadro"], CANLI[4]))
    for bas, metin, renk in bloklar:
        d.rectangle([64, y, 76, y + 44], fill=renk)
        d.text((92, y), bas, font=f("FRAHV.TTF", 34), fill=renk)
        y = paragraf(d, 64, y + 56, metin, f("georgia.ttf", 33), SIYAH, W - 128, 44) + 30
        d.line([64, y - 12, W - 64, y - 12], fill=(220, 220, 220), width=2)
    y += 10
    kutu = (255, 240, 200) if t["vurgu"] != (255, 140, 50) else (255, 228, 205)
    d.rectangle([64, y, W - 64, y + 150], fill=kutu)
    d.rectangle([64, y, 76, y + 150], fill=vurgu)
    paragraf(d, 104, y + 26, f"“{a['soz']}”", f("GeorgiaPro-BoldItalic.ttf", 36), SIYAH, W - 210, 48)
    return im


def etiketli(im, yazi):
    k = im.resize((360, 640))
    c = Image.new("RGB", (380, 720), (235, 235, 235))
    c.paste(k, (10, 70))
    orta(ImageDraw.Draw(c), 16, yazi, f("FRAHV.TTF", 32), (20, 20, 20), 0, 380)
    return c


def main():
    ic = json.loads((KOK / "icerik/on/hafta-02.json").read_text(encoding="utf-8"))
    a = json.loads((KOK / "icerik/arka/sayi-002.json").read_text(encoding="utf-8"))
    cikis = Path(sys.argv[1])
    sayfalar = {}
    for k, t in TEMALAR.items():
        sayfalar[k] = (on_sayfa(2, ic, t), arka_sayfa(2, a, t))
        sayfalar[k][0].save(cikis / f"manset-{k}-on.png")
        sayfalar[k][1].save(cikis / f"manset-{k}-arka.png")
    for yuz, idx in (("on", 0), ("arka", 1)):
        tuval = Image.new("RGB", (380 * 5, 720), (235, 235, 235))
        for i, k in enumerate(TEMALAR):
            tuval.paste(etiketli(sayfalar[k][idx], TEMALAR[k]["ad"]), (380 * i, 0))
        tuval.save(cikis / f"manset-karsilastirma-{yuz}.png")
    print("tamam")


if __name__ == "__main__":
    main()
