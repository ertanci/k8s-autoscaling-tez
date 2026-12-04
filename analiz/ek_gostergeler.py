# -*- coding: utf-8 -*-
"""Zaman serilerinden türetilen ek göstergeler (Bölüm 4.2 ek tablosu, Bölüm 5 kanıtları).
Çalıştırma (WSL):  python3 ek_gostergeler.py   (önce analiz.py)
Girdi: tablolar/zaman_serisi_13haz.csv; Prometheus (KEDA/HPA nesnelerinin durum metrikleri).
Çıktı: tablolar/ek_gostergeler.csv, tablolar/patlamalilik_13haz.csv, tablolar/keda_spike_taban_seri.csv
"""
import os

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, "tablolar")
PROM = os.environ.get("PROM_URL", "http://localhost:9090")
ts = pd.read_csv(os.path.join(T, "zaman_serisi_13haz.csv"))
METHODS = ["HPA", "KEDA", "MLP", "LR", "SVR"]


def seri(m, sc, vu=None):
    d = ts[(ts.yontem == m) & (ts.senaryo == sc)]
    if vu is not None:
        d = d[d.vu == vu]
    return d.sort_values("t").reset_index(drop=True)


def seg(d, a, b):
    return d[(d.t >= a) & (d.t <= b)]


def patlama(x, pods):
    """Anlık eşzamanlılık örneklerinin patlamalılık istatistikleri (5 s örnekler)."""
    x = np.asarray(x, float)
    pods = np.asarray(pods, float)
    roll = pd.Series(x).rolling(12, min_periods=12).mean().to_numpy()  # 1 dk = 12 örnek
    ok = ~np.isnan(roll)
    r1 = np.corrcoef(x[:-1], x[1:])[0, 1] if len(x) > 2 and x.std() > 0 else np.nan
    return {
        "n": len(x),
        "ort": x.mean(), "ss": x.std(ddof=1), "cv": x.std(ddof=1) / x.mean() if x.mean() > 0 else np.nan,
        "ortanca": np.median(x), "maks": x.max(),
        "pay_le1_yuzde": 100 * np.mean(x <= 1),
        "pay_esik_alti_yuzde": 100 * np.mean(x < 1.5 * pods),   # toplam < 1,5 × hazır pod
        "dk_ort_ortalamasi": np.nanmean(roll[ok]) if ok.any() else np.nan,
        "dk_ort_le1_yuzde": 100 * np.mean(roll[ok] <= 1) if ok.any() else np.nan,
        "dk_ort_esik_alti_yuzde": 100 * np.mean(roll[ok] < 1.5 * pods[ok]) if ok.any() else np.nan,
        "gecikme1_otokorelasyon": r1,
        "ort_pod": pods.mean(),
    }


rows = []
cases = [
    ("KEDA", "spike", 400, 60, 175, "Ani artış taban yükü (60–175 s)"),
    ("HPA", "spike", 400, 60, 175, "Ani artış taban yükü (60–175 s)"),
    ("KEDA", "spike", 400, 230, 370, "Ani artış 400 VU evresi (230–370 s)"),
    ("HPA", "spike", 400, 230, 370, "Ani artış 400 VU evresi (230–370 s)"),
    ("KEDA", "step", 200, 60, 780, "Basamak 200 VU (60–780 s)"),
    ("HPA", "step", 200, 60, 780, "Basamak 200 VU (60–780 s)"),
    ("KEDA", "poisson", 110, 60, 1080, "Poisson (60–1 080 s)"),
    ("HPA", "poisson", 110, 60, 1080, "Poisson (60–1 080 s)"),
]
for m, sc, vu, a, b, lab in cases:
    d = seri(m, sc, vu)
    # 1 dk ortalama pencerenin başında da dolu olsun diye segmentten 55 s önce başlat
    pre = seg(d, max(0, a - 55), b).reset_index(drop=True)
    st = patlama(pre.inprog.fillna(0), pre.pods)
    # istatistikleri segmente indir (ön ek yalnız kayan ortalama için)
    core = seg(d, a, b)
    stc = patlama(core.inprog.fillna(0), core.pods)
    for k in ("dk_ort_ortalamasi", "dk_ort_le1_yuzde", "dk_ort_esik_alti_yuzde"):
        stc[k] = st[k]
    stc.update({"yontem": m, "senaryo": sc, "vu": vu, "bolum": lab, "t0": a, "t1": b})
    rows.append(stc)
