# Meta-methodology: How to Find and Solve Problems

> Cross-project, cross-tool principles for "how to think" — not a list of specific pitfalls. Every pitfall violates at least one principle below.
> Distilled from: fieldwork on this lab's projects, recurring failure modes on GitHub/Biostars, and failures specific to LLM-assisted bioinformatics. Foundational literature: Luecken & Theis 2019, Heumos et al. 2023 (sc-best-practices), Squair et al. 2021, Lähnemann et al. 2020.
> The enforceable subset of these principles is the guard list in `SKILL.md` §Guards; this page explains the reasoning behind it.

## 1. Verify Preconditions, Don't Assume Them

Every method, API, and LLM output carries assumptions. The dangerous case is code that **runs** — it lowers vigilance.

| What you assume | What to verify |
|---|---|
| "this function / parameter exists" | `inspect.signature(func)`, `?fn`, official docs — wrapper-layer argument names drift, and wrong names are often swallowed by `...` |
| "this GEO/PMID/gene name is real" | batch-check NCBI/HGNC — LLM citations are sometimes fabricated |
| "DESeq2 assumes replicates" | is donor in the design? n≤3 per group = exploratory |
| "CellChat p<0.001 = real signaling" | it assumes mRNA ≈ protein activity; multi-method consensus is the minimum |
| "deconvolution proportions are true" | the reference is a strong prior; validate against marker co-expression |
| "code runs = result correct" | are the statistical and biological semantics right? No error ≠ correct |

**Discipline**: before using a method or an LLM-produced result, be able to say "it assumes X, I checked X with Y". Unverifiable → downgrade to exploratory and say so.

## 2. State Semantic Boundaries Explicitly

The same artifact means different things in different uses and cannot be swapped. The number computes; the semantics are already wrong.

| Confusion | Consequence |
|---|---|
| corrected embedding used as raw counts for DE | disease signal erased |
| normalized/log layer fed to a tool needing raw counts | NB assumptions break, p-values meaningless |
| per-sample z-score compared across samples | "difference" is a scaling artifact |
| module score with a hard cutoff | invents a false positive/negative boundary |
| exploratory result in confirmatory language | overclaim |
| inference (annotation / CCC / deconvolution) treated as measurement | prediction from an imperfect reference taken as fact |

**Discipline**: every time you use data for something new, ask "do the semantics of this artifact support what I'm about to do?" `adata.X` being raw or normalized must be declared, not assumed.

## 3. Who Is N — Always State the Replicate Unit

cell ≠ donor; spot ≠ tissue; bin ≠ section. This single root error underlies pseudoreplication, CCC, and composition analyses.

| Wrong unit | Artifact |
|---|---|
| 10,000 cells treated as 10,000 replicates | per-cell tests explosively inflate significance |
| spots/bins treated as independent samples | spatial autocorrelation inflates n (400k bins → Mann-Whitney P≈0 for anything) |
| "a cluster expresses an LR pair" read as "cells are signaling" | mRNA co-expression ≠ pathway activation |
| cell-type proportions (sum to 1) treated as independent counts | chi-square/Fisher give spurious significance |

**Discipline**: make "who is my N" explicit — in the design matrix, the legend, and the methods. Any inferential statistic on single-cell data (DE, correlation, differential abundance, perturbation scores) uses the donor as the unit. n≤3 per group → exploratory. For composition use Milo / scCODA / propeller. Shared covariates (age, GA, batch, depth) go into the model before a co-variation is interpreted.

## 4. Report the Path, Not Just the Destination

An analysis has countless branches (resolution, reference, thresholds, annotation method, batch method, pseudobulk vs per-cell). Reporting only the one that worked is hidden p-hacking; LLMs make it worse by emitting shortest-path-to-result code.

- Run a **sensitivity analysis** on every key parameter (±1 step — does the conclusion change?). Reversal = selective-reporting risk.
- Method choice rests on **objective criteria independent of the conclusion** (stability, scSHC, bootstrap, simulated ground truth), never "it gave me the cluster I wanted".
- Report **total attempts**, not just the one that worked.
- Declare the **multiple-testing family** before testing.
- Single-cell work is mostly exploratory — ban "prove / cause".
- **LLM output is a draft**: audit before use.

## 5. Chain Failure & Circuit-Breaking

Bioinformatics is a chain: one upstream change invalidates everything downstream; dependency stacks have interlocked versions; LLM training data is a time snapshot.

- **Recompute on chain failure**: any upstream change (re-integration, re-annotation, re-QC, new mask, new aggregation) → recompute everything from that step; never reuse old h5ad / DE tables / figures.
- **Circuit-breaker**: the same step failing ≥3 times → stop, read the full traceback, build a minimal repro. Don't gamble on retries.
- **Lock method versions** once a stack works (`pip freeze`, `conda env export`, `sessionInfo()`); check versions live (PyPI / CRAN / GitHub) rather than from memory.
- **Predefine downgrade paths** (GPU→CPU, method A→B).
- **No silent retry**: a crash mid-way (OOM, kernel death, timeout) is reported with its traceback; the researcher decides whether to retry.
- **Stale coordinates**: a notebook cell that references an object changed by a later cell must be re-run on the dependency chain, not guessed.

