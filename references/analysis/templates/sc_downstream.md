# 下游分析：通讯 + 轨迹 + 多组学

> **本文件 = 可执行代码模板层**（怎么调 API，照抄并按数据改造）。方法选型与"为什么"见知识层：[`../decision_guide.md`](../decision_guide.md)（生物学问题→方法）、[`../analysis_flow.md`](../analysis_flow.md)（结果→下一步）。执行警告（参数名/顺序/obsm key）就在代码注释里，随片段一起拷贝。
> 2026-12-22 按 omicverse 2.5.0 用合成数据真跑核对；带 ⚠️ 的注释都是实测到的行为。标注「本机未装」的调用在 sc 环境会 ImportError，装包需用户许可。

## 下游：通讯 + 轨迹 + 多组学

### 细胞通讯（CCC）
```python
# ⚠️ LIANA 需要 adata.raw（含所有基因的归一化表达），HVG 子集化前必须设 adata.raw=adata
ov.single.run_liana(adata, groupby='celltype')   # LIANA+ consensus；原地，返回 adata，结果在 adata.uns['liana_res']
# liana_res 列：source / target / ligand_complex / receptor_complex / lr_means / cellphone_pvals / expr_prod / scaled_weight / lr_logfc / spec_weight
# ⚠️ CCC 措辞用"associated with/enriched for"，禁"regulates/activates"
```

```python
# CellPhoneDB v5（LIANA+ 之外的另一个主流 CCC）
# ⚠️ cpdb_file_path 必填（不传直接 TypeError）；先用 ov.single.download_cellphonedb_database() 下库
ov.single.run_cellphonedb_v5(adata, cpdb_file_path='cellphonedb/',
    celltype_key='celltype', min_cell_fraction=0.1, min_genes=10, min_cells=10)
# 结果：adata.uns['cpdb_results']（结果）/ uns['cpdb_comm']
# 绘图：ov.pl.cpdb_heatmap / cpdb_network / cpdb_chord / cpdb_interacting_network / cpdb_interacting_heatmap
#      （没有 cpdb_plot_interaction）；它们要 interaction_edges= 和 celltype_key=，不是传 adata
ov.pl.ccc_heatmap(adata)   # 基于 liana_res；plot_type='heatmap' | 'dot' | 'tile' | 'bubble' | 'role_network' …
```

### 轨迹
```python
# ⭐ TrajInfer（Palantir-based 轨迹推断）
# ⚠️ inference() 会按终末标签取 marker 表：必须先用同一列跑 find_markers，否则 KeyError: '<终末标签>'
ov.single.find_markers(adata, groupby='clusters', method='wilcoxon')
Traj = ov.single.TrajInfer(adata, basis="X_umap", groupby="clusters",
    use_rep="X_pca", n_comps=50)          # use_rep 给 'X_pca' 或 'scaled|original|X_pca' 都行
Traj.set_origin_cells("Progenitor")       # obs[groupby] 里的标签
Traj.set_terminal_cells(["TypeA", "TypeB"])
Traj.inference(method="palantir", num_waypoints=500)   # 还有 'diffusion_map' / 'slingshot' 等
# 伪时序结果在 adata.obs['palantir_pseudotime']

# ⭐ PseudotimeFate（fate probability + macrostate 分析）
fate = ov.single.PseudotimeFate(adata, pseudotime_key='palantir_pseudotime',
    groupby='clusters', n_macrostates=10)
fate.fit()
fate.compute_pseudotime_velocity(basis='X_umap')

# 旧 API（仍可用）：
ov.single.cellrank_fate(adata, cluster_key='celltype')   # 转发给 Velo.cellrank_fate(cluster_key=…)；需要 velocity 层 + cellrank（本机 sc 未装）
ov.single.Fate(adata, pseudotime='dpt_pseudotime')
ov.single.Monocle(adata)
# ⚠️ pseudotime 是排序不是时间，禁止"速率/时长"表述
```

### 多组学整合
```python
# 按 modal 组合选方法（完整决策表见 omicverse-pipeline §9b）：
ov.single.GLUE_pair(rna=adata_rna, atac=adata_atac)      # scRNA + scATAC：两个位置参数
ov.single.pyMOFA(omics=[ad_rna, ad_atac, ad_metabol], omics_name=['rna', 'atac', 'metabol'])   # ≥3 modalities：两个 list
ov.single.Metabolism(adata)                              # scRNA + 代谢；.run() → .to_obs()
# 完整 per-modality 代码见 skills/single-cell/omicverse-pipeline/references/multiomics_integration.md
```

### 其他下游工具
```python
# StaVIA：VIA 轨迹分析（替代 cellrank_fate）；.fit()
via = ov.single.StaVIA(adata, use_rep='X_pca', n_comps=50, basis='X_umap')

# MetaTiME：肿瘤微环境 cell state 注释（本机未装 metatime）
ov.single.MetaTiME(adata, mode='table')

# CrossSpecies：跨物种分析。method: 'harmony'（默认）/ 'scVI' / 'Concord' / 'cca' / 'combat' / 'scanorama'
#               / 'samap'（要 proteomes= + blast_maps=）/ 'saturn'（要 embedding_paths=）/ 'camex'；没有 'sym'
cs = ov.single.CrossSpecies([adata_human, adata_mouse], species=['human', 'mouse'],
                            method='harmony', ref_species='human')   # 之后 .fit()
```

### RNA Velocity（轨迹前置）
```python
# ⭐ ov.single.velocity 是 AnnData-first 包装：结果写进 adata，返回同一个 AnnData
adata = ov.single.velocity(adata)                    # 默认 method='dynamo'（本机 sc 未装）
adata = ov.single.velocity(adata, method='scvelo')   # 或 'latentvelo' / 'graphvelo' / 'regvelo'（regvelo 在独立 env）
# 注意：velocity 需要 spliced/unspliced counts（velocyto 或 kb-python 产出）
```

### AUCell（SCENIC 配套富集）
```python
# ⚠️ ov.single.aucell 的 signatures 必须是 pyscenic / ctxcore 的 Regulon 对象（带 .name、可 len()）；
#    传 dict[str, list] 会报 'str' object has no attribute 'name'。普通基因集字典用 decoupler 的 dc.mt.aucell（st env）
auc_mtx = ov.single.aucell(exp_mtx=pd.DataFrame(adata.X.toarray(), index=adata.obs_names, columns=adata.var_names),
                           signatures=regulons, auc_threshold=0.05, num_workers=1)
# ⚠️ 多进程 worker 在脚本/notebook 里会失败：给 num_workers=1，或把调用放进 if __name__ == '__main__'
# 结果：DataFrame，行=细胞，列=regulon
```
