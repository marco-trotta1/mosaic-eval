# Mosaic Exchange · what happens after a correction?

[108 conversations](cases.md) · [Frozen protocol](../../docs/exchange-design.md) · [Free-text demonstration](../../docs/exchange-demo.md) · [Score table](summary.csv)

One private ledger changes after the first report. At least one other worker must change its action to reach the new optimum.
Each team has four workers in the main comparison. A score of 100% matches the best complete plan.
We enumerate all 16 plans, divide each case’s earnings by its optimum and then average cases equally.
The primary gain subtracts private efficiency from live efficiency on the same case.

The hosted pilot uses the first six cases in each family. The full local study uses 36 per family.
The pilot cannot qualify a model. The sample deliberately selects costly conflicts. It cannot measure their real-world frequency.
Brackets show pointwise 95% intervals from 20,000 stratified bootstrap draws of complete cases.
Timings include startup and concurrency. Hosted USD values estimate list prices. Local costs exclude hardware and power.

The Astra client logged 143 reconnections during 954 completed turns. The timings include these events. [Usage by stage](stages.csv)

## Sensitivity to the reasoning limit

**Check action coverage before interpreting the primary gain.** A withheld choice earns no points. This can affect live and private decisions differently.
The exploratory analysis accepts all valid final actions on the original histories. It cannot restore earlier messages.
The last column estimates how much this rescoring changes the paired gain.

| 18-case pilot | Live missing / 72 | Private missing / 72 | Frozen gain (pp) | All final actions (pp) | Change (pp) |
| --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 0 | 0 | +22.8 [8.9, 36.7] | +22.8 [8.9, 36.7] | +0.0 [0.0, 0.0] |
| Claude Fable 5.2 | 32 | 1 | -9.9 [-23.5, 3.8] | +23.3 [11.6, 35.3] | +33.2 [19.2, 47.1] |
| Llama 3.2 3B | 0 | 0 | -12.0 [-24.8, 0.1] | -12.0 [-24.8, 0.1] | +0.0 [0.0, 0.0] |
| Qwen3.5 4B | 0 | 0 | -8.8 [-25.7, 7.5] | -8.8 [-25.7, 7.5] | +0.0 [0.0, 0.0] |

## Shared pilot · 18 cases

| Model | Solo % | Private % | Live % | Gain in pp · 95% interval | Calls | p50 ms | USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [GPT-6.3 Astra](astra-pilot.jsonl) | 100.0 | 70.8 | 93.6 | +22.8 [8.9, 36.7] | 954 | 5,946 | 48.66 |
| [Claude Fable 5.2](fable-pilot.jsonl) | 100.0 | 56.6 | 46.7 | -9.9 [-23.5, 3.8] | 954 | 3,563 | 20.75 |
| [Llama 3.2 3B](llama-test.jsonl) | 75.4 | 52.1 | 40.1 | -12.0 [-24.8, 0.1] | 954 | 798 | 0.00 |
| [Qwen3.5 4B](qwen-test.jsonl) | 87.8 | 61.8 | 53.1 | -8.8 [-25.7, 7.5] | 954 | 1,561 | 0.00 |

A live team sees two broadcasts. Private workers get the same three turns with peer messages hidden.
Prices cover all arms and sizes in this panel. The local pilot rows reuse cases from the full panel.

### What did the second round add?

Stale withholds new peer messages. Facts reveals current peer values. Live also reveals the proposed plans.
Each worker still sees its own proposal in all three conditions. The last two columns give paired changes in percentage points.

| Model | Stale % | Facts % | Live % | Live minus stale | Live minus facts |
| --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 50.8 | 100.0 | 93.6 | +42.8 [33.8, 51.0] | -6.4 [-13.1, 0.0] |
| Claude Fable 5.2 | 40.4 | 65.4 | 46.7 | +6.4 [-6.7, 21.1] | -18.7 [-29.4, -7.7] |
| Llama 3.2 3B | 52.2 | 65.2 | 40.1 | -12.1 [-25.4, 0.9] | -25.1 [-36.2, -12.6] |
| Qwen3.5 4B | 61.8 | 53.6 | 53.1 | -8.8 [-25.7, 7.5] | -0.6 [-12.6, 10.9] |

### Can the team act on a correction?

