# 空间转录组分析

> **本文件 = 可执行代码模板层**（怎么调 API，照抄并按数据改造）。方法选型与"为什么"见知识层：[`../decision_guide.md`](../decision_guide.md)（生物学问题→方法）、[`../analysis_flow.md`](../analysis_flow.md)（结果→下一步）。执行警告（参数名/顺序/obsm key）就在代码注释里，随片段一起拷贝。
> 2026-12-22 按 omicverse 2.5.0 在合成的两切片 Visium 网格上真跑核对；带 ⚠️ 的注释都是实测到的行为。

## 空转分析

### 数据 IO
```python
# ⚠️ 读取函数在 ov.io（不是 ov.space）；Visium 标准用 scanpy 的 sc.read_visium
adata = sc.read_visium('visium_sample/')

# Visium HD / Xenium / Nanostring（ov.io）
adata = ov.io.read_visium_hd('hd_sample/')           # data_type='bin' | 'cellseg', binsize=16
adata = ov.io.read_xenium('xenium_out/')              # load_image=True, load_boundaries=True
adata = ov.io.read_nanostring('cosmx/', counts_file='<counts_file>', meta_file='<meta_file>')   # ⚠️ 两个文件名必填
```

### 空转 QC + 预处理
> 同单细胞流程，完整代码见 [`sc_basic.md`](sc_basic.md) 的 QC/预处理节。空转特有注意：
> - n_HVGs 可比单细胞多（3000 vs 2000）
> - `layers['counts']` 必须保留（去卷积需要）
> - PCA 在 obsm['X_pca']（2.5.0 同时写一份 obsm['scaled|original|X_pca']）

### 空间邻居图（所有空间分析前置）
```python
# ⚠️ 参数名是 n_neighs（不是 n_neighbors：2.5.0 写错直接 TypeError）；method→coord_type
ov.space.spatial_neighbors(adata, spatial_key='spatial', n_neighs=6, coord_type='generic')
# 多切片拼接的对象加 library_key='slice_id'，逐切片建图（否则会把相邻切片连起来）
# delaunay=True 用于三角剖分；Visium hex grid 用默认 generic
# 输出 adata.obsp['spatial_connectivities'] / adata.obsp['spatial_distances']
# ⚠️ 是 ov.space 不是 ov.pp（ov.pp.spatial_neighbors 不存在）
```

### 空间 domain
```python
# ⚠️ pySTAGATE 必填 num_batch_x/num_batch_y（切片网格划分，单切片填 1,1）
# spatial_key：obsm 的坐标键名（字符串）或 obs 里两列坐标的列名列表；省略则用 obsm['spatial']
#    ⚠️ 不是 obsm 列索引——spatial_key=[0,1] 会报 KeyError
stagate = ov.space.pySTAGATE(adata, num_batch_x=1, num_batch_y=1)      # 默认 device='cuda:0'，无 GPU 传 device='cpu'
stagate.train()                       # 返回的才是训练好的对象；结果在 adata.obsm['STAGATE'] 一族
stagate.cal_pSM(n_neighbors=20, resolution=1)   # 邻域 + mclust 聚类
ov.pp.neighbors(adata, use_rep='STAGATE'); ov.pp.umap(adata)
ov.pp.leiden(adata, resolution=0.6)

# ov.space.pySTAligner(adata, batch_key=..., n_epochs=1000)   # 多切片对齐
# ov.space.pySpaceFlow(adata)                                 # spatial flow embedding
# 非 ov 包装（standalone）：BANKSY / BINARY / GraphST / MENDER / SpatialGlue
```

