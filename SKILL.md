---
name: cns-bio-pilot
description: 生信分析全流程技能库（空间转录组、单细胞、bulk 组学 + 发表级绘图 + 论文/PPT/网页报告产出）。当用户要做生信分析、处理单细胞/空转/空间组学数据、画发表级图表、写论文/PPT/汇报、构建生物学故事时触发；即使任务只涉及其中一个环节（只画一张图、只做一次差异分析、只写一段 Methods）也应使用本技能。
compatibility: Python 3.11+ (conda envs: 'sc' omicverse 2.3.1 + scanpy/scvi-tools/cell2location/pertpy; 'st' squidpy + decoupler 2.2; 'regvelo' scvelo; 'celloracle'); R 4.5.3 in 'scop_env' (Seurat 5.5.1, scop 0.8.9 local — upstream 0.9.2). Versions live in compat.yaml.
license: GPL-3.0
metadata:
  version: "24.0"
  author: Lyao-lab
---

# CNS Bio-Pilot — Router

读这个文件 → 选**一个**子 skill → 读它的 SKILL.md → 执行。一次只加载一个子 skill。下面的护栏对所有子 skill 生效，子 skill 不再重复。

## Quick Route（关键词→子skill 索引，borrowed from Biomni prompt-retriever）

用户说短句时按关键词快速命中，无需扫全表。**三条裁决规则（关键词多行命中时按此定归属）**：① **意图优先**——分析诉求（找 DE/找亚群）优先于顺带提到的绘图词；已产出的图要"美化/拼图"时归 `figure-production`；② **专属分析词优先于泛绘图词**——"画 KM 曲线"归 `omicverse-bulk`（KM 是专属行），"画 figure"归 `figure-production`；③ **平台优先级**见表尾注（高分空转平台命中一律 multiomics）。
**行类型约定**：输出子 skill 的行是执行型；输出带 `ref:` 前缀指向 references/ 下文件的行是**知识查询型**（只读参考、无执行体）——出现第二个知识查询行时沿用此前缀。**本表到 50 行时按 single-cell / spatial / 可视化 / 产出四组重排，不再平铺追加。**

