# scop API Reference（按上游 pkgdown 索引重建）

> **快照**：mengxu98/scop `main` @ d2245272（2026-12-22；DESCRIPTION 版本停在 0.9.2，main 无 tag）。共 **387 个函数 / 154 个 Run\***，按官方 reference 索引的 17 个类别排列。
> **本机**：scop_env 自 2026-12-22 起就是这一 commit（之前是 0.8.9），下面全部函数本机都有。旧名 `standard_scop()` / `integration_scop()` / `db_sc*()` / `db_DoubletDetection()` 仍在命名空间里作静默别名（1.0.0 移除），不要再写。
> **怎么用**：先在 SKILL.md 看标准流程与迁移表；需要某个领域的函数时在这里找名字，然后 `?scop::函数名` 看真实形参。每个 `RunX` 包的是一个原生函数，**不要凭记忆写参数名**。
> 核对命令：`Rscript scripts/scop_api_check.R`（函数存在性 + 文档中调用的形参名）。版本事实以 `compat.yaml` 为准。

## QC 与预处理（14）

**入口**：`RunStandardWorkflow(object, workflow = "single_cell" | "spatial", ...)`——归一化 / HVF / 降维 / 聚类一次完成（见 SKILL.md）。`RunCellQC()` 单独做 QC：默认 `qc_metrics = c("doublets", "decontX")`，`decontX` 本机未装时 scop 先静默尝试 pak 安装（可能改动其他包），再报 `there is no package called 'decontX'`——不需要去污染就给 `qc_metrics = "doublets"`（见 SKILL.md 坑 3）。

**Run\***：`RunCellQC RunDoubletCalling RunDoubletDetection RunscDblFinder Runscds RunScrublet RunDecontX RunCellCycle`

**其它**：`NormalizeData FindVariableFeatures ScaleData CellCycleScoring CycGenePrefetch`

## 降维与聚类（30）

**Run\***：`RunDimsEstimate RunDimsReduction RunPCA RunCCA RunGLMPCA RunMDS RunNMF RunUMAP RunUMAP2 RunDM RunFR RunPaCMAP RunTriMap RunPHATE RunLargeVis RunCHOIR RunRareQ`

**其它**：`DimsEstimatePlot NMFHeatmap FindNeighbors FindClusters ClusterTreePlot CellStatePlot CellDimPlot CellDimPlot3D CellDensityPlot FeatureDimPlot FeatureDimPlot3D ProjectionPlot TACSPlot`

## 批次整合与参照映射（36）

**Run\***：`RunIntegration RunHarmony2 RunReferenceMapping RunLabelTransfer RunSeuratMap RunSymphonyMap RunPCAMap RunCSSMap RunKNNMap RunCoEmbedding RunIntegrationBenchmark RunLISI`

**其它**：`SelectIntegrationFeatures Uncorrected_integrate Seurat_integrate CCA_integrate RPCA_integrate MNN_integrate fastMNN_integrate fastMNN5_integrate Scanorama_integrate Harmony_integrate Harmony5_integrate LIGER_integrate scVI_integrate scVI5_integrate Coralysis_integrate BBKNN_integrate Conos_integrate CSS_integrate ComBat_integrate WNN_integrate FindMultiModalNeighbors GLUE_integrate MultiMAP_integrate IntegrationBenchmarkPlot`

## 细胞类型注释（11）

**Run\***：`RunCellTypist RunSingleR RunSciBet RunScmap RunKNNPredict RunscMalignantFinder RunscMalignantRegion RunscMalignantStates`

**其它**：`CellTreePlot CellTypistModels TrainCellTypist`

## 差异表达与细胞组成（28）

**Run\***：`RunDEtest RunMetaCell RunmcRigor RunMilo RunPropeller RunscCODA RunProportionTest RunPermutation RunDeconvolution RunCIBERSORT RunESTIMATE`

