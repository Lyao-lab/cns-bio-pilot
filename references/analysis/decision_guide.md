# 生物学问题 → 分析方法决策表

> 本表是"用户描述一个生物学假设/问题 → 该用哪个分析方法"的决策指南。
> 与 figure_guide §0.1（数据→图型）互补：那张表解决"画什么图"，本表解决"做什么分析"。
> **使用方式**：agent 面对用户的生物学问题时，先查本表找到方法，再去对应子模块查代码模板。

## 0. 分析主干：先判断走哪条路线

提炼自 29 篇 IF>15 空转/单细胞文章。单时间点有 scRNA + 空转 → A/B/C；多时间点 → D；图谱或梯度数据 → E。可组合（A + D = 多时间点 scRNA 发现 + 空间验证）。

| 链 | 适用 | 核心流程 |
|---|---|---|
| **A** scRNA 发现 → 空间验证 | scRNA 先发现候选细胞/通路 | scRNA 聚类/轨迹 → 去卷积/映射确认位置 → LR 空间共定位 → 功能验证 |
| **B** 空间发现 → scRNA 找机制 | 空转里发现独特 niche/边界/梯度 | ST domain/niche → 回 scRNA 找细胞身份与通路 → 类型特异功能验证 |
| **C** 多尺度 → 全局架构 | 空间多组学 | 局部微环境 → 状态对 → 全局架构 → 归因 + 反例 |
| **D** 时空联合 | 多时间点/阶段（发育、进展） | 时空联合建模（moscot）→ 连续轨迹 → 时空动态 |
| **E** 连续组织轴 | atlas / 梯度 | 连续组织轴投射 → 梯度量化 → 跨样本保守性 |

主角细胞的选择：比例变化大 / DE 最丰富 / 轨迹分叉所在 / 空间信号最强 / 有转化价值的那个；20+ 类型里通常只有 1–2 个。空间的四种验证模式：去卷积确认存在、共定位确认邻近、梯度确认梯度、niche 确认微环境——只做投影不给 mapping score 不算验证。故事什么时候锁定：≥1 条假设 supported + 逻辑链无漏洞 + 研究者同意。

## 1. 细胞身份与注释

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 我的细胞有哪些类型？ | Marker 检测 → 自动注释 → 人工验证 | `find_markers` → `Annotation` → dotplot/violin | [sc_annotation.md](templates/sc_annotation.md) | auto-annotation 后必须 marker 人工验证 |
| 这个 cluster 是什么细胞？ | Marker 查注释 | `find_markers` → `pySCSA/CellTypist/Annotation` | [sc_annotation.md](templates/sc_annotation.md) | 无 marker 的 cluster 标 Unknown 不硬凑 |
| 恶性 vs 正常细胞怎么区分？ | CNV 推断 | `ov.single.CNV(method='infercnv', genome='hg38')` | [sc_annotation.md](templates/sc_annotation.md) | 需要正常细胞（如免疫/内皮）作参照基线 |
| 两个数据集的注释能对齐？ | 注释迁移 | `AnnotationRef` / `scanpy ingest` / `CellVote` | [sc_annotation.md](templates/sc_annotation.md) | 迁移后检查 transfer quality（mapping score）|

## 2. 细胞状态与动态

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 细胞的发育轨迹是什么？ | 轨迹推断 | `TrajInfer(method='palantir')` → `PseudotimeFate.fit()` | [sc_downstream.md](templates/sc_downstream.md) | ⚠️ 禁止用 UMAP 形状论证轨迹方向（Chari & Pachter 2023）|
| 哪个转录因子驱动命运转变？ | GRN + 轨迹 | `SCENIC` → `AUCell` → `PseudotimeFate.fit_lineage_trends` | [sc_annotation.md](templates/sc_annotation.md) + [sc_downstream.md](templates/sc_downstream.md) | TF-target 数据库要匹配物种 |
| RNA 速度支持轨迹方向吗？ | Velocity | `ov.single.velocity` → velocity embedding → 与 PAGA 对比 | [sc_downstream.md](templates/sc_downstream.md) | velocity 需要 spliced/unspliced counts |
| 哪个 branch 的基因动态变化最大？ | 轨迹基因动态 | `PseudotimeFate.fit_lineage_trends` → `dynamic_trends/heatmap` | [sc_downstream.md](templates/sc_downstream.md) | 轨迹论文的"证据图"永远是这个 |

