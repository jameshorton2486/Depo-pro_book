"""ChromaDB-backed vector store for manuscript memory."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import chromadb

from app.config import settings
from memory.embeddings import Embedder


@dataclass(slots=True)
class RetrievedContext:
    chapter_id: str
    text: str
    score: float


class ManuscriptVectorStore:
    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        self.collection = self.client.get_or_create_collection("legal_transcription_book")
        self.embedder = Embedder()

    def embed_all_chapters_on_first_load(self, chapters: Dict[str, str]) -> None:
        """Populate vector DB when first used, and backfill missing chapters."""
        if not chapters:
            return
        current = set(self.collection.get(include=[]).get("ids", []))
        missing_ids = [chapter_id for chapter_id in chapters if chapter_id not in current]
        if not current or missing_ids:
            targets = missing_ids if current else list(chapters.keys())
            self.upsert_chapters({chapter_id: chapters[chapter_id] for chapter_id in targets})

    def upsert_chapters(self, chapters: Dict[str, str]) -> None:
        ids = list(chapters.keys())
        docs = [chapters[cid] for cid in ids]
        embeds = self.embedder.embed(docs)
        self.collection.upsert(
            ids=ids,
            documents=docs,
            embeddings=embeds,
            metadatas=[{"chapter_id": cid} for cid in ids],
        )

    def update_chapter(self, chapter_id: str, text: str) -> None:
        self.upsert_chapters({chapter_id: text})

    def retrieve_relevant_sections(self, query_text: str, top_k: int = 3) -> List[RetrievedContext]:
        query_embedding = self.embedder.embed([query_text])[0]
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        docs = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        contexts: List[RetrievedContext] = []
        for doc, metadata, distance in zip(docs, metadatas, distances):
            contexts.append(
                RetrievedContext(
                    chapter_id=str(metadata.get("chapter_id", "unknown")),
                    text=doc,
                    score=float(distance),
                )
            )
        return contexts
