#!/usr/bin/env python3
"""Remove backgrounds and normalize car subject scale across all vehicle images."""

import io
import os
from PIL import Image
from rembg import remove

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "cars")
CANVAS_W, CANVAS_H = 960, 600
FILL_RATIO = 0.80

# car title -> source filename in BASE
CAR_SOURCES = {
    "沃尔沃 XC60": "沃尔沃XC60.png",
    "特斯拉 Model 3": "特斯拉 model 3.png",
    "雷克萨斯 RZ": "雷克萨斯RZ.png",
    "宝马 X1": "宝马X1.png",
    "凯迪拉克 CT6": "凯迪拉克CT6.png",
    "沃尔沃 S60": "沃尔沃S60.png",
    "奥迪 AL3": "奥迪AL3.png",
    "宝马 1系": "宝马 1系.png",
    "宝马 2系": "宝马2系.png",
    "本田雅阁": "本田雅阁.png",
    "丰田亚洲龙": "丰田亚洲龙.png",
    "丰田凯美瑞": "丰田凯美瑞.webp",
    "奥迪 A3": "奥迪A3.png",
    "大众帕萨特": "大众帕萨特.png",
    "红旗 H5": "红旗H5.png",
    "日产天籁": "日产天籁.webp",
    "奥迪 A3L": "奥迪A3L.png",
    "MINI": "MINI.webp",
    "奔驰 A级": "奔驰A级 .png",
    "宝马 3系": "宝马3系.png",
    "凯迪拉克 CT5": "凯迪拉克CT5.png",
    "丰田雷凌": "丰田雷凌.png",
}


def output_name(title: str) -> str:
    safe = title.replace(" ", "")
    return f"{safe}.png"


def corners_mostly_transparent(im: Image.Image) -> bool:
    im = im.convert("RGBA")
    w, h = im.size
    pts = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2)]
    transparent = sum(1 for p in pts if im.getpixel(p)[3] < 40)
    return transparent >= 4


def remove_background(path: str) -> Image.Image:
    with open(path, "rb") as f:
        raw = f.read()
    out = remove(raw)
    return Image.open(io.BytesIO(out)).convert("RGBA")


def normalize_subject(im: Image.Image) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im

    cropped = im.crop(bbox)
    cw, ch = cropped.size
    target_w = CANVAS_W * FILL_RATIO
    target_h = CANVAS_H * FILL_RATIO
    scale = min(target_w / cw, target_h / ch)
    new_w = max(1, int(cw * scale))
    new_h = max(1, int(ch * scale))
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    x = (CANVAS_W - new_w) // 2
    y = (CANVAS_H - new_h) // 2
    canvas.paste(resized, (x, y), resized)
    return canvas


def process_one(title: str, src_name: str) -> str:
    src_path = os.path.join(BASE, src_name)
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"{title}: missing source {src_name}")

    im = Image.open(src_path).convert("RGBA")
    if not corners_mostly_transparent(im):
        print(f"  rembg: {src_name}")
        im = remove_background(src_path)
    else:
        print(f"  skip rembg (already transparent): {src_name}")

    im = normalize_subject(im)
    out_path = os.path.join(OUT_DIR, output_name(title))
    im.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for title, src in CAR_SOURCES.items():
        print(f"Processing {title} <- {src}")
        out = process_one(title, src)
        im = Image.open(out)
        alpha = sum(1 for p in im.getdata() if p[3] < 128)
        total = im.size[0] * im.size[1]
        print(f"  -> {os.path.basename(out)} ({100 * alpha / total:.1f}% transparent)")
    print("Done.")


if __name__ == "__main__":
    main()
