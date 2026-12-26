import re
from dataclasses import dataclass

# A heading is a line like "3. Annual Leave"
HEADING = re.compile(r"^\d+\.\s+\S.*$", re.MULTILINE)


@dataclass
class Chunk:
    id: str
    title: str
    text: str
    source: str


def chunk_by_headings(text: str, source: str) -> list[Chunk]:
    """Cut the text into one chunk per numbered heading."""
    headings = list(HEADING.finditer(text))
    chunks = []
    for i, h in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        title = h.group().strip()
        body = " ".join(text[h.end():end].split())  # remove line breaks
        chunks.append(Chunk(id=f"{source}#{i}", title=title, text=f"{title}. {body}", source=source))
    return chunks