<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 1 Nomi Overview · fetched 2026-11-12 -->

# Nomi Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README.zh-CN.md
- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/release-notes/v0.22.1.md
- docs/release-notes/v0.23.0.md
- docs/release-notes/v0.23.1.md
- docs/superpowers/plans/2026-08-27-marketing-github-hero.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-27-marketing-github-hero-design.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
- electron/capabilityCore/__fixtures__/published-receipts/v0.23.1.json
- electron/events/agentChatTrace.experience.test.ts
- electron/events/agentChatTrace.test.ts
- electron/events/agentChatTrace.ts
- electron/events/eventLogRepository.test.ts
- electron/events/eventLogRepository.ts
- electron/events/eventsIpc.ts
- electron/events/redact.ts
- electron/events/types.ts
- electron/experience/experienceExtractor.test.ts
- electron/experience/experienceExtractor.ts
- electron/experience/experienceRepository.test.ts
- electron/main.ts
- electron/preload.ts
- electron/runtime.ts
- electron/shared/releaseNotesDigest.test.ts
- electron/shared/releaseNotesDigest.ts
- marketing/en/index.html
- marketing/en/quickstart.html
- marketing/index.html
- marketing/quickstart.html
- package.json
- pnpm-lock.yaml
- scripts/check-file-sizes.mjs
- scripts/check-i18n-key-refs.ts
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- scripts/marketing/client.mjs
- scripts/marketing/content.mjs
- scripts/marketing/styles.mjs
- scripts/marketing/template.mjs
- src/desktop/bridge.ts
- src/i18n/locales/actionCopy.test.ts
- src/i18n/locales/onboardingProviders.ts
- src/i18n/resources.ts
- src/ui/onboarding/AiAssistedOnboardingCard.tsx
- src/ui/onboarding/AiAssistedOnboardingSection.tsx
- src/ui/onboarding/AssistedIntegrationProgress.tsx
- src/ui/onboarding/KnownVendorKeyConnectPage.tsx
- src/ui/onboarding/ModelSettingsHome.tsx
- src/ui/onboarding/OnboardingDrawer.tsx
- src/ui/onboarding/OnboardingWizard.tsx
- src/ui/onboarding/approvedModelAccessArchitecture.test.ts
- src/ui/onboarding/assistedOnboardingOwnership.test.ts
- src/ui/onboarding/onboardingDrawerConnections.test.ts
- src/ui/onboarding/onboardingDrawerConnections.ts
- src/ui/onboarding/useVendorHealth.ts
- src/workbench/NomiStudioApp.tsx
- src/workbench/WorkbenchShell.tsx
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/library/ProjectLibraryPage.tsx
- tests/ux/cold-start.e2e.mjs
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/marketing-home.static.mjs
- tests/ux/marketing-home.visual.mjs
- tests/ux/ui-rules-census.shots.mjs

</details>



Nomi is an **open-source, local-first AI director's workbench** designed to streamline the creative process from concept to finalized AI-generated video. It distinguishes itself by combining script-based input, node-oriented generation canvases, 3D scene posing, and timeline editing into a unified desktop experience. Users retain full control over AI model connections, paying providers directly at their actual prices without subscriptions or markups.

Built on an Electron + React architecture, Nomi emphasizes privacy and local data persistence — projects, prompts, and API keys remain on the user’s machine without cloud dependency or telemetry [package.json:5-5]().

---

## System Architecture Pillars

Nomi is architected as three primary layers that collectively convert human intent into polished video exports:

1. **Workbench UI Shell:**  
   A React single-page application managing the key user-facing workspaces:  
   - *Creation Workspace* (writing scripts, storyboarding)  
   - *Generation Canvas* (node-based asset composition)  
   - *Preview & Timeline* (final assembly and export)  
   State and navigation are managed via the `workbenchStore` [src/workbench/workbenchStore.ts:14-14]() and React components such as `WorkbenchEditor` and `GenerationCanvas` [src/workbench/NomiStudioApp.tsx:39-46]().

