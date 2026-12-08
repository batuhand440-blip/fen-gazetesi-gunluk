"""Üç tasarım dönüşümlü: Manşet (lacivert) → Modern → Klasik → Manşet ...

Her sayı önlü arkalı ~30 sn video + kapak JPG olarak üretilir.
Kullanım: python araclar/uc_tasarim.py --sayi 3 --on icerik/on/hafta-03.json --arka icerik/arka/sayi-003.json [--cikti ...]
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gazete  # noqa: E402
import manset_secenek as manset  # noqa: E402
import modern  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
SIRA = ["manset", "modern", "klasik"]   # Sayı 2 manşet, 3 modern, 4 klasik, 5 manşet ...
MUZIK = KOK / "muzik" / "gazete-uzun.m4a"
ON_SN, ARKA_SN, GECIS_SN = 14.0, 17.0, 0.8


def tasarim(no: int) -> str:
    return SIRA[(no - 2) % 3]


def _durgun_video(on_png: Path, arka_png: Path, cikti: Path, muzik: Path) -> None:
    """İki durağan sayfadan: hafif yakınlaşma + sayfa çevirme geçişi + müzik."""
    toplam = ON_SN + ARKA_SN - GECIS_SN

    def zoom(etiket, sure):
        n = int(sure * 30)
        return (f"scale=1620:2880,zoompan=z='1+0.012*on/{n}':d=1:x='iw/2-(iw/zoom/2)':"
                f"y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1[{etiket}]")

    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-loop", "1", "-framerate", "30", "-t", str(ON_SN), "-i", str(on_png),
         "-loop", "1", "-framerate", "30", "-t", str(ARKA_SN), "-i", str(arka_png),
         "-i", str(muzik),
         "-filter_complex",
         f"[0:v]{zoom('a', ON_SN)};[1:v]{zoom('b', ARKA_SN)};"
         f"[a]fade=t=in:st=0:d=0.5:color=white[a2];"
         f"[a2][b]xfade=transition=slideleft:duration={GECIS_SN}:offset={ON_SN - GECIS_SN},"
         f"fade=t=out:st={toplam - 0.6}:d=0.6[v];"
         f"[2:a]atrim=0:{toplam},afade=t=out:st={toplam - 2.5}:d=2.5,aresample=48000[m]",
         "-map", "[v]", "-map", "[m]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", str(cikti)],
        check=True)


def tasma_kontrol(im, ad: str, y0: int = 1700, y1: int = 1722) -> None:
    """Alt bandın hemen üstü boş olmalı; yazı taşarsa üretimi durdur."""
    rgb = im.convert("RGB")
    zemin = rgb.getpixel((5, 1712))
    for y in range(y0, y1, 3):
        for x in range(40, 1040, 4):
            if rgb.getpixel((x, y)) != zemin:
                raise ValueError(f"{ad}: içerik alt banda taşıyor (y={y})")


def durgun(sahne):
    """Klasik sahnenin son hâlini tek kare olarak verir (kontrol/kapak için)."""
    im = sahne.taban.copy()
    for o in sahne.ogeler:
        im.paste(o.img, (o.x, o.y), o.img)
    return im


def uret(no: int, on: dict, arka: dict, cikti: Path, muzik: Path = MUZIK) -> str:
    t = tasarim(no)
    kapak = cikti.with_name(f"kapak-{no:03d}.jpg")
    if t == "klasik":
        gazete.onlu_arkali(no, on, arka, cikti, muzik)
        gazete.kapak(no, on, kapak)
        return t
    if t == "manset":
        tema = manset.TEMALAR["M2"]
        on_im, arka_im = manset.on_sayfa(no, on, tema), manset.arka_sayfa(no, arka, tema)
    else:
        on_im, arka_im = modern.on_sayfa(no, on), modern.arka_sayfa(no, arka)
    tasma_kontrol(on_im, f"Sayı {no} ön")
    tasma_kontrol(arka_im, f"Sayı {no} arka")
    with tempfile.TemporaryDirectory() as td:
        o, a = Path(td) / "on.png", Path(td) / "arka.png"
        on_im.save(o)
        arka_im.save(a)
        _durgun_video(o, a, cikti, muzik)
    on_im.convert("RGB").save(kapak, quality=92)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sayi", type=int, required=True)
    ap.add_argument("--on", type=Path, required=True)
    ap.add_argument("--arka", type=Path, required=True)
    ap.add_argument("--cikti", type=Path)
    a = ap.parse_args()
    cikti = a.cikti or KOK / "medya" / f"sayi-{a.sayi:03d}.mp4"
    t = uret(a.sayi, json.loads(a.on.read_text(encoding="utf-8")),
             json.loads(a.arka.read_text(encoding="utf-8")), cikti)
    print("tamam", a.sayi, t, cikti)


if __name__ == "__main__":
    main()
