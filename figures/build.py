"""Regenerate the downloadable figures, machine-readable captions and X drafts."""

import argparse
from pathlib import Path

from mosaic.report import write_csv
from . import exchange, historical
from .chart import read
from exchange.analysis import NAMES

BASE = "https://github.com/marco-trotta1/mosaic-eval"
RELEASE = BASE + "/blob/v0.4.0/results/exchange/report.md"


def build(root, *, out):
    old = root / "controlled"
    new = root / "exchange"
    historical.build(old, out)
    exchange.build(new, out)
    stats = read(new / "estimates.csv")
    pilot = {(r["model"], r["metric"]): r for r in stats if r["panel"] == "pilot" and r["sample"] == "all"}
    full = {(r["model"], r["metric"]): r for r in stats if r["panel"] == "full" and r["sample"] == "all"}

    def values(m, *, complete=False, digits=1):
        table = full if complete else pilot
        names = exchange.LOCAL if complete else exchange.ORDER
        return ", ".join(f"{NAMES[k]} {float(table[NAMES[k], m]['mean']):.{digits}f}" for k in names)

    def val(model, m):
        return float(pilot[NAMES[model], m]["mean"])

    selected = read(old / "summary.csv")
    old_intervals = " ".join(
        f"{r['model']} {float(r['peer_pp']):+.1f} [{float(r['low']):.1f}, {float(r['high']):.1f}]."
        for r in selected
    )
    posts = [
        (
            "How much does sharing messages help? In the original Mosaic Eval, eight copies of GPT-6.3 Astra gained 61.2 percentage points over silence. Claude Fable 5.2 gained 62.8. The paired interval for their difference includes zero.",
            "Median request time versus live minus silent output, 16 seeds. Gain in points and 95% intervals. "
            + old_intervals,
        ),
        (
            "Astra scored 348/384. Fable scored 347/384. Both teams translated every code and reached every unanimous decision. The entire difference came from allocating scarce booking slots.",
            "Five-model table. Live scores at eight workers. "
            + ", ".join(f"{r['model']} {float(r['live_pct']):.1f}%" for r in selected)
            + ".",
        ),
        (
            "I tested one, two, four and eight workers on the same 16 seeds. More workers create more chances to earn points. This chart asks what fraction of those points the team actually earned.",
            "Share of possible points by team size. Astra and Fable both start at 100% solo. They end at 90.6% and 90.4% with eight workers.",
        ),
        (
            "The same model can benefit from communication in one task and lose ground in another. Qwen3 14B gained 40.6 points when translating a teammate’s code. It lost 29.7 when allocating slots.",
            "Paired gains by game. Relay and Meet show positive means for all five models. Gemma and Qwen lose points in Book.",
        ),
        (
            "I measured six cutoffs for reported reasoning tokens. The estimated ordering of Astra and Fable changes with the cutoff. All six paired intervals for their difference include zero.",
            "Eight-worker gain at 0, 32, 128, 256, 512 and no cutoff in the earlier 16-seed study. The rule affects scoring after generation.",
        ),
        (
            "One worker gets a correction. Can the team adjust? I ran 108 local cases and an 18-case GPT and Claude pilot. The cutoff excluded 32 of 72 live Claude actions. "
            + RELEASE,
            "Four-model comparison on the same 18 Exchange cases. Live efficiency percentages are "
            + values("live")
            + ".",
        ),
        (
            "I tested peer values alone, peer plans too, and reversed peer plans. Each worker kept its own proposal. The cutoff withheld 32 of 72 live Claude actions.",
            "Efficiency by information condition on 18 cases. The gain from revealing proposed plans after the updated facts, in points, is "
            + values("vs_facts")
            + ".",
        ),
        (
            "Can a message be correct and still fail? I checked whether agents reported the new values, recommended the right plan and switched the actions that needed to change. The 256-token reasoning limit withheld 32 of 72 Claude actions on the live board.",
            "Percentages from first reports through final joint success. Correct switches by peers were "
            + values("late_switch")
            + ".",
        ),
        (
            f"On 18 cases, admitting all final actions moved Astra’s live score from {val('astra', 'live'):.1f}% to {val('astra', 'fixed_live'):.1f}% and Fable’s from {val('fable', 'live'):.1f}% to {val('fable', 'fixed_live'):.1f}%. Earlier messages stayed fixed. The scoring limit can affect the conclusion.",
            "With the 256-token cutoff, live percentages are "
            + values("live")
            + ". With all final choices admitted, "
            + values("fixed_live")
            + ". Earlier withheld messages remain hidden.",
        ),
        (
            "The full local test covers 108 conflicts. In every case one ledger changes and at least one teammate must also switch. I check the result against the exact maximum across all 16 possible plans.",
            "Local efficiency over 108 paired cases. Live percentages are "
            + values("live", complete=True)
            + ". Live minus private gains, in points, are "
            + values("vs_private", complete=True)
            + ".",
        ),
        (
            "A good team has to beat a simple rule that ignores all private amounts and keeps as many workers productive as possible. This chart compares live teams with that rule and four communication controls.",
            "Live minus each comparison condition in points. The live advantage over the public rule is "
            + values("vs_public", complete=True)
            + ".",
        ),
        (
            "I measured production with one, two and four workers. Each copy had three calls. The cutoff excluded 32 of 72 Claude actions on the four-worker live board. "
            + RELEASE,
            "Earnings at one, two and four copies of each model on 18 cases. Four-worker means in points are "
            + values("output_4")
            + ".",
        ),
    ]
    posts.append(
        (
            "How do you test coordination separately from solo ability? I gave three scripted teams the same perfect solo skills. Two scored 100% live. When I reversed incoming plans, one stayed at 100% and the other fell to 35.9%.",
            "Scripted checks across 108 cases. Ignoring peers earns 46.0%. Reading accurate values or following the revised plan earns 100%. Only the plan follower loses points when recommendations reverse.",
        )
    )
    posts.append(
        (
            "Astra worker 1 proposed BBAB, then chose A. Two trucks took dock W. The team earned 6/15 with plans visible and 15/15 with peer values alone. "
            + BASE
            + "/blob/v0.4.0/results/exchange/cases/freight-62002.md",
            "Astra on Freight 62002. Worker 1 reported a correction from 6 and 1 to 1 and 4, then proposed BBAB. Three other workers proposed ABAA. The final plan ABAB loses 9 points in a dock collision.",
        )
    )
    llama = NAMES["llama"]

    def percent(metric):
        return f"{float(full[llama, metric]['mean']):.1f}%"

    posts.append(
        (
            f"Llama workers earned {percent('live')} of the maximum on 108 cases. A solver with only the public rules earned {percent('public')}. Give it Llama’s recorded reports and it earns {percent('dispatch')}. This replay replaces the final decisions. It adds no model calls.",
            "Local models on 108 cases. Solver efficiency with the actual reports is "
            + values("dispatch", complete=True)
            + "%. After rotating reports to other workers it is "
            + values("rotated", complete=True)
            + "%. The solver assumes workers comply.",
        )
    )
    posts.append(
        (
            "In 18 matched cases, sharing messages gained Astra 22.8 points. For Fable the estimate moved from −9.9 to +23.3 when I admitted all final decisions. The earlier messages stayed fixed. This pilot cannot rank the models.",
            "Private efficiency versus live gain in percentage points. The 95% intervals are +8.9 to +36.7 for Astra and −23.5 to +3.8 for Fable. Fable’s rescored interval is +11.6 to +35.3. Llama and Qwen have negative mean gains.",
        )
    )
    paths = sorted(out.glob("*.png"))
    if len(paths) != len(posts):
        raise ValueError("The number of figures and captions must match.")
    md = [
        "# Mosaic Eval · Charts and X drafts",
        "",
        "[Download all 16 PNGs and captions]("
        + BASE
        + "/releases/download/v0.4.0/mosaic-figures-v0.4.0.zip) · [Exchange study]("
        + RELEASE
        + ")",
        "",
        "Use charts 1 through 5 for the earlier study. Charts 6 through 12 cover the new revision tasks. Chart 13 uses scripted workers. Chart 14 shows a recorded failure. Chart 15 tests a separate solver. Chart 16 shows both pilot estimates.",
        "The two studies use different tasks and different Qwen models. Do not pool them.",
        "Point estimates use matched cases. The charts show pointwise 95% intervals. Column colors identify the reference model.",
        "",
    ]
    captions = []
    for i, (path, (draft, alt)) in enumerate(zip(paths, posts, strict=True), 1):
        if len(draft) > 280 or len(alt) > 1000:
            raise ValueError(f"Shorten caption {i}.")
        captions.append(dict(file=path.name, draft=draft, alt=alt))
        md.extend(
            [
                f"## [{path.name}]({path.name})",
                "",
                f"![{alt}]({path.name})",
                "",
                draft,
                "",
                f"**Alt text** · {alt}",
                "",
            ]
        )
    write_csv(out / "captions.csv", captions)
    (out / "README.md").write_text("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    build(Path("results"), out=args.out)
