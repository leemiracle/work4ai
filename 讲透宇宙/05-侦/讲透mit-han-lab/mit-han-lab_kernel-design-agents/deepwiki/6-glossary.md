<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 6 Glossary · fetched 2026-11-19 -->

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