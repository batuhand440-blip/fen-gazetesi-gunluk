"""Beyaz kâğıt, gerçek gazete görünümlü şablon (örnek aşaması).

Kullanım: python araclar/gazete.py --sayi 2 --on icerik/on/hafta-02.json
Çıktı: medya/sayi-XXX.mp4 ve medya/kapak-XXX.jpg
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sablon  # noqa: E402
from sablon import Sahne, sar_metin  # noqa: E402
from sar import H, W  # noqa: E402
from tarih import SON_SAYI, sayi_tarihi, tarih_metni, tr_buyuk  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
FONT = Path("C:/Windows/Fonts")

KAGIT = (251, 249, 244)
MUREKKEP = (24, 24, 24)
GRI = (95, 95, 95)
CIZGI = (40, 40, 40)
KIRMIZI = (178, 34, 34)
RENKLER = [(31, 95, 139), (200, 80, 40), (46, 125, 80), (150, 60, 140), (215, 160, 30),
           (40, 140, 160), (190, 50, 70), (90, 110, 50), (110, 90, 170)]
X0, X1 = 64, W - 64


def f(ad, boy):
    return ImageFont.truetype(str(FONT / ad), boy)


def _aralikli(d, xy, metin, font, renk, aralik, orta=False):
    gen = sum(d.textlength(c, font=font) for c in metin) + aralik * (len(metin) - 1)
    x, y = xy
    if orta:
        x = (W - gen) / 2
    for c in metin:
        d.text((x, y), c, font=font, fill=renk)
        x += d.textlength(c, font=font) + aralik
    return gen


def kunye_ciz(im, no):
    """Gazete başlığı (künye) ve alt bilgi; her sayıda sabit."""
    d = ImageDraw.Draw(im)
    t = sayi_tarihi(no)
    ust = f"KEÇİÖREN / ANKARA   ·   {tarih_metni(t)}   ·   SAYI {no:03d}/{SON_SAYI}"
    _aralikli(d, (0, 54), ust, f("FRADM.TTF", 24), GRI, 2, orta=True)
    d.line([X0, 96, X1, 96], fill=CIZGI, width=1)
    yazi = "Fen Bilimleri Gazetesi"
    font = f("OLDENGL.TTF", 104)
    gen = d.textlength(yazi, font=font)
    d.text(((W - gen) / 2, 106), yazi, font=font, fill=MUREKKEP)
    d.line([X0, 236, X1, 236], fill=CIZGI, width=4)
    d.line([X0, 243, X1, 243], fill=CIZGI, width=1)
    _aralikli(d, (0, 254), "ÖZEL ÖĞRETİM KURUMLARI  ·  YENİ NESİL ILGAZ  ·  GÜNLÜK",
              f("FRADM.TTF", 22), MUREKKEP, 3, orta=True)
    d.line([X0, 290, X1, 290], fill=CIZGI, width=1)
    # alt bilgi
    d.line([X0, 1716, X1, 1716], fill=CIZGI, width=1)
    d.line([X0, 1722, X1, 1722], fill=CIZGI, width=3)
    a = "Her gün 18.30'da yeni sayı"
    fi = f("GeorgiaPro-Italic.ttf", 38)
    d.text(((W - d.textlength(a, font=fi)) / 2, 1744), a, font=fi, fill=MUREKKEP)
    tel = "0552 208 98 81  ·  0552 208 98 82"
    ft = f("FRADM.TTF", 40)
    d.text(((W - d.textlength(tel, font=ft)) / 2, 1800), tel, font=ft, fill=KIRMIZI)
    web = "@aktepefenbilimleri  ·  aktepefenbilimleri.com"
    fw = f("FRABK.TTF", 30)
    d.text(((W - d.textlength(web, font=fw)) / 2, 1856), web, font=fw, fill=GRI)


class GazeteSahne(Sahne):
    def __init__(self, no):
        self.taban = Image.new("RGB", (W, H), KAGIT)
        kunye_ciz(self.taban, no)
        self.ogeler = []
        self.t = 0.6


def cubuk_grafik(g, gen):
    """Renkli yatay çubuk grafik görseli."""
    satir = 68
    yuk = 70 + satir * len(g["veri"]) + 60
    im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _aralikli(d, (0, 0), g["baslik"], f("FRADM.TTF", 24), KIRMIZI, 2)
    d.line([0, 40, gen, 40], fill=CIZGI, width=2)
    en_cok = max(v for _, v in g["veri"])
    fl, fs = f("FRADM.TTF", 29), f("FRADM.TTF", 30)
    for i, (ad, v) in enumerate(g["veri"]):
        y = 62 + i * satir
        d.text((0, y), ad, font=fl, fill=MUREKKEP)
        bx0, bx1 = 254, gen - 56
        d.rectangle([bx0, y + 6, bx1, y + 28], fill=(236, 233, 226))
        d.rectangle([bx0, y + 6, bx0 + (bx1 - bx0) * v / en_cok, y + 28], fill=RENKLER[i % len(RENKLER)])
        d.text((gen - 40, y), str(v), font=fs, fill=MUREKKEP)
    d.text((0, yuk - 44), g["alt"], font=f("FRABK.TTF", 27), fill=(60, 60, 60))
    return im


def liste_kutusu(l, gen):
    """Numaralı renkli liste (grafik yerine)."""
    fm = f("GeorgiaPro-SemiBold.ttf", 33)
    satirlar = [sar_metin(m, fm, gen - 84) for m in l["maddeler"]]
    yuk = 70 + sum(46 * len(x) + 40 for x in satirlar)
    im = Image.new("RGBA", (gen, yuk), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _aralikli(d, (0, 0), l["baslik"], f("FRADM.TTF", 24), KIRMIZI, 2)
    d.line([0, 40, gen, 40], fill=CIZGI, width=2)
    y = 66
    for i, sat in enumerate(satirlar):
        renk = RENKLER[i % len(RENKLER)]
        d.ellipse([0, y, 56, y + 56], fill=renk)
        n = str(i + 1)
        fn = f("GeorgiaPro-CondBlack.ttf", 36)
        d.text((28 - d.textlength(n, font=fn) / 2, y + 4), n, font=fn, fill=(255, 255, 255))
        yy = y + 6 if len(sat) == 1 else y - 4
        for k in sat:
            d.text((76, yy), k, font=fm, fill=MUREKKEP)
            yy += 46
        y += 46 * len(sat) + 40
    return im


def sahne_on(no, ic):
    s = GazeteSahne(no)
    y = 318
    s.metin(f"— {ic['bolum']} —", f("FRADM.TTF", 30), KIRMIZI, "orta", y, aralik=4)
    y += 54
    fb = f("GeorgiaPro-CondBlack.ttf", 104)
    olc = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while max(olc.textlength(b, font=fb) for b in ic["baslik"]) > X1 - X0 - 40 and fb.size > 70:
        fb = f("GeorgiaPro-CondBlack.ttf", fb.size - 4)
    for b in ic["baslik"]:
        s.metin(b, fb, MUREKKEP, "orta", y, ara=0.35)
        y += 112
    y += 14
    s.cizgi(y, renk=CIZGI, x0=X0, x1=X1, kalin=2)
    y += 16
    if ic.get("spot"):
        y = s.paragraf(ic["spot"], f("GeorgiaPro-SemiBold.ttf", 36), (60, 60, 60), X0, y, X1 - X0, 48, orta=True)
        y += 10
        s.cizgi(y, renk=CIZGI, x0=X0, x1=X1, kalin=1)
    y += 34
    if not (ic.get("grafik") or ic.get("liste") or ic.get("rakam")):
        from govde import govde_gorsel
        stil = dict(metin=("GeorgiaPro-Regular.ttf", 44), kalin="GeorgiaPro-CondBlack.ttf",
                    sayi="GeorgiaPro-CondBlack.ttf", yazi=MUREKKEP, ikinci=GRI, vurgu=KIRMIZI,
                    hucre=(240, 236, 226), kart=None, ilk_harf=True)
        s.ekle(govde_gorsel(ic, X1 - X0, stil), X0, y, 0.6)
        return s
    # iki sütun: solda grafik, sağda bölümler, arada dikey çizgi
    sol_gen = 400
    if ic.get("grafik"):
        sol = cubuk_grafik(ic["grafik"], sol_gen)
    elif ic.get("rakam"):
        from govde import rakam_kutusu
        sol = rakam_kutusu(ic["rakam"], sol_gen, dict(metin=("GeorgiaPro-Italic.ttf", 30), kalin="FRADM.TTF",
                                                   sayi="GeorgiaPro-CondBlack.ttf", yazi=MUREKKEP, ikinci=GRI,
                                                   vurgu=KIRMIZI, hucre=(240, 236, 226)))
    else:
        sol = liste_kutusu(ic["liste"], sol_gen)
    s.ekle(sol, X0, y, 0.6)
    ara_x = X0 + sol_gen + 26
    s.ekle(Image.new("RGBA", (1, 1660 - y), CIZGI + (255,)), ara_x, y, 0.1)
    sx = ara_x + 26
    sg = X1 - sx
    sy = y
    for baslik, metin in ic["bolumler"]:
        s.metin(baslik, f("FRADM.TTF", 31), KIRMIZI, sx, sy, aralik=2, ara=0.3)
        sy += 46
        sy = s.paragraf(metin, f("GeorgiaPro-Regular.ttf", 35), MUREKKEP, sx, sy, sg, 49, ara=0.22)
        sy += 34
    return s


def kapak(no, ic, cikti):
    """Instagram kapak görseli: künye + büyük manşet."""
    im = Image.new("RGB", (W, H), KAGIT)
    kunye_ciz(im, no)
    d = ImageDraw.Draw(im)
    fb = f("GeorgiaPro-CondBlack.ttf", 132)
    y = 640
    _aralikli(d, (0, 480), f"— {ic['bolum']} —", f("FRADM.TTF", 40), KIRMIZI, 5, orta=True)
    for b in ic["baslik"]:
        for s in sar_metin(b, fb, X1 - X0):
            d.text(((W - d.textlength(s, font=fb)) / 2, y), s, font=fb, fill=MUREKKEP)
            y += 142
    y += 30
    d.line([W / 2 - 160, y, W / 2 + 160, y], fill=KIRMIZI, width=5)
    y += 40
    for s in sar_metin(ic.get("spot") or "", f("GeorgiaPro-Italic.ttf", 44), X1 - X0 - 80) if ic.get("spot") else []:
        fi = f("GeorgiaPro-Italic.ttf", 44)
        d.text(((W - d.textlength(s, font=fi)) / 2, y), s, font=fi, fill=GRI)
        y += 58
    sn = f"SAYI {no}"
    fs = f("FRADM.TTF", 64)
    d.text(((W - d.textlength(sn, font=fs)) / 2, 1560), sn, font=fs, fill=MUREKKEP)
    im.save(cikti, quality=92)


# ---------------------------------------------------------------- arka sayfa
SINAVLAR = [("BURSLULUK", date(2027, 1, 9), KIRMIZI), ("LGS", date(2027, 6, 13), (31, 95, 139)),
            ("YKS", date(2027, 6, 19), (46, 125, 80))]


def sayac_kutusu(ad, gun, renk, gen=300, yuk=150):
    im = Image.new("RGBA", (gen, yuk), renk + (255,))
    d = ImageDraw.Draw(im)
    fa, fg, fs = f("FRADM.TTF", 26), f("GeorgiaPro-CondBlack.ttf", 72), f("FRADM.TTF", 22)
    for metin, font, y in ((ad, fa, 12), (str(gun), fg, 36), ("GÜN KALDI", fs, 116)):
        d.text(((gen - d.textlength(metin, font=font)) / 2, y), metin, font=font, fill=(255, 255, 255))
    return im


def cerceveli_kutu(baslik, satirlar, gen, renk=KIRMIZI, font=None, satir_yuk=48):
    font = font or f("GeorgiaPro-Regular.ttf", 35)
    sarili = [s for m in satirlar for s in sar_metin(m, font, gen - 48)]
    yuk = 78 + satir_yuk * len(sarili) + 22
    im = Image.new("RGBA", (gen, yuk), KAGIT + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, gen - 1, yuk - 1], outline=CIZGI, width=2)
    d.rectangle([0, 0, gen - 1, 56], fill=renk)
    _aralikli(d, (24, 13), baslik, f("FRADM.TTF", 28), (255, 255, 255), 2)
    y = 74
    for s in sarili:
        d.text((24, y), s, font=font, fill=MUREKKEP)
        y += satir_yuk
    return im


def sahne_arka(no, arka):
    s = GazeteSahne(no)
    t = sayi_tarihi(no)
    y = 318
    s.metin("— SON SAYFA —", f("FRADM.TTF", 30), KIRMIZI, "orta", y, aralik=4)
    y += 60
    aktif = [(ad, gun, renk) for ad, gun, renk in SINAVLAR if (gun - t).days > 0]
    gen = (X1 - X0 - (len(aktif) - 1) * 26) // max(1, len(aktif))
    for i, (ad, gun, renk) in enumerate(aktif):
        s.ekle(sayac_kutusu(ad, (gun - t).days, renk, gen), X0 + i * (gen + 26), y, 0.3)
    y += (150 + 34) if aktif else 0
    kutular = [("GÜNÜN SORUSU", [arka["soru"]], KIRMIZI)]
    if arka.get("dunun_cevabi"):
        kutular.append(("DÜNKÜ SORUNUN CEVABI", [arka["dunun_cevabi"]], (31, 95, 139)))
    if arka.get("deneme"):
        kutular.append(("BU HAFTA DENEME", arka["deneme"], (46, 125, 80)))
    if arka.get("kadro"):
        kutular.append(("KADROMUZDAN", [arka["kadro"]], (150, 60, 140)))
    for baslik, satirlar, renk in kutular:
        im = cerceveli_kutu(baslik, satirlar, X1 - X0, renk)
        s.ekle(im, X0, y, 0.7)
        y += im.height + 26
    y += 10
    s.cizgi(y, renk=CIZGI, x0=X0 + 200, x1=X1 - 200, kalin=1)
    y += 24
    y = s.paragraf(f"“{arka['soz']}”", f("GeorgiaPro-SemiBoldItalic.ttf", 40), MUREKKEP, X0, y, X1 - X0 - 60, 50, orta=True)
    if arka.get("soz_kimden"):
        s.metin(arka["soz_kimden"], f("FRADM.TTF", 24), GRI, "orta", y + 6, aralik=2)
    return s


def onlu_arkali(no, on_ic, arka, cikti, muzik, on_sure=14.0, arka_sure=17.0, gecis=0.8):
    """Ön sayfa + sayfa çevirme + arka sayfa; tek video."""
    import subprocess
    import tempfile
    sablon.GOVDE_Y1 = 1690
    with tempfile.TemporaryDirectory() as td:
        on, ar = Path(td) / "on.mp4", Path(td) / "arka.mp4"
        sablon.SURE = on_sure
        sahne_on(no, on_ic).kaydet(on, muzik)
        sablon.SURE = arka_sure
        sahne_arka(no, arka).kaydet(ar, muzik)
        toplam = on_sure + arka_sure - gecis
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(on), "-i", str(ar), "-i", str(muzik),
             "-filter_complex",
             # ön sayfanın sonundaki kararmayı kırp, sayfa çevirir gibi sola kaydırarak geç
             f"[0:v]trim=0:{on_sure - 0.6},setpts=PTS-STARTPTS[a];[1:v]trim=0.4,setpts=PTS-STARTPTS[b];"
             f"[a][b]xfade=transition=slideleft:duration={gecis}:offset={on_sure - 0.6 - gecis}[v];"
             f"[2:a]atrim=0:{toplam},afade=t=out:st={toplam - 2.5}:d=2.5,aresample=48000[m]",
             "-map", "[v]", "-map", "[m]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", str(cikti)],
            check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sayi", type=int, required=True)
    ap.add_argument("--on", type=Path, required=True)
    ap.add_argument("--arka", type=Path)
    ap.add_argument("--cikti", type=Path)
    a = ap.parse_args()
    ic = json.loads(a.on.read_text(encoding="utf-8"))
    cikti = a.cikti or KOK / "medya" / f"sayi-{a.sayi:03d}.mp4"
    if a.arka:
        arka = json.loads(a.arka.read_text(encoding="utf-8"))
        onlu_arkali(a.sayi, ic, arka, cikti, KOK / "muzik" / "gazete-uzun.m4a")
    else:
        sablon.GOVDE_Y1 = 1690
        sahne_on(a.sayi, ic).kaydet(cikti, KOK / "muzik" / "gazete.m4a")
    kapak(a.sayi, ic, cikti.with_name(f"kapak-{a.sayi:03d}.jpg"))
    print("tamam", cikti)


if __name__ == "__main__":
    main()
