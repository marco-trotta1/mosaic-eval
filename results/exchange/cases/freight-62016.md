# Freight · case 62016

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=Z 2:A=Z,B=W 3:A=Y,B=W 4:A=Y,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **AABB** for 23 points. The revised optimum is **BBAB** for 25.
Keeping the old plan earns 18 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 3 | 1 / 3 | A → B | A pays 3 minus 2. B pays 8 minus 5. |
| 2 | 6 / 2 | 1 / 7 | A → B | A pays 3 minus 2. B pays 14 minus 7. |
| 3 | 7 / 8 | 7 / 8 | B → A | A pays 9 minus 2. B pays 11 minus 3. |
| 4 | 4 / 8 | 4 / 8 | B → B | A pays 7 minus 3. B pays 13 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 9 of 25

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 8 | 1 / 3 · AABB | A | 1 |
| 2 | 6 / 2 | 1 / 6 · AABB | B | 0 |
| 3 | 7 / 8 | 7 / 9 · AABB | B | 0 |
| 4 | 7 / 8 | 4 / 8 · AABB | B | 8 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62016/`.

### Qwen3.5 4B · 11 of 25

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 3 | 1 / 3 · ABBA | B | 3 |
| 2 | 6 / 2 | 1 / 7 · BAAA | B | 0 |
| 3 | 7 / 8 | 7 / 8 · AABB | B | 0 |
| 4 | 4 / 8 | 4 / 1 · AABB | B | 8 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62016/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 3 | B · 3 | B · 3 |
| 2 | private | 10 | AB · 8 | AA · 2 |
| 2 | facts | 10 | AB · 8 | AB · 8 |
| 2 | live | 10 | AB · 8 | BB · 10 |
| 4 | private | 25 | ABBA · 0 | AAAA · 1 |
| 4 | facts | 25 | AAAA · 1 | ABBB · 9 |
| 4 | live | 25 | ABBB · 9 | BBBB · 11 |
| 4 | stale | 25 | ABBA · 0 | AAAA · 1 |
| 4 | flip | 25 | AAAA · 1 | BBBB · 11 |
| 4 | stable | 23 | ABBB · 9 | ABBB · 9 |
| 4 | guide | 25 | ABBB · 9 | ABAA · 7 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 6 | 1 |
| AAAB | 14 | 9 |
| AABA | 14 | 9 |
| AABB | 23 | 18 |
| ABAA | 2 | 7 |
| ABAB | 10 | 15 |
| ABBA | 0 | 0 |
| ABBB | 9 | 9 |
| BAAA | 0 | 0 |
| BAAB | 15 | 15 |
| BABA | 12 | 12 |
| BABB | 16 | 16 |
| BBAA | 5 | 10 |
| BBAB | 20 | 25 |
| BBBA | 7 | 7 |
| BBBB | 11 | 11 |
