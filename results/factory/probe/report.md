# Output format check

This exploratory check follows the Factory results. It does not replace the original decisions.
Each model receives the same 40 prompts selected for repeat checks. This time the runner removes the JSON constraint.
Use the original prompts verbatim.
Keep the eight-token cap, the model weights, and the other options.
Accept only a single A or B, with optional JSON quotes and surrounding whitespace.
Changed counts differences among parseable letters. A blank cell means that no decision was comparable.

First, four control calls ask for A and B, each without and then with the constraint.
The expected control string is AABB. A question mark denotes an unparseable reply.

| Model | Controls | A | B | Other | Changed | p50 / p95 ms | Total s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | ?ABB | 0 | 0 | 40 |  | 222 / 286 | 11.6 |
| gemma3:12b | AABB | 0 | 0 | 40 |  | 755 / 1100 | 36.4 |
| qwen3:14b | AABB | 0 | 0 | 40 |  | 1154 / 1221 | 46.2 |

Each row includes 44 physical requests and USD 0 in local API charges.
Hardware and electricity costs are unknown. See [probe.csv](probe.csv) for token totals.
The sample measures sensitivity to formatting. It cannot characterize unrestricted reasoning.