2. **Local Runtime (Electron Main Process):**  
   Coordinates project persistence, local file and asset management via the `nomi-local://` protocol, handles IPC, and runs AI tasks on behalf of the UI. This layer communicates with AI vendors and executes task pipelines for text, image, video, and audio generation [electron/main.ts:1-104](), [electron/runtime.ts:40-143]().

3. **Capability Core:**  
   A headless execution engine exposes Nomi’s capabilities as JSON-RPC services over the Model Context Protocol (MCP), enabling external intelligent AI agents (e.g., Claude Code or Cursor) to drive generation workflows programmatically. This supports advanced automation and integration scenarios [electron/main.ts:78-83]().

---

## From Intent to Entity: Conceptual Flow

The following Mermaid diagram maps the flow from user input through UI layers and data models, down to storage and AI generation nodes:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent (Script / Prompt)"]
    end

    subgraph "Workbench UI Space (Renderer)"
        WorkbenchEditor["WorkbenchEditor (Tiptap)"]
        GenerationCanvas["GenerationCanvas (Node-based UI)"]
        TimelinePanel["TimelinePanel (Editing/Sequencing)"]
    end

    subgraph "Code Entity Space (Data Models)"
        LocalProject["LocalProjectSummary (Project Metadata)"]
        CanvasNode["BaseGenerationNode (Canvas State)"]
        TimelineClip["TimelineClip (Timeline Clips)"]
    end

    subgraph "Storage Space (Local Disk)"
        ProjectFile["project.json (Persistent Project File)"]
        LocalAsset["nomi-local:// Asset Files (Filesystem)"]
    end

    UserIntent --> WorkbenchEditor
    WorkbenchEditor --> LocalProject
    LocalProject --> GenerationCanvas
    GenerationCanvas --> CanvasNode
    CanvasNode --> LocalAsset
    LocalAsset --> TimelineClip
    TimelineClip --> TimelinePanel
    LocalProject --> ProjectFile
```

This shows how a user's textual intent enters the Workbench Editor, drives project-level state, populates generation canvas nodes representing shots or media, storing associated assets locally, and finally sequences them in timeline clips for export [src/workbench/NomiStudioApp.tsx:39-46](), [electron/runtime.ts:125-154](), [src/desktop/bridge.ts:28-36]().

---

## Key Workflows

Typical usage progresses through these high-level phases:

- **Creation:** The user writes a script or story in the Creation workspace’s rich text editor (`WorkbenchEditor`). AI-assisted skills such as the `storyboard-planner` analyze and decompose script text into visual shots and characters, generating nodes on the canvas for each shot [README.md:71-71]().

- **Generation:** The node-based `GenerationCanvas` arranges individual generation nodes (`BaseGenerationNode`) representing AI tasks such as keyframe or video generation. Users can lock references (e.g., character faces) for consistency across shots [README.md:76-76]().

- **3D Directing:** The interactive 3D Director workspace (`Scene3D`) enables the user to pose characters and cameras spatially. Camera trajectories and character placements become reference inputs (`video_ref`/`image_ref`) for AI models downstream [README.md:72-72]().

- **Timeline & Export:** Generated assets are dragged onto timeline tracks (`TimelineTrack`) for sequencing, captioning, and final polish. Nomi uses `ffmpeg` pipelines internally (via `exportTimelineToMp4`) to produce final MP4 video exports [electron/runtime.ts:67-76]().

For a detailed step-by-step introduction to installation and basic project setup, see **[Getting Started](#1.1)**.

---

## Major Subsystems and Their Relations

The mapping below connects major logical components with their representative implementation files:

```mermaid
graph LR
    subgraph "Renderer Process (UI)"
        Bridge["DesktopBridge (src/desktop/bridge.ts)"]
        Canvas["GenerationCanvas (generationCanvas/components/GenerationCanvas.tsx)"]
        Store["workbenchStore (workbench/workbenchStore.ts)"]
        Editor["WorkbenchEditor (workbench/creation/CreationWorkspace)"]
    end

    subgraph "Main Process (Runtime)"
        Runtime["Runtime Engine (electron/runtime.ts)"]
        Catalog["Model Catalog Store (electron/catalog/catalogStore.ts)"]
        Exporter["Export Manager (electron/export/exportJobManager.ts)"]
        Agent["Agent System (electron/agentLane/laneRuntime.ts)"]
        ProjectRepo["Project Repository (electron/projects/repository.ts)"]
        AssetMgr["Asset Management (electron/assets/projectAssetStore.ts)"]
    end

    subgraph "External"
        Vendors["AI Vendors (APIMart, Kie.ai, ComfyUI)"]
        MCPClients["MCP Clients (Claude Code, Cursor)"]
    end

    Bridge <== "IPC Channel" ==> Runtime
    Runtime --> Catalog
    Runtime --> Exporter
    Runtime --> Agent
    Runtime --> ProjectRepo
    Runtime --> AssetMgr
    Agent --> Vendors
    MCPClients -- "JSON-RPC MCP Protocol" --> Runtime
