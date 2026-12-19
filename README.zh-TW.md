# 技術圖解 · Technical Visual Explainer

**給 AI 程式助理用的畫圖 skill：畫研究用的框架圖與流程圖、一步步展開的簡報圖，以及符合期刊格式的數據圖與表格。**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill 說明](skills/technical-visual-explainer/SKILL.md)

[![Version: v1.1.1](https://img.shields.io/badge/version-v1.1.1-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

![用這個 skill 畫的流程圖：編號模組配線條圖示、箭頭標出傳遞內容，並畫出 PASS / REVISE / HUMAN 分支](docs/assets/readme-framework-zh-TW.png)

*用這個 skill 畫的流程圖：編號模組配線條圖示、箭頭標出傳遞的內容，並畫出檢查分支。通用範例，不含真實資料。*

## 能畫什麼

| 你需要 | skill 怎麼做 | 檔案 |
|---|---|---|
| **框架圖與流程圖** *（論文 Figure 1、研究流程、耦合模型）* | 新圖先比較 4–6 種構圖；已經接受的圖只改你要求的地方。每種角色一個顏色、一個圖示，並畫出 `PASS` / `REVISE` / `HUMAN` 分支 | SVG · .drawio · PDF/PNG |
| **簡報與 README 圖** *（先總覽，再展開單一階段）* | 上方總覽列固定不動，亮起目前階段，在下方展開 | PNG · SVG · PPTX |
| **期刊數據圖與表格** *（AGU／水文、CS/ML、Nature/Science、APA 7）* | 套用期刊的子圖標籤（`(a)` / `a` / `A`）與座標軸樣式，用可重跑的腳本產生 | PNG · PDF · LaTeX |

交圖前 skill 會檢查每張圖：印出時字至少 6 pt、色盲讀者也分得出顏色、每條分支都有接上。

## 快速開始

需要一個會從含 `SKILL.md` 的資料夾載入 skill 的 AI 程式助理；畫數據圖的腳本需要 Python 3 與 matplotlib、numpy。

1. 安裝整個 [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/) 資料夾（`references/`、`scripts/`、
   `assets/` 要一起保留），三種方式選一種：
   - 複製到助理的 skill 資料夾：Claude Code `~/.claude/skills/`、Codex `$CODEX_HOME/skills/`、
     Gemini `~/.gemini/skills/`、Antigravity `~/.agents/skills/`、Cursor `~/.cursor/skills/`；
   - 用 [`ai-research-skills`](https://github.com/WenyuChiou/ai-research-skills) 安裝
     （`bash scripts/deploy.sh --with-companions`，Windows 用 `.\scripts\deploy.ps1 -WithCompanions`）；
   - 或直接請助理：`請安裝這個 skill：https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer`。

   這份 README 和 `docs/` 不要放進 skill 資料夾。
2. 直接用白話提出需求，例如：
   - `用 technical-visual-explainer skill 幫這個流程畫論文 Figure 1，輸出可編輯的 SVG 與 .drawio。`
   - `用 technical-visual-explainer skill 把這些結果畫成水文期刊用的兩格子圖，再附一張 LaTeX 表格。`
   - `用 technical-visual-explainer skill 做一組簡報圖，從總覽一步步放大到每個階段。`

## 範例

所有範例都是通用設計，不含真實資料。每張圖怎麼做：[`docs/examples/`](docs/examples/README.md)（英文）。

**論文框架圖**：一個會用工具的簡單 LLM 代理人，裡面有規劃、行動、評估和記憶。

![會用工具的簡單 LLM 代理人框架圖：代理人內有規劃、行動、評估、記憶，外面是環境與結果，並畫出 PASS / REVISE 分支](docs/assets/agent-framework-zh-TW.png)

**詳細流程圖**：水文模型與代理人模型耦合的流程，含檢查分支（英文圖）。

![水文與代理人模型耦合流程圖：含訓練／驗證分割條、耦合矩陣與 PASS / REVISE / HUMAN 分支](docs/assets/mode2_hybrid_flowchart_en.png)

**簡報圖**：上方是總覽列，下方展開目前的階段（英文圖）。

![漸進式簡報圖：上方總覽列，下方展開文獻階段與它的檢查分支](docs/assets/mode2_literature_demo_en.png)

**期刊數據圖與表格（英文圖）**：

| 水文 `(a)` / `(b)` | CS/ML Pareto 前緣與擴展曲線 |
| :---: | :---: |
| ![水文雙子圖範例，標 (a) 與 (b)](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto 前緣與多種子擴展曲線範例](docs/assets/domain_cs_pareto_en.png) |
| **Nature / Science `a` / `b`** | **心理計量路徑與 APA 7 表格** |
| ![Nature 風格極簡座標軸與粗體 a、b 標籤](docs/assets/domain_nature_minimal_en.png) | ![APA 路徑比較與小數點對齊表格](docs/assets/domain_apa_pathway_en.png) |

## 檢查與致謝

- **檢查**：分支結構、一般與色盲視覺下的配色，以及 SVG、PDF、PNG 的印刷檢查（字型、解析度、字級）。完整清單與評分標準：
  [驗收標準](skills/technical-visual-explainer/references/acceptance-and-failures.md)。
- **搭配的 skill**：實驗與資料分割檢查（`research-analysis-verifier`）用 [`research-hub`](https://github.com/WenyuChiou/research-hub)；論文正文與圖說檢查用
  [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills)；簡報講稿用
  [`research-talk-coach`](https://github.com/WenyuChiou/research-talk-coach)。
- **靈感來源**（這裡的程式碼全部原創，MIT）：多構圖探索與 Figure 1 層次參考
  [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw)（Apache-2.0）；多子圖統計圖寫法參考
  [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers)（CC BY-NC 4.0）；極簡 Matplotlib 樣式參考
  [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots)（MIT）。
