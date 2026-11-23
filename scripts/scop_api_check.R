#!/usr/bin/env Rscript
# -*- coding: utf-8 -*-
# cns-bio-pilot scop_api_check — scop API 实存性 + 形参名自检（R 版）
#
# 用途：安装/更新 scop 后，或改动 skill 里任何 scop 调用后跑一遍。
#   1) 存在性：skill 文档（.md/.json/.R）里提到的 scop API 在当前 R 环境是否真实存在
#   2) 形参名：文档里 Fn(arg = ...) 写法的 arg 是否真是该函数的形参
#      —— 包装函数大多带 `...`，写错的参数名不报错、被静默吞掉（v24 之前 skill 里的
#         standard_scop(batch=, nFeature_min=, npca=) 就是这样错了很久）
#   3) 版本门：compat.yaml 的 scop.since_09（上游有、本机旧版没有）只报 WARN，
#      scop.removed_upstream（上游已删）提到时提示复核
#
# 用法：
#   Rscript scripts/scop_api_check.R [--strict] [--skill-dir /path/to/cns-bio-pilot]
#     --strict  把 "needs upgrade" WARN 升级为 FAIL（升级本机 scop 之后用）
# 退出码：0 = 无 FAIL；1 = 有 FAIL

args <- commandArgs(trailingOnly = TRUE)
script_path <- (function() {
  a <- commandArgs(trailingOnly = FALSE)
  f <- sub("^--file=", "", a[grep("^--file=", a)])
  if (length(f) == 1 && nchar(f) > 0) normalizePath(f) else NA
})()
skill_dir <- if (is.na(script_path)) normalizePath(".") else normalizePath(file.path(dirname(script_path), ".."))
if ("--skill-dir" %in% args) skill_dir <- args[which(args == "--skill-dir") + 1]
strict <- "--strict" %in% args
if (!dir.exists(skill_dir)) { cat("skill 目录不存在:", skill_dir, "\n"); quit(status = 1) }

# ---- 文档里会提到、但本来就不属于 scop 的名字（不核对） ----
NOT_SCOP <- c(
  # Seurat-native
  "RunPCA", "RunUMAP", "FindNeighbors", "FindMarkers", "FindAllMarkers", "FoldChange",
  "CreateSeuratObject", "Read10X", "RunHarmony", "NormalizeData", "FindVariableFeatures",
  "ScaleData", "SCTransform", "FindClusters", "Mixscape",
  # Seurat 6 新增（scop 未包装，文档以 Seurat:: 前缀提到）
  "RunPLS", "RunDiffusionMap", "TrajDETest", "PlotAnnotatedHeatmap", "PrepareSampleObject", "GenerateSampleObject",
  "SketchDataByGroup", "QuickCorTest", "FindmmNN", "FindsmNN", "NormalizeChiSquared", "ReadAtera", "LoadAtera",
  # 占位符 / 模板 / 其它包
  "RunSpatial", "RunX", "RunXxx", "ComplexHeatmap", "PyComplexHeatmap", "LDAPlot", "TrainCellTypist"
)

if (!requireNamespace("scop", quietly = TRUE)) {
  cat("scop NOT installed. Install:\n  remotes::install_github('mengxu98/scop')\n"); quit(status = 1)
}
if (!requireNamespace("yaml", quietly = TRUE)) {
  cat("yaml package required to read compat.yaml: install.packages('yaml')\n"); quit(status = 1)
}
scop_version <- as.character(packageVersion("scop"))
ns <- asNamespace("scop")
exports <- getNamespaceExports("scop")

compat_file <- file.path(skill_dir, "compat.yaml")
since_new <- removed_up <- character()
if (file.exists(compat_file)) {
  compat <- yaml::read_yaml(compat_file)$scop
  since_new <- c(compat$since_09$run, compat$since_09$other)
  removed_up <- c(compat$removed_upstream$run, compat$removed_upstream$other)
}

cat("=== scop", scop_version, "API 自检（存在性 + 形参名）===\n")
cat("skill 目录:", skill_dir, "\n")
cat("本机 scop exports:", length(exports), "（Run*:", sum(grepl("^Run", exports)), "）",
    if (length(since_new)) paste0("｜compat.yaml: since_0.9=", length(since_new), " removed_upstream=", length(removed_up)) else "", "\n\n")

# ============================================================
# 1. 扫描文档
# ============================================================
files <- list.files(skill_dir, pattern = "\\.(md|json|R)$", recursive = TRUE, full.names = TRUE)
files <- files[!grepl("(\\.git/|scop_api_check\\.R|/evals/results/)", files)]
texts <- lapply(files, function(f) tryCatch(paste(readLines(f, warn = FALSE, encoding = "UTF-8"), collapse = "\n"),
                                            error = function(e) ""))

