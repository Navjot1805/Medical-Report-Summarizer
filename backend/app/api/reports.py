from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter(
    prefix="/reports",
    tags=["Medical Reports"]

)
ALLOWED_TYPES= {
    "application/pdf", 
    "image/jpeg",
    "image/png"
}
MAX_FILE_SIZE = 10 * 1024 * 1024

@router.post("/upload")
async def upload_report(file: UploadFile=File(...)):
    # 1. Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            details = "Only PDF, JPG, PNG files are allowed"
        )
    # 2. Read uploaded file size
    file_content = await file.read()
    if len(file_content) == 0:
        raise HTTPException(
            status_code=400,
            detail = "Uploaded File is Empty"
        )
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code= 413,
            detail = "File size cannot exceed 10 MB"
        )
    # 4. Return Upload Confirmation
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "file_size": len(file_content),
        "message": "Report uploaded successfully"
    }

