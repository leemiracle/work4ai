<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 1 Overview · fetched 2026-11-19 -->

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