## 6. Design Upfront — Analysis Cannot Rescue a Design Flaw

When batch is confounded with condition, no algorithm separates signal from noise; a mismatched reference biases annotation and deconvolution; without replicates, dispersion is unestimable.

| Precheck | If unmet |
|---|---|
| Are batch and condition **separable**? | Not separable → no cross-condition comparison |
| Is the reference **same tissue / state / resolution**? | Mismatched → annotate only to broad lineage |
| **≥3 biological replicates per condition**? | Fewer → exploratory, no conclusions |
| Does the dependency stack **import and run on minimal data**? | Fails → fix the environment / switch method now |

## 7. Step-Gate Sanity Checks

A long pipeline silently accumulates errors; by the time the end looks wrong, the failing step is buried upstream. After each key step, pass a sanity check **before** proceeding.

| Step | Sanity check | Red flag (stop) |
|---|---|---|
| After QC | mt% per sample, doublet rate, cells per sample | one sample loses >50% of cells; doublet >30% |
| After clustering | known marker expression per cluster | marker everywhere or nowhere; one cluster mixes lineages |
| After DEG | housekeeping genes not on top; logFC magnitude; up/down balance | ACTB "significant"; all genes up; many abs(logFC) > 10 |
| After enrichment | gene-set overlap is not the whole list; no anti-biological term on top | the same 200 genes in every pathway |
| After CCC | ligand in sender, receptor in receiver; not single-method | both on the same side; score driven by one rare pair |
| After trajectory | root expresses a known root marker; direction agrees with biology or velocity | unjustified root; pseudotime contradicts known order |
| After **spatial region definition** | overlay the mask on native coordinates + ssDNA/H&E/DAPI | the mask does not cover the intended anatomy |
| After **any join / filter / intersection** | sample set equals the expected set | donors silently dropped |

This check is per-step, not only at the end. The batch-level gate (review with the researcher between batches) is `SKILL.md` §节奏与台账.

## 8. Hypothesis Ledger + Provenance + Conclusion Grading

Running a pipeline without explicit hypotheses produces data dredging — every significant result gets framed post-hoc as intended. Without provenance, results are irreproducible.

### 8a. Hypothesis Ledger

Before analysis, write an ordered list of falsifiable hypotheses:

```
H1: [main biological hypothesis]
    confidence: high | med | low        (calibrated to the strength of the basis, not desirability)
    basis: [prior literature / pilot data / biological reasoning]
    falsification criterion: [what result would refute it]
    status: pending → supported | refuted | inconclusive
```

Conclusions not in the ledger are **post-hoc / exploratory** and must be labeled so; unexpected findings enter the ledger with `basis: post-hoc, exploratory`.

### 8b. Provenance Contract

Every run records, in the project `analysis_log.md` (or a per-checkpoint params file): random seed; key parameters per step **and why**; data version (file hash or checkpoint name); tool versions (`compat.yaml`, `pip freeze`, `sessionInfo()`); **total attempts**; postcheck result. The checkpoint h5ad stores **data state**; the log stores **decision state**. Both are needed.

### 8c. Conclusion Grading + Source Labeling

Every conclusion in a report gets a grade and a source label:

| Grade | Criterion | Wording allowed | Label |
|---|---|---|---|
| **Verified** | data + literature grounding + passes §7 + survived a disconfirming check | "we show / demonstrates" | `[实测+文献]` |
| **Data-supported, literature gap** | data support + passes §7, no prior literature to contextualize | "we observe / suggests" | `[实测]` |
| **Speculative** | plausible biology, data insufficient or no orthogonal validation | "may / hypothesized / warrants further study" | `[推断]` |
| **Literature-only** | from the literature, not measured here (background/comparison) | "has been reported / prior work shows" | `[文献]` |

A conclusion without a grade is not reportable. Each disconfirming step is searched for actively (counter-evidence in the literature, reverse-direction signals in the data) and answered, or the conclusion is downgraded.

## Using the Principles

After each step, ask: did I verify a precondition? When I changed how data is used, did I check semantics? Who is my N? Am I reporting the path? After an upstream change, did I recompute? Did I pass the step-gate? Is this conclusion in the ledger, and what grade does it earn? If any answer is "no", do not proceed.

## Negative Reference: Real Failures Matching These Principles

- **Spatial region misidentified** (the "valve" zoom was atrial-wall surface; results retracted three times) → violates 1 (no ground-truth check) and 7 (no anatomy gate).
- **Per-cell Wilcoxon reports thousands of DEG** (fieldwide) → violates 3.
- **Displayed metric ≠ tested metric** (heatmap of target-gene means, test on AUCell activity) → violates 2.
- **Annotation switch flips the dominant cell type 60.6% → 66.0%** → violates 1 and 4.
- **DE on a corrected embedding** → violates 2.
- **LLM fabricates an Ensembl ID / GEO accession** → violates 1.
- **CellChat single-tool conclusion taken as truth** → violates 1 (confidence ≠ evidence).
