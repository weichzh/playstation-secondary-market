from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path
from typing import Iterable

try:
    import cairo  # type: ignore  # noqa: F401
except ImportError:
    import cairocffi
    cairocffi.install_as_pycairo()

from PIL import Image, ImageDraw, ImageFont
import numpy as np
from manim import *

# -----------------------------------------------------------------------------
# Project-wide visual system
# -----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "generated_text"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

def _find_font(env_name: str, candidates: list[str]) -> str:
    env_value = os.getenv(env_name)
    paths = ([env_value] if env_value else []) + candidates
    for raw in paths:
        if raw and Path(raw).expanduser().is_file():
            return str(Path(raw).expanduser())
    raise RuntimeError(
        f"找不到简体中文字体。请设置环境变量 {env_name}，指向 Noto Sans CJK SC / Source Han Sans SC 字体文件。"
    )


FONT_REG = _find_font(
    "MANIM_SC_FONT_REG",
    [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJKsc-Regular.otf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/source-han-sans/SourceHanSansSC-Regular.otf",
        "/System/Library/Fonts/PingFang.ttc",
        "C:/Windows/Fonts/msyh.ttc",
    ],
)
FONT_BOLD = _find_font(
    "MANIM_SC_FONT_BOLD",
    [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJKsc-Bold.otf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/source-han-sans/SourceHanSansSC-Bold.otf",
        "/System/Library/Fonts/PingFang.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/msyh.ttc",
    ],
)
# Microsoft YaHei's Windows TTC exposes only two faces; index 0 is the regular
# Simplified-Chinese face. Noto CJK TTCs on Unix keep the original index 2.
FONT_INDEX_SC = int(os.getenv("MANIM_SC_TTC_INDEX", "0" if os.name == "nt" else "2"))

BG = "#F7F9FC"
PAPER = "#FFFFFF"
INK = "#102A43"
MUTED = "#66788A"
LINE = "#D7E0EA"
BLUE = "#006FCD"
BLUE_L = "#E5F2FC"
TEAL = "#008B82"
TEAL_L = "#E2F5F1"
ORANGE = "#E56A35"
ORANGE_L = "#FCEBE4"
RED = "#D64555"
RED_L = "#FBE8EB"
YELLOW = "#D7A928"
YELLOW_L = "#FCF4D8"
PURPLE = "#6E56CF"
PURPLE_L = "#EEEAFB"
GREEN = "#168653"
GREEN_L = "#E4F3EA"
WHITE = "#FFFFFF"

DEFAULT_PAUSE = 1.05
SHORT_PAUSE = 0.60
TEXT_RENDER_SCALE = 3

config.background_color = BG
config.frame_width = 14.222222
config.frame_height = 8.0
config.tex_dir = os.getenv("MANIM_TEX_DIR", str(ROOT / "media" / "tex_cache" / "shared"))


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _render_text_png(
    text: str,
    *,
    font_size: int = 64,
    color: str = INK,
    bold: bool = False,
    align: str = "left",
    spacing: int | None = None,
    padding: int = 18,
    stroke_width: int = 0,
    stroke_fill: str | None = None,
) -> Path:
    """Render text with the Simplified-Chinese face of Noto Sans CJK."""
    key = repr((text, font_size, color, bold, align, spacing, padding, stroke_width, stroke_fill))
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()
    out = ASSET_DIR / f"{digest}.png"
    if out.exists():
        return out

    font_path = FONT_BOLD if bold else FONT_REG
    font_index = FONT_INDEX_SC if Path(font_path).suffix.lower() == ".ttc" else 0
    font = ImageFont.truetype(font_path, font_size, index=font_index)
    if spacing is None:
        spacing = max(4, int(font_size * 0.22))
    dummy = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(dummy)
    bbox = draw.multiline_textbbox(
        (0, 0),
        text,
        font=font,
        spacing=spacing,
        align=align,
        stroke_width=stroke_width,
    )
    w = int(max(1, math.ceil(bbox[2] - bbox[0] + padding * 2)))
    h = int(max(1, math.ceil(bbox[3] - bbox[1] + padding * 2)))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fill = _hex_to_rgb(color) + (255,)
    stroke = _hex_to_rgb(stroke_fill or color) + (255,)
    draw.multiline_text(
        (padding - bbox[0], padding - bbox[1]),
        text,
        font=font,
        fill=fill,
        spacing=spacing,
        align=align,
        stroke_width=stroke_width,
        stroke_fill=stroke,
    )
    img.save(out)
    return out


def tx(
    text: str,
    *,
    h: float = 0.45,
    color: str = INK,
    bold: bool = False,
    align: str = "left",
    font_size: int = 72,
    max_width: float | None = None,
) -> ImageMobject:
    # Render well above delivery resolution so Chinese copy stays crisp at 4K.
    raster_size = max(48, int(font_size * TEXT_RENDER_SCALE))
    mob = ImageMobject(
        str(_render_text_png(text, font_size=raster_size, color=color, bold=bold, align=align))
    )
    mob.set_resampling_algorithm(RESAMPLING_ALGORITHMS["cubic"])
    mob.scale_to_fit_height(h)
    if max_width is not None and mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def formula(
    tex: str,
    *,
    h: float = 0.55,
    color: str = INK,
    bold: bool = False,
    max_width: float = 12.2,
) -> MathTex:
    """Create a real, vector LaTeX formula instead of a raster text imitation."""
    has_cjk = any("\u3400" <= char <= "\u9fff" for char in tex)
    mob = MathTex(
        rf"\displaystyle {tex}",
        tex_template=TexTemplateLibrary.ctex if has_cjk else TexTemplateLibrary.default,
        color=color,
    )
    mob.scale_to_fit_height(h)
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    if bold:
        mob.set_stroke(color=color, width=0.22, opacity=1)
    return mob


def card(
    width: float,
    height: float,
    *,
    fill: str = PAPER,
    stroke: str = LINE,
    radius: float = 0.18,
    shadow: bool = True,
) -> VGroup:
    rect = RoundedRectangle(
        corner_radius=min(radius, 0.14),
        width=width,
        height=height,
        fill_color=fill,
        fill_opacity=1,
        stroke_color=stroke,
        stroke_width=1.6,
    )
    if not shadow:
        return Group(rect)
    sh = rect.copy().set_fill("#49647A", opacity=0.08).set_stroke(opacity=0)
    sh.shift(DOWN * 0.07 + RIGHT * 0.05)
    return Group(sh, rect)


def chip(text: str, *, fill: str = BLUE_L, color: str = BLUE, width: float | None = None) -> VGroup:
    t = tx(text, h=0.30, color=color, bold=True, font_size=58)
    w = width if width is not None else t.width + 0.42
    r = RoundedRectangle(
        width=w,
        height=0.56,
        corner_radius=0.22,
        fill_color=fill,
        fill_opacity=1,
        stroke_color=color,
        stroke_opacity=0.25,
        stroke_width=1.2,
    )
    t.move_to(r)
    return Group(r, t)


def section_title(title: str, kicker: str | None = None, accent: str = BLUE) -> VGroup:
    bar = RoundedRectangle(width=0.10, height=0.82, corner_radius=0.04, fill_color=accent, fill_opacity=1, stroke_opacity=0)
    title_m = tx(title, h=0.58, bold=True, color=INK, font_size=82, max_width=11.7)
    row = Group(bar, title_m).arrange(RIGHT, buff=0.24, aligned_edge=DOWN)
    if kicker:
        k = tx(kicker, h=0.28, color=accent, bold=True, font_size=54)
        out = Group(k, row).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
    else:
        out = row
    out.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.55)
    return out


def media_placeholder(width: float, height: float, label: str, index: str) -> VGroup:
    base = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.18,
        fill_color="#EEEAE2",
        fill_opacity=1,
        stroke_color=MUTED,
        stroke_width=2,
    )
    dashed = DashedVMobject(base.copy().set_fill(opacity=0), num_dashes=36, dashed_ratio=0.55)
    cross1 = Line(base.get_corner(UL), base.get_corner(DR), color="#C6BFB3", stroke_width=1.5)
    cross2 = Line(base.get_corner(UR), base.get_corner(DL), color="#C6BFB3", stroke_width=1.5)
    tag = chip(f"INSERT {index}", fill=YELLOW_L, color="#8C6714")
    tag.scale(0.86).move_to(base.get_corner(UL) + RIGHT * (tag.width / 2 + 0.18) + DOWN * 0.35)
    lab = tx(label, h=0.38, color=MUTED, bold=True, align="center", font_size=58).move_to(base)
    return Group(base, dashed, cross1, cross2, tag, lab)


def disc_icon(radius: float = 0.65, *, color: str = BLUE, fill: str = BLUE_L) -> VGroup:
    outer = Circle(radius=radius, fill_color=fill, fill_opacity=1, stroke_color=color, stroke_width=3)
    ring = Circle(radius=radius * 0.66, stroke_color=color, stroke_opacity=0.28, stroke_width=2)
    hole = Circle(radius=radius * 0.18, fill_color=BG, fill_opacity=1, stroke_color=color, stroke_width=2)
    shine = Arc(radius=radius * 0.82, start_angle=0.45, angle=0.85, color=WHITE, stroke_width=5).shift(UP * 0.02)
    return Group(outer, ring, hole, shine)


def person_icon(label: str, *, color: str = BLUE, scale: float = 1.0) -> VGroup:
    head = Circle(radius=0.22, fill_color=color, fill_opacity=1, stroke_opacity=0)
    body = RoundedRectangle(width=0.72, height=0.72, corner_radius=0.28, fill_color=color, fill_opacity=1, stroke_opacity=0)
    body.next_to(head, DOWN, buff=0.05)
    lab = tx(label, h=0.27, bold=True, color=color, font_size=56).next_to(body, DOWN, buff=0.13)
    return Group(head, body, lab).scale(scale)


