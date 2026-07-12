from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from manim import *

from v2_visuals import (
    BG,
    BLUE,
    BLUE_SOFT,
    CORAL,
    CORAL_SOFT,
    GOLD,
    GOLD_SOFT,
    GRAY,
    GREEN,
    GREEN_SOFT,
    INK,
    LINE,
    MUTED,
    PAPER,
    RED,
    RED_SOFT,
    SCREENSHOT_DIR,
    TEAL,
    TEAL_SOFT,
    VIOLET,
    VIOLET_SOFT,
    VideoScene,
    arrow_between,
    cn,
    emoji,
    flat_panel,
    framed_media,
    labeled_emoji,
    latex,
    line_legend,
    media_row,
    pill,
    screenshot_paths,
    title_block,
)
from video_config import OVERLEAF_TEMPLATE_URL, RELEASE_NOTE, REPO_URL


def thin_rule(width: float = 12.9, color: str = LINE) -> Line:
    return Line(LEFT * width / 2, RIGHT * width / 2, color=color, stroke_width=1.4)


def note(text: str, *, color: str = MUTED, width: float = 12.0) -> ImageMobject:
    return cn(text, h=0.25, color=color, max_width=width, font_size=54)


def metric_text(lines: list[str], *, color: str = INK, width: float = 2.35) -> Group:
    return Group(
        *[
            cn(line, h=0.26, color=color, bold=(index == 0), max_width=width, font_size=54)
            for index, line in enumerate(lines)
        ]
    ).arrange(DOWN, buff=0.17, aligned_edge=LEFT)


def entity_column(
    icon: str,
    name: str,
    state: list[str],
    *,
    accent: str,
    fill: str,
) -> tuple[Group, Group]:
    panel = flat_panel(2.72, 3.36, fill=fill, stroke=accent)
    image = emoji(icon, h=0.68)
    label = cn(name, h=0.30, bold=True, color=accent, font_size=62)
    heading = Group(image, label).arrange(RIGHT, buff=0.15)
    heading.move_to(panel.get_top() + DOWN * 0.62)
    rule = Line(
        panel.get_left() + RIGHT * 0.22 + UP * 0.62,
        panel.get_right() + LEFT * 0.22 + UP * 0.62,
        color=accent,
        stroke_opacity=0.28,
        stroke_width=1.3,
    )
    state_group = metric_text(state, width=2.22).move_to(panel.get_center() + DOWN * 0.47)
    return Group(panel, heading, rule, state_group), state_group


def replace_state(scene: Scene, old: Group, lines: list[str], center: np.ndarray) -> Group:
    new = metric_text(lines, width=2.22).move_to(center)
    # FadeTransform tries to morph raster ImageMobjects and is not supported by
    # Cairo. A clean cross-fade preserves the ledger's fixed geometry.
    scene.play(FadeOut(old), FadeIn(new), run_time=0.55)
    return new


def url_row(icon_value: str, heading: str, url: str, y: float, *, accent: str) -> Group:
    image = emoji(icon_value, h=0.58).move_to(LEFT * 5.72 + UP * y)
    heading_m = cn(heading, h=0.28, bold=True, color=accent, font_size=58)
    url_m = cn(url, h=0.25, color=INK, max_width=10.0, font_size=52)
    copy = Group(heading_m, url_m).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
    copy.next_to(image, RIGHT, buff=0.30)
    rule = Line(LEFT * 5.75 + UP * (y - 0.66), RIGHT * 6.15 + UP * (y - 0.66), color=LINE, stroke_width=1.2)
    return Group(image, copy, rule)


class S00_TitleCredit(VideoScene):
    def construct(self):
        disc = emoji("💿", h=1.50).move_to(LEFT * 5.15 + UP * 0.45)
        halo = Circle(radius=1.16, color=BLUE, stroke_width=2.0, stroke_opacity=0.32).move_to(disc)

        title = cn("实体盘死了，索尼会赚吗？", h=0.93, bold=True, max_width=10.1, font_size=112)
        subtitle = cn("实体盘取消、二手流通与平台利润", h=0.36, color=MUTED, font_size=68)
        author = pill("文章、论文与视频文案：GPT 5.6 Pro", fill=VIOLET_SOFT, color=VIOLET, height=0.62)
        edition = cn("MANIM 动画重制版 · 消费者模型完整推导", h=0.27, color=BLUE, bold=True, font_size=56)
        copy = Group(title, subtitle, author, edition).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        copy.move_to(RIGHT * 1.15 + UP * 0.12)

        self.play(GrowFromCenter(halo), FadeIn(disc, scale=0.75), run_time=0.75)
        self.play(FadeIn(title, shift=UP * 0.14), run_time=0.65)
        self.play(FadeIn(subtitle), FadeIn(author, shift=UP * 0.10), FadeIn(edition), run_time=0.75)
        self.hold(1.4)


class S01_ProjectLinks(VideoScene):
    def construct(self):
        title = title_block("论文、代码与排版模板", "开放材料", accent=VIOLET)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        repo_display = REPO_URL
        release = RELEASE_NOTE
        repo_row = url_row("🧩", "公开项目仓库", repo_display, 1.65, accent=BLUE)
        release_row = url_row("📦", "Release 下载", release, 0.05, accent=GREEN)
        template_row = url_row("🧮", "Maki 的完美算术教室 LaTeX 模板", OVERLEAF_TEMPLATE_URL, -1.55, accent=VIOLET)

        self.play(LaggedStart(FadeIn(repo_row, shift=RIGHT * 0.18), FadeIn(release_row, shift=RIGHT * 0.18), FadeIn(template_row, shift=RIGHT * 0.18), lag_ratio=0.22), run_time=1.4)
        footer = note("仓库真正公开后再把地址写入成片；最终 Release 等视频完成后创建。", color=CORAL)
        footer.to_edge(DOWN, buff=0.42)
        self.play(FadeIn(footer))
        self.hold(1.3)


class S02_SteamComments(VideoScene):
    def construct(self):
        title = title_block("前阵子，Steam Machine 价格一公布", "舆论开场", accent=CORAL)
        row = media_row(
            "steam_machine_comment_",
            count=3,
            width=4.05,
            height=4.65,
            label="Steam Machine 评论截图",
        ).move_to(DOWN * 0.28)

        self.play(FadeIn(title, shift=DOWN * 0.10))
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.18) for item in row], lag_ratio=0.16), run_time=1.2)
        caption = cn("索索围着蒸斯林开 Party", h=0.34, bold=True, color=CORAL, font_size=66)
        caption.to_edge(DOWN, buff=0.36)
        self.play(FadeIn(caption, shift=UP * 0.08))
        self.hold(1.1)


class S03_SonyAnnouncement(VideoScene):
    def construct(self):
        title = title_block("结果没高兴几天", "索尼公告", accent=BLUE)
        paths = screenshot_paths("sony_announcement")
        media = framed_media(
            paths[0] if paths else None,
            10.7,
            5.05,
            label="索尼公告截图",
            filename="sony_announcement.png",
        ).move_to(DOWN * 0.27)
        timing = pill("这个抓 timing 的能力，你不得不服", fill=GOLD_SOFT, color=GOLD, height=0.54)
        timing.move_to(RIGHT * 3.7 + DOWN * 2.95)

        self.play(FadeIn(title, shift=DOWN * 0.10))
        self.play(FadeIn(media, scale=0.97), run_time=0.75)
        self.play(FadeIn(timing, shift=LEFT * 0.12))
        self.hold(1.2)


class S04_PlayerReactions(VideoScene):
    def construct(self):
        title = title_block("按理说亲爹一片苦心", "玩家反应", accent=VIOLET)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        sets = [
            ("sony_reaction_", "结果亲儿子骂得比路人还狠", VIOLET),
            ("rights_reaction_", "收藏、回血、定价、退款与停服", CORAL),
            ("poor_toy_reaction_", "“PlayStation 其实是穷人玩具”", BLUE),
        ]
        active = None
        active_caption = None
        for index, (prefix, caption_text, color) in enumerate(sets):
            row = media_row(prefix, count=3, width=4.02, height=4.45, label="玩家评论截图")
            row.move_to(DOWN * 0.18)
            caption = pill(caption_text, fill=PAPER, color=color, height=0.56)
            caption.to_edge(DOWN, buff=0.33)
            if active is None:
                self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.12) for item in row], lag_ratio=0.12), FadeIn(caption), run_time=1.0)
            else:
                self.play(FadeOut(active), FadeIn(row), FadeOut(active_caption), FadeIn(caption), run_time=0.72)
            active = row
            active_caption = caption
            self.hold(0.65 if index < 2 else 1.0)


class S05_TransactionLedger(VideoScene):
    def construct(self):
        title = title_block("一张盘，三名玩家，一次首售", "四方资产同步记账", accent=BLUE)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        specs = [
            ("🏢", "发行商", ["库存变化 0", "实体销量 0", "营收 ¥0"], BLUE, BLUE_SOFT),
            ("👩", "玩家 A", ["实体盘 0", "资金变化 ¥0", "首发买家"], VIOLET, VIOLET_SOFT),
            ("👨", "玩家 B", ["实体盘 0", "资金变化 ¥0", "二手买家"], TEAL, TEAL_SOFT),
            ("🧑", "玩家 C", ["实体盘 0", "资金变化 ¥0", "二手买家"], CORAL, CORAL_SOFT),
        ]
        columns = []
        states = []
        for spec in specs:
            column, state = entity_column(*spec[:3], accent=spec[3], fill=spec[4])
            columns.append(column)
            states.append(state)
        columns_group = Group(*columns).arrange(RIGHT, buff=0.32).move_to(UP * 0.20)
        self.play(LaggedStart(*[FadeIn(column, shift=UP * 0.12) for column in columns], lag_ratio=0.08), run_time=0.9)

        state_centers = [state.get_center() for state in states]
        disc = emoji("💿", h=0.43).move_to(columns[0].get_bottom() + UP * 0.48)
        self.play(FadeIn(disc, scale=0.7))

        # A buys the only new disc: the disc and money move in opposite directions.
        money_a = emoji("💴", h=0.38).move_to(columns[1].get_bottom() + UP * 0.48)
        disc_a_target = columns[1].get_bottom() + UP * 0.48
        self.play(
            disc.animate.move_to(disc_a_target),
            money_a.animate.move_to(columns[0].get_bottom() + UP * 0.48),
            run_time=0.95,
        )
        states[0] = replace_state(self, states[0], ["库存变化 -1", "实体销量 +1", "营收 +¥500"], state_centers[0])
        states[1] = replace_state(self, states[1], ["实体盘 +1", "资金 -¥500", "首发完成"], state_centers[1])
        self.play(FadeOut(money_a), run_time=0.25)

        # A resells to B for 350 and separately pays 20 in friction.
        money_b = emoji("💴", h=0.38).move_to(columns[2].get_bottom() + UP * 0.48)
        friction = Group(emoji("📦", h=0.33), cn("摩擦 ¥20", h=0.22, color=GOLD, bold=True, font_size=48)).arrange(RIGHT, buff=0.08)
        friction.move_to((columns[1].get_bottom() + columns[2].get_bottom()) / 2 + UP * 0.48)
        self.play(
            disc.animate.move_to(columns[2].get_bottom() + UP * 0.48),
            money_b.animate.move_to(columns[1].get_bottom() + UP * 0.48),
            FadeIn(friction, shift=UP * 0.08),
            run_time=0.95,
        )
        states[1] = replace_state(self, states[1], ["实体盘 +1 → -1", "资金 -500 +350 -20", "净现金支出 ¥170"], state_centers[1])
        states[2] = replace_state(self, states[2], ["实体盘 +1", "资金 -¥350", "从 A 接盘"], state_centers[2])
        self.play(FadeOut(money_b), FadeOut(friction), run_time=0.28)

        # B later resells the same disc to C for 250.
        money_c = emoji("💴", h=0.38).move_to(columns[3].get_bottom() + UP * 0.48)
        self.play(
            disc.animate.move_to(columns[3].get_bottom() + UP * 0.48),
            money_c.animate.move_to(columns[2].get_bottom() + UP * 0.48),
            run_time=0.95,
        )
        states[2] = replace_state(self, states[2], ["实体盘 +1 → -1", "资金 -350 +250", "再转给 C"], state_centers[2])
        states[3] = replace_state(self, states[3], ["实体盘 +1", "资金 -¥250", "当前持有人"], state_centers[3])
        self.play(FadeOut(money_c), run_time=0.25)

        counts = Group(
            pill("合法玩家：1 → 2 → 3", fill=GREEN_SOFT, color=GREEN),
            pill("厂商实体销量：始终 1", fill=BLUE_SOFT, color=BLUE),
        ).arrange(RIGHT, buff=0.30)
        counts.move_to(DOWN * 2.12)
        question = cn(
            "关键问题：B 和 C 未来愿意出多少钱接盘，会不会影响 A 今天敢不敢买首发？",
            h=0.34,
            bold=True,
            color=CORAL,
            max_width=12.6,
            font_size=65,
        ).to_edge(DOWN, buff=0.34)
        self.play(FadeIn(counts, shift=UP * 0.08), FadeIn(question, shift=UP * 0.08))
        self.hold(1.55)


