from typing import List, Dict
from paddleocr import PPStructure
from app.core.config import settings


class PaddleStructureService:
    def __init__(self) -> None:
        try:
            self._engine = PPStructure(
                layout=True,
                table=True,
                ocr=False,
                show_log=False,
                use_gpu=settings.use_gpu,
                structure_version=settings.structure_version,
            )
        except TypeError:
            self._engine = PPStructure(
                layout=True,
                table=True,
                ocr=False,
                show_log=False,
                use_gpu=settings.use_gpu,
            )

    def analyze(self, image) -> List[Dict]:
        return self._engine(image)
