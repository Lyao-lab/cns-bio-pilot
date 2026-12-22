---
name: scientific-slides
description: 用 python-pptx 或 LaTeX Beamer 生成科研演讲幻灯片，覆盖正式会议 talk 与内部组会/lab meeting/进度汇报两类场景。当用户要做 PPT、幻灯片、slides、汇报、beamer、presentation、组会、lab meeting、project review、周报月报时触发。纯代码生成，不依赖 AI 生图 API——嵌入真实分析图（UMAP/火山图/空间切片等），outline.json 驱动，含 readability 契约与几何 QA。
license: MIT
allowed-tools: Read Write Edit Bash
---

# Scientific Slides

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。

## 何时不用

论文正文 / Methods / figure legend → `presentation/manuscript-writing`；单张发表级图 → `visualization/figure-production`；机制图 / 流程图 → `visualization/scientific-schematics`。

## 原则

- **Deck as Code**：`outline.json` 是唯一源；脚本渲染 `.pptx`；QA 循环验证版面。改源不改产物。
- **图为主，文字在备注**：每页以真实分析图为主体（占内容区 ≥70%）；解读、take-home、数据出处、统计信息写在 PowerPoint 备注栏。讲解者看备注，观众看图。
- **语言三层**：嵌入图内部英文（与发表级 figure 同一张）；页面标题/结论/图注按受众语言（国内汇报中文），用生物学语言不夹内部代号；备注中文。
- **标题是结论句**（assertion-evidence），禁止 "Results" / "Analysis" 式标签标题。
- **图形式多样**：禁止连续 3+ 张相同图型；不要大量用 bar chart。
- **有效字号 ≥9pt**（按实际显示尺寸量）；**标题下不加装饰线**（AI 生成幻灯片的标志）。
- 每页备注两段：【方法】【意义】白话，方法名括号保留；统计边界用白话（"名义显著、多重校正后不显著 = 提示性证据"）。

## 汇报弧

构建汇报前先过一遍逻辑链：因果链里有跳步或缺证据的地方，先补分析，不带着漏洞做 PPT。假设台账里哪条 supported、哪条还是 post-hoc，决定了哪些页能用结论句、哪些只能写"观察到"。

### 标准 10 页

| 页 | arc_role | 内容 | 标题示例（结论式） |
|---|---|---|---|
| 1 | hook | 临床/生物学问题 + 现有认知的不足 | "POP 的纤维化机制不明：谁是驱动者？" |
| 2 | design | 队列 + 技术组合 + 分析流程 | "10 例配对 scRNA + Visium 多模态设计" |
| 3 | atlas | UMAP 全景 + 组成（**UMAP 全场只用一次**） | "10 cell types identified; Fibro dominant (44%)" |
| 4 | finding-1 | 组成变化定量（因果链第一环） | "Fibroblast expand 13pp in POP (padj<1e-40)" |
| 5 | finding-2 | 亚群细分 / 分子变化（第二环） | "Quiescent_1→2/3 rewiring, CXCL12↑" |
| 6 | mechanism | 通讯 / 轨迹 / GRN（第三环） | "CXCL12-CXCR4 is the top Fibro→Mac axis" |
| 7 | spatial | 空间验证（正交证据） | "CXCL12+ Fibro and M2 co-localize in fibrotic zones" |
| 8 | sowhat | 功能 / 临床意义 | "CXCL12-CXCR4 axis: potential anti-fibrotic target" |
| 9 | model | 模型图 / 总结图 | "Proposed model: Fibro-Mac positive feedback loop" |
| 10 | takehome | ≤3 条 take-home | "3 key findings: rewiring / CXCL12 / spatial niche" |

空间图必须配定量 panel（箱线/距离曲线），单独的"好看切片图"不构成证据。

### 场景预设

| 场景 | 时长 | 页数 | 背景:方法:发现:讨论 | 诚实边界 |
|---|---|---|---|---|
| 会议 talk | 10–20 min | 10–15 | 1:1:6:2 | 结论措辞保守 |
| 答辩 | 30–45 min | 20–30 | 2:2:5:1 | 可行性 + 前期基础重 |
| 基金 pitch | 10 min | 8–10 | 1:1:6:2 | 创新性 + 前期数据重 |
| 周报/月报 | 5–10 min | 5–8 | 0:0:7:3 | 诚实标 "exploratory"（走组会模式） |
| 年会 seminar | 45–60 min | 25–40 | 2:2:4:2 | mechanism + validation 加深 |
| Journal club | 20–30 min | 15–20 | 复现原论文弧 | 解构他人论文叙事 |

### 你要论证什么 → 用什么图、什么 variant、备注写什么

