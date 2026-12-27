# StudyMate – Faz Planı

Proje üç faza ayrıldı. Her faz kendi başına çalışır ve test edilebilir bir durumda biter;
bir sonraki faz bir öncekinin üzerine kurulur.

## Faz 1 – Uygulama temeli (tamamlandı)

Sorumlu: Musa Çelik (ortak gözden geçirme: Bilal Orhanlar)

- [x] Depo iskeleti (`app/`, `tests/`, `docs/`, `requirements.txt`, `.gitignore`, `README.md`)
- [x] FastAPI uygulaması
  - [x] `GET /health`
  - [x] `GET /tasks`, `POST /tasks`
  - [x] `PATCH /tasks/{id}`
  - [x] `GET /metrics` (Prometheus formatı)
- [x] SQLite veri katmanı (`DATABASE_URL` ortam değişkeni, tablo açılışta oluşur)
- [x] Pydantic doğrulama (başlık zorunlu, tarih ISO-8601)
- [x] Loglama: INFO (açılış, oluşturma, güncelleme), WARNING (404, 422), ERROR (beklenmeyen hata)
- [x] Hata yönetimi: 404, 422, iç detay sızdırmayan 500
- [x] Metrikler: `http_requests_total`, `http_request_duration_seconds` (etiketlerde kullanıcı girdisi yok, yol şablonu kullanılıyor)
- [x] pytest testleri (izole geçici veritabanı)

## Faz 2 – Paketleme ve CI (tamamlandı)

Sorumlu: Bilal Orhanlar (ortak gözden geçirme: Musa Çelik)

- [x] `Dockerfile` (`python:3.12-slim`, root olmayan kullanıcı, HEALTHCHECK)
- [x] `.dockerignore`
- [x] `docker-compose.yml` – `api` servisi + `studymate_data` volume (port yalnızca 127.0.0.1)
- [x] `requirements.txt` (çalışma zamanı) / `requirements-dev.txt` (+ test araçları) ayrımı
- [x] `.github/workflows/ci.yml`
  - Test işi: checkout → Python 3.12 → pip install → pytest
  - Build işi (testler geçerse): `docker compose config` → `docker build` → konteyneri başlat → `/health` ve `/tasks` duman testi
- [ ] Kanıt: başarılı GitHub Actions çalıştırmasının ekran görüntüsü (Şekil 4)
- [ ] Yerelde `docker compose up --build` denemesi (geliştirme makinesinde Docker kurulu olmalı)

## Faz 3 – İzleme ve uçtan uca kanıt

Sorumlu: ikisi birlikte

- [ ] `monitoring/prometheus.yml` (hedef `api:8000`, 15 sn)
- [ ] Compose'a `prometheus` ve `grafana` servisleri
- [ ] `grafana/provisioning/` – Prometheus veri kaynağı + panolar otomatik yüklensin
- [ ] Pano: "StudyMate – Musa Celik and Bilal Orhanlar" (istek oranı + istek süresi)
- [ ] Test trafiği (normal istekler + en az bir kontrollü hata)
- [ ] Rapordaki Şekil 2–7 ekran görüntüleri
- [ ] Raporun 12. (Problemler) ve 13. (Sonuç) bölümlerinin gerçek deneyimle doldurulması

## Çalışma düzeni

1. `main` her zaman çalışır durumda kalır.
2. Her iş kendi dalında yapılır (`feature/...`), PR ile birleştirilir, diğer kişi gözden geçirir.
3. CI (Faz 2'den sonra) yeşil olmadan birleştirme yapılmaz.

## Güvenlik notları (bilinçli kararlar)

- **Kimlik doğrulama yok:** Rapordaki kapsam gereği (1.3) kullanıcı hesabı yok; API tek kişilik
  bir öğretim demosu. İnternete açık bir sunucuda çalıştırılmamalı.
- **`/metrics` herkese açık:** Prometheus'un taraması için gerekli. Faz 3'te Prometheus bu uç
  noktaya Compose ağı içinden (`api:8000`) erişir; API dışarıya açılacaksa `/metrics` bir reverse
  proxy ile dış erişime kapatılmalı. Metrik etiketlerinde kullanıcı girdisi yok (yol şablonu ve
  bilinen HTTP metodları kullanılıyor).
