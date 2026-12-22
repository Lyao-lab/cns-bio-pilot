# 注释 + 差异分析 + 富集 + 比例

> **本文件 = 可执行代码模板层**（怎么调 API，照抄并按数据改造）。方法选型与"为什么"见知识层：[`../decision_guide.md`](../decision_guide.md)（生物学问题→方法）、[`../analysis_flow.md`](../analysis_flow.md)（结果→下一步）。执行警告（参数名/顺序/obsm key）就在代码注释里，随片段一起拷贝。
> 2026-12-22 按 omicverse 2.5.0 用合成数据真跑核对；带 ⚠️ 的注释都是实测到的行为。标注「本机未装」的调用在 sc 环境会 ImportError，装包需用户许可。

### Marker + 注释
```python
# 结果在 adata.uns['rank_genes_groups']（wilcoxon）；默认 method='cosg' 写 uns['cosg_markers']
ov.single.find_markers(adata, groupby='leiden', method='wilcoxon')
# groupby 必需！默认 cosg（稀有群体更稳但慢）

# ⭐ 统一注释类（自动跑 CellTypist / SCSA / scMulan / MetaTiME / GPT4CellType / TOSICA）
obj = ov.single.Annotation(adata)
obj.annotate(method='scsa', tissue='heart', species='Human')   # → obs['scsa_prediction']
# ⚠️ method 之外的参数原样转给底层：scsa 转给 pySCSA（tissue= / species= / celltype= / target=）
#    tissuename= / speciename= 不是参数（2.5.0 会报 TypeError）
obj.annotate(method='celltypist')              # → obs['celltypist_prediction'] + obsm['celltypist_decision_matrix' / 'celltypist_probability_matrix']（本机未装 celltypist）
obj.annotate(method='MetaTiME', mode='table', resolution=8)   # → obs['MetaTiME_prediction']、obs['MetaTiME_major_prediction']（别名列默认 'MetaTiME'；本机未装 metatime）
# 其他 method：'gpt4celltype'（→ gpt4celltype_prediction）、'scMulan'（需先 obj.download_scmulan_ckpt()）、'TOSICA'
# SCSA 首次使用会下载 PySCSA 数据库（obj.download_scsa_db()）；本机 2026-12-22 所有镜像返回 403，需手动放库

# 旧 API（仍可用）：
ov.single.pySCSA(adata)             # 无参考，marker→自动注释
ov.single.AnnotationRef(adata, adata_ref=ref_adata, celltype_key='celltype')
# ref_adata 必须是 AnnData 对象（不是字符串）；方法链 .preprocess() → .train() → .predict()
```

```python
# 多方法交叉验证：分歧率=不确定度，关键类型必做
# Run ≥2 methods, build a cross-tab, inspect disagreement
adata.obs['anno_singleR'] = <SingleR labels>               # method 2（R 侧跑完写回）
import pandas as pd
pd.crosstab(adata.obs['celltypist_prediction'], adata.obs['anno_singleR'])
# Clusters with low agreement → label 'Unknown' or resolve with manual markers
```

### Ensemble 注释裁决（CellAgent 模式——多注释器 + 聚合 + 分歧人审）
```python
# ① ≥3 个独立注释器（覆盖不同原理：数据库投票 CellTypist / 参照映射 SingleR / LLM）
cols = ['celltypist_prediction', 'anno_singleR', 'gpt4celltype_prediction']
u = adata.obs[cols].nunique(axis=1)
agree = u.groupby(adata.obs['leiden'], observed=True).mean()   # ==1 全一致；==3 全分歧
# ② 裁决：三法一致 → 采纳；两法一致 → 采纳 + marker 抽查；全分歧 → 'Unknown' + 人审
# ③ 一致率 <0.7 的 batch 整体重审（可能是 QC/批次问题而不是注释问题）
# ⚠️ 注释器间共享数据库时不计为独立证据（CellTypist + SCSA 同源部分降权）
```

