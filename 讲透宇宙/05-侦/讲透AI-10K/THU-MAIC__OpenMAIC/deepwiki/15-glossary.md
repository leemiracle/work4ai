<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [components/edit/surfaces/slide/slide-edit-session.ts](components/edit/surfaces/slide/slide-edit-session.ts)
- [components/edit/surfaces/slide/use-slide-surface.ts](components/edit/surfaces/slide/use-slide-surface.ts)
- [components/slide-renderer/Editor/Canvas/index.tsx](components/slide-renderer/Editor/Canvas/index.tsx)
- [components/slide-renderer/components/element/TextElement/index.tsx](components/slide-renderer/components/element/TextElement/index.tsx)
- [lib/contexts/scene-context.tsx](lib/contexts/scene-context.tsx)
- [lib/hooks/use-canvas-operations.ts](lib/hooks/use-canvas-operations.ts)
- [lib/server/agent-runtime/document-writes.ts](lib/server/agent-runtime/document-writes.ts)
- [lib/server/pbl-v3/file-read.ts](lib/server/pbl-v3/file-read.ts)
- [lib/server/pbl-v3/runner-tools.ts](lib/server/pbl-v3/runner-tools.ts)
- [lib/server/pbl-v3/teaching-prompt.ts](lib/server/pbl-v3/teaching-prompt.ts)
- [lib/store/stage.ts](lib/store/stage.ts)
- [lib/workbench/stage-freshness.ts](lib/workbench/stage-freshness.ts)
- [lib/workbench/use-workbench-session.ts](lib/workbench/use-workbench-session.ts)
- [package.json](package.json)
- [packages/@openmaic/dsl/README.md](packages/@openmaic/dsl/README.md)
- [packages/@openmaic/dsl/src/index.ts](packages/@openmaic/dsl/src/index.ts)
- [packages/@openmaic/dsl/src/interactive.ts](packages/@openmaic/dsl/src/interactive.ts)
- [packages/@openmaic/dsl/src/legacy-line-geometry.ts](packages/@openmaic/dsl/src/legacy-line-geometry.ts)
- [packages/@openmaic/dsl/src/normalize.ts](packages/@openmaic/dsl/src/normalize.ts)
- [packages/@openmaic/dsl/src/schema-roots.ts](packages/@openmaic/dsl/src/schema-roots.ts)
- [packages/@openmaic/dsl/src/validate.ts](packages/@openmaic/dsl/src/validate.ts)
- [packages/@openmaic/dsl/src/version.ts](packages/@openmaic/dsl/src/version.ts)
- [packages/@openmaic/dsl/test/normalize.test.ts](packages/@openmaic/dsl/test/normalize.test.ts)
- [packages/@openmaic/dsl/test/stage.test.ts](packages/@openmaic/dsl/test/stage.test.ts)
- [packages/@openmaic/dsl/test/validate.test.ts](packages/@openmaic/dsl/test/validate.test.ts)
- [packages/@openmaic/dsl/test/version.test.ts](packages/@openmaic/dsl/test/version.test.ts)
- [tests/agent-runtime/document-writes.test.ts](tests/agent-runtime/document-writes.test.ts)
- [tests/edit/slide-edit-session-remote-change.test.ts](tests/edit/slide-edit-session-remote-change.test.ts)
- [tests/edit/slide-text-measurement-save.test.ts](tests/edit/slide-text-measurement-save.test.ts)
- [tests/edit/text-empty-cleanup.test.ts](tests/edit/text-empty-cleanup.test.ts)
- [tests/pbl/v3/context-projection.test.ts](tests/pbl/v3/context-projection.test.ts)
- [tests/pbl/v3/conversation.test.ts](tests/pbl/v3/conversation.test.ts)
- [tests/pbl/v3/file-read.test.ts](tests/pbl/v3/file-read.test.ts)
- [tests/pbl/v3/runtime.pg.test.ts](tests/pbl/v3/runtime.pg.test.ts)
- [tests/workbench/stage-freshness-sync.test.ts](tests/workbench/stage-freshness-sync.test.ts)
- [tests/workbench/stage-freshness-unsaved-edits.test.ts](tests/workbench/stage-freshness-unsaved-edits.test.ts)
- [tests/workbench/stage-freshness-whole-document-save.test.ts](tests/workbench/stage-freshness-whole-document-save.test.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, abbreviations, and core domain concepts used throughout the OpenMAIC repository. It serves as an authoritative reference for onboarding engineers to map high-level educational and multi-agent concepts to their concrete technical implementations and file paths.

Sources: [CHANGELOG.md:1-47](), [README.md:1-50]()

---

## 1. Core Domain Concepts

### Stage
A **Stage** represents a complete educational course or classroom instance. It contains course metadata, configuration, and an ordered list of scenes.
* **Implementation**: Managed in the Zustand store [lib/store/stage.ts:1-12]() and typed via `Stage` in [lib/types/stage.ts:1-11]().
* **Sources**: [lib/store/stage.ts:1-12](), [lib/types/stage.ts:1-11]()

### Scene
A **Scene** is the fundamental unit of presentation or interaction within a Stage. Scenes can be slides, quizzes, interactive simulations, or project-based learning modules.
* **Implementation**: Defined as `Scene` with content unions (`SlideContent`, `QuizContent`, etc.) in [lib/types/stage.ts:1-15]().
* **Sources**: [lib/types/stage.ts:1-15]()

### PBL v2 & v3 (Project-Based Learning)
**PBL v2** and **PBL v3** are advanced learning runtimes. PBL v2 provides role selection, document persistence [lib/store/stage.ts:21-22](), and hydration loops [lib/store/stage.ts:22-22](). PBL v3 introduces sandboxed execution environments, multi-role agent tutoring, milestones, and real-time application previews [tests/pbl/v3/runtime.pg.test.ts:1-33]().
* **Implementation**: Located under `lib/pbl/v2/` and `lib/pbl/v3/`.
* **Sources**: [lib/store/stage.ts:21-22](), [tests/pbl/v3/runtime.pg.test.ts:1-33]()

### Study
A **Study** tracks learner engagement, persistence data, and progress across courses or PBL environments.
* **Implementation**: Managed via PostgreSQL persistence tables and schema controllers like `ensurePBLProjectSchema` [tests/pbl/v3/runtime.pg.test.ts:19-19]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:1-20]()

