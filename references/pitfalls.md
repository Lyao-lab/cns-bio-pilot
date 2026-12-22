# Pitfalls — 已知的坑（按类别）

> 每条都来自真实返工。格式：症状｜根因｜做法。新坑先一行进 `references/pitfall_inbox.md`，季度 triage 时蒸到这里。
> 包版本的唯一来源是 `compat.yaml`；装包或升级后跑 `python scripts/api_check.py --diff` 与 `Rscript scripts/scop_api_check.R`。装包、升级、新建 env 都需要用户许可。

## 环境、线程与资源

- **BLAS / numba 线程超订阅空转。** conda 的 R 链接 OpenBLAS，每个进程默认 128 线程：50 个 R 进程把 256 核机器的 1 分钟负载推到约 600，8 分钟没有一个作业跑完。`ov.pp.neighbors/umap`（pynndescent/numba）默认开满全核（实测 320 threads、仅约 1.5 核活跃），694k 细胞 25 分钟无进展。启动前：
  ```bash
  export OPENBLAS_NUM_THREADS=16 OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 NUMEXPR_NUM_THREADS=16 NUMBA_NUM_THREADS=16
  ```
  多进程网格里每个作业设 1 线程；`ov.pp.neighbors` 传 `n_jobs=16`。启动后 `ps -o nlwp,pcpu -u $USER`（每进程线程数应符合预期）和 `/proc/loadavg`（1 分钟负载超过核数即异常）复核。
- **OpenBLAS "precompiled NUM_THREADS exceeded" 警告，随后 harmony 在 KMeans centroid 初始化处静默 segfault（无 traceback）。** BLAS 线程超订阅损坏线程元数据。先限线程，harmony 传 `device='cpu'` 重跑。
- **harmony（`ov.single.batch_correction`）自动选 CUDA 后在 centroid 初始化静默死亡，GPU 随后空闲。** RTX 5090 上 GPU 路径不稳定。显式 `device='cpu'`；跑前存 checkpoint 便于重启。
- **GPU 多进程不是越多越快。** RTX 5090 上 3 个 cell2location 进程吞吐 = 单进程的 1.5 倍，7 个只有 1.2 倍。
- `sc` 环境的 torch 须为 2.10.0+cu128（RTX 5090 sm_120）；2.6+cu124 不兼容。scAR 的 denoised counts 曾扭曲 marker（CM 被错标为 B_cell）——去 ambient 以 CellBender 为主。
- 一个重工具一个 env：`scop_env`（R/scop）、`regvelo`（scvelo）、`st`（decoupler）、`celloracle`、`wgcna_env`；用绝对路径调用，不 `conda activate`。
- **harness 后台任务会终止多小时任务**（SIGTERM:15；PyTorch Lightning 报 NameError 副产物）。长任务放 tmux / nohup。
- 本机没有 GNU time，峰值常驻内存用 Python 自带的 `resource`：
  ```bash
  python3 -c "import resource,subprocess,sys; r=subprocess.run(sys.argv[2:]); print('peak_rss_MB', resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024); sys.exit(r.returncode)" -- <命令及参数>
  ```
  口径同 GNU time 的 Maximum resident set size：子进程树里单个进程的最大值，不是各进程之和。
- LibreOffice 26.8.3.1 不在汉字之间断行（CJK 文本行要固定）；多线程下 JVM 的 GC 线程耗尽会崩（留下 `hs_err_pid*.log`）。

## API 隐藏默认值与已知坑位

