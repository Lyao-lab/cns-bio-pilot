# Pitfall Inbox — 坑捕捉收件箱（skill 自我进化的最小回流环）

> **用途**：任务中踩到新坑 / 发现新方法 / 发现 skill 某处漂移时，**一行 append 进本表**（症状 + 根因，当时不写完整修复）。
> **使用**：任何执行者在任务中发现「这个坑下次别再踩」→ 立刻一行。格式：`| 日期 | 症状 | 根因 | 建议归属 | 状态 |`。
> **triage**：季度（或攒够一批）把经验蒸到 `references/pitfalls.md`（环境/API/坐标/Jupyter/渲染/IO 类）或 `references/rules.md`（统计与流程类），然后把已蒸馏的行删掉；未处理的保留。上次 triage：2026-12-22（v25.0 重构 + 三引擎升级，ov/scop/Seurat 的坑已蒸入 pitfalls.md 与 compat.yaml）。

## 归属映射（经验类型 → 目标文件）

| 经验类型 | 目标文件 |
|---|---|
| API 漂移 / 参数改名 / 隐藏默认值 | `compat.yaml` + `references/pitfalls.md` + 对应 `references/analysis/templates/*.md` |
| 方法选型教训 | `references/analysis/decision_guide.md` 或 `references/spatial_frontiers_2026.md` |
| 绘图坑 | `references/figure_guide.md`（视觉与偏好）/ `references/tool_registry.md`（用法）/ `references/pitfalls.md`（matplotlib 与渲染） |
| 路由错误 | `evals/route_cases.yaml`（新增 near_miss 用例） |
| 统计口径 / 措辞 / 证据单位 | `references/rules.md` §1–4、`references/analysis/stats_convention.md` 或 `references/analysis/robustness_recipes.md` |
| 深审查 / 数字门新发现 | `references/deep_review_protocol.md` |
| 派发 / 编排 / 工程坑 | `references/rules.md` §6–7 |
| 文件漂移 / 死链 | `evals/check_all.py` 或对应文件本身 |

## 待办（未处理）