def laptop_icon(scale: float = 1.0, color: str = PURPLE) -> VGroup:
    screen = RoundedRectangle(width=1.6, height=1.0, corner_radius=0.08, fill_color=PURPLE_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    base = Polygon(LEFT * 1.0, RIGHT * 1.0, RIGHT * 0.78 + DOWN * 0.22, LEFT * 0.78 + DOWN * 0.22, fill_color=color, fill_opacity=0.18, stroke_color=color)
    base.next_to(screen, DOWN, buff=0.03)
    return Group(screen, base).scale(scale)


def controller_icon(scale: float = 1.0, color: str = BLUE) -> VGroup:
    shell = RoundedRectangle(width=1.75, height=0.9, corner_radius=0.38, fill_color=BLUE_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    d1 = Line(LEFT * 0.18, RIGHT * 0.18, color=color, stroke_width=4).move_to(shell.get_center() + LEFT * 0.45)
    d2 = Line(UP * 0.18, DOWN * 0.18, color=color, stroke_width=4).move_to(shell.get_center() + LEFT * 0.45)
    b1 = Dot(shell.get_center() + RIGHT * 0.45 + UP * 0.12, radius=0.07, color=ORANGE)
    b2 = Dot(shell.get_center() + RIGHT * 0.64 + DOWN * 0.07, radius=0.07, color=TEAL)
    return Group(shell, d1, d2, b1, b2).scale(scale)


def store_icon(scale: float = 1.0, color: str = BLUE) -> VGroup:
    body = Rectangle(width=1.6, height=1.15, fill_color=PAPER, fill_opacity=1, stroke_color=color, stroke_width=3)
    awning = Group(*[
        Rectangle(width=0.32, height=0.30, fill_color=(color if i % 2 == 0 else BLUE_L), fill_opacity=1, stroke_color=color, stroke_width=1)
        for i in range(5)
    ]).arrange(RIGHT, buff=0)
    awning.next_to(body, UP, buff=0)
    door = Rectangle(width=0.42, height=0.68, fill_color=BLUE_L, fill_opacity=1, stroke_color=color, stroke_width=2).move_to(body.get_bottom() + UP * 0.34)
    return Group(body, awning, door).scale(scale)


def warehouse_icon(scale: float = 1.0, color: str = TEAL) -> VGroup:
    roof = Polygon(LEFT * 0.9, UP * 0.55, RIGHT * 0.9, fill_color=TEAL_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    body = Rectangle(width=1.8, height=1.0, fill_color=PAPER, fill_opacity=1, stroke_color=color, stroke_width=3).next_to(roof, DOWN, buff=0)
    doors = Group(*[
        Rectangle(width=0.42, height=0.58, fill_color=TEAL_L, fill_opacity=1, stroke_color=color, stroke_width=1.5)
        for _ in range(3)
    ]).arrange(RIGHT, buff=0.12).move_to(body)
    return Group(roof, body, doors).scale(scale)


def truck_icon(scale: float = 1.0, color: str = TEAL) -> VGroup:
    box = Rectangle(width=1.2, height=0.72, fill_color=TEAL_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    cab = Polygon(ORIGIN, RIGHT * 0.55, RIGHT * 0.55 + UP * 0.55, RIGHT * 0.18 + UP * 0.72, UP * 0.72,
                  fill_color=PAPER, fill_opacity=1, stroke_color=color, stroke_width=3).next_to(box, RIGHT, buff=0)
    wheels = Group(Dot(radius=0.16, color=INK), Dot(radius=0.16, color=INK))
    wheels[0].move_to(box.get_bottom() + RIGHT * 0.35)
    wheels[1].move_to(cab.get_bottom() + RIGHT * 0.25)
    return Group(box, cab, wheels).scale(scale)


def lock_icon(opened: bool = False, scale: float = 1.0, color: str = PURPLE) -> VGroup:
    body = RoundedRectangle(width=1.0, height=0.82, corner_radius=0.12, fill_color=PURPLE_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    shackle = Arc(radius=0.42, start_angle=0, angle=PI, color=color, stroke_width=4)
    shackle.next_to(body, UP, buff=-0.07)
    if opened:
        shackle.rotate(-0.45, about_point=shackle.get_left()).shift(RIGHT * 0.18)
    key = Dot(radius=0.07, color=color).move_to(body)
    return Group(body, shackle, key).scale(scale)


def door_icon(scale: float = 1.0, color: str = GREEN) -> VGroup:
    frame = Rectangle(width=1.15, height=1.7, stroke_color=color, stroke_width=4)
    door = Polygon(frame.get_corner(DL), frame.get_corner(UL), frame.get_corner(UR) + LEFT * 0.28, frame.get_corner(DR) + LEFT * 0.28,
                   fill_color=GREEN_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    knob = Dot(radius=0.06, color=color).move_to(door.get_right() + LEFT * 0.18)
    return Group(frame, door, knob).scale(scale)


def car_icon(scale: float = 1.0, color: str = ORANGE) -> VGroup:
    body = RoundedRectangle(width=1.8, height=0.62, corner_radius=0.18, fill_color=ORANGE_L, fill_opacity=1, stroke_color=color, stroke_width=3)
    top = Polygon(LEFT * 0.55, UP * 0.45 + LEFT * 0.32, UP * 0.45 + RIGHT * 0.5, RIGHT * 0.7,
                  fill_color=ORANGE_L, fill_opacity=1, stroke_color=color, stroke_width=3).next_to(body, UP, buff=-0.05)
    wheels = Group(Dot(radius=0.16, color=INK), Dot(radius=0.16, color=INK))
    wheels[0].move_to(body.get_bottom() + LEFT * 0.55)
    wheels[1].move_to(body.get_bottom() + RIGHT * 0.55)
    return Group(body, top, wheels).scale(scale)


def book_icon(scale: float = 1.0, color: str = PURPLE) -> VGroup:
    l = RoundedRectangle(width=0.76, height=1.12, corner_radius=0.08, fill_color=PURPLE_L, fill_opacity=1, stroke_color=color, stroke_width=2.5)
    r = l.copy()
    Group(l, r).arrange(RIGHT, buff=0.04)
    mid = Line((l.get_right()+r.get_left())/2 + UP*0.52, (l.get_right()+r.get_left())/2 + DOWN*0.52, color=color, stroke_width=2)
    return Group(l, r, mid).scale(scale)


def shirt_icon(scale: float = 1.0, color: str = TEAL) -> VGroup:
    p = Polygon(
        LEFT*0.55+UP*0.65, LEFT*1.0+UP*0.30, LEFT*0.72+DOWN*0.15, LEFT*0.45+UP*0.02,
        LEFT*0.38+DOWN*0.75, RIGHT*0.38+DOWN*0.75, RIGHT*0.45+UP*0.02,
        RIGHT*0.72+DOWN*0.15, RIGHT*1.0+UP*0.30, RIGHT*0.55+UP*0.65,
        fill_color=TEAL_L, fill_opacity=1, stroke_color=color, stroke_width=3
    )
    return Group(p).scale(scale)


def money_stack(value: str, *, color: str = GREEN, scale: float = 1.0) -> VGroup:
    bills = Group(*[
        RoundedRectangle(width=1.25, height=0.56, corner_radius=0.08, fill_color=GREEN_L, fill_opacity=1, stroke_color=color, stroke_width=2)
        for _ in range(3)
    ])
    for i, b in enumerate(bills):
        b.shift(UP * 0.10 * i + RIGHT * 0.07 * i)
    t = tx(value, h=0.28, bold=True, color=color, font_size=62).move_to(bills[-1])
    return Group(bills, t).scale(scale)


def small_dot_grid(n: int = 100, active_from: int = 55, active_color: str = BLUE) -> VGroup:
    dots = Group()
    for i in range(n):
        c = active_color if i >= active_from else "#D5D0C8"
        d = Dot(radius=0.065, color=c)
        dots.add(d)
    dots.arrange_in_grid(rows=10, cols=10, buff=(0.12, 0.16), flow_order="rd")
    return dots


def arrow_label(start, end, label: str, color: str = BLUE, label_h: float = 0.28) -> VGroup:
    a = Arrow(start, end, buff=0.12, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.15)
    t = tx(label, h=label_h, bold=True, color=color, font_size=56).next_to(a, UP, buff=0.08)
    return Group(a, t)


def simple_axes(origin=LEFT*4+DOWN*2.2, width=7.0, height=4.2) -> VGroup:
    x = Arrow(origin, origin + RIGHT*width, buff=0, color=MUTED, stroke_width=2.5, max_tip_length_to_length_ratio=0.025)
    y = Arrow(origin, origin + UP*height, buff=0, color=MUTED, stroke_width=2.5, max_tip_length_to_length_ratio=0.04)
    return Group(x, y)


def plot_polyline(points: Iterable[np.ndarray], color: str = BLUE, width: float = 4) -> VMobject:
    vm = VMobject(stroke_color=color, stroke_width=width)
    vm.set_points_smoothly(list(points))
    return vm


class BrightScene(Scene):
    def setup(self):
        self.camera.background_color = BG
        self.add(Rectangle(width=config.frame_width, height=config.frame_height, fill_color=BG, fill_opacity=1, stroke_opacity=0))
        top_rule = Line(LEFT*6.65+UP*3.70, RIGHT*6.65+UP*3.70, color=LINE, stroke_width=1.25)
        scene_name = self.__class__.__name__
        scene_no = scene_name[1:3] if len(scene_name) > 2 and scene_name[1:3].isdigit() else "--"
        progress = Line(
            LEFT*6.65+UP*3.70,
            LEFT*6.65+UP*3.70 + RIGHT*(13.3*(int(scene_no) + 1)/21 if scene_no.isdigit() else 0.4),
            color=BLUE,
            stroke_width=3.0,
        )
        page = tx(f"{scene_no} / 20", h=0.22, color=MUTED, bold=True, font_size=48)
        page.to_corner(UR, buff=0.42).shift(DOWN*0.12)
        symbols = Group(
            Circle(radius=0.075, stroke_color=BLUE, stroke_width=2.0),
            Square(side_length=0.13, stroke_color=ORANGE, stroke_width=2.0),
            Triangle().scale(0.085).set_stroke(TEAL, width=2.0).set_fill(opacity=0),
            Cross(Square(side_length=0.13), stroke_color=PURPLE, stroke_width=2.0),
        ).arrange(RIGHT, buff=0.16).next_to(page, LEFT, buff=0.24)
        self.add(top_rule, progress, page, symbols)

    def hold(self, seconds: float = DEFAULT_PAUSE):
        self.wait(seconds)

    def clear_stage(self, *keep):
        mobs = [m for m in self.mobjects if m not in keep and not isinstance(m, Rectangle)]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=0.45)


# -----------------------------------------------------------------------------
# Scenes
# -----------------------------------------------------------------------------
class S00_MediaOpen(BrightScene):
    def construct(self):
        title = section_title("这次，让模型算一笔平台账", "问题设定", accent=BLUE)
        self.play(FadeIn(title, shift=DOWN*0.12))

        prompt_panel = card(5.45, 4.05, fill=PAPER, stroke=PURPLE).shift(LEFT*3.15+UP*0.05)
        policy_panel = card(5.45, 4.05, fill=BLUE_L, stroke=BLUE).shift(RIGHT*3.15+UP*0.05)

        prompt_tag = chip("MODEL", fill=PURPLE_L, color=PURPLE).scale(0.82)
        prompt_tag.move_to(prompt_panel.get_top()+DOWN*0.42+LEFT*1.75)
        laptop = laptop_icon(0.76, PURPLE).move_to(prompt_panel.get_center()+UP*0.70)
        model = tx("GPT 5.6 Pro", h=0.56, color=PURPLE, bold=True, font_size=84)
        model.move_to(prompt_panel.get_center()+DOWN*0.45)
        prompt_note = tx("论文生成  ·  经济学论证  ·  公开代码", h=0.29, color=MUTED, bold=True, font_size=52, max_width=4.55)
        prompt_note.move_to(prompt_panel.get_bottom()+UP*0.48)

        policy_tag = chip("2028.01", fill=PAPER, color=RED).scale(0.82)
        policy_tag.move_to(policy_panel.get_top()+DOWN*0.42+LEFT*1.72)
        disc = disc_icon(0.68, color=BLUE, fill=PAPER).move_to(policy_panel.get_center()+UP*0.72)
        slash = Line(disc.get_corner(DL)+LEFT*0.10, disc.get_corner(UR)+RIGHT*0.10, color=RED, stroke_width=7)
        policy = tx("新作实体盘停止制作", h=0.54, color=INK, bold=True, font_size=82, max_width=4.65)
        policy.move_to(policy_panel.get_center()+DOWN*0.43)
        policy_note = tx("收藏、转售与价格控制同时改变", h=0.29, color=MUTED, bold=True, font_size=52, max_width=4.55)
        policy_note.move_to(policy_panel.get_bottom()+UP*0.48)

        bridge = Arrow(prompt_panel.get_right()+RIGHT*0.05, policy_panel.get_left()+LEFT*0.05, color=ORANGE, buff=0.08, stroke_width=4)
        self.play(
            LaggedStart(FadeIn(prompt_panel, shift=UP*0.16), FadeIn(policy_panel, shift=UP*0.16), lag_ratio=0.15),
            run_time=0.75,
        )
        self.play(
            FadeIn(prompt_tag), FadeIn(laptop), FadeIn(model), FadeIn(prompt_note),
            FadeIn(policy_tag), FadeIn(disc), Create(slash), FadeIn(policy), FadeIn(policy_note),
            GrowArrow(bridge),
            run_time=0.9,
        )

        question_bar = card(9.2, 1.02, fill=INK, stroke=INK, shadow=False).to_edge(DOWN, buff=0.30)
        question = tx("实体盘退出，索尼究竟会赚还是会赔？", h=0.46, color=WHITE, bold=True, font_size=76, max_width=8.35).move_to(question_bar)
        self.play(FadeIn(question_bar, shift=UP*0.16), FadeIn(question, shift=UP*0.16), run_time=0.65)
        self.hold()


class S01_TitleQuestion(BrightScene):
    def construct(self):
        title = tx("实体盘死了，\n索尼会赚吗？", h=1.62, bold=True, color=INK, font_size=118)
        title.to_edge(LEFT, buff=0.75).shift(UP*0.35)
        tag = chip("二手市场 × 平台经济", fill=BLUE_L, color=BLUE).next_to(title, DOWN, buff=0.45, aligned_edge=LEFT)

        disc = disc_icon(0.95, color=BLUE, fill=BLUE_L).shift(RIGHT*3.4)
        case = RoundedRectangle(width=2.25, height=2.95, corner_radius=0.16, fill_color=PAPER, fill_opacity=1, stroke_color=BLUE, stroke_width=3)
        disc.move_to(case)
        physical = Group(case, disc)
        physical.shift(RIGHT*1.7)

        tile = RoundedRectangle(width=2.35, height=2.95, corner_radius=0.28, fill_color=PURPLE_L, fill_opacity=1, stroke_color=PURPLE, stroke_width=3)
        cloud = Circle(radius=0.55, fill_color=PAPER, fill_opacity=1, stroke_color=PURPLE, stroke_width=3)
        cloud.move_to(tile.get_center()+UP*0.25)
        down = Arrow(cloud.get_top()+UP*0.2, cloud.get_center(), color=PURPLE, buff=0.05, stroke_width=4)
        code = Group(*[Square(side_length=0.12, fill_color=PURPLE, fill_opacity=0.8, stroke_opacity=0) for _ in range(9)])
        code.arrange_in_grid(rows=3, cols=3, buff=0.08).move_to(tile.get_center()+DOWN*0.78)
        digital = Group(tile, cloud, down, code).shift(RIGHT*4.9)
        arrow = Arrow(physical.get_right()+RIGHT*0.25, digital.get_left()+LEFT*0.25, color=ORANGE, stroke_width=5)

        self.play(FadeIn(title, shift=RIGHT*0.25), FadeIn(tag, shift=RIGHT*0.25), run_time=0.8)
        self.play(FadeIn(physical, scale=0.94), run_time=0.6)
        ghost = disc.copy()
        self.add(ghost)
        self.play(GrowArrow(arrow), ghost.animate.scale(0.38).move_to(cloud), run_time=0.9)
        self.play(FadeOut(ghost), FadeIn(digital, shift=RIGHT*0.2), run_time=0.6)
        q = tx("？", h=1.05, bold=True, color=ORANGE, font_size=125).move_to(arrow.get_center()+UP*1.0)
        self.play(FadeIn(q, scale=1.35))
        self.hold()


class S02_FandomWhiplash(BrightScene):
    def construct(self):
        title = section_title("刚开完 Party，亲爹就改题了", "舆论反转", accent=ORANGE)
        self.play(FadeIn(title))
        pc = laptop_icon(1.25, PURPLE).shift(LEFT*3.4+DOWN*0.1)
        ps = controller_icon(1.3, BLUE).shift(RIGHT*3.4+DOWN*0.1)
        pc_lab = tx("笔电男大 / 蒸斯林 / PC狗", h=0.35, color=PURPLE, bold=True, font_size=58).next_to(pc, DOWN, buff=0.25)
        ps_lab = tx("索索", h=0.38, color=BLUE, bold=True, font_size=62).next_to(ps, DOWN, buff=0.25)
        vs = tx("VS", h=0.62, bold=True, color=INK, font_size=92).move_to(ORIGIN+DOWN*0.15)
        self.play(FadeIn(pc, shift=RIGHT*0.2), FadeIn(pc_lab), FadeIn(ps, shift=LEFT*0.2), FadeIn(ps_lab), FadeIn(vs), run_time=0.8)

        confetti = Group()
        rng = np.random.default_rng(3)
        for i in range(28):
            x = rng.uniform(1.6, 5.2); y = rng.uniform(-0.2, 2.0)
            s = Square(side_length=0.08, fill_color=[BLUE, YELLOW, ORANGE, TEAL][i%4], fill_opacity=1, stroke_opacity=0)
            s.move_to([x, y, 0]).rotate(rng.uniform(0, PI))
            confetti.add(s)
        party = tx("开 Party", h=0.62, bold=True, color=ORANGE, font_size=88).next_to(ps, UP, buff=0.35)
        self.play(LaggedStart(*[FadeIn(c, shift=UP*0.15) for c in confetti], lag_ratio=0.03), FadeIn(party, scale=1.1), run_time=0.7)
        self.hold(SHORT_PAUSE)

        notice = card(5.0, 2.0, fill=PAPER, stroke=RED)
        notice.move_to(ORIGIN+UP*0.15)
        n1 = chip("2028.01", fill=RED_L, color=RED).move_to(notice.get_top()+DOWN*0.42+LEFT*1.55)
        n2 = tx("新作实体盘停止制作", h=0.56, bold=True, color=RED, font_size=78).move_to(notice)
        notice_group = Group(notice, n1, n2)
        self.play(FadeOut(confetti), FadeOut(party), FadeIn(notice_group, shift=DOWN*0.65), run_time=0.65)
        angry = Group(*[tx(x, h=0.55, bold=True, color=RED, font_size=78) for x in ["！", "？", "！"]]).arrange(RIGHT, buff=0.35)
        angry.next_to(ps, UP, buff=0.3)
        self.play(FadeIn(angry, scale=1.25), ps.animate.shift(DOWN*0.18), run_time=0.45)
        self.hold()


class S03_ABCChain(BrightScene):
    def construct(self):
        title = section_title("一张盘，三个人玩", "最常见的厂商账", accent=RED)
        self.play(FadeIn(title))
        A = person_icon("A 首购", color=BLUE, scale=1.2).shift(LEFT*4.5+DOWN*0.55)
        B = person_icon("B 二手", color=TEAL, scale=1.2).shift(DOWN*0.55)
        C = person_icon("C 再转手", color=PURPLE, scale=1.2).shift(RIGHT*4.5+DOWN*0.55)
        pub_card = card(2.6, 1.5, fill=ORANGE_L, stroke=ORANGE).shift(LEFT*4.5+UP*1.35)
        pub = tx("发行商", h=0.42, bold=True, color=ORANGE, font_size=72).move_to(pub_card)
        publisher = Group(pub_card, pub)
        self.play(LaggedStart(FadeIn(publisher), FadeIn(A), FadeIn(B), FadeIn(C), lag_ratio=0.12), run_time=0.85)

        pay = arrow_label(A.get_top()+UP*0.15, publisher.get_bottom()+DOWN*0.05, "¥500", GREEN, 0.32)
        self.play(GrowArrow(pay[0]), FadeIn(pay[1]), run_time=0.65)
        disc = disc_icon(0.45, color=BLUE).move_to(A.get_center()+RIGHT*0.85)
        self.play(FadeIn(disc, scale=0.8))
        path1 = ArcBetweenPoints(disc.get_center(), B.get_center()+UP*0.3, angle=-0.25)
        self.play(MoveAlongPath(disc, path1), run_time=0.8)
        path2 = ArcBetweenPoints(disc.get_center(), C.get_center()+UP*0.3, angle=-0.25)
        self.play(MoveAlongPath(disc, path2), run_time=0.8)

        no_pay1 = chip("发行商新增 ¥0", fill=RED_L, color=RED).scale(0.82).next_to(B, UP, buff=0.22)
        no_pay2 = chip("发行商新增 ¥0", fill=RED_L, color=RED).scale(0.82).next_to(C, UP, buff=0.22)
        self.play(FadeIn(no_pay1, shift=DOWN*0.10), FadeIn(no_pay2, shift=DOWN*0.10), run_time=0.55)
        self.hold(SHORT_PAUSE)

        question = card(8.6, 1.25, fill=YELLOW_L, stroke=YELLOW).to_edge(DOWN, buff=0.35)
        qt = tx("B、C 的未来接盘价，会不会影响 A 今天敢不敢首发？", h=0.43, bold=True, color="#775A12", font_size=65, max_width=7.75).move_to(question)
        self.play(FadeIn(question, shift=UP*0.15), FadeIn(qt, shift=UP*0.15), run_time=0.6)
        bidB = chip("未来 ¥350", fill=TEAL_L, color=TEAL).scale(0.92).move_to(no_pay1)
        bidC = chip("未来 ¥250", fill=PURPLE_L, color=PURPLE).scale(0.92).move_to(no_pay2)
        back = CurvedArrow(C.get_top()+UP*0.42, A.get_top()+UP*0.42, angle=0.46, color=YELLOW, stroke_width=5)
        self.play(FadeOut(pay), FadeOut(publisher), FadeOut(no_pay1), FadeOut(no_pay2), FadeIn(bidB), FadeIn(bidC), run_time=0.60)
        feedback = tx("未来残值  →  今天的首购意愿", h=0.33, color="#7A5B12", bold=True, font_size=62).next_to(back, UP, buff=0.12)
        self.play(Create(back), FadeIn(feedback, shift=DOWN*0.08), run_time=0.75)
        self.hold()


class S04_Cashflow(BrightScene):
    def construct(self):
        title = section_title("标价 500，实际玩一遍要多少钱？", "现金流", accent=GREEN)
        self.play(FadeIn(title))
        purchase = money_stack("¥500", color=RED, scale=1.25).shift(LEFT*4.2+UP*0.1)
        resale = money_stack("¥350", color=GREEN, scale=1.25).shift(RIGHT*0.2+UP*0.1)
        fee = money_stack("¥20", color=ORANGE, scale=1.10).shift(RIGHT*4.45+UP*0.1)
        labels = Group(
            tx("首发支出", h=0.35, bold=True, color=RED, font_size=60).next_to(purchase, DOWN, buff=0.25),
            tx("通关后卖出", h=0.35, bold=True, color=GREEN, font_size=60).next_to(resale, DOWN, buff=0.25),
            tx("运费 / 手续费", h=0.35, bold=True, color=ORANGE, font_size=60).next_to(fee, DOWN, buff=0.25),
        )
        minus = tx("−", h=0.70, bold=True, color=INK, font_size=100).move_to((purchase.get_right()+resale.get_left())/2)
        plus = tx("+", h=0.70, bold=True, color=INK, font_size=100).move_to((resale.get_right()+fee.get_left())/2)
        self.play(LaggedStart(FadeIn(purchase), FadeIn(minus), FadeIn(resale), FadeIn(plus), FadeIn(fee), lag_ratio=0.12), run_time=1.0)
        self.play(FadeIn(labels, shift=UP*0.12))
        self.hold(SHORT_PAUSE)

        eq = MathTex(
            "500", "-", "350", "+", "20", "=", r"170\,\text{元}",
            tex_template=TexTemplateLibrary.ctex,
            color=INK,
        )
        eq.scale_to_fit_height(0.82).set_stroke(width=0.22, opacity=1)
        eq[0].set_color(RED)
        eq[2].set_color(GREEN)
        eq[4].set_color(ORANGE)
        eq.shift(DOWN*2.05)
        box = card(eq.width+0.8, 1.25, fill=PAPER, stroke=GREEN).move_to(eq)
        result = Group(box, eq)
        self.play(FadeIn(result, scale=0.92), run_time=0.7)
        pulse = SurroundingRectangle(eq, color=GREEN, buff=0.20, corner_radius=0.12, stroke_width=4)
        self.play(Create(pulse), run_time=0.4)
        self.hold()

        digital = card(4.8, 1.25, fill=PURPLE_L, stroke=PURPLE).to_edge(DOWN, buff=0.25)
        dtext = tx("同价数字版：实际成本 ≈ ¥500", h=0.48, color=PURPLE, bold=True, font_size=70).move_to(digital)
        self.play(FadeOut(result), FadeOut(pulse), FadeIn(digital, shift=UP*0.15), FadeIn(dtext, shift=UP*0.15), run_time=0.6)
        self.hold()


class S05_DurableButDigital(BrightScene):
    def construct(self):
        title = section_title("二手游戏盘，跟二手车不太一样", "耐用品的壳，数字内容的心", accent=PURPLE)
        self.play(FadeIn(title))
        car = car_icon(1.0).shift(LEFT*4.5+UP*0.1)
        shirt = shirt_icon(0.85).shift(LEFT*2.0+UP*0.1)
        book = book_icon(0.9).shift(RIGHT*0.4+UP*0.1)
        disc = disc_icon(0.8, color=BLUE).shift(RIGHT*4.3+UP*0.1)
        labs = Group(
            tx("车", h=0.32, color=ORANGE, bold=True, font_size=58).next_to(car, DOWN, buff=0.25),
            tx("衣服", h=0.32, color=TEAL, bold=True, font_size=58).next_to(shirt, DOWN, buff=0.25),
            tx("书", h=0.32, color=PURPLE, bold=True, font_size=58).next_to(book, DOWN, buff=0.25),
            tx("游戏盘", h=0.32, color=BLUE, bold=True, font_size=58).next_to(disc, DOWN, buff=0.25),
        )
        self.play(LaggedStart(*[FadeIn(x, shift=UP*0.15) for x in [car, shirt, book, disc]], lag_ratio=0.12), FadeIn(labs), run_time=0.9)
        wear = Group(
            tx("里程 ↑", h=0.29, color=RED, bold=True, font_size=54).next_to(car, UP, buff=0.25),
            tx("起球", h=0.29, color=RED, bold=True, font_size=54).next_to(shirt, UP, buff=0.25),
            tx("卷边", h=0.29, color=RED, bold=True, font_size=54).next_to(book, UP, buff=0.25),
            tx("代码没少", h=0.29, color=GREEN, bold=True, font_size=54).next_to(disc, UP, buff=0.25),
        )
        self.play(FadeIn(wear, shift=DOWN*0.1), car.animate.set_opacity(0.52), shirt.animate.set_opacity(0.52), book.animate.set_opacity(0.52), run_time=0.75)
        self.hold(SHORT_PAUSE)

        origin = LEFT*5.25+DOWN*2.85
        x_axis = Arrow(origin, RIGHT*5.45+DOWN*2.85, buff=0, color=MUTED, stroke_width=2.2, max_tip_length_to_length_ratio=0.025)
        y_axis = Arrow(origin, LEFT*5.25+DOWN*1.05, buff=0, color=MUTED, stroke_width=2.2, max_tip_length_to_length_ratio=0.10)
        quality = plot_polyline([
            LEFT*4.85+DOWN*1.33,
            LEFT*2.5+DOWN*1.35,
            ORIGIN+DOWN*1.37,
            RIGHT*2.5+DOWN*1.39,
            RIGHT*4.55+DOWN*1.42,
        ], color=TEAL, width=4.5)
        timeliness = plot_polyline([
            LEFT*4.85+DOWN*1.35,
            LEFT*2.7+DOWN*1.47,
            ORIGIN+DOWN*1.84,
            RIGHT*2.5+DOWN*2.35,
            RIGHT*4.55+DOWN*2.66,
        ], color=ORANGE, width=5)
        q_lab = chip("物理质量：几乎不变", fill=TEAL_L, color=TEAL).scale(0.78).move_to(RIGHT*4.45+DOWN*1.14)
        t_lab = chip("“现在就玩”的价值：快速下降", fill=ORANGE_L, color=ORANGE).scale(0.78).move_to(RIGHT*3.80+DOWN*2.38)
        t0 = tx("首发", h=0.25, color=MUTED, bold=True, font_size=50).next_to(origin, DOWN, buff=0.12).shift(RIGHT*0.35)
        t1 = tx("时间", h=0.25, color=MUTED, bold=True, font_size=50).next_to(x_axis.get_end(), DOWN, buff=0.12).shift(LEFT*0.35)
        self.play(Create(x_axis), Create(y_axis), FadeIn(t0), FadeIn(t1), run_time=0.55)
        self.play(Create(quality), FadeIn(q_lab), Create(timeliness), FadeIn(t_lab), run_time=0.95)
        self.hold()


class S06_ResaleVsPiracy(BrightScene):
    def construct(self):
        title = section_title("复制一份，和转移一份，是两回事", "盗版 vs 正常转售", accent=RED)
        self.play(FadeIn(title))
        left_card = card(5.8, 4.7, fill=RED_L, stroke=RED).shift(LEFT*3.2+DOWN*0.25)
        right_card = card(5.8, 4.7, fill=TEAL_L, stroke=TEAL).shift(RIGHT*3.2+DOWN*0.25)
        lt = tx("盗版：访问权复制", h=0.42, bold=True, color=RED, font_size=68).move_to(left_card.get_top()+DOWN*0.48)
        rt = tx("转售：访问权转移", h=0.42, bold=True, color=TEAL, font_size=68).move_to(right_card.get_top()+DOWN*0.48)
        self.play(FadeIn(left_card), FadeIn(right_card), FadeIn(lt), FadeIn(rt))

        la = person_icon("A", color=RED, scale=0.9).move_to(left_card.get_center()+LEFT*1.45+DOWN*0.3)
        lb = person_icon("B", color=RED, scale=0.9).move_to(left_card.get_center()+RIGHT*1.45+DOWN*0.3)
        ld1 = disc_icon(0.38, color=RED, fill=PAPER).next_to(la, UP, buff=0.15)
        ld2 = disc_icon(0.38, color=RED, fill=PAPER).next_to(lb, UP, buff=0.15)
        copy_arrow = Arrow(ld1.get_right(), ld2.get_left(), color=RED, buff=0.12, stroke_width=4)
        lcount = formula(r"1\longrightarrow 2", h=0.55, color=RED, bold=True).move_to(left_card.get_bottom()+UP*0.62)

        ra = person_icon("A", color=TEAL, scale=0.9).move_to(right_card.get_center()+LEFT*1.45+DOWN*0.3)
        rb = person_icon("B", color=TEAL, scale=0.9).move_to(right_card.get_center()+RIGHT*1.45+DOWN*0.3)
        rd = disc_icon(0.38, color=TEAL, fill=PAPER).next_to(ra, UP, buff=0.15)
        transfer_arrow = Arrow(rd.get_right(), rb.get_top()+UP*0.2, color=TEAL, buff=0.12, stroke_width=4)
        rcount = formula(r"1\longrightarrow 1", h=0.55, color=TEAL, bold=True).move_to(right_card.get_bottom()+UP*0.62)

        self.play(FadeIn(la), FadeIn(lb), FadeIn(ld1), FadeIn(ra), FadeIn(rb), FadeIn(rd), run_time=0.7)
        copy_disc = ld1.copy()
        self.add(copy_disc)
        self.play(copy_disc.animate.move_to(ld2.get_center()), GrowArrow(copy_arrow), FadeIn(lcount), run_time=0.75)
        self.play(MoveAlongPath(rd, ArcBetweenPoints(rd.get_center(), rb.get_top()+UP*0.22, angle=-0.2)), FadeIn(transfer_arrow), FadeIn(rcount), run_time=0.8)
        gone = Cross(ra, stroke_color=TEAL, stroke_width=4).scale(0.48).move_to(ra.get_top()+UP*0.35)
        self.play(FadeIn(gone), run_time=0.35)
        self.hold()


class S07_ExitOption(BrightScene):
    def construct(self):
        title = section_title("“以后能卖”到底值多少钱？", "先看未来那一刻", accent=TEAL)
        self.play(FadeIn(title))
        disc = disc_icon(0.75, color=BLUE).move_to(ORIGIN+UP*1.0)
        now = chip("通关后", fill=BLUE_L, color=BLUE).next_to(disc, UP, buff=0.22)
        sell_card = card(4.25, 2.2, fill=GREEN_L, stroke=GREEN).shift(LEFT*3.3+DOWN*1.0)
        keep_card = card(4.25, 2.2, fill=PURPLE_L, stroke=PURPLE).shift(RIGHT*3.3+DOWN*1.0)
        sell = tx("卖掉", h=0.46, bold=True, color=GREEN, font_size=72).move_to(sell_card.get_top()+DOWN*0.47)
        keep = tx("留下", h=0.46, bold=True, color=PURPLE, font_size=72).move_to(keep_card.get_top()+DOWN*0.47)
        net = formula(r"\text{净拿到}\quad S-\tau", h=0.56, color=GREEN, bold=True, max_width=3.5).move_to(sell_card.get_center()+DOWN*0.26)
        kval = formula(r"\text{保留价值}\quad K", h=0.56, color=PURPLE, bold=True, max_width=3.5).move_to(keep_card.get_center()+DOWN*0.26)
        asell = Arrow(disc.get_bottom(), sell_card.get_top(), color=GREEN, buff=0.12, stroke_width=4)
        akeep = Arrow(disc.get_bottom(), keep_card.get_top(), color=PURPLE, buff=0.12, stroke_width=4)
        self.play(FadeIn(disc, scale=0.9), FadeIn(now))
        self.play(GrowArrow(asell), GrowArrow(akeep), FadeIn(sell_card), FadeIn(keep_card), FadeIn(sell), FadeIn(keep), FadeIn(net), FadeIn(kval), run_time=0.9)
        self.hold(SHORT_PAUSE)

        compare = formula(r"S-\tau>K\quad\Longrightarrow\quad\text{卖}", h=0.68, color=INK, bold=True).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(compare, shift=UP*0.15), run_time=0.55)
        self.play(Indicate(sell_card, color=GREEN, scale_factor=1.03), run_time=0.55)
        self.hold(SHORT_PAUSE)
        opt = formula(r"\max\left(S-\tau-K,\,0\right)", h=0.75, color=TEAL, bold=True).move_to(compare)
        self.play(FadeOut(compare), FadeIn(opt), run_time=0.65)
        self.hold()


class S08_ExpectedOption(BrightScene):
    def construct(self):
        title = section_title("价格不确定，就把未来可能性一起算", "期望值与折现", accent=BLUE)
        self.play(FadeIn(title))
        scenarios = Group()
        data = [("卖 ¥450", "20%", GREEN, GREEN_L), ("卖 ¥350", "50%", BLUE, BLUE_L), ("卖 ¥200", "30%", ORANGE, ORANGE_L)]
        for label, prob, c, fill in data:
            box = card(3.3, 2.1, fill=fill, stroke=c)
            d = disc_icon(0.38, color=c, fill=PAPER).move_to(box.get_top()+DOWN*0.72)
            l = tx(label, h=0.38, color=c, bold=True, font_size=64).move_to(box.get_center()+DOWN*0.15)
            p = chip(prob, fill=PAPER, color=c).scale(0.78).move_to(box.get_bottom()+UP*0.38)
            scenarios.add(Group(box, d, l, p))
        scenarios.arrange(RIGHT, buff=0.38).shift(UP*0.35)
        self.play(LaggedStart(*[FadeIn(s, shift=UP*0.18) for s in scenarios], lag_ratio=0.15), run_time=0.9)
        self.hold(SHORT_PAUSE)

        e = formula(r"\mathbb{E}\left[\max\left(S-\tau-K,\,0\right)\right]", h=0.70, color=BLUE, bold=True).shift(DOWN*1.7)
        arrows = Group(*[
            Arrow(s.get_bottom(), e.get_top()+LEFT*(2.0-i*2.0), color=MUTED, buff=0.12, stroke_width=2.5)
            for i, s in enumerate(scenarios)
        ])
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.12), FadeIn(e, shift=UP*0.12), run_time=0.75)
        beta = chip("β：晚拿到的钱，今天要打折", fill=YELLOW_L, color="#7A5B12").scale(0.95).next_to(e, DOWN, buff=0.35)
        omega = formula(r"\Omega=\beta\,\mathbb{E}\left[\max\left(S-\tau-K,\,0\right)\right]", h=0.72, color=TEAL, bold=True).move_to(e)
        self.play(FadeIn(beta), run_time=0.45)
        self.play(TransformMatchingTex(e, omega), run_time=0.8)
        self.hold()


class S09_OptionEveryday(BrightScene):
    def construct(self):
        title = section_title("我可以不用，但你不能没有", "生活里的退出权", accent=YELLOW)
        self.play(FadeIn(title))
        items = Group()
        for icon, name, right, c, fill in [
            (door_icon(0.65, GREEN), "酒店", "可退订", GREEN, GREEN_L),
            (laptop_icon(0.68, PURPLE), "机票", "可改签", PURPLE, PURPLE_L),
            (disc_icon(0.58, color=BLUE), "实体盘", "可转售", BLUE, BLUE_L),
        ]:
            box = card(3.55, 3.35, fill=fill, stroke=c)
            icon.move_to(box.get_center()+UP*0.42)
            n = tx(name, h=0.38, color=INK, bold=True, font_size=64).move_to(box.get_center()+DOWN*0.56)
            r = chip(right, fill=PAPER, color=c).scale(0.9).move_to(box.get_bottom()+UP*0.46)
            items.add(Group(box, icon, n, r))
        items.arrange(RIGHT, buff=0.45).shift(DOWN*0.25)
        self.play(LaggedStart(*[FadeIn(x, shift=UP*0.18) for x in items], lag_ratio=0.15), run_time=0.9)
        self.hold()


class S10_EffectivePriceZ(BrightScene):
    def construct(self):
        title = section_title("把所有格式差异，压成一个净值 z", "有效价格", accent=BLUE)
        self.play(FadeIn(title))
        p_card = card(5.4, 4.7, fill=BLUE_L, stroke=BLUE).shift(LEFT*3.1+DOWN*0.25)
        d_card = card(5.4, 4.7, fill=PURPLE_L, stroke=PURPLE).shift(RIGHT*3.1+DOWN*0.25)
        p_head = tx("实体版", h=0.50, bold=True, color=BLUE, font_size=78).move_to(p_card.get_top()+DOWN*0.48)
        d_head = tx("数字版", h=0.50, bold=True, color=PURPLE, font_size=78).move_to(d_card.get_top()+DOWN*0.48)
        p_icon = disc_icon(0.58, color=BLUE, fill=PAPER).move_to(p_card.get_center()+UP*0.55)
        d_icon = lock_icon(False, 0.72, PURPLE).move_to(d_card.get_center()+UP*0.55)
        p_chips = Group(
            chip("转售 Ω", fill=PAPER, color=BLUE),
            chip("收藏", fill=PAPER, color=BLUE),
            chip("送人 / 借人", fill=PAPER, color=BLUE),
        ).arrange(RIGHT, buff=0.16).scale(0.75).move_to(p_card.get_center()+DOWN*0.65)
        d_chips = Group(
            chip("预载", fill=PAPER, color=PURPLE),
            chip("免换盘", fill=PAPER, color=PURPLE),
            chip("随时下载", fill=PAPER, color=PURPLE),
        ).arrange(RIGHT, buff=0.16).scale(0.75).move_to(d_card.get_center()+DOWN*0.65)
        p_price = formula(r"\text{有效价格}\quad p-z", h=0.58, color=BLUE, bold=True, max_width=4.5).move_to(p_card.get_bottom()+UP*0.55)
        d_price = formula(r"\text{有效价格}\quad \approx p", h=0.58, color=PURPLE, bold=True, max_width=4.5).move_to(d_card.get_bottom()+UP*0.55)
        self.play(FadeIn(p_card), FadeIn(d_card), FadeIn(p_head), FadeIn(d_head))
        self.play(FadeIn(p_icon, scale=0.9), FadeIn(d_icon, scale=0.9), FadeIn(p_chips), FadeIn(d_chips), run_time=0.75)
        self.play(FadeIn(p_price, shift=UP*0.12), FadeIn(d_price, shift=UP*0.12), run_time=0.55)
        z_ring = Circle(radius=0.34, fill_color=PAPER, fill_opacity=1, stroke_color=ORANGE, stroke_width=3).move_to(ORIGIN+DOWN*0.2)
        z = formula(r"z", h=0.48, bold=True, color=ORANGE).move_to(z_ring)
        self.play(FadeIn(z_ring, scale=0.75), FadeIn(z, scale=1.2), run_time=0.65)
        self.hold()


class S11_100Players(BrightScene):
    def construct(self):
        title = section_title("同价数字版，能接住多少原实体买家？", "100 人教学模型", accent=GREEN)
        self.play(FadeIn(title))
        physical_grid = small_dot_grid(active_from=55, active_color=BLUE).scale(1.25).shift(LEFT*3.25+DOWN*0.2)
        digital_grid = small_dot_grid(active_from=70, active_color=PURPLE).scale(1.25).shift(RIGHT*3.25+DOWN*0.2)
        p_box = card(5.6, 4.9, fill=BLUE_L, stroke=BLUE).move_to(physical_grid)
        d_box = card(5.6, 4.9, fill=PURPLE_L, stroke=PURPLE).move_to(digital_grid)
        p_head = formula(r"\text{实体：}\ 70-15=55", h=0.50, color=BLUE, bold=True, max_width=4.8).move_to(p_box.get_top()+DOWN*0.55)
        d_head = formula(r"\text{数字：}\ 70", h=0.50, color=PURPLE, bold=True, max_width=4.8).move_to(d_box.get_top()+DOWN*0.55)
        p_count = tx("45 人购买", h=0.45, bold=True, color=BLUE, font_size=72).move_to(p_box.get_bottom()+UP*0.55)
        d_count = tx("30 人购买", h=0.45, bold=True, color=PURPLE, font_size=72).move_to(d_box.get_bottom()+UP*0.55)
        self.play(FadeIn(p_box), FadeIn(p_head))
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in physical_grid], lag_ratio=0.004), FadeIn(p_count), run_time=0.85)
        self.hold(SHORT_PAUSE)
        self.play(FadeIn(d_box), FadeIn(d_head))
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in digital_grid], lag_ratio=0.004), FadeIn(d_count), run_time=0.85)
        self.hold(SHORT_PAUSE)
        ratio = card(4.2, 1.25, fill=YELLOW_L, stroke=YELLOW).to_edge(DOWN, buff=0.25)
        ratio_text = formula(r"\kappa=\frac{30}{45}=66.7\%", h=0.58, color="#7A5B12", bold=True, max_width=3.6).move_to(ratio)
        self.play(FadeIn(ratio, shift=UP*0.15), FadeIn(ratio_text, shift=UP*0.15), run_time=0.6)
        self.hold()


