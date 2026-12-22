# BENCHMARK — 评测结果固化（measured contribution，NVIDIA trust-pipeline 对齐）

> 每次 skill 大版本更新后回填一行；数据源 = `evals/results/` 时间戳 JSON 的聚合。
> 2026-11-23 起的执行方式：ZCode 子代理**盲答**（只给评测 prompt + id/utterance 列表，不给期望答案），`run_eval.py --from-json` 打分。

| 日期 | 版本 | 套件 | 结果 | 备注 |
|---|---|---|---|---|
| 2026-09-21 | 22.x | route 33 例 | 33/33 | 首轮基线（结果目录首份） |
| 2026-09-24 | 22.x | route 33 / trigger | 33/33 / pass | lint/desc_overlap 上线 |
| 2026-10-09 | 23.0 | route 38 例 | 38/38 | +R34-R38（新路由/域校准/深审查 near-miss）；sync_prompts 修复 prompt 快照漂移 |
| 2026-10-10 | 23.2 | route 38 例 | 38/38 | router 瘦身（25.7→19.5KB）+ route_index.md 外置，评测 prompt 并入索引表——瘦身零回归 |
| 2026-10-10 | 23.4 | chart 18 例 | 18/18 | 图型选择回归套件上线；三层路由链验证 |
| 2026-10-10 | 23.2 | 机检套件 | consistency 0E/0W · lint 0E/0W · freshness 0E/0W · plot_* 52=52 | postcheck 新增 A11/DOM/E7 三启发式 |
| 2026-11-23 | 24.0 | 机检套件 | consistency 0E/0W · lint 0E/0W · freshness 0E/0W · plot_* 52=52 · `api_check` ov 167 个存在 / 0 缺失 · `scop_api_check` 0 FAIL（58 WARN = 本机 scop 0.8.9 尚未升级）· cns_style 三套渲染 harness 全 PASS | 路由重构 + 护栏合并 + scop/omicverse 版本对齐后的回归 |
| 2026-11-23 | 24.0 | trigger 15 例 | 15/15 | 首轮即过，评测夹具未改 |
| 2026-11-23 | 24.0 | route 41 例 | 首轮 35/41 → 夹具修正后 **41/41** | 首轮 6 条失败全是知识查询型，根因在评测模板：要求"必须从子 skill 列表里选，否则 NONE"，与用例期望的 reference 路径矛盾；另有 5 条用例的期望值带 `ref:` 前缀（打分器已归一化）。执行型 29 条 + 负例 2 条 + bloat 3 条两轮全过 |
| 2026-11-23 | 24.0 | chart 22 例 | 首轮 17/22 → 夹具补全后 **22/22** | 首轮 5 条失败：4 条是评测模板缺规则（velocity / Ripley / 扰动 / 细胞周期，规则本身在 figure_guide §0.1），1 条是模板给了两个合法选项。模板补全后的通过**不构成独立证据**；首轮即过的 17 条两轮一致 |
| 2026-12-22 | 25.0 | 机检套件 | lint 0E/0W · consistency 0E/0W · freshness 0E/0W · desc_overlap 0E/0W · plot_* 52=52 · tool_registry 71 条目全带 example | 简化重构后的回归：路由合并为单表、护栏去编号、12 个知识文档删除。consistency_check 重写：C3 全库死链扫描（子 skill 相对路径按其自身目录解析）、C4 旧编号护栏写法回归检查、C5 tool_registry example 行检查；旧 C3/C5/C7（规则编号连续性）随编号体系移除 |
| 2026-12-22 | 25.0 | tool_registry example 冒烟 | 31 个入口真调通过 | 新增的 example 行以合成数据 / 合成 AnnData 真调；修正 2 处（`plot_qc_cards` 的 covariate、`plot_cnv_heatmap` 的 chrom/groups 都要 Series 而非列名/列表），`plot_pseudotime` 补前置说明。未冒烟：需 liana 预计算、需真实空间坐标、scvelo 原生的入口 |
| 2026-12-22 | 25.0 | route 41 例 | **41/41** | 子代理盲答（只给 prompt 模板 + id/utterance，两批），首轮即过。R31 期望值 figure_templates.md → figure_guide.md §6；执行型 29 + 知识查询 7 + 负例 2 + bloat 3 全过 |
| 2026-12-22 | 25.0 | trigger 15 例 | **15/15** | router description 与 HEAD 字节一致，首轮即过 |
| 2026-12-22 | 25.0 | chart 22 例 | **21/22** | 唯一失败 C04 是夹具歧义：模板第一层写「矩阵值跨零 → 发散 heatmap(RdBu_r)」，用例 note 也写「或发散 heatmap」，但 expected 只接受 `plot_stats_dotplot`；盲答这次落在 heatmap 分支。`chart_prompt.md` 与 `chart_cases.yaml` 本轮字节未变——与重构无关，不改期望值，留给「评测夹具自检」 |
| 2026-12-22 | 25.0 | 引擎升级回归（omicverse 2.3.1→2.5.0、scop 0.8.9→0.9.2、Seurat 5.5.1→6.0.1） | `api_check` 存在 157/157 · `api_check --kwargs` 208 个调用 0 ERROR / 9 UNVERIFIED（逐条读源码或真跑确认）· `scop_api_check --strict` 281 存在 / 0 FAIL / 0 WARN · 模板真跑 5 个 Part（A sc_basic / B annotation+downstream+bulk / C spatial / D+E 补探针）· cns_style 57 张基线 | 新增 `api_check.py --kwargs`（AST 解析代码块，按真实签名核对实参），一跑即抓出模板 12 处实参不符 + 若干语义错误（见 pitfalls.md API 表）。omicverse 2.5.0 唯一的破坏性变更是 `ov.pp.qc` 改为返回副本。cns_style：57 张基线里 6 张是孤儿（p1–p3/q1–q3，无脚本产出）、5 张抖动点未固定种子而运行间不同；用 2.3.1 的 wheel 做 A/B 渲染证明其余差异是基线后代码演进而非升级所致；升级本身只让 `plot_venn` 失去出图（已加 venny4py 兜底）。Seurat 6.0.1：API 快照 0 移除 / 20 新增 / 12 个只增形参，13 个相关包加载与搜索路径冲突无变化 |
| 2026-12-22 | 25.0 | scop 主链路真跑（合成 6 供体 × 400 细胞 × 6000 基因，Seurat 6.0.1） | RunStandardWorkflow ✓ · RunIntegration(Harmony+LISI+metrics) ✓ · RunDEtest(edgeR 样本级) ✓ · VolcanoPlot/DEtestPlot ✓（需 group.by/test.use）· RunMilo ✓ · RunPropeller ✓（8 分钟）· RunCellQC ✗ 缺 decontX | 只收 `...` 的 `RunDEtest` 查不了形参，靠真跑：拼错参数会报错不被吞；结果表自带 `sample_number1/2`。`srt=` 别名本版不报警 |

## 待建（staged，见 pitfall_inbox）

- **causal lift 成对评估**：with-skill vs without-skill 同题双臂 + 置换检验——挑 3–5 个"无 skill 会犯 A2/A19 错"的场景。
- **端到端任务基准**：固定 3–5 条（PBMC3k 注释 / 模拟空转 domain / 已知阳性 pseudobulk DE）+ ground truth 打分。
- **prompt-bloat 用例组**：噪声指令下的路由稳定性（现有 R39–R41 三条 bloat 用例已过）。
- **评测夹具自检**：期望值格式与模板输出要求的一致性应由脚本校验（本轮两处矛盾都是盲评才暴露）。
- **模板调用真跑基准**：把 `~/zjobs/ov25_verify/verify_part*.py` 收进 `scripts/tests/`，升级后一键重放（现在只留了日志）。
