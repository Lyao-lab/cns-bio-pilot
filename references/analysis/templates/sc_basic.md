# 单细胞基础流程

> **本文件 = 可执行代码模板层**（怎么调 API，照抄并按数据改造）。方法选型与"为什么"见知识层：[`../decision_guide.md`](../decision_guide.md)（生物学问题→方法）、[`../analysis_flow.md`](../analysis_flow.md)（结果→下一步）。执行警告（参数名/顺序/obsm key）就在代码注释里，随片段一起拷贝。
> 2026-12-22 按 omicverse 2.5.0 用合成数据逐条真跑核对（脚本 `~/zjobs/ov25_verify/verify_partA_sc_basic.py`、`verify_partD_probes.py`）；带 ⚠️ 的注释都是实测到的行为，不是推测。

### 数据加载
```python
adata = sc.read_10x_mtx('filtered_feature_bc_matrix/')   # or ov.read('data.h5ad')
adata.layers['counts'] = adata.X.copy()   # MUST store raw counts BEFORE QC
# 百万细胞级：磁盘后端 AnnDataOOM，注册过的 ov 函数都能直接吃；回内存用 ov.utils.to_memory(adata)
adata = ov.read('data.h5ad', storage='disk')
# ⚠️ 旧写法 backend='rust' 已弃用（FutureWarning），用 storage='disk' | 'memory'
```

### QC + doublet（先诊断后过滤）
```python
adata.var['mt'] = adata.var_names.str.startswith('MT-')   # human；mouse 用 'mt-'
sc.pp.calculate_qc_metrics(adata, qc_vars=['mt'], inplace=True)
sc.pl.violin(adata, ['n_genes_by_counts','total_counts','pct_counts_mt'],
             groupby='sample', jitter=0.4, multi_panel=True)
sc.pl.scatter(adata, x='total_counts', y='pct_counts_mt')
sc.pl.scatter(adata, x='total_counts', y='n_genes_by_counts')
```

```python
# ⚠️ ov.pp.qc 返回过滤后的新对象，必须接返回值。
#    2.3.1 是原地过滤；2.5.0 改成返回副本（release notes 没写）。不接返回值 = 一个细胞都没删，
#    而输入对象会被原地写入 mito_perc / passing_* 列，看起来像做过了。
adata = ov.pp.qc(adata, mode='seurat', doublets_method='scdblfinder',
                 batch_key='sample', filter_doublets=True,
                 tresh={'mito_perc': 0.15, 'nUMIs': 500, 'detected_genes': 250})
# 参数名是 tresh（不是 mt_thresh）；mt_thresh 被 **kwargs 静默吞掉
# 自动阈值：adata = ov.pp.qc(adata, mode='mads', nmads=5)
# 只要 doublet 标签不删细胞：filter_doublets=False → 返回对象 obs['predicted_doublet'] / obs['doublet_score']
# 默认 doublets=True、doublets_method='scdblfinder'（原生移植的 scDblFinder，期望率 1%/千细胞）
# 返回对象新增 obs：nUMIs / detected_genes / mito_perc / ribo_perc / hb_perc / cell_complexity
#                  （scanpy 风格的 n_genes_by_counts / pct_counts_mt 也在）；var：mt / ribo / hb
```

### Ambient RNA removal（QC 前跑）
```python
ov.pp.ambient.remove_ambient(adata, method='soupx', raw=raw_adata)
# 原地：校正后的 counts 替换 .X，原始 counts 存进 layer，逐细胞污染比例写 obs，方法信息写 uns['ambient']
# method: 'soupx' / 'fastcar'（需要 raw——含空液滴的未过滤矩阵）
#         'decontx' / 'sccdc'（需要聚类：cluster_key= 或 obs['clusters'/'leiden'/'celltype']）
#         'cellbender' / 'scar'（可选的深度学习包装）
# ⚠️ soupx 用低 UMI 空液滴估计 soup：raw 里没有空液滴会报 No droplets found ... Widen soup_range
# ⚠️ 必须在 QC 前跑；去除后重新存 layers['counts'] = adata.X.copy()
```

