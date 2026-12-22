# Rules — 护栏、指南与派发契约

> **谁读**：任何写/跑分析或绘图代码的执行者——主 agent 自用，或被派发的子 agent（它看不到主会话，spec 里写一句「读 `references/rules.md`」就把纪律带过去了）。
> **格式**：规则｜为什么（真实翻车的数字）｜机检。标「指南」的是默认值，偏离写理由即可；没标的是护栏，违反 = 结果错。
> **配套**：已知坑位与隐藏默认值在 `references/pitfalls.md`；图的视觉规格与用户偏好在 `references/figure_guide.md`；统计口径在 `references/analysis/stats_convention.md`。

## 0. 怎么用这些规则

- 护栏是不变量（统计单位、数字来源、counts 层）；指南是默认值（选哪个聚类、图怎么排、几种 CCC 方法）。把「选 STAGATE 还是 BANKSY」当铁律会在不合适的数据上硬套；把 pseudobulk 当可选就会忘。
- 优先级：**用户指令 > 数据证据 > 护栏**。用户明确要求 per-cell DE 时先确认意图，确认后照做，产物加 caveat。
- 规则没覆盖的新平台/新方法：回到四个问题——统计单位对吗？重复独立吗？口径声明了吗？可复现吗？——落法写进日志供用户校准。
- 不要为每条规则跑一遍流程：护栏必过，指南按数据需要挑；拿不准就并行试 2–3 个方案比结果，参数变异常大于方法变异。
- 同一步失败 ≥3 次：停下读完整 traceback、做最小复现，不赌重试。中途崩溃（OOM、内核死、超时）如实报 traceback，由研究者决定是否重试。

## 1. 证据的单位

**统计单位是生物学样本（供体/切片），不是细胞或 bin。** 单细胞 DE、相关、差异丰度、扰动评分都走 pseudobulk（sample × celltype 聚合 → DESeq2/edgeR，用 `layers['counts']`；≥3 重复，否则标 exploratory）；细胞/bin 级只作可视化。细胞级检验的 n 是假的：per-cell ρ=−0.126（P<1e-3，n=9,756 细胞）在供体级是 −0.270（n.s.）；LIANA 对供体混合的核做池化标签置换，64% 的配对「显著」；14k 核给 P=3.7e-41。一个头条机制主张（FB_collagen 主导）换成配对供体 pseudobulk 后 q=0.177–0.717，按预设的降级规则撤下。细胞类型比例之和为 1：不做卡方/Fisher，用组成感知方法（Milo / scCODA / propeller）。机检：`scripts/postcheck.py`。

**每个产物写明 N（供体/细胞/切片分开数），join、filter、取交集之后核对样本集合。** 静默丢供体是最常见的假象来源：15 供体的热图只剩 8 个；「每窗 3 供体」实为 3/2/4/1/5。写 `assert set(df.donor) == expected`。单供体效应要点名：「活化 VIC」126 个核全部来自一个供体。机检：`references/deep_review_protocol.md` §1。

**空间每阶段单切片 = 描述性（n=1），bin 之间不独立。** 不做组间推断；区间用空间块 bootstrap，比较用供体级置换（`references/analysis/robustness_recipes.md` R1/R2）；措辞按三层口径（`references/analysis/stats_convention.md`）。40 万个 bin 的 Mann-Whitney 必然 P≈0。snRNA 供体模型提供定量支持，空转提供位置；被 cell2location 用作参考的同一份 snRNA 不是独立验证。

