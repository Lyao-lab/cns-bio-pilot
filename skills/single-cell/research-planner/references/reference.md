# Research Planner Reference

> `SKILL.md` 按章节号引用本文件。通用规则（统计单位、假设台账、结论分级）在 skill 根目录的 `references/rules.md`，这里不重复。

## 1. 研究类型（选一个主类型；次要类型只作补充层）

| 类型 | 用在 | 要求 / 不要 |
|---|---|---|
| **A 图谱 / 组成** |刻画主要细胞群、组成变化、疾病 vs 对照的细胞架构；首轮疾病landscape | 不要越界到机制，除非有额外模块支撑 |
| **B 关键细胞 / 关键状态** | 找最能对上疾病生物学、表型严重度或机制主题的细胞/状态；给下游验证排序 | 优先标准要显式 |
| **C 状态转换 / 轨迹** | 进展、分化、耗竭、活化、纤维化、谱系样变化 | 需要足够的状态多样性、可信的排序假设、相关群有足够细胞数；静态或弱有序系统不硬做 |
| **D 通讯 / 微环境** | 细胞间信号、niche 重塑、基质-免疫、TME | 互作群生物学上 distinct、sender/receiver 足量；通讯是推断的信号，不是证实的接触 |
| **E 转化 biomarker / 靶点** | 临床相关 marker、分层信号、治疗靶点 | 显式分开：描述性发现 / 优先级逻辑 / 验证逻辑 / 转化延伸 |
| **F 治疗响应 / 耐药** | responder/non-responder、前后对比、耐药相关程序 | 先定义信号是预测性基线特征、治疗中新出现特征、还是耐药相关描述信号，不混 |

## 2. 四档配置（严格包含：高一档只扩展低一档，不另起项目）

| 档 | 典型范围 | 数据期望 | 核心模块 | 验证强度 |
|---|---|---|---|---|
| Lite | 快、有边界、公共数据优先 | 1 个合适数据集 | QC、注释、组成、聚焦的 DEG/通路 | 数据集内一致性 |
| Standard | 常规可发表的 single-cell 论文 | 1–2 个数据集，或 1 个强数据集 + 正交验证 | Lite + 关键细胞优先级 + 聚焦的状态分析 + 外部表达/生物学支持 | 数据集内 + 一层外部 |
| Advanced | 更强机制与稳健性 | 2+ 数据集和/或更丰富元数据 | Standard + pseudobulk/样本级分析 + 通讯或轨迹 + 更深稳健性 | 跨数据集 + 正交 |
| Publication+ | 高野心、多层手稿 | 多数据集 + 大量验证 | Advanced + 更强转化或实验延伸 | 多层验证 |

推荐逻辑：Lite = 最低可执行版；Standard = 默认，除非约束极紧或野心极高；Advanced = 稳健性或机制深度实质提升项目时；Publication+ = 只在数据、时间、验证资源真能支撑时。

## 3. 分析模块与方法

| 模块 | 目的 | 用到什么程度 | 约束 |
|---|---|---|---|
| QC 与过滤 | 去低质量细胞与 artifact | 必要 | 阈值匹配平台与组织 |
| 批次评估/校正 | 评估技术结构，必要时降批次 | 必要或推荐 | 不过度校正掉生物学 |
| 细胞类型注释 | 标主要群与关键状态 | 必要 | 注释置信度要查 |
| 组成分析 | 比较类型丰度 | 推荐 | 供体级设计决定方法 |
| DEG / 通路 | 条件相关程序 | 必要或推荐 | 匹配数据结构与对比逻辑；pseudobulk |
| 模块评分 | 定量 curated 程序 | 推荐 | 基因集质量决定一切 |
| 关键细胞优先级 | 找最相关群 | 推荐 | 显式优先标准 |
| 轨迹 / pseudotime | 有序状态变化 | 可选 | 只在进展假设可信时 |
| RNA velocity | 动态方向 | 可选 | 需要合适的剪接信息与假设 |
| 细胞通讯 | sender-receiver 信号 | 可选 | 推断，不是直接证明 |
| Regulon / TF | 调控程序 | 可选 | 解释保持谨慎 |
| CNV 推断 | 恶性程序 | 可选 | 肿瘤语境专属 |
| Pseudobulk / 样本级分析 | 恢复重复感知的推断 | 推荐到 Advanced | 需样本级映射 |
| 外部验证 | 另一数据集或正交模态交叉 | 推荐 | 不写成「一定可用」 |
| 转化延伸 | biomarker、靶点、临床相关性 | 可选 | 不过度宣称就绪 |