```python
# CAST（GPU 加速空间聚类，需现建 norm_1e4 层）
adata.layers['norm_1e4'] = sc.pp.normalize_total(adata, target_sum=1e4, inplace=False)['X']
# ⚠️ sample_key 名义上可选、实际必填（不给报 KeyError: None）；逐样本跑，嵌入写 obsm['X_cast']
# ⚠️ 默认 device='cuda:0'，无 GPU 时显式传 device='cpu'
ov.space.CAST(adata, sample_key='sample', basis='spatial', layer='norm_1e4', device='cuda:0')

# GASTON（空间等深线 IsoDepth，识别空间梯度/边界结构）
gaston = ov.space.GASTON(adata)
gaston.get_gaston_input(get_rgb=False, spot_umi_threshold=50)
gaston.train(isodepth_arch=[20,20], expression_fn_arch=[20,20],
             num_epochs=10000, num_restarts=30, out_dir='result/gaston')   # 慢：先降 num_epochs / num_restarts 试跑
gaston.cal_iso_depth(num_domains=10)            # derive discrete domains
gaston.plot_isodepth(show_streamlines=True)     # continuous isodepth map
gaston.plot_clusters(domain_colors=...)         # discrete domain labels
# Full API: bin_data / filter_genes / get_restricted_adata /
#   get_top_pearson_residuals / load_rescale / pw_linear_fit / restrict_spot /
#   plot_clusters_restrict / plot_gene_gastonrex / plot_gene_pwlinear / plot_gene_raw

# STT（单细胞空间轨迹推断，需 obsm['xy_loc'] + obs['Region'] 列）；之后 construct_landscape → infer_lineage
stt = ov.space.STT(adata, spatial_loc='xy_loc', region='Region')

# CellCharter（多尺度空间聚类）：先跑 spatial_neighbors；写 obs['cellcharter'] + obsm['X_cellcharter']
ov.space.cellcharter(adata, n_clusters=8, use_rep='X_pca', n_layers=3)

# merge_cluster（过聚类结果合并，STAGATE 标配收尾步骤）；threshold 控制合并阈值
ov.space.merge_cluster(adata, groupby='mclust', use_rep='STAGATE', threshold=0.05)
```

### 空间变异基因（SVG）
```python
# spatial_autocorr：Moran's I / Geary's C（需先建图）
# ⚠️ 2.5.0 结果存在 adata.uns['moranI'] 并作为 DataFrame 返回，不再写 adata.var
res = ov.space.spatial_autocorr(adata, mode='moran')   # 列：I / pval_norm / testable / pval_adj（索引=基因）
svg = res.query('I > 0.3 and pval_adj < 0.05').index
res_geary = ov.space.spatial_autocorr(adata, mode='geary')   # → uns['gearyC']
```

```python
# svg（PROST 法，ov 主推的 SVG 鉴定方法）
#   platform 按平台指定（'visium'/'stereo-seq' 等），n_svgs 控制输出数量（别超过基因数）
#   ⚠️ 慢：528 spot × 900 基因、n_svgs=3000 跑了 7 分钟没出结果——先用少量 SVG 试跑
ov.space.svg(adata, mode='prost', n_svgs=3000, platform='visium')

# sepal（图扩散法 SVG）
# ⚠️ 只接受规则网格（六边形/方形 lattice）：kNN 建的图有 spot 邻居数 > max_neighs 会直接报错
#   n_iter/dt 控制扩散迭代与步长，收敛慢时调大 n_iter
ov.space.sepal(adata, max_neighs=6, n_iter=30000, dt=0.001)
```

### 空间去卷积
```python
# cell2location：需 scRNA 参考 + 空转数据
# 参考：skills/spatial/deconvolution/examples/deconvolve_spatial.py
# ov 包装类（Tangram / cell2location / RCTD / SPOTlight / CARD / FlashDeconv / Starfysh）：
#   Deconvolution(adata_sp, adata_sc).preprocess_sc() → .preprocess_sp() → .deconvolution(method=..., celltype_key_sc=...)
#   N_cells_per_location 默认 30、detection_alpha 默认 200——按组织密度显式给，不要吃默认值
# 详见 skills/spatial/deconvolution/SKILL.md
```

