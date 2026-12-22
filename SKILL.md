---
name: cns-bio-pilot
description: 生信分析全流程技能库（空间转录组、单细胞、bulk 组学 + 发表级绘图 + 论文/PPT/网页报告产出）。当用户要做生信分析、处理单细胞/空转/空间组学数据、画发表级图表、写论文/PPT/汇报、构建生物学故事时触发；即使任务只涉及其中一个环节（只画一张图、只做一次差异分析、只写一段 Methods）也应使用本技能。
compatibility: Python 3.11+ (conda envs: 'sc' omicverse 2.5.0 + scanpy/scvi-tools/cell2location/pertpy; 'st' squidpy + decoupler 2.2; 'regvelo' scvelo; 'celloracle'); R 4.5.3 in 'scop_env' (Seurat 6.0.1, scop 0.9.2). Versions live in compat.yaml.
license: GPL-3.0
metadata:
  version: "25.0"
  author: Lyao-lab
---

# CNS Bio-Pilot — Router

读这个文件 → 选**一个**子 skill → 读它的 SKILL.md → 执行。一次只加载一个。护栏对所有子 skill 生效，子 skill 不再重复；规则细则、真实翻车证据与派发契约都在 `references/rules.md`。

## Route

按关键词命中。多行命中时的裁决：**意图优先**（分析诉求优先于顺带提到的绘图词；已产出的图要美化、拼图归 `figure-production`）；**专属分析词优先于泛绘图词**（"画 KM 曲线"归 bulk，"画 figure"归 `figure-production`）；**平台优先**（高分空转平台命中一律 `multiomics`，其流程内已覆盖 binning 后的聚类与 domain）。

| 用户说 / 要做 | 子 skill | 引擎与边界 |
|---|---|---|
| 单细胞 QC / 聚类 / 注释 / 整合 / umap / tsne | `single-cell/omicverse-pipeline` §1–5 | scanpy 为主，ov 封装确有价值时才用；UMAP 仅作拼图素材归 `figure-production` |
| 差异基因 / DE / marker / 筛选 | `single-cell/omicverse-pipeline` §8.5 | DE 已算好、只求发表级美化 → `figure-production` |
| 拟时序 / pseudotime / trajectory / monocle | `single-cell/omicverse-pipeline` §7 | velocity / fate 推断 → `rna-velocity` |
| 细胞通讯 / CCC / CellChat / LR / ligand | `single-cell/omicverse-pipeline` §9 | |
| 细胞比例 / 组成 / 丰度 / Milo / scCODA / propeller | `single-cell/omicverse-pipeline` §9c | 显式点名 scop 的 RunMilo → `scop` |
| CNV / inferCNV / copykat | `single-cell/omicverse-pipeline` | |
| 转录因子 / regulon / SCENIC / GRN | `single-cell/omicverse-pipeline` | 模板 `references/analysis/templates/sc_annotation.md` |
| R / Seurat / scop 全流程 | `single-cell/scop` | 显式要 R 就走 scop，不绕 Python |
| RNA velocity / fate / 速度 | `single-cell/rna-velocity` | |
| 扰动 / Perturb-seq / 虚拟细胞 / in silico 预测 / 药物响应 | `single-cell/perturbation` | 预测是诉求主体时本行优先，被扰动的靶点只是对象 |
| 研究设计 / 课题规划 / study design / sample size | `single-cell/research-planner` | 零代码，只出计划 |
| 常规平台空转全流程（Visium / Xenium / CosMx） | `spatial/omicverse-spatial` | |
| 空间 domain / niche / 区域 / STAGATE / CAST（常规平台） | `spatial/omicverse-spatial` | Stereo-seq、Visium HD 上的 domain 归 `multiomics` |
| 共定位 / 邻域富集 / SVG / Moran / Ripley / centrality / 空间统计 | `spatial/omicverse-spatial` | 模板 `references/analysis/templates/spatial.md` 统计段 |
| 高分空转 / Visium HD / Stereo-seq / MERFISH / Slide-seq（分割、binning） | `spatial/multiomics` | squidpy + spatialdata |
| 去卷积 / cell2location / RCTD / Tangram / SPOTlight / 把注释映射到切片 | `spatial/deconvolution` | 估计组成；共定位、邻域是空间统计，不归这里 |
| 蛋白组 / CODEX / IMC / MIBI | `spatial/proteomics` | scimap |
| bulk / 通路 / enrichment / 富集 / 生存 / KM / Kaplan | `general-bio/omicverse-bulk` | 生存是分析线，不是纯绘图 |
| 画图 / figure / panel / 拼图 / 已算好结果的图（火山美化、TCR 克隆、轴梯度曲线、多实体统计量） | `visualization/figure-production` | cns_style；图型查 `references/figure_guide.md` §0 |
| 机制图 / 流程图 / schematic / 图形摘要 | `visualization/scientific-schematics` | 无数据的图，≠ 数据图 |
| PPT / 汇报 / slides / 答辩 / 组会 | `presentation/scientific-slides` | 多页交付 ≠ 单图绘制 |
| 网页报告 / HTML / 在线分享 | `presentation/web-report` | |
| 论文 / manuscript / Methods / 写作 | `presentation/manuscript-writing` | |
| 主图顺序 / 图怎么组织 | `references/figure_guide.md` §6 | 知识查询 |
| 方法选型 / 要不要破例 / 稳健性加固 / 深审查 / 空转选型与基准 / 多样本空间统计 / 3D 重建 | grep `references/route_index.md` | 知识查询型全族的唯一入口 |

