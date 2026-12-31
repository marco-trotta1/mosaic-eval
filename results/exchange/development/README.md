# Development runs

These calls have zero weight in the results. Development uses two seeds per family.
Each log begins with the source digest, server version, weight digest and options.
Use the corresponding source revision for offline replay.

* [Static trial](static/) uses [4f82801](https://github.com/marco-trotta1/mosaic-eval/tree/4f82801). Each local model made 264 calls.
  Llama proposed AABB in 48 of 48 four-worker plans. It chose A in 120 of 120 four-worker actions.
  Mean four-worker live efficiency was 63.7% for Llama and 45.3% for Qwen over six cases.
  The instruction allowed agents to earn points while ignoring new information.
* [Revised trial](revised/) uses [6eb6c08](https://github.com/marco-trotta1/mosaic-eval/tree/6eb6c08). Each local model made 318 calls.
  We added a private revision and the stable branch after the [three-worker demonstration](../../../docs/exchange-demo.md).
  The revised generator can select different worlds for the same seed. Do not compare scores as a causal effect of changing instructions.

The release collector adds a pilot split and formatting changes. The stored prompts permit direct inspection of both development runs.
