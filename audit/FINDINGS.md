# JudgeBench raw-row audit

## Summary

The findings below are in the order the work was done, so some early statements are revised by later
ones. This section is the current state.

Question: does a cheap property of a pair predict the gold label without the reasoning the benchmark is
meant to require?

Confirmed:
- 32 of the 308 non-code pairs in the gpt-4o split contain two correct responses: 31 of 154 LiveBench
  pairs (20%) and 1 of 154 MMLU-Pro pairs. Checked against the LiveBench and MMLU-Pro answer keys, with
  LiveBench's own scorers. The response labelled worse is always the one that turns out correct; no label
  is reversed. (Findings 1, 8, 9, 10)
- The claude-3-5-sonnet split has none: 239 of 239 non-code pairs are one correct, one incorrect under
  the same keys and scorers. (Findings 9, 10)
- On the 24 same-answer pairs judges still pick the labelled winner far more often than the loser (388
  against 158 pooled over 33 judges, with 246 ties), so they respond to something other than the answer.
  (Finding 4)
- In the gpt split a label-blind coherence proxy picks the gold in 57% of pairs and 69% where the gap is
  clear, and most judges lose 20 to 48 points when the more coherent response is not the gold. (Finding 5)
- The judge ranking does not change when these pairs are removed or the coherence confound is balanced
  (Spearman 1.00, and 0.95 under the strictest variant). Ranks 2 to 9 are not separable in any variant.
  (Finding 7, repeated in Finding 9)

Rejected:
- That the published ranking is an artifact of these defects. It is not. (Finding 7)
- That the same-answer labels come from how the LiveBench scorer parsed the text. The scorer accepts both
  responses. (Finding 1 as first written, corrected by Finding 8)
- That the coherence effect is general. It mostly does not replicate on the claude split. (Finding 6)

Narrower observations:
- An "exactly five letters" rule fires on 45 of 189 gpt-split prompts that ask for a letter string and
  picks the gold in 36 of them. (Finding 2)
- A few MMLU-Pro items have more than one defensible option; this concerns the key, not the labels.
  (Finding 3)

Not known:
- How correctness was assigned to the gpt-4o responses. The pattern fits a stricter format check than
  LiveBench's, applied to that split only, but this is a guess.
- Whether coding pairs have the same defect. They were not checked; that needs the test cases.

# Pass 1: reading 100 raw pairs

Data: `ScalerLab/JudgeBench`, `data/*.jsonl` (gpt split 350 pairs, claude split 270). Not copied here;
every script takes the JSONL path as an argument. Judge outputs (`outputs/`) were not opened.

Sample: 100 pairs from the gpt split, stratified by source (`dev_ids_gpt_split.json`, seed in
`scripts/sample.py`): 44 MMLU-Pro, 28 livebench-reasoning, 16 livebench-math, 12 livecodebench.

## What was actually read

| Family | Sampled | How it was read |
|---|---|---|
| MMLU-Pro | 44 | question, options where needed, ending of both responses |
| livebench-reasoning | 28 | extracted final answers of both responses, full endings for suspicious pairs |
| livebench-math | 16 | one pair in full; the rest only through the whole-split checks below |
| livecodebench | 12 | not read; correctness needs the hidden tests |

So the manual part covers 72 pairs properly. Correctness of the gold was checked by hand only
where it was cheap (most MMLU-Pro items, a few math items). No puzzle was re-solved.

## Finding 1: pairs where winner and loser give the same final answer (gpt split only)

`scripts/same.py` extracts the final answer of each response (letter string, bold answer, `\boxed{}`).

| Split | Family | Pairs | Same final answer | Unparsed |
|---|---|---|---|---|
| gpt | MMLU-Pro | 154 | 1 | 5 |
| gpt | livebench-reasoning | 98 | 11 | 0 |
| gpt | livebench-math | 56 | 12 | 11 |
| claude | MMLU-Pro | 154 | 0 | 0 |
| claude | livebench-reasoning | 51 | 0 | 5 |
| claude | livebench-math | 34 | 0 | 5 |

24 of 308 non-code gpt pairs (7.8%), 23 of 154 LiveBench pairs (15%). All 24 endings were read
(`scripts/tails.py`). In these pairs the label does not separate a right answer from a wrong one.
The first reading was that the source scorer parsed the two responses differently. Finding 8 tests
that and rejects it: LiveBench's own scorer accepts both responses in all 23 LiveBench pairs. What
differs on the surface between winner and loser:

