"""
Draw the Chapter 9 results figure from the committed feature table.

    python plot_results.py            # writes ../figures/results_auc.pdf

Each feature's segments are averaged per video, and the video-level AUC is the probability that the
feature ranks a random real video apart from a random fake one (0.5 = chance, 1.0 = perfect), the same
measure analyze_features.py reports.
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
CSV = HERE.parent.parent / "phase4_features.csv"
OUT = HERE.parent / "figures" / "results_auc.pdf"

# (column, label shown in the report), grouped by what the feature actually measures
GROUPS = [
    ("Camera framing (diagnostic)", "#1baf7a", [
        ("pose_dist_mean_px", "Point-to-joint distance (px)"),
        ("body_scale_px", "Torso length (px)"),
    ]),
    ("Physics, in pixels (framing-confounded)", "#eb6834", [
        ("residual_median_px", "Residual, median (px)"),
        ("residual_mean_px", "Residual, mean (px)"),
        ("accel_mean_magnitude", "Acceleration, mean (px)"),
        ("accel_std_magnitude", "Acceleration, spread (px)"),
    ]),
    ("Physics, scale-free", "#2a78d6", [
        ("strain_rate_mean", "Strain rate"),
        ("stretch_max_abs", "Stretch, maximum"),
        ("drape_mean_angle_deg", "Drape angle, mean"),
        ("drape_angle_std_deg", "Drape angle, spread"),
        ("stretch_std", "Stretch, spread"),
        ("gravity_p95_angle_deg", "Gravity law, extreme hang angle"),
        ("gravity_inversion_rate", "Gravity law, inversion rate"),
        ("accel_mean_norm", "Acceleration, mean (torso units)"),
        ("residual_mean_norm", "Residual, mean (torso units)"),
        ("stretch_mean_abs", "Stretch, mean"),
        ("residual_median_norm", "Residual, median (torso units)"),
        ("accel_std_norm", "Acceleration, spread (torso units)"),
    ]),
]


def video_means(path):
    per = defaultdict(lambda: defaultdict(list))
    with open(path, encoding="utf8") as f:
        for r in csv.DictReader(f):
            for col in r:
                if r[col] not in ("", "nan"):
                    try:
                        per[(r["label"], r["video"])][col].append(float(r[col]))
                    except ValueError:
                        pass
    return per


def auc(per, col):
    real = [sum(v[col]) / len(v[col]) for (lab, _), v in per.items() if lab == "real" and v[col]]
    fake = [sum(v[col]) / len(v[col]) for (lab, _), v in per.items() if lab == "fake" and v[col]]
    s = sum((x > y) + 0.5 * (x == y) for x in real for y in fake) / (len(real) * len(fake))
    return max(s, 1 - s)


def main():
    per = video_means(CSV)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#9a9a96",
                         "xtick.color": "#4a4a46", "ytick.color": "#1f1f1d"})
    labels, values, colors, group_rows = [], [], [], []
    for name, color, feats in GROUPS:
        group_rows.append((len(labels), name, color))
        for col, label in feats:
            labels.append(label)
            values.append(auc(per, col))
            colors.append(color)
    # one blank row between groups so each group reads as a block
    ys, y = [], 0
    starts = {i for i, _, _ in group_rows}
    for i in range(len(labels)):
        if i in starts and i:
            y += 0.9
        ys.append(y)
        y += 1

    fig, ax = plt.subplots(figsize=(6.3, 5.1))
    ax.barh(ys, [v - 0.5 for v in values], left=0.5, height=0.62, color=colors, edgecolor="#fcfcfb",
            linewidth=1)
    for yy, v in zip(ys, values):
        ax.text(v + 0.006, yy, f"{v:.3f}", va="center", ha="left", fontsize=8, color="#1f1f1d")
    ax.axvline(0.5, color="#4a4a46", linewidth=0.8)
    ax.text(0.503, -1.05, "chance (0.5)", fontsize=8, color="#4a4a46", va="center")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(0.5, 0.95)
    ax.set_ylim(ys[-1] + 0.8, -1.6)
    ax.set_xlabel("Video-level AUC (9 real, 5 AI-generated videos)")
    ax.grid(axis="x", color="#e4e3df", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c, _ in GROUPS]
    ax.legend(handles, [n for n, _, _ in GROUPS], loc="lower right", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
