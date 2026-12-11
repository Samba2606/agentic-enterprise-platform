from functools import lru_cache

from rank_bm25 import BM25Okapi

from src.config import POLICY_PATH, TOP_K

RRF_K = 60


def _split_sections(text: str) -> list[str]:
    blocks = [block.strip() for block in text.split("\n\n") if block.strip()]

    chunks = []
    current = []

    for block in blocks:
        if block.startswith("## ") and current:
            chunks.append("\n\n".join(current))
            current = [block]
        else:
            current.append(block)

    if current:
        chunks.append("\n\n".join(current))

    return chunks


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


@lru_cache(maxsize=1)
def _build_index():
    text = POLICY_PATH.read_text(encoding="utf-8")
    chunks = _split_sections(text)

    tokenized_chunks = [_tokenize(chunk) for chunk in chunks]

    bm25 = BM25Okapi(tokenized_chunks)

    return chunks, bm25


def search_policy(
    query: str,
    top_k: int = TOP_K,
) -> list[dict]:

    if not query.strip():
        return []

    chunks, bm25 = _build_index()

    if not chunks:
        return []

    bm25_scores = bm25.get_scores(_tokenize(query))

    bm25_order = bm25_scores.argsort()[::-1]

    results = []

    for rank, index in enumerate(bm25_order, start=1):
        score = 1 / (RRF_K + rank)

        results.append(
            {
                "text": chunks[index],
                "score": round(float(score), 4),
                "bm25_score": round(float(bm25_scores[index]), 4),
                "vector_score": 0.0,
            }
        )

    return results[:top_k]
