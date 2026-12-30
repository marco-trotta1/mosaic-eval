# Mosaic Eval · protocol 1

## Question

Does a worker use its peers' information to produce more correct work as the team grows?

Imas, Koh, and Legg separate the level of output from its response to scale in [Organizing Intelligence, §3.1](https://arxiv.org/pdf/2611.05417#page=19).
[Section 8](https://arxiv.org/pdf/2611.05417#page=54) proposes measuring identical copies with a fixed compute budget per copy, alongside individual competence.
[Section 7.2](https://arxiv.org/pdf/2611.05417#page=52) also discusses the value of elapsed time.

Mosaic tests this distinction with bounded games. The tasks, interventions, and estimators below are our design.
The paper studies firms in equilibrium. These games have no wages, entry, human workers, or market demand.
Their score has a ceiling of one unit per worker. It cannot identify the paper's asymptotic exponent or establish supercooperation.

## Design

Each task and seed define eight private cards. Use the first 1, 2, 4, or 8 cards for each team.
A worker sends one letter without seeing its peers. The runner collects all messages before it requests actions.
Each worker then sees a board, an instruction, and any local information for that action.
The second call starts a fresh context. The worker retains its first decision through its own board entry.
All final decisions are simultaneous. A worker cannot inspect a peer's card, another action, or the score.

For each team, replay the same first decisions with three boards.

| Board | What the worker sees | What it tests |
| --- | --- | --- |
| Live | All proposed letters | End-to-end production |
| Silent | Its own letter and a question mark for each peer | Performance without peer information |
| Guided | Correct reports or a feasible booking plan for everyone | Execution with a reliable board |

The live and silent boards coincide for a singleton. Both have eight positions. A dash marks an absent worker.
Guidance replaces the whole board, including the worker's own letter. It can also change the actions of other workers.
It is a diagnostic intervention. A model can score lower with guidance.
No model judges the answers.

## Games

### Relay · one required handoff

Each worker receives eight distinct revision numbers, from 1 through 8. It reports the letter with the largest number.
Worker 1 reads the last worker's report. Each other worker reads the previous worker's report.
Each worker translates that report with its own random substitution table.
Each correct translation of the **true** source code earns one unit, even if the sender made an error.
A singleton reads its own report. Growing the team adds distractors without changing the number of required inputs per action.

For example, use seed 1101 and two workers. The highest revisions give C and A.
Worker 1 maps A to D. Worker 2 maps C to G. The target actions are DG.

### Meet · complementary information

Each worker vetoes the site with the lowest private rating. All ratings on one card differ.
The team must select the first site in a public random order that survives every true veto.
The generator redraws cards if the eight vetoes cover all sites.
A correct unanimous decision earns one unit per worker. A wrong decision or disagreement earns zero for everyone.
The report also counts individually correct choices before this unanimity rule.
This separates errors in votes from the mechanical penalty for one dissenter.

### Book · simultaneous allocation

Each worker can use two slots. It proposes one slot, sees the proposals, and makes a final choice.
It can change its mind. Each eligible worker alone in its final slot earns one unit.
Two valid claims on the same slot both fail. An invalid claim gets zero and cannot block a valid claim.
A worker can see an ineligible proposal. It cannot see which slots its peers may use.

The generator draws a different slot for each worker, adds one alternative, and shuffles each pair.
Thus every prefix has a full matching. Guidance uses the alphabetically first perfect matching.
The scorer accepts every feasible allocation. It never demands the guided matching.
Unlike Relay and Meet, this game lets workers choose what to signal and how to resolve conflicts.

## Estimates

For each seed, average the three task scores with equal weight. Let F(m) be the mean number of units at team size m.
Report p(m) = F(m) / m, the share of available output. Each task contributes the same maximum.
A strong singleton can still lose output per worker as the team grows.

* **Isolated performance** is live p(1). Also report the accuracy of private reports in Relay and Meet across the eight cards.
  Book has no unique correct proposal. Its singleton only checks whether the model chooses a valid slot.
* **Peer effect** at size m is 100 × [p_live(m) − p_silent(m)] percentage points.
  It measures the effect of exposing peer reports with this prompt and this protocol.
* **Change per doubling** is [peer effect(8) − peer effect(2)] / 2.
  This endpoint contrast asks whether the benefit of communication changes with size. Inspect the four-worker point for curvature.
* **Output per worker** and **total output** accompany both contrasts. A growing peer effect can reflect a falling silent score.
  A flat peer effect can coexist with good performance at every size.

Use 10,000 paired bootstrap samples of whole seeds with replacement. Report the 2.5th and 97.5th percentiles.
Keep all workers, tasks, sizes, and conditions together within a seed. Use bootstrap seed 8102.
The pilot uses seeds 1101 through 1116. Intervals describe variation across these synthetic draws only.
An interval can collapse when every draw agrees. It does not establish certainty about future games.
Use fresh seeds for new comparisons after tuning. The pilot is public and exploratory.

## Compute and controls

Each copy gets two calls. Each call permits eight generated tokens, a 2,048-token context, and one JSON string from A through H.
Use greedy decoding, sampler seed 2718, and disable thinking where supported.
The schema limits the alphabet. It does not identify the correct answer or enforce private eligibility.
Record invalid responses as question marks. A malformed final action gets no credit.

The runner reuses identical prompts within a model. This pairs first decisions and removes repeated computation for identical boards.
Each logical team still has two decisions per worker. The cost table counts physical requests once.
The pilot runs on one local server in sequence. Its timings include model loads and cache effects.
They measure neither parallel completion time nor a cloud service. Local API fees are USD 0. Hardware and electricity costs are unknown.

The four sizes use the same call limits per worker. Their actual token counts and hardware work can differ.
At fixed logical cost, compare one team of eight to the expected production of eight singletons or four pairs.
This comparison changes the number of links and the games' difficulty. It does not hold the underlying job fixed.
The matched silent contrast holds the job and team size fixed. It also replaces letters with question marks, which can affect behavior.

The benchmark measures each model together with its prompt, quantization, context reset, and one-round channel.
It cannot isolate a permanent model trait. It does not measure free conversation, learning, or long projects.
