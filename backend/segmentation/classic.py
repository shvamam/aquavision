import cv2
import numpy as np
from sklearn.cluster import KMeans

def clean(mask):
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= mask.size * 0.0005]
    return np.where(np.isin(labels, keep), 255, 0).astype(np.uint8), len(keep)

def otsu(enhanced, color_space="hsv"):
    """Heuristik: kelas minoritas dianggap kandidat sampah."""
    if color_space == "gray":
        channel = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
    else:
        channel = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)[:, :, 1]
    if channel.min() == channel.max():
        return np.zeros(channel.shape, np.uint8)
    _, mask = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return mask if np.count_nonzero(mask) <= mask.size / 2 else 255 - mask

def kmeans(features, k=4):
    """Heuristik: cluster terbesar = air; pilih cluster yang paling berbeda darinya."""
    pixels = features.reshape(-1, 3)
    k = min(k, len(np.unique(pixels[::10], axis=0)))
    if k < 2:
        return np.zeros(features.shape[:2], np.uint8)
    model = KMeans(n_clusters=k, n_init=4, random_state=42).fit(pixels[::4])
    labels = model.predict(pixels)
    share = np.bincount(labels, minlength=k) / labels.size
    distance = np.linalg.norm(model.cluster_centers_ - model.cluster_centers_[share.argmax()], axis=1)
    target = int((distance * (1 - share)).argmax())
    return (labels == target).reshape(features.shape[:2]).astype(np.uint8) * 255
