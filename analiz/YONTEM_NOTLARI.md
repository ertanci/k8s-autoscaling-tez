# Bölüm 4 Analizi — Yöntem Notları

Bu not, `analiz/bulgular-tablolari.md` tablolarının ve `sekiller/bolum4/sekil10–18.png` şekillerinin nasıl üretildiğini belgeler. Proje kökü `LS/ = C:\ertanc\tez_deneme1\load-simulator\` salt-okunur kullanılmıştır; bütün çıktılar `tez_yazim/analiz/` ve `tez_yazim/sekiller/bolum4/` altındadır. Hazırlanma: 26.10.2026.

## 1. Yeniden üretim

```
# WSL (deneylerde kullanılan ortam: Python 3.12.3, pandas 2.1.4, SciPy 1.11.4), Prometheus açık olmalı
cd /mnt/c/ertanc/tez_deneme1/tez_yazim/analiz
python3 analiz.py                 # Prometheus'tan çeker → tablolar/*.csv (~1 dk)
python3 bulgular_tablolari.py     # tablolar/*.csv → bulgular-tablolari.md
# Windows (Times New Roman için), yalnız matplotlib + numpy
cd C:\ertanc\tez_deneme1\tez_yazim\sekiller\kaynak
python bolum4_sekiller.py         # tablolar/*.csv → ../bolum4/sekil10–18.png
```

## 2. Ölçüm penceresi (karar A1)

- Her koşunun penceresi `LS/results/metrics/experiment_timeline.csv` içindeki `[start_ts, end_ts]` aralığıdır (k6'nın başladığı ve bittiği an, Unix epoch, UTC). Prometheus `query_range` bu aralıkta `step = 5 s` ile, `start_ts`'den başlayarak sorgulanmıştır; uç noktalar dahildir. Bu nedenle bir koşunun örnek sayısı ⌊(end − start)/5⌋ + 1'dir (ör. 421 s → 85 örnek).
- Bütün yöntemler aynı tanımla değerlendirilmiştir. ML koşularında yük bittikten sonraki scale-down beklemesi ve basamak senaryosunda VU seviyeleri arasındaki boşluklar pencereye **girmez**.
- Basamak senaryosunun yöntem düzeyindeki değerleri, dört VU koşusunun 5 s örneklerinin birleştirilmesiyle hesaplanmıştır (556 örnek = 85 + 109 + 157 + 205; 46,33 dk). k6 p95 ve k6 ortalama gecikme için ise dört koşunun aritmetik ortalaması alınmıştır (Bölüm 3.12 tanımı, `build_thesis_results_table.py` 184 ile aynı). k6 hata oranı basamakta istek sayısıyla ağırlıklandırılmıştır (eski tablo koşu ortalaması alıyordu; fark ≤ 0,04 puan, CSV'de her ikisi de var: `k6_hata_yuzde`, `k6_hata_yuzde_kosu_ort`).
- Ani artış senaryosunda tepki süreleri hem yük başlangıcından hem de artışın başladığı 180. saniyeden ölçülmüştür (Bölüm 3.12.3). Diğer bütün metrikler tam k6 penceresi üzerindendir.

### 13 Haziran pencereleri (UTC+3)

| Yöntem | Senaryo | VU/λ | run_id | Başlangıç | Bitiş | Süre (s) | Örnek |
|---|---|---:|---|---|---|---:|---:|
| HPA | step | 50 | `20260613_015527_HPA_Set1_50VUs` | 01:55:27 | 02:02:28 | 421 | 85 |
| HPA | step | 100 | `20260613_020621_HPA_Set1_100VUs` | 02:06:21 | 02:15:22 | 541 | 109 |
| HPA | step | 200 | `20260613_021936_HPA_Set1_200VUs` | 02:19:36 | 02:32:37 | 781 | 157 |
| HPA | step | 400 | `20260613_023731_HPA_Set1_400VUs` | 02:37:31 | 02:54:32 | 1021 | 205 |
| KEDA | step | 50 | `20260613_030114_KEDA_Set1_50VUs` | 03:01:14 | 03:08:15 | 421 | 85 |
| KEDA | step | 100 | `20260613_031137_KEDA_Set1_100VUs` | 03:11:37 | 03:20:38 | 541 | 109 |
| KEDA | step | 200 | `20260613_032431_KEDA_Set1_200VUs` | 03:24:31 | 03:37:32 | 781 | 157 |
| KEDA | step | 400 | `20260613_034105_KEDA_Set1_400VUs` | 03:41:05 | 03:58:06 | 1021 | 205 |
| HPA | spike | 400 | `20260613_040709_HPA_Spike_Set1_50_to_400` | 04:07:09 | 04:15:25 | 496 | 100 |
| KEDA | spike | 400 | `20260613_041935_KEDA_Spike_Set1_50_to_400` | 04:19:35 | 04:27:51 | 496 | 100 |
| HPA | poisson | 110 | `20260613_043527_HPA_Poisson_Set1_Mean110RPS` | 04:35:27 | 04:53:28 | 1081 | 217 |
| KEDA | poisson | 110 | `20260613_045936_KEDA_Poisson_Set1_Mean110RPS` | 04:59:36 | 05:17:37 | 1081 | 217 |
| MLP | step | 50 | `20260613_052612_ML_Set1_50VUs` | 05:26:12 | 05:33:13 | 421 | 85 |
| MLP | step | 100 | `20260613_053454_ML_Set1_100VUs` | 05:34:54 | 05:43:55 | 541 | 109 |
| MLP | step | 200 | `20260613_054658_ML_Set1_200VUs` | 05:46:58 | 05:59:59 | 781 | 157 |
| MLP | step | 400 | `20260613_060323_ML_Set1_400VUs` | 06:03:23 | 06:20:24 | 1021 | 205 |
| MLP | spike | 400 | `20260613_062539_ML_Spike_Set1_50_to_400` | 06:25:39 | 06:33:56 | 497 | 100 |
| MLP | poisson | 110 | `20260613_063902_ML_Poisson_Set1_Mean110RPS` | 06:39:02 | 06:57:03 | 1081 | 217 |
| LR | step | 50 | `20260613_070505_ML_Set1_50VUs` | 07:05:05 | 07:12:05 | 420 | 85 |
| LR | step | 100 | `20260613_071418_ML_Set1_100VUs` | 07:14:18 | 07:23:18 | 540 | 109 |
| LR | step | 200 | `20260613_072530_ML_Set1_200VUs` | 07:25:30 | 07:38:32 | 782 | 157 |
| LR | step | 400 | `20260613_074125_ML_Set1_400VUs` | 07:41:25 | 07:58:26 | 1021 | 205 |
| LR | spike | 400 | `20260613_080343_ML_Spike_Set1_50_to_400` | 08:03:43 | 08:11:58 | 495 | 100 |
| LR | poisson | 110 | `20260613_081627_ML_Poisson_Set1_Mean110RPS` | 08:16:27 | 08:34:27 | 1080 | 217 |
| SVR | step | 50 | `20260613_084057_ML_Set1_50VUs` | 08:40:57 | 08:47:57 | 420 | 85 |
| SVR | step | 100 | `20260613_090319_ML_Set1_100VUs` | 09:03:19 | 09:12:20 | 541 | 109 |
| SVR | step | 200 | `20260613_092742_ML_Set1_200VUs` | 09:27:42 | 09:40:43 | 781 | 157 |
| SVR | step | 400 | `20260613_095611_ML_Set1_400VUs` | 09:56:11 | 10:13:11 | 1020 | 205 |
| SVR | spike | 400 | `20260613_101738_ML_Spike_Set1_50_to_400` | 10:17:38 | 10:25:54 | 496 | 100 |
| SVR | poisson | 110 | `20260613_104332_ML_Poisson_Set1_Mean110RPS` | 10:43:32 | 11:01:33 | 1081 | 217 |

13 Haziran ML yöntem eşlemesi log sırasına göredir (MLP 05:24–07:00, LR 07:03–08:36, SVR 08:39–11:17; `full_experiment_20260613_015333.log`, canlı log başlıkları "Model: mlp / linear_regression / svr"). 8–9 Haziran pencereleri (90 koşu) `tablolar/kosu_bazli_metrikler.csv` içindedir (`baslangic_tr`, `bitis_tr`, `start_ts`, `end_ts`).

## 3. Kullanılan sorgular

`analiz.py` içindeki `QUERIES` sözlüğü; ifadeler `export_metrics.py`, `predict_live.py` ve `dashboard.json` ile aynıdır. `F = exported_endpoint!="/metrics",exported_endpoint!="/health"`.

| Ad | PromQL | Kullanım |
|---|---|---|
| rps | `sum(rate(http_requests_total{F}[1m]))` | zaman grafiği, Prom. ortalama RPS |
| p95 | `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{F}[1m])) by (le))` | Prom. p95 ort./maks., gecikme SLO'su |
| err | `sum(rate(http_requests_total{http_status=~"5..",F}[1m])) / clamp_min(sum(rate(http_requests_total{F}[1m])), 0.0001)` | hata SLO'su |
| cpu | `sum(rate(container_cpu_usage_seconds_total{namespace="default",pod=~"autoscale-test-service-.*",container="ats"}[1m])) * 1000` | ort./maks. CPU (mCPU) |
| pods | `sum(kube_deployment_status_replicas_available{namespace="default",deployment="autoscale-test-service"})` | ort./maks. pod, hazır tepki süresi |
| spec | `sum(kube_deployment_spec_replicas{namespace="default",deployment="autoscale-test-service"})` | istenen tepki süresi, başlangıç replikası |
| inprog | `sum(http_requests_in_progress{F})` | (CSV'de; tablolarda kullanılmadı) |
| mem_total | `sum(container_memory_working_set_bytes{namespace="default",pod=~"autoscale-test-service-.*",container="ats"}) / 1024 / 1024` | **yeni**: toplam bellek (MiB) |
| mem_pod | `avg(container_memory_working_set_bytes{…aynı seçici…}) / 1024 / 1024` | **yeni**: pod başına bellek (MiB) |

Hesap kuralları:
- Gecikme ihlali: `p95 > 0,5`; hata ihlali: `err > 0,05`; toplam: VEYA. p95'in NaN olduğu örnekler (sıfır trafik) ihlal sayılmaz ve p95 ortalamasına girmez. İhlal süresi = örnek × 5 s; oran = ihlal örneği / penceredeki örnek (Eşitlik 3.3).
- Tepki: "ilk artış" = saat sıfırındaki **istenen** replika sayısının (`kube_deployment_spec_replicas`) ilk kez aşıldığı an; istenen seri için de hazır pod serisi (`kube_deployment_status_replicas_available`) için de başvuru değeri budur. "Tepeye" = pencere içi en büyük değere ilk ulaşılan an (istenen ve hazır ayrı). Ani artış sütunlarında saat sıfırı 180. saniyedir. İstenen replika bütün yöntemlerde (HPA, KEDA ve `kubectl scale` ile doğrudan `spec.replicas` yazan ML ölçekleyicileri) aynı metrikten okunur; HPA'nın kendi `desired` metriği kullanılmaz.
  - **Tanım düzeltmesi (26.10.2026, jüri A2):** İlk sürümde hazır pod serisi kendi başlangıç değerine göre ölçülüyordu. LR ani artış koşusunda 180. saniyede istenen 15, hazır 14 idi (165. saniyede verilmiş bir kararın son podu henüz hazır değildi); bu pod 195. saniyede hazır olunca "hazır ilk artış 15 s < istenen 45 s" görünümü oluştu. Ham seride (`zaman_serisi_13haz.csv`, LR spike t = 160–240 s) istenen 12 → 15 (165 s) → 33 (225 s), hazır 12 → 14 (165 s) → 15 (195 s) → 20 (225 s) → 42 (255 s) değerleri bunu doğrular. Ortak başvuru değeriyle LR değeri 45 s olmuştur. 120 koşunun hiçbirinde başka bir değer değişmemiştir (koşu bazında karşılaştırma yapıldı).
- k6 sütunları (`k6_p95_ms`, `k6_ort_ms`, `k6_hata_yuzde`, `k6_rps`, `k6_istek`): `LS/results/k6/<senaryo>/<run_id>_summary.json` → `http_req_duration.p(95)`, `.avg`, `http_req_failed.value`, `http_reqs.rate/count`.
- 8–9 Haziran set değeri: basamakta dört koşunun birleşimi (örnek ağırlıklı ortalama, toplam ihlal / toplam örnek); tepki süreleri için dört koşunun ortancası.
- Keşifsel testler: Kruskal–Wallis (HPA, KEDA, MLP; set düzeyi, n = 5/grup) ve iki yönlü tam Mann–Whitney U, üç ikili karşılaştırma için Holm düzeltmesi. Dunn testi yerine Mann–Whitney seçilmiştir (scikit-posthocs kurulu değil; n = 5 için tam dağılım kullanılabiliyor).

## 4. Dışlanan koşular (`tablolar/dislanan_kosular.csv`)

| Koşu(lar) | Neden |
|---|---|
| `20260602_003648_ML_Poisson_Set1_Mean110RPS` | Hatalı `end_ts` (60 592 s). Zaten 8–9 / 13 Haziran kapsamı dışında. |
| 9 Haziran 03:28–05:26 HPA/KEDA ani artış koşuları (10 koşu, "tur B") | 8–9 Haziran'da HPA/KEDA ani artış iki kez koşulmuş. **Tur A (8 Haziran 21:05–23:03) kullanılmıştır**: betikteki sıra (basamak → ani artış → Poisson) içindeki ilk tur odur ve MLP'nin tek ani artış turu gibi her yöntemin ilk ani artış turudur. Tur B duyarlılık için ayrıca hesaplandı (`tablolar/duyarlilik_spike_tur_B_89haz.csv`): k6 p95 HPA 1 414 ± 333 ms, KEDA 1 442 ± 422 ms; toplam SLO ihlali HPA %85,5, KEDA %84,0 (tur A: HPA 1 381 ± 126 ms / %89,2; KEDA 1 230 ± 213 ms / %85,0). |
| 9 Haziran 07:44–09:18 MLP ön koşusu (SETS = 1, 6 koşu) | Beş setlik final MLP turu (09:31–17:25) ayrı bir süreçtir; ön koşu dahil edilseydi MLP için n = 6 olurdu. |
| 18–19 Mayıs, 31 Mayıs–1 Haziran, 1–3 Haziran koşuları | Kapsam dışı (eğitim verisi, Poisson ön deneyi, ML denemeleri). |

Kapsanan: 13 Haziran 30 koşu + 8–9 Haziran 90 koşu (HPA, KEDA, MLP × [basamak 5×4, ani artış 5, Poisson 5]) = 120 koşu. Hiçbir koşuda pod serisinde eksik örnek yoktur (`eksik_ornek_pods = 0`).

## 5. Eski tablolarla fark (`LS/results/metrics/thesis_autoscaling_results_table.csv` ↔ `tablolar/karsilastirma_13haz.csv`)

Eski tablo HPA/KEDA için k6 START/END log satırlarını, ML için ise ilk `START ML … LOAD` → `Stopping ML autoscaler` aralığını kullanıyordu (scale-down beklemesi ve VU seviyeleri arası boşluk dahil). Tam karşılaştırma: `tablolar/eski_yeni_karsilastirma.csv`.

### 5.1 HPA ve KEDA (aynı pencere tanımı → yakın olmalı) — doğrulandı

| Senaryo | Yöntem | Örnek eski → yeni | SLO dk eski → yeni | Ort. pod eski → yeni | Ort. CPU eski → yeni |
|---|---|---|---|---|---|
| step | HPA | 552 → 556 | 10,42 → 10,17 | 28,82 → 28,62 | 3 036 → 3 018 |
| step | KEDA | 554 → 556 | 28,67 → 28,83 | 21,10 → 21,03 | 2 513 → 2 505 |
| spike | HPA | 100 → 100 | 7,42 → 7,33 | 17,14 → 17,14 | 1 218 → 1 220 |
| spike | KEDA | 100 → 100 | 7,50 → 7,50 | 32,69 → 32,69 | 1 866 → 1 866 |
| poisson | HPA | 216 → 217 | 0,08 → 0,08 | 44,33 → 44,13 | 2 966 → 2 962 |
| poisson | KEDA | 216 → 217 | 15,92 → 16,00 | 43,53 → 43,33 | 2 031 → 2 024 |

Farklar ±1 örnek (5 s) düzeyindedir. Nedenleri: (i) eski hesap log satırlarının saniyesini (k6 süreci başlamadan önce/sonra yazılır), yeni hesap timeline epoch'larını kullanır; (ii) eski hesap `metrics_20260613.csv`'nin 01:21:05'e hizalı 5 s ızgarasını, yeni hesap her koşunun kendi başlangıcına hizalı ızgarayı kullanır; (iii) eski `pod_count` "available or ready or Running count" zinciriydi, yeni yalnız `available`'dır. Ek çapraz doğrulama: aynı timeline pencereleri `metrics_20260613.csv` üzerinde uygulandığında koşu bazında ortalama pod farkı ≤ 0,21, ortalama CPU farkı ≤ 21 mCPU, SLO süresi farkı ≤ 0,25 dk (`tablolar/capraz_dogrulama_csv_prom.csv`). Büyük sapma yoktur.

### 5.2 ML yöntemleri (pencere değişti → beklenen sapma)

| Senaryo | Yöntem | Örnek eski → yeni | SLO dk eski → yeni | Ort. pod eski → yeni | Ort. CPU eski → yeni |
|---|---|---|---|---|---|
| step | MLP | 687 → 556 | 14,75 → 13,17 | 20,96 → 22,51 | 2 368 → 2 869 |
| step | LR | 675 → 556 | 2,58 → 2,00 | 20,73 → 22,37 | 2 502 → 2 978 |
| step | SVR | 1 131 → 556 | 26,92 → 24,92 | 14,93 → **24,92** | 1 438 → **2 867** |
| spike | MLP | 132 → 100 | 5,92 → 5,75 | 29,05 → 32,14 | 2 179 → 2 806 |
| spike | LR | 126 → 100 | 6,75 → 6,25 | 23,52 → 26,08 | 2 100 → 2 615 |
| spike | SVR | 285 → 100 | 5,17 → 4,50 | 7,92 → **17,26** | 458 → **1 261** |
| poisson | MLP | 261 → 217 | 11,42 → 11,17 | 30,91 → 33,90 | 1 542 → 1 772 |
| poisson | LR | 242 → 217 | 2,00 → 1,50 | 17,64 → 17,87 | 1 909 → 2 070 |
| poisson | SVR | 402 → 217 | 17,08 → 16,17 | 16,69 → **26,31** | 919 → **1 634** |

Neden: eski ML pencerelerinin içinde boşta geçen (düşük pod, düşük CPU, ihlalsiz) süreler vardı; bunlar ortalamaları aşağı, mutlak ihlal dakikasını ise hafifçe yukarı (yük bitiminden sonraki 1 dk'lık `rate` kuyruğu) çekiyordu. SVR'de etki en büyüktür çünkü SVR penceresi üç 900 s scale-down zaman aşımını da içeriyordu. Eşit pencereyle SVR'nin ortalama pod sayısı basamakta 14,9'dan 24,9'a, ani artışta 7,9'dan 17,3'e, Poisson'da 16,7'den 26,3'e çıkmıştır; yani eski tablodaki "SVR az kaynakla çalışıyor" görünümü büyük ölçüde pencere artefaktıdır. MLP ve LR'de ortalama pod 1,5–3 pod, ortalama CPU 160–630 mCPU artmıştır. k6 tarafı (p95, ortalama gecikme, istek sayısı) değişmemiştir; k6 değerleri eski tabloyla birebir aynıdır (hata oranı basamak satırında yalnız ağırlıklandırma nedeniyle ≤ 0,04 puan farklıdır).

## 6. Bölüm 3 metniyle uyum notları (yazar için)

1. Bölüm 3.11.2 (satır ~444) 8–9 Haziran için "ortanca ve en küçük–en büyük aralığı" der; koordinatör kararı "ortalama ± standart sapma ve en küçük–en büyük"tür. Tablolar ortalama ± ss (min–maks) verir; ortanca `degiskenlik_89haz_ozet.csv` içindeki `*_med` sütunlarındadır. Bölüm 3 cümlesi buna göre güncellenmeli (ya da tablolar ortancaya çevrilmeli).
2. Bölüm 3.11.2 "13 Haziran sonuçlarına istatistiksel anlamlılık testi uygulanmamaktadır" der; doğrudur. 8–9 Haziran için keşifsel testler eklendiğinden ilgili cümleye "8–9 Haziran verisinde keşifsel Kruskal–Wallis/Mann–Whitney testleri" eklenmeli.
3. Bölüm 3.12'deki bellek tanımı (toplam ve pod başına) uygulanmıştır.
4. Ani artış tur seçimi (tur A) Bölüm 3.11'e bir cümleyle eklenmeli.

## 7. Şekiller (`sekiller/bolum4/`, betik `sekiller/kaynak/bolum4_sekiller.py`)

| Dosya | Önerilen başlık | Veri |
|---|---|---|
| sekil10.png | HPA'nın 13 Haziran ani artış koşusunda istek hızı, pod sayısı ve p95 gecikme | `zaman_serisi_13haz.csv` (HPA, spike) |
| sekil11.png | KEDA'nın … (aynı) | KEDA, spike |
| sekil12.png | MLP tabanlı ölçekleyicinin … (aynı) | MLP, spike |
| sekil13.png | LR tabanlı ölçekleyicinin … (isteğe bağlı) | LR, spike |
| sekil14.png | SVR tabanlı ölçekleyicinin … (isteğe bağlı) | SVR, spike |
| sekil15.png | Senaryolara göre k6 p95 gecikme, toplam SLO ihlal oranı ve ortalama pod sayısı (13 Haziran); kesikli çizgi 0,5 s SLO eşiği | `karsilastirma_13haz.csv` |
| sekil16.png | Ortalama pod sayısı ile toplam SLO ihlal oranı arasındaki denge (13 Haziran, yöntem × senaryo) | `karsilastirma_13haz.csv` |
| sekil17.png | 8–9 Haziran beş set sonuçlarının dağılımı (kutu: çeyrekler, bıyık: en küçük–en büyük, noktalar: setler) | `degiskenlik_89haz_set.csv` |
| sekil18.png | 13 Haziran koşularında ilk ölçek büyütme ve en yüksek pod sayısına ulaşma süreleri (istenen replika) | `tepki_13haz.csv` |

Zaman grafiklerinde gri bant, toplam SLO ihlalinin (gecikme veya hata) olduğu 5 s örnekleri; noktalı dikey çizgi 180. saniyedeki ani artış başlangıcıdır. Numaralar `numaralandirma.md`'ye göre Şekil 10'dan başlar; Bölüm 4 metnindeki sıraya göre yeniden numaralanabilir.

## 8. Dikkat çeken gözlemler (yorum değil; yazara/analiste not)

- 13 Haziran HPA ani artış koşusunda HPA en fazla 30 poda çıkmış, p95 taban yükte (50 VU, ~30 istek/s) bile 0,5 s'yi aşmıştır; 8–9 Haziran tur A'da HPA ani artış tepe podu ortanca 44'tür (36–49; `sure-olcumleri.md` §6.2). Ani artışta bütün yöntemlerin ihlal oranı yüksektir (13 Haz %54–90; 8–9 Haz %84–89), çünkü taban yük evresinde de ihlal oluşmaktadır.
- 13 Haziran HPA Poisson sonucu (%0,5 ihlal, k6 p95 308 ms) 8–9 Haziran HPA Poisson dağılımının iyi ucundadır (%9,9 ± 12,1, 0–27,7; p95 438 ± 149 ms). 13 Haziran MLP basamak (%28,4) ise 8–9 Haziran MLP basamak aralığı içindedir (%0,9–62,3). n = 1 sonuçlarının tekrarlar arası değişkenliği bu kadar geniştir.
- 8–9 Haziran KEDA ve MLP koşularında k6 hata oranı bazı setlerde enjekte edilen %4,15'in belirgin üstündedir (KEDA ani artış en çok %5,67, KEDA Poisson %5,50, MLP Poisson %6,85). k6 `http_req_failed` zaman aşımı/bağlantı hatalarını da sayar; bu fazlalığın kaynağı (5xx mi, istemci tarafı hata mı) ayrıca kontrol edilmelidir. 13 Haziran'da bütün yöntemler %3,88–4,23 aralığındadır.
- Poisson'da HPA/KEDA ile ML farklı tohum kullanır (1000 + set / 3000 + set) — k6 istek sayıları 13 Haziran'da 112 859 vs 108 539.
- 13 Haziran basamak 400 VU'da MLP'nin ihlal oranı (%77,1) KEDA'dan (%70,2) yüksek, 100 ve 200 VU'da ise %0'dır.

## 9. Hata oranı ayrıştırması (8–9 Haziran, jüri isteği)

k6 özetinde durum koduna göre kırılım yoktur; ancak k6 betiklerindeki kontrol (`check: 200 ≤ status < 600`) yalnız durum kodu alınamayan isteklerde (zaman aşımı, bağlantı hatası; k6'da status 0) başarısız olur. Bu nedenle:
- zaman aşımı / bağlantı hatası = `checks.fails`;
- HTTP 5xx = `round(http_req_failed.value × http_reqs.count) − checks.fails` (uygulama 4xx üretmez);
- bağımsız doğrulama: Prometheus'ta pencere sonunda `sum(increase(http_requests_total{http_status=~"5..",F}[pencere]))` / `sum(increase(http_requests_total{F}[pencere]))`. Ölçek küçültmede silinen podların son kazımadan sonraki istekleri sayılamadığından alt sınır niteliğindedir; sonuçlar k6 5xx oranıyla 0,3 puan içinde uyumludur.

Sonuç (`tablolar/hata_ayristirma_89haz.csv`, bulgular Tablo 29): k6 hata oranı > %4,15 olan 31 koşunun hepsinde HTTP 5xx oranı %3,9–4,3'tür (enjeksiyonla uyumlu). Fazlalık yalnız KEDA ve MLP koşularında durum kodu alınamayan isteklerden gelir (birleşik oranlar KEDA %0,60–1,04, MLP %0,11–1,66; tek koşuda en çok %2,88, MLP Poisson set 5). Poisson'da aynı koşularda `dropped_iterations` de görülür (MLP 358, KEDA 32): açık iş yükü yürütücüsü VU havuzu (en çok 700) dolunca yeni istekleri başlatamamıştır.

## 10. Şekil güncellemeleri (26.10.2026, jüri)

- Şekil 10–14: açıklama şeklin üstüne, opak çerçeveyle taşındı; beş şekilde ortak eksen sınırları (istek hızı 0–350 istek/s, pod 0–62, p95 0–2,6 s); SLO ihlali p95 panelinin altında ince şerit olarak gösteriliyor.
- Şekil 15: çubuk değerleri virgüllü ondalıkla yazıldı.
- Şekil 17: n = 5 olduğu için kutu grafiği yerine nokta + ortanca çizgisi; 500 ms çizgisi korundu.
