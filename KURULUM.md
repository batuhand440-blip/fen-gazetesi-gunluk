# Kurulum — Günlük Gazete Otomasyonu

Bir kere yapılır, yaklaşık 30–45 dakika sürer. Bitince sistem her gün 18.30'da (bazen 18.45'e kadar gecikebilir) takvimdeki sayıyı Instagram'a Reels olarak paylaşır. Bu sırada bilgisayarının açık olması gerekmez.

Bu rehberde Facebook sayfası gerektirmeyen yol anlatılıyor: **Instagram girişli API**.

## 1. Instagram'ı profesyonel hesaba çevir (telefondan, 2 dk)
Profil → ☰ → **Hesap türü ve araçlar** → **Profesyonel hesaba geç** → kategori olarak *Eğitim* seç → **İşletme** seç.
Hesabındaki mevcut paylaşımlar ve takipçiler olduğu gibi kalır.

## 2. Meta geliştirici uygulaması (bilgisayardan, 15 dk)
1. https://developers.facebook.com adresine Facebook hesabınla gir. İlk girişte "Geliştirici olarak kaydol" adımlarını tamamla.
2. **Uygulamalarım → Uygulama oluştur.** Ad olarak örneğin "Gazete Paylasim" yaz. Kullanım alanı olarak **"Instagram'daki mesajları ve içerikleri yönet"** seçeneğini seç. İşletme portföyü sorulursa "Şimdilik yok" de.
3. Soldaki **Instagram → API setup with Instagram login** bölümüne gir.
4. **"Generate access tokens"** altında **Add account** de ve kurumun Instagram hesabıyla giriş yap. İzin ekranında her şeye izin ver.
5. Hesap listede göründüğünde **Generate token** düğmesine bas. Çıkan iki bilgiyi bir yere kopyala:
   - **Erişim anahtarı:** `IG...` ile başlayan uzun bir metin. Bu anahtarı kimseyle paylaşma.
   - **Instagram hesap kimliği:** hesabın yanında yazan sayı (User ID).
6. Anahtar **60 gün** geçerli. Bitiş tarihini not al (bugün + 60 gün).

> Uygulama "Geliştirme" modunda kalabilir. Kendi hesabımıza paylaşım yapmak için yayına almak ya da Meta incelemesinden geçirmek gerekmiyor.

## 3. GitHub ayarları (Claude ile birlikte, 10 dk)
Bu bölümdeki depo oluşturma ve gönderme adımlarını Claude, senin onayınla yapar.
1. Depo: `fen-gazetesi-gunluk`, **herkese açık**. Instagram'ın videoyu indirebilmesi için gerekli. Zaten paylaşılacak videolar olduğu için gizli bir şey içermiyor.
2. **Settings → Pages:** Source = *Deploy from a branch*, Branch = `main` / `(root)`. Birkaç dakika içinde adres oluşur: `https://<kullanıcı>.github.io/fen-gazetesi-gunluk`
3. **Settings → Secrets and variables → Actions:**
   - *Secrets* sekmesinde: `IG_TOKEN` = erişim anahtarı, `IG_USER_ID` = hesap kimliği
   - *Variables* sekmesinde: `VIDEO_TABAN_URL` = yukarıdaki Pages adresi, `IG_TOKEN_BITIS` = anahtarın bitiş tarihi (örn. `2027-02-07`)

## 4. Deneme
**Actions → Günlük gazete paylaşımı → Run workflow.** "Deneme modu" işaretli kalsın. Çıktıda bugünün sayısı, video adresi ve açıklama görünmeli. Ayrıca video adresini tarayıcıda açınca video oynamalı.
İlk gerçek paylaşımı görmek istersen "Deneme modu" işaretini kaldırıp aynı adımı tekrar çalıştır.

## Günlük işleyiş
- Takvim `takvim.csv` dosyasında durur. `durum` sütunu: `hazir` (paylaşılacak), `paylasildi`, `bekliyor` (henüz üretilmedi), `hata`.
- Aynı gün iki kez paylaşım yapılmaz.
- Paylaşım başarısız olursa sistem 3 kez dener. Yine olmazsa GitHub sana e-posta gönderir ve takvimde `hata` yazar.
- Bir günü elle paylaştıysan takvimde o satırın `durum` değerini `paylasildi` yap. Sistem o günü atlar.

## Anahtarı yenile (yaklaşık 60 günde bir, 5 dk)
Bitişe 10 gün kala iş çıktısında UYARI görünür. Yenilemek için tarayıcıda şu adresi aç (`ANAHTAR` yerine mevcut anahtarı yaz):
`https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=ANAHTAR`
Çıkan yeni `access_token` değerini `IG_TOKEN` secret'ına yaz, `IG_TOKEN_BITIS` değerini de 60 gün ileri al.
Ya da Claude'a "anahtarı yenile" demen yeterli.

## Yedek: otomasyon hazır değilse
Videoyu `medya/sayi-XXX.mp4` klasöründen al, açıklamayı takvimden kopyala. Instagram'dan ya da Meta Business Suite'ten 18.30'a zamanlayarak paylaş. Sonra takvimde o satırı `paylasildi` olarak işaretle.