| 你要论证 | 图型 | variant | 备注必写 |
|---|---|---|---|
| 有哪些细胞 | UMAP（全场仅此一次） | figure-hero | N + resolution + batch check |
| 谁的比例变了 | 堆叠柱 + 供体级箱线 | figure-dual | n = donors + 检验方法 + padj |
| 哪些基因变了 | volcano + top genes | figure-sidebar | threshold + 校正方法 |
| 什么通路激活 | 富集条形图 | figure-sidebar | 基因集来源 + FDR |
| 谁跟谁通讯 | L-R bubble / heatmap | figure-sidebar | 方法 + scope |
| 细胞怎么转换 | PAGA + pseudotime | figure-grid | kernel + 方向性证据 |
| 在组织中真的发生 | 空间 overlay + 定量曲线 | figure-dual | 距离统计 + 置换检验 p |
| 两种条件对比 | 左右分屏 | figure-dual / split-compare | 对比维度 + N |

图型怎么选看 `references/figure_guide.md` §0。

### 幻灯片组织的 8 个坑（来自一次 16 页瓣膜发育 PPT 的完整迭代）

| 坑 | 解决 |
|---|---|
| 背景信息放太后（组成/QC 拖到最后，读者早忘了 atlas） | 背景紧跟 atlas（S2→S3） |
| 两页讲同一件事 | 合并；或一页定量一页定性 |
| 机制页与发现页隔了几页 | 机制紧跟发现（架构 → 来源解释 → 通讯） |
| 缺 model 页，从发现直接跳结论 | 汇报弧必须有 model 页 |
| 标题字号太大换行（28pt 在窄 slide 换两行；改 20pt 又违反 readability） | 24pt + 标题区高 0.7"（容两行）+ 全宽 12.7"；超长自动 word_wrap |
| figure-hero 覆盖率低（图只占 40%，大量留白） | 图宽高比匹配 slide（2:1）；非宽图用 `max_h` |
| 硬编码 spec 值（图上标 ρ=−0.877 旧值，实际 −0.80） | 永远用 computed 值，print 对照；数字从依据表读 |
| Panel A 的 legend 移位把 Panel B 挤空 | Panel A 已含信息时去掉 Panel B |

### 空转 PPT 的额外纪律

必须有标准去卷积空间图（全切片 × 多细胞类型 × 各时点），不只是 niche bbox；必须有无监督 domain 图（BANKSY/BayesSpace）与去卷积互证；niche bbox 放大 + 全切片对比两张都要；梯度要连续曲线 + 离散热图互证；跨时点的通讯方向变化单时点看不到。

## 工作流：outline.json → build_deck → QA

### Step 1：写 outline.json（唯一源）

字段：`title` / `preset` / `slides[]`；每页 `variant`（布局）、`title`（结论句）、`arc_role`、`image`（面板文件）、`caption`、`notes`。完整 10 页示例 → `references/outline_example.md`。

```json
{"variant": "figure-hero", "arc_role": "atlas",
 "title": "8 cell types; VIC dominant (35-52%)",
 "image": "panels/umap_atlas.png",
 "caption": "Fig 1. UMAP across three timepoints (N=15,000 nuclei)",
 "notes": "VIC 是最大群，三时点组成变化显著。"}
```

图内部英文；title / caption 按受众语言；`notes` 中文写解读（take-home + 关键数字 + 讲解提示）。

### Step 2：渲染

```bash
python scripts/build_deck.py outline.json -o presentation.pptx     # PDF 面板自动转 300 dpi PNG（需 pymupdf）
soffice --headless --convert-to pdf presentation.pptx               # 可选；Linux 需 fonts-noto-cjk
```

`build_deck.py` 给每个文本元素设 `font.name = 'Microsoft YaHei'`，PowerPoint 渲染中文正常。

### Step 3：QA 门（三项，缺一不交付）

```bash
python scripts/qa_deck.py presentation.pptx               # 几何：overflow / overlap / 字号低于 readability 契约
python scripts/validate_presentation.py presentation.pptx  # 内容：占位符泄漏 + 结构完整性
python <skill>/scripts/edge_sweep.py <render_dir>           # 像素门：逐页底/右/顶缘深色像素 >1% = 文字出界
```

视觉验收只看渲染后的 PNG（`<skill>/scripts/render_slides.py` → `pdftoppm`），放大到面板级逐页看，结论带位置证据；视觉子代理会幻觉，结论必须可定位、可复核。多面板 / 大 fig deck 施工前读 `references/bigfig_deck_playbook.md`（内容寻址缓存：嵌入 md5 == 源→裁剪→shrink 派生链 md5）。

## Slide Variants（12 种布局）

**布局安全间距**：图片和文字之间留 ≥0.3 in；每个元素有明确 bounding box，`_safe_zone()` 强制检查。同一套 PPT 至少用 3 种布局。

