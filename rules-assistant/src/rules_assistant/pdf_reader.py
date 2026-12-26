from pathlib import Path

from pypdf import PdfReader


def read_pdf(path: Path) -> str:
    """Return all the text of a PDF as one string."""
    reader = PdfReader(path)
    return "\n".join(page.extract_text() for page in reader.pages)

if __name__ == "__main__":
    print(read_pdf(Path('../../data/company_rules.pdf')))