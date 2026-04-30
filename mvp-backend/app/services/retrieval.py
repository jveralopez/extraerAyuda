import json
import re
from pathlib import Path

from app.config import settings


TOKEN_RE = re.compile(r"[^\w]+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.split(text.lower()) if len(token) > 2]


class ChunkFileRetriever:
    def __init__(self, chunks_file: str):
        self.chunks_file = Path(chunks_file)
        self.chunks = self._load_chunks()

    def _load_chunks(self) -> list[dict]:
        if not self.chunks_file.exists():
            raise FileNotFoundError(f"No encuentro {self.chunks_file}")

        items = []
        with self.chunks_file.open("r", encoding="utf-8-sig") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                item = json.loads(line)
                item["_text_lower"] = item.get("text", "").lower()
                items.append(item)
        return items

    def search(self, question: str, version: str | None, module: str | None, top_k: int) -> list[dict]:
        tokens = tokenize(question)
        if not tokens:
            return []

        results = []
        for chunk in self.chunks:
            if version and chunk.get("version") != version:
                continue
            if module and not chunk.get("module", "").startswith(module):
                continue

            score = 0
            for token in tokens:
                score += chunk["_text_lower"].count(token)
                score += chunk.get("process", "").lower().count(token) * 3
                score += chunk.get("section", "").lower().count(token) * 2

            if score <= 0:
                continue

            enriched = dict(chunk)
            enriched["score"] = score
            results.append(enriched)

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:top_k]


def build_retriever() -> ChunkFileRetriever:
    return ChunkFileRetriever(settings.chunks_file)
