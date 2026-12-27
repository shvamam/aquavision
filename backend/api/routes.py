import io, shutil, time, uuid
from collections import Counter
from typing import Literal
import cv2
import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, ImageOps
from sqlalchemy import select
from api.schemas import Result, Statistics
from database.db import DATA_DIR, Analysis, Session
from preprocessing.pipeline import preprocess
from segmentation import classic
from models import unet

router = APIRouter(prefix="/api")
MAX_BYTES = 10 * 1024 * 1024

def read_image(data: bytes):
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Ukuran file maksimal 10 MB")
    try:
        image = Image.open(io.BytesIO(data))
        if image.format not in {"JPEG", "PNG", "WEBP"} or image.width * image.height > 25_000_000:
            raise ValueError
        rgb = ImageOps.exif_transpose(image).convert("RGB")
    except Exception:
        raise HTTPException(415, "Gunakan gambar JPG, PNG, atau WEBP yang valid (maks. 25 MP)")
    return cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)

def serialize(row):
    return {**row.result, "id": row.id, "created_at": row.created_at}

def find(session, item_id):
    row = session.get(Analysis, item_id)
    if not row:
        raise HTTPException(404, "Analisis tidak ditemukan")
    return row

@router.get("/health")
def health():
    return {"status": "ok", "methods": {"otsu": True, "kmeans": True, "unet": {e: unet.checkpoint(e).exists() for e in ("river", "marine")}}}

@router.post("/segment", response_model=Result)
def segment(file: UploadFile = File(...), environment: Literal["river", "marine"] = Form(...),
            method: Literal["otsu", "kmeans", "unet"] = Form(...),
            color_space: Literal["gray", "hsv"] = Form("hsv")):
    if method == "unet":
        if not unet.checkpoint(environment).exists():
            raise HTTPException(503, f"Model U-Net {environment} belum terlatih (checkpoint tidak ada)")
    bgr = read_image(file.file.read(MAX_BYTES + 1))
    start = time.perf_counter()
    original, enhanced, features = preprocess(bgr)
    if method == "unet":
        raw = unet.predict(original, environment)
    else:
        raw = classic.otsu(enhanced, color_space) if method == "otsu" else classic.kmeans(features)
    mask, regions = classic.clean(raw)
    overlay = original.copy()
    overlay[mask > 0] = (0.5 * original[mask > 0] + 0.5 * np.array([255, 255, 0])).astype(np.uint8)
    elapsed = (time.perf_counter() - start) * 1000

    item_id = uuid.uuid4().hex
    folder = DATA_DIR / item_id
    folder.mkdir()
    images = {}
    for name, img in {"original": original, "preprocessed": enhanced, "mask": mask, "overlay": overlay}.items():
        cv2.imwrite(str(folder / f"{name}.png"), img)
        images[name] = f"/outputs/{item_id}/{name}.png"
    waste = int(np.count_nonzero(mask))
    result = dict(filename=file.filename, environment=environment, method=method,
                  color_space=color_space if method == "otsu" else None,
                  waste_pixels=waste, total_pixels=mask.size,
                  waste_percentage=round(100 * waste / mask.size, 2), region_count=regions,
                  processing_time_ms=round(elapsed, 1), status="success", images=images)
    with Session.begin() as s:
        row = Analysis(id=item_id, result=result)
        s.add(row)
    return serialize(row)

def all_rows():
    with Session() as s:
        return s.scalars(select(Analysis).order_by(Analysis.created_at.desc())).all()

@router.get("/history", response_model=list[Result])
def history():
    return [serialize(r) for r in all_rows()]

@router.get("/history/{item_id}", response_model=Result)
def detail(item_id: str):
    with Session() as s:
        return serialize(find(s, item_id))

@router.delete("/history/{item_id}", status_code=204)
def delete(item_id: str):
    with Session.begin() as s:
        s.delete(find(s, item_id))
    shutil.rmtree(DATA_DIR / item_id, ignore_errors=True)

@router.get("/statistics", response_model=Statistics)
def statistics():
    rows = [serialize(r) for r in all_rows()]
    env = Counter(r["environment"] for r in rows)
    return dict(total_images=len(rows), total_regions=sum(r["region_count"] for r in rows),
                average_waste_percentage=round(sum(r["waste_percentage"] for r in rows) / len(rows), 2) if rows else 0,
                river_count=env["river"], marine_count=env["marine"],
                daily_activity=Counter(r["created_at"][:10] for r in rows))

@router.post("/evaluate/{item_id}")
def evaluate(item_id: str, ground_truth: UploadFile = File(...)):
    """Bandingkan mask hasil dengan ground truth biner (putih = sampah)."""
    with Session() as s:
        find(s, item_id)
    pred = cv2.imread(str(DATA_DIR / item_id / "mask.png"), cv2.IMREAD_GRAYSCALE) > 127
    truth = cv2.cvtColor(read_image(ground_truth.file.read(MAX_BYTES + 1)), cv2.COLOR_BGR2GRAY)
    truth = cv2.resize(truth, pred.shape[::-1], interpolation=cv2.INTER_NEAREST) > 127
    tp, fp, fn = (pred & truth).sum(), (pred & ~truth).sum(), (~pred & truth).sum()
    ratio = lambda a, b: round(float(a / b), 4) if b else None
    dice = ratio(2 * tp, 2 * tp + fp + fn)
    return {"iou": ratio(tp, tp + fp + fn), "dice": dice, "f1": dice,
            "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn)}