class S12_GeneralKappa(BrightScene):
    def construct(self):
        title = section_title("把 66.7% 推广到真实玩家分布", "右尾概率之比", accent=PURPLE)
        self.play(FadeIn(title))

        origin = np.array([-5.85, -2.42, 0.0])
        graph_width = 7.35
        graph_height = 3.65
        x_axis = Arrow(origin, origin+RIGHT*graph_width, buff=0, color=MUTED, stroke_width=2.4, max_tip_length_to_length_ratio=0.025)
        y_axis = Arrow(origin, origin+UP*graph_height, buff=0, color=MUTED, stroke_width=2.4, max_tip_length_to_length_ratio=0.055)
        xlab = tx("玩家估值", h=0.27, color=MUTED, bold=True, font_size=52).next_to(x_axis, DOWN, buff=0.16).shift(RIGHT*2.45)
        vlab = formula(r"v", h=0.31, color=MUTED).next_to(xlab, RIGHT, buff=0.10)
        ylab = formula(r"f(v)", h=0.31, color=MUTED).next_to(y_axis, LEFT, buff=0.13).shift(UP*1.20)

        def density(t: float) -> float:
            return 3.35*math.exp(-0.5*((t-0.53)/0.205)**2)

        samples = [
            np.array([origin[0]+graph_width*t, origin[1]+density(t), 0.0])
            for t in np.linspace(0.0, 1.0, 90)
        ]
        curve = plot_polyline(samples, color=PURPLE, width=5)
        pz_t, p_t = 0.55, 0.70
        pz_x = origin[0]+graph_width*pz_t
        p_x = origin[0]+graph_width*p_t
        pz_top = np.array([pz_x, origin[1]+density(pz_t), 0.0])
        p_top = np.array([p_x, origin[1]+density(p_t), 0.0])

        tail_z = [
            np.array([origin[0]+graph_width*t, origin[1]+density(t), 0.0])
            for t in np.linspace(pz_t, 1.0, 42)
        ]
        tail_p = [
            np.array([origin[0]+graph_width*t, origin[1]+density(t), 0.0])
            for t in np.linspace(p_t, 1.0, 32)
        ]
        area_z = Polygon(
            np.array([pz_x, origin[1], 0.0]), *tail_z,
            np.array([origin[0]+graph_width, origin[1], 0.0]),
            fill_color=BLUE, fill_opacity=0.16, stroke_opacity=0,
        )
        area_p = Polygon(
            np.array([p_x, origin[1], 0.0]), *tail_p,
            np.array([origin[0]+graph_width, origin[1], 0.0]),
            fill_color=ORANGE, fill_opacity=0.28, stroke_opacity=0,
        )
        pz_line = DashedLine([pz_x, origin[1], 0], pz_top, color=BLUE, dash_length=0.10)
        p_line = DashedLine([p_x, origin[1], 0], p_top, color=ORANGE, dash_length=0.10)
        pz_lab = formula(r"p-z", h=0.37, color=BLUE, bold=True).next_to(pz_line, DOWN, buff=0.13)
        p_lab = formula(r"p", h=0.37, color=ORANGE, bold=True).next_to(p_line, DOWN, buff=0.13)

        self.play(Create(x_axis), Create(y_axis), FadeIn(xlab), FadeIn(vlab), FadeIn(ylab), Create(curve), run_time=0.9)
        self.play(FadeIn(area_z), FadeIn(area_p), Create(pz_line), Create(p_line), FadeIn(pz_lab), FadeIn(p_lab), run_time=0.75)
        self.bring_to_front(curve, pz_line, p_line, pz_lab, p_lab)

        ratio = card(4.55, 2.55, fill=PAPER, stroke=PURPLE).move_to(RIGHT*4.25+UP*0.35)
        ratio_kicker = tx("同价转化率", h=0.28, color=PURPLE, bold=True, font_size=54).move_to(ratio.get_top()+DOWN*0.38)
        form = formula(r"\kappa(p,z)=\frac{1-F(p)}{1-F(p-z)}", h=0.83, color=PURPLE, bold=True, max_width=3.85).move_to(ratio.get_center()+UP*0.08)
        legend_den = Group(Dot(radius=0.065, color=BLUE), formula(r"1-F(p-z)", h=0.30, color=BLUE, bold=True)).arrange(RIGHT, buff=0.10)
        legend_num = Group(Dot(radius=0.065, color=ORANGE), formula(r"1-F(p)", h=0.30, color=ORANGE, bold=True)).arrange(RIGHT, buff=0.10)
        legends = Group(legend_den, legend_num).arrange(RIGHT, buff=0.34).move_to(ratio.get_bottom()+UP*0.38)

        findings = Group(
            Group(Line(LEFT*0.12, RIGHT*0.12, color=BLUE, stroke_width=4), tx("z 越大，原价转化率越低", h=0.30, color=INK, bold=True, font_size=55, max_width=3.85)).arrange(RIGHT, buff=0.16),
            Group(Line(LEFT*0.12, RIGHT*0.12, color=ORANGE, stroke_width=4), tx("降价约 z，可拉回购买门槛", h=0.30, color=INK, bold=True, font_size=55, max_width=3.85)).arrange(RIGHT, buff=0.16),
            Group(Line(LEFT*0.12, RIGHT*0.12, color=PURPLE, stroke_width=4), tx("真实流失，还取决于 F", h=0.30, color=INK, bold=True, font_size=55, max_width=3.85)).arrange(RIGHT, buff=0.16),
        ).arrange(DOWN, buff=0.24, aligned_edge=LEFT).move_to(RIGHT*4.15+DOWN*1.75)
        self.play(FadeIn(ratio, shift=LEFT*0.14), FadeIn(ratio_kicker), FadeIn(form), FadeIn(legends), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(item, shift=RIGHT*0.10) for item in findings], lag_ratio=0.12), run_time=0.65)
        self.hold()


