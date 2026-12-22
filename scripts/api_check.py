#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
cns-bio-pilot api_check — API 实存性自检

用途：每次安装或更新 omicverse（或 scop/pertpy 等）后，跑一遍确认 skill 文档里
提到的 API 在当前环境真实存在。防止"文档写了 ov.xxx.yyy 但新版改名/删除了"
导致的运行时 AttributeError。

用法：
    python scripts/api_check.py                    # 扫描 skill 文档 + 验证 omicverse
    python scripts/api_check.py --skill-dir /path/to/cns-bio-pilot
    python scripts/api_check.py --package omicverse
    python scripts/api_check.py --kwargs         # 关键字参数级自检（实参 vs 真实签名）
    python scripts/api_check.py --help

工作流：
  1. 扫描 skill 全部 .md/.json/.py 文件，提取所有 ov.* API 调用
  2. 在当前 Python 环境逐个 hasattr() 检查
  3. 对"已知故意不存在的负结果 API"（白名单）跳过
  4. 报告：哪些存在 / 哪些缺失 / 缺失的修复建议

设计原则：
  - 不硬编码 API 列表——从 skill 文档动态提取，skill 加新 API 自动纳入
  - 白名单管理"故意不存在的负结果"（如 ov.pl.add_labels 文档里标注为不存在）
  - 每条 FAIL 给修复建议（用 dir() 找最接近的真实 API）

