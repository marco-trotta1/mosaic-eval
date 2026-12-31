# Can unchanged workers ignore the update?

This exploratory test compares two executions of the same four-worker case.
In stable, every ledger keeps its original values. In live, a single worker gets a new ledger.
The other three workers see the same private information in both executions.
Their second board can differ. The earlier reports, public constraints and initial ledgers remain fixed.

## An optimistic reference

Give a planner the answer key for both branches.
It selects one joint action for the three unchanged workers. They must use it in both branches.
Allow the revised worker to choose its best response separately in each branch.
Score the two plans against their respective optima. Maximize their mean over all possible choices for the unchanged workers.

Let $x$ denote the three unchanged actions. Let $y$ denote the revised worker's action.
For branch $b$, define $s_b(x,y)$ as earnings divided by the highest earnings of a complete plan.
The ceiling, expressed as a fraction, is

$$
C = \max_x \frac{\max_y s_{\mathrm{stable}}(x,y) + \max_y s_{\mathrm{live}}(x,y)}{2}.
$$

The [code](../exchange/ceiling.py) searches 27 triples. Each worker can choose A, B or a missing action.
It evaluates three responses from the revised worker for each branch. It compares integer numerators before division.
The [table](../results/exchange/ceilings.csv) also gives the ceiling for complete binary plans in the column `binary`.

## Why the bound holds

Fix the case. Suppose the joint distribution of the three unchanged actions is identical across the two branches.
Conditional on any triple, the revised worker can do no better than that branch's best response.
Average the two conditional maxima with equal weights. The result for every triple is at most the ceiling.
Taking an expectation over the common distribution preserves that inequality. The bound permits shared randomness.

With separate model calls, one realized pair can exceed the bound by chance.
We subtract the ceiling within each case before resampling whole cases.
The interval captures variation across sampled cases. We did not repeat inference to estimate variability within a case.
A positive excess can indicate a useful response to the update. Order effects or correlated server behavior can also change the joint distribution.
A negative excess cannot distinguish a team that ignores updates from a team that reacts imperfectly.

## What a missing action can do

In [Freight 62008](../results/exchange/cases/freight-62008.md), the best complete plan earns 17 points after the revision.
If worker 1 stays out, `?ABA` earns 22 points. It avoids a collision.
The frozen scorer gives missing actions zero payment and no capacity. Its denominator uses complete binary plans.
The resulting percentage can exceed 100. The bound therefore admits missing decisions for all workers.
The [completion bounds](../results/exchange/bounds.csv) instead force every missing worker to choose A or B.

The six requirements in the [frozen plan](exchange-design.md) remain unchanged.
For new submissions, inspect incomplete choices and the completion bounds before interpreting the screen.
A future protocol could specify an explicit fallback action before collection. That would change the task.
