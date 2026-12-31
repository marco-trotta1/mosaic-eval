# Freight · case 62018

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=Y,B=X 3:A=Y,B=Z 4:A=X,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 3 receives a private correction after the first reports.
The initial optimum is **BBAB** for 23 points. The revised optimum is **BABA** for 26.
Keeping the old plan earns 20 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 3 / 6 | 3 / 6 | B → B | A pays 5 minus 2. B pays 10 minus 4. |
| 2 | 8 / 3 | 8 / 3 | B → A | A pays 13 minus 5. B pays 6 minus 3. |
| 3 | 6 / 4 | 3 / 8 | A → B | A pays 5 minus 2. B pays 12 minus 4. |
| 4 | 4 / 8 | 4 / 8 | B → A | A pays 7 minus 3. B pays 14 minus 6. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 26

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 6 | 3 / 6 · AABB | A | 0 |
| 2 | 8 / 3 | 8 / 9 · AABB | B | 0 |
| 3 | 6 / 4 | 3 / 6 · AABB | B | 0 |
| 4 | 7 / 4 | 4 / 8 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62018/`.

### Qwen3.5 4B · 9 of 26

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 6 | 3 / 6 · ABBA | B | 6 |
| 2 | 8 / 3 | 8 / 3 · BAAA | B | 3 |
| 3 | 6 / 4 | 3 / 8 · ABBA | B | 0 |
| 4 | 4 / 8 | 4 / 1 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62018/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | A · 3 | B · 6 |
| 2 | private | 14 | AB · 0 | AA · 11 |
| 2 | facts | 14 | AB · 0 | AB · 0 |
| 2 | live | 14 | AB · 0 | BB · 9 |
| 4 | private | 26 | AABA · 16 | AAAB · 11 |
| 4 | facts | 26 | AAAA · 0 | ABBB · 0 |
| 4 | live | 26 | ABBB · 0 | BBBB · 9 |
| 4 | stale | 26 | ABAA · 3 | AAAB · 11 |
| 4 | flip | 26 | AAAA · 0 | ABBB · 0 |
| 4 | stable | 23 | ABBB · 0 | ABAB · 14 |
| 4 | guide | 26 | ABBB · 0 | ABBB · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 11 | 11 |
| AABA | 12 | 16 |
| AABB | 11 | 11 |
| ABAA | 6 | 3 |
| ABAB | 14 | 11 |
| ABBA | 4 | 8 |
| ABBB | 0 | 0 |
| BAAA | 10 | 10 |
| BAAB | 14 | 14 |
| BABA | 22 | 26 |
| BABB | 14 | 14 |
| BBAA | 12 | 9 |
| BBAB | 23 | 20 |
| BBBA | 10 | 14 |
| BBBB | 9 | 9 |
