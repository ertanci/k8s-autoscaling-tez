# -*- coding: utf-8 -*-
"""Bölüm 4 (Bulgular) analizi — eşit ölçüm penceresi (karar A1).

Çalıştırma (WSL, deneylerde kullanılan Python ortamı):
    python3 analiz.py
Girdi (salt-okunur): load-simulator/results/metrics/experiment_timeline.csv,
    load-simulator/results/k6/**/<run_id>_summary.json,
    load-simulator/results/metrics/{model_results.csv, metrics_20260613.csv,
    thesis_autoscaling_results_table.csv, thesis_k6_results_table.csv},
    Prometheus http://localhost:9090 (query_range, 5 s adım).
Çıktı: analiz/tablolar/*.csv (bu betiğin yanında). load-simulator altına hiçbir şey yazılmaz.
"""
import json
import math
import os
import sys
from itertools import combinations

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tablolar")
os.makedirs(OUT, exist_ok=True)
LS = os.path.abspath(os.path.join(HERE, "..", "..", "load-simulator"))
PROM = os.environ.get("PROM_URL", "http://localhost:9090")
STEP = 5
LAT_SLO, ERR_SLO = 0.5, 0.05
SPIKE_T0 = 180  # ani artışın başladığı an (koşu başından itibaren, s)

F = 'exported_endpoint!="/metrics",exported_endpoint!="/health"'
DEP = 'namespace="default",deployment="autoscale-test-service"'
POD = 'namespace="default",pod=~"autoscale-test-service-.*",container="ats"'
QUERIES = {  # export_metrics.py / predict_live.py / dashboard.json ile aynı tanımlar
    "rps": f"sum(rate(http_requests_total{{{F}}}[1m]))",
    "p95": f"histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{{{F}}}[1m])) by (le))",
    "err": f'sum(rate(http_requests_total{{http_status=~"5..",{F}}}[1m])) / clamp_min(sum(rate(http_requests_total{{{F}}}[1m])), 0.0001)',
    "cpu": f"sum(rate(container_cpu_usage_seconds_total{{{POD}}}[1m])) * 1000",
    "pods": f"sum(kube_deployment_status_replicas_available{{{DEP}}})",
    "spec": f"sum(kube_deployment_spec_replicas{{{DEP}}})",
    "inprog": f"sum(http_requests_in_progress{{{F}}})",
    "mem_total": f"sum(container_memory_working_set_bytes{{{POD}}}) / 1024 / 1024",
    "mem_pod": f"avg(container_memory_working_set_bytes{{{POD}}}) / 1024 / 1024",
}
METHOD_ORDER = ["HPA", "KEDA", "MLP", "LR", "SVR"]
SCEN_ORDER = ["step", "spike", "poisson"]
SCEN_MAP = {"step-load": "step", "spike": "spike", "poisson-arrival-rate": "poisson"}
K6_DIR = {"step": "step-load", "spike": "spike-load", "poisson": "poisson-arrival-rate"}


# ------------------------------------------------------------------ koşu seçimi
def assign(row):
    """(grup, yöntem, not) — dışlanan koşular için grup=None."""
    rid, a = row.run_id, row.autoscaler
    ts = rid[:15]
    if int(row.end_ts) - int(row.start_ts) > 5000:
        return None, None, "hatali_end_ts"
    if ts.startswith("20260613"):
        if a in ("HPA", "KEDA"):
            return "13Haz", a, ""
        if ts < "20260613_0700":
            return "13Haz", "MLP", ""
        if ts < "20260613_0838":
            return "13Haz", "LR", ""
        return "13Haz", "SVR", ""
    if ts >= "20260608_10" and ts < "20260610":
        if a in ("HPA", "KEDA"):
            if row.scenario == "spike" and ts >= "20260609_03":
                return None, a, "spike_2_tur_B"
            return "8-9Haz", a, ""
        if a == "ML":
            if ts < "20260609_0930":
                return None, "MLP", "ml_on_kosu_SETS1"
            return "8-9Haz", "MLP", ""
    return None, None, "kapsam_disi"


# ------------------------------------------------------------------ Prometheus
SESSION = requests.Session()