| 关键词 | 子skill |
|---|---|
| umap / tsne / 聚类 / 分群 / annotate / 注释 | `single-cell/omicverse-pipeline` §2-4（UMAP 仅作拼图素材时归 `figure-production`）|
| 拟时序 / pseudotime / trajectory / monocle | `omicverse-pipeline`（§7 轨迹；fate/velocity 推断归 `rna-velocity`）|
| 差异基因 / DE / volcano / marker / 筛选 | `omicverse-pipeline` §8.5（DE 已算好、只求发表级美化时归 `figure-production`）|
| 细胞比例 / 组成 / Milo / 丰度 / proportion | `omicverse-pipeline` §9c |
| 通讯 / CCC / CellChat / LR / ligand | `omicverse-pipeline` §9 |
| 空间 / Visium / 空转 / Xenium / spot / spatial | `spatial/omicverse-spatial` |
| 空间 domain / niche / 区域 / STAGATE / CAST | `spatial/omicverse-spatial` §domain |
| 共定位 / colocalization / 空间邻近 / 邻域富集 / nhood | `spatial/omicverse-spatial`（模板 `analysis/templates/spatial.md` 统计段：nhood_enrichment/co_occurrence）|
| 空间变异基因 / SVG / spatial variable / Moran | `spatial/omicverse-spatial`（同上 spatial.md 统计段：svg/spatial_autocorr/sepal）|
| 空间统计 / Ripley / centrality / 空间分布 | `spatial/omicverse-spatial`（同上 spatial.md 统计段：ripley/centrality_scores）|
| 去卷积 / cell2location / deconv / Tangram | `spatial/deconvolution`（Python 五法 + scop R 系 SPOTlight/CARD）|
| 高分空转 / Visium HD / Stereo-seq / MERFISH | `spatial/multiomics` |
| 蛋白组 / CODEX / IMC / MIBI | `spatial/proteomics` |
| 速度 / velocity / RNA velocity / fate | `single-cell/rna-velocity` |
| 扰动 / Perturb-seq / perturbation / State / 虚拟细胞 / virtual cell / 药物响应预测 | `single-cell/perturbation`（in silico 预测是诉求主体时本行优先，被扰动的靶点如 TF 只是对象）|
| R / Seurat / scop | `single-cell/scop` |
| bulk / 路径 / 通路 / enrichment / 富集 | `general-bio/omicverse-bulk` |
| CNV / inferCNV / copykat | `omicverse-pipeline` |
| 转录因子 / TF / regulon / SCENIC / GRN | `omicverse-pipeline`（模板 `analysis/templates/sc_annotation.md` SCENIC 段）|
| 生存分析 / survival / KM / Kaplan | `general-bio/omicverse-bulk`（ov.pl.kaplan_meier/survival）|
| 画图 / 绘图 / figure / panel / 拼图 | `visualization/figure-production` |
| 绘图特型（Sankey/CNV 热图/轴梯度 zonation/克隆扩增 TCR/雷达/统计量 dotplot） | `visualization/figure-production`（完整图型→入口速查：plotting_reference §0 + figure_guide §0.1）|
| **知识查询型全族**（主图顺序/护栏边界/并行编排/空转选型与 2026 基准/3D 重建/多样本空间统计/microniche/稳健性加固/深审查数字门/统计口径/踩坑 inbox/外部数据库） | `ref:references/route_index.md`（**grep 关键词即查**，命中行右端为目标文档；本行是唯一入口，不逐条展开）|
| 机制图 / 流程图 / schematic / 图形摘要 | `visualization/scientific-schematics` |
| PPT / 汇报 / 幻灯片 / slides / 答辩 | `presentation/scientific-slides` |
| 网页报告 / HTML / report / 在线分享 / web report | `presentation/web-report` |
| 论文 / manuscript / methods / 写作 | `presentation/manuscript-writing` |
| 研究设计 / 规划 / study design | `single-cell/research-planner` |

> **优先级**：平台关键词（高分空转 / Visium HD / Stereo-seq / MERFISH / Slide-seq）命中时一律走 `spatial/multiomics`，其流程内已覆盖 binning 后的聚类/domain 等分析；上表中的 domain / 共定位 / SVG / Ripley 等分析关键词仅对常规分辨率平台（Visium / Xenium）指向 `spatial/omicverse-spatial`。
> **无命中兜底（越界任务）**：Quick Route 与 Routing Table 均不命中（如 ATAC-seq/ChIP/flow cytometry/宏基因组等本库未覆盖的组学）→ **不加载任何子 skill**，仅以 §Guards + 用户指令直接执行，并在台账注明「无子 skill 覆盖」；不硬选近似子 skill。复合任务（一句话含分析+绘图+交付）走串行链：分析 skill → 批次复盘（D1）→ `figure-production` → 交付 skill（E6），逐段交接而非一次全派。

## Routing Table