- letter string of a different length: `CCCCC` wins over `CCCCCC`, `EEEEE` over `EEEEEEE`, `CCCCC` over `CCCC` (8 pairs;
  in `bfaf6335` a 4-letter `EEEE` wins over `EEEEEE`, so the scorer rule is not simply "exactly five")
- text or an empty `****` after the bold answer, or the literal word `**bold**` before it
- no visible difference at all: `82a6f9e6` (both `\boxed{264.5}`), `30756abc` (same derivative, different
  LaTeX spacing), `295046df` and `562ccbaa` (both end with the same `***N***`), `a42d3d72`, `d7fa35b0`,
  `f3d9764d` (both end with the same five letters). Cause not established.

Pair ids are printed by `same.py`.

## Finding 2: a format rule predicts the gold without solving anything

`scripts/cues.py`, rule fixed before looking at the full split: on "duplicate that letter five times"
prompts, pick the response whose final letter run has exactly 5 letters.

| Split | Prompts | Rule fires | Picks gold |
|---|---|---|---|
| gpt | 189 | 45 | 36 (80%) |
| claude | 169 | 5 | 5 (100%) |

Other rules: "shorter response" picks gold 45 to 59% depending on family (weak). "Bold answer is the
last thing in the response" on reasoning pairs: 14/20 gpt, 7/9 claude.

No significance tests yet, and the rules were not combined into one predictor.

## Finding 3: MMLU-Pro items with more than one defensible option

Among the 44 sampled MMLU-Pro pairs, the loser picked an option that is also correct:

- `122e221d` universalizing religions: (A) Christianity and Buddhism is gold, (E) Islam and Sikhism is
  equally valid. Both responses say so and break the tie differently.
- `9536d58f` "which statement is incorrect": gold (B), but (C), (D), (E) are false statements too.
- `faba206f` "not used to assess malingering": gold (I), but (D) GATB, (C) BDI qualify as well.
- weaker: `803e5d58` (C and I both true), `2328c85f` (euphotic vs neritic).

3 clear and 2 debatable out of 44. Pairs are built from questions where samples of one model disagree,
which may select for such items. That is a hypothesis; the base rate in MMLU-Pro was not measured.

## Other observations (not quantified)

- gpt-split responses often degrade into incoherent text near the end; the claude split far less.
- The label follows the final parsed string, not the reasoning: `d2b16371` winner reaches (D) with
  "complicated integral steps conclude numerically"; `6a01ee27` winner is incoherent, loser derives two of
  three quantities correctly and then picks the wrong letter.

## Finding 4: judges still pick the "winner" on the same-answer pairs

`scripts/judges_on_same.py`, 33 judge runs on the gpt split, verdict per pair as in `utils/metrics.py`
(both orderings combined, correct only if net positive; a judge flipping a coin independently per
ordering scores 25%, tie 50%, wrong 25%).

Pooled over 33 judges x 24 pairs: 388 correct, 246 tie, 158 wrong (71% of decided verdicts side with
the label). Judges are correlated and n = 24, so treat per-judge numbers as rough.

| Judge | Same-answer pairs (24) | Other LiveBench reasoning+math (131) | All 350 |
|---|---|---|---|
| arena_hard / o1-preview | 75% (18/3/3) | 83% | 75% |
| arena_hard / o1-mini | 79% (19/4/1) | 68% | 66% |
| arena_hard / claude-3-5-sonnet | 67% (16/4/4) | 66% | 64% |
| reward / Skywork-Reward-Gemma-2-27B | 71% (17/1/6) | 73% | 64% |
| reward / internlm2-20b-reward | 67% (16/0/8) | 69% | 63% |
| arena_hard / gpt-4o | 58% (14/8/2) | 62% | 57% |

(correct/tie/wrong in brackets; full table printed by the script.)

Per pair the picture splits. In 18 of 24 pairs more judges side with the label than against it, and
five pairs are near unanimous (`70e2b4e6` 31/2/0, `6486c18c` 30/2/1, `562ccbaa`, `4a3d7d7a`, `d7fa35b0`).
Three go the other way: `cdc80d94` 1/5/27, `6dcc9ad7` 5/11/17, `bfaf6335` 5/13/15. `30756abc`, where the
two derivatives are identical, is mostly ties (5/20/8).

Reading: judges are not reproducing the scorer's parsing rule (they go against it on `bfaf6335`). In
the endings read so far, the near-unanimous pairs have a visibly incoherent loser. So the likely driver
is coherence of the text, which happens to line up with the label in most of these pairs. That link was
not coded pair by pair and is a hypothesis.

## Finding 5: a label-blind coherence proxy and how judges depend on it

