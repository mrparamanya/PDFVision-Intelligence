from fastapi import FastAPI
from app.api.routes import router
from app.core.logging import configure_logging
from app.core.config import settings

configure_logging()

app = FastAPI(title=settings.project_name)
app.include_router(router)
