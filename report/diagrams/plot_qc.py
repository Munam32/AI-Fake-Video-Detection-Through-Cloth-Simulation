"""
Draw the Chapter 9 trajectory quality-control chart from the committed QC report.

    python plot_qc.py            # writes ../figures/res_qc_chart.pdf

One pair of bars per garment track (visibility and mask containment), with the 90% pass threshold.
The chart has no title: the report's caption describes it.
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
QC = HERE.parent.parent / "qc_report.json"
OUT = HERE.parent / "figures" / "res_qc_chart.pdf"
BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#1f1f1d", "#4a4a46"
THRESHOLD = 90


def label(row):
    """'real/Man playing basketball(1)' -> 'Man playing basketball (1), real, upper'."""
    cls, name = row["video"].split("/", 1)
    name = name.replace("Excersing", "exercising")  # misspelt folder name in the dataset
    name = re.sub(r"\s*\(", " (", name).strip()
    name = name[0].upper() + name[1:].lower()
    kind = "real" if cls == "real" else "AI"
    return f"{name}, {kind}, {row['garment']}"


def main():
    rows = json.load(open(QC, encoding="utf8"))
    rows.sort(key=lambda r: r["video"].startswith("fake"))  # real tracks first, order kept within a class
    n = len(rows)
    fig, ax = plt.subplots(figsize=(6.3, 8.2))
    h = 0.38
    for i, r in enumerate(rows):
        vis, inside = 100 * r["visibility_rate"], 100 * r["mask_containment_rate"]
        ax.barh(i - h / 2, vis, height=h, color=BLUE)
        ax.barh(i + h / 2, inside, height=h, color=ORANGE)
        passed = r["status"] == "PASS"
        ax.text(101.5, i, "PASS" if passed else "REVIEW", va="center", fontsize=8.5,
                color=MUTED if passed else INK, fontweight="normal" if passed else "bold")
    split = sum(not r["video"].startswith("fake") for r in rows) - 0.5
    ax.axhline(split, color=MUTED, linewidth=0.8)
    ax.axvline(THRESHOLD, color=INK, linestyle="--", linewidth=1)
    ax.set_yticks(range(n))
    ax.set_yticklabels([label(r) for r in rows], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_ylim(n - 0.4, -0.6)
    ax.set_xlabel("Share of tracked point positions (%)", fontsize=9.5)
    ax.tick_params(axis="x", labelsize=9)
    ax.grid(axis="x", color="#e4e3df", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, ORANGE)]
    handles.append(plt.Line2D([], [], color=INK, linestyle="--", linewidth=1))
    ax.legend(handles, ["Visible", "Inside the garment mask", f"{THRESHOLD}% threshold"],
              loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT)
    print("wrote", OUT, n, "tracks,", sum(r["status"] == "PASS" for r in rows), "pass")


if __name__ == "__main__":
    main()