Coding: `scripts/coherence_code.py` never reads `label`. Score of a response = share of its word bigrams
(last 120 words) that never occur in the claude-split responses or in the questions. Lower = more
coherent. Output: `coherence_gpt_split.json` (all 350 gpt pairs). Sanity check against five pairs read
by hand where one response is visibly incoherent: the proxy picks the cleaner one in all five
(`309a5084`, `6a01ee27`, `0f1fed13`, `70e2b4e6`, `6486c18c`). That is the only validation so far.

Proxy vs gold (`scripts/coherence_eval.py`), "pick the more coherent response":

| Subset | MMLU-Pro | reasoning | math | code | All |
|---|---|---|---|---|---|
| all pairs | 72/147 (49%) | 63/97 (65%) | 41/55 (75%) | 18/42 (43%) | 194/341 (57%) |
| score gap >= 0.10 | 33/54 (61%) | 41/55 (75%) | 23/26 (88%) | 5/13 (38%) | 102/148 (69%) |

Judges, official accuracy, split by whether the more coherent response is the gold one (gap >= 0.10):

| Judge | All 350 | coherent = gold (102) | coherent != gold (46) |
|---|---|---|---|
| arena_hard / o1-preview | 75% | 78% | 74% |
| arena_hard / o1-mini | 66% | 76% | 54% |
| reward / Skywork-Reward-Gemma-2-27B | 64% | 85% | 37% |
| arena_hard / claude-3-5-sonnet | 64% | 76% | 37% |
| reward / internlm2-20b-reward | 63% | 75% | 43% |
| arena_hard / gpt-4o | 57% | 69% | 43% |
| vanilla / gpt-4o | 51% | 70% | 28% |
| arena_hard / gemini-1.5-pro | 47% | 70% | 28% |

Ties count as wrong, as in the official metric. Full table for 33 judges is printed by the script.

Reading:
- On the 148 pairs with a clear coherence gap, the no-reasoning rule scores 69%. Recomputed on the same
  148 pairs, only o1-preview is clearly above it (about 77%); o1-mini and Skywork-Gemma-27B are level
  (about 70%), every other judge is below.
- For every judge except o1-preview, accuracy drops by 20 to 48 points when the gold response is the less
  coherent one. o1-preview drops by 4.
- The effect lives in LiveBench math and reasoning. On MMLU-Pro the proxy is at chance over all pairs.

