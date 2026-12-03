# Öğrenci Ödev Takip Sistemi – Kanban Kartları

Sütunlar: **To Do → In Progress → Done**
Etiketler: `Development`, `Git`, `Testing`, `CI/CD`, `Docker`, `Cloud`, `Monitoring`, `Documentation`

Her kartta üç alan var: **Description**, **Acceptance Criteria**, **Evidence**.
Evidence alanını, görev gerçekten bittiğinde commit/PR/link ile doldur. O zamana kadar boş kalsın.

---

## A. Software Development

### 1. Gereksinimlerin belirlenmesi `Development`
- **Description:** Uygulamanın fonksiyonel ve fonksiyonel olmayan gereksinimlerini belirle ve README'ye yaz.
- **Acceptance Criteria:**
  - [ ] 5 temel fonksiyon tanımlandı
  - [ ] Her fonksiyon için en az 1 fonksiyonel gereksinim yazıldı
- **Evidence:** README.md commit linki

### 2. Mimari ve veri modeli `Development` `Documentation`
- **Description:** Flask + SQLite mimarisini ve Ders / Ödev tablolarını tasarla, docs/architecture.md dosyasına yaz.
- **Acceptance Criteria:**
  - [ ] Mimari diyagramı eklendi
  - [ ] Tablolar ve alanları (id, başlık, ders, teslim tarihi, durum, öncelik) tanımlandı
- **Evidence:** docs/architecture.md commit linki

### 3. Proje iskeleti `Development`
- **Description:** Flask proje yapısını, SQLite bağlantısını ve temel sayfa şablonunu oluştur.
- **Acceptance Criteria:**
  - [ ] `flask run` ile uygulama açılıyor
  - [ ] Veritabanı tabloları otomatik oluşuyor
- **Evidence:** commit linki + çalışan sayfanın ekran görüntüsü

### 4. F1 – Ödev ekleme, düzenleme, silme `Development`
- **Description:** Kullanıcının ödev ekleyip düzenleyebildiği ve silebildiği formu yap.
- **Acceptance Criteria:**
  - [ ] Ders, başlık, açıklama, teslim tarihi, öncelik girilebiliyor
  - [ ] Boş başlık veya geçersiz tarih reddediliyor
  - [ ] Düzenleme ve silme çalışıyor
- **Evidence:** PR linki

### 5. F2 – Listeleme, filtreleme, arama `Development`
- **Description:** Ödevleri listele; derse, duruma, önceliğe göre filtrele ve başlıkta arama yap.
- **Acceptance Criteria:**
  - [ ] Liste teslim tarihine göre sıralı
  - [ ] Filtreler birlikte çalışıyor
  - [ ] Arama sonuç vermezse uygun mesaj gösteriliyor
- **Evidence:** PR linki

### 6. F3 – Durum takibi `Development`
- **Description:** Ödev durumunu Yapılacak → Devam ediyor → Teslim edildi olarak güncelle.
- **Acceptance Criteria:**
  - [ ] Durum tek tıkla değişiyor
  - [ ] Durum renkle gösteriliyor
- **Evidence:** PR linki

### 7. F4 – Teslim tarihi uyarısı `Development`
- **Description:** 3 gün içinde teslimi olan ve tarihi geçmiş ödevleri öne çıkar.
- **Acceptance Criteria:**
  - [ ] Yaklaşan ödevler sarı, gecikenler kırmızı görünüyor
  - [ ] Teslim edilmiş ödevler uyarı vermiyor
- **Evidence:** PR linki

### 8. F5 – İstatistik paneli `Development`
- **Description:** Toplam, tamamlanan, geciken ödev sayılarını ve ders bazında ilerlemeyi göster.
- **Acceptance Criteria:**
  - [ ] Sayılar veritabanıyla tutarlı
  - [ ] Ders bazında tamamlanma yüzdesi görünüyor
- **Evidence:** PR linki