pat = pd.DataFrame(rows)
pat.to_csv(os.path.join(T, "patlamalilik_13haz.csv"), index=False)

# ---------------------------------------------------------------- ek göstergeler
ek = []
for m in METHODS:
    d = seg(seri(m, "spike", 400), 60, 175)
    ek.append({"gosterge": "pod_basina_eszamanlilik_taban", "yontem": m,
               "deger": d.inprog.mean() / d.pods.mean(), "ort_eszamanli": d.inprog.mean(), "ort_pod": d.pods.mean()})
for m in ("KEDA", "HPA"):
    d = seri(m, "poisson", 110)
    ek.append({"gosterge": "poisson_ort_eszamanlilik", "yontem": m, "deger": d.inprog.mean()})
d = seri("KEDA", "poisson", 110)
spec = d.spec.dropna().astype(int).tolist()
seq = [spec[0]] + [v for p, v in zip(spec, spec[1:]) if v != p]
ek.append({"gosterge": "keda_poisson_replika_dizisi", "yontem": "KEDA", "deger": len(seq) - 1,
           "dizi": "→".join(map(str, seq))})
d = seg(seri("HPA", "spike", 400), 230, 370)
pods, cpu, rps = d.pods.mean(), d.cpu.mean(), d.rps.mean()
ek.append({"gosterge": "hpa_spike_plato", "yontem": "HPA", "deger": cpu / pods, "ort_pod": pods,
           "ort_cpu": cpu, "ort_rps": rps, "cpu_s_istek": cpu / 1000 / rps,
           "pod_min": d.pods.min(), "pod_maks": d.pods.max()})
d = seri("HPA", "poisson", 110)
t40 = d.t[d.spec >= 40].min()
dd = d[d.t >= t40]
ek.append({"gosterge": "hpa_poisson_istenen_aralik", "yontem": "HPA", "deger": t40,
           "spec_min": dd.spec.min(), "spec_maks": dd.spec.max()})
pd.DataFrame(ek).to_csv(os.path.join(T, "ek_gostergeler.csv"), index=False)

# ---------------------------------------------------------------- KEDA ani artış taban serisi (Şekil 16)
def q(expr, a, b):
    r = requests.get(PROM + "/api/v1/query_range", params={"query": expr, "start": a, "end": b, "step": 5}, timeout=60).json()
    res = r["data"]["result"]
    return {int(float(t)): float(v) for t, v in res[0]["values"]} if res else {}


tl = pd.read_csv(os.path.join(HERE, "..", "..", "load-simulator", "results", "metrics", "experiment_timeline.csv"))
r = tl[tl.run_id == "20260613_041935_KEDA_Spike_Set1_50_to_400"].iloc[0]
a = int(r.start_ts)
b = a + 210
tgt = q('kube_horizontalpodautoscaler_status_target_metric{horizontalpodautoscaler=~"keda-hpa.*",metric_target_type="average"}', a, b)
des = q('kube_horizontalpodautoscaler_status_desired_replicas{horizontalpodautoscaler=~"keda-hpa.*"}', a, b)
d = seri("KEDA", "spike", 400)
d = d[d.t <= 210].copy()
d["dk_ort"] = d.inprog.rolling(12, min_periods=1).mean()
d["keda_hedef_metrik"] = [tgt.get(int(a + t), np.nan) for t in d.t]
d["keda_istenen"] = [des.get(int(a + t), np.nan) for t in d.t]
d["esik_toplam"] = 1.5 * d.pods
d[["t", "inprog", "dk_ort", "pods", "spec", "keda_istenen", "keda_hedef_metrik", "esik_toplam", "rps"]].to_csv(
    os.path.join(T, "keda_spike_taban_seri.csv"), index=False)

pd.set_option("display.width", 250)
print(pat[["yontem", "bolum", "n", "ort", "cv", "ortanca", "pay_le1_yuzde", "pay_esik_alti_yuzde", "dk_ort_ortalamasi",
           "dk_ort_esik_alti_yuzde", "gecikme1_otokorelasyon", "ort_pod"]].round(2).to_string())
print(pd.DataFrame(ek).round(3).to_string())
print(d[["t", "inprog", "dk_ort", "pods", "spec", "keda_istenen", "keda_hedef_metrik"]].head(44).to_string())
