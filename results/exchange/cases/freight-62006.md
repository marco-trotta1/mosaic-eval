# Freight · case 62006

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=Y 2:A=Z,B=Y 3:A=W,B=X 4:A=Z,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **BABB** for 23 points. The revised optimum is **ABBB** for 23.
Keeping the old plan earns 15 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 9 | 5 / 1 | B → A | A pays 12 minus 7. B pays 6 minus 5. |
| 2 | 1 / 5 | 1 / 5 | A → B | A pays 2 minus 1. B pays 8 minus 3. |
| 3 | 6 / 7 | 6 / 7 | B → B | A pays 9 minus 3. B pays 8 minus 1. |
| 4 | 9 / 6 | 9 / 6 | B → B | A pays 11 minus 2. B pays 9 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 23 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 1 | 5 / 1 · AABB | A | 5 |
| 2 | 1 / 5 | 1 / 4 · AABB | B | 5 |
| 3 | 6 / 7 | 6 / 7 · AABB | B | 7 |
| 4 | 9 / 6 | 9 / 6 · AABB | B | 6 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62006/`.

### Qwen3.5 4B · 23 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 9 | 5 / 1 · AABB | A | 5 |
| 2 | 1 / 5 | 1 / 5 · BAAA | B | 5 |
| 3 | 6 / 7 | 6 / 7 · BAAA | B | 7 |
| 4 | 9 / 6 | 9 / 6 · AABB | B | 6 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62006/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 5 | A · 5 | B · 1 |
| 2 | private | 10 | AB · 10 | AA · 0 |
| 2 | facts | 10 | AB · 10 | AB · 10 |
| 2 | live | 10 | AB · 10 | BB · 0 |
| 4 | private | 23 | ABBB · 23 | AAAA · 6 |
| 4 | facts | 23 | AAAA · 6 | ABAB · 10 |
| 4 | live | 23 | ABBB · 23 | ABBB · 23 |
| 4 | stale | 23 | AAAB · 0 | AAAA · 6 |
| 4 | flip | 23 | ABAA · 11 | ABAB · 10 |
| 4 | stable | 23 | ABBB · 19 | ABAB · 6 |
| 4 | guide | 23 | ABBB · 23 | ABBA · 12 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 6 |
| AAAB | 0 | 0 |
| AABA | 7 | 7 |
| AABB | 13 | 13 |
| ABAA | 11 | 11 |
| ABAB | 6 | 10 |
| ABBA | 12 | 12 |
| ABBB | 19 | 23 |
| BAAA | 15 | 7 |
| BAAB | 10 | 2 |
| BABA | 16 | 8 |
| BABB | 23 | 15 |
| BBAA | 15 | 15 |
| BBAB | 0 | 0 |
| BBBA | 16 | 16 |
| BBBB | 13 | 13 |
