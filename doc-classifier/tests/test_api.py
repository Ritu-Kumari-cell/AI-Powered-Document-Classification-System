import io, sys
from pathlib import Path
from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.main import app

def test_full_flow():
    with TestClient(app) as c:
        assert c.get("/health").json()["model_loaded"]
        assert c.get("/model-info").status_code == 200
        assert c.get("/docs").status_code == 200
        assert c.get("/").status_code == 200
        for cls in ["aadhaar", "pan", "marksheet", "other"]:
            sample = next((ROOT / "data/val" / cls).glob("*.jpg"))
            up = c.post("/upload", files={"file": (sample.name, sample.read_bytes(), "image/jpeg")})
            body = {"file_id": up.json()["file_id"]}
            res = c.post("/predict", json=body).json()
            print(cls, "->", res["document_type"], res["confidence"])
            assert abs(sum(res["scores"].values()) - 1) < 0.01
            assert c.post("/predict", json=body).status_code == 404   # already removed

def test_pdf_and_bad_files():
    with TestClient(app) as c:
        buf = io.BytesIO()
        Image.open(next((ROOT / "data/val/pan").glob("*.jpg"))).save(buf, "PDF")
        assert c.post("/upload", files={"file": ("a.pdf", buf.getvalue())}).status_code == 200
        assert c.post("/upload", files={"file": ("a.jpg", b"not an image")}).status_code == 400
        assert c.post("/upload", files={"file": ("a.jpg", b"0" * (5 * 1024 * 1024 + 1))}).status_code == 413
