<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.qoder-plugin/plugin.json](.qoder-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/docs/introduction.md](docs/docs/introduction.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/introduction.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/introduction.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [qwen-extension.json](qwen-extension.json)

</details>



**Better Harness** is a diagnostic and engineering toolchain designed to make repository workflows legible and safe for AI coding agents. It provides a structured way to measure how well an AI understands tasks, executes changes, and validates results, turning fuzzy "it works" claims into durable, evidence-backed reports.

The system evaluates the **Agent Work Loop**—a five-dimension lifecycle—to identify friction points and provide prioritized findings with scoped repair plans.

## The Agent Work Loop
The core of Better Harness is the Agent Work Loop. It shifts the focus from just reviewing code diffs to reviewing the entire system of delivery [README.md:92-108]().

### Agent Work Loop Dimensions
| Dimension | Purpose | Backed By |
| :--- | :--- | :--- |
| **Task Understanding** | Does the agent know the goal and "done" state? | `AGENTS.md`, `DESIGN.md`, Specs |
| **Controlled Execution** | Is work on supported, repeatable paths? | Skills, MCP tools, Sandbox |
| **Change Validation** | Is there proof the change actually works? | Tests, Linters, Git Hooks |
| **Reliable Delivery** | Does AI speed bypass quality safeguards? | Human Review, CI/CD, Rollbacks |
| **Learning Capture** | Does the next task benefit from this one? | Loop Discovery, Memory, Rules |

**Sources:** [README.md:122-132](), [README.zh-CN.md:112-122]()

### Conceptual Flow
The following diagram illustrates how the Agent Work Loop bridges the gap between natural language intent and the code entity space.

**Diagram: Agent Work Loop to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        Task["Task Goal & Definition of Done"]
        Lessons["Recurring Lessons & Friction"]
    end

    subgraph "Agent Work Loop (Process)"
        U["Task Understanding"]
        E["Controlled Execution"]
        V["Change Validation"]
        D["Reliable Delivery"]
        L["Learning Capture"]
    end

    subgraph "Code Entity Space (Implementation)"
        direction TB
        Docs["AGENTS.md / DESIGN.md"]
        Skills["skills/ (SKILL.md)"]
        Hooks["hooks/git-scripts/"]
        Scripts["scripts/harness-analysis/"]
        Discovery["references/loop-engineering/loop-discovery.md"]
    end

    Task --> U
    U --- Docs
    E --- Skills
    V --- Hooks
    D --- Scripts
    L --- Discovery
    L --> Lessons
    
    U --> E --> V --> D --> L
    L -.->|"Feedforward"| U
```
**Sources:** [README.md:112-124](), [package.json:29-36](), [package.json:72-74]()

## Harness Inspector
Added in version 0.6.0, the **Harness Inspector** is a read-only delivery provenance workbench [CHANGELOG.md:90-101](). It correlates product intent (the Feature Tree) with coding-agent sessions, tool calls, and Git commits into a self-contained HTML report. It allows teams to replay sessions and inspect exactly how a change was produced.

For details, see [Harness Inspector](#4).

**Diagram: Harness Inspector Evidence Correlation**
```mermaid
graph TD
    subgraph "Product Intent"
        FT["Feature Tree (Capability)"]
        Story["User Story / Task"]
    end

    subgraph "Agent Activity"
        Session["Coding Session (ULID)"]
        Tools["NormalizedToolActivityV1"]
    end

    subgraph "Git Provenance"
        Commit["Git Commit (SHA)"]
        Trailer["Harness-Session Trailer"]
    end

    FT --> Story
    Story -.->|"correlate.mjs"| Session
    Session --> Tools
    Session --- Commit
    Commit --- Trailer
```
**Sources:** [CHANGELOG.md:90-108](), [CHANGELOG.md:59-69]()

## Architecture & Toolchain
Better Harness operates as a multi-agent pipeline. When a user runs the `/better-harness` command, the system initiates a parallel analysis of the current environment [README.md:134-144]().

1.  **Evidence Collection:** The `better-harness report` CLI command gathers facts from three independent domains.
2.  **Parallel Analysis:** Three specialized agents (Session, Project, and Customize) process the evidence.
3.  **Lead Reconciliation:** A Lead Agent merges findings, assigns scores, and generates the final report.

**Sources:** [README.md:149-157](), [CHANGELOG.md:103-108]()

## Key Capabilities
The toolchain is organized into business-named capabilities located in the `scripts/` directory [package.json:66-70]():

*   **Harness Analysis:** Orchestrates the evidence bundle and report rendering.
    *   *Entrypoint:* `scripts/harness-analysis/`
*   **Session Analysis:** Normalizes behavior across different AI hosts (Claude, Codex, Qoder, etc.).
    *   *Entrypoint:* `scripts/session-analysis/`
*   **Agent Customize:** Inventories configured agent assets and host capability claims.
    *   *Entrypoint:* `scripts/agent-customize/`
*   **Harness Inspector:** Provides the read-only provenance workbench.
    *   *Entrypoint:* `scripts/harness-inspector/cli.mjs` [package.json:78-79]()

## Next Steps
To dive deeper into specific areas of the codebase, refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Setup instructions for supported hosts (Claude Code, Codex, Qoder, Cursor, etc.) and the `npx` quickstart.
*   **[Core Concepts & Terminology](#1.2)**: Detailed definitions of the Agent Work Loop dimensions, Software Fluency, and evidence states.
*   **[Architecture & Directory Structure](#2)**: Repository layout, ownership boundaries, and AI-routing conventions.
*   **[The /better-harness Skill & Workflow](#3)**: Details on the five-step execution pipeline from evidence to report.
*   **[Harness Inspector](#4)**: The data pipeline and UI workbench for session/commit correlation.
*   **[Scripts & CLI Capabilities](#5)**: Technical reference for the modular automation entrypoints.
*   **[References & Guidance Library](#8)**: Human-readable prose for engineering practices.

**Sources:** [README.md:33-53](), [CONTRIBUTING.md:63-81](), [CHANGELOG.md:6-21]()

---

