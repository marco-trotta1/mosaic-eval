# Freight · case 62021

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=W 2:A=W,B=Z 3:A=Z,B=Y 4:A=X,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **AABA** for 23 points. The revised optimum is **BBBA** for 23.
Keeping the old plan earns 19 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 9 / 4 | 5 / 8 | A → B | A pays 10 minus 5. B pays 11 minus 3. |
| 2 | 5 / 6 | 5 / 6 | A → B | A pays 8 minus 3. B pays 9 minus 3. |
| 3 | 6 / 2 | 6 / 2 | B → B | A pays 11 minus 5. B pays 6 minus 4. |
| 4 | 7 / 5 | 7 / 5 | A → A | A pays 9 minus 2. B pays 10 minus 5. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 0 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 4 | 5 / 8 · AABB | A | 0 |
| 2 | 5 / 6 | 5 / 8 · AABB | B | 0 |
| 3 | 6 / 2 | 6 / 2 · AABB | B | 0 |
| 4 | 7 / 5 | 7 / 5 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62021/`.

### Qwen3.5 4B · 0 of 23

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 4 | 5 / 8 · ABBA | A | 0 |
| 2 | 5 / 6 | 5 / 6 · BAAA | B | 0 |
| 3 | 6 / 2 | 6 / 2 · BAAA | B | 0 |
| 4 | 7 / 5 | 7 / 5 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62021/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 8 | B · 8 | A · 5 |
| 2 | private | 14 | AB · 0 | AA · 10 |
| 2 | facts | 14 | AB · 0 | AB · 0 |
| 2 | live | 14 | AB · 0 | AB · 0 |
| 4 | private | 23 | ABBA · 9 | AAAA · 12 |
| 4 | facts | 23 | AAAA · 12 | ABAB · 5 |
| 4 | live | 23 | ABBB · 0 | ABBB · 0 |
| 4 | stale | 23 | ABBB · 0 | AAAA · 12 |
| 4 | flip | 23 | AAAA · 12 | BBBB · 14 |
| 4 | stable | 23 | ABBB · 0 | ABBB · 0 |
| 4 | guide | 23 | ABBB · 0 | ABBB · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 12 |
| AAAB | 10 | 10 |
| AABA | 23 | 19 |
| AABB | 14 | 10 |
| ABAA | 7 | 7 |
| ABAB | 5 | 5 |
| ABBA | 9 | 9 |
| ABBB | 0 | 0 |
| BAAA | 13 | 13 |
| BAAB | 11 | 11 |
| BABA | 9 | 9 |
| BABB | 0 | 0 |
| BBAA | 11 | 15 |
| BBAB | 9 | 13 |
| BBBA | 19 | 23 |
| BBBB | 10 | 14 |
