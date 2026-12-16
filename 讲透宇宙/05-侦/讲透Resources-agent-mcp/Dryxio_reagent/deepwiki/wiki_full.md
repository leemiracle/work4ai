# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-setup.md](docs/agent-setup.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/tooling-upgrade-plan.md](docs/tooling-upgrade-plan.md)
- [pyproject.toml](pyproject.toml)
- [src/re_agent/backend/ghidra_bridge.py](src/re_agent/backend/ghidra_bridge.py)
- [tests/fixtures/sample_config.yaml](tests/fixtures/sample_config.yaml)

</details>



## Purpose and Scope

ReAgent is an open-source AI reverse-engineering agent that leverages Ghidra and Large Language Models—including Claude, Codex, and OpenAI-compatible models—to autonomously reconstruct, verify, and validate C/C++ functions from compiled binaries [README.md:8-13](). This document serves as the top-level parent page for the ReAgent documentation wiki, detailing the high-level architecture, pipeline flow, repository layout, and navigation to specialized child pages.

Sources: [README.md:8-13]()

## High-Level Architecture

ReAgent is organized as a layered processing pipeline [docs/architecture.md:3-13](). Binary evidence is extracted via a pluggable backend protocol, processed through an iterative reverser/checker feedback loop, validated against structural and build/test gates, and evaluated for semantic parity before final reporting [README.md:30-44]().

Title: "ReAgent Pipeline Execution Flow"
```mermaid
graph TD
    Title["ReAgent Pipeline Execution Flow"]
    CLI["re_agent.cli.main:main"] --> Config["re_agent.config.loader"]
    Config --> Orch["re_agent.orchestrator"]
    Orch --> Backend["re_agent.backend.ghidra_bridge:GhidraBridgeBackend"]
    Backend --> Loop["re_agent.agents.loop"]
    Loop --> Verifier["re_agent.verification.candidate"]
    Verifier --> Parity["re_agent.verification.parity"]
    Parity --> Reports["re_agent.reports"]
```

Sources: [README.md:30-44](), [docs/architecture.md:3-13](), [pyproject.toml:52]()

## Repository Layout and Code Entities

The codebase structure maps directly to the system layers, separating CLI dispatch, core data models, orchestration runners, LLM providers, and verification logic into modular packages under `src/re_agent/` [pyproject.toml:60]().

Title: "Code Entity Space Mapping for Core Subsystems"
```mermaid
graph LR
    Title["Code Entity Space Mapping for Core Subsystems"]
    subgraph "Entry Point"
    CLI["re_agent.cli.main:main"]
    end
    subgraph "Backend Layer"
    Bridge["re_agent.backend.ghidra_bridge:GhidraBridgeBackend"]
    end
    subgraph "Agent Layer"
    Loop["re_agent.agents.loop"]
    end
    subgraph "Verification Layer"
    Candidate["re_agent.verification.candidate:CandidateValidator"]
    end
    CLI --> Bridge
    Bridge --> Loop
    Loop --> Candidate
```

Sources: [pyproject.toml:52-60](), [src/re_agent/backend/ghidra_bridge.py:22-34]()

## Child Pages

For detailed documentation on specific subsystems, refer to the following child pages:

