# Freight · case 62023

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=Z 2:A=Z,B=W 3:A=Z,B=X 4:A=Y,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **BBBA** for 22 points. The revised optimum is **AABB** for 27.
Keeping the old plan earns 22 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 | B → A | A pays 10 minus 6. B pays 11 minus 5. |
| 2 | 2 / 4 | 9 / 4 | B → A | A pays 16 minus 7. B pays 5 minus 1. |
| 3 | 1 / 5 | 1 / 5 | B → B | A pays 3 minus 2. B pays 12 minus 7. |
| 4 | 7 / 9 | 7 / 9 | A → B | A pays 8 minus 1. B pays 14 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 9 of 27

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · AABB | A | 4 |
| 2 | 2 / 4 | 9 / 4 · AABB | B | 0 |
| 3 | 3 / 5 | 1 / 2 · AABB | B | 5 |
| 4 | 7 / 9 | 7 / 9 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62023/`.

### Qwen3.5 4B · 9 of 27

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · ABBA | A | 4 |
| 2 | 2 / 4 | 9 / 4 · BAAA | B | 0 |
| 3 | 1 / 5 | 1 / 5 · AABB | B | 5 |
| 4 | 7 / 9 | 7 / 9 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62023/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | A · 4 | B · 6 |
| 2 | private | 13 | AB · 8 | AA · 13 |
| 2 | facts | 13 | AB · 8 | AB · 8 |
| 2 | live | 13 | AB · 8 | BB · 10 |
| 4 | private | 27 | ABAA · 5 | AAAA · 0 |
| 4 | facts | 27 | AAAA · 0 | ABBB · 9 |
| 4 | live | 27 | ABBB · 9 | ABBB · 9 |
| 4 | stale | 27 | ABAB · 5 | AAAA · 0 |
| 4 | flip | 27 | ABAA · 5 | ABBB · 9 |
| 4 | stable | 22 | ABBB · 9 | ABBB · 9 |
| 4 | guide | 27 | ABBB · 9 | BBBB · 11 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 13 | 13 |
| AABA | 7 | 14 |
| AABB | 20 | 27 |
| ABAA | 5 | 5 |
| ABAB | 5 | 5 |
| ABBA | 9 | 9 |
| ABBB | 9 | 9 |
| BAAA | 7 | 7 |
| BAAB | 9 | 9 |
| BABA | 12 | 12 |
| BABB | 14 | 14 |
| BBAA | 11 | 11 |
| BBAB | 0 | 0 |
| BBBA | 22 | 22 |
| BBBB | 11 | 11 |
