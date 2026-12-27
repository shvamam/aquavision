import cv2
import numpy as np

MAX_SIDE = 512

def preprocess(bgr: np.ndarray):
    """Resize, Gaussian blur, CLAHE (kanal L), HSV, normalisasi."""
    scale = min(1.0, MAX_SIDE / max(bgr.shape[:2]))
    resized = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(cv2.GaussianBlur(resized, (5, 5), 0), cv2.COLOR_BGR2LAB)
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[:, :, 0])
    enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV).astype(np.float32)
    hue = hsv[:, :, 0] * (np.pi / 90)  # hue bersifat melingkar
    s, v = hsv[:, :, 1] / 255, hsv[:, :, 2] / 255
    features = np.dstack([s * np.cos(hue), s * np.sin(hue), v]).astype(np.float32)
    return resized, enhanced, features
