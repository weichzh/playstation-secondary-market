# 截图素材清单

把截图以 PNG、JPG、JPEG 或 WEBP 放进 `assets/screenshots/`。动画会按文件名前缀自动读取；同一组可以放任意张，程序会选取最适合当前版面的前几张。

| 画面 | 文件名前缀 | 建议数量 |
| --- | --- | ---: |
| Steam Machine 公布价格后的评论 | `steam_machine_comment_` | 3-6 |
| 索尼公告 | `sony_announcement` | 1 |
| “按理说亲爹一片苦心”对应评论 | `sony_reaction_` | 2-4 |
| 收藏、二手回血、商店定价等评论 | `rights_reaction_` | 2-4 |
| “PlayStation 其实是穷人玩具”对应评论 | `poor_toy_reaction_` | 2-4 |

示例：

```text
assets/screenshots/steam_machine_comment_01.png
assets/screenshots/steam_machine_comment_02.png
assets/screenshots/sony_announcement.png
assets/screenshots/sony_reaction_01.png
assets/screenshots/rights_reaction_01.png
assets/screenshots/poor_toy_reaction_01.png
```

素材缺失时，预览版会显示带目标文件名的占位画面；最终渲染前用 `python render.py --check-assets` 检查，避免把占位画面带进成片。