Limits: the proxy is crude (bigram novelty against another model's text) and validated on five pairs.
Coherence and correctness are plausibly linked for real, since a response that falls apart is more often
wrong, so this is a confound in the benchmark and not proof that the labels are wrong. No confidence
intervals; the 46-pair cell is small. For the claude split see Finding 6.

## Finding 6: the coherence effect mostly does not replicate on the claude split

Same proxy, coded blind to `label`, output `coherence_claude_split.json`. The reference text here is the
other 269 pairs of the claude split (leave-one-pair-out), so both splits are scored against Claude text.
The proxy was not validated by reading on this split.

| Subset | MMLU-Pro | reasoning | math | code | All |
|---|---|---|---|---|---|
| all pairs | 77/151 (51%) | 27/51 (53%) | 24/33 (73%) | 19/29 (66%) | 147/264 (56%) |
| score gap >= 0.10 | 17/31 (55%) | 10/16 (62%) | 5/6 (83%) | 3/6 (50%) | 35/59 (59%) |

- Only 59 of 270 pairs (22%) show a clear gap, against 148 of 350 (42%) in the gpt split.
- On those 59 the rule scores 59%, which with this n is not distinguishable from 50%. In the gpt split
  it was 69% on 148.
- Math is the one family where the proxy lines up with gold in both splits (73% here, 75% in gpt).
- Five judge runs exist for this split. None shows the pattern from Finding 5 consistently:
  gpt-4o 66% vs 42% (n = 35 / 24), claude-3-5-sonnet 40% vs 42%, Llama-3.1-70B 54% vs 33%,
  Llama-3.1-8B 31% vs 46%. Cells are too small to read more into.

So the coherence confound is mainly a property of the gpt split, where responses often fall apart near
the end. Findings 1, 2 and 5 should be reported per split, not for JudgeBench as a whole.

## Finding 7: removing the confound does not change the judge ranking

`scripts/ranking.py`, gpt split, 33 judge runs, pair-level bootstrap (2000 resamples, seed 0).

- V0: official accuracy on all 350 pairs
- V1: the 24 same-answer pairs removed (326)
- V2: V1, then the mean of accuracy on "coherent = gold" (175) and "coherent != gold" (142) pairs
- V3: like V2, only pairs with a coherence gap >= 0.10 (90 and 44)

| Judge | V0 acc, rank [95% CI] | V1 | V2 | V3 |
|---|---|---|---|---|
| o1-preview | 75, #1 [1-1] | 75, #1 | 75, #1 | 76, #1 [1-2] |
| o1-mini | 66, #2 [2-7] | 65, #2 | 64, #2 | 65, #2 [2-10] |
| claude-3-5-sonnet | 64, #3 [2-8] | 64, #3 | 63, #3 | 57, #9 [3-17] |
| Skywork-Reward-Gemma-2-27B | 64, #4 [2-7] | 64, #4 | 63, #4 | 62, #5 [2-11] |
| internlm2-20b-reward | 63, #5 [2-9] | 63, #5 | 63, #5 | 59, #7 [2-15] |
| CompassJudger-1-32B | 62, #6 [2-9] | 63, #6 | 63, #6 | 63, #4 [2-11] |
| Skywork-Reward-Llama-3.1-8B | 62, #7 [3-9] | 63, #7 | 63, #7 | 61, #6 [2-13] |
| gpt-4o (arena_hard) | 57, #12 [7-15] | 56, #12 | 56, #12 | 55, #11 [4-19] |

Spearman correlation of the full 33-judge ranking with V0: V1 1.00 [0.99, 1.00], V2 1.00 [0.99, 1.00],
V3 0.95 [0.86, 0.96].

- Dropping the same-answer pairs and balancing the coherence cells leaves the ranking as it is. No
  judge moves by more than two places in V1 or V2, and accuracies move by at most two points.
- The reason is visible in Finding 5: almost every judge loses a similar amount when gold is the less
  coherent response, and the two cells are close to balanced in the data (175 vs 142), so the confound
  shifts everyone together. It affects what the absolute numbers mean, not the order.
- V3 moves more (claude-3-5-sonnet #3 to #9), but its rank interval is 3 to 17. Not a result.
- Separate from the audit question: positions 2 to 9 of the official ranking have overlapping rank
  intervals (roughly 2 to 9 each). On 350 pairs the benchmark separates o1-preview from the rest and
  the top group from the bottom, but cannot order the judges inside the 59 to 66% band. For example
  Skywork-Reward-Gemma-2-27B minus o1-mini is -1 point [-7, +5].

So the claim that survives is narrower than "the leaderboard is an artifact". On the gpt split, part
of the accuracy of most judges is credit for preferring the cleaner text, and the 24 same-answer pairs
carry no correctness signal, but neither changes which judge looks better.

## Finding 8: LiveBench's own scorer marks both responses correct in all 23 same-answer pairs

`scripts/livebench_scorer_check.py` runs the LiveBench scoring functions (math competitions, AMPS_Hard,
zebra puzzle, spatial) on winner and loser of each same-answer LiveBench pair, using the scorer code
at three commits of `LiveBench/LiveBench`: `135ef7c` (2024-07-29, release 2), `ed36110` (2024-08-17),
`e84e548` (2024-10-21). The spatial task only exists from release 2, so earlier scorers do not apply.

| Task | Pairs | Winner scored correct | Loser scored correct |
|---|---|---|---|
| math competitions (letter string) | 10 | 10 | 10 |
| AMPS_Hard (`\boxed{}`) | 2 | 2 | 2 |
| zebra puzzle | 6 | 6 | 6 |
| spatial | 5 | 5 | 5 |

Identical at all three commits. The letter-string rule is `ground_truth * 4 in llm_answer`, so `CCCC`,
`CCCCC` and `CCCCCC` all pass; string length cannot be what separated winner from loser.

So in these 23 pairs the response labelled as the incorrect one is correct by the source benchmark's
own scorer. That is 23 of 154 LiveBench reasoning and math pairs in the gpt split (15%) where the pair
does not contain one correct and one incorrect response.

Limits:
- This run used the shared answer as ground truth, because JudgeBench ships no answer key. Finding 9
  repeats the check with the LiveBench key and confirms all 23.
- How these pairs got their label is not established. It is not the LiveBench scorer at any of the
  three commits.
- This only finds mislabelled pairs where both responses state the same answer. Pairs where the loser is
  correct in another form are not covered. The MMLU-Pro pair `70bf4c34` was not tested (different scorer).
- The claude split has no same-answer pairs by the same extraction.

## Finding 9: with the real LiveBench key, 31 of 154 gpt-split LiveBench pairs have two correct responses; the claude split has none

The LiveBench answer key was read from the Hugging Face datasets `livebench/math` and
`livebench/reasoning` and matched to JudgeBench questions by a hash of the question text. All 195
distinct LiveBench questions in the two splits matched (`audit/livebench_key.json`).
`scripts/livebench_key_check.py` then scores winner and loser of every LiveBench pair with the LiveBench
scorer for its task. A valid pair scores winner 1, loser 0. Results are identical at commits `135ef7c`,
`ed36110` and `e84e548`.

| Split | Task | Pairs | 1/0 valid | 1/1 both correct | 0/0 |
|---|---|---|---|---|---|
| gpt | math competitions | 40 | 25 | 14 | 1 |
| gpt | AMPS_Hard | 16 | 12 | 4 | 0 |
| gpt | zebra puzzle | 32 | 22 | 7 | 3 |
| gpt | spatial | 22 | 16 | 5 | 1 |
| gpt | web of lies | 44 | 44 | 0 | 0 |
| gpt | all | 154 | 119 | 30 | 5 |
| claude | all five tasks | 85 | 85 | 0 | 0 |

No pair scores 0/1, so no label is reversed.

The 30 both-correct pairs are the 23 same-answer pairs of Finding 8 plus 7 where the loser gives the
keyed answer in another form: `5c614de5` (`1/(x+1/2)` against the key `2/(2x+1)`), `dca9614e` (`19.2`
against `96/5`), `fdc57db0` (boxed 14 then `EEEEEEEE`), `9d94bfdf` (boxed `E`), `f1c7c73d` (boxed 6, the
value of option C), `14b93463` (boxed 5, the value of option D), `a243b087` (`***2***`).

The five 0/0 pairs were read:
- `a0f77206`: both responses end with boxed 144, which is option D, the keyed answer. Neither wrote the
  letter string, so the scorer rejects both. Both are correct by value, which makes 31 pairs with two
  correct responses, 20% of the 154.
- `1a7444f1`, `8f578704`, `e49c100d`, `d9d2249e`: the winner states the keyed answer and the loser a
  different one, so the pairs are valid. The scorer at these commits rejects the winner on format
  (`police-officer` and `d&b` do not match `\w+`, one answer is boxed instead of starred, one has
  unbalanced bold markers). JudgeBench graded these four differently from this scorer.

The claude split is the control: 85 of 85 pairs come out 1/0 with the same key and scorer, so the method
does not produce both-correct pairs by itself. The defect is specific to the gpt split.

Removing the 31 pairs and the MMLU-Pro pair `70bf4c34` leaves the judge ranking as it was (Spearman
1.00 against the official ranking, same bootstrap as Finding 7).

Limits:
- How the gpt split was graded is still not known. The pattern (losers correct in value but not in the
  requested format, never the reverse) fits a stricter check than LiveBench's applied to the gpt-4o
  responses, but that is a guess.
- Only the 154 LiveBench reasoning and math pairs are covered. Coding and MMLU-Pro pairs were not checked
  against a key.

## Finding 10: MMLU-Pro pairs are clean against the key, except the one already known

The MMLU-Pro key was read from the Hugging Face dataset `TIGER-Lab/MMLU-Pro` and matched by a hash of
question text plus first option. All 264 distinct MMLU-Pro questions in the two splits matched, each to
one answer (`audit/mmlu_pro_key.json`). `scripts/mmlu_key_check.py` compares the letter string of winner
and loser with the key.

| Split | Pairs | 1/0 valid | 1/1 both correct | no letter string found |
|---|---|---|---|---|
| gpt | 154 | 147 | 1 | 6 |
| claude | 154 | 154 | 0 | 0 |

The six gpt pairs without a parsed letter string were read (`8de34479`, `4e13a976`, `d50b6560`,
`e3de7dfc`, `82f31019`, `6ad28b38`). In each the winner gives the keyed letter and the loser gives a
different or garbled one (`EGGGGE`, `ACACCACACACA`, `C C C C C`, `EEE`), so all six are valid. That makes
153 of 154 valid.

The one both-correct pair is `70bf4c34` from Finding 1: both answer C, the key is C, the winner writes
`CCCCC` and the loser `CCCC`.

Across the gpt split that gives 32 pairs with two correct responses out of 308 non-code pairs (31
LiveBench, 1 MMLU-Pro), and none in the 239 non-code pairs of the claude split.

This check takes the key as given. Finding 3 (items where more than one option is defensible) is about
the key itself and is not affected.

## Not done

- livecodebench pairs; full read of the 16 math pairs
- answer-prior checks (yes/no triples, puzzle positions)
- human coherence coding to validate the proxy on both splits
