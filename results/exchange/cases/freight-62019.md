# Freight · case 62019

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=X 2:A=Z,B=W 3:A=W,B=Z 4:A=Z,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 3 receives a private correction after the first reports.
The initial optimum is **BBBB** for 23 points. The revised optimum is **BAAB** for 23.
Keeping the old plan earns 17 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 9 / 8 | 9 / 8 | B → B | A pays 10 minus 1. B pays 12 minus 4. |
| 2 | 6 / 4 | 6 / 4 | B → A | A pays 11 minus 5. B pays 8 minus 4. |
| 3 | 5 / 9 | 7 / 3 | B → A | A pays 10 minus 3. B pays 7 minus 4. |
| 4 | 4 / 2 | 4 / 2 | B → B | A pays 10 minus 6. B pays 6 minus 4. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 5 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 8 | 9 / 8 · AABB | A | 0 |
| 2 | 6 / 4 | 6 / 4 · AABB | B | 0 |
| 3 | 5 / 9 | 7 / 3 · AABB | B | 3 |
| 4 | 4 / 2 | 4 / 2 · AABB | B | 2 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62019/`.

### Qwen3.5 4B · 2 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 8 | 9 / 8 · ABBA | A | 0 |
| 2 | 6 / 4 | 6 / 4 · BAAA | B | 0 |
| 3 | 5 / 9 | 7 / 3 · BAAA | A | 0 |
| 4 | 4 / 2 | 4 / 2 · BAAA | B | 2 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62019/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 9 | A · 9 | A · 9 |
| 2 | private | 15 | AB · 0 | AA · 15 |
| 2 | facts | 15 | AB · 0 | AB · 0 |
| 2 | live | 15 | AB · 0 | AB · 0 |
| 4 | private | 23 | ABBB · 5 | AAAA · 0 |
| 4 | facts | 23 | AAAA · 0 | ABAB · 2 |
| 4 | live | 23 | ABBB · 5 | ABAB · 2 |
| 4 | stale | 23 | ABBB · 5 | AAAA · 0 |
| 4 | flip | 23 | AAAA · 0 | ABAA · 4 |
| 4 | stable | 23 | ABBB · 11 | ABAB · 2 |
| 4 | guide | 23 | ABBB · 5 | ABAB · 2 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 8 | 8 |
| AABA | 9 | 9 |
| AABB | 11 | 11 |
| ABAA | 4 | 4 |
| ABAB | 2 | 2 |
| ABBA | 0 | 0 |
| ABBB | 11 | 5 |
| BAAA | 13 | 15 |
| BAAB | 21 | 23 |
| BABA | 8 | 8 |
| BABB | 10 | 10 |
| BBAA | 12 | 12 |
| BBAB | 10 | 10 |
| BBBA | 12 | 12 |
| BBBB | 23 | 17 |
