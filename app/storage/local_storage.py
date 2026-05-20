import os
import shutil
from pathlib import Path
from typing import BinaryIO
from fastapi import UploadFile

from app.core.config import settings


class LocalStorage:
    def __init__(self) -> None:
        self.data_root = Path(settings.data_root)
        self.uploads_dir = self.data_root / "uploads"
        self.outputs_dir = self.data_root / "outputs"
        self.temp_dir = self.data_root / "temp"
        self.images_dir = self.data_root / "images"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        for path in [self.uploads_dir, self.outputs_dir, self.temp_dir, self.images_dir]:
            path.mkdir(parents=True, exist_ok=True)

    def get_upload_path(self, job_id: str, filename: str) -> Path:
        safe_name = self._safe_filename(filename)
        return self.uploads_dir / f"{job_id}_{safe_name}"

    def get_output_path(self, job_id: str) -> Path:
        return self.outputs_dir / f"{job_id}.docx"

    def get_job_temp_dir(self, job_id: str) -> Path:
        job_dir = self.temp_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir

    def get_job_images_dir(self, job_id: str) -> Path:
        job_dir = self.images_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir

    def save_upload_file(self, job_id: str, upload_file: UploadFile) -> Path:
        path = self.get_upload_path(job_id, upload_file.filename or "document.pdf")
        with open(path, "wb") as target:
            shutil.copyfileobj(upload_file.file, target)
        return path

    def open_binary(self, path: Path) -> BinaryIO:
        return open(path, "rb")

    def delete_file(self, path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass

    def _safe_filename(self, filename: str) -> str:
        keep = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_."
        return "".join([c if c in keep else "_" for c in filename])