## 3. 细胞间相互作用

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 哪些细胞类型在互相通讯？ | CCC 强度排序 | `run_liana(rank_aggregate)` → `ccc_heatmap` / `ccc_network_plot` | [sc_downstream.md](templates/sc_downstream.md) | 措辞用"associated with"不用"regulates" |
| 哪个通路驱动通讯？ | CCC 通路层面 | `ccc_stat_plot(plot_type='pathway')` → pathway 贡献 | [sc_downstream.md](templates/sc_downstream.md) | pathway 级别是聚合推断，不如 LR 对精确 |
| 配受体对的方向是什么？ | LR 方向性 | `ccc_network_plot(plot_type='chord')` → sender/receiver | [sc_downstream.md](templates/sc_downstream.md) | chord ≤8 类型，>8 用 network |
| 空间里的 CCC 和单细胞一致吗？ | 空间 CCC | `Cal_Spatial_Net` → `COMMOT` → 与 LIANA 对比 | [spatial.md](templates/spatial.md) | 空转 CCC 需共定位证据，纯数据库打分退潮 |

## 4. 条件间差异

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 疾病 vs 正常哪些基因差异表达？ | Pseudobulk DE | `sc.get.aggregate(sample×celltype)` → `pyDEG` → volcano | [sc_annotation.md](templates/sc_annotation.md) | ⚠️ 必须 pseudobulk！per-cell DE 假阳性膨胀 |
| 哪些细胞类型在疾病中比例变化？ | 差异丰度 | `DCT(method='sccoda/milopy')` → beeswarm/stacked | [sc_annotation.md](templates/sc_annotation.md) | 比例数据禁 chi-square/Fisher；需 ≥3 重复 |
| 多个时间点的 DE 模式是什么？ | 多条件 DE | `DEG per condition` → `stacking_vol` / `de_scatter` | [sc_annotation.md](templates/sc_annotation.md) + plots_stats（绘图） | volcano 无法容纳 >1 对比维度 |
| 批次效应影响我的结论吗？ | 批次校正 | `batch_correction(harmony/scVI)` → 校正前后对比 | [sc_basic.md](templates/sc_basic.md) | ⚠️ 校正后数据禁 DE（信号被抹）；DE 用 raw counts |
| 每个细胞类型内 DE 还是组成变化？ | DE vs DA 解耦 | pseudobulk DE（基因层面）+ DCT（比例层面）分开做 | [sc_annotation.md](templates/sc_annotation.md) | 比例变化 ≠ 表达变化，两个问题两个分析 |
| 没测过的扰动（KO/药物/细胞因子）效果如何？ | in silico 预测：Arc State（跨扰动类型 zero/few-shot，首选）或 GEARS/CPA；单基因 KO 机制向 → CellOracle/scTenifoldKnk | `state tx infer`（arc-state CLI） | [sc_perturbation_state.md](templates/sc_perturbation_state.md) | ⚠️ 预测≠验证；必须 vs linear baseline；非商业 license |

