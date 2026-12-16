<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 3 Agent Design Patterns · fetched 2026-11-13 -->

# Agent Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



Harness utilizes six primary architectural patterns to coordinate multi-agent teams. These patterns define how agents communicate, share tasks, and validate outputs to solve complex problems. Choosing the correct pattern is a critical step in **Phase 2: Team Architecture Design** of the Harness workflow [.claude-plugin/plugin.json:2-3]().

## Execution Modes: Agent Teams vs. Subagents

Before selecting a coordination pattern, the system determines the execution mode. Harness supports two distinct ways of running agents within Claude Code.

| Mode | Tooling | Characteristics |
| :--- | :--- | :--- |
| **Agent Teams** (Default) | `TeamCreate`, `SendMessage`, `TaskCreate` | High collaboration; agents talk to each other; shared task list; persistent instances. |
| **Subagents** | `Agent` tool | Lightweight; main agent orchestrates everything; no inter-agent communication; results return to main context. |

The **Agent Teams** mode is the default for Harness when two or more agents must collaborate, as it allows for cross-validation and real-time feedback [skills/harness/references/agent-design-patterns.md:7-34](). **Subagents** are reserved for one-off, isolated tasks where inter-agent communication is not required [skills/harness/references/agent-design-patterns.md:39-60]().

For details on mode constraints and team reconstruction, see **[Execution Modes: Agent Teams vs Subagents](#2.2)**.

---

## The Six Coordination Patterns

Harness categorizes agent interactions into six fundamental patterns. While these can be used in isolation, real-world harnesses often combine them into composite architectures [skills/harness/references/agent-design-patterns.md:162-171]().

### 1. Pipeline
Sequential workflow where the output of one agent serves as the direct input for the next.
*   **Best for:** Tasks with strong linear dependencies (e.g., Novel writing: Worldbuilding → Characters → Plot → Drafting).
*   **Source:** [skills/harness/references/agent-design-patterns.md:83-93]()

### 2. Fan-out/Fan-in
Parallel processing of independent tasks followed by a consolidation phase.
*   **Best for:** Comprehensive research or multi-faceted analysis. In Agent Team mode, agents can share discoveries in real-time to adjust search directions.
*   **Source:** [skills/harness/references/agent-design-patterns.md:95-107]()

### 3. Expert Pool
A router agent selects the most appropriate specialist from a pool based on the specific input type.
*   **Best for:** Context-dependent tasks where only a subset of expertise is needed at any given time (e.g., Code review: Security vs. Performance).
*   **Source:** [skills/harness/references/agent-design-patterns.md:109-119]()

### 4. Producer-Reviewer
A generation agent and a validation agent work in a feedback loop.
*   **Best for:** High-precision tasks with objective quality standards (e.g., Webtoon creation: Artist → Reviewer).
*   **Source:** [skills/harness/references/agent-design-patterns.md:121-131]()

### 5. Supervisor
A central agent manages the state and dynamically distributes tasks to workers via a shared task list.
*   **Best for:** Variable workloads or large-scale migrations where task distribution happens at runtime.
*   **Source:** [skills/harness/references/agent-design-patterns.md:133-146]()

### 6. Hierarchical Delegation
Top-down recursive delegation where a lead agent manages "team leads" who in turn manage workers.
*   **Best for:** Extremely complex domains like full-stack application development.
*   **Source:** [skills/harness/references/agent-design-patterns.md:148-160]()

For a deep dive into when to use each and how to combine them, see **[The Six Coordination Patterns](#3.1)**.

---

## Pattern Implementation in Code

The following diagram bridges the conceptual design patterns to the actual code entities and tools used by Harness to implement them.

### Diagram: Pattern to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Patterns)"
        P1["Pipeline"]
        P2["Fan-out/Fan-in"]
        P3["Supervisor"]
    end

    subgraph "Code Entity Space (Tools & Templates)"
        TC["TeamCreate()"]
        SM["SendMessage()"]
        TK["TaskCreate()"]
        ORCH["orchestrator-template.md"]
    end

    subgraph "Filesystem Artifacts"
        AD[".claude/agents/*.md"]
        SD[".claude/skills/*/skill.md"]
    end

    P1 --> ORCH
    P2 --> TC
    P2 --> SM
    P3 --> TK
    
    ORCH --> AD
    ORCH --> SD
```
Sources: [README.md:125-138](), [skills/harness/references/agent-design-patterns.md:17-21](), [skills/harness/references/orchestrator-template.md:1-20]()

---

## Agent Definitions and Team Communication

Every agent in a Harness-designed team is defined by a specific markdown file in `.claude/agents/`. These files serve as the "identity" and "protocol" for the agent, ensuring they know how to interact within the chosen pattern. All agents are recommended to use `model: "opus"` for complex reasoning [skills/harness/references/agent-design-patterns.md:213-214]().

### Core Components of an Agent Definition
*   **Core Role:** Expert persona and domain boundaries.
*   **I/O Protocol:** Specific files the agent reads from and writes to.
*   **Team Communication Protocol:** Defines who the agent receives messages from and who it should update [skills/harness/references/agent-design-patterns.md:215-251]().

For the full specification and templates, see **[Agent Definition Files](#3.2)**.

### Diagram: Agent Communication Flow (Supervisor Pattern)

This diagram illustrates how code-level tools like `TaskCreate` and `SendMessage` facilitate the Supervisor pattern within the `Agent Team` mode.

```mermaid
sequenceDiagram
    participant S as "[Supervisor Agent]"
    participant T as "[Task List (TaskCreate)]"
    participant W as "[Worker Agent]"

    Note over S, W: Initialized via "TeamCreate"
    S->>T: "TaskCreate({title: 'Analyze Module A'})"
    S->>T: "TaskCreate({title: 'Analyze Module B'})"
    W->>T: "TaskUpdate({status: 'in_progress'})"
    W->>W: Executes Logic via "skill.md"
    W->>S: "SendMessage({to: 'supervisor', body: 'Module A Done'})"
    S->>T: "TaskUpdate({status: 'completed'})"
```
Sources: [skills/harness/references/agent-design-patterns.md:9-21](), [skills/harness/references/agent-design-patterns.md:133-146]()

---

## Real-World Reference Implementations

Harness provides several reference implementations that demonstrate these patterns in action. These include:
*   **Research Team:** Uses Fan-out/Fan-in to investigate topics from multiple angles [skills/harness/references/team-examples.md:1-10]().
*   **Code Review Team:** Uses the Expert Pool pattern to assign security, performance, and architecture tasks.
*   **Migration Team:** Uses the Supervisor pattern for large-scale code changes.
*   **Webtoon/Novel Teams:** Utilize Producer-Reviewer and Pipeline patterns for creative workflows [skills/harness/references/agent-design-patterns.md:129-131]().

For concrete examples and walkthroughs of these teams, see **[Team Examples & Reference Implementations](#3.3)**.

---
**Sources:**
* `README.md:28-31, 110-120, 125-138`
* `.claude-plugin/plugin.json:2-3`
* `skills/harness/references/agent-design-patterns.md:3-78, 81-183, 213-251`
* `skills/harness/references/orchestrator-template.md:1-20`

---