**n=1 切片上的参数网格不可证伪——报全部设置，不挑好看的。** 每期 n=1 时网格里总有一组设置碰巧满足条件：同一张切片上 cell2location 的 vCM-2 比例随设置从 1.7% 到 71%，RCTD 从 5% 到 68%。规则先写进 analysis_log 再算第一个数；全部设置报成规格曲线（设置 × 切片热图 + 按效应量排序的区间图 + 满足判据的设置数）；用已知标签（按供体留出、按切片深度抽稀）衡量每组设置的判别力，与多数类基线和监督分类器比较；趋势只出现在判别力接近基线的设置里，就写「反映的是某个基因的检出模式」，不写「亚型趋势」。不事后放宽阈值救结果；ROI 变体不按结论挑。看过结果后改规则要单列「规则更正」，注明时间与原因。

**共享协变量先校正（孕周/年龄/批次/测序深度）。** 它们会制造相关：ρ=0.51 校正后≈0，且残差与对照细胞类型共享 = 非特异。测序深度是最隐蔽的一个：VIC「状态」其实是 UMI 分区（99.1% 的 mesenchymal 核低于中位 UMI），depth-matched 后 97% 的差异消失；通路方向随归一化翻转（GO regulation of heart contraction：CPM 下 −0.70，median-of-ratios 下 +0.49）。解释共变前做偏相关、分层或回归校正并报告前后，配一个「本不该有信号」的负对照伙伴细胞类型；引用通路趋势前跑一次归一化敏感性。

**查循环性。** 响应基因集不含配体本身（原 VIC 响应含 POSTN，是 part–whole 相关；换成 COL1A1/FN1/TNC 后预设的降级规则触发）；协变量不含被检状态（CM 协变量里含被测状态，冠脉耦合 0.072 → 去掉后 0.018，判定从「符合」翻到「部分符合」）；按 X 选出的 signature 不在 X 上打分（按 GA 关联选出的基因集对 GA 的 ρ=+0.975 是循环；留出 ρ 0.78/0.76/0.62 对样本内 0.99，匹配随机集也能到 +0.56——只有跨细胞类型迁移是特异的）。

**零模型要匹配。** 小基因集用全基因组零模型会高估显著性（4 个脂质基因在 19w 的 P 从 0.000999 更正为 0.201——改为子集层面的基因标签置换）；用表达 × 检出谱匹配的随机基因集作对照（hub 基因集的 1,000 组匹配集本身随 GA 上升 +0.52/+0.50/+0.47——AUCell 的上升是排名组成的全局漂移，不是 regulon 特异）；偏态零分布用尾部 P，不用 |·| 对称 P（13w：观测值在 97.5% 分位之上却给 P=0.315）；n=15 的 Spearman 落在 1/840 的格点上，并列要两侧都计；置换检验报分辨率下限（999 次只能写 P<0.001；1/1001 是地板不是 P 值）。

**几何锚点、掩膜、注释先过验证门，再算任何统计。** 心内膜锚点取「任意 EC_endocardial-argmax bin」时，深度 t 是非单调的距离比值场（13w LV：52% 的壁 bin 落在最内膜那个 bin 里）；cavity-Voronoi 把室间隔劈成两半，「LV」ROI 实为 52% D01 + 37% D04，「RV」93% 是小梁区；CM_conduction 不是 SAN（ISL1 0%、SHOX2 0.4%、TBX18 0%）→ 代理门 FAIL，对应分支判「无法检验」而不是「不一致」。掩膜从不可变源重建、记 SHA256、幂等重算；现役版本写明，旧版明令禁用（曾把 v2 当 v3 读，零个新室间隔 bin 被当成总计上报）。

**空间「区域」先验明身份。** 在原生坐标 + 正交影像（ssDNA/H&E/DAPI）上确认掩膜真的盖住目标解剖，再做区域统计；聚类、反卷积、阈值得到的掩膜不是解剖真值（「瓣膜」放大图实为心房壁，3 次撤回）。去卷积丰度 ≠ 细胞存在：稀疏信号配 marker 共表达核对；cell bin 数约为 cell2location 估计的一半（35–51%），两者逐 bin 相关≈0。

