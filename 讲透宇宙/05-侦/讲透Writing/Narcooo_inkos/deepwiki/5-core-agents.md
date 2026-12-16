<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 5 Core Agents · fetched 2026-11-12 -->

# Core Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/utils/narrative-control.ts

</details>



This page provides an overview of InkOS's core agent architecture and the specialized agents that collectively produce novel chapters. Each agent performs a distinct operation in the writing pipeline, from foundation building to generation and quality assurance.

For detailed documentation of each agent's implementation, see:
- [Agent Architecture](#5.1) — Explain the `BaseAgent` class, `AgentContext`, `LLMClient` injection, and the agent session system used by the natural language agent mode.
- [Architect Agent](#5.2) — Document foundation generation: story frame, volume map, roles, book rules, and the Foundation Reviewer gatekeeper.
- [Planner and Composer Agents](#5.3) — Document the `PlannerAgent` (Intent generation) and `ComposerAgent` (Context/RuleStack compilation).
- [Writer Agent](#5.4) — Document chapter generation, the two-phase creative/settlement approach, and prompt construction.
- [Continuity Auditor](#5.5) — Document the 37-dimension audit system, issue detection, and AI-tell analysis.
- [Reviser Agent](#5.6) — Document revision modes (polish, rewrite, rework, anti-detect, spot-fix) and the patch mechanism.
- [Radar Agent](#5.7) — Document market scanning, trend analysis, and web search integration.

---

## Purpose and Architecture

InkOS implements a multi-agent pipeline where each agent is a specialized LLM-powered component. This separation of concerns prevents the context overload and role confusion that occurs when a single LLM is asked to handle all narrative aspects simultaneously.

The core agents are:

| Agent | Responsibility | Implementation |
|-------|---------------|----------------|
| **Radar** | Market trend scanning and reader preference analysis | [packages/core/src/agents/radar.ts:18]() |
| **Architect** | Book foundation generation: story frame, volume map, roles, and initial state | [packages/core/src/agents/architect.ts:106]() |
| **Planner** | Generates `ChapterIntent` (Goal, Conflicts, Hook Agenda) | [packages/core/src/agents/planner.ts:10]() |
| **Composer** | Compiles `ContextPackage` and `RuleStack` for the writer | [packages/core/src/agents/composer.ts:11]() |
| **Writer** | Chapter prose generation and state settlement | [packages/core/src/agents/writer.ts:135]() |
| **Auditor** | 37-dimension quality validation against truth files | [packages/core/src/agents/continuity.ts:1]() |
| **Reviser** | Content revision based on audit issues | [packages/core/src/agents/reviser.ts:111]() |

Sources: [packages/core/src/pipeline/runner.ts:8-21](), [packages/core/src/agents/writer.ts:135-138]()

---

## Agent Pipeline Flow

The following diagram maps the "Natural Language Space" of user intent to the "Code Entity Space" of the pipeline's execution.

**Pipeline Orchestration (NL Space to Code Entity Space)**

```mermaid
sequenceDiagram
    participant User as "User / Agent Mode"
    participant PR as "PipelineRunner"
    participant Planner as "PlannerAgent"
    participant Composer as "ComposerAgent"
    participant Writer as "WriterAgent"
    participant Auditor as "ContinuityAuditor"
    participant Reviser as "ReviserAgent"
    participant SM as "StateManager"

    User->>PR: write_full_pipeline(bookId)
    PR->>SM: acquireBookLock()
    
    Note over PR: Phase 1: Planning
    PR->>Planner: planChapter(input)
    Planner-->>PR: ChapterIntent (Goal, Hooks)
    
    Note over PR: Phase 2: Composition
    PR->>Composer: composeGovernedChapter(input)
    Composer-->>PR: ContextPackage + RuleStack
    
    Note over PR: Phase 3: Generation
    PR->>Writer: writeChapter(WriteChapterInput)
    Writer-->>PR: WriteChapterOutput (Prose + State Delta)
    
    Note over PR: Phase 4: Quality Loop
    PR->>Auditor: auditChapter(content)
    Auditor-->>PR: AuditResult (issues[])
    
    alt Critical Issues Found
        PR->>Reviser: reviseChapter(issues, mode="spot-fix")
        Reviser-->>PR: ReviseOutput (revisedContent)
    end
    
    PR->>SM: snapshotState(chapterNumber)
    PR->>SM: releaseLock()
```

Sources: [packages/core/src/pipeline/runner.ts:36-54](), [packages/core/src/agents/writer.ts:152-160](), [packages/core/src/agents/composer.ts:11-12]()

---

## Agent Context and Base Architecture

All agents extend `BaseAgent` and share a common `AgentContext`. This context provides the infrastructure for LLM communication, project-level file access, and logging.

**Agent Hierarchy and Infrastructure**

```mermaid
graph TB
    subgraph "Core Agents (Code Entity Space)"
        BaseAgent["BaseAgent"]
        ArchitectAgent["ArchitectAgent"]
        WriterAgent["WriterAgent"]
        PlannerAgent["PlannerAgent"]
        ComposerAgent["ComposerAgent"]
        ContinuityAuditor["ContinuityAuditor"]
        ReviserAgent["ReviserAgent"]
        
        BaseAgent --> ArchitectAgent
        BaseAgent --> WriterAgent
        BaseAgent --> PlannerAgent
        BaseAgent --> ComposerAgent
        BaseAgent --> ContinuityAuditor
        BaseAgent --> ReviserAgent
    end
    
    subgraph "Shared Infrastructure"
        AgentContext["AgentContext<br/>{ client, model, projectRoot }"]
        LLMClient["LLMClient<br/>(chat / chatCompletion)"]
        StateManager["StateManager<br/>(Truth File I/O)"]
        MemoryDB["MemoryDB<br/>(Narrative Fact Store)"]
    end
    
    AgentContext --> BaseAgent
    BaseAgent -->|"chat()"| LLMClient
    BaseAgent -->|"chatCompletion()"| LLMClient
    StateManager --> PR["PipelineRunner"]
```

Sources: [packages/core/src/agents/base.ts:15-101](), [packages/core/src/agents/writer.ts:135](), [packages/core/src/state/manager.ts:23](), [packages/core/src/state/memory-db.ts:24]()

---

## Core Agent Responsibilities

### Architect Agent - Foundation Building
The `ArchitectAgent` is responsible for generating the structural foundations of a new book or fanfic. It produces the `story_frame.md` (thematic core), `volume_map.md` (pacing and arcs), and role cards in the `roles/` directory [packages/core/src/agents/architect.ts:19-56](). It also initializes the `pending_hooks.md` pool with "startChapter=0" seeds [packages/core/src/agents/architect.ts:33]().

### Writer Agent - Prose & State Settlement
The `WriterAgent` is the primary generator. It operates in a two-phase approach:
1.  **Creative Generation**: Producing the chapter prose using a `RuleStack` and `ContextPackage` [packages/core/src/agents/writer.ts:152-178]().
2.  **State Settlement**: Updating the seven canonical truth files (e.g., `current_state.md`, `particle_ledger.md`) based on the events of the chapter [packages/core/src/agents/writer.ts:114-123]().

It utilizes `parseCreativeOutput` and `parseSettlementOutput` to extract structured data from LLM responses [packages/core/src/agents/writer.ts:9-39]().

### Continuity Auditor - The 37-Dimension Guard
The `ContinuityAuditor` performs a multi-dimensional check against the truth files. It detects issues across narrative, logic, and style dimensions (e.g., OOC check, power scaling, lexical fatigue) [packages/core/src/agents/continuity.ts:48-86](). It also incorporates deterministic checks via `analyzeAITells` [packages/core/src/agents/ai-tells.ts:21]() and `analyzeSensitiveWords` [packages/core/src/agents/sensitive-words.ts:22]().

### Reviser Agent - Targeted Fixes
The `ReviserAgent` addresses issues identified by the Auditor using several modes:
*   **`spot-fix`**: Minimal change mode using `applySpotFixPatches` [packages/core/src/agents/reviser.ts:16]().
*   **`anti-detect`**: Rewriting to reduce AI-generated signatures by breaking sentence patterns and removing "AI markers" like "不禁" or "仿佛" [packages/core/src/agents/reviser.ts:96-107]().
*   **`polish`/`rewrite`/`rework`**: Varying levels of creative intervention [packages/core/src/agents/reviser.ts:91-95]().

### Natural Language Agent Mode
In addition to the pipeline agents, InkOS includes a conversational `AgentSession` system. This system allows users to interact with the project via a chat interface, utilizing tools like `propose_action` (to trigger production workflows), `read`, `grep`, and `sub_agent` (to delegate tasks to core agents like the `WriterAgent`) [packages/core/src/agent/agent-session.ts:18-39]().

Sources: [packages/core/src/agents/reviser.ts:15-16](), [packages/core/src/agent/agent-session.ts:115-132]()

---

## Summary of Truth File Interaction

Agents maintain continuity by reading from and writing to the seven canonical truth files.

| Truth File | Primary Agent | Purpose |
|------------|---------------|---------|
| `current_state.md` | Writer / Reviser | Physical locations, character status, and current facts [packages/core/src/agents/writer.ts:168](). |
| `particle_ledger.md` | Writer / Reviser | Numerical resources, XP, and power scaling [packages/core/src/agents/writer.ts:169](). |
| `pending_hooks.md` | Writer / Reviser | Foreshadowing and plot threads [packages/core/src/agents/writer.ts:170](). |
| `chapter_summaries.md` | Writer | Historical log of events and chapter metadata [packages/core/src/agents/writer.ts:171](). |
| `subplot_board.md` | Writer | Active narrative threads and progress [packages/core/src/agents/writer.ts:172](). |
| `emotional_arcs.md` | Writer | Character internal states and growth [packages/core/src/agents/writer.ts:173](). |
| `character_matrix.md` | Writer | Relational data between characters [packages/core/src/agents/writer.ts:174](). |

Sources: [packages/core/src/agents/writer.ts:156-178](), [packages/core/src/pipeline/runner.ts:34-43]()

---

