# Results by team size

Each estimate uses 16 seeds. Brackets show 95% paired bootstrap intervals.
The task average weights Relay, Meet, and Book equally. The largest possible output equals the team size.
Read the [protocol](../docs/protocol.md) for the controls and scoring rules.

## Team production

| Model | Copies | Units | Live % | Silent % | Guided % | Peer effect (pp) | Tokens per worker |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 1 | 0.48 [0.40, 0.58] | 47.9 [39.6, 58.3] | 47.9 [39.6, 58.3] | 43.8 [37.5, 52.1] | +0.0 [0.0, 0.0] | 212.8 [212.7, 213.0] |
| llama3.2:3b | 2 | 0.81 [0.71, 0.96] | 40.6 [35.4, 47.9] | 51.0 [41.7, 61.5] | 33.3 [26.0, 40.6] | -10.4 [-20.8, 0.0] | 212.9 [212.8, 213.0] |
| llama3.2:3b | 4 | 1.17 [0.88, 1.48] | 29.2 [21.9, 37.0] | 34.9 [26.0, 44.3] | 27.6 [20.3, 35.9] | -5.7 [-16.1, 4.7] | 212.9 [212.8, 213.0] |
| llama3.2:3b | 8 | 1.79 [1.23, 2.46] | 22.4 [15.4, 30.7] | 15.1 [11.5, 19.0] | 25.5 [19.0, 33.3] | +7.3 [-0.5, 16.7] | 213.1 [213.0, 213.2] |
| gemma3:12b | 1 | 0.52 [0.44, 0.60] | 52.1 [43.8, 60.4] | 52.1 [43.8, 60.4] | 52.1 [43.8, 60.4] | +0.0 [0.0, 0.0] | 187.3 [187.3, 187.3] |
| gemma3:12b | 2 | 1.02 [0.88, 1.17] | 51.0 [43.8, 58.3] | 54.2 [45.8, 63.5] | 53.1 [44.8, 61.5] | -3.1 [-9.4, 2.1] | 188.3 [188.3, 188.3] |
| gemma3:12b | 4 | 1.23 [0.85, 1.65] | 30.7 [21.4, 41.1] | 33.3 [24.0, 43.2] | 45.8 [38.5, 53.6] | -2.6 [-10.9, 7.3] | 190.3 [190.3, 190.3] |
| gemma3:12b | 8 | 1.73 [1.12, 2.40] | 21.6 [14.1, 29.9] | 13.5 [10.4, 16.7] | 43.2 [35.9, 51.3] | +8.1 [0.8, 15.9] | 194.3 [194.3, 194.3] |
| qwen3:14b | 1 | 0.35 [0.27, 0.44] | 35.4 [27.1, 43.8] | 35.4 [27.1, 43.8] | 31.2 [20.8, 41.7] | +0.0 [0.0, 0.0] | 194.4 [194.3, 194.6] |
| qwen3:14b | 2 | 0.60 [0.50, 0.71] | 30.2 [25.0, 35.4] | 33.3 [28.1, 37.5] | 35.4 [29.2, 43.8] | -3.1 [-6.2, 0.0] | 194.6 [194.5, 194.8] |
| qwen3:14b | 4 | 1.08 [0.88, 1.29] | 27.1 [21.9, 32.3] | 27.6 [22.9, 32.3] | 39.6 [33.3, 47.4] | -0.5 [-3.1, 2.1] | 195.1 [195.0, 195.3] |
| qwen3:14b | 8 | 1.46 [1.15, 1.79] | 18.2 [14.3, 22.4] | 16.9 [13.8, 20.1] | 35.4 [32.3, 38.5] | +1.3 [-1.0, 3.9] | 195.6 [195.4, 195.8] |

## Change in the peer effect

Each entry gives the change in percentage points per doubling from two to eight copies.
A positive sign means that the live advantage over silence grew.

| Model | All games | Relay | Meet | Book |
| --- | ---: | ---: | ---: | ---: |
| llama3.2:3b | +8.9 [1.0, 17.3] | +7.4 [2.7, 13.7] | +21.9 [3.1, 40.6] | -2.7 [-8.2, 2.0] |
| gemma3:12b | +5.6 [1.0, 10.4] | +2.0 [-5.5, 9.4] | +12.5 [3.1, 25.0] | +2.3 [-3.5, 9.8] |
| qwen3:14b | +2.2 [0.7, 3.9] | +0.8 [-2.0, 3.5] | +0.0 [0.0, 0.0] | +5.9 [1.6, 11.3] |

## Do the models differ?

Subtract the second model's eight-copy peer effect from the first in each seed.
These exploratory bootstrap intervals use a Bonferroni adjustment across all model pairs for 95% family coverage.
Intervals that include zero do not resolve the order. Small samples can limit coverage.

| First model | Second model | Gap (pp) | Adjusted interval (pp) |
| --- | --- | ---: | ---: |
| llama3.2:3b | gemma3:12b | -0.8 | [-10.9, 9.6] |
| llama3.2:3b | qwen3:14b | +6.0 | [-3.1, 17.4] |
| gemma3:12b | qwen3:14b | +6.8 | [-2.9, 17.2] |

