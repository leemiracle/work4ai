<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 2 Agent Workflow · fetched 2026-11-19 -->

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

