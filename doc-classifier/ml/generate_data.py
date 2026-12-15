"""Generates fake SPECIMEN documents. No real data, logos or emblems are used.
Numbers are deliberately invalid (Aadhaar starts with 0000, PAN with XXXXX)."""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent / "data"
CLASSES = ["aadhaar", "marksheet", "other", "pan"]
FIRST = ["Test", "Demo", "Sample", "Dummy", "Mock"]
LAST = ["Person", "User", "Student", "Candidate", "Applicant"]
SUBJECTS = ["English", "Hindi", "Mathematics", "Science", "Social Science", "Physics", "Chemistry", "Computer"]

def font(size):
    for name in ("DejaVuSans.ttf", "arial.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)

def digits(n):
    return "".join(random.choice("0123456789") for _ in range(n))

def name():
    return f"{random.choice(FIRST)} {random.choice(LAST)}"

def dob():
    return f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/{random.randint(1980,2008)}"

def paper(w, h):
    base = random.randint(225, 255)
    return Image.new("RGB", (w, h), (base, base - random.randint(0, 10), base - random.randint(0, 15)))

def aadhaar():
    im = paper(860, 540); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 860, 30], fill=(255, 153, 51))
    d.rectangle([0, 510, 860, 540], fill=(19, 136, 8))
    d.text((230, 55), "SAMPLE GOVERNMENT ID", font=font(32), fill="black")
    d.rectangle([40, 130, 220, 360], outline="gray", width=3, fill=(200, 200, 200))
    d.text((260, 150), f"Name: {name()}", font=font(30), fill="black")
    d.text((260, 210), f"DOB: {dob()}", font=font(30), fill="black")
    d.text((260, 270), random.choice(["MALE", "FEMALE"]), font=font(30), fill="black")
    d.text((250, 400), f"0000 {digits(4)} {digits(4)}", font=font(46), fill="black")
    d.text((290, 465), "AADHAAR (specimen)", font=font(28), fill=(150, 0, 0))
    return im

def pan():
    im = Image.new("RGB", (860, 540), (random.randint(170, 200), random.randint(205, 230), random.randint(230, 250)))
    d = ImageDraw.Draw(im)
    d.text((40, 30), "INCOME TAX DEPARTMENT (SPECIMEN)", font=font(30), fill=(10, 30, 90))
    d.text((40, 100), "Permanent Account Number Card", font=font(30), fill="black")
    d.text((40, 160), f"XXXXX{digits(4)}X", font=font(48), fill="black")
    d.text((40, 250), f"Name\n{name()}", font=font(28), fill="black")
    d.text((40, 340), f"Father's Name\n{name()}", font=font(28), fill="black")
    d.text((40, 430), f"Date of Birth\n{dob()}", font=font(28), fill="black")
    d.rectangle([640, 150, 800, 350], outline="gray", width=3, fill=(190, 190, 190))
    return im

def marksheet():
    im = paper(760, 1060); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 740, 1040], outline=(40, 40, 120), width=random.randint(2, 6))
    d.text((150, 60), "SAMPLE BOARD OF EDUCATION", font=font(30), fill="black")
    d.text((220, 115), "STATEMENT OF MARKS", font=font(30), fill="black")
    d.text((60, 190), f"Student: {name()}\nRoll No: 0000{digits(4)}", font=font(24), fill="black")
    y, total = 300, 0
    d.text((60, y), "Subject", font=font(24), fill="black")
    d.text((440, y), "Max", font=font(24), fill="black")
    d.text((580, y), "Obtained", font=font(24), fill="black")
    subjects = random.sample(SUBJECTS, random.randint(5, 7))
    for s in subjects:
        y += 60; m = random.randint(35, 99); total += m
        d.line([50, y - 12, 710, y - 12], fill="gray")
        d.text((60, y), s, font=font(24), fill="black")
        d.text((440, y), "100", font=font(24), fill="black")
        d.text((600, y), str(m), font=font(24), fill="black")
    d.text((60, y + 90), f"Total: {total}/{len(subjects)*100}    Result: PASS", font=font(28), fill="black")
    d.text((240, 980), "SPECIMEN MARKSHEET", font=font(24), fill=(150, 0, 0))
    return im

def other():
    kind = random.choice(["invoice", "letter", "card", "photo"])
    if kind == "photo":
        im = Image.new("RGB", (800, 600), tuple(random.randint(0, 255) for _ in range(3)))
        d = ImageDraw.Draw(im)
        for _ in range(random.randint(5, 25)):
            x, y = random.randint(0, 700), random.randint(0, 500)
            box = [x, y, x + random.randint(30, 300), y + random.randint(30, 300)]
            getattr(d, random.choice(["ellipse", "rectangle"]))(box, fill=tuple(random.randint(0, 255) for _ in range(3)))
        return im
    if kind == "card":
        im = paper(860, 540); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 860, 90], fill=tuple(random.randint(30, 150) for _ in range(3)))
        d.text((200, 28), random.choice(["CITY LIBRARY", "FITNESS CLUB", "STAFF PASS"]), font=font(34), fill="white")
        d.text((60, 180), f"Member: {name()}\nID: {digits(6)}\nValid till: {dob()}", font=font(32), fill="black", spacing=30)
        return im
    im = paper(760, 1060); d = ImageDraw.Draw(im)
    d.text((60, 60), "TAX INVOICE" if kind == "invoice" else "To whom it may concern", font=font(34), fill="black")
    words = ["the", "amount", "payment", "order", "item", "please", "office", "request", "service", "date", "thank"]
    for i in range(random.randint(8, 16)):
        line = (f"Item {i+1}   qty {random.randint(1,9)}   Rs {random.randint(50,5000)}" if kind == "invoice"
                else " ".join(random.choice(words) for _ in range(8)))
        d.text((60, 180 + i * 48), line, font=font(24), fill="black")
    return im

MAKERS = {"aadhaar": aadhaar, "pan": pan, "marksheet": marksheet, "other": other}

def degrade(im, hard=False):
    """Simulates a mobile photo: rotation, background, blur, scale."""
    angle = random.uniform(-15, 15) if hard else random.uniform(-8, 8)
    bg = tuple(random.randint(30, 200) for _ in range(3))
    pad = random.randint(5, 90 if hard else 50)
    canvas = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), bg)
    canvas.paste(im, (pad, pad))
    canvas = canvas.rotate(angle, expand=True, fillcolor=bg)
    s = random.uniform(0.45, 0.8) if hard else random.uniform(0.7, 1.0)
    canvas = canvas.resize((int(canvas.width * s), int(canvas.height * s)))
    return canvas.filter(ImageFilter.GaussianBlur(random.uniform(0, 1.4 if hard else 0.8)))

def main():
    random.seed(42)
    for split, n in {"train": 200, "val": 40, "test": 60}.items():
        for cls in CLASSES:
            out = ROOT / split / cls
            out.mkdir(parents=True, exist_ok=True)
            for i in range(n):
                degrade(MAKERS[cls](), hard=split == "test").save(out / f"{i:04d}.jpg", quality=random.randint(60, 95))
    print("Dataset ready:", ROOT)

if __name__ == "__main__":
    main()
