from typing import Dict, List
import fitz

from app.core.config import settings
from app.services.pdf_detector import PdfTypeDetector
from app.services.pdf_converter import DirectPdfConverter
from app.services.ocr.preprocess import preprocess_image
from app.services.ocr.paddle_ocr import PaddleOcrService
from app.services.layout.layout_service import LayoutService
from app.services.docx.docx_builder import DocxBuilder
from app.utils.image_utils import pixmap_to_ndarray


class ProcessingPipeline:
    def __init__(self) -> None:
        self.detector = PdfTypeDetector()
        self.direct_converter = DirectPdfConverter()
        self.ocr_service = PaddleOcrService()
        self.layout_service = LayoutService()
        self.docx_builder = DocxBuilder()

    def process(self, job_id: str, input_path: str, output_path) -> Dict:
        pdf_type = self.detector.detect(input_path)
        if pdf_type == "text":
            self.direct_converter.convert_to_docx(input_path, str(output_path))
            return {"pipeline": "direct", "pdf_type": pdf_type}

        pages = self._process_scanned_pdf(input_path)
        self.docx_builder.build(pages, str(output_path))
        return {
            "pipeline": "ocr",
            "pdf_type": pdf_type,
            "pages": len(pages),
            "ocr_lang_strategy": settings.ocr_lang_strategy,
        }

    def _process_scanned_pdf(self, input_path: str) -> List[Dict]:
        doc = fitz.open(input_path)
        pages: List[Dict] = []
        try:
            for page_index in range(min(doc.page_count, settings.max_pages_per_job)):
                page = doc.load_page(page_index)
                pix = page.get_pixmap(dpi=settings.pdf_render_dpi)
                img, _, _ = pixmap_to_ndarray(pix)
                preprocessed = preprocess_image(img)
                layout_blocks = self.layout_service.analyze_layout(preprocessed)
                ocr_lines = self.ocr_service.run_ocr(preprocessed, settings.ocr_lang_strategy)
                pages.append(
                    {
                        "page_index": page_index,
                        "layout_blocks": layout_blocks,
                        "ocr_lines": ocr_lines,
                    }
                )
        finally:
            doc.close()
        return pages
