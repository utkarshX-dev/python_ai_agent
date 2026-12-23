"""Generate answers for the generation benchmark using saved retrieval results."""

import argparse
import json
import math
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


ROOT = Path(__file__).resolve().parents[2]
GENERATION_DIR = Path(__file__).resolve().parent
RETRIEVAL_PREDICTIONS = ROOT / "eval" / "retrieval" / "retrieval_predictions.json"
DEFAULT_OUTPUT = GENERATION_DIR / "generation_predictions.json"
SYSTEM_PROMPT = (
    "Answer using only the supplied knowledge-base context. Do not invent or "
    "infer unsupported company facts. If the context does not answer a part, "
    "say that the information is unavailable. Be concise but include all "
    "relevant facts, and cite the source filename when useful."
)
QUALITY_METRICS = (
    "faithfulness",
    "answer_relevancy",
    "answer_correctness",
    "hallucination_rate",
)


def load_json(path):
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read valid JSON from {path}: {error}") from error


def load_chunks():
    configured_folder = os.getenv("KB_FOLDER")
    folder = Path(configured_folder) if configured_folder else ROOT / "knowledge_base"
    if not folder.is_absolute():
        folder = ROOT / folder
    if not folder.is_dir():
        raise ValueError(f"Knowledge-base directory does not exist: {folder}")

    chunks = {}
    for path in sorted(folder.glob("*.txt")):
        chunk_id = 0
        for part in path.read_text(encoding="utf-8").split("\n\n"):
            text = part.strip()
            if text:
                chunks[(path.name, chunk_id)] = text
                chunk_id += 1
    if not chunks:
        raise ValueError(f"No text chunks found in knowledge-base directory: {folder}")
    return chunks


def judge_answer(client, model, query, reference_answer, context, answer):
    instructions = (
        "You are a strict evaluator of a knowledge-grounded assistant. Score "
        "each metric from 0 to 1. Faithfulness is the proportion of factual "
        "claims supported by the supplied context. Answer relevancy measures "
        "whether the response directly and completely addresses the question. "
        "Answer correctness measures factual agreement with the reference "
        "answer and context, allowing paraphrases. Hallucination rate is the "
        "proportion of factual claims unsupported or contradicted by context "
        "(0 is no hallucination; lower is better). Do not penalize style or "
        "wording. Return only JSON with numeric scores under 'scores' for "
        f"{', '.join(QUALITY_METRICS)} and a concise string 'rationale'."
    )
    evaluation_input = {
        "question": query,
        "reference_answer": reference_answer,
        "retrieved_context": context,
        "generated_answer": answer,
    }
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": json.dumps(evaluation_input)},
        ],
    )
    content = response.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("The judge model returned an empty evaluation.")
    try:
        judgment = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(f"The judge returned invalid JSON: {error}") from error

    scores = judgment.get("scores") if isinstance(judgment, dict) else None
    rationale = judgment.get("rationale") if isinstance(judgment, dict) else None
    if not isinstance(scores, dict):
        raise ValueError("The judge response must include a 'scores' object.")
    for metric in QUALITY_METRICS:
        score = scores.get(metric)
        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not math.isfinite(score)
            or score < 0
            or score > 1
        ):
            raise ValueError(f"The judge returned an invalid {metric} score.")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("The judge response must include a non-empty rationale.")
    return scores, rationale.strip()


def main():
    parser = argparse.ArgumentParser(
        description="Generate answers for the saved multi-chunk retrieval benchmark."
    )
    parser.add_argument(
        "--ground-truth",
        type=Path,
        default=GENERATION_DIR / "generation_ground_truth.json",
    )
    parser.add_argument(
        "--retrieval-predictions",
        type=Path,
        default=RETRIEVAL_PREDICTIONS,
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--judge-existing",
        action="store_true",
        help="Add judge scores to existing answers without generating them again.",
    )
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    model = os.getenv("OPENAI_MODEL")
    if not model:
        parser.error("OPENAI_MODEL must be set in the environment or repository .env.")

    ground_truth = load_json(args.ground_truth)
    retrieval = load_json(args.retrieval_predictions)
    retrieval_map = {}
    for result in retrieval.get("results", []):
        query_id = result.get("query_id")
        if not isinstance(query_id, str) or query_id in retrieval_map:
            parser.error("Retrieval predictions contain invalid or duplicate query IDs.")
        retrieval_map[query_id] = result.get("retrieved_chunks")

    existing_map = {}
    if args.judge_existing:
        existing = load_json(args.output)
        for result in existing.get("results", []):
            query_id = result.get("query_id")
            if not isinstance(query_id, str) or query_id in existing_map:
                parser.error("Existing predictions contain invalid or duplicate query IDs.")
            existing_map[query_id] = result

    chunks = load_chunks()
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )
    results = []
    for query in ground_truth.get("queries", []):
        query_id = query.get("query_id")
        existing_result = None
        if args.judge_existing:
            existing_result = existing_map.get(query_id)
            if not isinstance(existing_result, dict):
                parser.error(f"Missing existing answer for query {query_id!r}.")
            retrieved = existing_result.get("context_chunks")
        else:
            retrieved = retrieval_map.get(query_id)
        if not isinstance(retrieved, list):
            source = "existing answer" if args.judge_existing else "retrieval"
            parser.error(f"Missing context for query {query_id!r} in {source} predictions.")
        context_parts = []
        context_keys = []
        for chunk in retrieved:
            if not isinstance(chunk, dict):
                parser.error(f"Invalid retrieved chunk for query {query_id!r}.")
            key = (chunk.get("source"), chunk.get("chunk_id"))
            text = chunks.get(key)
            if text is None:
                parser.error(f"Retrieved chunk is absent from the knowledge base: {key}.")
            context_keys.append({"source": key[0], "chunk_id": key[1]})
            context_parts.append(f"[Source: {key[0]} | chunk {key[1]}]\n{text}")

        context = "\n\n".join(context_parts)
        if existing_result:
            answer = existing_result.get("answer")
        else:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": (
                            f"Question:\n{query['query']}\n\n"
                            f"Retrieved context:\n\n{context}"
                        ),
                    },
                ],
            )
            answer = response.choices[0].message.content
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError(f"Model returned an empty answer for query {query_id}.")
        quality_scores, rationale = judge_answer(
            client,
            model,
            query["query"],
            query["reference_answer"],
            context,
            answer,
        )
        results.append(
            {
                "query_id": query_id,
                "answer": answer.strip(),
                "context_chunks": context_keys,
                "quality_scores": quality_scores,
                "judge_rationale": rationale,
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps({"model": model, "results": results}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(results)} answers; saved predictions to {args.output}.")


if __name__ == "__main__":
    main()
