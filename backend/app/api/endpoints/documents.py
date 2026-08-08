"""
Documents / OCR endpoint.
Accepts PDF, PNG, JPG files and extracts text using PyMuPDF (fitz).
Returns extracted text and a list of parsed financial line items (amount + description).
"""

from typing import Any
import re

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel

from app.api import deps
from app.db.models import User

router = APIRouter()


class ParsedItem(BaseModel):
    description: str
    amount: float


class DocumentResponse(BaseModel):
    filename: str
    extracted_text: str
    parsed_items: list[ParsedItem]
    page_count: int


def _parse_financial_items(text: str) -> list[ParsedItem]:
    """
    Heuristic extraction of financial line items from raw OCR text.
    Looks for patterns like "Coffee ₹120" or "Salary $5,000.00"
    """
    items: list[ParsedItem] = []
    # Pattern: any word(s) followed by a currency amount
    pattern = re.compile(
        r"([A-Za-z][A-Za-z &\-/]+?)\s+"  # description
        r"[₹$£€]?\s*([\d,]+(?:\.\d{1,2})?)",  # amount
        re.MULTILINE,
    )
    for match in pattern.finditer(text):
        desc = match.group(1).strip()
        amount_str = match.group(2).replace(",", "")
        try:
            amount = float(amount_str)
            if 0.01 <= amount <= 10_000_000:  # sanity range
                items.append(ParsedItem(description=desc, amount=amount))
        except ValueError:
            continue
    # De-duplicate and cap at 50 items
    seen: set[str] = set()
    unique_items: list[ParsedItem] = []
    for item in items:
        key = f"{item.description}:{item.amount}"
        if key not in seen:
            seen.add(key)
            unique_items.append(item)
    return unique_items[:50]


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    # Auth is optional — guests can still upload, authed users get future DB storage
    # current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Upload a PDF, PNG, or JPG document for OCR text extraction.
    Returns the raw extracted text and heuristically parsed financial items.
    """
    ALLOWED_TYPES = {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp",
    }
    MAX_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB

    content_type = file.content_type or ""
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {content_type}. Allowed: PDF, PNG, JPG.",
        )

    data = await file.read()
    if len(data) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File too large. Max size is 20MB.")

    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype=_guess_filetype(content_type))
        pages_text: list[str] = []
        for page in doc:
            pages_text.append(page.get_text())
        doc.close()

        extracted_text = "\n".join(pages_text).strip()
        page_count = len(pages_text)

    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="OCR service unavailable: PyMuPDF is not installed. Run: pip install PyMuPDF",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Could not process document: {str(exc)}",
        )

    if not extracted_text:
        extracted_text = "(No readable text found — the document may be image-only or scanned.)"

    parsed_items = _parse_financial_items(extracted_text)

    return DocumentResponse(
        filename=file.filename or "upload",
        extracted_text=extracted_text[:5000],  # Truncate to 5k chars for the response
        parsed_items=parsed_items,
        page_count=page_count,
    )


def _guess_filetype(content_type: str) -> str:
    if "pdf" in content_type:
        return "pdf"
    if "png" in content_type:
        return "png"
    if "jpeg" in content_type or "jpg" in content_type:
        return "jpeg"
    if "webp" in content_type:
        return "webp"
    return "pdf"