**其它**：`FindAllMarkers FindMarkers FindExpressedMarkers FoldChange DEtestPlot DEtestManhattanPlot DEtestRingPlot VolcanoPlot AggregateExpression AverageExpression MetaCellPlot ProportionTestPlot DeconvolutionPlot ImmuneAbundancePlot EstimateScorePlot EstimateGenePlot GeneImmuneCorPlot`

## 功能与通路（20）

**Run\***：`RunEnrichment RunGSEA RunGSVA RunIREA RunMetabolism RunscFEA`

**其它**：`EnrichmentPlot EnrichmentMirrorPlot FerrisWheelPlot GSEAPlot AddModuleScore CellScoring CellScoringPlot GSVAPlot PrepareIREA IREAPlot MetabolismPlot scFEAHeatmap scFEAVolcanoPlot scFEABalanceBarPlot`

## 轨迹与命运（31）

**Run\***：`RunMonocle2 RunMonocle3 RunPAGA RunPalantir RunSlingshot RunCell2fate RunSCVELO RunVECTOR RunCellRank RunWOT RunDynamicFeatures RunDynamicEnrichment RunCellRankTrends RunCellRankEnrichment RunCytoTRACE RunFitDevo RuntAge`

**其它**：`PAGAPlot PalantirTrajectoryPlot VelocityPlot VECTORPlot CellRankPlot LineagePlot BranchStreamPlot PseudotimeProjectionPlot DynamicPlot DynamicHeatmap PrepareCytoTRACE2 CytoTRACEPlot FitDevoPlot tAgePlot`

## 细胞通讯（30）

**Run\***：`RunCCC RunCellChat RunCellphoneDB RunLIANA RunMDIC3 RunscOMM RunNichenetr RunMultiNichenetr RunSpaTalk RunCOMMOT RunSpatialDM RunSpatialCellChat RunSecAct RunSecActCCC RunSecActSignalingPattern RunSecActPatternGenes RunSecActVelocity`

**其它**：`SpaTalkPlot COMMOTPlot SpatialDMPlot GetSpatialDMResult SpatialCellChatPlot GetCCCObject ListCCCDB PrepareCCCDB ccc_to_adata ccc_to_liana CCCHeatmap CCCNetworkPlot CCCStatPlot`

## 基因调控网络（22）

**Run\***：`RunGRN RunGRNBoost2 RunGENIE3 RunGNIPLR RunSCENIC RunCisTarget RunDorothea RunSCENICPlus`

**其它**：`SCENICPlot DorotheaPlot SCENICPlusPlot GetGRN GRNPlot`

> `RunGRN(methods = ...)` 是统一入口（不再是 `grn_method =`）；Seurat 调用返回更新后的对象，`return_type = "edges"` 取边表；`GetGRN()` 看结果、`GRNPlot()` 画图。新增 GRN 动词：`RunLEAP RunLinger RunPando RunPIDC RunPPCOR RunSCODE RunSCORPION RunSINCERITIES`。

## 表型与扰动（10）

**Run\***：`RunScissor RunAugur RunFWP RunCellOracle RunscTenifoldKnk RunscTenifoldNet`

**其它**：`ScissorPlot CellOraclePlot scTenifoldKnkPlot scTenifoldNetPlot`

## ATAC 与多组学（23）

**Run\***：`RunATACQC RunATACRegionMatrix RunGenomeTiles RunATACFootprint RunMotifEnrichment RunChromVAR RunATACCoaccessibility RunGeneActivity RunLinkPeaks`

**其它**：`ATACDepthCorPlot ATACTSSPlot ATACFragmentPlot CoverageTrackPlot ATACRegionHeatmap ATACRegionPlot CallATACPeaks CombineATACPeaks RecountATAC FilterATACPeaks AnnotateATACPeaks ATACFootprintPlot ATACMotifPlot AddATACMotifs`

## 空间组学（37）

