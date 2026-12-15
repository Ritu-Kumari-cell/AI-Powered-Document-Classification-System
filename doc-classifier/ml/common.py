from pathlib import Path
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "efficientnet_b0.pt"

def square(im: Image.Image) -> Image.Image:
    """Pad to a square to keep the aspect ratio (no stretching)."""
    return ImageOps.pad(im.convert("RGB"), (224, 224), color=(128, 128, 128))

NORMALIZE = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

def build_model(num_classes: int, pretrained: bool = False):
    weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
    model = models.efficientnet_b0(weights=weights)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
    return model
