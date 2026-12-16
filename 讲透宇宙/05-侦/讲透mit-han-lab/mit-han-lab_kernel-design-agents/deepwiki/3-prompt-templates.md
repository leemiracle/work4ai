<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 3 Prompt Templates · fetched 2026-11-19 -->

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

