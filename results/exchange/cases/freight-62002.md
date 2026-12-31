# Freight · case 62002

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=W,B=X 2:A=W,B=Z 3:A=Y,B=Z 4:A=X,B=W. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 1 receives a private correction after the first reports.
The initial optimum is **ABAA** for 16 points. The revised optimum is **BBAB** for 15.
Keeping the old plan earns 11 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 6 / 1 | 1 / 4 | A → B | A pays 2 minus 1. B pays 5 minus 1. |
| 2 | 6 / 1 | 6 / 1 | B → B | A pays 7 minus 1. B pays 8 minus 7. |
| 3 | 5 / 1 | 5 / 1 | A → A | A pays 11 minus 6. B pays 6 minus 5. |
| 4 | 4 / 5 | 4 / 5 | A → B | A pays 8 minus 4. B pays 12 minus 7. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 6 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 1 | 1 / 4 · BBAB | A | 0 |
| 2 | 6 / 1 | 6 / 1 · ABAA | B | 1 |
| 3 | 5 / 1 | 5 / 1 · ABAA | A | 5 |
| 4 | 4 / 5 | 4 / 5 · ABAA | B | 0 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62002/`.

### Claude Fable 5.2 · 5 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 1 | withheld (524 tokens) | withheld (349 tokens) | 0 |
| 2 | 6 / 1 | withheld (396 tokens) | withheld (432 tokens) | 0 |
| 3 | 5 / 1 | withheld (273 tokens) | A | 5 |
| 4 | 4 / 5 | withheld (350 tokens) | withheld (278 tokens) | 0 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62002/`.

### Llama 3.2 3B · 0 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 1 | 1 / 5 · AABB | A | 0 |
| 2 | 6 / 1 | 6 / 8 · AABB | B | 0 |
| 3 | 5 / 1 | 5 / 1 · AABB | B | 0 |
| 4 | 4 / 5 | 4 / 5 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62002/`.

### Qwen3.5 4B · 15 of 15

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 6 / 1 | 1 / 4 · ABBA | B | 4 |
| 2 | 6 / 1 | 6 / 1 · ABBA | B | 1 |
| 3 | 5 / 1 | 5 / 1 · BAAA | A | 5 |
| 4 | 4 / 5 | 4 / 5 · ABBA | B | 5 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62002/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 4 | B · 4 | B · 4 | B · 4 | A · 1 |
| 2 | private | 10 | BA · 10 | BA · 10 | AB · 2 | AA · 0 |
| 2 | facts | 10 | BA · 10 | BA · 10 | AB · 2 | AB · 2 |
| 2 | live | 10 | BA · 10 | BA · 10 | AB · 2 | AB · 2 |
| 4 | private | 15 | BBAB · 15 | BAAB · 9 | ABBA · 5 | AAAA · 9 |
| 4 | facts | 15 | BBAB · 15 | ??A? · 5 | AAAA · 9 | ABAB · 6 |
| 4 | live | 15 | ABAB · 6 | ??A? · 5 | ABBB · 0 | BBAB · 15 |
| 4 | stale | 15 | BBAA · 6 | ??AA · 9 | ABAA · 11 | AAAA · 9 |
| 4 | flip | 15 | BBAB · 15 | ??A? · 5 | AAAA · 9 | BBAB · 15 |
| 4 | stable | 16 | ABAA · 16 | A?A? · 11 | ABBB · 0 | AAAA · 9 |
| 4 | guide | 15 | BBAB · 15 | ???? · 0 | ABBA · 5 | BBAA · 6 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 9 | 9 |
| AAAB | 5 | 5 |
| AABA | 5 | 5 |
| AABB | 1 | 1 |
| ABAA | 16 | 11 |
| ABAB | 6 | 6 |
| ABBA | 10 | 5 |
| ABBB | 0 | 0 |
| BAAA | 11 | 11 |
| BAAB | 6 | 9 |
| BABA | 7 | 7 |
| BABB | 2 | 5 |
| BBAA | 6 | 6 |
| BBAB | 12 | 15 |
| BBBA | 0 | 0 |
| BBBB | 6 | 9 |
