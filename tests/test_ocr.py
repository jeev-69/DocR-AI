import contextlib
import io
from pathlib import Path
import runpy
import tempfile
import types
import unittest
from unittest.mock import MagicMock, patch


class OcrPipelineTests(unittest.TestCase):
    def pipeline(self):
        job = types.SimpleNamespace(status="processing", result=None)
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = job
        image = MagicMock()
        ocr = MagicMock()
        ocr.image_to_string.return_value = "Invoice 123\nTotal $10.00"
        modules = {
            "pytesseract": ocr,
            "PIL": types.SimpleNamespace(Image=image),
            "app.db.database": types.SimpleNamespace(SessionLocal=lambda: db),
            "app.db.models": types.SimpleNamespace(Job=types.SimpleNamespace(job_id="id")),
        }
        with patch.dict("sys.modules", modules):
            namespace = runpy.run_path(str(Path(__file__).parents[1] / "app/services/ocr.py"))
        return namespace["run_ocr_pipeline"], db, job, image, ocr

    def test_missing_input_persists_failed_status_and_closes_session(self):
        pipeline, db, job, image, ocr = self.pipeline()
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            pipeline("job-1", str(Path(directory) / "missing.png"))
        self.assertEqual(job.status, "failed")
        self.assertIn("file", job.result["error"].lower())
        db.commit.assert_called_once()
        db.close.assert_called_once()
        image.open.assert_not_called()
        ocr.image_to_string.assert_not_called()

    def test_successful_input_still_completes_and_removes_temporary_file(self):
        pipeline, db, job, image, ocr = self.pipeline()
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            path = Path(directory) / "image.png"
            path.write_bytes(b"synthetic input; image decoder mocked")
            pipeline("job-1", str(path))
            self.assertFalse(path.exists())
        self.assertEqual(job.status, "completed")
        self.assertEqual(job.result["structured"]["total_amount"], 10.0)
        db.commit.assert_called_once()
        db.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
