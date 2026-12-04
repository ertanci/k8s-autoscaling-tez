# Kubernetes'te kural tabanlı ve makine öğrenmesi tabanlı yatay ölçeklendirme: deney arşivi

Bu depo, "Kubernetes Ortamlarında Kural Tabanlı ve Makine Öğrenmesi Tabanlı Yatay Otomatik Ölçeklendirme Yaklaşımlarının Karşılaştırmalı Analizi" başlıklı yüksek lisans tezinin deney düzeneğini, betiklerini, eğitilmiş modellerini ve deney çıktılarını içerir (Ertan Çiftlik, Üsküdar Üniversitesi Fen Bilimleri Enstitüsü, Bilgisayar Mühendisliği, 2026). Tezde anılan sürüm `tez-2026` etiketidir. Dosya yolları tezin Ek 3'ündeki Tablo Ek 3.1 ile aynıdır.

*English summary: This repository archives the experimental setup, scripts, trained models and experiment outputs of an MSc thesis (Üsküdar University, 2026) that compares rule-based (HPA, KEDA) and machine-learning-based (linear regression, SVR, MLP) horizontal autoscaling on a single-machine Kubernetes (k3s) cluster under step, spike and Poisson-based load.*

## Klasörler

| Klasör | İçerik | Tezde |
|---|---|---|
| `autoscale-test-service/` | Test servisi (FastAPI) ve Kubernetes nesneleri: Deployment, Service, ServiceMonitor, HPA, KEDA ScaledObject | Bölüm 3.3, 3.5, 3.6; Ek 1 |
| `k6/` | Basamak, ani artış ve Poisson yük betikleri | Bölüm 3.7 |
| `scripts/` | Deney yürütme, Prometheus'tan dışa aktarma, ön işleme, model eğitimi ve canlı ML ölçekleyici betikleri | Bölüm 3.8–3.11 |
| `models/` | Eğitilmiş modeller (scikit-learn 1.4.1, joblib). `best_model_with_poisson.joblib` raporlanan deneylerde kullanılmamış erken bir deneme modelidir. | Bölüm 3.9, 4.1 |
| `grafana_dash/` | Grafana dashboard tanımı (Analiz 1–8 panelleri) | Bölüm 3.4.2; Ek 2.1 |
| `infra_installation/` | WSL 2, Docker, k3d ve izleme yığınının kurulum notları; Prometheus kalıcı birim tanımı | Bölüm 3.1 |
| `results/k6/` | k6 koşu özetleri | Bölüm 4 |
| `results/metrics/` | Deney zaman çizelgesi, dışa aktarılan ham veri, eğitim ve test kümeleri, model sonuçları ve canlı ölçekleyici kayıtları | Bölüm 3.8, 4 |
| `results/*.log` | Deney betiklerinin günlükleri | Bölüm 3.11 |
| `analiz/` | Bölüm 4 tablolarını üreten analiz betikleri ve çıktı tabloları (`analiz/tablolar/`) | Bölüm 4 |
| `images/` | Sistem mimarisi şeması | Bölüm 3.2 |

## Deney ortamı (tezdeki Tablo 7)

| Bileşen | Sürüm |
|---|---|
| Kubernetes | k3s v1.31.5 (k3d v5.8.3, Docker 29.1.3, WSL 2) |
| Ölçekleyici | KEDA 2.19.0 |
| İzleme | kube-prometheus-stack 84.0.0 (Prometheus v3.11.2, Grafana 13.0.1), kube-state-metrics v2.18.0, metrics-server v0.7.2 |
| Yük üretimi | k6 v1.7.1 |
| Veri işleme ve ML | Python 3.12.3, scikit-learn 1.4.1, pandas 2.1.4, NumPy 1.26.4 |
| Test servisi imajı | Python 3.11.15, FastAPI 0.136.1, uvicorn 0.46.0, prometheus_client 0.25.0 |

## Arşive alınmayanlar

- **Erişim bilgisi içeren yapılandırma dosyası:** Kişisel erişim bilgisi (Grafana yönetici parolası) içerdiği için arşive alınmamıştır.
- **Prometheus veritabanı yedeği (yaklaşık 3.6 GB):** Boyutu nedeniyle arşive alınmamıştır.
  - `analiz/` betikleri tablo hesaplarında Prometheus'tan 5 saniyelik adımla seri okur. Bu nedenle betikleri baştan çalıştırmak için bu veritabanı gerekir.
  - Betiklerin ürettiği tablolar `analiz/tablolar/` altındadır.
  - Yedek istek üzerine paylaşılabilir.
