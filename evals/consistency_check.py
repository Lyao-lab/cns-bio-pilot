#!/usr/bin/env python3
"""cns-bio-pilot 内部一致性机检（docs ↔ code 漂移；v25.0 起规则不再编号，改为结构检查）。

检查项：
  C1  cns_style 真实 plot_* 函数 vs tool_registry/figure_guide 声明
      —— 代码有而文档从未提及 = 未接线的新函数；文档有而代码不存在 = 死链/改名。
  C2  SKILL.md frontmatter version 存在。
  C3  全库 markdown 里反引号内的 `references/**.md` 路径必须存在（死链）。
  C4  全库 markdown 不得再出现旧的编号护栏写法 `[A1]`/`[B10]`（v25 已改为命名规则）。
  C5  tool_registry 里每个条目都必须带一行 `- **example**:`（plot_* 与辅助函数的唯一用法出处）。
  C6  文档提到的 .py 必须存在。
退出码：有 ERROR 为 1，仅 WARN 为 0。运行：python evals/consistency_check.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors, warns = [], []


def err(m): errors.append(m)
def warn(m): warns.append(m)


def all_md():
    files = [ROOT / 'SKILL.md', ROOT / 'README.md', ROOT / 'SKILL_CARD.md']
    files += sorted((ROOT / 'references').rglob('*.md'))
    files += sorted((ROOT / 'skills').rglob('*.md'))
    return [f for f in files if f.exists()]


# ---------- C1: cns_style plot_* drift ----------
cns = ROOT / 'scripts' / 'cns_style'
real = set()
for py in cns.glob('*.py'):
    real |= set(re.findall(r'^def (plot_[a-z_]+)\(', py.read_text(), re.M))

doc_files = [ROOT / 'references' / n for n in ('tool_registry.md', 'figure_guide.md')]
doc = set()
for f in doc_files:
    doc |= set(re.findall(r'(?<![\w.])plot_[a-z_]+\b', f.read_text()))
doc -= {'plot_', 'plot_type', 'plot_xxx'}   # placeholders

missing_doc = real - doc
missing_code = doc - real
if missing_doc:
    warn(f'C1 代码有 {len(missing_doc)} 个 plot_* 文档未提及（考虑登记 tool_registry）: '
         + ', '.join(sorted(missing_doc)))
if missing_code:
    err(f'C1 文档声明但代码不存在的 plot_*（死链/改名）: ' + ', '.join(sorted(missing_code)))

# ---------- C2: version ----------
sk = (ROOT / 'SKILL.md').read_text()
if not re.search(r'^\s*version:\s*"([^"]+)"', sk, re.M):
    warn('C2 SKILL.md 无 frontmatter version')

# ---------- C3 + C4: dead links & legacy rule codes across all markdown ----------
md_files = all_md()
def _candidates(f, m):
    """反引号路径的解析根：skill 根目录；子 skill 自己的文件还可相对其 SKILL.md 所在目录。"""
    roots = [ROOT]
    if f.is_relative_to(ROOT / 'skills'):
        roots.append(f.parents[len(f.relative_to(ROOT / 'skills').parts) - 3])   # skills/<cat>/<name>/ 这一层
    return [r / m for r in roots]


for f in md_files:
    txt = f.read_text()
    rel = f.relative_to(ROOT)
    for m in re.findall(r'`((?:references|skills)/[A-Za-z0-9_/.-]+?\.md)`', txt):
        if not any(c.exists() for c in _candidates(f, m)):
            err(f'C3 {rel} 引用不存在的文档: {m}')
    legacy = re.findall(r'\[(?:[A-F]\d+(?:-[A-F]\d+)?(?:/[A-F]\d+)?)(?:, ?[A-F]\d+)*\]', txt)
    if legacy:
        err(f'C4 {rel} 仍有旧编号护栏写法 {sorted(set(legacy))[:6]}（改为命名规则，见 references/rules.md）')

# ---------- C5: tool_registry example lines ----------
tr = (ROOT / 'references' / 'tool_registry.md').read_text()
entries = re.findall(r'^### (.+?) \| category:', tr, re.M)
blocks = re.split(r'^### ', tr, flags=re.M)[1:]
no_example = [e for e, b in zip(entries, blocks) if '- **example**:' not in b.split('\n---')[0]]
if no_example:
    err(f'C5 tool_registry 条目缺 example 行: {", ".join(no_example)}')

# ---------- C6: .py existence ----------
for f in md_files:
    txt = f.read_text()
    rel = f.relative_to(ROOT)
    for m in re.findall(r'`((?:scripts|skills)/[A-Za-z0-9_/.-]+?\.py)`', txt):
        if not any(c.exists() for c in _candidates(f, m)):
            err(f'C6 {rel} 引用不存在脚本: {m}')

# ---------- report ----------
for w in warns:
    print('WARN  ', w)
for e in errors:
    print('ERROR ', e)
print(f'\n{len(errors)} ERROR / {len(warns)} WARN  |  real plot_*={len(real)} doc={len(doc)} '
      f'| md files={len(md_files)} | tool_registry entries={len(entries)}')
sys.exit(1 if errors else 0)