def qrange(q, a, b):
    r = SESSION.get(PROM + "/api/v1/query_range",
                    params={"query": q, "start": a, "end": b, "step": STEP}, timeout=60)
    r.raise_for_status()
    res = r.json()["data"]["result"]
    if not res:
        return {}
    return {int(float(t)): float(v) for t, v in res[0]["values"]}


def fetch(a, b):
    grid = list(range(a, b + 1, STEP))
    df = pd.DataFrame({"ts": grid})
    for k, q in QUERIES.items():
        s = qrange(q, a, b)
        df[k] = [s.get(t, np.nan) for t in grid]
    df["t"] = df.ts - a
    return df


def prom_counts(a, b):
    """Pencere içindeki sunucu tarafı istek ve 5xx sayıları (increase; ölçek küçültmede silinen
    podların son kazımadan sonraki istekleri sayılamadığı için alt sınır niteliğindedir)."""
    w = b - a
    out = {}
    for k, q in (("prom_istek", f"sum(increase(http_requests_total{{{F}}}[{w}s]))"),
                 ("prom_5xx", f'sum(increase(http_requests_total{{http_status=~"5..",{F}}}[{w}s]))')):
        r = SESSION.get(PROM + "/api/v1/query", params={"query": q, "time": b}, timeout=60).json()["data"]["result"]
        out[k] = float(r[0]["value"][1]) if r else np.nan
    return out


# ------------------------------------------------------------------ metrikler
def window_metrics(df):
    n = len(df)
    p95 = df.p95.where(np.isfinite(df.p95))
    lat = (p95 > LAT_SLO).fillna(False)
    err = (df.err > ERR_SLO).fillna(False)
    tot = lat | err
    m = {
        "n_ornek": n,
        "pencere_dk": round(n * STEP / 60, 3),
        "p95_prom_ort_s": p95.mean(),
        "p95_prom_maks_s": p95.max(),
        "slo_gecikme_dk": lat.sum() * STEP / 60,
        "slo_hata_dk": err.sum() * STEP / 60,
        "slo_toplam_dk": tot.sum() * STEP / 60,
        "slo_gecikme_yuzde": 100 * lat.sum() / n,
        "slo_hata_yuzde": 100 * err.sum() / n,
        "slo_toplam_yuzde": 100 * tot.sum() / n,
        "pod_ort": df.pods.mean(),
        "pod_maks": df.pods.max(),
        "cpu_ort_mcore": df.cpu.mean(),
        "cpu_maks_mcore": df.cpu.max(),
        "bellek_toplam_ort_mib": df.mem_total.mean(),
        "bellek_toplam_maks_mib": df.mem_total.max(),
        "bellek_pod_ort_mib": df.mem_pod.mean(),
        "bellek_pod_maks_mib": df.mem_pod.max(),
        "rps_prom_ort": df.rps.mean(),
        "eksik_ornek_pods": int(df.pods.isna().sum()),
    }
    return m, lat, err, tot


def reaction(df, scenario):
    out = {}
    def first(series, cond, t0=0):
        s = series[df.t >= t0]
        tt = df.t[df.t >= t0]
        if s.dropna().empty:
            return np.nan, np.nan
        base = s.dropna().iloc[0]
        hit = tt[cond(s, base)]
        return (hit.iloc[0] - t0 if len(hit) else np.nan), base
    # Ortak taban: t0'daki İSTENEN replika sayısı (kube_deployment_spec_replicas). Hazır pod
    # serisi de bu tabanı aştığında "tepki" sayılır; böylece t0 öncesinde verilmiş ve henüz
    # tamamlanmamış bir kararın hazır olması tepki olarak sayılmaz (bkz. YONTEM_NOTLARI §3).
    def first_vs_spec(col, t0=0):
        sel = df.t >= t0
        sp = df.spec[sel].dropna()
        if sp.empty:
            return np.nan, np.nan
        base = sp.iloc[0]
        hit = df.t[sel & (df[col] > base)]
        return (hit.iloc[0] - t0 if len(hit) else np.nan), base
    first = lambda series, cond, t0=0: first_vs_spec("spec" if series is df["spec"] else "pods", t0)
    for name, col in (("istenen", "spec"), ("hazir", "pods")):
        v, base = first(df[col], None)
        out[f"ilk_artis_{name}_s"] = v
        if name == "istenen":
            out["baslangic_replika"] = base
        pk = df[col].max()
        hit = df.t[df[col] >= pk]
        out[f"tepeye_{name}_s"] = hit.iloc[0] if len(hit) else np.nan
        out[f"tepe_{name}"] = pk
        if scenario == "spike":
            v2, _ = first(df[col], None, SPIKE_T0)
            out[f"spike_ilk_artis_{name}_s"] = v2
            hit = df.t[(df.t >= SPIKE_T0) & (df[col] >= pk)]
            out[f"spike_tepeye_{name}_s"] = (hit.iloc[0] - SPIKE_T0) if len(hit) else np.nan
    return out


