# Route Index — 知识查询型路由索引（router `## Route` 的外置全表）

> **用途**：router SKILL.md 的 Route 表只保留执行型（子 skill）行；本文件承载全部**知识查询型**（→ references/ 下文档）行的关键词索引。**怎么查**：`grep -i "<关键词>" 本文件`，命中行右端即目标文档。
> **维护**：新增知识查询型路由时，router 只动那一行汇总指针，本表加行；`evals/sync_prompts.py` 会把本表并入评测 prompt。

| 关键词（grep 命中词） | 目标文档 |
|---|---|
| 规则 / 护栏 / 指南 / 要不要破例 / 过度合规 / 冲突优先级 / 派发 spec / 子任务契约 / 并行 / fan-out / 编排 / 主 agent 验收 | `references/rules.md`（§0 怎么用；§1–6 规则与证据；§7 派发与编排） |
| 坑 / 踩坑 / 隐藏默认值 / API 参数名 / 线程 / 超订阅 / GPU / segfault / 坐标系统 / 掩膜版本 / Jupyter 空跑 / matplotlib / IO | `references/pitfalls.md`（按类别；新坑一行回流 `references/pitfall_inbox.md`） |
| 生物学问题 → 方法 / 做什么分析 / 分析主干 / 走哪条路线 / scRNA 还是空转主导 | `references/analysis/decision_guide.md`（§0 五种分析主干 + 34 个问题→方法 + 反模式） |
| 分析结果怎么解读 / 下一步追什么 / 交叉验证 / 逻辑闭环 | `references/analysis/analysis_flow.md` |
| 分析代码模板 / 怎么调 API / 入口函数 | `references/analysis_reference.md`（索引）→ `references/analysis/templates/` |
| 什么数据画什么图 / 数据形态选图 / 分析输出选图 / 图型选择 / 图型域偏好 | `references/figure_guide.md` §0（0.1 分析输出→图型；0.2 数据形态→图型；域偏好） |
| plot_* 怎么用 / 某个绘图函数的参数 / save_panel / finalize_figure / 工具清单 | `references/tool_registry.md`（每个条目一行 example） |
| 主图顺序 / fig 组织 / 第几张图 / 故事组织成图 / 图谱论文怎么排图 / 期刊主图数量 | `references/figure_guide.md` §6（五段式骨架 + 排序铁律 + 期刊格式） |
| 版面 / 图例位置 / 画布尺寸 / 字号 / 用户偏好 / 不要画轮廓 / 比例尺 | `references/figure_guide.md` §2–§5 |
| caption 怎么写 / 统计量格式 / 误差棒语义 / n 怎么标 / 空间图配什么 / panel 怎么组织 / 展示规范 | `references/presentation_conventions.md`（CNS 2025-26 实测 24 条） |
| 空转选型 / 2026 基准 / SACCELERATOR / 空间基础模型 / spatial FM / 去卷积基准 / microniche / 微生态位 | `references/spatial_frontiers_2026.md`（§0 第一律 + §1 全管线裁决 + §5 FM 边界） |
| 3D 重建 / 多切片对齐 / 虚拟切片 / 连续切片 | 同上 §4（连续切片 ≥8 张才考虑 3D） |
| 空间 case-control / 多样本空间 DE / 空间重复 / 空间功效 | 同上 §3（VIMA/TESSERA 统计口径） |
| 稳健性 / 敏感性 / 置换检验 / block bootstrap / split-reliability / LOO / 负对照 / 审稿加固 | `references/analysis/robustness_recipes.md`（R1–R9 实战配方带代码骨架） |
| 审查 / 红队 / 数字核验 / deck 复核 / 深审查 / 投稿前检查 / 版本切换 / 口径声明 / 数字门 | `references/deep_review_protocol.md`（五步审查 + caption-from-table + 版本切换纪律） |
| 统计口径 / 显著性措辞 / 名义显著 / 多重校正怎么写 / 词汇表 | `references/analysis/stats_convention.md`（三层口径 + 词汇表，唯一出处） |
| 大 fig / 拼版 / deck 流水线 / 像素门 / 渲染 / 内容寻址缓存 | `references/bigfig_deck_playbook.md` |
| 数据库 / GEO / SRA / CellxGene / Ensembl / 参照图谱查询（外部检索） | 待装外部 skill：K-Dense `cellxgene-census`/`gget` 或 knowledgebase-mcp（装前需用户许可；见 `spatial_frontiers_2026.md` §7 未装清单惯例） |
