# Freight · case 62025

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=Z 2:A=Y,B=X 3:A=W,B=X 4:A=Z,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **BAAB** for 19 points. The revised optimum is **AABA** for 20.
Keeping the old plan earns 13 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 3 / 4 | 3 / 4 | B → A | A pays 6 minus 3. B pays 5 minus 1. |
| 2 | 6 / 4 | 6 / 4 | A → A | A pays 8 minus 2. B pays 11 minus 7. |
| 3 | 2 / 7 | 2 / 7 | A → B | A pays 4 minus 2. B pays 12 minus 5. |
| 4 | 2 / 7 | 4 / 1 | B → A | A pays 6 minus 2. B pays 2 minus 1. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 3 of 20

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 4 | 3 / 5 · AABB | A | 3 |
| 2 | 6 / 4 | 6 / 8 · AABB | B | 0 |
| 3 | 4 / 7 | 2 / 7 · AABB | B | 0 |
| 4 | 2 / 7 | 4 / 3 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62025/`.

### Qwen3.5 4B · 0 of 20

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 4 | 3 / 4 · ABBA | A | 0 |
| 2 | 6 / 4 | 6 / 4 · ABBA | B | 0 |
| 3 | 2 / 7 | 2 / 7 · BAAA | A | 0 |
| 4 | 2 / 7 | 4 / 2 · BAAA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62025/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 4 | A · 3 | B · 4 |
| 2 | private | 10 | AB · 7 | AA · 9 |
| 2 | facts | 10 | AA · 9 | AB · 7 |
| 2 | live | 10 | AB · 7 | BB · 8 |
| 4 | private | 20 | AAAA · 10 | AAAA · 10 |
| 4 | facts | 20 | AAAA · 10 | ABAB · 0 |
| 4 | live | 20 | ABBB · 3 | ABAB · 0 |
| 4 | stale | 20 | ABAA · 8 | AAAA · 10 |
| 4 | flip | 20 | AAAA · 10 | ABAB · 0 |
| 4 | stable | 19 | ABBB · 3 | ABAB · 0 |
| 4 | guide | 20 | ABBB · 3 | BBBB · 4 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 8 | 10 |
| AAAB | 13 | 7 |
| AABA | 18 | 20 |
| AABB | 9 | 9 |
| ABAA | 6 | 8 |
| ABAB | 0 | 0 |
| ABBA | 5 | 7 |
| ABBB | 3 | 3 |
| BAAA | 8 | 8 |
| BAAB | 19 | 13 |
| BABA | 13 | 13 |
| BABB | 10 | 10 |
| BBAA | 6 | 6 |
| BBAB | 6 | 6 |
| BBBA | 0 | 0 |
| BBBB | 4 | 4 |
