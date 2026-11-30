from pathlib import Path
from pypdf import PdfReader
import unicodedata

def load_pdfs(folder: str = "data") -> list[dict]:
    """Read every PDF in the folder and return one record per page."""
    pages = []
    for pdf_path in sorted(Path(folder).glob("*.pdf")):
        reader = PdfReader(pdf_path)
        for page_number, page in enumerate(reader.pages, start=1):
            text = unicodedata.normalize("NFKC", page.extract_text() or "")
            if text.strip():
                pages.append({
                    "source": pdf_path.name,
                    "page": page_number,
                    "text": text,
                })
    return pages


if __name__ == "__main__":
    pages = load_pdfs()
    print(f"Loaded {len(pages)} pages")
    if pages:
        first = pages[0]
        print(f"\nFirst page: {first['source']} (page {first['page']})")
        print(first["text"][:500])