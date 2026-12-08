# Günlük Gazete — Hazırlık ve Otomasyon Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** 9 Aralık 19.00'da Sayı 1'in otomatik paylaşılabilmesi için müzik, ilk 22 günün videoları, 199 satırlık takvim ve paylaşım otomasyonunu hazır etmek.

**Architecture:** Python betikleri (ffmpeg çağırır) videoları üretir; `takvim.csv` tek kaynak; `paylas.py` Instagram Graph API ile Reels yayınlar; GitHub Actions günlük çalıştırır, GitHub Pages videoları sunar.

**Tech Stack:** Python 3.13 (+ numpy, requests, pytest), ffmpeg 9.1, GitHub Actions/Pages, Instagram Graph API v21+.

**Spec:** `docs/tasarim.md`

## Global Constraints
- Video: 1080×1920, H.264 yuv420p, 30 fps, AAC 48 kHz stereo, MP4 (`+faststart`).
- Sayı 1 = 2026-12-09, Sayı 199 = 2027-06-25; paylaşım 19.00 Europe/Istanbul (16:00 UTC).
- Şerit metni: `FEN BİLİMLERİ GAZETESİ · SAYI 001/199` ve `9 ARALIK 2026 ÇARŞAMBA`.
- Alt şerit: `0552 208 98 81 · 0552 208 98 82 · @aktepefenbilimleri`.
- Renkler: zemin `#0b2e3a`, krem `#f1ead8`, açık mavi `#6fd0e6`; yazı tipi serif (Georgia/Times).
- Erişim anahtarı yalnızca ortam değişkeninden (`IG_TOKEN`, `IG_USER_ID`); depoya yazılmaz.
- Türkçe karakterler (İ, ş, ğ) videoda doğru görünmeli.

## Review Focus
- Aynı gün iş iki kez çalışırsa → ikinci çalıştırma paylaşmaz (`durum=paylasildi`).
- Bugüne ait satır yok ya da videosu hazır değil → paylaşmadan anlaşılır hata ile çıkar (kod 1).
- Instagram konteyneri `ERROR` döner veya 5 dk'da `FINISHED` olmaz → 3 deneme, sonra kod 1.
- Saat dilimi: UTC 16:00 çalışan iş, İstanbul tarihini kullanmalı (gece yarısı kayması yok).
- Açıklamada Türkçe karakter/emoji → API'ye doğru kodlanır.

---

### Task 1: Proje iskeleti ve müzik
**Files:** Create `araclar/muzik.py`, `muzik/gazete.m4a`, `.gitignore`, `requirements.txt`
- [ ] `git init`; `pip install numpy requests pytest`.
- [ ] `muzik.py`: numpy ile 88 BPM, Do majör, piyano benzeri (harmonik + üstel sönüm) + celesta üst ses + yumuşak pad; 24 sn; 1 sn giriş/2 sn çıkış; −16 LUFS'a yakın normalize (ffmpeg `loudnorm`). Çıktı `muzik/gazete.m4a`.
- [ ] Dinleme yerine kontrol: `ffprobe` süre ≈24 sn, 48 kHz, stereo; `ffmpeg -af volumedetect` max < −1 dB.

### Task 2: Aşama-0 video sarmalayıcı
**Files:** Create `araclar/sar.py`, `araclar/tarih.py`, `tests/test_tarih.py`; Output `medya/sayi-001.mp4 … sayi-022.mp4`
- **Produces:** `sayi_no(tarih: date) -> int`, `tarih_metni(tarih: date) -> str` ("9 ARALIK 2026 ÇARŞAMBA"), `sar(kaynak: Path, cikti: Path, no: int, tarih: date) -> None`.
- [ ] Test: `sayi_no(date(2026,12,9))==1`, `sayi_no(date(2027,6,25))==199`, `sayi_no(date(2027,1,9))==32`; `tarih_metni(date(2027,1,9))=="9 OCAK 2027 CUMARTESİ"`.
- [ ] Uygula, test geçsin.
- [ ] `sar`: 1080×1920 zemin + üst şerit (logo yazısı, sayı, tarih) PNG'si (HTML yoksa ffmpeg `drawtext` + Windows `georgia.ttf`), kaynak 4:5 video y=285'e, alt şerit; müzik 20 sn'ye kırpılıp son 2 sn sönümlü; süre = kaynak (19 sn) + 1 sn son kare.
- [ ] Sayı 1–22 için `hafta-01..22.mp4` ile üret; `ffprobe` ile her birinin 1080×1920, ses akışı var, ~20 sn olduğunu doğrula; 1 kareyi PNG'ye çıkarıp gözle kontrol et.