class S06_CashCostComparison(VideoScene):
    def construct(self):
        title = title_block("同样标价，不同现金流", "确定会卖的说明性例子", accent=GREEN)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        axis = NumberLine(
            x_range=[0, 500, 100],
            length=9.7,
            include_numbers=True,
            font_size=28,
            color=MUTED,
            decimal_number_config={"color": MUTED},
        ).move_to(DOWN * 1.22)
        resale_label = cn("有二手市场", h=0.30, bold=True, color=GREEN, font_size=60).move_to(LEFT * 5.55 + UP * 0.88)
        locked_label = cn("不可转让", h=0.30, bold=True, color=RED, font_size=60).move_to(LEFT * 5.55 + DOWN * 0.35)
        self.play(Create(axis), FadeIn(resale_label), FadeIn(locked_label))

        start_x = axis.n2p(0)[0]
        scale = (axis.n2p(500)[0] - start_x) / 500

        def cost_bar(value: float, y: float) -> Rectangle:
            bar = Rectangle(width=value * scale, height=0.44, fill_color=RED, fill_opacity=0.88, stroke_opacity=0)
            bar.move_to(np.array([start_x + bar.width / 2, y, 0]))
            return bar

        resale_bar = cost_bar(500, 0.88)
        locked = Rectangle(width=500 * scale, height=0.42, fill_color=RED, fill_opacity=0.88, stroke_opacity=0)
        locked.move_to(np.array([start_x + locked.width / 2, -0.35, 0]))

        initial = pill("先付首购价 500", fill=RED_SOFT, color=RED).move_to(LEFT * 3.95 + UP * 2.10)
        net_caption = cn("A 的净现金支出", h=0.25, color=MUTED, bold=True, font_size=54).move_to(RIGHT * 5.05 + UP * 1.73)
        net_value = latex("500", h=0.54, color=RED).next_to(net_caption, DOWN, buff=0.08)
        self.play(FadeIn(initial), GrowFromEdge(resale_bar, LEFT), GrowFromEdge(locked, LEFT), FadeIn(net_caption), FadeIn(net_value), run_time=0.85)

        x500 = axis.n2p(500)[0]
        x150 = axis.n2p(150)[0]
        x170 = axis.n2p(170)[0]

        def recovered_bar(start: float) -> Rectangle:
            bar = Rectangle(
                width=(500 - start) * scale,
                height=0.44,
                fill_color=GREEN,
                fill_opacity=0.30,
                stroke_color=GREEN,
                stroke_opacity=0.42,
                stroke_width=1.2,
            )
            bar.move_to(np.array([axis.n2p(start)[0] + bar.width / 2, 0.88, 0]))
            return bar

        recovery_arrow = Arrow(
            np.array([x500, 1.48, 0]),
            np.array([x150, 1.48, 0]),
            buff=0,
            color=GREEN,
            stroke_width=5,
            max_tip_length_to_length_ratio=0.06,
        )
        recovery_label = Group(
            emoji("💴", h=0.34),
            cn("转售回流 −350", h=0.27, bold=True, color=GREEN, font_size=56),
        ).arrange(RIGHT, buff=0.10).next_to(recovery_arrow, UP, buff=0.08)
        resale_150 = cost_bar(150, 0.88)
        recovered_350 = recovered_bar(150)
        value_150 = latex("150", h=0.54, color=RED).move_to(net_value)
        self.play(
            GrowArrow(recovery_arrow),
            FadeIn(recovery_label, shift=UP * 0.06),
            Transform(resale_bar, resale_150),
            GrowFromEdge(recovered_350, RIGHT),
            Transform(net_value, value_150),
            run_time=1.0,
        )

        friction_arrow = Arrow(
            np.array([x150, 0.35, 0]),
            np.array([x170, 0.35, 0]),
            buff=0,
            color=GOLD,
            stroke_width=5,
            max_tip_length_to_length_ratio=0.32,
        )
        friction_label = Group(
            emoji("📦", h=0.32),
            cn("交易摩擦 +20", h=0.26, bold=True, color=GOLD, font_size=54),
        ).arrange(RIGHT, buff=0.09).next_to(friction_arrow, DOWN, buff=0.09)
        resale_170 = cost_bar(170, 0.88)
        recovered_330 = recovered_bar(170)
        friction_strip = Rectangle(
            width=20 * scale,
            height=0.08,
            fill_color=GOLD,
            fill_opacity=1,
            stroke_opacity=0,
        ).move_to(np.array([(x150 + x170) / 2, 1.05, 0]))
        value_170 = latex("170", h=0.54, color=RED).move_to(net_value)
        guide = DashedLine(
            np.array([x170, -1.15, 0]),
            np.array([x170, 1.18, 0]),
            color=RED,
            stroke_width=1.8,
            dash_length=0.08,
            stroke_opacity=0.48,
        )
        self.play(
            GrowArrow(friction_arrow),
            FadeIn(friction_label, shift=UP * 0.05),
            Transform(resale_bar, resale_170),
            Transform(recovered_350, recovered_330),
            GrowFromEdge(friction_strip, LEFT),
            Transform(net_value, value_170),
            Create(guide),
            run_time=0.85,
        )

        formula_resale = latex(r"500-350+20=170", h=0.54, color=INK)
        formula_resale.set_color_by_tex("350", GREEN)
        formula_resale.set_color_by_tex("20", GOLD)
        formula_resale.set_color_by_tex("170", RED)
        formula_resale.move_to(DOWN * 2.30)
        disclaimer = note("这里只比较确定转售时的现金流；未来价格、保存价值和格式便利还没进入。", color=CORAL)
        disclaimer.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(formula_resale, shift=UP * 0.10), FadeIn(disclaimer))
        self.hold(1.35)


class S07_DurableAging(VideoScene):
    def construct(self):
        title = title_block("普通耐用品，会真的被用旧", "物理磨损", accent=CORAL)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        centers = [LEFT * 4.35 + UP * 0.45, UP * 0.45, RIGHT * 4.35 + UP * 0.45]
        headings = Group(
            cn("汽车", h=0.32, bold=True, color=CORAL, font_size=62).move_to(centers[0] + UP * 1.30),
            cn("衣服", h=0.32, bold=True, color=TEAL, font_size=62).move_to(centers[1] + UP * 1.30),
            cn("书", h=0.32, bold=True, color=VIOLET, font_size=62).move_to(centers[2] + UP * 1.30),
        )
        self.play(FadeIn(headings))

        car_new = emoji("🚗", h=0.92).move_to(centers[0] + LEFT * 0.75)
        car_old = emoji("🚗", h=0.92).set_color("#656A6E").move_to(centers[0] + RIGHT * 0.75)
        shirt_new = emoji("👕", h=0.92).move_to(centers[1] + LEFT * 0.75)
        shirt_old = emoji("👕", h=0.92).move_to(centers[1] + RIGHT * 0.75)
        book_new = emoji("📖", h=0.98).move_to(centers[2] + LEFT * 0.75)
        book_old = emoji("📖", h=0.98).move_to(centers[2] + RIGHT * 0.75).rotate(-0.035)
        arrows = Group(
            Arrow(car_new.get_right(), car_old.get_left(), color=CORAL, stroke_width=3.5, buff=0.12),
            Arrow(shirt_new.get_right(), shirt_old.get_left(), color=TEAL, stroke_width=3.5, buff=0.12),
            Arrow(book_new.get_right(), book_old.get_left(), color=VIOLET, stroke_width=3.5, buff=0.12),
        )
        self.play(FadeIn(car_new), FadeIn(shirt_new), FadeIn(book_new))
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in arrows], lag_ratio=0.12), FadeIn(car_old), FadeIn(shirt_old), FadeIn(book_old), run_time=0.95)

        car_wear = cn("颜色、机械状态变旧", h=0.25, bold=True, color=CORAL, font_size=52).move_to(centers[0] + DOWN * 0.95)

        pill_positions = [
            LEFT * 0.24 + UP * 0.20,
            RIGHT * 0.17 + UP * 0.08,
            LEFT * 0.08 + DOWN * 0.22,
            RIGHT * 0.29 + DOWN * 0.31,
            LEFT * 0.29 + DOWN * 0.39,
        ]
        fuzz = Group(*[Dot(shirt_old.get_center() + offset, radius=0.055, color="#D8E2E4") for offset in pill_positions])
        fuzz.add(*[Circle(radius=0.085, color="#9BB4B2", stroke_width=1.4).move_to(dot) for dot in fuzz.copy()])

        shirt_wear = cn("表面出现明显毛球", h=0.25, bold=True, color=TEAL, font_size=52).move_to(centers[1] + DOWN * 0.95)

        # A magnified curved page edge replaces the old unexplained triangle.
        callout_center = centers[2] + DOWN * 1.13
        callout = Circle(radius=0.58, fill_color=PAPER, fill_opacity=1, stroke_color=VIOLET, stroke_width=2).move_to(callout_center)
        page = RoundedRectangle(width=0.78, height=0.70, corner_radius=0.05, fill_color="#FFFDF8", fill_opacity=1, stroke_color="#B8A7D8", stroke_width=1.4).move_to(callout_center)
        page_corner = page.get_corner(DR)
        curl_shadow = CubicBezier(
            page_corner + LEFT * 0.48 + UP * 0.02,
            page_corner + LEFT * 0.22 + UP * 0.01,
            page_corner + LEFT * 0.05 + UP * 0.25,
            page_corner + LEFT * 0.03 + UP * 0.48,
        ).set_stroke("#736781", width=8, opacity=0.16)
        curl = curl_shadow.copy().set_stroke(GOLD, width=4.5, opacity=1)
        connector = DashedLine(book_old.get_bottom() + RIGHT * 0.12, callout.get_top(), color=VIOLET, stroke_width=1.6, dash_length=0.08)
        book_wear = cn("放大：页角从直线翘成弧线", h=0.23, bold=True, color=VIOLET, font_size=50).next_to(callout, DOWN, buff=0.12)

        self.play(
            FadeIn(car_wear),
            LaggedStart(*[GrowFromCenter(dot) for dot in fuzz], lag_ratio=0.06),
            FadeIn(shirt_wear),
            Create(connector),
            FadeIn(callout),
            FadeIn(page),
            Create(curl_shadow),
            Create(curl),
            FadeIn(book_wear),
            run_time=1.35,
        )
        time = Group(emoji("⏳", h=0.45), cn("使用时间增加", h=0.27, bold=True, color=MUTED, font_size=56)).arrange(RIGHT, buff=0.13)
        time.move_to(DOWN * 2.28)
        conclusion = cn("物理状态变差，使用质量也跟着下降", h=0.35, bold=True, color=CORAL, font_size=68)
        conclusion.to_edge(DOWN, buff=0.38)
        self.play(FadeIn(time), FadeIn(conclusion, shift=UP * 0.08))
        self.hold(1.2)


class S08_DiscValuePaths(VideoScene):
    def construct(self):
        title = title_block("游戏盘：两种价值，分道扬镳", "耐用品外壳，快速过时的内容", accent=TEAL)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        disc = emoji("💿", h=1.55).move_to(LEFT * 5.65 + UP * 0.35)
        source = disc.get_center() + RIGHT * 1.10
        physical_label = cn("物理质量", h=0.29, bold=True, color=TEAL, font_size=60).move_to(source + UP * 0.26)
        consumption_label = cn("消费价值", h=0.29, bold=True, color=CORAL, font_size=60).move_to(source + DOWN * 0.26)
        self.play(FadeIn(disc, scale=0.8))
        self.play(FadeIn(physical_label), FadeIn(consumption_label), run_time=0.45)

        axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 1.0, 0.2],
            x_length=7.45,
            y_length=4.45,
            axis_config={"color": MUTED, "stroke_width": 2.2, "include_ticks": True},
            tips=False,
        ).move_to(RIGHT * 1.85 + DOWN * 0.25)
        x_label = cn("时间", h=0.24, color=MUTED, bold=True, font_size=52).next_to(axes.x_axis, RIGHT, buff=0.12)
        y_label = cn("价值", h=0.24, color=MUTED, bold=True, font_size=52).next_to(axes.y_axis, UP, buff=0.10)
        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), run_time=0.8)

        origin = axes.c2p(0, 0.96)
        self.play(physical_label.animate.move_to(origin), consumption_label.animate.move_to(origin), run_time=0.72)
        physical_curve = axes.plot(lambda x: 0.96 - 0.08 * x / 10, x_range=[0, 10], color=TEAL, stroke_width=5)
        consumption_curve = axes.plot(lambda x: 0.96 - 0.78 * (x / 10) ** 0.62, x_range=[0, 10], color=CORAL, stroke_width=5)
        self.play(
            Create(physical_curve),
            physical_label.animate.move_to(axes.c2p(8.3, 0.96 - 0.08 * 0.83) + UP * 0.30),
            run_time=1.0,
        )
        self.play(
            Create(consumption_curve),
            consumption_label.animate.move_to(axes.c2p(7.1, 0.96 - 0.78 * (0.71) ** 0.62) + DOWN * 0.38),
            run_time=1.0,
        )
        caption = cn("盘还能读，不代表“现在就想玩”的价值还一样高", h=0.34, bold=True, color=INK, font_size=66)
        caption.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(caption, shift=UP * 0.08))
        self.hold(1.2)


class S09_ResaleVsPiracy(VideoScene):
    def construct(self):
        title = title_block("盗版是复制，转售是移动", "同一时点的访问权数量", accent=VIOLET)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        divider = Line(UP * 2.25, DOWN * 2.45, color=LINE, stroke_width=1.6)
        self.play(Create(divider))

        left_title = pill("盗版", fill=RED_SOFT, color=RED, height=0.56).move_to(LEFT * 3.55 + UP * 2.10)
        right_title = pill("转售", fill=GREEN_SOFT, color=GREEN, height=0.56).move_to(RIGHT * 3.55 + UP * 2.10)
        self.play(FadeIn(left_title), FadeIn(right_title))

        pirate_a = labeled_emoji("👩", "A", emoji_h=0.88, color=RED).move_to(LEFT * 5.20 + UP * 0.30)
        pirate_b = labeled_emoji("👨", "B", emoji_h=0.88, color=RED).move_to(LEFT * 1.90 + UP * 0.30)
        resale_a = labeled_emoji("👩", "A", emoji_h=0.88, color=GREEN).move_to(RIGHT * 1.90 + UP * 0.30)
        resale_b = labeled_emoji("👨", "B", emoji_h=0.88, color=GREEN).move_to(RIGHT * 5.20 + UP * 0.30)
        people = Group(pirate_a, pirate_b, resale_a, resale_b)
        self.play(FadeIn(people))

        pirate_disc = emoji("💿", h=0.62).move_to(LEFT * 5.20 + UP * 1.05)
        resale_disc = emoji("💿", h=0.62).move_to(RIGHT * 1.90 + UP * 1.05)
        self.play(FadeIn(pirate_disc), FadeIn(resale_disc))

        pirate_copy = pirate_disc.copy()
        pirate_arrow = Arrow(LEFT * 4.55 + UP * 1.05, LEFT * 2.55 + UP * 1.05, color=RED, stroke_width=4, buff=0.1)
        resale_arrow = Arrow(RIGHT * 2.55 + UP * 1.05, RIGHT * 4.55 + UP * 1.05, color=GREEN, stroke_width=4, buff=0.1)
        self.play(Create(pirate_arrow), Create(resale_arrow))
        self.play(pirate_copy.animate.move_to(LEFT * 1.90 + UP * 1.05), resale_disc.animate.move_to(RIGHT * 5.20 + UP * 1.05), run_time=0.95)

        count_left_label = cn("可同时使用的访问权", h=0.27, color=MUTED, font_size=54).move_to(LEFT * 3.55 + DOWN * 1.25)
        count_right_label = count_left_label.copy().move_to(RIGHT * 3.55 + DOWN * 1.25)
        count_left = latex("1", h=0.72, color=RED).move_to(LEFT * 3.55 + DOWN * 1.92)
        count_right = latex("1", h=0.72, color=GREEN).move_to(RIGHT * 3.55 + DOWN * 1.92)
        self.play(FadeIn(count_left_label), FadeIn(count_right_label), FadeIn(count_left), FadeIn(count_right))
        self.play(Transform(count_left, latex("2", h=0.72, color=RED).move_to(count_left)), Indicate(count_right, color=GREEN), run_time=0.85)
        footer = cn("转售没有复制一份盘：A 失去访问，B 才得到访问", h=0.34, bold=True, color=GREEN, font_size=65)
        footer.to_edge(DOWN, buff=0.34)
        self.play(FadeIn(footer, shift=UP * 0.08))
        self.hold(1.25)


