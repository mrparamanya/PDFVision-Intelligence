from html.parser import HTMLParser
from typing import Dict, List, Optional
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH


class _TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: List[List[str]] = []
        self._current_row: List[str] = []
        self._in_cell = False
        self._cell_text = ""

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._current_row = []
        if tag in ("td", "th"):
            self._in_cell = True
            self._cell_text = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self._in_cell = False
            self._current_row.append(self._cell_text.strip())
        if tag == "tr" and self._current_row:
            self.rows.append(self._current_row)

    def handle_data(self, data):
        if self._in_cell:
            self._cell_text += data


def parse_html_table(html: str) -> List[List[str]]:
    parser = _TableParser()
    parser.feed(html)
    return parser.rows


class DocxBuilder:
    def build(self, pages: List[Dict], output_path: str) -> None:
        doc = Document()
        for page_index, page in enumerate(pages):
            layout_blocks = page.get("layout_blocks", [])
            ocr_lines = page.get("ocr_lines", [])

            if layout_blocks:
                for block in layout_blocks:
                    self._add_block(doc, block, ocr_lines)
            else:
                for line in sorted(ocr_lines, key=lambda x: self._line_sort_key(x)):
                    doc.add_paragraph(line.get("text", ""))

            if page_index < len(pages) - 1:
                doc.add_page_break()

        doc.save(output_path)

    def _add_block(self, doc: Document, block: Dict, ocr_lines: List[Dict]) -> None:
        block_type = block.get("type", "text")
        bbox = block.get("bbox")
        block_text = self._extract_text(block, bbox, ocr_lines)

        if block_type == "table":
            html = block.get("res", {}).get("html") if isinstance(block.get("res"), dict) else None
            if html:
                rows = parse_html_table(html)
                if rows:
                    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                    for r_idx, row in enumerate(rows):
                        for c_idx, cell_text in enumerate(row):
                            table.cell(r_idx, c_idx).text = cell_text
                    return
            doc.add_paragraph(block_text)
            return

        if block_type in ("title", "heading"):
            doc.add_heading(block_text or "", level=1)
            return

        if block_type in ("header", "footer"):
            paragraph = doc.add_paragraph(block_text or "")
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            return

        doc.add_paragraph(block_text or "")

    def _extract_text(self, block: Dict, bbox, ocr_lines: List[Dict]) -> str:
        if isinstance(block.get("res"), dict) and block.get("res", {}).get("text"):
            return block["res"]["text"]
        if bbox:
            lines = [line for line in ocr_lines if self._intersects(line.get("bbox"), bbox)]
            lines.sort(key=lambda x: self._line_sort_key(x))
            return " ".join([line.get("text", "") for line in lines]).strip()
        return ""

    def _intersects(self, line_bbox, block_bbox) -> bool:
        if not line_bbox or not block_bbox:
            return False
        lx1, ly1 = line_bbox[0]
        lx2, ly2 = line_bbox[2]
        bx1, by1, bx2, by2 = block_bbox
        inter_x1 = max(lx1, bx1)
        inter_y1 = max(ly1, by1)
        inter_x2 = min(lx2, bx2)
        inter_y2 = min(ly2, by2)
        return (inter_x2 - inter_x1) > 0 and (inter_y2 - inter_y1) > 0

    def _line_sort_key(self, line: Dict) -> tuple:
        bbox = line.get("bbox")
        if not bbox:
            return (0, 0)
        return (bbox[0][1], bbox[0][0])
