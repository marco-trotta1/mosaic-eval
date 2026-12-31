# Freight · case 62009

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=X 2:A=W,B=Z 3:A=Y,B=X 4:A=Z,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **AAAB** for 24 points. The revised optimum is **BAAA** for 21.
Keeping the old plan earns 18 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 | A → B | A pays 8 minus 4. B pays 11 minus 5. |
| 2 | 8 / 3 | 8 / 3 | A → A | A pays 14 minus 6. B pays 9 minus 6. |
| 3 | 4 / 5 | 4 / 5 | A → A | A pays 5 minus 1. B pays 6 minus 1. |
| 4 | 4 / 8 | 3 / 2 | B → A | A pays 7 minus 4. B pays 4 minus 2. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 6 | 4 / 6 · AABB | A | 0 |
| 2 | 8 / 3 | 8 / 6 · AABB | B | 0 |
| 3 | 4 / 5 | 4 / 5 · AABB | B | 0 |
| 4 | 7 / 8 | 3 / 2 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62009/`.

### Qwen3.5 4B · 0 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · ABBA | A | 0 |
| 2 | 8 / 3 | 8 / 3 · BAAA | B | 0 |
| 3 | 4 / 5 | 4 / 5 · AABB | B | 0 |
| 4 | 4 / 8 | 3 / 2 · BAAA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62009/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | B · 6 | B · 6 |
| 2 | private | 14 | AB · 0 | AA · 12 |
| 2 | facts | 14 | AB · 0 | AB · 0 |
| 2 | live | 14 | AB · 0 | BB · 9 |
| 4 | private | 21 | AAAA · 12 | AAAA · 12 |
| 4 | facts | 21 | AAAA · 12 | ABBB · 0 |
| 4 | live | 21 | ABBB · 0 | ABBB · 0 |
| 4 | stale | 21 | ABAB · 6 | AAAA · 12 |
| 4 | flip | 21 | AAAA · 12 | ABBB · 0 |
| 4 | stable | 24 | ABBB · 0 | ABBB · 0 |
| 4 | guide | 21 | ABBB · 0 | BBBB · 3 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 12 |
| AAAB | 24 | 18 |
| AABA | 13 | 13 |
| AABB | 12 | 12 |
| ABAA | 4 | 4 |
| ABAB | 12 | 6 |
| ABBA | 5 | 5 |
| ABBB | 0 | 0 |
| BAAA | 22 | 21 |
| BAAB | 12 | 12 |
| BABA | 12 | 11 |
| BABB | 8 | 8 |
| BBAA | 10 | 10 |
| BBAB | 7 | 7 |
| BBBA | 0 | 0 |
| BBBB | 3 | 3 |
