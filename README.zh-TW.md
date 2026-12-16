![技術圖解：整理關係、產圖、檢查，以及彼此對應的細節展開](docs/assets/readme-zh-TW.jpg)

# 技術圖解 · Technical Visual Explainer

**提供主題與參考資料，讓 agent 畫出清楚的圖，並讓細節與整體架構對得起來。**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill](skills/technical-visual-explainer/SKILL.md) · [設計紀錄](docs/design/brief.md) · [畫面驗收紀錄](docs/design/qa.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

這是一個可攜式 agent skill，適用於流程、架構、機制、耦合系統與漸進式簡報圖組。它引導 agent 先釐清關係、選對圖型、在實際顯示尺寸檢查產出圖片，並在需要時交付真正可編輯的檔案。實測數據請交給可重現的 Python/R 繪圖工具，不以生成圖代替數據。

## 適用圖型與選圖表

| 讀者想知道什麼 | 適合的圖型 |
|---|---|
| 下一步會發生什麼？ | 有明確分支、檢查與返回目標的流程圖 |
| 哪個部分建立在哪個基礎上？ | 區分邊界與依賴關係的分層架構圖 |
| 這個部分如何運作？ | 連接同一張總覽地圖的細節展開圖 |
| 不同方案差在哪裡？ | 使用相同比較基準的平行比較圖 |
| 一個系統如何影響另一個？ | 機制圖或系統耦合圖（非硬套 agent 迴圈） |

**總覽連到細節（設計示例）：** 保留相同的階段名稱、順序與彩色圖示語意，亮起 Stage 1 並在下方展開細節。

![AutoResearchAgent 總覽：研究流程建立在既有 Codex harness 上](docs/assets/example-overview.png)
![相同總覽亮起 Stage 1，下方展開文獻處理與檢查流程](docs/assets/example-literature.png)

## 快速安裝

只安裝 [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) 目錄（Repo README 與 `docs/` 不需放進 skill 載入路徑）。將它複製到 `$CODEX_HOME/skills/`（或 `~/.codex/skills/`），或在 Codex 請安裝器執行：

```text
請安裝以下位置的 skill：
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

載入後以 `$technical-visual-explainer` 呼叫（其他 agent 可直接讀取 `SKILL.md`）。套件測試需 Python 3.12+：`python -m unittest discover -s tests -v` 與 `python -m unittest discover -s skills/technical-visual-explainer/evals -p 'test_*.py' -v`。

## 3 個可直接複製的指令

1. **單張 README 總覽圖**
   ```text
   使用 $technical-visual-explainer，根據附件為 CS 學生製作一張白底 README 總覽圖，使用實色填面的角色彩色 icon 與簡短標籤，並以 900px 寬度檢查圖片。
   ```
2. **漸進式簡報圖組**
   ```text
   使用 $technical-visual-explainer 製作 3 張由總覽展開到細節的簡報圖組。保留相同的總覽地圖、階段順序與 icon 配色；以深藍外框亮起目前階段，並在下方展開分支與返回迴圈。
   ```
3. **可編輯 PPTX / SVG 副本**
   ```text
   使用 $technical-visual-explainer 與 editable-companions，先生成無文字的插圖圖層，再組裝為含原生文字與附著連線的可編輯 PowerPoint/SVG 主檔，匯出 PNG 並實測修改、存檔與重新開啟。
   ```

## 0–2 發布驗收標準

每張候選圖都必須在實際觀看尺寸依 [acceptance-and-failures](skills/technical-visual-explainer/references/acceptance-and-failures.md) 逐項評分（**0** = 失敗、**1** = 未驗證、**2** = 通過）；適用項目未全數達 **2** 前，不得覆蓋已核可版本：

| 驗收關卡 | 取得 `2` 的條件 |
|---|---|
| 意義與方向 | 輸入 → 處理 → 輸出、分支與數量皆符合關係圖表 |
| 一般讀者語言 | 生疏縮寫於首次出現時展開說明；標籤直接教會讀者，不塞入閱讀說明框 |
| 版面與可讀性 | 網格與留白均衡、交付寬度下清晰可讀，無接縫遮擋或裁切 |
| 可編輯交付 *(若有要求)* | 原生標籤、連線與可移動圖層通過修改 → 存檔 → 重開測試 |
| 替換比對證據 *(若有要求)* | 與真正的已核可版本並排比對；修正缺陷且未破壞既有結構 |

選用參考：[editable-companions](skills/technical-visual-explainer/references/editable-companions.md)、[visual-grammar](skills/technical-visual-explainer/references/visual-grammar.md)、[check_graph.py](skills/technical-visual-explainer/scripts/check_graph.py) 與 [hydrocnhs.md](skills/technical-visual-explainer/references/hydrocnhs.md)。若需準備簡報投影片與講稿，可搭配 [Research Talk Coach](https://github.com/WenyuChiou/research-talk-coach)。