def k6_metrics(scen, run_id):
    p = os.path.join(LS, "results", "k6", K6_DIR[scen], run_id + "_summary.json")
    m = json.load(open(p, encoding="utf-8"))["metrics"]
    d = m["http_req_duration"]
    n = int(m["http_reqs"]["count"])
    failed = int(round(m["http_req_failed"]["value"] * n))
    # k6 kontrolü 'response completed' = 200 <= status < 600; başarısız kontrol = durum kodu
    # alınamayan istek (zaman aşımı / bağlantı hatası, status 0). Kalan başarısızlar HTTP 5xx'tir.
    conn = int(m.get("checks", {}).get("fails", 0))
    return {
        "k6_basarisiz": failed, "k6_baglanti_zamanasimi": conn, "k6_http5xx": failed - conn,
        "k6_dusurulen_iterasyon": int(m.get("dropped_iterations", {}).get("count", 0)),
        "k6_p95_ms": d["p(95)"], "k6_ort_ms": d["avg"], "k6_med_ms": d["med"],
        "k6_hata_yuzde": 100 * m["http_req_failed"]["value"],
        "k6_rps": m["http_reqs"]["rate"], "k6_istek": int(m["http_reqs"]["count"]),
        "k6_dosya": os.path.relpath(p, LS).replace("\\", "/"),
    }


