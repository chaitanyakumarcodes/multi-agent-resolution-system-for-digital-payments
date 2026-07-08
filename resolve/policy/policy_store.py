from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class PolicyChunk:
    id: str
    title: str
    source: str
    text: str


class PolicyStore:
    """
    Lightweight local “vector DB” using TF‑IDF + cosine similarity.
    Offline, deterministic, and good enough for demos and unit tests.
    """

    def __init__(self, chunks: list[PolicyChunk]):
        self._chunks = chunks
        self._vectorizer = TfidfVectorizer(stop_words="english")
        self._matrix = self._vectorizer.fit_transform([c.text for c in chunks])

    @staticmethod
    def load_from_dir(policies_dir: Path) -> "PolicyStore":
        chunks: list[PolicyChunk] = []
        for path in sorted(policies_dir.glob("*.md")):
            raw = path.read_text(encoding="utf-8")
            # Simple chunking: split by headings and blank lines
            parts = [p.strip() for p in raw.split("\n\n") if p.strip()]
            for i, part in enumerate(parts):
                title = part.splitlines()[0].lstrip("# ").strip()[:80] or path.stem
                chunks.append(
                    PolicyChunk(
                        id=f"{path.stem}:{i}",
                        title=title,
                        source=str(path.name),
                        text=part,
                    )
                )
        if not chunks:
            raise RuntimeError(f"No policy markdown found in: {policies_dir}")
        return PolicyStore(chunks)

    def query(self, query: str, k: int = 4) -> list[dict[str, Any]]:
        qv = self._vectorizer.transform([query])
        sims = cosine_similarity(qv, self._matrix)[0]
        ranked = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:k]
        out: list[dict[str, Any]] = []
        for i in ranked:
            c = self._chunks[i]
            out.append(
                {
                    "id": c.id,
                    "title": c.title,
                    "source": c.source,
                    "excerpt": c.text[:400],
                    "score": float(sims[i]),
                }
            )
        return out


def default_policy_store() -> PolicyStore:
    root = Path(os.environ.get("RESOLVE_POLICIES_DIR", Path(__file__).resolve().parents[2] / "policies"))
    return PolicyStore.load_from_dir(root)

