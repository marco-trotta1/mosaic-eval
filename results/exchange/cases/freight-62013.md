# Freight · case 62013

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=X 2:A=W,B=X 3:A=Y,B=W 4:A=Y,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABBA** for 17 points. The revised optimum is **ABAB** for 16.
Keeping the old plan earns 13 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 3 | 1 / 3 | A → A | A pays 6 minus 5. B pays 6 minus 3. |
| 2 | 5 / 3 | 5 / 3 | B → B | A pays 6 minus 1. B pays 9 minus 6. |
| 3 | 4 / 8 | 4 / 8 | B → A | A pays 7 minus 3. B pays 14 minus 6. |
| 4 | 5 / 4 | 1 / 8 | A → B | A pays 2 minus 1. B pays 15 minus 7. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 4 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 1 | 1 / 1 · AABB | A | 1 |
| 2 | 5 / 3 | 5 / 3 · AABB | B | 3 |
| 3 | 4 / 8 | 4 / 8 · AABB | B | 0 |
| 4 | 5 / 4 | 1 / 1 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62013/`.

### Qwen3.5 4B · 0 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 3 | 1 / 3 · AABB | B | 0 |
| 2 | 5 / 3 | 5 / 3 · BAAA | B | 0 |
| 3 | 1 / 8 | 4 / 1 · BAAA | B | 0 |
| 4 | 5 / 4 | 1 / 8 · AABB | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62013/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 3 | A · 1 | B · 3 |
| 2 | private | 8 | AB · 4 | AA · 6 |
| 2 | facts | 8 | AB · 4 | AB · 4 |
| 2 | live | 8 | AB · 4 | AB · 4 |
| 4 | private | 16 | AABB · 1 | ABAA · 4 |
| 4 | facts | 16 | AAAB · 5 | ABAB · 16 |
| 4 | live | 16 | ABBB · 4 | BBBB · 0 |
| 4 | stale | 16 | AABB · 1 | AAAA · 6 |
| 4 | flip | 16 | AAAA · 6 | ABAB · 16 |
| 4 | stable | 17 | ABBB · 4 | BBBA · 13 |
| 4 | guide | 16 | ABBB · 4 | BBAA · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 6 |
| AAAB | 5 | 5 |
| AABA | 6 | 2 |
| AABB | 1 | 1 |
| ABAA | 4 | 4 |
| ABAB | 12 | 16 |
| ABBA | 17 | 13 |
| ABBB | 4 | 4 |
| BAAA | 8 | 8 |
| BAAB | 7 | 7 |
| BABA | 8 | 4 |
| BABB | 3 | 3 |
| BBAA | 0 | 0 |
| BBAB | 8 | 12 |
| BBBA | 13 | 9 |
| BBBB | 0 | 0 |
