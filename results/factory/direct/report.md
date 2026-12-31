# Output format check

This exploratory check follows the Factory results. It does not replace the original decisions.
Each model receives the same 40 prompts selected for repeat checks. This time the runner removes the JSON constraint.
Append this instruction to the same prompts. “Reply with only one letter, A or B. Do not explain.”
Keep the eight-token cap, the model weights, and the other options.
Accept only a single A or B, with optional JSON quotes and surrounding whitespace.
Changed counts differences among parseable letters. A blank cell means that no decision was comparable.

First, four control calls ask for A and B, each without and then with the constraint.
The expected control string is AABB. A question mark denotes an unparseable reply.

| Model | Controls | A | B | Other | Changed | p50 / p95 ms | Total s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | ?ABB | 16 | 24 | 0 | 11 | 109 / 169 | 6.9 |
| gemma3:12b | AABB | 22 | 18 | 0 | 18 | 846 / 921 | 34.6 |
| qwen3:14b | AABB | 22 | 18 | 0 | 22 | 735 / 771 | 28.1 |

Each row includes 44 physical requests and USD 0 in local API charges.
Hardware and electricity costs are unknown. See [probe.csv](probe.csv) for token totals.
The sample measures sensitivity to formatting. It cannot characterize unrestricted reasoning.
