---
name: scop
description: 用 scop R 包做单细胞/空转全流程（基于 Seurat；scop 0.9.2 + dev main，146 个 Run* 动词）——QC/整合/注释/差异表达/差异丰度/轨迹/通讯/velocity/GRN/扰动/ATAC/空间域/去卷积。当用户要用 R、Seurat、scop、R 单细胞、RunStandardWorkflow/RunIntegration/RunPCA/RunCellQC/RunDEtest/RunMilo/RunCellChat/RunSCVELO/RunCellOracle/RunCell2location 等时触发；用户说 "standard_scop" 也触发（旧名，见迁移表）。
---

> 规则：router `SKILL.md` §Guards 与 `references/dispatch_cheatsheet.md` 对本 skill 同样生效（统计单位是供体、单细胞 DE 走 pseudobulk、代码落 notebook 台账）。

## When NOT to use this skill

- Python/AnnData 为主的大规模分析 → `single-cell/omicverse-pipeline`（或直接用 scanpy/scvi-tools）
- moscot / STAGATE / SpatialGlue / MENDER / BINARY / GraphST / Baysor / bin2cell / cellpose / hdWGCNA → 这些 **scop 没有包装**，用独立包（见 `references/run_verbs_reference.md` 的 Capability gaps）
- 只想跑 miloR / NicheNet / hdWGCNA 这类单一 R 包 → 直接调原包，不必经过 scop

# scop — Single-Cell Omics Analysis Pipeline (R)

