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

## 待建（staged，见 pitfall_inbox）

- **causal lift 成对评估**：with-skill vs without-skill 同题双臂 + 置换检验——挑 3–5 个"无 skill 会犯 A2/A19 错"的场景。
- **端到端任务基准**：固定 3–5 条（PBMC3k 注释 / 模拟空转 domain / 已知阳性 pseudobulk DE）+ ground truth 打分。
- **prompt-bloat 用例组**：噪声指令下的路由稳定性（现有 R39–R41 三条 bloat 用例已过）。
- **评测夹具自检**：期望值格式与模板输出要求的一致性应由脚本校验（本轮两处矛盾都是盲评才暴露）。
