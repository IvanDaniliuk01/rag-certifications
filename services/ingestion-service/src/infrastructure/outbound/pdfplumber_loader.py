import pdfplumber

from src.domain.models import PageText
from src.domain.ports.pdf_loader_port import PdfLoaderPort


class PdfPlumberLoader(PdfLoaderPort):
    def load(self, path: str) -> list[PageText]:
        pages: list[PageText] = []
        with pdfplumber.open(path) as pdf:
            for idx, page in enumerate(pdf.pages, start=1):
                text = (page.extract_text() or "").strip()
                if text:
                    pages.append(PageText(page_number=idx, text=text))
        return pages