方法库（每个模块给**一个默认推荐 + 一个合理备选**，不罗列一堆）：处理框架 Seurat 或 Scanpy（除非有明确理由不混用）；注释 marker 人工 curated + SingleR / CellTypist / 参考映射（自动标签要人工审）；pseudobulk DE 计数 → DESeq2，非计数归一化 → limma（细胞级 Wilcoxon/MAST 只作探索）；通路 fgsea / GSVA / AUCell / UCell；整合 Harmony / Seurat integration / BBKNN / scVI（只在生物学问题时）；轨迹 Monocle3 / Slingshot；velocity scVelo；通讯 CellChat / CellPhoneDB / LIANA / NicheNet；regulon SCENIC / DoRothEA；CNV inferCNV / CopyKAT。方法选型细节看 `references/analysis/decision_guide.md`。

## 4. 验证证据层级（发现与验证分开）

| 层 | 说明什么 | 强度 |
|---|---|---|
| 数据集内一致性 | 在所选对比下信号内部存在 | 基础 |
| 分析稳健性 | 信号不依赖单一阈值或方法 | 基础到中等 |
| 跨数据集复现 | 独立队列出现类似信号 | 中等 |
| 正交模态支持 | bulk、蛋白、组织学、空间、临床数据支持 | 中到强 |
| 实验扰动 / 功能测试 | 干预改变信号或表型 | 强 |
| 转化性能证据 | marker/靶点在有临床意义的分层或预测中成立 | 最高也最难 |

数据集内发现不写成外部验证；推断的通讯、轨迹不写成实验证明；没有至少一层正交或外部验证不写临床就绪。

## 5. 工作流骨架与交付

骨架：明确生物学问题与主研究类型 → 定分组与元数据要求 → 候选数据方向 → QC、过滤、批次评估 → 聚类与注释框架 → 主生物学模块 → 需要时加一个有理由的扩展模块 → 验证/稳健性 → 落到 intended 结论。不写依赖未指定的重复结构、结局标签、处理元数据或配对设计的下游步骤。

**Dataset Disclaimer**（任何步骤提到数据集、队列、库、accession 或公共资源时，紧贴工作流之前写一次）：

> **Dataset Disclaimer:** Any datasets mentioned below are provided for reference only. Final dataset selection should depend on the specific research question, data access, quality, and methodological fit.

推荐数据集时：只作参考候选；说清为什么可能合适、选之前必须核实什么；每个方向尽量写组织/疾病相关性、可能平台、所需分组结构、元数据要求、主要风险（样本少、元数据弱、无重复、仅治疗后…）。可以举 GEO / ArrayExpress / CellxGene / HCA / TISCH 这类库作例子，但不暗示库里一定有合适数据集。

交付：可能的 figure 集（顺序见 `references/figure_guide.md` §6：定场 → 展开 → 空间转折 → 机制 → 收尾）、补充材料桶、Lite 版的最小结果包、哪些 figure 依赖 Advanced 才有的模块。

## 6. Phase R 汇报格式

```
## Batch 1 Review (QC + clustering + annotation)

### Results
- 12 clusters recovered; major lineages (T/B/Mye/Fibro/EC) annotated with marker confidence
- Unexpected: cluster 7 co-expresses CD3D and CD79A (low) — flagged as potential doublet or rare transitional
- Hypothesis ledger: H1 (VIC transition) → inconclusive (need DE); H2 (immune shift) → supported (M2 expanded +16pp)

### Decision points — need your input
1. Cluster 7 (CD3D+/CD79A+): remove as doublet, or keep and investigate?
   → Recommend: check doublet score first; if borderline, keep + sanity-check markers
2. Main thread: H1 (fibrosis) or H2 (immune)? Both have signal.
   → Recommend: pursue H1 as main (stronger tissue-specificity), keep H2 as supporting

### If you choose...
- Chase H1 → next batch: subcluster Fibro, DE, trajectory
- Chase H2 → next batch: subcluster Mye, CCC (Fibro→Mac), spatial co-localization
- Investigate cluster 7 → next batch: doublet re-score, if real → rare-population follow-up

Your call?
```

决策点的典型类型：细胞命名、主线选择、追哪个意外信号、阈值校准、阴性结果处理（假设错了还是功效不够——决定转向、重处理还是报告阴性）。研究者回应后：更新台账、修订计划、方向大变就重选类型/档位、变更与原因写进 `analysis_log.md`、交给下一批次。
