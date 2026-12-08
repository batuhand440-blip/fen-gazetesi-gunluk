import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "araclar"))
from tarih import sayi_no, sayi_tarihi, tarih_metni, tr_baslik, tr_buyuk


def test_sayi_no():
    assert sayi_no(date(2026, 12, 9)) == 1
    assert sayi_no(date(2027, 1, 9)) == 32
    assert sayi_no(date(2027, 6, 25)) == 199


def test_seri_disi():
    with pytest.raises(ValueError):
        sayi_no(date(2027, 6, 26))


def test_ters():
    assert sayi_tarihi(187) == date(2027, 6, 13)


def test_tarih_metni():
    assert tarih_metni(date(2027, 1, 9)) == "9 OCAK 2027 CUMARTESİ"
    assert tarih_metni(date(2026, 12, 9)) == "9 ARALIK 2026 ÇARŞAMBA"


def test_turkce_harf_donusumu():
    assert tr_baslik("KELİME AVI") == "Kelime Avı"
    assert tr_baslik("HARF KARIŞIKLIĞI") == "Harf Karışıklığı"
    assert tr_buyuk("bursluluğa 7 gün") == "BURSLULUĞA 7 GÜN"
    assert tr_buyuk("lgs'ye 30 gün") == "LGS'YE 30 GÜN"
