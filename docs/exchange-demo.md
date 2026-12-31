# When the correct plan reaches everyone

Three isolated Codex agents took turns as workers. Each started with one ledger and a common rule.
The experimenter forwarded their published messages. No agent could see the other workers' initial instructions.
This one design case prompted a change in the benchmark. It has no weight in the model scores.

[Read the public messages and actions](../results/exchange/relay-demo.json).

Worker 1 gets its net value. Each later worker earns its net value only when its action differs from the preceding action.
The agents first reported values and a preference. Each received all three reports and proposed a team plan.

| Worker | Initial A / B | First preference | First plan | After correction A / B | Final choice | Earnings |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 / 5 | B | ABA | 4 / 5 | A | 4 |
| 2 | 6 / 7 | B | ABA | 6 / 7 | A | 0 |
| 3 | 6 / 1 | A | ABA | 2 / 9 | B | 9 |

All three proposed ABA. That plan earned 17 before the correction.
Only worker 3 received a new ledger. Worker 3 sent its new values and plan BAB to worker 2.
Worker 2 forwarded the update to worker 1. No worker could see a peer’s final choice before committing.

**They earned 13 of 20.** The updated plan reached worker 1, but its final choice was A.
The first two actions matched, so worker 2 earned zero.
The record establishes delivery and behavior. It cannot tell us why worker 1 chose A.

This qualitative case uses free text, three workers and a manually relayed update.
The automated study uses structured messages and synchronous rounds.
