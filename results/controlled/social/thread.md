# Mosaic Eval · Eight graphics for X

[Results and raw answers](https://github.com/marco-trotta1/mosaic-eval/tree/v0.3.0/results/controlled) · [Code](https://github.com/marco-trotta1/mosaic-eval)

Use each PNG with the draft below it. The second paragraph supplies the image description.

## 1 · [01-peer-effect.png](01-peer-effect.png)

![Live minus silent, in points with 95% bootstrap intervals. GPT-6.3 Astra +61.2 [53.4, 68.5]. Claude Fable 5.2 +62.8 [53.4, 71.9]. Llama 3.2 3B +3.9 [-0.5, 9.1]. Gemma 3 12B +8.3 [-1.0, 18.0]. Qwen3 14B +12.0 [4.9, 19.8].](01-peer-effect.png)

GPT-6.3 Astra scored 348/384. Claude Fable 5.2 scored 347/384. How much came from sharing information? I ran five models on 16 paired seeds. With eight workers, sharing helped Astra by 61.2 percentage points and Fable by 62.8.

**Alt text** · Live minus silent, in points with 95% bootstrap intervals. GPT-6.3 Astra +61.2 [53.4, 68.5]. Claude Fable 5.2 +62.8 [53.4, 71.9]. Llama 3.2 3B +3.9 [-0.5, 9.1]. Gemma 3 12B +8.3 [-1.0, 18.0]. Qwen3 14B +12.0 [4.9, 19.8].

## 2 · [02-boards.png](02-boards.png)

![Eight workers, 384 units per board. Silent, live and guided percentages. GPT-6.3 Astra 29.4, 90.6, 100.0. Claude Fable 5.2 27.6, 90.4, 100.0. Llama 3.2 3B 19.5, 23.4, 33.3. Gemma 3 12B 30.7, 39.1, 52.9. Qwen3 14B 27.9, 39.8, 58.9.](02-boards.png)

A model can show a big gain because its team struggles in silence. So I gave each team the same private cards three times. Workers saw their own message, all peer messages, or a correct board.

**Alt text** · Eight workers, 384 units per board. Silent, live and guided percentages. GPT-6.3 Astra 29.4, 90.6, 100.0. Claude Fable 5.2 27.6, 90.4, 100.0. Llama 3.2 3B 19.5, 23.4, 33.3. Gemma 3 12B 30.7, 39.1, 52.9. Qwen3 14B 27.9, 39.8, 58.9.

## 3 · [03-games.png](03-games.png)

![Live minus silent output in percentage points for Relay, Meet and Book. GPT-6.3 Astra +86.7, +68.8, +28.1. Claude Fable 5.2 +88.3, +68.8, +31.2. Llama 3.2 3B +2.3, +6.2, +3.1. Gemma 3 12B +21.9, +25.0, −21.9. Qwen3 14B +40.6, +25.0, −29.7.](03-games.png)

Qwen’s gain from sharing was +40.6 points in Relay, where workers translate a teammate’s code. In Book, workers compete for slots. Qwen’s change was −29.7 points. A single average hides that difference.

**Alt text** · Live minus silent output in percentage points for Relay, Meet and Book. GPT-6.3 Astra +86.7, +68.8, +28.1. Claude Fable 5.2 +88.3, +68.8, +31.2. Llama 3.2 3B +2.3, +6.2, +3.1. Gemma 3 12B +21.9, +25.0, −21.9. Qwen3 14B +40.6, +25.0, −29.7.

## 4 · [04-book.png](04-book.png)

![Book, seed 1103. The live choices E B E C A C G H score 4. The guided choices H B C G A E D F score 8.](04-book.png)

Here is one Fable team on Book. Two workers choosing the same slot both lose credit. The team earned 4/8 with its own proposals and 8/8 with a supplied plan on the same cards.

**Alt text** · Book, seed 1103. The live choices E B E C A C G H score 4. The guided choices H B C G A E D F score 8.

## 5 · [05-team-size.png](05-team-size.png)

![Mean live output percentages at one, two, four and eight workers. GPT-6.3 Astra 100.0, 100.0, 99.0, 90.6. Claude Fable 5.2 100.0, 100.0, 96.9, 90.4. Llama 3.2 3B 45.8, 43.8, 35.9, 23.4. Gemma 3 12B 79.2, 56.2, 60.4, 39.1. Qwen3 14B 81.2, 70.8, 63.0, 39.8.](05-team-size.png)

Adding workers changes the task. A solo worker in Meet only has to honor one veto. Eight workers must honor everyone’s vetoes and choose the same site. These curves track the fraction of available points earned.

**Alt text** · Mean live output percentages at one, two, four and eight workers. GPT-6.3 Astra 100.0, 100.0, 99.0, 90.6. Claude Fable 5.2 100.0, 100.0, 96.9, 90.4. Llama 3.2 3B 45.8, 43.8, 35.9, 23.4. Gemma 3 12B 79.2, 56.2, 60.4, 39.1. Qwen3 14B 81.2, 70.8, 63.0, 39.8.

## 6 · [06-budget.png](06-budget.png)

![Eight-worker live percentages at 0, 32, 128, 256, 512 and no cutoff. GPT-6.3 Astra 61.2, 90.6, 90.6, 90.6, 90.6, 90.6. Claude Fable 5.2 76.0, 76.0, 89.6, 90.4, 90.1, 90.1.](06-budget.png)

Both hosted clients used low reasoning effort. I withheld messages and actions above 256 reported reasoning tokens. I also checked five other cutoffs. The clients report usage after generation, so compute can still differ.

**Alt text** · Eight-worker live percentages at 0, 32, 128, 256, 512 and no cutoff. GPT-6.3 Astra 61.2, 90.6, 90.6, 90.6, 90.6, 90.6. Claude Fable 5.2 76.0, 76.0, 89.6, 90.4, 90.1, 90.1.

## 7 · [07-format.png](07-format.png)

![Eight workers on the first four seeds. Strict, first-line and fresh JSON live units out of 96. GPT-6.3 Astra 83, 83, 88. Claude Fable 5.2 57, 82, 81.](07-format.png)

The four-seed pilot taught me to check the parser. Reading the first line shrank a 26-unit gap to one on the same replies. The new run uses the same one-field JSON schema for all five models.

**Alt text** · Eight workers on the first four seeds. Strict, first-line and fresh JSON live units out of 96. GPT-6.3 Astra 83, 83, 88. Claude Fable 5.2 57, 82, 81.

## 8 · [08-seeds.png](08-seeds.png)

![Astra minus Fable on the peer effect. Each bar represents one of 16 seeds. The mean is −1.6 points with a paired 95% interval from -6.2 to 2.9.](08-seeds.png)

Astra gained more from sharing on 7 seeds. Fable gained more on 8. They tied on 1. The mean gap was −1.6 pp. The 95% interval runs from -6.25 to 2.86. Prompts, answers, tables and code are public. https://github.com/marco-trotta1/mosaic-eval/tree/v0.3.0/results/controlled

**Alt text** · Astra minus Fable on the peer effect. Each bar represents one of 16 seeds. The mean is −1.6 points with a paired 95% interval from -6.2 to 2.9.
