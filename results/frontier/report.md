# Hosted and local models in Factory

Eight workers choose jobs. How much does accurate information about the other workers help?
Each entry gives the mean percentage of optimal output across 256 rosters and two prompt frames.
Random reports preserve a worker’s own specialty. The effect subtracts random from accurate at full visibility.
Isolated workers see only their own skill. The team still has eight workers.

[Method and limits](../../docs/frontier.md) · [Replay](https://marco-trotta1.github.io/mosaic-eval/) · [Recorded decisions](./) · [All costs](costs.csv)

![Output and effect of accurate reports](reports.png)

| Policy | Accurate % | Random % | Effect (pp) | Isolated % | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 95.48 | 79.74 | +15.73 | 93.79 | 6871 | 9.35 |
| Claude Fable 5.2 | 99.34 | 85.83 | +13.51 | 93.79 | 8172 | 6.46 |
| Llama 3.2 3B | 46.89 | 46.89 | +0.00 | 46.89 | 105 | 0.00 |
| Gemma 3 12B | 93.79 | 93.79 | +0.00 | 93.79 | 732 | 0.00 |
| Qwen3 14B | 93.79 | 93.79 | +0.00 | 93.79 | 708 | 0.00 |
| Specialist | 93.79 | 93.79 | +0.00 | 93.79 |  |  |
| Group optimum | 100.00 | 87.36 | +12.64 | 93.79 |  |  |

Each model contributes 200 primary calls. The controls and the repeat checks have separate rows in the cost file.
Hosted subscription rows show list-price equivalents. Actual subscription charges are unknown.
Local rows show API charges only. The prompts match, but the clients and reasoning budgets differ.
The two rules use no model calls. The specialist always chooses the stronger job.
The group optimum maximizes output within the visible group.

## Does a large effect mean better coordination?

The accurate-minus-random effect has two parts. The first measures the gain from accurate reports over isolation.
The second measures the loss when random reports replace isolation. A large loss can inflate the main effect.
Isolation also changes the group size in the prompt. It preserves the eight-person workload.

| Policy | Gain over isolation (pp) | Loss from random reports (pp) | Sum (pp) |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | +1.69 | +14.04 | +15.73 |
| Claude Fable 5.2 | +5.55 | +7.96 | +13.51 |
| Llama 3.2 3B | +0.00 | +0.00 | +0.00 |
| Gemma 3 12B | +0.00 | +0.00 | +0.00 |
| Qwen3 14B | +0.00 | +0.00 | +0.00 |
| Specialist | +0.00 | +0.00 | +0.00 |
| Group optimum | +6.21 | +6.43 | +12.64 |

The table rounds each contrast separately. The sum uses unrounded values.

## Does the effect survive a change in wording or a second answer?

| Model | Formula (pp) | Example (pp) | Specialty / 200 | Invalid / 200 | Label failures / 100 | Changes / 40 | Replaced (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | +14.52 | +16.94 | 135 | 0 | 19 | 3 | +15.52 |
| Claude Fable 5.2 | +13.44 | +13.59 | 144 | 5 | 19 | 4 | +13.51 |
| Llama 3.2 3B | +0.00 | +0.00 | 159 | 3 | 41 |  |  |
| Gemma 3 12B | +0.00 | +0.00 | 200 | 0 | 0 |  |  |
| Qwen3 14B | +0.00 | +0.00 | 200 | 0 | 0 |  |  |

A label failure occurs when swapping A and B fails to reverse the choice. Invalid pairs also fail.
Changes count disagreements on the 40 repeated views. Replaced gives the effect after substituting only those second decisions.
The original direct local runs do not contain repeat calls in this format. Those cells stay blank.
These are exact finite averages for the saved policies. The 256 rosters share decisions and cannot measure sampling uncertainty across runs.

## Does the team cover both jobs?

Each column fixes the number of A specialists. The other workers specialize in B.
The middle column represents 70 rosters. Each end represents only one.
The overall score weights each roster equally.

![Output by number of A specialists](balance.png)

[Switches, production totals and scores by frame](balance.csv)

## Mixed teams

Split the seats evenly. Average across all 70 assignments, both frames and all rosters with accurate reports.
The difference compares the mixture with the higher score of its two homogeneous teams.

| First model | Second model | Mixed % | Difference (pp) |
| --- | --- | ---: | ---: |
| GPT-6.3 Astra | Claude Fable 5.2 | 97.51 | -1.83 |
| GPT-6.3 Astra | Llama 3.2 3B | 84.42 | -11.05 |
| GPT-6.3 Astra | Gemma 3 12B | 98.63 | +3.16 |
| GPT-6.3 Astra | Qwen3 14B | 98.63 | +3.16 |
| Claude Fable 5.2 | Llama 3.2 3B | 83.31 | -16.03 |
| Claude Fable 5.2 | Gemma 3 12B | 98.07 | -1.27 |
| Claude Fable 5.2 | Qwen3 14B | 98.07 | -1.27 |
| Llama 3.2 3B | Gemma 3 12B | 81.52 | -12.27 |
| Llama 3.2 3B | Qwen3 14B | 81.52 | -12.27 |
| Gemma 3 12B | Qwen3 14B | 93.79 | +0.00 |

[Summary](summary.csv) · [All visibility and noise conditions](conditions.csv) · [All seat assignments](mixtures.csv)

## Relay, Meet and Book

Use the first 4 pilot seeds, 1101 through 1104, for all models.
Each game has equal weight. Each comparison pairs the same eight workers.
Brackets give 95% bootstrap intervals across seeds. Small samples can give misleading intervals.
The local server requires JSON. The hosted clients use the same prompts without the constraint.

![Output in the three message conditions by game](messages.png)

| Model | Solo % | Live % | Silent % | Guided % | Peer effect (pp) | p50 ms | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 100.0 | 86.5 | 32.3 | 100.0 | +54.2 [35.4, 72.9] | 6028 | 19.93 |
| Claude Fable 5.2 | 100.0 | 59.4 | 16.7 | 75.0 | +42.7 [31.2, 59.4] | 5054 | 6.99 |
| Llama 3.2 3B | 50.0 | 21.9 | 16.7 | 31.2 | +5.2 [-13.5, 33.3] | 153 | 0.00 |
| Gemma 3 12B | 41.7 | 31.2 | 19.8 | 52.1 | +11.5 [-8.3, 31.2] | 954 | 0.00 |
| Qwen3 14B | 25.0 | 18.8 | 17.7 | 36.5 | +1.0 [-5.2, 6.2] | 533 | 0.00 |

### Peer effects by seed

Each cell gives live output minus silent output in percentage points across the three games.
Each seed contributes 24 possible units in each condition. A missed Meet decision can cost eight units.

| Model | 1101 | 1102 | 1103 | 1104 |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | +66.7 | +37.5 | +33.3 | +79.2 |
| Claude Fable 5.2 | +29.2 | +66.7 | +37.5 | +37.5 |
| Llama 3.2 3B | -4.2 | -4.2 | +45.8 | -16.7 |
| Gemma 3 12B | -8.3 | +25.0 | +37.5 | -8.3 |
| Qwen3 14B | +4.2 | +8.3 | +0.0 | -8.3 |

### Does formatting change the result?

This exploratory check follows inspection of the hosted replies. Only the final action parser changes.
Accept a single first-line letter, optionally in bold or JSON quotes. Ignore text on later lines.
Keep the original private messages and every board. Never infer a decision from an explanation.
Each condition has 96 logical actions across all three games. The counts include cached reuse.
Invalid counts use the strict rule. Both effects compare live with silent.

| Model | Live invalid | Silent invalid | Guided invalid | Live strict % | Live first line % | Effect strict (pp) | Effect first line (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 0 | 0 | 0 | 86.5 | 86.5 | +54.2 | +54.2 |
| Claude Fable 5.2 | 18 | 34 | 7 | 59.4 | 85.4 | +42.7 | +52.1 |
| Llama 3.2 3B | 0 | 0 | 0 | 21.9 | 21.9 | +5.2 | +5.2 |
| Gemma 3 12B | 0 | 0 | 0 | 31.2 | 31.2 | +11.5 | +11.5 |
| Qwen3 14B | 0 | 0 | 0 | 18.8 | 18.8 | +1.0 | +1.0 |

The local logs contain only valid constrained actions. The check leaves those decisions unchanged.
[Format results by game](format.csv)

[All estimates](estimates.csv) · [Individual trials](trials.csv)