class S13_TwoForces(BrightScene):
    def construct(self):
        title = section_title("二手市场同时推首发、挤新品", "净效应看 Bα − γ", accent=ORANGE)
        self.play(FadeIn(title))
        base_eq = formula(r"Q_N=A-Bp", h=0.72, color=INK, bold=True).shift(UP*1.65)
        self.play(FadeIn(base_eq, shift=UP*0.12))
        left = card(5.0, 3.0, fill=TEAL_L, stroke=TEAL).shift(LEFT*3.25+DOWN*0.55)
        right = card(5.0, 3.0, fill=RED_L, stroke=RED).shift(RIGHT*3.25+DOWN*0.55)
        lhead = tx("残值抬高首购", h=0.46, color=TEAL, bold=True, font_size=72).move_to(left.get_top()+DOWN*0.48)
        rhead = tx("二手替代新品", h=0.46, color=RED, bold=True, font_size=72).move_to(right.get_top()+DOWN*0.48)
        lterm = formula(r"+B\alpha m", h=0.75, color=TEAL, bold=True).move_to(left.get_center()+DOWN*0.35)
        rterm = formula(r"-\gamma m", h=0.75, color=RED, bold=True).move_to(right.get_center()+DOWN*0.35)
        ldisc = disc_icon(0.42, color=TEAL, fill=PAPER).move_to(left.get_center()+UP*0.35)
        rdisc = disc_icon(0.42, color=RED, fill=PAPER).move_to(right.get_center()+UP*0.35)
        up = Arrow(ldisc.get_top(), ldisc.get_top()+UP*0.55, color=TEAL, stroke_width=4)
        down = Arrow(rdisc.get_top()+UP*0.55, rdisc.get_top(), color=RED, stroke_width=4)
        self.play(FadeIn(left), FadeIn(right), FadeIn(lhead), FadeIn(rhead), FadeIn(ldisc), FadeIn(rdisc), GrowArrow(up), GrowArrow(down), run_time=0.8)
        self.play(FadeIn(lterm, scale=0.9), FadeIn(rterm, scale=0.9), run_time=0.55)
        full_eq = formula(r"Q_N=A-Bp+\left(B\alpha-\gamma\right)m", h=0.78, color=INK, bold=True).move_to(base_eq)
        self.play(TransformMatchingTex(base_eq, full_eq), run_time=0.8)
        self.hold(SHORT_PAUSE)

        scale_line = Line(LEFT*2.2+DOWN*2.45, RIGHT*2.2+DOWN*2.45, color=INK, stroke_width=5)
        pivot = Triangle(fill_color=INK, fill_opacity=1, stroke_opacity=0).scale(0.30).move_to(DOWN*2.75)
        left_ball = Circle(radius=0.42, fill_color=TEAL_L, fill_opacity=1, stroke_color=TEAL, stroke_width=3).move_to(scale_line.get_left()+UP*0.35)
        right_ball = Circle(radius=0.42, fill_color=RED_L, fill_opacity=1, stroke_color=RED, stroke_width=3).move_to(scale_line.get_right()+DOWN*0.35)
        balance = Group(scale_line, pivot, left_ball, right_ball)
        btxt = formula(r"B\alpha\ \mathrel{?}\ \gamma", h=0.52, color=INK, bold=True).next_to(balance, DOWN, buff=0.15)
        self.play(FadeIn(balance, shift=UP*0.15), FadeIn(btxt), run_time=0.6)
        self.hold()