## 5. 空间组织架构

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 组织里有哪些空间 niche/domain？ | 空间 domain | `pySTAGATE/CAST/cellcharter` → leiden → 空间着色 | [spatial.md](templates/spatial.md) | **必须配定量面板**："在哪里"+"差多少"成对出现 |
| 两种细胞在空间上邻近吗？ | 空间共定位 | `nhood_enrichment` / `co_occurrence` / `distance_distribution` | [spatial.md](templates/spatial.md) | 需先跑 `spatial_neighbors` + 有 cluster_key 列 |
| 哪些基因有空间特异性？ | SVG 检测 | `svg(mode='prost')` / `spatial_autocorr(mode='moran')` / `sepal` | [spatial.md](templates/spatial.md) | sepal 的 max_neighs 必填 |
| spot 里的细胞组成是什么？ | 空间去卷积 | `Deconvolution(cell2location)` / `Tangram` / `CellLoc` | [spatial.md](templates/spatial.md) | 需 scRNA 参考；cell2location 需 GPU |
| 哪个区域的基因表达梯度变化？ | 空间梯度 | `GASTON(IsoDepth)` / `var_by_distance` | [spatial.md](templates/spatial.md) | GASTON 需 obsm['xy_loc'] + obs['Region'] |
| 细胞在组织中的分布是随机的吗？ | 空间点统计 | `ripley(mode='F/L/K')` → 聚集/均匀/随机判定 | [spatial.md](templates/spatial.md) | 需先 spatial_neighbors + cluster_key |
| Visium HD 的 bin→单细胞？ | bin2cell | `bin2cell(labels_key='labels_joint')` | [spatial.md](templates/spatial.md) | 需先 cellpose 分割 + salvage_secondary_labels |
| 连续切片怎么 3D 重建/整合？ | 3D 重建 | `ov.space.pySTAligner`（近似对位）→ INR/流匹配（SINTER3D/STITCH，未装） | [spatial.md](templates/spatial.md) + `spatial_frontiers_2026.md` §4 | **连续切片 ≥8-10 张才适用**；离散时点各 1 张禁硬上 3D（如实报 n） |
| 多个供体/条件间的空间差异怎么检验？ | 多样本空间统计 | 手搓：供体级标签置换 null（≥1000）+ BH + 空间块 bootstrap CI（`spatial_frontiers_2026.md` §3）；正式法 VIMA/TESSERA（未装） | `spatial_frontiers_2026.md` §3 | **n 切片与 n 供体分开报**；供体是统计单位；n<5 供体标"探索性" |
| 组织微生态位（microniche）怎么定义？ | niche 识别 ≠ 域分割 | 细胞类型组合 + 邻域统计（nhood_enrichment/co_occurrence）+ 核心谱系加权；域工具做 niche 必须验证边界恢复 | [spatial.md](templates/spatial.md) + `spatial_frontiers_2026.md` §1 | 2026 CosMx 基准：多数域分割默认配置恢复不了 niche 边界 |
| 空间域结论怎么取信？ | 共识聚类 | 同数据 ≥2 域方法（如 STAGATE+BANKSY）+ ARI 一致性 + 分歧处人工裁决（SACCELERATOR 2026 共识） | [spatial.md](templates/spatial.md) | **单方法定稿不合规**；报告参数敏感性；人工 GT 不当金标准 |

## 6. 调控网络与机制

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 哪些转录因子的调控网络活跃？ | SCENIC GRN | `SCENIC` → regulon → `AUCell` → regulon activity heatmap | [sc_annotation.md](templates/sc_annotation.md) | TF-target 数据库匹配物种；需 8GB+ 内存 |
| 不同 celltype 的转录组相似度？ | 细胞相关性 | `cell_cor_heatmap(group_by='celltype')` → 层级聚类 | [sc_annotation.md](templates/sc_annotation.md) | — |
| 有没有新的基因模块/共表达？ | 基因模块 | `pyWGCNA` / `MetaCell` → 模块鉴定 | [sc_annotation.md](templates/sc_annotation.md) + [bulk.md](templates/bulk.md) | MetaCell 降噪后做 DE 更稳健 |

## 7. 临床关联

| 生物学问题 | 分析方法 | ov API | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 某个基因/特征和生存率有关吗？ | 生存分析 | `ov.pl.kaplan_meier` / `survival` / `logrank_test` → forest plot | [bulk.md](templates/bulk.md) | 需临床随访数据（time + event）|
| 哪个细胞类型对治疗响应最关键？ | Augur 优先级 | `Augur(label_col='response')` → cell type priority | [sc_annotation.md](templates/sc_annotation.md) | 需 treatment vs control 分组 |
| 药物处理后细胞状态怎么变？ | 药物响应 | `ov.single.Drug_Response` → 状态轨迹 | [sc_annotation.md](templates/sc_annotation.md) | 需 dose-response 或 time-course 设计 |

