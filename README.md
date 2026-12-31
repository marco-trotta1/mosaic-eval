# Mosaic Eval

**Does a model produce more useful work when it can hear its peers?**

[16-seed results](results/controlled/report.md) · [Graphics for X](results/controlled/social/thread.md) · [Factory comparison](results/frontier/report.md) · [Replay eight workers](https://marco-trotta1.github.io/mosaic-eval/) · [Pilot results](results/report.md) · [Replication](results/confirmation/report.md) · [Factory results](results/factory/report.md) · [Run the evaluation](#run-a-local-model)

Mosaic measures teams of 1, 2, 4, and 8 copies of one language model. Factory also tests mixtures of two models.
It compares their decisions with peer messages visible, hidden, or replaced by correct reports or a feasible plan.

## Sharing information · 16 paired seeds

**Astra earned 348 of 384 live units. Fable earned 347.** Both teams earned 128 of 128 in Relay and another 128 in Meet.
In Book, Astra filled 92 slots and Fable filled 91. Both filled all 128 slots with a supplied plan.

The main comparison measures how much output changes when workers can see each other’s messages.
The silent board shows only the worker’s own message. The live board shows all messages.
The guided board gives correct reports or a feasible plan.

![Eight-worker gain from sharing messages and median request time, with 95% paired intervals](results/figures/01-coordination.png)

[Comparison table](results/figures/02-models.png) · [Team size](results/figures/03-scale.png) · [Task breakdown](results/figures/04-tasks.png) · [Reasoning cutoffs](results/figures/05-cutoffs.png)

| Model | Solo % | Silent % | Live % | Guided % | Peer effect (pp) · 95% CI | Calls | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [GPT-6.3 Astra](results/controlled/astra.jsonl) | 100.0 | 29.4 | 90.6 | 100.0 | +61.2 [53.4, 68.5] | 1,939 | 5,893 | 81.67 |
| [Claude Fable 5.2](results/controlled/fable.jsonl) | 100.0 | 27.6 | 90.4 | 100.0 | +62.8 [53.4, 71.9] | 1,917 | 2,921 | 29.02 |
| [Llama 3.2 3B](results/controlled/llama.jsonl) | 45.8 | 19.5 | 23.4 | 33.3 | +3.9 [-0.5, 9.1] | 2,383 | 703 | 0.00 |
| [Gemma 3 12B](results/controlled/gemma.jsonl) | 79.2 | 30.7 | 39.1 | 52.9 | +8.3 [-1.0, 18.0] | 2,251 | 4,171 | 0.00 |
| [Qwen3 14B](results/controlled/qwen.jsonl) | 81.2 | 27.9 | 39.8 | 58.9 | +12.0 [4.9, 19.8] | 2,108 | 2,499 | 0.00 |

Solo uses one worker. The other conditions use eight workers on the same cards.
The peer effect equals live output minus silent output. The 95% intervals resample the 16 seeds together across all conditions.
The independent rule earns 103 of 384 units (26.8%) without model calls. It uses only private information.

**The study does not resolve a winner between the hosted models.**
Astra’s peer effect minus Fable’s was −1.56 percentage points (95% interval −6.25 to +2.86).
Astra gained more on seven seeds. Fable gained more on eight. They tied on one.

**The game matters.** With peer messages, Qwen earned 63 Relay units instead of 11.
Its Book score fell from 64 to 26 units.
[See the game estimates and intervals](results/controlled/report.md#which-tasks-explain-the-effect).

All five models made fresh choices using the same one-field JSON schema.
Both hosted models used low reasoning effort. We withheld replies above 256 reported reasoning tokens before delivery or scoring.
The clients report counts after generation. This controls credit and information flow. Provider computation can differ.
At 32 tokens, the estimated gap favors Astra by 8.33 points. Without a cutoff, it favors Fable by 1.30 points.
All six [paired intervals](results/controlled/report.md#does-the-gap-depend-on-the-cutoff) for the gap include zero.

Latency and USD cover primary requests at all four team sizes.
Hosted prices estimate list rates. Actual subscription charges are unknown. Local API costs exclude hardware and power.

[Full study](results/controlled/report.md) · [Protocol](docs/controlled.md) · [Paired seeds](results/controlled/per-seed.csv) · [Budget checks](results/controlled/budgets.csv) · [Download eight graphics and captions](https://github.com/marco-trotta1/mosaic-eval/releases/download/v0.3.0/mosaic-x-v0.3.0.zip)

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

## Earlier four-seed pilot · Relay, Meet and Book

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

Review the account limits before making requests.
Use the [controlled protocol](docs/controlled.md#reproduce) for the 16-seed study.
The [earlier instructions](docs/frontier.md#reproduction) cover the four-seed pilot and Factory.

## Run a local model

Use the [controlled protocol](docs/controlled.md#reproduce) to reproduce the five-model comparison.
For the original pilot, use Python 3.13.5. Start Ollama and install the model you want to test.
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
The controlled study includes 10,890 recorded calls. It uses 10,598 primary requests, 282 additional board requests and ten controls.
All replies matched the schema. Seven Claude replies exceeded 256 reported reasoning tokens. Three affected eight-worker live choices.
Together the two hosted clients recorded USD 121.57 at list rates, including additional boards and controls.
The earlier hosted comparison contains 1,474 completed calls, including two controls and 80 repeat checks. It excludes the separate calibration logs.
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

The charts use [Inter](figures/fonts/README.md) under the SIL Open Font License.
This independent benchmark uses original games. The [MIT license](LICENSE) covers our code. Model weights and the paper have separate terms.
The [replay interface](web/README.md) bundles the UI SDK under the [Apache License 2.0](docs/ui-sdk-LICENSE.txt).
