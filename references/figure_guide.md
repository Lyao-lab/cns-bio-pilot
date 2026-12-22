# Figure Guide — 选图、版面、坑与用户偏好

> 画图流程与导出契约在 `skills/visualization/figure-production/SKILL.md`；每个 `plot_*` 与辅助函数的参数和用法在 `references/tool_registry.md`（以 `scripts/cns_style/` 的 docstring 为准）；规则与真实翻车证据在 `references/rules.md` §5。本文件只管：选哪种图、版面怎么排、踩过什么坑、用户要什么。

---

## 0. 选图（三层：数据形态 → 分析输出 → 域偏好）

先定框架（哪种图、几张、怎么拼）再动笔；整篇 fig 的顺序看 §6。每张图 save 前过 `finalize_figure(fig)`。

### 0.1 分析输出 → 图型

| 分析输出 | 首选 | 何时换 | 入口 |
|---|---|---|---|
| 细胞类型注释总览 | UMAP 按类型着色——只是"地图"；注释**证据**用 dotplot / heatmap | 基因 >20 或要看分布 → violin | `plot_umap` / `plot_dotplot` / `plot_heatmap` |
| 严谨注释证据（审稿级） | genes × cells heatmap 带类型/样本注释条 | 细胞太多 → 按类均值 heatmap | `plot_heatmap` |
| 比例变化（有重复） | 分组柱/点图，每点 = 一个样本 + 检验 | 条件 >3 → celltype × condition heatmap | `plot_bar` / `plot_bardotplot` / `plot_raincloud` / `plot_milo` |
| 比例变化（无重复） | 堆叠柱 | 只能进 supplement，正文不做条件比较 | `plot_cellproportion` |
| 局部丰度（无预定义 cluster） | Milo beeswarm | 需配类型/空间注释才可读 | `plot_milo` |
| DE 单一对比 | volcano（pseudobulk 前提） | per-cell Wilcoxon 的 DE **不画** volcano | `plot_volcano` |
| DE 多时点/多条件 | 分组散点（x = 组别，y = logFC，每点 = 基因） | volcano 容不下 >1 个对比维度 | `plot_de_scatter` |
| 候选基因验证 | violin / ridge，按类型 + condition 分面 | — | `plot_violin` / `plot_ridge` |
| 轨迹总览 | UMAP 按 pseudotime 着色 | 禁止用 UMAP 形状论证方向 | `plot_umap` |
| 轨迹拓扑/分支 | PAGA / 分支树 | 拓扑断言用图模型，不用 embedding 形状 | `plot_paga` |
| 轨迹基因动态 | gene-along-pseudotime 曲线带 CI——轨迹论文的"证据图"永远是它 | — | `plot_pseudotime` |
| CCC 强度 + 显著性 | bubble / dot（LR 对 × 类型对） | — | `plot_lr_bubble` / `plot_ccc_heatmap` |
| CCC 方向性叙事 | chord（≤8 类型） | >8 类型 → network | `plot_chord` / `plot_ccc_network` |
| CCC 信号角色 | outgoing-incoming pattern heatmap | — | `plot_signaling_heatmap` |
| 组成 movers（3–4 时点 × 类型） | 斜率图，端点直标 Δ | 类型 >8 或时点 >4 → heatmap | `plot_slope` |
| 模块/TF-性状相关（多实体单统计量） | **统计量 dotplot**（色 = ρ，径 = \|ρ\| 或 −log10p，行按值排序） | 实体 × 分组二维 → 同入口 `group_col`；实体 >25 → heatmap | `plot_stats_dotplot` |
| 样本 QC 总览（≤25 供体） | QC 条形卡片 | 样本 >25 → 分位数表 | `plot_qc_cards` |
| 供体级程序得分验证 | 趋势小倍数（点径 ∝ n，标题内嵌 ρ） | 实体 >16 → module × donor heatmap | `plot_trend_grid` |
| 空间局部信号/区域放大 | IF 风格放大图（自动取框 + inset） | 多类型 × 多时点 → 循环调用共享 vmax | `plot_spatial_zoom` |
| 空间单基因表达 | feature plot | 成像平台用单分子点渲染 | `plot_spatial` / `plot_feature_matrix` |
| 空间 + 形态学 | H&E/IF 底图 overlay 或并排 | 形态学结论必须 overlay | `plot_spatial` |
| 空间 niche/domain | 组织 categorical 着色 | **必配定量面板**（"在哪里"+"差多少"） | `plot_spatial` + `plot_nhood_enrichment` / `plot_distance_distribution` |
| 空间去卷积 | 每关键类型一张比例散点图 | 类型 >6 时 per-spot pie 不可读 | `plot_spatial` / `plot_deconv_pie` |
| 空间 CCC | 空间箭头/向量场 + 配受体相邻面板 | 空转 CCC 的最低证据 = 共定位 | `plot_spatial_ccc` |
| scRNA + 空转联合 | 三件套：scRNA UMAP + 同色系空间投影 + mapping score | 只展示投影不做验证 = 审稿拒点 | `plot_umap` + `plot_spatial` |
| TF/regulon 活性 | TF × cluster 活性 heatmap | 定位 → UMAP；比较 → violin | `plot_heatmap` |
| 状态转移矩阵/命运流 | sankey（≥3 阶段拆面板） | 因果链叙事 → PAGA | `plot_sankey` |
| CNV 推断 | inferCNV 式基因组热图 | — | `plot_cnv_heatmap` |
| 沿组织轴/距离的信号 | 梯度曲线 + 分位带 | 单基因 → feature plot | `plot_axis_gradient` |
| 克隆构成/扩增 | composition 堆叠柱；跨时点 → track 折线 | — | `plot_clone_expansion` |
| RNA velocity 流向 | velocity embedding 箭头（n<3 万 cell-level，更大用 grid/stream） | 只看谱系方向 → PAGA + velocity 叠加 | scvelo 原生 |
| Ripley K/L/F | 曲线 + **理论 CSR 参考带**（偏离带才有意义） | 多组 → 分面 | squidpy 直绘 |
| in silico 扰动预测 | 预测 vs 对照 Δ 发散 heatmap + 预测 DE volcano（caption 标 predicted） | **必配 linear baseline 对比** | `plot_heatmap` / `plot_volcano` |
| 细胞周期评分 | S vs G2M 散点按 phase 着色，标象限 % | 沿轨迹 → phase 占比堆叠面积 | `plot_regplot` / `plot_stackarea` |
| 多指标方法/基准对比 | 雷达图（每辐条独立量程） | 指标 >6 或系列 >4 | `plot_radar` |
| 消融/组件贡献 | 同色相 alpha 渐变 bar（完整 = 实） | 需指认每个基线 → 焦点 + 渐褪 | `alpha_ramp` / `focus_ramp` |