| variant | 用途 | 布局规则 |
|---|---|---|
| `title` | 标题页 | 标题居中 40pt + 副标题 20pt，无装饰线 |
| `section` | 章节分隔 | 单行居中 36pt，留白 >60% |
| **`figure-hero`** | 全宽大图 | 图占满可用区域（0.5→12.8 in），图注在图下方独立行，无文字侧栏 |
| `figure-sidebar` | 图 + 文分屏 | 图左 55%（0.5→7.3），文字右 40%（7.8→12.8），间距 0.5 |
| **`figure-dual`** | 左右双图 | 各 40%（0.5→5.8 / 6.5→11.8），共用标题，各自图注，中间可加一行注释 |
| `figure-top-text` | 图上文下 | 文字 0.8→3.5，图 3.8→7.0，间距 0.3 |
| `figure-grid` | 2×2 四宫格 | 每张 ≤3.5×2.8，间距 0.3，统一标题 + 图注 |
| `scientific-figure` | 2–4 panel | 同 figure-sidebar，子图先拼成一张 PNG；导出后 PIL `ImageOps.crop` 去白边 |
| `results-table` | 结果表格 | 表头 12pt bold，数据 11pt，pass 绿 / fail 红，数字右对齐 |
| `methods-flow` | 流程图 | 水平箭头流，每步一个词 18pt，≤8 步 |
| `bullets` | 纯文字 | ≤4 行，每行 ≤6 词，18pt |
| **`split-compare`** | 左右分屏对比 | 左右各 50%（含标题 + 图 + 文），中间分隔线 0.5pt |

实现级规则（`_safe_zones` 代码、分区规则、内容类型 → 布局推荐）→ `references/slide_variants.md`。

## Preset：cns-bio-light

```
Background white #FFFFFF ｜ Primary Navy #1F3A5F ｜ Secondary Blue #3D7AAB
Semantic Green #2E8B57 pass / Red #E25D5D fail / Orange #E8A838 warning
Body #333333 ｜ Caption #666666 italic ｜ Font Calibri/Arial（标题 Bold）
```

## Readability Contract（qa_deck 强制）

| element | 最小字号 |
|---|---|
| Title | 24pt |
| Body bullet | 12pt（理想 14–18pt） |
| Caption / axis | 7.5pt |
| In-chart label | 7pt（幻灯片上按实际显示尺寸有效 ≥9pt） |
| Footer | 7pt，底部预留 ≥0.25 in |

## LaTeX Beamer（学术 / 正式场合，需要编译 PDF 时）

模板 `assets/beamer_template_{conference,seminar,defense}.tex`；指南 `references/beamer_guide.md`。中文用 `xelatex` + `\usepackage{ctex}`（pdflatex 不支持 CJK）。流程图、公式多用 Beamer；图多用 python-pptx。

## Mode: Lab Meeting（组会 / 进度 / 给 PI 汇报）

进入条件：用户说"组会 PPT / lab meeting / 周报月报 / project review / 给 PI 汇报进度"。与正式 talk 的差异 = **讨论驱动 + 数据诚实边界 + 不虚报进度**。完整工作流 → `references/lab_meeting/lab_meeting_workflow.md`（规则模块 `lab_meeting_rules.md`）。

| 维度 | formal talk | Lab meeting |
|---|---|---|
| Background slides | moderate | **minimal**（团队都懂背景） |
| Data slides | curated polished figure | **原始/中间结果 OK，求反馈** |
| Incomplete results | packaged as conclusions | **诚实标 "exploratory / unresolved"** |
| Next steps | outlook | **明确的提案，开放讨论** |

绝不编造进度、图、结果；会议目标和项目状态不清时**先问再做**；不用装饰性背景页掩盖 blocked 的进度。结构定好后仍走 `build_deck.py` 渲染。

## 按需加载

| 需要 | 文件 |
|---|---|
| 内容 / 设计 / 时间控制的坑 + 10 条原则 | `references/pitfalls.md` |
| 完整 10 页 outline.json 示例 | `references/outline_example.md` |
| 布局实现级规则 | `references/slide_variants.md` |
| Beamer 完整文档 | `references/beamer_guide.md` |
| 时间分配 | `assets/timing_guidelines.md` |
| 图的美学（配色 / 字体 / 不重叠） | `references/figure_guide.md`（skill 根目录） |

输入：真实分析图来自 `visualization/figure-production`（PNG/PDF）；空间切片图来自 `spatial/omicverse-spatial`；环境 `pip install python-pptx Pillow`（无 Node / AI API 依赖）。

## 交付前清单

- [ ] 每个定量 figure 带 N / 检验 / 误差棒（写在备注）；数字从依据表读，不硬编码
- [ ] 没有显著差异就写 "No significant effect"，不编故事；关联 ≠ 因果——"associated with"，regulates / causes 需要实验证据
- [ ] Readability contract 过；无标题装饰线；无占位符泄漏（TODO/lorem/xxx）；scientific-figure ≤4 panel；≤4 bullets、每行 ≤6 词
- [ ] `qa_deck.py` + `validate_presentation.py` + `edge_sweep.py` 全过；渲染图视觉验收带位置证据
- [ ] 小图放大后会糊——preflight 查 DPI；撤回的旧版留盘到用户确认再清理
