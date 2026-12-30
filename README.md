# Mosaic Eval

**Does a model produce more useful work when it can hear its peers?**

Mosaic measures teams of 1, 2, 4, and 8 copies of one language model.
It compares their decisions with peer messages visible, hidden, or replaced by correct reports or a feasible plan.

The design follows the measurement proposal in [Organizing Intelligence, §8](https://arxiv.org/pdf/2611.05417#page=54) by Alex Imas, Andrew Koh, and Shane Legg.
The [protocol](docs/protocol.md) defines the games, interventions, estimates, and limits.

| Game | Private information | One unit of output |
| --- | --- | --- |
| Relay | A revision log and a local lookup table | Translate the previous worker's true code |
| Meet | One veto per worker | Everyone selects the first site that survives all vetoes |
| Book | Two eligible slots per worker | Take an eligible slot without a collision |

## Run a local model

Use Python 3.11 or later. Start Ollama and install the model you want to test.
The runner uses only the Python standard library. It connects to the local server.

```sh
python3 -m unittest discover -s tests -v
python3 -m mosaic.run llama3.2:3b scratch/llama.jsonl --seeds 2401 2402
```

Use the exact installed model tag. Omit `--seeds` for the 16 pilot seeds.
Repeat the command to resume an interrupted log. Keep separate logs for different models or settings.

## Citation

Alex Imas, Andrew Koh, and Shane Legg. [Organizing Intelligence](https://arxiv.org/abs/2611.05417). 2026. arXiv:2611.05417.

This independent benchmark uses original games. The [MIT license](LICENSE) covers the repository. Model weights and the paper have separate terms.
