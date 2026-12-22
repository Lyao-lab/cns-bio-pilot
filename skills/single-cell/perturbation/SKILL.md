---
name: perturbation
description: 扰动分析全流程——两条路径：(A) 实测 Perturb-seq 数据分析（Mixscape/pseudobulk DE/pertpy）；(B) 未测扰动的 in silico 预测（Arc State / GEARS/CPA/scGPT 或 GRN-based CellOracle/SCENIC+/scTenifoldKnk）。当用户要做 CRISPR screen 分析、perturbation prediction、gene KO 预测、扰动响应、药物响应预测、Mixscape、GEARS、CellOracle、State、虚拟细胞 (virtual cell) 时触发。
---

## When NOT to use this skill
- Only need a single-KO signature without screen design → `single-cell/omicverse-pipeline` (pseudobulk DE + enrichment)
- Perturbation via RNA-velocity in-silico blockade (RegVelo) → `single-cell/rna-velocity` (`v.regvelo_perturb`)
- GRN construction only (no perturbation readout) → standalone pySCENIC / GRNBoost2, or scop `RunSCENIC`/`RunGRNBoost2`/`RunscTenifoldKnk`
- R/Seurat environment → `single-cell/scop` (`RunSCENICPlus` / `RunscTenifoldKnk` for Path B)

# Perturbation Analysis (Measured + Predicted)

> 规则、证据与机检：`references/rules.md`（skill 根目录下）；本文件只写工具流程与工具专属的坑。

**两条路径**（按数据可用性选）：
- **Path A: Measured**（有 Perturb-seq 实测数据）→ Mixscape → pseudobulk DE → pathway
- **Path B: Predicted**（只有 WT scRNA-seq，预测未见扰动效果）→ ML-based 或 GRN-based

---

## Path A: Measured Perturb-seq Analysis

**输入**：CRISPR Perturb-seq 数据（cells × genes + guide/perturbation 标注）

**流程**：
```
1. QC + guide assignment (pertpy / Mixscape)
2. Filter non-targeting controls
3. Pseudobulk DE per perturbation (PyDESeq2 via pertpy)
4. Perturbation signature (Mixscape.perturbation_signature)
5. Pathway enrichment (decoupler get_ora_df)
6. Visualization (volcano / heatmap / centroid embedding)
```

**关键代码**（pertpy 1.0+ API）：
```python
import pertpy as pt
# Pseudobulk + DE
pdata = pt.tl.PseudobulkSpace().compute(adata, target_col='target_gene', mode="sum")
# Filter tiny pseudobulks AFTER compute (no min_cells arg in pertpy 1.0):
pdata = pdata[pdata.obs_names.isin(
    adata.obs.groupby('target_gene').size()[lambda s: s >= 30].index)].copy()
de = pt.tl.PyDESeq2.compare_groups(pdata, column='target_gene',
    baseline='non-targeting', groups_to_compare=[...])
# Mixscape signature
ms = pt.tl.Mixscape()
ms.perturbation_signature(adata, pert_key='target_gene', control='non-targeting')
# Enrichment / TF activity — decoupler 2.x（本机装在 st env 2.2.0；sc env 没有 decoupler）
# 1.x 的 dc.run_ulm / dc.get_collectri / dc.get_resource / dc.get_ora_df 在 2.x 都不存在：
#   方法在 dc.mt.*（ulm/mlm/ora/gsea/aucell/consensus…），资源在 dc.op.*（dorothea/collectri/progeny/hallmark/resource）
import decoupler as dc
net = dc.op.dorothea(organism='human', levels=['A', 'B', 'C'])   # TF → target
dc.mt.ulm(adata, net=net, tmin=5, raw=False)                      # 结果写回 adata（fetal_heart 实测写法）
# ORA / GSEA：dc.mt.ora / dc.mt.gsea，通路资源 dc.op.resource('MSigDB') / dc.op.hallmark；输入与返回值先看 ?dc.mt.xxx
```

**R 路径**：scop 没有包装 Mixscape；本机 Seurat 6.0.1 里入口是 `Seurat::RunMixscape()`（`Mixscape` 本身未导出；另有 `MixscapeHeatmap` / `MixscapeLDA`）。或直接用上面 pertpy 的 `Mixscape.perturbation_signature`。

---

## Path B: Predicted Perturbation (in silico)

**输入**：WT scRNA-seq（无扰动数据），想预测某基因 KO 的效果

### B1: ML-based（需 Perturb-seq 训练数据）