class S10_TwoEffects(VideoScene):
    def construct(self):
        title = title_block("实体盘同时推着两股相反的力量", "净效应先不下结论", accent=GOLD)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        center_disc = emoji("💿", h=1.15).move_to(UP * 1.12)
        left = Group(
            emoji("🚀", h=0.76),
            cn("首购资本化", h=0.34, bold=True, color=GREEN, font_size=66),
            cn("未来能卖 → A 今天更敢买", h=0.26, color=GREEN, font_size=54),
        ).arrange(DOWN, buff=0.15).move_to(LEFT * 4.35 + DOWN * 0.30)
        right = Group(
            emoji("🏷️", h=0.76),
            cn("二手存量挤出", h=0.34, bold=True, color=RED, font_size=66),
            cn("旧盘回流 → D 未来少买新盘", h=0.26, color=RED, font_size=54),
        ).arrange(DOWN, buff=0.15).move_to(RIGHT * 4.35 + DOWN * 0.30)
        left_arrow = Arrow(center_disc.get_left(), left.get_top() + UP * 0.06, color=GREEN, stroke_width=5, buff=0.25)
        right_arrow = Arrow(center_disc.get_right(), right.get_top() + UP * 0.06, color=RED, stroke_width=5, buff=0.25)
        self.play(FadeIn(center_disc, scale=0.8))
        self.play(Create(left_arrow), FadeIn(left, shift=RIGHT * 0.12), Create(right_arrow), FadeIn(right, shift=LEFT * 0.12), run_time=1.0)

        beam = Line(LEFT * 3.1, RIGHT * 3.1, color=INK, stroke_width=5).move_to(DOWN * 1.55)
        pivot = Triangle(fill_color=INK, fill_opacity=1, stroke_opacity=0).scale(0.24).rotate(PI).next_to(beam, DOWN, buff=-0.02)
        green_weight = pill("首购增加", fill=GREEN_SOFT, color=GREEN).move_to(beam.get_left() + DOWN * 0.43)
        red_weight = pill("后期替代", fill=RED_SOFT, color=RED).move_to(beam.get_right() + DOWN * 0.43)
        balance = Group(beam, pivot, green_weight, red_weight)
        self.play(FadeIn(balance))
        self.play(balance.animate.rotate(0.10, about_point=pivot.get_top()), run_time=0.45)
        self.play(balance.animate.rotate(-0.20, about_point=pivot.get_top()), run_time=0.70)
        self.play(balance.animate.rotate(0.10, about_point=pivot.get_top()), run_time=0.45)

        question = cn("厂商占便宜还是吃亏，要看哪一边更多、哪一边更强", h=0.40, bold=True, color=INK, font_size=72)
        question.to_edge(DOWN, buff=0.36)
        self.play(FadeIn(question, shift=UP * 0.10))
        self.hold(1.35)


class S11_ConsumerOptionTree(VideoScene):
    def construct(self):
        title = title_block("“回血”不是一个减法，而是未来的选择权", "消费者模型 · 图示先于公式", accent=VIOLET)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        # Beat 1: build the two future actions from one owned disc.
        root = Group(
            emoji("👩", h=0.74),
            emoji("💿", h=0.60),
            cn("A 在未来时点 T", h=0.28, bold=True, color=VIOLET, font_size=58),
        ).arrange(RIGHT, buff=0.12).move_to(LEFT * 5.15 + UP * 0.18)

        sell_panel = flat_panel(7.10, 1.45, fill=GREEN_SOFT, stroke=GREEN).move_to(RIGHT * 1.65 + UP * 1.05)
        keep_panel = flat_panel(7.10, 1.45, fill=BLUE_SOFT, stroke=BLUE).move_to(RIGHT * 1.65 + DOWN * 0.78)
        sell_head = Group(emoji("💸", h=0.52), cn("卖掉", h=0.29, bold=True, color=GREEN, font_size=60)).arrange(RIGHT, buff=0.10)
        keep_head = Group(emoji("🗄️", h=0.52), cn("保存", h=0.29, bold=True, color=BLUE, font_size=60)).arrange(RIGHT, buff=0.10)
        sell_head.move_to(sell_panel.get_left() + RIGHT * 0.70)
        keep_head.move_to(keep_panel.get_left() + RIGHT * 0.70)

        sale_price = Group(emoji("🏷️", h=0.42), latex(r"S_T", h=0.40, color=GREEN), cn("未来卖价", h=0.21, color=GREEN, font_size=48)).arrange(DOWN, buff=0.05)
        friction = Group(emoji("📦", h=0.42), latex(r"\tau_i", h=0.40, color=GOLD), cn("全部交易摩擦", h=0.21, color=GOLD, font_size=48)).arrange(DOWN, buff=0.05)
        sale_net = Group(latex(r"S_T-\tau_i", h=0.48, color=GREEN), cn("卖出净收入", h=0.22, bold=True, color=GREEN, font_size=50)).arrange(DOWN, buff=0.07)
        sale_price.move_to(sell_panel.get_center() + LEFT * 1.25)
        minus = latex("-", h=0.38, color=MUTED).move_to(sell_panel.get_center())
        friction.move_to(sell_panel.get_center() + RIGHT * 1.05)
        sale_net.move_to(sell_panel.get_right() + LEFT * 0.78)
        net_arrow = Arrow(friction.get_right() + RIGHT * 0.10, sale_net.get_left(), color=GREEN, stroke_width=3.5, buff=0.08)

        keep_value = Group(latex(r"K_i", h=0.52, color=BLUE), cn("收藏、重玩、借用与省事的价值", h=0.24, color=BLUE, bold=True, font_size=52)).arrange(DOWN, buff=0.10)
        keep_value.move_to(keep_panel.get_center() + RIGHT * 0.65)
        sell_branch = Arrow(root.get_right(), sell_panel.get_left(), color=GREEN, stroke_width=4, buff=0.20)
        keep_branch = Arrow(root.get_right(), keep_panel.get_left(), color=BLUE, stroke_width=4, buff=0.20)

        branch_visual = Group(root, sell_panel, keep_panel, sell_head, keep_head, sale_price, minus, friction, net_arrow, sale_net, keep_value, sell_branch, keep_branch)
        self.play(FadeIn(root), FadeIn(sell_panel), FadeIn(keep_panel), GrowArrow(sell_branch), GrowArrow(keep_branch), FadeIn(sell_head), FadeIn(keep_head), run_time=0.9)
        self.play(FadeIn(sale_price), FadeIn(minus), FadeIn(friction), GrowArrow(net_arrow), FadeIn(sale_net), FadeIn(keep_value), run_time=1.0)

        choice_note = cn("未来只执行价值更高的那条路", h=0.33, bold=True, color=VIOLET, font_size=64).move_to(DOWN * 2.05)
        self.play(keep_panel.animate.set_opacity(0.22), keep_head.animate.set_opacity(0.22), keep_value.animate.set_opacity(0.22), Indicate(sale_net, color=GREEN), FadeIn(choice_note), run_time=0.85)
        self.play(keep_panel.animate.set_opacity(1), keep_head.animate.set_opacity(1), keep_value.animate.set_opacity(1), sell_panel.animate.set_opacity(0.22), sell_head.animate.set_opacity(0.22), Group(sale_price, minus, friction, net_arrow, sale_net).animate.set_opacity(0.22), Indicate(keep_value, color=BLUE), run_time=0.75)
        self.play(branch_visual.animate.set_opacity(0.18), run_time=0.55)
        choice_formula = latex(r"\max\{K_i,\,S_T-\tau_i\}", h=0.66, color=INK).move_to(DOWN * 0.12)
        choice_formula.set_color_by_tex("K_i", BLUE)
        choice_formula.set_color_by_tex("S_T", GREEN)
        choice_formula.set_color_by_tex("\\tau_i", GOLD)
        self.play(FadeIn(choice_formula, shift=UP * 0.10))
        self.hold(0.50)
        self.play(FadeOut(branch_visual), FadeOut(choice_note), FadeOut(choice_formula), run_time=0.65)

        # Beat 2: K is a floor; only the part above it becomes option value.
        step_label = pill("保存价值是一条地板", fill=BLUE_SOFT, color=BLUE).move_to(UP * 1.92)
        value_axis = NumberLine(x_range=[0, 10, 1], length=9.4, include_ticks=False, include_tip=True, color=MUTED).move_to(UP * 0.10)
        axis_label = cn("未来价值", h=0.24, color=MUTED, bold=True, font_size=52).next_to(value_axis, RIGHT, buff=0.12)
        k_x = value_axis.n2p(4.0)[0]
        high_x = value_axis.n2p(7.2)[0]
        low_x = value_axis.n2p(2.3)[0]
        k_marker = Line(np.array([k_x, -0.38, 0]), np.array([k_x, 0.62, 0]), color=BLUE, stroke_width=5)
        k_label = Group(latex(r"K_i", h=0.42, color=BLUE), cn("保存价值", h=0.22, color=BLUE, bold=True, font_size=50)).arrange(DOWN, buff=0.05).next_to(k_marker, UP, buff=0.10)
        sale_marker = Line(np.array([high_x, -0.38, 0]), np.array([high_x, 0.62, 0]), color=GREEN, stroke_width=5)
        sale_label = Group(latex(r"S_T-\tau_i", h=0.40, color=GREEN), cn("卖出净收入", h=0.22, color=GREEN, bold=True, font_size=50)).arrange(DOWN, buff=0.05).next_to(sale_marker, UP, buff=0.10)
        option_segment = Line(np.array([k_x, -0.12, 0]), np.array([high_x, -0.12, 0]), color=VIOLET, stroke_width=14)
        option_label = cn("超过 K 的紫色部分才是额外价值", h=0.28, bold=True, color=VIOLET, font_size=58).next_to(option_segment, DOWN, buff=0.28)
        floor_visual = Group(step_label, value_axis, axis_label, k_marker, k_label, sale_marker, sale_label)
        self.play(FadeIn(step_label), Create(value_axis), FadeIn(axis_label), Create(k_marker), FadeIn(k_label), Create(sale_marker), FadeIn(sale_label), run_time=0.95)
        self.play(Create(option_segment), FadeIn(option_label), run_time=0.75)

        zero = Group(Dot(np.array([k_x, -0.12, 0]), radius=0.10, color=VIOLET), latex("0", h=0.38, color=VIOLET)).arrange(DOWN, buff=0.10).move_to(np.array([k_x, -0.90, 0])).set_opacity(0)
        low_marker_target = sale_marker.copy().move_to(np.array([low_x, 0.12, 0]))
        low_label_target = sale_label.copy().next_to(low_marker_target, UP, buff=0.10)
        high_marker_target = Line(np.array([high_x, -0.38, 0]), np.array([high_x, 0.62, 0]), color=GREEN, stroke_width=5)
        high_label_target = sale_label.copy().next_to(high_marker_target, UP, buff=0.10)
        self.play(Transform(sale_marker, low_marker_target), sale_label.animate.move_to(low_label_target), FadeOut(option_segment), FadeOut(option_label), zero.animate.set_opacity(1), run_time=0.85)
        self.play(Transform(sale_marker, high_marker_target), sale_label.animate.move_to(high_label_target), FadeOut(zero), FadeIn(option_segment), FadeIn(option_label), run_time=0.80)

        formula_rail = latex(r"(S_T-\tau_i-K_i)^+", h=0.62, color=VIOLET).move_to(DOWN * 2.14)
        formula_rail.set_color_by_tex("S_T", GREEN)
        formula_rail.set_color_by_tex("\\tau_i", GOLD)
        formula_rail.set_color_by_tex("K_i", BLUE)
        self.play(floor_visual.animate.set_opacity(0.20), option_segment.animate.set_stroke(opacity=1), option_label.animate.set_opacity(1), FadeIn(formula_rail, shift=UP * 0.08), run_time=0.65)
        self.hold(0.55)

        # Beat 3: show uncertainty as four copies of the same visual rule.
        self.play(FadeOut(floor_visual), FadeOut(option_segment), FadeOut(option_label), run_time=0.55)
        uncertainty_label = pill("未来二手价格还不确定", fill=GOLD_SOFT, color=GOLD).move_to(UP * 1.95)

        def future_state(x: float, heading: str, probability: str, sale_width: float, accent: str) -> tuple[Group, Line]:
            panel = flat_panel(2.62, 2.85, fill=PAPER, stroke=LINE).move_to(np.array([x, 0.10, 0]))
            head = cn(heading, h=0.27, bold=True, color=accent, font_size=56).move_to(panel.get_top() + DOWN * 0.36)
            origin_x = panel.get_left()[0] + 0.35
            keep_y = panel.get_center()[1] + 0.32
            sale_y = panel.get_center()[1] - 0.34
            keep_bar = Line(np.array([origin_x, keep_y, 0]), np.array([origin_x + 1.05, keep_y, 0]), color=BLUE, stroke_width=8)
            sale_bar = Line(np.array([origin_x, sale_y, 0]), np.array([origin_x + sale_width, sale_y, 0]), color=GREEN, stroke_width=8)
            keep_tag = latex(r"K_i", h=0.28, color=BLUE).next_to(keep_bar, LEFT, buff=0.07)
            sale_tag = latex(r"S_T-\tau_i", h=0.25, color=GREEN).next_to(sale_bar, LEFT, buff=0.07)
            prob = latex(probability, h=0.32, color=accent).move_to(panel.get_bottom() + UP * 0.30)
            extra_start = origin_x + 1.05
            extra_end = origin_x + max(1.05, sale_width)
            extra = Line(np.array([extra_start, sale_y, 0]), np.array([extra_end, sale_y, 0]), color=VIOLET, stroke_width=12)
            if sale_width <= 1.05:
                extra.set_opacity(0)
            base = Group(panel, head, keep_bar, sale_bar, keep_tag, sale_tag, prob)
            return base, extra

        state_specs = [
            (-4.55, "高价", r"p_1", 1.85, GREEN),
            (-1.52, "普通", r"p_2", 1.35, GOLD),
            (1.52, "低价", r"p_3", 0.76, CORAL),
            (4.55, "卖不掉", r"p_4", 0.18, RED),
        ]
        state_bases = Group()
        extra_segments = Group()
        for spec in state_specs:
            base, extra = future_state(*spec)
            state_bases.add(base)
            extra_segments.add(extra)
        self.play(FadeIn(uncertainty_label), LaggedStart(*[FadeIn(base, shift=UP * 0.08) for base in state_bases], lag_ratio=0.10), LaggedStart(*[Create(segment) for segment in extra_segments], lag_ratio=0.10), run_time=1.10)

        highlight = SurroundingRectangle(state_bases[0], color=VIOLET, stroke_width=3, buff=0.06)
        self.play(FadeIn(highlight), *[state_bases[j].animate.set_opacity(1 if j == 0 else 0.22) for j in range(4)], run_time=0.45)
        for index in range(1, 4):
            target = SurroundingRectangle(state_bases[index], color=VIOLET, stroke_width=3, buff=0.06)
            self.play(Transform(highlight, target), *[state_bases[j].animate.set_opacity(1 if j == index else 0.22) for j in range(4)], run_time=0.38)
        self.play(FadeOut(highlight), *[base.animate.set_opacity(0.20) for base in state_bases], *[segment.animate.set_opacity(1 if index < 2 else 0) for index, segment in enumerate(extra_segments)], run_time=0.55)

        expectation_formula = latex(r"\mathbb E\!\left[(S_T-\tau_i-K_i)^+\right]", h=0.58, color=VIOLET).move_to(DOWN * 2.14)
        expectation_formula.set_color_by_tex("S_T", GREEN)
        expectation_formula.set_color_by_tex("\\tau_i", GOLD)
        expectation_formula.set_color_by_tex("K_i", BLUE)
        weighting_note = cn("只把紫色部分按各状态概率加权平均", h=0.25, bold=True, color=VIOLET, font_size=52).next_to(expectation_formula, UP, buff=0.13)
        self.play(TransformMatchingTex(formula_rail, expectation_formula), FadeIn(weighting_note), run_time=0.85)
        formula_rail = expectation_formula
        self.hold(0.55)

        # Beat 4: move the expected purple value back to today and discount it.
        self.play(FadeOut(state_bases), FadeOut(extra_segments), FadeOut(uncertainty_label), FadeOut(weighting_note), run_time=0.55)
        future_bar = Rectangle(width=4.20, height=0.50, fill_color=VIOLET, fill_opacity=0.82, stroke_opacity=0).move_to(UP * 0.25)
        future_bar_label = cn("T 时点的期望额外价值", h=0.27, bold=True, color=VIOLET, font_size=56).next_to(future_bar, UP, buff=0.18)
        time_arrow = Arrow(RIGHT * 3.20 + DOWN * 0.85, LEFT * 3.20 + DOWN * 0.85, color=GOLD, stroke_width=4, buff=0)
        time_labels = Group(pill("未来 T", fill=GOLD_SOFT, color=GOLD), pill("今天 0", fill=BLUE_SOFT, color=BLUE))
        time_labels[0].next_to(time_arrow.get_start(), UP, buff=0.12)
        time_labels[1].next_to(time_arrow.get_end(), UP, buff=0.12)
        beta = Group(latex(r"\beta_i", h=0.44, color=GOLD), cn("折现后缩短", h=0.24, color=GOLD, bold=True, font_size=52)).arrange(RIGHT, buff=0.12).move_to(DOWN * 1.42)
        self.play(FadeIn(future_bar), FadeIn(future_bar_label), GrowArrow(time_arrow), FadeIn(time_labels), FadeIn(beta), run_time=0.85)
        today_bar = future_bar.copy().stretch_to_fit_width(3.15).move_to(LEFT * 1.55 + UP * 0.25)
        self.play(Transform(future_bar, today_bar), run_time=0.75)
        final_visual = Group(future_bar, future_bar_label, time_arrow, time_labels, beta)

        final_formula = latex(r"\Omega_i=\beta_i\,\mathbb E\!\left[(S_T-\tau_i-K_i)^+\right]", h=0.67, color=VIOLET).move_to(UP * 1.62)
        final_formula.set_color_by_tex("\\beta_i", GOLD)
        final_formula.set_color_by_tex("S_T", GREEN)
        final_formula.set_color_by_tex("\\tau_i", GOLD)
        final_formula.set_color_by_tex("K_i", BLUE)
        self.play(final_visual.animate.set_opacity(0.16), TransformMatchingTex(formula_rail, final_formula), run_time=0.95)
        self.play(FadeOut(final_visual), run_time=0.35)

        # Beat 5: the positive-part payoff itself demonstrates the option.
        option_title = cn("转售期权：有权卖出，没有义务卖出", h=0.38, bold=True, color=VIOLET, font_size=70).move_to(UP * 0.75)
        payoff_axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[0, 3, 1],
            x_length=6.25,
            y_length=2.45,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 2},
        ).move_to(DOWN * 1.05)
        payoff = VGroup(
            Line(payoff_axes.c2p(-3, 0), payoff_axes.c2p(0, 0), color=VIOLET, stroke_width=5),
            Line(payoff_axes.c2p(0, 0), payoff_axes.c2p(3, 3), color=VIOLET, stroke_width=5),
        )
        x_label = latex(r"x=S_T-\tau_i-K_i", h=0.32, color=INK).next_to(payoff_axes.x_axis, DOWN, buff=0.16)
        y_label = latex(r"x^+", h=0.32, color=VIOLET).next_to(payoff_axes.y_axis, UP, buff=0.08)
        no_sell = cn("x ≤ 0：不卖，额外价值为 0", h=0.24, bold=True, color=BLUE, font_size=52).move_to(LEFT * 3.70 + DOWN * 2.56)
        sell = cn("x > 0：卖出，额外价值随 x 增加", h=0.24, bold=True, color=GREEN, font_size=52).move_to(RIGHT * 3.70 + DOWN * 2.56)
        tracker = ValueTracker(-2.4)
        moving_dot = always_redraw(lambda: Dot(payoff_axes.c2p(tracker.get_value(), max(tracker.get_value(), 0)), radius=0.09, color=CORAL))
        self.play(FadeIn(option_title), Create(payoff_axes), Create(payoff), FadeIn(x_label), FadeIn(y_label), FadeIn(no_sell), FadeIn(sell), FadeIn(moving_dot), run_time=0.95)
        self.play(tracker.animate.set_value(2.4), run_time=1.55, rate_func=linear)
        footer = note("今天买到的是未来择优的权利，不是“保证一定卖出”。", color=CORAL)
        footer.to_edge(DOWN, buff=0.34)
        self.play(FadeIn(footer))
        self.hold(1.55)