## Eight copies by game

The independent rule solves the local card and acts as if it were alone. It takes the first eligible slot in Book.
Each game also has a verified full-information solution worth 100%.

| Game | Model | Live % | Silent % | Guided % | Peer effect (pp) |
| --- | --- | ---: | ---: | ---: | ---: |
| Relay | llama3.2:3b | 14.8 [9.4, 20.3] | 9.4 [4.7, 14.1] | 10.2 [6.2, 14.1] | +5.5 [-0.8, 11.7] |
| Relay | gemma3:12b | 10.2 [5.5, 15.6] | 9.4 [4.7, 14.8] | 10.9 [7.0, 14.8] | +0.8 [-5.5, 7.0] |
| Relay | qwen3:14b | 13.3 [5.5, 21.9] | 11.7 [7.0, 16.4] | 11.7 [4.7, 19.5] | +1.6 [-3.9, 7.0] |
| Relay | Independent rule | | 12.5 [7.0, 18.0] | | |
| Meet | llama3.2:3b | 25.0 [6.2, 50.0] | 0.0 [0.0, 0.0] | 18.8 [0.0, 37.5] | +25.0 [6.2, 50.0] |
| Meet | gemma3:12b | 25.0 [6.2, 50.0] | 0.0 [0.0, 0.0] | 31.2 [12.5, 56.2] | +25.0 [6.2, 50.0] |
| Meet | qwen3:14b | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | +0.0 [0.0, 0.0] |
| Meet | Independent rule | | 31.2 [12.5, 56.2] | | |
| Book | llama3.2:3b | 27.3 [18.8, 35.2] | 35.9 [26.6, 46.9] | 47.7 [39.1, 56.2] | -8.6 [-21.1, 3.1] |
| Book | gemma3:12b | 29.7 [20.3, 39.8] | 31.2 [21.9, 40.6] | 87.5 [79.7, 93.8] | -1.6 [-8.6, 6.2] |
| Book | qwen3:14b | 41.4 [30.5, 51.6] | 39.1 [28.9, 48.4] | 94.5 [89.8, 98.5] | +2.3 [-1.6, 6.2] |
| Book | Independent rule | | 36.7 [26.6, 46.9] | | |

## Where errors enter

The first two columns measure private reports before communication. Meet counts individual choices before the unanimity rule.
Book counts workers with invalid actions separately from workers who collide in eligible slots.
Each count uses 128 workers per game in the live eight-copy condition.

| Model | Relay report % | Meet report % | Meet individual % | Book invalid | Book collisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 4.7 [1.6, 7.8] | 10.9 [7.0, 14.8] | 32.8 [13.3, 54.7] | 41 | 52 |
| gemma3:12b | 72.7 [67.2, 78.1] | 79.7 [75.0, 83.6] | 39.1 [18.8, 60.9] | 0 | 90 |
| qwen3:14b | 98.4 [96.1, 100.0] | 39.1 [32.0, 46.1] | 16.4 [6.2, 28.9] | 4 | 71 |

### First-round letter counts

Each row counts the eight private reports per seed. The reference row counts the correct reports.
A narrow range of letters can expose an error before coordination starts.

| Game | Source | A | B | C | D | E | F | G | H | ? |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Relay | Reference | 14 | 16 | 15 | 19 | 10 | 15 | 15 | 24 | 0 |
| Relay | llama3.2:3b | 44 | 32 | 0 | 0 | 52 | 0 | 0 | 0 | 0 |
| Relay | gemma3:12b | 5 | 8 | 9 | 20 | 9 | 24 | 17 | 36 | 0 |
| Relay | qwen3:14b | 15 | 16 | 15 | 19 | 9 | 15 | 16 | 23 | 0 |
| Meet | Reference | 16 | 21 | 13 | 12 | 21 | 13 | 17 | 15 | 0 |
| Meet | llama3.2:3b | 0 | 9 | 0 | 43 | 65 | 11 | 0 | 0 | 0 |
| Meet | gemma3:12b | 22 | 13 | 11 | 16 | 14 | 13 | 20 | 19 | 0 |
| Meet | qwen3:14b | 2 | 33 | 34 | 17 | 1 | 5 | 25 | 11 | 0 |

## Physical requests

The runner caches identical prompts. These totals count each request once across all conditions.
Latency includes loading time. The local API cost excludes hardware and electricity.

| Model | Calls | Invalid replies | Input tokens | Output tokens | p50 / p95 ms | Total s | API USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| llama3.2:3b | 2,406 | 0 | 298,729 | 8,800 | 175 / 201 | 412.9 | 0 |
| gemma3:12b | 2,355 | 0 | 269,435 | 9,420 | 915 / 1214 | 2157.2 | 0 |
| qwen3:14b | 2,176 | 0 | 248,820 | 7,509 | 561 / 669 | 1214.8 | 0 |
