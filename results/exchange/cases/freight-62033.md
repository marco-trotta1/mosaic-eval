# Freight · case 62033

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=Z 2:A=W,B=Z 3:A=X,B=Z 4:A=Z,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **BAAB** for 19 points. The revised optimum is **AAAA** for 15.
Keeping the old plan earns 12 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 2 / 4 | 2 / 4 | B → A | A pays 7 minus 5. B pays 5 minus 1. |
| 2 | 4 / 3 | 4 / 3 | A → A | A pays 7 minus 3. B pays 7 minus 4. |
| 3 | 2 / 6 | 2 / 6 | A → A | A pays 7 minus 5. B pays 13 minus 7. |
| 4 | 2 / 9 | 7 / 2 | B → A | A pays 12 minus 5. B pays 7 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 4 | 2 / 5 · AABB | A | 0 |
| 2 | 7 / 7 | 4 / 3 · AABB | B | 0 |
| 3 | 2 / 6 | 2 / 6 · AABB | B | 0 |
| 4 | 2 / 9 | 7 / 2 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62033/`.

### Qwen3.5 4B · 2 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 4 | 2 / 4 · AABB | B | 0 |
| 2 | 4 / 3 | 3 / 4 · AABB | B | 0 |
| 3 | 2 / 6 | 2 / 6 · AABB | B | 0 |
| 4 | 2 / 9 | 7 / 2 · BAAA | B | 2 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62033/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 4 | A · 2 | B · 4 |
| 2 | private | 8 | AB · 5 | AA · 6 |
| 2 | facts | 8 | AB · 5 | AB · 5 |
| 2 | live | 8 | AB · 5 | AB · 5 |
| 4 | private | 15 | AAAB · 6 | AAAA · 15 |
| 4 | facts | 15 | AAAB · 6 | ABBB · 0 |
| 4 | live | 15 | ABBB · 0 | BBBB · 2 |
| 4 | stale | 15 | ABAB · 5 | AAAA · 15 |
| 4 | flip | 15 | AAAA · 15 | ABBB · 0 |
| 4 | stable | 19 | ABBB · 0 | BBBB · 9 |
| 4 | guide | 15 | ABBB · 0 | BBBB · 2 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 10 | 15 |
| AAAB | 6 | 6 |
| AABA | 6 | 6 |
| AABB | 10 | 10 |
| ABAA | 4 | 4 |
| ABAB | 5 | 5 |
| ABBA | 2 | 2 |
| ABBB | 0 | 0 |
| BAAA | 6 | 6 |
| BAAB | 19 | 12 |
| BABA | 4 | 4 |
| BABB | 13 | 6 |
| BBAA | 2 | 2 |
| BBAB | 11 | 4 |
| BBBA | 0 | 0 |
| BBBB | 9 | 2 |
