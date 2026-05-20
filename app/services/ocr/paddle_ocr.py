from typing import Dict, List
from paddleocr import PaddleOCR
from app.core.config import gpu_runtime_available, settings


SUPPORTED_OCR_VERSIONS = {"PP-OCR", "PP-OCRv2", "PP-OCRv3", "PP-OCRv4"}
SUPPORTED_OCR_LANGS = {"en", "korean", "japan", "ch", "chinese_cht", "ta", "te", "ka", "latin", "arabic", "cyrillic", "devanagari"}
LANG_FALLBACKS = {"bn": "en"}


class PaddleOcrService:
    def __init__(self) -> None:
        self._engines: Dict[str, PaddleOCR] = {}

    def _get_engine(self, lang: str) -> PaddleOCR:
        engine_lang = LANG_FALLBACKS.get(lang, lang)
        if engine_lang not in SUPPORTED_OCR_LANGS:
            engine_lang = "en"

        if engine_lang not in self._engines:
            use_gpu = settings.use_gpu and gpu_runtime_available()
            ocr_version = settings.ocr_version if settings.ocr_version in SUPPORTED_OCR_VERSIONS else "PP-OCRv4"
            self._engines[engine_lang] = PaddleOCR(
                use_angle_cls=settings.ocr_use_angle_cls,
                lang=engine_lang,
                use_gpu=use_gpu,
                ocr_version=ocr_version,
                show_log=False,
            )
        return self._engines[engine_lang]

    def run_ocr(self, image, lang_strategy: str) -> List[Dict]:
        if lang_strategy == "mixed":
            results_en = self._run_single(image, "en")
            results_bn = self._run_single(image, "bn")
            return self._merge_results(results_en, results_bn)
        if lang_strategy == "en":
            return self._run_single(image, "en")
        if lang_strategy == "bn":
            return self._run_single(image, "bn")
        langs = [lang.strip() for lang in settings.ocr_langs.split(",") if lang.strip()]
        if not langs:
            langs = ["en"]
        all_results: List[Dict] = []
        for lang in langs:
            all_results.extend(self._run_single(image, lang))
        return self._dedupe(all_results)

    def _run_single(self, image, lang: str) -> List[Dict]:
        engine = self._get_engine(lang)
        ocr_result = engine.ocr(image, cls=True)
        lines: List[Dict] = []
        for line in ocr_result[0]:
            bbox, (text, score) = line
            lines.append({"bbox": bbox, "text": text, "score": float(score), "lang": lang})
        return lines

    def _merge_results(self, a: List[Dict], b: List[Dict]) -> List[Dict]:
        merged = self._dedupe(a + b)
        return merged

    def _dedupe(self, items: List[Dict]) -> List[Dict]:
        deduped: List[Dict] = []
        for item in sorted(items, key=lambda x: x.get("score", 0), reverse=True):
            if all(self._iou(item["bbox"], keep["bbox"]) < 0.5 for keep in deduped):
                deduped.append(item)
        return deduped

    def _iou(self, box_a, box_b) -> float:
        ax1, ay1 = box_a[0]
        ax2, ay2 = box_a[2]
        bx1, by1 = box_b[0]
        bx2, by2 = box_b[2]
        inter_x1 = max(ax1, bx1)
        inter_y1 = max(ay1, by1)
        inter_x2 = min(ax2, bx2)
        inter_y2 = min(ay2, by2)
        inter_area = max(0, inter_x2 - inter_x1) * max(0, inter_y2 - inter_y1)
        area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
        area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
        union = area_a + area_b - inter_area
        if union == 0:
            return 0.0
        return inter_area / union