```

This illustrates how the UI communicates via IPC (`DesktopBridge`) with the main runtime engine, which coordinates projects, assets, AI model catalogs, task execution, and agent orchestration. External vendors provide inference services, and the runtime exposes MCP for advanced automation [electron/main.ts:1-104](), [electron/runtime.ts:20-70](), [src/desktop/bridge.ts:1-172]().

---

## Summary of Key Subsystems

| Subsystem                 | Responsibility                                    | Key Code Locations / Entities                                     |
|--------------------------|-------------------------------------------------|------------------------------------------------------------------|
| **Project Repository**     | Local project folder discovery, read/write      | `electron/projects/repository.ts` - `createProject`, `saveProject` [electron/runtime.ts:32-37]() |
| **Model Catalog**          | Stores vendors, models, mappings, and archetypes | `electron/catalog/catalogStore.ts` - `catalogStore`, `MODEL_ARCHETYPES` [electron/runtime.ts:80-106]() |
| **Agent System**           | AI agent orchestration and tool invocation       | `electron/agentLane/laneRuntime.ts`, `runAgentChatV2`            |
| **Task Runner**            | Executes text, image, audio, video generation    | `electron/runtime.ts` - `executeTextTask`, `runAudioTask` [electron/runtime.ts:20-21]() |
| **Asset System**           | Manages local assets, nomi-local protocol, uploads | `electron/assets/projectAssetStore.ts`, `localizeAssetsForVendor` [electron/runtime.ts:3-6]() |
| **Export Pipeline**        | Timeline-based MP4 export via ffmpeg             | `electron/export/exportJobManager.ts`, `exportTimelineToMp4`    |
| **Workbench UI Shell**     | React-based UI workspaces and state management   | `src/workbench/WorkbenchShell.tsx`, `workbenchStore.ts`          |
| **IPC Bridge**             | Type-safe IPC channel between renderer and main | `src/desktop/bridge.ts`, `electron/preload.ts`                   |

---

## Navigating Further

This Overview sets the stage for exploring Nomi deeply. The documentation is split into focused child pages:

- **[Getting Started](#1.1):** Installation options, first-run model connection, and the core creation–generation–export workflow. Covers onboarding and provider integrations.

- **[Core Concepts & Terminology](#1.2):** Detailed definitions of Nodes, Edges, Canvases, Skills, Archetypes, Vendors, Spend Grants, and the Director’s Workbench metaphor.

- **[Marketing Site & Release Pipeline](#1.3):** Static marketing site generation, release notes digestion, and the GitHub CI workflow for releases.

- (And many additional pages detailing architecture, agent runtime, generation canvas, skill system, asset management, timeline editing, testing and evaluation, etc.)

---

By understanding these pillars and subsystems, you can navigate the Nomi codebase and architecture effectively, moving from high-level workflows into fine-grained code details.

---
Sources:  
[package.json:5-5](), [README.md:10-70](), [src/workbench/NomiStudioApp.tsx:30-50](), [electron/runtime.ts:1-143](), [electron/main.ts:1-104](), [src/desktop/bridge.ts:1-172]()

---

