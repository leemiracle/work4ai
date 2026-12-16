<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml
- skills/SKILL.md

</details>



## Purpose and Scope

InkOS is a multi-agent novel production system designed to automate the end-to-end process of writing, auditing, and revising long-form fiction and interactive content. It addresses the fundamental challenges of LLM-generated content—narrative drift, character amnesia, and "AI-style" prose—through a persistent state management system called **Truth Files** and a specialized 10-agent pipeline. 

With the release of v1.6.0, InkOS has expanded from a story-writing tool into a comprehensive **Story Creation AI Agent** system, supporting interactive film/games with branching story graphs, traceable web research, and a pluggable **Skill System** for specialized domain knowledge.

**Sources:** [README.md:35-37](), [README.en.md:28-30](), [packages/cli/package.json:2-4](), [CHANGELOG.md:7-15]()

## System Capabilities

InkOS provides a professional-grade workbench for automated fiction production across multiple interfaces:

*   **Multi-Agent Pipeline**: Orchestrates agents (Radar, Planner, Composer, Architect, Writer, Auditor, Reviser, etc.) to handle specific creative and logical tasks [skills/SKILL.md:12-16]().
*   **Truth Files System**: Maintains 7 canonical markdown/JSON files that track world state, character matrices, and plot hooks to ensure long-term continuity [skills/SKILL.md:17-18]().
*   **InkOS Studio 1.6**: A local Web workbench (Vite + React + Hono) for visual book management, real-time progress tracking, and truth file editing. It now includes a visual editor for interactive film story graphs [packages/studio/package.json:2-7](), [CHANGELOG.md:11-12]().
*   **Interactive Film & Play**: Support for branching story graphs, variables/flags, relationship states, and exportable interactive project packages [README.en.md:37-37]().
*   **Runtime Skill System**: Allows injecting professional rules and prompt packs (e.g., detective play, screenplay formatting) into the chat surface via `@skill-id` [README.md:119-122]().
*   **Traceable Web Research**: A `research_web` tool that generates sourced Markdown reports for worldbuilding, era details, and market analysis without polluting the story canon [CHANGELOG.md:13-13]().
*   **AIGC Detection & Mitigation**: Built-in 33-dimension auditing that detects "AI-tell" markers and automatically triggers "anti-detect" revision loops [skills/SKILL.md:52-52]().
*   **Multi-Model Routing**: Ability to assign different LLMs to different agents (e.g., Claude for writing, GPT-4o for auditing) to balance cost and quality [README.md:231-236]().

**Sources:** [README.md:40-63](), [README.en.md:33-68](), [skills/SKILL.md:10-18](), [CHANGELOG.md:9-15]()

## Core Architecture & Data Flow

InkOS operates as a monorepo consisting of three primary packages that share a unified interaction kernel.

### Package Structure

| Package | Role | Key Technologies |
| :--- | :--- | :--- |
| `packages/core` | The engine: contains agents, state management, and the pipeline. | TypeScript, Zod, TypeBox, Pi-AI [packages/core/package.json:57-66]() |
| `packages/cli` | CLI entry point and the React-Ink TUI dashboard. | Commander.js, Ink, React [packages/cli/package.json:51-62]() |
| `packages/studio` | Web-based workbench and API server. | Hono, Vite, React, Tailwind, Zustand [packages/studio/package.json:33-59]() |

**Sources:** [package.json:26-31](), [packages/core/package.json:2-4](), [packages/cli/package.json:51-53](), [packages/studio/package.json:3-4]()

### Bridging Natural Language to Code Entities

The system exposes a shared interaction kernel that allows natural language prompts to trigger specific code-level actions. This is unified into a single **Action Surface** where heavy actions are confirmed by the user before execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Write the next chapter'"]
        SkillCmd["'@detective-play investigate the clue'"]
        ResearchCmd["'Research 1920s Shanghai fashion'"]
    end

    subgraph "Interaction Kernel (Action Surface)"
        Router["InteractionRouter<br/>(Intent Analysis)"]
        SkillLoader["SkillManager<br/>(Load .inkos/skills/)"]
    end

    subgraph "Code Entity Space (packages/core/)"
        WriteNext["PipelineRunner.writeNextChapter()"]
        PlayStep["PlayEngine.step()"]
        ResearchTool["WebResearcher.research_web()"]
        WriterAgent["WriterAgent.run()"]
        Auditor["ContinuityAuditor.audit()"]
    end

    UserPrompt --> Router
    SkillCmd --> SkillLoader
    SkillLoader --> Router
    ResearchCmd --> Router
    Router -->|"triggers"| WriteNext
    Router -->|"triggers"| PlayStep
    Router -->|"triggers"| ResearchTool
    WriteNext --> WriterAgent
    WriterAgent --> Auditor
