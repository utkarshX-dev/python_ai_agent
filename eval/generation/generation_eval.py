"""Evaluate grounded answer outputs against generation references."""

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path


DEFAULT_GROUND_TRUTH = Path(__file__).with_name("generation_ground_truth.json")


def load_json(path):
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read valid JSON from {path}: {error}") from error


def chunk_key(chunk):
    if not isinstance(chunk, dict) or not isinstance(chunk.get("source"), str):
        raise ValueError("Each chunk must have a string 'source' and integer 'chunk_id'.")
    chunk_id = chunk.get("chunk_id")
    if isinstance(chunk_id, bool) or not isinstance(chunk_id, int):
        raise ValueError("Each chunk must have a string 'source' and integer 'chunk_id'.")
    return chunk["source"], chunk_id


def normalize_answer(answer):
    answer = answer.lower()
    answer = re.sub(r"[^\w\s]", " ", answer)
    answer = re.sub(r"\b(a|an|the)\b", " ", answer)
    return " ".join(answer.split())


def answer_scores(reference, generated):
    reference_normalized = normalize_answer(reference)
    generated_normalized = normalize_answer(generated)
    reference_tokens = reference_normalized.split()
    generated_tokens = generated_normalized.split()
    overlap = sum((Counter(reference_tokens) & Counter(generated_tokens)).values())
    precision = overlap / len(generated_tokens) if generated_tokens else 0.0
    recall = overlap / len(reference_tokens) if reference_tokens else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return {
        "exact_match": float(reference_normalized == generated_normalized),
        "token_f1": f1,
    }


def evaluate(ground_truth, predictions):
    if not isinstance(ground_truth, dict) or not isinstance(predictions, dict):
        raise ValueError("Ground truth and predictions must be JSON objects.")
    queries = ground_truth.get("queries")
    results = predictions.get("results")
    if not isinstance(queries, list) or not isinstance(results, list):
        raise ValueError("Ground truth and predictions must contain query/result lists.")

    expected_ids = set()
    for query in queries:
        query_id = query.get("query_id") if isinstance(query, dict) else None
        if not isinstance(query_id, str) or query_id in expected_ids:
            raise ValueError("Ground-truth query IDs must be unique strings.")
        expected_ids.add(query_id)
        if not isinstance(query.get("query"), str) or not query["query"].strip():
            raise ValueError(f"Query {query_id} must have a non-empty 'query'.")
        if not isinstance(query.get("reference_answer"), str) or not query["reference_answer"].strip():
            raise ValueError(f"Query {query_id} must have a non-empty 'reference_answer'.")
        relevant = query.get("relevant_chunks")
        if not isinstance(relevant, list) or not relevant:
            raise ValueError(f"Query {query_id} must have at least one relevant chunk.")
        for chunk in relevant:
            chunk_key(chunk)

    prediction_map = {}
    quality_metrics = (
        "faithfulness",
        "answer_relevancy",
        "answer_correctness",
        "hallucination_rate",
    )
    for result in results:
        query_id = result.get("query_id") if isinstance(result, dict) else None
        if not isinstance(query_id, str) or query_id not in expected_ids:
            raise ValueError(f"Unknown or invalid prediction query_id: {query_id!r}.")
        if query_id in prediction_map:
            raise ValueError(f"Duplicate predictions for query_id {query_id}.")
        answer = result.get("answer")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(f"Prediction {query_id} must have a non-empty 'answer'.")
        context_chunks = result.get("context_chunks")
        if not isinstance(context_chunks, list):
            raise ValueError(f"Prediction {query_id} must have a 'context_chunks' list.")
        retrieved = [chunk_key(chunk) for chunk in context_chunks]
        if len(retrieved) != len(set(retrieved)):
            raise ValueError(f"Prediction {query_id} contains duplicate context chunks.")
        quality_scores = result.get("quality_scores")
        if not isinstance(quality_scores, dict):
            raise ValueError(f"Prediction {query_id} must have 'quality_scores'.")
        for metric in quality_metrics:
            score = quality_scores.get(metric)
            if (
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not math.isfinite(score)
                or score < 0
                or score > 1
            ):
                raise ValueError(
                    f"Prediction {query_id} must have a {metric} score between 0 and 1."
                )
        rationale = result.get("judge_rationale")
        if not isinstance(rationale, str) or not rationale.strip():
            raise ValueError(f"Prediction {query_id} must have a non-empty 'judge_rationale'.")
        prediction_map[query_id] = (answer, retrieved, quality_scores, rationale)

    missing = expected_ids - prediction_map.keys()
    if missing:
        raise ValueError(f"Missing predictions for query IDs: {', '.join(sorted(missing))}.")

    per_query = []
    totals = {
        "exact_match": 0.0,
        "token_f1": 0.0,
        "context_recall": 0.0,
        **{metric: 0.0 for metric in quality_metrics},
    }
    for query in queries:
        query_id = query["query_id"]
        answer, retrieved, quality_scores, rationale = prediction_map[query_id]
        expected_chunks = [chunk_key(chunk) for chunk in query["relevant_chunks"]]
        expected_set = set(expected_chunks)
        context_hits = sum(chunk in expected_set for chunk in retrieved)
        scores = answer_scores(query["reference_answer"], answer)
        scores["context_recall"] = context_hits / len(expected_set)
        scores.update(
            {metric: quality_scores[metric] for metric in quality_metrics}
        )
        item = {
            "query_id": query_id,
            "query": query["query"],
            "reference_answer": query["reference_answer"],
            "generated_answer": answer,
            "expected_chunks": [
                {"source": source, "chunk_id": chunk_id}
                for source, chunk_id in expected_chunks
            ],
            "retrieved_chunks": [
                {"source": source, "chunk_id": chunk_id}
                for source, chunk_id in retrieved
            ],
            "judge_rationale": rationale,
            **scores,
        }
        per_query.append(item)
        for metric, score in scores.items():
            totals[metric] += score

    if not queries:
        raise ValueError("Ground truth contains no queries.")
    count = len(queries)
    return {
        "query_count": count,
        "macro": {metric: score / count for metric, score in totals.items()},
        "per_query": per_query,
    }


