#!/usr/bin/env python3
"""Bar charts of the failover summaries written by `summarize.py failover`.

One panel per metric (total, permissions), each with its own scale. Bars are
grouped by statistic (p1, p50, mean, p99, max), one bar per summary.csv.

Usage:
  plot_failover_bars.py [-o OUT_DIR] [--label NAME ...] summary.csv [summary.csv ...]

Example:
  ./plot_failover_bars.py \
      results/mu-results/failover-2/summary.csv \
      results/mu-results-scan20/failover/summary.csv \
      --label "padrão" --label "scan 20 µs"
"""

import argparse
import os

import matplotlib.pyplot as plt

from plot_failover import GRID, METRICS, SERIES, SURFACE, TEXT, default_label, read_summary, save, us

STATS = [
    ("p1_ns", "p1"),
    ("p50_ns", "p50"),
    ("mean_ns", "média"),
    ("p99_ns", "p99"),
    ("max_ns", "máximo"),
]


def plot_bars(experiments, out):
    n = len(experiments)
    group = 0.8  # width of one statistic's group of bars
    width = group / n

    fig, axes = plt.subplots(1, len(METRICS), figsize=(6 + 2.5 * n, 4.2), squeeze=False)

    for ax, (metric, title) in zip(axes[0], METRICS):
        top = 0
        for i, e in enumerate(experiments):
            s = e["summary"].get(metric)
            if s is None:
                continue
            xs = [j - group / 2 + width * (i + 0.5) for j in range(len(STATS))]
            ys = [us(s[key]) for key, _ in STATS]
            top = max(top, max(ys))
            # The surface-colored edge leaves a gap between adjacent bars.
            bars = ax.bar(xs, ys, width, color=e["color"], edgecolor=SURFACE, linewidth=1.5,
                          label=e["label"], zorder=2)
            ax.bar_label(bars, fmt="%.0f", padding=2, fontsize=8, color=TEXT)

        ax.set_xticks(range(len(STATS)))
        ax.set_xticklabels([name for _, name in STATS], color=TEXT)
        ax.set_ylim(0, top * 1.12)
        ax.set_ylabel("µs")
        ax.set_title(title)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", length=0)

    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncol=n, fontsize=9, labelcolor=TEXT)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, out, "failover-bars")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csvs", nargs="+", metavar="summary.csv")
    parser.add_argument("--label", action="append", default=[],
                        help="experiment name, in the same order as the CSVs (repeat once per CSV)")
    parser.add_argument("-o", "--out", default="plots", help="output directory (default: plots)")
    args = parser.parse_args()

    if args.label and len(args.label) != len(args.csvs):
        parser.error("give one --label per CSV")
    if len(args.csvs) > len(SERIES):
        parser.error("at most %d CSVs per plot" % len(SERIES))

    experiments = [
        {
            "label": args.label[i] if args.label else default_label(path),
            "color": SERIES[i],
            "summary": read_summary(path),
        }
        for i, path in enumerate(args.csvs)
    ]

    os.makedirs(args.out, exist_ok=True)
    plot_bars(experiments, args.out)


if __name__ == "__main__":
    main()
