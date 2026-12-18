# Mimari

## Genel yapı

```
Tarayıcı ──HTML──▶ routes.py ─┐
                              ├─▶ services.py ─▶ db.py ─▶ SQLite
İstemci ──JSON──▶ api.py ─────┘   (iş kuralları)
```

Uygulama üç katmandan oluşur:

| Katman | Dosya | Görevi |
|---|---|---|
| Sunum | `app/routes.py`, `app/templates/` | HTML sayfaları (liste, form, istatistik) |
| API | `app/api.py` | JSON REST uç noktaları |
| İş kuralları | `app/services.py` | Doğrulama, filtreleme, uyarı ve istatistik hesapları |
| Veri | `app/db.py` | SQLite bağlantısı ve şema |

Web arayüzü ve API aynı `services.py` fonksiyonlarını kullanır; böylece iş kuralı tek yerde bulunur ve testler API üzerinden tüm mantığı doğrulayabilir.

`app/__init__.py` uygulama fabrikasıdır (`create_app`). Logging, istek süresi ölçümü ve `/health` uç noktası burada tanımlıdır.

## Veri modeli

```
┌──────────────┐        ┌─────────────────────────────┐
│ ders         │ 1    * │ odev                        │
├──────────────┤────────├─────────────────────────────┤
│ id (PK)      │        │ id (PK)                     │
│ ad (UNIQUE)  │        │ ders_id (FK → ders.id)      │
└──────────────┘        │ baslik                      │
                        │ aciklama                    │
                        │ teslim_tarihi (YYYY-AA-GG)  │
                        │ oncelik  Düşük|Orta|Yüksek  │
                        │ durum    Yapılacak|Devam    │
                        │          ediyor|Teslim edildi│
                        │ olusturma                   │
                        └─────────────────────────────┘
```

- Bir dersin birden çok ödevi olabilir.
- Ders, ödev eklenirken adıyla otomatik oluşturulur.
- `oncelik` ve `durum` alanları veritabanında `CHECK` kısıtıyla korunur.
- "Gecikti / yaklaşıyor" uyarısı saklanmaz, her istekte teslim tarihinden hesaplanır.

## Dağıtım

```
GitHub push ─▶ GitHub Actions ─▶ pytest ─▶ docker build + /health ─▶ Render deploy hook
                                                                         │
                                                         Render: Docker konteyneri (gunicorn)
                                                         Health check: /health   Metrikler: /metrics
                                                         Loglar: Render Logs paneli
```

Canlı ortam: https://ogrenci-odev-takip.onrender.com (Render, Docker, Frankfurt, ücretsiz plan). Servis tanımı `render.yaml` dosyasındadır.