def write_markdown_report(report, path):
    macro = report["macro"]
    lines = [
        "# Generation Evaluation Report",
        "",
        f"- Queries: **{report['query_count']}**",
        "- Answer metrics: normalized exact match and token-level F1 against reference answers.",
        "- Context metric: expected-chunk recall in the context passed to answer generation.",
        "- Judge metrics are model-as-judge scores from 0 to 1; hallucination rate is lower-is-better.",
        "- Note: automated and lexical metrics are approximate; review answers for factual quality.",
        "",
        "## Question-wise results",
        "",
    ]
    for item in report["per_query"]:
        expected = ", ".join(
            f"`{chunk['source']}#{chunk['chunk_id']}`"
            for chunk in item["expected_chunks"]
        )
        retrieved = ", ".join(
            f"`{chunk['source']}#{chunk['chunk_id']}`"
            for chunk in item["retrieved_chunks"]
        )
        lines.extend(
            [
                f"### {item['query_id']}",
                "",
                f"- **Query:** {item['query']}",
                f"- **Reference answer:** {item['reference_answer']}",
                f"- **Generated answer:** {item['generated_answer']}",
                f"- **Expected chunks:** {expected}",
                f"- **Retrieved context chunks:** {retrieved}",
                f"- **Faithfulness / relevancy / correctness / hallucination:** {item['faithfulness']:.0%} / {item['answer_relevancy']:.0%} / {item['answer_correctness']:.0%} / {item['hallucination_rate']:.0%}",
                f"- **Judge rationale:** {item['judge_rationale']}",
                (
                    "- **Exact match / token F1 / context recall:** "
                    f"{item['exact_match']:.0%} / {item['token_f1']:.0%} / "
                    f"{item['context_recall']:.0%}"
                ),
                "",
            ]
        )
    lines.extend(
        [
            "## Overall averages",
            "",
            f"- Exact match: **{macro['exact_match']:.2%}**",
            f"- Mean token F1: **{macro['token_f1']:.2%}**",
            f"- Mean context recall: **{macro['context_recall']:.2%}**",
            f"- Faithfulness: **{macro['faithfulness']:.2%}**",
            f"- Answer relevancy: **{macro['answer_relevancy']:.2%}**",
            f"- Answer correctness: **{macro['answer_correctness']:.2%}**",
            f"- Hallucination rate (lower is better): **{macro['hallucination_rate']:.2%}**",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate generated answers against reference answers."
    )
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--ground-truth", type=Path, default=DEFAULT_GROUND_TRUTH)
    parser.add_argument(
        "--report",
        type=Path,
        help="Optional Markdown report path.",
    )
    args = parser.parse_args()

    try:
        report = evaluate(load_json(args.ground_truth), load_json(args.predictions))
        if args.report:
            write_markdown_report(report, args.report)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
