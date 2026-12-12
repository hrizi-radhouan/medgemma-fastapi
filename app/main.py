
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from app.api.endpoints import router

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = PROJECT_ROOT / "app"

app = FastAPI(
    title="MedGemma Medical AI API",
    description="Medical AI research API powered by FastAPI and Ollama",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=str(APP_DIR / "static")),
    name="static"
)

templates = Jinja2Templates(
    directory=str(APP_DIR / "templates")
)

app.include_router(
    router,
    prefix="/api/v1",
    tags=["Medical AI"]
)


@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "MedGemma API",
        "version": "1.0.0"
    }