| 包 | 坑 | 做法 |
|---|---|---|
| `ov.pp.qc` | 2.5.0 **返回**过滤后的新对象（2.3.1 是原地过滤，release notes 没写）：`ov.pp.qc(adata, ...)` 不接返回值 = 一个细胞没删，但输入对象被原地写入 `mito_perc` / `passing_*` 列，看起来像做过了 | 写 `adata = ov.pp.qc(adata, ...)`；参数名是 `tresh`（`mt_thresh=` 被 `**kwargs` 静默吞掉）；只要标签用 `filter_doublets=False` |
| `ov.read` | `backend='rust'` 已弃用（FutureWarning）→ `storage='disk'`（AnnDataOOM）/ `'memory'` | 百万细胞用磁盘后端，回内存 `ov.utils.to_memory(adata)` |
| `ov.pp.preprocess` / `scale` / `pca` | `mode` 必须写全 `'shiftlog\|pearson'`（只写 `shiftlog` 报 IndexError）；preprocess 只做 normalize + HVG，不含 scale / pca（跳过 scale 直接 `ov.pp.pca(layer='scaled')` 报 KeyError） | HVG 列 `highly_variable` 与 `highly_variable_features` 2.5.0 都有；`ov.pp.pca(layer='scaled')` 同时写 `X_pca` 和 `scaled\|original\|X_pca` |
| `ov.pp.sude` | 默认走全量 X 报 `AxisError: axis 0 is out of bounds` | `ov.pp.sude(adata, use_rep='X_pca')` 或给 `n_pcs=` |
| `ov.pp.recover_counts` | 返回 `(counts, size_factors)` 二元组，不是矩阵 | `counts, sf = ov.pp.recover_counts(...)` |
| `ov.pp.regress` | `keys=` 必须是 obs 里真实存在的列；`n_counts` / `percent_mito` 默认不存在 | ov.qc 写的是 `nUMIs` / `mito_perc`，scanpy 写的是 `total_counts` / `pct_counts_mt` |
| `ov.single.batch_correction` | 参数是 `methods`（复数），`method=` 在 2.5.0 直接 TypeError（2.3.1 静默吞掉）；原地写 obsm、返回 None | 校正后 key `X_pca_harmony`（另有 `X_harmony`）；scVI 后是 `X_scVI` 且必须重建邻居；scANVI 要 `labels_key=`、totalVI 要 `protein_expression_obsm_key=` |
| `ov.space.spatial_neighbors` | 参数是 `n_neighs`（不是 n_neighbors，写错 TypeError），`method`→`coord_type`；在 `ov.space` 不在 `ov.pp`；多切片要 `library_key=` | 输出 `obsp['spatial_connectivities']` |
| `ov.space.spatial_autocorr` | 2.5.0 结果在 `adata.uns['moranI']` 并作为 DataFrame 返回（列 `I / pval_norm / testable / pval_adj`），不再写 `var['moranI']` | `res = ov.space.spatial_autocorr(adata, mode='moran'); svg = res.query('I > 0.3 and pval_adj < 0.05').index` |
| `ov.space.pySTAGATE` | 必填 `num_batch_x/num_batch_y`（单切片 1,1）；`spatial_key` 是 obsm 键名（str）或 obs 两列列名（list），**不是** obsm 列索引 `[0,1]`（KeyError） | 省略即用 obsm['spatial']；默认 `device='cuda:0'` |
| `ov.space.CAST` | 依赖分层归一化层，必须先手动 `adata.layers['norm_1e4'] = sc.pp.normalize_total(adata, target_sum=1e4, inplace=False)['X']`；`sample_key` 名义可选、实际必填（`KeyError: None`） | 默认 `device='cuda:0'`，无 GPU 传 `device='cpu'`；嵌入在 `obsm['X_cast']` |
| `ov.space.var_by_distance` / `nmf_tissue_zones` / `clusters` / `Cal_Spatial_Net` | `groups=` 是类别值列表不是列名；`obsm_key=` 要去卷积丰度（默认 `q05_cell_abundance_w_sf`，传 `X_pca` 报负值错误）；`clusters()` 必填 `methods_kwargs=` 且返回新对象；`Cal_Spatial_Net` 默认 `model='Radius'` 必须给 `rad_cutoff=` | — |
| 空转读取 | 读取在 `ov.io`（`read_visium_hd / read_xenium / read_nanostring`，后者 `counts_file=` `meta_file=` 必填）；`ov.space.read_visium_hd` 不存在；`ov.space.read_visium_10x(adata)` 是 wrapper 收 AnnData 不是 reader | 标准 Visium 用 `sc.read_visium` |
| `ov.space.COMMOT` | 顶层无公开方法（只有 `_commot` 私有 + helper）；COMMOT 走 `ov.external.commot`；`create_communication_anndata` 的 `clustering_column` 必填且要先备 CCC 库 | — |
| `ov.pl` | `hist / regression / pca_variance_ratio / cpdb_plot_interaction` 不存在（cpdb 系：`cpdb_heatmap / cpdb_network / cpdb_chord / cpdb_interacting_network …`，要 `interaction_edges=`）；`compare_groups` 2.5.0 只返回统计 DataFrame（`figsize=` TypeError，cns_style 自动回退 mpl）；`plot_spatial` 单独调用必报 TypeError（内部漏传 `labels=`） | — |
| `ov.pl.venn` | 2.5.0 画 2/3 集合硬性要求 `matplotlib-venn`（本机未装） | `cns_style.plot_venn` 已回退到 ov 自带的 `venny4py` 后端（= 2.3.1 画法）；装 `matplotlib-venn` 可得面积比例版 |
| `ov.single.Annotation.annotate` | `method` 之外的参数原样转给底层：scsa → `pySCSA(tissue=, species=, …)`，`tissuename=` / `speciename=` 不是参数；MetaTiME 结果列是 `MetaTiME_prediction` / `MetaTiME_major_prediction` | 需要的包本机未必装（celltypist / metatime 未装；SCSA 库下载本机 403） |
| `ov.single.DEG` / `Augur` / `CNV` | `DEG.run()` 返回 None，结果在 `deg_obj.adata_test.uns['rank_genes_groups']`；Augur 没有 `.predict()`（用 `.run()`，结果 `augur.result`）；CNV 构造后要 `.run()`，默认 `genome='hg20'` 是 CopyKAT 对 GRCh38 的叫法 | pycopykat / pyinfercnv 本机未装 |
| `ov.single.TrajInfer` | `inference()` 按终末标签取 marker 表：没先 `ov.single.find_markers(adata, groupby=同一列)` 就 `KeyError: '<标签>'` | — |
| `ov.single.pyDEG` / `ov.bulk.pyDEG` | `ov.single.pyDEG` 不存在；pyDEG 顺序是 `deg_analysis(group1=[样本], group2=[样本], method='DEseq2')` → `foldchange_set()`，DEseq2 路径吃整数 counts（先 `normalize()` 报非整数） | 结果在 `deg.result` |
| `sc.get.aggregate(..., layer='counts')` | 结果在 `pb.layers['counts']`，`pb.X` 是空的（shape=()） | 取值用 layer；`by=[...]` 的列变成 obs 索引（`'C1_Control'`），不在 obs 列里 |
| `ov.bulk` | `geneset_enrichment` 需要 `pathways_dict`；参数是 `organism=` 不是 `org=`；`geneset_plot(enrich_res=)` 收 DataFrame 不收 adata；`pyGSEA(...)` 只存输入，要再调 `.enrichment()` 才算；`pyWGCNA(powers=)` 是软阈值候选列表 | `batch_correction` 需要 `combat` 包（本机未装） |
| `ov.single.aucell` | `signatures` 必须是 pyscenic / ctxcore 的 Regulon 对象（dict[str, list] 报 `'str' object has no attribute 'name'`） | 普通基因集用 decoupler `dc.mt.aucell`；多进程 worker 在 notebook 里失败 → `num_workers=1` |
| `ov.pp.scdblfinder` | 不存在；pyscdblfinder 0.2.1 用 `ScDblFinder(adata, random_state=N).run()`，结果在 `obs['scDblFinder_class']` + `obs['scDblFinder_score']` | — |
| decoupler 2.x | `run_ulm / run_ora / get_collectri / get_dorothea / get_ora_df` 不存在；方法在 `dc.mt.*`，资源在 `dc.op.*`（`net = dc.op.dorothea(levels=[...])`）；装在 `st` env 不在 `sc`；资源下载遇 Zenodo 504 直接抛错 | 重试或换镜像；`dc.pp.pseudobulk(sample_col=, groups_col=, layer=)` |
| pertpy 1.0.3 Milo | `Milo.count_nhoods(data, sample_col=, feature_key='rna')`；`da_nhoods(mdata, design=, model_contrasts=, solver=)` 收 MuData；无 `test_nhoods`；`nhood_size` 不在 var | `PseudobulkDE`→`PseudobulkSpace`；按签名核对 |
| scvelo 0.3.4 | `palette` 传 dict 报 'dict has no dtype'（传 list，按 categories 顺序）；streamplot 导 PDF 遇 NaN 顶点报 'Can only output finite numbers'（先 `set_rasterized(True)` 或清 NaN）；与 numpy 2.4 有兼容问题 | 在 `regvelo` env 跑 |
| LIANA 1.x | `magnitude_rank` **越小越强**（deck 曾据此写出相反结论）；`adata.raw` 未设时要 `use_raw=False`；需要含全部基因的归一化表达（HVG 子集化前 `adata.raw = adata`） | 写结论前核对方向 |
| cell2location 0.1.5 | 不传 `N_cells_per_location` 时封装层按 1 校准 detection mean，模块先验仍是 8；ELBO 平了硬标签仍漂移（2,000 轮 33% → 10,000 轮 10% → 20,000 轮 1.7%，ELBO 后段只再降 0.15%） | 单细胞位置显式传 1；存「同一种子停在不同轮数」的轨迹，分段训练不等价；后验常已在 `uns/mod/post_sample_q05`，先查归档再重训 |
| spacexr（RCTD）2.2.1 | `Reference()` 默认丢 <100 UMI 的核、任一亚型 >1 万时降采样到 1 万；`create.RCTD()` 默认 `UMI_min=100, counts_MIN=10`（按多细胞 spot 设计）；降 `fc_cutoff_reg` 时 `fc_cutoff` 要同步降，否则下标越界 | `min_UMI=1, n_max_cells=Inf`；单细胞数据先算会被丢多少 |
| pySCENIC 0.12.1 aucell | 表达并列时随机打破：不设种子两次连跑 74% 的 AUC 条目不同 | 传 seed；AUCell 收带 gene2weight 的 Regulon 对象 |
| blitzgsea | 大 term 给 NES=inf；`processes>1` 不可复现，`=1` 报 TypeError | 单进程 + 固定种子；NES=inf 的 term 单独说明 |
| scanpy `score_genes` | 300 基因面板上不能给单基因打分（25 箱每箱约 13 基因，"No control genes found in any cut"） | 用「表达量最接近的 50 个面板基因」作对照 |
| cellrank 2.0.7 | 无 `compute_absorption_probabilities`；Lineage 对象让 anndata 0.12 的 `write_h5ad` 失败；GPCCA Schur 在大 k 上 O(n³) | 落盘前剔除或转数组；大 k 用 CFLARE（秒级） |
| commot | 约 48 万 bins 的 OT 求解估 1.7 TB、30 分钟跑不完 | 先裁剪/降采样（一个子集 4 分 53 秒） |
| miloR 2.6.0 | k-distance 加权可跑 >30 分钟 | graph-overlap 加权给相同 logFC/P |
| moscot 0.5 | `time_key` 移进 `prepare()` | — |
| tangram-sc 1.0.4 | 顶层 API 精简：`map_cells_to_space / pp_adatas` 保留，`project_adatas / deconvolve` 进子模块 | — |
| scop 0.9.2 安装 | 依赖 `thisutils (>= 0.5.4)`、`thisplot (>= 0.4.7)` 但不声明 Remotes：直接 `install_github('mengxu98/scop')` 先编译失败（缺 `thisutils/log_message.h`），再加载失败（thisplot 0.4.3 太旧） | 先装 thisutils `bbf23737` → thisplot `8d02719d` → scop `d2245272`，各带 `upgrade='never'`；详见 `compat.yaml` scop.local_note |
| scop 0.9.x 自动安装 | **缺包就自己装，没有全局开关**：148/387 个导出函数走 `thisutils::check_r()`（默认 `install=TRUE, verbose=FALSE`）→ `pak::pkg_install(ask=FALSE)` 写进 `.libPaths()[1]`；装失败只 warning。2026-12-22 一次验证运行：`RunCellQC()`（默认 `qc_metrics` 含 `decontX`）拉进 7 个 CRAN 依赖、`ps` 升级，把 **harmony 2.0.5（CRAN）换成 GitHub HEAD 2.1.0**；`RunPropeller()` 装 `speckle`；`RunscCODA()` 用 mamba 新建 `sccoda_env`（318M 半成品） | 调可能缺包的动词前先 `requireNamespace()`；探索/验证性运行把只读符号链接库放在 `.libPaths()` 首位（写法见 `skills/single-cell/scop/SKILL.md` 坑 3）；`RunCellQC(qc_metrics="doublets")` 绕开 decontX；建环境/装包/回退都走许可 |
| scop 0.9.x 运行 | `RunCellQC()` 默认 `qc_metrics = c("doublets", "decontX")` → `RunDecontX()` 需要 `decontX`（本机未装；`celda` 是旧归属）→ doublet 步骤跑完后报 `there is no package called 'decontX'`；`RunDEtest()` 返回带结果的 Seurat（`srt@tools$DEtest_<group.by>$…`，含 `sample_number1/2`），`VolcanoPlot` / `DEtestPlot` 要给 `group.by=` `test.use=`；`srt=` 别名在本版不报警；用包装函数调 scop 时参数要写成字符串（裸名是非标准求值） | `qc_metrics="doublets"`；真要 decontX 先问用户再装；`min.cells.sample` 会静默丢样本，核对 `sample_number` |
| Seurat × 合成数据 | `CreateSeuratObject()` 要基因 × 细胞矩阵：传成细胞 × 基因后条码被当「基因」，vst 找不到高变基因，`scop::RunStandardWorkflow` 在 Seurat 的 `SelectIntegrationFeatures` 里报莫名的 `'x' must be atomic` | 报这个错先查 `dim(srt)` 与 `VariableFeatures(srt)` |
| Seurat 6.0.1 × conda | conda-forge 只有 r-seurat 5.5.1，CRAN 覆盖安装后 conda-meta 仍记 5.5.1 | 别让 conda 再碰 r-seurat；回滚副本在 `~/zjobs/env_backup_20261222/Seurat_5.5.1_lib_backup` |
| Arc State | 独立 CLI（`uv tool install arc-state`），不装进 sc；flags 以 `state --help` 实测为准 | — |