### 元数据 EDA（设计可分性检查）
```python
# batch×condition 混淆=设计问题，任何算法救不了；先于整合/DE 检查
import pandas as pd
# batch × condition cross-tab — is the design separable?
print(pd.crosstab(adata.obs['batch'], adata.obs['condition']))
# If batch1 = all control, batch2 = all treated → CONFOUNDED. No algorithm rescues this.
# If balanced (each batch has both conditions) → separable, proceed.

# Sample-level overview — spot outliers before they become artifacts
sample_stats = adata.obs.groupby('sample', observed=True).agg(
    n_cells=('n_genes_by_counts', 'count'),
    median_genes=('n_genes_by_counts', 'median'),
    median_mt=('pct_counts_mt', 'median')
)
print(sample_stats)
# Any sample with <1/3 median cell count or >2× median mt% → flag, investigate before pooling
```

### 预处理
```python
# ⭐ ov 一步式：normalize + HVG。不含 scale / pca——这两步要单独调（2.5.0 实测）
ov.pp.preprocess(adata, mode='shiftlog|pearson', n_HVGs=2000,
                 target_sum=50*1e4, identify_robust=True)
# mode 必须写全两段 'shiftlog|pearson'（默认）；只写 'shiftlog' 会 IndexError
# 产物：X = 归一化值；var['highly_variable'] 与 var['highly_variable_features'] 两列都有
ov.pp.scale(adata)                       # → layers['scaled']（max_value=10）
ov.pp.pca(adata, layer='scaled', n_pcs=50)
# 2.5.0 同时写 obsm['X_pca'] 和 obsm['scaled|original|X_pca']；两种 use_rep 都能用
# ⚠️ 跳过 ov.pp.scale 直接 ov.pp.pca(layer='scaled') → KeyError 'Selected layer scaled is not present'
# 小面板（几百基因）不再报 ZeroDivisionError（2.3.1 的坑在 2.5.0 已修）

# 兜底：scanpy 标准三步（ov 预处理在个别数据上仍可能崩，如 IndexError）
# sc.pp.normalize_total(adata, target_sum=1e4)
# sc.pp.log1p(adata)
# sc.pp.highly_variable_genes(adata, n_top_genes=2000, flavor='seurat_v3', layer='counts')
# adata.raw = adata                    # ⚠️ 在 HVG 子集化前存 raw（LIANA/注释需要）
# hvg_col = 'highly_variable_features' if 'highly_variable_features' in adata.var else 'highly_variable'
# adata = adata[:, adata.var[hvg_col]].copy()
# sc.pp.scale(adata, max_value=10)
# adata.layers['scaled'] = adata.X.copy()  # 给 ov.pp.pca 的 layer= 参数用
```

### 降维 + UMAP
```python
ov.pp.neighbors(adata, n_neighbors=15, use_rep='X_pca', n_pcs=30)
# UMAP（默认；2.4+ 默认 500/200 epochs，与 umap-learn 一致）
ov.pp.umap(adata)
# MDE（GPU 加速，大 cohort 推荐）
ov.pp.mde(adata, embedding_dim=2, n_neighbors=15, basis='X_mde', n_pcs=50)
# SUDE 嵌入（自监督降维）
# ⚠️ 必须给 use_rep 或 n_pcs：默认走全量 X 会 AxisError（2.5.0 实测）
ov.pp.sude(adata, use_rep='X_pca')
# tSNE 可选：ov.pp.tsne(adata)
```

### 聚类
```python
# 手动 resolution：0.4-1.0 常用范围；0.6 适合 2k-50k 细胞；原地写 obs['leiden']
ov.pp.leiden(adata, resolution=0.6)
# 多分辨率一次跑：obs['leiden'] + obs['leiden_0.3'] / 'leiden_0.6' / 'leiden_1.0'
ov.pp.leiden(adata, resolution=[0.3, 0.6, 1.0])
# ⚠️ 依赖 neighbors 图（「降维 + UMAP」节必须先完成）

# ⭐ 自动选 resolution（推荐）：bootstrap-ARI，返回 (adata, best_resolution, scores_df)
adata, best_res, scores = ov.single.auto_resolution(
    adata, resolutions=[0.2,0.4,0.6,0.8,1.0,1.2,1.5],
    n_subsamples=5, n_null_subsamples=3, random_state=0)
# 结果在 adata.obs['leiden']；scores_df 列：n_clusters / stability_real / stability_null /
#                                        excess_stability / std_real
# resolution 是关键字参数：auto_resolution(adata, [0.4, 0.8]) 会报错，写 resolutions=[...]
```

