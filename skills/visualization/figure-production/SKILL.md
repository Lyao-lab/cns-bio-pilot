---
name: figure-production
description: 生信发表级图表——逐张迭代设计（看上一张结果决定下一张画什么）→ 每张独立出图验证（png+pdf 双格式落盘，per-figure ipynb 一面板一 cell）→ deck/composite 由单图拼装。当用户要画生信图、做发表级 figure、设计主图、拼图、UMAP/volcano/heatmap/dotplot/空间图/PAGA/轨迹/细胞通讯图/云雨图/斜率图/棒棒糖图/QC 卡片/趋势小倍数/空间放大图/Sankey 命运流/CNV 热图（inferCNV 可视化）/轴梯度（zonation/边界带/距离梯度）/克隆扩增（TCR 追踪）时触发。
---

# Figure Production (Per-Panel Render → Assemble)

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。

## 边界

- **DE 还没算**（诉求是"找差异基因"，画图只是顺带）→ `single-cell/omicverse-pipeline` §8.5
- **KM/生存曲线** → `general-bio/omicverse-bulk`；**机制示意图**（无数据）→ `visualization/scientific-schematics`；**多页 PPT** → `presentation/scientific-slides`
- 图型拿不准 → `references/figure_guide.md` §0（分析输出 → 图型；数据形态 → 图型；域偏好）

## 导出契约（所有绘图代码强制）

1. **一面板一文件、双格式**：每个面板经 `save_panel(fig, 'X_name', fmt='png+pdf')` 独立落盘（PNG 自检 + PDF 矢量交付）。禁止只存在于拼接大图或 slide 里的面板；禁止只出 PNG 不出 PDF。
2. **一 figure 一 notebook，一图一 cell，只依赖 setup cell**：每个 cell 自包含（setup 提供的 imports + 数据 + 绘制 + `save_panel`），改一张图只跑那一个 cell（3–95 秒），不整本重跑。cell 上方英文 markdown 一句话说明。`.py` 面板脚本与 notebook cell 镜像：CLI 批量渲染用 `.py`，迭代用 ipynb。入口函数在内核里要返回空参数（`sys.argv` 在内核里是 `-f connection.json`，直接读它会静默什么都不画）。
3. **PPT / composite 由单图拼装**：deck 用 `figure-grid` 等布局直接引用各面板文件；composite 只是打印版附加产物。幻灯片里的每张图都能回溯到磁盘上的独立 png+pdf。
4. **面板不在磁盘上时，构建直接报出画它的 cell 名**，不静默跳过。

## 画前

- 选图型：`references/figure_guide.md` §0 → 入口与示例：`references/tool_registry.md`（每个 `plot_*` 一行 `example`；全部参数看 `scripts/cns_style/` 的 docstring）。
- 整篇 fig 的顺序、每张主图讲什么：`references/figure_guide.md` §6。用户已明确给出结论时（"画一张 UMAP 按 cell type 着色"）直接画，不需要先搭故事。
- 用户偏好（不画圈/轮廓、焦点色最饱和、比例尺跨切片一致、幻灯片有效字号 ≥9pt、图内不放长文字）：`references/figure_guide.md` §5——违反 = 返工。
- 先定大框架再逐张画：main message（一句话、论证性）、叙事弧、大致 panel 列表（每 panel 一句 take-home + 图型）。框架是骨架，细节随每张的结果调整。

## 标准结构

```python
# === setup cell（只跑一次）===
import sys; sys.path.insert(0, '<skill 根目录>/scripts')
from cns_style import *
import scanpy as sc, pandas as pd
set_cns_style_journal('nature')
adata = sc.read_h5ad('/home/longyao/data/projects/<项目>/analysis/20261222_annotated.h5ad')

# === panel cell：Panel A — UMAP ===
assert_anndata_keys(adata, obs_cols=['celltype'], obsm_keys=['X_umap'])
fig, ax = plot_umap(adata, color='celltype', save='A_umap')   # → panels/A_umap.png + .pdf，图在 cell 输出里显示

# === panel cell：Panel B — Volcano ===
de = pd.read_csv('tables/20261222_pseudobulk_de.csv')
fig, ax = plot_volcano(de, save='B_volcano')

# === 最后一个 cell：拼图（可选，打印版）===
# python skills/visualization/figure-production/scripts/main.py --input panels/A_umap.pdf panels/B_volcano.pdf --output figure1.pdf --dpi 300
```

- 绘图前 `assert_anndata_keys`（报错带可用选项）；大 cohort 用 `cohort_params(adata.n_obs)` 联动调 size/alpha/figsize。
- `save_panel` 内置 `finalize_figure`（图例外移、重叠告警、栅格化告警），自动建目录；`show=False` 批处理不显示。不要手写 `fig.savefig`。
- 标题、刻度、图例的画布级重叠另跑 `assert_no_text_overlap(fig)`；加构/裁剪/缩放后断言全部文本在画布内（`scripts/edge_sweep.py`）。
- 命名色板用 `ForbiddenCityBridge` / `palette_from_names`，不逐张手写颜色。
- 没有 Jupyter 内核（CLI 执行）时同样落账：`python scripts/nb_log.py <figure 的 ipynb> -t "Panel A" -c panel_a.py -f panels/A_umap.png`。

## 画后验收（每张）

看渲染后的 PNG，结论带位置证据（哪个面板、哪个角）；视觉模型会幻觉，拿不准对像素或代码复核。

- 这张图讲了它该讲的 take-home 吗？
- `finalize_figure` 与 `assert_no_text_overlap` 过了？比例、配色 manifest（同细胞类型同色、统计量 RdBu_r、表达量 viridis、非显著灰）、字号（最终显示 ≥8pt）？
- 空间图：scale bar 有且跨切片一致；同 figure 配了定量伴随面板（"在哪里"→"差多少"）；跨阶段共享色标。

不满意 → 只重画这张。同一张图一晚重排五六次，说明没先冻结约束——先定画布尺寸（= 插入框）、版式、面板数、每面板一句话结论，再画。

## 上一张的结果决定下一张

每画完一张问三句：这张显示了什么没预料到的？下一张原定的设计还有意义吗？顺序对吗？框架不变，细节跟着数据走——发现某群是主角，下一张就聚焦它的亚群，而不是照原计划画全量概览。

## 拼图与 deck

- 拼图脚本 `skills/visualization/figure-production/scripts/main.py`（`assemble()` API，示例 `skills/visualization/figure-production/scripts/example.py`）：只做排版（label 位置、间距、DPI），不改内容；比例不对回去重画那张。PDF 是唯一源文件，PPT 嵌图时 `build_deck.py` 自动转 300 dpi PNG。
- deck：`presentation/scientific-slides`（outline.json → `build_deck.py` → QA）；多面板组合体的流水线、缓存、像素门 → `references/bigfig_deck_playbook.md`。
- 交付前机检：`skills/presentation/scientific-slides/scripts/qa_deck.py` + `skills/presentation/scientific-slides/scripts/validate_presentation.py` + `scripts/edge_sweep.py` + `scripts/deck_gate.py`；数字门 → `references/deep_review_protocol.md`。

## 工具

- `scripts/cns_style/`——`plot_*` 统一入口（ov.pl 优先、mpl 兜底）、`save_panel`、`finalize_figure`、`assert_no_text_overlap`、`stamp_panel`、`direct_label`、`layout_labels`、`cohort_params`、`alpha_ramp`、`focus_ramp`、`mark_events`。
- `references/tool_registry.md`——每个函数的 inputs / outputs / 路由 / example。
- `references/figure_guide.md`——选图、版面、坑、用户偏好、主图组织。
