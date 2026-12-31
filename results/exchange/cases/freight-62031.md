# Freight · case 62031

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=W 2:A=X,B=Z 3:A=X,B=Z 4:A=Y,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **BBAA** for 18 points. The revised optimum is **BABA** for 16.
Keeping the old plan earns 12 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 4 / 1 | 4 / 1 | B → B | A pays 5 minus 1. B pays 3 minus 2. |
| 2 | 2 / 7 | 3 / 1 | B → A | A pays 10 minus 7. B pays 2 minus 1. |
| 3 | 4 / 6 | 4 / 6 | A → B | A pays 6 minus 2. B pays 9 minus 3. |
| 4 | 6 / 7 | 6 / 7 | A → A | A pays 11 minus 5. B pays 11 minus 4. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 7 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 1 | 4 / 3 · AABB | A | 0 |
| 2 | 2 / 7 | 3 / 1 · AABB | B | 0 |
| 3 | 4 / 6 | 4 / 9 · AABB | B | 0 |
| 4 | 6 / 7 | 6 / 7 · AABB | B | 7 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62031/`.

### Qwen3.5 4B · 7 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 1 | 4 / 2 · ABBA | A | 0 |
| 2 | 2 / 7 | 3 / 1 · BAAA | B | 0 |
| 3 | 4 / 6 | 4 / 6 · BAAA | B | 0 |
| 4 | 6 / 7 | 6 / 7 · BAAA | B | 7 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62031/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 4 | A · 4 | A · 4 |
| 2 | private | 7 | AB · 0 | AA · 7 |
| 2 | facts | 7 | AB · 0 | AB · 0 |
| 2 | live | 7 | AB · 0 | BB · 2 |
| 4 | private | 16 | AABB · 10 | AAAA · 10 |
| 4 | facts | 16 | AAAA · 10 | ABBB · 7 |
| 4 | live | 16 | ABBB · 7 | ABBB · 7 |
| 4 | stale | 16 | ABBB · 7 | AAAA · 10 |
| 4 | flip | 16 | ABAA · 10 | ABBB · 7 |
| 4 | stable | 18 | ABBB · 7 | ABBB · 7 |
| 4 | guide | 16 | ABAB · 11 | BBAB · 5 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 10 | 10 |
| AAAB | 11 | 11 |
| AABA | 8 | 9 |
| AABB | 9 | 10 |
| ABAA | 10 | 10 |
| ABAB | 11 | 11 |
| ABBA | 6 | 6 |
| ABBB | 7 | 7 |
| BAAA | 7 | 7 |
| BAAB | 0 | 0 |
| BABA | 15 | 16 |
| BABB | 8 | 9 |
| BBAA | 18 | 12 |
| BBAB | 11 | 5 |
| BBBA | 7 | 7 |
| BBBB | 0 | 0 |
