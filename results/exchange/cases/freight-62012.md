# Freight · case 62012

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=Z 2:A=Z,B=W 3:A=X,B=Z 4:A=Z,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABBB** for 28 points. The revised optimum is **ABAA** for 29.
Keeping the old plan earns 25 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 | A → A | A pays 9 minus 1. B pays 11 minus 6. |
| 2 | 1 / 9 | 1 / 9 | B → B | A pays 6 minus 5. B pays 14 minus 5. |
| 3 | 3 / 7 | 3 / 7 | B → A | A pays 10 minus 7. B pays 14 minus 7. |
| 4 | 1 / 4 | 9 / 1 | B → A | A pays 10 minus 1. B pays 2 minus 1. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 25 of 29

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 · AABB | A | 8 |
| 2 | 1 / 1 | 1 / 9 · AABB | B | 9 |
| 3 | 3 / 7 | 3 / 7 · AABB | B | 7 |
| 4 | 1 / 1 | 9 / 3 · AABB | B | 1 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62012/`.

### Qwen3.5 4B · 25 of 29

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 · ABBA | A | 8 |
| 2 | 1 / 9 | 1 / 9 · BAAA | B | 9 |
| 3 | 3 / 7 | 3 / 7 · AABB | B | 7 |
| 4 | 1 / 4 | 9 / 1 · BAAA | B | 1 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62012/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | A · 8 | A · 8 |
| 2 | private | 17 | AB · 17 | AA · 9 |
| 2 | facts | 17 | AB · 17 | AB · 17 |
| 2 | live | 17 | AB · 17 | AB · 17 |
| 4 | private | 29 | ABAA · 29 | AAAA · 11 |
| 4 | facts | 29 | ABAA · 29 | ABBB · 25 |
| 4 | live | 29 | ABBB · 25 | ABBB · 25 |
| 4 | stale | 29 | ABAA · 29 | AAAA · 11 |
| 4 | flip | 29 | AAAA · 11 | ABBA · 17 |
| 4 | stable | 28 | ABBB · 28 | ABBA · 17 |
| 4 | guide | 29 | ABBB · 25 | ABBB · 25 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 11 | 11 |
| AAAB | 9 | 9 |
| AABA | 8 | 8 |
| AABB | 12 | 9 |
| ABAA | 21 | 29 |
| ABAB | 17 | 17 |
| ABBA | 17 | 17 |
| ABBB | 28 | 25 |
| BAAA | 3 | 3 |
| BAAB | 0 | 0 |
| BABA | 0 | 0 |
| BABB | 4 | 1 |
| BBAA | 12 | 12 |
| BBAB | 14 | 14 |
| BBBA | 9 | 9 |
| BBBB | 13 | 10 |