**注释是假说。** 先谱系后亚型；自动注释后用 marker 核对；没 marker 的簇标 Unknown；命名基因必须在该状态最高（「MEIS2+」里 MEIS2 并不高）。VIC 从 10,980 重注释为 1,155 后，旧 VIC 的 SCENIC/DE/通路/velocity 全部重做。注释器共享数据库时（CellTypist + SCSA）不计为独立证据。

**设计先行：分析救不了设计缺陷。** 批次与条件不可分离 → 不做跨条件比较；参考集的组织/状态/分辨率不匹配 → 只注释到大谱系；每条件 <3 生物学重复 → exploratory；依赖栈在最小数据上跑不通 → 现在修环境。

**每步之后看结果，错了再走下一步。** QC 后看每样本 mt%、doublet 率、细胞数（一个样本丢 >50% 细胞、doublet >30% 停）；聚类后看 marker（marker 满天飞或无处存在、一个簇混谱系停）；DEG 里 housekeeping 不得靠前（ACTB「显著」、全是上调、大量 |logFC|>10 停）；富集的 leading edge 不是同一批基因；CCC 看配体在 sender、受体在 receiver、不靠单一方法；轨迹的 root 表达已知 root marker。

**ML 类任务三隔离**（分类器/扰动预测/基础模型）：样本级划分训练测试、优先外部验证、交付前查泄漏（in-sample 0.99 vs 留出 0.78）。泄漏 = 把过拟合当发现。报告附划分方案。

## 2. 数字是真的

**每个数字、数据集、accession、API 有来源**，缺失标 `[AUTHOR TO SPECIFY]`。LLM 会编 Ensembl ID、GEO accession、PMID/DOI；每个「文献说」的主张分三级——SUPPORTED（方向一致）/ TENSION（与文献相反，重构措辞）/ NOVEL（本项目新观察，不得引为已知）。机检：`scripts/postcheck.py`。

**每个统计量写清口径：X 是什么、Y 是什么、在哪个单元上算、怎么聚合。** 同一问题可以按层级（marker/全基因/谱系）、分辨率（bin50/100/200）、聚合（供体均值/池化）分别报，冲突本身是方法学发现。per-cell 校正表达与 donor-pseudobulk 可以给反向趋势（NPPA 实例）——组成性结论默认 donor-pb。

**展示的量 = 检验的量。** 面板画的指标、聚合方式、N 与检验一致；为展示做的变换在图注说明（热图画靶基因均值而检验用 AUCell 活性；「snRNA↔空间 ρ=0.80/0.17」图注写跨模态一致，实际算的是切片内深度耦合——拆开后 marker 级 ρ 0.78–0.83）。机检：`references/deep_review_protocol.md` §1/§4。

**多重校正族 = 实际检验的全部假设数，开跑前写明**，不得事后缩小；校正后仍显著才叫「显著」（16 个预注册检验里只有 1 个过 BH）。「0/45 BH 显著」是多重性阈值——中位 ρ=+0.51 要照写。头条关联过负对照（对照伙伴细胞类型、标签置换、对照 KO、无关基因集模块；每个头条至少配一个，见 `references/analysis/robustness_recipes.md` R9）：Control-KO 自身位移 −0.062；「新模块」是 POSTN 改名；负对照要断言干净。机检：`scripts/postcheck.py`。

**数字在构建时从依据表读，不从记忆或旧 deck 转抄。** 终稿 figure 的每个 panel 一张依据表（`analysis/tables/fig_tables/<fig>/<panel>__<内容>.xlsx`，含 NUMBERS / SOURCE / DISPLAY_ASSET 三个 sheet，加 manifest 与 README；无导出表的 panel 在 README 注明）；caption、notes、正文里的数字只从表读（caption 写 302,660 核，实为 98,221；fig3 组成数字是 v2 旧值；「13w +nan」曾被发出）。一个生物学数字只在一个 runner 里产出并写表；改数字 = 重跑 runner → 下游全链更新。每轮审查产出 `stale_numbers.csv`（旧值 → 新值 → 依据表）。机检：`references/deep_review_protocol.md` §2；定稿前每个 deck 抽检 ≥3 个关键数字对表。