```

**Title:** Interaction Kernel to Core Engine Mapping

**Sources:** [README.md:109-115](), [README.en.md:94-100](), [CHANGELOG.md:7-15](), [skills/SKILL.md:19-34]()

## The Truth Files System

Continuity is maintained through the **Truth Files**, which act as the system's long-term memory. These files are persisted as validated JSON (`story/state/*.json`) with Markdown projections for human readability.

```mermaid
graph LR
    subgraph "Canonical Truth Files"
        CS["current_state.md<br/>(World/Context)"]
        CM["character_matrix.md<br/>(Knowledge/Relations)"]
        PH["pending_hooks.md<br/>(Foreshadowing)"]
        PL["particle_ledger.md<br/>(Resources/Stats)"]
        EA["emotional_arcs.md<br/>(Character Growth)"]
        SB["subplot_board.md<br/>(Pacing/Arcs)"]
        ChSum["chapter_summaries.md<br/>(History)"]
    end

    subgraph "State Management (packages/core/state/)"
        SM["StateManager.ts"]
        Val["Zod/TypeBox Validators"]
        DB["SQLite memory.db"]
    end

    Writer["WriterAgent"] -->|"Settlement Phase"| SM
    SM --> Val
    Val -->|"Immutable Update"| CS & CM & PH & PL & EA & SB & ChSum
    SM -->|"Vector-like retrieval"| DB
    Auditor["ContinuityAuditor"] -->|"Reads"| CS & CM & PH & PL & EA & SB & ChSum
```

**Title:** Truth Files Persistence and Validation Flow

**Sources:** [skills/SKILL.md:12-18](), [README.md:59-60](), [CHANGELOG.md:22-23]()

## Multi-Agent Production Pipeline

The production of a single chapter follows a rigorous three-phase lifecycle:

1.  **Planning Phase**: The `PlannerAgent` generates a `ChapterIntent` and `HookAgenda`. The `ComposerAgent` compiles the `RuleStack` (L1-L4 priority) and relevant context, utilizing section-level outline selection to manage context windows [CHANGELOG.md:40-41]().
2.  **Writing & Settlement Phase**:
    *   **Creative**: `WriterAgent` produces the prose draft using governed context (protected vs. compressible layers) [README.en.md:56-56]().
    *   **Settlement**: `Observer` and `Reflector` agents extract facts to update the Truth Files via the `StateManager` [skills/SKILL.md:15-15]().
3.  **Quality Loop**:
    *   `Normalizer` adjusts length without truncation [CHANGELOG.md:97-98]().
    *   `Auditor` runs a 33-dimension check (character memory, logic, AI-tells).
    *   `Reviser` applies "spot-fixes" or full rewrites until critical issues are cleared.

**Sources:** [skills/SKILL.md:10-16](), [README.md:231-236](), [README.en.md:56-56](), [CHANGELOG.md:40-46]()

## Technology Stack

*   **Runtime**: Node.js >= 20.0.0, pnpm workspaces [package.json:38-40]().
*   **Language**: TypeScript 5.8+ [packages/cli/package.json:68]().
*   **LLM Integration**: Native support for OpenAI, Anthropic (with Thinking budget), DeepSeek, MiniMax, Kimi, and custom OpenAI-compatible transports [README.md:199-204]().
*   **Validation**: `zod` and `@sinclair/typebox` for schema enforcement [packages/core/package.json:60-65]().
*   **Storage**: Filesystem-based Markdown/JSON state + SQLite `memory.db` for temporal memory and retrieval [skills/SKILL.md:17-17]().
*   **UI Frameworks**: React 19, Hono (API), Tailwind CSS, Lucide, Framer Motion (Studio), Ink (TUI) [packages/studio/package.json:33-59]().

**Sources:** [package.json:38-40](), [packages/core/package.json:57-66](), [packages/cli/package.json:51-62](), [packages/studio/package.json:33-60]()

---

