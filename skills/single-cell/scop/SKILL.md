---
name: scop
description: 用 scop R 包做单细胞/空转全流程（基于 Seurat；scop 0.9.2，154 个 Run* 动词）——QC/整合/注释/差异表达/差异丰度/轨迹/通讯/velocity/GRN/扰动/ATAC/空间域/去卷积。当用户要用 R、Seurat、scop、R 单细胞、RunStandardWorkflow/RunIntegration/RunPCA/RunCellQC/RunDEtest/RunMilo/RunCellChat/RunSCVELO/RunCellOracle/RunCell2location 等时触发；用户说 "standard_scop" 也触发（旧名，见迁移表）。
---

> 规则：`references/rules.md` 对本 skill 同样生效（统计单位是供体、单细胞 DE 走 pseudobulk、代码落 notebook 台账）。

## When NOT to use this skill

- Python/AnnData 为主的大规模分析 → `single-cell/omicverse-pipeline`（或直接用 scanpy/scvi-tools）
- moscot / STAGATE / SpatialGlue / MENDER / BINARY / GraphST / Baysor / bin2cell / cellpose / hdWGCNA → 这些 **scop 没有包装**，用独立包（见 `references/run_verbs_reference.md` 的 Capability gaps）
- 只想跑 miloR / NicheNet / hdWGCNA 这类单一 R 包 → 直接调原包，不必经过 scop

# scop — Single-Cell Omics Analysis Pipeline (R)

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。

