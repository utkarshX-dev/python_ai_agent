# Retrieval evaluation

This folder contains a 20-query multi-chunk benchmark, saved top-5 retrieval
results, the evaluator, and its report. Chunk identities use both `source` and
`chunk_id`.

Run the evaluator from the repository root:

```powershell
python eval\retrieval\retrieval_eval.py eval\retrieval\retrieval_predictions.json -k 5
```
