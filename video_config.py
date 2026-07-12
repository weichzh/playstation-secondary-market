from __future__ import annotations

import os


SCENE_FILE = "scenes_v2.py"

SCENES = [
    "S00_TitleCredit",
    "S01_ProjectLinks",
    "S02_SteamComments",
    "S03_SonyAnnouncement",
    "S04_PlayerReactions",
    "S05_TransactionLedger",
    "S06_CashCostComparison",
    "S07_DurableAging",
    "S08_DiscValuePaths",
    "S09_ResaleVsPiracy",
    "S10_TwoEffects",
    "S11_ConsumerOptionTree",
    "S12_FullConsumerModel",
    "S13_BudgetRecycling",
    "S14_ConversionGap",
    "S15_Heterogeneity",
    "S16_ProducerThreshold",
    "S17_ResearchEvidence",
    "S18_PlatformLedger",
    "S19_MarginThreshold",
    "S20_Welfare",
    "S21_AlternativesEnding",
]

OVERLEAF_TEMPLATE_URL = "https://www.overleaf.com/project/69cbb3f2bbe94c3367049c7b"

# Forks can override this at render time; the canonical project URL is the
# default used by the title and ending scenes.
REPO_URL = os.getenv(
    "PROJECT_REPO_URL",
    "https://github.com/weichzh/playstation-secondary-market",
)
RELEASE_NOTE = "最终视频完成后：论文与成片进入 GitHub Release"
