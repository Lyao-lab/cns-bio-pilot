# 执行速查表（任何执行者施工必守）

> **适用对象**：写/跑分析或绘图代码的任何一方——主智能体自己，或任何名称的子智能体。子智能体看不到主会话，注入一句"开工前读本文件并遵守【…】"即可传递纪律。
> **编号**：A 分析 / B 绘图 / C API / D 迭代 / E 组合体 / F 执行卫生，全库唯一；router `SKILL.md` §Guards 是本表的摘要。格式：`[编号] 规则 | 为什么 | 机检`。
> **路径**：相对路径均相对 skill 根目录。

## 0. 开工前

- **先复用再实现**：①扫项目里已有的产物（`analysis/` 下的 h5ad/表/notebook、INDEX、checkpoint）——命中就引用，不重算（重跑会得到与归档答案不同的数字）；②新分析按 包装层 → 独立包 → R/Bioconductor → 改造 → 自写 的顺序找现成实现；③加载主数据前跑 `python scripts/data_sanity.py <path>`（常数矩阵、错物种、元数据错配），FAIL 先修数据。
- **不知道做什么分析**：`references/analysis/decision_guide.md`（问题→方法）、`references/analysis/analysis_flow.md`（结果→下一步）、`references/analysis/paper_paradigms.md`（高分文章的分析主干）。
- **旧编号对照**（历史文档和脚本注释里还会出现）：Core Rule 1→A1，2→A2，3→§0，4→元规则①，5→A5，6→C1–C3，7→D3，8→D1/D2，9→A10，10→E6。

## A. 分析严谨性（违反 = 科学错误）

