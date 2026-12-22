---
name: omicverse-pipeline
description: 单细胞全流程（ambient 去除→QC→doublet→降维聚类→注释→批次校正→通讯→轨迹）+ 多组学整合（MOFA+/GLUE/CITE-seq/代谢/SIMBA/CEFCON）基于 OmicVerse V2 统一 API，无需在 scanpy/Seurat/scVI/CellTypist 间切换。一个 import omicverse as ov 覆盖 90% 常规分析。当用户要做单细胞、scRNA、多组学、CITE-seq、scRNA+ATAC、代谢、MOFA、GLUE 时触发。
---

## When NOT to use this skill
- cell2location spatial deconvolution → use `spatial/deconvolution` (handled by `ov.space.Deconvolution`, but routed there for the full deconvolution workflow + quality assessment)
- R/Seurat environment, or scop-wrapped tools → use `single-cell/scop`（scop 0.9.x 已包装 CytoTRACE/Palantir/CellChat/Monocle3/SCVELO/SCENIC+/Milo/RCTD/BANKSY/CellOracle/COMMOT 等；Giotto 包装已被上游移除）
- Standalone tools NOT wrapped by scop or omicverse (moscot / SpatialGlue / MENDER / BINARY / GraphST / Baysor) → install standalone packages directly（bin2cell/cellpose 在 `ov.space`；CellOracle/COMMOT 在 scop ≥0.9.1 dev）
- Predict unmeasured perturbations (unseen gene/drug KO) → use `single-cell/perturbation`
- Downstream analysis of measured Perturb-seq (differential perturbation response, Mixscape) → use `single-cell/perturbation`

# OmicVerse Single-Cell Pipeline

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。

## 📋 Analysis Code Templates

All analysis code templates live in `references/analysis/templates/` (modular, always up-to-date with ov API):

| 分析阶段 | 子模块 | 内容 |
|---|---|---|
| QC/preprocess/降维/聚类/批次 | `references/analysis/templates/sc_basic.md` | ov.pp.preprocess 一步式（shiftlog\|pearson）→ scale → pca → neighbors → leiden/auto_resolution → batch_correction |
| 注释/DE/富集/丰度/SCENIC/CNV | `references/analysis/templates/sc_annotation.md` | Annotation 类 → Pseudobulk DE → 富集 → DCT → SCENIC/CNV/Augur/MetaCell |
| CCC/轨迹/Velocity | `references/analysis/templates/sc_downstream.md` | LIANA+/CellPhoneDB v5 → TrajInfer/PseudotimeFate → Velocity → AUCell |

**本文件只保留流程/决策指导；可执行代码一律以 references/analysis/templates/ 子模块为权威。**

RNA velocity lives in `single-cell/rna-velocity`; Perturb-seq in `single-cell/perturbation`.

`pip install omicverse`（2.4+ scanpy 成为可选依赖：`pip install "omicverse[scanpy]"`；本机 sc 环境是 omicverse 2.5.0 + scanpy 1.11.5，见 `compat.yaml`）。下面只写 ov 特有的调用与坑；标准 scanpy 操作不必绕道 ov。

## 0. Init

```python
import omicverse as ov
ov.plot_set()  # unified global plotting style (font/palette/dpi)
import scanpy as sc   # 标准操作直接用 scanpy；ov 只在它确有封装价值时用
import numpy as np, torch
np.random.seed(42); torch.manual_seed(42)   # provenance: fixed seed
# ov.pp steps mostly use numpy internally → covered; scVI needs seed=42 passed at train time
```

> **Provenance**: 在项目目录建 `analysis_log.md`（`references/rules.md` §3）。 After each major step (QC/cluster/annotation/DE/integration), append the key parameters and choices (thresholds, resolution, method, seed). This file is consumed by Phase R (decision records) and manuscript-writing (Methods parameters).

> **Dependency:** `ov.single.*` (find_markers, annotation, etc.) requires `ipywidgets`. If you hit `ModuleNotFoundError: No module named 'ipywidgets'`, run `pip install ipywidgets` first. Without a GPU, ov auto-falls back to CPU mode (works, but scVI/scGPT finetune is slow).

## 1. Load data (keep `layers['counts']`)

> 代码模板：references/analysis/templates/sc_basic.md「数据加载」节。

