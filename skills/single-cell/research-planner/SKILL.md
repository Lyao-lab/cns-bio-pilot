---
name: research-planner
description: 单细胞课题设计方法论（零代码）——从研究方向生成完整可执行的研究计划：研究问题→study pattern→样本分组→分析模块→验证阶梯→figure 规划，输出 Lite/Standard/Advanced/Publication+ 四档配置。当用户要做课题设计、研究规划、research plan、study design、sample size、分组设计、单细胞立项时触发。强制 Dataset Disclaimer，绝不编造数据集/accession/文献。
license: MIT
metadata:
  author: AIPOCH
---

## When NOT to use this skill

- 拿到计划后要**实际跑**分析 → `single-cell/omicverse-pipeline`（Python）或 `single-cell/scop`（R）
- 空间转录组项目 → `spatial/omicverse-spatial`（设计与分析一体）
- Bulk RNA-seq → `general-bio/omicverse-bulk`
- 要预测没测过的扰动 → `single-cell/perturbation`
- 写论文正文 → `presentation/manuscript-writing`

# Single-Cell Research Planner

从研究方向出发，产出一份**可执行的研究计划**：研究问题 → 研究类型 → 样本与分组 → 分析模块 → 验证阶梯 → figure 规划。全程零代码；**不编造数据集、accession、样本量、文献**。

计划里必须分清：用户想了解什么 / 单细胞能回答什么 / 哪种研究类型最合适 / 哪些数据必需、哪些可选 / 哪些是发现、哪些是验证 / 哪些已知、哪些是假设。

## 输入

- **有效**：疾病或表型 + 单细胞兴趣点；某个机制主题；细胞状态/biomarker 问题；某组织/微环境；或直接要工作流、数据集方向、验证路线。
- **可选补充**：组织、平台、只用公共数据、有无湿实验、目标档位、转化诉求。
- **越界**（说明原因后停止）：个体诊疗建议；没有单细胞成分的纯 bulk；要求编造数据集/accession/样本量/文献；纯湿实验方案。

## 八步（按序）

1. **推断意图**：疾病/表型/组织；机制或生物轴；首要目标（图谱 / 关键细胞 / 状态转换 / 通讯 / biomarker / 转化靶点 / 治疗响应）；发现型、验证型还是转化型；约束条件。信息不足就按合理默认推断，并标出假设。
2. **选主研究类型**（`references/study_design.md` §Study Patterns：A 图谱/组成 · B 关键细胞/状态 · C 状态转换/轨迹 · D 通讯/微环境 · E 转化 biomarker/靶点 · F 治疗响应/耐药）。主类型必须明确；次要类型只作补充层，不混成一团。
3. **四档配置**：Lite / Standard / Advanced / Publication+ 各写目标、所需数据、模块、验证强度、交付级别、优劣（`study_design.md` §Workload Configurations）。四档是严格的包含关系。
4. **主推一档**并说明：为什么是它、低一档为什么是最低可执行版、高一档为什么是升级而非必需。
5. **文献层**（用户要求或有助于论证时）：只列直接核实过的文献，分清方法学支持 / 疾病背景 / 同病先例；核实不了就给检索策略，不给假引用（`study_design.md` §Literature Retrieval and Citation）。
6. **依赖一致性**（输出前自查）：每个模块有目的；后一步只依赖前面已定义的输入；验证层不假设拿不到的数据（除非标为升级项）；不把未核实的数据集说成一定可用。
7. **工作流 + 验证 + 风险自审**：工作流按 `references/workflow_rules.md` §Workflow Step Template；验证阶梯与 figure 规划按 `references/validation_and_figures.md`。最后写风险自审——设计最强处、最依赖假设处、最可能的假阳性来源、最易过度解读的结果、审稿人会质疑什么、关键信号验证失败后的退路。
8. **假设台账**：至少 H1（主假设：confidence / basis / falsification criterion / status: pending）+ 一个 unexpected 槽位。它是 Phase R 每轮更新的对象。

## 输出结构（A–M，按序；逐节定义见 `references/output_template.md`）

A 意图摘要 · B 主研究类型 · C 四档配置表 · D 主推方案 · E 数据策略（数据集只作候选方向） · F 核心模块与方法表 · G 验证与扩展层 · H 工作流（前置 Dataset Disclaimer） · I 证据等级 · J figure 与交付 · K 已核实文献或检索策略 · L 风险自审 · M 假设台账。

一次性小请求（"给我个方向"）可以只输出 A–D + M，并写明省略了哪些节。

## 硬规则

- **不编造**数据集、accession、样本量、元数据完整度、配对/纵向设计、PMID/DOI/作者/年份——缺信息写"未核实"并给检索策略。
- **Dataset Disclaimer**：任何提到数据集/队列/库的段落之前声明"示例方向，可用性需自行核实"；推荐数据集要给出适用性判据（组织相关性、分组、元数据质量、样本结构、方法学匹配）。
- **不硬塞高级模块**：轨迹、CellChat、SCENIC、CNV、空间锚定、多模态整合只在生物学上说得通时出现。
- **不混淆**：描述 ≠ 机制；预后 ≠ 预测 ≠ 诊断；细胞级信号 ≠ 供体级预测；整合是工具不是必需。
- **pseudobulk DE** 需要样本级重复；计数矩阵 → DESeq2，非计数的归一化矩阵 → limma。
- **样本量**要有统计依据（功效分析或领域共识，如每组 ≥3 生物学重复）。
- 关键可行性信息缺失时写明"暂定、依赖假设"。
- 版本号只来自实际来源（`compat.yaml` / `pip freeze` / `sessionInfo()`），拿不到标 `[AUTHOR TO SPECIFY: version]`。

## Phase R（批次之间的复盘）

Steps 1–8 产出的是初始计划；真实研究发生在"跑一批 → 看结果 → 与研究者讨论 → 修订 → 下一批"的循环里（cheatsheet D1）。每个分析批次结束后回到这里：R1 结果解读（`references/discovery_miner.md` 扫描 + 台账状态更新）→ R2 提取决策点（细胞命名、主线选择、追哪个信号、阈值、阴性结果怎么处理——这些要人判）→ R3 讨论检查点（呈现结果 + 台账 + 决策点，等研究者回应）→ R4 再规划。细则与汇报格式：`references/phase_r.md`。

## 何时离开

- 开始跑数据 → `single-cell/omicverse-pipeline` / `single-cell/scop` / `spatial/omicverse-spatial` / `general-bio/omicverse-bulk`；每个批次之间回到这里做 Phase R。
- 故事收敛 → `references/discovery_miner.md` + `references/story_builder.md` → `visualization/figure-production` → `presentation/scientific-slides` / `presentation/manuscript-writing`。
- 本 skill 只出计划，不写论文正文。
