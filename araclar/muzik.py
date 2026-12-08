"""Özgün, telifsiz, sakin piyano + celesta + pad müziği üretir.

Kullanım: python araclar/muzik.py muzik/gazete.m4a [--sure 24] [--bpm 88] [--tohum 1]
"""
import argparse
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000


def nota(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def piyano(f: float, sure: float, guc: float = 1.0) -> np.ndarray:
    t = np.arange(int(SR * sure)) / SR
    ses = np.zeros_like(t)
    for k, a in enumerate([1.0, 0.45, 0.22, 0.12, 0.06, 0.03], start=1):
        ses += a * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.6 + 0.9 * k))
    atak = np.minimum(1, t / 0.006)
    return guc * ses * atak


def celesta(f: float, sure: float, guc: float = 1.0) -> np.ndarray:
    t = np.arange(int(SR * sure)) / SR
    ses = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 9)
    return guc * ses * np.exp(-t * 2.8) * np.minimum(1, t / 0.003)


def pad(fs: list[float], sure: float, guc: float = 1.0) -> np.ndarray:
    t = np.arange(int(SR * sure)) / SR
    ses = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs)
    zarf = np.minimum(1, t / 0.8) * np.minimum(1, (sure - t) / 0.8)
    return guc * ses * zarf / len(fs)


def ekle(iz: np.ndarray, ses: np.ndarray, bas: float) -> None:
    i = int(bas * SR)
    j = min(len(iz), i + len(ses))
    if i < len(iz):
        iz[i:j] += ses[: j - i]


# Do majör: I – V – vi – IV, sonra I – IV – V – I
AKORLAR = [
    [48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 53, 57, 60],
    [48, 55, 60, 64], [41, 53, 57, 60], [43, 55, 59, 62], [48, 55, 60, 64],
]
# akor tonlarından seçilen ezgi adayları (pentatonik, yumuşak)
EZGI_HAVUZU = [72, 74, 76, 79, 81, 84]


def uret(sure: float, bpm: float, tohum: int) -> np.ndarray:
    rng = np.random.default_rng(tohum)
    vurus = 60 / bpm
    olcu = 4 * vurus
    sol = np.zeros(int(SR * (sure + 3)))
    sag = np.zeros_like(sol)
    n_olcu = int(np.ceil(sure / olcu))
    for o in range(n_olcu):
        akor = AKORLAR[o % len(AKORLAR)]
        bas = o * olcu
        p = pad([nota(m) for m in akor[1:]], olcu + 0.4, 0.10)
        ekle(sol, p, bas); ekle(sag, p, bas)
        ekle(sol, piyano(nota(akor[0]), 3.0, 0.55), bas)
        ekle(sag, piyano(nota(akor[0]), 3.0, 0.45), bas)
        # arpej (sekizlik)
        for v in range(8):
            m = akor[1 + (v % 3)] + (12 if v >= 4 else 0)
            s = piyano(nota(m), 1.6, 0.22)
            ekle(sol, s * (0.8 if v % 2 else 1.0), bas + v * vurus / 2)
            ekle(sag, s * (1.0 if v % 2 else 0.8), bas + v * vurus / 2)
        # celesta ezgisi: ölçü başına 2–3 nota
        zamanlar = [0, 2] if o % 2 == 0 else [0, 1.5, 3]
        for z in zamanlar:
            m = int(rng.choice(EZGI_HAVUZU))
            c = celesta(nota(m), 1.8, 0.16)
            ekle(sol, c * 0.9, bas + z * vurus)
            ekle(sag, c * 1.1, bas + z * vurus)
    n = int(SR * sure)
    st = np.stack([sol[:n], sag[:n]], axis=1)
    t = np.arange(n) / SR
    zarf = np.minimum(1, t / 1.0) * np.minimum(1, (sure - t) / 2.0)
    st *= zarf[:, None]
    st /= np.max(np.abs(st)) + 1e-9
    return st * 0.8


def kaydet(st: np.ndarray, cikti: Path) -> None:
    cikti.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "m.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((st * 32767).astype(np.int16).tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000",
             "-c:a", "aac", "-b:a", "192k", str(cikti)],
            check=True,
        )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cikti", type=Path)
    ap.add_argument("--sure", type=float, default=24)
    ap.add_argument("--bpm", type=float, default=88)
    ap.add_argument("--tohum", type=int, default=1)
    a = ap.parse_args(argv)
    kaydet(uret(a.sure, a.bpm, a.tohum), a.cikti)
    print(a.cikti)
    return 0


if __name__ == "__main__":
    sys.exit(main())
