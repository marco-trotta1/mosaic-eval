# Freight · case 62008

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=W 2:A=W,B=Z 3:A=X,B=Y 4:A=X,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **BBAB** for 16 points. The revised optimum is **BBBA** for 17.
Keeping the old plan earns 12 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 3 / 1 | 3 / 1 | B → B | A pays 5 minus 2. B pays 7 minus 6. |
| 2 | 9 / 3 | 9 / 3 | B → B | A pays 13 minus 4. B pays 8 minus 5. |
| 3 | 6 / 8 | 6 / 8 | A → B | A pays 12 minus 6. B pays 10 minus 2. |
| 4 | 3 / 6 | 5 / 2 | B → A | A pays 8 minus 3. B pays 5 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 3 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 1 | 3 / 1 · AABB | A | 0 |
| 2 | 9 / 3 | 9 / 3 · AABB | B | 3 |
| 3 | 6 / 8 | 6 / 8 · AABB | B | 0 |
| 4 | 7 / 5 | 5 / 2 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62008/`.

### Qwen3.5 4B · 4 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 3 / 1 | 3 / 1 · AABB | B | 1 |
| 2 | 9 / 3 | 9 / 3 · BAAA | B | 3 |
| 3 | 6 / 8 | 6 / 8 · ABBA | B | 0 |
| 4 | 2 / 6 | 5 / 2 · BAAA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62008/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 3 | A · 3 | A · 3 |
| 2 | private | 12 | AB · 6 | AA · 12 |
| 2 | facts | 12 | AB · 6 | AB · 6 |
| 2 | live | 12 | AB · 6 | AB · 6 |
| 4 | private | 17 | ABAA · 6 | AAAA · 12 |
| 4 | facts | 17 | AAAA · 12 | ABBA · 8 |
| 4 | live | 17 | ABBB · 3 | BBBB · 4 |
| 4 | stale | 17 | ABAA · 6 | AAAA · 12 |
| 4 | flip | 17 | AAAA · 12 | BBBA · 17 |
| 4 | stable | 16 | ABBB · 3 | BBBA · 15 |
| 4 | guide | 17 | ABAB · 9 | ABAA · 6 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 12 |
| AAAB | 15 | 15 |
| AABA | 12 | 14 |
| AABB | 9 | 9 |
| ABAA | 6 | 6 |
| ABAB | 9 | 9 |
| ABBA | 6 | 8 |
| ABBB | 3 | 3 |
| BAAA | 0 | 0 |
| BAAB | 12 | 8 |
| BABA | 11 | 13 |
| BABB | 0 | 0 |
| BBAA | 4 | 4 |
| BBAB | 16 | 12 |
| BBBA | 15 | 17 |
| BBBB | 4 | 4 |