| 日期 | 症状（一句话） | 根因 | 建议归属 | 状态 |
|---|---|---|---|---|
| 2026-12-22 | scop 0.9.2 装不上：编译缺 `thisutils/log_message.h`、加载时 thisplot 0.4.3 太旧（依赖不声明 Remotes）；装上后 `RunCellQC()` 跑完 doublet 报 `there is no package called 'decontX'` | 依赖链 + decontX 缺失 | 已蒸入 `compat.yaml` scop.local_note 与 `pitfalls.md`（安装顺序）；`RunCellQC(qc_metrics="doublets")` 可绕开 | ✅ 安装已解决 / ⏳ decontX 待许可 |
| 2026-12-22 | **scop 自动安装越界**：验证性真跑时 `RunCellQC()` 静默 `pak::pkg_install` 装进 scop_env（inline/tensorA/distributional/posterior/StanHeaders/loo/QuickJSR 新增、ps 1.9.2→1.9.3），并把 **harmony 2.0.5（CRAN）换成 GitHub `immunogenomics/harmony@7e21bd66` = 2.1.0**；`RunPropeller()` 装了 `speckle 1.10.0`；`RunscCODA()` 用 mamba 新建 `sccoda_env`（318M）并开始 `uv pip install --force-reinstall` 20 个包，已中途 kill。之后在只读库保护下复验：13 包加载、`RunIntegration(Harmony)` 通过、混叠 0.230→0.149 | `thisutils::check_r()` 默认 `install=TRUE, verbose=FALSE`，无全局开关；装失败只 warning | 已蒸入 `pitfalls.md`、`compat.yaml`、scop `SKILL.md`（坑 3 + 只读库保护写法） | ⏳待许可：harmony 回退 CRAN 2.0.5；删除 `sccoda_env` |
| 2026-12-22 | omicverse 2.3.1→2.5.0 后 `ov.pp.qc(adata, ...)` 不接返回值等于没过滤（2.3.1 原地、2.5.0 返回副本，release notes 未写）；旧 notebook 若是这种写法，重跑会静默保留全部细胞和 doublet | 未文档化的行为变更 | 已蒸入 `pitfalls.md`、`sc_basic.md`、`compat.yaml`；`api_check.py --kwargs` 查不出这类"返回值没接"的错误，靠真跑 | ✅ 已解决（文档）；⏳ 旧 notebook 逐个核对写法 |
| 2026-12-22 | omicverse 2.5.0 的 `ov.pl.venn` 要求 matplotlib-venn（未装），`cns_style.plot_venn` 无兜底 → 不出图；已退回 ov 自带 venny4py 后端（= 2.3.1 画法，非面积比例） | 可选依赖 + 无兜底 | 装包需许可：`pip install matplotlib-venn` 后自动走 ov 的面积比例版 | ⏳待许可 |
| 2026-12-22 | cns_style 里 5 条 `ov.pl.*` 路由是死代码（volcano 'sig' / stacking_vol 'names' / add_pie2spatial / chord / compare_groups 已删），在 2.3.1 下同样失败、一直走 mpl 兜底；另 5 张基线图（L01/L03/L21/L22/L31）抖动点未固定种子，同数据两次渲染不同 | 历史：先写 ov 路由后发现不行再补兜底 | 清理死路由 + 抖动固定种子后重录基线；孤儿基线 p1–p3/q1–q3 无脚本产出，删或补脚本 | ⏳待 triage |
| 2026-12-22 | Seurat 6.0.1 只能从 CRAN 覆盖 conda 管理的 r-seurat 5.5.1（conda-forge 没有 6.x），conda-meta 仍记 5.5.1 | conda 滞后 | 别让 conda 再碰 r-seurat；回滚副本 `~/zjobs/env_backup_20261222/Seurat_5.5.1_lib_backup` | ✅ 已记录 |
| 2026-10-10 | 子 skill description 含流程链（4 个 SDO 疑似违规）但承担触发词功能——改需与 trigger eval 联动复测 | 触发精度 vs 规范 | 季度 triage 时配 trigger eval 改 | ⏳待 triage |
| 2026-10-10 | 中期项：skill 自生长（从 analysis_log + notebook 蒸馏新 SOP） | references 靠人工沉淀 | skill_miner | ⏳ |
| 2026-10-10 | 中期项：claim 级半自动验证（claim 抽取 → 逐条链源 → Supported/Cannot-verify） | deep_review 是提示词驱动无脚本 | number_gate 脚本化（fetal_heart 项目里有原型 `number_gate.py` / `verify_reports.py` / `idem_check.py`） | ⏳ |
| 2026-10-10 | 中期项：端到端任务基准（3–5 条固定任务 + ground truth） | evals 只有路由/结构，没有分析质量基准 | BixBench 模式 | ⏳ |
| 2026-10-10 | 中期项：causal lift 成对评估（with/without skill 双臂） | 现有 eval 不测 skill 的边际贡献 | adewale harness | ⏳ |
| 2026-10-10 | 中期项：外部 DB 检索接入（cellxgene-census/gget 或 knowledgebase-mcp） | 全库无 GEO/CellxGene/Ensembl 查询入口 | 装包需用户许可 | ⏳ |
| 2026-11-23 | cns_style 回归：图例新逻辑让 5 张基线图字节级变化（目测一致，图例位置差 1–2px）；git 基线未更新 | 基线是逐像素比对用的 | 目检后决定是否重录基线 | ⏳待 triage |
| 2026-12-22 | `omicverse-pipeline` / `omicverse-spatial` / `omicverse-bulk` 的名字以 ov 为引擎，但 fetal_heart 372 个脚本里 omicverse import = 0（主力 scanpy/scvi + edgeR/limma + LIANA/pySCENIC/Milo） | 历史命名 | 改名为引擎中性的 `scrna-pipeline` / `spatial-*` / `bulk-*`：涉及 60+ 处引用 + route/trigger 评测夹具；下轮做 | ⏳ |
| 2026-12-22 | `api_check.py`（421 行）+ `scop_api_check.R`（196 行）只为 ov/scop 包装层漂移而存在，而这两个引擎实际使用率很低 | 同上 | 评估降级为「装包/升级时才跑」或并入 compat.yaml 维护脚本 | ⏳ |
