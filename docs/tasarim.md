# Fen Bilimleri Gazetesi · Günlük Seri — Tasarım Belgesi

Tarih: 8 Aralık 2026 · Durum: kullanıcı "hazırlıklara başla" dedi; Meta/Instagram kurulumu 9 Aralık'ta birlikte yapılacak.

## 1. Amaç
Kurumun Instagram hesabında **her gün bir yeni gazete sayısı** (tek video) yayınlamak. Başka bir hedef yok (kullanıcının sözü: "sadece günlük gazete olsun"). Hesaptaki mevcut paylaşımlara dokunulmaz; seri onların üstüne eklenir.

- **Hedefler:** 199 günlük kesintisiz seri; sınav ve özel günlere uygun içerik; her gün aynı saatte otomatik paylaşım.
- **Hedef dışı:** hikâye, anket, kaydırmalı gönderi, Öne Çıkanlar (eski plandaki haftalık düzen iptal).
- **Kaçınılacaklar:** kurum hakkında uydurma "haber"; telifli müzik; yanlış tarih/sınav bilgisi.

## 2. Takvim
- **Sayı 1:** 9 Aralık 2026 Çarşamba · **Sayı 199 (final):** 25 Haziran 2027 Cuma (karne/ders yılı sonu).
- **Saat:** her gün 19.00 (Türkiye). GitHub zamanlayıcısı 5–15 dk gecikebilir.

| Tarih | Sayı | İçerik |
|---|---|---|
| 9 Ara | 1 | Lansman: "Gazetemiz Yayında" |
| 31 Ara · 1 Oca | 23–24 | Yılbaşı, yeni yıl hedefleri |
| 2–8 Oca | 25–31 | Bursluluk geri sayımı (Son 7 gün … Son 1 gün) — motivasyon |
| 9 Oca Cmt | 32 | **Bursluluk sınavı 1. gün** |
| 10 Oca Paz | 33 | **Bursluluk 2. gün** + Çalışan Gazeteciler Günü |
| 11 Oca | 34 | "Sınav geride kaldı, teşekkürler" |
| 22 Oca | 45 | Karne (1. dönem) |
| 25 Oca–5 Şub | 48–59 | Yarıyıl tatili: dinlen, oku, kopma |
| 6 Şub | 60 | 6 Şubat depremleri — sade anma |
| 8 Şub | 62 | 2. dönem başlıyor + Ramazan başlangıcı |
| 1–7 Mar | 83–89 | Yeşilay Haftası |
| 8 Mar | 90 | Dünya Kadınlar Günü + Bayram arefesi |
| 9–11 Mar | 91–93 | Ramazan Bayramı |
| 12 Mar | 94 | İstiklal Marşı'nın kabulü |
| 18 Mar | 100 | Çanakkale Zaferi · 100. sayı |
| 29 Mar haftası | 111– | Kütüphane Haftası |
| 23 Nis | 136 | 23 Nisan |
| 9 May | 152 | Anneler Günü |
| 14 May → 13 Haz | 157–187 | LGS'ye son 30 gün (sayaç) |
| 15 May | 158 | Kurban Bayramı arefesi |
| 16–19 May | 159–162 | Kurban Bayramı (19 May = 19 Mayıs ile birleşik sayı) |
| 20 May → 19 Haz | 163–193 | YKS'ye son 30 gün (sayaç) |
| 13 Haz Paz | 187 | **LGS günü** |
| 19–20 Haz | 193–194 | **YKS (TYT / AYT-YDT)** · 20 Haz Babalar Günü |
| 25 Haz Cum | 199 | **Final:** karne, yıl kapanışı |

- Son 30 günde üst şeritte çift sayaç: "LGS'ye N gün · YKS'ye M gün"; içerik gün aşırı 8. sınıf / 12. sınıf-mezun.
- **Kurum denemeleri:** ayda bir, tarihleri Claude önerir; kullanıcı gerçek tarihleri verince takvimden değiştirilir. (Önerilen tarihler takvim dosyasında `deneme_onerisi` olarak işaretli.)
- Kaynaklar: ÖSYM (YKS 19–20 Haz), Diyanet (Ramazan 8 Şub, bayram 9–11 Mar; Kurban 16–19 May), MEB (ders yılı sonu 25 Haz). LGS 13 Haz tek kaynaklı — MEB kılavuzuyla doğrulanacak.

