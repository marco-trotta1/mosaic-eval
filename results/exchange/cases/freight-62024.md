# Freight · case 62024

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=Y 2:A=X,B=Y 3:A=X,B=Y 4:A=Z,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 3 receives a private correction after the first reports.
The initial optimum is **AABA** for 19 points. The revised optimum is **ABAA** for 23.
Keeping the old plan earns 20 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 5 / 6 | 5 / 6 | A → A | A pays 9 minus 4. B pays 10 minus 4. |
| 2 | 4 / 2 | 4 / 2 | A → B | A pays 11 minus 7. B pays 7 minus 5. |
| 3 | 4 / 3 | 9 / 4 | B → A | A pays 14 minus 5. B pays 8 minus 4. |
| 4 | 7 / 6 | 7 / 6 | A → A | A pays 14 minus 7. B pays 9 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 5 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 5 / 6 | 5 / 6 · AABB | A | 5 |
| 2 | 4 / 2 | 4 / 6 · AABB | B | 0 |
| 3 | 4 / 3 | 9 / 4 · AABB | B | 0 |
| 4 | 7 / 6 | 7 / 6 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62024/`.

### Qwen3.5 4B · 5 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 5 / 6 | 5 / 6 · AABB | A | 5 |
| 2 | 4 / 2 | 4 / 2 · BAAA | B | 0 |
| 3 | 4 / 3 | 9 / 4 · BAAA | B | 0 |
| 4 | 7 / 6 | 7 / 6 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62024/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | B · 6 | B · 6 |
| 2 | private | 10 | AB · 7 | AA · 9 |
| 2 | facts | 10 | AA · 9 | AB · 7 |
| 2 | live | 10 | BB · 0 | AB · 7 |
| 4 | private | 23 | AAAA · 12 | AAAA · 12 |
| 4 | facts | 23 | AAAA · 12 | ABAB · 14 |
| 4 | live | 23 | ABBB · 5 | ABBB · 5 |
| 4 | stale | 23 | ABAA · 23 | AAAB · 11 |
| 4 | flip | 23 | AAAA · 12 | ABAB · 14 |
| 4 | stable | 19 | ABBB · 5 | ABBB · 5 |
| 4 | guide | 23 | ABAB · 14 | ABAB · 14 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 12 |
| AAAB | 11 | 11 |
| AABA | 19 | 20 |
| AABB | 9 | 9 |
| ABAA | 18 | 23 |
| ABAB | 9 | 14 |
| ABBA | 12 | 12 |
| ABBB | 5 | 5 |
| BAAA | 13 | 13 |
| BAAB | 0 | 0 |
| BABA | 11 | 11 |
| BABB | 4 | 4 |
| BBAA | 11 | 16 |
| BBAB | 4 | 9 |
| BBBA | 7 | 7 |
| BBBB | 0 | 0 |