---

> **结果 → 故事**：跑完分析后把结果组织成叙事——主结论一句话、因果链、每条结论的证伪标准与分级（`references/rules.md` §4）；主图顺序看 `references/figure_guide.md` §6。

---

## 8. 界面/前沿变化（原 §6b，2026-09-21 补齐、2026-09-24 重排为 §8；实战沉淀自 CM 转化专题）

| 生物学问题 | 分析方法 | 关键做法 | 代码模板 | 陷阱 |
|---|---|---|---|---|
| 两个空间区带的界面/前沿怎么随发育变化？ | 前沿定量 | 按到参照面（如心内膜）距离分箱 → 程序指数 P(d)=A_norm/(A_norm+B_norm)（两基因各自 min-max 归一）→ 交叉点位置 + 界面锐度（|ΔP|/Δd）+ 形态计量（壁厚/带深） | [spatial.md](templates/spatial.md) + bigfig_deck_playbook §2 | ⚠️ 绝对表达量差 100× 的两基因不能比绝对值，必须先归一；每时点单切片=描述性 |
| 界面的"迁移"是位置变了还是带变宽了？ | 区分迁移 vs 扩展 | 交叉点位置（迁移）vs 锐度（变宽）分开报；带深用参照基因 P95 深度 | 同上 | 位置稳而锐度降 = 带加深，不是外移 |
| 区带身份是否随之转变？ | 状态丰度-距离曲线 | 去卷积/签名打分按距离分箱（带 bootstrap CI），区分可解/对级/不可解口径 | [spatial.md](templates/spatial.md) | 近态（如 compact↔maturing）为对级分辨率，须 caveat |

---

## 反模式黑名单（以下分析组合是错的）

| ❌ 错误做法 | 为什么错 | 正确做法 |
|---|---|---|
| per-cell Wilcoxon 做 DE | 假阳性膨胀（没有 sample 级别聚合） | Pseudobulk → DESeq2/edgeR |
| 批次校正后的 embedding 做 DE | 疾病信号被批次校正抹除 | 用 raw counts + pseudobulk |
| 卡方检验做比例比较 | 组成数据有 compositional 约束 | Milo/scCODA/DCT |
| UMAP 形状论证轨迹 | UMAP 距离不可解释 | PAGA / TrajInfer / gene-pseudotime |
| 空转 CCC 无共定位证据 | 纯数据库打分正在退潮 | 配 spatial CCC 或配受体相邻面板 |
| domain 只有着色图没有定量 | "在哪里"没有"差多少"支撑 | domain 着色 + 组成/密度定量面板成对出现 |
| 只有 UMAP 没有 dotplot/heatmap | UMAP 是"地图"不是注释证据 | dotplot/heatmap 做注释证据 |
| FM 扰动预测不对比 linear baseline | 5 个 FM 曾全输 simple linear（Ahlmann-Eltze, Nat Methods 2025） | 同批数据跑 linear baseline，在留出的实测扰动上验证后才采信 |
| 单一域识别方法直接定稿 | SACCELERATOR（Nat Methods 2026，22 法×170 样本）：参数变异可超方法变异，人工 GT 不可靠 | ≥2 方法共识 + ARI + 专家在环（2026 起的合规线） |
| CellPhoneDB/CellChat 类非空间先验跑成像平台（Xenium/CosMx/MERFISH） | GB 2026 基准：系统风险，方法间一致性 <0.42 | 测序平台 COMMOT+LIANA 双报；成像平台用空间专属法（SpaCCI/SpatialDM） |
| 单样本 SVG p 值当"空间差异表达"报告 | 无生物学重复的推断（TESSERA/VIMA 2026 已形式化多样本空间 DE） | 置换 null + 供体级重复；n=1 时降级为描述性（"spatial pattern"，禁称 DE） |
| 稀有细胞类型的去卷积比例直接解读 | 2026 三基准合并：稀有类型是所有方法死穴 | 报告丰度下限/置信区间；结论措辞带 caveat |
