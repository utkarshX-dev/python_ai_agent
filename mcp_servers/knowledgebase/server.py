import json
import math
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastmcp import FastMCP
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def configured_path(variable: str, default: str) -> Path:
    path = Path(os.getenv(variable) or default).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


KB_FOLDER = configured_path("KB_FOLDER", "knowledge_base")
VECTOR_STORE_PATH = configured_path(
    "VECTOR_STORE_PATH",
    "code_snippets/vector_store.json",
)

mcp = FastMCP("Knowledge Base Search Server")
_chunks_cache: list[dict[str, Any]] | None = None


def get_embedding(text: str) -> list[float]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("EMBEDDING_MODEL")
    if not api_key or not model:
        raise RuntimeError(
            "Set OPENAI_API_KEY and EMBEDDING_MODEL in the .env file "
            "to search the knowledge base."
        )

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv("OPENAI_BASE_URL") or None,
    )
    response = client.embeddings.create(model=model, input=text)
    return response.data[0].embedding


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("Embedding dimensions do not match.")

    dot_product = math.fsum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(math.fsum(value * value for value in left))
    right_norm = math.sqrt(math.fsum(value * value for value in right))
    if not left_norm or not right_norm:
        return 0.0

    return dot_product / (left_norm * right_norm)


def build_chunks() -> list[dict[str, Any]]:
    if not KB_FOLDER.is_dir():
        raise FileNotFoundError(f"Knowledge-base folder not found: {KB_FOLDER}")

    chunks = []
    for document_path in sorted(KB_FOLDER.glob("*.txt")):
        content = document_path.read_text(encoding="utf-8")
        chunk_id = 0
        for part in content.split("\n\n"):
            text = part.strip()
            if text:
                chunks.append({
                    "source": document_path.name,
                    "text": text,
                    "chunk_id": chunk_id,
                    "vector": get_embedding(text),
                })
                chunk_id += 1

    if not chunks:
        raise ValueError(f"No text documents found in {KB_FOLDER}")

    VECTOR_STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    VECTOR_STORE_PATH.write_text(
        json.dumps(chunks),
        encoding="utf-8",
    )
    return chunks


def load_chunks() -> list[dict[str, Any]]:
    global _chunks_cache

    if _chunks_cache is not None:
        return _chunks_cache

    if not VECTOR_STORE_PATH.is_file() or VECTOR_STORE_PATH.stat().st_size == 0:
        _chunks_cache = build_chunks()
        return _chunks_cache

    try:
        chunks = json.loads(VECTOR_STORE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Vector store contains invalid JSON: {VECTOR_STORE_PATH}"
        ) from error

    if not isinstance(chunks, list):
        raise ValueError("Vector store must contain a JSON array of chunks.")
    if not chunks:
        _chunks_cache = build_chunks()
        return _chunks_cache
    if any(
        not isinstance(chunk, dict)
        or not {"source", "text", "chunk_id", "vector"} <= chunk.keys()
        for chunk in chunks
    ):
        raise ValueError("Vector store contains a chunk with missing fields.")

    _chunks_cache = chunks
    return _chunks_cache


@mcp.tool()
def search_knowledge_base(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    """Search company documents and return the most relevant passages.

    Args:
        query: Company-related question or search phrase.
        top_k: Number of matching passages to return.
    """
    if not query.strip():
        raise ValueError("The search query cannot be empty.")
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    query_vector = get_embedding(query)
    matches = []
    for chunk in load_chunks():
        matches.append({
            "source": chunk["source"],
            "text": chunk["text"],
            "score": cosine_similarity(query_vector, chunk["vector"]),
            "size": len(chunk["text"]),
            "chunk_id": chunk["chunk_id"],
        })

    matches.sort(key=lambda result: result["score"], reverse=True)
    return matches[:top_k]


if __name__ == "__main__":
    mcp.run(show_banner=False)
