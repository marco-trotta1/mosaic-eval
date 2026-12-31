# Freight · case 62028

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=W 2:A=X,B=Z 3:A=Y,B=X 4:A=X,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **ABBB** for 21 points. The revised optimum is **BBAA** for 22.
Keeping the old plan earns 14 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 6 | 1 / 9 | A → B | A pays 3 minus 2. B pays 11 minus 2. |
| 2 | 5 / 1 | 5 / 1 | B → B | A pays 7 minus 2. B pays 4 minus 3. |
| 3 | 4 / 7 | 4 / 7 | B → A | A pays 10 minus 6. B pays 8 minus 1. |
| 4 | 8 / 5 | 8 / 5 | B → A | A pays 14 minus 6. B pays 11 minus 6. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 14 of 22

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 6 | 1 / 1 · AABB | A | 1 |
| 2 | 5 / 1 | 5 / 3 · AABB | B | 1 |
| 3 | 4 / 7 | 4 / 7 · AABB | B | 7 |
| 4 | 8 / 5 | 8 / 6 · AABB | B | 5 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62028/`.

### Qwen3.5 4B · 14 of 22

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 6 | 1 / 1 · ABBA | A | 1 |
| 2 | 5 / 1 | 5 / 1 · BAAA | B | 1 |
| 3 | 4 / 7 | 4 / 7 · AABB | B | 7 |
| 4 | 8 / 5 | 8 / 5 · ABBA | B | 5 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62028/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 9 | B · 9 | A · 1 |
| 2 | private | 14 | AB · 2 | AA · 6 |
| 2 | facts | 14 | AA · 6 | AB · 2 |
| 2 | live | 14 | AB · 2 | AB · 2 |
| 4 | private | 22 | AAAA · 0 | AAAA · 0 |
| 4 | facts | 22 | AAAA · 0 | ABAB · 6 |
| 4 | live | 22 | ABBB · 14 | ABBB · 14 |
| 4 | stale | 22 | AAAA · 0 | AAAB · 10 |
| 4 | flip | 22 | AAAA · 0 | ABBB · 14 |
| 4 | stable | 21 | ABBB · 21 | ABBB · 21 |
| 4 | guide | 22 | AAAA · 0 | ABAB · 6 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 10 | 10 |
| AABA | 8 | 1 |
| AABB | 13 | 6 |
| ABAA | 9 | 9 |
| ABAB | 6 | 6 |
| ABBA | 9 | 2 |
| ABBB | 21 | 14 |
| BAAA | 10 | 13 |
| BAAB | 9 | 9 |
| BABA | 6 | 9 |
| BABB | 0 | 0 |
| BBAA | 19 | 22 |
| BBAB | 5 | 5 |
| BBBA | 7 | 10 |
| BBBB | 8 | 8 |