| Task | Sub-skill | Engine |
|---|---|---|
| scRNA-seq full pipeline (QC→cluster→annotate→DE→CCC→trajectory) | `single-cell/omicverse-pipeline` | omicverse (Python) |
| R/Seurat pipeline or scop-wrapped tools (146 Run\* verbs in scop 0.9.2/dev) | `single-cell/scop` | scop (R) |
| RNA velocity / fate inference | `single-cell/rna-velocity` | omicverse + scvelo |
| Perturbation (measured Perturb-seq OR in silico prediction) | `single-cell/perturbation` | pertpy / CellOracle / scop / Arc State (arc-state CLI) |
| Study design / research planning (pre-analysis) | `single-cell/research-planner` | zero-code methodology |
| Spatial transcriptomics (Visium/Xenium/Stereo-seq; domains/SVG/CCC) | `spatial/omicverse-spatial` | omicverse ov.space |
| Spatial deconvolution (cell2location/RCTD/Tangram/SPOTlight/CARD) | `spatial/deconvolution` | omicverse / scop |
| High-res spatial (Visium HD/Slide-seq/MERFISH; segmentation/binning) | `spatial/multiomics` | squidpy + spatialdata |
| Spatial proteomics (CODEX/IMC/MIBI) | `spatial/proteomics` | scimap |
| Bulk RNA-seq / pathway / enrichment | `general-bio/omicverse-bulk` | omicverse ov.bulk |
| Cell-type proportion / differential abundance (Milo/scCODA/propeller) | `single-cell/omicverse-pipeline` §9c (or scop RunMilo/RunscCODA) | omicverse / scop |
| CNV inference / inferCNV / copykat | `single-cell/omicverse-pipeline` (or scop RunCNV) | omicverse / scop |
| **Figures** (iterative: design A → look → adjust B → ... → assemble) | `visualization/figure-production` | cns_style 包 + ov.pl |
| Schematics / mechanism diagrams / graphical abstract | `visualization/scientific-schematics` | matplotlib + networkx (纯代码模板) |
| **Manuscript writing** (Methods / Results / Figure Legends) | `presentation/manuscript-writing` | LLM |
| Slides (lab meeting / conference / defense) | `presentation/scientific-slides` | python-pptx / Beamer |
| **Web report** / HTML report / 在线分享结果 | `presentation/web-report` | Python 标准库（自包含 HTML）|

## Environments

用绝对路径调用解释器（不要 `conda activate`，避免污染 base）。版本事实以 `compat.yaml` 为唯一来源。

| Env | 里有什么 | 调用 |
|---|---|---|
| `sc` | omicverse 2.3.1、scanpy 1.11.5、scvi-tools 1.4.2、cell2location 0.1.5、tangram 1.0.4、LIANA、pertpy 1.0.3、squidpy 1.8.2、pyscenic 0.12.1、cns_style 绘图包 | `~/miniforge3/envs/sc/bin/python` |
| `st` | squidpy 1.8.2、decoupler 2.2.0、anndata 0.12.19（sc 里没有 decoupler） | `~/miniforge3/envs/st/bin/python` |
| `regvelo` | scvelo 0.3.4（sc 里没有 scvelo） | `~/miniforge3/envs/regvelo/bin/python` |
| `celloracle` | CellOracle 0.20.0 | `~/miniforge3/envs/celloracle/bin/python` |
| `scop_env` | R 4.5.3、Seurat 5.5.1、scop 0.8.9（上游 0.9.2）、miloR、edgeR、NicheNet | `~/miniforge3/envs/scop_env/bin/Rscript` |
| `wgcna_env` | R 4.5.2：WGCNA 1.74、hdWGCNA 0.4.12、Mfuzz 2.62.0（Seurat 5.5.1 作容器） | `~/miniforge3/envs/wgcna_env/bin/Rscript` |
| `state` (uv tool) | Arc State 扰动预测 CLI（独立环境，GPU） | `uv tool install arc-state` |

装包或升级后：`python scripts/api_check.py --diff`（omicverse/pertpy）与 `Rscript scripts/scop_api_check.R`（scop，含形参名）。

## Guards（护栏：违反 = 结果错。编号对应 `references/dispatch_cheatsheet.md`）

方法选择——哪种聚类、哪个通讯工具、图怎么排、分几批跑——**不是护栏**，是判断：查决策表，命中即用，不中就按数据推理，偏离时在日志里写理由。冲突与破例怎么处理见 `references/guards_vs_guides.md`。

### 证据的单位

