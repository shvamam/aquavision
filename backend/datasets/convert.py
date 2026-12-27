"""Anotasi COCO (poligon/RLE) menjadi mask biner.
Lihat kelas dulu:  python -m datasets.convert --json ann.json --list
Konversi:          python -m datasets.convert --json ann.json --images dir --out datasets/processed/marine --classes a b
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np

def decode(segmentation, h, w):
    mask = np.zeros((h, w), np.uint8)
    if isinstance(segmentation, list):
        polys = [np.array(p, np.float32).reshape(-1, 2).round().astype(np.int32) for p in segmentation]
        cv2.fillPoly(mask, polys, 255)
    else:
        counts = segmentation["counts"]
        if not isinstance(counts, list):
            from pycocotools import mask as coco  # hanya untuk RLE terkompresi
            return coco.decode(segmentation) * 255
        values = np.repeat(np.arange(len(counts)) % 2, counts).astype(np.uint8)
        mask = values.reshape((h, w), order="F") * 255
    return mask

def convert(data, images, out, classes):
    ids = {c["id"] for c in data["categories"] if c["name"] in classes}
    missing = set(classes) - {c["name"] for c in data["categories"]}
    if missing:
        raise SystemExit(f"Kelas tidak ada: {missing}")
    for sub in ("images", "masks"):
        Path(out, sub).mkdir(parents=True, exist_ok=True)
    done = 0
    for info in data["images"]:
        image = cv2.imread(str(Path(images, info["file_name"])))
        if image is None:
            continue
        h, w = image.shape[:2]
        mask = np.zeros((h, w), np.uint8)
        for a in data["annotations"]:
            if a["image_id"] == info["id"] and a["category_id"] in ids:
                mask |= decode(a["segmentation"], h, w)
        name = f"{info['id']}.png"
        cv2.imwrite(str(Path(out, "images", name)), image)
        cv2.imwrite(str(Path(out, "masks", name)), mask)
        done += 1
    return done

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--json", required=True)
    p.add_argument("--images"); p.add_argument("--out"); p.add_argument("--classes", nargs="+")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    data = json.loads(Path(a.json).read_text())
    if a.list:
        print("\n".join(c["name"] for c in data["categories"]))
    elif not (a.images and a.out and a.classes):
        p.error("butuh --images, --out, dan --classes")
    else:
        print(convert(data, a.images, a.out, a.classes), "gambar dikonversi")
