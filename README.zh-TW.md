![以圖示為主的研究流程圖：編號區塊配生成的圖示、箭頭標出傳遞內容，並畫出 PASS / REVISE / HUMAN 分支](docs/assets/readme-framework-zh-TW.png)

# 技術圖解 · Technical Visual Explainer

**一個整合研究全週期的視覺工作流 Skill：涵蓋流程與系統架構圖、漸進式簡報圖組，以及符合期刊規範的數據圖與學術表格。**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill 完整說明](skills/technical-visual-explainer/SKILL.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

## 這個 Skill 能畫什麼

| 你想畫什麼 | 處理方式 | 輸出格式 |
|---|---|---|
| **流程圖與系統架構圖** *(論文 Figure 1、研究流程、耦合模型)* | 已經接受的圖就保留，只改你要求的地方；沒有時才比較 4–6 種構圖。`flowchart_kit.py` 寫出 `.svg` + `.drawio`，每種角色一個顏色與圖示，印出時字至少 6 pt，並強制畫出 `PASS` / `REVISE` / `HUMAN` 分支 | `SVG` · `.drawio` · `PDF/PNG` |
| **漸進式簡報與 README 圖組** *(總覽 → 單點展開)* | 固定上方總覽階段列與配色語意，在下方亮起目前階段並展開分支迴圈 | `PNG` · `SVG` · `PPTX` |
| **期刊定量數據圖與學術表格** *(AGU/水文、CS/ML、Nature/Science、APA 7)* | 自動套用目標期刊的子圖標籤 (`(a)` / `a` / `A`)、Open L-axes 與可重現繪圖腳本 | `PNG` · `PDF` · `LaTeX` |

## 視覺範例

### 流程圖與系統架構圖（漸進式展開 ＋ 向量語意圖元）
`flowchart_kit.py` 給每種角色一個色盲讀者也分得開的顏色和一個實心圖示，長標籤換行而不縮小字，並明確畫出驗證分支。下面兩張是它的內建範例，[`docs/examples/framework_demo_zh-TW.json`](docs/examples/framework_demo_zh-TW.json) 是自訂設定檔的例子。本頁最上方的圖是給論文與簡報用的混合風格：每個編號區塊放一個小的生成線條圖示，左邊放一個實際的問題、右邊出答案，文字與箭頭都是向量（[`docs/examples/make_readme_hero.py`](docs/examples/make_readme_hero.py)）；這是通用範例，不含實驗結果。圖中的圖示是 skill 內附的一組 AI agent 框架風格圖示，[圖示組說明](skills/technical-visual-explainer/references/icon-sets.md)寫了怎麼做一組自己的。

![Stage 1: Literature 漸進式展開流程圖範例（上方總覽＋下方文獻檢索與驗證分支，角色配色與圖示）](docs/assets/mode2_literature_demo_en.png)
![耦合 Hydro-ABM 工作流範例：包含資料分割條、2×2 耦合矩陣與 PASS/REVISE/HUMAN 分支](docs/assets/mode2_hybrid_flowchart_en.png)

同樣混合風格的論文框架圖：一個會用工具的簡單 LLM 代理人，裡面有規劃、行動、評估和記憶四個模組，外面是給任務的人和它操作的環境。行動模組一步步呼叫工具，直到有答案草稿；評估模組決定交出，或把教訓寫進記憶留給下一次（[`docs/examples/make_agent_framework.py`](docs/examples/make_agent_framework.py)；通用設計，不含實驗結果）。

![會用工具的簡單 LLM 代理人框架圖：代理人內有規劃、行動、評估、記憶，外面是環境與結果，並畫出 PASS / REVISE 分支](docs/assets/agent-framework-zh-TW.png)

### 依學科與期刊自動對齊的數據圖表

| 水文／耦合 ABM（`(a)` / `(b)`） | CS 效率 Pareto 與擴展曲線（`(a)` / `(b)`） |
| :---: | :---: |
| ![水文與地球科學雙子圖範例，展示 (a) 與 (b) 標籤](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto 前緣與多種子擴展曲線範例](docs/assets/domain_cs_pareto_en.png) |
| **Nature / Science 極簡風格（`a` / `b`）** | **心理計量路徑與 APA 7 表格排版** |
| ![Nature 風格 Open L-axes 與粗體小寫 a/b 標籤](docs/assets/domain_nature_minimal_en.png) | ![APA 路徑比對與小數點對齊表格範例](docs/assets/domain_apa_pathway_en.png) |

## 快速開始

只安裝 [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) 資料夾（README 與 `docs/` 不需放進 skill 載入路徑）。可複製到 `$CODEX_HOME/skills/`、透過 `ai-research-skills` 的 `deploy.ps1 -WithCompanions` 部署，或在 Codex 貼上以下安裝指令：

```text
請安裝以下位置的 skill：
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

### 常用提示詞
1. **系統流程圖 / 論文 Figure 1：**
   `使用 $technical-visual-explainer 先比較幾種架構構圖，搭配 flowchart_kit.py 產出包含 PASS/REVISE 明確分支的向量 SVG 與 .drawio，轉出 Type 42 PDF／300-DPI PNG，再用 audit_paper_figure.py --print-width 7 檢查。`
2. **期刊數據圖與 LaTeX 表格：**
   `使用 $technical-visual-explainer（earth-hydro-engineering）繪製包含 (a)/(b) Open L-axes 的實驗圖與 booktabs 表格，並執行 audit_paper_figure.py 通過預檢。`
3. **漸進式簡報圖組：**
   `使用 $technical-visual-explainer 製作從總覽展開到細節的漸進式圖組，固定上方階段列並於下方展開目前階段的分支迴圈。`

## 品質把關與致謝

- **內建檢查機制：** 分支拓撲驗證（`check_graph.py`）、角色配色檢查（`check_palette.py`，一般視覺與色盲視覺都檢查）、`flowchart_kit.py`（直接寫出向量 `.svg` 與 `.drawio`，必要時另步轉出 PDF/PNG 預檢）、`audit_paper_figure.py`（`FIG001`–`FIG003`／`FIG006`–`FIG012`，`FIG012` 標出印出寬度下小於 6 pt 的字），以及 0–2 視覺驗收標準（[詳細規範](skills/technical-visual-explainer/references/acceptance-and-failures.md)）。
- **生態系搭配：** 實驗數據／split 稽核使用 `research-hub`；論文正文與 Caption 一致性檢查（`FIG004`–`FIG005`）使用 [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills)；簡報講稿搭配 [`research-talk-coach`](https://github.com/WenyuChiou/research-talk-coach)。
- **靈感致謝（100% 原創 MIT 實作）：** 多構圖探索與 Figure 1 層次參考 [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw)（Apache-2.0）；頂會多子圖統計視覺參考 [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers)（CC BY-NC 4.0）；極簡 Matplotlib 樣式參考 [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots)（MIT）。
