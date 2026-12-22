# 工具注册表（Tool Registry）

> 本文件是 cns-bio-pilot 所有可调用工具的统一索引。执行者（主智能体自身或任意子智能体）读这一个文件就知道"有哪些工具、每个工具怎么用"。
> verified = 已用真实数据测试通过；unverified = 未测试或依赖外部环境。
> 每个条目带一行 `example`（最常见调用）；全部参数以 `scripts/cns_style/` 的 docstring 与 `inspect.signature` 为准。选哪种图看 `references/figure_guide.md` §0。

## 绘图工具（scripts/cns_style/ 包，plot_* 统一入口）

### plot_umap | category: plotting | verified ✅
- **inputs**: adata(AnnData), color(str, obs列), basis='X_umap'
- **example**: `plot_umap(adata, color='celltype', save='A_umap')`  # basis='X_tsne' 换 tSNE；labels=True 加 on-plot 标注
- **outputs**: PDF 到 panels/ + notebook 内显示
- **路由**: ov.pl.embedding 优先 → mpl scatter 兜底
- **规则**: `references/rules.md` §5；(统一入口) (save_panel) (finalize)
- **机检**: finalize_figure 内置

### plot_volcano | category: plotting | verified ✅
- **inputs**: de(DataFrame), pval_name='padj', fc_name='log2FC'
- **example**: `plot_volcano(de, save='B_volcano')`  # de 列 padj/log2FC；annotate_top=10；sig_pval/sig_fc 可调
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.volcano 优先 → mpl 三色兜底（up+down 都标注）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_dotplot | category: plotting | verified ✅
- **inputs**: adata(AnnData), var_names(list), groupby='celltype', standard_scale='var'
- **example**: `plot_dotplot(adata, var_names=markers, groupby='celltype', save='C_dotplot')`
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.dotplot 优先 → mpl scatter 矩阵兜底（含 size legend）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_violin | category: plotting | verified ✅
- **inputs**: adata(AnnData), keys(str/list, obs/var 列), groupby='celltype'
- **example**: `plot_violin(adata, keys=['GENE1','GENE2'], groupby='celltype', save='D_violin')`
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.violin 优先（交替背景+wilcox）→ mpl 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_heatmap | category: plotting | verified ✅
- **inputs**: adata(AnnData), var_names(list), groupby='celltype', z_score=0
- **example**: `plot_heatmap(adata, var_names=genes, groupby='celltype', save='E_heatmap')`
- **outputs**: PDF 到 panels/
- **路由**: sns/scanpy（ov 无独立函数），Z-score per row + 注释条
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_spatial | category: plotting | verified ✅
- **inputs**: adata_sp(AnnData spatial), color(str)
- **example**: `plot_spatial(adata_sp, color='Gene', save='F_spatial')`  # scale bar 自动；colorbar 横置
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.plot_spatial / sq.pl.spatial_scatter 优先 → mpl scatter 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_bar | category: plotting | verified ✅
- **inputs**: props(DataFrame 或 adata+groupby 自动算比例), groupby=None, celltype_col='celltype'
- **example**: `plot_bar(props_df, save=...)` 或 `plot_bar(adata, groupby='celltype', save=...)`  # 每样本点 + 95% CI
- **outputs**: PDF 到 panels/
- **路由**: mpl（ov 无），带 95% CI error bars + per-sample dots
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_enrichment | category: plotting | verified ✅
- **inputs**: enr(DataFrame), top_n=15, term_col='Term', fdr_col='FDR', count_col='Gene_count'
- **example**: `plot_enrichment(enr_df, save=..., top_n=15)`  # enr 列 Term/FDR/Gene_count
- **outputs**: PDF 到 panels/
- **路由**: mpl barh，-log10(FDR) 降序，条右标 gene count
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_lr_bubble | category: plotting | verified ✅
- **inputs**: pair_labels(list), pathway_labels(list), sizes(array), mean_expr(array)
- **example**: `plot_lr_bubble(pair_labels, pathway_labels, sizes, mean_expr, save=...)`
- **outputs**: PDF 到 panels/
- **路由**: mpl bubble，size=-log10(p)、color=mean expr，pair×pathway 矩阵
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_feature_matrix | category: plotting | verified ✅
- **inputs**: adata(AnnData), genes(list), basis='X_umap', ncols=3
- **example**: `plot_feature_matrix(adata, genes, save=..., ncols=3)`  # 共享 vmax=p99 + 单一色条
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.embedding 多 color 优先 → mpl 多 subplot 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_paga | category: plotting | verified ✅
- **inputs**: adata(AnnData, 含 paga), threshold=0.05, color=None
- **example**: `plot_paga(adata, save=..., threshold=0.05)`  # 前置 sc.tl.paga
- **outputs**: PDF 到 panels/
- **路由**: sc.pl.paga 优先 → mpl+networkx 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_ccc | category: plotting | verified ✅
- **inputs**: weight_matrix(DataFrame, N×N 方阵), layout='chord'|'network'
- **example**: `plot_ccc(weight_mat, layout='chord'|'network', save=...)`  # 通讯图统一入口
- **outputs**: PDF 到 panels/
- **路由**: layout='chord' → plot_chord（ov.pl.CellChatViz 优先 → mpl+networkx）；layout='network' → plot_ccc_network（力导向）
- **对齐 ov**: ov.pl.ccc_network_plot(plot_type='chord'/'diff_network')
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_chord | category: plotting | verified ✅（plot_ccc layout='chord' 的实现）
- **inputs**: weight_matrix(DataFrame, 细胞对×通路)
- **example**: `plot_chord(weight_matrix, labels=..., save=...)`  # ≤8 节点
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.CellChatViz 优先 → mpl+networkx 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_pseudotime | category: plotting | verified ✅
- **inputs**: adata(AnnData), genes(list), pseudotime_col='pseudotime', frac=0.3
- **example**: `plot_pseudotime(adata, genes, save=...)`  # 前置：obs['pseudotime'] 已算好；LOESS 曲线 + CI 带
- **outputs**: PDF 到 panels/
- **路由**: mpl LOESS 平滑 + 95% CI 带
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_cellproportion | category: plotting | verified ✅
- **inputs**: adata(AnnData), groupby='condition', celltype_col='celltype'
- **example**: `plot_cellproportion(adata, groupby='sample', save=...)`  # stacked；legend 默认开
- **outputs**: PDF 到 panels/
- **路由**: ov.pl.cellproportion 优先 → mpl stacked bar 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_de_scatter | category: plotting | verified ✅
- **inputs**: de_dict(dict, 组别→DE 表), pval_name='padj', fc_name='log2FC'
- **example**: `plot_de_scatter({'13w': de13, '19w': de19}, save=...)`  # 多时点替代火山图
- **outputs**: PDF 到 panels/
- **路由**: mpl（ov 无）；多时点/多组时替代火山图，x=组别 y=logFC
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_spatial_ccc | category: plotting | verified ✅
- **inputs**: adata_sp(AnnData spatial), ligand(str), receptor(str), niche_col=None
- **example**: `plot_spatial_ccc(adata_sp, ligand, receptor, save=...)`  # 双面板配受体共表达
- **outputs**: PDF 到 panels/
- **路由**: mpl 双面板（ligand/receptor 空间共表达，共享 colorscale）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_milo | category: plotting | verified ✅
- **inputs**: milo_result(DataFrame, 含 Population/logFC/SpatialFDR), test_col='SpatialFDR', logfc_col='logFC', sig_threshold=0.1
- **example**: `plot_milo(milo_result, save=...)`  # SpatialFDR 着色
- **note**: 直接 mpl beeswarm（ov.pl.compare_groups 只返回统计表，不画图）。抖动点未固定种子——同一数据两次出图不逐像素一致（2026-12-22 渲染回归实测）
- **outputs**: PDF 到 panels/
- **路由**: mpl beeswarm（ov 无），KNN 节点 logFC 按 population 分组
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_signaling_heatmap | category: plotting | verified ✅
- **inputs**: comm_scores(DataFrame, 行=cell type, 列=pathway), mode='outgoing'
- **example**: `plot_signaling_heatmap(comm_scores, save=...)`  # outgoing/incoming；celltype×pathway
- **outputs**: PDF 到 panels/
- **路由**: mpl（ov 无），outgoing/incoming 通讯强度热图
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_distance_distribution | category: plotting | verified ⚠️
- **inputs**: adata_sp(AnnData spatial), group_a/group_b(str 或 bool mask), groupby, spatial_key, n_perm=100
- **example**: `plot_distance_distribution(adata_sp, group_a='VIC', group_b='EC', save=...)`  # 需 obsm['spatial']
- **outputs**: PDF 箱线图 + 置换检验 p 值标注
- **路由**: mpl + scipy cKDTree（最近邻距离），置换检验双侧经验 p
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_nhood_enrichment | category: plotting | verified ⚠️
- **inputs**: adata_sp(AnnData spatial, 需 obsp['spatial_connectivities']), cluster_key='celltype'
- **example**: `plot_nhood_enrichment(adata_sp, cluster_key='niche', save=...)`  # 需先跑 spatial_neighbors
- **outputs**: PDF 邻域富集热图（z-score, */** 显著标注）
- **路由**: squidpy.gr.nhood_enrichment 优先 → mpl 手动共邻计数兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_colocalization | category: plotting | verified ⚠️
- **inputs**: adata_sp(AnnData spatial), var_x/var_y(基因名或 obs 比例列), method='spearman', groupby
- **example**: `plot_colocalization(adata_sp, var_x='lig', var_y='rec', save=...)`  # >5000 点自动 hexbin
- **outputs**: PDF 共定位散点（ρ + p 标注，>5000 点自动 hexbin）
- **路由**: mpl（ov 无），scipy.stats spearmanr/pearsonr
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_enrichment_scatter | category: plotting | verified ⚠️
- **inputs**: enr_df(DataFrame, GO/KEGG/GSEA), x='GeneRatio', y='FDR', size='Count', color='FDR', top_n=15
- **example**: `plot_enrichment_scatter(enr_df, save=...)`  # GeneRatio/FDR/Count 气泡
- **outputs**: PDF 富集气泡散点（5 维：x/y/size/color/term 标注）
- **路由**: mpl（ov 无），-log10(FDR) 降序取 top_n 标通路名
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_ccc_network | category: plotting | verified ⚠️（plot_ccc layout='network' 的实现）
- **inputs**: weight_matrix(N×N 方阵/DataFrame, 互作强度), labels, layout='fr'|'circle'|'spring', edge_threshold=0.1, node_size_scale=500
- **example**: `plot_ccc(weight_mat, layout='network', save=...)`  # >8 节点时替代 chord
- **outputs**: PDF 力导向互作网络图（节点=细胞类型/模块，大小∝加权度，边 alpha/lw∝权重）
- **路由**: mpl + networkx（nx.spring_layout FR 算法 / nx.circular_layout），CoVarNet Nature 2025 gr.igraph_global 风格
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；非方阵/labels 长度不符 → ValueError

### plot_deconv_pie | category: plotting | verified ⚠️
- **inputs**: adata_sp(AnnData spatial, 需 obsm['spatial']), prop_cols=None(自动检测 prop/frac/flashdeconv_ 数值列), cluster_key, max_spots=500
- **example**: `plot_deconv_pie(adata_sp, save=...)`  # 每 spot 微型饼；>6 类聚合 Other
- **outputs**: PDF per-spot 去卷积饼图网格（图例外置右侧；>6 类聚合 <5% 为 'Other'）
- **路由**: mpl patched.Wedge 手绘扇形（Redeconve Nat Commun 2023 spatial.piechart 风格）；cluster_key 时 scatter 着色
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；无数值比例列 → ValueError

### plot_raincloud | category: plotting | verified ✅
- **inputs**: data(tidy DataFrame 或 AnnData: x=分组列, y=数值列), order=None, colors=None, test='mwu'(参照组括号), ref=None, kde_min_n=5, show_n=False
- **example**: `plot_raincloud(df, x='group', y='value', test='mwu', ref='ctrl', save=...)`  # 单细胞先聚合到样本级
- **outputs**: PDF 云雨图（半小提琴+白底箱线+雨点；小组自动退化箱线+雨点）
- **路由**: mpl 直绘（plots_stats；fetal_heart mHeart 外部验证回灌）；单细胞必须先聚合到样本级
- **规则**: `references/rules.md` §5；(样本级聚合)
- **机检**: finalize_figure 内置

### plot_slope | category: plotting | verified ✅
- **inputs**: data(wide: index=实体,columns=组 | tidy+entity/group/value 三列), top_n=8, order=None, emphasize=None, label_deltas=True, gap_pt=12
- **example**: `plot_slope(df, entity_col='celltype', group_col='stage', value_col='frac', save=...)` 或 wide（index=实体，columns=组）
- **outputs**: PDF 斜率图（无图例，端点 direct_label 防撞+Δ；emphasize 加粗置顶）
- **路由**: mpl 直绘（plots_stats；fetal_heart movers/trajectories 回灌）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；<2 组 → ValueError

### plot_stats_dotplot | category: plotting | verified ✅（2026-10-09 冒烟：1D/2D/NaN 行/双统计量环/星号/色标）
- **inputs**: data(DataFrame), entity_col, value_col, group_col=None(进 2D 点矩阵), size_col=None(径编码,默认|value|), value2_col=None(空心环第二统计量), order/group_order=None, cmap='RdBu_r', center=0, star_col=None(p 值→星), show_values=False, save=...
- **example**: `plot_stats_dotplot(df, entity_col='module', value_col='rho', save=...)`  # group_col='TF' 进 2D 点矩阵；star_col='p'
- **outputs**: PDF/PNG 统计量 dotplot——1D 每实体一行按值排序；2D 实体×分组点矩阵；发散色标+右 colorbar+NaN 灰短横占位+双统计量图例
- **路由**: mpl 直绘（plots_stats.py §20.20）；**多实体单统计量的默认入口**（2026-10 频率校准取代棒棒糖首选位）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_lollipop | category: plotting | verified ✅ ⚕域限定（默认→plot_stats_dotplot）
- **inputs**: data(DataFrame), label_col, value_col, value2_col=None(第二统计量空心点), pval_col=None, tag_col=None, ref_line=None, null_band=None(置换零带)
- **example**: `plot_lollipop(df, label_col='term', value_col='nes', save=...)`  # null_band=置换零带；默认改用 plot_stats_dotplot
- **outputs**: PDF 发散棒棒糖（实心=主统计量+空心=第二统计量；灰底零带+斜体注释）
- **路由**: mpl 直绘（plots_stats；fetal_heart hdWGCNA module-trait 回灌）。**仅用户点名或双统计量+置换零带同面板时使用**——空转/机制页首选 plot_stats_dotplot（2026 顶刊 ST 0/13）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_qc_cards | category: plotting | verified ✅
- **inputs**: metrics(DataFrame: index=样本, 列=数值指标), covariate=None(首列渐变色块如 GA), covariate_label=None, formats=None, highlight=None
- **example**: `plot_qc_cards(metrics_df, covariate=pd.Series(ga_by_sample, index=metrics_df.index), save=...)`  # index=样本，列=指标；covariate 是与 index 对齐的数值 Series（如供体 GA），不是列名
- **outputs**: PDF 样本×指标条形卡片（行=样本、数值直标+列顶范围；highlight 整行红底纹）
- **路由**: mpl 直绘（plots_stats；fetal_heart 15 供体 QC 面板回灌）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_trend_grid | category: plotting | verified ✅
- **inputs**: data(tidy: by/x/y 三列 + 可选 size_col/stat_col/pval_col), ncols=4, fit='ols'|'lowess'|None, highlight=None, shared_ylim=None
- **example**: `plot_trend_grid(df, x='GA', y='score', by='celltype', save=...)`  # 点径∝n_cells；标题内嵌 ρ
- **outputs**: PDF 样本级小倍数趋势（点径∝n_cells；标题内嵌 ρ+星；小倍数替代面条图）
- **路由**: mpl 直绘（plots_stats；fetal_heart program×donor 趋势回灌）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_spatial_zoom | category: plotting | verified ✅
- **inputs**: adata_sp(AnnData), color(obs 列或数组), threshold_pct=90(高信号取框), vmax='p98', unit_per_um=None, spot_units=None, coords_key='spatial'
- **example**: `plot_spatial_zoom(adata_sp, color='VIC', save=...)`  # 自动取框 + inset 红框
- **outputs**: PDF IF 风格空间放大图（自动取框+inset 红框定位；窗外浅灰 context；比例尺自适应）
- **路由**: mpl 直绘（plots_spatial；fetal_heart VIC zoom/maps 回灌）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_radar | category: plotting | verified ✅
- **inputs**: values((n_series × n_axes) array/DataFrame), axis_labels(list), series_names=None, axis_ranges=None({轴名:(lo,hi)}，异量纲轴必须显式传；缺省按各轴数据 min/max), colors=None
- **example**: `plot_radar(values, axis_labels, axis_ranges=[(0, 100), (0, 1)], save=...)`  # 每辐条独立量程；≤3 系列
- **outputs**: PDF 多尺度雷达图（每辐条按自身量程归一化 → 异量纲多指标方法/整合基准对比一图比完）
- **路由**: mpl 手绘 polar（ov 无）；grid off 后手绘辐条+外环，spoke 标签按 |sin| 加 offset 防挤
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置（save_panel 收尾）；values 非二维/axis_labels 数量不符 → ValueError

### plot_sankey | category: plotting | verified ✅
- **inputs**: flows(DataFrame 转移矩阵: index=source, columns=target, 值=流量——PAGA/CellRank 转移概率、OT 转变矩阵、治疗前后计数), order_top/order_bottom=None, min_flow=0.0(占总流量比，去毛刺)
- **example**: `plot_sankey(flows_df, save=..., min_flow=0.02)`  # index=source，columns=target
- **outputs**: PDF 两阶段 alluvial（节点+贝塞尔 ribbon，ribbon 按 source 着色）
- **路由**: mpl Path/CURVE4 手绘（plots_domain.py；15 领域调研中频图型：肾/心/衰老/发育命运流）；≥3 阶段拆多个两阶段面板
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；流量全 0 → ValueError

### plot_cnv_heatmap | category: plotting | verified ✅
- **inputs**: cnv(DataFrame 细胞×基因, 值=inferCNV/copyKAT expr), chrom=None(与 columns 对齐的染色体标签), groups=None(与 index 对齐的分组→左侧色条), vmin/vmax=-1.5/1.5
- **example**: `plot_cnv_heatmap(cnv_df, chrom=pd.Series(chrom, index=cnv_df.columns), groups=pd.Series(grp, index=cnv_df.index), save=...)`  # chrom 与列对齐、groups 与行对齐的 Series；行先按分组排好
- **outputs**: PDF inferCNV 式热图（染色体白线分隔+顶注+分组色条；DIVERGING 0=白红=扩增蓝=缺失）
- **路由**: mpl imshow（plots_domain.py；肿瘤 ~40% 论文/血液克隆演化标配）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；分组色条走 to_rgba 数组

### plot_axis_gradient | category: plotting | verified ✅
- **inputs**: data(tidy DataFrame), x(轴坐标: 距离µm/zone 位置/皮层深度), y(信号), hue(信号名), norm='each'|'global'|None(每信号 min-max 归一是 zonation 标准形态), window=0.1, landmark=True(x=0 解剖标志虚线)
- **example**: `plot_axis_gradient(df, x='dist_um', y='signal', hue='gene', save=...)`  # norm='each'
- **outputs**: PDF 梯度曲线+分位带（LOWESS 优先 statsmodels，滑窗中位兜底；>4000 点自动降密度）
- **路由**: mpl（plots_domain.py；跨领域通用：肝 zonation/肾皮质-髓质轴/病理共定位距离/肿瘤边界带/母胎界面分箱）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_clone_expansion | category: plotting | verified ✅
- **inputs**: clone_df(每行=克隆×分组记录含 size；或每细胞一行自动计数), clone_col, group_col, mode='composition'(大小分类堆叠柱: singleton/small/medium/large, bins 可调)|'track'(top_n 大克隆跨组折线), by='cells'|'clones'
- **example**: `plot_clone_expansion(clone_df, clone_col='clone', group_col='group', mode='composition', save=...)`  # mode='track' 看跨组折线
- **outputs**: PDF 克隆扩增图（免疫 TCR 三连图之一；track 端点 direct_label 防撞）
- **路由**: mpl（plots_domain.py；免疫/血液/感染克隆演化）
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置；mode 非法 → ValueError

## 校验脚本（4 个）

### postcheck.py | category: validation | verified ✅
- **inputs**: target(AnnData .h5ad / DE 表 .csv/.tsv / HTML / 代码文件 或目录), --type {adata,de,deconv,velocity,slides,code}, --lang
- **example**: `python scripts/postcheck.py de_results.csv --type de`  # 类型：adata / de / deconv / velocity / slides / code
- **outputs**: 检查报告（stdout），PASS/FAIL 逐项
- **路由**: scripts/postcheck.py，每步分析后跑
- **规则**: `references/rules.md` §5；及各级 postcheck 门禁
- **机检**: 内置断言（counts layer 存在性等）

### api_check.py | category: validation | verified ✅
- **inputs**: --package {omicverse, pertpy, ...}, --diff（installed vs compat.yaml）, --skill-dir
- **example**: `python scripts/api_check.py --diff`  # 装包或升级后：文档 API 是否还在、版本是否与 compat.yaml 一致
- **outputs**: 环境兼容性检查报告（stdout）
- **路由**: scripts/api_check.py，§0 Init 环境校验
- **规则**: `references/rules.md` §5；§5 compat.yaml 版本契约
- **机检**: 比对 compat.yaml 中 verified 版本

### qa_deck.py | category: validation | verified ✅
- **inputs**: pptx(output .pptx 路径)
- **example**: `python skills/presentation/scientific-slides/scripts/qa_deck.py deck.pptx`  # 几何：overflow / overlap / 字号
- **outputs**: QA 报告（stdout），逐项 check 结果
- **路由**: skills/presentation/scientific-slides/scripts/qa_deck.py
- **规则**: `references/rules.md` §5；演示文稿交付前 QA 门禁
- **机检**: 内置 check(pptx_path)

### validate_presentation.py | category: validation | unverified ⚠️
- **inputs**: filepath(PDF/PPTX/PPT/TEX), --duration/-d 分钟数, --quiet/-q
- **example**: `python skills/presentation/scientific-slides/scripts/validate_presentation.py deck.pptx --duration 15`  # 占位符泄漏 + 结构 + 时长
- **outputs**: 校验结果（slide 数与时长、文件大小、尺寸、PPTX 字号、Beamer 编译）
- **路由**: skills/presentation/scientific-slides/scripts/validate_presentation.py
- **规则**: `references/rules.md` §5；演示文稿交付前校验
- **机检**: 内置 PresentationValidator.validate()

## 渲染/组装（4 个）

### build_deck.py | category: rendering | unverified ⚠️
- **inputs**: outline(.json 大纲), -o/--output, --preset {cns-bio-light, ...}
- **example**: `python skills/presentation/scientific-slides/scripts/build_deck.py outline.json -o deck.pptx --preset cns-bio-light`
- **outputs**: .pptx 演示文稿
- **路由**: skills/presentation/scientific-slides/scripts/build_deck.py
- **规则**: `references/rules.md` §5；大纲→PPT 组装 variant 布局（title section figure-hero figure-dual split-compare 等）
- **机检**: 安全区域防重叠检查内置

### main.py | category: rendering | unverified ⚠️
- **inputs**: --input(1+ 个 panel 文件 PNG/JPG/TIFF/PDF), --output, --layout('2x3'/'3x2' 等), --dpi=300, --label-size, --padding
- **example**: `python skills/visualization/figure-production/scripts/main.py --input panels/A.pdf panels/B.pdf --output figure1.pdf --dpi 300`
- **outputs**: 组装后的多面板 figure（PDF/PNG）
- **路由**: skills/visualization/figure-production/scripts/main.py
- **规则**: `references/rules.md` §5；多 panel 拼合 + 自动标签
- **机检**: 无（输出可人工目检）

### generate_schematic.py | category: rendering | verified ✅
- **inputs**: --template({feedback_loop, flow, comparison, ...}), --params(JSON 或文件), -o/--output, --dpi=300
- **example**: `python skills/visualization/scientific-schematics/scripts/generate_schematic.py --template feedback_loop --params params.json -o model.png --dpi 300`
- **outputs**: 示意图 PNG/PDF
- **路由**: skills/visualization/scientific-schematics/scripts/generate_schematic.py
- **规则**: `references/rules.md` §5；模式化示意图生成
- **机检**: 无（输出可人工目检）

### build_report.py | category: rendering | verified ✅
- **inputs**: report.json（含 title/subtitle/sections[]，6 种 section type: summary/findings/figure/table/ledger/methods）
- **example**: `python skills/presentation/web-report/scripts/build_report.py report.json -o report.html`  # 自包含 HTML，图片 base64 内联
- **outputs**: 自包含 report.html（base64 内联图片，CSS 内联，无 JS，双击打开）
- **路由**: `python build_report.py report.json -o report.html`
- **依赖**: Python 标准库 + pymupdf（PDF→PNG，与 build_deck.py 一致）
- **规则**: `references/rules.md` §5；（交付门）+ 溯源标签 [实测] [文献] [推断]（rules §4）
- **机检**: 无（浏览器打开目检）

## 辅助函数（scripts/cns_style/ 包）

### save_panel | category: helper | verified ✅
- **inputs**: fig(matplotlib Figure), name(无扩展名), outdir='panels', journal=True, fmt='pdf', show=None
- **example**: `save_panel(fig, 'A_umap', fmt='png+pdf')`  # 每个面板的收尾；不手写 fig.savefig
- **outputs**: 面板文件到 outdir/ + stdout 打印路径
- **路由**: 统一 save 入口：finalize_figure → mkdir → savefig → close/display
- **规则**: `references/rules.md` §5；(save_panel) (finalize)
- **机检**: finalize_figure 强制内置

### finalize_figure | category: helper | verified ✅
- **inputs**: fig(matplotlib Figure), move_legend_right=True, check_overlap=True, check_rasterize=True
- **example**: `finalize_figure(fig)`  # save_panel 内置；手绘时 save 前显式调用
- **outputs**: 就地修正 fig（图例移右侧、重叠告警、栅格化告警）
- **路由**: 每个 savefig 前强制调用
- **规则**: `references/rules.md` §5；(finalize) 铁律 1 2
- **机检**: 自身即机检（text overlap + rasterize 检查）

### assert_anndata_keys | category: helper | verified ✅
- **inputs**: adata(AnnData), obs_cols=None, obsm_keys=None, var_names=None
- **example**: `assert_anndata_keys(adata, obs_cols=['celltype'], obsm_keys=['X_umap'])`
- **outputs**: 校验通过返回 None；缺失 raise ValueError（列出可用项）
- **路由**: 分析函数入口防御校验
- **规则**: `references/rules.md` §5；对标 ov-skills 防御校验模式
- **机检**: 纯校验，无图

### stamp_panel / assert_no_text_overlap / direct_label / layout_labels | category: helper | verified ✅（工具层四件套）
- **inputs**: stamp_panel(fig, letter, title, subtitle)；assert_no_text_overlap(fig)（raise 版验收门）；direct_label(ax, ys, texts, side, gap_pt)；layout_labels(fig, ax, texts)（bbox 斥力）
- **example**: `stamp_panel(fig, 'a', title, subtitle)`；`assert_no_text_overlap(fig)`（raise 版验收门）；`direct_label(ax, ys, texts, side='right')`；`layout_labels(fig, ax, texts)`
- **outputs**: 面板字母+版内标题 / 画布级重叠断言 / 端点标签像素级 stagger / on-plot 标签防撞
- **路由**: mpl 直绘（_layout/_save；fetal_heart 62+ 脚本固定开头+收尾组合回灌）
- **规则**: `references/rules.md` §5；(assert_no_text_overlap)
- **机检**: assert_no_text_overlap 自身即机检（raise）

### set_cns_style_journal | category: helper | verified ✅
- **inputs**: journal='generic'('nature'/'nature_double'/'science'/'cell'/'generic'), palette='morlandi'('okabe_ito')
- **example**: `set_cns_style_journal('nature')`  # 每个绘图脚本第一行
- **outputs**: 就地设置 rcParams（CNS 美学 + journal 尺寸/字体）
- **路由**: 脚本开头调用一次，替代 set_cns_style
- **规则**: `references/rules.md` §5；出刊尺寸规范
- **机检**: 无

### cohort_params | category: helper | verified ✅
- **inputs**: n_cells(int)
- **example**: `cohort_params(adata.n_obs)` → dict(point_size, alpha, figsize)
- **outputs**: dict(point_size, alpha, figsize)，按 cohort 规模映射
- **路由**: 绘图函数内部自动调用（大 cohort 自动降 size/alpha）
- **规则**: `references/rules.md` §5；大 cohort 可视化经验映射
- **机检**: 无

### ForbiddenCityBridge | category: helper | verified ✅
- **inputs**: 色名(str, 中文命名色，如 '霁蓝')；get(name) → hex
- **example**: `ForbiddenCityBridge().get('cinnabar')`；`palette_from_names(celltypes, color_names)`
- **outputs**: hex 色值；ov 可用则精确色，否则 fallback
- **路由**: ov.pl.ForbiddenCity() 命名色板桥，最小环境不崩溃
- **规则**: `references/rules.md` §5；命名色板统一入口
- **机检**: 无

### is_dark | category: helper | verified ✅
- **inputs**: hex_color(str), threshold=128
- **example**: `is_dark('#E64B35')` → True 用白字
- **outputs**: bool——luminance (0.299R+0.587G+0.114B) < threshold 为 True
- **路由**: 标签放在填充色之上时选字色（True→白字，False→黑字）
- **规则**: `references/rules.md` §5；标签在色块外侧（白底）时一律 NEAR_BLACK——白字白底不可见
- **机检**: 无

### alpha_ramp | category: helper | verified ✅
- **inputs**: hex_color(str), n(int), lo=0.25, hi=1.0
- **example**: `alpha_ramp('#88C0D0', 4)` → 首项最实
- **outputs**: 同一色相 n 个 RGBA，首项最实(hi)→末项最透明(lo)
- **路由**: 消融/组件对比——数据按"完整模型在前、消融越多越靠后"排列后直接 zip
- **规则**: `references/rules.md` §5；alpha 编码完整度 比多色更聚焦
- **机检**: 无

### focus_ramp | category: helper | verified ✅
- **inputs**: focus_hex(str), base_hex(str), n(int), lighten_step=0.11
- **example**: `focus_ramp(focus_hex, base_hex, 4)` → 第 0 项是焦点原色
- **outputs**: [focus_hex] + (n-1) 个逐步提亮的 base_hex（RGB 元组）
- **路由**: "本方法 vs 基线"柱图——焦点饱和、基线可辨识的单色渐褪（比全灰好在基线仍可指认）
- **规则**: `references/rules.md` §5；返回第 0 项即 focus_hex 原样
- **机检**: 无

### mark_events | category: helper | verified ✅
- **inputs**: ax, x, y, events(dict {x_value: label}), dy=0.06, fontsize=7, arrow_lw=0.6, color='#2E3440'
- **example**: `mark_events(ax, x, y, {3.5: 'treatment'})`  # 先 set_ylim
- **outputs**: 就地标注事件（白色描边光晕文字 + '-|>' 箭头，shrinkA=shrinkB=0）
- **路由**: 累计/趋势曲线标注时间点（给药、发病、模型发布）；label 中每个 '*' 抬高一个 dy*(ylim span)——手工防撞梯
- **规则**: `references/rules.md` §5；调用前先 set_ylim（函数要读 ax.get_ylim()）
- **机检**: 无

---

## 批次 2：omicverse API 对齐补充（15 个）

### plot_ridge | category: plotting | verified ✅
- **inputs**: adata(AnnData), keys(gene/list), groupby='celltype'
- **example**: `plot_ridge(adata, keys=genes, groupby='celltype', save=...)`  # overlap=0.6
- **outputs**: PDF 山脊图（多组分布叠放比较）
- **路由**: ov.pl.ridgeplot 优先 → mpl fill_betweenx 兜底
- **对齐 ov**: ov.pl.ridgeplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_boxplot | category: plotting | verified ✅
- **inputs**: adata(AnnData), keys(gene/list), groupby='celltype'
- **example**: `plot_boxplot(adata, keys=genes, groupby='celltype', save=...)`  # 抖动点 + 箱体
- **outputs**: PDF 箱线图+抖动点
- **路由**: ov.pl.boxplot 优先 → mpl boxplot+scatter 兜底
- **对齐 ov**: ov.pl.boxplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_kde | category: plotting | verified ✅
- **inputs**: data(DataFrame), x, y=None, hue=None
- **example**: `plot_kde(df, x='x', y='y', hue='group', save=...)`
- **outputs**: PDF 核密度估计图
- **路由**: ov.pl.kdeplot 优先 → mpl gaussian_kde 兜底
- **对齐 ov**: ov.pl.kdeplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_histplot | category: plotting | verified ✅
- **inputs**: data(DataFrame), x, hue=None, bins='auto'
- **example**: `plot_histplot(df, x='n_counts', hue='sample', save=...)`  # bins='auto'
- **outputs**: PDF 直方图
- **路由**: ov.pl.histplot 优先 → mpl hist 兜底
- **对齐 ov**: ov.pl.histplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_stripplot | category: plotting | verified ✅
- **inputs**: data(DataFrame), x, y, hue=None
- **example**: `plot_stripplot(df, x='group', y='value', save=...)`
- **outputs**: PDF 抖动散点图
- **路由**: ov.pl.stripplot 优先 → mpl scatter 兜底
- **对齐 ov**: ov.pl.stripplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_stackarea | category: plotting | verified ✅
- **inputs**: adata(AnnData), celltype_col='celltype', groupby='condition'
- **example**: `plot_stackarea(adata, celltype_col='celltype', groupby='GA', save=...)`  # 带内编号标签
- **outputs**: PDF 堆叠面积图（比例随变量变化）
- **路由**: ov.pl.cellstackarea 优先 → mpl stackplot 兜底
- **对齐 ov**: ov.pl.cellstackarea
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_bardotplot | category: plotting | verified ✅
- **inputs**: adata(AnnData), groupby, color(基因名/obs列)
- **example**: `plot_bardotplot(adata, groupby='celltype', color='Gene', save=...)`
- **outputs**: PDF 柱+点组合图
- **路由**: ov.pl.bardotplot 优先 → mpl bar+scatter 兜底
- **对齐 ov**: ov.pl.bardotplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_stacking_vol | category: plotting | verified ✅
- **inputs**: data_dict({条件: DE DataFrame}), color_dict=None
- **example**: `plot_stacking_vol({'ctrl': de_ctrl, 'ko': de_ko}, save=...)`
- **outputs**: PDF 堆叠火山图（多条件DE并排）
- **路由**: ov.pl.stacking_vol（无 mpl 兜底）
- **对齐 ov**: ov.pl.stacking_vol
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_upset | category: plotting | verified ✅
- **inputs**: sets(dict {名称: set/list}), top_n=30
- **example**: `plot_upset({'A': set_a, 'B': set_b, 'C': set_c}, top_n=30, save=...)`
- **outputs**: PDF UpSet 图（>3组交集）
- **路由**: ov.pl.upset（无 mpl 兜底）
- **对齐 ov**: ov.pl.upset
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_venn | category: plotting | verified ✅
- **inputs**: sets(dict {名称: set/list}, 2-4 组)
- **example**: `plot_venn({'A': set_a, 'B': set_b}, save=...)`  # 2-4 组
- **note**: ov.pl.venn 优先；omicverse 2.5+ 画 2/3 集合要求 matplotlib-venn（本机未装），此时自动退回 ov 自带的 venny4py 后端（椭圆、非面积比例，= 2.3.1 的画法）
- **outputs**: PDF Venn 图（≤4组交集）
- **路由**: ov.pl.venn（无 mpl 兜底）
- **对齐 ov**: ov.pl.venn
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_forest | category: plotting | verified ✅ ⚕临床/meta 域专用
- **inputs**: data(DataFrame), estimate, lower, upper, label, group=None
- **example**: `plot_forest(df, estimate='hr', lower='lo', upper='hi', label='study', save=...)`  # 仅临床 meta
- **outputs**: PDF 森林图（meta-analysis）
- **路由**: ov.pl.forest 优先 → mpl errorbar 兜底。**仅 meta-analysis/临床多队列效应量**；空转/机制/发育页禁用（同数据走 plot_stats_dotplot）
- **对齐 ov**: ov.pl.forest
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_regplot | category: plotting | verified ✅
- **inputs**: data(DataFrame), x, y, hue=None, fit='linear'
- **example**: `plot_regplot(df, x='x', y='y', fit='linear', save=...)`  # fit='lowess' 可选
- **outputs**: PDF 回归散点图（带拟合线）
- **路由**: ov.pl.regplot 优先 → mpl scatter+polyfit 兜底
- **对齐 ov**: ov.pl.regplot
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_ccc_heatmap | category: plotting | verified ⚠️
- **inputs**: adata(AnnData, 需 uns['liana_res']), plot_type='heatmap'
- **example**: `plot_ccc_heatmap(adata, plot_type='heatmap', save=...)`  # 需 uns['liana_res']
- **outputs**: PDF 通讯热图（CCC 强度多模式）
- **路由**: ov.pl.ccc_heatmap（无 mpl 兜底，需 liana 预计算）
- **对齐 ov**: ov.pl.ccc_heatmap(plot_type='heatmap'|'dot'|'tile')
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_pca_variance | category: plotting | verified ✅（cns_style 入口名；底层 ov 函数 `ov.pl.plot_pca_variance_ratio` 不同名）
- **inputs**: adata, n_pcs=30, ax=None, save=...
- **example**: `plot_pca_variance(adata, n_pcs=30, save=...)`
- **outputs**: PDF PCA 方差比柱+累计线双轴
- **路由**: ov.pl.plot_pca_variance_ratio 优先 → mpl bar 兜底
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置

### plot_hvg_scatter | category: plotting | verified ✅
- **inputs**: adata(AnnData)
- **example**: `plot_hvg_scatter(adata, save=...)`
- **outputs**: PDF HVG 均值-离散散点
- **路由**: ov.pl.highly_variable_genes_scatter 优先 → mpl scatter 兜底
- **对齐 ov**: ov.pl.highly_variable_genes_scatter
- **规则**: `references/rules.md` §5
- **机检**: finalize_figure 内置