"""Local dense-vector primitives for isolated methodology evaluation.

This module deliberately avoids network access and production vector stores. The
provider implemented here is Latent Semantic Analysis: a TF-IDF term matrix is
projected with SVD into dense numeric vectors. It is not BM25, char-gram
matching, fuzzy matching, or a neural embedding model.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

try:
    import numpy as np
except ImportError as exc:  # pragma: no cover - exercised only in reduced envs.
    np = None
    _NUMPY_IMPORT_ERROR = exc
else:
    _NUMPY_IMPORT_ERROR = None

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*|[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
CJK_RUN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_compact_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")


def _tokens(text: str) -> list[str]:
    terms: list[str] = []
    for token in TOKEN.findall(text):
        if CJK_RUN.fullmatch(token):
            chars = list(token)
            terms.extend(chars)
            terms.extend(token[i : i + 2] for i in range(max(0, len(token) - 1)))
        else:
            terms.append(token.lower())
    return terms


def _indexable_text(row: dict) -> str:
    fields = [
        row.get("text", ""),
        row.get("title", ""),
        row.get("section_title", ""),
        row.get("structure_axis", ""),
        row.get("source_family", ""),
    ]
    fields.extend(str(term) for term in row.get("retrieval_terms", []) if term)
    return "\n".join(field for field in fields if field)


def validate_chunks(chunks: Iterable[dict]) -> list[str]:
    rows = list(chunks)
    ids = {row.get("chunk_id") for row in rows}
    failures: list[str] = []
    for row in rows:
        for field in ("chunk_id", "source_id", "expert_id", "text", "locator", "content_hash"):
            if not row.get(field):
                failures.append(f"{row.get('chunk_id', '<missing>')}: missing {field}")
        locator = row.get("locator") or {}
        for field in ("canonical_url", "retrieved_at"):
            if not locator.get(field):
                failures.append(f"{row.get('chunk_id', '<missing>')}: missing locator.{field}")
        if row.get("previous_chunk_id") and row["previous_chunk_id"] not in ids:
            failures.append(f"{row['chunk_id']}: previous_chunk_id not found")
        if row.get("next_chunk_id") and row["next_chunk_id"] not in ids:
            failures.append(f"{row['chunk_id']}: next_chunk_id not found")
        if row.get("text") and sha256_text(row["text"]) != row.get("content_hash"):
            failures.append(f"{row['chunk_id']}: content_hash mismatch")
    return failures


@dataclass(frozen=True)
class DenseVectorIndex:
    provider: str
    model_name: str
    model_version: str
    metric: str
    vocabulary: list[str]
    idf: dict[str, float]
    components: list[list[float]]
    chunk_vectors: list[dict]

    @property
    def dimension(self) -> int:
        return len(self.components)

    def query_vector(self, query: str) -> list[float]:
        if np is None:
            raise RuntimeError(f"numpy unavailable: {_NUMPY_IMPORT_ERROR}")
        if not self.vocabulary or not self.components:
            return []
        vocab_pos = {term: pos for pos, term in enumerate(self.vocabulary)}
        counts = Counter(_tokens(query))
        vector = np.zeros(len(self.vocabulary), dtype=float)
        for term, count in counts.items():
            pos = vocab_pos.get(term)
            if pos is not None:
                vector[pos] = (1.0 + math.log(count)) * self.idf[term]
        components = np.array(self.components, dtype=float)
        dense = vector @ components.T
        norm = np.linalg.norm(dense)
        if norm:
            dense = dense / norm
        return dense.astype(float).tolist()

    def search(self, query: str, expert_id: str | None = None, k: int = 5) -> list[dict]:
        if np is None:
            raise RuntimeError(f"numpy unavailable: {_NUMPY_IMPORT_ERROR}")
        qvec = self.query_vector(query)
        if not qvec:
            return []
        query_array = np.array(qvec, dtype=float)
        ranked: list[tuple[float, dict]] = []
        for row in self.chunk_vectors:
            if expert_id and row["expert_id"] != expert_id:
                continue
            score = float(np.dot(query_array, np.array(row["vector"], dtype=float)))
            ranked.append((score, row))
        ranked.sort(key=lambda item: item[0], reverse=True)
        results: list[dict] = []
        for rank, (score, row) in enumerate(ranked[:k], 1):
            results.append(
                {
                    "rank": rank,
                    "dense_score": score,
                    "chunk_id": row["chunk_id"],
                    "source_id": row["source_id"],
                    "expert_id": row["expert_id"],
                    "locator": row["locator"],
                    "index_version": f"{self.provider}:{self.model_version}",
                }
            )
        return results


def build_lsa_index(chunks: list[dict], dimensions: int = 64) -> tuple[DenseVectorIndex, dict]:
    if np is None:
        raise RuntimeError(f"numpy unavailable: {_NUMPY_IMPORT_ERROR}")
    failures = validate_chunks(chunks)
    if failures:
        raise ValueError("Chunk integrity failed:\n- " + "\n- ".join(failures))

    token_rows = [_tokens(_indexable_text(row)) for row in chunks]
    document_count = len(token_rows)
    df: Counter[str] = Counter()
    for terms in token_rows:
        df.update(set(terms))
    vocabulary = sorted(term for term, count in df.items() if count >= 2)
    if not vocabulary:
        raise ValueError("No vocabulary terms survived minimum document frequency.")

    vocab_pos = {term: pos for pos, term in enumerate(vocabulary)}
    idf = {term: math.log((1 + document_count) / (1 + df[term])) + 1.0 for term in vocabulary}
    matrix = np.zeros((document_count, len(vocabulary)), dtype=float)
    for row_idx, terms in enumerate(token_rows):
        counts = Counter(terms)
        for term, count in counts.items():
            pos = vocab_pos.get(term)
            if pos is not None:
                matrix[row_idx, pos] = (1.0 + math.log(count)) * idf[term]
    row_norms = np.linalg.norm(matrix, axis=1)
    row_norms[row_norms == 0] = 1.0
    matrix = matrix / row_norms[:, None]

    _, singular_values, vt = np.linalg.svd(matrix, full_matrices=False)
    actual_dimensions = min(dimensions, len(singular_values))
    components = vt[:actual_dimensions]
    dense = matrix @ components.T
    dense_norms = np.linalg.norm(dense, axis=1)
    dense_norms[dense_norms == 0] = 1.0
    dense = dense / dense_norms[:, None]

    vectors = []
    for row, vector in zip(chunks, dense):
        vectors.append(
            {
                "chunk_id": row["chunk_id"],
                "source_id": row["source_id"],
                "expert_id": row["expert_id"],
                "locator": row["locator"],
                "content_hash": row["content_hash"],
                "vector": [round(float(value), 8) for value in vector],
            }
        )

    index = DenseVectorIndex(
        provider="local_lsa_svd",
        model_name="local-lsa-tfidf-svd",
        model_version="task2-lsa-v1",
        metric="cosine",
        vocabulary=vocabulary,
        idf=idf,
        components=[[round(float(value), 8) for value in row] for row in components],
        chunk_vectors=vectors,
    )
    manifest = {
        "provider": index.provider,
        "model_name": index.model_name,
        "model_version": index.model_version,
        "model_type": "latent_semantic_analysis",
        "is_neural_embedding_model": False,
        "not_satisfied_by": ["bm25", "char_ngram", "tfidf_without_svd", "fuzzy_matching"],
        "vector_dimension": index.dimension,
        "metric": index.metric,
        "chunk_count": len(chunks),
        "vocabulary_size": len(vocabulary),
        "input_chunk_manifest_hash": sha256_text("\n".join(row["content_hash"] for row in chunks)),
        "input_retrieval_document_hash": sha256_text("\n".join(_indexable_text(row) for row in chunks)),
        "embedding_artifact_hash": sha256_text(json.dumps(vectors, sort_keys=True)),
        "model_artifact_source": "local deterministic build; no network download",
        "whether_model_artifact_is_local_or_downloaded": "local",
        "build_time": datetime.now(timezone.utc).isoformat(),
        "reproducibility_notes": "Rebuild from brandeis.chunks.jsonl with numpy SVD; no production vector DB selected.",
    }
    return index, manifest


def save_lsa_index(chunks_path: Path, index_path: Path, manifest_path: Path, dimensions: int = 64) -> dict:
    chunks = load_jsonl(chunks_path)
    index, manifest = build_lsa_index(chunks, dimensions=dimensions)
    write_compact_json(
        index_path,
        {
            "provider": index.provider,
            "model_name": index.model_name,
            "model_version": index.model_version,
            "metric": index.metric,
            "vocabulary": index.vocabulary,
            "idf": index.idf,
            "components": index.components,
            "chunk_vectors": index.chunk_vectors,
        },
    )
    write_json(manifest_path, manifest)
    return manifest


def load_lsa_index(index_path: Path) -> DenseVectorIndex:
    payload = json.loads(index_path.read_text(encoding="utf-8"))
    return DenseVectorIndex(
        provider=payload["provider"],
        model_name=payload["model_name"],
        model_version=payload["model_version"],
        metric=payload["metric"],
        vocabulary=payload["vocabulary"],
        idf=payload["idf"],
        components=payload["components"],
        chunk_vectors=payload["chunk_vectors"],
    )
