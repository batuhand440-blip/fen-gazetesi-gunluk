"""takvim.csv'den Excel raporu üretir: Gazete-Rapor.xlsx

Kullanım: python araclar/rapor.py
"""
import csv
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarih import AYLAR_AD, GUNLER_AD  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
CIKTI = KOK / "Gazete-Rapor.xlsx"
FONT = "Arial"
BASLIK_DOLGU = PatternFill("solid", fgColor="0B2E3A")
BASLIK_YAZI = Font(name=FONT, bold=True, color="FFFFFF")
NORMAL = Font(name=FONT, size=10)
KALIN = Font(name=FONT, size=10, bold=True)
INCE = Side(style="thin", color="BFBFBF")
KENAR = Border(bottom=INCE)

TUR_AD = {"mevcut": "Haber videosu (mevcut)", "kose": "Köşe yazısı", "tefrika": "Tefrika",
          "bulmaca": "Bulmaca", "ozel": "Özel gün / sınav", "ipucu": "Sınav ipucu"}
TUR_RENK = {"mevcut": "DDEBF7", "kose": "E2EFDA", "tefrika": "FFF2CC", "bulmaca": "FCE4D6",
            "ozel": "F8CBAD", "ipucu": "E4DFEC"}
DURUM_AD = {"hazir": "Hazır", "bekliyor": "Üretilecek", "paylasildi": "Paylaşıldı", "hata": "Hata"}
MUZIK_AD = {"gazete": "Gazete teması", "motivasyon": "Motivasyon", "sinav": "Sakin / anma"}


def baslik(ws, satir, basliklar, genislik):
    for i, (b, g) in enumerate(zip(basliklar, genislik), start=1):
        c = ws.cell(row=satir, column=i, value=b)
        c.fill, c.font = BASLIK_DOLGU, BASLIK_YAZI
        c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = g
    ws.row_dimensions[satir].height = 30


def takvim_sayfasi(wb, rows):
    ws = wb.create_sheet("Takvim")
    cols = ["Sayı", "Tarih", "Gün", "Ay", "Tür", "Konu", "İçerik kaynağı", "Müzik",
            "Sınav sayacı", "Durum", "Video dosyası", "Instagram açıklaması", "Not"]
    baslik(ws, 1, cols, [7, 12, 12, 10, 22, 50, 34, 15, 26, 12, 18, 60, 40])
    for i, r in enumerate(rows, start=2):
        t = date.fromisoformat(r["tarih"])
        vals = [int(r["sayi"]), t, GUNLER_AD[t.weekday()], AYLAR_AD[t.month - 1],
                TUR_AD[r["tur"]], r["konu"], r["kaynak"], MUZIK_AD.get(r["muzik"], r["muzik"]),
                r["sayac"], DURUM_AD.get(r["durum"], r["durum"]),
                f"medya/sayi-{int(r['sayi']):03d}.mp4", r["aciklama"], r["not"]]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=j, value=v)
            c.font = NORMAL
            c.border = KENAR
            c.alignment = Alignment(vertical="top", wrap_text=j in (6, 12, 13))
        ws.cell(row=i, column=2).number_format = "dd.mm.yyyy"
        ws.cell(row=i, column=5).fill = PatternFill("solid", fgColor=TUR_RENK[r["tur"]])
    son = len(rows) + 1
    ws.conditional_formatting.add(f"J2:J{son}", FormulaRule(formula=['$J2="Hazır"'], fill=PatternFill("solid", fgColor="C6EFCE")))
    ws.conditional_formatting.add(f"J2:J{son}", FormulaRule(formula=['$J2="Paylaşıldı"'], fill=PatternFill("solid", fgColor="9BC2E6")))
    ws.conditional_formatting.add(f"J2:J{son}", FormulaRule(formula=['$J2="Hata"'], fill=PatternFill("solid", fgColor="FFC7CE")))
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:M{son}"
    return son


