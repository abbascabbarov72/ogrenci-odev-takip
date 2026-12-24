# Öğrenci Ödev Takip Sistemi

YZM6443 – Modern Yazılım Mühendisliği: Bulut ve DevOps dönem projesi.

Öğrencilerin kaydedildiği; her öğrencinin ödevlerini, teslim tarihlerini ve ilerleme durumlarını tek yerden takip edebildiği bir web uygulaması.
Python, Flask ve SQLite ile geliştirildi; Docker ile konteynerleştirildi, GitHub Actions ile test edilip bulut ortamına dağıtıldı.

## Temel fonksiyonlar

| # | Fonksiyon | Açıklama |
|---|---|---|
| F1 | Öğrenci ve ödev ekleme, düzenleme, silme | Ad ve numara ile öğrenci; öğrenci, ders, başlık, açıklama, teslim tarihi ve öncelik ile ödev kaydı |
| F2 | Listeleme, filtreleme, arama | Öğrenciye, derse, duruma, önceliğe göre filtreleme ve metin arama |
| F3 | Durum takibi | Yapılacak → Devam ediyor → Teslim edildi |
| F4 | Teslim tarihi uyarısı | Geciken ve 3 gün içinde teslimi olan ödevlerin vurgulanması |
| F5 | İstatistik paneli | Toplam / tamamlanan / geciken sayıları, öğrenci ve ders bazında ilerleme yüzdesi |

## Fonksiyonel gereksinimler

- FR1: Kullanıcı öğrenci, başlık, ders ve teslim tarihi girerek ödev ekleyebilmeli; bu alanlar boşsa kayıt reddedilmeli.
- FR2: Kullanıcı ödevleri düzenleyebilmeli ve silebilmeli.
- FR3: Ödevler teslim tarihine göre sıralı listelenmeli; öğrenci, ders, durum ve önceliğe göre filtrelenebilmeli.
- FR4: Kullanıcı başlık ve açıklamada arama yapabilmeli.
- FR5: Ödev durumu üç değerden biri olmalı ve tek adımda değiştirilebilmeli.
- FR6: Teslim tarihi geçmiş ödevler "gecikti", 3 gün içinde olanlar "yaklaşıyor" olarak gösterilmeli; teslim edilmiş ödevler uyarı vermemeli.
- FR7: İstatistik sayfası durum sayılarını, öğrenci ve ders bazında tamamlanma yüzdesini göstermeli.
- FR8: Tüm fonksiyonlar REST API ile de kullanılabilmeli.
- FR9: Kullanıcı ad ve numara ile öğrenci ekleyebilmeli, düzenleyebilmeli, silebilmeli; aynı numara ikinci kez kaydedilememeli.
- FR10: Her öğrencinin yalnızca kendi ödevlerini gösteren bir sayfası olmalı; öğrenci silinince ödevleri de silinmeli.

## Kurulum ve çalıştırma

### Yerel (Python)

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python wsgi.py
```

Uygulama: http://localhost:5000

### Docker

```bash
docker build -t odev-takip .
docker run -p 8000:8000 odev-takip
```

Uygulama: http://localhost:8000

### Testler

```bash
pytest -v
```

## REST API

| Metot | Yol | Açıklama |
|---|---|---|
| GET | `/api/ogrenciler` | Öğrenciler ve ödev özetleri |
| POST | `/api/ogrenciler` | Öğrenci ekle |
| PUT | `/api/ogrenciler/<id>` | Öğrenciyi güncelle |
| DELETE | `/api/ogrenciler/<id>` | Öğrenciyi ödevleriyle sil |
| GET | `/api/odevler?ogrenci=&ders=&durum=&oncelik=&arama=` | Ödevleri listele / filtrele |
| POST | `/api/odevler` | Ödev ekle |
| GET | `/api/odevler/<id>` | Tek ödev |
| PUT | `/api/odevler/<id>` | Ödevi güncelle |
| PATCH | `/api/odevler/<id>/durum` | Durumu değiştir |
| DELETE | `/api/odevler/<id>` | Ödevi sil |
| GET | `/api/uyarilar` | Geciken / yaklaşan ödevler |
| GET | `/api/istatistik` | İstatistikler |
| GET | `/health` | Sağlık kontrolü (veritabanı + çalışan sürüm) |
| GET | `/metrics` | İzleme: uptime, istek/hata sayıları, ortalama yanıt süresi |

## DevOps

- **Git:** Her özellik ayrı branch'te geliştirilip Pull Request ile `main`'e birleştirilir.
- **CI/CD:** `.github/workflows/ci.yml` → testler (pytest, 16 test) + güvenlik taraması → Docker imajı + `/health` kontrolü → Render'a deploy.
- **Güvenlik:** CI'daki *Güvenlik taraması* işi her değişiklikte `pip-audit` (bağımlılık açıkları) ve `bandit` (kod analizi) çalıştırır; açık bulunursa pipeline durur. Konteyner root olmayan kullanıcıyla çalışır, `SECRET_KEY` ortam değişkeninden okunur, SQL sorguları parametrelidir, Render HTTPS sağlar.
- **Kubernetes (bonus):** `k8s/` tanımları CI'da geçici bir kümede kurulur; pod silinince uygulamanın kendini toparladığı ve verinin kaldığı kontrol edilir. Ayrıntı: [k8s/README.md](k8s/README.md)
- **Cloud (PaaS):** Render Web Service, Docker runtime, Frankfurt bölgesi, ücretsiz plan. Yapılandırma `render.yaml` dosyasında (Infrastructure as Code).
- **Monitoring & Logging:** Her istek metot, yol, durum kodu ve süresiyle loglanır (4xx/5xx → WARNING). `/health` Render'ın sağlık kontrolünde kullanılır, `/metrics` uygulama metriklerini verir; loglar Render **Logs** panelinden izlenir.

## Bağlantılar

- **Cloud Application (Render):** https://ogrenci-odev-takip.onrender.com
  - Sağlık kontrolü: https://ogrenci-odev-takip.onrender.com/health
  - İzleme metrikleri: https://ogrenci-odev-takip.onrender.com/metrics
- **Git Repository:** https://github.com/abbascabbarov72/ogrenci-odev-takip
- **Kanban Board:** https://github.com/users/abbascabbarov72/projects/1
- **CI/CD Pipeline:** https://github.com/abbascabbarov72/ogrenci-odev-takip/actions

> Not: Render ücretsiz planda uygulama 15 dakika boyunca istek almazsa uyku moduna geçer; ilk açılış 30–50 saniye sürebilir. Ücretsiz planda kalıcı disk olmadığı için SQLite verileri yeniden dağıtımda sıfırlanır.

Mimari ve veri modeli: [docs/architecture.md](docs/architecture.md)
