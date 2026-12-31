"""Regenerate the five-model comparison from the released 16-seed observations."""

from .chart import Plot, matrix, read

MODELS = dict(
    astra="GPT-6.3 Astra",
    fable="Claude Fable 5.2",
    gemma="Gemma 3 12B",
    llama="Llama 3.2 3B",
    qwen="Qwen3 14B",
)
COLUMNS = ["GPT-6.3|Astra", "Claude|Fable 5.2", "Gemma 3|12B", "Llama 3.2|3B", "Qwen3|14B"]
NOTE = "16 paired seeds  ·  Relay, Meet and Book  ·  Cutoff at 256 reported reasoning tokens"


def build(src, out):
    out.mkdir(parents=True, exist_ok=True)
    data = {r["model"]: r for r in read(src / "summary.csv")}
    stats = {
        (r["model"], r["task"], int(r["size"]), r["metric"]): tuple(
            float(r[k]) for k in ("estimate", "low", "high")
        )
        for r in read(src / "estimates.csv")
    }
    p = Plot(
        "Mosaic Eval  ·  Gain from sharing information",
        names=MODELS,
        metric="Live minus silent output (percentage points)",
        labels=[(i / 7, str(i)) for i in range(8)],
        ticks=range(-10, 81, 10),
        bounds=(-10, 80),
        note=NOTE,
        xlabel="Median request time in seconds across team sizes",
    )
    for k, name in MODELS.items():
        p.dot(
            k, float(data[name]["p50_ms"]) / 7000, stats[name, "all", 8, "peer_pp"], name, left=k == "astra"
        )
    p.save(out / "01-coordination.png")

    def row(label, metric, unit="%", *, task="all", size=8, show=True):
        numbers = [stats[name, task, size, metric][0] for name in MODELS.values()]
        cells = [f"{v:+.1f}" if unit == "pp" else f"{v:.1f}%" for v in numbers]
        return label, unit, cells, numbers if show else None

    def cost(label, unit, key, fmt):
        return (label, unit, [format(float(data[name][key]), fmt) for name in MODELS.values()], None)

    matrix(
        out / "02-models.png",
        title="Mosaic Eval  ·  Five models on 16 paired seeds",
        models=COLUMNS,
        sections=[
            (
                "Output",
                [
                    row("Solo", "live_pct", size=1),
                    row("Eight workers, silent", "silent_pct"),
                    row("Eight workers, live", "live_pct"),
                    row("Supplied plan", "guided_pct"),
                ],
            ),
            (
                "Peer effect",
                [
                    row("All three tasks", "peer_pp", "pp"),
                    *[row(t.title(), "peer_pp", "pp", task=t) for t in ("relay", "meet", "book")],
                ],
            ),
            (
                "Live teams",
                [row("Two workers", "live_pct", size=2), row("Four workers", "live_pct", size=4)],
            ),
            (
                "Requests",
                [
                    cost("Primary calls", "count", "calls", ",.0f"),
                    cost("Median latency", "ms", "p50_ms", ",.0f"),
                    cost("Listed cost", "USD", "usd", ",.2f"),
                ],
            ),
        ],
        note="Blue marks the reference column. Bold marks row highs. Local API cost excludes hardware and power.",
    )
    for is_task in (False, True):
        labels = ["Relay", "Meet", "Book"] if is_task else ["1", "2", "4", "8"]
        p = Plot(
            "Mosaic Eval  ·  Where does sharing help?"
            if is_task
            else "Mosaic Eval  ·  Output as teams grow",
            names=MODELS,
            legend=MODELS,
            metric="Live minus silent output (percentage points)"
            if is_task
            else "Share of available output (%)",
            labels=[((i + 0.5) / len(labels), label) for i, label in enumerate(labels)],
            ticks=range(-40, 101, 20) if is_task else range(0, 101, 20),
            bounds=(-45, 105) if is_task else (-4, 105),
            note=NOTE,
            xlabel="Eight workers per team" if is_task else "Workers per team",
        )
        for i, label in enumerate(labels):
            for j, (k, name) in enumerate(MODELS.items()):
                v = (
                    stats[name, label.lower(), 8, "peer_pp"]
                    if is_task
                    else stats[name, "all", int(label), "live_pct"]
                )
                p.dot(k, (i + 0.5 + (j - 2) * 0.149) / len(labels), v, r=14)
        p.save(out / ("04-tasks.png" if is_task else "03-scale.png"))
    caps = ["0", "32", "128", "256", "512", "all"]
    limits = {(r["model"], r["budget"]): r for r in read(src / "budgets.csv")}
    p = Plot(
        "Mosaic Eval  ·  Reasoning cutoffs and peer effects",
        names=["astra", "fable"],
        legend=MODELS,
        metric="Live minus silent output (percentage points)",
        labels=[((i + 0.5) / 6, x if x != "all" else "None") for i, x in enumerate(caps)],
        ticks=range(30, 81, 10),
        bounds=(30, 80),
        xlabel="Maximum reported reasoning tokens per accepted reply",
        note="Eight workers  ·  16 seeds  ·  Cutoffs apply after generation. Actual provider computation can differ.",
    )
    for i, cap in enumerate(caps):
        for k, j in (("astra", -1), ("fable", 1)):
            r = limits[MODELS[k], cap]
            p.dot(k, (i + 0.5 + 0.103 * j) / 6, tuple(float(r[n]) for n in ("peer_pp", "low", "high")))
    p.save(out / "05-cutoffs.png")
