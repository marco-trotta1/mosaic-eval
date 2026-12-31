# Run Mosaic Exchange

Exchange tests whether private information changes a team's actions. The [frozen design](exchange-design.md) specifies the selection rules and outcomes.
The [public protocol revision](https://github.com/marco-trotta1/mosaic-eval/commit/ede4871dbb050925ebbdba8b0551a20a47ec03d0) precedes the first test call.
The [three-agent example](exchange-demo.md) explains the change from the static prototype.

## Audit a published case

1. Open the [case index](../results/exchange/cases.md). Select a case.
2. Compare the original payments with the corrected ledger. Find the worker that received the correction.
3. Check both broadcasts. Each plan gives the actions in seat order.
4. Read the live decisions. Compare their earnings with the exact maximum at the bottom of the page.
5. Inspect the first reports, private branch, facts branch and reversed messages in the corresponding JSONL file.

Each line after the header records one physical request. The key gives the case, roster size, stage, arm and seat.
A zero roster size identifies the initial report shared across sizes. A question mark in a prompt hides a field.
The system instruction appears in the header. Each turn stores the exact prompt, answer text, stop reason, elapsed milliseconds and token counts.
The scorer rebuilds every prompt from the earlier public messages. It checks for duplicate, missing, extra and altered histories.
A replay establishes internal consistency. The provider does not sign these logs.

For example, print every request for one of the shared cases.

```sh
grep -F 'freight-62000/' results/exchange/astra-pilot.jsonl
```

## Rebuild the release offline

Use Python 3.13.5 at the repository root. Install the dependencies once.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python verify.py --figures
```

The verifier needs no model server or API credential. For different font or platform libraries, omit `--figures` to skip PNG byte checks.
Use these commands to regenerate the evidence and figures separately.

```sh
.venv/bin/python -m exchange.report results/exchange --out scratch/rebuilt
.venv/bin/python -m figures.build --out scratch/figures
```

## Test an installed Ollama model

The runner sends only synthetic tasks to a local server on the loopback interface. It never pulls weights.
Start Ollama and use the exact installed tag. Begin with one case per family and one concurrent request.
The first command makes 159 calls. The second command replays them without a server.

```sh
python3 -m exchange.challenge scratch/small.jsonl --model llama3.2:3b --per-task 1
python3 -m exchange.challenge scratch/small.jsonl
```

Use another output file for the full screen. A complete run uses 5,724 calls.
Stop and run the same command to resume. Do not change the model digest, version or sample.
For models with a separate thinking mode, pass `--disable-thinking`. A separate reasoning stream stops collection.

```sh
python3 -m exchange.challenge scratch/full.jsonl --model llama3.2:3b --workers 2
python3 -m exchange.challenge scratch/full.jsonl > scratch/full-summary.json
```

The JSON lists estimates as mean, lower and upper 95% bounds. All six checks must pass.
The `quality` object counts missing actions and scores above the best complete plan.
Inspect `worst_complete_gain` for a conservative comparison. It completes missing live actions unfavorably and missing private actions favorably.
See the [collision example](ceiling.md#what-a-missing-action-can-do) before interpreting a result with missing actions.
A short run has no screen decision. The screen is specific to these tasks. Do not treat it as a hiring standard.

### Use fresh cases

Choose an unused integer of at least 100000. Keep it private until the participants commit their responses.
Use the same start for all participants. Distinct 108-case runs require disjoint intervals of 108 seeds.
The following example uses the published generator on new indices. Replace the example seed for a blind test.

```sh
python3 -m exchange.challenge scratch/fresh.jsonl --model llama3.2:3b --first-seed 310000
```

### Use another local runtime

Supply a stateless Python callback. It receives the system instruction, a single worker view and a JSON schema.
Return the raw answer and the counts from inference. Enforce a 2,048-token context and at most 64 generated tokens in the runtime.
Do not use tools, retained history or a separate reasoning stream. Keep all invalid responses.
This interface trusts the runtime. The official data use the pinned collectors below.

```python
from pathlib import Path
from exchange.challenge import Reply, evaluate

def participant(system, prompt, schema):
    # Replace this constant policy with your runtime.
    import json
    fields = schema["properties"]
    output = {name: field["enum"][0] for name, field in fields.items()}
    return Reply(json.dumps(output), input_tokens=1, output_tokens=1)

result = evaluate(Path("scratch/example.jsonl"), player=participant,
                  identity={"model": "constant-test-double", "version": "1"}, count=1)
print(result["statistics"]["live"])
```

The example uses placeholder token counts for a test double. Its output is not a measurement of model inference.

## Collect a replication with the pinned clients

**New calls consume local resources or subscription quota.** Offline replay above avoids all inference.
Install the pinned model weights and Ollama 0.40.22. Use four simultaneous requests only when memory permits.
For the published study one 24 GiB Apple silicon machine loaded one model at a time.
Keep the server running in a separate terminal.

```sh
OLLAMA_HOST=127.0.0.1:11446 OLLAMA_NUM_PARALLEL=4 OLLAMA_MAX_LOADED_MODELS=1 ollama serve
```

```sh
python3 -m exchange.run llama --split test --workers 4
python3 -m exchange.run qwen --split test --workers 4
```

The clients require signed-in plans. Each hosted pilot uses 954 calls.
Use Codex CLI 0.180.0 and Claude Code 2.1.337. Read the [client notes](frontier.md#reproduction) before proceeding.

```sh
python3 -m exchange.run astra --split pilot --workers 6
python3 -m exchange.run fable --split pilot --workers 6
python3 -m exchange.report scratch/exchange --out scratch/new-study
```

The model names are client aliases. The OpenAI log records the requested model. It cannot attest an immutable revision.
Claude uses its native structured response facility. The collector rejects extra inference iterations and external tool use.
Both clients request low effort. A reply above 256 reported reasoning tokens becomes missing before the next message or score.
The [price conventions](frontier.md#timing-and-cost) use estimated list rates. They cannot establish subscription charges.
The Exchange collector uses up to six concurrent requests per hosted client and four per local model.
The logs retain per-turn estimates and total input counts. They omit the split between cached and uncached input.
Offline replay sums the saved estimates. It cannot verify the underlying invoice or recalculate the cache split.
The local pilot rows are a subset of the full sample. Do not add their costs or case counts twice.

## Read the diagnostics

The [condition table](../results/exchange/conditions.csv) reports eleven roster and board combinations per case.
Each model uses 53 unique turn keys per case, including four common reports. Identical text may occur under different keys.
At four workers, stable reuses the three unchanged senders' proposals. It recomputes the revised sender's proposal and all four actions.
Arm order is fixed. Fresh contexts reduce carryover. Repeated requests may vary, so changes in actions can include sampling noise.

The [message audit](../results/exchange/actions.csv) counts complete actions and positions that used both choices.
The [coverage audit](../results/exchange/bounds.csv) explores missing actions. Neither changes the frozen screen.
The [case metrics](../results/exchange/cases.csv) use these definitions.

| Field | Definition |
| --- | --- |
| live, private, facts, stale, flip, guide, stable | Earnings divided by that arm's exact maximum, as a percentage |
| vs_X | Live minus X in percentage points |
| output_N, capacity_N | Earnings and maximum points with N workers |
| slope | Increase in mean earnings per doubling from one to four workers |
| initial_truth, proposal_truth | Percentage of workers who state both net values correctly |
| correction_true, leader_plan | Whether the revised worker reports correct values or proposes the optimal revised plan, scored separately |
| peer_correct | Percentage of affected peers choosing the required new action |
| late_switch | Percentage of affected peers correct on both stable and revised branches |
| flip_switch | Percentage of workers choosing opposite valid actions after the plan reversal |
| adopted | Percentage following their own valid proposal at their own seat |
| consensus, optimum | Unanimous valid proposals and final optimality, each scored separately |
| vote, self | Execute the most frequent proposal or each worker's own proposed action |
| fixed_live, fixed_gain | Admit over-limit final decisions, with earlier messages held fixed |

### Exploratory checks

The [fixed-peer test](ceiling.md) gives an ideal planner both sets of ledgers.
It bounds performance when the other three workers have the same joint action distribution in stable and live.
The [alternative assignments](../results/exchange/assignments.csv) use the reports that reached the board.
They assume a dispatcher can enforce its decision. Neither check changes the original pass criteria.

* `identified` in the assignment file gives the seat whose reported values changed. Zero means no unique change.
* `identified` in the case metrics gives 100 for correct identification and zero otherwise.
* `follow` uses the sole changed proposal. It falls back to the vote if the change is ambiguous.
* `dispatch` optimizes reported values. `rotated` averages scores after assigning these values to the three wrong positions in turn.
* `stable_live` averages the two branch scores. `fixed_peers` gives the bound. `vs_fixed_peers` gives the difference in points.

The code and logs contain public decisions and visible messages. They do not contain private reasoning traces.
