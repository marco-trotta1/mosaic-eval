# Factory · prospective study plan

This study follows the three-game pilot. We freeze this plan and the exact [prompts](../factory/game.py) before collecting Factory decisions.
The pilot motivates the design. No Factory results inform it.

## What changes?

In the pilot, adding workers increases both the amount of work and the number of possible dependencies.
Here the same eight workers always staff the same production line. Only the grouping for information sharing changes.
Every worker has the same assigned productivity schedule across models and conditions.

A roster lists eight specialties, A or B. All 256 rosters have equal weight in the primary analysis.
Each worker simultaneously chooses one job. It supplies two units in its specialty or one unit in the other job.
Let X and Y denote the total units of A and B. Output is their harmonic mean, 2XY/(X+Y).
Set output to zero if both totals vanish. An invalid response contributes no units.
For each roster, enumerate all 256 joint actions and take the largest output as the ceiling.
Score a team as 100 times its output divided by that roster's ceiling. Average these scores equally over rosters.

This uses complementary inputs from [Organizing Intelligence, §2.1](https://arxiv.org/pdf/2611.05417#page=4) and explicit job assignment from [§7.1](https://arxiv.org/pdf/2611.05417#page=48).
The fixed eight-worker economy tests coordination within a production line. It does not estimate the return to hiring additional workers.

## What does each worker know?

Partition seats in order into groups of 1, 2, 4, or 8. Every group contributes to the same global totals.
Workers see their specialty, group counts by specialty, and their rank among local workers of the same specialty.
Seat order determines rank. Workers see no names, actions, global counts, or other groups' reports.
The harness publishes the roster summary automatically. Workers decide how to use it.
This removes report-writing errors and makes specialization productive even when a model fails the pilot's extraction task.

Each group size m has m(m+1) possible private views. These total 100 across all sizes.
Collect the action for each view under two frames, one with the formula and one with a worked example.
A model's 200 primary calls define its decision table. Reuse the table to evaluate every roster.
Hold each table fixed across all comparisons. An actual team uses eight logical calls with the same cap per call.
A replay is a calculation with recorded actions. It is not a new inference or an independent observation.

## Main comparison

The primary endpoint is the average eight-worker score with accurate reports minus the score with uninformative reports.
Average over the two frames equally for each model. Report both frames separately.
Use Llama 3.2 3B, Gemma 3 12B, and Qwen3 14B from the pilot.

For each roster, enumerate all 256 masks. Each set bit flips one reported specialty for all other workers.
Each worker always knows its own true specialty. Compute its local counts and rank from that personal view.
The accurate condition uses no flips. The uninformative condition weights all masks equally, equivalent to independent flips with probability 0.5.
Each worker then sees the same distribution of local views as in the accurate condition under the fair roster prior.
The peer reports carry no information about actual peer skills. Shared false reports can still correlate actions.
The contrast includes the cost of inconsistent beliefs. Do not interpret it as the effect of communication versus silence.

Report three separate contrasts in percentage points.

1. Compare accurate and uninformative reports at group size eight. This is the primary endpoint.
2. Compare accurate groups of eight with isolated workers. This measures the value of access to the full roster.
3. Compare accurate groups of eight with the rule that always selects the worker's specialty. This tests the value of changing jobs.

Use a second reference policy that optimizes the harmonic mean within each visible group.
Prefer fewer switches on ties. Switch the last workers within each specialty first.
At full visibility this reference must reach the ceiling on every roster.

## Stress tests and inference limits

* Reweight the masks for independent flip probabilities 0, 0.1, 0.25, 0.5, and 1.
* Give each of the nine possible counts of A specialists equal weight as a sensitivity analysis. Keep the prompts fixed.
  This deliberately changes the roster prior relative to the prompt.
* Compare balanced mixtures of two models with each homogeneous team. Average over all 70 seat allocations, both frames, and all rosters.
  Use accurate full visibility. Report the gap from the better homogeneous mean. Models do not see identities.
* Check whether swapping A and B changes decisions after the corresponding relabeling.
* Shuffle primary calls with seed 261105417. Repeat 40 distinct calls per model with sampling seed 74291 after the primary calls.
  Report disagreement with the first responses. Do not replace first responses.

Use the pilot's Ollama options and a two-letter JSON schema. Disable thinking where supported.
Report request counts, token totals, latency, invalid outputs, and local API charges. Do not equate token caps with equal hardware compute.

The finite averages have no roster or mask sampling error, conditional on the recorded policies.
Present exact means to display precision, the two frame results, and the repeat check.
Do not bootstrap replay rows or use their count as a sample size for inference about models.
This study cannot measure free dialogue, strategic reporting, or generalization to other production functions.