## 3. 可复现、已验证

**counts 层在 QC 前留存**（`adata.layers['counts'] = adata.X.copy()`）；**批次校正后的嵌入只用于聚类/可视化/差异丰度，不做 DE**（疾病信号被校正抹除）；每次换用途都声明 `.X` 是 raw 还是 normalized，要 raw counts 的工具不喂归一化矩阵。机检：`scripts/postcheck.py`。

**上游一变，下游全链重算**（重注释、重聚类、换掩膜、换口径之后不沿用旧 h5ad、旧 DE 表、旧图）。用户改了定义（基因组合、阈值、某标签的含义）后先 grep 所有下游脚本里硬编码的旧定义再引用数字；改定义尽量「新增一个定义」而不是「替换」（「vCM2-like」是规则筛出的 A9，四个部分的数字被当成用户定下的五基因结果引用）。重注释后「重算非重标」——旧簇的实体名可能不在新参照里。以更严谨口径重算时预期部分结论翻转（5 保持/5 翻转），翻转是升级不是事故，如实进 deck 与台账。机检：`scripts/postcheck.py`。

**先复用再实现。** 扫项目里已有的产物（h5ad、表、notebook、INDEX、checkpoint、`uns` 里的后验），命中就引用不重算——重跑会得到与归档答案不同的数字（一个「v8 重去卷积」任务在发现后验已在 `uns/mod/post_sample_q05` 后蒸发，不需要 GPU 重训）；新分析按 包装层 → 独立包 → R/Bioconductor → 自写 的顺序找现成实现。加载主数据前跑 `python scripts/data_sanity.py <path>`（常数矩阵、错物种、元数据错配），FAIL 先修数据。

**易变 API 先验签名；用别人的包先读封装层和构造函数默认值。** ov.*、pt.*、scop 包装层的参数名随版本变，写错的名字常被 `...`/`**kwargs` 静默吞掉（scop 示例的 `standard_scop(batch=, nFeature_min=)` 从来不是形参）：首次调用前 `inspect.signature(func)` / `?fn`；版本以 `compat.yaml` 为准，升级后跑 `python scripts/api_check.py --diff` 与 `Rscript scripts/scop_api_check.R`。更隐蔽的是默认值本身：cell2location 0.1.5 不传 `N_cells_per_location` 时封装层按 1 校准而模块先验仍是 8（单细胞位置必须显式传 1）；RCTD `Reference()` 默认丢 <100 UMI 的核、>1 万的亚型降采样；LIANA `magnitude_rank` 越小越强（deck 曾据此写出相反结论）。已知默认值清单见 `references/pitfalls.md`。

**结果可复现：种子、顺序、全局状态。** pySCENIC aucell 不设种子时两次连跑 74% 的 AUC 条目不同，供体级 ρ 移动 0.05–0.10，上一轮引用的只是一个随机实现；Python `set` 迭代顺序随 hash 盐变（`PYTHONHASHSEED=0`）；惰性 import 触发的 `set_cns_style_journal()` 会污染同进程的 rcParams（画图函数在自己的 style 上下文里设样式并 `finally` 恢复）。验证方式：内容级幂等快照（同输入重跑 0 差异）、多 hash 种子下字节一致重绘。

**「0 差异」只证明你重跑的那部分。** notebook 内核里 `sys.argv[1:]` 是内核自己的命令行（`-f connection.json`），直接读它的脚本入口什么都没画也不报错——此前「notebook 原地重跑幂等 0 差异」只证明了 deck 构建稳定。入口函数在内核里要返回空参数、遇到未知 stem 要大声报错。

