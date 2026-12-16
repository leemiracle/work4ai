# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



Kernel Design Agents (KDA) is an agent-centric workflow designed to assist engineers in researching, implementing, verifying, and iterating on performance-sensitive CUDA kernel tasks [README.md:1-3](). By providing a structured framework for interaction between human developers and AI coding agents (such as Claude Code), KDA ensures that kernel optimization remains rigorous, reproducible, and data-driven.

The KDA repository serves as a **generic reference library** for these workflows [CLAUDE.md:3](). It provides the prompts, skill integrations, and organizational rules necessary to manage the lifecycle of a kernel implementation—from initial research to final performance profiling.

### Design Philosophy

The core philosophy of KDA is built on three pillars:

1.  **Task-Agnosticism**: The repository contains reusable mechanics. It does not store task-specific datasets, private harnesses, or generated implementations [CLAUDE.md:8-11]().
2.  **Evidence-Based Promotion**: Agents must record candidate relationships, evaluation results, and profiling evidence (e.g., NCU reports) before promoting a code change as a "candidate" [CLAUDE.md:24](), [README.md:49-50]().
3.  **Workspace Isolation**: Implementation work occurs in a separate workspace to keep the core KDA repository clean and focused on workflow logic [README.md:43](), [README.md:56]().

### System Architecture and Code Entities

The following diagram illustrates how the KDA repository interacts with an external implementation workspace and the Claude Code environment through specific code entities and skills.

**KDA System Interaction Map**
```mermaid
graph TD
    subgraph "KDA Repository (Reference)"
        A["prompts/basic-flow.md"]
        B["CLAUDE.md (Agent Rules)"]
        subgraph "skills/ (Submodules)"
            S1["ncu-report-skill"]
            S2["KernelWiki"]
        end
    end

    subgraph "Claude Code Environment"
        CC["Claude Code Session"]
        H["PolyArch/humanize Plugin"]
        SKL["~/.claude/skills/"]
    end

    subgraph "Task Implementation Workspace"
        D1["docs/draft.md"]
        D2["docs/plan.md"]
        EV["benchmark.csv"]
        CJ["candidates.jsonl"]
    end

    A -.->|Loaded into| CC
    B -.->|Governs| CC
    S1 -.->|Symlinked to| SKL
    S2 -.->|Symlinked to| SKL
    H -.->|Converts| D1
    D1 -.->|To| D2
    CC -.->|Writes| D1
    CC -.->|Updates| EV
    CC -.->|Logs| CJ
```
Sources: [README.md:9-14](), [README.md:23-32](), [README.md:58-68](), [CLAUDE.md:13-26]()

### Repository Organization

The repository is structured to separate the agent's instructions from the tools it uses:

| Directory/File | Purpose |
| :--- | :--- |
| `prompts/` | Contains task-agnostic starter prompts like `basic-flow.md` [README.md:12-13](). |
| `skills/` | Submodules for external capabilities (Profiling, Domain Knowledge) [README.md:23-26](). |
| `docs/` | Documentation for the end-to-end KDA workflow [README.md:11](). |
| `CLAUDE.md` | Global instructions and governance rules for the agent [CLAUDE.md:1-3](). |

### The Implementation Loop

KDA follows a nine-step "Minimal Flow" to ensure code quality and performance gains are verified:

1.  **Setup**: Initialize a separate workspace and define a "Task Contract" (objectives and constraints) [README.md:43-44]().
2.  **Research**: Use `KernelWiki` or local code analysis to understand the problem [CLAUDE.md:20](), [CLAUDE.md:32]().
3.  **Drafting**: Write a high-level approach to `docs/draft.md` [README.md:47]().
4.  **Planning**: Convert the draft into an executable `docs/plan.md` using the `humanize` plugin [README.md:48]().
5.  **Iteration**: Implement changes in small increments [CLAUDE.md:23]().
6.  **Validation**: Run mandatory validation commands to ensure correctness [README.md:49]().
7.  **Profiling**: Use `ncu-report-skill` to gather performance metrics [CLAUDE.md:33]().
8.  **Recording**: Log results in `benchmark.csv` and `candidates.jsonl` [README.md:50]().
9.  **Promotion**: Decide whether to keep or reject the candidate based on evidence [CLAUDE.md:24]().

**Workflow Information Flow**
```mermaid
graph LR
    "Task Contract" --> "prompts/basic-flow.md"
    "prompts/basic-flow.md" --> "docs/draft.md"
    "docs/draft.md" -- "humanize" --> "docs/plan.md"
    "docs/plan.md" --> "Implementation"
    "Implementation" --> "benchmark.csv"
    "Implementation" --> "candidates.jsonl"
```
Sources: [README.md:41-50](), [CLAUDE.md:13-26]()

### Next Steps

To begin using Kernel Design Agents, refer to the following child pages:

