# Freight · case 62007

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=X 2:A=Z,B=X 3:A=Z,B=Y 4:A=Y,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 3 receives a private correction after the first reports.
The initial optimum is **ABAA** for 16 points. The revised optimum is **AABB** for 19.
Keeping the old plan earns 16 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 8 | 1 / 8 | A → A | A pays 2 minus 1. B pays 15 minus 7. |
| 2 | 3 / 4 | 3 / 4 | B → A | A pays 6 minus 3. B pays 6 minus 2. |
| 3 | 6 / 2 | 6 / 7 | A → B | A pays 11 minus 5. B pays 10 minus 3. |
| 4 | 5 / 8 | 5 / 8 | A → B | A pays 7 minus 2. B pays 10 minus 2. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 8 of 19

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 8 | 1 / 8 · AABB | A | 1 |
| 2 | 6 / 6 | 3 / 4 · AABB | B | 0 |
| 3 | 6 / 2 | 6 / 7 · AABB | B | 7 |
| 4 | 5 / 8 | 5 / 8 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62007/`.

### Qwen3.5 4B · 7 of 19

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 8 | 1 / 8 · AABB | B | 0 |
| 2 | 3 / 4 | 3 / 4 · BAAA | B | 0 |
| 3 | 6 / 2 | 6 / 7 · ABBA | B | 7 |
| 4 | 5 / 8 | 5 / 8 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62007/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | A · 1 | B · 8 |
| 2 | private | 11 | AB · 5 | AA · 4 |
| 2 | facts | 11 | AB · 5 | AB · 5 |
| 2 | live | 11 | AB · 5 | AB · 5 |
| 4 | private | 19 | ABBA · 5 | AAAA · 6 |
| 4 | facts | 19 | AAAA · 6 | ABBB · 8 |
| 4 | live | 19 | ABBB · 8 | BBBB · 7 |
| 4 | stale | 19 | ABBA · 5 | AAAA · 6 |
| 4 | flip | 19 | AAAA · 6 | ABAB · 7 |
| 4 | stable | 16 | ABBB · 3 | ABBB · 3 |
| 4 | guide | 19 | ABBB · 8 | BBBB · 7 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 6 |
| AAAB | 9 | 9 |
| AABA | 4 | 4 |
| AABB | 14 | 19 |
| ABAA | 16 | 16 |
| ABAB | 7 | 7 |
| ABBA | 5 | 5 |
| ABBB | 3 | 8 |
| BAAA | 13 | 13 |
| BAAB | 0 | 0 |
| BABA | 11 | 11 |
| BABB | 5 | 10 |
| BBAA | 11 | 11 |
| BBAB | 6 | 6 |
| BBBA | 0 | 0 |
| BBBB | 2 | 7 |