### 0.2 数据形态 → 图型（§0.1 未命中或在备选间挑时用）

| 数据形态 | 首选 | 何时换 | 入口 |
|---|---|---|---|
| 1 定性（2–5 组）× 1 连续 | violin + 内箱线 + 供体点 | 大 n 拥挤 → box + 抖动点 | `plot_violin` / `plot_boxplot` + `plot_stripplot` |
| 1 定性（6–15 组）× 1 连续 | 紧凑 violin 矩阵 | 需精确比中位 → box + 点 | `plot_violin` |
| 1 定性（>15 组）× 1 连续 | 按值排序 Cleveland 点图 | 要全分布 → ridge | `plot_bardotplot` / `plot_ridge` |
| **配对**（同供体两条件）× 连续 | paired slope | 对多 → bump / heatmap | `plot_slope` |
| 定性 × 连续 + 重复 | bar + 供体点（**纯 bar 无点不合规**——重复是证据） | — | `plot_bar` / `plot_bardotplot` |
| 连续 × 连续（n<2000） | 散点 + 拟合 + CI 带 | — | `plot_regplot` |
| 连续 × 连续（点海） | 密度（KDE/hex） | 要看离群 → 对数轴 + 抽稀 | `plot_kde` |
| 连续 × 连续 + 分组（≤6） | 色分组散点 | >6 → 分面小倍数 | `plot_regplot`(hue) |
| 连续 × 连续 × 连续 | 散点 + 径编码（**径可辨 ≤3 档**） | 第三维是时间 → 小倍数 | `plot_lr_bubble` |
| 矩阵（可 z-score） | heatmap（行 z，按需行聚类，列按生物学排序） | 类型 × 基因看 marker → dotplot | `plot_heatmap` |
| 矩阵（值跨零） | 发散 heatmap 或 2D 统计量 dotplot | — | `plot_stats_dotplot`(group_col) |
| 构成 × 单时点（≤5 类） | 100% 堆叠柱 | 饼图 >5 类不用 | `plot_cellproportion` |
| 构成 × 时间 | 堆叠面积 | 离散时点 → 堆叠柱 | `plot_stackarea` |
| 1 连续分布 × 单组 | KDE + rug | 需计数 → 直方 | `plot_kde` / `plot_histplot` |
| 1 连续分布 × 多组（≤8） | ridge | >8 → violin 矩阵 | `plot_ridge` |
| 富集结果 | 横条 + gene-ratio 点 | — | `plot_enrichment` / `plot_enrichment_scatter` |
| 有向关系 ≤8 类型 | chord | >8 → network | `plot_chord` / `plot_ccc_network` |
| 空间坐标 × 定性 | categorical spatial（低饱和 ≤20 色，白底） | — | `plot_spatial` |
| 空间坐标 × 连续 | spatial + colorbar（per-type 色标 p98） | 局部结构 → zoom | `plot_spatial` / `plot_spatial_zoom` |
| 沿组织轴/距离 × 信号 | 梯度曲线 + 分位带 | — | `plot_axis_gradient` |
| 有序（伪时间/GA）× 连续 | 曲线 + CI 带；多实体 → 小倍数 | 多时点多条件 → heatmap | `plot_pseudotime` / `plot_trend_grid` |
| 集合交集 | 2–4 组 Venn；>4 组 UpSet | — | `plot_venn` / `plot_upset` |