class S12_FullConsumerModel(VideoScene):
    def construct(self):
        title = title_block("消费者买的是两组价值积木", "相同项先对齐，差异项再比较", accent=BLUE)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        physical_panel = flat_panel(5.95, 3.65, fill=GREEN_SOFT, stroke=GREEN).move_to(LEFT * 3.22 + UP * 0.38)
        digital_panel = flat_panel(5.95, 3.65, fill=BLUE_SOFT, stroke=BLUE).move_to(RIGHT * 3.22 + UP * 0.38)
        physical_header = Group(emoji("💿", h=0.54), cn("实体版", h=0.31, bold=True, color=GREEN, font_size=62)).arrange(RIGHT, buff=0.12)
        digital_header = Group(emoji("📲", h=0.54), cn("数字版", h=0.31, bold=True, color=BLUE, font_size=62)).arrange(RIGHT, buff=0.12)
        physical_header.move_to(physical_panel.get_top() + DOWN * 0.39)
        digital_header.move_to(digital_panel.get_top() + DOWN * 0.39)

        def term_tile(icon_value: str, symbol: str, description: str, color: str, fill: str) -> Group:
            panel = flat_panel(2.48, 0.78, fill=fill, stroke=color)
            icon_m = emoji(icon_value, h=0.34).move_to(panel.get_left() + RIGHT * 0.30)
            symbol_m = latex(symbol, h=0.33, color=color).move_to(panel.get_left() + RIGHT * 0.88)
            description_m = cn(description, h=0.20, color=color, bold=True, max_width=1.20, font_size=46)
            description_m.move_to(panel.get_right() + LEFT * 0.65)
            return Group(panel, icon_m, symbol_m, description_m)

        physical_terms = Group(
            term_tile("🎮", r"v_i", "游戏价值", INK, PAPER),
            term_tile("🗄️", r"\beta_iK_i", "未来保存", BLUE, PAPER),
            term_tile("🏷️", r"-p_P", "实体价格", RED, PAPER),
            term_tile("📦", r"o_i", "收藏借用等", GREEN, PAPER),
            term_tile("🔁", r"\Omega_i", "转售期权", VIOLET, PAPER),
        )
        digital_terms = Group(
            term_tile("🎮", r"v_i", "游戏价值", INK, PAPER),
            term_tile("🗄️", r"\beta_iK_i", "未来保存", BLUE, PAPER),
            term_tile("🏷️", r"-p_D", "数字价格", RED, PAPER),
            term_tile("⚡", r"c_i", "数字便利", TEAL, PAPER),
            term_tile("🔒", r"-\ell_i", "锁定风险", CORAL, PAPER),
        )

        physical_positions = [LEFT * 4.55 + UP * 0.95, LEFT * 1.90 + UP * 0.95, LEFT * 4.55 + UP * 0.02, LEFT * 1.90 + UP * 0.02, LEFT * 3.22 + DOWN * 0.90]
        digital_positions = [RIGHT * 1.90 + UP * 0.95, RIGHT * 4.55 + UP * 0.95, RIGHT * 1.90 + UP * 0.02, RIGHT * 4.55 + UP * 0.02, RIGHT * 3.22 + DOWN * 0.90]
        for tile, position in zip(physical_terms, physical_positions):
            tile.move_to(position)
        for tile, position in zip(digital_terms, digital_positions):
            tile.move_to(position)

        self.play(FadeIn(physical_panel), FadeIn(digital_panel), FadeIn(physical_header), FadeIn(digital_header))
        self.play(
            LaggedStart(
                FadeIn(physical_terms[0], shift=UP * 0.06),
                FadeIn(digital_terms[0], shift=UP * 0.06),
                FadeIn(physical_terms[1], shift=UP * 0.06),
                FadeIn(digital_terms[1], shift=UP * 0.06),
                lag_ratio=0.10,
            ),
            run_time=0.90,
        )
        common_note = pill("两边共同拥有", fill=PAPER, color=MUTED).move_to(UP * 2.12)
        self.play(FadeIn(common_note), Indicate(physical_terms[0], color=BLUE), Indicate(digital_terms[0], color=BLUE), Indicate(physical_terms[1], color=BLUE), Indicate(digital_terms[1], color=BLUE), run_time=0.80)
        self.play(LaggedStart(*[FadeIn(tile, shift=UP * 0.06) for tile in Group(*physical_terms[2:], *digital_terms[2:])], lag_ratio=0.08), run_time=1.05)

        physical_formula = latex(r"U_{iP}=v_i+\beta_iK_i-p_P+o_i+\Omega_i", h=0.56, color=INK).move_to(DOWN * 2.14)
        physical_formula.set_color_by_tex("o_i", GREEN)
        physical_formula.set_color_by_tex("\\Omega_i", VIOLET)
        self.play(digital_panel.animate.set_opacity(0.18), digital_header.animate.set_opacity(0.18), digital_terms.animate.set_opacity(0.18), FadeIn(physical_formula, shift=UP * 0.08), run_time=0.70)
        self.hold(0.35)

        digital_formula = latex(r"U_{iD}=v_i+\beta_iK_i-p_D+c_i-\ell_i", h=0.56, color=INK).move_to(DOWN * 2.14)
        digital_formula.set_color_by_tex("c_i", TEAL)
        digital_formula.set_color_by_tex("\\ell_i", CORAL)
        self.play(
            digital_panel.animate.set_opacity(1),
            digital_header.animate.set_opacity(1),
            digital_terms.animate.set_opacity(1),
            physical_panel.animate.set_opacity(0.18),
            physical_header.animate.set_opacity(0.18),
            physical_terms.animate.set_opacity(0.18),
            TransformMatchingTex(physical_formula, digital_formula),
            run_time=0.85,
        )
        formula_rail = digital_formula
        self.hold(0.35)

        # Common blocks leave completely. Only the four differences remain,
        # moved onto a clean stage so no formula covers the old comparison.
        difference_terms = Group(physical_terms[4], physical_terms[3], digital_terms[4], digital_terms[3])
        difference_targets = [
            LEFT * 4.75 + UP * 0.55,
            LEFT * 1.60 + UP * 0.55,
            RIGHT * 1.60 + UP * 0.55,
            RIGHT * 4.75 + UP * 0.55,
        ]
        common_and_price = Group(
            physical_terms[0],
            physical_terms[1],
            physical_terms[2],
            digital_terms[0],
            digital_terms[1],
            digital_terms[2],
        )
        self.play(
            FadeOut(formula_rail),
            FadeOut(common_note),
            FadeOut(physical_panel),
            FadeOut(digital_panel),
            FadeOut(physical_header),
            FadeOut(digital_header),
            FadeOut(common_and_price),
            *[
                tile.animate.set_opacity(1).move_to(target)
                for tile, target in zip(difference_terms, difference_targets)
            ],
            run_time=0.90,
        )

        entity_heading = Group(
            emoji("💿", h=0.40),
            cn("推向实体版", h=0.28, bold=True, color=GREEN, font_size=58),
        ).arrange(RIGHT, buff=0.10).move_to(LEFT * 2.25 + UP * 1.55)
        digital_heading = Group(
            emoji("📲", h=0.40),
            cn("推向数字版", h=0.28, bold=True, color=TEAL, font_size=58),
        ).arrange(RIGHT, buff=0.10).move_to(RIGHT * 4.75 + UP * 1.55)
        direction_arrows = Group(
            Arrow(difference_terms[0].get_bottom() + DOWN * 0.12 + LEFT * 0.35, difference_terms[0].get_bottom() + DOWN * 0.12 + RIGHT * 0.35, color=VIOLET, stroke_width=3.5, buff=0),
            Arrow(difference_terms[1].get_bottom() + DOWN * 0.12 + LEFT * 0.35, difference_terms[1].get_bottom() + DOWN * 0.12 + RIGHT * 0.35, color=GREEN, stroke_width=3.5, buff=0),
            Arrow(difference_terms[2].get_bottom() + DOWN * 0.12 + LEFT * 0.35, difference_terms[2].get_bottom() + DOWN * 0.12 + RIGHT * 0.35, color=CORAL, stroke_width=3.5, buff=0),
            Arrow(difference_terms[3].get_bottom() + DOWN * 0.12 + RIGHT * 0.35, difference_terms[3].get_bottom() + DOWN * 0.12 + LEFT * 0.35, color=TEAL, stroke_width=3.5, buff=0),
        )
        self.play(
            FadeIn(entity_heading),
            FadeIn(digital_heading),
            LaggedStart(*[GrowArrow(arrow) for arrow in direction_arrows], lag_ratio=0.10),
            run_time=0.75,
        )

        z_formula = latex(r"z_i=\Omega_i+o_i-c_i+\ell_i", h=0.70, color=VIOLET).move_to(DOWN * 1.15)
        z_formula.set_color_by_tex(r"\Omega_i", VIOLET)
        z_formula.set_color_by_tex("o_i", GREEN)
        z_formula.set_color_by_tex("c_i", TEAL)
        z_formula.set_color_by_tex(r"\ell_i", CORAL)
        z_definition = cn("zᵢ：实体版相对数字版多出的净属性价值", h=0.29, bold=True, color=VIOLET, font_size=60).next_to(z_formula, UP, buff=0.16)
        sign_note = Group(
            pill("Ωᵢ 一定 ≥ 0", fill=VIOLET_SOFT, color=VIOLET),
            pill("但 zᵢ 仍可能为正或负", fill=CORAL_SOFT, color=CORAL),
        ).arrange(RIGHT, buff=0.30).move_to(DOWN * 2.06)
        self.play(FadeIn(z_definition), FadeIn(z_formula, shift=UP * 0.08), FadeIn(sign_note), run_time=0.80)
        self.hold(0.50)

        difference_stage = Group(
            difference_terms,
            entity_heading,
            digital_heading,
            direction_arrows,
            z_formula,
            z_definition,
            sign_note,
        )
        self.play(FadeOut(difference_stage), run_time=0.65)

        # The final choice gets its own empty stage as a single comparison.
        price_weight = Group(
            emoji("🏷️", h=0.66),
            latex(r"p_P-p_D", h=0.50, color=RED),
            cn("实体多付的价差", h=0.25, color=RED, bold=True, font_size=54),
        ).arrange(DOWN, buff=0.09).move_to(LEFT * 3.25 + UP * 0.55)
        value_weight = Group(
            emoji("🧩", h=0.66),
            latex(r"z_i", h=0.50, color=VIOLET),
            cn("实体多出的净价值", h=0.25, color=VIOLET, bold=True, font_size=54),
        ).arrange(DOWN, buff=0.09).move_to(RIGHT * 3.25 + UP * 0.55)
        beam = Line(LEFT * 3.20, RIGHT * 3.20, color=INK, stroke_width=5).move_to(DOWN * 0.72)
        pivot = Triangle(fill_color=INK, fill_opacity=1, stroke_opacity=0).scale(0.23).rotate(PI).next_to(beam, DOWN, buff=-0.02)
        balance = Group(price_weight, value_weight, beam, pivot)
        self.play(FadeIn(balance), run_time=0.75)
        self.play(balance.animate.rotate(0.10, about_point=pivot.get_top()), run_time=0.48)
        self.play(balance.animate.rotate(-0.10, about_point=pivot.get_top()), run_time=0.60)

        choice_label = cn("zᵢ 足以补上实体价差，消费者才选择实体版", h=0.30, bold=True, color=INK, font_size=60).move_to(DOWN * 1.60)
        choice = latex(r"p_P-p_D\le z_i", h=0.72, color=INK).move_to(DOWN * 2.24)
        choice.set_color_by_tex("p_P-p_D", RED)
        choice.set_color_by_tex("z_i", VIOLET)
        self.play(FadeIn(choice_label), FadeIn(choice), run_time=0.80)
        self.hold(1.45)