**Run\***：`RunSpotQC RunSpotSweeper RunSpaNorm RunRCTD RunCell2location RunCARD RunSPOTlight RunSTdeconvolve RunSpatialEcoTyper RunBayesSpace RunBANKSY RunCytoSPACE RunSmoothClust RunMERINGUE RunSpatialVariableFeatures RunSpatialGradientFeatures RunCSIDE RunSpatialNeighborhood RunSpatialNetwork RunMistyR RunStatialKontextual RunSpatialIntegration RunSpatialBenchmark`

**其它**：`Cell2locationPlot STdeconvolvePlot SpatialDeconvolutionPlot SpatialVariableFeaturePlot SpatialGradientPlot SpatialNeighborhoodProfile SpatialNeighborhoodPlot SpatialNetworkPlot MistyRPlot StatialKontextualPlot SpatialIntegrationPlot SpatialBenchmarkPlot SpatialSpotPlot SpatialCellPlot`

## 基因组变异与性状关联（4）

**Run\***：`RunCNV RunscPagwas`

**其它**：`CNVPlot PlotscPagwas`

## 可视化与交互探索（10）

**Run\***：`RunSCExplorer`

**其它**：`CellStatPlot FeatureCorPlot FeatureStatPlot CellCorHeatmap FeatureHeatmap GroupHeatmap theme_scop theme_spatial PrepareSCExplorer`

## 数据 IO 与对象管理（39）

**其它**：`ReadATACData ReadMultiomeData ReadSpatialData CheckATACData CheckDataType CheckDataList CheckDataMerge ExportATACResults adata_to_srt srt_to_adata h5ad_to_srt srt_to_h5ad loom_to_adata loom_to_srt srt_to_spe spe_to_srt srt_to_giotto giotto_to_srt SpatialCoordinates SetSpatialImageAxes GetSpatialGraph GetSpatialResult DefaultReduction FetchDataZero GetAssayData5 RecoverCounts RenameClusters srt_append srt_reorder AddFeaturesData GetFeaturesData AnnotateFeatures GetSimilarFeatures RenameFeatures GeneConvert ConvertHomologs CreateDataFile CreateMetaFile FetchH5`

## 数据库资源与 Python 环境（35）

**其它**：`ListDB PrepareDB PrepareCustomDB PrepareGO PrepareKEGG PrepareWikiPathway PrepareReactome PrepareMSigDB PrepareCORUM PrepareMP PrepareDO PrepareHPO PreparePFAM PrepareChromosome PrepareGeneType PrepareEnzyme PrepareTF PrepareTFLink PrepareHTFtarget PrepareTRRUST PrepareJASPAR PrepareENCODE PrepareCSPA PrepareSurfaceome PrepareSPRomeDB PrepareVerSeDa PrepareCellTalk PrepareCellChat check_python env_requirements ListEnv PrepareEnv remove_python RemoveEnv`

## 0.8.9 → 0.9.x：改名与删除

