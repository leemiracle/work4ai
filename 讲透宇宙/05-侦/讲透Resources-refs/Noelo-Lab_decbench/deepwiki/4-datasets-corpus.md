<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 4 Datasets & Corpus · fetched 2026-11-16 -->

# Datasets & Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/pipeline/compile.py](decbench/pipeline/compile.py)
- [decbench/rendering/content/datasets.toml](decbench/rendering/content/datasets.toml)
- [decbench/scoring/datasets.py](decbench/scoring/datasets.py)
- [decbench/scoring/subset.py](decbench/scoring/subset.py)
- [tests/test_corpus_arch.py](tests/test_corpus_arch.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the evaluated projects, corpus structure, compilation configurations, dataset presets, subsetting mechanisms, and publishing layouts within DecBench. DecBench evaluates binary decompilers across a diverse corpus of compiled projects spanning multiple optimization levels, architectures, and language styles. 

For deep technical details, configuration schemas, and operational scripts, refer to the respective child pages:
- [Project Recipes](#4.1)
- [Presets, Subsets & Sample-Set](#4.2)
- [Dataset Publishing](#4.3)

---

## 4.1 Project Recipes
The corpus comprises diverse open-source projects, custom test harnesses, and isolated malware targets defined through declarative TOML configurations. These project recipes specify remote retrieval sources (local paths, Git repositories, or tarballs), build dependencies, pre-download patches, custom make commands, and compiler flags. Special safety controls govern the compilation of malware targets, requiring containerized execution environments to prevent host contamination.

Corpora include standard utility libraries, compression tools (`sailr`), bare-metal embedded targets (`cps`), C++ applications (`cpp`), and security-sensitive malware samples. Each recipe dictates how raw source code is fetched, patched, and compiled under varying compiler toolchains and target architectures.

```mermaid
graph TD
    sub5["TOML Configuration"] -->|"Projects Directory"| sub6["download_source"]
    sub6 -->|"Source Tar/Git/Local"| sub7["compile_project"]
    sub7 -->|"GCC / Clang Wrapper"| sub8["Binary Artifacts (.elf / .pe)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Natural language project recipes mapping to execution code entities in `decbench/pipeline/compile.py`.*

Sources: [decbench/pipeline/compile.py:39-194](), [tests/test_corpus_arch.py:32-110]()

For details, see [Project Recipes](#4.1).

---

## 4.2 Presets, Subsets & Sample-Set
To make scoreboard evaluation manageable and meaningful, DecBench organizes function evaluation data into curated dataset presets. Rather than exposing raw parameter matrices, the reporting interface offers five primary views: `unoptimized` ($O0$), `optimized` ($O2$-noinline), `inlined` (plain $O2$), `large` (upper-tail size distribution), and `sample-set` (~250 frozen representative targets).

Membership is computed programmatically by tagging `FunctionRecord` entities through `assign_datasets` [decbench/scoring/datasets.py:3-5] and filtering via size distribution percentiles or standard deviation thresholds (`compute_large_subset`) [decbench/scoring/subset.py:122-165]. The sample-set provides a seeded random slice designed for rapid iteration and lightweight developer testing.

```mermaid
graph TD
    sub9["Dataset Preset Views"] -->|"assign_datasets"| sub10["FunctionRecord Tags"]
    sub10 -->|"size_distribution"| sub11["compute_large_subset"]
    sub11 -->|"SubsetManifest"| sub12["filter_function_data"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: User-facing preset selections mapped to core scoring and subsetting functions in `decbench/scoring/datasets.py` and `decbench/scoring/subset.py`.*

Sources: [decbench/rendering/content/datasets.toml:21-50](), [decbench/scoring/datasets.py:1-86](), [decbench/scoring/subset.py:55-165]()

For details, see [Presets, Subsets & Sample-Set](#4.2).

---

## 4.3 Dataset Publishing
Once binaries are compiled, decompiled, and scored, the resulting datasets and control flow graph (CFG) artifacts are structured for publication. The `publish/` directory layout organizes aggregated function data, metrics, and metadata schemas consumed by the static scoreboard frontend.

Pruning scripts clean redundant intermediate files, export CFG representations for structural distance calculation, and generate frozen snapshots that power the historical scoreboard archive.

Sources: [decbench/scoring/subset.py:108-119]()

For details, see [Dataset Publishing](#4.3).

---

