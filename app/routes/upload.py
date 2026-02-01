import uuid
import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.db.models import Job
from app.services.ocr import run_ocr_pipeline

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if file.content_type not in ["application/pdf", "image/png", "image/jpeg"]:
        raise HTTPException(status_code=400, detail="Invalid file type")

    job_id = str(uuid.uuid4())
    file_path = f"{UPLOAD_DIR}/{job_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    job = Job(
        job_id=job_id,
        status="processing",
        filename=file.filename,
        result=None
    )

    db.add(job)
    db.commit()

    background_tasks.add_task(run_ocr_pipeline, job_id, file_path)

    return {
        "job_id": job_id,
        "status": "processing"
    }
