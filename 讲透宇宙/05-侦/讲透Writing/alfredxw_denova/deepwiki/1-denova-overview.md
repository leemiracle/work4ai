<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 1 Denova Overview · fetched 2026-11-12 -->

# Denova Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- README.en.md
- README.md
- docs/tests/large-change-regression-checklist.md
- npm/package.json
- web/package.json
- web/src/App.tsx
- web/src/components/workbench/ModeRouter.tsx
- web/src/components/workbench/WorkbenchShell.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/i18n/locales/en-US/workbench.ts
- web/src/i18n/locales/zh-CN/workbench.ts

</details>



Denova is an AI creative platform designed for long-form novel writing and interactive role-playing games (RPG). It integrates a professional writing IDE, an interactive story engine, structured lore management, and autonomous Agent workflows into a single project-centric workspace [README.md:6-7]().

The system is built to handle the complexities of long-term creative projects by maintaining durable context through structured lore, version control, and specialized Agent tools [README.en.md:50-52]().

## Core Architecture

Denova follows a client-server architecture. The backend is a Go-based service providing the Agent execution engine, filesystem management, and story orchestration. The frontend is a React application that provides a high-performance workbench for different creative modes [README.md:100-115]().

### System Concept Bridge

The following diagram maps high-level functional areas to their primary code entry points and data structures.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface (React)"
        [App.tsx] --> [WorkbenchShell.tsx]
        [WorkbenchShell.tsx] --> [ModeRouter.tsx]
        [ModeRouter.tsx] --> IDE["Writing Mode (IDE)"]
        [ModeRouter.tsx] --> Game["Game Mode (Interactive)"]
        [ModeRouter.tsx] --> Chat["Agent Chat Workspace"]
    end

    subgraph "Backend Services (Go)"
        API["Hertz API Routes"] --> AgentCore["Agent Core (agent module)"]
        API --> Workspace["Workspace & File Service"]
        API --> Director["Story Director"]
        Workspace --> Git["Git-backed Versioning"]
    end

    [ModeRouter.tsx] -- "SSE/JSON API" --> API
```
Sources: [web/src/App.tsx:69-146](), [web/src/components/workbench/ModeRouter.tsx:52-163](), [web/src/components/workbench/WorkbenchShell.tsx:113-146](), [README.md:54-64]()

## Key Operating Modes

Denova operates primarily through two specialized workbenches, coordinated by the `ModeRouter` [web/src/components/workbench/ModeRouter.tsx:52-55]().

| Mode | Purpose | Core Components |
|:---|:---|:---|
| **Writing Mode** | Professional fiction production, chapter management, and AI-assisted editing. | `WritingSidebar`, `MarkdownEditor`, `ChangeReview` |
| **Game Mode** | Interactive narrative, branching stories, and turn-based RPG mechanics. | `InteractiveLayout`, `StoryDirector`, `ActorState` |
| **Agent Workspace** | General-purpose autonomous task execution and project-wide chat. | `AgentChatWorkbenchRoute`, `AgentPanel` |

For details on setting up and running these modes, see [Getting Started & Installation](#1.1).

Sources: [web/src/components/workbench/ModeRouter.tsx:30-40](), [README.md:66-75](), [CHANGELOG.md:17-18]()

## Major Subsystems

### 1. Agent Execution Engine
The `agent` core is provider-neutral, supporting protocols like OpenAI Chat Completions, Anthropic Messages, and custom adapters [CHANGELOG.md:27-28](). It manages the `Agent` → `Session` → `Run` lifecycle and executes tools ranging from filesystem access to web search [README.md:57-59]().

### 2. Workbench & Layout System
The `WorkbenchShell` provides a persistent UI framework including the activity bar, sidebar, and a stable portal system for UI consistency [web/src/components/workbench/WorkbenchShell.tsx:158-162](). It manages the visibility of panels like `Lore`, `Versions`, and `Trajectory` [web/src/components/workbench/WorkbenchShell.tsx:68-79]().

### 3. Change Management & Review
All Agent modifications are tracked via `WorkspaceChangeGroup`. Users can review diffs, provide feedback, or perform atomic undos using the `AgentChangeSummaryCard` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]().

**Agent Change Flow**
```mermaid
graph LR
    [AgentRun] --> [WorkspaceChangeGroup]
    [WorkspaceChangeGroup] --> Card["AgentChangeSummaryCard"]
    Card --> Review["ReviewDiffEditor"]
    Card --> Undo["undoProjectChangeGroup"]
```
Sources: [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-85](), [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:93-99]()

### 4. Project & Lore Domain
Denova uses a project-ID-based structure. Durable assets like characters, world-building rules, and narrative styles are stored in the `Lore` library, which serves as a structured context source for both Writing and Game modes [README.en.md:59-61]().

## Deeper Exploration

- **[Getting Started & Installation](#1.1)**: Instructions for binary installation, source builds, and initial configuration.
- **[Project Conventions & Contribution Guide](#1.2)**: Technical standards, `AGENTS.md` protocols, and development workflows.

Sources: [CHANGELOG.md:37-38](), [README.md:86-109]()

---

