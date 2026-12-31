# Freight · case 62022

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=X,B=Z 3:A=Y,B=X 4:A=X,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **BBAA** for 21 points. The revised optimum is **ABAB** for 21.
Keeping the old plan earns 18 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 3 / 9 | 5 / 6 | B → A | A pays 6 minus 1. B pays 10 minus 4. |
| 2 | 1 / 3 | 1 / 3 | B → B | A pays 7 minus 6. B pays 6 minus 3. |
| 3 | 6 / 4 | 6 / 4 | A → A | A pays 11 minus 5. B pays 10 minus 6. |
| 4 | 3 / 7 | 3 / 7 | A → B | A pays 6 minus 3. B pays 10 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 10 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 9 | 5 / 6 · AABB | A | 0 |
| 2 | 1 / 1 | 1 / 3 · AABB | B | 3 |
| 3 | 6 / 4 | 6 / 4 · AABB | B | 0 |
| 4 | 3 / 7 | 3 / 7 · AABB | B | 7 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62022/`.

### Qwen3.5 4B · 10 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 9 | 5 / 6 · ABBA | A | 0 |
| 2 | 1 / 3 | 1 / 2 · BAAA | B | 3 |
| 3 | 6 / 4 | 6 / 4 · BAAA | B | 0 |
| 4 | 3 / 7 | 3 / 7 · ABBA | B | 7 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62022/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | B · 6 | B · 6 |
| 2 | private | 9 | AB · 8 | AA · 0 |
| 2 | facts | 9 | AB · 8 | AB · 8 |
| 2 | live | 9 | AB · 8 | AB · 8 |
| 4 | private | 21 | ABAA · 9 | AAAA · 6 |
| 4 | facts | 21 | AAAA · 6 | ABBB · 10 |
| 4 | live | 21 | ABBB · 10 | ABBB · 10 |
| 4 | stale | 21 | ABAA · 9 | AAAA · 6 |
| 4 | flip | 21 | AAAA · 6 | ABBB · 10 |
| 4 | stable | 21 | ABBB · 10 | ABBB · 10 |
| 4 | guide | 21 | ABBB · 10 | ABBA · 3 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 6 |
| AAAB | 13 | 13 |
| AABA | 0 | 0 |
| AABB | 7 | 7 |
| ABAA | 9 | 9 |
| ABAB | 19 | 21 |
| ABBA | 3 | 3 |
| ABBB | 10 | 10 |
| BAAA | 15 | 12 |
| BAAB | 7 | 7 |
| BABA | 9 | 6 |
| BABB | 0 | 0 |
| BBAA | 21 | 18 |
| BBAB | 9 | 9 |
| BBBA | 12 | 9 |
| BBBB | 7 | 7 |
