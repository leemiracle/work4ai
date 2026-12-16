<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 3 Architecture · fetched 2026-11-12 -->

# Architecture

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



This document describes the overall architecture of InkOS, including its package structure, core design principles, and how major subsystems interact. For detailed information on specific subsystems, see [System Overview](#3.1), [Package Structure](#3.2), [Multi-Agent Pipeline](#3.3), [Truth Files System](#3.4), and [LLM Provider Integration](#3.5).

## Overview

InkOS is implemented as a TypeScript monorepo with three primary packages: `@actalk/inkos` (CLI & TUI), `@actalk/inkos-core` (Engine), and `@actalk/inkos-studio` (Web Workbench). The system follows a multi-agent architecture where a 10-agent pipeline collaborates to produce novel chapters. State persistence is maintained through a canonical "truth files" system that ensures narrative continuity. LLM integration is provider-agnostic, supporting OpenAI, Anthropic, DeepSeek, MiniMax, and custom OpenAI-compatible endpoints. [README.md:34-38](), [README.en.md:28-31]()

The architecture addresses three key challenges in AI-generated long-form fiction:
1.  **Memory consistency** — Seven truth files track world state and character arcs. [skills/SKILL.md:17-18]()
2.  **Quality control** — A 37-dimension audit system (expanded from 26) with automated revision loops. [README.md:161-164](), [CHANGELOG.md:34-34]()
3.  **Interface Flexibility** — Shared interaction kernel across CLI, TUI, and Studio. [README.md:42-44](), [CHANGELOG.md:7-15]()

## Monorepo Structure

InkOS uses `pnpm` workspaces to manage its packages and interdependencies. [package.json:38-43](), [pnpm-lock.yaml:11-22]()

```
inkos/
├── packages/
│   ├── cli/                 # @actalk/inkos (CLI + TUI)
│   │   └── src/ui/          # Ink-based TUI components
│   ├── core/                # @actalk/inkos-core (Engine)
│   │   ├── src/agents/      # 10-agent implementations
│   │   ├── src/interaction/ # Shared interaction kernel
│   │   └── src/state/       # State & Truth File management
│   └── studio/              # @actalk/inkos-studio (Web UI)
│       ├── src/api/         # Hono-based API server
│       └── src/components/  # React/Vite workbench
```

**Package Responsibilities:**

| Package | Responsibility | Entry Point |
| :--- | :--- | :--- |
| `@actalk/inkos` | CLI commands and React/Ink TUI dashboard | [packages/cli/package.json:25-27]() |
| `@actalk/inkos-core` | Multi-agent pipeline, state logic, and LLM abstraction | [packages/core/package.json:21-36]() |
| `@actalk/inkos-studio` | Web-based workbench and API server | [packages/studio/package.json:6-7]() |

Sources: [package.json:1-44](), [packages/cli/package.json:51-62](), [packages/core/package.json:1-36](), [packages/studio/package.json:1-7]()

## High-Level System Architecture

The following diagram illustrates the relationship between the three primary interfaces and the shared core engine.

**System Component Diagram**

```mermaid
graph TB
    subgraph "Interface_Layer"
        CLI["CLI_Commands<br/>(packages/cli/src/commands/)"]
        TUI["TUI_Dashboard<br/>(packages/cli/src/ui/)"]
        Studio["Studio_Workbench<br/>(packages/studio/src/)"]
    end
    
    subgraph "Interaction_Kernel"
        NLRouter["NL_Action_Surface<br/>(packages/core/src/interaction/)"]
        SessionMgr["Session_Manager"]
        Execution["Execution_Controller"]
    end
    
    subgraph "Core_Engine"
        subgraph "Multi-Agent_Pipeline"
            Pipeline["PipelineRunner"]
            Agents["10_Specialized_Agents<br/>(Radar_to_Reviser)"]
        end
        
        subgraph "Persistence_&_State"
            StateMgr["StateManager"]
            TruthFiles["7_Truth_Files<br/>(Markdown/JSON)"]
            MemoryDB["SQLite_Memory_DB<br/>(story/memory.db)"]
        end
        
        subgraph "LLM_Layer"
            LLMClient["LLM_Client_Factory"]
            Providers["Multi-Provider_Support"]
        end
    end

    CLI --> NLRouter
    TUI --> NLRouter
    Studio --> NLRouter
    
    NLRouter --> Pipeline
    Pipeline --> Agents
    Agents --> LLMClient
    Agents --> StateMgr
    
    StateMgr --> TruthFiles
    StateMgr --> MemoryDB
    LLMClient --> Providers
```

Sources: [README.md:42-44](), [README.en.md:37-41](), [skills/SKILL.md:10-18](), [CHANGELOG.md:28-37]()

## Design Principles

### Unified Interaction Kernel
InkOS 1.6+ routes Studio Chat, TUI, and CLI natural-language entry points through a unified "action surface". This ensures that heavy actions (like book creation or chapter writing) require confirmation and that completion is derived from real tool results rather than model prose. [README.md:42-44](), [README.en.md:37-37](), [CHANGELOG.md:15-16]()

### Context Governance
Long-form context is split into **protected** and **compressible** layers. High-priority content like author intent and active hooks are protected, while session history is summarized or compressed only when context budgets are tight to reduce old-history drift. [README.en.md:38-38](), [CHANGELOG.md:40-42]()

### Natural Language Space to Code Entity Space
The following diagram bridges user-facing concepts to the internal code structures that handle them.

**Entity Mapping Diagram**

```mermaid
graph LR
    subgraph "Natural_Language_Space_(User)"
        Intent["'Continue_current_book'"]
        Brief["Creative_Brief_MD"]
        Play["'Pick_up_the_sword'"]
        Research["'Research_Xuanhuan_trends'"]
    end

    subgraph "Code_Entity_Space_(System)"
        ActionSurface["interaction/ActionSurface.ts"]
        Architect["agents/ArchitectAgent.ts"]
        PlayEngine["interaction/PlayEngine.ts"]
        Radar["agents/RadarAgent.ts"]
        State["state/StateManager.ts"]
    end

    Intent --> ActionSurface
    Brief --> Architect
    Play --> PlayEngine
    Research --> Radar
    ActionSurface --> State
    Architect --> State
    PlayEngine --> State
    Radar --> State
```

Sources: [README.md:94-97](), [README.en.md:37-41](), [skills/SKILL.md:10-18](), [CHANGELOG.md:11-16]()

## Core Agent Pipeline

The system employs a 10-agent pipeline to handle the complexities of novel production. [skills/SKILL.md:12-16]()

| Agent | Responsibility | Phase |
| :--- | :--- | :--- |
| **Radar** | Scans market trends and reader preferences. | Planning |
| **Planner** | Generates Chapter Intent and Hook Agenda. | Planning |
| **Composer** | Compiles RuleStack and selects outline sections. | Planning |
| **Architect** | Generates story bibles and volume outlines. | Foundation |
| **Writer** | Produces prose with length governance and craft rules. | Creative |
| **Observer** | Extracts facts and reflects on the new prose. | Settlement |
| **Settler** | Updates the 7 Truth Files with extracted facts. | Settlement |
| **Normalizer** | Adjusts chapter length (LengthNormalizerAgent). | Quality |
| **Auditor** | Performs 37-dimension continuity and quality checks. | Quality |
| **Reviser** | Handles critical issues and spot-fixes. | Quality |

Sources: [skills/SKILL.md:12-16](), [README.md:50-58](), [CHANGELOG.md:34-34]()

## State and Truth Files

InkOS maintains narrative continuity through a persistent state system. All critical story data is stored in `story/state/*.json` (validated by Zod schemas) and projected into human-readable Markdown "Truth Files". [skills/SKILL.md:17-18](), [README.md:127-130]()

**Truth File Mapping**

```mermaid
classDiagram
    class StateManager {
        +snapshotState()
        +rollbackToChapter()
        +updateTruthFiles()
    }
    class TruthFiles {
        current_state.md
        particle_ledger.md
        pending_hooks.md
        chapter_summaries.md
        subplot_board.md
        emotional_arcs.md
        character_matrix.md
    }
    StateManager --> TruthFiles : manages
```

Sources: [README.md:175-188](), [skills/SKILL.md:17-18](), [CHANGELOG.md:121-122]()

## LLM Integration

The LLM layer provides a unified transport for various providers. It supports multi-model routing, allowing users to assign different models to different agents (e.g., a high-creativity model for the `Writer` and a high-logic model for the `Auditor`). [README.md:186-197](), [README.en.md:152-163]()

Key features include:
*   **Provider Bank**: Pre-configured settings for Google Gemini, Moonshot, MiniMax, DeepSeek, and more. [README.md:115-120](), [CHANGELOG.md:91-97]()
*   **Aggregator Support**: Native entries for [kkaiapi](https://kkaiapi.com/) and OpenRouter. [README.md:58-59](), [README.en.md:75-82]()
*   **Flexible Config**: Supports Studio visual settings, global `.env`, and project-specific secrets. [README.md:103-104](), [README.en.md:98-99]()

For details, see [LLM Provider Integration](#3.5).

Sources: [README.md:103-197](), [README.en.md:98-163](), [CHANGELOG.md:91-97]()

---

