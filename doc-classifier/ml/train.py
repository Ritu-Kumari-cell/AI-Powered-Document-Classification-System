import argparse, json, random, time
import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from common import ROOT, MODEL_PATH, NORMALIZE, square, build_model

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=8)
    p.add_argument("--no-pretrained", action="store_true")
    args = p.parse_args()
    random.seed(42); torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    augment = transforms.Compose([square, transforms.RandomAffine(8, translate=(0.05, 0.05), scale=(0.85, 1.1)),
                                  transforms.ColorJitter(0.3, 0.3, 0.2), NORMALIZE])
    plain = transforms.Compose([square, NORMALIZE])
    train = datasets.ImageFolder(ROOT / "data/train", augment)
    val = datasets.ImageFolder(ROOT / "data/val", plain)
    train_dl = DataLoader(train, batch_size=32, shuffle=True)
    val_dl = DataLoader(val, batch_size=64)

    pretrained = not args.no_pretrained
    try:
        model = build_model(len(train.classes), pretrained)
    except Exception as e:
        print("Could not download pretrained weights, training from scratch:", e)
        pretrained, model = False, build_model(len(train.classes))
    model.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4 if pretrained else 1e-3)
    loss_fn = torch.nn.CrossEntropyLoss(label_smoothing=0.05)

    best = -1
    MODEL_PATH.parent.mkdir(exist_ok=True)
    for epoch in range(args.epochs):
        t = time.time(); model.train()
        for x, y in train_dl:
            opt.zero_grad()
            loss = loss_fn(model(x.to(device)), y.to(device))
            loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            correct = sum((model(x.to(device)).argmax(1).cpu() == y).sum().item() for x, y in val_dl)
        acc = correct / len(val)
        print(f"epoch {epoch+1}: loss={loss.item():.3f} val_acc={acc:.3f} ({time.time()-t:.0f}s)", flush=True)
        if acc >= best:
            best = acc
            torch.save({"state_dict": model.state_dict(), "classes": train.classes,
                        "val_accuracy": acc, "pretrained": pretrained}, MODEL_PATH)
    print("Saved:", MODEL_PATH, "best val_acc =", round(best, 3))

if __name__ == "__main__":
    main()