class S13_BudgetRecycling(VideoScene):
    def construct(self):
        title = title_block("转售还有第二条路：把旧盘变成本期预算", "先看现金怎样跨过价格门槛", accent=GREEN)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        # Beat 1: grow one budget bar across the launch-price threshold.
        past = Group(
            pill("t−1", fill=VIOLET_SOFT, color=VIOLET),
            emoji("💿", h=0.45),
            cn("卖掉上一张盘", h=0.23, bold=True, color=VIOLET, font_size=50),
        ).arrange(RIGHT, buff=0.11).move_to(LEFT * 4.30 + UP * 1.72)
        present = Group(
            pill("t", fill=BLUE_SOFT, color=BLUE),
            emoji("🎮", h=0.45),
            cn("购买本期首发", h=0.23, bold=True, color=BLUE, font_size=50),
        ).arrange(RIGHT, buff=0.11).move_to(RIGHT * 4.30 + UP * 1.72)
        timeline = Arrow(past.get_right() + RIGHT * 0.18, present.get_left() + LEFT * 0.18, color=MUTED, stroke_width=3.2, buff=0)
        self.play(FadeIn(past), GrowArrow(timeline), FadeIn(present), run_time=0.80)

        gauge_left = -4.55
        gauge_right = 4.65
        gauge_y = 0.42
        gauge_width = gauge_right - gauge_left
        gauge_scale = gauge_width / 600

        def gauge_x(value: float) -> float:
            return gauge_left + value * gauge_scale

        gauge_bg = RoundedRectangle(
            width=gauge_width,
            height=0.72,
            corner_radius=0.10,
            fill_color="#E7EDF2",
            fill_opacity=1,
            stroke_color=LINE,
            stroke_width=1.5,
        ).move_to(np.array([(gauge_left + gauge_right) / 2, gauge_y, 0]))
        budget_name = Group(
            emoji("👛", h=0.55),
            cn("本期游戏预算", h=0.24, bold=True, color=BLUE, font_size=52),
            latex(r"b_{it}", h=0.39, color=BLUE),
        ).arrange(DOWN, buff=0.06).move_to(LEFT * 5.65 + UP * 0.42)

        def segment(start: float, amount: float, color: str) -> Rectangle:
            bar = Rectangle(
                width=amount * gauge_scale,
                height=0.66,
                fill_color=color,
                fill_opacity=0.92,
                stroke_opacity=0,
            )
            bar.move_to(np.array([gauge_x(start) + bar.width / 2, gauge_y, 0]))
            return bar

        income = segment(0, 300, BLUE)
        savings = segment(300, 80, GOLD)
        resale = segment(380, 150, GREEN)
        income_symbol = latex(r"y_{it}=300", h=0.28, color=PAPER).move_to(income)
        savings_symbol = latex(r"s_{it}=80", h=0.24, color=PAPER).move_to(savings)
        resale_symbol = latex(r"R_{i,t-1}=150", h=0.25, color=PAPER).move_to(resale)

        price_x = gauge_x(500)
        price_line = Line(
            np.array([price_x, gauge_y - 0.62, 0]),
            np.array([price_x, gauge_y + 0.86, 0]),
            color=RED,
            stroke_width=4,
        )
        price_label = Group(emoji("🏷️", h=0.34), latex(r"p_P=500", h=0.34, color=RED)).arrange(RIGHT, buff=0.08)
        price_label.next_to(price_line, UP, buff=0.05)
        scale_labels = Group(
            latex("0", h=0.22, color=MUTED).move_to(np.array([gauge_x(0), gauge_y - 0.62, 0])),
            latex("600", h=0.22, color=MUTED).move_to(np.array([gauge_x(600), gauge_y - 0.62, 0])),
        )
        self.play(FadeIn(budget_name), FadeIn(gauge_bg), Create(price_line), FadeIn(price_label), FadeIn(scale_labels), run_time=0.70)
        self.play(GrowFromEdge(income, LEFT), FadeIn(income_symbol), run_time=0.70)
        self.play(GrowFromEdge(savings, LEFT), FadeIn(savings_symbol), run_time=0.45)

        shortfall = Arrow(
            np.array([gauge_x(380), gauge_y - 0.73, 0]),
            np.array([gauge_x(500), gauge_y - 0.73, 0]),
            color=RED,
            stroke_width=4,
            buff=0,
            max_tip_length_to_length_ratio=0.18,
        )
        shortfall_label = cn("还差 120", h=0.24, bold=True, color=RED, font_size=52).next_to(shortfall, DOWN, buff=0.08)
        locked = Group(emoji("🔒", h=0.52), cn("380 < 500，买不起", h=0.28, bold=True, color=RED, font_size=58)).arrange(RIGHT, buff=0.12)
        locked.move_to(DOWN * 1.36)
        self.play(GrowArrow(shortfall), FadeIn(shortfall_label), FadeIn(locked, shift=UP * 0.08), run_time=0.65)

        resale_source = Group(
            emoji("💴", h=0.45),
            cn("上一张盘的转售净回款", h=0.24, bold=True, color=GREEN, font_size=52),
        ).arrange(RIGHT, buff=0.10).move_to(LEFT * 2.65 + DOWN * 2.08)
        resale_to_bar = Arrow(resale_source.get_top() + UP * 0.02, resale.get_bottom() + DOWN * 0.04, color=GREEN, stroke_width=4, buff=0.06)
        unlocked = Group(emoji("🔓", h=0.52), cn("530 ≥ 500，买得起", h=0.28, bold=True, color=GREEN, font_size=58)).arrange(RIGHT, buff=0.12)
        unlocked.move_to(locked)
        self.play(FadeIn(resale_source), GrowArrow(resale_to_bar), run_time=0.55)
        self.play(
            GrowFromEdge(resale, LEFT),
            FadeIn(resale_symbol),
            FadeOut(shortfall),
            FadeOut(shortfall_label),
            FadeOut(locked),
            FadeIn(unlocked),
            run_time=0.85,
        )

        definitions = Group(
            Group(latex(r"y_{it}", h=0.32, color=BLUE), cn("本期可支配资金", h=0.22, color=BLUE, bold=True, font_size=48)).arrange(RIGHT, buff=0.10),
            Group(latex(r"s_{it}", h=0.32, color=GOLD), cn("此前已有储蓄", h=0.22, color=GOLD, bold=True, font_size=48)).arrange(RIGHT, buff=0.10),
            Group(latex(r"R_{i,t-1}", h=0.32, color=GREEN), cn("上期转售净回款", h=0.22, color=GREEN, bold=True, font_size=48)).arrange(RIGHT, buff=0.10),
        ).arrange(RIGHT, buff=0.50).move_to(DOWN * 2.64)
        self.play(FadeOut(resale_source), FadeOut(resale_to_bar), FadeIn(definitions), run_time=0.55)

        budget_formula = latex(r"b_{it}=y_{it}+s_{it}+R_{i,t-1}=300+80+150=530", h=0.52, color=INK).move_to(DOWN * 1.62)
        budget_formula.set_color_by_tex("y_{it}", BLUE)
        budget_formula.set_color_by_tex("s_{it}", GOLD)
        budget_formula.set_color_by_tex("R_{i,t-1}", GREEN)
        self.play(FadeOut(unlocked), FadeIn(budget_formula, shift=UP * 0.08), run_time=0.60)
        self.hold(0.55)

        budget_story = Group(
            past,
            timeline,
            present,
            budget_name,
            gauge_bg,
            income,
            savings,
            resale,
            income_symbol,
            savings_symbol,
            resale_symbol,
            price_line,
            price_label,
            scale_labels,
            definitions,
            budget_formula,
        )
        self.play(FadeOut(budget_story), run_time=0.65)

        # Beat 2: separate value willingness from cash affordability.
        willingness_panel = flat_panel(5.85, 3.65, fill=VIOLET_SOFT, stroke=VIOLET).move_to(LEFT * 3.18 + UP * 0.15)
        ability_panel = flat_panel(5.85, 3.65, fill=GREEN_SOFT, stroke=GREEN).move_to(RIGHT * 3.18 + UP * 0.15)
        willingness_header = Group(emoji("🧠", h=0.48), cn("第一道门：愿意买", h=0.31, bold=True, color=VIOLET, font_size=62)).arrange(RIGHT, buff=0.12)
        ability_header = Group(emoji("👛", h=0.48), cn("第二道门：买得起", h=0.31, bold=True, color=GREEN, font_size=62)).arrange(RIGHT, buff=0.12)
        willingness_header.move_to(willingness_panel.get_top() + DOWN * 0.42)
        ability_header.move_to(ability_panel.get_top() + DOWN * 0.42)

        # Value bar: the resale option extends total physical-edition value.
        value_bg = RoundedRectangle(width=4.35, height=0.52, corner_radius=0.08, fill_color="#E2E4EA", fill_opacity=1, stroke_opacity=0)
        value_bg.move_to(LEFT * 3.18 + UP * 0.20)
        base_value = Rectangle(width=2.65, height=0.46, fill_color=BLUE, fill_opacity=0.90, stroke_opacity=0).align_to(value_bg, LEFT).move_to(value_bg, coor_mask=np.array([0, 1, 0]))
        option_value = Rectangle(width=1.22, height=0.46, fill_color=VIOLET, fill_opacity=0.95, stroke_opacity=0)
        option_value.next_to(base_value, RIGHT, buff=0).align_to(base_value, DOWN)
        value_price_x = value_bg.get_left()[0] + 3.45
        value_price_line = Line(np.array([value_price_x, -0.25, 0]), np.array([value_price_x, 0.78, 0]), color=RED, stroke_width=3.5)
        value_labels = Group(
            cn("游戏与持有价值", h=0.20, bold=True, color=PAPER, font_size=46).move_to(base_value),
            latex(r"\Omega_i", h=0.27, color=PAPER).move_to(option_value),
            cn("支付价格", h=0.21, bold=True, color=RED, font_size=48).next_to(value_price_line, UP, buff=0.05),
        )
        willingness_explain = cn("Ωᵢ 是未来可转售的选择权；它抬高实体版的总价值", h=0.24, bold=True, color=VIOLET, max_width=5.15, font_size=52)
        willingness_explain.move_to(LEFT * 3.18 + DOWN * 0.83)
        willingness_condition = Group(emoji("✅", h=0.38), latex(r"U_{iP}\ge 0", h=0.40, color=VIOLET), cn("总价值不低于价格", h=0.22, bold=True, color=VIOLET, font_size=48)).arrange(RIGHT, buff=0.10)
        willingness_condition.move_to(LEFT * 3.18 + DOWN * 1.30)

        # Cash bar: resale proceeds extend spendable cash past the same kind of threshold.
        cash_bg = value_bg.copy().move_to(RIGHT * 3.18 + UP * 0.20)
        cash_base = Rectangle(width=2.75, height=0.46, fill_color=BLUE, fill_opacity=0.90, stroke_opacity=0).align_to(cash_bg, LEFT).move_to(cash_bg, coor_mask=np.array([0, 1, 0]))
        resale_cash = Rectangle(width=1.12, height=0.46, fill_color=GREEN, fill_opacity=0.95, stroke_opacity=0)
        resale_cash.next_to(cash_base, RIGHT, buff=0).align_to(cash_base, DOWN)
        cash_price_x = cash_bg.get_left()[0] + 3.45
        cash_price_line = Line(np.array([cash_price_x, -0.25, 0]), np.array([cash_price_x, 0.78, 0]), color=RED, stroke_width=3.5)
        cash_labels = Group(
            cn("收入 + 储蓄", h=0.20, bold=True, color=PAPER, font_size=46).move_to(cash_base),
            latex(r"R_{i,t-1}", h=0.24, color=PAPER).move_to(resale_cash),
            cn("本期价格", h=0.21, bold=True, color=RED, font_size=48).next_to(cash_price_line, UP, buff=0.05),
        )
        ability_explain = cn("Rᵢ,ₜ₋₁ 是上一张盘的净回款；它直接进入本期现金预算", h=0.24, bold=True, color=GREEN, max_width=5.15, font_size=52)
        ability_explain.move_to(RIGHT * 3.18 + DOWN * 0.83)
        ability_condition = Group(emoji("✅", h=0.38), latex(r"b_{it}\ge p_P", h=0.40, color=GREEN), cn("可用现金覆盖价格", h=0.22, bold=True, color=GREEN, font_size=48)).arrange(RIGHT, buff=0.10)
        ability_condition.move_to(RIGHT * 3.18 + DOWN * 1.30)

        left_visual = Group(willingness_panel, willingness_header, value_bg, base_value, option_value, value_price_line, value_labels, willingness_explain, willingness_condition)
        right_visual = Group(ability_panel, ability_header, cash_bg, cash_base, resale_cash, cash_price_line, cash_labels, ability_explain, ability_condition)
        self.play(FadeIn(willingness_panel), FadeIn(ability_panel), FadeIn(willingness_header), FadeIn(ability_header), run_time=0.65)
        self.play(ability_panel.animate.set_opacity(0.18), ability_header.animate.set_opacity(0.18), FadeIn(value_bg), GrowFromEdge(base_value, LEFT), Create(value_price_line), FadeIn(value_labels[0]), FadeIn(value_labels[2]), run_time=0.70)
        self.play(GrowFromEdge(option_value, LEFT), FadeIn(value_labels[1]), FadeIn(willingness_explain), FadeIn(willingness_condition), run_time=0.75)
        right_shell = Group(ability_panel, ability_header)
        self.play(left_visual.animate.set_opacity(0.18), right_shell.animate.set_opacity(1), run_time=0.50)
        self.play(FadeIn(cash_bg), GrowFromEdge(cash_base, LEFT), Create(cash_price_line), FadeIn(cash_labels[0]), FadeIn(cash_labels[2]), run_time=0.70)
        self.play(GrowFromEdge(resale_cash, LEFT), FadeIn(cash_labels[1]), FadeIn(ability_explain), FadeIn(ability_condition), run_time=0.75)
        self.play(left_visual.animate.set_opacity(1), right_visual.animate.set_opacity(1), run_time=0.45)

        both = Group(
            emoji("✅", h=0.45),
            cn("两道门同时通过", h=0.30, bold=True, color=INK, font_size=60),
            Arrow(LEFT * 0.30, RIGHT * 0.30, color=GREEN, stroke_width=4, buff=0),
            emoji("🎮", h=0.52),
            cn("本期成交", h=0.28, bold=True, color=GREEN, font_size=58),
        ).arrange(RIGHT, buff=0.12).move_to(DOWN * 2.45)
        footer = note("Ωᵢ 改变价值判断，Rᵢ,ₜ₋₁ 改变现金约束：两条机制不能混成一句“更想买”。", color=CORAL)
        footer.to_edge(DOWN, buff=0.30)
        both.next_to(footer, UP, buff=0.20)
        self.play(FadeIn(both, shift=UP * 0.08), FadeIn(footer), run_time=0.65)
        self.hold(1.45)


