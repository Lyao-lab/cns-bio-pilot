# CNS Bio-Pilot

[![version](https://img.shields.io/badge/version-25.0-blue)](#) [![skills](https://img.shields.io/badge/sub--skills-15-green)](#) [![engine](https://img.shields.io/badge/engine-scanpy%20%2F%20scvi--tools%20%2F%20omicverse%20%2F%20Seurat--scop-orange)](#)

Single-cell + spatial transcriptomics bioinformatics skill library. Router architecture: read `SKILL.md` → pick ONE sub-skill → execute.（版本以 SKILL.md metadata 为唯一源）

## Quick Start

```bash
# 环境（版本见 compat.yaml；用绝对路径调用，不要 conda activate）
~/miniforge3/envs/sc/bin/python  ...          # omicverse 2.5.0 + scanpy/scvi-tools/cell2location/pertpy + cns_style
~/miniforge3/envs/st/bin/python  ...          # squidpy 1.8.2 + decoupler 2.2.0
~/miniforge3/envs/scop_env/bin/Rscript ...    # R 4.5.3 + Seurat 6.0.1 + scop 0.9.2（= 上游 main @ d2245272）

# 重计算前先限线程（BLAS / numba 默认开满全核会超订阅空转）
export OPENBLAS_NUM_THREADS=16 OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 NUMEXPR_NUM_THREADS=16 NUMBA_NUM_THREADS=16

# 装包或升级后
python scripts/api_check.py --diff            # omicverse / pertpy：版本差异 + 文档 API 是否还在
python scripts/api_check.py --kwargs         # 关键字参数级自检：实参 vs 真实签名（升级后必跑）
Rscript scripts/scop_api_check.R --strict     # scop：函数存在性 + 文档里调用的形参名

# 改 skill 任何文件后
python evals/check_all.py                     # lint + consistency + freshness + desc_overlap
python evals/sync_prompts.py                  # 改了路由之后，同步评测 prompt 再跑 route/trigger
```

## 一个任务怎么走

1. **路由** — `SKILL.md` 的 Route 表选一个子 skill（一次只加载一个）。
2. **规则** — `references/rules.md`：护栏（统计单位、数字来源、可复现、措辞）每条带真实翻车证据与机检；指南是默认值。
3. **分析** — 做什么查 `references/analysis/`（decision_guide / analysis_flow），怎么写查 `references/analysis/templates/`；已知坑查 `references/pitfalls.md`。
4. **出图** — `skills/visualization/figure-production`（`scripts/cns_style/` 的 `plot_*` 统一入口）；选图与偏好查 `references/figure_guide.md`，函数用法查 `references/tool_registry.md`。
5. **交付** — `skills/presentation/*`（PPT / HTML 报告 / 手稿）+ 对应机检（postcheck、qa_deck、edge_sweep、deck_gate）。

## 目录

```
SKILL.md                 路由 + 环境 + 护栏摘要 + Key Files
compat.yaml              包版本的唯一来源（含 upstream vs local 的差异与 breaking changes）
skills/                  15 个子 skill：single-cell / spatial / general-bio / visualization / presentation
references/
  rules.md               全部规则：证据、为什么、机检；派发契约（唯一出处）
  pitfalls.md            已知坑：线程/GPU、API 隐藏默认值、坐标与掩膜、Jupyter、matplotlib、IO
  figure_guide.md        选图三层表 + 版面 + 坑 + 用户偏好 + 主图组织
  tool_registry.md       cns_style 每个 plot_* / 辅助函数的 inputs / example
  route_index.md         知识查询型路由全表（grep 关键词）
  analysis/              decision_guide（含五种分析主干）/ analysis_flow / robustness_recipes / stats_convention
    templates/           代码模板（setup / sc_basic / sc_annotation / sc_downstream / spatial / bulk / sc_perturbation_state）
  presentation_conventions.md  caption / 统计量格式 / 空间成对呈现
  deep_review_protocol.md      定稿前的数字门
  spatial_frontiers_2026.md    空转选型与 2026 基准裁决
  bigfig_deck_playbook.md      大 fig / deck 组合体流水线
  pitfall_inbox.md       踩坑一行回流；季度 triage 蒸进 rules / pitfalls
scripts/
  cns_style/             绘图包（52 个 plot_*、save_panel、finalize_figure、assert_no_text_overlap）
  postcheck.py / data_sanity.py / nb_log.py  分析后机检 / 分析前数据门 / 代码台账
  api_check.py / scop_api_check.R            升级后 API 自检
  compose_bigfig.py / deck_gate.py / edge_sweep.py / render_slides.py   组合体流水线
evals/                   路由/触发/图型回归评测 + 结构机检
```

## 设计原则（v25）

- **原则 + 工具 + 坑，不是 SOP 手册。** 规则用名字不用编号，每条写清「为什么」（真实翻车的数字）和「哪个脚本查」；方法选择、怎么搭故事是判断，模型按数据推理。
- **一个事实一个出处。** 护栏只在 `rules.md`，plot API 只在 `tool_registry.md`，坑只在 `pitfalls.md`，主图顺序只在 `figure_guide.md` §6。
- **统计单位是生物学样本。** 单细胞 DE 走 pseudobulk；空间单切片是描述性；共享协变量与循环性先查；零模型要匹配；展示的量必须等于检验的量。
- **引擎按实际用。** scanpy/scvi-tools 与 Seurat 是主力，omicverse/scop 包装层是可选项；只调一个 R 包时直接调原包。
- **版本只有一个来源。** `compat.yaml` 同时记录本机版本与上游最新版；文档不硬编码版本号，升级后跑两个 api_check。
- **坑进文档，不进记忆。** 踩到新坑一行回流到 `references/pitfall_inbox.md`，季度 triage 蒸进 `rules.md` / `pitfalls.md`。

## 版本管理

包版本声明在 `compat.yaml`。升级后：`python scripts/api_check.py --diff` → 更新 `verified_against` → 修掉被删除的 API。
