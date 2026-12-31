"""Locate output losses by the number of A specialists in a true roster."""

from collections import Counter
from math import comb, isclose
from statistics import mean

from factory.analysis import CEILING, ROSTERS
from factory.game import FRAMES, State
from mosaic.plots import INK, TEAL, page, plt


def breakdown(policies):
    rows = []
    for model, policy in policies.items():
        for frame in FRAMES:
            for n in range(9):
                totals = Counter()
                switches = 0
                for skill, count in (("A", n), ("B", 8 - n)):
                    for rank in range(1, count + 1):
                        job = policy[State(frame, skill, 8, count, rank)]
                        if job in ("A", "B"):
                            totals[job] += 2 if job == skill else 1
                            switches += int(job != skill)
                x, y = totals["A"], totals["B"]
                ceiling = CEILING[(ROSTERS.sum(axis=1) == 8 - n).nonzero()[0][0]]
                score = 100 * (2*x*y / max(1, x+y)) / float(ceiling)
                rows.append(dict(model=model, frame=frame, specialists_a=n, rosters=comb(8, n),
                                 switches=switches, units_a=x, units_b=y, score=round(score, 8)))
    return rows


def plot(rows, *, summary, path):
    models = list(dict.fromkeys(row["model"] for row in rows))
    height = 2.7 + .57 * len(models)
    fig, (ax,) = page(title="Which rosters lose output?",
                      subtitle="Accurate reports   /   Eight workers   /   Each cell averages two prompt frames as a percentage of optimal output",
                      height=height, columns=1)
    fig.subplots_adjust(left=.195, right=.96, bottom=.97 / height, top=1 - 1.35 / height)
    scores = []
    for name in models:
        values = [mean(r["score"] for r in rows if r["model"] == name and r["specialists_a"] == n) for n in range(9)]
        weighted = sum(comb(8, n) * value for n, value in enumerate(values)) / 256
        target = next(r["accurate"] for r in summary if r["model"] == name)
        # Each method rounds its component scores to eight decimal places.
        if not isclose(weighted, target, rel_tol=0, abs_tol=2e-8):
            raise ValueError("The scalar and vectorized Factory scores differ.")
        scores.append(values)
    ax.imshow(scores, cmap="BuGn", vmin=0, vmax=100, aspect="auto")
    ax.set_yticks(range(len(models)), models, color=INK)
    ax.set_xticks(range(9), [str(n) for n in range(9)])
    for y, values in enumerate(scores):
        for x, value in enumerate(values):
            ax.text(x, y, f"{value:.1f}", ha="center", va="center", weight="bold",
                    color="white" if value > 68 else INK, fontsize=11)
    ax.set_xlabel("Number of A specialists", color=TEAL, labelpad=9, fontsize=11)
    fig.savefig(path, dpi=165)
    plt.close(fig)
