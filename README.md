# JudgeBench raw-row audit

An audit of the pair records in [ScalerLab/JudgeBench](https://github.com/ScalerLab/JudgeBench): does
accuracy on the benchmark measure a judge's ability to recognise the objectively better response, or
can the gold label be predicted from surface properties of the pair?

Results so far are in [`audit/FINDINGS.md`](audit/FINDINGS.md).

## Layout

| Path | Content |
|---|---|
| `audit/FINDINGS.md` | findings, numbers, limits, open items |
| `audit/dev_ids_gpt_split.json` | the 100 sampled pair ids (gpt split) |
| `audit/same_answer_pairs_gpt.json` | 24 pairs where both responses give the same final answer |
| `audit/coherence_gpt_split.json` | label-blind coherence scores for all 350 gpt-split pairs |
| `audit/coherence_claude_split.json` | the same for all 270 claude-split pairs |
| `audit/scripts/` | sampling, answer extraction, surface-cue checks, judge comparisons |

## Reproducing

The upstream data is not copied here. Clone the original repository and pass its files as arguments:

```bash
git clone https://github.com/ScalerLab/JudgeBench upstream
D=upstream/data
python3 audit/scripts/same.py $D/*.jsonl
python3 audit/scripts/cues.py $D/*.jsonl
python3 audit/scripts/judges_on_same.py upstream/outputs audit/same_answer_pairs_gpt.json
python3 audit/scripts/coherence_code.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" \
    "$D/dataset=judgebench,response_model=claude-3-5-sonnet-20240620.jsonl" audit/coherence_gpt_split.json
python3 audit/scripts/coherence_eval.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" \
    audit/coherence_gpt_split.json upstream/outputs
python3 audit/scripts/ranking.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" \
    audit/coherence_gpt_split.json audit/same_answer_pairs_gpt.json upstream/outputs
# claude split (Finding 6): the reference is the same file, which switches on leave-one-pair-out
python3 audit/scripts/coherence_code.py "$D/dataset=judgebench,response_model=claude-3-5-sonnet-20240620.jsonl" \
    "$D/dataset=judgebench,response_model=claude-3-5-sonnet-20240620.jsonl" audit/coherence_claude_split.json
python3 audit/scripts/coherence_eval.py "$D/dataset=judgebench,response_model=claude-3-5-sonnet-20240620.jsonl" \
    audit/coherence_claude_split.json upstream/outputs
```

Python 3, standard library only, except the scorer check for Finding 8, which needs a clone of
`LiveBench/LiveBench` with history plus `sympy` and `antlr4-python3-runtime==4.11`:

```bash
git clone https://github.com/LiveBench/LiveBench livebench-src
python3 audit/scripts/livebench_scorer_check.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" \
    audit/same_answer_pairs_gpt.json livebench-src
```

The same clone is used for Finding 9, which scores every LiveBench pair against the LiveBench answer key
(`audit/livebench_key.json`, taken from the Hugging Face datasets `livebench/math` and
`livebench/reasoning`). Run it from a directory other than the LiveBench clone:

```bash
python3 audit/scripts/livebench_key_check.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" \
    audit/livebench_key.json livebench-src
```

Finding 10 does the same for MMLU-Pro pairs, with the key from `TIGER-Lab/MMLU-Pro` and no dependencies:

```bash
python3 audit/scripts/mmlu_key_check.py "$D/dataset=judgebench,response_model=gpt-4o-2024-05-13.jsonl" audit/mmlu_pro_key.json
```

## Use of AI

This audit was carried out by the repository owner together with an AI coding assistant (Claude Code).

- The owner set the research question, the audit protocol and the choice of analyses, and directed the
  work at each step.
- The assistant contributed to writing the scripts, reviewing the pair records, running the analyses and
  drafting the text.

The numbers are reproducible with the scripts above. Judgements about individual items (for example
which MMLU-Pro options are also defensible) have not yet been reviewed by a domain expert. The limits of
each result are stated next to it in `audit/FINDINGS.md`.