**美观五元规则**（上表的"为什么"）：感知精度排序——位置 > 长度 > 角度 > 面积 > 颜色（点 > 柱 > 饼，点径编码 ≤3 档）；定性色 ≤26 类，再多必须分面；>6 组同屏不如小倍数；数据墨水比——删网格、删无信息刻度、图例无框；一图一主张，第二个主张开新面板。

### 域偏好（跨表通用约束；决策表命中后再过这一层）

| 域 | 首选池 | 不用 |
|---|---|---|
| 空转 / 发育 / 机制叙事 | 空间散点 · UMAP↔空间双视图 · H&E 并排 + zoom · dotplot · heatmap · 轴/距离梯度曲线 · 箱线/小提琴 + 供体点 · 邻域/共定位矩阵 · LR bubble · 时空矩阵 · schematic | **棒棒糖**（仅用户点名或双统计量 + 置换零带同面板）· **森林图**（换数据级面板）· 雷达图（方法对比专用）· 云雨图（降级为箱线 + 抖动点） |
| 临床 / 转化叙事 | KM / ROC / 森林图（效应量 + CI）· oncoprint · fishplot | — |
| 方法学 / 基准叙事 | 雷达 · 消融渐变 bar · 基准散点 + null 带 | — |

多实体单统计量一律 `plot_stats_dotplot`；棒棒糖、森林图需要显式理由（域匹配或用户点名）。除此之外决策表是指南：命中即用，不中就推理。

### 证据等级与反模式

UMAP / 空间着色是**地图**（索引、定位），heatmap / dotplot / PAGA 是**模式**，曲线 / 散点 + 统计 / 箱线是**定量证据**——每个生物学结论至少配一张定量图；有重复时必须带样本级点 + 检验。

| 反模式 | 正确做法 |
|---|---|
| UMAP 形状论证轨迹方向 | PAGA / gene-along-pseudotime 曲线 |
| 无重复的堆叠柱做条件比较 | 带样本级点的分组图 + 检验 |
| per-cell Wilcoxon 的 DE 画 volcano | pseudobulk DE |
| >6 类型的 per-spot pie | 每类型一张比例空间散点 |
| 空转 CCC 无共定位证据 | 配空间箭头或配受体相邻面板 |
| 只有投影结果无 mapping score | 三件套 |
| dotplot 做唯一注释证据 | 关键结论配 heatmap 交叉验证 |

---

## 1. 开头、配色与调用路径

