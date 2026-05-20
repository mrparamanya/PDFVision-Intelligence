import json
from typing import Any, Dict, Optional
import redis

from app.core.config import settings


class JobStore:
    def __init__(self) -> None:
        self.redis = redis.Redis.from_url(settings.redis_url, decode_responses=True)

    def create_job(self, job_id: str, status: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        payload = {
            "job_id": job_id,
            "status": status,
            "metadata": metadata or {},
            "output_path": None,
            "error": None,
        }
        self.redis.set(self._key(job_id), json.dumps(payload))

    def update_job(
        self,
        job_id: str,
        status: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        output_path: Optional[str] = None,
        error: Optional[str] = None,
    ) -> None:
        current = self.get_job(job_id) or {"job_id": job_id}
        if status is not None:
            current["status"] = status
        if metadata is not None:
            existing = current.get("metadata") or {}
            existing.update(metadata)
            current["metadata"] = existing
        if output_path is not None:
            current["output_path"] = output_path
        if error is not None:
            current["error"] = error
        self.redis.set(self._key(job_id), json.dumps(current))

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        raw = self.redis.get(self._key(job_id))
        if not raw:
            return None
        return json.loads(raw)

    def _key(self, job_id: str) -> str:
        return f"job:{job_id}"
