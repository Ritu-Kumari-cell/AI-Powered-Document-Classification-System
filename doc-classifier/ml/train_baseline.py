"""Baseline: Tesseract OCR -> TF-IDF -> Logistic Regression"""
import joblib, pytesseract
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from common import ROOT

def ocr(path):
    return pytesseract.image_to_string(Image.open(path))

def load(split):
    files = sorted((ROOT / "data" / split).glob("*/*.jpg"))
    return [ocr(f) for f in files], [f.parent.name for f in files]

def main():
    x, y = load("train")
    model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)), LogisticRegression(max_iter=2000))
    model.fit(x, y)
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models/ocr_baseline.joblib")
    print("Baseline saved")

if __name__ == "__main__":
    main()