> **无命中兜底**：都不命中（ATAC-seq / ChIP / 流式 / 宏基因组等本库未覆盖的组学）→ 不加载任何子 skill，仅以 `references/rules.md` + 用户指令直接执行，台账注明「无子 skill 覆盖」。复合任务（分析 + 绘图 + 交付）走串行链：分析 skill → 批次复盘 → `figure-production` → 交付 skill，逐段交接。

## Environments

用绝对路径调用解释器（不要 `conda activate`，避免污染 base）。版本事实以 `compat.yaml` 为唯一来源。

| Env | 里有什么 | 调用 |
|---|---|---|
| `sc` | omicverse 2.5.0、scanpy 1.11.5、scvi-tools 1.4.2、cell2location 0.1.5、tangram 1.0.4、LIANA、pertpy 1.0.3、squidpy 1.8.2、pyscenic 0.12.1、cns_style 绘图包 | `~/miniforge3/envs/sc/bin/python` |
| `st` | squidpy 1.8.2、decoupler 2.2.0、anndata 0.12.19（sc 里没有 decoupler） | `~/miniforge3/envs/st/bin/python` |
| `regvelo` | scvelo 0.3.4（sc 里没有 scvelo） | `~/miniforge3/envs/regvelo/bin/python` |
| `celloracle` | CellOracle 0.20.0 | `~/miniforge3/envs/celloracle/bin/python` |
| `scop_env` | R 4.5.3、Seurat 6.0.1、scop 0.9.2（= 上游 main @ d2245272）、miloR、edgeR、CellChat、NicheNet | `~/miniforge3/envs/scop_env/bin/Rscript` |
| `wgcna_env` | R 4.5.2：WGCNA 1.74、hdWGCNA 0.4.12、Mfuzz 2.62.0（Seurat 5.5.1 作容器） | `~/miniforge3/envs/wgcna_env/bin/Rscript` |
| `state` (uv tool) | Arc State 扰动预测 CLI（独立环境，GPU） | `uv tool install arc-state` |

启动任何重计算前先限线程（`OPENBLAS/OMP/MKL/NUMEXPR/NUMBA_NUM_THREADS`，原因与数值见 `references/pitfalls.md`）。装包或升级后：`python scripts/api_check.py --diff` + `--kwargs`（omicverse/pertpy：版本差异、实参对签名）与 `Rscript scripts/scop_api_check.R --strict`（scop，含形参名）。

## Guards（违反 = 结果错；证据、细则与机检见 `references/rules.md`）

方法选择——哪种聚类、哪个通讯工具、图怎么排、分几批跑——**不是护栏**，是判断：查决策表，命中即用，不中就按数据推理，偏离写理由。优先级：用户指令 > 数据证据 > 护栏。

### 证据的单位

- **统计单位是生物学样本（供体/切片），不是细胞或 bin。** 单细胞 DE 走 pseudobulk；相关、差异丰度、扰动评分同理——细胞级检验的 n 是假的（per-cell ρ=−0.126，P<1e-3；供体级 −0.27，n.s.）。机检：`scripts/postcheck.py`。
- **每个产物写明 N（供体/细胞/切片分开数），join、filter、取交集后核对样本集合。** 静默丢供体是最常见的假象来源（15 供体的热图只剩 8 个）。
- **空间每阶段单切片 = 描述性（n=1），bin 之间不独立。** 区间用空间块 bootstrap，比较用供体级置换；n=1 上的参数网格报全部设置的规格曲线，不挑好看的（同一张切片 vCM-2 比例随设置 1.7%→71%）。
- **共享协变量（孕周/批次/测序深度）先校正**再解释共变（ρ=0.51 校正后≈0；depth-matched 后 97% 的差异消失），并配负对照伙伴。
- **查循环性，零模型要匹配。** 响应集不含配体；协变量不含被检状态；按 X 选的 signature 不在 X 上打分；小基因集用表达×检出匹配的随机集（全基因组零模型把 P 从 0.201 吹到 0.001）。
- **几何锚点、掩膜、「区域」先过验证门。** 在原生坐标 + 正交影像上确认掩膜盖住目标解剖（「瓣膜」放大图实为心房壁，3 次撤回）；坐标系统一，分析与作图用同一个声明过的显示坐标系，改约定先问用户（一次错系让 19w/24w 左右上下全错）。

### 数字是真的

