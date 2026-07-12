# PlayStation 实体盘二手市场 · Manim 视频

这套工程把 `playstation_secondary_market_paper.tex` 的核心论证改写成 22 个可独立渲染的 Manim 场景。第二版重点重做了四方交易账本、耐用品与盗版对比，以及从卖出/保存决策连续推导转售期权的消费者模型。

## 项目结构

- `文案.md`：可直接配音的第二版旁白稿。
- `分镜.md`：逐场景画面设计、资产状态和公式出现顺序。
- `scenes_v2.py`：当前正式动画；场景顺序集中在 `video_config.py`。
- `playstation_secondary_market_paper.tex`：完整论文原稿与推导依据。
- `assets/README.md`：用户评论和索尼公告截图的命名规则。
- `render.py`：逐场景渲染与最终素材门禁。
- `concat.py`：按正式顺序合并所有场景。
- `qa_frames.py`：抽取接触表，用于检查遮挡、字号和转场。

旧版动画保存在 `scenes_legacy.py`，不参与当前渲染。

## 视觉与公式

- 所有公式均由 `MathTex` / LaTeX 编译为矢量图，不用普通文字冒充公式。
- 中文使用三倍采样的透明图层，1080p 与 4K 输出保持清晰。
- 人物、物品和平台对象优先使用系统彩色 emoji，不再手绘一套互不一致的图标。
- 每个场景使用独立 TeX 缓存，避免 Windows 并行渲染时互相清理文件。
- 截图缺失时，草稿会显示明确的文件名占位；`final` 和 `4k` 会直接拒绝渲染相关场景。

## 环境

需要 Python 3.12、TeX Live（含 `latex` 与 `dvisvgm`）和简体中文字体。Windows 默认使用微软雅黑与 Segoe UI Emoji；其他系统可通过环境变量指定：

```powershell
$env:MANIM_SC_FONT_REG = "C:\path\to\NotoSansCJK-Regular.ttc"
$env:MANIM_SC_FONT_BOLD = "C:\path\to\NotoSansCJK-Bold.ttc"
$env:MANIM_EMOJI_FONT = "C:\path\to\NotoColorEmoji.ttf"
uv sync
```

## 截图素材

按 `assets/README.md` 的文件名把截图放进 `assets/screenshots/`，然后运行：

```powershell
uv run python render.py --check-assets
```

Steam Machine 评论需要至少 3 张；索尼公告需要 1 张；三组玩家评论各需要至少 1 张。预览允许占位，最终质量不允许。

## 渲染

渲染完整 720p 预览：

```powershell
uv run python render.py --quality preview --jobs 3
```

只渲染一个场景，或快速保存全部场景末帧：

```powershell
uv run python render.py --quality draft --scene S11_ConsumerOptionTree
uv run python render.py --quality draft --still --jobs 3
```

可用质量为 `draft`（480p15）、`preview`（720p24）、`final`（1080p30）和 `4k`（2160p30）。

合并全部 22 个场景：

```powershell
uv run python concat.py --quality preview --output playstation_secondary_market_v2_preview.mp4
```

如果系统没有 `ffmpeg` 命令，合并脚本会自动使用 PyAV 重新编码。结果位于 `media/videos/scenes_v2/`。

## 仓库与 Release

片头和片尾默认使用本项目的公开仓库地址；派生项目可以通过环境变量覆盖：

```powershell
$env:PROJECT_REPO_URL = "https://github.com/weichzh/playstation-secondary-market"
uv run python render.py --quality final
```

仓库已经公开，但暂不创建 GitHub Release。后续顺序是：补齐截图、完成最终 1080p 渲染、视觉检查，最后把论文 PDF 和正式成片上传到 Release。
