<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [decbench/metrics/ged.py](decbench/metrics/ged.py)
- [decbench/metrics/vj_ged.py](decbench/metrics/vj_ged.py)
- [decbench/rendering/content/about.md](decbench/rendering/content/about.md)
- [decbench/utils/cfg.py](decbench/utils/cfg.py)
- [docs/metrics.md](docs/metrics.md)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_historical_ged_iso.py](scripts/audit_historical_ged_iso.py)
- [site/data/aggregates.json](site/data/aggregates.json)
- [site/data/samples.json](site/data/samples.json)
- [tests/test_cfg_sanitize.py](tests/test_cfg_sanitize.py)
- [tests/test_evalkit.py](tests/test_evalkit.py)

</details>



## Purpose and Scope

This page provides exact technical definitions for DecBench-specific concepts, metrics, data structures, pipeline stages, and operational constructs. Each entry maps natural language descriptions to their underlying implementation classes, modules, and functions within the codebase.

---

## 1. Core Metrics and Scoring

### GED (Graph Edit Distance)
Measures control-flow graph (CFG) structural correctness by computing the minimum cost of node and edge insertions, deletions, and substitutions required to transform a decompiled CFG into the source CFG. Implemented by `GEDMetric` in `[decbench/metrics/ged.py:137-157]()`. Isomorphic graphs evaluate to a distance of `0` (`[decbench/metrics/ged.py:108-125]()`), while non-isomorphic graphs utilize `VJ-GED` or structural lower bounds (`[docs/metrics.md:11-36]()`).

Sources: `[decbench/metrics/ged.py:108-157](), [docs/metrics.md:11-36]()`

### VJ-GED
An accelerated implementation of the Graph Edit Distance assignment model. Instead of cfgutils' pure-Python Munkres implementation, DecBench constructs an explicit cost matrix combining node degree differentials, role checks, and penalty assignments, then solves the linear assignment problem using SciPy's compiled `linear_sum_assignment` (`[decbench/metrics/vj_ged.py:18-58]()`).

```mermaid
graph TD
    subcode["Natural Language Space"]
    nl1["Accelerated Graph Edit Distance"] --> code1["vj_ged(source_cfg, decompiled_cfg)"]
    
    subgraph "Code Entity Space"
    code1 --> code2["linear_sum_assignment(cost_matrix)"]
    code2 --> code3["decbench/metrics/vj_ged.py:18-59"]
    end
```
Sources: `[decbench/metrics/vj_ged.py:18-58]()`

### Type Correctness
Evaluates a decompiler's ability to recover variable types, function parameters, and local variable signatures by matching decompiled variable declarations against DWARF debug information (`[docs/metrics.md:111-116]()`). Handled via `[decbench/metrics/type_match.py]()`.

Sources: `[docs/metrics.md:111-116]()`

### Recompilation Bytematch
Evaluates whether decompiled code can be recompiled successfully using the original toolchain (compiler, architecture, optimization flags) after a compilability fixup pass, followed by assembly normalization and Jaccard similarity diffing (`[README.md:27-31]()`).

Sources: `[README.md:27-31]()`

### Union Score
A macro-level score tracking the percentage of functions where a decompiler achieves a perfect match on *at least one* of the three primary metrics (structural correctness, type correctness, or recompilation bytematch) (`[README.md:33-35]()`).

Sources: `[README.md:33-35]()`

---

## 2. Pipeline, Sanitization, and Provenance

### Compilability Fixup & Sanitization
A series of deterministic text-transformation passes applied to raw decompiler output prior to Joern parsing or recompilation. Sanitization resolves non-standard C constructs that break parsers, such as aggregate return types, register annotations (`@ rax`), `__int128` types, GNU computed gotos (`[decbench/utils/cfg.py:93-120]()`), constant-true loop heads (`[decbench/utils/cfg.py:123-146]()`), and unescaped control bytes inside string literals (`[decbench/utils/cfg.py:60-90]()`).

```mermaid
graph TD
    subcode["Natural Language Space"]
    nl1["Decompiler C Sanitization"] --> code1["sanitize_decompiled_c(text)"]
    
    subgraph "Code Entity Space"
    code1 --> code2["rewrite_computed_gotos()"]
    code1 --> code3["canonicalize_infinite_loops()"]
    code1 --> code4["escape_literal_control_bytes()"]
    code4 --> code5["[decbench/utils/cfg.py:60-165]()"]
    end
```
Sources: `[decbench/utils/cfg.py:60-165](), [tests/test_cfg_sanitize.py:73-94]()`

### Provenance
The tracking of source translation unit (TU) ownership for target functions. Source-side CFG matching uses DWARF `low_pc` and `DW_AT_decl_file` attributes to map binaries back to their exact preprocessed `.i` or `.ii` translation unit rather than falling back to name-collisions across TUs (`[docs/metrics.md:87-96]()`).

Sources: `[docs/metrics.md:87-96]()`

### Checkpoints
The persistent per-project execution state maintained by benchmark runners (`[scripts/run_benchmark.py]()`). Checkpoints ensure that long-running evaluation campaigns can safely resume after interruptions or crashes without recalculating completed functions or binaries (`[README.md:95-111]()`).

Sources: `[README.md:95-111]()`

---

## 3. Datasets and External Evaluation

### Presets
Named configuration groupings defining optimization levels, target subsets, and inclusion filters. Standard presets include `unoptimized` (O0), `optimized` (O2 without inlining), `inlined` (plain O2), `large` (upper size tail), and `sample-set` (`[site/data/aggregates.json:1]()`).

Sources: `[site/data/aggregates.json:1]()`

### Sample-Set
A frozen collection of 250 functions across diverse projects and optimization tiers designed for rapid local testing and external decompiler submissions (`[README.md:73-91](), [site/data/samples.json:1]()`).

Sources: `[README.md:73-91](), [site/data/samples.json:1]()`

### Eval Kit
A packaging, distribution, and ingestion architecture enabling closed-source or external decompilers to participate in DecBench without sharing proprietary source code or toolchain environments (`[tests/test_evalkit.py:1-12]()`).

```mermaid
graph TD
    subgraph "External Evaluation Flow"
    A[export_kit] --> B[functions.json Manifest]
    B --> C[Contributor package.py]
    C --> D[results.zip Submission]
    D --> E[ingest_submission]
    end
    
    subgraph "Code Entity Space"
    A --> F["[decbench/evalkit/export.py]()"]
    E --> G["[decbench/evalkit/ingest.py]()"]
    end
```
Sources: `[tests/test_evalkit.py:1-12]()`

### Pipeline Health
Metrics and telemetry reflecting the parse success and error distributions of intermediate artifacts (such as Joern translation unit parsing rates and degenerate CFG exclusion counts) published on the site data page (`[docs/metrics.md:91-96]()`).

Sources: `[docs/metrics.md:91-96]()`