class S14_ConversionGap(VideoScene):
    def construct(self):
        title = title_block("同价，不等于同一个经济价格", "100 人说明性校准 · 先看门槛怎样移动", accent=BLUE)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        axis = NumberLine(
            x_range=[0, 100, 10],
            length=10.8,
            include_numbers=True,
            font_size=26,
            color=MUTED,
            decimal_number_config={"color": MUTED},
        ).move_to(DOWN * 0.30)
        unit_note = pill("每个圆点 = 5 人", fill=PAPER, color=MUTED, height=0.46).move_to(RIGHT * 4.72 + UP * 1.74)
        dots = VGroup(
            *[
                Dot(axis.n2p(2.5 + index * 5) + UP * 0.73, radius=0.105, color=LINE)
                for index in range(20)
            ]
        )
        price_x = axis.n2p(70)[0]
        price_line = Line(
            np.array([price_x, -0.83, 0]),
            np.array([price_x, 1.42, 0]),
            color=RED,
            stroke_width=4,
        )
        price_label = Group(emoji("🏷️", h=0.35), latex(r"p=70", h=0.35, color=RED)).arrange(RIGHT, buff=0.08)
        price_label.next_to(price_line, RIGHT, buff=0.12).shift(UP * 0.42)
        self.play(Create(axis), LaggedStart(*[GrowFromCenter(dot) for dot in dots], lag_ratio=0.025), FadeIn(unit_note), Create(price_line), FadeIn(price_label), run_time=1.05)

        threshold55_x = axis.n2p(55)[0]
        threshold55 = DashedLine(
            np.array([threshold55_x, -0.72, 0]),
            np.array([threshold55_x, 1.08, 0]),
            color=TEAL,
            stroke_width=3,
            dash_length=0.09,
        )
        threshold55_label = cn("实体有效门槛 55", h=0.24, bold=True, color=TEAL, font_size=52).next_to(threshold55, DOWN, buff=0.06)
        z_arrow = Arrow(
            np.array([price_x, 1.34, 0]),
            np.array([threshold55_x, 1.34, 0]),
            color=GREEN,
            stroke_width=4.5,
            buff=0,
            max_tip_length_to_length_ratio=0.16,
        )
        z_label = Group(latex(r"z=15", h=0.32, color=GREEN), cn("实体格式多出的净价值", h=0.22, bold=True, color=GREEN, font_size=48)).arrange(RIGHT, buff=0.10)
        z_label.next_to(z_arrow, UP, buff=0.07)
        physical_count = Group(emoji("💿", h=0.42), cn("9 个圆点 = 45 人购买", h=0.28, bold=True, color=TEAL, font_size=58)).arrange(RIGHT, buff=0.11)
        physical_count.move_to(LEFT * 3.60 + UP * 1.74)
        physical_formula = latex(r"v+15\ge70\quad\Longleftrightarrow\quad v\ge55", h=0.55, color=TEAL).move_to(DOWN * 1.52)
        self.play(Create(threshold55), FadeIn(threshold55_label), GrowArrow(z_arrow), FadeIn(z_label), run_time=0.75)
        self.play(
            LaggedStart(*[dot.animate.set_color(TEAL) for dot in dots[11:]], lag_ratio=0.05),
            FadeIn(physical_count),
            FadeIn(physical_formula, shift=UP * 0.08),
            run_time=1.0,
        )

        threshold70 = DashedLine(
            np.array([price_x, -0.72, 0]),
            np.array([price_x, 1.08, 0]),
            color=BLUE,
            stroke_width=3,
            dash_length=0.09,
        )
        threshold70_label = cn("同价数字门槛 70", h=0.24, bold=True, color=BLUE, font_size=52).next_to(threshold70, DOWN, buff=0.06)
        digital_count = Group(emoji("📲", h=0.42), cn("6 个圆点 = 30 人购买", h=0.28, bold=True, color=BLUE, font_size=58)).arrange(RIGHT, buff=0.11)
        digital_count.move_to(physical_count)
        digital_formula = latex(r"v\ge70", h=0.55, color=BLUE).move_to(physical_formula)
        lost_label = Group(emoji("🚪", h=0.38), cn("中间 3 个圆点：15 人退出", h=0.25, bold=True, color=CORAL, font_size=54)).arrange(RIGHT, buff=0.10)
        lost_label.move_to(LEFT * 1.30 + UP * 1.17)
        self.play(
            FadeOut(z_arrow),
            FadeOut(z_label),
            Transform(threshold55, threshold70),
            FadeOut(threshold55_label),
            FadeIn(threshold70_label),
            FadeOut(physical_count),
            FadeIn(digital_count),
            TransformMatchingTex(physical_formula, digital_formula),
            *[dot.animate.set_color(CORAL).set_opacity(0.28).shift(DOWN * 0.30) for dot in dots[11:14]],
            *[dot.animate.set_color(BLUE) for dot in dots[14:]],
            FadeIn(lost_label),
            run_time=1.05,
        )
        formula_rail = digital_formula

        conversion = Group(
            cn("同价数字转化率", h=0.27, bold=True, color=VIOLET, font_size=56),
            latex(r"\kappa(70,15)=\frac{30}{45}=66.7\%", h=0.62, color=VIOLET),
        ).arrange(RIGHT, buff=0.20).move_to(DOWN * 1.58)
        background = Group(axis, dots, unit_note, price_line, price_label, threshold55, threshold70_label, digital_count, lost_label)
        self.play(background.animate.set_opacity(0.20), FadeOut(formula_rail), FadeIn(conversion, shift=UP * 0.08), run_time=0.90)
        disclaimer = pill("说明性校准，不是 PlayStation 销量预测", fill=GOLD_SOFT, color=GOLD, height=0.54).move_to(DOWN * 2.40)
        condition = note("要恢复原门槛，数字版必须降到 55，或用退款、权利与保障补回这 15。", color=CORAL, width=12.5)
        condition.to_edge(DOWN, buff=0.32)
        self.play(FadeIn(disclaimer), FadeIn(condition))
        self.hold(1.45)


class S15_Heterogeneity(VideoScene):
    def construct(self):
        title = title_block("现实里，每个人的 z 都不一样", "谁留下来，本身就是选择结果", accent=CORAL)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        definition = Group(
            latex(r"z_i", h=0.42, color=VIOLET),
            cn("= 玩家 i 眼里，实体版相对数字版多出的净价值", h=0.27, bold=True, color=VIOLET, font_size=56),
        ).arrange(RIGHT, buff=0.12).move_to(UP * 1.77)
        self.play(FadeIn(definition, shift=UP * 0.06))

        z_axis = NumberLine(
            x_range=[-10, 30, 5],
            length=10.1,
            include_numbers=True,
            font_size=25,
            color=MUTED,
            decimal_number_config={"color": MUTED},
        ).move_to(DOWN * 0.22)
        threshold_x = z_axis.n2p(10)[0]
        digital_region = Rectangle(width=5.05, height=0.70, fill_color=BLUE_SOFT, fill_opacity=0.75, stroke_opacity=0)
        digital_region.move_to(np.array([(z_axis.n2p(-10)[0] + threshold_x) / 2, -0.22, 0]))
        physical_region = Rectangle(width=5.05, height=0.70, fill_color=GREEN_SOFT, fill_opacity=0.85, stroke_opacity=0)
        physical_region.move_to(np.array([(threshold_x + z_axis.n2p(30)[0]) / 2, -0.22, 0]))
        threshold = DashedLine(
            np.array([threshold_x, -0.82, 0]),
            np.array([threshold_x, 1.12, 0]),
            color=RED,
            stroke_width=3,
            dash_length=0.08,
        )
        threshold_label = Group(latex(r"p_P-p_D=10", h=0.32, color=RED), cn("实体价差", h=0.22, bold=True, color=RED, font_size=48)).arrange(DOWN, buff=0.06)
        threshold_label.next_to(threshold, UP, buff=0.05)
        region_labels = Group(
            cn("更偏向数字版", h=0.24, bold=True, color=BLUE, font_size=52).move_to(LEFT * 3.60 + DOWN * 0.88),
            cn("更偏向实体版", h=0.24, bold=True, color=GREEN, font_size=52).move_to(RIGHT * 3.60 + DOWN * 0.88),
        )

        values = [25, 12, 0, -8]
        icons = ["👩", "👨", "🧑", "🧔"]
        reasons = ["通关后转售", "收藏与借用", "偏好差不多", "更爱预载"]
        colors = [GREEN, TEAL, GOLD, CORAL]
        players = Group()
        guides = Group()
        for value, icon_value, reason, color in zip(values, icons, reasons, colors):
            x = z_axis.n2p(value)[0]
            item = Group(
                emoji(icon_value, h=0.55),
                latex(rf"z_i={value:+d}", h=0.28, color=color),
                cn(reason, h=0.20, bold=True, color=color, font_size=46),
            ).arrange(DOWN, buff=0.06).move_to(np.array([x, 0.96, 0]))
            players.add(item)
            guides.add(DashedLine(item.get_bottom() + DOWN * 0.03, z_axis.n2p(value) + UP * 0.08, color=color, stroke_width=1.6, dash_length=0.06))

        self.play(FadeIn(digital_region), FadeIn(physical_region), Create(z_axis), Create(threshold), FadeIn(threshold_label), FadeIn(region_labels), run_time=0.80)
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.08) for item in players], lag_ratio=0.10), LaggedStart(*[Create(guide) for guide in guides], lag_ratio=0.10), run_time=1.0)
        condition = Group(
            latex(r"z_i\ge p_P-p_D", h=0.54, color=VIOLET),
            Arrow(LEFT * 0.34, RIGHT * 0.34, color=VIOLET, stroke_width=3.5, buff=0),
            cn("选择实体版", h=0.27, bold=True, color=VIOLET, font_size=56),
        ).arrange(RIGHT, buff=0.16).move_to(DOWN * 1.55)
        self.play(FadeIn(condition, shift=UP * 0.08), Indicate(players[0][1], color=GREEN), Indicate(players[1][1], color=GREEN), run_time=0.85)
        self.hold(0.35)

        first_visual = Group(definition, z_axis, digital_region, physical_region, threshold, threshold_label, region_labels, players, guides, condition)
        self.play(FadeOut(first_visual), run_time=0.65)

        share_label = cn("FY2025 完整游戏销量格式占比", h=0.28, bold=True, color=MUTED, font_size=58).move_to(UP * 1.68)
        bar_width = 10.4
        digital_bar = Rectangle(width=bar_width * 0.78, height=0.78, fill_color=BLUE, fill_opacity=0.92, stroke_opacity=0)
        physical_bar = Rectangle(width=bar_width * 0.22, height=0.78, fill_color=GREEN, fill_opacity=0.94, stroke_opacity=0)
        digital_bar.move_to(np.array([-5.20 + digital_bar.width / 2, 0.72, 0]))
        physical_bar.next_to(digital_bar, RIGHT, buff=0).align_to(digital_bar, DOWN)
        digital_text = cn("数字 78%", h=0.28, bold=True, color=PAPER, font_size=58).move_to(digital_bar)
        physical_text = cn("实体 22%", h=0.27, bold=True, color=PAPER, font_size=56).move_to(physical_bar)
        self.play(FadeIn(share_label), GrowFromEdge(digital_bar, LEFT), FadeIn(digital_text), run_time=0.75)
        self.play(GrowFromEdge(physical_bar, LEFT), FadeIn(physical_text), run_time=0.45)

        not_random = cn("最后这 22% 不是随机抽出的玩家", h=0.40, bold=True, color=CORAL, font_size=72).move_to(DOWN * 0.18)
        reason_items = Group(
            Group(emoji("🔁", h=0.42), cn("转售", h=0.22, bold=True, color=GREEN, font_size=48)).arrange(DOWN, buff=0.06),
            Group(emoji("🗃️", h=0.42), cn("收藏", h=0.22, bold=True, color=VIOLET, font_size=48)).arrange(DOWN, buff=0.06),
            Group(emoji("👛", h=0.42), cn("现金预算", h=0.22, bold=True, color=GOLD, font_size=48)).arrange(DOWN, buff=0.06),
            Group(emoji("🛡️", h=0.42), cn("长期保存", h=0.22, bold=True, color=BLUE, font_size=48)).arrange(DOWN, buff=0.06),
            Group(emoji("🎁", h=0.42), cn("送礼借用", h=0.22, bold=True, color=CORAL, font_size=48)).arrange(DOWN, buff=0.06),
        ).arrange(RIGHT, buff=0.72).move_to(DOWN * 1.30)
        funnel = Arrow(physical_bar.get_bottom(), not_random.get_top(), color=GREEN, stroke_width=4, buff=0.14)
        self.play(digital_bar.animate.set_opacity(0.18), digital_text.animate.set_opacity(0.18), Indicate(physical_bar, color=GREEN), GrowArrow(funnel), FadeIn(not_random), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.08) for item in reason_items], lag_ratio=0.10), run_time=0.90)
        selection = note("因此，不能拿 78% 的全体平均，直接外推最后一批实体玩家也会同价转数字。", color=CORAL)
        selection.to_edge(DOWN, buff=0.34)
        self.play(FadeIn(selection))
        self.hold(1.45)


class S16_ProducerThreshold(VideoScene):
    def construct(self):
        title = title_block("厂商面对的是两股力的差，不是一个口号", "先让图形说清方向，再压缩成公式", accent=GOLD)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        slider_label = Group(
            cn("二手市场有效程度", h=0.25, bold=True, color=VIOLET, font_size=52),
            latex(r"m\in[0,1]", h=0.34, color=VIOLET),
        ).arrange(RIGHT, buff=0.14).move_to(LEFT * 4.30 + UP * 1.62)
        slider = Line(LEFT * 2.65, RIGHT * 2.65, color=LINE, stroke_width=9).move_to(RIGHT * 2.45 + UP * 1.62)
        slider_active = Line(slider.get_left(), slider.get_left() + RIGHT * 4.76, color=VIOLET, stroke_width=9)
        knob = Dot(slider_active.get_end(), radius=0.14, color=VIOLET)
        slider_ends = Group(latex("0", h=0.24, color=MUTED).next_to(slider, LEFT, buff=0.12), latex("1", h=0.24, color=MUTED).next_to(slider, RIGHT, buff=0.12))
        self.play(FadeIn(slider_label), Create(slider), Create(slider_active), GrowFromCenter(knob), FadeIn(slider_ends), run_time=0.85)

        bar_left = -3.55
        bar_max = 7.55

        def force_bar(width_ratio: float, y: float, color: str, symbol: str, label: str) -> Group:
            track = RoundedRectangle(width=bar_max, height=0.60, corner_radius=0.08, fill_color="#E5EBF0", fill_opacity=1, stroke_opacity=0)
            track.move_to(np.array([bar_left + bar_max / 2, y, 0]))
            rect = Rectangle(width=bar_max * width_ratio, height=0.54, fill_color=color, fill_opacity=0.90, stroke_opacity=0)
            rect.move_to(np.array([bar_left + rect.width / 2, y, 0]))
            symbol_m = latex(symbol, h=0.31, color=PAPER).move_to(rect)
            label_m = cn(label, h=0.24, bold=True, color=color, font_size=52).next_to(track, LEFT, buff=0.20)
            return Group(track, rect, symbol_m, label_m)

        capital = force_bar(0.74, 0.58, GREEN, r"B\alpha m", "首购增加")
        crowdout = force_bar(0.42, -0.28, RED, r"\gamma m", "后期替代")
        self.play(FadeIn(capital[0]), FadeIn(crowdout[0]), FadeIn(capital[3]), FadeIn(crowdout[3]))
        self.play(GrowFromEdge(capital[1], LEFT), FadeIn(capital[2]), GrowFromEdge(crowdout[1], LEFT), FadeIn(crowdout[2]), run_time=0.90)

        positive_gap = DoubleArrow(crowdout[1].get_right() + DOWN * 0.58, capital[1].get_right() + DOWN * 1.44, color=GREEN, stroke_width=3.5, buff=0)
        positive = Group(emoji("📈", h=0.40), cn("首购推动更强：新品需求净增加", h=0.29, bold=True, color=GREEN, font_size=58)).arrange(RIGHT, buff=0.12).move_to(DOWN * 1.55)
        self.play(GrowArrow(positive_gap), FadeIn(positive, shift=UP * 0.08), run_time=0.70)
        self.hold(0.35)

        capital_small = force_bar(0.38, 0.58, GREEN, r"B\alpha m", "首购增加")
        crowdout_large = force_bar(0.76, -0.28, RED, r"\gamma m", "后期替代")
        negative_gap = DoubleArrow(capital_small[1].get_right() + DOWN * 1.44, crowdout_large[1].get_right() + DOWN * 0.58, color=RED, stroke_width=3.5, buff=0)
        negative = Group(emoji("📉", h=0.40), cn("后期替代更强：新品需求净减少", h=0.29, bold=True, color=RED, font_size=58)).arrange(RIGHT, buff=0.12).move_to(positive)
        self.play(
            Transform(capital[1], capital_small[1]),
            Transform(capital[2], capital_small[2]),
            Transform(crowdout[1], crowdout_large[1]),
            Transform(crowdout[2], crowdout_large[2]),
            FadeOut(positive_gap),
            FadeOut(positive),
            GrowArrow(negative_gap),
            FadeIn(negative),
            run_time=1.0,
        )
        self.hold(0.35)

        visual = Group(slider_label, slider, slider_active, knob, slider_ends, capital, crowdout, negative_gap, negative)
        self.play(FadeOut(visual), run_time=0.55)
        formula = latex(r"Q_N(p,m)=A-Bp+(B\alpha-\gamma)m", h=0.72, color=INK).move_to(UP * 0.70)
        formula.set_color_by_tex("B\alpha", GREEN)
        formula.set_color_by_tex(r"\gamma", RED)
        focus = Group(
            cn("决定方向的只有", h=0.27, bold=True, color=MUTED, font_size=56),
            latex(r"B\alpha-\gamma", h=0.62, color=VIOLET),
            cn("首购推动 − 后期替代", h=0.27, bold=True, color=VIOLET, font_size=56),
        ).arrange(DOWN, buff=0.12).move_to(DOWN * 0.65)
        self.play(FadeIn(formula, shift=UP * 0.08), FadeIn(focus), run_time=0.80)
        verdict = cn("“没有收到第二次钱”没有告诉我们哪根条更长", h=0.34, bold=True, color=INK, font_size=66).move_to(DOWN * 1.84)
        examples = Group(
            pill("短流程、回流快 → 替代可能更强", fill=RED_SOFT, color=RED),
            pill("联机 / DLC / 社区 → 后续玩家仍有价值", fill=GREEN_SOFT, color=GREEN),
        ).arrange(RIGHT, buff=0.34).to_edge(DOWN, buff=0.32)
        self.play(FadeIn(verdict), FadeIn(examples, shift=UP * 0.06), run_time=0.70)
        self.hold(1.35)


