from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path
from typing import Iterable, Sequence

try:
    import cairo  # type: ignore  # noqa: F401
except ImportError:
    import cairocffi

    cairocffi.install_as_pycairo()

from PIL import Image, ImageDraw, ImageFont
from manim import *

from video_config import SCENES


ROOT = Path(__file__).resolve().parent
GENERATED_DIR = ROOT / "generated_text_v2"
SCREENSHOT_DIR = ROOT / "assets" / "screenshots"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def _first_font(env_name: str, candidates: Sequence[str]) -> str:
    configured = os.getenv(env_name)
    for raw in ([configured] if configured else []) + list(candidates):
        if raw and Path(raw).is_file():
            return str(Path(raw))
    raise RuntimeError(f"找不到字体，请通过 {env_name} 指定字体文件。")


FONT_REGULAR = _first_font(
    "MANIM_SC_FONT_REG",
    [
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ],
)
FONT_BOLD = _first_font(
    "MANIM_SC_FONT_BOLD",
    [
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ],
)
FONT_EMOJI = _first_font(
    "MANIM_EMOJI_FONT",
    [
        "C:/Windows/Fonts/seguiemj.ttf",
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
        "/System/Library/Fonts/Apple Color Emoji.ttc",
    ],
)
FONT_INDEX = int(os.getenv("MANIM_SC_TTC_INDEX", "0" if os.name == "nt" else "2"))


BG = "#F4F7FA"
PAPER = "#FFFFFF"
INK = "#14263D"
MUTED = "#60758A"
LINE = "#D7E1EA"
BLUE = "#1268C4"
BLUE_SOFT = "#E6F1FC"
TEAL = "#13857C"
TEAL_SOFT = "#E2F4F1"
CORAL = "#D85A47"
CORAL_SOFT = "#FBE9E5"
GOLD = "#B88413"
GOLD_SOFT = "#FCF2D8"
VIOLET = "#7157B7"
VIOLET_SOFT = "#EEEAF9"
GREEN = "#238454"
GREEN_SOFT = "#E5F3EA"
RED = "#C63F51"
RED_SOFT = "#F9E7EA"
GRAY = "#8795A3"


config.background_color = BG
config.frame_width = 14.222222
config.frame_height = 8.0
config.tex_dir = os.getenv("MANIM_TEX_DIR", str(ROOT / "media" / "tex_cache" / "v2_shared"))


