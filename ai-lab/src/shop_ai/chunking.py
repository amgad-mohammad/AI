"""Cut documents into small pieces (chunks) before embedding (Chapter 13)."""

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Chunk:
    id: str
    text: str
    source: str
    title: str = ""
    meta: dict = field(default_factory=dict)


def chunk_markdown(text: str, source: str, max_chars: int = 700) -> list[Chunk]:
    """Split by headings first (they are natural topics), then split long sections by paragraph."""
    sections: list[tuple[str, str]] = []
    title, buf = "", []
    for line in text.splitlines():
        m = re.match(r"^#{1,3}\s+(.*)", line)
        if m:
            if "".join(buf).strip():
                sections.append((title, "\n".join(buf).strip()))
            title, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((title, "\n".join(buf).strip()))

    chunks: list[Chunk] = []
    for sec_title, body in sections:
        pieces, current = [], ""
        for para in re.split(r"\n\s*\n", body):
            if current and len(current) + len(para) > max_chars:
                pieces.append(current)
                current = ""
            current = f"{current}\n\n{para}".strip()
        if current:
            pieces.append(current)
        for piece in pieces:
            body_text = f"{sec_title}\n{piece}" if sec_title else piece  # keep the topic with the text
            chunks.append(Chunk(id=f"{source}#{len(chunks)}", text=body_text,
                                source=source, title=sec_title))
    return chunks


def load_folder(folder: Path, max_chars: int = 700) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(folder).glob("*.md")):
        chunks += chunk_markdown(path.read_text(encoding="utf-8"), path.name, max_chars)
    return chunks
