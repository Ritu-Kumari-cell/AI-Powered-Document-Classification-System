"""Compares both models on the same test set."""
import json, time
import joblib, torch
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from common import ROOT, MODEL_PATH, NORMALIZE, square, build_model
from train_baseline import ocr

def main():
    ck = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    classes = ck["classes"]
    cnn = build_model(len(classes)); cnn.load_state_dict(ck["state_dict"]); cnn.eval()
    base = joblib.load(ROOT / "models/ocr_baseline.joblib")
    files = sorted((ROOT / "data/test").glob("*/*.jpg"))
    truth = [f.parent.name for f in files]

    def run(predict):
        t = time.time(); preds = [predict(f) for f in files]
        return {"accuracy": round(accuracy_score(truth, preds), 4),
                "macro_f1": round(f1_score(truth, preds, average="macro"), 4),
                "ms_per_image": round((time.time() - t) / len(files) * 1000, 1),
                "confusion_matrix": confusion_matrix(truth, preds, labels=classes).tolist(),
                "report": classification_report(truth, preds, zero_division=0)}

    def cnn_predict(f):
        with torch.no_grad():
            return classes[cnn(NORMALIZE(square(Image.open(f))).unsqueeze(0)).argmax().item()]

    results = {"classes": classes, "test_images": len(files),
               "efficientnet_b0": run(cnn_predict),
               "ocr_tfidf_logreg": run(lambda f: base.predict([ocr(f)])[0])}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/metrics.json").write_text(json.dumps(results, indent=2))
    for m in ("efficientnet_b0", "ocr_tfidf_logreg"):
        r = results[m]
        print(f"\n== {m}: accuracy={r['accuracy']} f1={r['macro_f1']} {r['ms_per_image']}ms\n{r['report']}{r['confusion_matrix']}")

if __name__ == "__main__":
    main()
