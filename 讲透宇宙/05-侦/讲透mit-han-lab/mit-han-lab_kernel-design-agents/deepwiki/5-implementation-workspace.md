<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 5 Implementation Workspace · fetched 2026-11-19 -->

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

