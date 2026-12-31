# Mosaic · controlled 16-seed study

This study revisits Relay, Meet and Book. It uses fresh calls for every model, including the four seeds in the earlier comparison.
The [task definitions](protocol.md) and [original source](../mosaic/tasks.py) stay fixed. Factory is a separate study with exhaustive rosters.

The first four hosted seeds informed this design. We selected the answer contract and budget before the new calls.
We wrote this document during collection. This study has no independent preregistration.

## Question and primary outcome

Does a team finish more work when members can read their peers’ messages?
Compare the same model on the same private cards with and without those messages.
Workers send one simultaneous message and then take one simultaneous action. No worker gets another worker’s private card.

* Use seeds 1101 through 1116. Play all three games at sizes 1, 2, 4 and 8.
* The live board displays the team’s reports. The silent board preserves only each worker’s own report.
* The guided board supplies correct reports for Relay and Meet. In Book it supplies a feasible assignment.
* In Relay, translate the preceding worker’s true code. In Meet, all workers must select the same correct site.
* In Book, count only eligible reservations without collisions. No decision can earn more than one unit.
* Give each game equal weight. Use the eight-worker live score minus the silent score as the primary outcome.

A seed has 24 available units at size eight. Divide the difference in units by 24 and multiply by 100.
Average the 16 paired differences. The unit is a percentage point.
Read this effect alongside live, silent and guided output. A low silent score can increase the difference.
Solo performance measures a simpler task. It cannot replace the matched silent control.

## An identical answer contract

The [collector](../controlled/run.py) sends the same benchmark text and system instruction to all five clients.
The system instruction asks for one choice, no explanation, no external tools and at most 256 reasoning tokens.
Each client receives the same schema. It requires one object with exactly one field.

```json
{"answer": "A"}
```

Only the uppercase letters A through H are valid. The scorer rejects extra fields, duplicate keys, free text, and missing or invalid answers.
It does not extract letters from prose. The same rule applies to proposals and final actions.
Two unscored requests check that the client can return A and H before the games start.

* Astra uses the Codex output schema in an isolated directory with an ephemeral session.
  The client selects GPT-6.3 Astra and reports usage. It does not attest an immutable model revision.
* Fable uses the Claude Code JSON schema in safe mode. Its native structured output can report a second client turn for serialization.
  The client marks this serialization step as `tool_use`. The scorer accepts only one model iteration with no external tool use. It checks the returned JSON against the structured value.
* The three local models use the same schema through Ollama. The runner checks each weight digest and the server version against the original logs.
  Use temperature zero, seed 2718 and a 2,048-token context. The local generation cap is 256 tokens to accommodate the wrapper.
  The local clients produce no separate reasoning stream. The runner disables Qwen thinking and rejects visible thinking output.

The clients use different tokenizers, internal prompts and schema implementations. The local runs use quantized weights.
A common response contract prevents the earlier scoring ambiguity. It does not equalize client behavior.
Compare the new and old settings on the same seeds only. Several settings changed together.

## Reasoning budgets

Both hosted clients request low effort. Read the [Codex settings](https://learn.chatgpt.com/docs/config-file/config-reference) and [Claude CLI settings](https://code.claude.com/docs/en/cli-reference). That setting alone does not imply equal reasoning use.
The primary rule admits a message or decision only if the client reports at most **256 reasoning tokens for that call**.
An over-limit reply becomes a question mark before its peers see the board. An over-limit action earns no credit.
Every trial stays in the denominator. No worker gets a second attempt for format, reasoning or score.

The clients report usage after generation. This rule limits the reasoning behind accepted decisions.
It cannot stop provider computation, constrain hidden work that the provider does not report, or equalize hardware time.
A cutoff of zero admits only replies with zero reported reasoning tokens.
Local zeros denote the absence of a separate reasoning stream. They do not measure internal computation.

Repeat the scoring with limits of 0, 32, 128 and 512, and without a cutoff.
All conditions retain the original 256-token instruction. They test admission thresholds on the collected policy.
They cannot show how a provider would adapt to a different generation limit.

Regenerate the delivered board at each cutoff. When a cutoff changes a prompt, query the model for that prompt.
Reuse a recorded response only for an identical prompt under the same client settings.
Collect the primary schedule first. The additional calls for alternate boards have separate costs.
Cache identical prompts across seeds as in the original pilot. A replayed decision is not a new observation.

## Inference

Treat the seed as the independent sampling unit. Keep its three games, team sizes and boards together.
Use 10,000 paired bootstrap draws with NumPy seed 8102 for pointwise 95% percentile intervals.
Report all 16 seed differences and show the last 12 separately. The last 12 exclude the original hosted pilot.
The local models previously saw all 16 public seeds. Public seeds limit claims about generalization.

For each of the ten model pairs, subtract the second model’s primary effect from the first within each seed.
Enumerate all 65,536 sign assignments. Count absolute sums at least as large as the observed absolute sum.
This two-sided test assumes the paired differences are sign-exchangeable under the null. Apply Holm correction across the ten pairs.
The budget and task breakdowns are descriptive. The intervals do not measure variation across reruns or model revisions.

## Costs and provenance

Time each request through client completion. Client startup, concurrency and connection retries affect the timings.
The study uses four concurrent local calls, eight Claude calls and six to seven Astra calls.
Use the [previous cost conventions](frontier.md#timing-and-cost). The hosted amounts are list-price equivalents for recorded usage.
They do not show incremental subscription charges. Local API charges exclude hardware and electricity.
The logs omit authentication details, tool payloads and hidden reasoning text. They include raw answers, counts, settings and timing.
Network failures stop the collector without creating an answer. Resume with the same settings to fill incomplete prompts.
A client timeout interrupted Astra after 120 saved calls. Collection resumed with six concurrent calls, down from seven.
A transport timeout without a final answer can retry once. Failed attempts with no usage record have unknown costs.

## Reproduce

Use Python 3.13.5 and the pinned requirements. Run `python3 verify.py` for offline replay.
Read the [client setup notes](frontier.md#reproduction) before collecting new data.
The hosted commands consume plan quota. The local commands require the original weight digests.

```sh
python3 -m controlled.run astra --workers 6
python3 -m controlled.run fable --workers 8
OLLAMA_HOST=127.0.0.1:11443 OLLAMA_NUM_PARALLEL=4 OLLAMA_MAX_LOADED_MODELS=1 ollama serve
```

Keep the server running. Run the remaining commands in a second terminal.

```sh
python3 -m controlled.local
python3 -m controlled.report scratch/controlled --out scratch/scored
```

Use the following command to regenerate the tables, graphics and captions from the released answers.

```sh
python3 -m controlled.report results/controlled --out scratch/replay-controlled
```

The [data guide](data.md#controlled-comparison) describes the tables.
The logs store the client versions and model options. A new model behind the same alias can change the answers.
