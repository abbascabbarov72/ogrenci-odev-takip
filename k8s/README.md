# Kubernetes (bonus)

Uygulamanın Docker imajını Kubernetes üzerinde çalıştıran tanımlar. Canlı ortam Render'dadır; bu dosyalar
her değişiklikte GitHub Actions'taki **Kubernetes** işinde geçici bir [kind](https://kind.sigs.k8s.io/) kümesinde denenir.

| Dosya | Görevi |
|---|---|
| `deployment.yaml` | Uygulamayı çalıştırır, `/health` ile izler, çökerse yeniden başlatır |
| `service.yaml` | Uygulamaya küme içinde sabit bir adres verir |
| `volume.yaml` | SQLite dosyası için kalıcı disk |

## Çalıştırma

```bash
docker build -t odev-takip:local .
kind create cluster
kind load docker-image odev-takip:local
kubectl create secret generic odev-takip --from-literal=secret-key="$(openssl rand -hex 32)"
kubectl apply -f k8s/
kubectl rollout status deployment/odev-takip
kubectl port-forward service/odev-takip 8080:80
```

Uygulama: http://localhost:8080

## CI'da ne kontrol ediliyor?

1. Uygulama kümede açılıyor ve `/health` yanıt veriyor.
2. Pod silinince Kubernetes yenisini başlatıyor.
3. Silinmeden önce yazılan kayıt yeni podda duruyor.

SQLite tek dosyaya yazdığı için uygulama tek kopya çalışır.
