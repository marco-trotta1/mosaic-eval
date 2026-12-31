# Freight · case 62011

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=W,B=X 3:A=Y,B=W 4:A=Y,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **AAAB** for 15 points. The revised optimum is **BBAB** for 15.
Keeping the old plan earns 8 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 1 / 6 | A → B | A pays 4 minus 3. B pays 10 minus 4. |
| 2 | 3 / 5 | 3 / 5 | A → B | A pays 5 minus 2. B pays 7 minus 2. |
| 3 | 3 / 9 | 3 / 9 | A → A | A pays 9 minus 6. B pays 15 minus 6. |
| 4 | 4 / 1 | 4 / 1 | B → B | A pays 9 minus 5. B pays 4 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 10 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 1 / 1 · AABB | A | 0 |
| 2 | 3 / 5 | 3 / 9 · AABB | B | 0 |
| 3 | 3 / 9 | 3 / 9 · AABB | B | 9 |
| 4 | 4 / 1 | 4 / 6 · AABB | B | 1 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62011/`.

### Qwen3.5 4B · 10 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 8 / 5 | 1 / 6 · ABBA | A | 0 |
| 2 | 3 / 5 | 3 / 5 · BAAA | B | 0 |
| 3 | 3 / 9 | 3 / 9 · AABB | B | 9 |
| 4 | 4 / 1 | 4 / 1 · BAAA | B | 1 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62011/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | A · 1 | A · 1 |
| 2 | private | 11 | AB · 0 | AA · 4 |
| 2 | facts | 11 | AB · 0 | AB · 0 |
| 2 | live | 11 | AB · 0 | AB · 0 |
| 4 | private | 15 | ABAB · 4 | AAAA · 4 |
| 4 | facts | 15 | AAAA · 4 | ABAA · 0 |
| 4 | live | 15 | ABBB · 10 | ABBB · 10 |
| 4 | stale | 15 | ABAB · 4 | AAAA · 4 |
| 4 | flip | 15 | AAAA · 4 | ABBA · 13 |
| 4 | stable | 15 | ABBB · 10 | ABBB · 10 |
| 4 | guide | 15 | ABBB · 10 | ABAA · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 11 | 4 |
| AAAB | 15 | 8 |
| AABA | 12 | 5 |
| AABB | 9 | 2 |
| ABAA | 0 | 0 |
| ABAB | 4 | 4 |
| ABBA | 13 | 13 |
| ABBB | 10 | 10 |
| BAAA | 0 | 0 |
| BAAB | 4 | 4 |
| BABA | 4 | 4 |
| BABB | 1 | 1 |
| BBAA | 10 | 11 |
| BBAB | 14 | 15 |
| BBBA | 9 | 9 |
| BBBB | 6 | 6 |