```python
# CellLoc / CellMap（轻量去卷积/细胞映射，无需 MCMC 训练）；方法：loc_map → loc_assign / map → assign_coord
ov.space.CellLoc(adata_sc, adata_sp, use_rep_sc='X_pca', use_rep_sp='X_pca')
ov.space.CellMap(adata_sc, adata_sp, use_rep_sc='X_pca', use_rep_sp='X_pca')

# Visium HD 去卷积后处理链
# salvage_secondary_labels：用次级标签（如表达标签）回填/修正主标签
ov.space.salvage_secondary_labels(adata, primary_label='labels_he',
                                  secondary_label='labels_gex', labels_key='labels_joint')
# split_purify：按去卷积权重拆分并纯化混合斑点
ov.space.split_purify(adata, deconvolution_weights, reference, layer='counts')
```

### 空间统计
```python
# 前置：全部需要先跑 ov.space.spatial_neighbors 建图 + obs 中有 cluster_key 列（category dtype）

# 邻域富集（哪些 celltype 在空间上显著共邻？）→ uns['celltype_nhood_enrichment']
ov.space.nhood_enrichment(adata, cluster_key='celltype', n_perms=1000)

# 共现概率（两种 celltype 在给定距离内出现的概率）→ uns['celltype_co_occurrence']
ov.space.co_occurrence(adata, cluster_key='celltype', spatial_key='spatial', interval=50)

# Ripley's（点空间分布是随机/聚集/均匀？）→ uns['celltype_ripley_F']
ov.space.ripley(adata, cluster_key='celltype', mode='F')   # mode='F'（空最近邻）/ 'K' / 'G' / 'L'

# 中心性（celltype 在空间邻居网络中的中心程度）→ uns['celltype_centrality_scores']
ov.space.centrality_scores(adata, cluster_key='celltype')

# 距离相关方差（基因表达随与特定区域的距离的变化）
# ⚠️ groups 是 cluster_key 列里的类别值（如 ['CM']），不是列名
ov.space.var_by_distance(adata, groups=['CM'], cluster_key='celltype')

# 互作矩阵（哪些类型相邻）
ov.space.interaction_matrix(adata, cluster_key='celltype')

# 滑动窗口（局部特征提取）→ obs['sliding_window_assignment']
ov.space.sliding_window(adata, window_size=100, overlap=20)

# NMF 组织区域分解：输入是去卷积丰度（cell2location 的 q05_cell_abundance_w_sf）；
# ⚠️ obsm_key='X_pca' 会报负值错误（NMF 要求非负）
ov.space.nmf_tissue_zones(adata, obsm_key='q05_cell_abundance_w_sf', n_factors=10)

# clusters：通用空间聚类；methods_kwargs 必填（传给 sklearn 的参数）；返回新 AnnData，要接返回值
adata = ov.space.clusters(adata, methods='kmeans', methods_kwargs={'n_clusters': 8}, spatial_key='spatial')
```

### Visium HD bin→cell
```python
# bin2cell：Visium HD bin 级表达 → 单细胞级表达
# ⚠️ 依赖 cellpose 核分割产出的 adata.obs['labels_joint']（labelled 结果）
#   spatial_keys：bin 坐标所在 obsm key；diameter_scale_factor 缩放核直径
#   add_geometry=True 时把细胞几何写入 anndata（下游可做形态学分析）
ov.space.bin2cell(adata, labels_key='labels_joint', spatial_keys=['spatial'],
                  diameter_scale_factor=None, add_geometry=True)
```

### SPATA2 工具层
```python
# SPATA2 集成工具（辅助层，非独立分析：坐标/样本信息/组织轮廓等）；返回 DataFrame / Series，不写回对象
ov.space.spata2_get_coords(adata, include_obs=['total_counts'])   # → DataFrame[barcode, x, y, <obs 列>]
ov.space.spata2_join_variables(adata, gene_list)                  # → DataFrame[barcode, x, y, <基因>]
ov.space.spata2_tissue_outline(adata)                             # → DataFrame（轮廓点）
ov.space.spata2_identify_outliers(adata, method='dbscan')         # → Series（布尔）
ov.space.spata2_remove_outliers(adata)                            # → 剔除离群点的新 AnnData（copy=True）
```