def ozet_sayfasi(wb, son):
    ws = wb.active
    ws.title = "Özet"
    ws.column_dimensions["A"].width = 34
    for c in "BCDEFGHI":
        ws.column_dimensions[c].width = 14
    ws["A1"] = "Fen Bilimleri Gazetesi · Günlük Seri — Rapor"
    ws["A1"].font = Font(name=FONT, size=16, bold=True, color="0B2E3A")
    ws["A2"] = f"Oluşturulma: {date.today():%d.%m.%Y} · Kaynak: takvim.csv (tek gerçek kaynak)"
    ws["A2"].font = Font(name=FONT, size=9, italic=True, color="808080")

    bilgiler = [
        ("İlk sayı", "9 Aralık 2026 Çarşamba"),
        ("Son sayı (final)", "25 Haziran 2027 Cuma · karne günü"),
        ("Toplam sayı", f"=COUNTA(Takvim!A2:A{son})"),
        ("Paylaşım saati", "Her gün 18.30 (Türkiye) · otomatik"),
        ("Video ölçüsü", "1080×1920 (Reels) · 20 sn · müzikli"),
        ("Bursluluk sınavı", "9–10 Ocak 2027 (Sayı 32–33)"),
        ("LGS", "13 Haziran 2027 (Sayı 187) · MEB kılavuzuyla doğrulanacak"),
        ("YKS", "19–20 Haziran 2027 (Sayı 193–194) · ÖSYM"),
    ]
    r = 4
    for k, v in bilgiler:
        ws.cell(row=r, column=1, value=k).font = KALIN
        ws.cell(row=r, column=2, value=v).font = NORMAL
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="Duruma göre").font = Font(name=FONT, size=12, bold=True)
    r += 1
    baslik(ws, r, ["Durum", "Adet", "Oran"], [34, 14, 14])
    ilk = r + 1
    for d in ["Hazır", "Üretilecek", "Paylaşıldı", "Hata"]:
        r += 1
        ws.cell(row=r, column=1, value=d).font = NORMAL
        ws.cell(row=r, column=2, value=f'=COUNTIF(Takvim!$J$2:$J${son},A{r})').font = NORMAL
        c = ws.cell(row=r, column=3, value=f"=IF(SUM($B${ilk}:$B${ilk + 3})=0,0,B{r}/SUM($B${ilk}:$B${ilk + 3}))")
        c.font, c.number_format = NORMAL, "0.0%"

    r += 2
    ws.cell(row=r, column=1, value="Türe ve aya göre sayı adedi").font = Font(name=FONT, size=12, bold=True)
    r += 1
    aylar = ["Aralık", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran"]
    baslik(ws, r, ["Tür"] + aylar + ["Toplam"], [34] + [12] * 7 + [12])
    ust = r
    for tur in TUR_AD.values():
        r += 1
        ws.cell(row=r, column=1, value=tur).font = NORMAL
        for j, ay in enumerate(aylar, start=2):
            ws.cell(row=r, column=j, value=f'=COUNTIFS(Takvim!$E$2:$E${son},$A{r},Takvim!$D$2:$D${son},{get_column_letter(j)}${ust})').font = NORMAL
        ws.cell(row=r, column=9, value=f"=SUM(B{r}:H{r})").font = KALIN
    r += 1
    ws.cell(row=r, column=1, value="Toplam").font = KALIN
    for j in range(2, 10):
        L = get_column_letter(j)
        ws.cell(row=r, column=j, value=f"=SUM({L}{ust + 1}:{L}{r - 1})").font = KALIN

    r += 2
    ws.cell(row=r, column=1, value="Renkler (Takvim sayfası, Tür sütunu)").font = Font(name=FONT, size=12, bold=True)
    for k, ad in TUR_AD.items():
        r += 1
        c = ws.cell(row=r, column=1, value=ad)
        c.font, c.fill = NORMAL, PatternFill("solid", fgColor=TUR_RENK[k])


def ozel_sayfasi(wb, rows):
    ws = wb.create_sheet("Özel Günler")
    baslik(ws, 1, ["Sayı", "Tarih", "Gün", "Konu", "Sayaç", "Not"], [7, 12, 12, 60, 28, 45])
    i = 2
    for r in rows:
        if r["tur"] == "ozel" or "·" in r["konu"] and r["tur"] == "mevcut" and int(r["sayi"]) > 22:
            t = date.fromisoformat(r["tarih"])
            for j, v in enumerate([int(r["sayi"]), t, GUNLER_AD[t.weekday()], r["konu"], r["sayac"], r["not"]], 1):
                c = ws.cell(row=i, column=j, value=v)
                c.font, c.border = NORMAL, KENAR
            ws.cell(row=i, column=2).number_format = "dd.mm.yyyy"
            i += 1
    ws.freeze_panes = "A2"


def yapilacaklar_sayfasi(wb):
    ws = wb.create_sheet("Yapılacaklar")
    baslik(ws, 1, ["#", "İş", "Kim", "Ne zaman", "Durum", "Açıklama"], [5, 48, 12, 16, 14, 70])
    isler = [
        ("Tasarım belgesi ve plan", "Claude", "8 Ara", "Tamam", "docs/tasarim.md, docs/plan-hazirlik.md"),
        ("3 özgün müzik (gazete, motivasyon, sakin)", "Claude", "8 Ara", "Tamam", "muzik/ klasörü · kodla üretildi, telifsiz"),
        ("Sayı 1–22 videoları (mevcut videolardan)", "Claude", "8 Ara", "Tamam", "medya/sayi-001…022.mp4 · 9–30 Aralık"),
        ("199 günlük takvim + ilk 22 açıklama", "Claude", "8 Ara", "Tamam", "takvim.csv · bu rapor ondan üretiliyor"),
        ("Paylaşım programı + testler", "Claude", "8 Ara", "Tamam", "paylas.py · tüm testler geçiyor (21)"),
        ("GitHub otomasyonu + kurulum rehberi", "Claude", "8 Ara", "Tamam", ".github/workflows/paylas.yml · KURULUM.md"),
        ("Yeni gazete şablonu (köşe, tefrika, bulmaca, özel gün)", "Claude", "8 Ara", "Tamam", "araclar/sablon.py · müzik ve görünüm onaylandı"),
        ("Sayı 23–76 içerik + video (31 Ara – 22 Şub)", "Claude", "8 Ara", "Tamam", "Yılbaşı, bursluluk geri sayımı, sınav günleri, 6 Şubat anma dahil"),
        ("Instagram → İşletme hesabı", "Sen", "9 Ara", "Bekliyor", "KURULUM.md adım 1 (telefondan 2 dk)"),
        ("Meta uygulaması + erişim anahtarı", "Sen", "9 Ara", "Bekliyor", "KURULUM.md adım 2 (~15 dk)"),
        ("GitHub deposu + Pages + Secrets", "Birlikte", "9 Ara", "Bekliyor", "Herkese açık depo senin onayınla açılacak"),
        ("Deneme çalıştırması, sonra Sayı 1 yayında 19.00", "Birlikte", "9 Ara", "Bekliyor", "Yetişmezse Sayı 1 elle paylaşılır"),
        ("Sayı 77–199: iç sayfa 13–38 aktarımı + özel gün metinleri", "Claude", "Aralık–Ocak", "Bekliyor", "Her parti yayından en az 2 hafta önce hazır"),
        ("Kurum deneme tarihlerini bildir", "Sen", "Ocak", "Bekliyor", "Önerilenler: 27 Şub, 27 Mar, 24 Nis, 22 May"),
        ("Erişim anahtarını yenile", "Sen/Claude", "~60 günde bir", "Bekliyor", "KURULUM.md · iş çıktısı 10 gün önceden uyarır"),
    ]
    for i, (a, k, z, d, n) in enumerate(isler, start=2):
        for j, v in enumerate([i - 1, a, k, z, d, n], 1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.border = NORMAL, KENAR
            c.alignment = Alignment(vertical="top", wrap_text=True)
        renk = "C6EFCE" if d == "Tamam" else "FFEB9C"
        ws.cell(row=i, column=5).fill = PatternFill("solid", fgColor=renk)


def kaynaklar_sayfasi(wb):
    ws = wb.create_sheet("Kaynaklar")
    baslik(ws, 1, ["Bilgi", "Kaynak"], [50, 110])
    for i, (a, b) in enumerate([
        ("YKS 19–20 Haziran 2027", "https://osym.gov.tr/yks-19-20-haziran-2027de-yapilacak"),
        ("LGS 13 Haziran 2027 (tek kaynak, doğrulanacak)", "https://www.24saatgazetesi.com/lgs-tarihi-belli-oldu-mu-lgs-2027-ne-zaman-yapilacak-2027"),
        ("Ramazan 8 Şub, Ramazan Bayramı 9–11 Mart 2027", "https://www.milligazete.com.tr/2027-ramazan-ayi-ne-zaman-ilk-oruc-hangi-gun-diyanet-takvimiyle-sahur-kadir-gecesi-ve-bayram-tarihleri"),
        ("Kurban Bayramı 16–19 Mayıs 2027", "https://www.milligazete.com.tr/kurban-bayrami-2027de-ayin-kacinda-1-2-3-ve-4-gun-hangi-tarihlerde"),
        ("Ders yılı sonu 25 Haziran 2027, yarıyıl 25 Oca–5 Şub", "https://www.karar.com/guncel-haberler/meb-2026-2027-egitim-ogretim-yili-takvimini-acikladi-2053662"),
        ("Bursluluk sınavı 9–10 Ocak 2027", "Kullanıcının kararı"),
        ("Kurum deneme tarihleri", "Claude'un önerisi — gerçek tarihlerle değiştirilecek"),
    ], start=2):
        ws.cell(row=i, column=1, value=a).font = NORMAL
        ws.cell(row=i, column=2, value=b).font = NORMAL


def main():
    with (KOK / "takvim.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    wb = Workbook()
    son = takvim_sayfasi(wb, rows)
    ozet_sayfasi(wb, son)
    wb.move_sheet("Özet", offset=-1)
    ozel_sayfasi(wb, rows)
    yapilacaklar_sayfasi(wb)
    kaynaklar_sayfasi(wb)
    wb.active = 0
    wb.save(CIKTI)
    print(CIKTI)


if __name__ == "__main__":
    main()
