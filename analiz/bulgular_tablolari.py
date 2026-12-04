# -*- coding: utf-8 -*-
"""analiz/tablolar/*.csv dosyalarından analiz/bulgular-tablolari.md üretir.
Çalıştırma: python3 bulgular_tablolari.py   (önce analiz.py çalıştırılmalıdır)
Yorum içermez; yalnızca sayılar ve kaynak notları."""
import math
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, "tablolar")
OUT = os.path.join(HERE, "bulgular-tablolari.md")
M_ORDER = ["HPA", "KEDA", "MLP", "LR", "SVR"]
M_NAME = {"HPA": "HPA", "KEDA": "KEDA", "MLP": "MLP", "LR": "LR", "SVR": "SVR"}
S_NAME = {"step": "Basamak", "spike": "Ani artış", "poisson": "Poisson"}
S_LOW = {"step": "basamak", "spike": "ani artış", "poisson": "Poisson"}
TABLO0 = 17  # numaralandirma.md: Bölüm 4 Tablo 17'den başlar


def f(x, d=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    s = f"{x:,.{d}f}" if abs(x) >= 1000 else f"{x:.{d}f}"
    return s.replace(",", " ").replace(".", ",").replace(" ", " ")


def fi(x):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{int(round(x)):,}".replace(",", " ")


def pm(row, k, d=1):
    return f"{f(row[k + '_ort'], d)} ± {f(row[k + '_ss'], d)} ({f(row[k + '_min'], d)}–{f(row[k + '_maks'], d)})"


def table(headers, rows, align=None):
    align = align or ["---"] + ["---:"] * (len(headers) - 1)
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(align) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


class Doc:
    def __init__(self):
        self.parts, self.n = [], TABLO0

    def add(self, title, body, source):
        self.parts.append(f"**Tablo {self.n}:** {title}\n\n{body}\n\nKaynak: {source}\n")
        self.n += 1

    def h(self, s):
        self.parts.append(s + "\n")


def sort_m(df):
    return df.assign(_o=df.yontem.map({m: i for i, m in enumerate(M_ORDER)})).sort_values("_o")


def main():
    d = Doc()
    d.h("# Bölüm 4 — Bulgu Tabloları\n\nBu dosya yalnızca sayısal tabloları içerir; yorum yoktur. Tablo numaraları ve bölüm başlıkları `bolumler/bolum4.md` ile aynıdır (Tablo 17–33). Ondalık ayırıcı virgüldür. Ölçüm penceresi bütün yöntemler için her koşunun k6 başlangıç–bitiş anlarıdır (`experiment_timeline.csv`); basamak senaryosunda yöntem penceresi dört VU koşusunun birleşimidir. Hesap yöntemi ve sorgular: `analiz/YONTEM_NOTLARI.md`.\n")

    # ---------------------------------------------------------------- 4.1 çevrimdışı
    d.h("## 4.1 Çevrimdışı model başarımı")
    mr = pd.read_csv(os.path.join(T, "model_sonuclari.csv"))
    nm = {"mlp": "MLP", "svr": "SVR", "linear_regression": "LR"}
    rows = []
    for _, r in mr.iterrows():
        rows.append([nm[r.model], f(r.mae_raw, 3), f(r.rmse_raw, 3), f(r.r2_raw, 3), f(r.mae, 3), f(r.rmse, 3), f(r.r2, 3),
                     f(100 * r.exact_match_rate, 1), f(100 * r.within_1_pod_rate, 1), f(100 * r.under_prediction_rate, 1), f(100 * r.over_prediction_rate, 1)])
    d.add("Modellerin test kümesindeki (set 5, n = 1 324) çevrimdışı başarımı",
          table(["Model", "MAE (ham)", "RMSE (ham)", "R² (ham)", "MAE (pod)", "RMSE (pod)", "R² (pod)", "Tam isabet (%)", "±1 pod (%)", "Eksik tahmin (%)", "Fazla tahmin (%)"], rows),
          "`load-simulator/results/metrics/model_results.csv` (eğitim 2026-06-13 00:23). \"Ham\": modelin sürekli çıktısı; \"pod\": yukarı yuvarlanmış ve [1, 60] aralığına kırpılmış tahmin.")

    # ---------------------------------------------------------------- 4.2 ek göstergeler (ek_gostergeler.py)
    d.h("## 4.2 Zaman serilerinden türetilen ek göstergeler")
    ek = pd.read_csv(os.path.join(T, "ek_gostergeler.csv"))
    pt = pd.read_csv(os.path.join(T, "patlamalilik_13haz.csv"))
    g = lambda k, m=None: ek[(ek.gosterge == k) & ((ek.yontem == m) if m else True)].iloc[0]
    sg = lambda x: ("+" if x > 0 else "−") + f(abs(x), 2)
    rows = []
    for i, m in enumerate(M_ORDER):
        r = g("pod_basina_eszamanlilik_taban", m)
        rows.append(["Pod başına eşzamanlı istek (ortalama eşzamanlı istek / ortalama hazır pod)" if i == 0 else "",
                     "Ani artış, taban yük (60–175 s)" if i == 0 else "", m,
                     f"{f(r.deger, 2)} ({f(r.ort_eszamanli, 2)} / {f(r.ort_pod, 2)})"])
    rows.append(["Ortalama eşzamanlı istek", "Poisson (0–1 081 s)", "KEDA", f(g("poisson_ort_eszamanlilik", "KEDA").deger, 1)])
    rows.append(["", "", "HPA", f(g("poisson_ort_eszamanlilik", "HPA").deger, 1)])
    r = g("keda_poisson_replika_dizisi")
    rows.append(["İstenen replika dizisi (değişiklik sayısı)", "Poisson (0–1 081 s)", "KEDA", f"{r.dizi} ({int(r.deger)})"])
    r = g("hpa_poisson_istenen_aralik")
    rows.append(["İstenen replika aralığı", f"Poisson ({int(r.deger)}–1 081 s)", "HPA", f"{int(r.spec_min)}–{int(r.spec_maks)}"])
    r = g("hpa_spike_plato")
    w = "Ani artış, 400 VU evresi (230–370 s)"
    rows += [["Hazır pod: ortalama (en küçük–en büyük)", w, "HPA", f"{f(r.ort_pod, 1)} ({int(r.pod_min)}–{int(r.pod_maks)})"],
             ["Pod başına CPU", w, "HPA", f"{f(r.deger, 1)} mCPU (toplam {fi(r.ort_cpu)} mCPU)"],
             ["İstek hızı", w, "HPA", f"{f(r.ort_rps, 1)} istek/s"],
             ["İstek başına CPU", w, "HPA", f"{f(r.cpu_s_istek, 4)} CPU·s"]]
    pz = pt[(pt.yontem == "HPA") & (pt.bolum == "Ani artış 400 VU evresi (230–370 s)")].iloc[0]
    rows.append(["Pod başına eşzamanlı istek (ortalama eşzamanlı istek / ortalama hazır pod)", w, "HPA",
                 f"{f(pz.ort / pz.ort_pod, 2)} ({f(pz.ort, 2)} / {f(pz.ort_pod, 2)})"])
    first = True
    for (m, b) in [("KEDA", "Ani artış taban yükü (60–175 s)"), ("HPA", "Ani artış taban yükü (60–175 s)"),
                   ("KEDA", "Basamak 200 VU (60–780 s)"), ("KEDA", "Poisson (60–1 080 s)"), ("HPA", "Poisson (60–1 080 s)")]:
        r = pt[(pt.yontem == m) & (pt.bolum == b)].iloc[0]
        rows.append(["Eşzamanlı istek örnekleri: değişim katsayısı; ≤ 1 payı; r₁" if first else "", b.replace(" taban yükü", ", taban yük").replace("Ani artış,", "Ani artış,"), m,
                     f"{f(r.cv, 2)}; %{f(r.pay_le1_yuzde, 1)}; {sg(r.gecikme1_otokorelasyon)}"])
        first = False
    for i, b in enumerate(["Ani artış taban yükü (60–175 s)", "Poisson (60–1 080 s)"]):
        r = pt[(pt.yontem == "KEDA") & (pt.bolum == b)].iloc[0]
        rows.append(["Eşik altında kalan örnek payı: ham 5 s örnek; 1 dk ortalama" if i == 0 else "", b.replace(" taban yükü", ", taban yük"), "KEDA",
                     f"%{f(r.pay_esik_alti_yuzde, 1)}; %{f(r.dk_ort_esik_alti_yuzde, 1)}"])
    ks = pd.read_csv(os.path.join(T, "keda_spike_taban_seri.csv"))
    pre = sorted(set(ks[ks.t <= 200].keda_hedef_metrik.dropna().round(3)))
    post = ks[ks.t == 205].keda_hedef_metrik.iloc[0]
    rows.append(["KEDA HPA nesnesinin raporladığı pod başına metrik değeri", "Ani artış (0–200 s; 205 s)", "KEDA",
                 f"{' veya '.join(fi(v) for v in pre)}; {f(post, 1)}"])
    d.add("Zaman serilerinden türetilen ek göstergeler (13 Haziran)",
          table(["Gösterge", "Koşu ve aralık", "Yöntem", "Değer"], rows, ["---", "---", "---", "---:"]),
          "`analiz/tablolar/ek_gostergeler.csv`, `patlamalilik_13haz.csv`, `keda_spike_taban_seri.csv` (betik `analiz/ek_gostergeler.py`; Prometheus ve kube-state-metrics, 5 s adım). "
          "Değişim katsayısı: standart sapma / ortalama; ≤ 1 payı: toplam eşzamanlı isteğin 1 veya daha küçük olduğu örneklerin oranı; r₁: ardışık 5 s örnekler arasındaki korelasyon; "
          "eşik altı pay: toplam eşzamanlı isteğin 1,5 × hazır pod değerinin altında kaldığı örneklerin oranı; 1 dk ortalama: son 12 örneğin ortalaması.")

    # ---------------------------------------------------------------- 4.3 13 Haziran karşılaştırma
    d.h("## 4.3 13 Haziran karşılaştırması (n = 1; basamak VU düzeyleri dahil)")
    c = pd.read_csv(os.path.join(T, "karsilastirma_13haz.csv"))
    def vu_table():
        s_ = pd.read_csv(os.path.join(T, "step_vu_13haz.csv"))
        rows_ = []
        for vu in [50, 100, 200, 400]:
            for _, r in sort_m(s_[s_.vu == vu]).iterrows():
                rows_.append([str(vu), M_NAME[r.yontem], fi(r.baslangic_replika), f(r.k6_p95_ms, 1), f(r.p95_prom_ort_s, 3), f(r.slo_toplam_yuzde, 1),
                              f(r.slo_toplam_dk, 2), f(r.pod_ort, 2), fi(r.pod_maks), fi(r.cpu_ort_mcore), fi(r.bellek_toplam_ort_mib), fi(r.k6_istek), f(r.k6_hata_yuzde, 2)])
        d.add("13 Haziran basamak senaryosunda VU düzeyine göre sonuçlar",
              table(["VU", "Yöntem", "Başl. replika", "k6 p95 (ms)", "Prom. p95 ort. (s)", "SLO ihlali (%)", "SLO ihlali (dk)", "Ort. pod", "Maks. pod",
                     "Ort. CPU (mCPU)", "Ort. bellek (MiB)", "k6 istek", "Hata oranı (%)"], rows_, ["---:", "---"] + ["---:"] * 11),
              "`analiz/tablolar/step_vu_13haz.csv` (k6 özetleri ve Prometheus, koşu bazında k6 penceresi). Başl. replika: pencere başındaki istenen replika sayısı.")

    for scen in ["step", "spike", "poisson"]:
        g = sort_m(c[c.senaryo == scen])
        rows = []
        for _, r in g.iterrows():
            rows.append([M_NAME[r.yontem], f(r.k6_p95_ms, 1), f(r.k6_ort_ms, 1), f(r.p95_prom_ort_s, 3), f(r.p95_prom_maks_s, 3),
                         f(r.slo_toplam_dk, 2), f(r.slo_toplam_yuzde, 1), f(r.pod_ort, 2), fi(r.pod_maks), fi(r.cpu_ort_mcore),
                         fi(r.cpu_maks_mcore), fi(r.bellek_toplam_ort_mib), fi(r.bellek_toplam_maks_mib), fi(r.k6_istek), f(r.k6_hata_yuzde, 2)])
        win = f(g.pencere_dk.iloc[0], 2)
        extra = " Basamak satırlarında k6 p95 ve k6 ortalama gecikme dört VU koşusunun aritmetik ortalaması, k6 istek sayısı toplamı, hata oranı istek ağırlıklı orandır." if scen == "step" else ""
        d.add(f"13 Haziran {S_LOW[scen]} senaryosunda yöntemlerin servis kalitesi ve kaynak kullanımı (ölçüm penceresi {win} dk)",
              table(["Yöntem", "k6 p95 (ms)", "k6 ort. (ms)", "Prom. p95 ort. (s)", "Prom. p95 maks. (s)", "SLO ihlali (dk)", "SLO ihlali (%)",
                     "Ort. pod", "Maks. pod", "Ort. CPU (mCPU)", "Maks. CPU (mCPU)", "Ort. bellek (MiB)", "Maks. bellek (MiB)", "k6 istek", "Hata oranı (%)"], rows),
              "k6 sütunları: `load-simulator/results/k6/*/20260613_*_summary.json`; diğer sütunlar: Prometheus `query_range`, 5 s adım, k6 penceresi (`analiz/tablolar/karsilastirma_13haz.csv`). Bellek: `ats` konteynerlerinin toplam çalışma kümesi belleği. Hata oranı kontrol değişkenidir." + extra)
        if scen == "step":
            vu_table()

    # ---------------------------------------------------------------- 4.4 SLO analizi
    d.h("## 4.4 SLO analizi (13 Haziran, bütün yöntemler)")
    rows = []
    for scen in ["step", "spike", "poisson"]:
        for _, r in sort_m(c[c.senaryo == scen]).iterrows():
            rows.append([S_NAME[scen], M_NAME[r.yontem], f(r.pencere_dk, 2), fi(r.n_ornek), f(r.slo_gecikme_dk, 2), f(r.slo_gecikme_yuzde, 1),
                         f(r.slo_hata_dk, 2), f(r.slo_hata_yuzde, 1), f(r.slo_toplam_dk, 2), f(r.slo_toplam_yuzde, 1)])
    d.add("SLO ihlal süreleri ve oranları (gecikme: p95 > 0,5 s; hata: hata oranı > 0,05; toplam: ikisinden en az biri)",
          table(["Senaryo", "Yöntem", "Pencere (dk)", "Örnek", "Gecikme (dk)", "Gecikme (%)", "Hata (dk)", "Hata (%)", "Toplam (dk)", "Toplam (%)"], rows,
                ["---", "---"] + ["---:"] * 8),
          "Prometheus, 5 s adım, k6 penceresi; Eşitlik 2.5 ve 3.3 (`analiz/tablolar/karsilastirma_13haz.csv`). Prometheus p95 değerinin tanımsız (NaN) olduğu örnekler ihlal sayılmamıştır.")

    v = pd.read_csv(os.path.join(T, "step_vu_13haz.csv"))
    rows = []
    for vu in [50, 100, 200, 400]:
        for _, r in sort_m(v[v.vu == vu]).iterrows():
            rows.append([str(vu), M_NAME[r.yontem], f(r.pencere_dk, 2), f(r.slo_gecikme_dk, 2), f(r.slo_gecikme_yuzde, 1), f(r.slo_hata_dk, 2),
                         f(r.slo_hata_yuzde, 1), f(r.slo_toplam_dk, 2), f(r.slo_toplam_yuzde, 1)])
    d.add("Basamak senaryosunda VU düzeyine göre SLO ihlal süreleri (13 Haziran)",
          table(["VU", "Yöntem", "Pencere (dk)", "Gecikme (dk)", "Gecikme (%)", "Hata (dk)", "Hata (%)", "Toplam (dk)", "Toplam (%)"], rows, ["---:", "---"] + ["---:"] * 7),
          "`analiz/tablolar/step_vu_13haz.csv`.")

    # ---------------------------------------------------------------- 4.5 8–9 Haziran
    d.h("## 4.5 Tekrarlar arası değişkenlik (8–9 Haziran, HPA, KEDA, MLP; n = 5 set)")
    z = pd.read_csv(os.path.join(T, "degiskenlik_89haz_ozet.csv"))
    for scen in ["step", "spike", "poisson"]:
        rows = []
        for _, r in sort_m(z[z.senaryo == scen]).iterrows():
            rows.append([M_NAME[r.yontem], str(int(r.n_set)), pm(r, "k6_p95_ms", 0), pm(r, "slo_toplam_yuzde", 1), pm(r, "pod_ort", 1),
                         pm(r, "cpu_ort_mcore", 0), pm(r, "bellek_toplam_ort_mib", 0), pm(r, "k6_istek", 0), pm(r, "k6_hata_yuzde", 2)])
        note = {"step": " Basamakta her set dört VU koşusunun birleşik penceresidir; k6 p95 set içinde dört koşunun ortalamasıdır.",
                "spike": " HPA ve KEDA için 8 Haziran 21:05–23:03 arasındaki ilk tur (tur A) kullanılmıştır; 9 Haziran 03:28–05:26 arasındaki ikinci tur (tur B) dışlanmıştır.",
                "poisson": " HPA/KEDA koşularında tohum 1000 + set, MLP koşularında 3000 + set kullanılmıştır (aşama hedefleri farklıdır)."}[scen]
        d.add(f"8–9 Haziran {S_LOW[scen]} senaryosunda set bazında değişkenlik (ortalama ± standart sapma (en küçük–en büyük))",
              table(["Yöntem", "n", "k6 p95 (ms)", "SLO ihlali (%)", "Ort. pod", "Ort. CPU (mCPU)", "Ort. bellek (MiB)", "k6 istek", "Hata oranı (%)"], rows),
              "`analiz/tablolar/degiskenlik_89haz_set.csv`, `degiskenlik_89haz_ozet.csv` (k6 özetleri ve Prometheus, k6 penceresi). MLP: 9 Haziran 09:31–17:25 beş set koşusu; 07:44 ön koşusu dışlanmıştır." + note)

    vu = pd.read_csv(os.path.join(T, "degiskenlik_89haz_step_vu.csv"))
    rows = []
    for _, r in vu.sort_values(["vu"]).iterrows():
        rows.append([str(int(r.vu)), r.yontem, str(int(r.n)), f"{f(r.k6_p95_ort, 0)} ± {f(r.k6_p95_ss, 0)}", f"{f(r.slo_yuzde_ort, 1)} ± {f(r.slo_yuzde_ss, 1)}",
                     f"{f(r.pod_ort, 1)} ± {f(r.pod_ss, 1)}"])
    d.add("8–9 Haziran basamak senaryosunda VU düzeyine göre değişkenlik (ortalama ± standart sapma)",
          table(["VU", "Yöntem", "n", "k6 p95 (ms)", "SLO ihlali (%)", "Ort. pod"], rows, ["---:", "---", "---:", "---:", "---:", "---:"]),
          "`analiz/tablolar/degiskenlik_89haz_step_vu.csv`.")

    kt = pd.read_csv(os.path.join(T, "kesifsel_testler_89haz.csv"))
    mname = {"k6_p95_ms": "k6 p95", "slo_toplam_yuzde": "SLO ihlali (%)", "pod_ort": "Ort. pod", "cpu_ort_mcore": "Ort. CPU"}
    rows = []
    for (scen, met), g in kt.groupby(["senaryo", "metrik"], sort=False):
        pr = {r.cift: f"{f(r.MW_p, 3)} / {f(r.MW_p_holm, 3)}" for _, r in g.iterrows()}
        rows.append([S_NAME[scen], mname[met], f(g.KW_H.iloc[0], 2), f(g.KW_p.iloc[0], 3), pr.get("HPA-KEDA", "–"), pr.get("HPA-MLP", "–"), pr.get("KEDA-MLP", "–")])
    d.add("8–9 Haziran verisinde keşifsel karşılaştırma testleri (Kruskal–Wallis ve Holm düzeltmeli ikili Mann–Whitney U; p / p_Holm)",
          table(["Senaryo", "Ölçüt", "KW H", "KW p", "HPA–KEDA", "HPA–MLP", "KEDA–MLP"], rows, ["---", "---"] + ["---:"] * 5),
          "`analiz/tablolar/kesifsel_testler_89haz.csv`. Keşifsel niteliktedir: grup başına n = 5, koşu sırası rastgeleleştirilmemiştir; n = 5'e karşı 5 için tam Mann–Whitney testinde ulaşılabilecek en küçük iki yönlü p değeri 0,008'dir.")

    hz = pd.read_csv(os.path.join(T, "hata_ayristirma_89haz.csv"))
    kb = pd.read_csv(os.path.join(T, "kosu_bazli_metrikler.csv"))
    kb = kb[kb.grup == "8-9Haz"]
    rows = []
    for scen in ["step", "spike", "poisson"]:
        for m in ["HPA", "KEDA", "MLP"]:
            g = hz[(hz.senaryo == scen) & (hz.yontem == m)]
            ntot = len(kb[(kb.senaryo == scen) & (kb.yontem == m)])
            if g.empty:
                rows.append([S_NAME[scen], m, f"0 / {ntot}"] + ["–"] * 6)
                continue
            n = g.k6_istek.sum()
            rows.append([S_NAME[scen], m, f"{len(g)} / {ntot}", fi(n), f(100 * g.k6_basarisiz.sum() / n, 2),
                         f(100 * g.k6_http5xx.sum() / n, 2), f(100 * g.k6_baglanti_zamanasimi.sum() / n, 2),
                         f(100 * g.prom_5xx.sum() / g.prom_istek.sum(), 2), fi(g.k6_dusurulen_iterasyon.sum())])
    d.add("8–9 Haziran'da k6 hata oranı %4,15'i aşan koşularda başarısız isteklerin türlerine ayrılması",
          table(["Senaryo", "Yöntem", "Koşu (> %4,15 / toplam)", "k6 istek", "k6 hata (%)", "HTTP 5xx (%)", "Zaman aşımı / bağlantı hatası (%)",
                 "Prometheus 5xx (%)", "Düşürülen iterasyon"], rows, ["---", "---"] + ["---:"] * 7),
          "`analiz/tablolar/hata_ayristirma_89haz.csv` (koşu bazında). k6 hata = `http_req_failed`; zaman aşımı / bağlantı hatası = durum kodu alınamayan istekler "
          "(k6 kontrolü `200 ≤ status < 600` başarısız); HTTP 5xx = fark. Prometheus 5xx = pencere içindeki `increase(http_requests_total{http_status=~\"5..\"})` / toplam. "
          "Oranlar koşulardaki istekler üzerinden toplanarak hesaplanmıştır. Düşürülen iterasyon yalnız Poisson (`ramping-arrival-rate`) yürütücüsünde tanımlıdır.")

    # ---------------------------------------------------------------- 4.6 tepki süreleri
    d.h("## 4.6.1 Tepki süreleri")
    tk = pd.read_csv(os.path.join(T, "tepki_13haz.csv"))
    rows = []
    for scen in ["step", "spike", "poisson"]:
        g = tk[tk.senaryo == scen]
        for vu_ in sorted(g.vu.unique()):
            for _, r in sort_m(g[g.vu == vu_]).iterrows():
                lab = f"{S_NAME[scen]} {vu_} VU" if scen == "step" else S_NAME[scen]
                rows.append([lab, M_NAME[r.yontem], fi(r.baslangic_replika), fi(r.ilk_artis_istenen_s), fi(r.ilk_artis_hazir_s), fi(r.tepe_istenen),
                             fi(r.tepeye_istenen_s), fi(r.tepeye_hazir_s), fi(r.spike_ilk_artis_istenen_s), fi(r.spike_ilk_artis_hazir_s),
                             fi(r.spike_tepeye_istenen_s), fi(r.spike_tepeye_hazir_s)])
    d.add("13 Haziran koşularında ölçeklendirme tepki süreleri (s; yük başlangıcından, ani artış sütunlarında artışın başladığı 180. saniyeden itibaren)",
          table(["Senaryo", "Yöntem", "Başl. replika", "İlk artış istenen", "İlk artış hazır", "Tepe pod", "Tepeye istenen", "Tepeye hazır",
                 "Ani artış: ilk artış istenen", "Ani artış: ilk artış hazır", "Ani artış: tepeye istenen", "Ani artış: tepeye hazır"], rows, ["---", "---"] + ["---:"] * 10),
          "Prometheus `kube_deployment_spec_replicas` (istenen) ve `kube_deployment_status_replicas_available` (hazır), 5 s adım; çözünürlük ±5 s (`analiz/tablolar/tepki_13haz.csv`). Her iki ölçüde başvuru değeri saat sıfırındaki istenen replika sayısıdır; hazır pod için ilk artış, hazır pod sayısının bu değeri ilk kez aştığı andır. Başlangıç replikası 1'den büyük olan koşularda ilk artış süresi başlangıç değerinin aşılmasını ölçer.")

    rows = []
    for scen in ["step", "spike", "poisson"]:
        for _, r in sort_m(z[z.senaryo == scen]).iterrows():
            rows.append([S_NAME[scen], M_NAME[r.yontem], pm(r, "ilk_artis_istenen_s", 0), pm(r, "tepeye_istenen_s", 0),
                         pm(r, "spike_ilk_artis_istenen_s", 0) if scen == "spike" else "–", pm(r, "spike_tepeye_istenen_s", 0) if scen == "spike" else "–"])
    d.add("8–9 Haziran tepki süreleri, istenen replika (s; ortalama ± standart sapma (en küçük–en büyük), n = 5 set)",
          table(["Senaryo", "Yöntem", "İlk artış", "Tepeye ulaşma", "Ani artış: ilk artış", "Ani artış: tepeye"], rows, ["---", "---"] + ["---:"] * 4),
          "`analiz/tablolar/degiskenlik_89haz_set.csv`. Basamakta set değeri dört VU koşusunun ortancasıdır.")

    # ---------------------------------------------------------------- 4.7 hesaplama maliyeti
    d.h("## 4.6.2 Hesaplama maliyeti")
    rows = [
        ["LR", "1,5 ms (1,4–2,0)", "0,45", "0,358 / 0,557", "2 677", "5 katsayı + sabit"],
        ["SVR (RBF)", "0,607 s (0,595–0,649)", "117,0", "0,511 / 0,766", "328 040", "5 411 destek vektörü"],
        ["MLP (64, 32)", "18,83 s (18,66–18,91)", "1,62", "0,375 / 0,538", "104 711", "2 497 parametre, 992 epoch"],
    ]
    d.add("Modellerin eğitim ve tahmin maliyeti (n_eğitim = 5 854, d = 5)",
          table(["Model", "Eğitim süresi, ortanca (en küçük–en büyük), 5 tekrar", "Toplu tahmin, 1 324 satır (ms)", "Tek satır tahmin p50 / p95 (ms)", "Model dosyası (bayt)", "Model büyüklüğü"], rows),
          "`sure-olcumleri.md` §3 (ölçüm 26.10.2026; WSL 2, Python 3.12.3, scikit-learn 1.4.1.post1).")
    rows = [
        ["Prometheus dışa aktarma, 13 Haziran penceresi (9,98 sa, 7 150 satır)", "10,4–11,4 s"],
        ["Prometheus dışa aktarma, 18–19 Mayıs penceresi (13,45 sa, 9 685 satır)", "25,0–25,1 s"],
        ["Ön işleme (`preprocess_split.py`, 9 685 → 7 178 satır)", "0,61–0,81 s"],
        ["Eğitim betiği uçtan uca (`train_model.py`, üç model)", "20,25–20,75 s"],
        ["Canlı döngü ek yükü (7 sorgu + tahmin), 13 Haziran, ortanca", "32 ms (MLP), 32 ms (LR), 33 ms (SVR)"],
        ["Canlı döngü ek yükü, 13 Haziran, p95", "310 ms (MLP), 305 ms (LR), 300 ms (SVR)"],
        ["`kubectl scale` çağrısının döngüye eklediği süre (ortanca farkı)", "0,24–0,29 s"],
        ["Etkin karar periyodu, ortanca", "5,03 s"],
        ["7 PromQL sorgusu, ardışık (geçmiş veri üzerinde, ortanca / p95)", "64,0 / 75,5 ms"],
    ]
    d.add("Veri hattı ve canlı döngü süreleri", table(["Adım", "Süre"], rows, ["---", "---:"]),
          "`sure-olcumleri.md` §1, §2, §4, §5 (dışa aktarma, ön işleme ve sorgu süreleri 26.10.2026 ölçümü; döngü süreleri 13 Haziran canlı ölçekleyici CSV kayıtları).")

    open(OUT, "w", encoding="utf-8").write("\n".join(d.parts))
    print("yazıldı:", OUT, "tablo sayısı:", d.n - TABLO0)


if __name__ == "__main__":
    main()
