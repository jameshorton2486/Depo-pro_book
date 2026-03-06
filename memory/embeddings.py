"""Text embedding helpers for chapter memory."""

from __future__ import annotations

import hashlib
from typing import Iterable, List

from app.config import settings


class Embedder:
    def __init__(self) -> None:
        self._model = None
        self._openai_client = None
        self._use_openai_embeddings = settings.models.embedding_model.startswith("text-embedding-")
        self._fallback_mode = False

        if self._use_openai_embeddings:
            try:
                from openai import OpenAI

                if not settings.provider.openai_api_key:
                    raise ValueError("OPENAI_API_KEY is required for OpenAI embeddings")
                self._openai_client = OpenAI(api_key=settings.provider.openai_api_key)
            except Exception:
                self._fallback_mode = True
        else:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(settings.models.embedding_model)
            except Exception:
                self._fallback_mode = True

    def embed(self, texts: Iterable[str]) -> List[List[float]]:
        text_list = list(texts)
        if not text_list:
            return []
        if self._use_openai_embeddings and self._openai_client is not None and not self._fallback_mode:
            response = self._openai_client.embeddings.create(
                model=settings.models.embedding_model,
                input=text_list,
            )
            return [item.embedding for item in response.data]
        if self._fallback_mode:
            return [self._hash_embed(text) for text in text_list]
        vectors = self._model.encode(text_list, normalize_embeddings=True)
        return [vector.tolist() for vector in vectors]

    @staticmethod
    def _hash_embed(text: str, dim: int = 64) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values = []
        for i in range(dim):
            byte = digest[i % len(digest)]
            values.append((byte / 255.0) * 2 - 1)
        return values