### workspaceId
A **workspaceId** is an identifier scoping model configurations, agent sessions, and background generation runs to a specific owner or tenant context.
* **Implementation**: Resolved via background workspace functions such as `backgroundWorkspaceId` [tests/pbl/v3/runtime.pg.test.ts:110-113]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:110-113]()

Sources: [lib/store/stage.ts:1-25](), [lib/types/stage.ts:1-15](), [tests/pbl/v3/runtime.pg.test.ts:1-33]()

---

## 2. Architecture & Execution Terms

### Pi Director Loop
The **Pi director loop** is the core event-driven orchestration loop powering agent interactions, chat runtimes, tool invocation, and multi-agent discussions.
* **Implementation**: Built on top of `@earendil-works/pi-agent-core` [package.json:58-58]() and managed in `lib/server/agent-runtime/`.
* **Sources**: [package.json:58-58](), [lib/workbench/use-workbench-session.ts:1-25]()

### StreamBuffer
The **StreamBuffer** handles asynchronous data streaming and pacing for media execution, Text-to-Speech (TTS) audio chunks, and timeline synchronization.
* **Implementation**: Found across media streaming adapters and playback components.
* **Sources**: [lib/workbench/use-workbench-session.ts:1-25]()

### Stage Freshness
**Stage Freshness** is a synchronization mechanism that compares local document state against server-side manifests (`StageManifest`) to perform narrow scene re-fetches and prevent race conditions between agent edits and user changes.
* **Implementation**: Implemented in `lib/workbench/stage-freshness.ts` [lib/workbench/use-workbench-session.ts:51-62]().
* **Sources**: [lib/workbench/use-workbench-session.ts:51-62]()

### Asset Staging
**Asset Staging** refers to the content-addressed upload and registry pattern where media files are written to blob/byte stores and referenced by hash before final stage attachment.
* **Implementation**: Managed via `@openmaic/storage` and persistence helpers [tests/pbl/v3/runtime.pg.test.ts:13-14]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:13-14]()

