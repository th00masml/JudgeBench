**Title:** 31 LiveBench pairs in the gpt-4o split where both responses are correct

In `data/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl`, 31 of the 154 pairs from
`livebench-math` and `livebench-reasoning` contain two correct responses, yet are labelled `A>B` or
`B>A`. The claude-3-5-sonnet split has no such pair (85 of 85 are one correct, one incorrect).

**How to reproduce**

1. Take `ground_truth` from the Hugging Face datasets `livebench/math` and `livebench/reasoning` and match
   it to JudgeBench questions by question text. All 195 distinct LiveBench questions in the two splits match.
2. Score both responses of each pair with the LiveBench scorer for its task
   (`mathcontest_process_results`, `aime_process_results`, `amps_hard_process_results`,
   `zebra_puzzle_process_results`, `spatial_process_results`, `web_of_lies_process_results`).
   Script and key: `audit/scripts/livebench_key_check.py` and `audit/livebench_key.json` in
   https://github.com/th00masml/JudgeBench. The result is the same with the scorer code at LiveBench
   commits `135ef7c`, `ed36110` and `e84e548`.

| Split | Pairs | winner 1, loser 0 | both 1 | both 0 |
|---|---|---|---|---|
| gpt-4o | 154 | 119 | 30 | 5 |
| claude-3-5-sonnet | 85 | 85 | 0 | 0 |

**Pair ids (first 8 characters), both responses scored correct**

math competitions: 757ab337, 5d50e41f, 2c723771, 70e2b4e6, a42d3d72, db445e7f, d7fa35b0, 2862a52e, f3d9764d, bfaf6335, fdc57db0, 9d94bfdf, f1c7c73d, 14b93463
AMPS_Hard: 82a6f9e6, 30756abc, 5c614de5, dca9614e
zebra puzzle: 295046df, 67bcb178, a1259c5f, 6dcc9ad7, 5c0d0e45, 562ccbaa, a243b087
spatial: ef208923, cdc80d94, 6486c18c, 7a2a5167, 4a3d7d7a

Plus `a0f77206` (math competitions): both responses end with boxed 144, the value of the keyed option D,
without the letter string, so the scorer gives both 0.

Examples: in `82a6f9e6` both responses end with `\boxed{264.5}` and the key is `\frac{529}{2}`; in
`757ab337` both answer C and differ only in `CCCCC` vs `CCCCCC`; in `dca9614e` the loser writes `19.2`
where the key has `\frac{96}{5}`.

**Notes**

- The same check on MMLU-Pro pairs with the `TIGER-Lab/MMLU-Pro` key finds one such pair in the gpt-4o
  split, `70bf4c34` (both answer C, the key is C, `CCCCC` vs `CCCC`), and none in the claude split.
- In every case it is the response labelled as worse that turns out correct. No pair has the label reversed.
- Four further pairs (`1a7444f1`, `8f578704`, `e49c100d`, `d9d2249e`) are valid but their winner is
  rejected by the LiveBench scorer on format, so the grading used for JudgeBench was not this scorer.
- Removing the 31 pairs does not change the ranking of the 33 judge outputs in `outputs/`
  (Spearman 1.00), so the effect is on the pairs, not on the published ordering.

Could you say how correctness was assigned for the gpt-4o responses, and whether it differed from the
claude split?
