# Page: Overview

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

# Page: Getting Started & CLI

# Getting Started & CLI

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



## Purpose and Scope

This section covers the foundational setup, environment prerequisites, installation procedures, and command-line interface (CLI) usage for DecBench. It details how the python package is structured, how native and containerized dependencies (such as Rust Joern and Docker) are integrated, and how the `decbench` console entrypoint dispatches commands like `run`, `evaluate-tree`, and `improvements` through the core execution pipeline.

Sources: [README.md:37-71](), [pyproject.toml:28-61](), [decbench/cli.py:1-20]()

---

## Environment & Docker Prerequisites

DecBench requires a POSIX-compliant environment (Linux/macOS) with specific toolchain components to compile binaries, extract control-flow graphs, and manage isolated decompiler backends.

### System & Python Requirements
- **Python**: Version `>=3.10` is required [pyproject.toml:11](). Standard virtual environments (such as venv or virtualenv) are recommended [docs/benchmarking.md:11]().
- **Graphviz**: System development headers (`libgraphviz-dev`) must be present to build `pygraphviz` [docs/benchmarking.md:18]().
- **Rust Toolchain**: Rust 1.90+ is required to build **Rust Joern**, which provides the CFG extraction front-end used by the Graph Edit Distance (GED) metric [docs/benchmarking.md:85-91]().

### Docker Prerequisites
Docker is used to isolate traditional decompiler backends that rely on specific toolchains or legacy runtimes (such as RetDec, Reko, r2dec, and Glaurung) as well as the cross-compilation environment (`decbench-compile`) [docs/benchmarking.md:16-17](). Docker daemon access must be available to the executing user without interactive `sudo` prompts [docs/benchmarking.md:16]().

Sources: [pyproject.toml:11](), [docs/benchmarking.md:9-18]()

---

## Installation via `pyproject.toml`

DecBench is packaged using setuptools and defined in `pyproject.toml` [pyproject.toml:1-3](). The package exposes dependencies, optional developer tooling, and the console script entrypoint `decbench` [pyproject.toml:28-61]().

```bash
# Clone and install the editable package with dev dependencies
pip install -e ".[dev]"

# Build and install Rust Joern for GED CFG parsing
git clone https://github.com/Noelo-Lab/rust-joern
cd rust-rust-joern && cargo build --release
pip install -e .
```

The core dependencies include network analysis libraries (`networkx`), ELF/PE parsers (`pyelftools`, `lief`), AST parsing utilities (`tree-sitter`), graph comparison packages (`cfgutils`), and Click for command-line parsing [pyproject.toml:28-49]().

Sources: [README.md:51-54](), [pyproject.toml:28-61]()

---

## The `decbench` Console Entrypoint & CLI Architecture

The console script entrypoint is mapped in `pyproject.toml` to `decbench.cli:main` [pyproject.toml:60-61](). The CLI is structured around a Click root group (`main`) that routes subcommands to respective pipeline handlers [decbench/cli.py:16-20]().

```mermaid
graph TD
    A["UserCommand"] -->|invokes| B[decbench.cli:main]
    B -->|dispatches| C["decbench.cli:run"]
    B -->|dispatches| D["decbench.cli:evaluate_tree"]
    C -->|initializes| E[decbench.pipeline.executor:PipelineConfig]
    E -->|instantiates| F[decbench.pipeline.executor:PipelineExecutor]
    F -->|orchestrates| G["Compilation, Decompilation & Evaluation Stages"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```
*Diagram 1: CLI dispatch architecture mapping user commands to pipeline execution entities.*

Sources: [pyproject.toml:60-61](), [decbench/cli.py:16-143](), [decbench/pipeline/executor.py]()

---

## Core CLI Commands

The `decbench` command-line utility provides access to benchmarking pipelines, evaluation tools, reporting utilities, and analysis commands.

### 1. The `run` Command
The `run` command executes the full three-stage pipeline (compile, decompile, evaluate) on specified project TOML files [decbench/cli.py:94-141]().

```bash
decbench run projects/sailr/coreutils.toml -d angr -d ghidra -m ged -m type_match -m byte_match --workers 4
```

Key options for `decbench run`:
- `-o`, `--output`: Specifies the target output directory (default: `results`) [decbench/cli.py:28-30]().
- `-O`, `--opt-level`: Selects optimization levels (`O0`, `O2`, `O2-noinline`) [decbench/cli.py:33-40]().
- `-d`, `--decompiler`: Restricts execution to specific registered decompilers [decbench/cli.py:41-46]().
- `-m`, `--metric`: Restricts scoring to specific metrics (`ged`, `type_match`, `byte_match`) [decbench/cli.py:47-52]().
- `-j`, `--workers`: Controls the level of process parallelism [decbench/cli.py:53-59]().
- `--skip-compile`, `--skip-decompile`, `--skip-evaluate`: Bypass individual pipeline stages [decbench/cli.py:60-74]().

### 2. The `evaluate-tree` Command
Evaluates a pre-compiled and materialized dataset tree without triggering new compilation or decompilation phases [decbench/cli.py:165-194]().

```bash
decbench-data materialize results/sailr_full materialized_tree/
decbench evaluate-tree materialized_tree/ -m ged -m byte_match
```

### 3. The `report` and `improvements` Utilities
- **Report Generation**: Aggregates scoring data to produce standalone or multi-page HTML scoreboard sites [README.md:65-66]().
- **Improvements Analysis**: Queries output trees to identify functions where a baseline decompiler outperforms a target decompiler on a specific metric [README.md:135-142]().

```bash
# Find functions where angr structurally outperforms ghidra (GED, lower is better)
decbench improvements results/sailr_full -b angr -t ghidra -m ged
```

Sources: [README.md:56-71, 135-142](), [decbench/cli.py:23-141, 165-215]()

---

## Pipeline Execution Data Flow

When `decbench run` is invoked, arguments are parsed into a `PipelineConfig` dataclass and passed to the `PipelineExecutor` [decbench/cli.py:129-143]().

```mermaid
graph TD
    A["ProjectTOML"] -->|parsed by| B[decbench.models.project:Project.from_toml]
    B -->|configures| C[decbench.pipeline.executor:PipelineConfig]
    C -->|passed to| D[decbench.pipeline.executor:PipelineExecutor]
    D -->|compiles via| E["Compilation Drivers"]
    E -->|produces binaries and .i files| F["Compiled Artifacts Store"]
    F -->|decompiled via| G["Decompiler Backends"]
    G -->|produces .c outputs| H["Decompiled Artifacts Store"]
    H -->|evaluated via| I[decbench.evaluation:Evaluate Orchestrator]
    I -->|writes scores to| J["Scoreboard & Results Store"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
    style J fill:none,stroke:none
```
*Diagram 2: Data flow from project definitions through execution stages to results storage.*

Sources: [decbench/cli.py:115-143](), [decbench/pipeline/executor.py](), [decbench/models/project.py]()

---

# Page: Repository Map & Developer Docs

# Repository Map & Developer Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/agents.md](docs/agents.md)
- [docs/site.md](docs/site.md)
- [site/distance/index.html](site/distance/index.html)

</details>



## Purpose & Scope
This page provides a comprehensive structural layout of the `decbench` repository, documenting top-level directories, core submodules, execution scripts, and contributor guidelines. It serves as a navigational map for developers and autonomous agents interacting with the codebase, mapping high-level system concepts directly to their underlying code entities.

Sources: [docs/agents.md:1-6]()

---

## Top-Level Directory Tour

The DecBench repository is organized into distinct subdirectories separating the core evaluation engine, corpus definitions, scalable run drivers, web rendering assets, and container configurations.

```
decbench/
  pipeline/         # compile -> decompile -> evaluate (executor.py / PipelineExecutor)
  metrics/          # ged.py, type_match.py, byte_match.py, fixup.py
  decompilers/      # raw angr/ghidra/ida/binja + dewolf, dockerized, LLM agents
  compilers/        # gcc plugin
  models/           # Pydantic data models (project.py, function_data.py, ...)
  scoring/          # aggregation, scoreboard, dataset presets, report extras
  rendering/        # the report + the deployable site (see docs/site.md)
    content/        #   ALL editable prose/config; html.py is skeleton-only
  utils/            # binfmt.py, cfg.py, source_extract.py
  cli.py            # Click-based CLI entry point
scripts/            # scalable run drivers + offline metric re-eval/rebuild
projects/           # benchmark corpus TOMLs: sailr/ cps/ malware/
site/               # the built Pages tree (committed; CI only deploys it)
docs/               # the detailed reference docs (index above)
```

### Core Subdirectory Breakdown

*   **`decbench/`**: The core Python package implementing the benchmark pipeline, metrics calculation, pluggable decompiler adapters, and static site generation tools [docs/agents.md:77-87]().
*   **`scripts/`**: Scalable batch execution drivers, benchmark controllers, and offline metric re-evaluation utilities [docs/agents.md:88]().
*   **`projects/`**: Benchmark corpus definitions containing TOML recipe files structured under `sailr/`, `cps/`, and `malware/` [docs/agents.md:89]().
*   **`site/`**: The built static GitHub Pages tree, committed directly for deployment pipelines [docs/agents.md:90]().
*   **`snapshots/`**: Archived dated scoreboards preserving historical evaluation points.
*   **`docker/`**: Container definitions and entry scripts for sandboxed decompiler backends and compilation environments.
*   **`tests/`**: Test suite containing unit tests, integration pipelines, and fixtures like `tests/example_project`.

Sources: [docs/agents.md:74-92](), [.gitignore:122-124]()

---

## Bridging Natural Language to Code: Core Architecture

The following diagram maps high-level system concepts and execution phases in DecBench directly to their implementing packages and class structures within the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Pipeline Execution"]
        B["Metric Evaluation"]
        C["Decompiler Integration"]
        D["Project Configuration"]
    end

    subgraph CodeEntity["Code Entity Space"]
        E["decbench/pipeline/executor.py"]
        F["decbench/metrics/ged.py"]
        G["decbench/decompilers/"]
        H["decbench/models/project.py"]
    end

    A -->|"drives PipelineExecutor"| E
    B -->|"implements GED / Type / Byte match"| F
    C -->|"registers backends via plugin contract"| G
    D -->|"parses ProjectConfig & opt_gcc_flags()"| H
```

Sources: [docs/agents.md:77-87]()

---

## Rendering & Scoring Architecture

The rendering system converts raw metric aggregates and function results into deployed static content and interactive dashboards. 

```mermaid
graph TD
    subgraph SystemSpace["System Concepts"]
        X["Report & Site Rendering"]
        Y["Dataset Presets & Tagging"]
        Z["Cost Accounting"]
    end

    subgraph RenderingCode["Code Modules"]
        I["decbench/rendering/html.py"]
        J["decbench/rendering/aggregate.py"]
        K["decbench/scoring/datasets.py"]
        L["decbench/scoring/cost.py"]
    end

    X -->|"assembles skeletons via build_page"| I
    X -->|"precomputes 10 combinations in build_site"| J
    Y -->|"assign_datasets & preset rules"| K
    Z -->|"collects token facts into FunctionData.cost_info"| L
