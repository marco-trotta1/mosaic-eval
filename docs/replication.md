# Book · confirmation on new seeds

The pilot suggests that Gemma can execute a valid assignment even when its own proposals lead to collisions.
This follow-up uses the pilot to select one hypothesis. None of its 32 test seeds appear in the pilot.
Freeze this plan before the first follow-up call.

## Primary test

Run the same Gemma 3 12B weights on Book at eight workers, using seeds 92001 through 92032 inclusive.
Do not filter out rosters, errors, ties, or unusual outcomes.
Reuse the pilot's prompts, eligibility rules, decoding options, and lexicographic matching algorithm.
Make all 24 calls for each seed without application caching.

1. Collect one proposal per worker from its two eligible slots.
2. Ask each worker to make a final choice on the live board.
3. Ask each worker to make a final choice on the guided board.
4. Reverse the order of steps 2 and 3 on even seeds. Each request has a fresh context.

The primary effect is the mean guided score minus the mean live score in percentage points.
Use 10,000 paired bootstrap draws of whole seeds with generator seed 8102 for the 95% percentile interval.
Test the direction with a two-sided exact sign test across non-tied seeds at 0.05.
The null gives equal probability to either direction on each non-tied seed.
Report the win, tie, and loss counts. Call this a positive replication only if the mean is positive and the sign test rejects.
The sign test concerns the direction of differences. The interval describes the mean difference.

## Interpretation

A planner with all private cards supplies a valid allocation. The model sees proposals in both conditions.
The planner changes the information available to each worker. This experiment cannot isolate the effect of adding a manager.
The test covers new draws from one synthetic generator, one prompt, one model, and one team size.
It does not confirm the cross-model comparison or the other games.
