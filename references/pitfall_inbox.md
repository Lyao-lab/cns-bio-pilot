# Pitfall Inbox — 坑捕捉收件箱（skill 自我进化的最小回流环）

> **用途**：任务中踩到新坑 / 发现新方法 / 发现 skill 某处漂移时，**一行 append 进本表**（症状 + 根因，当时不写完整修复）。
> **使用**：任何执行者在任务中发现"这个坑下次别再踩" → 立刻一行（cheatsheet [D7]）。格式：`| 日期 | 症状 | 根因 | 建议归属 | 状态 |`。
> **triage**：季度（或攒够一批）把经验蒸到正式 reference，然后把 ✅/📥 的行删掉；⏳ 行保留。上次 triage：2026-11-23。

## 归属映射（经验类型 → 目标文件）

| 经验类型 | 目标文件 |
|---|---|
| API 漂移/参数改名 | `compat.yaml` + 对应 `references/analysis/templates/*.md` |
| 方法选型教训 | `references/analysis/decision_guide.md` 或 `references/spatial_frontiers_2026.md` |
| 绘图坑 | `references/plotting_reference.md`（代码层）/ `references/figure_guide.md`（规格层） |
| 路由错误 | `evals/route_cases.yaml`（新增 near_miss 用例） |
| 统计口径/措辞 | `references/analysis/stats_convention.md` 或 `references/analysis/robustness_recipes.md` |
| 深审查/数字门新发现 | `references/deep_review_protocol.md` |
| 派发/编排/工程坑 | `references/dispatch_cheatsheet.md`（§A–§F） |
| 文件漂移/死链 | `evals/consistency_check.py` 或对应文件本身 |

## 待办（⏳）

| 日期 | 症状（一句话） | 根因 | 建议归属 | 状态 |
|---|---|---|---|---|
| 2026-11-23 | 本机 scop_env 仍是 0.8.9，skill 已按上游 0.9.2/dev 写；`scop_api_check.R` 把几十个新 API 报成"需升级" | 升级环境需用户许可 | `remotes::install_github('mengxu98/scop', upgrade='never')`；Seurat 6 走 satijalab r-universe；升级后 `--strict` 复跑 | ⏳待许可 |
| 2026-11-23 | 本机 omicverse 2.3.1，上游 2.4.3（scanpy 可选、默认 C++ 后端）；文档里标 [2.4+] 的用法没在本机验证过 | 同上 | 升级后 `api_check.py --diff`，把验证结果回填 `compat.yaml` | ⏳待许可 |
| 2026-11-23 | `research-planner` 仍是很重的"A–M 强制输出结构"（SKILL 308 行 + 5 个 reference 403 行） | 早期按弱模型写的分节规定 | 压到约 120 行，reference 降为按需阅读 | ⏳待 triage（需用户确认） |
| 2026-11-23 | `story_builder.md`（686 行）§6.1 四图主线与 `figure_templates.md` §1 五段式骨架重叠；本轮只清了一处残留碎片，未去重 | 知识层两处各自演化 | 合并为单一出处，另一处改指针 | ⏳待 triage |
| 2026-11-23 | cns_style 回归：图例新逻辑让 5 张基线图字节级变化（目测一致，图例位置差 1–2px）；git 基线未更新 | 基线是逐像素比对用的 | 目检后决定是否重录基线 | ⏳待 triage |
| 2026-10-10 | 子 skill description 含流程链（4 个 SDO 疑似违规）但承担触发词功能——改需与 trigger eval 联动复测 | 触发精度 vs 规范 | 季度 triage 时配 trigger eval 改 | ⏳待 triage |
| 2026-10-10 | 中期项：skill 自生长（从 analysis_log + notebook 蒸馏新 SOP） | references 靠人工沉淀 | skill_miner | ⏳ |
| 2026-10-10 | 中期项：claim 级半自动验证（claim 抽取 → 逐条链源 → Supported/Cannot-verify） | deep_review 是提示词驱动无脚本 | number_gate 脚本化（fetal_heart 项目里有原型） | ⏳ |
| 2026-10-10 | 中期项：端到端任务基准（3–5 条固定任务 + ground truth） | evals 只有路由/结构，没有分析质量基准 | BixBench 模式 | ⏳ |
| 2026-10-10 | 中期项：causal lift 成对评估（with/without skill 双臂） | 现有 eval 不测 skill 的边际贡献 | adewale harness | ⏳ |
| 2026-10-10 | 中期项：外部 DB 检索接入（cellxgene-census/gget 或 knowledgebase-mcp） | 全库无 GEO/CellxGene/Ensembl 查询入口 | 装包需用户许可 | ⏳ |
| 2026-11-11 | 多小时 GPU 队列用 harness 后台启动，中途收 SIGTERM:15 被终止（PyTorch Lightning 报 NameError 副产物） | harness 后台任务生命周期会终止长任务 | 归属 `~/.zcode/agents/PROTOCOL.md`（skill 之外，需用户确认）；cheatsheet [F6] 已写可续跑/脱离会话的做法 | ⏳skill 外 |

