"""Yeni gazete şablonu: içerik dosyasından 9:16 hareketli sayı videosu üretir.

Türler: kose, tefrika, bulmaca (icerik/ic/hafta-XX.json), ozel / ipucu (icerik/ozel/sayi-XXX.json)
Kullanım: python araclar/sablon.py --bas 23 --son 34      (takvimdeki satırlar)
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sar import H, KREM, MAVI, W, ZEMIN, kimlik_ciz  # noqa: E402
from tarih import sayi_tarihi, tr_buyuk  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
FONT = Path("C:/Windows/Fonts")
FPS = 30
SURE = 20.0
SOLUK = 0.5  # bir öğenin belirme süresi (sn)

KAGIT = (241, 234, 216)
MUREKKEP = (22, 40, 48)
PETROL_KOYU = (7, 34, 44)
KART = (15, 58, 72)
SOLUK_MAVI = (60, 120, 140)
KUTU_X0, KUTU_X1 = 60, W - 60
GOVDE_Y0, GOVDE_Y1 = 310, 1640


def f(ad: str, boy: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT / ad), boy)


@dataclass
class Oge:
    img: Image.Image
    x: int
    y: int
    t0: float


class Sahne:
    def __init__(self, no: int, sayac: str, zemin_rengi=KART):
        self.taban = Image.new("RGB", (W, H), ZEMIN)
        kimlik_ciz(self.taban, no, sayi_tarihi(no), sayac)
        ImageDraw.Draw(self.taban).rectangle(
            [KUTU_X0 - 12, GOVDE_Y0, KUTU_X1 + 12, GOVDE_Y1], fill=zemin_rengi,
            outline=MAVI if zemin_rengi != KAGIT else SOLUK_MAVI, width=2)
        self.ogeler: list[Oge] = []
        self.t = 0.6

    # --- öğe ekleme yardımcıları -------------------------------------------------
    def ekle(self, img, x, y, ara=0.25):
        self.ogeler.append(Oge(img, x, y, self.t))
        self.t += ara

    def metin(self, metin, font, renk, x, y, aralik=0, ara=0.25) -> int:
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        gen = int(sum(d.textlength(c, font=font) for c in metin) + aralik * max(0, len(metin) - 1)) + 4
        asc, desc = font.getmetrics()
        im = Image.new("RGBA", (max(gen, 1), asc + desc + 4), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        cx = 0
        for c in (metin if aralik else [metin]):
            dd.text((cx, 0), c, font=font, fill=renk)
            cx += dd.textlength(c, font=font) + aralik
        if x == "orta":
            x = (W - im.width) // 2
        self.ekle(im, x, y, ara)
        return y + asc + desc

    def paragraf(self, metin, font, renk, x, y, genislik, satir, ara=0.28, orta=False) -> int:
        for s in sar_metin(metin, font, genislik):
            self.metin(s, font, renk, "orta" if orta else x, y, ara=ara)
            y += satir
        return y

    def cizgi(self, y, renk=MAVI, x0=KUTU_X0 + 20, x1=KUTU_X1 - 20, kalin=2):
        im = Image.new("RGBA", (x1 - x0, kalin), renk + (255,))
        self.ekle(im, x0, y, 0.1)

    def etiket(self, metin, y, zemin=MAVI, yazi=PETROL_KOYU, x=KUTU_X0 + 20) -> int:
        font = f("segoeuib.ttf", 30)
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        gen = int(sum(d.textlength(c, font=font) for c in metin) + 3 * (len(metin) - 1)) + 36
        im = Image.new("RGBA", (gen, 52), zemin + (255,))
        dd = ImageDraw.Draw(im)
        cx = 18
        for c in metin:
            dd.text((cx, 6), c, font=font, fill=yazi)
            cx += dd.textlength(c, font=font) + 3
        self.ekle(im, x, y, 0.3)
        return y + 52

    def ortala(self) -> None:
        """İçerik bloğunu gövde kutusunda dikeyde ortalar."""
        ust = min(o.y for o in self.ogeler)
        alt = max(o.y + o.img.height for o in self.ogeler)
        kayma = int((GOVDE_Y0 + GOVDE_Y1) / 2 - (ust + alt) / 2)
        kayma = max(kayma, GOVDE_Y0 + 40 - ust)
        for o in self.ogeler:
            o.y += kayma

    # --- video -----------------------------------------------------------------------
    def kaydet(self, cikti: Path, muzik: Path) -> None:
        cikti.parent.mkdir(parents=True, exist_ok=True)
        for o in self.ogeler:
            if o.y + o.img.height > GOVDE_Y1 - 8 and o.y < GOVDE_Y1:
                raise ValueError(f"Öğe çerçeveden taşıyor (y={o.y + o.img.height})")
        if self.t > SURE - 4:
            raise ValueError(f"Sahne çok uzun: öğeler {self.t:.1f} sn'ye kadar beliriyor")
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", str(muzik),
             "-filter_complex",
             f"[0:v]format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st={SURE - 0.6}:d=0.6[o];"
             f"[1:a]atrim=0:{SURE},afade=t=out:st={SURE - 2}:d=2,aresample=48000[a]",
             "-map", "[o]", "-map", "[a]", "-t", str(SURE),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
             "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000",
             "-movflags", "+faststart", str(cikti)],
            stdin=subprocess.PIPE)
        taban = self.taban.copy()
        bekleyen = sorted(self.ogeler, key=lambda o: o.t0)
        for kare in range(int(SURE * FPS)):
            t = kare / FPS
            while bekleyen and t >= bekleyen[0].t0 + SOLUK:
                o = bekleyen.pop(0)
                taban.paste(o.img, (o.x, o.y), o.img)
            etkin = [o for o in bekleyen if o.t0 <= t]
            cerceve = taban
            if etkin:
                cerceve = taban.copy()
                for o in etkin:
                    a = (t - o.t0) / SOLUK
                    a = a * a * (3 - 2 * a)
                    alfa = o.img.getchannel("A").point(lambda v, a=a: int(v * a))
                    cerceve.paste(o.img, (o.x, o.y + int((1 - a) * 14)), alfa)
            ff.stdin.write(cerceve.tobytes())
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("ffmpeg başarısız")


def sar_metin(metin: str, font, genislik: int) -> list[str]:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    satirlar, simdi = [], ""
    for kelime in metin.split():
        aday = f"{simdi} {kelime}".strip()
        if d.textlength(aday, font=font) <= genislik:
            simdi = aday
        else:
            satirlar.append(simdi)
            simdi = kelime
    if simdi:
        satirlar.append(simdi)
    return satirlar


# --- türler ---------------------------------------------------------------------------
X = KUTU_X0 + 20
GEN = KUTU_X1 - KUTU_X0 - 40


def sahne_kose(no, sayac, ic) -> Sahne:
    k = ic["kose"]
    s = Sahne(no, sayac)
    y = s.metin(tr_buyuk(k["etiket"]), f("segoeuib.ttf", 30), MAVI, X, GOVDE_Y0 + 40, aralik=4) + 18
    for satir in sar_metin(k["baslik"], f("georgiaz.ttf", 68), GEN):
        s.metin(satir, f("georgiaz.ttf", 68), KREM, X, y, ara=0.3)
        y += 84
    y += 14
    s.cizgi(y)
    y += 34
    y = s.paragraf(k["metin"], f("georgia.ttf", 46), KREM, X, y, GEN, 70, ara=0.42)
    y = max(y + 30, GOVDE_Y1 - 150)
    s.cizgi(y, SOLUK_MAVI, kalin=1)
    s.paragraf(f"“{ic['soz']}”", f("georgiai.ttf", 36), MAVI, X, y + 30, GEN, 50, orta=True)
    return s


def sahne_tefrika(no, sayac, ic) -> Sahne:
    t = ic["tefrika"]
    s = Sahne(no, sayac, KAGIT)
    cizim = ImageDraw.Draw(s.taban)
    for yy in range(GOVDE_Y0 + 334, GOVDE_Y1 - 90, 70):  # defter çizgileri, satır aralığıyla aynı
        cizim.line([KUTU_X0 + 10, yy + 58, KUTU_X1 - 10, yy + 58], fill=(214, 204, 182), width=1)
    cizim.line([KUTU_X0 + 70, GOVDE_Y0 + 2, KUTU_X0 + 70, GOVDE_Y1 - 2], fill=(214, 150, 140), width=2)
    x = KUTU_X0 + 100
    gen = KUTU_X1 - x - 30
    y = s.metin("TEFRİKA · DEFTERİN SON SAYFASI", f("segoeuib.ttf", 30), (20, 110, 130), x, GOVDE_Y0 + 40, aralik=4) + 16
    y = s.metin(f"{t['bolum']}. BÖLÜM", f("segoeuib.ttf", 34), MUREKKEP, x, y, aralik=3) + 6
    for satir in sar_metin(t["baslik"], f("georgiaz.ttf", 66), gen):
        s.metin(satir, f("georgiaz.ttf", 66), MUREKKEP, x, y, ara=0.3)
        y += 80
    y = GOVDE_Y0 + 330
    y = s.paragraf(t["metin"], f("georgia.ttf", 45), MUREKKEP, x, y + 4, gen, 70, ara=0.45)
    s.metin("Devamı bir sonraki bölümde · Kişi ve olaylar kurgudur.", f("georgiai.ttf", 30),
            (90, 100, 105), x, max(y + 24, GOVDE_Y1 - 70))
    return s


def sahne_bulmaca(no, sayac, ic, onceki) -> Sahne:
    b = ic["bulmaca"]
    s = Sahne(no, sayac)
    y = s.metin("BULMACA · GÜNÜN SORUSU", f("segoeuib.ttf", 30), MAVI, X, GOVDE_Y0 + 40, aralik=4) + 20
    y = s.etiket(b["tur"], y) + 20
    y = s.paragraf(b["yonerge"], f("georgiai.ttf", 36), KREM, X, y, GEN, 50) + 20
    if "izgara" in b:
        n = len(b["izgara"])
        hucre = 64
        im = Image.new("RGBA", (n * hucre + 2, n * hucre + 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fo = f("segoeuib.ttf", 32)
        for i, satir in enumerate(b["izgara"]):
            for j, c in enumerate(satir):
                d.rectangle([j * hucre, i * hucre, (j + 1) * hucre, (i + 1) * hucre], outline=SOLUK_MAVI, width=1)
                d.text((j * hucre + (hucre - d.textlength(c, font=fo)) / 2, i * hucre + 10), c, font=fo, fill=KREM)
        d.rectangle([0, 0, n * hucre, n * hucre], outline=MAVI, width=2)
        s.ekle(im, (W - im.width) // 2, y, 0.6)
        y += im.height + 20
        y = s.metin(b["alt"], f("segoeuib.ttf", 28), MAVI, "orta", y, aralik=2) + 20
    elif "kutular" in b:
        fo = f("segoeuib.ttf", 48)
        k = 110
        im = Image.new("RGBA", (len(b["kutular"]) * (k + 20), k + 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, c in enumerate(b["kutular"]):
            x0 = i * (k + 20)
            d.rectangle([x0, 0, x0 + k, k], outline=MAVI, width=3)
            d.text((x0 + (k - d.textlength(c, font=fo)) / 2, 22), c, font=fo, fill=KREM)
            d.line([x0 + 10, k + 45, x0 + k - 10, k + 45], fill=KREM, width=4)
        s.ekle(im, (W - im.width) // 2, y + 10, 0.6)
        y += im.height + 40
    else:
        for satir in b["satirlar"]:
            s.metin(satir, f("segoeuib.ttf", 50), KREM, X + 40, y, aralik=6, ara=0.45)
            y += 84
        y += 10
    y += 20
    s.cizgi(y, SOLUK_MAVI, kalin=1)
    y = s.etiket("GÜNÜN SORUSU", y + 30) + 16
    y = s.paragraf(ic["soru"], f("georgia.ttf", 42), KREM, X, y, GEN, 58) + 24
    y = s.etiket("GEÇEN BULMACANIN CEVAPLARI" if onceki else "OKURA NOT", y, KREM, PETROL_KOYU) + 14
    if onceki:
        cev = f"Bulmaca: {onceki['bulmaca']['cevap']} · Soru: {onceki['soru_cevap']}"
    else:
        cev = "Cevaplar bir sonraki bulmaca sayısında yayımlanır."
    s.paragraf(cev, f("georgia.ttf", 34), KREM, X, y, GEN, 46)
    s.ortala()
    return s


def sahne_ozel(no, sayac, oz) -> Sahne:
    s = Sahne(no, sayac)
    y = GOVDE_Y0 + 50
    y = s.metin(tr_buyuk(oz["etiket"]), f("segoeuib.ttf", 32), MAVI, "orta", y, aralik=5) + 30
    if oz.get("buyuk"):
        y = s.metin(oz["buyuk"], f("georgiab.ttf", 300), KREM, "orta", y - 40, ara=0.6) + 10
        if oz.get("buyuk_alt"):
            y = s.metin(tr_buyuk(oz["buyuk_alt"]), f("segoeuib.ttf", 46), MAVI, "orta", y, aralik=8) + 30
    for satir in sar_metin(oz["baslik"], f("georgiaz.ttf", 70), GEN):
        s.metin(satir, f("georgiaz.ttf", 70), KREM, "orta", y, ara=0.3)
        y += 88
    y += 10
    s.cizgi(y, x0=W // 2 - 120, x1=W // 2 + 120)
    y += 40
    y = s.paragraf(oz["metin"], f("georgia.ttf", 42), KREM, X, y, GEN, 62, ara=0.4, orta=True)
    if oz.get("alt"):
        s.paragraf(oz["alt"], f("georgiai.ttf", 38), MAVI, X, y + 50, GEN, 52, orta=True)
    s.ortala()
    return s


# --- takvimden üretim ---------------------------------------------------------------------
def ic_icerik(hafta: int) -> dict | None:
    p = KOK / "icerik" / "ic" / f"hafta-{hafta:02d}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def sahne_kur(r: dict) -> Sahne:
    no, tur, sayac = int(r["sayi"]), r["tur"], r["sayac"]
    if tur in ("kose", "tefrika", "bulmaca"):
        h = int(re.match(r"hafta-(\d+)", r["kaynak"]).group(1))
        ic = ic_icerik(h)
        if ic is None:
            raise FileNotFoundError(f"icerik/ic/hafta-{h:02d}.json yok")
        if tur == "kose":
            return sahne_kose(no, sayac, ic)
        if tur == "tefrika":
            return sahne_tefrika(no, sayac, ic)
        return sahne_bulmaca(no, sayac, ic, ic_icerik(h - 1) if h > 1 else None)
    p = KOK / "icerik" / "ozel" / f"sayi-{no:03d}.json"
    if not p.exists():
        raise FileNotFoundError(f"{p.relative_to(KOK)} yok")
    return sahne_ozel(no, sayac, json.loads(p.read_text(encoding="utf-8")))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bas", type=int, required=True)
    ap.add_argument("--son", type=int)
    ap.add_argument("--cikti", type=Path, default=KOK / "medya")
    a = ap.parse_args(argv)
    son = a.son or a.bas
    with (KOK / "takvim.csv").open(encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if a.bas <= int(r["sayi"]) <= son and r["tur"] != "mevcut"]
    for r in rows:
        no = int(r["sayi"])
        try:
            sahne_kur(r).kaydet(a.cikti / f"sayi-{no:03d}.mp4", KOK / "muzik" / f"{r['muzik']}.m4a")
            print(f"Sayı {no}: tamam ({r['tur']})")
        except (FileNotFoundError, ValueError) as e:
            print(f"Sayı {no}: ATLANDI - {e}")


if __name__ == "__main__":
    main()
