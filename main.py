import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse

from src.pdf_extractor import PDFExtractionError, extract_text_from_pdf
from src.predictor import PredictionError, model_ready, predict_document


PROJECT_ROOT = Path(__file__).resolve().parent
MAX_FILE_SIZE = 10 * 1024 * 1024
app = FastAPI(title="PDF Document Classification System")
app.mount("/static", StaticFiles(directory=PROJECT_ROOT / "static"), name="static")
templates = Jinja2Templates(directory=PROJECT_ROOT / "templates")


@app.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"model_ready": model_ready()},
    )


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "application": "ready",
        "model_ready": model_ready(),
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Please select a PDF file.")
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF size must be 10 MB or less.")
    if content[:4] != b"%PDF":
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temporary:
            temporary.write(content)
            temporary_path = Path(temporary.name)

        text = extract_text_from_pdf(temporary_path)
        return predict_document(text)
    except PDFExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except PredictionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="The document could not be processed. Please try another PDF.",
        )
    finally:
        if temporary_path:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
