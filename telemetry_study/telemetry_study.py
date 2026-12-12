"""Spacecraft telemetry anomaly detection: how much does the scoring rule decide the result?

Data: the expert-labelled telemetry channels of NASA's SMAP satellite and the Curiosity rover (MSL) released
with Hundman et al. (KDD 2018). Each channel has a training series without labelled anomalies and a test series
with labelled anomaly intervals. Column 0 is the telemetry value; the other columns are command flags.

Detectors (one channel at a time, fitted on its training series only):
  random     uniform random scores (a control with no information)
  zscore     |value - training mean| / training sd
  forecast   ridge regression of the value on its last 30 values; score = smoothed absolute error
Thresholds:
  train-q    the 99.5th percentile of the detector's scores on the training series (usable in practice)
  oracle     the threshold that maximises point-adjusted F1 on the test labels (common in papers, not usable)
Scores:
  point F1        every time step counts
  point-adjusted  if any step of an anomaly interval is flagged, the whole interval counts as found
  event           an interval is found if any alarm falls in it; a false alarm is an alarm run that touches
                  no interval; event precision = found / (found + false runs)
"""
from __future__ import annotations

import argparse
import ast
import glob
import io
import json
import os
import urllib.request
import zipfile

import numpy as np
import pandas as pd

DATA_URL = "https://s3-us-west-2.amazonaws.com/telemanom/data.zip"
LABELS_URL = "https://raw.githubusercontent.com/khundman/telemanom/master/labeled_anomalies.csv"
LAGS = 30
SMOOTH = 0.05          # EWMA weight for the forecast error
TRAIN_Q = 0.995
RIDGE = 1.0
DETECTORS = ("random", "zscore", "forecast")


# ---------------------------------------------------------------- data
def find_root(base: str) -> str | None:
    """A folder holding train/ and test/ folders of .npy channel files."""
    for d, subdirs, _ in os.walk(base, followlinks=True):
        if "train" in subdirs and "test" in subdirs and glob.glob(os.path.join(d, "test", "*.npy")):
            return d
        if d.count(os.sep) - base.count(os.sep) > 4:
            subdirs[:] = []
    return None


def get_data(work: str) -> tuple[str, str]:
    root = find_root("/kaggle/input") if os.path.isdir("/kaggle/input") else None
    if root is None:
        root = find_root(work)
    if root is None:
        os.makedirs(work, exist_ok=True)
        print("downloading telemetry archive", flush=True)
        with urllib.request.urlopen(DATA_URL, timeout=600) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(work)
        root = find_root(work)
    if root is None:
        raise SystemExit("telemetry .npy files not found: add the Kaggle dataset "
                         "'nasa-anomaly-detection-dataset-smap-msl' as input, or turn Internet on")
    labels = None
    for c in glob.glob("/kaggle/input/**/labeled_anomalies.csv", recursive=True) + \
            glob.glob(os.path.join(work, "**", "labeled_anomalies.csv"), recursive=True):
        labels = c
        break
    if labels is None:
        labels = os.path.join(work, "labeled_anomalies.csv")
        urllib.request.urlretrieve(LABELS_URL, labels)
    return root, labels


def intervals_to_mask(seqs, n: int) -> np.ndarray:
    m = np.zeros(n, bool)
    for s, e in seqs:
        m[int(s):int(e) + 1] = True
    return m


# ---------------------------------------------------------------- detectors
def _lagmat(x: np.ndarray) -> np.ndarray:
    n = len(x)
    X = np.ones((n - LAGS, LAGS + 1))
    for k in range(LAGS):
        X[:, k + 1] = x[LAGS - 1 - k:n - 1 - k]
    return X


def _ewma(a: np.ndarray, w: float) -> np.ndarray:
    out = np.empty_like(a)
    s = a[0]
    for i, v in enumerate(a):
        s = w * v + (1 - w) * s
        out[i] = s
    return out


def scores(det: str, train: np.ndarray, test: np.ndarray, rng) -> tuple[np.ndarray, np.ndarray]:
    """Scores for the training and the test series (same length as each series)."""
    if det == "random":
        return rng.random(len(train)), rng.random(len(test))
    if det == "zscore":
        mu, sd = train.mean(), train.std() + 1e-9
        return np.abs(train - mu) / sd, np.abs(test - mu) / sd
    # forecast
    Xtr, ytr = _lagmat(train), train[LAGS:]
    A = Xtr.T @ Xtr + RIDGE * np.eye(Xtr.shape[1])
    A[0, 0] -= RIDGE
    b = np.linalg.solve(A, Xtr.T @ ytr)

    def err(x):
        full = np.concatenate([train[-LAGS:], x]) if x is test else x
        e = np.abs(full[LAGS:] - _lagmat(full) @ b)
        e = _ewma(e, SMOOTH)
        if x is test:
            return e
        return np.concatenate([np.full(LAGS, e[0]), e])
    return err(train), err(test)


