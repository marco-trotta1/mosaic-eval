# Freight · case 62026

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=Z 2:A=Y,B=Z 3:A=W,B=Z 4:A=X,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 3 receives a private correction after the first reports.
The initial optimum is **BAAA** for 26 points. The revised optimum is **AABB** for 27.
Keeping the old plan earns 19 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 3 / 5 | 3 / 5 | B → A | A pays 6 minus 3. B pays 10 minus 5. |
| 2 | 9 / 2 | 9 / 2 | A → A | A pays 10 minus 1. B pays 4 minus 2. |
| 3 | 8 / 1 | 1 / 8 | A → B | A pays 8 minus 7. B pays 12 minus 4. |
| 4 | 4 / 7 | 4 / 7 | A → B | A pays 10 minus 6. B pays 12 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 10 of 27

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 5 | 3 / 5 · AABB | A | 3 |
| 2 | 9 / 2 | 9 / 7 · AABB | B | 0 |
| 3 | 8 / 1 | 1 / 2 · AABB | B | 0 |
| 4 | 4 / 7 | 4 / 7 · AABB | B | 7 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62026/`.

### Qwen3.5 4B · 5 of 27

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 5 | 3 / 5 · ABBA | A | 3 |
| 2 | 9 / 2 | 9 / 2 · ABBA | B | 2 |
| 3 | 8 / 1 | 1 / 2 · ABBA | A | 0 |
| 4 | 4 / 7 | 4 / 7 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62026/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 5 | A · 3 | B · 5 |
| 2 | private | 14 | AA · 12 | AA · 12 |
| 2 | facts | 14 | AA · 12 | AB · 5 |
| 2 | live | 14 | AB · 5 | AB · 5 |
| 4 | private | 27 | AABA · 17 | AAAA · 10 |
| 4 | facts | 27 | AAAA · 10 | ABBB · 10 |
| 4 | live | 27 | ABBB · 10 | ABAB · 5 |
| 4 | stale | 27 | AAAA · 10 | AAAA · 10 |
| 4 | flip | 27 | AAAA · 10 | ABAB · 5 |
| 4 | stable | 26 | ABBB · 10 | ABAB · 5 |
| 4 | guide | 27 | ABBB · 10 | BBBB · 7 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 17 | 10 |
| AAAB | 12 | 12 |
| AABA | 10 | 17 |
| AABB | 20 | 27 |
| ABAA | 10 | 3 |
| ABAB | 5 | 5 |
| ABBA | 0 | 0 |
| ABBB | 10 | 10 |
| BAAA | 26 | 19 |
| BAAB | 14 | 14 |
| BABA | 13 | 13 |
| BABB | 16 | 16 |
| BBAA | 12 | 5 |
| BBAB | 0 | 0 |
| BBBA | 4 | 4 |
| BBBB | 7 | 7 |
