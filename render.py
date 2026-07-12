from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from video_config import SCENE_FILE, SCENES

ROOT = Path(__file__).resolve().parent

SCREENSHOT_DIR = ROOT / "assets" / "screenshots"
ASSET_REQUIREMENTS = {
    "S02_SteamComments": [("steam_machine_comment_", 3)],
    "S03_SonyAnnouncement": [("sony_announcement", 1)],
    "S04_PlayerReactions": [
        ("sony_reaction_", 1),
        ("rights_reaction_", 1),
        ("poor_toy_reaction_", 1),
    ],
}

QUALITY = {
    "draft": ("854,480", "15"),
    "preview": ("1280,720", "24"),
    "final": ("1920,1080", "30"),
    "4k": ("3840,2160", "30"),
}


def asset_count(prefix: str) -> int:
    extensions = {".png", ".jpg", ".jpeg", ".webp"}
    return sum(
        1
        for path in SCREENSHOT_DIR.glob(f"{prefix}*")
        if path.is_file() and path.suffix.lower() in extensions
    )


def missing_assets(selected: list[str]) -> list[str]:
    missing: list[str] = []
    for scene in selected:
        for prefix, minimum in ASSET_REQUIREMENTS.get(scene, []):
            found = asset_count(prefix)
            if found < minimum:
                missing.append(f"{scene}: {prefix}* 需要至少 {minimum} 张，当前 {found} 张")
    return missing


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quality", choices=QUALITY, default="preview")
    parser.add_argument("--scene", action="append", choices=SCENES)
    parser.add_argument("--still", action="store_true", help="只保存每个场景最后一帧")
    parser.add_argument("--transparent", action="store_true")
    parser.add_argument("--open", action="store_true", dest="open_output")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--check-assets", action="store_true", help="检查截图素材后退出")
    args = parser.parse_args()

    resolution, fps = QUALITY[args.quality]
    selected = args.scene or SCENES
    absent = missing_assets(selected)
    if args.check_assets:
        if absent:
            print("截图素材尚未齐全：")
            for item in absent:
                print(f"- {item}")
            raise SystemExit(1)
        print("截图素材检查通过。")
        return
    if args.quality in {"final", "4k"} and absent:
        details = "\n".join(f"- {item}" for item in absent)
        raise SystemExit(f"最终质量禁止使用占位图，请先补齐：\n{details}")
    if absent:
        print("预览将使用素材占位图：")
        for item in absent:
            print(f"- {item}")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")

    base = [
        sys.executable,
        "-m",
        "manim",
        "--disable_caching",
        "--renderer",
        "cairo",
        "--resolution",
        resolution,
        "--frame_rate",
        fps,
    ]
    if args.still:
        base.append("--save_last_frame")
    if args.transparent:
        base.append("--transparent")
    if args.open_output:
        base.append("--preview")

    # 单场景逐个启动，方便失败后定位；--jobs > 1 时可并行。
    commands = [(scene, base + [str(ROOT / SCENE_FILE), scene]) for scene in selected]

    def run(item: tuple[str, list[str]]) -> None:
        scene, command = item
        job_env = env.copy()
        # Manim cleans its TeX work directory after every formula. Give every
        # scene an isolated cache so parallel Windows renders cannot race.
        job_env["MANIM_TEX_DIR"] = str(ROOT / "media" / "tex_cache" / scene)
        subprocess.run(command, cwd=ROOT, env=job_env, check=True)

    if args.jobs <= 1:
        for item in commands:
            run(item)
        return

    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        list(executor.map(run, commands))


if __name__ == "__main__":
    main()