退出码：0 = 全部通过；1 = 有 FAIL（缺失 API / 实参签名不符）
"""
import argparse, ast, os, re, sys, importlib, inspect

# ============================================================
# 已知"故意不存在的负结果 API"白名单
# 这些 API 在 skill 文档里是作为"does NOT exist"的负结果说明出现的，
# 不是错误调用，验证时跳过。
# 每项格式：(api_pattern, reason)
# ============================================================
NEGATIVE_RESULT_WHITELIST = {
    "ov.pl.add_labels": "documented as non-existent (figure_guide.md: use ax.text instead)",
    "ov.pl.get_cmap_seg": "documented as non-existent (use 'Reds' or ov.pl.Forbidden_Cmap)",
    "ov.pl.stacking_vol": "documented as non-existent (use manual gridspec + ov.pl.volcano)",
    "ov.pl.space": "documented as non-existent (use ov.pl.plot_spatial)",
    "ov.io.read_visium": "documented as non-existent (use ov.space.read_visium_10x)",
    "ov.space.read_visium_hd": "documented as non-existent (reader is ov.io.read_visium_hd)",
    "ov.pl.xxx": "placeholder token in prose, not an API call",
    "ov.pl.hist": "stale shorthand quoted in pitfall_inbox as non-existent (real: ov.pl.histplot)",
    "ov.io.read_": "extraction artifact (read_visium_hd truncated by regex)",
    "ov.pp.scdblfinder": "documented as non-existent in 2.5.0 (doublets go through ov.pp.qc(doublets_method='scdblfinder'))",
    "ov.single.pyDEG": "documented as non-existent (real: ov.bulk.pyDEG)",
    "ov.pp.spatial_neighbors": "documented as moved to ov.space.spatial_neighbors",
    "ov.space.BANKSY": "documented as standalone (not wrapped in ov.space)",
    "ov.space.BINARY": "documented as standalone (not wrapped in ov.space)",
    "ov.space.GraphST": "documented as standalone (not wrapped in ov.space)",
    "ov.space.COMMOT": "documented as no public method (use COMMOT standalone)",
    "ov.single.MetabolityCCC": "documented as misspelling (real: MetaboliteCCC)",
    # pertpy 0.7 → 1.0 breaking changes (documented as removed in perturbation/SKILL.md)
    "pt.tl.PseudobulkDE": "documented as removed in pertpy 1.0 (use PseudobulkSpace + PyDESeq2)",
    "pt.tl.PerturbationSignature": "documented as removed in pertpy 1.0 (use Mixscape.perturbation_signature)",
    "pt.tl.perturbation_embedding": "documented as removed in pertpy 1.0 (use CentroidSpace.compute + sc.tl.leiden)",
    "pt.tl.cluster_perturbations": "documented as removed in pertpy 1.0 (use CentroidSpace + scanpy clustering)",
}

# 包名 → import 名 + API 前缀 映射
PACKAGE_MAP = {
    "omicverse": {"import": "omicverse", "prefix": "ov", "attr": "ov"},
    "pertpy":    {"import": "pertpy",    "prefix": "pt", "attr": "pt"},
}


def extract_apis_from_skill(skill_dir, prefix="ov"):
    """扫描 skill 目录全部 .md/.json/.py，提取所有 {prefix}.* API 调用

    支持二级（ov.pp.qc）和三级（ov.pp.ambient.remove_ambient）API。
    模块名覆盖 omicverse (pp/pl/single/space/bulk/io/plot/read/utils/fm/style)
    和 pertpy (tl/pl/tools) 等不同包的命名约定。
    """
    # 包内子模块名集合——按 prefix 区分（omicverse vs pertpy 命名不同）
    if prefix == "pt":
        modules = r"tl|pl|tools|data|datasets|io|utils"
    else:
        modules = r"pp|pl|single|space|bulk|io|plot|read|utils|fm|style|synbio|Agent"
    apis = set()
    # 二级 API: <prefix>.<module>.<name>
    two_level = rf"\b{re.escape(prefix)}\.(?:{modules})\.[a-zA-Z_][a-zA-Z_0-9]*"
    # 三级 API: <prefix>.<module>.<sub>.<name>  （用于 ov.pp.ambient.remove_ambient 这种子包）
    three_level = rf"\b{re.escape(prefix)}\.(?:{modules})\.[a-zA-Z_][a-zA-Z_0-9]*\.[a-zA-Z_][a-zA-Z_0-9]*"
    for root, _, files in os.walk(skill_dir):
        if ".git" in root:
            continue
        for fn in files:
            if not fn.endswith((".md", ".json", ".py")):
                continue
            fp = os.path.join(root, fn)
            try:
                with open(fp, encoding="utf-8") as f:
                    text = f.read()
                # 先吃三级（更具体），再吃二级；set 自动去重
                for m in re.finditer(three_level, text):
                    apis.add(m.group(0))
                for m in re.finditer(two_level, text):
                    apis.add(m.group(0))
            except Exception:
                pass
    return sorted(apis)


def resolve_api(obj, api_str, prefix):
    """把 'ov.pp.qc' 解析成实际属性——逐级 getattr"""
    # 去掉 prefix（如 'ov.'）
    parts = api_str.split(".")
    # parts[0] == prefix（如 'ov'）
    cur = obj
    for part in parts[1:]:
        if not hasattr(cur, part):
            return None, f"{'.'.join(parts[:parts.index(part)+1])} not found"
        cur = getattr(cur, part)
    return cur, None


def find_similar(obj, missing_attr, mod_path):
    """在模块里找最接近 missing_attr 的真实属性名（给修复建议）"""
    try:
        members = [x for x in dir(obj) if not x.startswith("_")]
        # 简单模糊匹配：包含关系
        lower = missing_attr.lower()
        candidates = [x for x in members if lower in x.lower() or x.lower() in lower]
        if not candidates:
            # 首字母/前缀匹配
            candidates = [x for x in members if x[0].lower() == lower[0]]
            candidates = candidates[:5]
        return candidates[:5]
    except Exception:
        return []


# ============================================================
# --kwargs：关键字参数级自检
# 存在性检查只保证 ov.pp.qc 这个名字在；这里把文档里每个 python 代码块的
# ov.* / pt.* 调用按真实签名核对：未知关键字、必填参数缺失、位置参数超量。
# 形参带 **kwargs 的函数只能标 UNVERIFIED——那正是 mt_thresh= / method=
# 被静默吞掉的一类，必须靠真跑确认。
# ============================================================
_PY_FENCE = re.compile(r"^```(?:python|py|python3)[ \t]*\r?\n(.*?)^```", re.S | re.M)
_MAGIC_LINE = re.compile(r"^\s*(?:!|%)")  # IPython !shell / %magic lines


def _iter_code(skill_dir):
    """yield (relpath, first_lineno, code)：.md 里的 python 代码块 + 全部 .py"""
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, skill_dir)
            try:
                with open(fp, encoding="utf-8") as f:
                    text = f.read()
            except Exception:
                continue
            if fn.endswith(".md"):
                for m in _PY_FENCE.finditer(text):
                    yield rel, text[:m.start(1)].count("\n") + 1, m.group(1)
            elif fn.endswith(".py"):
                yield rel, 1, text


def _dotted(node, roots):
    """Attribute 链 → 'ov.pp.qc'；根不是 ov/pt 时返回 None"""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name) and node.id in roots:
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def _signature_of(obj):
    """函数 / 方法 / 类（取 __init__）的签名；类上取到的函数去掉 self。拿不到返回 None"""
    try:
        if inspect.isclass(obj):
            if getattr(obj, "__init__", None) is object.__init__:
                return None
            return inspect.signature(obj)
        sig = inspect.signature(obj)
        params = list(sig.parameters.values())
        if params and params[0].name in ("self", "cls") and not inspect.ismethod(obj):
            sig = sig.replace(parameters=params[1:])
        if all(p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD) for p in sig.parameters.values()):
            return None  # 裸包装 (*args, **kwargs)，没有可用签名
        return sig
    except (TypeError, ValueError):
        return None


def _check_one_call(sig, n_pos, kw_names, has_star):
    """返回 (errors, unverifiable)"""
    params = list(sig.parameters.values())
    positional = [p for p in params if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    has_var_pos = any(p.kind is p.VAR_POSITIONAL for p in params)
    has_var_kw = any(p.kind is p.VAR_KEYWORD for p in params)
    accepted = {p.name for p in params if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
    errors, unverifiable = [], []
    if not has_star and not has_var_pos and n_pos > len(positional):
        errors.append(f"{n_pos} positional args but signature takes {len(positional)}")
    unknown = [k for k in kw_names if k not in accepted]
    if unknown:
        (unverifiable if has_var_kw else errors).append(f"unknown kwarg {unknown}")
    # **kwargs 只收多余关键字，填不了具名必填参数——所以这里不看 has_var_kw
    if not has_star:
        missing = [p.name for p in params if p.default is p.empty
                   and p.kind is p.KEYWORD_ONLY and p.name not in kw_names]
        if not has_var_pos:
            missing += [p.name for p in positional[n_pos:]
                        if p.default is p.empty and p.name not in kw_names]
        if missing:
            errors.append(f"missing required {missing}")
    return errors, unverifiable


def check_kwargs(skill_dir, package="omicverse"):
    """--kwargs 模式：AST 解析文档里的 python 代码，按真实签名核对每个调用的实参"""
    pkg_info = PACKAGE_MAP[package]
    try:
        mod = importlib.import_module(pkg_info["import"])
    except ImportError as e:
        print(f"❌ 无法 import {package}: {e}")
        return 1
    prefix = pkg_info["prefix"]
    roots = {prefix: package}
    print(f"=== {package} {getattr(mod, '__version__', '?')} 关键字参数自检 ===")
    print(f"skill 目录: {skill_dir}\n")

    n_units = n_calls = n_nosig = 0
    findings = []  # (relpath, lineno, target, kind, msg)
    for rel, first, code in _iter_code(skill_dir):
        # IPython 魔法行换成等行数的占位，保证行号对得上
        code = "\n".join("pass" if _MAGIC_LINE.match(l) else l for l in code.split("\n"))
        try:
            tree = ast.parse(code)
        except SyntaxError:
            continue
        n_units += 1
        # 同一代码单元里 var = ov.x.Y(...) → var.method() 可按类解析
        var_class = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                tgt = _dotted(node.value.func, roots)
                for name in node.targets:
                    if tgt and isinstance(name, ast.Name):
                        var_class[name.id] = tgt
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            target = _dotted(node.func, roots)
            if target is None:
                func = node.func
                if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) \
                        and func.value.id in var_class:
                    target = f"{var_class[func.value.id]}.{func.attr}"
                else:
                    continue
            if any(target == w or target.startswith(w + ".") for w in NEGATIVE_RESULT_WHITELIST):
                continue
            obj, _err = resolve_api(mod, target, prefix)
            n_calls += 1
            sig = _signature_of(obj) if obj is not None else None
            if sig is None:
                n_nosig += 1
                continue
            kw_names = [k.arg for k in node.keywords if k.arg is not None]
            has_star = any(k.arg is None for k in node.keywords)
            errors, unverifiable = _check_one_call(sig, len(node.args), kw_names, has_star)
            lineno = first + node.lineno - 1
            for msg in errors:
                findings.append((rel, lineno, target, "ERROR", msg))
            for msg in unverifiable:
                findings.append((rel, lineno, target, "UNVERIFIED", msg))

    print(f"解析 {n_units} 个代码单元，核对 {n_calls} 个 {prefix}.* 调用"
          f"（{n_nosig} 个拿不到签名：内建 / C 扩展 / 裸包装）\n")
    for kind, label in (("ERROR", "❌ 实参与签名不符"), ("UNVERIFIED", "⚠️  进了 **kwargs，静态无法确认")):
        rows = sorted(f for f in findings if f[3] == kind)
        print(f"{'─' * 60}\n{label}: {len(rows)}")
        for rel, lineno, target, _kind, msg in rows:
            print(f"   {rel}:{lineno}  {target}()  {msg}")
    print("─" * 60)
    n_err = sum(1 for f in findings if f[3] == "ERROR")
    if n_err:
        print("\n修复方式: 按真实签名改调用；或该行是'故意写错'的负结果 → 加 NEGATIVE_RESULT_WHITELIST。\n"
              "          UNVERIFIED 行必须靠真跑确认该关键字是否生效。")
    else:
        print("\n✅ 全部调用的实参与签名一致。")
    return 1 if n_err else 0


def check_apis(skill_dir, package="omicverse"):
    """主检查函数"""
    pkg_info = PACKAGE_MAP.get(package)
    if not pkg_info:
        print(f"❌ 未知包: {package}（支持: {list(PACKAGE_MAP)}）")
        return 1

    # import 包
    try:
        obj = importlib.import_module(pkg_info["import"])
        ver = getattr(obj, "__version__", "?")
        print(f"=== {package} {ver} API 实存性自检 ===")
        print(f"skill 目录: {skill_dir}")
        print()
    except ImportError as e:
        print(f"❌ 无法 import {package}: {e}")
        print(f"   先装包: pip install {package}")
        return 1

    prefix = pkg_info["prefix"]
    apis = extract_apis_from_skill(skill_dir, prefix)
    print(f"从 skill 文档提取 {len(apis)} 个唯一 {prefix}.* API\n")

    ok, missing, whitelisted = [], [], []
    for api in apis:
        if api in NEGATIVE_RESULT_WHITELIST:
            whitelisted.append(api)
            continue
        resolved, err = resolve_api(obj, api, prefix)
        if resolved is not None:
            ok.append(api)
        else:
            missing.append((api, err))

    # 报告
    print(f"{'='*60}")
    print(f"✅ 存在: {len(ok)}")
    print(f"⬜ 白名单（故意不存在的负结果）: {len(whitelisted)}")
    print(f"❌ 缺失（skill 提到但环境不存在）: {len(missing)}")
    print(f"{'='*60}")

    if whitelisted:
        print(f"\n⬜ 白名单 API（跳过——文档里已标注为'不存在/已修正'）:")
        for api in whitelisted:
            print(f"   {api}  — {NEGATIVE_RESULT_WHITELIST[api]}")

    if missing:
        print(f"\n❌ 缺失的 API（需修正 skill 文档或更新白名单）:")
        for api, err in sorted(missing):
            # 找修复建议
            parts = api.split(".")
            mod_path = ".".join(parts[:-1])
            missing_attr = parts[-1]
            try:
                parent = obj
                for part in parts[1:-1]:
                    parent = getattr(parent, part, None)
                    if parent is None:
                        break
                suggestions = find_similar(parent, missing_attr, mod_path) if parent else []
            except Exception:
                suggestions = []
            sug_str = f" → 可能的正确名: {suggestions}" if suggestions else ""
            print(f"   {api}  ({err}){sug_str}")
        print(f"\n修复方式:")
        print(f"  1. 若 API 真实存在但改名 → 更新 skill 文档里的调用")
        print(f"  2. 若 API 确实不存在（文档写错）→ 更正为真实 API 或标注'不存在'")
        print(f"  3. 若是'故意不存在的负结果说明' → 加入本脚本的 NEGATIVE_RESULT_WHITELIST")
        return 1
    else:
        print(f"\n✅ 全部通过——skill 文档里的 {prefix}.* API 在当前环境均真实存在。")
        return 0


def diff_mode(skill_dir, package="omicverse"):
    """--diff mode: compare installed version vs compat.yaml verified version.

    Reports exactly what changed so you only update what's needed.
    """
    import yaml as _yaml

    compat_path = os.path.join(skill_dir, "compat.yaml")
    if not os.path.isfile(compat_path):
        print("❌ compat.yaml not found — create it first (version declaration)")
        return 1

    with open(compat_path, encoding="utf-8") as f:
        compat = _yaml.safe_load(f)

    if package not in compat:
        print(f"❌ '{package}' not in compat.yaml")
        return 1

    verified = compat[package]["verified_against"]
    compat_range = compat[package].get("compatible_range", "?")
    last_date = compat[package].get("last_verified", "?")

    # Get installed version
    info = PACKAGE_MAP.get(package)
    if not info:
        print(f"❌ '{package}' not in PACKAGE_MAP")
        return 1
    try:
        mod = importlib.import_module(info["import"])
    except ImportError:
        print(f"❌ {package} not installed")
        return 1
    installed = getattr(mod, "__version__", "?")

    print(f"{'='*60}")
    print(f"  {package} version diff check")
    print(f"{'='*60}")
    print(f"  Installed:        {installed}")
    print(f"  Skill verified:   {verified}  (last: {last_date})")
    print(f"  Compatible range: {compat_range}")
    print()

    if installed == verified:
        print("✅ Versions match — no diff needed. Skill docs are current.")
        return 0

    print(f"⚠️  VERSION MISMATCH: installed {installed} ≠ verified {verified}")
    print(f"    Scanning for API surface differences...\n")

    # 1. Get all documented APIs from skill
    prefix = info["prefix"]
    doc_apis = set(extract_apis_from_skill(skill_dir, prefix))

    # 2. Get all actual APIs from installed package (3-level deep scan)
    actual_apis = set()
    for attr in dir(mod):
        if attr.startswith("_"):
            continue
        actual_apis.add(f"{prefix}.{attr}")
        submod = getattr(mod, attr, None)
        if submod is None:
            continue
        # 2nd level
        try:
            for sub_attr in dir(submod):
                if sub_attr.startswith("_"):
                    continue
                full2 = f"{prefix}.{attr}.{sub_attr}"
                actual_apis.add(full2)
                # 3rd level (for sub-packages like ov.pp.ambient.* and classes like ov.space.Deconvolution.*)
                try:
                    sub2 = getattr(submod, sub_attr, None)
                    if sub2 is not None and not callable(sub2):
                        for sub2_attr in dir(sub2):
                            if sub2_attr.startswith("_"):
                                continue
                            actual_apis.add(f"{full2}.{sub2_attr}")
                except Exception:
                    pass
        except Exception:
            pass

    # 3. Compare — use hasattr resolution for "removed" (robust against lazy-load/classes)
    # APIs in skill docs but NOT resolvable in installed (removed/renamed)
    removed = []
    for api in sorted(doc_apis):
        # Skip whitelist entries
        if api in NEGATIVE_RESULT_WHITELIST:
            continue
        if any(api.startswith(w) for w in NEGATIVE_RESULT_WHITELIST):
            continue
        # Resolve via hasattr chain (same as check_apis does)
        resolved, err = resolve_api(mod, api, prefix)
        if resolved is None:
            removed.append(api)

    # APIs in installed but NOT in skill docs (new — potential additions)
    # Only report 2-level APIs (prefix.module.name) that look like public functions
    new_candidates = sorted([a for a in actual_apis - doc_apis
                            if a.count(".") >= 2 and not a.split(".")[-1].startswith("_")])

    # 4. Find files still referencing old version string
    old_version_refs = []
    for root, _, files in os.walk(skill_dir):
        if ".git" in root:
            continue
        for fn in files:
            if not fn.endswith((".md", ".py", ".R", ".json")):
                continue
            fp = os.path.join(root, fn)
            try:
                with open(fp, encoding="utf-8") as f:
                    if verified in f.read():
                        rel = os.path.relpath(fp, skill_dir)
                        old_version_refs.append(rel)
            except Exception:
                pass

    # 5. Report
    print(f"{'─'*60}")
    if removed:
        print(f"\n❌ REMOVED/RENAMED (in skill docs but NOT in {package} {installed}): {len(removed)}")
        for api in removed[:20]:
            print(f"   {api}")
        if len(removed) > 20:
            print(f"   ... and {len(removed)-20} more")
    else:
        print(f"\n✅ No removed APIs — all documented APIs still exist in {installed}")

    if new_candidates:
        print(f"\n🆕 NEW in {installed} (not yet in skill docs): {len(new_candidates)} candidates")
        for api in new_candidates[:30]:
            print(f"   {api}")
        if len(new_candidates) > 30:
            print(f"   ... and {len(new_candidates)-30} more")
    else:
        print(f"\n✅ No significant new APIs detected")

    if old_version_refs:
        print(f"\n📁 Files still referencing '{verified}' ({len(old_version_refs)} files):")
        for ref in old_version_refs:
            print(f"   {ref}")
    else:
        print(f"\n✅ No files reference old version '{verified}'")

    # 6. Verdict
    print(f"\n{'='*60}")
    needs_update = bool(removed) or bool(old_version_refs)
    if needs_update:
        n_files = len(set(
            [os.path.relpath(os.path.join(skill_dir, r), skill_dir) for r in old_version_refs]
        ))
        print(f"  VERDICT: {len(removed)} APIs removed + {n_files} files need version update")
        print(f"  ACTION:  update compat.yaml verified_against to {installed},")
        print(f"           fix removed APIs in docs, optionally document new APIs.")
    else:
        print(f"  VERDICT: Only new APIs (no breaking changes). Update compat.yaml")
        print(f"           verified_against to {installed} and optionally document new APIs.")
    print(f"{'='*60}")

    return 0


def main():
    ap = argparse.ArgumentParser(
        description="cns-bio-pilot API 实存性自检 + 版本差异检测",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python scripts/api_check.py                       # 默认检查全部已配置包（omicverse + pertpy）
  python scripts/api_check.py --package omicverse   # 只检查 omicverse
  python scripts/api_check.py --package pertpy      # 只检查 pertpy
  python scripts/api_check.py --diff                # 版本差异检测（installed vs compat.yaml）
  python scripts/api_check.py --diff --package pertpy
  python scripts/api_check.py --kwargs            # 未知关键字 / 缺必填参数 / 位置参数超量
  python scripts/api_check.py --skill-dir ~/.agents/skills/cns-bio-pilot

退出码: 0 = 全部通过; 1 = 有缺失 API / 版本不匹配需更新
        """,
    )
    default_skill_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--skill-dir", default=default_skill_dir, help="cns-bio-pilot skill 根目录")
    ap.add_argument("--package", default=None, choices=list(PACKAGE_MAP) + [None],
                    help=f"要检查的包（默认: 全部 = {list(PACKAGE_MAP)}）")
    ap.add_argument("--diff", action="store_true",
                    help="版本差异检测模式：对比 installed vs compat.yaml，报告精确变化")
    ap.add_argument("--kwargs", action="store_true",
                    help="关键字参数级自检：AST 解析文档里的 python 代码块，逐个调用核对实参与真实签名")
    a = ap.parse_args()
    if a.diff and a.kwargs:
        ap.print_usage()
        print("--diff 与 --kwargs 是两种独立模式，请分开跑")
        return 1

    if not os.path.isdir(a.skill_dir):
        print(f"❌ skill 目录不存在: {a.skill_dir}")
        return 1

    if a.diff:
        targets = [a.package] if a.package else ["omicverse"]
        final_rc = 0
        for pkg in targets:
            rc = diff_mode(a.skill_dir, pkg)
            if rc != 0:
                final_rc = 1
        return final_rc

    if a.kwargs:
        targets = [a.package] if a.package else ["omicverse"]
        final_rc = 0
        for pkg in targets:
            print()
            if check_kwargs(a.skill_dir, pkg) != 0:
                final_rc = 1
        return final_rc

    # Default: full API existence check
    targets = [a.package] if a.package else list(PACKAGE_MAP)
    final_rc = 0
    for pkg in targets:
        print()
        rc = check_apis(a.skill_dir, pkg)
        if rc != 0:
            final_rc = 1
    return final_rc


if __name__ == "__main__":
    sys.exit(main())
