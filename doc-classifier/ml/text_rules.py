"""Reads the document text (OCR) and looks for phrases that real documents carry."""
import re

import numpy as np
from rapidocr import RapidOCR

_engine = RapidOCR()

# phrase (no spaces) -> points. 2 or more points is a strong match.
PHRASES = {
    "pan": {"incometaxdepartment": 2, "permanentaccountnumber": 2},
    "aadhaar": {"uniqueidentification": 2, "aadhaar": 2, "aadhar": 2, "enrolmentno": 1},
    "marksheet": {"marksheet": 2, "statementofmarks": 2, "boardof": 1, "rollno": 1,
                  "marksobtained": 1, "examination": 1, "subject": 1, "grade": 1},
}
NUMBERS = {
    "pan": (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), 2),
    "aadhaar": (re.compile(r"\b\d{4} ?\d{4} ?\d{4}\b"), 1),
}

def read_text(image):
    result = _engine(np.asarray(image.convert("RGB"))[:, :, ::-1].copy())
    return "\n".join(result.txts or [])

def match(text):
    """Returns (label, points), or (None, 0) if nothing or a tie."""
    compact = re.sub(r"[^a-z0-9]", "", text.lower())
    points = {label: sum(p for phrase, p in words.items() if phrase in compact)
              for label, words in PHRASES.items()}
    for label, (pattern, p) in NUMBERS.items():
        if pattern.search(text.upper()):
            points[label] += p
    first, second = sorted(points.items(), key=lambda kv: -kv[1])[:2]
    return (first[0], first[1]) if first[1] > second[1] else (None, 0)

def combine(model_scores, image):
    """Blend model probabilities with the text match. Returns (scores, method)."""
    label, points = match(read_text(image))
    if label is None:
        return model_scores, "image model only"
    weight = 0.9 if points >= 2 else 0.5
    return ({c: (1 - weight) * p + weight * (c == label) for c, p in model_scores.items()},
            "image model + text match")