### 细胞周期
```python
ov.pp.score_genes_cell_cycle(adata, species='human')  # 'human'|'mouse'；原地写 obs
# adata.obs: S_score, G2M_score, phase
# ⚠️ 基因名必须是真实 symbol（内置 Tirosh S/G2M 列表）；匹配不到会报 No valid genes were passed for scoring
```

### 批次校正
```python
# ⭐ Harmony（默认推荐，PCA 空间，秒级）：原地写 obsm，返回 None
ov.single.batch_correction(adata, batch_key='batch', methods='harmony', n_pcs=50)
# ⚠️ 参数名是 methods（复数）！2.5.0 写成 method= 直接 TypeError（2.3.1 是静默吞掉）
# 校正后 obsm['X_pca_harmony']（另有一份 X_harmony），下游 use_rep 要匹配
ov.pp.neighbors(adata, n_neighbors=15, n_pcs=50, use_rep='X_pca_harmony')

# scVI（深度学习，生成模型）：需要 layers['counts']；有 GPU 就走 GPU
ov.single.batch_correction(adata, batch_key='batch', methods='scVI',
                           n_layers=2, n_latent=30, gene_likelihood='nb')
# → obsm['X_scVI']；之后必须重建邻居：ov.pp.neighbors(adata, use_rep='X_scVI'); ov.pp.umap(adata)
# scANVI 再加 labels_key=<obs 列名>；totalVI 再加 protein_expression_obsm_key=

# methods 可选值：harmony / combat / rpca / scanorama / scVI / scANVI / totalVI / sysVI / scPoli / Concord / CellANOVA / cca
# 本机 sc 环境（2026-12-22 实测）：harmony、combat、rpca、scVI 可跑
#   scanorama 缺 intervaltree+fbpca ｜ Concord 缺 concord-sc ｜ scPoli 缺 scarches ｜ cca 缺 pyccasc
#   CellANOVA 在 2.5.0 报 obsm shape 错误（Value had shape (70,) while it should have been (n,)）
```

```python
# 整合诊断：iLISI/cLISI/ASW_batch/ASW_celltype，校正后必查
# scib_metrics 本机未装（需许可后 pip install scib-metrics）；未装时至少报：
#   各 batch 在校正后 embedding 里的混合度（kNN 里同 batch 比例 vs 期望值）
#   各 celltype 的轮廓系数（sklearn silhouette_score，按 celltype）
# 对比 X_pca vs X_scVI vs X_pca_harmony 三个表示
```

### 其他 ov.pp 工具
```python
# recover_counts：从归一化数据恢复 counts。返回 (counts, size_factors) 二元组，不是单个矩阵
counts, size_factors = ov.pp.recover_counts(adata.X, mult_value=50*1e4, max_range=50*1e5)
adata.layers['recover_counts'] = counts

# normalize_pearson_residuals：单独跑 pearson 残差归一化（不用 preprocess 联合模式时）；原地，返回 None
ov.pp.normalize_pearson_residuals(adata)

# scrublet：单独跑 doublet 检测 → obs['predicted_doublet'] / obs['doublet_score']
ov.pp.scrublet(adata)

# qc_metrics：只算 QC 指标不过滤（诊断阶段）→ obs['nUMIs'/'detected_genes'/'mito_perc']
ov.pp.qc_metrics(adata, mt_startswith='MT-')

# regress：回归校正（去总数 / 线粒体 / 细胞周期等协变量）；原地，返回 None
# ⚠️ keys 是 obs 里真实存在的列名。ov.pp.qc 写的是 nUMIs / mito_perc；
#    scanpy 写的是 total_counts / pct_counts_mt。n_counts / percent_mito 默认不存在，会报 KeyError
ov.pp.regress(adata, keys=['nUMIs', 'mito_perc'])

# louvain：Louvain 聚类（leiden 的替代）；原地写 obs['louvain']
ov.pp.louvain(adata, resolution=0.6)

# scanpy 原生等价物（2.4+ ov 自带，签名同 scanpy）：
#   ov.pp.calculate_qc_metrics / score_genes / diffmap / dpt / draw_graph / dendrogram / subsample
```
