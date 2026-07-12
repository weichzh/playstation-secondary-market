from __future__ import annotations

import argparse
import math
from pathlib import Path

import av
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent


def newest_video(scene: str, quality: str) -> Path:
    candidates = [
        path
        for path in ROOT.rglob(f"{scene}.mp4")
        if quality in path.parts and "partial_movie_files" not in path.parts
    ]
    if not candidates:
        raise FileNotFoundError(scene)
    return max(candidates, key=lambda path: path.stat().st_mtime)


def sample_frames(path: Path, count: int) -> list[Image.Image]:
    container = av.open(str(path))
    frames = [frame.to_image().convert("RGB") for frame in container.decode(video=0)]
    container.close()
    if not frames:
        raise ValueError(f"视频没有画面：{path}")
    if count == 1:
        indices = [len(frames) - 1]
    else:
        positions = [0.15 + 0.84 * index / (count - 1) for index in range(count)]
        indices = [round((len(frames) - 1) * position) for position in positions]
    return [frames[index] for index in indices]


def contact_sheet(scene: str, frames: list[Image.Image], output: Path) -> None:
    thumb_w = 640
    thumb_h = round(frames[0].height * thumb_w / frames[0].width)
    label_h = 42
    columns = 2
    rows = math.ceil(len(frames) / columns)
    sheet = Image.new("RGB", (thumb_w * columns, (thumb_h + label_h) * rows), "#E6EBF0")
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
    draw = ImageDraw.Draw(sheet)
    for index, frame in enumerate(frames):
        thumb = frame.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = (index % 2) * thumb_w
        y = (index // 2) * (thumb_h + label_h)
        sheet.paste(thumb, (x, y))
        draw.text((x + 12, y + thumb_h + 7), f"{scene} · sample {index + 1}", fill="#14263D", font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", nargs="+")
    parser.add_argument("--quality", default="480p15")
    parser.add_argument("--count", type=int, default=4)
    parser.add_argument("--output-dir", default="tmp_validation/v2_contacts")
    args = parser.parse_args()

    output_dir = ROOT / args.output_dir
    for scene in args.scene:
        video = newest_video(scene, args.quality)
        output = output_dir / f"{scene}.png"
        contact_sheet(scene, sample_frames(video, args.count), output)
        print(output)


if __name__ == "__main__":
    main()
