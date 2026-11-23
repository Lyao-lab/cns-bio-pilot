# cns-bio-pilot 评测体系（evals/）

路由/触发/图型回归测试，用于每次修改 SKILL.md 或路由相关文档后验证"路由表清晰、触发不误伤、图型不选错"。

## 组成

| 文件 | 作用 |
|---|---|
| `route_cases.yaml` | 路由测试集（41 条：clean / near_miss / negative），判定"用户话术 → 正确子 skill" |
| `trigger_cases.yaml` | 触发测试集（15 条），判定"description → 该/不该触发 cns-bio-pilot"（有 docx/pdf/pptx 等干扰技能在场） |
| `chart_cases.yaml` | 图型选择测试集（22 条），判定"数据形态/分析输出 → 首选图型"（prompt 为 `prompts/chart_prompt.md`，手工维护） |
| `sync_prompts.py` | 从 SKILL.md 重新生成 `prompts/route_prompt.md` 与 `trigger_prompt.md`——**改了 SKILL.md 必跑** |
| `run_eval.py` | 评测器：打分 + 写 `results/`；有失败退出码为 1 |
| `lint_skill.py` | 结构 lint（frontmatter、description 长度、引用死链、路由表↔目录双向一致、触发语、500 行上限） |
| `desc_overlap.py` | 子 skill description 语义重叠检测 |
| `consistency_check.py` | docs↔code 漂移（plot_* 清单、规则编号连续性、死链、.py 存在性） |
| `freshness_check.py` | 时效敏感文件的 review_by 过期检查 |
| `check_all.py` | 一键跑 lint + consistency + freshness + desc_overlap |
| `results/` | 每轮结果 JSON（含逐条输出），按时间戳留档 |

## 日常使用（改完 SKILL.md 后）

```bash
cd ~/.agents/skills/cns-bio-pilot/evals
~/miniforge3/envs/sc/bin/python check_all.py          # 1. 结构机检（秒级）
~/miniforge3/envs/sc/bin/python sync_prompts.py       # 2. 同步评测 prompt
# 3. 评测（二选一）：
# a) 有 OpenAI 兼容 API：
EVAL_BASE_URL=... EVAL_API_KEY=... EVAL_MODEL=... ~/miniforge3/envs/sc/bin/python run_eval.py --suite route
# b) agent 驱动（无 API key 时）：
#    run_eval.py --suite route --backend print  导出 prompt；
#    让子代理**盲答**（只给 prompt 模板 + id/utterance 列表，不给 expected），每个子代理一批；
#    合并答案成 answers.json 后打分：
~/miniforge3/envs/sc/bin/python run_eval.py --suite route --from-json answers.json
```

## 判定规则

- route 套件：输出包含期望子 skill ID 即通过；`not_contains` 可禁指定兄弟 ID（near-miss 对）；负例需字面输出 `NONE`
- trigger 套件：正例需选中 `cns-bio-pilot`；负例只要**没选** cns-bio-pilot 即通过
- chart 套件：输出包含期望图型名即通过

## 加新用例的时机

- 真实使用中每抓到一次路由错误/误触发 → 补一条 near_miss
- 新增子 skill → 至少 1 条 clean + 与最相近兄弟的 1 条 near_miss
- 用例话术尽量用用户原话

## 评测记录

见 `../BENCHMARK.md`。最近一轮：2026-11-23（v24.0，路由重构 + 护栏合并后的回归）。
