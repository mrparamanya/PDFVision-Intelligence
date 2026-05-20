from typing import Literal
import fitz


class PdfTypeDetector:
    def __init__(self, text_threshold: int = 20) -> None:
        self.text_threshold = text_threshold

    def detect(self, pdf_path: str) -> Literal["text", "scanned"]:
        doc = fitz.open(pdf_path)
        try:
            for page in doc:
                text = page.get_text("text")
                if text and len(text.strip()) >= self.text_threshold:
                    return "text"
            return "scanned"
        finally:
            doc.close()