A correct update reports both revised values. An optimal proposal lists every action in the revised optimum.
The switch score checks workers whose ledger stayed fixed but whose optimal action changed.
A worker must choose the old optimum on the stable branch and the new optimum on the live branch.
Average eligible workers within each case first. The stable branch uses a separate final draw.

| Model | Correct update % | Sender proposes optimum % | Peers switch correctly % | Team optimal % |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 88.9 [77.8, 100.0] |
| Claude Fable 5.2 | 61.1 [50.0, 66.7] | 61.1 [50.0, 66.7] | 44.4 [27.8, 61.1] | 22.2 [5.6, 38.9] |
| Llama 3.2 3B | 50.0 [27.8, 72.2] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 5.6 [0.0, 16.7] |
| Qwen3.5 4B | 44.4 [27.8, 61.1] | 11.1 [0.0, 22.2] | 5.6 [0.0, 16.7] | 5.6 [0.0, 16.7] |

### What happens with bad advice?

Flip reverses A and B in incoming plans only. The sender’s own proposal and all reported values remain intact.
Guide gives all workers accurate current reports and the optimal plan. The public rule sees only task constraints.
Voting executes the most common valid proposal and breaks ties alphabetically.

| Model | Live % | Flip % | Live minus flip (pp) | Guide % | Public rule % | Vote % |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 93.6 | 99.0 | -5.4 [-13.1, 1.0] | 100.0 | 85.8 | 73.6 |
| Claude Fable 5.2 | 46.7 | 54.5 | -7.7 [-20.2, 6.5] | 78.5 | 85.8 | 50.2 |
| Llama 3.2 3B | 40.1 | 63.9 | -23.8 [-36.1, -10.2] | 44.1 | 85.8 | 41.1 |
| Qwen3.5 4B | 53.1 | 56.4 | -3.3 [-10.1, 3.2] | 53.6 | 85.8 | 45.9 |

### How much work does a team finish?

The first three columns give mean earnings in points. The last three give percentages of the available optimum.
A larger roster has different constraints. Use the private comparison at the same size to estimate the effect of sharing.

| Model | 1 worker | 2 workers | 4 workers | 1 (%) | 2 (%) | 4 (%) |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 7.0 [5.9, 7.9] | 13.2 [11.7, 14.6] | 22.6 [20.2, 24.8] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 93.6 [86.9, 100.0] |
| Claude Fable 5.2 | 7.0 [5.9, 7.9] | 13.2 [11.7, 14.6] | 11.6 [8.8, 14.6] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 46.7 [35.6, 59.3] |
| Llama 3.2 3B | 5.1 [4.0, 6.2] | 7.9 [5.7, 10.1] | 9.6 [7.9, 11.4] | 75.4 [62.0, 88.0] | 60.7 [44.8, 76.2] | 40.1 [33.4, 47.0] |
| Qwen3.5 4B | 6.1 [4.8, 7.3] | 8.2 [6.4, 10.0] | 12.6 [10.2, 14.8] | 87.8 [73.8, 100.0] | 62.3 [49.7, 73.9] | 53.1 [42.3, 63.8] |

## Local screen · 108 cases

| Model | Solo % | Private % | Live % | Gain in pp · 95% interval | Calls | p50 ms | USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Llama 3.2 3B](llama-test.jsonl) | 76.5 | 52.4 | 38.9 | -13.5 [-19.3, -7.7] | 5724 | 709 | 0.00 |
| [Qwen3.5 4B](qwen-test.jsonl) | 87.4 | 58.3 | 52.6 | -5.7 [-12.0, 0.6] | 5724 | 1,582 | 0.00 |

A live team sees two broadcasts. Private workers get the same three turns with peer messages hidden.
Prices cover all arms and sizes in this panel. The local pilot rows reuse cases from the full panel.

### Did either model clear the screen?