## 坐标与掩膜

- **一事故**：在 `xy_org` 系套用显示方位 → 19w/24w 的左右心、上下全部错向。分析与作图只用一个声明过的显示坐标系；原生坐标只做条码匹配；改约定先问用户。
- 掩膜有版本：现役版本写在项目 AGENTS.md，旧版「仅作历史存档，不得使用」；从不可变源重建并记 SHA256。
- 几何锚点要过 marker 验证门：「任意 EC_endocardial-argmax bin」当心内膜锚点会得到非单调的深度场；「LV」ROI 可能一半是别的 domain。
- 大图非正方形（64,680×44,100）：取 stride 时宽高步长别对调（曾把背景拉伸 1.46× / 0.68×）。
- 配准是手动旋转 + 镜像时，写明每张的变换并数值验证逐点一致。

## Jupyter

- 内核里 `sys.argv[1:]` 是内核自己的命令行（`-f connection.json`）：直接读它的脚本入口什么都没画也不报错。入口函数在内核里返回 `[]`；未知 stem 大声报错。
- `scripts/nb_log.py` 追加的 cell 用 nbformat 标准字段（曾写 `'cell'` 键而非 `'cell_type'`，Jupyter 打不开）。
- 「原地重跑 0 差异」只证明你重跑的那部分。
- `set_cns_style_journal()` 在惰性 import 里被触发会污染同进程 rcParams：画图函数自己设样式并在 `finally` 恢复；多 hash 种子下字节一致重绘才算稳定。