class S14_GameTypes(BrightScene):
    def construct(self):
        title = section_title("不同游戏，参数会翻面", "同一条公式，两种生态", accent=BLUE)
        self.play(FadeIn(title))
        single = card(5.7, 4.8, fill=ORANGE_L, stroke=ORANGE).shift(LEFT*3.2+DOWN*0.25)
        live = card(5.7, 4.8, fill=TEAL_L, stroke=TEAL).shift(RIGHT*3.2+DOWN*0.25)
        s_head = tx("短流程单机", h=0.48, bold=True, color=ORANGE, font_size=76).move_to(single.get_top()+DOWN*0.52)
        l_head = tx("联机 / DLC / 长期社区", h=0.48, bold=True, color=TEAL, font_size=72).move_to(live.get_top()+DOWN*0.52)
        sdisc = disc_icon(0.56, color=ORANGE, fill=PAPER).move_to(single.get_center()+UP*0.55)
        ldisc = disc_icon(0.56, color=TEAL, fill=PAPER).move_to(live.get_center()+UP*0.55)
        fast = Group(*[Arrow(LEFT*0.35, RIGHT*0.35, color=ORANGE, stroke_width=3) for _ in range(3)]).arrange(DOWN, buff=0.12).next_to(sdisc, RIGHT, buff=0.35)
        network = Group(*[Dot(radius=0.12, color=TEAL) for _ in range(5)])
        network.arrange_in_grid(rows=2, cols=3, buff=0.35).next_to(ldisc, RIGHT, buff=0.35)
        lines = Group(*[Line(network[i].get_center(), network[j].get_center(), color=TEAL, stroke_opacity=0.45, stroke_width=2) for i,j in [(0,1),(1,2),(0,3),(1,4),(3,4)]])
        gamma = formula(r"\gamma\ \text{可能很大}", h=0.58, color=ORANGE, bold=True, max_width=4.6).move_to(single.get_center()+DOWN*0.72)
        alpha = formula(r"\text{首购}+\text{后续变现}", h=0.54, color=TEAL, bold=True, max_width=4.6).move_to(live.get_center()+DOWN*0.72)
        sfoot = chip("盘很快回流", fill=PAPER, color=ORANGE).scale(0.9).move_to(single.get_bottom()+UP*0.55)
        lfoot = chip("DLC / 会员 / 匹配池", fill=PAPER, color=TEAL).scale(0.9).move_to(live.get_bottom()+UP*0.55)
        self.play(FadeIn(single), FadeIn(live), FadeIn(s_head), FadeIn(l_head))
        self.play(FadeIn(sdisc), FadeIn(ldisc), LaggedStart(*[GrowArrow(a) for a in fast], lag_ratio=0.12), LaggedStart(*[Create(ln) for ln in lines], lag_ratio=0.10), FadeIn(network), run_time=0.8)
        self.play(FadeIn(gamma), FadeIn(alpha), FadeIn(sfoot), FadeIn(lfoot), run_time=0.55)
        self.hold()