def _rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    raw = hex_color.removeprefix("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    index = FONT_INDEX if Path(path).suffix.lower() in {".ttc", ".otc"} else 0
    return ImageFont.truetype(path, size, index=index)


def _render_cn(
    text: str,
    *,
    size: int,
    color: str,
    bold: bool,
    align: str,
    spacing: int,
    padding: int = 24,
) -> Path:
    key = repr(("cn-v2", text, size, color, bold, align, spacing, padding))
    path = GENERATED_DIR / f"{hashlib.sha1(key.encode('utf-8')).hexdigest()}.png"
    if path.exists():
        return path

    font = _font(FONT_BOLD if bold else FONT_REGULAR, size)
    probe = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(probe)
    box = draw.multiline_textbbox(
        (0, 0), text, font=font, spacing=spacing, align=align
    )
    width = max(1, math.ceil(box[2] - box[0] + padding * 2))
    height = max(1, math.ceil(box[3] - box[1] + padding * 2))
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.multiline_text(
        (padding - box[0], padding - box[1]),
        text,
        font=font,
        fill=_rgba(color),
        spacing=spacing,
        align=align,
    )
    image.save(path)
    return path


def cn(
    text: str,
    *,
    h: float = 0.42,
    color: str = INK,
    bold: bool = False,
    align: str = "left",
    max_width: float | None = None,
    font_size: int = 78,
) -> ImageMobject:
    raster_size = max(96, font_size * 3)
    path = _render_cn(
        text,
        size=raster_size,
        color=color,
        bold=bold,
        align=align,
        spacing=max(8, raster_size // 5),
    )
    mob = ImageMobject(str(path))
    mob.set_resampling_algorithm(RESAMPLING_ALGORITHMS["cubic"])
    mob.scale_to_fit_height(h)
    if max_width is not None and mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def _render_emoji(value: str, *, size: int = 512) -> Path:
    key = repr(("emoji-v2", value, size, FONT_EMOJI))
    path = GENERATED_DIR / f"emoji_{hashlib.sha1(key.encode('utf-8')).hexdigest()}.png"
    if path.exists():
        return path

    font = _font(FONT_EMOJI, size)
    probe = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(probe)
    box = draw.textbbox((0, 0), value, font=font, embedded_color=True)
    padding = max(18, size // 14)
    width = max(1, math.ceil(box[2] - box[0] + padding * 2))
    height = max(1, math.ceil(box[3] - box[1] + padding * 2))
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.text(
        (padding - box[0], padding - box[1]),
        value,
        font=font,
        embedded_color=True,
    )
    image.save(path)
    return path


def emoji(value: str, *, h: float = 0.9) -> ImageMobject:
    mob = ImageMobject(str(_render_emoji(value)))
    mob.set_resampling_algorithm(RESAMPLING_ALGORITHMS["cubic"])
    mob.scale_to_fit_height(h)
    return mob


def latex(
    source: str,
    *,
    h: float = 0.52,
    color: str = INK,
    max_width: float = 12.4,
) -> MathTex:
    mob = MathTex(rf"\displaystyle {source}", color=color)
    mob.scale_to_fit_height(h)
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def flat_panel(
    width: float,
    height: float,
    *,
    fill: str = PAPER,
    stroke: str = LINE,
    radius: float = 0.12,
) -> RoundedRectangle:
    return RoundedRectangle(
        width=width,
        height=height,
        corner_radius=radius,
        fill_color=fill,
        fill_opacity=1,
        stroke_color=stroke,
        stroke_width=1.5,
    )


def pill(
    text: str,
    *,
    fill: str = BLUE_SOFT,
    color: str = BLUE,
    height: float = 0.48,
) -> Group:
    label = cn(text, h=height * 0.48, bold=True, color=color, font_size=56)
    background = RoundedRectangle(
        width=label.width + 0.38,
        height=height,
        corner_radius=height * 0.45,
        fill_color=fill,
        fill_opacity=1,
        stroke_color=color,
        stroke_opacity=0.22,
        stroke_width=1.1,
    )
    label.move_to(background)
    return Group(background, label)


def title_block(title: str, kicker: str | None = None, accent: str = BLUE) -> Group:
    title_m = cn(title, h=0.56, bold=True, max_width=12.3, font_size=92)
    if kicker is None:
        group = Group(title_m)
    else:
        kicker_m = cn(kicker, h=0.25, bold=True, color=accent, font_size=54)
        group = Group(kicker_m, title_m).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
    group.to_edge(UP, buff=0.48).to_edge(LEFT, buff=0.62)
    return group


def labeled_emoji(
    icon: str,
    label: str,
    *,
    emoji_h: float = 0.9,
    label_h: float = 0.28,
    color: str = INK,
) -> Group:
    image = emoji(icon, h=emoji_h)
    text = cn(label, h=label_h, bold=True, color=color, font_size=58)
    return Group(image, text).arrange(DOWN, buff=0.10)


def screenshot_paths(prefix: str) -> list[Path]:
    extensions = {".png", ".jpg", ".jpeg", ".webp"}
    return sorted(
        path
        for path in SCREENSHOT_DIR.glob(f"{prefix}*")
        if path.is_file() and path.suffix.lower() in extensions
    )


def media_placeholder(
    width: float,
    height: float,
    *,
    label: str,
    filename: str,
) -> Group:
    background = flat_panel(width, height, fill="#E9EEF3", stroke="#9BACBC")
    top = cn(label, h=0.34, bold=True, align="center", max_width=width - 0.5)
    name = cn(filename, h=0.22, color=MUTED, align="center", max_width=width - 0.5)
    icon = emoji("🖼️", h=0.62)
    contents = Group(icon, top, name).arrange(DOWN, buff=0.20).move_to(background)
    outline = DashedVMobject(
        background.copy().set_fill(opacity=0), num_dashes=40, dashed_ratio=0.55
    )
    outline.set_stroke("#8699AB", width=1.7)
    return Group(background, outline, contents)


def framed_media(
    path: Path | None,
    width: float,
    height: float,
    *,
    label: str,
    filename: str,
) -> Group:
    if path is None:
        return media_placeholder(width, height, label=label, filename=filename)

    background = flat_panel(width, height, fill=PAPER, stroke=LINE)
    image = ImageMobject(str(path))
    image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["cubic"])
    max_w = width - 0.18
    max_h = height - 0.18
    if image.width / image.height > max_w / max_h:
        image.scale_to_fit_width(max_w)
    else:
        image.scale_to_fit_height(max_h)
    image.move_to(background)
    border = background.copy().set_fill(opacity=0).set_stroke(LINE, width=1.5)
    return Group(background, image, border)


def media_row(
    prefix: str,
    *,
    count: int,
    width: float,
    height: float,
    label: str,
) -> Group:
    paths = screenshot_paths(prefix)
    items = Group(
        *[
            framed_media(
                paths[index] if index < len(paths) else None,
                width,
                height,
                label=label,
                filename=f"{prefix}{index + 1:02d}.png",
            )
            for index in range(count)
        ]
    )
    return items.arrange(RIGHT, buff=0.28)


def arrow_between(
    start: Mobject | Iterable[float],
    end: Mobject | Iterable[float],
    *,
    color: str = BLUE,
    buff: float = 0.18,
    width: float = 4.0,
) -> Arrow:
    start_point = start.get_center() if isinstance(start, Mobject) else start
    end_point = end.get_center() if isinstance(end, Mobject) else end
    return Arrow(
        start_point,
        end_point,
        buff=buff,
        color=color,
        stroke_width=width,
        max_tip_length_to_length_ratio=0.16,
    )


def line_legend(label: str, color: str) -> Group:
    swatch = Line(ORIGIN, RIGHT * 0.50, color=color, stroke_width=6)
    text = cn(label, h=0.25, color=color, bold=True, font_size=54)
    return Group(swatch, text).arrange(RIGHT, buff=0.13)


class VideoScene(Scene):
    def setup(self) -> None:
        self.camera.background_color = BG
        background = Rectangle(
            width=config.frame_width,
            height=config.frame_height,
            fill_color=BG,
            fill_opacity=1,
            stroke_opacity=0,
        )
        scene_name = self.__class__.__name__
        try:
            index = SCENES.index(scene_name)
        except ValueError:
            index = 0

        base_line = Line(
            LEFT * 6.65 + UP * 3.74,
            RIGHT * 6.65 + UP * 3.74,
            color=LINE,
            stroke_width=1.2,
        )
        progress = Line(
            LEFT * 6.65 + UP * 3.74,
            LEFT * 6.65
            + UP * 3.74
            + RIGHT * (13.3 * (index + 1) / len(SCENES)),
            color=BLUE,
            stroke_width=3.0,
        )
        page = cn(
            f"{index + 1:02d} / {len(SCENES):02d}",
            h=0.20,
            color=MUTED,
            bold=True,
            font_size=48,
        ).to_corner(UR, buff=0.28).shift(DOWN * 0.15)
        self.chrome = Group(base_line, progress, page)
        self.add(background, self.chrome)

    def hold(self, seconds: float = 0.85) -> None:
        self.wait(seconds)


def brace_label(
    target: Mobject,
    label: str,
    *,
    direction=DOWN,
    color: str = MUTED,
) -> Group:
    brace = Brace(target, direction=direction, color=color)
    text = cn(label, h=0.24, color=color, bold=True, font_size=52)
    text.next_to(brace, direction, buff=0.08)
    return Group(brace, text)
