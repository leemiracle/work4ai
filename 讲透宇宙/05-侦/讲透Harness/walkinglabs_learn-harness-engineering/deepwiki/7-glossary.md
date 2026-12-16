<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md](docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md)
- [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)
- [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md](docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md)
- [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md](docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md)
- [skills/harness-creator/SKILL.md.en](skills/harness-creator/SKILL.md.en)
- [skills/harness-creator/references/context-engineering-pattern.md](skills/harness-creator/references/context-engineering-pattern.md)
- [skills/harness-creator/references/memory-persistence-pattern.md](skills/harness-creator/references/memory-persistence-pattern.md)
- [skills/harness-creator/references/multi-agent-pattern.md](skills/harness-creator/references/multi-agent-pattern.md)

</details>



This page provides a comprehensive reference for the technical terms, architectural patterns, and domain-specific jargon used within the **Learn Harness Engineering** repository. These definitions bridge the gap between high-level AI safety concepts and the specific TypeScript/Markdown implementations found in the codebase.

## Core Harness Concepts

### Harness
The "Harness" refers to the entire engineering infrastructure surrounding an AI model that makes its execution reliable. It is defined as "everything except the model weights" [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:43-43](). In this repository, the harness is implemented as a set of structured files (e.g., `AGENTS.md`, `init.sh`, `feature_list.json`) that govern the agent's behavior [README.md:81-85]().

### The Five Subsystems
The repository organizes harness engineering into five distinct functional areas [README.md:87-109]():

| Subsystem | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Instructions** | Navigation and rules for the agent. | `AGENTS.md`, `CLAUDE.md`, `docs/` |
| **State** | Persistence across sessions. | `progress.md`, `feature_list.json`, `git log` |
| **Verification** | Evidence-based correctness. | `npm run test`, `npm run check`, `evaluator-rubric.md` |
| **Scope** | Boundary control and "Definition of Done". | `feature_list.json`, `AGENTS.md` (Working Rules) |
| **Lifecycle** | Session setup and teardown. | `init.sh`, `session-handoff.md`, `clean-state-checklist.md` |

**Sources:** [README.md:87-123](), [skills/harness-creator/SKILL.md.en:44-52]()

---

## Technical Terms & Jargon

### Capability Gap
The discrepancy between a model's performance on benchmarks (like SWE-bench) and its performance on real-world, ambiguous engineering tasks [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:42-42]().

### Context Anxiety
A behavioral failure mode where an agent, sensing its context window is nearly full, prematurely converges on a sub-optimal solution or skips verification steps to "finish" before losing information [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:20-20](), [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:57-57]().

### Continuity Artifacts
Persistent files designed to allow a new agent session to resume work without "re-exploring" the codebase.
*   **Implementation:** `PROGRESS.md` for task status [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:76-102]().
*   **Implementation:** `DECISIONS.md` for architectural rationale [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:104-113]().

### Definition of Done (DoD)
A checklist of verifiable conditions (tests, linting, smoke runs) that must be met before an agent is permitted to claim a task is complete [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:47-47](). In the Electron projects, this often includes `npm run check` and `npm run test` [CLAUDE.md:25-26]().

### Progressive Disclosure
A strategy where the agent is initially given a small entry point (e.g., a 50-line `AGENTS.md`) which contains links to more detailed documentation. This prevents "Context Anxiety" by keeping the initial prompt lean [skills/harness-creator/SKILL.md.en:87-90](), [skills/harness-creator/references/context-engineering-pattern.md:23-36]().

### Verification-Validation Dual Gate
A two-stage check:
1.  **Verification:** Did the agent build the thing right? (Tests pass, types check).
2.  **Validation:** Did the agent build the right thing? (End-to-end flow meets user requirement).
**Sources:** [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:42-42]()

---

## System Architecture Diagrams

### From Natural Language to Code Entities
This diagram maps the conceptual "Harness Subsystems" to the specific files and scripts found in the `projects/` and `skills/` directories.

**Harness Mapping: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        C1["Instruction Subsystem"]
        C2["State Subsystem"]
        C3["Verification Subsystem"]
        C4["Lifecycle Subsystem"]
    end

    subgraph "Code Entity Space (Files & Commands)"
        E1["AGENTS.md"]
        E2["CLAUDE.md"]
        E3["feature_list.json"]
        E4["progress.md"]
        E5["npm run test"]
        E6["npm run check"]
        E7["init.sh"]
        E8["session-handoff.md"]
    end

    C1 --> E1
    C1 --> E2
    C2 --> E3
    C2 --> E4
    C3 --> E5
    C3 --> E6
    C4 --> E7
    C4 --> E8

    style E1 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E7 stroke-dasharray: 5 5
```
**Sources:** [README.md:87-109](), [CLAUDE.md:56-56](), [skills/harness-creator/SKILL.md.en:44-52]()

### Multi-Agent Coordination Flow
In Project 05 and 06, the harness utilizes a multi-agent pattern to prevent "Overconfidence Bias."

**The Planner-Generator-Evaluator Loop**
```mermaid
sequenceDiagram
    participant P as "Planner (AGENTS.md rules)"
    participant G as "Generator (Coding Agent)"
    participant E as "Evaluator (QA Agent/Rubric)"
    participant S as "System (Runtime/Tests)"

    Note over P, S: Session Start (init.sh)
    P->>G: Sprint Contract (Scope + DoD)
    G->>S: Write Code & Run 'npm run test'
    S-->>G: Test Results (Runtime Signals)
    G->>E: Submit for Review
    E->>S: Run 'npm run check' & E2E Tests
    S-->>E: Logs/Evidence
    E-->>G: Feedback Rubric (Pass/Fail)
    Note over G: If Fail: Fix based on Rubric
    Note over G: If Pass: Update feature_list.json
```
**Sources:** [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:40-48](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:123-146](), [skills/harness-creator/SKILL.md.en:183-206]()

---

## Key File Definitions

### `AGENTS.md`
The "Operating Manual" for the agent. It defines the tech stack, directory structure, and specific commands the agent must use [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:67-67](). It serves as the primary routing layer for all other harness files [skills/harness-creator/SKILL.md.en:136-181]().

### `feature_list.json`
A structured JSON file used for **Scope Control**. It tracks the status of every feature (e.g., `todo`, `in-progress`, `done`) and lists dependencies between features to prevent the agent from working on tasks out of order [skills/harness-creator/SKILL.md.en:183-206]().

### `init.sh`
The **Lifecycle Bootstrap** script. It ensures the environment is clean and ready for work by installing dependencies, running initial type checks, and verifying the current state of the repository [skills/harness-creator/SKILL.md.en:208-220]().

### `IPC_CHANNELS`
In the shared Electron foundation (`projects/shared/`), this constant acts as the "Single Source of Truth" for communication between the **Main** and **Renderer** processes, ensuring type safety across the IPC bridge [CLAUDE.md:53-53]().

**Sources:** [CLAUDE.md:42-59](), [skills/harness-creator/SKILL.md.en:134-211]()