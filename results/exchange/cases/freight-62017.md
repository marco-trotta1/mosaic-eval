# Freight · case 62017

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=Y,B=X 3:A=Y,B=Z 4:A=W,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **AABA** for 22 points. The revised optimum is **BABB** for 28.
Keeping the old plan earns 20 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 6 / 9 | A → B | A pays 7 minus 1. B pays 12 minus 3. |
| 2 | 4 / 6 | 4 / 6 | A → A | A pays 10 minus 6. B pays 8 minus 2. |
| 3 | 1 / 6 | 1 / 6 | B → B | A pays 4 minus 3. B pays 11 minus 5. |
| 4 | 4 / 9 | 4 / 9 | A → B | A pays 7 minus 3. B pays 14 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 6 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 6 / 9 · AABB | A | 0 |
| 2 | 4 / 6 | 4 / 6 · AABB | B | 0 |
| 3 | 1 / 6 | 4 / 6 · AABB | B | 6 |
| 4 | 7 / 9 | 4 / 9 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62017/`.

### Qwen3.5 4B · 6 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 6 / 9 · ABBA | A | 0 |
| 2 | 4 / 6 | 4 / 6 · BAAA | B | 0 |
| 3 | 4 / 1 | 1 / 4 · BAAA | B | 6 |
| 4 | 4 / 9 | 4 / 9 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62017/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 9 | B · 9 | A · 6 |
| 2 | private | 15 | AB · 0 | AA · 10 |
| 2 | facts | 15 | AB · 0 | AB · 0 |
| 2 | live | 15 | AB · 0 | BB · 15 |
| 4 | private | 28 | AABA · 20 | AAAA · 10 |
| 4 | facts | 28 | AAAA · 10 | ABBB · 6 |
| 4 | live | 28 | ABBB · 6 | ABBB · 6 |
| 4 | stale | 28 | AAAA · 10 | AAAA · 10 |
| 4 | flip | 28 | AAAA · 10 | ABAB · 1 |
| 4 | stable | 22 | ABBB · 6 | ABBB · 6 |
| 4 | guide | 28 | ABBB · 6 | ABBB · 6 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 10 |
| AAAB | 0 | 0 |
| AABA | 22 | 20 |
| AABB | 10 | 10 |
| ABAA | 5 | 5 |
| ABAB | 1 | 1 |
| ABBA | 10 | 10 |
| ABBB | 6 | 6 |
| BAAA | 0 | 0 |
| BAAB | 11 | 18 |
| BABA | 10 | 10 |
| BABB | 21 | 28 |
| BBAA | 7 | 7 |
| BBAB | 3 | 10 |
| BBBA | 12 | 12 |
| BBBB | 8 | 15 |
