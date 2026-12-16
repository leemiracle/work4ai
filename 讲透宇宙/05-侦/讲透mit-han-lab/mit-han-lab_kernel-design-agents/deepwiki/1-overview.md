<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 1 Overview · fetched 2026-11-19 -->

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

