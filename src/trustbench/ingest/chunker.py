import re
from dataclasses import dataclass
from typing import Literal, Protocol

ARTICLE_HEADER = re.compile(r"(?m)^Article (\d+[a-z]?)\s*\n+([^\n]+)\n+")
RECITAL_HEADER = re.compile(r"(?m)^\((\d+[a-z]?)\)\s*\n+")

ChunkMode = Literal["article", "recital"]


@dataclass
class Chunk:
    chunk_index: int
    text: str
    kind: str
    label: str
    title: str
    source: str


class Chunker(Protocol):
    def chunk(self, text: str, source: str, mode: ChunkMode) -> list[Chunk]: ...


class ParagraphChunker:
    def chunk(self, text: str, source: str, mode: ChunkMode) -> list[Chunk]:
        pattern = ARTICLE_HEADER if mode == "article" else RECITAL_HEADER
        matches = list(pattern.finditer(text))

        chunks = []
        for i, match in enumerate(matches):
            body_start = match.end()
            body_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[body_start:body_end].strip()

            if mode == "article":
                number = match.group(1)
                title = match.group(2).strip().rstrip("'")
                label = f"Article {number}"
                chunk_text = f"{label}\n{title}\n\n{body}"
            else:
                number = match.group(1)
                title = ""
                label = f"Recital {number}"
                chunk_text = f"{label}\n\n{body}"

            chunks.append(
                Chunk(
                    chunk_index=i,
                    text=chunk_text,
                    kind=mode,
                    label=label,
                    title=title,
                    source=source,
                )
            )
        return chunks