# 候选 API 名：Run* / *_integrate / *Plot / *Heatmap / ATAC 家族 / 若干 helper
api_pattern <- paste0("(\\bRun[A-Z][a-zA-Z0-9_]*\\b(?!\\*)|\\b[A-Za-z0-9]+_integrate\\b|\\b[a-zA-Z0-9]+Plot\\b|",
                      "\\b[a-zA-Z0-9]+Heatmap\\b|\\b[A-Z][A-Za-z0-9]*ATAC[A-Za-z]*\\b|\\bATAC[A-Z][A-Za-z]*\\b|",
                      "\\b(adata_to_srt|srt_to_adata|h5ad_to_srt|srt_to_h5ad|loom_to_srt|loom_to_adata|",
                      "spe_to_srt|srt_to_spe|srt_to_giotto|giotto_to_srt|ConvertHomologs|GeneConvert|",
                      "ListCCCDB|PrepareCCCDB|ListDB|PrepareDB|CheckDataList|CheckDataMerge|CheckDataType|",
                      "CheckATACData|SpatialCoordinates|SpatialNeighborhoodProfile|GetSpatialGraph|",
                      "GetSpatialResult|SetSpatialImageAxes|ccc_to_adata|ccc_to_liana|env_requirements|",
                      "check_python|ListEnv|PrepareEnv|RemoveEnv|remove_python)\\b)")
extracted <- character()
for (t in texts) extracted <- union(extracted, unlist(regmatches(t, gregexpr(api_pattern, t, perl = TRUE))))
extracted <- sort(setdiff(extracted, NOT_SCOP))

exists_in <- function(fn) exists(fn, envir = ns, inherits = FALSE) || fn %in% exports
status <- vapply(extracted, function(fn) {
  if (exists_in(fn)) "ok"
  else if (fn %in% since_new) "upgrade"
  else if (fn %in% removed_up) "removed_local"   # 本机旧版还有、上游已删
  else "missing"
}, character(1))

# ---- 形参名解析 ----
# 去掉 R 注释（引号外）与围栏代码块之外的文字都保留；逐个 Fn( 找到匹配括号，按顶层逗号切参
strip_comments <- function(x) {
  # 先把引号串换成占位符（避免串里的 # 被当注释），删注释后再换回
  m <- gregexpr('"[^"]*"|\'[^\']*\'', x, perl = TRUE)
  toks <- regmatches(x, m)[[1]]
  regmatches(x, m) <- as.list(paste0("\001", seq_along(toks), "\002"))
  x <- gsub("#[^\n]*", "", x)
  for (i in seq_along(toks)) x <- sub(paste0("\001", i, "\002"), toks[i], x, fixed = TRUE)
  x
}
call_args <- function(x, fn) {
  out <- list(); pos <- 1
  pat <- paste0("(?<![A-Za-z0-9_.])(?:[A-Za-z][A-Za-z0-9.]*::)?", fn, "\\(")
  repeat {
    m <- regexpr(pat, substring(x, pos), perl = TRUE)
    if (m[1] < 0) break
    start <- pos + m[1] - 1 + attr(m, "match.length") - 1   # position of "("
    depth <- 0; i <- start; q <- NA_character_
    while (i <= nchar(x)) {
      ch <- substr(x, i, i)
      if (!is.na(q)) { if (ch == q) q <- NA_character_ }
      else if (ch %in% c('"', "'")) q <- ch
      else if (ch == "(") depth <- depth + 1
      else if (ch == ")") { depth <- depth - 1; if (depth == 0) break }
      i <- i + 1
    }
    inner <- substr(x, start + 1, i - 1)
    # 顶层切分
    parts <- c(); buf <- ""; d <- 0; q <- NA_character_
    for (ch in strsplit(inner, "", fixed = TRUE)[[1]]) {
      if (!is.na(q)) { buf <- paste0(buf, ch); if (ch == q) q <- NA_character_; next }
      if (ch %in% c('"', "'")) { q <- ch; buf <- paste0(buf, ch); next }
      if (ch %in% c("(", "[", "{")) d <- d + 1
      if (ch %in% c(")", "]", "}")) d <- d - 1
      if (ch == "," && d == 0) { parts <- c(parts, buf); buf <- "" } else buf <- paste0(buf, ch)
    }
    parts <- c(parts, buf)
    args <- c()
    for (p in parts) {
      p <- trimws(p)
      nm <- regmatches(p, regexpr("^[A-Za-z._][A-Za-z0-9._]*\\s*=(?!=)", p, perl = TRUE))
      # 排除 ==、<=、>=、!= 、-> 、<-
      if (length(nm) && !grepl("(==|<=|>=|!=|->|<-)", substr(p, 1, nchar(nm) + 1))) args <- c(args, sub("\\s*=$", "", nm))
    }
    if (length(args)) out[[length(out) + 1]] <- list(fn = fn, args = unique(args))
    pos <- i
  }
  out
}
formal_union <- function(fn) {
  cands <- c(fn, paste0(fn, ".Seurat"), paste0(fn, ".srt"), paste0(fn, ".SeuratLike"))
  fml <- list()
  for (cf in cands) if (exists(cf, envir = ns, inherits = FALSE)) fml[[cf]] <- formals(get(cf, envir = ns))
  m <- tryCatch(methods::getMethod(fn, "Seurat", where = ns, optional = TRUE), error = function(e) NULL)
  if (!is.null(m)) fml[["S3:Seurat"]] <- formals(m)
  if (!length(fml)) return(NULL)
  list(names = unique(unlist(lapply(fml, names))), dots = any(vapply(fml, function(f) "..." %in% names(f), logical(1))))
}

