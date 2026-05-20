import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.models.job import JobCreateResponse, JobStatusResponse
from app.storage.local_storage import LocalStorage
from app.storage.job_store import JobStore
from app.workers.tasks import process_pdf_job

router = APIRouter()
storage = LocalStorage()
job_store = JobStore()


@router.post("/upload", response_model=JobCreateResponse)
async def upload_pdf(file: UploadFile = File(...)) -> JobCreateResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    job_id = str(uuid.uuid4())
    upload_path = storage.save_upload_file(job_id, file)

    job_store.create_job(job_id, status="queued", metadata={"input_path": str(upload_path)})
    process_pdf_job.delay(job_id)

    return JobCreateResponse(job_id=job_id, status="queued", message="Job enqueued")


@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def job_status(job_id: str) -> JobStatusResponse:
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatusResponse(**job)


@router.get("/download/{job_id}")
async def download_docx(job_id: str) -> FileResponse:
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.get("status") != "completed" or not job.get("output_path"):
        raise HTTPException(status_code=400, detail="Output not available")
    return FileResponse(job["output_path"], filename=f"{job_id}.docx")


@router.get("/preview/{job_id}")
async def preview_metadata(job_id: str) -> dict:
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"job_id": job_id, "metadata": job.get("metadata")}