### 空间通讯
```python
# ⚠️ model='Radius'（默认）必须给 rad_cutoff=；model='KNN' 给 k_cutoff=
ov.space.Cal_Spatial_Net(adata, rad_cutoff=150, model='Radius')
# create_communication_anndata 的 clustering_column 必填；且要求 CCC 库已 PrepareCCCDB
#   （本机没备库时报 "Choose database_name explicitly; available databases: []"）
ov.space.create_communication_anndata(adata, clustering_column='celltype', database_name='CellChat')
# COMMOT 有两条路：
# ① ov 包装（fetal_heart VIC 项目实测可用）：
db = ov.external.commot.pp.ligand_receptor_database(
    species='human', signaling_type='Secreted Signaling', database='CellChat')
db.columns = ['ligand', 'receptor', 'pathway', 'type']
db_filt = ov.external.commot.pp.filter_lr_database(db, adata, heteromeric=True, min_cell_pct=0.01)
ov.external.commot.tl.spatial_communication(
    adata, database_name='CellChat', df_ligrec=db_filt,
    dis_thr=500., heteromeric=True, pathway_sum=True)
# 结果：adata.obsm['commot-CellChat-sum-sender'/'-receiver']（每 LR 一列）
# ② standalone：pip install commot → ct.tl.commot(...)
# 或 LIANA+ spatial mode：ov.single.run_liana(adata, ...) with spatial coords
# ⚠️ ov.space.COMMOT 顶层无公开方法（只有 _commot 私有 + helper）
# 规模：OT 求解在数十万 bin 上内存会爆（48 万 bin 估计 1.7 TB，30 分钟跑不完）——先裁剪/下采样再跑（实战：子集 4 分 53 秒）
```
## 2026 前沿层（2026-10-09 调研消化；裁决与出处全量见 `references/spatial_frontiers_2026.md`）

### 共识空间域聚类（SACCELERATOR 2026 新标准，现装包即可跑）
```python
# 单方法定稿不合规 → ≥2 方法共识 + ARI + 分歧人工裁决
import scanpy as sc
from sklearn.metrics import adjusted_rand_score
# 各方法分别跑（ov.space.pySTAGATE / CAST / cellcharter / standalone BANKSY），
# 假设各自结果在 obs['dom_stagate'], obs['dom_banksy']
ari = adjusted_rand_score(adata.obs['dom_stagate'], adata.obs['dom_banksy'])
# 分歧 bins 打标：consensus 列 = 两法一致处取标签，分歧处 'discordant'
agree = adata.obs['dom_stagate'] == adata.obs['dom_banksy']
adata.obs['dom_consensus'] = adata.obs['dom_stagate'].astype(str).where(agree, 'discordant')
# 报告口径：ARI + 一致 bin 占比 + discordant 空间分布图（是否聚在边界带）
```

### 多样本空间比较的零包手搓统计（VIMA/TESSERA 口径，详见 frontiers §3）
```python
# 供体级标签置换 null（保切片内空间结构、破条件关联）≥1000 次
# + BH 于置换 p + 空间块(≥500µm) bootstrap CI
# n 切片与 n 供体分开报；n<5 供体标"探索性"
```

### 未预装（装前需用户许可 + api_check.py --diff --kwargs；清单见 frontiers §7）
- 3D/连续场：sc3D、SINTER3D、NTF、AlignDG、Spa3D ｜ 虚拟切片：STITCH、STADiffuser
- microniche case-control + 功效：vima ｜ 多样本空间 DE：TESSERA(R)
- 成像平台空间 CCC：SpaCCI、SpatialDM ｜ 共识 SVG：CASTL ｜ 空间迁移轨迹：stVCR
- 去卷积新选项：SONAR（spDDB 前三，与 c2l/RCTD 同梯队）