> Million-cell scale: `adata = ov.read('data.h5ad', storage='disk')` returns a disk-backed AnnDataOOM (~170× memory savings; `backend='rust'` is deprecated in 2.5.0).

> **Workflow order**: §1 load → **§1.5 ambient removal** (if FFPE/nuclei/high-background) → §2 QC → §3 preprocess. Ambient removal must come BEFORE QC — contaminated counts make mt%, doublet rate, and markers all misleading.

## 2. QC + doublet (two-step: diagnose first, then filter)

`ov.pp.qc` inlines mt/ribo fraction, cell/gene filtering, and doublet detection. **But mt% threshold is NOT a universal default** — it depends on tissue / platform / dissociation (liver hepatocytes legitimately hit 30%+; brain neurons die above 10%; sorted nuclei should be near 0%). **Never copy-paste a threshold — diagnose first, then choose.**

### Step 2a — Diagnose BEFORE filtering (mandatory)

> 代码模板：references/analysis/templates/sc_basic.md「QC + doublet」节（Step 2a 诊断块）。

> **Look at the plot, then decide.** The threshold comes from YOUR data's distribution + tissue biology, not a hardcoded number. See the tissue reference table below (§QC principles) for typical ranges — but verify against your actual violin/scatter.

### Step 2b — Filter with the threshold you chose from the diagnostic

> 代码模板：references/analysis/templates/sc_basic.md「QC + doublet」节（Step 2b 过滤块）。