### Pseudobulk DE（发表口径）
```python
# ⭐ 快速探索：ov 封装的条件间 per-cell DE（method='wilcoxon' | 't-test' | 'memento-de'）
deg_obj = ov.single.DEG(adata, condition='condition', ctrl_group='Control', test_group='Disease', method='wilcoxon')
deg_obj.run(celltype_key='celltype', celltype_group=['FB'])
# run() 返回 None；结果在 deg_obj.adata_test.uns['rank_genes_groups']
# 注意：per-cell DE 只是快速探索；发表用 pseudobulk（下方）——pseudobulk 仍是金标准

# Step 1: 在一个细胞类型内按样本聚合
# ⚠️ sc.get.aggregate 指定 layer= 时结果存进同名 layer，pb.X 是空的（shape=()）
from scipy.sparse import issparse
pb = sc.get.aggregate(adata[adata.obs['celltype'] == 'FB'], by=['sample', 'condition'], func='sum', layer='counts')
X = pb.layers['counts']
X = X.toarray() if issparse(X) else np.asarray(X)
count_df = pd.DataFrame(X.T, index=pb.var_names, columns=pb.obs_names)   # 行=基因, 列='C1_Control'…, 值=整数 counts
group1 = pb.obs_names[pb.obs['condition'] == 'Disease'].tolist()
group2 = pb.obs_names[pb.obs['condition'] == 'Control'].tolist()

# Step 2: pyDEG（DEseq2 路径吃整数原始 counts）
# ⚠️ 顺序不能反：deg_analysis 生成 result，foldchange_set 在其上加 sig 列；先调 normalize() 会让 DEseq2 报
#    "The count matrix should only contain integers"
deg = ov.bulk.pyDEG(count_df)
res = deg.deg_analysis(group1=group1, group2=group2, method='DEseq2')   # 返回 DataFrame，同时存 deg.result
deg.foldchange_set(fc_threshold=1.5, pval_threshold=0.05)
deg.result.head()      # baseMean / log2FoldChange / lfcSE / stat / pvalue / padj / qvalue / sig
# 非 count 路径：deg.normalize() → deg.deg_analysis(group1, group2, method='ttest')

# ⚠️ 禁止 per-cell Wilcoxon 当 DE 报告（细胞级 n 是假的）；每组 ≥3 biological replicates
```

### 富集分析
```python
# geneset_prepare 联网取 Enrichr 库（auto_download=True），落盘到 ./genesets/
pathway_dict = ov.utils.geneset_prepare('GO_Biological_Process_2023', organism='Human')
result = ov.bulk.geneset_enrichment(gene_list=up_genes, pathways_dict=pathway_dict, organism='Human')  # ⚠️ organism 不是 org
# 返回 DataFrame：Gene_set / Term / Overlap / P-value / Adjusted P-value / Odds Ratio / Combined Score / Genes
ov.bulk.geneset_plot(enrich_res=result)   # 收富集结果 DataFrame，不是 adata
```

### 细胞比例/差异丰度
```python
# ⚠️ 禁止 chi-square/Fisher 检验比例（违反 compositional 约束）

# ⭐ ov 封装的差异丰度（内置 sccoda / milopy / milo）
dct_obj = ov.single.DCT(adata, condition='condition',
    ctrl_group='Control', test_group='Disease',
    cell_type_key='celltype', method='sccoda', sample_key='sample')
# 方法链 .run() → .get_results()；milo 路线要先做批次校正并给 use_rep='X_pca_harmony'
# 例：ov.single.DCT(adata, condition='condition', ctrl_group='Control', test_group='Disease',
#                   cell_type_key='celltype', method='milo', use_rep='X_pca_harmony')

# 可视化：两列都必须是 category dtype（字符串列会报 Can only use .cat accessor）
ov.pl.cellproportion(adata, celltype_clusters='celltype', groupby='condition', legend=True)
```

### 高级分析工具
```python
# SCENIC：转录因子调控网络（CNS 文章标配）；构造时就检查库文件（找不到报 No ranking databases found）
scenic = ov.single.SCENIC(adata, db_glob='cytolambda.db', motif_path='motifs.tbl',
                          n_jobs=8, species='human')

# CNV：拷贝数变异推断（肿瘤研究标配）；构造后要 .run()
# 本机未装 pycopykat / pyinfercnv；默认 method='copykat'、genome='hg20'（CopyKAT 对 GRCh38 的叫法）
cnv = ov.single.CNV(adata, method='infercnv', genome='hg38')

# Augur：细胞类型优先级排序；没有 predict()，用 run()；结果在 augur.result（dict）
augur = ov.single.Augur(adata, label_col='condition', cell_type_col='celltype').run(n_subsamples=50)

# MetaCell：元细胞分析；方法 .train() / .fit()
mc = ov.single.MetaCell(adata, method='seacells', use_rep='X_pca', n_metacells=250)

# Milo：Milo 差异丰度（独立类；make_nhoods → count_nhoods → da_nhoods）
milo = ov.single.Milo()

# CellVote：投票法整合多个注释结果（scsa_anno / gpt_anno / popv_anno / … → .vote()）
cv = ov.single.CellVote(adata)
```

### Celltype annotation transfer（跨数据集注释迁移）
```python
# 参考方式（reference-based annotation）：
obj = ov.single.Annotation(adata)
obj.annotate(method='scsa', tissue='heart', species='Human')
ov.single.AnnotationRef(adata, adata_ref=ref_adata, celltype_key='celltype')
# scanpy ingest 方式（经典）：ref_adata 必须先算好 PCA / neighbors / UMAP，否则报
# "There is no neighbors data in adata.uns['neighbors']"
sc.tl.ingest(adata, ref_adata, obs='celltype')
```
