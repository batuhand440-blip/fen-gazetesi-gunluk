"""Sayı numarası ve Türkçe tarih metni."""
from datetime import date

ILK_GUN = date(2026, 12, 9)
SON_SAYI = 199
AYLAR = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ",
         "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"]
GUNLER = ["PAZARTESİ", "SALI", "ÇARŞAMBA", "PERŞEMBE", "CUMA", "CUMARTESİ", "PAZAR"]


def sayi_no(tarih: date) -> int:
    no = (tarih - ILK_GUN).days + 1
    if not 1 <= no <= SON_SAYI:
        raise ValueError(f"{tarih} seri dışında")
    return no


def sayi_tarihi(no: int) -> date:
    from datetime import timedelta
    return ILK_GUN + timedelta(days=no - 1)


def tarih_metni(tarih: date) -> str:
    return f"{tarih.day} {AYLAR[tarih.month - 1]} {tarih.year} {GUNLER[tarih.weekday()]}"

AYLAR_AD = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
            "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER_AD = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def tr_buyuk(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


def tr_kucuk(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def tr_baslik(s: str) -> str:
    """'KELİME AVI' -> 'Kelime Avı' (Türkçe kurallarıyla)."""
    return " ".join(k[:1] + tr_kucuk(k[1:]) for k in s.split())