**坐标系统一。** 空转分析与作图用一个声明过的显示坐标系（如 `obsm['spatial']`）；原生坐标（`xy_org` / `spatial_original`）只用于 bin 条码匹配，禁止用它判方位或画图；腔室掩膜标明现役版本。改坐标约定或解剖方位假设前先向用户确认并写进项目 AGENTS.md。一次事故：在 `xy_org` 系套用显示方位（19w = 旋转 −57°+镜像、24w = +155°+镜像），19w/24w 的左右心、上下全部错向，违反即返工。画空转图 `scatter(xy[:,0], xy[:,1])` + `set_aspect('equal')`，不翻轴不换系；方位对组织影像核实；大图非正方形（64,680×44,100）取 stride 时宽高步长别对调。

**每类交付物交付前过对应机检，FAIL 先修**：DE/去卷积/通讯/组成 → `scripts/postcheck.py`；PPT → `skills/presentation/scientific-slides/scripts/qa_deck.py` + `skills/presentation/scientific-slides/scripts/validate_presentation.py` + `scripts/edge_sweep.py`；大 fig → `scripts/deck_gate.py`；代码台账 → notebook 里确有各步 code cell。门是拿来发现问题的——发现问题就改，不当橡皮章。机检脚本自己也会出 bug（曾把 `.csv.gz` 读成一列），报错先看解析。

**代码落 notebook 台账。** 一个任务一个 notebook（`~/code/<项目>/<日期>_<任务>/`），一步一个 cell，关键步骤存 checkpoint；没有 Jupyter 内核时每步跑完立刻 `python scripts/nb_log.py <nb> -t "步骤" -c step.py -o step.log`（R 加 `--kernel r`）。没落账的代码等于没跑。`analysis_log.md` 记参数、阈值、方法、seed、数据版本（hash 或 checkpoint 名）、工具版本、**全部尝试**（不只成功的那条）——只报成功路径是隐藏的 p-hacking。

**deck 工作流：一图一 cell，deck 从面板文件拼装。** 每个 figure 一个 notebook，一张图一个 cell，只依赖 setup cell；改一张图 = 跑一个 cell（3–95 秒）+ 30 秒拼装，而不是整本重跑（fig3 全量 2 小时、峰值 35 GB，曾为改一句文字重跑三次）。面板不在磁盘上时构建直接报出画它的 cell 名。每页备注两段：【方法】【意义】白话，方法名括号保留。

## 4. 措辞与结论

**关联 ≠ 因果。** 通讯、轨迹、niche、反卷积、GRN 都是推断：写 "associated with / enriched for / candidate regulators"，不写 "regulates / drives / activates"；pseudotime 是排序不是时间；LR 共表达 ≠ 通路激活；niche 共定位 ≠ 正在互作；marker 富集 ≠ 定义该群；从 RNA 不推断压力/流量/剪切。机检：`scripts/postcheck.py`。措辞分级按 `references/analysis/stats_convention.md`，呈现格式按 `references/presentation_conventions.md`。

**结论分级、带来源标签。** Verified（数据 + 文献锚定 + 过了验证门 + 扛过反证）→ "we show / demonstrates"；Data-supported（数据支持、文献空白）→ "we observe / suggests"；Speculative → "may / warrants further study"；Literature-only → "has been reported"。每条标 `[实测]` / `[文献]` / `[推断]`。没分级的结论不可报告。

**开工即建假设台账**（主假设 + confidence + basis + 证伪标准 + status，另留一个 unexpected 槽位；每条主张附展示规则）；不在台账里的结论是 post-hoc，必须标注 `basis: post-hoc`。判定规则在跑之前写下并印在页面上；没做到就诚实写「这不是预注册」。复合主张拆成组件逐个判 pass / partial / fail / untestable——验证门没过的仪器对应「无法检验」，永远不是「不一致」；算功效而不是打分（n=15 下 80% 功效需要真实 |ρ| ≥ 0.67）；最小可达 P=0.0625 的分支不可检验。循环终止 = ≥1 条 supported 假设 + 逻辑链过漏洞扫描 + 研究者同意。

