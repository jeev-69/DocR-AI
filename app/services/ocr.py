import pytesseract
from PIL import Image
import os

from app.db.database import SessionLocal
from app.db.models import Job
from app.services.invoice_parser import parse_invoice

# Explicit Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def run_ocr_pipeline(job_id: str, file_path: str):
    print(f"[OCR] Started for job {job_id}")
    print(f"[OCR] File path: {file_path}")

    db = SessionLocal()

    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError("Uploaded file is no longer available for OCR")

        image = Image.open(file_path)

        print(f"[OCR] Image mode before: {image.mode}")

        # IMPORTANT: Convert to RGB
        image = image.convert("RGB")

        print("[OCR] Running pytesseract...")

        raw_text = pytesseract.image_to_string(image)

        print("[OCR] Finished OCR")
        print(f"[OCR] Raw text length: {len(raw_text)}")

        structured = parse_invoice(raw_text)

        job = db.query(Job).filter(Job.job_id == job_id).first()

        job.status = "completed"
        job.result = {
            "raw_text": raw_text,
            "structured": structured
        }

        db.commit()

    except Exception as e:
        print("[OCR] ERROR:", str(e))

        job = db.query(Job).filter(Job.job_id == job_id).first()
        job.status = "failed"
        job.result = {"error": str(e)}
        db.commit()

    finally:
        db.close()
        if os.path.exists(file_path):
            os.remove(file_path)
            print("[OCR] Temp file deleted")