- [Getting Started](#1.1) — Installation (`auto-re-agent[headless]`), Ghidra bridge setup, `re-agent init` profiles, and executing a first reverse run [README.md:95-148]().
- [Packaging, CI and Releases](#1.2) — `pyproject.toml` metadata and optional dependencies, ruff/mypy/pytest linting and test configuration, GitHub Actions workflows, and release conventions [pyproject.toml:45-85]().
- [Examples](#1.3) — The `examples/gta_timer` differential-harness example, covering `reference.py`, `build_candidate.py`, and running emulation benchmarks [docs/architecture.md:39-41]().

Sources: [README.md:95-148](), [pyproject.toml:45-85](), [docs/architecture.md:39-41]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.md](docs/getting-started.md)
- [src/re_agent/cli/cmd_init.py](src/re_agent/cli/cmd_init.py)

</details>



## Purpose and Scope

This document details the initial setup, environment bootstrapping, profile initialization via `cmd_init`, configuration semantics, and the execution of the first reverse-engineering run using the `auto-re-agent` package and its Ghidra bridge backend [docs/getting-started.md:1-58]().

---

## Installation

ReAgent is distributed via PyPI under the package name `auto-re-agent`. To install the core engine along with its headless dependencies and optional components, run the pip installation command [docs/getting-started.md:3-7]():

```bash
python3 -m pip install --upgrade "auto-re-agent[headless]>=0.4.0"
```

Sources: [docs/getting-started.md:3-7]()

---

## Ghidra Bridge Setup

ReAgent relies on a binary analysis backend to extract control flow, decompiled code, and function signatures. The primary integration utilizes `ghidra-bridge` [docs/getting-started.md:9-18]().

1. Initialize the bridge configuration:
   ```bash
   ghidra-bridge init
   ```
2. Edit `ghidra-bridge.yaml` to point to the local Ghidra project and target program [docs/getting-started.md:13-13]().
3. Export the project database into bridge-accessible format:
   ```bash
   ghidra-bridge export all
   ```
4. Build the symbol and source map (optional if source/hook patterns are defined) [docs/getting-started.md:15-15]():
   ```bash
   ghidra-bridge build-map
   ```
5. Verify the bridge connection status [docs/getting-started.md:16-16]():
   ```bash
   ghidra-bridge info
   ```

Sources: [docs/getting-started.md:9-18]()

---

## Project Initialization and Profiles (`re-agent init`)

To bootstrap a new workspace, ReAgent provides the `re-agent init` CLI command, handled in code by `cmd_init` [src/re_agent/cli/cmd_init.py:12-43](). 

### Initialization Architecture

Title: "Initialization Control Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & CLI Space"]
        CLI["re-agent init --profile generic-cpp"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CmdInit["re_agent.cli.cmd_init.cmd_init()"]
        Defaults["re_agent.config.defaults.DEFAULT_CONFIG_YAML"]
        Profiles["re_agent.config.defaults.EXAMPLE_PROFILE_TEMPLATES"]
        YAMLParser["yaml.safe_load() / yaml.dump()"]
        ConfigFile["re-agent.yaml"]
    end

    CLI --> CmdInit
    CmdInit -->|Reads Constants| Defaults
    CmdInit -->|Looks up profile key| Profiles
    CmdInit -->|Merges dictionary overrides| YAMLParser
    YAMLParser -->|Writes output| ConfigFile
```
Sources: [src/re_agent/cli/cmd_init.py:12-43](), [docs/getting-started.md:21-23]()

### Implementation of `cmd_init`

The `cmd_init` function validates whether a configuration file already exists at the target path (`args.config`). If absent, it loads `DEFAULT_CONFIG_YAML` and overlays any requested profile from `EXAMPLE_PROFILE_TEMPLATES` [src/re_agent/cli/cmd_init.py:12-40]():

```bash
re-agent init --profile generic-cpp
```

If an unknown profile is supplied, `cmd_init` prints the list of available profile templates and returns an error exit code `1` [src/re_agent/cli/cmd_init.py:34-38]().

Sources: [src/re_agent/cli/cmd_init.py:12-43](), [docs/getting-started.md:19-24]()

---

## Configuration and Validation Trust Model

Once `re-agent.yaml` is generated, it must be edited to configure [docs/getting-started.md:25-30]():
- An authenticated LLM provider API key or endpoint.
- `backend.cli_path: ghidra-bridge`.
- Project source paths and function naming patterns.
- Trusted build, test, and execution commands used for candidate validation.

### Platform-Specific Commands and Strictness

On native Windows environments, command execution requires argument arrays rather than raw shell strings (e.g., `[cmake, --build, "{overlay_root}/build"]`) [docs/getting-started.md:32-34](). String-based validation commands require a POSIX shell (`/bin/sh`) [docs/getting-started.md:33-34]().

Validation gates are strict by default:
- If no validation commands are configured, candidate evaluation yields an `UNKNOWN` verdict, which is rejected when `require_verified: true` is enforced [docs/getting-started.md:36-38]().
- To execute candidate verification, configure project build/test gates and set `trust_configured_commands: true`, or explicitly override validation parameters for exploratory runs [docs/getting-started.md:37-40]().

Sources: [docs/getting-started.md:25-40]()

---

## First Reverse Run

With the backend active, project configuration generated, and validation gates configured, execute the analysis workflow using the CLI [docs/getting-started.md:41-55]().

### Execution Data Flow

Title: "Runtime Execution Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & CLI Space"]
        RunCmd["re-agent reverse --address 0x401000"]
        BatchCmd["re-agent reverse --class CTrain --max-functions 5"]
        ParityCmd["re-agent parity --address 0x401000 --strict-exit"]
        StatusCmd["re-agent status"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AddressTarget["FunctionTarget(address=0x401000)"]
        ClassBatch["Batch Target Selector"]
        ParityEngine["ParityEngine / Source Indexing"]
        ProgressTracker["Progress Tracker & Storage"]
    end

    RunCmd --> AddressTarget
    BatchCmd --> ClassBatch
    ParityCmd --> ParityEngine
    StatusCmd --> ProgressTracker
```
Sources: [docs/getting-started.md:41-55]()

### Quickstart Commands

1. **Reverse a single function by absolute address** [docs/getting-started.md:44-45]():
   ```bash
   re-agent reverse --address 0x401000
   ```
2. **Execute a bounded class batch reversal** [docs/getting-started.md:47-48]():
   ```bash
   re-agent reverse --class CTrain --max-functions 5
   ```
3. **Analyze existing source-tree parity against binary evidence** [docs/getting-started.md:50-51]():
   ```bash
   re-agent parity --address 0x401000 --strict-exit
   ```
4. **Inspect recorded session progress and metrics** [docs/getting-started.md:53-54]():
   ```bash
   re-agent status
   ```

Sources: [docs/getting-started.md:41-55]()

---

# Page: Packaging, CI and Releases

# Packaging, CI and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/benchmark-0.3.json](docs/benchmark-0.3.json)
- [docs/validation-0.3.md](docs/validation-0.3.md)
- [examples/gta_timer/README.md](examples/gta_timer/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the packaging metadata, optional feature extras, static analysis configurations, test settings, GitHub Actions continuous integration pipelines, PyPI publishing workflows, and changelog conventions for `reagent`.

---

## 1. Packaging and Metadata (`pyproject.toml`)

The project uses PEP 517 packaging powered by the Hatchling build backend (`[pyproject.toml:1-3]()`). Project metadata defines core identifiers, licenses, python compatibility (`>=3.10`), and PyPI classifiers (`[pyproject.toml:5-38]()`).

### Dependencies and Optional Extras
Base runtime dependencies include YAML parsing and major LLM client libraries (`[pyproject.toml:39-43]`). Optional feature sets are exposed via extras (`[pyproject.toml:45-50]()`):
- `ghidra-bridge`: Installs `ghidra-ai-bridge>=0.2.0` (`[pyproject.toml:46]()`).
- `headless`: Installs headless Ghidra bridge support (`[pyproject.toml:47]()`).
- `benchmark`: Installs `pefile` and `unicorn` for differential harness and emulation testing (`[pyproject.toml:48]()`).
- `dev`: Installs testing and code quality tools (`pytest`, `pytest-cov`, `ruff`, `mypy`) (`[pyproject.toml:49]()`).

The console script entry point links the `re-agent` command directly to `re_agent.cli.main:main` (`[pyproject.toml:51-53]()`).

Sources: `[pyproject.toml:1-58]()`

---

## 2. Static Analysis and Test Tooling

Code quality and test execution are strictly bounded by tool configurations within `pyproject.toml`.

- **Ruff**: Configured for Python 3.10 targets with a line length of 120, linting rule selections (`E`, `F`, `W`, `I`, `UP`, `B`, `SIM`), and source roots rooted at `src` (`[pyproject.toml:62-69]()`).
- **Mypy**: Enforces strict type checking (`strict = true`), warns on returning `any` or unused configs, and provides ignore overrides for third-party clients like `anthropic` and `openai` (`[pyproject.toml:70-79]()`).
- **Pytest**: Discovers tests in `tests/` and registers custom markers (`llm`, `ghidra`) to isolate tests requiring external API keys or bridges (`[pyproject.toml:80-85]()`).

```mermaid
graph TD
    A["pyproject.toml"] --> B["ruff [tool.ruff]"]
    A --> C["mypy [tool.mypy]"]
    A --> D["pytest [tool.pytest.ini_options]"]
    B --> E["Lint Check src/ tests/ examples/"]
    C --> F["Strict Type Check src/re_agent/"]
    D --> G["Unit & Regression Tests tests/"]
```
*Figure 1: Static analysis and test configuration mapping.*

Sources: `[pyproject.toml:60-85]()`

---

## 3. GitHub Actions CI Workflows

The continuous integration workflow `.github/workflows/ci.yml` is triggered on pushes and pull requests to `main` or `master` (`[github/workflows/ci.yml:1-7]()`). It consists of three primary parallel jobs:

### Jobs
1. **`lint`**: Runs on `ubuntu-latest` with Python 3.12, installs dev dependencies, executes `ruff check`, and runs `mypy` (`[github/workflows/ci.yml:9-19]()`).
2. **`test`**: Runs a matrix across Python versions (`3.10`, `3.11`, `3.12`, `3.13`) on `ubuntu-latest`, plus `windows-latest` (Python 3.12) and `macos-latest` (Python 3.13). It executes `pytest tests/` excluding `llm` and `ghidra` markers (`[github/workflows/ci.yml:20-38]()`).
3. **`package`**: Builds the source distribution and wheel, installs the wheel into a temporary virtual environment, and verifies command execution (`re-agent --version`) and resource accessibility (`importlib.resources`) (`[github/workflows/ci.yml:39-55]()`).

```mermaid
graph TD
    subgraph CI_Pipeline ["ci.yml Workflows"]
        L["lint job"] --> L1["ruff check & mypy src/re_agent/"]
        T["test job"] --> T1["pytest -m not llm and not ghidra"]
        P["package job"] --> P1["python -m build"]
        P1 --> P2["Install Wheel & Test importlib.resources"]
    end
```
*Figure 2: CI workflow execution layout.*

Sources: `[.github/workflows/ci.yml:1-53]()`

---

## 4. Publishing and Release Workflows

Releases are published to PyPI via `.github/workflows/publish.yml` (`[.github/workflows/publish.yml:1-33]()`). 

### Publishing Pipeline
- **Trigger**: Activated on GitHub `release` creation (`published`) or manual workflow dispatch (`[.github/workflows/publish.yml:3-7]()`).
- **Permissions**: Requires OIDC trusted publishing via `id-token: write` (`[.github/workflows/publish.yml:8-16]()`).
- **Steps**:
  1. Checks out repository and sets up Python 3.13 (`[.github/workflows/publish.yml:18-21]()`).
  2. Runs pre-publish verification (`ruff`, `mypy`, `pytest`) (`[.github/workflows/publish.yml:22-27]()`).
  3. Builds distribution packages (`python -m build`) (`[.github/workflows/publish.yml:28-31]()`).
  4. Publishes distributions using `pypa/gh-action-pypi-publish` (`[.github/workflows/publish.yml:32-33]()`).

Sources: `[.github/workflows/publish.yml:1-33]()`

---

## 5. Changelog Conventions

Releases adhere to strict change documentation policies in `CHANGELOG.md` (`[CHANGELOG.md:1-73]()`). 

- **Version Header Format**: Each release is marked with semantic versioning and ISO dates (e.g., `## 0.4.0 — 2026-09-09`) (`[CHANGELOG.md:3]()`).
- **Sub-categorization**: Changes are grouped under functional headers (e.g., `### Portable validation`, `### Bounded function workflows`, `### Source and provider fixes`) (`[CHANGELOG.md:5-24]()`).
- **Backwards Compatibility**: Each release documents breaking changes, configuration migrations, and explicit boundaries under compatibility sections (`[CHANGELOG.md:25-30]`, `[CHANGELOG.md:66-73]()`).

Sources: `[CHANGELOG.md:1-73]()`

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gta_timer/build_candidate.py](examples/gta_timer/build_candidate.py)
- [examples/gta_timer/reference.py](examples/gta_timer/reference.py)
- [src/re_agent/cli/cmd_benchmark.py](src/re_agent/cli/cmd_benchmark.py)

</details>



## Purpose and Scope
This page documents the `examples/gta_timer` differential-harness example within the ReAgent codebase. It details how the example implements a reference binary runner using Unicorn emulation (`reference.py`), a candidate C++ compiler adapter (`build_candidate.py`), and how benchmark suites are executed against them using the ReAgent CLI benchmark command (`cmd_benchmark.py`).

---

## 1. Overview of the `gta_timer` Example
The `examples/gta_timer` directory provides a concrete reference implementation for differential testing in ReAgent. It compares original x86 machine code executed from a user-provided Grand Theft Auto: San Andreas executable against reverse-engineered C++ candidate implementations compiled into a minimal ABI adapter.

```mermaid
graph TD
    A["BenchmarkManifest"] -->|Passes entries| B["cmd_benchmark"["src/re_agent/cli/cmd_benchmark.py"]]
    B -->|Invokes comparison| C["compare_commands"["src/re_agent/verification/differential.py"]]
    C -->|Runs inputs| D["reference.py"["examples/gta_timer/reference.py"]]
    C -->|Runs inputs| E["build_candidate.py"["examples/gta_timer/build_candidate.py"]]
    D -->|Emulates PE binary| F["UnicornEngine"]
    E -->|Compiles code| G["SourceIndexer"["src/re_agent/parity/source_indexer.py"]]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the `gta_timer` differential harness.*

**Sources:**
- `examples/gta_timer/reference.py:1-46`
- `examples/gta_timer/build_candidate.py:1-46`
- `src/re_agent/cli/cmd_benchmark.py:1-45`

---

## 2. Reference Implementation (`reference.py`)
The `reference.py` script executes specific GTA SA timer leaf functions from a user-owned PE executable image inside an isolated Unicorn CPU emulation context [examples/gta_timer/reference.py:1-16].

### Key Operations
1. **Address Validation**: Restricts execution targets to three known timer leaf functions (`0x561A40`, `0x561AF0`, `0x561B00`) [examples/gta_timer/reference.py:19-21].
2. **PE Loading & Mapping**: Loads the PE header and memory image via `pefile` and maps the image into a 32-bit x86 Unicorn instance (`Uc`) [examples/gta_timer/reference.py:22-29].
3. **Memory & Stack Setup**: Allocates a stack region, initializes registers (`ESP`), and writes input parameters to simulated global memory locations (e.g., `0xB7CB2C`, `0xB7CB49`) matching the game's global state offsets [examples/gta_timer/reference.py:30-36].
4. **Emulation & Output**: Executes the emulation up to a stop address and extracts output data from `EAX` or memory buffers, emitting a JSON integer result [examples/gta_timer/reference.py:37-41].

```mermaid
sequenceDiagram
    participant CLI as "CLI / Runner"
    participant REF as "reference.py"
    participant PE as "pefile"
    participant VM as "Unicorn"

    CLI->>REF: "Execute(executable, address, json_input)"
    REF->>PE: "PE(executable)"
    PE-->>REF: "Image Base & Mapped Memory"
    REF->>VM: "mem_map & mem_write(base, image)"
    REF->>VM: "Setup stack & memory hooks (0xB7CB2C)"
    REF->>VM: "emu_start(address, stop)"
    VM-->>REF: "Registers & Memory state"
    REF-->>CLI: "JSON serialized result"
```
*Figure 2: Reference execution flow using Unicorn emulation.*

**Sources:**
- `examples/gta_timer/reference.py:1-46`

---

## 3. Candidate Compilation and ABI Adapter (`build_candidate.py`)
The `build_candidate.py` script compiles a candidate C++ source file into an executable binary by wrapping it in a minimal timer ABI adapter [examples/gta_timer/build_candidate.py:1-4].

### Key Steps
1. **Source Indexing**: Locates target method implementations in candidate files using `SourceIndexer` configured for C++ extensions [examples/gta_timer/build_candidate.py:12-19].
2. **Adapter Generation**: Constructs a mock `CTimer` class structure with appropriate static fields (`m_snTimerDivider`, `m_UserPause`) and injects the matched function body [examples/gta_timer/build_candidate.py:22-32].
3. **Harness Integration**: Appends a `main()` function reading input from `std::cin`, setting class state, invoking the method, and printing observable values to `std::cout` [examples/gta_timer/build_candidate.py:33-38].
4. **Compilation**: Writes out a temporary `.cpp` file and compiles it via `subprocess.run` invoking the system C++ compiler (`c++ -std=c++17`) [examples/gta_timer/build_candidate.py:39-41].

**Sources:**
- `examples/gta_timer/build_candidate.py:1-46`

---

## 4. Running Benchmarks against the Harness
Benchmarks are coordinated through the ReAgent CLI command `cmd_benchmark` defined in `src/re_agent/cli/cmd_benchmark.py`. It parses a JSON manifest containing reference commands, candidate commands, test cases, and expected outcomes [src/re_agent/cli/cmd_benchmark.py:14-18].

### Execution & Reporting
- Iterates over manifest entries and invokes `compare_commands` from `re_agent.verification.differential` [src/re_agent/cli/cmd_benchmark.py:20-24].
- Collects metrics including match status, cases run, findings, and duration [src/re_agent/cli/cmd_benchmark.py:25-34].
- Computes aggregated expectation metrics, optionally persists reports atomically, and returns appropriate exit codes (0 on full success, 1 on expectation mismatch) [src/re_agent/cli/cmd_benchmark.py:35-44].

**Sources:**
- `src/re_agent/cli/cmd_benchmark.py:1-45`

---

# Page: CLI Layer

# CLI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/__init__.py](src/re_agent/cli/__init__.py)
- [src/re_agent/cli/main.py](src/re_agent/cli/main.py)
- [tests/test_cli/test_main.py](tests/test_cli/test_main.py)

</details>



## Purpose and Scope

The CLI layer provides the primary command-line interface for the `re-agent` autonomous reverse engineering framework. It exposes commands for environment diagnostics, target planning, token estimation, evidence packaging, function reversal, parity checking, and benchmarking. 

The entry point and argument routing logic are defined in `src/re_agent/cli/main.py:1-135` [src/re_agent/cli/main.py:1-134](), which parses global options such as `--config` and `--version` [src/re_agent/cli/main.py:8-15]() and delegates execution to dedicated subcommand handlers via lazy imports [src/re_agent/cli/main.py:73-125]().

Sources: [src/re_agent/cli/main.py:1-134]()

---

## Command Dispatch and Parser Architecture

The command-line parser is constructed via `build_parser()` in `src/re_agent/cli/main.py:8-70` [src/re_agent/cli/main.py:8-70](), establishing standard command flags and subparsers. When invoked, `_main()` parses the argument list and routes execution based on `args.command` [src/re_agent/cli/main.py:73-125] [src/re_agent/cli/main.py:73-125](). Top-level exceptions (`ValueError`, `RuntimeError`, `OSError`) are caught by `main()` and printed to `stderr` with a non-zero exit code [src/re_agent/cli/main.py:127-135] [src/re_agent/cli/main.py:127-134]().

```mermaid
graph TD
    User["User Input"] --> Main["main() src/re_agent/cli/main.py:127"]
    Main --> InnerMain["_main() src/re_agent/cli/main.py:73"]
    InnerMain --> Parser["build_parser() src/re_agent/cli/main.py:8"]
    Parser --> Dispatch{args.command}
    
    Dispatch -->|plan| Plan["cmd_plan src/re_agent/cli/cmd_plan.py"]
    Dispatch -->|evidence| Evidence["cmd_evidence src/re_agent/cli/cmd_evidence.py"]
    Dispatch -->|doctor| Doctor["cmd_doctor src/re_agent/cli/cmd_doctor.py"]
    Dispatch -->|estimate| Estimate["cmd_estimate src/re_agent/cli/cmd_estimate.py"]
    Dispatch -->|reverse| Reverse["cmd_reverse src/re_agent/cli/cmd_reverse.py"]
    Dispatch -->|parity| Parity["cmd_parity src/re_agent/cli/cmd_parity.py"]
    Dispatch -->|status| Status["cmd_status src/re_agent/cli/cmd_status.py"]
    Dispatch -->|benchmark| Benchmark["cmd_benchmark src/re_agent/cli/cmd_benchmark.py"]
    Dispatch -->|init| Init["cmd_init src/re_agent/cli/cmd_init.py"]
```
Sources: [src/re_agent/cli/main.py:8-134]()

---

## Sub-Topics and Child Pages

The CLI command surface is divided into two primary operational groupings. Refer to the child pages below for detailed flag descriptions, execution flows, and output formatting:

- **[Planning and Evidence Commands](#2.1)** — Covers diagnostic and planning operations (`plan`, `evidence`, `doctor`, `estimate`) that inspect binaries, export bounded manifests, generate evidence packets, and forecast token consumption without triggering LLM calls.
- **[Reverse, Parity and Status Commands](#2.2)** — Covers active execution commands (`reverse`, `parity`, `status`, `benchmark`) that drive the reverser/checker loops, execute verification gates, inspect progress sessions, and run differential harnesses.

Sources: [src/re_agent/cli/main.py:18-70]()

---

# Page: Planning and Evidence Commands

# Planning and Evidence Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/cmd_doctor.py](src/re_agent/cli/cmd_doctor.py)
- [src/re_agent/cli/cmd_estimate.py](src/re_agent/cli/cmd_estimate.py)
- [src/re_agent/cli/cmd_evidence.py](src/re_agent/cli/cmd_evidence.py)
- [src/re_agent/cli/cmd_plan.py](src/re_agent/cli/cmd_plan.py)
- [src/re_agent/core/target_plan.py](src/re_agent/core/target_plan.py)
- [src/re_agent/reports/evidence.py](src/re_agent/reports/evidence.py)
- [tests/test_cli/test_evidence.py](tests/test_cli/test_evidence.py)
- [tests/test_core/test_target_plan.py](tests/test_core/test_target_plan.py)

</details>



### Purpose and Scope
This section covers the planning and diagnostic command surface of ReAgent (`plan`, `evidence`, `doctor`, and `estimate`). These commands operate entirely deterministically without invoking Large Language Models (LLMs) or requiring active provider connections. They build bounded target inventories (manifests), export offline evidence packets for auditing, perform environment preflight checks, and calculate predictable token/cost boundaries.

Sources: `src/re_agent/core/target_plan.py:1-29`, `src/re_agent/cli/cmd_plan.py:1-28` [src/re_agent/core/target_plan.py:1-29](), [src/re_agent/cli/cmd_plan.py:1-28]()

---

## Target Manifest Generation (`plan`)

The `plan` command constructs a bounded target inventory (`TargetPlan`) using a Breadth-First Search (BFS) traversal over the binary backend without model queries [src/re_agent/core/target_plan.py:1-89](), [src/re_agent/cli/cmd_plan.py:1-28]().

### Key Functions and Data Structures
- **`TargetPlan`**: A dataclass defined in [src/re_agent/core/target_plan.py:16-26]() holding target identity, seeds, function lists, edges, evidence gaps, and traversal boundaries (`max_depth`, `max_functions`). It supports atomic JSON serialization and strict schema loading [src/re_agent/core/target_plan.py:27-79]().
- **`build_plan`**: The traversal routine in [src/re_agent/core/target_plan.py:87-133]() that iterates through seed addresses, queries the backend for decompilation [src/re_agent/core/target_plan.py:103-107]() and context graphs [src/re_agent/core/target_plan.py:113-132](), and records any `EvidenceGap` encountered during discovery.
- **`cmd_plan`**: The CLI entrypoint in [src/re_agent/cli/cmd_plan.py:13-28]() that loads project configuration [src/re_agent/cli/cmd_plan.py:14](), instantiates the backend [src/re_agent/cli/cmd_plan.py:15](), resolves search patterns if provided [src/re_agent/cli/cmd_plan.py:17-23](), and persists the resulting manifest [src/re_agent/cli/cmd_plan.py:24-26]().

### Diagram: Manifest Generation Control Flow

```mermaid
graph TD
    CLI["cmd_plan (src/re_agent/cli/cmd_plan.py:13)"] --> LoadCfg["load_config (src/re_agent/config/loader.py)"]
    CLI --> CreateBwd["create_backend (src/re_agent/backend/registry.py)"]
    CLI --> BuildPln["build_plan (src/re_agent/core/target_plan.py:87)"]
    BuildPln --> BFS["Queue BFS Traversal (src/re_agent/core/target_plan.py:97)"]
    BFS --> Decomp["backend.decompile (src/re_agent/core/target_plan.py:103)"]
    BFS --> Context["backend.get_context (src/re_agent/core/target_plan.py:118)"]
    BuildPln --> TPlan["TargetPlan (src/re_agent/core/target_plan.py:16)"]
    TPlan --> Save["TargetPlan.save (src/re_agent/core/target_plan.py:27)"]
```
Sources: `src/re_agent/core/target_plan.py:16-133`, `src/re_agent/cli/cmd_plan.py:13-28` [src/re_agent/core/target_plan.py:16-133](), [src/re_agent/cli/cmd_plan.py:13-28]()

---

## Evidence Packet Export (`evidence`)

The `evidence` command exports stored binary evidence from an existing target manifest into a structured, human-readable file hierarchy without requiring active backend connections or LLM providers [src/re_agent/cli/cmd_evidence.py:1-15](), [src/re_agent/reports/evidence.py:1-67]().

### Export Artifact Structure
When `export_evidence` is invoked, it creates:
- `manifest.json`: A copy of the loaded target plan [src/re_agent/reports/evidence.py:27]().
- `functions/`: Directory containing individual JSON evidence packets for every discovered function (`{address}.json`) [src/re_agent/reports/evidence.py:46]().
- Tab-Separated Value files: `functions.tsv`, `calls.tsv`, `references.tsv`, and `gaps.tsv` [src/re_agent/reports/evidence.py:65]().
- `INDEX.md`: A markdown summary referencing all exported artifacts [src/re_agent/reports/evidence.py:32-35]().

To safeguard against accidental data loss, the exporter explicitly requires that the destination directory is either non-existent or completely empty [src/re_agent/reports/evidence.py:22-23]().

### Diagram: Evidence Export Flow

```mermaid
graph TD
    CmdEv["cmd_evidence (src/re_agent/cli/cmd_evidence.py:11)"] --> LoadPln["TargetPlan.load (src/re_agent/core/target_plan.py:31)"]
    CmdEv --> ExpEv["export_evidence (src/re_agent/reports/evidence.py:20)"]
    ExpEv --> CheckDir["Check Empty Directory (src/re_agent/reports/evidence.py:22)"]
    ExpEv --> WritePkts["Write Function Packets (src/re_agent/reports/evidence.py:47)"]
    ExpEv --> WriteTSVs["Write TSV Tables (src/re_agent/reports/evidence.py:66)"]
    ExpEv --> WriteIdx["Write INDEX.md (src/re_agent/reports/evidence.py:67)"]
```
Sources: `src/re_agent/cli/cmd_evidence.py:1-16`, `src/re_agent/reports/evidence.py:1-67` [src/re_agent/cli/cmd_evidence.py:1-15](), [src/re_agent/reports/evidence.py:1-67]()

---

## Environment Diagnostics (`doctor`)

The `doctor` command performs a read-only preflight check of the local environment, configuration validity, and binary backend readiness [src/re_agent/cli/cmd_doctor.py:1-62]().

### Preflight Checks Performed
1. **Source Root**: Validates that `config.project_profile.source_root` points to an existing directory [src/re_agent/cli/cmd_doctor.py:21]().
2. **Agent Executables**: Checks the presence of CLI executables (`claude` or `codex`) via `shutil.which` when CLI-based LLM providers are configured [src/re_agent/cli/cmd_doctor.py:22-28]().
3. **Validation Shell**: Verifies shell availability (`/bin/sh`) if shell strings are utilized in validation commands [src/re_agent/cli/cmd_doctor.py:29-33]().
4. **Acceptance Policy**: Ensures verified acceptance policies correspond to explicitly configured validation gates and trust flags [src/re_agent/cli/cmd_doctor.py:34-46]().
5. **Validation Gates**: Verifies required build, test, and runtime command lists [src/re_agent/cli/cmd_doctor.py:47-52]().
6. **Backend Capabilities**: Initializes the backend via `create_backend`, checks decompile capabilities, and optionally queries target address evidence if supplied [src/re_agent/cli/cmd_doctor.py:53-60]().

### Diagram: Doctor Diagnostic Flow

```mermaid
graph TD
    Doc["cmd_doctor (src/re_agent/cli/cmd_doctor.py:14)"] --> LoadCfg["load_config (src/re_agent/config/loader.py)"]
    Doc --> CheckSrc["Check source_root Directory (src/re_agent/cli/cmd_doctor.py:21)"]
    Doc --> CheckCLI["Check LLM CLI Executables (src/re_agent/cli/cmd_doctor.py:26)"]
    Doc --> CheckVal["Check Validation Shell & Gates (src/re_agent/cli/cmd_doctor.py:31)"]
    Doc --> CheckBwd["create_backend (src/re_agent/cli/cmd_doctor.py:54)"]
    CheckBwd --> CheckDecomp["Check Decompile Capability (src/re_agent/cli/cmd_doctor.py:55)"]
```
Sources: `src/re_agent/cli/cmd_doctor.py:1-62` [src/re_agent/cli/cmd_doctor.py:1-62]()

---

## Token and Cost Estimation (`estimate`)

The `estimate` command pre-calculates token consumption boundaries and optional API monetary costs before executing a reversal run [src/re_agent/cli/cmd_estimate.py:1-77]().

### Calculation Formulas
- **Input Tokens**: Base input tokens derived from raw decompile text lengths (at ~4 characters per token plus a 3000-token source/evidence buffer) multiplied across review rounds and investigation loops [src/re_agent/cli/cmd_estimate.py:27-44]().
- **Output Tokens**: Calculated from configured maximum output tokens (`max_tokens`) across reverser and checker call bounds [src/re_agent/cli/cmd_estimate.py:45-47]().
- **Cost Projections**: Computed using per-million token input and output pricing parameters defined in the configuration [src/re_agent/cli/cmd_estimate.py:48-57]().

### Diagram: Estimation Calculation Flow

```mermaid
graph TD
    Est["cmd_estimate (src/re_agent/cli/cmd_estimate.py:13)"] --> LoadCfg["load_config (src/re_agent/config/loader.py)"]
    Est --> GetTargets["Resolve Target Addresses (src/re_agent/cli/cmd_estimate.py:19)"]
    Est --> ReadDecomp["backend.decompile (src/re_agent/cli/cmd_estimate.py:31)"]
    Est --> CalcTokens["Compute Input/Output Token Bounds (src/re_agent/cli/cmd_estimate.py:35)"]
    Est --> CalcCost["Compute API Cost Projections (src/re_agent/cli/cmd_estimate.py:48)"]
```
Sources: `src/re_agent/cli/cmd_estimate.py:1-77` [src/re_agent/cli/cmd_estimate.py:1-77]()

---

# Page: Reverse, Parity and Status Commands

# Reverse, Parity and Status Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/cmd_benchmark.py](src/re_agent/cli/cmd_benchmark.py)
- [src/re_agent/cli/cmd_parity.py](src/re_agent/cli/cmd_parity.py)
- [src/re_agent/cli/cmd_reverse.py](src/re_agent/cli/cmd_reverse.py)
- [src/re_agent/cli/cmd_status.py](src/re_agent/cli/cmd_status.py)
- [src/re_agent/orchestrator/batch_runner.py](src/re_agent/orchestrator/batch_runner.py)
- [src/re_agent/orchestrator/class_runner.py](src/re_agent/orchestrator/class_runner.py)
- [src/re_agent/reports/coverage.py](src/re_agent/reports/coverage.py)
- [src/re_agent/reports/formatter.py](src/re_agent/reports/formatter.py)
- [tests/test_orchestrator/test_manifest.py](tests/test_orchestrator/test_manifest.py)

</details>



This page documents the operational execution commands in ReAgent: `reverse`, `parity`, `status`, and `benchmark`. These commands form the active work surface of the `re-agent` CLI [src/re_agent/cli/cmd_reverse.py](), enabling single-function, class-wide, and manifest-driven binary reversal, progress tracking, structural/semantic parity checking, and reproducible differential benchmarking.

---

## 1. The `reverse` Command & Orchestration Modes

The `reverse` command [src/re_agent/cli/cmd_reverse.py:15-146]() handles code generation and verification tasks across three distinct targeting strategies: single address, class name, or bounded manifest (`TargetPlan`). 

### Execution Modes and Control Flow

When invoked, `cmd_reverse` validates configuration preconditions, checks session binding via the project fingerprint [src/re_agent/core/identity.py](), and dispatches execution to one of three underlying orchestration runners:
1. **Single Function Reversal**: Uses `reverse_single` [src/re_agent/orchestrator/single.py]() when `--address` is provided [src/re_agent/cli/cmd_reverse.py:66-110]().
2. **Class-Wide Reversal**: Uses `reverse_class` [src/re_agent/orchestrator/class_runner.py:114-167]() when `--class` is provided [src/re_agent/cli/cmd_reverse.py:112-142]().
3. **Manifest-Driven Batch Reversal**: Uses `reverse_manifest` [src/re_agent/orchestrator/batch_runner.py:33-39]() when `--manifest` is provided [src/re_agent/cli/cmd_reverse.py:115-119]().

```mermaid
graph TD
  CLI["cmd_reverse(args)"] --> CheckManifest{"Manifest provided?"}
  CheckManifest -- Yes --> LoadManifest["TargetPlan.load(manifest_path)"]
  LoadManifest --> FingerprintCheck{"Fingerprint matches?"}
  FingerprintCheck -- No --> RaiseErr["Raise ValueError"]
  FingerprintCheck -- Yes --> BatchRunner["reverse_manifest()"]
  CheckManifest -- No --> CheckAddress{"Address provided?"}
  CheckAddress -- Yes --> SingleRunner["reverse_single()"]
  CheckAddress -- No --> CheckClass{"Class provided?"}
  CheckClass -- Yes --> ClassRunner["reverse_class()"]
  CheckClass -- No --> ErrOut["Print Error & Exit 1"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/re_agent/cli/cmd_reverse.py:15-146](), [src/re_agent/orchestrator/batch_runner.py:33-39](), [src/re_agent/orchestrator/class_runner.py:114-167]() flavor.*

### Key CLI Flags for `reverse`
- `--address <ADDR>`: Targets a specific function address [src/re_agent/cli/cmd_reverse.py:17](). Resolves class and function names via decompiler output or hook indices [src/re_agent/cli/cmd_reverse.py:72-86]().
- `--class <CLASS>`: Targets all remaining or un-reversed functions within a specified class [src/re_agent/cli/cmd_reverse.py:112-129]().
- `--manifest <PATH>`: Reverses functions defined in a serialized `TargetPlan` JSON file [src/re_agent/cli/cmd_reverse.py:36]().
- `--max-rounds <N>`: Overrides the configuration setting `config.orchestrator.max_review_rounds` [src/re_agent/cli/cmd_reverse.py:26-27]().
- `--max-functions <N>`: Limits the maximum number of functions processed during class or manifest runs [src/re_agent/cli/cmd_reverse.py:19-20]().
- `--skip-parity`: Disables parity checking by setting `config.parity.enabled = False` [src/re_agent/cli/cmd_reverse.py:28-29]().
- `--dry-run`: Inspects targets and prints execution plans without invoking LLM providers or making backend calls [src/re_agent/cli/cmd_reverse.py:39-47]().

---

## 2. The `parity` Command

The `parity` command [src/re_agent/cli/cmd_parity.py:16-109]() executes heuristic and semantic parity verification between source overlays and binary hooks.

### Implementation and Filtering
`cmd_parity` loads the project profile configuration, discovers source roots, and reads hook definitions from `hooks_csv` [src/re_agent/cli/cmd_parity.py:17-32](). If specific addresses are provided via `--address`, it filters existing hooks or synthesizes temporary `HookEntry` models for unlisted addresses [src/re_agent/cli/cmd_parity.py:35-49](). Optional regular expression filtering (`--filter`) and result limiting (`--limit`) are applied before delegating to `run_parity()` [src/re_agent/cli/cmd_parity.py:54-75]().

```mermaid
graph TD
  ParityCLI["cmd_parity(args)"] --> LoadConfig["load_config()"]
  LoadConfig --> ReadHooks["read_hooks(hooks_csv)"]
  ReadHooks --> FilterAddrs{"--address specified?"}
  FilterAddrs -- Yes --> MatchHooks["Filter or synthesize HookEntry"]
  FilterAddrs -- No --> RegexFilter{"--filter specified?"}
  MatchHooks --> RegexFilter
  RegexFilter -- Yes --> ApplyRegex["Filter by regex pattern"]
  RegexFilter -- No --> RunEngine["run_parity()"]
  ApplyRegex --> RunEngine
  RunEngine --> EmitReport["Output Summary & JSON Report"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/re_agent/cli/cmd_parity.py:16-105]() graph.*

### Exit Codes and Strict Enforcement
- **Exit Code `0`**: Completed successfully; if `--strict-exit` is specified, returns `0` when no `RED` parity infractions are found [src/re_agent/cli/cmd_parity.py:107-109]().
- **Exit Code `1`**: Source root missing, no hooks loaded, or `--strict-exit` triggered by one or more `RED` parity status results [src/re_agent/cli/cmd_parity.py:20-23, 50-52, 107-108]().

---

## 3. The `status` Command & Manifest Coverage

The `status` command [src/re_agent/cli/cmd_status.py:13-61]() displays traversal and reversal progress by querying the active SQLite or JSON session storage [src/re_agent/core/session.py]().

### Manifest Coverage Reconciliation
When invoked with `--manifest`, `cmd_status` bypasses standard session summaries and invokes `manifest_coverage` [src/re_agent/reports/coverage.py:12-41]() to reconcile the bounded `TargetPlan` inventory against recorded session outcomes without mutating state [src/re_agent/cli/cmd_status.py:16-26]().

```mermaid
graph TD
  StatusCLI["cmd_status(args)"] --> ManifestCheck{"--manifest provided?"}
  ManifestCheck -- Yes --> LoadPlan["TargetPlan.load(args.manifest)"]
  LoadPlan --> ManifestCov["manifest_coverage(plan, session, fingerprint)"]
  ManifestCov --> FormatCov["format_coverage(report, markdown)"]
  FormatCov --> PrintOutput["Print Coverage Report"]
  ManifestCheck -- No --> ProgressTracker["ProgressTracker(session)"]
  ProgressTracker --> FormatTracker{"Format == json/markdown?"}
  FormatTracker -- JSON --> PrintJson["Print Session Table JSON"]
  FormatTracker -- Markdown --> PrintMd["Print Markdown Table"]
  FormatTracker -- Text --> PrintText["Print Summary Text"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/re_agent/cli/cmd_status.py:13-61](), [src/re_agent/reports/coverage.py:12-41]() flow.*

---

## 4. The `benchmark` Command

The `benchmark` command [src/re_agent/cli/cmd_benchmark.py:14-44]() executes reproducible differential benchmark manifests to compare reference and candidate binaries across test cases.

### Execution Flow
1. Reads and parses the JSON array from the specified benchmark manifest file [src/re_agent/cli/cmd_benchmark.py:15-18]().
2. Iterates through each entry, measuring execution duration via `time.monotonic()` [src/re_agent/cli/cmd_benchmark.py:20-21]().
3. Invokes `compare_commands()` from the verification subsystem to execute differential checks [src/re_agent/cli/cmd_benchmark.py:22-24]().
4. Aggregates results into a schema-versioned report containing match counts, expectations, and durations [src/re_agent/cli/cmd_benchmark.py:35-40]().
5. Atomically writes output files if requested via `--output` [src/re_agent/cli/cmd_benchmark.py:41-42]().

---

## 5. Output Formats and Exit Codes

ReAgent commands support standardized output formatting through `re_agent.reports.formatter` [src/re_agent/reports/formatter.py:1-104]() and `re_agent.reports.coverage` [src/re_agent/reports/coverage.py:44-58]().

### Supported Output Formats
- **Text (Default)**: Human-readable hierarchical logs, status indicators (`PASS`/`FAIL`, `GREEN`/`YELLOW`/`RED`), and formatted C++ code blocks [src/re_agent/reports/formatter.py:11-52]().
- **JSON (`--format json`)**: Structured serialization of results, validation checks, parity findings, and session summaries [src/re_agent/reports/formatter.py:55-58]() [src/re_agent/cli/cmd_status.py:30-32]().
- **Markdown (`--format markdown`)**: Markdown-formatted tables representing addresses, class/function names, round counts, and verification statuses [src/re_agent/reports/formatter.py:61-72]() [src/re_agent/cli/cmd_status.py:34-49]().

### Summary of Exit Codes

| Command | Exit Code `0` | Exit Code `1` |
| :--- | :--- | :--- |
| `reverse` | All targeted functions successfully passed reversal and validation gates. | One or more functions failed reversal, configuration validation errors occurred, or preflight checks failed [src/re_agent/cli/cmd_reverse.py:110, 142](). |
| `parity` | Parity checks completed successfully (and no strict RED violations occurred when `--strict-exit` is set) [src/re_agent/cli/cmd_parity.py:107-109](). | Source root missing, hooks unreadable, or strict exit triggered by `RED` status [src/re_agent/cli/cmd_parity.py:20-23, 107-108](). |
| `status` | Status report generated and printed successfully [src/re_agent/cli/cmd_status.py:26, 61](). | Invalid arguments (e.g., combining `--manifest` with `--class`) [src/re_agent/cli/cmd_status.py:17-18](). |
| `benchmark` | All benchmark expectations met (`expectations_met == total`) [src/re_agent/cli/cmd_benchmark.py:44](). | One or more benchmark expectations failed or manifest structure is invalid [src/re_agent/cli/cmd_benchmark.py:17-18, 44](). |

*Sources: [src/re_agent/cli/cmd_reverse.py:110, 142](), [src/re_agent/cli/cmd_parity.py:20-23, 107-108](), [src/re_agent/cli/cmd_status.py:17-26, 61](), [src/re_agent/cli/cmd_benchmark.py:17-18, 44]()*

---

# Page: Core Domain and Configuration

# Core Domain and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/core/__init__.py](src/re_agent/core/__init__.py)
- [src/re_agent/core/models.py](src/re_agent/core/models.py)

</details>



## Purpose and Scope

The core domain and configuration module establishes the foundational data structures, session tracking, identity definitions, and configuration hierarchy for ReAgent. It underpins all agent execution loops, verification gates, and CLI operations by providing strongly typed dataclasses and robust state management. 

As a parent overview, this page introduces the primary sub-systems. For deep technical specifications, refer to the child pages:
- Data Models: [Data Models](#3.1)
- Configuration System: [Configuration System](#3.2)
- Target Planning and Knowledge Graph: [Target Planning and Knowledge Graph](#3.3)
- Utilities: [Utilities](#3.4)

---

## 3.1. Data Models

The core data models provide a unified type system for function targeting, verification verdicts, decompiler analysis artifacts, and registry entries [src/re_agent/core/models.py:1-270](). These models are implemented primarily as Python `@dataclass` structures and `Enum` types to ensure type safety across the reversal pipeline [src/re_agent/core/models.py:5-43]().

Key entities include `FunctionTarget` for identifying individual functions, structured verdict classes (`CheckerVerdict`, `ObjectiveVerdict`, `ValidationVerdict`) for tracking acceptance states, and decompiler representations such as `DecompileResult`, `AsmResult`, and `HookEntry` [src/re_agent/core/models.py:14-257]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        FunctionIdentification["Function Identification"]
        VerificationVerdict["Verification Verdict"]
        DecompilerArtifacts["Decompiler Artifacts"]
    end

    subgraph "Code Entity Space"
        FunctionTargetClass["FunctionTarget src/re_agent/core/models.py:14"]
        CheckerVerdictClass["CheckerVerdict src/re_agent/core/models.py:58"]
        ObjectiveVerdictClass["ObjectiveVerdict src/re_agent/core/models.py:68"]
        ValidationVerdictClass["ValidationVerdict src/re_agent/core/models.py:77"]
        DecompileResultClass["DecompileResult src/re_agent/core/models.py:110"]
        AsmResultClass["AsmResult src/re_agent/core/models.py:177"]
    end

    FunctionIdentification --> FunctionTargetClass
    VerificationVerdict --> CheckerVerdictClass
    VerificationVerdict --> ObjectiveVerdictClass
    VerificationVerdict --> ValidationVerdictClass
    DecompilerArtifacts --> DecompileResultClass
    DecompilerArtifacts --> AsmResultClass
```
*Sources: [src/re_agent/core/models.py:1-270]()*

For details, see [Data Models](#3.1).

---

## 3.2. Configuration System

ReAgent relies on a flexible configuration framework centered around `re-agent.yaml`. The configuration engine manages loader precedence across command-line flags, environment variables, YAML profiles, and built-in defaults to configure LLM providers, build gates, and project behaviors.

For details, see [Configuration System](#3.2).

---

## 3.3. Target Planning and Knowledge Graph

Target planning and knowledge graph persistence handle the structural discovery of functions via breadth-first search (BFS) traversal, generation of bounded manifests (`TargetPlan`), project fingerprinting, and tracking session identity and evidence gaps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TraversalPlanning["BFS Target Traversal"]
        ManifestFingerprinting["Manifest and Fingerprints"]
        PersistentStorage["Knowledge Graph Persistence"]
    end

    subgraph "Code Entity Space"
        BuildPlanFunction["build_plan"]
        TargetPlanSchema["TargetPlan"]
        GraphStorageManager["KnowledgeGraphStore"]
    end

    TraversalPlanning --> BuildPlanFunction
    ManifestFingerprinting --> TargetPlanSchema
    PersistentStorage --> GraphStorageManager
```
*Sources: [src/re_agent/core/models.py:14-22]()*

For details, see [Target Planning and Knowledge Graph](#3.3).

---

## 3.4. Utilities

The utility layer encapsulates foundational support functions, including address normalization, safe subprocess execution for build and test gates, atomic file writing for artifact storage, evidence packet helpers, template expansion, and text manipulation routines.

For details, see [Utilities](#3.4).

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/core/models.py](src/re_agent/core/models.py)
- [tests/test_agents/test_loop.py](tests/test_agents/test_loop.py)
- [tests/test_core/test_evidence_gaps.py](tests/test_core/test_evidence_gaps.py)
- [tests/test_core/test_models.py](tests/test_core/test_models.py)

</details>



## Purpose and Scope

This page documents the core data models and type definitions used throughout the `re-agent` codebase. These shared structures represent target functions, verification verdicts, decompiler artifacts, hook registries, and evidence gaps. They provide a strongly-typed domain model that underpins the CLI commands, knowledge graph, LLM agents, and structural verifiers.

Sources: [src/re_agent/core/models.py:1-270]()

---

## Target Identification and Reversal Results

### Target Dataclasses

Target identification relies on `FunctionTarget`, which defines a unique function to be reversed via its memory address, enclosing class name, function name, and optional caller count statistics.

*   `FunctionTarget`: Represents a single function target for the reverse-engineering loop.
    *   `address`: String representation of the function's memory address (e.g., `"0x6F86A0"`).
    *   `class_name`: Name of the containing class or module.
    *   `function_name`: Name of the target function.
    *   `caller_count`: Number of known callers pointing to this function.

Sources: [src/re_agent/core/models.py:13-22](), [tests/test_core/test_models.py:16-20]()

### Reversal Result Container

The complete outcome of reversing a function target is encapsulated by `ReversalResult`. This aggregates the target specification, generated source code, verification verdicts, parity findings, iteration rounds used, and execution status.

*   `ReversalResult`: Combines the `FunctionTarget`, generated source `code`, verification metrics (`checker_verdict`, `objective_verdict`, `validation_verdict`), and flags indicating success.

Sources: [src/re_agent/core/models.py:87-102](), [tests/test_core/test_models.py:71-83]()

```mermaid
graph TD
    subgraph "Core Models"
    FT["FunctionTarget"] --> RR["ReversalResult"]
    CV["CheckerVerdict"] --> RR
    OV["ObjectiveVerdict"] --> RR
    VV["ValidationVerdict"] --> RR
    PS["ParityStatus"] --> RR
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/re_agent/core/models.py:13-102]()

---

## Verdicts and Status Enums

ReAgent relies on explicit enums and structured result objects to represent the validation outcomes of LLM-generated code and static analysis checks.

### Verdict and Parity Status Enums

*   `Verdict`: An enum representing the binary-like outcome of an agent or verification pass (`PASS`, `FAIL`, `UNKNOWN`).
*   `ParityStatus`: Static parity triage status levels (`GREEN`, `YELLOW`, `RED`).

Sources: [src/re_agent/core/models.py:28-43](), [tests/test_core/test_models.py:22-32]()

### Verification Verdict Structs

*   `Finding`: Represents a single parity finding with a severity level (`red`, `yellow`, or `info`) and a descriptive `reason`.
*   `CheckerVerdict`: Structured result returned by the LLM checker agent, containing a `verdict`, `summary`, list of `issues`, and `fix_instructions`.
*   `ObjectiveVerdict`: Structured result from conservative non-LLM structural verification, containing a `verdict`, `summary`, and `findings`.
*   `ValidationVerdict`: Result of configured candidate build and test gates, incorporating a `verdict`, summary, findings, `overlay_file` path, and a list of specific `checks`.

Sources: [src/re_agent/core/models.py:49-86](), [tests/test_core/test_models.py:34-55]()

```mermaid
graph TD
    subgraph "Verification Types"
    VerdictEnum["Verdict (PASS/FAIL/UNKNOWN)"] --> CheckerVerdict
    VerdictEnum --> ObjectiveVerdict
    VerdictEnum --> ValidationVerdict
    Finding --> ObjectiveVerdict
    Finding --> ParityStatus["ParityStatus (green/yellow/red)"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/re_agent/core/models.py:28-86]()

---

## Ghidra and Decompiler Data Structures

To interface with binary analysis backends (such as Ghidra via exports or bridge), ReAgent parses and structures decompiler output, cross-references, structural layouts, and assembly listings.

### Decompilation and Cross-References

*   `DecompileResult`: Parsed output from a decompiler invocation containing the target `address`, `name`, `signature`, `decompiled` text block, raw output, and optional `callers`/`callees` counts.
*   `XRef`: A single cross-reference entry recording an `address`, referencing symbol `name`, and `ref_type`.
*   `FunctionEntry`: Represents an entry from the decompiler's function list with an `address`, `name`, `class_name`, and `caller_count`.

Sources: [src/re_agent/core/models.py:109-140]()

### Types, Structs, and Enums

*   `StructField`: Represents a single field within a struct definition, detailing its `name`, byte `offset`, `type_str`, and `size`.
*   `StructDef`: Represents a complex struct or class definition from the decompiler, including its `name`, total `size`, and a list of `StructField` objects.
*   `EnumValue`: A single named integer mapping inside an enum definition (`name` and `value`).
*   `EnumDef`: An enum definition comprising a `name` and a list of `EnumValue` entries.

Sources: [src/re_agent/core/models.py:142-174]()

### Assembly and Artifacts

*   `AsmResult`: Parsed assembly listing for a function, including instructions text, `instruction_count`, `call_count`, and a boolean flag `has_fp_sensitive`.
*   `AnalysisArtifact`: Generic container for machine-readable or textual evidence returned by an RE backend, defined by its `kind`, `target`, and `content`.
*   `GhidraData`: Aggregated Ghidra analysis metrics for a function, tracking decompile success status, compilation errors, caller/callee metrics, parameter offsets, NaN markers in decompile output, and assembly metrics.

Sources: [src/re_agent/core/models.py:177-240]()

Sources: [src/re_agent/core/models.py:109-240]()

---

## Hook Registry and Evidence Gaps

### HookEntry

The hook registry maps binary function addresses to known source symbols and locking states via CSV registries.

*   `HookEntry`: Represents a single hook entry.
    *   `class_path`: Path/namespace for the class (e.g., `"Vehicle/CTrain"`).
    *   `fn_name`: Name of the function.
    *   `address`: Hex memory address.
    *   `reversed`: Boolean indicating if the function has been successfully reversed.
    *   `locked`: Boolean indicating if the hook is locked against modification.
    *   `is_virtual`: Boolean indicating virtual function status.
    *   Properties: `class_name` (extracts final path component) and `symbol` (fully-qualified string like `CTrain::ProcessControl`).

Sources: [src/re_agent/core/models.py:247-267](), [tests/test_core/test_models.py:58-69]()

### EvidenceGap

Evidence gaps track missing information, unresolved calls, or incomplete analysis artifacts during target planning and knowledge graph ingestion.

*   `EvidenceGap`: Tracks specific gaps in function context or evidence packets (e.g., `unresolved_call`, `unavailable`), linking a target function address to a specific site, origin, and explanatory reason.

Sources: [tests/test_core/test_evidence_gaps.py:8-46]()

---

## Data Model Integration and Flow

The following diagram maps the integration of core data models during a typical reversal and verification iteration handled by `run_fix_loop`.

```mermaid
graph TD
    subgraph "Input Space"
    FT["FunctionTarget"]
    HE["HookEntry"]
    end

    subgraph "Backend Analysis Space"
    DR["DecompileResult"]
    AR["AsmResult"]
    GD["GhidraData"]
    end

    subgraph "Orchestration & Verification"
    RR["ReversalResult"]
    CV["CheckerVerdict"]
    OV["ObjectiveVerdict"]
    VV["ValidationVerdict"]
    end

    FT --> RR
    DR --> OV
    AR --> OV
    GD --> OV
    RR --> CV
    RR --> OV
    RR --> VV

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/re_agent/core/models.py:13-102](), [src/re_agent/core/models.py:109-240](), [tests/test_agents/test_loop.py:33-53]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/re_agent/config/defaults.py](src/re_agent/config/defaults.py)
- [src/re_agent/config/loader.py](src/re_agent/config/loader.py)
- [src/re_agent/config/schema.py](src/re_agent/config/schema.py)
- [tests/test_config/test_loader.py](tests/test_config/test_loader.py)

</details>



## Purpose and Scope

The configuration system in `re-agent` manages runtime options across all subsystems, including decompiler backends, LLM provider settings, orchestrator behavior, static parity rules, candidate validation gates, and project-specific parsing patterns. It supports multi-tier configuration precedence, enabling fine-grained control via project YAML files, environment variables, and inline command-line interface (CLI) overrides.

Sources: `docs/configuration.md:1-4`, `src/re_agent/config/schema.py:1-7`, `src/re_agent/config/loader.py:1-3`

---

## Loader Precedence and Architecture

The configuration loading pipeline is coordinated by `load_config()` in `src/re_agent/config/loader.py`. The system merges inputs according to a strict priority hierarchy:

$$\text{CLI Overrides} > \text{Environment Variables} > \text{YAML Configuration File} > \text{Hardcoded Defaults}$$

```mermaid
graph TD
    CLI["CLI Overrides (_apply_cli_overrides)"] --> Merged["Raw Configuration Dictionary"]
    Env["Environment Variables (_apply_env_overrides)"] --> Merged
    YAML["YAML File (_load_yaml_file & _deep_merge)"] --> Merged
    Defaults["Default Template (DEFAULT_CONFIG_YAML)"] --> Merged
    Merged --> Coerced["Type Coercion & Validation (_build_with_coercion)"]
    Coerced --> FinalConfig["ReAgentConfig Instance"]

    subgraph "Natural Language Space"
        CLI_NL["Command Line Flags"]
        Env_NL["Environment Variables"]
        YAML_NL["re-agent.yaml File"]
    end

    CLI_NL -.-> CLI
    Env_NL -.-> Env
    YAML_NL -.-> YAML
```

Sources: `docs/configuration.md:6-9`, `src/re_agent/config/loader.py:24-191`, `tests/test_config/test_loader.py:54-66`

---

## Configuration Schema and Data Models

The structured configuration state is represented by a set of dataclasses defined in `src/re_agent/config/schema.py`. The top-level container is `ReAgentConfig`, which aggregates sub-configurations for specific domains.

```mermaid
graph TD
    ReAgentConfig["ReAgentConfig (src/re_agent/config/schema.py)"] --> ProjectProfile["ProjectProfile"]
    ReAgentConfig --> LLMConfig["LLMConfig"]
    ReAgentConfig --> AgentModelsConfig["AgentModelsConfig"]
    ReAgentConfig --> BackendConfig["BackendConfig"]
    ReAgentConfig --> ParityConfig["ParityConfig"]
    ReAgentConfig --> OrchestratorConfig["OrchestratorConfig"]
    ReAgentConfig --> ValidationConfig["ValidationConfig"]
    ReAgentConfig --> OutputConfig["OutputConfig"]

    subgraph "Sub-Configurations"
        ProjectProfile
        LLMConfig
        AgentModelsConfig
        BackendConfig
        ParityConfig
        OrchestratorConfig
        ValidationConfig
        OutputConfig
    end
```

### Core Dataclasses

* **`ReAgentConfig`**: Root schema container holding all configuration groups [src/re_agent/config/schema.py:158-182]().
* **`ProjectProfile`**: Defines project-specific paths, hook patterns, stub markers, class macros, and custom prompt rules [src/re_agent/config/schema.py:9-50]().
* **`LLMConfig`**: Configures LLM provider bindings, endpoints, rate limits, timeouts, and token costs [src/re_agent/config/schema.py:53-68]().
* **`AgentModelsConfig`**: Optional per-role overrides (`reverser`, `checker`) allowing different models or providers for distinct agent workflows [src/re_agent/config/schema.py:71-80]().
* **`BackendConfig`**: Specifies decompiler integration settings such as `ghidra-bridge` or `ghidra-json`, execution paths, and timeouts [src/re_agent/config/schema.py:83-91]().
* **`ParityConfig`**: Controls static parity verification, warning differences, caching directories, and rule file paths [src/re_agent/config/schema.py:94-103]().
* **`OrchestratorConfig`**: Governs loop parameters including `max_review_rounds`, `max_llm_calls_per_function`, `cumulative_validation`, and function selection strategies [src/re_agent/config/schema.py:106-120]().
* **`ValidationConfig`**: Dictates candidate overlay handling, isolated project copies, compilation/test/runtime commands, and security trust flags [src/re_agent/config/schema.py:123-145]().
* **`OutputConfig`**: Defines report directories, log outputs, and session state serialization targets [src/re_agent/config/schema.py:148-155]().

Sources: `src/re_agent/config/schema.py:1-182`

---

## Default Templates and Project Profiles

The system provides built-in default configurations and project-specific profile templates in `src/re_agent/config/defaults.py`. 

### Built-in Templates
* **`DEFAULT_CONFIG_YAML`**: The primary string template written during `re-agent init`, defaulting to a GTA-reversed style layout (`gta-reversed`) [src/re_agent/config/defaults.py:6-106]().
* **`EXAMPLE_PROFILE_TEMPLATES`**: A dictionary containing predefined profile configurations including `generic-cpp`, `windows-x64`, `gta-reversed`, and `openrct2` [src/re_agent/config/defaults.py:108-185](). These profiles configure language standards, regex hook patterns (`hook_patterns`), stub markers (`stub_markers`), and source extensions.

Sources: `src/re_agent/config/defaults.py:1-186`

---

## Environment Variables and Overrides

Environment variables prefixed with `RE_AGENT_` are automatically loaded and mapped to their respective configuration paths during initialization (`_apply_env_overrides`) [src/re_agent/config/loader.py:52-76]().

| Environment Variable | Target Configuration Key | Type |
| :--- | :--- | :--- |
| `RE_AGENT_LLM_PROVIDER` | `llm.provider` | `str` |
| `RE_AGENT_LLM_API_KEY` | `llm.api_key` | `str` |
| `RE_AGENT_LLM_MODEL` | `llm.model` | `str` |
| `RE_AGENT_LLM_BASE_URL` | `llm.base_url` | `str` |
| `RE_AGENT_BACKEND_CLI_PATH` | `backend.cli_path` | `str` |
| `RE_AGENT_BACKEND_TIMEOUT` | `backend.timeout_s` | `int` |

CLI overrides use dot-notation keys (e.g., `'llm.provider'`, `'orchestrator.max_review_rounds'`) which are parsed and merged via `_apply_cli_overrides()` before type coercion (`_build_with_coercion`) converts raw inputs into their designated dataclass field types [src/re_agent/config/loader.py:79-136]().

Sources: `docs/configuration.md:10-20`, `src/re_agent/config/loader.py:52-136`, `tests/test_config/test_loader.py:54-66`

---

# Page: Target Planning and Knowledge Graph

# Target Planning and Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/backend/exports.py](src/re_agent/backend/exports.py)
- [src/re_agent/cli/cmd_plan.py](src/re_agent/cli/cmd_plan.py)
- [src/re_agent/core/identity.py](src/re_agent/core/identity.py)
- [src/re_agent/core/knowledge_graph.py](src/re_agent/core/knowledge_graph.py)
- [src/re_agent/core/session.py](src/re_agent/core/session.py)
- [src/re_agent/core/target_plan.py](src/re_agent/core/target_plan.py)
- [tests/test_core/test_knowledge_graph.py](tests/test_core/test_knowledge_graph.py)
- [tests/test_core/test_target_plan.py](tests/test_core/test_target_plan.py)

</details>



This page details the implementation of deterministic target planning, bounded graph traversal, manifest serialization schemas, project fingerprinting, evidence gap recording, the persistent knowledge graph (`KnowledgeGraph`), and JSON-backed session tracking (`Session`).

---

## 1. Target Planning and Bounded BFS Traversal

ReAgent builds deterministic target inventories without invoking LLM providers [src/re_agent/core/target_plan.py:1](). The planning phase is handled by `build_plan()` in `src/re_agent/core/target_plan.py`, which performs a Breadth-First Search (BFS) traversal over the target binary's function call graph using an `REBackend` instance.

The traversal starts from a collection of seed addresses or search patterns [src/re_agent/cli/cmd_plan.py:16-23]() and explores outgoing edges up to `max_depth` while respecting `max_functions` limits [src/re_agent/core/target_plan.py:87-98]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SeedAddressesAndSearchPatterns"] --> B["BuildPlanFunctionTraversal"]
    end
    subgraph "CodeEntitySpace"
        C["src/re_agent/core/target_plan.py:build_plan"] --> D["src/re_agent/backend/protocol.REBackend.decompile"]
        D --> E["src/re_agent/core/models.FunctionTarget"]
        E --> F["collections.deque"]
    end
    B --> C
```
*Sources: `src/re_agent/core/target_plan.py`, `src/re_agent/cli/cmd_plan.py`*

### BFS Traversal Mechanics

1. **Seed Initialization**: Seed addresses are normalized and sorted into unique root nodes [src/re_agent/core/target_plan.py:90]().
2. **Queue Processing**: A `deque` tracks tuples of `(address, depth)` [src/re_agent/core/target_plan.py:94]().
3. **Decompilation and Metadata Extraction**: For each popped address, the backend calls `decompile(address)` to extract signatures, class scopes, function names, and caller metrics [src/re_agent/core/target_plan.py:103-106]().
4. **Context Ingestion**: If backend capabilities advertise `has_context`, `get_context(address)` is invoked to pull structural metadata, globals, strings, and embedded evidence gaps [src/re_agent/core/target_plan.py:113-132]().

Sources: `src/re_agent/core/target_plan.py`, `src/re_agent/cli/cmd_plan.py`

---

## 2. TargetPlan Manifest Schema and Project Fingerprints

Target plans are serialized into bounded JSON manifests via the `TargetPlan` dataclass [src/re_agent/core/target_plan.py:17-29](). Each manifest requires a valid 64-character hexadecimal project fingerprint (`identity`) to ensure cached results do not go stale if binary exports or project profiles change [src/re_agent/core/target_plan.py:35-37]()].

### Manifest Schema Structure

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema_version` | `int` | Must be `1` [src/re_agent/core/target_plan.py:33]() |
| `identity` | `str` | 64-character SHA-256 project fingerprint [src/re_agent/core/target_plan.py:36]() |
| `seeds` | `list[str]` | Normalized root addresses [src/re_agent/core/target_plan.py:45]() |
| `functions` | `list[FunctionTarget]` | Discovered functions with addresses, class names, and caller counts [src/re_agent/core/target_plan.py:48-60]() |
| `edges` | `list[dict[str, str]]` | Call graph edges (`source` -> `target`) [src/re_agent/core/target_plan.py:63-69]() |
| `gaps` | `list[EvidenceGap]` | Recorded missing evidence or query failures [src/re_agent/core/target_plan.py:70]() |
| `evidence` | `dict[str, dict]` | Raw decompilation and context records mapped by address [src/re_agent/core/target_plan.py:71-76]() |
| `max_depth` | `int` | Maximum traversal depth limit [src/re_agent/core/target_plan.py:41-46]() |
| `max_functions` | `int` | Upper bound on discovered functions [src/re_agent/core/target_plan.py:41-46]() |

Sources: `src/re_agent/core/target_plan.py`

### Project Fingerprinting (`project_fingerprint`)

Project fingerprints are computed in `src/re_agent/core/identity.py` by hashing acceptance policies, validation settings, parity rules, backend profiles, and source file modifications [src/re_agent/core/identity.py:13-43]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ComputeProjectFingerprint"] --> B["HashConfigurationAndSourceFiles"]
    end
    subgraph "CodeEntitySpace"
        C["src/re_agent/core/identity.py:project_fingerprint"] --> D["src/re_agent/config.schema.ReAgentConfig"]
        D --> E["hashlib.sha256"]
        E --> F["Path.rglob"]
    end
    B --> C
```
*Sources: `src/re_agent/core/identity.py`*

Sources: `src/re_agent/core/identity.py`

---

## 3. Evidence Gaps and Query Failure Recovery

When backends fail to retrieve decompiler output, call contexts, or cross-references, `build_plan` captures these failures as `EvidenceGap` objects rather than crashing the planning pipeline [src/re_agent/core/target_plan.py:108-111]().

```python
# Example error capturing pattern in target planning
try:
    dec = backend.decompile(address)
except (OSError, ValueError, RuntimeError, NotImplementedError) as exc:
    reason = str(exc).strip() or type(exc).__name__
    plan.gaps.append(EvidenceGap(address, reason, "decompile", "query_failed"))
```
*Sources: `src/re_agent/core/target_plan.py:108-110`*

Manifests containing query failures remain fully loadable and round-trippable [tests/test_test_core/test_target_plan.py:49-59](), ensuring partial analysis visibility.

Sources: `src/re_agent/core/target_plan.py`, `tests/test_core/test_target_plan.py`

---

## 4. Knowledge Graph Persistence and Neighborhood Queries

The `KnowledgeGraph` class in `src/re_agent/core/knowledge_graph.py` provides a persistent, JSON-backed graph store for binary entities [src/re_agent/core/knowledge_graph.py:15-16](). It ingests function contexts and builds relational links between functions, strings, and global variables [src/re_agent/core/knowledge_graph.py:34-74]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IngestFunctionContextJson"] --> B["ExtractNodesAndEdges"]
    end
    subgraph "CodeEntitySpace"
        C["src/re_agent/core/knowledge_graph.py:KnowledgeGraph.ingest_context"] --> D["src/re_agent/core/knowledge_graph.py:KnowledgeGraph._put"]
        D --> E["src/re_agent/core/knowledge_graph.py:KnowledgeGraph._edge"]
        E --> F["src/re_agent/core/knowledge_graph.py:KnowledgeGraph.neighborhood"]
    end
    B --> C
```
*Sources: `src/re_agent/core/knowledge_graph.py`*

### Ingestion and Neighborhood Subgraphs

- **`ingest_context(content)`**: Parses JSON payloads with `kind: "function-context"`, extracts callees, string references, and global variable accesses, updating internal node tables and replacing prior gap observations for that function address [src/re_agent/core/knowledge_graph.py:34-74]().
- **`neighborhood(address, max_chars)`**: Queries local graph edges originating from or targeting a specific function node, serializes the sub-graph payload, and bounds the output length using `bounded_evidence()` [src/re_agent/core/knowledge_graph.py:76-88]().

Sources: `src/re_agent/core/knowledge_graph.py`, `tests/test_core/test_knowledge_graph.py`

---

## 5. Session State and Identity Tracking

Reversal progress is persistently tracked across runs using the `Session` class in `src/re_agent/core/session.py` [src/re_agent/core/session.py:1-18]().

### Session Binding and History Archival

When a session is bound to an execution identity (`Session.bind`), it verifies the current project fingerprint [src/re_agent/core/session.py:39-44](). If the project fingerprint changes (indicating modified source files, updated compiler configurations, or altered acceptance criteria), active function records and checkpoints are automatically archived into a `history` list, preventing stale verification state from contaminating new runs [src/re_agent/core/session.py:45-48]().

### Checkpointing and Result Recording

- **`record_checkpoint(result)`**: Saves intermediate analysis state and structured feedback for a function target [src/re_agent/core/session.py:52-59]().
- **`record_result(result)`**: Persists final run metrics, objective verdicts, validation checks, parity statuses, and code hashes into the session progress JSON file with thread-safe file locking [src/re_agent/core/session.py:65-92]().

Sources: `src/re_agent/core/session.py`

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/utils/address.py](src/re_agent/utils/address.py)
- [src/re_agent/utils/evidence.py](src/re_agent/utils/evidence.py)
- [src/re_agent/utils/process.py](src/re_agent/utils/process.py)
- [src/re_agent/utils/storage.py](src/re_agent/utils/storage.py)
- [src/re_agent/utils/templates.py](src/re_agent/utils/templates.py)
- [src/re_agent/utils/text.py](src/re_agent/utils/text.py)

</details>



The purpose and scope of this page is to document the low-level utility modules within `src/re_agent/utils/`, which provide shared primitives for address normalization, subprocess execution, atomic storage with advisory locking, evidence payload bounding, string template interpolation, and C++/assembly text analysis. These foundational components are consumed across CLI layers, the reverser/checker loop, and structural verification engines.

---

## 1. Address Normalization and Formatting

The `src/re_agent/utils/address.py` module normalizes hexadecimal address representations across different backends and user inputs, ensuring consistent canonical lookup keys in knowledge graphs and target manifests.

* `normalize_address(addr: str) -> str`: Strips whitespace, converts to lowercase, handles module-prefixed addresses (e.g. `module:0x5E3E90`), removes the `0x` prefix, and left-pads the result with zeros to a uniform width of 8 characters [src/re_agent/utils/address.py:5-21]().
* `format_address(addr: str) -> str`: Cleans and guarantees an `0x` prefix and lowercase representation [src/re_agent/utils/address.py:24-36]().
* `checked_address(value: object) -> str`: Validates external hexadecimal inputs via a regular expression match (`(?:0[xX])?[0-9a-fA-F]+`) without truncating width, raising a `ValueError` on malformed inputs before calling `normalize_address` [src/re_agent/utils/address.py:40-46]().

Sources: `[src/re_agent/utils/address.py:1-46]()`

---

## 2. Process Execution

Subprocess management is handled in `src/re_agent/utils/process.py`, which provides robust wrappers around Python's `subprocess` module to handle timeouts, separate or combined stream capture, output length limitations, and process group cleanup.

* `run_cmd(args: Sequence[str], timeout_s: int = 45) -> tuple[bool, str]`: Executes a command, captures combined stdout/stderr, enforces a wall-clock timeout, and returns `(ok, output)` [src/re_agent/utils/process.py:9-34]().
* `run_cmd_split(args: Sequence[str], timeout_s: int = 45) -> tuple[int, str, str]`: Separates stdout and stderr streams while handling execution failures and timeouts [src/re_agent/utils/process.py:36-57]().
* `run_process(args: Sequence[str], *, cwd: str | None = None, env: dict[str, str] | None = None, input_text: str | None = None, timeout_s: float = 45, max_output_bytes: int = 1_048_576) -> subprocess.CompletedProcess[str]`: Spawns a new session (`start_new_session=True` on POSIX) or process group (Windows `taskkill`), bounds captured output sizes using temporary files to protect memory against runaway build logs, and returns a `CompletedProcess` instance [src/re_agent/utils/process.py:59-106]().

```mermaid
graph TD
    A["UserCommand"] -->|Calls| B["run_process"]
    B -->|Spawns Popen| C["SubprocessExecution"]
    C -->|Timeout / Exception| D["KillProcessGroup"]
    C -->|Normal Completion| E["ReadTailAndTruncate"]
    E -->|Returns| F["CompletedProcess"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Process Execution Data Flow*

Sources: `[src/re_agent/utils/process.py:1-106]()`

---

## 3. Atomic Storage and Locking

To prevent data corruption from concurrent agent processes or abrupt interruptions, `src/re_agent/utils/storage.py` implements atomic writes and multi-process file locking.

* `atomic_json(path: Path, data: Any) -> None`: Serializes data to JSON via a temporary file created in the target directory (`tempfile.mkstemp`), flushes file descriptors, forces disk synchronization (`os.fsync`), and atomically replaces the destination file via `os.replace` [src/re_agent/utils/storage.py:14-25]().
* `file_lock(path: Path) -> Iterator[None]`: A context manager implementing advisory locking using `fcntl.flock` on POSIX systems and `msvcrt.locking` on Windows [src/re_agent/utils/storage.py:27-50]().

```mermaid
graph TD
    A["KnowledgeGraphUpdate"] -->|Calls| B["atomic_json"]
    B -->|Mkstemp| C["TemporaryFile"]
    C -->|Fdump & Fsync| D["DiskSync"]
    D -->|OsReplace| E["TargetJSONPath"]
    F["ConcurrentAccess"] -->|Managed By| G["file_lock"]
    G -->|fcntl/msvcrt| H["ExclusiveLock"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Atomic Storage and File Locking Integration*

Sources: `[src/re_agent/utils/storage.py:1-50]()`

---

## 4. Evidence Bounding

Large decompiler outputs, raw abstract syntax trees, and verbose JSON evidence payloads can exhaust LLM token limits. The `src/re_agent/utils/evidence.py` module manages this constraint.

* `bounded_evidence(content: str, max_chars: int = 8000) -> str`: Inspects string content. If it exceeds `max_chars`, it attempts to parse the content as JSON [src/re_agent/utils/evidence.py:9-14](). If parsing fails, it truncates the raw string [src/re_agent/utils/evidence.py:14-15](). If parsing succeeds, it recursively prunes dictionaries, lists, and strings (limiting collection sizes and nesting depths) until the rendered JSON payload fits within the character budget [src/re_agent/utils/evidence.py:16-34]().

Sources: `[src/re_agent/utils/evidence.py:1-34]()`

---

## 5. Template Rendering

The `src/re_agent/utils/templates.py` module provides string interpolation helpers for prompt building and configuration scaffolding.

* `render_template(template_path: Path, **variables: str) -> str`: Reads a template file from disk and performs variable substitution [src/re_agent/utils/templates.py:8-23]().
* `render_template_string(template_text: str, **variables: str) -> str`: Performs safe template string interpolation using `string.Template.safe_substitute`, leaving unresolved placeholders intact rather than raising exceptions [src/re_agent/utils/templates.py:26-40]().

Sources: `[src/re_agent/utils/templates.py:1-40]()`

---

## 6. Text and Source Analysis

The `src/re_agent/utils/text.py` module supplies regular expressions, keyword sets, and analysis functions to inspect C++ source code and assembly listings.

* `strip_comments(text: str) -> str`: Removes block comments (`/* ... */`) and line comments (`// ...`) from C++ source code using compiled regular expressions (`COMMENT_BLOCK_RE`, `COMMENT_LINE_RE`) [src/re_agent/utils/text.py:10-11, 84-86]().
* `count_calls(body_no_comments: str, stub_call_prefix: str = "plugin::Call") -> tuple[int, int, int]`: Scans comment-stripped code for function calls using `TOKEN_CALL_RE`, filtering out C++ keywords and operator overloads, to return a tuple of `(total_calls, plugin_calls, non_plugin_calls)` [src/re_agent/utils/text.py:89-116]().
* `count_control_flow(body_no_comments: str) -> int`: Counts occurrences of control-flow keywords (`if`, `for`, `while`, `switch`, `do`, `goto`) via `CONTROL_FLOW_RE` [src/re_agent/utils/text.py:13, 119-121]().
* `has_fp_token(text: str) -> bool`: Checks if source text contains floating-point math tokens defined in `FP_SOURCE_TOKENS` [src/re_agent/utils/text.py:38-60, 124-126]().
* `parse_asm_line_op(line: str) -> str | None`: Extracts instruction opcodes from assembly listing lines matching `ASM_LINE_RE` [src/re_agent/utils/text.py:14, 129-141]().
* `has_fp_asm(instructions: str) -> bool`: Iterates through instructions to detect floating-point sensitive opcodes matching `FP_ASM_PREFIXES` [src/re_agent/utils/text.py:62-77, 144-150]().

```mermaid
graph TD
    A["RawCppSource"] -->|Calls| B["strip_comments"]
    B -->|Processed Text| C["count_calls"]
    B -->|Processed Text| D["count_control_flow"]
    B -->|Processed Text| E["has_fp_token"]
    F["AssemblyListing"] -->|Calls| G["parse_asm_line_op"]
    G -->|Opcode| H["has_fp_asm"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Text and Source Analysis Functions Data Flow*

Sources: `[src/re_agent/utils/text.py:1-150]()`

---

# Page: Agents, LLM Providers and Orchestration

# Agents, LLM Providers and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/__init__.py](src/re_agent/__init__.py)
- [src/re_agent/agents/checker.py](src/re_agent/agents/checker.py)
- [src/re_agent/agents/prompts/checker_task.md](src/re_agent/agents/prompts/checker_task.md)
- [src/re_agent/orchestrator/__init__.py](src/re_agent/orchestrator/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how ReAgent coordinates autonomous reverse engineering tasks. The system relies on an iterative feedback loop between reverser and checker agents, an abstraction layer over various LLM backends, and orchestrator runners that manage single functions, classes, or full target manifests [src/re_agent/__init__.py:1-2](). 

For comprehensive technical details, consult the child pages:
- [Reverser / Checker Loop](#4.1)
- [LLM Provider Layer](#4.2)
- [Orchestrator Runners](#4.3)

---

## 4.1 Reverser and Checker Agents Loop

The core reasoning loop in ReAgent pairs a `ReverserAgent` (which generates candidate C/C++ code from binary evidence) with a `CheckerAgent` (`src/re_agent/agents/checker.py:21-139`). The `CheckerAgent` evaluates generated code against Ghidra decompilation data [src/re_agent/agents/checker.py:31-45] and independent binary investigation evidence [src/re_agent/agents/checker.py:46-50], parsing structured verdicts (`PASS` or `FAIL`) along with remediation instructions [src/re_agent/agents/checker.py:75-138].

```mermaid
graph TD
    A[FunctionTarget] --> B[ReverserAgent]
    B --> C["CandidateCode"]
    C --> D[CheckerAgent]
    D --> E{CheckerVerdict}
    E -->|FAIL| B
    E -->|PASS| F[VerificationPipeline]
```
*Figure 1: Reverser-Checker Iterative Loop in Code Space.*

**Sources:**
- `src/re_agent/agents/checker.py:21-139`

For details, see [Reverser / Checker Loop](#4.1).

---

## 4.2 LLM Provider Layer

To remain agnostic to specific large language model vendors, ReAgent implements a standardized `LLMProvider` protocol alongside a registry for dynamic selection. This layer handles interactions with Claude APIs and CLIs, OpenAI-compatible endpoints, and Codex CLI subprocess management while tracking observed usage and token costs.

```mermaid
graph TD
    subgraph LLMAbstraction ["LLM Provider Layer"]
        P[LLMProviderProtocol] --> C[ClaudeProvider]
        P --> O[OpenAICompatibleProvider]
        P --> X[CodexCLIProvider]
    end
    subgraph Consumers ["Agent Consumers"]
        CA[CheckerAgent] --> P
        RA[ReverserAgent] --> P
    end
```
*Figure 2: LLM Provider Protocol and Agent Consumers.*

**Sources:**
- `src/re_agent/agents/checker.py:24-26`

For details, see [LLM Provider Layer](#4.2).

---

## 4.3 Orchestrator Runners

Orchestrator runners drive the high-level execution flow, coordinating target selection, LLM call budgets, and cumulative validation across single targets or entire classes. Entry points such as `reverse_single` and `reverse_class` orchestrate the backend queries, agent interactions, and candidate verification steps [src/re_agent/orchestrator/__init__.py:1-4].

```mermaid
graph TD
    CLI[CLICommandSurface] --> R[OrchestratorRunner]
    R --> RS["reverse_single"]
    R --> RC["reverse_class"]
    RS --> CA[CheckerAgent]
    RC --> CA
```
*Division of Runners and Orchestration Control Flow.*

**Sources:**
- `src/re_agent/orchestrator/__init__.py:1-4`

For details, see [Orchestrator Runners](#4.3).

---

# Page: Reverser / Checker Loop

# Reverser / Checker Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/__init__.py](src/re_agent/__init__.py)
- [src/re_agent/agents/checker.py](src/re_agent/agents/checker.py)
- [src/re_agent/agents/loop.py](src/re_agent/agents/loop.py)
- [src/re_agent/agents/prompts/checker_system.md](src/re_agent/agents/prompts/checker_system.md)
- [src/re_agent/agents/prompts/checker_task.md](src/re_agent/agents/prompts/checker_task.md)
- [src/re_agent/agents/prompts/fix_instructions.md](src/re_agent/agents/prompts/fix_instructions.md)
- [src/re_agent/agents/prompts/reverser_system.md](src/re_agent/agents/prompts/reverser_system.md)
- [src/re_agent/agents/prompts/reverser_task.md](src/re_agent/agents/prompts/reverser_task.md)
- [src/re_agent/agents/reverser.py](src/re_agent/agents/reverser.py)
- [src/re_agent/agents/source_context.py](src/re_agent/agents/source_context.py)
- [src/re_agent/verification/__init__.py](src/re_agent/verification/__init__.py)
- [tests/test_agents/test_investigation.py](tests/test_agents/test_investigation.py)
- [tests/test_agents/test_source_context.py](tests/test_agents/test_source_context.py)

</details>



This page details the core iterative fix loop control flow, the cooperation between the `ReverserAgent` and `CheckerAgent`, contextual source retrieval, model-driven read-only investigations, and prompt template engineering.

---

## 1. Control Flow and Orchestration (`loop.py`)

The primary driver of the autonomous reversal process is `run_fix_loop()`, defined in `src/re_agent/agents/loop.py:31-50`(). It coordinates the interaction between the target binary metadata, the reverse engineering backend, LLM providers, structural verifiers, and iterative repair cycles up to a maximum number of rounds (`max_rounds`).

### Execution Flow

1. **Initialization**: Instantiates a unique run identifier (`run_id`), sets up LLM budget tracking via `CallBudget`, and wraps providers in `ObservedProvider` for token usage and cost logging [src/re_agent/agents/loop.py:69-75]().
2. **Agent Setup**: Configures `ReverserAgent` and `CheckerAgent` with appropriate session, indexer, and profile references [src/re_agent/agents/loop.py:76-87]().
3. **Round Iteration**: Runs a loop from `1` to `max_rounds`:
   - **Round 1 (Reverse)**: Calls `reverser.reverse(target)` to obtain initial C++ source code and extraction tags [src/re_agent/agents/loop.py:104-105]().
   - **Subsequent Rounds (Fix)**: If validation fails, calls `reverser.fix()` passing checker reports, accumulated issues, and fix instructions [src/re_agent/agents/loop.py:107-114]().
   - **Check**: Invokes `checker.check(code, target)` to evaluate semantic alignment against Ghidra decompilation [src/re_agent/agents/loop.py:131-132]().
   - **Objective Verification**: If enabled, executes `verify_candidate()` to check structural constraints, call counts, and control flow tolerances [src/re_agent/agents/loop.py:135-144]().
4. **Termination**: Returns a `ReversalResult` containing the final code, verdicts, round counts, and success status [src/re_agent/agents/loop.py:165-174]().

```mermaid
graph TD
    A["run_fix_loop"] --> B["ReverserAgent.reverse"]
    B --> C["CheckerAgent.check"]
    C --> D["verify_candidate"]
    D --> E{"Verdict == PASS?"}
    E -- "No" --> F["ReverserAgent.fix"]
    F --> C
    E -- "Yes" --> G["ReversalResult"]
    E -- "Max Rounds Reached" --> G
```
*Sources: `src/re_agent/agents/loop.py:31-174`()*

---

## 2. Reverser Agent and Context Assembly (`reverser.py`, `source_context.py`)

The `ReverserAgent` (`[src/re_agent/agents/reverser.py:25-39]()`) gathers raw decompile outputs, cross-references, struct definitions, and historical session data to construct a comprehensive prompt for the LLM.

### Context Gathering Pipeline

- **Decompilation**: Retrieves raw C-like pseudo-code from the RE backend via `backend.decompile(target.address)` [src/re_agent/agents/reverser.py:64-65]().
- **Cross-References**: Fetches outbound function calls and reference types using `backend.xrefs_from()` [src/re_agent/agents/reverser.py:70-75]().
- **Data Structures**: Queries structural layouts and member offsets via `backend.get_struct()` [src/re_agent/agents/reverser.py:77-87]().
- **Source Context**: Uses `SourceContextBuilder` (`[src/re_agent/agents/source_context.py:13-31]()`) to inject nearby class headers, sibling methods from the same class, and recently accepted reversals from the session storage [src/re_agent/agents/source_context.py:32-46]().
- **Investigations**: Executes model-requested read-only tool calls (e.g., `pcode`, `cfg`, `strings`) bounded by `max_investigations` [src/re_agent/agents/reverser.py:140-160]().

```mermaid
graph TD
    A["ReverserAgent.reverse"] --> B["REBackend.decompile"]
    A --> C["SourceContextBuilder.build"]
    A --> D["_build_investigation_context"]
    B --> E["Task Prompt Assembly"]
    C --> E
    D --> E
    E --> F["LLMProvider.send"]
    F --> G["_run_action_loop"]
```
*Sources: `src/re_agent/agents/reverser.py:61-132`(), `src/re_agent/agents/source_context.py:32-54`()*

---

## 3. Checker Agent and Verdict Parsing (`checker.py`)

The `CheckerAgent` (`[src/re_agent/agents/checker.py:21-26]`) independently verifies generated C++ source code against Ghidra decompilation and supplementary binary evidence.

### Verification and Parsing

- **Prompt Construction**: Gathers Ghidra decompilation, independent binary evidence bundles, and type layouts into `checker_task.md` [src/re_agent/agents/checker.py:33-56]().
- **LLM Evaluation**: Sends verification messages to `checker_llm` and receives structured markdown or JSON critique [src/re_agent/agents/checker.py:59-71]().
- **Verdict Parsing**: `_parse_json_verdict()` attempts to parse strict JSON responses; if parsing fails, regex patterns (`VERDICT_RE`, `SUMMARY_RE`, `ISSUES_RE`, `FIX_RE`) extract fields into a `CheckerVerdict` dataclass (`[src/re_agent/agents/checker.py:75-138]()`).

```mermaid
graph TD
    A["CheckerAgent.check"] --> B["REBackend.decompile"]
    B --> C["Render checker_task.md"]
    C --> D["LLMProvider.send"]
    D --> E{"JSON Format?"}
    E -- "Yes" --> F["_parse_json_verdict"]
    E -- "No" --> G["Regex Parsing _parse_verdict"]
    F --> H["CheckerVerdict"]
    G --> H
```
*Sources: `src/re_agent/agents/checker.py:31-138`()*

---

## 4. Prompt Templates and Prompt Engineering

Prompt templates are stored as Markdown files under `src/re_agent/agents/prompts/` and rendered using `render_template()` (`[src/re_agent/utils/templates.py]()`).

### Template Overview

| Template File | Role | Key Parameters |
|--------------|------|----------------|
| `reverser_system.md` | System role for reverser agent; defines output expectations and tool use protocol (`[src/re_agent/agents/prompts/reverser_system.md:1-19]()`). | None |
| `reverser_task.md` | Task prompt for reverser agent; injects decompile, xrefs, structs, and source context (`[src/re_agent/agents/prompts/reverser_task.md:1-31]()`). | `${class_name}`, `${function_name}`, `${address}`, `${decompiled}`, `${xrefs}`, `${structs}`, `${source_context}`, `${investigation_context}`, `${language_standard}`, `${project_rules}` |
| `checker_system.md` | System role for checker agent; defines strict equality and expression ordering checks (`[src/re_agent/agents/prompts/checker_system.md:1-16]()`). | None |
| `checker_task.md` | Task prompt for checker agent; compares candidate source against Ghidra output (`[src/re_agent/agents/prompts/checker_task.md:1-15]()`). | `${class_name}`, `${function_name}`, `${address}`, `${reversed_code}`, `${decompiled}` |

*Sources: `src/re_agent/agents/prompts/reverser_system.md:1-20`(), `src/re_agent/agents/prompts/reverser_task.md:1-32`(), `src/re_agent/agents/prompts/checker_system.md:1-17`(), `src/re_agent/agents/prompts/checker_task.md:1-16`()*

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/llm/claude.py](src/re_agent/llm/claude.py)
- [src/re_agent/llm/claude_cli.py](src/re_agent/llm/claude_cli.py)
- [src/re_agent/llm/codex_cli.py](src/re_agent/llm/codex_cli.py)
- [src/re_agent/llm/observed.py](src/re_agent/llm/observed.py)
- [src/re_agent/llm/openai_compat.py](src/re_agent/llm/openai_compat.py)
- [src/re_agent/llm/protocol.py](src/re_agent/llm/protocol.py)
- [src/re_agent/llm/registry.py](src/re_agent/llm/registry.py)
- [tests/test_llm/test_claude_cli.py](tests/test_llm/test_claude_cli.py)
- [tests/test_llm/test_codex_cli.py](tests/test_llm/test_codex_cli.py)
- [tests/test_llm/test_codex_conversation.py](tests/test_llm/test_codex_conversation.py)
- [tests/test_llm/test_protocol.py](tests/test_llm/test_protocol.py)

</details>



## Purpose and Scope

The LLM Provider Layer provides an abstraction over various Large Language Model backends used by ReAgent's reverser and checker agents. It defines a unified runtime protocol [src/re_agent/llm/protocol.py:21-64](), a configuration-driven factory registry [src/re_agent/llm/registry.py:9-69](), multiple concrete implementations (native API and local CLI wrappers) [src/re_agent/llm/claude.py:13-95](), [src/re_agent/llm/claude_cli.py:29-152](), [src/re_agent/llm/openai_compat.py:13-86](), [src/re_agent/llm/codex_cli.py:13-94](), and observability wrappers for token/call budgeting and per-call audit logging [src/re_agent/llm/observed.py:14-76]().

Sources: [src/re_agent/llm/protocol.py:1-64](), [src/re_agent/llm/registry.py:1-69](), [src/re_agent/llm/observed.py:1-76]()

---

## Provider Protocol (`LLMProvider`)

All providers implement the runtime-checkable `@runtime_checkable` `LLMProvider` protocol defined in `src/re_agent/llm/protocol.py` [src/re_agent/llm/protocol.py:21-22](). 

The protocol mandates three core behaviors:
1. `send(messages: list[Message], **kwargs: Any) -> str`: Submits an ordered list of `Message` objects [src/re_agent/llm/protocol.py:9-18]() to the model and returns the assistant response string. Messages with `role="system"` are treated as system instructions.
2. `supports_conversations -> bool`: Indicates whether the provider handles multi-turn conversation context natively [src/re_agent/llm/protocol.py:38-41]().
3. Conversation lifecycle methods: `new_conversation(system: str) -> str` and `resume(conversation_id: str, message: str) -> str` for stateful interactions [src/re_agent/llm/protocol.py:43-64]().

### Diagram: Provider Architecture & Code Mapping

```mermaid
classDiagram
    class LLMProvider {
        <<protocol>>
        +send(messages: list[Message], **kwargs) str
        +supports_conversations bool
        +new_conversation(system: str) str
        +resume(conversation_id: str, message: str) str
    }
    class ClaudeProvider {
        -_client: anthropic.Anthropic
        +send(messages, **kwargs) str
    }
    class OpenAIProvider {
        -_client: openai.OpenAI
        +send(messages, **kwargs) str
    }
    class ClaudeCLIProvider {
        -_claude_bin: str
        +send(messages, **kwargs) str
    }
    class CodexCLIProvider {
        -_codex_bin: str
        +send(messages, **kwargs) str
    }
    class ObservedProvider {
        -provider: LLMProvider
        -budget: CallBudget
        +send(messages, **kwargs) str
    }

    LLMProvider <|-- ClaudeProvider : "implements"
    LLMProvider <|-- OpenAIProvider : "implements"
    LLMProvider <|-- ClaudeCLIProvider : "implements"
    LLMProvider <|-- CodexCLIProvider : "implements"
    LLMProvider <|-- ObservedProvider : "wraps"
```
Sources: [src/re_agent/llm/protocol.py:21-64](), [src/re_agent/llm/claude.py:13-95](), [src/re_agent/llm/openai_compat.py:13-86](), [src/re_agent/llm/claude_cli.py:29-152](), [src/re_agent/llm/codex_cli.py:13-94](), [src/re_agent/llm/observed.py:26-49]()

---

## Provider Registry and Selection

The factory function `create_provider(config: LLMConfig) -> LLMProvider` inside `src/re_agent/llm/registry.py` instantiates the appropriate provider based on the project configuration [src/re_agent/llm/registry.py:9-69]().

| Config Provider String | Instantiated Class | Module Path | Default Model / Fallback |
| :--- | :--- | :--- | :--- |
| `"claude"` | `ClaudeProvider` | `src/re_agent/llm/claude.py` [src/re_agent/llm/claude.py:13]() | `claude-sonnet-4-5-20250929` [src/re_agent/llm/claude.py:29]() |
| `"claude-cli"` | `ClaudeCLIProvider` | `src/re_agent/llm/claude_cli.py` [src/re_agent/llm/claude_cli.py:29]() | `sonnet` [src/re_agent/llm/registry.py:37]() |
| `"openai"`, `"openai-compat"` | `OpenAIProvider` | `src/re_agent/llm/openai_compat.py` [src/re_agent/llm/openai_compat.py:13]() | `gpt-4o` [src/re_agent/llm/openai_compat.py:34]() |
| `"codex"` | `CodexCLIProvider` | `src/re_agent/llm/codex_cli.py` [src/re_agent/llm/codex_cli.py:13]() | `gpt-5.4` [src/re_agent/llm/registry.py:60]() |

If an unrecognized provider string is supplied, `create_provider` raises a `ValueError` [src/re_agent/llm/registry.py:65-69]().

Sources: [src/re_agent/llm/registry.py:1-69]()

---

## Concrete Provider Implementations

### Native API Providers (`ClaudeProvider` & `OpenAIProvider`)
* **ClaudeProvider** (`src/re_agent/llm/claude.py`): Uses the official `anthropic` SDK client [src/re_agent/llm/claude.py:34](). It separates system prompts from message lists and stores response usage statistics in `self.last_metadata` [src/re_agent/llm/claude.py:45-66]().
* **OpenAIProvider** (`src/re_agent/llm/openai_compat.py`): Uses the `openai` SDK client, supporting custom `base_url` configurations for vLLM, Ollama, LM Studio, or Together AI endpoints [src/re_agent/llm/openai_compat.py:38-40]().

### CLI-Backed Providers (`ClaudeCLIProvider` & `CodexCLIProvider`)
These providers leverage local CLI tooling (authenticated via user login sessions rather than raw API keys):
* **ClaudeCLIProvider** (`src/re_agent/llm/claude_cli.py`): Invokes the `claude` binary in non-interactive print mode (`-p`) with tools disabled (`--tools ""`, `--disallowedTools mcp__*`) and requests structured JSON output (`--output-format json`) [src/re_agent/llm/claude_cli.py:30-98](). It parses cost, duration, and session tokens from the CLI stdout payload [src/re_agent/llm/claude_cli.py:136-141]().
* **CodexCLIProvider** (`src/re_agent/llm/codex_cli.py`): Invokes the `codex exec` command in read-only mode (`-s read-only`) with git repo checks skipped [src/re_agent/llm/codex_cli.py:34-42]().

Sources: [src/re_agent/llm/claude.py:13-95](), [src/re_agent/llm/claude_cli.py:29-148](), [src/re_agent/llm/openai_compat.py:13-86](), [src/re_agent/llm/codex_cli.py:13-68]()

---

## Conversation State and Subprocess Handling

CLI providers manage conversation histories and subprocess interactions securely to avoid argument length limits and handle binary/Unicode streams correctly.

### Codex CLI Subprocess & Prompt Rendering
`CodexCLIProvider` renders messages into a standardized text layout using `_render_messages` [src/re_agent/llm/codex_cli.py:88-94]():
```
[ROLE]
Content text...
```
To avoid command-line argument length limits (`E2BIG`), prompts are passed to `codex exec` via standard input (`input=prompt`) with a dash (`-`) argument, while the output is directed to a temporary file via `--output-last-message` [src/re_agent/llm/codex_cli.py:30-51]().

### Diagram: Subprocess & Conversation Flow for Codex CLI

```mermaid
sequenceDiagram
    participant ReAgent as "ReverserAgent"
    participant Codex as "CodexCLIProvider"
    participant Subproc as "subprocess.run"
    participant TempFile as "NamedTemporaryFile"

    ReAgent->>Codex: resume(conversation_id, message)
    Codex->>Codex: Retrieve history & append user message
    Codex->>Codex: _render_messages(history) -> prompt string
    Codex->>TempFile: Create temp out_path
    Codex->>Subproc: run(["codex", "exec", "-s", "read-only", "--output-last-message", out_path, "-"], input=prompt)
    Subproc-->>Codex: CompletedProcess (exit code 0)
    Codex->>TempFile: read_text(encoding="utf-8")
    TempFile-->>Codex: Assistant response text
    Codex->>Codex: Append assistant reply to history
    Codex-->>ReAgent: response_text
```

Sources: [src/re_agent/llm/codex_cli.py:13-94](), [src/re_agent/llm/codex_cli.py:88-94]()

---

## Observed Usage, Cost, and Call Budgets

To prevent runaway loops during iterative agent reversal rounds, ReAgent wraps providers with `ObservedProvider` and `CallBudget` located in `src/re_agent/llm/observed.py` [src/re_agent/llm/observed.py:14-49]().

### `CallBudget`
Enforces a maximum number of LLM invocations [src/re_agent/llm/observed.py:15-23]():
```python
@dataclass
class CallBudget:
    limit: int
    used: int = 0

    def consume(self) -> int:
        if self.used >= self.limit:
            raise RuntimeError(f"LLM call budget exhausted ({self.used}/{self.limit})")
        self.used += 1
        return self.used
```

### `ObservedProvider` Audit Logging
When configured with a `log_dir`, `ObservedProvider` records every LLM transaction to disk as a JSON audit artifact (`call-NNNN-<role>.json`) containing [src/re_agent/llm/observed.py:26-76]()
* The agent role (`reverser` or `checker`) [src/re_agent/llm/observed.py:30]().
* Sequential call number [src/re_agent/llm/observed.py:53]().
* Complete request payloads (messages or conversation resumption inputs) [src/re_agent/llm/observed.py:53]().
* Exact response text or captured exception [src/re_agent/llm/observed.py:59-62]().
* Execution duration in seconds (`duration_s`) [src/re_agent/llm/observed.py:65]().
* Model metadata and token usage counts (`metadata`) [src/re_agent/llm/observed.py:66]().

Sources: [src/re_agent/llm/observed.py:1-76]()

---

# Page: Orchestrator Runners

# Orchestrator Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/cmd_reverse.py](src/re_agent/cli/cmd_reverse.py)
- [src/re_agent/core/function_picker.py](src/re_agent/core/function_picker.py)
- [src/re_agent/orchestrator/batch_runner.py](src/re_agent/orchestrator/batch_runner.py)
- [src/re_agent/orchestrator/class_runner.py](src/re_agent/orchestrator/class_runner.py)
- [src/re_agent/orchestrator/single.py](src/re_agent/orchestrator/single.py)
- [tests/test_core/test_function_picker.py](tests/test_core/test_function_picker.py)
- [tests/test_orchestrator/test_manifest.py](tests/test_orchestrator/test_manifest.py)
- [tests/test_orchestrator/test_single.py](tests/test_orchestrator/test_single.py)

</details>



## Purpose and Scope
This page details the orchestration layer of ReAgent (`src/re_agent/orchestrator/`), which manages execution flow across single functions, entire classes, and bounded multi-class manifests (`TargetPlan`). It covers function selection strategies, cumulative validation in temporary scratch workspaces, and LLM call budgeting.

Sources: `src/re_agent/orchestrator/single.py`, `src/re_agent/orchestrator/class_runner.py`, `src/re_agent/orchestrator/batch_runner.py`

## 1. Orchestration Architecture
The orchestrator sits between the CLI layer (`src/re_agent/cli/cmd_reverse.py`) and the underlying agent loops (`src/re_agent/agents/loop.py`). It coordinates execution through three run modes:
- **Single Runner**: Executes `reverse_single` for an explicit address or resolved target.
- **Class Runner**: Iterates over remaining functions in a class via `reverse_class`, applying selection rules and optional cumulative promotion.
- **Batch/Manifest Runner**: Constrains class and function execution to a serialized `TargetPlan` manifest via `reverse_manifest`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI["cmd_reverse.py"]
        Single["single.py:reverse_single"]
        Class["class_runner.py:reverse_class"]
        Manifest["batch_runner.py:reverse_manifest"]
        Loop["loop.py:run_fix_loop"]
        Picker["function_picker.py:pick_next"]
        Promote["class_runner.py:_promote"]
    end

    CLI -->|calls| Single
    CLI -->|calls| Class
    Class -->|delegates via ManifestBackend| Manifest
    Single -->|invokes| Loop
    Class -->|picks functions via| Picker
    Class -->|promotes verified candidates| Promote
```
Sources: `src/re_agent/cli/cmd_reverse.py:15-145`, `src/re_agent/orchestrator/single.py:28-93`, `src/re_agent/orchestrator/class_runner.py:114-167`, `src/re_agent/orchestrator/batch_runner.py:33-39`, `src/re_agent/core/function_picker.py:11-82`

## 2. Single-Function Runner (`reverse_single`)
`reverse_single` manages the end-to-end reversal of an individual `FunctionTarget`. 

### Data Flow and Control
1. Initializes log directories and sets up a gate function (`gate`) that invokes `validate_result` [src/re_agent/orchestrator/single.py:47-51]().
2. Invokes `run_fix_loop` from `src/re_agent/agents/loop.py` with limits such as `max_rounds`, `max_llm_calls`, and objective verifier options [src/re_agent/orchestrator/single.py:53-72]().
3. Writes successful or attempted code output to the report directory (`reports/code/`), sanitizing path components [src/re_agent/orchestrator/single.py:78-88]().
4. Binds and records the `ReversalResult` in the session state database (`Session`) [src/re_agent/orchestrator/single.py:90-91]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Target["FunctionTarget"]
        RS["single.py:reverse_single"]
        Loop["loop.py:run_fix_loop"]
        Gate["single.py:validate_result"]
        Overlay["candidate.py:create_candidate_overlay"]
        Sess["Session.record_result"]
    end

    Target -->|passed to| RS
    RS -->|executes| Loop
    Loop -->|generates candidate code| Gate
    Gate -->|creates overlay| Overlay
    Overlay -->|records session| Sess
    RS -->|writes file| Out["reports/code/*.cpp"]
```
Sources: `src/re_agent/orchestrator/single.py:28-93`

## 3. Class-Level Runner & Cumulative Validation (`reverse_class`)
The class runner automates the reversal of functions within a single class context.

### Function Iteration & Promotion
`_reverse_class` queries `pick_next` in a loop up to `max_functions` (or `max_functions_per_class`) [src/re_agent/orchestrator/class_runner.py:51-69](). Each selected `FunctionTarget` is passed to `reverse_single` [src/re_agent/orchestrator/class_runner.py:79-87]().

When `validation.copy_project` and `orchestrator.cumulative_validation` are active, successful candidates are promoted via `_promote`:
1. Locates the unique source definition matching the target class and function name using `SourceIndexer` [src/re_agent/orchestrator/class_runner.py:104-106]().
2. Writes the candidate body over the original source file so subsequent function reversals build against previously reversed code [src/re_agent/orchestrator/class_runner.py:108-111]().

### Isolated Scratch Workspaces
`reverse_class` wraps execution in an isolated temporary directory (`tempfile.TemporaryDirectory`) when cumulative validation is enabled [src/re_agent/orchestrator/class_runner.py:126-131](). It copies the project root (ignoring `.git`, `.venv`, `build`, etc.), remaps symbolic links, rewrites compilation database paths (`compile_commands.json`), and replays all previously successful functions from the session before starting [src/re_agent/orchestrator/class_runner.py:132-166]().

Sources: `src/re_agent/orchestrator/class_runner.py:26-167`

## 4. Batch and Manifest Runner (`reverse_manifest`)
The batch runner enables executing ReAgent against a bounded manifest (`TargetPlan`) generated by the `plan` CLI command.

### Implementation
`_ManifestBackend` intercepts backend enumeration methods (`remaining` and `unimplemented`) to restrict function selection strictly to the target functions defined in the `TargetPlan` [src/re_agent/orchestrator/batch_runner.py:15-30](). `reverse_manifest` delegates directly to `reverse_class` with a custom `_ManifestBackend` instance and restricted target addresses [src/re_agent/orchestrator/batch_runner.py:33-39]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Plan["TargetPlan"]
        MB["batch_runner.py:_ManifestBackend"]
        RC["class_runner.py:reverse_class"]
        RS["single.py:reverse_single"]
    end

    Plan -->|wraps in| MB
    MB -->|restricts enumeration| RC
    RC -->|filters targets| RS
```
Sources: `src/re_agent/orchestrator/batch_runner.py:15-39`, `tests/test_orchestrator/test_manifest.py:18-39`

## 5. Function Selection Strategies (`pick_next`)
When running class-level or batch reversals, `pick_next` determines the priority order in which functions are analyzed [src/re_agent/core/function_picker.py:11-82](). It filters out completed functions and those exceeding `max_attempts_per_function` [src/re_agent/core/function_picker.py:41]().

Available strategies (`strategy` configuration parameter):
- **`high-impact` (default)**: Ranks candidates by caller count descending (`-f.caller_count`), prioritizing functions called most frequently [src/re_agent/core/function_picker.py:74]().
- **`easiest-first`**: Ranks candidates by caller count ascending (`f.caller_count`), targeting leaf functions or low-impact utilities first [src/re_agent/core/function_picker.py:72]().
- **`dependency-order`**: Performs a topological BFS/DFS traversal over `backend.xrefs_from` dependencies so that leaf nodes are reversed before their callers [src/re_agent/core/function_picker.py:47-70]().

Sources: `src/re_agent/core/function_picker.py:11-82`, `tests/test_core/test_function_picker.py:12-60`

## 6. LLM Call Budgets and Resource Limits
Orchestrator runners enforce strict LLM call limits and review rounds to prevent runaway token expenditure:
- **`max_review_rounds`**: Limits the fix loop feedback cycles per function (default 4) [src/re_agent/orchestrator/single.py:58]().
- **`max_llm_calls_per_function`**: Caps total LLM invocations across the reverser and checker agents within `run_fix_loop` [src/re_agent/orchestrator/single.py:71]().
- **`max_attempts_per_function`**: Prevents infinite retry loops on persistently failing functions across session runs [src/re_agent/core/function_picker.py:16]().
- **`max_functions_per_class`**: Limits batch processing scope per class run [src/re_agent/orchestrator/class_runner.py:51]().

Sources: `src/re_agent/orchestrator/single.py:58-71`, `src/re_agent/orchestrator/class_runner.py:51`, `src/re_agent/core/function_picker.py:16`

---

# Page: Verification and Parity

# Verification and Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/parity/__init__.py](src/re_agent/parity/__init__.py)
- [src/re_agent/verification/objective.py](src/re_agent/verification/objective.py)
- [tests/test_verification/test_objective.py](tests/test_verification/test_objective.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the acceptance gates and verification pipelines used in ReAgent to evaluate generated code candidates [src/re_agent/verification/objective.py:1-1]. ReAgent subjects every candidate to a multi-tiered verification flow: a non-LLM structural verifier for fast conservative checks, candidate overlay validation gates for compilation and execution tests, and a parity engine for semantic comparison. 

For deep technical specifications, refer to the child pages:
- [Structural (Objective) Verifier](#5.1)
- [Candidate Overlays and Validation Gates](#5.2)
- [Parity Engine](#5.3)

```mermaid
graph TD
    subgraph "Verification Pipeline"
        Candidate["Candidate Code"] --> Objective["verify_candidate() src/re_agent/verification/objective.py"]
        Objective -->|PASS/FAIL/UNKNOWN| Gate["Candidate Validation Gates"]
        Gate --> Parity["run_parity() src/re_agent/parity/engine.py"]
    end

    subgraph "Backend Evidence"
        Backend["REBackend Protocol"] -->|Decompile/CFG/Pcode| Objective
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [src/re_agent/verification/objective.py:1-19](), [src/re_agent/parity/__init__.py:1-4]()*

---

## 5.1 Structural (Objective) Verifier
The objective verifier performs conservative structural analysis on candidate code without relying on an LLM [src/re_agent/verification/objective.py:1-1]. Orchestrated by `verify_candidate`, it compares extracted candidate source bodies against decompilation evidence, assembly metrics, control flow graphs (CFGs), and p-code IR artifacts [src/re_agent/verification/objective.py:13-19]. 

It utilizes tunable parameters such as `call_count_tolerance` and `control_flow_tolerance` to flag wholesale discrepancies—such as missing return statements, stripped branches, or mismatched call volumes—returning an `ObjectiveVerdict` (`PASS`, `FAIL`, or `UNKNOWN`) [src/re_agent/verification/objective.py:13-26, 130-145].

For details, see [Structural (Objective) Verifier](#5.1).

*Sources: [src/re_agent/verification/objective.py:1-145]()*, [tests/test_verification/test_objective.py:1-40]()

---

## 5.2 Candidate Overlays and Validation Gates
Once a candidate passes initial structural checks, ReAgent constructs isolated workspace overlays to test the implementation. This involves extracting candidate bodies, duplicating project files into secure overlay dirs, and executing build, test, and runtime validation gates. 

This phase supports both portable and shell-based verification commands, operating under a strict trust model and leveraging differential harnesses to ensure regressions are caught early.

For details, see [Candidate Overlays and Validation Gates](#5.2).

*Sources: [src/re_agent/verification/objective.py:13-19]()*, [tests/test_verification/test_objective.py:34-41]()

---

## 5.3 Parity Engine
The parity engine performs advanced semantic and heuristic evaluation of generated code against reference expectations. It coordinates heuristic parity signals, applies semantic rules, computes scoring metrics, and manages caching alongside source indexing and `clang` index body ranges.

Entry points for the engine include `run_parity` and `score_findings` [src/re_agent/parity/__init__.py:1-4].

For details, see [Parity Engine](#5.3).

*Sources: [src/re_agent/parity/__init__.py:1-4]()*, [src/re_agent/parity/engine.py:1-1]()

---

# Page: Structural (Objective) Verifier

# Structural (Objective) Verifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/verification/objective.py](src/re_agent/verification/objective.py)
- [tests/test_verification/test_objective.py](tests/test_verification/test_objective.py)

</details>



## Purpose and Scope
The structural objective verifier provides a non-LLM validation gate that evaluates candidate source code against low-level binary evidence artifacts (decompiler output, disassembly, control flow graphs, and p-code IR). It operates independently of large language models to catch regressions, wholesale logic removals, and gross structural mismatches prior to expensive runtime testing or candidate overlay application.

Sources: `[src/re_agent/verification/objective.py:1-20]()`

---

## Core Verification Pipeline and Control Flow
The entry point for this subsystem is `verify_candidate()`, defined in `[src/re_agent/verification/objective.py:13]`. This function takes the raw candidate source string, a `FunctionTarget` descriptor, and an `REBackend` instance. It executes a series of conservative checks, comparing metrics extracted from the candidate code against those retrieved from the binary backend.

```mermaid
graph TD
    Start["CandidateCodeInput"] --> Extract["_extract_body() src/re_agent/verification/objective.py:148"]
    Extract --> Decompile["BackendDecompile REBackend:decompile"]
    Decompile --> ConstCheck{"Constant Return Match?"}
    ConstCheck -->|Yes| CalleeCheck["Callee & Control Flow Count"]
    ConstCheck -->|No| FlagConst["Record Mismatch Finding"]
    CalleeCheck --> ASMCheck{"Backend has_asm?"}
    ASMCheck -->|Yes| ASMExec["Get ASM and Check Call Count"]
    ASMCheck -->|No| CFGCheck
    ASMExec --> CFGCheck{"Backend has_cfg?"}
    CFGCheck -->|Yes| CFGExec["_read_ir_artifact get_cfg"]
    CFGCheck -->|No| PCodeCheck
    CFGExec --> PCodeCheck{"Backend has_pcode?"}
    PCodeCheck -->|Yes| PCodeExec["_read_ir_artifact get_pcode"]
    PCodeCheck -->|No| FinalEval
    PCodeExec --> FinalEval["Evaluate Findings -> ObjectiveVerdict"]
```
*Figure 1: Verification pipeline bridging natural language concepts (candidate code, binary evidence) to code entities (`verify_candidate`, `REBackend`, `ObjectiveVerdict`).*

Sources: `[src/re_agent/verification/objective.py:13-145]()`

---

## Structural Checks and Metrics
`verify_candidate()` runs multiple independent verification vectors depending on backend capabilities:

1. **Constant Return Verification:** Extracts function bodies using `_extract_body()` (`[src/re_agent/verification/objective.py:148-154]()`), strips comments (`[src/re_agent/verification/objective.py:28]()`), and matches constant return patterns. Discrepancies between expected and actual return integers generate a finding `[src/re_agent/verification/objective.py:54-55]()`.
2. **Call Count and Control Flow Tolerance:** Counts calls and control flow constructs in the candidate body via `count_calls()` and `count_control_flow()` (`[src/re_agent/verification/objective.py:29-30]()`). It compares these metrics against decompiler and disassembly metrics using configurable tolerances (`call_count_tolerance`, `control_flow_tolerance`) (`[src/re_agent/verification/objective.py:17-18]()`, `[src/re_agent/verification/objective.py:59-64]()`).
3. **CFG Topology Inspection:** Reads CFG artifacts via `_read_ir_artifact()` (`[src/re_agent/verification/objective.py:156-163]()`) when `backend.capabilities.has_cfg` is set (`[src/re_agent/verification/objective.py:88]()`). It identifies branching basic blocks and flags candidates that strip out all branching logic despite binary control flow complexity (`[src/re_agent/verification/objective.py:97-108]()`).
4. **P-Code Intermediate Representation Inspection:** When `backend.capabilities.has_pcode` is active (`[src/re_agent/verification/objective.py:110]()`), it reads normalized p-code opcodes (`[src/re_agent/verification/objective.py:111-116]()`). It verifies call instructions (`CALL`, `CALLIND`) against candidate call counts and checks for missing explicit returns when p-code indicates multiple return paths (`[src/re_agent/verification/objective.py:117-127]()`).

```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Space: Logic Verification & Mismatch Detection"] --> EntitySpace["Code Entity Space: verify_candidate() & REBackend"]
    EntitySpace --> DecompileMetrics["DecompileResult metrics: callee count, flow count"]
    EntitySpace --> ASMCheck["AnalysisArtifact: asm call_count"]
    EntitySpace --> CFGCheck["AnalysisArtifact: cfg branching_blocks"]
    EntitySpace --> PCodeCheck["AnalysisArtifact: pcode opcodes (CALL, RETURN)"]
    DecompileMetrics --> VerdictLogic["ObjectiveVerdict aggregation PASS/FAIL/UNKNOWN"]
    ASMCheck --> VerdictLogic
    CFGCheck --> VerdictLogic
    PCodeCheck --> VerdictLogic
```
*Figure 2: Mapping abstract validation requirements to concrete code entities in `src/re_agent/verification/objective.py` and `src/re_agent/core/models.py`.*

Sources: `[src/re_agent/verification/objective.py:28-128]`, `[src/re_agent/core/models.py:1-9]()`

---

## Verdict Generation and Tolerances
The verifier returns an `ObjectiveVerdict` dataclass (`[src/re_agent/core/models.py]()`) indicating the status of the candidate code.

| Verdict State | Condition | Trigger Criteria |
| :--- | :--- | :--- |
| `Verdict.FAIL` | Structural Mismatches Found | `findings` list is non-empty due to exceeded tolerances or mismatched constant returns (`[src/re_agent/verification/objective.py:129-134]()`). Also returned if the candidate code string is empty (`[src/re_agent/verification/objective.py:21-26]()`). |
| `Verdict.PASS` | No Structural Mismatches | `checks_run > 0` and `findings` is empty (`[src/re_agent/verification/objective.py:141-145]()`). |
| `Verdict.UNKNOWN` | Insufficient Data / Errors | `checks_run == 0` (no structural data available or backend errors occurred) (`[src/re_agent/verification/objective.py:35-42]`, `[src/re_agent/verification/objective.py:135-140]()`). |

Sources: `[src/re_agent/verification/objective.py:13-145]`, `[tests/test_verification/test_objective.py:34-41]()`

---

# Page: Candidate Overlays and Validation Gates

# Candidate Overlays and Validation Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/verification/candidate.py](src/re_agent/verification/candidate.py)
- [src/re_agent/verification/differential.py](src/re_agent/verification/differential.py)
- [tests/test_verification/test_candidate.py](tests/test_verification/test_candidate.py)
- [tests/test_verification/test_portable_commands.py](tests/test_verification/test_portable_commands.py)

</details>



## Purpose and Scope

This page details the implementation of candidate code verification in ReAgent through source overlays and configurable validation gates. ReAgent tests candidate code generated by LLM reverser agents by either substituting the candidate function body into a localized file copy or writing an isolated source file, then running build, test, runtime, and differential verification commands. 

The core logic resides in `src/re_agent/verification/candidate.py` [src/re_agent/verification/candidate.py:1-164]() and `src/re_agent/verification/differential.py` [src/re_agent/verification/differential.py:1-69]().

Sources: `src/re_agent/verification/candidate.py`, `src/re_agent/verification/differential.py`

---

## Extracting Candidate Bodies

Before applying a candidate to a project or standalone file, ReAgent isolates the inner C++ function body from generated text using `extract_candidate_body`. The function inspects the raw code string, ensuring it lacks forbidden top-level wrappers (such as `namespace`, `class`, or `struct`) and identifies matching braces via `SourceIndexer._find_matching_brace`.

```python
def extract_candidate_body(code: str) -> str:
    ...
```

If the code string begins with a namespace or class modifier, or lacks well-formed matching curly braces, a `ValueError` is raised.

```mermaid
graph TD
    A["RawLLMCode"] --> B["extract_candidate_body"]
    B --> C{StartsWithNamespaceOrClass}
    C -->|Yes| D[RaiseValueError]
    C -->|No| E[FindOpenBrace]
    E --> F{BraceFound}
    F -->|No| G[RaiseValueError]
    F -->|Yes| H["SourceIndexer._find_matching_brace"]
    H --> I{ValidCloseBrace}
    I -->|No| J[RaiseValueError]
    I -->|Yes| K[ExtractedFunctionBody]

    sub5["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/re_agent/verification/candidate.py:18-30`, `src/re_agent/parity/source_indexer.py`

---

## Overlay Creation and Project Copies

Candidate overlays are managed by `create_candidate_overlay`. Depending on configuration, this function either creates a file in the reports directory or sets up an isolated temporary copy of the target project tree.

```mermaid
graph TD
    A["FunctionTarget"] --> B["create_candidate_overlay"]
    B --> C{copy_project}
    C -->|True| D[TempfileMkdirAndCopyTree]
    D --> E["_remap_links"]
    C -->|False| F["report_dir / candidates / address"]
    F --> G[WriteSchemaMarker]
    E --> G
    G --> H{SourceMatchNone}
    H -->|True| I[WriteStandaloneCppFile]
    H -->|False| J[ReadOriginalSourceFile]
    J --> K[ExtractCandidateBody]
    K --> L[SpliceOriginalBodyWithCandidate]
    L --> M[ReturnCandidateFilePath]

    sub5["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
```

When `copy_project=True`, `create_candidate_overlay` copies `project_root` into a temporary directory while ignoring volatile paths (`.git`, `.venv`, `build`, `reports`, `__pycache__`, `*.pyc`) [src/re_agent/verification/candidate.py:46-56](). If an exception occurs during isolation, the temporary tree is automatically scrubbed [src/re_agent/verification/candidate.py:90-93]().

Sources: `src/re_agent/verification/candidate.py:33-94`

---

## Build, Test, and Runtime Gates

The `validate_candidate` function executes configured verification commands against the candidate file [src/re_agent/verification/candidate.py:96-157]() and returns a `ValidationVerdict`. 

Commands are classified into three distinct validation stages:
1. `build_commands`: Compiles the candidate or project.
2. `test_commands`: Executes test suites against the build artifact.
3. `runtime_commands`: Performs runtime sanity checks or profiling.

### Environment Variable Injection

During command execution, ReAgent populates the child process environment with context variables:
* `RE_AGENT_CANDIDATE_FILE`: Absolute path to the candidate source or modified file [src/re_agent/verification/candidate.py:148]().
* `RE_AGENT_OVERLAY_ROOT`: Absolute path to the overlay directory [src/re_agent/verification/candidate.py:149]().
* `RE_AGENT_SOURCE_FILE`: Original source file path if applicable [src/re_agent/verification/candidate.py:150]().

Sources: `src/re_agent/verification/candidate.py:96-157`

---

## Portable vs. Shell Commands

Validation commands can be defined either as raw shell strings or as portable argument arrays (lists of strings).

* **Portable Commands (`list[str]`)**: Executed directly via process runners without shell interpretation [src/re_agent/verification/candidate.py:156-158](). They prevent shell injection vulnerabilities and handle special characters in paths robustly.
* **Shell Commands (`str`)**: Executed via `/bin/sh -lc` [src/re_agent/verification/candidate.py:156](). Because they invoke a POSIX shell, they are subject to strict trust requirements.

Sources: `src/re_agent/verification/candidate.py:155-160`, `tests/test_verification/test_portable_commands.py:1-74`

---

## Trust Model

To prevent accidental acceptance of malicious or vacuously passing shell commands (e.g. `true # {candidate_file}`), ReAgent enforces safety checks:

1. **Explicit Consumption**: Non-isolated validation commands must explicitly reference tokens like `{candidate_file}`, `{overlay_root}`, `RE_AGENT_CANDIDATE_FILE`, or `RE_AGENT_OVERLAY_ROOT` [src/re_agent/verification/candidate.py:135-143]().
2. **Command Trust Flag**: Shell strings require `trust_configured_commands=True` in the `ValidationConfig`. If an untrusted shell script passes without consuming the candidate properly, the verification gate yields `Verdict.UNKNOWN` rather than `Verdict.PASS` [src/tests/test_verification/test_candidate.py:107-120]().

Sources: `src/re_agent/verification/candidate.py:134-144`, `tests/test_verification/test_candidate.py:71-120`

---

## Differential Harness

For semantic validation of candidate behavior against a known reference implementation, ReAgent provides `compare_commands` in `src/re_agent/verification/differential.py` [src/re_agent/verification/differential.py:26-69]().

```python
@dataclass
class DifferentialResult:
    passed: bool
    cases_run: int = 0
    findings: list[str] = field(default_factory=list)
```

The differential harness operates under the following data flow:
1. Consumes structured JSON test cases from an input list.
2. Feeds each test case via standard input (`stdin`) to both the reference harness and the candidate harness.
3. Captures standard output (`stdout`) as JSON values.
4. Performs canonical JSON comparison (sorting keys and preserving type precision) to verify observable behavioral parity [src/re_agent/verification/differential.py:53-68]().

Sources: `src/re_agent/verification/differential.py:1-70`

---

# Page: Parity Engine

# Parity Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/parity/cache.py](src/re_agent/parity/cache.py)
- [src/re_agent/parity/clang_index.py](src/re_agent/parity/clang_index.py)
- [src/re_agent/parity/engine.py](src/re_agent/parity/engine.py)
- [src/re_agent/parity/rules.py](src/re_agent/parity/rules.py)
- [src/re_agent/parity/scoring.py](src/re_agent/parity/scoring.py)
- [src/re_agent/parity/signals.py](src/re_agent/parity/signals.py)
- [src/re_agent/parity/source_indexer.py](src/re_agent/parity/source_indexer.py)
- [tests/test_parity/test_source_indexer.py](tests/test_parity/test_source_indexer.py)

</details>



The Parity Engine evaluates semantic and structural alignment between reversed candidate source code and compiled binary evidence (such as Ghidra decompilations, assembler blocks, and compilation databases). Its purpose is to compute heuristic signals, enforce semantic rules, score discrepancies, and supply precise source body ranges using both token scanning and Clang-based AST definitions.

## Scope & Core Concepts

The parity subsystem performs the following roles:
- **Heuristic Signals (`src/re_agent/parity/signals.py`):** Runs checks comparing source characteristics (body length, call counts, stub markers, floating-point sensitivity, NaN logic) against binary evidence.
- **Semantic Rules & Manual Overrides (`src/re_agent/parity/rules.py`):** Processes JSON-based semantic rules and markdown-based manual check approvals.
- **Source Indexing & Clang AST Mapping (`src/re_agent/parity/source_indexer.py`, `src/re_agent/parity/clang_index.py`):** Locates C++ function bodies using class/function token scans, hook macros, and compilation database (JSON compilation DB) AST dumping via `clang++`.
- **Caching (`src/re_agent/parity/cache.py`):** File-based disk caching for Ghidra decompile, ASM, and reference data keyed by normalized addresses.
- **Scoring (`src/re_agent/parity/scoring.py`):** Aggregates discrete findings into `GREEN`, `YELLOW`, or `RED` parity statuses.

---

## Architecture and Data Flow

The parity verification workflow ingests hook definitions, queries the binary backend (or cache), indexes local C++ source files, applies heuristic signals and rules, and aggregates a verdict.

```mermaid
graph TD
    A["HookEntry List\nsrc/re_agent/core/models.py"] --> B["run_parity()\nsrc/re_agent/parity/engine.py"]
    C["SourceIndexer\nsrc/re_agent/parity/source_indexer.py"] --> B
    D["ClangIndex / Compilation DB\nsrc/re_agent/parity/clang_index.py"] --> C
    E["ParityCache\nsrc/re_agent/parity/cache.py"] --> B
    F["REBackend / Ghidra\nsrc/re_agent/backend/protocol.py"] --> B
    B --> G["score_single()\nsrc/re_agent/parity/engine.py"]
    G --> H["ALL_SIGNALS\nsrc/re_agent/parity/signals.py"]
    G --> I["apply_semantic_rules()\nsrc/re_agent/parity/rules.py"]
    H --> J["score()\nsrc/re_agent/parity/scoring.py"]
    I --> J
    J --> K["ParityStatus & Findings\nsrc/re_agent/core/models.py"]
```
*Sources: `src/re_agent/parity/engine.py`, `src/re_agent/parity/signals.py`, `src/re_agent/parity/rules.py`, `src/re_agent/parity/source_indexer.py`, `src/re_agent/parity/clang_index.py`, `src/re_agent/parity/cache.py`*

---

## Natural Language Space to Code Entity Space

The following diagram maps high-level parity operations and configurations to their concrete implementation classes and modules within `re_agent.parity`.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NL1["Heuristic Signals & Mismatch Checks"]
    NL2["Source Body & Hook Indexing"]
    NL3["Compilation Database AST Parsing"]
    NL4["Manual Approvals & Semantic Rules"]
    NL5["Address-based Caching"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE1["src/re_agent/parity/signals.py\n(ALL_SIGNALS, check_stub_markers)"]
    CE2["src/re_agent/parity/source_indexer.py\n(SourceIndexer)"]
    CE3["src/re_agent/parity/clang_index.py\n(definitions)"]
    CE4["src/re_agent/parity/rules.py\n(read_semantic_rules, apply_semantic_rules)"]
    CE5["src/re_agent/parity/cache.py\n(ParityCache)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
```
*Sources: `src/re_agent/parity/signals.py`, `src/re_agent/parity/source_indexer.py`, `src/re_agent/parity/clang_index.py`, `src/re_agent/parity/rules.py`, `src/re_agent/parity/cache.py`*

---

## Heuristic Signals

Individual heuristic functions inspect the `SourceMatch` and `GhidraData` objects, returning a `Finding` with a severity level (`red`, `yellow`, or `info`) or `None` if no issue is detected.

| Signal Function | Severity | Condition / Trigger |
| :--- | :--- | :--- |
| `check_missing_source` [src/re_agent/parity/signals.py:11-15]() | `red` | Target function source body cannot be found in the index. |
| `check_stub_markers` [src/re_agent/parity/signals.py:17-24]() | `red` | Source body contains configured stub markers (e.g., `NOTSA_UNREACHABLE`). |
| `check_trivial_stub` [src/re_agent/parity/signals.py:27-37]() | `red` | Short source body (<= 14 lines) with plugin calls and no control flow. |
| `check_large_asm_tiny_source` [src/re_agent/parity/signals.py:40-50]() | `red` | ASM instruction count >= 80, but source body <= 12 lines. |
| `check_plugin_call_heavy` [src/re_agent/parity/signals.py:53-70]() | `yellow` | High ratio of `plugin::Call*` relative to non-plugin calls. |
| `check_short_body` [src/re_agent/parity/signals.py:73-78]() | `yellow` | Source body lines < 6. |
| `check_low_call_count` [src/re_agent/parity/signals.py:81-94]() | `yellow` | Ghidra callees >= 6, but source call count <= 1. |
| `check_fp_sensitivity` [src/re_agent/parity/signals.py:97-110]() | `yellow` | ASM contains floating-point instructions, but source has no math tokens. |
| `check_call_count_mismatch` [src/re_agent/parity/signals.py:113-131]() | `yellow` | Absolute difference between ASM call count and source call count exceeds `call_count_warn_diff` [src/re_agent/parity/signals.py:117](). |
| `check_nan_logic` [src/re_agent/parity/signals.py:134-146]() | `yellow` | Ghidra decompile contains `NAN`, but source lacks `isnan` or `NAN(` checks. |
| `check_inline_wrapper` [src/re_agent/parity/signals.py:149-152]() | `info` | Source is an inline forwarding wrapper to an internal implementation. |

*Sources: `src/re_agent/parity/signals.py`*

---

## Semantic Rules and Manual Overrides

### Semantic Rules (`src/re_agent/parity/rules.py`)
Semantic rules are defined in JSON files and loaded via `read_semantic_rules()` [src/re_agent/parity/rules.py:29-67](). Each rule specifies conditions on target addresses, symbols, and required/forbidden source substrings (`source_all_of`, `source_any_of`, `source_none_of`). 
If a rule matches an entry, `apply_semantic_rules()` [src/re_agent/parity/rules.py:85-103]() generates findings with the rule's specified severity (`red`, `yellow`, or `info`).

### Manual Check Overrides (`src/re_agent/parity/rules.py`)
Manual check approvals are parsed from markdown files via `read_manual_checks()` [src/re_agent/parity/rules.py:15-26](). Lines matching checkboxes (`- [x] 0x...`) bypass heuristic signals and automatically register a `GREEN` verdict with an informational note [src/re_agent/parity/engine.py:183-190]().

*Sources: `src/re_agent/parity/rules.py`, `src/re_agent/parity/engine.py`*

---

## Source Indexing & Clang AST Body Ranges

### SourceIndexer (`src/re_agent/parity/source_indexer.py`)
The `SourceIndexer` class scans source directories for C++ files matching project extensions [src/re_agent/parity/source_indexer.py:32-47](). It uses:
1. **Token Scanning:** Regular expressions (`FUNC_TOKEN_RE`) to locate `Class::Function(` definitions [src/re_agent/parity/source_indexer.py:19-78]().
2. **Hook Macro Scanners:** Project-specific hook installation macros (e.g., `RH_ScopedInstall(Func, 0xAddr)`) to map raw binary addresses directly to source function names [src/re_agent/parity/source_indexer.py:80-94]().
3. **Brace Matching:** Helper methods `_find_matching_brace()` [src/re_agent/parity/source_indexer.py:97-150]() and `_find_matching_paren()` [src/re_agent/parity/source_indexer.py:153-174]() to precisely isolate function body blocks.

### Clang Indexer (`src/re_agent/parity/clang_index.py`)
When a compilation database (`compile_commands.json`) is configured, `definitions()` [src/re_agent/parity/clang_index.py:12-99]() runs `clang++` with `-fsyntax-only -Xclang -ast-dump=json` using translation-unit specific compilation flags [src/re_agent/parity/clang_index.py:43-50](). It walks the AST JSON tree to extract precise declaration, body-start, and body-end byte and character offsets for methods and functions, avoiding regex heuristics [src/re_agent/parity/clang_index.py:56-99]().

```mermaid
graph TD
    A["compile_commands.json"] --> B["definitions()\nsrc/re_agent/parity/clang_index.py"]
    B --> C["Subprocess: clang++ -ast-dump=json"]
    C --> D["AST JSON Parsing"]
    D --> E["AST Node Walk (FunctionDecl / CXXMethodDecl)"]
    E --> F["CompoundStmt Body Range Extraction"]
    F --> G["SourceMatch Objects\nsrc/re_agent/core/models.py"]
```
*Sources: `src/re_agent/parity/clang_index.py`, `src/re_agent/parity/source_indexer.py`*

---

## Caching

`ParityCache` (`src/re_agent/parity/cache.py`) provides file-based disk caching for analysis assets [src/re_agent/parity/cache.py:9-36](). Keys are normalized using `normalize_address()` [src/re_agent/parity/cache.py:16-18](), storing cached decompile text, assembly listings, and reference data under a designated cache directory (`{prefix}-{normalized_address}.txt`) [src/re_agent/parity/cache.py:16-29]().

*Sources: `src/re_agent/parity/cache.py`, `src/re_agent/utils/address.py`*

---

# Page: Backends and Reporting

# Backends and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/backend/__init__.py](src/re_agent/backend/__init__.py)
- [src/re_agent/reports/__init__.py](src/re_agent/reports/__init__.py)

</details>



## Purpose and Scope

The Backends and Reporting subsystem serves as the system boundary for ReAgent. It handles two critical directions of data flow:
1. **Inbound Binary Evidence**: Interfacing with reverse engineering tooling (such as Ghidra) to ingest binary metadata, decompiler output, assembly, control flow graphs, and P-code via `REBackend` [src/re_agent/backend/__init__.py:1-3]().
2. **Outbound Reporting & Artifacts**: Formatting and serializing analysis results, coverage tracking, status reports, and evidence packets into the `.re-agent/` layout for downstream consumption or human review.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Backend Abstraction](#6.1)
- [Reports, Coverage and Evidence Export](#6.2)

---

## Architectural Overview

The backend and reporting boundary coordinates how raw binaries are translated into queryable domain models, and conversely, how internal verdicts and validation artifacts are materialized into structured files on disk.

```mermaid
graph TD
    sub-title ["Backends and Reporting Flow"]
    Binary[""Binary File""] -->|Inbound Evidence| Backend[""REBackend (src/re_agent/backend/__init__.py)""]
    Backend -->|P-Code/Decomp/ASM| ReAgentCore[""ReAgent Core Analysis Engine""]
    ReAgentCore -->|Results & Verdicts| Reports[""Reports Engine (src/re_agent/reports/__init__.py)""]
    Reports -->|Artifacts & TSV| ArtifactsDir[""".re-agent/ Artifact Layout""]
```
*Sources: [src/re_agent/backend/__init__.py:1-3](), [src/re_agent/reports/__init__.py:1-1]()*

---

## 6.1 Backend Abstraction

The inbound ingestion layer relies on the `REBackend` protocol and its associated capability flags (`BackendCapabilities`) [src/re_agent/backend/__init__.py:1-3](). This abstraction decouples the core reversal loop from specific disassembler implementations.

- **Protocols & Capabilities**: Defines what features a backend supports (e.g., decompiler access, P-code generation, symbol table extraction).
- **Registry & Factory**: Dynamically instantiates the appropriate backend based on configuration or environment.
- **Exports**: Supports `ghidra-bridge` and `ghidra-json` export formats for offline processing.
- **Stub Backends**: Provides mock implementations used in unit and regression tests.

For details, see [Backend Abstraction](#6.1).

*Sources: [src/re_agent/backend/__init__.py:1-3]()*

---

## 6.2 Reports, Coverage and Evidence Export

The reporting subsystem aggregates session outcomes, tracks progress across target manifests, and serializes evidence for auditing.

- **Artifact Layout**: Organizes output under the `reports/re-agent` directory structure.
- **Progress Tracking & Reconciliation**: Reconciles target coverage against known binary functions and knowledge graphs.
- **Status Formatting & Evidence Packets**: Generates structured reports and TSV evidence bundles for export.

For details, see [Reports, Coverage and Evidence Export](#6.2).

*Sources: [src/re_agent/reports/__init__.py:1-1]()*

---

# Page: Backend Abstraction

# Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [src/re_agent/backend/exports.py](src/re_agent/backend/exports.py)
- [src/re_agent/backend/ghidra_bridge.py](src/re_agent/backend/ghidra_bridge.py)
- [src/re_agent/backend/protocol.py](src/re_agent/backend/protocol.py)
- [src/re_agent/backend/registry.py](src/re_agent/backend/registry.py)
- [src/re_agent/backend/stub.py](src/re_agent/backend/stub.py)
- [src/re_agent/core/knowledge_graph.py](src/re_agent/core/knowledge_graph.py)
- [tests/fixtures/sample_config.yaml](tests/fixtures/sample_config.yaml)
- [tests/test_backend/test_ghidra_bridge.py](tests/test_backend/test_ghidra_bridge.py)

</details>



The backend abstraction layer provides a uniform protocol (`REBackend`) and capability negotiation mechanism (`BackendCapabilities`) that decouples ReAgent's core analysis loops and agents from specific reverse-engineering tools [src/re_agent/backend/protocol.py:19-52](). It supports live CLI integration via Ghidra (`GhidraBridgeBackend`) [src/re_agent/backend/ghidra_bridge.py:22-35](), typed local JSON schema exports (`GhidraExportsBackend`) [src/re_agent/backend/exports.py:26-31](), and an in-memory stub backend (`StubBackend`) for isolated unit testing [src/re_agent/backend/stub.py:25-30]().

---

## 1. Protocol Definition and Capabilities (`REBackend` & `BackendCapabilities`)

The core contract is defined in `src/re_agent/backend/protocol.py`. It separates basic reverse-engineering primitives (`REBackend`) from optional richer evidence endpoints (`EvidenceBackend`).

- **`BackendCapabilities`**: A dataclass that explicitly declares which operations (such as decompilation, disassembly, cross-references, structures, enums, P-code, and control flow graphs) are supported by the active backend [src/re_agent/backend/protocol.py:19-38](). Agents inspect these flags before issuing calls to avoid unsupported operations [src/re_agent/backend/protocol.py:19-24]().
- **`REBackend`**: A `@runtime_checkable` protocol defining methods like `decompile(target)`, `xrefs_to(target)`, `xrefs_from(target)`, `get_struct(name)`, `get_enum(name)`, `get_asm(target)`, `search(pattern)`, `unimplemented()`, and `remaining()` [src/re_agent/backend/protocol.py:40-104]().
- **`EvidenceBackend`**: An optional protocol for advanced analysis features including `get_context(target)`, `get_vtable(target)`, `get_global(target)`, `search_strings(pattern)`, `get_pcode(target)`, and `get_cfg(target)` [src/re_agent/backend/protocol.py:106-114]().

```mermaid
graph TD
            Config["BackendConfig(type)"] --> CB["create_backend(config)"]
            CB -->|"ghidra-bridge / ghidra"| GBB["GhidraBridgeBackend"]
            CB -->|"ghidra-json"| GEB["GhidraExportsBackend"]
            CB -->|"stub"| SB["StubBackend"]
            GBB --> REB["REBackend Protocol"]
            GEB --> REB
            SB --> REB
```

Sources: [src/re_agent/backend/protocol.py:1-114](), [src/re_agent/backend/registry.py:9-41]()

---

## 2. Backend Registry and Factory (`create_backend`)

The factory function `create_backend(config)` parses configuration settings and instantiates the appropriate backend implementation [src/re_agent/backend/registry.py:9-18]().

Supported backend types matched by `config.type`:
1. `ghidra-bridge` or `ghidra`: Instantiates `GhidraBridgeBackend` using `config.cli_path` and `config.timeout_s` [src/re_agent/backend/registry.py:21-27]().
2. `ghidra-json`: Instantiates `GhidraExportsBackend` using `config.export_dir` and optional `config.address_map` [src/re_agent/backend/registry.py:29-34]().
3. `stub`: Instantiates `StubBackend` for zero-dependency testing [src/re_agent/backend/registry.py:36-39]().

```mermaid
graph TD
            Start["create_backend(config)"] --> Read["config.type.lower()"]
            Read -->|"ghidra-bridge"| InitBridge["GhidraBridgeBackend(cli_path, timeout_s)"]
            Read -->|"ghidra-json"| InitJSON["GhidraExportsBackend(export_dir, address_map)"]
            Read -->|"stub"| InitStub["StubBackend()"]
            InitBridge --> Return["Return REBackend"]
            InitJSON --> Return
            InitStub --> Return
```

Sources: [src/re_agent/backend/registry.py:1-41]()

---

## 3. Ghidra Bridge CLI Backend (`GhidraBridgeBackend`)

`GhidraBridgeBackend` shells out to an external CLI binary (defaulting to `ghidra-bridge`) to query binary metadata [src/re_agent/backend/ghidra_bridge.py:22-36]().

### Key Mechanisms
- **Command Caching**: Responses from CLI executions are cached in `self._response_cache` keyed by argument tuples to prevent redundant subprocess invocations [src/re_agent/backend/ghidra_bridge.py:38-55]().
- **Capability Probing**: When `self.capabilities` is first accessed, `_probe_capabilities()` executes tests for subcommands (`asm`, `source-struct`, `xrefs-from`, `search`, `source-enum`, `context`, `vtable`, `global`, `strings`, `pcode`, `cfg`) [src/re_agent/backend/ghidra_bridge.py:70-142]().
- **Robust Subcommand Checking**: `_subcmd_exists(subcmd)` checks whether a subcommand is recognized by inspecting both exit codes and stderr patterns (`_UNKNOWN_CMD_PATTERNS`) to distinguish missing commands from invalid arguments [src/re_agent/backend/ghidra_bridge.py:79-116]().

```mermaid
graph TD
            Init["GhidraBridgeBackend.__init__"] --> Cap["capabilities property"]
            Cap --> Probe["_probe_capabilities()"]
            Probe --> SubCheck["_subcmd_exists(subcmd)"]
            SubCheck --> Run["run_cmd_split()"]
            Call["decompile(target)"] --> RunCLI["_run('decompile', target)"]
            RunCLI --> Cache["_response_cache"]
```

Sources: [src/re_agent/backend/ghidra_bridge.py:22-143]()

---

## 4. Local Ghidra JSON Exports Backend (`GhidraExportsBackend`)

`GhidraExportsBackend` inherits from `StubBackend` and implements schema version 1 parsing for pre-exported Ghidra analysis directories [src/re_agent/backend/exports.py:26-31]().

### Implementation Details
- **Export Directory Validation**: Verifies that `export_dir` exists as a directory and loads `_index.json` and an optional address map [src/re_agent/backend/exports.py:33-39]().
- **Typed Function Parsing**: `_function(target)` normalizes the target address, loads `{address}.json`, and validates schema version 1 compliance [src/re_agent/backend/exports.py:60-67]().
- **Artifact Exposure**: Implements `decompile()`, `xrefs_from()`, `xrefs_to()`, `get_struct()`, `get_context()`, `get_pcode()`, `get_cfg()`, and `get_asm()` by extracting structured JSON fields [src/re_agent/backend/exports.py:74-171]().

Sources: [src/re_agent/backend/exports.py:1-171]()

---

## 5. Stub Backend (`StubBackend`)

`StubBackend` provides in-memory fallback behavior returning predefined canned data (`_CANNED_DECOMPILE`) for testing prompt construction, agent loops, and orchestrators without requiring a Ghidra installation [src/re_agent/backend/stub.py:15-30]().

- **Configurable Remaining Stubs**: Accepts an optional list of `FunctionEntry` items during initialization to satisfy `remaining()` and `unimplemented()` queries [src/re_agent/backend/stub.py:32-45]().
- **Protocol Conformance**: Fully implements `REBackend` and `EvidenceBackend`, returning `None` or empty lists for unpopulated metadata fields [src/re_agent/backend/stub.py:47-104]().

Sources: [src/re_agent/backend/stub.py:1-104]()

---

# Page: Reports, Coverage and Evidence Export

# Reports, Coverage and Evidence Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/cmd_evidence.py](src/re_agent/cli/cmd_evidence.py)
- [src/re_agent/cli/cmd_status.py](src/re_agent/cli/cmd_status.py)
- [src/re_agent/reports/coverage.py](src/re_agent/reports/coverage.py)
- [src/re_agent/reports/evidence.py](src/re_agent/reports/evidence.py)
- [src/re_agent/reports/formatter.py](src/re_agent/reports/formatter.py)
- [src/re_agent/reports/tracker.py](src/re_agent/reports/tracker.py)
- [tests/test_cli/test_coverage.py](tests/test_cli/test_coverage.py)
- [tests/test_cli/test_evidence.py](tests/test_cli/test_evidence.py)

</details>



## Purpose and Scope
This page details the reporting, progress tracking, coverage reconciliation, status formatting, and offline evidence export subsystems in ReAgent. These components consume session states, execution results, and target manifests (`TargetPlan`) to produce human-readable terminal displays, JSON payloads, Markdown tables, reconciled coverage reports, and structured TSV/JSON evidence bundles (`[src/re_agent/reports/formatter.py:1-105]`, `[src/re_agent/reports/coverage.py:1-59]`, `[src/re_agent/reports/evidence.py:1-67]`).

---

## 1. Output Formatting and Result Serialization
Result formatting handles the transformation of individual `ReversalResult` objects and batches into terminal strings, JSON documents, or Markdown tables (`[src/re_agent/reports/formatter.py:11-72]`).

- `format_result(result: ReversalResult, include_code: bool = True) -> str`: Renders a target's terminal status (`PASS`/`FAIL`), round counts, checker verdicts, objective verifications, validation checks, parity findings, and source code blocks (`[src/re_agent/reports/formatter.py:11-52]`).
- `results_to_json(results: list[ReversalResult]) -> str`: Serializes a list of reversal outcomes into a structured JSON payload via `_result_to_dict` (`[src/re_agent/reports/formatter.py:55-58]`, `[src/re_agent/reports/formatter.py:75-104]`).
- `results_to_markdown(results: list[ReversalResult]) -> str`: Generates a summary Markdown table containing address, qualified function name, success status, rounds used, and parity status (`[src/re_agent/reports/formatter.py:61-72]`).

Sources: `[src/re_agent/reports/formatter.py:1-104]()`

---

## 2. Progress Tracking and Status Commands
Progress tracking aggregates session outcomes to provide execution summaries across entire projects or specific classes (`[src/re_agent/reports/tracker.py:7-50]`, `[src/re_agent/cli/cmd_status.py:13-61]`).

- `ProgressTracker`: Wraps a `Session` instance to compute summary metrics (total functions, passed, failed, classes touched) and generate function address tables (`[src/re_agent/reports/tracker.py:7-50]`).
- `cmd_status(args: argparse.Namespace) -> int`: Dispatches status requests (`[src/re_agent/cli/cmd_status.py:13-61]`). When invoked with `--manifest`, it delegates to `manifest_coverage` to reconcile expected vs. recorded work without modifying session state (`[src/re_agent/cli/cmd_status.py:16-26]`, `[tests/test_cli/test_coverage.py:13-31]`). Otherwise, it formats output as JSON, Markdown, or default human-readable text (`[src/re_agent/cli/cmd_status.py:29-60]`).

Sources: `[src/re_agent/reports/tracker.py:1-51]`, `[src/re_agent/cli/cmd_status.py:1-62]`, `[tests/test_cli/test_coverage.py:13-62]()`

---

## 3. Coverage Reconciliation and Stale Analysis
Coverage reconciliation compares a bounded inventory of targets against historical session outcomes (`[src/re_agent/reports/coverage.py:1-59]`).

```mermaid
graph TD
    subgraph "Natural Language Space: Coverage Reconciliation"
      A["Target Manifest File"] --> B["TargetPlan Object"]
      C["Session State Storage"] --> D["Session Records Lookup"]
      B --> E["manifest_coverage Function"]
      D --> E
      F["Project Identity Fingerprint"] --> E
      E --> G["Status Classification"]
      G --> H["Coverage Report Dict"]
    end
    subgraph "Code Entity Space"
      A --> B["TargetPlan.load(Path)"]
      C --> D["Session.get_all_functions()"]
      B --> E["manifest_coverage(TargetPlan, Session, str)"]
      D --> E
      F --> E
      E --> G["Status: unattempted / attempted / accepted / failed / stale"]
      G --> H["format_coverage(report, markdown)"]
    end
```
Sources: `[src/re_agent/reports/coverage.py:1-59]`, `[tests/test_cli/test_coverage.py:13-31]()`

- `manifest_coverage(plan: TargetPlan, session: Session, current_identity: str) -> dict[str, Any]`: Computes totals across statuses (`unattempted`, `attempted`, `accepted`, `failed`, `stale`) (`[src/re_agent/reports/coverage.py:12-34]`). A target is marked `"stale"` if session or manifest identities diverge from `current_identity` (`[src/re_agent/reports/coverage.py:16,22-23]`).
- `format_coverage(report: dict[str, Any], markdown: bool = False) -> str`: Formats coverage dictionary data into plain text or Markdown tables with validation check breakdowns (`[src/re_agent/reports/coverage.py:44-58]`).

Sources: `[src/re_agent/reports/coverage.py:1-59]`, `[tests/test_cli/test_coverage.py:13-62]()`

---

## 4. Evidence Packets and TSV Export
The evidence export subsystem snapshots manifest metadata and stored function evidence into portable directory structures (`[src/re_agent/reports/evidence.py:1-67]`, `[src/re_agent/cli/cmd_evidence.py:1-15]`).

```mermaid
graph TD
    subgraph "Natural Language Space: Evidence Exporter"
      I["Target Plan and Manifest"] --> J["Directory Validation Check"]
      J --> K["Manifest JSON Export"]
      K --> L["Per-Function JSON Packets"]
      L --> M["Flat Tab-Separated Values"]
      M --> N["Markdown Index Generation"]
    end
    subgraph "Code Entity Space"
      I --> J["export_evidence(TargetPlan, Path)"]
      J --> K["TargetPlan.save(Path)"]
      K --> L["Path('functions/{address}.json')"]
      L --> M["_write_rows(Path, rows) using _tsv(value)"]
      M --> N["Path('INDEX.md').write_text()"]
    end
```
Sources: `[src/re_agent/reports/evidence.py:1-67]`, `[src/re_agent/cli/cmd_evidence.py:1-15]()`

- `export_evidence(plan: TargetPlan, output: Path) -> None`: Requires the destination directory to be non-existent or empty to prevent unintended file overwrites (`[src/re_agent/reports/evidence.py:20-23]`). It saves the master manifest, individual function JSON packets in `functions/`, and flattened TSV tables (`functions.tsv`, `calls.tsv`, `references.tsv`, `gaps.tsv`) (`[src/re_agent/reports/evidence.py:24-67]`).
- `_tsv(value: object) -> str`: Escapes backslashes, tabs, carriage returns, and newlines to maintain valid TSV formatting (`[src/re_agent/reports/evidence.py:12-13]`).
- `cmd_evidence(args: argparse.Namespace) -> int`: CLI command dispatcher loading a manifest via `TargetPlan.load` and invoking `export_evidence` without requiring active LLM provider or backend connection instances (`[src/re_agent/cli/cmd_evidence.py:11-15]`, `[tests/test_cli/test_evidence.py:33-40]`).

Sources: `[src/re_agent/reports/evidence.py:1-67]`, `[src/re_agent/cli/cmd_evidence.py:1-15]`, `[tests/test_cli/test_evidence.py:14-39]()`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The testing suite for ReAgent ensures the correctness of binary analysis integration, agent orchestration loops, candidate overlay safety, and configuration loaders. This is a parent page providing a high-level overview of test organization, shared fixtures, and regression guarantees. 

For granular implementation details, refer to the child pages:
- [Test Layout and Fixtures](#7.1)
- [Regression and Safety Tests](#7.2)

---

## Test Suite Architecture and Organization

ReAgent utilizes `pytest` to coordinate unit, integration, and safety evaluations. The test suite is organized around the core domains of the application, including configuration loading, backend abstraction, candidate overlay compilation, and LLM orchestration. 

Shared test fixtures are centralized in `tests/conftest.py`, providing paths to common static inputs such as configuration templates, source snippets, and hook definitions [tests/conftest.py:1-28]().

```mermaid
graph TD
    A["Test Suite Root"] --> B["tests/conftest.py"]
    B --> C["fixtures_dir fixture"]
    B --> D["sample_config_path fixture"]
    B --> E["sample_source_path fixture"]
    B --> F["sample_hooks_path fixture"]
    
    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
```
*Sources: [tests/conftest.py:1-28]()*

---

## Test Layout and Fixtures

The `tests/` directory houses modular test suites corresponding to internal subsystem boundaries. Shared test assets—such as sample YAML configurations, decompiled source mocks, and CSV hook definitions—are loaded via standard `pytest` fixtures defined in `tests/conftest.py` [tests/conftest.py:1-28](). Furthermore, the suite employs custom test markers (such as `llm` and `ghidra`) to cleanly separate offline unit tests from integration tests requiring external runtime dependencies or local Ghidra installations.

For detailed documentation on directory layout, fixture providers, and custom marker configurations, see [Test Layout and Fixtures](#7.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Test Scope & Organization"]
        N1["Configuration Tests"]
        N2["Backend Integration"]
        N3["Overlay Safety"]
    end
    subgraph CodeEntitySpace["Code Artifacts"]
        C1["tests/conftest.py"]
        C2["tests/fixtures/sample_config.yaml"]
        C3["tests/fixtures/sample_source.cpp"]
        C4["tests/fixtures/sample_hooks.csv"]
    end
    N1 --> C1
    N1 --> C2
    N2 --> C3
    N3 --> C4
    
    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:1px
```
*Sources: [tests/conftest.py:1-28]()*

---

## Regression and Safety Tests

ReAgent enforces strict verification and safety boundaries, particularly when executing candidate overlays, compiling patched binaries, or running diagnostic hooks. Regression suites guard against audit failures, validate evidence gap detection logic, and verify that shell commands adhere to portable execution policies.

For specific coverage regarding regression scripts, safety sandboxing, and overlay invariants, see [Regression and Safety Tests](#7.2).

```mermaid
graph TD
    subgraph ExecutionBoundaries["Safety & Regression Domains"]
        S1["Audit Regressions"]
        S2["Evidence Gap Checks"]
        S3["Portable Commands"]
        S4["Overlay Sandbox"]
    end
    
    style ExecutionBoundaries fill:none,stroke:#333,stroke-width:2px
```
*Sources: [tests/conftest.py:1-28]()*

---

# Page: Test Layout and Fixtures

# Test Layout and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/sample_asm.txt](tests/fixtures/sample_asm.txt)
- [tests/fixtures/sample_decompile.txt](tests/fixtures/sample_decompile.txt)
- [tests/fixtures/sample_hooks.csv](tests/fixtures/sample_hooks.csv)
- [tests/fixtures/sample_source.cpp](tests/fixtures/sample_source.cpp)

</details>



## Purpose and Scope
This page details the testing infrastructure of the ReAgent codebase. It covers the layout of the `tests/` directory, pytest configuration and fixtures defined in `tests/conftest.py`, sample assets (`asm`, `decompile`, `hooks`, `source`, `config`), and custom test markers (`llm`, `ghidra`) used to gate integration tests requiring external runtime dependencies or mock LLM clients.

---

## 1. Test Package Structure & Organization
The `tests/` directory houses unit, integration, and regression suites designed to validate the ReAgent CLI, core domain models, verification pipelines, and backend abstractions.

- **`tests/conftest.py`**: Provides session-wide and module-scoped fixtures [tests/conftest.py:1-28]().
- **`tests/fixtures/`**: Contains static data artifacts representing binary analysis outputs, source stubs, and configuration files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Test Runner Engine"] --> B["Shared Test Fixtures"]
    B --> C["Binary Evidence Artifacts"]
    end

    subgraph "CodeEntitySpace"
    D["pytest"] --> E["tests/conftest.py"]
    E --> F["fixtures_dir()"]
    F --> G["sample_config_path()"]
    F --> H["sample_source_path()"]
    F --> I["sample_hooks_path()"]
    end

    A ==> D
    B ==> E
```
*Sources: [tests/conftest.py:1-28]()*

---

## 2. Conftest Fixtures and Paths
Shared fixtures establish a reliable filesystem root for locating sample artifacts across diverse test suites. The `FIXTURES_DIR` constant points to the local `tests/fixtures` directory relative to `conftest.py`.

Key pytest fixtures provided by `tests/conftest.py`:
- `fixtures_dir`: Returns the `Path` object pointing to `tests/fixtures` [tests/conftest.py:11-13]().
- `sample_config_path`: Resolves to `sample_config.yaml` within the fixtures directory [tests/conftest.py:16-19]().
- `sample_source_path`: Resolves to `sample_source.cpp` for parsing and validation tests [tests/conftest.py:21-24]().
- `sample_hooks_path`: Resolves to `sample_hooks.csv` containing function hook tables [tests/conftest.py:26-28]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    CFG["tests/conftest.py"] --> FD["fixtures_dir() -> Path"]
    FD --> SCP["sample_config_path() -> Path"]
    FD --> SSP["sample_source_path() -> Path"]
    FD --> SHP["sample_hooks_path() -> Path"]
    
    SCP --> SC["tests/fixtures/sample_config.yaml"]
    SSP --> SS["tests/fixtures/sample_source.cpp"]
    SHP --> SH["tests/fixtures/sample_hooks.csv"]
    end
```
*Sources: [tests/conftest.py:1-28]()*

---

## 3. Sample Binary and Source Fixtures
ReAgent tests make heavy use of isolated text fixtures that mimic real-world disassembler outputs, decompiler payloads, and function metadata.

### Assembly and Decompiler Fixtures
- **`sample_asm.txt`**: Simulates x86 assembly disassembly for a target function (`CTrain::ProcessControl` at address `0x006F86A0`) [tests/fixtures/sample_asm.txt:1-25](). It includes prologues, stack allocation, float operations (`FLD`, `FMUL`, `FADD`), and conditional branches (`JNZ`).
- **`sample_decompile.txt`**: Supplies structured decompiler output corresponding to `CTrain::ProcessControl` [tests/fixtures/sample_decompile.txt:1-17](). Used to test the structural verifier and code overlay extraction components.

### Hooks and Source Fixtures
- **`sample_hooks.csv`**: Defines function hook records with columns `class`, `fn_name`, `address`, `reversed`, `locked`, and `is_virtual` [tests/fixtures/sample_hooks.csv:1-5](). It lists functions such as `CTrain::ProcessControl` and `CTrain::FindNumCarriagesPulled`.
- **`sample_source.cpp`**: Provides clean C++ source implementations matching target methods (e.g., `CTrain::ProcessControl`) to verify parity checks and candidate body parsing [tests/fixtures/sample_source.cpp:1-23]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    ASM["tests/fixtures/sample_asm.txt"] --> VAL1["Structural Verifier Tests"]
    DEC["tests/fixtures/sample_decompile.txt"] --> VAL1
    HOOK["tests/fixtures/sample_hooks.csv"] --> VAL2["Knowledge Graph / Hooks Tests"]
    SRC["tests/fixtures/sample_source.cpp"] --> VAL3["Parity & Overlay Tests"]
    end
```
*Sources: [tests/fixtures/sample_asm.txt:1-25](), [tests/fixtures/sample_decompile.txt:1-17](), [tests/fixtures/sample_hooks.csv:1-5](), [tests/fixtures/sample_source.cpp:1-23]()*

---

## 4. Pytest Markers (`llm` & `ghidra`)
To prevent unit test runs from failing in sandboxed or offline environments, ReAgent utilizes custom pytest markers defined in project configurations:
- **`llm`**: Identifies tests that invoke real LLM providers or require active API keys. These are skipped during standard offline CI pipelines unless explicitly enabled via environment flags.
- **`ghidra`**: Marks tests dependent on a running Ghidra bridge instance or native Ghidra binaries. Used for testing backend abstraction layers (`REBackend`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    N1["Test Execution Selectors"] --> N2["Offline Unit Tests"]
    N1 --> N3["LLM Integration Tests"]
    N1 --> N4["Ghidra Bridge Tests"]
    end

    subgraph "CodeEntitySpace"
    N2 --> T1["pytest -m 'not llm and not ghidra'"]
    N3 --> T2["pytest -m llter"]
    N4 --> T3["pytest -m ghidra"]
    end
```
*Sources: [tests/conftest.py:1-28]()*

---

# Page: Regression and Safety Tests

# Regression and Safety Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_audit_regressions.py](tests/test_audit_regressions.py)
- [tests/test_core/test_evidence_gaps.py](tests/test_core/test_evidence_gaps.py)
- [tests/test_verification/__init__.py](tests/test_verification/__init__.py)
- [tests/test_verification/test_portable_commands.py](tests/test_verification/test_portable_commands.py)

</details>



## Purpose and Scope

This page documents the regression test suites, evidence gap validation checks, portable command verification models, and overlay safety expectations in ReAgent. These suites ensure that backend ingestions, validation gates, compilation feedback loops, and project workspace isolation mechanisms operate reliably under edge-case conditions, malformed exports, or hostile configurations.

The primary test modules covered are:
- Evidence gap roundtripping, ingestion errors, and address safety: `tests/test_core/test_evidence_gaps.py`
- Portable command execution, argument-array validation, and shell isolation: `tests/test_verification/test_portable_commands.py`
- Audit regressions covering compiler error correction loops, runtime failure counterexamples, and overlay symlink safety: `tests/test_audit_regressions.py`

---

## 1. Evidence Gap Verification and Roundtripping

ReAgent tracks incomplete, indirect, or missing structural evidence as `EvidenceGap` records ingested from decompiler backends. The test suite verifies that malformed export fields, corrupted graph states, and traversal boundaries are caught early.

### Key Data Structures and Functions
- `KnowledgeGraph`: Manages graph state, neighborhood lookups, and gap persistence `[tests/test_core/test_evidence_gaps.py:7-26]()`.
- `EvidenceGap.from_dict`: Validates incoming gap payloads against strict schema expectations `[tests/test_core/test_evidence_gaps.py:41-46]()`.
- `checked_address`: Rejects malformed or path-traversal strings passed as memory addresses `[tests/test_core/test_evidence_gaps.py:49-54]()`.
- `GhidraExportsBackend`: Extracts function contexts and handles missing call fields `[tests/test_core/test_evidence_gaps.py:34-39]()`.

```mermaid
graph TD
    A["RawJSONExport"] -->|GhidraExportsBackend.get_context| B["GhidraExportsBackend"]
    B -->|ingest_context| C["KnowledgeGraph"]
    C -->|gaps| D["EvidenceGap.from_dict"]
    D -->|Validation Check| E["Valid Gap Model"]
    F["Address String"] -->|checked_address| G{"Safe Address?"}
    G -->|Yes| H["Proceed"]
    G -->|No| I["ValueError Raised"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Evidence Gap Ingestion and Validation Pipeline.*

Sources: `[tests/test_core/test_evidence_gaps.py:1-70]()`

---

## 2. Portable Command Execution and Safety Expectations

To prevent command injection and ensure cross-platform reproducibility, ReAgent validates that build, test, and runtime commands are specified as structured argument arrays rather than shell strings unless explicitly configured via `trust_configured_commands`.

### Validation and Execution Behavior
- **Portable Arguments**: `validate_candidate` executes explicit argument arrays without spawning `/bin/sh` or `cmd.exe` `[tests/test_verification/test_portable_commands.py:12-24]()`.
- **String Rejection**: Passing raw shell strings when `trust_configured_commands` is false or when validating array schemas results in immediate `ValueError` exceptions during configuration loading `[tests/test_verification/test_portable_commands.py:46-50]()`.
- **Timeouts and Exit Codes**: Non-zero exit codes or process timeouts trigger candidate rejection and feedback reporting `[tests/test_verification/test_portable_commands.py:26-35]`.

| Configuration Field | Type / Schema | Safety Enforcement |
| :--- | :--- | :--- |
| `ValidationConfig.build_commands` | `List[List[str]]` | Must be an array of argument lists; strings rejected unless wrapped or handled via safe runners. |
| `ValidationConfig.trust_configured_commands` | `bool` | Must be set to allow non-sandboxed process execution of configured build/test binaries. |
| `ValidationConfig.command_timeout_s` | `int` | Terminates hanging child processes during candidate validation gates. |

```mermaid
graph TD
    A["ValidationConfig"] -->|load_config| B{"Command Format"}
    B -->|String Without Trust| C["ValueError Raised"]
    B -->|Argument Array| D["validate_candidate"]
    D -->|run_process| E["Subprocess Execution"]
    E -->|Timeout/Exit != 0| F["Verdict.FAIL"]
    E -->|Success| G["Verdict.PASS"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Portable Command Validation and Execution Flow.*

Sources: `[tests/test_verification/test_portable_commands.py:1-73]()`

---

## 3. Audit Regressions and Compiler/Runtime Loop Repair

The audit regression tests verify that ReAgent's agentic loop correctly processes feedback from real system compilers (`c++`) and custom test harnesses when candidate generation fails `[tests/test_audit_regressions.py:52-104]()`.

### Core Repair Workflows
1. **Compiler Diagnostics Capture**: When a candidate fails to compile, the compiler standard error output is captured and injected into the reverser agent's prompt context for the subsequent round `[tests/test_audit_regressions.py:52-80]()`.
2. **Runtime Counterexample Integration**: Deterministic harness scripts output counterexamples (e.g., expected return values versus actual return values), which are fed back to guide the LLM toward semantic correction `[tests/test_audit_regressions.py:82-104]()`.
3. **Overload Guardrails**: Ambiguous function overloads detected in source files are rejected prior to any candidate replacement to prevent erroneous code destruction `[tests/test_audit_regressions.py:121-137]()`.

Sources: `[tests/test_audit_regressions.py:1-167]()`

---

## 4. Overlay Safety, Symlinks, and Isolation

When ReAgent creates candidate overlays for testing, it isolates changes in a temporary scratch space. The safety tests ensure that symbolic links within the project tree are correctly remapped or rejected to prevent path traversal attacks or modification of external files `[tests/test_audit_regressions.py:139-167]()`.

### Isolation Rules
- **Symlink Remapping**: Relative symlinks inside the source index are safely duplicated or remapped inside the overlay directory `[tests/test_audit_regressions.py:139-162]()`.
- **External Link Rejection**: Symlinks pointing outside the designated project root are detected and blocked to maintain workspace containment `[tests/test_audit_regressions.py:164-167]()`.
- **Cleanup**: `cleanup_candidate_overlay` ensures temporary build artifacts and scratch overlays are purged after validation completes `[tests/test_audit_regressions.py:25-26]()`.

```mermaid
graph TD
    A["SourceIndexer"] -->|Finds Source File| B["create_candidate_overlay"]
    B -->|Checks Symlinks| C{"Target Outside Project?"}
    C -->|Yes| D["Reject / Raise Error"]
    C -->|No| E["Remap Link to Overlay Root"]
    E -->|Compile & Test| F["cleanup_candidate_overlay"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Candidate Overlay Isolation and Symlink Verification.*

Sources: `[tests/test_audit_regressions.py:139-167]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-setup.md](docs/agent-setup.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/tooling-upgrade-plan.md](docs/tooling-upgrade-plan.md)
- [src/re_agent/config/defaults.py](src/re_agent/config/defaults.py)
- [src/re_agent/core/models.py](src/re_agent/core/models.py)

</details>



## Purpose and Scope

This wiki page defines core ReAgent-specific terminology, architectural components, data models, and configuration flags. Every term is paired with its code pointers, implementation context, and role within the autonomous reverse-engineering loop.

Sources: `README.md:1-55]`, `src/re_agent/core/models.py:1-270]()`

---

## Agent Roles and Verification

### Reverser
The primary LLM agent responsible for generating and iteratively fixing C/C++ source code implementations for a given binary target. It consumes decompiled text, assembly, cross-references, and local project context.
* **Code Pointers**: Defined via prompt templates and managed in orchestration loops [docs/configuration.md:44-60]().

### Checker
An independent LLM agent (which can use a different provider or model than the reverser) tasked with reviewing candidate implementations for correctness, architectural adherence, ABI compliance, and potential bugs.
* **Code Pointers**: Configuration schema defined in `docs/configuration.md:44-60]()` and default settings in `src/re_agent/config/defaults.py:46-53()`.

### Structural Verifier
A conservative, non-LLM static verification engine that compares a candidate implementation against compiler-independent evidence (such as decompiler P-code metrics, call counts, and control-flow density) to catch severe structural divergences.
* **Code Pointers**: Outputs an `ObjectiveVerdict` dataclass in `src/re_agent/core/models.py:67-75]()`, controlled by orchestrator parameters in `docs/configuration.md:104-106()`.

### Verdicts
Standardized enum values representing the evaluation outcome of checker, objective, or validation gates. Valid outcomes are `PASS`, `FAIL`, or `UNKNOWN`.
* **Code Pointers**: Defined by `Verdict` in `src/re_agent/core/models.py:28-34()`, with specialized result structures like `CheckerVerdict`, `ObjectiveVerdict`, and `ValidationVerdict` spanning `src/re_agent/core/models.py:58-86()`.

Sources: `docs/configuration.md:44-60]`, `src/re_agent/config/defaults.py:46-53]`, `src/re_agent/core/models.py:28-86]`

---

## Candidate Management and Execution

### Candidate Overlay
An isolated file containing the generated C/C++ implementation of a function, written to a scratch directory before being integrated into project build gates.
* **Code Pointers**: Referenced in candidate verification pipelines [docs/configuration.md:115-138]() and upgrade plans [docs/tooling-upgrade-plan.md:20-22]().

### Overlay Root
The base filesystem directory where candidate overlays, isolated project copies, and compilation outputs reside during build and test evaluations.
* **Code Pointers**: Expanded via `{overlay_root}` placeholders in validation command arrays [docs/agent-setup.md:31-40]() and differential candidate definitions [docs/configuration.md:196]()`.

### Safe Overlay
A sandboxed filesystem boundary ensuring that generated source code and build artifacts do not overwrite production source files or user data without explicit promotion policies.
* **Code Pointers**: Described under validation policies in `docs/configuration.md:115-138]()`.

### Cumulative Validation
An orchestration mode where successfully validated function candidates are retained and promoted into a scratch project copy so that subsequent function revisions can build against previously reversed dependencies.
* **Code Pointers**: Configured via `orchestrator.cumulative_validation` in `src/re_agent/config/defaults.py:71()` and documented in `docs/configuration.md:161-165()`.

### Differential Harness
A specialized testing harness that executes a reference binary or function alongside the reconstructed candidate binary/function using JSON inputs via stdin and JSON outputs via stdout, validating exact observable behavior.
* **Code Pointers**: Defined in validation schemas [docs/configuration.md:189-197]() and mentioned in upgrade plans [docs/tooling-upgrade-plan.md:21-22]().

### `trust_configured_commands`
A security flag that acts as an explicit user attestation gate. Because arbitrary shell commands cannot be statically proven safe or correct, validation results remain `UNKNOWN` until this flag is enabled.
* **Code Pointers**: Defined in configuration schemas [docs/configuration.md:132]() and default templates [src/re_agent/config/defaults.py:94]()`.

Sources: `docs/configuration.md:115-197]`, `docs/agent-setup.md:31-40]`, `docs/tooling-upgrade-plan.md:20-22]`, `src/re_agent/config/defaults.py:71-94]`

---

## Configuration and Project Profiles

### Profile
A named collection of project-specific metadata, language standards, header search roots, prompt rules, and pattern matchers that allow ReAgent to target diverse codebases (e.g., `gta-reversed`, `openrct2`, `windows-x64`, `generic-cpp`).
* **Code Pointers**: Templated profiles defined in `src/re_agent/config/defaults.py:108-185()` and configured via `re-agent init --profile` [README.md:141-148]().

### Hook Pattern
Regular expression patterns used to locate registration hooks or inline installation macros in source code linking binary addresses to symbol names.
* **Code Pointers**: Defined in project profiles [docs/configuration.md:81-82]() and default YAML templates [src/re_agent/config/defaults.py:18-20]().

### Stub Marker
Source code tokens or markers (e.g., `NOTSA_UNREACHABLE`, `NOT_IMPLEMENTED`) indicating that a function body is currently a stub placeholder waiting for reconstruction.
* **Code Pointers**: Configured in project profiles [docs/configuration.md:83]() and default templates [src/re_agent/config/defaults.py:23-24]().

### Selection Strategies
Algorithms determining the order in which functions within a class or manifest are selected for reversal. Supported strategies include `dependency-order`, `easiest-first`, and `high-impact`.
* **Code Pointers**: Configured in `orchestrator.selection_strategy` [docs/configuration.md:109]() and `src/re_agent/config/defaults.py:78()`.

Sources: `README.md:141-148]`, `docs/configuration.md:81-109]`, `src/re_agent/config/defaults.py:18-185]`

---

## Evidence, Graphs, and Planning

### Parity Signal Levels
Categorized static triage statuses (`GREEN`, `YELLOW`, `RED`) assigned to candidate functions based on heuristic rules, call count differences, and semantic checks.
* **Code Pointers**: Defined by `ParityStatus` and `Finding` classes in `src/re_agent/core/models.py:36-55()`, with acceptance policies configured in `docs/configuration.md:133-134()`.

### Evidence Gap Kinds
Explicit structured records that capture backend limitations, unresolved indirect calls, unsupported operations, or traversal failures, ensuring analysts can distinguish missing evidence from verified absence of dependencies.
* **Code Pointers**: Outlined in tool upgrade stages [docs/tooling-upgrade-plan.md:54-58]() and core evidence data structures.

### Knowledge Graph
A persistent graph tracking functions, global variables, strings, and cross-references extracted from binary analysis and source code mapping.
* **Code Pointers**: Referenced in architectural overview [README.md:43](), upgrade reuse lists [docs/tooling-upgrade-plan.md:15](), and core graph modules.

### Target Manifest
A versioned JSON-based manifest file containing a bounded list of function targets and metadata generated by planning commands without requiring LLM calls.
* **Code Pointers**: Introduced in release updates [README.md:63]() and architectural upgrade plans [docs/tooling-upgrade-plan.md:73-83]().

### Project Fingerprint
A cryptographic SHA-256 input fingerprint computed over session state, target manifests, and configuration inputs to detect stale session records and manage cache validity.
* **Code Pointers**: Referenced under identity and session management in upgrade plans [docs/tooling-upgrade-plan.md:17-18]().

### `ghidra-bridge` / `ghidra-json`
The backend execution modes. `ghidra-bridge` queries a live or headless Ghidra instance via an RPC bridge, while `ghidra-json` parses pre-exported static JSON bridge files and optional compilation databases.
* **Code Pointers**: Configuration blocks documented in `docs/configuration.md:65-72()` and `docs/configuration.md:166-175()`.

Sources: `README.md:43-63]`, `docs/configuration.md:65-175]`, `docs/tooling-upgrade-plan.md:15-83]`, `src/re_agent/core/models.py:36-55]`

---

## System Architecture Mapping

The following diagrams bridge natural language concepts to their concrete code entities across the ReAgent codebase.

### Diagram 1: Evaluation and Verification Entity Mapping
```mermaid
graph TD
    NL_Rev[""Reverser Agent""] --> Code_Rev[""src/re_agent/agents (reverser loop)""]
    NL_Check[""Checker Agent""] --> Code_Check[""src/re_agent/agents (checker loop)""]
    NL_Struct[""Structural Verifier""] --> Code_Obj[""src/re_agent/core/models.py:ObjectiveVerdict""]
    NL_Verdict[""Verdicts""] --> Code_Verd[""src/re_agent/core/models.py:Verdict""]
    NL_Parity[""Parity Signal Levels""] --> Code_Par[""src/re_agent/core/models.py:ParityStatus""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `src/re_agent/core/models.py:28-86]`, `README.md:38-42]`

### Diagram 2: Configuration and Backend Entity Mapping
```mermaid
graph TD
    NL_Prof[""Project Profile""] --> Code_Prof[""src/re_agent/config/defaults.py:EXAMPLE_PROFILE_TEMPLATES""]
    NL_Back[""ghidra-bridge / ghidra-json""] --> Code_Back[""docs/configuration.md:backend""]
    NL_Over[""Candidate Overlay""] --> Code_Val[""src/re_agent/config/defaults.py:validation""]
    NL_Graph[""Knowledge Graph""] --> Code_Graph[""docs/tooling-upgrade-plan.md:knowledge_graph""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `src/re_agent/config/defaults.py:108-185]`, `docs/configuration.md:62-72]`, `docs/tooling-upgrade-plan.md:15-20]`