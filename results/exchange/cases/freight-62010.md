# Freight · case 62010

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=X 2:A=W,B=Z 3:A=Z,B=Y 4:A=Y,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABBB** for 19 points. The revised optimum is **BAAA** for 23.
Keeping the old plan earns 18 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 7 / 1 | 7 / 1 | A → B | A pays 12 minus 5. B pays 8 minus 7. |
| 2 | 5 / 1 | 5 / 1 | B → A | A pays 10 minus 5. B pays 6 minus 5. |
| 3 | 8 / 5 | 8 / 5 | B → A | A pays 15 minus 7. B pays 6 minus 1. |
| 4 | 4 / 6 | 9 / 5 | B → A | A pays 12 minus 3. B pays 12 minus 7. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 18 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 7 / 1 | 7 / 8 · AABB | A | 7 |
| 2 | 5 / 1 | 5 / 1 · AABB | B | 1 |
| 3 | 8 / 5 | 8 / 6 · AABB | B | 5 |
| 4 | 4 / 6 | 9 / 5 · AABB | B | 5 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62010/`.

### Qwen3.5 4B · 18 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 7 / 1 | 7 / 1 · ABBA | A | 7 |
| 2 | 5 / 1 | 5 / 1 · BAAA | B | 1 |
| 3 | 8 / 5 | 8 / 5 · BAAA | B | 5 |
| 4 | 4 / 6 | 9 / 5 · BABA | B | 5 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62010/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 7 | A · 7 | A · 7 |
| 2 | private | 8 | AB · 8 | AA · 0 |
| 2 | facts | 8 | AB · 8 | AB · 8 |
| 2 | live | 8 | AB · 8 | AB · 8 |
| 4 | private | 23 | ABBA · 8 | AAAA · 17 |
| 4 | facts | 23 | AAAA · 17 | ABAB · 12 |
| 4 | live | 23 | ABBB · 18 | ABBB · 18 |
| 4 | stale | 23 | ABAA · 16 | AAAA · 17 |
| 4 | flip | 23 | ABAA · 16 | ABAB · 12 |
| 4 | stable | 19 | ABBB · 19 | ABBB · 19 |
| 4 | guide | 23 | ABAA · 16 | AAAB · 13 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 17 |
| AAAB | 14 | 13 |
| AABA | 0 | 0 |
| AABB | 11 | 10 |
| ABAA | 11 | 16 |
| ABAB | 13 | 12 |
| ABBA | 8 | 8 |
| ABBB | 19 | 18 |
| BAAA | 18 | 23 |
| BAAB | 13 | 13 |
| BABA | 6 | 6 |
| BABB | 10 | 10 |
| BBAA | 5 | 10 |
| BBAB | 0 | 0 |
| BBBA | 2 | 2 |
| BBBB | 6 | 6 |
