# Bölüm 4 — Bulgu Tabloları

Bu dosya yalnızca sayısal tabloları içerir; yorum yoktur. Tablo numaraları ve bölüm başlıkları `bolumler/bolum4.md` ile aynıdır (Tablo 15–32). Ondalık ayırıcı noktadır. Ölçüm penceresi bütün yöntemler için her koşunun k6 başlangıç–bitiş anlarıdır (`experiment_timeline.csv`); basamak senaryosunda yöntem penceresi dört VU koşusunun birleşimidir. Hesap yöntemi ve sorgular: `analiz/YONTEM_NOTLARI.md`.


## 4.1 Çevrimdışı model başarımı

**Tablo 15:** Modellerin test kümesindeki (set 5, n = 1 324) çevrimdışı başarımı

| Model | MAE (ham) | RMSE (ham) | R² (ham) | MAE (pod) | RMSE (pod) | R² (pod) | Tam isabet (%) | ±1 pod (%) | Eksik tahmin (%) | Fazla tahmin (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MLP | 3.850 | 6.388 | 0.901 | 3.832 | 6.396 | 0.901 | 19.5 | 39.4 | 30.8 | 49.7 |
| SVR | 4.428 | 7.439 | 0.865 | 4.408 | 7.461 | 0.865 | 18.4 | 40.4 | 37.4 | 44.2 |
| LR | 7.554 | 10.255 | 0.744 | 6.804 | 9.496 | 0.781 | 11.3 | 20.7 | 37.8 | 50.8 |

Kaynak: `load-simulator/results/metrics/model_results.csv` (eğitim 2026-06-13 00:23). "Ham": modelin sürekli çıktısı; "pod": yukarı yuvarlanmış ve [1, 60] aralığına kırpılmış tahmin.

## 4.2 Zaman serilerinden türetilen ek göstergeler

**Tablo 16:** Zaman serilerinden türetilen ek göstergeler (13 Haziran)

| Gösterge | Koşu ve aralık | Yöntem | Değer |
|---|---|---|---:|
| Pod başına eşzamanlı istek (ortalama eşzamanlı istek / ortalama hazır pod) | Ani artış, taban yük (60–175 s) | HPA | 3.29 (17.83 / 5.42) |
|  |  | KEDA | 7.96 (17.58 / 2.21) |
|  |  | MLP | 2.58 (18.92 / 7.33) |
|  |  | LR | 0.96 (9.50 / 9.88) |
|  |  | SVR | 1.83 (9.75 / 5.33) |
| Ortalama eşzamanlı istek | Poisson (0–1 081 s) | KEDA | 55.6 |
|  |  | HPA | 14.4 |
| İstenen replika dizisi (değişiklik sayısı) | Poisson (0–1 081 s) | KEDA | 1→2→6→16→60→51→38→43→56→44→50→48→60→52 (13) |
| İstenen replika aralığı | Poisson (155–1 081 s) | HPA | 40–54 |
| Hazır pod: ortalama (en küçük–en büyük) | Ani artış, 400 VU evresi (230–370 s) | HPA | 28.3 (22–30) |
| Pod başına CPU | Ani artış, 400 VU evresi (230–370 s) | HPA | 80.5 mCPU (toplam 2 282 mCPU) |
| İstek hızı | Ani artış, 400 VU evresi (230–370 s) | HPA | 196.0 istek/s |
| İstek başına CPU | Ani artış, 400 VU evresi (230–370 s) | HPA | 0.0116 CPU·s |
| Pod başına eşzamanlı istek (ortalama eşzamanlı istek / ortalama hazır pod) | Ani artış, 400 VU evresi (230–370 s) | HPA | 6.01 (170.28 / 28.34) |
| Eşzamanlı istek örnekleri: değişim katsayısı; ≤ 1 payı; r₁ | Ani artış, taban yük (60–175 s) | KEDA | 1.11; %45.8; −0.71 |
|  | Ani artış, taban yük (60–175 s) | HPA | 0.96; %37.5; −0.35 |
|  | Basamak 200 VU (60–780 s) | KEDA | 0.79; %6.2; +0.23 |
|  | Poisson (60–1 080 s) | KEDA | 0.73; %1.5; +0.50 |
|  | Poisson (60–1 080 s) | HPA | 0.59; %0.5; +0.57 |
| Eşik altında kalan örnek payı: ham 5 s örnek; 1 dk ortalama | Ani artış, taban yük (60–175 s) | KEDA | %50.0; %0.0 |
|  | Poisson (60–1 080 s) | KEDA | %63.4; %78.0 |
| KEDA HPA nesnesinin raporladığı pod başına metrik değeri | Ani artış (0–200 s; 205 s) | KEDA | 0 veya 1; 10.4 |

Kaynak: `analiz/tablolar/ek_gostergeler.csv`, `patlamalilik_13haz.csv`, `keda_spike_taban_seri.csv` (betik `analiz/ek_gostergeler.py`; Prometheus ve kube-state-metrics, 5 s adım). Değişim katsayısı: standart sapma / ortalama; ≤ 1 payı: toplam eşzamanlı isteğin 1 veya daha küçük olduğu örneklerin oranı; r₁: ardışık 5 s örnekler arasındaki korelasyon; eşik altı pay: toplam eşzamanlı isteğin 1.5 × hazır pod değerinin altında kaldığı örneklerin oranı; 1 dk ortalama: son 12 örneğin ortalaması.

## 4.3 13 Haziran karşılaştırması (n = 1; basamak VU düzeyleri dahil)

**Tablo 17:** 13 Haziran basamak senaryosunda yöntemlerin servis kalitesi ve kaynak kullanımı (ölçüm penceresi 46.33 dk)

| Yöntem | k6 p95 (ms) | k6 ort. (ms) | Prom. p95 ort. (s) | Prom. p95 maks. (s) | SLO ihlali (dk) | SLO ihlali (%) | Ort. pod | Maks. pod | Ort. CPU (mCPU) | Maks. CPU (mCPU) | Ort. bellek (MiB) | Maks. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 564.5 | 204.1 | 0.462 | 0.853 | 10.17 | 21.9 | 28.62 | 60 | 3 018 | 10 376 | 1 073 | 2 214 | 294 081 | 4.10 |
| KEDA | 723.7 | 248.1 | 0.596 | 0.885 | 28.83 | 62.2 | 21.03 | 60 | 2 505 | 8 268 | 771 | 2 207 | 280 766 | 4.23 |
| MLP | 498.8 | 190.3 | 0.438 | 0.896 | 13.17 | 28.4 | 22.51 | 57 | 2 869 | 9 324 | 836 | 2 096 | 291 504 | 4.06 |
| LR | 371.2 | 164.8 | 0.335 | 0.650 | 2.00 | 4.3 | 22.37 | 60 | 2 978 | 9 771 | 832 | 2 210 | 297 536 | 4.14 |
| SVR | 597.3 | 210.8 | 0.551 | 0.889 | 24.92 | 53.8 | 24.92 | 60 | 2 867 | 9 728 | 927 | 2 212 | 289 768 | 4.09 |

Kaynak: k6 sütunları: `load-simulator/results/k6/*/20260613_*_summary.json`; diğer sütunlar: Prometheus `query_range`, 5 s adım, k6 penceresi (`analiz/tablolar/karsilastirma_13haz.csv`). Bellek: `ats` konteynerlerinin toplam çalışma kümesi belleği. Hata oranı kontrol değişkenidir. Basamak satırlarında k6 p95 ve k6 ortalama gecikme dört VU koşusunun aritmetik ortalaması, k6 istek sayısı toplamı, hata oranı istek ağırlıklı orandır.

**Tablo 18:** 13 Haziran basamak senaryosunda VU düzeyine göre sonuçlar

| VU | Yöntem | Başl. replika | k6 p95 (ms) | Prom. p95 ort. (s) | SLO ihlali (%) | SLO ihlali (dk) | Ort. pod | Maks. pod | Ort. CPU (mCPU) | Ort. bellek (MiB) | k6 istek | Hata oranı (%) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | HPA | 1 | 503.7 | 0.418 | 0.0 | 0.00 | 9.47 | 14 | 758 | 377 | 12 915 | 4.12 |
| 50 | KEDA | 1 | 538.0 | 0.446 | 10.6 | 0.75 | 6.79 | 15 | 678 | 244 | 12 702 | 3.87 |
| 50 | MLP | 1 | 417.6 | 0.367 | 0.0 | 0.00 | 6.86 | 12 | 757 | 261 | 13 126 | 4.05 |
| 50 | LR | 1 | 293.4 | 0.276 | 2.4 | 0.17 | 9.16 | 13 | 925 | 344 | 13 664 | 4.44 |
| 50 | SVR | 1 | 335.3 | 0.293 | 0.0 | 0.00 | 8.20 | 13 | 807 | 309 | 13 389 | 4.08 |
| 100 | HPA | 1 | 647.8 | 0.592 | 59.6 | 5.42 | 17.13 | 31 | 1 383 | 674 | 28 400 | 4.15 |
| 100 | KEDA | 1 | 739.2 | 0.609 | 57.8 | 5.25 | 13.11 | 26 | 1 267 | 483 | 28 030 | 5.06 |
| 100 | MLP | 3 | 489.1 | 0.378 | 0.0 | 0.00 | 12.47 | 25 | 1 408 | 469 | 29 512 | 4.09 |
| 100 | LR | 1 | 343.6 | 0.299 | 1.8 | 0.17 | 13.15 | 21 | 1 512 | 488 | 30 156 | 4.17 |
| 100 | SVR | 2 | 723.8 | 0.639 | 65.1 | 5.92 | 14.14 | 26 | 1 265 | 522 | 27 934 | 4.02 |
| 200 | HPA | 1 | 576.7 | 0.449 | 25.5 | 3.33 | 33.47 | 60 | 2 867 | 1 244 | 77 671 | 4.15 |
| 200 | KEDA | 1 | 896.1 | 0.710 | 82.8 | 10.83 | 21.54 | 50 | 2 250 | 791 | 72 358 | 4.21 |
| 200 | MLP | 1 | 299.9 | 0.279 | 0.0 | 0.00 | 24.52 | 48 | 2 900 | 919 | 79 760 | 4.01 |
| 200 | LR | 1 | 342.6 | 0.301 | 0.0 | 0.00 | 21.29 | 38 | 2 775 | 795 | 79 153 | 4.03 |
| 200 | SVR | 2 | 723.9 | 0.667 | 84.1 | 11.00 | 28.33 | 54 | 2 753 | 1 057 | 75 404 | 4.06 |
| 400 | HPA | 1 | 529.7 | 0.421 | 8.3 | 1.42 | 38.96 | 60 | 4 939 | 1 441 | 175 095 | 4.06 |
| 400 | KEDA | 1 | 721.7 | 0.562 | 70.2 | 12.00 | 30.76 | 60 | 4 117 | 1 127 | 167 676 | 4.13 |
| 400 | MLP | 1 | 788.8 | 0.621 | 77.1 | 13.17 | 32.79 | 57 | 4 497 | 1 207 | 169 106 | 4.08 |
| 400 | LR | 1 | 505.2 | 0.404 | 9.8 | 1.67 | 33.58 | 60 | 4 766 | 1 247 | 174 563 | 4.16 |
| 400 | SVR | 2 | 606.1 | 0.522 | 46.8 | 8.00 | 34.97 | 60 | 4 660 | 1 299 | 173 041 | 4.11 |

Kaynak: `analiz/tablolar/step_vu_13haz.csv` (k6 özetleri ve Prometheus, koşu bazında k6 penceresi). Başl. replika: pencere başındaki istenen replika sayısı.

**Tablo 19:** 13 Haziran ani artış senaryosunda yöntemlerin servis kalitesi ve kaynak kullanımı (ölçüm penceresi 8.33 dk)

| Yöntem | k6 p95 (ms) | k6 ort. (ms) | Prom. p95 ort. (s) | Prom. p95 maks. (s) | SLO ihlali (dk) | SLO ihlali (%) | Ort. pod | Maks. pod | Ort. CPU (mCPU) | Maks. CPU (mCPU) | Ort. bellek (MiB) | Maks. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 1 788.1 | 895.2 | 1.288 | 1.829 | 7.33 | 88.0 | 17.14 | 30 | 1 220 | 2 576 | 648 | 1 108 | 49 407 | 4.20 |
| KEDA | 1 812.7 | 578.6 | 1.266 | 1.709 | 7.50 | 90.0 | 32.69 | 60 | 1 866 | 4 534 | 1 186 | 2 202 | 59 296 | 4.04 |
| MLP | 1 225.5 | 336.5 | 0.815 | 1.319 | 5.75 | 69.0 | 32.14 | 60 | 2 806 | 6 094 | 1 184 | 2 204 | 70 012 | 4.05 |
| LR | 918.8 | 332.5 | 0.692 | 0.867 | 6.25 | 75.0 | 26.08 | 43 | 2 615 | 5 602 | 978 | 1 586 | 70 216 | 4.17 |
| SVR | 1 638.0 | 908.0 | 1.126 | 1.888 | 4.50 | 54.0 | 17.26 | 34 | 1 261 | 2 286 | 647 | 1 251 | 49 091 | 3.88 |

Kaynak: k6 sütunları: `load-simulator/results/k6/*/20260613_*_summary.json`; diğer sütunlar: Prometheus `query_range`, 5 s adım, k6 penceresi (`analiz/tablolar/karsilastirma_13haz.csv`). Bellek: `ats` konteynerlerinin toplam çalışma kümesi belleği. Hata oranı kontrol değişkenidir.

**Tablo 20:** 13 Haziran Poisson senaryosunda yöntemlerin servis kalitesi ve kaynak kullanımı (ölçüm penceresi 18.08 dk)

| Yöntem | k6 p95 (ms) | k6 ort. (ms) | Prom. p95 ort. (s) | Prom. p95 maks. (s) | SLO ihlali (dk) | SLO ihlali (%) | Ort. pod | Maks. pod | Ort. CPU (mCPU) | Maks. CPU (mCPU) | Ort. bellek (MiB) | Maks. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 308.2 | 145.0 | 0.272 | 0.328 | 0.08 | 0.5 | 44.13 | 54 | 2 962 | 3 639 | 1 634 | 1 974 | 112 859 | 4.03 |
| KEDA | 1 920.6 | 623.2 | 1.471 | 2.600 | 16.00 | 88.5 | 43.33 | 60 | 2 024 | 2 853 | 1 587 | 2 195 | 112 855 | 4.13 |
| MLP | 1 227.8 | 405.7 | 0.844 | 1.621 | 11.17 | 61.8 | 33.90 | 45 | 1 772 | 2 962 | 1 251 | 1 647 | 108 539 | 4.09 |
| LR | 493.5 | 205.4 | 0.406 | 0.555 | 1.50 | 8.3 | 17.87 | 22 | 2 070 | 2 476 | 659 | 811 | 108 539 | 4.04 |
| SVR | 2 068.7 | 800.9 | 1.363 | 2.367 | 16.17 | 89.4 | 26.31 | 39 | 1 634 | 2 401 | 973 | 1 431 | 108 527 | 4.13 |

Kaynak: k6 sütunları: `load-simulator/results/k6/*/20260613_*_summary.json`; diğer sütunlar: Prometheus `query_range`, 5 s adım, k6 penceresi (`analiz/tablolar/karsilastirma_13haz.csv`). Bellek: `ats` konteynerlerinin toplam çalışma kümesi belleği. Hata oranı kontrol değişkenidir.

## 4.4 SLO analizi (13 Haziran, bütün yöntemler)

**Tablo 21:** SLO ihlal süreleri ve oranları (gecikme: p95 > 0.5 s; hata: hata oranı > 0.05; toplam: ikisinden en az biri)

| Senaryo | Yöntem | Pencere (dk) | Örnek | Gecikme (dk) | Gecikme (%) | Hata (dk) | Hata (%) | Toplam (dk) | Toplam (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Basamak | HPA | 46.33 | 556 | 10.17 | 21.9 | 0.00 | 0.0 | 10.17 | 21.9 |
| Basamak | KEDA | 46.33 | 556 | 28.83 | 62.2 | 0.00 | 0.0 | 28.83 | 62.2 |
| Basamak | MLP | 46.33 | 556 | 12.92 | 27.9 | 0.25 | 0.5 | 13.17 | 28.4 |
| Basamak | LR | 46.33 | 556 | 1.67 | 3.6 | 0.33 | 0.7 | 2.00 | 4.3 |
| Basamak | SVR | 46.33 | 556 | 24.92 | 53.8 | 0.00 | 0.0 | 24.92 | 53.8 |
| Ani artış | HPA | 8.33 | 100 | 7.33 | 88.0 | 0.00 | 0.0 | 7.33 | 88.0 |
| Ani artış | KEDA | 8.33 | 100 | 7.50 | 90.0 | 0.42 | 5.0 | 7.50 | 90.0 |
| Ani artış | MLP | 8.33 | 100 | 5.75 | 69.0 | 0.00 | 0.0 | 5.75 | 69.0 |
| Ani artış | LR | 8.33 | 100 | 6.25 | 75.0 | 0.00 | 0.0 | 6.25 | 75.0 |
| Ani artış | SVR | 8.33 | 100 | 4.42 | 53.0 | 0.08 | 1.0 | 4.50 | 54.0 |
| Poisson | HPA | 18.08 | 217 | 0.00 | 0.0 | 0.08 | 0.5 | 0.08 | 0.5 |
| Poisson | KEDA | 18.08 | 217 | 16.00 | 88.5 | 0.33 | 1.8 | 16.00 | 88.5 |
| Poisson | MLP | 18.08 | 217 | 11.00 | 60.8 | 0.17 | 0.9 | 11.17 | 61.8 |
| Poisson | LR | 18.08 | 217 | 1.25 | 6.9 | 0.50 | 2.8 | 1.50 | 8.3 |
| Poisson | SVR | 18.08 | 217 | 16.17 | 89.4 | 0.42 | 2.3 | 16.17 | 89.4 |

Kaynak: Prometheus, 5 s adım, k6 penceresi; Eşitlik 2.5 ve 3.3 (`analiz/tablolar/karsilastirma_13haz.csv`). Prometheus p95 değerinin tanımsız (NaN) olduğu örnekler ihlal sayılmamıştır.

**Tablo 22:** Basamak senaryosunda VU düzeyine göre SLO ihlal süreleri (13 Haziran)

| VU | Yöntem | Pencere (dk) | Gecikme (dk) | Gecikme (%) | Hata (dk) | Hata (%) | Toplam (dk) | Toplam (%) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 50 | HPA | 7.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 50 | KEDA | 7.08 | 0.75 | 10.6 | 0.00 | 0.0 | 0.75 | 10.6 |
| 50 | MLP | 7.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 50 | LR | 7.08 | 0.00 | 0.0 | 0.17 | 2.4 | 0.17 | 2.4 |
| 50 | SVR | 7.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 100 | HPA | 9.08 | 5.42 | 59.6 | 0.00 | 0.0 | 5.42 | 59.6 |
| 100 | KEDA | 9.08 | 5.25 | 57.8 | 0.00 | 0.0 | 5.25 | 57.8 |
| 100 | MLP | 9.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 100 | LR | 9.08 | 0.00 | 0.0 | 0.17 | 1.8 | 0.17 | 1.8 |
| 100 | SVR | 9.08 | 5.92 | 65.1 | 0.00 | 0.0 | 5.92 | 65.1 |
| 200 | HPA | 13.08 | 3.33 | 25.5 | 0.00 | 0.0 | 3.33 | 25.5 |
| 200 | KEDA | 13.08 | 10.83 | 82.8 | 0.00 | 0.0 | 10.83 | 82.8 |
| 200 | MLP | 13.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 200 | LR | 13.08 | 0.00 | 0.0 | 0.00 | 0.0 | 0.00 | 0.0 |
| 200 | SVR | 13.08 | 11.00 | 84.1 | 0.00 | 0.0 | 11.00 | 84.1 |
| 400 | HPA | 17.08 | 1.42 | 8.3 | 0.00 | 0.0 | 1.42 | 8.3 |
| 400 | KEDA | 17.08 | 12.00 | 70.2 | 0.00 | 0.0 | 12.00 | 70.2 |
| 400 | MLP | 17.08 | 12.92 | 75.6 | 0.25 | 1.5 | 13.17 | 77.1 |
| 400 | LR | 17.08 | 1.67 | 9.8 | 0.00 | 0.0 | 1.67 | 9.8 |
| 400 | SVR | 17.08 | 8.00 | 46.8 | 0.00 | 0.0 | 8.00 | 46.8 |

Kaynak: `analiz/tablolar/step_vu_13haz.csv`.

## 4.5 Tekrarlar arası değişkenlik (8–9 Haziran, HPA, KEDA, MLP; n = 5 set)

**Tablo 23:** 8–9 Haziran basamak senaryosunda set bazında değişkenlik (ortalama ± standart sapma (en küçük–en büyük))

| Yöntem | n | k6 p95 (ms) | SLO ihlali (%) | Ort. pod | Ort. CPU (mCPU) | Ort. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 5 | 509 ± 87 (406–601) | 17.3 ± 16.7 (1.0–38.1) | 29.4 ± 0.9 (28.5–30.4) | 3 057 ± 101 (2 959–3 197) | 1 095 ± 32 (1 062–1 129) | 296 772 ± 3 827 (292 419–301 591) | 4.12 ± 0.02 (4.09–4.15) |
| KEDA | 5 | 705 ± 83 (657–850) | 54.0 ± 11.7 (40.5–68.2) | 19.8 ± 1.3 (18.1–21.3) | 2 489 ± 93 (2 370–2 591) | 730 ± 45 (667–783) | 283 038 ± 2 828 (278 501–285 514) | 4.34 ± 0.28 (4.09–4.66) |
| MLP | 5 | 471 ± 114 (340–605) | 19.2 ± 24.6 (0.9–62.3) | 24.3 ± 2.5 (22.1–28.6) | 2 870 ± 148 (2 740–3 098) | 902 ± 88 (823–1 051) | 294 735 ± 5 264 (288 139–300 384) | 4.11 ± 0.02 (4.09–4.14) |

Kaynak: `analiz/tablolar/degiskenlik_89haz_set.csv`, `degiskenlik_89haz_ozet.csv` (k6 özetleri ve Prometheus, k6 penceresi). MLP: 9 Haziran 09:31–17:25 beş set koşusu; 07:44 ön koşusu dışlanmıştır. Basamakta her set dört VU koşusunun birleşik penceresidir; k6 p95 set içinde dört koşunun ortalamasıdır.

**Tablo 24:** 8–9 Haziran ani artış senaryosunda set bazında değişkenlik (ortalama ± standart sapma (en küçük–en büyük))

| Yöntem | n | k6 p95 (ms) | SLO ihlali (%) | Ort. pod | Ort. CPU (mCPU) | Ort. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 5 | 1 381 ± 126 (1 263–1 569) | 89.2 ± 0.4 (88.5–89.4) | 24.3 ± 2.3 (21.1–27.3) | 1 694 ± 131 (1 505–1 869) | 905 ± 85 (784–1 001) | 59 093 ± 2 344 (55 767–62 307) | 4.04 ± 0.12 (3.90–4.22) |
| KEDA | 5 | 1 230 ± 213 (928–1 446) | 85.0 ± 7.4 (74.0–91.3) | 32.3 ± 1.5 (30.4–34.5) | 2 620 ± 369 (2 207–3 048) | 1 187 ± 30 (1 163–1 223) | 68 398 ± 4 051 (63 140–73 493) | 4.54 ± 0.65 (4.06–5.67) |
| MLP | 5 | 1 346 ± 299 (1 002–1 800) | 83.9 ± 8.3 (70.9–90.4) | 28.1 ± 6.2 (17.8–33.0) | 2 196 ± 649 (1 319–2 950) | 1 066 ± 232 (683–1 247) | 63 943 ± 8 488 (50 584–72 189) | 3.96 ± 0.08 (3.87–4.05) |

Kaynak: `analiz/tablolar/degiskenlik_89haz_set.csv`, `degiskenlik_89haz_ozet.csv` (k6 özetleri ve Prometheus, k6 penceresi). MLP: 9 Haziran 09:31–17:25 beş set koşusu; 07:44 ön koşusu dışlanmıştır. HPA ve KEDA için 8 Haziran 21:05–23:03 arasındaki ilk tur (tur A) kullanılmıştır; 9 Haziran 03:28–05:26 arasındaki ikinci tur (tur B) dışlanmıştır.

**Tablo 25:** 8–9 Haziran Poisson senaryosunda set bazında değişkenlik (ortalama ± standart sapma (en küçük–en büyük))

| Yöntem | n | k6 p95 (ms) | SLO ihlali (%) | Ort. pod | Ort. CPU (mCPU) | Ort. bellek (MiB) | k6 istek | Hata oranı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HPA | 5 | 438 ± 149 (296–644) | 9.9 ± 12.1 (0.0–27.7) | 35.3 ± 7.7 (27.2–44.4) | 2 430 ± 405 (1 959–2 842) | 1 299 ± 279 (1 002–1 621) | 110 771 ± 5 922 (103 049–118 619) | 4.11 ± 0.07 (4.00–4.19) |
| KEDA | 5 | 1 980 ± 298 (1 506–2 274) | 68.1 ± 21.4 (35.1–87.6) | 36.2 ± 7.5 (24.4–44.9) | 2 002 ± 526 (1 517–2 866) | 1 346 ± 266 (923–1 626) | 110 763 ± 5 915 (103 048–118 595) | 4.72 ± 0.65 (4.08–5.50) |
| MLP | 5 | 1 465 ± 689 (757–2 156) | 74.8 ± 16.7 (52.0–89.3) | 31.3 ± 3.4 (27.9–35.7) | 1 813 ± 288 (1 389–2 108) | 1 159 ± 124 (1 027–1 316) | 109 795 ± 4 216 (105 481–116 713) | 4.73 ± 1.20 (4.00–6.85) |

Kaynak: `analiz/tablolar/degiskenlik_89haz_set.csv`, `degiskenlik_89haz_ozet.csv` (k6 özetleri ve Prometheus, k6 penceresi). MLP: 9 Haziran 09:31–17:25 beş set koşusu; 07:44 ön koşusu dışlanmıştır. HPA/KEDA koşularında tohum 1000 + set, MLP koşularında 3000 + set kullanılmıştır (aşama hedefleri farklıdır).

**Tablo 26:** 8–9 Haziran basamak senaryosunda VU düzeyine göre değişkenlik (ortalama ± standart sapma)

| VU | Yöntem | n | k6 p95 (ms) | SLO ihlali (%) | Ort. pod |
|---:|---|---:|---:|---:|---:|
| 50 | HPA | 5 | 507 ± 125 | 18.6 ± 30.3 | 9.7 ± 1.2 |
| 50 | KEDA | 5 | 648 ± 142 | 45.8 ± 30.5 | 8.4 ± 2.4 |
| 50 | MLP | 5 | 329 ± 54 | 2.5 ± 2.5 | 9.8 ± 1.3 |
| 100 | HPA | 5 | 528 ± 123 | 18.8 ± 31.3 | 18.1 ± 1.1 |
| 100 | KEDA | 5 | 679 ± 193 | 45.7 ± 27.1 | 11.1 ± 1.1 |
| 100 | MLP | 5 | 597 ± 182 | 35.7 ± 37.1 | 13.5 ± 1.5 |
| 200 | HPA | 5 | 526 ± 153 | 17.2 ± 35.8 | 34.0 ± 1.5 |
| 200 | KEDA | 5 | 701 ± 177 | 52.6 ± 40.4 | 19.9 ± 3.5 |
| 200 | MLP | 5 | 463 ± 185 | 17.2 ± 32.3 | 29.2 ± 8.9 |
| 400 | HPA | 5 | 477 ± 175 | 16.1 ± 32.1 | 40.2 ± 1.0 |
| 400 | KEDA | 5 | 791 ± 169 | 62.8 ± 29.2 | 28.9 ± 2.4 |
| 400 | MLP | 5 | 495 ± 160 | 19.0 ± 30.2 | 32.3 ± 2.1 |

Kaynak: `analiz/tablolar/degiskenlik_89haz_step_vu.csv`.

**Tablo 27:** 8–9 Haziran verisinde keşifsel karşılaştırma testleri (Kruskal–Wallis ve Holm düzeltmeli ikili Mann–Whitney U; p / p_Holm)

| Senaryo | Ölçüt | KW H | KW p | HPA–KEDA | HPA–MLP | KEDA–MLP |
|---|---|---:|---:|---:|---:|---:|
| Basamak | k6 p95 | 9.50 | 0.009 | 0.008 / 0.024 | 0.690 / 0.690 | 0.008 / 0.024 |
| Basamak | SLO ihlali (%) | 7.28 | 0.026 | 0.008 / 0.024 | 1.000 / 1.000 | 0.056 / 0.111 |
| Basamak | Ort. pod | 11.58 | 0.003 | 0.008 / 0.024 | 0.032 / 0.032 | 0.008 / 0.024 |
| Basamak | Ort. CPU | 11.18 | 0.004 | 0.008 / 0.024 | 0.056 / 0.056 | 0.008 / 0.024 |
| Ani artış | k6 p95 | 0.98 | 0.613 | 0.421 / 1.000 | 0.690 / 1.000 | 0.690 / 1.000 |
| Ani artış | SLO ihlali (%) | 0.47 | 0.792 | 0.841 / 1.000 | 0.690 / 1.000 | 0.841 / 1.000 |
| Ani artış | Ort. pod | 7.22 | 0.027 | 0.008 / 0.024 | 0.222 / 0.444 | 0.222 / 0.444 |
| Ani artış | Ort. CPU | 7.22 | 0.027 | 0.008 / 0.024 | 0.222 / 0.444 | 0.222 / 0.444 |
| Poisson | k6 p95 | 10.22 | 0.006 | 0.008 / 0.024 | 0.008 / 0.024 | 0.222 / 0.222 |
| Poisson | SLO ihlali (%) | 9.50 | 0.009 | 0.008 / 0.024 | 0.008 / 0.024 | 0.690 / 0.690 |
| Poisson | Ort. pod | 1.46 | 0.482 | 0.841 / 1.000 | 0.690 / 1.000 | 0.222 / 0.667 |
| Poisson | Ort. CPU | 3.78 | 0.151 | 0.310 / 0.619 | 0.056 / 0.167 | 0.690 / 0.690 |

Kaynak: `analiz/tablolar/kesifsel_testler_89haz.csv`. Keşifsel niteliktedir: grup başına n = 5, koşu sırası rastgeleleştirilmemiştir; n = 5'e karşı 5 için tam Mann–Whitney testinde ulaşılabilecek en küçük iki yönlü p değeri 0.008'dir.

**Tablo 28:** 8–9 Haziran'da k6 hata oranı %4.15'i aşan koşularda başarısız isteklerin türlerine ayrılması

| Senaryo | Yöntem | Koşu (> %4.15 / toplam) | k6 istek | k6 hata (%) | HTTP 5xx (%) | Zaman aşımı / bağlantı hatası (%) | Prometheus 5xx (%) | Düşürülen iterasyon |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Basamak | HPA | 6 / 20 | 384 427 | 4.19 | 4.19 | 0.00 | 4.07 | 0 |
| Basamak | KEDA | 9 / 20 | 574 963 | 4.72 | 4.13 | 0.60 | 4.04 | 0 |
| Basamak | MLP | 4 / 20 | 122 227 | 4.34 | 4.23 | 0.11 | 4.08 | 0 |
| Ani artış | HPA | 1 / 5 | 55 767 | 4.22 | 4.10 | 0.12 | 4.03 | 0 |
| Ani artış | KEDA | 4 / 5 | 272 792 | 4.64 | 3.98 | 0.66 | 3.89 | 0 |
| Ani artış | MLP | 0 / 5 | – | – | – | – | – | – |
| Poisson | HPA | 2 / 5 | 231 478 | 4.18 | 4.18 | 0.00 | 4.14 | 0 |
| Poisson | KEDA | 3 / 5 | 328 825 | 5.14 | 4.10 | 1.04 | 4.02 | 32 |
| Poisson | MLP | 2 / 5 | 213 570 | 5.68 | 4.03 | 1.66 | 4.04 | 358 |

Kaynak: `analiz/tablolar/hata_ayristirma_89haz.csv` (koşu bazında). k6 hata = `http_req_failed`; zaman aşımı / bağlantı hatası = durum kodu alınamayan istekler (k6 kontrolü `200 ≤ status < 600` başarısız); HTTP 5xx = fark. Prometheus 5xx = pencere içindeki `increase(http_requests_total{http_status=~"5.."})` / toplam. Oranlar koşulardaki istekler üzerinden toplanarak hesaplanmıştır. Düşürülen iterasyon yalnız Poisson (`ramping-arrival-rate`) yürütücüsünde tanımlıdır.

## 4.6.1 Tepki süreleri

**Tablo 29:** 13 Haziran koşularında ölçeklendirme tepki süreleri (s; yük başlangıcından, ani artış sütunlarında artışın başladığı 180. saniyeden itibaren)

| Senaryo | Yöntem | Başl. replika | İlk artış istenen | İlk artış hazır | Tepe pod | Tepeye istenen | Tepeye hazır | Ani artış: ilk artış istenen | Ani artış: ilk artış hazır | Ani artış: tepeye istenen | Ani artış: tepeye hazır |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Basamak 50 VU | HPA | 1 | 65 | 65 | 14 | 215 | 245 | – | – | – | – |
| Basamak 50 VU | KEDA | 1 | 75 | 75 | 15 | 255 | 255 | – | – | – | – |
| Basamak 50 VU | MLP | 1 | 20 | 50 | 12 | 350 | 350 | – | – | – | – |
| Basamak 50 VU | LR | 1 | 55 | 55 | 13 | 235 | 235 | – | – | – | – |
| Basamak 50 VU | SVR | 1 | 5 | 35 | 13 | 335 | 335 | – | – | – | – |
| Basamak 100 VU | HPA | 1 | 70 | 70 | 31 | 370 | 370 | – | – | – | – |
| Basamak 100 VU | KEDA | 1 | 55 | 55 | 26 | 475 | 475 | – | – | – | – |
| Basamak 100 VU | MLP | 3 | 95 | 95 | 25 | 425 | 425 | – | – | – | – |
| Basamak 100 VU | LR | 1 | 40 | 40 | 21 | 490 | 520 | – | – | – | – |
| Basamak 100 VU | SVR | 2 | 100 | 100 | 26 | 430 | 430 | – | – | – | – |
| Basamak 200 VU | HPA | 1 | 55 | 55 | 60 | 565 | 565 | – | – | – | – |
| Basamak 200 VU | KEDA | 1 | 90 | 90 | 50 | 600 | 630 | – | – | – | – |
| Basamak 200 VU | MLP | 1 | 30 | 30 | 48 | 600 | 600 | – | – | – | – |
| Basamak 200 VU | LR | 1 | 30 | 60 | 38 | 630 | 630 | – | – | – | – |
| Basamak 200 VU | SVR | 2 | 110 | 110 | 54 | 590 | 590 | – | – | – | – |
| Basamak 400 VU | HPA | 1 | 60 | 60 | 60 | 600 | 600 | – | – | – | – |
| Basamak 400 VU | KEDA | 1 | 85 | 85 | 60 | 775 | 775 | – | – | – | – |
| Basamak 400 VU | MLP | 1 | 65 | 65 | 57 | 665 | 665 | – | – | – | – |
| Basamak 400 VU | LR | 1 | 35 | 35 | 60 | 755 | 755 | – | – | – | – |
| Basamak 400 VU | SVR | 2 | 110 | 110 | 60 | 710 | 710 | – | – | – | – |
| Ani artış | HPA | 1 | 50 | 50 | 30 | 230 | 260 | 20 | 50 | 50 | 80 |
| Ani artış | KEDA | 1 | 115 | 115 | 60 | 235 | 235 | 25 | 25 | 55 | 55 |
| Ani artış | MLP | 1 | 50 | 80 | 60 | 350 | 350 | 20 | 20 | 170 | 170 |
| Ani artış | LR | 1 | 45 | 45 | 43 | 285 | 285 | 45 | 45 | 105 | 105 |
| Ani artış | SVR | 1 | 20 | 20 | 34 | 410 | 410 | 20 | 50 | 230 | 230 |
| Poisson | HPA | 1 | 35 | 65 | 54 | 575 | 605 | – | – | – | – |
| Poisson | KEDA | 1 | 55 | 55 | 60 | 205 | 235 | – | – | – | – |
| Poisson | MLP | 1 | 30 | 30 | 45 | 270 | 300 | – | – | – | – |
| Poisson | LR | 1 | 65 | 65 | 22 | 1 055 | 1 055 | – | – | – | – |
| Poisson | SVR | 1 | 30 | 30 | 39 | 750 | 750 | – | – | – | – |

Kaynak: Prometheus `kube_deployment_spec_replicas` (istenen) ve `kube_deployment_status_replicas_available` (hazır), 5 s adım; çözünürlük ±5 s (`analiz/tablolar/tepki_13haz.csv`). Her iki ölçüde başvuru değeri saat sıfırındaki istenen replika sayısıdır; hazır pod için ilk artış, hazır pod sayısının bu değeri ilk kez aştığı andır. Başlangıç replikası 1'den büyük olan koşularda ilk artış süresi başlangıç değerinin aşılmasını ölçer.

**Tablo 30:** 8–9 Haziran tepki süreleri, istenen replika (s; ortalama ± standart sapma (en küçük–en büyük), n = 5 set)

| Senaryo | Yöntem | İlk artış | Tepeye ulaşma | Ani artış: ilk artış | Ani artış: tepeye |
|---|---|---:|---:|---:|---:|
| Basamak | HPA | 62 ± 7 (52–70) | 498 ± 35 (468–552) | – | – |
| Basamak | KEDA | 66 ± 12 (48–78) | 536 ± 30 (492–565) | – | – |
| Basamak | MLP | 28 ± 6 (22–35) | 500 ± 80 (360–565) | – | – |
| Ani artış | HPA | 44 ± 10 (35–60) | 257 ± 7 (250–265) | 39 ± 20 (5–55) | 77 ± 7 (70–85) |
| Ani artış | KEDA | 60 ± 7 (55–70) | 259 ± 20 (240–285) | 48 ± 14 (30–65) | 79 ± 20 (60–105) |
| Ani artış | MLP | 46 ± 18 (30–75) | 427 ± 43 (355–470) | 27 ± 25 (5–70) | 247 ± 43 (175–290) |
| Poisson | HPA | 68 ± 13 (50–80) | 356 ± 352 (170–985) | – | – |
| Poisson | KEDA | 61 ± 13 (40–75) | 247 ± 35 (195–280) | – | – |
| Poisson | MLP | 36 ± 11 (20–45) | 652 ± 286 (325–985) | – | – |

Kaynak: `analiz/tablolar/degiskenlik_89haz_set.csv`. Basamakta set değeri dört VU koşusunun ortancasıdır.

## 4.6.2 Hesaplama maliyeti

**Tablo 31:** Modellerin eğitim ve tahmin maliyeti (n_eğitim = 5 854, d = 5)

| Model | Eğitim süresi, ortanca (en küçük–en büyük), 5 tekrar | Toplu tahmin, 1 324 satır (ms) | Tek satır tahmin p50 / p95 (ms) | Model dosyası (bayt) | Model büyüklüğü |
|---|---:|---:|---:|---:|---:|
| LR | 1.5 ms (1.4–2.0) | 0.45 | 0.358 / 0.557 | 2 677 | 5 katsayı + sabit |
| SVR (RBF) | 0.607 s (0.595–0.649) | 117.0 | 0.511 / 0.766 | 328 040 | 5 411 destek vektörü |
| MLP (64, 32) | 18.83 s (18.66–18.91) | 1.62 | 0.375 / 0.538 | 104 711 | 2 497 parametre, 992 epoch |

Kaynak: `sure-olcumleri.md` §3 (ölçüm 26.10.2026; WSL 2, Python 3.12.3, scikit-learn 1.4.1.post1).

**Tablo 32:** Veri hattı ve canlı döngü süreleri

| Adım | Süre |
|---|---:|
| Prometheus dışa aktarma, 13 Haziran penceresi (9.98 sa, 7 150 satır) | 10.4–11.4 s |
| Prometheus dışa aktarma, 18–19 Mayıs penceresi (13.45 sa, 9 685 satır) | 25.0–25.1 s |
| Ön işleme (`preprocess_split.py`, 9 685 → 7 178 satır) | 0.61–0.81 s |
| Eğitim betiği uçtan uca (`train_model.py`, üç model) | 20.25–20.75 s |
| Canlı döngü ek yükü (7 sorgu + tahmin), 13 Haziran, ortanca | 32 ms (MLP), 32 ms (LR), 33 ms (SVR) |
| Canlı döngü ek yükü, 13 Haziran, p95 | 310 ms (MLP), 305 ms (LR), 300 ms (SVR) |
| `kubectl scale` çağrısının döngüye eklediği süre (ortanca farkı) | 0.24–0.29 s |
| Etkin karar periyodu, ortanca | 5.03 s |
| 7 PromQL sorgusu, ardışık (geçmiş veri üzerinde, ortanca / p95) | 64.0 / 75.5 ms |

Kaynak: `sure-olcumleri.md` §1, §2, §4, §5 (dışa aktarma, ön işleme ve sorgu süreleri 26.10.2026 ölçümü; döngü süreleri 13 Haziran canlı ölçekleyici CSV kayıtları).
