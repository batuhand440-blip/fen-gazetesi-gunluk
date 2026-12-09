"""Üç tasarımın ortak gövde parçaları: düz yazı (köşe/tefrika/özel), bulmaca, büyük sayaç.

Her parça verilen genişlikte şeffaf RGBA görsel döndürür; tasarım kendi yerine yapıştırır.
stil: dict(metin=(font, boy), kalin=font, sayi=font, yazi=renk, ikinci=renk, vurgu=renk,
           hucre=renk, kart=renk|None, ilk_harf=bool)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sablon import sar_metin  # noqa: E402

FONT = Path("C:/Windows/Fonts")
RENKLI = [(206, 17, 38), (0, 102, 178), (0, 150, 90), (245, 150, 0), (120, 60, 160),
          (0, 160, 190), (220, 70, 110), (110, 130, 40), (80, 80, 200)]


def tr_buyuk(m: str) -> str:
    return m.replace("i", "İ").replace("ı", "I").upper()


def f(ad, boy):
    return ImageFont.truetype(str(FONT / ad), boy)


def _orta(d, y, metin, font, renk, x0, x1):
    d.text((x0 + (x1 - x0 - d.textlength(metin, font=font)) / 2, y), metin, font=font, fill=renk)


def metin_blok(metin, gen, stil, alt=None, imza=None):
    """Gazete yazısı: ilk harf büyük (istenirse), satır aralığı ferah, altta not/imza."""
    ad, boy = stil["metin"]
    fm = f(ad, boy)
    sat = int(boy * 1.42)
    ic_x = 36 if stil.get("kart") else 0
    ig = gen - 2 * ic_x
    satirlar, ilk = [], None
    if stil.get("ilk_harf") and metin and metin[0].isalpha():
        ilk, metin = metin[0], metin[1:]
        fi = f(stil["kalin"], int(sat * 2.6))
        ilk_gen = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(ilk, font=fi)) + 14
        # ilk iki satır dar, kalanı tam genişlik
        kelimeler = metin.split(" ")
        dar, kalan = [], kelimeler  # ilk harf ~2.6 satır: ilk 3 satır dar
        for _ in range(3):
            s = sar_metin(" ".join(kalan), fm, ig - ilk_gen)
            if not s:
                break
            dar.append(s[0])
            kalan = " ".join(kalan).split(" ")[len(s[0].split(" ")):]
        satirlar = [(ilk_gen, x) for x in dar] + [(0, x) for x in sar_metin(" ".join(kalan), fm, ig)]
    else:
        satirlar = [(0, x) for x in sar_metin(metin, fm, ig)]
    ek = 0
    if alt:
        alt_s = sar_metin(alt, f(stil["kalin"], boy - 2), ig - 30)
        ek += 40 + len(alt_s) * sat
    if imza:
        ek += sat + 10
    yuk = 2 * ic_x + len(satirlar) * sat + ek + 10
    im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if stil.get("kart"):
        d.rounded_rectangle([0, 0, gen - 1, yuk - 1], 32, fill=stil["kart"])
    y = ic_x
    if ilk:
        d.text((ic_x, y - int(sat * 0.18)), ilk, font=f(stil["kalin"], int(sat * 2.6)), fill=stil["vurgu"])
    for x0, s in satirlar:
        d.text((ic_x + x0, y), s, font=fm, fill=stil["yazi"])
        y += sat
    if alt:
        y += 22
        d.rectangle([ic_x, y + 4, ic_x + 10, y + len(alt_s) * sat - 8], fill=stil["vurgu"])
        for s in alt_s:
            d.text((ic_x + 30, y), s, font=f(stil["kalin"], boy - 2), fill=stil["vurgu"])
            y += sat
    if imza:
        y += 10
        d.text((gen - ic_x - d.textlength(imza, font=f(stil["kalin"], boy - 6)), y), imza,
               font=f(stil["kalin"], boy - 6), fill=stil["ikinci"])
    return im


def bulmaca_blok(b, gen, stil):
    """KELİME AVI (izgara), ŞİFRE ÇÖZ (kutular), HARF KARIŞIKLIĞI / EKSİK HARFLER (satirlar)."""
    parcalar = []
    if "izgara" in b:
        n_s, n_k = len(b["izgara"]), len(b["izgara"][0])
        h = min(80, (gen - 20) // n_k)
        im = Image.new("RGBA", (gen, h * n_s + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x0 = (gen - h * n_k) // 2
        fh = f(stil["kalin"], int(h * 0.52))
        for r, satir in enumerate(b["izgara"]):
            for c, harf in enumerate(satir):
                x, y = x0 + c * h, 10 + r * h
                d.rectangle([x, y, x + h, y + h], fill=stil["hucre"], outline=stil["ikinci"], width=2)
                _orta(d, y + h * 0.2, harf, fh, stil["yazi"], x, x + h)
        parcalar.append(im)
        if b.get("alt"):
            parcalar.append(_etiketler(b["alt"].split(" · "), gen, stil))
    elif "kutular" in b:
        k = b["kutular"]
        h = min(150, (gen - 20) // max(len(k), 1) - 12)
        im = Image.new("RGBA", (gen, h * 2 + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        top = len(k) * (h + 12) - 12
        x0 = (gen - top) // 2
        for i, s in enumerate(k):
            x = x0 + i * (h + 12)
            d.rectangle([x, 0, x + h, h], fill=RENKLI[i % len(RENKLI)])
            _orta(d, h * 0.22, s, f(stil["kalin"], int(h * 0.42)), (255, 255, 255), x, x + h)
            d.rectangle([x, h + 20, x + h, h * 2 + 20], fill=stil["hucre"], outline=stil["ikinci"], width=3)
            _orta(d, h + 20 + h * 0.22, "?", f(stil["kalin"], int(h * 0.42)), stil["ikinci"], x, x + h)
        parcalar.append(im)
    else:
        fs = f(stil["kalin"], 62)
        sat = 124
        im = Image.new("RGBA", (gen, len(b["satirlar"]) * sat + 10), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, s in enumerate(b["satirlar"]):
            y = i * sat
            d.rounded_rectangle([0, y, gen - 1, y + sat - 18], 16, fill=stil["hucre"])
            d.rectangle([0, y, 14, y + sat - 18], fill=RENKLI[i % len(RENKLI)])
            _orta(d, y + 16, s.replace("→", "»"), fs, stil["yazi"], 0, gen)
        parcalar.append(im)
    ara = 30
    yuk = sum(p.height for p in parcalar) + ara * (len(parcalar) - 1)
    out = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    y = 0
    for p in parcalar:
        out.paste(p, (0, y), p)
        y += p.height + ara
    return out


def _etiketler(kelimeler, gen, stil):
    fk = f(stil["kalin"], 30)
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    # tek satıra sığsın diye gerekirse küçült (en fazla 22 pt)
    while fk.size > 22 and sum(d0.textlength(k, font=fk) + 44 for k in kelimeler) + 14 * (len(kelimeler) - 1) > gen:
        fk = f(stil["kalin"], fk.size - 1)
    satirlar, sat, gx = [[]], 0, 0
    for k in kelimeler:
        w = d0.textlength(k, font=fk) + 44
        if gx + w > gen and satirlar[-1]:
            satirlar.append([])
            gx = 0
        satirlar[-1].append((k, w))
        gx += w + 14
    im = Image.new("RGBA", (gen, len(satirlar) * 66), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    i = 0
    for r, s in enumerate(satirlar):
        top = sum(w for _, w in s) + 14 * (len(s) - 1)
        x = (gen - top) / 2
        for k, w in s:
            d.rounded_rectangle([x, r * 66, x + w, r * 66 + 52], 26, fill=RENKLI[i % len(RENKLI)])
            bb = d.textbbox((0, 0), k, font=fk)
            d.text((x + 22, r * 66 + 26 - (bb[1] + bb[3]) / 2), k, font=fk, fill=(255, 255, 255))
            x += w + 14
            i += 1
    return im


def buyuk_blok(ic, gen, stil):
    """Geri sayım günleri: dev rakam + alt yazı."""
    fb = f(stil["sayi"], 260)
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    yuk = 380
    im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if stil.get("kart"):
        d.rounded_rectangle([0, 0, gen - 1, yuk - 1], 40, fill=stil["vurgu"])
        renk, renk2 = (255, 255, 255), (255, 255, 255)
    else:
        d.rectangle([0, 0, gen - 1, yuk - 1], fill=stil["vurgu"])
        renk, renk2 = (255, 255, 255), (255, 255, 255)
    bb = d.textbbox((0, 0), ic["buyuk"], font=fb)
    yb = 290 - bb[3] if ic.get("buyuk_alt") else (yuk - (bb[3] - bb[1])) / 2 - bb[1]
    _orta(d, yb, ic["buyuk"], fb, renk, 0, gen)
    if ic.get("buyuk_alt"):
        _orta(d, 312, ic["buyuk_alt"].upper(), f(stil["kalin"], 40), renk2, 0, gen)
    return im


def govde_gorsel(ic, gen, stil):
    """İçerik türüne göre gövdeyi tek görselde topla (grafik/liste hariç)."""
    parcalar = []
    if ic.get("buyuk"):
        parcalar.append(buyuk_blok(ic, gen, stil))
    if ic.get("bulmaca"):
        parcalar.append(bulmaca_blok(ic["bulmaca"], gen, stil))
    if ic.get("metin"):
        parcalar.append(metin_blok(ic["metin"], gen, stil, alt=ic.get("alt"), imza=ic.get("imza")))
    elif ic.get("alt"):
        parcalar.append(metin_blok("", gen, dict(stil, ilk_harf=False), alt=ic["alt"]))
    ara = 40
    yuk = sum(p.height for p in parcalar) + ara * max(len(parcalar) - 1, 0)
    out = Image.new("RGBA", (gen, max(yuk, 1)), (0, 0, 0, 0))
    y = 0
    for p in parcalar:
        out.paste(p, (0, y), p)
        y += p.height + ara
    return out


def rakam_kutusu(r, gen, stil, yatay=False):
    """Büyük rakam kutusu (örn. 90 ETKİNLİK). Dikey: sol sütun; yatay: tam genişlik kart."""
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    fs = f(stil["sayi"], 170)
    while d0.textlength(r["sayi"], font=fs) > (gen * (0.42 if yatay else 0.9)) and fs.size > 60:
        fs = f(stil["sayi"], fs.size - 10)
    fa = f(stil["kalin"], 30)
    fn = f(stil["metin"][0], 30)
    if yatay:
        sol = int(gen * 0.45)
        not_s = sar_metin(r.get("not", ""), fn, gen - sol - 60) if r.get("not") else []
        yuk = max(250, 110 + 42 * len(not_s) + 40)
        im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, gen - 1, yuk - 1], 36, fill=stil.get("kart") or stil["hucre"])
        bb = d.textbbox((0, 0), r["sayi"], font=fs)
        _orta(d, (yuk - (bb[3] - bb[1])) / 2 - bb[1], r["sayi"], fs, stil["vurgu"], 0, sol)
        y = (yuk - (50 + 42 * len(not_s))) / 2
        d.text((sol, y), r["alt"], font=fa, fill=stil["yazi"])
        y += 50
        for s in not_s:
            d.text((sol, y), s, font=fn, fill=stil["ikinci"])
            y += 42
        return im
    not_s = sar_metin(r.get("not", ""), fn, gen - 40) if r.get("not") else []
    yuk = 260 + 70 + 42 * len(not_s) + 30
    im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if stil.get("kutu_zemin"):
        d.rectangle([0, 0, gen - 1, yuk - 1], fill=stil["kutu_zemin"])
    bb = d.textbbox((0, 0), r["sayi"], font=fs)
    _orta(d, 150 - (bb[1] + bb[3]) / 2, r["sayi"], fs, stil["vurgu"], 0, gen)
    _orta(d, 270, r["alt"], fa, stil["yazi"], 0, gen)
    y = 330
    for s in not_s:
        _orta(d, y, s, fn, stil["ikinci"], 0, gen)
        y += 42
    return im