class S15_ResearchEvidence(BrightScene):
    def construct(self):
        title = section_title("现有研究：答案会随反事实设定改变", "两篇研究，两种市场", accent=PURPLE)
        self.play(FadeIn(title))

        left_panel = card(5.72, 4.78, fill=PAPER, stroke=RED).shift(LEFT*3.18+DOWN*0.20)
        right_panel = card(5.72, 4.78, fill=PAPER, stroke=PURPLE).shift(RIGHT*3.18+DOWN*0.20)
        left_bar = Rectangle(width=5.70, height=0.50, fill_color=RED, fill_opacity=1, stroke_opacity=0).move_to(left_panel.get_top()+DOWN*0.25)
        right_bar = Rectangle(width=5.70, height=0.50, fill_color=PURPLE, fill_opacity=1, stroke_opacity=0).move_to(right_panel.get_top()+DOWN*0.25)
        left_journal = tx("AMERICAN ECONOMIC REVIEW  ·  2013", h=0.25, color=WHITE, bold=True, font_size=52, max_width=5.15).move_to(left_bar)
        right_journal = tx("JAPANESE VIDEO GAMES  ·  STRUCTURAL MODEL", h=0.25, color=WHITE, bold=True, font_size=50, max_width=5.15).move_to(right_bar)

        left_title = tx("When Do Secondary Markets\nHarm Firms?", h=0.74, color=INK, bold=True, align="center", font_size=74, max_width=4.95).move_to(left_panel.get_center()+UP*1.05)
        left_authors = tx("Chen  ·  Esteban  ·  Shum", h=0.27, color=MUTED, bold=True, font_size=50).move_to(left_panel.get_center()+UP*0.31)
        left_rule = Line(left_panel.get_left()+RIGHT*0.45+UP*0.02, left_panel.get_right()+LEFT*0.45+UP*0.02, color=LINE, stroke_width=1.5)
        left_caption = tx("美国汽车市场 · 基准校准", h=0.29, color=RED, bold=True, font_size=54).move_to(left_panel.get_center()+DOWN*0.38)
        left_metric = formula(r"\Delta\Pi_{\mathrm{firm}}\approx-35\%", h=0.69, color=RED, bold=True).move_to(left_panel.get_center()+DOWN*1.03)
        left_note = tx("符号会随耐久度、存量与承诺能力改变", h=0.25, color=MUTED, bold=True, font_size=48, max_width=4.9).move_to(left_panel.get_bottom()+UP*0.38)

        right_title = tx("Dynamic Demand for New and Used\nDurable Goods without Physical Depreciation", h=0.68, color=INK, bold=True, align="center", font_size=66, max_width=5.0).move_to(right_panel.get_center()+UP*1.05)
        right_authors = tx("Ishihara  ·  Ching", h=0.27, color=MUTED, bold=True, font_size=50).move_to(right_panel.get_center()+UP*0.31)
        right_rule = Line(right_panel.get_left()+RIGHT*0.45+UP*0.02, right_panel.get_right()+LEFT*0.45+UP*0.02, color=LINE, stroke_width=1.5)

        fixed_box = card(2.25, 1.35, fill=YELLOW_L, stroke=YELLOW, shadow=False).move_to(right_panel.get_center()+LEFT*1.25+DOWN*0.82)
        fixed_head = tx("价格不变", h=0.25, color="#765813", bold=True, font_size=50).move_to(fixed_box.get_top()+DOWN*0.30)
        fixed_metric = formula(r"+2\%", h=0.50, color="#765813", bold=True, max_width=1.75).move_to(fixed_box.get_center()+DOWN*0.18)
        price_box = card(2.25, 1.35, fill=GREEN_L, stroke=GREEN, shadow=False).move_to(right_panel.get_center()+RIGHT*1.25+DOWN*0.82)
        price_head = tx("重新最优定价", h=0.25, color=GREEN, bold=True, font_size=50).move_to(price_box.get_top()+DOWN*0.30)
        price_metric = formula(r"\Pi:\ +78\%", h=0.34, color=GREEN, bold=True, max_width=1.75).move_to(price_box.get_center()+UP*0.01)
        surplus_metric = formula(r"CS:\ +141\%", h=0.31, color=GREEN, bold=True, max_width=1.75).move_to(price_box.get_center()+DOWN*0.37)
        right_note = tx("规则改变后，价格与等待策略也会一起动", h=0.25, color=MUTED, bold=True, font_size=48, max_width=4.9).move_to(right_panel.get_bottom()+UP*0.38)

        self.play(FadeIn(left_panel, shift=UP*0.14), FadeIn(right_panel, shift=UP*0.14), FadeIn(left_bar), FadeIn(right_bar), FadeIn(left_journal), FadeIn(right_journal), run_time=0.75)
        self.play(FadeIn(left_title), FadeIn(left_authors), Create(left_rule), FadeIn(right_title), FadeIn(right_authors), Create(right_rule), run_time=0.70)
        self.play(FadeIn(left_caption), FadeIn(left_metric, scale=0.92), FadeIn(left_note), FadeIn(fixed_box), FadeIn(fixed_head), FadeIn(fixed_metric), FadeIn(price_box), FadeIn(price_head), FadeIn(price_metric), FadeIn(surplus_metric), FadeIn(right_note), run_time=0.85)
        note = chip("不能把特定时期的结构模型，直接搬到 2028 年", fill=PURPLE_L, color=PURPLE).scale(0.92).to_edge(DOWN, buff=0.22)
        self.play(FadeIn(note, shift=UP*0.10))
        self.hold()


