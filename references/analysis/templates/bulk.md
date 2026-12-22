# Bulk RNA-seq 分析

> **本文件 = 可执行代码模板层**（怎么调 API，照抄并按数据改造）。方法选型与"为什么"见知识层：[`../decision_guide.md`](../decision_guide.md)（生物学问题→方法）、[`../analysis_flow.md`](../analysis_flow.md)（结果→下一步）。执行警告（参数名/顺序/obsm key）就在代码注释里，随片段一起拷贝。
> 2026-12-22 按 omicverse 2.5.0 用合成数据真跑核对；带 ⚠️ 的注释都是实测到的行为。标注「本机未装」的调用在 sc 环境会 ImportError，装包需用户许可。

## Bulk 分析

### Batch correction + DE
```python
# ⭐ Bulk 批次校正：本机未装 `combat` 包，此调用未实测（装后先跑一遍确认校正值落在哪个 layer / obsm）
ov.bulk.batch_correction(adata, batch_key='batch', key_added='batch_correction')
# 校正后再做 DE；DE 的统计单位是样本，配对/区组设计写进设计矩阵
```

### 差异表达（pyDEG）
```python
# count_df：行=基因, 列=样本, 值=整数 counts（AnnData 是样本×基因，要转置）
count_df = adata.to_df().T
group1 = adata.obs_names[adata.obs['condition'] == 'Disease'].tolist()
group2 = adata.obs_names[adata.obs['condition'] == 'Control'].tolist()

deg = ov.bulk.pyDEG(count_df)
res = deg.deg_analysis(group1=group1, group2=group2, method='DEseq2')   # 返回 DataFrame，同时存 deg.result
deg.foldchange_set(fc_threshold=1.5, pval_threshold=0.05)                # 在 result 上加 sig 列
deg.result.head()      # baseMean / log2FoldChange / lfcSE / stat / pvalue / padj / qvalue / sig
deg.plot_volcano(...)
# ⚠️ 顺序不能反：foldchange_set 依赖 deg_analysis 生成的 result；DEseq2 路径前不要调 normalize()
#    （会报 "The count matrix should only contain integers"）
# 非 count 路径：deg.normalize() → deg.deg_analysis(group1, group2, method='ttest')
# 每组 ≥3 生物学重复；方法名是 method='DEseq2'，group1/group2 是样本名列表
```

### 富集 + GSEA
```python
# geneset_prepare 联网取 Enrichr 库（auto_download=True），落盘到 ./genesets/
pathway_dict = ov.utils.geneset_prepare('GO_Biological_Process_2023', organism='Human')
enr = ov.bulk.geneset_enrichment(gene_list=up_genes, pathways_dict=pathway_dict, organism='Human')
ov.bulk.geneset_plot(enrich_res=enr)   # 收富集结果 DataFrame，不是 adata

# GSEA：gene_rnk 是 ranked DataFrame（索引=基因名，一列打分）
rank_df = pd.DataFrame({'score': scores}, index=gene_names)
gsea = ov.bulk.pyGSEA(gene_rnk=rank_df, pathways_dict=pathway_dict, organism='Human')   # 只存输入，不计算
res = gsea.enrichment(pval=0.05, seed=112)      # ⚠️ 这一步才跑 GSEA，返回过滤后的 DataFrame（也在 gsea.enrich_res）
gsea.plot_gsea(term_num=0)                      # 单个 term 的 running-sum 曲线
gsea.plot_enrichment(num=10)
# 可调：permutation_num（默认 1000）、processes（多进程不可复现，=1 最稳）
```

### 共表达网络
```python
# powers 是软阈值候选列表（默认 1–30 扫描），不是单个数字
ov.bulk.pyWGCNA(anndata=adata, networkType='signed', powers=list(range(1, 11)))   # 数据走 anndata=；networkType（非 method）
```

### 其他 Bulk 工具
```python
# geneset_plot_multi：多组富集结果合并可视化；colors_dict 必填（{组名: 颜色}）
ov.bulk.geneset_plot_multi(enr_dict, colors_dict, num=10)

# pyPPI：蛋白互作网络（联网查 STRING）
ov.bulk.pyPPI(gene=gene_list, species=9606, gene_type_dict={}, gene_color_dict={}, score=0.4)
# species=NCBI 分类 id（human 9606 / mouse 10090）；gene_type_dict/gene_color_dict 必填；阈值是 score（非 score_thresh）

# deseq2_normalize：DESeq2 归一化（size factor）；收 DataFrame（行=样本），返回同形状 DataFrame
adata.X = ov.bulk.deseq2_normalize(adata.to_df())
```
