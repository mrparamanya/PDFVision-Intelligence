from typing import Dict, List
from paddleocr import PPStructure
from app.core.config import gpu_runtime_available, settings


SUPPORTED_STRUCTURE_VERSIONS = {"PP-Structure", "PP-StructureV2"}


class PaddleStructureService:
    def __init__(self) -> None:
        use_gpu = settings.use_gpu and gpu_runtime_available()
        engine_kwargs = dict(
            layout=True,
            table=True,
            ocr=False,
            show_log=False,
            use_gpu=use_gpu,
        )

        if settings.structure_version in SUPPORTED_STRUCTURE_VERSIONS:
            engine_kwargs["structure_version"] = settings.structure_version

        try:
            self._engine = PPStructure(**engine_kwargs)
        except (AssertionError, TypeError):
            engine_kwargs.pop("structure_version", None)
            self._engine = PPStructure(**engine_kwargs)

    def analyze(self, image) -> List[Dict]:
        return self._engine(image)
