from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ARTIFACT_MAP = {
    "hero-shield-3d": Path(
        r"C:\Users\prani\.gemini\antigravity\brain\013bea4a-2a78-49e9-b231-f39acd9ca2f8\hero_shield_3d_1796841887833.jpg"
    ),
    "ai-core-3d": Path(
        r"C:\Users\prani\.gemini\antigravity\brain\013bea4a-2a78-49e9-b231-f39acd9ca2f8\ai_core_3d_1796841882980.jpg"
    ),
    "vault-cart-3d": Path(
        r"C:\Users\prani\.gemini\antigravity\brain\013bea4a-2a78-49e9-b231-f39acd9ca2f8\vault_cart_3d_1796841884781.jpg"
    ),
    "wealth-coin-3d": Path(
        r"C:\Users\prani\.gemini\antigravity\brain\013bea4a-2a78-49e9-b231-f39acd9ca2f8\wealth_coin_3d_1796841884664.jpg"
    ),
}

OUT_DIR = Path("remotion-studio/public/nano-3d")


def key_studio_white(src_img: Image.Image) -> Image.Image:
    rgba = np.array(src_img.convert("RGBA"), dtype=np.uint8)
    h, w, _ = rgba.shape
    rgb = rgba[:, :, :3].astype(np.int32)

    min_c = rgb.min(axis=2)
    max_c = rgb.max(axis=2)
    chroma = max_c - min_c
    luma = (rgb[:, :, 0] * 299 + rgb[:, :, 1] * 587 + rgb[:, :, 2] * 114) // 1000

    # Treat light low-chroma studio floor shadows in the bottom band as background too
    yy = np.arange(h)[:, None]
    floor_shadow = (yy > int(h * 0.76)) & (luma >= 198) & (chroma <= 12)
    bg_candidate = ((luma >= 232) & (chroma <= 14)) | floor_shadow

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if bg_candidate[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if bg_candidate[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(1, h - 1):
        if bg_candidate[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if bg_candidate[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and bg_candidate[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.full((h, w), 255, dtype=np.uint8)
    pure_bg = visited & ((luma >= 240) | floor_shadow)
    alpha[pure_bg] = 0

    soft_bg = visited & (~pure_bg)
    alpha[soft_bg] = np.clip((240 - luma[soft_bg]) * 16, 0, 150).astype(np.uint8)

    # Smooth 1px perimeter anti-aliasing so edges float cleanly with zero white halo
    padded = np.pad(pure_bg, 1, mode="constant", constant_values=True)
    edge_ring = (
        padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    ) & (~visited) & (luma >= 224) & (chroma <= 18)
    alpha[edge_ring] = np.clip((242 - luma[edge_ring]) * 12, 32, 210).astype(np.uint8)

    # Zero tiny residual alpha speckles before tight bounding box crop
    alpha[alpha < 10] = 0
    rgba[:, :, 3] = alpha
    out = Image.fromarray(rgba, mode="RGBA")

    bbox = out.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        pad = 14
        out = out.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, src_path in ARTIFACT_MAP.items():
        if not src_path.exists():
            raise FileNotFoundError(f"Missing generated asset: {src_path}")
        raw_png = OUT_DIR / f"{name}.png"
        alpha_png = OUT_DIR / f"{name}-alpha.png"

        img = Image.open(src_path).convert("RGBA")
        img.save(raw_png, format="PNG")
        keyed = key_studio_white(img)
        keyed.save(alpha_png, format="PNG")
        # Report transparent corner % as sanity check
        arr = np.array(keyed)
        trans_pct = round(float((arr[:, :, 3] == 0).mean() * 100), 1)
        print(f"Processed {name}: raw={img.size} -> alpha={keyed.size} ({trans_pct}% transparent)")


if __name__ == "__main__":
    main()
