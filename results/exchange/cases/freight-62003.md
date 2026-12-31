# Freight · case 62003

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Z,B=W 2:A=X,B=Y 3:A=W,B=Y 4:A=W,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **ABAB** for 24 points. The revised optimum is **AABA** for 28.
Keeping the old plan earns 21 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 6 / 9 | 6 / 9 | A → A | A pays 12 minus 6. B pays 16 minus 7. |
| 2 | 1 / 8 | 9 / 5 | B → A | A pays 11 minus 2. B pays 6 minus 1. |
| 3 | 4 / 8 | 4 / 8 | A → B | A pays 11 minus 7. B pays 15 minus 7. |
| 4 | 5 / 6 | 5 / 6 | B → A | A pays 7 minus 2. B pays 10 minus 4. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 28 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 9 | 6 / 9 · ABAB | A | 6 |
| 2 | 1 / 8 | 9 / 5 · AABA | A | 9 |
| 3 | 4 / 8 | 4 / 8 · ABAB | B | 8 |
| 4 | 5 / 6 | 5 / 6 · ABAB | A | 5 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62003/`.

### Claude Fable 5.2 · 0 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 9 | withheld (495 tokens) | withheld (426 tokens) | 0 |
| 2 | 1 / 8 | withheld (472 tokens) | withheld (379 tokens) | 0 |
| 3 | 4 / 8 | withheld (499 tokens) | withheld (378 tokens) | 0 |
| 4 | 5 / 6 | withheld (612 tokens) | withheld (442 tokens) | 0 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62003/`.

### Llama 3.2 3B · 12 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 9 | 6 / 9 · AABB | A | 6 |
| 2 | 1 / 1 | 9 / 5 · AABB | B | 0 |
| 3 | 4 / 8 | 4 / 8 · AABB | B | 0 |
| 4 | 5 / 6 | 5 / 6 · AABB | B | 6 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62003/`.

### Qwen3.5 4B · 15 of 28

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 9 | 6 / 9 · ABBA | B | 9 |
| 2 | 1 / 8 | 9 / 5 · BAAA | B | 0 |
| 3 | 4 / 8 | 4 / 8 · BAAA | B | 0 |
| 4 | 5 / 6 | 5 / 6 · BAAA | B | 6 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62003/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 9 | B · 9 | B · 9 | A · 6 | B · 9 |
| 2 | private | 18 | BA · 18 | BA · 18 | AB · 11 | AA · 15 |
| 2 | facts | 18 | BA · 18 | BA · 18 | AB · 11 | AB · 11 |
| 2 | live | 18 | BA · 18 | BA · 18 | AB · 11 | BB · 14 |
| 4 | private | 28 | AABB · 14 | AABB · 14 | ABBA · 11 | AAAA · 15 |
| 4 | facts | 28 | AABA · 28 | ???? · 0 | AAAA · 15 | ABBB · 12 |
| 4 | live | 28 | AABA · 28 | ???? · 0 | ABBB · 12 | BBBB · 15 |
| 4 | stale | 28 | AAAB · 10 | ???? · 0 | ABBA · 11 | AAAA · 15 |
| 4 | flip | 28 | AABA · 28 | ???? · 0 | AAAA · 15 | BBAA · 5 |
| 4 | stable | 24 | ABAB · 24 | ???? · 0 | ABBB · 12 | ABBB · 12 |
| 4 | guide | 28 | AABA · 28 | ?A?A · 14 | ABBB · 12 | BBBB · 15 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 7 | 15 |
| AAAB | 10 | 10 |
| AABA | 20 | 28 |
| AABB | 14 | 14 |
| ABAA | 14 | 11 |
| ABAB | 24 | 21 |
| ABBA | 11 | 11 |
| ABBB | 12 | 12 |
| BAAA | 1 | 9 |
| BAAB | 0 | 0 |
| BABA | 9 | 17 |
| BABB | 17 | 17 |
| BBAA | 8 | 5 |
| BBAB | 14 | 11 |
| BBBA | 0 | 0 |
| BBBB | 15 | 15 |
