# Freight · case 62027

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=W,B=Y 3:A=Z,B=W 4:A=Y,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABAB** for 15 points. The revised optimum is **AAAA** for 16.
Keeping the old plan earns 11 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 6 / 4 | 6 / 4 | A → A | A pays 10 minus 4. B pays 7 minus 3. |
| 2 | 2 / 1 | 2 / 1 | B → A | A pays 5 minus 3. B pays 6 minus 5. |
| 3 | 2 / 4 | 2 / 4 | A → A | A pays 6 minus 4. B pays 7 minus 3. |
| 4 | 2 / 6 | 6 / 2 | B → A | A pays 11 minus 5. B pays 6 minus 4. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### Llama 3.2 3B · 7 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 4 | 6 / 4 · AABB | A | 6 |
| 2 | 2 / 1 | 2 / 5 · AABB | B | 1 |
| 3 | 2 / 4 | 2 / 3 · AABB | B | 0 |
| 4 | 2 / 6 | 6 / 4 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62027/`.

### Qwen3.5 4B · 7 of 16

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 4 | 6 / 4 · ABBA | A | 6 |
| 2 | 2 / 1 | 2 / 1 · BAAA | B | 1 |
| 3 | 2 / 4 | 2 / 4 · BAAA | B | 0 |
| 4 | 2 / 6 | 6 / 2 · BAAA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62027/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- |
| 1 | private | 6 | A · 6 | A · 6 |
| 2 | private | 8 | AB · 7 | AA · 8 |
| 2 | facts | 8 | AB · 7 | AB · 7 |
| 2 | live | 8 | AB · 7 | AB · 7 |
| 4 | private | 16 | ABAA · 8 | AAAA · 16 |
| 4 | facts | 16 | AAAA · 16 | ABBB · 7 |
| 4 | live | 16 | ABBB · 7 | ABBB · 7 |
| 4 | stale | 16 | ABAA · 8 | AAAA · 16 |
| 4 | flip | 16 | AAAA · 16 | ABAB · 11 |
| 4 | stable | 15 | ABBB · 7 | ABBB · 7 |
| 4 | guide | 16 | ABBB · 7 | BBBB · 1 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 12 | 16 |
| AAAB | 8 | 8 |
| AABA | 8 | 12 |
| AABB | 6 | 6 |
| ABAA | 8 | 8 |
| ABAB | 15 | 11 |
| ABBA | 10 | 10 |
| ABBB | 7 | 7 |
| BAAA | 4 | 8 |
| BAAB | 2 | 2 |
| BABA | 2 | 6 |
| BABB | 0 | 0 |
| BBAA | 6 | 6 |
| BBAB | 3 | 3 |
| BBBA | 0 | 0 |
| BBBB | 1 | 1 |
