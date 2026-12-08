"""Takvimdeki 'mevcut' türündeki hazır sayıların videolarını üretir.

Kullanım: python araclar/uret_mevcut.py [--bas 1] [--son 22]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sar import sar  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
KAYNAK = KOK.parent / "fen-bilimleri-gazetesi-38-hafta-videolar"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bas", type=int, default=1)
    ap.add_argument("--son", type=int, default=200)
    a = ap.parse_args(argv)
    with (KOK / "takvim.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        no = int(r["sayi"])
        if r["tur"] != "mevcut" or not a.bas <= no <= a.son:
            continue
        h = re.match(r"hafta-(\d+)\.mp4", r["kaynak"]).group(1)
        cikti = KOK / "medya" / f"sayi-{no:03d}.mp4"
        sar(KAYNAK / f"hafta-{h}.mp4", cikti, no, KOK / "muzik" / f"{r['muzik']}.m4a", r["sayac"])
        print(f"Sayı {no} <- hafta-{h}")


if __name__ == "__main__":
    main()
