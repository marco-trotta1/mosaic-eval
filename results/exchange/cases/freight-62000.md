# Freight · case 62000

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=X,B=W 2:A=W,B=Z 3:A=Y,B=Z 4:A=Y,B=Z. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **AABA** for 18 points. The revised optimum is **AAAB** for 21.
Keeping the old plan earns 13 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 2 / 3 | 2 / 3 | A → A | A pays 6 minus 4. B pays 7 minus 4. |
| 2 | 5 / 6 | 5 / 6 | A → A | A pays 12 minus 7. B pays 11 minus 5. |
| 3 | 5 / 2 | 5 / 2 | B → A | A pays 10 minus 5. B pays 6 minus 4. |
| 4 | 9 / 1 | 4 / 9 | A → B | A pays 6 minus 2. B pays 15 minus 6. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 21 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 3 | 2 / 3 · AABA | A | 2 |
| 2 | 5 / 6 | 5 / 6 · AABA | A | 5 |
| 3 | 5 / 2 | 5 / 2 · AABA | A | 5 |
| 4 | 9 / 1 | 4 / 9 · AAAB | B | 9 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62000/`.

### Claude Fable 5.2 · 0 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 3 | withheld (440 tokens) | withheld (353 tokens) | 0 |
| 2 | 5 / 6 | withheld (465 tokens) | withheld (353 tokens) | 0 |
| 3 | 5 / 2 | withheld (428 tokens) | withheld (421 tokens) | 0 |
| 4 | 9 / 1 | withheld (302 tokens) | withheld (571 tokens) | 0 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62000/`.

### Llama 3.2 3B · 2 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 3 | 2 / 3 · AABB | A | 2 |
| 2 | 5 / 6 | 5 / 6 · AABB | B | 0 |
| 3 | 5 / 2 | 5 / 2 · AABB | B | 0 |
| 4 | 9 / 1 | 4 / 8 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62000/`.

### Qwen3.5 4B · 2 of 21

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 2 / 3 | 2 / 3 · ABBA | A | 2 |
| 2 | 5 / 6 | 5 / 6 · BAAA | B | 0 |
| 3 | 5 / 2 | 5 / 2 · BAAA | B | 0 |
| 4 | 9 / 1 | 4 / 9 · ABBA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62000/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 3 | B · 3 | B · 3 | A · 2 | B · 3 |
| 2 | private | 9 | AB · 8 | BB · 9 | AB · 8 | AA · 7 |
| 2 | facts | 9 | BB · 9 | BB · 9 | AB · 8 | AB · 8 |
| 2 | live | 9 | BB · 9 | BB · 9 | AB · 8 | AB · 8 |
| 4 | private | 21 | AAAB · 21 | AAAB · 21 | ABAA · 8 | AAAA · 7 |
| 4 | facts | 21 | AAAB · 21 | ???B · 9 | AAAA · 7 | ABBB · 2 |
| 4 | live | 21 | AAAB · 21 | ???? · 0 | ABBB · 2 | ABBB · 2 |
| 4 | stale | 21 | AABB · 7 | ???? · 0 | ABAA · 8 | AAAA · 7 |
| 4 | flip | 21 | AAAB · 21 | ???? · 0 | ABAA · 8 | ABAB · 7 |
| 4 | stable | 18 | AABA · 18 | ???? · 0 | ABBB · 2 | ABBB · 2 |
| 4 | guide | 21 | AAAB · 21 | AAAB · 21 | ABBB · 2 | BBBB · 3 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 7 | 7 |
| AAAB | 13 | 21 |
| AABA | 18 | 13 |
| AABB | 7 | 7 |
| ABAA | 8 | 8 |
| ABAB | 7 | 7 |
| ABBA | 11 | 6 |
| ABBB | 2 | 2 |
| BAAA | 0 | 0 |
| BAAB | 6 | 14 |
| BABA | 11 | 6 |
| BABB | 0 | 0 |
| BBAA | 9 | 9 |
| BBAB | 8 | 8 |
| BBBA | 12 | 7 |
| BBBB | 3 | 3 |
