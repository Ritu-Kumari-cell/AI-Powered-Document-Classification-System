# Model Selection Report

## Data
Synthetic SPECIMEN documents, 4 classes. Per class: 200 train, 40 validation, 60 test.
The test set has stronger blur, rotation and downscaling.

## Results (240 test images, CPU)
| Model | Accuracy | Macro F1 | Time/image |
|---|---|---|---|
| EfficientNet-B0 (no pretrained weights) | 100.0% | 1.000 | 26.5 ms |
| OCR + TF-IDF + Logistic Regression | 69.2% | 0.710 | 120.2 ms |

## Selection: EfficientNet-B0
- More accurate and faster on this test set.
- Uses layout and colour, so it still works when text is hard to read.
- The OCR baseline's errors were known documents predicted as "other" (poor text extraction from blur/rotation is the likely cause).
- The baseline has no image preprocessing (deskew, upscale), which could improve it.

## Alternatives (considered, not trained)
| Model | Why not |
|---|---|
| ResNet-50 | Many more parameters than EfficientNet-B0 |
| MobileNetV3 | Lighter, a good next candidate for mobile deployment |
| LayoutLMv3 | Needs OCR and is heavy on CPU |

## Limitations
- The near-perfect score is **not real-world accuracy**. Train and test come from the same generator templates.
- Real documents have different layouts, so accuracy may drop significantly.
- The "Other" class is limited; an unfamiliar document may get a wrong class with high confidence.
- Confidence is a softmax score, not a calibrated probability.

## Next steps
1. Test and fine-tune on masked real samples, with permission.
2. Train with pretrained weights and compare again.
3. Add more "Other" data and calibrate confidence.

## Update: hybrid prediction
A real PAN card was predicted as "Other" by the image model, which had only seen synthetic templates.
The API now combines the model with an OCR text match (RapidOCR, `ml/text_rules.py`).
The metrics table above measures the image model alone, not the hybrid. The hybrid still needs
evaluation on a proper set of real, consented and masked documents.
