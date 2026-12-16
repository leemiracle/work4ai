# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/harness2_pipeline.png](assets/harness2_pipeline.png)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)

</details>



Harness² is a plug-and-play framework designed for recursive agent harnessing in open-world environments where agents encounter tasks unseen during harness design [README.md:23-24]. A **harness** encompasses all systems surrounding a base model that enable it to function as an agent—including prompts, tools, memory, skills, and orchestration—while **harnessing** refers to the automated process of optimizing that system [README.md:19-21]. Harness² achieves this by keeping model weights fixed and recursively refining the execution harness across two distinct levels [README.md:23-25]: task-level and harnessing-level recursion [README.md:27-33].

Sources: `README.md:1-48`, `harness2/core/schedule.py:15-46`

---

## Core Concepts & Pipeline

The Harness² architecture operates through two primary recursive loops [README.md:23-33]:

1. **Task-Level Recursion**: Refines the execution harness for a specific task using a contrastive **Propose–Probe–Compose** mechanism [README.md:27-30]. The agent executor runs the initial harness, candidate edits are proposed by model channels, probes execute these candidates on the same task, and a composer aggregates behavioral contrasts without relying on ground-truth feedback [README.md:27-30, README.md:36-39].
2. **Harnessing-Level Recursion**: Updates a persistent *improvement harness* with adopted components and lesson ledgers gathered from individual task executions, guiding future refinements across tasks [README.md:31-33, README.md:36-39].

### Eight Editable Harness Components

Around the base model, Harness² manages eight distinct editable components grouped by their runtime roles [README.md:68-79]:
* **Context Construction**: System prompt, guardrails, memory, and skills [README.md:76-78].
* **Tool Interface**: Tool guidance and scripts [README.md:76-78].
* **Delegation & Middleware**: Subagents and plugins [README.md:76-78].

Diagram: Harness Components to Code Runtime Architecture
```mermaid
graph TD
    subgraph Context_Space ["Context Construction Space"]
        SP["System Prompt\n`harness2/core/tree.py`"]
        GR["Guardrails\n`harness2/core/tree.py`"]
        MEM["Memory\n`harness2/core/tree.py`"]
        SK["Skills\n`harness2/core/tree.py`"]
    end

    subgraph Tool_Space ["Tool & Interface Space"]
        TG["Tool Guidance\n`harness2/core/tree.py`"]
        SCR["Scripts\n`harness2/core/tree.py`"]
    end

    subgraph Orchestration_Space ["Orchestration & Middleware Space"]
        SUB["Subagents\n`harness2/core/tree.py`"]
        PLG["Plugins\n`harness2/core/tree.py`"]
    end

    ModelEngine["Base Model Weights\n(Fixed)"] --> SP & GR & MEM & SK & TG & SCR & SUB & PLG
```
Sources: `README.md:19-48`, `README.md:68-80`

---

## Repository Layout & System Architecture

The repository structures its execution engines, benchmark adapters, CLI entrypoints, and third-party harnesses into modular directories [README.md:81-148, harness2/core/schedule.py:15-46].

Diagram: System Architecture and Code Entity Bridge
```mermaid
graph TB
    subgraph CLI_Entrypoints ["CLI Layer"]
        H2Run["harness2 run\n`harness2/cli.py`"]
        H2Setup["harness2-setup\n`harness2/cli.py`"]
        H2Demo["harness2-demo\n`harness2/cli.py`"]
    end

    subgraph Core_Engine ["Core Harness Engine (`harness2/core`)"]
        Prop["Proposer & Channels\n`harness2/core/proposer.py`"]
        Comp["Composer & Probes\n`harness2/core/composer.py`"]
        Lib["Library & Ledger\n`harness2/core/library.py`"]
    end

    subgraph Benchmark_Adapters ["Benchmark Integrations (`harness2/benchmarks`)"]
        JB["JobBench Adapter\n`harness2/benchmarks/jobbench.py`"]
        LAB["LAB Adapter\n`harness2/benchmarks/lab.py`"]
        WB["WorkBuddy Adapter\n`harness2/benchmarks/workbuddy.py`"]
    end

    subgraph Substrates ["Executors (`harness2/substrates`)"]
        OC["OpenCode Executor\n`harness2/substrates/opencode.py`"]
        CX["Codex Executor\n`harness2/substrates/codex.py`"]
    end

    H2Run --> Core_Engine
    H2Setup --> Benchmark_Adapters
    Core_Engine --> Substrates
    Benchmark_Adapters --> Substrates
```
Sources: `README.md:81-148`, `harness2/core/schedule.py:15-46`

---

## Child Pages

For detailed documentation, configuration options, installation steps, and local walkthroughs, refer to the child pages:

