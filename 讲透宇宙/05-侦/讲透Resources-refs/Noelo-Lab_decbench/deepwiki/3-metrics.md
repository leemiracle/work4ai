<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 3 Metrics · fetched 2026-11-16 -->

# Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/metrics.md](docs/metrics.md)
- [tests/test_metrics.py](tests/test_metrics.py)

</details>



DecBench evaluates decompiled output against original source code and binaries using three primary scoring axes—structural correctness, type correctness, and recompilation bytematch—alongside an integrated Union score [docs/metrics.md:3-7](). These metrics are implemented in `decbench/metrics/` and registered centrally via `decbench/metrics/registry.py` [tests/test_metrics.py:5-6](). 

Fairness rules are load-bearing: shared denominators, normalization passes, and cache invalidation policies ensure reliable, repeatable comparisons across diverse decompiler outputs. If scoring logic changes, the corresponding metric's `cache_version` must be incremented [docs/metrics.md:3-7]().

### Metric Evaluation Architecture
The following diagram maps high-level evaluation concepts to their concrete code implementations in the repository.

Title: Metrics Pipeline Mapping to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Structural Correctness"]
        B["Type Correctness"]
        C["Recompilation Bytematch"]
    end
    subgraph "Code Entity Space"
        D["decbench/metrics/ged.py : GEDMetric"]
        E["decbench/metrics/type_match.py : TypeMatchMetric"]
        F["decbench/metrics/recompile.py : RecompileMetric"]
        G["decbench/metrics/registry.py : MetricRegistry"]
    end
    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
```
Sources: [docs/metrics.md:3-9](), [tests/test_metrics.py:5-10]()

---

## 3.1 Structural Correctness (GED)

Structural correctness measures Control Flow Graph (CFG) equivalence between the original source and the decompiled code using Graph Edit Distance (GED). Implemented in `decbench/metrics/ged.py`, this metric parses CFGs, normalizes syntax, handles degenerate graphs, and applies exact isomorphism checks or SciPy-backed linear assignment solvers for VJ-GED approximation [docs/metrics.md:9-18]().

For deep technical details on Joern parsing, macro expansion, degenerate CFG pruning, and isomorphism handling, see [Structural Correctness (GED)](#3.1).

Sources: [docs/metrics.md:9-37](), [tests/test_metrics.py:62-100]()

---

## 3.2 Type Correctness

Type correctness compares decompiled variable types against DWARF debugging information extracted from the original binary via `pyelftools`. Implemented in `decbench/metrics/type_match.py`, this subsystem resolves ABI positions, stack offsets, and instruction addresses across various optimization levels.

For details on variable feature extraction, evidence modules, and DWARF policies, see [Type Correctness](#3.2).

Sources: [docs/metrics.md:111-116]()

---

## 3.3 Recompilation Bytematch

Recompilation bytematch tests whether decompiled C code can be successfully compiled back into functional machine code that matches or closely resembles the original binary. Implemented in toolchain invocation wrappers and assembly normalization routines, this axis handles compilation fixups, toolchain re-invocation, and assembly diffing.

For details on toolchain passes, assembly normalization, and ARM/Thumb handling, see [Recompilation Bytematch](#3.3).

Sources: [docs/metrics.md:3-7]()

---

## The Union Score and Execution Flow

To aggregate performance across axes, DecBench combines individual metrics into unified scores managed by execution pipelines (`pipeline/executor.py`) and model definitions (`decbench/models/metrics.py`). 

Title: Metric Execution and Scoring Flow
```mermaid
graph TD
    subgraph "Execution Pipeline"
        H["pipeline/executor.py"] --> I["decbench/metrics/base.py : Metric"]
    end
    subgraph "Metric Submodules"
        I --> J["decbench/metrics/ged.py"]
        I --> K["decbench/metrics/type_match.py"]
        I --> L["decbench/metrics/recompile.py"]
    end
    subgraph "Data Models"
        J --> M["decbench/models/metrics.py : MetricValue"]
        K --> M
        L --> M
    end
```
Sources: [tests/test_metrics.py:5-9](), [docs/metrics.md:40-44]()

---

