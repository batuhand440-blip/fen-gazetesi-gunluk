"""Mevcut 4:5 gazete videosunu 9:16 günlük sayı videosuna çevirir.

Kullanım: python araclar/sar.py KAYNAK.mp4 CIKTI.mp4 SAYI_NO [--muzik muzik/gazete.m4a]
"""
import argparse
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarih import SON_SAYI, sayi_tarihi, tarih_metni, tr_buyuk  # noqa: E402

W, H = 1080, 1920
VIDEO_Y = 300  # 1080x1350 video 300..1650
ZEMIN = (11, 46, 58)
KREM = (241, 234, 216)
MAVI = (111, 208, 230)
FONT = Path("C:/Windows/Fonts")


def _f(ad: str, boy: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT / ad), boy)


def _orta(d: ImageDraw.ImageDraw, y: int, metin: str, font, renk, aralik: int = 0) -> None:
    if aralik:
        genislik = sum(d.textlength(c, font=font) for c in metin) + aralik * (len(metin) - 1)
        x = (W - genislik) / 2
        for c in metin:
            d.text((x, y), c, font=font, fill=renk)
            x += d.textlength(c, font=font) + aralik
    else:
        d.text(((W - d.textlength(metin, font=font)) / 2, y), metin, font=font, fill=renk)


def kimlik_ciz(im: Image.Image, no: int, tarih: date, sayac: str = "") -> None:
    """Üst şerit (gazete adı, sayı, tarih, sayaç), çerçeve ve alt iletişim şeridi."""
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 25, H - 25], outline=MAVI, width=3)
    d.rectangle([34, 34, W - 35, H - 35], outline=(60, 120, 140), width=1)
    _orta(d, 70, "Fen Bilimleri Gazetesi", _f("georgiaz.ttf", 76), KREM)
    d.line([90, 178, W - 90, 178], fill=MAVI, width=2)
    ek = tr_buyuk(sayac) if sayac else "GÜNLÜK"
    _orta(d, 196, f"SAYI {no:03d}/{SON_SAYI}  ·  {ek}", _f("segoeuib.ttf", 34 if not sayac else 30), MAVI, aralik=3)
    _orta(d, 242, tarih_metni(tarih), _f("segoeuib.ttf", 30), KREM, aralik=3)
    alt = VIDEO_Y + 1350
    _orta(d, alt + 28, "Her gün 19.00'da yeni sayı", _f("georgiai.ttf", 40), KREM)
    _orta(d, alt + 92, "0552 208 98 81  ·  0552 208 98 82", _f("segoeuib.ttf", 32), MAVI)
    _orta(d, alt + 140, "@aktepefenbilimleri  ·  aktepefenbilimleri.com", _f("segoeui.ttf", 28), KREM)


def zemin_ciz(no: int, tarih: date, cikti: Path, sayac: str = "") -> None:
    im = Image.new("RGB", (W, H), ZEMIN)
    kimlik_ciz(im, no, tarih, sayac)
    im.save(cikti)


def sar(kaynak: Path, cikti: Path, no: int, muzik: Path, sayac: str = "") -> None:
    tarih = sayi_tarihi(no)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        png = Path(d) / "zemin.png"
        zemin_ciz(no, tarih, png, sayac)
        sure = 20.0
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-loop", "1", "-framerate", "30", "-i", str(png),
             "-i", str(kaynak), "-i", str(muzik),
             "-filter_complex",
             f"[1:v]fps=30,scale=1080:1350,tpad=stop_mode=clone:stop_duration=2[v];"
             f"[0:v][v]overlay=0:{VIDEO_Y}:shortest=0,format=yuv420p,"
             f"fade=t=in:st=0:d=0.4,fade=t=out:st={sure - 0.6}:d=0.6[o];"
             f"[2:a]atrim=0:{sure},afade=t=out:st={sure - 2}:d=2,aresample=48000[a]",
             "-map", "[o]", "-map", "[a]", "-t", str(sure),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000",
             "-movflags", "+faststart", str(cikti)],
            check=True,
        )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("kaynak", type=Path)
    ap.add_argument("cikti", type=Path)
    ap.add_argument("no", type=int)
    ap.add_argument("--muzik", type=Path, default=Path("muzik/gazete.m4a"))
    a = ap.parse_args(argv)
    sar(a.kaynak, a.cikti, a.no, a.muzik)
    print(a.cikti)
    return 0


if __name__ == "__main__":
    sys.exit(main())