## 2026-11-23 triage 记录（已处理，下一轮清理）

| 原始症状 | 处理 |
|---|---|
| `nb_log.py` 追加的 cell 缺 `cell_type`，Jupyter 打不开台账 | ✅ 已修（`mk_cell` 用 nbformat 的标准字段） |
| `finalize_figure` 把任何轴内图例无条件移到轴外右侧：窄面板越出画布、多面板压到相邻面板 | ✅ 已修（右侧 → 上方 → 下方依次尝试，压到别的面板就留在原地并警告） |
| B8 断言误报：视窗外幽灵刻度（MultipleLocator 的 −0.5/1.5）与隐藏轴（`axis('off')`）的默认刻度 | ✅ 已修（`assert_no_text_overlap` 按视图区间裁剪刻度、隐藏轴跳过） |
| postcheck `--type code` 对 Milo 组成 DA 误报 D3 FAIL | ✅ 已修（Milo 邻域图语境豁免；基因级 DE 调用仍 FAIL） |
| postcheck `--type slides` 对 .pptx 必然误报 S1 WARN | ✅ 已修（python-pptx 提取正文 + 备注） |
| `data_sanity.py` 对 CSR-group X 的大 h5ad 崩溃；随机点采样 >17 分钟 | ✅ 已修（2026-10-24：大文件走前块连续采样，CSR/CSC 经 indptr 还原） |
| decoupler 2.2.0 的 `run_ulm/get_collectri/get_ora_df` 不存在 | 📥 已蒸馏（`skills/single-cell/perturbation/SKILL.md`、`compat.yaml`、cheatsheet [C4]） |
| decoupler 资源下载遇 Zenodo 504 直接抛错 | 📥 已蒸馏（perturbation SKILL 通用规则） |
| pertpy 1.0.3 Milo 参数名（`sample_col`、`da_nhoods`、收 MuData） | 📥 已蒸馏（perturbation SKILL；签名已在本机核对） |
| scvelo 0.3.4 palette 传 dict 报错；streamplot 导 PDF 遇 NaN 失败 | 📥 已蒸馏（rna-velocity Key pitfalls、`compat.yaml`） |
| 报告用面板缩放后字号 <8pt；画布被塞进插入框 | 📥 已蒸馏（cheatsheet [B10]、bigfig playbook §9"先冻结约束"） |
| 近零柱内白字被裁；窄面板注释与图例互撞 | 📥 已蒸馏（`plotting_reference.md` §6） |
| `render_slides.py` 合并段落/不画形状；`qa_deck.py` 硬编码横版 | ✅ 已修（工作区未提交改动，本轮保留） |
| 本轮新发现：scop 示例的参数名从来不是形参（`standard_scop(batch=, nFeature_min=, npca=)` 等被 `...` 吞掉）；`ov.pl.hist/regression/pca_variance_ratio` 不存在 | ✅ 已修（scop 子 skill 按上游签名重写；`scop_api_check.R` 增加形参名校验；plotting_reference 改成真实名） |
| 本轮新发现：skill 的"引擎"是 omicverse + scop，但 fetal_heart 实际主力是 scanpy/scvi-tools + 独立工具（omicverse 仅 3 个脚本，scop 首用即败） | 📥 已调整定位（router Environments、scop/omicverse 子 skill 的"何时用"小节） |
