"""python -m models.train --data datasets/processed/river --environment river"""
import argparse, random
from pathlib import Path
import cv2
import torch
from torch.utils.data import DataLoader, Dataset
from models.unet import SIZE, UNet, checkpoint, to_tensor

class Masks(Dataset):
    def __init__(self, root, names, augment=False):
        self.root, self.names, self.augment = Path(root), names, augment
    def __len__(self):
        return len(self.names)
    def __getitem__(self, i):
        image = cv2.imread(str(self.root / "images" / self.names[i]))
        mask = cv2.imread(str(self.root / "masks" / self.names[i]), cv2.IMREAD_GRAYSCALE)
        if self.augment and random.random() < 0.5:
            image, mask = cv2.flip(image, 1), cv2.flip(mask, 1)
        mask = cv2.resize(mask, (SIZE, SIZE), interpolation=cv2.INTER_NEAREST)
        return to_tensor(image), torch.from_numpy((mask > 127).astype("float32"))[None]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--environment", choices=["river", "marine"], required=True)
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--batch", type=int, default=8)
    a = p.parse_args()
    names = sorted(f.name for f in Path(a.data, "images").glob("*.png"))
    if len(names) < 5:
        raise SystemExit("Minimal 5 pasangan gambar dan mask")
    random.Random(42).shuffle(names)
    cut = max(1, len(names) // 5)
    train = DataLoader(Masks(a.data, names[cut:], True), a.batch, shuffle=True)
    val = DataLoader(Masks(a.data, names[:cut]), a.batch)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = UNet().to(device)
    opt = torch.optim.Adam(model.parameters(), 1e-3)
    best = -1.0
    path = checkpoint(a.environment)
    path.parent.mkdir(exist_ok=True)
    for epoch in range(a.epochs):
        model.train()
        for x, y in train:
            x, y = x.to(device), y.to(device)
            out = model(x)
            prob = out.sigmoid()
            dice = 1 - (2 * (prob * y).sum() + 1) / (prob.sum() + y.sum() + 1)
            loss = torch.nn.functional.binary_cross_entropy_with_logits(out, y) + dice
            opt.zero_grad(); loss.backward(); opt.step()
        model.eval()
        inter = union = 0
        with torch.no_grad():
            for x, y in val:
                pred, truth = model(x.to(device)) > 0, y.to(device) > 0.5
                inter += (pred & truth).sum().item()
                union += (pred | truth).sum().item()
        iou = inter / union if union else 0.0
        print(f"epoch {epoch + 1}: loss {loss.item():.4f}, val IoU {iou:.4f}")
        if iou > best:
            best = iou
            torch.save(model.state_dict(), path)
    print(f"Checkpoint terbaik (val IoU {best:.4f}): {path}")

if __name__ == "__main__":
    main()
