from __future__ import annotations

import argparse
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

from video_config import SCENES

ROOT = Path(__file__).resolve().parent
QUALITY_FOLDERS = {
    "draft": "480p15",
    "preview": "720p24",
    "final": "1080p30",
    "4k": "2160p30",
}


def newest_video(scene: str, quality_folder: str) -> Path:
    candidates = [
        path
        for path in ROOT.rglob(f"{scene}.mp4")
        if "partial_movie_files" not in path.parts and quality_folder in path.parts
    ]
    if not candidates:
        raise FileNotFoundError(
            f"找不到 {quality_folder}/{scene}.mp4；请先用对应质量运行 render.py。"
        )
    return max(candidates, key=lambda path: path.stat().st_mtime)


def concat_with_pyav(videos: list[Path], output: Path) -> None:
    """Decode and re-encode with bundled FFmpeg libraries when no CLI exists."""
    import av

    probe = av.open(str(videos[0]))
    first = probe.streams.video[0]
    width, height = first.width, first.height
    rate = first.average_rate
    probe.close()
    if rate is None:
        raise ValueError("无法识别输入视频帧率。")

    output.parent.mkdir(parents=True, exist_ok=True)
    destination = av.open(str(output), mode="w")
    out_stream = destination.add_stream("libx264", rate=rate)
    out_stream.width = width
    out_stream.height = height
    out_stream.pix_fmt = "yuv420p"
    out_stream.options = {"crf": "18", "preset": "slow"}
    frame_time_base = Fraction(rate.denominator, rate.numerator)
    out_stream.time_base = frame_time_base
    frame_number = 0

    try:
        for index, video in enumerate(videos, start=1):
            source = av.open(str(video))
            in_stream = source.streams.video[0]
            if (in_stream.width, in_stream.height) != (width, height):
                source.close()
                raise ValueError(f"分辨率不一致：{video.name}")
            print(f"[{index:02d}/{len(videos):02d}] {video.name}")
            for frame in source.decode(video=0):
                frame = frame.reformat(width=width, height=height, format="yuv420p")
                frame.pts = frame_number
                frame.time_base = frame_time_base
                frame_number += 1
                for packet in out_stream.encode(frame):
                    destination.mux(packet)
            source.close()
        for packet in out_stream.encode():
            destination.mux(packet)
    finally:
        destination.close()


def concat_with_ffmpeg(videos: list[Path], output: Path, reencode: bool) -> None:
    manifest = ROOT / "concat.txt"
    manifest.write_text(
        "\n".join(f"file '{path.as_posix()}'" for path in videos) + "\n",
        encoding="utf-8",
    )
    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(manifest)]
    if reencode:
        command += ["-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p"]
    else:
        command += ["-c", "copy"]
    command.append(str(output))
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="实体盘死了_索尼会赚吗_Manim.mp4")
    parser.add_argument("--quality", choices=QUALITY_FOLDERS, default="final")
    parser.add_argument("--reencode", action="store_true")
    args = parser.parse_args()

    videos = [newest_video(scene, QUALITY_FOLDERS[args.quality]) for scene in SCENES]
    output = ROOT / args.output
    if shutil.which("ffmpeg"):
        concat_with_ffmpeg(videos, output, args.reencode)
    else:
        print("未找到 ffmpeg 命令，改用 PyAV 合并并重新编码。")
        concat_with_pyav(videos, output)
    print(f"输出：{output}")


if __name__ == "__main__":
    main()
