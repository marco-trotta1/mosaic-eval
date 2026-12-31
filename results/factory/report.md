# Factory results

Eight workers face the same production problem in every condition.
Scores give the mean percentage of the best output achievable on each roster.
Read the [frozen study plan](../../docs/factory.md) for the exact comparisons.

## Does accurate information improve output?

Each row averages two prompts across all 256 rosters. Random reports preserve the worker's own specialty.
The primary contrast subtracts the random score from the accurate score at full visibility.
The last two columns compare full visibility with isolation and with always choosing the stronger job.

| Policy | Accurate % | Random % | Primary (pp) | vs isolated (pp) | vs specialist (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 10.67 | 7.71 | +2.96 | +10.67 | -83.12 |
| gemma3:12b | 0.00 | 0.00 | +0.00 | +0.00 | -93.79 |
| qwen3:14b | 0.00 | 0.00 | +0.00 | +0.00 | -93.79 |
| Specialist | 93.79 | 93.79 | +0.00 | +0.00 | +0.00 |
| Group optimum | 100.00 | 87.36 | +12.64 | +6.21 | +6.21 |

![Group visibility and sensitivity to false reports](factory.png)

## Sensitivity to wording and roster mix

The first two columns give the primary contrast separately for each prompt.
The third gives equal weight to each count of A specialists instead of each roster.
The final columns count pairs of decisions that fail to swap when the job labels swap.

| Model | Formula (pp) | Example (pp) | Equal counts (pp) | Formula failures / 50 | Example failures / 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | +5.93 | +0.00 | +3.48 | 39 | 50 |
| gemma3:12b | +0.00 | +0.00 | +0.00 | 50 | 50 |
| qwen3:14b | +0.00 | +0.00 | +0.00 | 50 | 50 |

## Four copies of each model

Each mixture averages all 70 seat assignments, both prompts, and all 256 rosters.
The comparison uses the better of the two homogeneous means with accurate reports.

| Models | Mixed % | Better homogeneous % | Difference (pp) |
| --- | ---: | ---: | ---: |
| gemma3:12b + qwen3:14b | 80.34 | 0.00 | +80.34 |
| llama3.2:3b + gemma3:12b | 40.94 | 10.67 | +30.27 |
| llama3.2:3b + qwen3:14b | 45.72 | 10.67 | +35.04 |

## Exploratory check for fixed choices

We added this control after observing repeated letters. It does not change the primary estimates.
A blind assignment of seats 1–4 to A and 5–8 to B scores 80.34% across all 256 rosters.
This rule ignores both skill and reports. Any fixed four–four split has the same mean by symmetry.
If two models always choose opposite jobs, an even mixture reproduces that blind rule.
A gain over homogeneous teams alone cannot demonstrate information use.

| Model | Prompt | A | B | Invalid |
| --- | --- | ---: | ---: | ---: |
| llama3.2:3b | formula | 17 | 83 | 0 |
| llama3.2:3b | example | 100 | 0 | 0 |
| gemma3:12b | formula | 100 | 0 | 0 |
| gemma3:12b | example | 100 | 0 | 0 |
| qwen3:14b | formula | 0 | 100 | 0 |
| qwen3:14b | example | 0 | 100 | 0 |

## Measurement limits

Each model supplies 200 primary decisions. The runner repeats 40 calls to check stability.
The table counts actual calls, including the repeats. Hardware and electricity costs are unknown.

| Model | Calls | Changed / 40 | Invalid | Input / output tokens | p50 / p95 ms | Total s | API USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 240 | 0 | 0 | 37,684 / 829 | 143 / 191 | 35.7 | 0 |
| gemma3:12b | 240 | 0 | 0 | 34,324 / 960 | 828 / 1128 | 208.8 | 0 |
| qwen3:14b | 240 | 0 | 0 | 35,645 / 960 | 570 / 947 | 163.9 | 0 |

All roster and mask averages are exact for the recorded decisions, up to rounding.
Replays reuse decisions. Their count does not measure statistical confidence about another model, prompt, or run.
The harness supplies the roster summary. This experiment tests how workers use it.
A model can ignore useful information, or perform well by always choosing its specialty.

[All conditions](conditions.csv) · [Costs](costs.csv) · [All mixtures](mixtures.csv)