arg_fail <- character(); arg_warn <- character()
clean <- lapply(texts, strip_comments)
for (fn in extracted[status == "ok"]) {
  fu <- formal_union(fn); if (is.null(fu)) next
  for (k in seq_along(clean)) for (call in call_args(clean[[k]], fn)) {
    bad <- setdiff(call$args, fu$names)
    for (b in bad) {
      msg <- sprintf("%s(%s = ...)  [%s]", fn, b, basename(files[k]))
      if (fu$dots) arg_warn <- c(arg_warn, paste(msg, "— 不是形参，会被 ... 静默吞掉"))
      else arg_fail <- c(arg_fail, paste(msg, "— 不是形参，运行时报 unused argument"))
    }
  }
}

# ============================================================
# 2. 报告
# ============================================================
verdict <- function(title, v, sym) if (length(v)) { cat(sym, title, "（", length(v), "）:\n", sep = ""); for (a in v) cat("   ", a, "\n", sep = ""); cat("\n") }
cat("✅ 存在:", sum(status == "ok"), "个\n")
if (any(status == "removed_local")) cat("ℹ️  本机旧版还有、上游已删除（", sum(status == "removed_local"),
    "）——文档只能在迁移表里提到，不能当现行 API:\n   ", paste(extracted[status == "removed_local"], collapse = ", "), "\n\n", sep = "")
up <- extracted[status == "upgrade"]
if (length(up)) {
  cat(if (strict) "❌" else "⚠️ ", "本机 scop ", scop_version, " 没有、上游新版才有（", length(up),
      "）——升级 scop_env 后可用", if (strict) "（--strict）" else "；若任务要用这些 API，先向用户申请升级", ":\n   ", sep = "")
  cat(paste(up, collapse = ", "), "\n\n")
}
rl <- extracted[status == "removed_local"]
if (length(rl)) cat("ℹ️  本机旧版还有、上游已删除（", length(rl), "）——文档只能在迁移表里提到，不能当现行 API:\n   ", paste(rl, collapse = ", "), "\n\n", sep = "")
verdict("形参名错误（函数存在但参数名不对）", unique(arg_fail), "❌")
verdict("形参名可疑（被 ... 吞掉；逐个对照 ?scop::Fn）", unique(arg_warn), "⚠️")
miss <- extracted[status == "missing"]
if (length(miss)) {
  cat("❌ 缺失（本机与 compat.yaml 都对不上）:\n", sep = "")
  for (a in miss) {
    sim <- exports[agrep(a, exports, max.distance = 0.2, ignore.case = TRUE)]
    cat("   ", a, if (length(sim)) paste(" → 可能的正确名:", paste(head(sim, 3), collapse = "/")) else "", "\n", sep = "")
  }
  cat("\n修复：真实存在但改名 → 改文档；写错 → 改成真实 API；上游新版才有 → 登记进 compat.yaml scop.since_09\n")
}
n_fail <- length(miss) + length(unique(arg_fail)) + if (strict) length(up) else 0
cat(if (n_fail) paste0("❌ ", n_fail, " FAIL") else "✅ 无 FAIL", " ｜ WARN: ", length(up) + length(unique(arg_warn)), "\n")
quit(status = if (n_fail) 1 else 0)