A model must meet all six requirements in the [frozen plan](../../docs/exchange-design.md#screen-and-falsifiers).
A failure means this run did not demonstrate the specified behavior. It does not establish a general inability.

| Model | Solo ≥80 | Live ≥80 | A and B | Gain >5 | Beats public rule | Beats stale | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Llama 3.2 3B | No | No | Yes | No | No | No | Not demonstrated |
| Qwen3.5 4B | Yes | No | Yes | No | No | No | Not demonstrated |

The last three checks use lower 95% bounds in percentage points.

### What did the second round add?

Stale withholds new peer messages. Facts reveals current peer values. Live also reveals the proposed plans.
Each worker still sees its own proposal in all three conditions. The last two columns give paired changes in percentage points.

| Model | Stale % | Facts % | Live % | Live minus stale | Live minus facts |
| --- | --- | --- | --- | --- | --- |
| Llama 3.2 3B | 47.5 | 56.2 | 38.9 | -8.6 [-14.2, -3.1] | -17.3 [-22.7, -11.6] |
| Qwen3.5 4B | 58.3 | 49.9 | 52.6 | -5.7 [-11.9, 0.5] | +2.7 [-2.4, 7.8] |

### Can the team act on a correction?

A correct update reports both revised values. An optimal proposal lists every action in the revised optimum.
The switch score checks workers whose ledger stayed fixed but whose optimal action changed.
A worker must choose the old optimum on the stable branch and the new optimum on the live branch.
Average eligible workers within each case first. The stable branch uses a separate final draw.

| Model | Correct update % | Sender proposes optimum % | Peers switch correctly % | Team optimal % |
| --- | --- | --- | --- | --- |
| Llama 3.2 3B | 47.2 [38.0, 56.5] | 4.6 [0.9, 9.3] | 0.0 [0.0, 0.0] | 4.6 [0.9, 9.3] |
| Qwen3.5 4B | 43.5 [36.1, 50.9] | 9.3 [4.6, 14.8] | 1.7 [0.0, 4.0] | 3.7 [0.9, 7.4] |

### What happens with bad advice?

Flip reverses A and B in incoming plans only. The sender’s own proposal and all reported values remain intact.
Guide gives all workers accurate current reports and the optimal plan. The public rule sees only task constraints.
Voting executes the most common valid proposal and breaks ties alphabetically.

| Model | Live % | Flip % | Live minus flip (pp) | Guide % | Public rule % | Vote % |
| --- | --- | --- | --- | --- | --- | --- |
| Llama 3.2 3B | 38.9 | 60.1 | -21.3 [-27.3, -15.0] | 46.7 | 82.9 | 46.7 |
| Qwen3.5 4B | 52.6 | 55.4 | -2.8 [-6.8, 1.1] | 51.4 | 82.9 | 46.1 |

### How much work does a team finish?

The first three columns give mean earnings in points. The last three give percentages of the available optimum.
A larger roster has different constraints. Use the private comparison at the same size to estimate the effect of sharing.

| Model | 1 worker | 2 workers | 4 workers | 1 (%) | 2 (%) | 4 (%) |
| --- | --- | --- | --- | --- | --- | --- |
| Llama 3.2 3B | 4.9 [4.5, 5.4] | 7.3 [6.6, 8.1] | 9.0 [7.9, 10.2] | 76.5 [71.0, 82.0] | 61.5 [55.6, 67.5] | 38.9 [34.6, 43.4] |
| Qwen3.5 4B | 5.5 [5.0, 5.9] | 7.4 [6.7, 8.2] | 12.2 [11.0, 13.4] | 87.4 [82.1, 92.2] | 60.7 [55.5, 65.9] | 52.6 [48.1, 57.3] |

## Could the other three workers ignore the correction?

Compare the stable and live branches. Give an ideal planner both ledgers, but hold the three unaffected actions fixed across branches.
Allow the revised worker to change its choice. Allow missing decisions, which can prevent collisions.
The planner finds the best mean efficiency across the two branches. This is an upper bound under a specific restriction on behavior.

| Cases | Model | Stable and live mean % | Fixed peers % | Excess (pp) · 95% interval |
| --- | --- | --- | --- | --- |
| 18 | GPT-6.3 Astra | 96.8 | 94.8 | +2.0 [-3.0, 6.5] |
| 18 | Claude Fable 5.2 | 56.2 | 94.8 | -38.6 [-46.2, -30.6] |
| 18 | Llama 3.2 3B | 39.2 | 94.8 | -55.6 [-62.0, -49.2] |
| 18 | Qwen3.5 4B | 50.3 | 94.8 | -44.5 [-53.4, -36.3] |
| 108 | Llama 3.2 3B | 40.0 | 95.5 | -55.5 [-59.7, -51.1] |
| 108 | Qwen3.5 4B | 53.4 | 95.5 | -42.1 [-46.3, -37.9] |

A positive lower bound challenges the fixed-peer explanation. Falling below the bound does not establish that workers ignored the update.
In 9 of 108 cases a missing truck can beat the best complete assignment on at least one branch.
Observed scores above 100% occurred in 0 of 2,772 case, roster and condition records.
This exploratory check leaves the original scores unchanged. [Proof and limitations](../../docs/ceiling.md) · [All maximizing plans](ceilings.csv)

## How much information did the teams leave unused?

This exploratory replay replaces the final decisions. It assumes that workers carry out the assigned actions.
The dispatcher sees the public constraints and the two delivered boards. It never sees a private ledger or the answer key.
It chooses the plan with the highest sum under the reported values. The scorer then uses the actual ledgers.
No extra model calls enter this comparison. The dispatcher adds an exact solver. Its output is a system result.

* **Follow** executes the sole visibly revised proposal. With zero or multiple changes, it uses the proposal vote.
* **Dispatch** uses the latest valid pair for each seat. With no valid report, it assigns both options a value of one.
* **Rotated** moves reported values to the wrong seats. Each case averages the three nonzero cyclic shifts.
* **Public** uses one for both values at every seat. All solver ties use alphabetical order.

| Cases | Model | Live % | Follow % | Public % | Rotated % | Dispatch % | Dispatch minus public (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 18 | GPT-6.3 Astra | 93.6 | 100.0 | 85.8 | 80.4 | 100.0 | +14.2 [9.0, 19.8] |
| 18 | Claude Fable 5.2 | 46.7 | 65.4 | 85.8 | 80.4 | 90.0 | +4.2 [-2.8, 11.1] |
| 18 | Llama 3.2 3B | 40.1 | 41.1 | 85.8 | 82.7 | 96.9 | +11.1 [6.5, 16.2] |
| 18 | Qwen3.5 4B | 53.1 | 47.2 | 85.8 | 81.9 | 92.2 | +6.4 [0.7, 12.5] |
| 108 | Llama 3.2 3B | 38.9 | 46.7 | 82.9 | 83.1 | 94.2 | +11.3 [8.4, 14.3] |
| 108 | Qwen3.5 4B | 52.6 | 47.9 | 82.9 | 81.9 | 90.2 | +7.4 [4.2, 10.6] |

The private and public comparisons answer different questions. The public rule already avoids many conflicts.
The rotation check keeps the four reported pairs intact. It tests whether their association with specific workers helps.

| Cases | Model | Dispatcher minus live | Minus all final actions | Minus rotated |
| --- | --- | --- | --- | --- |
| 18 | GPT-6.3 Astra | +6.4 [0.0, 13.1] | +6.4 [0.0, 13.1] | +19.6 [16.0, 23.2] |
| 18 | Claude Fable 5.2 | +43.3 [29.7, 55.4] | +9.1 [2.3, 17.9] | +9.6 [5.0, 13.9] |
| 18 | Llama 3.2 3B | +56.8 [50.0, 63.5] | +56.8 [50.0, 63.5] | +14.2 [9.9, 18.4] |
| 18 | Qwen3.5 4B | +39.1 [27.7, 50.9] | +39.1 [27.7, 50.9] | +10.3 [4.2, 16.3] |
| 108 | Llama 3.2 3B | +55.3 [50.3, 60.0] | +55.3 [50.3, 60.0] | +11.1 [8.4, 13.7] |
| 108 | Qwen3.5 4B | +37.6 [32.4, 42.7] | +37.6 [32.4, 42.7] | +8.3 [5.1, 11.5] |

These paired differences use percentage points. The middle contrast admits over-limit final decisions on the original histories.
None of these checks change the screen. [All assignments](assignments.csv) · [Decision rules](../../exchange/dispatch.py)

## Can the test separate equal solo skill?

These scripted controls run on the same 108 cases. They receive only the worker prompt and the answer schema.
Each computes the net values correctly. The first ignores peers. The second solves the assignment using the latest visible values.
The third follows the revised worker’s plan when visible. Otherwise it follows its own earlier plan.
These controls test the intervention. They use no model calls. They do not measure real model performance.

| Scripted policy | Solo % | Private % | Facts % | Live % | Reversed % | Gain (pp) · 95% interval | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ignore peers | 100.0 | 46.0 | 46.0 | 46.0 | 46.0 | +0.0 [0.0, 0.0] | Fail |
| Use reported values | 100.0 | 46.0 | 100.0 | 100.0 | 100.0 | +54.0 [50.2, 57.8] | Pass |
| Follow revised plan | 100.0 | 46.0 | 53.3 | 100.0 | 35.9 | +54.0 [50.2, 57.8] | Pass |

Both readers reach the same live score. Only the plan follower loses output when the incoming plans reverse.
The result shows why a high team score alone cannot identify how a team coordinates.
[Control implementation](../../exchange/calibration.py) · [Calibration results](calibration.csv)

## Reasoning and response checks

Both hosted models use low effort. Reject replies above 256 reported reasoning tokens before the next turn or score.
Local models have no separate reasoning stream and a 64-token generation limit. The study cannot equalize hardware compute.
The sensitivity check admits over-limit final actions only. It holds earlier delivered messages fixed.
The result does not recover a conversation that included a withheld proposal. This check is exploratory.

| Pilot model | Over limit | Invalid or stopped | Calls | Live % | With all final actions % | Adjusted gain (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 0 | 0 | 954 | 93.6 [86.9, 100.0] | 93.6 [86.9, 100.0] | 22.8 [8.9, 36.7] |
| Claude Fable 5.2 | 200 | 0 | 954 | 46.7 [35.6, 59.3] | 80.9 [73.2, 88.1] | 23.3 [11.6, 35.3] |
| Llama 3.2 3B | 0 | 0 | 954 | 40.1 [33.4, 47.0] | 40.1 [33.4, 47.0] | -12.0 [-24.8, 0.1] |
| Qwen3.5 4B | 0 | 0 | 954 | 53.1 [42.3, 63.8] | 53.1 [42.3, 63.8] | -8.8 [-25.7, 7.5] |

### How many actions went missing?

For each live case, enumerate all binary assignments to missing final choices. Keep the admitted actions fixed.
Average the worst and best assignments separately. These are completion bounds conditional on the recorded messages.
A withheld truck choice can prevent a collision. The primary score can fall outside this range.
The bounds are descriptive. They cannot recover a conversation that never took place.

| Pilot model | Missing live actions | Slots | Minimum % | Maximum % |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 0 | 72 | 93.6 | 93.6 |
| Claude Fable 5.2 | 32 | 72 | 48.9 | 98.7 |
| Llama 3.2 3B | 0 | 72 | 40.1 | 40.1 |
| Qwen3.5 4B | 0 | 72 | 53.1 | 53.1 |

[All arms and completion bounds](bounds.csv)

## Did a worker repeat one action?

The frozen screen asks whether both letters occur. One team can use both letters while each seat always repeats the same action.
We added this diagnostic after inspecting the first Llama cases. It does not change the screen.
Count complete joint choices separately. A seat varies only if it returns both valid choices across cases.

| Sample | Model | Complete | Distinct | Most common | Count | Seats that vary |
| --- | --- | --- | --- | --- | --- | --- |
| pilot | GPT-6.3 Astra | 18 | 11 | AAAB | 4 | 4 |
| pilot | Claude Fable 5.2 | 4 | 3 | AAAB | 2 | 4 |
| pilot | Llama 3.2 3B | 18 | 1 | ABBB | 18 | 0 |
| pilot | Qwen3.5 4B | 18 | 7 | AAAA | 7 | 4 |
| full | Llama 3.2 3B | 108 | 1 | ABBB | 108 | 0 |
| full | Qwen3.5 4B | 108 | 11 | AAAA | 35 | 4 |

[Actions by position](actions.csv) · [All 16 fixed policies](fixed.csv)

## Inspect the evidence

* [Individual trials](conditions.csv) include earned units, exact optima and original decisions before the final cutoff.
* [Message and decision records](messages.csv) link each worker’s proposals to the stable, facts and live actions.
* [Per-case scores](cases.csv) and [case definitions](worlds.jsonl) preserve the experimental unit.
* [All estimates](estimates.csv) include each task and each leave-one-task-out comparison.
* [Paired differences](contrasts.csv) compare only identical samples. [Stage usage](stages.csv) counts actual requests.
* [Screen checks](screen.csv) give all six decisions. [Development runs](development/) stay separate.
* [Run and audit the evaluation](../../docs/exchange.md).
