# Mosaic Eval

**Does a model produce more useful work when it can hear its peers?**

[Hosted and local results](results/frontier/report.md) · [Replay eight workers](https://marco-trotta1.github.io/mosaic-eval/) · [Pilot results](results/report.md) · [Replication](results/confirmation/report.md) · [Factory results](results/factory/report.md) · [Run the evaluation](#run-a-local-model)

Mosaic measures teams of 1, 2, 4, and 8 copies of one language model. Factory also tests mixtures of two models.
It compares their decisions with peer messages visible, hidden, or replaced by correct reports or a feasible plan.

## Hosted and local models · Factory

**Claude Fable 5.2 produced more with accurate reports. GPT-6.3 Astra lost more when the reports were random.**
Both teams scored 93.79% of optimal output in isolation.
Accurate reports raised Claude’s output by 5.55 percentage points and Astra’s by 1.69 points.
Random reports cost Astra 14.04 points relative to isolation. They cost Claude 7.96 points.
A larger gap between accurate and random reports can reflect greater sensitivity to bad information.

| Model | Accurate % | Random % | Isolated % | Accurate minus random (pp) | Gain over isolation (pp) | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [GPT-6.3 Astra](results/frontier/astra.jsonl) | 95.48 | 79.74 | 93.79 | +15.73 | +1.69 | 6,871 | 9.35 |
| [Claude Fable 5.2](results/frontier/fable.jsonl) | 99.34 | 85.83 | 93.79 | +13.51 | +5.55 | 8,172 | 6.46 |
| [Llama 3.2 3B](results/factory/instruction/report.md) | 46.89 | 46.89 | 46.89 | 0.00 | 0.00 | 105 | 0 |
| [Gemma 3 12B](results/factory/instruction/report.md) | 93.79 | 93.79 | 93.79 | 0.00 | 0.00 | 732 | 0 |
| [Qwen3 14B](results/factory/instruction/report.md) | 93.79 | 93.79 | 93.79 | 0.00 | 0.00 | 708 | 0 |
| Always choose the specialty | 93.79 | 93.79 | 93.79 | 0.00 | 0.00 | | |

Each model answers the same 200 one-letter prompts. The scorer reuses those choices across all 256 rosters and two prompt frames.
The finite means have no roster sampling error for these decisions. Each hosted model also answers 40 repeat prompts.
See the [repeat checks and mixed teams](results/frontier/report.md) and [all request costs](results/frontier/costs.csv).

Hosted models use low reasoning effort through subscription clients. Their costs are list-price estimates for the 200 primary calls.
Local models have an eight-token cap. Their API cost excludes hardware and power.
The client settings and compute budgets differ. The [protocol](docs/frontier.md) explains how to interpret the comparison.

**Google Gemini 4 Carbon remains unscored.** The Google client required sign-in and the gateway rejected the access check.

![Share of optimal Factory output by model and roster composition](results/frontier/balance.png)

## Matched pilot · Relay, Meet and Book

**Changing the answer parser reduced the live score gap from 26 units to one.**
The strict rule requires a single letter. Astra earned 83 of 96 units and Claude earned 57.
We then accepted a single letter on the first line, including bold letters. All delivered messages stayed fixed.
Astra still earned 83 units. Claude earned 82. The teams tied on two seeds and each won one.

This check uses the first four pilot seeds. The local server enforces the output format. The hosted clients do not.
The extra parser is exploratory. Four seeds cannot establish a stable model ranking.

| Model | Live % | Silent % | Peer effect (pp) · 95% interval | Calls | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 86.5 | 32.3 | +54.2 [35.4, 72.9] | 494 | 6,028 | 19.93 |
| Claude Fable 5.2 | 59.4 | 16.7 | +42.7 [31.2, 59.4] | 498 | 5,054 | 6.99 |
| Llama 3.2 3B | 21.9 | 16.7 | +5.2 [−13.5, 33.3] | 620 | 153 | 0 |
| Gemma 3 12B | 31.2 | 19.8 | +11.5 [−8.3, 31.2] | 592 | 954 | 0 |
| Qwen3 14B | 18.8 | 17.7 | +1.0 [−5.2, 6.2] | 576 | 533 | 0 |

The table uses strict scores for eight workers. Costs cover all four team sizes and follow the Factory cost convention.
The bootstrap resamples whole seeds. Read the [individual effects](results/frontier/report.md#peer-effects-by-seed) and the [format check](results/frontier/report.md#does-formatting-change-the-result).

![Live, silent and guided output on the four matched seeds](results/frontier/messages.png)

## Original local studies

**Gemma followed a supplied plan more reliably than it formed one.** On 32 new rosters, a supplied plan raised Gemma's score from 40.23% to 88.67%.
The planner knew every worker's options. [See all 32 comparisons](results/confirmation/report.md).

**High scores can hide zero use of peer information.** In the exploratory Factory run, Gemma and Qwen each scored 93.79% of optimal output.
Both models chose their own specialty on every one of 200 views. Hiding peer skills cost them zero points.
[Inspect the recorded choices](results/factory/instruction/report.md).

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
The [confirmation plan](https://github.com/marco-trotta1/mosaic-eval/blob/9fe8e1f2216aeb2ae4722698f8e64928425db290/docs/replication.md) fixes the follow-up test before collection.

![Output per worker by team size and communication condition](results/scale.png)

The live score measures end-to-end production. The silent score measures the same model without peer messages.
The guided board supplies correct reports or a feasible plan. A worker can still misread the board.

![Paired effect of peer messages at eight copies by game](results/peers.png)

The pilot uses Ollama 0.40.22, Q4_K_M weights, and one Apple M5. Hardware and electricity costs are unknown.
Each worker gets two calls with eight output tokens each. The token and call limits approximate a compute budget.
The games measure one round of structured communication. They cannot establish how companies or long projects scale.

## What replicated?

On [32 new Book rosters](results/confirmation/report.md), Gemma scored **40.23% with peer proposals and 88.67% with a feasible plan**.
The gain was 48.44 percentage points. The paired 95% interval was 40.62 to 55.86 points.
Guidance won on 30 rosters, tied on two, and lost on none. The two-sided sign test gave p = 1.86 × 10⁻⁹.
This follow-up used 768 local requests at a median of 766 ms per call and USD 0 in API charges.

![All 32 live and guided booking scores](results/confirmation/booking.png)

The planner saw all private options. This result measures how well one model uses a supplied plan in one game.
It leaves open whether the model can discover that plan or coordinate over several rounds.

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

## How much does the answer format matter?

The original task requires a one-letter JSON string. Its eight-token cap leaves little room for reasoning.
[Removing that constraint](results/factory/probe/report.md) produced zero scorable answers in 120 attempts.
[Adding an explicit one-letter instruction](results/factory/direct/report.md) produced 120 scorable answers. Of these, 51 differed from the original decisions.
These two comparisons motivated an [exploratory follow-up](results/factory/instruction/report.md).

| Model | Accurate reports | Random reports | Difference (pp) | Invalid replies | p50 per call |
| --- | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 46.89% | 46.89% | 0.00 | 3/200 | 105 ms |
| Gemma 3 12B | 93.79% | 93.79% | 0.00 | 0/200 | 732 ms |
| Qwen3 14B | 93.79% | 93.79% | 0.00 | 0/200 | 708 ms |

The same finite roster distribution and local API cost apply. The prompt and output format change together in this table.
In 40 matched views per model, adding the instruction alone changed 18 Gemma decisions and 22 Qwen decisions.
With the instruction present, restoring the JSON constraint changed none of those two models' decisions.
The original fixed choices depend on the interface. They do not establish a general inability to coordinate.

The replay lets you switch between the original and exploratory formats on the same roster.

## Run a hosted model

Use the [client instructions](docs/frontier.md#reproduction) for OpenAI, Anthropic or Google. Review the account limits before making requests.

## Run a local model

Use Python 3.13.5 to match the pilot. Start Ollama and install the model you want to test.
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

## Verify the release offline

Use Python 3.13.5 and the dependencies above. No model server is necessary for replay.
The hosted comparison adds 1,474 completed calls, including two controls and 80 repeat checks. It excludes the separate calibration logs.
The original local release contains 9,289 physical model requests. This total excludes setup checks and includes the response experiments.
It counts neither cached prompt reuse nor calculated roster outcomes as additional requests.

```sh
.venv/bin/python verify.py
```

The verifier rebuilds the reports, trial scores, cost tables, comparisons, and interactive decision tables.
It compares each file with the published copy. Add `--figures` to compare PNG bytes on a matching platform.
See the [data guide](docs/data.md) for the collection commands and interpretation limits.

## Citation

Alex Imas, Andrew Koh, and Shane Legg. [Organizing Intelligence](https://arxiv.org/abs/2611.05417). 2026. arXiv:2611.05417.

This independent benchmark uses original games. The [MIT license](LICENSE) covers our code. Model weights and the paper have separate terms.
The [replay interface](web/README.md) bundles the UI SDK under the [Apache License 2.0](docs/ui-sdk-LICENSE.txt).