class S17_ResearchEvidence(VideoScene):
    def construct(self):
        title = title_block("现有研究没有统一判决", "条件化证据，而不是最终答案", accent=VIOLET)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        car_panel = flat_panel(12.25, 4.05, fill=CORAL_SOFT, stroke=CORAL).move_to(DOWN * 0.20)
        car_header = Group(
            emoji("🚗", h=0.66),
            Group(
                cn("Chen、Esteban 与 Shum", h=0.31, bold=True, color=CORAL, font_size=62),
                cn("美国汽车动态耐用品模型", h=0.24, color=MUTED, bold=True, font_size=52),
            ).arrange(DOWN, buff=0.08, aligned_edge=LEFT),
        ).arrange(RIGHT, buff=0.18).move_to(car_panel.get_top() + DOWN * 0.56)
        profit_axis = NumberLine(x_range=[-50, 10, 10], length=8.2, include_numbers=True, font_size=24, color=MUTED, decimal_number_config={"color": MUTED}).move_to(UP * 0.10)
        zero = profit_axis.n2p(0)
        minus35 = profit_axis.n2p(-35)
        loss_arrow = Arrow(zero, minus35, color=RED, stroke_width=8, buff=0, max_tip_length_to_length_ratio=0.08)
        metric = cn("基准校准：新车厂商利润约 −35%", h=0.38, bold=True, color=RED, font_size=70).move_to(DOWN * 0.58)
        caveats = Group(
            pill("耐用度", fill=PAPER, color=CORAL),
            pill("旧品存量", fill=PAPER, color=CORAL),
            pill("厂商结构", fill=PAPER, color=CORAL),
            pill("承诺能力", fill=PAPER, color=CORAL),
        ).arrange(RIGHT, buff=0.28).move_to(DOWN * 1.40)
        caveat_label = cn("结果会随这些模型条件改变", h=0.23, bold=True, color=MUTED, font_size=50).next_to(caveats, UP, buff=0.12)
        car_group = Group(car_panel, car_header, profit_axis, loss_arrow, metric, caveats, caveat_label)
        self.play(FadeIn(car_panel), FadeIn(car_header), Create(profit_axis), run_time=0.80)
        self.play(GrowArrow(loss_arrow), FadeIn(metric, shift=UP * 0.08), run_time=0.80)
        self.play(FadeIn(caveat_label), LaggedStart(*[FadeIn(item, shift=UP * 0.05) for item in caveats], lag_ratio=0.10), run_time=0.75)
        self.hold(0.45)
        self.play(FadeOut(car_group), run_time=0.65)

        game_header = Group(
            emoji("🎮", h=0.58),
            Group(
                cn("Ishihara 与 Ching", h=0.30, bold=True, color=BLUE, font_size=60),
                cn("日本电子游戏动态结构模型", h=0.23, color=MUTED, bold=True, font_size=50),
            ).arrange(DOWN, buff=0.07, aligned_edge=LEFT),
        ).arrange(RIGHT, buff=0.16).move_to(UP * 1.64)
        fixed_panel = flat_panel(5.70, 2.80, fill=BLUE_SOFT, stroke=BLUE).move_to(LEFT * 3.15 + DOWN * 0.05)
        repriced_panel = flat_panel(5.70, 2.80, fill=GREEN_SOFT, stroke=GREEN).move_to(RIGHT * 3.15 + DOWN * 0.05)
        fixed_title = cn("反事实 A：把价格钉死", h=0.28, bold=True, color=BLUE, font_size=58).move_to(fixed_panel.get_top() + DOWN * 0.42)
        repriced_title = cn("反事实 B：允许重新定价", h=0.28, bold=True, color=GREEN, font_size=58).move_to(repriced_panel.get_top() + DOWN * 0.42)
        fixed_values = Group(
            Group(emoji("🏢", h=0.42), cn("厂商利润", h=0.22, color=MUTED, bold=True, font_size=48), cn("+2%", h=0.43, color=GREEN, bold=True, font_size=76)).arrange(DOWN, buff=0.08),
            Group(emoji("👥", h=0.42), cn("消费者剩余", h=0.22, color=MUTED, bold=True, font_size=48), cn("−19%", h=0.43, color=RED, bold=True, font_size=76)).arrange(DOWN, buff=0.08),
        ).arrange(RIGHT, buff=1.05).move_to(fixed_panel.get_center() + DOWN * 0.28)
        repriced_values = Group(
            Group(emoji("🏢", h=0.42), cn("厂商利润", h=0.22, color=MUTED, bold=True, font_size=48), cn("+78%", h=0.43, color=GREEN, bold=True, font_size=76)).arrange(DOWN, buff=0.08),
            Group(emoji("👥", h=0.42), cn("消费者剩余", h=0.22, color=MUTED, bold=True, font_size=48), cn("+141%", h=0.43, color=GREEN, bold=True, font_size=76)).arrange(DOWN, buff=0.08),
        ).arrange(RIGHT, buff=1.05).move_to(repriced_panel.get_center() + DOWN * 0.28)
        left_case = Group(fixed_panel, fixed_title, fixed_values)
        right_case = Group(repriced_panel, repriced_title, repriced_values)
        right_shell = Group(repriced_panel, repriced_title)
        self.play(FadeIn(game_header), FadeIn(fixed_panel), FadeIn(repriced_panel), FadeIn(fixed_title), FadeIn(repriced_title), run_time=0.70)
        self.play(right_shell.animate.set_opacity(0.16), FadeIn(fixed_values), run_time=0.65)
        self.play(left_case.animate.set_opacity(0.16), right_shell.animate.set_opacity(1), FadeIn(repriced_values), run_time=0.75)
        self.play(FadeOut(left_case), FadeOut(right_case), FadeOut(game_header), run_time=0.55)

        warning = Group(
            cn("模型反事实", h=0.38, bold=True, color=GOLD, font_size=70),
            latex(r"\ne", h=0.48, color=GOLD),
            cn("2028 年 PlayStation 预测", h=0.38, bold=True, color=GOLD, font_size=70),
        ).arrange(RIGHT, buff=0.20).move_to(UP * 0.35)
        lesson = cn("规则变化以后，价格、等待、首购和厂商策略都会一起变化", h=0.34, bold=True, color=INK, font_size=66).move_to(DOWN * 0.55)
        footer = note("特定数据 + 特定模型 + 特定反事实，只能回答有条件的问题。", color=VIOLET)
        footer.to_edge(DOWN, buff=0.34)
        self.play(FadeIn(warning, shift=UP * 0.08), FadeIn(lesson), FadeIn(footer), run_time=0.75)
        self.hold(1.55)


class S18_PlatformLedger(VideoScene):
    def construct(self):
        title = title_block("索尼算的是平台账，不只是单款游戏账", "私人收益与私人损失", accent=BLUE)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        platform = Group(emoji("🏢", h=0.92), cn("索尼平台", h=0.34, bold=True, color=BLUE, font_size=66)).arrange(DOWN, buff=0.10).move_to(ORIGIN + UP * 0.05)
        node_specs = [
            ("🎮", "硬件", LEFT * 4.55 + UP * 1.20),
            ("🛒", "数字商店", LEFT * 4.55),
            ("💳", "支付与账号", LEFT * 4.55 + DOWN * 1.20),
            ("🎫", "订阅", RIGHT * 4.55 + UP * 1.20),
            ("🧩", "第一方内容", RIGHT * 4.55),
            ("🤝", "第三方分发", RIGHT * 4.55 + DOWN * 1.20),
        ]
        nodes = Group()
        links = Group()
        for icon_value, label, position in node_specs:
            node = Group(emoji(icon_value, h=0.46), cn(label, h=0.23, bold=True, color=MUTED, font_size=50)).arrange(DOWN, buff=0.06).move_to(position)
            nodes.add(node)
            links.add(Line(platform.get_center(), node.get_center(), color=LINE, stroke_width=2.4))
        ecosystem_label = cn("一项格式规则，会同时穿过这些业务", h=0.31, bold=True, color=VIOLET, font_size=62).move_to(DOWN * 2.02)
        self.play(FadeIn(platform, scale=0.9), LaggedStart(*[Create(link) for link in links], lag_ratio=0.06), LaggedStart(*[FadeIn(node) for node in nodes], lag_ratio=0.08), run_time=1.15)
        self.play(FadeIn(ecosystem_label, shift=UP * 0.08))
        self.hold(0.40)
        self.play(FadeOut(Group(platform, links, nodes, ecosystem_label)), run_time=0.60)

        gain_panel = flat_panel(6.05, 3.45, fill=GREEN_SOFT, stroke=GREEN).move_to(LEFT * 3.25 + DOWN * 0.30)
        loss_panel = flat_panel(6.05, 3.45, fill=RED_SOFT, stroke=RED).move_to(RIGHT * 3.25 + DOWN * 0.30)
        gain_title = Group(emoji("📈", h=0.48), cn("平台可能得到 G", h=0.30, bold=True, color=GREEN, font_size=60)).arrange(RIGHT, buff=0.12).move_to(gain_panel.get_top() + DOWN * 0.42)
        loss_title = Group(emoji("📉", h=0.48), cn("平台可能失去 L", h=0.30, bold=True, color=RED, font_size=60)).arrange(RIGHT, buff=0.12).move_to(loss_panel.get_top() + DOWN * 0.42)

        def ledger_rows(items: list[tuple[str, str]], color: str) -> Group:
            return Group(
                *[
                    Group(emoji(icon_value, h=0.35), cn(label, h=0.24, color=color, bold=True, max_width=4.85, font_size=50)).arrange(RIGHT, buff=0.13)
                    for icon_value, label in items
                ]
            ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)

        gains = ledger_rows(
            [
                ("🏭", "压盘、库存、物流与硬件节约"),
                ("🛒", "商店利润、促销与版本控制"),
                ("📊", "数据、账号关系与留存"),
                ("🔒", "削弱二手和外部零售约束"),
            ],
            GREEN,
        ).move_to(gain_panel.get_center() + DOWN * 0.25)
        losses = ledger_rows(
            [
                ("🚪", "实体玩家同价不转化"),
                ("🧩", "DLC、订阅与活跃度随人流失"),
                ("🏪", "展示、送礼、现金与回购网络缩小"),
                ("⚠️", "信任、监管与第三方格式风险"),
            ],
            RED,
        ).move_to(loss_panel.get_center() + DOWN * 0.25)
        left_ledger = Group(gain_panel, gain_title, gains)
        right_ledger = Group(loss_panel, loss_title, losses)
        self.play(FadeIn(gain_panel), FadeIn(loss_panel), FadeIn(gain_title), FadeIn(loss_title), run_time=0.65)
        self.play(loss_panel.animate.set_opacity(0.16), loss_title.animate.set_opacity(0.16), LaggedStart(*[FadeIn(row, shift=RIGHT * 0.08) for row in gains], lag_ratio=0.10), run_time=0.85)
        self.play(left_ledger.animate.set_opacity(0.18), loss_panel.animate.set_opacity(1), loss_title.animate.set_opacity(1), LaggedStart(*[FadeIn(row, shift=LEFT * 0.08) for row in losses], lag_ratio=0.10), run_time=0.85)
        self.play(FadeOut(left_ledger), FadeOut(right_ledger), run_time=0.55)

        equation = latex(r"\Delta\Pi_S=G_S-L_S", h=0.72, color=INK).move_to(UP * 1.60)
        equation.set_color_by_tex("G_S", GREEN)
        equation.set_color_by_tex("L_S", RED)
        decision = Group(
            latex(r"G_S>L_S", h=0.52, color=VIOLET),
            cn("平台私人利润就会上升", h=0.30, bold=True, color=VIOLET, font_size=60),
        ).arrange(DOWN, buff=0.12).move_to(DOWN * 0.20)
        footer = cn("这仍然不等于每一名玩家更好，也不等于社会福利更高", h=0.34, bold=True, color=CORAL, font_size=66).to_edge(DOWN, buff=0.34)
        self.play(FadeIn(equation, shift=UP * 0.08), FadeIn(decision), FadeIn(footer), run_time=0.75)
        self.hold(1.45)


