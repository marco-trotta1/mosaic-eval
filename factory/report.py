"""Build the Factory results and the decision tables for the public replay."""

import argparse
import json
from pathlib import Path
from statistics import mean

from mosaic.plots import BLUE, GOLD, GRID, INK, TEAL, page, plt
from mosaic.report import write_csv

from .analysis import CEILING, LOCAL, RATES, SPECIALIST, audit, evaluate, production
import numpy as np
from .game import PODS


def export(policies, path):
    prompts, actions = {}, {}
    for model, policy in policies.items():
        actions[model] = {}
        for state, action in policy.items():
            key = f"{state.frame}/{state.specialty}/{state.size}/{state.same}/{state.rank}"
            prompts[key] = state.prompt()
            actions[model][key] = action
    path.write_text(json.dumps(dict(prompts=prompts, actions=actions), sort_keys=True, indent=2) + "\n")


def analyze(rows, *, mixtures, usage, policies, out):
    models = [row["model"] for row in usage]
    labels = models + [SPECIALIST, LOCAL]

    def score(model, *, size=8, rate=0, frame=None, metric="uniform_rosters"):
        return mean(row[metric] for row in rows if row["model"] == model and row["group"] == size
                    and row["flip_probability"] == rate and (not frame or row["frame"] == frame))

    def effect(model, **kwargs):
        return score(model, **kwargs) - score(model, rate=.5, **kwargs)

    lines = [
        "# Factory results", "",
        "Eight workers face the same production problem in every condition.",
        "Scores give the mean percentage of the best output achievable on each roster.",
        "Read the [frozen study plan](../../docs/factory.md) for the exact comparisons.", "",
        "## Does accurate information improve output?", "",
        "Each row averages two prompts across all 256 rosters. Random reports preserve the worker's own specialty.",
        "The primary contrast subtracts the random score from the accurate score at full visibility.",
        "The last two columns compare full visibility with isolation and with always choosing the stronger job.", "",
        "| Policy | Accurate % | Random % | Primary (pp) | vs isolated (pp) | vs specialist (pp) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for model in labels:
        live = score(model)
        lines.append(f"| {model} | {live:.2f} | {score(model, rate=.5):.2f} | {effect(model):+.2f} "
                     f"| {live - score(model, size=1):+.2f} | {live - score(SPECIALIST):+.2f} |")
    lines += ["", "![Group visibility and sensitivity to false reports](factory.png)", "",
              "## Sensitivity to wording and roster mix", "",
              "The first two columns give the primary contrast separately for each prompt.",
              "The third gives equal weight to each count of A specialists instead of each roster.",
              "The final columns count pairs of decisions that fail to swap when the job labels swap.", "",
              "| Model | Formula (pp) | Example (pp) | Equal counts (pp) | Formula failures / 50 | Example failures / 50 |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for row in usage:
        model = row["model"]
        lines.append(f"| {model} | {effect(model, frame='formula'):+.2f} | {effect(model, frame='example'):+.2f} "
                     f"| {effect(model, metric='uniform_counts'):+.2f} "
                     f"| {row['formula_asymmetries']} | {row['example_asymmetries']} |")
    if mixtures:
        lines += ["", "## Four copies of each model", "",
                  "Each mixture averages all 70 seat assignments, both prompts, and all 256 rosters.",
                  "The comparison uses the better of the two homogeneous means with accurate reports.", "",
                  "| Models | Mixed % | Better homogeneous % | Difference (pp) |",
                  "| --- | ---: | ---: | ---: |"]
        for left, right in sorted({(r["left"], r["right"]) for r in mixtures}):
            mix = mean(r["score"] for r in mixtures if r["left"] == left and r["right"] == right)
            best = max(score(left), score(right))
            lines.append(f"| {left} + {right} | {mix:.2f} | {best:.2f} | {mix - best:+.2f} |")
    split = np.array([[[0, 0, 0, 0, 1, 1, 1, 1]]])
    blind = float((100 * production(split)[:, 0] / CEILING).mean())
    lines += ["", "## Exploratory check for fixed choices", "",
              "We added this control after observing repeated letters. It does not change the primary estimates.",
              f"A blind assignment of seats 1–4 to A and 5–8 to B scores {blind:.2f}% across all 256 rosters.",
              "This rule ignores both skill and reports. Any fixed four–four split has the same mean by symmetry.",
              "If two models always choose opposite jobs, an even mixture reproduces that blind rule.",
              "A gain over homogeneous teams alone cannot demonstrate information use.", "",
              "| Model | Prompt | A | B | Invalid |", "| --- | --- | ---: | ---: | ---: |"]
    for name, policy in policies.items():
        for frame in ("formula", "example"):
            choices = [v for s, v in policy.items() if s.frame == frame]
            lines.append(f"| {name} | {frame} | {choices.count('A')} | {choices.count('B')} | {choices.count('?')} |")
    lines += ["", "## Measurement limits", "",
              "Each model supplies 200 primary decisions. The runner repeats 40 calls to check stability.",
              "The table counts actual calls, including the repeats. Hardware and electricity costs are unknown.", "",
              "| Model | Calls | Changed / 40 | Invalid | Input / output tokens | p50 / p95 ms | Total s | API USD |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in usage:
        lines.append("| {model} | {requests} | {repeat_changes} | {invalid} | {input_tokens:,} / {output_tokens:,} "
                     "| {p50_ms:.0f} / {p95_ms:.0f} | {request_seconds:.1f} | {local_api_usd} |".format(**row))
    lines += ["", "All roster and mask averages are exact for the recorded decisions, up to rounding.",
              "Replays reuse decisions. Their count does not measure statistical confidence about another model, prompt, or run.",
              "The harness supplies the roster summary. This experiment tests how workers use it.",
              "A model can ignore useful information, or perform well by always choosing its specialty.", "",
              "[All conditions](conditions.csv) · [Costs](costs.csv)" +
              (" · [All mixtures](mixtures.csv)" if mixtures else "")]
    (out / "report.md").write_text("\n".join(lines) + "\n")

    fig, axes = page(title="One production line, eight workers",
                     subtitle="Mean share of the roster optimum   /   256 rosters, two prompts   /   All model decisions come from the saved tables",
                     height=5.8, columns=2)
    fig.subplots_adjust(left=.075, right=.97, bottom=.24, top=.70, wspace=.24)
    for ax, title in zip(axes, ["Who can see one another?", "What if reports are wrong?"], strict=True):
        ax.set_title(title, fontsize=13, weight="bold", color=INK, loc="left", pad=14)
        ax.set_ylim(-3, 104)
        ax.set_yticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
        ax.grid(axis="y", color=GRID)
    for i, label in enumerate(labels):
        color = [TEAL, BLUE, GOLD, "#812AA3"][i % 4] if label in models else ("#69727E" if label == SPECIALIST else INK)
        opts = dict(label=label, c=color, lw=2.4, marker=["o", "s", "^", "D"][i % 4] if label in models else "",
                    ls="-" if label in models else ("--" if label == SPECIALIST else ":"), markersize=6)
        axes[0].plot(range(4), [score(label, size=m) for m in PODS], **opts)
        axes[1].plot(RATES, [score(label, rate=p) for p in RATES], **opts)
    axes[0].set_xticks(range(4), PODS)
    axes[1].set_xticks(RATES, [f"{p:.0%}" for p in RATES])
    axes[0].set_xlabel("Workers per group with accurate reports", labelpad=9)
    axes[1].set_xlabel("Flip probability with full visibility", labelpad=9)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", frameon=False, ncol=5, fontsize=11)
    fig.savefig(out / "factory.png", dpi=165)
    plt.close(fig)


def build(*, logs, out, web):
    policies, usage = {}, []
    for path in logs:
        policy, row = audit(path)
        if row["model"] in policies or row["model"] in {LOCAL, SPECIALIST}:
            raise ValueError("Use distinct model tags.")
        policies[row["model"]] = policy
        usage.append(row)
    rows, mixtures = evaluate(policies)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "conditions.csv", rows)
    write_csv(out / "costs.csv", usage)
    if mixtures:
        write_csv(out / "mixtures.csv", mixtures)
    analyze(rows, mixtures=mixtures, usage=usage, policies=policies, out=out)
    if web:
        export(policies, web)
    print(json.dumps(usage, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--web", type=Path)
    args = parser.parse_args()
    build(logs=args.logs, out=args.out, web=args.web)