```python
import sys; sys.path.insert(0, '<skill>/scripts')
from cns_style import *
set_cns_style_journal('nature')   # Morlandi 配色 / Arial / 字号 7-8-10-12-14 / L-frame 轴 / 300-600 DPI
```

- `plot_xxx` 统一入口内部 ov.pl 优先、mpl 兜底；需要精细控制时直接用 mpl，`polish_axes` / `clean_umap_axes` / `finalize_figure` 对两层都适用。
- 配色：定性用 Morlandi Nord（`MORLANDI` / `MORLANDI_EXTENDED`，>12 簇自动降饱和，单 panel ≤26 类）；表达量 / 伪时间 `viridis`（`SEQ_PRIMARY`）；相关 / logFC 用 `RdBu_r` 对称 `vcenter=0`；**灰是语义色**（`GREY_NS`）——非显著、unassigned 一律压灰，显著点才上色；禁 tab20 / jet。全论文同细胞类型同色、同基因同 colorbar 范围（锁 manifest）。可选 ForbiddenCity 命名色板 `ForbiddenCityBridge` / `palette_from_names` 用于图形摘要、综述。
- 大 cohort 用 `cohort_params(n_cells)` 联动调 size / alpha / figsize，不要只调 size。
- 命名色板需要时不要逐张手写颜色。

---

## 2. 版面四铁律

1. **图例右侧外置**：`frameon=False, fontsize=7, bbox_to_anchor=(1.02, 0.5), loc='center left', borderaxespad=0`；>8 条用 ncol=2 或缩到 6pt；右侧被截 → figsize 宽 +1 in 或加大 wspace。不用 `loc='best'`。例外：UMAP 用 on-plot labels 代替图例。
2. **文字不重叠**：`finalize_figure(fig)` 查 `ax.texts`；标题、刻度、图例另做 `assert_no_text_overlap(fig)`。仍有重叠 → 加大 figsize 高度、缩短标题、减少 panel——不是缩字号。
3. **比例不畸形**：UMAP 正方形（`recipe_figsize('umap')`）；空间图 figsize 按 H&E 宽高比；volcano 4:3.5；bar/violin 宽度随组数增长（`recipe_figsize('bar', n_x=N)`）。
4. **画布 = 插入框**：宽高比 ≈ 它在 PPT / 组合体里的位置，字号按最终显示反推。不靠 padding/letterbox 把大画布塞进小框（塞进去后字只剩 3–7pt）。窄面板上 `finalize_figure` 会把图例外移出画布——预先自己放好。锚点 panel 占总面积 40–50%（`width_ratios=[1.8, 1, 1]`）；逻辑相关 panel 间距 < 逻辑分组间距。

---

## 3. 各图型要点（一图一行；参数细节看 tool_registry）

