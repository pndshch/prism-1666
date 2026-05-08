#!/usr/bin/env python3
"""Capture Newton's Prism 1666 across stages 2 → 5 as a GIF."""
import os, subprocess, time
from pathlib import Path
from PIL import Image

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
URL = "http://127.0.0.1:8667"
OUT_DIR = Path("/tmp/prism-frames")
OUT_DIR.mkdir(exist_ok=True)
for f in OUT_DIR.glob("*.png"):
    f.unlink()

W, H = 420, 800
TARGET_W, TARGET_H = 280, 540

# (stage, frac) — f ∈ [0,1] is a within-stage parametric for animation
SCENES = [
    # Stage 2: prism rises into the beam (rainbow forms)
    (2, 0.00), (2, 0.30), (2, 0.60), (2, 0.85), (2, 1.00), (2, 1.00),
    # Stage 3: card slit slides to pick different colors
    (3, 0.00), (3, 0.35), (3, 0.70), (3, 1.00),
    # Stage 4: recombination to white
    (4, 0.50), (4, 1.00), (4, 1.00),
    # Stage 5: free play — extra prism orbits
    (5, 0.00), (5, 0.25), (5, 0.50), (5, 0.75),
]


def shoot(idx, stage, f):
    out = OUT_DIR / f"frame-{idx:03d}.png"
    cmd = [
        CHROME, "--headless=new",
        f"--window-size={W},{H}",
        "--hide-scrollbars",
        "--disable-gpu", "--no-sandbox",
        f"--screenshot={out}",
        "--virtual-time-budget=1500",
        "--run-all-compositor-stages-before-draw",
        f"{URL}/?gif={stage}&f={f:.3f}&t={idx}",
    ]
    subprocess.run(cmd, capture_output=True, timeout=30)
    return out.exists()


def main():
    for i, (stage, f) in enumerate(SCENES):
        ok = shoot(i, stage, f)
        print(f"  frame {i:02d}: stage={stage} f={f:.2f} {'ok' if ok else 'FAIL'}")

    frames = sorted(OUT_DIR.glob("frame-*.png"))
    if not frames:
        print("No frames captured!")
        return

    images = []
    for fp in frames:
        im = Image.open(fp).convert("RGB")
        crop = im.crop((0, 0, min(im.width, W - 30), min(im.height, H - 30)))
        crop = crop.resize((TARGET_W, TARGET_H), Image.LANCZOS)
        images.append(crop)

    # Pick a high-rainbow frame for palette source (stage 2 final)
    palette_src = images[4] if len(images) > 4 else images[0]
    palette_img = palette_src.quantize(colors=64, method=Image.Quantize.FASTOCTREE)
    pframes = [im.quantize(palette=palette_img, dither=Image.Dither.NONE) for im in images]

    out_gif = Path(__file__).parent / "prism-1666.gif"
    pframes[0].save(
        out_gif,
        save_all=True,
        append_images=pframes[1:],
        duration=400,
        loop=0,
        optimize=True,
        disposal=2,
    )
    sz = out_gif.stat().st_size // 1024
    print(f"Saved {out_gif} ({sz} KB, {len(images)} frames)")


if __name__ == "__main__":
    main()
