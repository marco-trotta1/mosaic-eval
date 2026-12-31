# Freight · case 62034

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=X 2:A=Z,B=W 3:A=X,B=Y 4:A=X,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **ABBA** for 20 points. The revised optimum is **BBBB** for 25.
Keeping the old plan earns 17 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 5 / 8 | A → B | A pays 9 minus 4. B pays 15 minus 7. |
| 2 | 7 / 2 | 7 / 2 | B → B | A pays 12 minus 5. B pays 6 minus 4. |
| 3 | 4 / 8 | 4 / 8 | B → B | A pays 9 minus 5. B pays 12 minus 4. |
| 4 | 2 / 7 | 2 / 7 | A → B | A pays 6 minus 4. B pays 12 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 10 of 25

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 5 / 8 · AABB | A | 0 |
| 2 | 7 / 2 | 7 / 2 · AABB | B | 2 |
| 3 | 4 / 8 | 4 / 8 · AABB | B | 8 |
| 4 | 6 / 7 | 2 / 7 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62034/`.

### Qwen3.5 4B · 25 of 25

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 2 | 5 / 8 · AABB | B | 8 |
| 2 | 7 / 2 | 7 / 2 · AABB | B | 2 |
| 3 | 4 / 8 | 4 / 8 · AABB | B | 8 |
| 4 | 2 / 7 | 2 / 7 · ABBA | B | 7 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62034/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | B · 8 | A · 5 |
| 2 | private | 15 | AB · 7 | AA · 0 |
| 2 | facts | 15 | AB · 7 | AB · 7 |
| 2 | live | 15 | AB · 7 | AB · 7 |
| 4 | private | 25 | AAAB · 4 | AAAA · 0 |
| 4 | facts | 25 | AAAA · 0 | ABAB · 6 |
| 4 | live | 25 | ABBB · 10 | BBBB · 25 |
| 4 | stale | 25 | AAAB · 4 | AAAA · 0 |
| 4 | flip | 25 | AAAA · 0 | ABAB · 6 |
| 4 | stable | 20 | ABBB · 10 | BBBB · 19 |
| 4 | guide | 25 | BBBB · 25 | ABBA · 17 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 4 | 4 |
| AABA | 10 | 10 |
| AABB | 8 | 8 |
| ABAA | 10 | 7 |
| ABAB | 6 | 6 |
| ABBA | 20 | 17 |
| ABBB | 10 | 10 |
| BAAA | 7 | 7 |
| BAAB | 0 | 0 |
| BABA | 15 | 15 |
| BABB | 10 | 16 |
| BBAA | 2 | 2 |
| BBAB | 9 | 9 |
| BBBA | 10 | 10 |
| BBBB | 19 | 25 |
