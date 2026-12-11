
from functools import lru_cache

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import POLICY_PATH, TOP_K


MODEL_NAME = "all-MiniLM-L6-v2"
RERANKER_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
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

    bm25 = BM25Okapi([_tokenize(chunk) for chunk in chunks])

    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(
        chunks,
        normalize_embeddings=True
    )

    reranker = CrossEncoder(RERANKER_NAME)

    return chunks, bm25, model, embeddings, reranker


def search_policy(query: str, top_k: int = TOP_K) -> list[dict]:
    chunks, bm25, model, embeddings, reranker = _build_index()

    if not query.strip() or not chunks:
        return []

    # 1. BM25 keyword retrieval
    bm25_scores = bm25.get_scores(_tokenize(query))
    bm25_order = np.argsort(bm25_scores)[::-1]

    # 2. Semantic vector retrieval
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )
    vector_scores = cosine_similarity(
        query_embedding,
        embeddings
    ).ravel()

    vector_order = np.argsort(vector_scores)[::-1]

    # 3. Reciprocal Rank Fusion
    fused_scores = {}

    for order in (bm25_order, vector_order):
        for rank, index in enumerate(order, start=1):
            fused_scores[index] = fused_scores.get(index, 0) + (
                1 / (RRF_K + rank)
            )

    # 4. Select candidates
    candidate_indices = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True
    )[:max(top_k * 2, top_k)]

    # 5. Cross-Encoder reranking
    pairs = [
        (query, chunks[index])
        for index in candidate_indices
    ]

    rerank_scores = reranker.predict(pairs)

    reranked = sorted(
        zip(candidate_indices, rerank_scores),
        key=lambda item: float(item[1]),
        reverse=True
    )[:top_k]

    # 6. Return reranked results
    results = []

    for index, rerank_score in reranked:
        results.append({
            "text": chunks[index],
            "score": round(float(rerank_score), 4),
            "bm25_score": round(float(bm25_scores[index]), 4),
            "vector_score": round(float(vector_scores[index]), 4),
        })

    return results
