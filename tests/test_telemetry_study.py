import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "telemetry_study"))
import telemetry_study as ts  # noqa: E402


def _fake(root, n_ch=4):
    rng = np.random.default_rng(1)
    os.makedirs(os.path.join(root, "train")); os.makedirs(os.path.join(root, "test"))
    rows = []
    for i in range(n_ch):
        t = np.arange(3000)
        tr = np.sin(t / 50) + rng.normal(0, 0.05, 3000)
        te = np.sin(t / 50) + rng.normal(0, 0.05, 3000)
        te[1200:1260] += 1.5
        te[2400:2410] -= 1.2
        np.save(os.path.join(root, "train", f"C-{i}.npy"), np.column_stack([tr, np.zeros(3000)]))
        np.save(os.path.join(root, "test", f"C-{i}.npy"), np.column_stack([te, np.zeros(3000)]))
        rows.append({"chan_id": f"C-{i}", "spacecraft": "SMAP",
                     "anomaly_sequences": "[[1200, 1259], [2400, 2409]]", "class": "[point]", "num_values": 3000})
    pd.DataFrame(rows).to_csv(os.path.join(root, "labeled_anomalies.csv"), index=False)


def test_counts_point_adjust():
    pred = np.zeros(20, bool); pred[5] = True; pred[15] = True
    c = ts.counts(pred, [[4, 8]], 20)
    assert (c["tp"], c["fp"], c["fn"]) == (1, 1, 4)
    assert (c["atp"], c["afp"], c["afn"]) == (5, 1, 0)
    assert c["found"] == 1 and c["false_runs"] == 1


def test_find_root(tmp_path):
    _fake(str(tmp_path / "a" / "data"))
    assert ts.find_root(str(tmp_path)) == str(tmp_path / "a" / "data")


def test_run_detectors_beat_random(tmp_path):
    root = str(tmp_path / "d")
    _fake(root)
    res = ts.run(root, os.path.join(root, "labeled_anomalies.csv"), "SMAP", str(tmp_path / "out"), grid=20)
    R = res["results"]
    assert res["channels"] == 4 and res["anomaly_intervals"] == 8
    assert R["zscore|train-q"]["event_recall"] >= 0.5
    assert R["forecast|train-q"]["event_recall"] == 1.0
    assert R["forecast|train-q"]["point_f1"] > R["random|train-q"]["point_f1"]
    # point adjustment inflates the random control
    assert R["random|oracle"]["point_adjusted_f1"] > 3 * R["random|oracle"]["point_f1"]
