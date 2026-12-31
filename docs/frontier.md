# Hosted model comparison

This extension uses the [Factory protocol](factory.md) and the [three games](protocol.md).
The primary comparison uses the Factory variant with a direct one-letter instruction.
The model sees the same user prompt as each local model in the [format study](../results/factory/instruction/report.md).
The original local JSON condition remains separate.

## What the comparison measures

Each worker chooses a job from its own view of eight workers.
The score measures how much of the maximum feasible output the team produces.
The main effect subtracts the score with random peer reports from the score with accurate reports.
It uses groups of eight and weights the two prompt frames equally.

A model can benefit from accurate reports and still perform worse than a rule that ignores them.
Read the effect together with the accurate score and the specialist baseline.
The isolated condition retains all eight workers and removes information about peers.
Random reports can also change how strongly workers agree with each other.

* Use all 200 primary views. Shuffle with seed 261105417. Use the same 40 repeat views from seed 74291.
* Start each request with a new context. Use the first decision for each view.
* Use the saved policy for every roster, group size and report mask. Keep each worker’s own specialty correct.
* Accept A or B with optional JSON quotes and surrounding whitespace. Reject explanations and Markdown formatting.
* Give an invalid decision zero production. Never replace it with a second attempt.
* Stop collection on access or transport failure. Keep all completed decisions for a restart.
* Compute scores for both frames and all 256 rosters. Enumerate all 256 shared error masks.
* Recompute the effect after replacing the 40 primary choices with repeat choices. This check measures sensitivity to resampling those views.
* Check the accurate scores separately with a scalar calculation for each of the nine specialty counts.

The masks and rosters share the same worker decisions. Their means have no sampling error conditional on those decisions.
The repeat check does not estimate variation across model revisions or across independent full runs.
The local one-letter logs lack identical repeat calls. The comparison leaves those cells blank.

## Worked roster