| 0.8.9 | 0.9.x | 类型 |
|---|---|---|
| `standard_scop()` | `RunStandardWorkflow()` | 改名（本版旧名静默兼容，1.0.0 移除） |
| `integration_scop(integration_method=)` | `RunIntegration(integration_methods=)` | 改名 + 复数 |
| 所有 `Fn(srt=)` | `Fn(object=)` | 改名（本版 `srt=` 不报警、静默兼容；1.0.0 移除） |
| `db_scDblFinder/db_scds/db_Scrublet/db_DoubletDetection` | `RunscDblFinder/Runscds/RunScrublet/RunDoubletDetection` | 改名 |
| `RunBenchmark()` / `BenchmarkPlot()` | `RunSpatialBenchmark()` / `SpatialBenchmarkPlot()` | 改名 |
| `ListLIANAResources()` | `ListCCCDB()` | 改名 |
| `RunscPaGWAS()` | `RunscPagwas()` | 大小写改名 |
| `LISIPlot()` | `IntegrationBenchmarkPlot(plot_type="box")` | 删除 |
| `RunSpatialDWLS()` | `RunRCTD()` / `RunCARD()` / `RunSPOTlight()` | 删除 |
| `SpatialEcoTyperCompositionPlot()` / `SpatialEcoTyperSpatialPlot()` | `CellStatPlot()` / `SpatialSpotPlot()` | 删除 |
| `SpatialBackendStatus()` / `ListSpatialMethods()` / `SpatialResultInfo()` | 各 producer 的 `srt@tools` 条目及其访问/绘图函数（`GetSpatialResult()` 仍导出） | 删除 |
| `RunGiotto*()`、`Giotto*()` 绘图、`AddGiottoToSeurat()`、`SeuratToScopGiotto()` | 无（`srt_to_giotto()`/`giotto_to_srt()` 仍在） | 删除 |
| `RunSemla*()`（4 个）、`RunSpatialQM()` | 无 | 删除 |
| `srt_to_spata2()` / `spata2_to_srt()` | 无（SPATA2 仅保留 C++ 梯度路径） | 删除 |
| `ListScopDatasets()` / `LoadScopDataset()` | 无 | 删除 |
| `SCTransform` 的 scop 再导出 | 用 `Seurat::SCTransform()` | 删除 |
| 线程参数 `n_threads` / `ncores` / `n_cores` | `cores` | 统一 |

## Capability gaps — scop 最新版仍未包装（用独立包）

| 能力 | 用什么 |
|---|---|
| moscot（最优传输时空映射） | `moscot`（Python）；输出可接 CellRank RealTimeKernel |
| STAGATE / SpaceFlow / STAligner / GASTON | `ov.space.pySTAGATE` / `pySpaceFlow` / `pySTAligner` / `GASTON`（omicverse）或独立包 |
| SpatialGlue / MENDER / BINARY / GraphST | 独立 Python 包 |
| Baysor（无图像分割） | 独立 CLI（Julia） |
| bin2cell / cellpose | `ov.space.bin2cell`（omicverse）/ `cellpose` |
| hdWGCNA / WGCNA / Mfuzz | 独立 R 包（Seurat 作容器） |
| Mixscape | `Seurat::Mixscape()`（Seurat 原生） |
| NicheCompass、TissueTypist、OrganAxis | 独立包 |
| Arc State（扰动预测 CLI） | `uv tool install arc-state`（见 `single-cell/perturbation`） |

**0.9 起已包装、不再是缺口**：CellOracle（`RunCellOracle`）、COMMOT（`RunCOMMOT`）、SpaTalk、SpatialDM、cell2location（`RunCell2location`）、SCENIC+、Milo/scCODA/Propeller、RCTD/SPOTlight/CARD/STdeconvolve、BANKSY/BayesSpace/SmoothClust、CNV（copykat/fastCNV/scevan/infercnv/numbat）。

## Seurat 6 相关（scop 自 2026-11-13 起支持；本机 Seurat 6.0.1，2026-12-22）

- `ReadSpatialData(technology = "atera")`；`bin.size` 可混合 bins 与 `"polygons"`（Visium HD bins + 分割细胞）。
- 磁盘回端的 normalize / HVF / scale / PCA 走 Seurat 自己的实现，不把 counts 强制读进内存。
- `SpatialCellPlot()` 支持 named boundaries、仅质心图像、孔洞、ROI 选择、分子与 Atera 形态叠加；FOV 类图默认 y 向下（`flip.y = FALSE` 恢复旧布局），存储坐标不变。
- Seurat 6 自身新增、scop 未包装的函数（直接用 `Seurat::`；`RunPLS` / `RunDiffusionMap` / `PlotAnnotatedHeatmap` 是 Seurat 的导出，不是 scop 的）：scSLIDE 样本级分析（`PrepareSampleObject` / `SketchDataByGroup` / `GenerateSampleObject` …）、`RunPLS`、`TrajDETest`、`RunDiffusionMap`、`PlotAnnotatedHeatmap`、`ReadAtera`/`LoadAtera`、`setThreads()`/`getThreads()`（5.6 起）。
