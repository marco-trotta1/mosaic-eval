# Freight · case 62030

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=Z 2:A=Z,B=X 3:A=Z,B=W 4:A=X,B=Y. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **AABB** for 11 points. The revised optimum is **BBBB** for 16.
Keeping the old plan earns 8 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 5 / 1 | 2 / 7 | A → B | A pays 6 minus 4. B pays 14 minus 7. |
| 2 | 2 / 5 | 2 / 5 | A → B | A pays 6 minus 4. B pays 6 minus 1. |
| 3 | 3 / 1 | 3 / 1 | B → B | A pays 8 minus 5. B pays 3 minus 2. |
| 4 | 2 / 3 | 2 / 3 | B → B | A pays 6 minus 4. B pays 6 minus 3. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 4 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 5 / 1 | 5 / 1 · AABB | A | 0 |
| 2 | 6 / 6 | 2 / 5 · AABB | B | 0 |
| 3 | 3 / 1 | 3 / 1 · AABB | B | 1 |
| 4 | 6 / 6 | 2 / 4 · AABB | B | 3 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62030/`.

### Qwen3.5 4B · 4 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 5 / 1 | 2 / 7 · ABBA | A | 0 |
| 2 | 2 / 5 | 2 / 5 · BABA | B | 0 |
| 3 | 3 / 1 | 3 / 1 · BAAA | B | 1 |
| 4 | 2 / 3 | 2 / 3 · ABBA | B | 3 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62030/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 7 | B · 7 | A · 2 |
| 2 | private | 12 | AB · 0 | AA · 4 |
| 2 | facts | 12 | AB · 0 | AB · 0 |
| 2 | live | 12 | AB · 0 | AB · 0 |
| 4 | private | 16 | AAAA · 0 | AAAA · 0 |
| 4 | facts | 16 | AAAA · 0 | ABBB · 4 |
| 4 | live | 16 | ABBB · 4 | ABBB · 4 |
| 4 | stale | 16 | ABAA · 3 | AAAA · 0 |
| 4 | flip | 16 | AAAA · 0 | ABBB · 4 |
| 4 | stable | 11 | ABBB · 4 | ABBB · 4 |
| 4 | guide | 16 | ABBB · 4 | ABBA · 1 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 8 | 5 |
| AABA | 3 | 3 |
| AABB | 11 | 8 |
| ABAA | 3 | 3 |
| ABAB | 6 | 6 |
| ABBA | 1 | 1 |
| ABBB | 4 | 4 |
| BAAA | 2 | 2 |
| BAAB | 3 | 3 |
| BABA | 3 | 3 |
| BABB | 4 | 4 |
| BBAA | 0 | 0 |
| BBAB | 8 | 8 |
| BBBA | 2 | 8 |
| BBBB | 10 | 16 |