**主动找反证。** 每个关键结论：查相反结论的文献 + 数据里的反向信号（claim 是上调，查有没有亚群/样本下调）；找到就回应，找不到就写「未找到反证」。显著差异常是选择性聚焦的产物。

**novelty 要 PubMed 零命中。** 说「首次发现 X」前查 X 在目标组织的文献（FACIT IX COL9A1/9A3 被当 novelty 卖点，Clift 2021 Sci Rep 已在人主动脉瓣报告）；核实不了就给检索策略，不给假引用。

**给用户看的文字用生物学语言**，不夹内部代号（「口径」、面板编号、工具缩写）；口头汇报把黑话翻译成人话（sham → 随机对照区；过 BH → 校正后；nominal → 未校正），数字不变。图内文字用标准科技英语；统计量写进图注，不直印图面；PPT 文字按受众语言（国内汇报用中文）。

## 5. 绘图摘要（细则与用户偏好：`references/figure_guide.md`）

**走 cns_style 统一入口**：`plot_xxx`（清单与用法 `references/tool_registry.md`），`save_panel(fig, name, fmt='png+pdf')` 收尾（一面板一文件，PNG 自检 + PDF 矢量；不手写 `plt.savefig`），save 前过 `finalize_figure(fig)`，画前 `assert_anndata_keys(adata, obs_cols=[...], obsm_keys=[...])`，脚本开头 `set_cns_style_journal('nature')`。配色锁 manifest：全论文同细胞类型同色；统计量 RdBu_r 对称、表达量 viridis；禁 tab20/jet。

**画布 = 最终物理尺寸**：宽高比 ≈ 插入框，字号按最终显示反推（幻灯片有效字号 ≥9pt）；不用 padding/letterbox 把大画布塞进小框（塞进去后字只剩 3–7pt）。加构、裁剪、缩放后断言全部文本 artist 在画布内。`finalize_figure` 只查 `ax.texts`；标题、刻度、图例另做 pairwise bbox 断言（`assert_no_text_overlap`）。

**故事与图型**：UMAP 是地图不是证据，每个结论至少配一张定量图；空间着色图必配同 figure 的定量面板（「在哪里」→「差多少」），scale bar 必须有且跨切片一致，跨阶段共享色标。空间「装饰检测」——删掉空间坐标结论还成立，空间部分就是装饰，要么深化要么删。<2000 细胞的亚群聚类目标 3–5 群，按 marker 相似性合并，不硬凑。多实体单统计量用 `plot_stats_dotplot`（棒棒糖、森林图在空转/机制页不用；森林图换数据级面板，让读者看到估计背后的 bin/供体）；火山图在多时点/多组比较时换分组散点图。

**视觉验收要可定位**：看渲染后的 PNG，结论带位置证据（哪个面板、哪个角）；视觉模型会幻觉（空读、描述归档旧图），拿不准对像素/代码复核。CJK 文本宽度在真实渲染器上实测，不估算。

## 6. 执行卫生

