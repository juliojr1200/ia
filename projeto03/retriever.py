from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any
import math
import re

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_FILE = BASE_DIR / "conhecimento" / "conhecimento.txt"


def load_conhecimento() -> str:
    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(
            f"Arquivo de conhecimento não encontrado em: {KNOWLEDGE_FILE}"
        )
    return KNOWLEDGE_FILE.read_text(encoding="utf-8")


def chunk_text(texto: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    texto = " ".join(texto.split())

    chunks = []
    start = 0

    while start < len(texto):
        end = start + chunk_size
        chunk = texto[start:end]
        chunks.append(chunk)

        start += (chunk_size - overlap)

    return chunks


def tokenize(texto: str) -> List[str]:
    return re.findall(r"\b\w+\b", texto.lower())


class LocalEmbeddingProvider:
    def __init__(self):
        self.vocab = {}

    def build_vocab(self, textos: List[str]):
        vocab_set = set()

        for texto in textos:
            tokens = tokenize(texto)
            vocab_set.update(tokens)

        self.vocab = {word: i for i, word in enumerate(vocab_set)}

    def embed(self, texto: str) -> List[float]:
        vector = [0.0] * len(self.vocab)

        tokens = tokenize(texto)
        for token in tokens:
            if token in self.vocab:
                vector[self.vocab[token]] += 1.0

        return vector

    def embed_texts(self, textos: List[str]) -> List[List[float]]:
        self.build_vocab(textos)
        return [self.embed(t) for t in textos]

    def embed_query(self, texto: str) -> List[float]:
        return self.embed(texto)


def cosine_similarity(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot / (norm_a * norm_b)


class MemoryVectorStore:
    def __init__(self, embedding_provider: LocalEmbeddingProvider):
        self.embedding_provider = embedding_provider
        self.data = []

    def build_from_text(self, texto: str):
        chunks = chunk_text(texto)
        embeddings = self.embedding_provider.embed_texts(chunks)

        self.data = [
            {"text": c, "embedding": e}
            for c, e in zip(chunks, embeddings)
        ]

    def search(self, query: str, top_k: int = 3):
        query_emb = self.embedding_provider.embed_query(query)

        results = []
        for item in self.data:
            score = cosine_similarity(query_emb, item["embedding"])
            results.append((score, item["text"]))

        results.sort(reverse=True, key=lambda x: x[0])

        return results[:top_k]


def build_context(results, min_score=0.05):
    context = []

    for score, text in results:
        if score >= min_score:
            context.append(text)

    return "\n\n".join(context)