- **[A1] 基于事实不虚构**：每个数字/数据集/accession/API 有来源；缺失标 `[AUTHOR TO SPECIFY]` | 虚构 = 造假 | 机检：postcheck F1
- **[A2] 单细胞 DE 走 pseudobulk**（sample×celltype 聚合 → DESeq2/edgeR；≥3 生物学重复，否则标 exploratory；用 `layers['counts']`） | 统计单位是供体不是细胞，per-cell 检验的 n 是假的 | 机检：postcheck D3/D4
- **[A3] counts 层先存**：`adata.layers['counts'] = adata.X.copy()` 在 QC 前 | 缺 counts，DE/velocity 没法做 | 机检：postcheck A1
- **[A4] 批次校正后禁 DE**：corrected embedding ≠ raw counts | 疾病信号被校正抹除 | 机检：postcheck D3
- **[A5] 每步存 checkpoint，上游一变全链重算**：重注释/重聚类/换掩膜/换口径之后，不沿用旧 h5ad、旧 DE 表、旧图 | 否则下游与上游口径不一致 | 机检：自觉
- **[A6] 每步之后看结果**：QC 后看 mt%/doublet/每样本细胞数；聚类后看 marker；DEG 里 housekeeping 不得靠前；CCC 看配受体方向 | 错误会传到下游 | 机检：自觉（部分被 postcheck 覆盖）
- **[A7] 比例表不做卡方/Fisher**：比例之和为 1，做组成感知方法（Milo/scCODA/propeller） | 违反独立性假设，假阳性 + 方向可错 | 机检：postcheck C1
- **[A8] 措辞分级**：通讯/轨迹/niche/反卷积是推断——写 "associated with"，不写 "regulates/drives"；pseudotime 是排序不是时间；结论按 `references/meta_methodology.md` §8c 四级标来源；给用户看的文字用生物学语言，不夹内部代号 | 过度因果 = 审稿拒点，黑话 = 读者看不懂 | 机检：postcheck L1/L2
- **[A9] 注释是假说**：先谱系后亚型；自动注释后用 marker 核对；没 marker 的簇标 Unknown | 硬凑的标签会被 DE/通讯/比例分析全盘继承 | 机检：自觉
- **[A10] 代码必须落 notebook 台账**：每任务一个 notebook，一步一个 cell；无 Jupyter 内核时每步跑完立刻 `python scripts/nb_log.py <nb> -t "步骤" -c step.py -o step.log`（关键图加 `-f panels/X.png`；R 代码加 `--kernel r`） | 不落账 = 不可复现，等同没跑 | 机检：验收时查 notebook 含各步 code cell
- **[A11] 口径声明 + 版本切换纪律**：每个统计量写清 X×Y×单元×聚合方式；注释/分群列变更后 grep 旧标签的全部依赖面板与统计，**重算非重标**（旧簇的实体名可能不在新参照里） | 口径错位/陈旧标签是像素门查不出的 P0 | 机检：`references/deep_review_protocol.md` §1/§3/§4
- **[A12] ML 类任务三隔离**（分类器/扰动预测/基础模型）：样本级划分训练测试、优先外部验证、交付前查泄漏 | 泄漏 = 过拟合当发现 | 机检：自觉 + 报告附划分方案
- **[A13] 空间每阶段单切片 = 描述性（n=1），bin 之间不独立**：不做组间推断；区间用空间块 bootstrap，比较用供体级置换（`references/analysis/robustness_recipes.md` R1/R2）；措辞按 `references/analysis/stats_convention.md` 三层 | 40 万个 bin 的 Mann-Whitney 必然 P≈0 | 机检：postcheck（组成/比较类）+ 自觉
- **[A14] 共享协变量先校正**：孕周/年龄/批次/深度会制造相关——解释共变前做偏相关、分层或回归校正，报告校正前后 | ρ=0.51 校正后≈0，残差与对照细胞类型共享 = 非特异 | 机检：自觉
- **[A15] 空间"区域"先验明身份**：在原生坐标 + 正交影像（ssDNA/H&E/DAPI）上确认掩膜确实盖住目标解剖，再做区域统计；聚类/反卷积/阈值掩膜不是解剖真值；去卷积丰度 ≠ 细胞存在（稀疏信号配 marker 共表达核对） | "瓣膜"放大图实为心房壁，3 次撤回；q05 神经"富集 2.3×"与 marker 相关仅 0.03 | 机检：解剖门（叠加图核对）+ postcheck deconv V1
- **[A16] 展示的量 = 检验的量**：面板画的指标、聚合方式、N 与检验一致；为展示做的变换在图注说明 | 热图画靶基因均值而检验用 AUCell；ρ=0.80/0.17 被错标成跨模态 | 机检：`references/deep_review_protocol.md` §1 溯源
- **[A17] 检验族预先写明**：多重校正族 = 实际检验的全部假设数，不得事后缩小；校正后仍显著才叫"显著" | 16 个预注册检验里只有 1 个过 BH；6/响应被当成 12 | 机检：postcheck D1/D2 + 自觉
- **[A18] 头条关联过负对照**：对照伙伴细胞类型、标签置换、对照 KO、无关基因集模块——对照也"显著"就降级 | Control-KO 自身位移 −0.062；"新模块"是 POSTN 改名 | 机检：自觉
- **[A19] 每个产物写明 N，并在 join/filter/取交集后核对样本集合**（供体/细胞/切片分开数） | 静默丢供体是最常见的假象来源：15 供体的热图只剩 8 个；"每窗 3 供体"实为 3/2/4/1/5 | 机检：自觉（建议 assert）

## B. 绘图规范（违反 = 图不达标）

