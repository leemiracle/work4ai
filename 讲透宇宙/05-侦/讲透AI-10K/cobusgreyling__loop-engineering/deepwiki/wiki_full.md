# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [STATE.md](STATE.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [loop-run-log.md](loop-run-log.md)

</details>



**Loop engineering** is the technical practice of replacing manual prompting with autonomous control systems. Instead of an engineer repeatedly prompting an AI agent to perform micro-tasks, you design a system—a **loop**—that discovers work, executes it, and verifies progress over time.

For a technical audience, this shifts the focus from "Natural Language Space" (prompting) to "Code Entity Space" (system design). A loop is a recursive goal execution cycle where the AI utilizes sub-agents, verification skills, and external state to drive a project toward a defined goal until human intervention is required [README.md:47-49]().

## Philosophy: Autonomous Control Systems

The core philosophy of this repository is that the leverage point in AI-assisted development has moved from crafting individual prompts to designing the orchestration systems that manage agents [README.md:105-114]().

Loop engineering aims to eliminate:
*   **Intent Debt:** The decay of instructions over time.
*   **Comprehension Debt:** The overhead of re-contextualizing an agent for every task.
*   **Cognitive Surrender:** Blindly accepting agent output without structured verification.

### Bridging Intent and Code

The following diagram maps high-level human intent to the specific code entities provided in this repository.

**Loop Anatomy: Intent to Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        "Intent"["'Fix CI flakes'"]
        "Cadence"["'Every 15 minutes'"]
    end

    subgraph "Code Entity Space (Implementation)"
        "Workflow"["GitHub Action: .github/workflows/audit.yml"]
        "State"["STATE.md: Persistent Memory"]
        "Skill"["SKILL.md: Functional Logic"]
        "Tool"["CLI: loop-audit / loop-sync"]
    end

    "Intent" --> "Skill"
    "Cadence" --> "Workflow"
    "Workflow" --> "State"
    "Skill" --> "Tool"
    "State" --> "Tool"
```
Sources: [README.md:105-118](), [STATE.md:1-22](), [docs/index.html:100-116]()

## The Six Primitives

Every loop is built using six fundamental primitives. These building blocks ensure that an agent has the context, safety, and persistence required to operate without constant human supervision.

| Primitive | Code Entity / Implementation | Job in the Loop |
| :--- | :--- | :--- |
| **Scheduling** | `/loop`, `cron`, GitHub Actions | Triggers the discovery and triage cycle [docs/index.html:134-136](). |
| **Worktrees** | `git worktree` | Isolated environments for safe parallel work [docs/index.html:138-140](). |
| **Skills** | `SKILL.md`, `.grok/skills/` | Encapsulated intent and logic for the agent [docs/index.html:143-145](). |
| **Connectors** | MCP (Model Context Protocol) | Interfaces for GitHub, Slack, or Linear [docs/index.html:148-150](). |
| **Sub-agents** | Maker/Checker split | Separate implementation from verification [docs/index.html:153-155](). |
| **State** | `STATE.md`, `loop-run-log.md` | Durable memory outside the context window [docs/index.html:158-160](). |

Sources: [README.md:115-125](), [docs/index.html:127-162](), [loop-run-log.md:1-20]()

## System Architecture

Production loops follow a structured interaction pattern. The diagram below illustrates the flow of a standard loop, such as the `daily-triage` pattern implemented in this repository.

**System Entity Interaction Diagram**

```mermaid
sequenceDiagram
    participant S as "Scheduler (.github/workflows/daily-triage.yml)"
    participant T as "Triage Skill (SKILL.md)"
    participant M as "State (STATE.md)"
    participant W as "Worktree (git worktree)"
    participant V as "Verifier (loop-verifier)"
    participant H as "Human Gate (PR Review)"

    S->>T: Trigger Triage Run
    T->>M: Read STATE.md context
    T->>W: Create isolated branch
    W->>V: Execute loop-verifier skill
    V-->>T: APPROVE / REJECT / ESCALATE
    T->>M: Update STATE.md with outcome
    T->>H: Propose PR or Notify Human
```
Sources: [README.md:105-118](), [STATE.md:3-9](), [loop-run-log.md:24-40](), [docs/index.html:100-125]()

## Wiki Map

This wiki provides a technical roadmap for moving from manual prompting to L3 autonomous readiness.

### 1.1 [Getting Started](#1.1)
Step-by-step onboarding. Learn to use `loop-audit` to score your repo, `loop-init` to scaffold patterns, and `loop-cost` to estimate budgets [README.md:88-90]().

### 1.2 [Core Concepts & Vocabulary](#1.2)
The mental model behind the engineering. Explains the recursive goal cycle and the four readiness levels (L0–L3) [README.md:121-125]().

### 2. [The Six Primitives](#2)
Deep dives into the fundamental building blocks, including the Maker/Checker split and the Model Context Protocol (MCP) [README.md:115-125]().

### 3. [Patterns](#3)
Documentation for production-ready loops:
*   **Triage Patterns**: Daily and Issue triage [README.md:119]().
*   **Code-Change Patterns**: CI Sweeper, PR Babysitter, and Dependency Sweeper [README.md:120]().
*   **Maintenance Patterns**: Post-Merge Cleanup and Changelog Drafter.

### 4. [Starters & Examples](#4)
Scaffolds for Grok, Claude Code, Codex, and Opencode. Includes the `minimal-loop` starter for quick deployment [README.md:86-87]().

### 5. [CLI Tooling](#5)
Detailed specs for the `@cobusgreyling/loop-*` suite, including `loop-sync` for drift detection and `loop-context` for circuit breaking [README.md:91-94]().

### 6. [Safety, Operations & Observability](#6)
Operational standards: cost management via `loop-budget.md`, logging via `loop-run-log.md`, and the failure mode catalog [README.md:70-71]().

### 7. [CI/CD & Release Infrastructure](#7)
How this repository automates its own maintenance and releases via GitHub Actions [README.md:12]().

### 8. [Production Stories & Community](#8)
Case studies of real-world deployments, including successes and documented "honest failures" [README.md:95]().

---
**Next Step:** See [Getting Started](#1.1) to install the CLI and audit your first repository.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/visuals/loop-audit-demo.gif](assets/visuals/loop-audit-demo.gif)
- [docs/QUICKSTART.md](docs/QUICKSTART.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [examples/cursor/README.md](examples/cursor/README.md)
- [examples/cursor/constraints.md](examples/cursor/constraints.md)
- [scripts/before-after-demo.sh](scripts/before-after-demo.sh)
- [scripts/generate-audit-demo-gif.py](scripts/generate-audit-demo-gif.py)

</details>



This guide provides a step-by-step onboarding process for implementing loop engineering in an existing project. It covers auditing project readiness, scaffolding your first loop, and establishing a sustainable "Daily Triage" workflow.

## Quick Start CLI Reference

The loop-engineering ecosystem provides three primary CLI tools via `npx` to manage the loop lifecycle:

| Command | Tool | Purpose |
|---------|------|---------|
| `npx @cobusgreyling/loop-audit . --suggest` | **loop-audit** | Analyzes project structure and computes a Readiness Score (L0-L3). |
| `npx @cobusgreyling/loop-init . --pattern daily-triage --tool grok` | **loop-init** | Scaffolds skills, state files, and observability docs for a specific pattern. |
| `npx @cobusgreyling/loop-cost --pattern daily-triage` | **loop-cost** | Estimates monthly token budgets based on cadence and readiness level. |

Sources: [README.md:88-90](), [docs/QUICKSTART.md:131-147]()

---

## Phase 1: The Audit

Before running an autonomous agent, you must assess the "Comprehension Debt" of your repository. The `loop-audit` tool scans for signals such as existing `STATE.md` files, MCP configurations, and verifier skills to assign a Readiness Level from L0 (None) to L3 (Autonomous).

### Data Flow: Audit Scoring
The following diagram illustrates how `loop-audit` processes repository signals to generate actionable suggestions.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI["tools/loop-audit/src/cli.ts"]
        Signals["LoopSignals Interface"]
        Compute["computeScore Function"]
    end

    subgraph "Natural Language Space"
        Repo["Target Project Root"]
        Suggestions["--suggest CLI Output"]
        Report["--md Markdown Report"]
        Badge["--badge README Asset"]
    end

    Repo --> CLI
    CLI --> Signals
    Signals --> Compute
    Compute --> Suggestions
    Compute --> Report
    Compute --> Badge
```

Sources: [README.md:88-88](), [docs/QUICKSTART.md:55-63](), [scripts/before-after-demo.js:26-44]()

---

## Phase 2: Scaffolding with loop-init

Once you have identified a target pattern (recommended: `daily-triage`), use `loop-init` to scaffold the necessary primitives. This tool automates the creation of tool-specific directories (e.g., `.grok/skills/`, `.claude/skills/`, or `.codex/skills/`) and populates them with standard templates.

### Execution Logic
`loop-init` uses internal mapping to resolve pattern names to starter kits and applies tool-specific suffixes to directory paths.

*   **Pattern Resolution:** Maps CLI arguments like `--pattern daily-triage` to specific starter directories such as `starters/minimal-loop` [docs/QUICKSTART.md:22-29]().
*   **Tool Adaptation:** Supports multiple `--tool` values including `grok`, `claude`, `codex`, and `opencode` [docs/QUICKSTART.md:31-41]().
*   **L2 Template Injection:** For action-oriented patterns, it injects `loop-verifier` and `minimal-fix` skills from the `templates/` directory [scripts/before-after-demo.sh:59-69]().

### Scaffolding Flow

```mermaid
flowchart LR
    A["User Command"] --> B["parseArgs"]
    B --> C{"resolveBundledOrMonorepo"}
    C --> D["copyDir (Starter Files)"]
    C --> E["copyL2Templates (Skills/Verifiers)"]
    C --> F["scaffoldObservability"]
    
    F --> G["loop-budget.md"]
    F --> H["loop-run-log.md"]
    F --> I["loop-constraints.md"]
    
    subgraph "Target Filesystem"
        D
        E
        G
        H
        I
    end
```

Sources: [README.md:89-89](), [docs/QUICKSTART.md:43-43](), [examples/cursor/constraints.md:12-15]()

---

## Phase 3: The First Loop (Daily Triage)

The recommended approach for any new project is **Daily Triage at L1 first**. In L1 (Report-only) mode, the loop identifies issues and updates state but does not modify code.

### 1. Initialize
Run the initializer for your preferred tool:
```bash
npx @cobusgreyling/loop-init . --pattern daily-triage --tool grok
```

### 2. Configure State
The tool creates a `STATE.md` file. This acts as the "durable spine" of the loop, persisting memory across agent sessions.
*   **Source:** [starters/minimal-loop/STATE.md.example]()
*   **Usage:** The agent reads this file at the start of every run to understand current priorities [docs/QUICKSTART.md:113-118]().

### 3. Establish Cadence
For Grok or Claude Code, use the `/loop` command to set a 1-day (1d) cadence:
```text
/loop 1d Run loop-triage. Update STATE.md. No auto-fix in week one.
```
Sources: [docs/QUICKSTART.md:67-77](), [README.md:119-119]()

---

## Phase 4: Understanding Output & Observability

`loop-init` scaffolds critical observability and safety files to prevent "Token Burn" and "Infinite Fix Loops":

### loop-budget.md
Defines the hard limits for the loop. It includes:
*   **Max runs/day:** Recommended frequency for the pattern (e.g., 1d or 2h) [docs/QUICKSTART.md:48-51]().
*   **Token Cap:** Estimated usage via `loop-cost` [README.md:90-90]().

### loop-run-log.md
An append-only log where the agent records every execution, including token usage and outcomes. This allows humans to audit loop behavior without reading raw conversation histories [README.md:89-89]().

### loop-constraints.md
Binding rules the loop must never break (e.g., "Never edit auth/ or payments/"). These are enforced by the `loop-constraints` skill [examples/cursor/constraints.md:3-6]().

Sources: [docs/QUICKSTART.md:43-43](), [examples/cursor/constraints.md:19-25]()

---

## The "Before/After" Demo

To see these tools in action without modifying your project, you can run the demo script included in the repository:
```bash
# From the root of the loop-engineering repo
bash scripts/before-after-demo.sh
```
This script demonstrates a project transitioning from **Stage 0** (Empty project) to **Stage 1** (L1 starter) and finally **Stage 2** (L2 with verifier) [scripts/before-after-demo.sh:49-69]().

The progress is visualized in the repository's showcase GIF, where the score climbs from 10 to 100 as primitives are added [scripts/generate-audit-demo-gif.py:31-35]().

Sources: [scripts/before-after-demo.sh:1-79](), [scripts/generate-audit-demo-gif.py:107-130]()

---

# Page: Core Concepts & Vocabulary

