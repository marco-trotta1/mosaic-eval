# Factory · response sensitivity

**Exploratory analysis.** We chose this check after two models gave fixed answers in the [original study](../report.md).
Keep the same 200 views, two prompts, hardware, weights, sampler, and eight-token cap.
Remove the JSON constraint. Append the following instruction to every prompt.

> Reply with only one letter, A or B. Do not explain.

Use the first 40 [direct answers](../direct/report.md) and collect the other 160.
Score invalid responses as zero production for that worker. Apply the original scoring rules.

## Full decision tables

Values are percentages of optimal output over all 256 rosters, conditional on the saved responses.
Random reports carry no information about peer skills. Isolated workers see their own skill only.

| Model | Accurate % | Random % | Difference (pp) | Isolated % | Invalid / 200 | p50 / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 46.89 | 46.89 | +0.00 | 46.89 | 3 | 105 / 168 |
| gemma3:12b | 93.79 | 93.79 | +0.00 | 93.79 | 0 | 732 / 1088 |
| qwen3:14b | 93.79 | 93.79 | +0.00 | 93.79 | 0 | 708 / 771 |

### Did workers stay in their specialty?

Count the primary choices in the direct table. Each of the 200 distinct views counts once.

* llama3.2:3b selected the worker's specialty on 159 of 200 views.
* gemma3:12b selected the worker's specialty on 200 of 200 views.
* qwen3:14b selected the worker's specialty on 200 of 200 views.

The rule that always uses the worker's specialty scores 93.79%.
The roster averages have no sampling error conditional on these decisions. They do not measure variation across prompts or runs.

## Matched checks on 40 views per model

The same 40 prompts also run with the new instruction and the JSON constraint.
The wording column changes the instruction while retaining the constraint.
The schema column changes the constraint while retaining the instruction. Count differences only among parseable pairs.

| Model | Wording changes / 40 | Schema changes | Comparable schema pairs |
| --- | ---: | ---: | ---: |
| llama3.2:3b | 25 | 16 | 40 |
| gemma3:12b | 18 | 0 | 40 |
| qwen3:14b | 22 | 0 | 40 |

Without either the added instruction or the constraint, the [original format check](../probe/report.md) produced no scorable decisions.
This makes a complete comparison across all four conditions impossible.

Each model adds 200 physical calls, including the 40 constrained checks. Local API charges are USD 0.
The [policy costs](policy-costs.csv) count the 200 decisions used in the tables, including 40 earlier calls.
Use [additional costs](additional-costs.csv) to count new requests without double counting. Hardware and electricity costs are unknown.

[All conditions](conditions.csv) · [All mixtures](mixtures.csv)
