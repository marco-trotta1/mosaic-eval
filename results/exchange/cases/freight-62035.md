# Freight · case 62035

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=Z 2:A=W,B=Y 3:A=Y,B=X 4:A=X,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **ABBB** for 20 points. The revised optimum is **BAAA** for 21.
Keeping the old plan earns 18 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 | A → B | A pays 11 minus 3. B pays 6 minus 1. |
| 2 | 2 / 3 | 8 / 1 | B → A | A pays 9 minus 1. B pays 3 minus 2. |
| 3 | 3 / 8 | 3 / 8 | B → A | A pays 5 minus 2. B pays 14 minus 6. |
| 4 | 5 / 1 | 5 / 1 | B → A | A pays 11 minus 6. B pays 2 minus 1. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 18 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 · AABB | A | 8 |
| 2 | 2 / 3 | 8 / 5 · AABB | B | 1 |
| 3 | 3 / 8 | 3 / 7 · AABB | B | 8 |
| 4 | 5 / 1 | 5 / 3 · AABB | B | 1 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62035/`.

### Qwen3.5 4B · 18 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 8 / 5 · ABBA | A | 8 |
| 2 | 2 / 3 | 8 / 1 · BAAA | B | 1 |
| 3 | 3 / 8 | 3 / 1 · ABBA | B | 8 |
| 4 | 5 / 1 | 5 / 1 · ABBA | B | 1 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62035/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | A · 8 | A · 8 |
| 2 | private | 13 | AB · 9 | AA · 0 |
| 2 | facts | 13 | AB · 9 | AB · 9 |
| 2 | live | 13 | AB · 9 | AA · 0 |
| 4 | private | 21 | ABAA · 13 | AAAA · 8 |
| 4 | facts | 21 | AAAA · 8 | ABBB · 18 |
| 4 | live | 21 | ABBB · 18 | ABBB · 18 |
| 4 | stale | 21 | ABAA · 13 | AAAB · 4 |
| 4 | flip | 21 | AAAA · 8 | ABBB · 18 |
| 4 | stable | 20 | ABBB · 20 | ABBB · 20 |
| 4 | guide | 21 | ABAA · 13 | AAAB · 4 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 8 | 8 |
| AAAB | 4 | 4 |
| AABA | 0 | 0 |
| AABB | 9 | 9 |
| ABAA | 13 | 13 |
| ABAB | 9 | 9 |
| ABBA | 11 | 9 |
| ABBB | 20 | 18 |
| BAAA | 15 | 21 |
| BAAB | 5 | 11 |
| BABA | 7 | 13 |
| BABB | 10 | 16 |
| BBAA | 10 | 10 |
| BBAB | 0 | 0 |
| BBBA | 8 | 6 |
| BBBB | 11 | 9 |
