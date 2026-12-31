# Freight · case 62032

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=W,B=Z 3:A=Z,B=Y 4:A=W,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABBA** for 16 points. The revised optimum is **AAAB** for 17.
Keeping the old plan earns 11 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 5 | 1 / 5 | A → A | A pays 6 minus 5. B pays 9 minus 4. |
| 2 | 8 / 2 | 8 / 2 | B → A | A pays 11 minus 3. B pays 6 minus 4. |
| 3 | 1 / 7 | 1 / 7 | B → A | A pays 5 minus 4. B pays 10 minus 3. |
| 4 | 6 / 2 | 1 / 7 | A → B | A pays 7 minus 6. B pays 10 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 3 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 1 | 1 / 1 · AABB | A | 1 |
| 2 | 8 / 2 | 8 / 2 · AABB | B | 2 |
| 3 | 1 / 1 | 1 / 1 · AABB | B | 0 |
| 4 | 6 / 2 | 1 / 1 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62032/`.

### Qwen3.5 4B · 3 of 17

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 5 | 1 / 4 · BAAA | A | 1 |
| 2 | 8 / 2 | 8 / 2 · BAAA | B | 2 |
| 3 | 1 / 7 | 1 / 9 · BAAA | B | 0 |
| 4 | 6 / 2 | 1 / 7 · BAAA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62032/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 5 | A · 1 | B · 5 |
| 2 | private | 9 | AB · 3 | AA · 9 |
| 2 | facts | 9 | AB · 3 | AB · 3 |
| 2 | live | 9 | AB · 3 | AB · 3 |
| 4 | private | 17 | ABBB · 3 | AAAA · 2 |
| 4 | facts | 17 | AAAA · 2 | ABAA · 2 |
| 4 | live | 17 | ABBB · 3 | ABBB · 3 |
| 4 | stale | 17 | ABAB · 8 | AAAA · 2 |
| 4 | flip | 17 | AAAA · 2 | BBBA · 9 |
| 4 | stable | 16 | ABBB · 3 | BABB · 0 |
| 4 | guide | 17 | ABBB · 3 | BBBB · 7 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 2 | 2 |
| AAAB | 12 | 17 |
| AABA | 8 | 8 |
| AABB | 9 | 9 |
| ABAA | 7 | 2 |
| ABAB | 3 | 8 |
| ABBA | 16 | 11 |
| ABBB | 3 | 3 |
| BAAA | 1 | 1 |
| BAAB | 3 | 8 |
| BABA | 7 | 7 |
| BABB | 0 | 0 |
| BBAA | 0 | 0 |
| BBAB | 7 | 12 |
| BBBA | 9 | 9 |
| BBBB | 7 | 7 |