class S19_MarginThreshold(VideoScene):
    def construct(self):
        title = title_block("少一些玩家，也可能有更多私人利润", "把利润画成“人数 × 每人贡献”的面积", accent=GREEN)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        base_bottom = -0.42
        physical_rect = Rectangle(width=4.60, height=1.55, fill_color=VIOLET, fill_opacity=0.78, stroke_color=VIOLET, stroke_width=2)
        physical_rect.move_to(np.array([-3.65, base_bottom + physical_rect.height / 2, 0]))
        digital_rect = Rectangle(width=4.60 * 0.67, height=1.55 * 1.50, fill_color=GREEN, fill_opacity=0.78, stroke_color=GREEN, stroke_width=2)
        digital_rect.move_to(np.array([2.75, base_bottom + digital_rect.height / 2, 0]))

        physical_title = Group(emoji("💿", h=0.42), cn("实体体系", h=0.28, bold=True, color=VIOLET, font_size=58)).arrange(RIGHT, buff=0.10).next_to(physical_rect, UP, buff=0.15)
        digital_title = Group(emoji("📲", h=0.42), cn("同价数字体系", h=0.28, bold=True, color=GREEN, font_size=58)).arrange(RIGHT, buff=0.10).next_to(digital_rect, UP, buff=0.15)
        physical_area = Group(cn("总贡献", h=0.22, bold=True, color=PAPER, font_size=48), latex(r"100\times100=10{,}000", h=0.38, color=PAPER)).arrange(DOWN, buff=0.10).move_to(physical_rect)
        digital_area = Group(cn("总贡献", h=0.22, bold=True, color=PAPER, font_size=48), latex(r"67\times150=10{,}050", h=0.36, color=PAPER)).arrange(DOWN, buff=0.10).move_to(digital_rect)

        physical_width = Brace(physical_rect, DOWN, color=VIOLET)
        physical_width_label = Group(cn("买家数", h=0.21, color=VIOLET, bold=True, font_size=48), latex("100", h=0.31, color=VIOLET)).arrange(RIGHT, buff=0.09).next_to(physical_width, DOWN, buff=0.08)
        physical_height = DoubleArrow(physical_rect.get_corner(DR) + RIGHT * 0.22, physical_rect.get_corner(UR) + RIGHT * 0.22, color=VIOLET, stroke_width=3, buff=0)
        physical_height_label = Group(cn("每人贡献", h=0.20, color=VIOLET, bold=True, font_size=46), latex(r"\mu_P=100", h=0.29, color=VIOLET)).arrange(DOWN, buff=0.07).next_to(physical_height, RIGHT, buff=0.10)

        digital_width = Brace(digital_rect, DOWN, color=BLUE)
        digital_width_label = Group(cn("留下的买家", h=0.21, color=BLUE, bold=True, font_size=48), latex(r"67=\kappa\times100", h=0.29, color=BLUE)).arrange(RIGHT, buff=0.09).next_to(digital_width, DOWN, buff=0.08)
        digital_height = DoubleArrow(digital_rect.get_corner(DR) + RIGHT * 0.22, digital_rect.get_corner(UR) + RIGHT * 0.22, color=GREEN, stroke_width=3, buff=0)
        digital_height_label = Group(cn("每人贡献", h=0.20, color=GREEN, bold=True, font_size=46), latex(r"\mu_D=150", h=0.29, color=GREEN)).arrange(DOWN, buff=0.07).next_to(digital_height, RIGHT, buff=0.10)

        self.play(FadeIn(physical_title), DrawBorderThenFill(physical_rect), FadeIn(physical_area), GrowFromCenter(physical_width), FadeIn(physical_width_label), GrowArrow(physical_height), FadeIn(physical_height_label), run_time=1.0)
        transition = Arrow(LEFT * 0.90 + UP * 0.38, RIGHT * 0.78 + UP * 0.38, color=MUTED, stroke_width=4, buff=0)
        transition_label = cn("人数缩到 67%", h=0.22, bold=True, color=BLUE, font_size=48).next_to(transition, UP, buff=0.08)
        self.play(GrowArrow(transition), FadeIn(transition_label), FadeIn(digital_title), DrawBorderThenFill(digital_rect), FadeIn(digital_area), run_time=1.0)
        self.play(GrowFromCenter(digital_width), FadeIn(digital_width_label), GrowArrow(digital_height), FadeIn(digital_height_label), run_time=0.75)

        comparison = Group(
            emoji("⚖️", h=0.45),
            cn("底变窄，高变高，面积仍略大", h=0.31, bold=True, color=INK, font_size=62),
        ).arrange(RIGHT, buff=0.12).move_to(DOWN * 1.82)
        self.play(FadeIn(comparison, shift=UP * 0.08))
        self.hold(0.45)

        area_visual = Group(physical_rect, digital_rect, physical_title, digital_title, physical_area, digital_area, physical_width, physical_width_label, physical_height, physical_height_label, digital_width, digital_width_label, digital_height, digital_height_label, transition, transition_label, comparison)
        self.play(FadeOut(area_visual), run_time=0.55)
        threshold = latex(r"\kappa\mu_D\ge\mu_P\quad\Longleftrightarrow\quad\frac{\mu_D}{\mu_P}\ge\frac{1}{\kappa}", h=0.72, color=INK).move_to(UP * 0.52)
        threshold.set_color_by_tex(r"\kappa", BLUE)
        threshold.set_color_by_tex(r"\mu_D", GREEN)
        threshold.set_color_by_tex(r"\mu_P", VIOLET)
        explanation = cn("留下的人数比例 × 数字单位贡献，至少要覆盖原实体单位贡献", h=0.31, bold=True, color=INK, font_size=62).move_to(DOWN * 0.48)
        example = Group(cn("本例", h=0.24, bold=True, color=VIOLET, font_size=52), latex(r"\kappa=0.67\quad\Rightarrow\quad\mu_D/\mu_P\ge1.49", h=0.52, color=VIOLET)).arrange(RIGHT, buff=0.14).move_to(DOWN * 1.25)
        self.play(FadeIn(threshold, shift=UP * 0.08), FadeIn(explanation), FadeIn(example), run_time=0.80)
        modifiers = Group(
            pill("固定成本节约 → 门槛下降", fill=GREEN_SOFT, color=GREEN),
            pill("DLC / 订阅用户流失 → 门槛上升", fill=RED_SOFT, color=RED),
        ).arrange(RIGHT, buff=0.36).to_edge(DOWN, buff=0.33)
        self.play(FadeIn(modifiers, shift=UP * 0.06))
        self.hold(1.35)


class S20_Welfare(VideoScene):
    def construct(self):
        title = title_block("平台多赚 100，不等于社会多出 100", "私人利润与社会福利", accent=CORAL)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        player = labeled_emoji("👩", "玩家", emoji_h=0.78, color=BLUE).move_to(LEFT * 4.85 + UP * 0.82)
        platform = labeled_emoji("🏢", "平台", emoji_h=0.78, color=VIOLET).move_to(RIGHT * 4.85 + UP * 0.82)
        money = emoji("💴", h=0.58).move_to(LEFT * 3.55 + UP * 1.05)
        flow = Arrow(LEFT * 3.20 + UP * 1.05, RIGHT * 3.20 + UP * 1.05, color=GOLD, stroke_width=5, buff=0.15)
        debit = latex(r"-100", h=0.54, color=RED).next_to(player, DOWN, buff=0.20)
        credit = latex(r"+100", h=0.54, color=GREEN).next_to(platform, DOWN, buff=0.20)
        self.play(FadeIn(player), FadeIn(platform), FadeIn(money))
        self.play(GrowArrow(flow), money.animate.move_to(RIGHT * 3.55 + UP * 1.05), FadeIn(debit), FadeIn(credit), run_time=0.95)

        transfer = Group(
            latex(r"-100+100=0", h=0.70, color=INK),
            cn("钱换了口袋，社会总资源没有自动增加", h=0.31, bold=True, color=CORAL, font_size=62),
        ).arrange(DOWN, buff=0.14).move_to(DOWN * 0.32)
        self.play(FadeIn(transfer, shift=UP * 0.08))
        self.hold(0.55)
        transfer_visual = Group(player, platform, money, flow, debit, credit, transfer)
        self.play(FadeOut(transfer_visual), run_time=0.65)

        distinction = Group(
            Group(cn("平台利润", h=0.30, bold=True, color=VIOLET, font_size=60), emoji("📈", h=0.42)).arrange(RIGHT, buff=0.12),
            latex(r"\ne", h=0.44, color=CORAL),
            Group(cn("社会福利", h=0.30, bold=True, color=CORAL, font_size=60), emoji("❓", h=0.42)).arrange(RIGHT, buff=0.12),
        ).arrange(RIGHT, buff=0.18).move_to(UP * 1.66)
        self.play(FadeIn(distinction))

        gain_items = Group(
            Group(emoji("🏭", h=0.48), cn("少压盘、少库存", h=0.24, bold=True, color=GREEN, font_size=52)).arrange(DOWN, buff=0.07),
            Group(emoji("🚚", h=0.48), cn("少运输与硬件成本", h=0.24, bold=True, color=GREEN, font_size=52)).arrange(DOWN, buff=0.07),
            Group(emoji("💡", h=0.48), cn("利润真的形成创新", h=0.24, bold=True, color=GREEN, font_size=52)).arrange(DOWN, buff=0.07),
        ).arrange(RIGHT, buff=0.72).move_to(LEFT * 3.35 + UP * 0.15)
        loss_items = Group(
            Group(emoji("🚪", h=0.48), cn("低预算玩家退出", h=0.24, bold=True, color=RED, font_size=52)).arrange(DOWN, buff=0.07),
            Group(emoji("🔒", h=0.48), cn("竞争与退出权减弱", h=0.24, bold=True, color=RED, font_size=52)).arrange(DOWN, buff=0.07),
            Group(emoji("🗃️", h=0.48), cn("下架停服与保存风险", h=0.24, bold=True, color=RED, font_size=52)).arrange(DOWN, buff=0.07),
        ).arrange(RIGHT, buff=0.55).move_to(RIGHT * 3.35 + UP * 0.15)
        gain_heading = cn("真实资源节约或新增价值", h=0.28, bold=True, color=GREEN, font_size=58).move_to(LEFT * 3.35 + UP * 0.95)
        loss_heading = cn("真实退出、锁定与风险", h=0.28, bold=True, color=RED, font_size=58).move_to(RIGHT * 3.35 + UP * 0.95)
        divider = Line(UP * 1.15, DOWN * 1.05, color=LINE, stroke_width=2)
        self.play(FadeIn(gain_heading), FadeIn(loss_heading), Create(divider))
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.08) for item in gain_items], lag_ratio=0.12), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(item, shift=UP * 0.08) for item in loss_items], lag_ratio=0.12), run_time=0.75)

        beam = Line(LEFT * 3.25, RIGHT * 3.25, color=INK, stroke_width=5).move_to(DOWN * 1.35)
        pivot = Triangle(fill_color=INK, fill_opacity=1, stroke_opacity=0).scale(0.24).rotate(PI).next_to(beam, DOWN, buff=-0.02)
        question = emoji("❓", h=0.55).next_to(pivot, DOWN, buff=0.18)
        balance = Group(beam, pivot, question)
        self.play(FadeIn(balance))
        self.play(balance.animate.rotate(0.09, about_point=pivot.get_top()), run_time=0.45)
        self.play(balance.animate.rotate(-0.18, about_point=pivot.get_top()), run_time=0.65)
        self.play(balance.animate.rotate(0.09, about_point=pivot.get_top()), run_time=0.45)
        footer = note("社会福利的方向，要比较真实收益与真实损失；不能把平台新增收入直接算成社会新增价值。", color=CORAL)
        footer.to_edge(DOWN, buff=0.30)
        self.play(FadeIn(footer))
        self.hold(1.45)


class S21_AlternativesEnding(VideoScene):
    def construct(self):
        title = title_block("不只有“保留塑料盘”或“彻底禁售”", "可以设计的连续选择", accent=TEAL)
        self.play(FadeIn(title, shift=DOWN * 0.10))

        items = [
            ("🔁", "可转让数字许可证", "一份权利只给一名持有人", TEAL, TEAL_SOFT),
            ("🤝", "适度转售分成", "让权利方参与二次现金流", VIOLET, VIOLET_SOFT),
            ("⏱️", "最低持有期", "保护首发窗口，仍保留退出", GOLD, GOLD_SOFT),
            ("↩️", "试玩、短租与退款", "给买错的人一条退出路径", BLUE, BLUE_SOFT),
            ("💳", "官方回购", "给出透明残值与商店余额", GREEN, GREEN_SOFT),
            ("🗃️", "停服与保存保障", "离线解锁、迁移与档案", CORAL, CORAL_SOFT),
        ]
        cells = Group()
        for icon_value, heading, detail, color, fill in items:
            panel = flat_panel(3.85, 1.28, fill=fill, stroke=color)
            image = emoji(icon_value, h=0.48).move_to(panel.get_left() + RIGHT * 0.48)
            heading_m = cn(heading, h=0.25, bold=True, color=color, max_width=2.70, font_size=54)
            detail_m = cn(detail, h=0.20, color=MUTED, max_width=2.70, font_size=46)
            text_group = Group(heading_m, detail_m).arrange(DOWN, buff=0.10, aligned_edge=LEFT).move_to(panel.get_center() + RIGHT * 0.42)
            cell = Group(panel, image, text_group)
            cells.add(cell)
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.45, 0.36)).move_to(DOWN * 0.10)
        self.play(LaggedStart(*[FadeIn(cell, shift=UP * 0.10) for cell in cells], lag_ratio=0.09), run_time=1.25)
        self.hold(0.65)
        self.play(FadeOut(cells), run_time=0.60)

        rights_heading = cn("光盘不神圣，真正要保留的是它打包的权利", h=0.40, bold=True, color=INK, font_size=72).move_to(UP * 1.70)
        disc = Group(emoji("💿", h=0.94), cn("实体盘", h=0.27, bold=True, color=VIOLET, font_size=56)).arrange(DOWN, buff=0.08).move_to(LEFT * 4.95 + UP * 0.05)
        code = Group(emoji("🔢", h=0.94), cn("数字许可证", h=0.27, bold=True, color=BLUE, font_size=56)).arrange(DOWN, buff=0.08).move_to(RIGHT * 4.95 + UP * 0.05)
        right_names = ["转让", "退出", "低价流通", "长期保存", "价格约束"]
        right_colors = [TEAL, BLUE, GOLD, CORAL, VIOLET]
        rights = Group(*[pill(name, fill=PAPER, color=color, height=0.46) for name, color in zip(right_names, right_colors)])
        rights.arrange(DOWN, buff=0.16).move_to(LEFT * 2.55 + DOWN * 0.18)
        target_rights = rights.copy().move_to(RIGHT * 2.55 + DOWN * 0.18)
        path_arrows = Group(*[Arrow(right.get_right(), target.get_left(), color=color, stroke_width=2.8, buff=0.10) for right, target, color in zip(rights, target_rights, right_colors)])
        self.play(FadeIn(rights_heading), FadeIn(disc), FadeIn(rights), FadeIn(code), run_time=0.80)
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in path_arrows], lag_ratio=0.08), run_time=0.70)
        self.play(*[right.animate.move_to(target) for right, target in zip(rights, target_rights)], run_time=1.05)
        migrated = Group(code, rights)
        self.play(FadeOut(path_arrows), FadeOut(disc), Indicate(migrated, color=TEAL), run_time=0.65)

        self.play(FadeOut(title), FadeOut(rights_heading), FadeOut(rights), code.animate.move_to(RIGHT * 5.45 + UP * 0.65), run_time=0.65)
        line2 = cn("索尼没碟了，码还在。", h=0.72, bold=True, color=INK, font_size=100).move_to(UP * 0.72)
        line3 = cn("这串码是一份可以长期支配、可以退出的游戏权利，\n还是单一商店里一张随时可能改规则的门票？", h=0.70, align="center", color=VIOLET, bold=True, max_width=11.4, font_size=72).move_to(DOWN * 0.55)
        self.play(FadeIn(line2, scale=0.96), FadeIn(line3, shift=UP * 0.08), run_time=0.95)

        repo = cn(f"项目仓库：{REPO_URL}", h=0.23, color=BLUE, max_width=12.0, font_size=50).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(repo))
        self.hold(1.8)