## 3. İçerik kaynağı
- **Kaynak A (yaklaşık 114 parça):** 38 haftalık serinin sayfaları (`bursluluk\fen-bilimleri-gazetesi-38-hafta-gorseller`: her hafta kapak, ön sayfa, iç sayfa, 1080×1350 PNG). Haber, köşe yazısı, tefrika, bulmaca günlere bölünür.
- **Kaynak B (yaklaşık 85 parça):** Claude'un yazdığı yeni metinler: motivasyon, çalışma taktikleri, LGS/YKS ipuçları, özel günler. Kullanıcıya **ay ay** onaya gelir.
- **Hızlı başlangıç (aşama 0):** İlk günler mevcut 38 videodan (`fen-bilimleri-gazetesi-38-hafta-videolar\hafta-XX.mp4`, 1080×1350, 19 sn, sessiz) beslenir: video 9:16 tuvalin ortasına yerleşir, üstte sayı/tarih şeridi, altta iletişim şeridi, müzik eklenir. Bilinen eksik: eski videoda "HAFTA XX/38" yazısı görünür. Yeni şablon hazır oldukça sonraki günler yeni tasarıma geçer. 31 Aralık'tan itibaren özel günler yeni şablondan üretilir.

## 4. Video
- 1080×1920, H.264, 30 fps, AAC 48 kHz stereo, ~20 sn, MP4. Instagram Reels sınırlarının içinde.
- Görünüm: mevcut gazete kimliği (koyu petrol zemin, krem/açık mavi, serif manşet), üstte "Fen Bilimleri Gazetesi · Sayı 032/199 · 9 Ocak 2027 Cumartesi" şeridi, altta telefon/web/@aktepefenbilimleri.
- Yeni şablon: HTML olarak kurulur, içerik veri dosyasından gelir, HTML'den videoya dönüştürülür. İlk 3 örnek kullanıcı onayına gelir.
- **Müzik:** Claude'un kodla ürettiği özgün, sakin piyano/celesta parçası (85–90 BPM); telifsiz. 2–3 varyasyon (normal, motivasyon, sınav günü).

## 5. Otomasyon
- **Akış:** GitHub Actions her gün 16.00 UTC (19.00 TR) çalışır → `takvim.csv`'de bugünün satırını bulur → videonun herkese açık adresini Instagram Graph API'ye Reels olarak verir (`media_type=REELS`, `share_to_feed=true`) → işlenmesini bekler → yayınlar → sonucu (medya kimliği/hata) takvime ve log'a yazar.
- **Barındırma:** kullanıcının GitHub hesabında herkese açık depo; videolar GitHub Pages'ten doğru `video/mp4` içerik türüyle sunulur (raw.githubusercontent içerik türü güvenilmez). Toplam ~300 MB.
- **Güvenlik:** erişim anahtarı ve hesap kimliği yalnızca GitHub Secrets'ta; depoda asla yok.
- **Dayanıklılık:** aynı gün iki kez paylaşmaz (takvimde `durum=paylasildi` kontrolü); hata olursa 3 kez dener, sonra iş başarısız olur → GitHub e-posta gönderir; anahtarın bitimine 10 gün kala uyarı.
- **Deneme modu:** `--deneme` ile hiçbir şey paylaşmadan bugünün satırını ve videonun erişilebilirliğini gösterir.
- **Kullanıcının bir kerelik işi (9 Aralık):** Instagram → Profesyonel hesap (İşletme veya Yaratıcı), Facebook sayfasına bağlama, Meta geliştirici uygulaması, uzun süreli anahtar, GitHub Secrets'a girme. Türkçe adım adım `KURULUM.md`.
- **Yedek:** otomasyon 9 Aralık 19.00'a yetişmezse Sayı 1 elle ya da Meta Business Suite zamanlayıcısıyla paylaşılır; takvimde elle `paylasildi` işaretlenir.

## 6. Kararlar (kullanıcının)
Günlük tek video · 9 Ara–25 Haz, 199 sayı · bursluluk 9–10 Oca · LGS/YKS dahil · özel günleri ve deneme tarihlerini Claude belirler · ilk günlerde mevcut videolar · her gün aynı saatte otomatik · mevcut paylaşımlar korunur.

## 7. Claude'un kararları (düzeltilebilir)
9:16 Reels · 19.00 · 199. sayı final · çift sayaç · kodla üretilen müzik · GitHub Actions + GitHub Pages · ay ay onay partileri · deneme tarih önerileri.

## 8. Yapımcıya kalanlar
Kaynak A parçalarının günlere dağıtımı; açıklama ve hashtag metinleri; şablonun ayrıntılı tasarımı (örnek onayıyla); müzik düzenlemesi.
