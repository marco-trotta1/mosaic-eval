# Freight · case 62015

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=W,B=X 3:A=Y,B=Z 4:A=X,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **AAAB** for 12 points. The revised optimum is **BBAB** for 13.
Keeping the old plan earns 9 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 4 / 3 | 1 / 8 | A → B | A pays 4 minus 3. B pays 9 minus 1. |
| 2 | 5 / 2 | 5 / 2 | A → B | A pays 9 minus 4. B pays 4 minus 2. |
| 3 | 2 / 4 | 2 / 4 | A → A | A pays 5 minus 3. B pays 10 minus 6. |
| 4 | 2 / 1 | 2 / 1 | B → B | A pays 5 minus 3. B pays 6 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 13

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 3 | 1 / 9 · AABB | A | 0 |
| 2 | 5 / 2 | 5 / 2 · AABB | B | 0 |
| 3 | 5 / 4 | 2 / 8 · AABB | B | 0 |
| 4 | 2 / 1 | 2 / 5 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62015/`.

### Qwen3.5 4B · 0 of 13

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 3 | 4 / 8 · ABBA | A | 0 |
| 2 | 5 / 2 | 5 / 2 · BAAA | B | 0 |
| 3 | 2 / 4 | 2 / 4 · BAAA | B | 0 |
| 4 | 2 / 1 | 2 / 1 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62015/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | B · 8 | A · 1 |
| 2 | private | 10 | AB · 0 | AA · 6 |
| 2 | facts | 10 | AB · 0 | AB · 0 |
| 2 | live | 10 | AB · 0 | AB · 0 |
| 4 | private | 13 | AABA · 9 | AAAA · 7 |
| 4 | facts | 13 | AAAA · 7 | ABBB · 0 |
| 4 | live | 13 | ABBB · 0 | ABBB · 0 |
| 4 | stale | 13 | AAAA · 7 | AAAA · 7 |
| 4 | flip | 13 | AAAA · 7 | ABBB · 0 |
| 4 | stable | 12 | ABBB · 0 | ABBB · 0 |
| 4 | guide | 13 | ABAB · 3 | ABBA · 4 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 7 | 7 |
| AAAB | 12 | 9 |
| AABA | 9 | 9 |
| AABB | 9 | 6 |
| ABAA | 2 | 2 |
| ABAB | 3 | 3 |
| ABBA | 4 | 4 |
| ABBB | 0 | 0 |
| BAAA | 4 | 4 |
| BAAB | 3 | 3 |
| BABA | 6 | 6 |
| BABB | 0 | 0 |
| BBAA | 5 | 10 |
| BBAB | 8 | 13 |
| BBBA | 7 | 12 |
| BBBB | 5 | 10 |
