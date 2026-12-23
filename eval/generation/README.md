# Generation evaluation

The generation benchmark reuses the 20 multi-chunk retrieval questions and
their retrieved top-5 chunks. `generation_ground_truth.json` provides reference
answers; generated answers and context IDs are saved in
`generation_predictions.json`.

Run from the repository root with `OPENAI_MODEL` and the API settings configured
in `.env`:

```powershell
python eval\generation\run_generation_eval.py
python eval\generation\generation_eval.py eval\generation\generation_predictions.json --report eval\generation\generation_eval_report.md
```

If answers already exist without judge scores, run
`python eval\generation\run_generation_eval.py --judge-existing` before the
evaluator command.

The runner generates each answer from the saved top-5 retrieved chunks, then
uses the configured `OPENAI_MODEL` as an LLM judge. The report lists each
question's reference and generated answer, context, judge scores, and rationale
first, followed by overall averages.

Faithfulness, answer relevancy, and answer correctness are scores from 0 to 1
(higher is better). Hallucination rate is the fraction of factual claims judged
unsupported or contradicted by context (lower is better). The report also
includes normalized exact match, token-level F1, and expected-chunk context
recall. These automated and lexical measures are approximate; review answers
for factual quality.
