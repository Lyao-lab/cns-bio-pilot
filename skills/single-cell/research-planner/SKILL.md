---
name: research-planner
description: 单细胞课题设计方法论（零代码）——从研究方向生成完整可执行的研究计划：研究问题→study pattern→样本分组→分析模块→验证阶梯→figure 规划，输出 Lite/Standard/Advanced/Publication+ 四档配置。当用户要做课题设计、研究规划、research plan、study design、sample size、分组设计、单细胞立项时触发。强制 Dataset Disclaimer，绝不编造数据集/accession/文献。
license: MIT
metadata:
  author: AIPOCH
---

# Single-Cell Research Planner

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。细则（研究类型、四档配置、模块表、验证层级、Phase R 格式）在 `references/reference.md`。

从研究方向出发产出一份**可执行的研究计划**。全程零代码；**不编造数据集、accession、样本量、文献**。计划里必须分清：用户想了解什么 / 单细胞能回答什么 / 哪种研究类型最合适 / 哪些数据必需、哪些可选 / 哪些是发现、哪些是验证 / 哪些已知、哪些是假设。

## 何时不用

拿到计划后要**实际跑**分析 → `single-cell/omicverse-pipeline`（Python）或 `single-cell/scop`（R）；空转项目 → `spatial/omicverse-spatial`；bulk → `general-bio/omicverse-bulk`；预测没测过的扰动 → `single-cell/perturbation`；写论文正文 → `presentation/manuscript-writing`。

## 输入

- **有效**：疾病或表型 + 单细胞兴趣点；某个机制主题；细胞状态/biomarker 问题；某组织/微环境；或直接要工作流、数据集方向、验证路线。
- **可选补充**：组织、平台、只用公共数据、有无湿实验、目标档位、转化诉求。
- **越界**（说明原因后停止）：个体诊疗建议；没有单细胞成分的纯 bulk；要求编造数据集/accession/样本量/文献；纯湿实验方案。

## 怎么做

1. **推断意图**：疾病/组织、机制轴、首要目标（图谱 / 关键细胞 / 状态转换 / 通讯 / biomarker / 转化靶点 / 治疗响应）、发现型还是验证型、约束条件。信息不足就按合理默认推断，并标出假设。
2. **选一个主研究类型**（`reference.md` §1：A 图谱/组成 · B 关键细胞/状态 · C 状态转换/轨迹 · D 通讯/微环境 · E 转化 biomarker/靶点 · F 治疗响应/耐药）。次要类型只作补充层，不混成一团。
3. **四档配置** Lite / Standard / Advanced / Publication+（§2；严格的包含关系）。主推一档并说明：为什么是它、低一档为什么是最低可执行版、高一档为什么是升级而非必需。
4. **数据策略**：需要的数据类型、分组逻辑、关键元数据（sample ID、处理状态、结局、批次、时间点）、候选数据方向、主要风险。**Dataset Disclaimer**：任何提到数据集/队列/库的段落前声明「示例方向，可用性需自行核实」；推荐数据集给适用性判据，分清「核实过的资源名」和「假设的适用性」。
5. **核心模块与方法表**（§3）：每个模块写目的、必要/推荐/可选、首选方法 + 一个合理备选、约束。不硬塞高级模块——轨迹、CellChat、SCENIC、CNV、空间锚定、多模态整合只在生物学上说得通时出现。
6. **验证与扩展层**（§4）：分清数据集内一致性 / 跨数据集 / 正交模态 / 实验扰动 / 转化。不把数据集内发现写成外部验证；没有正交或外部验证层不写临床就绪。
7. **工作流**（§5）：提到数据集就前置 Dataset Disclaimer；后一步只依赖前面已定义的输入；不假设拿不到的重复、配对、结局或处理元数据（除非标为升级项）。
8. **风险自审**：设计最强处、最依赖假设处、最可能的假阳性来源、最易过度解读的结果、审稿人会质疑什么、关键验证失败后的退路。
9. **假设台账**：至少 H1（主假设：confidence / basis / falsification criterion / status: pending）+ 一个 unexpected 槽位。它是 Phase R 每轮更新的对象。

## 输出

按请求规模覆盖这些主题（完整计划全给；一次性小请求如「给我个方向」只给前四项 + 台账，并写明省略了什么）：

意图摘要 · 主研究类型 · 四档配置表 · 主推方案 · 数据策略（数据集只作候选方向）· 核心模块与方法表 · 验证与扩展层 · 工作流（前置 Dataset Disclaimer）· 证据等级 · figure 与交付（主图顺序见 `references/figure_guide.md` §6）· 已核实文献或检索策略 · 风险自审 · 假设台账。

## 硬规则

- **不编造**数据集、accession、样本量、元数据完整度、配对/纵向设计、PMID/DOI——缺信息写「未核实」并给检索策略。文献只列直接核实过的（带 DOI / PMID / PMCID 等可解析标识），分清方法学支持 / 疾病背景 / 同病先例 / 验证先例。
- **样本量**要有统计依据（功效分析或领域共识，如每组 ≥3 生物学重复）；pseudobulk DE 需要样本级重复，计数矩阵 → DESeq2，非计数的归一化矩阵 → limma。
- **不混淆**：描述 ≠ 机制；预后 ≠ 预测 ≠ 诊断；细胞级信号 ≠ 供体级预测；整合是工具不是必需。
- 关键可行性信息缺失时写明「暂定、依赖假设」。版本号只来自实际来源（`compat.yaml` / `pip freeze` / `sessionInfo()`），拿不到标 `[AUTHOR TO SPECIFY: version]`。

## Phase R（批次之间的复盘）

Steps 1–9 产出的是初始计划；真实研究发生在「跑一批 → 看结果 → 与研究者讨论 → 修订 → 下一批」的循环里。每个分析批次结束回到这里：

1. **解读结果**：台账里每条假设更新 supported / refuted / inconclusive；unexpected 信号以 `basis: post-hoc` 入账；新发现先过排雷清单（比例变化查样本均衡与批次混杂；新 cluster 查 doublet/QC/单批次；DE 查是否 <5% 细胞驱动；富集查 leading edge；通讯查是否单方法；轨迹查有无独立方向证据；空间 niche 查跨样本出现频率；CNV 查参考与阈值敏感性；in silico 预测查是否外推）。
2. **提取需要人判的决策点**：细胞命名（名字锚定全部下游叙事）、主线选择（资源有限，追哪个信号）、阈值校准（组织生物学决定，不是算法）、阴性结果处理（假设错了还是功效不够）。
3. **向研究者呈现并等待**：结果（带图表）+ 更新后的台账 + 决策点（每个是一句清楚的问句 + 你的推荐与理由，但由研究者定）+ 各方向的下一步。格式示例见 `reference.md` §6。问询被关掉就按文档化假设继续，把假设写进日志。
4. **再规划**：更新台账与计划；方向大变就重选研究类型或档位；变更与原因写进 `analysis_log.md`；交给下一个分析批次。

循环终点：≥1 条 supported 假设 + 逻辑链过漏洞扫描 + 研究者同意故事足够完整。然后 → `visualization/figure-production` → `presentation/scientific-slides` / `presentation/manuscript-writing`。本 skill 只出计划，不写论文正文。
