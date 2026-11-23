# CNS Bio-Pilot

[![version](https://img.shields.io/badge/version-24.0-blue)](#) [![skills](https://img.shields.io/badge/sub--skills-15-green)](#) [![engine](https://img.shields.io/badge/engine-scanpy%20%2F%20scvi--tools%20%2F%20omicverse%20%2F%20Seurat--scop-orange)](#)

Single-cell + spatial transcriptomics bioinformatics skill library. Router architecture: read `SKILL.md` → pick ONE sub-skill → execute.（版本以 SKILL.md metadata 为唯一源）

## Quick Start

```bash
# 环境（版本见 compat.yaml；用绝对路径调用，不要 conda activate）
~/miniforge3/envs/sc/bin/python  ...          # omicverse 2.3.1 + scanpy/scvi-tools/cell2location/pertpy + cns_style
~/miniforge3/envs/st/bin/python  ...          # squidpy 1.8.2 + decoupler 2.2.0
~/miniforge3/envs/scop_env/bin/Rscript ...    # R 4.5.3 + Seurat 5.5.1 + scop 0.8.9（上游 0.9.2）

# 装包或升级后
python scripts/api_check.py --diff            # omicverse / pertpy：文档 API 是否还在
Rscript scripts/scop_api_check.R              # scop：函数存在性 + 文档里调用的形参名

# 改 skill 任何文件后
python evals/check_all.py                     # lint + consistency + freshness + desc_overlap
python evals/sync_prompts.py                  # 改了路由之后，同步评测 prompt 再跑 route/trigger
```

## 一个任务怎么走

1. **路由** — `SKILL.md` 的 Quick Route 选一个子 skill（一次只加载一个）。
2. **护栏** — `SKILL.md` §Guards（13 条，每条带原因）；细则与 A–F 编号在 `references/dispatch_cheatsheet.md`。
3. **分析** — 做什么查 `references/analysis/`（decision_guide / analysis_flow / paper_paradigms），怎么写查 `references/analysis/templates/`。
4. **出图** — `skills/visualization/figure-production`（`scripts/cns_style/` 的 `plot_*` 统一入口）；主图顺序查 `references/figure_templates.md`。
5. **交付** — `skills/presentation/*`（PPT / HTML 报告 / 手稿）+ 对应机检（postcheck、qa_deck、edge_sweep、deck_gate）。

## 目录

```
SKILL.md                 路由 + 护栏 + 环境表
compat.yaml              包版本的唯一来源（含 upstream vs local 的差异与 breaking changes）
skills/                  15 个子 skill：single-cell / spatial / general-bio / visualization / presentation
references/
  dispatch_cheatsheet.md 规则 A–F（执行者必读；派发子任务时注入）
  analysis/              决策层（decision_guide / analysis_flow / paper_paradigms / robustness_recipes / stats_convention）
    templates/           代码模板（setup / sc_basic / sc_annotation / sc_downstream / spatial / bulk / sc_perturbation_state）
  plotting_reference.md  绘图代码速查        figure_guide.md   视觉规格 + 图型决策表
  figure_templates.md    主图顺序模板库      domain_exemplars.md  45 篇代表作的主图序列
  story_builder.md / discovery_miner.md      结果 → 发现 → 故事
  spatial_frontiers_2026.md                  空转选型与 2026 基准裁决（季度 review）
  deep_review_protocol.md                    定稿前的数字门
scripts/
  cns_style/             绘图包（52 个 plot_*、save_panel、finalize_figure、assert_no_text_overlap）
  postcheck.py / data_sanity.py / nb_log.py  分析后机检 / 分析前数据门 / 代码台账
  api_check.py / scop_api_check.R            升级后 API 自检
  compose_bigfig.py / deck_gate.py / edge_sweep.py / render_slides.py   组合体流水线
evals/                   路由/触发回归评测 + 结构机检
```

## 设计原则（v24）

- **规则少，带原因。** 护栏只有 13 条，每条写清"为什么"和"哪个脚本查"；方法选择是判断，不是规则（`references/guards_vs_guides.md`）。
- **统计单位是生物学样本。** 单细胞 DE 走 pseudobulk；空间单切片是描述性；共享协变量先校正；展示的量必须等于检验的量。
- **版本只有一个来源。** `compat.yaml` 同时记录本机版本与上游最新版；文档不硬编码版本号，升级后跑两个 api_check。
- **只写验证过的 API。** 包装层（omicverse / scop）的参数名会漂移，写错的名字常被 `...` 静默吞掉——所以 `scop_api_check.R` 核对形参名。
- **引擎按实际用。** scanpy/scvi-tools 与 Seurat 是主力，omicverse/scop 包装层是可选项；只调一个 R 包时直接调原包。
- **坑进文档，不进记忆。** 踩到新坑一行回流到 `references/pitfall_inbox.md`，季度 triage 蒸进正式文档。

## 版本管理

包版本声明在 `compat.yaml`。升级后：`python scripts/api_check.py --diff` → 更新 `verified_against` → 修掉被删除的 API。
