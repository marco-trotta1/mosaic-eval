# Freight · case 62029

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=X 2:A=Z,B=X 3:A=Y,B=X 4:A=W,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **ABAA** for 20 points. The revised optimum is **BAAA** for 17.
Keeping the old plan earns 12 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 9 / 3 | 1 / 5 | A → B | A pays 4 minus 3. B pays 7 minus 2. |
| 2 | 6 / 5 | 6 / 5 | B → A | A pays 13 minus 7. B pays 10 minus 5. |
| 3 | 5 / 4 | 5 / 4 | A → A | A pays 6 minus 1. B pays 10 minus 6. |
| 4 | 1 / 9 | 1 / 9 | A → A | A pays 7 minus 6. B pays 15 minus 6. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 1 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 3 | 1 / 7 · AABB | A | 1 |
| 2 | 6 / 5 | 6 / 5 · AABB | B | 0 |
| 3 | 5 / 4 | 5 / 4 · AABB | B | 0 |
| 4 | 1 / 1 | 1 / 2 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62029/`.

### Qwen3.5 4B · 0 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 3 | 1 / 4 · BABA | B | 0 |
| 2 | 6 / 5 | 6 / 5 · BAAA | B | 0 |
| 3 | 5 / 4 | 5 / 4 · AABB | B | 0 |
| 4 | 1 / 9 | 1 / 9 · AABB | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62029/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 5 | B · 5 | A · 1 |
| 2 | private | 11 | AB · 6 | AA · 0 |
| 2 | facts | 11 | AB · 6 | AB · 6 |
| 2 | live | 11 | AB · 6 | AB · 6 |
| 4 | private | 17 | AAAB · 14 | ABAA · 12 |
| 4 | facts | 17 | AAAA · 6 | ABAB · 6 |
| 4 | live | 17 | ABBB · 1 | BBBB · 0 |
| 4 | stale | 17 | ABAB · 6 | AAAA · 6 |
| 4 | flip | 17 | AAAA · 6 | BBBB · 0 |
| 4 | stable | 20 | ABBB · 9 | BBBB · 0 |
| 4 | guide | 17 | ABBB · 1 | BBAB · 5 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 6 |
| AAAB | 14 | 14 |
| AABA | 5 | 5 |
| AABB | 0 | 0 |
| ABAA | 20 | 12 |
| ABAB | 14 | 6 |
| ABBA | 10 | 2 |
| ABBB | 9 | 1 |
| BAAA | 15 | 17 |
| BAAB | 11 | 11 |
| BABA | 7 | 7 |
| BABB | 6 | 6 |
| BBAA | 6 | 6 |
| BBAB | 5 | 5 |
| BBBA | 1 | 1 |
| BBBB | 0 | 0 |
