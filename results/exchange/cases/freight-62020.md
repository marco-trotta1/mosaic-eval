# Freight · case 62020

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=Y 2:A=X,B=Z 3:A=W,B=Z 4:A=Y,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **BBAB** for 22 points. The revised optimum is **ABAA** for 28.
Keeping the old plan earns 19 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 7 | 9 / 4 | B → A | A pays 13 minus 4. B pays 6 minus 2. |
| 2 | 9 / 8 | 9 / 8 | B → B | A pays 16 minus 7. B pays 14 minus 6. |
| 3 | 5 / 6 | 5 / 6 | A → A | A pays 12 minus 7. B pays 7 minus 1. |
| 4 | 6 / 2 | 6 / 2 | B → A | A pays 9 minus 3. B pays 4 minus 2. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 1 | 9 / 8 · AABB | A | 0 |
| 2 | 9 / 8 | 9 / 8 · AABB | B | 0 |
| 3 | 5 / 6 | 5 / 8 · AABB | B | 0 |
| 4 | 6 / 2 | 6 / 2 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62020/`.

### Qwen3.5 4B · 0 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 7 | 9 / 4 · ABBA | A | 0 |
| 2 | 9 / 8 | 9 / 8 · BAAA | B | 0 |
| 3 | 5 / 6 | 5 / 6 · ABBA | B | 0 |
| 4 | 6 / 2 | 6 / 2 · BABA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62020/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 9 | B · 4 | B · 4 |
| 2 | private | 17 | AB · 17 | AA · 0 |
| 2 | facts | 17 | AB · 17 | AB · 17 |
| 2 | live | 17 | AB · 17 | AB · 17 |
| 4 | private | 28 | ABAA · 28 | AAAA · 11 |
| 4 | facts | 28 | AAAA · 11 | ABBB · 0 |
| 4 | live | 28 | ABBB · 0 | ABBB · 0 |
| 4 | stale | 28 | ABAA · 28 | AAAA · 11 |
| 4 | flip | 28 | AAAA · 11 | ABBB · 0 |
| 4 | stable | 22 | ABBB · 0 | ABBB · 0 |
| 4 | guide | 28 | ABBB · 0 | ABBB · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 11 | 11 |
| AAAB | 5 | 5 |
| AABA | 12 | 12 |
| AABB | 6 | 6 |
| ABAA | 20 | 28 |
| ABAB | 13 | 13 |
| ABBA | 7 | 15 |
| ABBB | 0 | 0 |
| BAAA | 14 | 14 |
| BAAB | 12 | 9 |
| BABA | 15 | 15 |
| BABB | 13 | 10 |
| BBAA | 13 | 13 |
| BBAB | 22 | 19 |
| BBBA | 0 | 0 |
| BBBB | 9 | 6 |
