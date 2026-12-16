# AI-Powered Document Classification System

A web application that identifies Aadhaar cards, PAN cards and marksheets from uploaded files. It returns a confidence score, flags doubtful results for manual review, and offers a documented FastAPI backend.

![Result page](docs/ui-result.png)

---

## Features

- **Document classification:** an EfficientNet-B0 model labels a file as Aadhaar, PAN, Marksheet or Other.
- **Confidence score:** every prediction comes with a score for each class. Below 0.70 it is marked "Needs manual review".
- **Text check:** OCR reads phrases such as "Income Tax Department" and strengthens the right class.
- **FastAPI backend:** Upload, Predict, Health Check and Model Info APIs, with Swagger docs at `/docs`.
- **Modern interface:** React page with drag-and-drop upload, preview, confidence ring and per-class bars.
- **Privacy:** uploads are kept in memory and removed after prediction. Training used only synthetic specimen documents.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | FastAPI, Uvicorn, Pydantic |
| Machine learning | PyTorch, torchvision, RapidOCR, scikit-learn |
| File handling | Pillow, PyMuPDF |
| Testing | pytest |

## Project Structure

```
backend/
  main.py              API routes, upload handling, prediction
ml/
  common.py            Preprocessing and model builder
  generate_data.py     Synthetic dataset generator
  train.py             EfficientNet-B0 training
  train_baseline.py    OCR + TF-IDF + Logistic Regression baseline
  evaluate.py          Compares both models
  text_rules.py        OCR phrase matching
frontend/
  src/                 React components (App, UploadCard, ResultCard)
  dist/                Built interface, served by FastAPI
tests/                 Automated tests
models/                Trained model files
reports/               Metrics and review report
docs/                  Screenshots
```

## Getting Started

**Requirements:** Python 3.10+, Git. Node.js 20+ is needed only to edit the interface.

**1. Clone**
```bash
git clone https://github.com/Ritu-Kumari-cell/AI-Powered-Document-Classification-System.git
cd AI-Powered-Document-Classification-System
```

**2. Install**
```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python ml/generate_data.py     # sample images, first time only
```

**3. Run**
```bash
uvicorn backend.main:app --reload
```

**4. Open** http://127.0.0.1:8000 | API docs: http://127.0.0.1:8000/docs

The backend serves the interface too, so one terminal is enough. Keep it running.

## Usage

1. Drag a JPG, PNG or PDF (max 5 MB) onto the upload area, or click to browse.
2. Wait a moment while the file is analysed (the first request is slower).
3. Read the document type, the confidence ring and the bar for each class.
4. If the badge says **Needs manual review**, check the document yourself.

Sample images for testing are in `data/val/` after step 2.

## How the Smart Features Work

| Feature | Method | File |
|---|---|---|
| Image classification | EfficientNet-B0 on a 224 x 224 padded image | `ml/common.py`, `ml/train.py` |
| Text evidence | RapidOCR + phrase and number-pattern rules | `ml/text_rules.py` |
| Confidence score | Softmax probability, blended with the text match | `ml/text_rules.py` |
| Review flag | Confidence below 0.70 | `backend/main.py` |
| Baseline for comparison | Tesseract OCR + TF-IDF + Logistic Regression | `ml/train_baseline.py` |

On 240 synthetic test images, EfficientNet-B0 scored 100% accuracy and the OCR baseline 69.2%.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/upload` | Upload a file; returns a `file_id` |
| POST | `/predict` | Send `{"file_id": "..."}`; returns class, confidence, scores |
| GET | `/health` | Server and model status |
| GET | `/model-info` | Architecture, classes, review threshold |
| GET | `/docs` | Swagger documentation |

Example response from `/predict`:

```json
{
  "document_type": "pan",
  "confidence": 0.9984,
  "needs_review": false,
  "scores": {"aadhaar": 0.0003, "marksheet": 0.0008, "other": 0.0005, "pan": 0.9984},
  "method": "image model + text match"
}
```

Errors: `400` invalid file, `413` file over 5 MB, `404` unknown or expired `file_id`, `503` model not loaded.

## Testing

```bash
pytest
```

Covers health, model info, docs, upload and predict for each class, PDF upload, invalid files and oversized files.

## Retraining (optional)

```bash
python ml/train_baseline.py    # needs Tesseract installed
python ml/train.py             # add --no-pretrained if offline
python ml/evaluate.py          # writes reports/metrics.json
```

## Editing the Interface (optional)

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, keep uvicorn running
npm run build      # updates frontend/dist
```

## Limitations

- Trained and tested on synthetic documents. The 100% score is not real-world accuracy.
- With the image model alone, one real PAN card was labelled "Other". The OCR text check fixed this case, but real Aadhaar cards and marksheets are untested.
- The tool identifies the type of a document. It does not check if a document is genuine.
- No login and no HTTPS. Do not host it online with real documents.
- The confidence score is not a calibrated probability.
- Only the first page of a PDF is used, and the OCR step makes a request take about 1.2 seconds on a CPU.

## Future Work

- [ ] Test and fine-tune on real, consented and masked documents
- [ ] Train with pretrained weights and compare
- [ ] Calibrate the confidence score
- [ ] Hindi OCR support
- [ ] Multi-page PDFs and batch upload
- [ ] User login and HTTPS
- [ ] Docker and deployment

## Author

**Ritu Kumari** - [@Ritu-Kumari-cell](https://github.com/Ritu-Kumari-cell)