- **补丁先 parse 再写盘**（`ast.parse()` / `Rscript -e 'parse(...)'`）；**补丁脚本写完要真跑一遍**（一个删掉 `_load_maturation` 的补丁从未执行，靠重建的数据表字节一致才 catch 到）；notebook 生成器改了要重新 build 再执行；诊断脚本的输出改道到 `analysis/tmp/`，别覆盖正式目录里已验收的文件。
- **批量替换只做精确 token**：`OT→…` 毁了 ROOT/NOTCH3/COMMOT，`LR→…` 毁了 FLRT2；中文字符旁 `\b` 失效（CJK 算 word char），用 `(?<![A-Za-z])GA(?![A-Za-z])`；替换后 grep 并核对图片 stem 仍存在。
- **dtype 与 IO**：`Path + str` 报 TypeError（用 `/`）；categorical 列 groupby/merge 加 `observed=True` 并先对齐 categories；NaN ≠ `''`；`to_excel(index=False)` 丢行名；h5py 不支持两个向量 fancy indexing（走 indptr 连续块读）；`.csv.gz` 的 gzip 头让字节 md5 失效（比内容）；`pkill -f` 会匹配到自己的 shell。大 h5ad 用 backed、按块只读所需列成小表。
- **路径**：外部命令用绝对路径；项目模块显式 `sys.path.insert`；插入页后重排所有零基页码映射。
- **缓存键 = 内容**：文件名、路径相同不代表内容相同；命中前比对源 hash/mtime。
- **长任务可续跑**：每步 checkpoint 幂等恢复；>30 分钟的任务 tmux/nohup 脱离会话、日志落盘、完成写标记文件；harness 后台任务会被 SIGTERM 终止（一次多小时 GPU 队列中途被杀）；网格里每个作业自己 `tryCatch`、状态写 run 表，只重跑失败的作业。
- **线程与 GPU**：启动前设线程上限（见 `references/pitfalls.md`）；启动后 `ps -o nlwp,pcpu` 和 `/proc/loadavg` 复核；GPU 上 cell2location 超过 3 个进程无益。资源排查铁律在服务器 `~/.zcode/AGENTS.md` §3。
- **撤回的产物留盘到用户确认**，再按 manifest 清理（先查 deck 注册表和备注引用，被引用的不删）；aesthetic/coordinate 迭代轮次及时归档，别堆几十个目录。
- **踩到新坑 → 一行回流 `references/pitfall_inbox.md`**（日期｜症状｜根因｜建议归属），季度 triage 蒸进 `references/pitfalls.md`。坑只留在项目记忆里 = 重复踩。

## 7. 派发与编排

子 agent 看不到本会话，没写进 spec 的规则对它不存在。每个子任务 spec 写清五要素：

```
[目标]      一句话结果定义（不是过程）
[冻结输入]  数据文件路径 + 版本；「以此为准，不重算上游」
[产物清单]  每个输出文件的路径与格式（面板 png+pdf / 表 / 汇报格式）
[验收门]    本任务对应的机检 + FAIL 处置；没附机检输出的交付重跑
[禁止动作]  不改共享文件（analysis_log / INDEX / 上游 h5ad）；数字仅作指引，表与指引冲突以表为准
＋ [规则]    「读 <skill 根目录>/references/rules.md」并点名 2–3 条与本任务最相关的
```

- 返回契约：结果摘要 + 产物路径清单 + 机检输出；决策点列入报告，不自行决定方向。主 agent 只消费结论与产物，不读过程流水。
- **可选检查不得杀掉已完成的运行**：一个 worker 算完全部结果后因一张可选表过严的自检停手，后三步从未运行；可选产物的检查失败只写进报告。
- **主 agent 验收不看汇报看产物**：每个 worker ≥2 个关键数字对依据表；台账 notebook 实际打开查（一例「台账缺失」的汇报不实）；worker 的方案是草案——不盲从、不走极端（曾盲目按建议砍 panel，图变单薄又花力气恢复）、改一张看效果再铺开。
- **问询被关掉就按文档化假设继续**，把假设写进日志，不阻塞等待；超过 10 分钟的后台任务没有授权就不启动，并把这条限制写进 notebook。
- 并行口诀：读同一份冻结输入、写不同产物 = 可并行；写同一文件、决定下一步 = 串行。两个 worker 不写同一个 .ipynb 或共享 log（各自放交付报告，主 agent 串行合并）；上游数据只读。冲突结果以依据表裁决，不取平均；分歧根因写 `references/pitfall_inbox.md`。
- 未摸底不 fan-out：先由主 agent 摸底确定分域、规格与验收标准，再并行，最后主 agent 回购复核。