### Task 3: Takvim
**Files:** Create `araclar/takvim_olustur.py`, `takvim.csv`, `tests/test_takvim.py`
- Sütunlar: `sayi,tarih,konu,tur,video,aciklama,durum,medya_id,not`; `tur ∈ {mevcut,yeni,ozel}`; `durum ∈ {hazir,bekliyor,paylasildi,hata}`.
- [ ] Test: 199 satır; tarihler ardışık; özel günler tasarım tablosundaki sayılarla eşleşir (32 bursluluk, 187 LGS, 193–194 YKS, 199 final).
- [ ] Sayı 1–22 `durum=hazir` + açıklama metni (Türkçe, 3–5 hashtag: #fenbilimleri #keçiören #aktepe #lgs #yks); diğerleri `bekliyor`.

### Task 4: paylas.py
**Files:** Create `paylas.py`, `tests/test_paylas.py`
- **Produces:** `bugunun_satiri(satirlar, bugun) -> dict|None`, `yayinla(satir, ortam, http) -> str` (medya_id), CLI `python paylas.py [--deneme] [--tarih YYYY-MM-DD]`.
- Akış: `POST /{IG_USER_ID}/media` (`media_type=REELS`, `video_url`, `caption`, `share_to_feed=true`) → `GET /{container}?fields=status_code` her 10 sn, en çok 5 dk → `POST /{IG_USER_ID}/media_publish` → csv'ye `paylasildi` + `medya_id`.
- [ ] Testler (sahte http): paylasildi satırı atlanır; satır yoksa çıkış 1; ERROR durumu 3 denemeden sonra çıkış 1; `--deneme` hiçbir POST yapmaz; bugün = `datetime.now(ZoneInfo("Europe/Istanbul")).date()`.
- [ ] Uygula; `pytest` yeşil.
- [ ] Anahtar uyarısı: `GET /debug_token` ile `expires_at` < 10 gün → uyarı satırı (iş başarısız olmaz).

### Task 5: GitHub Actions + Pages + KURULUM.md
**Files:** Create `.github/workflows/paylas.yml`, `KURULUM.md`
- [ ] Workflow: `schedule: cron "0 16 * * *"` + `workflow_dispatch` (girdi: deneme); Python kur, `python paylas.py`, değişen `takvim.csv`'yi commit/push (`contents: write`).
- [ ] Pages: `medya/` kökten sunulur; `VIDEO_TABAN_URL` secret/vars.
- [ ] KURULUM.md: profesyonel hesaba geçiş, Facebook sayfası bağlama, Meta uygulaması (Instagram Graph API, izinler: `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`), uzun süreli anahtar, Secrets girişi, elle deneme çalıştırma, yedek: Business Suite ile elle zamanlama.
- [ ] Yerelde `python paylas.py --deneme --tarih 2026-12-09` doğru satırı ve URL'yi göstersin.
- [ ] **Durak:** Herkese açık GitHub deposu oluşturmak ve push etmek kullanıcı onayıyla (9 Aralık kurulum oturumu).

### Sonraki plan (ayrı)
Yeni HTML şablonu + 3 örnek video + Kaynak A/B içerik partileri (Sayı 23'ten itibaren; 31 Aralık yılbaşı ilk yeni-şablon sayısı).