# ---------------------------------------------------------------- metrics
def runs(mask: np.ndarray):
    """(start, end) of each run of True values, end inclusive."""
    if not mask.any():
        return []
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def counts(pred: np.ndarray, truth_seqs, n: int) -> dict:
    truth = intervals_to_mask(truth_seqs, n)
    tp = int((pred & truth).sum()); fp = int((pred & ~truth).sum()); fn = int((~pred & truth).sum())
    adj = pred.copy()
    found = 0
    for s, e in truth_seqs:
        s, e = int(s), int(e)
        if pred[s:e + 1].any():
            adj[s:e + 1] = True
            found += 1
    atp = int((adj & truth).sum()); afp = int((adj & ~truth).sum()); afn = int((~adj & truth).sum())
    false_runs = sum(1 for s, e in runs(pred) if not truth[s:e + 1].any())
    return {"tp": tp, "fp": fp, "fn": fn, "atp": atp, "afp": afp, "afn": afn,
            "events": len(truth_seqs), "found": found, "false_runs": false_runs}


def f1(tp, fp, fn):
    return 2 * tp / (2 * tp + fp + fn) if tp else 0.0


def summarise(c: dict) -> dict:
    ep = c["found"] / (c["found"] + c["false_runs"]) if (c["found"] + c["false_runs"]) else 0.0
    er = c["found"] / c["events"] if c["events"] else 0.0
    return {"point_f1": f1(c["tp"], c["fp"], c["fn"]),
            "point_adjusted_f1": f1(c["atp"], c["afp"], c["afn"]),
            "event_recall": er, "event_precision": ep,
            "event_f1": 2 * ep * er / (ep + er) if ep + er else 0.0,
            "events": c["events"], "found": c["found"], "false_alarm_runs": c["false_runs"]}


def add(a: dict, b: dict) -> dict:
    return {k: a.get(k, 0) + b[k] for k in b}


# ---------------------------------------------------------------- main
def run(root: str, labels_csv: str, spacecraft: str, out: str, seed: int = 0, grid: int = 60) -> dict:
    os.makedirs(out, exist_ok=True)
    lab = pd.read_csv(labels_csv)
    lab = lab[lab.spacecraft.str.upper() == spacecraft.upper()]
    rng = np.random.default_rng(seed)
    per = []
    store = {d: [] for d in DETECTORS}
    for _, row in lab.iterrows():
        ch = row.chan_id
        ptr, pte = os.path.join(root, "train", f"{ch}.npy"), os.path.join(root, "test", f"{ch}.npy")
        if not (os.path.exists(ptr) and os.path.exists(pte)):
            continue
        tr, te = np.load(ptr)[:, 0].astype(float), np.load(pte)[:, 0].astype(float)
        if len(tr) <= LAGS + 5:
            continue
        seqs = ast.literal_eval(row.anomaly_sequences)
        for d in DETECTORS:
            s_tr, s_te = scores(d, tr, te, rng)
            store[d].append((ch, s_tr, s_te, seqs, len(te)))
    res = {"spacecraft": spacecraft.upper(), "channels": len(store["zscore"]),
           "anomaly_intervals": int(sum(len(x[3]) for x in store["zscore"])),
           "test_steps": int(sum(x[4] for x in store["zscore"])),
           "anomalous_share": float(sum(intervals_to_mask(x[3], x[4]).sum() for x in store["zscore"]) /
                                    max(1, sum(x[4] for x in store["zscore"]))),
           "results": {}}
    for d in DETECTORS:
        # train-calibrated threshold per channel
        tot = {}
        for ch, s_tr, s_te, seqs, n in store[d]:
            thr = np.quantile(s_tr, TRAIN_Q)
            c = counts(s_te > thr, seqs, n)
            tot = add(tot, c)
            per.append({"channel": ch, "detector": d, "threshold": "train-q", **summarise(c)})
        res["results"][f"{d}|train-q"] = summarise(tot)
        # oracle: one global quantile level, chosen on test labels to maximise point-adjusted F1
        best = None
        for q in np.linspace(0.5, 0.9995, grid):
            tot = {}
            for ch, s_tr, s_te, seqs, n in store[d]:
                tot = add(tot, counts(s_te > np.quantile(s_te, q), seqs, n))
            sm = summarise(tot)
            if best is None or sm["point_adjusted_f1"] > best[1]["point_adjusted_f1"]:
                best = (float(q), sm)
        res["results"][f"{d}|oracle"] = {**best[1], "test_quantile": best[0]}
        for k in ("train-q", "oracle"):
            r = res["results"][f"{d}|{k}"]
            print(f"{spacecraft} {d:8s} {k:7s} point-F1 {r['point_f1']:.3f}  PA-F1 {r['point_adjusted_f1']:.3f}  "
                  f"event P/R {r['event_precision']:.3f}/{r['event_recall']:.3f}", flush=True)
    pd.DataFrame(per).to_csv(os.path.join(out, f"per_channel_{spacecraft.lower()}.csv"), index=False)
    with open(os.path.join(out, f"summary_{spacecraft.lower()}.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spacecraft", choices=["SMAP", "MSL"], required=True)
    ap.add_argument("--work", default="telemetry_data")
    ap.add_argument("--out", default="telemetry_study/results")
    a = ap.parse_args()
    root, labels = get_data(a.work)
    print("data", root, "labels", labels, flush=True)
    run(root, labels, a.spacecraft, a.out)


if __name__ == "__main__":
    main()