class S16_PlatformLedger(BrightScene):
    def construct(self):
        title = section_title("索尼的账本，比单个发行商厚", "平台视角", accent=BLUE)
        self.play(FadeIn(title))
        hub = card(2.8, 1.7, fill=BLUE_L, stroke=BLUE).move_to(ORIGIN+UP*0.1)
        ctr = controller_icon(0.78, BLUE).move_to(hub.get_center()+UP*0.18)
        ht = tx("平台", h=0.34, bold=True, color=BLUE, font_size=62).move_to(hub.get_bottom()+UP*0.35)
        center = Group(hub, ctr, ht)
        self.play(FadeIn(center, scale=0.92))

        nodes = []
        node_specs = [
            (LEFT*4.6+UP*1.05, warehouse_icon(0.62, TEAL), "供应链", "压盘 / 仓储 / 退货", TEAL, TEAL_L),
            (RIGHT*4.6+UP*1.05, store_icon(0.62, PURPLE), "数字商店", "支付 / 推荐 / 数据", PURPLE, PURPLE_L),
            (LEFT*4.6+DOWN*1.65, money_stack("折扣", color=ORANGE, scale=0.72), "价格控制", "何时打折 / 打几折", ORANGE, ORANGE_L),
            (RIGHT*4.6+DOWN*1.65, lock_icon(False, 0.72, BLUE), "未来硬件", "无光驱 / 账号生态", BLUE, BLUE_L),
        ]
        connectors = Group()
        for pos, icon, head, sub, c, fill in node_specs:
            box = card(3.7, 2.25, fill=fill, stroke=c).move_to(pos)
            icon.move_to(box.get_center()+LEFT*1.05)
            h = tx(head, h=0.38, bold=True, color=c, font_size=64).move_to(box.get_center()+RIGHT*0.55+UP*0.32)
            s = tx(sub, h=0.27, color=MUTED, bold=True, font_size=50).move_to(box.get_center()+RIGHT*0.55+DOWN*0.34)
            g = Group(box, icon, h, s)
            nodes.append(g)
            connectors.add(Line(center.get_center(), g.get_center(), color=c, stroke_opacity=0.45, stroke_width=3))
        self.play(LaggedStart(*[Create(x) for x in connectors], lag_ratio=0.12), run_time=0.65)
        self.play(LaggedStart(*[FadeIn(g, shift=0.12*(g.get_center()-ORIGIN)/np.linalg.norm(g.get_center())) for g in nodes], lag_ratio=0.12), run_time=0.9)
        secondhand = chip("削弱二手盘", fill=RED_L, color=RED).scale(0.86).next_to(center, DOWN, buff=0.28)
        small = tx("只是其中一行", h=0.28, color=MUTED, bold=True, font_size=52).next_to(secondhand, DOWN, buff=0.12)
        self.play(FadeIn(secondhand), FadeIn(small))
        self.hold()


