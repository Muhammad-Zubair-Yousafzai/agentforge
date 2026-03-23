import io
from pathlib import Path

import pdfplumber
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

router = APIRouter(prefix="/files", tags=["files"])

TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".js", ".ts", ".jsx", ".tsx",
    ".json", ".yaml", ".yml", ".csv", ".html", ".css",
    ".java", ".go", ".rs", ".cpp", ".c", ".sh", ".xml",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


class ExtractResponse(BaseModel):
    filename: str
    text: str
    pages: int | None = None
    chars: int


@router.post("/extract", response_model=ExtractResponse)
async def extract_file(file: UploadFile = File(...)):
    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")

    filename = file.filename or "unknown"
    ext = Path(filename).suffix.lower()

    # PDF extraction
    if ext == ".pdf":
        try:
            pages_text = []
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        pages_text.append(text)
            text = "\n\n".join(pages_text)
            return ExtractResponse(
                filename=filename,
                text=text,
                pages=len(pages_text),
                chars=len(text),
            )
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Could not parse PDF: {e}")

    # Plain text files
    if ext in TEXT_EXTENSIONS or ext == "":
        try:
            text = content.decode("utf-8", errors="replace")
            return ExtractResponse(filename=filename, text=text, chars=len(text))
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Could not read file: {e}")

    raise HTTPException(
        status_code=415,
        detail=f"Unsupported file type: {ext}. Supported: PDF, {', '.join(sorted(TEXT_EXTENSIONS))}",
    )