- **[Getting Started & Installation](#1.1)** — Covers environment installation via `uv`, required environment variables, benchmark setup flows (`harness2-setup` / `harness2-check`), and preflight execution checks [README.md:81-128].
- **[Configuration](#1.2)** — Details configuration knobs in `harness2/config.py`, model definitions, communication channels, environment variables, and fallback defaults.
- **[Demo Walkthrough](#1.3)** — Explains the local deterministic mode executed via `harness2-demo` and the specific harness workflows it exercises without external model credentials [README.md:83-94].

Sources: `README.md:81-139`, `tests/test_requested_mode_resume.py:28-65`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/SETUP.md](docs/SETUP.md)
- [tests/test_env_example.py](tests/test_env_example.py)

</details>



This page covers the technical setup, environment configuration, dependency management, and health verification workflows required to run Harness². It details how the installation machinery (`harness2/install.py`) provisions upstream benchmarks, applies version-pinned patches, and how preflight checks (`harness2/preflight.py`) validate system readiness prior to execution.

Sources: `docs/SETUP.md:1-5`, `harness2/install.py:15-16`, `harness2/preflight.py:15-16`, `tests/test_env_example.py:16-16`

---

## System Requirements & Prerequisites

Harness² targets Linux environments running Python 3.12 or 3.13 [pyproject.toml:11-11, docs/SETUP.md:9-10]. Running benchmark evaluations requires specific system utilities and runtime tools.

| Requirement | Minimum Version / Tool | Purpose |
|---|---|---|
| Python | `>=3.12,<3.14` | Core Harness² interpreter [pyproject.toml:11-11] |
| Node.js | `20` or newer | Execution runtime for OpenCode substrate [docs/SETUP.md:19] |
| Package Manager | `uv` [docs/SETUP.md:20] | Fast Python package installation |
| Cloud CLI | Google Cloud CLI (`gcloud`) [docs/SETUP.md:21] | Authentication for Vertex AI models |
| Container Engine | Docker Engine [docs/SETUP.md:22] | Required for WorkBuddy-Bench containerized solvers |
| Document Tools | `pandoc`, `poppler-utils` (`pdftoppm`) [docs/SETUP.md:14, 17] | Required by the Legal-Work Benchmark (LAB) |

Sources: `pyproject.toml:11-16`, `docs/SETUP.md:7-24`

---

## Environment Variables & Configuration

Shell environment variables control model routing, execution parameters, and output paths. These values can be placed in a `.env` file at the root of the repository. Shell environment variables take precedence over `.env` files [.env.example:5, docs/SETUP.md:37, tests/test_env_example.py:89-93].

| Variable Name | Default / Format | Description |
|---|---|---|
| `HARNESS2_SOLVER_MODEL` | `provider/model` [.env.example:11-12, docs/SETUP.md:50] | Executor model used by OpenCode substrate |
| `HARNESS2_IMPROVER_MODEL` | Defaults to executor [.env.example:15-16, docs/SETUP.md:51] | Model responsible for proposing edits |
| `HARNESS2_JUDGE_MODEL` | Bare model ID [.env.example:13, docs/SETUP.md:52] | Model ID used for evaluation scoring |
| `HARNESS2_RUNS_DIR` | `runs/` [.env.example:18-19, docs/SETUP.md:53] | Output root directory for run artifacts |
| `GOOGLE_CLOUD_PROJECT` | Required for Vertex [.env.example:8] | Identifies the active Google Cloud project [docs/SETUP.md:38] |
| `GOOGLE_CLOUD_LOCATION`| `global` [.env.example:9] | Vertex AI deployment region [docs/SETUP.md:38] |

Authentication relies on Google Cloud Application Default Credentials via `gcloud auth application-default login` [docs/SETUP.md:34-35].

Sources: `.env.example:1-31`, `docs/SETUP.md:28-54`, `tests/test_env_example.py:16-94`

---

## Benchmark Setup Flow

The setup process is orchestrated by `harness2-setup`, which maps to `harness2.cli.setup:main` and executes installation logic defined in `harness2/install.py`.

```mermaid
graph TD
    CLI["harness2-setup (harness2.cli.setup:main)"] --> Install["harness2/install.py"]
    Install --> Missing["missing_runners()"]
    Install --> Clone["clone(name)"]
    Install --> Patch["patch(name)"]
    Install --> Overlays["overlays(name)"]
    Install --> Models["workbuddy_models()"]

    style CLI fill:#fff,stroke:#000,stroke-width:2px
    style Install fill:#fff,stroke:#000,stroke-width:2px
    style Missing fill:#fff,stroke:#000,stroke-width:2px
    style Clone fill:#fff,stroke:#000,stroke-width:2px
    style Patch fill:#fff,stroke:#000,stroke-width:2px
    style Overlays fill:#fff,stroke:#000,stroke-width:2px
    style Models fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Benchmark installation pipeline connecting CLI entrypoints to `harness2/install.py` routines.*

### Setup Execution Steps

1. **Runner and Patch Verification**: `missing_runners()` inspects `third_party/` to verify that patches and required runner scripts are present [harness2/install.py:44-59].
2. **Repository Cloning**: `clone(name)` initializes a git repository under `dependencies/<name>` at the pinned commit hash (`config.DEPENDENCY_PINS`) [harness2/install.py:69-104].
3. **Patch Application**: `patch(name)` applies repository-specific unified diffs from `third_party/patches/` [harness2/install.py:30-35, 106-123].
4. **Overlay Integration**: `overlays(name)` copies release-owned runner assets and configuration trees into the upstream benchmark checkouts [harness2/install.py:125-148].
5. **Model Route Generation**: For WorkBuddy-Bench, `workbuddy_models()` generates localized model routing configurations (`solver.yaml`, `judge.yaml`) under `dependencies/workbuddy-bench/configs/models/harness2/` [harness2/install.py:151-180].

Sources: `docs/SETUP.md:68-93`, `harness2/install.py:15-180`

---

## Preflight Validation & Health Checks

Before incurring model costs or executing sweep jobs, Harness² runs preflight validation via `harness2-check` (implemented in `harness2/preflight.py`) [docs/SETUP.md:101-106].

```mermaid
graph TD
    CheckCLI["harness2-check (harness2.cli.preflight:main)"] --> PreflightMod["harness2/preflight.py"]
    PreflightMod --> ValModels["config.validate_models()"]
    PreflightMod --> SubstratePre["OpencodeSubstrate.preflight()"]
    PreflightMod --> GitPin["git pin & patch verification"]
    PreflightMod --> BenchProbes["adapter.preflight()"]

    style CheckCLI fill:#fff,stroke:#000,stroke-width:2px
    style PreflightMod fill:#fff,stroke:#000,stroke-width:2px
    style ValModels fill:#fff,stroke:#000,stroke-width:2px
    style SubstratePre fill:#fff,stroke:#000,stroke-width:2px
    style GitPin fill:#fff,stroke:#000,stroke-width:2px
    style BenchProbes fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Preflight validation data flow showing verification probes executed by `harness2/preflight.py`.*

### Validation Checks Performed by `harness2/preflight.py`

* **Model Configuration Validation**: `config.validate_models(judge=judge)` ensures that required model specifiers and API parameters are properly defined [harness2/preflight.py:47].
* **Substrate Readiness**: `OpencodeSubstrate().preflight` verifies that Node.js dependencies (`node_modules`) are present in `dependencies/opencode` [harness2/preflight.py:49, 76-77].
* **Git Pin Consistency**: Inspects upstream repositories in `dependencies/` to confirm HEAD matches pinned revisions and patches apply cleanly in reverse mode [harness2/preflight.py:60-75].
* **Benchmark-Specific Probes**:
  * **LAB**: Verifies binaries `pandoc` and `pdftoppm` exist on `PATH`, and tests python imports for scoring and auth modules [harness2/preflight.py:86-94].
  * **JobBench**: Validates document libraries and judge API configuration [harness2/preflight.py:95-115].
  * **WorkBuddy-Bench**: Probes Docker daemon responsiveness (`docker info`) and validates runtime harbor adapters [harness2/preflight.py:116-133].

The `require_ready(adapter, *, judge=True)` function raises a `config.ConfigError` if any checks fail, halting execution before evaluation begins [harness2/preflight.py:147-160].

Sources: `harness2/preflight.py:15-160`, `docs/SETUP.md:101-111`

---

## Optional Codex Substrate & Bridge

For evaluations utilizing the Codex executor (`--substrate cx`), Harness² provides `harness2-bridge` (`harness2.cli.bridge:main`) to expose a local Responses API endpoint backed by Vertex AI Gemini models via LiteLLM [docs/SETUP.md:112-118].

```bash
uv pip install -e '.[render,bridge]'
harness2-bridge --host 0.0.0.0
```

The bridge command initializes a local proxy server and outputs `HARNESS2_CODEX_*` configuration parameters. Setup persists endpoint settings inside `dependencies/codex/home/config.toml` [docs/SETUP.md:122-145].

Sources: `docs/SETUP.md:112-147`, `pyproject.toml:24-33`

---

## Network Access During Setup

Setup downloads dependencies from external package registries and repositories [docs/SETUP.md:150-160]:

| Host | Used for |
|---|---|
| `github.com` | Pinned upstream checkouts [docs/SETUP.md:156] |
| `registry.npmjs.org` | Pinned Bun runtime and Codex CLI, plus dependencies resolved by `bun install` [docs/SETUP.md:157] |
| `huggingface.co` and its CDN | JobBench data and WorkBuddy subset archives [docs/SETUP.md:158] |
| A Docker registry | WorkBuddy container image [docs/SETUP.md:159] |
| `astral.sh` | CPython 3.12 when the host lacks system Python 3.12 [docs/SETUP.md:160] |

Sources: `docs/SETUP.md:150-166`

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [harness2/config.py](harness2/config.py)
- [tests/test_env_example.py](tests/test_env_example.py)

</details>



## Purpose and Scope

This page covers the configuration system of Harness², implemented primarily in `[harness2/config.py:1-191]()` and complemented by environment templates in `[/.env.example:1-30]()` and test fixtures in `[tests/test_env_example.py:1-93]()`. It defines deployment settings, environment variable parsing, shell precedence rules, model routing, dependency pins, and repository path locators.

---

## 1. Environment Loading & Core Configuration Infrastructure

Harness² loads deployment parameters by scanning for a local `.env` file and layering shell environment variables over it, where shell values take strict precedence `[harness2/config.py:15-61]`.

The configuration subsystem provides core helper functions in `[harness2/config.py:32-89]()` to parse, validate, and retrieve deployment values:
- `load_dotenv()`: Parses `KEY=VALUE` lines from a target `.env` path into `os.environ` via `os.environ.setdefault()` (`[harness2/config.py:36-61]()`). It strips `#` comments, optional `export ` prefixes, and handles single or double quotes.
- `env()`: Returns the string value of an environment variable or a fallback default, treating set-but-empty strings as unset (`[harness2/config.py:67-69]()`).
- `env_int()`: Safely parses integer environment variables, raising `ConfigError` on invalid formats (`[harness2/config.py:72-79]()`).
- `require()`: Enforces mandatory environment variables, raising a `ConfigError` with a remediation message referencing `.env.example` if unset (`[harness2/config.py:82-89]()`).

Title: Environment Loading Data Flow to Code Entities
```mermaid
graph TD
    DotEnv[".env File"] -->|"load_dotenv()"| SetDefault["os.environ.setdefault()"]
    ShellEnv["Shell Environment"] -->|"Precedence Overrides"| SetDefault
    SetDefault --> GetEnv["env() / env_int()"]
    GetEnv --> RequireCheck["require()"]
    RequireCheck --> ConfigResolved["Resolved Config Knobs"]
```
*Sources: [harness2/config.py:36-89]()*

---

## 2. Key Environment Variables & Global Knobs

Global variables defined in `[harness2/config.py:92-179]()` control directory paths, Vertex AI parameters, model identifiers, and execution concurrency limits.

| Variable / Constant | Default / Source | Description |
| :--- | :--- | :--- |
| `RUNS` | `ROOT / "runs"` | Root directory for run artifacts and ledgers (`[harness2/config.py:92]()`). |
| `VERTEX_PROJECT` | `env("GOOGLE_CLOUD_PROJECT", env("HARNESS2_VERTEX_PROJECT", ""))` | GCP project ID for Vertex AI (`[harness2/config.py:93]()`). |
| `VERTEX_REGION` | `"global"` | GCP region/location for Vertex AI endpoints (`[harness2/config.py:94]()`). |
| `SOLVER_MODEL_OC` | `env("HARNESS2_SOLVER_MODEL", "")` | OpenCode provider-prefixed solver model string (`[harness2/config.py:100]()`). |
| `SOLVER_MODEL_CX` | Derived from solver model | Codex model identifier (`[harness2/config.py:101]()`). |
| `IMPROVER_MODEL` | `SOLVER_MODEL_OC` | Proposer/Improver model identifier (`[harness2/config.py:102]()`). |
| `JUDGE_MODEL` | `env("HARNESS2_JUDGE_MODEL", "")` | Model used for benchmark judging (`[harness2/config.py:103]()`). |
| `DEFAULT_PROPOSER_CHANNEL` | `"opencode"` | Default runner channel for proposal generation (`[harness2/config.py:175]()`). |
| `PHASE_WIDTH` | `2` | Width of the parallel phase during recursion (`[harness2/config.py:177]()`). |
| `PROPOSER_CONCURRENCY` | `2` | Concurrency limit for proposer rollouts (`[harness2/config.py:179]()`). |

*Sources: [harness2/config.py:92-179]*

---

## 3. Model Resolution and Validation

Model selection and validation logic ensures that execution channels receive properly formatted provider/model strings and necessary cloud project parameters.

The function `validate_models()` enforces these requirements (`[harness2/config.py:182-191]()`):
- Requires `HARNESS2_SOLVER_MODEL` to be set for executor rollouts (`[harness2/config.py:183]()`).
- Verifies that both `SOLVER_MODEL_OC` and `IMPROVER_MODEL` use OpenCode's `provider/model` syntax containing a `/` character (`[harness2/config.py:184-185]()`).
- Checks that `GOOGLE_CLOUD_PROJECT` is set if any model uses `google-vertex` (`[harness2/config.py:186-188]()`).
- Optionally requires `HARNESS2_JUDGE_MODEL` when `judge=True` is passed (`[harness2/config.py:189-190]()`).

Title: Model Routing and Validation Flow
```mermaid
graph TD
    InputModel["HARNESS2_SOLVER_MODEL"] --> ValidateCall["validate_models(judge)"]
    ValidateCall --> CheckSlash{"Contains / ?"}
    CheckSlash -- "No" --> RaiseError1["Raise ConfigError"]
    CheckSlash -- "Yes" --> CheckVertex{"Uses google-vertex?"}
    CheckVertex -- "Yes" --> CheckProj["Require VERTEX_PROJECT"]
    CheckVertex -- "No" --> JudgeCheck{"judge=True?"}
    CheckProj --> JudgeCheck
    JudgeCheck -- "Yes" --> RequireJudge["Require HARNESS2_JUDGE_MODEL"]
    JudgeCheck -- "No" --> ConfigReady["Configuration Validated"]
    RequireJudge --> ConfigReady
```
*Sources: [harness2/config.py:182-191]*

---

## 4. Dependency Pinning & Third-Party Repositories

Harness² vendors and tracks external benchmark repositories and execution tooling via explicit commit hashes in `DEPENDENCY_PINS` and repository URLs in `DEPENDENCY_ORIGINS` (`[harness2/config.py:105-116]()`).

Path helper functions locate these third-party dependencies within the local workspace (`[harness2/config.py:119-130]()`):
- `jb_repo()`: Locates the JobBench evaluation repository at `DEPENDENCIES / "job-bench-eval"` (`[harness2/config.py:119-120]()`).
- `wb_repo()`: Locates the WorkBuddy benchmark repository at `DEPENDENCIES / "workbuddy-bench"` (`[harness2/config.py:123-124]()`).
- `lab_repo()`: Locates the Harvey Labs repository at `DEPENDENCIES / "harvey-labs"` (`[harness2/config.py:127-128]()`).

*Sources: [harness2/config.py:105-130]*

---

# Page: Demo Walkthrough

# Demo Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/demo.py](harness2/demo.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



The purpose of this page is to detail the `harness2-demo` local deterministic mode (`harness2/demo.py`, `tests/test_workflow.py`), explaining how it exercises the recursive harnessing engine, proposer/selector loop, and ledger generation without requiring external model APIs or complex benchmark runner environments.

---

## 1. Overview & Scope

`harness2-demo` provides a fully self-contained, deterministic execution path for testing the core recursive harnessing architecture (`harness2/core`). Instead of invoking external LLM channels or remote sandboxes, it uses scripted components (`DemoAdapter` and `DemoProposer`) to simulate a complete Propose–Probe–Compose cycle on a minimal accounting task.

This walkthrough covers:
- The command-line interface arguments and invocation flow.
- The structure and setup of the local deterministic benchmark adapter (`DemoAdapter`) [harness2/demo.py:42-120]().
- The scripted proposer handling proposal edits, selection, and experience generation (`DemoProposer`) [harness2/demo.py:122-161]().

```mermaid
graph TD
    CLIEntrypoint["CLIEntrypoint"] --> AdapterInit["DemoAdapterInit"]
    AdapterInit --> ProposerInit["DemoProposerInit"]
    ProposerInit --> DomainExec["run_domain"]
    DomainExec --> ArtifactGen["ArtifactGeneration"]

    subgraph "Code Entities"
        CLIEntrypoint
        AdapterInit
        ProposerInit
        DomainExec
        ArtifactGen
    end

    subgraph "Natural Language Space"
        NLMode["LocalDeterministicMode"] --> NLReconcile["ReconcileSignedAmounts"]
        NLReconcile --> NLSimulate["SimulateProposerAndSelector"]
    end

    NLMode -.-> CLIEntrypoint
    NLSimulate -.-> ProposerInit
```
*Sources: `harness2/demo.py:42-161` [harness2/demo.py:42-161](), `tests/test_workflow.py:31-48` [tests/test_workflow.py:31-48]*

---

## 2. Command-Line Interface & Orchestration

The demo entry point orchestrates core domain execution using `schedule.run_domain` with the `DemoAdapter` and `DemoProposer` classes [tests/test_workflow.py:39-48]().

### Key Orchestration Logic
- Instantiates `DemoAdapter` rooted at a temporary or specified directory [tests/test_workflow.py:35-36]().
- Instantiates `DemoProposer` bound to the adapter's proposer channel specification [tests/test_workflow.py:37-37]().
- Invokes `schedule.run_domain()` over the `accounting` domain with configurable recursion depth parameter $k$ [tests/test_workflow.py:40-48]().

```mermaid
graph TD
    TestSetup["WorkflowSetup"] --> InitAdapter["DemoAdapter"]
    InitAdapter --> InitProp["DemoProposer"]
    InitProp --> RunDom["schedule.run_domain"]
    RunDom --> ValidateResults["VerifySummaryAndLedger"]

    subgraph "Orchestration Flow"
        TestSetup
        InitAdapter
        InitProp
        RunDom
        ValidateResults
    end
```
*Sources: `tests/test_workflow.py:31-48` [tests/test_workflow.py:31-48]*

---

## 3. Local Deterministic Adapter

The `DemoAdapter` class in `harness2/demo.py` implements the interface required by the core engine without depending on an external benchmark suite.

### Initialization and Workspace Setup
- It wraps an `OpencodeSubstrate` instance to manage workspace surfaces [harness2/demo.py:45-45]().
- Configures a `BenchSpec` named `"demo"` with local deterministic channels [harness2/demo.py:46-54]().
- Materializes a base harness containing a deliberately flawed `scripts/summarize.py` script that filters out negative amounts (`if amount > 0`) [harness2/demo.py:31-39](), [harness2/demo.py:56-59]().
- Creates sample tasks (`ledger-1` and `ledger-2`) containing signed ledger CSV data in the `sources/` subdirectory [harness2/demo.py:60-66]().

### Execution and Validation
- `execute(...)`: Runs the local `scripts/summarize.py` script against the given task ledger via `subprocess.run()`, recording `answer.txt` and `trajectory.md` in the execution run directory [harness2/demo.py:87-107]().
- `validate_tree(...)`: Ensures that `scripts/summarize.py` exists in the provided harness tree [harness2/demo.py:83-85]().

```mermaid
graph TD
    DA["DemoAdapter"] --> OS["OpencodeSubstrate"]
    DA --> BS["BenchSpec"]
    DA --> WriteBase["WriteBaseHarness"]
    DA --> WriteTasks["WriteTaskCSVs"]

    Exec["DemoAdapter.execute"] --> SubProc["subprocess.run"]
    SubProc --> Out["WriteAnswerAndTrajectory"]

    subgraph "Adapter Functions"
        DA
        OS
        BS
        WriteBase
        WriteTasks
        Exec
        SubProc
        Out
    end
```
*Sources: `harness2/demo.py:42-107` [harness2/demo.py:42-107]*

---

## 4. Scripted Proposer & Selection Loop

`DemoProposer` inherits from `Proposer` (`[harness2/core/proposer.py]()`) and provides scripted responses for different prompt labels [harness2/demo.py:122-125]().

### Proposer Decision Logic
- **Selection (`select.`)**: Calculates the expected sum from the source CSV file and searches candidate files for one whose output matches the expected total, returning a `<choice>` block [harness2/demo.py:128-139]().
- **Experience (`experience.`)**: Inspects whether `scripts/summarize.py` was modified relative to the base harness, generating a structured `<edits>` and `<experience>` block if changes occurred, or returning `NO_ENTRY` otherwise [harness2/demo.py:140-157]().
- **Proposal (Default)**: Modifies the workspace script `scripts/summarize.py` by removing the positive-only filter (`if amount > 0`), addressing the bug present in the base harness [harness2/demo.py:158-161]().

```mermaid
graph TD
    Call["DemoProposer.call"] --> CheckLabel{LabelType}
    CheckLabel -->|"select.*"| Select["ComputeExpectedSumAndMatchCandidate"]
    CheckLabel -->|"experience.*"| Exp["CheckScriptDiffAndGenerateExperience"]
    CheckLabel -->|"default"| Prop["EditScriptRemoveAmountFilter"]

    Select --> Ret["ReturnReply"]
    Exp --> Ret
    Prop --> Ret

    subgraph "Proposer Entities"
        Call
        CheckLabel
        Select
        Exp
        Prop
        Ret
    end
```
*Sources: `harness2/demo.py:122-161` [harness2/demo.py:122-161]*

---

# Page: Core Method (harness2/core)

# Core Method (harness2/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/recursion.py](harness2/core/recursion.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)

</details>



This page provides a high-level overview of the substrate- and benchmark-independent core harnessing method in `harness2/core`. The core engine performs per-task harness adaptation over a component tree, manages execution via two recursion modes under an identical budget, executes blind answer-free selection, and maintains a per-domain experience library [harness2/core/__init__.py:15-19]().

For detailed technical specifications, implementation internals, and advanced configurations, refer to the child pages linked below.

---

### Diagram: Core Method Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Recursive Harnessing Engine"]
        B["Component Tree"]
        C["Propose-Probe-Compose Loop"]
        D["Experience Library & Ledger"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["harness2/core/recursion.py"]
        F["harness2/core/tree.py"]
        G["harness2/core/proposer.py"]
        H["harness2/core/ledger.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: [harness2/core/__init__.py:15-19](), [harness2/core/recursion.py:15-20]()*

---

## 2.1. Recursion Modes: Parallel & Sequential

The recursive engine coordinates candidate generation and evaluation through structured phases. It implements a Propose–Probe–Compose loop that schedules rollout phases and improvement stages while handling transport retries and automatic fallbacks to base configurations [harness2/core/recursion.py:15-19](). If a proposal is invalid or fails validation, it receives a single retry before falling back to the current harness state [harness2/core/recursion.py:17-18]().

For deep dives into stage scheduling, concurrency controls, parallel vs. sequential execution paths, and error recovery policies, see [Recursion Modes: Parallel & Sequential](#2.1).

Sources: [harness2/core/recursion.py:15-70]()

---

## 2.2. Harness Tree & Editable Components

Harness configurations are structured as a hierarchical tree (`Tree`) representing the mutable surface area of the agent environment [harness2/core/recursion.py:46-47](). This editable surface encompasses system prompts, guardrails, memory structures, tool guidance, subagents, skills, scripts, and plugins as defined by `SurfaceSpec` [harness2/core/spec.py:29-30]().

For details on the tree structure, tree validation rules, autotriggers, and component schemas, see [Harness Tree & Editable Components](#2.2).

Sources: [harness2/core/recursion.py:41-48](), [harness2/core/spec.py:25-30]()

---

## 2.3. Proposer, Prompts & Selection

Candidate edits are proposed through model channels driven by prompt templates that separate domain work instructions from measurement systems [harness2/core/spec.py:36-44, 90-110](). The engine uses blind, answer-free selection mechanisms to choose the best-performing composite edits without leaking grader verdicts.

For details on channel configurations, prompt interpolation, and selection criteria, see [Proposer, Prompts & Selection](#2.3).

Sources: [harness2/core/spec.py:36-128]()

---

## 2.4. Improvement Harness Library & Ledger

To maintain continuity across runs, the framework utilizes a persistent experience library (`library_store`) to store adopted lessons and successful edits [harness2/core/__init__.py:18](). Run accounting, artifact tracking, and metadata preservation are managed via `ledger.py` and `runmark.py`.

For information on ledger schemas, run accounting, and library persistence, see [Improvement Harness Library & Ledger](#2.4).

Sources: [harness2/core/__init__.py:15-19](), [harness2/core/schedule.py:35-37]()

---

## 2.5. Judging & Reporting

Evaluation and reporting decouple execution from scoring. The core judge processes completed rollouts against benchmark criteria, aggregating data into structured reports and summary views [harness2/core/spec.py:176-189]().

For details on scoring workflows, judge interfaces, and report data flows, see [Judging & Reporting](#2.5).

Sources: [harness2/core/spec.py:176-189]()

---

# Page: Recursion Modes: Parallel & Sequential

# Recursion Modes: Parallel & Sequential

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/harness2_recursion_modes.png](assets/harness2_recursion_modes.png)
- [harness2/core/recursion.py](harness2/core/recursion.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)

</details>



## Purpose and Scope
This page details the task-level recursion engine in `harness2`, focusing on the Propose–Probe–Compose loop, stage scheduling, validation, retries, and fallback mechanisms implemented across `harness2/core/recursion.py` and `harness2/core/schedule.py`.

Sources: `harness2/core/recursion.py:15-19`, `harness2/core/schedule.py:15-19`

---

## 1. Recursion Modes Overview
The harnessing engine supports two primary execution modes: parallel (aliased as `agg`) and sequential (aliased as `seq`). These modes schedule rollouts and improvement stages while managing shared base executions and iterative refinement.

*   `agg` (parallel / aggregate): Evaluates multiple candidate enhancements or parallel phases concurrently.
*   `seq` (sequential): Executes improvement stages in a linear chain, where each stage inherits or builds upon the harness state of the previous successful step.

Modes are parsed and validated via `mode_token()` and referenced through `MODES` in `harness2/core/schedule.py`.

```mermaid
graph TD
    subgraph "Code Entity Space"
    SchedulePy["harness2/core/schedule.py"]
    ModeToken["mode_token()"]
    ModesDict["MODES"]
    end

    Start["User Request"] --> ModeCheck["mode_token()"]
    ModeCheck -->|"agg / parallel"| ParallelMode["Parallel Execution Path"]
    ModeCheck -->|"seq / sequential"| SeqMode["Sequential Execution Path"]
    
    ParallelMode --> StageSched["Stage Scheduler"]
    SeqMode --> StageSched
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Mode Resolution and Scheduling Flow*

Sources: `harness2/core/schedule.py:41-55`

---

## 2. The Propose–Probe–Compose Loop
The core improvement loop builds task evidence, invokes a proposer model to suggest harness edits, validates the proposed component tree, and executes rollouts.

Each improvement stage is managed by `_run_stage()`, which handles context assembly, proposer interaction, and error recovery.

```mermaid
graph TD
    subgraph "Code Entity Space"
    CtxBuild["context.build()"]
    CtxMission["context.mission()"]
    PropCall["Proposer.call()"]
    AcceptTree["_accept_tree()"]
    RunStage["_run_stage()"]
    end

    CtxBuild --> CtxMission
    CtxMission --> PropCall
    PropCall --> AcceptTree
    AcceptTree -->|"Valid"| Accept["Adopt New Harness Tree"]
    AcceptTree -->|"Invalid / Rejected"| Retry["Retry with Error Feedback"]
    Retry --> PropCall
    AcceptTree -->|"Exhausted Attempts"| Fallback["Fallback to Previous Tree"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Propose–Probe–Compose Execution Flow (`_run_stage` & `_accept_tree`)*

Sources: `harness2/core/recursion.py:108-209`, `harness2/core/context.py:161-171`

---

## 3. Stage Scheduling, Retries, and Validation
Stages are governed by configuration parameters such as `STAGE_ATTEMPTS` and `TRANSPORT_ATTEMPTS`. 

When a proposer returns an update, `_accept_tree()` executes the following validation pipeline:
1. Auto-triggers applicable skills via `harness_tree.autotrigger()`.
2. Computes the diff summary against the fallback tree via `harness_tree.diff_summary()`.
3. Validates the structural integrity and constraints using `harness_tree.validate()` and `adapter.validate_tree()`.
4. Asserts the absence of grader verdicts in the tree via `context.assert_tree_has_no_grader_verdicts()`.

If validation fails, the stage records the error, and the proposer receives a single retry attempt containing the rejection feedback (`_run_stage()`). If the retry also fails, the stage falls back to the previous stable tree (`Stage.fell_back = True`).

Sources: `harness2/core/recursion.py:36-39`, `harness2/core/recursion.py:108-133`, `harness2/core/recursion.py:180-209`

---

## 4. Run Accounting and Result Structures
The outcome of a recursion run is encapsulated in `ModeResult` and structured `Stage` dataclasses.

*   `Stage`: Captures stage metadata including `label`, `dim`, tree state, `kept_base`, `fell_back`, `error`, `usd`, `attempts`, `cached`, and `notes`.
*   `ModeResult`: Tracks overall task execution metrics, final output paths (`finals`), similarity metrics, ledger state, and accumulated errors. It exposes properties like `ok` and `fell_back` for downstream reporting and ledger persistence (`Ledger`).

Sources: `harness2/core/recursion.py:41-106`

---

# Page: Harness Tree & Editable Components

# Harness Tree & Editable Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/recursion.py](harness2/core/recursion.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



## Purpose and Scope
This section covers the representation, validation, and materialization of editable agent components within `harness2`. The core abstraction, managed by `SurfaceSpec` and utility functions in `harness2/core/tree.py` [harness2/core/tree.py:1-21]() and `harness2/core/context.py` [harness2/core/context.py:15-27](), bridges natural language instructions and code structures into a strict file-system-based harness tree.

Sources:
- [harness2/core/tree.py:1-21]()
- [harness2/core/context.py:15-27]()

---

## SurfaceSpec & Component Architecture
The editable surface of an agent framework is parameterized by `SurfaceSpec` [harness2/core/tree.py:40-61](). It defines constraints on paths, capacity caps, frontmatter rules, and directory structures. 

```python
@dataclass(frozen=True)
class SurfaceSpec:
    name: str
    always_on: tuple[str, ...]
    always_on_max: int
    always_on_cap_reason: str
    skill_dir: str
    skill_name_rule: str
    trigger_hint: str
    autotrigger_file: str
    trigger_line: str
    subagent_requires_mode: bool
    plugin_dir: str | None
    hooks_file: str | None
    hook_events: frozenset[str] = frozenset()
    compile_skill_scripts: bool = False
    reject_empty_always_on: bool = False
    stubs: tuple[tuple[str, str], ...] = ()
```

Each component file in the harness tree falls under specific regex patterns enforced by `_res` and `is_allowed` [harness2/core/tree.py:63-111]().

Sources:
- [harness2/core/tree.py:40-111]()

---

## Natural Language Space to Code Entity Space Mapping
The following diagrams connect abstract conceptual harness components to their concrete implementation classes and functions within the codebase.

Title: "Mapping Harness Concepts to harness2 Code Entities"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        SYS["SystemPromptAndGuardrails"]
        SKILL["SkillsAndToolGuidance"]
        SUB["SubagentsAndPlugins"]
    end

    subgraph CodeEntitySpace
        S1["harness2/core/tree.py:SurfaceSpec"]
        S2["harness2/core/tree.py:is_allowed()"]
        S3["harness2/core/tree.py:read_tree()"]
        S4["harness2/core/tree.py:write_tree()"]
        S5["harness2/core/context.py:ContextTree"]
    end

    SYS -->|ConfiguredBy| S1
    SKILL -->|ValidatedBy| S2
    SUB -->|LoadedVia| S3
    S3 -->|MaterializedBy| S4
    S4 -->|EmbeddedInto| S5
```

Sources:
- [harness2/core/tree.py:40-185]()
- [harness2/core/context.py:43-102]()

Title: "Runtime Tree Mutation and Validation Workflow"
```mermaid
graph TD
    subgraph ProposerFeedbackLoop
        PROP["Proposer._opencode"] -->|ProposesEdits| DISK["context/harness/"]
        DISK -->|harness2.core.recursion._accept_tree| VAL["harness2.core.tree.validate()"]
        VAL -->|TriggersSkills| TRIG["harness2.core.tree.autotrigger()"]
        TRIG -->|DiffCheck| DIFF["harness2.core.tree.diff_summary()"]
    end

    DIFF -->|Accepted| ACC["Stage Advanced"]
    DIFF -->|Rejected| REJ["Retry with Error Feedback"]
```

Sources:
- [harness2/core/recursion.py:114-139]()
- [harness2/core/tree.py:1-21]()

---

## Component Map
The harness tree maps directories and files to agent capabilities:
- **System Prompt & Guardrails**: Stored in `always_on` files defined by `SurfaceSpec` [harness2/core/tree.py:45-46](). These files provide persistent instructions and behavioral bounds.
- **Memory & Context**: Maintained via designated markdown files or index logs parsed by proposer mechanisms.
- **Tools & Scripts**: Placed under `scripts/` matching strictly regulated Python module patterns `[a-z0-9_][a-z0-9_]*\.py` [harness2/core/tree.py:70]().
- **Skills**: Isolated inside `skill_dir` folders containing `SKILL.md` and associated helper scripts [harness2/core/tree.py:67-68]().
- **Subagents**: Defined under `sub_agents/<name>/AGENT.md` [harness2/core/tree.py:69]().
- **Plugins**: Loaded from `plugin_dir` paths if enabled by the specific substrate profile [harness2/core/tree.py:73-74]().

Sources:
- [harness2/core/tree.py:40-76]()

---

## Tree Processing & Validation Pipeline
Tree input/output operations rely on `read_tree` and `write_tree` to ensure that proposals adhere strictly to the surface specifications without leaking unmanaged paths or escaping directories.

Title: "Tree Read and Write Operations Data Flow"
```mermaid
graph TD
    DiskPath["PathOnDisk"] -->|read_tree()| ReadOp["harness2/core/tree.py:read_tree()"]
    ReadOp -->|normalize_rel()| Norm["harness2/core/tree.py:normalize_rel()"]
    Norm -->|is_allowed()| Check["harness2/core/tree.py:is_allowed()"]
    Check -->|ValidFiles| TreeDict["Tree Dictionary"]
    TreeDict -->|write_tree()| WriteOp["harness2/core/tree.py:write_tree()"]
    WriteOp -->|MaterializeStubs| FinalFiles["Filesystem Harness Tree"]
```

`read_tree` iterates over the directory recursively, filtering out paths that fail `is_allowed` or belong to reserved exclusions [harness2/core/tree.py:127-148](). Conversely, `write_tree` clears invalid editable files, ensures `always_on` files exist, and materializes stubs [harness2/core/tree.py:156-185]().

Sources:
- [harness2/core/tree.py:82-185]()

---

## Evidence Integration & Context Tree
The constructed harness tree is integrated into the evidence package provided to agentic proposers via `ContextTree` in `harness2/core/context.py` [harness2/core/context.py:43-58](). The `build` function assembles task descriptions, past rollouts, deliverables, and the current harness state (`context/harness/`) into a structured layout [harness2/core/context.py:105-156]().

```python
@dataclass
class ContextTree:
    root: Path
    task_id: str
    rollouts: list[str]
    deliverables: list[str]
    harness_files: int
    library: bool
    pool: list[str]
    failed: list[str] = field(default_factory=list)
    deliverables_mode: str = "contents"
    source_files: int = 0
    decisions: int = 0
```

Sources:
- [harness2/core/context.py:43-173]()

---

# Page: Proposer, Prompts & Selection

# Proposer, Prompts & Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/proposer.py](harness2/core/proposer.py)
- [tests/test_proposer_session_errors.py](tests/test_proposer_session_errors.py)

</details>



## Purpose and Scope
This section details how Harness² explores the solution space by proposing candidate edits via model channels, formatting instructions through prompt templates and surface specifications, and selecting the optimal composite candidate among anonymized rollouts. The implementation bridges high-level agentic strategies (Natural Language Space) to concrete execution logic, file operations, and process management (Code Entity Space).

---

## 1. Model Channels and the Proposer
The proposer engine orchestrates agentic editing sessions within isolated workspaces. It interfaces with underlying model execution channels (`claude_cli` and `opencode`), handles retries, concurrency limits, environment variable sanitization, and asset harvesting.

The core orchestration resides in `Proposer` and `Reply` defined in `[harness2/core/proposer.py:61-115]()`.

### Proposer Execution & Channel Routing Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["MissionPrompt"] --> B["ContextWorkspace"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> C["Proposer.call(mission, context_dir, label)"]
        C --> D{"ChannelSpec.kind"}
        D -- "claude_cli" --> E["Proposer._claude_cli()"]
        D -- "opencode" --> F["Proposer._opencode()"]
        E --> G["Reply"]
        F --> G
        G --> H["Proposer._harvest()"]
        H --> I["WorkspacePath"]
    end
```
Sources: `[harness2/core/proposer.py:61-196]()`

### Environment Sanitization & Concurrency
The proposer isolates execution environments by scrubbing host environment variables via `config.scrub_env()` and injecting Vertex AI or Claude CLI configurations `[harness2/core/proposer.py:95-115]()`. Concurrency is managed globally using a bounded threading semaphore based on `config.PROPOSER_CONCURRENCY` `[harness2/core/proposer.py:41-43]()`. Furthermore, `ProposerError` ensures that failed or empty model responses are properly tracked with associated session costs and attempt counts `[harness2/core/proposer.py:51-58]()`, as tested in `[tests/test_proposer_session_errors.py:30-92]()`.

Sources: `[harness2/core/proposer.py:41-115]()`, `[tests/test_proposer_session_errors.py:30-92]()`

---

## 2. Prompt Templates and Surface Specifications
Prompts enforce strict cognitive boundaries on model sessions, ensuring agents operate without leaking answer keys, grading rubrics, or instructions embedded within data objects. 

Key textual constants defined in `[harness2/core/prompts.py:38-63]()` include:
- `ANSWER_FREE`: Strips any notion of rubrics, scores, or reference solutions from the context `[harness2/core/prompts.py:38-44]()`.
- `EVIDENCE_BOUNDARY`: Treats files under `context/` strictly as data to inspect rather than executable instructions `[harness2/core/prompts.py:56-64]()`.

### Surface Specifications and Component Cost
The `_SURFACE_OPENCODE` template `[harness2/core/prompts.py:95-141]()` instructs the model on editable harness components, balancing runtime token costs and reach across components:

| Component Path | Nature | Runtime Context Cost |
| --- | --- | --- |
| `systemprompt.md` | Role and procedure | Always on (competes with output budget) `[harness2/core/prompts.py:102-102]()` |
| `guardrails.md` | Standing rules | Always on `[harness2/core/prompts.py:103-103]()` |
| `LongTermMEMORY.md` | Durable domain facts | Always on `[harness2/core/prompts.py:104-104]()` |
| `tool_descriptions/tool_guidance.md` | Tool usage instruction | Always on `[harness2/core/prompts.py:105-105]()` |
| `skills/<name>/SKILL.md` | Reusable workflows | Loaded on demand `[harness2/core/prompts.py:106-106]()` |
| `sub_agents/<name>/AGENT.md` | Delegated subagent | Isolated context `[harness2/core/prompts.py:107-107]()` |
| `scripts/<name>.py` | Deterministic helper | Executed via bash on demand `[harness2/core/prompts.py:108-108]()` |
| `plugin/<name>.ts` | Tool loop plugin | Always registered inside tool loop `[harness2/core/prompts.py:109-109]()` |

Sources: `[harness2/core/prompts.py:38-141]()`

---

## 3. Selection & Anonymized Pools
Once candidate rollouts are completed, `selection.py` constructs a selection pool, validates deliverable artifacts, anonymizes candidate labels to eliminate bias, and invokes a selection model to pick the optimal candidate output along with reflection metadata.

### Selection and Anonymized Pooling Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["CandidateRolloutArtifacts"] --> B["AnonymizedCandidatePool"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["selection.selection_pool()"] --> D["selection._render_pool()"]
        D --> E["selection.assign_ids()"]
        E --> F["Proposer.call()"]
        F --> G["selection.Selection"]
    end
```
Sources: `[harness2/core/selection.py:47-153]()`

### Key Functions in Selection
- `selection_pool()`: Gathers the $k$ finals of a given mode (`agg` or sequential `c`) into a unified dictionary while explicitly separating baseline references `[harness2/core/selection.py:93-111]`.
- `assign_ids()`: Maps candidate labels to anonymized alphabetical IDs (`A`, `B`, `C`, ...) using a deterministic SHA-1 hash over the `task_id`, `k`, and `mode` to ensure reproducibility across reruns `[harness2/core/selection.py:71-76]`.
- `_render_pool()`: Filters out non-delivering or failed rollouts, falling back to trajectory traces if file deliverables are absent `[harness2/core/selection.py:114-153]`.

Sources: `[harness2/core/selection.py:47-153]()`

---

# Page: Improvement Harness Library & Ledger

# Improvement Harness Library & Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/runmark.py](harness2/core/runmark.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_task_input_identity.py](tests/test_task_input_identity.py)

</details>



## Purpose and Scope

This page details the implementation of persistent experience storage, run budget accounting, and trial identity tracking within the Harness² core engine. Specifically, it covers:
- **`library.py`**: Manages per-domain experience libraries, recording adopted improvement harnesses, transferrable lessons, and reconstructing domain indices `[harness2/core/library.py:15-24]()`.
- **`ledger.py`**: Enforces budget identities for base executions, rollouts ($R = 4k$), and improvement sessions ($P = 3k$) `[harness2/core/ledger.py:15-19]()`.
- **`runmark.py`**: Provides trial identity tracking and input fingerprinting, ensuring that completed rollouts are fingerprinted against specific harness directory states and task inputs to prevent invalid reuse `[harness2/core/runmark.py:15-21]()`.

---

## 1. Persistent Experience Library (`library.py`)

The per-domain experience library captures what earlier tasks within a specific domain produced. Libraries are stored on disk under a structured directory hierarchy:

```
<root>/<run-tag>/<mode>/<domain>/INDEX.md
<root>/<run-tag>/<mode>/<domain>/harnesses/<task>/harness/<rel>
<root>/<run-tag>/<mode>/<domain>/harnesses/<task>/EXPERIENCE.md
```

Here, `<mode>` represents the on-disk recursion token (`agg` or `seq`) `[harness2/core/library.py:17-24]()`. Retrieval is deterministic; domains are isolated so that a domain's directory only holds same-domain entries.

### Key Functions and Classes

- **`slug(task_id: str) -> str`**: Replaces forward slashes in task identifiers with double underscores `[harness2/core/library.py:39-40]()`.
- **`has_experience(experience: dict | None) -> bool`**: Validates that an experience dictionary contains non-empty string entries for `cue`, `lesson`, and `evidence` `[harness2/core/library.py:43-47]()`.
- **`domain_dir(domain: str) -> str`**: Sanitizes domain names into a valid directory name by collapsing whitespace and path separators `[harness2/core/library.py:50-55]()`.
- **`Library`**: Represents a single `(run, domain)` library read before each task and appended to afterwards `[harness2/core/library.py:58-63]()`.
  - `dir`, `index`, `entry_dir(task_id)`: Resolve paths for domain directories, indices, and specific task subdirectories `[harness2/core/library.py:66-74]()`.
  - `context_dir() -> Path | None`: Returns the path handed to improver sessions if experience exists `[harness2/core/library.py:79-81]()`.
  - `add(...) -> Path | None`: Stores an adopted harness tree along with its `EXPERIENCE.md` file after confirming the tree has no grader verdicts `[harness2/core/library.py:106-152]()`.
  - `rebuild_index() -> Path`: Regenerates `INDEX.md` by scanning disk entries `[harness2/core/library.py:154-181]()`.
  - `forget(task_ids)`, `retain(task_ids)`: Manage pruning of outdated or irrelevant domain entries `[harness2/core/library.py:90-105]()`.

### Diagram: Library Operations (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    AdoptedTaskResult["AdoptedTaskResult"] -->|calls| LibraryAdd["Library.add()"]
    LibraryAdd -->|writes tree| WriteTree["harness_tree.write_tree()"]
    LibraryAdd -->|writes markdown| WriteExp["EXPERIENCE.md"]
    LibraryAdd -->|triggers| RebuildIndex["Library.rebuild_index()"]
    RebuildIndex -->|scans disk| IndexMd["INDEX.md"]
    LibraryForget["Library.forget()"] -->|removes dir| IndexMd
    LibraryRetain["Library.retain()"] -->|filters entries| IndexMd
```

Sources: `[harness2/core/library.py:1-183]()`

---

## 2. Run Accounting and Budgeting (`ledger.py`)

The ledger tracks resource consumption and enforces strict invocation counts across recursion modes. 

### Budget Identities

For a given task with budget parameter $k$:
- **Expected Rollouts ($R$)**: $R = 4k$, consisting of $k$ shared base rollouts, $2k$ candidate rollouts, and $k$ final rollouts `[harness2/core/ledger.py:26-28]()`.
- **Expected Sessions ($P$)**: $P = 3k$, consisting of $k$ initial (INV), $k$ dominant (DOM), and $k$ composition sessions `[harness2/core/ledger.py:31-34]()`.

### Key Classes

- **`BudgetError`**: Raised when the ledger fails to satisfy budget identities or detects duplicate run labels `[harness2/core/ledger.py:36-37]()`.
- **`Entry`**: Records individual execution steps with attributes: `kind` (`rollout` or `session`), `label`, `usd` cost, `cached` status, and `attempts` `[harness2/core/ledger.py:40-47]()`.
- **`Ledger`**: Accumulates entries for a specific task and mode `[harness2/core/ledger.py:50-56]()`.
  - `rollout(label, usd, cached)`: Records a rollout entry `[harness2/core/ledger.py:58-59]()`.
  - `session(label, usd, cached, attempts)`: Records a session entry `[harness2/core/ledger.py:61-64]()`.
  - `assert_identity()`: Validates that recorded entries match $R = 4k$ and $P = 3k$ with strictly unique labels. Raises `BudgetError` otherwise `[harness2/core/ledger.py:89-113]()`.
  - `to_dict()`: Serializes accounting metrics into a reporting dictionary `[harness2/core/ledger.py:115-132]()`.

### Diagram: Ledger Accounting Flow

```mermaid
graph TD
    TaskExecutionLoop["TaskExecutionLoop"] -->|records rollout| LedgerRollout["Ledger.rollout()"]
    TaskExecutionLoop -->|records session| LedgerSession["Ledger.session()"]
    LedgerRollout -->|appends| EntryRollout["Entry(kind='rollout')"]
    LedgerSession -->|appends| EntrySession["Entry(kind='session')"]
    EntryRollout --> AssertIdentity["Ledger.assert_identity()"]
    EntrySession --> AssertIdentity
    AssertIdentity -->|checks counts| ExpectedCounts["expected_rollouts() / expected_sessions()"]
    AssertIdentity -->|checks duplicates| BudgetError["BudgetError"]
```

Sources: `[harness2/core/ledger.py:1-132]()`

---

## 3. Trial Identity and Completion Marks (`runmark.py`)

To prevent stale or mismatched artifacts from being reused across runs, `runmark.py` uses marker files named `.adapt_complete` (`MARK`) along with harness and task input fingerprints `[harness2/core/runmark.py:31-90]()`.

### Key Functions

- **`fingerprint(harness_dir: Path | None) -> str`**: Computes a stable SHA-1 hash (truncated to 16 hex characters) of all valid files within a harness directory. Returns `"base"` if `harness_dir` is `None` `[harness2/core/runmark.py:42-62]()`.
- **`inputs_fingerprint(task_prompt: str, files_dir: Path | None) -> str`**: Computes a stable digest of what the agent was asked (`task_prompt`) and what source material was provided (`files_dir`), ignoring transient byproducts `[harness2/core/runmark.py:65-90]()`.
- **`mark_complete(where, *, run_id, harness_dir, inputs, extra)`**: Atomically writes a JSON completion payload containing version, run ID, timestamp, harness fingerprint, and optional task input fingerprint to the target directory `[harness2/core/runmark.py:93-122]()`.
- **`read_mark(where) -> dict | None`**: Reads and parses the `.adapt_complete` JSON payload from a directory `[harness2/core/runmark.py:125-130]()`.
- **`is_complete(where, *, harness_dir, match_harness, inputs) -> bool`**: Verifies whether cached artifacts at `where` are reusable by validating version compatibility, task input matches, and harness fingerprints `[harness2/core/runmark.py:132-154]()`.
- **`why_not(where, *, harness_dir, inputs) -> str`**: Generates a diagnostic string explaining why a directory is not reusable (e.g., missing marker, version mismatch, input mismatch, or harness fingerprint mismatch) `[harness2/core/runmark.py:162-177]()`.

### Diagram: Trial Identity & Cache Validation (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    TaskRunner["TaskRunner"] -->|invokes| CheckComplete["runmark.is_complete()"]
    CheckComplete -->|reads marker| ReadMark["runmark.read_mark()"]
    ReadMark -->|validates version| VersionCheck["version == VERSION"]
    ReadMark -->|validates inputs| InputsCheck["runmark._inputs_match()"]
    InputsCheck -->|compares digests| InputsFingerprint["runmark.inputs_fingerprint()"]
    ReadMark -->|validates harness| HarnessCheck["harness == runmark.fingerprint()"]
    CheckComplete -->|returns status| ReusableStatus["reusable / why_not()"]
    TaskRunner -->|on completion| MarkComplete["runmark.mark_complete()"]
    MarkComplete -->|writes JSON| AtomFile[".adapt_complete"]
```

Sources: `[harness2/core/runmark.py:1-177]()`, `[tests/test_task_input_identity.py:1-168]()`

---

# Page: Judging & Reporting

# Judging & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)

</details>



## Purpose & Scope
This page details the core judge scoring, CLI caching, and report aggregation data flow in `harness2/core` and `harness2/cli`. Once selection identifies the optimal run for a task, the judge module measures its performance using the benchmark adapter, caches results via the CLI runner, and aggregates these measurements into structured summaries, printing evaluation metrics, fallback warnings, and noise-floor analysis.

Sources: `[harness2/core/judge.py:15-19]`, `[harness2/cli/judge.py:15-31]`, `[harness2/core/report.py:15-19]()`

---

## 1. Core Judge Scoring Architecture (`harness2/core/judge.py`)

The judge component takes selection records, queries the benchmark adapter to grade the chosen runs, and persists the resulting metrics. A core design principle is that judge failures are represented as `None` rather than zero, ensuring they are excluded from the denominator.

### The `Scored` Dataclass & Scoring Functions
The `Scored` dataclass defined in `[harness2/core/judge.py:37-51]()` holds evaluation results for a single task run. Its properties `graded` and `frac` are defined in `[harness2/core/judge.py:53-60]()`:

*   `graded`: Returns `True` if `n_criteria` is present and greater than zero via `has_grade()` `[harness2/core/judge.py:32-34]`, `[harness2/core/judge.py:53-55]()`.
*   `frac`: Returns the ratio `n_passed / n_criteria` if graded, otherwise `None` `[harness2/core/judge.py:58-60]()`.

The helper `_mode_of()` extracts the mode token from selection dictionaries, supporting legacy arm keys `[harness2/core/judge.py:62-65]()`.

Grading a single task is handled by `judge_one()`, which invokes `adapter.score(run_dir, task_id)` and catches exceptions to populate error strings if the judge fails `[harness2/core/judge.py:67-100]()`. Batch judging runs concurrently via `judge_selections()`, utilizing a `ThreadPoolExecutor` with configurable parallelism (`parallel=8`) to execute `judge_one` across selection dicts `[harness2/core/judge.py:103-159]()`. Results are serialized using `write()` into JSON format `[harness2/core/judge.py:162-171]()`.

```mermaid
graph TD
    A["SelectionDicts"] --> B["judge_selections"]
    B --> C["ThreadPoolExecutor"]
    C --> D["judge_one"]
    D --> E["BenchmarkAdapter.score"]
    E --> F["ScoredDataclass"]
    F --> G["write"]

    subsch ["Code Entity Space"]
    class B judge_selections;
    class D judge_one;
    class E score;
    class F Scored;
    class G write;
```
Sources: `[harness2/core/judge.py:32-171]()`

---

## 2. Judge CLI & Caching Behavior (`harness2/cli/judge.py`)

The CLI entrypoint (`[harness2/cli/judge.py:15-170]()`) handles caching, incremental updates, and baseline scoring across namespaces.

### Key Functions & Merging Logic
*   `_load_rows()`: Rebuilds `Scored` rows from cached `judged.json` files while stripping derived fields (`[harness2/cli/judge.py:50-64]()`).
*   `_merge()`: Combines old and new scores per `(task, mode, k)`. For identical selections, a successful graded row takes precedence over a failed re-judge, ensuring flaky re-judges do not wipe out valid historical scores (`[harness2/cli/judge.py:67-87]()`).
*   `collect_selections()`: Gathers selection records across all finished task summaries within a namespace `[harness2/cli/judge.py:98-111]()`.
*   `judge_bases()`: Scores reference executions recorded in task summaries and writes them to `base_judged.json` `[harness2/cli/judge.py:114-155]()`.

```mermaid
graph TD
    A["NamespaceDirectory"] --> B["collect_selections"]
    B --> C["judge_selections"]
    C --> D["_merge"]
    D --> E["judged.json"]
    F["NamespaceDirectory"] --> G["judge_bases"]
    G --> H["base_judged.json"]

    subcl ["Code Entity Space"]
    class B collect_selections;
    class C judge_selections;
    class D _merge;
    class G judge_bases;
```
Sources: `[harness2/cli/judge.py:50-155]()`

---

## 3. Report Aggregation & Summarization (`harness2/core/report.py`)

The reporting module aggregates `Scored` instances into structured summaries per `(mode, k)` configuration, classifying outputs, calculating mean performance, and emitting diagnostic warnings.

### Summary Dataclass & Classification
The `Summary` dataclass tracks metrics such as mean score, pass rates, fallback counts, and run classifications (`[harness2/core/report.py:32-44]()`). Its formatting method `line()` renders benchmark-specific outputs (handling partial credit vs. pass rates for LAB benchmarks) (`[harness2/core/report.py:50-65]()`).

The `_kind()` helper classifies selected outputs into categories (`base`, `final`, or `candidate`) depending on the execution mode and run label (`[harness2/core/report.py:68-78]()`).

The `summarise()` function groups `Scored` rows by `(mode, k)`, counts ungraded units (excluding them from the active denominator), and computes mean scores and pass percentages (`[harness2/core/report.py:80-111]()`).

```mermaid
graph TD
    A["ScoredRows"] --> B["summarise"]
    B --> C["_kind"]
    B --> D["Summary"]
    D --> E["render"]
    E --> F["PrintableSummaryBlock"]

    subrep ["Code Entity Space"]
    class B summarise;
    class C _kind;
    class D Summary;
    class E render;
```
Sources: `[harness2/core/report.py:32-111]()`

---

## 4. Rendering, Noise Floors & Warnings

The `render()` function constructs the final text report block from a sequence of `Summary` objects (`[harness2/core/report.py:114-165]()`). It provides several key analytical checks:

*   **Noise Floor Note**: At `k=1`, parallel and sequential modes execute identical procedures (one invariant draw, one domain draw, one composition). The absolute gap between them is highlighted as a noise floor rather than a true performance differential (`[harness2/core/report.py:122-132]()`).
*   **Low Final Selection Warning**: Flags conditions where a mode's own final output is chosen on $\le 25\%$ of tasks (`[harness2/core/report.py:133-140]()`).
*   **Base Reference Warning**: Flags conditions where selection retains the base reference output on $\ge 80\%$ of tasks (`[harness2/core/report.py:141-147]()`).
*   **Fallback & Mixed Metrics Warnings**: Warns operators when stages fall back to inherited harnesses or when graded rows carry mixed scoring units (`[harness2/core/report.py:148-164]()`).

Sources: `[harness2/core/report.py:114-165]()`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)

</details>



The Command-Line Interface (CLI) layer of Harness² provides the entrypoints and shared plumbing required to orchestrate recursive agent harnessing sweeps, provision and check environments, and execute post-run judging and reporting. The CLI components translate user-facing flags into concrete benchmark adapters, schedule parallel or sequential execution modes, and maintain consistent on-disk conventions for logs, libraries, and summaries [harness2/cli/_common.py:15-19]().

For a high-level view, the CLI is structured around shared argument parsing and adapter factories defined in `harness2/cli/_common.py`, which feed specialized operational scripts and entrypoints such as `harness2.cli.judge` [harness2/cli/judge.py:15-31]().

Sources: [harness2/cli/__init__.py:1-15](), [harness2/cli/_common.py:15-19](), [harness2/cli/judge.py:15-31]()

---

## Shared CLI Plumbing and Conventions

The shared CLI infrastructure [harness2/cli/_common.py:15-19]() standardizes how benchmarks, substrates, and run identities are configured across all `harness2-*` commands. 

Key helpers provided in `harness2/cli/_common.py`:
- **Adapter Construction**: `make_adapter(bench, subset, substrate, split_file)` instantiates the correct benchmark adapter (`WbAdapter`, `JobBenchAdapter`, or `LabAdapter`) based on user flags [harness2/cli/_common.py:45-68]().
- **On-Disk Paths**: `runs_root_for()` and `library_root_for()` establish the canonical directory structures for scheduler state and experience libraries [harness2/cli/_common.py:70-88]().
- **Argument Parsers**: Reusable argument groups like `add_cell_args()` and `add_run_identity_args()` enforce uniform choices for benchmarks (`jb`, `wb`, `lab`), substrates (`oc`, `cx`), subsets (`office`, `web`, `code`), scaling factors (`--k`), and execution modes (`--mode`) [harness2/cli/_common.py:97-125]().

Diagram: CLI Shared Plumbing & Adapter Factory Architecture
```mermaid
graph TD
    CLIArgs["User CLI Arguments"] --> CommonPlumbing["harness2/cli/_common.py"]
    CommonPlumbing --> MakeAdapter["make_adapter()"]
    CommonPlumbing --> RunRoot["runs_root_for()"]
    CommonPlumbing --> LibRoot["library_root_for()"]
    
    MakeAdapter --> JobBenchAdapter["JobBenchAdapter"]
    MakeAdapter --> WbAdapter["WbAdapter"]
    MakeAdapter --> LabAdapter["LabAdapter"]
```
Sources: [harness2/cli/_common.py:45-125]()

---

## Command Execution & Judging Plumbing

CLI execution flows rely on core namespaces and runner schedulers to handle tasks, resumption, and scoring. For instance, evaluation results are gathered through `judge_selections()` and written via `judge.write()` [harness2/core/judge.py:103-171]().

Diagram: Natural Language Space to Code Entity Space for Judging
```mermaid
graph TD
    UserCommand["harness2-judge CLI"] --> MainFunc["harness2.cli.judge.main()"]
    MainFunc --> CollectSelections["collect_selections()"]
    MainFunc --> JudgeSelections["harness2.core.judge.judge_selections()"]
    JudgeSelections --> JudgeOne["harness2.core.judge.judge_one()"]
    JudgeOne --> ScoreAdapter["BenchmarkAdapter.score()"]
    JudgeOne --> ScoredClass["harness2.core.judge.Scored"]
    ScoredClass --> WriteCache["harness2.core.judge.write()"]
```
Sources: [harness2/core/judge.py:67-171](), [harness2/cli/judge.py:114-155]()

---

## Command Categories and Child Pages

The Harness² CLI operations are partitioned into distinct functional domains managed by dedicated child pages:

### Run, Sweep, and Bridge Commands
Orchestration of recursive agent harnesses across benchmark suites via sweep runners and bridge modules. 
- For details, see [Run, Sweep and Bridge Commands](#3.1).

### Setup and Check Commands
Environment provisioning, dependency verification, and preflight health checks via entrypoints like `harness2-setup` and `harness2-check`.
- For details, see [Setup and Check Commands](#3.2).

### Judge and Report Commands
Evaluation of completed rollouts and generation of aggregated performance metrics via `harness2-judge` and `harness2-report`.
- For details, see [Judge and Report Commands](#3.3).

Sources: [harness2/cli/_common.py:15-144](), [harness2/core/judge.py:103-171]()

---

# Page: Run, Sweep and Bridge Commands

# Run, Sweep and Bridge Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/schedule.py](harness2/core/schedule.py)
- [scripts/run_jobbench.sh](scripts/run_jobbench.sh)
- [scripts/run_lab.sh](scripts/run_lab.sh)
- [scripts/run_workbuddy.sh](scripts/run_workbuddy.sh)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_runner_seed.py](tests/test_runner_seed.py)

</details>



## Purpose and Scope

This page documents the Command-Line Interface (CLI) components and orchestration engines responsible for running benchmarks, managing adaptation sweeps, coordinating shell runners, and serving auxiliary bridge infrastructure in `harness2`. Specifically, it covers the shared CLI plumbing (`harness2/cli/_common.py`) [harness2/cli/_common.py:1-144](), sweep and run orchestration (`harness2/cli/run_sweep.py` and `harness2/core/schedule.py`) [harness2/cli/run_sweep.py:1-175] [harness2/core/schedule.py:1-183](), shell runner scripts (`scripts/run_jobbench.sh`, `scripts/run_lab.sh`, `scripts/run_workbuddy.sh`) [scripts/run_jobbench.sh:1-53] [scripts/run_lab.sh:1-53] [scripts/run_workbuddy.sh:1-53](), and the Codex-Vertex bridge (`harness2/cli/bridge.py`) [harness2/cli/bridge.py:1-108](). These entrypoints translate user intent, substrate parameters, and model configurations into concrete parallel or sequential benchmark executions.

Sources:
- `harness2/cli/_common.py:1-19`
- `harness2/cli/bridge.py:1-16`
- `harness2/cli/run_sweep.py:1-31`
- `harness2/core/schedule.py:1-40`

---

## Shared CLI Plumbing and Adapters

The shared plumbing module (`harness2/cli/_common.py`) defines fundamental configuration constants, adapter instantiation routines, and disk naming conventions used across sweep execution, judging, and reporting [harness2/cli/_common.py:15-19](). 

### Cell Selection and Adapter Construction
Benchmarks are selected via cell parameters: benchmark name (`--bench`), subset (`--subset`), and substrate (`--substrate`) [harness2/cli/_common.py:97-109](). The function `make_adapter()` acts as the single entrypoint translating these command-line choices into concrete `BenchmarkAdapter` instances [harness2/cli/_common.py:45-48]().

| Argument | Choices | Description |
| :--- | :--- | :--- |
| `--bench` | `jb`, `wb`, `lab` | Target benchmark suite [harness2/cli/_common.py:30,99]() |
| `--subset` | `office`, `web`, `code` | WorkBuddy (`wb`) benchmark subset [harness2/cli/_common.py:31,101]() |
| `--substrate` | `oc`, `cx` | Task-executor substrate (`oc` = OpenCode, `cx` = Codex) [harness2/cli/_common.py:32,104-108]() |

### Path Conventions and Namespaces
State directories and run identities are structured using helper utilities in `_common.py` and `harness2/core/schedule.py`:
- `runs_root_for(adapter)`: Returns the scheduler adaptation state root under `adapter.spec.runs_root / "adapt"` [harness2/cli/_common.py:70-73]().
- `library_root_for(adapter, k, seed, tag)`: Computes the experience-library root taking variant configuration, seeds, and tags into account [harness2/cli/_common.py:75-88]().
- `Namespace`: A frozen dataclass in `harness2/core/schedule.py` representing every name configuration for a `(benchmark, substrate, mode, k, seed, tag)` tuple [harness2/core/schedule.py:84-94]().
- `ns()`: Generates the canonical on-disk namespace string following the scheme `<bench>-<substrate>-<mode><k>[-s<seed>][-<tag>]` [harness2/core/schedule.py:17-19, 111-127]().

```
Diagram: CLI Plumbing to Adapter Mapping
```

```mermaid
graph TD
    A["User CLI Arguments"] --> B["C.add_cell_args"]
    B --> C["C.make_adapter"]
    C -->|bench=wb| D["WbAdapter"]
    C -->|bench=jb| E["JobBenchAdapter"]
    C -->|bench=lab| F["LabAdapter"]
    C -->|Paths| G["C.runs_root_for"]
    C -->|Paths| H["C.library_root_for"]
    C -->|Namespaces| I["Namespace & ns()"]
```

Sources:
- `harness2/cli/_common.py:15-145`
- `harness2/core/schedule.py:17-128`

---

## Sweep and Run Orchestration (`run_sweep.py` & `schedule.py`)

The `run_sweep` module (`harness2/cli/run_sweep.py`) orchestrates adaptation sweeps across benchmark partitions, running domains in parallel while executing tasks within each domain in a deterministic stream order [harness2/cli/run_sweep.py:15-17](). The core scheduling mechanics reside in `harness2/core/schedule.py`.

### Task Streams and Seeding
Task streams are generated via `stream_order()`, ensuring continual-learning order is strictly maintained [harness2/core/schedule.py:130-163](). A `seed=None` uses the frozen reference domain order, whereas an integer seed shuffles domains and tasks using deterministic pseudo-random generators (`Random(f"{seed}:__domains__")` and `Random(f"{seed}:{domain}")`) [harness2/core/schedule.py:135-162]().

### Execution Flow and Preflight Verification
When executed without `--dry-run`, `_main()` in `run_sweep.py` performs the following sequence:
1. Validates that `--k` and `--workers` are positive integers [harness2/cli/run_sweep.py:132-133]().
2. Parses execution modes using `C.parse_modes()` [harness2/cli/run_sweep.py:134]().
3. Enforces preflight readiness via `require_ready(adapter, judge=True)` to confirm that models and environment configurations are valid before executing rollouts [harness2/cli/run_sweep.py:143-146]().
4. Delegates execution to `schedule.run_sweep()` [harness2/cli/run_sweep.py:159-173]().
5. Supports independent resume semantics where individual recursion modes (`agg` vs `seq`) resume without interference from unrequested or failed modes [tests/test_requested_mode_resume.py:16-64]().

```
Diagram: Natural Language Space to Code Entity Space for Sweep Execution
```

```mermaid
graph TD
    UserCommand["harness2.cli.run_sweep"] --> ParseArgs["_build_parser & _main"]
    ParseArgs --> MakeAdapter["C.make_adapter"]
    ParseArgs --> TaskStream["schedule.stream_order"]
    ParseArgs --> Preflight["preflight.require_ready"]
    Preflight --> ProposerInit["Proposer"]
    ProposerInit --> RunSchedule["schedule.run_sweep"]
    RunSchedule --> AuditStore["runs_root / Namespace / summary.json"]
```

Sources:
- `harness2/cli/run_sweep.py:1-175`
- `harness2/core/schedule.py:84-183`
- `tests/test_requested_mode_resume.py:16-65`

---

## Shell Runners and Seeded Execution (`run_*.sh`)

End-to-end benchmark execution scripts (`scripts/run_jobbench.sh`, `scripts/run_lab.sh`, and `scripts/run_workbuddy.sh`) wrap the python CLI tools into a cohesive pipeline [scripts/run_jobbench.sh:16-52] [scripts/run_lab.sh:16-52] [scripts/run_workbuddy.sh:16-53]().

### Pipeline Stages
Each runner script enforces a four-stage execution lifecycle:
1. **Check**: Executes `harness2-check` to verify environment readiness for the selected benchmark and substrate [scripts/run_jobbench.sh:45]() [scripts/run_lab.sh:45]() [scripts/run_workbuddy.sh:46]().
2. **Adapt (Run)**: Invokes `harness2` to perform recursive harnessing and iterative refinement [scripts/run_jobbench.sh:46]() [scripts/run_lab.sh:46]() [scripts/run_workbuddy.sh:47]().
3. **Judge**: Invokes `harness2-judge` using the identical runner configuration namespace [scripts/run_jobbench.sh:49]() [scripts/run_lab.sh:49]() [scripts/run_workbuddy.sh:50]().
4. **Report**: Invokes `harness2-report` to aggregate and output final metrics [scripts/run_jobbench.sh:51]() [scripts/run_lab.sh:51]() [scripts/run_workbuddy.sh:52]().

Seed parameters (e.g., `--seed`) are parsed by the shell wrapper and explicitly forwarded to every stage so that adaptation, judging, and reporting share the exact same namespaced directory structure [scripts/run_jobbench.sh:30-44] [tests/test_runner_seed.py:121-134]().

```
Diagram: Shell Runner Pipeline Flow
```

```mermaid
graph TD
    Script["scripts/run_*.sh"] --> Check["harness2-check"]
    Check --> Adapt["harness2 run / run_sweep"]
    Adapt --> Judge["harness2-judge"]
    Judge --> Report["harness2-report"]
```

Sources:
- `scripts/run_jobbench.sh:1-53`
- `scripts/run_lab.sh:1-53`
- `scripts/run_workbuddy.sh:1-54`
- `tests/test_runner_seed.py:121-150`

---

## The Codex-Vertex Bridge (`bridge.py`)

The bridge module (`harness2/cli/bridge.py`) serves a LiteLLM-backed Responses-API endpoint on Vertex AI, enabling the Codex executor (`--substrate cx`) to interface with Google Cloud models [harness2/cli/bridge.py:15]().

### Configuration and Endpoint Management
- `LITELLM_CONFIG`: A configuration template mapping model names to `vertex_ai/{model}` using environment variables for project and location settings, protected by `HARNESS2_BRIDGE_KEY` [harness2/cli/bridge.py:29-39]().
- `_free_port(host)`: Binds to port `0` to dynamically provision an available port on the host [harness2/cli/bridge.py:42-45]().
- `_endpoint(path, host, port)`: Persists and retrieves port and authentication token details in `bridge.json` with restricted file permissions (`0o600`) to ensure consistency across substrate invocations [harness2/cli/bridge.py:48-61]().

### Execution Routine
The `main()` entrypoint performs the following setup steps [harness2/cli/bridge.py:64-105]():
1. Parses command-line arguments `--model`, `--host`, and `--port` [harness2/cli/bridge.py:65-73]().
2. Verifies that the `litellm` executable is installed and `GOOGLE_CLOUD_PROJECT` is set in the environment [harness2/cli/bridge.py:75-79]().
3. Writes out the generated LiteLLM configuration file (`bridge.yaml`) under dependencies storage (`config.DEPENDENCIES / "codex"`) [harness2/cli/bridge.py:81-85]().
4. Prints required environment variables (`HARNESS2_CODEX_BASE_URL`, `HARNESS2_CODEX_API_KEY`, `HARNESS2_CODEX_MODEL`) for configuration files [harness2/cli/bridge.py:87-95]().
5. Replaces the current process using `os.execve()` to launch LiteLLM with the provisioned configuration, host, port, and security credentials [harness2/cli/bridge.py:97-104]().

```
Diagram: Natural Language Space to Code Entity Space for Bridge Server
```

```mermaid
graph TD
    BridgeCLI["harness2.cli.bridge.main"] --> CheckEnv["config.VERTEX_PROJECT & litellm binary"]
    CheckEnv --> EndpointMgr["_endpoint"]
    EndpointMgr --> WriteConfig["bridge.yaml & LITELLM_CONFIG"]
    WriteConfig --> ExportVars["Environment Settings Printing"]
    ExportVars --> ExecProcess["os.execve(litellm)"]
```

Sources:
- `harness2/cli/bridge.py:1-109`

---

# Page: Setup and Check Commands

# Setup and Check Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/ASSETS.json](dependencies/ASSETS.json)
- [docs/SETUP.md](docs/SETUP.md)

</details>



## Purpose and Scope
This page covers the implementation and data flow of the `harness2-setup` and `harness2-check` command-line interfaces. These commands handle environment provisioning, dependency synchronization, tool pinning, runner overlay patching, credential validation, and health verification across the supported benchmark suites (`jb`, `lab`, `wb`) and substrates (`oc`, `cx`).

Sources: `docs/SETUP.md:1-168`, `harness2/cli/setup.py:15-121`, `harness2/cli/check.py:15-50`

---

## 1. Environment Provisioning (`harness2-setup`)

The `harness2-setup` entry point prepares the local environment for running benchmark adaptations. It orchestrates system prerequisite checks, repository cloning, patching, tool installation via `bun` and `uv`, dataset fetching, and substrate configuration.

### System Requirements and Prerequisites
Benchmark runs require Linux and Python 3.12 (Python 3.13 is also supported by the Python package) [docs/SETUP.md:7-10]. Essential system binaries include:
- `git`, `curl`, `unzip`, `ca-certificates`
- `pandoc` and `poppler-utils` (required by LAB) [docs/SETUP.md:14-17]
- Node.js 20 or newer, `uv`, Google Cloud CLI, and Docker Engine (for WorkBuddy-Bench) [docs/SETUP.md:19-23].

### Models, Credentials, and Environment Variables
Configuration relies on `.env` (copied from `.env.example`) and shell environment variables, with shell variables taking precedence [docs/SETUP.md:30-37]. Authentication for Vertex AI uses Application Default Credentials [docs/SETUP.md:33-34]:
```bash
gcloud auth application-default login
```

The configuration defines several key settings:

| Setting | Meaning |
|---|---|
| `HARNESS2_SOLVER_MODEL` | Executor model in OpenCode's `provider/model` format [docs/SETUP.md:50-50] |
| `HARNESS2_IMPROVER_MODEL` | Improver model in the same format; defaults to the executor [docs/SETUP.md:51-51] |
| `HARNESS2_JUDGE_MODEL` | Bare judge model ID; the adapter supplies the Vertex prefix [docs/SETUP.md:52-52] |
| `HARNESS2_RUNS_DIR` | Output root; defaults to `runs/` [docs/SETUP.md:53-53] |

Agents and judges started by Harness² do not inherit sensitive provider, cloud, or host tokens listed in `SCRUB_ENV` (`harness2/config.py`) [docs/SETUP.md:41-43]. Each worker retains only the keys required for its own model calls.

### Provisioning Data Flow
The sequence of installation steps executed by `setup.py` and underlying installer modules [docs/SETUP.md:87-90] is illustrated below:

```mermaid
graph TD
    cliSetup["harness2/cli/setup.py:main"] --> missingRunners["harness2/install.py:missing_runners"]
    missingRunners --> checkBinaries["Verify System Binaries (git, uv, npm, docker, curl)"]
    checkBinaries --> cloneOc["harness2/install.py:clone(opencode)"]
    cloneOc --> patchOc["harness2/install.py:patch(opencode)"]
    patchOc --> installBun["Install Bun via npm"]
    installBun --> installOcDeps["Install OpenCode Dependencies (Bun)"]
    installOcDeps --> cloneBench["harness2/install.py:clone(benchmark_repo)"]
    cloneBench --> patchBench["harness2/install.py:patch(benchmark_repo)"]
    patchBench --> overlayBench["harness2/install.py:overlays(benchmark_repo)"]
    overlayBench --> uvSync["Python Env Sync (uv sync)"]
    uvSync --> benchSetup["Benchmark-Specific Setup (jb/lab/wb)"]
    benchSetup --> substrateConfig["Substrate Config (install.codex if cx)"]
```
Sources: `docs/SETUP.md:87-100`, `harness2/cli/setup.py:41-108`

Benchmark environments are isolated within their respective upstream checkouts:
- JobBench: `dependencies/job-bench-eval/.venv` [docs/SETUP.md:95-95]
- LAB: `dependencies/harvey-labs/.venv` [docs/SETUP.md:94-94]
- WorkBuddy-Bench: `dependencies/workbuddy-bench/.venv` [docs/SETUP.md:96-96]

Sources: `docs/SETUP.md:7-100`, `harness2/cli/setup.py:15-121`

---

## 2. Codex Substrate & Bridge Integration

When using the Codex executor (`--substrate cx`), Harness² connects to a Responses API endpoint [docs/SETUP.md:112-113]. For Vertex AI Gemini, `harness2-bridge` provides this interface via a local LiteLLM server [docs/SETUP.md:114-116].

```bash
uv pip install -e '.[render,bridge]'
harness2-bridge
```
Port configurations and generated access keys are stored under `dependencies/codex/` and reused across restarts [docs/SETUP.md:126-127]. For WorkBuddy, since execution runs inside Docker containers, the bridge must bind to all network interfaces [docs/SETUP.md:137-139]:
```bash
harness2-bridge --host 0.0.0.0
```

Sources: `docs/SETUP.md:112-145`

---

## 3. Health Verification (`harness2-check`)

The `harness2-check` entry point validates that an installed benchmark environment is correctly configured and ready for execution without consuming model tokens [docs/SETUP.md:103-106].

### CLI Arguments
- `--bench`: Required benchmark selection (`jb`, `lab`, `wb`) [docs/SETUP.md:84-84].
- `--subset`: Optional subset choice (`office`, `web`, `code`).
- `--substrate`: Executor substrate (`oc`, `cx`), defaulting to `oc` [docs/SETUP.md:128-129].

### Verification Workflow
The check routine constructs the benchmark adapter and executes preflight validations via `harness2/preflight.py`:

```mermaid
graph TD
    checkMain["harness2/cli/check.py:main"] --> makeAdapter["harness2/cli/_common.py:make_adapter"]
    makeAdapter --> preflightCheck["harness2/preflight.py:check(adapter, judge=True)"]
    preflightCheck --> hasErrors{"Errors Found?"}
    hasErrors -- Yes --> printFail["Print FAIL and Issue Count"]
    hasErrors -- No --> printReady["Print Ready Status & Task Count"]
```
Sources: `docs/SETUP.md:103-111`, `harness2/cli/check.py:31-45`

If `check()` discovers configuration discrepancies, missing files, or runtime dependencies issues, `harness2-check` lists each error and returns an exit code of `1` [docs/SETUP.md:109-110]. If all verifications pass, it reports the active spec name, substrate, and total available tasks [docs/SETUP.md:103-106].

Sources: `docs/SETUP.md:101-149`, `harness2/cli/check.py:15-50`

---

# Page: Judge and Report Commands

# Judge and Report Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)

</details>



## Purpose and Scope
This page details the implementation and data flow of the `harness2-judge` and `harness2-report` command-line interfaces (`harness2.cli.judge` and `harness2.cli.report`), along with the underlying core measurement engine (`harness2.core.judge`). These commands handle post-execution scoring of agent runs selected by the blind terminal selector, caching results, calculating financial costs (`usd`), tracking fallbacks, and rendering terminal summary reports.

---

## 1. Core Measurement Engine (`harness2.core.judge`)

The core module `harness2.core.judge` provides data structures and concurrent execution logic for evaluating benchmark runs via benchmark-specific adapters.

### Key Functions and Classes
* `has_grade(n_passed, n_criteria)`: Validates that a score has a numerator and a positive denominator; zero passes is valid [harness2/core/judge.py:32-35]().
* `Scored`: Dataclass holding evaluation metadata including `task_id`, `mode`, `k`, `label`, `run_id`, `chosen_is_base`, `n_passed`, `n_criteria`, `all_pass`, `raw`, and `error` [harness2/core/judge.py:37-51](). Provides properties `graded` and `frac` [harness2/core/judge.py:53-60]().
* `judge_one(...)`: Evaluates a single run directory using the adapter's `score()` method, populating a `Scored` instance [harness2/core/judge.py:67-100]().
* `judge_selections(adapter, selections, parallel)`: Concurrently evaluates a sequence of selections using a `ThreadPoolExecutor` [harness2/core/judge.py:103-159]().
* `write(rows, path)`: Serializes scored rows to JSON at the specified path [harness2/core/judge.py:162-171]().

```mermaid
graph TD
    A["harness2.core.judge.judge_selections"] --> B["concurrent.futures.ThreadPoolExecutor"]
    B --> C["harness2.core.judge.judge_one"]
    C --> D["BenchmarkAdapter.score"]
    C --> E["harness2.core.judge.Scored"]
    E --> F["harness2.core.judge.write"]
    F --> G["judged.json"]
```
Sources: [harness2/core/judge.py:32-171]()

---

## 2. `harness2-judge` CLI & Caching Behavior

The `harness2-judge` command evaluates the execution run chosen by the blind terminal selector for each finished task within a specific namespace, caching results to `judged.json` or `base_judged.json`.

### Key Functions
* `_load_rows(path)`: Rebuilds `J.Scored` instances from an existing `judged.json` cache file [harness2/cli/judge.py:50-64]().
* `_merge(old, new)`: Merges existing and new score rows on a per `(task_id, mode, k)` basis, ensuring a failed re-judge never erases an existing graded score [harness2/cli/judge.py:67-87]().
* `collect_selections(ns_dir, modes)`: Scans every namespace task summary to extract selection records for requested modes [harness2/cli/judge.py:98-111]().
* `judge_bases(adapter, ns_dir)`: Scores reference executions recorded in task summaries, writing outputs to `base_judged.json` [harness2/cli/judge.py:114-155]().

```mermaid
graph TD
    A["harness2.cli.judge.main"] --> B["harness2.cli.judge.collect_selections"]
    A --> C["harness2.cli.judge._load_rows"]
    A --> D["harness2.cli.judge._merge"]
    B --> E["summary.json"]
    C --> F["judged.json"]
    D --> G["harness2.core.judge.write"]
    A --> H["harness2.cli.judge.judge_bases"]
    H --> I["base_judged.json"]
```
Sources: [harness2/cli/judge.py:50-155]()

---

## 3. `harness2-report` CLI & Metric Aggregation

The `harness2-report` command is a read-only utility that aggregates cached `judged.json` evaluation rows, calculates total API costs (`usd`), counts fallen-back tasks, and formats a performance report.

### Key Functions and Data Flow
* `main(argv)`: Parses scale factors (`--k`), modes, and loads cached scored rows via `_load_rows()` [harness2/cli/report.py:58-110]().
* `_spend_and_fallbacks(ns_dir, modes, k)`: Traverses task summaries to compute accumulated fallbacks and API spend per mode and scale [harness2/cli/report.py:37-55]().
* `R.summarise()` / `R.render()`: Passes consolidated rows, fallback counts, and total costs to core reporting utilities to generate the console output [harness2/cli/report.py:102-103]().

| Metric / Artifact | Source Function | Target Location |
| :--- | :--- | :--- |
| Scored Rows | `_load_rows()` [harness2/cli/judge.py:50-64]() | `<runs_root>/<namespace>/judged.json` [harness2/cli/judge.py:29-30]() |
| Reference Scores | `judge_bases()` [harness2/cli/judge.py:114-155]() | `<runs_root>/<namespace>/base_judged.json` [harness2/cli/judge.py:151-152]() |
| Fallbacks & Spend | `_spend_and_fallbacks()` [harness2/cli/report.py:37-55]() | Aggregated in-memory for `R.summarise()` [harness2/cli/report.py:102]() |

```mermaid
graph TD
    A["harness2.cli.report.main"] --> B["harness2.cli.judge._load_rows"]
    A --> C["harness2.cli.report._spend_and_fallbacks"]
    B --> D["judged.json"]
    C --> E["summary.json"]
    D --> F["harness2.core.report.summarise"]
    E --> F
    F --> G["harness2.core.report.render"]
```
Sources: [harness2/cli/report.py:37-110](), [harness2/cli/judge.py:50-64]()

---

## 4. Execution Mapping

The following diagram maps natural language CLI actions to specific code entities across `harness2.cli` and `harness2.core`.

```mermaid
graph TD
    CLIUserAction[""RunJudgeOrReportCommand""] --> JudgeMain[""harness2.cli.judge.main""]
    CLIUserAction --> ReportMain[""harness2.cli.report.main""]
    JudgeMain --> JudgeModule[""harness2.core.judge""]
    JudgeModule --> ScoredClass[""Scored""]
    ReportMain --> ReportModule[""harness2.core.report""]
    ReportModule --> SummariseFunc[""summarise""]
    ReportModule --> RenderFunc[""render""]
```
Sources: [harness2/cli/judge.py:158-170](), [harness2/cli/report.py:58-110]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BENCHMARKS.md](docs/BENCHMARKS.md)
- [harness2/benchmarks/jobbench.py](harness2/benchmarks/jobbench.py)

</details>



The `harness2/benchmarks/` package provides the adapter seam, task discovery, execution, and grading mechanics for evaluating recursive agent harnesses across diverse professional and technical domains [harness2/benchmarks/__init__.py:1-15](). Harness² integrates three core benchmark suites: JobBench (`jb`), LAB (`lab`), and WorkBuddy-Bench (`wb`) [docs/BENCHMARKS.md:11-124](). 

Each benchmark is supported by dedicated setup scripts, environment verification checks, execution runtimes, and grading pipelines accessed through the command-line interface [docs/BENCHMARKS.md:18-24]().

### Benchmark Discovery and Selection Flow
```mermaid
graph TD
    "CLI Entrypoint" --> "discover(bench, subset)"
    "discover(bench, subset)" -->|"jb"| JB["config.jb_repo()"]
    "discover(bench, subset)" -->|"lab"| LAB["config.lab_repo()"]
    "discover(bench, subset)" -->|"wb"| WB["config.wb_repo()"]
    JB --> S["select(tasks, split, path, benchmark)"]
    LAB --> S
    WB --> S
    S --> "Filtered Task List"
```
Sources: `harness2/benchmarks/__init__.py:1-16()`, `harness2/benchmarks/tasks.py:26-89()`

---

## 4.1. JobBench (jb)

JobBench evaluates professional reasoning tasks sourced from public Hugging Face datasets and structured by occupation directories [docs/BENCHMARKS.md:41-47](). Setup configures dataset checkouts, document extraction tools, and reasoning-aware judge patches [docs/BENCHMARKS.md:58-62](). 

For complete details on JobBench adapters, opencode runner integration, and domain partitions, see [JobBench (jb)](#4.1).

Sources: `docs/BENCHMARKS.md:41-73()`, `harness2/benchmarks/jobbench.py:1-156()`

---

## 4.2. LAB (lab)

LAB provides legal-work tasks featuring source documents and rubric-based grading grouped by practice areas [docs/BENCHMARKS.md:11-15](). The adapter isolates criteria from the improver's material and requires external document utilities like Pandoc and Poppler [docs/BENCHMARKS.md:14-16]().

For deep technical details on the LAB adapter, runner configuration, and Vertex judge integration, see [LAB (lab)](#4.2).

Sources: `docs/BENCHMARKS.md:11-40()`

---

## 4.3. WorkBuddy-Bench (wb)

WorkBuddy-Bench spans office, web, and code subsets, requiring a Docker-based Harbor runtime environment [docs/BENCHMARKS.md:74-78](). Tasks are discovered via `task.toml` and `instruction.md` files, with rollouts executing inside isolated benchmark containers [docs/BENCHMARKS.md:117-120]().

For information on subset configurations, container mounts, proxy setups, and rendering, see [WorkBuddy-Bench (wb)](#4.3).

Sources: `docs/BENCHMARKS.md:74-125()`

---

## 4.4. Task Selection & Splitting

Task discovery and partition selection are handled centrally via `harness2/benchmarks/tasks.py` [harness2/benchmarks/tasks.py:15-88](). The `discover()` function scans benchmark repositories to map sorted task IDs to their respective domains (such as occupation, practice area, or role/category) [harness2/benchmarks/tasks.py:26-59](). The `select()` function handles dataset splitting (`train`, `test`, or `all`) using external split files [harness2/benchmarks/tasks.py:62-88]().

### Benchmark Execution and Evaluation Lifecycle
```mermaid
graph TD
    "harness2-setup" -->|"Prepare Environment"| "harness2-check"
    "harness2-check" -->|"Verify Health"| "harness2"
    "harness2" -->|"Execute Rollouts"| "harness2-judge"
    "harness2-judge" -->|"Score Outputs"| "harness2-report"
```
Sources: `docs/BENCHMARKS.md:18-24()`, `harness2/benchmarks/tasks.py:26-89()`

For details on task registry patterns, domain filters, maximum task bounds, and split-file generation tooling, see [Task Selection & Splitting](#4.4).

Sources: `harness2/benchmarks/tasks.py:1-89()`

---

# Page: JobBench (jb)

# JobBench (jb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/jb_opencode_runner.py](harness2/benchmarks/jb_opencode_runner.py)
- [harness2/benchmarks/jobbench.py](harness2/benchmarks/jobbench.py)
- [tests/fixtures/job-bench-eval/.gitattributes](tests/fixtures/job-bench-eval/.gitattributes)
- [tests/fixtures/job-bench-eval/PROVENANCE.json](tests/fixtures/job-bench-eval/PROVENANCE.json)
- [tests/fixtures/job-bench-eval/judge.py.txt](tests/fixtures/job-bench-eval/judge.py.txt)
- [tests/test_jobbench_killed_rollout.py](tests/test_jobbench_killed_rollout.py)
- [tests/test_jobbench_rollout_isolation.py](tests/test_jobbench_rollout_isolation.py)
- [tests/test_jobbench_worker_failure.py](tests/test_jobbench_worker_failure.py)

</details>



JobBench (`jb`) is a benchmark adapter in Harness² designed for professional workplace analysis across occupations [harness2/benchmarks/jobbench.py:15-19](). It integrates task specifications, prompt definitions, domain lenses, and runner integrations (specifically OpenCode and Codex CLI) to execute solver rollouts, stage secure task workspaces, and assess deliverables [harness2/benchmarks/jobbench.py:41-53]().

Sources: [harness2/benchmarks/jobbench.py:15-53]()

---

## Adapter Architecture & Prompt Definitions

The JobBench adapter defines core benchmark metadata, base prompts, and domain-specific lenses via `BenchPrompts` and lookup tables [harness2/benchmarks/jobbench.py:39-156]().

- **`JOBBENCH_BASE`**: Provides the foundational prompt contract (`BenchPrompts`) defining workplace analysis requirements, invariant instructions, domain levers, yardsticks, and selection checks [harness2/benchmarks/jobbench.py:94-147]().
- **`JOBBENCH_DOMAINS`**: A dictionary mapping domain names (such as Business/Financial Operations) to specific operational lenses and rules [harness2/benchmarks/jobbench.py:150-156]().
- **Runner and Harness Paths**: Resolves third-party runner assets from `config.THIRD_PARTY / "jb_runner"` [harness2/benchmarks/jobbench.py:46-53](). Key paths include:
  - `OC_RUNNER`: `harness2/benchmarks/jb_opencode_runner.py` [harness2/benchmarks/jobbench.py:49]()
  - `CX_RUNNER`: `_RUNNER_DIR / "run_benchmark_codex_cli_adapt.sh"` [harness2/benchmarks/jobbench.py:50]()
  - `OC_BASE_HARNESS`: `_RUNNER_DIR / "harness_baseline_oc"` [harness2/benchmarks/jobbench.py:51]()
  - `CX_BASE_HARNESS`: `_RUNNER_DIR / "codex_base_harness"` [harness2/benchmarks/jobbench.py:52]()

Sources: [harness2/benchmarks/jobbench.py:39-156]()

---

## OpenCode Runner Integration & Sandbox Isolation

The script `harness2/benchmarks/jb_opencode_runner.py` implements the OpenCode execution loop for JobBench tasks, providing workspace staging, permission controls, and secure rollout isolation [harness2/benchmarks/jb_opencode_runner.py:15-176](). 

### Key Functions and Data Structures
- **`Settings`**: A frozen dataclass capturing environment variables such as `MODEL_ID`, `LABEL`, `HARNESS_RENDER_DIR`, `TASK_IDS`, `OPENCODE_DIR`, and `TASKS_BASE_DIR` [harness2/benchmarks/jb_opencode_runner.py:54-68]().
- **`_settings()`**: Validates environment contracts and path existence, returning a populated `Settings` instance [harness2/benchmarks/jb_opencode_runner.py:70-96]().
- **`_sandbox()`**: Computes a per-rollout sandbox path using a SHA-1 hash of the workspace name to ensure isolation for npm prefixes, Python user bases, and temporary directories [harness2/benchmarks/jb_opencode_runner.py:135-138]().
- **`_isolation_env()`**: Configures environment variables (`NPM_CONFIG_PREFIX`, `PYTHONUSERBASE`, `TMPDIR`, and `PATH`) to direct installations and temp files into the rollout-specific sandbox [harness2/benchmarks/jb_opencode_runner.py:147-156]().
- **`_permission()`**: Generates a JSON permissions string dictating external directory access (denying general access while allowing `/tmp` and workspace paths) [harness2/benchmarks/jb_opencode_runner.py:117-132]().
- **`_stage()`**: Resets the target workspace, copies the task directory into `task_folder`, stages `.opencode` assets from `render_dir`, and copies optional `AGENTS.md` and `scripts/` [harness2/benchmarks/jb_opencode_runner.py:167-176]().
- **`_command()`**: Constructs the execution command list targeting OpenCode packaging, appending timeouts and execution parameters [harness2/benchmarks/jb_opencode_runner.py:178-182]().

### Diagram: Natural Language Space to Code Entity Space (OpenCode Staging & Isolation)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLTask["Task Instructions & Reference Files"]
        NLEnvironment["Model Weights & Prompt Guidelines"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SettingsFunc["_settings()"]
        SandboxFunc["_sandbox()"]
        IsolationFunc["_isolation_env()"]
        StageFunc["_stage()"]
        SettingsClass["Settings Dataclass"]
    end

    NLTask -->|Populates env vars| SettingsFunc
    NLEnvironment -->|Supplies MODEL_ID| SettingsFunc
    SettingsFunc -->|Returns| SettingsClass
    SettingsClass -->|Supplies workspace| SandboxFunc
    SandboxFunc -->|Isolates npm/pip/tmp| IsolationFunc
    SettingsClass -->|Supplies paths| StageFunc
    StageFunc -->|Copies task_folder & .opencode| WorkspaceDir["Workspace Directory (/tmp/hevo_ws)"]
```
Sources: [harness2/benchmarks/jb_opencode_runner.py:54-176]()

---

## End-to-End Orchestration & CLI Pipeline

JobBench executions link environment verification, adapter runs, judging, and report generation through structured runner scripts [scripts/run_jobbench.sh]().

### Pipeline Execution Flow
1. **Environment Check**: `harness2-check` verifies that the benchmark (`jb`) and substrate (`oc` or `cx`) are correctly provisioned.
2. **Adapter Execution**: `harness2` runs the recursive harnessing engine using parameters `--bench jb`, `--substrate`, `--k`, and `--mode`.
3. **Judging**: `harness2-judge` evaluates the generated outputs against benchmark yardsticks.
4. **Reporting**: `harness2-report` aggregates run metrics and logs final outcomes.

### Diagram: Natural Language Space to Code Entity Space (Benchmark Adapter & CLI Pipeline)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WorkspaceSpec["Occupational Analysis Specifications"]
        EvaluationYardstick["Professional Rubrics & Yardsticks"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AdapterClass["JobBenchAdapter"]
        BasePrompts["JOBBENCH_BASE"]
        DomainTable["JOBBENCH_DOMAINS"]
        JudgeModule["judge.py"]
    end

    WorkspaceSpec -->|Initializes| AdapterClass
    BasePrompts -->|Configures prompt contract| AdapterClass
    DomainTable -->|Applies operational lenses| AdapterClass
    EvaluationYardstick -->|Evaluated via| JudgeModule
```
Sources: [harness2/benchmarks/jobbench.py:39-156](), [tests/fixtures/job-bench-eval/judge.py.txt:1-12]()

---

# Page: LAB (lab)

# LAB (lab)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/lab.py](harness2/benchmarks/lab.py)
- [tests/test_lab_judge_patch.py](tests/test_lab_judge_patch.py)

</details>



The LAB benchmark adapter (`harness2/benchmarks/lab.py`) integrates professional legal-work benchmarks (derived from Harvey Labs style tasks) into the Harness² recursive harnessing framework [harness2/benchmarks/lab.py:15-19](). It supplies specialized legal prompt structures, work types, practice area lenses, and handles multi-substrate execution across Opencode and Codex executors [harness2/benchmarks/lab.py:38-40]().

## Overview & Adapter Architecture

The adapter defines a single cohesive class (`LabAdapter`) supporting both substrate cells [harness2/benchmarks/lab.py:15](). Upstream tools and execution payloads run in isolated subprocesses governed by `config.LAB_PYTHON` [harness2/benchmarks/lab.py:17](). To prevent data leakage during recursive improvement, internal routines such as `_task_json` strip grading criteria before exposing task requirements to the improver loop [harness2/benchmarks/lab.py:18]().

```mermaid
graph TD
    A["LabAdapter"] --> B["config.LAB_PYTHON Subprocess"]
    A --> C["_task_json Task Sanitization"]
    C --> D["Improver Rollout"]
    D --> E["OpencodeSubstrate & CodexSubstrate"]
```
Sources: `harness2/benchmarks/lab.py:15-40`

## Prompt Configuration and Legal Lenses

The LAB adapter establishes an extensive prompt hierarchy tailored for professional legal drafting, analysis, review, and research.

- `LAB_BASE`: A `BenchPrompts` instance configuring professional legal work descriptions, inversion levers, domain levers, yardsticks, and selection checks [harness2/benchmarks/lab.py:48-89](). It directs models to act as professional legal assistants preparing matter-ready deliverables for supervising lawyers [harness2/benchmarks/lab.py:49-54]().
- `LAB_WORK_TYPES`: A mapping of specialized work categories (`analyze`, `review`, `draft`, `research`) defining specific operational instructions such as issue inventory building or execution formality verification [harness2/benchmarks/lab.py:91-116]().
- `LAB_PRACTICE_AREAS`: A dictionary of practice-specific lenses (e.g., `antitrust-competition`, `arbitration-international-dispute-resolution`, `banking-finance`, `bankruptcy-restructuring`) focusing model attention on relevant statutory frameworks, market definitions, and procedural rules [harness2/benchmarks/lab.py:118-135]().

```mermaid
graph TD
    NL["NaturalLanguageSpace"] --> LB["LAB_BASE BenchPrompts"]
    LB --> WT["LAB_WORK_TYPES Analyze/Review/Draft/Research"]
    LB --> PA["LAB_PRACTICE_AREAS Antitrust/Banking/Bankruptcy"]
    WT --> CE["CodeEntitySpace BenchSpec"]
    PA --> CE
```
Sources: `harness2/benchmarks/lab.py:48-135`

## Substrate Integration and Task Processing

The adapter supports dual substrate execution, binding tasks to either `OpencodeSubstrate` or `CodexSubstrate` using their respective surface definitions (`OPENCODE_SURFACE` and `CODEX_SURFACE`) [harness2/benchmarks/lab.py:38-40](). Evaluation scoring utilizes `config.LAB_JUDGE_MODEL` to assess generated legal artifacts [harness2/benchmarks/lab.py:43]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        TJ["_task_json"] -->|Strips Grading Criteria| IR["ImproverRollout"]
        IR --> SUB["OpencodeSubstrate / CodexSubstrate"]
        SUB --> SP["config.LAB_PYTHON Subprocess"]
        SP --> JM["LAB_JUDGE_MODEL"]
    end
```
Sources: `harness2/benchmarks/lab.py:17-43`

## Offline Judging and Patch Validation

The test infrastructure (`tests/test_lab_judge_patch.py`) validates the shipped LAB patch (`third_party/patches/harvey-labs-judge-vertex-anthropic.diff`) against its MIT upstream and replays grading offline [tests/test_lab_judge_patch.py:16-44](). The test runner verifies provenance hashes, applies patches dynamically in temporary directories, and executes cached evaluation flows via `judge_one` [tests/test_lab_judge_patch.py:60-164]().

```mermaid
graph TD
    FIXTURE["PROVENANCE.json & FIXTURE"] --> UP["Upstream Repository Sandbox"]
    PATCH["harvey-labs-judge-vertex-anthropic.diff"] --> UP
    UP --> EVAL["evaluate_run / judge_one"]
    EVAL --> J_ONE["LabAdapter & Cached Scoring"]
```
Sources: `tests/test_lab_judge_patch.py:16-164`

---

# Page: WorkBuddy-Bench (wb)

# WorkBuddy-Bench (wb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/workbuddy.py](harness2/benchmarks/workbuddy.py)

</details>



## Purpose and Scope
WorkBuddy-Bench (`wb`) is a multi-domain benchmark suite integrated into Harness² that evaluates recursive agent harnessing across office, web, and software engineering subsets. This page documents the technical implementation of the WorkBuddy-Bench adapter, its secure rendering engine (`wb_render.py`), subset specifications, task resolution mechanics, and end-to-end execution flow.

Sources: `harness2/benchmarks/workbuddy.py:15-20`

---

## 1. Subsets and Task Architecture
The WorkBuddy-Bench adapter manages distinct task subsets: `code`, `web`, and `office`. Each subset is encapsulated by a `Subset` dataclass instance [harness2/benchmarks/workbuddy.py:68-78] defining its dataset identifier, domain field, deliverable type, scoring method, and leak prevention globs.

The supported subsets are defined in the `SUBSETS` registry [harness2/benchmark/workbuddy.py:84-110]:
* **`code`**: Software maintenance in a real repository, scored via rules (`scoring="rule"`), isolating test suites and solutions in leak globs [harness2/benchmarks/workbuddy.py:85-92].
* **`web`**: Working web applications or pages, evaluated via LLM judges (`scoring="llm_judge"`) [harness2/benchmarks/workbuddy.py:93-101].
* **`office`**: Document and spreadsheet generation, evaluated via rubrics (`scoring="rubric"`) [harness2/benchmarks/workbuddy.py:102-110].

Task discovery and exact/prefix resolution are handled by `_task_universe` and `resolve_task` [harness2/benchmarks/workbuddy.py:117-146], mapping truncated or full task identifiers to their canonical paths within the dataset directories [harness2/benchmarks/workbuddy.py:80-81].

### Diagram: Subsets and Task Resolution Architecture
```mermaid
graph TD
    UserCLI["User CLI Command"] --> discoverFn["discover() wb subset"]
    discoverFn --> taskUniverseFn["_task_universe(subset: str)"]
    taskUniverseFn --> resolveTaskFn["resolve_task(name: str, subset: str)"]
    resolveTaskFn --> exactIndexFn["_exact_index(subset: str)"]
    exactIndexFn --> datasetDir["Subset Dataset Directory"]
    
    subgraph "Code Entities"
        taskUniverseFn
        resolveTaskFn
        exactIndexFn
    end
```
Sources: `harness2/benchmarks/workbuddy.py:68-146`

---

## 2. Secure Rendering and Leak Prevention (`wb_render.py`)
To prevent agents or proposers from accessing grading scripts, test outputs, or verifier state, WorkBuddy-Bench implements a strict security boundary via `harness2/benchmarks/wb_render.py`. 

### The Allowlist and Forbidden Patterns
The module enforces a positive allowlist (`ALLOWLIST`) that restricts readable paths per subset:
* **office**: `verifier/raw_artifacts/**`, `verifier/agent.patch`
* **web**: `verifier/agent.workspace.tar.gz`
* **code**: `verifier/agent.patch`
* **sec**: `artifacts/logs/artifacts/**`

Conversely, `FORBIDDEN` explicitly blocks access to evaluators, test outputs, score files, and judge evidence (e.g., `verifier/score.json`, `verifier/eval_result.json`, `verifier/evidence/**`).

### Admittance and Binary Handling
Every file read passes through `_admit()`, which validates that paths reside inside the trial directory and match subset patterns, raising a `RenderInputError` otherwise. Binary and structured data files (such as `.xlsx` spreadsheets via `_xlsx_text()`) are parsed using dual-mode workbooks (`data_only=False` and `data_only=True`) to surface both formula structures and cached values without leaking verifier artifacts.

### Diagram: Secure Rendering Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    RawRollout["Raw Agent Rollout Path"] --> admitFn["_admit(trial, path, subset)"]
    admitFn --> checkAllow{"Path in ALLOWLIST?"}
    checkAllow -- "No" --> raiseError1["RenderInputError"]
    checkAllow -- "Yes" --> checkForbidden{"Path in FORBIDDEN?"}
    checkForbidden -- "Yes" --> raiseError2["RenderInputError (Leak Prevented)"]
    checkForbidden -- "No" --> readBytesFn["_read_bytes(trial, path, subset)"]
    readBytesFn --> extCheck{"File Extension Check"}
    extCheck -- "Text/Code" --> textFn["_text(data)"]
    extCheck -- "XLSX" --> xlsxFn["_xlsx_text(path, display_name)"]
    extCheck -- "Binary/Image" --> stubFn["_binary_stub / _image_stub"]

    subgraph "Code Entities"
        admitFn
        checkAllow
        checkForbidden
        readBytesFn
        textFn
        xlsxFn
        stubFn
    end
```
Sources: `harness2/benchmarks/workbuddy.py:15-20`

---

## 3. End-to-End Execution Pipeline
WorkBuddy-Bench tasks are orchestrated using shell scripts and CLI entrypoints. The primary execution harness script `scripts/run_workbuddy.sh` coordinates the complete lifecycle: environment preflight checks, benchmark adaptation, judging, and report aggregation.

The workflow executes the following phases sequentially:
1. **Health Check**: `harness2-check --bench wb --subset $SUBSET --substrate $SUBSTRATE` validates dependencies and configuration.
2. **Adaptation / Run**: `harness2` runs the recursive harnessing engine (`--bench wb --subset $SUBSET --substrate $SUBSTRATE --k $K --mode $MODE`).
3. **Judging**: `harness2-judge` evaluates the generated agent artifacts using rule-based checks, rubric scoring, or LLM judges.
4. **Reporting**: `harness2-report` aggregates run metrics and logs final trial scores.

Sources: `harness2/benchmarks/workbuddy.py:15-52`

---

# Page: Task Selection & Splitting

# Task Selection & Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/schedule.py](harness2/core/schedule.py)
- [scripts/run_jobbench.sh](scripts/run_jobbench.sh)
- [scripts/run_lab.sh](scripts/run_lab.sh)
- [scripts/run_workbuddy.sh](scripts/run_workbuddy.sh)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_runner_seed.py](tests/test_runner_seed.py)

</details>



The purpose of this section is to document the task discovery, selection, and partitioning mechanisms provided by Harness². Specifically, this covers `harness2/benchmarks/tasks.py` and the `scripts/split_tasks.py` utility, which handle benchmark task enumeration, dataset-provided domain filtering, validation, and stratified train/test partitioning.

---

## 1. Task Discovery (`discover`)

Task discovery in Harness² scans local benchmark repositories to locate valid task instances and map them to their respective domains. This is handled by the `discover` function in `harness2/benchmarks/tasks.py`.

### Implementation & Data Flow
The function `discover(bench: str, subset: str | None = None) -> dict[str, str]` inspects different directory layouts depending on the target benchmark (`jb`, `lab`, or `wb`):
- **JobBench (`jb`)**: Searches for `*/*/task_folder/TASK_INSTRUCTIONS.txt` under `config.jb_repo() / "dataset" / "main"` [harness2/benchmarks/tasks.py:28-33]().
- **LAB (`lab`)**: Searches for `*/*/task.json` under `config.lab_repo() / "tasks"` [harness2/benchmarks/tasks.py:34-39]().
- **WorkBuddy-Bench (`wb`)**: Requires a subset (`office`, `web`, or `code`). It searches for `*/task.toml` under `config.wb_repo() / "datasets" / f"wb-bench-{subset}-v1.0" / "tasks"` [harness2/benchmarks/tasks.py:40-41](). It reads benchmark metadata to extract the domain [harness2/benchmarks/tasks.py:43-48]() (using `"role"` for code and `"category"` for others) and verifies the existence of `instruction.md` [harness2/benchmarks/tasks.py:49-50]().

```mermaid
graph TD
    A["CLIRequest"] --> B["discover(bench, subset)"]
    B --> C{"BenchmarkType"}
    C -->|jb| D["ScanJbRepoDatasetMain"]
    C -->|lab| D2["ScanLabRepoTasks"]
    C -->|wb| D3["ScanWbRepoDatasets"]
    D --> E["ReturnDictTaskIDToDomain"]
    D2 --> E
    D3 --> E
```
Sources: `harness2/benchmarks/tasks.py:26-50`

---

## 2. Task Selection & Validation (`select`)

Once tasks are discovered, filtering and split selection are managed by `select(tasks: dict[str, str], split: str, path: Path | None, *, benchmark: str) -> list[str]` [harness2/benchmarks/tasks.py:62-88]().

### Selection Rules
- **Splits Allowed**: `"all"`, `"train"`, or `"test"` [harness2/benchmarks/tasks.py:63]().
- **Split Files**: If `split` is `"train"` or `"test"`, a JSON split file (`path`) must be provided [harness2/benchmarks/tasks.py:65-70](). If `split` is `"all"` and no path is provided, all discovered tasks are returned sorted [harness2/benchmarks/tasks.py:71]().
- **Validation Checks**:
  - The JSON file must match the expected `benchmark` identifier [harness2/benchmarks/tasks.py:73-74]().
  - `train` and `test` lists must contain no duplicate task IDs [harness2/benchmarks/tasks.py:80-81]().
  - `train` and `test` sets must be mutually exclusive (no overlap) [harness2/benchmarks/tasks.py:83-84]().
  - All task IDs in the split file must exist in the discovered task registry [harness2/benchmarks/tasks.py:85-87]().

```mermaid
graph TD
    A["select(tasks, split, path)"] --> B{"SplitMode"}
    B -->|all_without_path| C["ReturnSortedTasks"]
    B -->|train_test_path| D["LoadJSONSplitFile"]
    D --> E["ValidateBenchmarkAndUniqueness"]
    E --> F["CheckOverlapAndDatasetPresence"]
    F --> G["ReturnRequestedSubset"]
```
Sources: `harness2/benchmarks/tasks.py:62-88`

---

## 3. Stratified Partitioning Tooling (`scripts/split_tasks.py`)

To generate deterministic train/test partitions stratified by task domain, Harness² provides `scripts/split_tasks.py`.

### Execution Flow & CLI Arguments
The script parses benchmark arguments, discovers all tasks, groups them by domain, and uses a deterministic pseudo-random number generator seeded with `--seed` to shuffle and split each domain by `--train-fraction` [scripts/split_tasks.py:29-65]().

```mermaid
graph TD
    A["main()"] --> B["discover(args.bench, args.subset)"]
    B --> C["GroupTasksByDomain"]
    C --> D["ShufflePerDomain"]
    D --> E["PartitionTrainTestFractions"]
    E --> F["DumpJSONOutput"]
```
Sources: `scripts/split_tasks.py:29-65`

### JSON Split File Schema
The resulting JSON partition file written by `scripts/split_tasks.py` adheres to the following structure:

```json
{
  "benchmark": "jb",
  "seed": 42,
  "train_fraction": 0.5,
  "train": ["task_id_1", "task_id_3"],
  "test": ["task_id_2", "task_id_4"]
}
```
Sources: `scripts/split_tasks.py:55-65`

---

# Page: Substrates (Executors)

# Substrates (Executors)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/substrate/codex.py](harness2/substrate/codex.py)
- [harness2/substrate/opencode.py](harness2/substrate/opencode.py)

</details>



Substrates provide a unified abstraction layer over underlying agent frameworks and execution engines in `harness2`. They encapsulate how editable harness trees (system prompts, guardrails, memory, tools, and scripts) are materialized, how solver rollouts are executed via benchmark launchers, how execution trajectories are parsed into a shared grammar, and how preflight health checks are enforced before incurring execution costs.

Sources: `harness2/substrate/__init__.py:1-20` [harness2/substrate/__init__.py:1-20](), `harness2/substrate/base.py:1-30` [harness2/substrate/base.py:1-30]()

---

## The Substrate Protocol

The core execution contract is defined by the `Substrate` protocol in `harness2/substrate/base.py`. Concrete substrates implement methods to manage surface schemas, stage file trees, run executions, normalize trajectory logs, and verify system readiness.

```
Diagram: Substrate Interface and Execution Flow
----------------------------------------------
graph TD
    subnames["SubstrateProtocol"] -->|specifies| methods["Methods"]
    methods --> surface["surface() -> SurfaceSpec"]
    methods --> materialise["materialise(tree_dir, spec, ctx) -> Install"]
    methods --> execute["execute(task_ref, install, run_ids, timeout) -> list[Path]"]
    methods --> read_trajectory["read_trajectory(stream_path, ...) -> str"]
    methods --> preflight["preflight() -> None"]
    
    install_struct["Install"] -->|contains| staging_dir["staging_dir: Path"]
    install_struct -->|contains| fingerprint["fingerprint: str"]
    
    req_struct["RunRequest"] -->|contains| task_ref["task_ref: str"]
    req_struct -->|contains| run_ids["run_ids: tuple[str, ...]"]
```
Sources: `harness2/substrate/base.py:26-81` [harness2/substrate/base.py:26-81]()

The key classes and types defined in `base.py` include:
- `Install`: Represents a materialized harness ready for execution, tracking a staging directory and source tree fingerprint [harness2/substrate/base.py:26-33] [harness2/substrate/base.py:26-33].
- `RunRequest`: Encapsulates parameters for a single task execution request handled by a benchmark launcher [harness2/substrate/base.py:35-42] [harness2/substrate/base.py:35-42].
- `Launcher`: A callable type definition mapping a `RunRequest` and an `Install` to a list of run directories [harness2/substrate/base.py:44-44] [harness2/substrate/base.py:44-44].
- `Substrate`: The runtime protocol implemented by agent executors [harness2/substrate/base.py:47-81] [harness2/substrate/base.py:47-81].

Sources: `harness2/substrate/base.py:26-81` [harness2/substrate/base.py:26-81]()

---

## Natural Language Space to Code Entity Space

To connect conceptual execution framework names to their concrete code implementations, the following diagram maps natural language roles to symbols defined within `harness2/substrate`.

```
Diagram: Substrate Natural Language to Code Mapping
--------------------------------------------------
graph TD
    sub["AgentFrameworkAbstraction"] -->|implemented by| proto["SubstrateProtocol"]
    proto -->|file definition| base_py["harness2/substrate/base.py"]
    
    opencode_concept["OpenCodeDefaultExecutor"] -->|class entity| opencode_sub["OpencodeSubstrate"]
    opencode_concept -->|surface schema| opencode_surf["OPENCODE_SURFACE"]
    opencode_sub -->|module source| opencode_py["harness2/substrate/opencode.py"]
    
    codex_concept["CodexCLIExecutor"] -->|class entity| codex_sub["CodexSubstrate"]
    codex_concept -->|surface schema| codex_surf["CODEX_SURFACE"]
    codex_sub -->|module source| codex_py["harness2/substrate/codex.py"]
    
    base_py -->|exported via| init_py["harness2/substrate/__init__.py"]
    opencode_py -->|exported via| init_py
    codex_py -->|exported via| init_py
```
Sources: `harness2/substrate/__init__.py:1-40` [harness2/substrate/__init__.py:1-34](), `harness2/substrate/base.py:47-81` [harness2/substrate/base.py:47-81]()

---

## Substrate Implementations

`harness2` ships with two primary substrate executors supporting different agent interaction paradigms and sandboxing models.

### 5.1 OpenCode Substrate
The default execution substrate (`OpencodeSubstrate`) utilizes `OPENCODE_SURFACE` schemas and supports multiple installation modes. It handles session invocation, tool configuration, and harness materialization for benchmark environments.
- For details, see [OpenCode Substrate](#5.1).

Sources: `harness2/substrate/opencode.py:15-173` [harness2/substrate/opencode.py:15-173]()

### 5.2 Codex Substrate
The Codex CLI executor (`CodexSubstrate`) utilizes `CODEX_SURFACE` schemas and provides specific sandboxing configurations when invoked via the `--substrate cx` flag.
- For details, see [Codex Substrate](#5.2).

Sources: `harness2/substrate/codex.py:15-180` [harness2/substrate/codex.py:15-180]()

---

# Page: OpenCode Substrate

# OpenCode Substrate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/jb_opencode_runner.py](harness2/benchmarks/jb_opencode_runner.py)
- [harness2/substrate/opencode.py](harness2/substrate/opencode.py)
- [tests/test_jobbench_killed_rollout.py](tests/test_jobbench_killed_rollout.py)
- [tests/test_jobbench_rollout_isolation.py](tests/test_jobbench_rollout_isolation.py)

</details>



## Purpose and Scope

The OpenCode Substrate provides the default execution and solver harness environment for Harness². It integrates the OpenCode agent framework `[harness2/substrate/opencode.py:15-25]()` as a backend executor for running solver rollouts across benchmark suites such as JobBench (JB), LAB (lab), and WorkBuddy-Bench (WB). This page details the surface specification (`OPENCODE_SURFACE`) `[harness2/substrate/opencode.py:42-88]`, installation modes `[harness2/substrate/opencode.py:93]`, prompt materialization and validation (`compose_prompt` and `assert_jinja_safe`) `[harness2/substrate/opencode.py:99-125,140-170]`, workspace sandboxing and isolation `[harness2/benchmarks/jb_opencode_runner.py:135-156]`, tool gating, configuration generation, and event stream trajectory parsing `[third_party/lab_runner/opencode/session.py:1-7]`.

Sources: `harness2/substrate/opencode.py`, `harness2/benchmarks/jb_opencode_runner.py`, `third_party/lab_runner/opencode/run_opencode.py`, `third_party/lab_runner/opencode/session.py`

---

## 1. Surface Specification and Installation Modes

The OpenCode Substrate defines the `OPENCODE_SURFACE` structure `[harness2/substrate/opencode.py:42-88]` which exposes components c1 through c8. These components map to persistent files and directories within a workspace:
- **Always-on components (`always_on`)** `[harness2/substrate/opencode.py:43-49]` (`systemprompt.md`, `guardrails.md`, `LongTermMEMORY.md`, `tool_descriptions/tool_guidance.md`) capped at 24,000 tokens `[harness2/substrate/opencode.py:50]`.
- **Skills (`skills`)** `[harness2/substrate/opencode.py:52]` loaded on demand.
- **Subagents (`sub_agents`)** `[harness2/substrate/opencode.py:71-75]` invoked via the `task` tool.
- **Helper Scripts (`scripts`)** `[harness2/substrate/opencode.py:64-69]` placed in `scripts/`.
- **Plugins (`plugin`)** `[harness2/substrate/opencode.py:77-80]` executed inside the tool loop.

Three distinct installation modes (`_OC_INSTALL_MODES`) manage how these components are delivered to benchmark containers `[harness2/substrate/opencode.py:93]`:
1. `workspace_agents_md` (JobBench): `AGENTS.md` append + `.opencode/{skills,agent}` + scripts.
2. `home_dir_jinja` (WorkBuddy): `_composed/prompt.j2` + component map.
3. `workspace_config` (LAB): Rendered composition + environment delta + `opencode.json` tool gate.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Surface Components (c1-c8)"] --> B["Always-on Files"]
        A --> C["Demand Skills & Subagents"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["OPENCODE_SURFACE"] --> E["harness2/substrate/opencode.py"]
        E --> F["workspace_agents_md"]
        E --> G["home_dir_jinja"]
        E --> H["workspace_config"]
    end

    A -.-> D
```
*Figure 1: Bridging surface specification concepts to `OPENCODE_SURFACE` definitions in code.*

Sources: `harness2/substrate/opencode.py`

---

## 2. Prompt Composition and Jinja Validation

For substrates requiring Jinja templating (`home_dir_jinja`), Harness² validates template integrity through `assert_jinja_safe` `[harness2/substrate/opencode.py:99-125]` and constructs the prompt via `compose_prompt` `[harness2/substrate/opencode.py:140-170]`.

The validation contract enforces:
- Exactly one `{{ instruction }}` placeholder `[harness2/substrate/opencode.py:102-109]`.
- No extraneous Jinja brace pairs (`{{`, `{%`, `{#`) which would cause parsing failures under `StrictUndefined` `[harness2/substrate/opencode.py:110-119]`.
- The template must terminate with the instruction placeholder `[harness2/substrate/opencode.py:120-124]`.

```mermaid
sequenceDiagram
    participant P as "compose_prompt()"
    participant S as "Staged Path (Path)"
    participant V as "assert_jinja_safe()"

    P->>S: "Read always_on files, skills, subagents, scripts"
    S-->>P: "Return markdown parts"
    P->>P: "Append {{ instruction }}"
    P->>V: "Pass composed string"
    V->>V: "Check placeholder count == 1 & strict brace rules"
    V-->>P: "Validation Passed"
```
*Figure 2: Prompt composition and validation pipeline.*

Sources: `harness2/substrate/opencode.py`

---

## 3. Execution, Sandboxing, and Tool Gating

Execution of OpenCode solver rollouts involves setting up isolated workspaces, sandboxing environments, and managing permissions. For instance, in JobBench runs (`harness2/benchmarks/jb_opencode_runner.py`), the runner stages task workspaces, enforces strict isolation environments via `_isolation_env` `[harness2/benchmarks/jb_opencode_runner.py:147-156]`, configures permissions through `_permission` `[harness2/benchmarks/jb_opencode_runner.py:118-132]`, and manages retries on pristine state `[harness2/benchmarks/jb_opencode_runner.py:159-164]`.

Similarly, for LAB and other environments, `run_opencode.py` handles workspace setup, tool authorization via `tool_map` `[third_party/lab_runner/opencode/run_opencode.py:60-80]`, and configuration file generation via `write_config` `[third_party/lab_runner/opencode/run_opencode.py:122-151]`.

### Key Functions
- `_sandbox(...)`: Determines rollout-specific npm prefixes, python user bases, and temporary directories to prevent state leakage `[harness2/benchmarks/jb_opencode_runner.py:135-138]`.
- `_permission(...)`: Constructs JSON permission policies restricting external directory access while granting access to specific temp paths and workspaces `[harness2/benchmarks/jb_opencode_runner.py:118-132]`.
- `tool_map(...)`: Builds the `opencode.json` tools gate `[third_party/lab_runner/opencode/run_opencode.py:60-80]`. In `native` mode, it returns `None` `[third_party/lab_runner/opencode/run_opencode.py:69]`. Otherwise, it constructs a deny-by-default wildcard gate (`{"*": False}`) `[third_party/lab_runner/opencode/run_opencode.py:72]` and re-allows base tools `[third_party/lab_runner/opencode/run_opencode.py:73-74]`.
- `write_config(...)`: Serializes agent execution limits, thinking configurations, and permission schemas to `opencode.json` `[third_party/lab_runner/opencode/run_opencode.py:122-150]`.

Sources: `harness2/benchmarks/jb_opencode_runner.py`, `third_party/lab_runner/opencode/run_opencode.py`

---

## 4. Session Parsing and Trajectory Translation

OpenCode executes interactions and emits a stream of JSON events (`--format json`). The `session.py` module parses these event streams to generate transcription artifacts and usage metrics `[third_party/lab_runner/opencode/session.py:1-7]`.

### Core Modules & Processing
- `iter_events(session_path)`: Scans the session log line-by-line, filtering non-JSON output and parsing valid event payloads `[third_party/lab_runner/opencode/session.py:14-26]`.
- `parse(session_path)`: Folds events into a summary dictionary containing step counts, input/output/reasoning token counts, execution costs, tool invocation arrays, and final text responses `[third_party/lab_runner/opencode/session.py:28-72]`.
- `to_transcript(session_path, transcript_path)`: Converts raw OpenCode events into standard `transcript.jsonl` records representing assistant outputs, tool interactions, and usage statistics `[third_party/lab_runner/opencode/session.py:75-103]`.
- `doc_coverage(summary, documents_dir)`: Computes document read coverage metrics by scanning tool inputs for document filenames `[third_party/lab_runner/opencode/session.py:108-127]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["OpenCode Event Stream (--format json)"] --> B["Raw JSON Lines"]
        B --> C["Assistant Outputs & Tool Traces"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["iter_events()"] --> E["parse()"]
        E --> F["to_transcript()"]
        E --> G["doc_coverage()"]
        F --> H["transcript.jsonl"]
        E --> I["metrics.json"]
    end

    A -.-> D
```
*Figure 3: Mapping raw event streams to structured translation functions.*

Sources: `third_party/lab_runner/opencode/session.py`

---

# Page: Codex Substrate

# Codex Substrate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/substrate/codex.py](harness2/substrate/codex.py)
- [tests/test_subprocess_env.py](tests/test_subprocess_env.py)

</details>



## Purpose and Scope
This page documents the **Codex Substrate** (`--substrate cx`), which integrates the `codex-cli` tool as an execution engine for agent solvers within `harness2`. It covers the substrate architecture (`CodexSubstrate`), surface specifications (`CODEX_SURFACE`), workspace materialization, command-line argument contracts (`codex exec`), sandboxing notes, and environment variable scrubbing.

---

## 1. Overview & Substrate Architecture

The Codex Substrate uses `codex-cli` (`config.CODEX_VERSION`) as its solver backend `[harness2/substrate/codex.py:15-21]()`. It exposes a single installation mode named `codex_root`, where system prompts, skills, scripts, and lifecycle hooks are copied directly into the target workspace root so that `codex exec -C <workspace>` can discover them `[harness2/substrate/codex.py:17-21]()`.

The core interface is implemented by the `CodexSubstrate` class `[harness2/substrate/codex.py:109-116]()`, which identifies itself via the short name `"cx"` `[harness2/substrate/codex.py:112]()`.

Diagram: Codex Substrate Architecture
```mermaid
graph TD
    A["CodexSubstrate"] -->|specifies| B["CODEX_SURFACE"]
    A -->|materialises| C["codex_root"]
    A -->|builds argv| D["exec_argv"]
    A -->|builds env| E["exec_env"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[harness2/substrate/codex.py:15-116]()`, `[harness2/substrate/codex.py:117-122]()`

---

## 2. Surface Specification & Materialization

The Codex substrate surface (`CODEX_SURFACE`) defines how instructions, skills, scripts, and hooks are structured within the harness tree `[harness2/substrate/codex.py:39-103]()`. Key elements include:
* `AGENTS.md`: Injected into every turn (capped at 8,000 tokens recommended, silently truncated by codex at 32,768 bytes) `[harness2/substrate/codex.py:39-46]()`.
* `.agents/skills`: Reusable workflows discovered via frontmatter triggers `[harness2/substrate/codex.py:47-55]()`.
* `scripts`: Deterministic helper scripts invoked as `python3 scripts/<name>.py` `[harness2/substrate/codex.py:75-80]()`.
* `.codex/hooks.json`: Lifecycle hooks acting inside the tool loop `[harness2/substrate/codex.py:58-72]()`.

The `materialise()` method stages these entries into a temporary scratch directory before copying them into the active workspace `[harness2/substrate/codex.py:120-147]()`.

Diagram: Codex Materialization Flow
```mermaid
graph TD
    TreeDir["tree_dir"] -->|HT.is_tree| CheckValid["Check AGENTS.md"]
    CheckValid -->|Valid| TempDir["tempfile.mkdtemp"]
    TempDir -->|Copy CODEX_ROOT_ENTRIES| CopyEntries["AGENTS.md, .agents, scripts, .codex"]
    CopyEntries --> ReturnInstall["Install(staging_dir, fingerprint, extras)"]

    style TreeDir fill:#fff,stroke:#000,stroke-width:1px
    style CheckValid fill:#fff,stroke:#000,stroke-width:1px
    style TempDir fill:#fff,stroke:#000,stroke-width:1px
    style CopyEntries fill:#fff,stroke:#000,stroke-width:1px
    style ReturnInstall fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[harness2/substrate/codex.py:39-103]()`, `[harness2/substrate/codex.py:120-147]()`

---

## 3. Execution Contract & CLI Parameters

Codex execution is driven by `exec_argv()`, which builds the argument list for the `codex exec` subcommand `[harness2/substrate/codex.py:149-174]()`. 

Important flags configured by the substrate include:
* `--model`: Selects the target model identifier `[harness2/substrate/codex.py:161-162]()`.
* `-c model_reasoning_effort`: Controls reasoning depth (e.g. `"high"`) `[harness2/substrate/codex.py:163-164]()`.
* `--skip-git-repo-check`: Bypasses git repository requirements inside the workspace `[harness2/substrate/codex.py:165]()`.
* `--dangerously-bypass-approvals-and-sandbox`: Disables interactive approval prompts and default sandboxing mechanisms to allow autonomous execution `[harness2/substrate/codex.py:166]()`.
* `--ephemeral` and `--json`: Ensures non-persistent session state and structured JSONL stream outputs `[harness2/substrate/codex.py:168-169]()`.
* `-C` and `--add-dir`: Sets the target workspace directory `[harness2/substrate/codex.py:170-174]()`.

Environment configuration is handled via `exec_env()`, which ensures runner and host secrets (such as judge API keys, bridge keys, and provider secrets) are scrubbed from agent subprocesses while maintaining proper path and authorization configurations `[harness2/substrate/codex.py:176-181](), [tests/test_subprocess_env.py:35-68]()`.

Sources: `[harness2/substrate/codex.py:149-181](), [tests/test_subprocess_env.py:35-68]()`

---

# Page: Third-Party Runners & Vendoring

# Third-Party Runners & Vendoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/README.md](dependencies/README.md)
- [tests/test_lab_nested_deliverables.py](tests/test_lab_nested_deliverables.py)
- [third_party/patches/harvey-labs-judge-vertex-anthropic.diff](third_party/patches/harvey-labs-judge-vertex-anthropic.diff)

</details>



## Purpose and Scope

This page documents section 6 of the Harness² wiki, covering how external benchmark runners are vendored, patched, and licensed under `third_party/` [dependencies/README.md:1-16](). 

Harness² integrates with external benchmark suites (such as Job-Bench, Harvey Labs, and WorkBuddy-Bench) by vendoring specific runner assets, compatibility patches, and upstream licenses [dependencies/README.md:7-13](). Research logic resides in `harness2/core/` and benchmark interfaces reside in `harness2/benchmarks/`, while derived runner integrations and compatibility layers are self-contained within `third_party/` [dependencies/README.md:1-16]().

For specific details, refer to the following child pages:
- [Baseline Harness Assets (jb_runner)](#6.1) — Details on `codex_base_harness` and `harness_baseline_oc` assets, system prompts, guardrails, memory, tools, and `harness.yaml`.
- [lab_runner and wb_runner Internals](#6.2) — Details on `lab_runner` and `wb_runner`, opencode render/session modules, `tts_lab` config, and WorkBuddy agent/config trees.
- [Patches, Licenses & Provenance](#6.3) — Diffs applied to upstream benchmarks, license inventories, and provenance checking via `third_party/patches/harvey-labs-judge-vertex-anthropic.diff` and `dependencies/ASSETS.json`.

Sources: [dependencies/README.md:1-16](), [tests/test_lab_nested_deliverables.py:41-78]()

---

## Vendored Directory Layout and Provenance

The `third_party/` directory houses derived benchmark runners, patches, and license notices, ensuring that setup works correctly outside of a source checkout [dependencies/README.md:3-16](). Upstream pins and hashes track provenance for reproducibility [tests/test_lab_nested_deliverables.py:65-73]().

```
dependencies/
  ├── ASSETS.json          <- Records bundled asset hashes [tests/test_lab_nested_deliverables.py:69-73]
  └── PINNED.md            <- Pinned upstream revisions and patches [dependencies/README.md:23]
third_party/
  ├── README.md            <- Overview of bundled third-party code [dependencies/README.md:1-16]
  ├── jb_runner/           <- Derived from Job-Bench/job-bench-eval [dependencies/README.md:9]
  │    ├── PROVENANCE.md   <- Job-bench runner asset tracking
  │    ├── run_benchmark_codex_cli_adapt.sh
  │    ├── codex_base_harness/
  │    └── harness_baseline_oc/
  ├── lab_runner/          <- Derived from harveyai/harvey-labs [dependencies/README.md:10]
  │    └── PROVENANCE.md   <- Harvey-labs runner asset tracking
  ├── wb_runner/           <- Derived from Tencent/workbuddy-bench [dependencies/README.md:11]
  ├── patches/             <- Compatibility changes applied to upstream repos [dependencies/README.md:12]
  │    └── harvey-labs-judge-vertex-anthropic.diff [tests/test_lab_nested_deliverables.py:43]
  └── licenses/            <- License copies covering patches and runners [dependencies/README.md:13]
```

Sources: [dependencies/README.md:1-23](), [tests/test_lab_nested_deliverables.py:41-78]()

---

## Architectural Mapping

### Diagram 1: Third-Party Runner Subsystems

```mermaid
graph TD
  A[""Third-Party Runners Parent Page""] --> B[""Job-Bench Assets jb_runner""]
  A --> C[""Harvey Labs Assets lab_runner""]
  A --> D[""WorkBuddy-Bench Assets wb_runner""]
  A --> E[""Patches & Licenses""]

  B --> B1[""third_party/jb_runner/run_benchmark_codex_cli_adapt.sh""]
  B --> B2[""third_party/jb_runner/codex_base_harness/""]
  B --> B3[""third_party/jb_runner/harness_baseline_oc/""]

  C --> C1[""third_party/lab_runner/""]
  D --> D1[""third_party/wb_runner/""]
  E --> E1[""third_party/patches/harvey-labs-judge-vertex-anthropic.dir""]
  E --> E2[""third_party/licenses/""]
  E --> E3[""dependencies/ASSETS.json""]
```

Sources: [dependencies/README.md:7-16](), [tests/test_lab_nested_deliverables.py:41-44]()

### Diagram 2: Code Entity and Patch Flow

```mermaid
graph TD
  F[""Upstream Harvey Labs Repo""] --> G[""third_party/patches/harvey-labs-judge-vertex-anthropic.diff""]
  G --> H[""evaluation/judge.py""]
  H --> I[""LabAdapter Evaluation""]
  I --> J[""tests/test_lab_nested_deliverables.py""]
  
  K[""Asset Verification""] --> L[""dependencies/ASSETS.json""]
  L --> M[""tests/test_lab_nested_deliverables.py:setUp()""]
```

Sources: [tests/test_lab_nested_deliverables.py:41-78](), [third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()

---

## Child Pages Overview

### 6.1 Baseline Harness Assets (`jb_runner`)
Covers the integration details of `codex_base_harness` and `harness_baseline_oc` under `third_party/jb_runner/`. This includes system prompts, guardrails, memory structures, tool guidance, plugins, scripts, sub-agents, and configuration via `harness.yaml`. For details, see [Baseline Harness Assets (jb_runner)](#6.1).

### 6.2 `lab_runner` and `wb_runner` Internals
Explores the opencode render and session modules, `tts_lab` configurations, and the WorkBuddy agent and configuration trees located in `third_party/lab_runner/` and `third_party/wb_runner/`. For details, see [lab_runner and wb_runner Internals](#6.2).

### 6.3 Patches, Licenses & Provenance
Details the compatibility diffs applied to upstream repositories (such as `third_party/patches/harvey-labs-judge-vertex-anthropic.diff`), the license inventory under `third_party/licenses/`, and provenance verification through `dependencies/ASSETS.json` and test validation. For details, see [Patches, Licenses & Provenance](#6.3).

Sources: [dependencies/README.md:1-23](), [tests/test_lab_nested_deliverables.py:41-78](), [third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()

---

# Page: Baseline Harness Assets (jb_runner)

# Baseline Harness Assets (jb_runner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/jb_opencode_runner.py](harness2/benchmarks/jb_opencode_runner.py)
- [harness2/benchmarks/jobbench.py](harness2/benchmarks/jobbench.py)
- [tests/test_jobbench_killed_rollout.py](tests/test_jobbench_killed_rollout.py)
- [tests/test_jobbench_rollout_isolation.py](tests/test_jobbench_rollout_isolation.py)

</details>



The purpose of this page is to document the third-party baseline harness assets located under `third_party/jb_runner/`, specifically covering `codex_base_harness` and `harness_baseline_oc`. These assets define the initial system prompt, guardrails, long-term memory, tool guidance, plugins, helper scripts, sub-agents, and the harness manifest (`harness.yaml`) used during JobBench (`jb`) evaluation runs, as integrated by `harness2/benchmarks/jobbench.py` [harness2/benchmarks/jobbench.py:46-52]().

---

## 1. OpenCode Baseline Harness Manifest (`harness.yaml`)

The JobBench OpenCode harness v0 baseline is defined by `third_party/jb_runner/harness_baseline_oc/harness.yaml` [third_party/jb_runner/harness_baseline_oc/harness.yaml:1-29](). This manifest declares the editable, evolvable components while leaving OpenCode's core CLI, tool implementations, and provider infrastructure frozen [third_party/jb_runner/harness_baseline_oc/harness.yaml:2-4]().

| Component Key | File / Directory Path | Description & Role |
| :--- | :--- | :--- |
| `system_prompt` | `systemprompt.md` | `c1` — OpenCode agent body, replacing the stock prompt [third_party/jb_runner/harness_baseline_oc/harness.yaml:8]() |
| `guardrails` | `guardrails.md` | `c6` — Always-on rules and constraints [third_party/jb_runner/harness_baseline_oc/harness.yaml:9]() |
| `long_term_memory` | `LongTermMEMORY.md` | `c3` — Durable domain facts [third_party/jb_runner/harness_baseline_oc/harness.yaml:10]() |
| `skills_dir` | `skills/` | `c6` — Reusable workflows (`.opencode/skills/<n>/SKILL.md`) [third_party/jb_runner/harness_baseline_oc/harness.yaml:11]() |
| `sub_agents_dir` | `sub_agents/` | `c5` — Delegated subagents (`.opencode/agent/<n>.md`) [third_party/jb_runner/harness_baseline_oc/harness.yaml:12]() |
| `scripts_dir` | `scripts/` | `c7` — Deterministic helper scripts run via Bash [third_party/jb_runner/harness_baseline_oc/harness.yaml:13]() |
| `tool_guidance` | `tool_descriptions/tool_guidance.md` | `c4` — Prose guidance about the OpenCode toolset [third_party/jb_runner/harness_baseline_oc/harness.yaml:14]() |
| `plugins_dir` | `plugin/` | `c8` — OpenCode plugins (TypeScript): custom tools & middleware hooks [third_party/jb_runner/harness_baseline_oc/harness.yaml:15-17]() |

The harness injects components in `APPEND` mode on top of OpenCode's stock provider prompt via `AGENTS.md` [third_party/jb_runner/harness_baseline_oc/harness.yaml:20-21](). It explicitly sets `agent_config_values: {}` to avoid overriding model temperature or step caps, preserving parity with original baseline runs [third_party/jb_runner/harness_baseline_oc/harness.yaml:22-25](). The default composition order for offline validation and preview is defined as `[system_prompt, guardrails, long_term_memory, skills]` [third_party/jb_runner/harness_baseline_oc/harness.yaml:27-29]().

### Diagram: Natural Language Space to Code Entity Space (`harness_baseline_oc`)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SystemPromptComponent"]
        B["AlwaysOnGuardrails"]
        C["DurableMemory"]
        D["ToolGuidanceProse"]
    end

    subgraph "CodeEntitySpace"
        E["third_party/jb_runner/harness_baseline_oc/systemprompt.md"]
        F["third_party/jb_runner/harness_baseline_oc/guardrails.md"]
        G["third_party/jb_runner/harness_baseline_oc/LongTermMEMORY.md"]
        H["third_party/jb_runner/harness_baseline_oc/tool_descriptions/tool_guidance.md"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `third_party/jb_runner/harness_baseline_oc/harness.yaml:1-30`

Sources:
- `third_party/jb_runner/harness_baseline_oc/harness.yaml:1-30`
- `harness2/benchmarks/jobbench.py:46-52`

---

## 2. Prose and Memory Components

In the v0 baseline, several prose files are initialized as empty placeholders awaiting population by the evolution loop:

*   **System Prompt (`systemprompt.md`)**: Main agent instructions (`c1`). Empty in v0, but supports template tokens such as `{{env_description}}`, `{{domain_focus}}`, `{{date}}`, and `{{working_directory}}` [third_party/jb_runner/harness_baseline_oc/systemprompt.md:1-4]().
*   **Guardrails (`guardrails.md`)**: Always-on safety or formatting rules (`c6`) [third_party/jb_runner/harness_baseline_oc/guardrails.md:1]().
*   **Long-Term Memory (`LongTermMEMORY.md`)**: Durable, general domain facts (`c3`), restricted from storing task-specific answers [third_party/jb_runner/harness_baseline_oc/LongTermMEMORY.md:1]().
*   **Tool Guidance (`tool_descriptions/tool_guidance.md`)**: Prose descriptions governing tool usage (`c4`) [third_party/jb_runner/harness_baseline_oc/tool_descriptions/tool_guidance.md:1]().

Sources: 
- `third_party/jb_runner/harness_baseline_oc/systemprompt.md:1-5`
- `third_party/jb_runner/harness_baseline_oc/guardrails.md:1-2`
- `third_party/jb_runner/harness_baseline_oc/LongTermMEMORY.md:1-2`
- `third_party/jb_runner/harness_baseline_oc/tool_descriptions/tool_guidance.md:1-2`

---

## 3. Advanced Extension Assets (Plugins, Scripts, and Sub-agents)

To handle complex tasks requiring deterministic validation or delegation, the harness supports extension directories:

*   **Plugins (`plugin/README.md`)**: OpenCode plugins (`c8`) written in TypeScript (`.ts`). They are auto-discovered from `.opencode/plugin/*.ts` [third_party/jb_runner/harness_baseline_oc/plugin/README.md:1-4](). Supported hook points include:
    *   `tool.execute.after`: Inspect or transform tool outputs (e.g., verifying workbook deliverables) [third_party/jb_runner/harness_baseline_oc/plugin/README.md:8-10]().
    *   `experimental.chat.system.transform`: Inject dynamic per-task guidance [third_party/jb_runner/harness_baseline_oc/plugin/README.md:10]().
    *   `tool`: Register new deterministic tools [third_party/jb_runner/harness_baseline_oc/plugin/README.md:11]().
    *   `chat.params`: Adjust model parameters [third_party/jb_runner/harness_baseline_oc/plugin/README.md:12]().
*   **Scripts (`scripts/README.md`)**: Deterministic helper scripts (`c7`) runnable via Bash (e.g., `python scripts/validate_workbook.py`) [third_party/jb_runner/harness_baseline_oc/scripts/README.md:1-7]().
*   **Sub-agents (`sub_agents/README.md`)**: Delegated subagents (`c5`) defined under `sub_agents/<name>/AGENT.md` with YAML frontmatter (`mode: subagent`) [third_party/jb_runner/harness_baseline_oc/sub_agents/README.md:1-4]().

Sources:
- `third_party/jb_runner/harness_baseline_oc/plugin/README.md:1-27`
- `third_party/jb_runner/harness_baseline_oc/scripts/README.md:1-7`
- `third_party/jb_runner/harness_baseline_oc/sub_agents/README.md:1-5`

---

## 4. Codex Base Harness (`codex_base_harness`)

The `codex_base_harness` provides a minimal instruction set for Codex-backed execution runs on JobBench. Its primary asset is `AGENTS.md`, which instructs the agent to follow task instructions within the task folder and write final deliverables to the designated output directory [third_party/jb_runner/codex_base_harness/AGENTS.md:1-2]().

### Diagram: Harness Materialization Flow

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        X["third_party/jb_runner/harness_baseline_oc/harness.yaml"]
        Y["third_party/jb_runner/harness_baseline_oc/plugin/README.md"]
        Z["third_party/jb_runner/codex_base_harness/AGENTS.md"]
    end

    subgraph "RuntimeWorkspace"
        W1[".opencode/plugin/"]
        W2[".opencode/agent/"]
        W3["AGENTS.md"]
    end

    X -->|Materializes| W3
    Y -->|CopiesTS| W1
    Z -->|BaselineInstructions| W3
```
Sources:
- `third_party/jb_runner/codex_base_harness/AGENTS.md:1-3`
- `third_party/jb_runner/harness_baseline_oc/harness.yaml:1-30`
- `third_party/jb_runner/harness_baseline_oc/plugin/README.md:1-4`

Sources:
- `third_party/jb_runner/codex_base_harness/AGENTS.md:1-3`
- `third_party/jb_runner/harness_baseline_oc/harness.yaml:1-30`

---

# Page: lab_runner and wb_runner Internals

# lab_runner and wb_runner Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/benchmarks/lab.py](harness2/benchmarks/lab.py)
- [harness2/benchmarks/workbuddy.py](harness2/benchmarks/workbuddy.py)

</details>



## Purpose and Scope

This page documents the internal mechanics of `lab_runner` and `wb_runner` within the Harness² benchmark integration layer. These modules bridge external benchmark environments—specifically the LAB legal-work benchmark and WorkBuddy-Bench—with execution substrates like the OpenCode executor and Harness² test-time adaptation loops. It covers workspace rendering, environment delta configurations, task metadata filtering, and WorkBuddy agent/configuration trees.

---

## 1. LAB Benchmark & Task JSON Stripping (`harness2/benchmarks/lab.py`)

The LAB benchmark adapter manages professional legal work tasks across practice areas such as antitrust, arbitration, banking, and restructuring [harness2/benchmarks/lab.py:15-135]. Upstream tools run in subprocesses, and task payloads are filtered before being exposed to the improver [harness2/benchmarks/lab.py:17-18].

The core mechanism for task loading strips grading criteria to prevent leakage during test-time adaptation [harness2/benchmarks/lab.py:18]. The adapter defines comprehensive prompt structures (`LAB_BASE`, `LAB_WORK_TYPES`, and `LAB_PRACTICE_AREAS`) that guide the agent in document analysis, review, drafting, and legal research [harness2/benchmarks/lab.py:48-116].

### Diagram: Natural Language Space to Code Entity Space: LAB Task Loading & Filtering

```mermaid
graph TD
    A["Raw Task Specification (Natural Language Space)"] -->|Loads JSON| B["task_json() in harness2/benchmarks/lab.py"]
    B -->|Strips 'criteria' Field| C["Filtered Task Payload"]
    C -->|Exposes to Improver| D["Proposer & Solver Rollout"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `harness2/benchmarks/lab.py:17-19`, `harness2/benchmarks/lab.py:48-116`

---

## 2. Document Parsing Shim (`opencode/scripts/read_doc.py`)

Because OpenCode lacks native parsing hooks for proprietary document formats, `read_doc.py` stands in for native harness reading tools [third_party/lab_runner/opencode/scripts/read_doc.py:1-10]. It extracts text from `.docx`, `.pdf`, `.pptx`, and `.xlsx` files [third_party/lab_runner/opencode/scripts/read_doc.py:20].

Execution can occur via two paths governed by the `--in` argument:
1. **Sandbox Execution (`parse_in_sandbox`)**: Runs a throwaway container with zero network access, mounting the target file read-only [third_party/lab_runner/opencode/scripts/read_doc.py:34-48].
2. **Host Execution (`parse_on_host`)**: Locates the sandbox parsers directory and executes parsing in-process [third_party/lab_runner/opencode/scripts/read_doc.py:58-83].

### Diagram: Natural Language Space to Code Entity Space: Document Parsing Resolution

```mermaid
graph TD
    A["Agent File Read Request (Natural Language Space)"] -->|Executes| B["main() in third_party/lab_runner/opencode/scripts/read_doc.py"]
    B -->|Inspects File Extension| C{"Is Extension in PARSEABLE?"}
    C -->|Yes| D{"Where to execute?"}
    C -->|No| E["Return raw text via read_text()"]
    D -->|sandbox| F["parse_in_sandbox() invoking container"]
    D -->|host| G["parse_on_host() importing parser modules"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `third_party/lab_runner/opencode/scripts/read_doc.py:20-104`

---

## 3. WorkBuddy-Bench Structure & Subsets (`harness2/benchmarks/workbuddy.py`)

`wb_runner` and the WorkBuddy adapter integrate office, web, and code subsets into Harness² [harness2/benchmarks/workbuddy.py:15-110]. Execution operates as a Harbor batch where one label corresponds to a rollout-store namespace and each batch generates a job YAML with `n_attempts=k` [harness2/benchmarks/workbuddy.py:15-20].

The `Subset` dataclass defines dataset identifiers, domain fields, deliverables, scoring mechanisms, and leak-prevention globs for each workload [harness2/benchmarks/workbuddy.py:67-82]:
- **Code**: Repository changes evaluated via rule-based tests [harness2/benchmarks/workbuddy.py:85-91].
- **Web**: Working web pages or apps evaluated via LLM judges [harness2/benchmarks/workbuddy.py:92-101].
- **Office**: Spreadsheets and documents written to disk, evaluated via rubrics [harness2/benchmarks/workbuddy.py:102-110].

### Diagram: Natural Language Space to Code Entity Space: WorkBuddy Subset Resolution

```mermaid
graph TD
    A["Benchmark Task Request (Natural Language Space)"] -->|Resolves Task| B["resolve_task() in harness2/benchmarks/workbuddy.py"]
    B -->|Queries Subset Index| C["SUBSETS dictionary in harness2/benchmarks/workbuddy.py"]
    C -->|Maps Dataset & Scoring| D["Harbor Batch Execution & RENDER module"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `harness2/benchmarks/workbuddy.py:15-110`, `harness2/benchmarks/workbuddy.py:134-146`

---

## 4. WorkBuddy Licensing & Provenance

The WorkBuddy-Bench components and associated agent configs operate under specific licensing terms [third_party/wb_runner/LICENSE:1-55]. The adapter configures agent execution trees and renderers analogous to `lab_runner`, mapping task definitions to solver rollouts while preserving upstream provenance, attribution notices, and territorial constraints [third_party/wb_runner/LICENSE:1-55].

Sources: `third_party/wb_runner/LICENSE:1-55`

---

# Page: Patches, Licenses & Provenance

# Patches, Licenses & Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/harvey-labs/LICENSE](tests/fixtures/harvey-labs/LICENSE)
- [tests/fixtures/harvey-labs/PROVENANCE.json](tests/fixtures/harvey-labs/PROVENANCE.json)
- [tests/test_lab_nested_deliverables.py](tests/test_lab_nested_deliverables.py)
- [third_party/patches/harvey-labs-judge-vertex-anthropic.diff](third_party/patches/harvey-labs-judge-vertex-anthropic.diff)

</details>



This page documents the third-party benchmark runners and substrates integrated into Harness², the specific patches applied to adapt them for enterprise environments (such as Google Cloud Vertex AI and token-rotation runtimes), the license inventory governing these vendored components, and the cryptographic provenance verification mechanisms implemented in `scripts/check_provenance.py` and validated via test fixtures.

---

## 1. Upstream Benchmark Patches & Modifications

Harness² vendors external benchmark runners under `third_party/`. To support features such as Vertex AI authentication via Application Default Credentials (ADC), extended reasoning/thinking caps for judge models, and dynamic OAuth token renewal, targeted diffs are applied to upstream repositories.

The following patches are maintained in `third_party/patches/`:
*   `harvey-labs-judge-vertex-anthropic.diff`: Modifies `evaluation/judge.py` to support `vertex-anthropic` and `vertex-google` providers, bypassing structured output restrictions on partner models and implementing adaptive thinking configurations (`[third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()`).
*   `job-bench-eval-judge.diff`: Updates `eval/judge.py` to support `reasoning_effort` via `extra_body` and expanded `max_completion_tokens` (65,536) for reasoning models.
*   `opencode-compat.diff`: Updates `packages/opencode/src/provider/transform.ts` to recognize adaptive effort levels for newer model variants.
*   `workbuddy-bench-runtime.diff`: Modifies `src/workbuddy_bench/proxy/config.py` to introduce `key_command`, `resolve_key_command()`, and `invalidate_key_command()` for handling short-lived tokens like `gcloud auth print-access-token`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace[""Natural Language Requirements""]
        Req1[""Vertex AI ADC & Anthropic Partner Models""]
        Req2[""Reasoning Budget for Thinking Judges""]
        Req3[""Short-lived OAuth Token Rotation""]
    end

    subgraph CodeEntitySpace[""Code Entity Space (third_party/patches/)""]
        P1[""harvey-labs-judge-vertex-anthropic.diff <br/> _detect_provider & _evaluate_anthropic_vertex""]
        P2[""job-bench-eval-judge.diff <br/> max_completion_tokens & reasoning_effort""]
        P3[""workbuddy-bench-runtime.diff <br/> resolve_key_command & BackendConfig""]
    end

    Req1 --> P1
    Req2 --> P2
    Req3 --> P3
```
*Sources: [third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()*

---

## 2. License Inventory & Third-Party Components

Vendored assets and runner codebases in Harness² carry specific licensing terms. The inventory below outlines the license types, sources, and applicable restrictions for each third-party component.

| Component / Path | License Type | Copyright / Holder | Key Terms & Restrictions |
| :--- | :--- | :--- | :--- |
| `third_party/jb_runner/` | Apache License 2.0 | Upstream JobBench Authors | Standard Apache 2.0 terms (attribution, modification notice). |
| `third_party/lab_runner/` | MIT License | Copyright (c) 2026 Harvey AI | Standard MIT terms (`[tests/fixtures/harvey-labs/LICENSE:1-21]()`). |
| `third_party/licenses/harvey-labs.LICENSE` | MIT License | Copyright (c) 2026 Harvey AI | Standard MIT terms (`[tests/fixtures/harvey-labs/LICENSE:1-21]()`). |
| `third_party/licenses/job-bench-eval.LICENSE` | Apache License 2.0 | Upstream Authors | Standard Apache 2.0 terms. |
| `third_party/licenses/opencode.LICENSE` | MIT License | Copyright (c) 2025 opencode | Standard MIT terms. |
| `third_party/licenses/workbuddy-bench.LICENSE` | Custom / Tencent | Copyright (C) 2026 Tencent | Includes additional territorial limitation: **WorkBuddy Bench IS NOT INTENDED FOR USE WITHIN THE EUROPEAN UNION**. |

*Sources: [tests/fixtures/harvey-labs/LICENSE:1-21]()*

---

## 3. Provenance Verification & Integrity Checking

To ensure that vendored runners, patches, and release assets have not been unexpectedly modified or corrupted, Harness² uses provenance checking utilities and test harnesses (`scripts/check_provenance.py` and `tests/test_lab_nested_deliverables.py`).

### Implementation & Data Flow

The provenance verification machinery validates expected commit hashes against `config.DEPENDENCY_PINS`, verifies individual file checksums listed in `PROVENANCE.json` files against disk contents, and cross-references patch checksums against `dependencies/ASSETS.json` (`[tests/test_lab_nested_deliverables.py:60-73]()`, `[tests/fixtures/harvey-labs/PROVENANCE.json:1-14]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace[""Provenance Policy Requirements""]
        Req1[""Commit Pin Verification""]
        Req2[""File SHA-256 Checksum Validation""]
        Req3[""Patch Asset Integrity""]
    end

    subgraph CodeEntitySpace[""Code Entity Space (tests/ & scripts/)""]
        C1[""LabNestedDeliverableTests.setUp <br/> config.DEPENDENCY_PINS""]
        C2[""PROVENANCE.json <br/> sha256 dictionary mapping""]
        C3[""dependencies/ASSETS.json <br/> hash of third_party/patches/*.diff""]
    end

    Req1 --> C1
    Req2 --> C2
    Req3 --> C3
```
*Sources: [tests/test_lab_nested_deliverables.py:60-73](), [tests/fixtures/harvey-labs/PROVENANCE.json:1-14]()*

---

# Page: Developer Workflow & Project Infrastructure

# Developer Workflow & Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/run_jobbench.sh](scripts/run_jobbench.sh)
- [scripts/run_lab.sh](scripts/run_lab.sh)
- [scripts/run_workbuddy.sh](scripts/run_workbuddy.sh)
- [tests/test_runner_seed.py](tests/test_runner_seed.py)

</details>



This page covers the development workflow, contribution guidelines, packaging structure, utility scripts, and project infrastructure for `harness2`. It serves as the parent page for detailed child pages regarding utility scripts, dependency pinning, testing suites, and experiment documentation assets.

Sources: `pyproject.toml:1-45` [pyproject.toml:1-44](), `.gitignore:1-20` [.gitignore:1-19]()

---

## 7.1. Scripts & Dependency Pinning

Utility scripts such as `scripts/run_jobbench.sh`, `scripts/run_lab.sh`, and `scripts/run_workbuddy.sh` provide end-to-end execution pathways for benchmark suites, orchestrating checks, adaptation, judging, and reporting [scripts/run_jobbench.sh:16-52](), [scripts/run_lab.sh:16-52](), [scripts/run_workbuddy.sh:16-53](). Dependency pinning, asset manifests, and environment directories are structured under `dependencies/` and managed alongside build metadata in `pyproject.toml`. Local artifacts and virtual environments are excluded via `.gitignore` [.gitignore:1-19]().

For details, see [Scripts & Dependency Pinning](#7.1).

### Packaging and Entrypoint Architecture
The following diagram illustrates how project metadata, execution shell scripts, and console scripts map to Python entrypoints in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ShellRunnerScripts"] --> B["ConsoleScripts"]
    end
    subgraph "CodeEntitySpace"
        A -->|invokes| C["run_jobbench.sh"]
        A -->|invokes| D["run_lab.sh"]
        B --> E["pyproject.toml"]
        E -->|registers| F["harness2.cli.run_sweep:main"]
    end
```
Sources: `scripts/run_jobbench.sh:16-52` [scripts/run_jobbench.sh:16-52](), `pyproject.toml:26-34` [pyproject.toml:26-34]()

---

## 7.2. Testing

End-to-end testing, seed propagation validation, and score-cache protocol fixtures are anchored by test modules such as `tests/test_runner_seed.py` and `tests/test_workflow.py` [tests/test_runner_seed.py:16-149](). These tests validate execution pathways across substrates, runner adapters, and harness states, ensuring regression-free iterative development.

For details, see [Testing](#7.2).

### Testing and Seed Protocol Workflow
The following diagram maps test infrastructure entities to their validation scope.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["SeedValidation"] --> H["WorkflowCoverage"]
    end
    subgraph "CodeEntitySpace"
        G -->|tested by| I["test_runner_seed.py"]
        H -->|tested by| J["test_workflow.py"]
        I -->|invokes| K["RunnerSeedTests"]
    end
```
Sources: `tests/test_runner_seed.py:62-150` [tests/test_runner_seed.py:62-149]()

---

## 7.3. Experiments & Documentation Assets

Reproduction protocols and experiment guides are maintained in `docs/EXPERIMENTS.md`, paired with branding and media assets necessary for reporting, benchmarking evaluation, and documentation generation.

For details, see [Experiments & Documentation Assets](#7.3).

Sources: `dependencies/README.md:1-1` [dependencies/README.md:1-1]()

---

## 7.4. Contributing & Packaging Governance

The project uses standard Python setuptools packaging via `pyproject.toml`, defining optional dependencies and console script entrypoints [pyproject.toml:5-34](). Contributions to the codebase follow the pull request review process and contributor license agreements outlined in `CONTRIBUTING.md`, governed under the terms of the Apache 2.0 `LICENSE` [CONTRIBUTING.md:1-33](), [LICENSE:1-126]().

### Contribution and Governance Pipeline
The following diagram maps the contribution process to the repository governance and validation files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L["ContributionGuidelines"] --> M["LicenseCompliance"]
    end
    subgraph "CodeEntitySpace"
        L -->|governed by| N["CONTRIBUTING.md"]
        M -->|defines terms| O["LICENSE"]
        N -->|linted by| P["tool.ruff"]
    end
```
Sources: `CONTRIBUTING.md:1-34` [CONTRIBUTING.md:1-33](), `LICENSE:1-126` [LICENSE:1-126](), `pyproject.toml:38-45` [pyproject.toml:38-44]()

---

# Page: Scripts & Dependency Pinning

# Scripts & Dependency Pinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/ASSETS.json](dependencies/ASSETS.json)
- [dependencies/README.md](dependencies/README.md)
- [scripts/render_readme_typing.py](scripts/render_readme_typing.py)

</details>



This leaf page details the project's dependency management, upstream asset pinning strategy, manifest cryptographic hashes, and utility scripts used for verification, setup bridging, and documentation asset generation.

---

## 1. Dependency Pinning & Upstream Manifests

Harness² relies on precise upstream repository pins, patches, and asset manifests to guarantee reproducible benchmark runs. The authoritative pin table and repository mappings are maintained in documentation and configuration files [dependencies/README.md:1-13]().

### Pinned Repositories & Integration
The following upstream repositories and integration roles are enforced during environment setup:

| Repository | Upstream License | Integration Role |
| :--- | :--- | :--- |
| `Job-Bench/job-bench-eval` [dependencies/README.md:9]() | Apache 2.0 [dependencies/README.md:9]() | Derived Codex shell runner, baseline harnesses, and judge patch [dependencies/README.md:9]() |
| `harveyai/harvey-labs` [dependencies/README.md:10]() | MIT [dependencies/README.md:10]() | Derived LAB runners and Vertex judge patch [dependencies/README.md:10]() |
| `Tencent/workbuddy-bench` [dependencies/README.md:11]() | Custom Tencent license [dependencies/README.md:11]() | Derived Harbor agents, harness configs, and runtime patch [dependencies/README.md:11]() |
| `anomalyco/opencode` [dependencies/README.md:12]() | MIT [dependencies/README.md:12]() | Runtime dependency and compatibility patch [dependencies/README.md:12]() |

Dataset licenses are separate from software licenses; data is downloaded from its upstream distribution and is not redistributed in Harness² [dependencies/README.md:18-19](). Generated model configuration, cloud credentials, local task partitions, and run artifacts are excluded from release assets [dependencies/README.md:20-21]().

### Asset Manifest (`ASSETS.json`)
Cryptographic SHA-256 digests for all third-party runner code, baseline harnesses, patches, and licenses are tracked in `dependencies/ASSETS.json` [dependencies/ASSETS.json:1-49](). This file ensures integrity verification across distributed environments. Examples of tracked paths include baseline harness configuration files [dependencies/ASSETS.json:7](), opencode runner modules [dependencies/ASSETS.json:18-23](), and patch files [dependencies/ASSETS.json:30-33]().

Sources: [dependencies/ASSETS.json:1-49](), [dependencies/README.md:1-23]()

---

## 2. Utility & Documentation Scripts

The `scripts/` directory houses maintenance, verification, and documentation generation utilities.

### README Typing Animation Renderer (`scripts/render_readme_typing.py`)
`render_readme_typing.py` uses the Python Imaging Library (`PIL`) to generate a `2560x256` GIF (displayed at `640x64` CSS pixels) illustrating the installation and setup flow (`assets/harness2-setup.gif`) [scripts/render_readme_typing.py:16-33](). 

Key implementation logic:
- Validates that documented commands match strings in `README.md` and `docs/BENCHMARKS.md` before proceeding [scripts/render_readme_typing.py:99-106]().
- Iterates over setup commands (`uv pip install -e '[render]'`, `harness2-setup jb`, `harness2 --bench jb --k 1 --mode parallel`) [scripts/render_readme_typing.py:38-42]().
- Uses `render_frame()` to draw custom-styled terminal windows with monospace fonts (`find_font()`), rounded rectangles, window controls, and typing cursors [scripts/render_readme_typing.py:45-89]().
- Quantizes frames into a shared palette and outputs an optimized animated GIF [scripts/render_readme_typing.py:108-131]().

Sources: [scripts/render_readme_typing.py:1-140]()

---

## 3. Provenance Verification & Execution Architecture

The following diagrams bridge the natural language specification of asset verification and setup routing to their concrete code entities.

### Diagram: Asset Manifest Verification Data Flow

```mermaid
graph TD
    RootPath["Path(__file__)"] --> LoadJson["json.loads() read dependencies/ASSETS.json"]
    LoadJson --> IterateAssets["Iterate path and SHA-256 digest pairs"]
    IterateAssets --> ReadFile["path.read_bytes()"]
    ReadFile --> ComputeHash["hashlib.sha256()"]
    ComputeHash --> Compare{"Match expected?"}
    Compare -- No --> Fail["Append to failures list and exit 1"]
    Compare -- Yes --> Pass["Print PASS count and exit 0"]
```
Sources: [dependencies/ASSETS.json:1-49]()

### Diagram: README Typing Animation Generation Flow

```mermaid
graph TD
    MainExec["scripts/render_readme_typing.py main()"] --> FindFont["find_font() locate monospace TTF"]
    FindFont --> ReadDocs["Read README.md & docs/BENCHMARKS.md"]
    ReadDocs --> ValidateCmds["Assert COMMANDS match documented strings"]
    ValidateCmds --> RenderFrames["render_frame() generate PIL Image frames"]
    RenderFrames --> QuantizePalette["Image.quantize(colors=256)"]
    QuantizePalette --> SaveGIF["Save assets/harness2-setup.gif"]
```
Sources: [scripts/render_readme_typing.py:92-136]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/harvey-labs/evaluation/judge.py.txt](tests/fixtures/harvey-labs/evaluation/judge.py.txt)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



## Purpose and Scope
This section details the end-to-end testing infrastructure for Harness², focusing on the core test suite defined in `tests/test_workflow.py` [tests/test_workflow.py:15-30]() and its utilization of the deterministic local adapter implementation in `harness2/demo.py` [harness2/demo.py:15-40](). The testing framework validates the paper's execution, evidence generation, library propagation, and adoption contracts without requiring external model APIs or live benchmark runtimes.

Sources: `tests/test_workflow.py:15-30`, `harness2/demo.py:15-40`

---

## Test Suite Architecture & Core Fixtures
The testing subsystem relies on `WorkflowTests`, a standard `unittest.TestCase` class that establishes a temporary directory workspace for each test run (`tests/test_workflow.py:31-38`). It instantiates `DemoAdapter` and `DemoProposer` to simulate iterative harness adaptation (`tests/test_workflow.py:36-37`).

```mermaid
graph TD
    WorkflowTests["WorkflowTests.setUp()"] --> TempDir["tempfile.TemporaryDirectory()"]
    TempDir --> DemoAdapter["DemoAdapter(root)"]
    TempDir --> DemoProposer["DemoProposer(channels['proposer'])"]
    DemoAdapter --> OpencodeSubstrate["OpencodeSubstrate()"]
    DemoAdapter --> BenchSpec["BenchSpec(name='demo')"]
```
*Diagram 1: Fixture initialization mapping test suites to core adapter and substrate classes.*

Sources: `tests/test_workflow.py:31-38`, `harness2/demo.py:41-53`

---

## End-to-End Workflow & Recursion Budget (`test_recursion_budget_and_resume`)
The method `WorkflowTests.test_recursion_budget_and_resume` exercises recursion depth parameters ($K$), validating both parallel aggregation (`agg`) and sequential (`seq`) execution modes (`tests/test_workflow.py:50-107`). 

### Execution and Resumption Data Flow
1. **Budget Iteration**: Tests execute over varying recursion limits ($K=1$ and $K=2$) via `schedule.run_domain` (`tests/test_workflow.py:58-60`, `tests/test_workflow.py:40-48`).
2. **Ledger Accounting**: Validates run metrics ($R$ and $P$) stored in `summary.json` for each task (`tests/test_workflow.py:63-73`).
3. **Resumption Verification**: Re-running the stream verifies that completed tasks are skipped (`status: "skipped"`), confirming idempotency and cache validity (`tests/test_workflow.py:81-87`).
4. **Repair Mechanics**: Modifying harness scripts or unlinking deliverables triggers targeted task recovery (`status: "ok"`) (`tests/test_workflow.py:95-106`).

```mermaid
graph TD
    RunDomain["schedule.run_domain()"] --> DemoAdapterExec["DemoAdapter.execute()"]
    DemoAdapterExec --> RunDir["Run Directory (run_id)"]
    RunDir --> Summarize["scripts/summarize.py"]
    Summarize --> Deliverable["answer.txt & trajectory.md"]
    Deliverable --> SummaryJSON["summary.json"]
    SummaryJSON --> ResumptionCheck{"Resumed Run?"}
    ResumptionCheck -- Yes --> Skipped["Task Status: skipped"]
    ResumptionCheck -- No --> Executed["Task Status: ok"]
```
*Diagram 2: End-to-end task execution and resumption flow across adapter and scheduler entities.*

Sources: `tests/test_workflow.py:50-107`, `harness2/demo.py:86-106`

---

## Evidence, Isolation, and Library Propagation (`test_complete_evidence_and_library_prefix`)
The test `WorkflowTests.test_complete_evidence_and_library_prefix` validates compliance with strict data leakage policies and state isolation requirements (`tests/test_workflow.py:108-147`).

### Key Validation Checks
* **Leak Glob Enforcement**: Ensures files matching leak patterns (e.g., `reference_answer.txt`) are excluded from reflective contexts (`tests/test_workflow.py:125`).
* **Grader Verdict Checks**: Calls `context.assert_tree_has_no_grader_verdicts` to assert that evaluation answers do not bleed into prompt contexts (`tests/test_workflow.py:128-129`).
* **Session Isolation**: Mocks `subprocess.run` for `OpencodeSubstrate` execution to verify that temporary environment variables (`XDG_DATA_HOME`) prevent cross-session database contamination (`tests/test_workflow.py:130-146`).

Sources: `tests/test_workflow.py:108-147`, `harness2/core/context.py`

---

## Extending the Test Suite & Adding Proposers
To add new test cases or extend `tests/test_workflow.py`, developers implement specialized subclasses of `Proposer` or extend `DemoAdapter` (`harness2/demo.py:41-161`).

### Extending Proposer Behavior
Custom proposers inherit from `Proposer` (`harness2/core/proposer.py`) and override the `call` method to handle specialized edit labels (`harness2/demo.py:120-161`). The test suite uses scripted feedback loops to test error recovery:
* **Error Handling**: `test_invalid_proposal_retries_with_feedback_and_accumulates_cost` injects invalid proposals to verify that error feedback is correctly piped back into subsequent iterations.
* **Library Integration**: New lessons and experience cues are validated via `Library` updates (`tests/test_workflow.py:25`).

Sources: `tests/test_workflow.py:148-230`, `harness2/demo.py:120-161`

---

# Page: Experiments & Documentation Assets

# Experiments & Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/harness2-setup.gif](assets/harness2-setup.gif)
- [assets/harness2-video.mp4](assets/harness2-video.mp4)
- [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md)

</details>



## Purpose & Scope

This page details the experimental reproduction protocol defined in `docs/EXPERIMENTS.md` [docs/EXPERIMENTS.md:1-122](), covering recursion budgets, task selection, reproducibility safeguards, network access policies, and execution persistence. It also indexes the repository's media, wordmark, GIF, and branding assets located under the `assets/` directory.

Sources: `docs/EXPERIMENTS.md:1-123`

---

## Experiment Protocol & Recursion Modes

Experiments evaluate recursive harness improvements across fixed model weights using specific budget and composition parameters. Both parallel and sequential recursion modes initialize with `k` reference executions using the baseline harness [docs/EXPERIMENTS.md:6-15]:

- **Parallel Recursion (`--mode parallel`)**: Proposes and probes `k` general invariant candidates and `k` domain-specific candidates independently. Each of the `k` compositions utilizes the full candidate pool and execution telemetry to produce a refined harness [docs/EXPERIMENTS.md:10-12].
- **Sequential Recursion (`--mode sequential`)**: Executes `k` successive Propose–Probe–Compose iterations, passing the refined harness and accumulated execution ledger forward to the next step [docs/EXPERIMENTS.md:13-15].

Domain-specific libraries persist lessons and adopted edits post-reflection. Tasks within each domain execute sequentially, reading only earlier ledger entries, while distinct domains execute concurrently based on worker allocation [docs/EXPERIMENTS.md:16-19].

| Option | Behavior / Description |
|---|---|
| `--k 1` | Single Propose–Probe–Compose iteration with post-adoption reflection [docs/EXPERIMENTS.md:23-23] |
| `--k K --mode parallel` | Explores `K` candidates per scope and yields `K` distinct compositions [docs/EXPERIMENTS.md:24-24] |
| `--k K --mode sequential` | Progressively refines the harness across `K` sequential steps [docs/EXPERIMENTS.md:25-25] |
| `--workers N` | Executes `N` domains concurrently while maintaining task order within domains [docs/EXPERIMENTS.md:26-26] |
| `--substrate cx` | Dispatches execution via Codex instead of the default OpenCode substrate [docs/EXPERIMENTS.md:27-27] |
| `--seed N` | Shuffles the task stream reproducibly (does not govern stochastic model sampling) [docs/EXPERIMENTS.md:28-28] |

```bash
export HARNESS2_RUNS_DIR=runs/lab-sequential-k3
harness2 --bench lab --k 3 --mode sequential --only-domains antitrust-competition --max-tasks 1
harness2-judge --bench lab --k 3 --mode sequential
harness2-report --bench lab --k 3 --mode sequential
```

Sources: `docs/EXPERIMENTS.md:1-43`

---

## Benchmark Automation & Wrapper Scripts

Running full benchmarks directly via the core CLI requires explicit orchestration flags. Wrapper shell scripts streamline execution across benchmarks (`lab`, `jobbench`, and `workbuddy`) by invoking setup, refinement, judging, and reporting stages sequentially [docs/EXPERIMENTS.md:54-56]:

- `scripts/run_lab.sh` [docs/EXPERIMENTS.md:59-59]
- `scripts/run_jobbench.sh` [docs/EXPERIMENTS.md:60-60]
- `scripts/run_workbuddy.sh` [docs/EXPERIMENTS.md:61-61]

Task selection knobs limit operational costs incurred by model API calls during rollouts and improvement loops [docs/EXPERIMENTS.md:44-48]:
- `--only-domains`: Limits execution to named domains [docs/EXPERIMENTS.md:50-50].
- `--max-tasks`: Restricts the task count **per domain** rather than globally [docs/EXPERIMENTS.md:51-51].
- `--dry-run`: Previews matching domains and task selections without generating model calls [docs/EXPERIMENTS.md:52-52].

Title: "Benchmark Automation Flow bridging Natural Language Space to Code Entity Space"
```mermaid
graph TD
    UserShellScript["UserShellScript"] -->|Calls| run_lab["scripts/run_lab.sh"]
    UserShellScript -->|Calls| run_jb["scripts/run_jobbench.sh"]
    UserShellScript -->|Calls| run_wb["scripts/run_workbuddy.sh"]
    run_lab -->|Executes| harness2_cli["harness2"]
    run_jb -->|Executes| harness2_cli
    run_wb -->|Executes| harness2_cli
    harness2_cli -->|Flags| only_domains["--only-domains"]
    harness2_cli -->|Flags| max_tasks["--max-tasks"]
    harness2_cli -->|Flags| dry_run["--dry-run"]
    
    subgraph NaturalLanguageSpace
        UserShellScript
    end
    
    subgraph CodeEntitySpace
        run_lab
        run_jb
        run_wb
        harness2_cli
        only_domains
        max_tasks
        dry_run
    end
```

Sources: `docs/EXPERIMENTS.md:44-63`

---

## Reproducibility, Partitioning & Dataset Pinned Revisions

To ensure cross-run comparability, configurations (including `HARNESS2_RUNS_DIR`, model selectors, and execution substrates) must remain invariant [docs/EXPERIMENTS.md:64-68].

### JobBench Dataset Versioning
JobBench datasets resolve at download time from Hugging Face rather than pinning to a specific Git commit [docs/EXPERIMENTS.md:70-71]. The download utility records the resolved Hugging Face revision at `dependencies/job-bench-eval/dataset/main/.harness2-download.json` [docs/EXPERIMENTS.md:71-73]. This revision hash must be published alongside experimental findings.

### Task Partitions
Users can generate reproducible, domain-stratified task partitions using `scripts/split_tasks.py` [docs/EXPERIMENTS.md:77-82]:

```bash
python scripts/split_tasks.py --bench lab --seed 42 --output splits/lab.json
harness2 --bench lab --split-file splits/lab.json --split test --mode parallel
```

The default train-test split fraction is `0.5`, and the script refuses to overwrite existing output files [docs/EXPERIMENTS.md:84-85].

### Baseline Evaluation
To evaluate improvements relative to the base harness, `harness2-judge --bases` scores the run namespace's reference executions, generating `base_judged.json` alongside `judged.json` [docs/EXPERIMENTS.md:89-91].

Title: "Reproducibility and Data Partition Pipeline bridging Natural Language Space to Code Entity Space"
```mermaid
graph TD
    JobBenchDownload["JobBenchDownload"] -->|WritesRevision| download_json["dependencies/job-bench-eval/dataset/main/.harness2-download.json"]
    split_script["scripts/split_tasks.py"] -->|Generates| split_json["splits/lab.json"]
    split_json -->|ConsumedBy| harness2_main["harness2"]
    judge_cli["harness2-judge"] -->|Flag --bases| base_judged["base_judged.json"]

    subgraph NaturalLanguageSpace
        JobBenchDownload
    end

    subgraph CodeEntitySpace
        split_script
        split_json
        harness2_main
        judge_cli
        base_judged
        download_json
    end
```

Sources: `docs/EXPERIMENTS.md:64-92`

---

## Environmental Constraints & Web Access Control

Because benchmark datasets and grading rubrics (such as JobBench's `RUBRICS.json`) are publicly accessible online, agents with network access can retrieve evaluation criteria during rollouts [docs/EXPERIMENTS.md:95-98]. To preserve experimental validity, network access should be restricted at the host or DNS level (e.g., via egress firewalls) for the following domains [docs/EXPERIMENTS.md:100-109]:
- `huggingface.co`, `hf.co`, and `*.hf.co` [docs/EXPERIMENTS.md:103-103]
- `github.com` and `raw.githubusercontent.com` [docs/EXPERIMENTS.md:104-104]

Note that initial environment setup requires network connectivity to download dependencies and datasets [docs/EXPERIMENTS.md:106-106]. Furthermore, because Codex executes with its sandbox disabled (`--substrate cx`), network restrictions must be enforced externally [docs/EXPERIMENTS.md:107-109].

Sources: `docs/EXPERIMENTS.md:93-110`

---

## Results, Output Directories, and Resumption

Default execution directories isolate outputs by benchmark, subset, and run configuration:
- LAB: `runs/lab/` [docs/EXPERIMENTS.md:113-113]
- JobBench: `runs/jb/` [docs/EXPERIMENTS.md:113-113]
- WorkBuddy-Bench: `runs/wb/<subset>/` [docs/EXPERIMENTS.md:113-114]

These directories store task summaries, execution artifacts, adopted harnesses, reflection ledger entries, and scored evaluations [docs/EXPERIMENTS.md:114-115]. Resuming an interrupted workflow requires re-executing the identical command; failed evaluations remain unscored rather than defaulting to zero [docs/EXPERIMENTS.md:117-118]. Changing models or task selections mandates a fresh `HARNESS2_RUNS_DIR` namespace [docs/EXPERIMENTS.md:118-119].

Sources: `docs/EXPERIMENTS.md:111-123`

---

## Documentation & Branding Assets

The repository includes branding, video, setup animations, and media assets under the `assets/` directory:
- `assets/logo.png`: Primary square high-resolution logo graphic [assets/logo.png:1-47]
- `assets/Harness2-wordmark.png`: Typography wordmark graphic embedded with C2PA digital provenance assertions (signing certificates, training algorithmic media claims, and claim generation metadata) [assets/Harness2-wordmark.png:1-41]
- `assets/harness2-video.mp4`: Containerized MP4 demonstration media asset capturing workflow walkthroughs [assets/harness2-video.mp4:1-152]
- `assets/harness2-setup.gif`: Animated GIF asset documenting the environment setup and preflight verification flow [assets/harness2-setup.gif:1-206]

Sources: `assets/Harness2-wordmark.png:1-41`, `assets/harness2-video.mp4:1-152`, `assets/logo.png:1-47`, `assets/harness2-setup.gif:1-206`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [harness2/core/recursion.py](harness2/core/recursion.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)

</details>



## Purpose and Scope
This page defines the foundational terminology, architectural abstractions, and core data structures used throughout the Harness² codebase. Each term is tied directly to its implementation, class definitions, and function signatures in the repository.

Sources: `README.md:19-33]`, `harness2/core/spec.py:15-20]()`

---

## 8.1 Architectural & Harness Definitions

* **Harness**: The software system wrapped around a language model that enables it to act as an agent, including prompts, tools, memory, skills, orchestration, and configuration files [README.md:19-21](). Represented programmatically as a file tree (`Tree = dict[str, str]`) [harness2/core/tree.py:31]() scoped to an editable surface.
* **Harnessing**: The iterative or recursive process of optimizing the harness surrounding fixed model weights to improve task execution [README.md:20-25]().
* **Surface / SurfaceSpec**: The definition of the editable components exposed by an agent framework, specifying file paths, capacity caps, frontmatter rules, and hook validations [harness2/core/tree.py:40-61]().
* **Guardrails**: One of the editable harness components controlling execution constraints, safety boundaries, and validation filters within the prompt/tool loop [README.md:70-73]().
* **Subagent**: A specialized downstream agent configuration that handles delegated work, defined in structural directories under agent frameworks [README.md:70-73](), [harness2/core/tree.py:69]().
* **Improvement Harness**: A persistent, evolving harness configuration updated via harnessing-level recursion to capture lessons and adopted edits across tasks [README.md:31-33]().

### Diagram: Natural Language Space to Code Entity Space - Harness Components

```mermaid
graph TD
    subgraph NaturalLanguage["NaturalLanguageSpace"]
    NL_Harness["HarnessSystem"]
    NL_Surface["EditableSurface"]
    NL_Component["HarnessComponents"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
    Code_Tree["dict[str, str] (harness2/core/tree.py:31)"]
    Code_SurfaceSpec["SurfaceSpec (harness2/core/tree.py:40-61)"]
    Code_ReadTree["read_tree() (harness2/core/tree.py:127-186)"]
    end

    NL_Harness --> Code_Tree
    NL_Surface --> Code_SurfaceSpec
    NL_Component --> Code_ReadTree
```

Sources: `README.md:19-73]`, `harness2/core/tree.py:31-61]`, `harness2/core/tree.py:127-186()`

---

## 8.2 Execution, Recursion & Budget Definitions

* **Propose–Probe–Compose**: The task-level recursion loop where candidate harness edits are proposed, probed for behavioral impact via identical execution contexts, and composed into a final refined harness [README.md:27-30]().
* **K ($k$):** The task-level recursion budget parameter controlling the number of base executions, candidates, and final steps [harness2/core/ledger.py:26-34]().
* **Mode**: The scheduling strategy for task-level recursion, supporting `agg` (parallel) and `seq` (sequential) execution modes [README.md:47-48](), [harness2/core/schedule.py:41-44](). The active namespace is instantiated via `Namespace` [harness2/core/schedule.py:85-94]().
* **Rollout**: A single execution of a solver agent on a task, encapsulated without score data inside `RunView` [harness2/core/spec.py:177-188]().
* **Probe**: An execution run used to evaluate the behavioral effects of proposed candidate edits [README.md:27-30]().
* **Composite**: The output of combining behavioral insights and edits from multiple probes into an upgraded harness [README.md:28-30]().
* **Stage**: An individual improvement phase within recursion tracking its label, dimension, tree state, and error metrics (`Stage`) [harness2/core/recursion.py:42-56](). Managed under task-level results via `ModeResult` [harness2/core/recursion.py:60-71]().
* **Ledger**: The budget accounting structure (`Ledger`) that tracks rollouts ($R = 4k$) and sessions ($P = 3k$) to enforce resource boundaries [harness2/core/ledger.py:15-132]().
* **Runmark**: Execution markers and run identifiers stored across stages and sessions to track provenance.
* **Scored / Judge**: Post-execution measurement of the chosen run's correctness via `Scored` [harness2/core/judge.py:38-51]() and `judge_one()` [harness2/core/judge.py:67-100]().

### Diagram: Natural Language Space to Code Entity Space - Recursion & Budget

```mermaid
graph TD
    subgraph NaturalLanguage["NaturalLanguageSpace"]
    NL_Recursion["ProposeProbeComposeLoop"]
    NL_Stage["ImprovementStage"]
    NL_Ledger["BudgetLedger"]
    NL_Rollout["AgentRolloutRunView"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
    Code_Recursion["recursion.py (harness2/core/recursion.py:15-19)"]
    Code_Stage["Stage (harness2/core/recursion.py:42-56)"]
    Code_Ledger["Ledger (harness2/core/ledger.py:15-132)"]
    Code_RunView["RunView (harness2/core/spec.py:177-188)"]
    end

    NL_Recursion --> Code_Recursion
    NL_Stage --> Code_Stage
    NL_Ledger --> Code_Ledger
    NL_Rollout --> Code_RunView
```

Sources: `README.md:27-48]`, `harness2/core/ledger.py:15-132]`, `harness2/core/recursion.py:15-56]`, `harness2/core/spec.py:177-188()`, `harness2/core/schedule.py:41-94]`, `harness2/core/judge.py:38-100()`

---

## 8.3 Benchmark & Seam Definitions

* **BenchSpec**: A static configuration object defining a benchmark and substrate pairing, including leak globs, prompt packs, and channel mappings (`BenchSpec`) [harness2/core/spec.py:133-150]().
* **Adapter**: The benchmark integration layer (`BenchmarkAdapter`) implementing the benchmark seam, isolating execution logic from core recursion rules [harness2/core/spec.py:15-20]().
* **Channel / ChannelSpec**: Specification for reaching a specific model via an execution channel (e.g., `opencode`, `claude_cli`) with associated effort and timeout bounds (`ChannelSpec`) [harness2/core/spec.py:37-49]().
* **Provenance**: The audit trail of edits, model calls, and workspace modifications linking candidate harnesses back to their originating proposal sessions.

Sources: `harness2/core/spec.py:15-49]`, `harness2/core/spec.py:133-150()`