- **[A2] 统计单位是生物学样本（供体/切片），不是细胞或 bin。** 单细胞 DE 走 pseudobulk；相关、差异丰度、扰动评分同理——细胞级检验的 n 是假的（实战：per-cell ρ=−0.126，P<1e-3；供体级 −0.27，n.s.）。机检：postcheck D4/C1。
- **[A19] 每个产物写明 N（供体/细胞/切片分开数），并在 join、filter、取交集之后核对样本集合。** 静默丢供体是最常见的假象来源（实战：15 供体的热图只剩 8 个；"每窗 3 供体"实为 3/2/4/1/5）。机检：自觉（建议 assert）+ `references/deep_review_protocol.md`。
- **[A13] 空间每阶段单切片 = 描述性（n=1），bin 之间不独立。** 不做组间推断；要区间用空间块 bootstrap，要比较用供体级置换（`references/analysis/robustness_recipes.md` R1/R2）。措辞按 `references/analysis/stats_convention.md` 三层口径。
- **[A14] 共享协变量（孕周/年龄/批次/测序深度）会制造相关。** 解释共变之前先做偏相关、分层或回归校正，并配一个"本不该有信号"的负对照伙伴（实战：ρ=0.51 校正后≈0，且残差与对照细胞类型共享）。
- **[A15] "区域"先验明身份。** 在原生坐标 + 正交影像（ssDNA/H&E/DAPI）上确认掩膜真的盖住目标解剖，再做任何区域统计；聚类、反卷积、阈值得到的掩膜不是解剖真值（实战："瓣膜"放大图实为心房壁，3 次撤回）。去卷积丰度 ≠ 细胞存在，稀疏信号要配 marker 共表达核对。

### 数字是真的

- **[A1] 每个数字/数据集/accession/API 有来源**，缺失标 `[AUTHOR TO SPECIFY]`。图注、备注、正文里的数字只从依据表读（一个 runner 产出一张表，全链引用），不从对话记忆或旧 deck 转抄。机检：postcheck F1、`references/deep_review_protocol.md` §1–2。
- **[A16] 展示的量 = 检验的量。** 面板画的是哪个指标、哪种聚合、多大的 N，检验就得是同一个；为了展示做的变换（z-score、归一）在图注里说明（实战：热图画靶基因均值而检验用 AUCell 活性；ρ=0.80/0.17 被错标成跨模态一致）。
- **[A17/A18] 多重校正族 = 实际检验的全部假设数，开跑前写明。** 校正后仍显著才叫"显著"；头条关联要过负对照（对照伙伴细胞、标签置换、对照 KO）——对照也"显著"就降级。机检：postcheck D1/D2。

### 可复现、已验证

- **[A3/A4/A5] counts 层在 QC 前留存；批次校正后的嵌入只用于聚类/可视化/差异丰度，不做 DE。** 上游一变（重注释、重聚类、换掩膜、换口径），下游全部重算，不沿用旧表旧图。机检：postcheck A1/D3。
- **[§0] 复用的边界：** 先查项目里已有的产物（h5ad、表、notebook、INDEX），命中就引用不重算——重跑会得到与归档答案不同的数字；加载主数据前跑 `scripts/data_sanity.py`（常数矩阵、错物种、元数据错配）。
- **[C1–C3] 易变 API 先验签名。** ov.*、pt.*、scop 包装层的参数名随版本变；首次调用前 `inspect.signature(func)` / `?fn`，升级后跑两个 api_check。被 `...` 或 `**kwargs` 吞掉的参数是静默错误。
- **[元规则①] 每类交付物交付前过对应机检，FAIL 先修。** DE/去卷积/通讯/组成 → `scripts/postcheck.py`；PPT → `skills/presentation/scientific-slides/scripts/qa_deck.py` + `validate_presentation.py` + `scripts/edge_sweep.py`；大 fig → `scripts/deck_gate.py`；代码台账 → notebook 里确有各步 code cell。

### 措辞

