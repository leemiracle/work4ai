<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [decbench/cli.py](decbench/cli.py)
- [decbench/publish/layout.py](decbench/publish/layout.py)
- [decbench/rendering/content/about.md](decbench/rendering/content/about.md)
- [decbench/rendering/html.py](decbench/rendering/html.py)
- [docs/benchmarking.md](docs/benchmarking.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_evalkit.py](tests/test_evalkit.py)
- [tests/test_site.py](tests/test_site.py)

</details>



DecBench is an experimental, living benchmark designed to evaluate binary decompilers and modern large language model (LLM) coding agents on the task of recovering exact source code `[README.md:1-12]`. Traditional decompilation benchmarks often rely on subjective readability metrics or macro-level test passing `[decbench/rendering/content/about.md:13-19]`. In contrast, DecBench defines objective metrics and corpora that measure exactness across three foundational axes: structural control-flow correctness, type recovery, and precise recompilability `[README.md:10-13]`.

## High-Level Architecture

The DecBench execution model follows a deterministic three-stage pipeline (compilation, decompilation, evaluation), followed by aggregation and reporting `[README.md:37-46]`. 

```mermaid
graph TD
    ProjectTOML["projects/*.toml"] -->|"scripts/compile_all.py"| CompiledDir["compiled/ Binaries & .i"]
    CompiledDir -->|"decbench.pipeline.executor:PipelineExecutor"| DecompiledOut["decompiled/ .c"]
    DecompiledOut -->|"decbench.evaluation"| ScoreboardTOML["results/scoreboard.toml"]
```

1. **Compilation Stage**: Projects defined via TOML configuration files under `projects/` are compiled using target toolchains across multiple optimization presets (`O0`, `O2`, `O2-noinline`) to produce binaries alongside preprocessed `.i` translation units `[docs/benchmarking.md:112-124]`.
2. **Decompilation Stage**: Native decompiler adapters (`decbench/decompilers/raw/`) or LLM agent harnesses process the compiled binaries to recover source code `[docs/benchmarking.md:19-21]`.
3. **Evaluation Stage**: The pipeline computes structural Graph Edit Distance (GED) via `rust-joern`, type correctness against DWARF debug information, and recompilation bytematch `[README.md:27-31]`.
4. **Publishing & Reporting**: Results are serialized into `scoreboard.toml` and `function_results.json`, driving both the command-line output and the static scoring web application `[README.md:113-118]`.

Sources: `[README.md:37-46]`, `[decbench/cli.py:94-143]`, `[docs/benchmarking.md:112-124]`

---

## Getting Started & CLI

DecBench provides a unified command-line entrypoint (`decbench`) defined in `pyproject.toml` [pyproject.toml:60-61]. Installation relies on an editable pip install along with building the native `rust-joern` library required for CFG extraction `[README.md:51-54]`.

For complete installation instructions, environment prerequisites, Docker container requirements, and detailed usage of commands (`run`, `evaluate-tree`, `report`, `improvements`), see child page [Getting Started & CLI](#1.1).

Sources: `[README.md:37-71]`, `[pyproject.toml:51-62]`

---

## Repository Map & Developer Docs

The DecBench codebase is structured to separate pipeline execution, decompiler integration, metric calculation, and frontend site generation `[pyproject.toml:70-75]`. Key directories include `decbench/` for core logic, `scripts/` for robust benchmark drivers, `projects/` for build recipes, and `site/` for the published scoreboard application `[README.md:93-132]`.

```mermaid
graph TD
    CorePkg["decbench/"] --> PipelineExecutor["decbench/pipeline/"]
    CorePkg --> Decompilers["decbench/decompilers/"]
    CorePkg --> Scoring["decbench/scoring/"]
    Drivers["scripts/"] --> CompileScript["scripts/compile_all.py"]
    Drivers --> RunBenchmark["scripts/run_benchmark.py"]
    Docs["docs/ & AGENTS.md"] --> ContributorGuides["Developer & Contributor Guides"]
```

For a comprehensive tour of the directory layout and contributor documentation (`docs/`, `AGENTS.md`, `CLAUDE.md`), see child page [Repository Map & Developer Docs](#1.2).

Sources: `[README.md:93-132]`, `[pyproject.toml:67-75]`

---

## Core Evaluation Metrics

DecBench evaluates decompilers using three orthogonal axes and a combined **Union** score `[README.md:23-35]`:

```mermaid
graph TD
    SourceCode["Source Code"] -->|rust_joern.parse_source| StructuralScore["Structural Correctness GED"]
    DWARFInfo["DWARF Debug Data"] -->|pyelftools analysis| TypeScore["Type Correctness"]
    Toolchain["Original Toolchain"] -->|Compilability Fixup & Diff| ByteScore["Recompilation Bytematch"]
    StructuralScore --> UnionScore["Union Score"]
    TypeScore --> UnionScore
    ByteScore --> UnionScore
```

- **Structural Correctness (GED)**: Measures control flow graph (CFG) recovery using Graph Edit Distance via `rust-joern` and `cfgutils` [README.md:27-29].
- **Type Correctness**: Compares recovered variable and argument types against DWARF debug information embedded in the binary [README.md:30].
- **Recompilation Bytematch**: Recompiles decompiled outputs using the original toolchain after a fixup pass, comparing assembly via normalized Jaccard similarity `[README.md:31]`.
- **Union Score**: Tracks the percentage of functions where a decompiler achieves a perfect match on *at least one* of the three metrics `[README.md:33]`.

Sources: `[README.md:23-35]`, `[docs/benchmarking.md:85-111]`

---

