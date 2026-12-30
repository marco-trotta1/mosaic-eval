"""Draw comparable scale curves and paired differences."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from .tasks import SIZES, Task

INK = "#172733"
GRAY = "#5D6974"
GRID = "#DFE6EB"
TEAL = "#00776A"
GOLD = "#B05C12"
BLUE = "#365AAA"


def page(*, title, subtitle, height, columns):
    fig, axes = plt.subplots(1, columns, figsize=(12.5, height), squeeze=False)
    fig.text(.043, 1 - .47 / height, title, color=INK, fontsize=20, weight="bold")
    fig.text(.043, 1 - .83 / height, subtitle, color=GRAY, fontsize=11.5)
    for ax in axes[0]:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=GRAY, labelsize=11, pad=7)
        ax.set_axisbelow(True)
    return fig, axes[0]


def plots(*, stats, models, n, out):
    fig, axes = page(title="How much work does each copy finish?",
                     subtitle=f"Share of possible output   /   Three games, {n} paired seeds   /   Shading shows the live 95% bootstrap interval",
                     height=5.5, columns=len(models))
    fig.subplots_adjust(left=.071, right=.972, bottom=.22, top=.69, wspace=.33)
    legend = []
    lines = [("Live", TEAL, "-", "o"), ("Silent", GRAY, "--", "s"), ("Guided", GOLD, ":", "^")]
    for name, color, style, marker in lines:
        legend.append(Line2D([], [], lw=2.5, color=color, ls=style, marker=marker, label=name))
    for ax, model in zip(axes, models, strict=True):
        ax.set_title(model, loc="left", color=INK, weight="bold", fontsize=13, pad=12)
        ax.set_xticks(range(4), SIZES)
        ax.set_xlabel("Copies", color=GRAY, fontsize=11, labelpad=5)
        ax.set_yticks(range(0, 101, 25))
        ax.yaxis.set_major_formatter(PercentFormatter(100))
        ax.set_ylim(-3, 103)
        ax.set_xlim(-.12, 3.12)
        ax.grid(axis="y", color=GRID)
        for name, color, style, marker in reversed(lines):
            data = [stats[model, "all", size, name.lower() + "_pct"] for size in SIZES]
            y, low, high = zip(*data)
            if name == "Live":
                ax.fill_between(range(4), low, high, color=color, alpha=.12, lw=0)
            ax.plot(range(4), y, marker=marker, ls=style, c=color, lw=2.6, markersize=7, markeredgecolor="white")
    fig.legend(handles=legend, loc="lower center", ncol=3, frameon=False, fontsize=11, labelcolor=INK)
    fig.savefig(out / "scale.png", dpi=165)
    plt.close(fig)

    height = 2.45 + .48 * 4 * len(models)
    fig, axes = page(title="What changes when workers see peer messages?",
                     subtitle=f"Eight copies   /   Live minus silent, in percentage points   /   95% paired bootstrap intervals across {n} seeds",
                     height=height, columns=1)
    ax = axes[0]
    fig.subplots_adjust(left=.325, right=.84, bottom=.73 / height, top=1 - 1.24 / height)
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID)
    ax.axvline(0, color=INK, lw=1.15)
    groups = ["all", *Task]
    extent = max(abs(v) for model in models for task in groups for v in stats[model, task, 8, "peer_pp"])
    bound = max(20, 10 * (int(extent / 10) + 1))
    ax.set_xlim(-bound, bound)
    ax.set_xticks([-bound, -bound / 2, 0, bound / 2, bound])
    ax.set_xlabel("Lower output with peers                         Higher output with peers",
                  fontsize=11, color=GRAY, labelpad=10)
    ax.set_ylim(4 * (len(models) + .65) - 1.1, -.6)
    for i, (task, color) in enumerate(zip(groups, [INK, BLUE, TEAL, GOLD], strict=True)):
        offset = i * (len(models) + .65)
        transform = ax.get_yaxis_transform()
        ax.text(-.545, offset, "All games" if task == "all" else task.title(), transform=transform,
                fontsize=12, va="center", color=color, weight="bold")
        if i:
            ax.axhline(offset - .825, color=GRID, xmin=-.545, xmax=1.24, clip_on=False)
        for j, model in enumerate(models):
            y = offset + j
            point, lo, hi = stats[model, task, 8, "peer_pp"]
            ax.text(-.025, y, model, transform=transform, fontsize=11, color=INK, ha="right", va="center")
            ax.plot([lo, hi], [y, y], color=color, lw=2.5, solid_capstyle="round")
            ax.scatter([point], [y], s=82, color=color, edgecolor="white", zorder=3)
            ax.text(1.035, y, f"{point:+.1f}", transform=transform, fontsize=11.5, color=color,
                    weight="bold", va="center")
    fig.savefig(out / "peers.png", dpi=165)
    plt.close(fig)