`scop`（[mengxu98/scop](https://github.com/mengxu98/scop)，GPL-3）把社区工具包装成统一的 `Run*` 动词，对象是 **Seurat**。

## 版本现状（2026-11-23 核查，详见 `compat.yaml`）

| | 版本 | 导出 | 说明 |
|---|---|---|---|
| 上游最新 | **0.9.2**（2026-10-28）+ dev main（2026-11-21） | 378 个函数 / **146 Run\*** | dev main 已支持 **Seurat 6** 空间输入（2026-11-13） |
| 本机 scop_env | **0.8.9** | 314 / 133 Run\* | Seurat 5.5.1；与上游 API 有破坏性差异 |

**本文档以上游最新 API 为准。** 本机还是 0.8.9 时：函数名不同的调用会报 `could not find function`；`scripts/scop_api_check.R` 会把新 API 标成 "needs upgrade"（WARN）而不是 FAIL。升级 scop_env 需要用户许可：

```r
# Seurat 6 目前只在 satijalab r-universe（CRAN 仍是 5.5.1）；scop 的 DESCRIPTION 不锁 Seurat 版本
install.packages("Seurat", repos = c("https://satijalab.r-universe.dev", "https://cloud.r-project.org"))
remotes::install_github("mengxu98/scop", upgrade = "never")   # 依赖 thisplot/thisutils 会一并装
```

## 先读：本机实测踩过的两个坑（fetal_heart，2026-08）

1. **`PrepareEnv()` 会直接改当前 conda 环境里的 Python 包**（当时自动装/降级了 numpy、anndata、scipy、pandas；上游 2026-11-04 修了 pandas pin 冲突，但"它会动环境"这一点没变）。只在独立的 scop_env 里用，不要在 sc 环境里调。
2. **`h5ad_to_srt()` 在大 h5ad（1.5 G）+ Python 3.14 reticulate 下失败。** 大对象的稳妥路径：Python 侧导出矩阵/元数据表 → R 侧构建；或只用 Seurat 当容器（如 hdWGCNA）。

## Installation

```r
if (!requireNamespace("remotes", quietly = TRUE)) install.packages("remotes")
remotes::install_github("mengxu98/scop", upgrade = "never")
# install_github 卡住时（本机曾挂 25 分钟）：curl 下载 zip → remotes::install_local()
scop::check_python()                 # reticulate + Python 环境
scop::PrepareEnv("celloracle")       # 需要某个 Python 工具时再装（见上一节坑 1）
scop::ListEnv(); scop::env_requirements()
```

Imports：`Seurat`、`SeuratObject`、`thisplot (>= 0.4.7)`、`thisutils (>= 0.5.3)`；`Signac`、`ComplexHeatmap`、`SingleCellExperiment` 等已降为 Suggests（用到对应功能时才需要）。

## 与 Python / AnnData 互转

```r
srt   <- adata_to_srt(adata)       # AnnData -> Seurat
adata <- srt_to_adata(srt)         # Seurat -> AnnData（velocity 的 spliced/unspliced 层会保留）
srt   <- h5ad_to_srt(path)         # 小文件可用；大文件见上文坑 2
loom  <- loom_to_srt(path)         # 纯 R（rhdf5），保留 spliced/unspliced
spe   <- srt_to_spe(srt); srt <- spe_to_srt(spe)
```

转换是元数据最容易丢的边界：转换前后核对 `colnames(srt@meta.data)` / `adata.obs` 列。

## 标准流程（一次调用）

```r
library(scop)
srt <- Seurat::Read10X("filtered_feature_bc_matrix/") |> Seurat::CreateSeuratObject()
srt <- RunStandardWorkflow(
  srt,
  workflow          = "single_cell",      # 或 "spatial"
  normalization_method = "LogNormalize",  # SCT 走 Seurat 原生 SCTransform()
  HVF_method        = "vst", nHVF = 2000,
  linear_reduction  = "pca", linear_reduction_dims = 50,
  nonlinear_reduction = "umap",
  cluster_algorithm = "louvain", cluster_resolution = 0.6,
  cores = 4L, seed = 11
)
```

参数名以上游签名（pkgdown `reference/RunStandardWorkflow.html`）为准——旧文档里的 `batch=`、`nFeature_min=`、`mt_max=`、`npca=`、`nVariableFeatures=`、`dims_estimation=` **都不是形参**，传进去会被 `...` 静默吞掉。QC 阈值走 `RunCellQC()`：

```r
srt <- RunCellQC(srt, split.by = "sample",       # 逐样本跑 QC 再合并
                 db_method = "scDblFinder",      # "Scrublet" | "DoubletDetection" | "scds_cxds/bcds/hybrid"
                 UMI_threshold = 3000, gene_threshold = 1000, mito_threshold = 20,  # 阈值先诊断再定
                 return_filtered = TRUE)         # FALSE = 只打标签
```

## 整合

```r
integrated <- RunIntegration(
  srt_merge = merged,                 # 或 srt_list = list(...)
  batch = "orig.ident",
  integration_methods = "Harmony",    # 可传多个方法向量（需 append = TRUE，依次执行）
  compute_lisi = TRUE, compute_metrics = TRUE,
  metrics_batch_col = "orig.ident", metrics_celltype_col = "celltype"
)
# 方法选项：Uncorrected/Seurat/CCA/RPCA/scVI/PeakVI/PoissonVI/WNN/MultiMAP/GLUE/scVI5/MNN/fastMNN/
#           fastMNN5/Harmony/Harmony5/Scanorama/BBKNN/CSS/Coralysis/LIGER/Conos/ComBat
bench <- RunIntegrationBenchmark(srt, batch = "orig.ident", celltype = "celltype",
                                 methods = c("Uncorrected", "Harmony"))          # scIB 风格 iLISI/cLISI/ASW/ARI/NMI
IntegrationBenchmarkPlot(bench, plot_type = "box")       # 取代已删除的 LISIPlot()
```

Harmony / scVI 是多数场景的默认；BBKNN 只用于超大数据的快速对齐；ComBat 只适合 bulk。整合后的降维只用于可视化/聚类/差异丰度，**不做 DE**。

## 差异表达（`RunDEtest`）

```r
# 发表级：样本级 pseudobulk（供体是统计单位）
de <- RunDEtest(srt, group.by = "celltype",
                test.use = "edgeR",            # 样本级："edgeR" | "limma" | "DESeq2" | "dream"
                sample_col = "donor",          # 生物学样本 ID（必需）
                condition_col = "condition",   # 条件标签（必需）
                group1 = "Disease", group2 = "Control",
                min.cells.sample = 10,         # 每个 (celltype, sample) 少于 10 个细胞则丢弃该样本
                p.adjust.method = "BH")
VolcanoPlot(de); DEtestPlot(de); DEtestManhattanPlot(de); DEtestRingPlot(de)

# 细胞级 wilcox 只用于探索/ marker（默认 test.use = "wilcox"）
mk <- FindAllMarkers(srt, only.pos = TRUE)
```

`min.cells.sample` 会静默丢样本：跑完核对每个 celltype 实际进入检验的样本数并写进图注（cheatsheet [A19]）。配对设计用 `design = ~ donor + condition` 加 `contrast`（仅 edgeR）。

## 差异丰度（组成）

```r
srt <- RunMilo(srt, group.by = "celltype", split.by = "condition", sample.by = "donor",
               comparison = list(c("Disease", "Control")), backend = "cpp")
srt <- RunscCODA(srt, group.by = "celltype", split.by = "condition", sample.by = "donor")
srt <- RunPropeller(srt, group.by = "celltype", split.by = "condition", sample.by = "donor")
```

`sample.by` 必须是**生物学样本**列（dev main 起强制；伪样本只算描述性）。比例之和为 1，不要对比例表做卡方/Fisher。

## 空转

```r
srt <- ReadSpatialData("spaceranger_out/", technology = "visium")   # "visium_hd" | "xenium" | "atera"（dev）
# visium/visium_hd/xenium 的读取委托给 Seurat；visium_hd 的 bin.size 可传 8、16、"polygons" 或混合
srt <- RunCell2location(srt, result_dir = "c2l/", reference = ref_srt,
                        reference_label = "celltype", N_cells_per_location = 30, detection_alpha = 20)
srt <- RunRCTD(srt, reference = ref_srt, reference_label = "celltype")      # 或 RunSPOTlight / RunCARD / RunSTdeconvolve
SpatialDeconvolutionPlot(srt); Cell2locationPlot(srt)
srt <- RunBANKSY(srt, ...); srt <- RunBayesSpace(srt, ...); srt <- RunSmoothClust(srt, ...)
srt <- RunSpatialVariableFeatures(srt, ...); srt <- RunSpatialNeighborhood(srt, ...)
SpatialNeighborhoodProfile(srt, ...)     # 多个原始坐标距离上的邻域计数/比例（不写回对象）
srt <- RunSpatialIntegration(srt, method = "PRECAST", sample.by = "sample")  # 多切片对齐
```

空间规则（上游 0.9.x 起）：多图像对象必须显式 `image =`；距离敏感的分析默认用**原始采集坐标**；坐标契约已到 v3，旧结果要重跑。去卷积丰度 ≠ 细胞存在（cheatsheet [A15]）。

## 其它常用入口

```r
RunCellTypist(srt, ...)  | RunSingleR(srt, ...)  | RunKNNPredict(srt, ...)      # 注释
RunMonocle3(srt) | RunSlingshot(srt) | RunPalantir(srt) | RunCellRank(srt)     # 轨迹
RunSCVELO(srt, ...)                                                       # velocity（需 reticulate + scvelo）
RunCellChat(srt, group.by = "celltype") | RunLIANA(srt, group.by = ...)    # 通讯
RunCOMMOT(srt, group.by = "celltype", species = "human", distance.threshold = 500)  # 空间通讯（独立 conda env）
RunSCENIC(srt, ...) | RunSCENICPlus(srt, ...)                             # GRN
RunCellOracle(srt, perturbation = c(GeneX = 0), group.by = "celltype", base_grn = tf_info)  # GRN 虚拟 KO
RunCNV(srt, method = "copykat")   # "copykat" | "fastCNV" | "scevan" | "infercnv" | "numbat"（CaSpER 已移除）
```

完整函数清单按 17 个类别列在 `references/run_verbs_reference.md`。调用任何 `RunX` 之前看 `?scop::RunX`——每个动词包的是一个原生函数，形参名常与你记忆里的不同。

## 何时用 scop / omicverse / 独立包

| 情况 | 选择 |
|---|---|
| 主要在 R/Seurat 里工作 | scop |
| 主要在 Python/AnnData 里工作 | scanpy/scvi-tools 原生或 `omicverse-pipeline` |
| 两个生态都要 | `adata_to_srt()` / `srt_to_adata()`，转换后核对元数据 |
| 只用一个 R 包（miloR、NicheNet、hdWGCNA） | 直接调原包——少一层包装少一处参数漂移 |
| 工具不在 scop 里（moscot、STAGATE 系、hdWGCNA…） | 独立包 |

**实战提示**：fetal_heart 项目里 scop 只试过一次就回退到直接调 miloR（见上文两个坑）。包装层适合"快速搭标准流程"；对要进论文的关键步骤，直接调原包更容易控制参数和溯源。

## 0.8.9 → 0.9.x 迁移表（本机升级后旧脚本要改的地方）

| 0.8.9（旧） | 0.9.x（新） |
|---|---|
| `standard_scop(srt, ...)` | `RunStandardWorkflow(object, ...)` |
| `integration_scop(..., integration_method = )` | `RunIntegration(..., integration_methods = )` |
| 所有函数的 `srt =` | `object =`（`srt =` 会警告，1.0.0 移除） |
| `db_scDblFinder()` / `db_Scrublet()` / `db_scds()` / `db_DoubletDetection()` | `RunscDblFinder()` / `RunScrublet()` / `Runscds()` / `RunDoubletDetection()` |
| `RunBenchmark()` / `BenchmarkPlot()` | `RunSpatialBenchmark()` / `SpatialBenchmarkPlot()` |
| `ListLIANAResources()` | `ListCCCDB()`；`PrepareCCCDB()` 备库 |
| `SpatialBackendStatus()` / `ListSpatialMethods()` / `SpatialResultInfo()` | 已删除——结果在 `srt@tools` 里，用各自的访问/绘图函数（`GetSpatialResult()` 仍导出） |
| `RunSpatialDWLS()`、`RunSpatialQM()`、`RunSemla*()`、`RunGiotto*()` 及 `AddGiottoToSeurat()`/`SeuratToScopGiotto()`、`srt_to_spata2()`/`spata2_to_srt()`、`ListScopDatasets()`/`LoadScopDataset()` | 已删除（`srt_to_giotto()`/`giotto_to_srt()` 仍在） |
| `LISIPlot()` | `IntegrationBenchmarkPlot(plot_type = "box")` |
| 线程参数 `n_threads` / `ncores` / `n_cores` | 统一为 `cores =` |
| `RunCellRank()` / `RunPalantir()` / `RunSCENICPlus()` 的 `allow_approximate`；`CellRankPlot()` 的 `trends/clusters/enrichment/database` | 已移除（dev）——后四个视图改用 `DynamicHeatmap()` / `DynamicPlot()` / `EnrichmentPlot()` |
| （不存在） | 新增：`RunCOMMOT`、`RunSpaTalk`、`RunSpatialDM`、`RunCellOracle`、`RunCell2location`、`RunCHOIR`、`RunCell2fate`、`RunIREA`、ATAC 套件、`CellStatePlot`、`CellTreePlot` |

## Key pitfalls

- **存在 ≠ 参数对**：`scop_api_check.R` 现在同时核对文档里调用的**形参名**（被 `...` 吞掉的参数是静默错误）。
- **`RunDEtest()` 默认是细胞级 wilcox**；发表级 DE 必须给 `test.use`/`sample_col`/`condition_col`。
- **`min.cells.sample`、QC、整合都会丢样本/细胞**：每一步后报告每样本细胞数（cheatsheet [A14]）。
- **包装层的 Python 环境会变**：`PrepareEnv()` 动环境；`RunCellOracle`/`RunCOMMOT` 默认各自用隔离环境（`celloracle_env`、`commot_env`）。
- **ATAC/Signac 相关功能是可选依赖**：`CheckATACData()` 先确认数据契约。

## Resources

- `references/run_verbs_reference.md` — 按类别的完整函数清单 + capability gaps + 迁移要点
- `scripts/scop_api_check.R`（repo root）— 升级后核对函数存在性与参数名