- **每个数字、数据集、accession 有来源**，缺失标 `[AUTHOR TO SPECIFY]`。图注、备注、正文里的数字在构建时从依据表读（`analysis/tables/fig_tables/`），不从记忆或旧 deck 转抄。机检：postcheck、`references/deep_review_protocol.md`。
- **展示的量 = 检验的量**；为展示做的变换在图注说明（热图画靶基因均值而检验用 AUCell 活性）。
- **多重校正族 = 实际检验的全部假设数，开跑前写明**；校正后仍显著才叫「显著」；头条关联过负对照。机检：postcheck。

### 可复现、已验证

- **counts 层在 QC 前留存；批次校正后的嵌入只用于聚类/可视化/差异丰度，不做 DE。** 上游一变（重注释、重聚类、换掩膜、换定义）下游全链重算；先复用项目已有产物，命中就不重算。机检：postcheck。
- **易变 API 先验签名；用别人的包先读封装层和构造函数默认值**（cell2location `N_cells_per_location` 默认 1 而先验是 8；LIANA `magnitude_rank` 越小越强）。已知坑位：`references/pitfalls.md`。
- **结果可复现**：种子、`PYTHONHASHSEED=0`、线程上限；「0 差异」只证明你重跑的那部分。
- **每类交付物交付前过机检，FAIL 先修**：DE/去卷积/通讯/组成 → `scripts/postcheck.py`；PPT → `skills/presentation/scientific-slides/scripts/qa_deck.py` + `skills/presentation/scientific-slides/scripts/validate_presentation.py` + `scripts/edge_sweep.py`；大 fig → `scripts/deck_gate.py`；台账 → notebook 含各步 code cell。

### 措辞

- **关联 ≠ 因果。** 通讯、轨迹、niche、反卷积都是推断：写 "associated with"，不写 "regulates / drives"；结论分级带来源标签；novelty 要 PubMed 零命中。给用户看的文字用生物学语言，不夹内部代号。机检：postcheck。

## 节奏与台账（随任务规模缩放）

- **每步之后看结果**：QC 分布、marker 是否只在该在的地方、DEG 里有没有 housekeeping、通讯方向对不对——对了再走下一步。
- **每个分析批次结束**，把「看到了什么 + 下一步的决策点」交给研究者再继续；开工即建假设台账。用户明确说「跑完别停」时可以连跑，但交付前做一次完整复盘，并把授权记进日志。
- **一个任务一个 notebook，一图一 cell，只依赖 setup cell；deck 从面板文件拼装**（改一张图 = 跑一个 cell）。没有 Jupyter 内核时每步跑完立刻 `python scripts/nb_log.py <nb> -t "步骤" -c step.py -o step.log` 落账（R 加 `--kernel r`）。关键步骤存 checkpoint。
- **故事收敛后至少交付一个成品**：PPT（`presentation/scientific-slides`）或 HTML 报告（`presentation/web-report`），带真实图、结论分级、方法与版本信息。

## 派发子任务

子 agent 看不到本会话，没写进 spec 的规则对它不存在。spec 写清五要素：目标 / 冻结输入（以此为准，不重算上游）/ 产物清单 / 验收门与 FAIL 处置 / 禁止动作。规则一行带过去：「读 `references/rules.md`」并点名 2–3 条与本任务最相关的护栏；绘图任务再加 `references/figure_guide.md`，大 fig/PPT 组合体加 `references/bigfig_deck_playbook.md`。可选检查失败不杀已完成的运行；主 agent 验收看产物不看汇报。

## Key Files（按需取用）

| 需要 | 看哪里 |
|---|---|
| 全部规则、证据、派发契约 | `references/rules.md` |
| 已知坑位、隐藏默认值、线程与 GPU | `references/pitfalls.md` |
| 分析决策与流程 | `references/analysis/decision_guide.md`（问题→方法）、`references/analysis/analysis_flow.md`（结果→下一步） |
| 分析代码模板 | `references/analysis/templates/`（setup / sc_basic / sc_annotation / sc_downstream / spatial / bulk / sc_perturbation_state）与索引 `references/analysis_reference.md` |
| 绘图 | `references/figure_guide.md`（选图 + 版面 + 用户偏好）、`references/tool_registry.md`（plot_* 与辅助函数用法）、`scripts/cns_style/` |
| 统计、稳健性与审查 | `references/analysis/stats_convention.md`、`references/analysis/robustness_recipes.md`、`references/deep_review_protocol.md`、`references/presentation_conventions.md` |
| 空转选型与前沿 | `references/spatial_frontiers_2026.md` |
| 大 fig / deck 流水线 | `references/bigfig_deck_playbook.md` |
| 知识查询型全表 | `references/route_index.md`（grep 关键词） |
| 机检脚本 | `scripts/postcheck.py`、`scripts/data_sanity.py`、`scripts/nb_log.py`、`scripts/api_check.py`、`scripts/scop_api_check.R`、`scripts/edge_sweep.py`、`scripts/deck_gate.py` |
| 维护 skill 本身 | `evals/check_all.py`（改任何文件后跑：lint + consistency + freshness）、`references/pitfall_inbox.md`（踩坑一行回流）、`SKILL_CARD.md` / `BENCHMARK.md` |
