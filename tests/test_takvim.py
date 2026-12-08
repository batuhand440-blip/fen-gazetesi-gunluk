import csv
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "araclar"))
from takvim_olustur import plan_satirlari


def test_199_ardisik_gun():
    s = plan_satirlari()
    assert len(s) == 199
    for i, r in enumerate(s):
        assert r["sayi"] == i + 1
        assert r["tarih"] == (date(2026, 12, 9) + timedelta(days=i)).isoformat()


def test_ozel_gunler():
    s = {r["sayi"]: r for r in plan_satirlari()}
    assert "Bursluluk" in s[32]["konu"] and "Bursluluk" in s[33]["konu"]
    assert "LGS" in s[187]["konu"]
    assert "TYT" in s[193]["konu"] and "AYT" in s[194]["konu"]
    assert "Final" in s[199]["konu"]


def test_ic_sayfa_her_parca_bir_kez():
    s = plan_satirlari()
    for tur in ("kose", "tefrika", "bulmaca", "mevcut"):
        assert len([r for r in s if r["tur"] == tur]) == 38


def test_hazir_ancak_video_varsa(monkeypatch):
    import takvim_olustur as t
    monkeypatch.setattr(t, "video_var", lambda no: no <= 22)
    s = t.plan_satirlari()
    assert all(r["durum"] == "hazir" and r["aciklama"] for r in s[:22])
    assert all(r["durum"] == "bekliyor" and not r["aciklama"] for r in s[22:])


def test_bulmaca_aciklamasi_soruyu_icerir(monkeypatch):
    import takvim_olustur as t
    monkeypatch.setattr(t, "video_var", lambda no: True)
    s = {r["sayi"]: r for r in t.plan_satirlari()}
    assert "26'dır" in s[37]["aciklama"] and s[37]["durum"] == "hazir"
    assert "Kapıdan İçeri Adım At" in s[35]["konu"]
