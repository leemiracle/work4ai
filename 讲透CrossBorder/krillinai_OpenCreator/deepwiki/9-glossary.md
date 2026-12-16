<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/daemon/test/unit/creator-template-registry.test.ts](apps/daemon/test/unit/creator-template-registry.test.ts)
- [apps/daemon/test/unit/creator-video-translation-workflow.test.ts](apps/daemon/test/unit/creator-video-translation-workflow.test.ts)
- [apps/web/src/features/conversation/CreatorDashboard.test.tsx](apps/web/src/features/conversation/CreatorDashboard.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.test.tsx](apps/web/src/features/dashboard/DashboardPage.test.tsx)
- [docs/zh/README.md](docs/zh/README.md)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for core concepts, architectural subsystems, data structures, and operational terms specific to the OpenCreator (formerly KrillinAI) codebase. Each entry details its role, data structures, key implementation functions/classes, and code paths to assist developers navigating the repository.

Sources: [README.md:1-15](), [docs/zh/README.md:1-15]()

---

## 1. Natural Language to Creator Engine Mapping

The following diagram bridges high-level creator concepts expressed in natural language to their concrete TypeScript type definitions and execution classes within the creator subsystem.

```mermaid
graph TD
  NL_Job[""User Creation Task"" --> Entity_Job[""CreatorJob [packages/protocol/src/creator.js]()""]
  NL_Step[""Workflow Step"" --> Entity_Stage[""CreatorStage / StageRun [apps/daemon/src/creator/stage-runner.js]()""]
  NL_Asset[""Generated File"" --> Entity_Artifact[""CreatorArtifact [packages/protocol/src/creator.js]()""]
  NL_Blueprint[""Creator Blueprint"" --> Entity_Template[""CreatorTemplate [apps/daemon/src/creator/templates/registry.js]()""]
  NL_Catalog[""Preset Definition"" --> Entity_Preset[""CreatorPresetSummary [packages/protocol/src/creator.js]()""]

  subgraph "Natural Language Space"
    NL_Job
    NL_Step
    NL_Asset
    NL_Blueprint
    NL_Catalog
  end

  subgraph "Code Entity Space"
    Entity_Job
    Entity_Stage
    Entity_Artifact
    Entity_Template
    Entity_Preset
  end
```
Sources: [apps/web/src/features/dashboard/DashboardPage.test.tsx:2-10](), [apps/daemon/test/unit/creator-template-registry.test.ts:2-15](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:5-12]()

---

## 2. Natural Language to Runtime & Host Mapping

This diagram maps user-facing operational terms and infrastructure concepts to their corresponding backend services, Fastify modules, Electron bridge bindings, and Go runtime binaries.

```mermaid
graph TD
  NL_Bridge[""Browser/Electron Bridge"" --> Entity_Bridge[""Desktop Bridge [apps/web/src/host]()""]
  NL_Server[""Codex Execution Daemon"" --> Entity_Daemon[""App-Server / Codex Adapter [apps/daemon/src/codex/]()""]
  NL_Media[""Media Processing CLI"" --> Entity_Media[""Krillin Runtime [runtime/krillinai/]()""]
  NL_Mutex[""State Concurrency Lock"" --> Entity_Lock[""Runtime Lock [apps/daemon/src/storage/database.js]()""]

  subgraph "Operational Concepts"
    NL_Bridge
    NL_Server
    NL_Media
    NL_Mutex
  end

  subgraph "Code Implementation Space"
    Entity_Bridge
    Entity_Daemon
    Entity_Media
    Entity_Lock
  end
```
Sources: [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:10-14](), [packages/protocol/src/index.ts:1-15]()

---

## 3. Creator Subsystem Definitions

### Creator Job
A persistent workflow instance representing a user's creative task within a project (e.g., video translation, image generation). It encapsulates the job's state machine, revision counter, associated agent thread, active stages, generated artifacts, and provider requests.
* **Code Reference**: Defined in `CreatorJob` (`[packages/protocol/src/creator.js]()`), managed by `[apps/daemon/src/creator/service.js]()` and instantiated in `[apps/web/src/features/dashboard/DashboardPage.test.tsx:39-61]()`.

### Artifact
A versioned, immutable output or intermediate file produced by a creator stage (e.g., source video, translated subtitles, generated image, dubbed audio). Each artifact records its content hash, storage path, input fingerprint, and parent artifact lineage.
* **Code Reference**: Defined as `CreatorArtifact` (`[packages/protocol/src/creator.js]()`), produced via stage executors in `[apps/daemon/src/creator/stages/]()`.

### Stage
An atomic execution phase within a creator template workflow (e.g., `analyze-source`, `subtitle`, `tts`, `render-horizontal`). Stages run sequentially or conditionally, updating `StageRun` entities and dispatching commands via the execution dispatcher.
* **Code Reference**: `CreatorStage` and `StageRun` implementations in `[apps/daemon/src/creator/stage-runner.js]()` and tested in `[apps/daemon/test/unit/creator-video-translation-workflow.test.ts:23-71]()`.