| 图型 | 要点 |
|---|---|
| UMAP / tSNE | size 分档 <10k→8，10–50k→3，50–200k→1，>200k→0.3；`alpha=0.7, edgecolor='none'`；≤26 簇 on-plot 标签（`add_cluster_labels`，白光晕），更多用右侧无框图例；`clean_umap_axes` + `optical_margin(ax, 0.12)` |
| Volcano | figsize (4, 3.5)；top-10 标注（不是 5）；阈值线 `ls='--', lw=0.5, alpha=0.3`；图例放图下方；多时点多组 → 换 `plot_de_scatter` |
| Dotplot | `standard_scale='var'`；`dendrogram=False`（列按生物学排序）；统一 vmin/vmax；>7 类自动分组；点大小上限 ~108（frac=100%），不要 s=420 |
| Violin / Box | 交替背景带；violin α=0.8；spine `#b4aea9`；点 s=1 α=0.4；箱线叠加 widths=0.15；>12 组 rotation=45；单细胞必须先聚合到样本级再画 |
| Heatmap | 行 z-score `vmin=-2, vmax=2`；行聚类、**列固定按生物学**（不画列 dendrogram）；白线分隔组；列注释条色来自 manifest，高 0.1 in/条 |
| Spatial | 组织底图 `alpha_img=1.0`（不透明），spots α=0.85；点径 = 图幅短边 0.8–1.2%（Visium）/ 0.3–0.5%（HD）/ bin 级呈连续面；`edgecolors='none'`；**scale bar 必须有**（长度取 100/200/500 µm 中最接近图宽 1/5 者；`add_scale_bar(color=None)` 按背景自适应），跨切片一致；白底（黑底仅限真实影像）；无坐标轴、无罗盘（方位用 6pt 小字贴组织旁）；colorbar 横置图下方；多时点共享 vmax |
| Bar / cellproportion | y 从 0 起；95% CI；per-sample dots 叠加（s=15，α=0.7） |
| Enrichment bar | 水平条，−log10(FDR) 降序；条右标 gene count；top 10–15；通路名 ≤40 字符；figsize (4.5, 0.35×n_terms + 1) |
| L-R bubble | x = 类型对（sender→receiver，rotation=45），y = 通路；size = −log10(p) ∈ [20, 200]；color = mean expression |
| Feature matrix | `ncols=3`；所有 panel 共享 `vmin=0, vmax=p99`；基因名斜体作 title |
| PAGA / pseudotime | `sc.pl.paga(colors=...)` 的 colors 是复数；边阈值 0.05；基因曲线 LOESS `lw=1.2` + 95% CI `alpha=0.15`；分支拓扑不用单线性曲线 |
| Chord / network | chord ≤8 类型，figsize (5, 5)；>8 → network |
| Radar | ≤3 系列；异量纲指标 `axis_ranges` 必须显式传；顶点标真实点 |
| Stats dotplot | 色 = 值、径 = 幅值；行按值排序；NaN 灰短横占位 |
| Slope | 无图例，端点直标 + Δ；`emphasize` 加粗置顶 |
| Spatial zoom | 自动取框 + inset 红框；细长 niche 的 buffer 用短边 `min(W,H)*0.15` |
| Sankey / CNV heatmap / axis gradient / clone expansion | 见 tool_registry；都要求输入已是整理好的表 |

---

## 4. 实战坑（来自真实 PPT 迭代，每条都踩过）

**空间散点**
- 小 niche 被背景淹没（13w 仅 687/41,923 bins）：niche 点 s≥12，背景 subsample 到 ≤30,000、alpha 0.15。
- 全切片散点 s 太大糊成色块：>20 万 bins 用 s=0.3–0.5；niche 放大图 s=8–15。
- 多 panel 统一 colorscale：`vmax = max(各时点 p95)`，共享。
- 细长 niche 让 panel 显空（占比 <5%）：放大到 niche bbox，或改成梯度曲线。

**dotplot**：点太大重叠（见 §3）；26 类 × 26 基因糊成一团 → 行/列按 lineage 排序 + 分隔线；行名/列名在 `finalize_figure` 移位后消失 → 渲染后检查。

**UMAP 双层注释**：26 亚型 on-plot labels 互相遮挡 → 只标 n>2000 的主要亚型 + 焦点，其余靠颜色；labels 被散点挡住 → `zorder=12` + 白色描边 `path_effects`；同色系深浅区分度差 → 用不同色相；外置 26 行图例太挤 → 按大类分组，fontsize 5.5。

**finalize_figure 的自动干预**：它会把与数据重叠的图例移到意外位置，把面板挤空——画前预先放好图例位置；跑完看 warning（"Legend moved to outside-right"）；面板因图例移位变空 → 删掉冗余面板或把图例放别处。

---

## 5. 用户偏好（fetal_heart 2026-10～12 多轮反馈沉淀；违反 = 返工）

- **不在散点上画圈或轮廓**（convex hull 等），除非用户主动要求；要标 niche 用文字注释或 inset。
- **焦点用最饱和的颜色**（VIC/焦点 = 亮珊瑚 `#E64B35`），非焦点用同系浅色或灰；三时点对比用 alpha 渐变（0.5 → 0.75 → 1.0），不用完全不同的颜色；显著 = 彩色，ns = 灰。
- **幻灯片上的有效字号 ≥9pt**（按实际显示尺寸量，不是画布尺寸）；曾出现 3–4pt 的图内文字，六页里五页不可接受。
- **比例尺跨切片一致**：用户原话「不是图片大小一致，是比例尺长度、标注都一致」。
- 图里不放太多点、不放长文字；解释性的长句放备注或 PPT 正文，不塞进图。
- **森林图「意义不明」** → 换成数据级面板，让读者看到估计背后的 bins / 供体。
- 图要有单细胞/空转特色：着色图负责「在哪里」，配对定量面板负责「差多少」。
- 不堆 30–55% 的底部空白；缩放后字号 <8pt 的面板不进 slide。
- 迭代轮次（aesthetic / coordinate v1–vN）及时归档，不留在交付目录里堆几十个。

