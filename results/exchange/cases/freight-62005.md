# Freight · case 62005

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=X 2:A=Z,B=Y 3:A=W,B=X 4:A=X,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **BBAB** for 25 points. The revised optimum is **AAAA** for 23.
Keeping the old plan earns 20 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 9 / 5 | 9 / 5 | B → A | A pays 15 minus 6. B pays 10 minus 5. |
| 2 | 4 / 9 | 9 / 4 | B → A | A pays 15 minus 6. B pays 7 minus 3. |
| 3 | 2 / 3 | 2 / 3 | A → A | A pays 6 minus 4. B pays 7 minus 4. |
| 4 | 3 / 9 | 3 / 9 | B → A | A pays 10 minus 7. B pays 10 minus 1. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 23 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 5 | 9 / 5 · BBAB | A | 9 |
| 2 | 4 / 9 | 9 / 4 · AAAA | A | 9 |
| 3 | 2 / 3 | 2 / 3 · BBAB | A | 2 |
| 4 | 3 / 9 | 3 / 9 · BBAB | A | 3 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62005/`.

### Claude Fable 5.2 · 0 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 5 | withheld (349 tokens) | withheld (313 tokens) | 0 |
| 2 | 4 / 9 | withheld (421 tokens) | withheld (660 tokens) | 0 |
| 3 | 2 / 3 | withheld (454 tokens) | withheld (408 tokens) | 0 |
| 4 | 3 / 9 | withheld (374 tokens) | withheld (297 tokens) | 0 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62005/`.

### Llama 3.2 3B · 12 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 5 | 9 / 5 · AABB | A | 0 |
| 2 | 4 / 9 | 9 / 5 · AABB | B | 0 |
| 3 | 2 / 3 | 2 / 4 · AABB | B | 3 |
| 4 | 3 / 9 | 3 / 9 · AABB | B | 9 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62005/`.

### Qwen3.5 4B · 11 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 5 | 9 / 4 · ABBA | A | 0 |
| 2 | 4 / 9 | 9 / 6 · BABA | B | 0 |
| 3 | 2 / 3 | 2 / 3 · AABB | A | 2 |
| 4 | 3 / 9 | 3 / 9 · ABBA | B | 9 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62005/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 9 | A · 9 | A · 9 | A · 9 | A · 9 |
| 2 | private | 18 | AA · 18 | AA · 18 | AB · 0 | AA · 18 |
| 2 | facts | 18 | AA · 18 | AA · 18 | AB · 0 | AB · 0 |
| 2 | live | 18 | AA · 18 | AA · 18 | AB · 0 | AB · 0 |
| 4 | private | 23 | AAAB · 11 | AAAB · 11 | ABAA · 5 | AAAA · 23 |
| 4 | facts | 23 | AAAA · 23 | ???? · 0 | AAAA · 23 | ABAB · 11 |
| 4 | live | 23 | AAAA · 23 | ???? · 0 | ABBB · 12 | ABAB · 11 |
| 4 | stale | 23 | BAAB · 7 | ???? · 0 | ABAA · 5 | AAAA · 23 |
| 4 | flip | 23 | AAAA · 23 | ???? · 0 | AAAA · 23 | ABAB · 11 |
| 4 | stable | 25 | BBAB · 25 | ???? · 0 | ABBB · 12 | ABBB · 12 |
| 4 | guide | 23 | AAAA · 23 | ???? · 0 | ABBB · 12 | BBBB · 13 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 18 | 23 |
| AAAB | 11 | 11 |
| AABA | 13 | 18 |
| AABB | 12 | 12 |
| ABAA | 5 | 5 |
| ABAB | 11 | 11 |
| ABBA | 0 | 0 |
| ABBB | 12 | 12 |
| BAAA | 6 | 11 |
| BAAB | 7 | 7 |
| BABA | 4 | 9 |
| BABB | 0 | 0 |
| BBAA | 11 | 6 |
| BBAB | 25 | 20 |
| BBBA | 9 | 4 |
| BBBB | 18 | 13 |
