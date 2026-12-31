# Audit the data

## Mosaic Exchange

The [case index](../results/exchange/cases.md) links all 108 broadcasts, corrections, decisions and payoffs.
See the [field guide](exchange.md#read-the-diagnostics) and [replay commands](exchange.md#rebuild-the-release-offline).
The [results](../results/exchange/report.md) separate the 18-case pilot from the full local screen.
For the current graphics and draft captions, use the [gallery](../results/figures/README.md).

## Controlled comparison

The [16-seed comparison](../results/controlled/report.md) uses the [common answer contract](controlled.md) for all five models.
Run the following command at the repository root. It reads the released logs without network access.

```sh
python3 -m controlled.report results/controlled --out scratch/controlled-replay
```

The first line of each log identifies the client, schema, settings and seed list.
The remaining lines give the prompt, raw answer, stop reason, time, token counts and price estimate for each completed call.
A control checks the required format. The scorer excludes controls from scores and reports their costs separately.
The field `thinking` gives the reported reasoning count. Local models supply no separate reasoning stream.
Read the cost basis before adding amounts. The two hosted estimates use different sources.

* `summary.csv` gives the main comparison. `estimates.csv` includes every game and team size.
* `per-seed.csv` gives eight-worker totals. `contrasts.csv` gives ten paired tests with Holm correction.
* `trials.csv` contains 2,880 model trials and 192 trials for the independent rule.
* `budgets.csv` gives the scores and missing choices at all six cutoffs. `budget-gaps.csv` compares the hosted effects.
* `budget-trials.csv` contains the 17,280 model trials across the six cutoffs. These trials reuse responses.
* `previous.csv` compares the overlapping seeds with the earlier releases. `costs.csv` counts physical requests by phase.
* `social/` contains the eight charts and the draft captions. The report regenerates them from the tables.

The fields `sent` and `actions` in the controlled study include a question mark for each rejected response.
The following sections describe the original local study and its follow-ups.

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

## Rebuild the follow-up studies

Use the Python environment from the [README](../README.md). Run these commands at the repository root.

```sh
.venv/bin/python -m factory.report results/factory/llama.jsonl results/factory/gemma.jsonl results/factory/qwen.jsonl --out scratch/factory --web scratch/decisions.json
.venv/bin/python -m mosaic.replicate results/confirmation/gemma.jsonl --out scratch/confirmation
```

Factory enumerates true rosters and report masks. The columns in `conditions.csv` specify the model, prompt, group size, and independent flip probability.
The last two columns give the score under different roster distributions.
The file `mixtures.csv` names each pair and lists the seats of the first model with one-based digits.
The other four seats use the second model. The replay page uses alternating seats for mixed models.

The confirmation log keeps all 24 requests per seed in order. The scorer rebuilds the exact board and checks every prompt.
The output uses separate directories for exploratory and confirmatory data.

## Collect new model replies

These commands use a local Ollama server on port 11434. They make new calls and can take time.
The confirmation requires the same Gemma weight digest and server version as the pilot.
The format checks use the installed models from the Factory logs. Use empty output directories for those checks.

```sh
.venv/bin/python -m mosaic.replicate scratch/confirmation/gemma.jsonl --collect-port 11434
.venv/bin/python -m factory.probe results/factory/*.jsonl --collect-port 11434 --out scratch/factory/probe
.venv/bin/python -m factory.probe results/factory/*.jsonl --collect-port 11434 --direct --out scratch/factory/direct
```

To audit a format check, keep its logs one directory below the matching Factory logs.
For example, use the original logs with the following command.

```sh
.venv/bin/python -m factory.probe results/factory/probe/*.jsonl --out scratch/probe-summary
```

Each format check uses the same 40 repeated states per model. The second check adds an explicit response instruction.
Both retain the original output cap. They use the visible response text only.

## Complete the exploratory response comparison

The [first check](../results/factory/probe/report.md) removes the JSON constraint.
The [second check](../results/factory/direct/report.md) also requests a one-letter reply in the prompt.
The two checks use the same 40 views. The follow-up fills the 160 other views with the second format.
It also tests the 40 original views with both the constraint and the explicit instruction.
This gives 200 new calls per model. The exploratory table uses 160 of these calls and 40 from the second check.

To collect this last set, use a separate directory.

```sh
.venv/bin/python -m factory.probe results/factory/*.jsonl --collect-port 11434 --direct --complete --out scratch/factory/instruction
```

To rebuild the published comparison offline, run the next command.

```sh
.venv/bin/python -m factory.response results/factory/instruction/*.jsonl --out scratch/format --web scratch/direct.json
```

The scorer expects matching file names in the Factory directory and its `direct` and `instruction` subdirectories.
To score a new collection under `scratch/factory`, put the original model logs in that directory first.