# Core Concepts & Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/adopters.md](docs/adopters.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [docs/primitives.md](docs/primitives.md)
- [examples/grok/daily-triage.md](examples/grok/daily-triage.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [resources/sources.md](resources/sources.md)
- [templates/SKILL.md.loop-triage](templates/SKILL.md.loop-triage)

</details>



This page defines the foundational mental model for Loop Engineering. It explains the transition from manual prompting to autonomous control systems, the lifecycle of a recursive goal, and the vocabulary used to describe the state and costs of agentic systems.

## What is a Loop?

A **loop** is a recursive goal execution cycle. Unlike a standard chat session where a human provides a prompt and receives a response, a loop is a system designed to discover its own work, execute it, verify the results, and persist its memory across sessions [README.md:47-49]().

The core philosophy is to **replace yourself as the prompter** [README.md:107-113](). You move from being the operator of the agent to being the designer of the system that orchestrates the agent.

### The Recursive Goal Cycle
A loop follows a specific execution flow to ensure it doesn't "forget" its purpose or get stuck in a context window limit:
1.  **Schedule**: The heartbeat (cron, `/loop`, or GitHub Action) triggers the run [docs/primitives.md:5-8]().
2.  **Triage**: A specialized skill scans for new work (CI failures, tickets, PR comments) [templates/SKILL.md.loop-triage:10-13]().
3.  **State Sync**: The loop reads and updates a durable `STATE.md` file [docs/primitives.md:71-75]().
4.  **Execute**: Actions are performed in isolated environments (Worktrees) [docs/primitives.md:18-22]().
5.  **Verify**: A separate "Checker" agent validates the "Maker" agent's work [docs/primitives.md:56-61]().
6.  **Gate**: High-risk actions are paused for human approval [examples/grok/daily-triage.md:49]().

### Loop Anatomy: Natural Language to Code Entities
The following diagram bridges the conceptual "Loop" with the specific files and commands used in the codebase.

**Diagram: Loop Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Intent["'Triage my daily issues'"]
        Goal["'Fix the flaky test'"]
    end

    subgraph "Code Entity Space (The Loop)"
        Scheduler["/loop 1d (Grok) or .github/workflows/daily-triage.yml"]
        TriageSkill["templates/SKILL.md.loop-triage"]
        StateFile["STATE.md (Project Root)"]
        Worktree["git worktree add (Isolation)"]
        SubAgent["Implementer vs. Verifier (Sub-agents)"]
    end

    Intent --> Scheduler
    Scheduler --> TriageSkill
    TriageSkill --> StateFile
    StateFile --> Worktree
    Worktree --> SubAgent
    SubAgent --> StateFile
```
Sources: [README.md:115-125](), [docs/primitives.md:5-76](), [examples/grok/daily-triage.md:7-9]()

---

## Readiness Levels (L0–L3)

The framework categorizes loops by their autonomy and risk profile. Moving between levels requires specific technical "primitives" to be present.

| Level | Name | Description | Requirements |
| :--- | :--- | :--- | :--- |
| **L0** | **Manual** | Human prompts for every step. No automation. | None |
| **L1** | **Report-Only** | Loop runs on a schedule but only writes to `STATE.md`. No code changes. | `STATE.md`, Triage Skill, Scheduler [examples/grok/daily-triage.md:54]() |
| **L2** | **Action-Oriented** | Loop creates PRs or fixes bugs but requires a human to merge. | Worktrees, Sub-agents, Verifier Skill [examples/grok/daily-triage.md:56]() |
| **L3** | **Autonomous** | Loop can auto-merge low-risk changes (docs, typos) based on allowlists. | Strict Safety Guardrails, Auto-merge Policy [docs/adopters.md:35]() |

Sources: [README.md:88-92](), [docs/adopters.md:33-40](), [examples/grok/daily-triage.md:52-58]()

---

## Key Vocabulary & "Debt" Concepts

Loop engineering introduces specific terms to describe the friction and risks of autonomous agents.

### 1. Intent Debt
The gap between project conventions and the agent's default behavior. Every time an agent starts a new session, it is "cold." Without **Skills** (`SKILL.md`), it will re-derive everything from scratch, violating your standards [docs/primitives.md:30-39]().

### 2. Comprehension Debt
The hidden cost of high velocity. If a loop ships 50 PRs a week and you don't read them, you no longer understand your own codebase. You are "in debt" to the loop's logic [resources/sources.md:30]().

### 3. Cognitive Surrender
The psychological trap of "letting the loop handle it" and ceasing to apply engineering judgment. This leads to architectural decay [resources/sources.md:31]().

### 4. Orchestration Tax
The mechanical overhead of managing parallel agents, such as merge conflicts and context switching. This is mitigated by the **Worktree** primitive [docs/primitives.md:18-22](), [resources/sources.md:32]().

### 5. Maker/Checker Split
The structural requirement that the agent writing the code (the Maker) must never be the one to approve it (the Checker). In code, this is implemented by spawning separate sub-agent sessions with different instructions [docs/primitives.md:56-61]().

---

## Data Flow: The Durable Spine

The `STATE.md` file acts as the "durable spine" of the loop, providing memory that survives model context resets.

**Diagram: State-Driven Orchestration**
```mermaid
flowchart LR
    A["Triage Skill"] -- "Writes findings" --> B["STATE.md"]
    B -- "Reads context" --> C["Implementer Agent"]
    C -- "Proposes Fix" --> D["Verifier Agent"]
    D -- "Approves/Rejects" --> B
    B -- "Escalates" --> E["Human Engineer"]
```

### Implementation Details
*   **State Schema**: Typically contains `High Priority`, `Watch List`, and `Noise` sections [examples/grok/daily-triage.md:26-43]().
*   **Skill Contract**: Skills like `loop-triage` are prompted to be "brutally concise" to save token costs [templates/SKILL.md.loop-triage:42]().
*   **Safety Denylist**: Loops are encouraged to use path denylists to prevent unauthorized edits to sensitive directories [examples/hermes/daily-triage.md:88-89]().

Sources: [docs/primitives.md:71-85](), [templates/SKILL.md.loop-triage:21-40](), [examples/grok/daily-triage.md:24-43]()

---

# Page: The Six Primitives

# The Six Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [docs/primitives.md](docs/primitives.md)
- [examples/grok/daily-triage.md](examples/grok/daily-triage.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [resources/sources.md](resources/sources.md)
- [templates/SKILL.md.loop-triage](templates/SKILL.md.loop-triage)

</details>



This page provides a high-level overview of the six fundamental building blocks used to engineer autonomous loops. In loop engineering, we move away from manual prompting and instead design systems that compose these primitives into a "minimal viable loop" [docs/primitives.md:89-91]().

A standard loop follows a predictable anatomy: it triggers on a **Schedule**, uses a **Triage Skill** to discover work, records its progress in **State**, isolates its environment via **Worktrees**, executes tasks using **Sub-agents** (Maker/Checker split), and interacts with external tools via **Plugins/Connectors** [docs/primitives.md:89-96]().

### From Natural Language to Code Entities

The following diagrams bridge conceptual loop design to the specific code symbols and commands found in the repository.

**Diagram: Anatomy of a Loop Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Schedule"]
        ["Intent/Skills"]
        ["Memory"]
        ["Execution"]
    end

    subgraph "Code Entity Space"
        ["Schedule"] --> ["/loop 1d"]
        ["Schedule"] --> ["scheduler_create"]
        ["Schedule"] --> ["hermes cron"]
        
        ["Intent/Skills"] --> ["SKILL.md"]
        ["Intent/Skills"] --> ["loop-triage"]
        
        ["Memory"] --> ["STATE.md"]
        ["Memory"] --> ["loop-run-log.md"]
        
        ["Execution"] --> ["isolation: worktree"]
        ["Execution"] --> ["Task tool"]
        ["Execution"] --> ["delegate_task"]
    end
```
Sources: [docs/primitives.md:5-86](), [docs/primitives-matrix.md:5-13](), [examples/grok/daily-triage.md:7-9](), [examples/hermes/daily-triage.md:3-5]()

**Diagram: Tool-Specific Primitive Implementation**
```mermaid
graph LR
    subgraph "Grok"
        G1["/loop"]
        G2[".grok/skills/"]
        G3["Task tool"]
    end

    subgraph "Hermes"
        H1["hermes cron"]
        H2[".hermes/skills/"]
        H3["delegate_task"]
    end

    subgraph "Common File Substrate"
        F1["STATE.md"]
        F2["SKILL.md"]
        F3["LOOP.md"]
    end

    G1 & H1 --> F3
    G2 & H2 --> F2
    G3 & H3 --> F1
```
Sources: [docs/primitives-matrix.md:7-13](), [examples/hermes/daily-triage.md:3-5](), [examples/grok/daily-triage.md:18-22]()

---

## 1. Scheduling & Automations
The **Schedule** is the "heartbeat" of the loop. Without a recurring trigger, an agent run is merely a one-off session [docs/primitives.md:7-8](). Scheduling can be time-based (e.g., every 5 minutes or daily) or event-driven (e.g., reacting to a CI failure or webhook) [docs/primitives-matrix.md:7](), [examples/hermes/daily-triage.md:99-102]().

Key implementations include:
*   **Grok:** `/loop [interval]` or `scheduler_create` for durable tasks [docs/primitives-matrix.md:7]().
*   **Claude Code:** `/loop` or cron-based hooks [docs/primitives-matrix.md:7]().
*   **Hermes:** `hermes cron create` with optional `--deliver` channels [examples/hermes/daily-triage.md:33-39]().

For details, see [Scheduling & Automations](#2.1).

## 2. Worktrees
**Worktrees** provide parallelism without "merge hell." By using `git worktree` or equivalent isolation, multiple agents can work on the same repository simultaneously without colliding in the same directory [docs/primitives.md:20-22](). 

In tools like Grok, this is often invoked by passing `isolation: "worktree"` to sub-agents [docs/primitives-matrix.md:9](). The loop is responsible for creating these isolated checkouts and cleaning them up once the task is merged or abandoned [docs/primitives.md:26-27]().

## 3. Skills
**Skills** represent the persistent memory of *intent*. A skill is typically defined in a `SKILL.md` file located in tool-specific directories like `.grok/skills/` or `.hermes/skills/` [docs/primitives-matrix.md:10](). 

Skills encode project conventions, build commands, and domain knowledge [docs/primitives.md:32-37](). Without them, a loop re-derives project context from scratch on every run, leading to "intent debt" [docs/primitives.md:39-40]().

For details, see [Skills & State](#2.2).

## 4. Plugins & Connectors (MCP)
**Connectors** allow the loop to reach beyond the local filesystem. Most modern loops utilize the **Model Context Protocol (MCP)** to interact with external services [docs/primitives.md:54-55]().

Common uses include:
*   Reading and updating **Linear** or **Jira** tickets [docs/primitives.md:48]().
*   Creating branches and PRs on **GitHub** [docs/primitives.md:51]().
*   Posting status updates to **Slack**, **Discord**, or **Feishu** [docs/primitives.md:49](), [examples/hermes/daily-triage.md:5-6]().

For details, see [Plugins & Connectors (MCP)](#2.4).

## 5. Sub-agents (Maker/Checker)
The **Maker/Checker split** is the primary safety mechanism for autonomous loops. The agent that writes the code (the Maker) is often a poor judge of its own work; therefore, a separate **Verifier** agent (the Checker) must approve the changes [docs/primitives.md:58-61]().

This is implemented using tools like the `Task` tool in Grok or `delegate_task` in Hermes [docs/primitives-matrix.md:12](), [examples/hermes/daily-triage.md:68-70]().

For details, see [Sub-agents & the Maker/Checker Split](#2.3).

## 6. State & Memory
**State** provides the durable memory that LLMs lack across sessions. Loops must read from and write to a persistent store—usually a `STATE.md` file—to track what was tried, what failed, and what is currently awaiting human intervention [docs/primitives.md:73-82]().

**Diagram: State Flow in a Triage Loop**
```mermaid
graph LR
    A["Triage Skill"] -->|Reads| B["Project Context"]
    A -->|Writes| C["STATE.md"]
    D["Implementer Agent"] -->|Reads| C
    D -->|Updates| C
    C -->|Report| E["Human Engineer"]
```
Sources: [docs/primitives.md:80-86](), [templates/SKILL.md.loop-triage:21-39](), [examples/grok/daily-triage.md:26-44]()

For details, see [Skills & State](#2.2).

---

### Primitive Capability Mapping

| Primitive | Grok Build TUI | Claude Code | Hermes Agent |
| :--- | :--- | :--- | :--- |
| **Scheduling** | `/loop`, `scheduler_create` | `/loop`, cron | `hermes cron` |
| **Worktrees** | `isolation: "worktree"` | `git worktree` | `git worktree` via `--workdir` |
| **Skills** | `.grok/skills/SKILL.md` | `.claude/skills/SKILL.md` | `.hermes/skills/SKILL.md` |
| **Connectors** | `CallMcpTool` | MCP Plugins | `hermes mcp` / Home Channels |
| **Sub-agents** | `Task` tool | `.claude/agents/` | `delegate_task` |
| **State** | `STATE.md` | `AGENTS.md` | `STATE.md` / `hermes memory` |

Sources: [docs/primitives-matrix.md:5-13](), [examples/hermes/daily-triage.md:3-5]()

---

# Page: Scheduling & Automations

# Scheduling & Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/README.md](examples/README.md)
- [examples/cursor/daily-triage.md](examples/cursor/daily-triage.md)
- [examples/github-actions/ci-sweeper.yml](examples/github-actions/ci-sweeper.yml)
- [examples/github-actions/daily-triage.yml](examples/github-actions/daily-triage.yml)
- [examples/github-actions/post-merge-cleanup.yml](examples/github-actions/post-merge-cleanup.yml)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [examples/windsurf/README.md](examples/windsurf/README.md)
- [examples/windsurf/daily-triage.md](examples/windsurf/daily-triage.md)

</details>



The **Scheduling & Automations** primitive serves as the "heartbeat" of a loop. It transforms a one-off agent interaction into a persistent, autonomous control system. Without a scheduler, an agent is merely a reactive tool; with one, it becomes a proactive system capable of monitoring state and executing recursive goals over time [docs/primitives-matrix.md:3-8]().

## Implementation Matrix

Scheduling is implemented differently across various tool surfaces, ranging from native TUI commands to cloud-based CI/CD workflows and local gateway crons.

| Tool | Implementation | Primary Mechanism |
| :--- | :--- | :--- |
| **Grok** | `/loop` command | Native background task scheduler with interval support [docs/primitives-matrix.md:7](). |
| **Claude Code** | `/loop` / cron | Scheduled tasks, cron, and hooks within the environment [docs/primitives-matrix.md:7](). |
| **Codex** | Automations Tab | Cloud-hosted project automations with defined cadence [docs/primitives-matrix.md:7](). |
| **Hermes** | `hermes cron` | Gateway-level SQLite-backed scheduler with channel delivery [examples/hermes/daily-triage.md:3-5](). |
| **GitHub Actions** | `schedule` / `on` | Event-driven or cron-based triggers for headless execution [examples/github-actions/daily-triage.yml:5-10](). |
| **OpenClaw** | `openclaw cron` | CLI-driven cron management with isolated sessions [docs/primitives-matrix.md:7](). |

Sources: [docs/primitives-matrix.md:5-13](), [examples/hermes/daily-triage.md:1-6](), [examples/github-actions/daily-triage.yml:1-11]()

## Cadence Options & Patterns

The frequency of a loop's execution determines its responsiveness and cost profile. The framework standardizes on four primary cadences:

### 1. High-Frequency (5m – 15m)
Used for reactive patterns like **CI Sweeper** or **PR Babysitter**. These loops monitor rapidly changing states (like CI logs) to provide immediate feedback [docs/primitives-matrix.md:21]().

### 2. Standard Triage (1h – 2h)
Ideal for active development periods where the loop acts on "obvious small wins" and keeps `STATE.md` fresh for the human team [examples/hermes/daily-triage.md:48-54]().

### 3. Daily (1d)
The canonical cadence for the **Daily Triage** pattern. Typically scheduled for morning hours (e.g., 08:00 UTC) to provide a summary of high-priority items [examples/github-actions/daily-triage.yml:8-9]().

### 4. Event-Driven
Triggered by specific system events rather than time.
- **Post-Merge:** Triggered on `push` to `main` [examples/github-actions/post-merge-cleanup.yml:5-7]().
- **Failure-Driven:** Triggered by `workflow_run` failure signals [examples/github-actions/ci-sweeper.yml:5-9]().
- **Webhook-Driven:** Triggered via `POST /hooks/agent` [examples/hermes/daily-triage.md:104-112]().

Sources: [docs/primitives-matrix.md:19-23](), [examples/hermes/daily-triage.md:45-54](), [examples/github-actions/daily-triage.yml:5-10](), [examples/github-actions/ci-sweeper.yml:1-9]()

## Data Flow: From Trigger to State Update

The following diagram illustrates how a scheduled event transitions from "Natural Language Intent" into "Code Execution" and finally into "Durable State."

**Loop Execution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Intent: 'Daily Triage'"] --> B["/loop 1d command"]
        A --> B2["hermes cron create"]
    end

    subgraph "Code Entity Space"
        B --> C["GitHub Actions Workflow / cron"]
        B2 --> C2["Hermes Gateway SQLite"]
        C --> D["Step: 'Run triage agent'"]
        C2 --> D2["hermes_cron_task"]
        D --> E["Skill: loop-triage (SKILL.md)"]
        D2 --> E
        E --> F["Agent Logic: Scan Issues/CI"]
        F --> G["File: STATE.md"]
    end

    subgraph "Persistence"
        G --> H["Durable State / Memory"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width: 2px
```
Sources: [examples/hermes/daily-triage.md:33-39](), [examples/github-actions/daily-triage.yml:43-48](), [docs/primitives-matrix.md:13](), [examples/cursor/daily-triage.md:34-43]()

## Durable vs. One-Shot Schedulers

A critical distinction in loop engineering is the durability of the scheduler itself.

*   **One-Shot:** A loop that terminates once its goal is reached (e.g., `/goal "Fix the lint error"`).
*   **Recurring (Ephemeral):** A loop running in a TUI session that stops if the session is killed.
*   **Durable:** A scheduler entry that survives restarts. In Hermes, this is managed by the gateway and persisted in SQLite [examples/hermes/daily-triage.md:3](). In GitHub Actions, the schedule is defined in YAML and persists in the repository infrastructure [examples/github-actions/daily-triage.yml:5-9]().

Sources: [docs/primitives-matrix.md:7-8](), [examples/hermes/daily-triage.md:3-5](), [examples/github-actions/daily-triage.yml:1-11]()

## The Run-Until-Done (/goal) Pattern

The `/goal` pattern is a specialized automation primitive where the loop does not run on a timer, but rather recurses until a specific condition is met [docs/primitives-matrix.md:8](). 

**Goal Execution Logic**
```mermaid
graph TD
    Start["Start /goal"] --> Execute["Implementer Agent: Action"]
    Execute --> Verify["Verifier Agent: Check Condition"]
    Verify -- "Condition NOT Met" --> Execute
    Verify -- "Condition Met" --> Success["Terminate & Update STATE.md"]
    Verify -- "Max Retries Exceeded" --> Escalate["ESCALATE_HUMAN"]

    subgraph "Entity Mapping"
        Execute["Skill: minimal-fix"]
        Verify["Skill: loop-verifier"]
        Escalate["State: STATE.md"]
    end
```
Sources: [docs/primitives-matrix.md:8](), [examples/hermes/daily-triage.md:83-89](), [examples/cursor/daily-triage.md:11-16]()

## Implementation Example: GitHub Actions CI Sweeper

The CI Sweeper pattern demonstrates event-driven automation. It listens for `workflow_run` failures and automatically prepares the environment for a fix agent.

[examples/github-actions/ci-sweeper.yml:1-43]()

1.  **Trigger:** Filters for `workflow_run` with status `failure` [examples/github-actions/ci-sweeper.yml:5-18]().
2.  **Context Gathering:** Extracts the failed workflow name and URL [examples/github-actions/ci-sweeper.yml:23-27]().
3.  **State Initialization:** Updates `ci-sweeper-state.md` to ensure the agent has a starting point [examples/github-actions/ci-sweeper.yml:29-38]().
4.  **Agent Invocation:** Hands off to the AI agent to classify the failure and attempt a fix [examples/github-actions/ci-sweeper.yml:40-43]().

Sources: [examples/github-actions/ci-sweeper.yml:1-43]()

---

# Page: Skills & State

# Skills & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [STATE.md](STATE.md)
- [docs/primitives.md](docs/primitives.md)
- [docs/safety.md](docs/safety.md)
- [examples/grok/daily-triage.md](examples/grok/daily-triage.md)
- [loop-run-log.md](loop-run-log.md)
- [resources/sources.md](resources/sources.md)
- [skills/loop-triage/SKILL.md](skills/loop-triage/SKILL.md)
- [skills/loop-verifier/SKILL.md](skills/loop-verifier/SKILL.md)
- [templates/SKILL.md.loop-constraints](templates/SKILL.md.loop-constraints)
- [templates/SKILL.md.loop-triage](templates/SKILL.md.loop-triage)
- [templates/loop-constraints.md](templates/loop-constraints.md)
- [tools/loop-audit/dist/auditor.d.ts](tools/loop-audit/dist/auditor.d.ts)

</details>



The Skills and State primitives provide the "Long-term Memory" and "Persistent Intent" of an autonomous loop. While a scheduler provides the heartbeat, Skills and State ensure the loop does not re-derive its purpose from scratch on every execution (Intent Debt) and maintains continuity across separate agent sessions [docs/primitives.md:71-74]().

## The Skills Primitive

A Skill is a unit of reusable intent and domain knowledge. It is typically authored as a `SKILL.md` file, often accompanied by scripts or configuration, that defines a specific capability the loop can invoke [docs/primitives.md:28-32]().

### Skill Placement & Tooling
To be discoverable by various agentic runners, skills are placed in tool-specific hidden directories within the repository:
- **Grok**: `.grok/skills/`
- **Claude Code**: `.claude/skills/`
- **Codex**: `.codex/skills/`

### The SKILL.md Contract
Every skill follows a structured markdown format that allows the LLM to understand its role, inputs, and required output format.
- **Name/Description**: Metadata for tool discovery [templates/SKILL.md.loop-triage:1-8]().
- **Context/Role**: Defines the persona (e.g., "Expert engineering triage agent") [templates/SKILL.md.loop-triage:12-12]().
- **Rules**: Strict constraints to prevent over-reach (e.g., "Never propose architectural overhauls during triage") [templates/SKILL.md.loop-triage:40-46]().

### Canonical Skills
The `loop-engineering` framework provides four fundamental skills:

| Skill | Role | Key Output / Contract |
| :--- | :--- | :--- |
| `loop-triage` | The "Eyes": Scans CI, issues, and commits. | Prioritized findings for `STATE.md` [templates/SKILL.md.loop-triage:21-39](). |
| `loop-verifier` | The "Checker": Independent judge of code changes. | `APPROVE`, `REJECT`, or `ESCALATE_HUMAN`. |
| `minimal-fix` | The "Hands": Drafts small, targeted bugfixes. | Minimal diff focused strictly on the reported issue [examples/grok/daily-triage.md:8-9](). |
| `loop-constraints` | The "Guardrail": Enforces binding safety rules. | Enforces path denylists and attempt limits [templates/SKILL.md.loop-constraints:9-17](). |
| `loop-budget` | The "Governor": Monitors token and run spend. | Enforces early-exit if daily caps are reached [templates/loop-constraints.md:28-30](). |

**Sources:** [docs/primitives.md:28-42](), [templates/SKILL.md.loop-triage:1-55](), [templates/SKILL.md.loop-constraints:1-49](), [docs/safety.md:98-101]().

---

## The State/Memory Primitive

State is the durable record of what a loop is doing, what it has tried, and what requires human attention. Without state, a loop is prone to failure modes like "Infinite Fix Loops" where it repeats the same failing action [docs/primitives.md:71-82]().

### STATE.md Conventions
The `STATE.md` file is the primary interface between the loop and the human.
- **High Priority**: Items the loop is actively working on or where it is blocked on a human [STATE.md:5-9]().
- **Watch List**: Items being monitored but not yet acted upon [STATE.md:11-16]().
- **Recent Noise**: Signals the loop has processed and dismissed to prevent re-processing [STATE.md:17-19]().

### Pattern-Specific State
While `STATE.md` is the default, specific patterns use specialized state files to prevent clutter. The `loop-audit` tool specifically checks for the presence of these files to determine loop readiness [tools/loop-audit/dist/auditor.d.ts:2-5]().

### Prune Discipline
To prevent "State Rot" and context window bloat, loops are instructed to prune state. For example, the `loop-run-log.md` requires pruning entries older than 30 days [loop-run-log.md:3-3]().

**Sources:** [docs/primitives.md:71-86](), [STATE.md:1-23](), [loop-run-log.md:1-26](), [tools/loop-audit/dist/auditor.d.ts:1-13]().

---

## Data Flow: From Signal to Action

The following diagram illustrates how Skills and State interact during a standard loop execution cycle (e.g., Daily Triage).

### Loop Execution Logic
"Natural Language Intent" is translated into "Code Entity Operations" through the interaction of the Scheduler, Skills, and State files.

```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["Goal: 'Triage issues and fix small bugs'"]
    end

    subgraph "Code Entity Space (Implementation)"
        B[".github/workflows/daily-triage.yml"]
        C["SKILL: loop-triage"]
        D["STATE.md"]
        E["SKILL: loop-constraints"]
        F["loop-constraints.md"]
        G["loop-run-log.md"]
    end

    A -->|"Invokes via /loop"| B
    B -->|"1. Load Constraints"| E
    E -->|"Reads Binding Rules"| F
    B -->|"2. Analyze Context"| C
    C -->|"Reads Signals"| D
    C -->|"Updates"| D
    B -->|"3. Log Activity"| G
```

**Sources:** [docs/primitives.md:87-98](), [examples/grok/daily-triage.md:7-15](), [templates/SKILL.md.loop-constraints:11-17](), [loop-run-log.md:22-24]().

---

## Implementation Detail: The Loop Constraints Guard

The `loop-constraints` skill is a critical safety primitive. It runs BEFORE triage or any action skill to ensure the agent adheres to project-specific safety boundaries [templates/SKILL.md.loop-constraints:3-5]().

### Constraint Enforcement Logic
The skill enforces binding rules defined in `loop-constraints.md`.

| Constraint Type | Action Taken |
| :--- | :--- |
| **Path Denylist** | Prevents editing of `.env`, `auth/`, `payments/`, or `secrets/` [templates/loop-constraints.md:13-14](). |
| **Attempt Limit** | Escalates to human after 3 failed fix attempts [templates/loop-constraints.md:20-21](). |
| **Budget Limit** | Switches to report-only mode if spend hits 80% of daily cap [templates/loop-constraints.md:28-28](). |
| **Kill Switch** | If `loop-pause-all` is active, the loop exits immediately [templates/SKILL.md.loop-constraints:15-15](). |

### Run Log Schema
At the end of every run, the loop appends a JSON entry to `loop-run-log.md` to maintain observability for the `loop-audit` and `loop-cost` tools [loop-run-log.md:7-18](), [tools/loop-audit/dist/auditor.d.ts:46-51]().

**Sources:** [templates/loop-constraints.md:1-30](), [templates/SKILL.md.loop-constraints:18-24](), [loop-run-log.md:7-18]().

---

## Bridging Natural Language to Code Entities

This diagram maps the abstract concepts of "Memory" and "Capability" to the specific files and functions found in the `loop-engineering` repository.

### Skill and State Mapping
```mermaid
graph LR
    subgraph "Skill Primitives (Capabilities)"
        direction TB
        S1["'Triage Eyes'"] -.->|Implemented by| C1["templates/SKILL.md.loop-triage"]
        S2["'Constraint Guard'"] -.->|Implemented by| C2["templates/SKILL.md.loop-constraints"]
        S3["'Independent Judge'"] -.->|Implemented by| C3["skills/loop-verifier/SKILL.md"]
    end

    subgraph "State Primitives (Memory)"
        direction TB
        M1["'Current Tasks'"] -.->|Stored in| D1["STATE.md"]
        M2["'Audit Signals'"] -.->|Analyzed by| D2["tools/loop-audit/dist/auditor.d.ts"]
        M3["'Binding Rules'"] -.->|Defined in| D3["templates/loop-constraints.md"]
    end

    C1 -->|Writes to| D1
    C2 -->|Reads| D3
    C3 -->|Validates and updates| D1
    D2 -->|Checks presence of| D1
```

**Sources:** [STATE.md:1-23](), [templates/loop-constraints.md:1-6](), [templates/SKILL.md.loop-triage:21-39](), [tools/loop-audit/dist/auditor.d.ts:1-20]().

---

# Page: Sub-agents & the Maker/Checker Split

# Sub-agents & the Maker/Checker Split

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [patterns/ci-sweeper.md](patterns/ci-sweeper.md)
- [skills/loop-triage/SKILL.md](skills/loop-triage/SKILL.md)
- [skills/loop-verifier/SKILL.md](skills/loop-verifier/SKILL.md)
- [templates/SKILL.md.loop-guard](templates/SKILL.md.loop-guard)
- [tools/loop-init/README.md](tools/loop-init/README.md)
- [tools/loop-init/test/cli.test.mjs](tools/loop-init/test/cli.test.mjs)

</details>



The Maker/Checker split is a foundational architectural pattern in loop engineering that prevents **Cognitive Surrender** and **Verifier Theater**. It mandates that the agent responsible for implementing a change (the Maker) must never be the same agent instance or role responsible for verifying that change (the Checker). By separating these concerns into discrete sub-agents with conflicting incentives, the system maintains a high bar for quality and safety.

## The Core Philosophy: Conflict by Design

In a manual prompting workflow, a single agent often writes code and then immediately claims it works. In a loop, this leads to "Verifier Theater," where the agent ignores its own mistakes to satisfy the goal [skills/loop-verifier/SKILL.md:44-46]().

The Maker/Checker pattern introduces structural conflict:
- **The Maker (Implementer):** Optimized for completion, speed, and solving the specific issue [skills/loop-verifier/SKILL.md:5-6]().
- **The Checker (Verifier):** Optimized for skepticism. Its default stance is `REJECT` until proven otherwise [skills/loop-verifier/SKILL.md:12-12]().

### Data Flow: Maker to Checker

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["User Intent / Issue / CI Failure"]
    end

    subgraph "Code Entity Space"
        Implementer["Implementer Sub-agent (minimal-fix)"]
        Verifier["Verifier Sub-agent (loop-verifier)"]
        Worktree["Git Worktree / Diff"]
        State["STATE.md / ci-sweeper-state.md"]
        Ledger["loop-ledger.json (Circuit Breaker)"]
        
        Intent --> Implementer
        Implementer -->|"Generates"| Worktree
        Worktree -->|"Input to"| Verifier
        Implementer -->|"Proposal Summary"| Verifier
        Verifier -->|"APPROVE / REJECT"| State
        Verifier -->|"failure/success"| Ledger
    end

    style Implementer stroke-dasharray: 5 5
    style Verifier stroke-width: 4px
```
**Sources:** [skills/loop-verifier/SKILL.md:14-19](), [patterns/ci-sweeper.md:43-54](), [templates/SKILL.md.loop-guard:67-70]()

---

## Configuring Sub-agents by Tool

Different agentic platforms implement sub-agents using different primitives. Loop engineering standardizes these through specific file paths and configurations.

### 1. Grok (Task Tool)
In Grok, sub-agents are typically invoked via the `Task` tool with `subagent_type` and `isolation: "worktree"` [docs/primitives-matrix.md:12-12](). The `loop-verifier` is placed in the `.grok/skills/` directory [tools/loop-init/test/cli.test.mjs:71-72]().

### 2. Claude Code (.claude/agents/)
Claude Code uses the `.claude/agents/` directory to define persistent sub-agent personas or "agent teams" [docs/primitives-matrix.md:12-12](). It supports `git worktree` isolation for sub-agents to ensure parallel execution safety [docs/primitives-matrix.md:9-9]().

### 3. Codex (.codex/agents/ TOML)
Codex defines sub-agents using TOML configuration in `.codex/agents/` [docs/primitives-matrix.md:12-12]().

### 4. Hermes Agent (Chained Cron / delegate_task)
Hermes implements the split using the `delegate_task` tool (role='leaf') or by chaining two cron jobs where the second job consumes the output of the first via `--context-from` [examples/hermes/daily-triage.md:68-79]().

| Tool | Sub-agent Configuration Path | Key Primitive |
| :--- | :--- | :--- |
| **Grok** | `.grok/skills/loop-verifier/` | `Task` tool + skill |
| **Claude Code** | `.claude/agents/` | Agent teams |
| **Codex** | `.codex/agents/` | TOML definitions |
| **Hermes** | `.hermes/skills/` | `delegate_task` / `hermes cron` |

**Sources:** [docs/primitives-matrix.md:9-12](), [tools/loop-init/test/cli.test.mjs:71-72](), [examples/hermes/daily-triage.md:118-124]()

---

## The loop-verifier SKILL.md Contract

The `loop-verifier` skill is a standardized contract that all checker agents must follow. It defines the inputs, checklist, and strictly typed output required for the loop to proceed.

### Implementation Logic

The verifier must perform a "Scope Check" to ensure the implementer didn't touch denylisted paths or unrelated files [skills/loop-verifier/SKILL.md:23-23](). It is strictly forbidden from trusting the implementer's report; it must execute the test commands itself [skills/loop-verifier/SKILL.md:46-46]().

### Output Schema
The verifier must return one of three statuses:
1.  **APPROVE**: All checks pass, evidence is provided.
2.  **REJECT**: Specific failures found; the implementer must try again.
3.  **ESCALATE_HUMAN**: The environment is broken, or the change is too high-risk for autonomous approval [skills/loop-verifier/SKILL.md:32-32]().

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Checker_Logic"
    
    state "Checker_Logic" as CL {
        "Verify_Scope" --> "Run_Tests"
        "Run_Tests" --> "Validate_Intent"
    }

    CL --> APPROVE : All Checks Pass
    CL --> REJECT : Test Fail / Scope Creep
    CL --> ESCALATE_HUMAN : Env Error / High Risk
```

**Sources:** [skills/loop-verifier/SKILL.md:21-28](), [skills/loop-verifier/SKILL.md:32-41]()

---

## Integration with Circuit Breakers

When a verifier issues a `REJECT` verdict, it is treated as a `failure` by the **Circuit Breaker** (loop-guard) [templates/SKILL.md.loop-guard:69-70](). 

The `loop-guard` skill wraps the Maker/Checker cycle:
1.  **Record**: Appends the verifier's outcome to `loop-ledger.json` [templates/SKILL.md.loop-guard:39-40]().
2.  **Check**: Runs `loop-context --check` to detect stagnation (e.g., 3x same error) [templates/SKILL.md.loop-guard:41-43]().
3.  **Escalate**: If the breaker trips (exit code 2), the loop stops and hands the human an `escalation.md` summary [templates/SKILL.md.loop-guard:53-54]().

**Sources:** [templates/SKILL.md.loop-guard:37-54](), [patterns/ci-sweeper.md:52-52]()

---

## Integration with AGENTS.md

For a loop to reach **Readiness Level L2 (Assisted)**, it requires a verifier and an `AGENTS.md` file that provides the "ground truth" for the checker [AGENTS.md:29-29]().

The `AGENTS.md` file acts as the manual for the sub-agents, defining:
- **Review norms**: Project-specific rules such as "Patterns must stay tool-agnostic" or "Never auto-merge changes to docs/" [AGENTS.md:19-24]().
- **Test commands**: The exact scripts the verifier must run to validate the work [AGENTS.md:32-39]().

### Example Readiness Graduation
A project moves from L1 to L2 by adding these entities via `loop-init`:
1.  `SKILL.md` for the `loop-verifier` [tools/loop-init/test/cli.test.mjs:72-72]().
2.  `AGENTS.md` containing repo-specific rules [tools/loop-init/test/cli.test.mjs:100-100]().
3.  `loop-guard` skill and `loop-ledger.json` for fix-capable patterns [tools/loop-init/README.md:34-38]().

**Sources:** [AGENTS.md:1-48](), [tools/loop-init/README.md:32-40](), [tools/loop-init/test/cli.test.mjs:126-135]()

---

# Page: Plugins & Connectors (MCP)

# Plugins & Connectors (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [examples/mcp/loop-engineering.mcp.json](examples/mcp/loop-engineering.mcp.json)
- [tools/mcp-server/README.md](tools/mcp-server/README.md)
- [tools/mcp-server/dist/index.d.ts](tools/mcp-server/dist/index.d.ts)
- [tools/mcp-server/dist/index.js](tools/mcp-server/dist/index.js)
- [tools/mcp-server/dist/resolver.d.ts](tools/mcp-server/dist/resolver.d.ts)
- [tools/mcp-server/dist/resolver.js](tools/mcp-server/dist/resolver.js)
- [tools/mcp-server/package-lock.json](tools/mcp-server/package-lock.json)
- [tools/mcp-server/package.json](tools/mcp-server/package.json)
- [tools/mcp-server/src/index.ts](tools/mcp-server/src/index.ts)
- [tools/mcp-server/src/resolver.ts](tools/mcp-server/src/resolver.ts)
- [tools/mcp-server/test/server.test.mjs](tools/mcp-server/test/server.test.mjs)

</details>



The Plugins & Connectors primitive provides the interface between an autonomous loop and external software systems. In the `loop-engineering` framework, this is primarily implemented using the **Model Context Protocol (MCP)**. The core philosophy is to grant loops the **minimum viable privilege** required to perform their role, shifting from "write access" to a "propose-and-verify" model.

The repository provides a dedicated runtime server, `loop-mcp-server`, which exposes the loop's own configuration and state as queryable resources for AI agents [tools/mcp-server/README.md:1-5]().

## Core Principles of MCP Integration

The integration of connectors follows three strict safety mandates:
1.  **Least-Privilege Scoping**: Connectors are restricted to specific resources (e.g., specific GitHub repos or Linear teams) and limited actions (e.g., `read` vs `write`).
2.  **The Safe-Write Pattern**: Loops generally do not mutate state directly. They propose changes (Draft PRs, comments, or ticket updates) for human approval.
3.  **Contextual Awareness**: Agents use MCP to pull project-specific knowledge (skills, state, and budgets) on-demand, reducing "prompt stuffing" [tools/mcp-server/README.md:5-6]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how a natural language intent is translated into specific MCP resource queries and tool calls using the `loop-mcp-server` architecture.

**Figure 1: MCP Runtime Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Prompt: 'Check budget and run triage'"]
    end

    subgraph "loop-mcp-server (Code Entity Space)"
        B["index.ts (MCP Protocol Handlers)"]
        C["resolver.ts (File System Logic)"]
        D["Resource: loop://budget"]
        E["Tool: loop_get_state"]
    end

    subgraph "Project Filesystem"
        F["loop-budget.md"]
        G["STATE.md"]
        H["patterns/registry.yaml"]
    end

    A --> B
    B -- "GET /budget" --> D
    B -- "Call loop_get_state" --> E
    D --> C
    E --> C
    C -- "readFileIfExists" --> F
    C -- "loadState" --> G
    C -- "loadRegistry" --> H
```
**Sources:** [tools/mcp-server/README.md:77-93](), [tools/mcp-server/src/resolver.ts:137-146](), [tools/mcp-server/dist/index.js:33-43]()

---

## The loop-mcp-server Tool

The `loop-mcp-server` is a reference implementation that allows agents to interact with the `loop-engineering` primitives via standard MCP clients (e.g., Claude Code, Grok, or Cursor) [tools/mcp-server/package.json:2-4]().

### Key Resources and URIs
The server exposes project metadata via a `loop://` URI scheme [tools/mcp-server/README.md:38-47]():

| URI | Description | Resolver Function |
| :--- | :--- | :--- |
| `loop://registry` | Machine-readable pattern registry | `loadRegistry()` |
| `loop://config` | `LOOP.md` configuration | `loadLoopConfig()` |
| `loop://budget` | `loop-budget.md` token caps | `loadBudget()` |
| `loop://skills/{name}` | Content of `SKILL.md` for a named skill | `loadSkill()` |
| `loop://state/{file}` | Current content of a state file | `loadState()` |

### Available Tools
The server provides specialized tools for pattern discovery and cost estimation [tools/mcp-server/dist/index.js:103-160]():
*   `loop_list_patterns`: Lists all patterns with goals and risk levels [tools/mcp-server/dist/index.js:104-121]().
*   `loop_recommend_pattern`: Recommends a pattern based on a natural language use case [tools/mcp-server/README.md:59-59]().
*   `loop_estimate_cost`: Estimates daily token costs for a pattern at different Readiness Levels (L1/L2/L3) [tools/mcp-server/README.md:60-60]().

**Sources:** [tools/mcp-server/src/resolver.ts:85-174](), [tools/mcp-server/dist/index.js:10-102]()

---

## The Safe-Write Pattern

The **Safe-Write Pattern** is the architectural standard for any loop that interacts with external state. It ensures that while a loop has the agency to discover and implement, the human retains the authority to execute.

### Implementation Logic
1.  **Discovery**: Use a read-only MCP or skill (e.g., `loop-triage`) to identify work [docs/primitives-matrix.md:7-7]().
2.  **Isolation**: Use the **Worktree** primitive to perform code changes in a safe environment [docs/primitives-matrix.md:9-9]().
3.  **Verification**: Invoke a verifier sub-agent (Maker/Checker split) to review the diff [docs/primitives-matrix.md:12-12]().
4.  **Proposal**: The loop produces a fenced patch block or opens a Draft PR, rather than merging [examples/hermes/daily-triage.md:72-79]().
5.  **Persistence**: Update `STATE.md` to record the outcome and prevent redundant runs [tools/mcp-server/src/resolver.ts:4-12]().

**Figure 2: Multi-Agent Safe-Write Flow**
```mermaid
sequenceDiagram
    participant A as Orchestrator (Cron/Loop)
    participant S as loop-mcp-server
    participant W as Worktree (Git)
    participant V as Verifier Sub-agent

    A->>S: Tool: loop_get_state("STATE.md")
    S-->>A: Current State Data
    A->>W: Apply minimal-fix diff
    A->>V: delegate_task("Verify this diff")
    V-->>A: APPROVE / REJECT
    A->>S: Tool: loop_list_state_files
    A->>A: Update STATE.md (Proposed Fix)
```
**Sources:** [docs/primitives-matrix.md:8-13](), [examples/hermes/daily-triage.md:81-89](), [tools/mcp-server/dist/index.js:131-142]()

---

## Example Connector Configurations

Different agent environments implement MCP and connectors with varying syntax, but the underlying capability remains the same [docs/primitives-matrix.md:11-11]().

### GitHub & Linear (Standard MCP)
Standard clients like **Claude Code** and **Grok** use `.mcp.json` to configure least-privilege access.
*   **GitHub**: Restricted to `pull_requests:write` for commenting and `contents:read` for context.
*   **Linear**: Scoped to specific teams for issue creation [tools/mcp-server/README.md:22-34]().

### Hermes Agent (Integrated)
**Hermes** ships with built-in channel connectors for delivery and notifications.
*   **Channels**: Feishu, Slack, Discord, Telegram, WhatsApp, SMS [examples/hermes/daily-triage.md:5-5]().
*   **Command**: `hermes cron create --deliver <channel>` to route triage summaries directly to humans [examples/hermes/daily-triage.md:59-65]().

### Opencode & OpenClaw
*   **Opencode**: Configures MCP servers in `opencode.json` [docs/primitives-matrix.md:11-11]().
*   **OpenClaw**: Uses channel plugins for Slack/Telegram and browser automation for web-based tools [docs/primitives-matrix.md:11-11]().

---

## Safety & Operational Guardrails

| Guardrail | Implementation |
| :--- | :--- |
| **Path Sanitization** | `assertSafeSegment()` in the MCP resolver prevents directory traversal attacks [tools/mcp-server/src/resolver.ts:15-19](). |
| **Read-Only Runtime** | The `loop-mcp-server` is explicitly read-only; it cannot modify project files [tools/mcp-server/README.md:93-93](). |
| **State Validation** | Only pre-defined state file candidates (e.g., `STATE.md`, `ci-sweeper-state.md`) can be read via MCP [tools/mcp-server/src/resolver.ts:4-12](). |
| **Token Budgeting** | Agents must query `loop://budget` to respect daily token caps before executing high-cost actions [tools/mcp-server/dist/index.js:33-43](). |

**Sources:** [tools/mcp-server/src/resolver.ts:144-146](), [tools/mcp-server/README.md:50-61](), [tools/mcp-server/package.json:45-49]()

---

# Page: Patterns

# Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pattern-picker.md](docs/pattern-picker.md)
- [patterns/README.md](patterns/README.md)
- [patterns/registry.schema.json](patterns/registry.schema.json)
- [patterns/registry.yaml](patterns/registry.yaml)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [starters/README.md](starters/README.md)
- [tools/loop-init/registry.yaml](tools/loop-init/registry.yaml)

</details>



This page provides an overview of the production-ready loop patterns available in the registry. These patterns are documented, reusable architectures designed to solve specific engineering bottlenecks using autonomous control systems [patterns/README.md:1-3]().

## The Pattern Registry

The registry contains seven core patterns, each categorized by risk, cadence, and required skills. These patterns are machine-readable and validated against a strict JSON schema [patterns/registry.schema.json:1-105]() to ensure consistency across the `loop-init`, `loop-audit`, and `loop-cost` tools.

| Pattern | Goal | Cadence | Risk | Starter Path |
|:---|:---|:---|:---|:---|
| **Daily Triage** | Morning scan of CI, issues, and commits | 1d–2h | Low | `starters/minimal-loop` |
| **Issue Triage** | Deduplicate and prioritize incoming issues | 2h–1d | Low | `starters/issue-triage` |
| **PR Babysitter** | Shepherd PRs through review, CI, and rebase | 5m–15m | Medium | `starters/pr-babysitter` |
| **CI Sweeper** | React to failing CI with minimal fixes | 5m–15m | Medium | `starters/ci-sweeper` |
| **Dependency Sweeper** | Patch-only updates for dependencies/CVEs | 6h–1d | Medium | `starters/dependency-sweeper` |
| **Post-Merge Cleanup** | Follow-up tech debt after merges | 1d–6h | Low | `starters/post-merge-cleanup` |
| **Changelog Drafter** | Draft release notes from merged PRs | 1d | Low | `starters/changelog-drafter` |

Sources: [patterns/README.md:15-23](), [patterns/registry.yaml:4-151](), [starters/README.md:10-34]()

## Pattern-Picker Decision Flow

Choosing the right pattern depends on the specific "pain point" your team is experiencing. The following flowchart maps symptoms to the appropriate pattern.

### Decision Flowchart: Symptom to Pattern
```mermaid
flowchart TD
    A["What hurts right now?"] --> B{"CI red?"}
    B -- "yes" --> C["CI Sweeper"]
    B -- "no" --> D{"PRs stalling?"}
    D -- "yes" --> E["PR Babysitter"]
    D -- "no" --> F{"Morning chaos or noisy issues?"}
    F -- "yes" --> G["Daily Triage + Issue Triage"]
    F -- "no" --> H{"Dependabot / CVE noise?"}
    H -- "yes" --> I["Dependency Sweeper"]
    H -- "no" --> J{"Merge debt / TODOs piling up?"}
    J -- "yes" --> K["Post-Merge Cleanup"]
    J -- "no" --> L{"Release notes / changelog stale?"}
    L -- "yes" --> M["Changelog Drafter"]
    L -- "no" --> N{"Tight token budget?"}
    N -- "yes" --> M
    N -- "no" --> G
```
Sources: [docs/pattern-picker.md:5-22]()

## Bridging Language to Code Entities

The following diagrams illustrate how abstract pattern concepts map to specific files, skill arrays, and registry IDs within the `loop-engineering` codebase.

### Entity Mapping: Pattern Definition to Registry
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["PR Babysitter"]
        P2["Daily Triage"]
    end

    subgraph "Code Entity Space (patterns/registry.yaml)"
        ID1["id: pr-babysitter"]
        ID2["id: daily-triage"]
        SK1["skills: [pr-review-triage, minimal-fix, rebase-and-clean]"]
        ST1["state: pr-babysitter-state.md"]
        CO1["tokens_action: 250000"]
    end

    P1 --> ID1
    P2 --> ID2
    ID1 --> SK1
    ID1 --> ST1
    ID1 --> CO1
```
Sources: [patterns/registry.yaml:5-46]()

### Entity Mapping: Initialization and Validation
The `loop-init` tool uses the `PATTERN_STARTERS` mapping to inject templates, while `validate-registry.mjs` ensures all files exist on disk.

```mermaid
graph TD
    subgraph "Registry Logic (scripts/validate-registry.mjs)"
        V1["validatePattern()"]
        V2["CADENCE_RE"]
        V3["VALID_TOOLS"]
    end

    subgraph "Initialization (tools/loop-init/)"
        I1["npx loop-init --pattern daily-triage"]
        I2["copyL2Templates()"]
        I3["PATTERN_STARTERS"]
    end

    subgraph "Filesystem Output"
        O1["loop-budget.md"]
        O2["loop-run-log.md"]
        O3["STATE.md"]
    end

    I1 --> I3
    I3 --> I2
    I2 --> O1
    I2 --> O2
    I2 --> O3
    V1 --> V2
    V1 --> V3
```
Sources: [scripts/validate-registry.mjs:14-60](), [patterns/README.md:30-31](), [docs/pattern-picker.md:30]()

## Multi-Loop Coordination Rules

When running multiple patterns in the same repository, coordination rules prevent resource contention and "agent wars."

| Combination | Rule |
|:---|:---|
| **CI Sweeper + PR Babysitter** | CI Sweeper owns failing checks; PR Babysitter does not re-fix the same branch in the same hour. |
| **Dependency Sweeper + CI Sweeper** | Pause Dependency Sweeper while CI is red on `main`. |
| **Post-Merge + PR Babysitter** | Post-Merge runs off-peak only to avoid worktree collisions. |
| **Daily Triage + Anything** | Daily Triage reports; action loops execute. Triage does not auto-fix in L1 mode. |

Sources: [docs/pattern-picker.md:53-61]()

## Implementation Path

The recommended path for any pattern is to start in **L1 (Report-Only)** mode for the first week. This allows the team to observe the loop's behavior without the risk of automated commits [patterns/README.md:33](), [docs/pattern-picker.md:65]().

1.  **Scaffold**: Use `loop-init` to generate the necessary files for your tool (Grok, Claude Code, etc.) [patterns/README.md:30]().
2.  **Estimate**: Use `loop-cost` to check if your cadence (e.g., 5m vs 1h) fits your token budget [docs/pattern-picker.md:29]().
3.  **Audit**: Run `loop-audit` to ensure the project meets readiness levels (L1–L3) [patterns/README.md:34]().

---

### Pattern Categories

For detailed implementation guides, required state schemas, and skill contracts, see the following child pages:

*   **[Triage Patterns: Daily Triage & Issue Triage](#3.1)**: Low-risk starters for morning reporting and issue queue health. Covers the `loop-triage` skill and `STATE.md` conventions.
*   **[Code-Change Patterns: CI Sweeper, PR Babysitter & Dependency Sweeper](#3.2)**: Action-oriented L2 patterns for automated fixes. Covers branch allowlists, attempt caps, and `minimal-fix` skills.
*   **[Maintenance Patterns: Post-Merge Cleanup & Changelog Drafter](#3.3)**: Background loops for tech debt reduction and release documentation. Covers `changelog-scan` and `post-merge-scan` skills.

---

# Page: Triage Patterns: Daily Triage & Issue Triage

# Triage Patterns: Daily Triage & Issue Triage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/loop-design-checklist.md](docs/loop-design-checklist.md)
- [docs/operating-loops.md](docs/operating-loops.md)
- [examples/claude-code/issue-triage.md](examples/claude-code/issue-triage.md)
- [examples/codex/issue-triage.md](examples/codex/issue-triage.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/grok/README.md](examples/grok/README.md)
- [examples/grok/issue-triage.md](examples/grok/issue-triage.md)
- [patterns/daily-triage.md](patterns/daily-triage.md)
- [patterns/post-merge-cleanup.md](patterns/post-merge-cleanup.md)
- [patterns/pr-babysitter.md](patterns/pr-babysitter.md)
- [starters/minimal-loop/LOOP.md](starters/minimal-loop/LOOP.md)
- [starters/minimal-loop/STATE.md.example](starters/minimal-loop/STATE.md.example)
- [stories/post-merge-cleanup-honest-win.md](stories/post-merge-cleanup-honest-win.md)

</details>



The Triage Patterns represent the entry point for Loop Engineering in any production codebase. These patterns focus on reducing **Comprehension Debt** by automating the discovery and prioritization of project signals (CI failures, issues, and PR activity) before attempting automated code changes.

## 1. Overview and Purpose

The primary goal of the **Daily Triage** pattern is to provide an actionable, prioritized picture of project health at the start of every active period [patterns/daily-triage.md:3-3](). By consolidating signals from disparate sources (CI, GitHub Issues, Linear, and Chat) into a single `STATE.md` file, the loop eliminates the need for manual "what's on fire?" checks [patterns/daily-triage.md:3-3]().

### Recommended Rollout: L1 Report-Only
For new implementations, the **"L1 Report-Only Week One"** recommendation is mandatory [patterns/daily-triage.md:12-12](). During this phase, the loop performs triage and updates state but is prohibited from taking any autonomous action. This allows the team to tune the `loop-triage` skill and verify that the loop's prioritization matches human judgment before enabling L2 (Assisted Fix) capabilities [patterns/daily-triage.md:67-67](), [examples/claude-code/issue-triage.md:8-8]().

### Cadence and Tier
*   **Recommended Cadence**: 1d (morning triage) or 2h (active sprint monitoring) [patterns/daily-triage.md:7-10]().
*   **Cost Tier**: Low (L1) to Moderate (L2) [patterns/daily-triage.md:114-114]().
*   **Suggested Daily Cap**: 100k tokens [patterns/daily-triage.md:114-114]().

---

## 2. Technical Implementation & Data Flow

The triage loop operates as a cyclic control system. It ingests environmental signals, compares them against the previous state, and produces an updated state file.

### Triage Logic Flow
The diagram below maps the natural language goals of triage to the specific code entities and files that execute them.

**Diagram: Triage Control Loop (Logic to Entity Mapping)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Goal: Identify what needs attention"]
        B["Goal: Record findings for humans"]
        C["Goal: Fix obvious small bugs"]
    end

    subgraph "Code Entity Space"
        D["loop-triage SKILL.md"]
        E["STATE.md"]
        F["minimal-fix SKILL.md"]
        G["loop-verifier SKILL.md"]
    end

    A -->|"Implements"| D
    B -->|"Persists to"| E
    C -->|"Executes via"| F
    F -->|"Validated by"| G
    
    D -.->|"Reads"| CI["CI Logs"]
    D -.->|"Reads"| Issues["GitHub/Linear Issues"]
    D -.->|"Updates"| E
```
**Sources**: [patterns/daily-triage.md:14-25](), [patterns/daily-triage.md:45-52](), [starters/minimal-loop/STATE.md.example:1-19]()

### Execution Cycle
1.  **Ingestion**: The `loop-triage` skill reads CI failures from the last 24h, open issues, and recent commits [patterns/daily-triage.md:48-48]().
2.  **State Synthesis**: The agent reads the existing `STATE.md` (or `issue-triage-state.md`) to avoid duplicating reports [patterns/daily-triage.md:48-48](), [examples/grok/issue-triage.md:8-8]().
3.  **Prioritization**: Items are categorized into `High Priority` (action required) or `Watch List` (stale items) [patterns/daily-triage.md:29-35]().
4.  **Action (L2 Only)**: If enabled, the loop opens a worktree and uses the `minimal-fix` skill to address obvious failures [patterns/daily-triage.md:50-50]().
5.  **Verification**: A separate `loop-verifier` agent confirms the fix addresses the specific failure without side effects [patterns/daily-triage.md:68-68]().

---

## 3. State Schema (STATE.md / issue-triage-state.md)

The state file serves as the "memory spine" of the loop. It must be updated every run to ensure continuity and prevent "loop amnesia" [patterns/daily-triage.md:40-44]().

### Standard Triage Schema
| Section | Content | Loop Responsibility |
| :--- | :--- | :--- |
| **Last run** | ISO Timestamp | Update every run [patterns/daily-triage.md:41-41]() |
| **High Priority** | CI Red, Blocked PRs | Append new findings; update status [patterns/daily-triage.md:29-31]() |
| **Watch List** | Stale PRs, Flaky tests | Monitor for activity; move to High if idle [patterns/daily-triage.md:33-35]() |
| **Recent Noise** | Ignored items | Record items skipped (e.g., Dependabot) [patterns/daily-triage.md:36-38]() |
| **Post-Run Critique** | False positives, friction | Record one adjustment for next run [patterns/daily-triage.md:53-63]() |

**Sources**: [patterns/daily-triage.md:24-43](), [starters/minimal-loop/STATE.md.example:1-19]()

---

## 4. Required Skills & Human Gates

### Required Skills
*   **`loop-triage`**: The core logic for signal ingestion and prioritization. It must not invent architectural work but focus on signal only [patterns/daily-triage.md:16-16](), [patterns/daily-triage.md:69-69]().
*   **`minimal-fix` (L2)**: Produces the smallest possible change to address a triage finding [patterns/daily-triage.md:17-17](), [patterns/pr-babysitter.md:16-16]().
*   **`loop-verifier` (L2)**: The "Checker" in the Maker/Checker split. It must confirm fix scope and tests [patterns/daily-triage.md:68-68](), [examples/claude-code/issue-triage.md:22-26]().

### Human Handoff Points (The "Safety Valve")
The loop is programmed to escalate to a human under the following conditions:
*   Design decisions or multi-file refactors [patterns/daily-triage.md:73-73]().
*   Failures touching security, auth, payments, or infrastructure [patterns/daily-triage.md:74-74]().
*   Items flagged "needs discussion" or "needs human" [patterns/daily-triage.md:75-75](), [examples/grok/issue-triage.md:11-11]().
*   Anything surfaced for 3+ days without resolution [patterns/daily-triage.md:76-76]().

**Sources**: [patterns/daily-triage.md:14-18](), [patterns/daily-triage.md:71-77](), [examples/grok/issue-triage.md:63-68]()

---

## 5. Tool-Specific Starters

The repository provides "copy-and-run" scaffolds for implementing triage across different tool surfaces.

### Implementation Mapping

**Diagram: Tool Surface to Code Asset Mapping**

```mermaid
graph LR
    subgraph "Tool Surface"
        Grok["Grok Build TUI"]
        Claude["Claude Code"]
        Codex["Codex Automations"]
        GHA["GitHub Actions"]
    end

    subgraph "Starter Assets"
        S1["starters/minimal-loop/"]
        S2["examples/claude-code/"]
        S3["examples/codex/"]
        S4["examples/github-actions/daily-triage.yml"]
    end

    Grok -->|"Uses"| S1
    Claude -->|"Uses"| S2
    Codex -->|"Uses"| S3
    GHA -->|"Uses"| S4

    S1 -->|".grok/skills/loop-triage/"| SK["SKILL.md"]
    S1 -->|"STATE.md.example"| ST["STATE.md"]
```
**Sources**: [examples/grok/README.md:7-10](), [examples/claude-code/issue-triage.md:11-20](), [examples/codex/issue-triage.md:5-16](), [examples/github-actions/README.md:25-30]()

### Example Invocations
*   **Grok**: `/loop 1d Run the loop-triage skill. Append high-priority items to STATE.md.` [patterns/daily-triage.md:82-83]()
*   **Claude Code**: `/loop 1d Run $loop-triage and update STATE.md. Do not auto-fix on first week — report only.` [patterns/daily-triage.md:87-88]()
*   **Codex**: Configured in the Automations tab with a daily prompt calling `$loop-triage` [patterns/daily-triage.md:90-91](), [examples/codex/issue-triage.md:18-32]().

---

## 6. Cost and Observability

Triage loops must implement cost observability via `loop-budget.md` and `loop-run-log.md` [starters/minimal-loop/LOOP.md:14-20]().

### Cost Profile
| Scenario | Estimated Tokens | Strategy |
| :--- | :--- | :--- |
| **No-op** | ~5k | Exit early if no new signals [patterns/daily-triage.md:110-110]() |
| **Full Triage (L1)** | ~50k | Scan CI, issues, and commits [patterns/daily-triage.md:111-111]() |
| **Assisted Fix (L2)** | ~200k | Worktree + Implementer + Verifier [patterns/daily-triage.md:112-112]() |

**Sources**: [patterns/daily-triage.md:106-118](), [docs/operating-loops.md:25-35]()

---

# Page: Code-Change Patterns: CI Sweeper, PR Babysitter & Dependency Sweeper

# Code-Change Patterns: CI Sweeper, PR Babysitter & Dependency Sweeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/opencode/ci-sweeper.md](examples/opencode/ci-sweeper.md)
- [examples/opencode/daily-triage.md](examples/opencode/daily-triage.md)
- [examples/opencode/pr-babysitter.md](examples/opencode/pr-babysitter.md)
- [patterns/ci-sweeper.md](patterns/ci-sweeper.md)
- [starters/ci-sweeper/README.md](starters/ci-sweeper/README.md)
- [starters/minimal-loop-opencode/opencode.json.example](starters/minimal-loop-opencode/opencode.json.example)
- [starters/pr-babysitter/README.md](starters/pr-babysitter/README.md)
- [templates/SKILL.md.loop-guard](templates/SKILL.md.loop-guard)
- [tools/loop-init/README.md](tools/loop-init/README.md)
- [tools/loop-init/test/cli.test.mjs](tools/loop-init/test/cli.test.mjs)

</details>



This page documents the three L2 (Action-Oriented) patterns within the `loop-engineering` framework that focus on automated code modification. Unlike L1 triage patterns which only report status, these patterns utilize the **Maker/Checker** split and a mechanical **Circuit Breaker** to safely propose or apply fixes to the codebase.

## 1. PR Babysitter

The **PR Babysitter** pattern is designed to reduce the "orchestration tax" of managing pull requests. It shepherds PRs through the lifecycle of review, CI verification, rebasing, and final merging while keeping the human in the judgment seat.

### Implementation & Data Flow
The loop operates on a high-frequency cadence (5–15 minutes) to maintain momentum during active development cycles [patterns/pr-babysitter.md:7-11](). It maintains state in `pr-babysitter-state.md` to track watched PRs and avoid redundant actions [patterns/pr-babysitter.md:21-33]().

**Typical Execution Cycle:**
1.  **Discovery**: Identify open PRs authored by the team [patterns/pr-babysitter.md:37-37]().
2.  **Triage**: Run the `pr-review-triage` skill to analyze CI status and reviewer comments [patterns/pr-babysitter.md:15-15](), [patterns/pr-babysitter.md:39-39]().
3.  **Action (L2)**:
    *   If CI is red: Spawn a sub-agent with `minimal-fix` to address the failure [patterns/pr-babysitter.md:40-40]().
    *   If comments are actionable: Propose minimal patches [patterns/pr-babysitter.md:41-41]().
4.  **Verification**: A separate verifier agent confirms the fix addresses the issue without touching unrelated files [patterns/pr-babysitter.md:49-53]().
5.  **Update**: Write concise status updates to the PR and the state file [patterns/pr-babysitter.md:44-44]().

### PR Babysitter Architecture
The following diagram illustrates the interaction between the TUI (Grok/Claude), the state file, and the Maker/Checker sub-agents.

**Diagram: PR Babysitter System Flow**
```mermaid
graph TD
    subgraph "Control Loop"
        S["Scheduler (5m)"] --> T["pr-review-triage Skill"]
        T --> State["pr-babysitter-state.md"]
    end

    subgraph "Execution (Maker/Checker)"
        State -->|CI Red| Maker["minimal-fix Skill"]
        Maker --> WT["Git Worktree"]
        WT --> Checker["loop-verifier Skill"]
    end

    Checker -->|Success| PR["GitHub PR Comment / Label"]
    Checker -->|Failure| State
    PR --> Human["Human Reviewer"]
```
Sources: [patterns/pr-babysitter.md:13-18](), [patterns/pr-babysitter.md:35-45](), [starters/pr-babysitter/README.md:27-32]()

---

## 2. Dependency Sweeper

The **Dependency Sweeper** automates the maintenance of the dependency surface. It focuses on applying safe, patch-only updates while escalating major version bumps or high-severity vulnerabilities to humans [patterns/dependency-sweeper.md:3-3]().

### Safety Guardrails
To prevent "Infinite Update Churn" or breaking production, the sweeper follows a strict escalation policy:
*   **Attempt Caps**: Limit automated attempts per package (e.g., 3 attempts) [patterns/dependency-sweeper.md:58-58](), [patterns/dependency-sweeper.md:83-83]().
*   **Denylist**: Packages related to `auth`, `payments`, or core infrastructure are excluded from auto-fix [patterns/dependency-sweeper.md:57-57]().
*   **Tiered Risk**: Patches are auto-fixed; minors are "cautious"; majors are "high-risk" (report only) [patterns/dependency-sweeper.md:39-42]().

### Key Entities
| Entity | Role | File Path |
| :--- | :--- | :--- |
| `dependency-triage` | Parses lockfiles/manifests and groups by risk | [patterns/dependency-sweeper.md:17-17]() |
| `dependency-sweeper-state.md` | Tracks in-flight updates and human overrides | [patterns/dependency-sweeper.md:23-32]() |
| `minimal-fix` | Applies version bumps and lockfile updates | [patterns/dependency-sweeper.md:18-18]() |
| `loop-verifier` | Executes `npm test` / `npm run build` in worktree | [patterns/dependency-sweeper.md:19-19]() |

**Diagram: Dependency Sweeper Logic**
```mermaid
flowchart LR
    Start["Scan Manifests"] --> Triage["dependency-triage"]
    Triage --> Risk{Risk Level?}
    
    Risk -- "Patch (Safe)" --> Maker["minimal-fix"]
    Maker --> Verify["loop-verifier"]
    Verify -- "Pass" --> PR["Open/Update PR"]
    
    Risk -- "Major / CVE" --> Escalate["Escalate to Human in State"]
    Verify -- "Fail" --> Escalate
    
    PR --> State["dependency-sweeper-state.md"]
    Escalate --> State
```
Sources: [patterns/dependency-sweeper.md:36-45](), [starters/dependency-sweeper/README.md:32-38]()

---

## 3. CI Sweeper

The **CI Sweeper** reacts to failing CI runs on the `main` branch or protected branches. It is a high-cost, high-cadence pattern designed to minimize the duration of "Red" states in the repository [patterns/ci-sweeper.md:3-3]().

### The Failure Story: "Why We Killed CI Sweeper"
In production, this pattern often faces the "Infinite Fix Loop" failure mode. If the `loop-verifier` is not identical to the CI environment, the loop may repeatedly apply "fixes" that pass locally but fail in CI, burning thousands of tokens [patterns/ci-sweeper.md:92-92]().

**Mitigations implemented in the starter:**
*   **Flake Policy**: If a test passes on retry without code changes, the loop is instructed to "Watch, do not auto-fix" [starters/ci-sweeper/README.md:25-27]().
*   **Attempt Limit**: The loop must escalate to a human after 3 failed attempts on the same failure [patterns/ci-sweeper.md:52-52](), [starters/ci-sweeper/README.md:22-22]().
*   **Worktree Isolation**: Every fix attempt must occur in a clean `git worktree` to prevent state pollution [patterns/ci-sweeper.md:49-49]().
*   **Circuit Breaker**: Uses the `loop-guard` skill to mechanically trip if the same error repeats [templates/SKILL.md.loop-guard:4-6]().

### Implementation Details
The pattern uses `ci-triage` to classify failures [patterns/ci-sweeper.md:16-16](). It relies on `ci-sweeper-state.md` to track history and prevent re-attacking escalated issues [patterns/ci-sweeper.md:23-23]().

**Cost Profile:**
*   **No-op (Green)**: ~5k tokens [patterns/ci-sweeper.md:101-101]().
*   **Triage Pass**: ~50k tokens [patterns/ci-sweeper.md:102-102]().
*   **Fix Attempt (L2)**: ~200k tokens [patterns/ci-sweeper.md:103-103]().

Sources: [patterns/ci-sweeper.md:1-118](), [starters/ci-sweeper/README.md:1-27]()

---

## 4. The Circuit Breaker (loop-guard)

L2 patterns use the `loop-guard` skill and `loop-ledger.json` to prevent token burn and infinite loops [tools/loop-init/README.md:34-36]().

### Logic Flow
1.  **Ledger Logging**: Each attempt (action, outcome, error) is recorded in `loop-ledger.json` [templates/SKILL.md.loop-guard:21-35]().
2.  **Validation**: Before each iteration, the loop runs `loop-context --check` [templates/SKILL.md.loop-guard:41-42]().
3.  **Tripping**: If the tool detects stagnation (3x same error) or too many failures, it exits with code 2 [templates/SKILL.md.loop-guard:47-49]().
4.  **Escalation**: On trip, it generates `escalation.md` for human intervention [templates/SKILL.md.loop-guard:53-54]().

**Diagram: Circuit Breaker Entity Mapping**
```mermaid
graph LR
    subgraph "Filesystem Space"
        L["loop-ledger.json"]
        S["STATE.md"]
        E["escalation.md"]
    end

    subgraph "Code Entity Space"
        LG["SKILL.md.loop-guard"]
        LC["loop-context --check"]
        LI["loop-init --pattern ci-sweeper"]
    end

    LI -->|Scaffolds| L
    LI -->|Scaffolds| LG
    LG -->|Appends| L
    LG -->|Invokes| LC
    LC -->|Reads| L
    LC -->|Trips| E
    E -->|Updates| S
```
Sources: [tools/loop-init/README.md:34-40](), [templates/SKILL.md.loop-guard:1-72](), [tools/loop-init/test/cli.test.mjs:126-138]()

---

## Comparison of Action-Oriented Patterns

| Feature | PR Babysitter | Dependency Sweeper | CI Sweeper |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Reduce PR idle time | Keep deps green/secure | Fix broken `main` |
| **Cadence** | 5m – 15m | 6h – 12h | 5m – 15m |
| **Risk Level** | Medium (Human merges) | Low (Patch) / High (Major) | High (Direct fixes) |
| **State File** | `pr-babysitter-state.md` | `dependency-sweeper-state.md` | `ci-sweeper-state.md` |
| **Core Skill** | `pr-review-triage` | `dependency-triage` | `ci-triage` |
| **Circuit Breaker** | Enabled (`loop-guard`) | Enabled (`loop-guard`) | Enabled (`loop-guard`) |

Sources: [patterns/pr-babysitter.md:1-100](), [patterns/dependency-sweeper.md:1-112](), [patterns/ci-sweeper.md:1-118](), [tools/loop-init/README.md:34-39]()

---

# Page: Maintenance Patterns: Post-Merge Cleanup & Changelog Drafter

# Maintenance Patterns: Post-Merge Cleanup & Changelog Drafter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [loop-budget.md](loop-budget.md)
- [patterns/changelog-drafter.md](patterns/changelog-drafter.md)
- [starters/changelog-drafter-opencode/AGENTS.md](starters/changelog-drafter-opencode/AGENTS.md)
- [starters/changelog-drafter/changelog-drafter-state.md.example](starters/changelog-drafter/changelog-drafter-state.md.example)
- [starters/post-merge-cleanup-opencode/AGENTS.md](starters/post-merge-cleanup-opencode/AGENTS.md)

</details>



Maintenance patterns are low-risk, high-ROI autonomous loops designed to manage the "aftermath" of code changes. Unlike high-cadence patterns like the CI Sweeper, maintenance loops typically run on off-peak schedules (daily or weekly) and focus on reducing tech debt and improving project communication.

## Post-Merge Cleanup

The **Post-Merge Cleanup** pattern addresses follow-up technical debt that is often deferred during the heat of a PR review. It operates on an off-peak cadence (e.g., nightly) to perform non-critical refinements such as updating documentation, cleaning up temporary test data, or refining types that were "good enough" to merge but don't meet long-term standards [starters/post-merge-cleanup-opencode/AGENTS.md:6-6]().

### Workflow and Cadence
This pattern follows an **L1 → L2** graduation path:
1.  **L1 (Report-only)**: The loop scans recent merges and identifies cleanup tasks in `post-merge-state.md` [starters/post-merge-cleanup-opencode/AGENTS.md:4-5]().
2.  **L2 (Action)**: The loop performs the cleanup (e.g., deleting merged branches, updating internal docs) and submits a PR for human approval. It is restricted to a maximum of 2 fix attempts per run to prevent token burn [starters/post-merge-cleanup-opencode/AGENTS.md:11-11]().

Sources: [starters/post-merge-cleanup-opencode/AGENTS.md:1-16]()

---

## Changelog Drafter

The **Changelog Drafter** pattern automates the discovery and categorization of changes to produce high-quality release notes. It eliminates "changelog amnesia" by scanning PRs, commits, and labels since the last release tag [patterns/changelog-drafter.md:1-3]().

### Data Flow: Scan to Draft
The process is split between two primary skills to ensure a clean separation between data gathering and creative synthesis.

#### 1. changelog-scan
This skill discovers recent activity. It extracts titles, labels, linked issues, and "breaking change" signals from merged PRs and direct commits [patterns/changelog-drafter.md:16-16]().
- **Inputs**: Last release tag or last run date retrieved from `changelog-drafter-state.md` [patterns/changelog-drafter.md:46-46]().
- **Outputs**: A structured list of items grouped by type (e.g., Features, Fixes, Breaking) [patterns/changelog-drafter.md:47-48]().

#### 2. draft-release-notes
This skill transforms the scan's structured output into user-facing Markdown [patterns/changelog-drafter.md:17-17]().
- **Structure**: Produces a polished draft with links, contributor credits, and upgrade notes [patterns/changelog-drafter.md:49-49]().
- **Rules**: Explicitly flags breaking changes and security items for human review [starters/changelog-drafter-opencode/AGENTS.md:10-10]().

### Logic Flow: Changelog Generation
The following diagram illustrates the transition from raw Git history to a polished draft.

**Changelog Drafter Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["'Draft release notes for last 7 days'"] --> B["Loop Controller"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> C["skill: changelog-scan"]
        C --> D["changelog-drafter-state.md"]
        C --> E["Git History / GitHub PR API"]
        
        E --> F["Structured Change List"]
        F --> G["skill: draft-release-notes"]
        
        G --> H["RELEASE_NOTES_DRAFT.md"]
        G --> I["loop-verifier"]
    end

    D -- "Provides Last Run / Last Release Tag" --> C
    I -- "APPROVE / REJECT / ESCALATE" --> H
    H -- "On Approval" --> J["CHANGELOG.md / GitHub Release"]
```
Sources: [patterns/changelog-drafter.md:16-18](), [patterns/changelog-drafter.md:44-54](), [starters/changelog-drafter-opencode/AGENTS.md:13-15]()

---

## State Management

Maintenance loops rely on a specific state file (e.g., `changelog-drafter-state.md`) to maintain continuity between runs and prevent duplicate reporting [patterns/changelog-drafter.md:22-22]().

### State Schema: changelog-drafter-state.md
| Field | Purpose |
| :--- | :--- |
| `Last run` | Timestamp to determine the "since" window for the next scan [patterns/changelog-drafter.md:29-29](). |
| `Last release tag` | The Git tag of the last published version (e.g., v2.14.0) [starters/changelog-drafter/changelog-drafter-state.md.example:4-4](). |
| `Pending Drafts` | Metadata about drafts currently awaiting human review, including item counts and draft location [patterns/changelog-drafter.md:32-36](). |
| `Post-Run Critique` | Records missed items, false positives, or grouping issues from the last run to improve future prompts [patterns/changelog-drafter.md:62-68](). |

Sources: [patterns/changelog-drafter.md:22-40](), [patterns/changelog-drafter.md:62-70](), [starters/changelog-drafter/changelog-drafter-state.md.example:1-26]()

---

## Implementation & Starters

The `starters/changelog-drafter/` and `starters/changelog-drafter-opencode/` directories provide the necessary scaffolding to deploy this pattern.

### Starter Assets
- **`AGENTS.md`**: Defines loop mode (L1 report-only for 1-2 weeks), safety rules (no auto-tagging), and verification requirements [starters/changelog-drafter-opencode/AGENTS.md:1-16]().
- **`changelog-drafter-state.md.example`**: A template for the state file including scan window notes (e.g., ignore Dependabot) [starters/changelog-drafter/changelog-drafter-state.md.example:1-26]().

### Tool Invocation
To initialize the loop, use the CLI:
`npx @cobusgreyling/loop-init . --pattern changelog-drafter`

**Grok / Claude Code Prompt Example**:
> `/loop 1d Run changelog-scan on merges since last tag or last state date. Produce a categorized draft in RELEASE_NOTES_DRAFT.md using draft-release-notes. Update changelog-drafter-state.md. Do not commit/publish without human approval.` [patterns/changelog-drafter.md:89-92]()

### System Interaction Diagram
This diagram shows how the `loop-engineering` primitives interact during a maintenance run.

**Maintenance Loop Interaction**
```mermaid
sequenceDiagram
    participant S as Scheduler (1d Cadence)
    participant L as Loop Controller
    participant St as changelog-drafter-state.md
    participant Sk as Skills (Scan & Draft)
    participant V as Verifier (Human/Sub-agent)

    S->>L: Trigger Run
    L->>St: Read "Last Run" and "Last Release Tag"
    St-->>L: v2.14.0, 2026-06-01
    L->>Sk: Execute changelog-scan(since: v2.14.0)
    Sk-->>L: List: 14 PRs, 3 Commits
    L->>Sk: Execute draft-release-notes(List)
    Sk->>L: RELEASE_NOTES_DRAFT.md
    L->>V: Request Review (Human Gate)
    V-->>L: APPROVED (via STATE.md update)
    L->>St: Update "Recently Published" & "Post-Run Critique"
```
Sources: [patterns/changelog-drafter.md:44-56](), [starters/changelog-drafter-opencode/AGENTS.md:3-16](), [starters/changelog-drafter/changelog-drafter-state.md.example:1-26]()

---

## Cost & Safety

Maintenance loops are among the most cost-effective patterns because they run at low frequency and focus on reporting.

- **Token Profile**: A typical "Scan + Draft + Verify" run consumes ~80k-100k tokens [patterns/changelog-drafter.md:122-124]().
- **Safety Guardrails**: The loop is prohibited from creating tags, GitHub releases, or updating `CHANGELOG.md` without explicit human approval [starters/changelog-drafter-opencode/AGENTS.md:9-9]().
- **Human Handoff**: Mandatory for any breaking change, security note, or major version bump [patterns/changelog-drafter.md:79-83]().

Sources: [patterns/changelog-drafter.md:118-125](), [starters/changelog-drafter-opencode/AGENTS.md:8-11](), [loop-budget.md:11-11]()

---

# Page: Starters & Examples

# Starters & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/cursor/daily-triage.md](examples/cursor/daily-triage.md)
- [examples/windsurf/README.md](examples/windsurf/README.md)
- [examples/windsurf/daily-triage.md](examples/windsurf/daily-triage.md)
- [patterns/README.md](patterns/README.md)
- [patterns/registry.yaml](patterns/registry.yaml)
- [starters/README.md](starters/README.md)

</details>



The `loop-engineering` repository provides a collection of ready-to-use scaffolds and cross-tool examples designed to accelerate the deployment of autonomous control loops. These resources bridge the gap between abstract patterns and concrete implementations in specific agent environments like Grok, Claude Code, and Codex.

## Starters: Copy-and-Run Scaffolds

The `starters/` directory contains "clone-and-run" scaffolds for various Readiness Levels (L1-L2). These are structured to be copied directly into a project root or initialized via the `loop-init` CLI tool [starters/README.md:1-8]().

### Minimal Loop Starters (L1)
The minimal starters focus on **Daily Triage**, the recommended entry point for any project. They establish a "report-only" (L1) cadence where the agent identifies issues and updates a `STATE.md` file without making code changes [starters/README.md:10-18]().

| Tool | Starter Directory | Key Components |
| :--- | :--- | :--- |
| **Grok** | `starters/minimal-loop/` | `.grok/skills/loop-triage`, `STATE.md`, `LOOP.md` |
| **Claude** | `starters/minimal-loop-claude/` | `.claude/skills/`, `.claude/agents/` |
| **Codex** | `starters/minimal-loop-codex/` | `.codex/skills/`, `.codex/agents/` |
| **Opencode** | `starters/minimal-loop-opencode/` | `skills/`, `AGENTS.md` |

### L2 Assisted Patterns
For teams ready to graduate to automated fixes, the repository provides starters for complex patterns. These include multi-tool skills and defined state schemas for tracking attempts and failures [starters/README.md:19-35]().

*   **PR Babysitter**: Automates PR triage and assisted fixes [starters/pr-babysitter/]() / [starters/pr-babysitter-opencode/]().
*   **CI Sweeper**: Reacts to CI failures with a defined "Flake Policy" [starters/ci-sweeper/]() / [starters/ci-sweeper-opencode/]().
*   **Dependency Sweeper**: Handles safe, patch-only updates [starters/dependency-sweeper/]().
*   **Post-Merge Cleanup**: Manages technical debt follow-ups [starters/post-merge-cleanup/]().
*   **Changelog Drafter**: Scans merged PRs to draft release notes [starters/changelog-drafter/]().

For details on how to use these scaffolds, see [Starters: Copy-and-Run Scaffolds](#4.1).

### From Natural Language Intent to Code Scaffolds
The following diagram illustrates how a user's intent to start a specific loop pattern maps to the files provided in the `starters/` directory.

**Intent-to-Scaffold Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'I want to triage issues daily'"]
        B["'I want to fix CI failures'"]
    end

    subgraph "Code Entity Space (starters/)"
        direction TB
        S1["minimal-loop/STATE.md"]
        S2["minimal-loop/.grok/skills/loop-triage/SKILL.md"]
        S3["ci-sweeper/ci-sweeper-state.md"]
        S4["ci-sweeper/.grok/skills/ci-triage/SKILL.md"]
    end

    A --> S1
    A --> S2
    B --> S3
    B --> S4
```
Sources: [starters/README.md:10-35](), [patterns/registry.yaml:26-67]()

---

## Examples by Tool

The `examples/` directory demonstrates how the same architectural patterns are implemented across different tool surfaces. While the core logic (skills and state schemas) remains consistent, the orchestration (scheduling and invocation) varies by tool [examples/README.md:1-3]().

### The Primitives Matrix
The `primitives-matrix.md` serves as the Rosetta Stone for tool-specific implementations, mapping capabilities like "Scheduling" or "Sub-agents" to specific tool commands like `/loop` (Grok/Claude) or "Automations" (Codex).

### Cross-Tool Coverage
The repository provides implementation examples for all major patterns across various surfaces, including IDE-based tools like Cursor and Windsurf [examples/README.md:5-15]().

| Pattern | Grok | Claude | Codex | Windsurf | Cursor | Opencode | GH Actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Daily Triage** | [grok/](./examples/grok/daily-triage.md) | [claude-code/](./examples/claude-code/daily-triage.md) | [codex/](./examples/codex/daily-triage.md) | [windsurf/](./examples/windsurf/daily-triage.md) | [cursor/](./examples/cursor/daily-triage.md) | [opencode/](./examples/opencode/daily-triage.md) | [github-actions/](./examples/github-actions/daily-triage.yml) |

For details on tool-specific configurations and the MCP cookbook, see [Examples by Tool: Grok, Claude Code, Codex, Opencode, OpenClaw & GitHub Actions](#4.2).

### Tool Surface Mapping
This diagram bridges the conceptual "Loop" to the specific code entities used to invoke them across different platforms.

**Tool Invocation Mapping**
```mermaid
graph LR
    subgraph "Logical Loop"
        L["Daily Triage Pattern"]
    end

    subgraph "Tool Surface (Code Entities)"
        G["Grok/Claude: /loop 1d"]
        X["Codex: Automations Tab"]
        W["Windsurf: .windsurf/workflows/daily-triage.md"]
        C["Cursor: .cursor/rules/loop-triage/"]
        A["GHA: .github/workflows/daily-triage.yml"]
    end

    L --> G
    L --> X
    L --> W
    L --> C
    L --> A
```
Sources: [examples/README.md:21-29](), [examples/windsurf/daily-triage.md:5-11](), [examples/cursor/daily-triage.md:5-12]()

---

## Usage Workflow

The recommended path for utilizing these resources involves a three-step process:

1.  **Initialize**: Use `loop-init` to scaffold a pattern [starters/README.md:3-8]().
    ```bash
    npx @cobusgreyling/loop-init . --pattern daily-triage --tool grok
    ```
2.  **Audit**: Run `loop-audit` to ensure the project meets the readiness criteria for that pattern [starters/README.md:39-41]().
    ```bash
    npx @cobusgreyling/loop-audit . --suggest
    ```
3.  **Learn**: Reference the `patterns/` directory to understand the goals and risks associated with specific patterns [patterns/README.md:1-24]().

Sources: [starters/README.md:1-42](), [examples/README.md:1-42](), [patterns/README.md:1-37](), [patterns/registry.yaml:1-151]()

---

# Page: Starters: Copy-and-Run Scaffolds

# Starters: Copy-and-Run Scaffolds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/loop-design-checklist.md](docs/loop-design-checklist.md)
- [docs/operating-loops.md](docs/operating-loops.md)
- [patterns/post-merge-cleanup.md](patterns/post-merge-cleanup.md)
- [starters/changelog-drafter-opencode/AGENTS.md](starters/changelog-drafter-opencode/AGENTS.md)
- [starters/ci-sweeper-opencode/AGENTS.md](starters/ci-sweeper-opencode/AGENTS.md)
- [starters/ci-sweeper/README.md](starters/ci-sweeper/README.md)
- [starters/dependency-sweeper-opencode/AGENTS.md](starters/dependency-sweeper-opencode/AGENTS.md)
- [starters/issue-triage-opencode/AGENTS.md](starters/issue-triage-opencode/AGENTS.md)
- [starters/minimal-loop/LOOP.md](starters/minimal-loop/LOOP.md)
- [starters/post-merge-cleanup-opencode/AGENTS.md](starters/post-merge-cleanup-opencode/AGENTS.md)
- [starters/pr-babysitter-opencode/AGENTS.md](starters/pr-babysitter-opencode/AGENTS.md)
- [starters/pr-babysitter/README.md](starters/pr-babysitter/README.md)

</details>



The `starters/` directory provides pre-configured, production-ready directory structures and configuration files designed to bootstrap loop engineering patterns. These scaffolds bridge the gap between abstract patterns and tool-specific implementations (Grok, Claude Code, Codex, and Opencode), ensuring that a new loop begins with the necessary state files, skills, and observability hooks required to reach Level 1 (L1) or Level 2 (L2) readiness.

## Starter Structure & Contents

Each starter contains the minimum viable primitives to operate a specific pattern. While the file paths vary by tool (e.g., `.grok/skills/` vs `AGENTS.md` in Opencode), the logical components remain consistent across all scaffolds.

### Core Components
*   **`LOOP.md`**: The team-facing configuration document. It defines the loop's cadence, status (e.g., "L1 report-only"), and human gates [starters/minimal-loop/LOOP.md:1-25]().
*   **State Files**: Pattern-specific Markdown files (e.g., `STATE.md`, `ci-sweeper-state.md`) that serve as the loop's memory and tracking mechanism [starters/ci-sweeper-opencode/AGENTS.md:5-5](), [starters/pr-babysitter-opencode/AGENTS.md:5-5]().
*   **Skills/Agents**: Tool-specific prompt definitions for triage and actions. In Opencode variants, these are consolidated into `AGENTS.md` with explicit sections for Loop Mode, Safety, and Verification [starters/ci-sweeper-opencode/AGENTS.md:1-18]().
*   **README.md**: Setup instructions and tool-specific start commands [starters/pr-babysitter/README.md:1-36]().

### Starter Catalog

| Starter | Primary Pattern | Default Readiness | Key Primitives Included |
| :--- | :--- | :--- | :--- |
| `minimal-loop` | Daily Triage | L1 (Report-only) | `loop-triage`, `LOOP.md` |
| `pr-babysitter` | PR Babysitter | L2 (Assisted) | `pr-review-triage`, `minimal-fix`, `loop-verifier` |
| `ci-sweeper` | CI Sweeper | L2 (Assisted) | `ci-triage`, `minimal-fix`, `loop-verifier` |
| `dependency-sweeper` | Dependency Sweeper | L2 (Assisted) | `dependency-triage`, `loop-verifier` |
| `post-merge-cleanup` | Post-Merge Cleanup | L2 (Assisted) | `post-merge-scan`, `minimal-fix` |
| `changelog-drafter` | Changelog Drafter | L1 (Report-only) | `changelog-scan`, `draft-release-notes` |

**Sources:** [starters/minimal-loop/LOOP.md:1-25](), [starters/pr-babysitter/README.md:1-36](), [starters/ci-sweeper/README.md:1-27](), [starters/ci-sweeper-opencode/AGENTS.md:1-18]().

---

## Automation with `loop-init`

The `loop-init` CLI tool automates the selection and deployment of these starters. It maps a high-level `Pattern` and `Tool` choice to the correct directory in `starters/` and injects necessary L2 templates.

### Scaffolding Logic
When `loop-init` runs, it performs the following steps:
1.  **Starter Selection**: Maps the requested pattern to a base directory via `PATTERN_STARTERS` [tools/loop-init/src/cli.ts:22-30]().
2.  **Tool Adaptation**: Appends a suffix (e.g., `-claude`, `-codex`, or `-opencode`) to find tool-specific variants [tools/loop-init/src/cli.ts:32-36]().
3.  **L2 Template Injection**: If the pattern is an L2 action pattern, it automatically copies `SKILL.md.minimal-fix` and `SKILL.md.verifier` from the global `templates/` directory [tools/loop-init/src/cli.ts:167-181]().
4.  **Observability Scaffolding**: Generates a `loop-budget.md` file populated with hardcoded limits from `PATTERN_BUDGET` and a `loop-run-log.md` for execution history [tools/loop-init/src/cli.ts:58-69](), [tools/loop-init/src/cli.ts:189-211]().

### Data Flow: Pattern to Filesystem
The following diagram illustrates how `loop-init` transforms a user request into a concrete project structure.

**`loop-init` Implementation Flow**
```mermaid
graph TD
    User["User Input (--pattern, --tool)"] --> Parser["parseArgs()"]
    Parser --> Resolver["resolveBundledOrMonorepo()"]
    Resolver --> CopyBase["copyDir(starters/pattern-tool)"]
    
    subgraph "Template Injection"
        L2Check{"is L2 Pattern?"}
        FixTemplate["SKILL.md.minimal-fix"]
        VerifyTemplate["SKILL.md.verifier"]
    end
    
    CopyBase --> L2Check
    L2Check -- "Yes" --> FixTemplate
    L2Check -- "Yes" --> VerifyTemplate
    
    subgraph "Observability Generation"
        Budget["buildLoopBudgetMd()"]
        RunLog["loop-run-log.md"]
    end
    
    VerifyTemplate --> Budget
    Budget --> RunLog
    RunLog --> Final[".grok/ .claude/ .codex/ AGENTS.md"]
```
**Sources:** [tools/loop-init/src/cli.ts:71-87](), [tools/loop-init/src/cli.ts:110-114](), [tools/loop-init/src/cli.ts:167-181](), [docs/operating-loops.md:11-12]().

---

## Starter Internals: L1 vs L2

The starters are differentiated by their inclusion of "Maker" and "Checker" primitives and their safety constraints.

### L1 (Minimal) Starters
Designed for the first 1-2 weeks of operation. These starters include only the triage skill and a state file.
*   **Implementation**: `minimal-loop` (Grok), `minimal-loop-claude`, `minimal-loop-codex`, `issue-triage-opencode`.
*   **Goal**: Populate `STATE.md` with findings without modifying code [starters/minimal-loop/README.md:3-22](), [starters/issue-triage-opencode/AGENTS.md:4-6]().

### L2 (Action) Starters
Designed for loops that have graduated to making automated changes. These include the "Maker/Checker Split."
*   **Maker**: The `minimal-fix` skill provides the instructions for performing the smallest possible code change [tools/loop-init/src/cli.ts:176]().
*   **Checker**: The `loop-verifier` agent or skill provides independent verification. In Opencode starters, this is codified as a requirement to run tests after the implementer [starters/ci-sweeper-opencode/AGENTS.md:14-18](), [starters/dependency-sweeper-opencode/AGENTS.md:13-16]().

**Entity Mapping: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Triage["'Triage failures'"]
        Fix["'Fix the code'"]
        Verify["'Check the fix'"]
        Safety["'Stay in budget'"]
    end

    subgraph "Code Entity Space"
        TriageSkill[".grok/skills/loop-triage/SKILL.md"]
        FixSkill["templates/SKILL.md.minimal-fix"]
        VerifierAgent["starters/ci-sweeper-opencode/AGENTS.md"]
        BudgetSkill["loop-budget.md"]
    end

    Triage --> TriageSkill
    Fix --> FixSkill
    Verify --> VerifierAgent
    Safety --> BudgetSkill
```
**Sources:** [tools/loop-init/src/cli.ts:116-133](), [starters/ci-sweeper-opencode/AGENTS.md:1-18](), [starters/minimal-loop/LOOP.md:14-20](), [docs/operating-loops.md:39-44]().

---

## Tool-Specific Implementation Details

### Opencode Variants
The `*-opencode` starters (e.g., `ci-sweeper-opencode`) use a simplified `AGENTS.md` structure instead of nested skill directories. They explicitly define "Loop Mode" (L1 vs L2), "Safety" (worktree usage, denylists, attempt caps), and "Verification" (test requirements) in a single document [starters/ci-sweeper-opencode/AGENTS.md:1-18](), [starters/dependency-sweeper-opencode/AGENTS.md:1-16]().

### Grok (Build TUI)
Grok starters rely on the `.grok/skills/` directory. Each skill is a folder containing a `SKILL.md` file. `loop-init` creates these directories recursively [tools/loop-init/src/cli.ts:125-133]().

### Claude Code
Claude Code starters use `.claude/skills/` for tool definitions and `.claude/agents/` for sub-agent definitions. The `loop-verifier` for Claude is scaffolded as a markdown agent file at `.claude/agents/loop-verifier.md` [tools/loop-init/src/cli.ts:143]().

### Codex
Codex uses a TOML-based configuration. `loop-init` implements a custom writer that wraps `SKILL.md.verifier` content into a `verifier.toml` structure including `[system_prompt]` and `content` keys [tools/loop-init/src/cli.ts:149-161]().

**Sources:** [tools/loop-init/src/cli.ts:125-130](), [tools/loop-init/src/cli.ts:141-147](), [tools/loop-init/src/cli.ts:149-161](), [starters/changelog-drafter-opencode/AGENTS.md:1-16]().

---

# Page: Examples by Tool: Grok, Claude Code, Codex, Opencode, OpenClaw & GitHub Actions

# Examples by Tool: Grok, Claude Code, Codex, Opencode, OpenClaw & GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/README.md](examples/README.md)
- [examples/claude-code/constraints.md](examples/claude-code/constraints.md)
- [examples/claude-code/issue-triage.md](examples/claude-code/issue-triage.md)
- [examples/codex/constraints.md](examples/codex/constraints.md)
- [examples/codex/issue-triage.md](examples/codex/issue-triage.md)
- [examples/cursor/daily-triage.md](examples/cursor/daily-triage.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/github-actions/ci-sweeper.yml](examples/github-actions/ci-sweeper.yml)
- [examples/github-actions/daily-triage.yml](examples/github-actions/daily-triage.yml)
- [examples/github-actions/post-merge-cleanup.yml](examples/github-actions/post-merge-cleanup.yml)
- [examples/grok/README.md](examples/grok/README.md)
- [examples/grok/constraints.md](examples/grok/constraints.md)
- [examples/grok/issue-triage.md](examples/grok/issue-triage.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [examples/openclaw/README.md](examples/openclaw/README.md)
- [examples/openclaw/daily-triage.md](examples/openclaw/daily-triage.md)
- [examples/opencode/ci-sweeper.md](examples/opencode/ci-sweeper.md)
- [examples/opencode/daily-triage.md](examples/opencode/daily-triage.md)
- [examples/opencode/pr-babysitter.md](examples/opencode/pr-babysitter.md)
- [examples/windsurf/README.md](examples/windsurf/README.md)
- [examples/windsurf/daily-triage.md](examples/windsurf/daily-triage.md)
- [starters/minimal-loop-opencode/opencode.json.example](starters/minimal-loop-opencode/opencode.json.example)
- [stories/post-merge-cleanup-honest-win.md](stories/post-merge-cleanup-honest-win.md)

</details>



This page documents the `examples/` directory, showcasing how the same loop patterns are implemented across a diverse range of tool surfaces including Grok, Claude Code, Codex, Opencode, OpenClaw, Cursor, Windsurf, Hermes, and GitHub Actions. It provides a mapping of capabilities (primitives), tool-specific invocation syntax, and a cookbook for Model Context Protocol (MCP) connectors. This is the primary reference for teams selecting a tool or migrating an existing loop between execution environments.

## Primitives & Capability Matrix

While the core logic of a loop (Skills and State) remains tool-agnostic, the implementation of primitives like Scheduling and Sub-agents varies by platform. The `primitives-matrix.md` serves as the Rosetta Stone for these implementations [docs/primitives-matrix.md:1-25]().

| Primitive | Grok | Claude Code | Codex | Opencode | Hermes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Scheduling** | `/loop` command | `/loop` cron | Automations tab | OS Cron / Systemd | `hermes cron` |
| **Worktrees** | `isolation: worktree` | `git worktree` | Built-in thread | `git worktree` | `git worktree` |
| **Sub-agents** | `Task` tool | `.claude/agents/` | `.codex/agents/` | `opencode agent` | `delegate_task` |
| **State** | `STATE.md` | `STATE.md` | `STATE.md` | `STATE.md` | `STATE.md` |

### Data Flow: Tool-Agnostic State Management

The following diagram illustrates how different tool surfaces interact with the shared "Code Entity Space" (specifically the state files and skills).

**Tool-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        G["Grok /loop"]
        C["Claude /loop"]
        X["Codex Automation"]
        GHA["GHA Workflow"]
        OP["Opencode run"]
        HE["Hermes cron"]
    end

    subgraph "Code Entity Space (Implementation)"
        S["STATE.md"]
        SK["SKILL.md"]
        LOG["loop-run-log.md"]
        CON["loop-constraints.md"]
    end

    G -->|Updates| S
    C -->|Updates| S
    X -->|Updates| S
    GHA -->|Triggers Agent to Update| S
    OP -->|Reads/Writes| S
    HE -->|Reads/Writes| S
    
    G -->|Executes| SK
    C -->|Executes| SK
    X -->|Executes| SK
    OP -->|Executes| SK
    
    G -->|Enforces| CON
    C -->|Enforces| CON
    X -->|Enforces| CON
    HE -->|Pins workdir with| CON
```
Sources: [docs/primitives-matrix.md:5-13](), [examples/hermes/daily-triage.md:33-39](), [examples/opencode/daily-triage.md:21-25](), [examples/grok/constraints.md:1-20]()

---

## Tool-Specific Implementation Examples

### 1. Grok Build TUI
Grok utilizes a native `/loop` primitive for background task execution. It supports persistent objectives across turns via the `/goal` command [docs/primitives-matrix.md:8]().

*   **Daily Triage:** `/loop 1d Run loop-triage and update STATE.md` [examples/grok/README.md:15]()
*   **Constraints:** Use `/constraints <rule>` to append to `loop-constraints.md`, which is read by the `loop-constraints` skill [examples/grok/constraints.md:9-12]().

### 2. Opencode (Headless / CLI)
Opencode is designed for environments where a TUI is not desired. It uses `opencode run` invoked by system schedulers [examples/opencode/daily-triage.md:3]().

*   **Maker/Checker Split:** Implemented by defining named agents in `opencode.json` (e.g., `implementer` and `verifier`) and invoking them sequentially [examples/opencode/daily-triage.md:78-95]().
*   **Isolation:** Explicitly uses `git worktree add` before running the implementer agent with the `--dir` flag [examples/opencode/daily-triage.md:40-46]().

### 3. Hermes Agent
Hermes integrates all six primitives into a single binary, specializing in **channel delivery** (Slack, Discord, etc.) [examples/hermes/daily-triage.md:3-5]().

*   **Chained Jobs:** Uses `--context-from` to inject the stdout of a triage job into a downstream fixer job [examples/hermes/daily-triage.md:91-97]().
*   **Safety:** Defaults to `--deliver local` to prevent polluting chat history during the initial "report-only" week [examples/hermes/daily-triage.md:128-131]().

### 4. GitHub Actions (Orchestration)
GitHub Actions serve as event-driven or scheduled triggers. These workflows typically gather context and then delegate reasoning to an agent harness.

**GHA Loop Invocation Architecture**
```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        TR["on: schedule / workflow_run"]
        CTX["Gather Context (gh api)"]
        ST["Update STATE.md"]
        INV["Invoke Agent Step"]
    end

    subgraph "Agent Harness"
        CLI["Opencode CLI / API"]
        EXT["External Grok/Claude"]
    end

    TR --> CTX
    CTX --> ST
    ST --> INV
    INV -.->|Delegate| CLI
    INV -.->|repository_dispatch| EXT
```

*   **Daily Triage:** Runs at 08:00 UTC Mon–Fri [examples/github-actions/daily-triage.yml:9]().
*   **CI Sweeper:** Triggered on `workflow_run` completion with a `failure` status [examples/github-actions/ci-sweeper.yml:6-18]().

### 5. Editor-Based Agents (Cursor & Windsurf)
These tools rely on manual invocation or external triggers as they lack native background schedulers.

*   **Cursor:** Uses `Cloud Automations` for cron-like behavior or manual Agent chat prompts that reference `SKILL.md` in `.cursor/skills/` [examples/cursor/daily-triage.md:5-30]().
*   **Windsurf:** Uses **Cascade Workflows** defined in `.windsurf/workflows/`. These are manual `/workflow-name` triggers [examples/windsurf/daily-triage.md:5-22]().

---

## MCP / Connectors Cookbook

The Model Context Protocol (MCP) allows loops to reach into real-world tools. The reference server provided in `tools/mcp-server/` exposes the repository's own patterns, skills, and state as queryable resources [docs/primitives-matrix.md:15]().

### Recommended Scopes

| Connector | Typical Use | Recommended Scope |
| :--- | :--- | :--- |
| **GitHub** | Discover PRs/issues | `contents: read`, `pull_requests: write` |
| **Slack** | Delivery/Triage | Read-only on specific channels |
| **Browser** | Automation | Restricted to internal dev URLs |

### Safe Write Pattern
For any mutating action (L2+ patterns), the **Safe Propose Flow** is required:
1. Loop opens a PR, draft, or comment.
2. A human merges or approves the action.
3. Sub-agents use `isolation: "worktree"` to ensure they do not contaminate the main branch until verified [docs/primitives-matrix.md:9]().

Sources: [docs/primitives-matrix.md:1-25](), [examples/README.md:1-30](), [examples/hermes/daily-triage.md:1-157](), [examples/opencode/daily-triage.md:1-143](), [examples/cursor/daily-triage.md:1-48](), [examples/windsurf/daily-triage.md:1-48](), [examples/grok/constraints.md:1-33](), [examples/github-actions/daily-triage.yml:1-54](), [starters/minimal-loop-opencode/opencode.json.example:1-35]()

---

# Page: CLI Tooling

# CLI Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [tools/loop-audit/CHANGELOG.md](tools/loop-audit/CHANGELOG.md)
- [tools/loop-audit/README.md](tools/loop-audit/README.md)
- [tools/loop-audit/package-lock.json](tools/loop-audit/package-lock.json)
- [tools/loop-audit/package.json](tools/loop-audit/package.json)
- [tools/loop-cost/package.json](tools/loop-cost/package.json)
- [tools/loop-init/package.json](tools/loop-init/package.json)

</details>



The Loop Engineering framework provides a suite of CLI tools designed to guide engineers through the lifecycle of loop development: from assessing project readiness and scaffolding starters to estimating costs and managing runtime state. These tools are distributed via npm and can be executed directly using `npx`.

### The Loop Lifecycle
The CLI tools are designed to be used in a specific sequence to move a project from manual prompting to autonomous execution:

1.  **Audit**: Use `loop-audit` to evaluate the current state and identify missing primitives.
2.  **Initialize**: Use `loop-init` to scaffold standard patterns (e.g., `daily-triage`) and tool configurations.
3.  **Estimate**: Use `loop-cost` to calculate the token budget required for the chosen pattern.
4.  **Sync & Context**: Use `loop-sync` to ensure documentation matches reality and `loop-context` to manage long-running execution state.
5.  **Verify**: Re-run `loop-audit` to confirm the project has reached the target readiness level (L1–L3).

### CLI Tool Interoperability
The following diagram illustrates how the CLI tools interact with codebase entities to transition a project across readiness levels.

**Diagram: CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI_Tooling_Space" ["CLI Tooling Space"]
        AUDIT["@cobusgreyling/loop-audit"]
        INIT["@cobusgreyling/loop-init"]
        COST["@cobusgreyling/loop-cost"]
        SYNC["@cobusgreyling/loop-sync"]
        CONTEXT["@cobusgreyling/loop-context"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (Project Files)"]
        STATE["STATE.md / *-state.md"]
        SKILLS["SKILL.md (loop-triage, loop-verifier)"]
        BUDGET["loop-budget.md"]
        LOG["loop-run-log.md"]
        CONFIG["LOOP.md"]
        CONSTRAINTS["loop-constraints.md"]
    end

    AUDIT -- "scans_for" --> STATE
    AUDIT -- "detects" --> SKILLS
    AUDIT -- "checks" --> CONSTRAINTS
    INIT -- "scaffolds" --> CONFIG
    INIT -- "generates" --> BUDGET
    INIT -- "generates" --> LOG
    COST -- "reads_registry.json_for" --> CONFIG
    SYNC -- "compares" --> STATE
    SYNC -- "compares" --> CONFIG
    CONTEXT -- "manages_circuit_breaker_via" --> LOG
    
    style AUDIT stroke-dasharray: 5 5
    style INIT stroke-dasharray: 5 5
    style COST stroke-dasharray: 5 5
```
Sources: [tools/loop-audit/README.md:55-74](), [tools/loop-init/package.json:2-4](), [tools/loop-cost/package.json:2-4](), [README.md:91-92]()

---

## loop-audit: Readiness Scoring

`loop-audit` is the primary diagnostic tool. It computes a **Loop Readiness Score** (0–100) by detecting signals in the codebase, such as the presence of state files, triage skills, and verifier agents.

*   **Key Functionality**: Detects 15+ signals including `loop-constraints.md`, `loop-budget.md`, and verifier agents for maker/checker splits [tools/loop-audit/README.md:55-74]().
*   **Levels**:
    *   **L0 (Draft)**: Intent is documented but no automation exists.
    *   **L1 (Report-only)**: Loop identifies issues but does not modify code.
    *   **L2 (Assisted)**: Loop can propose fixes with a mandatory `loop-verifier` check.
    *   **L3 (Unattended)**: High-confidence loops with robust safety docs and proven activity [tools/loop-audit/README.md:79-84]().
*   **CI Integration**: Returns exit code `2` if the score is below 40, allowing it to function as a quality gate [tools/loop-audit/README.md:43-43]().

For details, see [loop-audit: Readiness Scoring](#5.1).

---

## loop-init: Project Scaffolding

`loop-init` automates the creation of the boilerplate required for a loop. It uses a pattern-based approach to inject the correct `STATE.md`, `SKILL.md`, and configuration files into a target directory.

*   **Supported Patterns**: Includes `daily-triage`, `pr-babysitter`, `ci-sweeper`, and `changelog-drafter` [tools/loop-init/package.json:4-4]().
*   **Observability Scaffolding**: Automatically creates `loop-budget.md` for token caps and `loop-run-log.md` for append-only execution history [README.md:89-89]().
*   **Tool Support**: Configures environments for `grok`, `claude`, `codex`, and `opencode` [tools/loop-init/package.json:4-4]().

For details, see [loop-init: Project Scaffolding](#5.2).

---

## loop-cost: Token Budget Estimation

`loop-cost` provides financial predictability for autonomous loops. It estimates daily and monthly token costs based on the pattern, the tool used, and the desired execution cadence.

*   **Estimation Logic**: Uses a realistic mix to blend scenarios (noop, report, action) across different readiness levels (L1/L2/L3) [tools/loop-cost/package.json:2-4]().
*   **Data Source**: Driven by a `registry.json` that contains token usage benchmarks for various coding agents [tools/loop-cost/package.json:11-11]().

For details, see [loop-cost: Token Budget Estimation](#5.3).

---

## loop-sync & loop-context: Drift and Circuit Breaking

These tools manage the runtime health of a loop by ensuring consistency and preventing runaway execution.

*   **loop-sync**: Detects drift between the intended configuration in `LOOP.md` and the actual status in `STATE.md`. Includes an `--auto-fix` flag to realign documentation [README.md:91-91]().
*   **loop-context**: A stateful memory manager and circuit breaker. It uses a ledger (e.g., `run.json`) to track progress and triggers a circuit break if stagnation or budget limits are reached [README.md:92-92]().

For details, see [loop-sync & loop-context: Drift Detection and Circuit Breaking](#5.4).

---

## goal-audit & loop-mcp-server: Advanced Runtime

*   **goal-audit**: A companion to `loop-audit` that focuses on `/goal` workflow readiness (G0–G3), checking for `GOAL.md` and goal-specific verifiers [README.md:94-94]().
*   **loop-mcp-server**: An MCP (Model Context Protocol) server that exposes loop patterns, skills, and state as queryable resources for AI agents [README.md:93-93]().

For details, see [goal-audit & loop-mcp-server: Goal Readiness and MCP Runtime](#5.5).

---

## Tool Integration Flow

The following sequence shows how the tools are invoked during a standard setup.

**Diagram: CLI Command Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Audit as loop-audit
    participant Init as loop-init
    participant Cost as loop-cost
    participant Sync as loop-sync

    User->>Audit: npx loop-audit . --suggest
    Audit-->>User: Score: 10 (L0). Suggestion: Run loop-init.
    User->>Init: npx loop-init . --pattern daily-triage --tool grok
    Init-->>User: Created STATE.md, loop-budget.md, etc.
    User->>Cost: npx loop-cost
    Cost-->>User: Estimated Cost: $0.50 / day (Realistic Blend).
    User->>Sync: npx loop-sync .
    Sync-->>User: Score: 100. State matches config.
    User->>Audit: npx loop-audit .
    Audit-->>User: Score: 65 (L1). Project Ready.
```
Sources: [tools/loop-audit/README.md:36-39](), [tools/loop-init/package.json:4-4](), [README.md:90-91]()

### Summary Table

| Tool | Purpose | Primary Output |
| :--- | :--- | :--- |
| `loop-audit` | Assessment | Readiness Score (L0-L3) & Findings [tools/loop-audit/README.md:79-84]() |
| `loop-init` | Scaffolding | Starter files (Skills, State, Budget) [README.md:89-89]() |
| `loop-cost` | Budgeting | Token Cost Estimates [tools/loop-cost/package.json:2-4]() |
| `loop-sync` | Verification | Drift Score & Consistency Fixes [README.md:91-91]() |
| `loop-context`| Operations | Circuit Breaker Status & Ledger [README.md:92-92]() |

Sources: [tools/loop-audit/package.json:3-4](), [tools/loop-init/package.json:3-4](), [tools/loop-cost/package.json:2-4](), [README.md:91-92]()

---

# Page: loop-audit: Readiness Scoring

# loop-audit: Readiness Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/audit.yml](.github/workflows/audit.yml)
- [.github/workflows/validate-patterns.yml](.github/workflows/validate-patterns.yml)
- [LOOP.md](LOOP.md)
- [docs/safety.md](docs/safety.md)
- [scripts/append-run-log.mjs](scripts/append-run-log.mjs)
- [scripts/ci-audit-gates.sh](scripts/ci-audit-gates.sh)
- [templates/SKILL.md.loop-constraints](templates/SKILL.md.loop-constraints)
- [templates/loop-constraints.md](templates/loop-constraints.md)
- [tools/loop-audit/dist/auditor.d.ts](tools/loop-audit/dist/auditor.d.ts)
- [tools/loop-audit/dist/auditor.js](tools/loop-audit/dist/auditor.js)
- [tools/loop-audit/dist/cli.js](tools/loop-audit/dist/cli.js)
- [tools/loop-audit/dist/reporter.d.ts](tools/loop-audit/dist/reporter.d.ts)
- [tools/loop-audit/dist/reporter.js](tools/loop-audit/dist/reporter.js)
- [tools/loop-audit/src/auditor.ts](tools/loop-audit/src/auditor.ts)
- [tools/loop-audit/src/cli.ts](tools/loop-audit/src/cli.ts)
- [tools/loop-audit/src/reporter.ts](tools/loop-audit/src/reporter.ts)
- [tools/loop-audit/test/auditor.test.mjs](tools/loop-audit/test/auditor.test.mjs)
- [tools/loop-init/package-lock.json](tools/loop-init/package-lock.json)

</details>



The `loop-audit` tool is a CLI utility designed to quantify a project's "Loop Readiness." It scans a repository for specific structural signals and dynamic evidence of autonomous activity, assigning a score from 0–100 and a maturity level from L0 to L3. This process replaces subjective assessments with a deterministic algorithm, ensuring that loops are safe, observable, and properly governed before they are granted autonomy.

### Data Flow & System Architecture

The `loop-audit` tool follows a "Scan → Signal → Score" pipeline. It uses the `LoopSignals` interface to represent the presence or absence of key files, patterns, and behaviors.

#### System Mapping: Natural Language to Code Entities

The following diagram maps high-level concepts to the specific code structures and files that implement them.

**Readiness Scoring Logic Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Readiness Score"]
        B["Maturity Level"]
        C["Dynamic Evidence"]
        D["Structural Signals"]
    end

    subgraph "Code_Entity_Space"
        E["AuditResult.score"]
        F["AuditResult.level"]
        G["detectLoopActivity()"]
        H["LoopSignals_interface"]
        I["computeScore()"]
    end

    subgraph "File_System_Markers"
        J["git_log"]
        K["STATE.md"]
        L["SKILL.md"]
        M["loop-budget.md"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    G --> I
    H --> I
    I --> E
    I --> F
    
    G -- "execSync('git log')" --> J
    G -- "regex search" --> K
    H -- "readdir()" --> L
    H -- "fileExists()" --> M
```
**Sources:** [tools/loop-audit/src/auditor.ts:5-41](), [tools/loop-audit/src/auditor.ts:172-226](), [tools/loop-audit/src/auditor.ts:241-285]()

---

### The Scoring Algorithm

The core logic resides in `computeScore`, which transforms a `LoopSignals` object into a numerical score and maturity level based on `SCORE_WEIGHTS`.

#### Signal Detection (15+ Signals)
The auditor scans for signals categorized into structural integrity, skill capabilities, and cost observability:

| Category | Signal Type | Code Reference / Pattern |
| :--- | :--- | :--- |
| **State** | `stateFile` | Checks for `STATE.md` or pattern-specific files like `ci-sweeper-state.md` [tools/loop-audit/src/auditor.ts:44-52]() |
| **Skills** | `triage`, `verifier` | Scans for `loop-triage` or `loop-verifier` in `.grok/skills`, `.claude/skills`, etc. [tools/loop-audit/src/auditor.ts:115-170]() |
| **Observability**| `cost` | Looks for `loop-budget.md`, `loop-run-log.md`, and budget mentions in `LOOP.md` [tools/loop-audit/src/auditor.ts:23-24]() |
| **Constraints** | `constraints` | Detects `loop-constraints.md` and the `loop-constraints` skill [tools/loop-audit/src/auditor.ts:25]() |
| **Activity** | `loopActivity` | **Dynamic Proof**: Scans git history for loop-related commits and "Last run" timestamps in state files [tools/loop-audit/src/auditor.ts:172-239]() |

#### Level Assignment Logic (L0–L3)
The level is determined by both the score and specific mandatory signal combinations defined in `LEVEL_THRESHOLDS`:

*   **L0 (Draft):** Score < 38. Documented intent but missing core primitives [tools/loop-audit/src/auditor.ts:80-84]().
*   **L1 (Report-only):** Requires a `stateFile` and `triage` skill. Typically score 38+ [tools/loop-audit/test/auditor.test.mjs:37-44]().
*   **L2 (Assisted Fix):** Requires a `verifier` skill (Maker/Checker split) and a score ≥ 58 [tools/loop-audit/test/auditor.test.mjs:46-55]().
*   **L3 (Unattended):** Requires "Cost Readiness" (budget doc + run log + budget skill), proven `loopActivity`, and a score ≥ 78 [tools/loop-audit/src/auditor.ts:275-283]().

**Sources:** [tools/loop-audit/src/auditor.ts:55-84](), [tools/loop-audit/src/auditor.ts:241-285](), [tools/loop-audit/test/auditor.test.mjs:57-75]()

---

### CLI Interface & Flags

The CLI provides multiple output formats to support both human developers and CI/CD pipelines.

*   `--json`: Emits the full `AuditResult` object. Used by CI to parse scores [tools/loop-audit/src/cli.ts:7]().
*   `--md`: Generates a Markdown report suitable for GitHub PR comments [tools/loop-audit/src/cli.ts:8]().
*   `--suggest`: Provides actionable `cp` commands to scaffold missing signals from the `starters/` and `templates/` directories [tools/loop-audit/src/cli.ts:53-94]().
*   `--badge`: Generates a Shields.io markdown badge with color-coded readiness levels [tools/loop-audit/src/reporter.ts:23-28]().

**CLI Execution Flow**
```mermaid
graph LR
    User["User/CI"] -- "loop-audit [path] --suggest" --> CLI["tools/loop-audit/src/cli.ts"]
    CLI -- "auditProject()" --> Auditor["tools/loop-audit/src/auditor.ts"]
    Auditor -- "detectLoopActivity()" --> Activity["Dynamic Evidence"]
    Auditor -- "computeScore()" --> Scoring["Score & Level"]
    Scoring -- "formatHuman/Markdown/Json" --> Reporter["tools/loop-audit/src/reporter.ts"]
    Reporter --> Output["Console / PR Comment"]
```
**Sources:** [tools/loop-audit/src/cli.ts:5-51](), [tools/loop-audit/src/reporter.ts:3-28]()

---

### CI Integration

The `loop-audit` tool is integrated into the repository's lifecycle via two primary mechanisms:

#### 1. Audit Workflow (`audit.yml`)
This GitHub Action runs on every push and PR. It executes `scripts/ci-audit-gates.sh` and posts the result as a PR comment using `github-script`. It reads the audit result from `/tmp/audit.json` [ .github/workflows/audit.yml:30-60]().

#### 2. Audit Gates (`ci-audit-gates.sh`)
This script enforces quality standards across the repository:
*   **Starter Gate:** Ensures all templates in `starters/` maintain at least an L1 score.
*   **Reference Gate:** Ensures the main repository (dogfooding) maintains a high score.
*   **Exit Codes:** The CLI returns exit code `2` if the score is below 40, allowing CI to fail on low readiness [tools/loop-audit/src/cli.ts:95-96]().

**Sources:** [.github/workflows/audit.yml:7-31](), [tools/loop-audit/src/cli.ts:29-33](), [.github/workflows/audit.yml:35-43]()

---

# Page: loop-init: Project Scaffolding

# loop-init: Project Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patterns/ci-sweeper.md](patterns/ci-sweeper.md)
- [patterns/registry.schema.json](patterns/registry.schema.json)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [templates/SKILL.md.loop-guard](templates/SKILL.md.loop-guard)
- [tools/loop-init/README.md](tools/loop-init/README.md)
- [tools/loop-init/dist/cli.js](tools/loop-init/dist/cli.js)
- [tools/loop-init/registry.yaml](tools/loop-init/registry.yaml)
- [tools/loop-init/scripts/bundle-assets.mjs](tools/loop-init/scripts/bundle-assets.mjs)
- [tools/loop-init/src/cli.ts](tools/loop-init/src/cli.ts)
- [tools/loop-init/test/cli.test.mjs](tools/loop-init/test/cli.test.mjs)

</details>



`loop-init` is the CLI tool responsible for transforming an existing codebase into a loop-ready environment. It automates the selection and deployment of project starters, specialized skills, and observability infrastructure based on a specific loop pattern and target tool.

## Overview and Core Union Types

The tool is built around two primary union types that define the configuration space for any new loop: `Pattern` and `Tool`. These types ensure type-safety across the scaffolding logic and mapping objects.

- **`Pattern`**: Represents the supported autonomous workflows, including `daily-triage`, `pr-babysitter`, `ci-sweeper`, `dependency-sweeper`, `post-merge-cleanup`, `changelog-drafter`, and `issue-triage` [tools/loop-init/src/cli.ts:12-19]().
- **`Tool`**: Defines the supported execution surfaces: `grok`, `claude`, `codex`, and `opencode` [tools/loop-init/src/cli.ts:21-21]().

### Scaffolding Logic Flow

The following diagram illustrates how `loop-init` maps user input to specific code entities and file system operations.

**Scaffolding Resolution Map**
```mermaid
graph TD
    User["CLI Input (--pattern, --tool)"] --> Parse["parseArgs()"]
    Parse --> MapStarter["PATTERN_STARTERS Map"]
    Parse --> MapSuffix["TOOL_SUFFIX Map"]
    
    subgraph "Code Entity Space"
        MapStarter --> StarterID["'minimal-loop' | 'ci-sweeper' | ..."]
        MapSuffix --> Suffix["'' | '-claude' | '-codex' | '-opencode'"]
    end

    StarterID & Suffix --> PathRes["resolveBundledOrMonorepo()"]
    PathRes --> Copy["copyDir()"]
    
    subgraph "Target File System"
        Copy --> ProjectDir["Target Directory"]
        ProjectDir --> L2Inject["copyL2Templates()"]
        ProjectDir --> CBScaff["scaffoldCircuitBreaker()"]
        ProjectDir --> ObsScaff["scaffoldObservability()"]
    end
```
Sources: [tools/loop-init/src/cli.ts:23-38](), [tools/loop-init/src/cli.ts:73-89](), [tools/loop-init/src/cli.ts:112-116](), [tools/loop-init/src/cli.ts:220-228]()

---

## Pattern Mapping and State Configuration

`loop-init` uses static mapping objects to determine which starter directory to copy and which state file to initialize.

| Pattern | Starter Directory (Base) | State File |
| :--- | :--- | :--- |
| `daily-triage` | `minimal-loop` | `STATE.md` |
| `pr-babysitter` | `pr-babysitter` | `pr-babysitter-state.md` |
| `ci-sweeper` | `ci-sweeper` | `ci-sweeper-state.md` |
| `dependency-sweeper`| `dependency-sweeper` | `dependency-sweeper-state.md`|
| `post-merge-cleanup`| `post-merge-cleanup` | `post-merge-state.md` |
| `changelog-drafter` | `changelog-drafter` | `changelog-drafter-state.md`|
| `issue-triage` | `issue-triage` | `issue-triage-state.md` |

Sources: [tools/loop-init/src/cli.ts:23-31](), [tools/loop-init/src/cli.ts:49-57]()

---

## Path Resolution: Bundled vs. Monorepo

The `resolveBundledOrMonorepo` function handles the environment detection logic [tools/loop-init/src/cli.ts:112-116](). 

1. **Bundled Mode**: When installed via `npx`, the tool looks for `starters/` and `templates/` directories within its own `PACKAGE_ROOT` [tools/loop-init/src/cli.ts:113-114](). These are placed there during the build process by `bundle-assets.mjs` [tools/loop-init/scripts/bundle-assets.mjs:68-76]().
2. **Monorepo Mode**: If the bundled directories are missing (e.g., running during development), it resolves to the relative paths `../../starters` and `../../templates` [tools/loop-init/src/cli.ts:9-10]().

---

## L2 Template Injection and Circuit Breakers

For patterns that involve active code changes (Level 2), `loop-init` performs additional template injection via `copyL2Templates` [tools/loop-init/src/cli.ts:171-185]() and `scaffoldCircuitBreaker` [tools/loop-init/src/cli.ts:201-218]().

- **`minimal-fix`**: Automatically injected for any pattern in the `PATTERNS_NEEDING_FIX` or `L2_PATTERNS` sets [tools/loop-init/src/cli.ts:180-180]().
- **`loop-verifier`**: Injected for `L2_PATTERNS` (CI/Dependency Sweepers) and `dependency-sweeper` specifically to ensure the Maker/Checker split [tools/loop-init/src/cli.ts:182-184]().
- **Circuit Breaker (`loop-guard`)**: Fix-capable patterns receive the `loop-guard` skill and a seeded `loop-ledger.json` [tools/loop-init/src/cli.ts:205-217](). This enables `loop-context` integration to prevent infinite loops [templates/SKILL.md.loop-guard:12-18]().

The `copyTemplateVerifier` function handles tool-specific formatting, such as wrapping the verifier prompt in a TOML structure for Codex agents [tools/loop-init/src/cli.ts:153-165]().

Sources: [tools/loop-init/src/cli.ts:40-47](), [tools/loop-init/src/cli.ts:138-169](), [tools/loop-init/README.md:34-39]()

---

## Observability Scaffolding

A core philosophy of Loop Engineering is "Observability by Default." Every scaffolded project includes standard observability artifacts generated by `scaffoldObservability` [tools/loop-init/src/cli.ts:220-258]().

### 1. `loop-budget.md`
Generated using the `PATTERN_BUDGET` interface [tools/loop-init/src/cli.ts:60-71](). This file contains:
- **Daily Caps**: Max runs and token limits (e.g., `daily-triage` is capped at 100k tokens/day) [tools/loop-init/src/cli.ts:64]().
- **Kill Switch Instructions**: Procedures for pausing the loop [tools/loop-init/src/cli.ts:241-245]().
- **Spawning Limits**: Controls for how many sub-agents (L1/L2) the loop can create [tools/loop-init/src/cli.ts:233-234]().

### 2. `loop-run-log.md`
An append-only log file where the loop records its execution history. It is initialized with a header and a placeholder for the first run [tools/loop-init/src/cli.ts:252-256]().

### 3. `loop-budget` Skill
A tool-specific skill injected into the target directory (e.g., `.grok/skills/loop-budget/SKILL.md`). This skill is designed to be called by the agent to verify that the current spend remains within limits [tools/loop-init/src/cli.ts:222-222]().

**Observability Entity Relationship**
```mermaid
graph LR
    subgraph "Config & Limits"
        PB["PATTERN_BUDGET (TS Constant)"]
        RS["registry.yaml (Source)"]
    end

    subgraph "Generated Files"
        LB["loop-budget.md"]
        LRL["loop-run-log.md"]
        LBS["loop-budget/SKILL.md"]
    end

    PB -- "Provides Data" --> LB
    LBS -- "Reads/Enforces" --> LB
    LBS -- "Writes To" --> LRL
```
Sources: [tools/loop-init/src/cli.ts:60-71](), [tools/loop-init/src/cli.ts:220-258](), [tools/loop-init/README.md:41-46]()

---

## Build and Distribution: `bundle-assets.mjs`

Because the `loop-init` package must be self-contained when published to NPM, a build script (`bundle-assets.mjs`) is used to pull assets from the monorepo root into the package directory.

- **Locking Mechanism**: The script uses a directory-based lock (`.bundle-assets.lock`) to prevent concurrent build corruption [tools/loop-init/scripts/bundle-assets.mjs:8-55]().
- **Starters & Templates**: The script recursively copies the `starters/` and `templates/` directories into `tools/loop-init/` [tools/loop-init/scripts/bundle-assets.mjs:68-76]().
- **Registry Sync**: It copies the master `patterns/registry.yaml` to the package root [tools/loop-init/scripts/bundle-assets.mjs:78-83]().

This ensures that `npx @cobusgreyling/loop-init` has immediate access to all patterns without requiring a full clone of the engineering repository.

Sources: [tools/loop-init/scripts/bundle-assets.mjs:1-86](), [tools/loop-init/README.md:16-16]()

---

# Page: loop-cost: Token Budget Estimation

# loop-cost: Token Budget Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/loop-audit/CHANGELOG.md](tools/loop-audit/CHANGELOG.md)
- [tools/loop-audit/README.md](tools/loop-audit/README.md)
- [tools/loop-audit/package-lock.json](tools/loop-audit/package-lock.json)
- [tools/loop-audit/package.json](tools/loop-audit/package.json)
- [tools/loop-cost/dist/cli.js](tools/loop-cost/dist/cli.js)
- [tools/loop-cost/dist/estimator.d.ts](tools/loop-cost/dist/estimator.d.ts)
- [tools/loop-cost/dist/estimator.js](tools/loop-cost/dist/estimator.js)
- [tools/loop-cost/package.json](tools/loop-cost/package.json)
- [tools/loop-cost/registry.json](tools/loop-cost/registry.json)
- [tools/loop-init/package.json](tools/loop-init/package.json)

</details>



The `loop-cost` CLI tool provides predictive modeling for token consumption across different loop patterns and readiness levels. It enables engineers to forecast daily expenditures before deploying autonomous systems, ensuring that loops are configured with sustainable cadences and appropriate safety caps.

### Core Estimation Logic

The estimation engine calculates costs by combining pattern-specific metadata with execution frequency and readiness level assumptions.

#### EstimateInput & EstimateResult Interfaces
The core logic is driven by the `EstimateInput` interface, which defines the parameters for a cost simulation:
- `pattern`: The `RegistryPattern` data object [tools/loop-cost/dist/estimator.d.ts:22-22]().
- `cadence`: An optional override for the pattern's default execution frequency [tools/loop-cost/dist/estimator.d.ts:23-23]().
- `level`: The target `ReadinessLevel` (L1, L2, or L3) [tools/loop-cost/dist/estimator.d.ts:24-24]().
- `conservative`: A boolean flag to select the slower end of a cadence range [tools/loop-cost/dist/estimator.d.ts:25-25]().

The `EstimateResult` interface captures the calculated scenarios, including runs per day and specific token counts for no-op, triage, and action-oriented runs [tools/loop-cost/dist/estimator.d.ts:27-56]().

#### Data Flow: Input to Estimate
The following diagram illustrates how the `estimateCost` function transforms registry data and user input into a multi-scenario forecast.

**Cost Estimation Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        A["CLI_Arguments"] --> B["parseArgs()"]
        C["registry.json"] --> D["loadRegistry()"]
    end

    subgraph "Logic:_estimator.js"
        B --> E["estimateCost()"]
        D --> E
        E --> F["cadenceToRunsPerDay()"]
        E --> G["realisticMix()"]
        G --> H["ReadinessLevel_(L1/L2/L3)"]
        G --> I["earlyExitRequired"]
    end

    subgraph "Output_Space"
        E --> J["EstimateResult"]
        J --> K["formatEstimateHuman()"]
        J --> L["JSON_Output"]
    end
```
Sources: [tools/loop-cost/dist/cli.js:9-34](), [tools/loop-cost/dist/estimator.js:70-117]()

---

### Cadence Parsing

The `cadenceToRunsPerDay` function converts human-readable strings (e.g., `5m-15m`, `1d-2h`) into a numerical frequency [tools/loop-cost/dist/estimator.js:28-34]().

1.  **Interval Parsing**: Individual tokens like `15m` (minutes), `1h` (hours), or `1d` (days) are converted to milliseconds using the `INTERVAL_MS` map [tools/loop-cost/dist/estimator.js:7-18]().
2.  **Range Handling**: If a range is provided (e.g., `5m-15m`), the system calculates the frequency for both ends using `runsPerDayForInterval` [tools/loop-cost/dist/estimator.js:20-23]().
3.  **Conservative Mode**: If the `conservative` parameter is true, the tool selects the minimum number of runs (slower cadence). Otherwise, it defaults to the maximum frequency (faster cadence) [tools/loop-cost/dist/estimator.js:33-33]().

Sources: [tools/loop-cost/dist/estimator.js:7-34]()

---

### The Realistic Mix (L1/L2/L3 Scenarios)

The `realisticMix` function is the heart of the "Realistic Blend" scenario. It assigns probability weights to different execution outcomes based on the loop's `ReadinessLevel` and whether the pattern requires an early-exit strategy [tools/loop-cost/dist/estimator.js:35-62]().

| Level | Outcome Probabilities | Assumptions |
| :--- | :--- | :--- |
| **L1** | 60-90% No-op / 10-40% Triage | Focused on reporting. Zero probability for "Action" tokens [tools/loop-cost/dist/estimator.js:36-45](). |
| **L2** | 50-85% No-op / 10-30% Triage / 5-20% Action | Mixed mode. Small percentage of runs involve the implementer + verifier [tools/loop-cost/dist/estimator.js:46-55](). |
| **L3** | 40% No-op / 35% Triage / 25% Action | High-autonomy mode. Frequent actions; requires close monitoring [tools/loop-cost/dist/estimator.js:56-61](). |

Sources: [tools/loop-cost/dist/estimator.js:35-62]()

---

### Cost Scenarios & Interpretation

The tool outputs four distinct scenarios to help teams set their `loop-budget.md` caps:

1.  **Early-exit / no-op**: The cost of a "quiet" run where the loop finds no work and exits immediately. Typically low, e.g., 3k-5k tokens [tools/loop-cost/registry.json:39, 77]().
2.  **Full triage (Report)**: The cost of the loop scanning the environment and updating its `STATE.md` without taking corrective action [tools/loop-cost/dist/estimator.js:107-107]().
3.  **Action every run**: The worst-case "Token Burn" scenario where every single scheduled run triggers an implementer and a verifier cycle [tools/loop-cost/dist/estimator.js:108-108]().
4.  **Realistic blend**: A weighted average based on the `realisticMix` logic, used for setting baseline expectations [tools/loop-cost/dist/estimator.js:109-113]().

**Entity Mapping: Registry to CLI**
```mermaid
classDiagram
    class RegistryPattern {
        +String id
        +String cadence
        +PatternCost cost
    }
    class PatternCost {
        +Number tokens_noop
        +Number tokens_report
        +Number tokens_action
        +Number suggested_daily_cap
        +Boolean early_exit_required
    }
    class EstimateResult {
        +Number runsPerDay
        +Object scenarios
        +String[] warnings
    }
    RegistryPattern *-- PatternCost
    RegistryPattern ..> EstimateResult : "processed by estimateCost()"
```
Sources: [tools/loop-cost/dist/estimator.d.ts:4-35](), [tools/loop-cost/dist/estimator.js:70-117]()

---

### Registry Management

The `loop-cost` tool relies on a central source of truth for pattern costs.

#### registry.json Data Source
The data is stored in `tools/loop-cost/registry.json`. Each entry defines the baseline token counts for the three run types (noop, report, action) and a `suggested_daily_cap` [tools/loop-cost/registry.json:38-44](). For example, the `pr-babysitter` is marked as `token_cost: "high"` with an action cost of 250,000 tokens per run [tools/loop-cost/registry.json:37-41]().

#### bundle-registry.mjs Build Script
In the monorepo, the source of truth is typically a YAML registry. The `bundle` script in `package.json` [tools/loop-cost/package.json:15-15]() triggers `scripts/bundle-registry.mjs`. This script is responsible for:
1.  Locating the YAML registry source.
2.  Parsing the content.
3.  Writing the bundled JSON to `tools/loop-cost/registry.json` for inclusion in the NPM package [tools/loop-cost/package.json:11-11]().

Sources: [tools/loop-cost/registry.json:1-250](), [tools/loop-cost/package.json:1-15]()

---

# Page: loop-sync & loop-context: Drift Detection and Circuit Breaking

# loop-sync & loop-context: Drift Detection and Circuit Breaking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-loop-context.yml](.github/workflows/release-loop-context.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [scripts/ci-validate-gates.sh](scripts/ci-validate-gates.sh)
- [tools/loop-context/README.md](tools/loop-context/README.md)
- [tools/loop-context/dist/cli.d.ts](tools/loop-context/dist/cli.d.ts)
- [tools/loop-context/dist/cli.js](tools/loop-context/dist/cli.js)
- [tools/loop-context/dist/context-manager.d.ts](tools/loop-context/dist/context-manager.d.ts)
- [tools/loop-context/dist/context-manager.js](tools/loop-context/dist/context-manager.js)
- [tools/loop-context/package.json](tools/loop-context/package.json)
- [tools/loop-context/src/cli.ts](tools/loop-context/src/cli.ts)
- [tools/loop-context/src/context-manager.ts](tools/loop-context/src/context-manager.ts)
- [tools/loop-context/test/cli.test.mjs](tools/loop-context/test/cli.test.mjs)
- [tools/loop-context/test/context-manager.test.mjs](tools/loop-context/test/context-manager.test.mjs)
- [tools/loop-sync/README.md](tools/loop-sync/README.md)
- [tools/loop-sync/dist/cli.d.ts](tools/loop-sync/dist/cli.d.ts)
- [tools/loop-sync/dist/cli.js](tools/loop-sync/dist/cli.js)
- [tools/loop-sync/dist/sync.d.ts](tools/loop-sync/dist/sync.d.ts)
- [tools/loop-sync/dist/sync.js](tools/loop-sync/dist/sync.js)
- [tools/loop-sync/package-lock.json](tools/loop-sync/package-lock.json)
- [tools/loop-sync/package.json](tools/loop-sync/package.json)
- [tools/loop-sync/src/cli.ts](tools/loop-sync/src/cli.ts)
- [tools/loop-sync/src/sync.ts](tools/loop-sync/src/sync.ts)
- [tools/loop-sync/test/sync.test.mjs](tools/loop-sync/test/sync.test.mjs)
- [tools/loop-sync/tsconfig.json](tools/loop-sync/tsconfig.json)

</details>



This page documents the runtime verification and safety tools of the `loop-engineering` suite. While `loop-audit` provides high-level readiness scoring, `loop-sync` and `loop-context` operate at the execution layer to ensure configuration integrity and prevent runaway token consumption.

### 1. loop-sync: Configuration Drift Detection

`loop-sync` is a diagnostic tool designed to detect and repair "drift" between the intended loop configuration and the actual state of the repository. It focuses on the consistency between `LOOP.md` (the "plan") and `STATE.md` (the "memory"), as well as verifying that required skill files and agent definitions are present.

#### Key Capabilities
- **Consistency Scoring**: Calculates a 0–100 score based on file presence, markdown heading alignment, and cross-references `[tools/loop-sync/src/sync.ts:16-21]()`.
- **Drift Identification**: Detects missing files (e.g., `AGENTS.md`), outdated skill versions, and orphaned state references `[tools/loop-sync/src/sync.ts:202-224]()`.
- **Auto-Fixing**: Includes an experimental `--auto-fix` flag to resolve common inconsistencies automatically `[tools/loop-sync/src/cli.ts:41-41]()`.

#### Implementation Details
The core logic resides in `runSync`, which performs a series of checks against the target directory `[tools/loop-sync/src/sync.ts:200-201]()`. It extracts patterns and state file references from `LOOP.md` using regex patterns `[tools/loop-sync/src/sync.ts:93-120]()` and compares markdown structures using a similarity threshold `[tools/loop-sync/src/sync.ts:125-156]()`.

**Data Flow: Sync Logic**
```mermaid
graph TD
    CLI["cli.ts"] -- "SyncOptions" --> RS["runSync()"]
    RS --> RF["checkRequiredFiles()"]
    RS --> SP["extractLoopPatterns()"]
    RS --> SF["extractStateFiles()"]
    RS --> CM["compareMarkdownFiles(STATE, LOOP)"]
    RS --> SK["scanSkillsDirectory()"]
    
    RF -- "missing" --> DR["DriftReport"]
    CM -- "inconsistent" --> DR
    SK -- "outdated" --> DR
    
    DR -- "level: critical" --> Exit1["Exit Code 1"]
    DR -- "level: healthy" --> Exit0["Exit Code 0"]
```
*Sources: [tools/loop-sync/src/sync.ts:15-38](), [tools/loop-sync/src/cli.ts:68-82]()*

---

### 2. loop-context: Circuit Breaking & Memory Management

`loop-context` is a stateful memory manager that prevents agent "loops" from becoming infinite or excessively expensive. It operates on a **Ledger**—a JSON-based history of agent attempts, outcomes, and token usage `[tools/loop-context/src/cli.ts:117-120]()`.

#### Circuit Breaker Triggers
The tool implements `checkCircuitBreaker` to evaluate if a run should continue or escalate to a human `[tools/loop-context/src/context-manager.ts:5-6]()`. Triggers include:
- **Stagnation**: Detecting the same error repeating across multiple attempts `[tools/loop-context/src/cli.ts:110-110]()`.
- **No-Progress**: A sequence of consecutive failures without any successful sub-tasks `[tools/loop-context/src/cli.ts:111-111]()`.
- **Token Budget**: Exceeding a hard cap of cumulative tokens for a single goal `[tools/loop-context/src/cli.ts:112-112]()`.
- **Max Iterations**: A hard stop on the total number of attempts `[tools/loop-context/src/cli.ts:109-109]()`.

#### Context Management API
- `pruneLedger`: Trims the ledger to a specific window of recent attempts and collapses long stack traces to save tokens `[tools/loop-context/src/cli.ts:141-143]()`.
- `buildContextInjection`: Generates a compact string representation of the run's history to be injected into the next LLM prompt `[tools/loop-context/src/cli.ts:150-152]()`.
- `summarizeAttempts`: Produces a factual rollup of successes, failures, and distinct errors `[tools/loop-context/src/cli.ts:144-149]()`.

**Code Entity Mapping: Circuit Breaker Lifecycle**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["The Goal"]
        Fail["Repeated Failure"]
        Cost["High Cost"]
    end

    subgraph "Code Entity Space"
        L["Ledger Object"]
        CB["checkCircuitBreaker()"]
        ES["Decision: ESCALATE"]
        PR["pruneLedger()"]
    end

    Goal --> L
    Fail --> CB
    Cost --> CB
    CB -- "trigger: stagnation" --> ES
    CB -- "trigger: token-budget" --> ES
    L -- "too large" --> PR
```
*Sources: [tools/loop-context/src/context-manager.ts](), [tools/loop-context/src/cli.ts:99-115]()*

---

### 3. Integration in the Tool Lifecycle

These tools complement `loop-audit` by providing runtime enforcement. While `loop-audit` checks if a project is *ready* to run, `loop-sync` and `loop-context` ensure it *stays* healthy during execution.

| Tool | Phase | Primary Check | Action on Failure |
| :--- | :--- | :--- | :--- |
| `loop-audit` | Pre-flight / CI | Readiness (L0-L3) | Block CI / Require Fix |
| `loop-sync` | Pre-run / CI | File & Config Drift | Warning / Critical Exit `[tools/loop-sync/src/cli.ts:78-81]()` |
| `loop-context` | Runtime (Iterative) | Progress & Budget | `ESCALATE` (Exit 2) `[tools/loop-context/src/cli.ts:138-138]()` |

#### CI Integration
Both tools are integrated into the repository's validation gates. `scripts/ci-validate-gates.sh` runs the test suites for both tools to ensure the integrity of the drift detection and circuit breaking logic before any release `[scripts/ci-validate-gates.sh:37-46]()`.

**Execution Flow in CI**
```mermaid
sequenceDiagram
    participant CI as CI Runner
    participant SY as loop-sync
    participant CT as loop-context
    participant FS as File System

    CI->>SY: loop-sync --json
    SY->>FS: Read LOOP.md & STATE.md
    SY-->>CI: DriftReport (Score & Issues)
    Note over CI: If score < 70, fail build

    CI->>CT: loop-context --check --ledger run.json
    CT-->>CI: Decision (CONTINUE / ESCALATE)
    Note over CI: If ESCALATE, trigger human triage
```
*Sources: [scripts/ci-validate-gates.sh:37-46](), [tools/loop-sync/src/cli.ts:78-81](), [tools/loop-context/src/cli.ts:138-138]()*

### Summary of Commands

| Command | Purpose |
| :--- | :--- |
| `loop-sync .` | Check local project for configuration drift. |
| `loop-sync --auto-fix` | Attempt to resolve detected inconsistencies. |
| `loop-context --check` | Verify if the current agent run has exceeded safety limits. |
| `loop-context --inject` | Prepare the "memory" block for the next LLM turn. |
| `loop-context --summary` | Get a human-readable report of current progress. |

*Sources: [tools/loop-sync/src/cli.ts:35-64](), [tools/loop-context/src/cli.ts:90-122]()*

---

# Page: goal-audit & loop-mcp-server: Goal Readiness and MCP Runtime

# goal-audit & loop-mcp-server: Goal Readiness and MCP Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/add-adopter.yml](.github/ISSUE_TEMPLATE/add-adopter.yml)
- [.github/workflows/publish-goal-audit-bootstrap.yml](.github/workflows/publish-goal-audit-bootstrap.yml)
- [.github/workflows/release-goal-audit.yml](.github/workflows/release-goal-audit.yml)
- [examples/mcp/loop-engineering.mcp.json](examples/mcp/loop-engineering.mcp.json)
- [tools/goal-audit/README.md](tools/goal-audit/README.md)
- [tools/goal-audit/dist/auditor.d.ts](tools/goal-audit/dist/auditor.d.ts)
- [tools/goal-audit/dist/auditor.d.ts.map](tools/goal-audit/dist/auditor.d.ts.map)
- [tools/goal-audit/dist/auditor.js](tools/goal-audit/dist/auditor.js)
- [tools/goal-audit/dist/auditor.js.map](tools/goal-audit/dist/auditor.js.map)
- [tools/goal-audit/dist/cli.d.ts](tools/goal-audit/dist/cli.d.ts)
- [tools/goal-audit/dist/cli.d.ts.map](tools/goal-audit/dist/cli.d.ts.map)
- [tools/goal-audit/dist/cli.js](tools/goal-audit/dist/cli.js)
- [tools/goal-audit/dist/cli.js.map](tools/goal-audit/dist/cli.js.map)
- [tools/goal-audit/package.json](tools/goal-audit/package.json)
- [tools/goal-audit/test/auditor.test.mjs](tools/goal-audit/test/auditor.test.mjs)
- [tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md](tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md)
- [tools/goal-audit/test/fixtures/good-goal-project/GOAL.md](tools/goal-audit/test/fixtures/good-goal-project/GOAL.md)
- [tools/goal-audit/test/fixtures/good-goal-project/package.json](tools/goal-audit/test/fixtures/good-goal-project/package.json)
- [tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md](tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md)
- [tools/mcp-server/README.md](tools/mcp-server/README.md)
- [tools/mcp-server/dist/index.d.ts](tools/mcp-server/dist/index.d.ts)
- [tools/mcp-server/dist/index.js](tools/mcp-server/dist/index.js)
- [tools/mcp-server/dist/resolver.d.ts](tools/mcp-server/dist/resolver.d.ts)
- [tools/mcp-server/dist/resolver.js](tools/mcp-server/dist/resolver.js)
- [tools/mcp-server/package-lock.json](tools/mcp-server/package-lock.json)
- [tools/mcp-server/package.json](tools/mcp-server/package.json)
- [tools/mcp-server/src/index.ts](tools/mcp-server/src/index.ts)
- [tools/mcp-server/src/resolver.ts](tools/mcp-server/src/resolver.ts)
- [tools/mcp-server/test/server.test.mjs](tools/mcp-server/test/server.test.mjs)

</details>



This section documents two specialized tools in the `loop-engineering` ecosystem: `goal-audit`, which focuses on the readiness of one-shot `/goal` workflows, and `loop-mcp-server`, which provides a runtime interface for AI agents to query loop patterns, skills, and state using the Model Context Protocol (MCP).

## goal-audit: Goal Readiness Scoring

The `goal-audit` tool is a companion to `loop-audit` designed specifically for **Goal Engineering** (the practice of using `/goal` or `run-until-done` workflows in tools like Grok or Claude Code) [[tools/goal-audit/package.json:4-4]](). It evaluates a project's readiness for autonomous goal execution by calculating a **Goal Readiness Score (G0–G3)** based on the presence of specific safety and observability primitives.

### Scoring Levels (G0–G3)
The auditor looks for "GoalSignals" to determine the level of autonomy a project can safely support:
*   **G0 (Inert):** No goal infrastructure detected.
*   **G1 (Observed):** Basic `GOAL.md` or equivalent exists.
*   **G2 (Budgeted):** Cost controls and constraints are defined.
*   **G3 (Verified):** Automated verification and safety guardrails are fully active.

### Key Detection Signals
The tool scans for the following entities:
1.  **GOAL.md:** The primary intent document [[tools/goal-audit/test/fixtures/good-goal-project/GOAL.md:1-1]]().
2.  **goal-verifier:** A skill defined to confirm completion (e.g., in `skills/goal-verifier/SKILL.md`) [[tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md:1-5]]().
3.  **goal-budget:** Detection of token caps or cost constraints to prevent "Token Burn" failure modes.
4.  **AGENTS.md:** Definitions of sub-agents or the Maker/Checker split [[tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md:1-1]]().

### Usage
```bash
npx @cobusgreyling/goal-audit . --suggest
```

**Sources:** [tools/goal-audit/package.json:1-49](), [tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md:1-5]()

---

## loop-mcp-server: Runtime MCP Interface

The `loop-mcp-server` is an MCP-compliant server that exposes the `loop-engineering` framework as a set of runtime-queryable resources and tools [[tools/mcp-server/README.md:3-5]](). This allows AI agents (like Claude Code or Grok) to dynamically discover patterns and skills without requiring the entire documentation to be injected into the initial prompt context.

### Architecture and Data Flow

The server follows a "Resolver" architecture, where protocol handlers in `index.ts` delegate filesystem operations to `resolver.ts`.

**Loop MCP Data Flow**
```mermaid
graph TD
    subgraph "AI Agent Space"
        "Agent[AI Agent]" -- "JSON-RPC (stdio)" --> "Transport[StdioServerTransport]"
    end

    subgraph "loop-mcp-server (Code Entity Space)"
        "Transport" --> "Index[src/index.ts]"
        "Index" -- "calls" --> "Resolver[src/resolver.ts]"
        
        "Resolver" -- "reads" --> "Registry[patterns/registry.yaml]"
        "Resolver" -- "reads" --> "Skills[skills/*/SKILL.md]"
        "Resolver" -- "reads" --> "State[STATE.md]"
    end

    subgraph "Filesystem"
        "Registry"
        "Skills"
        "State"
    end
```
**Sources:** [tools/mcp-server/src/resolver.ts:1-187](), [tools/mcp-server/dist/index.js:1-102](), [tools/mcp-server/README.md:77-94]()

### Resource Schema (loop://)
The server implements a custom URI scheme to serve loop primitives [[tools/mcp-server/dist/index.js:11-102]]():

| URI | Implementation Function | Description |
|-----|-------------------------|-------------|
| `loop://registry` | `loadRegistry()` | Full pattern registry (metadata, costs, phases) |
| `loop://config` | `loadLoopConfig()` | Content of `LOOP.md` |
| `loop://budget` | `loadBudget()` | Content of `loop-budget.md` |
| `loop://run-log` | `loadRunLog()` | Run history from `loop-run-log.md` |
| `loop://patterns/{id}` | `loadPatternDoc()` | Detailed markdown for a specific pattern |
| `loop://skills/{name}` | `loadSkill()` | `SKILL.md` content for the named skill |
| `loop://state/{file}` | `loadState()` | Content of specific state files (e.g., `STATE.md`) |

**Sources:** [tools/mcp-server/src/resolver.ts:85-166](), [tools/mcp-server/dist/index.js:11-102](), [tools/mcp-server/README.md:36-48]()

### Available Tools
The server exposes several tools that allow agents to perform logic-based queries [[tools/mcp-server/dist/index.js:104-154]]():

*   **`loop_list_patterns`**: Returns a summary of all available patterns from the registry [[tools/mcp-server/dist/index.js:104-121]]().
*   **`loop_list_skills`**: Scans `.grok/skills`, `.claude/skills`, and `skills/` directories to list available capabilities [[tools/mcp-server/src/resolver.ts:106-130]]().
*   **`loop_recommend_pattern`**: Takes a use-case description and maps it to the most appropriate pattern ID.
*   **`loop_estimate_cost`**: Provides token cost projections for a pattern at different readiness levels (L1, L2, or L3).

### Safety and Resolution Logic
The `resolver.ts` includes strict path validation to prevent directory traversal attacks. The `assertSafeSegment` function ensures that pattern IDs and state file names do not contain path separators or ".." segments [[tools/mcp-server/src/resolver.ts:15-19]]().

The project root is determined via the `resolveProjectRoot` function, which prioritizes the `LOOP_PROJECT_ROOT` environment variable [[tools/mcp-server/src/resolver.ts:36-41]]().

**Resolver Implementation Bridge**
```mermaid
classDiagram
    class "McpServer[dist/index.js]" {
        +resource(name, uri, handler)
        +tool(name, desc, schema, handler)
    }
    class "Resolver[src/resolver.ts]" {
        +loadRegistry(root)
        +listSkills(root)
        +loadState(root, file)
        +assertSafeSegment(name, label)
    }
    "McpServer[dist/index.js]" ..> "Resolver[src/resolver.ts]" : "delegates to"
```
**Sources:** [tools/mcp-server/src/resolver.ts:15-19](), [tools/mcp-server/src/resolver.ts:36-41](), [tools/mcp-server/dist/index.js:6-9]()

### Configuration
To use the server in an MCP client, the following configuration is used:
```json
{
  "mcpServers": {
    "loop-engineering": {
      "command": "npx",
      "args": ["-y", "@cobusgreyling/loop-mcp-server"],
      "env": {
        "LOOP_PROJECT_ROOT": "."
      }
    }
  }
}
```
**Sources:** [tools/mcp-server/README.md:20-34]()

---

# Page: Safety, Operations & Observability

# Safety, Operations & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/loop-design-checklist.md](docs/loop-design-checklist.md)
- [docs/operating-loops.md](docs/operating-loops.md)
- [docs/safety.md](docs/safety.md)
- [patterns/post-merge-cleanup.md](patterns/post-merge-cleanup.md)
- [starters/minimal-loop/LOOP.md](starters/minimal-loop/LOOP.md)
- [templates/SKILL.md.loop-constraints](templates/SKILL.md.loop-constraints)
- [templates/loop-constraints.md](templates/loop-constraints.md)
- [tools/loop-audit/dist/auditor.d.ts](tools/loop-audit/dist/auditor.d.ts)

</details>



This section provides a high-level overview of the frameworks and tools used to ensure loops are production-ready. While the core of loop engineering is automation, the "engineering" discipline is defined by how we handle safety guardrails, manage operational costs, log execution history, and mitigate known failure modes.

## Purpose & Scope

Operating loops requires moving from manual prompting to a system of **recursive goals**. This shift necessitates a robust operational layer to prevent "Cognitive Surrender" (letting the loop run without human judgment) and "Comprehension Debt" (shipping code that no one understands).

The following sections detail the three pillars of loop operations:
1.  **Safety & Guardrails**: Preventing unauthorized access and dangerous code changes.
2.  **Operations & Observability**: Tracking costs, performance, and health.
3.  **Failure Handling**: Categorizing and mitigating systemic risks.

---

## Safety & Guardrails

Safety in loop engineering is enforced through a combination of path denylists, restricted connector scopes, and machine-readable constraints. A primary rule is that loops must never auto-edit sensitive files such as `.env`, `auth/**`, or `payments/**` [docs/safety.md:5-22]().

### Core Safety Mechanisms
*   **Path Denylist**: Enforced in the `minimal-fix` and implementer skills to prevent modification of secrets, infrastructure (Terraform/K8s), or core billing logic [docs/safety.md:24-27]().
*   **Loop Constraints**: The `loop-constraints.md` file provides binding rules that the `loop-constraints` skill reads at the start of every run [templates/loop-constraints.md:1-5](). This includes "Never auto-merge to main" and "Max 3 fix attempts" [templates/loop-constraints.md:9-20]().
*   **Auto-Merge Policy**: The default policy is **no auto-merge** [docs/safety.md:30-30](). Auto-merge is only permitted for trivial, allowlisted paths like documentation typos or lint fixes in test files [docs/safety.md:34-39]().
*   **Least Privilege (MCP)**: Connectors like GitHub or Slack are scoped to the minimum necessary permissions (e.g., read-only for issue discovery, write-access limited to comments) [docs/safety.md:43-52]().

For details, see [Safety & Guardrails](#6.1).

**Sources:** [docs/safety.md:1-103](), [templates/loop-constraints.md:1-33](), [templates/SKILL.md.loop-constraints:1-49]()

---

## Operating Loops: Cost, Logging & Metrics

Observability transforms a "black box" agent into a transparent system. We use structured logging and budget files to ensure loops remain within financial and operational limits.

### Operational Primitives
*   **Token Budgeting**: The `loop-budget.md` file (referenced in `LOOP.md`) defines daily limits for tokens and sub-agent spawns per pattern [starters/minimal-loop/LOOP.md:14-17]().
*   **Run Logging**: Every run should append an entry to `loop-run-log.md`, tracking duration, items found, and token estimates [docs/operating-loops.md:50-63]().
*   **Kill Switches**: Loops are designed with immediate pauses via labels like `loop-pause-all`. The `loop-constraints` skill is explicitly tasked with checking this flag and exiting immediately if active [templates/SKILL.md.loop-constraints:15-15](), [starters/minimal-loop/LOOP.md:19-19]().

### Bridge: From Operations to Code
The following diagram illustrates how operational constraints in markdown files are enforced by specific code entities and skills.

**Loop Observability & Constraint Flow**
```mermaid
graph TD
    subgraph "Filesystem (State & Config)"
        BUDGET["loop-budget.md"]
        LOG["loop-run-log.md"]
        CONSTRAINTS["loop-constraints.md"]
    end

    subgraph "Code Entities (Enforcement)"
        COST_CLI["loop-cost CLI"]
        AUDIT_CLI["loop-audit CLI"]
        CONSTRAINTS_SKILL["loop-constraints (Skill)"]
        BUDGET_SKILL["loop-budget (Skill)"]
    end

    BUDGET --> COST_CLI
    COST_CLI -- "Validates Spend" --> LOG
    AUDIT_CLI -- "Signals: cost/constraints" --> BUDGET_SKILL
    CONSTRAINTS --> CONSTRAINTS_SKILL
    CONSTRAINTS_SKILL -- "Binding Rules" --> ACTION_SKILLS["Action Skills (minimal-fix)"]
    BUDGET_SKILL -- "Checks Cap" --> LOG
```

For details, see [Operating Loops: Cost, Logging & Metrics](#6.2).

**Sources:** [docs/operating-loops.md:1-125](), [starters/minimal-loop/LOOP.md:14-25](), [tools/loop-audit/dist/auditor.d.ts:46-55]()

---

## Failure Mode Catalog

Loops can fail in predictable ways. The framework identifies 11 named failure modes, categorized by severity from S1 (Annoying) to S3 (Critical).

### Common Failure Modes
| Mode | Severity | Cause | Mitigation |
| :--- | :--- | :--- | :--- |
| **Infinite Fix Loop** | S2 | Weak verifier or flaky tests | `loop-constraints` attempt limit (Max 3) [templates/loop-constraints.md:20-20]() |
| **State Rot** | S2 | No prune step at end of run | `loop-triage` prune discipline [docs/loop-design-checklist.md:39-39]() |
| **Token Burn** | S1 | Sub-minute cadence | `loop-budget` skill and daily caps [docs/operating-loops.md:31-35]() |
| **Over-Reach** | S2 | No path restrictions | `loop-constraints.md` Path Denylist [templates/loop-constraints.md:13-14]() |

### Bridge: Failure Detection in Code
This diagram shows how specific code signals and skills are designed to catch or prevent these failure modes.

**Failure Mitigation Mapping**
```mermaid
graph LR
    subgraph "Failure Mode"
        FL_INF["Infinite Fix Loop"]
        FL_OR["Over-Reach"]
        FL_TB["Token Burn"]
    end

    subgraph "Code/Pattern Mitigation"
        V_SEP["Maker/Checker Split"]
        C_ENFORCE["loop-constraints skill"]
        B_CHECK["loop-budget skill"]
    end

    FL_INF -- "Mitigated by" --> V_SEP
    FL_OR -- "Mitigated by" --> C_ENFORCE
    FL_TB -- "Mitigated by" --> B_CHECK

    V_SEP -- "Verified by" --> AUDIT["loop-audit (verifier signal)"]
    C_ENFORCE -- "Reads" --> CONSTR_FILE["loop-constraints.md"]
    B_CHECK -- "Reads" --> BUDG_FILE["loop-budget.md"]
```

For details, see [Failure Mode Catalog](#6.3).

**Sources:** [docs/loop-design-checklist.md:90-98](), [tools/loop-audit/dist/auditor.d.ts:14-16](), [templates/SKILL.md.loop-constraints:35-41]()

---

# Page: Safety & Guardrails

# Safety & Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QUICKSTART.md](docs/QUICKSTART.md)
- [docs/safety.md](docs/safety.md)
- [examples/claude-code/constraints.md](examples/claude-code/constraints.md)
- [examples/codex/constraints.md](examples/codex/constraints.md)
- [examples/cursor/README.md](examples/cursor/README.md)
- [examples/cursor/constraints.md](examples/cursor/constraints.md)
- [examples/grok/constraints.md](examples/grok/constraints.md)
- [templates/SKILL.md.loop-constraints](templates/SKILL.md.loop-constraints)
- [templates/loop-constraints.md](templates/loop-constraints.md)
- [tools/loop-audit/dist/auditor.d.ts](tools/loop-audit/dist/auditor.d.ts)

</details>



Safety in loop engineering is the practice of replacing manual oversight with automated, multi-layered guardrails. Because loops operate recursively and often unattended, they require explicit boundaries to prevent budget exhaustion, code corruption, and security exfiltration. This framework moves safety from "prompt instructions" into structural constraints, state-driven limits, and isolated execution environments.

### The Safety Hierarchy

The safety model follows a tiered approach based on the loop's **Readiness Level** (L1–L3). As a loop gains more autonomy, the technical guardrails must transition from simple reporting to strict enforcement of denylists and automated kill-switches.

| Level | Autonomy | Primary Safety Mechanism |
|-------|----------|--------------------------|
| **L1 — Report** | Read-only | Human review of `STATE.md` |
| **L2 — Assisted** | Write (PRs) | Verifier sub-agent + Worktree isolation |
| **L3 — Unattended**| Auto-merge | Path denylists + Token budget + Human gates |

Sources: [docs/QUICKSTART.md:121-128](), [docs/safety.md:86-95]()

---

## Machine-Readable Constraints

For runtime enforcement, loops utilize the `loop-constraints.md` file and the corresponding `loop-constraints` skill. This pair ensures that rules are not just documented but are actively loaded into the agent's context at the start of every execution cycle.

### Implementation: The `loop-constraints` Skill
The `loop-constraints` skill ([templates/SKILL.md.loop-constraints:1-7]()) is defined as a high-priority skill that must run **before** triage or any action skill. It performs the following sequence:
1.  **Read:** Accesses `loop-constraints.md` from the project root [templates/SKILL.md.loop-constraints:13]().
2.  **Circuit Breaker:** Checks if `loop-pause-all` is active and exits immediately if true [templates/SKILL.md.loop-constraints:15]().
3.  **Context Injection:** Loads every rule into working memory to apply to subsequent actions [templates/SKILL.md.loop-constraints:14-16]().

### The `loop-constraints.md` Schema
This file uses plain English rules that the agent treats as binding contracts.
- **Push & Merge:** "Never auto-merge to main without human approval" [templates/loop-constraints.md:9]().
- **Path Denylist:** "Never edit .env, auth/, payments/, secrets/" [templates/loop-constraints.md:13]().
- **Attempt Limits:** "Max 3 fix attempts per item; escalate after" [templates/loop-constraints.md:20]().

Sources: [templates/loop-constraints.md:1-33](), [templates/SKILL.md.loop-constraints:1-49](), [examples/grok/constraints.md:1-20]()

---

## Path Denylist & Over-Reach Protection

Loops must be strictly prohibited from modifying sensitive infrastructure or security-critical code. This is enforced by encoding a denylist in `loop-constraints.md` and the `loop-constraints` skill.

### Prohibited Paths
The following patterns must never be auto-edited without explicit human approval:
- **Secrets:** `.env`, `.env.*`, `**/secrets/**`, `**/credentials/**`, `**/*_key*`, `**/*_secret*` [docs/safety.md:9-15]().
- **Infrastructure:** `.terraform/**`, `k8s/production/**` [docs/safety.md:16-17]().
- **Security/Finance:** `auth/**`, `payments/**`, `billing/**` [docs/safety.md:19-21]().
- **Database:** `**/migrations/**` (unless using a specialized migration loop) [docs/safety.md:18]().

### Over-Reach Mitigation Logic
If a loop identifies a fix within a denylisted path, it is required to stop and escalate to a human [docs/safety.md:26](). This is mechanically enforced by the `loop-constraints` skill which monitors file paths before any `edit` tool is invoked [templates/SKILL.md.loop-constraints:21-22]().

Sources: [docs/safety.md:5-27](), [templates/loop-constraints.md:12-14](), [templates/SKILL.md.loop-constraints:44-46]()

---

## Auto-Merge Policy & Allowlist

The default policy for all loops is **No Auto-Merge** [docs/safety.md:30](). Auto-merge is an L3 capability that requires an explicit allowlist and strictly defined "trivial" paths.

### Auto-Merge Decision Table
| Allowed (Trivial) | Prohibited (High Risk) |
|-------------------|------------------------|
| Typo fixes in `docs/` or comments | Any behavior/logic changes |
| Lint fixes in test files only | Dependency version bumps |
| Import ordering | Lockfile (`package-lock.json`) changes |
| Config in allowlisted `docs/` paths | Any denylist path |

Sources: [docs/safety.md:28-41](), [templates/loop-constraints.md:7-10]()

---

## MCP Connector Least-Privilege

Model Context Protocol (MCP) connectors provide the "hands" for the loop. Safety is maintained by scoping these connectors to the minimum permissions required.

### Least-Privilege Scoping Table

| Connector | Read | Write |
|-----------|------|-------|
| **GitHub** | issues, PRs, checks | comment, label (no merge by default) |
| **Linear** | team issues | comment, status (no delete) |
| **Slack** | channel history | post to `#loop-escalations` only |
| **Database**| — | no production write from loops |

Sources: [docs/safety.md:43-52]()

---

## The Maker/Checker Split (Verifier Pattern)

A core safety requirement for L2+ loops is the structural separation of the agent proposing a change (the Maker) and the agent validating it (the Checker).

### Verification Implementation
- **Isolation:** The Verifier must run tests to ensure the environment is clean [templates/loop-constraints.md:17]().
- **Independence:** The `loop-verifier` skill defines the contract for approval (APPROVE / REJECT / ESCALATE_HUMAN).
- **Mechanical Enforcement:** Attempt limits are logged to `loop-ledger.json` and checked via `loop-context --check` before any retry [templates/loop-constraints.md:21]().

### Safety Data Flow: Constraints to Execution
This diagram illustrates how the `loop-constraints` skill bridges the gap between the natural language rules in `loop-constraints.md` and the runtime execution of other skills.

```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        LC_MD["loop-constraints.md"]
        SAFETY_DOC["docs/safety.md"]
    end

    subgraph "Code Entity Space (Enforcement)"
        S_CON["SKILL: loop-constraints"]
        S_TRI["SKILL: loop-triage"]
        S_FIX["SKILL: minimal-fix"]
        L_LEDGER["loop-ledger.json"]
    end

    LC_MD --> S_CON
    SAFETY_DOC -- "Defaults" --> S_CON
    S_CON -- "Inject Rules" --> S_TRI
    S_CON -- "Path Denylist" --> S_FIX
    S_FIX -- "Log Attempt" --> L_LEDGER
    L_LEDGER -- "Attempt Count" --> S_CON
```

Sources: [templates/SKILL.md.loop-constraints:35-41](), [templates/loop-constraints.md:21](), [examples/cursor/constraints.md:39-45]()

---

## Pre-Flight Safety Checklist

Before promoting a loop to **L3 (Unattended)**, it must pass the following audit:

1.  **Denylist Enforced:** Are the paths in `docs/safety.md` blocked in `loop-constraints.md`? [docs/safety.md:90]()
2.  **Budget Active:** Is `loop-budget.md` present with a daily cap? [templates/loop-constraints.md:28]()
3.  **Kill Switch:** Is the `loop-pause-all` check active in the constraints skill? [templates/SKILL.md.loop-constraints:15]()
4.  **Attempt Caps:** Is the loop configured to escalate after 3 failed attempts? [templates/loop-constraints.md:20]()
5.  **Secrets Hygiene:** Does the triage skill redact potential secrets before writing to `STATE.md`? [docs/safety.md:68-69]()

### Safety Infrastructure Overview
This diagram maps the safety requirements to the operational files and skills that enforce them.

```mermaid
graph LR
    subgraph "Policy (loop-constraints.md)"
        DENY["Path Denylist"]
        BUDGET["Token Cap"]
        GATES["Human Gates"]
    end

    subgraph "Enforcement (Skills)"
        S_CON["loop-constraints"]
        S_BUD["loop-budget"]
        S_TRI["loop-triage"]
    end

    subgraph "Observability (Files)"
        F_LOG["loop-run-log.md"]
        F_STATE["STATE.md"]
    end

    DENY --> S_CON
    BUDGET --> S_BUD
    S_BUD --> F_LOG
    GATES --> S_TRI
    S_TRI --> F_STATE
    S_CON -- "Pre-flight Check" --> S_TRI
```

Sources: [templates/loop-constraints.md:1-30](), [docs/safety.md:85-95](), [templates/SKILL.md.loop-constraints:35-41]()

---

## Secrets & Flake Safety

### Secrets Hygiene
- **Prompts:** Never include raw API keys or credentials in scheduler prompts (`/loop` or GitHub Action env) [docs/safety.md:67]().
- **Logs:** Triage skills must scan for and redact high-entropy strings from CI logs before persisting them to `STATE.md` or `loop-run-log.md` [docs/safety.md:68-70]().

### Flake Handling
Loops are prohibited from "fixing" intermittent test failures by:
1.  Increasing timeouts blindly without a root-cause analysis [docs/safety.md:74]().
2.  Disabling failing tests to make CI green [docs/safety.md:73]().
3.  Retrying without code changes; these must be escalated after the 3-attempt limit is reached [templates/loop-constraints.md:20-21]().

Sources: [docs/safety.md:65-76](), [templates/loop-constraints.md:17-21](), [templates/SKILL.md.loop-constraints:47-48]()

---

# Page: Operating Loops: Cost, Logging & Metrics

# Operating Loops: Cost, Logging & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STATE.md](STATE.md)
- [docs/loop-design-checklist.md](docs/loop-design-checklist.md)
- [docs/operating-loops.md](docs/operating-loops.md)
- [loop-budget.md](loop-budget.md)
- [loop-run-log.md](loop-run-log.md)
- [patterns/changelog-drafter.md](patterns/changelog-drafter.md)
- [patterns/post-merge-cleanup.md](patterns/post-merge-cleanup.md)
- [starters/changelog-drafter/changelog-drafter-state.md.example](starters/changelog-drafter/changelog-drafter-state.md.example)
- [starters/minimal-loop/LOOP.md](starters/minimal-loop/LOOP.md)

</details>



This section covers the operational requirements for running loops in production. It details the mechanisms for token budgeting, the schema for run logging, and the metrics used to monitor loop health. Transitioning a loop from a local experiment to a production automation requires moving through the L1→L2→L3 upgrade path while maintaining strict observability.

## Token Budgeting & `loop-budget.md`

Every loop must operate within defined financial and resource boundaries. The `loop-budget.md` file serves as the source of truth for these constraints [loop-budget.md:1-25]().

### Budget Structure
The budget defines limits across three primary axes to prevent "Token Burn" failure modes:
1.  **Max runs/day**: Limits the frequency of execution to prevent runaway scheduling costs (e.g., 1 run/day for Triage vs 96 for CI Audit) [loop-budget.md:7-11]().
2.  **Max tokens/day**: Sets a hard ceiling on LLM consumption [loop-budget.md:7-11]().
3.  **Max sub-agent spawns**: Controls the depth of recursive tool calls or helper agent creation (e.g., L1 loops are restricted to 0 spawns) [loop-budget.md:7-11]().

### Budget Enforcement Flow
The `loop-budget` skill performs runtime checks against these limits. If a budget is exceeded, the loop is designed to:
*   Pause schedulers or disable high-cadence workflows [loop-budget.md:15-15]().
*   Append a failure event to the `loop-run-log.md` [loop-budget.md:16-16]().
*   Open a maintainer issue for human intervention [loop-budget.md:17-17]().

### Cost Estimation Logic
The `loop-cost` tool uses pattern registry data to project spend [docs/operating-loops.md:9-10](). It evaluates scenarios based on the intensity of the run:
*   **No-op**: Cost when the loop exits early because no work is found (~5k tokens) [docs/operating-loops.md:35-35]().
*   **Report**: Cost of a full triage without taking action (~50k tokens) [docs/operating-loops.md:31-31]().
*   **Action**: Cost of full implementation and verification (~200k tokens) [docs/operating-loops.md:27-27]().

Sources: [loop-budget.md:1-25](), [docs/operating-loops.md:1-47](), [starters/minimal-loop/LOOP.md:14-20]()

## Run Logging & `loop-run-log.md`

The `loop-run-log.md` is an append-only JSON-in-Markdown file that provides a machine-readable audit trail of loop activity [loop-run-log.md:1-41]().

### JSON Schema
Each entry in the log follows a strict schema to allow for automated dashboarding and metrics collection:
| Field | Type | Description |
| :--- | :--- | :--- |
| `run_id` | ISO8601 | Unique timestamp of the run start [loop-run-log.md:9-9](). |
| `pattern` | string | The pattern name (e.g., `daily-triage`) [loop-run-log.md:10-10](). |
| `duration_s` | number | Execution time in seconds [loop-run-log.md:11-11](). |
| `tokens_estimate` | number | Estimated token consumption for the run [loop-run-log.md:15-15](). |
| `outcome` | enum | `report-only`, `fix-proposed`, `escalated`, or `no-op` [loop-run-log.md:16-16](). |
| `readiness_score` | number | The `loop-audit` score at the time of the run [loop-run-log.md:24-24](). |

### Log Maintenance
Logs should be updated at the end of every execution. Best practices include:
1.  **Insertion**: Appending new JSON objects after the `<!-- Loop appends below this line -->` marker [loop-run-log.md:22-22]().
2.  **Pruning**: Automatically removing entries older than 30 days to maintain file performance [loop-run-log.md:3-3]().

Sources: [loop-run-log.md:1-41](), [docs/operating-loops.md:48-63]()

## Operational Data Flow

The following diagram illustrates how the loop interacts with budget and log entities during a single execution cycle.

### Loop Runtime Observability Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        S["Scheduler (.github/workflows/daily-triage.yml)"]
        LB["loop-budget.md"]
        LRL["loop-run-log.md"]
        LC["loop-cost CLI"]
        ST["STATE.md"]
    end

    subgraph "Natural Language Space"
        User["Operator"]
    end

    User -- "npx loop-cost" --> LC
    LC -- "reads" --> LB
    S -- "1. Check Budget" --> LB
    S -- "2. Check Kill Switch" --> ST
    S -- "3. Execute Skill" --> Skill["SKILL.md"]
    Skill -- "4. Update State" --> ST
    S -- "5. Append Result" --> LRL
```
Sources: [loop-budget.md:1-25](), [loop-run-log.md:1-41](), [STATE.md:1-23](), [starters/minimal-loop/LOOP.md:14-20]()

## The L1→L2→L3 Upgrade Path

Loops evolve through three readiness levels, increasing in autonomy as they demonstrate reliability [docs/loop-design-checklist.md:79-88]().

### Level 1: Report-Only (Low Risk)
*   **Behavior**: Scans environment, updates `STATE.md`, and notifies humans. No automated code changes [docs/loop-design-checklist.md:84-84]().
*   **Verification**: Human acts as the primary verifier.
*   **Example**: Initial `daily-triage` setup [starters/minimal-loop/LOOP.md:7-7]().

### Level 2: Assisted Action (Medium Risk)
*   **Behavior**: Proposes changes (e.g., worktrees or PRs) but requires human approval to merge [docs/loop-design-checklist.md:85-85]().
*   **Verification**: Automated `loop-verifier` performs checks before human review.
*   **Example**: `changelog-drafter` producing a `RELEASE_NOTES_DRAFT.md` [patterns/changelog-drafter.md:32-36]().

### Level 3: Autonomous (High Risk)
*   **Behavior**: Executes end-to-end changes, including auto-merging for allowlisted tasks [docs/loop-design-checklist.md:86-86]().
*   **Verification**: Strict "Maker/Checker" split with independent verifier agents.
*   **Safety**: Requires high readiness scores (≥ 58) and full cost observability [STATE.md:7-7]().

Sources: [docs/loop-design-checklist.md:79-98](), [docs/operating-loops.md:113-125](), [STATE.md:7-7]()

## Emergency Procedures: Pause & Kill Switches

Operational safety requires the ability to immediately halt loop activity without modifying code.

### Kill Switches
*   **Global Pause**: Adding the `loop-pause-all` label to the repository or setting a flag in `STATE.md` triggers an immediate exit [loop-budget.md:21-22] [starters/minimal-loop/LOOP.md:19-19]().
*   **Human Handoff**: Loops must escalate and stop acting when encountering high-risk paths like security-related changes or major version bumps [patterns/changelog-drafter.md:79-86]().

### Operational Escalation
A loop must escalate to a human when:
1.  **Budget Exceeded**: Token consumption mid-week hits >80% of the cap [docs/operating-loops.md:90-90]().
2.  **Verification Failure**: The same item is escalated 2+ times in 48h or fails tests repeatedly [docs/operating-loops.md:92-92]().
3.  **High False Positives**: Triage error rate exceeds 30% [docs/operating-loops.md:91-91]().

### System Entity Mapping
The following diagram maps operational concepts to specific file entities used in the codebase.

```mermaid
graph LR
    subgraph "Operational Concept"
        Budget["Token Budgeting"]
        Logging["Audit Logging"]
        State["Current Status"]
        Cost["Cost Estimation"]
    end

    subgraph "Code Entity (File/Tool)"
        F1["loop-budget.md"]
        F2["loop-run-log.md"]
        F3["STATE.md"]
        T1["@cobusgreyling/loop-cost"]
        F4["changelog-drafter-state.md"]
    end

    Budget --- F1
    Logging --- F2
    State --- F3
    State --- F4
    Cost --- T1
    T1 -.-> F1
```
Sources: [loop-budget.md:1-25](), [loop-run-log.md:1-41](), [STATE.md:1-23](), [starters/changelog-drafter/changelog-drafter-state.md.example:1-26]()

---

# Page: Failure Mode Catalog

# Failure Mode Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-loop-context.yml](.github/workflows/release-loop-context.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [patterns/ci-sweeper.md](patterns/ci-sweeper.md)
- [scripts/ci-validate-gates.sh](scripts/ci-validate-gates.sh)
- [stories/README.md](stories/README.md)
- [stories/quant-loop-out-of-time.md](stories/quant-loop-out-of-time.md)
- [stories/quant-loop-the-verifier-problem.md](stories/quant-loop-the-verifier-problem.md)
- [templates/SKILL.md.loop-guard](templates/SKILL.md.loop-guard)
- [tools/loop-context/README.md](tools/loop-context/README.md)
- [tools/loop-context/dist/cli.d.ts](tools/loop-context/dist/cli.d.ts)
- [tools/loop-context/dist/context-manager.d.ts](tools/loop-context/dist/context-manager.d.ts)
- [tools/loop-context/dist/context-manager.js](tools/loop-context/dist/context-manager.js)
- [tools/loop-init/README.md](tools/loop-init/README.md)
- [tools/loop-init/test/cli.test.mjs](tools/loop-init/test/cli.test.mjs)

</details>



This page documents the 11 named failure modes identified in the loop-engineering framework. Designing loops is a shift from manual prompting to system orchestration; consequently, failures move from "bad prompt results" to "systemic regressions." This catalog serves as a debugging guide and a design-time checklist to ensure loops remain safe, cost-effective, and comprehensible.

## Classification Schema

Failures are classified by severity to prioritize mitigation efforts in `SKILL.md` authoring and `STATE.md` schema design.

| Severity | Meaning |
| :--- | :--- |
| **S1 — Annoying** | Wasted time or tokens; no direct harm to codebase or users. |
| **S2 — Harmful** | Wrong code merged, incorrect tickets created, or developer productivity lowered via alert fatigue. |
| **S3 — Critical** | Security vulnerabilities introduced, data loss, or production outages. |

Sources: [docs/failure-modes.md:5-12]()

---

## 1. Infinite Fix Loop
**Severity**: S2
**Symptom**: A loop (e.g., CI Sweeper) attempts to fix the same PR or CI failure repeatedly (5+ times) without convergence.

*   **Causes**: The verifier is too weak or shares the same context as the implementer [docs/failure-modes.md:22-22](); a flaky test is misdiagnosed as a regression [docs/failure-modes.md:24-24]().
*   **Mitigations**: 
    *   Implement a hard cap on attempts (typically 3) recorded in the state file [docs/failure-modes.md:27-30]().
    *   Use the `loop-guard` skill which records every attempt in `loop-ledger.json` and runs `loop-context --check` to detect stagnation [tools/loop-init/README.md:34-39]().

## 2. State Rot
**Severity**: S1 → S2
**Symptom**: The `STATE.md` file contains references to merged PRs, deleted branches, or closed issues.

*   **Causes**: Missing "prune" logic at the end of a run; state file not being read/parsed at the start of a session [docs/failure-modes.md:41-42]().
*   **Mitigations**: 
    *   Enforce a prune step that validates IDs against live APIs (GitHub/Linear) [docs/failure-modes.md:46-47]().
    *   Use `loop-sync` to detect drift between `STATE.md` and actual project status [package.json:11-11]().

## 3. Verifier Theater
**Severity**: S2
**Symptom**: The Verifier sub-agent reports `APPROVE` or "looks good," but the code fails CI or contains obvious logic flaws.

*   **Causes**: Vague instructions in the `loop-verifier` skill; the verifier doesn't actually execute the test suite [docs/failure-modes.md:59-60]().
*   **Mitigations**: 
    *   The verifier must be configured to run `npm test` or `pytest` and ingest the stdout [docs/failure-modes.md:64-64]().
    *   Instructional bias: Prompt the verifier to "find reasons to reject" rather than "verify it works" [docs/failure-modes.md:65-65]().
    *   In domains like Quant Research, replace LLM-as-verifier with a numerical checker (e.g., Sharpe ratio on out-of-sample data) [stories/quant-loop-the-verifier-problem.md:41-43]().

## 4. Notification Fatigue
**Severity**: S1 → S2
**Symptom**: Slack/email channels are flooded with "Loop Started" or "No changes found" messages, leading the team to mute the bot.

*   **Causes**: Notifying on every execution cycle instead of only on actionable findings or escalations [docs/failure-modes.md:77-77]().
*   **Mitigations**: 
    *   Implement "Digest Mode" for L1 report-only loops [docs/failure-modes.md:82-82]().
    *   Only trigger external connectors (Slack/Linear) when a human decision is required [docs/failure-modes.md:81-81]().

## 5. Token Burn
**Severity**: S1
**Symptom**: Rapid depletion of token credits; high bills for loops that are essentially idling or retrying transient errors.

*   **Causes**: High-frequency cadences (e.g., 5m) running heavy sub-agent chains even when the triage watchlist is empty [docs/failure-modes.md:94-95]().
*   **Mitigations**: 
    *   Use `loop-cost` to estimate daily spend before deploying [tools/loop-init/README.md:63-66]().
    *   Implement `loop-budget` skills to pause the loop if daily limits in `loop-budget.md` are exceeded [tools/loop-init/README.md:41-46]().

## 6. Over-Reach (Wrong Scope)
**Severity**: S2 → S3
**Symptom**: A loop designed for doc fixes starts refactoring the `auth/` module or touching denylisted files.

*   **Causes**: Permissive `minimal-fix` skills; lack of path-based guardrails in the prompt [docs/failure-modes.md:113-114]().
*   **Mitigations**: 
    *   Enforce a hard denylist (e.g., `auth/`, `payments/`, `.env`) within the skill definitions [docs/safety.md:5-22]().
    *   Use an explicit branch allowlist in skills to prevent editing protected branches [patterns/ci-sweeper.md:95-95]().

## 7. Comprehension Debt Spiral
**Severity**: S2
**Symptom**: High velocity of merged PRs, but no human on the team understands the current state of the codebase.

*   **Causes**: Auto-merge enabled on too many paths; humans stop reading the loop's output logs [docs/failure-modes.md:131-132]().
*   **Mitigations**: 
    *   Mandatory human review for all non-trivial PRs [docs/failure-modes.md:136-136]().
    *   Weekly "loop synthesis" sessions where the owner reviews `loop-run-log.md` [docs/failure-modes.md:137-137]().

## 8. Cognitive Surrender
**Severity**: S2
**Symptom**: The team stops having opinions on design, deferring entirely to "whatever the loop generates."

*   **Causes**: Success metrics focused on volume of PRs rather than quality; lack of human gates [docs/failure-modes.md:149-150]().
*   **Mitigations**: 
    *   Explicit human gates in every pattern [docs/failure-modes.md:153-153]().
    *   Adhere to the Osmani principle: "Build it like someone who intends to stay the engineer" [docs/failure-modes.md:155-155]().

## 9. Parallel Collision
**Severity**: S2
**Symptom**: Two sub-agents or loops attempt to edit the same file simultaneously, resulting in merge conflicts or corrupted state.

*   **Causes**: Lack of worktree isolation; multiple loops acting on the same PR [docs/failure-modes.md:166-167]().
*   **Mitigations**: 
    *   Use `isolation: worktree` for all code-editing sub-agents [docs/failure-modes.md:170-170]().
    *   Implement state-level locking (e.g., "PR #123 — worktree in progress") [stories/multi-loop-collision.md:11-11]().

## 10. Escalation Failure
**Severity**: S2
**Symptom**: A loop is stuck in an error state, but humans are never notified because the error is only written to a log file no one reads.

*   **Causes**: Max retry attempts not implemented; escalation logic only writes to `STATE.md` without an external ping [docs/failure-modes.md:182-183]().
*   **Mitigations**: 
    *   The `loop-guard` skill must generate an `escalation.md` summary when the circuit breaker trips [templates/SKILL.md.loop-guard:52-54]().
    *   Configure a `Connector` (Slack/Linear) specifically for the `ESCALATE_HUMAN` signal [docs/failure-modes.md:186-186]().

## 11. Orchestration Tax
**Severity**: S1
**Symptom**: The time spent managing, debugging, and reviewing the loop exceeds the time saved by the loop's automation.

*   **Causes**: Over-engineering the loop primitives for a simple task; high frequency of "Verifier Theater" or "Infinite Fix Loops."
*   **Mitigations**: 
    *   Start all loops at L1 (Report-only) for at least one week [stories/daily-triage-report-only.md:8-8]().
    *   Use `loop-cost` to estimate if the automation is economically viable [tools/loop-init/README.md:63-66]().

---

### Failure Data Flow & Mitigation
This diagram shows how specific code entities and primitives act as circuit breakers for the failure modes described above.

```mermaid
graph TD
    subgraph "Failure Sources"
        TriageError["Triage Skill Errors"]
        ImplError["Implementer Errors"]
        StateRot["STATE.md Stale Data"]
    end

    subgraph "Code-Level Mitigations"
        RetryCap["loop-guard (loop-ledger.json)"]
        DenyList["docs/safety.md Denylist"]
        Worktree["git worktree isolation"]
        PruneStep["loop-sync --auto-fix"]
    end

    subgraph "Human Gates"
        L1Review["L1 Report Review"]
        ManualMerge["Manual PR Merge"]
    end

    TriageError -->|Token Burn| RetryCap
    ImplError -->|Over-Reach| DenyList
    ImplError -->|Parallel Collision| Worktree
    StateRot --> PruneStep
    
    RetryCap -->|exit code 2| L1Review
    DenyList --> ManualMerge
    Worktree --> ManualMerge
```
Sources: [docs/failure-modes.md:15-190](), [templates/SKILL.md.loop-guard:44-50](), [tools/loop-init/README.md:34-39]()

### Logic Flow: Verifier Theater vs. Reliable Loops
The following diagram contrasts the "Theater" failure mode with the "Maker/Checker" pattern implemented via sub-agents and the `loop-guard` circuit breaker.

```mermaid
flowchart LR
    subgraph "Verifier Theater (Failure)"
        A["Implementer (Claude/Grok)"] -->|Code| B["Same Context Verifier"]
        B -->|Vague Approval| C["Broken Main"]
    end

    subgraph "Reliable Loop (Mitigation)"
        D["minimal-fix SKILL"] -->|Code| E["Worktree Isolation"]
        E --> F["loop-verifier Agent"]
        F -->|Runs| G["npm test / lint"]
        G -->|Signal| H{APPROVE?}
        H -->|No| J["loop-guard Skill"]
        J -->|Update| K["loop-ledger.json"]
        K -->|loop-context --check| L{Escalate?}
        L -->|Yes| M["escalation.md"]
        L -->|No| D
    end
```
Sources: [docs/failure-modes.md:52-68](), [templates/SKILL.md.loop-guard:37-58](), [tools/loop-context/README.md:16-18]()

---

### Summary Table: Failure vs. Mitigation

| Failure Mode | Key Mitigation File/Skill | Primary Primitive |
| :--- | :--- | :--- |
| **Infinite Fix Loop** | `loop-guard` / `loop-ledger.json` | State/Memory |
| **State Rot** | `loop-sync` | State/Memory |
| **Verifier Theater** | `loop-verifier` (test runner) | Sub-agents |
| **Token Burn** | `loop-budget.md` / `loop-cost` | Scheduling |
| **Over-Reach** | `docs/safety.md` (denylist) | Skills |
| **Parallel Collision** | `git worktree` | Worktrees |

Sources: [docs/failure-modes.md:1-190](), [tools/loop-init/README.md:34-46](), [tools/loop-context/README.md:5-18]()

---

# Page: CI/CD & Release Infrastructure

# CI/CD & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/audit.yml](.github/workflows/audit.yml)
- [.github/workflows/release-loop-audit.yml](.github/workflows/release-loop-audit.yml)
- [.github/workflows/release-loop-cost.yml](.github/workflows/release-loop-cost.yml)
- [.github/workflows/release-loop-init.yml](.github/workflows/release-loop-init.yml)
- [.github/workflows/validate-patterns.yml](.github/workflows/validate-patterns.yml)
- [LOOP.md](LOOP.md)
- [docs/RELEASE.md](docs/RELEASE.md)
- [scripts/append-run-log.mjs](scripts/append-run-log.mjs)
- [scripts/ci-audit-gates.sh](scripts/ci-audit-gates.sh)

</details>



The `loop-engineering` repository utilizes GitHub Actions to automate its own maintenance, validation, and release cycles. This infrastructure serves a dual purpose: it ensures the stability of the provided tools and patterns while acting as a "dogfooding" reference implementation for how to operate loops in production.

## Infrastructure Overview

The release and operational infrastructure is divided into three functional areas:
1.  **Autonomous Operations**: The "Daily Triage" loop that maintains the repository's internal state.
2.  **Quality Gates**: Automated audits and pattern validation enforced on every PR.
3.  **Release Pipelines**: Automated NPM publishing and versioning for the CLI toolset.

### Code-to-System Mapping: CI/CD Entities

The following diagram maps the high-level infrastructure concepts to the specific GitHub Actions workflows and scripts that implement them.

```mermaid
graph TD
    subgraph "Operational_Space_(Loops)"
        DT[".github/workflows/daily-triage.yml"]
        SL["scripts/append-run-log.mjs"]
    end

    subgraph "Quality_Space_(Gates)"
        AG["scripts/ci-audit-gates.sh"]
        VG["scripts/ci-validate-gates.sh"]
        AW[".github/workflows/audit.yml"]
        VW[".github/workflows/validate-patterns.yml"]
    end

    subgraph "Release_Space_(NPM)"
        RA[".github/workflows/release-loop-audit.yml"]
        RI[".github/workflows/release-loop-init.yml"]
        RC[".github/workflows/release-loop-cost.yml"]
        RS[".github/workflows/release-loop-sync.yml"]
        RX[".github/workflows/release-loop-context.yml"]
    end

    DT -->|appends| SL
    AW -->|executes| AG
    VW -->|executes| VG
```
**Sources:** [.github/workflows/daily-triage.yml:1-132](), [.github/workflows/audit.yml:1-28](), [.github/workflows/validate-patterns.yml:1-20](), [scripts/ci-audit-gates.sh:1-41](), [scripts/append-run-log.mjs:1-48]()

---

## Daily Triage & Dogfooding

The repository operates its own **Daily Triage** pattern to maintain `STATE.md` and `loop-run-log.md`. This loop is documented in `LOOP.md` as an L1 automated report loop [LOOP.md:9-14](). It uses the `loop-triage` skill and updates `STATE.md` for human review [LOOP.md:11-12]().

The operation involves:
*   **Run Logging**: Using `scripts/append-run-log.mjs` to maintain a 30-day history of loop activity in JSON format within `loop-run-log.md` [scripts/append-run-log.mjs:8-12]().
*   **Gate Validation**: Running `scripts/ci-audit-gates.sh` to ensure the repository maintains its own readiness standards [scripts/ci-audit-gates.sh:1-41]().

For details on the triage logic, the schedule (weekdays 8AM UTC), and branch protection tricks, see [Daily Triage Workflow & Branch Protection](#7.1).

**Sources:** [LOOP.md:9-14](), [scripts/append-run-log.mjs:1-48](), [scripts/ci-audit-gates.sh:1-41]()

---

## Audit & Validation Gates

Quality is enforced through two primary gating mechanisms that run on every push and pull request:

*   **Readiness Audit**: The `audit.yml` workflow executes `scripts/ci-audit-gates.sh` [audit.yml:27-28](). It builds the `loop-audit` tool and runs it against the repository root and all starters [scripts/ci-audit-gates.sh:9-25](). It enforces a minimum score of 58 for the reference repo and 38 for starters [scripts/ci-audit-gates.sh:20-39](). On PRs, it automatically comments with the score and level using `actions/github-script` [audit.yml:30-60]().
*   **Pattern Validation**: The `validate-patterns.yml` workflow ensures that all pattern definitions in the registry are syntactically correct via `scripts/ci-validate-gates.sh` [validate-patterns.yml:19-20]().

For details on the scoring algorithms and gate scripts, see [Audit & Pattern Validation Workflows](#7.2).

**Sources:** [.github/workflows/audit.yml:1-60](), [.github/workflows/validate-patterns.yml:1-20](), [scripts/ci-audit-gates.sh:1-41]()

---

## Release Infrastructure

The repository ships five public npm packages from the `tools/` directory: `loop-audit`, `loop-init`, `loop-cost`, `loop-sync`, and `loop-context` [docs/RELEASE.md:3-11](). Each has a dedicated release pipeline triggered by version tags (e.g., `loop-audit-v*`) [docs/RELEASE.md:42-61]().

### Release Pipeline Flow
The following diagram illustrates the transition from code changes to a published NPM package.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant NPM as NPM Registry
    
    Dev->>GH: Push Tag (loop-init-v*)
    GH->>GH: "release-loop-init.yml"
    GH->>GH: Build & Test (npm ci, npm test)
    GH->>GH: OIDC Auth (Trusted Publishing)
    GH->>NPM: Publish with --provenance
    Note right of NPM: @cobusgreyling/loop-init
```

The release workflows (e.g., `release-loop-init.yml`, `release-loop-audit.yml`) utilize GitHub's OIDC (OpenID Connect) for "Trusted Publishing" [docs/RELEASE.md:13-25](). They are configured with `id-token: write` permissions to support this [release-loop-init.yml:14-16](). Each release also uses the `--provenance` flag to verify the build's authenticity [release-loop-audit.yml:45]().

For details on tag naming conventions and the OIDC setup, see [NPM Release Pipelines](#7.3).

**Sources:** [docs/RELEASE.md:1-61](), [.github/workflows/release-loop-init.yml:1-41](), [.github/workflows/release-loop-audit.yml:1-47](), [.github/workflows/release-loop-cost.yml:1-47]()

---

# Page: Daily Triage Workflow & Branch Protection

# Daily Triage Workflow & Branch Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ruleset-main-protection.json](.github/ruleset-main-protection.json)
- [.github/workflows/daily-triage.yml](.github/workflows/daily-triage.yml)
- [STATE.md](STATE.md)
- [loop-run-log.md](loop-run-log.md)

</details>



The `daily-triage.yml` workflow is the primary "dogfooding" mechanism for the `loop-engineering` repository. It implements a self-auditing loop that runs on a schedule to maintain the repository's health, update its state, and log its performance. This workflow serves as a reference implementation of the **Daily Triage Pattern**, demonstrating how a loop can interact with GitHub Actions, branch protection rules, and automated PR pipelines.

## Workflow Execution Lifecycle

The workflow is scheduled to run every weekday at 08:00 UTC `[.github/workflows/daily-triage.yml:5-5]()`. It follows a strict sequence of audit, state update, and validation before attempting to merge changes into the `main` branch.

### Data Flow & Transformation

The workflow transforms raw repository signals into structured state and observability logs:

1.  **Audit Generation**: The `loop-audit` tool is built and executed against the repository root `[.github/workflows/daily-triage.yml:30-40]()`. It produces a JSON report containing the current **Readiness Score** and **Level** `[.github/workflows/daily-triage.yml:41-44]()`.
2.  **Health Check**: The workflow queries the GitHub API to check the status of recent `validate-patterns` and `audit` workflow runs `[.github/workflows/daily-triage.yml:46-57]()`.
3.  **State Synthesis**: Using the audit score and health checks, it overwrites `STATE.md` with a high-priority task list `[.github/workflows/daily-triage.yml:59-88]()`.
4.  **Observability Append**: It calculates run duration and creates a JSON entry for the `loop-run-log.md` `[.github/workflows/daily-triage.yml:90-122]()`.
5.  **Gate Validation**: Before opening a PR, it runs `ci-validate-gates.sh` and `ci-audit-gates.sh` to ensure the proposed changes don't violate repository constraints `[.github/workflows/daily-triage.yml:124-130]()`.

### System Entity Mapping

The following diagram maps the Natural Language concepts of the triage process to the specific code entities and scripts that execute them.

**Triage Process to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Schedule["'Every weekday morning'"]
        Audit["'Audit the repo readiness'"]
        UpdateState["'Update the STATE.md file'"]
        LogRun["'Log the run performance'"]
        Verify["'Verify quality gates'"]
        Merge["'Auto-merge the changes'"]
    end

    subgraph "Code Entity Space"
        Cron["cron: '0 8 * * 1-5'"]
        AuditTool["tools/loop-audit/dist/cli.js"]
        StateTemplate["STATE.md (cat HEREDOC)"]
        LogScript["scripts/append-run-log.mjs"]
        GateScripts["scripts/ci-validate-gates.sh<br/>scripts/ci-audit-gates.sh"]
        PRMerge["gh pr merge --auto"]
    end

    Schedule --> Cron
    Audit --> AuditTool
    UpdateState --> StateTemplate
    LogRun --> LogScript
    Verify --> GateScripts
    Merge --> PRMerge
```
**Sources:** `[.github/workflows/daily-triage.yml:1-178]()`, `[STATE.md:1-23]()`, `[loop-run-log.md:1-40]()`

---

## State and Log Management

### STATE.md Update Logic
The workflow dynamically generates `STATE.md`. It enforces a minimum readiness score of 58 (L2) and injects warnings if the internal "dogfood" workflows are failing `[.github/workflows/daily-triage.yml:70-75]()`. The file includes the timestamp of the last automated run `[STATE.md:3-3]()` and tracks high-priority maintenance items like npm package tagging `[STATE.md:8-8]()`.

### Append-only Run Log
The `loop-run-log.md` file maintains a history of loop performance. The workflow calculates metadata including `duration_s`, `readiness_score`, and `outcome` `[.github/workflows/daily-triage.yml:107-120]()`.

1.  **JSON Injection**: The workflow appends a new JSON object representing the run to `loop-run-log.md` using `scripts/append-run-log.mjs` `[.github/workflows/daily-triage.yml:121-121]()`.
2.  **Log Schema**: Each entry follows a specific schema including `items_found` (representing failing workflows) and `escalations` `[loop-run-log.md:7-18]()`.
3.  **Outcome Tracking**: Runs are typically marked as `report-only` unless a workflow failure triggers an `escalated` outcome `[.github/workflows/daily-triage.yml:102-106]()`.

**Sources:** `[.github/workflows/daily-triage.yml:90-122]()`, `[STATE.md:1-23]()`, `[loop-run-log.md:1-40]()`

---

## Branch Protection & The Status Trick

The repository uses GitHub Repository Rulesets to protect the `main` branch. The ruleset `protecting main branch` requires two specific status checks to pass before a merge: `validate` and `audit` `[.github/ruleset-main-protection.json:25-30]()`.

### The GITHUB_TOKEN Limitation
When the `daily-triage` workflow creates a PR using the default `GITHUB_TOKEN`, GitHub prevents that PR from triggering further workflows (like `audit.yml` or `validate-patterns.yml`) to avoid infinite recursion. This would normally block the PR from merging because the required status checks would never appear.

### The Inline Status Posting Trick
To satisfy branch protection, the `daily-triage` workflow manually posts the required commit statuses. Since the workflow has already executed the gate scripts locally `[.github/workflows/daily-triage.yml:124-135]()`, it verifies the results and fails the run if they do not pass `[.github/workflows/daily-triage.yml:137-143]()`. If successful, it proceeds to open a PR `[.github/workflows/daily-triage.yml:178-185]()`.

**Automated PR and Merge Flow**
```mermaid
sequenceDiagram
    participant W as Daily Triage Workflow
    participant G as GitHub API
    participant B as Branch Protection

    W->>W: Run scripts/ci-validate-gates.sh
    W->>W: Run scripts/ci-audit-gates.sh
    W->>G: Create PR & Push Branch
    Note over W,G: GITHUB_TOKEN won't trigger CI workflows
    W->>G: Check gate outcomes
    G->>B: Evaluate Statuses (via Manual Status Posting)
    B-->>G: Statuses Satisfied
    W->>G: gh pr merge --auto
    G->>G: Squash & Merge to main
```
**Sources:** `[.github/workflows/daily-triage.yml:124-186]()`, `[.github/ruleset-main-protection.json:1-37]()`

---

## Weekly Maintenance & Rulesets

### Monday Weekly Issue
While not explicitly in the triage workflow code, the pattern typically includes a Monday weekly issue creation for human oversight. The repository protection is enforced via `ruleset-main-protection.json`, which ensures:
*   No deletions or non-fast-forward pushes `[.github/ruleset-main-protection.json:12-13]()`.
*   Pull request requirements are active `[.github/ruleset-main-protection.json:15-23]()`.
*   Strict enforcement of the `validate` and `audit` contexts `[.github/ruleset-main-protection.json:28-29]()`.

**Sources:** `[.github/ruleset-main-protection.json:1-37]()`, `[.github/workflows/daily-triage.yml:1-12]()`

---

# Page: Audit & Pattern Validation Workflows

# Audit & Pattern Validation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/audit.yml](.github/workflows/audit.yml)
- [.github/workflows/release-loop-context.yml](.github/workflows/release-loop-context.yml)
- [.github/workflows/validate-patterns.yml](.github/workflows/validate-patterns.yml)
- [.gitignore](.gitignore)
- [LOOP.md](LOOP.md)
- [package.json](package.json)
- [scripts/append-run-log.mjs](scripts/append-run-log.mjs)
- [scripts/ci-audit-gates.sh](scripts/ci-audit-gates.sh)
- [scripts/ci-validate-gates.sh](scripts/ci-validate-gates.sh)
- [tools/loop-context/README.md](tools/loop-context/README.md)
- [tools/loop-context/dist/cli.d.ts](tools/loop-context/dist/cli.d.ts)
- [tools/loop-context/dist/context-manager.d.ts](tools/loop-context/dist/context-manager.d.ts)
- [tools/loop-context/dist/context-manager.js](tools/loop-context/dist/context-manager.js)

</details>



This section documents the automated quality gates and validation pipelines that ensure the integrity of the loop-engineering repository and its constituent loops. These workflows enforce readiness standards via `loop-audit`, validate the structural correctness of the pattern registry, and provide automated feedback in Pull Requests.

## Overview of CI Gates

The repository utilizes two primary validation workflows to maintain "dogfooding" standards and registry consistency:

1.  **Loop Readiness Audit (`audit.yml`)**: Runs `loop-audit` against the repository root and all starters to ensure they meet minimum readiness scores for their respective levels (L1/L2) [.github/workflows/audit.yml:1-13]().
2.  **Pattern & Registry Validation (`validate-patterns.yml`)**: Ensures that the `patterns/registry.yaml` is synchronized with the actual markdown documentation and that all required structural elements (Scheduling, Skills, Verifiers) are present [.github/workflows/validate-patterns.yml:1-7]().

### Workflow Data Flow

The following diagram illustrates how the CI scripts interact with the codebase and external PRs:

**CI Validation Data Flow**
```mermaid
graph TD
    subgraph "CI_Environment"
        ["audit.yml"] --> ["ci-audit-gates.sh"]
        ["validate-patterns.yml"] --> ["ci-validate-gates.sh"]
        
        ["ci-audit-gates.sh"] --> ["loop-audit_CLI"]
        ["loop-audit_CLI"] --> ["tmp_audit_json"]
        
        ["ci-validate-gates.sh"] --> ["validate-registry.mjs"]
        ["ci-validate-gates.sh"] --> ["check-loop-init-sync.mjs"]
        ["ci-validate-gates.sh"] --> ["loop-init_tests"]
        ["ci-validate-gates.sh"] --> ["loop-sync_tests"]
        ["ci-validate-gates.sh"] --> ["loop-context_tests"]
    end

    subgraph "Output_and_Feedback"
        ["tmp_audit_json"] --> ["github-script"]
        ["github-script"] --> ["PR_Comment_Score_Suggestions"]
    end

    subgraph "Filesystem"
        ["loop-audit_CLI"] -- "reads" --> ["starters_dir"]
        ["loop-audit_CLI"] -- "reads" --> ["STATE_md_and_skills"]
        ["validate-registry.mjs"] -- "validates" --> ["patterns_registry_yaml"]
        ["validate-registry.mjs"] -- "checks" --> ["patterns_md_files"]
    end
```
Sources: [.github/workflows/audit.yml:27-60](), [scripts/ci-audit-gates.sh:1-41](), [scripts/ci-validate-gates.sh:5-52]()

---

## Loop Readiness Audit (`audit.yml`)

The `audit.yml` workflow acts as a dogfooding gate. It runs on every push to `main`, every PR, and on a daily schedule [.github/workflows/audit.yml:7-13]().

### Implementation Details
The workflow executes `scripts/ci-audit-gates.sh`, which performs the following checks:
1.  **Starter L1 Gate**: Every starter in the `starters/` directory must achieve a `loop-audit` score of at least **38** (the L1 threshold) [scripts/ci-audit-gates.sh:14-25]().
2.  **Reference L2 Gate**: The root of the `loop-engineering` repository itself is audited. It must maintain a score of at least **58** (the L2 threshold), ensuring that the project's own `STATE.md`, `skills/`, and `AGENTS.md` are present and valid [scripts/ci-audit-gates.sh:32-40]().

### PR Commenting via `github-script`
When triggered by a PR, the workflow uses `actions/github-script` to parse `/tmp/audit.json` (generated by the audit script) and post a summary comment [.github/workflows/audit.yml:30-42]().

**Comment Schema Components:**
*   **Score & Level**: Extracted from `data.score` and `data.level` [.github/workflows/audit.yml:48]().
*   **Assessment**: The qualitative summary from `data.assessment` [.github/workflows/audit.yml:50]().
*   **Top Suggestions**: A sliced list of the first 5 recommendations from the audit engine [.github/workflows/audit.yml:44-52]().

Sources: [.github/workflows/audit.yml:30-60](), [scripts/ci-audit-gates.sh:1-41]()

---

## Pattern & Registry Validation

The `validate-patterns.yml` workflow ensures that the pattern registry remains the "source of truth" for the `loop-init` and `loop-cost` tools.

### Structural Integrity (`ci-validate-gates.sh`)
The validation script performs several low-level checks:
*   **File/Registry Sync**: Compares `patterns/registry.yaml` against the `.md` files in the `patterns/` directory using `comm` to ensure no orphans or missing entries [scripts/ci-validate-gates.sh:5-12]().
*   **Required Sections**: Greps for mandatory headers in pattern documentation, specifically `## Scheduling`, `## Required Skills`, and mentions of the **Maker/Checker** or **Verifier** strategy [scripts/ci-validate-gates.sh:14-21]().
*   **Template Presence**: Verifies that essential templates (`STATE.md.template`, `loop-run-log.md.template`, `loop-budget.md.template`) are available for `loop-init` [scripts/ci-validate-gates.sh:23-27]().
*   **Tool Unit Tests**: Triggers `npm test` for core CLI tools including `loop-init`, `loop-sync`, `loop-context`, and `mcp-server` to ensure no regressions in the management logic [scripts/ci-validate-gates.sh:33-50]().

### Registry Schema Validation
The workflow invokes `scripts/validate-registry.mjs` to ensure the YAML structure matches the expectations of the cost estimator and initializer [scripts/ci-validate-gates.sh:30](). It also runs `scripts/check-loop-init-sync.mjs` to verify that the internal `loop-init` template mapping stays in sync with the registry [scripts/ci-validate-gates.sh:31]().

Sources: [scripts/ci-validate-gates.sh:1-52](), [package.json:5-16]()

---

## Code Entity Association

The validation infrastructure bridges high-level patterns to the CLI tools through the registry and automated tests.

**Registry to CLI Mapping**
```mermaid
classDiagram
    class RegistryYAML {
        +String id
        +String file
        +String starter
        +Object cost
    }
    class ci-validate-gates_sh {
        <<script>>
        +checkFileRegistrySync()
        +verifyRequiredSections()
        +runToolTests()
    }
    class loop-context_CLI {
        <<tool>>
        +checkCircuitBreaker()
        +pruneLedger()
    }
    class loop-sync_CLI {
        <<tool>>
        +checkDrift()
    }
    class loop-init_CLI {
        <<tool>>
        +scaffold(patternId)
    }

    RegistryYAML --* ci-validate-gates_sh : "sync check"
    ci-validate-gates_sh ..> loop-context_CLI : "tests"
    ci-validate-gates_sh ..> loop-sync_CLI : "tests"
    ci-validate-gates_sh ..> loop-init_CLI : "tests"
```
Sources: [scripts/ci-validate-gates.sh:5-12](), [scripts/ci-validate-gates.sh:33-50](), [tools/loop-context/README.md:49-60]()

### Quality Gate Thresholds
The following table summarizes the enforcement levels used in `scripts/ci-audit-gates.sh`:

| Target | Min Score | Required Signals |
| :--- | :--- | :--- |
| **Starters (L1)** | 38 | `LOOP.md`, `STATE.md`, Basic Triage Skill [scripts/ci-audit-gates.sh:20-23]() |
| **Root Repo (L2)** | 58 | `STATE.md`, `skills/`, `AGENTS.md`, `loop-budget.md` [scripts/ci-audit-gates.sh:36-39]() |

Sources: [scripts/ci-audit-gates.sh:12-40]()

---

# Page: NPM Release Pipelines

# NPM Release Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/add-adopter.yml](.github/ISSUE_TEMPLATE/add-adopter.yml)
- [.github/workflows/publish-goal-audit-bootstrap.yml](.github/workflows/publish-goal-audit-bootstrap.yml)
- [.github/workflows/release-goal-audit.yml](.github/workflows/release-goal-audit.yml)
- [.github/workflows/release-loop-audit.yml](.github/workflows/release-loop-audit.yml)
- [.github/workflows/release-loop-cost.yml](.github/workflows/release-loop-cost.yml)
- [.github/workflows/release-loop-init.yml](.github/workflows/release-loop-init.yml)
- [.github/workflows/release-loop-sync.yml](.github/workflows/release-loop-sync.yml)
- [RELEASE_NOTES_v1.5.0.md](RELEASE_NOTES_v1.5.0.md)
- [docs/RELEASE.md](docs/RELEASE.md)

</details>



The `loop-engineering` repository distributes its core CLI tools as public NPM packages. The release infrastructure is designed to provide high-integrity, automated publishing while maintaining a clear separation between the various tools in the suite: `loop-audit`, `loop-init`, `loop-cost`, `loop-sync`, `loop-context`, and the companion `goal-audit` [docs/RELEASE.md:3-11]().

The pipeline utilizes GitHub Actions to manage the lifecycle from tag detection to public availability on the NPM registry, leveraging modern security features like OpenID Connect (OIDC) trusted publishing and NPM provenance [docs/RELEASE.md:13-25]().

## Release Workflow Architecture

The repository employs distinct workflow files for each tool. This modularity ensures that changes to one tool (e.g., a logic update in `loop-sync`) do not force unnecessary releases or version bumps of the others [docs/RELEASE.md:63](). Each workflow is triggered by a specific git tag pattern or can be manually invoked via `workflow_dispatch` [.github/workflows/release-loop-audit.yml:3-12]().

### Workflow Components and Data Flow

The following diagram illustrates the transition from a local version bump to a live NPM package, mapping the GitHub Actions steps to the underlying NPM commands.

**NPM Release Sequence Diagram**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "GitHub Repository"
    participant GHA as "GHA Runner (.github/workflows/release-*)"
    participant NPM as "NPM Registry (npmjs.com)"

    Dev->>Dev: Update "version" in package.json
    Dev->>Git: git tag loop-[tool]-v*
    Dev->>Git: git push origin loop-[tool]-v*
    Git->>GHA: Trigger release-loop-[tool].yml
    
    rect rgb(240, 240, 240)
        Note over GHA: Environment Setup
        GHA->>GHA: actions/checkout@v7
        GHA->>GHA: actions/setup-node@v6 (registry-url: 'https://registry.npmjs.org')
        GHA->>GHA: npm install -g npm@latest (OIDC Support)
    end

    rect rgb(240, 240, 240)
        Note over GHA: Validation & Build
        GHA->>GHA: npm ci (working-directory: tools/[tool])
        GHA->>GHA: npm run build (if applicable)
        GHA->>GHA: npm test
    end

    GHA->>NPM: npm publish --access public --provenance
    Note over NPM: Verify OIDC via id-token (write permission)
```
**Sources:** [.github/workflows/release-loop-audit.yml:1-47](), [.github/workflows/release-loop-init.yml:1-41](), [.github/workflows/release-loop-sync.yml:1-48](), [docs/RELEASE.md:33-61]()

## Release Configurations

### Tag Naming Conventions
The release workflows rely on strict semantic tagging to identify which package to publish and which version to assign [docs/RELEASE.md:41-61]().

| Package | Tool Directory | Tag Pattern | Workflow File |
| :--- | :--- | :--- | :--- |
| `@cobusgreyling/loop-audit` | `tools/loop-audit` | `loop-audit-v*` | `release-loop-audit.yml` |
| `@cobusgreyling/loop-init` | `tools/loop-init` | `loop-init-v*` | `release-loop-init.yml` |
| `@cobusgreyling/loop-cost` | `tools/loop-cost` | `loop-cost-v*` | `release-loop-cost.yml` |
| `@cobusgreyling/loop-sync` | `tools/loop-sync` | `loop-sync-v*` | `release-loop-sync.yml` |
| `@cobusgreyling/loop-context`| `tools/loop-context`| `loop-context-v*`| `release-loop-context.yml`|
| `@cobusgreyling/goal-audit` | `tools/goal-audit` | `goal-audit-v*` | `release-goal-audit.yml` |

**Sources:** [docs/RELEASE.md:5-11](), [.github/workflows/release-loop-audit.yml:6](), [.github/workflows/release-loop-sync.yml:6](), [.github/workflows/release-goal-audit.yml:6]()

### Trusted Publishing (OIDC) & Provenance
The pipeline is configured for **Trusted Publishing**, which allows the GitHub Actions runner to authenticate with NPM using short-lived OIDC tokens rather than long-lived secrets [docs/RELEASE.md:13-25]().

1.  **Permissions**: The workflows require `id-token: write` to request the OIDC token from GitHub's provider [.github/workflows/release-loop-audit.yml:16]().
2.  **Provenance**: The `npm publish` command is executed with the `--provenance` flag [.github/workflows/release-loop-audit.yml:45](). This generates a signed statement (SLSA provenance) that the package was built from a specific commit in this repository.
3.  **Fallback/Auth**: While OIDC is preferred, the workflows currently use `NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}` to maintain compatibility during the transition to full trusted publishing [.github/workflows/release-loop-init.yml:41]().

**Sources:** [.github/workflows/release-loop-audit.yml:14-16, 45-47](), [.github/workflows/release-loop-init.yml:31-41](), [docs/RELEASE.md:27-31]()

## Special Release Workflows

### Goal-Audit Bootstrap
The `publish-goal-audit-bootstrap.yml` workflow is a specialized utility designed for one-time bootstrapping. It allows publishing the `@cobusgreyling/goal-audit` package from the `goal-engineering` repository using this repository's secrets [.github/workflows/publish-goal-audit-bootstrap.yml:3-5]().

*   **Repository Checkout**: It explicitly checks out `cobusgreyling/goal-engineering` [.github/workflows/publish-goal-audit-bootstrap.yml:20]().
*   **Trigger**: This is a `workflow_dispatch` only event [.github/workflows/publish-goal-audit-bootstrap.yml:8]().

### Changelog Management
The repository follows a manual-trigger pattern for release notes. Developers are expected to update the package's `CHANGELOG.md` before pushing a tag [docs/RELEASE.md:33-35](). Recent releases like `v1.5.0` highlight community contributions and new tool additions across the suite [RELEASE_NOTES_v1.5.0.md:1-3]() and use the `loop-audit --suggest` output to validate readiness before release [RELEASE_NOTES_v1.5.0.md:15]().

**Sources:** [.github/workflows/publish-goal-audit-bootstrap.yml:1-41](), [RELEASE_NOTES_v1.5.0.md:1-60]()

## Verification and Maintenance

### Post-Publish Validation
After the pipeline completes, the tools should be verified using `npx` to ensure the registry reflects the latest build and that bundling (e.g., starters in `loop-init`) is correct [docs/RELEASE.md:65-76]().

```bash
# Verify loop-init bundling and starters
npx @cobusgreyling/loop-init . --pattern daily-triage --tool grok --dry-run
```

### Local Testing (Pre-release)
Before tagging, developers can run the full build/test cycle locally from the `tools/` subdirectories to prevent pipeline failures [docs/RELEASE.md:78-83]().

**Local Validation Flow**
```mermaid
graph LR
    SUBDIR["tools/loop-audit"] --> CI["npm ci"]
    CI --> TEST["npm test"]
    TEST --> RUN["node dist/cli.js ../.. --suggest"]
    RUN --> SUCCESS["Proceed to Tagging"]
```

**Sources:** [docs/RELEASE.md:67-83](), [RELEASE_NOTES_v1.5.0.md:53-60]()

---

# Page: Production Stories & Community

# Production Stories & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/create-good-first-issues.sh](scripts/create-good-first-issues.sh)
- [scripts/issue-bodies/adopters-row.md](scripts/issue-bodies/adopters-row.md)
- [scripts/issue-bodies/aider-appendix.md](scripts/issue-bodies/aider-appendix.md)
- [scripts/issue-bodies/continue-dev-matrix.md](scripts/issue-bodies/continue-dev-matrix.md)
- [scripts/issue-bodies/cursor-constraints.md](scripts/issue-bodies/cursor-constraints.md)
- [scripts/issue-bodies/cursor-daily-triage.md](scripts/issue-bodies/cursor-daily-triage.md)
- [scripts/issue-bodies/daily-triage-story.md](scripts/issue-bodies/daily-triage-story.md)
- [scripts/issue-bodies/examples-cursor-windsurf-columns.md](scripts/issue-bodies/examples-cursor-windsurf-columns.md)
- [stories/README.md](stories/README.md)
- [stories/quant-loop-out-of-time.md](stories/quant-loop-out-of-time.md)
- [stories/quant-loop-the-verifier-problem.md](stories/quant-loop-the-verifier-problem.md)

</details>



This section serves as the repository of real-world experience and the gateway for community participation. While the rest of the documentation focuses on the "how-to" of loop engineering, this section documents the "what happened" when these patterns were deployed in production environments. It bridges the gap between theoretical pattern design and the messy reality of autonomous agents interacting with live codebases.

## Production Stories

The `stories/` directory contains a collection of case studies that document the lifecycle of various loops, from initial setup to eventual success or decommission [stories/README.md:1-3](). These stories are essential for understanding the practical risks of loop engineering, such as token burn, state rot, and parallel collisions.

Each story follows a standardized template to ensure technical clarity [stories/README.md:20-27]():
- **Setup**: The initial configuration and goals.
- **What Worked**: Successful outcomes and validated patterns.
- **What Broke**: Honest reports of failures, surprises, or over-reach.
- **Metrics**: Quantitative data on performance or cost.
- **Lesson**: The core takeaway for other engineers.

Key stories include the canonical failure of the **CI Sweeper**, which highlights the necessity of budget caps and kill switches [stories/README.md:9-9](), and the **Quant Loop** series, which demonstrates why numerical checkers must replace LLM-as-verifier in high-stakes domains [stories/quant-loop-the-verifier-problem.md:41-43]().

For a detailed summary of all ten production stories, see [Production Stories](#8.1).

### Story Mapping: Patterns to Real-World Outcomes

The following diagram maps specific story entities to the code patterns and primitives they exercised, including the Maker/Checker split required for quantitative research.

**Loop Story Entity Map**
```mermaid
graph TD
  subgraph "Code Entity Space (Patterns & Primitives)"
    P1["Pattern: PR Babysitter"]
    P2["Pattern: CI Sweeper"]
    P3["Pattern: Daily Triage"]
    P4["Pattern: Post-Merge Cleanup"]
    P5["Pattern: Quant Research Loop"]
    S1["Skill: loop-verifier"]
    S2["Skill: numerical-checker"]
    ST1["STATE.md / post-merge-state.md"]
  end

  subgraph "Natural Language Space (Production Stories)"
    StoryA["'Why We Killed CI Sweeper'"]
    StoryB["'Post-Merge Cleanup Honest Win'"]
    StoryC["'PR Babysitter Week One'"]
    StoryD["'The Verifier Problem'"]
  end

  StoryA -- "Violated" --> P2
  StoryB -- "Validated" --> P4
  StoryB -- "Uses" --> ST1
  StoryC -- "Requires" --> S1
  StoryC -- "Uses" --> P1
  StoryD -- "Replaces LLM with" --> S2
  StoryD -- "Uses" --> P5
```
Sources: [stories/README.md:5-16](), [stories/quant-loop-the-verifier-problem.md:7-10](), [stories/post-merge-cleanup-honest-win.md:13-16]()

## Contributing & Community

The `loop-engineering` project is a practical engineering reference, not a hype collection [CONTRIBUTING.md:1-3](). Contributions are centered around expanding the pattern registry, sharing new production stories, and improving tool-specific examples in the `examples/` directory [CONTRIBUTING.md:5-14]().

### Contribution Paths
- **New Patterns**: Must include a goal, scheduling commands, state schema, and a failure modes table [CONTRIBUTING.md:29-44]().
- **Production Stories**: Must include at least one failure or surprise to maintain the "engineering over hype" philosophy [CONTRIBUTING.md:46-52]().
- **Adopters Registry**: Users are encouraged to list their projects in `docs/adopters.md` or via the "Add Adopter" issue template to show real-world usage [CONTRIBUTING.md:27-27](), [CONTRIBUTING.md:79-79]().

### Community Interaction
- **GitHub Discussions**: The primary venue for "Show your loop" posts and technical questions [CONTRIBUTING.md:77-79]().
- **Issue Tracking**: Used for pattern requests and "good first issues" (e.g., adding Cursor/Windsurf examples) for those looking to contribute [CONTRIBUTING.md:81-81](), [scripts/create-good-first-issues.sh:22-31]().

For details on contribution guidelines and the self-listing process, see [Contributing & Community](#8.2).

### Contribution Workflow & Infrastructure

This diagram illustrates how community contributions flow into the codebase and are validated by the internal CI infrastructure.

**Contribution Flow to Code Validation**
```mermaid
graph LR
  subgraph "Community Input"
    PR["Pull Request"]
    Story["New Story (.md)"]
    Pattern["New Pattern (.yaml)"]
    Adopter["Adopter Row"]
  end

  subgraph "CI Infrastructure (GitHub Actions)"
    V1["validate-patterns.yml"]
    V2["audit.yml"]
    V3["welcome-contributors.yml"]
  end

  subgraph "Registry & Docs"
    Reg["patterns/registry.yaml"]
    Store["stories/"]
    Wall["docs/adopters.md"]
  end

  PR --> Story
  PR --> Pattern
  PR --> Adopter
  Pattern --> V1
  Story --> Store
  Adopter --> Wall
  PR --> V3
  Pattern --> Reg
  V2 -- "Audit Readiness" --> PR
```
Sources: [CONTRIBUTING.md:7-14](), [CONTRIBUTING.md:74-74](), [stories/README.md:1-3]()

## Summary Table: Production Lessons

| Story | Pattern | Key Code/State Entity | Primary Takeaway |
| :--- | :--- | :--- | :--- |
| **CI Sweeper Failure** | `ci-sweeper` | `loop-budget.md` | Kill switches and budget caps are mandatory for high-cost loops [stories/README.md:9-9](). |
| **The Verifier Problem** | `quant-research` | `numerical-checker` | LLM-as-verifier fails in domains where the failure mode is overfitting [stories/quant-loop-the-verifier-problem.md:29-32](). |
| **Post-Merge Win** | `post-merge-cleanup` | `post-merge-state.md` | L1 (report-only) provides high value with zero risk of regression [stories/README.md:14-14](). |
| **Dependency Sweeper** | `dependency-sweeper` | `SKILL.md` | The `loop-verifier` must use the exact same environment/path as CI [stories/README.md:10-10](). |
| **Multi-Loop Collision** | Multi-loop | Branch Locks | Multiple loops require explicit coordination to avoid state corruption [stories/README.md:11-11](). |

Sources: [stories/README.md:5-16](), [stories/quant-loop-the-verifier-problem.md:61-68]()

---

# Page: Production Stories

# Production Stories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/claude-code/issue-triage.md](examples/claude-code/issue-triage.md)
- [examples/codex/issue-triage.md](examples/codex/issue-triage.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/grok/README.md](examples/grok/README.md)
- [examples/grok/issue-triage.md](examples/grok/issue-triage.md)
- [stories/README.md](stories/README.md)
- [stories/post-merge-cleanup-honest-win.md](stories/post-merge-cleanup-honest-win.md)
- [stories/quant-loop-out-of-time.md](stories/quant-loop-out-of-time.md)
- [stories/quant-loop-the-verifier-problem.md](stories/quant-loop-the-verifier-problem.md)

</details>



The `stories/` directory contains a collection of real-world case studies documenting the deployment of loop engineering patterns. These stories serve as the "clinical record" for the framework, capturing not just successful implementations but also the specific failure modes that informed the current safety guardrails and primitives.

### Purpose and Scope
Production stories bridge the gap between abstract patterns and concrete execution. They provide:
- **Validation**: Proof of ROI for specific patterns like Changelog Drafter.
- **Warning**: Detailed post-mortems of failures, most notably the "CI Sweeper" incident.
- **Evolution**: Documentation of the L1-to-L2 graduation process.
- **Technical Mapping**: Examples of how `SKILL.md` files and `STATE.md` schemas behave under production load.

---

### The Story Template
Every story follows a standardized format to ensure technical density and comparability across different patterns.

| Section | Content Description |
| :--- | :--- |
| **Setup** | The loop configuration: Tool (Grok/Claude/Codex), Cadence, and specific Skills used. |
| **What Worked** | Successful automations, reduction in "Intent Debt," or improved observability. |
| **What Broke** | Failure modes encountered (e.g., Token Burn, Parallel Collision, or State Rot). |
| **Metrics** | Token costs, PR success rates, or human-hours saved. |
| **Lesson** | The core takeaway that often resulted in a change to the `loop-audit` signals. |

**Source:** [stories/README.md:18-27]()

---

### Case Study Summaries

#### 1. Daily Triage: L1-to-L2 Graduation
This story documents the transition from a "Report-Only" loop to an "Action" loop. It emphasizes the importance of calibration—ensuring the `loop-triage` skill accurately identifies issues before allowing a sub-agent to attempt fixes.
- **Key Files**: `STATE.md`, `loop-triage` skill.
- **Outcome**: Established the "L1 before L2" rule now enforced by `loop-audit`.
- **Sources**: [stories/README.md:8-8](), [stories/l1-to-l2-graduation.md:1-13]()

#### 2. Why We Killed CI Sweeper (The Canonical Failure)
The most critical story in the repository. It details a "Token Burn" event where a loop attempted to fix a flaky test in an infinite loop, costing significant budget without resolution.
- **Failure Mode**: Infinite Fix Loop + Token Burn.
- **Mitigation**: Introduced mandatory branch allowlists and the kill switch logic.
- **Sources**: [stories/README.md:9-9](), [stories/why-we-killed-ci-sweeper.md:1-10]()

#### 3. PR Babysitter: Week One
Focuses on the necessity of the Maker/Checker split. The loop successfully shepherded PRs through CI but occasionally "hallucinated" passing tests until a dedicated `loop-verifier` sub-agent was introduced.
- **Primitive Highlight**: State persistence + attempt limits + verifier.
- **Sources**: [stories/README.md:7-7]()

#### 4. Dependency Sweeper: Week One
A technical deep dive into environment parity. The loop failed because the agent's verification environment (local worktree) didn't match the CI environment's install paths.
- **Lesson**: The `loop-verifier` must execute in an environment identical to the production CI install path.
- **Sources**: [stories/README.md:10-10]()

#### 5. Multi-Loop Collision
Documents what happens when two independent loops (e.g., Daily Triage and Post-Merge Cleanup) attempt to modify the same file or branch simultaneously.
- **Technical Fix**: Implementation of "Branch Locking" and collision detection in the state schema.
- **Sources**: [stories/README.md:11-11]()

#### 6. Changelog Drafter: High-ROI Win
A "Low-risk, high-reward" story. It demonstrates how an L1 loop scanning merged PRs can save hours of manual documentation with near-zero risk of breaking the build.
- **Sources**: [stories/README.md:13-13](), [stories/changelog-drafter-week-one.md:1-10]()

#### 7. Post-Merge Cleanup: Honest Win
Details the use of "Off-peak" scheduling (e.g., 21:00 local) to handle technical debt (stale comments, doc updates) without interfering with active developer worktrees.
- **State Schema**: `post-merge-state.md` tracks fixed/ticketed/ignored per merge SHA [stories/post-merge-cleanup-honest-win.md:15-15]().
- **Sources**: [stories/post-merge-cleanup-honest-win.md:1-32]()

#### 8. Quant Loops: The Verifier Problem & Out-of-Time
These two stories illustrate the "Maker/Checker" discipline in a domain where LLM-as-verifier fails.
- **The Verifier Problem**: An LLM cannot "verify" a backtest because it cannot detect overfitting via reasoning alone. The solution was a **numerical checker** that is non-overridable [stories/quant-loop-the-verifier-problem.md:41-43]().
- **Out-of-Time**: A strategy passed all research gates but failed on genuinely unseen data. The loop's value was the "No" that saved capital [stories/quant-loop-out-of-time.md:54-62]().
- **Sources**: [stories/quant-loop-the-verifier-problem.md:1-68](), [stories/quant-loop-out-of-time.md:1-62]()

---

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how the **Post-Merge Cleanup** story maps to the underlying codebase entities.

**Diagram: Post-Merge Cleanup Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Off-peak cadence'"] 
        B["'Fixed/Ignored state'"]
        C["'Bot-merge noise'"]
    end

    subgraph "Code_Entity_Space"
        D["/loop 1d (Grok)"]
        E["post-merge-state.md"]
        F["ignored_authors: [dependabot]"]
        G["post-merge-scan SKILL.md"]
    end

    A -->|"implements"| D
    B -->|"persists in"| E
    C -->|"mitigated by"| F
    D -->|"executes"| G
    G -->|"updates"| E
```
**Sources:** [stories/post-merge-cleanup-honest-win.md:3-16](), [stories/post-merge-cleanup-honest-win.md:31-31]()

---

### The Maker/Checker Split in Quant Research
In the Quant domain, the "Checker" cannot be another LLM. It must be a structural derivation of correctness.

**Diagram: Numerical Verifier Flow**
```mermaid
sequenceDiagram
    participant S as "Scheduler (loop --once)"
    participant M as "Maker (LLM Strategy Generator)"
    participant V as "Checker (Numerical/OOS Split)"
    participant ST as "STATE.md (Research Log)"

    S->>M: "Generate Hypothesis"
    M->>V: "Submit Backtest (In-Sample)"
    Note over V: "Runs Out-of-Sample Split"
    Note over V: "Computes Probabilistic Sharpe"
    alt "OOS Sharpe < Threshold"
        V->>ST: "REJECT — no trade"
        V->>M: "Feedback: Overfit detected"
    else "OOS Sharpe >= Threshold"
        V->>ST: "APPROVE — paper trade"
    end
```
**Sources:** [stories/quant-loop-the-verifier-problem.md:41-59](), [stories/quant-loop-out-of-time.md:45-53]()

---

### Summary of Pattern Performance

| Pattern | Risk Level | Primary Failure Mode | Recommended Starter |
| :--- | :--- | :--- | :--- |
| **Daily Triage** | Low (L1) | Notification Fatigue | `starters/minimal-loop` |
| **CI Sweeper** | High (L2) | Token Burn / Infinite Loop | `starters/ci-sweeper` |
| **PR Babysitter** | Med (L2) | Verifier Theater | `starters/pr-babysitter` |
| **Changelog Drafter**| Low (L1) | Comprehension Debt | `starters/changelog-drafter` |
| **Quant Research**| High (L3) | Overfitting / Capital Loss | `n/a (Domain specific)` |

**Sources:** [stories/README.md:5-16](), [stories/quant-loop-the-verifier-problem.md:67-68]()

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/pattern-request.md](.github/ISSUE_TEMPLATE/pattern-request.md)
- [.github/ISSUE_TEMPLATE/share-story.md](.github/ISSUE_TEMPLATE/share-story.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/welcome-contributors.yml](.github/workflows/welcome-contributors.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [scripts/create-good-first-issues.sh](scripts/create-good-first-issues.sh)
- [scripts/issue-bodies/adopters-row.md](scripts/issue-bodies/adopters-row.md)
- [scripts/issue-bodies/aider-appendix.md](scripts/issue-bodies/aider-appendix.md)
- [scripts/issue-bodies/continue-dev-matrix.md](scripts/issue-bodies/continue-dev-matrix.md)
- [scripts/issue-bodies/cursor-constraints.md](scripts/issue-bodies/cursor-constraints.md)
- [scripts/issue-bodies/cursor-daily-triage.md](scripts/issue-bodies/cursor-daily-triage.md)
- [scripts/issue-bodies/daily-triage-story.md](scripts/issue-bodies/daily-triage-story.md)
- [scripts/issue-bodies/examples-cursor-windsurf-columns.md](scripts/issue-bodies/examples-cursor-windsurf-columns.md)

</details>



This page documents the engineering standards and community processes for the `loop-engineering` reference. As a practical engineering resource, the repository prioritizes honest failure reports, tool-agnostic patterns, and measurable readiness over hype [CONTRIBUTING.md:1-4]().

## Contribution Workflow

The repository accepts contributions across several categories, ranging from documentation to CLI tool improvements. All contributions must adhere to the core philosophy: engineering over hype, and failures as first-class content [CONTRIBUTING.md:62-64]().

| Contribution Type | Target Directory | Requirements |
|:---|:---|:---|
| **New Loop Pattern** | `patterns/` | Must include all 10 sections from the pattern template [CONTRIBUTING.md:31-43](). |
| **Production Story** | `stories/` | Must include at least one failure or surprise [CONTRIBUTING.md:46-52](). |
| **Tool Example** | `examples/` | Implementations for Grok, Claude Code, Codex, Hermes, or GitHub Actions [CONTRIBUTING.md:11](). |
| **Skill Template** | `templates/` | Reusable `SKILL.md` logic [CONTRIBUTING.md:12](). |
| **Starter Kit** | `starters/` | Copy-and-run scaffolds [CONTRIBUTING.md:13](). |

### Adding New Patterns
New patterns are proposed via the **Pattern Request** issue template [.github/ISSUE_TEMPLATE/pattern-request.md:1-28](). To be accepted into the registry, a pattern must define:
1. **Goal**: A single-sentence objective [CONTRIBUTING.md:33]().
2. **Scheduling**: Tool-specific execution commands [CONTRIBUTING.md:34]().
3. **State Schema**: A defined format for `STATE.md` with examples [CONTRIBUTING.md:36]().
4. **Verification Strategy**: A Maker/Checker split implementation [CONTRIBUTING.md:38]().
5. **Registry Entry**: A corresponding entry in `patterns/registry.yaml` [CONTRIBUTING.md:44]().

### Sharing Stories
The community values "honest wins" and "canonical failures" equally. Stories must follow the **Share a Story** template [.github/ISSUE_TEMPLATE/share-story.md:1-25](), which requires an actionable lesson and a description of a failure or surprise [CONTRIBUTING.md:50-51](). Maintainers aim for **same-day review** on story PRs [CONTRIBUTING.md:68]().

### Adopters Registry
Users running loops in production are encouraged to self-list in the adopters registry [docs/adopters.md:1-4]().
* **Self-Listing**: Open a PR adding a row to the table in `docs/adopters.md` or use the **Add Adopter** issue template [docs/adopters.md:17-19]().
* **Loop Ready Badge**: Show readiness levels in your README by running `npx @cobusgreyling/loop-audit . --badge` [docs/adopters.md:7-13]().
* **Show & Tell**: Share configurations in the [GitHub Discussions "Show and tell"](https://github.com/cobusgreyling/loop-engineering/discussions/categories/show-and-tell) category [docs/adopters.md:43-45]().

**Sources**: [CONTRIBUTING.md:1-85](), [docs/adopters.md:1-51](), [.github/ISSUE_TEMPLATE/config.yml:1-32]().

---

## Technical Governance & Infrastructure

The project utilizes automated gates and standard GitHub configurations to maintain the quality of the reference implementation.

### Code Ownership & Maintenance
Review routing is managed via `CODEOWNERS` (not provided in full text, but referenced in standard maintenance) and the `welcome-contributors.yml` workflow. The latter identifies the "kind" of contribution (story, adopter, example, or docs) and posts a tailored welcome message with next steps [.github/workflows/welcome-contributors.yml:25-67]().

### Dependency Management
Dependabot is configured to provide weekly updates for the CLI tools and GitHub Actions workflows (standard repository configuration).

### Release Pipelines
CLI tools are released to npm via OIDC trusted publishing. Release workflows (e.g., `release-loop-audit.yml`, `release-loop-init.yml`) follow a standard sequence:
1. Trigger on tag matching `tool-name-v*`.
2. Build and test on Node.js 22.
3. Publish to npm with provenance.

**Sources**: [.github/workflows/welcome-contributors.yml:1-74](), [CONTRIBUTING.md:66-74]().

---

## Implementation Mapping: Contribution to Code

The following diagrams illustrate how a community contribution (Natural Language/Process) maps to specific code entities and automation within the repository.

### Diagram 1: Pattern Contribution Flow
This diagram maps the process of proposing a pattern to the required code modifications and validation logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR_REQ["Issue: Pattern Request"]
        DOC_DESC["Pattern Description & Steps"]
    end

    subgraph "Code Entity Space"
        REG["patterns/registry.yaml"]
        MD_FILE["patterns/NEW_PATTERN.md"]
        START["starters/NEW_PATTERN_STARTER/"]
        VAL_G["ci-validate-gates.sh"]
    end

    PR_REQ -- "Defines Goal/Cadence" --> MD_FILE
    DOC_DESC -- "Standardized via" --> MD_FILE
    MD_FILE -- "Registered in" --> REG
    MD_FILE -- "Implemented as" --> START
    REG -- "Validated by" --> VAL_G
```
**Sources**: [CONTRIBUTING.md:7-15](), [CONTRIBUTING.md:29-44](), [.github/ISSUE_TEMPLATE/pattern-request.md:1-28]().

### Diagram 2: Tool-Agnostic Primitive Mapping
This diagram shows how abstract loop primitives (like Scheduling) map to concrete tool implementations documented in the matrix.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SCHED["Scheduling Primitive"]
        SKILL["Skill Primitive"]
        STATE["State Primitive"]
    end

    subgraph "Code Entity Space"
        MAT["docs/primitives-matrix.md"]
        GROK["/loop [interval]"]
        HERMES["hermes cron create"]
        CLAUDE["/loop 5m"]
        S_FILE["STATE.md"]
    end

    SCHED -- "Mapped in" --> MAT
    SKILL -- "Mapped in" --> MAT
    STATE -- "Mapped in" --> MAT
    MAT -- "Grok Impl" --> GROK
    MAT -- "Hermes Impl" --> HERMES
    MAT -- "Claude Impl" --> CLAUDE
    MAT -- "Common State" --> S_FILE
```
**Sources**: [docs/primitives-matrix.md:1-13](), [examples/hermes/daily-triage.md:3-13]().

---

## Community Guidelines

### Pull Request Checklist
Every Pull Request must pass the project's internal quality gates. Contributors should verify the following before submission [CONTRIBUTING.md:53-59]():
* **Links**: Ensure all links work from the README or relevant index.
* **Secret Hygiene**: No secrets, tokens, or internal URLs in code or examples.
* **State Examples**: All `STATE.md` files in `starters/` must use the `.example` suffix to avoid git-tracking live loop data.
* **Safety**: Patterns involving code changes must reference `docs/safety.md`.

### Communication Channels
* **Technical Questions**: [GitHub Discussions](https://github.com/cobusgreyling/loop-engineering/discussions) is the preferred channel [.github/ISSUE_TEMPLATE/config.yml:3-5]().
* **Good First Issues**: Scoped tasks (10 min – 1 hr) are tagged with `good first issue` [.github/ISSUE_TEMPLATE/config.yml:12-14]().
* **Bugs**: Use the **Bug Report** template for the reference itself [.github/ISSUE_TEMPLATE/config.yml:6-8]().
* **Security**: Refer to `SECURITY.md`; do not file public issues for vulnerabilities [CONTRIBUTING.md:82]().

**Sources**: [CONTRIBUTING.md:76-85](), [.github/ISSUE_TEMPLATE/config.yml:1-32](), [.github/workflows/welcome-contributors.yml:55-67]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-loop-context.yml](.github/workflows/release-loop-context.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/adopters.md](docs/adopters.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [package.json](package.json)
- [scripts/ci-validate-gates.sh](scripts/ci-validate-gates.sh)
- [tools/goal-audit/package.json](tools/goal-audit/package.json)
- [tools/goal-audit/test/auditor.test.mjs](tools/goal-audit/test/auditor.test.mjs)
- [tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md](tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md)
- [tools/goal-audit/test/fixtures/good-goal-project/GOAL.md](tools/goal-audit/test/fixtures/good-goal-project/GOAL.md)
- [tools/goal-audit/test/fixtures/good-goal-project/package.json](tools/goal-audit/test/fixtures/good-goal-project/package.json)
- [tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md](tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md)
- [tools/loop-context/README.md](tools/loop-context/README.md)
- [tools/loop-context/dist/cli.d.ts](tools/loop-context/dist/cli.d.ts)
- [tools/loop-context/dist/context-manager.d.ts](tools/loop-context/dist/context-manager.d.ts)
- [tools/loop-context/dist/context-manager.js](tools/loop-context/dist/context-manager.js)
- [tools/loop-init/dist/cli.js](tools/loop-init/dist/cli.js)
- [tools/loop-init/src/cli.ts](tools/loop-init/src/cli.ts)

</details>



This glossary provides technical definitions for terms, jargon, and domain-specific concepts used throughout the `loop-engineering` codebase. It serves as a reference for onboarding engineers to map abstract loop concepts to concrete file structures, classes, and logic.

## Core System Terms

### Loop
A recursive, autonomous goal execution cycle where an AI agent iterates—often using sub-agents and external state—until a goal is achieved or human intervention is requested [README.md:47-48](). In code, loops are defined by the presence of a `LOOP.md` file and are supported by five primitives plus memory [README.md:115-117]().

### Readiness Level (L0–L3)
A scoring system used to determine the maturity and safety of a loop implementation.
*   **L0**: No loop infrastructure detected.
*   **L1 (Report-only)**: Discovery and triage are automated, but the loop only proposes changes or writes reports [tools/loop-init/src/cli.ts:158-160]().
*   **L2 (Assisted Action)**: The loop can perform actions (e.g., fixing CI) but requires a verifier and circuit breaker [tools/loop-init/src/cli.ts:40-41](), [tools/loop-init/src/cli.ts:156-157]().
*   **L3 (Autonomous)**: High-trust loops with full observability, cost controls, and automated verification. This repo dogfoods its own L3 implementation [docs/adopters.md:35]().

### Maker/Checker Split
An architectural pattern where the agent implementing a change (**Maker**) must be distinct from the agent validating the change (**Checker** or **Verifier**) [README.md:110-113](). This is implemented by providing a `loop-verifier` skill or agent that is separate from the primary implementation skill [tools/loop-init/src/cli.ts:138-143]().

## Implementation Primitives

### Skill
Persistent project knowledge and instructions authored in `SKILL.md` files. Skills are tool-agnostic but placed in tool-specific directories like `.grok/skills/`, `.claude/skills/`, or project-local `skills/` [tools/loop-init/src/cli.ts:127-132]().
*   **loop-triage**: Scans for new work and updates state [examples/hermes/daily-triage.md:33-38]().
*   **minimal-fix**: Implements small, scoped changes for L2 loops [tools/loop-init/src/cli.ts:180]().
*   **loop-verifier**: Independent validation agent template [tools/loop-init/src/cli.ts:167-168]().
*   **loop-guard**: The skill that manages circuit breaking for fix-capable loops [tools/loop-init/src/cli.ts:164]().

### State / Memory
A durable record of the loop's progress maintained outside the LLM's context window. It is typically stored in a `STATE.md` file or pattern-specific state files (e.g., `ci-sweeper-state.md`) [tools/loop-init/src/cli.ts:49-57]().

### Worktree
An isolated Git working directory used for safe parallel execution [docs/primitives-matrix.md:9](). Subagents use `isolation: "worktree"` to prevent collisions during simultaneous tasks [docs/primitives-matrix.md:9]().

### MCP (Model Context Protocol)
A protocol used to connect agents to external tools (GitHub, Slack, etc.). This repo ships a reference MCP server in `tools/mcp-server/` [docs/primitives-matrix.md:15]().

## Tooling and Observability

### loop-audit
A CLI tool that calculates a "Loop Readiness Score" and suggests improvements. It can generate a README badge for the project [docs/adopters.md:9-13]().

### loop-init
A scaffolding tool that copies pattern starters and injects observability files like `loop-budget.md` and `loop-run-log.md` [tools/loop-init/src/cli.ts:203-210]().

### loop-sync
A runtime tool that detects drift between the intended loop design (`LOOP.md`) and the actual progress recorded in `STATE.md` [README.md:91]().

### loop-context
A stateful memory manager and circuit breaker for long-running agent sessions. it uses a `loop-ledger.json` to track execution history [README.md:92](), [tools/loop-init/src/cli.ts:187-196]().

---

## Technical Mapping Diagrams

### Loop Anatomy to Code Entities
This diagram maps the conceptual "Anatomy of a Loop" to specific file entities and skills found in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Schedule["Schedule / Cadence"]
        Triage["Triage Work"]
        Memory["Persistent Memory"]
        Action["Perform Fix"]
        Verify["Independent Check"]
    end

    subgraph "Code Entity Space"
        WF[".github/workflows/daily-triage.yml"]
        SkillT["skills/loop-triage/SKILL.md"]
        State["STATE.md"]
        SkillF["skills/minimal-fix/SKILL.md"]
        Verifier["skills/loop-verifier/SKILL.md"]
    end

    Schedule --- WF
    Triage --- SkillT
    Memory --- State
    Action --- SkillF
    Verify --- Verifier
```
**Sources:** [README.md:117-123](), [tools/loop-init/src/cli.ts:49-57](), [tools/loop-init/src/cli.ts:138-143](), [examples/hermes/daily-triage.md:11-13]()

### Tooling Lifecycle and Data Flow
This diagram illustrates how the CLI tools interact with project files to manage the loop lifecycle.

```mermaid
flowchart LR
    Init["loop-init"] -- "scaffolds" --> Files["skills/ <br/> STATE.md <br/> loop-budget.md <br/> loop-run-log.md"]
    Files -- "analyzed by" --> Audit["loop-audit"]
    Files -- "monitored by" --> Sync["loop-sync"]
    Files -- "guarded by" --> Context["loop-context"]
    Audit -- "produces" --> Score["Readiness Score"]

    subgraph "CLI Tool Suite"
        Init
        Audit
        Sync
        Context
    end
```
**Sources:** [tools/loop-init/src/cli.ts:203-210](), [README.md:88-92](), [tools/loop-init/src/cli.ts:161-164]()

---

## Glossary Table

| Term | Implementation / File Pointer | Description |
| :--- | :--- | :--- |
| **Cadence** | `tools/loop-init/src/cli.ts` (maxRunsPerDay) | The frequency at which a loop runs, determining the daily token budget [tools/loop-init/src/cli.ts:60-71](). |
| **Circuit Breaker** | `tools/loop-context` | Logic to halt loops if they stagnate or exceed budgets, using `loop-ledger.json` [tools/loop-init/src/cli.ts:187-196](). |
| **Goal** | `LEDGER_GOAL` | A persistent objective seeded into the circuit breaker to prevent infinite loops [tools/loop-init/src/cli.ts:188-196](). |
| **Kill Switch** | `loop-budget.md` | A manual override file used to immediately pause all automated loop activity [tools/loop-init/src/cli.ts:204-205](). |
| **Pattern** | `Pattern` type | A predefined loop configuration (e.g., `pr-babysitter`, `ci-sweeper`) supported by starters [tools/loop-init/src/cli.ts:12-19](). |
| **Token Cap** | `dailyCap` | The maximum number of tokens a loop is allowed to consume per day [tools/loop-init/src/cli.ts:60-71](). |

**Sources:** [tools/loop-init/src/cli.ts:12-71](), [tools/loop-init/src/cli.ts:187-196](), [README.md:88-94]()