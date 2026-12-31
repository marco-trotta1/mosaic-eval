# Freight · case 62004

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=X 2:A=Y,B=W 3:A=Z,B=W 4:A=Z,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 2 receives a private correction after the first reports.
The initial optimum is **ABAA** for 18 points. The revised optimum is **BABA** for 18.
Keeping the old plan earns 15 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 9 / 6 | 9 / 6 | A → B | A pays 15 minus 6. B pays 11 minus 5. |
| 2 | 1 / 9 | 3 / 6 | B → A | A pays 9 minus 6. B pays 12 minus 6. |
| 3 | 2 / 7 | 2 / 7 | A → B | A pays 4 minus 2. B pays 11 minus 4. |
| 4 | 2 / 5 | 2 / 5 | A → A | A pays 8 minus 6. B pays 11 minus 6. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 8 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 6 | 9 / 6 · ABAA | B | 6 |
| 2 | 1 / 9 | 3 / 6 · BABA | B | 0 |
| 3 | 2 / 7 | 2 / 7 · ABAA | B | 0 |
| 4 | 2 / 5 | 2 / 5 · ABAA | A | 2 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62004/`.

### Claude Fable 5.2 · 0 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 6 | withheld (442 tokens) | withheld (471 tokens) | 0 |
| 2 | 1 / 9 | withheld (492 tokens) | withheld (504 tokens) | 0 |
| 3 | 2 / 7 | withheld (530 tokens) | withheld (432 tokens) | 0 |
| 4 | 2 / 5 | withheld (549 tokens) | withheld (733 tokens) | 0 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62004/`.

### Llama 3.2 3B · 9 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 6 | 9 / 6 · AABB | A | 9 |
| 2 | 1 / 1 | 3 / 6 · AABB | B | 0 |
| 3 | 4 / 7 | 2 / 7 · AABB | B | 0 |
| 4 | 2 / 5 | 2 / 6 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62004/`.

### Qwen3.5 4B · 11 of 18

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 9 / 6 | 9 / 6 · ABBA | A | 9 |
| 2 | 1 / 9 | 3 / 1 · AABB | B | 0 |
| 3 | 2 / 7 | 2 / 7 · AABB | B | 0 |
| 4 | 2 / 5 | 2 / 5 · BAAA | A | 2 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62004/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 9 | A · 9 | A · 9 | A · 9 | A · 9 |
| 2 | private | 15 | AB · 15 | AB · 15 | AB · 15 | AA · 0 |
| 2 | facts | 15 | AB · 15 | AB · 15 | AB · 15 | AB · 15 |
| 2 | live | 15 | AB · 15 | AB · 15 | AB · 15 | AB · 15 |
| 4 | private | 18 | BAAB · 16 | B?BB · 6 | ABAB · 11 | AAAA · 0 |
| 4 | facts | 18 | BABA · 18 | ???? · 0 | AAAA · 0 | ABBB · 9 |
| 4 | live | 18 | BBBA · 8 | ???? · 0 | ABBB · 9 | ABBA · 11 |
| 4 | stale | 18 | AAAA · 0 | ???? · 0 | ABAB · 11 | AAAA · 0 |
| 4 | flip | 18 | BABA · 18 | ???? · 0 | AAAA · 0 | ABBA · 11 |
| 4 | stable | 18 | ABAA · 18 | ???? · 0 | ABBB · 9 | ABBA · 11 |
| 4 | guide | 18 | BABA · 18 | ???? · 0 | ABAB · 11 | ABAA · 15 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 0 | 0 |
| AAAB | 7 | 7 |
| AABA | 9 | 9 |
| AABB | 0 | 0 |
| ABAA | 18 | 15 |
| ABAB | 11 | 11 |
| ABBA | 11 | 11 |
| ABBB | 9 | 9 |
| BAAA | 7 | 9 |
| BAAB | 14 | 16 |
| BABA | 16 | 18 |
| BABB | 7 | 9 |
| BBAA | 15 | 12 |
| BBAB | 8 | 8 |
| BBBA | 8 | 8 |
| BBBB | 6 | 6 |
