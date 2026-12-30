# Audit the data

## Inspect a run

Each JSONL log starts with the model tag, weight digest, quantization, runtime, seeds, and generation settings.
The source ID covers the concatenated text of `mosaic/tasks.py` and `mosaic/run.py`, in that order.
Each later row stores a unique prompt and the raw JSON reply string.
The row also stores the parsed answer, completion timestamp, token counts, elapsed milliseconds, server timing, and stop reason.

Run the audit with the standard library. Replace the file name to check a new log.

```sh
python3 -m mosaic.audit results/llama.jsonl
```

The audit checks the source ID and settings. It regenerates each expected prompt and parses each saved reply.
It rejects missing or additional prompts, duplicates, inconsistent answers, and invalid timing or token counts.
It then recomputes the actions and scores. This checks internal consistency. It cannot certify the origin of the saved replies.

## Read a trial

Each row in `trials.csv` identifies a model, seed, task, team size, and condition.
The compact strings use worker order. The first character belongs to worker 1.

| Field | Meaning |
| --- | --- |
| sent | Unmodified first decisions before the intervention |
| guide | Correct reports or one full matching |
| actions | Simultaneous final decisions |
| earned | One digit for each worker's credit |
| units | Sum of the credit digits |
| individual | Units before Meet applies its unanimity rule |
| tokens | Input and output tokens for the logical team, including reused calls |

The independent rule uses each worker's private information alone.
It translates its own code in Relay, avoids its own veto in Meet, and picks its first allowed slot in Book.
It uses zero model calls. Its data appear once for each seed, game, and size in the silent condition.

## Read an estimate

The file `estimates.csv` gives the estimate and both endpoints of its 95% bootstrap interval.
The task name `all` denotes the equal-weight mean of the three games.
The suffix `pct` denotes percent. The suffix `pp` denotes percentage points.
The doubling contrast appears with size 8. It uses the two-copy and eight-copy endpoints.

The file `costs.csv` counts physical requests across all conditions.
The executor sends one local request at a time. The latency quantiles describe those requests.
Token counts use each model's own tokenizer. They do not give comparable floating-point operation counts.
