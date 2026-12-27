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

Yapılandırma (tamamlandı):

- [x] `monitoring/prometheus.yml` (hedef `api:8000`, 15 sn)
- [x] Compose'a `prometheus` (v2.55.1) ve `grafana` (11.4.0) servisleri, kalıcı volume'lar
- [x] `grafana/provisioning/` – Prometheus veri kaynağı + pano otomatik yükleniyor
- [x] Pano: "StudyMate – Musa Celik and Bilal Orhanlar" – 7 panel (durum, toplam istek,
      hatalar, ortalama süre, endpoint bazlı istek oranı, p95/ortalama süre, durum kodları)
- [x] `scripts/generate_traffic.sh` – normal istekler + kontrollü 404 ve 422
- [x] CI'da `monitoring` işi: promtool doğrulaması, tüm yığını başlatma, trafik,
      Prometheus hedefi UP + veri, Grafana veri kaynağı + pano + sorgu kontrolü

Elle yapılacaklar (Docker kurulu bir makinede):

- [ ] `docker compose up --build` → `./scripts/generate_traffic.sh`
- [ ] Rapordaki ekran görüntüleri:
  - Şekil 2: `http://localhost:8000/health`
  - Şekil 3: `POST /tasks` + `GET /tasks` (curl çıktısı veya `/docs`)
  - Şekil 4: GitHub Actions'ta yeşil çalıştırma (test, build, monitoring)
  - Şekil 5: Prometheus → Status → Targets (`studymate-api` UP)
  - Şekil 6–7: Grafana panosu (istek oranı ve süre panelleri)
- [ ] Raporun 12. (Problemler) ve 13. (Sonuç) bölümlerinin gerçek deneyimle doldurulması

## Çalışma düzeni

1. `main` her zaman çalışır durumda kalır.
2. Her iş kendi dalında yapılır (`feature/...`), PR ile birleştirilir, diğer kişi gözden geçirir.
3. CI (Faz 2'den sonra) yeşil olmadan birleştirme yapılmaz.

## Güvenlik notları (bilinçli kararlar)

- **Kimlik doğrulama yok:** Rapordaki kapsam gereği (1.3) kullanıcı hesabı yok; API tek kişilik
  bir öğretim demosu. İnternete açık bir sunucuda çalıştırılmamalı.
- **`/metrics` herkese açık:** Prometheus'un taraması için gerekli. Prometheus bu uç
  noktaya Compose ağı içinden (`api:8000`) erişir; API dışarıya açılacaksa `/metrics` bir reverse
  proxy ile dış erişime kapatılmalı. Metrik etiketlerinde kullanıcı girdisi yok (yol şablonu ve
  bilinen HTTP metodları kullanılıyor).
- **Portlar yalnızca 127.0.0.1:** API, Prometheus ve Grafana makine dışından erişilemez.
- **Grafana `admin`/`admin`:** Yalnızca yerel demo içindir; farklı şifre için git'e girmeyen
  `.env` dosyasında `GRAFANA_ADMIN_PASSWORD` tanımlanır.
