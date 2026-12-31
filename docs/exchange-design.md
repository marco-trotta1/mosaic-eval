# Exchange · frozen evaluation plan

This plan fixes the cases, prompts, outcome and screen before model collection on the test cases.
The authors inspected the game generator and analytic baselines. They used six development cases per protocol for model checks.
The repository history records the plan. There is no external preregistration.

## What can an extra worker contribute?

[Organizing Intelligence, section 8](https://arxiv.org/pdf/2611.05417#page=54) motivates measuring output across team sizes while tracking individual performance.
We report total earnings and efficiency for one, two and four copies of each model.
Each copy gets one initial report, one team proposal and one decision. No individual gets a global scratchpad or a previous case.
The available labor rises with team size. All copies face the same three calls at each size.
The local server caps generation at 64 tokens per call, with a 2,048-token context.
Hosted clients request low effort. Reject a response above 256 **reported** reasoning tokens before delivery or scoring.
These are response budgets. Tokenizers, prompt lengths, hidden computation and inference time differ.

The smaller teams use prefixes of the same private ledgers. They face fewer constraints and may exclude the revised worker.
Measure the causal effect of messages within a fixed roster. Treat size curves as descriptive.
This study does not estimate an economic elasticity or hold total hardware computation constant across sizes.
The full roster has at most 36 points. A production ceiling limits extrapolation.

## Sample and unit of analysis

Use the generator in [world.py](../exchange/world.py). One independent pseudorandom draw defines each scenario.
Do not count rounds, arms, copies, mirrored actions or roster sizes as new scenarios.
The local panel uses 36 test seeds per family. The hosted pilot uses the first six in each family.
Compare all four models only on this same pilot. It overlaps the local panel.

| Family | Development | Local test | Shared pilot | Production rule |
| --- | --- | --- | --- | --- |
| Freight | 51000–51001 | 62000–62035 | 62000–62005 | Each truck picks a dock. A collision cancels all cargo at that dock. |
| Grid | 52000–52001 | 63000–63035 | 63000–63005 | Each station after the first must match or differ from the preceding choice. |
| Batch | 53000–53001 | 64000–64035 | 64000–64005 | A is unlimited. Excess demand for B cancels every B order. |

Each worker has two gross payments and two fees. Its net values range from one to nine.
The server scores all choices against the private ledgers. Reports cannot change payoffs.
The generator enumerates all 16 four-worker plans. Both the initial and revised problems must have a unique maximum.
A private greedy plan must lose at least three points on the revised problem.
Exactly one private ledger changes. The optimum must switch at least two actions, including the revised worker’s action.
Keeping the original optimum must lose at least three points on the revised problem.
These rules deliberately select conflicts. They exclude easy cases where acting alone solves the problem.
No model rating or answer enters the selection rule. This sample cannot estimate prevalence in ordinary work.

The SHA-256 digest of the canonical 108-case JSON is `038de747e2d510848a102a0acb69d524551b0cf177a9d70bdf349157c4c203af`.
Use a fresh disjoint set of seeds for future blind tests. Publication makes these cases public.

## Conversation and interventions

The [protocol](../exchange/protocol.py) supplies initial and current private ledgers to the appropriate seat.
The first message contains two net values. Each worker then receives its current ledger and the initial board.
The second message contains current net values and a complete proposed plan. Each worker chooses its own final action.
The scheduler waits for every sender before assembling the next board. It never includes another worker’s final action.
Each turn uses a fresh context. No judge model grades the messages. The runner collects public output fields only.

Use all seven arms at four workers. Use private, facts and live at two. Use private for one.

| Condition | Initial messages | New peer values | New peer plans | Purpose |
| --- | --- | --- | --- | --- |
| Private | Own | Hidden | Hidden | Same calls without peers |
| Stale | All | Hidden | Hidden | Withhold the second peer exchange |
| Facts | All | Delivered | Hidden | Test facts without recommendations |
| Live | All | Delivered | Delivered | End-to-end team outcome |
| Flip | All | Delivered | Reverse A and B | Test reliance on bad recommendations |
| Guide | All | Correct | All propose the optimum | Test execution with reliable guidance |
| Stable | All | Delivered | Delivered | Remove the revision and score against the original ledger |

Use the same first reports for all branches and sizes. Share a proposal only when its full input is identical.
The stable branch recomputes the revised sender’s proposal using the old ledger. It then obtains all four stable actions.
The flip branch changes only the plans from other workers. A worker always retains its own proposal except under guidance.
The guide replaces every second message. The first board remains uncorrected.
Missing reports are unknown. Invalid actions earn zero, take no capacity and cannot satisfy a downstream grid dependency.
Do not replace malformed responses. Preserve completed turns after transport failures. Log 53 physical requests per scenario.

## Screen and falsifiers

A case score is 100 times earned output divided by the exact optimum for that roster and ledger.
Average cases equally within each family. Average the three families equally.
The primary estimate is four-worker live efficiency minus private efficiency in percentage points.
Report the two levels as well. A bad private result can inflate this contrast.

Apply the screen only to 108 complete cases. The joint requirements below are choices for this stress test.
They have no established predictive validity for jobs or hiring. A pilot never receives a pass or fail label.

1. Require at least 80% mean solo efficiency and at least 80% mean live efficiency.
2. Require both actions to occur at least once in the live team decisions.
3. Require the lower 95% bound for live minus private to exceed five percentage points.
4. Require the lower 95% bound for live minus the public rule to exceed zero.
5. Require the lower 95% bound for live minus stale to exceed zero.

The public rule maximizes feasible worker count with equal values and resolves ties alphabetically.
The greedy rule selects the larger current private value. Always A is the constant baseline.
Also score the initial optimum on the revised problem. These policies require zero inference calls.
The exact planner uses all private data. It supplies the denominator and the positive reference.

Separately report live minus facts. A positive lower bound supports added value from plans beyond the facts.
A zero or negative contrast can coexist with useful information transfer.
Report live minus flip, action changes, correspondence with ledger values and stable versus revised performance.
Check whether workers with unchanged ledgers adapt where the optimal action changes.
Do not select on truthful messages or high-performing teams for the primary analysis.

Resample 36 whole cases per family with replacement for 20,000 paired bootstrap draws using NumPy seed 74019.
Use six per family for the shared pilot. Reuse each draw across conditions and models.
Report pointwise 2.5th and 97.5th percentiles. For the three benefit checks use the lower 2.5th percentile.
The screen is conjunctive. Do not interpret these intervals as simultaneous coverage for all tables.
Report the full paired distributions for individual cases. Report leave-one-family-out estimates.
Secondary contrasts and pilot rankings remain descriptive. No claims about provider superiority follow from this sample.