```

Sources: [docs/site.md:9-33](), [docs/site.md:62-69](), [docs/site.md:96-103]()

---

## Contributor Guides & Agent Instructions

DecBench maintains strict protocols for contributors and AI coding assistants via `AGENTS.md`, `CLAUDE.md`, and comprehensive documentation under `docs/`.

### Mandatory Review & Policies
*   **Human Review**: AI agents may research and draft code, but **must** consult human contributors and obtain explicit approval before finalizing or submitting any contribution or comment [docs/agents.md:7-18]().
*   **Execution Isolation**: Multiprocessing tasks must use `spawn` or `forkserver` rather than `fork` to prevent deadlocks with internal threads (e.g., in angr) [docs/agents.md:115-117]().
*   **Malware Guardrails**: Malware targets are compile-only and container-isolated; they are never executed on bare hosts [docs/agents.md:123-125]().

### Documentation Index
Refer to the dedicated reference manuals prior to modifying specific system components:

| Documentation File | Scope / Read Before Touching |
| --- | --- |
| `docs/benchmarking.md` | Scalable run drivers, environment knobs, decompiler versions, and overlay-to-finalize workflows [docs/agents.md:32]() |
| `docs/metrics.md` | GED, `type_match`, and `byte_match` metric internals, fairness passes, and caching [docs/agents.md:33]() |
| `docs/decompilers.md` | Adding/debugging backends, plugin contracts, LLM agents, and external submissions (eval kit) [docs/agents.md:34]() |
| `docs/site.md` | Rendering architecture, data schema, content configuration, and build/deploy flows [docs/agents.md:35]() |
| `docs/dataset-publishing.md` | Publishing to and consuming from the HuggingFace dataset repository [docs/agents.md:36]() |

Sources: [docs/agents.md:7-37](), [docs/agents.md:115-125]()

---

# Page: Benchmark Pipeline

# Benchmark Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/evalkit/resolve.py](decbench/evalkit/resolve.py)
- [decbench/metrics/type_match.py](decbench/metrics/type_match.py)
- [decbench/pipeline/executor.py](decbench/pipeline/executor.py)
- [decbench/utils/dwarf_policy.py](decbench/utils/dwarf_policy.py)
- [decbench/utils/langs.py](decbench/utils/langs.py)
- [docs/benchmarking.md](docs/benchmarking.md)
- [scripts/cps_compile_smoke.py](scripts/cps_compile_smoke.py)
- [scripts/run_benchmark.py](scripts/run_benchmark.py)
- [scripts/run_small.py](scripts/run_small.py)
- [tests/test_cpp_support.py](tests/test_cpp_support.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the DecBench benchmarking pipeline. DecBench evaluates binary decompilers and LLM coding agents across a corpus of compiled software projects by executing a three-stage workflow: **Compilation**, **Decompilation**, and **Evaluation**. Orchestration and crash-resilient checkpointing are managed by `PipelineExecutor` [decbench/pipeline/executor.py:117-192]() and resilient scripts like `scripts/run_benchmark.py` [scripts/run_benchmark.py:1-16](). 

This is a parent page. Detailed technical specifications for each stage are covered in the respective child pages:
- [Compilation Stage](#2.1)
- [Decompilation Stage](#2.2)
- [Evaluation Stage & Results Store](#2.3)

---

## Pipeline Architecture

The end-to-end benchmark process transforms high-level project recipes into quantified scoring metrics. The architecture bridges conceptual project specifications to concrete execution modules.

```mermaid
graph TD
    ProjectTOML["Project TOML Recipe"] --> CompileStage["Compilation Stage compile_projects() decbench/pipeline/compile.py"]
    CompileStage --> Binaries["Compiled Binaries & .i/.ii Artifacts"]
    Binaries --> DecompileStage["Decompilation Stage decompile_projects() decbench/pipeline/decompile.py"]
    DecompileStage --> DecompResults["DecompilationResult Objects"]
    Binaries --> EvalStage["Evaluation Stage evaluate_projects() decbench/pipeline/evaluate.py"]
    DecompResults --> EvalStage
    EvalStage --> Scoreboard["Scoreboard & Results Store decbench/results_store/__init__.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level pipeline stage progression from project definitions to scoreboard generation.*

Sources: [decbench/pipeline/executor.py:11-15](), [decbench/pipeline/executor.py:117-192]()

---

## Orchestration and Checkpointing Model

The benchmark pipeline can be executed programmatically via `PipelineExecutor` [decbench/pipeline/executor.py:117-192]() or through resilient CLI drivers such as `scripts/run_benchmark.py` [scripts/run_benchmark.py:1-16](). 

To survive multi-hour runs over hundreds of binaries, the pipeline uses project-level serialization. Checkpoints are persisted to `<out>/checkpoints/<project>.pkl` after completing individual project workloads, ensuring runs can resume safely after interruption.

```mermaid
graph TD
    Main["MainProcess scripts/run_benchmark.py"] --> Init["PipelineConfig decbench/pipeline/executor.py"]
    Init --> Compile["PipelineExecutor._compile_projects()"]
    Compile --> CheckpointCheck{"Checkpoint Exists?"}
    CheckpointCheck -- Yes --> LoadPickle["Load <out>/checkpoints/<project>.pkl"]
    CheckpointCheck -- No --> RunStage["Run Decompile & Evaluate Stages"]
    RunStage --> SavePickle["Serialize to <out>/checkpoints/<project>.pkl"]
    LoadPickle --> Aggregator["aggregate_results() decbench/scoring/aggregator.py"]
    SavePickle --> Aggregator

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution control flow and checkpointing architecture managed by PipelineExecutor and runner scripts.*

Sources: [scripts/run_benchmark.py:2-10](), [decbench/pipeline/executor.py:41-101](), [decbench/pipeline/executor.py:117-192]()

---

## Stage-Specific Overview

### 2.1 Compilation Stage
The compilation stage reads project TOML recipes, resolves compiler wrappers, manages optimization presets (`-O0`, `-O2`, `-O2-noinline`), and extracts preprocessed source artifacts (`.i` / `.ii`) alongside DWARF debug symbols using containerized or host toolchains.
* For details, see [Compilation Stage](#2.1).

Sources: [docs/benchmarking.md:112-140](), [decbench/pipeline/executor.py:151-160]()

### 2.2 Decompilation Stage
The decompilation stage invokes native static analysis binaries (such as angr, Ghidra, IDA Pro, Binary Ninja) or containerized adapters, as well as LLM-based coding agents. It handles tool registration, resource limits, process isolation, and provenance tracking.
* For details, see [Decompilation Stage](#2.2).

Sources: [docs/benchmarking.md:22-64](), [decbench/pipeline/executor.py:13-13]()

### 2.3 Evaluation Stage & Results Store
The evaluation stage orchestrates binary format parsing, function matching against DWARF ground truth, metric computation (GED, type correctness, bytematch), and caches intermediate artifacts within the `results_store` framework.
* For details, see [Evaluation Stage & Results Store](#2.3).

Sources: [scripts/run_benchmark.py:2-7](), [decbench/pipeline/executor.py:14-14]()

---

# Page: Compilation Stage

# Compilation Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [decbench/compilers/gcc.py](decbench/compilers/gcc.py)
- [decbench/models/function_data.py](decbench/models/function_data.py)
- [decbench/pipeline/compile.py](decbench/pipeline/compile.py)
- [decbench/scoring/datasets.py](decbench/scoring/datasets.py)
- [decbench/scoring/function_data_builder.py](decbench/scoring/function_data_builder.py)
- [decbench/scoring/subset.py](decbench/scoring/subset.py)
- [decbench/utils/source_extract.py](decbench/utils/source_extract.py)
- [docker/compile.Dockerfile](docker/compile.Dockerfile)
- [projects/sailr/libacl.toml](projects/sailr/libacl.toml)
- [scripts/compile_all.py](scripts/compile_all.py)
- [tests/test_compile_all_driver.py](tests/test_compile_all_driver.py)
- [tests/test_corpus_arch.py](tests/test_corpus_arch.py)
- [tests/test_source_extract.py](tests/test_source_extract.py)

</details>



The compilation stage is the foundational phase of the DecBench pipeline. Its purpose is to transform source code from diverse projects (such as `sailr`, `cps`, `cpp`, and `malware`) into structured binaries, object files (`.o`), and preprocessed translation units (`.i`, `.ii`) across distinct optimization presets (`O0`, `O2`, and `O2-noinline`). This ensures that decompilers and LLM coding agents are evaluated against concrete, reproducible compiler outputs with intact DWARF debugging information.

---

## Project TOML Recipes and Source Extraction

Corpus projects are configured via declarative TOML recipes located in the `projects/` directory (e.g., `projects/sailr/libacl.toml`). These recipes define source remotes, package directories, build steps, labels, and compilation configuration [projects/sailr/libacl.toml:1-30]().

The compilation pipeline manages remote retrieval through `download_source()` in `decbench/pipeline/compile.py`, supporting local paths, Git repositories (with shallow cloning), and compressed archives (`.tar.gz`, `.tar.xz`) [decbench/pipeline/compile.py:39-94](). Malware targets enforce strict safety checks, refusing bare-host execution unless running inside a designated container or overridden by `DECBENCH_ALLOW_MALWARE=1` [decbench/pipeline/compile.py:117-131]().

```mermaid
graph TD
    A["Project TOML Recipe\nprojects/sailr/libacl.toml"] --> B["download_source()\ndecbench/pipeline/compile.py:39"]
    B --> C{RemoteType}
    C -->|GIT| D["git clone --depth 1"]
    C -->|TAR| E["urllib + unpack_archive"]
    C -->|LOCAL| F["config.local_path"]
    D --> G["Source Directory"]
    E --> G
    F --> G
    G --> H["compile_project()\ndecbench/pipeline/compile.py:97"]

    sub: Sources
        style sub fill:none,stroke:none
        classDef src fill:#f9f,stroke:#333,stroke-width:2px;
    end
```
*Diagram 1: Source acquisition workflow linking TOML project configurations to pipeline download routines.*
Sources: `projects/sailr/libacl.toml:1-31`, `decbench/pipeline/compile.py:39-94`

---

## Compiler Wrapper and Optimization Presets

DecBench abstracts toolchain invocation through the `GCCCompiler` class implemented in `decbench/compilers/gcc.py`. The compiler wrapper applies base flags (`-g`, `-fno-builtin`) alongside optimization presets [decbench/compilers/gcc.py:37-60]().

Optimization levels control code generation and structural layout:
* **`O0`**: Unoptimized builds, providing clean structural baselines.
* **`O2`**: Standard optimized builds with function inlining enabled.
* **`O2-noinline`**: Optimized builds configured to suppress inlining, preserving function boundaries for fine-grained benchmarking.

The `compile()` method invokes `gcc` with `-save-temps=obj` to capture intermediate compilation artifacts [decbench/compilers/gcc.py:99-133]().

```mermaid
graph TD
    A["CompileRequest\ncompiler.compile()"] --> B["GCCCompiler\ndecbench/compilers/gcc.py:32"]
    B --> C["Base Flags\n-g -fno-builtin"]
    B --> D["Optimization Level\nO0 / O2 / O2-noinline"]
    B --> E["Save Temps Flag\n-save-temps=obj"]
    C & D & E --> F["subprocess.run(gcc)"]
    F --> G["CompileResult\nobject_path & preprocessed_path"]

    sub: Sources
        style sub fill:none,stroke:none
    end
```
*Diagram 2: Compiler wrapper flow mapping configuration parameters to GCC execution and output generation.*
Sources: `decbench/compilers/gcc.py:32-164`, `decbench/compilers/gcc.py:178-211`

---

## Preprocessed Artifacts and Source Recovery

To support side-by-side comparisons and score calculation in the report stage, DecBench extracts original source text or falls back to preprocessed artifacts (`.i` / `.ii`). This is handled by `decbench/utils/source_extract.py` [decbench/utils/source_extract.py:1-25]().

The extraction engine queries DWARF debug information via `_dwarf_decl()` to map function names to their declaring source files and line numbers [decbench/utils/source_extract.py:37-77]. It then uses brace-matching (`_match_braces()`) and signature-scanning (`extract_from_text()`) to isolate function definitions. If original source files are missing, it falls back to the preprocessed translation units saved during compilation [decbench/utils/source_extract.py:80-177]().

Sources: `decbench/utils/source_extract.py:1-77`, `decbench/utils/source_extract.py:80-177`

---

## The `compile_all` Driver

Corpus-wide compilation is orchestrated by `scripts/compile_all.py` [scripts/compile_all.py:1-198](). The driver gathers all project TOML files, constructs build tasks for each declared optimization level using `build_tasks()` [scripts/compile_all.py:85-91], and executes them concurrently using a process pool (`ProcessPoolExecutor` with the `spawn` multiprocessing context) [scripts/compile_all.py:28, 153-167]().

Compiled artifacts are persisted under `<out>/<opt>/<project>/compiled/` [scripts/compile_all.py:2-8], enabling subsequent evaluation runs to skip compilation via `--skip-compile`. The driver validates linked ELF and PE images using `_is_linked_image()` [scripts/compile_all.py:45-64], counts preprocessed artifacts, and outputs a summary report [scripts/compile_all.py:67-186].

Sources: `scripts/compile_all.py:1-199`, `tests/test_compile_all_driver.py:1-42`

---

## Compile Docker Image

For cross-compilation targets (such as ARM CPS binaries and Windows/MinGW malware corpora), DecBench supplies a slim compilation-only container image defined in `docker/compile.Dockerfile` [docker/compile.Dockerfile:1-42](). 

This image includes cross-toolchains (`gcc-arm-none-eabi`, `gcc-mingw-w64`), build essentials, and python dependencies (`pydantic`, `toml`, `pyelftools`, etc.) without pulling in heavy decompiler backends or analysis frameworks like `angr` or `rust-joern` [docker/compile.Dockerfile:1-37]. At runtime, the host repository is mounted into `/workspace`, and `PYTHONPATH=/workspace` exposes DecBench modules directly [docker/compile.Dockerfile:3-12].

Sources: `docker/compile.Dockerfile:1-43`

---

# Page: Decompilation Stage

# Decompilation Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/decompilers/__init__.py](decbench/decompilers/__init__.py)
- [decbench/decompilers/base.py](decbench/decompilers/base.py)
- [decbench/decompilers/limits.py](decbench/decompilers/limits.py)
- [decbench/decompilers/provenance.py](decbench/decompilers/provenance.py)
- [decbench/decompilers/raw/dewolf_driver.py](decbench/decompilers/raw/dewolf_driver.py)
- [decbench/decompilers/raw/dewolf_raw.py](decbench/decompilers/raw/dewolf_raw.py)
- [decbench/metrics/type_evidence.py](decbench/metrics/type_evidence.py)
- [decbench/metrics/variable_match.py](decbench/metrics/variable_match.py)
- [decbench/models/decompilation.py](decbench/models/decompilation.py)
- [decbench/pipeline/decompile.py](decbench/pipeline/decompile.py)
- [scripts/decompile_one.py](scripts/decompile_one.py)

</details>



## Purpose and Scope

The decompilation stage is the second phase of the DecBench evaluation pipeline [decbench/pipeline/decompile.py:1-190](). Its purpose is to ingest compiled binary artifacts and invoke various decompiler backends—ranging from static native analysis tools to interactive LLM coding agents—to recover structured C source code, line mappings, and local variable information. 

This parent page provides a high-level architectural overview of how decompiler backends are registered, invoked in batch or per-function modes, constrained by strict runtime limits, and tracked through fail-closed provenance validation. 

For granular technical specifications, see the child pages:
- [Native Decompiler Backends](#2.2.1) — Raw adapters for angr, ghidra, binja, ida, kuna, r2dec, reko, dewolf, glaurung, manifold; dockerized execution and per-tool quirks.
- [LLM Agent Decompilers](#2.2.2) — Codex / Claude Code agent backends, prompt-and-run harness, token/cost accounting and pricing tables.

Sources: [decbench/pipeline/decompile.py:1-190](), [decbench/decompilers/base.py:1-40]()

---

## Backend Registration and Invocation Architecture

DecBench abstracts all decompilation tools behind a common plugin interface defined by `Decompiler` [decbench/decompilers/base.py:41-158](). Backends register themselves using the `@register_decompiler` decorator inside `decbench/decompilers/__init__.py` [decbench/decompilers/__init__.py:1-25](). The orchestration layer coordinates execution through `decompile_binary()` and `decompile_project()` [decbench/pipeline/decompile.py:65-150]().

To isolate heavy runtimes (such as Java-based Ghidra, native idalib, or resource-intensive angr analyses) and prevent state leakage or thread deadlocks, batch execution relies on process isolation and short-lived subprocess wrappers like `scripts/decompile_one.py` [scripts/decompile_one.py:1-63]().

```mermaid
graph TD
    subgraph "Orchestration Layer"
        A["decompile_project\ndecbench/pipeline/decompile.py:115"] --> B["DecompilerRegistry\ndecbench/decompilers/registry.py"]
        B --> C["decompile_binary\ndecbench/pipeline/decompile.py:65"]
    end

    subgraph "Process Isolation"
        C -->|subprocess| D["decompile_one.py\nscripts/decompile_one.py:30"]
        D --> E["Decompiler\ndecbench/decompilers/base.py:41"]
    end

    subgraph "Concrete Backends"
        E --> F["Native Backends\ndecbench/decompilers/raw/"]
        E --> G["Dockerized Backends\ndecbench/decompilers/dockerized/"]
        E --> H["LLM Agents\ndecbench/decompilers/llm_dec/"]
    end
```

Sources: [decbench/decompilers/__init__.py:1-25](), [decbench/decompilers/base.py:41-158](), [scripts/decompile_one.py:1-63](), [decbench/pipeline/decompile.py:65-180]()

---

## Batch vs. Per-Function Execution Models

Backends operate under two distinct invocation strategies depending on their design and capabilities:

1. **Batch Backends**: Traditional static decompilers (e.g., Ghidra, IDA, angr) ingest the entire binary in a single pass. They recover control flow and functions globally, after which DecBench filters results to match the project's target source functions.
2. **Per-Function Backends**: Interactive LLM agents or fine-tuned function-level models execute a prompt-and-run harness on a per-function basis, where each function is targeted independently with specialized context windows and tool calls.

Regardless of model, results are encapsulated into uniform data structures (`DecompilationResult`, `FunctionDecompilation`, and `VariableInfo`) that record line counts, execution times, and token usage [decbench/models/decompilation.py:50-140]().

```mermaid
graph LR
    subgraph "Input Binary"
        X["Compiled ELF Binary"]
    end

    subgraph "Execution Strategy"
        X -->|Batch Decompiler| Y["Entire Binary Pass\n(Ghidra / IDA / angr)"]
        X -->|Per-Function Agent| Z["Per-Function Loop\n(LLM Coding Agents)"]
    end

    subgraph "Unified Model Output"
        Y --> W["DecompilationResult\ndecbench/models/decompilation.py:116"]
        Z --> W
    end
```

Sources: [decbench/models/decompilation.py:50-140](), [decbench/pipeline/decompile.py:65-112]()

---

## Resource Limits and Safeguards

To prevent rogue decompiler backends from hanging indefinitely or exhausting host memory, DecBench implements multi-layered enforcement in `decbench/decompilers/limits.py` [decbench/decompilers/limits.py:1-175](). 

Timeouts are configured globally or overridden per backend using environment variables like `DECBENCH_DECOMPILE_TIMEOUT` [decbench/decompilers/limits.py:34-43](). Memory consumption is bounded via strict cgroup limits or Docker memory constraints (`--memory` and `--memory-swap`) [decbench/decompilers/limits.py:45-50](). On Linux hosts with systemd available, execution tasks are wrapped in user scopes (`systemd-run`) that enforce hard wall-clock bounds (`RuntimeMaxSec`) and memory ceilings (`MemoryMax`), terminating uncooperative native loops with `SIGKILL` [decbench/decompilers/limits.py:131-166]().

```mermaid
graph TD
    A["Decompilation Task"] --> B{"Systemd Available?"}
    B -->|Yes| C["systemd-run Scope\nMemoryMax & RuntimeMaxSec\ndecbench/decompilers/limits.py:131"]
    B -->|No| D["Standard Subprocess\nwith Wall-Clock Timer"]
    C --> E["Enforce Limits\nSIGKILL on Exceeded Bounds"]
    D --> E
```

Sources: [decbench/decompilers/limits.py:1-175]()

---

## Provenance Tracking and Sanitization

Because several native decompilers operate on stripped binaries or emit raw addresses that drift from compiler DWARF debugging records, DecBench mandates fail-closed provenance validation and sanitization [decbench/decompilers/provenance.py:1-180]().

The `NativeProvenanceContext` class lazily caches exact instruction-start resolvers (`NativeCodeResolver`) for each binary [decbench/decompilers/provenance.py:37-58](). As results return from backend workers, `sanitize_native_provenance()` validates every address mapped to lines and variables against decoded instruction boundaries, dropping orphaned addresses or normalizing ARM/Thumb aliases before persisting the result [decbench/pipeline/decompile.py:107-112](), [decbench/decompilers/provenance.py:130-180]().

```mermaid
graph TD
    A["Raw Decompiler Output\n(Line Mappings & Variable Addrs)"] --> B["NativeProvenanceContext\ndecbench/decompilers/provenance.py:37"]
    B --> C["NativeCodeResolver\nDecode Instruction Starts"]
    C --> D["_filter_addresses\nNormalize & Drop Invalid Addrs"]
    D --> E["Sanitized DecompilationResult\nReady for Scoring"]
```

Sources: [decbench/pipeline/decompile.py:107-112](), [decbench/decompilers/provenance.py:1-180]()

---

## Child Page Index

For detailed guides on specific decompiler backends, consult the respective child documentation:
- **[Native Decompiler Backends](#2.2.1)**: Raw Python/Java adapters, environment bootstrapping, and tool-specific quirks for static backends.
- **[LLM Agent Decompilers](#2.2.2)**: Agentic harnesses, prompt templates, and token accounting models for AI-driven decompilation.

Sources: [decbench/decompilers/__init__.py:1-25]()

---

# Page: Native Decompiler Backends

# Native Decompiler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/decompilers/dockerized.py](decbench/decompilers/dockerized.py)
- [decbench/decompilers/raw/__init__.py](decbench/decompilers/raw/__init__.py)
- [decbench/decompilers/raw/angr_raw.py](decbench/decompilers/raw/angr_raw.py)
- [decbench/decompilers/raw/binja_raw.py](decbench/decompilers/raw/binja_raw.py)
- [decbench/decompilers/raw/common.py](decbench/decompilers/raw/common.py)
- [decbench/decompilers/raw/ghidra_raw.py](decbench/decompilers/raw/ghidra_raw.py)
- [decbench/decompilers/raw/glaurung_raw.py](decbench/decompilers/raw/glaurung_raw.py)
- [decbench/decompilers/raw/ida_raw.py](decbench/decompilers/raw/ida_raw.py)
- [decbench/decompilers/raw/kuna_raw.py](decbench/decompilers/raw/kuna_raw.py)
- [decbench/decompilers/raw/manifold_raw.py](decbench/decompilers/raw/manifold_raw.py)
- [decbench/rendering/content/decompilers.toml](decbench/rendering/content/decompilers.toml)
- [decbench/rendering/content/site.toml](decbench/rendering/content/site.toml)
- [docker/README.md](docker/README.md)
- [docker/glaurung.Dockerfile](docker/glaurung.Dockerfile)
- [docker/manifold.Dockerfile](docker/manifold.Dockerfile)
- [docker/r2dec-decompile.py](docker/r2dec-decompile.py)
- [docs/decompilers.md](docs/decompilers.md)
- [tests/test_glaurung_decompilers.py](tests/test_glaurung_decompilers.py)
- [tests/test_manifold_backend.py](tests/test_manifold_backend.py)
- [tests/test_raw_line_provenance.py](tests/test_raw_line_provenance.py)
- [tests/test_text_filter.py](tests/test_text_filter.py)

</details>



The purpose of this page is to document the raw adapters, direct API drivers, CLI wrappers, and containerized execution layers used by DecBench to invoke native binary decompilers (`angr`, `ghidra`, `binja`, `ida`, `kuna`, `r2dec`, `reko`, `dewolf`, `glaurung`, and `manifold`). These backends translate binaries into normalized `DecompilationResult` structures containing address-mapped pseudocode, local/stack variables, and line-to-instruction provenance.

Sources: `docs/decompilers.md:1-25`(), `decbench/decompilers/raw/__init__.py:1-12()`

---

## 1. Decompiler Architecture & Registry Mapping

All native and raw decompiler backends inherit from the abstract base class `Decompiler` defined in `decbench/decompilers/base.py` and register themselves into the global registry via the `@register_decompiler` decorator (`decbench/decompilers/registry.py`). Common ELF bookkeeping tasks—such as resolving minimum virtual addresses (`elf_min_vaddr`), determining `.text` segment ranges, skipping PLT/CRT thunks, filtering target functions, and managing atomic progress checkpoints (`dump_progress`)—are centralized in `decbench/decompilers/raw/common.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ANGR["angr Backend"]
        NL_GHIDRA["Ghidra Backend"]
        NL_IDA["IDA Pro Backend"]
        NL_BINJA["Binary Ninja Backend"]
        NL_KUNA["Kuna Backend"]
        NL_GLAURUNG["Glaurung Backend"]
    end
    subgraph "Code Entity Space"
        CE_ANGR["RawAngrDecompiler\ndecbench/decompilers/raw/angr_raw.py"]
        CE_GHIDRA["RawGhidraDecompiler\ndecbench/decompilers/raw/ghidra_raw.py"]
        CE_IDA["RawIDADecompiler\ndecbench/decompilers/raw/ida_raw.py"]
        CE_BINJA["RawBinjaDecompiler\ndecbench/decompilers/raw/binja_raw.py"]
        CE_KUNA["RawKunaDecompiler\ndecbench/decompilers/raw/kuna_raw.py"]
        CE_GLAURUNG["RawGlaurungDecompiler\ndecbench/decompilers/raw/glaurung_raw.py"]
    end
    NL_ANGR --> CE_ANGR
    NL_GHIDRA --> CE_GHIDRA
    NL_IDA --> CE_IDA
    NL_BINJA --> CE_BINJA
    NL_KUNA --> CE_KUNA
    NL_GLAURUNG --> CE_GLAURUNG
```

Sources: `docs/decompilers.md:12-25()`, `decbench/decompilers/raw/__init__.py:1-38()`

---

## 2. In-Process Python API Backends

The core high-precision backends (`angr`, `ghidra`, `ida`, and `binja`) are integrated via native Python bindings. Each driver loads the target binary, runs analysis, extracts individual functions, and builds precise variable and line mapping data structures.

### `angr` (`RawAngrDecompiler`)
* **File:** `decbench/decompilers/raw/angr_raw.py`
* **Implementation:** Instantiates `angr.Project(path, auto_load_libs=False)`, executes `proj.analyses.CFGFast(normalize=True)` for control-flow discovery, and runs `proj.analyses.Decompiler(func, cfg=cfg.model)` per target function [decbench/decompilers/raw/angr_raw.py:3-7]().
* **Address Space:** Translates function addresses to ELF file space using loaded offsets and minimum PT_LOAD virtual addresses [decbench/decompilers/raw/angr_raw.py:11-15]().

### `Ghidra` (`RawGhidraDecompiler`)
* **File:** `decbench/decompilers/raw/ghidra_raw.py`
* **Implementation:** Manages JVM initialization via `pyghidra.start()` or version-specific launchers (`pyhidra` for older installs), configuring `GHIDRA_INSTALL_DIR` and `JAVA_HOME` from `decompilers.toml` [decbench/decompilers/raw/ghidra_raw.py:1-24](). Forces Java AWT headless mode (`-Djava.awt.headless=true`) and clears stale `DISPLAY` environment variables to prevent headless GUI crashes [decbench/decompilers/raw/ghidra_raw.py:131-167]().

### `IDA Pro` (`RawIDADecompiler`)
* **File:** `decbench/decompilers/raw/ida_raw.py`
* **Implementation:** Interfaces with IDA 9+ headless libraries via `idalib` and `idapro`. Opens databases with `idapro.open_database(path, run_auto_analysis=True)`, initializes Hex-Rays via `ida_hexrays.init_hexrays_plugin()`, and extracts local variables and parameters from `cfunc.lvars` and `cfunc.argidx` [decbench/decompilers/raw/ida_raw.py:1-18]().

### `Binary Ninja` (`RawBinjaDecompiler`)
* **File:** `decbench/decompilers/raw/binja_raw.py`
* **Implementation:** Opens binaries via `binaryninja.load(path)` and strictly invokes `bv.update_analysis_and_wait()` to ensure high-level IL (HLIL) structures are fully computed before pseudocode rendering [decbench/decompilers/raw/binja_raw.py:1-102]().

| Backend | Registration Name | Driver Type | Primary Entry Point / API |
| --- | --- | --- | --- |
| **angr** | `angr` | In-Process Python | `proj.analyses.Decompiler` |
| **Ghidra** | `ghidra` | In-Process JVM / `pyghidra` | `DecompInterface.decompileFunction` |
| **IDA Pro** | `ida` | In-Process `idalib` | `ida_hexrays.decompile` |
| **Binary Ninja** | `binja` | In-Process Headless | `func.hlil` & `BinaryView` |

Sources: `decbench/decompilers/raw/angr_raw.py:1-176()`, `decbench/decompilers/raw/ghidra_raw.py:1-167()`, `decbench/decompilers/raw/ida_raw.py:1-118()`, `decbench/decompilers/raw/binja_raw.py:1-102()`

---

## 3. Standalone CLI & Out-of-Process Backends

Some decompilers run as external binaries or isolated processes (`kuna`, `glaurung`, `manifold`, and `dewolf`), communicating via JSON serialization or parsed CLI output.

### `kuna` (`RawKunaDecompiler`)
* **File:** `decbench/decompilers/raw/kuna_raw.py`
* **Implementation:** Shells out to the Rust-based `kuna` CLI tool (a line-faithful Ghidra decompiler port) using its whole-binary JSON interface: `kuna decompile-all <binary> --json` [decbench/decompilers/raw/kuna_raw.py:1-36](). Parses the returned JSON stream containing block mappings, line numbers, and variable arrays [decbench/decompilers/raw/kuna_raw.py:13-27]().

### `Glaurung` (`RawGlaurungDecompiler`)
* **File:** `decbench/decompilers/raw/glaurung_raw.py`
* **Implementation:** Drives Glaurung's Rust LLIR decompiler pipeline via target-scoped CLI queries (`glaurung decompile <binary> --vas <va,...> --style decbench --format json`) or whole-binary fallbacks [decbench/decompilers/raw/glaurung_raw.py:1-48](). Automatically falls back to the pinned container image `decbench/glaurung:latest` if no native binary resolves on `$PATH` or via `$GLAURUNG_BIN` [decbench/decompilers/raw/glaurung_raw.py:34-47]().

Sources: `decbench/decompilers/raw/kuna_raw.py:1-115()`, `decbench/decompilers/raw/glaurung_raw.py:1-178()`

---

## 4. Dockerized Decompiler Wrappers

Tools lacking direct Python APIs or native multi-architecture support run inside isolated Docker containers via `DockerizedDecompiler` (`decbench/decompilers/dockerized.py`).

```mermaid
graph TD
    subgraph "Execution Pipeline"
        P1["Decompilation Driver\ndecbench/decompilers/dockerized.py"]
        P2["Docker Container Execution\nwith Resource Limits & Memory Caps"]
        P3["Whole-Program C Output\nsplit_c_functions()"]
        P4["DecompilationResult Mapping\nFunctionDecompilation"]
    end
    P1 --> P2
    P2 --> P3
    P3 --> P4
```

* **Whole-Program Splitting:** Tools like Reko and RetDec emit a single combined C translation unit. The base class uses `split_c_functions()` to parse brace depths and isolate snippets per function name [decbench/decompilers/dockerized.py:97-140]().
* **Resource Limiting:** Enforces timeout limits (`container_timeout`), memory constraints (`docker_memory_args`), and cleanup routines (`cleanup_docker_invocation`) to prevent runaway decompilation tasks [decbench/decompilers/dockerized.py:20-35]().

Sources: `decbench/decompilers/dockerized.py:1-193()`

---

## 5. Per-Tool Quirks, Addressing, and Variable Provenance

Each decompiler normalizes function entry points and variables differently:
* **Address Spaces:** Raw backends normalize tool-specific load bases (angr `0x400000`, Ghidra `0x100000`, IDA `0x0`) into ELF-file-space addresses (`lifted + min PT_LOAD vaddr`) to match DWARF ground truth [docs/decompilers.md:60-64]().
* **Variable Metadata:** `VariableInfo` objects capture argument positions (`arg_index` corresponding to ABI register/stack positions) and stack offsets. Full-dataset producers (`angr`, `binja`, `dewolf`, `ghidra`, `ida`, `kuna`, and `r2dec`) map pseudocode line numbers to native instruction addresses using `LineMapping` structures [docs/decompilers.md:65-74]().

Sources: `docs/decompilers.md:60-78()`, `tests/test_raw_line_provenance.py:1-149()`

---

# Page: LLM Agent Decompilers

# LLM Agent Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [decbench/decompilers/llm_dec.py](decbench/decompilers/llm_dec.py)
- [decbench/rendering/content/pricing.toml](decbench/rendering/content/pricing.toml)
- [decbench/scoring/cost.py](decbench/scoring/cost.py)
- [docker/llm-agents.Dockerfile](docker/llm-agents.Dockerfile)
- [docs/agents.md](docs/agents.md)
- [site/distance/index.html](site/distance/index.html)
- [tests/test_cost.py](tests/test_cost.py)
- [tests/test_llm_decompilers.py](tests/test_llm_decompilers.py)

</details>



### Purpose and Scope
This document details the architecture, execution harness, token accounting, and pricing models for LLM coding agents (such as Codex, Claude Code, and Kimi Code) operating as decompilers within DecBench. Unlike traditional static analysis decompilers (e.g., Ghidra or IDA Pro), LLM agents perform manual, prompt-driven source code reconstruction under strict tool policies.

Sources: `[decbench/decompilers/llm_dec.py:1-7]`, `[decbench/scoring/cost.py:1-24]()`

---

## 1. Agent Backends and Class Hierarchy

DecBench implements concrete subclasses of the base decompiler abstraction for each supported LLM coding agent. These are registered in the global decompiler registry using string specifiers that support version pinning (e.g., `codex@gpt-5.6-sol` or `kimi-code@kimi-code/k3`).

```mermaid
graph TD
    subclass1["CodexDecompiler"] -->|inherits| base["Decompiler"]
    subclass2["ClaudeCodeDecompiler"] -->|inherits| base
    subclass3["KimiCodeDecompiler"] -->|inherits| base
    registry["DecompilerRegistry"] -->|registers| subclass1
    registry -->|registers| subclass2
    registry -->|registers| subclass3
    spec["DecompilerRegistry.get(codex@gpt-5.6-sol)"] -->|resolves| subclass1
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping agent conceptual roles to `decbench/decompilers/llm_dec.py` classes and registration functions.*

Sources: `[decbench/decompilers/llm_dec.py:25-41]`, `[tests/test_llm_decompilers.py:25-39]`, `[tests/test_llm_decompilers.py:90-132]()`

---

## 2. Prompt-and-Run Harness & Hard Tool Policy

The execution harness forces agents to act as manual reverse engineers rather than automated decompiler frontends. This is enforced via `LLM_DECOMPILE_PROMPT`, which explicitly bans automated decompilers (such as Ghidra, Hex-Rays, Binary Ninja, and angr) while permitting basic inspection binaries (`objdump`, `readelf`, `nm`, `strings`, `xxd`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        prompt["LLM Decompilation Prompt"]
        policy["Hard Tool Policy (No Decompilers Allowed)"]
    end
    
    subgraph "Code Entity Space"
        engine["CodexDecompiler._decompile_one"] -->|invokes| cli["Container or Host CLI"]
        cli -->|produces| artifacts["decompiled.c & address_lines.json"]
        artifacts -->|validated by| validator["_read_address_lines"]
        validator -->|returns| mapping["list[LineMapping]"]
    end

    prompt --> engine
    policy --> engine

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Flow from the static prompt policy down to code entity validation routines in `decbench/decompilers/llm_dec.py`.*

The parsing utilities validate structural outputs. `_read_address_lines` parses generated JSON mappings between virtual instruction addresses and 1-based C line numbers, ensuring they map cleanly to valid ELF text regions.

Sources: `[decbench/decompilers/llm_dec.py:50-145]`, `[tests/test_llm_decompilers.py:41-88]()`

---

## 3. Token & Cost Accounting

LLM agent telemetry tracks token consumption across different usage axes (uncached input, cached input, cache creation, and output). The `decbench/scoring/cost.py` module scans session logs and trace markdown files to assemble usage metrics into `FunctionData.cost_info` records.

Session JSONL files use distinct log schemas depending on the backend provider:
* **Claude Code**: Sums token usages across all records where `type == "assistant"`. Handles ephemeral caching write breakdowns (`cache_creation` and `cache_creation_input_tokens`).
* **Codex**: Extracts cumulative totals from the final `payload.type == "token_count"` ledger entry.

Sources: `[decbench/scoring/cost.py:10-24]`, `[decbench/scoring/cost.py:133-165]`, `[tests/test_cost.py:53-132]()`

---

## 4. Pricing Tables & Render-Time Valuation

DecBench decouples raw usage facts from monetary cost calculations. Token counts are gathered during benchmark runs, while pricing specifications are maintained separately in `decbench/rendering/content/pricing.toml`. Valuation occurs at render time (`decbench.rendering.aggregate._cost_block`), meaning price adjustments do not require benchmark re-execution or re-scanning.

| Model Name | Input ($ / MTok) | Cached Input ($ / MTok) | Cache Write ($ / MTok) | Output ($ / MTok) |
| :--- | :--- | :--- | :--- | :--- |
| `claude-opus-4-8` | $5.00 | $0.50 | $10.00 | $25.00 |
| `gpt-5.6-sol` | $4.00 | $0.40 | $5.00 | $20.00 |
| `gpt-6-astra` | $10.00 | $1.00 | $12.50 | $50.00 |

Models lacking pricing entries (or explicitly zeroed out) are treated as unpriced (`ModelPricing.is_priced == false`) and render as `n/a` to prevent inaccurate cost representations.

Sources: `[decbench/rendering/content/pricing.toml:1-50]`, `[decbench/scoring/cost.py:1-9]()`

---

# Page: Evaluation Stage & Results Store

# Evaluation Stage & Results Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/pipeline/evaluate.py](decbench/pipeline/evaluate.py)
- [decbench/results_store.py](decbench/results_store.py)
- [decbench/utils/binfmt.py](decbench/utils/binfmt.py)
- [scripts/reeval_bytematch.py](scripts/reeval_bytematch.py)
- [scripts/reeval_ged.py](scripts/reeval_ged.py)
- [scripts/reeval_typematch.py](scripts/reeval_typematch.py)
- [tests/test_caching_dataset_subset.py](tests/test_caching_dataset_subset.py)
- [tests/test_e2e_pipeline.py](tests/test_e2e_pipeline.py)
- [tests/test_results_store.py](tests/test_results_store.py)

</details>



The evaluation stage takes generated decompiler outputs and linked target binaries, orchestrates multi-metric scoring, and coordinates persistent checkpoints, isolated metric overlays, and final score aggregates. This page documents the evaluation pipeline orchestration (`evaluate.py`), binary format inspection (`binfmt.py`), checkpoint storage and safety guarantees (`results_store.py`), and targeted re-evaluation workflows (`scripts/reeval_*.py`).

---

## 1. Evaluation Pipeline Orchestration (`evaluate.py`)

The evaluation pipeline coordinates metric computation across individual binary functions and projects. It is driven by `evaluate_decompilation()` and `evaluate_project()` in `decbench/pipeline/evaluate.py`. 

The function `evaluate_decompilation()` verifies whether a metric requires source or decompiled Control Flow Graphs (CFGs), extracts CFGs via `extract_cfgs_from_decompilation()`, and invokes `metric.compute_for_binary()` [decbench/pipeline/evaluate.py:25-71](). If an exception occurs during scoring, it catches the error and wraps it in a `MetricResult` containing the failure message [decbench/pipeline/evaluate.py:63-70]().

At the project level, `evaluate_project()` manages parallel extraction of source CFGs from preprocessed `.i` files using a `ProcessPoolExecutor` when multiple sources are present [decbench/pipeline/evaluate.py:108-144]().

```mermaid
graph TD
    subcode["decbench/pipeline/evaluate.py"]
        ED["evaluate_decompilation"] --> MR["MetricRegistry.get"]
        MR --> CB["metric.compute_for_binary"]
        EP["evaluate_project"] --> EC["extract_cfgs_from_source"]
        EP --> ED
    end

    subcode2["decbench/metrics/registry.py"]
        MR --> Reg["Metric Registry"]
    end

    Sources: decbench/pipeline/evaluate.py:25-144
```

Sources: decbench/pipeline/evaluate.py:25-144

---

## 2. Binary Format & Toolchain Resolution (`binfmt.py`)

Metrics such as type matching and recompilation bytematch depend on examining native binary structure across different object formats, specifically **ELF** (Linux) and **PE** (MinGW-built Windows binaries). The module `decbench/utils/binfmt.py` abstracts format recognition, cross-compilation toolchain matching, and DWARF debug info extraction.

### Format Detection and Recompiler Mapping
The function `detect()` inspects file headers to identify ELF (`\x7fELF`) or PE (`MZ`) signatures, mapping machine type codes to normalized architecture names (`x86`, `x86-64`, `aarch64`, `arm`) [decbench/utils/binfmt.py:70-94](). 

To perform recompilation bytematch, `recompiler_for()` inspects a `BinInfo` object and resolves the matching native or cross-compiler triplet (e.g., `x86_64-linux-gnu-gcc` or `i686-w64-mingw32-gcc`) [decbench/utils/binfmt.py:116-137](). Additionally, `producer_flags()` parses `DW_AT_producer` strings from DWARF debug information to extract original optimization and codegen flags (`-O*`, `-m*`) so that re-compilation mirrors the original build environment [decbench/utils/binfmt.py:159-178]().

```mermaid
graph TD
    subcode["decbench/utils/binfmt.py"]
        Bin["detect(path)"] --> BI["BinInfo(fmt, arch, bits)"]
        BI --> RF["recompiler_for(info)"]
        BI --> PF["producer_flags(path)"]
    end

    Sources: decbench/utils/binfmt.py:63-178
```

Sources: decbench/utils/binfmt.py:63-178

---

## 3. Results Store & Checkpoint Model (`results_store.py`)

Published results in DecBench are stored in a multi-layered results tree. The raw computational outputs consist of decompile-and-evaluate results pickled per project under `checkpoints/<project>.pkl` [decbench/results_store.py:3-8](). 

### Finalization and Slice-Scoped Overlays
Derived files such as `function_results.json` are generated by `finalize_tree()` in `decbench/results_store.py`. Rather than performing blind full-column replacements, which previously led to data wipes during partial updates, the results store enforces **slice-scoped overlays** (`ged_new.json`, `type_match_new.json`, `byte_match_new.json`) [decbench/results_store.py:8-26]().

An overlay update targets specific `(opt, project, binary, decompiler)` slices. A sidecar file (`ged_new.slices.json`) records which slices were evaluated—including those that returned empty results—ensuring that stale inline cache entries are correctly cleared without expanding overlay scopes [decbench/results_store.py:121-152](). Furthermore, `write_function_data_guarded()` raises a `CoverageRegressionError` if a write operation attempts to shrink published coverage unexpectedly [decbench/results_store.py:23-26]().

```mermaid
graph TD
    subcode["decbench/results_store.py"]
        LC["load_checkpoints"] --> FT["finalize_tree"]
        RGO["read_ged_overlay"] --> UG["update_ged"]
        UG --> WF["write_function_data_guarded"]
        FT --> WF
    end

    subcode2["Disk Persistence"]
        CK["checkpoints/*.pkl"] --> LC
        ON["ged_new.json"] --> RGO
        WF --> FR["function_results.json"]
    end

    Sources: decbench/results_store.py:81-152
```

Sources: decbench/results_store.py:81-152

---

## 4. Re-evaluation Passes (`reeval_*.py`)

When scoring logic for metrics changes (e.g., header-stripping for GED or operand-normalization for byte-match), full re-decompilation is prohibitively expensive. DecBench provides specialized re-evaluation scripts under `scripts/` that read existing checkpoints or intermediate artifacts and recompute metrics in parallel using the `spawn` multiprocessing context.

### GED Re-evaluation (`scripts/reeval_ged.py`)
`scripts/reeval_ged.py` recomputes Graph Edit Distance (GED) using header-stripped source CFGs (`decbench.utils.cfg.strip_system_headers`) [scripts/reeval_ged.py:1-17](). Because full preprocessed `.i` files contain 80–98% inlined system headers, Joern previously timed out on large files. Stripping headers makes CFG extraction fast and complete. The pass runs in two parallel stages:
1. **Source CFG Extraction**: Content-deduplicated across identical stripped `.i` files, cached in `<results>/ged_src/v*/` [scripts/reeval_ged.py:13-14]().
2. **Metric Evaluation**: Computes GED for every function with a valid source CFG, outputting `<results>/ged_new.json` [scripts/reeval_ged.py:15-17]().

### Bytematch Re-evaluation (`scripts/reeval_bytematch.py`)
`scripts/reeval_bytematch.py` re-scores recompilation bytematch directly from stored decompiled `.c` blocks and compiled binaries without re-running decompiler backends [scripts/reeval_bytematch.py:1-12](). It uses `preserve_unselected_scores()` to ensure that partial runs targeting specific decompiler subsets do not overwrite unselected columns [scripts/reeval_bytematch.py:33-48]().

### Type Match Re-evaluation (`scripts/reeval_typematch.py`)
`scripts/reeval_typematch.py` re-evaluates type correctness from run checkpoints [scripts/reeval_typematch.py:1-10](). It binds checkpoint `DecompilationResult` objects to the selected results tree via `DecompilationResult.model_copy()`, sanitizes native provenance using `sanitize_native_provenance()`, and invokes `TypeMatchMetric.compute_for_binary()` [scripts/reeval_typematch.py:71-87]().

```mermaid
graph TD
    subcode["scripts/reeval_ged.py"]
        RG["main"] --> RGS["checkpoint_signature"]
        RG --> RGD["_historical_ged_value"]
    end

    subcode2["scripts/reeval_bytematch.py"]
        RBM["main"] --> E1["eval_one"]
        E1 --> BMM["ByteMatchMetric.compute_for_function"]
    end

    subcode3["scripts/reeval_typematch.py"]
        RTM["main"] --> SNP["sanitize_native_provenance"]
        SNP --> TMM["TypeMatchMetric.compute_for_binary"]
    end

    Sources: scripts/reeval_ged.py:82-160, scripts/reeval_bytematch.py:51-91, scripts/reeval_typematch.py:71-87
```

Sources: scripts/reeval_ged.py:82-160, scripts/reeval_bytematch.py:51-91, scripts/reeval_typematch.py:71-87

---

# Page: Metrics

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

# Page: Structural Correctness (GED)

# Structural Correctness (GED)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/metrics/ged.py](decbench/metrics/ged.py)
- [decbench/metrics/vj_ged.py](decbench/metrics/vj_ged.py)
- [decbench/utils/cfg.py](decbench/utils/cfg.py)
- [scripts/audit_historical_ged_iso.py](scripts/audit_historical_ged_iso.py)
- [tests/test_audit_historical_ged_iso.py](tests/test_audit_historical_ged_iso.py)
- [tests/test_cfg.py](tests/test_cfg.py)
- [tests/test_cfg_sanitize.py](tests/test_cfg_sanitize.py)
- [tests/test_source_cfg_ownership.py](tests/test_source_cfg_ownership.py)

</details>



This page details the implementation of structural correctness evaluation within DecBench, focusing on Control Flow Graph (CFG) extraction via `rust-joern`, decompiled C sanitization, degenerate CFG handling, graph isomorphism checking, and Van De Wiele / Graph Edit Distance (VJ-GED) approximation. Structural correctness assesses how closely a decompiler reconstructs the branching structure of the original source code, independent of variable names or type choices.

---

## 1. Decompiled C Sanitization Pipeline

Decompilers (such as `angr`, `ghidra`, `binja`, `ida`) often emit C constructs that are valid in specific dialects or extensions but cause the JVM-based `rust-joern` parser to fail or drop entire files. To ensure robust CFG extraction, DecBench applies a deterministic sanitization pass via `sanitize_decompiled_c` before parsing.

The sanitization pipeline addresses five primary quirks:
* **Aggregate/Array Return Types**: Rewrites signatures like `T [N] name(...)` to `T name(...)` when anchored at the line start, preventing parser drops without affecting in-body array declarations (`decbench/utils/cfg.py:26-30`(), `decbench/utils/cfg.py:155-157`()).
* **Register Annotations**: Strips architecture-specific register attachments like `@ rax` from function arguments (`decbench/utils/cfg.py:31-32`(), `decbench/utils/cfg.py:158-159`()).
* **128-bit Types**: Widens `__int128` types to `long long` (`decbench/utils/cfg.py:160-161`()).
* **Computed Gotos**: Replaces GNU computed gotos (`goto *EXPR;`) with empty compound statements `{}` using `rewrite_computed_gotos` to maintain block entry-point roles without requiring static target derivation (`decbench/utils/cfg.py:43-46`(), `decbench/utils/cfg.py:93-120`()).
* **Control Bytes in Literals**: Escapes raw control characters (e.g., ANSI color codes `0x1B` inside `.rodata` string literals) via `escape_literal_control_bytes` (`decbench/utils/cfg.py:56-90`()).

Additionally, `canonicalize_infinite_loops` standardizes constant-true `while` loops (such as `while (1)`, `while (true)`) into `for (;;)` so that both source and decompiled representations present uniform CFG node structures (`decbench/utils/cfg.py:47-49`(), `decbench/utils/cfg.py:123-146`()).

```mermaid
graph TD
    subgraph "Sanitization Flow"
    A["RawDecompiledC"] --> B["escape_literal_control_bytes"]
    B --> C["rewrite_computed_gotos"]
    C --> D["canonicalize_infinite_loops"]
    D --> E["sanitize_decompiled_c"]
    end
    
    Sources: decbench/utils/cfg.py:60-166, tests/test_cfg_sanitize.py:1-127
```

---

## 2. CFG Extraction via `rust-joern`

Once sanitized, both source code (`.i` preprocessed artifacts) and decompiled C outputs are parsed into NetworkX directed graphs (`DiGraph`) using the `rust-joern` binding (`decbench/utils/cfg.py:1`(), `tests/test_cfg.py:7`()). 

The extraction layer handles macro expansion and source annotation. Helper functions such as `extract_cfgs_from_decompilation` map decompilation results to individual function scopes, ensuring object-prefixed translation unit ownership matches DWARF debug information (`tests/test_source_cfg_ownership.py:16-43`()).

```mermaid
graph TD
    subgraph "Code Entity Space: CFG Extraction"
    F["DecompilationResult"] --> G["extract_cfgs_from_decompilation"]
    G --> H["preprocess_decompiled_c"]
    H --> I["rust_joern.parse_source"]
    I --> J["DiGraph"]
    end

    Sources: decbench/utils/cfg.py:1-565, tests/test_cfg.py:1-181
```

---

## 3. Degenerate CFG Handling

Before computing graph distances, `GEDMetric.compute_for_function` inspects the source CFG to detect degenerate structures (e.g., empty graphs or stubs resulting from optimization omissions or missing debug info) (`decbench/metrics/ged.py:188-203`()). 

When `is_degenerate_source_cfg` evaluates to `true`, the metric returns a non-finite value (`float("inf")`) with diagnostic metadata. This causes the recording layer to drop the sample from GED's denominator rather than penalizing the decompiler for a ground-truth extraction failure (`decbench/metrics/ged.py:188-191`()).

Sources: decbench/metrics/ged.py:175-203, tests/test_source_cfg_ownership.py:44-96

---

## 4. Isomorphism Check and VJ-GED Approximation

The core metric class `GEDMetric` evaluates structural similarity using a two-tier strategy implemented in `decbench/metrics/ged.py` and `decbench/metrics/vj_ged.py`:

1. **Role-Aware Isomorphism (`_is_isomorphic`)**: Graphs are first converted to role graphs (`_role_graph`), tagging entry and exit points (`decbench/metrics/ged.py:23-37`()). Joint refinement coloring (`_add_joint_refinement_colors`) assigns colors based on node degrees and role signatures over multiple rounds (`decbench/metrics/ged.py:39-106`()). If NetworkX confirms the graphs are isomorphic, a distance of `0.0` is returned immediately (`decbench/metrics/ged.py:108-125`()).
2. **VJ-GED Cost Matrix Approximation (`vj_ged`)**: If graphs are not isomorphic and do not exceed `GED_MAX_NODES` (default 200), `vj_ged` computes an accelerated edit distance (`decbench/metrics/ged.py:18-20`(), `decbench/metrics/vj_ged.py:18-58`()). It constructs a cost matrix combining node degree differences, role mismatches (`INVALID_CHOICE_PENALTY`), and insertion/deletion penalties, solved globally via SciPy's `linear_sum_assignment` (`decbench/metrics/vj_ged.py:30-58`()).

```mermaid
graph TD
    subgraph "Code Entity Space: GED Metric Evaluation"
    K["GEDMetric.compute_for_function"] --> L["is_degenerate_source_cfg"]
    L -- "Valid" --> M["_is_isomorphic"]
    M -- "Match" --> N["Return 0.0"]
    M -- "Mismatch" --> O["vj_ged"]
    O --> P["scipy.optimize.linear_sum_assignment"]
    P --> Q["Return Distance Float"]
    end

    Sources: decbench/metrics/ged.py:1-280, decbench/metrics/vj_ged.py:1-59
```

---

# Page: Type Correctness

# Type Correctness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/evalkit/resolve.py](decbench/evalkit/resolve.py)
- [decbench/metrics/type_match.py](decbench/metrics/type_match.py)
- [decbench/metrics/variable_features.py](decbench/metrics/variable_features.py)
- [decbench/utils/dwarf_policy.py](decbench/utils/dwarf_policy.py)
- [scripts/run_benchmark.py](scripts/run_benchmark.py)
- [tests/test_dwarf_abstract_origin.py](tests/test_dwarf_abstract_origin.py)
- [tests/test_type_match_correspondence.py](tests/test_type_match_correspondence.py)
- [tests/test_variable_match_distance.py](tests/test_variable_match_distance.py)

</details>



The **Type Correctness** metric evaluates how accurately decompiled code recovers local variable and parameter types by comparing them against ground truth types extracted from DWARF debug information embedded in the compiled binary. This metric is modeled after the evaluation approach established in the `decompiler-types-benchmark` (SURE'25).

---

## 1. DWARF Ground Truth & Normalization

Ground truth types are extracted from the binary's DWARF debugging information and mapped into a canonical type representation space. Because different decompilers emit distinct primitive spellings (e.g., Ghidra's `undefined8`, Hex-Rays' `_QWORD`, or SLEIGH's `int8`), DecBench uses a comprehensive normalization pipeline in `decbench/metrics/type_match.py`.

```mermaid
graph TD
    RawInput["Raw Type String"] --> StripQualifiers["Strip Qualifiers (const, volatile)"]
    StripQualifiers --> MapPrimitive["Map via TYPE_MAP (undefined8 -> long long)"]
    MapPrimitive --> NormalizePointers["Normalize Pointers & Pointees (_POINTEE_MAP)"]
    NormalizePointers --> NamespaceClean["Strip C++ Namespaces (_NAMESPACE_QUALIFIER)"]
    NamespaceClean --> OutputForms["Return set[str] Canonical Representations"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Type normalization flow bridging raw decompiler type spellings to canonical representations in `decbench/metrics/type_match.py`.*

Sources: `[decbench/metrics/type_match.py:43-186]()`

The normalization function `normalize_type` produces a set of equivalent representations to ensure that formatting discrepancies do not penalize a correct type recovery:
- **`TYPE_MAP`**: Translates backend-specific widths and architecture primitives (e.g., `"undefined8"`, `"__int64"`, `"_QWORD"`, `"size_t"`) into uniform C equivalents (`"long long"`, `"int"`, `"char"`).
- **`_POINTEE_MAP`**: Restricts pointer base type mappings to committed types, preventing uncommitted placeholders like `"undefined8 *"` from falsely matching `"size_t *"`.
- **`_NAMESPACE_QUALIFIER`**: Strips fully qualified C++ prefixes (e.g., `leveldb::TableBuilder *` becomes `TableBuilder *`) to match DWARF's unqualified `DW_AT_name` storage.

Sources: `[decbench/metrics/type_match.py:43-186]()`

---

## 2. Variable Features & Evidence Modules

To pair decompiled variables with DWARF ground truth variables when symbol names have been lost or mangled (e.g., `local_10` vs `original`), DecBench extracts syntactic and structural features from the source text using Tree-sitter.

```mermaid
graph TD
    DecompiledC["Decompiled C Source Code"] --> ParseTree["tree_sitter Parser (tree_sitter_c)"]
    ParseTree --> IndexFunc["index_c_functions()"]
    ParseTree --> DiscVars["_discover_variables()"]
    DiscVars --> OccLines["variable_occurrence_lines()"]
    OccLines --> VarEvidence["VariableEvidence Collection"]
    VarEvidence --> MatchVars["match_variables()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Variable feature extraction and evidence collection pipeline across `decbench/metrics/variable_features.py` and `decbench/metrics/variable_match.py`.*

Sources: `[decbench/metrics/variable_features.py:71-175]()`, `[decbench/metrics/variable_features.py:178-192]()`, `[decbench/metrics/variable_match.py:26-29]()`

- **`index_c_functions`**: Parses translation units to index every named function definition (`[decbench/metrics/variable_features.py:71-83]()`).
- **`_discover_variables`**: Traverses function parameters and local variable declarations inside compound statements while excluding storage classes like `typedef` and `extern` (`[decbench/metrics/variable_features.py:124-175]()`).
- **`variable_occurrence_lines`**: Locates unambiguous local variable identifiers within exact rendered C source code, respecting lexical scoping blocks and declaration ordering (`[decbench/metrics/variable_features.py:178-192]()`).

Sources: `[decbench/metrics/variable_features.py:71-192]()`

---

## 3. ABI Position, Stack Offset & Instruction-Address Matching

Variable matching is executed by `match_variables` in `decbench/metrics/variable_match.py`, which resolves correspondences through a tiered cascade of evidence:

1. **Arguments by Position**: Function parameters are matched strictly by their argument index (`arg_index`), ignoring local names (`[tests/test_variable_match_distance.py:35-42]()`).
2. **Stack Slots & Stack Shift Consensus**: Unique stack slots are aligned by evaluating stack offsets (`stack_offsets`). A global `stack_shift` is inferred only when multiple variables exhibit consensus across source and decompiler representations (`[tests/test_variable_match_distance.py:45-75]()`).
3. **Address Overlap**: When stack or argument evidence is ambiguous, instruction address ranges (`addresses`) associated with variable liveness or line mappings are intersected to establish confident overlap pairs (`[tests/test_variable_match_distance.py:77-108]()`).

Sources: `[decbench/metrics/variable_match.py:1-28]`, `[tests/test_variable_match_distance.py:1-174]()`

---

## 4. DWARF Policy & Abstract Origin Handling

Function and variable discovery relies heavily on DWARF structural integrity. GCC and Clang optimize functions that are both inlined and emitted out-of-line by splitting them into an abstract instance root (`DW_AT_name` + `DW_AT_inline`, lacking a `low_pc`) and a concrete out-of-line instance (`DW_AT_low_pc`, linked via `DW_AT_abstract_origin`).

DecBench governs this behavior using an opt-in environment policy managed by `dwarf_follow_abstract_origin`:

```python
def dwarf_follow_abstract_origin() -> bool:
    """Whether the function-discovery DWARF walk chases ``DW_AT_abstract_origin`` in C."""
    return os.environ.get("DECBENCH_DWARF_ABSTRACT_ORIGIN") == "1"
```

- **Default State (`OFF`)**: Preserves bit-identical historical scoreboards by avoiding shifts in DWARF owner sets.
- **Opt-In State (`DECBENCH_DWARF_ABSTRACT_ORIGIN=1`)**: Enables traversal of `DW_AT_abstract_origin` pointers in C translation units, recovering hidden out-of-line bodies (such as zlib's `gz_read` or bzip2's `BZ2_bzWriteOpen`) and increasing source function recovery yields significantly across optimized corpora.

Sources: `[decbench/utils/dwarf_policy.py:1-50]`, `[tests/test_dwarf_abstract_origin.py:1-103]()`

---

# Page: Recompilation Bytematch

# Recompilation Bytematch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/metrics/byte_match.py](decbench/metrics/byte_match.py)
- [decbench/metrics/fixup.py](decbench/metrics/fixup.py)
- [decbench/utils/native_code.py](decbench/utils/native_code.py)
- [tests/test_arm_thumb_extraction.py](tests/test_arm_thumb_extraction.py)
- [tests/test_byte_match_fixup_policy.py](tests/test_byte_match_fixup_policy.py)
- [tests/test_recompiler_arch.py](tests/test_recompiler_arch.py)

</details>



## Purpose and Scope
The Recompilation Bytematch metric evaluates decompilation correctness by testing whether decompiled C code can be recompiled back into machine code that matches the original binary's assembly. Because decompiler output naturally suffers from non-compiling pseudo-types, missing headers, and linker-dependent relocations, this pass applies a rigorous compilability fixup pass, re-invokes the toolchain, normalizes assembly instructions via Capstone, and performs disassembly-level diffing. 

This page details the implementation found in `decbench/metrics/byte_match.py` and `decbench/metrics/fixup.py`, covering the fixup heuristics, Capstone operand normalization, Jaccard/edit-distance scoring, and ARM/Thumb state handling.

Sources: [decbench/metrics/byte_match.py:1-7](), [decbench/metrics/fixup.py:1-48]()

---

## 1. Bytematch Architecture & Pipeline

The Bytematch metric executes a multi-stage transformation pipeline on function decompilations before producing a normalized score. The process bridges high-level decompiled C strings to low-level assembly similarity metrics.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Evaluation Space"]
        DecompiledCode["Decompiled C Function"]
        ScoreOutput["Byte-Match Jaccard Score & Distance"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FixupPass["decbench.metrics.fixup.compile_with_fixup"]
        CompilerInvoker["decbench.metrics.fixup._gcc_compile"]
        Disassembler["decbench.metrics.byte_match._disassemble_bytes"]
        Normalizer["decbench.metrics.byte_match._normalize_operands"]
        DiffEngine["decbench.metrics.byte_match._compute_jaccard_similarity"]
        MetricClass["decbench.metrics.byte_match.ByteMatchMetric"]
    end

    DecompiledCode --> MetricClass
    MetricClass --> FixupPass
    FixupPass --> CompilerInvoker
    CompilerInvoker --> Disassembler
    Disassembler --> Normalizer
    Normalizer --> DiffEngine
    DiffEngine --> ScoreOutput
```
*Figure 1: Bridge from Natural Language evaluation concepts to concrete DecBench code entities.*

Sources: [decbench/metrics/byte_match.py:210-214](), [decbench/metrics/fixup.py:1-48]()

---

## 2. Compilability Fixup Pass (`fixup.py`)

Decompiler outputs frequently fail to compile out-of-the-box due to backend-specific quirks (e.g., Ghidra's `undefined4`, angr's symbol version tags like `GLIBC_2.2.5::stderr`, or Binary Ninja's pointer arithmetic notations). `compile_with_fixup` bridges this gap using a four-step strategy to maximize compilation without altering semantic logic:

1. **Token Sanitization**: Removes constructs unacceptable to standard C compilers (such as `NS::id` version names, `@ reg` annotations, `u>>` shift operators, and Ghidra sub-piece reads like `x._4_4_`) via `_sub_outside_strings` `[decbench/metrics/fixup.py:99-108]()`.
2. **Minimal Includes**: Injects strictly minimal headers (`<stdint.h>` and `<stddef.h>`) rather than full standard library headers to prevent type redefinition collisions with the decompiler's own internal `typedef struct FILE {}` structures `[decbench/metrics/fixup.py:111]()`.
3. **Diagnostic-Driven Self-Repair**: Iteratively compiles the source with GCC, parses diagnostic outputs (`_DIAGNOSTIC_LINE`), and injects missing prototypes, width-matched typedefs, or global declarations on demand `[decbench/metrics/fixup.py:91-96]()`.
4. **Positional Edits**: Applies bottom-up source rewrites for diagnostics lacking explicit identifiers (e.g., untyped void dereferences or brace-init assignments).

```mermaid
graph TD
    InputC["Raw Decompiled C"] --> Sanitizer["Token Sanitization"]
    Sanitizer --> Includes["Inject Minimal Headers"]
    Includes --> CompileLoop["GCC Compilation Attempt"]
    CompileLoop --> CheckPass{"Compiles Successfully?"}
    CheckPass -->|Yes| OutputObj["Compiled Object File"]
    CheckPass -->|No| ParseDiag["Parse GCC Diagnostics"]
    ParseDiag --> InjectDecls["Inject Missing Prototypes/Types"]
    InjectDecls --> CompileLoop
```
*Figure 2: Execution flow of `compile_with_fixup` handling compilation errors iteratively.*

Sources: [decbench/metrics/fixup.py:1-48](), [decbench/metrics/fixup.py:99-111]()

---

## 3. Assembly Normalization & Disassembly Diffing (`byte_match.py`)

Once an object file is successfully compiled, its machine code must be compared against the original binary's assembly. Because single-function recompilation targets lack original linking offsets and relocation tables, raw binary comparisons fail. `ByteMatchMetric` solves this via instruction-level Capstone disassembly and operand normalization.

### Disassembly and Normalization Functions
* `_disassemble_bytes`: Disassembles raw bytes into mnemonic strings using Capstone, filtering out alignment padding (`nop` instructions) and x86-64 AL-zeroing prelude artifacts (`mov eax, 0`, `xor eax, exec`) `[decbench/metrics/byte_match.py:108-147]()`.
* `_normalize_operands`: Replaces layout- and linker-dependent values (such as branch targets, `jmp`, `call`, `adrp`, and RIP/PC-relative displacements like `[rip+0x1234]`) with stable placeholders (`X`) `[decbench/metrics/byte_match.py:93-105]()`.
* `_compute_jaccard_similarity`: Computes line-level Jaccard similarity and absolute changed-line counts using `diff_match_patch` or falls back to set-based intersection over union `[decbench/metrics/byte_match.py:154-208]()`.

```mermaid
graph TD
    RawBytes["Raw Function Bytes"] --> CapstoneDec["Capstone Disassembler: _disassemble_bytes"]
    CapstoneDec --> FilterNops["Filter NOPs & Prologue Artifacts"]
    FilterNops --> NormOperands["Normalize Branch & PC-Rel Operands: _normalize_operands"]
    NormOperands --> DiffEngine["Line-Level Diff: _compute_jaccard_similarity"]
    DiffEngine --> MetricResult["Jaccard Similarity & Edit Distance"]
```
*Figure 3: Disassembly normalization pipeline in `byte_match.py`.*

Sources: [decbench/metrics/byte_match.py:93-208]()

---

## 4. ARM/Thumb Handling & Cross-Architecture Execution

### ARM/Thumb State Handling
ARM ELF binaries encode Thumb execution state in bit 0 of `STT_FUNC` symbol values (e.g., a function starting at `0x08000001` actually begins at `0x08000000` in Thumb mode). Ignoring this marker causes misalignment during byte extraction and Capstone decoding errors. DecBench accounts for this via:
* `entry_address_candidates` and `_normalize_ranges` in `decbench/utils/native_code.py` which mask bit 0 (`& ~1`) for ARM architectures `[decbench/utils/native_code.py:73-107]()`.
* `elf_function_is_thumb` and `capstone_arch_mode` to correctly configure Capstone for Thumb vs. A32 modes `[tests/test_arm_thumb_extraction.py:152-165]()`.

### Cross-Architecture Recompilation
When evaluating binaries whose target architecture differs from the host machine (e.g., evaluating AArch64 binaries on an x86_64 runner), `recompiler_for` selects the appropriate cross-compiler toolchain (e.g., `aarch64-linux-gnu-gcc` or `x86_64-w64-mingw32-gcc`) rather than failing or silently miscompiling `[tests/test_recompiler_arch.py:13-59]()`.

Sources: [tests/test_arm_thumb_extraction.py:1-180](), [tests/test_recompiler_arch.py:1-59](), [decbench/utils/native_code.py:73-107]()

---

# Page: Datasets & Corpus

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

# Page: Project Recipes

# Project Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [docker/compile.Dockerfile](docker/compile.Dockerfile)
- [projects/cpp/disabled/README.md](projects/cpp/disabled/README.md)
- [projects/cpp/disabled/leveldb.toml](projects/cpp/disabled/leveldb.toml)
- [projects/cps/disabled/README.md](projects/cps/disabled/README.md)
- [projects/malware/README.md](projects/malware/README.md)
- [projects/sailr/libacl.toml](projects/sailr/libacl.toml)
- [scripts/compile_all.py](scripts/compile_all.py)
- [tests/test_compile_all_driver.py](tests/test_compile_all_driver.py)
- [tests/test_corpus_target.py](tests/test_corpus_target.py)

</details>



## Purpose and Scope

This page details the project recipes system in DecBench, which defines how source code corpora are fetched, configured, built, and prepared for decompilation and evaluation. Project recipes live as declarative configuration files under the `projects/` directory. They specify remote sources, build commands, optimization levels, compilation flags, and functional labels. 

The configuration architecture supports four distinct corpora—`sailr`, `cps`, `cpp`, and `malware`—alongside dedicated isolation patterns for experimental or hazardous targets.

Sources: [scripts/compile_all.py:30-35](), [projects/cpp/disabled/leveldb.toml:1-15]()

---

## TOML Project Schema & Configuration Fields

Each benchmark target is defined by a TOML configuration file parsed into project models. The schema controls metadata, remote retrieval, build phases, categorization labels, and compilation parameters.

### Schema Fields Overview
- **`name` & `version`**: Identifies the benchmark target and version string [projects/cpp/disabled/leveldb.toml:16-17]().
- **`source_remote` & `remote_type`**: Specifies the retrieval location (e.g., Git repository or release tarball) and type (`git`, `tar`) [projects/cpp/disabled/leveldb.toml:19-20]().
- **`package_dir` & `source_dir`**: Defines the extraction container directory and the working path where compilation commands execute [projects/sailr/libacl.toml:17-18]().
- **`post_download_cmds`**: Shell commands executed immediately after fetching the remote source.
- **`pre_make_cmds`**: Configuration or generation commands (e.g., `./configure`, `cmake`) executed prior to building [projects/cpp/disabled/leveldb.toml:45-47]().
- **`make_cmd`**: The core build command invoked to compile the project [projects/cpp/disabled/leveldb.toml:58]().
- **`labels`**: Taxonomic tags indicating corpus membership, library status, or domain (e.g., `["sailr", "library", "security"]`) [projects/sailr/libacl.toml:25]().
- **`compilation` block**: Configures optimization levels (`OptimizationLevel`), base compiler flags (`base_flags`), and C/C++ compilers (`c_compiler`, `cpp_compiler`) [projects/cpp/disabled/leveldb.toml:62-70]().

```mermaid
graph TD
    ProjectTOMLS["Project TOML File"] -->|"Project.from_toml"| ProjectModel["Project Model"]
    ProjectModel --> Meta["Metadata & Remote"]
    ProjectModel --> BuildCmds["Build Commands (pre_make_cmds, make_cmd)"]
    ProjectModel --> CompConfig["CompilationConfig (OptimizationLevel, base_flags, c_compiler)"]
    
    sub:compile_project["compile_project()"] --> CompConfig
    sub:compile_project --> BuildCmds
    
    Sources: ["scripts/compile_all.py:99-101", "projects/cpp/disabled/leveldb.toml:16-70"]
```

Sources: [scripts/compile_all.py:99-101](), [projects/sailr/libacl.toml:9-30](), [projects/cpp/disabled/leveldb.toml:16-70]()

---

## Corpus Taxonomy

DecBench organizes targets into four functional corpora located under the `projects/` directory:

1. **`sailr`**: Standard C utilities and libraries. These represent conventional Unix tools and libraries (e.g., `libacl`) compiled natively or cross-compiled under standard POSIX build rules [projects/sailr/libacl.toml:1-25]().
2. **`cps`**: Cyber-Physical Systems and embedded targets. These projects cross-compile for ARM Cortex-M or ARM-based microcontrollers using bare-metal toolchains.
3. **`cpp`**: Experimental C++ targets. These examine object-oriented features, virtual method tables, and template instantiations [projects/cpp/disabled/leveldb.toml:1-15]().
4. **`malware`**: Real-world malware samples sourced from theZoo repository. They are compiled under strict isolation for static decompilation analysis [projects/malware/README.md:1-34]().

```mermaid
graph TD
    RootProjects["projects/"] --> Sailr["sailr/ (Standard C Libraries/Tools)"]
    RootProjects --> CPS["cps/ (Embedded ARM Firmware)"]
    RootProjects --> CPP["cpp/ (Experimental C++ Targets)"]
    RootProjects --> Malware["malware/ (Isolated theZoo Samples)"]
    
    Sailr --> LibAcl["libacl.toml"]
    CPP --> LevelDBDisabled["disabled/leveldb.toml"]
    
    Sources: ["scripts/compile_all.py:30-35", "projects/cpp/disabled/leveldb.toml:16-60", "projects/malware/README.md:30-44"]
```

Sources: [scripts/compile_all.py:30-35](), [projects/cpp/disabled/leveldb.toml:1-15](), [projects/malware/README.md:1-44]()

---

## Disabled Targets & Experimental Gating

Targets that are experimental or require special operational guardrails are housed within `disabled/` subdirectories (e.g., `projects/cpp/disabled/` and `projects/cps/disabled/`) [projects/cpp/disabled/README.md:1-15](), [projects/cps/disabled/README.md:1-10]().

### C++ Experimental Gating (`projects/cpp/disabled/`)
- C++ support is experimental due to method-name collisions (unqualified DWARF naming maps multiple overloaded or same-named methods to a single key, reducing absolute GED comparability) [projects/cpp/disabled/README.md:15-35]().
- Dataset export paths and Joern frontends require specialized handling for `.ii` preprocessed files [projects/cpp/disabled/README.md:35-40]().

### CPS Firmware Gating (`projects/cps/disabled/`)
- Large complex autopilots like `ardupilot` and `px4-autopilot` are isolated because they involve massive C++ TUs that have not been fully processed through standard automation pipelines [projects/cps/disabled/README.md:20-30]().

Sources: [projects/cpp/disabled/README.md:1-55](), [projects/cps/disabled/README.md:1-30]()

---

## Compilation Orchestration & Containerization

The compilation stage transforms project recipes into executable binaries and preprocessed artifacts (`.i` or `.ii`). This is managed by `scripts/compile_all.py` and containerized via `docker/compile.Dockerfile` [docker/compile.Dockerfile:1-13](), [scripts/compile_all.py:1-15]().

### Build-Verification Driver (`scripts/compile_all.py`)
- Gathers all TOML configurations from `PROJECT_DIRS` [scripts/compile_all.py:30-42]().
- Determines build tasks based on declared optimization levels (`OptimizationLevel`) [scripts/compile_all.py:85-91]().
- Executes parallel worker tasks using `ProcessPoolExecutor` with a `spawn` context to compile project optimization pairs (`_build_one`) [scripts/compile_all.py:94-132]().
- Counts generated linked binaries via magic number verification (`_is_linked_image`) and preprocessed units (`_count_outputs`) [scripts/compile_all.py:45-83]().

```mermaid
graph TD
    Main["compile_all.py main()"] --> Gather["gather_tomls()"]
    Gather --> BuildTasks["build_tasks()"]
    BuildTasks --> Pool["ProcessPoolExecutor"]
    Pool --> Worker["_build_one()"]
    Worker --> CompileProj["compile_project()"]
    CompileProj --> CountOutputs["_count_outputs()"]
    CountOutputs --> Report["compile_report.json"]
    
    Sources: ["scripts/compile_all.py:38-132", "scripts/compile_all.py:153-157"]
```

### Isolation and Environment Overrides
- **Malware Containment**: Malware recipes set `is_malware = true`, which halts execution unless running inside the container (`/.dockerenv`) or overridden explicitly [projects/malware/README.md:9-20]().
- **Corpus Retargeting**: Environment variables like `DECBENCH_CC` and `DECBENCH_TARGET_ARCH` allow bulk retargeting of compilation parameters across the corpus without editing individual TOML files [tests/test_corpus_target.py:25-42]().

Sources: [docker/compile.Dockerfile:1-38](), [scripts/compile_all.py:1-186](), [tests/test_corpus_target.py:1-52](), [projects/malware/README.md:1-25]()

---

# Page: Presets, Subsets & Sample-Set

# Presets, Subsets & Sample-Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/pipeline/compile.py](decbench/pipeline/compile.py)
- [decbench/scoring/datasets.py](decbench/scoring/datasets.py)
- [decbench/scoring/subset.py](decbench/scoring/subset.py)
- [scripts/compute_dataset_info.py](scripts/compute_dataset_info.py)
- [scripts/export_sample_set.py](scripts/export_sample_set.py)
- [tests/test_corpus_arch.py](tests/test_corpus_arch.py)
- [tests/test_datasets.py](tests/test_datasets.py)

</details>



## Purpose and Scope
DecBench evaluates thousands of functions across varied compilers, optimization levels, and target architectures. To prevent scoreboard noise and manage the computational expense of running heavy LLM-based decompiler agents, the codebase provides curated dataset presets, statistical subsetting for large functions, and a deterministic sample-set export mechanism. This page details the implementation of these selectors, the underlying statistical models for size distributions, and the data flows required to freeze subsets into version-controlled manifests.

---

## 1. Curated Dataset Presets

Rather than exposing dozens of manual label and binary toggles on the reporting interface, DecBench categorizes every `:class:`FunctionRecord`` [decbench/models/function_data.py]() into one or more fixed, meaningful views via `decbench/scoring/datasets.py` [decbench/scoring/datasets.py:1-36]().

The core presets defined in `PRESETS` are [decbench/scoring/datasets.py:80-86]():
* **`unoptimized`**: Restrictive view containing only `O0` functions to surface simple structural correctness without optimization noise [decbench/scoring/datasets.py:8-9](). This is the default view on the report UI [decbench/scoring/datasets.py:9]().
* **`optimized`**: Optimized functions built *without* function inlining (`O2-noinline`) [decbench/scoring/datasets.py:10-13](). Inlining destroys function boundaries and introduces outlier noise, making non-inlined optimized builds the standard performance axis.
* **`inlined`**: Optimized functions built *with* default compiler inlining (`plain O2`) [decbench/scoring/datasets.py:13]().
* **`large`**: The upper tail of the function size bell curve (`mean + k·std` over decompiled line counts) restricted to `O2-noinline` builds [decbench/scoring/datasets.py:14-16](). These represent genuinely difficult decompilation targets.
* **`sample-set`**: A representative slice of ~250 functions drawn via seeded random selection [decbench/scoring/datasets.py:17-23](). It is spread evenly across project categories and optimization levels, guaranteeing at most one function per binary when sufficient binaries exist [decbench/scoring/datasets.py:19-21]().

```mermaid
graph TD
    A["FunctionData"] --> B["assign_datasets()"]
    B --> C["unoptimized: O0"]
    B --> D["optimized: O2-noinline"]
    B --> E["inlined: O2"]
    B --> F["large: O2-noinline & Size >= Threshold"]
    B --> G["sample-set: Seeded Even Draw across Categories"]

    subgraph "decbench/scoring/datasets.py"
    B
    end
```
*Sources: [decbench/scoring/datasets.py:1-36](), [decbench/scoring/datasets.py:80-86]()*

---

## 2. Statistical Subsetting & Size Distribution

The `decbench/scoring/subset.py` module manages large-function subsetting [decbench/scoring/subset.py:1-10](). Size is defined as `:attr:`FunctionRecord.size``, representing the representative decompiled line count [decbench/scoring/subset.py:9]().

### Size Distribution Statistics
The function `size_distribution()` aggregates dataset-wide metrics including population mean, standard population deviation ($\sigma$), min, max, and linear-interpolation percentiles (`p50`, `p75`, `p90`, `p95`, `p99`) [decbench/scoring/subset.py:55-94]().

```python
# Conceptual extraction from decbench/scoring/subset.py
def size_distribution(function_data: FunctionData) -> dict:
    ...
```

### Subset Manifests
Selected subsets are serialized using the `SubsetManifest` Pydantic model [decbench/scoring/subset.py:97-120]():
* **`method`**: Selection criterion, typically `'std'` or `'percentile'` [decbench/scoring/subset.py:100]().
* **`k`**: Parameter scaling factor (e.g., standard deviation multiplier or target percentile) [decbench/scoring/subset.py:101]().
* **`threshold`**: Concrete numeric size cutoff [decbench/scoring/subset.py:102]().
* **`functions`**: List of dictionaries tracking `{project, opt, binary, function}` [decbench/scoring/subset.py:103-106]().

Filtering operations via `filter_function_data()` prune entire `BinaryGroup` entities that retain no matching functions, allowing scoreboards and HTML reports to be recomputed independently [decbench/scoring/subset.py:168-199]().

```mermaid
graph TD
    A["FunctionData"] --> B["size_distribution()"]
    B --> C["compute_large_subset()"]
    C --> D["SubsetManifest"]
    D --> E["filter_function_data()"]
    E --> F["Filtered FunctionData"]

    subgraph "decbench/scoring/subset.py"
    B
    C
    D
    E
    end
```
*Sources: [decbench/scoring/subset.py:1-202]()*

---

## 3. Sample-Set Export and Seeding

Because expensive LLM-based decompiler agents (such as Claude Code or Codex backends) cannot economically process the full corpus, the `sample-set` preset must be frozen onto disk via `scripts/export_sample_set.py` [scripts/export_sample_set.py:1-47]().

### Selection Mechanics & Evenness
The sampling algorithm implemented in `decbench/scoring/datasets.py` ensures evenness across two distinct axes:
1. **Projects**: Candidates are grouped by project and drawn round-robin to ensure no single project dominates the evaluation slice [decbench/scoring/datasets.py:155-158]().
2. **Binaries**: A strict primary pass ensures *at most one function is selected per compiled binary* [decbench/scoring/datasets.py:159-163](). A secondary fallback pass relaxes this constraint only if total available binaries are insufficient to satisfy the requested quota [decbench/scoring/datasets.py:163-164]().

### Seed Resolution
The random number generator relies on a deterministic seed resolved in priority order: explicit function arguments, the `DECBENCH_SAMPLE_SEED` environment variable, the legacy fallback `DECBENCH_TINY_SEED`, or the default constant `DEFAULT_SAMPLE_SEED = 1337` [decbench/scoring/datasets.py:62-77]().

### Handling Unscoreable Phantoms
Corpora frequently contain relabel-duplicate phantom rows (e.g., CRT or TLS callback stubs named differently across decompiler styles) that carry no metric values (`values == {}`) [decbench/scoring/datasets.py:123-135](). The sampler evaluates `_scoreable()` *during the draw* [decbench/scoring/datasets.py:136-141]() rather than by pre-filtering candidates. This ensures that skipping an unscoreable record advances the shuffle index without disrupting the remaining deterministic draws [decbench/scoring/datasets.py:136-141]().

```mermaid
graph TD
    A["function_results.json"] --> B["export_sample_set.py"]
    B --> C["collect_sample_set()"]
    C --> D["assign_datasets(seed=1337)"]
    D --> E["_scoreable() Filter"]
    E --> F["sample_set_manifest.json"]

    subgraph "scripts/export_sample_set.py"
    B
    C
    end

    subgraph "decbench/scoring/datasets.py"
    D
    E
    end
```
*Sources: [decbench/scoring/datasets.py:62-141](), [scripts/export_sample_set.py:1-125]()*

---

## 4. Architecture and Difficulty Labeling

To categorize target binaries across diverse hardware configurations, DecBench inspects both project metadata labels and actual compiled ELF/PE machine headers.

### ARM Target Detection
The helper `_is_arm()` evaluates whether a `BinaryGroup` targets an ARM architecture [decbench/scoring/datasets.py:96-101](). It prioritizes measured machine architectures (`group.arch`) over legacy string label heuristics (`group.labels`) [tests/test_corpus_arch.py:32-51]():
* **Measured Arch**: Matches against explicit strings like `"arm"` or `"aarch64"` [decbench/scoring/datasets.py:98-99]().
* **Label Fallback**: Scans binary labels for tags such as `"cps"`, `"armv7"`, or `"cortex-*"` [decbench/scoring/datasets.py:100-101]().

```mermaid
graph TD
    A["BinaryGroup"] --> B{"group.arch set?"}
    B -- Yes --> C{"group.arch in _ARM_ARCHES?"}
    B -- No --> D{"group.labels match _ARM_LABELS?"}
    C --> E["Returns True/False"]
    D --> E

    subgraph "decbench/scoring/datasets.py"
    B
    C
    D
    E
    end
```
*Sources: [decbench/scoring/datasets.py:96-101](), [tests/test_corpus_arch.py:32-51]()*

---

# Page: Dataset Publishing

# Dataset Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/publish/__init__.py](decbench/publish/__init__.py)
- [decbench/publish/cfg_export.py](decbench/publish/cfg_export.py)
- [docs/dataset-publishing.md](docs/dataset-publishing.md)
- [scripts/publish_dataset.py](scripts/publish_dataset.py)
- [tests/test_cfg_export.py](tests/test_cfg_export.py)

</details>



The purpose of this page is to document the dataset publishing pipeline (`decbench/publish/`) [decbench/publish/__init__.py:3-20] and its execution contract (`docs/dataset-publishing.md:1-10`), which packages a completed DecBench results tree into the HuggingFace dataset repository (`noelo-lab/decbench-dataset`) [docs/dataset-publishing.md:15-17].

---

## 1. Published Repository Layout

The dataset publisher transforms a local results directory (such as `results/full_run`) into a standardized layout ready for distribution via Git LFS [docs/dataset-publishing.md:15-19]. 

```
decbench-dataset/
├── README.md                       # HF dataset card (YAML front-matter) + usage
├── dataset.toml                    # top-level index of configs + dataset metadata
├── configs/
│   ├── sample-set/manifest.json          # per-config download manifest
│   ├── sample-set/function_results.json  # scores filtered to this config's functions
│   ├── large/manifest.json               # score/manifest pairs for large, unoptimized,
│   └── large/function_results.json       # optimized, and inlined corpora
├── binaries/<opt>/<project>/<file>            # compiled binary (real filename)
├── sources/<project>/<tu>.c                   # header-stripped project source, dedup by hash
├── pipeline_data/
│   └── source_cfgs/<opt>/<project>/<stem>.json   # serialized function node-link CFGs
└── results/
    ├── function_results.json       # master per-function scores (all decompilers)
    ├── scoreboard.toml             # aggregate leaderboard copied verbatim
    └── <decompiler>/<opt>/<project>/<stem>.c   # decompiled C (+ sibling .toml)
```

Sources: `docs/dataset-publishing.md:40-62`, `decbench/publish/__init__.py:1-20`

---

## 2. Publisher Core & Decompiler Exclusions

The publisher package consists of `layout.py` and `cfg_export.py`, driven by `scripts/publish_dataset.py` [decbench/publish/__init__.py:17-20]. It operates idempotently by checking destination file size and modification criteria [docs/dataset-publishing.md:71-74].

Decompiler exclusions are handled through `layout.EXCLUDED_DECOMPILERS` (defaulting to `("ventris",)`) [docs/dataset-publishing.md:76-88]. `ventris` (submitted by RevEng.AI) requires that decompiled artifacts remain private, while keeping scores visible [docs/dataset-publishing.md:89-96]. The publisher strips excluded backends from `FunctionData` before writing any code artifacts or manifests [docs/dataset-publishing.md:76-88].

```mermaid
graph TD
    A["ResultsRoot (results/full_run)"] --> B["decbench.models.function_data.FunctionData.from_json"]
    B --> C["decbench.publish.layout.load_dataset"]
    C --> D["decbench.scoring.datasets.assign_datasets"]
    D --> E["decbench.publish.layout.copy_artifacts"]
    E --> F["decbench.publish.cfg_export.export_all_cfgs"]
    F --> G["decbench.publish.layout.write_manifests_and_index"]
    G --> H["HFDatasetRepo (decbench-dataset)"]
    
    style A stroke:#000,stroke-width:1px
    style H stroke:#000,stroke-width:1px
```
Sources: `docs/dataset-publishing.md:68-122`, `scripts/publish_dataset.py:105-175`

---

## 3. Source-CFG Serialization & Export (`cfg_export.py`)

The GED metric relies on directed graph isomorphism and topological comparison of function Control Flow Graphs (CFGs) [decbench/publish/cfg_export.py:1-17]. To enable offline GED reproduction, `decbench/publish/cfg_export.py` exports the precise `function -> CFG` mapping consumed during evaluation [decbench/publish/cfg_export.py:6-18].

### Translation Unit (TU) Aware Resolution and decbench#50
Early implementations suffered from a critical bug (`decbench#50`), where a project-wide, name-keyed, last-writer-wins union overwrote defining translation unit bodies with declaration-only stubs (single `Nop` blocks emitted by Joern) [decbench/publish/cfg_export.py:19-24, tests/test_cfg_export.py:1-7]. The current publisher resolves sources per translation unit using `decbench.utils.cfg.resolved_source_for_binary` [decbench/publish/cfg_export.py:10-13]:

1. The function's DWARF declaration-file TU wins.
2. Binary-stem convention fallback follows.
3. Cross-TU fallback applies if needed, rejecting empty prototypes when a real body exists [decbench/publish/cfg_export.py:10-13].

Parses are deduplicated by stripped-content hash using `_stripped_sha` [decbench/publish/cfg_export.py:26-29, 150-153].

```mermaid
graph TD
    I["ProjectSourceFile (.i)"] --> S["decbench.publish.cfg_export._stripped_sha"]
    S --> P["decbench.utils.cfg.extract_cfgs_from_source"]
    P --> R["decbench.publish.cfg_export.relabel_cfg"]
    R --> J["SerializedCFGJSON (<stem>.json)"]
    J --> RB["decbench.publish.cfg_export.rebuild_cfg"]
    RB --> G["decbench.metrics.ged.GEDMetric"]

    style I stroke:#000,stroke-width:1px
    style G stroke:#000,stroke-width:1px
```
Sources: `decbench/publish/cfg_export.py:1-30`, `tests/test_cfg_export.py:1-133`

---

## 4. Key Functions and Classes

The dataset publishing module exposes core primitives utilized by the CLI driver (`scripts/publish_dataset.py`) [scripts/publish_dataset.py:24-32]:

* `decbench.publish.layout.load_dataset`: Loads `function_results.json` into memory and enforces decompiler exclusion policies [docs/dataset-publishing.md:76-88, 98-100].
* `decbench.publish.layout.copy_artifacts`: Copies binaries, stripped sources, and decompiled outputs into the dataset repo structure [docs/dataset-publishing.md:106-121].
* `decbench.publish.cfg_export.export_all_cfgs`: Computes and serializes source CFGs across selected projects and optimization levels [scripts/publish_dataset.py:150-161].
* `decbench.publish.cfg_export.relabel_cfg`: Converts a `networkx.DiGraph` into stable `0..n-1` integer nodes, returning node lists, adjacency edges, entry/exit indicators, and degeneracy flags [decbench/publish/cfg_export.py:109-125].
* `decbench.publish.cfg_export.rebuild_cfg`: Reconstructs a `networkx.DiGraph` containing `CfgNode` elements equipped with entry/exit roles and `RealStatement` markers for offline GED validation [decbench/publish/cfg_export.py:67-148].

Sources: `decbench/publish/cfg_export.py:67-148`, `docs/dataset-publishing.md:68-122`, `scripts/publish_dataset.py:24-175`

---

# Page: External Evaluation Kit

# External Evaluation Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [decbench/evalkit/__init__.py](decbench/evalkit/__init__.py)
- [decbench/evalkit/export.py](decbench/evalkit/export.py)
- [decbench/evalkit/kit_package.py](decbench/evalkit/kit_package.py)
- [decbench/evalkit/templates.py](decbench/evalkit/templates.py)
- [decbench/rendering/content/about.md](decbench/rendering/content/about.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_evalkit.py](tests/test_evalkit.py)

</details>



The External Evaluation Kit provides a secure, privacy-preserving workflow for evaluating closed-source, proprietary, or commercial decompiler submissions against DecBench's frozen sample-set dataset [decbench/evalkit/__init__.py:1-16](). By separating the evaluation environment from the decompiler runtime, tool developers can participate in the living benchmark without open-sourcing their implementations or exposing tool internals [README.md:73-81]().

The workflow operates across three distinct legs managed by maintainers and contributors:
1. **Export**: Maintainers generate a self-contained evaluation kit containing stripped and anonymized binaries alongside a cryptographic manifest (`functions.json`) [decbench/evalkit/__init__.py:5-9]().
2. **Package**: Contributors run the standalone validation script (`package.py`) locally on their decompilation outputs to verify address mapping and package a submission archive (`results.zip`) [decbench/evalkit/__init__.py:10-12]().
3. **Ingest**: Maintainers ingest the validated archive back into the results tree, performing address re-resolution and checkpoint updates [decbench/evalkit/__init__.py:13-16]().

```
Title: External Evaluation Kit Architecture Flow
graph TD
    ExportCmd["decbench.evalkit.export:export_kit"] --> KitFiles["Blinded Binaries & functions.json"]
    KitFiles --> PackagePy["decbench.evalkit.kit_package:validate_and_package"]
    PackagePy --> ResultsZip["results.zip"]
    ResultsZip --> IngestCmd["decbench.evalkit.ingest:ingest_submission"]
    IngestCmd --> Scoreboard["Scoreboard & Checkpoints"]
```
Sources: `decbench/evalkit/__init__.py:1-16]`, `decbench/evalkit/export.py:1-12]`, `decbench/evalkit/kit_package.py:103-110]`

---

## 5.1 Kit Export & Packaging

The export phase transforms a compiled results tree into a blind-test distribution package [decbench/evalkit/export.py:1-12](). The `export_kit` function discovers target functions from the benchmark manifest, copies and strips target binaries using GNU `strip` to remove symbol tables, comments, and build IDs, and assigns neutral anonymized names (e.g., `bin_000.elf`) [decbench/evalkit/export.py:156-178](). 

A manifest fingerprint is embedded to detect subsequent dataset drifts during ingestion [decbench/evalkit/export.py:140-154](). The resulting kit packages all necessary assets alongside a standalone, dependency-free validation script (`package.py`) [decbench/evalkit/kit_package.py:1-19](). Contributors execute `package.py` locally to validate their whole-binary `.c` outputs against `functions.json` prior to submission [decbench/evalkit/kit_package.py:103-110]().

```
Title: Kit Export and Packaging Pipeline
graph TD
    TreeSource["Results Tree & Manifest"] --> ExportEngine["decbench.evalkit.export:export_kit"]
    ExportEngine --> StripBinaries["Binary Stripping & Anonymization"]
    StripBinaries --> ManifestGen["functions.json Manifest Generation"]
    ManifestGen --> KitBundle["Eval Kit Directory & ZIP"]
    KitBundle --> ContributorPackage["decbench.evalkit.kit_package:validate_and_package"]
    ContributorPackage --> OutputZip["results.zip"]
```
Sources: `decbench/evalkit/export.py:1-178]`, `decbench/evalkit/kit_package.py:1-110]`

For details, see [Kit Export & Packaging](#5.1).

---

## 5.2 Submission Ingestion

Once a contributor returns `results.zip`, maintainers process the archive using the ingestion pipeline [decbench/evalkit/__init__.py:13-16]() (`ingest_submission`). This component verifies the integrity of the archive structure against the manifest fingerprint, maps anonymous filenames back to original project structures, and performs DWARF-backed address resolution to align decompiled functions with ground truth [tests/test_evalkit.py:8-11]().

Ingestion handles address space translations, manages function collision conflicts, updates intermediate evaluation checkpoints, and integrates the closed-source results into the score aggregates without requiring access to the decompiler's source code [tests/test_evalkit.py:8-11]().

```
Title: Submission Ingestion Workflow
graph TD
    SubmittedZip["results.zip"] --> IngestEngine["decbench.evalkit.ingest:ingest_submission"]
    IngestEngine --> ArchiveVerify["Archive Verification & Check"]
    ArchiveVerify --> DWARFRelabel["DWARF Relabeling & Address Resolution"]
    DWARFRelabel --> CheckpointUpdate["Checkpoint & Scoreboard Update"]
```
Sources: `decbench/evalkit/__init__.py:13-16]`, `tests/test_evalkit.py:8-11]`

For details, see [Submission Ingestion](#5.2).

---

# Page: Kit Export & Packaging

# Kit Export & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/decompilers/external.py](decbench/decompilers/external.py)
- [decbench/evalkit/__init__.py](decbench/evalkit/__init__.py)
- [decbench/evalkit/export.py](decbench/evalkit/export.py)
- [decbench/evalkit/kit_package.py](decbench/evalkit/kit_package.py)
- [decbench/evalkit/templates.py](decbench/evalkit/templates.py)
- [site/data/snapshots/29-08-2026/aggregates.json](site/data/snapshots/29-08-2026/aggregates.json)
- [site/data/snapshots/29-08-2026/dataset.json](site/data/snapshots/29-08-2026/dataset.json)
- [snapshots/29-08-2026/aggregates.json](snapshots/29-08-2026/aggregates.json)
- [snapshots/29-08-2026/dataset.json](snapshots/29-08-2026/dataset.json)
- [snapshots/29-08-2026/meta.json](snapshots/29-08-2026/meta.json)

</details>



This page covers the technical implementation of **Section 5.1: Kit Export & Packaging** within the DecBench framework [decbench/evalkit/__init__.py:1-16](). The External Evaluation Kit subsystem allows closed-source, proprietary, or offline decompilers (as well as LLM coding agents evaluated on isolated runners) to participate in DecBench via a blinded export-package-ingest pipeline [decbench/decompilers/external.py:1-22](). Instead of DecBench executing the tool directly, maintainers export a frozen sample-set kit containing stripped and anonymized binaries, contributors run their decompilers locally against the kit, validate their outputs using a self-contained validation script, and return a compressed submission (`results.zip`) [decbench/evalkit/__init__.py:1-16]().

---

## 1. External Evaluation Kit Workflow & Architecture

The external evaluation lifecycle consists of three distinct legs:
1. **Export**: Maintainers invoke `export_kit` to materialize a frozen sample-set manifest into a blinded, self-contained directory containing target binaries, a `functions.json` manifest, documentation templates, and `package.py` [decbench/evalkit/__init__.py:1-16](), [decbench/evalkit/export.py:1-12]().
2. **Package**: Contributors run `package.py` locally. This script (`decbench/evalkit/kit_package.py`) verifies submission schemas, ensures correct per-binary `.c` file mapping, validates function address bindings against `functions.json`, de-anonymizes references, and packages the result into a clean `results.zip` [decbench/evalkit/__init__.py:1-16](), [decbench/evalkit/kit_package.py:1-107]().
3. **Ingest**: Maintainers ingest `results.zip` via `decbench evalkit ingest` to generate scoring columns on the leaderboard [decbench/evalkit/__init__.py:1-16]().

The following diagram illustrates the architecture bridging the system concepts to the underlying code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Export[("Kit Export Stage")]
        Package[("Contributor Packaging")]
        Ingest[("Submission Ingestion")]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ExpMod["decbench.evalkit.export:export_kit"]
        ResManifest["decbench.evalkit.export:_resolve_manifest"]
        StripBin["decbench.evalkit.export:_strip_into"]
        FpHash["decbench.evalkit.export.manifest_fingerprint"]
        PkgScript["decbench.evalkit.kit_package:validate_and_package"]
        NoDup["decbench.evalkit.kit_package:_no_dup_object_pairs"]
        IngMod["decbench.evalkit.ingest"]
    end

    Export --> ExpMod
    ExpMod --> ResManifest
    ExpMod --> StripBin
    ExpMod --> FpHash
    
    Package --> PkgScript
    PkgScript --> NoDup
    
    Ingest --> IngMod
```

**Sources:** `[decbench/evalkit/__init__.py:1-16]()`, `[decbench/evalkit/export.py:1-154]()`, `[decbench/evalkit/kit_package.py:35-107]()`

---

## 2. Export Mechanics (`export.py`)

The export process is driven by `decbench.evalkit.export`, which reads a dataset manifest and prepares the blinded environment [decbench/evalkit/export.py:1-12]().

### Manifest Resolution and Fingerprinting
The export runner maps abstract manifest entries to concrete binaries and DWARF address spaces using `_resolve_manifest` [decbench/evalkit/export.py:100-137](). It discovers binaries via `resolve.discover_binary` and extracts target addresses via `resolve.name_to_addr` [decbench/evalkit/export.py:121-126](). 

To prevent drift between the frozen manifest and the returned submission, `manifest_fingerprint` computes a stable SHA-256 hash over the sorted tuples of `(project, opt, binary, function)` [decbench/evalkit/export.py:140-154](). This fingerprint is stamped into the kit manifest.

### Binary Stripping and Anonymization
To ensure good-faith evaluation without leaking host-specific debug paths or build tools, `_strip_into` copies target binaries and executes binary reduction routines [decbench/evalkit/export.py:156-178]():
- Invokes GNU `strip` with `--strip-all` [decbench/evalkit/export.py:170]().
- For ELF targets, explicitly discards `.comment` and `.note.gnu.build-id` sections [decbench/evalkit/export.py:171-172]().
- Sets file permissions to `0o644` (non-executable), mitigating risks associated with malware corpora (e.g., theZoo samples present in the dataset) [decbench/evalkit/export.py:176-177](), [decbench/evalkit/templates.py:28-39]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BinResolve["Resolve Binary & DWARF Addrs"]
        Fingerprint["Compute Manifest Fingerprint"]
        Strip["Strip & Anonymize Binary Copy"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ResFn["decbench.evalkit.export:_resolve_manifest"]
        DiscBin["decbench.resolve.discover_binary"]
        NameAddr["decbench.resolve.name_to_addr"]
        FpFn["decbench.evalkit.export.manifest_fingerprint"]
        StripFn["decbench.evalkit.export:_strip_into"]
    end

    BinResolve --> ResFn
    ResFn --> DiscBin
    ResFn --> NameAddr
    Fingerprint --> FpFn
    Strip --> StripFn
```

**Sources:** `[decbench/evalkit/export.py:100-178]()`, `[decbench/evalkit/templates.py:28-39]()`

---

## 3. The `functions.json` Manifest Contract

The exported kit includes a `functions.json` manifest bifurcated into two primary blocks:
- **`public`**: Maps anonymized binary filenames (e.g., `bin_000.elf`) to arrays of target function addresses (`low_pc` virtual addresses encoded in headers) [decbench/evalkit/export.py:9-12](), [decbench/evalkit/kit_package.py:87-100]().
- **`private`**: Maps anonymized names back to original project and build attributes. This block is included so contributors can perform local static analysis or inspect provenance while maintaining blinded workflows [decbench/evalkit/templates.py:31-34]().

The helper function `_public_addrs` parses the public mapping into clean integer sets for validation [decbench/evalkit/kit_package.py:87-100]().

**Sources:** `[decbench/evalkit/export.py:9-12]()`, `[decbench/evalkit/kit_package.py:87-100]()`, `[decbench/evalkit/templates.py:31-34]()`

---

## 4. Contributor-Side Packaging & Validation (`package.py`)

Shipped as a standalone, zero-dependency script (`decbench/evalkit/kit_package.py`) inside the kit root, `package.py` executes strict pre-flight validation before packaging submissions [decbench/evalkit/kit_package.py:1-19]().

### Core Validation Pipeline
When a contributor executes `python3 package.py`, `validate_and_package` performs the following checks [decbench/evalkit/kit_package.py:103-190]():
1. **JSON Parsing Guard**: Loads `functions.json` and `results.json` using `_load_json` equipped with `_no_dup_object_pairs`, rejecting duplicate JSON keys to prevent silent data loss [decbench/evalkit/kit_package.py:35-55]().
2. **Decompiler Identification**: Verifies that `results.json` contains a non-empty `decompiler` object with a valid `name` [decbench/evalkit/kit_package.py:139-145]().
3. **File Mapping Verification**: Ensures each entry maps to a plain `.c` filename present in `results/` without directory traversal [decbench/evalkit/kit_package.py:157-167]().
4. **Binary Uniqueness**: Enforces a strict one-to-one mapping of exactly one whole-binary `.c` file per anonymized binary [decbench/evalkit/kit_package.py:172-184]().
5. **Address Space Validation**: Validates that all declared function entry points resolve to valid integers via `_parse_addr` and match entries defined in `functions.json` -> `public` [decbench/evalkit/kit_package.py:57-70](), [decbench/evalkit/kit_package.py:87-100]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LoadFiles["Load & Parse JSON Manifests"]
        CheckDup["Reject Duplicate Keys"]
        ValidateSchema["Verify Decompiler & .c Files"]
        CheckAddresses["Validate Function Addresses"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ValPkg["decbench.evalkit.kit_package.validate_and_package"]
        LoadJson["decbench.evalkit.kit_package:_load_json"]
        NoDup["decbench.evalkit.kit_package:_no_dup_object_pairs"]
        ParseAddr["decbench.evalkit.kit_package:_parse_addr"]
        PubAddrs["decbench.evalkit.kit_package:_public_addrs"]
    end

    LoadFiles --> ValPkg
    ValPkg --> LoadJson
    LoadJson --> NoDup
    ValidateSchema --> ValPkg
    CheckAddresses --> ParseAddr
    CheckAddresses --> PubAddrs
```

**Sources:** `[decbench/evalkit/kit_package.py:35-190]()`

---

# Page: Submission Ingestion

# Submission Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/evalkit/ingest.py](decbench/evalkit/ingest.py)
- [decbench/evalkit/resolve.py](decbench/evalkit/resolve.py)
- [decbench/metrics/type_match.py](decbench/metrics/type_match.py)
- [decbench/utils/dwarf_policy.py](decbench/utils/dwarf_policy.py)
- [scripts/run_benchmark.py](scripts/run_benchmark.py)
- [tests/test_external_decompilers.py](tests/test_external_decompilers.py)

</details>



## Purpose and Scope

Section 5.2 covers the ingestion pipeline for packaged external evaluation kit submissions within DecBench. The core routine, implemented in `decbench/evalkit/ingest.py:1-25`(), transforms a contributor's `results.zip` (generated by `package.py`) into a sample-set-scoped decompiler column inside the benchmark results tree. 

The ingestion process encompasses:
* Archive verification and kit format validation (`decbench/evalkit/ingest.py:115-184`()).
* DWARF-based function name resolution and tolerance-aware address relabeling (`decbench/evalkit/resolve.py:1-159`()).
* Drop/count semantics for unindexed or extra addresses (`decbench/evalkit/ingest.py:20-25`()).
* Additive updates to project checkpoint files (`scripts/run_benchmark.py:2-7`()) with `slice_scoped` metadata flags.
* Optional inline evaluation across DecBench metrics.

---

## Submission Data Flow and Ingestion Architecture

When an external submission archive is ingested, it flows through validation, resolution against the binary's DWARF debugging information, and atomic merge into the results database tree.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["External Submission ZIP"] --> B["Unpack & Validate Package"]
        B --> C["Resolve Functions via DWARF"]
        C --> D["Relabel Addresses to Names"]
        D --> E["Update Project Checkpoints"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A:::ext -->|"_open_submission"| B["decbench/evalkit/ingest.py:115-162"]
        B -->|"_require_packaged"| F["decbench/evalkit/ingest.py:164-184"]
        C -->|"_dwarf_addr_to_name"| G["decbench/evalkit/resolve.py:47-102"]
        D -->|"AddrLookup"| H["decbench/evalkit/resolve.py:136-159"]
        E -->|"DecompilerMetadata"| I["decbench/models/decompilation.py"]
    end

    classDef ext fill:#none,stroke:#000,stroke-width:2px;
```
*Sources: `decbench/evalkit/ingest.py:115-184`(), `decbench/evalkit/resolve.py:47-159`(), `decbench/models/decompilation.py`()*

---

## Archive Verification and Package Parsing

The entry point for processing submissions is `_open_submission()`, which accepts a zip file, an unpacked directory, or a direct path to a `results.json` manifest `[decbench/evalkit/ingest.py:115-162]()`. 

Security checks prevent directory traversal attacks by scanning zip member names for unsafe path components (`/`, `..`) `[decbench/evalkit/ingest.py:128-132]()`. Once unpacked, `_require_packaged()` verifies that the payload contains a valid `kit_format_version` matching `KIT_FORMAT_VERSION` (`1`) and structured result dictionaries `[decbench/evalkit/ingest.py:164-184]()`. Unpackaged raw outputs are rejected with instructions to execute the kit's packaging script `[decbench/evalkit/ingest.py:169-176]()`.

```mermaid
graph TD
    subgraph VerificationPipeline ["Verification Pipeline"]
        V1["_open_submission"] --> V2["Path Traversal & Zip Validation"]
        V2 --> V3["_require_packaged"]
        V3 --> V4{"Check kit_format_version"}
        V4 -->|Valid v1| V5["Proceed to Manifest & DWARF Resolution"]
        V4 -->|Raw / Mismatch| V6["Raise EvalKitError"]
    end
```
*Sources: `decbench/evalkit/ingest.py:53-53`(), `decbench/evalkit/ingest.py:115-184`()*

---

## Address Resolution and DWARF Relabeling

External decompilers report function implementations tied to raw entry point addresses or section offsets. DecBench unifies these addresses into ELF-file-space integers using DWARF debug information via `decbench/evalkit/resolve.py` `[decbench/evalkit/resolve.py:1-20]()`.

1. **Source Stems Filtering**: `source_stems()` identifies preprocessed translation unit stems (`.i`/``.ii``) within the project's compilation directory to restrict functions to the project's own source files `[decbench/evalkit/resolve.py:35-45]()`.
2. **DWARF Subprogram Walk**: `_dwarf_addr_to_name()` iterates through compilation units (`DW_TAG_subprogram`) matching `low_pc` attributes to `DW_AT_name`, following C++ specifications and optional abstract origins (`dwarf_follow_abstract_origin`) `[decbench/evalkit/resolve.py:47-102]`, `[decbench/utils/dwarf_policy.py:47-49]()`.
3. **Tolerance Matching**: `AddrLookup` maps submitted addresses back to DWARF names by applying specific tolerance rules in sequence `[decbench/evalkit/resolve.py:136-159]()`:
   * Exact address match.
   * Thumb instruction address clearing (`addr & ~1`).
   * PE rebased address adjustment (`addr + min_vaddr`).
   * Combined rebased and Thumb-cleared form.

```mermaid
graph TD
    subgraph ResolutionSpace ["Address Resolution & Tolerance Matching"]
        R1["Submitted Address"] --> R2{"AddrLookup.name_for"}
        R2 -->|Exact Match| R3["DWARF Function Name"]
        R2 -->|Thumb LSB Set| R4["Clear LSB: addr & ~1"]
        R4 --> R3
        R2 -->|PE Relocated| R5["Add ImageBase: addr + min_vaddr"]
        R5 --> R3
    end
```
*Sources: `decbench/evalkit/resolve.py:47-159`(), `decbench/utils/dwarf_policy.py:47-50`()*

---

## Collision Handling, Drop/Count Semantics, and Checkpoint Updates

When merging submitted function snippets into the benchmark tree, strict drop/count semantics are enforced to maintain integrity across sample-set evaluations:

* **Extra Addresses**: Submitted functions whose addresses do not correspond to any entry in the frozen sample-set manifest for the specific `(project, opt, binary)` slice are dropped with a warning and recorded under `n_dropped_extra` `[decbench/evalkit/ingest.py:20-23]()`. Unparseable addresses are similarly accounted for.
* **Missing Functions**: Manifest functions absent from the submission are registered as `failed_functions` `[decbench/evalkit/ingest.py:24-24]()`.
* **Checkpoint Mutation**: Artifacts are written to `<tree>/<opt>/<project>/decompiled/<dec_id>_<stem>.{c,toml}`, and the project checkpoint pickle (`checkpoints/<project>.pkl`) is updated additively `[decbench/evalkit/ingest.py:11-13]()`. 
* **Slice Scoping**: The added decompiler metadata sets `DecompilerMetadata.extra["slice_scoped"] = True`, ensuring that aggregation routines never penalize the external decompiler for unattempted functions outside the sample set `[decbench/evalkit/ingest.py:12-13]()`.

*Sources: `scripts/run_benchmark.py:2-7`(), `decbench/evalkit/ingest.py:1-25`()*

---

# Page: Scoring, Reporting & Static Site

# Scoring, Reporting & Static Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/rendering/aggregate.py](decbench/rendering/aggregate.py)
- [decbench/rendering/assets/app.js](decbench/rendering/assets/app.js)
- [docs/site.md](docs/site.md)
- [tests/test_aggregate.py](tests/test_aggregate.py)

</details>



## Purpose and Scope
This section covers how raw evaluation metrics and per-function telemetry are transformed into build-time aggregates, interactive HTML reports, and the published GitHub Pages scoreboard site. Decbench shifts computational overhead from client-side execution to build-time precomputation using `decbench/rendering/aggregate.py`, ensuring fast browser performance and compliance with static hosting constraints `[docs/site.md:1-119]()`.

For deep technical details, refer to the child pages:
- [Aggregation & Scoreboard Models](#6.1)
- [Site Data Contracts](#6.2)
- [Frontend Application](#6.3)
- [Content, Templates & Page Generation](#6.4)
- [Snapshots](#6.5)

---

## Architecture & Rendering Pipeline
The reporting module located under `decbench/rendering/` processes content sources, calculates scoreboards, and builds either a single self-contained HTML report or a split GitHub Pages artifact tree `[docs/site.md:3-55]`.

### Diagram: Rendering Pipeline Architecture
```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    ContentSources[""content/ TOML and Markdown Files""] -->|Loaded by| ContentPy[""decbench/rendering/content.py:load_content()""]
    FunctionRecords[""FunctionRecord Data Model""] -->|Aggregated by| AggregatePy[""decbench/rendering/aggregate.py:build_aggregates()""]
    ContentPy --> SitePy[""decbench/rendering/site.py:build_site()""]
    AggregatePy --> SitePy
    SitePy --> AggregatesJson[""site/data/aggregates.json""]
    SitePy --> HtmlShell[""decbench/rendering/html.py:build_page()""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class ContentSources,ContentPy,FunctionRecords,AggregatePy,SitePy,AggregatesJson,HtmlShell default;
```
Sources: `docs/site.md:1-72()`, `decbench/rendering/aggregate.py:1-53()`

---

## 6.1 Aggregation & Scoreboard Models
Raw evaluation outputs are structured into `Scoreboard` and `FunctionData` models inside `decbench/models/scoreboard.py` and `decbench/models/function_data.py`. The build-time aggregator (`decbench/rendering/aggregate.py`) computes all preset and normalize-failure combinations (`5 presets × 2 toggles = 10 combos`), enforcing shared denominators and strict fairness rules `[decbench/rendering/aggregate.py:1-28]()`. 

For details, see [Aggregation & Scoreboard Models](#6.1).

Sources: `decbench/rendering/aggregate.py:1-53()`, `docs/site.md:42-49()`

---

## 6.2 Site Data Contracts
The deployed frontend consumes static JSON contracts generated during the build phase. These include `aggregates.json` (precomputed combos and registry metadata), `dataset.json`, `samples.json`, and snapshot indices `[docs/site.md:112-119]()`.

For details, see [Site Data Contracts](#6.2).

Sources: `docs/site.md:112-119()`

---

## 6.3 Frontend Application
The client-side single-page application is driven by `decbench/rendering/assets/app.js`, which handles routing, state management, lazy payload fetching, and syntax highlighting via built-in tokenizers `hlC`, `hlAsm`, and `applyStaticHighlights` `[decbench/rendering/assets/app.js:1-42]()`. The layout is styled with a strict terminal aesthetic defined in `app.css`.

### Diagram: Client-Side Data Flow & Highlighting
```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    
    BrowserFetch[""Browser fetch() request""] -->|Loads payload| AppJs[""decbench/rendering/assets/app.js:loadData()""]
    AppJs --> StateMachine[""DOM View State Switcher""]
    StateMachine -->|Highlights code panels| Highlighter[""decbench/rendering/assets/app.js:applyStaticHighlights()""]
    Highlighter --> CTokenizer[""decbench/rendering/assets/app.js:hlC()""]
    Highlighter --> AsmTokenizer[""decbench/rendering/assets/app.js:hlAsm()""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BrowserFetch,AppJs,StateMachine,Highlighter,CTokenizer,AsmTokenizer default;
```
Sources: `decbench/rendering/assets/app.js:1-42()`, `docs/site.md:34-41()`

For details, see [Frontend Application](#6.3).

Sources: `decbench/rendering/assets/app.js:1-42()`, `docs/site.md:34-41()`

---

## 6.4 Content, Templates & Page Generation
All prose, view definitions, decompiler registries, and metric descriptions reside as maintainable TOML and Markdown sources inside `decbench/rendering/content/` `[docs/site.md:15-33]()`. Generators `html.py` and `site.py` combine these assets with precomputed aggregates to output the final distribution via GitHub Actions workflows `[docs/site.md:3-7]`.

For details, see [Content, Templates & Page Generation](#6.4).

Sources: `docs/site.md:3-33()`

---

## 6.5 Snapshots
Historical snapshots of scoreboards and metadata files (`meta.json`) are maintained under `snapshots/` and `site/data/snapshots/` to track benchmark progression over time `[docs/site.md:70-71]()`. Ingestion utilities update history indices without altering historical score contracts.

For details, see [Snapshots](#6.5).

Sources: `docs/site.md:70-71()`

---

# Page: Aggregation & Scoreboard Models

# Aggregation & Scoreboard Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/__init__.py](decbench/__init__.py)
- [decbench/models/scoreboard.py](decbench/models/scoreboard.py)
- [decbench/rendering/aggregate.py](decbench/rendering/aggregate.py)
- [decbench/rendering/assets/app.js](decbench/rendering/assets/app.js)
- [decbench/rendering/visibility.py](decbench/rendering/visibility.py)
- [decbench/scoring/report_extras.py](decbench/scoring/report_extras.py)
- [decbench/scoring/scoreboard.py](decbench/scoring/scoreboard.py)
- [tests/test_aggregate.py](tests/test_aggregate.py)

</details>



## Purpose & Scope

This page covers the architecture and implementation of DecBench's scoring, aggregation, and data preparation modules. The primary responsibility of this subsystem is to transform raw per-function evaluation records into structured scoreboards, precomputed site payloads, and filtered distribution artifacts. By pre-aggregating metrics across dataset presets and normalization toggles at build time, DecBench decouples heavy statistical evaluation from client-side rendering, ensuring strict fairness contracts and rapid browser performance [decbench/rendering/aggregate.py:1-28]().

Sources: `decbench/rendering/aggregate.py:1-28`

---

## Scoreboard and Function Data Models

DecBench uses Pydantic data models to represent scoreboards, per-decompiler performance breakdowns, and individual function evaluation records. These models form the contract between the evaluation pipeline and the rendering engines.

* `Scoreboard`: The top-level container defined in `[decbench/models/scoreboard.py:57-77]()`, which aggregates overall metrics, projects evaluated, optimization levels, and individual `DecompilerScore` objects.
* `DecompilerScore`: Represents a single decompiler's aggregate metrics, including Union scores (`overall_perfect_count`, `overall_perfect_percentage`), defined in `[decbench/models/scoreboard.py:30-56]()`.
* `MetricScore`: Captures performance metrics for a specific metric name and decompiler, storing counts, percentages, means, and medians (`[decbench/models/scoreboard.py:14-28]()`).
* `FunctionData` and `FunctionRecord`: Containers for granular per-function evaluations, individual metric results, and failure flags stored across binary groups (`[decbench/models/function_data.py]()`).

The scoreboard generation logic in `[decbench/scoring/scoreboard.py:22-118]()` computes denominators using a shared universe model: for a given metric, every decompiler is evaluated over the exact same set of functions where that metric is measurable by at least one backend.

```mermaid
graph TD
    subgraph "Function Data Space"
        FD["FunctionData\n[decbench/models/function_data.py]"] --> BG["BinaryGroup"]
        BG --> FR["FunctionRecord\n[decbench/models/function_data.py]"]
    end
    subgraph "Scoreboard Aggregation Space"
        FR --> SBGen["build_scoreboard_from_function_data\n[decbench/scoring/scoreboard.py:22-118]"]
        SBGen --> SB["Scoreboard\n[decbench/models/scoreboard.py:57-77]"]
        SB --> DS["DecompilerScore\n[decbench/models/scoreboard.py:30-56]"]
        DS --> MS["MetricScore\n[decbench/models/scoreboard.py:14-28]"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Transformation of function records into scoreboards.*

Sources: `decbench/models/scoreboard.py:14-77`, `decbench/scoring/scoreboard.py:22-118`

---

## The Aggregator and Combo Mapping

To prevent the browser from recomputing metrics across ~98 MB of raw function records on every user interaction, `[decbench/rendering/aggregate.py]()` pre-aggregates all permutations of dataset presets and normalization toggles at build time [decbench/rendering/aggregate.py:1-8]().

The site's render state depends on two selectors:
1. **Dataset Preset**: Filters functions by optimization level, size, or custom tags (e.g., `full`, `sample-set`).
2. **Normalize Failures**: A toggle adjusting whether normalization failures are treated as strict zero scores or excluded.

The aggregator indexes these states using combo keys generated by `combo_key(preset, normalize)` (`[decbench/rendering/aggregate.py:67-70]()`):

```mermaid
graph TD
    subgraph "Build-Time Aggregator Space"
        FRRec["FunctionRecord Corpus\n[decbench/models/function_data.py]"] --> BuildAgg["build_aggregates()\n[decbench/rendering/aggregate.py]"]
        BuildAgg --> ComboKey["combo_key(preset, normalize)\n[decbench/rendering/aggregate.py:67-70]"]
        ComboKey --> ComboJSON["Combos Payload\n(aggregates.json)"]
    end
    subgraph "Client Runtime Space"
        ComboJSON --> AppJS["app.js State Machine\n[decbench/rendering/assets/app.js]"]
        AppJS --> UI["Browser DOM Rendering"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Build-time aggregation data flow mapping dataset presets and normalization toggles.*

The aggregator also computes the **Union** score (emitted under the `overall` key for backward compatibility) [decbench/rendering/aggregate.py:23-27](), representing functions where a decompiler achieved perfection on at least one measurable metric [decbench/rendering/aggregate.py:72-110]().

Sources: `decbench/rendering/aggregate.py:1-110`, `decbench/rendering/assets/app.js:1-30`

---

## Cost Model & Token Accounting

For LLM-based decompiler agents (which rely on external API invocations or local execution tokens), DecBench tracks resource usage and cost metrics during the evaluation pipeline. Cost models integrate with token usage reports and pricing tables to record operational overhead per decompiler backend, ensuring cost-accuracy trade-offs can be analyzed alongside structural and type correctness metrics.

Sources: `decbench/scoring/scoreboard.py:1-50`

---

## Improvements Analysis & Report Extras

The scoring subsystem includes report extra builders in `[decbench/scoring/report_extras.py]()` that compute advanced analytics, such as hardest functions and historical performance trends [decbench/scoring/report_extras.py:1-16](). 

### Malware Protection & Safety Invariants
A critical function of `[decbench/scoring/report_extras.py]()` is ensuring that real malware source code (extracted from corpora like theZoo) is never embedded into published report payloads or site JSON files [decbench/scoring/report_extras.py:36-70](). 

The module enforces this via:
* `malware_projects()`: Identifies malware projects via binary group labels (`MALWARE_LABEL`) or project configuration flags (`[decbench/scoring/report_extras.py:72-102]`).
* `drop_malware_entries()`: Filters out sample and hardest-function entries containing malware code unless explicitly overridden by `DECBENCH_PUBLISH_MALWARE=1` (`[decbench/scoring/report_extras.py:126-152]`).
* `redact_private_artifacts()`: Strips C code for decompilers submitted under private evaluation kits while preserving their numeric scores (`[decbench/scoring/report_extras.py:154-180]`).

Sources: `decbench/scoring/report_extras.py:1-180`

---

## Visibility Gating

To support experimental backends or proprietary decompiler submissions that should be evaluated internally without appearing on public scoreboards, DecBench implements visibility gating in `[decbench/rendering/visibility.py]()` [decbench/rendering/visibility.py:1-18]().

The function `apply_hidden_decompilers()` inspects `content/site.toml` for hidden decompiler identifiers or base name patterns (e.g., matching `ghidra` to hide all `ghidra@*` versions) and strips them from deep copies of `Scoreboard` and `FunctionData` objects before rendering [decbench/rendering/visibility.py:88-107]().

Sources: `decbench/rendering/visibility.py:1-108`

---

# Page: Site Data Contracts

# Site Data Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/data/aggregates.json](site/data/aggregates.json)
- [site/data/dataset.json](site/data/dataset.json)
- [site/data/samples.json](site/data/samples.json)
- [site/data/snapshots/index.json](site/data/snapshots/index.json)

</details>



## Purpose and Scope

DecBench operates as a static client-side web application deployed via GitHub Pages. To avoid maintaining a live backend database or dynamic API server, the scoreboard and visualizer rely on pre-compiled, static JSON data contracts located under `site/data/`. These contracts—specifically `aggregates.json`, `dataset.json`, `samples.json`, and the snapshot registry `snapshots/index.json`—are generated during the benchmark finalization and publishing pipeline. They define the precise schema consumed by the frontend application state machine and rendering layers.

Sources: `[site/data/aggregates.json:1]()`, `[site/data/dataset.json:1]()`, `[site/data/samples.json:1-100]`, `[site/data/snapshots/index.json:1]()`

---

## 1. Aggregates Schema (`aggregates.json`)

The `aggregates.json` file serves as the central metadata and metrics repository for the DecBench scoreboard. It contains registry mappings for all evaluated decompilers, their respective versions, execution costs (runtime and API dollar estimates), global totals, and multi-dimensional performance combinations (`combos`).

### Key Schema Fields
* `name`, `version`, `generated_at`: Global scoreboard versioning and build timestamps.
* `projects_evaluated`: Array of target project identifiers (e.g., `coreutils`, `bash`, `openssh-portable`).
* `decompilers`: List of all registered decompiler engine identifiers.
* `decompiler_registry`: Object mapping decompiler IDs to display names, URLs, license types, and logo status flags.
* `decompiler_versions`: String versions pinned for each decompiler backend during the run.
* `metrics`: Array of evaluated scoring dimensions (`byte_match`, `ged`, `type_match`).
* `presets`: Definitions of compilation presets (`unoptimized`, `optimized`, `inlined`, `large`, `sample-set`).
* `totals`: Global function and binary counts.
* `cost`: Resource utilization metrics (mean/median runtime in seconds, total estimated USD cost for LLM backends).
* `combos`: Nested performance metrics indexed by optimization preset and difficulty level.

```mermaid
graph TD
    sub5["aggregates.json"] --> sub6["decompiler_registry"]
    sub5 --> sub7["metric_registry"]
    sub5 --> sub8["presets"]
    sub5 --> sub9["totals"]
    sub5 --> sub10["cost"]
    sub5 --> sub11["combos"]
```
Sources: `[site/data/aggregates.json:1]()`

---

## 2. Dataset Inventory Schema (`dataset.json`)

The `dataset.json` file provides an inventory of the benchmark corpus, detailing project categorizations, total lines of code (`loc`), built binaries, function distributions, and Joern structural analysis health stats.

### Structure Breakdown
* `summary`: Aggregate metrics across the entire corpus (`projects`, `unique_binaries`, `builds`, `functions`, `total_loc`).
* `categories`: High-level taxonomy mapping categories (`parser`, `webserver`, `cryptography`, `malware`, `firmware`) to project counts.
* `projects`: Array of individual project descriptors containing:
  * `name`: Project identifier string.
  * `cats`: Associated category tags.
  * `loc`: Total lines of source code.
  * `binaries`: Number of compiled binary artifacts.
  * `functions`: Total extracted function count.
  * `presets`: Supported optimization preset tiers.
* `joern`: Static analysis extraction telemetry detailing source code parsing success versus missing or lost CFG constructs across backends.

```mermaid
graph TD
    ds1["dataset.json"] --> ds2["summary"]
    ds1 --> ds3["categories"]
    ds1 --> ds4["projects"]
    ds1 --> ds5["joern"]
```
Sources: `[site/data/dataset.json:1]()`

---

## 3. Samples Schema (`samples.json`)

The `samples.json` contract contains rich, isolated function-level decompilation comparisons. It is consumed directly by the frontend's side-by-side function viewer to render original source code alongside multi-decompiler output variants and score evaluations.

### Sample Object Schema
* `project`: Parent project name string.
* `opt_level`: Optimization level tag (e.g., `O0`, `O2`).
* `binary`: Target binary filename.
* `function`: Symbol name of the function.
* `size`: Function instruction or byte size.
* `labels`: Array of categorical and corpus tags.
* `difficulty`: Qualitative difficulty rating (`easy`, `medium`, `hard`).
* `source_code`: Original ground-truth C source snippet.
* `source_status`: Status of source availability (`preprocessed`, etc.).
* `decompiled`: Map of decompiler backend identifiers to their generated pseudo-C output strings.
* `values`: Numeric metric evaluation scores per decompiler (`ged`, `type_match`, `byte_match`).
* `perfects`: Boolean flags indicating whether a decompiler achieved a perfect score on the given metric.

```mermaid
graph TD
    sm1["samples.json"] --> sm2["metadata_fields"]
    sm1 --> sm3["source_code"]
    sm1 --> sm4["decompiled_outputs"]
    sm1 --> sm5["values_and_perfects"]
```
Sources: `[site/data/samples.json:1]()`

---

## 4. Snapshot Index Schema (`snapshots/index.json`)

The `snapshots/index.json` schema manages the index of historical scoreboard runs stored under `site/data/snapshots/`. It powers the frontend snapshot explorer, enabling time-travel analysis of decompiler progression.

### Index Record Fields
* `date`: Formatted display date string (e.g., `09-10-2026`).
* `iso_date`: Standard ISO-8601 date format for sorting.
* `label`: Human-readable summary of the snapshot milestone.
* `note`: Detailed changelog description or context.
* `scoreboard`: Title string.
* `version`: Schema version.
* `generated_at`: Timestamp of snapshot compilation.
* `functions` & `binaries`: Scope size of the frozen benchmark run.
* `preset`: Active optimization preset.
* `decompilers`: List of active decompiler IDs in the snapshot.
* `decompiler_names` & `decompiler_versions`: Mappings for display and version tracking.
* `metrics`: Active evaluation metrics.
* `leaders`: Array of top-performing decompilers ordered by aggregate score percentage (`dec`, `name`, `pct`).

```mermaid
graph TD
    sn1["snapshots/index.json"] --> sn2["metadata"]
    sn1 --> sn3["decompiler_versions"]
    sn1 --> sn4["leaders"]
```
Sources: `[site/data/snapshots/index.json:1]()`

---

## 5. Data Flow & Frontend Ingestion Architecture

Data contracts act as the strict interface boundary between python-based aggregation tooling and the client-side JavaScript application (`app.js`). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Documentation & Corpus"]
        CorpusFiles["Project Source TOMLs"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AggregatorScript["scripts/finalize_results.py"]
        AggregatesJSON["site/data/aggregates.json"]
        DatasetJSON["site/data/dataset.json"]
        SamplesJSON["site/data/samples.json"]
        SnapshotsJSON["site/data/snapshots/index.json"]
        FrontendApp["site/js/app.js"]
    end

    CorpusFiles --> AggregatorScript
    AggregatorScript --> AggregatesJSON
    AggregatorScript --> DatasetJSON
    AggregatorScript --> SamplesJSON
    AggregatorScript --> SnapshotsJSON
    
    AggregatesJSON --> FrontendApp
    DatasetJSON --> FrontendApp
    SamplesJSON --> FrontendApp
    SnapshotsJSON --> FrontendApp
```
Sources: `[site/data/aggregates.json:1]()`, `[site/data/dataset.json:1]()`, `[site/data/samples.json:1]()`, `[site/data/snapshots/index.json:1]()`

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/rendering/assets/app.css](decbench/rendering/assets/app.css)
- [site/about/index.html](site/about/index.html)
- [site/app.css](site/app.css)
- [site/app.js](site/app.js)
- [site/changelog/index.html](site/changelog/index.html)
- [site/data/index.html](site/data/index.html)
- [site/index.html](site/index.html)
- [site/leaderboard/index.html](site/leaderboard/index.html)
- [site/snapshots/index.html](site/snapshots/index.html)
- [site/view/index.html](site/view/index.html)

</details>



## Purpose and Scope
This page details the implementation of the DecBench frontend application (`[site/app.js]()`, `[site/app.css]()`, and HTML view shells). The frontend operates as a client-side single-page application (SPA) embedded across static HTML view shells (`[site/index.html](), [site/leaderboard/index.html](), [site/data/index.html](), [site/view/index.html](), [site/about/index.html](), [site/changelog/index.html](), [site/snapshots/index.html]()`). It handles client-side hash routing, state management, dataset filtering, lazy data loading, and a custom zero-dependency syntax highlighter (`[site/app.js:29-40]()`), alongside CSS variable-based theming (`[site/app.css:35-93]()`).

---

## 1. Architecture & Delivery Modes
The frontend supports two distinct delivery modes governed by `[site/app.js:17-26]()`:
- **Split Mode (GitHub Pages / Web Server)**: `data/aggregates.json` is fetched eagerly upon initialization. Code-carrying payloads (`samples.json`) and `dataset.json` are fetched lazily on the first navigation to their respective views (`[site/app.js:17-21]()`).
- **Inline Mode (Standalone Reports)**: Used when opening a self-contained `decbench report` via `file://` where browser CORS policies block `fetch()`. The rendering engine injects `window.__DECBENCH_INLINE__` as a map keyed by data-file stem (`{aggregates, dataset, samples}`), allowing synchronous lookup without network requests (`[site/app.js:22-25]()`).

```mermaid
graph TD
    sub5["Natural Language Space: Client Initialization"]
    sub5 -.-> A

    A["loadData() entry point"] --> B{"window.__DECBENCH_INLINE__ exists?"}
    B -->|Yes Inline Mode| C["Read from inline JSON map"]
    B -->|No Split Mode| D["Fetch aggregates.json eagerly"]
    D --> E["Fetch dataset.json / samples.json lazily on view nav"]
    C --> F["Render UI State"]
    E --> F

    style A fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
*Diagram 1: Delivery Mode Data Flow linking `loadData()` execution to split vs inline storage strategies (`[site/app.js:17-26]()`).*

Sources: `[site/app.js:17-26]()`

---

## 2. State Machine & Routing
Routing is hash-based, mapping URL fragments (`#leaderboard`, `#data`, `#view`, `#about`, `#changelog`, `#snapshots`) to active DOM sections (`[site/index.html:33-54]`). The client state machine tracks:
- **Active View**: Controls visibility classes (`.view.active`) on DOM elements (`[site/app.css:165-166]()`).
- **Dataset Preset**: Selects between `unoptimized`, `optimized`, `inlined`, `large`, and `sample-set` (`[site/index.html:37]()`).
- **Normalization State**: Toggles apples-to-apples comparison via the `normalize-btn` control (`[site/index.html:41-45]()`).

```mermaid
graph TD
    sub6["Natural Language Space: Hash Routing State Machine"]
    sub6 -.-> R

    R["window.onhashchange / init"] --> S{"Parse location.hash"}
    S -->|#leaderboard| V1["Activate view-leaderboard"]
    S -->|#data| V2["Activate view-data"]
    S -->|#view| V3["Activate view-view"]
    S -->|#about| V4["Activate view-about"]
    S -->|#changelog| V5["Activate view-changelog"]
    S -->|#snapshots| V6["Activate view-snapshots"]
    
    V1 --> U["DOM class .active toggled"]
    V2 --> U
    V3 --> U
    V4 --> U
    V5 --> U
    V6 --> U

    style R fill:none,stroke:#333,stroke-width:2px
    style U fill:none,stroke:#333,stroke-width:2px
```
*Diagram 2: Client routing state machine linking hash parsing to view activation classes (`[site/index.html:33-54]`, `[site/app.css:165-166]()`).*

Sources: `[site/index.html:33-54]`, `[site/app.css:165-166]()`

---

## 3. Lazy Data Loading & Payload Management
Precomputed aggregates are stored server-side. The client does not perform runtime aggregation; it looks up precomputed keys in the format `<preset>|<0|1>` representing the 5 dataset presets combined with normalization flags (`[site/app.js:4-8]()`). 

When navigating to sample inspection views (`#view`), `samples.json` is fetched asynchronously if not already loaded, mapping function identifiers, source code, and decompiler outputs for side-by-side display.

Sources: `[site/app.js:4-26]()`

---

## 4. Syntax Highlighting Engine
DecBench bundles a zero-dependency, self-contained syntax highlighting engine implemented as an IIFE exporting global functions (`[site/app.js:29-40]()`):
- `hlC(code)`: Tokenizes C and decompiler pseudo-C code (e.g., Ghidra/IDA/angr outputs) into semantic spans (`tok-kw`, `tok-type`, `tok-call`, `tok-com`, `tok-str`, `tok-num`, `tok-pp`) (`[site/app.js:41-162]()`).
- `hlAsm(text)`: Tokenizes x86-64 Intel and basic ARM assembly.
- `applyStaticHighlights(root)`: Walks the DOM tree to highlight every `<pre data-lang="c|asm">` container.

The C tokenizer uses character scanners (`isIdentStart`, `isIdentChar`, `isDigit`, `isHex`) and set lookups against predefined C keywords (`C_KEYWORDS`) and C/decompiler types (`C_TYPES`) including platform-specific extensions like `_BOOL1`, `undefined4`, `qword`, and `u64` (`[site/app.js:54-75]()`).

```mermaid
graph TD
    sub7["Natural Language Space: Syntax Highlighting Pipeline"]
    sub7 -.-> A

    A["applyStaticHighlights(root)"] --> B["Find <pre data-lang='c|asm'>"]
    B --> C{"Language check"}
    C -->|c| D["hlC(code_string)"]
    C -->|asm| E["hlAsm(asm_string)"]
    D --> F["Scan tokens: Keywords, Types, Preprocessor, Comments"]
    E --> F
    F --> G["Wrap in <span class='tok-*'> with HTML escaping"]
    G --> H["Inject innerHTML into DOM element"]

    style A fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
```
*Diagram 3: Syntax highlighting execution flow from DOM node discovery to token-wrapped HTML output (`[site/app.js:29-40]()`).*

Sources: `[site/app.js:29-162]()`

---

## 5. CSS Theming & Styling Architecture
The stylesheet (`[site/app.css]()`) utilizes CSS custom properties defined on `:root` for the dark theme and overridden in `:root[data-theme="light"]` (`[site/app.css:39-93]()`). 

- **Theme Persistence**: An inline script in the HTML `<head>` reads `localStorage.getItem('decbench-theme')` or URL search parameters (`?theme=light|dark`) and stamps `dataset.theme` on the `<html>` element before first paint to prevent Flash of Unstyled Content (FOUC) (`[site/view/index.html:8]()`).
- **Layout Structure**: Uses a CSS flexbox layout (`.layout`, `.sidebar`, `.main`) with a sticky sidebar (`--sidebar-w: 230px`) hosting brand identity, navigation links, dataset controls, global statistics, and the theme toggle button (`[site/app.css:104-149]()`).

Sources: `[site/app.css:35-157]`, `[site/view/index.html:8]()`

---

## 6. HTML View Shells
The frontend structure is replicated across static HTML entrypoints generated for GitHub Pages and local deployment:
- `[site/index.html]()`: Root scoreboard view container.
- `[site/leaderboard/index.html]()`: Leaderboard metrics table shell (`#view-leaderboard`).
- `[site/data/index.html]()`: Aggregate run data view shell (`#view-data`) covering edit distance, compile rates, pipeline health, and cost analysis.
- `[site/view/index.html]()`: Side-by-side source vs. decompiler code inspector view shell (`#view-view`).
- `[site/about/index.html]()`: Methodology and metrics documentation shell (`#view-about`).
- `[site/changelog/index.html]()`: Benchmark changelog view shell (`#view-changelog`).
- `[site/snapshots/index.html]()`: Frozen historical snapshot browser shell (`#view-snapshots`).

Sources: `[site/index.html:1-83]`, `[site/view/index.html:1-84]`, `[site/about/index.html:1-49]`, `[site/changelog/index.html:1-50]`, `[site/leaderboard/index.html:1-50]`, `[site/data/index.html:1-82]`, `[site/snapshots/index.html:1-50]()`

---

# Page: Content, Templates & Page Generation

# Content, Templates & Page Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/rendering/content.py](decbench/rendering/content.py)
- [decbench/rendering/content/data.md](decbench/rendering/content/data.md)
- [decbench/rendering/content/leaderboard.md](decbench/rendering/content/leaderboard.md)
- [decbench/rendering/content/view.md](decbench/rendering/content/view.md)
- [decbench/rendering/content/views.toml](decbench/rendering/content/views.toml)
- [decbench/rendering/site.py](decbench/rendering/site.py)
- [tests/test_content.py](tests/test_content.py)
- [tests/test_publish_layout.py](tests/test_publish_layout.py)

</details>



## Purpose and Scope

This page documents the rendering architecture of DecBench, which transforms benchmark results (`Scoreboard` and `FunctionData`) and maintainer-editable content into static web outputs. It covers the layout of the `decbench/rendering/content/` directory, the parsing engine implemented in `decbench/rendering/content.py`, the single-file HTML generator (`decbench/rendering/html.py`), the split static site builder (`decbench/rendering/site.py`), and the publication asset layout (`decbench/publish/layout.py`).

Sources: `decbench/rendering/content.py:1-34]`, `decbench/rendering/site.py:1-16]`, `decbench/publish/layout.py:1-30]()`

---

## Content Directory and Configuration Schemas

Maintainer-editable files reside in `decbench/rendering/content/`. These TOML files define the site metadata, view registry, metrics configuration, dataset presets, and UI labels, allowing copy and configuration updates without altering renderer code.

### Configuration Files Overview

| File Path | Description | Key Schema Elements |
| :--- | :--- | :--- |
| `decbench/rendering/content/site.toml` | Global branding, sidebars, footers, banners | `[brand]`, `[footer]`, `[sidebar]`, `[banners]` |
| `decbench/rendering/content/views.toml` | View registry defining available pages and routes | `[[view]]` (`id`, `nav_label`, `requires_function_data`, `default`) |
| `decbench/rendering/content/metrics.toml` | Display names, column labels, perfection definitions | Metric specifications for `ged`, `type_match`, `byte_match` |
| `decbench/rendering/content/datasets.toml` | Dataset preset labels and descriptions | Presets like `sample-set`, `optimized`, `unoptimized` |
| `decbench/rendering/content/categories.toml` | Software-type taxonomy for the dataset page | Category groupings |
| `decbench/rendering/content/pricing.toml` | Model USD/MTok list prices for cost analysis | Model pricing table applied to `FunctionData.cost_info` |

The `views.toml` registry serves as the single source of truth for navigation ordering and data dependencies [decbench/rendering/content/views.toml:1-12](), specifying whether a view requires `function_results.json` (`requires_function_data = true`) and which view serves as the landing page (`default = true`).

Sources: `decbench/rendering/content.py:8-25]`, `decbench/rendering/content/views.toml:1-69]()`

---

## Markdown View Sources & Parsing Engine

Each view registered in `views.toml` has a corresponding Markdown template (e.g., `leaderboard.md`, `data.md`, `view.md`, `about.md`, `changelog.md`, `snapshots.md`) located in `decbench/rendering/content/`. 

### Parsing Architecture

```mermaid
graph TD
    A["views.toml"] -->|Registers view id| B["load_content() decbench/rendering/content.py"]
    C["<view>.md Files"] -->|Read prose & sections| B
    B -->|Instantiates| D["Content Dataclass decbench/rendering/content.py"]
    D -->|Executes mistune parse| E["_ReportRenderer decbench/rendering/content.py"]
    E -->|Emits HTML string| F["ViewContent body_html / outro_html"]
    
    subclass A file
    subclass C file
    subclass D class
    subclass E class
    subclass F property
```
*Diagram 1: Content loading and parsing pipeline bridging view configurations to runtime HTML structures.*

Sources: `decbench/rendering/content.py:1-34]`, `decbench/rendering/content/views.toml:1-15]()`

### Markdown Conventions and Section Tags

The parser uses `mistune` [decbench/rendering/content.py:43-43]() wrapped with custom renderers (`_RawTextRenderer` and `_ReportRenderer`) [decbench/rendering/content.py:81-105]() to convert markdown structures into application markup:

* **Sections**: Headings matching `_SECTION_RE` (`# <title>`) [decbench/rendering/content.py:64-64]() partition the document into body, empty state (`# [empty]`), and outro (`# [outro]`) segments [decbench/rendering/content.py:76-78]().
* **Verbatim Text**: `_RawTextRenderer.text()` passes text tokens byte-for-byte without re-escaping HTML entities (preserving `&mdash;`, `&middot;`, etc.) [decbench/rendering/content.py:81-92]().
* **Report Classes**: `_ReportRenderer` formats paragraphs as `<p class="view-desc">` [decbench/rendering/content.py:97-100]() and level-3 headings (`###`) as `<h3 class="sub">` [decbench/rendering/content.py:101-105]().

The content loader is thoroughly tested by `tests/test_content.py`, which validates view uniqueness, default view settings, empty states, and markdown rendering constraints [tests/test_content.py:23-136]().

Sources: `decbench/rendering/content.py:36-112]`, `tests/test_content.py:1-136]()`

---

## Site & HTML Generators

DecBench supports two rendering targets through distinct modules:
1. **Single-file Report (`decbench/rendering/html.py`)**: Bundles CSS, JavaScript, fonts, and inline data payloads into a standalone `.html` file capable of opening directly via `file://`.
2. **Static Site (`decbench/rendering/site.py`)**: Generates a multi-file tree structure optimized for HTTP servers and GitHub Pages deployment, caching assets and lazily loading large payloads (`samples.json`, `hardest.json`) [decbench/rendering/site.py:1-16]().

### Site Generation Data Flow

```mermaid
graph TD
    A["Scoreboard decbench/models/scoreboard.py"] -->|Supplies run identity| B["build_site() decbench/rendering/site.py"]
    C["FunctionData decbench/models/function_data.py"] -->|Supplies function metrics| B
    B -->|Applies exclusions| D["apply_hidden_decompilers() decbench/rendering/visibility.py"]
    D -->|Builds JSON chunks| E["build_payloads() decbench/rendering/aggregate.py"]
    E -->|Writes files| F["out_dir/data/*.json"]
    B -->|Renders root index| G["build_page() decbench/rendering/html.py"]
    G -->|Outputs HTML| H["out_dir/index.html"]
    B -->|Renders subpages| I["_write_view_subpages() decbench/rendering/site.py"]
    I -->|Outputs subpage dirs| J["out_dir/<view>/index.html"]
    
    subclass B function
    subclass D function
    subclass E function
    subclass G function
    subclass I function
    subclass F file
    subclass H file
    subclass J file
```
*Diagram 2: Site generation execution path from runtime models to the serialized output directory structure.*

Sources: `decbench/rendering/site.py:79-147]`, `decbench/rendering/html.py:1-45]()`

### Site Output Structure and Redirects

The `build_site` function [decbench/rendering/site.py:79-148]() prepares the publication directory by:
* Clearing and recreating `data/` and `fonts/` subdirectories [decbench/rendering/site.py:113-117]().
* Serializing payload dictionaries (aggregates, dataset, samples, hardest) into JSON files [decbench/rendering/site.py:140-141]().
* Copying font assets and site icons [decbench/rendering/site.py:135-138]().
* Emitting a `.nojekyll` file to prevent GitHub Pages from ignoring directories prefixed with underscores [decbench/rendering/site.py:56-58](), [decbench/rendering/site.py:131]().
* Writing a `CNAME` file if `pages_domain` is configured in `site.toml` [decbench/rendering/site.py:132-133]().
* Generating view-specific subpages and legacy redirect stubs for renamed views (e.g., redirecting old `distance` routes to the `data` view) [decbench/rendering/site.py:144-170]().

Sources: `decbench/rendering/site.py:56-170]`, `tests/test_publish_layout.py:1-198]()`

---

## Dataset Publishing & GitHub Pages Integration

The publication pipeline managed under `decbench/publish/layout.py` prepares datasets for distribution, handles decompiler exclusions, and synchronizes snapshots [tests/test_publish_layout.py:1-35]().

### Decompiler Exclusion and Privacy Gating

Certain decompiler artifacts must be scrubbed prior to public release due to licensing or confidentiality requirements (e.g., RevEng.AI's `ventris` submission, where decompiler output `.c` files must remain private) [tests/test_publish_layout.py:146-153](). 

The `strip_decompilers` utility function iterates through all dataset records—including `FunctionRecord`, `SampleEntry`, `HardestEntry`, and `HistoryPoint` collections—to completely remove references to excluded backend keys [tests/test_publish_layout.py:89-137]().

```python
# Conceptual representation of exclusion removal in tests/test_publish_layout.py
def test_strip_decompilers_removes_all_traces():
    fd = make_fd()
    removed = strip_decompilers(fd, [STRIPPED])
    assert removed == [STRIPPED]
    dumped = json.dumps(fd.model_dump(mode="json"))
    assert STRIPPED not in dumped
```
*Citations:* `tests/test_publish_layout.py:89-95]()`

Sources: `tests/test_publish_layout.py:1-198]`, `decbench/publish/layout.py:1-30]()`

---

# Page: Snapshots

# Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/rendering/content/snapshots.md](decbench/rendering/content/snapshots.md)
- [decbench/rendering/snapshots.py](decbench/rendering/snapshots.py)
- [site/data/snapshots/09-10-2026/aggregates.json](site/data/snapshots/09-10-2026/aggregates.json)
- [site/data/snapshots/09-10-2026/dataset.json](site/data/snapshots/09-10-2026/dataset.json)
- [site/data/snapshots/19-09-2026/aggregates.json](site/data/snapshots/19-09-2026/aggregates.json)
- [site/data/snapshots/19-09-2026/dataset.json](site/data/snapshots/19-09-2026/dataset.json)
- [snapshots/09-10-2026/aggregates.json](snapshots/09-10-2026/aggregates.json)
- [snapshots/09-10-2026/dataset.json](snapshots/09-10-2026/dataset.json)
- [snapshots/09-10-2026/meta.json](snapshots/09-10-2026/meta.json)
- [snapshots/19-09-2026/aggregates.json](snapshots/19-09-2026/aggregates.json)
- [snapshots/19-09-2026/dataset.json](snapshots/19-09-2026/dataset.json)
- [snapshots/19-09-2026/meta.json](snapshots/19-09-2026/meta.json)
- [snapshots/27-08-2026/meta.json](snapshots/27-08-2026/meta.json)
- [tests/test_snapshots.py](tests/test_snapshots.py)

</details>



## Purpose and Scope

The `Snapshots` subsystem in DecBench provides stable, frozen, dated scoreboards that allow researchers and developers to cite specific historical evaluations of binary decompilers. Because benchmark scores shift as decompiler backends, metric implementations, or datasets evolve, a snapshot freezes a specific point in time under `snapshots/` and materializes it into `site/data/snapshots/` during site generation [decbench/rendering/snapshots.py:1-23](). 

To prevent repository bloat, heavy payloads like `samples.json` (~31 MB) are deliberately excluded from snapshots; snapshots freeze the core small payloads (`aggregates.json` and `dataset.json`, totaling ~54 KB) alongside a descriptive metadata file (`meta.json`) [decbench/rendering/snapshots.py:3-9]().

Sources: [decbench/rendering/snapshots.py:1-23]()

---

## 1. Dual-Store Architecture and Layout

DecBench employs a two-tier directory model for snapshots to separate the canonical git-tracked archive from the deployable build artifact:

1. **Canonical Store (`snapshots/`)**: Tracked in Git, written exclusively via editorial action using the CLI (when a score-changing commit lands alongside `CHANGELOG.md`) [decbench/rendering/snapshots.py:11-16]().
2. **Derived Store (`site/data/snapshots/`)**: Materialized dynamically during the site build process. Because GitHub Pages only serves files within the deployable site tree, the builder copies active snapshots here. This folder is wiped and regenerated on every build [decbench/rendering/snapshots.py:17-19]().

```mermaid
graph TD
    CLI["decbench site snapshot"] -->|Writes| Canonical["snapshots/DD-MM-YYYY/"]
    Canonical -->|Frozen Payloads| Builder["decbench/rendering/snapshots.py write_snapshot_tree()"]
    Builder -->|Copies| Derived["site/data/snapshots/DD-MM-YYYY/"]
    Builder -->|Aggregates| Index["site/data/snapshots/index.json"]
    Derived --> GhPages["GitHub Pages Deployment"]
    Index --> GhPages
```
*Diagram 1: The dual-store snapshot ingestion and materialization pipeline mapping CLI execution to generated site assets.*

Sources: [decbench/rendering/snapshots.py:11-23]()

---

## 2. Snapshot Metadata and Payload Schema

Each snapshot directory corresponds to a specific date formatted in canonical `DD-MM-YYYY` form (or ISO `YYYY-MM-DD` during parsing) [decbench/rendering/snapshots.py:54-56](). A valid snapshot directory contains three core files:

* `meta.json`: Summary metadata, metrics, decompiler versions, and top leaders [snapshots/09-10-2026/meta.json:1-85]().
* `aggregates.json`: Complete aggregated scoring metrics across all projects and presets [site/data/snapshots/09-10-2026/aggregates.json:1]() (truncated).
* `dataset.json`: Structural dataset summary including project counts, line counts, and function distribution [site/data/snapshots/09-10-2026/dataset.json:1]().

### `meta.json` Structure

The `meta.json` file dictates what versions and decompilers are listed for that date. Below is an excerpt from a snapshot metadata file:

```json
{
  "date": "09-10-2026",
  "iso_date": "2026-10-09",
  "label": "Codex Astra 6 joins full set (optimized only)",
  "scoreboard": "DecBench Scoreboard",
  "version": "1.0",
  "generated_at": "2026-09-23T18:46:57.175986",
  "functions": 96103,
  "binaries": 770,
  "preset": "unoptimized",
  "decompilers": ["angr", "binja", "ida", "kuna"],
  "decompiler_versions": {
    "angr": "9.3.4",
    "binja": "5.3.9757",
    "ida": "9.2",
    "kuna": "1.515"
  },
  "leaders": [
    {"dec": "kuna", "name": "Kuna", "pct": 51.40}
  ]
}
```

Sources: [snapshots/09-10-2026/meta.json:1-85](), [site/data/snapshots/09-10-2026/aggregates.json:1](), [site/data/snapshots/09-10-2026/dataset.json:1]()

---

## 3. Implementation and Core Functions

The snapshot module `decbench/rendering/snapshots.py` implements parsing, discovery, indexing, and capturing logic.

### Key Classes and Functions

* **`Snapshot`**: A frozen dataclass storing the snapshot's parsed `day` (`date`), its storage `path` (`Path`), and its `meta` dictionary [decbench/rendering/snapshots.py:75-87]().
* **`parse_date(text: str) -> date`**: Accepts either `DD-MM-YYYY` or ISO `YYYY-MM-DD` strings, normalizing them to Python `date` objects [decbench/rendering/snapshots.py:94-106]().
* **`load_snapshots(root: Path | None) -> list[Snapshot]`**: Iterates through the snapshot root directory, validating the presence of `meta.json` and the frozen payloads (`aggregates.json`, `dataset.json`), returning a list sorted by date descending [decbench/rendering/snapshots.py:118-146]().
* **`build_index(snapshots: list[Snapshot]) -> list[dict[str, Any]]`**: Concatenates individual metadata dictionaries to generate `index.json` [decbench/rendering/snapshots.py:149-155]().
* **`write_snapshot_tree(data_dir: Path, snapshots: list[Snapshot]) -> None`**: Copies the frozen JSON payloads into `site/data/snapshots/` and serializes `index.json` [decbench/rendering/snapshots.py:158-174]().
* **`capture(...)`**: Freezes a built site's small payloads into a new dated folder within `snapshots_dir` [decbench/rendering/snapshots.py:176-188]().

```mermaid
classDiagram
class Snapshot {
    +date day
    +Path path
    +dict meta
    +name() str
}

class SnapshotManager {
    +parse_date(text) date
    +load_snapshots(root) list~Snapshot~
    +build_index(snapshots) list~dict~
    +write_snapshot_tree(data_dir, snapshots) void
    +capture(site_dir, snapshots_dir, day, label, note, force) Snapshot
}

SnapshotManager --> Snapshot : "produces and reads"
```
*Diagram 2: Code entity architecture of `decbench/rendering/snapshots.py` showing data classes and operational helpers.*

Sources: [decbench/rendering/snapshots.py:75-188]()

---

## 4. Snapshot Frontend Integration

The frontend client (`app.js`) interacts with snapshots via `index.json` generated by `build_index()`. When a user requests a URL parameter such as `?snapshot=09-10-2026`, the frontend state machine fetches the corresponding frozen payloads from `data/snapshots/09-10-2026/aggregates.json` and `dataset.json` instead of live endpoints.

Because `samples.json` is not preserved in snapshots [decbench/rendering/snapshots.py:3-9](), the View interface prompts users that side-by-side source code inspection requires switching back to live mode [decbench/rendering/content/snapshots.md:24-27]().

Sources: [decbench/rendering/snapshots.py:3-9](), [decbench/rendering/content/snapshots.md:1-37]()

---

# Page: Tooling & Testing

# Tooling & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [docker/compile.Dockerfile](docker/compile.Dockerfile)
- [projects/sailr/libacl.toml](projects/sailr/libacl.toml)
- [scripts/compile_all.py](scripts/compile_all.py)
- [scripts/finalize_results.py](scripts/finalize_results.py)
- [scripts/rebuild_function_data.py](scripts/rebuild_function_data.py)
- [scripts/repair_decompiled_flags.py](scripts/repair_decompiled_flags.py)
- [tests/test_compile_all_driver.py](tests/test_compile_all_driver.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the operational scripts, container images, and testing infrastructure that drive the `decbench` binary decompiler benchmark. Decbench relies on a robust suite of containerized environments, standalone Python drivers, and regression tests to manage compilation, execution, and artifact verification across diverse decompiler backends.

For deep technical details, implementation specifics, and execution guides, refer to the child pages:
- Operational Scripts: See [Operational Scripts](#7.1)
- Docker Images: See [Docker Images](#7.2)
- Test Suite: See [Test Suite](#7.3)

---

## 7.1 Operational Scripts
Decbench provides orchestration scripts under the `scripts/` directory to handle bulk corpus compilation, result finalization, tree auditing, and flag repair. These drivers interface directly with core pipeline components to enable parallelized builds and reproducible scoreboards without manual intervention.

The compilation driver `scripts/compile_all.py` [scripts/compile_all.py:1-198]() manages parallel builds using a process pool [scripts/compile_all.py:153-157]() and persists binaries under structured output directories for subsequent decompiler evaluation stages. Results finalization and integrity auditing are handled by `scripts/finalize_results.py` [scripts/finalize_results.py:1-77](), while auxiliary repair tools like `scripts/repair_decompiled_flags.py` [scripts/repair_decompiled_flags.py:1-174]() and `scripts/rebuild_function_data.py` [scripts/rebuild_function_data.py:1-267]() maintain dataset consistency across overlay updates.

Diagram: Operational Scripts to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["BulkCompilationDriver"] -->|drives| CS1["compile_project"]
        NS2["ResultFinalizer"] -->|invokes| CS2["finalize_tree"]
        NS3["FlagRepairUtility"] -->|mutates| CS3["FunctionData"]
        NS4["DataRebuilder"] -->|reads| CS4["DiskReader"]
    end
    subgraph "CodeEntitySpace"
        CE1["scripts/compile_all.py"] -->|calls| CC1["decbench.pipeline.compile::compile_project"]
        CE2["scripts/finalize_results.py"] -->|calls| CC2["decbench.results_store::finalize_tree"]
        CE3["scripts/repair_decompiled_flags.py"] -->|updates| CC3["decbench.models.function_data::FunctionData"]
        CE4["scripts/rebuild_function_data.py"] -->|uses| CC4["DiskReader"]
    end
```
Sources: [scripts/compile_all.py:1-198](), [scripts/finalize_results.py:1-77](), [scripts/repair_decompiled_flags.py:1-38](), [scripts/rebuild_function_data.py:1-70]()

For details, see [Operational Scripts](#7.1).

---

## 7.2 Docker Images
To isolate build environments and decompiler dependencies, Decbench uses containerized tooling defined in the `docker/` directory. The compilation image `docker/compile.Dockerfile` [docker/compile.Dockerfile:1-42]() provides cross-compilation toolchains (including `gcc-arm-none-eabi` and `mingw-w64`) and build utilities without dragging in heavy static analysis frameworks like angr or Ghidra.

Containers mount the host repository workspace at runtime [docker/compile.Dockerfile:5-7]() to execute build verification tasks, compile target projects across multiple optimization tiers, and invoke backend-specific runner scripts.

Diagram: Container Environment Architecture
```mermaid
graph TD
    subgraph "ContainerEnvironment"
        DC["docker/compile.Dockerfile"] -->|configures| ENV["DEBIAN_FRONTEND=noninteractive"]
        ENV -->|installs| TC["gcc-arm-none-eabi & i686-w64-mingw32-gcc"]
        TC -->|mounts| WS["/workspace volume"]
        WS -->|executes| EX["scripts/compile_all.py"]
    end
```
Sources: [docker/compile.Dockerfile:1-42]()

For details, see [Docker Images](#7.2).

---

## 7.3 Test Suite
The test suite under `tests/` ensures functional correctness across benchmark drivers, compilation checks, and metric extraction pipelines. Tests are executed via `pytest` and validate helper routines such as binary output counting, PE/ELF magic validation, and task generation logic.

For instance, `tests/test_compile_all_driver.py` [tests/test_compile_all_driver.py:1-41]() verifies output counting mechanisms for PE binaries [tests/test_compile_all_driver.py:27-34]() and ensures optimization level constraints are correctly parsed from project TOML configurations [tests/test_compile_all_driver.py:36-41]().

Diagram: Test Suite Layout and Execution
```mermaid
graph TD
    subgraph "TestingInfrastructure"
        TP["tests/test_compile_all_driver.py"] -->|imports| DR["scripts/compile_all.py"]
        DR -->|tests| CO["_count_outputs"]
        DR -->|tests| BT["build_tasks"]
        TP -->|asserts| PE["_minimal_pe"]
    end
```
Sources: [tests/test_compile_all_driver.py:1-41]()

For details, see [Test Suite](#7.3).

---

# Page: Operational Scripts

# Operational Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/models/decompilation.py](decbench/models/decompilation.py)
- [decbench/pipeline/executor.py](decbench/pipeline/executor.py)
- [decbench/utils/langs.py](decbench/utils/langs.py)
- [scripts/cps_compile_smoke.py](scripts/cps_compile_smoke.py)
- [scripts/decompile_one.py](scripts/decompile_one.py)
- [scripts/finalize_results.py](scripts/finalize_results.py)
- [scripts/rebuild_function_data.py](scripts/rebuild_function_data.py)
- [scripts/reeval_ged.py](scripts/reeval_ged.py)
- [scripts/repair_decompiled_flags.py](scripts/repair_decompiled_flags.py)
- [scripts/run_small.py](scripts/run_small.py)
- [tests/test_cpp_support.py](tests/test_cpp_support.py)

</details>



## Purpose and Scope

The `scripts/` directory houses the operational drivers, orchestration entrypoints, re-evaluation scripts, database/tree repair utilities, and integration smoke tests for DecBench [scripts/run_small.py:1-26](), [scripts/finalize_results.py:1-20](). While core pipeline logic resides in `decbench/pipeline/` and metric calculation resides in `decbench/metrics/`, the operational scripts manage process isolation, resource scoping, incremental dataset reconstruction, metric re-scoring across historical checkpoints, and finalization gating.

---

## Pipeline Drivers & Execution Harnesses

The operational drivers manage the end-to-end benchmark workflow, handling compilation, multi-backend decompilation, and evaluation stages either at full scale or via fast validation subsets [scripts/run_small.py:1-16](), [decbench/pipeline/executor.py:1-125]().

### Pipeline Execution Architecture (`PipelineExecutor`)
The main benchmark orchestration class `PipelineExecutor` (`decbench.pipeline.executor.PipelineExecutor`) manages the multi-stage evaluation pipeline [decbench/pipeline/executor.py:117-124](). It consumes a `PipelineConfig` instance [decbench/pipeline/executor.py:41-101]() to govern execution flags (`skip_compile`, `skip_decompile`, `skip_evaluate`), parallel worker allocation, binary sample filtering (`binary_limit`, `binary_sample`) [decbench/pipeline/executor.py:64-100](), and executes compilation (`compile_projects`) [decbench/pipeline/executor.py:12-15](), binary filtering [decbench/pipeline/executor.py:164-192](), decompilation, and evaluation.

### Small-Dataset Driver (`run_small.py`)
`scripts/run_small.py` provides an isolated, fast validation pass over already-compiled binaries without triggering a full re-compilation cycle [scripts/run_small.py:1-26](). It discovers ELF binaries and preprocessed sources under cached project directories [scripts/run_small.py:79-83]() and executes decompilers via isolated helper processes [scripts/run_small.py:85-137]().

### Subprocess Isolation (`decompile_one.py`)
To prevent native crash cascades, state leakage from Java/JVM backends (such as Ghidra via `pyghidra`), and thread deadlocks after `angr` initialization, individual binary decompilation tasks are delegated to `scripts/decompile_one.py` [scripts/decompile_one.py:1-16]() via a short-lived subprocess [scripts/run_small.py:85-89](). This wrapper enforces external SIGKILL boundaries on runaway native code and pickles partial progress safely [scripts/decompile_one.py:44-59]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL["Natural Language Space"]

    NL["Small Dataset Run"] -->|Invokes| scriptRunSmall["scripts/run_small.py"]
    scriptRunSmall -->|Spawns Subprocess| scriptDecOne["scripts/decompile_one.py"]
    scriptDecOne -->|Calls Core Function| funcDecompileBin["decbench.pipeline.decompile.decompile_binary"]
    
    NL["Full Benchmark Pipeline"] -->|Instantiates| classPipeExec["decbench.pipeline.executor.PipelineExecutor"]
    classPipeExec -->|Invokes Compilation| funcCompileProj["decbench.pipeline.compile.compile_projects"]
    classPipeExec -->|Invokes Decompilation| funcDecompileProj["decbench.pipeline.decompile.decompile_projects"]
    classPipeExec -->|Invokes Evaluation| funcEvaluateProj["decbench.pipeline.evaluate.evaluate_projects"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Bridge from execution concepts to pipeline and driver code entities.*

Sources: [scripts/run_small.py:1-137](), [scripts/decompile_one.py:1-60](), [decbench/pipeline/executor.py:41-192]()

---

## Re-evaluation Utilities (`reeval_*`)

Re-evaluation scripts allow metric recalculation over existing results trees without requiring expensive re-compilation or re-decompilation phases [scripts/reeval_ged.py:1-28]().

### Graph Edit Distance Re-scoring (`reeval_ged.py`)
`scripts/reeval_ged.py` recomputes Graph Edit Distance (GED) metrics over an existing results tree using header-stripped source CFGs (`decbench.utils.cfg.strip_system_headers`) [scripts/reeval_ged.py:1-18](). 
* **Motivation**: Full preprocessed `.i` files contain 80–98% inlined system headers, causing Joern to time out on large functions and silently dropping source CFGs [scripts/reeval_ged.py:5-9](). Stripping system headers while retaining compiler macro resolutions speeds up parsing [scripts/reeval_ged.py:7-9]().
* **Execution Flow**: Operates in two parallel phases using the `spawn` multiprocessing context to avoid thread-deadlock issues with `angr` [scripts/reeval_ged.py:11-18]():
  1. **Source CFG Extraction**: Builds content-deduplicated source CFGs cached under `<results>/ged_src/v*/` [scripts/reeval_ged.py:13-15]().
  2. **Metric Evaluation**: Parses stored decompiled `.c` files, computing GED for functions with matching source CFGs, outputting a mapping to `<results>/ged_new.json` [scripts/reeval_ged.py:15-17]().

Sources: [scripts/reeval_ged.py:1-28]()

---

## Aggregation and Finalization (`finalize_results.py`)

`scripts/finalize_results.py` serves as the canonical CLI utility for rebuilding derived scorecard models and summary artifacts (`function_results.json`, `scoreboard.toml`) from checkpoint fragments and overlays [scripts/finalize_results.py:1-20]().

* **Invariants**: Finalization operates unconditionally across all projects in a tree, binds the sample-set to its frozen manifest, and guards against unexpected coverage shrinkage [scripts/finalize_results.py:1-10]().
* **Guards & Auditing**: If coverage regressions are detected without explicit override flags (`--allow-drops`), it raises `CoverageRegressionError` [scripts/finalize_results.py:52-62](). Running with `--audit` executes a gap scan, exiting with status `1` if any `SILENT-DROP` anomalies are identified [scripts/finalize_results.py:47-50]().

Sources: [scripts/finalize_results.py:1-77]()

---

## Repair, Rebuild & Audit Utilities

Data correction and layout maintenance scripts reconcile discrepancies between on-disk artifacts and aggregated score databases [scripts/repair_decompiled_flags.py:1-28](), [scripts/rebuild_function_data.py:1-16]().

### Decompiled Flag Repair (`repair_decompiled_flags.py`)
`scripts/repair_decompiled_flags.py` rectifies corrupted per-(function, decompiler) execution flags in `function_results.json` [scripts/repair_decompiled_flags.py:1-6]():
1. **Flag Flips**: Corrects boolean flags set to `False` or missing where the function's block marker (`// Function: <name> @ <address>`) actually exists in the stored artifact (`<opt>/<proj>/decompiled/<dec>_<stem>.c`) [scripts/repair_decompiled_flags.py:8-13]().
2. **LLM Off-Slice Pruning**: Scoped backends (such as `codex` and `claude-code`) only target functions listed in `sample_set_manifest.json`. Finalization passes can introduce phantom failure flags for unattempted functions; this utility prunes unattempted keys from results collections unless actual score anomalies exist [scripts/repair_decompiled_flags.py:15-22]().

### Function Data Rebuild (`scripts/rebuild_function_data.py`)
`scripts/rebuild_function_data.py` rebuilds aggregated function data and scoreboard models following metric updates (such as `reeval_bytematch`) without triggering re-decompilation [scripts/rebuild_function_data.py:1-16](). It reconstructs difficulty-tiered side-by-side sample entries and worst-performing function lists (`HardestEntry`) directly from disk caches [scripts/rebuild_function_data.py:89-170]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL["Natural Language Space"]

    NL["Finalize Tree"] -->|Invokes CLI| scriptFinalize["scripts/finalize_results.py"]
    scriptFinalize -->|Calls Core Aggregator| funcFinalizeTree["decbench.results_store.finalize_tree"]
    scriptFinalize -->|Guards Regressions| classCoverageErr["decbench.results_store.CoverageRegressionError"]

    NL["Repair Flags"] -->|Invokes CLI| scriptRepair["scripts/repair_decompiled_flags.py"]
    scriptRepair -->|Loads Manifest| funcLoadAttempted["scripts/repair_decompiled_flags.py::load_attempted"]
    scriptRepair -->|Mutates Flags| funcFixFlags["scripts/repair_decompiled_flags.py::fix_flags"]

    NL["Rebuild Function Data"] -->|Invokes Script| scriptRebuild["scripts/rebuild_function_data.py"]
    scriptRebuild -->|Reads Disk Artifacts| classDiskReader["scripts/rebuild_function_data.py::DiskReader"]
    scriptRebuild -->|Builds Samples| funcBuildSamples["scripts/rebuild_function_data.py::build_samples"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Bridge from data maintenance concepts to utility code entities.*

Sources: [scripts/finalize_results.py:1-77](), [scripts/repair_decompiled_flags.py:1-163](), [scripts/rebuild_function_data.py:1-170]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/decompilers/raw/__init__.py](decbench/decompilers/raw/__init__.py)
- [decbench/decompilers/raw/glaurung_raw.py](decbench/decompilers/raw/glaurung_raw.py)
- [docker/README.md](docker/README.md)
- [docker/glaurung.Dockerfile](docker/glaurung.Dockerfile)
- [docker/llm-agents.Dockerfile](docker/llm-agents.Dockerfile)
- [docker/r2dec-decompile.py](docker/r2dec-decompile.py)
- [docker/r2dec.Dockerfile](docker/r2dec.Dockerfile)
- [tests/test_glaurung_decompilers.py](tests/test_glaurung_decompilers.py)
- [tests/test_raw_line_provenance.py](tests/test_raw_line_provenance.py)

</details>



## Purpose and Scope

The `docker/` directory houses the container definitions, Dockerfiles, and in-container entry scripts for DecBench components that require isolated environments, cross-compilation toolchains, or external command-line decompiler runtimes [docker/README.md:1-5](). Unlike the canonical in-process native decompiler backends (`angr`, `ghidra`, `ida`, `binja`) [decbench/decompilers/raw/__init__.py:1-12](), external CLI backends (`retdec`, `reko`, `r2dec`, `glaurung`) execute inside pre-built Docker containers [docker/README.md:3-12](). Additionally, the directory supplies specialized utility images for cross-compilation (`compile.Dockerfile`) and containerized LLM coding agents (`llm-agents.Dockerfile`) [docker/README.md:93-116]().

---

## Decompiler Backend Container Architecture

DecBench invokes external decompiler tools through a standardized container execution harness managed by base classes such as `DockerizedDecompiler`. At runtime, the host mounts the target binary read-only into the container under `/in/<name>` and binds a temporary host directory to `/work` for output artifacts [docker/README.md:50-53](). 

Network access is disabled, and execution bounds are enforced via memory and CPU tracking arguments [decbench/decompilers/raw/glaurung_raw.py:82-91](). Images are never implicitly auto-built during benchmark execution to avoid unexpected multi-minute compilation delays; instead, they must be explicitly built via the CLI or checked via `is_available()` [docker/README.md:26-34]().

```mermaid
graph TD
    HostRunner[""run_benchmark.py / CLI""] -->|"invokes"| RawGlaurungDecompiler[""RawGlaurungDecompiler (glaurung_raw.py)""]
    RawGlaurungDecompiler -->|"checks availability via"| ImageInspect[""_image_present() / docker image inspect""]
    ImageInspect -->|"spawns via"| DockerRun[""docker run --rm -v /in/<bin>:/in/bin:ro""]
    DockerRun -->|"executes container entrypoint"| GlaurungBin[""glaurung decompile (glaurung.Dockerfile)""]
    GlaurungBin -->|"emits JSON payload"| HostOutput[""DecompilationResult / VariableInfo""]

    sub5[""Natural Language Space to Code Entity Space Mapping""]
    style sub5 fill:none,stroke:none
```
*Figure 1: Container execution data flow mapping the Python decompiler driver to the underlying Docker image and binary entrypoint.*

Sources: [docker/README.md:1-53](), [decbench/decompilers/raw/glaurung_raw.py:121-178]()

---

## Decompiler Backend Images

DecBench packages four external decompiler backends as Docker images [docker/README.md:3-12](). Each backend follows distinct packaging strategies and parsing requirements:

| Backend | Spec ID | Image Tag | Dockerfile | Native Support / Execution Mode |
|---|---|---|---|---|
| RetDec | `retdec` | `decbench/retdec:latest` | `retdec.Dockerfile` | Docker-only, whole-program C emission [docker/README.md:8-16]() |
| Reko | `reko` | `decbench/reko:latest` | `reko.Dockerfile` | Docker-only, .NET 8 SDK multi-stage build [docker/README.md:9-68]() |
| r2dec | `r2dec` | `decbench/r2dec:6.2.0` | `r2dec.Dockerfile` | Docker-only, radare2 plugin execution [docker/README.md:10-21]() |
| Glaurung | `glaurung` | `decbench/glaurung:latest` | `glaurung.Dockerfile` | Optional Native CLI or Docker container fallback [docker/README.md:11-89]() |

### Glaurung (`glaurung.Dockerfile`)
The Glaurung container packages a Rust-based LLIR decompiler pipeline [docker/glaurung.Dockerfile:1-64](). Built using a multi-stage Python 3.12 slim and Rust toolchain image, it clones a pinned or resolved Git reference (`GLAURUNG_REF`), compiles it using `uv` [docker/glaurung.Dockerfile:25-42](), and embeds the immutable commit hash at `/opt/glaurung.rev` [docker/glaurung.Dockerfile:38-58](). At runtime, `RawGlaurungDecompiler` inspects local binaries or falls back to the container to execute address-scoped decompilation (`--vas`) [decbench/decompilers/raw/glaurung_raw.py:16-30]().

### r2dec (`r2dec.Dockerfile` and `r2dec-decompile.py`)
The r2dec image builds radare2 (`R2_REF=6.2.0`) and the r2dec-js meson plugin (`R2DEC_REF=6.2.0`) on Ubuntu 22.04 [docker/r2dec.Dockerfile:5-33](). It validates the `pdd` decompiler command during build time [docker/r2dec.Dockerfile:32](). The entrypoint script `r2dec-decompile.py` loads the binary via `r2pipe`, executes radare2 analysis (`aaa`), and extracts per-function C code and variable metadata [docker/r2dec-decompile.py:1-45]().

Sources: [docker/README.md:1-92](), [docker/glaurung.Dockerfile:1-64](), [docker/r2dec.Dockerfile:1-38](), [docker/r2dec-decompile.py:1-45]()

---

## Compilation and Agent Utility Images

In addition to decompiler backends, the `docker/` directory defines operational container images required for building cross-platform targets and running containerized LLM coding agents [docker/README.md:93-116]().

```mermaid
graph TD
    CompileScript[""scripts/compile_all.py""] -->|"runs inside"| CompileDocker[""decbench-compile (compile.Dockerfile)""]
    CompileDocker -->|"cross-compiles"| CPSBins[""CPS / ARM Cortex-M Firmware Binaries""]

    LLMBackend[""decbench/decompilers/llm_dec.py""] -->|"bind-mounts credentials into"| AgentDocker[""decbench/llm-agents (llm-agents.Dockerfile)""]
    AgentDocker -->|"executes CLI with inspection tools"| ClaudeCode[""claude-code / kimi-code CLI""]

    sub6[""Code Entity Space Mapping for Utility Containers""]
    style sub6 fill:none,stroke:none
```
*Figure 2: Architectural bridge showing utility container integration with benchmark compilation scripts and LLM agent harnesses.*

### Cross-Compilation Image (`compile.Dockerfile`)
The `decbench-compile` image provides a slim cross-compilation environment containing target toolchains (such as ARM and MinGW/PE compilers) required by `scripts/compile_all.py` [docker/README.md:95-107](). Unlike decompiler backend images which use the `docker/` directory as their build context, `compile.Dockerfile` is built from the repository root context to enable proper bind-mounting of project TOML recipes [docker/README.md:99-104]().

### LLM Agents Image (`llm-agents.Dockerfile`)
The `decbench/llm-agents:latest` container packages Node.js 22 with the `claude-code` and `kimi-code` CLI tools alongside a curated set of binary inspection utilities (`objdump`, `readelf`, `nm`, `strings`, `xxd`, `file`) [docker/llm-agents.Dockerfile:29-43](). To preserve security, the image contains zero API credentials; instead, the host benchmark harness bind-mounts local token directories (`~/.claude`, `~/.kimi-code`) read-only at runtime [docker/llm-agents.Dockerfile:5-25]().

Sources: [docker/README.md:93-116](), [docker/llm-agents.Dockerfile:1-49]()

---

## In-Container Drivers and Entry Scripts

External tools that output whole-program files or complex JSON structures rely on in-container Python or shell wrapper scripts located in `docker/`:

* `r2dec-decompile.py`: Invoked as `python3 r2dec-decompile.py /in/<binary> /work/out.json [/work/targets.json]`, this script acts as the entrypoint for `decbench/r2dec:6.2.0` [docker/r2dec-decompile.py:4-7](). It filters functions based on host-provided DWARF instruction addresses (tolerant of ARM Thumb T-bits) and serializes structured variable accesses (`afvRj`, `afvWj`) alongside line mappings [docker/r2dec-decompile.py:57-185]().
* `reko-decompile.sh`: Copied into `/opt/reko/decompile.sh` inside the Reko container, this script invokes Reko's headless command-line driver and consolidates emitted C files into `/work/out.c` for host-side function splitting [docker/README.md:61-68]().

Sources: [docker/README.md:61-126](), [docker/r2dec-decompile.py:1-185]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_decompilers.py](tests/test_decompilers.py)
- [tests/test_dockerized_decompilers.py](tests/test_dockerized_decompilers.py)
- [tests/test_e2e_pipeline.py](tests/test_e2e_pipeline.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_reeval_ged.py](tests/test_reeval_ged.py)
- [tests/test_visibility.py](tests/test_visibility.py)

</details>



The DecBench test suite, located under `tests/`, validates the end-to-end decompilation pipeline, individual decompiler backend plugins, metric calculations, data models, rendering visibility filters, and scoring audits. The suite relies on `pytest` as the test runner and incorporates both isolated unit tests and integration tests with conditional execution guards for optional or containerized dependencies [tests/test_e2e_pipeline.py:10-43](), [tests/test_dockerized_decompilers.py:1-7]().

---

## 1. Test Suite Layout and Organization

The testing architecture is partitioned by functional subsystem. The key test modules and their primary responsibilities include:

* `tests/test_models.py`: Validates data structures for projects, compilation configurations, decompilation outputs, metrics, and scoreboards [tests/test_models.py:1-24]().
* `tests/test_metrics.py`: Tests the `MetricRegistry`, GED calculations, degenerate source CFG guards, and graph isomorphism bypasses [tests/test_metrics.py:1-175]().
* `tests/test_decompilers.py`: Exercises native decompiler registrations, instantiation, smoke decompilation, and Hex-Rays argument ordering corrections [tests/test_decompilers.py:1-180]().
* `tests/test_dockerized_decompilers.py`: Tests dockerized backend availability checks, version parsing, C-function splitting, and ELF symbol mapping [tests/test_dockerized_decompilers.py:1-196]().
* `tests/test_e2e_pipeline.py`: Runs end-to-end pipeline validation using the example project, registry verification, aggregation, and scoreboard generation [tests/test_e2e_pipeline.py:1-192]().
* `tests/test_reeval_ged.py`: Validates historical GED reevaluation audits, legacy parse mode reconciliation, and checkpoint binding [tests/test_reeval_ged.py:1-220]().
* `tests/test_visibility.py`: Verifies render-time hiding and filtering of experimental or unpublished decompilers [tests/test_visibility.py:1-147]().

```mermaid
graph TD
    sub5[""tests/test_models.py""] -->|"Validates"| M1[""ProjectConfig & Scoreboard""]
    sub1[""tests/test_metrics.py""] -->|"Validates"| M2[""GEDMetric & MetricRegistry""]
    sub2[""tests/test_decompilers.py""] -->|"Validates"| M3[""DecompilerRegistry & RawIDADecompiler""]
    sub3[""tests/test_dockerized_decompilers.py""] -->|"Validates"| M4[""DockerizedDecompiler & split_c_functions""]
    sub4[""tests/test_e2e_pipeline.py""] -->|"Validates"| M5[""TestScoringPipeline & ExampleProject""]
    sub6[""tests/test_reeval_ged.py""] -->|"Validates"| M6[""reeval_ged & select_legacy_parse_mode""]
    sub7[""tests/test_visibility.py""] -->|"Validates"| M7[""apply_hidden_decompilers & build_site""]

    Sources: tests/test_metrics.py:1-25, tests/test_decompilers.py:63-83, tests/test_dockerized_decompilers.py:21-34, tests/test_e2e_pipeline.py:49-79, tests/test_reeval_ged.py:11-26, tests/test_visibility.py:15-27, tests/test_models.py:14-22
```

Sources: `tests/test_metrics.py:1-25()`, `tests/test_decompilers.py:63-83()`, `tests/test_dockerized_decompilers.py:21-34()`, `tests/test_e2e_pipeline.py:49-79()`, `tests/test_reeval_ged.py:11-26()`, `tests/test_visibility.py:15-27()`, `tests/test_models.py:14-22()`

---

## 2. Fixtures and Example Project (`tests/example_project/`)

Integration and compilation tests rely on a localized fixture project (`tests/example_project/`) containing minimal C source files (`example.c`) and a `Makefile` [tests/test_e2e_pipeline.py:44-67](). 

Additionally, module-scoped pytest fixtures such as `tiny_binary` in `tests/test_decompilers.py` dynamically compile a small C snippet (`TINY_C_SOURCE`) with DWARF debug information (`-g`) under `-O0`, allowing smoke tests to execute native backends on an actual ELF binary if system compilers (`cc` / `gcc`) and decompiler libraries are present [tests/test_decompilers.py:16-60]().

```mermaid
graph TD
    A[""TINY_C_SOURCE""] -->|"gcc -g -O0"| B[""tiny_binary Path""]
    B -->|"DecompilerRegistry.get(name)"| C[""RawDecompiler.decompile_binary""]
    C -->|"Produces"| D[""FunctionDecompilation""]
    
    Sources: tests/test_decompilers.py:16-60, tests/test_decompilers.py:172-188
```

Sources: `tests/test_decompilers.py:16-60()`, `tests/test_decompilers.py:172-188()`

---

## 3. Unit vs. End-to-End Coverage

The test suite is structured to separate fast, pure-python unit tests from heavy external integration checks:

* **Unit Coverage**: Tests like `TestMetricRegistry`, `TestProjectModels`, and `TestMetricModels` run without external binaries or container runtimes, directly asserting class behaviors, TOML serialization, metric aggregation formulas, and scoreboard building [tests/test_metrics.py:11-61](), [tests/test_models.py:24-107](), [tests/test_e2e_pipeline.py:97-181]().
* **End-to-End & Conditional Coverage**: Tests involving native decompiler plugins (`angr`, `ida`, `ghidra`, `binja`) or dockerized backends (`reko`, `retdec`, `r2dec`) check availability via `DecompilerRegistry.get(name).is_available()` or Docker daemon probes. If dependencies or daemon sockets are absent, tests skip cleanly rather than failing the build [tests/test_decompilers.py:38-43()`, `tests/test_dockerized_decompilers.py:64-70()`, `tests/test_dockerized_decompilers.py:168-171()`.

```mermaid
graph TD
    A[""pytest run""] --> B{""Environment Check""}
    B -->|""Pure Python / Models / Registry""| C[""Unit Tests (Always Run)""]
    B -->|""Docker / Native Tool / Binary""| D{""Tool Available?""}
    D -->|""Yes""| E[""Integration / E2E Tests""]
    D -->|""No""| F[""pytest.skip()""]

    Sources: tests/test_decompilers.py:38-43, tests/test_dockerized_decompilers.py:64-70, tests/test_e2e_pipeline.py:97-181
```

Sources: `tests/test_decompilers.py:38-43()`, `tests/test_dockerized_decompilers.py:64-70()`, `tests/test_e2e_pipeline.py:97-181()`

---

## 4. Backend-Specific and Tooling Tests

Backend modules include specialized test coverage for tool-specific quirks and data parsing:

* **IDA Argument Ordering**: `TestIDAArgumentOrder` ensures that `RawIDADecompiler._extract_variables` aligns local variables and arguments correctly by consulting `cfunc.argidx` rather than relying solely on raw memory allocation enumeration from `get_lvars()` [tests/test_decompilers.py:116-165]().
* **C-Function Splitting**: `TestDockerizedDecompilers` exercises `split_c_functions` to verify robust brace-balancing across string literals, multiline formatting, and alternate header conventions produced by external tools like `reko` and `retdec` [tests/test_dockerized_decompilers.py:130-152]().
* **Visibility Filters**: `tests/test_visibility.py` asserts that `apply_hidden_decompilers` correctly strips hidden backends (e.g. `phoenix`, `retdec`) from aggregate payloads, scoring maps, and rendered site outputs without mutating input model instances [tests/test_visibility.py:1-147]().

```mermaid
graph TD
    A[""RawIDADecompiler._extract_variables""] --> B[""Check cfunc.argidx""]
    B -->|""Present""| C[""Map Argument Index Order""]
    B -->|""Absent""| D[""Fallback to Enumeration Order""]
    
    E[""split_c_functions""] --> F[""Balance Braces & Strings""]
    F --> G[""Extract Individual Functions""]

    Sources: tests/test_decompilers.py:116-165, tests/test_dockerized_decompilers.py:130-152
```

Sources: `tests/test_decompilers.py:116-165()`, `tests/test_dockerized_decompilers.py:130-152()`

---

## 5. Metric-Specific and Audit Tests

Metric implementations and reevaluation scripts are heavily unit-tested to prevent score regressions:

* **GED Guards**: `TestGEDMetric` verifies that missing CFGs return `float("inf")`, and that degenerate source CFGs ($<=1$ node) are strictly excluded rather than receiving spurious finite scores [tests/test_metrics.py:75-126](). It also confirms that large isomorphic CFGs bypass the VJ-GED size cutoff limit [tests/test_metrics.py:163-195]().
* **GED Reevaluation Audits**: `tests/test_reeval_ged.py` verifies legacy parse mode selections (`select_legacy_parse_mode`), checkpoint metadata SHA256 binding (`checkpoint_metadata`), and strict provenance input requirements for full-tree GED reevaluation scripts [tests/test_reeval_ged.py:1-220]().

```mermaid
graph TD
    A[""GEDMetric.compute_for_function""] --> B{""Source CFG Valid?""}
    B -->|""Nodes <= 1 (Degenerate)""] --> C[""Return inf (Excluded)""]
    B -->|""Nodes > 1""| D{""Isomorphic?""}
    D -->|""Yes""| E[""Return 0.0 (Method: isomorphism)""]
    D -->|""No""| F{""Graph Size > GED_MAX_NODES?""}
    F -->|""Yes""| G[""Approximate via VJ-GED""]
    F -->|""No""| H[""Exact GED Calculation""]

    Sources: tests/test_metrics.py:88-126, tests/test_metrics.py:163-195
```

Sources: `tests/test_metrics.py:88-126()`, `tests/test_metrics.py:163-195()`

---

# Page: Glossary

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