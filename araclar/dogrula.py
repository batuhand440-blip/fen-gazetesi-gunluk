"""medya/ altındaki videoları Instagram Reels ölçütlerine göre denetler.

Kullanım: python araclar/dogrula.py [--bas 1] [--son 199]
Çıkış kodu: sorun varsa 1.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def denetle(yol: Path) -> list[str]:
    if not yol.exists():
        return ["dosya yok"]
    v = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(yol)],
        capture_output=True, text=True, check=True).stdout)
    sorun = []
    vid = [s for s in v["streams"] if s["codec_type"] == "video"]
    aud = [s for s in v["streams"] if s["codec_type"] == "audio"]
    if not vid or (vid[0]["width"], vid[0]["height"]) != (1080, 1920):
        sorun.append("görüntü 1080x1920 değil")
    elif vid[0]["codec_name"] != "h264" or vid[0].get("pix_fmt") != "yuv420p":
        sorun.append("h264/yuv420p değil")
    if not aud or aud[0]["codec_name"] != "aac" or aud[0]["sample_rate"] != "48000":
        sorun.append("ses AAC 48 kHz değil")
    sure = float(v["format"]["duration"])
    if not 3 <= sure <= 90:
        sorun.append(f"süre {sure:.1f} sn")
    return sorun


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bas", type=int, default=1)
    ap.add_argument("--son", type=int, default=199)
    ap.add_argument("--eksik-say", action="store_true", help="olmayan dosyaları da sorun say")
    a = ap.parse_args(argv)
    hatali, tamam, yok = 0, 0, 0
    for no in range(a.bas, a.son + 1):
        yol = KOK / "medya" / f"sayi-{no:03d}.mp4"
        if not yol.exists() and not a.eksik_say:
            yok += 1
            continue
        s = denetle(yol)
        if s:
            hatali += 1
            print(f"Sayı {no}: {', '.join(s)}")
        else:
            tamam += 1
    print(f"Uygun: {tamam} · Sorunlu: {hatali} · Henüz yok: {yok}")
    return 1 if hatali else 0


if __name__ == "__main__":
    sys.exit(main())
