<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 9 Development Workflows · fetched 2026-11-19 -->

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/a.svg](!/tags/a.svg)
- [!/tags/c.svg](!/tags/c.svg)
- [!/tags/s.svg](!/tags/s.svg)
- [.claude/agents/development-workflows-research-agent.md](.claude/agents/development-workflows-research-agent.md)
- [.claude/commands/workflows/development-workflows.md](.claude/commands/workflows/development-workflows.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page documents the structured development methodologies and workflow patterns used within the `claude-code-best-practice` repository. It traces the conceptual progression from unstructured "vibe coding" to repeatable, automated agentic engineering.

This is a **PARENT** page. For deep technical details on specific workflows, refer to the child pages linked in each section.

---

## The Progression Model: Vibe to Agentic

The repository defines a journey framework that illustrates progressive adoption of Claude Code features, moving from 0% (unstructured) to 100% (full agentic engineering).

### Journey Levels and Artifacts

As a project matures, it accumulates specific configuration entities in the `.claude/` directory and project root.

| Stage | Level | Key Code Entities | Focus |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Low | `/plan`, `@file`, `/compact` | Better prompting and context management |
| **Stage 2** | Medium | `CLAUDE.md`, `.claude/rules/*.md` | Persistent project memory and rules |
| **Stage 3** | High | `/model`, `/rpi:*`, Task lists | Structured workflows and phase gates |
| **Stage 4** | Pro | `.claude/skills/`, `.claude/agents/` | Domain knowledge and autonomous actors |

For a detailed walkthrough of this journey, see **[Vibe Coding to Agentic Engineering Journey](#9.1)**.

**Diagram: Intent to Code Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space (User Intent)"]
        Intent["'Build a feature'"]
        Refine["'Follow our style'"]
        Auto["'Do it autonomously'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (System Implementation)"]
        Rules[".claude/rules/"]
        Memory["CLAUDE.md"]
        Agents[".claude/agents/"]
        Skills[".claude/skills/"]
    end

    Intent -- "Stage 1: Basic" --> Memory
    Refine -- "Stage 2: Medium" --> Rules
    Auto -- "Stage 4: Pro" --> Agents
    Auto -- "Stage 4: Pro" --> Skills
```
Sources: [README.md:26-35](), [best-practice/claude-settings.md:78-79]()

---

## Core Workflow Patterns

### 1. Cross-Model Development Workflow
This workflow leverages the strengths of different models by alternating between `Claude Code` (typically using Sonnet or Opus for planning/implementation) and `Codex CLI` (for QA and verification). It utilizes a four-step cycle: **PLAN → QA REVIEW → IMPLEMENT → VERIFY**. This is supported by the `modelOverrides` setting which allows mapping Anthropic IDs to provider-specific IDs [best-practice/claude-settings.md:55-55]().

For details, see **[Cross-Model Development Workflow](#9.2)**.

Sources: [README.md:33-37](), [best-practice/claude-settings.md:78-79](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

### 2. Plan Mode and Phase-Gated Development
The `/plan` command triggers a read-only exploration mode. Claude uses the `Plan` agent type to understand the codebase without making changes. Plans are often managed through the `plansDirectory` setting, which defaults to `~/.claude/plans` [changelog/best-practice/claude-settings/changelog.md:40-40](). Each phase is protected by a "test gate"—a verification step that must pass before the next phase begins.

For details, see **[Plan Mode and Phase-Gated Development](#9.3)**.

**Diagram: Plan Mode Execution Flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "Claude Code (Plan Mode)"
    participant FS as "~/.claude/plans/{feature}.md"

    U->>C: "/plan Add new feature"
    Note over C: "Interview via AskUserQuestion"
    C->>C: "Research Codebase"
    C->>FS: "Create plan file"
    FS-->>U: "Phased plan with test gates"
    U->>C: "Approve & Start Implementation"
    Note over C: "Execute Phase-by-Phase"
```
Sources: [changelog/best-practice/claude-settings/changelog.md:40-40](), [README.md:48-48]()

### 3. Scheduled Tasks and Long-Running Workflows
For tasks that exceed a single session, Claude Code provides the `/loop` command (via the `loop` skill). This allows for autonomous execution for extended periods, with state management and side-chain conversations via `/btw`. The repository includes a `development-workflows.md` command that demonstrates launching agents to perform research in parallel [.claude/commands/workflows/development-workflows.md:7-8](). These long-running tasks are subject to cleanup policies defined by `cleanupPeriodDays` [best-practice/claude-settings.md:82-82]().

For details, see **[Scheduled Tasks and Long-Running Workflows](#9.4)**.

Sources: [.claude/commands/workflows/development-workflows.md:5-8](), [README.md:28-29](), [best-practice/claude-settings.md:82-82]()

### 4. RPI (Research-Plan-Implement) Workflow
A rigorous three-phase workflow designed for complex engineering tasks. It employs a multi-agent team structure and enforces strict validation gates between the Research, Planning, and Implementation phases. The repository utilizes the `development-workflows-research-agent` to facilitate the research phase by analyzing external repositories [.claude/agents/development-workflows-research-agent.md:1-4](). This agent uses tools like `WebFetch` and `mcp__*` to gather data [.claude/agents/development-workflows-research-agent.md:6-17]().

For details, see **[RPI Workflow](#9.5)**.

Sources: [.claude/commands/workflows/development-workflows.md:100-142](), [.claude/agents/development-workflows-research-agent.md:22-26]()

---

## Workflow Orchestration
Advanced workflows in this repository often involve parallel execution and multi-agent coordination. For example, the `development-workflows.md` command orchestrates a research phase by spawning multiple `development-workflows-research-agent` subagents to audit external repositories simultaneously [.claude/commands/workflows/development-workflows.md:100-102]().

**Diagram: Parallel Research Orchestration**

```mermaid
flowchart TD
    Cmd[".claude/commands/workflows/development-workflows.md"]
    A1["subagent_type: 'development-workflows-research-agent'"]
    A2["subagent_type: 'development-workflows-research-agent'"]
    Report["README.md Table Update"]

    Cmd -- "spawn (Phase 1)" --> A1
    Cmd -- "spawn (Phase 1)" --> A2
    A1 -- "WebFetch(*) GitHub API" --> Cmd
    A2 -- "WebFetch(*) GitHub API" --> Cmd
    Cmd -- "Phase 2: Compare & Merge" --> Report
```
Sources: [.claude/commands/workflows/development-workflows.md:100-103](), [.claude/agents/development-workflows-research-agent.md:6-17]()

### Research Protocol Implementation
The research workflow follows a strict protocol defined in the agent configuration, including fetching star counts via `https://api.github.com/repos/{owner}/{repo}`, counting agents in `.claude/agents/`, and identifying unique workflow features [.claude/agents/development-workflows-research-agent.md:32-83](). The agent operates under `permissionMode: bypassPermissions` to ensure uninterrupted data collection [.claude/agents/development-workflows-research-agent.md:19-19]().

Sources: [.claude/agents/development-workflows-research-agent.md:30-113](), [.claude/agents/development-workflows-research-agent.md:19-19]()

---