- **[B1] 用 cns_style 的 `plot_xxx` 统一入口**（清单见 `references/tool_registry.md`），内部 ov.pl 优先 + mpl 兜底 | 绕过 = 失去统一风格与降级保护 | 机检：自觉
- **[B2] `save_panel(fig, name, fmt='png+pdf')` 强制收尾**（一面板一文件，PNG 自检 + PDF 矢量）；不手写 `plt.savefig` | 面板必须能独立回溯与重画 | 机检：自觉
- **[B3] 每张图 save 前过 `finalize_figure(fig)`**（图例位置/栅格化/重叠预警） | 跳过 = 图例遮数据 | 机检：内置
- **[B4] 脚本开头 3 行**：`import cns_style` + `set_cns_style_journal('nature')`（Morlandi 配色 / Arial / 模块化字号 / DPI） | 缺 = 默认丑样式 | 机检：自觉
- **[B5] 绘图前 `assert_anndata_keys(adata, obs_cols=[...], obsm_keys=[...])`** | 运行到一半 KeyError | 机检：内置
- **[B6] 图型查决策表**：`references/figure_guide.md` §0.2（数据形态）→ §0.1（分析输出）→ 图型域偏好；UMAP 是"地图"不是证据，结论至少配一张定量图 | 乱选图 = 审稿拒点 | 机检：自觉
- **[B7] 配色锁 manifest**：全论文同细胞类型同色；统计量用 RdBu_r 对称、表达量用 viridis；非显著点压灰；禁 tab20/jet | 跨图可比 | 机检：自觉
- **[B8] 画布级文字重叠断言**：`finalize_figure` 只查 `ax.texts`；标题、刻度标签、图例必须在脚本里另做 pairwise bbox 断言（`assert_no_text_overlap`）；字号最后设定——`tick_params(labelsize=)` 会静默覆盖 `set_yticklabels(fontsize=)` | 刻度与图例的重叠曾被视觉门逐层揪出 | 机检：assert_no_text_overlap
- **[B9] 版面字面量防截断**：加构/裁剪/缩放后断言"全部文本 artist 在画布内"（tight bbox 会把越界文本包进图里，反而把图撑宽）；隐藏轴先 `set_xticks([])`/`set_yticks([])`；窄轴放不下 N 个刻度名时用数字刻度 + 键入脚注 | 出界文本在组合体里被裁/变形 | 机检：`scripts/edge_sweep.py`
- **[B10] 画布 = 最终物理尺寸**：画布宽高比 ≈ 插入框，字号按"最终显示 ≥8pt"反推；不用 padding/letterbox 把大画布塞进小框 | 塞进去之后字只剩 3–7pt（实战反复出现） | 机检：`scripts/edge_sweep.py` + 目检
- **[B11] 文字政策**：图内文字用标准科技英语（投稿用图）；统计量写进图例/图注，不直接印在图面上；给用户的 PPT 文字按受众语言（国内汇报用中文） | 图与文字各司其职 | 机检：qa_deck 字号门
- **[B12] 空间图成对出现**：着色图负责"在哪里"，同图配定量面板（距离曲线/箱线/邻域矩阵）负责"差多少"；scale bar 必须有；跨阶段共享色标范围 | 只有好看切片图不构成证据 | 机检：自觉
- **[B13] 视觉验收要可定位**：只看渲染后的 PNG，结论必须带位置证据（哪个面板、哪个角）；视觉模型会幻觉（空读、描述归档旧图），拿不准就对像素/代码复核；没有可用的视觉子代理时自己放大到面板级看 | 无证据的 pass/fail 不可信 | 机检：`scripts/render_slides.py` + 目检

## C. API 自适应（违反 = 运行时崩溃或静默错误）

- **[C1] 易变层先验签名**：首次调用 ov.*/pt.*/scop 包装层或冷门第三方函数前 `inspect.signature(func)` / `?fn`；稳定核心（scanpy 读写/标准 PP）不必前置验证 | 包装层参数名随版本变，写错的名字常被 `...`/`**kwargs` 吞掉而不报错 | 机检：自觉
- **[C2] 升级后跑 `python scripts/api_check.py --diff` 与 `Rscript scripts/scop_api_check.R`** | 文档 API 可能已失效 | 机检：脚本
- **[C3] 版本以 `compat.yaml` 为准**，文档不硬编码版本号 | 硬编码 = 漂移 | 机检：api_check --diff
- **[C4] 已知坑位**：`ov.pp.qc` 无 `mt_thresh`（用 `tresh={'mito_perc':...}`）；`ov.single.batch_correction` 参数是 `methods`；scVI 后邻居用 `use_rep='X_scVI'`；空间邻居图在 `ov.space`（`n_neighs`）不在 `ov.pp`；decoupler 2.x 方法在 `dc.mt.*`、资源在 `dc.op.*` | 踩坑 = 静默错误 | 机检：自觉（细节在各模板的代码注释里）

