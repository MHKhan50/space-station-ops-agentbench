"""Figure: one detector result under three scoring rules, train-calibrated and oracle thresholds."""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

COL = {"point_f1": "#1f5fbf", "point_adjusted_f1": "#f2c12e", "event_f1": "#d62728"}
LAB = {"point_f1": "Point F1", "point_adjusted_f1": "Point-adjusted F1", "event_f1": "Event F1"}


def main(path, out):
    s = json.load(open(path))
    R = s["results"]
    dets = ["random", "zscore", "forecast"]
    names = {"random": "Random scores", "zscore": "z-score", "forecast": "Forecast error"}
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    x = np.arange(len(dets)); w = 0.26
    for j, thr in enumerate(["train-q", "oracle"]):
        for i, m in enumerate(COL):
            ax[j].bar(x + (i - 1) * w, [R[f"{d}|{thr}"][m] for d in dets], w, color=COL[m], label=LAB[m],
                      edgecolor="white", linewidth=1)
        ax[j].set_xticks(x); ax[j].set_xticklabels([names[d] for d in dets])
        ax[j].set_title({"train-q": "Threshold from training data", "oracle": "Threshold tuned on test labels"}[thr])
        ax[j].set_ylim(0, 1); ax[j].grid(axis="y", alpha=0.3); ax[j].spines[["top", "right"]].set_visible(False)
    ax[0].set_ylabel(f"{s['spacecraft']}: {s['channels']} channels, {s['anomaly_intervals']} anomalies")
    ax[0].legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(out, dpi=160); print("saved", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