*   **[Getting Started](#1.1)**: Instructions on cloning the repo, linking skills, and installing the `humanize` plugin.
*   **[Repository Structure and Rules](#1.2)**: Detailed explanation of the directory layout and the strict rules governing what should (and should not) be committed to this repository.

Sources: [README.md:16-40](), [CLAUDE.md:5-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



The Kernel Design Agents (KDA) repository provides a structured, agent-centric workflow for researching, implementing, and optimizing performance-sensitive CUDA kernels. This guide details the technical setup required to prepare your environment for an agent-led session, including submodule management, skill linking, and plugin installation.

## 1. Environment Setup

The KDA framework relies on a set of external skills and plugins to extend the capabilities of the Claude Code agent. The primary repository serves as a library of prompts and skill references, while implementation occurs in isolated workspaces.

### Cloning the Repository
The repository uses Git submodules to manage external skills. You must clone with the `--recurse-submodules` flag to ensure the `skills/` directory is populated.

```bash
git clone --recurse-submodules https://github.com/mit-han-lab/kernel-design-agents.git
cd kernel-design-agents
```
**Sources:** [README.md:19-21](), [.gitmodules:1-6]()

### Linking Skills to Claude Code
Claude Code looks for executable skills in the `~/.claude/skills` directory. KDA provides two primary submodules that must be symlinked into this directory to be accessible during an agent session.

1.  **ncu-report-skill**: Provides NVIDIA Nsight Compute (NCU) profiling and interpretation capabilities [[.gitmodules:4-6]]().
2.  **KernelWiki**: A domain-specific knowledge base for GPU kernel optimization [[.gitmodules:1-3]]().

**Implementation Commands:**
```bash
# Create the skills directory if it doesn't exist
mkdir -p ~/.claude/skills

# Create symbolic links to the submodules
ln -s "$(pwd)/skills/ncu-report-skill" ~/.claude/skills/ncu-report-skill
ln -s "$(pwd)/skills/KernelWiki" ~/.claude/skills/KernelWiki
```
**Sources:** [README.md:23-26]()

### Installing the Humanize Plugin
The `humanize` plugin is used to bridge the gap between high-level architectural drafts (`docs/draft.md`) and executable plans (`docs/plan.md`). It is installed via the Claude Code plugin marketplace.

```text
/plugin marketplace add PolyArch/humanize
/plugin install humanize@PolyArch
```
**Sources:** [README.md:34-39]()

## 2. Data Flow and System Architecture

The following diagram illustrates how the local environment interacts with the Claude Code agent and the KDA repository assets.

### System Interaction Diagram
"Local Environment to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Local Filesystem"
        KDA_REPO["kernel-design-agents/"]
        CLAUDE_DIR["~/.claude/skills/"]
        WORKSPACE["task-workspace/"]
    end

    subgraph "KDA Repository Entities"
        BASIC_FLOW["prompts/basic-flow.md"]
        NCU_SKILL["skills/ncu-report-skill/"]
        WIKI_SKILL["skills/KernelWiki/"]
    end

    subgraph "Claude Code Agent Space"
        AGENT["Claude Code Session"]
        HUMANIZE["PolyArch/humanize Plugin"]
    end

    KDA_REPO -->|"ln -s"| CLAUDE_DIR
    NCU_SKILL -.-> CLAUDE_DIR
    WIKI_SKILL -.-> CLAUDE_DIR
    
    CLAUDE_DIR -->|"Skill Execution"| AGENT
    HUMANIZE -->|"Plan Conversion"| AGENT
    BASIC_FLOW -->|"Context Injection"| AGENT
    
    AGENT -->|"Writes Artifacts"| WORKSPACE
```
**Sources:** [README.md:19-39](), [README.md:58-68](), [.gitmodules:1-6]()

## 3. Launching Your First Session

KDA enforces a strict separation between the core framework and the implementation workspace to maintain data hygiene and prevent task-specific artifacts from polluting the repository.

### Workspace Initialization
Before starting the agent, create a separate directory for your task. The agent will use this space to store benchmarks, candidate implementations, and profiling reports.

| Entity | Purpose |
| :--- | :--- |
| `docs/draft.md` | Initial high-level implementation ideas and risk assessment. |
| `docs/plan.md` | Executable, step-by-step implementation instructions. |
| `benchmark.csv` | Record of performance metrics across different candidates. |
| `candidates.jsonl` | Lineage and metadata for every implementation attempt. |

**Sources:** [README.md:43-50](), [README.md:58-68]()

### The Initialization Loop
Once the workspace is prepared, the transition from "Natural Language Space" (the Task Contract) to "Code Entity Space" (the implementation) follows a 9-step workflow.

"Natural Language to Code Entity Workflow"
```mermaid
sequenceDiagram
    participant User
    participant Agent as Claude Code Agent
    participant Prompt as prompts/basic-flow.md
    participant Humanize as PolyArch/humanize
    participant Files as task-workspace/

    User->>Agent: Launch session in task-workspace/
    User->>Prompt: Fill Task Contract placeholders
    Prompt->>Agent: Inject basic-flow.md
    Agent->>Files: Write docs/draft.md (Initial Research)
    Agent->>Humanize: Process draft.md
    Humanize->>Files: Generate docs/plan.md (Actionable Steps)
    loop Iterative Implementation
        Agent->>Files: Write candidate code
        Agent->>Files: Execute validation/evaluation
        Agent->>Files: Record results in benchmark.csv
    end
```
**Sources:** [README.md:41-50](), [README.md:58-68]()

## 4. Workspace Hygiene
To ensure the KDA repository remains task-agnostic, the `.gitignore` file explicitly excludes implementation artifacts. Ensure your workspace does not overlap with the KDA repository root to avoid tracking these files.

**Excluded Patterns:**
*   `data/`, `outputs/`, `runs/`, `profile/`
*   `*.ncu-rep` (NCU Profiling reports)
*   `*.nsys-rep` (Nsight Systems reports)
*   `*.sqlite` (Profiling databases)

**Sources:** [.gitignore:1-7]()

---

# Page: Repository Structure and Rules

# Repository Structure and Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)

</details>



The Kernel Design Agents (KDA) repository is designed as a **task-agnostic framework** providing the structural backbone for agentic GPU kernel optimization. It serves as a library of reusable workflow mechanics, prompt templates, and external skill integrations rather than a collection of specific implementations.

## Directory Layout and Purpose

The repository maintains a strict separation between core agent logic and task-specific execution. The structure is designed to be lightweight, focusing on the "how" of kernel design rather than the "what" of a specific optimization task.

| Directory | Purpose | Visibility |
| :--- | :--- | :--- |
| `docs/` | Contains framework-level documentation and workflow specifications. | Tracked |
| `prompts/` | Reusable markdown templates (e.g., `basic-flow.md`) that define the agent's persona and loop. | Tracked |
| `skills/` | Git submodules linking to external capabilities like profiling tools or domain knowledge bases. | Tracked |
| `runs/` | Temporary directory for execution logs and intermediate agent artifacts. | Git-Ignored |
| `outputs/` | Storage for generated kernel code, binaries, or transformed data. | Git-Ignored |
| `profile/` | Profiling data including `.ncu-rep` and `.nsys-rep` files. | Git-Ignored |

### Repository Data Flow
The following diagram illustrates how the repository structures interact with the "Natural Language Space" (Prompts/Docs) and the "Code Entity Space" (Skills/Ignored Artifacts).

**Diagram: KDA Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["prompts/basic-flow.md"]
        D["docs/ (Framework Docs)"]
    end

    subgraph "Code Entity Space"
        S1["skills/ncu-report-skill (Submodule)"]
        S2["skills/KernelWiki (Submodule)"]
        H["humanize (Claude Plugin)"]
    end

    subgraph "Ignored Execution Space"
        R["runs/ (Logs)"]
        O["outputs/ (Kernels)"]
        PF["profile/ (*.ncu-rep)"]
    end

    P -->|Defines Workflow| R
    H -->|Executes| P
    S1 -->|Generates| PF
    S2 -->|Informs| P
    R -->|Produces| O
```
Sources: `CLAUDE.md:3-11` (), `CLAUDE.md:27-34` (), `.gitignore:1-7` ()

## Task-Agnostic Design Principle

A core tenet of the KDA repository is that it must remain "small and task-agnostic" `[CLAUDE.md:3-3]()`. This means that specific datasets, validators, or generated implementations for a particular competition (e.g., MLSys) are treated as **downstream applications** and must reside outside this repository `[CLAUDE.md:8-9]()`.

### Rules for Contributions
1.  **Language**: All repository-facing files, comments, and documentation must be in English `[CLAUDE.md:7-7]()`.
2.  **Scope**: Prefer documenting reusable workflow mechanics over private harnesses or specific acceptance thresholds `[CLAUDE.md:11-11]()`.
3.  **Isolation**: Task-specific prompts and candidate artifacts must not be committed to this repository `[CLAUDE.md:8-8]()`.

Sources: `CLAUDE.md:3-11` ()

## Governance and CLAUDE.md

The `CLAUDE.md` file acts as the "Constitution" for agents operating within this environment. It defines the mandatory 9-step implementation loop and the rules for resource usage.

### The Implementation Loop
When an agent initiates a new task, it follows a structured sequence that transitions from high-level planning to low-level profiling:

1.  **Workspace Entry**: Initialize a separate implementation workspace `[CLAUDE.md:17-17]()`.
2.  **Task Definition**: Define objectives, constraints, and promotion criteria `[CLAUDE.md:18-18]()`.
3.  **Prompt Initialization**: Load `prompts/basic-flow.md` `[CLAUDE.md:19-19]()`.
4.  **Research**: Read local task code and documentation `[CLAUDE.md:20-20]()`.
5.  **Drafting**: Write the initial plan to `docs/draft.md` `[CLAUDE.md:21-21]()`.
6.  **Conversion**: Transform the draft into an executable plan `[CLAUDE.md:22-22]()`.
7.  **Iteration**: Implement in small batches, validating each candidate `[CLAUDE.md:23-23]()`.
8.  **Recording**: Log candidate relationships and profiling evidence `[CLAUDE.md:24-24]()`.
9.  **Maintenance**: Ensure the core KDA repo remains focused on the reusable flow `[CLAUDE.md:25-25]()`.

**Diagram: Workflow Transition from Logic to File System**
```mermaid
graph LR
    subgraph "Agent Logic (prompts/)"
        BF["basic-flow.md"]
    end

    subgraph "Task Workspace (Downstream)"
        DR["docs/draft.md"]
        PL["docs/plan.md"]
        BC["benchmark.csv"]
    end

    subgraph "Validation (skills/)"
        NCU["ncu-report-skill"]
    end

    BF -->|Step 5| DR
    DR -->|Step 6| PL
    PL -->|Step 7/8| BC
    PL -->|Step 8| NCU
```
Sources: `CLAUDE.md:13-26` ()

## Repository vs. Downstream Workspace

To maintain cleanliness, the repository uses a strict `.gitignore` to ensure that execution artifacts do not leak into the framework code.

| Feature | KDA Repository (Core) | Downstream Workspace (Task) |
| :--- | :--- | :--- |
| **Workflow** | `prompts/basic-flow.md` | `docs/plan.md` |
| **Code** | Framework Skills | Generated Kernels |
| **Data** | None | Datasets, `benchmark.csv` |
| **Evidence** | Skill Definitions | `*.ncu-rep`, `*.sqlite` |

### Ignored Artifacts
The following patterns are explicitly excluded from the repository to prevent bloat and maintain task-agnosticism:
- **Data/Logs**: `data/`, `runs/`, `outputs/` `[.gitignore:1-3]()`.
- **Profiling**: `*.ncu-rep`, `*.nsys-rep`, `*.sqlite` `[.gitignore:5-7]()`.
- **Environment**: `.venv/`, `.cache/`, `__pycache__/` `[.gitignore:8-11]()`.

Sources: `.gitignore:1-14` (), `CLAUDE.md:8-10` ()

---

# Page: Agent Workflow

# Agent Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-flow.md](docs/agent-flow.md)

</details>



The Kernel Design Agents (KDA) workflow is a repeatable, evidence-driven loop designed for performance-sensitive engineering tasks, such as CUDA kernel optimization. It enforces a rigorous cycle of planning, implementation, and validation to ensure that agent-driven changes are both correct and measurable.

The workflow is intentionally decoupled from specific hardware or benchmarks, allowing it to be applied to various domains including compiler passes, runtime kernels, and infrastructure changes [docs/agent-flow.md:9-10]().

### The Core Philosophy: Workspace Isolation

A fundamental principle of the KDA workflow is the separation of the **Reusable Workflow** (defined in this repository) from the **Task Workspace** (the external directory where implementation occurs) [docs/agent-flow.md:7-8](). The task workspace owns the code, datasets, and generated artifacts, while the KDA repository provides the templates and skills to guide the agent [README.md:56-58]().

## Task Contract

Every agent session begins with a **Task Contract**. This is a mandatory definition of the project scope and success criteria. It ensures the agent understands the boundaries of the task before any code is written.

A Task Contract must specify:
*   **Objective**: The high-level goal.
*   **Correctness Requirements**: How to verify the implementation is bug-free.
*   **Constraints**: Limitations on APIs, languages, or dependencies.
*   **Commands**: Specific CLI commands for validation and evaluation.
*   **Promotion Criteria**: The threshold for accepting a candidate.

For a detailed reference of the schema and placeholder fields, see [Task Contract](#2.1).

> **Sources:** [docs/agent-flow.md:23-34](), [README.md:44-44]()

## The Minimal Loop

The implementation process follows a nine-step "Minimal Loop." This cycle transitions the agent from initial research to a final, promoted candidate through iterative refinement.

### Workflow Overview Diagram

This diagram illustrates how the high-level workflow steps interact with specific files and entities within the implementation workspace.

```mermaid
graph TD
    subgraph "Natural Language Space (Planning)"
        A["Task Contract"] --> B["docs/draft.md"]
        B --> C["docs/plan.md"]
    end

    subgraph "Code Entity Space (Implementation)"
        C --> D["Candidate Implementation"]
        D --> E["Validation Command"]
        E --> F["Evaluation Command"]
    end

    subgraph "Evidence Space (Verification)"
        F --> G["benchmark.csv"]
        F --> H["profile/ (*.ncu-rep)"]
        G & H --> I["candidates.jsonl"]
        I --> J{"Promotion Decision"}
    end

    J -- "Reject/Revise" --> C
    J -- "Promote" --> K["Final Candidate"]
```
**Sources:** [docs/agent-flow.md:11-21](), [README.md:41-50]()

For a step-by-step walkthrough of these nine steps, see [The Minimal Loop](#2.2).

## Evidence Records and Candidate Tracking

A critical requirement of the KDA workflow is that agents must record context for every attempt. This prevents "silent failures" and allows human engineers to reconstruct the lineage of a performance improvement.

The workflow utilizes a set of standardized files in the task workspace to track progress:

| File | Role |
| :--- | :--- |
| `docs/draft.md` | Initial research and brainstorming [docs/agent-flow.md:39-39](). |
| `docs/plan.md` | The executable, step-by-step instructions [docs/agent-flow.md:40-40](). |
| `benchmark.csv` | Tabular logs of measurable performance results [docs/agent-flow.md:41-41](). |
| `candidates.jsonl` | Record of candidate names, parent links (lineage), and status [docs/agent-flow.md:42-42](). |
| `profile/` | Directory for profiler outputs (e.g., NVIDIA Nsight Compute reports) [docs/agent-flow.md:43-43](). |

### Promotion Rule
A candidate is only promoted if it satisfies the Task Contract and provides empirical evidence of improvement [docs/agent-flow.md:48-51](). Rejections must be documented with a reason rather than discarded.

For details on the evidence-record sub-system and lineage tracking, see [Evidence Records and Candidate Tracking](#2.3).

### Workspace Entity Mapping

The following diagram bridges the agent's conceptual workflow with the physical file structure it manages during a session.

```mermaid
graph LR
    subgraph "Agent Actions"
        direction TB
        ACT1["Inspect Workspace"]
        ACT2["Drafting"]
        ACT3["Execution"]
        ACT4["Profiling"]
    end

    subgraph "Workspace Entities"
        direction TB
        E1["/"]
        E2["docs/"]
        E3["profile/"]
        E4["benchmark.csv"]
        E5["candidates.jsonl"]
    end

    ACT1 --> E1
    ACT2 --> E2
    ACT3 --> E4
    ACT4 --> E3
    E4 & E3 --> E5
```
**Sources:** [README.md:58-68](), [docs/agent-flow.md:37-46]()

---

# Page: Task Contract

# Task Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-flow.md](docs/agent-flow.md)
- [prompts/basic-flow.md](prompts/basic-flow.md)

</details>



The **Task Contract** is the foundational schema that governs every agent session within the Kernel Design Agents (KDA) framework. It serves as the "source of truth" for the agent, defining the objective, constraints, and the rigorous criteria required for a candidate implementation to be promoted to the final solution. By formalizing these requirements upfront, the contract ensures that the agent's exploration remains evidence-based and aligned with the user's technical requirements.

## Purpose and Scope

The Task Contract is designed to bridge the gap between high-level user intent and executable machine actions. It moves beyond a simple "prompt" by requiring specific, measurable commands for validation and evaluation, alongside explicit promotion criteria.

In the KDA workflow, the contract is the first step of the **Minimal Loop** [docs/agent-flow.md:11-13](). It provides the constraints that the agent must respect when generating the `docs/draft.md` and subsequent implementation candidates [prompts/basic-flow.md:5-15]().

### Data Flow: Contract to Execution

The following diagram illustrates how the Task Contract elements flow from the initial prompt into the agent's workspace and drive the implementation cycle.

**Task Contract Information Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TC["Task Contract (prompts/basic-flow.md)"]
        OBJ["Objective & Requirements"]
        PROM["Promotion Criteria"]
    end

    subgraph "Code Entity Space"
        DRAFT["docs/draft.md"]
        PLAN["docs/plan.md"]
        VAL_CMD["Validation Command"]
        EVAL_CMD["Evaluation Command"]
        CAND["Candidate Implementation"]
        BENCH["benchmark.csv"]
        META["candidates.jsonl"]
    end

    TC -->|"Initializes"| DRAFT
    OBJ -->|"Informs"| DRAFT
    PROM -->|"Defines"| META
    
    DRAFT -->|"Converted to"| PLAN
    PLAN -->|"Executes"| VAL_CMD
    PLAN -->|"Executes"| EVAL_CMD
    
    VAL_CMD -->|"Verifies"| CAND
    EVAL_CMD -->|"Populates"| BENCH
    
    BENCH -->|"Evidence for"| PROM
    META -->|"Tracks Status via"| PROM
```
Sources: [docs/agent-flow.md:13-21](), [prompts/basic-flow.md:5-15](), [prompts/basic-flow.md:28-39]()

---

## Schema Reference

The Task Contract consists of eight mandatory fields. These are defined in the `prompts/basic-flow.md` template and must be populated at the start of a session [prompts/basic-flow.md:5-14]().

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| **Task Name** | A unique identifier for the current session. | [prompts/basic-flow.md:7]() |
| **Objective** | The user-facing goal (e.g., "Optimize Softmax kernel for H100"). | [prompts/basic-flow.md:8]() |
| **Correctness Requirements** | Required behavior, numerical tolerances, or invariants. | [prompts/basic-flow.md:9]() |
| **Performance/Quality Target** | The measurable target the agent is trying to reach. | [prompts/basic-flow.md:10]() |
| **Allowed Approaches** | Constraints on languages, libraries (e.g., CUDA, Triton), or APIs. | [prompts/basic-flow.md:11]() |
| **Validation Command** | The exact shell command that proves correctness. | [prompts/basic-flow.md:12]() |
| **Evaluation Command** | The command that measures the target metric (if different from validation). | [prompts/basic-flow.md:13]() |
| **Promotion Criteria** | The specific conditions required to accept a candidate. | [prompts/basic-flow.md:14]() |

Sources: [prompts/basic-flow.md:5-14](), [docs/agent-flow.md:23-33]()

---

## Promotion and Evidence Logic

The Task Contract is not merely a set of instructions; it defines the **Promotion Rule**. An agent is strictly forbidden from "completing" a task until the evidence recorded in the workspace matches the Promotion Criteria defined in the contract [docs/agent-flow.md:48-50]().

### The Decision Loop

The agent uses the validation and evaluation commands defined in the contract to generate evidence. This evidence is then compared against the contract's criteria to determine the next state of a candidate.

**Candidate State Transition**
```mermaid
stateDiagram-v2
    [*] --> "Drafting": Write docs/draft.md
    "Drafting" --> "Implementing": Convert to docs/plan.md
    "Implementing" --> "Validation": Run Validation Command
    
    "Validation" --> "Revision": Fails Correctness
    "Revision" --> "Implementing"
    
    "Validation" --> "Evaluation": Passes Correctness
    "Evaluation" --> "Recording": Run Evaluation Command
    
    "Recording" --> "Promotion": Meets Promotion Criteria
    "Recording" --> "Rejection": Fails Performance/Quality Target
    
    "Promotion" --> [*]: Task Complete
    "Rejection" --> "Drafting": Record Reason & Pivot
```
Sources: [docs/agent-flow.md:11-21](), [docs/agent-flow.md:48-50](), [prompts/basic-flow.md:16-26]()

### Evidence Requirements
The Task Contract mandates that specific files be updated to provide a "paper trail" for the promotion decision:
*   **`benchmark.csv`**: Must contain the output of the Evaluation Command [docs/agent-flow.md:41]().
*   **`candidates.jsonl`**: Must track the lineage (parent links) and the final status (promoted/rejected) of each attempt [docs/agent-flow.md:42]().
*   **`docs/draft.md`**: Must explicitly list the "evidence required to promote, revise, or reject a candidate" before any code is edited [prompts/basic-flow.md:37-39]().

Sources: [docs/agent-flow.md:35-46](), [prompts/basic-flow.md:28-39]()

---

# Page: The Minimal Loop

# The Minimal Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-flow.md](docs/agent-flow.md)
- [prompts/basic-flow.md](prompts/basic-flow.md)

</details>



The **Minimal Loop** is the core operational cycle of the Kernel Design Agents (KDA) framework. It defines a rigorous, nine-step sequence that transitions an agent from initial task perception to an evidence-backed implementation. This loop ensures that all changes are governed by a **Task Contract** and that every implementation candidate is tracked with empirical data before being promoted to the final solution.

## Workflow Overview

The loop is designed to prevent "hallucination-driven development" by forcing the agent to document its intent and validate its assumptions against the actual workspace state before modifying any source code.

### The Nine-Step Implementation Cycle

| Step | Phase | Action | Key Artifacts |
| :--- | :--- | :--- | :--- |
| 1 | **Definition** | Define the Task Contract | Task-specific prompt |
| 2 | **Inspection** | Inspect local workspace structure and baseline | File system, `ls -R` |
| 3 | **Drafting** | Write implementation-plan draft | `docs/draft.md` |
| 4 | **Planning** | Convert draft into an executable plan | `docs/plan.md` |
| 5 | **Implementation** | Implement a single candidate direction | Source code files |
| 6 | **Validation** | Run correctness checks | `Validation command` |
| 7 | **Measurement** | Measure performance/quality metrics | `Evaluation command` |
| 8 | **Recording** | Log evidence and decide on promotion | `benchmark.csv`, `candidates.jsonl` |
| 9 | **Iteration** | Repeat or conclude based on promotion criteria | N/A |

Sources: [docs/agent-flow.md:11-21](), [prompts/basic-flow.md:16-27]()

---

## Step-by-Step Walkthrough

### 1. Task Contract Definition
The loop begins with a structured prompt based on `prompts/basic-flow.md`. This contract defines the "North Star" for the agent, including the objective, correctness requirements, and the specific commands used for validation and evaluation.

Sources: [prompts/basic-flow.md:5-15]()

### 2. Workspace Inspection
The agent must read the repository structure, existing implementations, and tests to identify the **baseline behavior** and the **validation path**. This prevents the agent from reinventing existing utilities or breaking existing dependencies.

Sources: [prompts/basic-flow.md:18-19]()

### 3. Draft Creation (`docs/draft.md`)
Before writing any code, the agent creates a natural language draft. This draft serves as the bridge between the high-level Task Contract and the low-level implementation details.

**Draft Requirements:**
*   Identification of the current baseline.
*   Risk assessment and unknowns.
*   Ranked candidate directions (Value vs. Risk).
*   Specific validation/evaluation commands.
*   Promotion/rejection criteria.

Sources: [prompts/basic-flow.md:21](), [prompts/basic-flow.md:28-39](), [docs/agent-flow.md:39]()

### 4. Plan Conversion (`docs/plan.md`)
The agent (often assisted by the `humanize` plugin) converts the `docs/draft.md` into an executable `docs/plan.md`. While the draft is a discussion of strategy, the plan is a checklist of tactical steps.

Sources: [docs/agent-flow.md:16](), [docs/agent-flow.md:40]()

### 5. Candidate Implementation
The agent implements exactly **one** candidate at a time. This isolation is critical for MLSys-style work where multiple changes can have non-linear effects on performance.

Sources: [prompts/basic-flow.md:23]()

### 6. Validation and 7. Measurement
The agent executes the `Validation command` to ensure correctness (Step 6) and the `Evaluation command` to measure the target metric (Step 7). A candidate that fails validation is never measured for performance.

Sources: [docs/agent-flow.md:18-19](), [prompts/basic-flow.md:24]()

### 8. Evidence Recording and Promotion Decision
The results are recorded in the workspace tracking files.
*   **`benchmark.csv`**: Tabular data of metrics.
*   **`candidates.jsonl`**: Lineage of candidates and their status (Promoted, Revised, Rejected).
*   **`profile/`**: Profiler outputs (e.g., NCU reports).

**The Promotion Rule:** A candidate is promoted only if it satisfies the Task Contract AND has evidence of improvement/preservation of the target metric.

Sources: [docs/agent-flow.md:35-43](), [docs/agent-flow.md:48-51](), [prompts/basic-flow.md:25]()

---

## Logic Flow: From Draft to Promotion

The following diagram illustrates the transition from natural language requirements into the code entity space and the resulting evidence artifacts.

**Figure 1: The Implementation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Contract (basic-flow.md)"] --> B["docs/draft.md (Strategy)"]
    end

    subgraph "Execution Space"
        B --> C["docs/plan.md (Tactics)"]
        C --> D["Source Code Implementation"]
        D --> E["Validation Command"]
        E --> F["Evaluation Command"]
    end

    subgraph "Code Entity & Artifact Space"
        F --> G["benchmark.csv (Metrics)"]
        F --> H["candidates.jsonl (Lineage)"]
        F --> I["profile/ (NCU Reports)"]
    end

    G & H & I --> J{"Promotion Rule"}
    J -- "Rejected" --> B
    J -- "Promoted" --> K["Final Implementation"]
```
Sources: [docs/agent-flow.md:11-21](), [docs/agent-flow.md:35-43](), [prompts/basic-flow.md:28-37]()

---

## Data Flow and Artifact Relationships

The Minimal Loop relies on strict file-based communication between the agent and the workspace. The following diagram shows how different code entities interact with the workspace files.

**Figure 2: Workspace Data Flow**
```mermaid
graph LR
    subgraph "Agent Actions"
        direction TB
        Agent["Claude Agent"]
    end

    subgraph "Workspace Files"
        DRAFT["docs/draft.md"]
        PLAN["docs/plan.md"]
        CAND["candidates.jsonl"]
        BENCH["benchmark.csv"]
        PROF["profile/"]
    end

    Agent -- "1. Writes Draft" --> DRAFT
    Agent -- "2. Transforms to Plan" --> PLAN
    Agent -- "3. Updates Lineage" --> CAND
    Agent -- "4. Logs Metrics" --> BENCH
    Agent -- "5. Stores Traces" --> PROF

    PLAN -- "Governs" --> Agent
    CAND -- "Links Parent to" --> CAND
```
Sources: [docs/agent-flow.md:35-46](), [prompts/basic-flow.md:21-25]()

### Key Artifact Descriptions

| File | Purpose | Requirement |
| :--- | :--- | :--- |
| `docs/draft.md` | Initial research and brainstorming. | Must exist before any code changes. [prompts/basic-flow.md:39]() |
| `docs/plan.md` | Step-by-step implementation checklist. | Derived from the draft. [docs/agent-flow.md:40]() |
| `candidates.jsonl` | Tracks the "family tree" of attempts. | Records name, parent link, and status. [docs/agent-flow.md:42]() |
| `benchmark.csv` | Hard evidence for promotion. | Records measurable results. [docs/agent-flow.md:41]() |

Sources: [docs/agent-flow.md:35-46]()

---

# Page: Evidence Records and Candidate Tracking

# Evidence Records and Candidate Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-flow.md](docs/agent-flow.md)

</details>



The Evidence Records sub-system is a structured approach for logging the evolution of a task implementation. It ensures that every decision made by the agent—whether to promote, iterate, or reject a candidate—is backed by empirical data and documented lineage. This system transforms the ephemeral agent session into a permanent, auditable trail of engineering progress.

## Overview of the Evidence Sub-system

In the Kernel Design Agents (KDA) workflow, evidence is distributed across several files in the implementation workspace. These files serve as the "ground truth" for the agent's state and the history of the optimization process.

### Data Flow and Lineage
The following diagram illustrates how implementation ideas transition from natural language planning into structured code entities and evidence records.

**Diagram: Planning to Evidence Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Contract"] --> B["docs/draft.md"]
        B --> C["docs/plan.md"]
    end

    subgraph "Code Entity Space"
        C --> D["Candidate Implementation"]
        D --> E["Validation/Evaluation"]
    end

    subgraph "Evidence Record Space"
        E --> F["benchmark.csv"]
        E --> G["profile/ directory"]
        F & G --> H["candidates.jsonl"]
    end

    H -- "Promotion Decision" --> I["Final Artifact"]
```
Sources: [README.md:54-68](), [docs/agent-flow.md:35-47]()

## Core Evidence Files

### 1. Planning Documents
*   **`docs/draft.md`**: The initial research and brainstorming document. It contains the agent's first impressions of the workspace, identified risks, and ranked candidate directions. [README.md:47](), [docs/agent-flow.md:39-39]()
*   **`docs/plan.md`**: The executable version of the draft. This file serves as a checklist of atomic steps. It is often generated from the draft using the `humanize` plugin. [README.md:48-62](), [docs/agent-flow.md:40-40]()

### 2. `benchmark.csv` (Performance Tracking)
This tabular log captures measurable results from the evaluation command defined in the Task Contract. While the exact columns are task-dependent, it typically includes:
*   `candidate_id`: Link to the entry in `candidates.jsonl`.
*   `metric_value`: The primary target metric (e.g., latency, throughput, memory bandwidth).
*   `timestamp`: When the measurement occurred.
*   `environment`: Hardware or software context (e.g., A100 GPU, CUDA 12.4).

Sources: [README.md:66-66](), [docs/agent-flow.md:41-41]()

### 3. `candidates.jsonl` (Lineage and Status)
This is the central ledger of the implementation history. Each line is a JSON object representing a unique candidate version. It tracks the "parent-link" lineage, allowing users to see which previous attempt a new candidate was branched from.

**Key Fields in `candidates.jsonl`:**
| Field | Description |
| :--- | :--- |
| `id` | Unique identifier for the candidate. |
| `parent_id` | The ID of the candidate this was based on (null for baseline). |
| `status` | `active`, `promoted`, or `rejected`. |
| `validation` | Boolean or status string from the validation command. |
| `metrics` | Summary of key results from `benchmark.csv`. |
| `notes` | Brief explanation of the change or reason for rejection. |

Sources: [README.md:67-67](), [docs/agent-flow.md:42-42]()

### 4. `profile/` Directory
Contains high-fidelity evidence from profiling tools. In GPU kernel tasks, this typically includes `.ncu-rep` (Nsight Compute) or `.nsys-rep` (Nsight Systems) files. The agent uses the `ncu-report-skill` to parse these files and extract evidence such as SOL (Speed of Light) percentages or stall reasons. [README.md:65-65](), [docs/agent-flow.md:43-43]()

## The Promotion Rule

The transition from a candidate to a "promoted" state is governed by a strict rule to prevent regressions and ensure objective progress.

### Promotion Criteria
A candidate is promoted **only** if:
1.  It satisfies all correctness requirements in the Task Contract. [docs/agent-flow.md:50-50]()
2.  It passes the validation command. [docs/agent-flow.md:18-18]()
3.  There is empirical evidence (in `benchmark.csv` or `profile/`) that it improves or preserves the target metric. [docs/agent-flow.md:50-50]()

### Recording Rejections
Rejections are as important as promotions. If a candidate fails validation or regresses in performance, it must not be silently discarded. The agent must:
*   Update the status in `candidates.jsonl` to `rejected`.
*   Record the specific failure (e.g., "Accuracy drop of 2%", "L1 Cache throughput decreased").
*   Reference the rejection reason when planning the next iteration. [docs/agent-flow.md:50-50]()

## Implementation Mapping

The following diagram maps the logical evidence concepts to the specific files and directory structures used in the codebase.

**Diagram: Workspace Entity Mapping**
```mermaid
classDiagram
    class ImplementationWorkspace {
        +docs/draft.md
        +docs/plan.md
        +benchmark.csv
        +candidates.jsonl
    }
    class EvidenceArtifacts {
        +profile/*.ncu-rep
        +runs/
        +outputs/
    }
    class AgentActions {
        +validate()
        +measure()
        +record()
        +promote()
    }

    ImplementationWorkspace --|> EvidenceArtifacts : "references"
    AgentActions --> ImplementationWorkspace : "updates"
    AgentActions --> EvidenceArtifacts : "generates"
```
Sources: [README.md:59-68](), [docs/agent-flow.md:35-47]()

### Summary of Responsibilities
*   **The Agent**: Responsible for executing commands, interpreting results, and updating the records in `benchmark.csv` and `candidates.jsonl`. [README.md:49-50](), [docs/agent-flow.md:19-20]()
*   **The Human (or Humanize Plugin)**: Responsible for auditing the evidence and ensuring the `docs/plan.md` reflects a sound strategy based on recorded data. [README.md:48-48](), [docs/agent-flow.md:17-17]()

Sources:
- `README.md:47-68`
- `docs/agent-flow.md:11-21`
- `docs/agent-flow.md:35-51`

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/README.md](prompts/README.md)
- [prompts/basic-flow.md](prompts/basic-flow.md)

</details>



The `prompts/` directory serves as a task-agnostic library of agent behaviors and workflow definitions [prompts/README.md:1-5](). These templates define the operational logic of the **Kernel Design Agents (KDA)** system, ensuring that agents follow a rigorous implementation loop regardless of the specific kernel or optimization task being performed.

By centralizing behavior in these templates, the repository maintains a strict separation between **Agent Logic** (how to solve problems) and **Task Data** (what specific problem is being solved) [prompts/README.md:22-23]().

### Purpose and Philosophy

The primary role of the `prompts/` directory is to provide the "System Instructions" that govern the agent's session. These templates are designed to be:

*   **Task-Agnostic**: They contain placeholders for specific goals, constraints, and commands rather than hardcoded benchmarks [prompts/README.md:3-5]().
*   **Workflow-Oriented**: They enforce a specific sequence of actions—from workspace inspection to evidence-based promotion [prompts/basic-flow.md:16-27]().
*   **Evidence-Driven**: They mandate the creation of specific artifacts like `docs/draft.md` before any code is modified [prompts/basic-flow.md:30-39]().

### Mapping Natural Language Instructions to Workspace Entities

The following diagram illustrates how the instructions within a prompt template (Natural Language Space) map to specific files and actions within the implementation workspace (Code Entity Space).

**Prompt-to-Workspace Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        P[basic-flow.md] --> TC["Task Contract Section"]
        P --> WF["Workflow Steps"]
        P --> DR["Draft Requirements"]
    end

    subgraph "Code Entity Space (Task Workspace)"
        TC -.->|"Defines"| CMD["Validation/Evaluation Commands"]
        WF -.->|"Produces"| DRAFT["docs/draft.md"]
        WF -.->|"Produces"| PLAN["docs/plan.md"]
        WF -.->|"Updates"| LOGS["candidates.jsonl / benchmark.csv"]
        DR -.->|"Specifies"| STEPS["Implementation Steps"]
    end

    DRAFT -.->|"Humanize Plugin"| PLAN
```
Sources: [prompts/basic-flow.md:5-15](), [prompts/basic-flow.md:18-28](), [prompts/README.md:15-20]()

### Template-Driven Workflow

The templates define a transition from abstract objectives to concrete execution. This process is triggered by copying a template into an agent session and filling in the **Task Contract** [prompts/README.md:13-17]().

**Workflow Execution Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant A as Claude Code Agent
    participant W as Task Workspace
    
    U->>A: Load basic-flow.md + Task Contract
    A->>W: 1. Read Repo (ls -R, cat)
    A->>W: 2. Write docs/draft.md
    U->>A: 3. Convert draft to plan
    A->>W: 4. Implement Candidate
    A->>W: 5. Run Validation Command
    A->>W: 6. Record Evidence (candidates.jsonl)
```
Sources: [prompts/basic-flow.md:16-27](), [prompts/README.md:15-20]()

### Available Templates

Currently, the repository provides a core flow designed for general-purpose kernel engineering tasks.

| Template | Purpose | Key Features |
| :--- | :--- | :--- |
| `basic-flow.md` | Minimal prompt for the full implementation loop. | Task Contract, 9-step workflow, Draft requirements. |

Sources: [prompts/README.md:9-11]()

---

## Child Pages

### [basic-flow.md Template Reference](#3.1)
A detailed breakdown of the `basic-flow.md` starter prompt. This page covers the specific schema of the **Task Contract** (objective, requirements, targets, and commands) and the **Nine-Step Workflow** that the agent must follow to ensure valid candidate generation. It also details the requirements for `docs/draft.md`, including risk assessment and candidate ranking.
*   *See [basic-flow.md Template Reference](#3.1) for details.*

### [Using and Extending Prompt Templates](#3.2)
A practical guide for developers on how to apply these templates in a real-world session. It explains the process of filling placeholders, the rules for where task-specific prompts should live (outside this repo), and the contribution guidelines for adding new generic templates to the `prompts/` directory.
*   *See [Using and Extending Prompt Templates](#3.2) for details.*

---

# Page: basic-flow.md Template Reference

# basic-flow.md Template Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/basic-flow.md](prompts/basic-flow.md)

</details>



The `basic-flow.md` template serves as the primary steering prompt for Kernel Design Agents (KDA). It establishes a rigorous, task-agnostic framework that forces the agent to operate within a structured lifecycle of planning, implementation, and evidence-based validation. This document provides a technical reference for the template's components and the workflow it enforces.

## 1. Task Contract Placeholder Fields

The Task Contract is the governing specification for an agent session. It defines the boundaries of the "Correctness Envelope" and the metrics for success.

| Field | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| **Task Name** | Unique identifier for the session. | Used for logging and workspace organization. |
| **Objective** | The high-level goal. | Defines the intent behind the code changes. |
| **Correctness Requirements** | Invariants and tolerances. | Used to determine if a candidate passes validation. |
| **Performance Target** | Measurable metrics (e.g., latency, throughput). | The primary optimization objective for the agent. |
| **Allowed Approaches** | Constraints on libraries/APIs. | Prevents the agent from using forbidden dependencies. |
| **Validation Command** | Script/Command for correctness. | Must return exit code 0 for a candidate to be considered. |
| **Evaluation Command** | Script/Command for metrics. | Used to collect data for `benchmark.csv`. |
| **Promotion Criteria** | Decision logic for acceptance. | Usually requires validation pass + metric improvement. |

**Sources:**
- [prompts/basic-flow.md:5-14]()

## 2. The Nine-Step Workflow

The template enforces a sequential nine-step process designed to minimize hallucinations and ensure that every code change is backed by empirical evidence.

### Workflow Execution Logic
The following diagram illustrates the transition from the "Natural Language Space" (the prompt and draft) to the "Code Entity Space" (the implementation and validation commands).

**Diagram: Agent Workflow Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TC["Task Contract (prompts/basic-flow.md)"] --> DRAFT["docs/draft.md"]
        DRAFT --> PLAN["docs/plan.md"]
    end

    subgraph "Code Entity Space"
        PLAN -->|Step 6: Implement| SRC["Source Code (e.g., kernel.cu)"]
        SRC -->|Step 7: Validate| VAL["Validation Command (e.g., make test)"]
        VAL -->|Step 8: Record| EV["Evidence (benchmark.csv / candidates.jsonl)"]
        EV -->|Step 9: Promote| FINAL["Final Implementation"]
    end

    subgraph "External Skills"
        Step3["Step 3: Research"] -.-> KW["KernelWiki Skill"]
        Step7["Step 7: Profile"] -.-> NCU["ncu-report-skill"]
    end
```

### Step Breakdown
1.  **Workspace Inspection**: Agent reads repo structure and existing docs [prompts/basic-flow.md:18-18]().
2.  **Baseline Identification**: Determining the starting point for metrics and validation [prompts/basic-flow.md:19-19]().
3.  **Targeted Research**: Querying external skills like `KernelWiki` for domain knowledge [prompts/basic-flow.md:20-20]().
4.  **Drafting**: Creating `docs/draft.md` to outline the strategy [prompts/basic-flow.md:21-21]().
5.  **Plan Conversion**: Transforming the draft into an executable `docs/plan.md` using the `Humanize` plugin or manual refinement [prompts/basic-flow.md:22-22]().
6.  **Candidate Implementation**: Iterative coding of specific directions [prompts/basic-flow.md:23-23]().
7.  **Validation**: Running the `Validation command` defined in the Task Contract [prompts/basic-flow.md:24-24]().
8.  **Evidence Recording**: Updating `benchmark.csv` and `candidates.jsonl` with results [prompts/basic-flow.md:25-25]().
9.  **Scoping**: Finalizing the change to ensure it meets the contract without side effects [prompts/basic-flow.md:26-26]().

**Sources:**
- [prompts/basic-flow.md:16-26]()

## 3. Plan Draft Requirements (`docs/draft.md`)

Before any code is modified, the agent must populate `docs/draft.md`. This file serves as the technical blueprint and risk assessment for the task.

### Mandatory Sections
The template requires the following content in the draft:

*   **Baseline & Validation**: Definition of the current state and the specific command that proves the baseline is functional [prompts/basic-flow.md:32-32]().
*   **Risks and Unknowns**: Identification of potential technical hurdles or side effects [prompts/basic-flow.md:33-33]().
*   **Ranked Directions**: A prioritized list of implementation strategies (Candidates) ranked by ROI (Return on Investment) and risk [prompts/basic-flow.md:34-34]().
*   **First Steps**: The immediate actions the agent will take to begin implementation [prompts/basic-flow.md:35-35]().
*   **Command Specification**: The exact strings for validation and evaluation commands [prompts/basic-flow.md:36-36]().
*   **Promotion Evidence**: The specific delta in metrics or logs required to move a candidate to "Promoted" status [prompts/basic-flow.md:37-37]().

### Implementation Constraint
The template contains a hard constraint: **"Do not start implementation until the draft exists."** [prompts/basic-flow.md:39-39](). This prevents the agent from skipping the planning phase and moving directly to code generation, which often leads to unrecoverable errors in complex kernel design tasks.

**Sources:**
- [prompts/basic-flow.md:28-40]()

## 4. Entity Mapping: Prompt to Workspace

This diagram maps the conceptual requirements of the `basic-flow.md` template to the actual file entities created in a task workspace.

**Diagram: Template-to-File Mapping**
```mermaid
classDiagram
    class BasicFlowTemplate {
        +TaskContract
        +WorkflowSteps
        +DraftRequirements
    }
    class WorkspaceFiles {
        +docs_draft_md
        +docs_plan_md
        +benchmark_csv
        +candidates_jsonl
    }
    BasicFlowTemplate --|> WorkspaceFiles : "Governs creation of"
    
    note for WorkspaceFiles "docs/draft.md: Stores Step 4 output\ndocs/plan.md: Stores Step 5 executable steps\nbenchmark.csv: Stores Step 8 metrics\ncandidates.jsonl: Stores Step 8 lineage"
```

**Sources:**
- [prompts/basic-flow.md:21-25]()
- [prompts/basic-flow.md:30-37]()

---

# Page: Using and Extending Prompt Templates

# Using and Extending Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [prompts/README.md](prompts/README.md)

</details>



This page provides a practical guide on utilizing the task-agnostic prompt templates within the Kernel Design Agents (KDA) ecosystem. It covers the workflow for initializing an agent session, the boundary between generic templates and task-specific instructions, and the process for contributing new reusable templates to the repository.

## Template Initialization Workflow

The KDA workflow relies on a strict separation between the **generic repository** (this repo) and the **implementation workspace** (the downstream task directory). Templates from `prompts/` are used to bootstrap the agent's behavior within that workspace.

### Data Flow: From Template to Executable Plan

The following diagram illustrates how a generic template is transformed into a task-specific execution plan within a workspace.

**Figure 1: Prompt Transformation Pipeline**
```mermaid
graph TD
    subgraph "Kernel Design Agents Repo"
        A["prompts/basic-flow.md"] -- "Copy Content" --> B["Agent Session Context"]
    end

    subgraph "Implementation Workspace"
        C["Task Metadata (Objective, Constraints, Validation)"] -- "Fill Placeholders" --> B
        B -- "Step 5: Write" --> D["docs/draft.md"]
        D -- "Step 6: Humanize / Convert" --> E["docs/plan.md"]
        E -- "Execution" --> F["Implementation Loop"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [CLAUDE.md:15-26](), [prompts/README.md:13-20]()

### Execution Steps

1.  **Enter Workspace**: Navigate to the directory containing the code or kernel to be optimized [CLAUDE.md:17]().
2.  **Load Template**: Copy the content of a template (e.g., `prompts/basic-flow.md`) into the Claude Code agent session [prompts/README.md:16]().
3.  **Fill Placeholders**: Replace the generic fields in the prompt with task-specific data, including the Objective, Constraints, Validation Command, and Promotion Criteria [prompts/README.md:17]().
4.  **Generate Draft**: Instruct the agent to analyze the local code and write the initial strategy to `docs/draft.md` [CLAUDE.md:21]().
5.  **Finalize Plan**: Convert the draft into an executable `docs/plan.md` using the `humanize` plugin or manual refinement [CLAUDE.md:22](), [CLAUDE.md:31]().

## Task-Specific vs. Generic Prompts

A core design principle of this repository is that it must remain **task-agnostic** [CLAUDE.md:3](). 

| Feature | Generic Repository (`prompts/`) | Implementation Workspace (Downstream) |
| :--- | :--- | :--- |
| **Content** | Reusable workflow mechanics, iteration loops, and evidence-gathering structures. | Specific kernel objectives, dataset paths, acceptance thresholds, and private evaluators. |
| **Files** | `basic-flow.md` | `docs/draft.md`, `docs/plan.md`, `benchmark.csv` |
| **Governance** | Managed via PRs to this repo; must be general-purpose. | Managed within the task-specific project; contains "private" logic. |

**Sources:** [CLAUDE.md:8-11](), [prompts/README.md:22]()

## Extending the Template Library

When a new reusable pattern is identified (e.g., a specific flow for multi-GPU scaling or a template focused on memory-bound kernel optimization), it should be added to the `prompts/` directory.

### Guidelines for New Templates

1.  **Language**: All documentation and prompt text must be in English [CLAUDE.md:7]().
2.  **Anonymization**: Remove all references to specific benchmarks, private hardware clusters, or proprietary datasets [CLAUDE.md:8-9]().
3.  **Placeholders**: Use clear markers for users to fill in their task-specific details.
4.  **Update Registry**: Add the new template to the table in `prompts/README.md` [prompts/README.md:9-11]().

### Template Structure Example
New templates should follow the structure established in the existing library:

**Figure 2: Template Entity Relationship**
```mermaid
classDiagram
    class "prompts/basic-flow.md" {
        +TaskObjective: Placeholder
        +Constraints: Placeholder
        +ValidationCommand: Placeholder
        +PromotionCriteria: Placeholder
        +WorkflowSteps: 9-Step Loop
    }
    class "AgentBehavior" {
        +ReadLocalCode()
        +WriteDraft(path)
        +ValidateCandidate()
        +RecordEvidence()
    }
    "prompts/basic-flow.md" ..> "AgentBehavior" : Defines
```
**Sources:** [CLAUDE.md:18-24](), [prompts/README.md:5]()

## Usage with Optional Skills

Prompt templates are designed to interact with external skills linked into the agent's environment. When using a template, the agent should be directed to use these skills only when relevant to the task [CLAUDE.md:29]().

*   **`humanize`**: Used during the transition from `docs/draft.md` to `docs/plan.md` [CLAUDE.md:31]().
*   **Domain Knowledge**: Referenced during the initial research phase of the `basic-flow` [CLAUDE.md:32]().
*   **Profiling Skills**: Invoked during the validation and evidence-recording steps of the implementation loop [CLAUDE.md:33]().

**Sources:** [CLAUDE.md:27-34]()

---

# Page: Skills and External Integrations

# Skills and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



The Kernel Design Agents (KDA) framework extends the capabilities of the Claude Code environment through a modular **Skills** architecture. These skills allow the agent to interact with specialized external tools—such as hardware profilers and domain-specific knowledge bases—that are essential for optimizing high-performance CUDA kernels.

By linking these skills into the agent's environment, the agent gains the ability to execute complex terminal commands, parse hardware-specific report formats, and query curated optimization strategies without manual human intervention.

### The Skills Framework

KDA utilizes the Claude Code skill system, which allows the agent to discover and use tools located in the `~/.claude/skills` directory. The repository bundles these capabilities as Git submodules to ensure version consistency across different research environments.

#### Interaction Model
The agent transitions from "Natural Language Space" (interpreting the Task Contract) to "Code Entity Space" (executing tools) by invoking specific skill commands.

| Component | Role | Code Entity / Path |
| :--- | :--- | :--- |
| **NCU Profiling** | Collects hardware metrics from GPU kernels. | `skills/ncu-report-skill` |
| **KernelWiki** | Provides a RAG-capable domain knowledge base. | `skills/KernelWiki` |
| **Humanize** | Converts natural language drafts to executable plans. | `PolyArch/humanize` |

**Sources:**
- [.gitmodules:1-6]()
- [README.md:23-32]()

---

### External Integrations Overview

#### 4.1 ncu-report-skill: NCU Profiling Integration
The `ncu-report-skill` is a critical integration that allows the agent to interface with **NVIDIA Nsight Compute (NCU)**. Performance-sensitive kernel development requires more than just execution time; it requires deep visibility into memory throughput, compute utilization, and occupancy. This skill enables the agent to:
1. Trigger NCU profiling runs on specific kernel implementations.
2. Parse the resulting `.ncu-rep` files into a human-readable (and agent-readable) format.
3. Use the profiling evidence to make data-driven decisions during the **Promotion** phase of the workflow.

For details, see [ncu-report-skill: NCU Profiling Integration](#4.1).

**Sources:**
- [.gitmodules:4-6]()
- [README.md:25-25]()

#### 4.2 KernelWiki: Domain Knowledge Skill
`KernelWiki` serves as the agent's specialized library for GPU optimization. While general-purpose LLMs have broad coding knowledge, they often lack the specific, high-frequency updates or niche optimization tricks required for SOTA (State-of-the-Art) kernel performance. This skill provides:
- Curated documentation on CUDA optimization patterns.
- Hardware-specific constraints and architectural details.
- A searchable reference that the agent queries during the **Research and Drafting** phase.

For details, see [KernelWiki: Domain Knowledge Skill](#4.2).

**Sources:**
- [.gitmodules:1-3]()
- [README.md:26-26]()

#### 4.3 Humanize Plugin
Unlike the submodules which provide domain-specific data, the `humanize` plugin (developed by PolyArch) is a workflow-enhancement tool. It bridges the gap between the agent's initial brainstorming and execution.
- **Input:** `docs/draft.md` (A high-level natural language description of the proposed optimization).
- **Output:** `docs/plan.md` (An executable, structured plan that the agent can follow step-by-step).
- **Installation:** This is installed via the Claude Code `/plugin` marketplace rather than a Git link.

For details, see [Humanize Plugin](#4.3).

**Sources:**
- [README.md:34-39]()
- [README.md:47-48]()

---

### System Architecture: From Prompt to Skill

The following diagram illustrates how the agent moves from the instructions provided in `prompts/basic-flow.md` to utilizing external skills in the implementation workspace.

**Workflow Integration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["prompts/basic-flow.md"] --> B["Task Contract"]
        B --> C["docs/draft.md"]
    end

    subgraph "Claude Code Environment"
        D["Skill Discovery (~/.claude/skills)"]
        E["/plugin marketplace"]
    end

    subgraph "Code Entity Space (External Tools)"
        C -->|"/plugin: humanize"| F["docs/plan.md"]
        F -->|"/skill: ncu-report-skill"| G["profile/*.ncu-rep"]
        F -->|"/skill: KernelWiki"| H["Optimization Reference"]
    end

    G --> I["candidates.jsonl"]
    H --> C
```

**Sources:**
- [README.md:23-39]()
- [README.md:46-50]()
- [README.md:58-68]()

### Integration Setup
To enable these capabilities, the submodules must be initialized and symlinked into the standard Claude Code configuration path.

```bash
# Initialize submodules
git submodule update --init --recursive

# Link skills to Claude Code environment
mkdir -p ~/.claude/skills
ln -s "$(pwd)/skills/ncu-report-skill" ~/.claude/skills/ncu-report-skill
ln -s "$(pwd)/skills/KernelWiki" ~/.claude/skills/KernelWiki
```

**Sources:**
- [README.md:19-26]()

---

# Page: ncu-report-skill: NCU Profiling Integration

# ncu-report-skill: NCU Profiling Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)

</details>



The `ncu-report-skill` is a specialized integration for NVIDIA Nsight Compute (NCU) that enables the Kernel Design Agent (KDA) to perform deep performance analysis of GPU kernels. It allows the agent to move beyond simple wall-clock timing by extracting hardware-level metrics—such as memory throughput, compute utilization, and occupancy—directly from `.ncu-rep` files.

## Overview of NVIDIA Nsight Compute (NCU)

NVIDIA Nsight Compute is an interactive kernel profiler for CUDA applications. It provides detailed performance metrics and API debugging via a command-line interface (`ncu`) or a GUI. In the KDA workflow, NCU is used to generate report files (`.ncu-rep`) that contain the ground-truth evidence required for informed optimization decisions.

### Key Metrics Tracked
The skill focuses on extracting and interpreting the following data points:
*   **SOL (Speed of Light):** Percentage of theoretical maximum utilization for Compute and Memory.
*   **Occupancy:** The ratio of active warps per multiprocessor to the maximum number of possible active warps.
*   **Memory Throughput:** Detailed breakdown of L1/L2 cache hits and DRAM bandwidth.

**Sources:** [.gitmodules:4-6](), [.gitignore:4-7]()

---

## Skill Integration and Setup

The `ncu-report-skill` is maintained as an external submodule within the KDA repository. To be accessible by the agent, it must be linked into the Claude Code environment's local skill directory.

### Linking to Claude Code
The agent uses the skill by executing a symlink between the submodule path and the `~/.claude/skills` directory. This allows the `ncu_report` command to become a native tool within the agent's execution environment.

### Workspace Data Hygiene
To prevent large binary profiling artifacts from polluting the repository, the KDA environment enforces strict `.gitignore` rules for NCU-related files.

| File Pattern | Description |
| :--- | :--- |
| `profile/` | Directory for storing exported CSV/JSON summaries. |
| `*.ncu-rep` | Binary report files generated by the `ncu` CLI. |
| `*.nsys-rep` | System-wide trace files from Nsight Systems. |
| `*.sqlite` | Database exports of profiling sessions. |

**Sources:** [.gitmodules:4-6](), [.gitignore:4-7]()

---

## Technical Data Flow

The profiling workflow bridges the gap between raw hardware execution and the agent's natural language reasoning.

### Profiling Pipeline Diagram

"Profiling Data Flow: From GPU to Agent Reasoning"
```mermaid
graph TD
    subgraph "Hardware Space"
        A["GPU Kernel Execution"] --> B["ncu CLI Tool"]
    end

    subgraph "File System (Code Entity Space)"
        B --> C["*.ncu-rep (Binary Report)"]
        C --> D["ncu_report skill"]
        D --> E["profile/ (Summary Files)"]
    end

    subgraph "Agent Reasoning Space"
        E --> F["Candidate Evaluation"]
        F --> G["Promotion Decision"]
    end

    style C stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```

**Sources:** [.gitignore:4-7](), [.gitmodules:4-6]()

---

## Role in Promotion Decisions

In the KDA "Implementation Loop," profiling data serves as the objective evidence required to move a candidate from the "Validated" state to the "Promoted" state.

### The Evidence Recording Process
1.  **Measurement:** The agent runs the kernel under `ncu` to produce a `.ncu-rep` file.
2.  **Extraction:** The agent calls the `ncu-report-skill` to parse the binary file into a human-readable format (often stored in the `profile/` directory).
3.  **Analysis:** The agent compares the "Speed of Light" (SOL) metrics against the baseline recorded in `benchmark.csv`.
4.  **Promotion:** If the metrics show a genuine improvement in bottleneck utilization or a reduction in latency without regressing correctness, the candidate is promoted.

### Mapping Code Entities to Workflow

"Mapping Profiling Entities to KDA Workflow"
```mermaid
classDiagram
    class "ncu-report-skill" {
        +parse_report(file_path)
        +get_metrics(kernel_name)
    }
    class "Workspace" {
        +profile/
        +benchmark.csv
        +candidates.jsonl
    }
    class "Agent_Action" {
        +collect_evidence()
        +compare_to_baseline()
    }

    "ncu-report-skill" --|> "Workspace" : writes to profile/
    "Agent_Action" ..> "ncu-report-skill" : invokes
    "Agent_Action" ..> "Workspace" : updates benchmark.csv
```

**Sources:** [.gitignore:1-7](), [.gitmodules:4-6]()

---

# Page: KernelWiki: Domain Knowledge Skill

# KernelWiki: Domain Knowledge Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



KernelWiki is a specialized domain knowledge skill integrated into the Kernel Design Agents (KDA) framework. It functions as a structured reference library for GPU kernel optimization techniques, hardware architecture specifications, and CUDA programming patterns. By providing high-fidelity information on GPU internals, it allows the agent to move beyond general coding knowledge to specific hardware-aware optimizations.

## Purpose and Role

The primary role of KernelWiki is to support the **Research and Planning** phase of the agent workflow. When an agent identifies a performance bottleneck (e.g., through NCU profiling), it queries KernelWiki to find relevant optimization strategies.

Key functions include:
*   **Optimization Strategy Retrieval**: Providing documented patterns for memory coalescing, bank conflict avoidance, and register pressure management.
*   **Hardware Specifications**: Offering technical details on different NVIDIA GPU architectures (e.g., Ampere, Hopper) that influence tile sizes and occupancy.
*   **Best Practices**: Serving as a source of truth for standard CUDA idioms and performance pitfalls.

**Sources:**
* [.gitmodules:1-3]()

## Integration Architecture

KernelWiki is integrated as a git submodule within the `skills/` directory of the KDA repository. This modular approach allows the knowledge base to be updated independently of the core agent logic.

### Skill Linking and Data Flow

The skill is linked into the agent's execution environment (Claude Code), making its contents searchable and readable by the LLM during the "Inspection and Planning" steps of the minimal loop.

Title: KernelWiki Skill Integration Flow
```mermaid
graph TD
    subgraph "KDA Repository"
        KW_SUB["skills/KernelWiki (Submodule)"]
    end

    subgraph "Claude Code Environment"
        AGENT["Kernel Design Agent"]
        SKILLS["~/.claude/skills/"]
    end

    subgraph "Workflow Phases"
        PLAN["docs/plan.md Generation"]
        DRAFT["docs/draft.md Research"]
    end

    KW_SUB -- "Linked/Symlinked" --> SKILLS
    AGENT -- "Reads Knowledge" --> SKILLS
    SKILLS -- "Provides Context" --> DRAFT
    DRAFT -- "Informs Optimization" --> PLAN
```

**Sources:**
* [.gitmodules:1-3]()
* [CLAUDE.md:15-25 (implied skill linking mechanism)]()

## Implementation Details

The KernelWiki skill is registered in the `.gitmodules` file, pointing to the external repository `https://github.com/DongyunZou/KernelWiki.git`.

| Component | Path | Description |
| :--- | :--- | :--- |
| **Submodule Definition** | `.gitmodules` | Defines the remote URL and local path for the skill. |
| **Local Storage** | `skills/KernelWiki` | The directory where the wiki content (markdown/docs) resides. |
| **Skill Interface** | `skills/KernelWiki/` | Contains the logic or documentation structure that the agent parses. |

### Accessing the Skill

During a session, the agent accesses the wiki using standard filesystem tools or specialized skill wrappers. When the agent encounters a specific error or performance metric (like low "Memory Throughput"), it is prompted to search `skills/KernelWiki` for relevant documentation.

Title: Knowledge Retrieval in Agent Loop
```mermaid
sequenceDiagram
    participant Agent as "Agent (Claude Code)"
    participant Workspace as "Task Workspace"
    participant Wiki as "skills/KernelWiki"

    Note over Agent, Workspace: Step 1: Workspace Inspection
    Agent->>Workspace: Read benchmark.csv / NCU Report
    Note over Agent: Identify Bottleneck (e.g., Shared Memory Bank Conflict)
    
    Note over Agent, Wiki: Step 2: Knowledge Retrieval
    Agent->>Wiki: Search for 'Bank Conflict'
    Wiki-->>Agent: Return Optimization Patterns (Padding, etc.)
    
    Note over Agent, Workspace: Step 3: Plan Creation
    Agent->>Workspace: Write docs/draft.md with Wiki-informed strategy
```

**Sources:**
* [.gitmodules:1-3]()
* [prompts/basic-flow.md:45-60 (Workflow Step 1 & 2)]()

## Relationship to Task Workflow

KernelWiki is specifically invoked during the transition from **Step 1 (Workspace Inspection)** to **Step 2 (Draft Creation)** of the KDA Minimal Loop.

1.  **Context Gathering**: The agent uses `ncu-report-skill` to identify *what* is slow.
2.  **Domain Mapping**: The agent uses `KernelWiki` to understand *why* it is slow and *how* to fix it.
3.  **Synthesis**: The information is synthesized into `docs/draft.md`, which later becomes the executable `docs/plan.md`.

**Sources:**
* [.gitmodules:1-7]()
* [prompts/basic-flow.md:80-110 (Plan Draft Requirements)]()

---

# Page: Humanize Plugin

# Humanize Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



The `humanize` plugin is an optional external tool integrated into the Claude Code environment to streamline the transition from high-level research to executable implementation [CLAUDE.md:31-31](). In the Kernel Design Agents (KDA) workflow, it serves as the primary mechanism for converting a descriptive `docs/draft.md` into a structured, executable `docs/plan.md` [README.md:48-48]().

## Purpose and Scope

Within the KDA lifecycle, the agent first conducts research and records its findings and proposed directions in a "draft" format [README.md:47-47](). While `docs/draft.md` is human-readable and contains the rationale for specific CUDA optimization strategies, it often lacks the rigid structure required for the agent to track incremental progress during the implementation phase.

The Humanize plugin automates the "human-to-agent" handoff by:
1.  Parsing the natural language strategies in the draft.
2.  Structuring them into a checklist-style executable plan.
3.  Ensuring the resulting `docs/plan.md` adheres to the task contract constraints defined at the start of the session [README.md:44-44]().

### Data Flow: Draft to Plan

The following diagram illustrates how the Humanize plugin bridges the gap between the research-oriented "Natural Language Space" and the execution-oriented "Code Entity Space."

**Diagram: Plan Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        D["docs/draft.md"]
        R["Optimization Research"]
        K["KernelWiki Insights"]
    end

    subgraph "Humanize Plugin Logic"
        P["/plugin: PolyArch/humanize"]
        T["Transformation Engine"]
    end

    subgraph "Code Entity Space"
        PL["docs/plan.md"]
        C["Candidate Implementation"]
        V["Validation Command"]
    end

    R --> D
    K --> D
    D --> P
    P --> T
    T --> PL
    PL --> C
    C --> V
```
Sources: [README.md:47-48](), [CLAUDE.md:31-33]()

## Installation

The plugin is installed directly through the Claude Code command-line interface via the marketplace [README.md:34-39]().

1.  **Add to Marketplace**:
    ```bash
    /plugin marketplace add PolyArch/humanize
    ```
2.  **Install Plugin**:
    ```bash
    /plugin install humanize@PolyArch
    ```

Once installed, the plugin becomes available as a tool that the agent can invoke during the implementation loop [CLAUDE.md:31-31]().

## Role in the KDA Workflow

The plugin is specifically utilized in **Step 6** of the Minimal Flow [README.md:48-48]().

### Conversion Process
When the agent has completed the initial research phase (Steps 1-5), it has a populated `docs/draft.md` containing:
*   Baseline performance analysis.
*   Identified risks.
*   Ranked candidate directions (e.g., "Shared Memory Tiling", "Vectorized Loads").

The Humanize plugin processes this file to generate `docs/plan.md`. This executable plan typically includes:
*   **Step-by-step implementation tasks**: Atomic units of work that can be validated independently.
*   **Validation checkpoints**: Specific points where the agent must run the `validation command` defined in the Task Contract [README.md:44-44]().
*   **Success criteria**: Quantitative or qualitative markers derived from the draft's promotion criteria.

### Manual vs. Plugin Conversion
While the conversion can be done manually by the agent, the Humanize plugin is preferred for:
*   **Consistency**: Ensuring the plan format remains uniform across different tasks.
*   **Objectivity**: Reducing the likelihood of the agent skipping difficult validation steps that were identified in the draft phase.
*   **Speed**: Rapidly generating the boilerplate structure for complex multi-candidate implementation paths.

## Technical Implementation Mapping

The plugin operates as an intermediary between the agent's internal reasoning and the filesystem of the implementation workspace.

**Diagram: System Entity Mapping**
```mermaid
graph LR
    subgraph "Claude Code Environment"
        A["Agent Core"]
        HP["PolyArch/humanize Plugin"]
    end

    subgraph "Workspace Filesystem"
        Draft["docs/draft.md"]
        Plan["docs/plan.md"]
    end

    subgraph "Execution Layer"
        Val["Validation Command"]
        Prom["Promotion Rule"]
    end

    A -- "Invokes" --> HP
    HP -- "Reads" --> Draft
    HP -- "Writes" --> Plan
    Plan -- "References" --> Val
    Plan -- "Enforces" --> Prom
```
Sources: [README.md:43-50](), [CLAUDE.md:17-24]()

## Usage Guidelines

*   **When to use**: Use the plugin immediately after the agent has finalized the research draft but before any code changes are made to the kernel source [README.md:47-49]().
*   **Input Requirements**: The plugin expects a well-formatted `docs/draft.md`. If the draft is vague, the resulting plan will also lack the necessary detail for successful implementation.
*   **Downstream Impact**: The output of this plugin (`docs/plan.md`) serves as the "source of truth" for the remainder of the agent session. Every candidate recorded in `candidates.jsonl` should correspond to a phase or task defined in the humanized plan [README.md:67-70]().

Sources:
* [CLAUDE.md:31-31]()
* [README.md:34-39]()
* [README.md:47-48]()
* [README.md:67-70]()

---

# Page: Implementation Workspace

# Implementation Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/agent-flow.md](docs/agent-flow.md)

</details>



The Implementation Workspace is the environment where the actual agent-driven engineering occurs. To maintain the integrity of the core **Kernel Design Agents (KDA)** repository, all task-specific code, experimental data, and performance artifacts must reside in a separate directory structure [README.md:54-57](). This separation ensures that the KDA repository remains a task-agnostic library of workflows and prompts [docs/agent-flow.md:5-7]().

### Workspace Architecture

The workspace is designed to facilitate an evidence-based implementation loop. It acts as a persistent record of the agent's exploration, validation, and promotion decisions [docs/agent-flow.md:3-4](). 

The following diagram illustrates how the conceptual "Natural Language Space" (plans and drafts) bridges into the "Code Entity Space" (artifacts and metrics) within the implementation workspace.

**Workspace Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        Draft["docs/draft.md"]
        Plan["docs/plan.md"]
    end

    subgraph "Code Entity Space (Artifacts & Evidence)"
        Cands["candidates.jsonl"]
        Bench["benchmark.csv"]
        Prof["profile/ (*.ncu-rep)"]
        Runs["runs/ / outputs/"]
    end

    Draft -- "humanize / manual conversion" --> Plan
    Plan -- "implementation execution" --> Runs
    Runs -- "validation/evaluation" --> Bench
    Runs -- "profiling" --> Prof
    Prof -- "evidence recording" --> Cands
    Bench -- "metric tracking" --> Cands
```
Sources: [README.md:58-68](), [docs/agent-flow.md:15-20](), [docs/agent-flow.md:37-44]()

### Core Components

The workspace is organized into specific directories and files that track the lifecycle of a kernel implementation:

*   **Documentation (`docs/`)**: Contains the initial `draft.md` and the final executable `plan.md`. These files represent the agent's research and the structured steps it intends to follow [README.md:60-62]().
*   **Execution Logs (`runs/`, `outputs/`)**: Storage for generated artifacts, temporary build files, and execution logs from validation or evaluation commands [README.md:63-64]().
*   **Performance Data (`profile/`)**: A dedicated directory for profiler outputs, such as NVIDIA Nsight Compute (`.ncu-rep`) or Nsight Systems (`.nsys-rep`) reports [README.md:65](), [.gitignore:4-6]().
*   **Tracking Files**: 
    *   `benchmark.csv`: Tabular data for measurable performance results [docs/agent-flow.md:41]().
    *   `candidates.jsonl`: A lineage log tracking candidate names, their parent versions, and their promotion status [docs/agent-flow.md:42]().

For a detailed breakdown of each file and directory, see [Workspace Directory Layout](#5.1).

### Isolation and Data Hygiene

A fundamental principle of KDA is **Workspace Isolation**. The core repository provides the tools (prompts and skills), while the workspace holds the state. This prevents task-specific data, such as large profiling reports or binary outputs, from polluting the KDA source tree [docs/agent-flow.md:7-8]().

The workspace relies on a strict `.gitignore` policy to ensure that only essential implementation code and tracking logs are preserved, while transient data like `__pycache__`, `.ncu-rep` binaries, and build artifacts are excluded from version control [.gitignore:1-14]().

**Data Flow and Isolation**
```mermaid
graph LR
    subgraph "KDA Core Repo"
        Prompts["prompts/basic-flow.md"]
        Skills["skills/ncu-report-skill"]
    end

    subgraph "Task Workspace (Isolated)"
        direction TB
        Code["Source Code (.cu, .py)"]
        Data["data/ (Ignored)"]
        Results["candidates.jsonl"]
        NCU["*.ncu-rep (Ignored)"]
    end

    Prompts -.->| "Loaded by Agent" | Code
    Skills -.->| "Analyzes" | NCU
    Code -->| "Generates" | NCU
    NCU -->| "Summarized in" | Results
```
Sources: [.gitignore:1-7](), [README.md:23-26](), [docs/agent-flow.md:35-46]()

For details on the rules governing data management and gitignore policies, see [Workspace Isolation and Data Hygiene](#5.2).

---
**Sources:**
- [README.md:23-26]()
- [README.md:54-68]()
- [docs/agent-flow.md:3-8]()
- [docs/agent-flow.md:15-20]()
- [docs/agent-flow.md:35-46]()
- [.gitignore:1-14]()

---

# Page: Workspace Directory Layout

# Workspace Directory Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-flow.md](docs/agent-flow.md)

</details>



Kernel Design Agents (KDA) enforces a strict separation between the reusable workflow logic (stored in the KDA repository) and the task-specific implementation artifacts. This page details the structure of the **Implementation Workspace**, which serves as the environment where the agent performs research, coding, and evaluation.

## Purpose and Scope

The implementation workspace is designed to be a self-documenting environment. It captures the entire lifecycle of a kernel design task—from the initial brainstorming in `docs/draft.md` to the final performance evidence in `benchmark.csv`. This layout ensures that agent-led experiments are reproducible and that every promotion decision is backed by recorded evidence [README.md:69-71]().

## Directory Structure Overview

A standard KDA implementation workspace follows this layout:

```text
task-workspace/
  docs/
    draft.md        # Initial brainstorming and strategy
    plan.md         # Executable, step-by-step checklist
  runs/             # Log files and temporary execution artifacts
  outputs/          # Generated binaries or data outputs
  profile/          # NCU/NSYS profiling reports and summaries
  benchmark.csv     # Tabular performance metrics
  candidates.jsonl  # Lineage and status of implementation attempts
```
Sources: [README.md:58-68](), [docs/agent-flow.md:37-44]()

---

## The `docs/` Directory: Planning and Strategy

The `docs/` directory is the "brain" of the workspace. It facilitates the transition from natural language requirements to a structured execution plan.

### `docs/draft.md`
*   **Purpose**: The first artifact created by the agent after inspecting the workspace.
*   **Content**: High-level strategy, ranked candidate directions, potential risks, and a baseline assessment [README.md:47]().
*   **Lifecycle**: Created in Step 3 of the Minimal Loop. It serves as the "rough draft" before the plan is formalized [docs/agent-flow.md:15]().

### `docs/plan.md`
*   **Purpose**: A formalized, executable version of the draft.
*   **Content**: A checklist of specific implementation steps, validation commands, and promotion criteria [docs/agent-flow.md:40]().
*   **Lifecycle**: Converted from `draft.md` either manually or via the `humanize` plugin [README.md:48](). The agent checks off items in this file as it progresses through the loop.

Sources: [README.md:47-48](), [docs/agent-flow.md:15-16](), [docs/agent-flow.md:39-40]()

---

## Evidence and Tracking Files

These files provide the "ground truth" for the agent's progress and the technical justification for promoting or rejecting candidates.

### `benchmark.csv`
*   **Purpose**: A tabular record of measurable results (e.g., latency, throughput, memory bandwidth) [docs/agent-flow.md:41]().
*   **Lifecycle**: Updated every time the agent runs the evaluation command defined in the Task Contract [docs/agent-flow.md:19-20]().

### `candidates.jsonl`
*   **Purpose**: Tracks the lineage of different implementation attempts.
*   **Data Fields**: Typically includes candidate names, parent links (to show which version a candidate was derived from), and status (e.g., `promoted`, `rejected`, `revised`) [docs/agent-flow.md:42]().
*   **Role in Promotion**: Ensures that rejections are recorded with reasons rather than being silently discarded [docs/agent-flow.md:50]().

### `profile/`
*   **Purpose**: Storage for profiler output, such as NVIDIA Nsight Compute (`.ncu-rep`) or Nsight Systems (`.nsys-rep`) files [docs/agent-flow.md:43]().
*   **Data Flow**: The `ncu-report-skill` interacts with this directory to provide the agent with deep-dive analysis of kernel bottlenecks [README.md:25]().

Sources: [docs/agent-flow.md:19-20](), [docs/agent-flow.md:41-43](), [docs/agent-flow.md:50]()

---

## Artifact and Log Directories

### `runs/` and `outputs/`
*   **Purpose**: These directories house the "physical" side effects of the agent's work. `runs/` typically contains stdout/stderr logs from validation runs, while `outputs/` contains generated binaries, compiled kernels, or numerical output data [docs/agent-flow.md:44]().

Sources: [docs/agent-flow.md:44]()

---

## Data Flow: From Draft to Promotion

The following diagram illustrates how information flows through the workspace entities during a standard implementation loop.

**Workspace Information Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Contract["Task Contract"]
        Draft["docs/draft.md"]
    end

    subgraph "Code & Execution Space"
        Plan["docs/plan.md"]
        Impl["Kernel Source Code"]
        Validate["Validation Command"]
        Eval["Evaluation Command"]
    end

    subgraph "Evidence Space"
        Bench["benchmark.csv"]
        Cand["candidates.jsonl"]
        Prof["profile/ (NCU Reports)"]
    end

    Contract -->|"Step 3: Draft"| Draft
    Draft -->|"Step 4: Humanize"| Plan
    Plan -->|"Step 5: Implement"| Impl
    Impl -->|"Step 6: Verify"| Validate
    Validate -->|"Step 7: Measure"| Eval
    Eval -->|"Step 8: Record"| Bench
    Eval -->|"Step 8: Record"| Cand
    Eval -->|"Step 8: Record"| Prof
    Cand -->|"Step 9: Promotion Rule"| Contract
```
Sources: [README.md:41-50](), [docs/agent-flow.md:11-21](), [docs/agent-flow.md:35-50]()

---

## Entity Relationship: Workspace vs. Agent Skills

This diagram shows how the agent's external skills (linked from the KDA repo) interact with the specific files in the task workspace.

**Skill-Workspace Interaction**
```mermaid
graph LR
    subgraph "KDA Repository (Skills)"
        NCU["ncu-report-skill"]
        Wiki["KernelWiki"]
        Human["Humanize Plugin"]
    end

    subgraph "Task Workspace"
        D["docs/draft.md"]
        P["docs/plan.md"]
        PROF_DIR["profile/"]
        CAND["candidates.jsonl"]
    end

    Human -->|"Converts"| D
    D --> P
    NCU -->|"Reads/Writes"| PROF_DIR
    Wiki -->|"Informs"| D
    P -->|"Tracks Progress"| CAND
```
Sources: [README.md:23-39](), [README.md:58-68](), [docs/agent-flow.md:37-44]()

---

# Page: Workspace Isolation and Data Hygiene

# Workspace Isolation and Data Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)

</details>



The Kernel Design Agents (KDA) repository is designed as a **task-agnostic framework**. To maintain the integrity of the core workflow mechanics, all implementation work, performance data, and task-specific artifacts must be isolated from the KDA source tree. This page details the technical boundaries between the core repository and the implementation workspace, the data hygiene rules enforced by `.gitignore`, and the lifecycle of task-specific data.

## Purpose of Isolation

Workspace isolation ensures that the KDA repository remains a reusable library of prompts and skills rather than a collection of one-off optimization results. By separating the "Agent Logic" from the "Task Data," the system achieves:
1.  **Clean Version Control**: Prevents the repository from being bloated by large binary profiling files (`.ncu-rep`) or transient execution logs [CLAUDE.md:8-10]().
2.  **Privacy and Security**: Task-specific datasets and proprietary codebases remain in their own environments [CLAUDE.md:8-9]().
3.  **Reproducibility**: Standardized directory structures in downstream workspaces allow the agent to use the same `prompts/basic-flow.md` across different hardware and software targets.

## Data Flow and Repository Boundaries

The following diagram illustrates how the KDA repository interacts with an external Implementation Workspace while maintaining strict data hygiene.

### Diagram: System Boundary and Data Flow
```mermaid
graph TD
    subgraph "KDA Core Repository (Git Tracked)"
        A["prompts/basic-flow.md"]
        B["skills/ncu-report-skill"]
        C["CLAUDE.md (Rules)"]
    end

    subgraph "Implementation Workspace (External/Ignored)"
        D["docs/draft.md"]
        E["docs/plan.md"]
        F["benchmark.csv"]
        G["candidates.jsonl"]
        
        subgraph "Ignored Directories (.gitignore)"
            H["runs/ (Logs)"]
            I["outputs/ (Binaries)"]
            J["profile/ (Reports)"]
            K["data/ (Datasets)"]
        end
    end

    A -.->|Template Copy| D
    B -->|Analyzes| J
    C -->|Enforces Rules| D
    C -->|Enforces Rules| H
    D -->|Humanize Plugin| E
    E -->|Generates| H
    E -->|Generates| I
```
**Sources:** [CLAUDE.md:3-11](), [.gitignore:1-7]()

## Data Hygiene Rules

The repository enforces data hygiene through a strict `.gitignore` configuration and explicit rules in `CLAUDE.md`. These rules prevent the accidental leakage of task-specific artifacts into the core repository.

### Gitignored Artifacts
The following file patterns and directories are explicitly ignored to prevent tracking of transient or large-scale performance data:

| Pattern | Category | Description |
| :--- | :--- | :--- |
| `data/` | Task Input | Datasets, input tensors, and reference ground truth files [.gitignore:1](). |
| `outputs/` | Task Output | Generated kernel implementations, compiled binaries, and shared objects [.gitignore:2](). |
| `runs/` | Execution | Standard output logs, error logs, and temporary execution traces [.gitignore:3](). |
| `profile/` | Performance | Directory for storing profiling session results [.gitignore:4](). |
| `*.ncu-rep` | NCU Report | NVIDIA Nsight Compute binary report files [.gitignore:5](). |
| `*.nsys-rep` | Nsys Report | NVIDIA Nsight Systems timeline traces [.gitignore:6](). |
| `*.sqlite` | Database | SQLite databases generated by profiling tools or local metrics tracking [.gitignore:7](). |

### Rules for Repository Governance
The `CLAUDE.md` file defines the following mandates for agent behavior regarding data hygiene:
*   **Task-Agnosticism**: The repository must stay small and focused on reusable workflow mechanics [CLAUDE.md:3-11]().
*   **Downstream Scope**: Benchmark competitions (e.g., MLSys-style optimizations) are treated as downstream applications and their artifacts must not be committed here [CLAUDE.md:9]().
*   **English Language**: All repository-facing files and commit messages must use English to maintain accessibility [CLAUDE.md:7]().

**Sources:** [.gitignore:1-14](), [CLAUDE.md:1-11]()

## Implementation Workspace Lifecycle

When an agent begins a new task, it must follow a specific sequence to ensure workspace isolation is maintained from the start.

### Workspace Setup and Execution
1.  **Entry**: The agent enters a separate directory outside the KDA repository or creates a new one [CLAUDE.md:17]().
2.  **Initialization**: The agent reads local task code and documentation to define the "Task Contract" [CLAUDE.md:18-20]().
3.  **Artifact Generation**:
    *   Initial planning occurs in `docs/draft.md` [CLAUDE.md:21]().
    *   Validation results and candidate relationships are recorded in local `benchmark.csv` and `candidates.jsonl` files [CLAUDE.md:24]().
4.  **Evidence Storage**: All profiling evidence and performance reports are directed to the `profile/` or `runs/` directories to ensure they are captured by the workspace's hygiene rules [CLAUDE.md:10]().

### Diagram: Workspace Entity Relationships
This diagram maps the natural language concepts of the "Implementation Loop" to the specific code-governed entities in the workspace.

```mermaid
graph LR
    subgraph "Implementation Loop Entities"
        CONTRACT["Task Contract"]
        DRAFT["docs/draft.md"]
        PLAN["docs/plan.md"]
        CANDIDATE["Candidate Impl"]
        EVIDENCE["Evidence Record"]
    end

    subgraph "Storage Location (Rules)"
        WORKSPACE["Implementation Workspace"]
        IGNORED["Gitignored Paths"]
    end

    CONTRACT -->|Stored in| DRAFT
    DRAFT -->|Refined into| PLAN
    PLAN -->|Produces| CANDIDATE
    CANDIDATE -->|Writes to| IGNORED
    EVIDENCE -->|Stored in| IGNORED
    
    CANDIDATE -.->|Path| WORKSPACE
    EVIDENCE -.->|Path| WORKSPACE
```
**Sources:** [CLAUDE.md:13-26](), [.gitignore:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agent-flow.md](docs/agent-flow.md)
- [prompts/basic-flow.md](prompts/basic-flow.md)

</details>



This page provides definitions for the domain-specific terminology, technical concepts, and implementation-specific artifacts used within the Kernel Design Agents (KDA) framework.

## Core Concepts

### Kernel Design Agents (KDA)
An agent-centric workflow designed for researching, implementing, verifying, and iterating on performance-sensitive CUDA kernel tasks [README.md:1-6](). It emphasizes evidence-based promotion decisions over speculative code generation [docs/agent-flow.md:1-5]().

### Task Contract
A mandatory specification that governs an agent session. It defines the "ground truth" for success and prevents scope creep [docs/agent-flow.md:23-34]().
*   **Objective**: The user-facing goal [prompts/basic-flow.md:8]().
*   **Correctness Requirements**: Behavior, tolerances, or invariants that must be met [prompts/basic-flow.md:9]().
*   **Validation Command**: The specific shell command used to prove correctness [prompts/basic-flow.md:12]().
*   **Promotion Criteria**: The evidence-based threshold a candidate must cross to be accepted [prompts/basic-flow.md:14]().

### Implementation Workspace
A directory separate from the KDA repository where the actual coding, benchmarking, and profiling occur [CLAUDE.md:17-18](). This isolation ensures the core KDA repository remains task-agnostic [CLAUDE.md:3-4]().

### Promotion Rule
The principle that a candidate is only promoted when it satisfies the Task Contract and possesses recorded evidence (e.g., benchmark logs or NCU reports) of improvement [docs/agent-flow.md:48-51]().

---

## Technical Artifacts

| Artifact | Location | Purpose |
| :--- | :--- | :--- |
| `docs/draft.md` | Workspace | Initial research, risk assessment, and ranked implementation directions [prompts/basic-flow.md:28-39](). |
| `docs/plan.md` | Workspace | The executable version of the draft, often generated via the `humanize` plugin [README.md:48](). |
| `candidates.jsonl` | Workspace | A structured log of implementation attempts, tracking parent-child lineage and status [docs/agent-flow.md:42](). |
| `benchmark.csv` | Workspace | Tabular measurement data for performance or quality metrics [docs/agent-flow.md:41](). |
| `profile/` | Workspace | Directory for profiler outputs (e.g., `.ncu-rep` files) [README.md:65](). |

### Workspace Data Flow
The following diagram illustrates how an agent interacts with workspace entities to transition from a Task Contract to a Promoted Candidate.

**Agent Workspace Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["prompts/basic-flow.md"] -- "fills placeholders" --> B["Task Contract"]
        B -- "guides research" --> C["docs/draft.md"]
    end

    subgraph "Code & Execution Space"
        C -- "Humanize /plugin" --> D["docs/plan.md"]
        D -- "iterative edits" --> E["Source Code"]
        E -- "executes" --> F["Validation Command"]
        E -- "executes" --> G["Evaluation Command"]
    end

    subgraph "Evidence Space"
        F -- "records status" --> H["candidates.jsonl"]
        G -- "logs metrics" --> I["benchmark.csv"]
        G -- "profiles" --> J["profile/*.ncu-rep"]
    end

    H & I & J -- "Promotion Rule" --> K["Promoted Candidate"]
```
**Sources:** [README.md:41-50](), [docs/agent-flow.md:11-21](), [prompts/basic-flow.md:16-27]()

---

## Skills and Plugins

### Humanize
A Claude Code plugin (`PolyArch/humanize`) used to convert high-level drafts into executable plans and manage implementation loops [README.md:34-39](), [CLAUDE.md:31]().

### NCU Report Skill
An external skill linked into the agent environment that allows the agent to analyze NVIDIA Nsight Compute (`ncu`) reports [README.md:25](). It is integrated as a submodule in `skills/ncu-report-skill` [.gitmodules:4-6]().

### KernelWiki
A domain knowledge skill containing GPU optimization references [README.md:26](). It is integrated as a submodule in `skills/KernelWiki` [.gitmodules:1-3]().

### Entity Mapping: Skills to Code
This diagram maps the logical skills mentioned in documentation to their physical implementation and link points.

**Skill Implementation Mapping**
```mermaid
graph LR
    subgraph "KDA Repository"
        S1["skills/ncu-report-skill"]
        S2["skills/KernelWiki"]
    end

    subgraph "Claude Environment"
        L1["~/.claude/skills/ncu-report-skill"]
        L2["~/.claude/skills/KernelWiki"]
        P1["Claude Code Plugin Registry"]
    end

    S1 -- "ln -s (Symbolic Link)" --> L1
    S2 -- "ln -s (Symbolic Link)" --> L2
    P1 -- "/plugin install" --> H["humanize"]

    style H stroke-dasharray: 5 5
```
**Sources:** [README.md:23-39](), [.gitmodules:1-6]()

---

## Abbreviations

*   **NCU**: NVIDIA Nsight Compute. Used for detailed CUDA kernel profiling [README.md:25]().
*   **NSYS**: NVIDIA Nsight Systems. Used for system-wide trace analysis [docs/agent-flow.md:43](), [.gitignore:6]().
*   **JSONL**: JSON Lines. A format where each line is a valid JSON object, used for `candidates.jsonl` [docs/agent-flow.md:42]().
*   **MLSys**: Machine Learning and Systems. A domain context often used for benchmarking KDA performance [README.md:5](), [CLAUDE.md:9]().

**Sources:** [README.md:1-72](), [CLAUDE.md:1-34](), [docs/agent-flow.md:1-51](), [prompts/basic-flow.md:1-40](), [.gitmodules:1-7](), [.gitignore:1-15]()