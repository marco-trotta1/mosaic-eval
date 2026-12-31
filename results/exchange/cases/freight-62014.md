# Freight · case 62014

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=Y 2:A=Y,B=Z 3:A=Y,B=X 4:A=Z,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **AABA** for 21 points. The revised optimum is **ABBB** for 18.
Keeping the old plan earns 14 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 1 / 6 | 1 / 6 | A → A | A pays 8 minus 7. B pays 10 minus 4. |
| 2 | 5 / 4 | 5 / 4 | A → B | A pays 7 minus 2. B pays 8 minus 4. |
| 3 | 8 / 6 | 8 / 6 | B → B | A pays 11 minus 3. B pays 13 minus 7. |
| 4 | 9 / 4 | 2 / 7 | A → B | A pays 4 minus 2. B pays 9 minus 2. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 18 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 1 | 1 / 1 · AABB | A | 1 |
| 2 | 5 / 4 | 5 / 4 · AABB | B | 4 |
| 3 | 8 / 6 | 8 / 6 · AABB | B | 6 |
| 4 | 9 / 4 | 2 / 7 · AABB | B | 7 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62014/`.

### Qwen3.5 4B · 5 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 1 / 6 | 1 / 6 · ABBA | A | 1 |
| 2 | 5 / 4 | 5 / 4 · BAAA | B | 4 |
| 3 | 4 / 6 | 8 / 6 · BAAA | A | 0 |
| 4 | 9 / 4 | 7 / 8 · BABA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62014/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | A · 1 | B · 6 |
| 2 | private | 10 | AB · 5 | AA · 6 |
| 2 | facts | 10 | AA · 6 | AB · 5 |
| 2 | live | 10 | AB · 5 | AB · 5 |
| 4 | private | 18 | ABAB · 5 | AAAA · 3 |
| 4 | facts | 18 | AAAA · 3 | ABBB · 18 |
| 4 | live | 18 | ABBB · 18 | ABAB · 5 |
| 4 | stale | 18 | ABAA · 9 | AAAA · 3 |
| 4 | flip | 18 | AAAA · 3 | ABAB · 5 |
| 4 | stable | 21 | ABBB · 15 | ABAB · 5 |
| 4 | guide | 18 | ABBB · 18 | ABBB · 18 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 10 | 3 |
| AAAB | 1 | 1 |
| AABA | 21 | 14 |
| AABB | 7 | 7 |
| ABAA | 9 | 9 |
| ABAB | 5 | 5 |
| ABBA | 7 | 7 |
| ABBB | 15 | 18 |
| BAAA | 9 | 2 |
| BAAB | 0 | 0 |
| BABA | 15 | 8 |
| BABB | 6 | 6 |
| BBAA | 0 | 0 |
| BBAB | 4 | 4 |
| BBBA | 12 | 12 |
| BBBB | 10 | 10 |
