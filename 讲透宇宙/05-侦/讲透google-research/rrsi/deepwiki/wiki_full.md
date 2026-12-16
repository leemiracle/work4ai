# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/rrsi_overview.png](assets/rrsi_overview.png)

</details>



The purpose of this page is to provide a high-level overview of RRSI (Regularized Recursive Self-Improvement), a framework for searching over LLM agent harnesses against fixed evaluation splits without overfitting [README.md:15-20]. This page introduces core architectural concepts, the repository layout, the `rrsi.py` CLI interface, and links to detailed child pages.

For installation instructions, per-domain virtual environments, and command-line usage, see [Getting Started and CLI](#1.1). For details on directory structures and runtime artifacts under `runs/`, see [Repository Layout and Runtime Artifacts](#1.2).

## Regularized Recursive Self-Improvement Architecture

An LLM agent's capability is largely defined by its harness: prompts, control flow, tools, memory, and context management wrapped around a frozen model [README.md:15-16]. Evolving harnesses against a fixed evolve set often causes severe overfitting, where large in-distribution gains shrink or vanish out of distribution [README.md:16-19]. RRSI maintains an open edit space while regularizing the search trajectory through proposal-side constraints and selection-side filters [README.md:19-30].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Analysis["Analyst & Digester"]
        NL_Propose["Proposer & Annealed Budget"]
        NL_Critic["Critic Leakage Screen"]
        NL_Eval["Parallel Trial Evaluation"]
        NL_Select["Noise-Adjusted Selection"]
    end

    subgraph "Code Entity Space"
        CE_Analysis["rrsi/analyst.py:digest"]
        CE_Propose["domains/coding/rrsi.json & rrsi/propose.py"]
        CE_Critic["rrsi/critic.py:screen"]
        CE_Eval["rrsi/evaluate.py:aggregate"]
        CE_Select["rrsi/selection.py:select"]
    end

    NL_Analysis -.-> CE_Analysis
    NL_Propose -.-> CE_Propose
    NL_Critic -.-> CE_Critic
    NL_Eval -.-> CE_Eval
    NL_Select -.-> CE_Select
```

Sources: [README.md:15-30](), [README.md:42-54]()

## Repository Layout and Components

The repository is organized into core search machinery, domain-specific adapters, and vendored third-party agent harnesses [README.md:9-36]. 

```mermaid
graph TD
    Root["root"] --> RRSI["rrsi/"]
    Root --> Domains["domains/"]
    Root --> ThirdParty["third_party/"]
    Root --> Assets["assets/"]

    RRSI --> R1["rrsi.py"]
    RRSI --> R2["rrsi/schedule.py"]
    RRSI --> R3["rrsi/evaluate.py"]
    RRSI --> R4["rrsi/history.py"]

    Domains --> D1["domains/coding/"]
    Domains --> D2["domains/workspace/"]
    Domains --> D3["domains/eng/"]

    ThirdParty --> TP1["third_party/archipelago/"]
    ThirdParty --> TP2["third_party/harbor_terminus2/"]
```

Sources: [README.md:9-14](), [README.md:38-55]()

## The `rrsi.py` CLI Interface

The primary entry point for managing search loops, baselines, and evaluation rounds is the `rrsi.py` command-line utility [README.md:83-93]. Every domain shares a common set of subcommands configured via `domains/<name>/rrsi.json` [README.md:83-92].

| Subcommand | Description | Code Reference |
| :--- | :--- | :--- |
| `smoke` | Executes liveness checks (compile, construct, tasks) | [README.md:86]() |
| `baseline` | Evaluates initial harness $H_0$ and seeds frontier | [README.md:87]() |
| `run` | Executes search rounds $0 \dots T-1$ (resumable) | [README.md:88]() |
| `status` | Prints current run status and metrics | [README.md:89]() |
| `readjudicate` | Re-applies selection logic to a stored round | [README.md:92]() |
| `reevaluate` | Re-measures trials after an infrastructure failure | [README.md:92]() |
| `calibrate` | Re-estimates noise variance $\delta$ | [README.md:53]() |

Sources: [README.md:53](), [README.md:83-93]()

## Links to Child Pages

- [Getting Started and CLI](#1.1) — Detailed installation steps, domain-specific virtual environments, environment variable configuration, and full `rrsi.py` subcommand reference.
- [Repository Layout and Runtime Artifacts](#1.2) — Complete directory mapping, inspection of the `runs/<domain>/` artifact tree (`frontier.json`, `jobs/`, `worktrees/`, edit log JSONL), and tracked vs gitignored files.

Sources: [README.md:58-110]()

---

# Page: Getting Started and CLI

# Getting Started and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope
This page covers the end-to-end installation of the RRSI (Regularized Recursive Self-Improvement) codebase, environment variable configuration for LLM backends, domain-specific virtual environment isolation, and the command-line interface (`rrsi.py`) subcommands used to manage, execute, and audit agent harness search runs.

Sources: [README.md:58-94]()

---

## Core Installation and Test Suite
The RRSI core search framework requires Python 3.10 or newer. Installation is performed by cloning the repository and installing the core package in editable mode with development dependencies.

```bash
git clone https://github.com/google-research/rrsi.git && cd rrsi
pip install -e ".[dev]"            # Install core search framework
python3 -m pytest tests            # Run verification tests
```

Sources: [README.md:58-66]()

---

## Per-Domain Virtual Environments
Different benchmark domains utilize isolated runtime environments due to heavy external dependencies (such as Docker orchestration harnesses or agentic Python runtimes):
- **Coding Domain (`domains/coding`)**: Requires a dedicated virtual environment containing `harbor` for Docker and tmux execution (`harbor>=0.18`).
- **Engineering and Workspace Domains (`domains/eng`, `domains/workspace`)**: Require a Python 3.11 environment with agentic packages installed via `pip install -e ".[agentic]"`, referenced by `RRSI_AGENT_PYTHON`.

```bash
# Coding domain setup
python3 -m venv domains/coding/.venv 
domains/coding/.venv/bin/pip install "harbor>=0.18"

# Workspace/Engineering domain environment reference
export RRSI_AGENT_PYTHON=~/venvs/rrsi-agentic/bin/python
```

Sources: [README.md:68-68](), [README.md:103-110]()

---

## Environment Variables and LLM Configuration
RRSI orchestrates models through LiteLLM and Vertex AI. The orchestrator, proposer, analyst, and critic models rely on Google Cloud Vertex AI configurations. Round-robin dispatch across multiple project accounts can be configured using `RRSI_VERTEX_PROJECTS`.

```bash
gcloud auth application-default login
export VERTEX_PROJECT="your-project-id" 
export VERTEXAI_PROJECT="your-project-id"
export VERTEX_LOCATION=global 
export VERTEXAI_LOCATION=global
export RRSI_VERTEX_PROJECTS="your-project-id"      # Comma-separated list for round-robin dispatch
```

Sources: [README.md:70-80]()

---

## Diagram: CLI Execution Flow to Code Entities
The following diagram maps the natural language command-line subcommands to their respective execution behaviors and runtime modules within the codebase.

```mermaid
graph TD
    CLI["rrsi.py CLI Entrypoint"] --> Smoke["smoke subcommand"]
    CLI --> Baseline["baseline subcommand"]
    CLI --> Run["run subcommand"]
    CLI --> Status["status subcommand"]
    CLI --> Readjudicate["readjudicate subcommand"]
    CLI --> Reevaluate["reevaluate subcommand"]
    CLI --> Calibrate["calibrate subcommand"]

    Smoke --> Liveness["Validate compile, construct, & tasks"]
    Baseline --> H0Eval["Evaluate H_0 & seed runs/<name>/frontier.json"]
    Run --> LoopExec["Execute rounds 0..T-1 via Run.round"]
    Status --> PrintStatus["Inspect runs/<name>/ progress"]
    Readjudicate --> Alg2["Re-apply Algorithm 2 selection rules"]
    Reevaluate --> ReMeasure["Re-measure trials after failure"]
    Calibrate --> NoiseDelta["Re-estimate noise band delta"]
```
Sources: [README.md:82-93]()

---

## `rrsi.py` CLI Subcommands Reference

All instances are invoked through `rrsi.py` by targeting a specific domain (`coding`, `workspace`, or `eng`). Hyperparameters defined in `domains/<name>/rrsi.json` can be overridden via command-line flags (e.g., `--T`, `--k`, `--delta`, `--beta1`).

### Subcommand Summary Table

| Subcommand | Description | Key Actions |
| :--- | :--- | :--- |
| `smoke` | Liveness and integration check | Compiles components, constructs agents, and executes a small subset of evaluation tasks. [README.md:86-86]() |
| `baseline` | Initializes search state | Evaluates the frozen starting harness $H_0$ across the evolve set and seeds `runs/<name>/frontier.json`. [README.md:87-87]() |
| `run` | Executes search rounds | Iterates through rounds $0 \dots T-1$. Resumable; creating a file at `runs/<name>/STOP` gracefully halts execution. [README.md:88-88]() |
| `status` | Reports run progress | Outputs current iteration, incumbent scores, and recent candidate yields from `runs/<name>/`. [README.md:89-89]() |
| `readjudicate` | Re-evaluates selection logic | Re-applies Algorithm 2 selection guards and cost rules to a stored round via `--t <t>`. [README.md:92-92]() |
| `reevaluate` | Infrastructure recovery | Re-measures trial performance for a specific round after an infrastructure failure via `--t <t>`. [README.md:92-92]() |
| `calibrate` | Variance calibration | Re-estimates evaluation noise $\delta$ when set to `null` using bootstrap resampling or repeated evaluations. [README.md:53-53]() |

Sources: [README.md:53-53](), [README.md:82-93]()

---

## Diagram: System Architecture and Environment Pipeline
This diagram bridges the conceptual domain instance execution model with the physical directory structures and runner environments.

```mermaid
graph TD
    EnvSetup["Environment Config & Auth"] --> DomainVenv["Per-Domain .venv / RRSI_AGENT_PYTHON"]
    DomainVenv --> CLIInvoke["python3 rrsi.py --domain <name> <subcommand>"]
    
    CLIInvoke --> CodingDomain["domains/coding/ (harbor + Docker)"]
    CLIInvoke --> EngDomain["domains/eng/ (EngDesign-Open)"]
    CLIInvoke --> WorkspaceDomain["domains/workspace/ (Harvey LAB)"]

    CodingDomain --> RunArtifacts["runs/<name>/ (frontier.json, edit history JSONL, worktrees/)"]
    EngDomain --> RunArtifacts
    WorkspaceDomain --> RunArtifacts
```
Sources: [README.md:68-68](), [README.md:82-93]()

---

# Page: Repository Layout and Runtime Artifacts

# Repository Layout and Runtime Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page covers the top-level structure of the `google-research/rrsi` repository, the organization of domain-specific adapters, and the runtime artifact tree generated inside `runs/<domain>/` during execution. It details the separation between tracked source code and ephemeral runtime outputs governed by `.gitignore`.

---

## 1. Repository Directory Map

The repository is organized into a core search engine module (`rrsi/`), domain adapters (`domains/`), vendored baseline harnesses (`third_party/`), tests (`tests/`), and documentation assets (`assets/`). The entry point for all CLI commands is the root-level script `rrsi.py`.

The following diagram maps the high-level system components and conceptual spaces to their concrete code entities in the repository layout:

### Diagram: Repository Structure and Code Entity Mapping

```mermaid
graph TD
    Root["Root Directory"] --> CLI["rrsi.py (CLI Entry Point)"]
    Root --> Core["rrsi/ (Search Engine Core)"]
    Root --> Domains["domains/ (Domain Adapters)"]
    Root --> ThirdParty["third_party/ (Vendored Harnesses H_0)"]
    Root --> Tests["tests/ (Test Suite)"]
    Root --> Assets["assets/ (Visuals and Diagrams)"]

    Core --> Analyst["rrsil/analyst.py & digester.py"]
    Core --> Proposer["rrsi/propose.py & schedule.py"]
    Core --> Critic["rrsi/critic.py"]
    Core --> Evaluator["rrsi/evaluate.py"]
    Core --> Selector["rrsi/selection.py"]
    Core --> GitOps["rrsi/gitops.py & driver.py"]

    Domains --> Coding["domains/coding/ (Terminal-Bench 2.1)"]
    Domains --> Workspace["domains/workspace/ (Harvey LAB)"]
    Domains --> Eng["domains/eng/ (EngDesign)"]

    Coding --> CodingConfig["domains/coding/rrsi.json"]
    Workspace --> WorkspaceConfig["domains/workspace/rrsi.json"]
    Eng --> EngConfig["domains/eng/rrsi.json"]

    ThirdParty --> Terminus["third_party/harbor_terminus2/"]
    ThirdParty --> Archipelago["third_party/archipelago/"]

    subgraph "Natural Language Space"
      NL_Core["Core Search Mechanics"]
      NL_Dom["Problem Domains"]
    end

    subgraph "Code Entity Space"
      Core
      Domains
    end

    NL_Core --- Core
    NL_Dom --- Domains
```
*Sources: [README.md:1-110]()*

---

## 2. Runtime Artifact Tree (`runs/<domain>/`)

When an RRSI instance executes (`baseline`, `run`, or `smoke`), it creates an isolated directory tree under `runs/<domain>/`. This directory holds state across rounds, enabling resume-safe execution and auditability of all candidate evaluations, git worktrees, and edit logs.

### Structure of `runs/<domain>/`

```
runs/
└── <domain>/
    ├── frontier.json          # Tracks current incumbent commit, round counter, and frontier state
    ├── history.jsonl          # Edit history log (one JSONL record per candidate/edit)
    ├── STOP                   # Sentinel file: touching this halts the run loop gracefully
    ├── jobs/                  # Per-trial execution logs and job outputs
    │   ├── round_00_cand_0/
    │   └── ...
    └── worktrees/             # Git worktree isolation directories for candidates
        ├── round_00_cand_0/
        └── ...
```

The data flow and lifecycle of runtime artifacts during a search round are illustrated below:

### Diagram: Runtime Artifact Generation and Lifecycle

```mermaid
graph TD
    Start["python3 rrsi.py --domain <name> run"] --> LoadFrontier["Load runs/<domain>/frontier.json"]
    LoadFrontier --> GitWorktree["Create git worktree in runs/<domain>/worktrees/"]
    GitWorktree --> ProposeEdits["Generate edits via rrsi/propose.py"]
    ProposeEdits --> ScreenCritic["Screen candidates via rrsi/critic.py"]
    ScreenCritic --> EvalTrials["Evaluate trials and write to runs/<domain>/jobs/"]
    EvalTrials --> LogHistory["Append record to runs/<domain>/history.jsonl"]
    LogHistory --> SelectWinner["Select winner via rrsi/selection.py"]
    SelectWinner --> UpdateFrontier["Fast-forward evolve/<name> and update frontier.json"]
    UpdateFrontier --> CheckStop{"File runs/<domain>/STOP exists?"}
    CheckStop -->|No| LoadFrontier
    CheckStop -->|Yes| Halt["Graceful termination"]

    subgraph "Artifact Store"
        LoadFrontier
        GitWorktree
        EvalTrials
        LogHistory
        UpdateFrontier
    end
```
*Sources: [README.md:83-93]()*

### Key Artifact Components

* **`frontier.json`**: Records the active global state of the search, including the current round index $t$, the commit hash of the incumbent harness $H_t$, and aggregated metrics.
* **`history.jsonl`**: Stores an append-only JSONL log containing every proposed edit, associated component tags, hypotheses, measured scores, cost variations, and verification verdicts [README.md:44()].
* **`worktrees/`**: Contains isolated git working directories (`[rrsi/gitops.py]`) where candidate harnesses are drafted, modified, and tested independently without polluting the main repository branch.
* **`jobs/`**: Houses raw logs, execution outputs, and per-trial telemetry produced by backend runners (such as `harbor` or domain-specific evaluation scripts) during parallel evaluation (`[rrsi/evaluate.py]`).

---

## 3. Tracked vs. Gitignored Files

To keep the repository clean and prevent large benchmark binaries, build caches, and ephemeral runtime outputs from being committed, the repository enforces a strict `.gitignore` policy.

### Summary of Gitignore Rules

| Pattern | Category | Description |
| :--- | :--- | :--- |
| `runs/` | Runtime State | Ephemeral execution outputs, worktrees, job logs, and `frontier.json` for all domains. |
| `__pycache__/`, `*.pyc` | Python Caches | Compiled bytecode generated during test execution and package loading. |
| `.venv`, `.venvs` | Virtual Environments | Local Python virtual environments per domain (e.g., `domains/coding/.venv`). |
| `domains/*/workspaces/`, `domains/*/logs/`, `domains/*/runs/` | Domain-Local Ephemera | Scratchpads, local execution logs, and run outputs local to specific domain directories. |
| `domains/eng/engdesign_bench*`, `domains/eng/Frontier-Engineering/`, `EngDesign/` | Large Benchmarks | Downloaded or compiled benchmark datasets and packaging directories for the engineering domain. |
| `harvey-labs/` | External Repositories | Cloned upstream repository checkout for the workspace domain (`[README.md:108-110]()`). |
| `domains/workspace/data/split_workspace.json` | Generated Data | Dynamically generated task splits for Harvey LAB evaluations. |

All source code files under `rrsi/`, domain configuration templates (`domains/*/rrsi.json`), evaluation harnesses under `third_party/`, and unit tests under `tests/` are fully tracked in version control.

Sources: [.gitignore:1-23](), [README.md:60-110]()

---

# Page: The RRSI Search Loop

# The RRSI Search Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the core search loop in **Regularized Recursive Self-Improvement (RRSI)**. Each round of the search loop executes a disciplined cycle to evolve agent harnesses without overfitting to the evaluation split [README.md:15-20](). 

This is a **PARENT page**. For detailed technical implementations, algorithms, and parameter configurations, please refer to the child pages linked in each section below.

---

## 1. The Round Lifecycle Overview

At each round $t$, the RRSI loop advances the incumbent harness $H_t$ through a structured sequence: analyzing past trial traces, proposing structural edits under an annealed budget, screening candidates via regex and LLM critics, evaluating performance across parallel trials, selecting the best candidate using noise-adjusted floors and cost rules, and fast-forwarding the git worktree [README.md:33-53]().

```mermaid
graph TD
    A["Analyze Traces"] --> B["Propose Candidates"]
    B --> C["Critic Screening"]
    C --> D["Parallel Evaluation"]
    D --> E["Selection & Calibration"]
    E --> F["Fast-Forward Worktree"]
    F --> A
```

Sources: [README.md:38-55]()

---

## 2. Sub-Stages of the RRSI Loop

### 2.1 Proposal Side: Analyst, Digester, Proposer
The proposal phase begins by digesting execution traces from previous rounds to identify failure modes and bottlenecks. The proposer then generates candidate modifications governed by an annealed edit budget, an edit history that prevents redrawing falsified hypotheses, and exploration directives for stalled runs [README.md:22-24]().

For deep dives into trace summarization and budget scheduling, see the child page:
* [Proposal Side: Analyst, Digester, Proposer](#2.1)

Sources: [README.md:42-47]()

### 2.2 Screening: Critic and Leakage Control
Before any candidate harness is evaluated on tasks, it undergoes rigorous screening to prevent test set leakage, prompt injection, or logic violations. This includes domain-specific regex denylists and LLM-based code reviews with bounded repair loops [README.md:25-26]().

For details on the critic pattern implementation, see the child page:
* [Screening: Critic and Leakage Control](#2.2)

Sources: [README.md:48-48]()

### 2.3 Evaluation and Aggregation
Candidates passing the critic are deployed across parallel evaluation trials. Per-trial rewards are aggregated, and robustness checks handle missing or invalid runs by assigning zero rewards while maintaining appropriate denominators [README.md:26-27]().

For details on trial aggregation and parallel execution, see the child page:
* [Evaluation and Aggregation](#2.3)

Sources: [README.md:42-49]()

### 2.4 Selection, Guards and Calibration
Once evaluated, candidate scores are weighed against the incumbent using a noise-adjusted floor, token-cost rules, within-band comparison rules, and non-compensatory domain guards. Concurrently, calibration steps estimate performance noise deltas ($\delta$) [README.md:27-29]().

For details on selection mechanics and noise calibration, see the child page:
* [Selection, Guards and Calibration](#2.4)

Sources: [README.md:50-54]()

### 2.5 Git Worktree Orchestration and Driver
The execution infrastructure isolates every candidate in an independent git worktree and branch. The driver coordinates round execution in a resume-safe manner, interfacing with LLM client wrappers and configuration loaders [README.md:35-36]().

For details on worktree isolation and orchestrating drivers, see the child page:
* [Git Worktree Orchestration and Driver](#2.5)

Sources: [README.md:35-36]()

---

# Page: Proposal Side: Analyst, Digester, Proposer

# Proposal Side: Analyst, Digester, Proposer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the proposal side of the Regularized Recursive Self-Improvement (RRSI) loop, focusing on how execution traces from evaluated harness candidates are processed, summarized, and translated into new candidate edits. Specifically, this section overviews trace analysis via `rrsi/analyst.py` and `rrsi/digester.py`, and edit generation via `rrsi/propose.py`.

As a parent page, this document provides a high-level architectural view. For deep technical details on the annealed edit budget, edit history tracking, tried sets, stall flags, prune sets, and component novelty scoring, see [Edit Budget, History and Components](#2.1.1).

---

## 1. Trace Analysis: Analyst and Digester

Before a new candidate harness can be proposed, the system evaluates the performance and failure modes of previous candidates using `rrsi/analyst.py` and `rrsi/digester.py`. The analyst inspects evaluation outputs, task logs, and failure traces to construct a structured diagnostic summary.

The digester aggregates raw execution telemetry across tasks, categorizing error types, execution timeouts, and assertion failures. This digest serves as the foundational text input for the proposer, ensuring that subsequent modifications target observed deficiencies rather than random variations.

### Diagram: Analyst and Digester Architecture

Title: "Trace Analysis Workflow to Code Entities"

```mermaid
graph TD
    RawTraces["Raw Task Execution Traces"] --> AnalystModule["rrsi/analyst.py:Analyze"]
    AnalystModule --> DigesterModule["rrsi/digester.py:DigestTraces"]
    DigesterModule --> StructuredSummary["Structured Failure Summary"]
    StructuredSummary --> ProposerInput["Proposer Context"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [README.md:46]()

---

## 2. Proposer Mechanics: Generating Edits

Once the diagnostic summary is prepared, `rrsi/propose.py` generates new candidate harness edits. The proposer operates under strict regularization constraints, conditioned on the complete edit history to prevent regenerating previously falsified hypotheses. 

The proposer outputs modifications spanning prompts, control flow, tool definitions, context management, and memory systems. Each proposed edit is tagged with its target component type, an explicit hypothesis, and a git diff.

### Diagram: Proposer and Component Validation

Title: "Proposer Pipeline to Code Entities"

```mermaid
graph TD
    StructuredSummary["Structured Failure Summary"] --> Proposer["rrsi/propose.py:ProposeEdits"]
    HistoryState["rrsi/history.py:History"] --> Proposer
    BudgetState["rrsi/schedule.py:edit_budget"] --> Proposer
    Proposer --> RawDiff["Candidate Git Diff"]
    RawDiff --> ComponentValidator["rrsi/components.py:ValidateTags"]
    ComponentValidator --> VerifiedCandidate["Validated Harness Candidate"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [README.md:43-47]()

---

## 3. Child Page Reference

For detailed technical specifications on scheduling, history management, and structural novelty, refer to the child page:

- [Edit Budget, History and Components](#2.1.1) — Covers `rrsi/schedule.py` for annealed budgets $b_t$, `rrsi/history.py` for tried sets $T_t$, stall flags, and prune sets $B_t$, and `rrsi/components.py` for component tagging and structural novelty $\nu_t$.

Sources: [README.md:42-51]()

---

# Page: Edit Budget, History and Components

# Edit Budget, History and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the proposal-side regularization mechanisms in RRSI, which constrain how the search trajectory moves through the open harness edit space without restricting the content of the harnesses themselves [README.md:19-23](). Specifically, it covers the annealed edit budget $b_t$ implemented in `rrsi/schedule.py`, the tracking of edit histories, tried sets, stall flags, and prune sets in `rrsi/history.py`, and the component tagging and structural novelty calculations in `rrsi/components.py` [README.md:42-53]().

Sources: [README.md:19-53]()

---

## 1. Annealed Edit Budget ($b_t$)

The edit budget caps the number of independent edits a single candidate harness may bundle during a round [README.md:22-23](). As the search progresses over rounds $t$, the budget anneals to control the complexity of proposed modifications [README.md:22-23]().

* **Implementation:** Managed by `rrsi/schedule.py` via the `edit_budget` function [README.md:43-43]().
* **Enforcement:** The budget limit is checked and enforced within the proposer's termination logic (`done()`) [README.md:43-43]().

```mermaid
graph TD
    A["RoundIndex_t"] --> B["rrsi/schedule.py:edit_budget"]
    B --> C["AnnealedBudget_b_t"]
    C --> D["ProposerDoneCheck"]
    D --> E["ProposeEdits"]
```

Sources: [README.md:22-23](), [README.md:42-43]()

---

## 2. Edit History, Tried Set, Stall Flag, and Prune Set

To prevent redundant exploration and manage ineffective machinery, RRSI maintains a structured edit history and auxiliary sets [README.md:23-29]() in `rrsi/history.py` [README.md:44-45]().

### History and Tried Set ($T_t$)
* **Data Structure:** Maintained by `rrsi/history.py: History`, recording one JSONL record per edit [README.md:44-44]().
* **Attribution:** Acceptance indicator $a = 1$ is recorded exclusively for edits belonging to the candidate that becomes $H_{t+1}$ [README.md:44-44]().
* **Tried Set ($T_t$):** Tracks attempted hypotheses to ensure falsified hypotheses are not redrawn by the proposer [README.md:23-24]().

### Stall Flag and Exploration Directives
* **Stall Detection:** The `stall_flag` in `rrsi/history.py` monitors recent yield $g_t$ [README.md:45-45]().
* **Exploration Redirects:** When a run stalls, exploration directives force the proposer to target components that have never been exercised [README.md:24-25](). These reserved slots are enforced directly in `rrsi/propose.py` [README.md:45-45]().

### Prune Set ($B_t$)
* **Identification:** `History.prune_set` identifies structural components or machinery that have stopped helping the agent over time [README.md:29-29]().
* **Removal:** The prune set $B_t$ is handed to the proposer alongside accepted machinery to explicitly guide their removal from the candidate harness [README.md:52-52]().

```mermaid
graph TD
    A["EditHistory_L_t"] --> B["rrsi/history.py:History"]
    B --> C["TriedSet_T_t"]
    B --> D["StallFlag_and_Yield"]
    B --> E["PruneSet_B_t"]
    D --> F["rrsi/propose.py"]
    E --> F
```

Sources: [README.md:23-29](), [README.md:44-45](), [README.md:52-52]()

---

## 3. Component Tagging and Novelty

Proposal generation relies on strict structural tagging and novelty metrics defined in `rrsi/components.py` [README.md:47-51]().

### Tagging and Validation
* **Metadata Tags:** Proposers tag each proposed edit with a `component`, a `hypothesis`, and a `diff` [README.md:47-47]().
* **Validation:** `rrsi/components.py` validates these tags directly against the generated git diff to ensure consistency and prevent hallucinated metadata [README.md:47-47]().

### Structural Novelty ($\nu_t$)
* **Definition:** Novelty $\nu_t$ measures structural component types that have never appeared in a winning edit [README.md:51-51]().
* **Component Space ($K_{\text{str}}$):** Evaluated over the set of structural categories $K_{\text{str}} = \{\text{client\_tool}, \text{skill}, \text{memory}, \text{subagent}\}$ [README.md:51-51]().

```mermaid
graph TD
    A["ProposerOutput"] --> B["rrsi/components.py:validate_tags"]
    B --> C["TagValidation"]
    A --> D["rrsi/components.py:novelty"]
    D --> E["StructuralNovelty_nu_t"]
```

Sources: [README.md:47-51]()

---

## 4. System Architecture and Data Flow

The following diagram bridges the natural language concepts of budget annealing, history tracking, and component novelty to their concrete code entities within the `rrsi` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["AnnealedEditBudget"]
        NL2["TriedSetAndHistory"]
        NL3["StallDetectionAndPruning"]
        NL4["ComponentNoveltyAndTags"]
    end

    subgraph "CodeEntitySpace"
        CE1["rrsi/schedule.py:edit_budget"]
        CE2["rrsi/history.py:History"]
        CE3["rrsi/history.py:prune_set"]
        CE4["rrsi/components.py:novelty"]
        CE5["rrsi/propose.py:done"]
    end

    NL1 --> CE1
    NL1 --> CE5
    NL2 --> CE2
    NL3 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [README.md:42-53]()

---

# Page: Screening: Critic and Leakage Control

# Screening: Critic and Leakage Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the implementation and operational mechanics of the critic subsystem defined in `rrsi/critic.py`. On the selection side of the Regularized Recursive Self-Improvement (RRSI) loop, the critic acts as an automated gatekeeper that screens every candidate harness for suite-specific logic leakage, hardcoded test exploits, and invalid structural modifications before any expensive trial evaluations are executed [README.md:25-29](). 

The screening pipeline combines static regex denylists, domain-specific `critic_patterns`, LLM-driven semantic review with bounded repair loops, and liveness validation checks (`smoke`) to ensure that search trajectories do not overfit via cheating or structural corruption [README.md:48-48](), [README.md:86-86]().

---

## 1. Critic Subsystem Architecture (`rrsi/critic.py`)

The critic module intercepts candidate harnesses after the proposal phase and before they enter the parallel trial evaluation pool [README.md:25-29](), [README.md:48-48](). Its primary objective is to detect evaluation leakage—situations where an agent harness attempts to inspect or memorize test suite structures, benchmark gold answers, or exploit evaluation harnesses rather than solving problems via general capabilities.

The architecture enforces a multi-layered verification pass:
1. **Static Regex Screening**: Scans diffs and modified files against forbidden patterns (`critic_patterns`) defined in domain configurations.
2. **LLM Semantic Review**: Dispatches the candidate diff and prompt modifications to an auditor model to evaluate intent and semantic integrity.
3. **Bounded Repair**: If minor infractions or structural fixable issues are detected, the critic triggers a bounded repair pass rather than an immediate outright rejection.
4. **Smoke Liveness Check**: Executes basic construct and compile checks via the CLI liveness subcommand [README.md:86-86]().

```mermaid
graph TD
    A["CandidateWorktree"] --> B["rrsi/critic.py"]
    B --> C["StaticRegexCheck"]
    C --> D["LLMSemanticReview"]
    D --> E{"InfractionDetected?"}
    E -- "Yes" --> F["BoundedRepairLoop"]
    F --> C
    E -- "No" --> G["SmokeLivenessCheck"]
    G --> H["EvaluationQueue"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:25-29](), [README.md:48-48](), [README.md:86-86]()

---

## 2. Regex Denylists and Domain `critic_patterns`

The first defense layer in `rrsi/critic.py` relies on deterministic regex denylists and domain-specific `critic_patterns`. These patterns target known leakage vectors across the three concrete instances (coding, engineering, and workspace domains) [README.md:34-34]().

Each domain configuration (`domains/<name>/rrsi.json`) specifies custom denylists that target environment-specific bypasses, such as:
* Accessing hidden test assertion files directly.
* Importing evaluation harnesses or mock grading modules into agent tool definitions.
* Hardcoding string responses matching known benchmark solutions.

When a candidate diff matches a rule in `critic_patterns`, it is immediately flagged, preventing the candidate from progressing to the evaluation phase without incurring LLM query costs.

```mermaid
graph TD
    subg1["NaturalLanguageSpace: Leakage & Exploit Intent"]
    subg2["CodeEntitySpace: Static Enforcement"]

    subg1 -->|"Pattern Definition"| subg2
    subg2 --> A["domains/coding/rrsi.json"]
    subg2 --> B["domains/eng/rrsi.json"]
    subg2 --> C["domains/workspace/rrsi.json"]
    A --> D["rrsi/critic.py"]
    B --> D
    C --> D
    D --> E["critic_patterns"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:34-34](), [README.md:48-48]()

---

## 3. LLM Review and Bounded Repair

Beyond deterministic regex matching, `rrsi/critic.py` implements an LLM-based audit stage. The auditor model analyzes the candidate's diff against the underlying task specifications and evaluation constraints [README.md:48-48]().

### Bounded Repair Mechanics
To prevent unnecessary rejection of promising architectural edits that contain accidental formatting or non-malicious policy violations, the critic supports **bounded repair**:
* **Inspection**: The critic prompt identifies the exact lines violating policy.
* **Repair Request**: If the violation is classified as correctable (e.g., an unintended debug import of a test utility), a bounded repair prompt is issued to rectify the file.
* **Iteration Limit**: Repair loops are strictly bounded by a maximum iteration count to prevent infinite prompt-repair cycles.
* **Final Verdict**: If repair fails to eliminate the violation within the budget, the candidate is rejected, and the event is logged to the trial history.

```mermaid
graph TD
    A["CandidateDiff"] --> B["rrsi/critic.py"]
    B --> C["LLMReviewerModel"]
    C --> D{"Verdict"}
    D -- "Pass" --> E["Approved"]
    D -- "Reject" --> F["DiscardCandidate"]
    D -- "Repairable" --> G["BoundedRepairFunction"]
    G --> H{"IterationWithinLimit?"}
    H -- "Yes" --> B
    H -- "No" --> F

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:48-48]()

---

## 4. Smoke Liveness Checks and Domain Validation Integration

Before a candidate is accepted into the active evaluation pool, `rrsi/critic.py` coordinates with domain adapters to run liveness checks (`smoke`) [README.md:86-86](). These checks ensure that the modified harness compiles correctly, instantiates required tool environments, and successfully executes a baseline liveness task without throwing unhandled exceptions.

Invoked via the command-line interface:
```bash
python3 rrsi.py --domain <coding|workspace|eng> smoke
```
This command compiles the environment, constructs the harness inside its designated git worktree, and runs a minimal task smoke test [README.md:35-35](), [README.md:86-86](). If the liveness check fails, the critic intercepts the failure, logs the diagnostic output, and marks the round candidate as invalid.

```mermaid
graph TD
    subg1["NaturalLanguageSpace: Operational Liveness Requirements"]
    subg2["CodeEntitySpace: Execution Pipeline"]

    subg1 -->|"Runtime Validation"| subg2
    subg2 --> A["rrsi.py"]
    A --> B["smoke"]
    B --> C["rrsi/critic.py"]
    C --> D["DomainAdapter"]
    D --> E["WorktreeValidation"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:35-35](), [README.md:48-48](), [README.md:86-86]()

---

# Page: Evaluation and Aggregation

# Evaluation and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



## Purpose and Scope
This page details the evaluation and aggregation mechanics implemented for the RRSI framework, focusing on `rrsi/evaluate.py` as outlined in `README.md`. The evaluation subsystem is responsible for executing candidate evaluations across parallel rounds, aggregating per-trial rewards into scalar metrics, robustly handling missing or invalid trials, and supporting infrastructure recovery via re-measurement (`reevaluate`).

---

## 1. Evaluation Architecture and Parallel Rounds
Candidate harnesses must be rigorously scored against a fixed evaluation set to prevent overfitting while producing reliable signals for selection. The evaluation process coordinates task execution across parallel threads or processes within a round, managing resource allocation and result collection [README.md:49]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Parallel Evaluation Round"] --> B["Thread Pool Execution"]
      B --> C["Trial Result Collection"]
    end
    subgraph "Code Entity Space"
      D["rrsi/evaluate.py"] --> E["Run.round"]
      E --> F["evaluate.py: aggregate"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: Bridging natural language evaluation concepts to code entities in `rrsi/evaluate.py`.*

Sources: `README.md:42-49`

---

## 2. Reward Aggregation and Missing Trials
Per-trial rewards are aggregated into a composite score for the candidate harness. To prevent penalizing a candidate unfairly due to transient infrastructure failures while maintaining strict evaluation rigor, missing or invalid trials are handled deterministically:

* **Weighted Per-Trial Rewards**: Each task execution yields a score weighted according to domain configuration (e.g., `w_s` weights in `domains/eng/rrsi.json`) [domains/eng/rrsi.json:14]().
* **Missing Trial Penalty**: A missing or failed trial is explicitly counted as `0` while retaining the full denominator of the evaluation set size [README.md:42]().
* **Invalid Rate Thresholds**: Domains define strict guard rails (such as `invalid_missing_frac` or maximum valid-rate drops) to reject candidates that produce excessive malformed outputs [domains/eng/rrsi.json:19]().

```mermaid
graph TD
    subgraph "Aggregation Pipeline"
      P["Raw Trial Outputs"] --> Q["Validation Check"]
      Q -->|Valid Trial| R["Weighted Reward Calculation"]
      Q -->|Missing / Invalid| S["Assign Score 0 with Full Denominator"]
      R --> T["Final Score Aggregation"]
      S --> T
    end
```
*Figure 2: Reward aggregation flow for valid and missing/invalid trials.*

Sources: `README.md:42`, `domains/eng/rrsi.json:14-19`

---

## 3. Re-measurement and Infrastructure Recovery
When infrastructure anomalies occur during a search round (e.g., network timeouts, API rate limits, or container crashes), re-measurement capabilities ensure the search loop can resume without corrupting history or state.

* **Re-evaluation CLI**: The `reevaluate --t <t>` command re-runs the evaluation suite for a specific historical round `t` using stored candidate artifacts [README.md:92]().
* **Readjudication**: Separately, `readjudicate --t <t>` re-applies selection logic to already computed trial scores without requiring re-execution [README.md:92]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      U["Infrastructure Failure Recovery"] --> V["Re-measure Round"]
      V --> W["Re-apply Selection Logic"]
    end
    subgraph "Code Entity Space"
      X["rrsi.py: reevaluate"] --> Y["rrsi/evaluate.py"]
      Y --> Z["rrsi.py: readjudicate"]
    end
    U -.-> X
    V -.-> Y
    W -.-> Z
```
*Figure 3: Recovery pipeline mapping command-line tools to evaluation modules.*

Sources: `README.md:92`

---

# Page: Selection, Guards and Calibration

# Selection, Guards and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



## Purpose and Scope

This section covers the selection and validation phase of the Regularized Recursive Self-Improvement (RRSI) search loop, implemented primarily in `rrsi/selection.py` and `rrsi/calibrate.py` [README.md:50-53](). Once candidate harness edits are evaluated across the evaluation split, the selection mechanism determines whether an incumbent harness ($\mathcal{H}_t$) should be updated to a candidate ($\mathcal{H}'$), or if search should retain the incumbent due to insufficient score gains, excessive cost penalties, guard violations, or evaluation noise.

---

## 1. Selection Mechanism (`rrsi/selection.py`)

The selection engine (`rrsi/selection.py`) processes evaluated candidates against the current incumbent using a multi-stage filtering process: noise-adjusted score floors, cost rules, within-band tie-breaking, and domain-specific non-compensatory guards [README.md:25-29, 50-54]().

### Noise-Adjusted Floor
To prevent accepting candidates whose performance gains are artifacts of evaluation variance, RRSI applies a noise-adjusted score floor [README.md:27, 50](). A candidate must exceed the incumbent's score by at least the noise band $\delta$ (or a scaled threshold $\delta_z \times \delta$) [README.md:53](). 

Hyperparameters governing this check (such as `delta` and `delta_z`) are defined per domain configuration [domains/eng/rrsi.json:10-11](). If `delta` is set to `null`, it is dynamically estimated via calibration [README.md:53]().

### Cost Rule
Raw score improvements alone are insufficient if they require excessive computational overhead. The cost rule penalizes candidates that introduce large token consumption or execution cost increases unless offset by measured performance gains [README.md:27, 50](). The relative cost change is weighted by cost coefficients (e.g., `w_c`) [domains/eng/rrsi.json:15]() against performance weights (`w_s`) [domains/eng/rrsi.json:14]() and structural novelty bonuses (`w_n`) [domains/eng/rrsi.json:16]().

### Within-Band Rules and Argmax
When multiple candidates fall within the evaluation noise band or present complex trade-offs, within-band rules dictate selection priority [README.md:50](). The system evaluates combined scores incorporating valid rates, novelty metrics ($\nu_t$), and cost penalties before taking the `argmax` over valid candidates [README.md:50, 51]().

```mermaid
graph TD
    subcode1["Code Entity Space"]
    Incumbent["H_t incumbent"] --> Evaluate["rrsi/evaluate.py: aggregate"]
    Candidate["Candidate harnesses"] --> Evaluate
    Evaluate --> Select["rrsi/selection.py: select()"]
    Select --> Floor["Noise-Adjusted Floor Check (delta)"]
    Floor --> Cost["Cost Rule Penalty Check (w_c)"]
    Cost --> WithinBand["Within-Band Rules & Novelty (w_n)"]
    WithinBand --> Winner["Fast-Forward to H_{t+1}"]
```
*Sources: [README.md:42-53](), [domains/eng/rrsi.json:10-16]()*

---

## 2. Domain Guards (`Domain.guards`)

In addition to core score and cost thresholds, candidates must pass domain-specific non-compensatory criteria known as guards (`Domain.guards`) [README.md:54](). These guardrails ensure that an agent does not regress in stability, structural compliance, or valid execution rates even if its aggregate task pass rate improves [README.md:54]().

Examples of domain guards configured in `rrsi.json` include:
* **Max Valid Rate Drop (`max_valid_rate_drop`)**: Restricts the maximum allowable degradation in valid trial execution rates [domains/eng/rrsi.json:24]().
* **Max No-Payload Rise (`max_no_payload_rise`)**: Caps the increase in runs failing to produce proper evaluation payloads [domains/eng/rrsi.json:25]().

```mermaid
graph TD
    subcode2["Code Entity Space"]
    Candidate["Evaluated Candidate"] --> GuardsCheck["Domain.guards Validation"]
    GuardsCheck --> ValidDrop["max_valid_rate_drop check"]
    GuardsCheck --> PayloadRise["max_no_payload_rise check"]
    ValidDrop -->|Pass| Accept["Candidate Qualified"]
    PayloadRise -->|Pass| Accept
    ValidDrop -->|Fail| Reject["Candidate Rejected"]
    PayloadRise -->|Fail| Reject
```
*Sources: [README.md:54](), [domains/eng/rrsi.json:24-25]()*

---

## 3. Calibration (`rrsi/calibrate.py`)

When the evaluation noise band parameter `delta` is set to `null` in the domain configuration (`domains/<domain>/rrsi.json`), the system invokes `rrsi/calibrate.py` to estimate the empirical noise threshold [README.md:53]().

### Delta Estimation
Calibration uses bootstrap resampling or repeated base evaluations over the fixed evaluation split to measure the variance of the aggregate score estimator (`rrsi/evaluate.py: aggregate`) [README.md:42, 53](). The resulting standard deviation or empirical confidence interval bounds establish the noise band $\delta$, ensuring that subsequent selection rounds reliably filter out statistical noise.

```mermaid
graph TD
    subcode3["Code Entity Space"]
    BaseEvals["Base Evaluation Trials"] --> CalibrateScript["rrsi/calibrate.py: estimate_delta()"]
    CalibrateScript --> Bootstrap["Bootstrap Resampling over Trials"]
    Bootstrap --> Variance["Compute Score Variance"]
    Variance --> SetDelta["Derive Noise Band delta"]
    SetDelta --> ConfigUpdate["Update Runtime / rrsi.json"]
```
*Sources: [README.md:42-53](), [domains/eng/rrsi.json:10]()*

---

# Page: Git Worktree Orchestration and Driver

# Git Worktree Orchestration and Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the core infrastructure modules of RRSI responsible for environment configuration, LLM API access, git-level candidate isolation, and resume-safe search loop execution: `rrsi/config.py`, `rrsi/llm.py`, `rrsi/gitops.py`, and `rrsi/driver.py` [README.md:35-50](). These components ensure that candidate harnesses run in clean, isolated filesystem and git environments, that LLM calls are robustly routed and load-balanced across Vertex AI projects, and that long-running search loops can be safely interrupted and resumed without state corruption [README.md:70-92]().

---

## 1. Configuration Management (`rrsi/config.py`)
The configuration subsystem parses domain-specific hyperparameters from `domains/<domain>/rrsi.json` and overlays command-line arguments and environment variables [README.md:83-92](). It manages global paths, model identifiers (`policy_model`, `ORCHESTRATOR_MODEL`), evaluation budgets (`--T`, `--k`), and noise floors (`--delta`) [README.md:53-92]().

```
+-------------------------------------------------------------+
| Natural Language Space: Domain Hyperparameters & CLI Flags  |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space: rrsi/config.py Configuration Loader      |
| - parse_config(domain_path)                                 |
| - DomainConfig dataclass                                    |
| - CLI argument mapping                                      |
+-------------------------------------------------------------+
```
*Figure 1: Configuration mapping from domain JSON files to runtime config objects.*

Sources: [README.md:83-92]()

---

## 2. LLM Abstraction and Routing (`rrsi/llm.py`)
The LLM gateway wraps LiteLLM and Vertex AI interfaces for the orchestrator roles (analyst, digester, proposer, critic) [README.md:70-79](). It supports round-robin load balancing across multiple comma-separated project IDs specified in `RRSI_VERTEX_PROJECTS`, handles retry policies, and logs token usage and costs [README.md:70-79]().

```
+-------------------------------------------------------------+
| Natural Language Space: Multi-Project LLM Routing           |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space: rrsi/llm.py Gateway                      |
| - call_llm(prompt, role)                                    |
| - rrsi_vertex_balancer()                                    |
| - track_tokens_and_cost()                                   |
+-------------------------------------------------------------+
```
*Figure 2: LLM routing integration mapping orchestrator requests to Vertex AI projects.*

Sources: [README.md:70-79]()

---

## 3. Git Worktree and Branch Isolation (`rrsi/gitops.py`)
To prevent interference between concurrent candidate evaluations, `rrsi/gitops.py` manages git worktrees and branch isolation [README.md:35-36](). Every candidate harness is drafted, screened, and evaluated in its own dedicated git worktree located under `runs/<domain>/worktrees/` on a branch branched off `evolve/<domain>` [README.md:35-36](). Upon selection, the winning candidate's branch is fast-forwarded into the incumbent branch, ensuring the incumbent is always a precise, auditable commit [README.md:35-36]().

```mermaid
graph TD
    A["IncumbentBranch(evolve/domain)"] -->| "git worktree add" | B["CandidateWorktree(runs/domain/worktrees/c1)"]
    A -->| "git worktree add" | C["CandidateWorktree(runs/domain/worktrees/c2)"]
    B -->| "Screen&Evaluate" | D["Candidate1Verdict"]
    C -->| "Screen&Evaluate" | E["Candidate2Verdict"]
    D -.->| "Selection Wins" | F["FastForward(evolve/domain)"]
```
*Figure 3: Git worktree branch isolation and fast-forward workflow.*

Sources: [README.md:35-36]()

---

## 4. Driver and Resume-Safe Round Execution (`rrsi/driver.py`)
The driver module (`rrsi/driver.py`) controls the round-by-round execution loop [README.md:83-92](). It coordinates the proposal phase, critic screening, parallel evaluation (`rrsi/evaluate.py`), and selection [README.md:46-50](). The loop is resume-safe: it checks persistent state stored in `runs/<domain>/frontier.json` and the edit history log JSONL [README.md:36-92](). If interrupted (or when a `STOP` sentinel file is detected at `runs/<domain>/STOP`), the driver gracefully halts and can be resumed without losing completed trial data [README.md:83-92]().

```mermaid
graph TD
    Start["CLICommand(run)"] --> Check["CheckRunsFolder(runs/domain/)"]
    Check --> Load["LoadFrontierAndHistory"]
    Load --> Loop{"Round < T & Not STOP"}
    Loop -->| "Continue" | Draft["DraftCandidates(gitops.py)"]
    Draft --> Screen["ScreenCandidates(critic.py)"]
    Screen --> Eval["EvaluateParallel(evaluate.py)"]
    Eval --> Select["SelectWinner(selection.py)"]
    Select --> Commit["FastForwardBranch(gitops.py)"]
    Commit --> Loop
    Loop -->| "STOP or Done" | Exit["SaveFrontierAndExit"]
```
*Figure 4: Resume-safe round execution data flow in the driver.*

Sources: [README.md:36-92]()

---

# Page: Domain Adapter Framework

# Domain Adapter Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



The Regularized Recursive Self-Improvement (RRSI) framework is designed to evolve LLM agent harnesses across various domains. This page provides a high-level overview of the `rrsi.domain.Domain` interface, the per-domain `rrsi.json` hyperparameters, and introduces the three concrete domains implemented in the codebase: Coding, Engineering, and Workspace. Each domain is adapted to the RRSI search loop through its specific `Domain` implementation and configuration.

The core idea is to provide a flexible structure that allows the RRSI search algorithm to operate on different types of agent tasks and environments without significant changes to the core search logic. This is achieved through a domain-specific adapter that translates domain-specific operations into a common interface.

## The `rrsi.domain.Domain` Interface

The `rrsi.domain.Domain` interface defines the contract that each specific domain must implement to integrate with the RRSI framework. This interface abstracts away the complexities of domain-specific execution, evaluation, and artifact management, allowing the RRSI search loop to interact with any domain uniformly.

Each domain provides its own `rrsi.json` file, which contains critical hyperparameters and configuration settings specific to that domain. These parameters govern aspects such as the number of evaluation trials (`k`), the noise band for selection (`delta`), and various weights for scoring (`w_s`, `w_c`). They also include domain-specific guards that prevent the selection of candidates that violate certain criteria, such as an unacceptable drop in valid rate or an increase in no-payload submissions [domains/eng/rrsi.json:24-25]().

### Domain-Specific Hyperparameters (`rrsi.json`)

Each domain has a `rrsi.json` file that defines its specific configuration for the RRSI search. These parameters control various aspects of the search, including:

*   **`T`**: Total number of rounds to run.
*   **`k`**: Number of trials per task for evaluation.
*   **`delta`**: The noise-adjusted floor, representing the minimum improvement required for a candidate to be considered better than the incumbent, accounting for evaluation variance. If set to `null`, it can be estimated using `rrsi/calibrate.py` [README.md:53]().
*   **`beta0`, `beta1`**: Parameters for the cost rule, which penalizes candidates that increase inference token usage without sufficient performance gain [README.md:52]().
*   **`w_s`, `w_c`**: Weights for the score and cost components in the combined score calculation.
*   **`max_valid_rate_drop`, `max_no_payload_rise`**: Domain-specific guards that prevent selection if the valid rate drops too much or the no-payload rate rises too much [domains/eng/rrsi.json:24-25]().

These parameters are crucial for tailoring the RRSI search to the unique characteristics and evaluation metrics of each domain.

Sources:
- [README.md:52-54]()
- [domains/eng/rrsi.json:1-28]()

## Concrete Domains

The RRSI framework currently supports three distinct domains, each with its own adapter implementation and specific set of tasks and evaluation protocols. These domains demonstrate the versatility of the `rrsi.domain.Domain` interface.

### Coding Domain (Terminal-Bench 2.1)

The Coding Domain focuses on tasks that involve interacting with a terminal environment, primarily using the Terminal-Bench 2.1 benchmark. This domain leverages `harbor` jobs for execution within Docker containers or `tmux` sessions. The tasks are defined in `data/tb21_tasks.txt`. The domain adapter handles the specifics of setting up the execution environment, running the agent, and collecting results.

For details, see [Coding Domain (Terminal-Bench 2.1)](#3.1).

Sources:
- [README.md:103-106]()

### Engineering Domain (EngDesign)

The Engineering Domain is built around the EngDesign benchmark, which consists of 61 EngDesign-Open tasks. This domain utilizes a specialized `harness_eng` (H_0) and interacts with an MCP gateway for task execution within a `bwrap` jail for security. The `rrsi.json` for this domain includes specific guards related to valid rate and no-submission rate.

For details, see [Engineering Domain (EngDesign)](#3.2).

Sources:
- [README.md:108-109]()
- [domains/eng/rrsi.json:24-25]()

### Workspace Domain

The Workspace Domain is designed for agents that operate in a document-work environment, exemplified by the Harvey LAB benchmark. This domain's adapter, `domains/workspace`, orchestrates the `workspace_driver` and uses an LLM judge for evaluation. It relies on `briefs/PATTERNS/SKILL` documentation and scripts like `render.py` and `produce.sh` for task setup and execution.

For details, see [Workspace Domain](#3.3).

Sources:
- [README.md:108-109]()

## Domain Adapter Framework Overview

The following diagram illustrates the high-level interaction between the RRSI core and the domain adapters.

```mermaid
graph TD
    subgraph "RRSI Core"
        A[rrsi.py CLI] --> B(RRSI Search Loop)
        B --> C(rrsi.domain.Domain Interface)
    end

    subgraph "Domain Adapters"
        C --> D{Coding Domain Adapter}
        C --> E{Engineering Domain Adapter}
        C --> F{Workspace Domain Adapter}
    end

    subgraph "Domain-Specific Resources"
        D --> D1[domains/coding/rrsi.json]
        D --> D2[data/tb21_tasks.txt]
        D --> D3[harbor jobs]
        E --> E1[domains/eng/rrsi.json]
        E --> E2[EngDesign-Open Tasks]
        E --> E3[harness_eng H_0]
        F --> F1[domains/workspace/rrsi.json]
        F --> F2[Harvey LAB]
        F --> F3[LLM Judge]
    end

    D --- D1
    D --- D2
    D --- D3
    E --- E1
    E --- E2
    E --- E3
    F --- F1
    F --- F2
    F --- F3
```
Title: RRSI Domain Adapter Framework
Sources:
- [README.md:34]()
- [domains/eng/rrsi.json:1-28]()

## Bridging Natural Language to Code Entities

The `rrsi.domain.Domain` interface acts as the crucial bridge between the abstract concept of a "domain" and its concrete implementation in code. Each domain adapter translates the generic requirements of the RRSI search loop into specific actions and configurations relevant to its environment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Domain' Concept"]
        NL2["'Coding Tasks'"]
        NL3["'Engineering Tasks'"]
        NL4["'Workspace Tasks'"]
        NL5["'Domain Configuration'"]
    end

    subgraph "Code Entity Space"
        CE1["rrsi.domain.Domain Interface"]
        CE2["domains/coding/DomainAdapter"]
        CE3["domains/eng/DomainAdapter"]
        CE4["domains/workspace/DomainAdapter"]
        CE5["rrsi.json files"]
        CE6["data/tb21_tasks.txt"]
        CE7["EngDesign-Open tasks"]
        CE8["Harvey LAB benchmark"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5

    CE2 --> CE6
    CE3 --> CE7
    CE4 --> CE8
```
Title: Natural Language to Code Entity Mapping for Domains
Sources:
- [README.md:34]()
- [domains/eng/rrsi.json:1-28]()

---

# Page: Coding Domain (Terminal-Bench 2.1)

# Coding Domain (Terminal-Bench 2.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/README.md](domains/coding/README.md)

</details>



The Coding Domain, specifically Terminal-Bench 2.1, is one of the concrete domains implemented within the RRSI framework. It focuses on evaluating and improving LLM agents on coding tasks. This page provides a high-level overview of its components and how it integrates with the broader RRSI system. For detailed information on specific aspects, refer to the linked child pages.

The primary goal of this domain is to evolve an agent harness capable of solving coding problems presented in a terminal environment. It uses Terminal-Bench 2.1 tasks for in-distribution evaluation and SWE-bench Verified for out-of-distribution evaluation.

Sources:
- [domains/coding/README.md:1-6]()

## Adapter and Harbor Jobs

The Coding Domain uses a domain adapter to interface with the RRSI framework. This adapter defines how tasks are executed, how results are collected, and how the environment is managed. Task execution within this domain is orchestrated through "harbor jobs" [domains/coding/README.md:23](). Each evaluation corresponds to a harbor job, which manages the execution of individual tasks. These jobs are responsible for running the agent harness against a specific coding task within a containerized environment.

A key component of the Coding Domain is its reliance on `harbor`, a tool for managing and executing agent harnesses. The starting harness `H_0` for this domain is the Terminus-2 agent, located at `third_party/harbor_terminus2/` [domains/coding/README.md:4](). `harbor` pulls necessary benchmarks like `terminal-bench/terminal-bench-2-1` and `swe-bench/swe-bench-verified` on first use [domains/coding/README.md:11]().

Sources:
- [domains/coding/README.md:4-5]()
- [domains/coding/README.md:11]()
- [domains/coding/README.md:23]()

## Docker and Tmux Execution

Task execution in the Coding Domain heavily relies on Docker and `tmux`. Each task's container is driven through a `tmux` session [domains/coding/README.md:10](), providing an interactive terminal environment for the agent. Docker containers ensure isolated and reproducible execution environments for each coding task. The `bin/docker` script wraps `sudo -E docker` to manage Docker commands [domains/coding/README.md:10]().

After a run, `scripts/cleanup_docker.sh` is used to remove any leftover task containers and Docker Compose networks, preventing resource exhaustion [domains/coding/README.md:23]().

Sources:
- [domains/coding/README.md:10]()
- [domains/coding/README.md:23]()

## Terminal-Bench 2.1 Tasks

The in-distribution evolve set for the Coding Domain consists of all 89 Terminal-Bench 2.1 tasks, defined in `data/tb21_tasks.txt` [domains/coding/README.md:3](). For each task, `k = 2` trials are conducted [domains/coding/README.md:3](). The score for these tasks is the fraction of trials where the hidden unit tests pass, with missing or crashed trials counting as failures [domains/coding/README.md:5]().

Sources:
- [domains/coding/README.md:3]()
- [domains/coding/README.md:5]()

## Cleanup Scripts

To maintain a clean and functional environment, the Coding Domain includes cleanup scripts. Specifically, `scripts/cleanup_docker.sh` is crucial for removing residual Docker containers and networks after a run. This prevents issues like Docker's address pool exhaustion, which can lead to subsequent evaluations failing [domains/coding/README.md:23]().

Sources:
- [domains/coding/README.md:23]()

## SWE-bench OOD Evaluation

The out-of-distribution (OOD) evaluation for the Coding Domain is performed using SWE-bench Verified, which comprises 500 instances [domains/coding/README.md:6](). This evaluation measures the "resolve rate" of the agent. The process involves running both the initial harness `H_0` and the current incumbent agent on SWE-bench Verified tasks. The results are then summarized by `scripts/swe_summary.py`.

For details on the SWE-bench OOD evaluation process, see [SWE-bench OOD Evaluation](#3.1.1).

Sources:
- [domains/coding/README.md:6]()
- [domains/coding/README.md:20]()

### Diagram: Coding Domain Components

```mermaid
graph TD
    subgraph "RRSI Framework"
        RRSI_CLI["rrsi.py CLI"]
        RRSI_LOOP["RRSI Search Loop"]
    end

    subgraph "Coding Domain (Terminal-Bench 2.1)"
        CODING_ADAPTER["Domain Adapter"]
        HARBOR_JOBS["Harbor Jobs"]
        DOCKER_TMUX["Docker/tmux Execution"]
        TB21_TASKS["data/tb21_tasks.txt (89 tasks)"]
        SWE_BENCH_OOD["SWE-bench Verified (OOD)"]
        CLEANUP_SCRIPTS["scripts/cleanup_docker.sh"]
        BIN_DOCKER["bin/docker"]
        HARBOR_H0["third_party/harbor_terminus2:AgentHarness (H_0)"]
    end

    RRSI_CLI --> CODING_ADAPTER
    RRSI_LOOP --> CODING_ADAPTER
    CODING_ADAPTER --> HARBOR_JOBS
    HARBOR_JOBS --> DOCKER_TMUX
    DOCKER_TMUX --> TB21_TASKS
    DOCKER_TMUX --> SWE_BENCH_OOD
    DOCKER_TMUX --> BIN_DOCKER
    HARBOR_JOBS --> HARBOR_H0
    CLEANUP_SCRIPTS --> DOCKER_TMUX

    subgraph "Evaluation Scripts"
        SWE_EVAL_SH["scripts/swe_eval.sh"]
        SWE_SUMMARY_PY["scripts/swe_summary.py"]
    end

    SWE_EVAL_SH --> SWE_BENCH_OOD
    SWE_EVAL_SH --> SWE_SUMMARY_PY
```
Sources:
- [domains/coding/README.md:3-6]()
- [domains/coding/README.md:10]()
- [domains/coding/README.md:20]()
- [domains/coding/README.md:23]()

### Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CODING_DOMAIN["Coding Domain"]
        NL_IN_DIST_EVAL["In-Distribution Evaluation"]
        NL_OOD_EVAL["Out-of-Distribution Evaluation"]
        NL_AGENT_HARNESS["Agent Harness"]
        NL_TASK_EXECUTION["Task Execution Environment"]
        NL_CLEANUP["Environment Cleanup"]
    end

    subgraph "Code Entity Space"
        CE_DOMAIN_ADAPTER["domains/coding/ (Adapter)"]
        CE_TB21_TASKS["data/tb21_tasks.txt"]
        CE_SWE_EVAL_SH["domains/coding/scripts/swe_eval.sh"]
        CE_HARBOR_H0["third_party/harbor_terminus2:AgentHarness"]
        CE_DOCKER_TMUX["Docker/tmux (bin/docker)"]
        CE_CLEANUP_DOCKER["scripts/cleanup_docker.sh"]
    end

    NL_CODING_DOMAIN --> CE_DOMAIN_ADAPTER
    NL_IN_DIST_EVAL --> CE_TB21_TASKS
    NL_OOD_EVAL --> CE_SWE_EVAL_SH
    NL_AGENT_HARNESS --> CE_HARBOR_H0
    NL_TASK_EXECUTION --> CE_DOCKER_TMUX
    NL_CLEANUP --> CE_CLEANUP_DOCKER
```
Sources:
- [domains/coding/README.md:3-6]()
- [domains/coding/README.md:10]()
- [domains/coding/README.md:20]()
- [domains/coding/README.md:23]()

---

# Page: SWE-bench OOD Evaluation

# SWE-bench OOD Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/scripts/swe_eval.sh](domains/coding/scripts/swe_eval.sh)

</details>



This page details the process for evaluating the out-of-distribution (OOD) performance of the coding domain's evolved agents on the SWE-bench Verified dataset. Specifically, it covers the `domains/coding/scripts/swe_eval.sh`, `run_eval.sh`, and `swe_summary.py` scripts, which compare the resolve rates of the base (initial) and incumbent (best evolved) worktree arms.

## Purpose and Scope

The primary goal of this evaluation is to measure how well the evolved agent (incumbent) generalizes to a challenging, unseen dataset (SWE-bench Verified) compared to the initial agent (base). This helps assess the effectiveness of the RRSI search loop in improving agent performance beyond the training distribution. The evaluation involves:
1.  Setting up isolated Git worktrees for both the base and incumbent agents.
2.  Running each agent against the SWE-bench Verified dataset.
3.  Summarizing the resolve rates for both agents.

Sources:
- [domains/coding/scripts/swe_eval.sh:14-16]()

## Evaluation Workflow

The SWE-bench OOD evaluation is orchestrated by the `swe_eval.sh` script [domains/coding/scripts/swe_eval.sh:1-33](). This script automates the process of checking out the base and incumbent commits, running the evaluation for each, and then generating a summary.

### Workflow Diagram

```mermaid
graph TD
    A[Start swe_eval.sh] --> B{Determine Base and Incumbent Commits};
    B --> C1[Create Worktree for Base];
    B --> C2[Create Worktree for Incumbent];
    C1 --> D1[Run Evaluation for Base];
    C2 --> D2[Run Evaluation for Incumbent];
    D1 --> E[Collect Base Results];
    D2 --> F[Collect Incumbent Results];
    E & F --> G[Generate Summary with swe_summary.py];
    G --> H[End];

    subgraph "Worktree Setup"
        C1 -- "git worktree add" --> C1_wt["$RUNS/worktrees/swe_base"];
        C2 -- "git worktree add" --> C2_wt["$RUNS/worktrees/swe_best"];
    end

    subgraph "Evaluation Execution"
        D1 -- "cd $wt/domains/coding && scripts/run_eval.sh" --> D1_eval["swe_base evaluation"];
        D2 -- "cd $wt/domains/coding && scripts/run_eval.sh" --> D2_eval["swe_best evaluation"];
    end

    subgraph "Result Aggregation"
        G -- "python3 swe_summary.py" --> G_summary["Resolve Rate Summary"];
    end
```
**Diagram 1: SWE-bench OOD Evaluation Workflow**

Sources:
- [domains/coding/scripts/swe_eval.sh:26-33]()

### 1. Determining Base and Incumbent Commits

The `swe_eval.sh` script first identifies the Git commits corresponding to the base and incumbent agents.
*   **Base Commit**: This is the commit of the initial harness, typically the first commit in the `frontier.json`'s trajectory. It's extracted using `python3 -c "import json;print(json.load(open('$RUNS/frontier.json'))['trajectory'][0]['commit'])"` [domains/coding/scripts/swe_eval.sh:22]().
*   **Incumbent Commit**: This is the commit of the best-performing agent found so far by the RRSI search loop, as recorded in the `incumbent` field of `frontier.json`. It's extracted using `python3 -c "import json;print(json.load(open('$RUNS/frontier.json'))['incumbent']['commit'])"` [domains/coding/scripts/swe_eval.sh:23]().

The `frontier.json` file is a core artifact of the RRSI system, tracking the evolution of agents and their performance.

Sources:
- [domains/coding/scripts/swe_eval.sh:22-23]()

### 2. Worktree Setup

For each arm (base and incumbent), a separate Git worktree is created. This ensures that each evaluation runs in an isolated environment, preventing interference between different agent versions.
*   The worktrees are named `swe_base` and `swe_best` and are created under `$RUNS/worktrees/` [domains/coding/scripts/swe_eval.sh:26-29]().
*   `git worktree add --detach "$wt" "$commit"` is used to create a detached worktree at the specified commit [domains/coding/scripts/swe_eval.sh:29](). The `--detach` flag ensures the worktree is not tied to a specific branch.
*   Any existing worktree with the same name is removed first to ensure a clean setup [domains/coding/scripts/swe_eval.sh:28]().

Sources:
- [domains/coding/scripts/swe_eval.sh:26-29]()

### 3. Evaluation Execution (`run_eval.sh`)

Once the worktrees are set up, the `run_eval.sh` script within each worktree's `domains/coding` directory is invoked [domains/coding/scripts/swe_eval.sh:31](). This script is responsible for running the actual evaluation against the SWE-bench Verified dataset.

The `run_eval.sh` script takes several arguments:
*   `"swe_$name"`: A unique identifier for the evaluation run (e.g., `swe_base`, `swe_best`).
*   `"$DATASET"`: The path to the SWE-bench dataset, typically `swe-bench/swe-bench-verified` [domains/coding/scripts/swe_eval.sh:21]().
*   `1`: Number of attempts per instance (fixed to 1 for this OOD evaluation) [domains/coding/scripts/swe_eval.sh:15]().
*   `"$N"`: Number of concurrent jobs, defaulting to 8 [domains/coding/scripts/swe_eval.sh:20]().
*   `--jobs-dir "$RUNS/jobs"`: Specifies the directory where evaluation results (job artifacts) will be stored.

The `run_eval.sh` script itself handles the execution of the agent against each task in the specified dataset, collecting results in the designated jobs directory.

Sources:
- [domains/coding/scripts/swe_eval.sh:15]()
- [domains/coding/scripts/swe_eval.sh:20-21]()
- [domains/coding/scripts/swe_eval.sh:31]()

### 4. Resolve Rate Summary (`swe_summary.py`)

After both the base and incumbent evaluations are complete, the `swe_summary.py` script is executed [domains/coding/scripts/swe_eval.sh:33](). This Python script takes the paths to the job directories for `swe_base` and `swe_best` as input.

Its purpose is to:
*   Read the evaluation results from both job directories.
*   Calculate the resolve rate for each arm.
*   Present a summary of the performance, allowing for a direct comparison between the base and incumbent agents on the SWE-bench OOD dataset. The summary considers the full 500-instance denominator of the SWE-bench Verified dataset [domains/coding/scripts/swe_eval.sh:15-16]().

Sources:
- [domains/coding/scripts/swe_eval.sh:15-16]()
- [domains/coding/scripts/swe_eval.sh:33]()

## Environment Variables

Several environment variables can influence the behavior of the `swe_eval.sh` script:
*   `RRSI_RUNS_DIR`: Specifies the root directory for RRSI runs. Defaults to `$REPO/runs/coding` [domains/coding/scripts/swe_eval.sh:20]().
*   `N`: Number of concurrent jobs for `run_eval.sh`. Defaults to 8 [domains/coding/scripts/swe_eval.sh:20]().
*   `SWE_DATASET`: Path to the SWE-bench dataset. Defaults to `swe-bench/swe-bench-verified` [domains/coding/scripts/swe_eval.sh:21]().
*   `RRSI_CODING_VENV`: Path to the Python virtual environment for the coding domain. Defaults to `$DOM/.venv` [domains/coding/scripts/swe_eval.sh:24]().
*   `MODEL`: The policy model to use for the evaluation. Defaults to the `policy_model` specified in `rrsi.json` for the coding domain, or `vertex_ai/claude-opus-4-8` if not found [domains/coding/scripts/swe_eval.sh:25]().

Sources:
- [domains/coding/scripts/swe_eval.sh:20-25]()

---

# Page: Engineering Domain (EngDesign)

# 3.2. Engineering Domain (EngDesign)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/README.md](domains/eng/README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



The Engineering Domain, referred to as EngDesign, focuses on tasks from the EngDesign-Open benchmark. This domain utilizes a specialized setup to evaluate LLM agents on engineering design challenges, emphasizing robust verification and out-of-distribution (OOD) evaluation. The core evolve set consists of 61 EngDesign-Open tasks [domains/eng/README.md:3-3]().

The primary starting harness (`H_0`) for this domain is the `react_toolbelt` agent from Archipelago [domains/eng/README.md:4-4](), configured with a bare system prompt and task wrapper. This harness is located at `third_party/archipelago/harness_eng/` [domains/eng/README.md:4-4]() and is invoked via `RRSI_HARNESS_MODULE=harness_eng.main` [domains/eng/README.md:4-4]().

Scoring in EngDesign is based on the pass rate under each task's own frozen code verifier [domains/eng/README.md:5-5](). The `rrsi.json` configuration for this domain defines key parameters such as `T` (40 rounds), `k` (4 trials per task), and `delta` (0.020, representing 5 passes out of 244 trials) [domains/eng/rrsi.json:3-10](). It also includes domain-specific guards, `max_valid_rate_drop` and `max_no_payload_rise`, which prevent regressions in the validity of submissions and the rate of empty submissions [domains/eng/rrsi.json:24-25]().

The EngDesign domain incorporates a robust execution environment, including an MCP gateway for tool access and a `bwrap` jail for secure code execution. The `code_exec` environment runs under `bwrap` with the agent workspace as the only writable mount and no network access [domains/eng/README.md:21-22]().

For detailed information on setting up the benchmark, see [Building the EngDesign Benchmark](#3.2.1). For how submissions are verified and scored, refer to [Verification Pipeline](#3.2.2). For details on OOD evaluation, see [Frontier-Engineering OOD Surface](#3.2.3).

Sources:
- [domains/eng/README.md]()
- [domains/eng/rrsi.json]()

### EngDesign Domain Overview

The EngDesign domain integrates several components to facilitate the evaluation of LLM agents. This includes the setup of the benchmark tasks, the execution environment for agents, and the verification pipeline for their outputs.

```mermaid
graph TD
    subgraph "RRSI Search Loop"
        A[Propose Edits] --> B(Run Agent Trials)
        B --> C{Evaluate Submissions}
        C --> D[Select Incumbent]
    end

    subgraph "EngDesign Domain (domains/eng)"
        subgraph "Setup"
            S1[Clone EngDesign-Open] --> S2(build_engdesign_bench.py)
            S2 --> S3(engdesign_bench/ Benchmarks)
            S3 --> S4(setup_host_deps.sh)
            S4 --> S5(Install Host Dependencies)
            S5 --> S6(MCP Gateway)
        end

        subgraph "Agent Execution"
            AE1[RRSI_HARNESS_MODULE=harness_eng.main] --> AE2(Archipelago react_toolbelt agent)
            AE2 --> AE3(Agent Workspace)
            AE3 --> AE4(bwrap Jail)
            AE4 --> AE5(Code Execution)
            AE5 --> AE6(MCP Gateway Tools)
        end

        subgraph "Verification Pipeline"
            VP1[payload.py] --> VP2(bench/verify.py)
            VP2 --> VP3(verdict.json)
            VP3 --> VP4(combined_score, passed, valid)
        end

        subgraph "OOD Evaluation"
            OOD1[Frontier-Engineering] --> OOD2(build_frontier_manifest.py)
            OOD2 --> OOD3(final_eval.sh)
            OOD3 --> OOD4(EngDesign v1)
        end

        S6 --> AE6
        AE5 --> VP1
        C --> VP1
        D --> OOD3
    end

    style S1 fill:#fff,stroke:#333,stroke-width:2px
    style S2 fill:#fff,stroke:#333,stroke-width:2px
    style S3 fill:#fff,stroke:#333,stroke-width:2px
    style S4 fill:#fff,stroke:#333,stroke-width:2px
    style S5 fill:#fff,stroke:#333,stroke-width:2px
    style S6 fill:#fff,stroke:#333,stroke-width:2px
    style AE1 fill:#fff,stroke:#333,stroke-width:2px
    style AE2 fill:#fff,stroke:#333,stroke-width:2px
    style AE3 fill:#fff,stroke:#333,stroke-width:2px
    style AE4 fill:#fff,stroke:#333,stroke-width:2px
    style AE5 fill:#fff,stroke:#333,stroke-width:2px
    style AE6 fill:#fff,stroke:#333,stroke-width:2px
    style VP1 fill:#fff,stroke:#333,stroke-width:2px
    style VP2 fill:#fff,stroke:#333,stroke-width:2px
    style VP3 fill:#fff,stroke:#333,stroke-width:2px
    style VP4 fill:#fff,stroke:#333,stroke-width:2px
    style OOD1 fill:#fff,stroke:#333,stroke-width:2px
    style OOD2 fill:#fff,stroke:#333,stroke-width:2px
    style OOD3 fill:#fff,stroke:#333,stroke-width:2px
    style OOD4 fill:#fff,stroke:#333,stroke-width:2px
```
Title: EngDesign Domain High-Level Architecture
Sources:
- [domains/eng/README.md]()

### 3.2.1. Building the EngDesign Benchmark

The EngDesign benchmark is constructed using `build_engdesign_bench.py` [domains/eng/README.md:14-14](). This script takes the official EngDesign-Open tasks and packages them into a structured format suitable for RRSI evaluation. The output is an `engdesign_bench/` directory, containing benchmarks for each task. Each task directory includes a `frontier_eval/` wrapper that `bench/verify.py` uses for execution [domains/eng/README.md:20-21]().

The setup process also involves installing host dependencies like `iverilog`, `vvp`, `ffmpeg`, `bubblewrap`, and `octave` via `scripts/engdesign/setup_host_deps.sh` [domains/eng/README.md:16-17](). These are crucial for the task verifiers and the `code_exec` jail. A Python virtual environment is also created for the verifiers' dependencies [domains/eng/README.md:15-15]().

For details, see [Building the EngDesign Benchmark](#3.2.1).

Sources:
- [domains/eng/README.md]()

### 3.2.2. Verification Pipeline

After an agent generates a solution, the `payload.py` file, containing the graded deliverable (a literal `PAYLOAD` dict), is produced [domains/eng/README.md:32-32](). This payload is then processed by the verification pipeline. The core of this pipeline is `bench/verify.py`, which runs the task's own frozen code verifier [domains/eng/README.md:5-5]().

The verification process results in a `verdict.json` file, which includes `combined_score`, `passed`, and `valid` metrics [domains/eng/README.md:33-33](). The `combined_score` is the primary metric, while `valid` and `no_payload` rates are used by the domain's guards to prevent regressions [domains/eng/rrsi.json:24-25](). The `evaluate_submission.py` script is responsible for AST-safe payload extraction and scoring.

For details, see [Verification Pipeline](#3.2.2).

Sources:
- [domains/eng/README.md]()
- [domains/eng/rrsi.json]()

### 3.2.3. Frontier-Engineering OOD Surface

The EngDesign domain includes robust out-of-distribution (OOD) evaluation capabilities. This involves testing against EngDesign v1 (a hardened variant of the same tasks) and a subset of Frontier-Engineering [domains/eng/README.md:6-6]().

The `scripts/build_frontier_manifest.py` script is used to create a manifest for Frontier-Engineering tasks [domains/eng/README.md:39-39](). The `final_eval.sh` script then orchestrates the OOD evaluation, comparing the `H_0` (baseline) and the current incumbent agent against these OOD benchmarks [domains/eng/README.md:40-41](). This allows for assessing the generalization capabilities of the evolved agents.

For details, see [Frontier-Engineering OOD Surface](#3.2.3).

Sources:
- [domains/eng/README.md]()

---

# Page: Building the EngDesign Benchmark

# Building the EngDesign Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/scripts/engdesign/build_engdesign_bench.py](domains/eng/scripts/engdesign/build_engdesign_bench.py)
- [domains/eng/scripts/engdesign/requirements.txt](domains/eng/scripts/engdesign/requirements.txt)
- [domains/eng/scripts/engdesign/setup_host_deps.sh](domains/eng/scripts/engdesign/setup_host_deps.sh)

</details>



This page details the process of building the EngDesign benchmark, which is crucial for the Engineering Domain within RRSI. It covers the packaging of EngDesign-Open tasks, the handling of withheld files, the structure of the seed payload, the wiring for `frontier_eval`, and the necessary host dependencies and Python requirements.

The `build_engdesign_bench.py` script [domains/eng/scripts/engdesign/build_engdesign_bench.py:15-36]() is responsible for preparing the EngDesign tasks for use by the RRSI system. It takes an official EngDesign-Open checkout and transforms it into a structured benchmark directory.

## EngDesign Benchmark Packaging

The `build_engdesign_bench.py` script processes each task directory from the upstream EngDesign-Open repository. For every task, it creates a corresponding directory structure under `<out>/benchmarks/<EngDesignOpen_Domain>/<task_id>/` [domains/eng/scripts/engdesign/build_engdesign_bench.py:18-20](). This output directory contains:
*   The full upstream task files, allowing the verifier to load `evaluate.py` and `output_structure.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:20-21]().
*   A seed candidate `submission/payload.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:21]().
*   A `frontier_eval/` folder containing the grading wiring, including `run_eval.sh` and `evaluate_submission.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-24]().
*   A `copy_files.txt` file that specifies which files are visible to the agent [domains/eng/scripts/engdesign/build_engdesign_bench.py:25]().

The script skips tasks that require MATLAB or Webots, reducing the original 67 tasks to 61, as listed in `data/split_engd.json` [domains/eng/scripts/engdesign/build_engdesign_bench.py:31-32]().

### Task Directory Structure

The `_copy_task_tree` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:136-146]() recursively copies files from the source task directory to the destination, excluding specified directories like `__pycache__` and `.git` [domains/eng/scripts/engdesign/build_engdesign_bench.py:138-139]().

#### Diagram: EngDesign Benchmark Directory Structure
```mermaid
graph TD
    subgraph "EngDesign-Open/<task_id> (Source)"
        src_task_dir["<task_id>/"]
        src_evaluate_py["evaluate.py"]
        src_output_structure_py["output_structure.py"]
        src_llm_prompt_txt["LLM_prompt.txt"]
        src_images_dir["images/"]
        src_solution_txt["solution.txt"]
        src_rubric_txt["rubric.txt"]
        src_pycache["__pycache__/"]
        src_git[".git/"]

        src_task_dir --> src_evaluate_py
        src_task_dir --> src_output_structure_py
        src_task_dir --> src_llm_prompt_txt
        src_task_dir --> src_images_dir
        src_task_dir --> src_solution_txt
        src_task_dir --> src_rubric_txt
        src_task_dir --> src_pycache
        src_task_dir --> src_git
    end

    subgraph "<out>/benchmarks/<EngDesignOpen_Domain>/<task_id> (Benchmark)"
        bench_task_dir["<task_id>/"]
        bench_evaluate_py["evaluate.py"]
        bench_output_structure_py["output_structure.py"]
        bench_llm_prompt_txt["LLM_prompt.txt"]
        bench_images_dir["images/"]
        bench_solution_txt["solution.txt"]
        bench_rubric_txt["rubric.txt"]
        bench_submission_dir["submission/"]
        bench_payload_py["payload.py"]
        bench_frontier_eval_dir["frontier_eval/"]
        bench_run_eval_sh["run_eval.sh"]
        bench_evaluate_submission_py["evaluate_submission.py"]
        bench_copy_files_txt["copy_files.txt"]

        bench_task_dir --> bench_evaluate_py
        bench_task_dir --> bench_output_structure_py
        bench_task_dir --> bench_llm_prompt_txt
        bench_task_dir --> bench_images_dir
        bench_task_dir --> bench_solution_txt
        bench_task_dir --> bench_rubric_txt
        bench_task_dir --> bench_submission_dir
        bench_submission_dir --> bench_payload_py
        bench_task_dir --> bench_frontier_eval_dir
        bench_frontier_eval_dir --> bench_run_eval_sh
        bench_frontier_eval_dir --> bench_evaluate_submission_py
        bench_frontier_eval_dir --> bench_copy_files_txt
    end

    src_evaluate_py -- "Copied" --> bench_evaluate_py
    src_output_structure_py -- "Copied" --> bench_output_structure_py
    src_llm_prompt_txt -- "Copied" --> bench_llm_prompt_txt
    src_images_dir -- "Copied if exists" --> bench_images_dir
    src_solution_txt -- "Copied" --> bench_solution_txt
    src_rubric_txt -- "Copied" --> bench_rubric_txt
    bench_payload_py -- "Generated" --> bench_submission_dir
    bench_run_eval_sh -- "Copied from assets" --> bench_frontier_eval_dir
    bench_evaluate_submission_py -- "Copied from assets" --> bench_frontier_eval_dir
    bench_copy_files_txt -- "Generated" --> bench_frontier_eval_dir

    src_pycache -- "Skipped" --> bench_task_dir
    src_git -- "Skipped" --> bench_task_dir
```
Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:18-25](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:49-50](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:136-146]()

## Withheld Globs

A critical aspect of the benchmark preparation is controlling what information is exposed to the LLM agent. The `_WITHHOLD_GLOBS` tuple [domains/eng/scripts/engdesign/build_engdesign_bench.py:57-62]() defines patterns for files that are present in the task directory but are *not* copied into the agent's container via `copy_files.txt`. These files typically contain solutions, rubrics, or grading logic that would leak the answer.

Examples of withheld files include:
*   `evaluate.py`, `run_eval.py` (grader scripts)
*   `solution.*`, `reference.txt`, `references.txt` (solutions)
*   `rubric.txt`, `rubrics.txt`, `rubics.txt` (rubrics)
*   `logs`, `logs/*`, `*.pyc` (internal files)

Notably, `output_structure.py` is *not* withheld because it defines the response schema (field names/types) that the agent's answer must conform to, and does not leak solution details [domains/eng/scripts/engdesign/build_engdesign_bench.py:54-56](). The `_is_withheld` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:131-133]() uses `fnmatch` to check if a file path matches any of the `_WITHHOLD_GLOBS`.

The `_agent_visible` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:148-156]() determines the list of files that *are* shipped into the agent's container. These typically include `LLM_prompt.txt`, `output_structure.py`, `submission/payload.py`, and any `images/` [domains/eng/scripts/engdesign/build_engdesign_bench.py:151-154]().

Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:51-62](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:131-133](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:148-156]()

## Seed Payload

For each task, a seed candidate `submission/payload.py` is generated. This file contains a placeholder Python dictionary named `PAYLOAD` [domains/eng/scripts/engdesign/build_engdesign_bench.py:87-92](). The `PAYLOAD` dictionary is intended to hold the LLM agent's submission, conforming to the `Response_structure` defined in `output_structure.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:78-80]().

The `_SEED_PAYLOAD` template [domains/eng/scripts/engdesign/build_engdesign_bench.py:75-93]() specifies that `PAYLOAD` must be a pure literal (numbers, strings, lists, dicts, bools, None) because the grader parses it using `ast.literal_eval` [domains/eng/scripts/engdesign/build_engdesign_bench.py:80-82](). This prevents the agent from injecting arbitrary code. The `EVOLVE-BLOCK-START` and `EVOLVE-BLOCK-END` markers [domains/eng/scripts/engdesign/build_engdesign_bench.py:85](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:92]() are used by the RRSI system to identify the editable portion of the payload.

Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:75-93]()

## Frontier Eval Wiring

The `frontier_eval/` directory within each benchmarked task contains the necessary scripts to evaluate submissions. This includes `run_eval.sh` and `evaluate_submission.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-24]().

The `run_eval.sh` script orchestrates the evaluation process. It calls `evaluate_submission.py`, which is responsible for:
1.  Parsing the `payload.py` as a literal.
2.  Instantiating the task's `Response_structure`.
3.  Running the task's own `evaluate_llm_response` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:23-25]().

This setup ensures that the evaluation logic is consistent with the original EngDesign-Open framework while being integrated into the RRSI evaluation pipeline.

#### Diagram: Frontier Eval Wiring
```mermaid
graph TD
    A[Agent's Worktree] --> B{submission/payload.py};
    B --> C[frontier_eval/run_eval.sh];
    C --> D[frontier_eval/evaluate_submission.py];
    D -- "Parses payload.py" --> E[ast.literal_eval];
    E --> F{Response_structure (from output_structure.py)};
    F --> G[evaluate_llm_response (task's own logic)];
    G --> H[Evaluation Result];
```
Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-25]()

## Host Dependencies and Requirements

To successfully grade EngDesign tasks, specific host-side system dependencies and Python packages are required.

### Host System Dependencies

The `setup_host_deps.sh` script [domains/eng/scripts/engdesign/setup_host_deps.sh:1-54]() installs necessary binaries on the grading host. These binaries are required because `bench/verify.py` runs the task's verifier on the host, not inside the agent's sandbox [domains/eng/scripts/engdesign/setup_host_deps.sh:16-18]().

The script checks for and installs:
*   `iverilog` and `vvp` (Icarus Verilog): for digital-design tasks (e.g., NS_PA_SS_*) [domains/eng/scripts/engdesign/setup_host_deps.sh:22]().
*   `ffmpeg`: for path-planning tasks that render video (e.g., AM_02, AM_03) [domains/eng/scripts/engdesign/setup_host_deps.sh:23]().

Tasks requiring MATLAB or Webots are skipped by the benchmark builder, so their dependencies are not handled here [domains/eng/scripts/engdesign/setup_host_deps.sh:24](). The script is idempotent and uses `apt-get` for installation [domains/eng/scripts/engdesign/setup_host_deps.sh:42-43]().

Sources: [domains/eng/scripts/engdesign/setup_host_deps.sh:1-54]()

### Python Requirements

The `requirements.txt` file [domains/eng/scripts/engdesign/requirements.txt:1-16]() lists the Python packages necessary for the EngDesign verifiers, which are installed into the `domains/eng/.venvs/engdesign` virtual environment [domains/eng/scripts/engdesign/requirements.txt:1-2]().

Key packages include:
*   `anthropic`, `google-generativeai`, `openai`, `instructor`: for LLM interaction.
*   `control`, `matlab`, `matplotlib`, `numpy`, `opencv-python-headless`, `pydantic`, `scikit-image`, `scikit-learn`, `cvxopt`, `oct2py`: various scientific computing, image processing, and control system libraries.

Some verifiers may also shell out to `iverilog`, `vvp`, `ffmpeg`, or `octave` [domains/eng/scripts/engdesign/requirements.txt:2](), which are handled by the host dependencies script.

Sources: [domains/eng/scripts/engdesign/requirements.txt:1-16]()

---

# Page: Verification Pipeline

# 3.2.2. Verification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/scripts/engdesign/evaluate_submission.py](domains/eng/scripts/engdesign/evaluate_submission.py)
- [domains/eng/scripts/engdesign/run_eval.sh](domains/eng/scripts/engdesign/run_eval.sh)

</details>



This page details the verification pipeline for the Engineering Domain (EngDesign), focusing on how agent submissions are evaluated. The core components include `evaluate_submission.py` for AST-safe payload extraction and scoring, `run_eval.sh` for orchestrating the evaluation, and the `bench/` utilities (`verify.py`, `score.py`, `run_tasks.py`, `diagnostics.py`, `calibrate.py`) which interact with this pipeline.

## `evaluate_submission.py`: AST-safe Payload Extraction and Scoring

The `evaluate_submission.py` script is a single-task EngDesign verifier adapter. It is dropped into each generated task's `frontier_eval/` directory by `build_engdesign_bench.py` and invoked by `run_eval.sh`. Its primary function is to extract the agent's submission (referred to as `PAYLOAD`, `SUBMISSION`, or `submission`) and score it against the task's evaluation criteria.

A key security feature of `evaluate_submission.py` is its AST-safe payload extraction. Agents submit their solutions as a small Python file defining a dictionary `PAYLOAD` (e.g., `PAYLOAD = {"reasoning": "...", "config": {...}}`). To prevent information leakage or malicious code execution, the script uses Python's `ast` module to parse the candidate file and `ast.literal_eval` to safely extract the `PAYLOAD` dictionary [domains/eng/scripts/engdesign/evaluate_submission.py:90-112](). This ensures that no arbitrary code, imports, calls, or file I/O can be executed from the agent's submission, protecting the grader and solution files from being accessed.

The script then normalizes the extracted payload [domains/eng/scripts/engdesign/evaluate_submission.py:114-130]() and passes it to the task's `evaluate.py` module [domains/eng/scripts/engdesign/evaluate_submission.py:190-191](). The `evaluate.py` module, which is part of the upstream EngDesign contract, returns `(passed, details, score, score_max_or_conf)` [domains/eng/scripts/engdesign/evaluate_submission.py:22]().

Scoring is normalized and cross-task comparable:
*   `combined_score = score / score_max` (clamped to `[0,1]`)
*   `valid = 1.0` if evaluation completes without a hard error, else `0.0` [domains/eng/scripts/engdesign/evaluate_submission.py:29-30]()

The `score_max` is determined by the fourth return value from `evaluate_llm_response` if it's a numeric value greater than 1 and greater than or equal to the score. Otherwise, it attempts to parse a maximum score from `rubrics.txt` (or similar files) within the benchmark directory [domains/eng/scripts/engdesign/evaluate_submission.py:146-165](). If all else fails, `score_max` defaults to `100.0` [domains/eng/scripts/engdesign/evaluate_submission.py:165]().

The script writes the final `combined_score` and `valid` status to `metrics.json` [domains/eng/scripts/engdesign/evaluate_submission.py:172, 209]().

```mermaid
graph TD
    A[Agent Candidate File] --> B{_load_payload};
    B -- ast.literal_eval --> C{PAYLOAD Dictionary};
    C --> D{_normalize_payload};
    D --> E[Task's evaluate.py];
    E -- evaluate_llm_response(resp) --> F{passed, details, score, score_max_or_conf};
    F --> G{_resolve_max};
    G -- score_max --> H{Calculate combined_score};
    H --> I[metrics.json];

    subgraph evaluate_submission.py
        B
        C
        D
        F
        G
        H
        I
    end
```
**Diagram 1: `evaluate_submission.py` Data Flow**
Sources: [domains/eng/scripts/engdesign/evaluate_submission.py:14-32](), [domains/eng/scripts/engdesign/evaluate_submission.py:90-112](), [domains/eng/scripts/engdesign/evaluate_submission.py:114-130](), [domains/eng/scripts/engdesign/evaluate_submission.py:146-165](), [domains/eng/scripts/engdesign/evaluate_submission.py:172, 209]()

## `run_eval.sh`: Evaluation Orchestration

The `run_eval.sh` script is the entry point for evaluating a single EngDesign task [domains/eng/scripts/engdesign/run_eval.sh:15](). It is invoked by `bench/verify.py` and takes the Python command, benchmark directory, and candidate path as arguments [domains/eng/scripts/engdesign/run_eval.sh:16]().

The script sets up the environment, including resolving paths and setting a task timeout (`ENGDESIGN_TASK_TIMEOUT_S`, defaulting to 180 seconds) [domains/eng/scripts/engdesign/run_eval.sh:21-32](). It then executes `evaluate_submission.py` with the appropriate arguments, redirecting stdout and stderr to `eval.stdout.txt` and `eval.stderr.txt` within the benchmark directory [domains/eng/scripts/engdesign/run_eval.sh:35-41]().

Crucially, `run_eval.sh` always exits with a status of `0`, regardless of whether the evaluation succeeded or failed. The validity of the submission is reported within the `metrics.json` file [domains/eng/scripts/engdesign/run_eval.sh:17-18](). If `metrics.json` is not created for any reason, the script ensures a default `{"combined_score": 0.0, "valid": 0.0}` is written to it [domains/eng/scripts/engdesign/run_eval.sh:43-45]().

```mermaid
graph TD
    A[bench/verify.py] --> B{run_eval.sh};
    B -- PYTHON_CMD, BENCHMARK_DIR, CANDIDATE_PATH --> C[Set Environment Variables];
    C --> D[Execute evaluate_submission.py];
    D -- --candidate, --benchmark-dir, --metrics-out, --artifacts-out, --task-timeout-s --> E[evaluate_submission.py];
    E -- Writes metrics.json --> F[metrics.json];
    E -- Writes eval.stdout.txt, eval.stderr.txt --> G[Log Files];
    F -- If metrics.json missing --> H[Default metrics.json];
    H --> I[run_eval.sh exits 0];
```
**Diagram 2: `run_eval.sh` Execution Flow**
Sources: [domains/eng/scripts/engdesign/run_eval.sh:15-18](), [domains/eng/scripts/engdesign/run_eval.sh:21-32](), [domains/eng/scripts/engdesign/run_eval.sh:35-41](), [domains/eng/scripts/engdesign/run_eval.sh:43-45]()

## `bench/` Utilities

The `bench/` directory contains several Python scripts that are integral to the overall evaluation and analysis of agent performance. These scripts interact with the outputs generated by `evaluate_submission.py` and `run_eval.sh`.

*   **`bench/verify.py`**: This script is responsible for orchestrating the execution of `run_eval.sh` for each task. It reads the `metrics.json` output to determine the `combined_score` and `valid` status of each submission.
*   **`bench/score.py`**: Aggregates scores across multiple tasks or runs. It processes the `metrics.json` files generated by the verification pipeline to compute overall performance metrics.
*   **`bench/run_tasks.py`**: Manages the execution of tasks, potentially in parallel, and collects their results. It likely calls `bench/verify.py` for individual task evaluations.
*   **`bench/diagnostics.py`**: Provides tools for analyzing evaluation results, identifying common failure modes, and debugging agent behavior. It would consume the `metrics.json` and log files (`eval.stdout.txt`, `eval.stderr.txt`).
*   **`bench/calibrate.py`**: Used for calibrating evaluation parameters or agent performance, potentially by analyzing score distributions and validity rates.

```mermaid
graph TD
    A[Agent Submission] --> B[run_eval.sh];
    B --> C[metrics.json];
    B --> D[eval.stdout.txt];
    B --> E[eval.stderr.txt];

    C --> F[bench/verify.py];
    C --> G[bench/score.py];
    C --> H[bench/diagnostics.py];
    C --> I[bench/calibrate.py];

    F --> J[bench/run_tasks.py];
    J --> B;

    D --> H;
    E --> H;

    subgraph Verification Pipeline
        B
        C
        D
        E
    end

    subgraph bench/ Utilities
        F
        G
        H
        I
        J
    end
```
**Diagram 3: Interaction between Verification Pipeline and `bench/` Utilities**
Sources: [domains/eng/scripts/engdesign/evaluate_submission.py:14-32](), [domains/eng/scripts/engdesign/run_eval.sh:15-18]()

---

# Page: Frontier-Engineering OOD Surface

# Frontier-Engineering OOD Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/README.md](domains/eng/README.md)
- [domains/eng/scripts/build_frontier_manifest.py](domains/eng/scripts/build_frontier_manifest.py)

</details>



This page details the Out-of-Distribution (OOD) evaluation surface for the Engineering Domain, specifically focusing on the Frontier-Engineering benchmark. This OOD surface is used to assess the generalization capabilities of an evolved agent beyond the tasks it was trained on. The process involves building a manifest of Frontier-Engineering tasks, running agents against these tasks, and verifying their performance.

Sources:
* [domains/eng/README.md:6-6]()

## Building the Frontier-Engineering Task Manifest

The `build_frontier_manifest.py` script is responsible for creating a JSON manifest that describes each task within the Frontier-Engineering benchmark. This manifest is crucial for `run_tasks_frontier.py` and `verify_frontier.py` to correctly execute and evaluate tasks.

The script takes the root directory of the Frontier-Engineering repository and an output path for the manifest as arguments [domains/eng/scripts/build_frontier_manifest.py:121-124](). It then discovers all tasks by looking for `frontier_eval/` directories that contain an `eval_command.txt` file [domains/eng/scripts/build_frontier_manifest.py:113-115]().

For each discovered task, the script extracts critical information:
*   `task_id`: A unique identifier for the task, derived from its relative path [domains/eng/scripts/build_frontier_manifest.py:142]().
*   `domain`: The top-level domain of the task within Frontier-Engineering [domains/eng/scripts/build_frontier_manifest.py:143]().
*   `frontier`: A nested object containing details specific to the Frontier-Engineering setup:
    *   `task_rel`: The relative path of the task [domains/eng/scripts/build_frontier_manifest.py:145]().
    *   `candidate_destination`: The file where the agent's generated code should be placed [domains/eng/scripts/build_frontier_manifest.py:146]().
    *   `eval_command`: The command used to evaluate the task [domains/eng/scripts/build_frontier_manifest.py:147]().
    *   `eval_cwd`: The working directory for the evaluation command [domains/eng/scripts/build_frontier_manifest.py:148]().
    *   `env_name`: The name of the Python virtual environment required for the task's verifier [domains/eng/scripts/build_frontier_manifest.py:149]().
    *   `env_name_source`: Indicates how `env_name` was resolved (e.g., from `env_name.txt`, `v1.yaml`, or default) [domains/eng/scripts/build_frontier_manifest.py:150]().
    *   `copy_files`: A list of files that need to be copied into the agent's workspace for the task [domains/eng/scripts/build_frontier_manifest.py:151]().

The manifest is then written as a JSON file to the specified output path [domains/eng/scripts/build_frontier_manifest.py:156-157]().

### EnvResolver Class

The `EnvResolver` class [domains/eng/scripts/build_frontier_manifest.py:56-56]() is a key component of `build_frontier_manifest.py`. Its purpose is to determine the correct Python virtual environment (`env_name`) for each Frontier-Engineering task's verifier. This resolution process follows a specific hierarchy to ensure consistency with how the official Frontier-Engineering benchmark resolves environments:

1.  **Task-specific `env_name.txt`**: If a `frontier_eval/env_name.txt` file exists within the task's directory, its content takes precedence [domains/eng/scripts/build_frontier_manifest.py:97-99]().
2.  **Exact `v1.yaml` label**: The `frontier_eval/conf/batch/v1.yaml` file is parsed to find an exact match for the task's label (e.g., "Domain/Task") and its associated `env_name` or `python_path` [domains/eng/scripts/build_frontier_manifest.py:67-78]().
3.  **Majority domain `v1.yaml` env**: If no exact match is found, the `EnvResolver` determines the most common `env_name` across all tasks within the same domain as defined in `v1.yaml` [domains/eng/scripts/build_frontier_manifest.py:79-81]().
4.  **`conf/task/*.yaml`**: The `frontier_eval/conf/task/` directory is scanned for YAML files. These files can define `env_name` for tasks or task groups [domains/eng/scripts/build_frontier_manifest.py:82-93]().
5.  **Global default**: If none of the above methods yield an `env_name`, a global default, `frontier-eval-driver`, is used [domains/eng/scripts/build_frontier_manifest.py:42]().

This hierarchical resolution ensures that the correct environment is identified for each task, which is critical for successful verification.

#### EnvResolver Data Flow

```mermaid
graph TD
    A["build_frontier_manifest.py"] --> B{EnvResolver.init(froot)};
    B --> C["froot / frontier_eval / conf / batch / v1.yaml"];
    C --> D{Parse v1.yaml};
    D --> E["self.exact (label -> env)"];
    D --> F["self.domain_major (domain -> majority_env)"];
    B --> G["froot / frontier_eval / conf / task / *.yaml"];
    G --> H{Parse task YAMLs};
    H --> I["self.conf (name -> env)"];

    J{EnvResolver.resolve(rel_path)};
    J --> K["froot / benchmarks / rel_path / frontier_eval / env_name.txt"];
    K -- "If exists" --> L["Return env from env_name.txt"];
    K -- "Else" --> M{Check self.exact};
    M -- "If match" --> N["Return env from self.exact"];
    M -- "Else" --> O{Check self.domain_major};
    O -- "If match" --> P["Return env from self.domain_major"];
    O -- "Else" --> Q{Check self.conf};
    Q -- "If match" --> R["Return env from self.conf"];
    Q -- "Else" --> S["Return _DEFAULT_ENV"];

    A --> J;
    J --> T["Manifest Entry (env_name, env_name_source)"];
```
Sources:
* [domains/eng/scripts/build_frontier_manifest.py:56-110]()

## Running and Verifying Frontier-Engineering Tasks

Once the manifest is built, the `run_tasks_frontier.py` script (not provided in the prompt, but implied by the manifest's purpose) would execute the agent against the Frontier-Engineering tasks. This script would use the information in the manifest to:
1.  Identify the task's working directory and files to copy.
2.  Set up the correct Python virtual environment (`env_name`).
3.  Execute the agent, allowing it to generate a solution.
4.  Place the agent's solution in the `candidate_destination`.
5.  Run the `eval_command` to obtain a verdict.

The `verify_frontier.py` script (also not provided, but implied) would then process the results of these runs, likely aggregating scores and providing diagnostics.

## Final Evaluation with `final_eval.sh`

The `final_eval.sh` script [domains/eng/README.md:42-43]() orchestrates the OOD evaluation against the Frontier-Engineering benchmark. It is typically run after the RRSI search loop has completed, comparing the performance of the initial harness (H_0) and the best-performing incumbent agent.

The script takes an argument, `frontier`, to specify the Frontier-Engineering OOD surface [domains/eng/README.md:42](). It uses the manifest generated by `build_frontier_manifest.py` to drive the evaluation. This involves:
1.  Cloning the `Frontier-Engineering` repository [domains/eng/README.md:38]().
2.  Setting up its environment, including task-specific virtual environments [domains/eng/README.md:39]().
3.  Building the manifest using `build_frontier_manifest.py` [domains/eng/README.md:40]().
4.  Executing the evaluation, comparing H_0 and the incumbent within each task [domains/eng/README.md:42]().

This final evaluation provides a crucial measure of how well the evolved agent generalizes to unseen, harder tasks, which is the core purpose of OOD evaluation in RRSI.

### Frontier-Engineering OOD Evaluation Flow

```mermaid
graph TD
    A["RRSI Search Loop (Completed)"] --> B["Incumbent Agent (Best Evolved Harness)"];
    C["Initial Harness (H_0)"] --> D["domains/eng/scripts/final_eval.sh frontier"];

    subgraph "Frontier-Engineering Setup"
        D --> E["git clone Frontier-Engineering"];
        E --> F["Frontier-Engineering/init.sh"];
        F --> G["Frontier-Engineering/scripts/env/setup_v1_task_envs.sh"];
        G --> H["domains/eng/scripts/build_frontier_manifest.py"];
        H --> I["data/frontier_manifest.json"];
    end

    subgraph "OOD Evaluation"
        I --> J["run_tasks_frontier.py (for H_0)"];
        I --> K["run_tasks_frontier.py (for Incumbent)"];
        J --> L["H_0 Results (payloads, verdicts)"];
        K --> M["Incumbent Results (payloads, verdicts)"];
        L --> N["verify_frontier.py"];
        M --> N;
        N --> O["Comparison Report (H_0 vs Incumbent)"];
    end

    D --> O;
```
Sources:
* [domains/eng/README.md:38-43]()
* [domains/eng/scripts/build_frontier_manifest.py:1-165]()

---

# Page: Workspace Domain

# 3.3. Workspace Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/workspace/README.md](domains/workspace/README.md)
- [domains/workspace/adapter.py](domains/workspace/adapter.py)
- [domains/workspace/rrsi.json](domains/workspace/rrsi.json)

</details>



The Workspace domain focuses on evaluating and evolving LLM agents designed to operate within a simulated office environment, specifically using the Harvey LAB benchmark. This domain leverages a `react_toolbelt` ReAct agent as its starting harness and measures performance based on the fraction of rubric criteria passed across a set of tasks. This page provides a high-level overview of the Workspace domain's architecture, its evaluation mechanisms, and how it integrates with the broader RRSI framework.

The Workspace domain is defined by the `WorkspaceDomain` class [domains/workspace/adapter.py:92-115]() which implements the `rrsi.domain.Domain` interface [rrsi/domain.py:28-30](). Configuration parameters for the domain are specified in `rrsi.json` [domains/workspace/rrsi.json:1-15]().

## Workspace Domain Architecture

The Workspace domain integrates several components to simulate agentic behavior, evaluate task completion, and provide feedback for self-improvement.

### Workspace Adapter (`adapter.py`)

The `domains/workspace/adapter.py` file contains the core logic for the Workspace domain. It defines the `WorkspaceDomain` class [domains/workspace/adapter.py:92-115]() which is responsible for:
*   **Task Management**: Identifying evolve, held-out, and smoke test task IDs [domains/workspace/adapter.py:119-127](). The task split is generated deterministically by `split_workspace.py` [domains/workspace/adapter.py:70-71]() and cached [domains/workspace/adapter.py:69-73](). For details, see [Workspace Task Splits and OOD](#3.3.1).
*   **Harness Path**: Specifying the location of the base agent harness [domains/workspace/adapter.py:94](). For the Workspace domain, this is the `react_toolbelt` ReAct agent from Archipelago [domains/workspace/README.md:4]().
*   **Briefs and Critic Patterns**: Providing LLM briefs for different RRSI components (analyst, digester, proposer, critic) [domains/workspace/adapter.py:95-96]() and defining regular expression patterns used by the critic to screen proposed edits [domains/workspace/adapter.py:97-102]().
*   **Component Signals**: Listing regular expression patterns to identify different functional components within the agent's code, used for novelty detection and analysis [domains/workspace/adapter.py:103-113]().
*   **Evaluation Environment**: Setting up environment variables for the evaluation process, including paths to the Harvey LAB root, agent Python interpreter, and MCP gateway port [domains/workspace/adapter.py:137-147]().
*   **Production and Judging**: Orchestrating the execution of agent trials (`_produce` method) [domains/workspace/adapter.py:150-159]() and the subsequent judging of their outputs (`_judge` method) [domains/workspace/adapter.py:200-209]().

Sources:
*   [domains/workspace/adapter.py]()
*   [domains/workspace/README.md]()
*   [rrsi/domain.py]()

### Workspace Driver (`workspace_driver.py`)

The `workspace_driver.py` script is responsible for executing the agent against a list of tasks. It is invoked by the `_produce` method of the `WorkspaceDomain` adapter [domains/workspace/adapter.py:150-159]() and manages the concurrent execution of multiple agent trials. This driver interacts with the MCP gateway to provide the agent with access to tools and the environment.

Sources:
*   [domains/workspace/adapter.py]()

### LLM Judge (`workspace_judge.py`)

The `workspace_judge.py` script is the core component for evaluating the agent's performance. It takes the agent's deliverables and trajectory as input and uses an LLM (specified by `judge_model` in `rrsi.json` [domains/workspace/rrsi.json:14]()) to assess whether the agent has met the rubric criteria for each task. The judge outputs a `scores.json` file [domains/workspace/README.md:28]() containing per-criterion verdicts. The overall score for a trial is the fraction of rubric criteria passed [domains/workspace/README.md:5]().

Sources:
*   [domains/workspace/adapter.py]()
*   [domains/workspace/README.md]()
*   [domains/workspace/rrsi.json]()

### Briefs, Patterns, and Skill Docs (`briefs/PATTERNS/SKILL`)

The `briefs` directory contains natural language instructions and guidelines for the LLM components within the RRSI loop. These include:
*   **Analyst Briefs**: Instructions for the analyst LLM to summarize agent traces.
*   **Digester Briefs**: Guidelines for the digester LLM to extract key insights from analyst summaries.
*   **Proposer Briefs**: Directives for the proposer LLM to generate code edits based on the digested insights.
*   **Critic Briefs**: Instructions for the critic LLM to review proposed edits for safety and adherence to guidelines.

The `PATTERNS` and `SKILL` documents likely provide additional context, examples, or specific patterns that the LLMs should follow or recognize during their respective tasks. These documents help bridge the gap between natural language instructions and the desired code modifications or analysis.

Sources:
*   [domains/workspace/adapter.py:95-96]()

### `render.py` and `produce.sh`

*   **`render.py`**: This script is likely responsible for rendering or preparing task-related assets or prompts for the agent. It might convert task definitions into a format consumable by the agent or the evaluation system.
*   **`produce.sh`**: This shell script orchestrates the "production pass" for an agent. It sets up the environment, including the MCP gateway, and then invokes the `workspace_driver.py` to run the agent against the specified tasks [domains/workspace/README.md:28](). It's a critical part of the evaluation pipeline, ensuring that the agent runs in a consistent and controlled environment.

Sources:
*   [domains/workspace/adapter.py:55]()
*   [domains/workspace/README.md]()

## Workspace Domain Evaluation Flow

The following diagram illustrates the high-level evaluation flow within the Workspace domain.

```mermaid
graph TD
    subgraph RRSI Framework
        A[rrsi.py run] --> B(WorkspaceDomain.evaluate)
    end

    subgraph Workspace Domain
        B --> C{_produce(candidate_worktree)}
        C --> D[produce.sh]
        D --> E[MCP Gateway]
        D --> F[workspace_driver.py]
        F --> G[Agent Harness (react_toolbelt)]
        G --> E
        E -- Tool Calls --> G
        G -- Deliverables & Trajectory --> H[Output Directory]
        H --> I{_judge(output_directory)}
        I --> J[workspace_judge.py]
        J -- LLM Judging --> K[scores.json (per-criterion verdicts)]
        K --> L[TaskResult Aggregation]
        L --> B
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 1: Workspace Domain Evaluation Flow**

Sources:
*   [domains/workspace/adapter.py]()
*   [domains/workspace/README.md]()

## Workspace Domain Components and Code Entities

The following diagram maps the conceptual components of the Workspace domain to their corresponding code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Domain["Workspace Domain"]
        NL_Harness["Starting Harness (H_0)"]
        NL_Tasks["Harvey LAB Tasks"]
        NL_Evaluation["Evaluation & Scoring"]
        NL_Critic["Critic Patterns"]
        NL_Briefs["LLM Briefs"]
        NL_OOD["Out-of-Distribution Evaluation"]
    end

    subgraph "Code Entity Space"
        CE_Adapter["WorkspaceDomain (adapter.py)"]
        CE_HarnessPath["harness_path: third_party/archipelago/harness_workspace"]
        CE_Split["split_workspace.py"]
        CE_TaskIDs["evolve_ids(), heldout_ids(), smoke_ids()"]
        CE_Produce["_produce()"]
        CE_Judge["_judge()"]
        CE_Driver["workspace_driver.py"]
        CE_JudgeScript["workspace_judge.py"]
        CE_CriticPatterns["critic_patterns"]
        CE_BriefsDict["briefs: analyst, digester, proposer, critic"]
        CE_OODScripts["ood/run_jobbench.sh, ood/run_gdpval.sh, ood/run_apex.sh"]
        CE_RRSIJson["rrsi.json"]
    end

    NL_Domain --> CE_Adapter
    NL_Harness --> CE_HarnessPath
    NL_Tasks --> CE_Split
    NL_Tasks --> CE_TaskIDs
    NL_Evaluation --> CE_Produce
    NL_Evaluation --> CE_Judge
    CE_Produce --> CE_Driver
    CE_Judge --> CE_JudgeScript
    NL_Critic --> CE_CriticPatterns
    NL_Briefs --> CE_BriefsDict
    NL_OOD --> CE_OODScripts
    NL_Domain --> CE_RRSIJson
```
**Diagram 2: Workspace Domain Components to Code Entities**

Sources:
*   [domains/workspace/adapter.py]()
*   [domains/workspace/README.md]()
*   [domains/workspace/rrsi.json]()

## Out-of-Distribution (OOD) Evaluation

The Workspace domain also supports out-of-distribution (OOD) evaluation against benchmarks like JobBench, GDPval, and APEX-Agents. These OOD evaluations use wrappers (`ood/run_jobbench.sh`, `ood/run_gdpval.sh`, `ood/run_apex.sh`) to export the evolved harness into the respective benchmark's runner and then execute their native drivers and judges [domains/workspace/README.md:30-42](). This allows for assessing the generalization capabilities of the evolved agents. For details, see [Workspace Task Splits and OOD](#3.3.1).

Sources:
*   [domains/workspace/README.md]()

## Configuration (`rrsi.json`)

The `domains/workspace/rrsi.json` file [domains/workspace/rrsi.json:1-15]() contains domain-specific hyperparameters and configuration settings, including:
*   `T`, `k`, `m`: Parameters for the RRSI search loop.
*   `b_min`, `b_max`, `w`, `m_draft`: Edit budget parameters.
*   `delta`, `delta_z`: Statistical significance parameters.
*   `beta0`, `beta1`: Cost model parameters.
*   `w_s`, `w_c`, `w_n`: Weights for score, cost, and novelty in selection.
*   `n_prune`: Number of edits to prune.
*   `repair_rounds`, `invalid_missing_frac`: Parameters for handling invalid or missing trials.
*   `n_fail_traces`, `n_success_traces`: Number of traces to collect for analysis.
*   `eval_parallel`: Parallelism for evaluation.
*   `harvey_lab_root`, `harvey_lab_commit`: Path and commit hash for the Harvey LAB benchmark.
*   `gateway_port`, `max_concurrent`: Settings for the MCP gateway and concurrent trials.
*   `judge_model`: The LLM model used for judging task completion.

Sources:
*   [domains/workspace/rrsi.json]()

---

# Page: Workspace Task Splits and OOD

# Workspace Task Splits and OOD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/workspace/README.md](domains/workspace/README.md)
- [domains/workspace/split_workspace.py](domains/workspace/split_workspace.py)

</details>



This page details the generation of task splits for the Workspace domain, specifically focusing on the `split_workspace.py` script, the resulting `data/split_workspace.json` file, and the out-of-distribution (OOD) evaluation assets located in the `ood/` directory. The Workspace domain utilizes tasks from the Harvey LAB benchmark.

## Workspace Task Split Generation

The Workspace domain requires a specific split of Harvey LAB tasks into "evolve" (training) and "held-out" (in-distribution evaluation) sets. This split is not directly distributed with the repository but is generated deterministically on demand by the `split_workspace.py` script [domains/workspace/split_workspace.py:1-163]().

### `split_workspace.py` Overview

The `split_workspace.py` script [domains/workspace/split_workspace.py:1-163]() is responsible for:
1.  **Locating the Harvey LAB checkout**: It determines the root directory of the Harvey LAB repository, defaulting to `harvey-labs` or using the `HARVEY_LAB_ROOT` environment variable [domains/workspace/split_workspace.py:68-70]().
2.  **Checking Git Commit**: It verifies the current Git commit of the Harvey LAB checkout against a pinned commit specified in `rrsi.json` [domains/workspace/split_workspace.py:149-152](). A warning is issued if the commits do not match, as upstream changes could affect task eligibility or stratification [domains/workspace/split_workspace.py:150-152]().
3.  **Identifying Eligible Tasks**: It scans the `tasks/` directory within the Harvey LAB checkout to find eligible tasks. Eligibility criteria include:
    *   Presence of `task.json` and a `documents` directory [domains/workspace/split_workspace.py:96-97]().
    *   Having criteria defined in `task.json` [domains/workspace/split_workspace.py:103-104]().
    *   At most 100 criteria (to avoid excessive judge costs) [domains/workspace/split_workspace.py:104]().
    *   A document bundle size of at most 20MB [domains/workspace/split_workspace.py:109-110]().
4.  **Stratified Splitting**: Eligible tasks are stratified by "practice area" (the first component of their relative path within `tasks/`) [domains/workspace/split_workspace.py:118](). Within each area, tasks are sorted by the number of criteria (as a proxy for complexity) [domains/workspace/split_workspace.py:119]().
5.  **Stride Picking**: The `stride_pick` function [domains/workspace/split_workspace.py:80-88]() is used to select tasks for the held-out and evolve sets. This ensures that both sets span the complexity range within each practice area. Held-out tasks are picked first [domains/workspace/split_workspace.py:122-124]().
6.  **Exact Size Trimming**: The generated evolve and held-out sets are trimmed to exact sizes (`N_EVOLVE = 120`, `N_HELDOUT = 40`) [domains/workspace/split_workspace.py:59, 130-131]().
7.  **Output Generation**: The script generates a JSON file (`data/split_workspace.json`) containing the `evolve`, `heldout`, and `smoke` task lists, along with metadata including the Harvey LAB commit hash [domains/workspace/split_workspace.py:134-140]().

### `build_split` Function

The core logic for generating the split resides in the `build_split` function [domains/workspace/split_workspace.py:91-141](). This function takes the Harvey LAB root directory as input and returns a dictionary representing the split and a per-area report.

#### Task Eligibility and Criteria

Tasks are considered eligible if they meet specific criteria [domains/workspace/split_workspace.py:96-110]():
*   Must contain a `task.json` file and a `documents` directory.
*   The `criteria` field in `task.json` must not be empty and must contain at most `MAX_CRIT` (100) items.
*   The total size of files in the `documents` directory must not exceed `MAX_DOC_BYTES` (20MB).

#### Stratification and Selection

Tasks are grouped by their practice area. Within each area, they are sorted by the number of criteria. The `stride_pick` function [domains/workspace/split_workspace.py:80-88]() then selects tasks proportionally for the held-out and evolve sets, ensuring a representative distribution across complexity levels.

### `data/split_workspace.json` Structure

The generated `data/split_workspace.json` file has the following structure:

```json
{
  "mode": "workspace_train_v1",
  "tasks": {
    "evolve": [
      "practice_area_1/task_a",
      "practice_area_1/task_b",
      // ... 120 evolve tasks
    ],
    "heldout": [
      "practice_area_2/task_x",
      "practice_area_2/task_y",
      // ... 40 held-out tasks
    ]
  },
  "smoke": [
    "practice_area_1/task_a",
    "practice_area_1/task_b"
  ],
  "meta": {
    "n": {
      "evolve": 120,
      "heldout": 40
    },
    "harvey_lab_commit": "1da4750..."
  }
}
```
The `smoke` field contains a small subset of evolve tasks used for quick pipeline checks [domains/workspace/split_workspace.py:138]().

#### Workspace Task Split Generation Flow
```mermaid
graph TD
    A[Start] --> B{HARVEY_LAB_ROOT set?};
    B -- Yes --> C[Get HARVEY_LAB_ROOT];
    B -- No --> D[Get harvey_lab_root from rrsi.json];
    C --> E[Check Harvey LAB Git Commit];
    D --> E;
    E -- Mismatch --> F[Warn about commit difference];
    E -- Match/No Pin --> G[Scan Harvey LAB tasks/ directory];
    G --> H{For each task: Check Eligibility};
    H -- Not Eligible --> G;
    H -- Eligible --> I[Collect eligible tasks by practice area];
    I --> J[Sort tasks within each area by criteria count];
    J --> K[Proportionally select held-out tasks using stride_pick];
    K --> L[Proportionally select evolve tasks from remaining using stride_pick];
    L --> M[Trim evolve set to N_EVOLVE (120)];
    M --> N[Trim held-out set to N_HELDOUT (40)];
    N --> O[Combine into split_workspace.json structure];
    O --> P[Write split_workspace.json to data/];
    P --> Q[Print metadata and report];
    Q --> R[End];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [domains/workspace/split_workspace.py:1-163]()
* [domains/workspace/README.md:3]()

## Out-of-Distribution (OOD) Evaluation

The Workspace domain also supports evaluation on several out-of-distribution benchmarks to assess the generalization capabilities of evolved agents. These OOD evaluations are performed using wrappers in the `ood/` directory [domains/workspace/README.md:6]().

The OOD benchmarks include:
*   **JobBench**
*   **GDPval**
*   **APEX-Agents**

These benchmarks typically run the same underlying Archipelago engine as the Workspace domain. The OOD wrappers export the evolved harness (at a specific Git reference) into a checkout of the respective benchmark's runner, then execute that benchmark's own driver and judge [domains/workspace/README.md:31-33]().

### OOD Evaluation Workflow

The general workflow for OOD evaluation is as follows:
1.  **Set up Benchmark Repository**: The user must clone and set up the specific OOD benchmark repository (e.g., `JOBBENCH_REPO`) [domains/workspace/README.md:34]().
2.  **Specify Agent Directory**: The path to the `react_toolbelt_agent` directory within the benchmark's engine is provided (e.g., `JOBBENCH_AGENT_DIR`) [domains/workspace/README.md:35]().
3.  **Define Run Command**: The benchmark's driver command is specified (e.g., `JOBBENCH_RUN_CMD`) [domains/workspace/README.md:36]().
4.  **Execute Wrapper Script**: A wrapper script (e.g., `domains/workspace/ood/run_jobbench.sh`) is executed, taking the Git reference of the evolved agent and a label (e.g., `champ` or `base`) as arguments [domains/workspace/README.md:38-39]().
5.  **Harness Export and Execution**: The wrapper script handles exporting the RRSI harness into the OOD benchmark's environment and running its evaluation pipeline.
6.  **Report Pass@1**: The evaluation typically reports the pass@1 metric over the benchmark's full task set [domains/workspace/README.md:42]().

#### OOD Evaluation Process
```mermaid
graph TD
    A[User Initiates OOD Eval] --> B{Select OOD Benchmark: JobBench, GDPval, APEX-Agents};
    B --> C[Set Environment Variables: OOD_REPO, OOD_AGENT_DIR, OOD_RUN_CMD];
    C --> D[Execute OOD Wrapper Script: run_jobbench.sh, run_gdpval.sh, run_apex.sh];
    D --> E[Wrapper Script: Get Evolved Harness Git Ref];
    E --> F[Wrapper Script: Export Harness to OOD Benchmark Checkout];
    F --> G[Wrapper Script: Execute OOD Benchmark's Driver and Judge];
    G --> H[OOD Benchmark: Runs Evaluation on its Task Set];
    H --> I[OOD Benchmark: Generates Results];
    I --> J[Wrapper Script: Processes Results, Reports Pass@1];
    J --> K[End OOD Evaluation];
```
Sources:
* [domains/workspace/README.md:30-42]()

---

# Page: Vendored Harnesses (third_party)

# 4. Vendored Harnesses (third_party)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/README.md](domains/coding/README.md)
- [domains/eng/README.md](domains/eng/README.md)

</details>



This page provides an overview of the initial, frozen harnesses, referred to as $H_0$, that are vendored into the `third_party/` directory. These harnesses serve as the starting point for the RRSI search process within each domain. We will explore how different domains load and utilize these $H_0$ implementations.

The `third_party/` directory contains external code that is integrated into the RRSI project. For the purpose of RRSI, these vendored components represent the baseline agent implementations that the system attempts to improve upon. Each domain (e.g., coding, engineering, workspace) is configured to use a specific $H_0$ from this directory.

## 4.1. harbor_terminus2

The `harbor_terminus2` directory [third_party/harbor_terminus2/](.) houses the Terminus-2 agent harness, which serves as the $H_0$ for the coding domain. This harness is responsible for interacting with the Terminal-Bench 2.1 environment.

The `harbor_terminus2` harness includes several key components:
*   `terminus_2.py`: The core agent logic [third_party/harbor_terminus2/terminus_2.py]().
*   `tmux_session.py`: Manages `tmux` sessions for interacting with the terminal environment [third_party/harbor_terminus2/tmux_session.py]().
*   Parsers, mechanisms, and templates: These components facilitate understanding the environment, executing actions, and generating responses.

The coding domain's `rrsi.json` configuration specifies `harbor_terminus2:AgentHarness` as its starting harness [domains/coding/README.md:4](). The `harbor` library is used to pull `terminal-bench/terminal-bench-2-1` for task execution [domains/coding/README.md:11]().

For details on the Terminus-2 agent harness, its internal structure, and how it operates within the coding domain, see [harbor_terminus2](#4.1).

Sources:
- [domains/coding/README.md:4]()
- [domains/coding/README.md:11]()
- [third_party/harbor_terminus2/terminus_2.py]()
- [third_party/harbor_terminus2/tmux_session.py]()

### Diagram: Coding Domain's H_0 Loading

```mermaid
graph TD
    subgraph "RRSI System"
        RRSI_CLI["rrsi.py CLI"] --> DomainAdapter["Coding Domain Adapter (domains/coding)"]
    end

    subgraph "Coding Domain Configuration"
        DomainAdapter --> rrsi_json["rrsi.json (coding)"]
        rrsi_json -- "H_0: harbor_terminus2:AgentHarness" --> H0_Reference["Reference to H_0"]
    end

    subgraph "Vendored Harness (third_party)"
        H0_Reference --> HarborTerminus2Dir["third_party/harbor_terminus2/"]
        HarborTerminus2Dir --> Terminus2Py["terminus_2.py"]
        HarborTerminus2Dir --> TmuxSessionPy["tmux_session.py"]
        HarborTerminus2Dir --> Parsers["Parsers, Mechanisms, Templates"]
    end

    subgraph "Execution Environment"
        Terminus2Py -- "Interacts via" --> TmuxSessionPy
        TmuxSessionPy -- "Controls" --> DockerContainer["Docker Container (Terminal-Bench 2.1)"]
    end

    style RRSI_CLI fill:#ececff,stroke:#9370DB,stroke-width:2px
    style DomainAdapter fill:#f9f,stroke:#333,stroke-width:2px
    style rrsi_json fill:#ccf,stroke:#333,stroke-width:2px
    style H0_Reference fill:#ccf,stroke:#333,stroke-width:2px
    style HarborTerminus2Dir fill:#afa,stroke:#333,stroke-width:2px
    style Terminus2Py fill:#afa,stroke:#333,stroke-width:2px
    style TmuxSessionPy fill:#afa,stroke:#333,stroke-width:2px
    style Parsers fill:#afa,stroke:#333,stroke-width:2px
    style DockerContainer fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [domains/coding/README.md:4]()
- [third_party/harbor_terminus2/terminus_2.py]()
- [third_party/harbor_terminus2/tmux_session.py]()

## 4.2. archipelago runner and harnesses

The `third_party/archipelago/` directory contains the Archipelago runner framework and specific harnesses used as $H_0$ for the engineering and workspace domains. This framework provides a structured way to define agents, models, and utilities for various tasks.

Key components within `third_party/archipelago/` include:
*   `runner/`: Contains the core Archipelago runner logic, including agent orchestration, model interaction, and saving mechanisms [third_party/archipelago/runner/]().
*   `harness_eng/`: This directory holds the $H_0$ for the engineering domain. It implements a `react_toolbelt` agent with a bare system prompt and task wrapper [domains/eng/README.md:4](). The `RRSI_HARNESS_MODULE` environment variable is set to `harness_eng.main` to load this harness [domains/eng/README.md:4]().
*   `harness_workspace/`: This directory contains the $H_0$ for the workspace domain.

For a detailed examination of the Archipelago runner, its agent and model definitions, and the specific implementations of `harness_eng` and `harness_workspace`, see [archipelago runner and harnesses](#4.2).

Sources:
- [domains/eng/README.md:4]()
- [third_party/archipelago/runner/]()
- [third_party/archipelago/harness_eng/]()
- [third_party/archipelago/harness_workspace/]()

### Diagram: Engineering Domain's H_0 Loading

```mermaid
graph TD
    subgraph "RRSI System"
        RRSI_CLI["rrsi.py CLI"] --> DomainAdapter["Engineering Domain Adapter (domains/eng)"]
    end

    subgraph "Engineering Domain Configuration"
        DomainAdapter --> EnvVar["RRSI_HARNESS_MODULE=harness_eng.main"]
        EnvVar --> H0_Reference["Reference to H_0"]
    end

    subgraph "Vendored Harness (third_party)"
        H0_Reference --> ArchipelagoDir["third_party/archipelago/"]
        ArchipelagoDir --> HarnessEngDir["harness_eng/"]
        HarnessEngDir --> MainPy["main.py (react_toolbelt agent)"]
        ArchipelagoDir --> RunnerDir["runner/ (agents, models, save, utils)"]
    end

    subgraph "Execution Environment"
        MainPy -- "Utilizes" --> RunnerDir
        MainPy -- "Interacts with" --> EngDesignBench["EngDesign Benchmark"]
    end

    style RRSI_CLI fill:#ececff,stroke:#9370DB,stroke-width:2px
    style DomainAdapter fill:#f9f,stroke:#333,stroke-width:2px
    style EnvVar fill:#ccf,stroke:#333,stroke-width:2px
    style H0_Reference fill:#ccf,stroke:#333,stroke-width:2px
    style ArchipelagoDir fill:#afa,stroke:#333,stroke-width:2px
    style HarnessEngDir fill:#afa,stroke:#333,stroke-width:2px
    style MainPy fill:#afa,stroke:#333,stroke-width:2px
    style RunnerDir fill:#afa,stroke:#333,stroke-width:2px
    style EngDesignBench fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [domains/eng/README.md:4]()
- [third_party/archipelago/runner/]()
- [third_party/archipelago/harness_eng/]()

---

# Page: harbor_terminus2

# harbor_terminus2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/README.md](domains/coding/README.md)

</details>



This page details the Terminus-2 agent harness, which serves as the initial harness ($H_0$) for the coding domain. It covers the core components: `terminus_2.py`, `tmux_session.py`, parsers, mechanisms, and templates.

The Terminus-2 agent is located in `third_party/harbor_terminus2/` [domains/coding/README.md:4](). It is used by the coding domain to drive tasks within Docker containers via `tmux` sessions [domains/coding/README.md:10]().

## Core Components

The `harbor_terminus2` directory contains the implementation of the Terminus-2 agent.

### `terminus_2.py`

This file likely contains the main agent logic, including how it interacts with the environment, processes observations, and generates actions. It orchestrates the overall behavior of the Terminus-2 agent.

### `tmux_session.py`

The `tmux_session.py` module is responsible for managing `tmux` sessions, which are used to interact with the Docker containers for each task [domains/coding/README.md:10](). This module provides the interface for the agent to send commands to the terminal and receive output.

### Parsers

Parsers are crucial for the agent to understand the output from the `tmux` session. They extract relevant information from the terminal output, such as command results, file contents, or error messages, which the agent then uses to inform its next actions.

### Mechanisms

Mechanisms refer to the specific strategies or algorithms the agent employs to solve tasks. This could include file editing, command execution, debugging, or other problem-solving approaches.

### Templates

Templates are likely used for generating common commands, code snippets, or responses. They help the agent produce structured and consistent output, reducing the need for complex generation logic for repetitive tasks.

## Data Flow and Interaction

The Terminus-2 agent operates by interacting with a task's Docker container through a `tmux` session.

```mermaid
graph TD
    A[Terminus-2 Agent (terminus_2.py)] -->|Sends commands via tmux_session.py| B(tmux Session)
    B -->|Executes commands in Docker container| C(Docker Container)
    C -->|Produces terminal output| B
    B -->|Forwards output to Terminus-2 Agent| A
    A -->|Parses output| D(Parsers)
    D -->|Informs agent's decision-making| A
    A -->|Utilizes Mechanisms and Templates| A
```
Sources:
- [domains/coding/README.md:10]()
- `terminus_2.py` (implied)
- `tmux_session.py` (implied)

## Coding Domain's $H_0$

The Terminus-2 agent from `third_party/harbor_terminus2/` is designated as the starting harness ($H_0$) for the coding domain [domains/coding/README.md:4](). This means that all initial experiments and evolutionary rounds for the coding domain begin with this specific agent implementation.

The coding domain uses Terminal-Bench 2.1 tasks as its evolve set, with 89 tasks and 2 trials per task [domains/coding/README.md:3](). The score for the coding domain is the fraction of trials where hidden unit tests pass, with missing or crashed trials counting as failures [domains/coding/README.md:5]().

## Setup and Execution

To use the Terminus-2 agent within the coding domain, several setup steps are required:

1.  **Docker**: The harness drives each task's container through a `tmux` session. `bin/docker` wraps `sudo -E docker` [domains/coding/README.md:10]().
2.  **harbor**: A Python virtual environment needs to be set up with the `harbor` library installed. `harbor` pulls `terminal-bench/terminal-bench-2-1` and `swe-bench/swe-bench-verified` from its registry on first use [domains/coding/README.md:11]().
3.  **Vertex AI**: `VERTEXAI_PROJECT` and `VERTEXAI_LOCATION` environment variables are needed for the policy model, which is specified as a LiteLLM model string in `rrsi.json` [domains/coding/README.md:12]().

Execution of the coding domain with the Terminus-2 agent can be initiated using the `rrsi.py` CLI:
*   `python3 rrsi.py --domain coding smoke`: Runs two tasks, one trial each [domains/coding/README.md:17]().
*   `python3 rrsi.py --domain coding baseline`: Runs all 89 tasks with 2 trials each (178 trials total) [domains/coding/README.md:18]().
*   `python3 rrsi.py --domain coding run`: Executes 20 rounds with 2 candidates per round [domains/coding/README.md:19]().

Each evaluation generates a `harbor` job, with results stored in `runs/coding/jobs/<job>/<task>__<hash>/`, including the trajectory, terminal recording, and verifier result [domains/coding/README.md:23]().

```mermaid
flowchart TD
    subgraph "RRSI Coding Domain Execution"
        A[rrsi.py CLI] --> B{Select Command: smoke, baseline, run}
        B -- "smoke" --> C[Run 2 tasks, 1 trial each]
        B -- "baseline" --> D[Run 89 tasks, 2 trials each]
        B -- "run" --> E[Run T=20 rounds, 2 candidates/round]
    end

    subgraph "Per-Trial Execution"
        F[Terminus-2 Agent (H_0)] --> G[Drives Docker Container via tmux]
        G --> H[Executes Task]
        H --> I{Unit Tests Pass?}
        I -- "Yes" --> J[Trial Success]
        I -- "No / Crash / Missing" --> K[Trial Failure]
        K --> L[Score Calculation: Fraction of successful trials]
    end

    subgraph "Artifacts"
        M[runs/coding/jobs/<job>/<task>__<hash>/]
        N[Trajectory]
        O[Terminal Recording]
        P[Verifier Result]
    end

    F -- "Uses" --> Q[harbor_terminus2 components: terminus_2.py, tmux_session.py, parsers, mechanisms, templates]
    G -- "Requires" --> R[Docker]
    G -- "Requires" --> S[harbor library]
    G -- "Requires" --> T[VERTEXAI_PROJECT/LOCATION]

    C --> F
    D --> F
    E --> F
    J --> M
    K --> M
    M --> N
    M --> O
    M --> P
```
Sources:
- [domains/coding/README.md:3-5]()
- [domains/coding/README.md:10-12]()
- [domains/coding/README.md:17-19]()
- [domains/coding/README.md:23]()

---

# Page: archipelago runner and harnesses

# archipelago runner and harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/README.md](domains/eng/README.md)
- [domains/workspace/adapter.py](domains/workspace/adapter.py)

</details>



This page details the `archipelago` runner and its associated harnesses, specifically `harness_eng` and `harness_workspace`. These components serve as the initial harnesses (H_0) for the engineering and workspace domains, respectively, within the RRSI framework. The `archipelago` directory contains the core agent, model, saving, and utility functionalities that these harnesses leverage.

## Archipelago Runner Overview

The `third_party/archipelago` directory houses a vendored codebase that provides the foundational agentic capabilities for certain RRSI domains. It includes components for defining agents, interacting with models, managing state saving, and various utility functions. This codebase is integrated into RRSI as a frozen starting point (H_0) for evolution.

### Key Components within `archipelago`

*   **Agents**: The `archipelago` runner provides a framework for defining and executing agents. For instance, the `react_toolbelt` agent is a prominent example used in the EngDesign domain [domains/eng/README.md:4] and the Workspace domain [domains/workspace/adapter.py:28-29]().
*   **Models**: Functionality for interacting with various language models is encapsulated within `archipelago`.
*   **Save/Load**: Mechanisms for saving and loading agent states and trajectories are provided, which is crucial for reproducibility and analysis within RRSI.
*   **Utilities**: A collection of helper functions and classes that support the agent's operation, such as parsing outputs or managing tool interactions.

## `harness_eng` for the Engineering Domain

The `harness_eng` module, located at `third_party/archipelago/harness_eng/`, serves as the H_0 for the Engineering domain. It utilizes the `react_toolbelt` agent from `archipelago` with a basic system prompt and task wrapper [domains/eng/README.md:4]().

### EngDesign Domain Integration

The Engineering domain, specifically the EngDesign instance, uses `harness_eng` to run its tasks. The `RRSI_HARNESS_MODULE` environment variable is set to `harness_eng.main` to specify this harness [domains/eng/README.md:4]().

The EngDesign tasks involve generating designs, and the `harness_eng` agent interacts with a "frozen MCP tool gateway" which provides file tools, PDF reading capabilities, and a jailed `code_exec` environment [domains/eng/README.md:26](). This setup ensures that the agent's actions are constrained and verifiable.

```mermaid
graph TD
    subgraph "RRSI Framework"
        RRSI_CLI["rrsi.py CLI"] --> RunCommand["run command"]
        RunCommand --> DomainAdapter["domains/eng/adapter.py"]
    end

    subgraph "Engineering Domain"
        DomainAdapter --> HarnessEnv["Environment Variables (e.g., RRSI_HARNESS_MODULE)"]
        HarnessEnv --> HarnessEng["third_party/archipelago/harness_eng/main.py"]
        HarnessEng --> ReactToolbeltAgent["archipelago/agents/react_toolbelt_agent"]
        ReactToolbeltAgent --> MCPGateway["MCP Tool Gateway (GATEWAY_PORT)"]
        MCPGateway --> CodeExecJail["Jailed Code Execution (bwrap)"]
        CodeExecJail --> EngDesignTasks["EngDesign-Open Tasks"]
        EngDesignTasks --> VerdictJSON["verdict.json (combined_score, passed, valid)"]
    end

    style RRSI_CLI fill:#fff,stroke:#333,stroke-width:2px
    style RunCommand fill:#fff,stroke:#333,stroke-width:2px
    style DomainAdapter fill:#fff,stroke:#333,stroke-width:2px
    style HarnessEnv fill:#fff,stroke:#333,stroke-width:2px
    style HarnessEng fill:#fff,stroke:#333,stroke-width:2px
    style ReactToolbeltAgent fill:#fff,stroke:#333,stroke-width:2px
    style MCPGateway fill:#fff,stroke:#333,stroke-width:2px
    style CodeExecJail fill:#fff,stroke:#333,stroke-width:2px
    style EngDesignTasks fill:#fff,stroke:#333,stroke-width:2px
    style VerdictJSON fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: EngDesign Domain Data Flow with `harness_eng`**

Sources:
* [domains/eng/README.md:4]()
* [domains/eng/README.md:26]()

## `harness_workspace` for the Workspace Domain

The `harness_workspace` module, located at `third_party/archipelago/harness_workspace`, is the H_0 for the Workspace domain. Similar to the Engineering domain, it leverages the `react_toolbelt` engine from `archipelago` [domains/workspace/adapter.py:28-29]().

### Workspace Domain Integration

The `WorkspaceDomain` class in `domains/workspace/adapter.py` explicitly sets its `harness_path` to `"../../third_party/archipelago/harness_workspace"` [domains/workspace/adapter.py:94](). The `RRSI_HARNESS_MODULE` environment variable is set to `harness_workspace.main` during evaluation [domains/workspace/adapter.py:141]().

The evaluation process for the Workspace domain involves multiple production passes (`produce.sh` and `workspace_driver.py`) followed by a rubric judge (`workspace_judge.py`) [domains/workspace/adapter.py:31-33](). The agent's performance is scored based on criteria passed, with a missing trial failing every criterion [domains/workspace/adapter.py:36-37]().

The `WorkspaceDomain` also defines `critic_patterns` to prevent the agent from introducing specific sensitive information or references into its edits, such as task IDs, world IDs, or references to the judge itself [domains/workspace/adapter.py:97-102](). It also defines `component_signals` which are regex patterns used to identify and categorize different aspects of the agent's behavior or modifications, such as memory management, context management, output plumbing, control flow, configuration, and prompt engineering [domains/workspace/adapter.py:103-113]().

```mermaid
graph TD
    subgraph "RRSI Framework"
        RRSI_CLI_W["rrsi.py CLI"] --> RunCommand_W["run command"]
        RunCommand_W --> WorkspaceDomainAdapter["domains/workspace/adapter.py"]
    end

    subgraph "Workspace Domain"
        WorkspaceDomainAdapter --> HarnessPath["harness_path = third_party/archipelago/harness_workspace"]
        WorkspaceDomainAdapter --> HarnessEnv_W["Environment Variables (e.g., RRSI_HARNESS_MODULE)"]
        HarnessEnv_W --> HarnessWorkspace["third_party/archipelago/harness_workspace/main.py"]
        HarnessWorkspace --> ReactToolbeltEngine["archipelago/engine/runner/agents/react_toolbelt_engine"]
        ReactToolbeltEngine --> ProduceScript["produce.sh"]
        ProduceScript --> WorkspaceDriver["workspace_driver.py"]
        WorkspaceDriver --> Deliverables["output/ (deliverables)"]
        Deliverables --> WorkspaceJudge["workspace_judge.py"]
        WorkspaceJudge --> ScoresJSON["scores.json (per-criterion verdicts)"]
        WorkspaceDomainAdapter --> CriticPatterns["critic_patterns (regex denylists)"]
        WorkspaceDomainAdapter --> ComponentSignals["component_signals (behavior categorization)"]
    end

    style RRSI_CLI_W fill:#fff,stroke:#333,stroke-width:2px
    style RunCommand_W fill:#fff,stroke:#333,stroke-width:2px
    style WorkspaceDomainAdapter fill:#fff,stroke:#333,stroke-width:2px
    style HarnessPath fill:#fff,stroke:#333,stroke-width:2px
    style HarnessEnv_W fill:#fff,stroke:#333,stroke-width:2px
    style HarnessWorkspace fill:#fff,stroke:#333,stroke-width:2px
    style ReactToolbeltEngine fill:#fff,stroke:#333,stroke-width:2px
    style ProduceScript fill:#fff,stroke:#333,stroke-width:2px
    style WorkspaceDriver fill:#fff,stroke:#333,stroke-width:2px
    style Deliverables fill:#fff,stroke:#333,stroke-width:2px
    style WorkspaceJudge fill:#fff,stroke:#333,stroke-width:2px
    style ScoresJSON fill:#fff,stroke:#333,stroke-width:2px
    style CriticPatterns fill:#fff,stroke:#333,stroke-width:2px
    style ComponentSignals fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Workspace Domain Data Flow with `harness_workspace`**

Sources:
* [domains/workspace/adapter.py:28-29]()
* [domains/workspace/adapter.py:31-33]()
* [domains/workspace/adapter.py:36-37]()
* [domains/workspace/adapter.py:94]()
* [domains/workspace/adapter.py:97-102]()
* [domains/workspace/adapter.py:103-113]()
* [domains/workspace/adapter.py:141]()

Sources:
* [domains/eng/README.md:4]()
* [domains/eng/README.md:26]()
* [domains/workspace/adapter.py:28-29]()
* [domains/workspace/adapter.py:31-33]()
* [domains/workspace/adapter.py:36-37]()
* [domains/workspace/adapter.py:94]()
* [domains/workspace/adapter.py:97-102]()
* [domains/workspace/adapter.py:103-113]()
* [domains/workspace/adapter.py:141]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/coding/README.md](domains/coding/README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



This page defines key terms and concepts used within the RRSI codebase, providing context, implementation details, and pointers to relevant code sections.

## Harness
A harness refers to the surrounding code, prompts, control flow, tools, memory management, and context management that an LLM agent uses to interact with its environment and solve tasks. It essentially defines the agent's capabilities and behavior. RRSI focuses on evolving these harnesses.
Sources: [README.md:15-18]()

## H_0
`H_0` denotes the initial, frozen starting harness for a given domain. This is the baseline harness from which the RRSI search process begins. These harnesses are typically vendored into the `third_party/` directory.
Sources: [README.md:34](), [domains/coding/README.md:4]()

## Evolve Set
The evolve set is a fixed set of tasks or problems used to evaluate candidate harnesses during the RRSI search. The goal is to improve harness performance on this set without overfitting, which is why out-of-distribution (OOD) evaluations are also performed.
Sources: [README.md:16](), [domains/coding/README.md:3]()

## OOD (Out-of-Distribution)
OOD refers to evaluation on a set of tasks or problems that are distinct from the evolve set. This is crucial for assessing whether improvements on the evolve set generalize to new, unseen scenarios, thereby detecting overfitting.
Sources: [README.md:16](), [domains/coding/README.md:6]()

## Edit Budget `b_t`
The edit budget `b_t` is an annealed parameter that caps the number of independent edits a candidate harness may bundle in a single proposal round. It is enforced during the proposal phase to regularize the search.
Sources: [README.md:22](), [README.md:43]()

## Tried Set `T_t`
The tried set `T_t` is a historical record of all edits that have been proposed and evaluated. This history is used to prevent the proposer from redrawing falsified hypotheses and to guide exploration.
Sources: [README.md:23](), [README.md:44]()

## Stall Flag
The stall flag is a mechanism within the `History` module that indicates if the search has stalled. When a stall is detected, the search is redirected towards components that have not yet been exercised, encouraging exploration.
Sources: [README.md:24](), [README.md:45]()

## Prune Set `B_t`
The prune set `B_t` contains components that have stopped contributing positively to the harness's performance. These components are identified and handed to the proposer, which can then remove them from future candidate harnesses.
Sources: [README.md:29](), [README.md:52]()

## Novelty
Novelty (`nu_t`) refers to structural component types (e.g., `client_tool`, `skill`, `memory`, `subagent`) that have never been part of a winning edit. This concept is used to guide exploration by encouraging the proposer to try new types of components.
Sources: [README.md:24](), [README.md:51]()

## Critic
The critic is a screening mechanism that reviews every candidate harness before it is evaluated. It uses domain-specific regex denylists and LLM-based review with bounded repair to prevent the introduction of undesirable or problematic code.
Sources: [README.md:26](), [README.md:48]()

## Noise-Adjusted Floor
The noise-adjusted floor is a selection criterion that blocks gains within the evaluation variance. A candidate harness must demonstrate an improvement beyond this floor to be considered better than the incumbent, preventing the selection of changes due to random noise.
Sources: [README.md:27](), [README.md:50]()

## Delta / `delta_z`
`delta` represents the noise band, a fixed value per instance in `rrsi.json` that quantifies the evaluation variance. `delta_z` is a multiplier for `delta` used in certain selection rules. `delta` can be re-estimated using the `calibrate` command if set to `null`.
Sources: [README.md:53](), [domains/eng/rrsi.json:10-11]()

## Cost Rule
The cost rule is a selection criterion that requires any added inference tokens (or other computational costs) to be justified by a measured gain in performance. This prevents the selection of more expensive harnesses that do not offer proportional benefits.
Sources: [README.md:27](), [README.md:50]()

## Guards
Guards are non-compensatory domain-specific criteria that a candidate harness must satisfy to be considered valid. For example, in the engineering domain, guards might include limits on valid-rate drop or no-submission rise. If a candidate violates a guard, it is rejected regardless of its score.
Sources: [README.md:54](), [domains/eng/rrsi.json:24-25]()

## Worktree
A git worktree is a separate working directory that shares the same repository with other worktrees but has its own branch and working copy. In RRSI, every candidate harness is drafted, screened, and evaluated within its own git worktree, ensuring isolation and reproducibility.
Sources: [README.md:35-36]()

## `frontier.json`
`frontier.json` is a file located in `runs/<domain>/` that stores the current state of the RRSI search for a given domain. It contains information about the incumbent harness, its performance, and other metadata necessary to resume the search.
Sources: [README.md:86]()

## Harbor Job
In the coding domain, a harbor job refers to the execution of a single task within the harbor framework. Each evaluation round involves multiple harbor jobs, and their results are aggregated to determine the harness's performance.
Sources: [domains/coding/README.md:23]()

## Payload
In the engineering domain, the payload refers to the generated code or design artifact produced by the agent. The quality and validity of this payload are central to the evaluation process.
Sources: [domains/eng/rrsi.json:25]()

## `combined_score`
`combined_score` is a metric used to aggregate various performance indicators into a single score for a harness. While the primary score might be pass rate, `combined_score` can incorporate other factors like valid rate and no-payload rate.
Sources: [domains/eng/rrsi.json:2-3]()

## Valid Rate
The valid rate is a metric, particularly relevant in the engineering domain, that measures the proportion of tasks for which the harness produces a valid output or submission. A significant drop in valid rate can trigger a domain guard.
Sources: [domains/eng/rrsi.json:2-3](), [domains/eng/rrsi.json:24]()

## `EnvResolver`
`EnvResolver` is a component used in the engineering domain to manage and resolve environment variables and dependencies for tasks, particularly during the building of the frontier manifest.

## Withheld Globs
Withheld globs are patterns used to exclude certain files or directories from the initial seed payload when building the EngDesign benchmark. These files are then used for out-of-distribution evaluation.

## Code_exec Jail
The `code_exec` jail is a security mechanism, likely implemented using `bwrap` (bubblewrap), that isolates code execution environments. This prevents potentially malicious or buggy agent-generated code from affecting the host system.

## MCP Gateway
The MCP (Multi-Cloud Platform) gateway is an interface used in the engineering domain to interact with external services or resources, potentially for running evaluations or accessing specific tools.
Sources: [domains/eng/rrsi.json:27]()

### RRSI System Overview
```mermaid
graph TD
    subgraph "RRSI Search Loop"
        A[Harness H_t] --> B{Analyze(H_t, D)};
        B --> C{Propose Edits (b_t, T_t, B_t, novelty)};
        C --> D{Candidate Harness H_c};
        D --> E{Critic (Leakage Control)};
        E --> F{Evaluate (Evolve Set)};
        F --> G{Selection (Noise-Adjusted Floor, Cost Rule, Guards)};
        G --> H{Harness H_{t+1}};
        H --> I{Fast-Forward Git Branch};
        I --> A;
    end

    subgraph "Regularization Mechanisms"
        subgraph "Proposal Side"
            C -- "Edit Budget b_t" --> rrsi_schedule_edit_budget[rrsi/schedule.py:edit_budget()];
            C -- "Tried Set T_t" --> rrsi_history_History[rrsi/history.py:History];
            C -- "Stall Flag" --> rrsi_history_stall_flag[rrsi/history.py:stall_flag];
            C -- "Prune Set B_t" --> rrsi_history_prune_set[rrsi/history.py:prune_set];
            C -- "Novelty nu_t" --> rrsi_components_novelty[rrsi/components.py:novelty];
        end
        subgraph "Selection Side"
            E -- "Critic" --> rrsi_critic_Critic[rrsi/critic.py:Critic];
            G -- "Noise-Adjusted Floor" --> rrsi_selection_selection[rrsi/selection.py];
            G -- "Cost Rule" --> rrsi_selection_selection;
            G -- "Guards" --> Domain_guards[Domain.guards];
            G -- "Delta / delta_z" --> rrsi_calibrate_calibrate[rrsi/calibrate.py];
        end
    end

    subgraph "Code Entities"
        rrsi_schedule_edit_budget;
        rrsi_history_History;
        rrsi_history_stall_flag;
        rrsi_history_prune_set;
        rrsi_components_novelty;
        rrsi_critic_Critic;
        rrsi_selection_selection;
        Domain_guards;
        rrsi_calibrate_calibrate;
        rrsi_analyst_Analyst[rrsi/analyst.py];
        rrsi_propose_Proposer[rrsi/propose.py];
        rrsi_evaluate_aggregate[rrsi/evaluate.py:aggregate()];
        rrsi_gitops_worktree[rrsi/gitops.py];
    end

    B --> rrsi_analyst_Analyst;
    C --> rrsi_propose_Proposer;
    F --> rrsi_evaluate_aggregate;
    I --> rrsi_gitops_worktree;

    style rrsi_schedule_edit_budget fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_History fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_stall_flag fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_prune_set fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_components_novelty fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_critic_Critic fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_selection_selection fill:#fff,stroke:#333,stroke-width:2px
    style Domain_guards fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_calibrate_calibrate fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_analyst_Analyst fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_propose_Proposer fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_evaluate_aggregate fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_gitops_worktree fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [README.md:10-29](), [README.md:43-54]()

### Domain-Specific Components and Jails
```mermaid
graph TD
    subgraph "Coding Domain"
        C1[Harness: harbor_terminus2] --> C2[Harbor Job];
        C2 --> C3[Docker Container];
        C3 --> C4[tmux Session];
        C4 --> C5[Terminal-Bench 2.1 Tasks];
        C5 --> C6[OOD: SWE-bench Verified];
    end

    subgraph "Engineering Domain"
        E1[Harness: harness_eng] --> E2[MCP Gateway];
        E2 --> E3[Code_exec Jail (bwrap)];
        E3 --> E4[EngDesign-Open Tasks];
        E4 --> E5[Payload Generation];
        E5 --> E6[Withheld Globs (OOD)];
        E7[EnvResolver] --> E4;
    end

    subgraph "Workspace Domain"
        W1[Harness: harness_workspace] --> W2[Workspace Driver];
        W2 --> W3[LLM Judge];
        W3 --> W4[Harvey LAB Tasks];
        W4 --> W5[OOD: JobBench, GDPval, APEX-Agents];
    end

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style C2 fill:#fff,stroke:#333,stroke-width:2px
    style C3 fill:#fff,stroke:#333,stroke-width:2px
    style C4 fill:#fff,stroke:#333,stroke-width:2px
    style C5 fill:#fff,stroke:#333,stroke-width:2px
    style C6 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style E2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
    style E5 fill:#fff,stroke:#333,stroke-width:2px
    style E6 fill:#fff,stroke:#333,stroke-width:2px
    style E7 fill:#fff,stroke:#333,stroke-width:2px
    style W1 fill:#fff,stroke:#333,stroke-width:2px
    style W2 fill:#fff,stroke:#333,stroke-width:2px
    style W3 fill:#fff,stroke:#333,stroke-width:2px
    style W4 fill:#fff,stroke:#333,stroke-width:2px
    style W5 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [domains/coding/README.md:4](), [domains/coding/README.md:10-11](), [domains/coding/README.md:23](), [domains/eng/rrsi.json:27]()