`scop`（[mengxu98/scop](https://github.com/mengxu98/scop)，GPL-3）把社区工具包装成统一的 `Run*` 动词，对象是 **Seurat**。

## 版本现状（2026-12-22 核查，详见 `compat.yaml`）

| | 版本 | 导出 | 说明 |
|---|---|---|---|
| 上游最新 = 本机 scop_env | **0.9.2**（main @ d2245272，2026-12-22） | 387 个函数 / **154 Run\*** | DESCRIPTION 版本号停在 0.9.2、main 没有 tag；已支持 **Seurat 6** 空间输入。本机 Seurat 6.0.1 / SeuratObject 5.4.0 |

本机环境 2026-12-22 已升到上游同一 commit（原先是 0.8.9）：`Rscript scripts/scop_api_check.R --strict` 0 FAIL；合成 6 供体对象上 `RunStandardWorkflow` / `RunIntegration(Harmony)` / `RunDEtest(edgeR)` / `RunMilo` 全部跑通。重装或升级按下面的顺序——scop 依赖 thisutils / thisplot 却不声明 Remotes，直接 `install_github('mengxu98/scop')` 会先编译失败（缺 `thisutils/log_message.h`）再加载失败（thisplot 0.4.3 太旧）：

```r
options(repos = c(CRAN = "https://mirrors.tuna.tsinghua.edu.cn/CRAN/"), Ncpus = 8)   # 放 tmux；C++ 编译约 5 分钟
remotes::install_github("mengxu98/thisutils", ref = "bbf23737829ee4694866eaa2dd71474eda8af038", upgrade = "never")
remotes::install_github("mengxu98/thisplot",  ref = "8d02719dc082392946950ffd82760002b50630f9", upgrade = "never")
remotes::install_github("mengxu98/scop",      ref = "d22452721a0758b1cdf84ba77925f1b57d506ea7", upgrade = "never")
```

本机还缺的可选依赖：`decontX`（`RunCellQC()` 默认要用，给 `qc_metrics = "doublets"` 可绕开）、DESeq2、sccoda（Python；`sccoda_env` 是半成品）、liana、copykat、infercnv、SingleR、FGSEA、decoupleR、slingshot、monocle3。⚠️ 缺包时 scop 不一定只报 `there is no package called`——它会**先尝试自动安装**（下节坑 3），验证性运行必须加只读库保护。

## 先读：本机实测踩过的三个坑

1. **`PrepareEnv()` / `RunscCODA()` 会自己建环境、装包**（fetal_heart 2026-08 + 2026-12-22）。`PrepareEnv()` 会改当前 conda 环境里的 Python 包（当时自动装/降级了 numpy、anndata、scipy、pandas）；`RunscCODA()` 缺环境时直接 `mamba create -n sccoda_env` 再 `uv pip install --force-reinstall` 20 个锁版本包（含 tensorflow 2.16.2）。只在独立的 scop_env 里用，调用前先拿到用户许可。
2. **`h5ad_to_srt()` 在大 h5ad（1.5 G）+ Python 3.14 reticulate 下失败。** 大对象的稳妥路径：Python 侧导出矩阵/元数据表 → R 侧构建；或只用 Seurat 当容器（如 hdWGCNA）。
3. **缺 R 包时 scop 自己装，没有全局开关**（2026-12-22 实测，按包的 DESCRIPTION 时间戳与 pak 暂存目录核实）。387 个导出函数里 148 个走 `thisutils::check_r()` / `check_python()`，默认 `install = TRUE`、`verbose = FALSE`：缺包就 `pak::pkg_install(ask = FALSE)` 装进 `.libPaths()[1]`，装不上只发 warning，调用方之后才报 `there is no package called`。一次验证运行因此改了 scop_env：`RunCellQC()`（默认 `qc_metrics` 含 `"decontX"`）拉进 7 个 CRAN 依赖，并把 **harmony 2.0.5（CRAN）换成了 GitHub HEAD 2.1.0**；`RunPropeller()` 装了 `speckle`。所以：调可能缺包的动词前先 `requireNamespace()` 确认；探索/验证性运行先做只读库保护（下式）；装包、建环境、回退都走用户许可。

```r
# 只读库保护：把真实库的包软链到一个只读目录并放在 .libPaths() 首位，
# check_r() 的 pak 安装（含子进程）只能写这个库 → 写不进去，真实库不动
lib_ro <- "~/zjobs/lib_ro"; dir.create(lib_ro, showWarnings = FALSE)
real <- "/home/longyao/miniforge3/envs/scop_env/lib/R/library"   # 不要链 _cache / translations：前者是 pak 的暂存目录
for (p in setdiff(list.files(real), c("_cache", "translations")))
  if (!file.exists(file.path(lib_ro, p))) file.symlink(file.path(real, p), file.path(lib_ro, p))
Sys.chmod(lib_ro, "0555"); .libPaths(c(lib_ro, .libPaths()))
```

## Installation

```r
if (!requireNamespace("remotes", quietly = TRUE)) install.packages("remotes")
remotes::install_github("mengxu98/scop", upgrade = "never")
# install_github 卡住时（本机曾挂 25 分钟）：curl 下载 zip → remotes::install_local()
scop::check_python()                 # reticulate + Python 环境
scop::PrepareEnv("celloracle")       # 需要某个 Python 工具时再装（见上一节坑 1）
scop::ListEnv(); scop::env_requirements()
```

Imports：`Seurat`、`SeuratObject`、`thisplot (>= 0.4.7)`、`thisutils (>= 0.5.4)`；`Signac`、`ComplexHeatmap`、`SingleCellExperiment` 等已降为 Suggests（用到对应功能时才需要）。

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
# ⚠️ 默认 qc_metrics = c("doublets", "decontX")，会调 RunDecontX()：decontX 本机未装时先静默尝试 pak 安装
#    （2026-12-22 跑了 574 秒、顺带把 harmony 换成 GitHub 版）再报 there is no package called 'decontX'。
#    不需要去污染就显式给 qc_metrics = "doublets"；真要 decontX 先问用户再装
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
# 返回的是带结果的 Seurat：表在 de@tools$DEtest_celltype$AllMarkers_edgeR
#   列含 p_val / avg_log2FC / pct.1 / pct.2 / p_val_adj / test_group / sample_number1 / sample_number2
# 绘图必须点名 group.by 与 test.use（默认值不是 DEtest 用的那组，否则报 Cannot find the DEtest result）
VolcanoPlot(de, group.by = "celltype", test.use = "edgeR")
DEtestPlot(de, group.by = "celltype", test.use = "edgeR")

# 细胞级 wilcox 只用于探索/ marker（默认 test.use = "wilcox"）
mk <- FindAllMarkers(srt, only.pos = TRUE)
```

`min.cells.sample` 会静默丢样本：跑完核对结果表里的 `sample_number1/2` 并写进图注。配对设计用 `design = ~ donor + condition` 加 `contrast`（仅 edgeR）。

## 差异丰度（组成）

```r
srt <- RunMilo(srt, group.by = "celltype", split.by = "condition", sample.by = "donor",
               comparison = list(c("Disease", "Control")), backend = "cpp")
srt <- RunscCODA(srt, group.by = "celltype", split.by = "condition", sample.by = "donor")   # ⚠️ 无 sccoda_env 时自己 mamba create + uv 装包（坑 1）
srt <- RunPropeller(srt, group.by = "celltype", split.by = "condition", sample.by = "donor") # 需 speckle（本机 1.10.0；缺时自动装）
```

用 `run()` 之类的包装函数调 scop 时参数写成字符串（`batch = "donor"`，不是 `batch = donor`）：scop 对裸名做非标准求值，包一层后对象找不到。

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

空间规则（上游 0.9.x 起）：多图像对象必须显式 `image =`；距离敏感的分析默认用**原始采集坐标**；坐标契约已到 v3，旧结果要重跑。去卷积丰度 ≠ 细胞存在。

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

## 0.8.9 → 0.9.x 迁移表（旧脚本要改的地方；本机已是 0.9.2）

| 0.8.9（旧） | 0.9.x（新） |
|---|---|
| `standard_scop(srt, ...)` | `RunStandardWorkflow(object, ...)` |
| `integration_scop(..., integration_method = )` | `RunIntegration(..., integration_methods = )` |
| 所有函数的 `srt =` | `object =`（本版 `srt =` 不报警、静默兼容；1.0.0 移除） |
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

- **存在 ≠ 参数对**：`scop_api_check.R` 同时核对文档里调用的**形参名**。只收 `...` 的函数（如 `RunDEtest`）查不了形参，靠真跑确认（2026-12-22 已验证：`sample_cols=` 这类拼错的参数会报 `sample_col must be a metadata column`，不会被吞）。
- **矩阵方向**：`CreateSeuratObject()` 要基因 × 细胞；传反了条码会被当「基因」，`RunStandardWorkflow` 在 Seurat 的 `SelectIntegrationFeatures` 里报莫名的 `'x' must be atomic`。
- **`RunDEtest()` 默认是细胞级 wilcox**；发表级 DE 必须给 `test.use`/`sample_col`/`condition_col`。
- **`min.cells.sample`、QC、整合都会丢样本/细胞**：每一步后报告每样本细胞数。
- **包装层会自己装东西**：`PrepareEnv()` 动环境；`RunscCODA()` 新建 `sccoda_env`；`RunCellOracle`/`RunCOMMOT` 默认各自用隔离环境（`celloracle_env`、`commot_env`）；缺 R 包时 `RunCellQC()`/`RunPropeller()` 等静默 `pak::pkg_install`，可能把已有包换成 GitHub 版（见上文坑 1、3）。
- **ATAC/Signac 相关功能是可选依赖**：`CheckATACData()` 先确认数据契约。

## Resources

- `references/run_verbs_reference.md` — 按类别的完整函数清单 + capability gaps + 迁移要点
- `scripts/scop_api_check.R`（repo root）— 升级后核对函数存在性与参数名
