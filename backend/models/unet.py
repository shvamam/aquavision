import os
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
import torch
from torch import nn

SIZE = 256
CHECKPOINT_DIR = Path(os.getenv("CHECKPOINT_DIR", Path(__file__).resolve().parent.parent / "checkpoints"))

def block(i, o):
    return nn.Sequential(*[layer for c in (i, o) for layer in
        (nn.Conv2d(c, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True))])

class UNet(nn.Module):
    def __init__(self, base=32):
        super().__init__()
        ch = [base * 2**i for i in range(5)]
        self.down = nn.ModuleList([block(i, o) for i, o in zip([3] + ch[:-1], ch)])
        self.up = nn.ModuleList([nn.ConvTranspose2d(ch[i], ch[i - 1], 2, 2) for i in range(4, 0, -1)])
        self.dec = nn.ModuleList([block(ch[i], ch[i - 1]) for i in range(4, 0, -1)])
        self.head = nn.Conv2d(base, 1, 1)

    def forward(self, x):
        skips = []
        for i, layer in enumerate(self.down):
            x = layer(x if i == 0 else nn.functional.max_pool2d(x, 2))
            skips.append(x)
        for up, dec, skip in zip(self.up, self.dec, skips[-2::-1]):
            x = dec(torch.cat([skip, up(x)], 1))
        return self.head(x)

def to_tensor(bgr):
    rgb = cv2.cvtColor(cv2.resize(bgr, (SIZE, SIZE)), cv2.COLOR_BGR2RGB)
    return torch.from_numpy(rgb.astype(np.float32) / 255).permute(2, 0, 1)

def checkpoint(environment):
    """Satu model per domain: unet_river.pt dan unet_marine.pt."""
    return CHECKPOINT_DIR / f"unet_{environment}.pt"

@lru_cache(maxsize=2)
def load(path, mtime):
    model = UNet()
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return model.eval()

@torch.no_grad()
def predict(bgr, environment):
    path = checkpoint(environment)
    model = load(str(path), path.stat().st_mtime)
    prob = torch.sigmoid(model(to_tensor(bgr)[None]))[0, 0].numpy()
    return (cv2.resize(prob, bgr.shape[1::-1]) > 0.5).astype(np.uint8) * 255
