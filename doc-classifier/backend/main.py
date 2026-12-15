import io, sys, time, uuid
from contextlib import asynccontextmanager
from pathlib import Path

import pymupdf, torch
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ml"))
from common import MODEL_PATH, NORMALIZE, square, build_model  # noqa: E402
from text_rules import combine  # noqa: E402

MAX_BYTES = 5 * 1024 * 1024
THRESHOLD = 0.70          # below this confidence = manual review
TTL_SECONDS = 600         # uploads expire after 10 minutes
MAX_FILES = 50
Image.MAX_IMAGE_PIXELS = 25_000_000

STATE = {"model": None, "classes": [], "meta": {}}
STORE: dict[str, tuple[float, Image.Image]] = {}   # in memory; uploads over 1MB may use a temp file during the request

@asynccontextmanager
async def lifespan(app: FastAPI):
    if MODEL_PATH.exists():
        ck = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
        model = build_model(len(ck["classes"]))
        model.load_state_dict(ck["state_dict"])
        STATE.update(model=model.eval(), classes=ck["classes"],
                     meta={"val_accuracy": ck["val_accuracy"], "pretrained": ck["pretrained"]})
    yield
    STORE.clear()

app = FastAPI(title="Document Classification API", version="1.0.0", lifespan=lifespan)

class UploadResponse(BaseModel):
    file_id: str
    filename: str
    size_bytes: int

class PredictRequest(BaseModel):
    file_id: str

class PredictResponse(BaseModel):
    document_type: str
    confidence: float
    needs_review: bool
    scores: dict[str, float]
    method: str

def purge():
    now = time.time()
    for key in [k for k, (t, _) in STORE.items() if now - t > TTL_SECONDS]:
        STORE.pop(key, None)
    while len(STORE) >= MAX_FILES:
        STORE.pop(next(iter(STORE)))

def decode(data: bytes) -> Image.Image:
    """Detect type from file content, not the extension. PDFs use the first page."""
    try:
        if data[:5] == b"%PDF-":
            with pymupdf.open(stream=data, filetype="pdf") as doc:
                page = doc[0]
                zoom = min(2.0, 2000 / max(page.rect.width, page.rect.height))
                pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
                return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        im = Image.open(io.BytesIO(data))
        if im.format not in ("JPEG", "PNG"):
            raise ValueError("format")
        return ImageOps.exif_transpose(im).convert("RGB")
    except Exception:
        raise HTTPException(400, "Please upload a valid JPG, PNG or PDF file")

@app.get("/health")
def health():
    return {"status": "ok" if STATE["model"] else "degraded", "model_loaded": STATE["model"] is not None}

@app.get("/model-info")
def model_info():
    return {"architecture": "EfficientNet-B0 + OCR text match (RapidOCR)", "classes": STATE["classes"], "input_size": 224,
            "confidence_threshold": THRESHOLD, **STATE["meta"]}

@app.post("/upload", response_model=UploadResponse)
def upload(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 5 MB")
    image = decode(data)
    image.thumbnail((1600, 1600))
    purge()
    file_id = uuid.uuid4().hex
    STORE[file_id] = (time.time(), image)
    return UploadResponse(file_id=file_id, filename=file.filename or "file", size_bytes=len(data))

@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    if STATE["model"] is None:
        raise HTTPException(503, "Model is not loaded. Run first: python ml/train.py")
    purge()
    item = STORE.pop(req.file_id, None)   # image is removed after prediction
    if item is None:
        raise HTTPException(404, "file_id not found or expired")
    with torch.no_grad():
        probs = STATE["model"](NORMALIZE(square(item[1])).unsqueeze(0)).softmax(1)[0].tolist()
    scores, method = combine(dict(zip(STATE["classes"], probs)), item[1])
    scores = {c: round(p, 4) for c, p in scores.items()}
    label = max(scores, key=scores.get)
    return PredictResponse(document_type=label, confidence=scores[label],
                           needs_review=scores[label] < THRESHOLD, scores=scores, method=method)

app.mount("/", StaticFiles(directory=ROOT / "frontend" / "dist", html=True), name="frontend")
