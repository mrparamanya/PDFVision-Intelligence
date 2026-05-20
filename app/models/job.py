from pydantic import BaseModel
from typing import Any, Dict, Optional


class JobCreateResponse(BaseModel):
    job_id: str
    status: str
    message: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    output_path: Optional[str] = None
    error: Optional[str] = None
