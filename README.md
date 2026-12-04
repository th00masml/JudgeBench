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
```

Python 3, standard library only.

## Use of AI

This work was produced with an AI coding assistant (Claude Code) directed by the repository owner.

- **Written by the AI:** all scripts in `audit/scripts/`, the sampling, and the text of `audit/FINDINGS.md`
  and this README.
- **Read by the AI, not by a person:** the pair records. Where the findings say pairs were "read" or
  "checked by hand", that reading was done by the AI assistant. No human annotator has coded the pairs.
- **Decided by the owner:** the research question, the audit protocol, and which analyses to run.
- **Not independently verified:** the numbers are reproducible with the scripts above, but the judgements
  about individual items (for example which MMLU-Pro options are also defensible) have not been reviewed
  by a domain expert.

The limits of each result are stated next to it in `audit/FINDINGS.md`.