- **[A8] 关联 ≠ 因果。** 通讯、轨迹、niche、反卷积都是推断：写 "associated with"，不写 "regulates / drives"；结论按 `references/meta_methodology.md` §8c 四级标来源。给用户看的文字用生物学语言，不夹内部代号和黑话（"口径"、"在硅扰动"、面板编号）。机检：postcheck L1/L2。

## 节奏与台账（随任务规模缩放）

- **每步之后看结果**：QC 分布、marker 是否只在该在的地方、DEG 里有没有 housekeeping、通讯方向对不对——对了再走下一步。
- **每个分析批次结束**，把"看到了什么 + 下一步的决策点"交给研究者再继续。用户明确说"跑完别停"时可以连跑，但交付前做一次完整复盘，并把授权记进日志。
- **一个任务一个 notebook**（`~/code/<项目>/<日期>_<任务>/`），一步一个 cell。没有 Jupyter 内核时，每步跑完立刻 `python scripts/nb_log.py <nb> -t "步骤" -c step.py -o step.log` 落账（R 代码加 `--kernel r`）。探索性试跑也建议顺手登记——没落账的代码等于没跑。关键步骤存 checkpoint。
- **故事收敛后至少交付一个成品**：PPT（`presentation/scientific-slides`）或 HTML 报告（`presentation/web-report`），带真实图、结论分级、方法与版本信息。

## 派发子任务

子 agent 看不到本会话，没写进 spec 的规则对它不存在。每个子任务 spec 写清：(1) 目标与产物路径；(2) 冻结输入（以此为准，不重算上游）；(3) 验收机检与 FAIL 处置；(4) 规则——`读 references/dispatch_cheatsheet.md，执行【文首元规则 + §A + §C】`（绘图任务换 §B；大 fig/PPT 组合体读 `references/bigfig_deck_playbook.md`），并点名 2–3 条与本任务最相关的护栏。并行派发先读 `references/orchestration_playbook.md`。

## Key Files（按需取用；入口导航 = grep `references/route_index.md`）

| 需要 | 看哪里 |
|---|---|
| 分析决策与流程 | `references/analysis/decision_guide.md`（问题→方法）、`references/analysis/analysis_flow.md`（结果→下一步）、`references/analysis/paper_paradigms.md`（高分文章的分析主干） |
| 分析代码模板 | `references/analysis/templates/`（setup / sc_basic / sc_annotation / sc_downstream / spatial / bulk / sc_perturbation_state）与索引 `references/analysis_reference.md` |
| API 速查 | `references/omicverse_guide.md`、`skills/single-cell/scop/references/run_verbs_reference.md`、`compat.yaml` |
| 绘图 | `references/plotting_reference.md`（代码）、`references/figure_guide.md`（视觉规格 + 图型决策表）、`references/tool_registry.md`（cns_style plot_* 索引）、`scripts/cns_style/` |
| 故事与主图组织 | `references/story_builder.md`、`references/discovery_miner.md`、`references/figure_templates.md`、`references/domain_exemplars.md`、`references/presentation_conventions.md` |
| 稳健性与审查 | `references/analysis/robustness_recipes.md`、`references/deep_review_protocol.md`、`references/analysis/stats_convention.md` |
| 空转选型与前沿 | `references/spatial_frontiers_2026.md` |
| 派发与组合体 | `references/dispatch_cheatsheet.md`、`references/orchestration_playbook.md`、`references/bigfig_deck_playbook.md` |
| 机检脚本 | `scripts/postcheck.py`、`scripts/data_sanity.py`、`scripts/nb_log.py`、`scripts/api_check.py`、`scripts/scop_api_check.R`、`scripts/edge_sweep.py`、`scripts/deck_gate.py` |
| 维护 skill 本身 | `evals/check_all.py`（改任何文件后跑：lint + consistency + freshness）、`references/pitfall_inbox.md`（踩坑一行回流）、`SKILL_CARD.md` / `BENCHMARK.md` |