## matplotlib 与渲染

- `Axes.scatter(marker=)` 不接受逐点数组——分组各画一次。
- matplotlib 对 2-D 参数按**列**画线：`column_stack` 拼的区间段被连成跨行折线（四个面板中招）。
- `axis('off')` 的轴刻度标签仍是可见 artist，会骗过文字门；先 `set_xticks([])` / `set_yticks([])`。MultipleLocator 的幽灵刻度（−0.5 / 1.5）在视窗外也会误报——按视图区间裁剪。
- `tick_params(labelsize=)` 会静默覆盖 `set_yticklabels(fontsize=)`；字号最后设定。
- `assert_no_text_overlap` 把 Annotation 的**箭头**也算进包围盒；`assert_legends_clear` 会查 figure 级图例与相邻面板的 ylabel、tick 文字。面板内图例压到数据时移到面板外的空白处（行间、右侧留白）用 `fig.legend(..., bbox_to_anchor=...)`，不要硬塞 `C.in_legend` 的四个角。
- `finalize_figure` 把与数据重叠的图例自动外移到右侧：窄面板会越出画布——预先自己放好（底部或右侧外置）。
- DataFrame 列别叫 `mode` 之类的方法名；循环变量别复用坐标轴句柄（`c_`）。
- 像素门（`scripts/edge_sweep.py`）查每页底/右/顶缘深色像素占比 >1%；字级检查测不出截断。
- 滑片文本宽度估算会低估粗体 CJK 结论句（曾让一行实为三行）：在真实渲染器上实测每个字符。
- 近零柱内白字被裁；窄面板注释与图例互撞；tight bbox 会把越界文本包进图里，反而把图撑宽。
- 内容寻址缓存：派生文件名含内容 hash；`.csv.gz` 的 gzip 头让字节 md5 失效，比内容。

## IO 与 dtype

- h5py 不支持两个向量做 fancy indexing（走 indptr 连续块读）；大 h5ad 全程 backed，按 4,000 行分块只读所需列成 parquet。`scripts/data_sanity.py` 对 CSR-group X 的大文件经 indptr 还原、前块连续采样。
- categorical 列 groupby / merge 加 `observed=True` 并先对齐 categories；NaN ≠ `''`（`!= ''` 会把 NaN 画出来）；`to_excel(index=False)` 丢行名。
- `Path + str` 报 TypeError；用 `/` 或 f-string。
- `scripts/postcheck.py` 曾把 `.csv.gz` 读成一列、把引号内基因集名里的因果词当成违规——报错先看解析。
- `pkill -f` 会匹配到自己的 shell。

## 安装

- Bioconductor 镜像慢（约 2.6 KB/s）：R 包用 `remotes::install_github(...)` 固定 commit。
- CellOracle 0.20.0 独立 env（安装约 22 分钟）；Arc State 走 uv tool。
- gimmemotims 需 `setuptools<81`；velocyto 要先装 numpy 再 `--no-build-isolation`。
