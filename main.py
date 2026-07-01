"""Documentation Assistant — FastAPI backend.

Turns raw meeting/interview notes into a structured document using a local
Ollama model, and exports it to DOCX or PDF. Nothing leaves the machine.
"""
import os
import re

from fastapi import FastAPI
from fastapi.responses import Response, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.ollama_client import structure_notes, OllamaError, OLLAMA_URL, OLLAMA_MODEL
from app.export_docx import to_docx_bytes
from app.export_pdf import to_pdf_bytes

app = FastAPI(title="Documentation Assistant")

PORT = int(os.environ.get("PORT", "3000"))
HERE = os.path.dirname(__file__)


class TransformIn(BaseModel):
    notes: str
    title: str = ""
    docType: str = "Auto-detect"
    audience: str = "Internal"
    tone: str = "Neutral, professional"


class ExportIn(BaseModel):
    document: dict


@app.get("/api/health")
def health():
    return {"ok": True, "ollamaUrl": OLLAMA_URL, "model": OLLAMA_MODEL}


@app.post("/api/transform")
def transform(body: TransformIn):
    if not body.notes.strip():
        return JSONResponse({"error": "Paste some notes first."}, status_code=400)
    try:
        document = structure_notes(body.notes, body.title, body.docType, body.audience, body.tone)
        return {"document": document}
    except OllamaError as err:
        return JSONResponse({"error": str(err)}, status_code=502)


@app.post("/api/export/docx")
def export_docx(body: ExportIn):
    data = to_docx_bytes(body.document)
    name = _safe_name(body.document.get("title"))
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{name}.docx"'},
    )


@app.post("/api/export/pdf")
def export_pdf(body: ExportIn):
    data = to_pdf_bytes(body.document)
    name = _safe_name(body.document.get("title"))
    return Response(
        content=data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{name}.pdf"'},
    )


def _safe_name(title):
    name = re.sub(r"[^\w\d\- ]+", "", title or "meeting-notes").strip()
    return re.sub(r"\s+", "-", name)[:60] or "meeting-notes"


# Serve the front-end at "/"
app.mount("/", StaticFiles(directory=os.path.join(HERE, "static"), html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    print(f"\n  Documentation Assistant running at  http://localhost:{PORT}")
    print(f"  model: {OLLAMA_MODEL}  via  {OLLAMA_URL}\n")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