> **⚠️ Do NOT pass `mt_thresh=20` — that parameter does NOT exist on `ov.pp.qc`** (it is silently swallowed by `**kwargs` and ignored). The correct API is `tresh={'mito_perc': <frac>, ...}` (seurat mode) or `mode='mads', nmads=5` (auto-threshold from the distribution, 5 median-absolute-deviations — good when you don't want to hand-pick).
>
> **⚠️ Never copy-paste a mito threshold.** 20% is wrong for liver (too strict — kills real hepatocytes), wrong for brain (too loose — keeps dying neurons), wrong for nuclei (any mt% = contamination). The only honest workflow is: plot → find knee → check tissue table → document your choice (or use `mode='mads'`).

Decision: `scdblfinder` default (Python port of R scDblFinder via `pyscdblfinder`, xgboost on kNN+cxds features — [Germain et al. 2021 F1000](https://f1000research.com/articles/10-979), matches Seurat's DoubletFinder accuracy without the R roundtrip). `scrublet` is the legacy pure-Python fallback (faster but slightly lower recall); `doubletfinder` requires R. `sccomposite` (scvi-tools, Bayesian) is the heavy alternative.

## 1.5 Ambient RNA removal (run BEFORE §2 QC)

Ambient ("soup") RNA = cell-free mRNA from lysed cells that contaminates every droplet. Left uncorrected it inflates marker genes in cell types that never expressed them and biases DE, annotation, and trajectory inference. **For FFPE, nuclei, and any run with visible background, ambient removal is NOT optional** — skipping it is a silent landmine.

**Canonical entry** (6-backend dispatcher; verified version in `compat.yaml`):
> 代码模板：references/analysis/templates/sc_basic.md「Ambient RNA removal」节。

> **Full backend decision table + run options + diagnostics** (`contamination_report` / `plot_contamination` / `ambient_negative_marker_check` / `count_integrity_check`) + when NOT to run: see `references/ambient_removal.md`.
>
> **Ordering discipline (non-negotiable)**: ambient removal runs BEFORE §2 QC. Contaminated counts make mt%, doublet rate, and markers all misleading. After removal, **re-store `layers['counts']` from corrected `.X`** so downstream DE/velocity use cleaned counts.

### QC principles（审稿人会追问的部分）

**逐样本 QC**：传 `batch_key='sample'`，QC 和 doublet 检测按样本跑再合并——合并后跑会产生跨样本假 doublet，也会掩盖单样本的质量漂移（Heumos et al. 2023；[Seurat discussion #6171](https://github.com/satijalab/seurat/discussions/6171)）。

**阈值没有通用值**，取决于组织/平台/解离方式：

| Tissue / sample type | mt% typical | n_genes min | Notes |
|---|---|---|---|
| Brain / neuron | 5–10 | ≥500 | low mt; dead neurons lose fast |
| Liver / hepatocyte | 15–30 (even 50 acceptable) | ≥1000 | hepatocytes are mitochondria-rich — strict mt% **kills real cells** |
| Heart / cardiomyocyte | 15–25 | ≥800 | similar — high metabolic tissue |
| Cultured cell line | ≤10–15 | ≥500 | should be clean; high mt = dying |
| Sorted nuclei (snRNA) | mito gene count near 0 | ≥400 | high mt% in nuclei = cell contamination — flag, don't just raise cutoff |
| FFPE | variable, often higher background | ≥300 | CellBender first (ambient dominates) |
| PBMC | 5–15 | ≥300 | 10x default-ish |

- **过滤松紧都会塑形结论**：太严会系统性删掉代谢活跃的真实细胞（留下的"干净"细胞不代表整体）；太松则把濒死细胞、doublet、环境 RNA 留成假簇和假 DE。报告阈值、给出每样本过滤前后细胞数、做 ±1 档敏感性检查。
- **doublet 率**：10x 上样约每 1000 个细胞 1%；>15% 要么上样有问题，要么工具误报（cycling 细胞会被当成 doublet，查细胞周期）。
- **QC 后审计**：报告每样本过滤前后细胞数；某样本掉了 >60% 必须查（批次、解离失败、建库）。

> 参考：Heumos et al. 2023 *Nat Rev Genet* 24:550（sc-best-practices QC 章）；Luecken & Theis 2019 *Mol Syst Biol*；[10x Genomics QC considerations](https://www.10xgenomics.com/analysis-guides/common-considerations-for-quality-control-filters-for-single-cell-rna-seq-data)。

## 2.5 Metadata EDA (mandatory — this is where "batch-condition separability" gets executed)

Before preprocessing, check the **design**, not just the cells:

> 代码模板：references/analysis/templates/sc_basic.md「元数据 EDA」节。

> **Why here, not later**: metadata problems (confounded design, outlier samples) are design problems — they must be caught before they propagate into integration, DE, and CCC. Running this check after batch correction is too late.

## 3. Preprocess (normalize + HVG + scale)

> 代码模板：references/analysis/templates/sc_basic.md「预处理」节。

Decision: shiftlog for routine plots; pearson residuals more stable against mt/cell-cycle contamination but slightly worse DE interpretability.

## 4. Dim reduction + neighbors + UMAP/TSNE

> 代码模板：references/analysis/templates/sc_basic.md「降维 + UMAP」节。

## 5. Clustering (auto resolution)

> 代码模板：references/analysis/templates/sc_basic.md「聚类」节。

> `ov.pp.leiden` 的 `resolution` 必须是数值（传 `'auto'` 报错）；自动选分辨率用 `ov.single.auto_resolution`。**Cluster stability is part of the evidence** (meta-methodology ④). For clusters that anchor key conclusions:
> - Bootstrap / sub-sampling stability (re-cluster on 80% subsamples × 10 runs, Jaccard similarity per cluster; >0.7 = stable)
> - Resolution sensitivity (does the main conclusion hold at resolution ±1 step?)
> - Optional statistical significance of clusters: `scSHC` (Python/R) tests cluster separation rigorously
> Reporting a single clustering at a single resolution without stability check = hidden fork-in-the-path.

### Step 5b — 候选分辨率比较

聚类分辨率是主观选择。跑 2–3 个候选（如 0.3 / 0.6 / 1.0）：锚定结论的那个群体是否在三个分辨率下都单独成簇、marker 是否一致；选它最稳定的那个（子采样重聚类 Jaccard > 0.7），并把选择理由记进 `analysis_log.md`（"选 0.6：目标群体稳定，0.3 把它并进 X，1.0 过碎"）。

## 6. Cell cycle scoring

> 代码模板：references/analysis/templates/sc_basic.md「细胞周期」节。

## 7. Batch correction / integration

> 代码模板：references/analysis/templates/sc_basic.md「批次校正」节。

Decision: Harmony for shallow batch / fast iteration; scVI for complex batch and CNS main figures (original scvi-tools is now merged in, params pass through).

> **Integration diagnostics are mandatory** (meta-methodology ④). Correction without diagnosis = blind trust. After any integration, report **both**:
> - **Batch mixing**: iLISI / kBET / ASW_batch — higher = better batch mixing
> - **Bio conservation**: cLISI / ASW_celltype / iso-label F1 — higher = better biological signal retention
> - **Over-correction signal**: bio conservation drops sharply → downgrade method (scVI → Harmony → or no integration if batch is small)
>
> Install: `pip install scib-metrics` (Luecken et al. 2022 Nat Methods), then:
> 代码模板：templates/sc_basic.md「批次校正」节末尾的整合诊断块。
> A corrected embedding with great batch mixing but poor bio conservation has **erased real biology** — your DE / trajectory / annotation downstream will be silently wrong.

> **Time-series / spatial alignment** (multi-timepoint development, spatial OT registration): Harmony/scVI are not optimal — **moscot** (optimal transport, Nature 2024) is SOTA here. But moscot **is not installed in the sc env and not wrapped by omicverse**. If needed: `pip install moscot`, then call native per [moscot.readthedocs.io](https://moscot.readthedocs.io/); output feeds CellRank's RealTimeKernel. Routine batch correction does NOT need moscot.

## 8. Markers + annotation

> 代码模板：references/analysis/templates/sc_annotation.md「Marker + 注释」节。

基础模型不是默认选项：scGPT / Geneformer / scFoundation / UCE 在注释和扰动预测上并不稳赢简单基线（Ahlmann-Eltze et al. Nat Methods 2025：5 个 FM 的扰动预测全输给线性基线；Kedzierska、Wu et al. Genome Biol 2025：零样本注释脆弱）。任何 FM 都先和 CellTypist / SingleR / scVI+logistic 比一场，明显赢了才用；`ov.fm` 不存在，FM 当独立包用。

### 注释原则

标签是假说。参考集必须匹配组织、物种、疾病状态和分辨率，不匹配就只注到谱系；先谱系后亚型，不要一步到 30 个亚型；关键类型至少两种方法交叉，**分歧率就是不确定度**，照实报；自动注释后用 canonical marker 核对；没 marker 或两法分歧的簇标 Unknown；比例类结论要报告所用注释方法并做方法敏感性检查（POP 项目：换注释方法后主力细胞 60.6% → 66.0%）。

```python
ov.pl.dotplot(adata, var_names={'T cell': ['CD3D', 'CD3E', 'CD2'], 'B cell': ['CD79A', 'MS4A1'],
                                'Macro': ['LYZ', 'CD68', 'AIF1'], 'Fibro': ['DCN', 'COL1A1'],
                                'Endo': ['VWF', 'PECAM1'], 'SMC': ['ACTA2', 'MYH11', 'TAGLN']},
              groupby='celltypist')
```

参考：Huang et al. 2021（10 法基准）、Fu et al. 2024（18 法基准）、[sc-best-practices 注释章](https://www.sc-best-practices.org/cellular_structure/annotation.html)。

## 8.5 Pseudobulk DE

> 统计单位是供体：pseudobulk DE（禁止 per-cell Wilcoxon 当 DE 报告）。可执行代码见模板层。

> 代码模板：references/analysis/templates/sc_annotation.md「Pseudobulk DE」节。

> **Postcheck**: DE 完成后必须跑 `python scripts/postcheck.py` —— 检查 DE 列名一致性、housekeeping 基因异常富集、logFC 量级、per-cell vs pseudobulk 误用。FAIL 必须解决才能进下游。

**关键判据**：
- 必须有 ≥3 biological replicates per condition（否则 DESeq2 无法估计离散度）
- `layer='counts'`（不是 normalized）——DESeq2 内部做 size factor 标准化
- 结果按 celltype 分开报告（不是全细胞混一起）
- 报告时写："Pseudobulk DE (DESeq2, n=X biological replicates per group, padj<0.05 & |log2FC|>1)"

## 9. Downstream: communication / trajectory

> 代码模板：references/analysis/templates/sc_downstream.md「细胞通讯（CCC）」与「轨迹」节。

> **Postcheck**: CCC 完成后跑 `python scripts/postcheck.py` —— 检查单方法依赖、ligand-receptor 方向、background expression。

> **Trajectory choice:**
> - **CellRank 2** (Nat Methods 2024) is the default for **continuous fate mapping** (velocity / pseudotime / metabolic-labeling kernels unified). Velocity-driven trajectory → `single-cell/rna-velocity` (incl. `cellrank_fate`).
> - **LEMUR** (Ahlmann-Eltze & Huber, Nat Genet 2025, [s41588-024-01996-0](https://www.nature.com/articles/s41588-024-01996-0)) — cluster-free multi-condition DE on a Grassmann manifold; same lab as the linear-baseline paper; new paradigm for "does condition X shift cells along trajectory Y" without pre-clustering.
> - Standalone Monocle3/Slingshot/Palantir: legacy/teaching fallback, not first choice.
> - Diffusion map / DPT: obsolete, only as pseudotime input to CellRank.

### Discipline for §9 outputs (non-negotiable writing rules)

- **CCC results are hypotheses, not mechanism**: mRNA co-expression of ligand–receptor ≠ protein activity ≠ pathway activation. When writing about CCC outputs, use **"associated with" / "enriched for"**, never **"regulates" / "activates" / "drives"** without orthogonal protein/functional evidence. (Meta-methodology principle ①③; enforced in `scripts/postcheck.py` L2 check.)
- **Pseudotime is ordering, not time**: `latent_time` / `dpt_pseudotime` / `monocle3_pseudotime` are relative ordering along the learned graph — they do **not** measure real duration, rate, or physical time. Never write "cells transition at rate V" or "the process takes T hours" from pseudotime alone. Real time requires metabolic labeling (4sU/SLAM-seq) or pulse-chase data. (See `single-cell/rna-velocity` benchmark caveats.)

## 9b. Multi-omics integration (ov.single.* — all wrapped, no separate package needed)

Verified available in omicverse (`sc` env; version in `compat.yaml`). Pick by which modalities you have.

### Method selection by modality combination

| You have... | First choice | Notes |
|---|---|---|
| **scRNA + scATAC** (paired Multiome) | `ov.single.GLUE_pair` (regulatory) + SCENIC+ (`single-cell/perturbation` Route B) | GLUE for cross-modality GRN; SCENIC+ for enhancer-level eRegulons |
| **scRNA + protein (CITE-seq)** | `ov.single.Annotation` (multimodal) + totalVI via `lazy_step_scvi` | WNN: Seurat-native `FindMultiModalNeighbors`（scop 也有 `WNN_integrate`） |
| **scRNA + ATAC + protein (≥3 modalities)** | `ov.single.pyMOFA` (joint factor model) | MOFA+ gives shared + modality-specific factors |
| **scRNA + metabolomics** | `ov.single.Metabolism` + `ov.single.MetaboliteCCC` | Metabolic flux + metabolite-based CCC |
| **Bulk RNA + miRNA + methylation (TCGA-style)** | `ov.bulk.pyTCGA` + `ov.bulk.enrichment_multi_concat` | Pan-cancer multi-omics |
| **Multi-omics embedding (any modalities, exploratory)** | `ov.single.pySIMBA` | Joint gene/region/cell embedding; new, use for integration visualization |
| **Causal GRN (any)** | `ov.single.pyCEFCON` | Causal network inference (complements SCENIC+ correlation GRN) |

> **Full per-modality API code** (MOFA+ / GLUE / SIMBA / CITE-seq / Metabolism / CEFCON / TCGA bulk multi-omics) + MuData notes: see `references/multiomics_integration.md`.

> **Spatial multi-omics** (Stereo-seq/Visium HD with multiple modalities) → `spatial/multiomics` (cellpose + SpatialData), not this section.

## 9c. Differential abundance / cell-type composition (ov.single.DCT wrapper + standalone alternatives)

> omicverse's `ov.pl.cellproportion` / `ov.pl.bardotplot` are **visualization only**. For compositional-aware statistical testing, `ov.single.DCT` now wraps sccoda/milopy/milo (see `references/analysis/templates/sc_annotation.md`「细胞比例/差异丰度」节); standalone Milo/scCODA/propeller remain alternatives. Do NOT apply plain chi-square / Fisher / t-test to cell-type proportions — they violate the compositional constraint (sum to 1) and inflate false positives.

| Method | Language | When to use | Install |
|---|---|---|---|
| **Milo** (`miloR`) | R | Neighborhood-level DA — does not depend on annotation labels; handles continuous shifts | `install.packages("miloR")` |
| **scCODA** | Python/R | Bayesian compositional analysis; requires a reference cell type | `pip install scCODA` |
| **propeller** | R | Cell-type proportion test with sample-level replicate (limma-backed) | `propeller` (GitHub) |

> R 用户可用 scop 的 `RunMilo`/`RunscCODA`/`RunPropeller`（见 `single-cell/scop`；`sample.by` 必须是生物学样本列）。

> R-side `scop::RunProportionTest` is a basic proportion test — use it only for quick looks, not publication. For CNS-grade composition claims, **always** use Milo / scCODA / propeller. (Meta-methodology principle ③ — "who is my N"; enforced in `scripts/postcheck.py` C1 check.)

> **Postcheck**: Composition analysis 完成后跑 `python scripts/postcheck.py` —— 检查 compositional 方法误用（chi-square/Fisher）、sample-level replicate 缺失。

## 10. Visualization (see visualization/figure-production)

> 绘图：`references/tool_registry.md`（plot_umap / plot_dotplot / plot_violin 统一入口）。

## Prerequisites (where inputs come from)

- **Raw single-cell data** (10x MatrixMarket / h5ad / loom) → `ov.read()`
- **Sample metadata** (`obs['sample']`, `obs['batch']`, `obs['condition']`) — required for pseudobulk DE and batch correction
- For multi-sample studies: `batch_key` must be set before QC, otherwise doublet detection across samples explodes false positives

## Decision aid: when to leave this skill

| Need | Go to |
|---|---|
| RNA velocity | `single-cell/rna-velocity` |
| Perturb-seq / CRISPR | `single-cell/perturbation` |
| Predict unseen perturbations (in silico) | `single-cell/perturbation` (linear baseline mandatory) |
| R/Seurat pipeline, or scop-wrapped tools (CytoTRACE/Palantir/CellChat/Monocle3/SCVELO) | `single-cell/scop` |
| Bulk RNA-seq DE / enrichment | `general-bio/omicverse-bulk` |
| Study methodology design | `single-cell/research-planner` |
| Multi-panel figures / graphic summary | `visualization/*` |

## Key pitfalls

- `layers['counts']` MUST be saved **before** `ov.pp.qc`, otherwise DE/velocity have no raw counts. After ambient removal (§1.5), re-store it from the corrected `.X` (`adata.layers['counts'] = adata.X.copy()`) so downstream steps use cleaned counts.
- **Ambient removal order**: §1.5 must run BEFORE §2 QC. Contaminated counts make mt%, doublet rate, and markers misleading. SoupX/FastCAR run on raw counts directly; DecontX/scCDC need a throwaway clustering first (§2-§5 once → decontaminate → re-run §3-§5 on cleaned counts).
- **Assign the result of `ov.pp.qc`**: since omicverse 2.5.0 it RETURNS the filtered AnnData (2.3.1 subset in place). `ov.pp.qc(adata, ...)` without `adata =` removes nothing, yet the input gains `mito_perc` / `passing_*` columns and looks processed. **`tresh` not `mt_thresh`**: `ov.pp.qc` has NO `mt_thresh` parameter — passing it is silently swallowed by `**kwargs`. Use `tresh={'mito_perc': <frac>, ...}` (seurat mode) or `mode='mads', nmads=5` (auto).
- **Default doublet method is `scdblfinder`** (not scrublet) in omicverse — requires `pyscdblfinder` (auto-falls back to `scrublet` if missing). No need to specify unless you want a different method.
- After scVI integration, recompute every neighbors/umap/leiden on `use_rep='X_scVI'`.
- `ov.pp.leiden(resolution=0.6)` depends on an existing neighbors graph — make sure step 4 is done. `resolution='auto'` reports "must be real number, not str" — use a fixed value (0.4-1.0) or `ov.single.auto_resolution`.
- For multi-sample doublet detection always pass `batch_key`, otherwise cross-sample false doublets explode.
- **默认 C++ 后端**（`backend='cpp'` / `ov.settings.backend`，2.4+），要复现 2.3.x 的数值显式 `backend='python'`；磁盘回端 `ov.read(path, storage='disk')`，回内存 `ov.utils.to_memory(adata)`。

## Resources
- `references/ambient_removal.md` — 6-backend ambient RNA removal (soupx/fastcar/decontx/sccdc/cellbender/scar) + diagnostics + when NOT to run
- `references/multiomics_integration.md` — per-modality multi-omics API (MOFA+/GLUE/SIMBA/CITE-seq/Metabolism/CEFCON/TCGA bulk)
- Repo-level: `scripts/api_check.py` (repo root, post-install API self-check), `scripts/postcheck.py` (repo root, scientific-rigor auto-check), `references/rules.md` (repo root) and `references/pitfalls.md` (known traps)
