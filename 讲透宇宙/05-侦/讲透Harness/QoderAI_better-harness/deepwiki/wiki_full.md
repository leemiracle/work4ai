# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/docs/installation.mdx](docs/docs/installation.mdx)
- [docs/docs/your-first-report.md](docs/docs/your-first-report.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/installation.mdx](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/installation.mdx)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/your-first-report.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/your-first-report.md)
- [docs/specs/2026-08-13-inspector-open-flag.md](docs/specs/2026-08-13-inspector-open-flag.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [scripts/harness-inspector/open-report.mjs](scripts/harness-inspector/open-report.mjs)

</details>



This page provides a technical walkthrough for setting up **Better Harness** across supported AI coding hosts, executing the initial evaluation, and managing the codebase from source. Better Harness is designed to review how coding agents understand, execute, and validate software changes by analyzing the **Agent Work Loop** [README.md:122-132]().

## 1. Supported Host Setup

Better Harness integrates with several coding agent platforms via host adapters. Each adapter handles session discovery, asset inventory, and report rendering specific to that environment [docs/docs/hosts/adapter-matrix.md:9-12]().

### Host Matrix & Installation Commands

| Host Platform | Support Level | Public Entry Point | Default Output |
| :--- | :--- | :--- | :--- |
| **Claude Code** | Verified Quickstart | Marketplace plugin | HTML + Markdown |
| **Codex** | Verified Quickstart | Desktop + CLI marketplace | HTML + Markdown |
| **Qoder** | Verified Quickstart | Built into Desktop | Qoder Canvas |
| **Cursor** | Verified Quickstart | Source-local plugin | Cursor Canvas |
| **Qwen Code** | Verified Quickstart | Extension | HTML + Markdown |
| **GitHub Copilot** | Verified Quickstart | CLI marketplace | HTML + Markdown |
| **Grok / Kimi / Pi** | Adapter Support | Manual / Config-based | HTML + Markdown |

**Sources:** [docs/docs/hosts/adapter-matrix.md:24-35](), [docs/src/pages/index.js:135-240]()

### Detailed Setup by Host

#### Claude Code
Register the repository as a marketplace and install the plugin.
```text
/plugin marketplace add QoderAI/better-harness
/plugin install better-harness@better-harness
```
Verify with `claude plugin details better-harness@better-harness` [docs/docs/installation.mdx:77-95]().

#### Codex (Desktop & CLI)
- **Desktop**: **Settings > Plugins > + Add > From Marketplace**. Use URL `https://github.com/QoderAI/better-harness.git` and ref `main` [docs/docs/installation.mdx:115-124]().
- **CLI**: `codex plugin marketplace add <URL> --ref main` followed by `codex plugin add better-harness@better-harness` [docs/docs/installation.mdx:132-141]().

#### Qoder (Desktop / CLI)
Better Harness is natively integrated into Qoder Desktop (1.18.0+). It appears in the **Quest** sidebar as "Better Harness (Beta)" [docs/docs/installation.mdx:174-186]().

#### Cursor
Cursor requires loading the source-local plugin. Currently, this is managed by cloning the repository and loading via `--plugin-dir` [docs/docs/installation.mdx:211-218]().

#### More Adapters (Grok, Kimi Code, Pi)
These hosts are supported via the adapter layer but may require manual skill symlinking (Grok) or manifest registration in `package.json` (Pi) [docs/docs/hosts/adapter-matrix.md:78-111]().

---

## 2. Quick-Start Execution

### The Report Prompt
Once installed, use the host-specific prompt to trigger the analysis:
- **Claude/Qoder/Cursor/Qwen**: `/better-harness analyze this project...`
- **Codex Desktop**: `@better-harness analyze...`
- **Codex CLI**: `$better-harness:better-harness analyze...`
[docs/docs/your-first-report.md:9-16]()

### The Zero-Argument Inspector Quickstart
For local provenance analysis without a coding agent, use the Harness Inspector CLI:
```bash
npx @qoder-ai/better-harness inspector
```
This command triggers the `render` subcommand, which performs the **Collect → Normalize → Correlate → Render** pipeline to produce a self-contained HTML workbench [docs/specs/2026-08-13-inspector-open-flag.md:37-39]().

**Diagram: Request to Code Entity Flow**
```mermaid
graph TD
    User["User Prompt: '/better-harness'"] --> HostAdapter["Host Adapter (adapter-matrix.md)"]
    HostAdapter --> SkillContract["SKILL.md (Execution Contract)"]
    SkillContract --> CLI["better-harness.mjs (Root CLI)"]
    CLI --> Collector["Evidence Bundle (scripts/harness-analysis/)"]
    Collector --> ThreeAgents["3-Agent Evidence Pass (Isolation Rules)"]
    ThreeAgents --> LeadAgent["Lead Reconciliation (scripts/harness-analysis/)"]
    LeadAgent --> Renderer["Report Renderer (templates/reporting/)"]
    Renderer --> FinalReport["report.html / findings.json"]
```
**Sources:** [README.md:151-158](), [docs/docs/hosts/adapter-matrix.md:67-74]()

---

## 3. Development & Packaging from Source

### Prerequisites
- **Node.js**: `>=22.20.0 <25.0.0`
- **npm**: `>=10.9.3 <12.0.0`
[docs/docs/installation.mdx:25-33]()

### Packaging Pipeline
The project uses `build-host-plugin.mjs` to generate the seven distinct plugin metadata roots required for various hosts [docs/docs/hosts/adapter-matrix.md:37-41]().

**Diagram: Source to Artifact Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        SRC["scripts/ & skills/"]
        PKG["scripts/packaging/build-host-plugin.mjs"]
    end
    
    subgraph "Host Artifact Space"
        CL["Claude: .claude-plugin/"]
        CX["Codex: .codex-plugin/"]
        CU["Cursor: .cursor-plugin/"]
        QO["Qoder: .qoder-plugin/"]
        QW["Qwen: qwen-extension.json"]
    end

    SRC --> PKG
    PKG --> CL
    PKG --> CX
    PKG --> CU
    PKG --> QO
    PKG --> QW
```
**Sources:** [docs/docs/hosts/adapter-matrix.md:24-35](), [docs/docs/installation.mdx:12-15]()

### Inspector Development
To work on the Harness Inspector, use the following commands:
- **Render & Open**: `node scripts/harness-inspector/cli.mjs render --open` [scripts/harness-inspector/open-report.mjs:14-16]().
- **Static Inspection**: `node scripts/better-harness.mjs report --no-sessions` [docs/docs/your-first-report.md:61-63]().

---

## 4. Implementation: The Evidence Pipeline

The `better-harness` workflow is powered by three independent evidence agents that feed into a lead reconciliation pass [README.md:151-158]().

1.  **Session Evidence**: Adapters in `scripts/session-analysis/` discover local transcripts (e.g., `~/.copilot/session-state/` for Copilot) [docs/docs/installation.mdx:288-290]().
2.  **Project Harness**: Scans for `AGENTS.md`, `DESIGN.md`, and Git hooks [README.md:128-132]().
3.  **Agent Customize**: Inventories configured assets like MCP tools and custom instructions [README.md:136-138]().

The **Lead Agent** merges these findings, ensuring that if evidence is missing, it is explicitly labeled as such in the `findings.json` artifact [README.md:140-143]().

**Sources:** [README.md:122-143](), [docs/docs/hosts/adapter-matrix.md:9-12](), [docs/docs/installation.mdx:96-99]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/concepts/glossary.md](docs/docs/concepts/glossary.md)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/docs/reference/architecture.md](docs/docs/reference/architecture.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md)
- [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md](docs/specs/2026-08-04-agent-verify-loop-cross-stack.md)
- [docs/specs/2026-08-04-agent-verify-loop-reference.md](docs/specs/2026-08-04-agent-verify-loop-reference.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [models/agent-work-loop.md](models/agent-work-loop.md)
- [models/software-fluency.md](models/software-fluency.md)
- [references/loop-engineering/loop-blueprint.md](references/loop-engineering/loop-blueprint.md)
- [skills/better-harness/references/project-harness.md](skills/better-harness/references/project-harness.md)

</details>



Better Harness is an engineering framework designed to make repositories legible and safe for AI coding agents. It provides the vocabulary and toolchain to measure repository readiness, guard changes via lifecycle hooks, and feed operational insights back into reusable skills and rules [README.md:15-19]().

The system operates on a **feedforward/feedback loop** design philosophy: it combines guidance available before work starts (feedforward) with signals available after the agent acts (feedback) to generate a diagnostic report that leads to prioritized repository improvements [README.md:112-120]().

## The Harness & Task Episode

At the center of the Better Harness vocabulary are the concepts of the **Harness** and the **Task Episode**.

*   **Harness**: The engineering environment around an agent (scripts, hooks, documentation, tests) that makes a change loop bounded and recoverable [docs/docs/concepts/glossary.md:27]().
*   **Task Episode**: One user goal with one acceptance boundary; the review unit for behavior claims and the scope for session evidence [docs/docs/concepts/glossary.md:30]().

### The Agent Work Loop
A "good" harness allows an agent to complete a standardized work loop. Better Harness scores repositories based on how well they support this sequence:
`understand context -> bounded change -> choose validation -> interpret failure -> repair -> re-run validation -> state residual risk` [docs/docs/concepts/glossary.md:28]().

---

## The Five Lifecycle Dimensions
When analyzing an agent's performance within a Task Episode, Better Harness evaluates five dimensions. These dimensions connect repository engineering facts to observed outcomes.

| Dimension | Technical Definition | Code/Model Reference |
| :--- | :--- | :--- |
| **Task Understanding** | Does the agent know the goal and what "done" means? | [README.md:128]() |
| **Controlled Execution** | Is the work on supported, repeatable paths (Skills, MCP)? | [README.md:129]() |
| **Change Validation** | Is there evidence (tests, lint, hooks) the change works? | [README.md:130]() |
| **Reliable Delivery** | Does AI speed bypass quality checks or acceptance? | [README.md:131]() |
| **Learning Capture** | Does the next task benefit from this one (Memory, Loop Discovery)? | [README.md:132]() |

Sources: [README.md:122-133](), [docs/src/pages/index.js:9-61]()

---

## Software Fluency & AI Readiness
While Lifecycle Dimensions focus on *behavior*, **Software Fluency** focuses on the *static repository state*. This model is used for repository-only scores and the independent project evidence pass [models/software-fluency.md:3-9]().

### The Five Software Capabilities
1.  **Context Map**: Can an agent reach the right context, boundary, and risk route?
2.  **Environment Readiness**: Can it enter a versioned environment and run/reset resources?
3.  **Fast Feedback**: Do affected checks return timely, actionable evidence?
4.  **Quality Gates**: Are relevant rules mechanically checked and repairable?
5.  **Change Safety**: Are agent changes bounded, accepted through evidence, and recoverable?
Sources: [models/software-fluency.md:74-90](), [skills/better-harness/references/project-harness.md:25-31]()

### AI Readiness Ladder (L1–L5)
The system categorizes repository maturity into five levels:
*   **L1 Awareness**: Basic documentation and manual awareness.
*   **L2 Assisted**: Basic scripts and tool assistance.
*   **L3 Structured**: Standardized entry points and machine-readable metadata.
*   **L4 Spec-Governed**: Automated gates and spec-driven traceability.
*   **L5 Closed-Loop**: Self-healing harness with adaptive behavior.
Sources: [models/software-fluency.md:92](), [docs/docs/concepts/glossary.md:40]()

---

## Evidence States & Findings
The Better Harness analysis engine processes raw data into structured **Findings**.

### Evidence States (Harness Inspector Vocabulary)
The system is "deliberately honest" [README.md:140](). Evidence is classified to distinguish what was actually seen versus what was assumed:
*   **Explicit**: Directly observed tool calls or file content.
*   **Observed**: Behavior verified during the session execution.
*   **Candidate**: Indirect signals that suggest a capability but lack proof of execution.
*   **Contextual**: Background information that informs the analysis but isn't direct proof.
Sources: [README.md:18-19](), [docs/docs/concepts/glossary.md:49]()

### Findings & Support Tracks
A **Finding** is a specific diagnostic result stored in `findings.json`. Based on the severity and type of findings, the system suggests one of three **Support Tracks**:
1.  **Bootstrap**: Initial setup for 0→1 projects (e.g., creating specs, `AGENTS.md`).
2.  **Operationalize**: Improving existing tools and feedback loops.
3.  **Optimize**: Refining the loop for efficiency and closed-loop learning.
Sources: [README.md:103-109](), [docs/docs/concepts/glossary.md:58-61]()

---

## System Data Flow & Implementation

### Concept to Code Mapping: Evidence Synthesis
Title: "Evidence Synthesis: Concept to Code Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Episode"]
        B["Software Fluency"]
        C["Lifecycle Dimensions"]
    end

    subgraph "Code Entity Space"
        S1["scripts/session-analysis/"]
        S2["scripts/core-change-watch/"]
        S3["scripts/harness-analysis/"]
        M1["models/agent-work-loop.md"]
        M2["models/software-fluency.md"]
        T1["findings.json"]
        I1["scripts/harness-inspector/"]
    end

    A -- "Analyzed by" --> S1
    B -- "Analyzed by" --> S2
    S1 -- "Scores via" --> M1
    S2 -- "Scores via" --> M2
    S1 & S2 -- "Aggregated by" --> S3
    S3 -- "Produces" --> T1
    I1 -- "Correlates Commits to" --> A
    C -- "Defined in" --> M1
```
Sources: [README.md:151-157](), [docs/docs/reference/architecture.md:38-50](), [models/software-fluency.md:18-22]()

### The Analysis Pipeline
Title: "The /better-harness Execution Pipeline"
```mermaid
sequenceDiagram
    participant U as User/Agent
    participant C as better-harness CLI
    participant A as Parallel Evidence Agents
    participant L as Lead Agent
    participant R as Report Renderer

    U->>C: better-harness report (Evidence Bundle)
    C->>A: Agent 1 (Session), 2 (Harness), 3 (Customize)
    A-->>L: Candidate Findings & Briefs
    L->>L: Lead Reconciliation & Scoring
    L->>R: scripts/harness-analysis/renderers/
    R-->>U: findings.json, report.html, report.md
```
Sources: [README.md:153](), [docs/docs/reference/architecture.md:9-13](), [skills/better-harness/references/project-harness.md:87-98]()

---

## Design Principles

### Progressive Disclosure
Reveal context to an agent by task, not all at once. This prevents context window pollution and ensures the agent focuses on relevant boundaries [docs/docs/concepts/glossary.md:32]().

### Traceability Chain
Better Harness tracks product intent through the delivery lifecycle. The **Harness Inspector** correlates these using the `Harness-Session` and `Entire-Checkpoint` trailers in Git commits to link code changes back to the specific agent session that created them [README.md:70-75]().

Sources: [README.md:103-109](), [docs/docs/concepts/glossary.md:48-51]()

---

# Page: Architecture & Directory Structure

# Architecture & Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/adrs/README.md](docs/adrs/README.md)
- [docs/adrs/developer-experience-system.md](docs/adrs/developer-experience-system.md)
- [docs/adrs/directory-structure.md](docs/adrs/directory-structure.md)
- [docs/community.md](docs/community.md)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/specs/2026-07-31-developer-experience-system.md](docs/specs/2026-07-31-developer-experience-system.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



This page provides a high-level overview of the Better Harness repository layout, the principles governing its evolution, and the AI-routing conventions used to maintain order across multiple agent hosts.

## Core Architecture Principles

The repository is designed around **minimum runnable atomic capabilities**. Every business capability resides in a dedicated directory under `scripts/` and is intended to be copyable, executable, testable, and distributable [docs/ARCHITECTURE.md:10-10](). 

Key architectural boundaries include:
*   **Thin Facades**: The root CLI `scripts/better-harness.mjs` is a thin facade that dispatches to capability-owned commands with argv arrays and does not own product logic or host adapters [docs/ARCHITECTURE.md:12-14]().
*   **Host Isolation**: Host-specific shells (e.g., `.claude-plugin/`, `.qoder-plugin/`, `.cursor-plugin/`, `qwen-extension.json`) are kept thin, containing only native install and discovery metadata [docs/adrs/directory-structure.md:38-53](). Product logic remains in canonical owners like `skills/`, `models/`, or `scripts/` [docs/ARCHITECTURE.md:16-17]().
*   **Business-Named Boundaries**: The system avoids generic umbrellas like `scripts/core/` in favor of specific capabilities representing distinct concerns [docs/ARCHITECTURE.md:17-17](), [docs/ARCHITECTURE.md:36-36]().

### Code Entity Relationship: Architecture Routing

The following diagram illustrates how intent is routed from natural language space into specific code entities within the repository.

**Diagram: AI Intent Routing to Code Entities**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    A["'How do I evaluate my agent's work?'"]
    B["'Run a report on this session'"]
    C["'Improve my coding practices'"]
  end

  subgraph "Code_Entity_Space"
    A --> D["models/agent-work-loop.md"]
    B --> E["scripts/harness-analysis/cli.mjs"]
    C --> F["skills/change-traceability-review/SKILL.md"]
  end

  subgraph "Support_Logic"
    E --> G["scripts/session-analysis/platforms/"]
    F --> H["scripts/agent-customize/index.mjs"]
  end
```
Sources: [docs/ARCHITECTURE.md:16-17](), [docs/adrs/directory-structure.md:60-63](), [docs/adrs/directory-structure.md:86-89](), [docs/adrs/directory-structure.md:95-96]()

## Directory Structure Overview

The repository uses an AI-optimized directory structure categorized by status: `[active]`, `[generated]`, `[target]`, or `[candidate]` [docs/adrs/directory-structure.md:26-33]().

| Directory | Status | Purpose |
| :--- | :--- | :--- |
| `skills/` | `[active]` | Canonical shared workflows and execution contracts [docs/adrs/directory-structure.md:60-63](). |
| `models/` | `[active]` | Maturity models and embedded detector contracts [docs/adrs/directory-structure.md:64-67](). |
| `scripts/` | `[active]` | Executable automation split by business capability [docs/adrs/directory-structure.md:77-109](). |
| `references/` | `[active]` | Human guidance for session evidence, project harness, and agent customization [docs/adrs/directory-structure.md:130-136](). |
| `templates/` | `[active]` | Reporting structures and visual style grammars [docs/adrs/directory-structure.md:144-150](). |
| `hooks/` | `[active]` | Git lifecycle scripts and blast-radius analysis [docs/adrs/directory-structure.md:113-117](). |

For a detailed reference on directory ownership rules and contribution routing, see [Directory Structure ADR](#2.3).

Sources: [docs/adrs/directory-structure.md:34-150]()

## Evaluation & Maturity Models

The harness operates on two primary evaluation frameworks:
1.  **Agent Work Loop**: Evaluates task episodes across five lifecycle dimensions: Task Understanding, Controlled Execution, Change Validation, Reliable Delivery, and Learning Capture [README.md:124-133]().
2.  **Software Fluency**: Measures AI readiness via the AI Readiness Ladder (L1–L5) and harness-engineering contracts (F0–F4).

These models provide the scoring rules used by the `harness-analysis` capability to generate reports. For details, see [Evaluation Models](#2.1).

## Host Adapter Matrix & Capability Registry

Better Harness supports ten capability-level host adapters, including Claude Code, Codex, Qoder, Cursor, Qwen Code, GitHub Copilot, Grok, Kimi Code, Pi, and WorkBuddy [docs/docs/hosts/adapter-matrix.md:16-17]().

Adapters are responsible for:
*   **Session Evidence**: Normalizing logs (e.g., `updates.jsonl` for Grok) via `scripts/session-analysis/platforms/` [docs/adapters/README.md:34-45]().
*   **Asset Provisioning**: Inventorying host-local configurations and agent skills [scripts/coding-agent-practices/inventory.mjs:17-26]().
*   **Host Capability Registry**: Centralizing host identity and capability claims (e.g., `SESSION_ANALYSIS`, `ASSET_PRACTICES`) in `scripts/host-support/` [scripts/coding-agent-practices/inventory.mjs:18-26](), [docs/ARCHITECTURE.md:24-26]().

For details, see [Host Adapter Matrix & Capability Registry](#2.2).

### Code Entity Relationship: Evidence Flow

This diagram shows how evidence flows from various host-specific files into the centralized analysis scripts.

**Diagram: Evidence Flow from Host to Analysis**
```mermaid
graph LR
  subgraph "Host_Artifacts"
    H1[".claude-plugin/plugin.json"]
    H2[".agents/skills/SKILL.md"]
    H3["updates.jsonl"]
  end

  subgraph "Capability_Owners"
    SA["scripts/session-analysis/platforms/"]
    AC["scripts/agent-customize/providers/"]
    HA["scripts/harness-analysis/"]
  end

  H1 --> SA
  H3 --> SA
  H2 --> AC
  SA --> HA
  AC --> HA
  HA --> R["templates/reporting/"]
```
Sources: [docs/adapters/README.md:34-45](), [docs/adrs/directory-structure.md:95-96](), [docs/adrs/directory-structure.md:86-89]()

## Sub-Pages
*   [Evaluation Models](#2.1) — Detailed breakdown of the Agent Work Loop, Software Fluency, and AI Readiness Ladder.
*   [Host Adapter Matrix & Capability Registry](#2.2) — Technical specifications for all 10 supported hosts and the capability registry.
*   [Directory Structure ADR](#2.3) — The canonical reference for directory ownership, AI-optimized status, and contribution routing.

---

# Page: Evaluation Models

# Evaluation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/concepts/glossary.md](docs/docs/concepts/glossary.md)
- [docs/docs/reference/architecture.md](docs/docs/reference/architecture.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md)
- [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md](docs/specs/2026-08-04-agent-verify-loop-cross-stack.md)
- [docs/specs/2026-08-04-agent-verify-loop-reference.md](docs/specs/2026-08-04-agent-verify-loop-reference.md)
- [models/agent-work-loop.md](models/agent-work-loop.md)
- [models/software-fluency.md](models/software-fluency.md)
- [references/loop-engineering/loop-blueprint.md](references/loop-engineering/loop-blueprint.md)
- [skills/better-harness/references/project-harness.md](skills/better-harness/references/project-harness.md)

</details>



This page documents the technical models used by Better Harness to measure repository legibility, agent performance, and engineering maturity. Better Harness employs three distinct but interconnected models to provide a holistic view of the "AI Readiness" of a codebase.

## 1. Agent Work Loop Model (Lifecycle)

The **Agent Work Loop** is the primary evaluation model. It reviews whether a coding-agent Harness can carry one task from clear intent to a validated, reliably delivered result [models/agent-work-loop.md:3-9](). It shifts the focus from "did the code change?" to "was the work produced through a safe, verifiable, and repeatable process?".

### Five Lifecycle Dimensions
Every task evaluated by the `/better-harness` skill is scored across five stable review identities [models/agent-work-loop.md:78-89]():

| Dimension | ID | Reader Question |
| :--- | :--- | :--- |
| **Task Understanding** | `task-understanding` | Does the agent apply authoritative context and keep work within an explicit scope? |
| **Controlled Execution** | `controlled-execution` | Can the agent operate the project through supported routes within enforced boundaries? |
| **Change Validation** | `change-validation` | Does the agent run relevant verification and diagnose/repair failures with observability? |
| **Reliable Delivery** | `reliable-delivery` | Is the result accepted at its delivery boundary with risk-appropriate approval? |
| **Learning Capture** | `learning-capture` | Does the Harness turn recurring opportunities into reusable improvements? |

### Task Episode Evidence & Scoring
The model operates on **Task Episodes**—one user goal with one acceptance boundary [models/agent-work-loop.md:13-16](). Scoring is constrained by the **Evidence State** of the findings [models/agent-work-loop.md:95-103]():
*   **Present:** An owned mechanism or review contract exists.
*   **Wired:** The relevant task, trigger, or owner route can reach it.
*   **Exercised:** A linked episode or inspection used it and retained a result.
*   **Outcome-supported:** A comparable later result supports the claimed effect.
*   **Missing:** Inspected evidence confirms a required mechanism is absent.
*   **Unobserved:** The available observation boundary cannot decide.

Evidence limits score confidence; for example, a dimension with only `Present` evidence is capped at a score of 74, while `Exercised` evidence allows scores up to 100 [models/agent-work-loop.md:110-117]().

### Process Flow Diagram
The following diagram bridges the natural language dimensions to the system entities and evidence states defined in the codebase.

**Agent Work Loop Implementation Bridge**
```mermaid
graph LR
    subgraph "Natural Language Space"
        TU["Task Understanding"]
        CE["Controlled Execution"]
        CV["Change Validation"]
        RD["Reliable Delivery"]
        LC["Learning Capture"]
    end

    subgraph "Evidence States (models/agent-work-loop.md)"
        PRESENT["Present"]
        WIRED["Wired"]
        EXERCISED["Exercised"]
        OUTCOME["Outcome-supported"]
    end

    subgraph "Harness Entities (scripts/session-analysis/)"
        EPISODE["Task Episode"]
        FACETS["Semantic Facets"]
        LEDGER["Intervention Ledger"]
    end

    TU --> PRESENT
    CE --> WIRED
    CV --> EXERCISED
    RD --> EPISODE
    LC --> LEDGER
    
    EPISODE --> OUTCOME
    FACETS --> EPISODE
```
**Sources:** [models/agent-work-loop.md:13-53](), [models/agent-work-loop.md:78-117](), [docs/docs/concepts/glossary.md:25-42]()

---

## 2. Software Fluency Model (Project Lens)

The **Software Fluency** model provides a static repository-level lens. It owns the traditional software-engineering question: what repository capabilities are strong enough to support reliable agent work? [models/software-fluency.md:3-4]().

### The Five Capabilities
The project Harness subagent inspects these five project capabilities [models/software-fluency.md:13-16]():
1.  **Context Map:** Can an agent reach the right context, boundary, risk, and next step? [skills/better-harness/references/project-harness.md:27]()
2.  **Environment Readiness:** Can it enter a versioned, bounded, diagnosable environment without guessing? [skills/better-harness/references/project-harness.md:28]()
3.  **Fast Feedback:** Do affected checks return timely, actionable behavior evidence? [skills/better-harness/references/project-harness.md:29]()
4.  **Quality Gates:** Are relevant rules mechanically checked and repairable? [skills/better-harness/references/project-harness.md:30]()
5.  **Change Safety:** Are agent changes bounded, accepted through evidence, and recoverable? [skills/better-harness/references/project-harness.md:31]()

### AI Readiness Ladder (L1–L5)
The **AI Readiness Ladder** defines the maturity scale for these capabilities [models/software-fluency.md:92-105]():
*   **L1 (Awareness):** Partial/declarative evidence exists.
*   **L2 (Assisted):** A runnable baseline is available.
*   **L3 (Structured):** Integrated, affected, or enforced behavior.
*   **L4 (Spec-Governed):** Observed, auditable behavior.
*   **L5 (Closed-Loop):** Adaptive behavior with automated learning capture.

**Sources:** [models/software-fluency.md:3-16](), [models/software-fluency.md:92-105](), [skills/better-harness/references/project-harness.md:25-31]()

---

## 3. Harness Engineering Contract (F0–F4)

The **F-model** (F0 through F4) represents the **Harness Drive Plane** ladder (D0–D4 in some contexts), documenting the fidelity of the verification environment [docs/docs/concepts/glossary.md:38-40]().

| Level | Name | Technical Requirement |
| :--- | :--- | :--- |
| **F0/D0** | **Manual/Opaque** | No standard drive plane; agent must perform manual validation. |
| **F1/D1** | **Declarative** | Validation intent exists in docs/comments but is not executable. |
| **F2/D2** | **Scripted** | Local scripts/tests exist but lack environment isolation. |
| **F3/D3** | **Integrated** | Full environment reset and isolated execution available. |
| **F4/D4** | **Observability-Linked** | Verification is linked to trace IDs and outcome surfaces. |

**Sources:** [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md:10-19](), [docs/docs/concepts/glossary.md:38-42]()

---

## 4. Model Routing & Data Flow

The `Lead Agent` reconciles these models by synthesizing three independent evidence streams [docs/docs/reference/architecture.md:9-13]().

**Evidence Synthesis Pipeline**
```mermaid
graph TD
    subgraph "Independent Agents"
        A1["Agent 1: Session Evidence<br/>(scripts/session-analysis/)"]
        A2["Agent 2: Project Harness<br/>(scripts/core-change-watch/)"]
        A3["Agent 3: Agent Customize<br/>(scripts/agent-customize/)"]
    end

    subgraph "Lead Reconciliation"
        LEAD["Lead Agent<br/>(Reconciliation Pass)"]
    end

    subgraph "Model Routing"
        M1["Agent Work Loop<br/>(Behavioral)"]
        M2["Software Fluency<br/>(Static)"]
        M3["Loop Engineering<br/>(Recurrence)"]
    end

    A1 --> LEAD
    A2 --> LEAD
    A3 --> LEAD

    LEAD --> M1
    LEAD --> M2
    LEAD --> M3

    M1 --> REPORT["findings.json"]
    M2 --> REPORT
    M3 --> REPORT
```

### Routing Logic
*   **Agent Work Loop:** Active by default for all `/better-harness` skill runs to judge task behavior [models/agent-work-loop.md:3-9]().
*   **Software Fluency:** Triggered for standalone static scans or project-only lenses where session evidence is unavailable [models/software-fluency.md:8-12]().
*   **Loop Engineering:** Triggered when the Harness detects lifecycle or recurring maintenance opportunities that should be turned into durable owners [references/loop-engineering/loop-blueprint.md:21-23]().

**Sources:** [docs/docs/reference/architecture.md:9-13](), [models/agent-work-loop.md:26-29](), [models/software-fluency.md:8-16](), [references/loop-engineering/loop-blueprint.md:9-32]()

---

# Page: Host Adapter Matrix & Capability Registry

# Host Adapter Matrix & Capability Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [.qoder-plugin/plugin.json](.qoder-plugin/plugin.json)
- [docs/specs/2026-07-28-a06-support-declaration-consistency.md](docs/specs/2026-07-28-a06-support-declaration-consistency.md)
- [docs/specs/2026-08-02-grok-host-adapter.md](docs/specs/2026-08-02-grok-host-adapter.md)
- [docs/specs/2026-08-04-async-report-validation-reads.md](docs/specs/2026-08-04-async-report-validation-reads.md)
- [package-lock.json](package-lock.json)
- [scripts/agent-customize/providers/grok.mjs](scripts/agent-customize/providers/grok.mjs)
- [scripts/harness-analysis/render-report.mjs](scripts/harness-analysis/render-report.mjs)
- [scripts/session-analysis/fs.mjs](scripts/session-analysis/fs.mjs)
- [scripts/session-analysis/platforms/cursor.mjs](scripts/session-analysis/platforms/cursor.mjs)
- [scripts/session-analysis/platforms/grok.mjs](scripts/session-analysis/platforms/grok.mjs)

</details>



The Host Adapter Matrix and Capability Registry centralize the integration logic for all supported AI environments. This system ensures that while the core evaluation logic remains canonical, platform-specific differences in discovery, asset inventory, session telemetry, and output rendering are handled by dedicated adapters [scripts/harness-analysis/render-report.mjs:8-10]().

## 1. Architectural Overview

The integration follows a decoupled architecture where the host shell (metadata) is separated from the execution logic (scripts). This allows the harness to maintain a consistent evaluation model while adapting to the unique telemetry and asset structures of each AI host [docs/specs/2026-08-02-grok-host-adapter.md:9-18]().

### Host Integration Data Flow
The following diagram illustrates how host-specific adapters bridge the gap between the local development environment ("Code Entity Space") and the AI's operational context ("Natural Language Space").

**Diagram: Host Adapter Evidence Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (AI Host)"
        A1["Claude Code / Codex / Qoder / Cursor / Grok"]
        A2["Session Transcripts (updates.jsonl / summary.json)"]
        A3["User Rules (CLAUDE.md / config.toml)"]
    end

    subgraph "CodeEntitySpace (better-harness)"
        B1["scripts/session-analysis/platforms/"]
        B2["scripts/agent-customize/providers/"]
        B3["templates/reporting/"]
        
        subgraph "CapabilityRegistry"
            C1["HOST_CAPABILITIES"]
            C2["hostIdsFor()"]
        end
    end

    A2 -- "Raw Telemetry" --> B1
    B1 -- "Normalized Evidence" --> C1
    A3 -- "Configured Assets" --> B2
    B2 -- "Inventory Baseline" --> C1
    C1 -- "Render Data" --> B3
```
**Sources:** [scripts/harness-analysis/render-report.mjs:8-10](), [scripts/agent-customize/providers/grok.mjs:1-7](), [docs/specs/2026-08-02-grok-host-adapter.md:20-33]()

## 2. Host Matrix & Capability Registry

The `HOST_CAPABILITIES` registry centralizes host identity and capability claims. This determines which hosts support features like Canvas rendering, session discovery, or asset inventory [scripts/harness-analysis/render-report.mjs:8-10]().

| Host | ID | Shell Path | Configured Assets Provider | Session Evidence Adapter | Default Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Claude Code** | `claude` | `.claude-plugin/` | `claude.mjs` | `claude.mjs` | HTML + MD |
| **Codex** | `codex` | `.codex-plugin/` | `codex.mjs` | `codex.mjs` | HTML + MD |
| **Qoder** | `qoder` | `.qoder-plugin/` | `qoder.mjs` | `qoder.mjs` | Qoder Canvas |
| **Cursor** | `cursor` | `.cursor-plugin/` | `cursor.mjs` | `cursor.mjs` | Cursor Canvas |
| **Grok** | `grok` | `skills/` | `grok.mjs` | `grok.mjs` | HTML |
| **Qwen Code** | `qwen` | — | `qwen.mjs` | `qwen.mjs` | HTML |
| **Kimi Code** | `kimi` | `.kimi-plugin/` | `kimi.mjs` | `kimi.mjs` | HTML |

**Sources:** [scripts/harness-analysis/render-report.mjs:48-50](), [docs/specs/2026-08-02-grok-host-adapter.md:9-18](), [.qoder-plugin/plugin.json:1-32](), [.cursor-plugin/plugin.json:1-30](), [.kimi-plugin/plugin.json:1-25]()

## 3. Implementation Details

### 3.1 Plugin Shells & Discovery
Each host utilizes a specific directory for metadata discovery. These shells are included in the `@qoder-ai/better-harness` npm package [package-lock.json:8-17]().

*   **Claude Code:** Uses `.claude-plugin/plugin.json` for skill discovery and `.claude-plugin/marketplace.json` for marketplace installation [.claude-plugin/plugin.json:1-20](), [.claude-plugin/marketplace.json:1-20]().
*   **Codex:** Points to the canonical `./skills/` root via `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:21-25]().
*   **Qoder:** Uses `.qoder-plugin/plugin.json` as the primary host shell [.qoder-plugin/plugin.json:1-32]().
*   **Grok:** Discovers skills in `~/.grok/skills/` or `.grok/skills/` [docs/specs/2026-08-02-grok-host-adapter.md:26]().
*   **Kimi:** Uses `.kimi-plugin/plugin.json` to define the skill interface [.kimi-plugin/plugin.json:1-9]().

### 3.2 Asset & Evidence Adapters
The harness categorizes data into two primary lanes:

1.  **Configured Assets:** Inventory of rules, custom instructions, and plugin settings.
    *   **Grok Adapter:** Scans `config.toml` for `[mcp_servers]` and `[plugins]` [scripts/agent-customize/providers/grok.mjs:43-82](). It also collects skills and hooks from `$GROK_HOME` [scripts/agent-customize/providers/grok.mjs:31-33]().
2.  **Session Evidence:** Analysis of recent interactions and task episodes.
    *   **Grok Adapter:** Parses `updates.jsonl` for authoritative conversation logs and `summary.json` for workspace qualification [docs/specs/2026-08-02-grok-host-adapter.md:30-44]().
    *   **Cursor Adapter:** Extracts transcripts and audit coverage [scripts/session-analysis/platforms/cursor.mjs]().

**Diagram: Adapter Code Structure**
```mermaid
classDiagram
    class "HostCapabilities" {
        <<Registry>>
        +REPORT_RENDERING
        +SESSION_DISCOVERY
    }
    class "GrokProvider" {
        <<file: scripts/agent-customize/providers/grok.mjs>>
        +parseGrokMcpServersFromToml()
        +parseGrokPluginsSectionFromToml()
    }
    class "GrokSessionAdapter" {
        <<file: scripts/session-analysis/platforms/grok.mjs>>
        +parseUpdatesJsonl()
    }
    class "ReportRenderer" {
        <<file: scripts/harness-analysis/render-report.mjs>>
        +RENDER_REPORT_PLATFORMS
        +resolveReportOutputLocation()
    }

    ReportRenderer --> HostCapabilities : "queries"
    GrokProvider ..> HostCapabilities : "claims"
    GrokSessionAdapter ..> HostCapabilities : "claims"
```
**Sources:** [scripts/harness-analysis/render-report.mjs:8-10](), [scripts/agent-customize/providers/grok.mjs:43-47](), [scripts/agent-customize/providers/grok.mjs:112-118]()

## 4. Output Modes & Rendering

The adapter matrix dictates the default rendering mode for findings. `render-report.mjs` routes data based on the selected `--mode` and `--platform` [scripts/harness-analysis/render-report.mjs:59-78]().

*   **qoder-canvas:** Targeted at the Qoder Canvas, involving `findings.json` and `canvas.json` [scripts/harness-analysis/render-report.mjs:28-32]().
*   **cursor-canvas:** Specific to the Cursor Canvas interface [scripts/harness-analysis/render-report.mjs:34-38]().
*   **html:** A portable format for Claude, Codex, Grok, and others. The default output root is typically `.<platform>/better-harness` [scripts/harness-analysis/render-report.mjs:108-112]().
*   **markdown:** A fallback mode for CLI-centric workflows [scripts/harness-analysis/render-report.mjs:17]().

**Sources:** [scripts/harness-analysis/render-report.mjs:108-112](), [docs/specs/2026-08-02-grok-host-adapter.md:32-33]()

---

# Page: Directory Structure ADR

# Directory Structure ADR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/adrs/README.md](docs/adrs/README.md)
- [docs/adrs/developer-experience-system.md](docs/adrs/developer-experience-system.md)
- [docs/adrs/directory-structure.md](docs/adrs/directory-structure.md)
- [docs/community.md](docs/community.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/specs/2026-07-31-developer-experience-system.md](docs/specs/2026-07-31-developer-experience-system.md)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



This Architecture Decision Record (ADR) defines the repository-wide directory ownership, contribution routing, and AI-optimized organizational rules for the `better-harness` codebase. It serves as the detailed reference for the principles established in the high-level architecture documentation [docs/ARCHITECTURE.md:3-9]().

## Status and Scope
This ADR is the canonical successor to `docs/specs/directory-structure.md` [docs/adrs/directory-structure.md:5-7](). It governs directory ownership and contribution routing but excludes knowledge-base registry schemas and host package generation internals [docs/adrs/directory-structure.md:18-21]().

### Directory Lifecycle States
To maintain clarity for both human contributors and AI agents, directories are classified by their lifecycle state:
*   **`[active]`**: Currently exists and is open for editing.
*   **`[generated]`**: Output of packaging or build processes; the generator is the source of truth.
*   **`[target]`**: Future owner; must not be created until specific architectural gates are met.
*   **`[candidate]`**: Docs-only evidence; does not affect runtime behavior.

[docs/adrs/directory-structure.md:26-32]()

---

## System Architecture Map

The following diagram bridges the natural language business capabilities to their specific code entities and directory locations.

### Capability to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["Session Analysis"]
        B2["Project Harness Analysis"]
        B3["Agent Customization"]
        B4["Lifecycle Hooks"]
        B5["Host Support & Profiles"]
    end

    subgraph "Code Entity Space"
        E1["scripts/session-analysis/"]
        E2["scripts/harness-analysis/"]
        E3["scripts/agent-customize/"]
        E4["hooks/git-scripts/"]
        E5["scripts/host-support/"]
        
        E1a["platforms/<host>.mjs"]
        E2a["canvas-preview/cli.mjs"]
        E2b["report-source/index.mjs"]
        E3a["collectAgentCustomizeInventory"]
        E4a["blast-radius/"]
        E5a["profiles/<host>.mjs"]
    end

    B1 --> E1
    B2 --> E2
    B3 --> E3
    B4 --> E4
    B5 --> E5

    E1 --> E1a
    E2 --> E2a
    E2 --> E2b
    E3 --> E3a
    E4 --> E4a
    E5 --> E5a
```
**Sources:** [docs/adrs/directory-structure.md:77-96](), [docs/adrs/directory-structure.md:113-116](), [docs/ARCHITECTURE.md:31-46](), [scripts/coding-agent-practices/inventory.mjs:17-26]()

---

## Directory Reference Table

| Path | Status | Purpose / Ownership Rule |
| :--- | :--- | :--- |
| `.claude-plugin/` | `[active]` | Thin Claude Code shell; native install/discovery metadata only [docs/adrs/directory-structure.md:38-39](). |
| `.qoder-plugin/` | `[active]` | Hand-maintained Qoder shell; thin discovery metadata [docs/adrs/directory-structure.md:41-42](). |
| `skills/` | `[active]` | Canonical shared workflows and `SKILL.md` contracts [docs/adrs/directory-structure.md:60-62](). |
| `scripts/` | `[active]` | Executable automation split by business capability [docs/adrs/directory-structure.md:77](). |
| `models/` | `[active]` | Maturity models and embedded detector contracts [docs/adrs/directory-structure.md:64-66](). |
| `templates/` | `[active]` | Runtime-selected contracts for reporting and style [docs/adrs/directory-structure.md:143-149](). |
| `references/` | `[active]` | Human guidance without fixtures or executable code [docs/adrs/directory-structure.md:130-137](). |
| `agent-roles/` | `[target]` | Create only for role-only prompts reused by 2+ consumers [docs/adrs/directory-structure.md:68-70](). |
| `schemas/` | `[target]` | Versioned public runtime contracts shared by 2+ surfaces [docs/adrs/directory-structure.md:110-111](). |

---

## Implementation Details & Data Flow

### Executable Automation (`scripts/`)
Automation is organized by **Business Capability**, never under generic umbrellas like `scripts/core/` [docs/ARCHITECTURE.md:17](). Each capability should be atomic, testable, and distributable [docs/ARCHITECTURE.md:10]().

*   **Entrypoints**: Use `cli.mjs` for command execution and `index.mjs` only when other modules need a public import surface [docs/ARCHITECTURE.md:11]().
*   **Harness Analysis**: Managed in `scripts/harness-analysis/`. It includes sub-capabilities for `canvas-preview` (local serving) and `report-source` (integrity chain) [docs/adrs/directory-structure.md:86-92]().
*   **Host Support**: `scripts/host-support/` centralizes host identities, support slices, and profile predicates [docs/adrs/directory-structure.md:80-81]().
*   **Packaging**: `scripts/packaging/` handles source-local assembly of host artifacts, such as `build-host-plugin.mjs` [docs/adrs/directory-structure.md:106-107]().

### Host Adapter Flow
Host shells (Claude, Qoder, Codex, Cursor) are intentionally kept "thin." They wrap canonical behavior but do not own product logic or judgment [docs/ARCHITECTURE.md:16]().

```mermaid
sequenceDiagram
    participant H as Host (e.g., Claude Code)
    participant S as Host Shell (.claude-plugin/)
    participant P as Host Profile (scripts/host-support/profiles/)
    participant C as Capability Script (scripts/session-analysis/)
    participant R as Report Template (templates/reporting/)

    H->>S: Trigger Command
    S->>P: Resolve Host Identity & Surface
    P->>C: Dispatch to Platform Adapter (platforms/claude.mjs)
    C->>C: Collect Session Evidence
    C->>R: Apply Report Structure
    R-->>H: Render parser-safe JSON/Markdown
```
**Sources:** [docs/ARCHITECTURE.md:24-29](), [docs/adrs/directory-structure.md:80-81](), [docs/adapters/README.md:47-58](), [scripts/coding-agent-practices/inventory.mjs:18-26]()

---

## AI Routing Conventions

To ensure AI agents (like Claude Code or Qoder) contribute to the correct locations, the following routing rules are enforced:

1.  **Workflows**: Shared user workflows live in root `skills/`. Use `.agents/skills/` only for host-local mirrors or wrappers [docs/adrs/directory-structure.md:55-57]().
2.  **Prose vs. Logic**: Put prose guidance in `references/`, examples in `case-studies/`, and runtime behavior in `skills/`, `scripts/`, or `hooks/` [docs/ARCHITECTURE.md:16-18]().
3.  **Reference Placement**:
    *   Session evidence -> `references/session-evidence/`
    *   Static project evidence -> `references/project-harness/`
    *   Agent asset guidance -> `references/agent-customize/`
    *   Repeated-work discovery -> `references/loop-engineering/`
    [docs/adrs/directory-structure.md:130-135]()

4.  **CLI Contracts**: Design entrypoints as human-first defaults but provide machine-first contracts (JSON) for automation. Standard `stdout` must remain parser-safe in machine modes [docs/adrs/developer-experience-system.md:125]().

**Sources:**
- [docs/ARCHITECTURE.md:1-99]()
- [docs/adrs/directory-structure.md:1-152]()
- [docs/adapters/README.md:1-68]()
- [scripts/npm-package/verify-pack.mjs:130-185]()

---

# Page: The /better-harness Skill & Workflow

# The /better-harness Skill & Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The `/better-harness` skill is the primary entry point for the Better Harness toolchain. It orchestrates a multi-agent pipeline designed to analyze a software project's "harness"—the infrastructure, processes, and evidence that support AI-assisted engineering. The workflow transforms raw project data and session history into a structured evaluation of the **Agent Work Loop** [README.md:122-133]().

## Pipeline Overview

The execution follows a strict five-step sequence defined in the canonical `SKILL.md` [skills/better-harness/SKILL.md:11-164](). This ensures that the final report is grounded in verifiable evidence rather than model hallucination.

### 1. Scope Resolution
The workflow identifies the boundaries of the analysis, including the host environment (e.g., Claude Code, Qoder, Cursor), project root, and user-provided flags for depth (Quick vs. Normal) [skills/better-harness/SKILL.md:18-32]().
*   For details, see [Evidence Bundle Collection](#3.1).

### 2. Evidence Bundle Collection
The `harness evidence-bundle` command freezes the state of the project [scripts/harness-analysis/evidence-bundle/cli.mjs:17-20](). It collects three distinct lanes of data: **Session Evidence**, **Project Harness**, and **Agent Customize** [skills/better-harness/SKILL.md:51-53]().
*   For details, see [Evidence Bundle Collection](#3.1).

### 3. Three-Agent Evidence Passes
The bundle is processed by three independent specialist agents in parallel [skills/better-harness/SKILL.md:69-73](). Isolation prevents cross-contamination and ensures each domain is evaluated against its specific references.
*   **Agent 1 (Session):** Evaluates task episodes and facts [skills/better-harness/SKILL.md:75-89]().
*   **Agent 2 (Harness):** Evaluates infrastructure and delivery evidence [skills/better-harness/SKILL.md:90-95]().
*   **Agent 3 (Customize):** Audits agent assets, linting, and integrity [skills/better-harness/SKILL.md:97-104]().
*   For details, see [Three-Agent Evidence Passes](#3.2).

### 4. Lead Reconciliation
A Lead Agent reconciles specialist candidates [skills/better-harness/SKILL.md:121-128](). It assigns severity, derives scores for the five dimensions (Task Understanding, Controlled Execution, Change Validation, Reliable Delivery, Learning Capture), and selects a support track [scripts/harness-analysis/task-loop-report.mjs:101-142]().
*   For details, see [Lead Reconciliation, Findings & Scoring](#3.3).

### 5. Report Rendering
The reconciled findings are passed to the renderer to generate artifacts like the Qoder Canvas, portable HTML, or Markdown reports [scripts/harness-analysis/report-run.mjs:142-156]().
*   For details, see [Report Rendering & Output Modes](#3.4).

## Workflow Architecture

The following diagrams map the logical workflow stages to the specific code entities and scripts that execute them.

### Pipeline Execution Map
```mermaid
graph TD
    User["User Command: /better-harness"] --> CLI["scripts/better-harness.mjs"]
    
    subgraph "Phase 1: Collection"
        CLI --> EB["scripts/harness-analysis/evidence-bundle/index.mjs"]
        EB --> S1["Session Facts Discovery"]
        EB --> S2["Harness Discovery"]
        EB --> S3["Asset Inventory"]
    end

    subgraph "Phase 2: Analysis (Parallel)"
        S1 --> A1["Agent 1: Session Evidence Specialist"]
        S2 --> A2["Agent 2: Project Harness Specialist"]
        S3 --> A3["Agent 3: Agent Customize Specialist"]
    end

    subgraph "Phase 3: Synthesis"
        A1 & A2 & A3 --> Lead["Lead Reconciliation"]
        Lead --> Findings["findings.json"]
    end

    subgraph "Phase 4: Output"
        Findings --> Render["scripts/harness-analysis/render.mjs"]
        Render --> HTML["report.html"]
        Render --> Canvas["canvas.json"]
        Render --> MD["report.md"]
    end
```
**Sources:**
- Pipeline orchestration: [skills/better-harness/SKILL.md:11-164]()
- CLI entrypoint: [scripts/harness-analysis/report-run.mjs:24-40]()
- Evidence Bundle Logic: [scripts/harness-analysis/evidence-bundle/cli.mjs:17-41]()

### Data Flow & Entity Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Does the agent know the goal?'"]
        P2["'Is work repeatable?'"]
    end

    subgraph "Code Entity Space"
        P1 --- DIM1["task-understanding dimension"]
        P2 --- DIM2["controlled-execution dimension"]
        
        DIM1 --- SCRIPT1["task-loop-report.mjs"]
        DIM2 --- SCRIPT1
        
        SCRIPT1 --- OBJ1["AGENT_WORK_LOOP_DIMENSIONS"]
    end
```
**Sources:**
- Dimension definitions: [scripts/harness-analysis/task-loop-report.mjs:12-21]()
- Mapping logic: [scripts/harness-analysis/task-loop-report.mjs:101-106]()

---

## Stage Details

### Evidence Bundle Collection
The evidence bundle is the "source of truth" for the entire run. It uses the `harness evidence-bundle` CLI to aggregate facts into a single JSON envelope [scripts/harness-analysis/evidence-bundle/cli.mjs:19-20](). This prevents agents from performing expensive file-system crawls during analysis.
*   **Key Script:** `scripts/harness-analysis/evidence-bundle/index.mjs`
*   **Output:** `bundle.json` containing `sessionEvidence`, `projectHarness`, and `agentCustomize` lanes [skills/better-harness/SKILL.md:51-53]().
*   **See also:** [Evidence Bundle Collection](#3.1)

### Three-Agent Evidence Passes
To maintain high precision, the system uses a "Specialist-Lead" architecture. Each specialist agent is constrained by a specific reference set in `references/` [skills/better-harness/SKILL.md:85-101]().
*   **Session Agent:** Uses `references/session-evidence/` to analyze episodes [skills/better-harness/SKILL.md:85]().
*   **Harness Agent:** Uses `references/project-harness/` to evaluate project infrastructure [skills/better-harness/SKILL.md:94]().
*   **Customize Agent:** Uses `references/agent-customize/` to audit `AGENTS.md` and Skills [skills/better-harness/SKILL.md:101]().
*   **See also:** [Three-Agent Evidence Passes](#3.2)

### Lead Reconciliation & Scoring
The Lead Agent acts as the quality gate. It reconciles conflicting evidence and maps findings to the **Agent Work Loop** dimensions [scripts/harness-analysis/task-loop-report.mjs:12-21](). It derives the final dimension scores and identifies the Support Track (Bootstrap, Operationalize, or Optimize) [scripts/harness-analysis/task-loop-report.mjs:107-142]().
*   **Key Logic:** `scripts/harness-analysis/task-loop-report.mjs`
*   **See also:** [Lead Reconciliation, Findings & Scoring](#3.3)

### Report Rendering
Rendering separates the data (findings) from the presentation. The system supports multiple output modes including Qoder/Cursor Canvas and portable HTML [docs/docs/hosts/adapter-matrix.md:65-74]().
*   **Key Script:** `scripts/harness-analysis/report-run.mjs`
*   **Artifacts:** `findings.json`, `report.html`, `report.md` [README.md:216-218]().
*   **See also:** [Report Rendering & Output Modes](#3.4)

## Skill Discovery & Metadata
The skill is defined as a canonical workflow that can be mirrored into host-specific directories.

| Entity | Path | Role |
| :--- | :--- | :--- |
| **Canonical Skill** | `skills/better-harness/SKILL.md` | The platform-agnostic execution contract [skills/better-harness/SKILL.md:1-4](). |
| **Evidence Collection** | `scripts/harness-analysis/evidence-bundle/` | Aggregates project and session data [scripts/harness-analysis/evidence-bundle/cli.mjs:1-41](). |
| **Reconciliation Logic** | `scripts/harness-analysis/task-loop-report.mjs` | Scores the Agent Work Loop dimensions [scripts/harness-analysis/task-loop-report.mjs:1-35](). |

**Sources:**
- Skill Definition: [skills/better-harness/SKILL.md:1-4]()
- CLI Arguments: [scripts/harness-analysis/evidence-bundle/cli.mjs:17-41]()

---

# Page: Evidence Bundle Collection

# Evidence Bundle Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-08-01-34-session-population-topology-binding.md](docs/specs/2026-08-01-34-session-population-topology-binding.md)
- [scripts/agent-customize/providers/index.mjs](scripts/agent-customize/providers/index.mjs)
- [scripts/agent-lint/cli.mjs](scripts/agent-lint/cli.mjs)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/agent-customize.mjs](scripts/harness-analysis/evidence-bundle/agent-customize.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/evidence-bundle/contract.mjs](scripts/harness-analysis/evidence-bundle/contract.mjs)
- [scripts/harness-analysis/evidence-bundle/index.mjs](scripts/harness-analysis/evidence-bundle/index.mjs)
- [scripts/harness-analysis/evidence-bundle/session-evidence.mjs](scripts/harness-analysis/evidence-bundle/session-evidence.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)

</details>



The Evidence Bundle Collection is the foundational data-gathering phase of the `better-harness` workflow. It is responsible for freezing the execution context across three independent specialist domains: **Session Evidence**, **Project Harness**, and **Agent Customize**. This process ensures that the subsequent analysis agents operate on a deterministic, versioned snapshot of the environment, session history, and repository state.

## Overview and Execution Pipeline

The collection is orchestrated by the `harness evidence-bundle` command, implemented in `scripts/harness-analysis/evidence-bundle/cli.mjs` [scripts/harness-analysis/evidence-bundle/cli.mjs:17-41](). It acts as a projector for the three canonical lanes, producing a versioned JSON envelope containing the frozen target, provider metadata, and lane-specific status.

### The Three Evidence Lanes
The bundle is partitioned into three specialist lanes to maintain isolation and domain-specific authority:

1.  **Session Evidence (`sessionEvidence`):** Captures the interaction history, task episodes, and request evolution from the host adapter (e.g., Claude, Codex, Qoder) [scripts/harness-analysis/evidence-bundle/contract.mjs:13]().
2.  **Project Harness (`projectHarness`):** Inventories repository capabilities, including Git status, documentation, test mapping, and observability configurations [scripts/harness-analysis/evidence-bundle/contract.mjs:14]().
3.  **Agent Customize (`agentCustomize`):** Collects configured agent assets such as custom instructions, skills, MCP configurations, and memory metadata [scripts/harness-analysis/evidence-bundle/contract.mjs:15]().

### Data Flow Diagram: Natural Language to Code Entity
This diagram illustrates how a user's intent to "collect evidence" triggers specific code entities within the `better-harness` architecture.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run harness evidence-bundle'"]
    end

    subgraph "Code Entity Space (scripts/harness-analysis/)"
        CLI["scripts/harness-analysis/evidence-bundle/cli.mjs"]
        Collector["collectEvidenceBundle (index.mjs)"]
        Context["freezeEvidenceBundleContext (contract.mjs)"]
        Envelope["EVIDENCE_BUNDLE_KIND (JSON)"]
    end

    subgraph "Specialist Lane Logic"
        SessionLane["collectSessionEvidence (session-evidence.mjs)"]
        HarnessLane["scanTaskLoopRepositoryEvidence (task-loop-repository-evidence.mjs)"]
        AgentLane["collectAgentCustomize (agent-customize.mjs)"]
    end

    UserIntent --> CLI
    CLI --> Collector
    Collector --> Context
    Context --> SessionLane
    Context --> HarnessLane
    Context --> AgentLane
    SessionLane & HarnessLane & AgentLane --> Envelope
```
**Sources:** [scripts/harness-analysis/evidence-bundle/cli.mjs:73](), [scripts/harness-analysis/evidence-bundle/contract.mjs:10-16](), [scripts/harness-analysis/evidence-bundle/session-evidence.mjs:63](), [scripts/harness-analysis/evidence-bundle/agent-customize.mjs:7]()

---

## Collection Modes and Scopes

The bundle collection supports different depth modes and authorization scopes to balance speed with depth of insight.

### Depth Modes
The `depth` flag determines the temporal window and evidence limits for the run [scripts/harness-analysis/evidence-bundle/contract.mjs:53-64]():
*   **Quick Mode:** Defaults to a 7-day window and a limit of 3 evidence items per specialist [scripts/harness-analysis/evidence-bundle/contract.mjs:60-109]().
*   **Normal Mode:** Defaults to a 30-day window and a limit of 5 evidence items [scripts/harness-analysis/evidence-bundle/contract.mjs:60-109]().

### Authorization Scopes
The collector respects provider-labeled boundaries to prevent silent scope widening:
*   **Project Scope:** Local repository files and `.agents/` configuration.
*   **User-Home Scope:** Controlled by `--include-user-home`, this includes global agent configurations and shared skills [scripts/harness-analysis/evidence-bundle/cli.mjs:30]().
*   **Memory Scope:** Controlled by `--include-memories`, this collects authorized Memory title metadata (e.g., Qoder Memory), which is then analyzed for collisions or similarities [scripts/harness-analysis/evidence-bundle/cli.mjs:31](), [scripts/coding-agent-practices/asset-integrity.mjs:79-81]().

### Implementation Detail: The Lead Analyzer Envelope
The resulting bundle is wrapped in a "Lead Analyzer Envelope" (schema version 2) [scripts/harness-analysis/evidence-bundle/contract.mjs:11](). This envelope enforces privacy boundaries by ensuring that raw session prompts or sensitive memory-body data remain outside the specialist lanes while still providing summary facts for analysis.

| Feature | Implementation |
| :--- | :--- |
| **Privacy Safety** | Utilizes `sanitizePrivateReviewText` to strip sensitive data [scripts/harness-analysis/task-loop-source.mjs:41]() |
| **Platform Adapters** | Dynamically selects analyzers based on `--platform` (Claude, Kimi, Grok, etc.) [scripts/harness-analysis/evidence-bundle/cli.mjs:24]() |
| **Lane Failure** | Marks lanes as `unavailable` if specialists fail or are unsupported by the host [scripts/harness-analysis/evidence-bundle/contract.mjs:124-132]() |

**Sources:** [scripts/harness-analysis/evidence-bundle/contract.mjs:10-64](), [scripts/harness-analysis/evidence-bundle/cli.mjs:24-31](), [scripts/harness-analysis/task-loop-source.mjs:41]()

---

## Domain Specialist Details

### Project Harness Collection
This lane focuses on "Software Fluency" and repository readiness. It inventories practice coverage across nine surfaces, including Rules, Hooks, Skills, and Custom Agents [scripts/harness-analysis/task-loop-report.mjs:42](). It verifies required software fluency capabilities such as `context-map`, `environment-readiness`, and `quality-gates` [scripts/harness-analysis/task-loop-source.mjs:77-83]().

### Session Evidence Collection
This lane adapts to platform hosts to extract **Task Episodes**. It performs a "Session Population Freeze" to ensure that discovery and hydration agree on the eligible session count [docs/specs/2026-08-01-34-session-population-topology-binding.md:11-12]().
*   **Binding:** The collector requires the Session facts lane to report exactly the frozen eligible count, preventing mismatches caused by conflicting workspace CWDs [docs/specs/2026-08-01-34-session-population-topology-binding.md:12-22]().
*   **Discovery:** Uses `collectSessionPopulation` to qualify sessions under the same workspace-match policy as the facts lane [scripts/harness-analysis/evidence-bundle/session-evidence.mjs:27-61]().

### Agent Customize Collection
This lane utilizes `collectAssetBaseline` to inventory agent assets [scripts/harness-analysis/evidence-bundle/agent-customize.mjs:12](). It generates an `agent-asset-baseline` containing:
*   **Owner Routes:** Mapping assets to their source files (Rules, Skills, MCPs, etc.) [scripts/coding-agent-practices/asset-baseline.mjs:96-117]().
*   **Asset Integrity:** Detecting memory title collisions and near-duplicate plugin names [scripts/coding-agent-practices/asset-integrity.mjs:79-160]().

### Logic Flow: Evidence Specialist Resolution
This diagram shows how the `evidence-bundle` specialists resolve source evidence into the frozen bundle.

```mermaid
flowchart TD
    subgraph "Input Layer"
        Context["freezeEvidenceBundleContext (contract.mjs)"]
        Options["CLI Options (--depth, --platform)"]
    end

    subgraph "Specialist Processing"
        SessionProc["collectSessionEvidence (session-evidence.mjs)"]
        HarnessProc["scanTaskLoopRepositoryEvidence (task-loop-repository-evidence.mjs)"]
        AgentProc["collectAgentCustomize (agent-customize.mjs)"]
    end

    subgraph "Data Normalization"
        Baseline["collectAssetBaseline (asset-baseline.mjs)"]
        Population["freezeSessionPopulation (session-evidence.mjs)"]
    end

    Context & Options --> SessionProc
    Context & Options --> HarnessProc
    Context & Options --> AgentProc

    AgentProc --> Baseline
    SessionProc --> Population
    
    Baseline & Population & HarnessProc --> FinalBundle["Evidence Bundle JSON"]
```
**Sources:** [scripts/harness-analysis/evidence-bundle/contract.mjs:43-118](), [scripts/harness-analysis/evidence-bundle/session-evidence.mjs:49-61](), [scripts/harness-analysis/evidence-bundle/agent-customize.mjs:7-22]()

---

## Validation and Integrity

Every evidence bundle undergoes a validation pass to ensure data consistency across lanes.

1.  **Population Binding:** `collectSessionEvidence` verifies that the eligible session count matches the frozen population to prevent `SESSION_POPULATION_BINDING_MISMATCH` [scripts/harness-analysis/evidence-bundle/session-evidence.mjs:94-98]().
2.  **Asset Integrity:** The `agent-customize` lane identifies "advisory" severity findings for naming collisions in Memory titles, helping maintain agent hygiene [scripts/coding-agent-practices/asset-integrity.mjs:96-104]().
3.  **Topology Binding:** The bundle context is bound to a specific `topology` and `analysisScope`. If the workspace does not match the frozen topology target, the collection fails [scripts/harness-analysis/evidence-bundle/contract.mjs:78-82]().

**Sources:** [scripts/harness-analysis/evidence-bundle/session-evidence.mjs:94-98](), [scripts/harness-analysis/evidence-bundle/contract.mjs:76-82](), [scripts/coding-agent-practices/asset-integrity.mjs:96-104]()

---

# Page: Three-Agent Evidence Passes

# Three-Agent Evidence Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/specs/2026-08-04-skill-evaluation-execution.md](docs/specs/2026-08-04-skill-evaluation-execution.md)
- [references/agent-customize/routing.md](references/agent-customize/routing.md)
- [references/agent-customize/skill-eval.md](references/agent-customize/skill-eval.md)
- [references/agent-customize/skill-review.md](references/agent-customize/skill-review.md)
- [scripts/agent-customize/providers/index.mjs](scripts/agent-customize/providers/index.mjs)
- [scripts/agent-lint/cli.mjs](scripts/agent-lint/cli.mjs)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/agent-customize.mjs](scripts/harness-analysis/evidence-bundle/agent-customize.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/evidence-bundle/contract.mjs](scripts/harness-analysis/evidence-bundle/contract.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)
- [skills/better-harness/references/agent-customize.md](skills/better-harness/references/agent-customize.md)

</details>



This page explains the core analysis phase of the Better Harness workflow: the three independent parallel evidence agents. To ensure objectivity and depth, the system decomposes the evaluation of a codebase and its AI interactions into three distinct "specialist" lanes: **Session Evidence (Agent 1)**, **Project Harness (Agent 2)**, and **Agent Customize (Agent 3)**.

## Overview of the Three-Agent Architecture

The three-agent pass occurs after the [Evidence Bundle Collection](3.1.-Evidence-Bundle-Collection) stage. Each agent operates under strict isolation rules to prevent cross-contamination of findings before the final [Lead Reconciliation](3.3.-Lead-Reconciliation,-Findings-&-Scoring) pass. The orchestration is managed by `task-loop-source.mjs`, which coordinates the collection of data across these specialized domains [scripts/harness-analysis/task-loop-source.mjs:90-97]().

### The Parallel Pipeline

The following diagram illustrates how the `better-harness` skill orchestrates these agents within the **Agent Work Loop**.

**Three-Agent Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Request)"
        U["/better-harness command"]
    end

    subgraph "Code Entity Space (scripts/harness-analysis/)"
        EB["Evidence Bundle<br/>(evidence-brief.json)"]
        A1["Agent 1: Session Evidence<br/>(scripts/session-analysis/)"]
        A2["Agent 2: Project Harness<br/>(scripts/core-change-watch/)"]
        A3["Agent 3: Agent Customize<br/>(scripts/agent-customize/)"]
        
        LR["Lead Reconciliation<br/>(Lead Agent Logic)"]
    end

    U --> EB
    EB --> A1
    EB --> A2
    EB --> A3

    A1 -- "Candidate Findings" --> LR
    A2 -- "Candidate Findings" --> LR
    A3 -- "Candidate Findings" --> LR

    LR -- "findings.json" --> R["Report Renderer"]
```
**Sources:** [scripts/harness-analysis/task-loop-source.mjs:47-60](), [scripts/harness-analysis/evidence-bundle/contract.mjs:12-16]()

---

## Agent 1: Session Evidence
**Focus:** The "Task Episode" and behavioral efficiency.

Agent 1 analyzes the interaction history between the user and the AI. It uses the `createAnalyzer` factory [scripts/session-analysis/analyzer.mjs]() to process normalized sessions from supported hosts like Claude, Qoder, and Cursor [scripts/harness-analysis/task-loop-source.mjs:98-100]().

### Key Responsibilities
*   **Episode Extraction:** Identifies discrete task boundaries within a session using `buildTaskEpisodes` [scripts/harness-analysis/task-loop-source.mjs:34-34]().
*   **Usage Summary:** Calculates token efficiency and tool-call density via `buildUsageSummary` [scripts/session-analysis/usage-summary.mjs:45-54]().
*   **Insight Generation:** Detects patterns of "rework" or "stalls" by analyzing `keySignals` and `usageEfficiency` [scripts/session-analysis/usage-summary.mjs:64-70]().

### Reference Files
*   `references/session-evidence/sessions-diagnostics.md`
*   `references/session-evidence/session-insights-report.md`

**Sources:** [scripts/harness-analysis/task-loop-source.mjs:7-7](), [scripts/session-analysis/usage-summary.mjs:56-63]()

---

## Agent 2: Project Harness
**Focus:** The "Software Fluency" of the repository's infrastructure.

Agent 2 evaluates the project's own defenses and automation. It specifically looks for the presence of required repository checks such as `setup-run-and-debug-route` and `core-diagnostic-coverage` [scripts/harness-analysis/task-loop-source.mjs:66-76]().

### Key Responsibilities
*   **Change Traceability:** Maps Commits to Specs to Tests using `scanTaskLoopRepositoryEvidence` [scripts/harness-analysis/task-loop-source.mjs:57-57]().
*   **Blast Radius Analysis:** Evaluates if the project uses the `blast-radius` logic to protect sensitive code via `scanPaths` [scripts/harness-analysis/task-loop-source.mjs:9-9]().
*   **Harness Integrity:** Checks for the five core Software Fluency capabilities: context-map, environment-readiness, fast-feedback, quality-gates, and safe-change [scripts/harness-analysis/task-loop-source.mjs:77-83]().

### Reference Files
*   `references/project-harness/core-change-watch.md`
*   `references/project-harness/design-md-contract.md`
*   `references/project-harness/git-hooks.md`

**Sources:** [scripts/harness-analysis/task-loop-source.mjs:65-83](), [scripts/harness-analysis/task-loop-report.mjs:94-100]()

---

## Agent 3: Agent Customize
**Focus:** AI Readiness and Configuration Assets.

Agent 3 inspects the configuration surfaces to determine how well the AI has been "onboarded". It utilizes `collectAssetBaseline` to aggregate findings across various agent surfaces [scripts/harness-analysis/evidence-bundle/agent-customize.mjs:7-12]().

### Key Responsibilities
*   **Asset Inventory:** Catalogs Rules, Skills, MCP, and Custom Agents using `collectProviderInventory` [scripts/harness-analysis/task-loop-source.mjs:16-18]().
*   **Integrity Review:** Detects collisions or similarities in Memory titles and Plugin names to identify governance needs [scripts/coding-agent-practices/asset-integrity.mjs:79-92]().
*   **Routing Logic:** Analyzes the switchboard for ownership routing (e.g., Rules vs. Skills vs. Hooks) [references/agent-customize/routing.md:7-28]().

### Reference Files
*   `references/agent-customize/agents-md-review.md`
*   `references/agent-customize/skill-discovery.md`
*   `references/agent-customize/custom-agents-review.md`

**Sources:** [scripts/coding-agent-practices/asset-baseline.mjs:96-117](), [scripts/coding-agent-practices/asset-integrity.mjs:17-21]()

---

## Candidate Output Contracts

Each agent produces "Candidate Findings" that follow a strict contract. The `task-loop-report.mjs` script defines the expected fields for these findings, including `severity`, `reason`, and `dimensionRefs` [scripts/harness-analysis/task-loop-report.mjs:73-76]().

### Isolation Rules
To maintain the integrity of the "Three-Agent Pass," the following rules are enforced:
*   **No Cross-Talk:** The `collectEvidenceBundle` function isolates the context for each lane (`sessionEvidence`, `projectHarness`, `agentCustomize`) [scripts/harness-analysis/evidence-bundle/contract.mjs:12-16]().
*   **Read-Only:** The `usage-summary` and `asset-integrity` commands are explicitly documented as read-only and never authorize mutation [scripts/session-analysis/usage-summary.mjs:12-13](), [references/agent-customize/routing.md:59-60]().
*   **Evidence-Bound:** Findings are mapped to specific evidence refs and targets derived from the workspace topology [scripts/harness-analysis/task-loop-source.mjs:60-60](), [scripts/harness-analysis/task-loop-report.mjs:70-71]().

**Agent Specialist Logic and File Interaction**
```mermaid
classDiagram
    class EvidenceBundle {
        +String workspace
        +String provider
        +Object window
        +Object topology
    }
    class Agent1_Session {
        +createAnalyzer(platform)
        +buildTaskEpisodes()
        +buildUsageSummary()
    }
    class Agent2_Harness {
        +scanTaskLoopRepositoryEvidence()
        +scanPaths()
        +projectPracticeCoverageRows()
    }
    class Agent3_Customize {
        +collectAssetBaseline()
        +reviewAssetIntegrity()
        +collectProviderInventory()
    }
    class LeadReconciler {
        +projectTaskLoopReportFacts()
        +scoreAgentWorkLoopDimension()
        +summarizeLearningCapture()
    }

    EvidenceBundle --> Agent1_Session : scripts/session-analysis/
    EvidenceBundle --> Agent2_Harness : scripts/core-change-watch/
    EvidenceBundle --> Agent3_Customize : scripts/agent-customize/
    
    Agent1_Session ..> LeadReconciler : "Candidate Findings"
    Agent2_Harness ..> LeadReconciler : "Candidate Findings"
    Agent3_Customize ..> LeadReconciler : "Candidate Findings"
```
**Sources:** [scripts/harness-analysis/evidence-bundle/contract.mjs:103-118](), [scripts/harness-analysis/task-loop-source.mjs:7-46](), [scripts/harness-analysis/report-run.mjs:17-18]()

---

## Support Track Selection

Once the three agents have completed their passes, the system selects a **Support Track** to frame the final recommendations. This selection is based on the *type* of evidence found, such as whether core capabilities like `fast-feedback` or `quality-gates` are present [scripts/harness-analysis/task-loop-report.mjs:90-100]().

| Track | Trigger Condition | Focus |
| :--- | :--- | :--- |
| **Bootstrap** | Missing core assets or initial project checkup findings. | Creating the smallest useful harness artifacts. |
| **Operationalize** | Assets exist but lack proven acceptance/recovery paths. | Connecting protection controls to task decisions. |
| **Optimize** | High-fluency environment with detectable learning capture candidates. | Capturing route corrections and workflow refinement. |

**Sources:** [scripts/harness-analysis/task-loop-report.mjs:108-142](), [scripts/harness-analysis/task-loop-source.mjs:29-29]()

---

# Page: Lead Reconciliation, Findings & Scoring

# Lead Reconciliation, Findings & Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-29-11-18-review-boundary-hardening.md](docs/specs/2026-07-29-11-18-review-boundary-hardening.md)
- [hooks/git-scripts/blast-radius/analysis.mjs](hooks/git-scripts/blast-radius/analysis.mjs)
- [hooks/git-scripts/blast-radius/git.mjs](hooks/git-scripts/blast-radius/git.mjs)
- [scripts/cloc/analyze.mjs](scripts/cloc/analyze.mjs)
- [scripts/cloc/count-file.mjs](scripts/cloc/count-file.mjs)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/repair-findings-json.mjs](scripts/harness-analysis/repair-findings-json.mjs)
- [scripts/harness-analysis/report-quality.mjs](scripts/harness-analysis/report-quality.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/harness-quickstart/cli.mjs](scripts/harness-quickstart/cli.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)

</details>



The Lead Reconciliation pass is the final analytical stage of the `/better-harness` workflow. It acts as a supervisor that merges candidate findings from three parallel specialist agents—**Session Evidence (Agent 1)**, **Project Harness (Agent 2)**, and **Agent Customize (Agent 3)**—into a unified, high-integrity report. This stage is responsible for resolving conflicts between agents, calculating dimension scores for the Agent Work Loop, and determining the appropriate support track for the repository.

## 1. Reconciliation Architecture

The lead agent operates on a "Trust, but Verify" principle. It consumes the `evidence-brief` produced during the collection phase and the independent outputs from the specialist agents. The primary goal is to synthesize these into a single `findings.json` artifact that powers all downstream renderers.

### Data Flow: Specialist to Lead
The following diagram illustrates how candidate findings from specialist agents are reconciled into the final state.

**Lead Agent Synthesis Flow**
```mermaid
graph TD
    subgraph Specialists ["Parallel Specialist Agents"]
        A1["Agent 1: Session Evidence"] -- "Candidate Findings" --> MERGE["Lead Reconciliation"]
        A2["Agent 2: Project Harness"] -- "Candidate Findings" --> MERGE
        A3["Agent 3: Agent Customize"] -- "Candidate Findings" --> MERGE
    end

    subgraph LeadProcess ["Lead Reconciliation Logic"]
        MERGE --> DEDUPE["Deduplication & Conflict Resolution"]
        DEDUPE --> SEVERITY["Severity & Evidence State Assignment"]
        SEVERITY --> SCORING["Dimension Scoring (AWL Model)"]
        SCORING --> TRACK["Support Track Selection"]
    end

    subgraph Output ["Final Artifacts"]
        TRACK --> FJSON["findings.json"]
        FJSON --> RENDER["Report Renderer"]
    end

    style MERGE stroke-dasharray: 5 5
```
**Sources:** [scripts/harness-analysis/task-loop-source.mjs:92-96](), [scripts/harness-analysis/task-loop-report.mjs:11-21]()

## 2. Findings & Evidence States

A "Finding" is the atomic unit of the evaluation. Every finding must be anchored to specific evidence and assigned one of four canonical **Evidence States**. The lead agent uses `scripts/harness-analysis/repair-findings-json.mjs` to normalize these states and ensure severity labels align with the system's `RISK_LABEL_MAP`.

### Canonical Evidence States
| State | Description |
| :--- | :--- |
| **Confirmed** | Explicit evidence exists (e.g., a file exists, a command succeeded, or a commit hash is present). |
| **Candidate** | Suggested by project context or patterns but lacks direct proof in the current evidence bundle. |
| **Missing** | The asset or practice is expected (per the maturity model) but explicitly absent. |
| **Unavailable** | The system or data source was not accessible during the analysis. |

### Severity and Practice Mapping
Findings are categorized by severity (`High`, `Medium`, `Low`) and mapped to specific AI Agent Practice surfaces such as `Rules`, `Hooks`, `Skills`, and `MCP` [scripts/harness-analysis/repair-findings-json.mjs:11-23](). The lead agent also performs asset integrity checks, such as identifying memory title collisions or similarity between custom instructions [scripts/coding-agent-practices/asset-integrity.mjs:92-106]().

**Sources:** [scripts/harness-analysis/repair-findings-json.mjs:10-35](), [scripts/coding-agent-practices/asset-integrity.mjs:92-106](), [scripts/harness-analysis/task-loop-source.mjs:148-159]()

## 3. Scoring & Dimension Mapping

The lead agent derives scores for the dimensions of the **Agent Work Loop (AWL)**. Scoring is implemented in `fluency-dimensions.mjs` and applied during the report generation phase.

### Dimension Scoring Logic
The lead agent evaluates dimensions such as:
1.  **Task Understanding:** Accuracy of task boundaries and spec-to-code mapping [scripts/harness-analysis/task-loop-report.mjs:108-112]().
2.  **Controlled Execution:** Safety of the environment and tool usage [scripts/harness-analysis/task-loop-report.mjs:118-122]().
3.  **Change Validation:** Reliability of proof before review [scripts/harness-analysis/task-loop-report.mjs:128-132]().
4.  **Reliable Delivery:** Proven acceptance and recovery paths [scripts/harness-analysis/task-loop-report.mjs:138-142]().

**Entity Mapping: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_SCORE["Dimension Score"]
        NL_FINDING["Finding"]
        NL_TRACK["Support Track"]
    end

    subgraph "Code Entities (scripts/)"
        CE_AWL["scripts/harness-analysis/fluency-dimensions.mjs"]
        CE_FIND["scripts/harness-analysis/repair-findings-json.mjs"]
        CE_REP["scripts/harness-analysis/task-loop-report.mjs"]
    end

    NL_SCORE -- "calculated by" --> CE_AWL
    NL_FINDING -- "normalized by" --> CE_FIND
    NL_TRACK -- "assigned in" --> CE_REP
```
**Sources:** [scripts/harness-analysis/fluency-dimensions.mjs:12-21](), [scripts/harness-analysis/task-loop-report.mjs:101-142]()

## 4. Support Track Selection

Based on the reconciled findings and dimension scores, the lead agent assigns a strategy profile. This determines the high-level recommendations provided in the `Action Pathways` section of the report.

| Track | Trigger Condition | Primary Recommendation |
| :--- | :--- | :--- |
| **Bootstrap** | Missing core harness assets or low environment readiness. | Make the task route and change boundary explicit [scripts/harness-analysis/task-loop-report.mjs:111-112](). |
| **Operationalize** | Assets exist but lack traceability; manual environment rescue required. | Connect protection controls to task decisions [scripts/harness-analysis/task-loop-report.mjs:141-142](). |
| **Optimize** | High-maturity harness; reliable proof exists before review. | Focus on loop discovery and efficiency gains. |

**Sources:** [scripts/harness-analysis/task-loop-report.mjs:107-145](), [scripts/harness-analysis/report-run.mjs:162-178]()

## 5. Quality Gates & Validation

Before the findings are finalized, the lead agent runs quality checks defined in `report-quality.mjs`. These gates ensure the report is not only technically accurate but also structurally complete.

### Validation Requirements
- **Section Completeness:** Reports must contain mandatory sections like `Executive Verdict`, `Risk Findings`, and `Readiness Scorecard` [scripts/harness-analysis/report-quality.mjs:9-17]().
- **Evidence Anchoring:** The `evidenceBoundary` must clearly define the sessions and files inspected [scripts/harness-analysis/report-quality.mjs:69-71]().
- **AI Fix Prompts:** Findings should include actionable `aiFixPrompt` entries to allow for automated remediation [scripts/harness-analysis/repair-findings-json.mjs:118-121]().
- **Practice Coverage:** The lead agent validates that inspected surfaces (e.g., `Rules`, `Skills`) are correctly scoped to `Project`, `Inherited`, or `Global` levels [scripts/harness-analysis/task-loop-source.mjs:123-131]().

**Sources:** [scripts/harness-analysis/report-quality.mjs:9-17](), [scripts/harness-analysis/repair-findings-json.mjs:113-121](), [scripts/harness-analysis/task-loop-source.mjs:123-136]()

---

# Page: Report Rendering & Output Modes

# Report Rendering & Output Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-codex-report-actions.md](docs/specs/2026-07-28-codex-report-actions.md)
- [docs/specs/2026-07-30-html-finding-fix-callback.md](docs/specs/2026-07-30-html-finding-fix-callback.md)
- [docs/specs/2026-07-30-routing-workbuddy-host.md](docs/specs/2026-07-30-routing-workbuddy-host.md)
- [docs/specs/2026-08-01-html-usage-activity-date-alignment.md](docs/specs/2026-08-01-html-usage-activity-date-alignment.md)
- [docs/specs/2026-08-02-grok-host-adapter.md](docs/specs/2026-08-02-grok-host-adapter.md)
- [docs/specs/2026-08-04-async-report-validation-reads.md](docs/specs/2026-08-04-async-report-validation-reads.md)
- [docs/specs/2026-08-11-codex-long-session-tool-traces.md](docs/specs/2026-08-11-codex-long-session-tool-traces.md)
- [docs/specs/2026-08-11-long-session-tool-call-traces.md](docs/specs/2026-08-11-long-session-tool-call-traces.md)
- [scripts/agent-customize/providers/grok.mjs](scripts/agent-customize/providers/grok.mjs)
- [scripts/harness-analysis/render-report.mjs](scripts/harness-analysis/render-report.mjs)
- [scripts/harness-analysis/renderers/html-interactions.mjs](scripts/harness-analysis/renderers/html-interactions.mjs)
- [scripts/harness-analysis/renderers/html.mjs](scripts/harness-analysis/renderers/html.mjs)
- [scripts/harness-analysis/validate-canvas.mjs](scripts/harness-analysis/validate-canvas.mjs)
- [scripts/session-analysis/fs.mjs](scripts/session-analysis/fs.mjs)
- [scripts/session-analysis/platforms/cursor.mjs](scripts/session-analysis/platforms/cursor.mjs)
- [scripts/session-analysis/platforms/grok.mjs](scripts/session-analysis/platforms/grok.mjs)
- [scripts/session-analysis/session-efficiency.mjs](scripts/session-analysis/session-efficiency.mjs)
- [templates/canvas/better-harness-insights.canvas.tsx](templates/canvas/better-harness-insights.canvas.tsx)
- [templates/reporting/html-visual.md](templates/reporting/html-visual.md)
- [templates/reporting/routing.md](templates/reporting/routing.md)

</details>



The **Report Rendering** stage is the final phase of the Better Harness pipeline. It transforms reconciled findings and evidence into human-readable and machine-parsable formats. This process is governed by the `render` CLI command, which manages output routing, style application, and the creation of a standardized artifact set.

## Overview & The Artifact Contract

Every successful execution of the harness produces a consistent set of core artifacts. This "Artifact Contract" ensures that whether a report is viewed in a terminal, a browser, or a specialized IDE canvas, the underlying data remains synchronized.

| Artifact | Format | Purpose |
| :--- | :--- | :--- |
| `findings.json` | JSON | Machine-readable source of truth containing scores, severity, and evidence links. |
| `report.md` | Markdown | Portable summary optimized for AI consumption and quick review. |
| `report.html` | HTML | Rich, self-contained visual dashboard with interactive elements and score visualizations. |

### Implementation Flow
The rendering pipeline is orchestrated by `render-report.mjs` [scripts/harness-analysis/render-report.mjs:59-78](). It accepts reviewed findings and dispatches them to specific renderer modules. The process uses a staged publication model: artifacts are first written to a temporary directory, validated, and then moved to the final destination [docs/specs/2026-08-04-async-report-validation-reads.md:64-66]().

Sources: [scripts/harness-analysis/render-report.mjs:59-78](), [docs/specs/2026-08-04-async-report-validation-reads.md:64-66](), [templates/reporting/html-visual.md:3-5]()

## Output Routes & Host Defaults

The system uses a "Switchboard" pattern to determine the output mode. This selection is influenced by the host environment and user-supplied flags.

### Supported Routes
1.  **Portable HTML:** Generates a self-contained `report.html` alongside `report.md`. This is the primary visual for hosts like Claude Code, Codex, and Grok [templates/reporting/routing.md:32]().
2.  **Qoder Canvas:** Produces `report.canvas.tsx` and `canvas.json` for interactive IDE rendering in Qoder [templates/reporting/routing.md:30]().
3.  **Cursor Canvas:** Produces specialized React-based artifacts for Cursor [templates/reporting/routing.md:31]().
4.  **Markdown-Only:** Produces only the text-based report and JSON findings [templates/reporting/routing.md:33]().

### Host Selection Logic
The `HOST_CAPABILITIES` registry determines which platforms support specific rendering modes [scripts/harness-analysis/render-report.mjs:8-10]().

| Host | Default Route | Artifact Location |
| :--- | :--- | :--- |
| **Claude Code** | HTML | `.claude/better-harness/` |
| **Grok** | HTML | `.grok/better-harness/` |
| **Qoder** | Qoder Canvas | `.qoder/better-harness/` |
| **Cursor** | Cursor Canvas | `.cursor/better-harness/` |

Sources: [templates/reporting/routing.md:28-34](), [scripts/harness-analysis/render-report.mjs:108-112](), [docs/specs/2026-08-02-grok-host-adapter.md:32-33]()

## Portable HTML Architecture

The HTML renderer (`renderers/html.mjs`) creates a zero-dependency, self-contained file. It embeds all CSS, SVG, and JavaScript inline to ensure it opens directly from disk without network access [templates/reporting/html-visual.md:37-42]().

### Interactive Features
*   **AI Fix Handoff:** Findings with an `aiFixPrompt` include a "Copy AI Fix" button. When opened via a `file:` protocol, the report derives the workspace path and appends a `<better-harness-fix-output>` callback for the host agent to process the fix [scripts/harness-analysis/renderers/html-interactions.mjs:128-135]().
*   **Activity Heatmap:** A responsive 53-week matrix visualizing agent activity, anchored to UTC dates [docs/specs/2026-08-01-html-usage-activity-date-alignment.md:23-27]().
*   **Tool Traces:** Interactive bubble charts for long-session analysis, scaling circles by observed latency [templates/reporting/html-visual.md:79-82]().

Sources: [scripts/harness-analysis/renderers/html.mjs:76-83](), [scripts/harness-analysis/renderers/html-interactions.mjs:86-116](), [templates/reporting/html-visual.md:37-42]()

## Data Flow & Validation

The rendering process includes an asynchronous validation gate to ensure artifact integrity before publication.

**Rendering Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Templates)"
        RT["routing.md"]
        ST["report-structure.md"]
        STY["style/templates"]
    end

    subgraph "Code Entity Space (Scripts)"
        RR["render-report.mjs"]
        RH["renderers/html.mjs"]
        RQ["renderers/qoder-canvas.mjs"]
        VC["validate-canvas.mjs"]
    end

    F["findings.json"] --> RR
    RT --> RR
    ST --> RR
    STY --> RR
    RR --> RH
    RR --> RQ
    RH --> SH["Staged HTML"]
    RQ --> SQ["Staged Canvas"]
    SH --> VC
    SQ --> VC
    VC -- "Pass" --> PUB["publishStagedRun()"]
```

### Async Validation
To keep the CLI responsive, the renderer uses `Promise.all` to perform concurrent, non-blocking reads of the generated Markdown, JSON, and HTML artifacts during the validation phase [docs/specs/2026-08-04-async-report-validation-reads.md:21-23]().

Sources: [scripts/harness-analysis/render-report.mjs:9-17](), [docs/specs/2026-08-04-async-report-validation-reads.md:21-23](), [scripts/harness-analysis/validate-canvas.mjs:34-47]()

## Report Structure & Visual Styles

The report is structured into five dimensions of the **Agent Work Loop** [scripts/harness-analysis/fluency-dimensions.mjs:18-21]().

1.  **Executive Summary:** Dimension scores and Support Track.
2.  **Key Findings:** Prioritized risks and observed evidence.
3.  **Fluency Assessment:** Technical debt and AI-readiness levels.
4.  **Activity Trace:** Session usage and tool-call efficiency.
5.  **Action Plan:** Recommended fixes and harness improvements.

**Host Adapter Rendering Diagram**
```mermaid
graph LR
    subgraph "Host Adapters"
        GA["grok.mjs"]
        CA["cursor.mjs"]
    end

    subgraph "Render Pipeline"
        RR["render-report.mjs"]
        MD["renderMarkdown()"]
        HT["renderHtml()"]
    end

    subgraph "Artifacts"
        RJ["findings.json"]
        RM["report.md"]
        RH["report.html"]
    end

    GA --> RR
    CA --> RR
    RR --> MD
    RR --> HT
    MD --> RM
    HT --> RH
    RR --> RJ
```

Sources: [scripts/harness-analysis/renderers/html.mjs:185-195](), [scripts/harness-analysis/renderers/markdown.mjs:1-20](), [scripts/session-analysis/platforms/grok.mjs:3-6]()

---

# Page: Harness Inspector

# Harness Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/docs/concepts/harness-inspector.md](docs/docs/concepts/harness-inspector.md)
- [docs/i18n/zh-Hans/code.json](docs/i18n/zh-Hans/code.json)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md)
- [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md](docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md)
- [docs/specs/2026-08-14-inspector-zero-argument-quickstart.md](docs/specs/2026-08-14-inspector-zero-argument-quickstart.md)
- [docs/src/pages/inspector/index.js](docs/src/pages/inspector/index.js)
- [docs/src/pages/inspector/inspector.module.css](docs/src/pages/inspector/inspector.module.css)
- [package.json](package.json)
- [qwen-extension.json](qwen-extension.json)
- [scripts/commit-session-link/git-facts.mjs](scripts/commit-session-link/git-facts.mjs)
- [scripts/harness-inspector/cli.mjs](scripts/harness-inspector/cli.mjs)
- [scripts/session-analysis/platforms/qoder.mjs](scripts/session-analysis/platforms/qoder.mjs)
- [test/cli/better-harness-cli.test.mjs](test/cli/better-harness-cli.test.mjs)
- [test/reporting/harness-inspector.test.mjs](test/reporting/harness-inspector.test.mjs)
- [test/sessions/commit-session-link.test.mjs](test/sessions/commit-session-link.test.mjs)

</details>



The **Harness Inspector** is a local, read-only delivery provenance workbench. It serves as a technical bridge between product intent (the "Why"), coding-agent activity (the "How"), and Git outcomes (the "What"). By correlating these disparate data sources into a self-contained HTML report, it allows engineers to audit the **Agent Work Loop** without treating correlation as definitive proof of authorship.

The Inspector answers three core questions:
1. What product intent, sessions, tool calls, and commits are visible within a specific window?
2. Why are two objects related, and how strong is the evidence supporting that link?
3. What information is missing or unsuitable for a stronger conclusion?

### Architecture Overview

The Inspector follows a strict **Collect → Normalize → Correlate → Render** pipeline. It is designed to be privacy-safe, ensuring that raw tool payloads, credentials, and absolute system paths never leave the local environment.

#### Data Flow & Space Bridge
The following diagram illustrates how the Inspector bridges **Natural Language Space** (Requirements/Prompts) to **Code Entity Space** (Commits/Files).

**Inspector Correlation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        FT["Feature Tree (.md)"]
        UP["User Prompts"]
    end

    subgraph "Normalization Logic"
        SA["scripts/session-analysis/"]
        NM["NormalizedToolActivityV1"]
    end

    subgraph "Code Entity Space"
        GC["Git Commits"]
        RP["Repository Paths"]
        EC["Entire Checkpoints"]
    end

    FT -- "Explicit Link" --> UP
    UP -- "Observed Activity" --> SA
    SA -- "Classification" --> NM
    NM -- "Path Overlap" --> RP
    GC -- "Commit Event" --> RP
    EC -- "State Capture" --> GC
    
    RP -- "Correlation Engine" --> WB["Inspector Workbench (HTML)"]
```
**Sources:** [docs/concepts/harness-inspector.md:20-41](), [scripts/harness-inspector/cli.mjs:170-205]()

---

### Core Components & Child Pages

The Inspector's functionality is divided into several specialized modules, each documented in detail on its respective child page.

#### [4.1 Inspector CLI & Evidence Pipeline](#)
The primary entry point is the `better-harness inspector` command. It supports a zero-argument quickstart that scans the last 30 days of activity. The pipeline discovers evidence across multiple platforms (Claude Code, Codex, Qoder, etc.) and produces a portable `inspector.html` artifact.
*   **Key File:** `scripts/harness-inspector/cli.mjs` [scripts/harness-inspector/cli.mjs:24-52]()
*   **Default Output:** `.qoder/better-harness-runs/harness-inspector/inspector.html` [scripts/harness-inspector/cli.mjs:189-195]()

#### [4.2 Commit-Session Correlation Engine](#)
This engine determines the relationship strength between coding sessions and Git history. It uses a confidence ranking system (Explicit > High > Medium > Low) based on factors like time overlap, repository path matches, and explicit metadata trailers.
*   **Key Files:** `scripts/commit-session-link/correlate.mjs`, `git-facts.mjs`, `tool-activity.mjs` [test/reporting/harness-inspector.test.mjs:136-178]()

#### [4.3 Inspector Report Model & Feature Tree](#)
Defines the `HarnessInspectorReportV1` schema and the logic for parsing the Capability Tree. It handles the normalization of user prompts, the binding of prompts to turns, and the redaction of sensitive data before the report is generated.
*   **Key File:** `scripts/harness-inspector/report-model.mjs` [scripts/harness-inspector/cli.mjs:19-22]()

#### [4.4 Inspector Workbench UI](#)
The interactive HTML interface features a three-lane layout: User Prompts, Agent Activity, and Commits/Files. It includes a **Session Replay** mode that advances through retained evidence without rerunning tools or mutating the repository.
*   **Key Files:** `workbench.js`, `workbench.html`, `workbench.css` [docs/concepts/harness-inspector.md:42-54]()

#### [4.5 Inspector Demo & Public Site](#)
Covers the deterministic demo used for documentation and the public-facing landing page at `/inspector/`. This allows users to explore the workbench capabilities using fictional sample data.
*   **Key File:** `docs/src/pages/inspector/index.js` [docs/src/pages/inspector/index.js:9-44]()

---

### Evidence Vocabulary

The Inspector distinguishes between different levels of evidence to avoid overstating AI impact.

| Label | Definition | What it Supports |
| :--- | :--- | :--- |
| **Explicit** | Direct metadata or reviewed reference. | Verified links between a Story and a Session. |
| **Observed** | Shared repository-relative paths. | Judgment of relevance between activity and commits. |
| **Candidate** | Structural or timing-based suggestion. | Useful associations requiring human confirmation. |
| **Contextual** | Nearby history (date/path). | Explaining the delivery window context. |

**Sources:** [docs/concepts/harness-inspector.md:55-66](), [docs/i18n/zh-Hans/code.json:98-109]()

### Quickstart Command

To generate a private, read-only report for your current repository:

```bash
npx @qoder-ai/better-harness inspector
```
This command performs a bounded scan (default 200 commits, 100 sessions) and opens the result in your default browser.

**Sources:** [CHANGELOG.md:10-13](), [package.json:78-79](), [scripts/harness-inspector/cli.mjs:79-94]()

---

# Page: Inspector CLI & Evidence Pipeline

# Inspector CLI & Evidence Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/concepts/harness-inspector.md](docs/docs/concepts/harness-inspector.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md)
- [docs/specs/2026-08-12-inspector-cross-provider-sessions.md](docs/specs/2026-08-12-inspector-cross-provider-sessions.md)
- [docs/specs/2026-08-13-inspector-open-flag.md](docs/specs/2026-08-13-inspector-open-flag.md)
- [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md](docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md)
- [docs/specs/2026-08-14-inspector-zero-argument-quickstart.md](docs/specs/2026-08-14-inspector-zero-argument-quickstart.md)
- [docs/src/pages/inspector/inspector.module.css](docs/src/pages/inspector/inspector.module.css)
- [scripts/commit-session-link/git-facts.mjs](scripts/commit-session-link/git-facts.mjs)
- [scripts/commit-session-link/index.mjs](scripts/commit-session-link/index.mjs)
- [scripts/commit-session-link/session-source.mjs](scripts/commit-session-link/session-source.mjs)
- [scripts/harness-inspector/cli.mjs](scripts/harness-inspector/cli.mjs)
- [scripts/harness-inspector/open-report.mjs](scripts/harness-inspector/open-report.mjs)
- [scripts/session-analysis/index.mjs](scripts/session-analysis/index.mjs)
- [scripts/session-analysis/platforms/qoder.mjs](scripts/session-analysis/platforms/qoder.mjs)
- [scripts/session-analysis/privacy-safe-text.mjs](scripts/session-analysis/privacy-safe-text.mjs)
- [test/cli/better-harness-cli.test.mjs](test/cli/better-harness-cli.test.mjs)

</details>



The Harness Inspector is a local, read-only delivery provenance workbench designed to correlate product intent (Feature Tree), coding-agent sessions, tool calls, and Git commits into a single self-contained HTML report [docs/concepts/harness-inspector.md:9-12](). It operates as an observation surface that avoids manufacturing authorship proofs, instead focusing on what evidence is visible, why objects are related, and what remains missing [docs/concepts/harness-inspector.md:14-18]().

## 1. Inspector CLI Overview

The Inspector CLI (`scripts/harness-inspector/cli.mjs`) provides a streamlined interface for generating reports. It supports a "zero-argument" quickstart for immediate developer use and a detailed `render` subcommand for automated or specific analysis [scripts/harness-inspector/cli.mjs:24-52]().

### 1.1 Quickstart & Default Behavior
Running `npx @qoder-ai/better-harness inspector` without arguments triggers a default observation window [docs/concepts/harness-inspector.md:69-75]():
*   **Workspace**: Current directory (`.`) [scripts/harness-inspector/cli.mjs:87]().
*   **Time Window**: Latest 30 UTC days [scripts/harness-inspector/cli.mjs:71]().
*   **Bounds**: Up to 200 commits and 100 hydrated sessions [scripts/harness-inspector/cli.mjs:72-73]().
*   **Action**: Renders the report and automatically opens it in the default browser [scripts/harness-inspector/cli.mjs:88]().

### 1.2 `render` Subcommand Options
For granular control, the `render` command accepts the following flags [scripts/harness-inspector/cli.mjs:38-49]():

| Option | Description | Default |
| :--- | :--- | :--- |
| `--workspace <dir>` | Repository to inspect | `.` |
| `--platform <hosts>` | Comma-separated list (e.g., `qoder,claude`) or `all` | `all` |
| `--since <date>` | Earliest included timestamp (YYYY-MM-DD) | -30 days |
| `--until <date>` | Latest included timestamp (YYYY-MM-DD) | Now |
| `--commits <n>` | Maximum number of commits to scan | 200 |
| `--max-sessions <n>` | Maximum number of sessions to hydrate | 100 |
| `--open` | Open the report in the browser after writing | `false` |
| `--out <file>` | Custom path for the HTML output | `.qoder/.../inspector.html` |

> **Sources:** [scripts/harness-inspector/cli.mjs:24-94](), [docs/concepts/harness-inspector.md:67-96](), [docs/specs/2026-08-14-inspector-zero-argument-quickstart.md:1-30]()

---

## 2. The Evidence Pipeline

The Inspector follows a strict **Collect → Normalize → Correlate → Render** pipeline to ensure privacy and data integrity.

### 2.1 Pipeline Data Flow
The `runRender` function orchestrates the transformation of raw repository data into a structured report model [scripts/harness-inspector/cli.mjs:170-205]().

#### Pipeline Logic: "From Git & Logs to HTML"
```mermaid
graph TD
    subgraph "Phase 1: Collection"
        A["Git Log (%H, %an, %cI, %s, %b)"] --> B["collectCommitFacts"]
        C["Provider Logs (JSONL, Transcripts)"] --> D["collectMultiPlatformSessionSummaries"]
    end

    subgraph "Phase 2: Normalization"
        B --> E["parseNumstatZ (File Changes)"]
        D --> F["summarizeSessionEvents (Privacy Filtering)"]
    end

    subgraph "Phase 3: Correlation"
        E --> G["correlateCommitsWithSessions"]
        F --> G
        H[".better-harness/feature-tree.md"] --> I["parseFeatureTreeMarkdown"]
    end

    subgraph "Phase 4: Rendering"
        G --> J["buildHarnessInspectorReport"]
        I --> J
        J --> K["renderHarnessInspectorHtml"]
        K --> L[".qoder/.../inspector.html"]
    end

    style L stroke-width:4px
```
**Sources:** [scripts/harness-inspector/cli.mjs:170-205](), [scripts/commit-session-link/git-facts.mjs:5-65](), [scripts/commit-session-link/session-source.mjs:131-160]()

### 2.2 Key Pipeline Functions

| Function | Location | Role |
| :--- | :--- | :--- |
| `collectCommitFacts` | [scripts/commit-session-link/git-facts.mjs:110-144]() | Uses `git log` with custom separators (`\u001e`, `\u001f`) to ingest commits without breaking on special characters in subjects/bodies. |
| `summarizeSessionEvents` | [scripts/commit-session-link/session-source.mjs:131-160]() | Filters raw events into privacy-safe summaries, stripping absolute paths and raw tool payloads. |
| `correlateCommitsWithSessions` | [scripts/commit-session-link/correlate.mjs:24-35]() | Links objects based on explicit trailers (`Harness-Session`), time proximity, and path overlap. |
| `buildHarnessInspectorReport` | [scripts/harness-inspector/report-model.mjs:22-45]() | Aggregates all facts into the `HarnessInspectorReportV1` schema. |

---

## 3. Cross-Provider Session Discovery

The Inspector uses platform-specific adapters to discover session evidence across multiple coding agents. The `--platform all` flag iterates through the `SUPPORTED_SESSION_PLATFORMS` registry [scripts/harness-inspector/cli.mjs:158-168]().

### Platform Mapping & Normalization
Each provider (e.g., Qoder, Claude Code, Cursor) has a specialized adapter that maps its internal event structure to a neutral format [scripts/session-analysis/platforms/qoder.mjs:50-60]().

#### System-to-Code Entity Mapping: Session Normalization
```mermaid
graph LR
    subgraph "Raw Provider Data (e.g., Qoder)"
        Q1["logs-session (JSONL)"]
        Q2["project-jsonl (Transcript)"]
        Q3["audit-jsonl (Permissions)"]
    end

    subgraph "Normalization Logic (session-source.mjs)"
        N1["privacySafeUserInputText"]
        N2["normalizeToolActivity"]
        N3["redactTranscriptText"]
    end

    subgraph "Neutral Inspector Schema"
        I1["NormalizedToolActivityV1"]
        I2["SessionTurn"]
        I3["EvidenceConfidence"]
    end

    Q1 --> N2
    Q2 --> N1
    Q2 --> N3
    N2 --> I1
    N1 --> I2
    N3 --> I2
```
**Sources:** [scripts/session-analysis/platforms/qoder.mjs:50-60](), [scripts/commit-session-link/session-source.mjs:131-160](), [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md:19-36]()

### Privacy & Redaction
Inspector enforces a "no-widening" privacy policy [docs/concepts/harness-inspector.md:30-33]():
*   **Path Redaction**: Absolute paths like `/Users/name/` are replaced with `<absolute-path>` [scripts/commit-session-link/session-source.mjs:92-98]().
*   **Dialogue Filtering**: Structured tool inputs/results and hidden reasoning are excluded from prose [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md:39-45]().
*   **Token Limits**: Dialogues are truncated to prevent report bloat (e.g., prompts limited to 1,500 chars) [scripts/commit-session-link/session-source.mjs:108-110]().

---

## 4. Evidence Vocabulary

Relationships in the Inspector report are labeled by their strength and source, ensuring that correlation is not mistaken for proof of authorship [docs/concepts/harness-inspector.md:55-63]().

| Label | Definition | Source Evidence |
| :--- | :--- | :--- |
| **Explicit** | Direct link | `Harness-Session` or `Entire-Checkpoint` trailers in Git commits [scripts/commit-session-link/git-facts.mjs:98-108](). |
| **Observed** | Path overlap | Exact repository-relative paths appear in both session tool calls and commit diffs [docs/concepts/harness-inspector.md:60](). |
| **Candidate** | Heuristic | Proximity in time or similarity in retained text/structure [docs/concepts/harness-inspector.md:61](). |
| **Contextual** | Background | Nearby date or path history that explains the delivery window [docs/concepts/harness-inspector.md:62](). |

**Sources:** [docs/concepts/harness-inspector.md:55-66](), [scripts/commit-session-link/git-facts.mjs:98-108](), [scripts/commit-session-link/correlate.mjs:24-35]()

---

## 5. Output Artifact

The final output is a single, self-contained HTML file located at `.qoder/better-harness-runs/harness-inspector/inspector.html` [docs/concepts/harness-inspector.md:87-91]().

*   **Self-Contained**: Includes all necessary CSS (`workbench.css`), JS (`workbench.js`), and the JSON data model [scripts/harness-inspector/render-html.mjs:21]().
*   **Interactive**: Features a three-lane layout (Prompts / Activity / Commits), a Capability Tree for navigation, and a Session Replay mode [docs/concepts/harness-inspector.md:42-54]().
*   **Read-Only**: The report does not write to Git or resume coding-agent sessions [docs/concepts/harness-inspector.md:38-40]().

**Sources:** [docs/concepts/harness-inspector.md:38-40](), [scripts/harness-inspector/cli.mjs:51](), [scripts/harness-inspector/render-html.mjs:21]()

---

# Page: Commit-Session Correlation Engine

# Commit-Session Correlation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/i18n/zh-Hans/code.json](docs/i18n/zh-Hans/code.json)
- [docs/specs/2026-08-11-commit-session-correlation.md](docs/specs/2026-08-11-commit-session-correlation.md)
- [docs/specs/2026-08-12-inspector-cross-provider-sessions.md](docs/specs/2026-08-12-inspector-cross-provider-sessions.md)
- [docs/specs/2026-08-13-inspector-commit-provenance.md](docs/specs/2026-08-13-inspector-commit-provenance.md)
- [docs/src/pages/inspector/index.js](docs/src/pages/inspector/index.js)
- [scripts/commit-session-link/cli.mjs](scripts/commit-session-link/cli.mjs)
- [scripts/commit-session-link/correlate.mjs](scripts/commit-session-link/correlate.mjs)
- [scripts/commit-session-link/entire-checkpoints.mjs](scripts/commit-session-link/entire-checkpoints.mjs)
- [scripts/commit-session-link/index.mjs](scripts/commit-session-link/index.mjs)
- [scripts/commit-session-link/redaction.mjs](scripts/commit-session-link/redaction.mjs)
- [scripts/commit-session-link/render-html.mjs](scripts/commit-session-link/render-html.mjs)
- [scripts/commit-session-link/render-session-html.mjs](scripts/commit-session-link/render-session-html.mjs)
- [scripts/commit-session-link/session-source.mjs](scripts/commit-session-link/session-source.mjs)
- [scripts/commit-session-link/tool-attribution.mjs](scripts/commit-session-link/tool-attribution.mjs)
- [scripts/session-analysis/index.mjs](scripts/session-analysis/index.mjs)
- [scripts/session-analysis/privacy-safe-text.mjs](scripts/session-analysis/privacy-safe-text.mjs)
- [test/reporting/harness-inspector.test.mjs](test/reporting/harness-inspector.test.mjs)
- [test/sessions/commit-session-link.test.mjs](test/sessions/commit-session-link.test.mjs)

</details>



The **Commit-Session Correlation Engine** is the core analytical component of the Harness Inspector. It bridges the gap between Git history and Coding Agent activity by establishing evidence-based links between specific commits and the sessions that produced them. It transforms raw Git logs and disparate session transcripts into a unified, high-confidence timeline of delivery.

## Core Logic & Confidence Ranking

The engine uses a tiered confidence model to rank the strength of a relationship between a `commit` and a `session`. This prevents the "authorship gap" where every session appears related to every commit in a busy repository.

### Confidence Levels
The engine evaluates relationships based on the following hierarchy, defined in `scripts/commit-session-link/correlate.mjs` [scripts/commit-session-link/correlate.mjs:5-6]():

| Level | Criteria | Evidence Strength |
| :--- | :--- | :--- |
| **Explicit** | The commit contains a `Harness-Session` or `Entire-Checkpoint` trailer. | Highest (Direct Link) |
| **High** | Commit time falls within an observed `create-commit` tool call window OR there is significant time overlap + file path overlap. | Strong (Observed) |
| **Medium** | The session's working directory matches the repository and they share a time window. | Moderate (Candidate) |
| **Low** | Broad time overlap without specific file or path matches. | Weak (Contextual) |

### Correlation Data Flow
The following diagram illustrates how natural language intent (User Prompts) and code entities (Commits/Files) are linked via the `correlateCommitSession` function.

**Diagram: Intent-to-Entity Correlation Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (session.prompts)"]
        Intent["Task Intent (Feature Tree)"]
    end

    subgraph "Correlation Logic (correlate.mjs)"
        direction TB
        LinkMatch["linkMatch()"]
        TimeOverlap["timeOverlap()"]
        FileOverlap["overlappingFiles()"]
        ObservedCall["observedCommitCall()"]
    end

    subgraph "Code Entity Space"
        Commit["Git Commit (commit.hash)"]
        File["Repository Path (file.path)"]
        ToolCall["NormalizedToolActivityV1"]
    end

    Intent --> UserPrompt
    UserPrompt -->|Part of| Session[("Agent Session")]
    
    Session --> ObservedCall
    Session --> FileOverlap
    
    Commit --> LinkMatch
    Commit --> TimeOverlap
    
    LinkMatch -->|Explicit Link| Confidence["Confidence Level"]
    ObservedCall -->|High Provenance| Confidence
    FileOverlap -->|Shared Paths| Confidence
    
    Confidence --> Result["Correlated Timeline Item"]
    Result --> File
```
**Sources:** [scripts/commit-session-link/correlate.mjs:20-89](), [scripts/commit-session-link/session-source.mjs:131-175]()

---

## Git Ingestion (`git-facts.mjs`)

The engine ingests Git data using `collectCommitFacts`, which wraps native Git commands to extract porcelain information, custom trailers, and file statistics.

*   **Custom Separators:** To handle complex commit messages, the engine uses custom delimiters (e.g., `\x1f` and `\x1e`) to parse `git log` output without collision with user text [scripts/commit-session-link/git-facts.mjs:22-29]().
*   **Trailer Resolution:** It specifically looks for `Harness-Session` trailers to establish "Explicit" confidence [scripts/commit-session-link/git-facts.mjs:25-26]().
*   **Numstat Parsing:** It uses `parseNumstatZ` to handle file changes, including support for null-terminated strings to safely process special characters in filenames [scripts/commit-session-link/git-facts.mjs:27-27]().

**Sources:** [scripts/commit-session-link/git-facts.mjs:21-29](), [test/sessions/commit-session-link.test.mjs:159-171]()

---

## Tool Activity Normalization (`tool-activity.mjs`)

To provide a consistent view across different coding agents (Claude Code, Qoder, Codex, etc.), the engine maps disparate tool events into a standard `NormalizedToolActivityV1` schema.

### Tool Family Classification
Tools are grouped into "families" to help the inspector visualize the *nature* of the work being done:
*   **inspect:** `read`, `ls`, `grep`
*   **change:** `write`, `edit`, `patch`
*   **execute:** `bash`, `run`
*   **verify:** `test`, `lint`
*   **deliver:** `git commit`, `submit`

**Sources:** [scripts/commit-session-link/tool-activity.mjs:34-37](), [test/reporting/harness-inspector.test.mjs:119-131]()

---

## Entire-Checkpoint Resolution (`entire-checkpoints.mjs`)

For agents that use the `Entire` checkpointing system (like Qoder), the engine provides deep resolution of session state stored within Git refs.

*   **Ref Sharding:** Checkpoints are resolved by looking into `refs/entire/checkpoints/${shard}/${id}` [scripts/commit-session-link/entire-checkpoints.mjs:128-135]().
*   **Trailer Linking:** When a commit contains an `Entire-Checkpoint` trailer, `resolveEntireCheckpoint` fetches the associated metadata and transcripts directly from the Git object store [scripts/commit-session-link/entire-checkpoints.mjs:126-156]().

**Sources:** [scripts/commit-session-link/entire-checkpoints.mjs:8-10](), [scripts/commit-session-link/entire-checkpoints.mjs:126-156]()

---

## Session Trace & View (`session-view.mjs`)

The engine generates a structured "Session View" that reconstructs the dialogue between the user and the agent.

### Data Processing Pipeline
1.  **Redaction:** `redactTranscriptText` removes sensitive information (secrets, absolute paths) from the dialogue [scripts/commit-session-link/redaction.mjs:1-5]().
2.  **Turn Reconstruction:** `buildSessionTurns` groups raw events into discrete "turns" (User Prompt -> Agent Response + Tool Calls) [scripts/commit-session-link/session-view.mjs:55-56]().
3.  **Commit Binding:** `attachCommitsToTurns` associates specific commits to the exact turn where the `create-commit` tool call occurred [scripts/commit-session-link/session-view.mjs:54-54]().

**Diagram: Session Reconstruction Logic**
```mermaid
graph LR
    subgraph "Raw Events (full.jsonl)"
        E1["user_prompt"]
        E2["tool_use: read"]
        E3["tool_use: write"]
        E4["agent_response"]
    end

    subgraph "session-view.mjs"
        direction TB
        BST["buildSessionTurns()"]
        ACT["attachCommitsToTurns()"]
    end

    subgraph "UI Component (session-view.html)"
        Turn["Turn Object"]
        Steps["Steps (Tool/Note)"]
        LinkedCommits["Linked Commits"]
    end

    E1 & E2 & E3 & E4 --> BST
    BST --> Turn
    Turn --> Steps
    ACT --> LinkedCommits
```
**Sources:** [scripts/commit-session-link/session-view.mjs:54-57](), [scripts/commit-session-link/session-source.mjs:100-127]()

---

## Implementation Details

### Key Functions
*   `summarizeSessionEvents`: The primary entry point for converting raw platform events into the privacy-safe summary used by the Inspector [scripts/commit-session-link/session-source.mjs:131-136]().
*   `correlateCommitsWithSessions`: Orchestrates the bulk correlation of a commit list against a session list, applying the confidence ranking and grace periods [scripts/commit-session-link/correlate.mjs:124-143]().
*   `attributeSessionToolName`: Normalizes platform-specific tool names (e.g., `cmd_run` vs `bash`) into canonical operations [scripts/commit-session-link/tool-attribution.mjs:1-5]().

### Grace Periods
The engine uses a `graceMinutes` parameter (default 45) to account for the delay between an agent finishing a task and a human (or automated process) finalizing the commit [scripts/commit-session-link/correlate.mjs:2-5]().

**Sources:** [scripts/commit-session-link/correlate.mjs:2-5](), [scripts/commit-session-link/session-source.mjs:131-136](), [scripts/commit-session-link/correlate.mjs:124-143]()

---

# Page: Inspector Report Model & Feature Tree

# Inspector Report Model & Feature Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.better-harness/feature-tree.md](.better-harness/feature-tree.md)
- [docs/assets/harness-inspector/session-view.png](docs/assets/harness-inspector/session-view.png)
- [docs/assets/harness-inspector/tool-calls-expanded.png](docs/assets/harness-inspector/tool-calls-expanded.png)
- [docs/specs/2026-08-12-harness-inspector.md](docs/specs/2026-08-12-harness-inspector.md)
- [docs/specs/2026-08-13-inspector-contextual-commit-compaction.md](docs/specs/2026-08-13-inspector-contextual-commit-compaction.md)
- [docs/specs/2026-08-13-inspector-idle-time-compression.md](docs/specs/2026-08-13-inspector-idle-time-compression.md)
- [docs/specs/2026-08-14-inspector-chrome-naming.md](docs/specs/2026-08-14-inspector-chrome-naming.md)
- [scripts/harness-inspector/feature-tree.mjs](scripts/harness-inspector/feature-tree.mjs)
- [scripts/harness-inspector/index.mjs](scripts/harness-inspector/index.mjs)
- [scripts/harness-inspector/render-html.mjs](scripts/harness-inspector/render-html.mjs)
- [scripts/harness-inspector/report-model.mjs](scripts/harness-inspector/report-model.mjs)
- [scripts/harness-inspector/timeline-scale.mjs](scripts/harness-inspector/timeline-scale.mjs)
- [scripts/harness-inspector/ui/workbench.css](scripts/harness-inspector/ui/workbench.css)
- [scripts/harness-inspector/ui/workbench.html](scripts/harness-inspector/ui/workbench.html)
- [scripts/harness-inspector/ui/workbench.js](scripts/harness-inspector/ui/workbench.js)
- [test/reporting/harness-inspector-commit-compaction.test.mjs](test/reporting/harness-inspector-commit-compaction.test.mjs)
- [test/reporting/harness-inspector-timeline-scale.test.mjs](test/reporting/harness-inspector-timeline-scale.test.mjs)

</details>



The Inspector Report Model defines the structure and correlation logic for the self-contained delivery provenance workbench. It transforms raw Git logs, agent session transcripts, and product intent (the Feature Tree) into a normalized, privacy-safe JSON payload that drives the interactive UI.

## 1. Harness Inspector Report Model

The core of the inspector is the `HarnessInspectorReportV1` schema, generated by `buildHarnessInspectorReport` [scripts/harness-inspector/report-model.mjs:10-12](). This function acts as the central normalization engine, ensuring that data from disparate sources (Git, various AI host adapters, and markdown specs) adheres to a consistent contract.

### 1.1 Data Normalization & Privacy
To ensure reports are safe for sharing and analysis, the model applies strict redaction and normalization policies:
*   **Privacy Redaction**: `safeText` utilizes `redactTranscriptText` to strip sensitive information and replaces absolute system paths with `<absolute-path>` placeholders [scripts/harness-inspector/report-model.mjs:23-29]().
*   **Path Normalization**: `safeRelativeFile` ensures all file paths are relative to the repository root, using POSIX-style separators and NFC normalization [scripts/harness-inspector/report-model.mjs:36-45]().
*   **Tool Activity**: Tool calls are categorized into one of seven `TOOL_FAMILIES` (e.g., `inspect`, `change`, `verify`) to drive the visual lane organization in the workbench [scripts/harness-inspector/report-model.mjs:15-21]().

### 1.2 Correlation Engine (`buildStoryLinks`)
The model correlates high-level "Stories" (from the Feature Tree) with technical evidence using `buildStoryLinks` [scripts/harness-inspector/report-model.mjs:316-318]().

| Correlation Type | Description |
| :--- | :--- |
| **Explicit** | Defined via `Harness-Session` or `Entire-Checkpoint` trailers in Git commits or explicit session IDs in the Feature Tree. |
| **Observed** | Derived from overlapping file paths between a session's tool calls and a Git commit's changes. |
| **Contextual** | Linked by temporal proximity or shared directory context when stronger links are absent. |

Sources: [scripts/harness-inspector/report-model.mjs:1-350](), [docs/specs/2026-08-12-harness-inspector.md]()

---

## 2. Feature Tree & Capability Mapping

The **Feature Tree** represents the product intent, typically parsed from `.better-harness/feature-tree.md`. It provides the hierarchical structure (Capabilities > Features > Stories) used to navigate evidence.

### 2.1 Capability Tree Checklist
The tree is parsed via `parseFeatureTreeMarkdown` [scripts/harness-inspector/feature-tree.mjs:7-8](). Each node in the tree carries a status (`complete`, `todo`, or `neutral`) and evidence metadata.

*   **Node Types**: `capability`, `feature`, and `story`.
*   **Evidence States**: Nodes are marked as `declared` (explicitly in markdown), `candidate` (inferred from activity), or `unmapped`.
*   **Status Visualization**: The UI renders these as a checklist where `complete` nodes receive a green checkmark [scripts/harness-inspector/ui/workbench.js:51-55]().

### 2.2 Correlation Flow: Intent to Evidence
This diagram illustrates how a requirement in the Feature Tree is linked to code execution and commits.

**Natural Language Intent to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["Feature Tree (.md)"] -- "Story ID" --> B["Story Node"]
        B -- "Refs: prompts" --> C["Intent Description"]
    end

    subgraph "Correlation Engine (report-model.mjs)"
        B -- "buildStoryLinks()" --> D{"Match Strategy"}
        D -- "Explicit ID" --> E["Session Link"]
        D -- "File Overlap" --> F["Commit Link"]
    end

    subgraph "Code Entity Space (Git/Tools)"
        E --> G["NormalizedToolActivityV1"]
        F --> H["Git Commit Hash"]
        G -- "filePath" --> I["Source Code File"]
        H -- "files[]" --> I
    end
```
Sources: [scripts/harness-inspector/feature-tree.mjs:1-50](), [scripts/harness-inspector/report-model.mjs:76-94](), [scripts/harness-inspector/ui/workbench.js:46-56]()

---

## 3. Evidence Compaction & Timeline Scaling

The Inspector employs specific presentation policies to handle high-density data without overwhelming the reviewer.

### 3.1 Commit Compaction Policy
To keep the "Delivery Lane" readable, `commitStartsCompact` identifies "weak" evidence (e.g., merge commits or contextual background) and renders them as collapsed `details` elements by default [scripts/harness-inspector/report-model.mjs:10-12]().
*   **Compact Kinds**: `contextual`, `file-context` [scripts/harness-inspector/report-model.mjs:8]().
*   **Expanded Kinds**: `explicit`, `observed-commit`, `observed-overlap`, `candidate`, `declared` [test/reporting/harness-inspector-commit-compaction.test.mjs:15-18]().

### 3.2 Piecewise Timeline Scaling
`buildCompressedTimelineScale` handles long idle periods in agent sessions. If a gap exceeds 5 minutes and 12% of the total session duration, it is visually compressed [scripts/harness-inspector/timeline-scale.mjs:1-22]().

**Timeline Normalization Flow**
```mermaid
graph LR
    subgraph "Raw Events"
        T1["Tool Call 1 (0m)"]
        T2["Idle Gap (60m)"]
        T3["Tool Call 2 (61m)"]
    end

    subgraph "buildCompressedTimelineScale()"
        SC["Scale Logic"]
        T2 -- "Threshold Check" --> SC
        SC -- "visualDuration: 2.5%" --> COMP["Compressed Segment"]
    end

    subgraph "Workbench UI (SVG)"
        V1["Mark: 0px"]
        V2["Gap: ~20px (Label: 60m)"]
        V3["Mark: 25px"]
    end

    T1 --> V1
    COMP --> V2
    T3 --> V3
```

Sources: [scripts/harness-inspector/timeline-scale.mjs:7-93](), [docs/specs/2026-08-13-inspector-contextual-commit-compaction.md](), [docs/specs/2026-08-13-inspector-idle-time-compression.md]()

---

## 4. Report Rendering Pipeline

The rendering process is a single-pass transformation from the `HarnessInspectorReportV1` object to a standalone HTML file.

1.  **Template Injection**: `fillHtmlTemplate` replaces tokens like `{{BH_REPORT_JSON}}` in `workbench.html` with the serialized report [scripts/harness-inspector/render-html.mjs:12-28]().
2.  **Asset Embedding**: The CSS (`workbench.css`) and JS (`workbench.js`) are embedded directly into the `<style>` and `<script>` tags to ensure the report is portable and works offline [scripts/harness-inspector/render-html.mjs:6-9]().
3.  **Client-Side Hydration**: Upon loading, `workbench.js` parses the JSON from the `#inspector-data` script tag and initializes the interactive Map objects (`byStory`, `bySession`, `byCommit`) [scripts/harness-inspector/ui/workbench.js:2-6]().

| Function | Responsibility |
| :--- | :--- |
| `renderHarnessInspectorHtml` | Orchestrates the full HTML generation [scripts/harness-inspector/render-html.mjs:88-92](). |
| `featurePicker` | Generates the hierarchical HTML for the Capability Tree [scripts/harness-inspector/render-html.mjs:43-68](). |
| `datePicker` | Generates the activity-by-day navigation list [scripts/harness-inspector/render-html.mjs:70-77](). |

Sources: [scripts/harness-inspector/render-html.mjs:1-126](), [scripts/harness-inspector/ui/workbench.html:1-57](), [scripts/harness-inspector/ui/workbench.js:1-20]()

---

# Page: Inspector Workbench UI

# Inspector Workbench UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-08-12-inspector-evidence-selection.md](docs/specs/2026-08-12-inspector-evidence-selection.md)
- [docs/specs/2026-08-13-inspector-contextual-commit-compaction.md](docs/specs/2026-08-13-inspector-contextual-commit-compaction.md)
- [docs/specs/2026-08-13-inspector-idle-time-compression.md](docs/specs/2026-08-13-inspector-idle-time-compression.md)
- [docs/specs/2026-08-13-inspector-session-replay.md](docs/specs/2026-08-13-inspector-session-replay.md)
- [docs/specs/2026-08-13-inspector-session-view-density.md](docs/specs/2026-08-13-inspector-session-view-density.md)
- [docs/specs/2026-08-13-inspector-trace-view.md](docs/specs/2026-08-13-inspector-trace-view.md)
- [docs/specs/2026-08-14-inspector-chrome-naming.md](docs/specs/2026-08-14-inspector-chrome-naming.md)
- [scripts/commit-session-link/tool-activity.mjs](scripts/commit-session-link/tool-activity.mjs)
- [scripts/harness-inspector/index.mjs](scripts/harness-inspector/index.mjs)
- [scripts/harness-inspector/render-html.mjs](scripts/harness-inspector/render-html.mjs)
- [scripts/harness-inspector/report-model.mjs](scripts/harness-inspector/report-model.mjs)
- [scripts/harness-inspector/timeline-scale.mjs](scripts/harness-inspector/timeline-scale.mjs)
- [scripts/harness-inspector/ui/workbench.css](scripts/harness-inspector/ui/workbench.css)
- [scripts/harness-inspector/ui/workbench.html](scripts/harness-inspector/ui/workbench.html)
- [scripts/harness-inspector/ui/workbench.js](scripts/harness-inspector/ui/workbench.js)
- [scripts/session-analysis/episode-contract.mjs](scripts/session-analysis/episode-contract.mjs)
- [scripts/session-analysis/tool-call-trace.mjs](scripts/session-analysis/tool-call-trace.mjs)
- [test/reporting/harness-inspector-commit-compaction.test.mjs](test/reporting/harness-inspector-commit-compaction.test.mjs)
- [test/reporting/harness-inspector-timeline-scale.test.mjs](test/reporting/harness-inspector-timeline-scale.test.mjs)

</details>



The **Inspector Workbench** is the interactive frontend of the Harness Inspector, implemented as a self-contained HTML application. It provides a read-only delivery provenance environment that correlates product intent (the Feature Tree), coding-agent sessions, tool calls, and Git commits into a unified temporal view.

The workbench is designed to handle high-density data—such as sessions with hundreds of tool calls—while maintaining legibility through intelligent timeline compression, activity binning, and selection-state management.

## Three-Lane Layout

The workbench utilizes a three-lane responsive grid layout to present the different dimensions of a Task Episode simultaneously.

| Lane | Content | Source Data |
| :--- | :--- | :--- |
| **User Prompts** | Chronological list of intent signals and user-facing turns. | `session.dialogue.turns` |
| **Agent Activity** | Interactive trace of tool calls, background tasks, and idle time. | `session.toolActivity.calls` |
| **Commits & Files** | Git evidence including changed paths and commit metadata. | `report.commits` |

### Implementation Details
- **Grid System**: The layout is defined in `workbench.css` using a grid that transitions from a side-by-side view to a stacked layout on smaller viewports [scripts/harness-inspector/ui/workbench.css:16-17]().
- **Lane Resizing**: The UI supports collapsing the "Capability Tree" (Scope Picker) to maximize workspace area [scripts/harness-inspector/ui/workbench.css:17-28]().
- **Sticky Header**: A workspace header remains sticky at the top, providing breadcrumb navigation and aggregate metrics (stories, sessions, calls, commits) [scripts/harness-inspector/ui/workbench.html:21-33]().

### Selection State Management
The workbench maintains a `state` object in `workbench.js` to track the current view and focus [scripts/harness-inspector/ui/workbench.js:35-58]().
- **Mode**: Either `feature` (Capability Tree) or `date` (UTC Activity).
- **Scope**: The specific Feature ID or ISO Date currently being inspected.
- **Selection**: The focused object (story, session, turn, tool-call, file, or commit) which drives the **Evidence Drawer**.

Sources: [scripts/harness-inspector/ui/workbench.js:35-58](), [scripts/harness-inspector/ui/workbench.css:1-17](), [scripts/harness-inspector/ui/workbench.html:12-38]()

---

## Capability Tree & Navigation

The **Scope Picker** (sidebar) allows users to navigate the project's evidence through two primary lenses.

### 1. Capability Tree (Feature Mode)
Renders a hierarchical view of the project's features and stories based on the `feature-tree.md` specification.
- **Status Indicators**: Nodes display completion status (Complete/Todo/Neutral) [scripts/harness-inspector/ui/workbench.css:52-56]().
- **Evidence Badges**: Nodes are tagged with evidence types such as `declared`, `candidate`, or `unmapped` [scripts/harness-inspector/ui/workbench.css:62-67]().

### 2. UTC Activity (Date Mode)
Provides a chronological index of activity, grouped by day.
- **Metrics**: Each date cell displays the count of sessions and commits for that UTC day [scripts/harness-inspector/render-html.mjs:70-77]().

### Data Flow: Scope to Workbench
```mermaid
graph TD
    subgraph "Scope Selection (workbench.js)"
        A["User Clicks Tree Node / Date"] --> B["Update state.scope"]
        B --> C["pushState to URL"]
        C --> D["renderWorkbench()"]
    end

    subgraph "Rendering Pipeline (workbench.js)"
        D --> E["Filter report.stories by Scope"]
        E --> F["Filter report.sessions by Story Links"]
        F --> G["Render 3-Lane UI"]
    end
```
Sources: [scripts/harness-inspector/ui/workbench.js:1-37](), [scripts/harness-inspector/render-html.mjs:43-77](), [scripts/harness-inspector/ui/workbench.html:13-19]()

---

## Session Trace & Activity Chart

The **Agent Activity** lane features an SVG-based activity chart that visualizes tool call density and wall-clock timing.

### Timeline Scale & Idle Compression
To prevent long periods of inactivity from making the trace unreadable, the workbench uses `buildCompressedTimelineScale`.
- **Idle Compression**: Windows with no observed activity exceeding a threshold (e.g., `DOMINANT_IDLE_MIN_MS`) are compressed visually [scripts/harness-inspector/timeline-scale.mjs:19-22]().
- **Wall-Clock Basis**: If timing data is available, the chart uses a wall-clock axis; otherwise, it falls back to call-sequence order [scripts/harness-inspector/ui/workbench.js:1225-1235]().

### Activity Chart Rendering
The chart is rendered dynamically in the browser to support zooming and interactive binning.
- **Binning**: When call density is high, the UI renders counted bars (histograms) for ~5px bins. As the user zooms in, it transitions to individual marks representing specific tool calls [docs/specs/2026-08-13-inspector-trace-view.md:79-84]().
- **Tool Families**: Calls are color-coded by family (e.g., `inspect`, `change`, `verify`) [scripts/harness-inspector/ui/workbench.js:89-90]().

### Trace vs. Replay Mode
- **Trace Mode**: A static, navigable vertical list of all turns and tool calls in the session.
- **Replay Mode**: An interactive transport control interface that allows "stepping through" the session history [scripts/harness-inspector/ui/workbench.js:47-52]().

Sources: [scripts/harness-inspector/timeline-scale.mjs:1-22](), [scripts/harness-inspector/ui/workbench.js:1210-1250](), [docs/specs/2026-08-13-inspector-trace-view.md:33-56]()

---

## Commits & Evidence Presentation

The **Commits and Files** lane manages the presentation of Git activity, applying compaction policies to maintain high signal-to-noise ratios.

### Commit Compaction
Commits are rendered as `details` disclosures. The `commitStartsCompact` function determines the initial state based on evidence strength:
- **Compact**: Commits with `contextual` or `file-context` evidence (e.g., unlinked background commits or merge commits) start collapsed [scripts/harness-inspector/report-model.mjs:10-12]().
- **Expanded**: `explicit`, `observed`, or `candidate` links start expanded to highlight direct delivery evidence [docs/specs/2026-08-13-inspector-contextual-commit-compaction.md:23-33]().

### Evidence Drawer
When an item (commit, tool call, or file) is selected, the **Evidence Drawer** opens to provide deep-dive details.
- **Contextual Association**: Explains why a commit is linked to a session (e.g., "overlapping files", "timestamp proximity") [scripts/harness-inspector/report-model.mjs:119-130]().
- **Deep Linking**: Generates a shareable URL that encodes the current selection state [scripts/harness-inspector/ui/workbench.js:111-120]().

### UI Entity Mapping
```mermaid
classDiagram
    class WorkbenchState {
        +String mode
        +String scope
        +Object selection
        +Map zoom
    }
    class UI_Components {
        +ScopePicker picker
        +ActivityChart svg
        +EvidenceDrawer drawer
        +SessionView modal
    }
    class Data_Entities {
        +HarnessInspectorReportV1 report
        +NormalizedToolActivityV1 toolActivity
        +FeatureTreeV1 featureTree
    }
    WorkbenchState --> UI_Components : drives
    Data_Entities --> UI_Components : populates
```
Sources: [scripts/harness-inspector/report-model.mjs:6-12](), [docs/specs/2026-08-13-inspector-contextual-commit-compaction.md:1-40](), [scripts/harness-inspector/ui/workbench.js:111-120]()

---

## Key Implementation Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `renderHarnessInspectorHtml` | `render-html.mjs` | Orchestrates the server-side/build-time generation of the HTML report, injecting JSON data and assets [scripts/harness-inspector/render-html.mjs:88-126](). |
| `buildCompressedTimelineScale` | `timeline-scale.mjs` | Calculates the mapping from wall-clock time to visual pixels, applying idle-time compression [scripts/harness-inspector/timeline-scale.mjs:1-22](). |
| `turnCoverageOf` | `workbench.js` | Normalizes dialogue turns, prompt counts, and observations into a single vocabulary for the UI [scripts/harness-inspector/ui/workbench.js:94-96](). |
| `projectToolActivity` | `report-model.mjs` | Normalizes raw tool events into `NormalizedToolActivityV1` for the activity chart [scripts/harness-inspector/report-model.mjs:134-165](). |
| `fillHtmlTemplate` | `render-html.mjs` | Replaces `{{BH_*}}` tokens in `workbench.html` with generated content [scripts/harness-inspector/render-html.mjs:12-28](). |

Sources: [scripts/harness-inspector/render-html.mjs:1-126](), [scripts/harness-inspector/timeline-scale.mjs:1-22](), [scripts/harness-inspector/ui/workbench.js:94-96](), [scripts/harness-inspector/report-model.mjs:134-165]()

---

# Page: Inspector Demo & Public Site

# Inspector Demo & Public Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [docs/blog/2026-08-14-harness-inspector.md](docs/blog/2026-08-14-harness-inspector.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-blog/2026-08-14-harness-inspector.md](docs/i18n/zh-Hans/docusaurus-plugin-content-blog/2026-08-14-harness-inspector.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-blog/authors.yml](docs/i18n/zh-Hans/docusaurus-plugin-content-blog/authors.yml)
- [docs/i18n/zh-Hans/docusaurus-theme-classic/navbar.json](docs/i18n/zh-Hans/docusaurus-theme-classic/navbar.json)
- [docs/scripts/sync-assets.mjs](docs/scripts/sync-assets.mjs)
- [docs/specs/2026-07-31-docs-seo-index-hygiene.md](docs/specs/2026-07-31-docs-seo-index-hygiene.md)
- [docs/specs/2026-08-13-inspector-trace-view.md](docs/specs/2026-08-13-inspector-trace-view.md)
- [docs/specs/2026-08-13-public-inspector-demo.md](docs/specs/2026-08-13-public-inspector-demo.md)
- [docs/src/css/custom.css](docs/src/css/custom.css)
- [docs/src/theme/Root.js](docs/src/theme/Root.js)
- [scripts/commit-session-link/tool-activity.mjs](scripts/commit-session-link/tool-activity.mjs)
- [scripts/harness-inspector/demo-report.mjs](scripts/harness-inspector/demo-report.mjs)
- [scripts/session-analysis/episode-contract.mjs](scripts/session-analysis/episode-contract.mjs)
- [scripts/session-analysis/tool-call-trace.mjs](scripts/session-analysis/tool-call-trace.mjs)
- [test/reporting/harness-inspector-demo.test.mjs](test/reporting/harness-inspector-demo.test.mjs)

</details>



The Inspector Demo and Public Site provide a deterministic, zero-configuration entry point for exploring the **Harness Inspector**. This infrastructure includes an in-memory report generator, a Docusaurus-based landing page, and a GitHub Pages deployment pipeline that hosts a live interactive workbench for community evaluation without requiring local environment access.

## Deterministic Demo Report (`demo-report.mjs`)

The demo report is generated by `scripts/harness-inspector/demo-report.mjs`. Unlike the standard CLI flow which scans local directories, this module constructs a `HarnessInspectorReportV1` object entirely in memory using hardcoded sample data [scripts/harness-inspector/demo-report.mjs:7-10]().

### Data Flow & Generation
The generation process mirrors the production pipeline but replaces I/O with static fixtures:
1.  **Mock Session Construction**: Creates a `projectSession` with a rich `toolCallTrace` [scripts/harness-inspector/demo-report.mjs:15-45]().
2.  **Feature Tree Injection**: Injects a sample Capability Tree (e.g., "Add search to blog") to demonstrate intent-to-output correlation [scripts/harness-inspector/demo-report.mjs:50-65]().
3.  **Commit Mapping**: Simulates Git history by linking specific OIDs to the session timeline [scripts/harness-inspector/demo-report.mjs:70-85]().
4.  **HTML Rendering**: The `renderHarnessInspectorDemoHtml` function wraps the resulting JSON in the self-contained workbench template [scripts/harness-inspector/demo-report.mjs:100-115]().

**Sources:** [scripts/harness-inspector/demo-report.mjs:7-115](), [test/reporting/harness-inspector-demo.test.mjs:5-25]()

## Public Landing Page & Workbench Integration

The public site is built with Docusaurus and hosted at `https://qoderai.github.io/better-harness/inspector/`.

### Architecture of the /inspector/ Route
The landing page at `docs/src/pages/inspector/` serves as a wrapper for the interactive workbench. It uses an `<iframe>` to embed the self-contained demo report, ensuring that the workbench's complex CSS and JS state management does not conflict with the Docusaurus theme [docs/docusaurus.config.js:126-131]().

### Asset Synchronization
A dedicated script, `docs/scripts/sync-assets.mjs`, handles the movement of repository-level assets into the Docusaurus static folder:
*   **Static Assets**: Copies diagrams like `agent-work-loop-en.svg` and `better-harness-architecture-en.svg` [docs/scripts/sync-assets.mjs:30-36]().
*   **Demo Generation**: Calls `renderHarnessInspectorDemoHtml` during the build process to write a fresh `index.html` into the `static/demo/harness-inspector/` directory [docs/scripts/sync-assets.mjs:57-59]().

### System-to-Code Map: Public Site Assets
| System Concept | Code Entity / Path |
| :--- | :--- |
| **Public Route** | `/inspector/` in `docs/docusaurus.config.js` |
| **Demo Generator** | `renderHarnessInspectorDemoHtml` in `demo-report.mjs` |
| **Sync Logic** | `syncAssets` in `docs/scripts/sync-assets.mjs` |
| **Static Output** | `docs/static/demo/harness-inspector/index.html` |

**Sources:** [docs/docusaurus.config.js:126-141](), [docs/scripts/sync-assets.mjs:9-62](), [docs/src/theme/Root.js:40-69]()

## SEO & Index Hygiene Strategy

To maintain high search engine quality, the project implements a strict "noindex" strategy for low-value or duplicate content pages, as defined in `docs/specs/2026-07-31-docs-seo-index-hygiene.md`.

### Implementation via `Root.js`
The `docs/src/theme/Root.js` component acts as a top-level wrapper that injects `<meta name="robots" content="noindex, follow">` tags based on the current route [docs/src/theme/Root.js:55-68]().

*   **Thin Routes**: Search, archive, and taxonomy pages (tags/authors) are marked `noindex` [docs/src/theme/Root.js:9-18]().
*   **Language Mismatch**: The `isUntranslatedBlogRoute` function detects if a `zh-Hans` blog post is falling back to English content. If it is not in the `TRANSLATED_ZH_BLOG_ROUTES` allowlist, it is hidden from search indexes [docs/src/theme/Root.js:26-38]().
*   **Demo Protection**: The generated demo report explicitly declares `noindex` to prevent sample data from polluting search results for the real tool [docs/specs/2026-07-31-docs-seo-index-hygiene.md:29-31]().

**Sources:** [docs/src/theme/Root.js:1-69](), [docs/specs/2026-07-31-docs-seo-index-hygiene.md:1-59](), [docs/docusaurus.config.js:65-85]()

## Deployment Pipeline

The site is deployed via GitHub Actions using the `.github/workflows/pages.yml` workflow.

### Workflow Stages
1.  **Build Job**: Runs on `ubuntu-latest`, checks out the code, and installs dependencies in the `docs/` directory [github/workflows/pages.yml:25-36]().
2.  **Asset Sync**: Executes `npm run build` which triggers the `sync-assets.mjs` script to generate the latest demo report [github/workflows/pages.yml:37-39]().
3.  **Artifact Upload**: Uses `actions/upload-pages-artifact` to capture the `docs/build` directory [github/workflows/pages.yml:41-43]().
4.  **Deployment Job**: Deploys the artifact to the `github-pages` environment [github/workflows/pages.yml:45-54]().

### Pipeline Visualization
```mermaid
graph TD
    subgraph "Repository Source"
        A["scripts/harness-inspector/demo-report.mjs"]
        B["assets/demo/*.html"]
    end

    subgraph "GitHub Actions (pages.yml)"
        C["npm ci (docs/)"] --> D["sync-assets.mjs"]
        D --> E["docusaurus build"]
        A -- "imported by" --> D
        B -- "copied by" --> D
    end

    subgraph "GitHub Pages"
        F["/better-harness/ (Home)"]
        G["/better-harness/inspector/ (Demo)"]
    end

    E --> F
    E --> G
```
**Sources:** [.github/workflows/pages.yml:1-53](), [docs/scripts/sync-assets.mjs:64-70]()

---

# Page: Scripts & CLI Capabilities

# Scripts & CLI Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/specs/2026-07-28-a04-agent-customize-help-only.md](docs/specs/2026-07-28-a04-agent-customize-help-only.md)
- [docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md](docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md)
- [package.json](package.json)
- [qwen-extension.json](qwen-extension.json)
- [roadmap.md](roadmap.md)
- [scripts/agent-customize/cli.mjs](scripts/agent-customize/cli.mjs)
- [scripts/better-harness-cli/cli.mjs](scripts/better-harness-cli/cli.mjs)
- [scripts/better-harness-cli/registry.mjs](scripts/better-harness-cli/registry.mjs)
- [scripts/coding-agent-practices/checkup/contract.mjs](scripts/coding-agent-practices/checkup/contract.mjs)
- [scripts/coding-agent-practices/checkup/plan.mjs](scripts/coding-agent-practices/checkup/plan.mjs)
- [scripts/coding-agent-practices/checkup/scan.mjs](scripts/coding-agent-practices/checkup/scan.mjs)
- [scripts/commit-session-link/session-view.mjs](scripts/commit-session-link/session-view.mjs)
- [scripts/session-analysis/analyzer.mjs](scripts/session-analysis/analyzer.mjs)
- [test/fixtures/scripts-refactor-contract/root-help.txt](test/fixtures/scripts-refactor-contract/root-help.txt)
- [test/fixtures/scripts-refactor-contract/session-help.txt](test/fixtures/scripts-refactor-contract/session-help.txt)

</details>



The `scripts/` directory serves as the executable engine of the Better Harness ecosystem. It houses atomic, business-named capability modules designed for automation, hook execution, and AI-driven workflows. The architecture follows a strict "thin facade" pattern, where the root entrypoint dispatches commands to specialized capability owners [docs/ARCHITECTURE.md:7-11]().

## Root CLI Facade

The primary entrypoint for all operations is `scripts/better-harness.mjs` (exposed via the `better-harness` bin [package.json:72-74]()). The CLI logic is centralized in `scripts/better-harness-cli/cli.mjs`, which manages a command registry and dispatches to specific capability modules [scripts/better-harness-cli/cli.mjs:7-14]().

### CLI Command Registry
Commands are classified into three audience tiers to ensure discoverability and safety [scripts/better-harness-cli/registry.mjs:6-13]():
*   **Workflow:** Primary commands for standard agent and developer loops (e.g., `report`, `doctor`) [scripts/better-harness-cli/cli.mjs:25-29]().
*   **Advanced:** Tools for deep analysis and specialized evidence collection (e.g., `session-analysis`, `inspector`) [scripts/better-harness-cli/cli.mjs:36-44]().
*   **Maintainer:** Infrastructure and diagnostics utilities (e.g., `core-change-watch`) [scripts/better-harness-cli/cli.mjs:46-49]().

| Feature | Description |
| :--- | :--- |
| **Machine-First Contracts** | Supports `--json` for machine-readable inventory and command contracts [scripts/better-harness-cli/cli.mjs:168-171](). |
| **Thin Dispatch** | The registry maps commands to specific script paths (e.g., `agent-customize/cli.mjs`) [scripts/better-harness-cli/registry.mjs:25-31](). |
| **Unified Help** | A central `usage` function provides grouped help based on the user's audience level [scripts/better-harness-cli/cli.mjs:112-142](). |

**Sources:** [scripts/better-harness-cli/cli.mjs:1-175](), [scripts/better-harness-cli/registry.mjs:1-200](), [package.json:72-74]()

---

## Capability Directory Structure

The `scripts/` layout is organized around business-named capabilities. Each capability is designed to be atomic and testable [docs/ARCHITECTURE.md:7]().

### Mapping Natural Language Intent to Code Entities

The following diagram illustrates how high-level user intents map to specific script modules and CLI commands.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        I1["'Analyze my session history'"]
        I2["'Open the provenance workbench'"]
        I3["'Inventory my agent skills'"]
        I4["'Check plugin status'"]
    end

    subgraph "Code Entity Space (scripts/)"
        C1["session-analysis.mjs"]
        C2["harness-inspector/cli.mjs"]
        C3["agent-customize/cli.mjs"]
        C4["plugin-lifecycle/command-manifest.mjs"]
    end

    subgraph "CLI Command (better-harness)"
        CMD1["session-analysis sessions"]
        CMD2["inspector render --open"]
        CMD3["agent-customize inventory"]
        CMD4["plugin status"]
    end

    I1 --> CMD1 --> C1
    I2 --> CMD2 --> C2
    I3 --> CMD3 --> C3
    I4 --> CMD4 --> C4
```
**Sources:** [scripts/better-harness-cli/registry.mjs:15-187](), [scripts/better-harness-cli/cli.mjs:52-65]()

---

## Major Capability Areas

The codebase is partitioned into four primary capability areas, each with its own lifecycle and internal logic.

### 5.1 Harness Analysis Capability
Located in `scripts/harness-analysis/`, this capability orchestrates the generation of Harness Reports. It manages evidence-bundle collection, report-run orchestration, and multi-format rendering including Qoder Canvas and portable HTML [package.json:83-84]().
*   **Key Entity:** `canvas-preview-server.mjs` serves local interactive visualizations [package.json:83-84]().
*   **For details, see [Harness Analysis Capability](#5.1).**

### 5.2 Session Analysis Capability
Located in `scripts/session-analysis/`, this capability provides platform adapters for Claude, Codex, Qoder, Cursor, Grok, and more [scripts/session-analysis/analyzer.mjs:30-32](). It processes raw session data into facts, facets, and insights.
*   **Key Entity:** `SessionAnalyzer` class in `analyzer.mjs` [scripts/session-analysis/analyzer.mjs:69-122]().
*   **Key Entity:** `usage-summary.mjs` provides model-evidence boundaries [scripts/better-harness-cli/registry.mjs:162-167]().
*   **For details, see [Session Analysis Capability](#5.2).**

### 5.3 Agent Customize & Coding-Agent Practices
These capabilities focus on the "Agent" dimension. They inventory configured assets (Skills, MCPs, hooks) and evaluate coding practices against baselines.
*   **Key Entity:** `agent-customize/cli.mjs` dispatches `inventory` and `manage` commands [scripts/agent-customize/cli.mjs:83-86]().
*   **Key Entity:** `coding-agent-practices/asset-baseline.mjs` for collecting lint and integrity evidence [scripts/better-harness-cli/registry.mjs:195-200]().
*   **For details, see [Agent Customize & Coding-Agent Practices](#5.3).**

### 5.4 Core Change Watch & Supporting Scripts
This area covers monitoring project drift and utility scripts for governance and packaging.
*   **Key Entity:** `scripts/harness-inspector/cli.mjs` relates Feature Trees to sessions and commits [scripts/better-harness-cli/registry.mjs:101-115]().
*   **Key Entity:** `scripts/npm-package/` handles bundle creation and verification [package.json:76-80]().
*   **For details, see [Core Change Watch, Dependency Governance & Supporting Scripts](#5.4).**

---

## Communication & Composition

Capabilities communicate through public surfaces and normalized data models, such as the `NormalizedToolActivityV1` or the `SessionAnalyzer` interface.

**Capability Interaction Flow**
```mermaid
flowchart LR
    subgraph "Root Facade"
        BH["better-harness.mjs"]
        REG["registry.mjs"]
    end

    subgraph "Harness Inspector"
        HI_CLI["inspector/cli.mjs"]
        HI_CORR["commit-session-link/correlate.mjs"]
    end

    subgraph "Session Analysis"
        SA_CORE["analyzer.mjs"]
        SA_NORM["session-view.mjs"]
    end

    BH --> REG
    REG -- "dispatches" --> HI_CLI
    HI_CLI -- "links" --> HI_CORR
    HI_CORR -- "uses" --> SA_CORE
    SA_CORE -- "normalizes via" --> SA_NORM
```
**Sources:** [scripts/better-harness-cli/registry.mjs:1-15](), [scripts/session-analysis/analyzer.mjs:95-104](), [scripts/commit-session-link/session-view.mjs:137-174]()

---

## Stability & Refactoring Rules

The `scripts/` directory is governed by strict characterization tests. Changes to the CLI must be validated against expected help output and command routing to ensure existing automation does not break [CONTRIBUTING.md:98-103]().

*   **Version Gate:** The CLI reports the version from `package.json` [scripts/better-harness-cli/cli.mjs:99-106]().
*   **Schema Integrity:** The CLI can emit an `OpenCLI` schema for machine validation [scripts/better-harness-cli/cli.mjs:171]().

**Sources:** [scripts/better-harness-cli/cli.mjs:99-171](), [CONTRIBUTING.md:93-109](), [CHANGELOG.md:115-125]()

---

# Page: Harness Analysis Capability

# Harness Analysis Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-codex-report-actions.md](docs/specs/2026-07-28-codex-report-actions.md)
- [docs/specs/2026-07-30-html-finding-fix-callback.md](docs/specs/2026-07-30-html-finding-fix-callback.md)
- [docs/specs/2026-07-30-project-output-home-resolution.md](docs/specs/2026-07-30-project-output-home-resolution.md)
- [docs/specs/2026-08-01-html-finding-fix-recording.md](docs/specs/2026-08-01-html-finding-fix-recording.md)
- [docs/specs/2026-08-01-html-usage-activity-date-alignment.md](docs/specs/2026-08-01-html-usage-activity-date-alignment.md)
- [docs/specs/2026-08-01-lc05-native-learning-candidate-mining.md](docs/specs/2026-08-01-lc05-native-learning-candidate-mining.md)
- [docs/specs/2026-08-01-native-learning-review-determinism-fix.md](docs/specs/2026-08-01-native-learning-review-determinism-fix.md)
- [docs/specs/2026-08-01-root-cli-machine-failure-contract.md](docs/specs/2026-08-01-root-cli-machine-failure-contract.md)
- [docs/specs/2026-08-02-harness-component-snapshot-v1.md](docs/specs/2026-08-02-harness-component-snapshot-v1.md)
- [docs/specs/2026-08-10-harness-run-checkpoints.md](docs/specs/2026-08-10-harness-run-checkpoints.md)
- [docs/specs/2026-08-11-codex-long-session-tool-traces.md](docs/specs/2026-08-11-codex-long-session-tool-traces.md)
- [scripts/agent-customize/inventory.mjs](scripts/agent-customize/inventory.mjs)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/learning-loop-candidates.mjs](scripts/harness-analysis/learning-loop-candidates.mjs)
- [scripts/harness-analysis/learning-loop-review-packet.mjs](scripts/harness-analysis/learning-loop-review-packet.mjs)
- [scripts/harness-analysis/record-fix-output.mjs](scripts/harness-analysis/record-fix-output.mjs)
- [scripts/harness-analysis/renderers/html-interactions.mjs](scripts/harness-analysis/renderers/html-interactions.mjs)
- [scripts/harness-analysis/renderers/html.mjs](scripts/harness-analysis/renderers/html.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/harness-component-snapshot/README.md](scripts/harness-component-snapshot/README.md)
- [scripts/harness-component-snapshot/cli.mjs](scripts/harness-component-snapshot/cli.mjs)
- [scripts/harness-component-snapshot/contract.mjs](scripts/harness-component-snapshot/contract.mjs)
- [scripts/harness-component-snapshot/diff.mjs](scripts/harness-component-snapshot/diff.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)
- [skills/better-harness/references/finding-bound-fix.md](skills/better-harness/references/finding-bound-fix.md)
- [templates/reporting/html-visual.md](templates/reporting/html-visual.md)

</details>



The **Harness Analysis Capability** provides the core orchestration for evaluating AI agent effectiveness. It manages the lifecycle of a "Task Episode" evaluation, from freezing environmental evidence to rendering multi-modal reports (HTML, Markdown, and Qoder Canvas). It ensures report-source integrity, identifies learning-loop candidates, and provides local preview servers for rich visual artifacts.

## Orchestration Logic

The analysis capability is orchestrated through `scripts/harness-analysis/`, which serves as the execution engine for the `/better-harness` workflow.

### Report Run Orchestration
The primary entry point for a report run is managed by `report-run.mjs`. It coordinates the three-agent evidence passes and reconciles their findings into a final score.

1.  **Scope Resolution**: Identifies the project root and the host-specific report directory (e.g., `.qoder/better-harness` or `.cursor/better-harness`) [scripts/harness-analysis/report-run.mjs:128-132]().
2.  **Evidence Collection**: Triggers `createTaskLoopSourceFromSessions` to freeze interaction history and project inventory [scripts/harness-analysis/report-run.mjs:164-177]().
3.  **Task Loop Reporting**: Executes `projectTaskLoopReportFacts` to derive dimension scores, severities, and fluency levels [scripts/harness-analysis/report-run.mjs:178-185]().
4.  **Integrity Chain**: Validates the `report-source` before rendering to ensure evidence consistency [scripts/harness-analysis/report-run.mjs:186-188]().

### Task Episode Data Flow
The following diagram maps the natural language concept of an "Evaluation" to the code entities that process it.

**Diagram: Task Episode Processing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Work Loop"]
        B["Evidence Bundle"]
        C["Findings & Scores"]
    end

    subgraph "Code Entity Space"
        A1["scripts/harness-analysis/report-run.mjs"]
        B1["scripts/harness-analysis/task-loop-source.mjs"]
        C1["scripts/harness-analysis/task-loop-report.mjs"]
        D1["findings.json"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> B1
    B1 --> C1
    C1 --> D1
```
**Sources:** [scripts/harness-analysis/report-run.mjs:17-18](), [scripts/harness-analysis/task-loop-report.mjs:17-28](), [scripts/harness-analysis/task-loop-source.mjs:90-117]()

---

## Evidence Bundle & Learning Capture

The **Evidence Bundle** is a point-in-time snapshot of the environment used to ground agent analysis.

*   **Evidence Brief**: A summarized "envelope" formatted by `formatHarnessEvidence` for LLM consumption, reducing token overhead while maintaining traceability [scripts/harness-analysis/report-run.mjs:15](), [scripts/harness-analysis/report-run.mjs:192-194]().
*   **Learning Capture**: The `learning-loop-candidates.mjs` module mines Task Episodes for recurring patterns like `recurring-correction` or `stale-or-conflicting-asset` [scripts/harness-analysis/learning-loop-candidates.mjs:29-46]().
*   **Native Learning Review**: Deterministically prepares privacy-safe `NativeLearningReviewPacket` objects for human or AI review, ensuring no raw transcripts are exposed [scripts/harness-analysis/learning-loop-review-packet.mjs:3-10]().

**Sources:** [scripts/harness-analysis/learning-loop-candidates.mjs:29-46](), [scripts/harness-analysis/learning-loop-review-packet.mjs:3-10](), [scripts/harness-analysis/task-loop-source.mjs:56-58]()

---

## Renderers & Output Modes

The capability supports multiple rendering routes based on the host and user preference.

| Renderer | Output Artifacts | Primary Host | Purpose |
| :--- | :--- | :--- | :--- |
| **HTML** | `report.html` | Codex / Claude | Portable, self-contained visual report [templates/reporting/html-visual.md:1-5](). |
| **Markdown** | `report.md` | All | Terminal-friendly, searchable text [scripts/harness-analysis/renderers/markdown.mjs](). |
| **Qoder Canvas** | `canvas.json` | Qoder / Cursor | Interactive dashboard for Canvas-capable hosts [scripts/harness-analysis/report-run.mjs:135-156](). |

### HTML Interaction & Fix Recording
The HTML renderer provides interactive features for addressing findings directly from the report.

*   **AI Fix Recording**: `record-fix-output.mjs` allows recording verified output and AI-authored `assignmentSummary` back into the `findings.json` [scripts/harness-analysis/record-fix-output.mjs:27-30]().
*   **Locking Mechanism**: Uses an atomic file lock (`acquireLock`) to prevent concurrent writes to findings during fix recording [scripts/harness-analysis/record-fix-output.mjs:57-77]().
*   **Interaction Data**: `buildHtmlInteractionData` projects finding IDs and `aiFixPrompt` strings into the HTML runtime [scripts/harness-analysis/renderers/html.mjs:76-83]().

**Sources:** [scripts/harness-analysis/renderers/html.mjs:76-112](), [scripts/harness-analysis/record-fix-output.mjs:27-123](), [templates/reporting/html-visual.md:37-47]()

---

## Report Integrity & Checkpoints

### Harness Run Checkpoints
Checkpoints serve as sealed, local state anchors for completed runs, allowing later analysis to load prior context without changing project files [docs/specs/2026-08-10-harness-run-checkpoints.md:8-14]().

*   **Immutable Envelope**: `HarnessCheckpointV1` records topology-root, platform provenance, and artifact digests [docs/specs/2026-08-10-harness-run-checkpoints.md:93-101]().
*   **Integrity Chain**: The `report-source` includes an `integrity` field to detect drift between evidence collection and final reporting [scripts/harness-analysis/report-source.mjs]().

### Canvas Replacement
When updating interactive Canvas artifacts, the system uses `replaceCanvasAtomically` to prevent file corruption, employing a temporary staging directory and rollback logic [scripts/harness-analysis/report-run.mjs:78-107]().

**Diagram: Report Rendering & Integrity**
```mermaid
graph LR
    subgraph "Storage"
        F["findings.json"]
        C["HarnessCheckpointV1"]
    end

    subgraph "Renderers"
        HR["scripts/harness-analysis/renderers/html.mjs"]
        MR["scripts/harness-analysis/renderers/markdown.mjs"]
    end

    subgraph "Update Logic"
        RF["scripts/harness-analysis/record-fix-output.mjs"]
    end

    F --> HR
    F --> MR
    HR -.-> RF
    RF --> F
    F -.-> C
```
**Sources:** [scripts/harness-analysis/record-fix-output.mjs:160-180](), [scripts/harness-analysis/report-run.mjs:78-107](), [docs/specs/2026-08-10-harness-run-checkpoints.md:93-101]()

---

## Key Functions & Classes

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `analyzeHarnessEvidence` | [scripts/harness-analysis/report-run.mjs:127-200]() | Orchestrates the full analysis pipeline from workspace to evidence brief. |
| `createTaskLoopSourceFromSessions` | [scripts/harness-analysis/task-loop-source.mjs:220-350]() | Normalizes session history and project inventory into a `report-source` candidate. |
| `buildNativeLearningReviewPacket` | [scripts/harness-analysis/learning-loop-review-packet.mjs:240-300]() | Generates privacy-safe packets for mining recurring corrections. |
| `recordFixOutput` | [scripts/harness-analysis/record-fix-output.mjs:200-280]() | Updates a specific finding in `findings.json` with new output and reviews. |
| `buildHtmlReportActions` | [scripts/harness-analysis/renderers/html.mjs:95-112]() | Resolves the relative report route and finding-level revision metadata for HTML interactions. |

**Sources:** [scripts/harness-analysis/report-run.mjs:127-200](), [scripts/harness-analysis/task-loop-source.mjs:90-117](), [scripts/harness-analysis/record-fix-output.mjs:27-46](), [scripts/harness-analysis/renderers/html.mjs:95-112]()

---

# Page: Session Analysis Capability

# Session Analysis Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/concepts/harness-inspector.md](docs/docs/concepts/harness-inspector.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md)
- [docs/specs/2026-07-31-preserve-frozen-session-workspace-binding.md](docs/specs/2026-07-31-preserve-frozen-session-workspace-binding.md)
- [docs/specs/2026-08-01-41-claude-transcript-dir-dot-slug.md](docs/specs/2026-08-01-41-claude-transcript-dir-dot-slug.md)
- [docs/specs/2026-08-02-grok-host-adapter.md](docs/specs/2026-08-02-grok-host-adapter.md)
- [docs/specs/2026-08-04-async-report-validation-reads.md](docs/specs/2026-08-04-async-report-validation-reads.md)
- [docs/specs/2026-08-10-73-claude-transcript-dir-underscore-slug.md](docs/specs/2026-08-10-73-claude-transcript-dir-underscore-slug.md)
- [docs/specs/2026-08-13-inspector-trace-view.md](docs/specs/2026-08-13-inspector-trace-view.md)
- [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md](docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md)
- [docs/specs/2026-08-14-inspector-zero-argument-quickstart.md](docs/specs/2026-08-14-inspector-zero-argument-quickstart.md)
- [docs/src/pages/inspector/inspector.module.css](docs/src/pages/inspector/inspector.module.css)
- [references/agent-customize/platforms/qwen.md](references/agent-customize/platforms/qwen.md)
- [scripts/agent-customize/providers/grok.mjs](scripts/agent-customize/providers/grok.mjs)
- [scripts/agent-customize/providers/qwen.mjs](scripts/agent-customize/providers/qwen.mjs)
- [scripts/commit-session-link/git-facts.mjs](scripts/commit-session-link/git-facts.mjs)
- [scripts/commit-session-link/tool-activity.mjs](scripts/commit-session-link/tool-activity.mjs)
- [scripts/harness-analysis/render-report.mjs](scripts/harness-analysis/render-report.mjs)
- [scripts/harness-inspector/cli.mjs](scripts/harness-inspector/cli.mjs)
- [scripts/session-analysis/episode-contract.mjs](scripts/session-analysis/episode-contract.mjs)
- [scripts/session-analysis/fs.mjs](scripts/session-analysis/fs.mjs)
- [scripts/session-analysis/platforms/claude.mjs](scripts/session-analysis/platforms/claude.mjs)
- [scripts/session-analysis/platforms/codex.mjs](scripts/session-analysis/platforms/codex.mjs)
- [scripts/session-analysis/platforms/copilot.mjs](scripts/session-analysis/platforms/copilot.mjs)
- [scripts/session-analysis/platforms/cursor.mjs](scripts/session-analysis/platforms/cursor.mjs)
- [scripts/session-analysis/platforms/grok.mjs](scripts/session-analysis/platforms/grok.mjs)
- [scripts/session-analysis/platforms/pi.mjs](scripts/session-analysis/platforms/pi.mjs)
- [scripts/session-analysis/platforms/qoder.mjs](scripts/session-analysis/platforms/qoder.mjs)
- [scripts/session-analysis/platforms/qwen.mjs](scripts/session-analysis/platforms/qwen.mjs)
- [scripts/session-analysis/provider-runner.mjs](scripts/session-analysis/provider-runner.mjs)
- [scripts/session-analysis/session-population.mjs](scripts/session-analysis/session-population.mjs)
- [scripts/session-analysis/tool-call-trace.mjs](scripts/session-analysis/tool-call-trace.mjs)
- [test/cli/better-harness-cli.test.mjs](test/cli/better-harness-cli.test.mjs)

</details>



The **Session Analysis Capability** provides a provider-neutral pipeline for discovering, normalizing, and analyzing agent activity across multiple AI development hosts. It transforms raw, host-specific transcripts and audit logs into a structured **Task Episode** contract, enabling the Better Harness to evaluate agent behavior, tool usage efficiency, and lifecycle dimensions.

## Architecture & Data Flow

The session analysis system follows a multi-stage pipeline that bridges the gap between raw host data ("Natural Language Space") and structured evidence ("Code Entity Space").

### Session Normalization Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space (Host Files)"
        A1["~/.claude/projects/*.jsonl"] -- "Claude Provider" --> B
        A2["chats/*/meta.json + transcripts"] -- "Cursor Provider" --> B
        A3["Qoder/Codex SQLite/JSON"] -- "Legacy Providers" --> B
        A4["~/.grok/config.toml + logs"] -- "Grok Provider" --> B
        A5["Qwen-Agent .jsonl"] -- "Qwen Provider" --> B
    end

    subgraph "scripts/session-analysis/ (Code Entity Space)"
        B["SessionAnalyzer.mjs"] --> C["NormalizedToolActivityV1"]
        C --> D["Fact/Facet/Insight Pipeline"]
        D --> E["Session Core Facts (Schema 3)"]
    end

    subgraph "Harness Analysis"
        E --> F["Evidence Bundle"]
        F --> G["Report Rendering"]
    end
```
**Sources:** [scripts/session-analysis/analyzer.mjs:7-10](), [scripts/session-analysis/episode-contract.mjs:10-12](), [scripts/session-analysis/platforms/grok.mjs:1-15]()

## Platform Adapters

The capability supports a wide matrix of hosts through dedicated adapter modules in `scripts/session-analysis/platforms/`. Each adapter handles workspace matching, session discovery, and mapping lifecycle events into a neutral format.

| Provider | Source Data | Key Mapping Logic |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/projects` JSONL | Expands `tool_use` and `tool_result` into distinct invocation IDs. [scripts/session-analysis/platforms/claude.mjs:1-50]() |
| **Cursor** | `chats/*/meta.json` + transcripts | Joins chat metadata with audit records; maps camel-case lifecycle events. [scripts/session-analysis/platforms/cursor.mjs:1-40]() |
| **Qoder** | SQLite / Local JSON | Canonical host; provides full metadata and tool traceability. [scripts/session-analysis/platforms/qoder.mjs:46-60]() |
| **Grok** | `~/.grok` and `.agents` | Scans TOML for plugins and MCP servers; maps shell/tool logs. [scripts/agent-customize/providers/grok.mjs:31-43]() |
| **Qwen** | Workspace slugs in `.jsonl` | Matches sanitized CWD slugs; extracts `usageMetadata` for tokens. [scripts/session-analysis/platforms/qwen.mjs:35-43]() |
| **Kimi / Pi / Copilot** | Local transcripts/logs | Provider-specific discovery of local interaction history. [scripts/session-analysis/index.mjs:18-20]() |

### Workspace Matching
Adapters use `classifyWorkspaceCwd` to determine if a session belongs to the current project. This handles cross-platform path differences, such as Qoder's Windows slug variants [scripts/session-analysis/platforms/qoder.mjs:66-76]() and Qwen's alphanumeric sanitization [scripts/session-analysis/platforms/qwen.mjs:35-43]().

**Sources:** [scripts/session-analysis/workspace-match.mjs:22-25](), [scripts/session-analysis/provider-runner.mjs:34-43]()

## The Episode Contract & Tool Traces

The core output of this capability is the **Session Core Facts** (Schema 3) and the **NormalizedToolActivityV1** trace.

### Normalized Tool Activity
Tool calls are classified into families to enable cross-platform comparison:
*   **Edit:** Tools like `Edit`, `Write`, or `apply_patch` [scripts/session-analysis/episode-contract.mjs:14-22]().
*   **Validation:** Commands matching patterns like `npm test`, `vitest`, or `pytest` [scripts/session-analysis/episode-contract.mjs:31-46]().
*   **Shell:** Generic terminal execution.

### Wall-Clock Trace Calculation
The `lifecycleDurationObservation` function correlates `request` and `result` events to determine actual tool latency. It exports `startedAt` and `durationMs`, ensuring that plotting a time axis uses the start of the call rather than the completion timestamp [scripts/session-analysis/episode-contract.mjs:59-82]().

```mermaid
sequenceDiagram
    participant H as Host (Claude/Grok/Qwen)
    participant P as Platform Adapter
    participant N as Normalizer
    participant F as Fact Generator

    H->>P: Raw Events (tool_use, shell_exec)
    P->>N: eventEvidenceRefs()
    N->>F: lifecycleDurationObservation()
    Note over F: Scrub PII & Secrets
    F->>F: buildEpisodeFactsPack()
    F-->>Evidence Bundle: Session Core Facts (Schema 3)
```
**Sources:** [scripts/session-analysis/episode-contract.mjs:8-12](), [scripts/session-analysis/episode-contract.mjs:59-75]()

## Privacy and Text Handling

To ensure privacy, the pipeline enforces strict boundaries:
1.  **Redaction:** Raw tool payloads and hidden reasoning are not persisted in the facts envelope [docs/docs/concepts/harness-inspector.md:30-33]().
2.  **User Text:** `includeUserText` flags in the analyzer control whether prompt content is retained [scripts/session-analysis/platforms/qwen.mjs:127-129]().
3.  **Harness Isolation:** Events targeting `.qoder/better-harness` or scratch findings files are excluded from "Edit" counts to avoid self-referential noise [scripts/session-analysis/episode-contract.mjs:95-99]().

**Sources:** [scripts/session-analysis/episode-contract.mjs:126-134](), [docs/docs/concepts/harness-inspector.md:30-33]()

## CLI Commands

The `scripts/session-analysis/` capability is exposed via the `better-harness` CLI.

| Command | Description |
| :--- | :--- |
| `events` | Lists normalized tool calls, shell executions, and user prompts. |
| `facts` | Generates the privacy-safe `session-core-facts` envelope for a run. |
| `usage-summary` | Aggregates tokens (input/output/cache) and tool counts. |
| `inspector` | Launches the Harness Inspector workbench for session/commit correlation. |

**Usage Example:**
```bash
# Analyze Grok sessions in the current workspace
node scripts/better-harness.mjs session-analysis facts --platform grok --workspace .
```
**Sources:** [scripts/session-analysis/cli.mjs:8-15](), [scripts/harness-inspector/cli.mjs:29-32]()

## Session-Commit Correlation

The `Commit-Session Correlation Engine` (`scripts/commit-session-link/`) links session activity to Git history.
*   **Explicit Links:** Uses `Harness-Session` or `Entire-Checkpoint` trailers in commit messages [scripts/commit-session-link/git-facts.mjs:5-6]().
*   **Observed Links:** Matches based on exact repository-relative path overlap and temporal proximity [docs/docs/concepts/harness-inspector.md:59-62]().
*   **Confidence Ranking:** Relationships are labeled as `Explicit`, `Observed same-path`, `Candidate`, or `Contextual` [docs/docs/concepts/harness-inspector.md:55-65]().

**Sources:** [scripts/commit-session-link/git-facts.mjs:94-108](), [docs/docs/concepts/harness-inspector.md:55-65]()

---

# Page: Agent Customize & Coding-Agent Practices

# Agent Customize & Coding-Agent Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-a04-agent-customize-help-only.md](docs/specs/2026-07-28-a04-agent-customize-help-only.md)
- [docs/specs/2026-07-30-kimi-host-support.md](docs/specs/2026-07-30-kimi-host-support.md)
- [docs/specs/2026-07-30-u-01-cursor-plugin-id-matching.md](docs/specs/2026-07-30-u-01-cursor-plugin-id-matching.md)
- [docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md](docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md)
- [docs/specs/2026-08-01-42-claude-config-root-asset-inventory.md](docs/specs/2026-08-01-42-claude-config-root-asset-inventory.md)
- [roadmap.md](roadmap.md)
- [scripts/agent-customize/cli.mjs](scripts/agent-customize/cli.mjs)
- [scripts/agent-customize/core/items.mjs](scripts/agent-customize/core/items.mjs)
- [scripts/agent-customize/providers/claude.mjs](scripts/agent-customize/providers/claude.mjs)
- [scripts/agent-customize/providers/codex.mjs](scripts/agent-customize/providers/codex.mjs)
- [scripts/agent-customize/providers/copilot.mjs](scripts/agent-customize/providers/copilot.mjs)
- [scripts/agent-customize/providers/cursor.mjs](scripts/agent-customize/providers/cursor.mjs)
- [scripts/agent-customize/providers/index.mjs](scripts/agent-customize/providers/index.mjs)
- [scripts/agent-customize/providers/pi.mjs](scripts/agent-customize/providers/pi.mjs)
- [scripts/agent-customize/providers/qoder.mjs](scripts/agent-customize/providers/qoder.mjs)
- [scripts/agent-customize/providers/workbuddy.mjs](scripts/agent-customize/providers/workbuddy.mjs)
- [scripts/agent-customize/storage.mjs](scripts/agent-customize/storage.mjs)
- [scripts/agent-lint/cli.mjs](scripts/agent-lint/cli.mjs)
- [scripts/agent-lint/index.mjs](scripts/agent-lint/index.mjs)
- [scripts/coding-agent-practices/checkup/contract.mjs](scripts/coding-agent-practices/checkup/contract.mjs)
- [scripts/coding-agent-practices/checkup/plan.mjs](scripts/coding-agent-practices/checkup/plan.mjs)
- [scripts/coding-agent-practices/checkup/scan.mjs](scripts/coding-agent-practices/checkup/scan.mjs)
- [scripts/harness-analysis/evidence-bundle/agent-customize.mjs](scripts/harness-analysis/evidence-bundle/agent-customize.mjs)
- [scripts/harness-analysis/evidence-bundle/contract.mjs](scripts/harness-analysis/evidence-bundle/contract.mjs)
- [scripts/session-analysis/platforms/kimi.mjs](scripts/session-analysis/platforms/kimi.mjs)

</details>



The **Agent Customize** and **Coding-Agent Practices** capabilities manage the "Agent Customize" (Agent 3) lane of the Better Harness evidence loop. These modules inventory, validate, and baseline the configured assets—such as instructions, skills, hooks, and MCP servers—that define an agent's runtime behavior on a specific host.

## Overview and Purpose

The primary goal of these scripts is to provide a deterministic inventory of how an AI agent has been customized for a specific project and host platform (Claude Code, Codex, Qoder, Cursor, Kimi, etc.) [scripts/agent-customize/cli.mjs:25-27](). By analyzing these assets, the harness can evaluate if the agent is operating under the correct project policies and if its local capabilities (Skills/Hooks) are synchronized with the repository's requirements.

### Key Responsibilities
*   **Inventory Collection**: Discovering configured assets across user, project, and plugin scopes [scripts/agent-customize/core/items.mjs:169-182]().
*   **Integrity Checks**: Ensuring that instructions and skills are not stale and follow repository-specific "traps" or patterns [scripts/agent-lint/index.mjs:53-56]().
*   **Privacy Preservation**: Extracting metadata (commands, URLs, environment keys) while strictly redacting secrets, tokens, and credentials [docs/specs/2026-07-30-kimi-host-support.md:73-76]().
*   **Baseline Management**: Creating a "known-good" snapshot of agent configuration to detect drift or unauthorized changes [scripts/agent-customize/agent-customize.mjs:7-22]().

---

## Agent Customize Architecture

The system uses a provider-based architecture to abstract the differences between AI host platforms. Each provider implements a read-only collector that feeds into a standardized inventory envelope.

### Data Flow: Asset Inventory

This diagram illustrates how platform-specific data is normalized into the `agentCustomize` evidence lane.

```mermaid
graph TD
    subgraph "Host Platforms"
        Claude["Claude Code"]
        Codex["Codex Desktop"]
        Qoder["Qoder AI"]
        Cursor["Cursor"]
        Kimi["Kimi Code"]
    end

    subgraph "scripts/agent-customize/"
        CLI["cli.mjs"]
        Providers["providers/index.mjs"]
        ClaudeProv["providers/claude.mjs"]
        CursorProv["providers/cursor.mjs"]
        KimiProv["providers/kimi.mjs"]
        CoreItems["core/items.mjs"]
    end

    Claude --> ClaudeProv
    Codex --> Providers
    Qoder --> Providers
    Cursor --> CursorProv
    Kimi --> KimiProv
    
    ClaudeProv --> CoreItems
    CursorProv --> CoreItems
    KimiProv --> CoreItems
    Providers --> CoreItems
    
    CoreItems --> CLI
    CLI -- "Standardized JSON" --> Bundle["Evidence Bundle"]
```
**Sources:** [scripts/agent-customize/cli.mjs:87-94](), [scripts/agent-customize/providers/index.mjs:13-24](), [scripts/agent-customize/core/items.mjs:1-10]()

### Provider Implementation (Claude & Kimi Examples)
Host providers demonstrate specialized discovery logic:
*   **Claude Code**: Recognizes a hierarchy of instruction files: `CLAUDE.md`, `.claude/CLAUDE.md`, and `.claude/rules/**/*.md` [scripts/agent-customize/providers/claude.mjs:160-191]().
*   **Kimi Code**: Resolves workspace-to-directory mapping through `workspaces.json` and inventories managed plugins under `~/.kimi-code/plugins/managed/` [docs/specs/2026-07-30-kimi-host-support.md:35-40](), [docs/specs/2026-07-30-kimi-host-support.md:61-65]().
*   **Cursor**: Accesses the local SQLite state database to read installed plugin states and project-specific MCP settings [scripts/agent-customize/providers/cursor.mjs:32-33]().

---

## Coding-Agent Practices

The `scripts/coding-agent-practices/` module focuses on the qualitative assessment of agent instructions and the "Software Fluency" of the agent's configuration.

### Instruction Quality Anchors
The `agent-lint` capability evaluates `AGENTS.md` or platform-specific instruction files against patterns that detect risk, project facts, and decision rules [scripts/agent-lint/index.mjs:53-56]().

| Category | Pattern Type | Code Identifier |
| :--- | :--- | :--- |
| **Verification** | Test/Build commands | `VERIFICATION_PATTERN` |
| **Risk Boundary** | Secrets/Permissions | `RISK_PATTERN` |
| **Project Facts** | Runtime/Architecture | `PROJECT_FACT_PATTERN` |
| **Decision Rules** | Ask/Plan/Review gates | `DECISION_RULE_PATTERN` |

**Sources:** [scripts/agent-lint/index.mjs:53-56]()

### Mapping System Names to Code Entities

This diagram bridges the high-level concepts of "Agent Practices" to the specific scripts and files that implement them.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Practice["Agent Practices"]
        InventoryDef["Asset Inventory"]
        BaselineDef["Asset Baseline"]
        ReviewDef["Instruction Review"]
    end

    subgraph "Code Entity Space"
        PracticesDir["scripts/coding-agent-practices/"]
        CLI_MJS["scripts/agent-customize/cli.mjs"]
        CollectInv["collectAgentCustomizeInventory"]
        AssetBase["collectAssetBaseline"]
        AgentLint["scripts/agent-lint/index.mjs"]
    end

    Practice --> PracticesDir
    InventoryDef --> CLI_MJS
    InventoryDef --> CollectInv
    BaselineDef --> AssetBase
    ReviewDef --> AgentLint
```
**Sources:** [scripts/agent-customize/cli.mjs:11-12](), [scripts/agent-customize/agent-customize.mjs:7-12](), [scripts/agent-lint/index.mjs:4-9]()

---

## Key CLI Operations

### Inventory Discovery
The `inventory` command performs a deep scan of the host environment. It is designed to be safe, exiting early if only help is requested to avoid unnecessary file/cache access.
*   **Command**: `better-harness agent-customize inventory --provider <name>` [scripts/agent-customize/cli.mjs:22-23]()
*   **Privacy Gate**: The CLI ensures that `--help` or `-h` returns before reading `HOME`, workspace, or SQLite caches [scripts/agent-customize/cli.mjs:79-82](), [docs/specs/2026-07-28-a04-agent-customize-help-only.md:28-30]().

### Asset Baselining
The `asset-baseline` logic creates a persistent record of the current agent configuration.
*   **Function**: `collectAssetBaseline` in `scripts/coding-agent-practices/asset-baseline.mjs` [scripts/agent-customize/agent-customize.mjs:1-12]()
*   **Integration**: This baseline is used by the evidence bundle to populate the `agentCustomize` lane [scripts/agent-customize/agent-customize.mjs:7-22]().

### Checkup & Evaluation
The `checkup` and `asset-eval` capabilities analyze the discovered assets. They check for:
1.  **Instruction Completeness**: Are risk boundaries defined in the markdown files? [scripts/agent-lint/index.mjs:54-56]()
2.  **Skill Discovery**: Are repository skills (detected via `SKILL.md`) correctly registered? [scripts/agent-customize/core/items.mjs:169-176]()
3.  **Hook Safety**: Are hooks configured with appropriate timeouts and sanitized commands? [scripts/agent-customize/providers/claude.mjs:32-36]()

---

## Implementation Details

### The Item Normalization Contract
All providers use `scripts/agent-customize/core/items.mjs` to ensure consistent data shapes:
*   **Markdown Parsing**: `readMarkdownName` and `parseFrontmatter` extract metadata from instruction files [scripts/agent-customize/core/items.mjs:75-111]().
*   **Path Confinement**: `pathInsideRoot` ensures that inventoried assets (like skills) do not escape their designated scopes via symlinks [scripts/agent-customize/core/items.mjs:149-167]().
*   **Precedence Sorting**: `sortRules` applies a deterministic order to agent instructions (e.g., `design-md-contract` takes precedence over general rules) [scripts/agent-customize/core/items.mjs:17-30]().

**Sources:**
*   `scripts/agent-customize/cli.mjs`
*   `scripts/agent-customize/core/items.mjs`
*   `scripts/agent-lint/index.mjs`
*   `docs/specs/2026-07-30-kimi-host-support.md`
*   `docs/specs/2026-07-28-a04-agent-customize-help-only.md`

---

# Page: Core Change Watch, Dependency Governance & Supporting Scripts

# Core Change Watch, Dependency Governance & Supporting Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/specs/2026-07-25-monorepo-workspace-support.md](docs/specs/2026-07-25-monorepo-workspace-support.md)
- [docs/specs/2026-07-31-security-reliability-boundaries.md](docs/specs/2026-07-31-security-reliability-boundaries.md)
- [docs/specs/2026-07-31-windows-file-identity.md](docs/specs/2026-07-31-windows-file-identity.md)
- [docs/specs/2026-08-02-contained-structural-symlinks.md](docs/specs/2026-08-02-contained-structural-symlinks.md)
- [docs/specs/2026-08-02-harness-component-snapshot-v1.md](docs/specs/2026-08-02-harness-component-snapshot-v1.md)
- [scripts/agent-customize/inventory.mjs](scripts/agent-customize/inventory.mjs)
- [scripts/agent-guardrails/secret-scan.mjs](scripts/agent-guardrails/secret-scan.mjs)
- [scripts/coding-agent-practices/checkup/apply.mjs](scripts/coding-agent-practices/checkup/apply.mjs)
- [scripts/core-change-watch/change-drift.mjs](scripts/core-change-watch/change-drift.mjs)
- [scripts/core-change-watch/core-candidates.mjs](scripts/core-change-watch/core-candidates.mjs)
- [scripts/core-change-watch/diff-impact.mjs](scripts/core-change-watch/diff-impact.mjs)
- [scripts/core-change-watch/evidence-pack.mjs](scripts/core-change-watch/evidence-pack.mjs)
- [scripts/core-change-watch/git-history-profile.mjs](scripts/core-change-watch/git-history-profile.mjs)
- [scripts/core-change-watch/project-profile.mjs](scripts/core-change-watch/project-profile.mjs)
- [scripts/dependency-governance/cli.mjs](scripts/dependency-governance/cli.mjs)
- [scripts/harness-component-snapshot/README.md](scripts/harness-component-snapshot/README.md)
- [scripts/harness-component-snapshot/cli.mjs](scripts/harness-component-snapshot/cli.mjs)
- [scripts/harness-component-snapshot/contract.mjs](scripts/harness-component-snapshot/contract.mjs)
- [scripts/harness-component-snapshot/diff.mjs](scripts/harness-component-snapshot/diff.mjs)
- [scripts/workspace-topology/contract.mjs](scripts/workspace-topology/contract.mjs)
- [scripts/workspace-topology/index.mjs](scripts/workspace-topology/index.mjs)
- [scripts/workspace-topology/inventory.mjs](scripts/workspace-topology/inventory.mjs)
- [scripts/workspace-topology/manifests.mjs](scripts/workspace-topology/manifests.mjs)

</details>



This section documents the supporting infrastructure of Better Harness, specifically the modules responsible for tracking project evolution, enforcing dependency safety, providing development-time guardrails, and managing monorepo workspace topology. These scripts form the backbone of the "Project Harness" dimension of the Agent Work Loop.

## 1. Core Change Watch

The `scripts/core-change-watch/` module provides automated analysis of project evolution. It identifies "Core Code"—high-value, high-risk logic—and monitors how changes impact these critical paths.

### 1.1 Implementation & Logic
The module uses an **inference-based model** to identify affected core paths by analyzing repository structure and Git history rather than relying on a static allowlist [docs/specs/2026-07-27-remove-configurable-core-boundary.md:10-13]().

Key components include:
*   **Project Profile**: Analyzes the repository layout to establish a baseline of "core" vs. "supporting" code [scripts/core-change-watch/project-profile.mjs:1-5]().
*   **Change Drift**: Monitors the divergence between the current working state and the last known stable baseline [scripts/core-change-watch/change-drift.mjs:1-10]().
*   **Diff Impact**: Calculates the "blast radius" of changes, marking modifications to inferred core candidates as requiring high attention [docs/specs/2026-07-27-remove-configurable-core-boundary.md:19-21]().
*   **Evidence Pack**: Collects a bundle of artifacts (diffs, file states, and impact scores) to provide context for the Lead Agent during reconciliation [scripts/core-change-watch/evidence-pack.mjs:1-15]().

### 1.2 Data Flow: Core Change Analysis
This diagram illustrates the transition from raw Git diffs to an Evidence Pack.

**Core Change Analysis Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        GIT["Git Repository"]
        FS["File System"]
    end

    subgraph "Code Entity Space: scripts/core-change-watch/"
        PP["project-profile.mjs"]
        DI["diff-impact.mjs"]
        CD["change-drift.mjs"]
        EP["evidence-pack.mjs"]
    end

    GIT -->|"git diff"| CD
    FS -->|"Structure Scan"| PP
    PP -->|"Core Candidates"| DI
    CD -->|"Drift Data"| DI
    DI -->|"Impact Scores"| EP
    EP -->|"findings.json"| REPO["Harness Report"]
```
**Sources:** [scripts/core-change-watch/project-profile.mjs:1-5](), [scripts/core-change-watch/change-drift.mjs:1-10](), [scripts/core-change-watch/evidence-pack.mjs:1-15](), [docs/specs/2026-07-27-remove-configurable-core-boundary.md:10-24]()

---

## 2. Workspace Topology (Monorepo Support)

The `scripts/workspace-topology/` capability provides a frozen, versioned foundation for Evidence Bundles in monorepo and workspace environments [docs/specs/2026-07-25-monorepo-workspace-support.md:23-27]().

### 2.1 Topology Resolver
The system resolves the relationship between the `requestedWorkspace` and the `gitRoot` [docs/specs/2026-07-25-monorepo-workspace-support.md:63-71]().
*   **Member Discovery**: Deterministically identifies workspace members via `package.json#workspaces`, `pnpm-workspace.yaml`, `go.work`, and `Cargo.toml` [scripts/workspace-topology/manifests.mjs:6-14](), [scripts/workspace-topology/manifests.mjs:133-143]().
*   **Instruction Scopes**: Identifies AI instruction files (e.g., `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/*.mdc`) as ownership boundaries [scripts/workspace-topology/manifests.mjs:151-166]().
*   **Structural Symlinks**: Allows tracked structural files reached through symbolic links provided the canonical target remains inside the topology root [docs/specs/2026-08-02-contained-structural-symlinks.md:9-11](). Links that escape the root are marked `structure-entry-unsafe` [docs/specs/2026-08-02-contained-structural-symlinks.md:14-16]().

### 2.2 Path Normalization
The `contract.mjs` utility enforces canonical POSIX-style relative routes [scripts/workspace-topology/contract.mjs:43-55](). On Windows, path identity comparison folds case to ensure reliability [scripts/workspace-topology/contract.mjs:38-41]().

**Sources:** [scripts/workspace-topology/contract.mjs:43-55](), [scripts/workspace-topology/manifests.mjs:6-14](), [docs/specs/2026-07-25-monorepo-workspace-support.md:23-27](), [docs/specs/2026-08-02-contained-structural-symlinks.md:9-16]()

---

## 3. Agent Guardrails & Secret Scanning

The `scripts/agent-guardrails/` module prevents security leaks and ensures AI agents do not access sensitive credentials.

### 3.1 Secret Scanner (`secret-scan.mjs`)
The scanner uses a comprehensive set of regex-based rules to detect private keys, AWS keys, GitHub tokens, and other credentials [scripts/agent-guardrails/secret-scan.mjs:95-237]().
*   **Entropy Checks**: Uses Shannon entropy (threshold 3.2) to detect high-entropy strings that might be generic secrets [scripts/agent-guardrails/secret-scan.mjs:233-236]().
*   **File Identity Guard**: On Windows, the scanner uses a portable identity check to ensure the file hasn't changed between `lstat` and `open`, accounting for `stat.dev` discrepancies [docs/specs/2026-07-31-windows-file-identity.md:11-13](), [scripts/agent-guardrails/secret-scan.mjs:269-276]().
*   **Privacy Redaction**: Used during repository imports to replace personal paths with synthetic placeholders [docs/specs/2026-07-27-public-repository-import.md:79-82]().

**Sources:** [scripts/agent-guardrails/secret-scan.mjs:95-237](), [docs/specs/2026-07-31-windows-file-identity.md:11-13](), [docs/specs/2026-07-27-public-repository-import.md:79-82]()

---

## 4. Harness Component Snapshot

The `scripts/harness-component-snapshot/` capability (Roadmap `LC-02`) provides a deterministic, privacy-safe way to identify project-owned Qoder Rules, Skills, Hooks, Commands, and Workflows [docs/specs/2026-08-02-harness-component-snapshot-v1.md:12-17]().

### 4.1 Implementation Details
*   **Stable Identity**: Every component receives a stable ID based on provider, scope, population reference, kind, and route [scripts/harness-component-snapshot/contract.mjs:100-107]().
*   **Privacy Boundary**: Snapshots contain no raw content or absolute paths, only SHA-256 revisions [scripts/harness-component-snapshot/contract.mjs:49-55](), [docs/specs/2026-08-02-harness-component-snapshot-v1.md:51-54]().
*   **Bounded Diff**: Produces deterministic `added`, `removed`, `changed`, and `unchanged` counts between two snapshots [scripts/harness-component-snapshot/contract.mjs:5-8](), [docs/specs/2026-08-02-harness-component-snapshot-v1.md:67-73]().

### 4.2 Component Snapshot Logic
This diagram maps the code entities involved in creating and validating harness snapshots.

**Harness Component Snapshot Logic**
```mermaid
graph TD
    subgraph "Workspace Input"
        Q_RULES[".qoder/rules/"]
        Q_SKILLS["skills/"]
        Q_HOOKS["hooks/"]
    end

    subgraph "Logic: scripts/harness-component-snapshot/"
        INDEX["index.mjs: createHarnessComponentSnapshot"]
        CONTRACT["contract.mjs: componentIdFor"]
        DIFF["diff.mjs: diffHarnessComponentSnapshots"]
    end

    subgraph "Artifacts"
        SNAP["HarnessComponentSnapshotV1 (JSON)"]
        D_REP["HarnessComponentDiffV1 (JSON)"]
    end

    Q_RULES --> INDEX
    Q_SKILLS --> INDEX
    Q_HOOKS --> INDEX
    INDEX -->|"ID & Revision"| CONTRACT
    CONTRACT --> SNAP
    SNAP --> DIFF
    DIFF --> D_REP
```
**Sources:** [scripts/harness-component-snapshot/contract.mjs:100-107](), [scripts/harness-component-snapshot/index.mjs:1-10](), [docs/specs/2026-08-02-harness-component-snapshot-v1.md:12-20]()

---

## 5. Supporting Scripts Summary

| Capability / Script | Responsibility | Key File / Function |
|:---|:---|:---|
| **Dependency Governance** | License verification and manifest sanitization. | `scripts/dependency-governance/cli.mjs` |
| **Agent Lint** | Structural integrity of `SKILL.md` and doc-links. | `scripts/agent-lint/` |
| **Checkup Apply** | Safe application of instruction patches. | `scripts/coding-agent-practices/checkup/apply.mjs` [scripts/coding-agent-practices/checkup/apply.mjs:1-15]() |
| **CLOC** | Software fluency metrics via line counting. | `scripts/cloc/` |
| **Packaging** | Creation of NPM packages and host plugins. | `scripts/packaging/` |

**Sources:** [scripts/coding-agent-practices/checkup/apply.mjs:1-15](), [docs/specs/2026-07-16-open-source-baseline.md:23-28](), [docs/specs/2026-07-27-pre-public-package-consistency.md:27-34]()

---

# Page: Git Hooks

# Git Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/specs/2026-07-31-security-reliability-boundaries.md](docs/specs/2026-07-31-security-reliability-boundaries.md)
- [docs/specs/2026-07-31-windows-file-identity.md](docs/specs/2026-07-31-windows-file-identity.md)
- [hooks/hooks.json.template](hooks/hooks.json.template)
- [scripts/agent-guardrails/secret-scan.mjs](scripts/agent-guardrails/secret-scan.mjs)
- [scripts/coding-agent-practices/checkup/apply.mjs](scripts/coding-agent-practices/checkup/apply.mjs)
- [scripts/review-trigger/cli.mjs](scripts/review-trigger/cli.mjs)

</details>



The `hooks/` directory provides a suite of lifecycle-integrated scripts designed to enforce quality gates and provide real-time feedback to both human developers and AI agents. These hooks operate across the git lifecycle (pre-commit, pre-push) and custom host events (Stop, PostToolUse) to ensure changes are safe, tested, and traceable.

### Lifecycle Configuration
The system uses a `hooks.json.template` to define how various scripts attach to environment events [hooks/hooks.json.template:1-14](). This configuration allows for flexible gating based on the severity of the impact or the presence of specific file changes.

## Hook Architecture

The following diagram illustrates how Git Hooks bridge the gap between filesystem changes and the AI agent's awareness during a Task Episode.

**Hook Event Propagation**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        Task["Task Goal"]
    end

    subgraph "Code Entity Space (Execution)"
        Git["Git Lifecycle / Host Events"]
        BR["hooks/git-scripts/blast-radius.mjs"]
        TM["hooks/git-scripts/mapping-gate.mjs"]
        RT["scripts/review-trigger/cli.mjs"]
        
        Git -- "pre-commit / Stop" --> BR
        Git -- "pre-push / Stop" --> TM
        Git -- "Stop" --> RT
    end

    subgraph "Feedback Loop"
        Msg["Review Message / Exit Code"]
        Task -- "Triggers Change" --> Git
        BR -- "formatReviewMessage()" --> Msg
        TM -- "formatTestMappingMessage()" --> Msg
        RT -- "summarizeFindings()" --> Msg
        Msg -- "Feedback to Agent" --> Task
    end
```
**Sources:** [hooks/hooks.json.template:3-12](), [scripts/review-trigger/cli.mjs:78-100](), [scripts/review-trigger/cli.mjs:192-216]()

---

## Core Hooks

### Blast-Radius Hook
The **Blast-Radius** hook analyzes the impact of code changes by constructing a symbol graph and identifying downstream dependencies. It calculates an impact score and recommends a formal AI review if the "blast radius" of a change exceeds safety thresholds.

*   **Logic:** It identifies changed symbols and their callers to assess risk.
*   **Gate:** Can block the `Stop` event (marking a task as done) with a non-zero exit code if a review is recommended based on change metrics [scripts/review-trigger/cli.mjs:195-216]().

For details, see [Blast-Radius Hook](#6.1).

### Test-Mapping Gate
The **Test-Mapping** hook ensures that source code changes are accompanied by corresponding test updates. It uses language-specific resolvers to locate candidate test files for any modified source file.

*   **Logic:** `analyzeTestMappings` identifies if related tests are `changed`, `exists`, or `missing`.
*   **Policy:** Applies a mapping policy to determine if the lack of tests should `block` the lifecycle or simply `remind` the user [scripts/review-trigger/cli.mjs:218-227]().

For details, see [Test-Mapping & Review-Trigger Hooks](#6.2).

### Review-Trigger Hook
The **Review-Trigger** hook serves as a centralized reporter that aggregates findings from multiple sources (Blast Radius, Test Mapping, Agent Lint) during the `Stop` lifecycle event [hooks/hooks.json.template:8-9]().

*   **File:** `scripts/review-trigger/cli.mjs` [scripts/review-trigger/cli.mjs:1-7]()
*   **Functionality:** It normalizes findings, assigns severity ranks, and generates recommendations [scripts/review-trigger/cli.mjs:102-124]().
*   **Thresholds:** Uses configurable thresholds for `changedFiles`, `changedLines`, and `changedSymbols` to determine the `strongestChangeLevel` [scripts/review-trigger/cli.mjs:139-155]().

**Sources:** [scripts/review-trigger/cli.mjs:126-137](), [scripts/review-trigger/cli.mjs:181-190]()

---

## Safety and Security Guardrails

The hooks system integrates with the `agent-guardrails` to prevent accidental exposure of secrets or unauthorized filesystem mutations during the development loop.

**Security Guardrail Integration**
```mermaid
graph LR
    subgraph "Security Gates"
        SS["scripts/agent-guardrails/secret-scan.mjs"]
        CP["scripts/coding-agent-practices/checkup/apply.mjs"]
    end

    subgraph "Execution Context"
        GitHook["Git Hook / CLI Entry"]
        FS["Filesystem"]
    end

    GitHook -- "validate" --> SS
    GitHook -- "mutate" --> CP
    SS -- "RULES / entropy" --> FS
    CP -- "assertSafeSourceTarget" --> FS
```
**Sources:** [scripts/agent-guardrails/secret-scan.mjs:95-237](), [scripts/coding-agent-practices/checkup/apply.mjs:85-101]()

### Secret Scanning
The `secret-scan.mjs` script is often invoked as part of the commit gate to identify high-entropy strings and known credential patterns (AWS, GitHub, OpenAI, etc.) [scripts/agent-guardrails/secret-scan.mjs:95-185](). It includes a `sameFileIdentity` check to ensure files are not swapped during the scan [docs/specs/2026-07-31-windows-file-identity.md:11-14]().

### Source Mutation Protection
The `checkup/apply.mjs` script enforces safety boundaries when an agent attempts to patch source files. It prevents path traversal by rejecting targets that escape the authorized root or contain symbolic links [scripts/coding-agent-practices/checkup/apply.mjs:85-101]().

---

## Lifecycle Integration Summary

| Event | Hook/Script | Purpose |
| :--- | :--- | :--- |
| `Stop` | `review-trigger/cli.mjs` | Aggregates impact analysis and test coverage findings to gate task completion [hooks/hooks.json.template:8-9](). |
| `pre-commit` | `secret-scan.mjs` | Prevents committing private keys, API tokens, and other sensitive credentials [scripts/agent-guardrails/secret-scan.mjs:95-103](). |
| `PostToolUse` | `checkup/apply.mjs` | Validates that file mutations performed by agents stay within safe boundaries [scripts/coding-agent-practices/checkup/apply.mjs:74-81](). |

**Sources:** [scripts/review-trigger/cli.mjs:192-216](), [docs/specs/2026-07-31-security-reliability-boundaries.md:10-12]()

---

# Page: Blast-Radius Hook

# Blast-Radius Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/specs/2026-07-29-11-18-review-boundary-hardening.md](docs/specs/2026-07-29-11-18-review-boundary-hardening.md)
- [docs/specs/2026-07-31-security-reliability-boundaries.md](docs/specs/2026-07-31-security-reliability-boundaries.md)
- [docs/specs/2026-07-31-windows-file-identity.md](docs/specs/2026-07-31-windows-file-identity.md)
- [hooks/git-scripts/blast-radius/analysis.mjs](hooks/git-scripts/blast-radius/analysis.mjs)
- [hooks/git-scripts/blast-radius/git.mjs](hooks/git-scripts/blast-radius/git.mjs)
- [scripts/agent-guardrails/secret-scan.mjs](scripts/agent-guardrails/secret-scan.mjs)
- [scripts/cloc/analyze.mjs](scripts/cloc/analyze.mjs)
- [scripts/cloc/count-file.mjs](scripts/cloc/count-file.mjs)
- [scripts/coding-agent-practices/checkup/apply.mjs](scripts/coding-agent-practices/checkup/apply.mjs)
- [scripts/harness-analysis/repair-findings-json.mjs](scripts/harness-analysis/repair-findings-json.mjs)
- [scripts/harness-quickstart/cli.mjs](scripts/harness-quickstart/cli.mjs)

</details>



The **Blast-Radius Hook** is a high-precision static analysis tool designed to calculate the downstream impact of code changes during the agent work loop. It constructs a symbol-level call graph across multiple languages (JavaScript, TypeScript, Python, Go) to identify high-risk modifications, missing test coverage, and security-sensitive removals before a task is marked complete.

## Overview and Purpose

The primary purpose of the blast-radius hook is to provide a "safety gate" for AI agents and developers by quantifying the impact of a change set. It moves beyond simple file-diffs to understand how modified functions and classes are utilized throughout the repository [hooks/git-scripts/blast-radius/analysis.mjs:10-19]().

Key capabilities include:
*   **Symbol-Graph Construction**: Building a map of function/class relationships across the project [hooks/git-scripts/blast-radius/graph.mjs:11-21]().
*   **Impact Scoring**: Assigning a severity score (0-100) based on changed files, lines, symbols, and their reach [hooks/git-scripts/blast-radius/analysis.mjs:149-175]().
*   **Test Gap Detection**: Identifying changed symbols that lack direct test coverage [hooks/git-scripts/blast-radius/analysis.mjs:111-120]().
*   **Core Path Protection**: Flagging modifications to sensitive areas like `auth`, `security`, or `infra` defined in the configuration [hooks/git-scripts/blast-radius/analysis.mjs:177-220]().

Sources: [hooks/git-scripts/blast-radius/analysis.mjs](), [hooks/git-scripts/blast-radius/graph.mjs](), [hooks/git-scripts/blast-radius/git.mjs]()

---

## Data Flow: From Diff to Impact Report

The analysis pipeline follows a structured flow from raw Git data to a formatted review message.

### Pipeline Execution
1.  **Git Collection**: `collectGitChanges` retrieves the unified diff and `numstat` against a base reference (defaulting to `HEAD`). It handles `GIT_BASE_REF_UNAVAILABLE` by failing closed [hooks/git-scripts/blast-radius/git.mjs:173-181]().
2.  **Graph Building**: `buildCodeGraph` parses project files using Tree-sitter to extract symbols, imports, and call sites [hooks/git-scripts/blast-radius/graph.mjs:11-47]().
3.  **Symbol Mapping**: `mapChangedSymbols` correlates Git diff line ranges with extracted symbols to identify exactly which functions/classes were touched [hooks/git-scripts/blast-radius/graph.mjs:49-62]().
4.  **Impact Analysis**: `computeImpactRadius` performs a breadth-first search on the reverse call graph to find affected downstream consumers up to a configurable `blastRadiusDepth` [hooks/git-scripts/blast-radius/analysis.mjs:71-109]().
5.  **Scoring**: The system aggregates metrics into a final score using `thresholdScore` and `riskWeight` [hooks/git-scripts/blast-radius/analysis.mjs:135-162]().

### Natural Language to Code Entity Space

The following diagram illustrates how the hook bridges high-level "Change Intent" with concrete "Code Entities" like `Symbol`, `CallSite`, and `UnifiedDiff`.

**Code Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["'Modify auth logic'"] --> B["'Add field to User struct'"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> C["parseUnifiedDiffDetails [git.mjs]"]
        C --> D["Symbol (Function/Class) [parser.mjs]"]
        D --> E["CallSite (Usage) [parser.mjs]"]
        E --> F["reverseEdges (Impact) [graph.mjs]"]
    end

    subgraph "Logic Gate"
        F --> G["thresholdScore [analysis.mjs]"]
        G --> H["formatReviewMessage [hook.mjs]"]
    end
    
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
Sources: [hooks/git-scripts/blast-radius/git.mjs](), [hooks/git-scripts/blast-radius/parser.mjs](), [hooks/git-scripts/blast-radius/graph.mjs](), [hooks/git-scripts/blast-radius/analysis.mjs]()

---

## Language Parsers and Symbol Extraction

The hook uses polyglot analysis to identify language-specific semantics [hooks/git-scripts/blast-radius/parser.mjs:2-6]().

### Supported Languages
| Language | Parser | Key Logic |
| :--- | :--- | :--- |
| **JavaScript/TS** | `javascript-like.mjs` | Extracts `export` declarations and handles `require`/`import` calls for dependency resolution. |
| **Python** | `python.mjs` | Identifies `class` and `def` nodes; handles `import` and `from ... import` statements. |
| **Go** | `go.mjs` | Detects `func` and `type` declarations; identifies exported symbols via `[A-Z]` capitalization rules. |

### Symbol Construction
A symbol extracted by the parser typically includes:
*   `name`: The local identifier of the symbol.
*   `filePath`: The file containing the definition.
*   `startLine` / `endLine`: The source range for diff correlation [hooks/git-scripts/blast-radius/git.mjs:113-118]().
*   `testFiles`: Associated test files identified via `isTestFile` [hooks/git-scripts/blast-radius/analysis.mjs:65]().

Sources: [hooks/git-scripts/blast-radius/parser.mjs](), [hooks/git-scripts/blast-radius/analysis.mjs](), [hooks/git-scripts/blast-radius/git.mjs]()

---

## Impact Scoring and Thresholds

The `analyzeRepository` function computes a final score based on configurable thresholds [hooks/git-scripts/blast-radius/analysis.mjs:135-147]().

### Scoring Weights
| Metric | Weight (Low/Med/High/Crit) | Source |
| :--- | :--- | :--- |
| `changedFiles` | 0 / 10 / 20 / 30 | [hooks/git-scripts/blast-radius/analysis.mjs:135-147]() |
| `impactedSymbols` | 0 / 10 / 20 / 30 | [hooks/git-scripts/blast-radius/analysis.mjs:135-147]() |
| `riskWeight` | 15 / 25 / 35 / 45 | [hooks/git-scripts/blast-radius/analysis.mjs:149-162]() |

### Security Removals
The hook specifically looks for removals of lines matching `SECURITY_REMOVAL_RE` (e.g., regex for `auth`, `password`, `secret`) [hooks/git-scripts/blast-radius/git.mjs:123-132](). These are added to the report as `securityRemovals` to ensure AI review of potentially dangerous deletions [hooks/git-scripts/blast-radius/analysis.mjs:17]().

**System Logic Flow: Impact Calculation**
```mermaid
graph LR
    subgraph "Inputs"
        D["Unified Diff [git.mjs]"]
        G["Code Graph [graph.mjs]"]
    end

    subgraph "Analysis Engine"
        S["mapChangedSymbols"]
        I["computeImpactRadius"]
        TG["computeTestGaps"]
    end

    D --> S
    G --> I
    S --> I
    S --> TG
    
    I --> Score["thresholdScore"]
    TG --> Score
    Score --> Report["formatReviewMessage"]
```
Sources: [hooks/git-scripts/blast-radius/analysis.mjs](), [hooks/git-scripts/blast-radius/graph.mjs](), [hooks/git-scripts/blast-radius/git.mjs]()

---

## Hook Lifecycle and Output

The hook is primarily invoked during Git lifecycle events to enforce safety gates.

### Git Fail-Closed Behavior
The hook distinguishes between an empty diff and a Git failure. If a base reference is unavailable, it throws a `GitFailureError` with code `GIT_BASE_REF_UNAVAILABLE`, causing the analysis to fail closed and report a critical severity [hooks/git-scripts/blast-radius/analysis.mjs:22-32]().

### Output Format
The review message includes structured metrics and qualitative reasons:
*   **Risk Level**: Derived from the score (Low, Medium, High, Critical) [hooks/git-scripts/blast-radius/analysis.mjs:164-175]().
*   **Reasons**: Specific triggers such as "Too many changed lines" or "Blast radius reaches X symbols" [hooks/git-scripts/blast-radius/analysis.mjs:222-246]().
*   **Core Hits**: Direct matches against sensitive project paths or symbols [hooks/git-scripts/blast-radius/analysis.mjs:177-220]().
*   **Test Gaps**: List of modified symbols that have no associated test files [hooks/git-scripts/blast-radius/analysis.mjs:111-120]().

Sources: [hooks/git-scripts/blast-radius/analysis.mjs](), [hooks/git-scripts/blast-radius/git.mjs](), [docs/specs/2026-07-29-11-18-review-boundary-hardening.md:31-32]()

---

# Page: Test-Mapping & Review-Trigger Hooks

# Test-Mapping & Review-Trigger Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/specs/2026-07-31-security-reliability-boundaries.md](docs/specs/2026-07-31-security-reliability-boundaries.md)
- [docs/specs/2026-07-31-windows-file-identity.md](docs/specs/2026-07-31-windows-file-identity.md)
- [hooks/hooks.json.template](hooks/hooks.json.template)
- [scripts/agent-guardrails/secret-scan.mjs](scripts/agent-guardrails/secret-scan.mjs)
- [scripts/coding-agent-practices/checkup/apply.mjs](scripts/coding-agent-practices/checkup/apply.mjs)
- [scripts/review-trigger/cli.mjs](scripts/review-trigger/cli.mjs)

</details>



The **Test-Mapping** and **Review-Trigger** hooks form a critical part of the Better Harness quality gate system. They automate the detection of missing test coverage during the development loop and trigger high-level reviews when specific lifecycle events occur (such as agent "Stop" events). These hooks ensure that source code changes are accompanied by corresponding test evidence and that the agent's work is periodically audited for traceability.

## Test-Mapping System

The Test-Mapping system analyzes changes in the repository to determine if source files have associated test files. It uses language-specific resolvers to predict where tests should reside and applies a policy to decide whether to block or remind the user about missing evidence.

### Core Analysis Logic
The entry point for analysis is `analyzeTestMappings`. It follows a structured pipeline:
1.  **Change Collection**: Identifies changed files using Git status.
2.  **Filtering**: Skips ignored files and identifies which files are source files vs. existing test files.
3.  **Resolution**: For each source file, it uses resolvers to find candidate test paths.
4.  **Status Assignment**: Determines if tests are `changed`, `exists`, or `missing`.
5.  **Policy Application**: Applies a mapping policy to determine the gate action (`block`, `remind`, or `ok`).

### Mapping Gate Execution Flow
The `mapping-gate.mjs` script acts as the CLI wrapper for the core mapping logic. It integrates with the Blast-Radius metrics to provide a comprehensive view of change impact versus test evidence.

**Test Mapping Resolution Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Core["analyzeTestMappings"]
        Resolver["resolveSourceFile"]
        Policy["applyMappingPolicy"]
        Gate["mapping-gate.mjs"]
    end

    subgraph "Natural Language Space"
        GitChanges["Git Diff / Changed Files"]
        TestCandidates["Candidate Test Paths"]
        Decision["Gate Decision (Block/Remind)"]
    end

    Gate --> Core
    Core --> GitChanges
    Core --> Resolver
    Resolver --> TestCandidates
    Core --> Policy
    Policy --> Decision
```
Sources: [hooks/git-scripts/mapping-gate.mjs:6-16](), [scripts/review-trigger/cli.mjs:218-221]()

## Review-Trigger Hooks

The review-trigger mechanism is designed to fire during the `Stop` lifecycle event of an AI agent. It evaluates whether the agent has performed enough work to warrant a formal review scan by correlating blast radius metrics, test mapping results, and agent linting findings.

### Review Trigger CLI
The `scripts/review-trigger/cli.mjs` is the primary orchestrator for post-session reviews. It is configured in the `Stop` lifecycle hook [hooks/hooks.json.template:3-12]().

Key functionalities include:
*   **Finding Normalization**: It normalizes findings from `agent-lint` using `normalizeAgentInstructionFindings` [scripts/review-trigger/cli.mjs:102-124]().
*   **Change Metrics Analysis**: It determines the "strength" of a change (low, medium, high, critical) based on files, lines, and symbols changed [scripts/review-trigger/cli.mjs:139-155]().
*   **Recommendation Enrichment**: It uses `enrichFindingWithRecommendation` to attach actionable next steps to findings [scripts/review-trigger/cli.mjs:181-190]().

### Trigger Logic & Thresholds
The hook identifies "large changes without tests" by comparing the `changeLevel` against the presence of changed test files [scripts/review-trigger/cli.mjs:192-216](). If a change is significant (medium or higher) but lacks tests, it generates an error or warning finding [scripts/review-trigger/cli.mjs:199-215]().

**Review Trigger Decision Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RTCli["scripts/review-trigger/cli.mjs"]
        Blast["blast-radius metrics"]
        Map["mapping-report"]
        Enrich["enrichFindingWithRecommendation"]
    end

    subgraph "Natural Language Space"
        StopEvent["Agent 'Stop' Event"]
        Thresholds["Change Thresholds (Files/Lines/Symbols)"]
        ReviewRec["Review Recommendation"]
    end

    StopEvent --> RTCli
    RTCli --> Blast
    RTCli --> Map
    Blast --> Thresholds
    Thresholds --> ReviewRec
    RTCli --> Enrich
    Enrich --> ReviewRec
```
Sources: [scripts/review-trigger/cli.mjs:139-155](), [scripts/review-trigger/cli.mjs:192-216](), [hooks/hooks.json.template:8-8]()

## Implementation Details

### Data Structures & Fingerprinting
Findings generated by the review trigger are fingerprinted to ensure stable identification across reports. The `withFingerprint` function creates a SHA-256 hash based on the finding's ID, source, file, line, and evidence [scripts/review-trigger/cli.mjs:67-76]().

### Severity and Sorting
Findings are categorized by severity (`error`, `warning`, `advisory`) [scripts/review-trigger/cli.mjs:13-17](). The `summarizeFindings` function aggregates these into a final result (`pass` or `fail`) and identifies the `maxSeverity` [scripts/review-trigger/cli.mjs:78-100]().

### Security & Guardrails
The review-trigger and test-mapping systems operate alongside the `secret-scan.mjs` guardrail. The scanner enforces strict file identity checks to prevent "time-of-check to time-of-use" (TOCTOU) attacks, ensuring the target file hasn't changed while being opened [docs/specs/2026-07-31-windows-file-identity.md:11-14](). It also includes entropy-based detection for generic secrets [scripts/agent-guardrails/secret-scan.mjs:229-236]().

| Component | Responsibility |
| :--- | :--- |
| `mapping-gate.mjs` | Enforces test presence based on source changes. |
| `review-trigger/cli.mjs` | Orchestrates findings at the end of an agent session. |
| `secret-scan.mjs` | Prevents credential leakage in changed files [scripts/agent-guardrails/secret-scan.mjs:95-237](). |
| `checkup/apply.mjs` | Ensures source patches do not escape authorized roots via symlinks [scripts/coding-agent-practices/checkup/apply.mjs:85-101](). |

Sources: [scripts/review-trigger/cli.mjs:13-100](), [scripts/agent-guardrails/secret-scan.mjs:229-237](), [docs/specs/2026-07-31-windows-file-identity.md:11-24]()

---

# Page: Agent Skills System

# Agent Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [references/agent-customize/agents-md-review.md](references/agent-customize/agents-md-review.md)
- [references/agent-customize/skill-discovery.md](references/agent-customize/skill-discovery.md)
- [references/project-harness/design-md-contract.md](references/project-harness/design-md-contract.md)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The **Agent Skills System** is a two-tier architecture designed to provide AI agents with reusable, verifiable, and portable operational capabilities. By separating canonical skill logic from host-specific implementations, the system ensures that complex workflows (like traceability reviews or harness creation) remain consistent across different agent platforms (Claude Code, Codex, Qoder, Cursor, etc.).

## Two-Tier Skill Architecture

The system distinguishes between shared, portable logic and local, host-specific wrappers.

| Tier | Directory | Purpose | Ownership |
| :--- | :--- | :--- | :--- |
| **Canonical** | `skills/` | Shared workflows, reusable harness jobs, and platform-agnostic logic. | Primary source of truth. |
| **Host-Local** | `.agents/skills/` | Repo-local host skills, host-specific wrappers, and generated mirrors. | Secondary; usually points to `skills/`. |

Local skills in `.agents/skills/` are often used for host-only logic or as wrappers that point back to their canonical root `skills/` owner.

### The `SKILL.md` Contract
Every skill directory, whether canonical or local, uses `SKILL.md` as its entrypoint [skills/better-harness/SKILL.md:1-4](). This file acts as a router and execution contract with the following structure:
*   **Frontmatter**: Contains the skill `name` and a `description` which serves as the trigger condition for the agent [skills/better-harness/SKILL.md:2-3]().
*   **Execution Steps**: A numbered sequence of operations (e.g., Step 1: Resolve Scope, Step 2: Evidence Passes) [skills/better-harness/SKILL.md:11-126]().
*   **Routing Logic**: Directs the agent to specific sub-protocols based on user intent (e.g., Manual Direct Fix vs. Finding-bound Fix) [skills/better-harness/SKILL.md:13-16]().

### Skill Discovery & Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Slash Command"]
        Intent["Intent: /better-harness fix ..."]
    end

    subgraph "Code Entity Space"
        Discovery["references/agent-customize/skill-discovery.md"]
        RootSkill["skills/better-harness/SKILL.md"]
        RefFile["skills/better-harness/references/manual-direct-fix.md"]
        CLI["scripts/better-harness.mjs"]
    end

    UserPrompt --> Discovery
    Discovery --> RootSkill
    RootSkill -- "Routes to" --> RefFile
    RootSkill -- "Invokes" --> CLI
```
**Sources:** [skills/better-harness/SKILL.md:11-20](), [references/agent-customize/skill-discovery.md:1-12](), [docs/specs/2026-07-30-manual-direct-fix-routing.md:61-67]().

---

## Harness Skill Creator (Meta-Skill)

The `harness-skill-creator` is a specialized meta-skill used to bootstrap new skills from existing workflows or evidence. It enforces a "minimum skill shape" to prevent bloat.

### Minimum Skill Shape
A valid new skill must include:
1.  **SKILL.md**: The execution contract and frontmatter.
2.  **References**: Human-readable guidance files (e.g., `references/agent-customize/skill-discovery.md`).
3.  **Validation Gates**: Deterministic checks like `quick_validate.py` or `qodercli` gates.

### The Forward-Test Loop
New skills are validated through a "Forward-Test Loop." This process tests the skill's prompt contract to ensure it doesn't rely on source-specific assumptions and correctly handles inputs like the Evidence Bundle [skills/better-harness/SKILL.md:34-39]().

For details, see [harness-skill-creator Meta-Skill](#7.2).

**Sources:** [skills/better-harness/SKILL.md:11-53](), [references/agent-customize/skill-discovery.md:28-44]().

---

## Execution & Routing Mechanisms

The skills system uses sophisticated routing to handle different task types within a single skill surface.

### Manual Direct Fix vs. Finding-bound Fix
The `better-harness` skill distinguishes between machine-led repairs and manual user requests:
*   **Finding-bound Fix**: Triggered by a `<better-harness-fix-output>` callback, targeting a specific finding ID [skills/better-harness/SKILL.md:14-14]().
*   **Manual Direct Fix**: Triggered by explicit leading keywords like `fix` or `repair` without a callback [skills/better-harness/SKILL.md:15-15](). It is task-local and avoids the full evidence bundle overhead [skills/better-harness/references/manual-direct-fix.md:1-9]().

### Evidence-Based Validation
Skills leverage the core harness CLI to gather evidence before making recommendations. For example, the `better-harness` skill runs three independent evidence passes (Session, Project, and Agent Customize) to ensure isolation and specialist focus [skills/better-harness/SKILL.md:69-105]().

```mermaid
graph LR
    subgraph "Evidence Pipeline"
        EB["harness evidence-bundle"]
        S1["Agent 1: Session Evidence"]
        S2["Agent 2: Project Harness"]
        S3["Agent 3: Agent Customize"]
    end

    EB -- "Parallel Delegation" --> S1
    EB -- "Parallel Delegation" --> S2
    EB -- "Parallel Delegation" --> S3
    
    S1 -- "Facts" --> Lead["Lead Reconciliation"]
    S2 -- "Findings" --> Lead
    S3 -- "Inventory" --> Lead
```
**Sources:** [skills/better-harness/SKILL.md:70-120](), [docs/specs/2026-08-03-asset-route-selection-freshness.md:10-19]().

---

## Primary Skills

The system includes several high-level skills that orchestrate complex agent behaviors:

### change-traceability-review
A specialized skill for auditing the relationship between requirements (specs) and implementation (commits). It operates in three modes: Spec Preparation, Review Readiness, and Review Retrospective.
For details, see [change-traceability-review Skill](#7.1).

### skill-review & triangulate-spec-review
The `skill-review` skill manages the audit protocol for agent skills [references/agent-customize/skill-discovery.md:9-11](), while `triangulate-spec-review` utilizes a "triad" of agents to reconcile different perspectives on a specification.
For details, see [skill-review & triangulate-spec-review Skills](#7.3).

**Sources:** [skills/better-harness/SKILL.md:1-6](), [references/agent-customize/skill-discovery.md:1-26](), [docs/specs/2026-07-30-manual-direct-fix-routing.md:1-15]().

---

# Page: change-traceability-review Skill

# change-traceability-review Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [docs/specs/2026-08-04-skill-evaluation-execution.md](docs/specs/2026-08-04-skill-evaluation-execution.md)
- [references/agent-customize/routing.md](references/agent-customize/routing.md)
- [references/agent-customize/skill-eval.md](references/agent-customize/skill-eval.md)
- [references/agent-customize/skill-review.md](references/agent-customize/skill-review.md)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/agent-customize.md](skills/better-harness/references/agent-customize.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The `change-traceability-review` skill is a specialized agentic workflow designed to audit the connection between business intent (Stories/Issues), technical design (Specs), and implementation (Commits/Diffs). Unlike standard code review tools that focus on syntax or style, this skill enforces **traceability**: ensuring every change is justified by a spec and verified by evidence.

### Purpose and Scope
The skill operates on the principle that the **Spec is the source of truth**, and code is only acceptable when it clearly serves the spec [skills/better-harness/SKILL.md:8-9](). It targets three distinct phases of the development lifecycle:
1.  **Spec Preparation**: Creating the traceability foundation before coding.
2.  **Review Readiness Check**: Auditing a pending change (diff/PR) for compliance.
3.  **Review Retrospective**: Analyzing historical patterns to improve team workflow.

---

## Operational Modes

The skill identifies its mode based on user request or the current Git surface [skills/better-harness/SKILL.md:14-16]().

| Mode | Timing | Primary Objective | Key Reference |
| :--- | :--- | :--- | :--- |
| **Spec Preparation** | Pre-Implementation | Create/tighten Story-linked specs with AC, plans, and test evidence. | `spec-structure.md` |
| **Review Readiness** | Pre-Merge / PR | Inspect current/staged diffs, PR text, and branch context for risk and evidence. | `project-harness.md` |
| **Review Retrospective** | Post-Implementation | Inspect recent history for rework signals and traceability gaps. | `session-evidence.md` |

**Sources:** [skills/better-harness/SKILL.md:11-26](), [references/bootstrap/spec-structure.md:1-8]()

---

## Execution Pipeline

The skill follows a strict five-step execution pipeline to ensure evidence-based reporting.

### 1. Resolve Scope and Collect Evidence
The agent determines the Skill path, identifies the `<cli>` entrypoint at `scripts/better-harness.mjs`, and resolves the absolute target workspace [skills/better-harness/SKILL.md:18-20](). It freezes topology and depth (Quick vs. Normal) before freezing a versioned evidence bundle [skills/better-harness/SKILL.md:34-48]().

### 2. Run Three Independent Evidence Passes
The skill launches three isolated agents in parallel to prevent cross-contamination of findings [skills/better-harness/SKILL.md:69-74]():
*   **Agent 1 (Session Evidence)**: Analyzes provider-labeled facts and repeated workflow discovery [skills/better-harness/SKILL.md:75-88]().
*   **Agent 2 (Project Harness)**: Evaluates the target against the `project-harness.md` reference, focusing on change boundaries and risks [skills/better-harness/SKILL.md:90-95]().
*   **Agent 3 (Agent Customize)**: Inspects lint, inventory, and integrity of configured assets (Rules, Skills, MCP, Memory) [skills/better-harness/SKILL.md:97-105]().

### 3. Lead Reconciliation and Regrading
The lead agent merges specialist candidates, assigns final severity, and derives dimension scores based on the [Agent Work Loop](../../models/agent-work-loop.md) model [skills/better-harness/SKILL.md:121-133]().

### 4. Learning Capture and Recommendations
The agent identifies recurring friction and routes it to the appropriate owner (e.g., creating a new Skill via `Loop Discovery`) [skills/better-harness/SKILL.md:145-155]().

### 5. Report Rendering
A durable report is generated in the requested output mode (HTML, Markdown, or Canvas) [skills/better-harness/SKILL.md:166-175]().

**Sources:** [skills/better-harness/SKILL.md:11-175](), [references/agent-customize/routing.md:1-29]()

---

## Technical Implementation & Data Flow

The following diagram maps the Natural Language concepts to the specific Code Entities and scripts used by the skill.

### Traceability Evidence Flow
"This diagram illustrates how the skill transitions from raw evidence to a structured Harness Report."

```mermaid
graph TD
    subgraph "CLI_Execution_Space"
        BH["scripts/better-harness.mjs"]
        EB["harness evidence-bundle"]
        SA["session-analysis facts"]
        CW["core-change-watch evidence-pack"]
    end

    subgraph "Parallel_Agent_Logic"
        A1["Agent 1: Session Evidence"]
        A2["Agent 2: Project Harness"]
        A3["Agent 3: Agent Customize"]
    end

    subgraph "Output_Artifacts"
        REP["templates/reporting/report-structure.md"]
        FIND["templates/reporting/harness-findings.input.json"]
        HTML["report.html / canvas.json"]
    end

    BH --> EB
    EB --> SA
    EB --> CW

    EB --> A1
    EB --> A2
    EB --> A3

    A1 --> REP
    A2 --> REP
    A3 --> REP
    REP --> FIND
    FIND --> HTML
```
**Sources:** [skills/better-harness/SKILL.md:38-51](), [skills/better-harness/SKILL.md:69-105](), [templates/reporting/report-structure.md:1-5]()

---

## Reference Contracts

### Spec-First Contract (Bootstrap)
Required for non-trivial changes. Specs must follow the structure defined in `references/bootstrap/spec-structure.md` [references/bootstrap/spec-structure.md:1-10]().

| Section | Requirement |
| :--- | :--- |
| **Traceability** | Must include `Spec ID` and `Status` (Implemented/Draft) [docs/specs/2026-08-04-skill-evaluation-execution.md:3-6](). |
| **Acceptance Scenarios** | Defined as `AC-1`, `AC-2`, etc. [docs/specs/2026-08-04-skill-evaluation-execution.md:15-19](). |
| **Plan and Tasks** | Technical approach and rationale [docs/specs/2026-08-04-skill-evaluation-execution.md:43-52](). |
| **Test Evidence** | Commands and results mapped to AC IDs [docs/specs/2026-08-04-skill-evaluation-execution.md:53-79](). |

### Agent Asset Baseline
The skill uses `scripts/coding-agent-practices/asset-baseline.mjs` to sample the latest 16 modified assets to prevent context overflow while maintaining freshness [docs/specs/2026-08-03-asset-route-selection-freshness.md:10-15]().

### Manual Direct Fix Route
A specialized sub-route that bypasses the full review pipeline for explicit, task-local repairs [skills/better-harness/references/manual-direct-fix.md:1-8]().
*   **Trigger**: Leading `fix`, `repair`, or `修复` without a callback [skills/better-harness/SKILL.md:15]().
*   **Constraint**: Must not update `findings.json` or claim report-level progress [skills/better-harness/references/manual-direct-fix.md:26-29]().

---

## Evidence Classification Logic

The skill bridges "Code Space" to "Review Space" by classifying every piece of evidence found during the pipeline into four distinct states.

### Evidence State Mapping
"Mapping Code Entities to Agent Work Loop states."

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        FACTS["Session Facts (bundle.lanes.sessionEvidence)"]
        HARN["Project Harness (bundle.lanes.projectHarness)"]
        ASSET["Agent Assets (bundle.lanes.agentCustomize)"]
    end

    subgraph "Traceability_State_Logic"
        direction TB
        V1["Confirmed: Observed consequence + repair route"]
        V2["Candidate: specialist-identified potential finding"]
        V3["Missing: explicitly unobserved expected capability"]
        V4["Unavailable: failed Step 1 envelope or stage"]
    end

    FACTS --> V1
    HARN --> V2
    ASSET --> V2
    ASSET --> V4
```
**Sources:** [skills/better-harness/SKILL.md:51-62](), [skills/better-harness/SKILL.md:129-132](), [references/agent-customize.md:57-65]()

### Skill Evaluation (Skill-Eval)
When evaluating an existing Skill, the agent uses `references/agent-customize/skill-eval.md` to combine static linting with `plugin-eval` results [references/agent-customize/skill-eval.md:9-16]().
*   **Static E0**: Collected via `node scripts/better-harness.mjs agent-lint` [references/agent-customize/skill-eval.md:41-45]().
*   **Dynamic E1-E3**: Requires observed usage logs or benchmark execution [references/agent-customize/skill-eval.md:83-87]().

**Sources:** [references/agent-customize/skill-eval.md:1-163](), [references/agent-customize/skill-review.md:1-37]()

---

# Page: harness-skill-creator Meta-Skill

# harness-skill-creator Meta-Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [docs/specs/2026-08-04-skill-evaluation-execution.md](docs/specs/2026-08-04-skill-evaluation-execution.md)
- [references/agent-customize/routing.md](references/agent-customize/routing.md)
- [references/agent-customize/skill-eval.md](references/agent-customize/skill-eval.md)
- [references/agent-customize/skill-review.md](references/agent-customize/skill-review.md)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/agent-customize.md](skills/better-harness/references/agent-customize.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The `harness-skill-creator` is a meta-skill designed to bootstrap, tighten, and validate new harness-oriented skills within the Better Harness ecosystem. It facilitates the transition from raw source evidence (workflows, evaluation corpora, or manual analysis) into structured, reusable agent skills that follow the repository's canonical standards [skills/better-harness/SKILL.md:96-100]().

## Purpose and Scope

The primary objective of this skill is to create the "smallest viable skill" that enables an agent to repeat a specific harness job with consistent evidence, validation, and ownership. It is triggered when the `Lead Reconciliation` process identifies a recurring work pattern that requires a durable owner [skills/better-harness/SKILL.md:124-125]().

Key design goals include:
*   **Minimizing Complexity**: Preferring a single skill over complex stage trees.
*   **Portable Validation**: Using target-owned commands or portable scripts rather than environment-specific shell snippets [references/agent-customize/skill-eval.md:11-16]().
*   **Evidence Integrity**: Ensuring skills are backed by real smoke evidence and deterministic validation gates [references/agent-customize/skill-review.md:18-23]().

Sources: [skills/better-harness/SKILL.md:124-135](); [references/agent-customize/skill-eval.md:1-20](); [references/agent-customize/skill-review.md:1-24]()

## The Bootstrap Workflow

The creation process follows a structured pipeline to ensure that generated skills are both functional and compliant with the `Agent Work Loop` model.

### Skill Creation Pipeline

```mermaid
graph TD
    subgraph "Natural Language & Evidence Space"
        A["Session Evidence (Agent 1)"] --> B["harness-skill-creator Trigger"]
        C["Loop Discovery (loop-discovery.md)"] --> B
    end

    subgraph "Code Entity Space"
        B --> D["Draft SKILL.md (Frontmatter & Router)"]
        D --> E["Create Reference (references/agent-customize/)"]
        E --> F["Define Validation Gates (agent-lint)"]
        F --> G["Execute Forward-Test Loop (vitest)"]
    end

    G --> H{"Pass/Fail?"}
    H -- "Fail" --> D
    H -- "Pass" --> I["Finalize canonical skills/ directory"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
```

1.  **Resolution**: Determine the target location—either the root `skills/` directory for canonical skills or host-local `.agents/skills/` [skills/better-harness/SKILL.md:18-20]().
2.  **Inventory**: Inspect source materials, including existing `SKILL.md` entries, validators, and smoke evidence [references/agent-customize/skill-eval.md:39-45]().
3.  **Pattern Extraction**: Use `references/loop-engineering/loop-discovery.md` to identify transferable skill shapes [references/agent-customize/routing.md:93-96]().
4.  **Drafting**: Map the skill name, trigger sentence, and the single job the skill owns [references/agent-customize/skill-review.md:63-76]().
5.  **Implementation**: Write the `SKILL.md` as a router, keeping the body short and offloading detailed rules to references [skills/better-harness/SKILL.md:126-128]().
6.  **Validation**: Run local gates using `agent-lint` followed by a test run [references/agent-customize/skill-eval.md:41-45]().

Sources: [skills/better-harness/SKILL.md:18-32](); [references/agent-customize/skill-eval.md:39-55](); [references/agent-customize/routing.md:93-100]()

## Minimum Skill Shape

To prevent "skill bloat," the meta-skill enforces a minimum viable structure. A new skill should ideally consist of only two files initially:

| File Path | Role |
| :--- | :--- |
| `skills/<name>/SKILL.md` | The entrypoint/router containing frontmatter triggers and ownership [references/agent-customize/skill-review.md:84]() |
| `skills/<name>/references/<file>.md` | The first-hop reference containing evidence boundaries and output contracts [references/agent-customize/skill-review.md:66-74]() |

Additional assets like `scripts/` are only added for stable, repeated automation, not for ad-hoc evaluation prompts [references/agent-customize/skill-eval.md:71-77]().

Sources: [references/agent-customize/skill-review.md:63-89](); [references/agent-customize/skill-eval.md:71-82]()

## Forward-Test Loop

The Forward-Test Loop is a critical validation phase where the model attempts to use the newly created skill in a neutral environment to prove its utility.

### Forward-Test Logic

```mermaid
sequenceDiagram
    participant C as harness-skill-creator
    participant B as better-harness.mjs
    participant L as agent-lint
    participant V as vitest
    participant FS as Filesystem

    C->>B: Invoke agent-lint --skill <path>
    B->>L: Run static analysis
    L-->>C: JSON (Admission Gates, Structure)
    C->>V: Run vitest <test-path>
    V-->>C: Validation Result (Pass/Fail)
    C->>FS: Verify doc-link-graph integrity
```

The loop uses the `Admission Gates` (G1-G5) to ensure structural and security compliance before any execution [references/agent-customize/skill-review.md:77-89]().

**Rejection Criteria**:
*   **G1**: Invalid frontmatter or broken routed references [references/agent-customize/skill-review.md:84]().
*   **G2**: Insecure credential or network handling [references/agent-customize/skill-review.md:85]().
*   **G3**: Unscoped or unconfirmed side effects [references/agent-customize/skill-review.md:86]().
*   **G4**: Undeclared tools or platform-specific shell assumptions [references/agent-customize/skill-review.md:87]().

Sources: [references/agent-customize/skill-review.md:77-93](); [references/agent-customize/skill-eval.md:71-82]()

## Validation Gates

Validation is performed using three primary tiers of checks:

1.  **Static Analysis**: `node scripts/better-harness.mjs agent-lint --profile agent-assets-review --skill <skill-path> --json` [references/agent-customize/skill-eval.md:41-45]().
2.  **Structural Integrity**: `node scripts/doc-link-graph/cli.mjs skills/<name>` ensures all internal references are reachable [references/agent-customize/skill-eval.md:75]().
3.  **Functional Verification**: `npx vitest run test/skills-docs/` verifies the skill contract against the repository's documentation standards [references/agent-customize/skill-eval.md:73-74]().

Sources: [references/agent-customize/skill-eval.md:39-82](); [docs/specs/2026-08-04-skill-evaluation-execution.md:17-33]()

---

# Page: skill-review & triangulate-spec-review Skills

# skill-review & triangulate-spec-review Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [docs/specs/2026-08-04-skill-evaluation-execution.md](docs/specs/2026-08-04-skill-evaluation-execution.md)
- [references/agent-customize/routing.md](references/agent-customize/routing.md)
- [references/agent-customize/skill-eval.md](references/agent-customize/skill-eval.md)
- [references/agent-customize/skill-review.md](references/agent-customize/skill-review.md)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/agent-customize.md](skills/better-harness/references/agent-customize.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The `skill-review` and `triangulate-spec-review` skills provide a formal audit protocol for evaluating agentic assets and architectural specifications. These skills move away from subjective prose reviews toward an **execution contract** model, where artifacts are assessed based on their ability to guide an AI agent through a predictable, verifiable workflow without context waste or ownership ambiguity.

## skill-review Audit Protocol

The `skill-review` skill is designed to audit Codex, Qoder, or repository-local skills [skills/better-harness/SKILL.md:2-3](). It treats a skill not as documentation, but as a functional contract that dictates how an agent enters, delegates, and verifies work [skills/better-harness/SKILL.md:8-9]().

### Lead Agent Model & Validation Lifecycle
The review follows a strict **Lead Agent** model where a single agent owns the final calibration and file edits, while subagents are used only as independent evaluation surfaces [skills/better-harness/SKILL.md:71-73]().

**Workflow Steps:**
1.  **Scope Resolution:** Identify the target `SKILL.md` and its linked resources [skills/better-harness/SKILL.md:11-13]().
2.  **Ownership Mapping:** Trace the chain from entrypoint to templates and scripts to identify which file owns workflow, output structure, and runtime rules [references/agent-customize/routing.md:9-29]().
3.  **Audit:** Apply the `Admission Gates` and `100-Point Scorecard` lenses [references/agent-customize/skill-review.md:77-109]().
4.  **Patching:** Edit only the smallest owning files, keeping ephemeral helpers outside the core `SKILL.md` [skills/better-harness/SKILL.md:130-132]().
5.  **Gate Validation:** Use the `agent-lint` capability to prove structural integrity [references/agent-customize/skill-eval.md:41-45]().

### Skill Quality & Evidence Scoring
Skills are graded on three independent axes to separate static quality from demonstrated utility [references/agent-customize/skill-review.md:10-16]():

| Result Type | Values | Purpose |
| :--- | :--- | :--- |
| **Admission** | `PASS`, `CONDITIONAL`, `REJECTED` | Safety and distribution readiness [references/agent-customize/skill-review.md:18-19](). |
| **Quality Score** | `0-100` | Measures routing, task lift, and robustness [references/agent-customize/skill-review.md:20-21](). |
| **Evidence Level** | `E0` to `E3` | States how much of the score is demonstrated vs. inferred [references/agent-customize/skill-review.md:22-23](). |

**Evidence Ceilings:**
*   **E0 (Static):** Max score 59. Based on `agent-lint` and static analysis [references/agent-customize/skill-eval.md:60-62]().
*   **E1 (Smoke):** Requires a single starter run [references/agent-customize/skill-eval.md:113-115]().
*   **E2 (Standard):** Requires benchmarks and baseline comparisons [references/agent-customize/skill-review.md:31]().

**Sources:**
*   [skills/better-harness/SKILL.md:1-135]()
*   [references/agent-customize/skill-review.md:1-125]()
*   [references/agent-customize/skill-eval.md:1-165]()
*   [docs/specs/2026-08-04-skill-evaluation-execution.md:1-79]()

---

## triangulate-spec-review Skill

The `triangulate-spec-review` skill automates the evaluation of architecture specs and ADRs by running multiple independent AI reviewers against the same artifact to find convergent risks.

### Triad Review Loop
The skill employs a "Triad" approach, typically involving three different agents (e.g., Claude, Qoder, and Cursor/Agent) to minimize individual model bias.

#### Data Flow: Spec Triangulation Flow
The following diagram illustrates the flow from the lead agent through the `run-triad-review.mjs` script to the individual host adapters.

**Diagram: Spec Triangulation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        SpecMD["Architecture Spec (.md)"]
    end

    subgraph "Code Entity Space"
        LeadAgent["Lead Agent (triangulate-spec-review)"]
        Script["run-triad-review.mjs"]
        
        subgraph "Reviewer Surface"
            Claude["claude (Host CLI)"]
            Qoder["qodercli (Host CLI)"]
            Cursor["agent (Cursor CLI)"]
        end
        
        Reconciler["Synthesis & Normalization"]
    end

    User --> LeadAgent
    LeadAgent -->|"--target path"| Script
    Script -->|buildPrompt()| Claude
    Script -->|buildPrompt()| Qoder
    Script -->|buildPrompt()| Cursor
    
    Claude -->|JSON Output| Reconciler
    Qoder -->|JSON Output| Reconciler
    Cursor -->|JSON Output| Reconciler
    
    Reconciler -->|Findings JSON| LeadAgent
    LeadAgent -->|Smallest Owning Patch| SpecMD
```

### The Evaluation Pipeline
The skill utilizes the `agent-lint` and `plugin-eval` tools to provide a deterministic assessment of agent assets [references/agent-customize/skill-eval.md:11-16]().

**Diagram: Skill Evaluation Data Pipeline**
```mermaid
graph LR
    subgraph "Input Artifacts"
        SKILL["SKILL.md"]
        Refs["references/*.md"]
    end

    subgraph "Capability: Agent Customize"
        Lint["scripts/better-harness.mjs agent-lint"]
        Baseline["scripts/coding-agent-practices/asset-baseline.mjs"]
    end

    subgraph "External Tooling"
        PEval["plugin-eval CLI"]
    end

    SKILL --> Lint
    Refs --> Lint
    Lint -->|E0 Evidence| Report["Normalization (skill-eval.md)"]
    PEval -->|JSON Result| Report
    Baseline -->|Freshness/Inventory| Report
```

### Implementation: skill-eval.md Execution
The `skill-eval.md` reference defines the project-local command sequence for target resolution [references/agent-customize/skill-eval.md:41-55]():

1.  **Static Collection:** Runs `agent-lint` with the `--profile agent-assets-review` flag [references/agent-customize/skill-eval.md:44]().
2.  **External Analysis:** Invokes `plugin-eval analyze` to generate a `evaluation-result.json` [references/agent-customize/skill-eval.md:52]().
3.  **Budgeting:** Uses `explain-budget` to estimate token consumption (trigger vs. invoke vs. deferred) [references/agent-customize/skill-eval.md:54]().
4.  **Benchmarking:** Prepares dynamic scenarios via `init-benchmark` [references/agent-customize/skill-eval.md:89]().

### Freshness and Sampling
To maintain context economy, the system samples at most 16 owner routes, ordered by descending filesystem modification time [docs/specs/2026-08-03-asset-route-selection-freshness.md:14-15](). The `asset-baseline` compactor collects this metadata through an injectable stat seam to ensure the Lead Agent reviews the most current evidence [docs/specs/2026-08-03-asset-route-selection-freshness.md:30-31]().

**Sources:**
*   [references/agent-customize/skill-eval.md:41-130]()
*   [docs/specs/2026-08-03-asset-route-selection-freshness.md:1-52]()
*   [references/agent-customize/routing.md:94-100]()

---

# Page: References & Guidance Library

# References & Guidance Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/better-harness-doc-links.mmd](docs/better-harness-doc-links.mmd)
- [docs/specs/2026-08-04-bootstrap-reference-domain.md](docs/specs/2026-08-04-bootstrap-reference-domain.md)
- [references/README.md](references/README.md)
- [references/agent-customize/README.md](references/agent-customize/README.md)
- [references/bootstrap/README.md](references/bootstrap/README.md)
- [references/bootstrap/examples/README.md](references/bootstrap/examples/README.md)
- [references/bootstrap/examples/backend-service-spec.md](references/bootstrap/examples/backend-service-spec.md)
- [references/bootstrap/examples/frontend-web-spec.md](references/bootstrap/examples/frontend-web-spec.md)
- [references/bootstrap/examples/mobile-app-spec.md](references/bootstrap/examples/mobile-app-spec.md)
- [references/bootstrap/spec-structure.md](references/bootstrap/spec-structure.md)
- [skills/better-harness/references/support-bootstrap.md](skills/better-harness/references/support-bootstrap.md)

</details>



The `references/` directory serves as the human-readable guidance layer for the Better Harness ecosystem. While `scripts/` contain the executable logic and `models/` define the scoring rubrics, the **References & Guidance Library** provides the prose, patterns, and diagnostic checklists that bridge "Natural Language Space" to "Code Entity Space" [references/README.md:1-5]().

This library is organized into five primary domains, each serving a specific phase of the Agent Work Loop and repository lifecycle.

### Domain Routing & Structure

The library is partitioned to allow specialized agents to load only the guidance relevant to their specific evidence pass [references/README.md:6-22]().

```mermaid
graph TD
    subgraph "Natural Language Space (Guidance)"
        R["references/"] --> SE["8.1 Session Evidence"]
        R --> PH["8.2 Project Harness"]
        R --> AC["8.3 Agent Customize"]
        R --> LE["8.4 Loop Engineering"]
        R --> BS["8.5 Bootstrap"]
    end

    subgraph "Code Entity Space (Execution)"
        SE_S["scripts/session-analysis/"]
        PH_S["scripts/core-change-watch/"]
        AC_S["scripts/agent-customize/"]
        LE_S["skills/harness-skill-creator/"]
        BS_S["support-bootstrap.md"]
    end

    SE -.-> SE_S
    PH -.-> PH_S
    AC -.-> AC_S
    LE -.-> LE_S
    BS -.-> BS_S

    style R stroke-width:2px
```
**Sources:** [references/README.md:6-22](), [docs/better-harness-doc-links.mmd:4-51]()

---

### 8.1 Session Evidence References
This domain provides guidance on interpreting the behavioral artifacts of a task episode. It defines how to move from raw transcripts to structured "facts" and "facets." It supports the `session-analysis` capability by providing checklists for session discovery and usage efficiency.

*   **Key Focus:** Diagnostics for session-insights-reports and normalizing behavior across different AI hosts [references/session-evidence/README.md]().
*   **For details, see [Session Evidence References](#8.1).**

**Sources:** [references/README.md:8-9](), [docs/better-harness-doc-links.mmd:49-51]()

### 8.2 Project Harness References
These references cover the static "Readiness" of the repository. They define the standards for `design-md-contracts`, observability, and the recovery evidence required for reliable delivery. This section guides the `core-change-watch` and `git-hooks` logic.

*   **Key Focus:** Sensitive code identification, project-overlay guidance, and the review-trigger protocol [references/project-harness/README.md]().
*   **For details, see [Project Harness References](#8.2).**

**Sources:** [references/README.md:10-11](), [docs/better-harness-doc-links.mmd:44-48]()

### 8.3 Agent Customize References
This domain acts as the routing switchboard for AI host configurations. It provides the guidance for reviewing `AGENTS.md`, discovering skills, and evaluating MCP (Model Context Protocol) or memory assets. It bridges the gap between the repository and the specific capabilities of Claude, Codex, Qoder, or Cursor.

*   **Key Focus:** Knowledge asset reviews, platform-specific guidance, and the global-assets inventory [references/agent-customize/README.md:8-19]().
*   **For details, see [Agent Customize References](#8.3).**

**Sources:** [references/agent-customize/README.md:1-20](), [references/README.md:12-14]()

### 8.4 Loop Engineering References
Loop Engineering is the "Learning Capture" engine of Better Harness. These references provide the blueprints and state ledgers for turning recurring manual work into automated "Loops." It includes the patterns for loop-discovery and automation-readiness.

*   **Key Focus:** Loop-spec-cards, demand-source analysis, and the loop-primitives library [references/loop-engineering/README.md]().
*   **For details, see [Loop Engineering References](#8.4).**

**Sources:** [references/README.md:18-20](), [docs/better-harness-doc-links.mmd:41-43]()

### 8.5 Bootstrap References
The Bootstrap domain handles the "0 -> 1" move for projects lacking an established coding-agent harness. It treats the specification as the first harness asset, providing a rigorous structure to prevent underspecified requests [references/bootstrap/README.md:11-16]().

*   **Key Focus:** Specification structure contracts (`BR-*`/`E-*`/`AC-*` schemes) and stack-specific calibration examples for backend, frontend, and mobile [references/bootstrap/README.md:35-42]().
*   **For details, see [Bootstrap References](#8.5).**

**Sources:** [references/bootstrap/README.md:1-23](), [docs/specs/2026-08-04-bootstrap-reference-domain.md:9-22]()

---

### Guidance to Code Mapping

The following diagram illustrates how specific guidance documents in `references/` inform the automated checks and CLI outputs in the `scripts/` directory.

```mermaid
sequenceDiagram
    participant U as User / Agent
    participant R as references/ (Guidance)
    participant S as scripts/ (Code)
    participant O as Output (Report)

    U->>S: better-harness report
    S->>R: Load "design-md-contract" [references/project-harness/design-md-contract.md]
    S->>S: Validate README.md / DESIGN.md
    S->>R: Load "spec-structure.md" [references/bootstrap/spec-structure.md]
    S->>S: scripts/session-analysis/platforms/
    S->>O: Render findings.json
    O->>U: Display Score & Next Steps
```
**Sources:** [references/bootstrap/spec-structure.md:1-7](), [skills/better-harness/references/support-bootstrap.md:33-40](), [references/README.md:24-28]()

---

# Page: Session Evidence References

# Session Evidence References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/session-evidence/sessions-diagnostics.md](references/session-evidence/sessions-diagnostics.md)
- [scripts/session-analysis.mjs](scripts/session-analysis.mjs)

</details>



The Session Evidence capability is a diagnostic and analytical engine designed to extract, normalize, and interpret agent activity from diverse host platforms. It serves as the primary data source for the **Agent Work Loop** analysis, providing the raw evidence required to evaluate Task Episodes, tool usage efficiency, and lifecycle dimension scores.

## Overview and Purpose

Session Evidence bridges the gap between raw platform logs (e.g., Claude Code JSONL transcripts, Cursor chat metadata) and the standardized **Task Episode** contract used by the Better Harness evaluation model. It provides visibility into:

1.  **Session Discovery**: Locating relevant agent activity within the current workspace across supported platforms [references/session-evidence/sessions-diagnostics.md:14-15]().
2.  **Normalization**: Mapping platform-specific events (tool calls, assistant responses, shell executions) into a provider-neutral event stream [references/session-evidence/sessions-diagnostics.md:29-31]().
3.  **Fact Extraction**: Identifying privacy-safe "facts" such as model usage, token counts, and tool success rates [references/session-evidence/sessions-diagnostics.md:26-27]().
4.  **Efficiency Insights**: Generating usage-efficiency guidance based on observed patterns like redundant tool calls or high-latency operations [references/session-evidence/sessions-diagnostics.md:20-21]().

**Sources:** [references/session-evidence/sessions-diagnostics.md:1-31](), [scripts/session-analysis.mjs:1-20]()

---

## Data Flow: Raw Logs to Normalized Events

The transformation process involves discovery, expansion, and normalization. The `SessionAnalyzer` handles the transition from raw platform records to a structured diagnostic envelope.

### Session Analysis Normalization Pipeline

Title: "Session Analysis Normalization Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space (User/Agent Activity)"
        UserPrompt["User Prompt"]
        AgentToolCall["Agent Tool Call"]
        ToolOutput["Tool Execution Output"]
    end

    subgraph "Platform Log Space (Raw Data)"
        ClaudeLogs["~/.claude/projects/*.jsonl"]
        CursorLogs["chats/*/meta.json + transcripts"]
        QoderLogs["Qoder Session DB"]
    end

    subgraph "Code Entity Space (scripts/session-analysis/)"
        Discovery["main() in analyzer.mjs"]
        ProviderAdapter["Platform Provider Adapter"]
        Normalization["Normalization (One-to-Many)"]
        EventContract["Provider-Neutral Event Contract"]
    end

    UserPrompt --> ClaudeLogs
    AgentToolCall --> CursorLogs
    ToolOutput --> QoderLogs

    ClaudeLogs --> Discovery
    CursorLogs --> Discovery
    QoderLogs --> Discovery

    Discovery --> ProviderAdapter
    ProviderAdapter --> Normalization
    Normalization --> EventContract
    
    EventContract --> Findings["Session Insights / Harness Findings"]
```
**Sources:** [scripts/session-analysis.mjs:25-33](), [references/session-evidence/sessions-diagnostics.md:8-31](), [references/session-evidence/sessions-diagnostics.md:112-114]()

---

## Supported Platform Providers

The system supports a wide matrix of coding agents, treating them as read-only providers for diagnostic evidence.

| Provider | Data Sources | Command Example |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/projects` JSONL | `node scripts/session-analysis.mjs facets --platform claude` |
| **Cursor** | `chats/*` metadata + transcripts | `node scripts/session-analysis.mjs facets --platform cursor` |
| **Qoder** | Internal session database | `node scripts/session-analysis.mjs facets --platform qoder` |
| **Others** | Codex, Qwen, Copilot, Pi, Kimi, WorkBuddy, Grok | See `SUPPORTED_SESSION_PLATFORMS` in `analyzer.mjs` |

### Workspace Isolation and Privacy
The analysis engine enforces strict workspace isolation. Diagnostics must always pass the absolute target workspace [references/session-evidence/sessions-diagnostics.md:43-44](). The `facts --debug` route is restricted to local operators only, as it exposes raw session IDs and locators that must not be included in broad transcript dumps or external reports [references/session-evidence/sessions-diagnostics.md:33-39]().

**Sources:** [references/session-evidence/sessions-diagnostics.md:41-46](), [references/session-evidence/sessions-diagnostics.md:33-39](), [scripts/session-analysis.mjs:32-33]()

---

## CLI Diagnostics and Commands

The `scripts/session-analysis.mjs` facade provides the primary interface for session discovery and evidence inspection. It acts as a thin shim for the `analyzer.mjs` implementation [scripts/session-analysis.mjs:3-9]().

### Core CLI Capabilities
- **`sources`**: Discover evidence roots for a workspace [references/session-evidence/sessions-diagnostics.md:14-15]().
- **`facets`**: Session list with event counts and time ranges [references/session-evidence/sessions-diagnostics.md:17-18]().
- **`insights`**: Compact insight cards and action candidates, including `longSessions` identification [references/session-evidence/sessions-diagnostics.md:20-21](), [references/session-evidence/sessions-diagnostics.md:68-69]().
- **`facts`**: Diagnose the facts admission funnel (admission, omitted, coverage) [references/session-evidence/sessions-diagnostics.md:26-27](), [references/session-evidence/sessions-diagnostics.md:35-36]().
- **`show`**: Read single session events with optional `--include-command-text` and `--include-user-text` for deep local inspection [references/session-evidence/sessions-diagnostics.md:24-25](), [references/session-evidence/sessions-diagnostics.md:29-31]().

**Sources:** [scripts/session-analysis.mjs:11-18](), [references/session-evidence/sessions-diagnostics.md:6-31]()

---

## Session Evidence in the Harness Loop

Session analysis is a critical research step when assessing platform practices, workflow friction, or repeated coding-agent behaviors [references/session-evidence/sessions-diagnostics.md:51-55]().

### Evidence Integration Map

Title: "Session Evidence to Harness Report Flow"
```mermaid
graph LR
    subgraph "Session Analysis Capability (scripts/session-analysis/)"
        SA["analyzer.mjs: main()"]
        Norm["Normalization Logic"]
        Facts["Privacy-Safe Facts"]
    end

    subgraph "Harness Analysis Capability"
        EB["Evidence Bundle Collection"]
        RR["Report Run Orchestrator"]
        Findings["Harness Findings (JSON)"]
    end

    SA --> Norm
    Norm --> Facts
    Facts --> EB
    EB --> RR
    RR --> Findings
    
    subgraph "Output Artifacts"
        HTML["report.html"]
        MD["report.md"]
        Canvas["Qoder Canvas"]
    end

    Findings --> HTML
    Findings --> MD
    Findings --> Canvas
```

### Operational Guidance
1.  **Reconstruct Timelines**: Rebuild the timeline from audit events and transcript metadata before drawing conclusions about tool usage or model friction [references/session-evidence/sessions-diagnostics.md:112-114]().
2.  **Separate Evidence Ledgers**: Report one platform at a time. Keep separate ledgers for every in-scope provider and compare only after individual source probes are complete [references/session-evidence/sessions-diagnostics.md:93-95]().
3.  **Outcome-Review Leads**: Use `long-active-review` as a lead to classify task families and friction before recommending delegation or tool changes [references/session-evidence/sessions-diagnostics.md:88-90]().

**Sources:** [references/session-evidence/sessions-diagnostics.md:57-100](), [references/session-evidence/sessions-diagnostics.md:104-125]()

---

# Page: Project Harness References

# Project Harness References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-30-core-change-watch-profile-and-current-paths.md](docs/specs/2026-07-30-core-change-watch-profile-and-current-paths.md)
- [docs/specs/2026-07-30-html-cjk-line-breaking.md](docs/specs/2026-07-30-html-cjk-line-breaking.md)
- [docs/specs/2026-07-30-html-dimension-progressbar-semantics.md](docs/specs/2026-07-30-html-dimension-progressbar-semantics.md)
- [docs/specs/2026-07-30-html-summaryfacts-episode-coverage.md](docs/specs/2026-07-30-html-summaryfacts-episode-coverage.md)
- [docs/specs/2026-07-30-session-population-binding.md](docs/specs/2026-07-30-session-population-binding.md)
- [docs/specs/2026-08-04-drive-plane-selection.md](docs/specs/2026-08-04-drive-plane-selection.md)
- [docs/specs/2026-08-04-verification-environment-design.md](docs/specs/2026-08-04-verification-environment-design.md)
- [docs/specs/2026-08-04-verify-intent-and-repair-loop.md](docs/specs/2026-08-04-verify-intent-and-repair-loop.md)
- [references/project-harness/README.md](references/project-harness/README.md)
- [references/project-harness/agent-verify-loop.md](references/project-harness/agent-verify-loop.md)
- [references/project-harness/core-change-watch.md](references/project-harness/core-change-watch.md)
- [references/project-harness/sensitive-write-boundary.md](references/project-harness/sensitive-write-boundary.md)
- [references/project-harness/ui-and-system-drivers.md](references/project-harness/ui-and-system-drivers.md)
- [references/project-harness/verification-environment.md](references/project-harness/verification-environment.md)

</details>



This page provides technical documentation for the `references/project-harness/` directory, which serves as the guidance layer for the **Project Harness** dimension of the Agent Work Loop. These references define the standards for project-level assets, including change-watch mechanisms, verification loops, environment construction, and operational safety. They ensure that AI agents operate within a project-aware context, maintaining architectural integrity and autonomous reliability [references/project-harness/README.md:1-21]().

### 1. Agent Verify Loop (Cross-Stack Framework)
The **Agent Verify Loop** is a stack-neutral framework designed to enable coding agents to check their own work autonomously. It generalizes data-driven case discovery, regression skeletons, and repair loops for backend services, UIs, mobile apps, and data pipelines [references/project-harness/agent-verify-loop.md:3-9]().

#### The Four Planes of Verification
Verification is separated into four distinct planes to prevent script sprawl and ensure coverage [references/project-harness/agent-verify-loop.md:72-81]().

| Plane | Question | Durable Asset |
| :--- | :--- | :--- |
| **Discover** | What must be verified? | Reviewed case inventory |
| **Exercise** | How is one case driven? | Trigger commands / data factories |
| **Judge** | How is the outcome checked? | Parameterized verification probe |
| **Scope** | Which cases run for this change? | Diff-to-case matching rule |

#### The Repair Loop
When a verdict is non-passing (`fail`, `unobserved`, or `blocked`), the harness enters a Diagnose-Repair-Revalidate sequence [references/project-harness/agent-verify-loop.md:38-39]().
1. **Reproduce**: Run the same case identity.
2. **Localize**: Use the cheapest sufficient diagnostics.
3. **Repair**: Attribute to the smallest correct owner and fix.
4. **Rerun**: Execute the exact same case and judging mode.
5. **Bound**: Stop after a pre-agreed round count to avoid infinite loops or assertion loosening [docs/specs/2026-08-04-verify-intent-and-repair-loop.md:112-121]().

**Sources:** [references/project-harness/agent-verify-loop.md:70-138](), [docs/specs/2026-08-04-verify-intent-and-repair-loop.md:15-22]()

---

### 2. Verification Environment & Fidelity Ladder
When a real environment is unavailable or unsafe, the harness constructs the smallest environment that preserves the behavior needed by the **Verification Claim** [references/project-harness/verification-environment.md:3-7]().

#### Fidelity Ladder (L0–L5)
Agents select the lowest rung that preserves the behavior under judgment [references/project-harness/verification-environment.md:117-132]().

*   **L0 Preflight**: Static checks, lint, and types.
*   **L1 In-Process**: Fakes or spies at narrow collaborator boundaries.
*   **L2 Virtualized**: Local protocol servers (e.g., WireMock) for encoding/error handling.
*   **L3 Isolated Real**: Ephemeral real databases (Testcontainers) or isolated browsers.
*   **L4 Authorized Sandbox**: Provider-managed staging environments.
*   **L5 Production Boundary**: Controlled real boundary sampling.

**Sources:** [references/project-harness/verification-environment.md:120-132](), [docs/specs/2026-08-04-verification-environment-design.md:36-40]()

---

### 3. UI and System Drivers (D0–D4)
The **Drive Plane Ladder** defines where the agent injects control. Isolation moves inversely to session realism [references/project-harness/ui-and-system-drivers.md:72-76]().

| Plane | Control-Plane Location | Technology Examples |
| :--- | :--- | :--- |
| **D0** | In-process render tree | jsdom, Testing-library |
| **D1** | Automation protocol | Playwright, Puppeteer (CDP) |
| **D2** | Attached agent | MCP servers attached to running browser |
| **D3** | OS Input/Accessibility | PyAutoGUI, Computer-use model loops |
| **D4** | Physical/Device | ADB, XCUITest, physical device farms |

**Code Entity Association: Drive Axes**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["Verification Claim"]
        Safety["Isolation Requirements"]
    end

    subgraph "Code Entity Space"
        D1["D1: Automation-protocol driver"]
        D3["D3: OS input driver"]
        DecisionSource["Decision Source: Script vs Model"]
        SessionOrigin["Session Origin: Fresh vs Real Profile"]
    end

    Intent --> DecisionSource
    Safety --> SessionOrigin
    D1 -- "Structural Evidence (DOM)" --> DecisionSource
    D3 -- "Visual Evidence (Pixels)" --> DecisionSource
```
**Sources:** [references/project-harness/ui-and-system-drivers.md:53-88](), [docs/specs/2026-08-04-drive-plane-selection.md:117-140]()

---

### 4. Operational Safeguards
The Project Harness enforces safety through explicit boundaries and lifecycle triggers.

#### Sensitive Write Boundary
This is a pre-write approval gate. It stops an unconfirmed write to project-control surfaces (e.g., `.github/workflows/`, `package.json`, `hooks/`) before the diff is even created [references/project-harness/sensitive-write-boundary.md:9-17]().
*   **Rule**: The agent must propose target paths and reasons, then wait for explicit, current, and scoped user confirmation [references/project-harness/sensitive-write-boundary.md:38-46]().

#### Core Change Watch
Monitors project evolution and detects "drift" between intended architecture and implementation [references/project-harness/core-change-watch.md:1-26]().
*   **Just Recipes**: Statically parses root `justfile` entries as `kind: "just-recipe"` with `executionStatus: "unverified"` to expose entrypoints without executing them [docs/specs/2026-07-30-core-change-watch-profile-and-current-paths.md:22-26]().

#### Git Hooks & Review Triggers
*   **Blast-Radius Hook**: Analyzes symbol graphs (JS/TS, Python, Go) to score change impact [hooks/git-scripts/blast-radius/]().
*   **Review-Trigger Hook**: Fires on `Stop` events to prompt human or lead-agent review [references/project-harness/review-trigger.md]().

**Sources:** [references/project-harness/sensitive-write-boundary.md:19-31](), [docs/specs/2026-07-30-core-change-watch-profile-and-current-paths.md:18-32]()

---

### 5. Design MD Contract
The `DESIGN.md` file is a machine-readable contract used to validate UI and architectural character [references/project-harness/design-md-contract.md]().

**Data Flow: Design Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Change button color'"]
        DesignDoc["DESIGN.md Guidance"]
    end

    subgraph "Code Entity Space"
        Agent["Coding Agent"]
        Harness["Project Harness Agent"]
        Contract["design-md-contract.md"]
        YAML["YAML Frontmatter (Colors/Typography)"]
    end

    UserReq --> Agent
    DesignDoc --> Contract
    Contract --> YAML
    YAML --> Harness
    Harness -- "Validates" --> Agent
    Agent -- "Applies" --> CSS["Project CSS/Tokens"]
```
**Sources:** [case-studies/project-harness/design-md-complete-example.md:1-184](), [references/project-harness/design-md-contract.md]()

---

### 6. Observability & Recovery Evidence
*   **Observability**: Requires diagnostic routes and correlated runtime evidence to be discoverable [references/project-harness/observability.md]().
*   **Recovery Evidence**: Documentation and scripts for rollback and environment reset to a "porcelain" state [references/project-harness/recovery-evidence.md:1-10]().
*   **Friendly CLI**: Defines agent-friendly command contracts (e.g., machine-readable output, no interactive prompts) [references/project-harness/friendly-cli.md]().

**Sources:** [references/project-harness/README.md:28-37](), [references/project-harness/recovery-evidence.md]()

---

# Page: Agent Customize References

# Agent Customize References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts.md](docs/concepts.md)
- [docs/specs/2026-08-04-skill-evaluation-execution.md](docs/specs/2026-08-04-skill-evaluation-execution.md)
- [references/agent-customize/README.md](references/agent-customize/README.md)
- [references/agent-customize/agents-md-review.md](references/agent-customize/agents-md-review.md)
- [references/agent-customize/routing.md](references/agent-customize/routing.md)
- [references/agent-customize/skill-discovery.md](references/agent-customize/skill-discovery.md)
- [references/agent-customize/skill-eval.md](references/agent-customize/skill-eval.md)
- [references/agent-customize/skill-review.md](references/agent-customize/skill-review.md)
- [references/project-harness/design-md-contract.md](references/project-harness/design-md-contract.md)
- [skills/better-harness/references/agent-customize.md](skills/better-harness/references/agent-customize.md)

</details>



This page provides technical references for the `agent-customize/` domain, covering the configuration, review, and optimization of AI agent behavior across supported hosts (Claude Code, Codex, Qoder, Cursor, Grok, Qwen, and others). It documents the mechanisms for routing instructions, evaluating skills, and maintaining the integrity of agent-specific assets like MCP, Memory, and Hooks.

## 1. Routing Switchboard & Asset Ownership

The Agent Customize system uses a hierarchical routing strategy to ensure that agents receive relevant instructions without exceeding context limits. This is managed through the `routing.md` switchboard, which maps specific technical questions to the appropriate review reference [references/agent-customize/routing.md:1-113]().

### Implementation & Data Flow
The system inventories agent assets per host, ensuring that platform-specific guidance supplements rather than duplicates the canonical `AGENTS.md` policy [references/agent-customize/routing.md:11-28]().

| File/Asset | Role | Ownership |
| :--- | :--- | :--- |
| `AGENTS.md` | Canonical project policy and safety rules. | Project Root |
| `CLAUDE.md` | Claude-specific slash commands and permissions. | Project Root |
| `SKILL.md` | Repeatable how-to workflows with stable triggers. | `skills/` or `.agents/skills/` |
| `MCP` | External systems, tools, and data access layers. | External/Connector |
| `Memory` | Observed preferences and lessons (not raw transcripts). | User/Global Storage |
| `Hooks` | Deterministic lifecycle checks and blocking gates. | `hooks/` |

### Agent Asset Routing Logic
The following diagram illustrates how the `routing.md` switchboard resolves which reference to load based on the type of asset being reviewed.

**Title: Agent Customize Routing Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Request"
        R["User Query / Checkup Request"]
    end

    subgraph "Routing_Switchboard [references/agent-customize/routing.md]"
        R --> C{"Identify Asset Owner"}
        C -- "Rules/Instructions" --> D["agents-md-review.md"]
        C -- "Workflow/Skill" --> E["skill-review.md"]
        C -- "Memory/Recall" --> F["memory-review.md"]
        C -- "Tools/MCP" --> G["mcp-review.md"]
        C -- "Lifecycle/Hooks" --> H["hooks-review.md"]
        C -- "Platform Specific" --> I["platforms/*.md"]
    end

    subgraph "Code_Entity_Space"
        D --> D1["AGENTS.md / CLAUDE.md"]
        E --> E1["SKILL.md entrypoints"]
        F --> F1["~/.qoder/rules / memory.json"]
        G --> G1["mcp-config.json"]
        H --> H1["hooks.json.template"]
    end
```
**Sources:** [references/agent-customize/routing.md:7-75](), [references/agent-customize/README.md:1-20]().

## 2. Skill Evaluation & Quality Review

Skills are evaluated using a two-tier protocol: static analysis (`agent-lint`) and dynamic benchmarking (via `plugin-eval`).

### Skill Evaluation Execution
The evaluation process joins repository-aware static checks with deterministic local results [references/agent-customize/skill-eval.md:9-19]().

1.  **Stage 1: Static E0 Evidence**: Runs `node scripts/better-harness.mjs agent-lint` to check frontmatter, links, and progressive disclosure [references/agent-customize/skill-eval.md:39-45]().
2.  **Stage 2: Dynamic Evidence**: Uses `plugin-eval init-benchmark` to generate scenarios for Codex/model execution [references/agent-customize/skill-eval.md:83-90]().
3.  **Stage 3: Observed Usage**: Reconciles token telemetry from `usage.jsonl` to calibrate cost estimates [references/agent-customize/skill-eval.md:117-124]().

### The 100-Point Scorecard
Skills are scored across eight dimensions, weighted by their impact on agent performance [references/agent-customize/skill-review.md:100-110]().

| Dimension | Weight | Review Question |
| :--- | :---: | :--- |
| D1 Discovery/Routing | 15 | Does it trigger for realistic positive requests? |
| D2 Task Effectiveness | 25 | Does it increase assertion pass rate? |
| D3 Workflow Design | 15 | Are inputs, outputs, and recovery explicit? |
| D5 Safety/Governance | 15 | Are permissions and secrets controlled? |

**Sources:** [references/agent-customize/skill-eval.md:1-160](), [references/agent-customize/skill-review.md:1-125](), [docs/specs/2026-08-04-skill-evaluation-execution.md:9-33]().

## 3. Agent Instructions (AGENTS.md) Review

The system treats agent instruction files as **operating guides**, not documentation. They are evaluated against "Signal Budgets" and "Progressive Disclosure" rules [references/agent-customize/agents-md-review.md:7-19]().

### Review Gates
*   **Length Gate**: Root guides should ideally be `<=80` lines. Files `>180` lines are flagged as "context overload" [references/agent-customize/agents-md-review.md:53-67]().
*   **Host-Awareness**: `CLAUDE.md` should only contain Claude-specific syntax/permissions, while `AGENTS.md` holds cross-tool project facts [references/agent-customize/agents-md-review.md:72-84]().
*   **Observability Route**: Guides must provide a minimal route into the project's actual logging facade and reproduction commands [references/agent-customize/agents-md-review.md:128-146]().

**Sources:** [references/agent-customize/agents-md-review.md:1-150]().

## 4. Visual Design Contract (DESIGN.md)

For projects with UI/frontend components, `DESIGN.md` serves as a machine-readable visual contract [references/project-harness/design-md-contract.md:1-12]().

### Implementation & Validation
*   **Structure**: Requires YAML frontmatter for machine-readable tokens (colors, typography, spacing) [references/project-harness/design-md-contract.md:43-52]().
*   **Validation**: Uses `designmd lint` and `designmd export` to ensure tokens map to implementation (Tailwind/CSS) [references/project-harness/design-md-contract.md:85-98]().

**Title: DESIGN.md Integration & Validation**
```mermaid
graph LR
    subgraph "Design_Source"
        DMD["DESIGN.md (YAML Tokens)"]
    end

    subgraph "Validation_Commands [designmd CLI]"
        DMD --> L["designmd lint"]
        DMD --> E["designmd export"]
    end

    subgraph "Implementation_Targets"
        E --> T["tailwind.config.js"]
        E --> C["variables.css"]
    end

    subgraph "Agent_Context"
        DMD --> A["Relevant Context (Dimension 1)"]
    end
```
**Sources:** [references/project-harness/design-md-contract.md:1-147]().

## 5. Knowledge Assets & Asset Integrity

The `knowledge-assets-review.md` (and related `memory-review.md`, `mcp-review.md`) focus on the fifth dimension of the Agent Work Loop: **Learning Capture** [skills/better-harness/references/agent-customize.md:1-6]().

### Integrity Envelopes
The system uses a deterministic `asset-integrity` envelope to scan for governance issues [skills/better-harness/references/agent-customize.md:36-47]():
*   **Memory Collisions**: Identifies exact same-scope title collisions.
*   **Plugin Overlap**: Detects name/capability overlaps across installed plugins.
*   **Shadowing**: Identifies when a local asset overrides a global/plugin asset.

**Sources:** [skills/better-harness/references/agent-customize.md:1-118](), [references/agent-customize/routing.md:42-65]().

---

# Page: Loop Engineering References

# Loop Engineering References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md](docs/specs/2026-08-04-agent-verify-loop-cross-stack.md)
- [docs/specs/2026-08-04-agent-verify-loop-reference.md](docs/specs/2026-08-04-agent-verify-loop-reference.md)
- [models/agent-work-loop.md](models/agent-work-loop.md)
- [references/loop-engineering/learning-loop-research-basis.md](references/loop-engineering/learning-loop-research-basis.md)
- [references/loop-engineering/loop-blueprint.md](references/loop-engineering/loop-blueprint.md)

</details>



The Loop Engineering domain covers the systematic discovery, specification, and automation of repeated coding-agent work patterns. It provides the routing gates and structural primitives required to move from manual task execution to high-fidelity agent loops.

## Loop Discovery & Routing
Loop Discovery acts as the routing gate for repeated work. It prevents "recurrence inflation" by requiring strict evidence before a task is classified as an observed loop.

### Recurrence Classification
Discovery categorizes work into four distinct classes to ensure that simple task steps are not misidentified as repeatable loops:
*   **Observed Repetition:** Requires at least two distinct, comparable **Task Episodes** with normalized intent, scope, host, trigger, and validation shapes [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:17-20]().
*   **Declared Recurring:** Explicit recurring policies or cadences defined in the project harness [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:21-23]().
*   **Costly Single Task:** High-entropy or high-effort tasks that warrant automation readiness despite being single instances [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:21-23]().
*   **Entropy-Only Evidence:** Work that shows high churn but lacks the structural consistency of a Task Episode [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:21-23]().

### Discovery Logic Flow
The discovery process is read-only by default and adheres to repository boundaries unless workspace history is explicitly included [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:27-28]().

**Discovery Routing Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        "User_Goal"["'I need to run this review every time I commit'"]
    end

    subgraph "Code Entity Space (Implementation)"
        "Discovery_Gate"["Loop Discovery Route"]
        "Episode_Store"["Task Episode Contract"]
        "Evidence_State"["Canonical Evidence States"]
        "Blueprint"["loop-blueprint Skill"]
    end

    "User_Goal" --> "Discovery_Gate"
    "Discovery_Gate" --> "Episode_Store"
    "Episode_Store" -- "Compare Episodes" --> "Evidence_State"
    "Evidence_State" -- "If Recurrence Confirmed" --> "Blueprint"
```
*Sources: [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:10-28](), [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:65-68]()*

---

## Demand Source Analysis
Demand Source Analysis normalizes the "why" behind a loop. It focuses on identifying distinct Task Episodes rather than just counting commits or report rows [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:19-20]().

### Monorepo Scoping
In monorepo environments, Demand Source Analysis is path-scoped to prevent "repo-wide churn" from being incorrectly attributed to a specific package [docs/specs/2026-07-25-monorepo-workspace-support.md:33-34]().
*   **Topology Resolution:** The `workspace-topology.mjs` utility identifies the `gitRoot` and `packageRelPath` [docs/specs/2026-07-25-monorepo-workspace-support.md:77-80]().
*   **Path Filtering:** Git commands in the analysis lane (like `git log`) are restricted to the `packageRelPath` to ensure findings attribute churn correctly [docs/specs/2026-07-25-monorepo-workspace-support.md:61-62]().

---

## Loop Blueprint & Research Basis
The **Loop Blueprint** assembles discovery decisions and runtime contracts into an implementation-neutral design [references/loop-engineering/loop-blueprint.md:1-8]().

### Blueprint Planes
Blueprints are organized into four primary planes derived from engineering research [references/loop-engineering/loop-blueprint.md:43-52]():
1.  **Procedure:** The primary owner and implementation handoff [references/loop-engineering/loop-blueprint.md:69-69]().
2.  **Verifier:** Independent verification envelope, often mapping to the **Agent Verify Loop** [references/loop-engineering/loop-blueprint.md:46-46]().
3.  **Trigger:** The adapter that initiates the loop (event-driven, scheduled, or proactive) [references/loop-engineering/loop-blueprint.md:46-46]().
4.  **State & Persistence:** Durable execution fields, checkpoints, and idempotency keys [references/loop-engineering/loop-blueprint.md:49-49]().

### Research Foundations
The system's approach to learning loops is grounded in "scaffolding improvement" rather than model weight updates [references/loop-engineering/learning-loop-research-basis.md:34-35]().

**Research to Code Mapping**
```mermaid
graph LR
    subgraph "Research Concepts"
        "Trace2Skill"["Trace2Skill: Distillation"]
        "SkillOpt"["SkillOpt: Held-out Scores"]
        "EvoSkill"["EvoSkill: Pareto Frontier"]
    end

    subgraph "Code Entities"
        "Task_Episode"["Normalized Task Episodes"]
        "Intervention_Ledger"["loop-state-ledger.md"]
        "Learning_Capture"["learning-capture dimension"]
    end

    "Trace2Skill" --> "Task_Episode"
    "SkillOpt" --> "Intervention_Ledger"
    "EvoSkill" --> "Learning_Capture"
```
*Sources: [references/loop-engineering/learning-loop-research-basis.md:48-57](), [references/loop-engineering/learning-loop-research-basis.md:65-71]()*

---

## Agent Verify Loop (AVL)
The **Agent Verify Loop** is a cross-stack framework for designing verification harnesses in complex systems [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md:10-17]().

### The Four Planes of AVL
| Plane | Question | Durable Asset |
| :--- | :--- | :--- |
| **Discover** | Which cases need verification? | Data-driven case discovery [docs/specs/2026-08-04-agent-verify-loop-reference.md:21-22](). |
| **Exercise** | How is the system triggered? | Reusable regression skeleton [docs/specs/2026-08-04-agent-verify-loop-reference.md:21-22](). |
| **Judge** | How is the outcome validated? | Parameterized verification probes [docs/specs/2026-08-04-agent-verify-loop-reference.md:21-22](). |
| **Scope** | What is the impact boundary? | Diff-scoped incremental plans [docs/specs/2026-08-04-agent-verify-loop-reference.md:21-22](). |

### Verdict Honesty
The AVL enforces a four-valued verdict domain to prevent false positives: `pass | fail | unobserved | blocked` [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md:27-30](). Missing evidence is explicitly marked as `unobserved` rather than `pass` [docs/specs/2026-08-04-agent-verify-loop-reference.md:25-27]().

---

## Implementation Details: `tighten-loop-discovery-evidence`
The implementation of loop discovery was refined to prevent "inflation" (treating single-task steps as repeated work).

### Key Constraints
1.  **Normalization:** Intent and scope must be comparable across episodes [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:44-45]().
2.  **Evidence Separation:** Commits and report rows are treated as *supporting* evidence, not as primary Task Episodes [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:19-20]().
3.  **Ownership Axis:** Discovery explicitly separates "current coverage" (what exists) from "proposed owner" (who should run the loop) [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:46-47]().
4.  **Compact Output:** Discovery returns a maximum of three candidate decisions to minimize noise [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:29-30]().

### Verification
Validation is performed via:
*   **Contract Tests:** `node --test test/harness-skill.test.mjs` [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:52-52]().
*   **Doc-Link Integrity:** Regeneration of `docs/harness-doc-links.mmd` followed by `node --test test/doc-link-graph.test.mjs` [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:53-54]().
*   **Smoke Tests:** Read-only discovery against representative repositories to ensure zero "Observed repeated" loops are reported when only configured policies exist [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:71-74]().

---
*Sources: [docs/specs/2026-07-21-tighten-loop-discovery-evidence.md:1-74](), [docs/specs/2026-07-25-monorepo-workspace-support.md:1-95](), [references/loop-engineering/loop-blueprint.md:1-98](), [references/loop-engineering/learning-loop-research-basis.md:1-120](), [docs/specs/2026-08-04-agent-verify-loop-cross-stack.md:1-80](), [docs/specs/2026-08-04-agent-verify-loop-reference.md:1-80]()*

---

# Page: Bootstrap References

# Bootstrap References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/better-harness-doc-links.mmd](docs/better-harness-doc-links.mmd)
- [docs/specs/2026-08-04-bootstrap-reference-domain.md](docs/specs/2026-08-04-bootstrap-reference-domain.md)
- [references/README.md](references/README.md)
- [references/bootstrap/README.md](references/bootstrap/README.md)
- [references/bootstrap/examples/README.md](references/bootstrap/examples/README.md)
- [references/bootstrap/examples/backend-service-spec.md](references/bootstrap/examples/backend-service-spec.md)
- [references/bootstrap/examples/frontend-web-spec.md](references/bootstrap/examples/frontend-web-spec.md)
- [references/bootstrap/examples/mobile-app-spec.md](references/bootstrap/examples/mobile-app-spec.md)
- [references/bootstrap/spec-structure.md](references/bootstrap/spec-structure.md)
- [skills/better-harness/references/support-bootstrap.md](skills/better-harness/references/support-bootstrap.md)

</details>



The **Bootstrap** reference domain (section 8.5) governs the "0 → 1" journey for projects that lack an established coding-agent harness. It provides the foundational standards for navigation, specification, and risk routes required to move a project from an unmanaged state to one where coding agents can operate effectively [references/bootstrap/README.md:3-9]().

## Purpose and Scope

Bootstrap is the primary support track when a project has no existing navigation, validation, or risk routes [references/bootstrap/README.md:26-27](). It treats the **specification** as the first harness asset, prioritizing clear requirements over tooling [references/bootstrap/README.md:13-16]().

*   **Owns**: The specification structure contract (`spec-structure.md`), stable ID schemes (`BR-*`, `E-*`, `AC-*`), and stack-specific calibration examples [references/bootstrap/README.md:35-41]().
*   **Does Not Own**: Agent instruction taxonomy (owned by `agent-customize`), verification runtimes (owned by `project-harness`), or durable owner selection (owned by `loop-engineering`) [references/bootstrap/README.md:43-55]().

### Support Track Selection
The Better Harness skill selects the Bootstrap track when a user explicitly asks for initial guidance or when findings indicate missing foundational routes [skills/better-harness/references/support-bootstrap.md:8-13]().

### System-to-Code Mapping: Specification Domain
The following diagram bridges the natural language requirements of a "complete spec" to the specific code-level identifiers and structures defined in the Bootstrap domain.

Title: Bootstrap Specification Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Business Requirement"]
        B["Error Condition"]
        C["Verification Step"]
        D["UI Layout"]
    end

    subgraph "Code Entity Space (spec-structure.md)"
        E["BR-* (Business Rules)"]
        F["E-* (Exception Scenarios)"]
        G["AC-* (Acceptance Criteria)"]
        H["Surface Specification"]
    end

    A -- "Resolves to" --> E
    B -- "Maps to" --> F
    C -- "Implemented as" --> G
    D -- "Defined in" --> H

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [references/bootstrap/spec-structure.md:26-33](), [references/bootstrap/spec-structure.md:43-55]()

## Specification Structure (`spec-structure.md`)

A specification is considered "agent-executable" when an implementer never has to guess [references/bootstrap/README.md:18-22](). The domain enforces a rigid section order and identification scheme to ensure traceability.

### Required Sections
The contract defines seven primary sections. Section 3 (Surface Specification) repeats for every delivery surface (e.g., a project with a web and mobile app will have two surface sections) [references/bootstrap/spec-structure.md:12-41]().

| # | Section | Content Summary |
| :--- | :--- | :--- |
| 1 | **Requirement Overview** | Background, scope, roles, and glossary [references/bootstrap/spec-structure.md:17-19](). |
| 2 | **Data Model & Contract** | Tables, columns, service contracts, and payloads [references/bootstrap/spec-structure.md:20-22](). |
| 3 | **Surface Specification** | Skeleton, component granularity, and state machines [references/bootstrap/spec-structure.md:23-25](). |
| 4 | **Business Rules** | Numbered `BR-*` testable statements [references/bootstrap/spec-structure.md:26-27](). |
| 5 | **Exception Scenarios** | Numbered `E-*` triggers and error codes [references/bootstrap/spec-structure.md:28-30](). |
| 6 | **Acceptance Criteria** | Numbered `AC-*` Given/When/Then triples [references/bootstrap/spec-structure.md:31-33](). |
| 7 | **Decision Record** | Open questions and rejected alternatives [references/bootstrap/spec-structure.md:34-36](). |

### Completeness Gates
Before implementation begins, a specification must pass six quality gates:
1.  **Term Gate**: All domain terms used in rules must be in the glossary [references/bootstrap/spec-structure.md:61]().
2.  **Contract Gate**: All displayed fields must exist in the data model [references/bootstrap/spec-structure.md:62-63]().
3.  **Rule Gate**: Every `BR-*` must be testable [references/bootstrap/spec-structure.md:64-65]().
4.  **Exception Gate**: Every implied failure path must have an `E-*` entry [references/bootstrap/spec-structure.md:66-67]().
5.  **Coverage Gate**: Every `BR-*` and `E-*` must be referenced by at least one `AC-*` [references/bootstrap/spec-structure.md:68-69]().
6.  **Decision Gate**: No open questions can block in-scope rules [references/bootstrap/spec-structure.md:70-72]().

Sources: [references/bootstrap/spec-structure.md:12-72]()

## Stack-Specific Calibration Examples

The `examples/` directory provides non-template calibration for different delivery shapes. Each example demonstrates how the weight of sections shifts based on the technology stack [references/bootstrap/examples/README.md:31-41]().

### Example Comparison
Title: Data Flow and Risk Concentration by Stack
```mermaid
graph TD
    subgraph "Backend Service"
        BE_Risk["Section 2: Interface Contract"]
        BE_Data["RPC/REST Contracts"]
    end

    subgraph "Frontend Web"
        FE_Risk["Section 3: State Machine"]
        FE_Data["Consumed Contracts"]
    end

    subgraph "Mobile App"
        MOB_Risk["Section 4: Offline/Sync Rules"]
        MOB_Data["Local SQLite Store"]
    end

    BE_Risk --- BE_Data
    FE_Risk --- FE_Data
    MOB_Risk --- MOB_Data
```
Sources: [references/bootstrap/examples/README.md:31-41]()

### 1. Backend Service (`backend-service-spec.md`)
Focuses on a merchant settlement service. Risk is concentrated in the interface contract and idempotency [references/bootstrap/examples/backend-service-spec.md:3-5]().
*   **Key Entities**: `settlement_statement` table [references/bootstrap/examples/backend-service-spec.md:40](), `SettlementQueryService` RPC [references/bootstrap/examples/backend-service-spec.md:73](), and `Idempotency-Key` headers [references/bootstrap/examples/backend-service-spec.md:84]().
*   **Surface Repetition**: Instantiates section 3 twice for the "Operations Console" and "Merchant Mini-Program" [references/bootstrap/examples/backend-service-spec.md:93-126]().

### 2. Frontend Web (`frontend-web-spec.md`)
Focuses on a bulk review queue. Risk is concentrated in the view state machine (`Idle`, `Loading`, `Submitting`, `Reviewing Outcome`) [references/bootstrap/examples/frontend-web-spec.md:91-105]().
*   **Component Granularity**: Defines strict boundaries for the *Filter bar*, *Item table*, and *Selection toolbar* [references/bootstrap/examples/frontend-web-spec.md:78-89]().
*   **Interaction Constraints**: Specifies that filter changes must clear the current selection to prevent acting on invisible rows [references/bootstrap/examples/frontend-web-spec.md:123-124]().

### 3. Mobile App (`mobile-app-spec.md`)
Focuses on offline field inspection. Introduces risks unique to mobile: optional network, revocable permissions, and background sync bounds [references/bootstrap/examples/mobile-app-spec.md:3-7]().
*   **Local Store**: Defines a `report` table in SQLite with a `local_id` (UUID) to ensure identity before server sync [references/bootstrap/examples/mobile-app-spec.md:41-53]().
*   **Sync Engine**: A non-UI component that owns queueing, retry, and conflict marking [references/bootstrap/examples/mobile-app-spec.md:95-96]().
*   **Version Gating**: The sync response includes `minSupportedAppVersion` to notify obsolete clients during normal operations [references/bootstrap/examples/mobile-app-spec.md:77-78]().

Sources: [references/bootstrap/examples/backend-service-spec.md](), [references/bootstrap/examples/frontend-web-spec.md](), [references/bootstrap/examples/mobile-app-spec.md]()

---

# Page: Templates

# Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-codex-report-actions.md](docs/specs/2026-07-28-codex-report-actions.md)
- [docs/specs/2026-07-30-html-finding-fix-callback.md](docs/specs/2026-07-30-html-finding-fix-callback.md)
- [docs/specs/2026-07-30-routing-workbuddy-host.md](docs/specs/2026-07-30-routing-workbuddy-host.md)
- [docs/specs/2026-08-01-html-usage-activity-date-alignment.md](docs/specs/2026-08-01-html-usage-activity-date-alignment.md)
- [docs/specs/2026-08-11-codex-long-session-tool-traces.md](docs/specs/2026-08-11-codex-long-session-tool-traces.md)
- [scripts/harness-analysis/renderers/html-interactions.mjs](scripts/harness-analysis/renderers/html-interactions.mjs)
- [scripts/harness-analysis/renderers/html.mjs](scripts/harness-analysis/renderers/html.mjs)
- [templates/reporting/html-visual.md](templates/reporting/html-visual.md)
- [templates/reporting/routing.md](templates/reporting/routing.md)

</details>



The `templates/` directory defines the visual and structural contracts for all generated reports within the Better Harness ecosystem. It separates the **structure** of the report (what sections exist and what data they contain) from the **style** (the visual persona and formatting directives).

This separation allows the `scripts/harness-analysis/` capability to render findings into multiple formats—such as portable HTML, Qoder Canvas, or Markdown—while applying distinct analytical "lenses" (e.g., an Executive Dashboard vs. an Engineering Diagnosis) without altering the underlying data contract [templates/reporting/routing.md:1-5]().

### Template Architecture

The template system is governed by two primary sub-directories:

| Component | Location | Role |
| :--- | :--- | :--- |
| **Reporting** | `templates/reporting/` | Defines the physical structure, output routes, and field roles for the findings [templates/reporting/routing.md:7-13](). |
| **Style** | `templates/style/` | Defines the visual "grammar" and analytical persona used during rendering [templates/reporting/routing.md:12](). |

The following diagram illustrates how the rendering logic bridges these templates to produce final artifacts:

**Report Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Directives)"
        STYLE_MD["templates/style/*.md (Visual Style)"]
        STRUCT_MD["templates/reporting/report-structure.md (Skeleton)"]
    end

    subgraph "Code Entity Space (Execution)"
        FINDINGS_JSON["findings.json (Data)"]
        ROUTING_GATE["templates/reporting/routing.md (Logic)"]
        HTML_RENDERER["scripts/harness-analysis/renderers/html.mjs"]
    end

    FINDINGS_JSON --> HTML_RENDERER
    ROUTING_GATE --> HTML_RENDERER
    STYLE_MD --> HTML_RENDERER
    STRUCT_MD --> HTML_RENDERER

    HTML_RENDERER --> OUTPUT_HTML["report.html (Self-contained)"]
    HTML_RENDERER --> OUTPUT_MD["report.md (Markdown)"]
```
Sources: [templates/reporting/routing.md:7-13](), [templates/reporting/html-visual.md:1-9](), [scripts/harness-analysis/renderers/html.mjs:1-5]()

---

## 9.1 Reporting Templates
The reporting templates define the "contract" for what a Better Harness report is. This includes the mandatory Markdown sections, the JSON schema for findings, and the logic for selecting output formats based on the host environment (e.g., Claude Code, Codex, Qoder, or Cursor).

Key components include:
*   **Output Routing**: A switchboard that selects report structure and mode. For example, Claude Code and Codex are routed to the Portable HTML route [templates/reporting/routing.md:28-34]().
*   **HTML Visuals**: Defines the `report.html` contract, ensuring it remains self-contained with zero remote assets or network calls [templates/reporting/html-visual.md:35-45]().
*   **Interactive Data**: The `html-interactions.mjs` module provides local "Copy AI Fix" functionality, allowing users to transport findings back to the coding agent without a host bridge [scripts/harness-analysis/renderers/html-interactions.mjs:118-136]().

For details on how data is structured and routed, see **[Reporting Templates](#9.1)**.

Sources: [templates/reporting/routing.md:1-34](), [templates/reporting/html-visual.md:1-50](), [scripts/harness-analysis/renderers/html-interactions.mjs:1-136]()

---

## 9.2 Style Templates
Style templates provide the visual and analytical "persona" for the report. Unlike reporting templates, which define structure, style templates use a **directive-only grammar** to influence how the AI emphasizes certain findings.

The style system supports eight distinct personas, including:
*   **Engineering Diagnosis**: Focused on technical debt and implementation risks.
*   **Executive Dashboard**: High-level summaries of software fluency and delivery impact.
*   **Audit Scorecard**: Strict adherence to the Agent Work Loop scoring rules.
*   **Transformation Playbook**: Focused on organizational change and maturity.

The selected style file (e.g., `templates/style/analyst.md`) owns the visual grammar, while the physical renderer (e.g., `html.mjs`) handles the implementation of that grammar into specific formats like SVG charts or finding cards [templates/reporting/html-visual.md:7-9](), [templates/reporting/routing.md:12]().

For details on the visual styles and their grammars, see **[Style Templates](#9.2)**.

Sources: [templates/reporting/routing.md:12](), [templates/reporting/html-visual.md:7-9](), [scripts/harness-analysis/renderers/html.mjs:128-143]()

---

# Page: Reporting Templates

# Reporting Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-codex-report-actions.md](docs/specs/2026-07-28-codex-report-actions.md)
- [docs/specs/2026-07-30-html-finding-fix-callback.md](docs/specs/2026-07-30-html-finding-fix-callback.md)
- [docs/specs/2026-07-30-routing-workbuddy-host.md](docs/specs/2026-07-30-routing-workbuddy-host.md)
- [docs/specs/2026-08-01-html-usage-activity-date-alignment.md](docs/specs/2026-08-01-html-usage-activity-date-alignment.md)
- [docs/specs/2026-08-11-codex-long-session-tool-traces.md](docs/specs/2026-08-11-codex-long-session-tool-traces.md)
- [scripts/harness-analysis/renderers/html-interactions.mjs](scripts/harness-analysis/renderers/html-interactions.mjs)
- [scripts/harness-analysis/renderers/html.mjs](scripts/harness-analysis/renderers/html.mjs)
- [templates/reporting/html-visual.md](templates/reporting/html-visual.md)
- [templates/reporting/routing.md](templates/reporting/routing.md)

</details>



Reporting templates in `better-harness` define the contract for how AI-generated findings are structured, routed, and visualized. The system separates the **logical finding data** (JSON) from the **presentation layer** (Markdown, HTML, and Qoder Canvas), allowing for portable evidence that maintains high signal-to-noise ratios.

## 1. Reporting Pipeline and Routing

The reporting pipeline is orchestrated by the `render` command, which processes findings through the `ReportRenderer` to produce various output formats based on the configuration in `routing.md`.

### Data Flow: Findings to Visuals
The system transforms raw agent observations into structured findings, which are then passed through style-specific templates.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Observations"] -- "Reasoning" --> B["Findings (Logical)"]
    end

    subgraph "CodeEntitySpace"
        B -- "harness-findings.input.json" --> C["ReportRenderer"]
        D["templates/reporting/routing.md"] -- "Select Route" --> C
        E["templates/style/*.md"] -- "Apply Theme" --> C
        C -- "renderMarkdown()" --> F["report.md (Skeleton)"]
        C -- "renderHtmlInteractionScript()" --> G["report.html (Visual)"]
        C -- "qoder-canvas.md" --> H["report.canvas.tsx (Qoder)"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [scripts/harness-analysis/renderers/html.mjs:3-5](), [templates/reporting/routing.md:1-20](), [scripts/harness-analysis/renderers/html-interactions.mjs:1-7]()

## 2. Logical Structure: `harness-findings.input.json`

This file defines the field roles and validation schema for the lead agent. It ensures that every finding has the necessary metadata for scoring and traceability.

| Field | Role | Code Entity Reference |
| :--- | :--- | :--- |
| `findings` | Array of identified issues or strengths. | `reportData.findings` |
| `aiFixPrompt` | The exact prompt to repair the finding. | `finding.aiFixPrompt` |
| `severity` | Critical, High, Medium, or Low. | `severityTone()` |
| `dimension` | Maps to one of the 5 Lifecycle Dimensions. | `isAgentWorkLoopReport` |
| `actualOutputRevision` | Version tracking for fix execution. | `expectedRevision` |

**Sources:** [scripts/harness-analysis/renderers/html.mjs:72-83](), [scripts/harness-analysis/renderers/html.mjs:128-133](), [scripts/harness-analysis/renderers/html-interactions.mjs:128-136]()

## 3. Presentation Formats

### 3.1. Markdown Skeleton (`report-structure.md`)
The Markdown template provides a portable, human-readable summary. It is optimized for "signal per token," ensuring it remains digestible within AI chat windows.
* **Trust Rules:** Every claim must be tied to a commit hash, file path, or inspected test.
* **HTML Addendum:** If an HTML visual is generated, the Markdown report appends an "HTML Companion" section pointing to `report.html` [templates/reporting/html-visual.md:84-102]().

### 3.2. Portable HTML Report (`html-visual.md`)
The HTML output is a self-contained, dashboard-style interface. It is designed to open directly from disk without remote assets or network calls [templates/reporting/html-visual.md:37-42]().

**Key Components:**
* **Interactive Fixes:** The `installHtmlReportInteractions` function enables a "Copy AI Fix" feature. If the report is opened via a `file:` URL in its original workspace, it appends a `<better-harness-fix-output>` callback for the active agent skill [scripts/harness-analysis/renderers/html-interactions.mjs:86-136]().
* **Tool Traces:** Visualizes long-session tool calls using inline SVG swimlane bubble charts, scaling bubble area by observed latency [docs/specs/2026-08-11-codex-long-session-tool-traces.md:21-27]().
* **Activity Chart:** Aligns UTC dates with activity cells in a responsive grid, ensuring no horizontal page overflow [docs/specs/2026-08-01-html-usage-activity-date-alignment.md:19-30]().

### 3.3. Canvas Reports (`qoder-canvas.md` / `cursor-canvas.md`)
Used when the active host is Qoder or Cursor. These routes generate `findings.json`, `canvas.json`, and a `report.canvas.tsx` file for IDE-native visualization [templates/reporting/routing.md:28-32]().

**Sources:** [scripts/harness-analysis/renderers/html.mjs:76-83](), [scripts/harness-analysis/renderers/html-interactions.mjs:178-204](), [templates/reporting/routing.md:28-34]()

## 4. Report Routing Logic

The `routing.md` file acts as the central switchboard for output selection.

```mermaid
graph LR
    subgraph "HostDetection"
        Host["Active Host"] -- "Claude/Codex/Grok" --> HTML["Portable HTML Route"]
        Host -- "Qoder" --> QCanvas["Qoder Canvas Route"]
        Host -- "Cursor" --> CCanvas["Cursor Canvas Route"]
    end

    subgraph "Artifacts"
        HTML --> A1["report.html + report.md"]
        QCanvas --> A2["report.canvas.tsx + findings.json"]
        CCanvas --> A3["report.canvas.tsx + findings.json"]
    end
```

**Sources:** [templates/reporting/routing.md:22-34](), [docs/specs/2026-07-30-routing-workbuddy-host.md:36-40]()

## 5. Implementation Details

### HTML Interaction Controller
The interaction layer in `scripts/harness-analysis/renderers/html-interactions.mjs` manages the clipboard and state without external dependencies.

* **`resolveBindingPaths()`**: Derives the native `workspacePath` and `findingsPath` by inspecting the current `location.href` [scripts/harness-analysis/renderers/html-interactions.mjs:86-116]().
* **`copyFinding()`**: Attempts to use the `navigator.clipboard` API, falling back to a `legacyCopy` (textarea-based) or a manual dialog if APIs are blocked [scripts/harness-analysis/renderers/html-interactions.mjs:178-204]().

### Localization and CJK Support
The renderer includes specialized handling for CJK (Chinese, Japanese, Korean) phrases using `Intl.Segmenter` to ensure proper word breaking and styling in the HTML output [scripts/harness-analysis/renderers/html.mjs:18-32]().

**Sources:** [scripts/harness-analysis/renderers/html.mjs:18-32](), [scripts/harness-analysis/renderers/html-interactions.mjs:86-116](), [scripts/harness-analysis/renderers/html-interactions.mjs:178-204]()

---

# Page: Style Templates

# Style Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-30-routing-workbuddy-host.md](docs/specs/2026-07-30-routing-workbuddy-host.md)
- [docs/specs/2026-08-02-grok-host-adapter.md](docs/specs/2026-08-02-grok-host-adapter.md)
- [docs/specs/2026-08-04-async-report-validation-reads.md](docs/specs/2026-08-04-async-report-validation-reads.md)
- [scripts/agent-customize/providers/grok.mjs](scripts/agent-customize/providers/grok.mjs)
- [scripts/harness-analysis/render-report.mjs](scripts/harness-analysis/render-report.mjs)
- [scripts/session-analysis/fs.mjs](scripts/session-analysis/fs.mjs)
- [scripts/session-analysis/platforms/cursor.mjs](scripts/session-analysis/platforms/cursor.mjs)
- [scripts/session-analysis/platforms/grok.mjs](scripts/session-analysis/platforms/grok.mjs)
- [templates/reporting/routing.md](templates/reporting/routing.md)

</details>



The `templates/style/` directory contains the visual and structural definitions used by the report rendering engine to transform raw analysis findings into specialized formats. These templates utilize a **directive-only grammar**, ensuring that the AI agent follows strict visual and narrative constraints based on the intended audience and report context.

## Purpose and Scope

The style system allows the `better-harness` toolchain to adapt its output to different stakeholders (e.g., executives, engineers, or auditors) without changing the underlying data model. The system consists of eight predefined visual styles and a routing mechanism that selects the appropriate style based on the host environment and user intent [templates/reporting/routing.md:1-5]().

### Visual Styles Matrix

| Style Name | Target Audience | Primary Focus |
| :--- | :--- | :--- |
| `analyst` | Data/Business Analysts | Evidence-driven patterns and trend analysis. |
| `audit-scorecard` | Compliance/QA | Pass/fail gates and regulatory adherence. |
| `consulting-deck` | Strategy Teams | High-level takeaways and "So What?" insights. |
| `editorial-insight` | Technical Writers | Narrative flow and readability of the agent loop. |
| `engineering-diagnosis` | Developers/SREs | Technical debt, root causes, and fix-oriented findings. |
| `executive-dashboard` | Leadership (VP/CTO) | High-level scores, ROI, and risk posture. |
| `transformation-playbook` | Change Management | Step-by-step evolution from current to target state. |

Sources: [templates/reporting/routing.md:1-14](), [templates/reporting/routing.md:16-20]()

---

## Style Selection and Routing

The selection of a style template is governed by `templates/reporting/routing.md`. This routing logic determines which visual wrapper is applied to the `findings.json` data during the rendering phase [templates/reporting/routing.md:22-26]().

### Routing Logic
1.  **Host Default**: Each host adapter has a default output route. For example, Qoder and Cursor default to Canvas reports, while others like Claude Code, Codex, and Grok default to Portable HTML [templates/reporting/routing.md:28-32]().
2.  **Explicit Override**: Users can request a specific style or mode (e.g., `--mode markdown` or `--mode html`) via the `render-report.mjs` CLI [scripts/harness-analysis/render-report.mjs:59-72]().
3.  **Fallback**: The system defaults to `qoder-canvas` unless specified otherwise, or `.qoder/better-harness` as the output directory [scripts/harness-analysis/render-report.mjs:81-81](), [scripts/harness-analysis/render-report.mjs:108-112]().

### Style Application Pipeline

The diagram below illustrates how the `render` command processes raw findings through the style templates and routing switchboard.

**Diagram: Report Rendering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt / CLI Command"]
        StyleReq["Style Selection (e.g., 'executive')"]
    end

    subgraph "Code Entity Space"
        Findings["findings.json"]
        Router["templates/reporting/routing.md"]
        StyleRouter["templates/style/routing.md"]
        Renderer["scripts/harness-analysis/render-report.mjs"]
        HTMLRenderer["scripts/harness-analysis/renderers/html.mjs"]
        CanvasRenderer["scripts/harness-analysis/renderers/qoder-canvas.mjs"]

        User --> StyleReq
        StyleReq --> Router
        Router --> StyleRouter
        Findings --> Renderer
        Renderer --> HTMLRenderer
        Renderer --> CanvasRenderer
    end
```
Sources: [scripts/harness-analysis/render-report.mjs:16-38](), [templates/reporting/routing.md:16-26]()

---

## Directive-Only Grammar

Templates in `better-harness` do not contain executable code. Instead, they use a **directive-only grammar**—a set of Markdown-based instructions that the Lead Agent interprets during the final reconciliation and rendering pass.

### Key Constraints
*   **Artifact Isolation**: The routing logic ensures that exactly one output route is chosen, generating only the named artifacts for that route (e.g., `report.html` for HTML routes) [templates/reporting/routing.md:22-26]().
*   **Reading Order**: The system follows a strict hierarchy: base template -> model routing -> project traits -> style routing -> selected style file -> output-mode owner [templates/reporting/routing.md:16-20]().
*   **Privacy and Integrity**: Evidence inventory (such as in the Grok provider) ensures that secrets like API keys or `auth.json` are never serialized into findings that the style templates might display [docs/specs/2026-08-02-grok-host-adapter.md:49-52]().

Sources: [templates/reporting/routing.md:7-14](), [docs/specs/2026-08-02-grok-host-adapter.md:49-52]()

---

## Implementation and Integration

The style templates are integrated into the `better-harness` workflow through the `render` CLI command in `scripts/harness-analysis/render-report.mjs`.

### Output Mode Matrix
The system supports multiple output routes based on the host platform's capabilities.

| Route | Host Examples | Artifacts Generated |
| :--- | :--- | :--- |
| **Qoder Canvas** | Qoder | `findings.json`, `canvas.json`, `report.canvas.tsx` |
| **Cursor Canvas** | Cursor | `findings.json`, `canvas.json`, `report.canvas.tsx` |
| **Portable HTML** | Claude, Grok, Codex, Qwen | `findings.json`, `report.md`, `report.html` |
| **Markdown Only** | Any (explicit) | `report.md`, `findings.json` |

Sources: [templates/reporting/routing.md:28-33](), [scripts/harness-analysis/render-report.mjs:67-72]()

**Diagram: Host Adapter and Style Integration**
```mermaid
graph LR
    subgraph "Host Adapters"
        Grok["scripts/agent-customize/providers/grok.mjs"]
        Cursor["scripts/session-analysis/platforms/cursor.mjs"]
        Qoder["scripts/host-support/index.mjs"]
    end

    subgraph "Style Selection Logic"
        Switchboard["templates/reporting/routing.md"]
    end

    subgraph "Renderers"
        HTML["scripts/harness-analysis/renderers/html.mjs"]
        Canvas["scripts/harness-analysis/renderers/cursor-canvas.mjs"]
    end

    Grok -->|Default: HTML| Switchboard
    Cursor -->|Default: Canvas| Switchboard
    Qoder -->|Default: Canvas| Switchboard
    
    Switchboard --> HTML
    Switchboard --> Canvas
```
Sources: [scripts/agent-customize/providers/grok.mjs:31-33](), [scripts/session-analysis/platforms/cursor.mjs:123-125](), [templates/reporting/routing.md:28-32]()

### Async Validation
Recent updates to the rendering pipeline have introduced asynchronous artifact validation. The `render-report.mjs` script uses `Promise.all` to read findings, Markdown, and HTML artifacts concurrently before performing final validation and publication [docs/specs/2026-08-04-async-report-validation-reads.md:18-23](). This ensures that `publishStagedRun` is only invoked after all visual style constraints are verified as met [docs/specs/2026-08-04-async-report-validation-reads.md:64-66]().

Sources: [scripts/harness-analysis/render-report.mjs:4-6](), [docs/specs/2026-08-04-async-report-validation-reads.md:18-30]()

---

# Page: Testing & CI/CD

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/specs/2026-08-13-test-ci-diagnostics.md](docs/specs/2026-08-13-test-ci-diagnostics.md)
- [scripts/packaging/build-host-plugin.mjs](scripts/packaging/build-host-plugin.mjs)
- [test/README.md](test/README.md)
- [test/governance/ai-contribution-census.test.mjs](test/governance/ai-contribution-census.test.mjs)
- [test/plugins/host-plugin-artifact.test.mjs](test/plugins/host-plugin-artifact.test.mjs)
- [test/reporting/harness-report-render-cli.test.mjs](test/reporting/harness-report-render-cli.test.mjs)
- [test/reporting/task-loop-report.test.mjs](test/reporting/task-loop-report.test.mjs)

</details>



The **better-harness** project maintains a rigorous quality gate through an extensive test suite and a multi-platform CI/CD pipeline. The testing strategy focuses on cross-platform compatibility (Windows, macOS, Linux) and the integrity of the "Agent Work Loop" evidence chain.

### Overview of Quality Assurance

The codebase utilizes a Vitest-based test runner (migrated from `node:test`) to provide high-performance, concurrent validation across approximately 1,300 assertions [docs/specs/2026-08-13-test-ci-diagnostics.md:74-75](). The suite is organized by business capability (e.g., `sessions`, `reporting`, `governance`) to ensure that tests remain co-located with their primary owners [test/README.md:3-7]().

For details on test categories and fixture usage, see [Test Suite & Fixtures](#10.1).

#### Key Test Commands
Developers use the following commands to validate changes:
*   `npm test`: Executes the full Vitest suite locally [test/README.md:32-32]().
*   `npm run test:ci`: Runs the suite with CI-optimized presentation, including JUnit reporting and GitHub annotations [docs/specs/2026-08-13-test-ci-diagnostics.md:27-28]().
*   `npm run pack:verify`: Validates the integrity of the npm package and runtime-bundle boundaries [test/plugins/host-plugin-artifact.test.mjs:88-89]().

### CI/CD Workflow

The project uses GitHub Actions to enforce quality gates on every pull request and push to the `main` branch. The workflow is designed for high concurrency and fail-fast execution across a matrix of operating systems and Node.js versions.

#### The CI Pipeline (`ci.yml`)
The CI suite runs on `ubuntu-latest`, `macos-latest`, and `windows-latest` using Node.js versions `22.20.0` and `24.x` [.github/workflows/ci.yml:22-30](). It generates JUnit XML artifacts and uses GitHub job summaries to make failures directly actionable [docs/specs/2026-08-13-test-ci-diagnostics.md:20-26]().

**Workflow Logic Association:**
```mermaid
graph TD
    subgraph "CI Pipeline [ci.yml]"
        Trigger["PR / Push to Main"] --> Setup["actions/setup-node@v6"]
        Setup --> Install["npm ci"]
        Install --> Vitest["npm run test:ci"]
        Vitest --> JUnit["Upload JUnit Results"]
        JUnit --> PackVerify["npm run pack:verify"]
    end

    subgraph "Code Entities"
        Vitest -- "executes" --> VitestConfig["vitest.config.mjs"]
        PackVerify -- "executes" --> PackScript["scripts/packaging/build-host-plugin.mjs"]
        JUnit -- "reads" --> ResultsDir["test-results/vitest.junit.xml"]
    end
```
Sources: [.github/workflows/ci.yml:1-48](), [docs/specs/2026-08-13-test-ci-diagnostics.md:18-38]()

### Release Process

Releases are managed via a manual `workflow_dispatch` trigger in the `release.yml` workflow. This ensures that publishing to the npm registry only occurs after explicit maintainer approval and a successful full-pass of the test suite in a production-like environment [.github/workflows/release.yml:4-25]().

The project also includes an **AI Plugin Scanner CI** that validates the repository against AI-specific security and capability policies using `.plugin-scanner.toml` and the `hashgraph-online/ai-plugin-scanner-action`.

For details on the packaging pipeline and artifact generation, see [CI/CD & Release Process](#10.2).

### Contribution & Traceability

The project enforces a strict traceability chain. Every pull request must follow a template that requires documentation of acceptance scenarios, risk assessment, and AI involvement disclosure.

#### Contribution Gate Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Issue["Bug/Feature Issue"]
        Spec["Spec/ADR (docs/specs/)"]
    end

    subgraph "Code Entity Space"
        Census["ai-contribution-census"]
        PRT[".github/pull_request_template.md"]
        Hooks["hooks/git-scripts/blast-radius/"]
    end

    Issue --> Spec
    Spec --> PRT
    PRT --> Census
    PRT --> Hooks
```
Sources: [test/governance/ai-contribution-census.test.mjs:127-153](), [docs/specs/2026-08-13-test-ci-diagnostics.md:3-6](), [scripts/packaging/build-host-plugin.mjs:35-42]()

### Automated Maintenance
The repository utilizes **Dependabot** to maintain security and currency of dependencies. It is configured to check for updates in both the `npm` ecosystem and `github-actions` on a weekly schedule [.github/workflows/ci.yml:34-37]().

Sources: [.github/workflows/ci.yml:33-38](), [.github/workflows/release.yml:16-22]()

---

# Page: Test Suite & Fixtures

# Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-08-13-test-ci-diagnostics.md](docs/specs/2026-08-13-test-ci-diagnostics.md)
- [scripts/packaging/build-host-plugin.mjs](scripts/packaging/build-host-plugin.mjs)
- [test/fixtures/help-side-effect-guard.mjs](test/fixtures/help-side-effect-guard.mjs)
- [test/governance/ai-contribution-census.test.mjs](test/governance/ai-contribution-census.test.mjs)
- [test/plugins/host-plugin-artifact.test.mjs](test/plugins/host-plugin-artifact.test.mjs)
- [test/reporting/harness-inspector-demo.test.mjs](test/reporting/harness-inspector-demo.test.mjs)
- [test/sessions/session-analysis.test.mjs](test/sessions/session-analysis.test.mjs)

</details>



This page documents the testing infrastructure for the `better-harness` codebase. The test suite ensures the integrity of the Agent Work Loop evaluation model, the stability of CLI command routing, and the correctness of report rendering across multiple host adapters.

## Overview & Execution

The test suite consists of capability-organized directories under `test/`, covering core logic, CLI interfaces, and specific modules. The project has transitioned to a high-performance, categorized testing model that prioritizes actionable feedback and artifact integrity [docs/specs/2026-08-13-test-ci-diagnostics.md:1-14]().

### Running Tests
Tests are executed using **Vitest** for unit and integration logic, while maintaining strict artifact and package validation.

*   **Full Suite:** `npm test` runs the full suite locally [docs/specs/2026-08-13-test-ci-diagnostics.md:27-28]().
*   **CI Execution:** `npm run test:ci` executes capability groups sequentially with compact GitHub and JUnit reporters [docs/specs/2026-08-13-test-ci-diagnostics.md:27-28]().
*   **Targeted Tests:** `npx vitest run test/<category>/<name>.test.mjs` runs a specific test file.

### CI/CD Integration
The GitHub Actions workflow enforces these tests across a multi-platform matrix (Ubuntu, macOS, Windows) [docs/specs/2026-08-13-test-ci-diagnostics.md:55-56](). The CI runner aggregates failures by category and uploads JUnit XML results even when tests fail [docs/specs/2026-08-13-test-ci-diagnostics.md:18-24]().

Sources: [docs/specs/2026-08-13-test-ci-diagnostics.md:1-39](), [test/sessions/session-analysis.test.mjs:5-7]()

---

## Test Directory Structure

The `test/` directory is organized by business capability to ensure isolation and clear ownership.

| Directory | Description |
| :--- | :--- |
| `test/agents/` | Tests for `agent-customize` and `coding-agent-practices` assets. |
| `test/cli/` | Validates CLI routing, help text, and side-effect guards. |
| `test/governance/` | Covers `ai-contribution-census` and dependency governance [test/governance/ai-contribution-census.test.mjs:8-11](). |
| `test/plugins/` | Validates host plugin artifact creation and license integrity [test/plugins/host-plugin-artifact.test.mjs:8-19](). |
| `test/reporting/` | Tests HTML/Markdown renderers and the Harness Inspector demo [test/reporting/harness-inspector-demo.test.mjs:4-8](). |
| `test/sessions/` | Validates session analysis, platform adapters, and privacy-safe traces [test/sessions/session-analysis.test.mjs:7-19](). |
| `test/fixtures/` | Static assets, including `cursor-plugin-schemas` and `harness-component-snapshot`. |

Sources: [docs/specs/2026-08-13-test-ci-diagnostics.md:50-52](), [test/sessions/session-analysis.test.mjs:1-20](), [test/plugins/host-plugin-artifact.test.mjs:1-20]()

---

## Key Test Categories & Implementation

### 1. Session Analysis & Privacy
Tests in `test/sessions/session-analysis.test.mjs` ensure that session evidence is parsed without leaking private data.
*   **Ref Versioning:** Validates that `sessionAnalysisRef` is scoped and non-reversible [test/sessions/session-analysis.test.mjs:36-45]().
*   **Tool Traces:** `buildToolCallTrace` is tested for its ability to deduplicate lifecycles and keep only bounded, privacy-safe facts [test/sessions/session-analysis.test.mjs:47-55]().
*   **Latency Pairing:** Ensures that Qoder transcript `tool_use` and `tool_result` items retain paired observed latency for the Inspector timeline [test/sessions/session-analysis.test.mjs:98-130]().

### 2. Governance & AI Census
The `ai-contribution-census.test.mjs` validates the ability to distinguish between AI-authored code and simple automation.
*   **Evidence Classification:** Tests if the system correctly separates AI code candidates from weak mentions and merge automation [test/governance/ai-contribution-census.test.mjs:127-153]().
*   **Traceability Gates:** Asserts that commits are flagged for missing spec or test evidence [test/governance/ai-contribution-census.test.mjs:131-138]().

### 3. Packaging & Artifact Integrity
Tests in `test/plugins/host-plugin-artifact.test.mjs` ensure that distributed plugins are complete and legally compliant.
*   **Bundle Verification:** Asserts that the runtime zip includes required files like `AGENTS.md`, `LICENSE`, and `scripts/` while excluding dev-only docs [test/plugins/host-plugin-artifact.test.mjs:37-63]().
*   **License Enforcement:** `verifyHostPluginArtifact` is tested to reject artifacts missing a license file or metadata [test/plugins/host-plugin-artifact.test.mjs:169-181]().

### 4. CLI Side-Effect Guarding
A specialized fixture `test/fixtures/help-side-effect-guard.mjs` is used to ensure that purely informational commands (like `--help`) do not perform unauthorized I/O or network calls.
*   **Blocked Operations:** Intercepts `fs`, `child_process`, `net`, and `http` to throw `HELP_GUARD_*` errors if a side effect is attempted [test/fixtures/help-side-effect-guard.mjs:23-27]().
*   **Read Boundary:** Allows reading only from the designated `allowedRoot` [test/fixtures/help-side-effect-guard.mjs:36-48]().

Sources: [test/sessions/session-analysis.test.mjs:36-84](), [test/governance/ai-contribution-census.test.mjs:127-153](), [test/plugins/host-plugin-artifact.test.mjs:37-181](), [test/fixtures/help-side-effect-guard.mjs:1-27]()

---

## Data Flow: Evidence Normalization to Test Verification

The following diagram maps the flow of session data through the analysis modules to the assertions in the test suite.

**Session Evidence Test Flow**
```mermaid
graph TD
    subgraph "Input Space (Raw Data)"
        QoderJSONL["Qoder .jsonl transcript"]
        CodexEvents["Codex session events"]
    end

    subgraph "Code Entity Space (Normalization)"
        QA["QoderSessionAnalyzer.normalizeEvents"]
        BTC["buildToolCallTrace"]
        SAR["sessionAnalysisRef"]
    end

    subgraph "Test Verification (test/sessions/)"
        SAT["session-analysis.test.mjs"]
        RefAssert["assert.notEqual(first, otherWorkspace)"]
        TraceAssert["assert.equal(trace.truncated, true)"]
    end

    QoderJSONL --> QA
    QA --> BTC
    BTC --> SAT
    SAR --> SAT
    SAT --> RefAssert
    SAT --> TraceAssert
```
Sources: [test/sessions/session-analysis.test.mjs:7-19](), [test/sessions/session-analysis.test.mjs:36-60]()

---

## Artifact Build & Verification Pipeline

This diagram shows how the packaging scripts are exercised by the test suite to ensure artifact safety.

**Artifact Integrity Pipeline**
```mermaid
graph LR
    subgraph "Source Code"
        Pkg["package.json"]
        Scripts["scripts/"]
    end

    subgraph "Build Logic (scripts/packaging/)"
        BHP["build-host-plugin.mjs"]
        CB["create-bundle.mjs"]
    end

    subgraph "Verification Logic"
        VHP["verify-host-plugin.mjs"]
    end

    subgraph "Tests (test/plugins/)"
        HPA["host-plugin-artifact.test.mjs"]
    end

    Pkg & Scripts --> BHP
    BHP --> CB
    CB --> VHP
    VHP --> HPA
    HPA -- "asserts" --> LicenseCheck["LICENSE Presence"]
    HPA -- "asserts" --> MetadataCheck["Metadata Integrity"]
```
Sources: [scripts/packaging/build-host-plugin.mjs:170-210](), [test/plugins/host-plugin-artifact.test.mjs:169-181]()

---

## Performance & Optimization

To maintain a fast CI loop, the suite employs several optimization strategies [docs/specs/2026-08-13-test-ci-diagnostics.md:62-63]():
*   **Shared Fixtures:** Expensive operations (like Git repository initialization) are performed once per file or shared across tests [docs/specs/2026-08-13-test-ci-diagnostics.md:79-85]().
*   **Assertion Thinning:** Redundant assertions that pin private CSS or HTML spelling have been removed in favor of semantic and security oracles [docs/specs/2026-08-13-test-ci-diagnostics.md:57-59]().
*   **Atomic Tests:** Large integration paths have been split into reusable mechanics and isolated atomic tests [docs/specs/2026-08-13-test-ci-diagnostics.md:33-35]().

Sources: [docs/specs/2026-08-13-test-ci-diagnostics.md:33-85]()

---

# Page: CI/CD & Release Process

# CI/CD & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.plugin-scanner.toml](.plugin-scanner.toml)
- [docs/docs/troubleshooting.md](docs/docs/troubleshooting.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/troubleshooting.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/troubleshooting.md)
- [docs/i18n/zh-Hans/docusaurus-theme-classic/navbar.json](docs/i18n/zh-Hans/docusaurus-theme-classic/navbar.json)
- [docs/scripts/sync-assets.mjs](docs/scripts/sync-assets.mjs)
- [docs/specs/2026-08-13-public-inspector-demo.md](docs/specs/2026-08-13-public-inspector-demo.md)
- [docs/specs/2026-08-13-test-ci-diagnostics.md](docs/specs/2026-08-13-test-ci-diagnostics.md)
- [docs/specs/2026-08-14-ai-plugin-scanner-ci.md](docs/specs/2026-08-14-ai-plugin-scanner-ci.md)
- [docs/src/css/custom.css](docs/src/css/custom.css)
- [scripts/harness-inspector/demo-report.mjs](scripts/harness-inspector/demo-report.mjs)
- [scripts/packaging/build-host-plugin.mjs](scripts/packaging/build-host-plugin.mjs)
- [test/README.md](test/README.md)
- [test/governance/ai-contribution-census.test.mjs](test/governance/ai-contribution-census.test.mjs)
- [test/plugins/host-plugin-artifact.test.mjs](test/plugins/host-plugin-artifact.test.mjs)
- [test/reporting/harness-report-render-cli.test.mjs](test/reporting/harness-report-render-cli.test.mjs)
- [test/reporting/task-loop-report.test.mjs](test/reporting/task-loop-report.test.mjs)

</details>



This page documents the automation pipelines, contribution gates, and packaging workflows for the `better-harness` project. The system ensures cross-platform compatibility across Windows, macOS, and Linux while maintaining strict manifest alignment for supported AI hosts and providing a public Harness Inspector workbench.

## CI Pipeline Implementation

The Continuous Integration (CI) suite is defined in `.github/workflows/ci.yml`. It executes on every pull request and push to the `main` branch [.github/workflows/ci.yml:3-7]().

### Matrix Strategy and Environment
To ensure the harness remains portable, the CI runs a test matrix across three operating systems and two Node.js major versions [.github/workflows/ci.yml:19-30]().

| OS | Node Version | Purpose |
| :--- | :--- | :--- |
| `ubuntu-latest` | `22.20.0` | Primary Linux baseline |
| `macos-latest` | `22.20.0` | macOS compatibility |
| `windows-latest` | `22.20.0` | Windows compatibility (pathing/shell) |
| `ubuntu-latest` | `24.x` | Future-proofing/Latest LTS |

### Execution Flow & Diagnostics
The pipeline utilizes Vitest to execute the test suite, generating JUnit artifacts for detailed reporting [.github/workflows/ci.yml:39-41]().

1.  **Dependency Installation**: Uses `npm ci` for deterministic builds [.github/workflows/ci.yml:38]().
2.  **Test Suite (`npm run test:ci`)**: Runs capability-organized tests with compact progress and GitHub annotations for failures [docs/specs/2026-08-13-test-ci-diagnostics.md:18-22]().
3.  **JUnit Artifacts**: Every matrix job uploads `test-results/vitest.junit.xml` even on failure [.github/workflows/ci.yml:41-47]().
4.  **Package Verification**: Runs `npm run pack:verify` to ensure the npm artifact and host-specific plugin manifests are intact [.github/workflows/ci.yml:48]().

**Sources:** [.github/workflows/ci.yml:1-48](), [docs/specs/2026-08-13-test-ci-diagnostics.md:1-39]()

## AI Plugin Scanner CI

The repository integrates the HOL AI Plugin Scanner to maintain security and publishability gates required for upstream contribution [docs/specs/2026-08-14-ai-plugin-scanner-ci.md:10-12]().

*   **Action**: Uses `hashgraph-online/ai-plugin-scanner-action` [docs/specs/2026-08-14-ai-plugin-scanner-ci.md:20-22]().
*   **Quality Gate**: Fails if the score is below 80 or if a `high` or `critical` severity finding is present [docs/specs/2026-08-14-ai-plugin-scanner-ci.md:18-19]().
*   **Configuration**: Path-scoped suppressions are managed in `.plugin-scanner.toml` to handle reviewed false positives in assets and tests [.plugin-scanner.toml:1-11]().

**Sources:** [docs/specs/2026-08-14-ai-plugin-scanner-ci.md:1-54](), [.plugin-scanner.toml:1-11]()

## Documentation & Pages Deployment

The project uses Docusaurus for its public documentation and hosts a live Harness Inspector demo.

### Pages Workflow
The `.github/workflows/pages.yml` workflow triggers on pushes to `main` affecting `docs/`, `assets/`, or core analysis scripts [.github/workflows/pages.yml:3-12]().

1.  **Asset Syncing**: The `docs/scripts/sync-assets.mjs` script copies repository-owned assets into `docs/static/` and generates the deterministic `harness-inspector` demo [docs/scripts/sync-assets.mjs:9-62]().
2.  **Inspector Demo**: A pure, in-memory fixture created by `scripts/harness-inspector/demo-report.mjs` is rendered to `docs/static/demo/harness-inspector/index.html` [docs/specs/2026-08-13-public-inspector-demo.md:63-69]().
3.  **Build & Deploy**: The workflow builds the Docusaurus site using Node 24 and deploys the resulting `docs/build` directory to GitHub Pages [.github/workflows/pages.yml:25-53]().

**Sources:** [.github/workflows/pages.yml:1-53](), [docs/scripts/sync-assets.mjs:1-70](), [docs/specs/2026-08-13-public-inspector-demo.md:1-124]()

## Release and Packaging Pipeline

The release process handles the publication of the npm package and the verification of host-specific artifacts.

### Release Workflow
The `Publish npm` workflow ([.github/workflows/release.yml]()) is a manually triggered (`workflow_dispatch`) process [.github/workflows/release.yml:4](). It requires `id-token: write` permissions for secure OIDC-based publishing to npm [.github/workflows/release.yml:8]().

### Packaging Artifacts
The build process differentiates between the universal npm package and host-specific plugin shells.
*   **npm Package**: Contains the core CLI, logic scripts, and manifest roots for Claude, Codex, and Cursor [docs/specs/2026-07-27-pre-public-package-consistency.md:18-20]().
*   **Host Plugin Manifests**: The system verifies the presence of manifests like `.cursor-plugin/plugin.json` during the `pack:verify` stage [docs/specs/2026-07-27-pre-public-package-consistency.md:23-26]().
*   **Build Host Plugin**: `scripts/packaging/build-host-plugin.mjs` manages the creation of these specialized artifacts.

### Artifact Consistency Diagram
This diagram shows how the packaging pipeline bridges the requirement for "Multi-Host Support" to the specific file entities.

**Host Manifest & Packaging Bridge**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Multi-Host Support"]
        R2["Package Integrity"]
        R3["Public Provenance"]
    end

    subgraph "Code Entity Space"
        PV["npm run pack:verify"]
        BHP["scripts/packaging/build-host-plugin.mjs"]
        IDG["scripts/harness-inspector/demo-report.mjs"]
        
        subgraph "Host Artifacts"
            CM[".cursor-plugin/plugin.json"]
            CL["claude-code-manifest.json"]
            CX["codex-manifest.json"]
            QO["qoder-plugin.json"]
        end

        subgraph "Web Artifacts"
            PAGES[".github/workflows/pages.yml"]
            DEMO["docs/static/demo/harness-inspector/index.html"]
        end
    end

    R1 --> PV
    R1 --> BHP
    R2 --> PV
    R3 --> IDG
    PV --> CM
    PV --> CL
    PV --> CX
    BHP --> QO
    IDG --> DEMO
    PAGES --> DEMO
```
**Sources:** [docs/specs/2026-07-27-pre-public-package-consistency.md:18-41](), [.github/workflows/pages.yml:1-53](), [scripts/harness-inspector/demo-report.mjs:1-60]()

## Dependency Governance

Dependabot is configured to provide weekly updates for both the npm ecosystem and GitHub Actions [.github/dependabot.yml:1-12](). 
*   **Interval**: Weekly [.github/dependabot.yml:6,11]().
*   **Limit**: Maximum of 5 open pull requests per ecosystem to prevent noise [.github/dependabot.yml:7,12]().

**Sources:** [.github/dependabot.yml:1-12]()

## Contribution Templates

The repository enforces structured communication through issue and pull request templates to maintain the "Traceability Chain."

### Issue Templates
*   **Bug Report**: Requires preflight checks, host identification (Claude Code, Codex, Qoder, Cursor, Qwen Code, Copilot, or Pi), and a minimal reproduction [.github/ISSUE_TEMPLATE/bug_report.yml:30-66]().
*   **Feature Request**: Focuses on outcomes rather than implementation, requiring the identification of the "extension surface" (e.g., Skill, Model, Hook, or Adapter).

### Pull Request Template
The PR template serves as a final quality gate. It requires contributors to document:
*   **Traceability**: Linking to Specs/ADRs and identifying changed "Canonical Owners."
*   **AI Involvement**: Disclosure of whether code was "Assisted" or "Generated" and the nature of human verification.
*   **Risk Assessment**: Evaluation of cross-platform impact and rollback paths.

### Contribution Data Flow
This diagram maps the lifecycle of a contribution from the initial request to the CI/CD verification.

**Contribution Lifecycle & Code Gates**
```mermaid
graph LR
    subgraph "Input Templates"
        BR[".github/ISSUE_TEMPLATE/bug_report.yml"]
        PRT[".github/pull_request_template.md"]
    end

    subgraph "Verification Gates (CI)"
        CI[".github/workflows/ci.yml"]
        SCAN[".github/workflows/ai-plugin-scanner.yml"]
        TEST["npm run test:ci"]
        PACK["npm run pack:verify"]
    end

    subgraph "Release (CD)"
        REL[".github/workflows/release.yml"]
        PUB["npm publish"]
        PAGES[".github/workflows/pages.yml"]
    end

    BR --> PRT
    PRT --> CI
    PRT --> SCAN
    CI --> TEST
    CI --> PACK
    TEST --> REL
    PACK --> REL
    REL --> PUB
    CI --> PAGES
```
**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-89](), [.github/workflows/ci.yml:38-48](), [docs/specs/2026-08-14-ai-plugin-scanner-ci.md:10-22]()

---

# Page: Case Studies & Community

# Case Studies & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/browser-verify-loop-en.svg](assets/browser-verify-loop-en.svg)
- [case-studies/project-harness/browser-verify-loop.md](case-studies/project-harness/browser-verify-loop.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/community.md](docs/community.md)
- [docs/glossary.md](docs/glossary.md)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



The **Case Studies & Community** section bridges the core technical architecture with real-world application. It serves as a repository for validated patterns, maturity models, and a structured path for community members to extend the system. By documenting successful implementations and defining clear contribution boundaries, Better Harness ensures that the "Agent Work Loop" can be adapted to diverse project environments while maintaining architectural integrity.

## Case Studies

The `case-studies/` directory contains non-runtime reference material demonstrating how to apply Better Harness principles to specific scenarios. These examples are categorized into agent customization, factory readiness, and project-specific harness implementations.

### Agent-Customize Examples
These studies demonstrate how to configure AI agents using `AGENTS.md` and host-specific assets. Examples include "good" patterns for `AGENTS.md` and specialized bug-diagnosis skills that leverage external configurations like `openai.yaml`.
*   **Key Entity:** `case-studies/agent-customize/` [docs/community.md:39-39]()
*   **Purpose:** Provide a baseline for "Software Fluency" at the L3-L4 levels.

### Factory Readiness Model
This case study outlines the transition from ad-hoc agent usage to a "factory" model where agents operate within structured pipelines. It focuses on the "Operationalize" and "Optimize" support tracks.
*   **Key Entity:** `case-studies/factory/` [scripts/npm-package/verify-pack.mjs:149-149]()

### Project-Harness Examples
Complete examples of project harnesses, including `DESIGN.md` contracts and artifact examples that satisfy the "Project Capability" requirements of the Agent Work Loop. A primary example is the **Browser Verify Loop**, which provides a repeatable cycle for verifying browser journeys through isolated execution and multi-layered evidence collection (UI, Network, Console, and Persisted State) [case-studies/project-harness/browser-verify-loop.md:12-17]().

For detailed breakdowns of these examples, including the four-plane verification model, see [Case Studies](#11.1).

**Sources:**
- [case-studies/project-harness/browser-verify-loop.md:1-120]()
- [docs/community.md:39-39]()
- [scripts/npm-package/verify-pack.mjs:149-149]()

---

## Community Extensibility

Better Harness is designed with a "Thin Host, Thick Core" philosophy. Community members can extend the system across multiple surfaces, ranging from documentation-only guidance to executable analysis capabilities.

### Contribution Surfaces
The system defines specific "Canonical Owners" for different types of contributions to prevent architectural drift.

| Surface | Canonical Owner | Activation Path |
| :--- | :--- | :--- |
| **Shared Workflow** | `skills/<skill>/` | Triggered by host skill loader [docs/community.md:29-29]() |
| **Guidance** | `references/` | Loaded during task execution [docs/community.md:30-30]() |
| **Maturity Model** | `models/` | Selectable via `models/routing.md` [docs/community.md:31-31]() |
| **Executable Capability** | `scripts/<capability>/` | Called by skills/hooks [docs/community.md:33-33]() |
| **Host Adapter** | `scripts/<cap>/platforms/` | Host-specific evidence collection [docs/community.md:34-34]() |
| **Lifecycle Hook** | `hooks/git-scripts/` | Installed via `hooks.json.template` [docs/community.md:35-35]() |

### Contribution Workflow
All contributions must follow the **Technical Honesty** commitment.
1.  **Guidance/Styles:** These are the lowest-friction entry points, requiring only Markdown changes in `references/` or `templates/style/` [docs/community.md:8-13]().
2.  **Executable Behavior:** Requires tests, fixtures, and adherence to the CLI contract in `scripts/` [docs/community.md:33-33]().
3.  **Host Adapters:** Adding a new coding agent host requires defining shell, configured-asset, and session evidence claims [docs/adapters/README.md:11-15]().

For the full extensibility matrix and validation requirements, see [Community Extensibility Guide](#11.2).

**Sources:**
- [docs/community.md:1-40]()
- [docs/adapters/README.md:1-45]()

---

## Mapping Natural Language to Code Entities

The following diagrams illustrate how community-contributed concepts map to specific files and directories.

### Workflow & Guidance Mapping
This diagram shows how a user's intent to "add a skill" or "provide guidance" translates into the directory structure.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'I want to add a new workflow'"] -- "Intent" --> ["SkillContract"]
        ["'I want to add guidance for a tool'"] -- "Intent" --> ["GuidanceDoc"]
    end

    subgraph "CodeEntitySpace"
        ["SkillContract"] --> ["skills/new-skill/SKILL.md"]
        ["GuidanceDoc"] --> ["references/tool-guidance.md"]
        ["skills/new-skill/SKILL.md"] -.-> ["skills/new-skill/references/"]
    end
```
**Sources:** [docs/community.md:8-10](), [docs/community.md:29-30]()

### Capability & Adapter Mapping
This diagram shows how adding a new analysis capability or supporting a new AI host maps to the `scripts/` architecture.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'I want to analyze a new metric'"] -- "Extension" --> ["CapabilityCLI"]
        ["'I want to support a new AI IDE'"] -- "Extension" --> ["PlatformAdapter"]
    end

    subgraph "CodeEntitySpace"
        ["CapabilityCLI"] --> ["scripts/new-analysis-capability/cli.mjs"]
        ["PlatformAdapter"] --> ["scripts/session-analysis/platforms/new-host.mjs"]
        ["PlatformAdapter"] --> ["docs/adapters/README.md"]
    end
```
**Sources:** [docs/community.md:33-34](), [docs/adapters/README.md:11-20]()

---

## Community Governance

The project maintains strict standards for contributions to ensure the harness remains a reliable "Source of Truth" for agent evaluation.

*   **Host Adapter Matrix:** Centralizes the status of supported hosts (Claude Code, Codex, Qoder, etc.) and their specific capability claims [docs/adapters/README.md:34-45]().
*   **Inventory Logic:** The system uses `scripts/coding-agent-practices/inventory.mjs` to validate the presence of configured assets and memory settings across platforms [scripts/coding-agent-practices/inventory.mjs:17-30]().
*   **Owner Boundaries:** Changes must respect the ownership rules defined in the Architecture ADR to prevent "umbrella modules" [docs/community.md:44-54]().

**Sources:**
- [docs/community.md:1-75]()
- [docs/adapters/README.md:1-45]()
- [scripts/coding-agent-practices/inventory.mjs:1-186]()

---

# Page: Case Studies

# Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/browser-verify-loop-en.svg](assets/browser-verify-loop-en.svg)
- [case-studies/project-harness/browser-verify-loop.md](case-studies/project-harness/browser-verify-loop.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/community.md](docs/community.md)
- [docs/glossary.md](docs/glossary.md)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



The `case-studies/` directory provides concrete, evidence-backed examples of how the Better Harness framework is applied to real-world engineering scenarios. These examples serve as reference implementations for Agent Customize skills, Project Harness design contracts, and the Factory Readiness maturity model [case-studies/project-harness/browser-verify-loop.md:1-25]().

## 1. Agent Customize: Instruction & Skill Examples

This section documents best practices for configuring coding agents through repository-specific instructions and specialized diagnostic skills.

### 1.1 Good AGENTS.md Examples
The file `case-studies/agent-customize/agents-md-good-examples.md` provides high-value snippets for `AGENTS.md` or `CLAUDE.md`. These examples focus on "project traps"—repo-specific constraints that agents cannot easily infer from generic training data [case-studies/agent-customize/agents-md-good-examples.md:1-8]().

| Category | Example Value | Why it is effective |
| :--- | :--- | :--- |
| **Exact Tool Choice** | "Use Node 22 and pnpm 9. Do not run `npm install`" | Prevents lockfile churn and runtime mismatches [case-studies/agent-customize/agents-md-good-examples.md:13-18](). |
| **Focused Validation** | `pnpm vitest run path/to/file.test.ts -t "<test name>"` | Offers a cheap validation path instead of expensive full-suite runs [case-studies/agent-customize/agents-md-good-examples.md:23-28](). |
| **Risk Boundary** | "Ask before editing `db/migrations/`" | Separates approval-required work from forbidden actions [case-studies/agent-customize/agents-md-good-examples.md:63-68](). |
| **Maintenance Rule** | "Update this file in the same change that fixes the command" | Treats instructions as reviewed operational code [case-studies/agent-customize/agents-md-good-examples.md:93-98](). |

### 1.2 Bug Diagnosis Skills
The framework includes specialized skill definitions for backend and frontend bug reproduction. These follow the `SKILL.md` execution contract, defining an operating boundary that prevents agents from editing product code while performing diagnosis [case-studies/agent-customize/bug-diagnosis-skills/diagnose-backend-bug/SKILL.md:9-14]().

**Skill Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Issue["GitHub/Jira/Aone Issue"]
        UserPrompt["User: 'Fix this bug'"]
    end

    subgraph "Code Entity Space"
        SkillMD["SKILL.md (Contract)"]
        OpenAIYaml["openai.yaml (Interface)"]
        ObsRef["observability.md (Reference)"]
        
        SkillMD -->|References| ObsRef
        OpenAIYaml -->|Invokes| SkillMD
    end

    Issue --> UserPrompt
    UserPrompt --> OpenAIYaml
    SkillMD -->|Produces| DiagPkg["Diagnosis Package"]
    DiagPkg -->|Status| Confirmed["Confirmed | Narrowed | Blocked"]
```
**Sources:** [case-studies/agent-customize/bug-diagnosis-skills/diagnose-backend-bug/SKILL.md:1-14](), [case-studies/agent-customize/bug-diagnosis-skills/diagnose-backend-bug/agents/openai.yaml:1-4](), [case-studies/agent-customize/bug-diagnosis-skills/reproduce-frontend-bug/SKILL.md:1-17]()

## 2. Factory Readiness Model

The Factory Readiness model evaluates projects across nine criteria groups to determine AI-assisted development maturity [case-studies/factory/model/factory-readiness.md:71-81]().

| Level | Label | Typical Threshold |
| :--- | :--- | :--- |
| **L1** | Functional | Basic structure, lockfiles, lint/test entrypoints [case-studies/factory/model/factory-readiness.md:87](). |
| **L3** | Standardized | Shared governance, security, CI, and structured logs [case-studies/factory/model/factory-readiness.md:89](). |
| **L5** | Autonomous | Agent playbooks, self-verification, automated repair loops [case-studies/factory/model/factory-readiness.md:91](). |

**Sources:** [case-studies/factory/model/factory-readiness.md:1-91]()

## 3. Project Harness & Browser Verify Loop

### 3.1 Browser Verify Loop Architecture
A browser verify loop turns raw browser abilities (DOM access, screenshots) into a controlled cycle for verifying user journeys [case-studies/project-harness/browser-verify-loop.md:3-17]().

**Browser Verify Loop Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Journey["User Journey: 'Checkout Flow'"]
        Verdict["Verdict: Pass/Fail/Blocked"]
    end

    subgraph "Code Entity Space"
        Handle["Handle: /checkout + demo-user + viewport"]
        Runtime["Browser Runtime (Playwright/Puppeteer)"]
        Evidence["Evidence: Screenshot + DOM + Network"]
        Repair["Repair Loop (Localize -> Fix -> Rerun)"]

        Journey -->|Pinned by| Handle
        Handle -->|Executes in| Runtime
        Runtime -->|Collects| Evidence
        Evidence -->|Decides| Verdict
        Verdict -->|If Fail| Repair
        Repair -->|Reruns| Handle
    end
```
**Sources:** [case-studies/project-harness/browser-verify-loop.md:31-101](), [assets/browser-verify-loop-en.svg:1-110]()

### 3.2 Evidence Layers
A browser journey produces evidence in three distinct layers to ensure high-confidence verdicts [case-studies/project-harness/browser-verify-loop.md:120-123]().

| Layer | Examples | Typical Judgment |
| :--- | :--- | :--- |
| **UI/Visual** | Screenshots, DOM snapshots, Accessibility tree | "Did the user see the confirmation?" [case-studies/project-harness/browser-verify-loop.md:120-125](). |
| **Runtime** | Network calls (HAR), Console logs, Performance | "Did the backend return 200 OK?" [case-studies/project-harness/browser-verify-loop.md:120-125](). |
| **Persisted** | Database records, Order IDs, Analytics events | "Was the order actually saved?" [case-studies/project-harness/browser-verify-loop.md:120-125](). |

### 3.3 Project Capability Artifacts
Findings identified by the harness specify an `expectedArtifact` to standardize repair outcomes [case-studies/project-harness/project-capability-artifact-examples.md:1-7]().

| `expectedArtifact` | Description |
| :--- | :--- |
| **`Document`** | Navigable architecture reference (e.g., `DESIGN.md`) [case-studies/project-harness/project-capability-artifact-examples.md:10](). |
| **`Rule`** | Agent-consumed instructions (e.g., `AGENTS.md`) [case-studies/project-harness/project-capability-artifact-examples.md:11](). |
| **`Skill`** | Reusable workflow (e.g., `SKILL.md`) [case-studies/project-harness/project-capability-artifact-examples.md:12](). |
| **`Hook`** | Lifecycle trigger (e.g., `pre-commit`) [case-studies/project-harness/project-capability-artifact-examples.md:13](). |

**Sources:** [case-studies/project-harness/browser-verify-loop.md:1-125](), [case-studies/project-harness/project-capability-artifact-examples.md:1-14](), [case-studies/project-harness/design-md-complete-example.md:1-145]()

---

# Page: Community Extensibility Guide

# Community Extensibility Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/adapters/contributing-new-coding-agent.md](docs/adapters/contributing-new-coding-agent.md)
- [docs/community.md](docs/community.md)
- [docs/docs/hosts/contributing-new-coding-agent.md](docs/docs/hosts/contributing-new-coding-agent.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/contributing-new-coding-agent.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/contributing-new-coding-agent.md)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



This guide provides technical instructions for extending the Better Harness platform. Better Harness is designed with a modular architecture that separates canonical logic from host-specific implementations, allowing the community to contribute new workflows, guidance, models, and executable capabilities while maintaining a stable core.

## Contribution Workflow and Governance

All contributions must adhere to the project's standards for technical honesty and evidence-based development.

### General Requirements
*   **Code of Conduct**: All participants must follow the `CODE_OF_CONDUCT.md` guidelines.
*   **Licensing**: Contributions are distributed under the MIT License.
*   **Process**: Reach for the full surface matrix only when adding executable behavior (scripts, hooks), a maturity model, a host adapter, or packaging [docs/community.md:15-16]().
*   **Validation**: Every change must include validation evidence, such as `npm test` results, fixture assertions, or `pack:verify` checks [docs/community.md:33]().

### Development Environment
The codebase uses Vitest for testing and provides specific scripts for packaging verification.

| Command | Purpose |
| :--- | :--- |
| `npm test` | Run the full Vitest suite [scripts/npm-package/verify-pack.mjs:32]() |
| `npx vitest run` | Run focused capability tests [docs/community.md:33]() |
| `node scripts/npm-package/verify-pack.mjs` | Verify package and runtime-bundle boundaries [scripts/npm-package/verify-pack.mjs:1-182]() |
| `node scripts/harness-analysis/canvas-preview/cli.mjs` | Local visual preview for Canvas changes [scripts/npm-package/verify-pack.mjs:164]() |

**Sources:** [docs/community.md:1-55](), [scripts/npm-package/verify-pack.mjs:1-182]().

---

## Extensible Surfaces Matrix

The following table defines the canonical owners and activation paths for the various extensibility points within the repository.

| Surface | Canonical Owner | Contract Required | Activation Path |
| :--- | :--- | :--- | :--- |
| **Shared Workflow** | `skills/<skill>/` | `SKILL.md` frontmatter | Host skill loader / plugin [docs/community.md:29]() |
| **Guidance** | `references/` | Topic-scoped Markdown | Loaded during agent tasks [docs/community.md:30]() |
| **Maturity Model** | `models/` | `model_id` + `models/routing.md` | Model routing selection [docs/community.md:31]() |
| **Executable Capability** | `scripts/<capability>/` | CLI contract + JSON output | Called by skills/hooks [docs/community.md:33]() |
| **Host Adapter** | `scripts/<cap>/platforms/` | Normalized evidence shape | Capability-specific collection [docs/community.md:34]() |
| **Lifecycle Hook** | `hooks/git-scripts/` | `hooks.json.template` | Installed to Git lifecycle [docs/community.md:35]() |
| **Report Style** | `templates/style/` | Directive-only grammar | `templates/style/routing.md` [docs/community.md:37]() |

**Sources:** [docs/community.md:23-41]()

---

## Implementing Extensions

### 1. Shared Workflows and Skills
Workflows are defined in the `skills/` directory. A new skill requires a `SKILL.md` file containing execution metadata and the core workflow logic [docs/community.md:29]().

### 2. Guidance and References
Add topic-scoped Markdown files to `skills/<skill>/references/` for skill-specific guidance or the root `references/` directory for shared knowledge [docs/community.md:8-10]().
*   **Requirement**: Use stable headings and perform a link/path check [docs/community.md:30]().

### 3. Executable Analysis Capabilities
Scripts providing business-named capabilities belong in `scripts/<business-capability>/`.
*   **Requirement**: Must provide a CLI contract and return structured JSON [docs/community.md:33]().
*   **Inventory**: Capabilities often participate in the `inventory.mjs` logic to discover assets across host-specific paths [scripts/coding-agent-practices/inventory.mjs:124-141]().

### 4. Host Adapters and Coding Agents
Adding a Coding Agent involves implementing a set of independently evidenced support claims: native discovery, configured assets, and session evidence [docs/adapters/contributing-new-coding-agent.md:3-5]().
*   **Configured Assets**: Implement a provider in `scripts/agent-customize/providers/<host>.mjs` [docs/adapters/contributing-new-coding-agent.md:28]().
*   **Session Evidence**: Implement an adapter in `scripts/session-analysis/platforms/<host>.mjs` [docs/adapters/contributing-new-coding-agent.md:29]().
*   **Host Profile**: Register the host in `scripts/host-support/profiles/<host.mjs>` to define its lifecycle disposition (e.g., native install, update, remove) [docs/adapters/README.md:52-60]().

### 5. Report Styles and Templates
*   **Styles**: Add a directive-only Markdown file to `templates/style/` and update `templates/style/routing.md` [docs/community.md:11-12]().
*   **Templates**: Structural changes belong in `templates/reporting/report-structure.md` [docs/community.md:36]().

**Sources:** [docs/community.md:1-75](), [docs/adapters/contributing-new-coding-agent.md:1-50](), [docs/adapters/README.md:1-80]().

---

## Technical Data Flow: Extension Registration

The following diagram illustrates how community-contributed entities are registered and resolved by the system, mapping natural language intent to code entities.

### Extension Resolution Logic
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        "User Prompt" --> "Intent Discovery"
    end

    subgraph "Code Entity Space (Resolution)"
        "Intent Discovery" -- "Lookup" --> R["routing.md (various)"]
        R -- "Model Selection" --> M["models/*.md"]
        R -- "Style Selection" --> S["templates/style/*.md"]
        
        "Intent Discovery" -- "Skill Trigger" --> SK["skills/*/SKILL.md"]
        
        SK -- "Load Detail" --> REF["references/*.md"]
        SK -- "Execute" --> C["scripts/*/cli.mjs"]
        
        C -- "Platform Evidence" --> A["scripts/*/platforms/*.mjs"]
        A -- "Host Profile" --> HP["scripts/host-support/profiles/*.mjs"]
    end
```
**Sources:** [docs/community.md:23-41](), [docs/adapters/README.md:52-60]().

---

## Host Support Lifecycle

The system uses a read-only plugin lifecycle to manage host-specific adapters without mixing product logic into the shell.

### Host Lifecycle Pipeline
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant R as scripts/host-support/index.mjs
    participant P as scripts/host-support/profiles/*.mjs
    participant H as scripts/agent-customize/providers/*.mjs

    U->>R: getHostDescriptor(hostId)
    R->>P: Load host-specific profile
    P-->>R: Returns lifecycle disposition (install/update/verify)
    U->>H: collectAgentCustomizeInventory()
    H-->>U: Returns configured asset items
```
**Sources:** [scripts/coding-agent-practices/inventory.mjs:17-26](), [docs/adapters/README.md:47-68]().

---

## Contribution Boundaries

To maintain architectural integrity, certain areas are restricted:
*   **No Forks for Preferences**: Do not fork built-in models for minor preference changes; use additive models instead [docs/community.md:45]().
*   **Thin Host Shells**: Product logic must remain in canonical `scripts/` or `skills/`, not inside host-specific directories like `.claude-plugin/` or `.qoder-plugin/` [docs/community.md:47-48]().
*   **Privacy**: Do not store raw transcripts or private logs as durable assets [docs/community.md:52-53]().
*   **Core Logic**: Avoid adding broad umbrella modules to `scripts/core/` [docs/community.md:51]().

**Sources:** [docs/community.md:42-55]()

---

## Validation and Packaging Gates

The project uses a rigorous validation pipeline, particularly for the npm package distribution.

### Automated Gates
1.  **Version Alignment**: `verify-pack.mjs` ensures all host-specific manifests (e.g., `.qoder-plugin/plugin.json`, `qwen-extension.json`) match the `package.json` version [scripts/npm-package/verify-pack.mjs:48-66]().
2.  **File Whitelist**: The pack verifier checks for the presence of mandatory files like `LICENSE`, `AGENTS.md`, and core scripts in the final tarball [scripts/npm-package/verify-pack.mjs:130-163]().
3.  **Script Integrity**: Verifies that `package.json` scripts target valid, packaged `.mjs` entrypoints [scripts/npm-package/verify-pack.mjs:111-121]().

### Implementation Lifecycle
```mermaid
sequenceDiagram
    participant C as Contributor
    participant V as scripts/npm-package/verify-pack.mjs
    participant T as Vitest
    participant CI as GitHub Actions

    C->>T: npx vitest run
    C->>V: node scripts/npm-package/verify-pack.mjs
    C->>CI: Push Pull Request
    CI->>T: npm test (Matrix: OS x Node)
    CI->>V: verify-pack.mjs execution
    CI-->>C: Status: Pass/Fail
```
**Sources:** [scripts/npm-package/verify-pack.mjs:1-182](), [docs/community.md:33]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/concepts/glossary.md](docs/docs/concepts/glossary.md)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/docs/reference/architecture.md](docs/docs/reference/architecture.md)
- [docs/i18n/zh-Hans/code.json](docs/i18n/zh-Hans/code.json)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md)
- [docs/specs/2026-08-04-drive-plane-selection.md](docs/specs/2026-08-04-drive-plane-selection.md)
- [docs/specs/2026-08-04-verification-environment-design.md](docs/specs/2026-08-04-verification-environment-design.md)
- [docs/specs/2026-08-04-verify-intent-and-repair-loop.md](docs/specs/2026-08-04-verify-intent-and-repair-loop.md)
- [docs/specs/2026-08-14-inspector-chrome-naming.md](docs/specs/2026-08-14-inspector-chrome-naming.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [docs/src/pages/inspector/index.js](docs/src/pages/inspector/index.js)
- [references/project-harness/README.md](references/project-harness/README.md)
- [references/project-harness/agent-verify-loop.md](references/project-harness/agent-verify-loop.md)
- [references/project-harness/sensitive-write-boundary.md](references/project-harness/sensitive-write-boundary.md)
- [references/project-harness/ui-and-system-drivers.md](references/project-harness/ui-and-system-drivers.md)
- [references/project-harness/verification-environment.md](references/project-harness/verification-environment.md)
- [scripts/harness-inspector/render-html.mjs](scripts/harness-inspector/render-html.mjs)
- [scripts/harness-inspector/report-model.mjs](scripts/harness-inspector/report-model.mjs)
- [scripts/harness-inspector/ui/workbench.css](scripts/harness-inspector/ui/workbench.css)
- [scripts/harness-inspector/ui/workbench.html](scripts/harness-inspector/ui/workbench.html)
- [scripts/harness-inspector/ui/workbench.js](scripts/harness-inspector/ui/workbench.js)
- [test/reporting/harness-inspector.test.mjs](test/reporting/harness-inspector.test.mjs)
- [test/sessions/commit-session-link.test.mjs](test/sessions/commit-session-link.test.mjs)

</details>



This glossary provides a technical reference for the vocabulary, implementation concepts, and domain-specific terminology used throughout the Better Harness codebase. It serves as a bridge between high-level engineering concepts and their specific manifestations in the code.

## Core Domain Concepts

### Harness
In the context of this project, a **Harness** is the engineering environment surrounding an AI agent that makes a change loop bounded and recoverable [docs/docs/concepts/glossary.md:24-24](). It includes the rules, tools, and configurations that allow an agent to understand, change, validate, and repair code safely [README.md:16-19]().

### Agent Work Loop
The default evaluation model used by the `/better-harness` skill. It decomposes the AI coding lifecycle into five dimensions to identify where a task lost control [README.md:122-125]().

| Dimension | Description | Code Pointer |
| :--- | :--- | :--- |
| **Task Understanding** | Does the agent know the goal and what "done" means? | [docs/src/pages/index.js:12-20]() |
| **Controlled Execution** | Is the work on supported, repeatable paths? | [docs/src/pages/index.js:21-30]() |
| **Change Validation** | Is there evidence the change actually works? | [docs/src/pages/index.js:31-40]() |
| **Reliable Delivery** | Does AI speed bypass quality checks or acceptance? | [docs/src/pages/index.js:41-50]() |
| **Learning Capture** | Does the next task benefit from this one? | [docs/src/pages/index.js:51-61]() |

### Task Episode
A single unit of work performed by an agent, captured as a "session" or "task". The `report-source` capability normalizes these episodes into a standard format for analysis. The system represents these as `Session` objects within the report model [scripts/harness-inspector/report-model.mjs:203-228]().

### Software Fluency
A project-centric lens used for static repository scores. Unlike the Agent Work Loop (which focuses on active task behavior), Software Fluency evaluates the "readiness" of the codebase across capabilities like Context Map and Environment Readiness [docs/docs/concepts/glossary.md:26-26]().

### AI Readiness Ladder
A maturity scale ranging from **L1 (Awareness)** to **L5 (Closed-Loop)**. It is used to categorize the sophistication of a repository's harness and the autonomy of its agents [docs/docs/concepts/glossary.md:36-36]().

---

## Technical Implementation Terms

### Evidence Bundle
The collection of artifacts gathered by the harness analysis capability. It includes static project files, git history, and session logs, forming the basis for the findings report [README.md:130-132]().

### Blast Radius
A metric calculated by a symbol-graph analysis of a change. It uses language parsers to determine the reach and impact of a diff [docs/docs/concepts/glossary.md:61-61]().

### SKILL.md
The canonical entrypoint and execution contract for an agent skill. It defines the skill's name, description, operational modes, and routing logic [README.md:142-144]().

### AGENTS.md
A repository-level instruction file that agents read to understand local project rules, available skills, and specific constraints [README.md:128-128]().

### Host Adapter
Thin shells that integrate Better Harness with specific AI environments (Claude Code, Codex, Qoder, Cursor, etc.) [docs/docs/hosts/adapter-matrix.md:9-12](). They handle native install metadata and session evidence extraction [docs/docs/hosts/adapter-matrix.md:24-35]().

### Porcelain State
Refers to the deterministic, machine-readable output of CLI commands (often JSON), as opposed to human-centric formatting [scripts/harness-inspector/report-model.mjs:6-7]().

### Traceability Chain
The link from a requirement to its implementation and verification, often traced from a `Story` to its `Session` and `Commit` links [scripts/harness-inspector/report-model.mjs:300-318]().

---

## Evidence & Analysis (Harness Inspector)

### Harness Inspector
A local, read-only delivery provenance workbench that correlates product intent (Feature Tree), coding-agent sessions, tool calls, and Git commits [README.md:70-73](). It is invoked via `npx @qoder-ai/better-harness inspector` [docs/src/pages/inspector/index.js:42-42]().

### Evidence States (Inspector)
The Inspector classifies links between entities into specific states to denote confidence [docs/i18n/zh-Hans/code.json:98-109]():
* **Explicit:** Retained references directly connect a Story, Session, or Commit [scripts/harness-inspector/ui/workbench.js:88-88]().
* **Observed:** Session and Commit share exact repository paths [scripts/harness-inspector/report-model.mjs:157-157]().
* **Candidate:** Structural or timing information suggests a useful link that requires human confirmation [scripts/harness-inspector/report-model.mjs:85-85]().
* **Contextual:** Nearby history helps explain the delivery but does not claim a direct link [scripts/harness-inspector/report-model.mjs:8-8]().

### NormalizedToolActivityV1
A schema for tool activity that classifies calls into "families" (inspect, change, execute, verify, coordinate, deliver) to allow cross-platform analysis [scripts/harness-inspector/report-model.mjs:15-21]().

### Feature Tree / Capability Tree
A hierarchical checklist (often parsed from Markdown) that defines the intended product capabilities. It serves as the "Intent" lane in the Inspector [scripts/harness-inspector/report-model.mjs:69-95]().

### Entire-Checkpoint / Harness-Session Trailer
Git commit trailers used to create **Explicit** links. `Harness-Session` correlates a commit to a specific agent session ID [test/reporting/harness-inspector.test.mjs:158-158]().

### Drive Plane (D0–D4)
A classification for verification environments, ranging from D0 (No Driver) to D4 (Full System/UI Driver) [references/project-harness/ui-and-system-drivers.md:1-10]().

---

## Data Flow Diagrams

### From Natural Language to Code Entities
This diagram maps conceptual "Agent Work Loop" dimensions to the specific code modules and schemas that implement them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Task Understanding"]
        B["Controlled Execution"]
        C["Change Validation"]
        D["Reliable Delivery"]
        E["Learning Capture"]
    end

    subgraph "Code Entity Space"
        A --> FT["FeatureTree (report-model.mjs)"]
        B --> NTA["NormalizedToolActivityV1"]
        C --> VLOOP["agent-verify-loop.md"]
        D --> CSL["correlate.mjs (commit-session-link)"]
        E --> RD["learning-loop-research-basis"]
    end

    subgraph "Implementation Classes"
        FT --> BHIR["buildHarnessInspectorReport"]
        NTA --> PTA["projectToolActivity"]
        CSL --> BSL["buildStoryLinks"]
    end
```
**Sources:** [scripts/harness-inspector/report-model.mjs:15-21](), [scripts/harness-inspector/report-model.mjs:134-164](), [docs/src/pages/index.js:12-61]()

### Harness Inspector Evidence Correlation
This diagram illustrates how the `buildHarnessInspectorReport` function bridges disparate data sources into a unified report.

```mermaid
graph LR
    subgraph "Raw Evidence"
        GT["Git Log (git-facts.mjs)"]
        ST["Session Transcripts"]
        MD["Feature Markdown"]
    end

    subgraph "Correlation Engine (report-model.mjs)"
        GT --> PC["projectCommit"]
        ST --> PS["projectSession"]
        MD --> STREE["safeTree"]
        
        PC & PS & STREE --> BSL["buildStoryLinks"]
    end

    subgraph "Workbench UI (workbench.js)"
        BSL --> WB["Workbench View"]
        WB --> ED["Evidence Drawer"]
    end
```
**Sources:** [scripts/harness-inspector/report-model.mjs:97-132](), [scripts/harness-inspector/report-model.mjs:203-228](), [scripts/harness-inspector/report-model.mjs:300-318](), [scripts/harness-inspector/ui/workbench.js:43-47]()

---

## Reference Table: Support Tracks & Logic

| Concept | Implementation / Logic | Purpose |
| :--- | :--- | :--- |
| **Bootstrap Track** | `references/bootstrap/` | Guides 0→1 setup for projects without an existing harness. |
| **Evidence Drawer** | `evidence-drawer` (workbench.html) | Explains the confidence and limitations of a selected link [scripts/harness-inspector/ui/workbench.html:43-47](). |
| **Session Replay** | `sessionMode: 'replay'` (workbench.js) | A read-only playback of agent activity and tool calls [scripts/harness-inspector/ui/workbench.js:47-52](). |
| **Tool Families** | `TOOL_FAMILIES` (report-model.mjs) | Groups tools like `Read` (inspect) and `Bash` (verify) [scripts/harness-inspector/report-model.mjs:15-15](). |
| **ULID** | Session ID convention | Provides sortable, unique identifiers for task episodes. |

**Sources:** [scripts/harness-inspector/report-model.mjs:15-21](), [scripts/harness-inspector/ui/workbench.js:35-58](), [scripts/harness-inspector/ui/workbench.html:43-47]()