### Template
A declarative definition of a creator workflow specifying its input JSON schema, execution renderer, ordered stages, outputs, and permitted user actions.
* **Code Reference**: `CreatorTemplate` registry and builder functions in `[apps/daemon/src/creator/templates/registry.js]()` and validated in `[apps/daemon/test/unit/creator-template-registry.test.ts:17-52]()`.

### Preset
A curated, pre-configured parameter set and prompt template associated with a creator module. Presets provide one-click starting points for users (e.g., "Bilibili Bilingual Translation", "Ecommerce Product Image Enhancement").
* **Code Reference**: Summaries defined as `CreatorPresetSummary` (`[packages/protocol/src/creator.js]()`), rendered and tested in `[apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102]()`.

### Result Snapshot
A structured data snapshot capturing the exact state, version selections, and asset references of a completed creator job revision, enabling users to switch between or revert to historical output versions.
* **Code Reference**: `readCreatorResultSnapshots` utility (`[packages/protocol/src/index.ts:4]()`).

Sources: [apps/web/src/features/dashboard/DashboardPage.test.tsx:35-61](), [apps/daemon/test/unit/creator-template-registry.test.ts:17-114](), [packages/protocol/src/index.ts:1-15]()

---

## 4. Execution & Runtime Definitions

### Collaboration Core
The dual-mode state synchronization layer that bridges the visual React workspace and the background conversational Agent loop, ensuring that actions taken in either interface instantly update shared job metadata, steps, and progress through SSE and SQLite persistence.
* **Code Reference**: Managed across `[apps/daemon/src/` subsystems and `[apps/web/src/features/conversation/]()`.

### Codex Home
The local directory environment (`.codex` or `CODEX_HOME`) containing Codex CLI configuration, installed skills, authentication state, and model catalogs used by the local execution daemon.
* **Code Reference**: Referenced throughout daemon initialization and process adapters in `[apps/daemon/src/codex/]()`.

### App-Server
The underlying Codex CLI / app-server subprocess adapter that executes agent turns, reasonings, and tool calls, allowing OpenCreator to avoid maintaining a secondary execution loop.
* **Code Reference**: Integrated via adapters in `[apps/daemon/src/codex/]()`.

### Runtime Lock
A concurrency synchronization mechanism applied to the local SQLite database and daemon bootstrap sequence to prevent race conditions during concurrent HTTP requests, background runs, and automatic component updates.
* **Code Reference**: SQLite connection management in `[apps/daemon/src/storage/database.js]()` and workflow recovery in `[apps/daemon/test/unit/creator-video-translation-workflow.test.ts:73-96]()`.

### Krillin Runtime
The dedicated Go media service binary (`runtime/krillinai`) powering high-performance local media operations such as audio transcription via Whisper, subtitle extraction, SRT timeline manipulation, text-to-speech (TTS), and video composition/rendering.
* **Code Reference**: Source package structure located at `[runtime/krillinai/]()`.

### Capability Matrix
A dynamic catalog evaluating the operational capabilities, context lengths, multimodal inputs, and streaming responses supported by configured AI providers and local models.
* **Code Reference**: Defined in `[packages/protocol/src/creator-provider-catalog.js]()`.

Sources: [README.md:34-64](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:13-14](), [packages/protocol/src/index.ts:1-15]()

---

## 5. Host, Infrastructure & Packaging Definitions

### Desktop Bridge
The abstraction layer separating browser-only code from Electron-specific host capabilities (such as native file dialogs, window lifecycle management, system tray events, and IPC communication).
* **Code Reference**: Host integration modules located in `[apps/web/src/host/]()`.

### Bootstrap State
The initialization status of the application daemon, background runtimes, bundled binaries (like `yt-dlp` and `ffmpeg`), and default project seeding upon startup.
* **Code Reference**: Main process window and lifecycle management in `[apps/desktop/src/main.ts]()` (conceptual).

### Build Input Digest
A content hash computed from repository source changes and configuration inputs used by CI/CD pipelines to determine cache validity and trigger selective incremental builds.
* **Code Reference**: Build workflows defined in `.github/workflows/ci.yml`.

### Release Candidate
A packaged build artifact (signed macOS binaries, Windows installers, or Linux packages) generated by matrix release workflows following smoke testing and E2E verification.
* **Code Reference**: Release workflows defined in `.github/workflows/desktop-release.yml`.

Sources: [README.md:41-49](), [docs/zh/README.md:41-49]()

---

## 6. Agent, Skills & Integration Definitions

### Skill
A reusable, markdown-documented execution guide and tool workflow (`SKILL.md`) that teaches the Codex agent how to operate internal CLI commands, execute multi-stage pipelines, generate subtitles, synthesize speech, or build video layouts.
* **Code Reference**: Skill definitions located in `[skills/]()` (e.g., `[skills/krillinai-cli/SKILL.md]()`, `[skills/krillinai-subtitle/SKILL.md]()`).

### MCP (Model Context Protocol)
The open protocol supported natively through Codex configuration that enables external tools, data sources, and context servers to be attached to agent conversations.
* **Code Reference**: Configured via Codex-native settings managed by `[apps/daemon/src/codex/]()`.

Sources: [README.md:45-60](), [docs/zh/README.md:113-132]()