class S17_DigitalShare(BrightScene):
    def construct(self):
        title = section_title("FY2025：数字下载 78%", "规模在变，但这不是转化率", accent=PURPLE)
        self.play(FadeIn(title))
        outer = RoundedRectangle(width=10.6, height=1.35, corner_radius=0.30, fill_color=PAPER, fill_opacity=1, stroke_color=LINE, stroke_width=2)
        digital = RoundedRectangle(width=10.6*0.78, height=1.35, corner_radius=0.30, fill_color=PURPLE, fill_opacity=1, stroke_opacity=0)
        digital.align_to(outer, LEFT)
        other = Rectangle(width=10.6*0.22, height=1.35, fill_color=YELLOW, fill_opacity=1, stroke_opacity=0)
        other.align_to(outer, RIGHT)
        bar = Group(outer, digital, other).shift(UP*0.65)
        dlab = tx("78% 数字下载", h=0.48, bold=True, color=WHITE, font_size=72).move_to(digital)
        olab = tx("22%", h=0.48, bold=True, color="#6B5112", font_size=72).move_to(other)
        self.play(FadeIn(bar, shift=UP*0.15), FadeIn(dlab), FadeIn(olab), run_time=0.75)
        q4 = chip("Q4：85%", fill=PURPLE_L, color=PURPLE).scale(1.1).next_to(bar, UP, buff=0.42)
        total = chip("完整游戏 3.179 亿份", fill=BLUE_L, color=BLUE).scale(1.05).next_to(bar, DOWN, buff=0.42)
        self.play(FadeIn(q4), FadeIn(total), run_time=0.55)
        self.hold(SHORT_PAUSE)

        neq = formula(r"78\%\ \neq\ \text{实体玩家的数字转化率}", h=0.67, color=RED, bold=True, max_width=9.8).shift(DOWN*1.55)
        self.play(FadeIn(neq, scale=0.94), run_time=0.55)
        magnifier = Circle(radius=1.25, color=YELLOW, stroke_width=5).move_to(other.get_center())
        handle = Line(magnifier.get_corner(DR), magnifier.get_corner(DR)+RIGHT*0.65+DOWN*0.65, color=YELLOW, stroke_width=6)
        stubborn = chip("剩下的人，可能最看重转售 / 收藏", fill=YELLOW_L, color="#765813").scale(1.0).to_edge(DOWN, buff=0.35)
        self.play(Create(magnifier), Create(handle), FadeIn(stubborn), run_time=0.7)
        self.hold()


class S18_ProfitThreshold(BrightScene):
    def construct(self):
        title = section_title("少卖一些，也可能多赚钱", "单位贡献门槛", accent=GREEN)
        self.play(FadeIn(title))
        left = card(5.55, 3.75, fill=BLUE_L, stroke=BLUE).shift(LEFT*3.15+UP*0.15)
        right = card(5.55, 3.75, fill=GREEN_L, stroke=GREEN).shift(RIGHT*3.15+UP*0.15)
        lhead = tx("实体体系", h=0.48, bold=True, color=BLUE, font_size=74).move_to(left.get_top()+DOWN*0.48)
        rhead = tx("数字独占", h=0.48, bold=True, color=GREEN, font_size=74).move_to(right.get_top()+DOWN*0.48)
        # 10 blocks represent 100 users; 7 blocks approximate 67 users.
        lblocks = Group(*[RoundedRectangle(width=0.54, height=0.54, corner_radius=0.10, fill_color=BLUE, fill_opacity=0.85, stroke_opacity=0) for _ in range(10)])
        lblocks.arrange_in_grid(rows=2, cols=5, buff=0.20).move_to(left.get_center()+UP*0.38)
        rblocks = Group(*[RoundedRectangle(width=0.54, height=0.54, corner_radius=0.10, fill_color=GREEN, fill_opacity=0.85, stroke_opacity=0) for _ in range(7)])
        rblocks.arrange_in_grid(rows=2, cols=4, buff=0.20).move_to(right.get_center()+UP*0.38)
        lmath = formula(r"100\,\text{人}\times100=10{,}000", h=0.50, color=BLUE, bold=True, max_width=4.75).move_to(left.get_center()+DOWN*0.82)
        rmath = formula(r"67\,\text{人}\times150=10{,}050", h=0.50, color=GREEN, bold=True, max_width=4.75).move_to(right.get_center()+DOWN*0.82)
        left_note = tx("买家更多 · 单位贡献较低", h=0.25, color=MUTED, bold=True, font_size=50).move_to(left.get_bottom()+UP*0.33)
        right_note = tx("买家更少 · 单位贡献较高", h=0.25, color=MUTED, bold=True, font_size=50).move_to(right.get_bottom()+UP*0.33)
        self.play(FadeIn(left), FadeIn(right), FadeIn(lhead), FadeIn(rhead))
        self.play(LaggedStart(*[FadeIn(b, scale=0.5) for b in lblocks], lag_ratio=0.04), FadeIn(lmath), FadeIn(left_note), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(b, scale=0.5) for b in rblocks], lag_ratio=0.05), FadeIn(rmath), FadeIn(right_note), run_time=0.75)
        self.hold(SHORT_PAUSE)

        gate = card(12.0, 1.55, fill=PAPER, stroke=GREEN).move_to(DOWN*2.75)
        divider = Line(UP*0.53, DOWN*0.53, color=LINE, stroke_width=1.6).move_to(gate)
        g1_label = tx("维持利润的条件", h=0.25, color=MUTED, bold=True, font_size=50).move_to(gate.get_center()+LEFT*3.0+UP*0.39)
        g2_label = tx("带入同价转化率 κ = 2/3", h=0.25, color=GREEN, bold=True, font_size=50).move_to(gate.get_center()+RIGHT*3.0+UP*0.39)
        g1 = formula(r"\kappa\mu_D\geq\mu_P", h=0.60, color=INK, bold=True, max_width=4.7).move_to(gate.get_center()+LEFT*3.0+DOWN*0.19)
        g2 = formula(r"\frac{\mu_D}{\mu_P}\geq\frac{1}{\kappa}=1.5", h=0.54, color=GREEN, bold=True, max_width=4.7).move_to(gate.get_center()+RIGHT*3.0+DOWN*0.19)
        self.play(FadeIn(gate, shift=UP*0.15), Create(divider), FadeIn(g1_label), FadeIn(g2_label), FadeIn(g1), FadeIn(g2), run_time=0.75)
        self.hold()


class S19_WelfareTransfer(BrightScene):
    def construct(self):
        title = section_title("谁多赚 100，市场没有凭空多 100", "转移与真实增益要分开", accent=RED)
        self.play(FadeIn(title))
        player = person_icon("玩家", color=BLUE, scale=1.2).shift(LEFT*4.3+UP*1.05)
        sony = store_icon(1.0, RED).shift(RIGHT*4.3+UP*1.05)
        sony_lab = tx("平台", h=0.35, color=RED, bold=True, font_size=62).next_to(sony, DOWN, buff=0.2)
        cash = money_stack("¥100", color=GREEN, scale=0.95).move_to(ORIGIN+UP*1.05)
        arr = Arrow(player.get_right()+RIGHT*0.2, sony.get_left()+LEFT*0.2, color=GREEN, stroke_width=5)
        self.play(FadeIn(player), FadeIn(sony), FadeIn(sony_lab))
        self.play(GrowArrow(arr), MoveAlongPath(cash, Line(LEFT*2.2+UP*1.05, RIGHT*2.2+UP*1.05)), run_time=1.0)
        total = MathTex("-100", "+", "100", "=", "0", color=INK)
        total.scale_to_fit_height(0.68).set_stroke(width=0.18, opacity=1).shift(DOWN*0.50)
        total[0].set_color(BLUE)
        total[2].set_color(RED)
        self.play(FadeIn(total, shift=UP*0.12))
        self.hold(SHORT_PAUSE)

        gain = card(5.4, 2.1, fill=GREEN_L, stroke=GREEN).shift(LEFT*3.1+DOWN*2.20)
        loss = card(5.4, 2.1, fill=RED_L, stroke=RED).shift(RIGHT*3.1+DOWN*2.20)
        gh = tx("真实新增", h=0.40, bold=True, color=GREEN, font_size=66).move_to(gain.get_top()+DOWN*0.42)
        lh = tx("真实损失", h=0.40, bold=True, color=RED, font_size=66).move_to(loss.get_top()+DOWN*0.42)
        gs = tx("少压盘 / 少运输 / 更多创新", h=0.32, color=GREEN, bold=True, font_size=56).move_to(gain.get_center()+DOWN*0.30)
        ls = tx("退出困难 / 价格约束减少 / 保存风险", h=0.32, color=RED, bold=True, font_size=54).move_to(loss.get_center()+DOWN*0.30)
        self.play(FadeIn(gain), FadeIn(loss), FadeIn(gh), FadeIn(lh), FadeIn(gs), FadeIn(ls), run_time=0.7)
        self.hold()


class S20_AlternativesEnding(BrightScene):
    def construct(self):
        title = section_title("光盘可以退场，门别焊死", "可行的折中设计", accent=TEAL)
        self.play(FadeIn(title))
        cards = Group()
        specs = [
            (door_icon(0.60, GREEN), "数字许可证\n可转让", GREEN, GREEN_L),
            (money_stack("退款", color=BLUE, scale=0.64), "试玩 / 短租\n合理退款", BLUE, BLUE_L),
            (lock_icon(True, 0.65, PURPLE), "停服后\n离线解锁", PURPLE, PURPLE_L),
            (disc_icon(0.55, color=ORANGE, fill=PAPER), "收藏版\n按需生产", ORANGE, ORANGE_L),
        ]
        for icon, label, c, fill in specs:
            box = card(2.85, 3.25, fill=fill, stroke=c)
            icon.move_to(box.get_center()+UP*0.52)
            t = tx(label, h=0.62, bold=True, align="center", color=c, font_size=68).move_to(box.get_center()+DOWN*0.75)
            cards.add(Group(box, icon, t))
        cards.arrange(RIGHT, buff=0.35).shift(DOWN*0.35)
        self.play(LaggedStart(*[FadeIn(c, shift=UP*0.18) for c in cards], lag_ratio=0.14), run_time=1.0)
        self.hold(SHORT_PAUSE)
        self.play(*[c.animate.scale(0.88).shift(UP*0.45) for c in cards], run_time=0.65)
        ending = tx("码还在。\n门别焊死。", h=1.35, bold=True, color=INK, font_size=115).to_edge(DOWN, buff=0.25)
        underline = Line(ending.get_left(), ending.get_right(), color=TEAL, stroke_width=6).next_to(ending, DOWN, buff=0.12)
        self.play(FadeIn(ending, shift=UP*0.2), Create(underline), run_time=0.8)
        self.hold(1.2)