| Tool | 适用 | 关键限制 |
|---|---|---|
| **Arc State** ⭐ | 跨细胞类型的 KO/药物/细胞因子 zero/few-shot 预测（训练 >100M cells，含 Tahoe-100M；Cell 2026） | **非商业 license**（学术可用须引用）；需 GPU；独立 CLI（`uv tool install arc-state`，不进 sc env）；**必须跑 linear baseline 对比** |
| **GEARS** | 组合扰动预测（双基因 KO） | 需 Perturb-seq 训练集 |
| **CPA** | 药物 + 基因扰动 | 需药物处理训练数据 |
| **scGPT** | 零样本泛化 | 需 GPU；**必须跑 linear baseline 对比**（Nat Methods 2025） |

```python
# Arc State 核心调用（完整示例代码：references/analysis/templates/sc_perturbation_state.md）
# Bash（GPU 机器，独立 uv 环境）：uv tool install arc-state
# ① 输入：normalize_total+log1p+HVG 存 adata.obsm['X_hvg']；要预测的扰动写 obs['target_gene']
# ② 推理：state tx infer --adata state_input.h5ad --pert-col target_gene \
#        --embed-key X_hvg --checkpoint <ckpt> --output pred.h5ad   (flags 先 --help 验证)
# ③ 下游：pred 读回 scanpy → Δ signature → decoupler 富集 → 出图
```

> **铁律：任何 ML 预测必须与 linear baseline 对比**。5 个 FM 在 perturbation prediction 上全输给 linear model（Ahlmann-Eltze et al. Nat Methods 2025）。只有明确优于 baseline 才用 FM 结果。State 是少数自带强 linear baseline 对比的新模型（Cell 2026），但铁律仍适用：用它 zeroshot/fewshot 留出集（有实测对照）验证后方可采信。

### B2: GRN-based（只需 WT scRNA-seq，无需训练）

| Tool | 机制 | 安装 |
|---|---|---|
| **CellOracle** | GRN → 模拟 KO → 向量场偏移 | 独立 `celloracle` env（本机 0.20.0）；scop dev 也有 `RunCellOracle` |
| **SCENIC+** | 多组学 GRN → eRegulon KO | scop `RunSCENICPlus`（dev 版无 `allow_approximate`）或 `pip install scenicplus` |
| **scTenifoldKnk** | 随机网络 → KO 排序 | scop `RunscTenifoldKnk`（R） |

```python
# CellOracle: GRN → virtual KO
import celloracle as co
oracle = co.Oracle()
oracle.import_anndata_as_raw_count(adata, cluster_column='celltype')
oracle.import_TF_data(TF_info_matrix=grn)
oracle.perform_GRN_inference()
# Simulate KO
oracle.simulate_shift(perturb_condition={'GeneX': 0.0})
```

---

## 通用规则

- **DE 用 pseudobulk**（不用 per-cell Wilcoxon）
- **预测 ≠ 验证**：in silico 结果是假说，不是结论；写 "predicted" / "in silico"
- **baseline 对比必须**：ML 预测 vs linear model；GRN-KO vs random gene KO
- **pertpy 1.0 breaking changes**：`PseudobulkDE` → `PseudobulkSpace`；`pt.pl.*` 为空（用 model 自带 plot）
- **pertpy 1.0.3 Milo 的真实参数**（签名核对）：`Milo().count_nhoods(data, sample_col='sample')`（不是 `sample_key`）；`da_nhoods(mdata, design='~condition', model_contrasts=..., solver='pydeseq2')` 收 **MuData**、没有 `test_nhoods`；结果在 `da_nhoods`，`nhood_size` 不在 `var` 里（按 `X` 列和自算）
- **资源下载抖动**：decoupler 从 Zenodo 取资源遇 504 会直接抛错（只对 429 重试）——用 curl 把文件下到本地再传路径，不要反复重跑整段分析。
- **State 红线**：非商业 license（学术可用，论文必引 Adduri et al. Cell 2026）；checkpoint 版本+日期入 analysis_log；输出一律标 "State-predicted (in silico)"

## 工具

- `scripts/cns_style/ 包` — 出图美学
- `references/figure_guide.md` — 视觉规格
- pertpy 1.0.3 / decoupler 2.2.0（st env）/ CellOracle 0.20.0 / scop / arc-state CLI（uv tool，GPU）

## When to leave this skill (where to go)

- Plotting perturbation effects → `visualization/figure-production`
- Writing Methods/Results → `presentation/manuscript-writing`