## D. 结果驱动迭代（主 agent 回路；子 agent 只把决策点写进报告）

- **[D1] 每个分析批次之间回研究者**：QC+聚类+注释 / 第一轮 DE / CCC / 空间映射 各算一个批次；不端到端自动跑 | 带着漏洞往下走 | 机检：自觉
- **[D2] 批次复盘**：解读结果、更新假设列表（supported/refuted/inconclusive）、列出需要人判的决策点、再规划 | 没有复盘的循环只是执行 | 机检：自觉
- **[D3] 开工即建假设列表**（至少 H1 + status + 一个 unexpected 槽位） | 结论不在列表里 = post-hoc，必须标注 | 机检：自觉
- **[D4] 结论入账**：unexpected 发现以 `basis: post-hoc` 入账；循环终止 = ≥1 supported 假设 + 逻辑链过 gap scan + 研究者同意 | post-hoc 被当预设 | 机检：自觉
- **[D5] provenance**：`analysis_log.md` 记参数/阈值/方法/seed/数据版本；所有尝试都记，不只记成功的那个 | 只报"成功的那条路" = 隐藏的 p-hacking | 机检：自觉
- **[D6] autopilot 例外**：仅当用户明确授权"跑完别停"才连跑，交付前做一次完整复盘并把授权记进日志；子 agent 一律按未授权处理 | 跳过人工门 | 机检：自觉
- **[D7] 坑捕捉一行回流**：踩到新坑/发现 skill 漂移 → 立刻一行 append 到 `references/pitfall_inbox.md`（日期｜症状｜根因｜建议归属｜状态），季度 triage 再蒸馏 | 坑只留在项目记忆里 = 重复踩 | 机检：季度 triage

## E. 组合体与交付（大 fig / 多面板 deck）

- **[E1] deck-as-code**：每面板独立脚本 + `save_panel` → compose → build（shrink→fit_captions→place_panels）→ render 预览 → 机检。顺序见 `references/bigfig_deck_playbook.md` §1 | 跳步 = 几何/缓存类缺陷静默进交付 | 机检：自觉
- **[E2] 行宽公式扣间隙**：多面板行高 = (W − gap×(n−1))/Σar；组合体外加 ~0.15in 白边 | 漏扣 → 边缘面板被推出画布 | 机检：`scripts/edge_sweep.py`
- **[E3] 渲染保真**：自写预览器必须真实字号、按文本框宽换行、段落级字号回退 | 字号物理放大会制造满屏"截断"幻影 | 机检：`scripts/render_slides.py`
- **[E4] 内容寻址缓存**：派生文件名含内容 hash + max_px；按路径复用的缓存必须校验源 mtime/hash | 旧版本静默进交付物 | 机检：`scripts/deck_gate.py --embed-map`
- **[E5] 像素门**：每页底/右/顶缘深色像素占比扫描 >1% = 文字出界 | 字级检查测不出截断 | 机检：`scripts/edge_sweep.py <render_dir>`
- **[E6] 组合叙事一致**：大 fig 先行、deck 按分区拆页、图注与大 fig 分区标题一致 | 两处叙事漂移 | 机检：自觉
- **[E7] 数字门**：图注/备注里的定量数字只从依据表读（表与指引冲突以表为准）；定稿前跑 `references/deep_review_protocol.md`，每个 deck 抽检 ≥3 个关键数字对表 | 像素门全过仍可能有 P0 语义错误 | 机检：python-pptx 全文提取 + stale_numbers 比对
- **[E8] 每页备注两段**：【方法】【意义】白话 + 方法名括号保留；统计边界用白话（"名义显著、多重校正后不显著 = 提示性证据"） | 湿实验读者看得懂 | 机检：`scripts/deck_gate.py --notes-block`

## F. 执行卫生（agent 工程坑；每条都来自真实返工）