---

## 6. 主图组织与期刊格式

**五段式骨架**（203 篇完整结构的 CNS 论文，15/15 领域遵守）：

| 段位 | 位置 | 内容 | 入口 |
|---|---|---|---|
| ① 定场 | Fig 1 | 研究设计 schematic + 队列/时间线 + 图谱总览（UMAP / 空间全景）+ 组成；领域坐标轴在此亮相；QC 下沉 supplement | `plot_umap` / `plot_bar` / `plot_cellproportion` / `plot_qc_cards` + `scientific-schematics` |
| ② 展开 | Fig 2–N | 分谱系逐图推进，或聚焦明星亚群；每图一个谱系 | `plot_dotplot` / `plot_heatmap` / `plot_violin` / `plot_ridge` |
| ③ 空间转折 | Fig 3–6 | scRNA 发现 → 空间定位 / 共定位 / 梯度验证 | `plot_spatial` / `plot_spatial_zoom` / `plot_nhood_enrichment` / `plot_axis_gradient` / `plot_lr_bubble` |
| ④ 机制 | 中后段 | 轨迹 / 调控、状态转换、扰动；CCC ≥2 工具并用 | `plot_paga` / `plot_pseudotime` / `plot_sankey` / `plot_de_scatter` |
| ⑤ 收尾 | 末 1–2 图 | 临床转化（限临床队列）/ 机制 schematic / 湿实验验证 | `plot_forest`（仅临床）/ `scientific-schematics` |

三条排序铁律：先「谁在哪」再「谁跟谁说话」（空间定位在通讯图之前，通讯图惯例放 Fig 5–7）；每张主图只讲一个机制/谱系；独立队列/湿实验验证永远在最后。按最强发现选模板：图谱资源型 / 机制驱动型 / 谱系演化型 / 临床预测型 / 方法型 / 时序过程型——时间序列数据（发育、衰老）开篇用「时空矩阵」。

期刊格式：Nature 系 4–6 张主图 + Extended Data（QC、基准、阴性对照全部下沉）；Cell 系 6–8 张（逐 panel 长 caption）；Nat Commun 7–8 张（机制验证做满）；主图数中位数 6。同一故事投 Nature 系 → 中段每谱系合并；投 Cell / Nat Commun → 展开逐谱系。单张主图 5–9 个 panel；总结 schematic 压轴。

2026 惯例增量：多平台组合成标配；图谱页「UMAP↔空间双视图 + H&E 并排 + niche zoom + 跨平台交叉验证」；统计叙事显式 case-control（n 切片 / n 供体分开报 + 置换 null + 效应量 CI）；验证链四级（RNAscope → 第二平台 → 谱系/干预 → 跨物种 + 队列）。细节见 `references/spatial_frontiers_2026.md` §6。

---

## 7. 展示规范与指针

- 统计标注：星号定义写进图例（`*P<0.05, **P<0.01, ***P<0.001, ****P<0.0001`），优先报精确 P；bracket `lw=0.8, color='#2E3440'`，多组高度错开；`ns` 也标；`add_significance_bracket(ax, x1, x2, pval)` 自动定位。
- 统计量三元组（检验名 + 双侧 + 精确值）、误差棒语义、n 的写法、caption 结构 → `references/presentation_conventions.md`（P 斜体大写、小数写满、效应量必配区间、n = 数值 + 单位词 + 供体 ID、caption 150–400 词、统计数值不直印图面）。
- 拼图：输入 = 已独立渲染 + 验证的 PDF/PNG；panel label 12pt bold 左上；`wspace=0.35, hspace=0.45`；共享 colorbar 合并；比例不对 → 回去重画那张，不在拼图时缩放。
- 组合体（大 fig / deck）的流水线、缓存、像素门 → `references/bigfig_deck_playbook.md`。
