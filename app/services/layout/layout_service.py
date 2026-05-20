from typing import Dict, List
from app.services.ocr.structure import PaddleStructureService


class LayoutService:
    def __init__(self) -> None:
        self.structure_service = PaddleStructureService()

    def analyze_layout(self, image) -> List[Dict]:
        blocks = self.structure_service.analyze(image)
        blocks.sort(key=lambda b: (b.get("bbox", [0, 0, 0, 0])[1], b.get("bbox", [0, 0, 0, 0])[0]))
        return blocks
