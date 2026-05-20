from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def gpu_runtime_available() -> bool:
    try:
        import paddle
    except Exception:
        return False

    is_compiled_with_cuda = getattr(paddle, "is_compiled_with_cuda", None)
    if callable(is_compiled_with_cuda):
        try:
            return bool(is_compiled_with_cuda())
        except Exception:
            return False

    return False


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    project_name: str = Field(default="PDFVision-Intelligence", alias="PROJECT_NAME")
    environment: str = Field(default="development", alias="ENVIRONMENT")

    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")
    celery_broker_url: str = Field(default="redis://redis:6379/0", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(
        default="redis://redis:6379/1", alias="CELERY_RESULT_BACKEND"
    )

    storage_backend: str = Field(default="local", alias="STORAGE_BACKEND")
    data_root: str = Field(default="data", alias="DATA_ROOT")

    ocr_lang_strategy: str = Field(default="mixed", alias="OCR_LANG_STRATEGY")
    ocr_langs: str = Field(default="en,bn", alias="OCR_LANGS")
    use_gpu: bool = Field(default=False, alias="USE_GPU")
    ocr_use_angle_cls: bool = Field(default=True, alias="OCR_USE_ANGLE_CLS")
    ocr_version: str = Field(default="PP-OCRv4", alias="OCR_VERSION")
    structure_version: str = Field(default="PP-StructureV2", alias="STRUCTURE_VERSION")

    pdf_render_dpi: int = Field(default=300, alias="PDF_RENDER_DPI")
    max_pages_per_job: int = Field(default=500, alias="MAX_PAGES_PER_JOB")


settings = Settings()