# ------------------------------------------------------------------ ana akış
def main():
    tl = pd.read_csv(os.path.join(LS, "results", "metrics", "experiment_timeline.csv"))
    rows, dropped, series, spikeB = [], [], [], []
    for _, r in tl.iterrows():
        grp, meth, note = assign(r)
        if grp is None:
            if note in ("hatali_end_ts", "spike_2_tur_B", "ml_on_kosu_SETS1"):
                dropped.append({"run_id": r.run_id, "neden": note, "start_ts": r.start_ts, "end_ts": r.end_ts})
            if note == "spike_2_tur_B":  # duyarlılık kontrolü için ayrıca hesaplanır, ana tablolara girmez
                dfb = fetch(int(r.start_ts), int(r.end_ts))
                mb, *_ = window_metrics(dfb)
                rb = {"yontem": meth, "set": int(r.set_no), "run_id": r.run_id}
                rb.update(mb); rb.update(reaction(dfb, "spike")); rb.update(k6_metrics("spike", r.run_id))
                spikeB.append(rb)
            continue
        scen = SCEN_MAP[r.scenario]
        a, b = int(r.start_ts), int(r.end_ts)
        df = fetch(a, b)
        m, lat, err, tot = window_metrics(df)
        rec = {"grup": grp, "yontem": meth, "senaryo": scen, "set": int(r.set_no),
               "vu": int(r.target_vus), "run_id": r.run_id, "start_ts": a, "end_ts": b,
               "baslangic_tr": pd.to_datetime(a, unit="s", utc=True).tz_convert("Europe/Istanbul").strftime("%Y-%m-%d %H:%M:%S"),
               "bitis_tr": pd.to_datetime(b, unit="s", utc=True).tz_convert("Europe/Istanbul").strftime("%Y-%m-%d %H:%M:%S")}
        rec.update(m)
        rec.update(reaction(df, scen))
        rec.update(k6_metrics(scen, r.run_id))
        rec.update(prom_counts(a, b))
        rows.append(rec)
        if grp == "13Haz":
            s = df.copy()
            s["yontem"], s["senaryo"], s["vu"], s["run_id"] = meth, scen, int(r.target_vus), r.run_id
            s["ihlal_gecikme"], s["ihlal_hata"], s["ihlal_toplam"] = lat.astype(int), err.astype(int), tot.astype(int)
            series.append(s)
        print(grp, meth, scen, r.target_vus, r.set_no, m["n_ornek"], file=sys.stderr)

    runs = pd.DataFrame(rows)
    runs.to_csv(os.path.join(OUT, "kosu_bazli_metrikler.csv"), index=False)
    pd.DataFrame(dropped).to_csv(os.path.join(OUT, "dislanan_kosular.csv"), index=False)
    pd.DataFrame(spikeB).to_csv(os.path.join(OUT, "duyarlilik_spike_tur_B_89haz.csv"), index=False)
    pd.concat(series).to_csv(os.path.join(OUT, "zaman_serisi_13haz.csv"), index=False)

    # ---------------- 13 Haziran: senaryo × yöntem birleşik (step = 4 VU penceresinin birleşimi)
    j = runs[runs.grup == "13Haz"]
    ts13 = pd.concat(series)
    agg = []
    for scen in SCEN_ORDER:
        for meth in METHOD_ORDER:
            g = j[(j.senaryo == scen) & (j.yontem == meth)]
            s = ts13[(ts13.senaryo == scen) & (ts13.yontem == meth)]
            m, *_ = window_metrics(s)
            rec = {"senaryo": scen, "yontem": meth, "kosu": len(g)}
            rec.update(m)
            rec.update({
                "k6_p95_ms": g.k6_p95_ms.mean(),  # step: 4 koşunun aritmetik ortalaması (Bölüm 3.12)
                "k6_ort_ms": g.k6_ort_ms.mean(),
                "k6_hata_yuzde": 100 * (g.k6_hata_yuzde / 100 * g.k6_istek).sum() / g.k6_istek.sum(),
                "k6_hata_yuzde_kosu_ort": g.k6_hata_yuzde.mean(),
                "k6_rps": g.k6_rps.mean(),
                "k6_istek": int(g.k6_istek.sum()),
            })
            agg.append(rec)
    agg = pd.DataFrame(agg)
    agg.to_csv(os.path.join(OUT, "karsilastirma_13haz.csv"), index=False)

    j[j.senaryo == "step"].sort_values(["vu", "yontem"]).to_csv(os.path.join(OUT, "step_vu_13haz.csv"), index=False)
    react_cols = ["senaryo", "vu", "yontem", "run_id", "baslangic_replika", "ilk_artis_istenen_s", "ilk_artis_hazir_s",
                  "tepe_istenen", "tepeye_istenen_s", "tepe_hazir", "tepeye_hazir_s",
                  "spike_ilk_artis_istenen_s", "spike_ilk_artis_hazir_s", "spike_tepeye_istenen_s", "spike_tepeye_hazir_s"]
    j[react_cols].to_csv(os.path.join(OUT, "tepki_13haz.csv"), index=False)

    # ---------------- 8–9 Haziran: set düzeyi (step = set başına 4 VU birleşimi)
    e = runs[runs.grup == "8-9Haz"].copy()
    setlev = []
    for (scen, meth, st), g in e.groupby(["senaryo", "yontem", "set"]):
        n = g.n_ornek.sum()
        w = g.n_ornek / n
        rec = {"senaryo": scen, "yontem": meth, "set": st, "kosu": len(g), "n_ornek": n,
               "k6_p95_ms": g.k6_p95_ms.mean(), "k6_ort_ms": g.k6_ort_ms.mean(),
               "k6_hata_yuzde": 100 * (g.k6_hata_yuzde / 100 * g.k6_istek).sum() / g.k6_istek.sum(),
               "k6_istek": g.k6_istek.sum(),
               "p95_prom_ort_s": (g.p95_prom_ort_s * w).sum(), "p95_prom_maks_s": g.p95_prom_maks_s.max(),
               "slo_gecikme_dk": g.slo_gecikme_dk.sum(), "slo_hata_dk": g.slo_hata_dk.sum(), "slo_toplam_dk": g.slo_toplam_dk.sum(),
               "slo_toplam_yuzde": 100 * g.slo_toplam_dk.sum() * 60 / STEP / n,
               "slo_gecikme_yuzde": 100 * g.slo_gecikme_dk.sum() * 60 / STEP / n,
               "pod_ort": (g.pod_ort * w).sum(), "pod_maks": g.pod_maks.max(),
               "cpu_ort_mcore": (g.cpu_ort_mcore * w).sum(),
               "bellek_toplam_ort_mib": (g.bellek_toplam_ort_mib * w).sum(),
               "ilk_artis_istenen_s": g.ilk_artis_istenen_s.median(),
               "tepeye_istenen_s": g.tepeye_istenen_s.median(),
               "spike_ilk_artis_istenen_s": g.get("spike_ilk_artis_istenen_s", pd.Series(dtype=float)).median(),
               "spike_tepeye_istenen_s": g.get("spike_tepeye_istenen_s", pd.Series(dtype=float)).median()}
        setlev.append(rec)
    setlev = pd.DataFrame(setlev)
    setlev.to_csv(os.path.join(OUT, "degiskenlik_89haz_set.csv"), index=False)
    keys = ["k6_p95_ms", "slo_toplam_yuzde", "slo_toplam_dk", "pod_ort", "pod_maks", "cpu_ort_mcore",
            "bellek_toplam_ort_mib", "k6_hata_yuzde", "k6_istek", "ilk_artis_istenen_s", "tepeye_istenen_s",
            "spike_ilk_artis_istenen_s", "spike_tepeye_istenen_s"]
    summ = []
    for (scen, meth), g in setlev.groupby(["senaryo", "yontem"]):
        rec = {"senaryo": scen, "yontem": meth, "n_set": len(g)}
        for k in keys:
            v = g[k].dropna()
            rec[k + "_ort"] = v.mean() if len(v) else np.nan
            rec[k + "_ss"] = v.std(ddof=1) if len(v) > 1 else np.nan
            rec[k + "_med"] = v.median() if len(v) else np.nan
            rec[k + "_min"] = v.min() if len(v) else np.nan
            rec[k + "_maks"] = v.max() if len(v) else np.nan
        summ.append(rec)
    pd.DataFrame(summ).to_csv(os.path.join(OUT, "degiskenlik_89haz_ozet.csv"), index=False)

    # 8–9 Haz step VU düzeyi özet
    vu = e[e.senaryo == "step"].groupby(["vu", "yontem"]).agg(
        n=("k6_p95_ms", "size"), k6_p95_ort=("k6_p95_ms", "mean"), k6_p95_ss=("k6_p95_ms", "std"),
        slo_yuzde_ort=("slo_toplam_yuzde", "mean"), slo_yuzde_ss=("slo_toplam_yuzde", "std"),
        pod_ort=("pod_ort", "mean"), pod_ss=("pod_ort", "std")).reset_index()
    vu.to_csv(os.path.join(OUT, "degiskenlik_89haz_step_vu.csv"), index=False)

    # ---------------- hata oranı ayrıştırması (8–9 Haz, k6 hata > %4,15)
    hz = e[e.k6_hata_yuzde > 4.15].copy()
    hz["k6_5xx_yuzde"] = 100 * hz.k6_http5xx / hz.k6_istek
    hz["k6_baglanti_yuzde"] = 100 * hz.k6_baglanti_zamanasimi / hz.k6_istek
    hz["prom_5xx_yuzde"] = 100 * hz.prom_5xx / hz.prom_istek
    hz[["yontem", "senaryo", "set", "vu", "run_id", "k6_istek", "k6_basarisiz", "k6_hata_yuzde", "k6_http5xx", "k6_5xx_yuzde",
        "k6_baglanti_zamanasimi", "k6_baglanti_yuzde", "k6_dusurulen_iterasyon", "prom_istek", "prom_5xx", "prom_5xx_yuzde"]
       ].sort_values(["senaryo", "yontem", "set", "vu"]).to_csv(os.path.join(OUT, "hata_ayristirma_89haz.csv"), index=False)

    # ---------------- keşifsel testler
    try:
        from scipy.stats import kruskal, mannwhitneyu
        tests = []
        for scen in SCEN_ORDER:
            for k in ["k6_p95_ms", "slo_toplam_yuzde", "pod_ort", "cpu_ort_mcore"]:
                grp = {m: setlev[(setlev.senaryo == scen) & (setlev.yontem == m)][k].values for m in ["HPA", "KEDA", "MLP"]}
                if min(len(v) for v in grp.values()) < 2:
                    continue
                H, p = kruskal(*grp.values())
                pairs = []
                for x, y in combinations(["HPA", "KEDA", "MLP"], 2):
                    U, pp = mannwhitneyu(grp[x], grp[y], alternative="two-sided", method="exact")
                    pairs.append((x, y, U, pp))
                # Holm düzeltmesi
                order = sorted(range(3), key=lambda i: pairs[i][3])
                adj = [None] * 3
                running = 0
                for rank, i in enumerate(order):
                    running = max(running, min(1, (3 - rank) * pairs[i][3]))
                    adj[i] = running
                for (x, y, U, pp), pa in zip(pairs, adj):
                    tests.append({"senaryo": scen, "metrik": k, "KW_H": H, "KW_p": p, "cift": f"{x}-{y}",
                                  "MW_U": U, "MW_p": pp, "MW_p_holm": pa})
        pd.DataFrame(tests).to_csv(os.path.join(OUT, "kesifsel_testler_89haz.csv"), index=False)
    except ImportError:
        print("scipy yok; testler atlandı", file=sys.stderr)

    # ---------------- eski tabloyla karşılaştırma
    old = pd.read_csv(os.path.join(LS, "results", "metrics", "thesis_autoscaling_results_table.csv"))
    old["yontem"] = old.method.replace({"Linear": "LR"})
    old = old.rename(columns={"scenario": "senaryo"})
    cmp_ = agg.merge(old, on=["senaryo", "yontem"], how="left")
    cmp_ = cmp_[["senaryo", "yontem", "sample_count", "n_ornek", "slo_violation_minutes", "slo_toplam_dk",
                 "latency_slo_violation_minutes", "slo_gecikme_dk", "error_slo_violation_minutes", "slo_hata_dk",
                 "avg_pod_count", "pod_ort", "max_pod_count", "pod_maks", "avg_cpu_mcores", "cpu_ort_mcore",
                 "max_cpu_mcores", "cpu_maks_mcore"]]
    cmp_.to_csv(os.path.join(OUT, "eski_yeni_karsilastirma.csv"), index=False)

    # ---------------- çapraz doğrulama: metrics_20260613.csv aynı pencerelerle
    mcsv = pd.read_csv(os.path.join(LS, "results", "metrics", "metrics_20260613.csv"))
    cv = []
    for _, r in j.iterrows():
        w = mcsv[(mcsv.timestamp >= r.start_ts) & (mcsv.timestamp <= r.end_ts)]
        cv.append({"run_id": r.run_id, "yontem": r.yontem, "senaryo": r.senaryo, "vu": r.vu,
                   "n_prom": r.n_ornek, "n_csv": len(w),
                   "pod_ort_prom": r.pod_ort, "pod_ort_csv": w.pod_count.mean(),
                   "cpu_ort_prom": r.cpu_ort_mcore, "cpu_ort_csv": w.cpu_mcores.mean(),
                   "slo_dk_prom": r.slo_toplam_dk, "slo_dk_csv": w.total_slo_violation.sum() * STEP / 60})
    pd.DataFrame(cv).to_csv(os.path.join(OUT, "capraz_dogrulama_csv_prom.csv"), index=False)

    # ---------------- çevrimdışı model sonuçları
    mr = pd.read_csv(os.path.join(LS, "results", "metrics", "model_results.csv"))
    mr.to_csv(os.path.join(OUT, "model_sonuclari.csv"), index=False)
    print("tamam", len(runs), "koşu", file=sys.stderr)


if __name__ == "__main__":
    main()