### Keepalive Budget
The **Keepalive budget** controls heartbeat timing, unloads, and persistence flushing windows during browser lifecycle unloads or background synchronization rounds.
* **Implementation**: Implemented in `lib/store/stage.ts` save and flush throttles [lib/store/stage.ts:105-173]().
* **Sources**: [lib/store/stage.ts:105-173]()

### DSL_VERSION
**DSL_VERSION** represents the version of the course schema defined in `@openmaic/dsl`, ensuring backward compatibility and migration safety.
* **Implementation**: Defined in `@openmaic/dsl` [package.json:79-79]() version modules.
* **Sources**: [package.json:79-79]()

Sources: [package.json:58-79](), [lib/store/stage.ts:105-173](), [lib/workbench/use-workbench-session.ts:51-62](), [tests/pbl/v3/runtime.pg.test.ts:13-14]()

---

## 3. Configuration & Capabilities

### Slot
A **Slot** is a capability binding in `openmaic.yml` or server configuration that designates which provider services model execution, image generation, TTS, web search, or sandbox execution.
* **Sources**: [README.md:45-55]()

### Token Plan
A **Token Plan** is a preset capability bundling model configurations (such as DeepSeek or OpenAI keys) across multiple feature slots with a single API key or configuration profile.
* **Sources**: [CHANGELOG.md:46-48]()

Sources: [README.md:45-55](), [CHANGELOG.md:46-48]()

---

## System Diagrams

### Natural Language Space to Code Entity Space: Generation Pipeline
This diagram maps high-level user intents to concrete packages and store classes during classroom generation.

```mermaid
graph TD
    UserIntent[""Generate Quantum Physics Course""] --> API["POST /api/generate-classroom"]
    
    subgraph CodeEntities ["Code Entity Space"]
        API --> GenPkg["@openmaic/generation Package"]
        GenPkg --> OutlineGen["OutlineGenerator"]
        GenPkg --> SceneGen["SceneGenerator"]
        SceneGen --> DSLValidator["@openmaic/dsl Schema Validation"]
    end
    
    DSLValidator --> DocStore["PgDocumentStore (@openmaic/storage)"]
    DocStore --> StageStore["useStageStore (lib/store/stage.ts)"]
```
Sources: [package.json:79-84](), [lib/store/stage.ts:1-12]()

### Natural Language Space to Code Entity Space: Agent Runtime & Freshness
This diagram connects user editing actions and server agent events to the stage freshness sync and document store.

```mermaid
graph TD
    AgentAction[""AI Edit Scene Request""] --> AgentRuntime["Agent Session Runtime (/api/agent/*)"]
    
    subgraph CodeEntities ["Code Entity Space"]
        AgentRuntime --> EventStream["FetchEventSource (lib/utils/fetch-event-source.ts)"]
        EventStream --> FreshnessSync["useStageFreshnessSync (lib/workbench/stage-freshness.ts)"]
        FreshnessSync --> StageStore["useStageStore (lib/store/stage.ts)"]
    end
    
    StageStore --> SlideEdit["useSlideEditSession (components/edit/surfaces/slide/slide-edit-session.ts)"]
    SlideEdit --> DocumentStore["PgDocumentStore (@openmaic/storage)"]
```
Sources: [lib/store/stage.ts:1-25](), [lib/workbench/use-workbench-session.ts:51-65](), [components/edit/surfaces/slide/slide-edit-session.ts:1-25]()

Sources: [package.json:79-84](), [lib/store/stage.ts:1-25](), [lib/workbench/use-workbench-session.ts:51-65](), [components/edit/surfaces/slide/slide-edit-session.ts:1-25]()

---

## 4. Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ASR** | Automatic Speech Recognition. Converts user audio input into text. | [package.json:35-40]() |
| **DSL** | Domain Specific Language. Defines course structures and schemas in `@openmaic/dsl`. | [package.json:79-79]() |
| **PBL** | Project-Based Learning. Hands-on coding and milestone-driven learning runtimes. | [tests/pbl/v3/runtime.pg.test.ts:1-20]() |
| **TTS** | Text-to-Speech. Converts agent text responses into audible speech streams. | [package.json:35-40]() |

Sources: [package.json:35-79](), [tests/pbl/v3/runtime.pg.test.ts:1-20]()