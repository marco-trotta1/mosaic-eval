# Mosaic Eval

**Does a model produce more useful work when it can hear its peers?**

[Replay eight workers](https://marco-trotta1.github.io/mosaic-eval/) · [Pilot results](results/report.md) · [Factory results](results/factory/report.md) · [Run the evaluation](#run-a-local-model)

Mosaic measures teams of 1, 2, 4, and 8 copies of one language model.
It compares their decisions with peer messages visible, hidden, or replaced by correct reports or a feasible plan.

The design follows the measurement proposal in [Organizing Intelligence, §8](https://arxiv.org/pdf/2611.05417#page=54) by Alex Imas, Andrew Koh, and Shane Legg.
The [protocol](docs/protocol.md) defines the games, interventions, estimates, and limits.

| Game | Private information | One unit of output |
| --- | --- | --- |
| Relay | A revision log and a local lookup table | Translate the previous worker's true code |
| Meet | One veto per worker | Everyone selects the first site that survives all vetoes |
| Book | Two eligible slots per worker | Take an eligible slot without a collision |

## Pilot results

[Full tables](results/report.md) · [Trial scores](results/trials.csv) · [Estimates](results/estimates.csv) · [Costs](results/costs.csv)

Each model plays three games on 16 seeds. The peer effect compares the same eight workers with peer messages visible and hidden.
Brackets give a 95% paired bootstrap interval in percentage points.

| Model | Solo | Eight live | Eight silent | Peer effect (pp) | p50 per call | Local API |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Llama 3.2 3B](results/llama.jsonl) | 47.9% | 22.4% | 15.1% | +7.3 [−0.5, +16.7] | 175 ms | $0 |
| [Gemma 3 12B](results/gemma.jsonl) | 52.1% | 21.6% | 13.5% | +8.1 [+0.8, +15.9] | 915 ms | $0 |
| [Qwen3 14B](results/qwen.jsonl) | 35.4% | 18.2% | 16.9% | +1.3 [−1.0, +3.9] | 561 ms | $0 |

**The pilot does not resolve a winner.** All three adjusted intervals for differences between models include zero.
The clearest contrast appears inside Book. All 128 Gemma choices were eligible, but 90 workers collided.
Gemma scored 29.7% on peer proposals and 87.5% with a supplied assignment.
See the [confirmation plan](docs/replication.md) for the fresh-seed test.

![Output per worker by team size and communication condition](results/scale.png)

The live score measures end-to-end production. The silent score measures the same model without peer messages.
The guided board supplies correct reports or a feasible plan. A worker can still misread the board.

![Paired effect of peer messages at eight copies by game](results/peers.png)

The pilot uses Ollama 0.40.22, Q4_K_M weights, and one Apple M5. Hardware and electricity costs are unknown.
Each worker gets two calls with eight output tokens each. The token and call limits approximate a compute budget.
The games measure one round of structured communication. They cannot establish how companies or long projects scale.

## Factory · the fixed workload study

[Prospective study plan](docs/factory.md) · [Frozen prompts](https://github.com/marco-trotta1/mosaic-eval/tree/14f59bf4e245048eba1bb21365b905ec4441da1d/factory)

Factory holds the roster and workload fixed while it changes who shares information.
Eight workers choose between two complementary jobs. The team earns the harmonic mean of the two totals.
The scorer compares each team's choices with the best of all 256 possible assignments.
Each model supplies 200 decisions and 40 repeat checks. The scorer reuses the decisions across all rosters and report masks.

**A mixed team can look coordinated while ignoring everyone.**
Gemma chose A on 200 of 200 primary prompts. Qwen chose B on 200 of 200.
Each homogeneous team earned zero. Four copies of each model reached 80.34% of the optimum.
A fixed four-A, four-B rule reached exactly the same 80.34% without reading a report.

| Policy | Accurate reports | Random reports | Difference (pp) | p50 per call | Local API |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Llama 3.2 3B](results/factory/llama.jsonl) | 10.67% | 7.71% | +2.96 | 143 ms | $0 |
| [Gemma 3 12B](results/factory/gemma.jsonl) | 0.00% | 0.00% | 0.00 | 828 ms | $0 |
| [Qwen3 14B](results/factory/qwen.jsonl) | 0.00% | 0.00% | 0.00 | 570 ms | $0 |
| Always choose the specialty | 93.79% | 93.79% | 0.00 | | |
| Optimize within the group | 100.00% | 87.36% | +12.64 | | |

Each score averages all 256 rosters under two prompts at full visibility.
These finite means have no roster sampling error for the recorded decisions.
Llama's effect was +5.93 points with the formula and 0.00 with the example. Treat these as results for these specific prompts.
The [full report](results/factory/report.md) includes all model pairs, a second roster distribution, and the repeat checks.

[Try the replay](https://marco-trotta1.github.io/mosaic-eval/). Change the skill reports, then inspect the decisions for individual workers.
The page reads the saved responses. It makes no model calls.

![Factory scores by visibility and report accuracy](results/factory/factory.png)

## Run a local model

Use Python 3.11 or later. Start Ollama and install the model you want to test.
The runner uses only the Python standard library. It connects to the local server.

```sh
python3 -m mosaic.run llama3.2:3b scratch/llama.jsonl --seeds 2401 2402
python3 -m factory.run llama3.2:3b scratch/factory.jsonl
```

Use the exact installed model tag. Omit `--seeds` for the 16 pilot seeds.
Repeat the command to resume an interrupted log. Keep separate logs for different models or settings.

## Score a run

The audit uses the standard library. The plots and tests use the pinned dependencies.

```sh
python3 -m mosaic.audit scratch/llama.jsonl
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m mosaic.report scratch/llama.jsonl --out scratch/summary
.venv/bin/python -m factory.report scratch/factory.jsonl --out scratch/production
```

Pass multiple log paths before `--out` to compare models on the same seeds.
The [data guide](docs/data.md) explains the raw logs and the generated tables.

## Reproduce the results offline

Use Python 3.13.5 and the dependencies above. No model server is necessary for replay.

```sh
.venv/bin/python -m mosaic.audit results/*.jsonl
.venv/bin/python -m mosaic.report results/llama.jsonl results/gemma.jsonl results/qwen.jsonl --out scratch/replay
diff results/estimates.csv scratch/replay/estimates.csv
```

## Citation

Alex Imas, Andrew Koh, and Shane Legg. [Organizing Intelligence](https://arxiv.org/abs/2611.05417). 2026. arXiv:2611.05417.

This independent benchmark uses original games. The [MIT license](LICENSE) covers our code. Model weights and the paper have separate terms.
The [replay interface](web/README.md) bundles the UI SDK under the [Apache License 2.0](docs/ui-sdk-LICENSE.txt).
