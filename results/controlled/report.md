# What changes when eight workers share their decisions?

[Protocol](../../docs/controlled.md) · [Results](summary.csv) · [All graphics and captions](social/thread.md) · [Raw data](./) · [Older experiments](../../README.md#hosted-and-local-models--factory)

Each team plays Relay, Meet and Book on the same 16 seeds. Each worker gets a private card.
A live board shows all eight messages. A silent board shows only the worker’s own message.
A guided board supplies accurate messages or a complete booking plan.

**Peer effect** measures the change in output from the silent board to the live board.
Each seed contributes up to 24 units per board. The three games have equal weight.
A higher effect can reflect a lower silent score. Check both scores before comparing models.

![Eight-worker gains with paired intervals](social/01-peer-effect.png)

## Eight workers

| Model | Solo % | Silent % | Live % | Guided % | Peer effect (pp) · 95% CI | Calls | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [GPT-6.3 Astra](astra.jsonl) | 100.0 | 29.4 | 90.6 | 100.0 | +61.2 [53.4, 68.5] | 1,939 | 5,893 | 81.67 |
| [Claude Fable 5.2](fable.jsonl) | 100.0 | 27.6 | 90.4 | 100.0 | +62.8 [53.4, 71.9] | 1,917 | 2,921 | 29.02 |
| [Llama 3.2 3B](llama.jsonl) | 45.8 | 19.5 | 23.4 | 33.3 | +3.9 [-0.5, 9.1] | 2,383 | 703 | 0.00 |
| [Gemma 3 12B](gemma.jsonl) | 79.2 | 30.7 | 39.1 | 52.9 | +8.3 [-1.0, 18.0] | 2,251 | 4,171 | 0.00 |
| [Qwen3 14B](qwen.jsonl) | 81.2 | 27.9 | 39.8 | 58.9 | +12.0 [4.9, 19.8] | 2,108 | 2,499 | 0.00 |

Solo uses one worker on the live board. All other scores use eight workers and 384 available units per model and board.
The independent rule earns 26.8 [18.2, 35.7]% without model calls.
It translates its own code, avoids its own veto and selects the first allowed slot.

Costs and request times cover all four team sizes in the primary schedule.
Hosted USD values estimate list prices. Actual subscription charges are unknown.
Local API costs exclude hardware and power. The [cost table](costs.csv) separates controls and additional boards.

Astra minus Fable on the peer effect is **-1.56 pp** (95% interval -6.25 to 2.86).
Astra wins 7 seeds, ties 1 and loses 8. The two-sided Holm-adjusted p-value is 1.
The sample covers public game seeds. It cannot establish a general model ranking.
A wide interval that crosses zero leaves both directions possible.
Google Gemini 4 Carbon remains unscored.

## Which tasks explain the effect?

Relay requires one correct translation per worker. Meet requires all eight workers to agree on the correct site.
Book gives credit only for eligible slots without collisions. Values show the peer effect in points.

| Model | Relay | Meet | Book |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | +86.7 [81.2, 91.4] | +68.8 [43.8, 87.5] | +28.1 [22.7, 34.4] |
| Claude Fable 5.2 | +88.3 [82.8, 93.8] | +68.8 [43.8, 87.5] | +31.2 [20.3, 43.8] |
| Llama 3.2 3B | +2.3 [-7.8, 12.5] | +6.2 [0.0, 18.8] | +3.1 [-7.8, 11.7] |
| Gemma 3 12B | +21.9 [15.6, 28.9] | +25.0 [6.2, 50.0] | -21.9 [-35.9, -8.6] |
| Qwen3 14B | +40.6 [33.6, 47.7] | +25.0 [6.2, 50.0] | -29.7 [-40.6, -18.0] |

Each game offers 128 units per board at size eight. Counts below follow the same order for every game.
Each cell gives silent / live / guided units.

| Model | Relay | Meet | Book |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | 17 / 128 / 128 | 40 / 128 / 128 | 56 / 92 / 128 |
| Claude Fable 5.2 | 15 / 128 / 128 | 40 / 128 / 128 | 51 / 91 / 128 |
| Llama 3.2 3B | 19 / 22 / 21 | 16 / 24 / 24 | 40 / 44 / 83 |
| Gemma 3 12B | 15 / 43 / 54 | 32 / 64 / 56 | 71 / 43 / 93 |
| Qwen3 14B | 11 / 63 / 63 | 32 / 64 / 96 | 64 / 26 / 67 |

### Live output by team size

Values give the percentage of available units. The last column gives the change in peer effect per doubling from two to eight workers.

| Model | 1 | 2 | 4 | 8 | pp per doubling |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 99.0 [96.9, 100.0] | 90.6 [88.0, 93.5] | +11.8 [7.2, 16.7] |
| Claude Fable 5.2 | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 96.9 [94.3, 99.0] | 90.4 [87.8, 93.2] | +13.7 [8.6, 19.1] |
| Llama 3.2 3B | 45.8 [35.4, 56.2] | 43.8 [36.5, 52.1] | 35.9 [28.1, 44.3] | 23.4 [16.7, 31.0] | +0.4 [-3.6, 4.6] |
| Gemma 3 12B | 79.2 [66.7, 91.7] | 56.2 [45.8, 66.7] | 60.4 [48.4, 72.4] | 39.1 [28.9, 48.4] | +1.0 [-5.5, 7.6] |
| Qwen3 14B | 81.2 [72.9, 89.6] | 70.8 [60.4, 80.2] | 63.0 [53.1, 72.9] | 39.8 [29.7, 50.0] | -3.9 [-9.1, 1.4] |

[All estimates by game, board and team size](estimates.csv) · [All primary trials](trials.csv)

## How much does the answer contract matter?

All five models use one required JSON field with a choice from A through H.
The earlier hosted pilot used free text. The original local study used a constrained JSON string.
Compare live units on the overlapping seeds only. The first-line score reinterprets earlier actions with the original messages fixed.
We changed the prompt, output contract and budget together. The difference cannot isolate a formatting effect.

| Model | Seeds | Possible | Old strict | Old first line | New JSON | Change vs strict (pp) · 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 4 | 96 | 83 | 83 | 88 | +5.2 [0.0, 15.6] |
| Claude Fable 5.2 | 4 | 96 | 57 | 82 | 81 | +25.0 [8.3, 35.4] |
| Llama 3.2 3B | 16 | 384 | 86 |  | 90 | +1.0 [-10.7, 12.5] |
| Gemma 3 12B | 16 | 384 | 83 |  | 150 | +17.4 [8.3, 27.6] |
| Qwen3 14B | 16 | 384 | 70 |  | 153 | +21.6 [11.7, 31.5] |

[Matched earlier results](previous.csv) · [Earlier parser check](../frontier/format.csv)

## Reasoning and format checks

Across 10,890 calls, 0 failed the answer contract or stopped early. 7 exceeded the 256-token threshold.
Both hosted models use low effort. The primary rule accepts at most 256 reported reasoning tokens per request.
A failed message becomes a question mark before the team acts. A failed action earns zero credit.
The rule applies after generation. It does not equalize provider compute.
In Book, removing a choice can prevent a collision. A tighter cutoff can raise the score.
Local zeros mean that the client reports no separate reasoning stream.

| Primary schedule | Calls | Invalid format or stop | With reasoning | p95 reasoning tokens | Over 256 | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 1939 | 0 | 809 | 16 | 0 | 45,290 |
| Claude Fable 5.2 | 1917 | 0 | 323 | 80 | 7 | 4,762 |
| Llama 3.2 3B | 2383 | 0 | 0 | 0 | 0 | 815 |
| Gemma 3 12B | 2251 | 0 | 0 | 0 | 0 | 5,622 |
| Qwen3 14B | 2108 | 0 | 0 | 0 | 0 | 3,104 |

The sensitivity check holds the instruction fixed and changes which replies count.
Each row uses 384 message slots and 384 action slots per board at size eight.
Missing counts include all rejected responses. A changed message can change later decisions.
The runner obtains new responses for changed prompts. It never removes a trial.

| Model | Limit | Missing messages | Missing live actions | Live % | Silent % | Peer effect (pp) · 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 256 | 0 | 0 | 90.6 | 29.4 | +61.2 [53.4, 68.5] |
| GPT-6.3 Astra | all | 0 | 0 | 90.6 | 29.4 | +61.2 [53.4, 68.5] |
| GPT-6.3 Astra | 512 | 0 | 0 | 90.6 | 29.4 | +61.2 [53.4, 68.5] |
| GPT-6.3 Astra | 128 | 0 | 0 | 90.6 | 29.4 | +61.2 [53.4, 68.5] |
| GPT-6.3 Astra | 32 | 0 | 3 | 90.6 | 29.4 | +61.2 [53.4, 68.5] |
| GPT-6.3 Astra | 0 | 73 | 113 | 61.2 | 2.9 | +58.3 [51.6, 64.6] |
| Claude Fable 5.2 | 256 | 0 | 3 | 90.4 | 27.6 | +62.8 [53.4, 71.9] |
| Claude Fable 5.2 | all | 0 | 0 | 90.1 | 27.6 | +62.5 [53.1, 71.6] |
| Claude Fable 5.2 | 512 | 0 | 0 | 90.1 | 27.6 | +62.5 [53.1, 71.6] |
| Claude Fable 5.2 | 128 | 0 | 16 | 89.6 | 25.5 | +64.1 [56.0, 71.6] |
| Claude Fable 5.2 | 32 | 0 | 33 | 76.0 | 23.2 | +52.9 [43.2, 62.5] |
| Claude Fable 5.2 | 0 | 0 | 33 | 76.0 | 21.6 | +54.4 [44.3, 64.3] |

The local scores stay fixed across cutoffs. The label “all” removes the cutoff.
[All cutoffs](budgets.csv) · [Trials for all cutoffs](budget-trials.csv)

### Does the gap depend on the cutoff?

Compare the peer effect for Astra with the effect for Fable. Positive values favor Astra.
Each change uses the same 16 seeds as the primary comparison. The intervals are descriptive.

| Limit | Astra minus Fable (pp) · 95% CI | Change from 256 (pp) · 95% CI |
| --- | ---: | ---: |
| 256 | -1.6 [-6.2, 2.9] | +0.0 [0.0, 0.0] |
| all | -1.3 [-6.0, 3.4] | +0.3 [-0.5, 1.0] |
| 512 | -1.3 [-6.0, 3.4] | +0.3 [-0.5, 1.0] |
| 128 | -2.9 [-7.0, 1.0] | -1.3 [-6.5, 2.3] |
| 32 | +8.3 [-0.8, 17.4] | +9.9 [-0.5, 19.5] |
| 0 | +3.9 [-9.4, 16.1] | +5.5 [-8.1, 18.8] |

The paired interval for the gap includes zero in 6 of 6 conditions.
At zero, rejected actions can reduce both live and silent scores. Compare the levels as well as the difference.
[Paired changes at each cutoff](budget-gaps.csv)

## Does the result hold across seeds?

The first four seeds appeared in the hosted pilot. The next 12 are new to the hosted comparison.
The local models previously ran on all 16 seeds. Each cell gives the live advantage in percentage points.

| Model | First 4 | Next 12 | All 16 |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | +56.2 | +62.8 | +61.2 |
| Claude Fable 5.2 | +52.1 | +66.3 | +62.8 |
| Llama 3.2 3B | +4.2 | +3.8 | +3.9 |
| Gemma 3 12B | +6.2 | +9.0 | +8.3 |
| Qwen3 14B | +16.7 | +10.4 | +12.0 |

| Seed | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Gemma 3 12B | Qwen3 14B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1101 | +66.7 | +62.5 | +8.3 | +8.3 | +0.0 |
| 1102 | +33.3 | +41.7 | -4.2 | +41.7 | +12.5 |
| 1103 | +45.8 | +29.2 | +12.5 | -8.3 | +16.7 |
| 1104 | +79.2 | +75.0 | +0.0 | -16.7 | +37.5 |
| 1105 | +75.0 | +66.7 | -8.3 | +41.7 | +12.5 |
| 1106 | +37.5 | +45.8 | -12.5 | +4.2 | +12.5 |
| 1107 | +58.3 | +58.3 | +4.2 | +20.8 | +29.2 |
| 1108 | +41.7 | +33.3 | +8.3 | +8.3 | +16.7 |
| 1109 | +75.0 | +87.5 | +4.2 | -8.3 | +4.2 |
| 1110 | +66.7 | +75.0 | +4.2 | -8.3 | -8.3 |
| 1111 | +75.0 | +70.8 | +0.0 | +4.2 | +0.0 |
| 1112 | +70.8 | +87.5 | +0.0 | -12.5 | -8.3 |
| 1113 | +75.0 | +91.7 | +4.2 | +8.3 | +37.5 |
| 1114 | +70.8 | +75.0 | +0.0 | +25.0 | +33.3 |
| 1115 | +66.7 | +58.3 | +33.3 | +37.5 | -4.2 |
| 1116 | +41.7 | +45.8 | +8.3 | -12.5 | +0.0 |

[Seed totals and effects](per-seed.csv)

## Paired comparisons

Subtract the second model’s effect from the first on each seed. W, T and L count wins, ties and losses for the first model.
All intervals use 10,000 paired bootstrap samples of whole seeds. They give pointwise 95% coverage estimates.
The exact test enumerates all 65,536 sign assignments under exchangeability. Holm adjusts the ten two-sided p-values.
Reuse of identical prompts can link seeds. These intervals omit variation across reruns, clients and task generators.

| First | Second | Gap (pp) · 95% CI | W / T / L | Exact p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | Claude Fable 5.2 | -1.6 [-6.2, 2.9] | 7 / 1 / 8 | 0.60046 | 1 |
| GPT-6.3 Astra | Llama 3.2 3B | +57.3 [48.4, 65.9] | 16 / 0 / 0 | 3.0518e-05 | 0.00030518 |
| GPT-6.3 Astra | Gemma 3 12B | +52.9 [39.8, 65.4] | 15 / 0 / 1 | 6.1035e-05 | 0.00036621 |
| GPT-6.3 Astra | Qwen3 14B | +49.2 [39.3, 59.1] | 16 / 0 / 0 | 3.0518e-05 | 0.00030518 |
| Claude Fable 5.2 | Llama 3.2 3B | +58.9 [47.7, 69.5] | 16 / 0 / 0 | 3.0518e-05 | 0.00030518 |
| Claude Fable 5.2 | Gemma 3 12B | +54.4 [40.1, 69.0] | 15 / 1 / 0 | 6.1035e-05 | 0.00036621 |
| Claude Fable 5.2 | Qwen3 14B | +50.8 [39.3, 62.2] | 16 / 0 / 0 | 3.0518e-05 | 0.00030518 |
| Llama 3.2 3B | Gemma 3 12B | -4.4 [-15.4, 5.7] | 6 / 2 / 8 | 0.46106 | 1 |
| Llama 3.2 3B | Qwen3 14B | -8.1 [-17.4, 1.8] | 5 / 2 / 9 | 0.15173 | 0.60693 |
| Gemma 3 12B | Qwen3 14B | -3.6 [-15.1, 7.3] | 5 / 1 / 10 | 0.57715 | 1 |

[Full precision](contrasts.csv) · [Run the study](../../docs/controlled.md#reproduce)
