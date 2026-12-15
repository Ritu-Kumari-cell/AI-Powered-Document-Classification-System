# AI-Powered Document Classification System
Identifies Aadhaar Cards, PAN Cards, Marksheets (and Other) with a confidence score.

## Folder structure
    ml/generate_data.py   dummy SPECIMEN dataset
    ml/common.py          model and preprocessing (shared by training and API)
    ml/train.py           EfficientNet-B0 training
    ml/train_baseline.py  OCR + TF-IDF + Logistic Regression
    ml/evaluate.py        model comparison (reports/metrics.json)
    backend/main.py       FastAPI
    frontend/src/         React components
    frontend/dist/        built UI, served by FastAPI
    tests/test_api.py     API tests
    models/               trained models

## Setup (Python 3.10+)
    python -m venv venv
    venv\Scripts\activate             # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt

Tesseract OCR (only for the baseline model):
- Windows: install the UB-Mannheim build and add its folder to PATH
- Mac: `brew install tesseract`
- Ubuntu: `sudo apt install tesseract-ocr`

## Run
    python ml/generate_data.py
    uvicorn backend.main:app --reload

UI: http://127.0.0.1:8000  |  Swagger: http://127.0.0.1:8000/docs

## Retrain and compare (optional)
    python ml/train_baseline.py
    python ml/train.py                # downloads pretrained weights
    python ml/evaluate.py

Tests: `pytest` (generate the dataset first)



## How prediction works
The image model scores the document, then OCR text is checked for phrases such as
"Income Tax Department". A match raises that class. The score is not a calibrated probability.

## API
| Method | Path | Purpose |
|---|---|---|
| POST | /upload | file (JPG/PNG/PDF, max 5 MB), returns file_id |
| POST | /predict | {"file_id": "..."}, returns class and confidence |
| GET | /health | server and model status |
| GET | /model-info | model details |

## Privacy
Uploads are not saved and are removed after prediction. A file that is never predicted is removed
on the next request after 10 minutes. This is a demo: production needs authentication and HTTPS.
Run a single worker because uploads are kept in memory.
