# 全局设置与数据 IO（模板层入口）

> **本文件 = 可执行代码模板层入口**：每个分析脚本的开头 + 数据读取速查。方法选型见知识层 [`../decision_guide.md`](../decision_guide.md)。

## 全局开头（每个分析脚本第一行）

```bash
# 线程上限必须在启动解释器之前设好（BLAS / numba 默认开满全核会超订阅空转；原因见 references/pitfalls.md）
export OPENBLAS_NUM_THREADS=16 OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 NUMEXPR_NUM_THREADS=16 NUMBA_NUM_THREADS=16 PYTHONHASHSEED=0
```

```python
import os, random
import numpy as np, scanpy as sc
import omicverse as ov          # 标准操作直接用 scanpy；ov 只在它确有封装价值时用
ov.plot_set()
# 种子写死：结果可复现（pySCENIC aucell 不设种子两次连跑 74% 的 AUC 条目不同）
seed = 42
random.seed(seed); np.random.seed(seed)
os.environ['PYTHONHASHSEED'] = '0'
# 先存 raw counts（DE/velocity 的前提），必须在 QC 前
adata.layers['counts'] = adata.X.copy()
```

> **落 ipynb**：上面这段全局开头 = 任务 notebook（`<日期>_<任务>.ipynb`）的 Cell 1，任务开工即建。有 Jupyter 内核直接在 notebook 里分 cell 跑；CLI 执行时每步跑完立刻 `python scripts/nb_log.py <nb> -t "步骤名" -c step.py -o step.log` 落账——CLI 只是执行方式，不免除落账义务。

## 数据 IO 速查

| 数据类型 | 函数 | 备注 |
|---|---|---|
| 标准 Visium | `sc.read_visium('dir/')` | scanpy 的 path reader；⚠️ `ov.space.read_visium_10x(adata)` 是 wrapper 收 AnnData，不是 reader |
| Visium HD | `ov.io.read_visium_hd('dir/', data_type='bin')` | `data_type='bin'\|'cellseg'`；⚠️ `ov.space.read_visium_hd` 不存在 |
| Visium HD bin/seg | `ov.io.read_visium_hd_bin(...)` / `read_visium_hd_seg(...)` | bin 级 / 分割级 |
| Xenium | `ov.io.read_xenium('dir/')` | 亚细胞分辨率 |
| Nanostring/GeoMx-CosMx | `ov.io.read_nanostring('dir/', counts_file=..., meta_file=...)` | |
| 10x HDF5 | `ov.io.read_10x_h5('file.h5')` | |
| 10x MTX | `ov.io.read_10x_mtx('dir/')` | |
| h5ad | `ov.io.read_h5ad('file.h5ad')` | |
| FACS | `ov.io.read_fcs('file.fcs')` | |
| 通用 / 百万级 | `ov.read('data.h5ad', storage='disk')` | 磁盘回端 AnnDataOOM ~170× 省内存（`backend='rust'` 已弃用） |

> 读取函数在 `ov.io`（非 `ov.space`）；标准 Visium 用 `sc.read_visium`。