- **[F1] 先 parse 再写盘**：补丁脚本先 `ast.parse()` / `Rscript -e 'parse(...)'` 通过再覆盖；字符串改完跑一次语法检查 | 写了才报 SyntaxError，文件已坏 | 机检：自觉
- **[F2] 批量替换只做精确 token**：替换基因名/标识符会误伤代码标识符（OT→… 毁了 ROOT/NOTCH3/COMMOT，LR→… 毁了 FLRT2）；`\b` 在中文字符旁失效（CJK 算 word char），用 `(?<![A-Za-z])GA(?![A-Za-z])` 这类环视；替换后核对所有图片 stem 仍存在 | 一次 replace 毁掉十几个面板 | 机检：替换后 grep + 文件存在性
- **[F3] 缓存键 = 内容**：文件名/路径相同不代表内容相同；缓存命中前比对源 hash/mtime | 旧面板差点进终稿 | 机检：deck_gate
- **[F4] dtype 与 IO 陷阱**：`Path + str` 报 TypeError（用 `/` 或 f-string）；categorical 列 groupby/merge 加 `observed=True` 并先对齐 categories；NaN 与 `''` 不是一回事（`!= ''` 会把 NaN 画出来）；`to_excel(index=False)` 会丢行名（行标签先变成显式列）；h5py 不支持两个向量做 fancy indexing（走 indptr 连续块读）；`pkill -f` 会匹配到自己的 shell | 每个都返工过 | 机检：自觉
- **[F5] 路径与页码**：soffice 等外部命令用绝对路径；项目模块显式 `sys.path.insert`；插入页后重排所有零基页码映射 | 相对路径 + cwd 漂移 = 找不到文件 | 机检：自觉
- **[F6] 长任务可续跑**：每步从 checkpoint 幂等恢复；>30 分钟的任务 nohup/disown 脱离会话、日志落盘、完成写标记文件；被缓存 CSV 依赖的生成脚本不删 | 子 agent 中途死掉时能从断点续 | 机检：自觉

---

## 注入模板（给看不到 skill 主文档的执行者；主智能体自用则跳过）

```
[规则] 读 <skill根目录>/references/dispatch_cheatsheet.md，执行【§0 + §A + §C + §F】。
特别注意：[2-3 条编号，如 A2 pseudobulk / A19 N 申报 / A16 展示=检验]。
[元规则] ①机检义务：交付前自跑本任务对应机检（见文末速查），FAIL 必须修复，输出附进交付；
②冲突升级：规则之间或规则与任务指令冲突 → 停下，把冲突写进交付报告返回主 agent，不静默二选一。
```

- 绘图任务：作用域换成【§0 + §B + A1/A8/A10 + §C + §F】。
- 大 fig / deck 组合体：`读 references/bigfig_deck_playbook.md 并遵守 E1-E8`；cheatsheet 取 A10 + B1-B4 + §F。
- 窄任务：直接贴 2–3 条规则 + 对应机检命令；凡执行代码，[A10] 必含。
- 子 agent 不做跨批次决策（D 系是主 agent 的回路）：把"结果解读 + 决策点候选"写进报告返回。

## 机检脚本速查（验收时跑）

| 产物 | 脚本 | 覆盖 |
|---|---|---|
| DE/deconv/CCC/composition | `python scripts/postcheck.py <产物> --type <类型>` | A1–A4、A7、A8、口径/图型域/数字门启发式 |
| ipynb 台账 | notebook 存在且含各步 code cell | A10 |
| PPT | `skills/presentation/scientific-slides/scripts/qa_deck.py` + `validate_presentation.py` | 字号/几何/占位符 |
| 包升级 | `scripts/api_check.py --diff`、`scripts/scop_api_check.R` | C2/C3 |
| 组合体像素门 | `scripts/edge_sweep.py <render_dir>` | E2/E5/B9 |
| 组合体几何/嵌入链/备注 | `scripts/deck_gate.py deck.pptx --expected '{...}'` | E4/E8 |
| 大 fig 拼版 | `scripts/compose_bigfig.py sections.json out.png` | E1/E2 |
| 渲染预览 | `scripts/render_slides.py deck.pptx /tmp/dir` | E3/B13 |
