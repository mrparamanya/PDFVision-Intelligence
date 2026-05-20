import logging
from pathlib import Path
from app.core.celery_app import celery_app
from app.storage.job_store import JobStore
from app.storage.local_storage import LocalStorage
from app.services.pipeline.processing_pipeline import ProcessingPipeline

logger = logging.getLogger(__name__)


@celery_app.task(name="process_pdf_job", bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def process_pdf_job(self, job_id: str) -> str:
    job_store = JobStore()
    storage = LocalStorage()
    pipeline = ProcessingPipeline()

    job = job_store.get_job(job_id)
    if not job:
        logger.error("Job not found: %s", job_id)
        return job_id

    input_path = job.get("metadata", {}).get("input_path")
    if not input_path:
        job_store.update_job(job_id, status="failed", error="Missing input file")
        return job_id

    try:
        job_store.update_job(job_id, status="processing")
        output_path = storage.get_output_path(job_id)
        metadata = pipeline.process(job_id, input_path, output_path)
        job_store.update_job(job_id, status="completed", metadata=metadata, output_path=str(output_path))
        storage.delete_file(Path(input_path))
        return job_id
    except Exception as exc:
        logger.exception("Job failed: %s", job_id)
        job_store.update_job(job_id, status="failed", error=str(exc))
        raise
