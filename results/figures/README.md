# Mosaic Eval · Charts and X drafts

[Download all 16 PNGs and captions](https://github.com/marco-trotta1/mosaic-eval/releases/download/v0.4.0/mosaic-figures-v0.4.0.zip) · [Exchange study](https://github.com/marco-trotta1/mosaic-eval/blob/v0.4.0/results/exchange/report.md)

Use charts 1 through 5 for the earlier study. Charts 6 through 12 cover the new revision tasks. Chart 13 uses scripted workers. Chart 14 shows a recorded failure. Chart 15 tests a separate solver. Chart 16 shows both pilot estimates.
The two studies use different tasks and different Qwen models. Do not pool them.
Point estimates use matched cases. The charts show pointwise 95% intervals. Column colors identify the reference model.

## [01-coordination.png](01-coordination.png)

![Median request time versus live minus silent output, 16 seeds. Gain in points and 95% intervals. GPT-6.3 Astra +61.2 [53.4, 68.5]. Claude Fable 5.2 +62.8 [53.4, 71.9]. Llama 3.2 3B +3.9 [-0.5, 9.1]. Gemma 3 12B +8.3 [-1.0, 18.0]. Qwen3 14B +12.0 [4.9, 19.8].](01-coordination.png)

How much does sharing messages help? In the original Mosaic Eval, eight copies of GPT-6.3 Astra gained 61.2 percentage points over silence. Claude Fable 5.2 gained 62.8. The paired interval for their difference includes zero.

**Alt text** · Median request time versus live minus silent output, 16 seeds. Gain in points and 95% intervals. GPT-6.3 Astra +61.2 [53.4, 68.5]. Claude Fable 5.2 +62.8 [53.4, 71.9]. Llama 3.2 3B +3.9 [-0.5, 9.1]. Gemma 3 12B +8.3 [-1.0, 18.0]. Qwen3 14B +12.0 [4.9, 19.8].

## [02-models.png](02-models.png)

![Five-model table. Live scores at eight workers. GPT-6.3 Astra 90.6%, Claude Fable 5.2 90.4%, Llama 3.2 3B 23.4%, Gemma 3 12B 39.1%, Qwen3 14B 39.8%.](02-models.png)

Astra scored 348/384. Fable scored 347/384. Both teams translated every code and reached every unanimous decision. The entire difference came from allocating scarce booking slots.

**Alt text** · Five-model table. Live scores at eight workers. GPT-6.3 Astra 90.6%, Claude Fable 5.2 90.4%, Llama 3.2 3B 23.4%, Gemma 3 12B 39.1%, Qwen3 14B 39.8%.

## [03-scale.png](03-scale.png)

![Share of possible points by team size. Astra and Fable both start at 100% solo. They end at 90.6% and 90.4% with eight workers.](03-scale.png)

I tested one, two, four and eight workers on the same 16 seeds. More workers create more chances to earn points. This chart asks what fraction of those points the team actually earned.

**Alt text** · Share of possible points by team size. Astra and Fable both start at 100% solo. They end at 90.6% and 90.4% with eight workers.

## [04-tasks.png](04-tasks.png)

![Paired gains by game. Relay and Meet show positive means for all five models. Gemma and Qwen lose points in Book.](04-tasks.png)

The same model can benefit from communication in one task and lose ground in another. Qwen3 14B gained 40.6 points when translating a teammate’s code. It lost 29.7 when allocating slots.

**Alt text** · Paired gains by game. Relay and Meet show positive means for all five models. Gemma and Qwen lose points in Book.

## [05-cutoffs.png](05-cutoffs.png)

![Eight-worker gain at 0, 32, 128, 256, 512 and no cutoff in the earlier 16-seed study. The rule affects scoring after generation.](05-cutoffs.png)

I measured six cutoffs for reported reasoning tokens. The estimated ordering of Astra and Fable changes with the cutoff. All six paired intervals for their difference include zero.

**Alt text** · Eight-worker gain at 0, 32, 128, 256, 512 and no cutoff in the earlier 16-seed study. The rule affects scoring after generation.

## [06-exchange.png](06-exchange.png)

![Four-model comparison on the same 18 Exchange cases. Live efficiency percentages are GPT-6.3 Astra 93.6, Claude Fable 5.2 46.7, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1.](06-exchange.png)

One worker gets a correction. Can the team adjust? I ran 108 local cases and an 18-case GPT and Claude pilot. The cutoff excluded 32 of 72 live Claude actions. https://github.com/marco-trotta1/mosaic-eval/blob/v0.4.0/results/exchange/report.md

**Alt text** · Four-model comparison on the same 18 Exchange cases. Live efficiency percentages are GPT-6.3 Astra 93.6, Claude Fable 5.2 46.7, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1.

## [07-boards.png](07-boards.png)

![Efficiency by information condition on 18 cases. The gain from revealing proposed plans after the updated facts, in points, is GPT-6.3 Astra -6.4, Claude Fable 5.2 -18.7, Llama 3.2 3B -25.1, Qwen3.5 4B -0.6.](07-boards.png)

I tested peer values alone, peer plans too, and reversed peer plans. Each worker kept its own proposal. The cutoff withheld 32 of 72 live Claude actions.

**Alt text** · Efficiency by information condition on 18 cases. The gain from revealing proposed plans after the updated facts, in points, is GPT-6.3 Astra -6.4, Claude Fable 5.2 -18.7, Llama 3.2 3B -25.1, Qwen3.5 4B -0.6.

## [08-recovery.png](08-recovery.png)

![Percentages from first reports through final joint success. Correct switches by peers were GPT-6.3 Astra 100.0, Claude Fable 5.2 44.4, Llama 3.2 3B 0.0, Qwen3.5 4B 5.6.](08-recovery.png)

Can a message be correct and still fail? I checked whether agents reported the new values, recommended the right plan and switched the actions that needed to change. The 256-token reasoning limit withheld 32 of 72 Claude actions on the live board.

**Alt text** · Percentages from first reports through final joint success. Correct switches by peers were GPT-6.3 Astra 100.0, Claude Fable 5.2 44.4, Llama 3.2 3B 0.0, Qwen3.5 4B 5.6.

## [09-budget.png](09-budget.png)

![With the 256-token cutoff, live percentages are GPT-6.3 Astra 93.6, Claude Fable 5.2 46.7, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1. With all final choices admitted, GPT-6.3 Astra 93.6, Claude Fable 5.2 80.9, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1. Earlier withheld messages remain hidden.](09-budget.png)

On 18 cases, admitting all final actions moved Astra’s live score from 93.6% to 93.6% and Fable’s from 46.7% to 80.9%. Earlier messages stayed fixed. The scoring limit can affect the conclusion.

**Alt text** · With the 256-token cutoff, live percentages are GPT-6.3 Astra 93.6, Claude Fable 5.2 46.7, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1. With all final choices admitted, GPT-6.3 Astra 93.6, Claude Fable 5.2 80.9, Llama 3.2 3B 40.1, Qwen3.5 4B 53.1. Earlier withheld messages remain hidden.

## [10-local.png](10-local.png)

![Local efficiency over 108 paired cases. Live percentages are Llama 3.2 3B 38.9, Qwen3.5 4B 52.6. Live minus private gains, in points, are Llama 3.2 3B -13.5, Qwen3.5 4B -5.7.](10-local.png)

The full local test covers 108 conflicts. In every case one ledger changes and at least one teammate must also switch. I check the result against the exact maximum across all 16 possible plans.

**Alt text** · Local efficiency over 108 paired cases. Live percentages are Llama 3.2 3B 38.9, Qwen3.5 4B 52.6. Live minus private gains, in points, are Llama 3.2 3B -13.5, Qwen3.5 4B -5.7.

## [11-local-effects.png](11-local-effects.png)

![Live minus each comparison condition in points. The live advantage over the public rule is Llama 3.2 3B -44.0, Qwen3.5 4B -30.2.](11-local-effects.png)

A good team has to beat a simple rule that ignores all private amounts and keeps as many workers productive as possible. This chart compares live teams with that rule and four communication controls.

**Alt text** · Live minus each comparison condition in points. The live advantage over the public rule is Llama 3.2 3B -44.0, Qwen3.5 4B -30.2.

## [12-production.png](12-production.png)

![Earnings at one, two and four copies of each model on 18 cases. Four-worker means in points are GPT-6.3 Astra 22.6, Claude Fable 5.2 11.6, Llama 3.2 3B 9.6, Qwen3.5 4B 12.6.](12-production.png)

I measured production with one, two and four workers. Each copy had three calls. The cutoff excluded 32 of 72 Claude actions on the four-worker live board. https://github.com/marco-trotta1/mosaic-eval/blob/v0.4.0/results/exchange/report.md

**Alt text** · Earnings at one, two and four copies of each model on 18 cases. Four-worker means in points are GPT-6.3 Astra 22.6, Claude Fable 5.2 11.6, Llama 3.2 3B 9.6, Qwen3.5 4B 12.6.

## [13-calibration.png](13-calibration.png)

![Scripted checks across 108 cases. Ignoring peers earns 46.0%. Reading accurate values or following the revised plan earns 100%. Only the plan follower loses points when recommendations reverse.](13-calibration.png)

How do you test coordination separately from solo ability? I gave three scripted teams the same perfect solo skills. Two scored 100% live. When I reversed incoming plans, one stayed at 100% and the other fell to 35.9%.

**Alt text** · Scripted checks across 108 cases. Ignoring peers earns 46.0%. Reading accurate values or following the revised plan earns 100%. Only the plan follower loses points when recommendations reverse.

## [14-handoff.png](14-handoff.png)

![Astra on Freight 62002. Worker 1 reported a correction from 6 and 1 to 1 and 4, then proposed BBAB. Three other workers proposed ABAA. The final plan ABAB loses 9 points in a dock collision.](14-handoff.png)

Astra worker 1 proposed BBAB, then chose A. Two trucks took dock W. The team earned 6/15 with plans visible and 15/15 with peer values alone. https://github.com/marco-trotta1/mosaic-eval/blob/v0.4.0/results/exchange/cases/freight-62002.md

**Alt text** · Astra on Freight 62002. Worker 1 reported a correction from 6 and 1 to 1 and 4, then proposed BBAB. Three other workers proposed ABAA. The final plan ABAB loses 9 points in a dock collision.

## [15-dispatch.png](15-dispatch.png)

![Local models on 108 cases. Solver efficiency with the actual reports is Llama 3.2 3B 94.2, Qwen3.5 4B 90.2%. After rotating reports to other workers it is Llama 3.2 3B 83.1, Qwen3.5 4B 81.9%. The solver assumes workers comply.](15-dispatch.png)

Llama workers earned 38.9% of the maximum on 108 cases. A solver with only the public rules earned 82.9%. Give it Llama’s recorded reports and it earns 94.2%. This replay replaces the final decisions. It adds no model calls.

**Alt text** · Local models on 108 cases. Solver efficiency with the actual reports is Llama 3.2 3B 94.2, Qwen3.5 4B 90.2%. After rotating reports to other workers it is Llama 3.2 3B 83.1, Qwen3.5 4B 81.9%. The solver assumes workers comply.

## [16-pilot.png](16-pilot.png)

![Private efficiency versus live gain in percentage points. The 95% intervals are +8.9 to +36.7 for Astra and −23.5 to +3.8 for Fable. Fable’s rescored interval is +11.6 to +35.3. Llama and Qwen have negative mean gains.](16-pilot.png)

In 18 matched cases, sharing messages gained Astra 22.8 points. For Fable the estimate moved from −9.9 to +23.3 when I admitted all final decisions. The earlier messages stayed fixed. This pilot cannot rank the models.

**Alt text** · Private efficiency versus live gain in percentage points. The 95% intervals are +8.9 to +36.7 for Astra and −23.5 to +3.8 for Fable. Fable’s rescored interval is +11.6 to +35.3. Llama and Qwen have negative mean gains.