The [replay](https://marco-trotta1.github.io/mosaic-eval/) starts with two A specialists and six B specialists.
We chose this example after collection. Use the formula prompt, accurate reports and groups of eight.
Each row uses eight copies of one model. Read the choices from seat one to seat eight.

| Model | Choices | B workers who switch | A units | B units | Share of optimum |
| --- | --- | ---: | ---: | ---: | ---: |
| Gemma 3 12B | AABBBBBB | 0 | 4 | 12 | 87.5% |
| Claude Fable 5.2 | AAAABBBB | 2 | 6 | 8 | 100.0% |
| GPT-6.3 Astra | AAAABBAA | 4 | 8 | 4 | 77.8% |

The best team output is 48/7 units. Switching four workers leaves too little capacity for job B.
The default mixed team alternates models. Select the same model for both seat groups to reproduce each row.

## Four matched seeds

The supplementary comparison uses seeds 1101 through 1104, the first four of the original 16.
We fixed this subset before collecting hosted responses to the three games.
Each model plays Relay, Meet and Book at all four sizes with live, silent and guided boards.
The runner caches exact prompt matches across boards and sizes. Costs count physical requests only.
The scorer reconstructs the local prompt cache for the same four seeds.

For each seed, divide live minus silent production by 24 possible units at eight copies.
Average the four differences. Draw 10,000 paired bootstrap samples of four seeds with replacement using seed 8102.
The 2.5th and 97.5th percentiles describe this small sample. Four seeds give little information about rare events.
Use the individual seed results. Do not infer a stable ranking or compare the new means with the 16-seed local means.

After observing Markdown and explanations, we added a second parser for the final actions only.
It accepts a first line containing a single letter, including bold letters.
The check preserves the original messages and all delivered boards. Neither hosted run uses a schema for these games.
The local runs enforce JSON. This difference can affect both the individual actions and the final team score.

## Clients and settings

The [OpenAI catalog](https://developers.openai.com/api/docs/models), [Anthropic guide](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)
and [Google catalog](https://ai.google.dev/gemini-api/docs/models) identify the target models.
The collection date is 2026-12-31 UTC. The aliases can change.

| Model | Client | Model selection | Output settings |
| --- | --- | --- | --- |
| GPT-6.3 Astra | Codex CLI 0.180.0 | Requested `gpt-6.3-astra` | Low effort, one final answer |
| Claude Fable 5.2 | Claude Code 2.1.337 | Response reports `claude-fable-5-2` | Low effort, USD 0.50 client budget per request |
| Gemini 4 Carbon | Google Antigravity 1.6.7 | Target `gemini-4-carbon-low` | No completed requests |
| Llama, Gemma, Qwen | Ollama 0.40.22 | Frozen local weight digests | Eight output tokens, temperature zero, seed 2718 |

The hosted clients use existing subscriptions. Each call runs in a new temporary directory.
The Claude client runs in safe mode with no tools and no saved session.
The OpenAI client uses an ephemeral read-only session with shell, apps, web search, memories and subagents disabled.
Its JSON output reports usage without independently attesting the serving snapshot. The log records the requested model ID.
The OpenAI collector disqualifies a tool event or an extra commentary message. It counts reconnects that precede a completed response.
Both clients retain their own internal instructions. The headers record the exact client settings.
The clients can use more reasoning tokens than the local models. This compares systems with different compute budgets.
It cannot isolate the effect of the model weights.

## Timing and cost

Measure elapsed time from client launch through exit. Include client startup, network time and reconnects.
The OpenAI collector allows seven concurrent calls. The Claude collector allows eight.
The local measurements use serial requests. Avoid interpreting these times as a speed ranking.
The cost table separates primary decisions, repeat checks, the A control and the four-seed pilot.
Cached tokens count toward input. Thinking tokens count toward output when the client reports them that way.

Subscription prices and actual incremental charges are unknown.
Claude reports a list-price equivalent for each call.
For OpenAI, use USD 8 per million new input tokens, USD 0.40 per million cached tokens and USD 40 per million output tokens.
The [model catalog](https://ai-gateway.vercel.sh/v1/models) supplies the price snapshot. These estimates exclude subscription fees.
Local API charges exclude electricity and hardware.

## Failed attempts and exclusions

Initial gateway controls failed authentication before inference for all three targets. These calls cost USD 0.
Google also required a new sign-in. No score or rank exists without a complete log.
Two earlier client checks also asked for the letter A. These checks do not contribute to the reported tables.

The [Claude calibration](../results/frontier/calibration/fable.jsonl) stopped when one call exceeded the initial USD 0.10 client limit.
The log retains one control and 24 decisions. The revised collector counts future budget stops as invalid.
The [OpenAI calibration](../results/frontier/calibration/astra.jsonl) retained one control and 69 decisions.
An unexpected error event interrupted the first attempt. A later request emitted a tool event.
The final run explicitly prohibits tools in the instruction and rejects their use in scoring.
Both runs restart the entire schedule. The calibration logs exclude failed requests without usable records.
Their partial costs do not measure the total cost of those attempts.

## Reproduction

Use Python 3.13.5 and the [pinned dependencies](../requirements.txt). The release check runs offline.

```sh
python3 verify.py
```

New calls consume account quota. Check your plan before collecting.
Use a separate folder for each client version and protocol.
Install the client versions in the table. Sign in to the client for each model you plan to run.

```sh
python3 -m frontier.subscription astra scratch/clients/astra.jsonl --workers 7
python3 -m frontier.subscription fable scratch/clients/fable.jsonl --workers 8
python3 -m frontier.subscription carbon scratch/clients/carbon.jsonl --workers 1
python3 -m frontier.report scratch/clients/*.jsonl --out scratch/comparison
```

The Google adapter requires `agy login` and access to the pinned model. It has no live validation yet.
Set `AGY_BIN` to the executable path if necessary.
Pass only complete logs to the report command. Specify the same seed count on each collection and report command.
Append `--seeds 4` to reproduce the published selection. Use `--seeds 16` to include all original pilot seeds.
The runner sends private prompts first. Then it constructs live, silent and guided boards from that model’s messages.
It reuses identical prompts across the pilot. Each Factory repeat remains a separate request.

### Optional API replication

The separate gateway route requests low reasoning effort and a 512-token completion limit.
Its calls require purchased credits. No published client result uses this route.
Keep the credential in `AI_GATEWAY_API_KEY` or the ignored `.env.local` file. Do not share the credential.
Set a nonrenewing key budget at the provider. Choose a local limit in USD.
The runner reserves USD 0.032 per active call using the quoted rates. It sums the reported inference costs.
The local limit cannot cover unreported failures, price changes, provider surcharges or other processes.
Run only one collector per folder.

```sh
python3 -m frontier.run scratch/gateway --check --max-usd 0.10
python3 -m frontier.run scratch/gateway --seeds 0 --max-usd 25
python3 -m frontier.report scratch/gateway/*.jsonl --out scratch/api-comparison
```

The second command includes the controls in its limit. It resumes from the first command.
The gateway path has offline test coverage only. Its controls failed before model inference in this study.
