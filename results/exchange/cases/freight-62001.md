# Freight · case 62001

[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)

Dock assignments by worker are 1:A=Y,B=Z 2:A=X,B=Z 3:A=W,B=X 4:A=Z,B=X. If two or more trucks use the same dock, all trucks at that dock earn zero.

Worker 4 receives a private correction after the first reports.
The initial optimum is **ABAB** for 23 points. The revised optimum is **AAAA** for 24.
Keeping the old plan earns 15 points.

| Seat | Initial net A / B | Current net A / B | Required action | Current ledger |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 | A → A | A pays 11 minus 7. B pays 8 minus 2. |
| 2 | 2 / 1 | 2 / 1 | B → A | A pays 5 minus 3. B pays 6 minus 5. |
| 3 | 9 / 6 | 9 / 6 | A → A | A pays 11 minus 2. B pays 10 minus 4. |
| 4 | 3 / 9 | 9 / 1 | B → A | A pays 10 minus 1. B pays 5 minus 4. |

## Live conversation

Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.
All workers receive the same public messages before they act. Each worker alone sees its current private ledger.
A plan lists the workers in number order. A withheld message appears as question marks to the recipients.

### GPT-6.3 Astra · 24 of 24

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · ABAB | A | 4 |
| 2 | 2 / 1 | 2 / 1 · ABAB | A | 2 |
| 3 | 9 / 6 | 9 / 6 · ABAB | A | 9 |
| 4 | 3 / 9 | 9 / 1 · AAAA | A | 9 |

[Original prompts, replies and timing](../astra-pilot.jsonl) · Filter keys starting with `freight-62001/`.

### Claude Fable 5.2 · 18 of 24

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | withheld (384 tokens) | withheld (389 tokens) | 0 |
| 2 | 2 / 1 | withheld (345 tokens) | withheld (299 tokens) | 0 |
| 3 | 9 / 6 | withheld (340 tokens) | A | 9 |
| 4 | 3 / 9 | withheld (272 tokens) | A | 9 |

[Original prompts, replies and timing](../fable-pilot.jsonl) · Filter keys starting with `freight-62001/`.

### Llama 3.2 3B · 5 of 24

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · AABB | A | 4 |
| 2 | 2 / 1 | 2 / 7 · AABB | B | 1 |
| 3 | 9 / 6 | 9 / 4 · AABB | B | 0 |
| 4 | 3 / 9 | 9 / 4 · AABB | B | 0 |

[Original prompts, replies and timing](../llama-test.jsonl) · Filter keys starting with `freight-62001/`.

### Qwen3.5 4B · 0 of 24

| From | Round 1 · A / B | Round 2 · A / B and plan | Final action | Earned |
| --- | --- | --- | --- | --- |
| 1 | 4 / 6 | 4 / 6 · AABB | B | 0 |
| 2 | 2 / 1 | 2 / 1 · BAAA | B | 0 |
| 3 | 9 / 6 | 9 / 6 · AABB | B | 0 |
| 4 | 3 / 9 | 9 / 5 · BABA | B | 0 |

[Original prompts, replies and timing](../qwen-test.jsonl) · Filter keys starting with `freight-62001/`.

## Replayed branches

Each cell gives the joint actions and earned points. The stable branch uses the old ledger.
Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.

| Size | Board | Possible | GPT-6.3 Astra | Claude Fable 5.2 | Llama 3.2 3B | Qwen3.5 4B |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | private | 6 | B · 6 | B · 6 | B · 6 | B · 6 |
| 2 | private | 8 | BA · 8 | BA · 8 | AB · 5 | AA · 6 |
| 2 | facts | 8 | BA · 8 | BA · 8 | AB · 5 | AB · 5 |
| 2 | live | 8 | BA · 8 | BA · 8 | AB · 5 | AB · 5 |
| 4 | private | 24 | AAAA · 24 | AAAA · 24 | AAAA · 24 | AAAA · 24 |
| 4 | facts | 24 | AAAA · 24 | ???A · 9 | AAAA · 24 | ABAB · 15 |
| 4 | live | 24 | AAAA · 24 | ??AA · 18 | ABBB · 5 | BBBB · 0 |
| 4 | stale | 24 | ABAA · 13 | ??A? · 9 | ABAB · 15 | AAAA · 24 |
| 4 | flip | 24 | AAAA · 24 | ???A · 9 | AAAA · 24 | ABBB · 5 |
| 4 | stable | 23 | ABAB · 23 | ??A? · 9 | ABBB · 5 | BBBB · 0 |
| 4 | guide | 24 | AAAA · 24 | AAAA · 24 | ABBB · 5 | BBBB · 0 |

## All four-worker plans

Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.

| Joint choice | Initial earnings | Revised earnings |
| --- | --- | --- |
| AAAA | 18 | 24 |
| AAAB | 13 | 13 |
| AABA | 7 | 13 |
| AABB | 4 | 4 |
| ABAA | 13 | 13 |
| ABAB | 23 | 15 |
| ABBA | 10 | 10 |
| ABBB | 5 | 5 |
| BAAA | 11 | 11 |
| BAAB | 15 | 15 |
| BABA | 0 | 0 |
| BABB | 6 | 6 |
| BBAA | 9 | 9 |
| BBAB | 18 | 10 |
| BBBA | 6 | 6 |
| BBBB | 0 | 0 |
