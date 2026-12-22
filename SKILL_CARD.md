# SKILL CARD — cns-bio-pilot（机读+人读双份能力/风险声明，NVIDIA trust-pipeline 对齐）

| 字段 | 值 |
|---|---|
| name | cns-bio-pilot |
| version | 见 SKILL.md frontmatter（metadata.version，唯一源；当前 25.0） |
| owner | Lyao-lab（fetal_heart / fetal_gland / mHeart 项目组） |
| license | GPL-3.0 |
| use case | 单细胞/空转全流程分析（QC→注释→DE/CCC/轨迹→空间统计）→ 发表级图表 → deck/HTML/PPT 交付；稳健性加固与定稿前深审查 |
| 输出形态 | h5ad checkpoints / csv 表 / png+pdf 面板 / ipynb 台账 / pptx·html 交付物 |
| 环境依赖 | compat.yaml（单一版本源）；conda envs sc / st / regvelo / celloracle / scop_env / wgcna_env；GPU 可选。2026-12-22：omicverse 2.5.0、scop 0.9.2（main）、Seurat 6.0.1，文档里的每个调用都在合成数据上真跑过 |
| 安装位置 | `~/.agents/skills/cns-bio-pilot`（agentskills.io 标准路径，40+ 客户端可发现） |

## 风险面与权限红线（与服务器 AGENTS.md 三层边界对应）

| 风险面 | 声明 |
|---|---|
| 大内存操作 | h5ad/loom 加载、稠密化、pairwise——AGENTS.md §3 资源排查铁律（估算峰值→free -g→放行条件 available ≥ max(50G, 峰值×1.5)；>100G `ulimit -v`） |
| 线程与 GPU | BLAS/numba 默认开满全核会超订阅空转——启动前设线程上限（`references/pitfalls.md`）；GPU 上 cell2location ≤3 进程 |
| 只读红线 | rawdata/cellranger outs/GEF/INDEX.md/integrity_*.json——只读可复制，禁原地改 |
| 安装类 | pip/conda install、外部 skill/MCP 接入——需用户许可，装后跑 `api_check.py --diff` 与 `scop_api_check.R`；`scop::PrepareEnv()` 会改动当前环境的 Python 包，只在独立的 scop_env 里用 |
| 网络类 | 外网下载 >1G、数据上传外发——需用户许可 |
| 破坏类 | 删除/覆盖已有产物（>100M 尤甚）、git push——需用户许可 |
| AI 生成风险 | 数字虚构、统计单位错（细胞当重复）、静默丢供体、展示≠检验、循环性、坐标错系、隐藏默认值写反方向——由 `references/rules.md` 的护栏 + postcheck / 深审查 / 验证门兜底 |

## 成熟度分级（全库默认 L1，逐项标注升级）

| 级 | 定义 | 当前达标项 |
|---|---|---|
| **L2 tested** | 有 evals 用例 + 机检脚本覆盖 | 路由（41 例 + sync/lint/consistency/freshness）、图型选择（22 例）、绘图（cns_style 52 plot_* + 三套渲染回归 harness + 57 张基线图）、postcheck 12 检查项、data_sanity 6 检查项 |
| **L3 battle-tested** | 真实项目全流程跑通并交付 | fetal_heart 2026-08–12：图谱 / 瓣膜 / T21 三条主图线，fig_tables 依据表归档 + 数字门 + 内容级幂等快照；mHeart 2026-12：Xenium 300 基因面板（omicverse 线实战，坑已入 pitfalls.md）；cns_style 的 save_panel / assert_no_text_overlap / deck 流水线 |
| **L1 spec-only** | 仅有规范未在本机实测 | omicverse / scop 文档里标注「本机未装」的可选后端（celltypist、metatime、cellrank、dynamo、scib-metrics、matplotlib-venn、pycopykat、combat、scanorama/Concord/scPoli/cca 依赖；scop 的 decontX、DESeq2、sccoda、liana、copykat 等）及其对应调用；外部 DB 检索、FM 微调类、3D 重建（见 `spatial_frontiers_2026.md` §7 未装清单） |

> 使用者判断：L3 流程可直接信任按 SOP 跑；L2 有回归保护可放心改；L1 项执行时按护栏走并预期踩坑（坑记 pitfall_inbox）。
