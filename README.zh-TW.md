![技術圖解：整理關係、產圖、檢查，以及彼此對應的細節展開](docs/assets/readme-zh-TW.jpg)

# 技術圖解 · Technical Visual Explainer

**單一整合視覺總入口：涵蓋 4 步混合式概念／架構圖、分領域定量數據圖與學術表格，以及漸進式簡報演講圖組。**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill](skills/technical-visual-explainer/SKILL.md) · [設計紀錄](docs/design/brief.md) · [畫面驗收紀錄](docs/design/qa.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

這是一個將「論文繪圖與技術視覺」收斂成**單一大 skill** 的可攜式工具包，避免多顆繪圖 skill 互搶觸發：
- **漸進式簡報／系統演示圖**（`progressive-views` ＋ `visual-grammar`）
- **4 步混合式概念／系統架構圖與 CS 語意圖元**（`hybrid-composition-and-cs-primitives`）
- **分領域定量數據繪圖與出版級表格**（`domain-plots-and-tables` ＋ `paper_figure_kit.py`）

> **生態系乾淨分工：** 實驗數據與 split 稽核交給 `research-analysis-verifier`（`research-hub`）；論文正文 ↔ Caption 一致性檢查、`.docx`/`.tex` 體檢與寫稿中順手畫的簡易單圖交給 [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills)。本 Repo 所有程式碼、樣式表與範例圖皆為從零撰寫之 **100% 原創 MIT 實作**。

## 1. 四步混合式概念／系統架構圖流程

1. **先產出 4–6 種候選構圖**：比較不同版面編排，挑選最貼合研究問題與讀者視線的敘事順序。
2. **加入專屬圖示或 CS 語意圖元**：優先使用精準的數學／矩陣／`O(n)` 拓撲／公式卡片（可搭 `diagram-design` 產出 SVG），需要具象插圖時再用 `imagegen` 生成**無文字**的專屬角色 icon。
3. **統一字體、領域配色、線寬與箭頭語意**：貫徹交付寬度字級、系統調色盤與箭頭規範（實線＝物理/資料流、虛線＝參數/控制傳遞、點線＝校準/驗證）。
4. **輸出 SVG ＋ Type 42 向量 PDF**（並附 PNG 檢視檔），視手動微調需求保留同步的 **`.drawio`** 或 **PPTX** 可編輯檔。

**總覽連到細節（設計示例）：** 保留相同的階段名稱、順序與彩色圖示語意，亮起 Stage 1 並在下方展開細節。

![AutoResearchAgent 總覽：研究流程建立在既有 Codex harness 上](docs/assets/example-overview.png)
![相同總覽亮起 Stage 1，下方展開文獻處理與檢查流程](docs/assets/example-literature.png)

## 2. 分領域定量數據圖與學術表格

繪製實驗圖表前先選定學科與期刊配置，不再套用單一泛用樣板：

| 領域設定檔 (`domain`) | 代表期刊／會議 | 預設子圖標籤 | 核心圖表與表格慣例 |
|---|---|---|---|
| `earth-hydro-engineering` | AGU *WRR*、Elsevier *JoH*、IEEE | **`(a)`**, **`(b)`**, **`(c)`** | Open L-axes、`物理量 (SI 單位)`、95% CI 帶、split-violin (`*`/`n.s.`)、`booktabs` + `siunitx` 表格 |
| `cs-ai-ml` | NeurIPS、ICML、ICLR、ACL、CVPR | **`(a)`**, **`(b)`**（*Nature MI* 用 `a`, `b`） | 欄寬對齊（`3.45 in` / `7.05 in`）、Pareto 散佈（`↑`/`↓` + 直接標註）、多種子曲線、**Banded 主表格** |
| `nature-science-cell` | *Nature*、*Science*、*Cell*、*PNAS* | 不加括號：*Nature* 粗小寫 **`a`**, **`b`**；*Science/Cell* **`A`**, **`B`** | 嚴格 Open L-axes（`89 mm` / `183 mm`）、柔色 CI 帶＋白邊標記點、無底色三線表 |
| `social-psychometrics-apa` | 行為科學、問卷／SEM、政策、APA 7 | **`(a)`**, **`(b)`** | split-violin (`n=...`)、1:1 標準化 `β`（實心／半填／空心顯著標記）、**APA 7** 表格（*`Note.`* 三段順序） |

| 水文／耦合 ABM（`(a)` / `(b)`） | CS 效率 Pareto 與擴展曲線（`(a)` / `(b)`） |
| :---: | :---: |
| ![水文與地球科學雙子圖範例，展示 (a) 與 (b) 標籤](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto 前緣與多種子擴展曲線範例](docs/assets/domain_cs_pareto_en.png) |
| **Nature / Science 極簡風格（`a` / `b`）** | **心理計量路徑與 APA 7 表格排版** |
| ![Nature 風格 Open L-axes 與粗體小寫 a/b 標籤](docs/assets/domain_nature_minimal_en.png) | ![APA 路徑比對與小數點對齊表格範例](docs/assets/domain_apa_pathway_en.png) |

## 快速安裝

只安裝 [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) 目錄（Repo README 與 `docs/` 不需放進 skill 載入路徑）。可複製到 `$CODEX_HOME/skills/`（或 `~/.codex/skills/`）、透過 `ai-research-skills` 的 `deploy.ps1 -WithCompanions` 一鍵部署，或在 Codex 請安裝器執行：

```text
請安裝以下位置的 skill：
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

載入後以 `$technical-visual-explainer` 呼叫（其他 agent 可直接讀取 `SKILL.md`）。本機完整測試（Python 3.12+ + `matplotlib`）：

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s skills/technical-visual-explainer/evals -p 'test_*.py' -v
```

## 可直接複製的提示詞

1. **4 步混合式系統／論文 Figure 1（輸出 SVG ＋ PDF ＋ `.drawio`）**
   ```text
   使用 $technical-visual-explainer（Mode 2）先規劃 5 種候選 Figure 1 構圖比較敘事順序；選定後將通用方框換成 CS 語意矩陣/拓撲圖元或無文字專屬 icon，統一配色、線寬與箭頭語意，輸出向量 SVG、Type 42 PDF 與可手動微調的 .drawio 檔。
   ```
2. **分領域定量數據圖與學術表格**
   ```text
   使用 $technical-visual-explainer（Mode 3，domain=earth-hydro-engineering）搭配 paper_figure_kit.py 繪製包含 (a)/(b) 標籤、Open L-axes 與 siunitx booktabs LaTeX 表格的實驗圖，交件前執行 scripts/audit_paper_figure.py 通過預檢。
   ```
3. **漸進式簡報圖組**
   ```text
   使用 $technical-visual-explainer（Mode 1）製作 3 張由總覽展開到細節的簡報圖組。保留相同的總覽地圖、階段順序與 icon 配色；以深藍外框亮起目前階段，並在下方展開分支與返回迴圈。
   ```

## 0–2 發布驗收標準與工具腳本

每張候選圖都必須在實際觀看尺寸依 [acceptance-and-failures](skills/technical-visual-explainer/references/acceptance-and-failures.md) 逐項評分（**0** = 失敗、**1** = 未驗證、**2** = 通過）；適用項目未全數達 **2** 前，不得覆蓋已核可版本：

| 驗收關卡 | 取得 `2` 的條件 |
|---|---|
| 意義與方向 | 輸入 → 處理 → 輸出、分支與數量皆符合關係圖表 |
| 一般讀者語言 | 生疏縮寫於首次出現時展開說明；標籤直接教會讀者，不塞入閱讀說明框 |
| 版面與可讀性 | 網格與留白均衡、交付寬度下清晰可讀，無接縫遮擋或裁切 |
| 出廠字級與 PDF 預檢 *(數據圖／PDF)* | 通過 `audit_paper_figure.py`（`FIG001`–`FIG003`、`FIG006`–`FIG010`、Type 42 字體、寬度 >= 900 px） |
| 可編輯交付 *(若有要求)* | 原生標籤、連線與可移動圖層通過修改 → 存檔 → 重開測試 |
| 替換比對證據 *(若有要求)* | 與真正的已核可版本並排比對；修正缺陷且未破壞既有結構 |

參考與輔助腳本：[hybrid-composition-and-cs-primitives](skills/technical-visual-explainer/references/hybrid-composition-and-cs-primitives.md)、[domain-plots-and-tables](skills/technical-visual-explainer/references/domain-plots-and-tables.md)、[paper_figure_kit.py](skills/technical-visual-explainer/scripts/paper_figure_kit.py)、[audit_paper_figure.py](skills/technical-visual-explainer/scripts/audit_paper_figure.py)、[editable-companions](skills/technical-visual-explainer/references/editable-companions.md)、[visual-grammar](skills/technical-visual-explainer/references/visual-grammar.md)、[check_graph.py](skills/technical-visual-explainer/scripts/check_graph.py) 與 [hydrocnhs.md](skills/technical-visual-explainer/references/hydrocnhs.md)。若需簡報講稿，可搭配 [Research Talk Coach](https://github.com/WenyuChiou/research-talk-coach)。

## 致謝與靈感來源（Acknowledgements & Upstream Inspirations）

- [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw)（Apache-2.0）— 啟發本技能的多構圖探索步驟、CS Figure 1 語意層次、Banded 主表格規範，以及 PDF 欄位與 Type 3 字體出廠檢查。
- [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers)（CC BY-NC 4.0）— 啟發頂會高對比多子圖統計視覺設計（Pareto 前緣、多種子曲線、split-violin 與誤差疊點圖）。
- [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots)（MIT）— 啟發極簡科學期刊 Matplotlib 樣式表設計。
