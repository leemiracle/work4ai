<!-- source: DeepWiki mcp.deepwiki.com · repo ai-boost/awesome-harness-engineering · page 3 Templates & Reusable Artifacts · fetched 2026-11-13 -->

# Templates & Reusable Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)
- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)

</details>



This page provides an overview of the `templates/` directory, which contains production-validated harness artifacts designed to be copied and adapted for any AI-assisted project. These templates serve as the "scaffolding" that governs agent behavior, planning, and verification, ensuring that AI agents operate within safe, predictable, and verifiable boundaries.

The templates provided here represent a standardized way to implement the "harness not the model" philosophy. By using these structured artifacts, developers can reduce the variance in agent performance and create a clear audit trail of AI-driven changes.

### Template Ecosystem Overview

The following diagram illustrates how these artifacts interact within an active development session to bridge the gap between human requirements and agent execution.

**Harness Artifact Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Intent)"
        A["Project Requirements"]
        B["HARNESS_CHECKLIST.md"]
    end

    subgraph "Code Entity Space (Agent Execution)"
        C["templates/AGENTS.md"]
        D["templates/PLAN.md"]
        E["templates/IMPLEMENT.md"]
        F["Verification Gates"]
    end

    A -->|"Governed by"| C
    B -->|"Validates"| C
    C -->|"Initializes"| D
    D -->|"Tracks progress in"| E
    E -->|"Triggers"| F
    F -->|"Updates status in"| D
    
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [templates/AGENTS.md:1-5](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-5](), [templates/HARNESS_CHECKLIST.md:1-5]()

---

## AGENTS.md Template

The `templates/AGENTS.md` file is the mandatory entry point for any AI agent interacting with a repository. It serves as the "System Prompt" for the local environment, providing the agent with the necessary context to understand the codebase structure, coding conventions, and operational boundaries [templates/AGENTS.md:1-4]().

Key features include:
- **Project Context:** Explicitly defines the tech stack, repository layout, and naming conventions [templates/AGENTS.md:6-28]().
- **Operational Boundaries:** Uses a three-tier permission model (`Allowed`, `Restricted`, `Not allowed`) to prevent unauthorized actions like modifying CI/CD pipelines or running destructive commands [templates/AGENTS.md:45-63]().
- **Verification Gates:** Defines specific commands (e.g., tests and linters) the agent must run before marking a task as complete [templates/AGENTS.md:69-77]().
- **Escalation Protocol:** Instructs the agent to stop and describe blockers clearly rather than making assumptions when encountering scope limits [templates/AGENTS.md:78-81]().

For details, see [AGENTS.md Template](#3.1).

---

## PLAN.md & IMPLEMENT.md Templates

For non-trivial tasks, the harness uses a dual-file system to manage long-horizon planning and execution logging. This separation of concerns ensures that the high-level strategy remains visible while the granular execution details are recorded for debugging and audit purposes.

- **PLAN.md:** A living artifact that defines the high-level approach, milestones, and verification gates. It includes scope boundaries and risk assessments [templates/PLAN.md:1-43]().
- **IMPLEMENT.md:** An append-only execution log that captures the "why" behind specific implementation decisions, deviations from the original plan, and a log of resolved/unresolved questions [templates/IMPLEMENT.md:1-53]().

The relationship between these files allows agents to maintain state across multiple sessions or handoffs between different model instances by referencing the `Notes` log in the plan and the timestamped entries in the implementation log [templates/PLAN.md:44-48](), [templates/IMPLEMENT.md:12-31]().

For details, see [PLAN.md & IMPLEMENT.md Templates](#3.2).

---

## Harness Review Checklist

The `templates/HARNESS_CHECKLIST.md` is a quality assurance tool used before deploying a harness to production. It ensures that the scaffolding surrounding the agent is robust and follows the principles of least privilege and clear communication [templates/HARNESS_CHECKLIST.md:1-5]().

The checklist covers six critical domains:
1. **Agent Instructions:** Ensuring `AGENTS.md` has explicit permissions and correct commands [templates/HARNESS_CHECKLIST.md:6-13]().
2. **Tool Design:** Validating that tools have minimal schemas and tell the agent what to do next via error messages [templates/HARNESS_CHECKLIST.md:14-21]().
3. **Context Delivery:** Confirming that context is scoped to the task and uses compaction strategies for multi-session work [templates/HARNESS_CHECKLIST.md:22-28]().
4. **Planning Artifacts:** Verifying that `PLAN.md` milestones have explicit verification commands [templates/HARNESS_CHECKLIST.md:29-35]().
5. **Permissions & Sandbox:** Checking for minimum permissions and scoped file system access [templates/HARNESS_CHECKLIST.md:36-42]().
6. **Verification Loop:** Ensuring verification runs automatically on task completion [templates/HARNESS_CHECKLIST.md:43-49]().

**Lifecycle Management**
A unique feature of this checklist is the "When to remove" table, which forces developers to document the specific model capability improvements that would make a particular harness component unnecessary [templates/HARNESS_CHECKLIST.md:50-58]().

For details, see [Harness Review Checklist](#3.3).

---

## Template Lifecycle Mapping

The following diagram maps the lifecycle of these templates from project initialization through task completion, highlighting the transition from setup to verification.

**Artifact Lifecycle Diagram**
```mermaid
stateDiagram-v2
    [*] --> "Setup Phase"
    "Setup Phase" --> "templates/AGENTS.md" : "Define Boundaries"
    
    state "Execution Phase" as EP {
        direction LR
        "templates/PLAN.md" --> "templates/IMPLEMENT.md" : "Execute Step"
        "templates/IMPLEMENT.md" --> "Verification Gates" : "Verify Output"
        "Verification Gates" --> "templates/PLAN.md" : "Mark Milestone"
    }
    
    "Setup Phase" --> EP : "Task Start"
    EP --> "templates/HARNESS_CHECKLIST.md" : "Pre-Ship Review"
    "templates/HARNESS_CHECKLIST.md" --> [*] : "Task Complete"
```
Sources: [templates/AGENTS.md:69-77](), [templates/PLAN.md:18-26](), [templates/IMPLEMENT.md:12-31](), [templates/HARNESS_CHECKLIST.md:3-5]()

---