### 9. REST API `Development`
- **Description:** Ödevler için JSON uç noktaları ekle (`GET/POST/PUT/DELETE /api/odevler`).
- **Acceptance Criteria:**
  - [ ] Tüm uç noktalar doğru HTTP kodu döndürüyor
  - [ ] Hatalı istekte 400 dönüyor
- **Evidence:** PR linki

### 10. Entegrasyon ve hata düzeltme `Development`
- **Description:** Fonksiyonları birleştir, bulunan hataları düzelt.
- **Acceptance Criteria:**
  - [ ] Tüm fonksiyonlar tek uygulamada sorunsuz çalışıyor
  - [ ] Bilinen açık hata kalmadı
- **Evidence:** bug fix commit linkleri

### 11. Fonksiyonel test ve son kontrol `Testing`
- **Description:** Tüm fonksiyonları elle baştan sona dene.
- **Acceptance Criteria:**
  - [ ] 5 fonksiyon kontrol listesiyle denendi
  - [ ] Bulut ortamında da denendi
- **Evidence:** kontrol listesi / ekran görüntüleri

---

## B. DevOps & Cloud

### 12. Git reposu ve branch stratejisi `Git`
- **Description:** GitHub reposunu oluştur; her özellik için ayrı branch ve Pull Request kullan.
- **Acceptance Criteria:**
  - [ ] Repo oluşturuldu, `main` korumalı
  - [ ] En az 3 PR ile merge yapıldı
- **Evidence:** repo linki + PR listesi

### 13. Otomatik testler `Testing`
- **Description:** pytest ile en az 3 otomatik test yaz.
- **Acceptance Criteria:**
  - [ ] Ödev ekleme, durum güncelleme ve API için testler var
  - [ ] `pytest` tüm testleri geçiyor
- **Evidence:** test çıktısı ekran görüntüsü / commit linki

### 14. CI/CD Pipeline `CI/CD`
- **Description:** GitHub Actions ile her push ve PR'da testleri çalıştır, Docker imajını oluştur.
- **Acceptance Criteria:**
  - [ ] Pipeline her push'ta tetikleniyor
  - [ ] Test başarısızsa pipeline kırmızı oluyor
  - [ ] main'e merge sonrası otomatik deploy tetikleniyor
- **Evidence:** GitHub Actions çalıştırma linki

### 15. Docker `Docker`
- **Description:** Uygulama için Dockerfile yaz ve konteynerde çalıştır.
- **Acceptance Criteria:**
  - [ ] `docker build` hatasız
  - [ ] `docker run` ile uygulama tarayıcıda açılıyor
- **Evidence:** Dockerfile commit linki + terminal ekran görüntüsü

### 16. Cloud Deployment `Cloud`
- **Description:** Uygulamayı bulut ortamına (ör. Render) dağıt.
- **Acceptance Criteria:**
  - [ ] Uygulama herkese açık bir URL'de çalışıyor
  - [ ] Veriler kaydedilip tekrar görüntülenebiliyor
- **Evidence:** Cloud Application URL

### 17. Monitoring & Logging `Monitoring`
- **Description:** `/health` uç noktası ve istek/hata loglaması ekle; bulut panelinden izle.
- **Acceptance Criteria:**
  - [ ] `/health` 200 dönüyor
  - [ ] Loglar bulut panelinde görünüyor
- **Evidence:** log ve metrik ekran görüntüleri

### 18. Dokümantasyon `Documentation`
- **Description:** README, architecture.md, Project_Links.txt ve final raporunu tamamla.
- **Acceptance Criteria:**
  - [ ] README'de kurulum ve çalıştırma adımları var
  - [ ] Rapor 4–6 sayfa ve tüm başlıkları içeriyor
- **Evidence:** commit linkleri + rapor PDF

### 19. Final sunumu ve demo `Documentation`
- **Description:** Canlı demo ve sunum hazırla.
- **Acceptance Criteria:**
  - [ ] Uygulama, Git, CI/CD, Docker ve Cloud gösterilecek şekilde akış hazır
  - [ ] Demo bir kez baştan sona prova edildi
- **Evidence:** sunum dosyası
