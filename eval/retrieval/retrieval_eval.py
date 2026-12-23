"""Evaluate ranked retrieval results against eval/retrieval_ground_truth.json."""

import argparse
import json
from pathlib import Path


DEFAULT_GROUND_TRUTH = Path(__file__).with_name("retrieval_ground_truth.json")


def chunk_key(chunk):
    if not isinstance(chunk, dict) or not isinstance(chunk.get("source"), str):
        raise ValueError("Each chunk must have a string 'source' and integer 'chunk_id'.")
    chunk_id = chunk.get("chunk_id")
    if isinstance(chunk_id, bool) or not isinstance(chunk_id, int):
        raise ValueError("Each chunk must have a string 'source' and integer 'chunk_id'.")
    return chunk["source"], chunk_id


def load_json(path):
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read valid JSON from {path}: {error}") from error


def evaluate(ground_truth, predictions, k):
    if not isinstance(ground_truth, dict) or not isinstance(predictions, dict):
        raise ValueError("Ground truth and predictions must be JSON objects.")
    queries = ground_truth.get("queries")
    results = predictions.get("results")
    if not isinstance(queries, list) or not isinstance(results, list):
        raise ValueError("Ground truth must contain 'queries' and predictions must contain 'results' lists.")

    expected_ids = set()
    for query in queries:
        query_id = query.get("query_id") if isinstance(query, dict) else None
        if not isinstance(query_id, str) or query_id in expected_ids:
            raise ValueError("Ground-truth query IDs must be unique strings.")
        expected_ids.add(query_id)
        if not isinstance(query.get("query"), str) or not query["query"].strip():
            raise ValueError(f"Query {query_id} must have a non-empty 'query'.")
        relevant = query.get("relevant_chunks")
        if not isinstance(relevant, list) or not relevant:
            raise ValueError(f"Query {query_id} must have at least one relevant chunk.")
        for chunk in relevant:
            chunk_key(chunk)

    prediction_map = {}
    for result in results:
        query_id = result.get("query_id") if isinstance(result, dict) else None
        if not isinstance(query_id, str) or query_id not in expected_ids:
            raise ValueError(f"Unknown or invalid prediction query_id: {query_id!r}.")
        if query_id in prediction_map:
            raise ValueError(f"Duplicate predictions for query_id {query_id}.")
        retrieved = result.get("retrieved_chunks")
        if not isinstance(retrieved, list):
            raise ValueError(f"Prediction {query_id} must have a 'retrieved_chunks' list.")
        ranked_chunks = [chunk_key(chunk) for chunk in retrieved]
        if len(ranked_chunks) != len(set(ranked_chunks)):
            raise ValueError(f"Prediction {query_id} contains duplicate chunks.")
        prediction_map[query_id] = ranked_chunks

    missing = expected_ids - prediction_map.keys()
    if missing:
        raise ValueError(f"Missing predictions for query IDs: {', '.join(sorted(missing))}.")

    totals = {"recall": 0.0, "precision": 0.0, "mrr": 0.0}
    per_query = []
    for query in queries:
        query_id = query["query_id"]
        relevant = {chunk_key(chunk) for chunk in query["relevant_chunks"]}
        ranked = prediction_map[query_id][:k]
        hits = sum(1 for item in ranked if item in relevant)
        reciprocal_rank = next(
            (1.0 / rank for rank, item in enumerate(ranked, start=1) if item in relevant),
            0.0,
        )
        metrics = {
            "recall": hits / len(relevant),
            "precision": hits / k,
            "mrr": reciprocal_rank,
        }
        per_query.append(
            {
                "query_id": query_id,
                "query": query["query"],
                "expected_chunks": query["relevant_chunks"],
                "retrieved_chunks": [
                    {"source": source, "chunk_id": chunk_id}
                    for source, chunk_id in ranked
                ],
                **metrics,
            }
        )
        for metric, score in metrics.items():
            totals[metric] += score

    count = len(queries)
    if not count:
        raise ValueError("Ground truth contains no queries.")
    return {
        "k": k,
        "query_count": count,
        "macro": {metric: score / count for metric, score in totals.items()},
        "per_query": per_query,
    }


def main():
    parser = argparse.ArgumentParser(description="Compute macro Recall@k, Precision@k, and MRR@k.")
    parser.add_argument("predictions", type=Path, help="JSON file containing ranked retrieval results.")
    parser.add_argument("--ground-truth", type=Path, default=DEFAULT_GROUND_TRUTH)
    parser.add_argument("-k", type=int, default=5, help="Ranking cutoff (default: 5).")
    args = parser.parse_args()
    if args.k < 1:
        parser.error("-k must be at least 1")

    try:
        report = evaluate(load_json(args.ground_truth), load_json(args.predictions), args.k)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
