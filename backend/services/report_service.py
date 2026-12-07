
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.ocr_service import extract_text
from services.rag_service import (
    retrieve_report_context,
    build_context
)

router = APIRouter(
    prefix="/reports",
    tags=["Medical Reports"]
)


@router.post("/upload")
async def upload_report(file: UploadFile = File(...)):

    allowed_types = [
        "application/pdf",
        "image/jpeg",
        "image/png"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPEG and PNG files are allowed."
        )

    # Step 1: Read uploaded file
    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(file_content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 10 MB."
        )

    # Step 2: Extract text using OCR
    extracted_text = extract_text(
        file_content,
        file.content_type
    )

    if not extracted_text or not extracted_text.strip():
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from the uploaded report."
        )

    # Step 3: Pass extracted text to RAG
    retrieved_chunks = retrieve_report_context(
        extracted_text
    )

    # Step 4: Build context for the future LLM
    medical_context = build_context(
        retrieved_chunks
    )

    # Step 5: Return results for testing
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "retrieved_chunks": retrieved_chunks,
        "medical_context": medical_context
    }
