# Page: Nomi Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/win-gate.yml
- .github/workflows/win-invalid-state-probe.yml
- CHANGELOG.md
- README.md
- README.zh-CN.md
- docs/plan/2026-08-24-electron-31-to-43-upgrade.md
- docs/plan/2026-08-24-local-protocol-stream-ownership.md
- docs/release-notes/v0.22.1.md
- docs/release-notes/v0.23.0.md
- docs/release-notes/v0.23.1.md
- docs/superpowers/plans/2026-08-27-electron-install-identity.md
- docs/superpowers/plans/2026-08-27-marketing-github-hero.md
- docs/superpowers/specs/2026-08-27-electron-install-identity-design.md
- docs/superpowers/specs/2026-08-27-marketing-github-hero-design.md
- electron/capabilityCore/__fixtures__/published-receipts/v0.23.1.json
- electron/shared/releaseNotesDigest.test.ts
- electron/shared/releaseNotesDigest.ts
- marketing/en/index.html
- marketing/en/quickstart.html
- marketing/index.html
- marketing/quickstart.html
- package.json
- pnpm-lock.yaml
- scripts/check-electron-install.mjs
- scripts/dev-electron.mjs
- scripts/electron-install-identity.mjs
- scripts/electron-install-identity.node-test.mjs
- scripts/ensure-electron-signature.mjs
- scripts/install-electron-runtime.mjs
- scripts/local-protocol-abort-stress.mjs
- scripts/marketing/client.mjs
- scripts/marketing/content.mjs
- scripts/marketing/styles.mjs
- scripts/marketing/template.mjs
- scripts/notification-signing-spike.mjs
- scripts/start-electron.mjs
- tests/ux/marketing-home.static.mjs
- tests/ux/marketing-home.visual.mjs

</details>



This page provides a comprehensive technical overview for setting up and starting to use Nomi, covering installation (desktop releases and development build), onboarding and initial configuration, model connection, and the basic project creation to video export workflow. It consolidates information from the quickstart guide, provider integration documentation, and onboarding-related code.

---

## 1. Installation

Nomi is a local-first, Electron-based AI video workstation available for macOS and Windows. It stores projects and all user data locally without requiring remote accounts or databases. The project is fully open-source (AGPL-3.0-only) and requires Node.js 22.19.0+ for development.

### 1.1 Desktop Releases

Pre-built binaries are published on GitHub Releases for the following platforms:

| Platform   | Architecture                  | Installer                         |
|------------|------------------------------|----------------------------------|
| macOS      | Apple Silicon (`arm64`)       | `Nomi-mac-arm64.dmg`             |
| macOS      | Intel / x86_64                | `Nomi-mac-intel.dmg`             |
| Windows    | Windows 10 / 11 x64           | `Nomi-windows-setup.exe`         |

- **macOS:** These builds are currently **not Apple Developer-ID signed or notarized**. On first launch, macOS may block the app. To run it, users may need to:
  - Right-click the app in Finder and choose Open, then confirm.
  - If blocked as “damaged,” run the command:

    ```bash
    xattr -dr com.apple.quarantine "/Applications/Nomi.app"
    ```

  Note: Do not disable Gatekeeper globally. Updates require manually replacing the DMG.

- **Windows:** Installer lacks Authenticode signature. Users should click **More info → Run anyway** on SmartScreen prompts.

### 1.2 Building from Source (Development)

To build and run Nomi locally:

```bash
git clone https://github.com/aqm857886159/Nomi.git
cd Nomi
corepack enable
pnpm install
pnpm dev
```

- Requires Node.js >=22.19.0 and pnpm 10.8.1+
- Runs Electron with React + Vite environment for rapid development

**Sources:** [README.md:84-127](), [package.json:9-43](), [docs/quickstart.md:13-40]()

---

## 2. Onboarding Journey

The onboarding and first-run experience are designed to guide new users seamlessly from installation to producing their first generated video.

### 2.1 First-Run Experience

- **SplashIntro**: An animated 13-second intro sequence implemented in `src/workbench/onboarding/SplashIntro.tsx` uses `framer-motion` to illustrate Nomi's core workflow: Creation → Canvas → Timeline → Export, accompanied by synthetic audio explanations.
- **Project Library Page**: Upon finishing the splash, users land on `ProjectLibraryPage`. It detects if no projects exist and displays "Action Cards" such as "New Blank Project" to encourage starting fresh or opening existing projects.
- **Journey Tour**: An interactive 60-second demo uses `OnboardingSpotlight` to highlight critical UI elements and explain workflow concepts visually.

### 2.2 Onboarding Checklist

Persistent in the `NomiAppBar`, the checklist reflects progress through onboarding milestones:

| Step       | Description                 | Detection Mechanism                                        |
|------------|-----------------------------|-----------------------------------------------------------|
| **Model**  | Connect at least one model   | `hasTextModel` boolean in onboarding state [OnboardingChecklist.tsx:54]() |
| **Storyboard** | Create at least one node    | `nodes.length > 0` in canvas state [OnboardingChecklist.tsx:55]()          |
| **Generated** | Generate successfully        | Detect any node with `status === 'success'` [OnboardingChecklist.tsx:56]() |
| **Exported**  | Export MP4 video             | `markChecklistStep('exported')` called in `TimelinePreview` [OnboardingChecklist.tsx:57-58]()  |

This real-time checklist helps users track their progress from connecting AI models to producing and exporting video content.

**Sources:** [src/workbench/onboarding/SplashIntro.tsx:5-33,44-76](), [src/workbench/onboarding/OnboardingChecklist.tsx:37-58](), [tests/ux/cold-start.e2e.mjs:40-78]()

---

## 3. Model Configuration

Nomi requires connecting to at least one AI text model provider to power its agent features (e.g., splitting scripts into shots).

### 3.1 Provider Integration

Nomi supports configuring AI model providers with local storage of API keys and credentials:

- **Model Access UI:** Found under *Settings → Models*, users can add providers like APIMart, Kie.ai, others OpenAI-compatible APIs, Anthropic (Claude), DeepSeek, and local models (ComfyUI).
- **Security:** All credentials are stored locally in the `userData/catalog.json` file and never uploaded or sent outside of user control.
- **Onboarding Assistance:** Users can opt for "Let AI connect for me," enabling built-in Agents (Claude Code, Codex) to discover endpoints and verify connectivity without exposing user keys.

### 3.2 Model Catalog Onboarding Data Flow

The model onboarding UI interacts with the model catalog management system over an IPC bridge into the main Electron process.

```mermaid
flowchart TD
  subgraph Renderer_Process
    UI["OnboardingFloatingPanel"]
    Drawer["OnboardingDrawer"]
    UI -->|opens| Drawer
    Drawer -->|calls IPC| Bridge["window.nomiDesktop.modelCatalog"]
  end

  subgraph Main_Process
    CatalogStore["CatalogStore"]
    JSONFile["userData/catalog.json"]
    CatalogStore <-->"reads/writes" JSONFile
    Bridge --> CatalogStore
  end

  UI -->|onClose| Close["onClose()"]
  Drawer -->|validate| TestConnection["Test Connection"]
  TestConnection -->|HTTP Request| LLM["AI Provider API"]
```

This workflow enables users to create, test, and save their model connections securely and efficiently.

**Sources:** [docs/provider-integration.md:9-16,78-80](), [src/ui/onboarding/OnboardingFloatingPanel.tsx:23-62](), [tests/ux/cold-start.e2e.mjs:53-61]()

---

## 4. Basic Creation-to-Export Workflow

The typical workflow for users after setup involves moving from script creation through generation, timeline assembly, and video export.

### 4.1 Script Creation and Shot Planning

- Users author scripts or natural language descriptions in the Creation workspace.
- Using Agent tools or the "Split Shots" button triggers the `storyboard-planner` Skill, which:
  - Parses the script.
  - Divides the story into shots.
  - Materializes corresponding nodes (keyframes, video nodes) on the **Generation Canvas**.
- Video nodes rely on connections to image nodes for references like the first frame.

### 4.2 Timeline Assembly and Export

- Generated assets can be dragged from the canvas onto timeline tracks.
- The timeline state (`TimelineState`) manages the arrangement of clips.
- `TimelinePreview` component synchronizes video playback with timeline playhead for previewing edits.
- Exporting invokes the `exportTimelineToMp4` function, which orchestrates a bundled `ffmpeg` binary to produce an H.264-encoded MP4 file stored under the project’s `exports/` directory.

### 4.3 Entity Mapping Across Workflow Stages

This diagram bridges the user’s natural language input to the code entities responsible for executing the workflow:

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    Script["'Split this into 3 shots'"]
    Prompt["'A futuristic city'"]
  end

  subgraph "Code_Entity_Space"
    Skill["storyboard-planner Skill"]
    Node["GenerationNode (Image/Video)"]
    Store["generationCanvasStore (Zustand)"]
    Timeline["TimelineState"]
    FFMPEG["ffmpegRunner"]
  end

  Script -- "triggers" --> Skill
  Skill -- "creates" --> Node
  Node -- "updates" --> Store
  Store -- "drag-drop" --> Timeline
  Timeline -- "render/export" --> FFMPEG
```

This flow represents the high-level data and control flow from user intent to video export orchestrated within Nomi’s core systems.

**Sources:** [docs/user-guide.md:3-7,33-108](), [src/workbench/preview/TimelinePreview.tsx:19-118](), [src/workbench/onboarding/OnboardingChecklist.tsx:37-42]()

---

# Summary

Nomi's onboarding and workflow system revolve around:

- Simple installation via prebuilt releases or source builds.
- An onboarding journey enriched with animated introductions, checklist progress, and guided tours.
- Secure model connection via a catalog system ensuring local credential storage.
- A workflow that translates user scripts into a structured storyboard and timeline, culminating in video export through ffmpeg.

This technical overview connects the user's conceptual flow to key code entities and implementation strategies, enabling deep understanding and further development.

---

# References

- Installation and Quickstart details: [README.md:84-127](), [package.json:9-43]()
- Onboarding components: [src/workbench/onboarding/SplashIntro.tsx:5-76](), [src/workbench/onboarding/OnboardingChecklist.tsx:37-58](), [tests/ux/cold-start.e2e.mjs:40-78]()
- Provider integration and model onboarding: [docs/provider-integration.md:9-16,78-80](), [src/ui/onboarding/OnboardingFloatingPanel.tsx:23-62](), [tests/ux/cold-start.e2e.mjs:53-61]()
- Basic generation to export workflow: [docs/user-guide.md:3-108](), [src/workbench/preview/TimelinePreview.tsx:19-118](), [src/workbench/onboarding/OnboardingChecklist.tsx:37-42]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/design/2026-10-08-approved-designs.md
- docs/evidence/2026-10-10-empty-node-ratios/en-dark.png
- docs/evidence/2026-10-10-empty-node-ratios/zh-light.png
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/fixes/2026-10-10-empty-node-ratios.root-cause.json
- docs/plan/2026-09-08-menu-primitive-inventory.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/plan/2026-10-10-empty-node-ratios.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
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
- scripts/check-vocabularies-baseline.node-test.mjs
- scripts/vocabularies-baseline.json
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosLabKit.tsx
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosStates.tsx
- src/devlab/designLab/emptyNodeRatios/labRatios.test.ts
- src/devlab/designLab/emptyNodeRatios/labRatios.ts
- src/devlab/designLab/emptyNodeRatios/states/01-overview.tsx
- src/devlab/designLab/primitivesMenu/primitivesMenuStates.tsx
- src/devlab/designLab/primitivesMenu/states/01-menu.tsx
- src/i18n/locales/actionCopy.test.ts
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx
- src/workbench/generationCanvas/nodes/PanoramaUploadFallback.tsx
- src/workbench/generationCanvas/nodes/render/AudioStripNode.tsx
- src/workbench/generationCanvas/nodes/render/CardCommon.test.ts
- src/workbench/generationCanvas/nodes/render/CardCommon.tsx
- src/workbench/generationCanvas/nodes/render/CharacterCardNode.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.test.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx
- src/workbench/generationCanvas/nodes/render/PropCardNode.tsx
- src/workbench/generationCanvas/nodes/render/SceneCardNode.tsx
- src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.test.ts
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardCardBody.tsx
- src/workbench/preview/previewExportRequest.ts
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/full-walk/escapeLedger/USER-20261010-empty-node-ratio.json
- tests/ux/ui-rules-census.shots.mjs

</details>



This page defines the fundamental domain vocabulary and mental models used throughout the Nomi codebase. Nomi is designed as a **Director's Workbench**, moving beyond simple text-to-video generation into a structured, multi-stage creative pipeline.

---

## The Director's Workbench Metaphor

Nomi is architected as a digital **Director’s Workbench**, inspired by the physical film production studio workflow. This metaphor informs the UI layout, data flow, and interactions, emphasizing distinct spaces aligned with production phases rather than a single chat interface.

| Concept               | Code Entity                 | Description                                                                                     |
|-----------------------|-----------------------------|-------------------------------------------------------------------------------------------------|
| **Workbench Shell**    | `WorkbenchShell`            | The primary React UI container hosting the main workspaces.                                    |
| **Creation Workspace** | `WorkspaceMode.Creation`    | The "Script Room" where stories/scripts are authored and decomposed into shots.                |
| **Generation Canvas**  | `WorkspaceMode.Generation`  | The "Stage" where visual content nodes are composed, linked, and generated.                    |
| **Timeline Workspace** | `WorkspaceMode.Preview`     | The "Editing Suite" where clips are arranged, previewed, and exported.                         |

These workspaces segregate creation, generation, and editing into separate but connected mental and visual zones, reflecting film production roles.

**Sources:** [src/workbench/workbenchStore.ts:14-16](), [src/workbench/NomiStudioApp.tsx:14-15]()

---

## Core Domain Vocabulary

### Node & Edge (Canvas Graph)

- **Node**: Central unit of content or computation on the **Generation Canvas**. Represented by the TypeScript type `GenerationCanvasNode` [src/workbench/generationCanvas/model/generationCanvasTypes.ts:28](). Nodes correspond to AI generation units or artifacts, such as images, videos, text blocks, 3D director scenes, or whiteboards.
  - Node kinds include `image`, `video`, `text`, `scene3d`, `whiteboard`, and specialized nodes like `agent-artifact` [src/workbench/generationCanvas/nodes/resolveRenderKind.ts:11]().

- **Edge**: Directed relationship between nodes, capturing dependency or reference flow. For example, an edge from an `image` node to a `video` node indicates the video node uses the image node as a source frame (Image-to-Video generation).

This graph structure forms the backbone of content flow on the Generation Canvas, supporting downstream tasks like rendering and generation execution.

---

### Canvas

- The **Canvas** is the node-link visual workspace where users create, arrange, and connect **Nodes**. It is implemented primarily in `GenerationCanvas.tsx` and managed with Zustand stores like `generationCanvasStore` [src/workbench/generationCanvas/GenerationCanvas.tsx]().

- The canvas supports operations like add/remove nodes, drag-and-drop, zoom/pan viewport gestures, and editing node properties.

---

### Timeline

- The **Timeline** is a linear, temporal editing space where **TimelineClips** reference content nodes for sequencing and export.

- Clips are created by dragging nodes from the Canvas onto the Timeline, which creates an instance of `TimelineClip` linking to the source node [src/workbench/timeline/timelineTypes.ts]().

- Timeline supports multiple tracks, clip trimming, transitions, and export to MP4 video.

---

### Skill

- A **Skill** is a modular, declarative package representing an AI capability or model command set, which can be bound to AI agents as tools.

- Skills are defined in `skills/` folder, described with `skill.json` manifests conforming to a schema and loaded via IPC (`skillIpc`) in the main and renderer processes.

- They encapsulate tool metadata, parameters, and how agents invoke them [electron/main.ts:37]().

---

### Archetype

- An **Archetype** represents an abstracted AI generation capability template that defines input/output slots, parameter schemas, and the logical function of a model ("text-to-video", "image-to-video", etc.)

- Archetypes allow Nomi to unify heterogeneous AI vendors under a common conceptual model by defining each vendor’s offerings relative to archetypes.

- Variant tiers (e.g., "standard", "pro", "turbo") specialize archetypes for performance or quality levels.

- Archetypes are defined in the code and mapped to vendors’ HTTP request formats [electron/runtime.ts:49]().

---

### Vendor

- A **Vendor** is an external AI provider like Kie, Apimart, Volcengine, Runway, or ComfyUI.

- Vendors are configured with profiles bearing API keys and endpoint mappings.

- Vendor implementations reside under `electron/catalog/vendors/` and handle outbound calls, request shaping, and response handling [electron/runtime.ts:48]().

---

### Profile

- A **Profile** configures a vendor integration with authentication keys, preferences, and default archetype mappings.

- Profiles allow users to manage multiple credentials or endpoints per vendor.

- Stored securely and referenced in generation requests.

---

### Spend Grant

- **Spend Grant** is a security and cost-control token minted prior to triggering paid AI requests.

- It ensures explicit user approval before consuming generation credits.

- Implemented with minting and checking in the main process and renderer IPC layers [electron/main.ts:36](), [src/desktop/bridge.ts:165]().

---

### nomi-local:// Protocol

- Custom Electron protocol used to serve local project assets securely to the renderer.

- Provides a controlled URL space for loading project media while complying with web security policies.

- Implemented in Electron main process handlers with caching and path resolution [electron/main.ts:104-115]().

---

## Mapping: Natural Language to Code Space

This section bridges user-level terms to code entities with diagrams, clarifying how concepts map onto code artifacts.

---

### Diagram: Node Execution Flow

Shows how a user intent to generate visual content triggers internal flows from UI to vendor API calls.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Generate a video of a cat'"]
    end

    subgraph "Code Entity Space"
        Node["GenerationCanvasNode (kind: video)"]
        Executor["generationNodeExecutor"]
        RunCtrl["generationRunController"]
        Grant["SpendGrant (mintSpendGrant)"]
        Runtime["runTask (electron/runtime.ts)"]
        Vendor["Vendor (HttpOperation)"]
    end

    UserIntent -->|Triggers| RunCtrl
    RunCtrl -->|Checks| Node
    RunCtrl -->|Requests| Grant
    Grant -->|Authorized| Executor
    Executor -->|IPC: nomi:tasks:run| Runtime
    Runtime -->|Maps to| Vendor
    Vendor -->|API Call| ExternalAI["External AI Provider"]
```

**Sources:**  
[src/workbench/generationCanvas/runner/generationRunController.ts:38-60](),  
[electron/runtime.ts:20-60](),  
[src/desktop/bridge.ts:160-170](),  
[electron/main.ts:30-50]()

---

### Diagram: Asset Lifecycle

Shows how importing a local file involves the renderer, main process, disk, and the nomi-local:// serving protocol.

```mermaid
graph TD
    subgraph "User Action"
        DragDrop["Drag MP4 to Canvas"]
    end

    subgraph "Frontend (Renderer)"
        Bridge["nomiDesktop.assets.importFile"]
        LocalStore["localProjectStore"]
    end

    subgraph "Backend (Main Process)"
        MainIPC["nomi:assets:import-file"]
        AssetService["localAssetFile.ts"]
        Disk["Project Folder /assets/imported/"]
        Protocol["nomi-local:// Protocol Handler"]
    end

    DragDrop --> Bridge
    Bridge -->|IPC| MainIPC
    MainIPC --> AssetService
    AssetService -->|Writes| Disk
    Disk -->|Served via| Protocol
    Protocol -->|Display in| Bridge
```

**Sources:**  
[src/desktop/bridge.ts:120-130](),  
[electron/preload.ts:30-40](),  
[electron/assets/localAssetFile.ts:5-20](),  
[electron/main.ts:100-115]()

---

## Terminology Summary Table

| Term                 | Implementation File                                           | Role / Description                                                                                |
|----------------------|---------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| **Node**             | `src/workbench/generationCanvas/model/generationCanvasTypes.ts` | The atomic content/computation unit on the Generation Canvas                                    |
| **Edge**             | `src/workbench/generationCanvas/model/generationCanvasTypes.ts` | Directed connection representing data flow/dependencies between Nodes                           |
| **Canvas**           | `src/workbench/generationCanvas/GenerationCanvas.tsx`          | Visual node editor and interaction surface                                                     |
| **Timeline**         | `src/workbench/timeline/timelineTypes.ts`                      | Linear temporal sequence of Clips referencing Nodes                                            |
| **Skill**            | `electron/main.ts` / `skills/skill.json`                       | Modular AI capability package loaded as tools for Agents                                       |
| **Archetype**        | `electron/runtime.ts`                                          | Abstract AI model template defining slots and capabilities                                     |
| **Vendor**           | `electron/catalog/vendors/`                                    | External AI service providers offering model endpoints                                         |
| **Profile**          | User configuration of Vendor keys and preferences              | Enables multi-vendor, multi-key management                                                     |
| **Spend Grant**      | `electron/main.ts` / `src/desktop/bridge.ts`                   | Authorization token guarding paid usage                                                        |
| **nomi-local://**    | `electron/main.ts`                                             | Custom Electron protocol serving project local assets securely                                 |
| **GenerationCanvasNode** | `src/workbench/generationCanvas/model/generationCanvasTypes.ts` | Strongly typed data structure defining nodes                                                   |
| **GenerationRunController** | `src/workbench/generationCanvas/runner/generationRunController.ts` | Orchestrates node generation runs and spend confirmations                                     |

---

# Summary

Understanding Nomi’s core vocabulary is essential for navigating and contributing to the codebase. The conceptual models—Node, Edge, Canvas, Skill, Vendor, etc.—are tightly coupled to their implementation in TypeScript types, React components, backend services, and IPC protocols. By using the Director's Workbench metaphor, Nomi structures complex workflows into meaningful, discrete phases that resonate both conceptually and technically.

---

**Sources:**  
[src/workbench/generationCanvas/model/generationCanvasTypes.ts:1-40](),  
[src/workbench/generationCanvas/nodes/resolveRenderKind.ts:10-30](),  
[src/workbench/workbenchStore.ts:10-25](),  
[electron/runtime.ts:20-60](),  
[electron/main.ts:20-120](),  
[src/desktop/bridge.ts:120-180](),  
[src/workbench/generationCanvas/runner/generationRunController.ts:20-70](),  
[src/workbench/generationCanvas/GenerationCanvas.tsx:1-130](),  
[src/workbench/timeline/timelineTypes.ts:10-50](),  
[docs/ARCHITECTURE-NOW.md:35-54]()

---

# Page: Marketing Site & Release Pipeline

# Marketing Site & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/desktop-rc.yml
- .github/workflows/desktop-release.yml
- CHANGELOG.md
- README.md
- README.zh-CN.md
- docs/audit/2026-09-24-release-critical-evidence-structure.md
- docs/fixes/2026-09-23-release-candidate-browser-runtime.root-cause.json
- docs/fixes/2026-09-24-release-critical-batch-evidence.root-cause.json
- docs/fixes/2026-10-07-rc-ref-guard-first.root-cause.json
- docs/lessons/release-critical-must-collect-all-failures.md
- docs/lessons/sandbox-runtime-not-unpacked-from-asar.md
- docs/plan/2026-08-17-v0.20.0-promotion-hotfix.md
- docs/plan/2026-09-24-release-followup-and-batch-rc.md
- docs/plan/2026-10-07-rc-ref-guard-first.md
- docs/release-notes/v0.22.1.md
- docs/release-notes/v0.23.0.md
- docs/release-notes/v0.23.1.md
- docs/release-process.md
- docs/research/2026-09-24-release-efficiency/prior-art.md
- docs/superpowers/plans/2026-08-27-marketing-github-hero.md
- docs/superpowers/specs/2026-08-27-marketing-github-hero-design.md
- electron/capabilityCore/__fixtures__/published-receipts/v0.23.1.json
- electron/shared/releaseNotesDigest.test.ts
- electron/shared/releaseNotesDigest.ts
- marketing/en/index.html
- marketing/en/quickstart.html
- marketing/index.html
- marketing/quickstart.html
- package.json
- pnpm-lock.yaml
- scripts/check-desktop-rc-workflow.node-test.mjs
- scripts/ci-browser-install.mjs
- scripts/marketing/client.mjs
- scripts/marketing/content.mjs
- scripts/marketing/styles.mjs
- scripts/marketing/template.mjs
- scripts/release-contract.test.mjs
- scripts/summarize-e2e-chain.mjs
- scripts/verify-workflow-ref.mjs
- scripts/verify-workflow-ref.node-test.mjs
- tests/ux/marketing-home.static.mjs
- tests/ux/marketing-home.visual.mjs
- tests/ux/packaged-sandbox-active.e2e.mjs

</details>



This page details the implementation and workflows surrounding Nomi's static marketing site, release notes digesting, changelog and documentation for release notes, and the GitHub workflows dedicated to desktop release candidates and releases. This system spans marketing assets and text content, automated parsing of release notes, and the pipeline that ensures desktop releases are validated, built, and packaged with rigorous tests before publishing.

---

## 1. Marketing Site Static Generator

### Overview

Nomi's marketing site consists of fully static HTML pages supporting localization in Simplified Chinese (`zh-CN`) and English (`en`). The localized content resides in the `marketing/` directory, including the main `index.html` for Chinese and `en/index.html` for English.

Content such as quickstart guides, download pages, and localized UI text are hand-crafted HTML files. These serve as the source of truth for the official marketing website `https://nomiaqm.com` and its English counterpart at `https://nomiaqm.com/en/`.

### Localization & Content Data

The script `scripts/marketing/content.mjs` exports fundamental locale configuration and shared site constants (e.g., URLs, license info, feature video segments). The key aspects:

- `locales`: Defines supported locales `['zh-CN', 'en']`.
- `shared`: Contains site-wide constants like the repository URL, release links, social channels, license name, and promotional video details.
- Feature segments: A curated list of six ID-tagged video segments with corresponding start/end seconds and preview stills, used in the marketing hero section and features explanations.
- Locale-specific metadata for SEO, navigation labels, hero section text, pricing explanations, feature descriptions, community call-outs, and footer labels are defined as nested objects per locale.

This structure supports clean separation of content text from markup, enabling consistent multi-lingual marketing site generation.

### Static Site Generation Scripts

The `package.json` scripts include:

- `"build:site"`: Runs a chain of steps using scripts in the `scripts/marketing/` folder:
  - Runs `export-site-data.mts` to export relevant data.
  - Runs `build-marketing-site.mjs` to generate localized HTML pages.
  - Runs `build-marketing-sitemap.mjs` to generate XML sitemap.
  - Runs `build-marketing-site.mjs --check` to verify expected outputs.

These scripts automate rebuilding the marketing site and keep the localized content artifacts consistently generated from the source JSON and template files.

### Static Assets & HTML

The generated site pages include:

- Localized `index.html` (`marketing/index.html` and `marketing/en/index.html`)
- Quickstart pages (`marketing/quickstart.html` and `marketing/en/quickstart.html`)
- The hero section featuring a 90-second promotional film with segmented playback functionality showing six feature clips.
- SEO meta tags and open graph metadata optimized per locale.
- Download instructions with safe handling notes for macOS and Windows, emphasizing notarization, signature, and Gatekeeper status.
- Community and business inquiry sections with prominently placed QR codes and contact info.

These pages are battle-tested for language correctness, SEO configurations, accessibility, and visual consistency through automated UI and static contract tests under the `tests/ux/` directories.

---

## 2. Release Notes Digest & CHANGELOG Management

### Release Notes Digest

Nomi includes code for parsing and digesting the release notes from GitHub releases into neat summaries. This system centralizes release changelog content into:

- `CHANGELOG.md`: The main changelog file, fully localized and semantically versioned.
- Release notes markdown files in `docs/release-notes/`: Per-version release note documents explaining in detail the updates for each release.

The parsing logic (largely in `electron/shared/releaseNotesDigest.ts`) extracts semantic sections, categorizes them as fixes, features, or breaking changes, and compiles clean summaries suitable for UI integration or docs inclusion.

This digest code is tightly integrated with the release process to guarantee changelog accuracy and traceability of release-critical fixes.

---

## 3. Desktop Release GitHub Workflows

### Workflows Overview

Two main GitHub Actions workflows orchestrate the desktop application's release candidate (RC) validation and official release packaging:

- `.github/workflows/desktop-rc.yml`: Run to validate and sign off a release candidate build.
- `.github/workflows/desktop-release.yml`: Run when making an official desktop release.

They follow a staged, concurrency-controlled process ensuring:

- Checkout from a specified git ref or branch.
- Setup of environment with Node 24, `pnpm`, and Chromium browser for UI tests.
- Running repository quality gates, including linting, type checks, and security scans.
- Running multiple user interface end-to-end (E2E) tests using Electron and Playwright to simulate user journeys and verify functional correctness.
- Packaging binaries for macOS (both ARM64 and x64) and Windows.
- Auditing built packages against budget/size constraints.
- Uploading build artifacts and test evidence for traceability.

### Desktop RC Workflow Details

The Desktop Release Candidate (RC) workflow can be manually triggered with inputs:

- `ref`: Git branch or commit ref for the RC (defaults to `main`).
- `version`: Semantic version string without the `v` prefix (e.g., `0.20.0`).

The job runs on Ubuntu for validation, then separately on macOS and Windows machines to produce platform packages:

- Validation includes checking that the workflow ref matches the dispatched commit, running `pnpm install`, running Electron smoke tests (`test:e2e`) and journey tests (`test:journeys`), and multiple browser/e2e journey suites for release-critical features.
- MacOS job performs a universal package build with signing, feedback intake configuration embedding, then verifies package contents and MCP (model context protocol) integration.
- Similar checks occur for Windows runner.

If all tasks pass, the RC build artifacts are retained for upload and subsequent release.

### Desktop Release Workflow

The official release workflow automates after the RC passes. It typically mirrors the RC validations and includes:

- Packaging with proper publishing steps.
- Upload of the final signed installers to the GitHub Releases page.
- Publication of release notes from the changelog.
- Triggering post-release validation or announcement processes.

---

## 4. Data Flow & Component Interaction Diagram

```mermaid
flowchart TD
  UserInput("User edits marketing content & changelog")
  SiteData("scripts/marketing/content.mjs & templates")
  StaticSiteGen["scripts/build-marketing-site.mjs\n(build scripts)"]
  MarketingPages("marketing/*.html + localized pages")
  ChangelogMD("CHANGELOG.md & docs/release-notes/*.md")
  ReleaseNotesDigest["electron/shared/releaseNotesDigest.ts\n(parsing & summary)"]
  DesktopRCWorkflow[".github/workflows/desktop-rc.yml\n(RC validation & packaging)"]
  DesktopReleaseWorkflow[".github/workflows/desktop-release.yml\n(Release publishing pipeline)"]
  GitHubActions("GitHub Actions CI runners")
  ReleaseArtifacts("Built desktop installers & test evidence")

  UserInput --> SiteData
  SiteData --> StaticSiteGen
  StaticSiteGen --> MarketingPages
  UserInput --> ChangelogMD
  ChangelogMD --> ReleaseNotesDigest
  ReleaseNotesDigest --> DesktopRCWorkflow
  DesktopRCWorkflow --> GitHubActions
  GitHubActions --> ReleaseArtifacts
  ReleaseArtifacts --> DesktopReleaseWorkflow
```

This diagram shows system actors and scripts cooperating to produce the marketing site, parse release notes, run desktop release candidate validations, and produce final release artifacts.

---

## 5. Key Scripts and Locations

| Purpose                           | File / Folder                                  | Notes                                    |
|---------------------------------|-----------------------------------------------|------------------------------------------|
| Marketing content & constants    | `scripts/marketing/content.mjs`                | Locale data, feature segments, URLs      |
| Marketing site build scripts     | `scripts/build-marketing-site.mjs`             | Generates static localized marketing HTML|
| Marketing main localized pages  | `marketing/index.html`, `marketing/en/index.html` | Handcrafted and generated distilled pages|
| Release notes changelog          | `CHANGELOG.md`, `docs/release-notes/*.md`      | Markdown changelog files                  |
| Release notes parsing logic      | `electron/shared/releaseNotesDigest.ts`         | Ingests and summarizes release notes     |
| Desktop RC GitHub workflow       | `.github/workflows/desktop-rc.yml`               | Manual trigger or automation for RC validation |
| Desktop Release GitHub workflow  | `.github/workflows/desktop-release.yml`          | Official release automation (not shown in excerpt) |
| Packaging build commands         | `package.json` scripts: `"build:site"`, `"build:sitemap"` | Build marketing site and sitemap          |

---

## 6. Natural Language to Code Entity Mapping

### Marketing Site Mapping

```mermaid
graph LR
  MarketingSite["Marketing Site"]
  ContentScript["scripts/marketing/content.mjs"]
  BuildScript["scripts/build-marketing-site.mjs"]
  LocalizedPages["marketing/index.html & marketing/en/index.html"]
  
  MarketingSite -->|uses| ContentScript
  MarketingSite -->|builds with| BuildScript
  BuildScript -->|generates| LocalizedPages
```

### Release Pipeline Mapping

```mermaid
graph LR
  RCWorkflow[".github/workflows/desktop-rc.yml"]
  ReleaseNotes["CHANGELOG.md + docs/release-notes/*.md"]
  DigestScript["electron/shared/releaseNotesDigest.ts"]
  GitHubActionsRunner["GitHub Actions Runners"]
  ReleaseArtifacts["Desktop installers + test evidence"]
  
  ReleaseNotes --> DigestScript
  DigestScript --> RCWorkflow
  RCWorkflow --> GitHubActionsRunner
  GitHubActionsRunner --> ReleaseArtifacts
```

---

## 7. Summary

Nomi's marketing site and release pipeline are tightly integrated parts of the project ensuring:

- Accurate, bilingual static marketing pages are generated from controlled content scripts and templates.
- Release notes are parsed and presented clearly in the changelog and documentation.
- The desktop software release candidate undergoes automated rigorous end-to-end tests and packaging steps in GitHub workflows.
- Reliable promotion of each release with validated installers and curated marketing collateral.

This system automates tedious steps while ensuring consistency and quality for the user-facing marketing content and desktop delivery experience.

---

# References

- `marketing/index.html` (lines 1-120)  
- `marketing/en/index.html` (lines 1-113)  
- `marketing/quickstart.html` (lines 1-120)  
- `scripts/marketing/content.mjs` (lines 1-36)  
- `.github/workflows/desktop-rc.yml` (lines 1-182)  
- `CHANGELOG.md` (lines 1-156)  
- `package.json` (lines 1-80)  
- `tests/ux/marketing-home.static.mjs` (lines 1-114)  
- `tests/ux/marketing-home.visual.mjs` (lines 1-147)  

Sources: marketing/index.html, marketing/en/index.html, marketing/quickstart.html, scripts/marketing/content.mjs, .github/workflows/desktop-rc.yml, CHANGELOG.md, package.json, tests/ux/marketing-home.static.mjs, tests/ux/marketing-home.visual.mjs

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-10-08-quit-drains-direction-check.md
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-09-05-agent-failure-diagnostic-redaction.root-cause.json
- docs/fixes/2026-09-05-canonical-patch-durable-persistence.root-cause.json
- docs/fixes/2026-10-08-quit-drains-single-owner.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-09-05-m0-m5-vertical-spine-status.md
- docs/plan/2026-09-05-storyboard-two-state-generation-design.md
- docs/plan/2026-10-08-quit-drains-single-owner.md
- docs/plan/2026-10-08-shutdown-silent-save.md
- docs/qa/2026-09-05-agent-vertical-spine-m0-m5-red.md
- electron/ai/antigravityIpc.test.ts
- electron/ai/antigravityIpc.ts
- electron/main.ts
- electron/mainProcessLifecycle.test.ts
- electron/mainProcessLifecycle.ts
- electron/preload.ts
- electron/quitLifecycleGuard.test.ts
- electron/quitOwnerMain.ts
- electron/quitTeardown.test.ts
- electron/quitTeardown.ts
- electron/quitTeardownLog.ts
- electron/runtime.ts
- electron/shutdownProjectFlush.test.ts
- electron/shutdownProjectFlush.ts
- electron/tasks/taskIpcHandlers.test.ts
- electron/tasks/taskIpcHandlers.ts
- electron/video/depthVideoIpc.ts
- electron/windowCloseConfirmation.test.ts
- electron/windowCloseConfirmation.ts
- eslint.config.mjs
- scripts/check-file-sizes.mjs
- scripts/check-i18n-key-refs.ts
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- src/desktop/bridge.ts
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
- src/workbench/capability/canonicalCanvasPlanPatch.test.ts
- src/workbench/capability/canonicalCanvasPlanPatch.ts
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/library/ProjectLibraryPage.tsx
- src/workbench/project/projectPersistenceService.autosaveRename.test.ts
- src/workbench/project/releaseWorkbenchProjectSession.test.ts
- src/workbench/project/releaseWorkbenchProjectSession.ts
- src/workbench/project/workbenchProjectSession.persistence.test.ts
- src/workbench/project/workbenchProjectSession.ts
- tests/system/agent-vertical-spine-m0-m5.contract.json
- tests/ux/agent-runtime-walk-support.test.mjs
- tests/ux/agent-vertical-spine-m0-m5.red.e2e.mjs
- tests/ux/cold-start.e2e.mjs

</details>



Nomi follows a **dual-process architecture** typical of Electron applications, separating system-level capabilities from user interface concerns. This design divides the app into two primary processes—the Electron Main Process running Node.js backend code, and the Renderer Process running the React-based UI.

This architecture supports Nomi's "local-first" goal: all project data, assets, and AI coordination happen primarily on the user’s machine, ensuring user ownership and responsiveness.

---

### Process Model Overview

The two key runtime environments are:

- **Main Process (Node.js runtime)**  
  This is the trusted backend responsible for:
  - Bootstrapping and managing one or more `BrowserWindow` instances  
  - Handling low-level OS integrations and file system operations  
  - Managing project persistence and asset files  
  - Running heavyweight tasks such as video export with FFmpeg  
  - Coordinating AI agent processes  
  - Enforcing single-instance locking to prevent concurrent writes  

- **Renderer Process (React UI)**  
  Known as the "Director's Workbench," it provides:
  - The visual node-based Generation Canvas  
  - Timeline editing and storyboard interfaces  
  - Script editing workspace  
  - Routing and UI state management  
  - Invoking domain logic exposed by the main process via IPC  

A secure IPC bridge connects these two processes to enable command invocation and asynchronous event handling without exposing Node.js APIs directly to the UI.

#### Process & Code Entity Diagram
```mermaid
graph TD
  subgraph "Main Process (Node.js Runtime)"
    Main["electron/main.ts"]
    Runtime["electron/runtime.ts"]
    Repo["electron/projects/repository.ts"]
    Agent["electron/ai/agentChatV2.ts"]
  end

  subgraph "IPC Bridge"
    Preload["electron/preload.ts"]
    Bridge["src/desktop/bridge.ts"]
  end

  subgraph "Renderer Process (React UI)"
    App["src/workbench/NomiStudioApp.tsx"]
    Store["src/workbench/workbenchStore.ts"]
    LocalStore["src/workbench/library/localProjectStore.ts"]
  end

  Main -->|"Bootstraps"| Runtime
  App -->|"Uses"| Bridge
  Bridge -->|"Calls"| Preload
  Preload -->|"IPC Invoke/Send"| Main
  Runtime -->|"Data Access"| Repo
  Runtime -->|"AI Logic"| Agent
```
Sources: [electron/main.ts:1-100](), [electron/runtime.ts:1-143](), [src/desktop/bridge.ts:1-172](), [electron/preload.ts:1-127](), [src/workbench/NomiStudioApp.tsx:1-140]()

---

### Core Architectural Layers

The application is divided conceptually into several layers that organize its functionality and promote modularity.

#### 1. Electron Main Process & Runtime  
The entry point `electron/main.ts` initializes core Electron APIs such as window creation, IPC handlers, and security features. It registers the `nomi-local://` custom protocol to securely serve local assets within the renderer process. To prevent concurrent user-data corruption, it employs a **single-instance lock**, ensuring only one app instance manages project files at a time.

The `electron/runtime.ts` module acts as a service layer, exporting project persistence APIs (`createProject`, `saveProject`, etc.), task execution routines, and AI agent interfaces. Essentially, it orchestrates domain logic on behalf of the UI.

For technical details, see [Electron Main Process](#2.1).

#### 2. Desktop Bridge & IPC  
Communication between the Renderer and Main occurs over a type-safe IPC bridge. The `DesktopBridge` interface ([src/desktop/bridge.ts]()) defines all available cross-process method contracts, including project, asset, and update management.

The `electron/preload.ts` script exposes this bridge to the renderer globally as `window.nomiDesktop`, ensuring controlled and secure access to native capabilities without exposing full Node APIs. This preload also supports event listeners and synchronous IPC calls.

For insight into IPC channel registration, request/response patterns, and bridge design, see [Desktop Bridge & IPC](#2.2).

#### 3. Project Persistence & Workspace  
Nomi supports two project formats: **native projects** stored in the app’s user data directory, and **folder projects** opened from external directories. The persistence layer (`electron/projects/repository.ts`) serializes and deserializes the project JSON, asset files, and thumbnails.

This layer manages auto-save debounce, draft garbage collection to prevent orphaned files, schema normalization for project consistency, and an event log based crash-recovery system to guard against data corruption.

For project lifecycle and storage mechanics, see [Project Persistence & Workspace](#2.3).

#### 4. Auto-Update System  
Nomi integrates an Electron-updater-based system, which manages update phases such as checking, downloading, and applying patches. It has platform-specific logic configured for macOS unsigned builds (disallowing automatic install).

The React side uses a `useUpdater` hook to reflect update status in the UI, enabling controlled user interactions during update availability.

For the update mechanism’s state machine and lifecycle, see [Auto-Update System](#2.4).

---

### Communication Flow: Request/Response Pattern

Nomi’s cross-process communication generally follows a clear request/response flow via synchronous or asynchronous IPC calls:

```mermaid
sequenceDiagram
    participant UI as "Renderer (React Component)"
    participant Bridge as "src/desktop/bridge.ts"
    participant IPC as "electron/preload.ts"
    participant Main as "electron/main.ts"
    participant Runtime as "electron/runtime.ts"

    UI->>Bridge: bridge.projects.save(projectId, data)
    Bridge->>IPC: ipcRenderer.sendSync("nomi:projects:save", ...)
    IPC->>Main: IPC Event Handler Executes
    Main->>Runtime: saveProject(projectId, data)
    Runtime-->>Main: Operation Result
    Main-->>IPC: Reply to IPC
    IPC-->>Bridge: Return Value
    Bridge-->>UI: Update local state
```

This pattern ensures the renderer triggers domain actions safely without direct filesystem or process access. It also enables batched event reporting, progress updates, and error propagation.

Sources: [src/desktop/bridge.ts:90-110](), [electron/preload.ts:49-127](), [electron/main.ts:1-104](), [electron/runtime.ts:1-60]()

---

### Key Architectural Constraints and Principles

- **Local-First Storage Model:** All project metadata and assets are stored as local JSON and filesystem data to ensure ownership, offline access, and reliability without cloud dependencies.
- **Single Instance Lock:** Using Electron’s `app.requestSingleInstanceLock()`, Nomi guarantees a unique user data writer to prevent data races and corruption.
- **Secure Asset Loading:** The `nomi-local://` protocol handler allows sandboxed loading of local files in the UI, guarded by a Content Security Policy that prevents arbitrary code execution.
- **Type-Safe IPC:** The renderer-to-main communication utilizes strictly typed channels and structured payloads to avoid runtime errors and maintain robustness.
- **Lazy-Loaded UI Workspaces:** The main React app lazily mounts major workspaces (Creation, Generation, Preview, Storyboard) to optimize load time and fault containment.

---

### Summary & Next Steps

This architecture divides concerns cleanly and provides a robust foundation for Nomi’s AI-driven video creation workflows.

- For a comprehensive exploration of Electron main process internals—including window management, protocol registration, and IPC registration—see [Electron Main Process](#2.1).
- To understand the DesktopBridge interface, preload script exposure, IPC request/response mechanics, and main-to-renderer communication patterns, see [Desktop Bridge & IPC](#2.2).
- To learn how projects are saved, how workspace files are managed, and the event-log crash recovery mechanism, see [Project Persistence & Workspace](#2.3).
- For details on the update lifecycle, Electron updater integration, and cross-platform auto-install considerations, see [Auto-Update System](#2.4).
- To explore internationalization, locale catalogs, i18n string management in both processes, and CI parity checks, refer to [Internationalization (i18n)](#2.5).

---

End of page.

Sources: [electron/main.ts:1-104](), [electron/runtime.ts:1-143](), [src/desktop/bridge.ts:1-172](), [electron/preload.ts:1-127](), [src/workbench/NomiStudioApp.tsx:1-140]()

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-10-08-quit-drains-direction-check.md
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-09-05-agent-failure-diagnostic-redaction.root-cause.json
- docs/fixes/2026-09-05-canonical-patch-durable-persistence.root-cause.json
- docs/fixes/2026-09-07-outbound-owner-bypassed-and-errors-laundered.root-cause.json
- docs/fixes/2026-10-08-quit-drains-single-owner.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-09-05-m0-m5-vertical-spine-status.md
- docs/plan/2026-09-05-storyboard-two-state-generation-design.md
- docs/plan/2026-09-07-model-generation-core-path.md
- docs/plan/2026-10-08-quit-drains-single-owner.md
- docs/plan/2026-10-08-shutdown-silent-save.md
- docs/qa/2026-09-05-agent-vertical-spine-m0-m5-red.md
- electron/ai/antigravityIpc.test.ts
- electron/ai/antigravityIpc.ts
- electron/hardenedFetch.test.ts
- electron/hardenedFetch.ts
- electron/main.ts
- electron/mainProcessLifecycle.test.ts
- electron/mainProcessLifecycle.ts
- electron/networkOutboundMessage.ts
- electron/networkOutboundPolicy.ts
- electron/preload.ts
- electron/quitLifecycleGuard.test.ts
- electron/quitOwnerMain.ts
- electron/quitTeardown.test.ts
- electron/quitTeardown.ts
- electron/quitTeardownLog.ts
- electron/runtime.ts
- electron/shutdownProjectFlush.test.ts
- electron/shutdownProjectFlush.ts
- electron/tasks/taskIpcHandlers.test.ts
- electron/tasks/taskIpcHandlers.ts
- electron/vendor/vendorOutboundGuard.test.ts
- electron/vendor/vendorOutboundGuard.ts
- electron/video/depthVideoIpc.ts
- electron/windowCloseConfirmation.test.ts
- electron/windowCloseConfirmation.ts
- eslint.config.mjs
- scripts/check-file-sizes.mjs
- scripts/check-i18n-key-refs.ts
- scripts/check-outbound-policy.mjs
- scripts/lab-onboard.ts
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- src/desktop/bridge.ts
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
- src/workbench/capability/canonicalCanvasPlanPatch.test.ts
- src/workbench/capability/canonicalCanvasPlanPatch.ts
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/generationCanvas/runner/generationPhaseDeadline.test.ts
- src/workbench/generationCanvas/runner/generationPhaseDeadline.ts
- src/workbench/generationCanvas/runner/generationQueueStore.ts
- src/workbench/generationCanvas/runner/generationRetryPolicy.ts
- src/workbench/generationCanvas/runner/localTaskControl.test.ts
- src/workbench/generationCanvas/runner/localTaskControl.ts
- src/workbench/generationCanvas/runner/notificationOwnership.test.ts
- src/workbench/generationCanvas/runner/outboundBlockedRecoverable.test.ts
- src/workbench/generationCanvas/runner/projectAssetHealthCheck.test.ts
- src/workbench/generationCanvas/runner/projectAssetHealthCheck.ts
- src/workbench/generationCanvas/runner/recoverTaskActions.ts
- src/workbench/generationCanvas/runner/recoverableTimeout.ts
- src/workbench/generationCanvas/runner/resultAssetLocalization.test.ts
- src/workbench/generationCanvas/runner/resultAssetLocalization.ts
- src/workbench/generationCanvas/videoDepth/NodeDepthActionButton.tsx
- src/workbench/library/ProjectLibraryPage.tsx
- src/workbench/observability/opaqueFailure.ts
- src/workbench/project/projectPersistenceService.autosaveRename.test.ts
- src/workbench/project/releaseWorkbenchProjectSession.test.ts
- src/workbench/project/releaseWorkbenchProjectSession.ts
- src/workbench/project/workbenchProjectSession.persistence.test.ts
- src/workbench/project/workbenchProjectSession.ts
- tests/system/agent-vertical-spine-m0-m5.contract.json
- tests/ux/agent-runtime-walk-support.test.mjs
- tests/ux/agent-vertical-spine-m0-m5.red.e2e.mjs
- tests/ux/cold-start.e2e.mjs

</details>



The Electron Main Process is the privileged core of Nomi. It manages the application lifecycle, native windowing, secure file system access, and the high-performance task execution pipeline that bridges the React-based renderer to various AI model vendors. This page provides a deep technical dive into the main process implementation found primarily in `electron/main.ts` and `electron/runtime.ts`, covering IPC registration, the nomi-local:// protocol handler, the single-instance lock, Content Security Policy (CSP) enforcement, and the runTask execution pipeline.

---

## 1. Core Entry & Lifecycle

### 1.1 Application Initialization

The main entry point is `electron/main.ts`, where the application lifecycle begins by installing process lifecycle handlers for crash recovery, logging, and shutdown coordination [electron/main.ts:65-115](). The initialization reads an optional environment variable `NOMI_ELECTRON_USER_DATA_DIR` to override the Electron user data directory, allowing profile isolation especially useful during development or parallel app instances [electron/main.ts:91-101]().

By setting this path explicitly, Nomi ensures logs and cached data segregate cleanly per user profile or environment, avoiding cross-talk between instances on the same machine.

---

### 1.2 Single-Instance Lock & MCP Mode

Nomi enforces a **single-instance lock** to guarantee that only one instance of the app writes project files at any time, preserving file integrity. This locking is critical for safe CLI or MCP (Model Context Protocol) usage where concurrent writes must be prevented [electron/main.ts:103-115]().

- **GUI Mode**: If a second instance launches with the same user-data directory, it will focus the existing main window and then immediately quit the new process. This guarantees a unique GUI instance per profile [electron/main.ts:113-129]().
- **MCP Stdio Mode:** When the environment variable `NOMI_MCP_STDIO=1` is set, the app runs in a headless MCP server mode and **does not** request the single-instance lock. This allows MCP to run concurrently alongside GUI instances safely [electron/main.ts:80-83]().

This architecture supports both interactive desktop use and backend protocol server operation in the same codebase without conflict.

---

### 1.3 nomi-local:// Protocol Handler

Nomi exposes a custom URL protocol `nomi-local://` to serve asset files directly from the local project's asset directories. This bypasses the need for a local HTTP server and supports native Electron features like streaming and byte-range requests for large media files [electron/main.ts:104-115]().

- The protocol handler extracts the project ID and the requested file path from the URL.
- It validates the asset path strictly inside the sandboxed project folder.
- In development mode, it proxies to a `net.fetch` call for seamless integration.
- In production, it streams files directly from disk using Node stream APIs to maximize performance [electron/main.ts:191-211]().

This approach optimizes 4K video playback smoothness and large image texture loading in the renderer without extra web server processes.

---

### 1.4 Content Security Policy (CSP)

To protect Nomi's renderer against malicious scripts, a CSP is injected for production builds restricting script sources strictly to:

- The app's own origin,
- The `nomi-local:` protocol for local assets,
- Approved vendor endpoints (for e.g. AI model API connections),
- And specific trusted domains for optional integrations [electron/main.ts:244-258]().

This careful CSP setup balances security with functional flexibility for external content and APIs while preventing arbitrary code injection.

---

## 2. IPC Registration

Nomi uses Electron's IPC channels extensively for communication between the privileged main process and renderer processes. The main process registers these handlers after app readiness, modularized by domain:

| IPC Registration Function | Purpose |
|---------------------------|---------|
| `registerAgentLaneIpc` | Agent AI lane communication [electron/main.ts:73]() |
| `registerTaskIpcHandlers` | Task generation engine commands (runTask etc.) [electron/main.ts:27]() |
| `registerExportJobIpc` | Handling FFmpeg export jobs [electron/main.ts:34]() |
| `registerUpdaterIpc` | Auto-updater lifecycle and triggers [electron/main.ts:47]() |
| `registerMemoryIpc` | Project data "Memory" facts handling [electron/main.ts:38]() |
| `registerEventsIpc` | Project event logs and notifications [electron/main.ts:37]() |
| `registerProjectsIpc` | Project CRUD and persistence [electron/main.ts:9]() |
| `registerAssetsIpc` | Asset imports and metadata handling [electron/main.ts:10]() |
| `registerSkillIpc` | Skill catalog and bindings [electron/main.ts:78]() |
| `registerSettingsIpc` | Application and user settings access [electron/main.ts:64]() |
| `registerDesktopCanvasReadRuntime` | Canvas read execution surface [electron/main.ts:72]() |
| ... | And many more domain-specific IPC handlers for features like onboarding, notifications, director mobile, proxy management, video, screenshots, connectors, and integration certification. |

### IPC Bridge Mapping Diagram

```mermaid
graph TD
    subgraph Renderer["Renderer Space (window.nomiDesktop)"]
        RD["Renderer: nomiDesktop API"]
    end

    subgraph Main["Main Process"]
        RT["runTask (runtime.ts)"]
        SP["saveProject (projects/repository.ts)"]
        EX["registerExportJobIpc (exportJobIpc.ts)"]
        AG["registerAgentChatV2Ipc (agentChatV2Ipc.ts)"]
        AS["importLocalFile (localFileImport.ts)"]
    end

    RD -->|"nomi:tasks:run"| RT
    RD -->|"nomi:projects:save"| SP
    RD -->|"nomi:exports:start-job"| EX
    RD -->|"nomi:agents:chatV2Start"| AG
    RD -->|"nomi:assets:import-file"| AS
```

This infrastructure cleanly decouples renderer UI logic from privileged operations in the main process.

Sources: [electron/main.ts:8-89](), [electron/preload.ts:49-127](), [src/desktop/bridge.ts:1-172]()

---

## 3. The runTask Execution Pipeline

The `runTask` function in `electron/runtime.ts` is the central execution engine that processes generation tasks from the renderer and orchestrates interactions with AI model vendors [electron/runtime.ts:113-177]().

### 3.1 Overview

`runTask` abstracts heterogeneous vendor APIs into a unified request/response orchestration pipeline involving:

- **Spend Grant Verification:** Every generation must carry a spend grant token (`grantId`) that is verified and atomically consumed to enforce usage quotas and billing validation [electron/runtime.ts:63-63]().
- **Task Mapping and Model Selection:** Selecting the precise `Mapping` and model variant from the catalog based on task kind and `ProfileKind` [electron/runtime.ts:50-54]().
- **HTTP Request Construction:** Using a templated and extensible pipeline to build concrete HTTP calls to vendors, with security headers and request transforms applied [electron/ai/requestPipeline.ts:1-17]() (indirectly invoked).
- **Asset Ingestion:** Input assets referencing local `nomi-local://` locations are verified and uploaded if necessary via `localizeAssetsForVendor`, ensuring vendor accessibility [electron/runtime.ts:3-6]().
- **Execution and Polling:** Vendors that return an immediate result are returned synchronously, while others return task IDs to allow async polling. The system tracks these in-flight tasks for cancellation or retries [electron/runtime.ts:159-163]().

---

### 3.2 Task Fingerprinting & Cache

To optimize efficiency and avoid redundant computations, Nomi implements a **task fingerprinting** system:

- `recipeFingerprint` computes a hash based on the model, parameters, and prompt text [electron/runtime.ts:22-22]().
- Before execution, the cache is queried to check if an identical task has already succeeded.
- Successful results are cached to return instantly for subsequent identical requests, saving cost and latency [electron/vendor/fingerprintCache.ts]().

---

### 3.3 Execution Data Flow Diagram

```mermaid
graph LR
    subgraph Renderer["Renderer Process"]
        Req["TaskRequest (with grantId)"]
    end

    subgraph Runtime["Main Process Runtime"]
        Grant["assertAndConsumeSpendGrant"]
        Cache["Check recipeFingerprint Cache"]
        Mapper["selectTaskMapping & Model"]
        Builder["buildHttpRequest Pipeline"]
        Executor["HTTP Vendor API Call"]
    end

    subgraph Vendor["External AI Vendor APIs"]
        API["Vendor API (OpenAI, Kie, Volcengine, ...)"]
    end

    Req --> Grant
    Grant --> Cache
    Cache -- "Miss" --> Mapper
    Mapper --> Builder
    Builder --> Executor
    Executor --> API
    API --> Executor
    Executor --> Cache
    Cache -- "Hit" --> Req
```

This data flow ensures that all generation requests are cost-controlled, cached, and routed through validated vendor integrations transparently.

Sources: [electron/runtime.ts:113-177](), [electron/ai/requestPipeline.ts](), [electron/vendor/fingerprintCache.ts]()

---

## 4. nomi-local:// Protocol Handler

The protocol handler registered in `electron/main.ts` serves local project assets via `nomi-local://` URLs [electron/main.ts:104-115]().

### 4.1 Implementation Highlights

- For a `nomi-local://projectId/...` URL, the handler:
  - Reads the local project folder path by `projectId`.
  - Resolves the requested file path strictly relative to the project's asset root.
  - Returns a streamed response for the asset.
- In development (`isDevMode`), the implementation uses a fetch proxy to avoid Electron stream quirks.
- In production, it serves native Node.js readable streams for highest performance, including 4k video playback support [electron/main.ts:191-211]().

This approach offers a fast, secure, and cross-platform asset delivery mechanism inside Nomi beyond traditional file URLs or static server setups.

---

### 4.2 Asset Localization

When a task uses assets hosted by external vendors via remote URLs (CDNs), the system downloads these assets and "localizes" them into the project structure:

- Assets are stored under the project folder in a date-organized subpath structure ensuring deterministic file locations.
- A stable content hash-based `assetId` avoids duplicates, enabling asset reuse and caching [electron/runtime.ts:196-210]().

---

## 5. Error Transparency & Classification

Nomi uses a rich error classification scheme to deliver clear, actionable error messages to users.

- `VendorRequestError` extends the standard `Error` with a `structured` property detailing:
  - HTTP status,
  - Error category (`auth`, `balance`, `quota`, `logical`, etc.),
  - Retryability flags for client-side UI handling [electron/vendor/vendorHttp.ts:53](), [electron/runtime.fallback-path.test.ts:96-126]().
- The renderer translates these structured errors into user-friendly UI messages and guidance (e.g., "Please check your API key" or "Add funds to your account") using `classifyGenerationError` [src/workbench/generationCanvas/runner/classifyGenerationError.test.ts:1-20]().
- This uniform error handling improves user experience, diagnostics, and mitigates silent failures.

---

## Summary Diagram: Natural Language Concepts to Code Entities in Main Process

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Action: Generate, Open Project, Export"]
        Asset["Asset Access (images/videos)"]
        Task["Generation Task (runTask)"]
        Error["Generation Error"]
    end

    subgraph "Electron Main Process Code Space"
        MainTs["electron/main.ts"]
        RuntimeTs["electron/runtime.ts"]
        IPCHandlers["IPC Registration Functions"]
        Protocol["nomi-local:// Protocol Handler"]
        CSP["Content Security Policy"]
        SingleInstance["Single-Instance Lock Logic"]
    end

    User -->|Trigger| IPCHandlers
    IPCHandlers -->|Calls| Task
    Task --> RuntimeTs
    RuntimeTs -->|Executes| Vendor["AI Vendor APIs"]

    Asset -->|Requested via nomi-local://| Protocol
    User -. Security -.> CSP
    User -. AppLock -.> SingleInstance
```

This diagram relates user-triggered actions and concepts to the main source files and concepts explained on this page.

---

# References

- Core process implementations: [electron/main.ts:1-115](), [electron/main.ts:190-210](), [electron/runtime.ts:1-177]()
- IPC and protocol handling: [electron/main.ts:20-100](), [electron/preload.ts:1-127]()
- Error classification: [electron/vendor/vendorHttp.ts:40-60](), [electron/runtime.fallback-path.test.ts:90-130]()
- Asset file streaming and localization: [electron/runtime.ts:190-210](), [electron/main.ts:100-120]()

---

This documentation provides a thorough technical overview of the Electron main process in Nomi, including core lifecycle management, IPC and protocol design, execution pipeline, and system guarantees for security and correctness.

---

# Page: Desktop Bridge & IPC

# Desktop Bridge & IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/2026-09-04-cross-device-lower-section.svg
- docs/design/2026-09-04-cross-device-min-energy-contract.md
- docs/design/2026-09-04-cross-device-onboarding.svg
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-09-04-cross-device-settings-surface.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-09-04-cross-device-min-energy-redesign.md
- electron/feedback/feedbackIpc.ts
- electron/feedback/feedbackReport.test.ts
- electron/feedback/feedbackReport.ts
- electron/main.ts
- electron/preload.ts
- electron/runtime.ts
- electron/settings/projectLocationIpc.test.ts
- electron/settings/projectLocationIpc.ts
- electron/settings/registerSettingsIpc.ts
- electron/shared/contracts/feedback.ts
- electron/telemetry/intakeClient.test.ts
- electron/telemetry/intakeClient.ts
- electron/telemetry/intakeQueue.test.ts
- electron/telemetry/intakeQueue.ts
- scripts/check-docs-index.node-test.mjs
- scripts/check-file-sizes.mjs
- scripts/check-i18n-key-refs.ts
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- src/desktop/bridge.ts
- src/desktop/settingsBridge.ts
- src/i18n/locales/onboardingProviders.ts
- src/i18n/locales/settings.ts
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
- src/workbench/assets/assetImportRejection.test.ts
- src/workbench/assets/assetImportRejection.ts
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/library/ProjectLibraryPage.tsx
- src/workbench/project/useProjectNotificationTarget.ts
- src/workbench/settings/AiModelsSection.tsx
- src/workbench/settings/AutomationPermissionsSection.tsx
- src/workbench/settings/ProjectLocationSection.tsx
- src/workbench/settings/SettingsDialog.tsx
- src/workbench/settings/quietDefaults.test.ts
- src/workbench/settings/settingsDialogStructure.test.ts
- src/workbench/settings/useSettingsDialogController.ts
- tests/ux/cold-start.e2e.mjs
- tests/ux/cross-device-continuation.e2e.mjs

</details>



The **Desktop Bridge & IPC** layer in Nomi plays a vital role in enabling secure, efficient, and type-safe communication between the Electron Main process (Node.js, privileged environment) and the Renderer process (React UI). This page details the implementation of the `DesktopBridge` interface defined in `src/desktop/bridge.ts`, the role of `preload.ts` in exposing `window.nomiDesktop`, and the IPC patterns adopted to manage request/response workflows and event streams.

---

## Purpose and Scope

This page provides a full technical breakdown of:

- The `DesktopBridge` interface and its components.
- The design of `preload.ts` that securely exposes `window.nomiDesktop` to the React layer.
- How type-safe IPC channels enable renderer-to-main communication.
- The standardized request/response pattern, including synchronous and asynchronous IPC.
- The event-driven patterns supplementing the request/response IPC.
  
These mechanisms facilitate native operations like project file management, asset handling, AI task execution, export workflows, workspace synchronization, and more—while preserving security guarantees and developer ergonomics.

---

## DesktopBridge Interface

Defined primarily in `src/desktop/bridge.ts`, the `DesktopBridge` type aggregates multiple domain-specific bridge interfaces to present a comprehensive surface of native desktop capabilities available from the renderer.

### Key Characteristics

- The `DesktopBridge` interface extends other interfaces such as `DesktopMediaBridge`, `DesktopVideoDepthBridge`, `DesktopConnectorBridge`, etc., consolidating cross-cutting features into one contract.
- It exposes feature flags (e.g., enabling experimental 'director3dbox' features).
- Handles platform-specific APIs and UI window control hooks (`window`, `app`, and `settings` namespaces).
- Provides typed data structures for operations (e.g., export job payloads and results, proxy status, onboarding states).
- It is exported and re-used consistently throughout the codebase as the main entrypoint for native calls from the UI side.

```typescript
export type DesktopBridge = DesktopMediaBridge &
  DesktopVideoDepthBridge & DesktopConnectorBridge & {
  platform: string
  featureFlags?: {
    director3dbox?: { enabled: boolean; source: 'baked' | 'env' | 'default'; fingerprint: string; expiresOn: string }
  }
  i18n?: {
    setLocale: (locale: 'zh-CN' | 'en') => void
    getSystemLocale?: () => string
  }
  window?: {
    setTitleBarOverlay?: (colors: { color: string; symbolColor: string }) => Promise<void>
    confirmClose?: (requestId: string) => void
    cancelClose?: (requestId: string) => void
    onCloseRequest?: (cb: (payload: { requestId: string }) => void) => () => void
    onProjectFlushRequest?: (cb: () => Promise<void>) => () => void
    onCanvasZoomShortcut?: (cb: (direction: -1 | 1) => void) => () => void
  }
  app?: {
    reopenLibraryWindow: () => void
    hardReloadWindow?: () => void
    onProductionDeepLink: (cb: (payload: ProductionDeepLinkPayload) => void) => () => void
  }
  settings: {
    projectLocation: {
      get: () => Promise<string | null>
      check: () => Promise<boolean>
      pick: () => Promise<string | null>
      reset: () => Promise<void>
      reveal: () => Promise<void>
    }
    automationPolicy: GetSetChannels<AutomationPolicy>
    assetRelay: GetSetChannels<AssetRelaySettings>
    systemPrompts: GetSetChannels<SystemPromptSettings>
    generationModelDefaults: GetSetChannels<ModelDefaults>
    attentionSound: {
      get: () => Promise<string | null>
      set: (soundName: string) => Promise<void>
    }
    // ... other settings-like namespaces omitted for brevity
  }
  // Additional nested domains for onboarding, exports, production runs, etc.
}
```

### Rich Type Definitions and Domain Bridging

The bridge types are heavily typed and imported from internal domain contracts (e.g., export job events, onboarding payloads, model catalogs), grounding the IPC surface firmly with domain-specific contract shapes. These typings enable compile-time safety and good DX when calling bridge methods from renderer code.

---

## preload.ts: Exposing window.nomiDesktop

The `electron/preload.ts` script acts as the secure bridge adapter, exposing the native `DesktopBridge` IPC surface to the Renderer process using Electron's `contextBridge`. 

### Implementation Highlights

- Uses `contextBridge.exposeInMainWorld("nomiDesktop", {...})` to expose a global `window.nomiDesktop` object.
- The exposed API mirrors the `DesktopBridge` interface but routes calls through Electron's `ipcRenderer.invoke`, `ipcRenderer.on`, and `ipcRenderer.send` methods.
- Ensures secure context isolation so the Renderer cannot directly use Node.js APIs, reducing attack surface.
- Handles system locale detection (via synchronous IPC invoke), window title bar control, close request confirmations, project flush requests on shutdown, and zoom shortcut events.
- Provides a `log.report` pipe for renderer logging that forwards to the main process.
- Implements safe event-subscription mechanisms with removal functions (returning unsubscribe functions).
- Supports feature flag diagnostics and production deep linking for multi-window coordination.

Example snippet from `preload.ts` exposing IPC calls and event listeners:

```typescript
contextBridge.exposeInMainWorld("nomiDesktop", {
  platform: process.platform,
  featureFlags: { director3dbox: director3dBox },
  i18n: {
    setLocale: (locale: "zh-CN" | "en") => ipcRenderer.send("nomi:i18n:set-locale", locale),
    getSystemLocale: (): string => {
      try {
        return invokeSync<string>("nomi:i18n:get-system-locale");
      } catch {
        return "";
      }
    }
  },
  window: {
    setTitleBarOverlay: (colors) => ipcRenderer.invoke("nomi:window:set-titlebar-overlay", colors),
    confirmClose: (requestId) => ipcRenderer.send("nomi:window:close-response", { requestId, confirmed: true }),
    onCloseRequest: (cb) => {
      const listener = (_event, payload) => {
        ipcRenderer.send("nomi:window:close-response", { requestId: payload.requestId, ack: true });
        cb(payload);
      };
      ipcRenderer.on("nomi:window:close-request", listener);
      return () => ipcRenderer.removeListener("nomi:window:close-request", listener);
    },
    // ... more handlers
  },
  log: {
    report: (entry) => ipcRenderer.send("nomi:log:renderer", entry),
  },
  app: {
    reopenLibraryWindow: () => ipcRenderer.send("nomi:app:reopen-library-window"),
    onProductionDeepLink: (cb) => { /* subscribe to deep link events */ },
  },
  settings: {
    projectLocation: {
      get: () => ipcRenderer.invoke("nomi:settings:project-location-get"),
      // ... other settings
    },
    automationPolicy: getSetChannels("nomi:settings:automation-policy-get", "nomi:settings:automation-policy-set"),
    // ...
  },
});
```

This layered design decouples renderer components from raw IPC, providing a stable, consistent native services API surface.

---

## IPC Patterns

### 1. Request-Response (Invoke/Handle)

Most calls from renderer to main are Promise-based IPC invocations via `ipcRenderer.invoke(channel, args)` paired with `ipcMain.handle(channel, handler)` in main. This is used for asynchronous RPC-style operations such as reading or saving projects, starting export jobs, or querying settings.

Example call:

```typescript
// Renderer: request to read a project
await window.nomiDesktop.projects.read(projectId);

// Main: handler registered to respond
ipcMain.handle("nomi:projects:read", async (event, projectId) => {
  return await readProject(projectId);
});
```

### 2. Synchronous Calls (SendSync)

For certain cases during bootstrapping or early lifecycle, synchronous IPC calls are used to reduce complexity and ensure availability of essential data, such as listing projects.

Example usage:

```typescript
const projects = ipcRenderer.sendSync("nomi:projects:list");
```

### 3. Event Streams (Publish/Subscribe)

Long-running tasks (like AI generation, export progress) emit events from main to renderer asynchronously. The renderer registers event listeners with `ipcRenderer.on(channel, callback)` and the main sends events to the relevant `webContents`.

The preload layer offers subscription/unsubscription APIs, encapsulating event listener management.

```mermaid
sequenceDiagram
    participant Renderer as Renderer (React)
    participant Preload as Preload (contextBridge)
    participant Main as Main Process

    Renderer->>Preload: nomiDesktop.agents.onChatV2Event(sid, cb)
    Preload->>Main: ipcRenderer.on("nomi:agents:chatV2:event", cb)
    loop Agent Chat Loop
      Main-->>Preload: send("nomi:agents:chatV2:event", chunk)
      Preload-->>Renderer: callback(chunk)
    end
    Renderer->>Preload: unsubscribe
    Preload->>Main: ipcRenderer.removeListener(...)
```

---

## Renderer to Main Request/Response Data Flow

```mermaid
graph TD
  subgraph Renderer_Process
    UI_Component["UI Component (React)"]
    DesktopBridgeAPI["window.nomiDesktop (DesktopBridge Interface)"]
  end
  
  subgraph Preload_Script
    ContextBridge["contextBridge.exposeInMainWorld"]
    IPCInvoker["ipcRenderer.invoke/send/on"]
  end

  subgraph IPC_Tunnel
    IPCChannel["IPC Channels (e.g., nomi:projects:read)"]
  end

  subgraph Main_Process
    IPCHandler["ipcMain.handle / ipcMain.on"]
    RuntimeLogic["Runtime Layer (e.g., runtime.ts)"]
    NativeOS["Native OS (FS, Network)"]
  end

  UI_Component -->|call| DesktopBridgeAPI
  DesktopBridgeAPI -->|proxy call| ContextBridge
  ContextBridge --> IPCInvoker
  IPCInvoker --> IPCChannel
  IPCChannel --> IPCHandler
  IPCHandler --> RuntimeLogic
  RuntimeLogic --> NativeOS
  NativeOS -->|result| RuntimeLogic
  RuntimeLogic -->|result| IPCHandler
  IPCHandler -->|response| IPCChannel
  IPCChannel -->|response| IPCInvoker
  IPCInvoker -->|promise resolved| DesktopBridgeAPI
  DesktopBridgeAPI -->|result| UI_Component
```

This represents how a synchronous or asynchronous call made in the renderer travels through the preload contextBridge, over IPC channels, is handled by main process handlers invoking runtime logic, operating on native OS, and returning results back to the UI.

---

## Example: Accessing Projects via DesktopBridge

Consider the project repository API surfaced to the renderer:

- Renderer calls `window.nomiDesktop.projects.list()` to get all projects.
- This call routes via preload IPC `invoke("nomi:projects:list")`.
- The main process handles `"nomi:projects:list"` via the `listProjects` function imported from `runtime.ts` (`electron/main.ts` registers this in IPC handlers).
- Result is asynchronously returned as an array of project summaries.

Similarly for other CRUD operations like `create`, `read`, `save`. This standardized pattern ensures type safety and clear delineation of responsibilities.

---

## window.nomiDesktop Exposure Summary

`preload.ts` applies a consistent exposure pattern for all bridge namespaces:

- **Settings**: `window.nomiDesktop.settings.*` with get/set channels forwarding to main IPC.
- **Window**: Title bar overlay, close confirmation, flush request hooks.
- **App**: Window lifecycle utilities and deep linking event listeners.
- **Log**: One-way renderer to main logging pipe.
- **Feature Flags**: Experimental feature proofing and gating.
- **Other domains**: Assets, production runs, onboarding, agents, export jobs, etc.

This contract-centric approach eliminates the need for renderer code to know IPC details directly.

---

## Summary

The Desktop Bridge & IPC system in Nomi provides:

- A **richly typed `DesktopBridge` interface** centralizing all native desktop interactions.
- A **secure `preload.ts` implementation** exposing these native capabilities via Electron’s `contextBridge` under `window.nomiDesktop`.
- A **well-defined IPC pattern** using asynchronous request/response invokes, synchronous calls for critical early data, and event-driven streams for telemetry and progressive updates.
- Rigorous separation of concerns that balances security, developer productivity, and runtime efficiency.

---

# Additional Diagrams: Code Entities vs System Components

### Desktop Bridge Context Map

```mermaid
graph TB
  Renderer["Renderer Process (React UI)"]
  Preload["preload.ts"]
  Main["Main Process (Electron)"]
  Runtime["runtime.ts"]
  Bridge["src/desktop/bridge.ts"]
  WindowHooks["Window system events"]
  IPCChannels["IPC Channels (e.g., nomi:projects:list)"]

  Renderer -->|calls| Bridge
  Bridge -->|proxy calls| Preload
  Preload -->|ipcRenderer.invoke/send/on| IPCChannels
  IPCChannels -->|handled| Main
  Main -->|implementation| Runtime
  Runtime -->|FS/Network| "Native OS"

  Preload -- exposes --> "window.nomiDesktop"
  IPCChannels -- handlers registered in --> Main
  Main -- registers handlers --> Runtime
  WindowHooks -- events --> Preload
  Preload -- forwards events --> Renderer
```

### Renderer IPC Usage Example

```mermaid
sequenceDiagram
  participant UI as React UI
  participant NB as window.nomiDesktop
  participant PL as preload.ts
  participant IPC as IPC Channels
  participant MP as Main Process
  participant RT as runtime.ts

  UI->>NB: projects.read(projectId)
  NB->>PL: call via ipcRenderer.invoke('nomi:projects:read')
  PL->>IPC: transmit invoke
  IPC->>MP: handle('nomi:projects:read')
  MP->>RT: call readProject(projectId)
  RT->>MP: return project data
  MP->>IPC: respond
  IPC->>PL: receive result
  PL->>NB: resolve Promise with data
  NB->>UI: return project data
```

---

## Sources

- [src/desktop/bridge.ts:1-172]()
- [electron/preload.ts:1-127]()
- [electron/main.ts:1-104]()
- [electron/runtime.ts:1-143]()

---

# Page: Project Persistence & Workspace

# Project Persistence & Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-09-03-startup-library-discovery-rescan.root-cause.json
- docs/fixes/2026-09-05-storyboard-starter-projection.root-cause.json
- docs/fixes/2026-09-06-creation-resource-tree-unreachable.root-cause.json
- docs/fixes/2026-09-06-legacy-storyboard-stripped-before-migration.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/lessons/migrator-tested-directly-is-never-tested.md
- docs/plan/2026-08-01-project-cover-video-derive.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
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
- electron/projects/repository.test.ts
- electron/projects/repository.ts
- electron/runtime.workspace-projects.test.ts
- electron/workspace/legacyDiscoveryReconciliation.test.ts
- electron/workspace/legacyProjectMigration.test.ts
- electron/workspace/legacyProjectMigration.ts
- electron/workspace/thumbnailDerive.equivalence.test.ts
- electron/workspace/workspaceIpc.test.ts
- electron/workspace/workspaceIpc.ts
- electron/workspace/workspaceRepository.test.ts
- electron/workspace/workspaceRepository.ts
- electron/workspace/workspaceTypes.ts
- src/i18n/locales/actionCopy.test.ts
- src/workbench/creation/CreationWorkspace.structure.test.ts
- src/workbench/creation/CreationWorkspace.tsx
- src/workbench/creation/creationResourceTreeModes.test.ts
- src/workbench/creation/creationResourceTreeModes.ts
- src/workbench/creation/storyboard/StoryboardWorkspace.tsx
- src/workbench/creation/storyboard/storyboardPlanLifecycle.test.ts
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/generationCanvas/store/generationCanvasDefaults.ts
- src/workbench/library/localProjectStore.ts
- src/workbench/library/projectTemplates.test.ts
- src/workbench/library/projectTemplates.ts
- src/workbench/project/projectCategoryMigration.test.ts
- src/workbench/project/projectCategoryMigration.ts
- src/workbench/project/projectCoverDerive.test.ts
- src/workbench/project/projectCoverDerive.ts
- src/workbench/project/projectImageAssetMigration.test.ts
- src/workbench/project/projectMediaMigration.ts
- src/workbench/project/projectNormalize.test.ts
- src/workbench/project/projectNormalize.ts
- src/workbench/project/projectPersistenceService.test.ts
- src/workbench/project/projectPersistenceService.ts
- src/workbench/project/projectRecordSchema.ts
- src/workbench/project/projectRepository.ts
- src/workbench/project/projectRepository.workspace.test.ts
- src/workbench/workbenchDocumentSlice.ts
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/ui-rules-census.shots.mjs

</details>



This page explains the detailed implementation of project lifecycle management, the `WorkspaceRepository`, schema normalization, auto-save debounce and draft garbage collection, thumbnail derivation, and the event-log crash-recovery mechanism within the Nomi codebase. It bridges the native Electron main process handling of projects with the renderer's React-based data stores, ensuring robust persistence, fault tolerance, and smooth UX.

## Project Lifecycle: Native vs. Folder Projects

Nomi dynamically distinguishes two core types of projects based on their storage and origin:

| Source | Description | Storage Location | Deletion Behavior |
|--------|-------------|------------------|-------------------|
| **native** | Projects created within Nomi, fully managed by it. | `~/Documents/Nomi Projects/[id]` folder hierarchy | Physical folder deleted on project removal. |
| **folder** | External directories "opened" by the user and bound to Nomi. | Arbitrary user-selected directory | The reference is unregistered, but the folder and contents are never touched. |

This source classification is not stored explicitly inside the project manifest but is derived from the project's settings in the Electron main process workspace repositories [electron/workspace/workspaceRepository.ts:5-35]().

### Workspace Project Folder Structure

A native Nomi project folder follows this structure:

- `.nomi/project.json`: The project's main manifest with full serialized state.
- `assets/`: Directory for all imported or generated media assets.
- `exports/`: Default output folder for generated video files and renders.

Folder-type projects simply bind to external folders containing the above structure or equivalents [electron/projects/repository.ts:101-112]().

### Project Discovery Data Flow

```mermaid
graph TD
  subgraph "Electron Main Process"
    WR["workspaceRepository.ts"] 
    REG["workspaceRegistry.ts"] 
    LP["legacyProjectMigration.ts"] 
  end

  subgraph "File System"
    DOCS["~/Documents/Nomi Projects"] 
    EXT["User-selected external folders"]
    SET["appData/settings/workspaces.json"] 
  end

  WR -- "listWorkspaceProjects()" --> REG
  REG -- "listRecentWorkspaces()" --> SET
  WR -- "discoverLegacyProjectsOnce()" --> DOCS
  WR -- "migrateLegacyProjectFolder()" --> LP
  LP -- "migrate v1 → v2" --> WR
  REG -- "deriveProjectSource()" --> DOCS
  REG -- "deriveProjectSource()" --> EXT
```

This assembly orchestrates project discovery, migration, and classification seamlessly from persistent registry files and the file system.

Sources: [electron/workspace/workspaceRepository.ts:1-90](), [electron/projects/repository.ts:90-112](), [electron/workspace/workspaceRegistry.ts:5-40]()

---

## WorkspaceRepository & Schema Normalization

The `WorkspaceRepository` manages reading, validating, migrating, and writing project manifests as well as maintaining a registry of known projects and their workspace states.

### Manifest Versions and Normalization

- **Version 1**: Legacy single JSON project file scheme.
- **Version 2**: Workspace folder manifest stored in `.nomi/project.json` with extended fields such as `lastKnownRootPath`.

Both versions are normalized into a unified in-memory V1 format used by the renderer [src/workbench/project/projectRecordSchema.ts:15-115]().

### Normalization Pipeline

On loading, the pipeline ensures data integrity and smooth migration:

1. **Payload Parsing**  
   Parse raw input with `workbenchProjectPayloadSchema` and tolerate missing or malformed fields by delegating defaults downstream [src/workbench/project/projectNormalize.ts:60-134]().

2. **Legacy Fields Support**  
   Support for single-document legacy `workbenchDocument` migrated to multi-document `workbenchDocuments` with active document ID [src/workbench/project/projectNormalize.ts:70-105]().

3. **Category Migration**  
   Reconcile and backfill node categories to match the latest built-in schema and user tweaks [src/workbench/project/projectCategoryMigration.ts:20-90]().

4. **Shot Index Backfill**  
   Deterministically assign `shotIndex` based on canvas node spatial position (Y ascending, X ascending) to maintain identity across loads [src/workbench/project/projectPersistenceService.ts:130-150]().

5. **Media URL Upgrade**  
   Transform legacy local media URL schemes (absolute paths) into the portable `nomi-local://` protocol URLs [src/workbench/project/projectPersistenceService.ts:10-55]().

### Semantic Equality for Persistence

To avoid writing on every minor change and causing save-loop oscillations, Nomi performs deep semantic comparison excluding bookkeeping keys such as `updatedAt`, `revision`, and `savedAt`. This reduces unnecessary disk writes and revision bumps [src/workbench/project/projectPersistenceService.ts:63-101]().

---

## Project Thumbnail Derivation

Project thumbnails displayed in the library are dynamically derived from nodes inside the project's `generationCanvas`.

- Image URLs are extracted from node generation results of type `image`, using either the `url` or `thumbnailUrl`.
- Video node thumbnails use the poster frame as fallback.
- The derivation excludes media types unsuitable for `<img>` rendering, e.g., audio or raw video URLs.
- The algorithm caps the number of thumbnails fetched (default 4).
- This derivation occurs on both Electron main side and renderer side, with strict equivalence tests ensuring identical logic [electron/workspace/workspaceRepository.ts:140-160]().

---

## Project Persistence Mechanism

### Auto-Save with Debounce

Saving project state to disk is handled with a careful debounced approach to batch rapid changes:

- `subscribeWorkbenchProjectPersistence` listens to the main renderer stores (`workbenchStore` and `generationCanvasStore`) for change events.
- Changes trigger a persistence action but are debounced by **700 ms**, meaning saves happen after the user stops rapid edits to avoid I/O thrashing (e.g., node drag gestures) [src/workbench/project/workbenchProjectSession.ts:100-138]().

### Atomic Writes and Safe Saves

- Disk writes use `writeJsonFileAtomic` to prevent corruption in case of crashes or power failures during writes [electron/projects/repository.ts:9]().
- Upon successful save completion, the system updates the project summary list and clears persistence flags in memory [src/workbench/project/projectPersistenceService.ts:130-153]().

### Draft Garbage Collection (GC)

To prevent the project list from clutter, Nomi initiates a GC that cleans out:

- Projects marked as `draft: true`.
- Projects where no real user edits have occurred, indicated by `revision === 0`.
- This GC runs **once per process session** immediately after project listing to safely remove empty shells without risk of deleting active projects [electron/projects/repository.ts:130-170]().

---

## Crash Recovery with Event-Log Tail Replay

Nomi provides a robust crash recovery system blending snapshotting with event log replay.

### Dual Persistence Streams

There are two streams of persistence:

- **Snapshot (Persistent Project State)**  
  Heavy, debounced JSON snapshots of the entire project manifest, stored as `project.json`.

- **Event Log (Lightweight Gesture/Event Entries)**  
  Append-only event log capturing fine-grained UI gestures and state modifications like canvas node moves, edges added, etc.

### Event Log Crash-Recovery Sequence Diagram

```mermaid
sequenceDiagram
    participant Renderer as Renderer (UI Store)
    participant Main as Electron Main (EventBus)
    participant Disk as Disk (.nomi/events.log)

    Note over Renderer: User performs canvas node move
    Renderer->>Main: emitCanvasGesture(canvas.node.moved, seq=101)
    Main->>Disk: Append event to events.log (seq=101)

    Note over Renderer: User pauses (700ms debounce)
    Renderer->>Main: saveProjectSnapshot(project.json, lastSeq=101)
    Main->>Disk: Write atomic project manifest with snapshot

    Note over Renderer,Disk: --- CRASH HAPPENS ---

    Note over Main,Renderer: App restarts
    Main->>Renderer: hydrate(project.json snapshot, lastSeq=101)
    Main->>Disk: read events log entries after seq=101
    Disk-->>Renderer: event list [canvas.node.resized, canvas.edge.created...]
    Renderer->>Renderer: apply events tail to update store
```

This mechanism guarantees no UI gestures or canvas edits are lost between the last snapshot and an abrupt shutdown [src/workbench/project/workbenchProjectSession.ts:4-60](), [src/workbench/generationCanvas/events/canvasEventEmitter.ts:3]().

### Replay Logic Steps

1. The renderer hydrates the full snapshot.
2. The system obtains the `generationCanvasLastSeq` from the snapshot metadata.
3. It reads all events after this sequence from the `events.log`.
4. These events are sequentially applied to the in-memory store to restore the most current state.

---

## WorkspaceRepository Implementation Highlights

### Key Classes and Functions

- **`diagnoseWorkspaceProject`**  
  Validates project folder and manifest on disk, detects missing/corrupt manifests, and flags recoverable state [electron/workspace/workspaceRepository.ts:60-90]().

- **`recoverWorkspaceProject`**  
  Recovers project manifests from backup files when corruption is detected [electron/workspace/workspaceRepository.ts:90-100]().

- **`gcEmptyDraftWorkspaceProjects`**  
  Deletes orphaned draft projects with zero revisions during initial listing [electron/projects/repository.ts:128-163]().

- **`deriveProjectCover`**  
  Extracts project thumbnail cover URLs from generation canvas node results [electron/workspace/workspaceRepository.ts:141-170]().

### Workspace Project Diagnostic Statuses

| Status            | Meaning                                                  |
|-------------------|----------------------------------------------------------|
| `ok`              | Project folder and manifest are intact and valid         |
| `not-registered`  | Project is not in the registry                            |
| `missing-folder`  | The project folder is missing on disk                     |
| `missing-manifest`| Manifest JSON file is missing                             |
| `corrupt-manifest`| The manifest JSON is malformed or unreadable              |
| `id-mismatch`     | The manifest's ID does not match the project ID reference|

---

## Local and Renderer-Side Project Handling

### Local Project Store APIs

- `createLocalProject`  
  Creates a new project record, assigning an initial draft state if no seed or root path is provided [src/workbench/library/localProjectStore.ts:120-138]().
  
- `saveLocalProject`  
  Saves a project payload asynchronously and publishes updates to SWR cache [src/workbench/library/localProjectStore.ts:135-143]().

- `listLocalProjects`  
  Reads and publishes a sorted list of project summaries with derived thumbnails [src/workbench/library/localProjectStore.ts:70-80]().

- `renameLocalProject`  
  Renames the project and updates the project summary without changing contents [src/workbench/library/localProjectStore.ts:145-150]().

---

## Summary Diagram: Logical Components to Code Entities

```mermaid
graph TD

  subgraph "Project Lifecycle Components"
    NL["Native projects folder (~/Documents/Nomi Projects)"]
    FO["Folder projects (User external folders)"]
    WR["WorkspaceRepository (electron/workspace/workspaceRepository.ts)"]
    PR["ProjectRegistry (workspaceRegistry.ts)"]
    LR["LegacyProjectMigration (legacyProjectMigration.ts)"]
  end

  subgraph "Project Manifest & Persistence"
    PS["Project Snapshot (manifest `.nomi/project.json`)"]
    EL["Event Log (`.nomi/events.log`)"]
    WS["WorkbenchProjectRecordV1 (renderer in-memory)"]
    WP["WorkbenchProjectPayload normalization pipeline (src/workbench/project/projectNormalize.ts)"]
  end

  subgraph "Persistence Services"
    PPS["subscribeWorkbenchProjectPersistence (debounced persistence)"]
    PPSave["Atomic save using writeJsonFileAtomic"]
    GC["Draft Garbage Collection"]
  end
  
  NL --> WR
  FO --> WR
  WR --> PR
  WR --> LR
  PR --> WR

  WR --> PS
  WR --> EL
  PS --> WP
  EL --> WP

  WP --> WS
  WS --> PPS
  PPS --> PPSave
  PPSave --> PS

  GC -.-> WR

  classDef codeEntity fill:#f9f9f9,stroke:#222,stroke-width:1px;
  class WR,PR,LR,PPS,PPSave,GC codeEntity;
```

---

## Summary Table: Important Files & Their Responsibilities

| File | Main Responsibilities |
|-------|-----------------------|
| `electron/workspace/workspaceRepository.ts` | Project folder and manifest handling, diagnostics, backup recovery, workspace registry. |
| `electron/projects/repository.ts` | Project listing, draft GC, native vs workspace project utilities. |
| `src/workbench/project/projectRecordSchema.ts` | Project manifest schema (V1 & V2) definitions, payload and summary types. |
| `src/workbench/project/projectNormalize.ts` | Payload normalization, legacy migration, semantic equality. |
| `src/workbench/project/projectPersistenceService.ts` | Persistence services, semantic equality, migration orchestration, save queue. |
| `src/workbench/library/localProjectStore.ts` | React hooks, SWR caches, bridge to persistence layer → exposed local project APIs. |
| `src/workbench/project/workbenchProjectSession.ts` | Event-log mechanism, project state hydration, subscription to persistence, event replay. |
| `electron/workspace/thumbnailDerive.equivalence.test.ts` | Equivalence tests for thumbnail derivation logic across electron and renderer. |

---

## References

- Workspace & Project Repository:  
  [electron/workspace/workspaceRepository.ts:1-90]()  
  [electron/projects/repository.ts:52-170]()  

- Project Record & Schema:  
  [src/workbench/project/projectRecordSchema.ts:1-177]()  
  [src/workbench/project/projectNormalize.ts:20-130]()  

- Persistence Services:  
  [src/workbench/project/projectPersistenceService.ts:5-156]()  
  [src/workbench/project/workbenchProjectSession.ts:1-60]()  

- Local Project Store APIs:  
  [src/workbench/library/localProjectStore.ts:1-160]()  

- Thumbnail Derivation:  
  [electron/workspace/workspaceRepository.ts:141-170]()  
  [electron/workspace/thumbnailDerive.equivalence.test.ts:1-50]()  

- Event Log & Crash Recovery:  
  [src/workbench/project/workbenchProjectSession.ts:1-60]()  
  [src/workbench/generationCanvas/events/canvasEventEmitter.ts:1-10]()  

---

This comprehensive architecture, implemented across the Electron main process and the React renderer, balances robustness in persistence, fluidity in user interaction, schema evolution support, and ensures graceful recovery during unexpected crashes or power losses.

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/win-gate.yml
- .github/workflows/win-invalid-state-probe.yml
- CHANGELOG.md
- README.md
- README.zh-CN.md
- docs/plan/2026-08-24-electron-31-to-43-upgrade.md
- docs/plan/2026-08-24-local-protocol-stream-ownership.md
- docs/release-notes/v0.22.1.md
- docs/release-notes/v0.23.0.md
- docs/release-notes/v0.23.1.md
- docs/superpowers/plans/2026-08-27-electron-install-identity.md
- docs/superpowers/plans/2026-08-27-marketing-github-hero.md
- docs/superpowers/specs/2026-08-27-electron-install-identity-design.md
- docs/superpowers/specs/2026-08-27-marketing-github-hero-design.md
- electron/capabilityCore/__fixtures__/published-receipts/v0.23.1.json
- electron/shared/releaseNotesDigest.test.ts
- electron/shared/releaseNotesDigest.ts
- marketing/en/index.html
- marketing/en/quickstart.html
- marketing/index.html
- marketing/quickstart.html
- package.json
- pnpm-lock.yaml
- scripts/check-electron-install.mjs
- scripts/dev-electron.mjs
- scripts/electron-install-identity.mjs
- scripts/electron-install-identity.node-test.mjs
- scripts/ensure-electron-signature.mjs
- scripts/install-electron-runtime.mjs
- scripts/local-protocol-abort-stress.mjs
- scripts/marketing/client.mjs
- scripts/marketing/content.mjs
- scripts/marketing/styles.mjs
- scripts/marketing/template.mjs
- scripts/notification-signing-spike.mjs
- scripts/start-electron.mjs
- tests/ux/marketing-home.static.mjs
- tests/ux/marketing-home.visual.mjs

</details>



The Auto-Update System in Nomi is built on top of the `electron-updater` library, designed to provide a controlled, user-consented application update lifecycle. It manages update checks, downloads updates on demand, and installs them either automatically or via manual user actions depending on platform-specific constraints.

This system is optimized to avoid intrusive background updates, instead making update decisions explicit and transparent to the user. It exposes a React hook (`useUpdater`) to drive UI state and interaction, maintaining synchronization with the Electron Main process through IPC.

---

## Update Lifecycle & UpdaterPhase State Machine

The core state machine managing update progression is defined as `UpdaterPhase` and tracked within the `useUpdater` React hook in the renderer. This hook maintains the update flow and synchronizes UI with the Electron main process events.

### UpdaterPhase States

- **idle**: Initial state, or no update activity in progress.
- **checking**: The system is querying the GitHub Releases provider to determine if a newer version is available.
- **available**: A new update is found, and release notes are available for display.
- **up-to-date**: Current version matches the latest release; no update needed.
- **downloading**: The update package is being downloaded; progress percentage is provided.
- **downloaded**: The update has been fully downloaded and ready to install.
- **error**: An error occurred during update checking, downloading, or installation.

Transitions among these states happen through IPC event messages sent from the Electron Main process to the renderer.

### React Hook: `useUpdater`

- This hook centralizes update logic on the UI side.
- It exposes the current `phase`, any `releaseNotes`, and a `progress` object.
- It provides user-facing functions to `checkForUpdates`, `downloadUpdate`, and `installUpdate`.
- It listens to `nomi:update:event` IPC events to update its state throughout the update lifecycle.

The hook also exposes the platform-specific flag `canAutoInstall`, determining if in-place update installation is possible. This boolean is crucial for deciding the install UI and behavior.

### Update Lifecycle Flow

1. User triggers **check for updates** via UI.
2. Hook invokes `ipcRenderer.invoke('nomi:update:check')`.
3. The Electron main process calls `autoUpdater.checkForUpdates()` and listens to events from `electron-updater`.
4. Depending on the event:
   - `update-available`: sent to renderer with release notes; phase → `available`.
   - `update-not-available`: phase → `up-to-date`.
   - `error`: phase → `error`.
5. User may trigger **download update**, which invokes `autoUpdater.downloadUpdate()`.
6. Download progress is relayed via events; phase → `downloading` with progress.
7. Once download completes, phase → `downloaded`.
8. User triggers **install update** which calls `autoUpdater.quitAndInstall()` to restart and apply update.
9. If `canAutoInstall` is false (macOS unsigned builds), the install triggers a URL open on the GitHub release page instead.

---

## Electron Main Process Implementation

### Core File: `electron/update/autoUpdater.ts`

- Configures the `autoUpdater` with:
  - `autoDownload = false` to require explicit user download.
  - `autoInstallOnAppQuit = false` to prevent auto-install upon app quit.
  - `logger = null` to avoid conflicts with crash reporting.

- Detects platform early:
  - On **macOS** (`process.platform === 'darwin'`), sets `CAN_AUTO_INSTALL = false`.
  - On **Windows** (`process.platform === 'win32'`), sets `CAN_AUTO_INSTALL = true`.

- Registers IPC channels:
  - `nomi:update:check` → triggers `autoUpdater.checkForUpdates()`.
  - `nomi:update:download` → triggers `autoUpdater.downloadUpdate()`.
  - `nomi:update:install` → triggers `autoUpdater.quitAndInstall()`.
  - `nomi:update:open-release` → opens GitHub release page in default browser (fallback for unsigned macOS builds).

- Listens to `electron-updater` lifecycle events and forwards them to renderer via IPC channel `nomi:update:event` with event types like `checking-for-update`, `update-available`, `update-not-available`, `download-progress`, etc.

---

## Platform-Specific `canAutoInstall` Logic for macOS Unsigned Builds

macOS builds are unsigned and not notarized, which disables Squirrel.Mac's ability to perform automatic in-place update installations. To avoid user confusion and failed installations:

- The flag `CAN_AUTO_INSTALL` is `false` on macOS unsigned builds.
- Instead of offering an "Install Update" button, the UI shows a "Open Release Page" button.
- On clicking, it opens the GitHub Releases page for the user to manually download and install the update.

Windows builds use NSIS and support automatic in-place installs, so `CAN_AUTO_INSTALL` is `true` allowing standard quit & install.

---

## Release Notes Digest

Release notes for available updates are fetched from the GitHub Releases provider as part of the update check.

- The release notes are parsed and exposed to the UI via the `useUpdater` hook, enabling an in-app display of change logs when an update is available.
- The `releaseNotesDigest` code handles converting the markdown release notes into display-ready content.
- This digest is included in the `available` update event sent to the renderer.

---

## React Hook: useUpdater

Located in `src/ui/app-shell/useUpdater.ts`, `useUpdater` is the bridge between UI update controls and the Electron Main process.

- Maintains `state` with `UpdaterPhase`, `ReleaseNotesDigest`, and `progress`.
- Handles invoking IPC calls to trigger update operations.
- Subscribes to IPC event `nomi:update:event` to receive update state changes.
- Exposes friendly API to callers:
  - `checkForUpdates()`
  - `downloadUpdate()`
  - `installUpdate()`
  - `openReleasePage()` (for macOS unsigned)

The hook centralizes all async flow, error management, and phase transitions for update interaction.

---

## Auto-Update System Summary Mermaid Diagrams

### 1. Updater State Machine and IPC Bridge

```mermaid
graph TD
    subgraph "Renderer Process (React)"
        useUpdater["useUpdater.ts (React Hook)"]
        States["UpdaterPhase State Machine"]
        UI["Update Modal / NomiAppBar"]
    end

    subgraph "Main Process (Electron)"
        AU["autoUpdater.ts"]
        EU["electron-updater (Library)"]
        GH["GitHub Releases Provider"]
    end

    UI -->|User triggers check| useUpdater
    useUpdater -->|ipcRenderer.invoke('nomi:update:check')| AU
    AU -->|autoUpdater.checkForUpdates()| EU
    EU -->|fetch releases| GH

    EU -->|update-available| AU
    AU -->|IPC: 'nomi:update:event' {type: 'available', notes}| useUpdater
    useUpdater --> States
    States --> UI

    UI -->|User triggers download| useUpdater
    useUpdater -->|ipcRenderer.invoke('nomi:update:download')| AU
    AU -->|autoUpdater.downloadUpdate()| EU

    EU -->|download-progress| AU
    AU -->|IPC: 'nomi:update:event' {type: 'progress', percent}| useUpdater
    useUpdater --> States
    States --> UI

    UI -->|User triggers install| useUpdater
    useUpdater -->|ipcRenderer.invoke('nomi:update:install')| AU
    AU -->|autoUpdater.quitAndInstall()| ElectronApp["Restart App"]
```

---

### 2. Platform-Specific Installation Flow for macOS Unsigned Builds

```mermaid
graph TD
    subgraph "Electron Main Process"
        Platform["process.platform"]
        CAN_INSTALL["CAN_AUTO_INSTALL"]
    end

    subgraph "Renderer UI Logic"
        UpdateDialog["Update Dialog"]
        InstallButton["Install & Restart Button"]
        BrowserButton["Open Release Page Button"]
    end

    Platform -- "win32" --> CAN_INSTALL[true]
    Platform -- "darwin (macOS unsigned)" --> CAN_INSTALL[false]

    CAN_INSTALL -->|true| InstallButton
    CAN_INSTALL -->|false| BrowserButton

    InstallButton -->|IPC: 'nomi:update:install'| autoUpdaterQuitInstall["autoUpdater.quitAndInstall()"]
    BrowserButton -->|IPC: 'nomi:update:open-release'| shellOpenRelease["shell.openExternal(GitHub Release URL)"]
```

---

## Summary Table of IPC Channels & Main Functions

| IPC Channel / Method        | Purpose                             | Main Process Handler / Calls                 |
| ---------------------------| ----------------------------------| --------------------------------------------|
| `nomi:update:check`        | Start update check                 | `autoUpdater.checkForUpdates()` [autoUpdater.ts:94-107]() |
| `nomi:update:download`     | Start download of update package  | `autoUpdater.downloadUpdate()` [autoUpdater.ts:109-117]() |
| `nomi:update:install`      | Install downloaded update          | `autoUpdater.quitAndInstall()` [autoUpdater.ts:119-129]() |
| `nomi:update:open-release` | Open release page in browser (macOS unsigned) | `shell.openExternal(RELEASE_PAGE_URL)` [autoUpdater.ts:84-92]() |
| `nomi:update:event`        | Emit update lifecycle events       | Forward from `electron-updater` events [autoUpdater.ts:27-31]() |

---

## Configuration Notes

- **autoDownload** is set to `false` to avoid automatic background downloads.
- **autoInstallOnAppQuit** is set to `false` to prevent unexpected update installs on app exit.
- **electron-updater logging** is disabled (`logger = null`) to keep the crash reporter clean.
- These settings prioritize user awareness and control over the update process.

---

## Sources

- [electron/update/autoUpdater.ts:8-31]()
- [electron/update/autoUpdater.ts:56-74]()
- [electron/update/autoUpdater.ts:84-92]()
- [electron/update/autoUpdater.ts:94-129]()
- [src/ui/app-shell/useUpdater.ts]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-08-28-persisted-localized-display-strings.root-cause.json
- docs/fixes/2026-08-29-shot-verification-reason-locale.root-cause.json
- docs/fixes/2026-09-05-shot-verify-card-mount.root-cause.json
- docs/fixes/2026-09-09-model-unresolvable-query.root-cause.json
- docs/fixes/2026-09-09-query-op-empty-success.root-cause.json
- docs/plan/2026-08-11-unrecognized-task-status-root-fix.md
- electron/desktopLocale.ts
- electron/i18n.ts
- electron/promptLibrary/userPromptStore.test.ts
- electron/promptLibrary/userPromptStore.ts
- electron/shared/taskStatus.ts
- electron/tasks/modelUnresolvableQuery.test.ts
- electron/tasks/queryOpEmptySuccess.test.ts
- electron/tasks/responseParsing.test.ts
- electron/tasks/responseParsing.ts
- electron/tasks/taskResultQuery.ts
- electron/tasks/unrecognizedTaskStatus.test.ts
- electron/tasks/unrecognizedTaskStatusQuery.test.ts
- scripts/check-i18n-key-parity.ts
- scripts/check-i18n-visible-text.mjs
- src/i18n/locales/libraries.ts
- src/workbench/api/taskApi.terminalOnly.test.ts
- src/workbench/api/taskApi.ts
- src/workbench/generationCanvas/agent/gatherShotVerifyInputs.test.ts
- src/workbench/generationCanvas/agent/shotVerify.test.ts
- src/workbench/generationCanvas/agent/shotVerify.ts
- src/workbench/generationCanvas/agent/shotVerifyRunner.test.ts
- src/workbench/generationCanvas/agent/shotVerifyRunner.ts
- src/workbench/generationCanvas/agent/shotVerifyStore.test.ts
- src/workbench/generationCanvas/agent/shotVerifyStore.ts
- src/workbench/generationCanvas/model/canvasFrameBounds.test.ts
- src/workbench/generationCanvas/model/canvasFrameBounds.ts
- src/workbench/generationCanvas/model/frameTimelinePlan.test.ts
- src/workbench/generationCanvas/model/frameTimelinePlan.ts
- src/workbench/generationCanvas/model/generationCanvasSchema.ts
- src/workbench/generationCanvas/model/generationCanvasTypes.ts
- src/workbench/generationCanvas/runner/catalogTaskResultParse.ts
- src/workbench/promptLibrary/PromptCard.tsx
- src/workbench/promptLibrary/PromptLibraryPanel.tsx
- src/workbench/promptLibrary/PromptPreviewOverlay.tsx
- src/workbench/promptLibrary/UserPromptCard.tsx

</details>



This page documents the internationalization (i18n) subsystem within the Nomi codebase, focusing on how locale catalog data, main-process strings, a dynamic key prefix registry, and rigorous CI gates work cohesively to provide robust, type-safe, and consistent language localization across both the Electron main process and the React renderer layers. This coverage includes architecture, key modules, data flows, and mechanisms ensuring no visible hardcoded text slips into production UI.

---

## 1. Overview and Scope

Nomi's i18n system spans multiple layers:

- **Locale catalogs** stored as structured JSON-like objects under `src/i18n/locales/`
- **Electron main-process i18n interface** in `electron/i18n.ts` which serves as a centralized IPC handler and façade for desktop locale management and strings
- **Dynamic key prefix registry** supporting fine-grained translation key namespaces and enabling enforcement of i18n key use rather than raw visible text
- **CI gates** implemented as Node.js scripts within `/scripts` that scan the codebase for untranslated text, enforce parity between locale catalogs, and forbid hardcoded visible text anywhere in the code

Together, these ensure the entire desktop app — including main process dialogs, error messages, UI components rendered in React, and underlying workflow strings — are fully localized and rigorously checked.

---

## 2. Locale Catalogs (src/i18n/locales)

Locale catalogs define the human-readable strings structured by feature domain (e.g., "libraries", "prompt", "skill", "workflow"). They are defined in the `src/i18n/locales` directory, with separate files for different language locales, for example:

- `src/i18n/locales/libraries.ts`
- Corresponding English and Chinese literal objects (`enLibraries` and `zhLibraries`) offer a curated set of translation mappings.

These catalogs follow a nested object structure where:
- Keys are semantic identifiers (e.g., `gallery`, `prompt`, etc.)
- Values are the actual translation strings, often including template placeholders like `{{name}}` or `{{count}}`.

```ts
// Example excerpt from zhLibraries.gallery:
gallery: {
  groupCount: '{{name}} · {{count}} 项',
  all: '全部',
  skill: '技能',
  prompt: '提示词',
  // ...
}
```

TypeScript types such as `TranslationShape<T>` recursively enforce structural consistency between entries in the `zh` and `en` locales, aiding tooling and compile-time safety.

These catalogs are consumed at runtime by i18n libraries such as `react-i18next` in the renderer processes to render localized UI labels, tooltips, button captions, etc.

**Sources:**  
[src/i18n/locales/libraries.ts:1-207]()

---

## 3. Electron Main-Process i18n Interface (electron/i18n.ts)

The main process i18n code provides a centralized API surface for managing the desktop locale and main-process-visible strings, isolated from the renderer layer and preventing electron module conflicts with libraries required for the locale normalization and string catalog logic.

### Key Details

- i18n logic for locale normalization and storage lives in `electron/desktopLocale.ts` but is imported and re-exported from `electron/i18n.ts` to maintain a stable public interface.
- The text catalogs and string lookup functions live in `electron/desktopStrings.ts`; similarly imported and re-exported.
- The main process registers two IPC listeners via `ipcMain` to handle locale operations:

  - `nomi:i18n:set-locale`: Renderer sends a locale string to update the app's locale. The main process calls `setDesktopLocale` and attempts to write the persisted locale setting via `writePersistedLocale`. Errors during persistence do not prevent the locale from applying for the session.
  - `nomi:i18n:get-system-locale`: Renderer requests the system's OS locale. The main process responds synchronously with `app.getLocale()` wrapped in a try/catch structure.

```ts
export function registerI18nIpc(): void {
  ipcMain.on("nomi:i18n:set-locale", (_event, locale: unknown) => {
    setDesktopLocale(locale)
    try {
      writePersistedLocale(getSettingsRoot(), getDesktopLocale())
    } catch {
      // Non-fatal on persistence failure
    }
  });
  ipcMain.on("nomi:i18n:get-system-locale", (event) => {
    try {
      event.returnValue = { ok: true, value: app.getLocale() };
    } catch (error) {
      event.returnValue = { ok: false, error: error instanceof Error ? error.message : String(error) };
    }
  });
}
```

This design keeps main-process visible text consistent with the renderer locale and enables native UI components (dialogs, menus) to reflect language changes.

**Sources:**  
[electron/i18n.ts:1-41]()

---

## 4. Dynamic Key Prefix Registry and Text Translation

Nomi manages translation keys using a dynamic prefix registry ensuring that keys used in the code map exactly onto those declared in locale catalogs and are accessed through a consistent interface.

- Translation keys are **semantic identifiers** that map to actual strings in catalogs.
- This registry allows:
  - Enforcing that only declared keys are used in UI code, not raw strings.
  - Prevention of visible Chinese (or any language) hardcoded literals in the codebase, thus enforcing full i18n coverage.
- The function `desktopT` (from `electron/desktopStrings.ts`) is the canonical lookup function for main process strings, taking a key and optional variables, returning localized text.
- In renderer React components, this is supplemented with `useTranslation()` hooks from `react-i18next`.

This approach decouples code from fixed literals and ensures translatability and consistency.

---

## 5. Continuous Integration (CI) Validation Gates for i18n Coverage

Nomi has implemented strong validation in the CI pipeline to ensure translation consistency and prevent leakage of untranslated text.

### Key Gates

1. **I18n Key Parity Check**  
   - A script `scripts/check-i18n-key-parity.ts` checks that all translation keys present in the various locale catalogs (e.g., English and Chinese) are in parity.
   - It enforces that new keys are added to all locales and removed uniformly.

2. **Visible Text Hardcoding Scan**  
   - `scripts/check-i18n-visible-text.mjs` is a Node.js scanner that traverses the source tree looking for any visible user-facing text literals hardcoded in source files.
   - It uses discriminators such as property name sets (`VISIBLE_ATTRIBUTES`, `DIALOG_PROPERTIES`) and known excluded paths/files to avoid false positives.
   - It flags hardcoded strings used in UI text properties, alerting engineers to replace them with translation keys.
   - The scan produces a **baseline snapshot** (`scripts/i18n-electron-baseline.json`) upon initial enforcement to avoid overwhelming failures on legacy text.
   - Over time, the baseline shrinks as hardcoded messages are replaced by localized strings.

---

## 6. Data Flow Diagram: Locale Catalogs to Runtime Localization

```mermaid
flowchart TD
  subgraph Locale Catalogs
    ZH[ZH Locale JSON Objects - src/i18n/locales/zh*]
    EN[EN Locale JSON Objects - src/i18n/locales/en*]
  end

  subgraph String Lookup
    DesktopStrings["desktopStrings.ts\n(contains desktopT function)"]
    ReactI18n["react-i18next\nuseTranslation() in renderer"]
  end

  subgraph Runtime
    MainProcess["Electron Main Process\n- electron/i18n.ts\n- ipcMain handlers"]
    Renderer["React Renderer Process\n- uses i18next hooks"]
  end

  ZH --> DesktopStrings
  EN --> DesktopStrings
  DesktopStrings --> MainProcess
  DesktopStrings --> Renderer

  Renderer -- uses --> ReactI18n

  MainProcess -- sends locale updates via IPC --> Renderer
  Renderer -- requests system locale --> MainProcess
```

This diagram traces the path from the raw locale catalogs to runtime usage in both main and renderer processes, illustrating the reuse of catalog data and string lookup functions.

**Sources:**  
[src/i18n/locales/libraries.ts:1-207]()  
[electron/i18n.ts:1-41]()  

---

## 7. Data Flow Diagram: CI Process Enforcing i18n Coverage

```mermaid
flowchart LR
  Developer["Developer Pushes Code"] -->|PR Opens| CIChecks["CI Pipeline Runs"]
  subgraph CI Pipeline
    CheckParity["check-i18n-key-parity.ts\nEnsure locale key parity"]
    CheckText["check-i18n-visible-text.mjs\nScan for hardcoded visible text"]
  end

  CIChecks --> CheckParity
  CIChecks --> CheckText
  
  CheckParity -->|Pass| Merge["PR merges"]
  CheckParity -->|Fail| Block["Blocks PR\nRequires fixes"]
  
  CheckText -->|Pass| Merge
  CheckText -->|Fail| Block

  Block -.-> Developer
```

This diagram shows how CI gate scripts run automatically on PRs to prevent unlocalized text and enforce catalog consistency, feeding back to developers on failures.

**Sources:**  
[scripts/check-i18n-visible-text.mjs:1-148]() (partial)  
(scripts/check-i18n-key-parity.ts: not shown fully but mentioned)

---

## 8. Exported Types & Integration in Task Handling

While primarily focused on string localization, the i18n system also integrates with domain-level abstractions.

- For example, in task APIs and generation result parsing (`src/workbench/api/taskApi.ts`, `src/workbench/generationCanvas/runner/catalogTaskResultParse.ts`), translation keys are used for error message localization.
- The Electron main process uses `desktopT` to localize error strings that propagate back into UI components.
- This ensures that even dynamic runtime messages like generation task errors or statuses have proper localized string support, not hardcoded literals.

**Sources (for context):**  
[src/workbench/api/taskApi.ts:1-196]()  
[src/workbench/generationCanvas/runner/catalogTaskResultParse.ts:1-161]()

---

## 9. Summary

Nomi's internationalization is a layered system built for:

- **Comprehensive locale management:** Centralized catalogs with consistent keys and fallback
- **Seamless runtime integration:** IPC bridge maintaining sync between main process native UI and renderer i18n
- **Compile-time and CI validation:** Automated checks to enforce use of translation keys and prevent visible-text hardcoding leaks
- **Robust toolset:** Typed translation keys, dynamic key prefix registry, and scoped locales

Through this system, Nomi achieves scalable, maintainable multilingual support crucial for its desktop app environment.

---

# Appendix: Key Files and Components

| Component                           | Path                              | Role                              |
|-----------------------------------|----------------------------------|----------------------------------|
| Electron main-process i18n facade  | `electron/i18n.ts`                | IPC registration and locale sync |
| Locale catalogs (en/zh)             | `src/i18n/locales/libraries.ts`  | Typed translation resources       |
| Visible text scanner in CI          | `scripts/check-i18n-visible-text.mjs` | Scan for hardcoded user text    |
| Translation key parity checker      | `scripts/check-i18n-key-parity.ts` | Ensure locale catalog consistency|
| Runtime string lookup function      | `electron/desktopStrings.ts`     | `desktopT` translation function  |

---

# References

- `electron/i18n.ts` lines 1-41  
- `src/i18n/locales/libraries.ts` lines 1-207  
- `scripts/check-i18n-visible-text.mjs` lines 1-148  
- Related task API and generationCanvas parsing files for localized error integration  

---

This completes the detailed technical overview of the Nomi i18n subsystem covering data, implementation, and operational enforcement.

---

# Page: Workbench UI Shell

# Workbench UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dependency-cruiser.mjs
- docs/audit/2026-09-22-i18n-layer-structure.md
- docs/engineering/direction-checks/2026-10-11-node-delete-timeline-cascade.md
- docs/engineering/direction-checks/2026-10-12-shell-drawer-covers-editor.md
- docs/fixes/2026-10-05-storyboard-table-structure.root-cause.json
- docs/fixes/2026-10-11-node-delete-undo-timeline-clips.root-cause.json
- docs/plan/2026-08-25-f16-hosting-consent-dialog.md
- docs/plan/2026-09-22-deconstruction-node-terminal-state.md
- docs/plan/2026-10-05-storyboard-table-structure.md
- docs/plan/2026-10-06-anchored-popover-focus-direction-check.md
- docs/research/2026-09-22-deconstruction-terminal-state/prior-art.md
- scripts/_test-temp.mjs
- scripts/boundaries-baseline.json
- scripts/check-boundaries.mjs
- src/design/AnchoredPopover.tsx
- src/design/NomiStepper.test.ts
- src/design/anchoredPopoverPlacement.test.ts
- src/design/anchoredPopoverPlacement.ts
- src/design/confirmDialog.tsx
- src/design/confirmDialogStore.ts
- src/design/index.ts
- src/design/portalLayer.structure.test.ts
- src/design/useOverlayEscape.ts
- src/i18n/locales/creationAi.ts
- src/i18n/locales/timelineEditor.ts
- src/ui/app-shell/shell/ShellRail.tsx
- src/ui/onboarding/ModelCatalogNotices.tsx
- src/workbench/assets/AssetPickerPopover.tsx
- src/workbench/creation/storyboard/storyboardDeleteUndoClips.test.ts
- src/workbench/generationCanvas/components/canvasStageDrop.test.ts
- src/workbench/generationCanvas/nodes/shotTable/deconstructionLifecycle.ts
- src/workbench/generationCanvas/nodes/shotTable/deconstructionTerminalState.test.ts
- src/workbench/generationCanvas/nodes/shotTable/factBridge.test.ts
- src/workbench/generationCanvas/store/canvasTimelineBridge.ts
- src/workbench/library/ProjectSyncBadge.test.ts
- src/workbench/library/ProjectSyncBadge.tsx
- src/workbench/timeline/TimelineClip.tsx
- src/workbench/timeline/TimelinePanel.tsx
- src/workbench/timeline/TimelineSecondaryAddRow.tsx
- src/workbench/timeline/TimelineShortcutsDialog.tsx
- src/workbench/timeline/TimelineTextTrack.tsx
- src/workbench/timeline/TimelineTrack.tsx
- src/workbench/timeline/addAssetToTimeline.test.ts
- src/workbench/timeline/addAssetToTimeline.ts
- src/workbench/timeline/timelineEdit.test.ts
- src/workbench/timeline/timelineEdit.ts
- src/workbench/timeline/timelineGroupEdit.test.ts
- src/workbench/workbenchStore.ts
- src/workbench/workbenchStoreLifetime.ts
- tests/ux/audio-timeline.walk.mjs
- tests/ux/canvas-three-gestures.walk.mjs
- tests/ux/composer-long-prompt.walk.mjs
- tests/ux/core-a-creation-plans.e2e.mjs
- tests/ux/creation-sidebar-multi-doc.walk.mjs
- tests/ux/deconstruction-interrupted-recovery.walk.mjs
- tests/ux/design-lab/__baselines__/shot-table/shot-table-deconstructing.png
- tests/ux/library-sync-badge.walk.mjs
- tests/ux/node-wheel-scroll-not-canvas-zoom.walk.mjs
- tests/ux/shell-redesign.walk.mjs
- tests/ux/spend-confirm-a11y.walk.mjs
- tests/ux/storyboard-table-structure.walk.mjs
- tests/ux/windows-freeze-sweep.walk.mjs

</details>



The **Workbench UI Shell** is the primary React-based container for the Nomi desktop experience. It provides the layout, navigation, and state management required to orchestrate the transition between high-level script writing, node-based visual generation, and final video previewing.

## Workbench Layout & Navigation

The workbench is organized into three primary "Workspaces" (Creation, Generation, and Preview) managed by the `WorkbenchShell` [src/workbench/WorkbenchShell.tsx:123-124](). It utilizes a grid-based layout that includes a top navigation bar (`NomiAppBar`) and a dynamic body area that swaps content based on the active `WorkspaceMode` [src/workbench/WorkbenchShell.tsx:166-182]().

### Workspace Modes
The application defines three distinct modes of operation [src/workbench/workbenchStore.ts:77-79]():
1.  **Creation**: A text-focused environment for scriptwriting and storyboard planning.
2.  **Generation**: A node-based visual canvas for AI asset generation.
3.  **Preview**: A timeline-centric view for assembling and reviewing the final output.

### Lazy Loading & Mounting
To optimize performance, workspaces are lazily loaded using `lazyWithChunkBoundary` [src/workbench/WorkbenchShell.tsx:16-24](). Once a workspace is visited, it remains mounted in the DOM (hidden via the `hidden` attribute) to preserve transient UI state while switching tabs [src/workbench/WorkbenchShell.tsx:129-154]().

### High-Level Component Structure
The following diagram illustrates how the React components bridge the gap between the UI layout and the underlying state/IPC logic.

**Workbench Shell Composition**
```mermaid
graph TD
    subgraph "UI Shell (Renderer Space)"
        WS["WorkbenchShell [src/workbench/WorkbenchShell.tsx]"]
        NAB["NomiAppBar [src/ui/app-shell/NomiAppBar.tsx]"]
        PES["ProjectExplorerSidebar [src/workbench/explorer/ProjectExplorerSidebar.tsx]"]
        WStore["workbenchStore (Zustand) [src/workbench/workbenchStore.ts]"]
    end

    subgraph "Workspaces (Lazy Loaded)"
        CW["CreationWorkspace"]
        GW["GenerationWorkspace"]
        PW["PreviewWorkspace"]
    end

    subgraph "Persistence & IPC (Main Process Space)"
        DB["DesktopBridge [src/desktop/bridge.ts]"]
        PR["ProjectRepository [electron/projects/repository.ts]"]
    end

    WS --> NAB
    WS --> PES
    WS --> CW
    WS --> GW
    WS --> PW
    
    NAB -- "setWorkspaceMode" --> WStore
    WStore -- "IPC: saveProject" --> DB
    DB --> PR
```
Sources: [src/workbench/WorkbenchShell.tsx:123-210](), [src/workbench/workbenchStore.ts:78-148](), [src/ui/app-shell/NomiAppBar.tsx:58-67](), [src/desktop/bridge.ts:97-106]().

## State Management (`workbenchStore`)

The `workbenchStore` is a global Zustand store that acts as the "Single Source of Truth" for the active project's UI state [src/workbench/workbenchStore.ts:78-140]().

*   **Workspace State**: Tracks `workspaceMode`, `sidebarCollapsed`, and `assistantWidth` [src/workbench/workbenchStore.ts:80-88]().
*   **Project Context**: Manages the `workbenchDocument`, `categories`, and active category IDs [src/workbench/workbenchStore.ts:83-86]().
*   **Timeline Undo/Redo**: Maintains a non-persistent stack for timeline edits, limited to 30 entries [src/workbench/workbenchStore.ts:69-74]().
*   **Session Buckets**: Uses `createConversationBuckets` to isolate non-persisted AI chat state (drafts, attachments, errors) per project to prevent "crosstalk" when switching projects [src/workbench/workbenchStore.ts:44-48]().

Sources: [src/workbench/workbenchStore.ts:1-171]().

## Design System & Theming
Nomi uses a token-only design system based on **OKLCH** color values and Tailwind CSS. The system supports a "Darkness Autonomy" mode where the UI can switch between light and dark themes by swapping CSS variable sets defined in `tailwind.config.ts` [tailwind.config.ts:7-143](). Shared primitive components like `NomiSelect` [src/design/NomiSelect.tsx]() and `AnchoredPopover` [src/design/AnchoredPopover.tsx]() are also part of this system.

For details, see [Design System & Theming](#3.1).

## Creation Workspace
The **Creation Workspace** is the starting point for most projects. It features the `WorkbenchEditor` (based on Tiptap) for scriptwriting and the `CreationAiPanel` for interacting with the "Director" persona to generate storyboard plans [src/workbench/NomiStudioApp.tsx:50-55]().

For details, see [Creation Workspace (Script Editor)](#3.2).

## Project Library & Onboarding
The `ProjectLibraryPage` serves as the application's entry point, allowing users to manage local projects, open external folders, or start the "Journey Tour" demo [src/workbench/library/ProjectLibraryPage.tsx:57-155](). It includes a model-connection wizard to ensure users have configured an LLM before starting.

For details, see [Project Library & Onboarding](#3.3).

## Data Flow: From UI to Disk

The following diagram bridges the "Natural Language" intent of saving a project to the specific code entities that handle the operation.

**Project Persistence Pipeline**
```mermaid
sequenceDiagram
    participant UI as WorkbenchShell [src/workbench/WorkbenchShell.tsx]
    participant Store as workbenchStore [src/workbench/workbenchStore.ts]
    participant Bridge as nomiDesktop.projects [electron/preload.ts]
    participant Main as Runtime [electron/runtime.ts]

    UI->>Store: setWorkbenchDocument(doc)
    Store->>Store: persistRevision++
    Note over Store: Subscriber triggers save
    Store->>Bridge: save(projectId, record)
    Bridge->>Main: saveProject(projectId, record) [electron/runtime.ts:33]
    Main->>Main: sanitizeName & fs.writeFileSync
```
Sources: [src/workbench/workbenchStore.ts:79-150](), [electron/preload.ts:27-27](), [electron/runtime.ts:33-36]().

---

# Page: Design System & Theming

# Design System & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-22-i18n-layer-structure.md
- docs/design/nomi-design-system.md
- docs/engineering/direction-checks/2026-10-12-shell-drawer-covers-editor.md
- docs/fixes/2026-09-01-creation-prosemirror-single-instance.root-cause.json
- docs/fixes/2026-09-06-color-mix-oklch-transparent-hue-none.root-cause.json
- docs/fixes/2026-10-05-storyboard-table-structure.root-cause.json
- docs/plan/2026-07-20-i18n-foundation.md
- docs/plan/2026-08-25-f16-hosting-consent-dialog.md
- docs/plan/2026-09-22-deconstruction-node-terminal-state.md
- docs/plan/2026-10-05-storyboard-table-structure.md
- docs/plan/2026-10-06-anchored-popover-focus-direction-check.md
- docs/research/2026-09-22-deconstruction-terminal-state/prior-art.md
- scripts/_test-temp.mjs
- scripts/check-design-tokens.mjs
- scripts/colorMixHue.test.mjs
- scripts/lib/colorMixHue.mjs
- scripts/viteOptimizeDeps.test.mjs
- src/NomiAppProviders.tsx
- src/design/AnchoredPopover.tsx
- src/design/NomiStepper.test.ts
- src/design/anchoredPopoverPlacement.test.ts
- src/design/anchoredPopoverPlacement.ts
- src/design/confirmDialog.tsx
- src/design/confirmDialogStore.ts
- src/design/index.ts
- src/design/portalLayer.structure.test.ts
- src/design/useOverlayEscape.ts
- src/dev/optimizeDepsEntry.ts
- src/devlab/uiShellLab.tsx
- src/i18n/locales/videoDepth.ts
- src/main.tsx
- src/styles/index.css
- src/theme/NomiColorSchemeProvider.tsx
- src/theme/colorScheme.ts
- src/theme/nomi-tokens.css
- src/ui/app-shell/shell/ShellRail.tsx
- src/ui/onboarding/ModelCatalogNotices.tsx
- src/ui/theme/ThemeToggleButton.tsx
- src/vendor/tablerIcons.ts
- src/workbench/assets/AssetPickerPopover.tsx
- src/workbench/generationCanvas/components/CanvasToolbar.tsx
- src/workbench/generationCanvas/components/canvasToolbarModel.test.ts
- src/workbench/generationCanvas/components/canvasToolbarModel.ts
- src/workbench/generationCanvas/nodes/registry.ts
- src/workbench/generationCanvas/nodes/renderRegistry.tsx
- src/workbench/generationCanvas/nodes/shotTable/deconstructionLifecycle.ts
- src/workbench/generationCanvas/nodes/shotTable/deconstructionTerminalState.test.ts
- src/workbench/generationCanvas/nodes/shotTable/factBridge.test.ts
- src/workbench/generationCanvas/videoDepth/videoDepthNodeModel.test.ts
- src/workbench/generationCanvas/videoDepth/videoDepthNodeModel.ts
- src/workbench/library/ProjectSyncBadge.test.ts
- src/workbench/library/ProjectSyncBadge.tsx
- src/workbench/timeline/TimelineShortcutsDialog.tsx
- src/workbench/workbench.css
- tailwind.config.ts
- tests/ux/canvas-three-gestures.walk.mjs
- tests/ux/composer-long-prompt.walk.mjs
- tests/ux/core-a-creation-plans.e2e.mjs
- tests/ux/creation-editor-mount.walk.mjs
- tests/ux/creation-sidebar-multi-doc.walk.mjs
- tests/ux/deconstruction-interrupted-recovery.walk.mjs
- tests/ux/design-lab/__baselines__/shot-table/shot-table-deconstructing.png
- tests/ux/library-sync-badge.walk.mjs
- tests/ux/node-wheel-scroll-not-canvas-zoom.walk.mjs
- tests/ux/shell-redesign.walk.mjs
- tests/ux/spend-confirm-a11y.walk.mjs
- tests/ux/storyboard-table-structure.walk.mjs
- tests/ux/windows-freeze-sweep.walk.mjs
- vite.config.ts

</details>



Nomi utilizes a **token-only design system** built on Tailwind CSS 3 and OKLCH color spaces. The system is designed for high-density AI workflows, featuring a warm neutral base with a cool blue-violet accent. It supports a fully autonomous Dark/Light mode system that transitions based on local time or user preference.

## Core Pillars & Token Architecture

The design system is structured into three layers of abstraction to ensure consistency across the workbench while allowing for semantic overrides.

| Layer | Source File | Purpose |
| :--- | :--- | :--- |
| **Runtime Truth Source** | `tailwind.config.ts` (`workbenchBasePlugin` `addBase`) | Defines the actual CSS variables (`--nomi-*`, `--workbench-*`) that are rendered in the browser. This is the primary place to add or modify tokens. [docs/design/nomi-design-system.md:59]() |
| **Specification Mirror** | `src/theme/nomi-tokens.css` | A mirror of the runtime truth source, used for static mockups and CI validation. Changes here must be synchronized with `tailwind.config.ts`. [docs/design/nomi-design-system.md:60]() |
| **Utility (Tailwind)** | `tailwind.config.ts` (`theme.extend.colors`, `theme.extend.spacing`, etc.) | Exposes tokens as standard utility classes (`text-nomi-ink`, `bg-nomi-paper`, `p-3`, `rounded-nomi`). [docs/design/nomi-design-system.md:80-82]() |

### OKLCH & Ink Scale
Nomi uses the OKLCH color space for perceptual uniformity. The primary neutral axis is the **Ink Scale** (Hue 80, warm grey), ranging from `--nomi-ink` (darkest) to `--nomi-ink-05` (lightest) [tailwind.config.ts:65-71](). The accent color is a cool blue-violet (`oklch(0.55 0.13 250)`) used for primary actions and selection states [tailwind.config.ts:78]().

A critical aspect of color definition is the `tokenColor` utility function in `tailwind.config.ts`. This function wraps CSS variables with `color-mix(in oklab, var(${cssVar}) calc(<alpha-value> * 100%), transparent)` to enable Tailwind's transparency modifiers (e.g., `/85`). It explicitly uses `in oklab` to prevent hue shifts that can occur with `in oklch` for low-chroma colors, which previously caused soft accent colors to appear pink [tailwind.config.ts:9-28]().

### Geometric Tokens
Geometry (spacing, radius, shadows) is defined in `src/theme/nomiTheme.ts` and `tailwind.config.ts`.
- **Radius**: Standardized as `rounded-nomi` (10px), `rounded-nomi-sm` (6px), and `rounded-nomi-lg` (16px) [tailwind.config.ts:44-46]().
- **Typography**: Uses **Inter Variable** for UI and **Fraunces Variable** for display elements. These are self-hosted fonts imported in `src/main.tsx` [src/main.tsx:6-7](). Font sizes are tokenized (e.g., `text-micro`, `text-body`) [docs/design/nomi-design-system.md:76]().
- **Spacing**: Multiples of 4px are enforced (e.g., 4/8/12/16/24) [docs/design/nomi-design-system.md:37]().

**Sources:** [docs/design/nomi-design-system.md:53-64](), [tailwind.config.ts:9-28](), [tailwind.config.ts:65-71](), [tailwind.config.ts:78](), [src/main.tsx:6-7](), [docs/design/nomi-design-system.md:37](), [docs/design/nomi-design-system.md:76]().

---

## Darkness Autonomy (Dark/Light Mode)

Nomi implements "Darkness Autonomy," where the application automatically switches between light and dark themes based on the local hour, unless overridden by the user.

### Implementation Logic
1.  **Initial Scheme Determination**: `primeNomiColorScheme()` is called early in `src/main.tsx` to determine the initial color scheme. If a user preference is stored in `localStorage['nomi-color-scheme']`, it is used. Otherwise, it defaults to dark mode between 18:00 and 07:00 local time, and light mode otherwise [src/main.tsx:38](), [src/theme/colorScheme.ts:1-20]().
2.  **Application**: The `NomiColorSchemeProvider` wraps the app and applies the `data-mantine-color-scheme` attribute to the `<html>` element. This ensures the Tailwind base styles are applied correctly without a flash of unstyled content [src/main.tsx:61-65]().
3.  **Token Inversion**: The `tailwind.config.ts` uses the `addBase` plugin to redefine CSS variables for the dark theme when the `data-mantine-color-scheme="dark"` attribute is present on the root element [tailwind.config.ts:125-144](). This allows components to use the same CSS variables (`--nomi-bg`, `--nomi-ink`, etc.) and automatically adapt to the current theme.

### Data Flow: Color Scheme Resolution

Title: Color Scheme State Flow
```mermaid
graph TD
    subgraph "Initialization (src/main.tsx)"
        A["primeNomiColorScheme()"] --> B{"localStorage['nomi-color-scheme'] set?"}
        B -- "Yes" --> C["Use Stored Value"]
        B -- "No" --> D{"Current Time (18:00-07:00)?"}
        D -- "Yes" --> E["Set 'dark'"]
        D -- "No" --> F["Set 'light'"]
    end

    subgraph "Runtime (React Tree)"
        G["NomiColorSchemeProvider (src/theme/NomiColorSchemeProvider.tsx)"]
        H["useNomiColorScheme() Hook"]
        I["ThemeToggleButton (src/ui/theme/ThemeToggleButton.tsx)"]
    end

    C --> G
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J["Update localStorage['nomi-color-scheme']"]
    J --> K["Set document.documentElement.dataset.mantineColorScheme"]
    K --> L["Tailwind CSS Variables Update (:root[data-mantine-color-scheme])"]
```
**Sources:** [src/main.tsx:38](), [src/main.tsx:61-65](), [src/theme/colorScheme.ts:1-20](), [tailwind.config.ts:125-144]().

---

## Tailwind Configuration & `cn` Utility

Nomi's Tailwind configuration is central to its design system, defining custom colors, spacing, and other utilities. The `cn` utility is used to safely combine Tailwind classes.

### Tailwind Configuration (`tailwind.config.ts`)
The `tailwind.config.ts` file extends Tailwind's default theme with Nomi-specific tokens:
-   **Colors**: Defined using CSS variables (`--nomi-*`, `--workbench-*`) which are then exposed as Tailwind classes (e.g., `bg-nomi-paper`, `text-nomi-ink`). The `tokenColor` helper ensures alpha transparency modifiers work correctly with these custom CSS variables [tailwind.config.ts:27-28]().
-   **Spacing, Font Sizes, Border Radii**: Custom scales are defined to enforce consistency [tailwind.config.ts:44-46]().
-   **Z-Index**: Global overlay layer z-indices are defined in `src/design/overlayLayers.ts` and mirrored as CSS variables in `tailwind.config.ts` for use as Tailwind classes (e.g., `z-dialog`, `z-confirmation`) [tailwind.config.ts:4-6](), [tailwind.config.ts:59]().

### The `cn` Utility
The `cn` utility (from `src/utils/cn.ts`) is a wrapper around `clsx` and `tailwind-merge`. It is crucial for:
-   **Merging Classes**: Safely combines multiple Tailwind class strings, resolving conflicts (e.g., `p-4 p-2` resolves to `p-2`).
-   **Custom Class Grouping**: It extends `tailwind-merge` to recognize Nomi's custom class groups (e.g., `text-micro`, `rounded-nomi`) to prevent them from being incorrectly overridden [src/utils/cn.ts:15-23]().

**Sources:** [tailwind.config.ts:4-6](), [tailwind.config.ts:27-28](), [tailwind.config.ts:44-46](), [tailwind.config.ts:59](), [src/utils/cn.ts:15-23]().

---

## Component Library & Identity

The design system is exposed through a centralized component library in `src/design/`. This directory contains shared UI primitives and brand identity components.

### Identity Components
Defined in `src/design/identity.tsx`, these components represent the Nomi brand:
-   `NomiLogoMark`: The rounded square mark [src/design/index.ts:44]().
-   `NomiWordmark`: The "No·m·i" typographic logo [src/design/index.ts:44]().
-   `NomiLoadingMark`: A custom animated loader that follows the brand's geometric rules [src/design/index.ts:44]().
-   `NomiAILabel`: A specific label for AI-related elements [src/design/index.ts:44]().

### Shared UI Components
The `src/design/index.ts` file serves as the public API for the shared component library, exporting various UI primitives:
-   **Actions**: `ActionCard`, `DesignButton`, `IconActionButton`, `WorkbenchButton`, `WorkbenchIconButton` [src/design/index.ts:1]().
-   **Forms**: `DesignCheckbox`, `DesignNumberInput`, `DesignSegmentedControl`, `DesignSwitch`, `DesignTextInput`, `DesignTextarea`, `NomiSelect`, `NomiSegmented` [src/design/index.ts:13-26](), [src/design/index.ts:45](), [src/design/index.ts:49]().
-   **Overlays**: `DesignModal`, `ConfirmDialogHost`, `Tooltip`, `WorkbenchMenu`, `AnchoredPopover` [src/design/index.ts:28-33](), [src/design/index.ts:36](), [src/design/index.ts:53]().
    -   **`AnchoredPopover`**: A key primitive for displaying content anchored to another element, escaping `overflow: hidden` ancestors by portaling to the `body`. It handles placement, alignment, and optional focus management. It is used for rich content popovers (e.g., input fields, sliders, previews) as opposed to simple menus [src/design/AnchoredPopover.tsx:1-66]().
-   **Status**: `DesignBadge`, `StatusBadge`, `DesignProgress`, `NomiSkeleton` [src/design/index.ts:5-7]().
-   **Icons**: All icons are sourced from `@tabler/icons-react` and re-exported from `src/vendor/tablerIcons.ts` to ensure consistent usage and stroke/size properties [src/vendor/tablerIcons.ts:1-8](), [docs/design/nomi-design-system.md:38]().

### Mapping: System Names to Code Entities

Title: Design System Entity Mapping
```mermaid
graph LR
    subgraph "Visual Concepts (Natural Language)"
        V1["Brand Logo"]
        V2["Text Input Field"]
        V3["Dropdown Select"]
        V4["Anchored Popup"]
        V5["Primary Button"]
        V6["Icon Set"]
    end

    subgraph "Code Entities (src/design/)"
        C1["NomiLogoMark (identity.tsx)"]
        C2["DesignTextInput (forms.tsx)"]
        C3["NomiSelect (NomiSelect.tsx)"]
        C4["AnchoredPopover (AnchoredPopover.tsx)"]
        C5["WorkbenchButton (actions.tsx)"]
        C6["Icon (vendor/tablerIcons.ts)"]
    end

    subgraph "Token Consumers (Tailwind/CSS)"
        T1["tailwind.config.ts"]
        T2["nomi-tokens.css"]
        T3["src/styles/index.css"]
    end

    V1 --> C1
    V2 --> C2
    V3 --> C3
    V4 --> C4
    V5 --> C5
    V6 --> C6

    C1 -- uses --> T1
    C2 -- uses --> T1
    C3 -- uses --> T1
    C4 -- uses --> T1
    C5 -- uses --> T1
    C6 -- uses --> T3
```
**Sources:** [src/design/index.ts:1-59](), [src/design/AnchoredPopover.tsx:1-66](), [src/vendor/tablerIcons.ts:1-8](), [docs/design/nomi-design-system.md:38]().

---

## CI Token Gates & Engineering Rules

Nomi enforces design fidelity through automated CI gates to prevent "token drift" or the introduction of hardcoded values.

### The `check:tokens` Gate
The command `pnpm run check:tokens` acts as a design sentinel. It scans the codebase for:
1.  **Forbidden Hex Codes**: Prevents raw hex values (e.g., `#FFFFFF`) in JSX/TSX files [docs/design/nomi-design-system.md:175]().
2.  **Raw Pixel Values**: Disallows arbitrary font sizes or radii that don't match tokens [docs/design/nomi-design-system.md:33-34]().
3.  **Tailwind Defaults**: Blocks standard Tailwind colors (e.g., `bg-blue-500`) to force the use of the Nomi palette [docs/design/nomi-design-system.md:176]().
4.  **Token Synchronization**: Verifies that `tailwind.config.ts` and `src/theme/nomi-tokens.css` define the same values for shared tokens. Discrepancies will cause the test `scripts/colorMixHue.test.mjs` to fail [docs/design/nomi-design-system.md:60]().

### Engineering Discipline
-   **Single Source of Truth**: `docs/design/nomi-design-system.md` is the single source of truth for Nomi's visual and component design. Any new visual element must first consult this document [docs/design/nomi-design-system.md:7]().
-   **Token-First Approach**: Developers are mandated to use tokenized Tailwind class names (e.g., `text-nomi-ink`, `bg-nomi-paper`) instead of hardcoded values [docs/design/nomi-design-system.md:35]().
-   **Component Hierarchy Rules**: Strict rules govern where controls can be placed (L1-L4 hierarchy) to prevent UI clutter and ensure a single, canonical entry point for each function [docs/design/nomi-design-system.md:109-124]().
-   **No New Global CSS**: New styles should primarily be implemented via Tailwind classes. The `src/styles/index.css` and `src/workbench/workbench.css` files are for global resets or specific component styles that cannot be expressed with Tailwind [src/styles/index.css](), [src/workbench/workbench.css:1-3]().

**Sources:** [docs/design/nomi-design-system.md:7](), [docs/design/nomi-design-system.md:33-34](), [docs/design/nomi-design-system.md:35](), [docs/design/nomi-design-system.md:60](), [docs/design/nomi-design-system.md:109-124](), [docs/design/nomi-design-system.md:175-176](), [src/styles/index.css](), [src/workbench/workbench.css:1-3](), [scripts/colorMixHue.test.mjs]().

---

# Page: Creation Workspace (Script Editor)

# Creation Workspace (Script Editor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-06-22-app-wide-redundancy-audit.md
- docs/audit/2026-06-23-agent-conversation-render-audit.md
- docs/audit/2026-06-23-app-wide-redundancy-audit.md
- docs/audit/redundancy-backlog.md
- docs/fixes/2026-09-03-startup-library-discovery-rescan.root-cause.json
- docs/fixes/2026-09-05-storyboard-starter-projection.root-cause.json
- docs/fixes/2026-09-06-creation-resource-tree-unreachable.root-cause.json
- docs/fixes/2026-09-06-legacy-storyboard-stripped-before-migration.root-cause.json
- docs/fixes/2026-09-28-react19-tiptap-selection.root-cause.json
- docs/fixes/2026-10-11-document-format-persistence.root-cause.json
- docs/lessons/migrator-tested-directly-is-never-tested.md
- docs/plan/2026-06-08-custom-categories-and-chat-polish.md
- docs/plan/2026-06-23-model-picker-identity-dedup.md
- docs/plan/2026-08-01-project-cover-video-derive.md
- docs/plan/2026-09-28-react19-tiptap-selection.md
- docs/plan/direction-check-2026-10-11-document-format-persistence.md
- electron/projects/repository.test.ts
- electron/projects/repository.ts
- electron/runtime.workspace-projects.test.ts
- electron/workspace/legacyDiscoveryReconciliation.test.ts
- electron/workspace/legacyProjectMigration.test.ts
- electron/workspace/legacyProjectMigration.ts
- electron/workspace/thumbnailDerive.equivalence.test.ts
- electron/workspace/workspaceIpc.test.ts
- electron/workspace/workspaceIpc.ts
- electron/workspace/workspaceRepository.test.ts
- electron/workspace/workspaceRepository.ts
- electron/workspace/workspaceTypes.ts
- src/workbench/common/useNomiRichTextEditor.ts
- src/workbench/creation/CreationWorkspace.structure.test.ts
- src/workbench/creation/CreationWorkspace.tsx
- src/workbench/creation/SelectionGeneratePopover.tsx
- src/workbench/creation/WorkbenchEditor.tsx
- src/workbench/creation/assetMasterPrompt.ts
- src/workbench/creation/creationAiModes.test.ts
- src/workbench/creation/creationAiModes.ts
- src/workbench/creation/creationResourceTreeModes.test.ts
- src/workbench/creation/creationResourceTreeModes.ts
- src/workbench/creation/storyboard/StoryboardActionCard.tsx
- src/workbench/creation/storyboard/StoryboardNudge.tsx
- src/workbench/creation/storyboard/StoryboardWorkspace.tsx
- src/workbench/creation/storyboard/storyboardPlanLifecycle.test.ts
- src/workbench/generationCanvas/nodes/PanoramaViewer.tsx
- src/workbench/generationCanvas/nodes/ProvenancePanel.tsx
- src/workbench/generationCanvas/store/generationCanvasDefaults.ts
- src/workbench/library/localProjectStore.ts
- src/workbench/library/projectTemplates.test.ts
- src/workbench/library/projectTemplates.ts
- src/workbench/project/projectCategories.ts
- src/workbench/project/projectCategoryMigration.test.ts
- src/workbench/project/projectCategoryMigration.ts
- src/workbench/project/projectCoverDerive.test.ts
- src/workbench/project/projectCoverDerive.ts
- src/workbench/project/projectImageAssetMigration.test.ts
- src/workbench/project/projectMediaMigration.ts
- src/workbench/project/projectNormalize.test.ts
- src/workbench/project/projectNormalize.ts
- src/workbench/project/projectPersistenceService.test.ts
- src/workbench/project/projectPersistenceService.ts
- src/workbench/project/projectRecordSchema.ts
- src/workbench/project/projectRepository.ts
- src/workbench/project/projectRepository.workspace.test.ts
- src/workbench/sidebar/CategoryItem.tsx
- src/workbench/sidebar/CategoryTree.tsx
- src/workbench/sidebar/GroupItem.tsx
- src/workbench/sidebar/NodeItem.tsx
- src/workbench/sidebar/categoryIcons.ts
- src/workbench/workbenchDocumentSlice.ts
- src/workbench/workbenchTypes.schemaRoundTrip.test.ts
- src/workbench/workbenchTypes.ts
- tests/ux/full-walk/escapeLedger/REAL-20261011-01.json

</details>



The **Creation Workspace** is the text-centric workbench in Nomi, designed for screenwriting, story development, and structured storyboard planning. It bridges the gap between natural language creative writing and the structured "Code Entity Space" of the Generation Canvas.

## Overview and Core Components

The workspace is primarily composed of a rich-text editor for free-form writing and an AI-powered side panel for agentic collaboration.

| Component | Role | Key File |
| :--- | :--- | :--- |
| **WorkbenchEditor** | Tiptap-based rich text editor with document mutation tools. | [src/workbench/creation/WorkbenchEditor.tsx:111-249]() |
| **CreationAiPanel** | The chat interface for the Creation AI Agent. | [src/workbench/creation/CreationWorkspace.tsx:39]() (rendered via `AssistantPane`) |
| **StoryboardPlanEditor** | A specialized structured editor for decomposing scripts into canvas nodes. | [src/workbench/project/projectRecordSchema:66-79]() (data model definition) |
| **creationTurnStore** | Zustand store managing the lifecycle of AI "turns" and tool confirmations. | [src/workbench/creation/CreationWorkspace.tsx:3-30]() (indirectly, `useWorkbenchStore` manages state for `AssistantPane`) |

### Data Flow: Text to Canvas
The following diagram illustrates how natural language in the editor is transformed into structured entities that eventually populate the Generation Canvas.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        Editor["WorkbenchEditor (Tiptap)"]
        UserPrompt["User Prompt (CreationAiPanel)"]
    end

    subgraph "Logic & Routing"
        IntentRouter["routeCreationIntent()"]
        AiMode["CreationAiMode (Persona)"]
    end

    subgraph "Code Entity Space (Data Models)"
        DocTools["CreationDocumentTools (API)"]
        SPlan["StoryboardPlan (IR)"]
        NodeArgs["PlanCreateNodesArgs"]
    end

    Editor -- "provides" --> DocTools
    UserPrompt -- "analyzed by" --> IntentRouter
    IntentRouter -- "triggers" --> SPlan
    AiMode -- "constrains" --> DocTools
    SPlan -- "storyboardPlanToCreateNodesArgs" --> NodeArgs
    NodeArgs -- "applyCanvasToolCall" --> Canvas["Generation Canvas"]
```
Sources: [src/workbench/creation/WorkbenchEditor.tsx:142-160](), [src/workbench/creation/creationAiModes.ts:64-183]()

---

## The Rich Text Editor (WorkbenchEditor)

The `WorkbenchEditor` uses the Tiptap framework to provide a collaborative writing environment. It exposes a set of "Document Tools" that allow the AI agent to read from and write to the document programmatically. The editor's content is stored as `JSONContent` within the `WorkbenchDocument` object. [src/workbench/creation/WorkbenchEditor.tsx:5-6]()

The editor features a toolbar with grouped actions for text formatting, headings, lists, and insertions, along with undo/redo functionality. [src/workbench/creation/WorkbenchEditor.tsx:27-33]() The `CreationDocumentSwitcher` allows users to switch between multiple documents within the workspace. [src/workbench/creation/WorkbenchEditor.tsx:74]()

### Document Tools API
The editor publishes a `CreationDocumentTools` object to the `useWorkbenchStore`, which acts as the interface for AI-driven mutations:
- `readFullText`: Extracts all text from the JSON content.
- `readSelectionText`: Reads the currently highlighted text.
- `insertAtCursor`: Injects text at the user's focus point.
- `replaceSelection`: Swaps selected text with AI-generated content.
- `appendToEnd`: Adds content to the bottom of the document.

The `WorkbenchEditor` manages the active document and its content. Changes are debounced and saved to the `workbenchDocuments` in the `useWorkbenchStore`. [src/workbench/creation/WorkbenchEditor.tsx:137-147]()

Sources: [src/workbench/creation/WorkbenchEditor.tsx:142-160](), [src/workbench/creation/creationAiModes.ts:64-183]()

---

## Creation AI Agent & Personas

The `CreationAiPanel` (rendered within `AssistantPane`) hosts the agentic loop. Unlike the Canvas Agent, which focuses on spatial manipulation, the Creation Agent focuses on content generation and structure.

### AI Modes (Personas)
Nomi uses `CreationAiModeId` to switch between specialized prompts and tool constraints. These modes are defined in `CREATION_AI_MODES` and include built-in personas as well as support for custom system prompts. [src/workbench/creation/creationAiModes.ts:13-20]()
- **`general`**: Pure Q&A, `chatOnly: true` (disables write tools). [src/workbench/creation/creationAiModes.ts:66-75]()
- **`story`**: Focuses on core hooks and character arcs. [src/workbench/creation/creationAiModes.ts:76-90]()
- **`script`**: Enforces standard screenplay formatting (e.g., using "△" for shots). [src/workbench/creation/creationAiModes.ts:91-111]()
- **`assets`**: Dedicated job for extracting characters, scenes, and props, generating image prompts. [src/workbench/creation/creationAiModes.ts:112-123]()
- **`storyboard`**: Prepares the document for transition to the visual canvas by drafting shot lists. [src/workbench/creation/creationAiModes.ts:124-145]()
- **`seedance`**: Generates Seedance 2.0 prompts for video generation. [src/workbench/creation/creationAiModes.ts:146-170]()
- **`review`**: Checks for continuity, asset references, and potential risks. [src/workbench/creation/creationAiModes.ts:171-183]()

Each mode has a `prompt` (Chinese) and an optional `promptEn` (English) to ensure localized and effective AI interaction. [src/workbench/creation/creationAiModes.ts:38-51]()

### Intent Routing
When a user sends a message, `routeCreationIntent` determines if the request should trigger a specialized "Skill" (like the Storyboard Planner) or remain a standard text conversation. Dedicated job modes (`dedicatedJob: true`) prevent cross-panel intent routing. [src/workbench/creation/creationAiModes.ts:58-61]()

Sources: [src/workbench/creation/CreationWorkspace.tsx:39](), [src/workbench/creation/creationAiModes.ts:12-26]()

---

## Storyboard Planning System

The Storyboard Plan is an Intermediate Representation (IR) that sits between a text script and a node graph. It is stored within the project payload as `storyboardDesignsByDocumentId`. [src/workbench/project/projectRecordSchema:66-79]()

### The Planning Lifecycle
1.  **Extraction**: The AI identifies "Anchors" (Characters, Scenes, Props) and "Shots" from the text.
2.  **IR Generation**: A `StoryboardPlan` object is created, containing structured `PlanAnchor` and `PlanShot` arrays. [src/workbench/project/projectRecordSchema:72]()
3.  **Refinement**: The user edits these entities in the `StoryboardPlanEditor`.
4.  **Commitment**: The plan is converted into `PlanCreateNodesArgs` and dispatched to the canvas via `applyCanvasToolCall`.

### Storyboard Plan IR Structure
| Entity | Properties | Canvas Mapping |
| :--- | :--- | :--- |
| **PlanAnchor** | `id`, `kind` (character/scene), `variants` | Becomes a reference node (e.g., `character` node). |
| **PlanShot** | `index`, `prompt`, `durationSec`, `anchorIds` | Becomes a `video` or `shot` node with reference edges. |

**Component Interaction for Storyboard Commitment**
```mermaid
sequenceDiagram
    participant UI as StoryboardPlanEditor
    participant Edits as storyboardPlanEdits.ts
    participant Conv as storyboardPlan.ts
    participant Tool as applyCanvasToolCall

    UI->>Edits: updateShotAt(plan, index, patch)
    Edits-->>UI: New StoryboardPlan (State)
    UI->>UI: onConfirm()
    UI->>Conv: storyboardPlanToCreateNodesArgs(plan)
    Conv-->>UI: PlanCreateNodesArgs
    UI->>Tool: applyCanvasToolCall('create_canvas_nodes', args)
    Note over Tool: Injects nodes/edges into generationCanvasStore
```
Sources: [src/workbench/project/projectRecordSchema:66-79](), [src/workbench/project/projectNormalize.ts:101-131]()

---

## Implementation Details

### Document Sidebar
The document sidebar, specifically the `CategoryTree`, provides a hierarchical view of nodes and groups within the Generation Canvas. It allows users to organize and navigate their project content. When AI proposals are committed, the relevant categories are automatically expanded to show the newly added nodes. [src/workbench/sidebar/CategoryTree.tsx:88-98]()

### Project Persistence
The entire state of the Creation Workspace, including `workbenchDocuments`, `activeDocumentId`, and `storyboardDesignsByDocumentId`, is part of the `WorkbenchProjectPayload` and is persisted. [src/workbench/project/projectRecordSchema:53-80]() The `projectPersistenceService` handles saving and loading project records, including migrations for older project formats. [src/workbench/project/projectPersistenceService.ts:133-143]() New blank projects are initially marked as `draft` and can be garbage collected if not edited. [src/workbench/project/projectRepository.ts:144-145](), [electron/projects/repository.ts:46-47]()

### Tool Confirmation (Write Tools)
To maintain "Creator Sovereignty," write tools are not executed immediately. They are queued as `PendingDocToolCall` objects. The user must click a confirmation card in the `CreationAiPanel` to trigger the actual Tiptap mutation via `documentToolsRef`.

### Model Projection
When a `StoryboardPlan` is committed to the canvas, the system injects default models based on the intent:
- **Anchors**: Default to image models (e.g., GPT Image 2) for "Reference Sheets."
- **Shots**: Default to video models (e.g., Seedance) with `i2v` (Image-to-Video) modes to utilize the anchor references.

Sources: [src/workbench/project/projectRecordSchema:53-80](), [src/workbench/project/projectPersistenceService.ts:133-143](), [src/workbench/project/projectRepository.ts:144-145](), [electron/projects/repository.ts:46-47](), [src/workbench/sidebar/CategoryTree.tsx:88-98]()

---

# Page: Project Library & Onboarding

# Project Library & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/2026-09-04-cross-device-lower-section.svg
- docs/design/2026-09-04-cross-device-min-energy-contract.md
- docs/design/2026-09-04-cross-device-onboarding.svg
- docs/design/mockups/2026-06-15-onboarding-checklist.html
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-09-04-cross-device-settings-surface.root-cause.json
- docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-06-04-timeline-wysiwyg-and-export.md
- docs/plan/2026-06-23-onboarding-journey-tour.md
- docs/plan/2026-09-04-cross-device-min-energy-redesign.md
- docs/plan/2026-09-21-export-text-overlay-cost.md
- electron/export/exportJobIpc.test.ts
- electron/export/exportJobs.ts
- electron/export/exportTempInput.test.ts
- electron/export/exportTypes.test.ts
- electron/export/exportTypes.ts
- electron/export/ffmpegCommandBuilder.test.ts
- electron/export/ffmpegCommandBuilder.ts
- electron/export/ffmpegFiltergraph.test.ts
- electron/export/ffmpegFiltergraph.ts
- electron/export/ffmpegGraphPrimitives.ts
- electron/export/ffmpegProgress.test.ts
- electron/export/ffmpegProgress.ts
- electron/export/ffmpegRunner.test.ts
- electron/export/ffmpegRunner.ts
- electron/export/ffmpegTextOverlayGraph.ts
- electron/feedback/feedbackIpc.ts
- electron/feedback/feedbackReport.test.ts
- electron/feedback/feedbackReport.ts
- electron/main.ts
- electron/preload.ts
- electron/runtime.ts
- electron/settings/projectLocationIpc.test.ts
- electron/settings/projectLocationIpc.ts
- electron/settings/registerSettingsIpc.ts
- electron/shared/contracts/feedback.ts
- electron/telemetry/intakeClient.test.ts
- electron/telemetry/intakeClient.ts
- electron/telemetry/intakeQueue.test.ts
- electron/telemetry/intakeQueue.ts
- scripts/check-docs-index.node-test.mjs
- scripts/check-file-sizes.mjs
- scripts/check-heavy-path.mjs
- scripts/check-i18n-key-refs.ts
- scripts/heavy-path-baseline.json
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- src/desktop/bridge.ts
- src/desktop/settingsBridge.ts
- src/i18n/locales/onboardingProviders.ts
- src/i18n/locales/settings.ts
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
- src/workbench/assets/assetImportRejection.test.ts
- src/workbench/assets/assetImportRejection.ts
- src/workbench/export/exportApi.test.ts
- src/workbench/export/exportApi.ts
- src/workbench/export/exportTypes.ts
- src/workbench/export/renderManifest.test.ts
- src/workbench/export/renderManifest.ts
- src/workbench/export/timelineWebmExport.ts
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/library/ProjectLibraryPage.tsx
- src/workbench/onboarding/OnboardingChecklist.tsx
- src/workbench/onboarding/OnboardingSpotlight.tsx
- src/workbench/onboarding/SplashIntro.tsx
- src/workbench/onboarding/journeyTypewriter.ts
- src/workbench/onboarding/onboardingState.test.ts
- src/workbench/onboarding/onboardingState.ts
- src/workbench/preview/TimelinePreview.tsx
- src/workbench/project/useProjectNotificationTarget.ts
- src/workbench/settings/AiModelsSection.tsx
- src/workbench/settings/AutomationPermissionsSection.tsx
- src/workbench/settings/ProjectLocationSection.tsx
- src/workbench/settings/SettingsDialog.tsx
- src/workbench/settings/quietDefaults.test.ts
- src/workbench/settings/settingsDialogStructure.test.ts
- src/workbench/settings/useSettingsDialogController.ts
- tests/ux/cold-start.e2e.mjs
- tests/ux/cross-device-continuation.e2e.mjs
- tests/ux/design-fidelity.e2e.mjs
- tests/ux/real-media-export-overlay-cost.probe.mjs

</details>



This page details the implementation of Nomi's onboarding systems, project library management, and the model connection infrastructure. These systems are designed to transition a new user from first-run exploration to a fully configured environment with connected AI models and active projects.

## Onboarding Data Flow & State

The onboarding experience is governed by a persistent checklist and a sequence of introductory visuals.

### SplashIntro & First Run
On the very first launch, the `SplashIntro` component provides a 5-segment sequence (approx. 13 seconds) that abstracts the Nomi workflow using UI elements like creation cards, canvas nodes, and the timeline [src/workbench/onboarding/SplashIntro.tsx:5-12](). It uses a `localStorage` key `nomi:splash:v1` to ensure it only appears once [tests/ux/design-fidelity.e2e.mjs:31-31](). The captions for the `SplashIntro` are defined in `zhOnboardingProviders.splash` [src/i18n/locales/onboardingProviders.ts:1-21]().

### Onboarding Checklist
The `OnboardingChecklist` is a compact UI element docked in the `NomiAppBar` [src/workbench/onboarding/OnboardingChecklist.tsx:13-14](). It tracks four behavioral milestones:
1.  **接入模型 (Connect Model)**: Verified via `useHasTextModel` [src/workbench/onboarding/OnboardingChecklist.tsx:48-48]().
2.  **拆一个镜头 (Split a Shot)**: Triggered when `nodes.length > 0` in the canvas store [src/workbench/onboarding/OnboardingChecklist.tsx:55-55]().
3.  **生成一张 (Generate One)**: Triggered when any node status becomes `success` [src/workbench/onboarding/OnboardingChecklist.tsx:56-56]().
4.  **导出成片 (Export Film)**: Triggered manually via `markChecklistStep('exported')` upon successful MP4 export in `TimelinePreview` [src/workbench/preview/TimelinePreview.tsx:20-20]().

**Onboarding State Persistence**
| Entity | Logic | Source |
| :--- | :--- | :--- |
| `readChecklist` | Reads completion status from `localStorage`. | [src/workbench/onboarding/onboardingState.ts:25-25]() |
| `markChecklistStep` | Updates specific step and broadcasts a `storage` event. | [src/workbench/onboarding/onboardingState.ts:26-26]() |
| `JourneyTour` | A 60-second interactive demo that suppresses the checklist. | [src/workbench/onboarding/OnboardingChecklist.tsx:95]() |

The `JourneyTourController` is lazily loaded [src/workbench/NomiStudioApp.tsx:110-114]() and provides a guided tour through the Nomi workflow, with localized beats defined in `zhOnboardingProviders.journey` [src/i18n/locales/onboardingProviders.ts:22-70]().

### System Onboarding Logic
```mermaid
graph TD
    A["App Start"] --> B{"'nomi:splash:v1' seen?"}
    B -- "No" --> C["SplashIntro Sequence"]
    C --> D["markSplashSeen()"]
    D --> E["ProjectLibraryPage"]
    B -- "Yes" --> E
    E --> F["OnboardingChecklist (Top Bar)"]
    F --> G["Step 1: Connect Model (useHasTextModel)"]
    F --> H["Step 2: Split a Shot (canvas nodes > 0)"]
    F --> I["Step 3: Generate One (node.status == 'success')"]
    F --> J["Step 4: Export Film (markChecklistStep('exported'))"]
    
    subgraph "State Sync"
    G & H & I & J --> K["onboardingState (localStorage)"]
    K --> L["All Done? Hide Checklist"]
    end
```
Sources: [src/workbench/onboarding/OnboardingChecklist.tsx:37-60](), [tests/ux/design-fidelity.e2e.mjs:31-32](), [src/workbench/onboarding/onboardingState.ts:25-26](), [src/workbench/NomiStudioApp.tsx:62-62]()

---

## Model Connection Wizard

Nomi utilizes a "Provider-First" onboarding strategy, prioritizing relay/proxy gateways (e.g., NewAPI, Apimart) to unlock multiple model types (Text, Image, Video, Audio) with a single API key [src/ui/onboarding/OnboardingWizard.tsx:2-7]().

### The OnboardingDrawer
The `OnboardingDrawer` (rendered as `OnboardingFloatingPanel`) partitions model providers into two buckets:
*   **已接入 (Connected)**: Vendors where `hasApiKey` is true, or active MCP assistants [src/ui/onboarding/OnboardingDrawer.tsx:141-154]().
*   **可接入 (Available)**: Grouped via `AvailableGroup` components. If no models are connected, the "Generate Models" group expands by default [src/ui/onboarding/OnboardingDrawer.tsx:155-160]().
The `OnboardingDrawer` manages its navigation stack using `createModelSettingsNavigation` and `openModelSettingsPage` [src/ui/onboarding/OnboardingDrawer.tsx:74-75](). It also handles integration handoffs and refreshes the catalog after verification [src/ui/onboarding/OnboardingDrawer.tsx:111-134]().

### Vendor Configuration & API Keys
Individual vendors are declared in `KNOWN_VENDORS`. This registry maps display metadata to the internal `catalog` keys [src/config/knownVendors.ts:9-11]().

**Credential Handling**
*   **Single-segment**: Standard `sk-...` keys.
*   **Multi-segment**: For vendors like Volcengine Speech, which requires `App ID` and `Access Token`. These are declared in `credentialFields` [src/config/knownVendors.ts:129-143]() and joined with a delimiter (default `:`) before being saved to the `apiKey` slot via `upsertVendorApiKey` [src/ui/onboarding/VendorOnboardCard.tsx:82-89]().

The `OnboardingWizard` component orchestrates the connection process, handling user input for API keys, vendor names, and base URLs [src/ui/onboarding/OnboardingWizard.tsx:71-110](). It uses `useOnboardingConnectionTest` to validate connection parameters [src/ui/onboarding/OnboardingWizard.tsx:124-140]().

### Model Connection Architecture
```mermaid
graph TD
    subgraph "UI Space (Renderer)"
    W[("OnboardingWizard")] -- "baseUrl + key" --> TC[("useOnboardingConnectionTest")]
    W -- "selected models" --> MC[("commitOnboardedModelToCatalog")]
    V[("VendorOnboardCard")] -- "apiKey" --> UV[("upsertModelCatalogVendorApiKey")]
    end

    subgraph "Code Entity Space (Main Process)"
    TC --> AP[("nomi:catalog:test-model-catalog-mapping")]
    AP --> P["autoProbe / v1/models"]
    MC --> CC[("commitOnboardedModelToCatalog")]
    UV --> CS[("upsertModelCatalogVendorApiKey")]
    CS -- "Encrypted" --> OS["OS Keychain (safeStorage)"]
    CC -- "Insert" --> CR["catalogStore.json"]
    end

    subgraph "Natural Language Space"
    "中转站 (Relay)" --> W
    "API Key" --> V
    "模型档案 (Archetype)" --> CC
    end
```
Sources: [src/ui/onboarding/OnboardingWizard.tsx:11-17](), [electron/catalog/catalogCommit.ts:72-80](), [src/ui/onboarding/VendorOnboardCard.tsx:82-92](), [src/ui/onboarding/OnboardingWizard.tsx:124-140](), [electron/runtime.ts:98-98](), [electron/runtime.ts:110-110]()

---

## Project Library & Local Storage

The Project Library serves as the entry point for the "Director's Workbench".

### ProjectLibraryPage Layout
The `ProjectLibraryPage` displays projects as cards with video/image thumbnails [src/workbench/library/ProjectLibraryPage.tsx:120-133]().
*   **Design Fidelity**: Project cards without covers must not leak the project name into the thumbnail area; the name is only displayed once below the card [tests/ux/design-fidelity.e2e.mjs:39-54](). `CoverPlaceholder` is used for projects without a cover [src/workbench/library/ProjectLibraryPage.tsx:75-81](). `ThumbnailMosaic` handles displaying either a single image or a video thumbnail [src/workbench/library/ProjectLibraryPage.tsx:107-118]().
*   **Primary Action**: The `tc-action-card` with `data-variant="primary"` is the main entry point for creating new projects [tests/ux/design-fidelity.e2e.mjs:65-83]().
*   **Project Filtering**: Projects can be filtered by search query and source type (`all`, `native`, `folder`) [src/workbench/library/ProjectLibraryPage.tsx:138-139]().
*   **Project Renaming**: Projects can be renamed inline using `beginRename` and `commitRename` functions [src/workbench/library/ProjectLibraryPage.tsx:150-159]().

### Project Initialization
When the library is empty, the system provides "Try Now" examples [src/workbench/library/tryNowExamples.ts](). The `demoProject.ts` utility is used to hydrate the workspace with a pre-configured 30-second product introduction for the Journey Tour [src/workbench/onboarding/demoProject.ts]().

### Key Library Functions
The `useLocalProjects` hook provides access to project summaries, handling loading and errors [src/workbench/library/ProjectLibraryPage.tsx:136-137]().
| Function | File | Description |
| :--- | :--- | :--- |
| `listProjects` | `electron/runtime.ts` | Fetches a list of all local projects. |
| `createProject` | `electron/runtime.ts` | Creates a new project. |
| `readProject` | `electron/runtime.ts` | Reads the data for a specific project. |
| `saveProject` | `electron/runtime.ts` | Saves changes to a project. |
| `deleteProject` | `electron/runtime.ts` | Deletes a project. |
| `renameLocalProject` | `src/workbench/NomiStudioApp.tsx` | Renames a project in the local store. |

Sources: [src/ui/onboarding/OnboardingDrawer.tsx:58-91](), [src/ui/onboarding/VendorOnboardCard.tsx:133-133](), [src/workbench/library/ProjectLibraryPage.tsx:120-133](), [src/workbench/library/ProjectLibraryPage.tsx:75-81](), [src/workbench/library/ProjectLibraryPage.tsx:107-118](), [src/workbench/library/ProjectLibraryPage.tsx:138-139](), [src/workbench/library/ProjectLibraryPage.tsx:150-159](), [src/workbench/library/ProjectLibraryPage.tsx:136-137](), [electron/runtime.ts:33-38](), [src/workbench/NomiStudioApp.tsx:13-15]()

---

## Settings Dialog

The `SettingsDialog` provides a centralized interface for managing various application settings, including project location, AI models, and proxy configurations. It is lazily loaded in `NomiStudioApp` [src/workbench/NomiStudioApp.tsx:7-8]().

### Settings Structure
The dialog is organized into sections, defined by `settingsDialogStructure.ts` [src/workbench/settings/settingsDialogStructure.test.ts:1-1]().
*   **Project Location**: Managed by `ProjectLocationSection` [src/workbench/settings/ProjectLocationSection.tsx:1-1](). This section allows users to view, check, pick, reset, and reveal the project storage location [electron/preload.ts:115-121]().
*   **AI Models**: Configured in `AiModelsSection` [src/workbench/settings/AiModelsSection.tsx:1-1](). This section integrates with the `OnboardingDrawer` for model management.
*   **Proxy Settings**: Configured via `proxyIpc` [electron/main.ts:42-42]().

### IPC Communication
Settings are managed through dedicated IPC channels registered in `electron/settings/registerSettingsIpc.ts` [electron/settings/registerSettingsIpc.ts:1-1](). The renderer process interacts with these settings via the `nomiDesktop.settings` bridge object [electron/preload.ts:114-126]().

### Settings Dialog Architecture
```mermaid
graph TD
    subgraph "Renderer Process"
        SD[("SettingsDialog")] --> PLS[("ProjectLocationSection")]
        SD --> AIMS[("AiModelsSection")]
        AIMS --> OD[("OnboardingDrawer")]
        SD --> PS[("Proxy Settings")]
        SD -- "Get/Set Settings" --> ND[("nomiDesktop.settings")]
    end

    subgraph "Main Process"
        ND --> RS[("registerSettingsIpc")]
        RS --> PLI[("projectLocationIpc")]
        RS --> API[("automationPolicyIpc")]
        RS --> ARI[("assetRelayIpc")]
        RS --> GPI[("generationModelDefaultsIpc")]
        RS --> ASI[("attentionSoundIpc")]
        RS --> PXI[("proxyIpc")]
        PLI -- "Read/Write Project Location" --> FS["File System"]
        PXI -- "Configure Proxy" --> NET["Network Stack"]
    end

    style SD fill:#ace,stroke:#333,stroke-width:2px
    style PLS fill:#bcf,stroke:#333,stroke-width:2px
    style AIMS fill:#bcf,stroke:#333,stroke-width:2px
    style OD fill:#bcf,stroke:#333,stroke-width:2px
    style PS fill:#bcf,stroke:#333,stroke-width:2px
    style ND fill:#f9f,stroke:#333,stroke-width:2px
    style RS fill:#f9f,stroke:#333,stroke-width:2px
    style PLI fill:#f9f,stroke:#333,stroke-width:2px
    style API fill:#f9f,stroke:#333,stroke-width:2px
    style ARI fill:#f9f,stroke:#333,stroke-width:2px
    style GPI fill:#f9f,stroke:#333,stroke-width:2px
    style ASI fill:#f9f,stroke:#333,stroke-width:2px
    style PXI fill:#f9f,stroke:#333,stroke-width:2px
    style FS fill:#eee,stroke:#333,stroke-width:2px
    style NET fill:#eee,stroke:#333,stroke-width:2px
```
Sources: [src/workbench/NomiStudioApp.tsx:7-8](), [src/workbench/settings/settingsDialogStructure.test.ts:1-1](), [src/workbench/settings/ProjectLocationSection.tsx:1-1](), [src/workbench/settings/AiModelsSection.tsx:1-1](), [electron/preload.ts:115-121](), [electron/settings/registerSettingsIpc.ts:1-1](), [electron/preload.ts:114-126](), [electron/main.ts:42-42]()

---

## Implementation Details: Export Pipeline

The export pipeline is responsible for converting a Nomi project timeline into an MP4 video.

### Export API
The `exportApi.ts` module provides the `exportTimelineToMp4` function, which initiates the export process [src/workbench/export/exportApi.ts:1-1](). This function marks the `exported` checklist step upon success [src/workbench/preview/TimelinePreview.tsx:20-20]().

### Main Process Export Jobs
The main process manages export jobs through `exportJobs.ts` [electron/export/exportJobs.ts:1-1]().
*   `startExportJob`: Initiates an export job, returning a `jobId` and the `backend` used (`filtergraph` or `webm`) [src/desktop/bridge.ts:75-83]().
*   `getExportJobStatus`, `listExportJobs`, `cancelExportJob`: Manage the lifecycle of export jobs [electron/runtime.ts:78-81]().
*   `writeExportTempInput`, `finishExportTempInput`: Handle writing temporary input data for `webm` backend exports [src/desktop/bridge.ts:85-93]().
*   `subscribeExportJobEvents`: Allows the renderer to receive updates on export progress [electron/runtime.ts:82-82]().

### FFmpeg Integration
Nomi leverages FFmpeg for video processing.
*   `ffmpegRunner.ts`: Manages FFmpeg execution [electron/export/ffmpegRunner.ts:1-1]().
*   `ffmpegCommandBuilder.ts`: Constructs FFmpeg commands based on export parameters [electron/export/ffmpegCommandBuilder.ts:1-1]().
*   `ffmpegFiltergraph.ts`: Generates complex FFmpeg filtergraphs for advanced video manipulations, such as text overlays [electron/export/ffmpegFiltergraph.ts:1-1](). The cost of text overlay in filtergraphs is a documented concern [docs/plan/2026-09-21-export-text-overlay-cost.md:1-1](), with root cause analysis available [docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json:1-1]().

### Export Process Flow
```mermaid
graph TD
    R[("Renderer Process")] --> EAPI[("exportTimelineToMp4")]
    EAPI -- "projectId, manifest, outputName" --> EJAPI[("nomiDesktop.export.startExportJob")]
    EJAPI --> MP[("Main Process")]
    MP -- "backend: filtergraph" --> FFB[("ffmpegCommandBuilder")]
    FFB --> FFG[("ffmpegFiltergraph")]
    FFG --> FFR[("ffmpegRunner")]
    MP -- "backend: webm" --> WTI[("nomiDesktop.export.writeExportTempInput")]
    WTI --> FFR
    FFR --> FS["File System (Output MP4)"]
    MP -- "ExportJobEvent" --> R
    R -- "markChecklistStep('exported')" --> OCS[("onboardingState")]
```
Sources: [src/workbench/export/exportApi.ts:1-1](), [src/workbench/preview/TimelinePreview.tsx:20-20](), [electron/export/exportJobs.ts:1-1](), [src/desktop/bridge.ts:75-83](), [electron/runtime.ts:78-81](), [src/desktop/bridge.ts:85-93](), [electron/runtime.ts:82-82](), [electron/export/ffmpegRunner.ts:1-1](), [electron/export/ffmpegCommandBuilder.ts:1-1](), [electron/export/ffmpegFiltergraph.ts:1-1](), [docs/plan/2026-09-21-export-text-overlay-cost.md:1-1](), [docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json:1-1]()

---

# Page: Design Lab & Dev Harnesses

# Design Lab & Dev Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/2026-09-10-node-composer-bar-v1.md
- docs/engineering/concept-owners/host.quit-teardown.json
- docs/engineering/direction-check-2026-10-07-quit-teardown.md
- docs/evidence/2026-10-07-quit-teardown/README.md
- docs/evidence/2026-10-07-quit-teardown/agent-lane-open-failure-en.png
- docs/evidence/2026-10-07-quit-teardown/agent-lane-open-failure-zh.png
- docs/fixes/2026-10-07-quit-teardown-not-before-quit.root-cause.json
- docs/plan/2026-09-11-param-panel-flat-options.md
- docs/plan/2026-10-05-agent-error-honesty-and-language.md
- docs/plan/2026-10-07-quit-teardown.md
- docs/research/2026-09-07-agent-lane-stage3-probes.md
- electron/agentLane/laneHistory.mts
- electron/agentLane/laneIpc.test.ts
- electron/agentLane/laneIpc.ts
- electron/agentLane/laneWorkspace.mts
- electron/shared/agentLane/laneDesktopContracts.ts
- electron/shared/agentLane/laneErrorCodes.ts
- electron/shared/agentLane/laneProjection.test.ts
- electron/shared/agentLane/laneProjection.ts
- src/devlab/designLab.tsx
- src/devlab/designLab/canvasGroupHeader/canvasGroupHeaderLabKit.tsx
- src/devlab/designLab/canvasGroupHeader/states/01-header.tsx
- src/devlab/designLab/labScreens.ts
- src/devlab/designLab/nodeComposerBar/nodeComposerBarLabKit.tsx
- src/devlab/designLab/nodeComposerBar/states/01-bar.tsx
- src/devlab/designLab/primitivesForms/states/02-selection.tsx
- src/devlab/designLab/v4/laneDrivenFixtures.test.ts
- src/devlab/designLab/v4/laneDrivenFixtures.ts
- src/devlab/designLab/v4/states/01-vocabulary.tsx
- src/i18n/locales/agentLaneError.ts
- src/workbench/ai/lane/laneClient.test.ts
- src/workbench/ai/lane/laneClient.ts
- src/workbench/ai/lane/laneCommandFailure.test.ts
- src/workbench/ai/lane/laneCommandFailure.ts
- src/workbench/ai/lane/lanePanelMechanics.test.ts
- src/workbench/ai/lane/laneViewModel.fixture.test.ts
- src/workbench/ai/lane/laneViewModel.test.ts
- src/workbench/ai/lane/laneViewModel.ts
- src/workbench/ai/v4/agentPanelV4Performance.test.ts
- src/workbench/ai/v4/useAgentPanelV4Actions.test.ts
- src/workbench/ai/v4/useAgentPanelV4Actions.ts
- src/workbench/ai/v4/useAgentPanelV4Data.ts
- src/workbench/project/projectAgentLaneOpen.test.ts
- src/workbench/project/projectOperationFailureText.ts
- tests/agent-runtime/stage3-probe-crash-child.mts
- tests/agent-runtime/stage3-probe-p1-approval-wait.test.mts
- tests/agent-runtime/stage3-probe-p3-watchdog.test.mts
- tests/agent-runtime/stage3-probe-p5-real.electron.mts
- tests/agent-runtime/stage3ProbeHarness.mts
- tests/ux/design-lab-canvas-group-header.walk.mjs
- tests/ux/design-lab-node-composer-bar.walk.mjs
- tests/ux/design-lab/calibration.json
- tests/ux/design-lab/labFailureTriage.test.mjs
- tests/ux/design-lab/labServer.mjs
- tests/ux/design-lab/labStates.mjs
- tests/ux/fixtures/param-panel-numeric/main.tsx
- tests/ux/full-walk/escapeLedger/FB-20261007-quit-teardown-orphaned-lane.json
- tests/ux/node-composer-placement.walk.mjs
- tests/ux/param-panel-numeric.e2e.mjs
- tests/ux/quit-teardown-real.e2e.mjs

</details>



The Design Lab (`src/devlab`) serves as a critical environment for Nomi's visual fidelity, UI/UX validation, and component development. It provides a controlled space to render individual UI components or entire screen states, allowing designers and developers to verify pixel-perfect implementations against design mockups and contracts. This system is instrumental in visual regression testing and ensuring consistent user experience across the application.

The lab consists of several key parts:
*   **Design Lab Kits**: Collections of components and utilities specific to a particular UI area, used to construct lab screens.
*   **Lab Screens/States**: Individual React components that render specific UI states or components in isolation. These are registered and cataloged for easy access and testing.
*   **Design-Lab Server**: A dedicated development server that hosts the Design Lab, allowing it to run independently of the main application.
*   **Calibration Fixtures**: Configuration files and scripts that define expected visual baselines for lab screens, used in conjunction with visual regression tests.

This setup enables a robust workflow for UI development, ensuring that changes to components or layouts are visually consistent and meet design specifications.

Sources:
*   [src/devlab/designLab.tsx]()
*   [src/devlab/designLab/labScreens.ts:56-61]()
*   [tests/ux/design-lab/calibration.json:1-20]()

## Design Lab Architecture

The Design Lab operates as a separate application instance, leveraging Electron's renderer process to display UI components. It's designed to be isolated, preventing interference with the main Nomi application's state or logic.

### Lab Screens and States

Lab screens are the core units of the Design Lab. Each screen represents a specific UI area or component and can have multiple states, showcasing different visual variations (e.g., empty states, loading states, error states, dark/light mode, various data configurations).

The `LAB_SCREENS` constant in `src/devlab/designLab/labScreens.ts` acts as the central registry for all available lab screens. Each entry defines:
*   `id`: A unique identifier for the screen.
*   `label`: A human-readable name for the screen.
*   `states`: An array of `LabState` objects, each representing a distinct visual state for the screen.
*   `cell`: Dimensions (`width`, `height`) for the rendering viewport of each state, ensuring consistent capture for visual regression.

Example of a lab screen definition:
```typescript
// src/devlab/designLab/labScreens.ts
export const LAB_SCREENS: readonly LabScreen[] = [
  { id: 'empty-node-ratios', label: '空节点比例', states: EMPTY_NODE_RATIOS_STATES, cell: { width: EMPTY_NODE_RATIOS_WIDTH, height: EMPTY_NODE_RATIOS_HEIGHT } },
  { id: 'agent-panel-v4', label: 'Agent 面板 v4', states: AGENT_PANEL_V4_STATES, cell: { width: V4_PANEL_WIDTH, height: V4_CELL_HEIGHT } },
  // ... other screens
]
```
Sources:
*   [src/devlab/designLab/labScreens.ts:56-61]()
*   [src/devlab/designLab/labScreens.ts:62-76]()

Each `LabState` object typically includes:
*   `id`: Unique identifier for the state within its screen.
*   `label`: Description of the state.
*   `element`: The React component to render for this state.
*   `capture`: Specifies how the screenshot should be captured (e.g., `'viewport'`, `'component-only'`).
*   `span`: Allows a state to span multiple columns in the lab grid.

For instance, the `agent-panel-v4` screen has states defined in `src/devlab/designLab/v4/agentPanelV4States.ts`, which then import individual state definitions from files like `src/devlab/designLab/v4/states/01-vocabulary.tsx`.

Sources:
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx:1-7]()
*   [src/devlab/designLab/labScreens.ts:70-76]()

### Design Lab Kits

Design Lab Kits are specialized modules that provide fixtures, utilities, and components to facilitate the creation of lab screens. They encapsulate common patterns and data needed for a particular UI area.

For example, the `agentPanelV4LabKit` (`src/devlab/designLab/v4/agentPanelV4LabKit.tsx`) provides:
*   `Piece`: A wrapper component for individual UI pieces within a lab screen.
*   `useV4Fixtures`: A hook to access localized text and predefined data structures (e.g., `chips`, `receipts`, `tasks`) for the Agent Panel V4.
*   `useV4Locale`: A hook for locale-specific formatting.

These kits ensure that lab states are built with consistent, representative data, making them reliable for visual validation.

Sources:
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx]()
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx:22]()

### Design-Lab Server

The Design Lab runs on a dedicated server, managed by `tests/ux/design-lab/labServer.mjs`. This server is responsible for:
1.  **Port Assignment**: Dynamically assigns a unique port to each worktree and role (e.g., `visual`, `walk-agent-panel-v4`) to prevent conflicts when multiple Nomi development instances are running. This is crucial for reliable visual regression testing. The `labPortFor` function calculates a port based on the worktree's canonical path and the role.
2.  **Ownership Assertion**: Before starting, it verifies that the assigned port is not already in use by another Nomi instance or a foreign process. The `assertLabPortOwnership` function throws an error if a conflict is detected, preventing false positives in visual tests.
3.  **Serving Lab Content**: Hosts the compiled React application for the Design Lab, making it accessible via HTTP.

The `LAB_ROLES` array defines the different roles that require a dedicated port, ensuring that each testing context has its isolated server.

Sources:
*   [tests/ux/design-lab/labServer.mjs:1-22]()
*   [tests/ux/design-lab/labServer.mjs:31]()
*   [tests/ux/design-lab/labServer.mjs:74-80]()
*   [tests/ux/design-lab/labServer.mjs:139-147]()

### Calibration Fixtures

Calibration fixtures are defined in `tests/ux/design-lab/calibration.json`. This file serves as a central configuration for visual regression testing within the Design Lab. It contains:
*   `pendingApprovalScreens`: A list of screens that are awaiting design approval. Each entry includes a timestamp and a detailed description of the design changes and the platform on which the baseline should be recorded. This acts as a communication channel between design and development.
*   `calibratedPlatform`: Specifies the platform (e.g., "darwin") on which visual baselines are recorded, addressing platform-specific rendering differences.
*   `viewport`: Defines the `width`, `height`, and `deviceScaleFactor` for screenshot captures, ensuring consistent rendering environments.
*   `colorScheme`: Specifies the default color scheme (e.g., "light") for captures.
*   `screens`: Per-screen tolerance settings for visual diffing, allowing for slight variations in rendering without failing tests.

This file is critical for managing the visual quality assurance process, providing a clear record of pending design approvals and the parameters for visual regression tests.

Sources:
*   [tests/ux/design-lab/calibration.json:3-20]()
*   [tests/ux/design-lab/calibration.json:22]()
*   [tests/ux/design-lab/calibration.json:23-27]()
*   [tests/ux/design-lab/calibration.json:28]()
*   [tests/ux/design-lab/calibration.json:29-59]()

## Implementation Details

### Data Flow for Agent Panel V4 Lab States

Let's examine the data flow for a specific lab screen, the Agent Panel V4 (`agent-panel-v4`), to understand how lab states are constructed and tested.

The `agent-panel-v4` screen showcases various states of the Agent Panel, including user messages, assistant responses, tool receipts, and task cards.

**1. Lab State Definition:**
The `AGENT_PANEL_V4_STATES` array in `src/devlab/designLab/v4/agentPanelV4States.ts` aggregates individual state definitions. For example, `01-vocabulary.tsx` defines states for individual "vocabulary pieces" of the Agent Panel.
```typescript
// src/devlab/designLab/v4/states/01-vocabulary.tsx
function UserCell({ withChip }: { withChip: boolean }): JSX.Element {
  const fx = useV4Fixtures()
  return (
    <Piece>
      <V4UserBubble
        text={withChip ? fx.t('agentPanelV4.fixtureUserRestyle') : fx.t('agentPanelV4.fixtureUserTrim')}
        chips={withChip ? [fx.chips.attachment] : undefined}
      />
    </Piece>
  )
}
// ... other cells
```
Sources:
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx:29-38]()
*   [src/devlab/designLab/v4/agentPanelV4States.ts]()

**2. Fixture Provisioning:**
The `useV4Fixtures` hook (`src/devlab/designLab/v4/agentPanelV4LabKit.tsx`) provides mock data and localized strings (`fx.t`) to populate the UI components. This ensures that the lab states are rendered with consistent and testable data.
Sources:
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx]()
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx:30]()

**3. Lane-Driven Fixtures:**
For more complex components like `V4ToolReceipt`, the lab uses "lane-driven fixtures" defined in `src/devlab/designLab/v4/laneDrivenFixtures.ts`. These fixtures simulate the output of the `LaneViewModel` (`src/workbench/ai/lane/laneViewModel.ts`), which is responsible for projecting raw `LaneSnapshot` data into UI-consumable `V4FlowItem`s.
```typescript
// src/devlab/designLab/v4/states/01-vocabulary.tsx
function LaneReceiptCell({ lane }: { lane: (rejectReason: string) => LaneSnapshot }): JSX.Element {
  const fx = useV4Fixtures()
  const labels = useV4Labels()
  const receipt = laneDrivenReceipt(
    lane(fx.t('agentPanelV4.slotRejectSample')),
    labViewModelLabels(fx, fx.t('agentPanelV4.fixtureReadTimeline')),
  )
  return (
    <Piece>
      <V4ToolReceipt receipt={receipt} statusLabel={labels.toolStatus[receipt.status]} undoLabel={labels.task.undo} />
    </Piece>
  )
}
```
Sources:
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx:146-157]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.ts:1-10]()
*   [src/workbench/ai/lane/laneViewModel.ts:1-20]()

This approach ensures that the visual representation in the lab accurately reflects the data processing logic of the application. The `laneDrivenReceipt` function (`src/devlab/designLab/v4/laneDrivenFixtures.ts:149`) takes a `LaneSnapshot` and `LaneViewModelLabels` to produce a `ToolReceipt` object, which is then rendered by the `V4ToolReceipt` component.

**4. Visual Regression Testing:**
The `tests/ux/design-lab/labStates.mjs` script reads the `LAB_SCREENS` registry and generates a list of all lab states. Playwright tests then visit each state in the Design Lab, capture screenshots, and compare them against stored baselines. The `calibration.json` file provides tolerance settings for these comparisons.

The `laneViewModel` (`src/workbench/ai/lane/laneViewModel.ts`) is a pure function that transforms `LaneProjection` into `V4FlowItem[]` and `ContextUsage`. Its correctness is critical for the Agent Panel's display. Tests like `src/workbench/ai/lane/laneViewModel.test.ts` and `src/devlab/designLab/v4/laneDrivenFixtures.test.ts` specifically validate this projection logic, ensuring that the data presented to the UI components is accurate.

Sources:
*   [tests/ux/design-lab/labStates.mjs:1-10]()
*   [tests/ux/design-lab/labStates.mjs:25-30]()
*   [tests/ux/design-lab/calibration.json:29-59]()
*   [src/workbench/ai/lane/laneViewModel.ts:21-28]()
*   [src/workbench/ai/lane/laneViewModel.test.ts:1-6]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.test.ts:1-10]()

### Diagram: Design Lab Data Flow

```mermaid
graph TD
    subgraph "Design Lab Server (Vite)"
        DLServer[tests/ux/design-lab/labServer.mjs] -->|Serves React App| DLApp(Design Lab React App)
    end

    subgraph "Design Lab React App"
        DLApp --> LabScreensRegistry[src/devlab/designLab/labScreens.ts::LAB_SCREENS]
        LabScreensRegistry --> ScreenA[Screen A (e.g., agent-panel-v4)]
        LabScreensRegistry --> ScreenB[Screen B (e.g., node-composer-bar)]

        ScreenA --> State1[State 1 (e.g., UserCell)]
        ScreenA --> State2[State 2 (e.g., LaneReceiptCell)]

        State1 --> useV4Fixtures[src/devlab/designLab/v4/agentPanelV4LabKit.tsx::useV4Fixtures]
        State1 --> V4UserBubble[src/workbench/ai/v4/AgentPanelV4Cards.tsx::V4UserBubble]

        State2 --> laneDrivenReceipt[src/devlab/designLab/v4/laneDrivenFixtures.ts::laneDrivenReceipt]
        laneDrivenReceipt --> LaneSnapshot(LaneSnapshot from pi-agent-core)
        laneDrivenReceipt --> labViewModelLabels[src/devlab/designLab/v4/states/01-vocabulary.tsx::labViewModelLabels]
        laneDrivenReceipt --> laneViewModel[src/workbench/ai/lane/laneViewModel.ts::laneViewModel]
        laneViewModel --> LaneProjection[electron/shared/agentLane/laneProjection.ts::projectLaneSnapshot]
        LaneProjection --> LaneSnapshot
        State2 --> V4ToolReceipt[src/workbench/ai/v4/AgentPanelV4Receipt.tsx::V4ToolReceipt]
    end

    subgraph "Visual Regression Testing"
        Playwright[Playwright Test Runner] -->|Visits Lab Screens| DLServer
        Playwright -->|Captures Screenshots| Screenshots(Captured Images)
        Playwright -->|Compares with Baselines| Baselines[tests/ux/design-lab/__baselines__]
        Playwright --> Calibration[tests/ux/design-lab/calibration.json]
        Calibration -->|Tolerance Settings| Playwright
    end

    subgraph "Unit/Integration Testing"
        laneViewModelTest[src/workbench/ai/lane/laneViewModel.test.ts] -->|Validates Projection Logic| laneViewModel
        laneDrivenFixturesTest[src/devlab/designLab/v4/laneDrivenFixtures.test.ts] -->|Validates Fixture Generation| laneDrivenReceipt
    end
```
Title: Design Lab Data Flow
Sources:
*   [src/devlab/designLab/labScreens.ts]()
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx]()
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.ts]()
*   [src/workbench/ai/lane/laneViewModel.ts]()
*   [tests/ux/design-lab/labServer.mjs]()
*   [tests/ux/design-lab/calibration.json]()
*   [src/workbench/ai/lane/laneViewModel.test.ts]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.test.ts]()

### Key Functions and Classes

Here's a breakdown of key functions and classes involved in the Design Lab and its harnesses:

| Class/Function | File | Description |
| :------------- | :--- | :---------- |
| `LAB_SCREENS` | `src/devlab/designLab/labScreens.ts` | Central registry for all design lab screens and their states. |
| `LabScreen` | `src/devlab/designLab/labScreen.ts` | Interface defining a design lab screen, including its ID, label, states, and cell dimensions. |
| `LabState` | `src/devlab/designLab/labScreen.ts` | Interface defining a specific state within a `LabScreen`, including the React element to render, its ID, label, and capture method. |
| `labPortFor(role, repoRoot)` | `tests/ux/design-lab/labServer.mjs` | Calculates a unique port for a given `role` and `repoRoot` to ensure isolated server instances. |
| `assertLabPortOwnership(role, repoRoot)` | `tests/ux/design-lab/labServer.mjs` | Verifies that the calculated port is owned by the current worktree, preventing visual tests from running against a foreign UI. |
| `calibration.json` | `tests/ux/design-lab/calibration.json` | Configuration file for visual regression testing, including pending approvals, platform calibration, viewport settings, and per-screen tolerance. |
| `laneViewModel(projection, labels)` | `src/workbench/ai/lane/laneViewModel.ts` | Pure function that transforms a `LaneProjection` (raw agent lane data) into UI-ready `V4FlowItem`s and `ContextUsage` for the Agent Panel V4. |
| `laneDrivenReceipt(laneSnapshot, labels)` | `src/devlab/designLab/v4/laneDrivenFixtures.ts` | Generates a `ToolReceipt` object by passing a `LaneSnapshot` through the `laneViewModel` projection, used for testing the Agent Panel's receipt rendering. |
| `useV4Fixtures()` | `src/devlab/designLab/v4/agentPanelV4LabKit.tsx` | React hook providing mock data, localized strings, and utility functions for Agent Panel V4 lab states. |
| `Piece` | `src/devlab/designLab/v4/agentPanelV4LabKit.tsx` | A React component used in lab states to wrap individual UI elements, often providing consistent styling or layout for visual capture. |

Sources:
*   [src/devlab/designLab/labScreens.ts]()
*   [src/devlab/designLab/labScreen.ts]()
*   [tests/ux/design-lab/labServer.mjs:74-80]()
*   [tests/ux/design-lab/labServer.mjs:139-147]()
*   [tests/ux/design-lab/calibration.json]()
*   [src/workbench/ai/lane/laneViewModel.ts:149-173]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.ts:143-149]()
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx:22]()
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx:22]()

### Diagram: Code Entity to System Role Mapping

```mermaid
graph TD
    subgraph "Design Lab System"
        A[Design Lab Server] --> B[Lab Screens Registry]
        B --> C[Individual Lab Screens]
        C --> D[Lab Kits & Fixtures]
        C --> E[UI Components]
        F[Visual Regression Tests] --> A
        F --> G[Calibration Fixtures]
    end

    subgraph "Code Entities"
        A_code[tests/ux/design-lab/labServer.mjs::labPortFor, assertLabPortOwnership]
        B_code[src/devlab/designLab/labScreens.ts::LAB_SCREENS]
        C_code[src/devlab/designLab/v4/states/01-vocabulary.tsx]
        D_code[src/devlab/designLab/v4/agentPanelV4LabKit.tsx::useV4Fixtures, Piece]
        D_code --> D_code_lane[src/devlab/designLab/v4/laneDrivenFixtures.ts::laneDrivenReceipt]
        D_code_lane --> D_code_vm[src/workbench/ai/lane/laneViewModel.ts::laneViewModel]
        E_code[src/workbench/ai/v4/AgentPanelV4Cards.tsx::V4UserBubble, V4ToolReceipt]
        F_code[Playwright Test Runner, tests/ux/design-lab/labStates.mjs]
        G_code[tests/ux/design-lab/calibration.json]
    end

    A --- A_code
    B --- B_code
    C --- C_code
    D --- D_code
    E --- E_code
    F --- F_code
    G --- G_code
```
Title: Code Entity to System Role Mapping
Sources:
*   [tests/ux/design-lab/labServer.mjs]()
*   [src/devlab/designLab/labScreens.ts]()
*   [src/devlab/designLab/v4/states/01-vocabulary.tsx]()
*   [src/devlab/designLab/v4/agentPanelV4LabKit.tsx]()
*   [src/devlab/designLab/v4/laneDrivenFixtures.ts]()
*   [src/workbench/ai/lane/laneViewModel.ts]()
*   [src/workbench/ai/v4/AgentPanelV4Cards.tsx]()
*   [src/workbench/ai/v4/AgentPanelV4Receipt.tsx]()
*   [tests/ux/design-lab/labStates.mjs]()
*   [tests/ux/design-lab/calibration.json]()

---

# Page: Generation Canvas

# Generation Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/engineering/direction-check-2026-10-10-group-layer-order.md
- docs/engineering/direction-check-storyboard-empty-group.md
- docs/fixes/2026-09-02-canvas-drag-kernel-writeback.root-cause.json
- docs/fixes/2026-10-08-canvas-explicit-delete-write-port.root-cause.json
- docs/fixes/2026-10-08-storyboard-empty-group.root-cause.json
- docs/plan/2026-08-02-shuo-backlog-execution.md
- docs/plan/2026-10-07-canvas-landing-direction-check.md
- docs/qa/2026-09-05-golden-path.md
- electron/capabilityCore/verify985PreviewPayload.test.ts
- electron/capabilityCore/verify985SingleShotRead.test.ts
- electron/projects/projectCanvasWrite.ts
- electron/projects/projectsIpc.ts
- src/devlab/designLab/shotTable/ShotTableStage.tsx
- src/devlab/designLab/shotTable/states/01-table.tsx
- src/workbench/capability/verify985SpendGate.test.ts
- src/workbench/generationCanvas/components/CanvasGroupToolbar.tsx
- src/workbench/generationCanvas/components/CanvasNavigationStack.tsx
- src/workbench/generationCanvas/components/CanvasSelectionToolbar.tsx
- src/workbench/generationCanvas/components/GenerationCanvas.tsx
- src/workbench/generationCanvas/components/GroupFrame.tsx
- src/workbench/generationCanvas/components/GroupFrameHeader.tsx
- src/workbench/generationCanvas/components/SelectionToolbarFrame.tsx
- src/workbench/generationCanvas/components/canvasControlsStructure.test.ts
- src/workbench/generationCanvas/components/useCanvasGroupActions.ts
- src/workbench/generationCanvas/components/useCanvasSelectionDrag.ts
- src/workbench/generationCanvas/events/canvasUndoJournal.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.test.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.ts
- src/workbench/generationCanvas/model/groupInputLinks.test.ts
- src/workbench/generationCanvas/model/groupInputLinks.ts
- src/workbench/generationCanvas/nodes/contactSheetLayout.test.ts
- src/workbench/generationCanvas/nodes/contactSheetLayout.ts
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.test.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.test.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.ts
- src/workbench/generationCanvas/reactFlow/canvasZoomBoundary.test.ts
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlow.css
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlowAdapter.ts
- src/workbench/generationCanvas/runner/diskWriteInterleave.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.background.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.ts
- src/workbench/generationCanvas/store/canvasDocumentCommit.ts
- src/workbench/generationCanvas/store/canvasGraphActions.ts
- src/workbench/generationCanvas/store/canvasNodeActions.ts
- src/workbench/generationCanvas/store/canvasRunActions.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.test.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.ts
- src/workbench/generationCanvas/store/canvasStoreTypes.ts
- src/workbench/generationCanvas/store/deletedNodeArrivingOutcome.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.ts
- src/workbench/generationCanvas/store/nodeRunOutcome.ts
- src/workbench/generationCanvas/store/productionCanvasHistorySignals.test.ts
- src/workbench/generationCanvas/styles/generationCanvas.css
- src/workbench/production/ProductionCanvasLandingHost.projectScope.test.tsx
- src/workbench/production/ProductionCanvasLandingHost.tsx
- src/workbench/production/productionCanvasSignals.ts
- src/workbench/production/reportReattachedShotNodes.ts
- src/workbench/project/projectPersistenceService.agentTurn.test.ts
- tests/ux/composerLifecycle.test.mjs
- tests/ux/contact-sheet.walk.mjs
- tests/ux/fixtures/composer-lifecycle-harness.tsx
- tests/ux/fixtures/selection-drag-lifecycle-harness.tsx
- tests/ux/full-walk/escapeLedger/AUD-20261005-15.json
- tests/ux/full-walk/escapeLedger/AUD-20261005-18.json
- tests/ux/grouping-optimization.walk.mjs
- tests/ux/selection-drag-lifecycle.test.mjs

</details>



The **Generation Canvas** is a node-based visual workspace designed for spatial storytelling and AI asset generation. It serves as the "Director's Workbench," where users arrange scripts, characters, scenes, and generated media into a cohesive visual graph. The canvas architecture supports infinite panning, high-performance viewport virtualization, and a robust event-driven state management system that bridges natural language intents with structured generation tasks.

## Workspace Architecture

The canvas is implemented as a layered React environment. The `GenerationCanvas` component acts as the primary shell, managing the viewport transform (pan/zoom) and coordinating between nodes, edges, and group frames. The core rendering is handled by `GenerationCanvasReactFlow` [src/workbench/generationCanvas/components/GenerationCanvas.tsx:9-11](), which integrates with the `@xyflow/react` library [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:13]().

### System Mapping: UI to Code Entities

The following diagram maps the visual elements of the Generation Canvas to their corresponding implementations in the codebase.

```mermaid
graph TD
    subgraph "UI Layer (React Flow)"
        GenerationCanvas_tsx["src/workbench/generationCanvas/components/GenerationCanvas.tsx"]
        GenerationCanvasReactFlow_tsx["src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx"]
        GenerationCanvasReactFlowViewport_tsx["src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx"]
        ReactFlowComponent["ReactFlow (from @xyflow/react)"]
    end

    subgraph "Canvas State & Logic"
        useGenerationCanvasStore_ts["src/workbench/generationCanvas/store/generationCanvasStore.ts"]
        canvasNodeActions_ts["src/workbench/generationCanvas/store/canvasNodeActions.ts"]
        canvasGraphActions_ts["src/workbench/generationCanvas/store/canvasGraphActions.ts"]
        canvasUndoJournal_ts["src/workbench/generationCanvas/events/canvasUndoJournal.ts"]
    end

    subgraph "Visual Components"
        BaseGenerationNode_tsx["src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx"]
        GroupFrame_tsx["src/workbench/generationCanvas/components/GroupFrame.tsx"]
        CanvasToolbar_tsx["src/workbench/generationCanvas/components/CanvasToolbar.tsx"]
        CanvasBatchConnectionLine_tsx["src/workbench/generationCanvas/reactFlow/CanvasBatchConnectionLine.tsx"]
    end

    GenerationCanvas_tsx --> GenerationCanvasReactFlow_tsx
    GenerationCanvasReactFlow_tsx --> GenerationCanvasReactFlowViewport_tsx
    GenerationCanvasReactFlowViewport_tsx --> ReactFlowComponent
    ReactFlowComponent -- "Renders Nodes" --> BaseGenerationNode_tsx
    ReactFlowComponent -- "Renders Edges" --> CanvasBatchConnectionLine_tsx
    ReactFlowComponent -- "Renders Groups" --> GroupFrame_tsx
    GenerationCanvasReactFlow_tsx -- "Uses" --> useGenerationCanvasStore_ts
    useGenerationCanvasStore_ts --> canvasNodeActions_ts
    useGenerationCanvasStore_ts --> canvasGraphActions_ts
    useGenerationCanvasStore_ts --> canvasUndoJournal_ts
    GenerationCanvasReactFlow_tsx -- "Includes" --> CanvasToolbar_tsx
```
**Sources:** [src/workbench/generationCanvas/components/GenerationCanvas.tsx:9-11](), [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:13](), [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:5-16](), [src/workbench/generationCanvas/store/generationCanvasStore.ts:46](), [src/workbench/generationCanvas/store/canvasNodeActions.ts](), [src/workbench/generationCanvas/store/canvasGraphActions.ts](), [src/workbench/generationCanvas/events/canvasUndoJournal.ts](), [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx](), [src/workbench/generationCanvas/components/GroupFrame.tsx](), [src/workbench/generationCanvas/components/CanvasToolbar.tsx:1](), [src/workbench/generationCanvas/reactFlow/CanvasBatchConnectionLine.tsx:1]()

For details on the viewport, gestures, and coordinate systems, see [Canvas Components & Viewport](#4.1).

## Node & Edge System

Nomi uses a polymorphic node system where a single `BaseGenerationNode` shell wraps specialized rendering logic determined by the node's `kind` (e.g., `image`, `video`, `audio`, `whiteboard`). The `GenerationCanvasReactFlowViewport` component is responsible for rendering these nodes and edges using `nodeTypes` and `edgeTypes` [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:30-31]().

### Node Types and Rendering
Nodes are categorized by their `RenderKind`, resolved via `resolveNodeVisualSize` [src/workbench/generationCanvas/store/canvasNodeActions.ts:8]().
*   **Card Nodes:** High-fidelity media nodes (Character, Scene, Prop) with integrated generation controls.
*   **Utility Nodes:** `TextDocumentNode` for scripts and `AudioStripNode` for soundscapes.
*   **Interactive Nodes:** `WhiteboardCardBody` for sketching and `Scene3DEditor` for 3D staging.

### Edge Relationships
Edges represent data flow and semantic relationships (e.g., a character node providing a visual reference to a video node). The `generation-canvas-v2__edge-path` CSS class [src/workbench/generationCanvas/styles/generationCanvas.css:203]() defines the visual style of edges. Edges can have different `mode` values, such as `reference` or `composition_ref` [src/workbench/generationCanvas/store/canvasStoreTypes.ts:107](), which dictate their semantic meaning.

```mermaid
graph LR
    subgraph "Generation Canvas Node"
        Node["GenerationCanvasNode"]
        Kind["kind (e.g., 'image', 'text')"]
        Meta["meta (archetype, modeId)"]
    end
    
    subgraph "Generation Canvas Edge"
        Edge["GenerationCanvasEdge"]
        Source["source: string (Node ID)"]
        Target["target: string (Node ID)"]
        Mode["mode: GenerationCanvasEdgeMode"]
    end
    
    Node -- "Connects to" --> Edge
    Edge -- "Connects to" --> Node
    Kind -- "Determines rendering" --> Node
    Meta -- "Influences generation" --> Node
    Mode -- "Defines relationship" --> Edge

    style Node fill:#fff,stroke:#333,stroke-width:2px
    style Edge fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [src/workbench/generationCanvas/store/canvasStoreTypes.ts:6-15](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:8](), [src/workbench/generationCanvas/styles/generationCanvas.css:203](), [src/workbench/generationCanvas/store/canvasStoreTypes.ts:107]()

For details on node plugins and rendering, see [Node System & Rendering](#4.2). For specialized nodes, see [3D Director's Workbench (Scene3D)](#4.3).

## State Management & Persistence

The canvas state is managed by a **Zustand** store (`useGenerationCanvasStore`) [src/workbench/generationCanvas/store/generationCanvasStore.ts:46]() using a slice-based architecture. It handles node positioning, graph topology, and selection states. Actions are categorized by their `CanvasActionLayer` (e.g., `session`, `edit`, `fact:landing`, `fact:run`, `document`) [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21](), which dictates how they interact with pending proposals and undo history.

| Action Category | Key Functions | Responsibility |
| :--- | :--- | :--- |
| **Node Actions** | `addNode`, `moveNode`, `deleteNode` [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-95]() | Basic CRUD and spatial placement. |
| **Graph Actions** | `connectNodes`, `disconnectEdge` [src/workbench/generationCanvas/store/canvasGraphActions.ts:101-105]() | Managing relationships and references. |
| **Persistence** | `readDocumentSnapshot`, `applyEventTail` [src/workbench/generationCanvas/store/canvasStoreTypes.ts:239]() | Serialization and crash recovery. |
| **Layout** | `tidyCategory` [src/workbench/generationCanvas/store/canvasNodeActions.ts:85]() | Automated grid-based organization. |

**Sources:** [src/workbench/generationCanvas/store/generationCanvasStore.ts:46](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-95](), [src/workbench/generationCanvas/store/canvasGraphActions.ts:101-105](), [src/workbench/generationCanvas/store/canvasStoreTypes.ts:239](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:85]()

### Event Replay and Undo
The system uses an event-log pattern for undo/redo and persistence. Every mutation emits a `CanvasGesture` event [src/workbench/generationCanvas/events/canvasEventEmitter.ts:19](), which is processed by the `canvasEventReducer` to update the projection. The `pushUndoSnapshot` function [src/workbench/generationCanvas/events/canvasUndoJournal.ts:16]() is used to create undo points.

For details on the store and event journal, see [Canvas Store & State Management](#4.4).

## Generation Pipeline Integration

The canvas is not just a visual tool but an execution engine. Nodes represent **Generation Tasks**. The `generationNodeExecutor` resolves dependencies across the graph, ensuring that a "Character" node is generated before the "Video" node that references it.

*   **Reference Slots:** Nodes have specific slots (e.g., `first_frame`) that are filled by edges.
*   **Archetype Projection:** Parameters are projected from the node's `meta` and connected references into vendor-specific API calls.
*   **Batch Execution:** The `generationRunController` manages the lifecycle from `pending` to `running` to `success` or `error`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent (e.g., 'Generate a scene')"]
        Prompt["Prompt (Text)"]
    end

    subgraph "Canvas Entity Space"
        GenerationCanvasNode["GenerationCanvasNode"]
        GenerationCanvasEdge["GenerationCanvasEdge"]
        NodeMeta["Node.meta (Archetype, Mode)"]
        ReferenceSlots["Reference Slots (e.g., 'character_ref')"]
    end

    subgraph "Code Entity Space"
        generationNodeExecutor["generationNodeExecutor (src/workbench/generationCanvas/runner/generationNodeExecutor.ts)"]
        generationRunController["generationRunController (src/workbench/generationCanvas/runner/generationRunController.ts)"]
        archetypeForNode["archetypeForNode (src/workbench/generationCanvas/agent/referenceEdgeCapability.ts)"]
        resolveTargetModeForEdge["resolveTargetModeForEdge (src/workbench/generationCanvas/agent/referenceEdgeCapability.ts)"]
        catalogTaskActions_Resolve["catalogTaskActions/Resolve (src/workbench/generation/catalogTaskActions.ts)"]
    end

    UserIntent --> Prompt
    Prompt --> GenerationCanvasNode
    GenerationCanvasNode -- "Defines task" --> generationNodeExecutor
    GenerationCanvasEdge -- "Connects references" --> GenerationCanvasNode
    GenerationCanvasNode -- "Provides context" --> generationRunController
    NodeMeta -- "Guides generation" --> archetypeForNode
    GenerationCanvasEdge -- "Influences" --> resolveTargetModeForEdge
    generationNodeExecutor -- "Executes" --> catalogTaskActions_Resolve
    generationRunController -- "Manages lifecycle" --> generationNodeExecutor
    archetypeForNode -- "Determines capabilities" --> catalogTaskActions_Resolve
    resolveTargetModeForEdge -- "Adjusts node mode" --> GenerationCanvasNode
```
**Sources:** [src/workbench/generationCanvas/runner/generationNodeExecutor.ts](), [src/workbench/generationCanvas/runner/generationRunController.ts](), [src/workbench/generationCanvas/agent/referenceEdgeCapability.ts:5-6](), [src/workbench/generation/catalogTaskActions.ts]()

For details on task execution and parameter resolution, see [Generation Runner & Task Execution](#4.5).

---

# Page: Canvas Components & Viewport

# Canvas Components & Viewport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/mockups/canvas-image-preview-and-rename.html
- docs/engineering/concept-owners/input.held-modifier-truth.json
- docs/engineering/direction-check-2026-10-10-group-layer-order.md
- docs/fixes/2026-09-02-canvas-drag-kernel-writeback.root-cause.json
- docs/fixes/2026-09-02-canvas-offcanvas-rerender.root-cause.json
- docs/fixes/2026-09-05-canvas-perf-marquee-autopan.root-cause.json
- docs/fixes/2026-09-06-canvas-selection-overlay-context-menu.root-cause.json
- docs/fixes/2026-09-10-skillui-composer-input.root-cause.json
- docs/fixes/2026-10-05-canvas-high-frequency-projection.root-cause.json
- docs/fixes/2026-10-10-stuck-modifier-key.root-cause.json
- docs/lessons/canvas-perf-budget-calibrated-on-macos-fails-on-linux.md
- docs/lessons/canvas-perf-red-read-which-assertion-failed.md
- docs/plan/2026-07-18-feedback-remediation.md
- docs/plan/2026-08-02-shuo-backlog-execution.md
- docs/plan/2026-08-08-canvas-edge-label-focus.md
- docs/plan/2026-08-16-v0.20.0-release.md
- docs/plan/2026-08-20-comfyui-generic-inputs.md
- docs/plan/2026-09-08-walkthrough-runtime-diet.md
- docs/plan/2026-09-10-skillui-composer-cifix.md
- docs/plan/skillui-cifix-evidence/after-effects-ci.png
- docs/plan/skillui-cifix-evidence/after-input-ci.png
- docs/plan/skillui-cifix-evidence/before.png
- docs/plan/skillui-cifix-evidence/before.txt
- docs/plan/skillui-cifix-evidence/group-before.txt
- docs/plan/skillui-cifix-evidence/red-original-height.txt
- docs/qa/2026-09-05-golden-path.md
- electron/catalog/catalogMigrateV5.test.ts
- electron/catalog/relayImageEditMigration.ts
- scripts/check-canvas-gesture-determinism.mjs
- src/ui/input/heldModifierReconciler.test.ts
- src/ui/input/heldModifierReconciler.ts
- src/workbench/generationCanvas/components/CanvasArrivalHint.tsx
- src/workbench/generationCanvas/components/CanvasGroupToolbar.tsx
- src/workbench/generationCanvas/components/CanvasNavigationStack.tsx
- src/workbench/generationCanvas/components/CanvasSelectionToolbar.tsx
- src/workbench/generationCanvas/components/GroupFrame.tsx
- src/workbench/generationCanvas/components/GroupFrameHeader.tsx
- src/workbench/generationCanvas/components/SelectionToolbarFrame.tsx
- src/workbench/generationCanvas/components/canvasArrivalModel.ts
- src/workbench/generationCanvas/components/canvasControlsStructure.test.ts
- src/workbench/generationCanvas/components/useCanvasGroupActions.ts
- src/workbench/generationCanvas/components/useCanvasSelectionDrag.ts
- src/workbench/generationCanvas/model/groupInputLinks.test.ts
- src/workbench/generationCanvas/model/groupInputLinks.ts
- src/workbench/generationCanvas/nodes/ProductionShotPlaceholder.tsx
- src/workbench/generationCanvas/nodes/contactSheetLayout.test.ts
- src/workbench/generationCanvas/nodes/contactSheetLayout.ts
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.test.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.ts
- src/workbench/generationCanvas/reactFlow/canvasZoomBoundary.test.ts
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlow.css
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlowAdapter.ts
- src/workbench/generationCanvas/spend/spendConfirmPolicy.test.ts
- src/workbench/generationCanvas/spend/spendQuoteCard.test.ts
- src/workbench/generationCanvas/styles/generationCanvas.css
- tests/ux/_shell.mjs
- tests/ux/at-mention-edge.walk.mjs
- tests/ux/canvas-context-menu-click.walk.mjs
- tests/ux/canvas-drag-pan-gestures.walk.mjs
- tests/ux/canvas-edge-disconnect.walk.mjs
- tests/ux/canvas-handle-menus.walk.mjs
- tests/ux/canvas-image-preview-and-rename.e2e.mjs
- tests/ux/canvas-marquee-group.walk.mjs
- tests/ux/canvas-node-context-menu.walk.mjs
- tests/ux/canvas-perf/advisoryMetrics.mjs
- tests/ux/canvas-perf/advisoryMetrics.test.mjs
- tests/ux/canvas-perf/devRendererServer.mjs
- tests/ux/canvas-perf/dragScenarios.mjs
- tests/ux/canvas-perf/gestureGeometry.mjs
- tests/ux/canvas-perf/gestureGeometry.test.mjs
- tests/ux/canvas-perf/offCanvasRenderProbe.mjs
- tests/ux/canvas-perf/offCanvasRenderProbe.test.mjs
- tests/ux/canvas-performance-benchmark.e2e.mjs
- tests/ux/canvas-real-suite.mjs
- tests/ux/canvas-real-suite.test.mjs
- tests/ux/canvas-s5-walkthrough.walk.mjs
- tests/ux/canvas-shortcuts.walk.mjs
- tests/ux/canvas-stuck-modifier.walk.mjs
- tests/ux/composerLifecycle.test.mjs
- tests/ux/contact-sheet.walk.mjs
- tests/ux/feedback-batch-hardening.walk.mjs
- tests/ux/fixtures/canvas-performance-fixture.mjs
- tests/ux/fixtures/composer-lifecycle-harness.tsx
- tests/ux/fixtures/selection-drag-lifecycle-harness.tsx
- tests/ux/group-baseline.walk.mjs
- tests/ux/group-ports.walk.mjs
- tests/ux/group-reference-direction.walk.mjs
- tests/ux/grouping-optimization.walk.mjs
- tests/ux/grouping-real-media.walk.mjs
- tests/ux/memory.e2e.mjs
- tests/ux/node-params-and-version-pill.walk.mjs
- tests/ux/p4-s5-canvas-landing.e2e.mjs
- tests/ux/perf-results/canvas-s3-verify-dev2.json
- tests/ux/selection-drag-lifecycle.test.mjs
- tests/ux/text-node-agent-undo-and-describe.walk.mjs

</details>



The Generation Canvas in Nomi is a sophisticated node-based visual workspace tailored for AI generation tasks. This page dives deeply into its component structure, viewport management, user interactions, integration with React Flow, group framing, and benchmarking of canvas performance.

---

## 4.1 Purpose and Scope

This document covers:

- The `GenerationCanvas.tsx` shell as the main UI canvas host.
- Integration with React Flow (`@xyflow/react`) as the rendering and interaction kernel.
- Core UI components: `CanvasToolbar`, `GroupFrame`.
- Viewport gesture handling: pan, zoom, auto-pan during marquee selection.
- Selection models including marquee and multi-node selection.
- Layer order and DOM compositing management to avoid occlusion by Chrome UI.
- Canvas rendering performance benchmarks ensuring smooth user experience under stress.

---

## 1. GenerationCanvas.tsx Shell & React Flow Integration

`GenerationCanvas.tsx` serves as the React component shell for the generation canvas. It orchestrates core subcomponents such as viewport, edges, nodes, groups, and toolbars. Its rendering model is layered, separating the **Stage** (viewport container) from the **Canvas** (infinite plane of nodes and edges).

### React Flow Kernel

The rendering and primary user interaction is delegated to `@xyflow/react` (a React Flow fork), which manages:

- Nodes and edges as React Flow elements with internal positioning and drag state.
- Viewport transform: pan and zoom with built-in animation support.
- Selection and marquee rectangle handling.
- Connection initiation/termination gestures.

The main React Flow integration is implemented in `GenerationCanvasReactFlow.tsx` which is lazily pulled into the shell. It maintains refs tracking drag state, keyboard-move state, drag draft nodes (positions during drag not committed yet), and selection [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:1-120]().

The shell sets up `ReactFlowProvider` and increments state hooks for controls. It invokes effects for paste placement, drag lease management, and synchronizes node positions with the store [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:90-113]().

### GenerationCanvas Component Structure

- **Stage Layer**: The container with grid background and grab cursor for pan [src/workbench/generationCanvas/styles/generationCanvas.css:1-12]().
- **Canvas Transform Layer**: Applies combined `translate(x, y) scale(zoom)` transforms to all canvas elements [src/workbench/generationCanvas/styles/generationCanvas.css:21-25]().
- **Edges Layer**: SVG rendering of curved connections between nodes.
- **Nodes Layer**: React Flow nodes wrapping generation nodes.
- **GroupFrame Components**: Render boundary boxes for node groups behind nodes.

This mapped layering avoids common canvas z-index issues and supports performant compositing [src/workbench/generationCanvas/components/GenerationCanvas.tsx:20]().

---

## 2. CanvasToolbar & GroupFrame UI Components

### CanvasToolbar

The toolbar provides node creation shortcuts and zoom controls:

- Nodes can be added of different types (image, clip, text, audio).
- Viewport zoom slider with reset button.
- Canvas layout actions like "tidy nodes" and group management.

The toolbar communicates with the store to add nodes and trigger viewport effects.

### GroupFrame

GroupFrames visually encompass collections of nodes with:

- A boundary box rendered behind nodes.
- A header label that supports drag-to-move all contained nodes.
- Collapse/expand toggles to simplify complex canvas layouts.

Dragging the GroupFrame header moves its member nodes as a batch, implemented via store actions like `moveGroupNodes` for node position updates [src/workbench/generationCanvas/components/GroupFrame.tsx:30-110]().

The GroupFrame coordinates with the selection and marquee mechanism for multi-node grouping and interaction.

---

## 3. Viewport Gestures: Pan, Zoom, Marquee Selection

### Pan & Zoom

Handled primarily inside React Flow with:

- Mouse wheel (zoom + pan with modifiers).
- Space + Drag or middle-button drag for pan.
- Smooth animations on discrete viewport changes (e.g., Fit View).

Zooming preserves the anchor point under the cursor by adjusting offsets appropriately [src/workbench/generationCanvas/components/useCanvasViewportGestures.ts:120-145]().

### Marquee Selection

Drag with left mouse on blank canvas triggers an area selection rectangle (marquee selection):

- All nodes intersecting the marquee box become selected.
- Allows shift-key multi-selection.
- Auto-pan triggers when dragging near viewport edges (within 40px margin), so marquee can expand beyond current view [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:130-160]().

### Drag-to-Connect Edges

Users drag from connection handles on nodes to create edges:

- Dragging produces a preview dashed edge.
- On release, target detection via DOM hit testing (`data-node-id`) adds the edge to store [src/workbench/generationCanvas/components/useDragToConnect.ts:40-60]().

### Gesture Isolation

Complexity is managed by lightweight refs:

- `dragLeaseRef` captures pan/drag ownership.
- `keyboardMoveScopeRef` tracks currently keyboard-moved nodes.

The pointer event handlers carefully separate auxiliary pan (middle/right button drag or space+left) from primary drag gestures to prevent event swallowing [src/workbench/generationCanvas/reactFlow/useGenerationCanvasReactFlowPointer.ts:100-140]().

---

## 4. Layer Order & Chrome UI Occlusion

Layer priority is critical for user interaction fluidity:

- Nodes have z-index 2 by default.
- Selected nodes gain higher z-index for visibility of overlays.
- Connection handles have layered z-indices to avoid obscuring hit areas [src/workbench/generationCanvas/reactFlow/generationCanvasReactFlow.css:20-160]().

Chrome browser native UI, like autocomplete popups and tooltips, can occlude parts of the canvas. This is mitigated by applying `will-change: transform` and isolating compositing layers so React Flow transform elements avoid repaints during pan/zoom.

---

## 5. Canvas Performance Benchmarks

Performance has been systematically benchmarked using the extensive test suite under `tests/ux` tailored for the canvas. Critical scenarios tested include:

- Node dragging with images and video nodes.
- Marquee selection with large node counts.
- Zoom slider dragging and wheel zoom.
- Complex edge rendering with dense graphs.
- Group frame dragging with multi-node sets.

Benchmarks report render frame durations, dropped frames, and responsiveness under simulated throttled CPU conditions. The benchmarks identify performance bottlenecks and validate render optimizations involving memoization, selective re-renders, and offscreen compositing [tests/ux/canvas-performance-benchmark.e2e.mjs:1-137](), [tests/ux/canvas-drag-pan-gestures.walk.mjs:1-142](), [tests/ux/group-ports.walk.mjs:1-140]().

---

## Architecture Diagrams

### Canvas Component Mapping to Code Entities

```mermaid
graph TD
  Stage["Stage (Screen Container)"]
  Canvas["Canvas (World Space)"]
  UIComponents["UI Components"]
  
  GenerationCanvas["GenerationCanvas.tsx"]
  ReactFlowHost["GenerationCanvasReactFlow.tsx"]
  CanvasToolbar["CanvasToolbar.tsx"]
  GroupFrameComp["GroupFrame.tsx"]
  EdgeLayerComp["CanvasEdgeLayer.tsx"]
  NodeComp["BaseGenerationNode.tsx"]

  StyleStage["generationCanvas.css (Stage)"]
  StyleReactFlow["generationCanvasReactFlow.css"]
  
  Stage -->|Hosts| GenerationCanvas
  GenerationCanvas -->|Hosts React Flow| ReactFlowHost
  GenerationCanvas -->|Includes| CanvasToolbar
  GenerationCanvas -->|Includes| GroupFrameComp
  
  ReactFlowHost -->|Renders EDGE & NODE layers| EdgeLayerComp
  ReactFlowHost --> NodeComp
  EdgeLayerComp -->|Bezier paths| StyleReactFlow
  GenerationCanvas --> StyleStage
  
  UIComponents --> CanvasToolbar
  UIComponents --> GroupFrameComp

  classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px
  class GenerationCanvas,ReactFlowHost,CanvasToolbar,GroupFrameComp,EdgeLayerComp,NodeComp code
```

### Interaction Flow: Gestures → State → Rendering

```mermaid
sequenceDiagram
    participant User
    participant ReactFlow as React Flow Kernel
    participant CanvasStore as generationCanvasStore
    participant CanvasShell as GenerationCanvas.tsx

    User->>ReactFlow: Pan/Zoom Gestures (wheel, drag)
    ReactFlow->>CanvasStore: Update viewport state (offset, zoom)
    CanvasStore-->>ReactFlow: Viewport updates
    ReactFlow->>CanvasShell: Render with new viewport transform

    User->>CanvasShell: Node drag start
    CanvasShell->>CanvasStore: Mark node as dragging
    CanvasStore-->>ReactFlow: Update node position (with drag draft)
    ReactFlow->>CanvasShell: Re-render nodes at draft positions

    User->>CanvasShell: Drag-to-connect from Node Handle
    CanvasShell->>CanvasStore: Begin edge creation (pendingConnectionSource)
    User->>CanvasShell: Drop on Target Node
    CanvasShell->>CanvasStore: Finalize edge addition

    User->>CanvasShell: Marquee selection drag on blank
    CanvasShell->>CanvasStore: Update selected node ids in rectangle
```

---

## Summary

The Generation Canvas uses a layered React Flow-based architecture with central state management for node/edge data and viewport transform. The coordinate system differentiates logical canvas space from screen space with smooth pan/zoom gestures. Group frames allow logical grouping with batch moves. Performance tuning and gesture isolation maintain a responsive UI under heavy graph loads. Systematic benchmarks confirm stable rendering and interaction performance.

---

**Sources:**  
- [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:1-120]()  
- [src/workbench/generationCanvas/components/GenerationCanvas.tsx:20]()  
- [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:1-175]()  
- [src/workbench/generationCanvas/components/GroupFrame.tsx:30-110]()  
- [src/workbench/generationCanvas/components/useCanvasViewportGestures.ts:1-155]()  
- [src/workbench/generationCanvas/components/useDragToConnect.ts:1-60]()  
- [src/workbench/generationCanvas/reactFlow/generationCanvasReactFlow.css:1-160]()  
- [src/workbench/generationCanvas/styles/generationCanvas.css:1-53]()  
- [tests/ux/canvas-performance-benchmark.e2e.mjs:1-137]()  
- [tests/ux/canvas-drag-pan-gestures.walk.mjs:1-142]()  
- [tests/ux/group-ports.walk.mjs:1-140]()

---

# Page: Node System & Rendering

# Node System & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-21-canvas-overlay-chrome-and-editor-echo-structure.md
- docs/audit/2026-09-21-config-read-failure-has-no-owner.md
- docs/design/2026-10-08-approved-designs.md
- docs/design/mockups/2026-08-02-control-hierarchy-v1.html
- docs/design/mockups/2026-08-02-control-hierarchy-v2.html
- docs/design/mockups/2026-08-02-control-hierarchy-v3.html
- docs/design/mockups/2026-08-02-real-ui/01-library.png
- docs/design/mockups/2026-08-02-real-ui/02-canvas-full.png
- docs/design/mockups/2026-08-02-real-ui/03-preview.png
- docs/design/mockups/2026-08-02-real-ui/04-scene3d.png
- docs/engineering/direction-check/2026-10-10-video-frame-capture.md
- docs/evidence/2026-10-08-canvas-handles/edge-04-group-line-selected-zh.png
- docs/evidence/2026-10-10-empty-node-ratios/en-dark.png
- docs/evidence/2026-10-10-empty-node-ratios/zh-light.png
- docs/evidence/2026-10-11-canvas-ux-8/s5-grid-overlay-zh-light.png
- docs/fixes/2026-09-21-composer-bottom-dock-overlap.root-cause.json
- docs/fixes/2026-09-21-composer-footer-chip-clipping.root-cause.json
- docs/fixes/2026-09-21-config-never-silently-lost.root-cause.json
- docs/fixes/2026-10-06-canvas-node-shell-rerender-on-drag.root-cause.json
- docs/fixes/2026-10-06-floating-toolbar-update-loop.root-cause.json
- docs/fixes/2026-10-06-popup-covers-trigger.root-cause.json
- docs/fixes/2026-10-06-remove-background-download.root-cause.json
- docs/fixes/2026-10-08-video-frame-node-landing.root-cause.json
- docs/fixes/2026-10-10-empty-node-ratios.root-cause.json
- docs/plan/2026-06-21-cto-audit-batch.md
- docs/plan/2026-08-02-control-hierarchy-audit.md
- docs/plan/2026-08-06-task-panel-entry-regression.md
- docs/plan/2026-08-20-grid-split-freeze.md
- docs/plan/2026-09-08-menu-primitive-inventory.md
- docs/plan/2026-10-06-floating-toolbar-update-loop.md
- docs/plan/2026-10-06-node-quick-actions-round2-direction-check.md
- docs/plan/2026-10-10-empty-node-ratios.md
- docs/superpowers/plans/2026-08-06-canvas-control-clarity.md
- docs/superpowers/plans/2026-08-25-video-node-audio-playback.md
- docs/superpowers/specs/2026-08-06-canvas-control-clarity-design.md
- electron/assets/projectCacheFile.ts
- electron/catalog/catalogFileAccess.ts
- electron/video/clampSeekSeconds.test.ts
- electron/video/extractVideoFrame.ts
- scripts/check-vocabularies-baseline.node-test.mjs
- scripts/vocabularies-baseline.json
- src/design/menu.structure.test.ts
- src/devlab/designLab/canvasFrame/states/02-shot-label.tsx
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosLabKit.tsx
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosStates.tsx
- src/devlab/designLab/emptyNodeRatios/labRatios.test.ts
- src/devlab/designLab/emptyNodeRatios/labRatios.ts
- src/devlab/designLab/emptyNodeRatios/states/01-overview.tsx
- src/devlab/designLab/labCanvasViewport.tsx
- src/devlab/designLab/primitivesMenu/primitivesMenuStates.tsx
- src/devlab/designLab/primitivesMenu/states/01-menu.tsx
- src/devlab/designLab/videoDepth/states/01-depth-action.tsx
- src/devlab/designLab/videoDepth/videoDepthLabKit.tsx
- src/devlab/designLab/videoDepth/videoDepthStates.tsx
- src/devlab/designLab/videoNodeNext/videoNodeNextCopy.ts
- src/devlab/designLab/videoNodeNext/videoNodeNextToolbarKit.tsx
- src/lib/removeBackground.ts
- src/lib/removeBackground.worker.ts
- src/lib/removeBackgroundDownload.test.ts
- src/lib/removeBackgroundDownload.ts
- src/lib/removeBackgroundModelSource.test.ts
- src/lib/removeBackgroundModelSource.ts
- src/media/VideoPlaybackStatusOverlay.tsx
- src/media/useVideoPlaybackHeal.ts
- src/workbench/generation/workspaceBottomDocks.ts
- src/workbench/generationCanvas/components/canvasNodeLevelOfDetail.test.ts
- src/workbench/generationCanvas/components/canvasNodeLevelOfDetail.ts
- src/workbench/generationCanvas/model/derivedOutput.test.ts
- src/workbench/generationCanvas/model/derivedOutput.ts
- src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx
- src/workbench/generationCanvas/nodes/NodeFloatingToolbar.test.ts
- src/workbench/generationCanvas/nodes/NodeFloatingToolbar.tsx
- src/workbench/generationCanvas/nodes/NodeLabelRow.tsx
- src/workbench/generationCanvas/nodes/NodeMediaPreviewDialog.tsx
- src/workbench/generationCanvas/nodes/NodeResultDownloadButton.tsx
- src/workbench/generationCanvas/nodes/NodeVideoFrameToolbar.tsx
- src/workbench/generationCanvas/nodes/NodeVideoPlaybackGuard.tsx
- src/workbench/generationCanvas/nodes/PanoramaUploadFallback.tsx
- src/workbench/generationCanvas/nodes/ToolbarActionMenu.tsx
- src/workbench/generationCanvas/nodes/anchoredPlacement.test.ts
- src/workbench/generationCanvas/nodes/anchoredPlacement.ts
- src/workbench/generationCanvas/nodes/extractVideoFrameProjectContext.test.ts
- src/workbench/generationCanvas/nodes/extractVideoFrameToNode.ts
- src/workbench/generationCanvas/nodes/floatingToolbarClamp.test.ts
- src/workbench/generationCanvas/nodes/floatingToolbarClamp.ts
- src/workbench/generationCanvas/nodes/flowNodeRenderGate.ts
- src/workbench/generationCanvas/nodes/localImageOpPhase.ts
- src/workbench/generationCanvas/nodes/nodeSizing.aspectRatio.test.ts
- src/workbench/generationCanvas/nodes/nodeSizing.ts
- src/workbench/generationCanvas/nodes/nodeSizing.visualSize.test.ts
- src/workbench/generationCanvas/nodes/nodeVideoPlayback.test.ts
- src/workbench/generationCanvas/nodes/nodeVideoPlayback.ts
- src/workbench/generationCanvas/nodes/render/AudioStripNode.tsx
- src/workbench/generationCanvas/nodes/render/CardCommon.test.ts
- src/workbench/generationCanvas/nodes/render/CardCommon.tsx
- src/workbench/generationCanvas/nodes/render/CharacterCardNode.tsx
- src/workbench/generationCanvas/nodes/render/ImageCropGridActionBar.tsx
- src/workbench/generationCanvas/nodes/render/ImageCropGridOverlay.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.test.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx
- src/workbench/generationCanvas/nodes/render/PropCardNode.tsx
- src/workbench/generationCanvas/nodes/render/SceneCardNode.tsx
- src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx
- src/workbench/generationCanvas/nodes/render/cropGridGeometry.test.ts
- src/workbench/generationCanvas/nodes/render/cropGridGeometry.ts
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.test.ts
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.ts
- src/workbench/generationCanvas/nodes/useNodeImageEditing.ts
- src/workbench/generationCanvas/nodes/useNodeVideoPreviewIntent.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardCardBody.tsx
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardDrawingTool.tsx
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowNodes.tsx
- src/workbench/generationCanvas/reactFlow/generationFlowNodeMemo.test.ts
- src/workbench/preview/previewExportRequest.ts
- tests/ux/canvas-magnetic-handle.walk.mjs
- tests/ux/canvas-toolbar-open-select.walk.mjs
- tests/ux/composer-overlap-and-fast-typing.walk.mjs
- tests/ux/design-lab-depth-action.walk.mjs
- tests/ux/full-walk/escapeLedger/USER-20261010-empty-node-ratio.json
- tests/ux/ia-audit-shots.walk.mjs
- tests/ux/image-grid-split-freeze.walk.mjs
- tests/ux/node-toolbar-one-row.walk.mjs
- tests/ux/real-user-long-video.e2e.mjs
- tests/ux/real-user-long-video.manifest.json
- tests/ux/remove-background.walk.mjs
- tests/ux/shot-table-vision-leg.walk.mjs
- tests/ux/video-depth-real-task.walk.mjs
- tests/ux/video-frame-capture.walk.mjs
- tests/ux/video-playback-heal.walk.mjs

</details>



The Node System is the visual and functional core of the Generation Canvas in Nomi. It provides a unified shell (`BaseGenerationNode`) to render and manage diverse node types such as AI-generated images, videos, 3D models, text, audio, and whiteboards. This system ensures consistent behaviors for user interactions like selection, dragging, resizing, connection, and lifecycle management, while supporting specialized rendering for different content types.

This page offers a high-level overview of the Node System architecture and rendering mechanics. Detailed implementation and user-facing features are covered in child pages such as **Node Composer & Parameter Controls** and **Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact)**.

---

## 1. BaseGenerationNode Shell & Node Plugin Registry

At the heart of the node system is the `BaseGenerationNode` React component which acts as the **common shell** for all generation canvas nodes:

- It provides **interaction handling** including drag, resize, selection, and focus flashing.
- It manages **node relationships** such as provenance display (showing origin of generated nodes), mounting derived cards, and validating upstream/downstream node links.
- It orchestrates the **rendering logic** by resolving the node's rendering kind and mounting the appropriate card body (character, scene, prop, audio, text, etc.).
- It handles **lifecycle overlays** and error reports, manages version cards, and supports media editing features (image crop, rotation, background removal).
- It attaches **floating toolbars** relevant to node type and selected state (e.g., image editing controls or video frame capture tools).
- It integrates with hooks like `useNodeImageEditing` for image operations and `useNodeDragResize` for resizing behavior.

The node shell also leverages a **node plugin registry** (`GENERATION_NODE_PLUGIN_BY_KIND`) that maps each node kind to metadata, including the React component used for rendering its body, and rules for input/output connections.

### ResolveRenderKind Dispatcher

The `resolveNodeRenderKind` function takes the node kind string (like `character`, `audio`, `text`) and returns an enum-ish `RenderKind`, used to choose the appropriate rendering component and UI behavior.

The system distinguishes between **Card Render Kinds** (nodes rendered as cards like character or prop) and other types like canvas groups or invisible nodes. Card bodies are usually rendered by the `NodeCardBody` dispatcher.

### High-level Diagram: BaseGenerationNode Shell and Render Dispatcher

```mermaid
graph TD
  A[BaseGenerationNode] --> B[resolveNodeRenderKind(node.kind)]
  B --> C{RenderKind}
  C --> |Card RenderKind| D[NodeCardBody]
  C --> |Text Kind| E[TextDocumentNode]
  C --> |Audio Kind| F[AudioStripNode]
  D --> G[CharacterCardNode]
  D --> H[SceneCardNode]
  D --> I[PropCardNode]
  D --> J[PanoramaNodeBody]
  A --> K[useNodeImageEditing (crop/rotate/remove bg)]
  A --> L[useNodeDragResize]
  A --> M[FloatingToolbar (ImageEdit/VideoCapture/etc.)]
  A --> N[VersionCards, Error Reports, Provenance]
```

Sources:  
- `[src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:1-118]()`  
- `[src/workbench/generationCanvas/nodes/resolveRenderKind.ts:1-25]()`  
- `[src/workbench/generationCanvas/nodes/render/NodeCardBody.tsx:14-37]()`  

---

## 2. Node Sizing, Layout & Visual Size Resolution

Nodes maintain two key types of size information:

- **Nominal Size**: The size stored in the node data model; user-editable width and height.
- **Visual Size**: The calculated size at render time, which respects aspect ratios, UI constraints, and legacy size clips.

Key utilities driving size handling include:

- `getNodeSizeBounds(kind)`: Returns min/max width/height per node kind. For example, text nodes allow larger sizes than images, and special nodes like clip or shot_table have custom bounds.  
- `resolveNodeVisualSize(node)`: Calculates the rendered pixel size of the node, accounting for aspect ratio, media dimensions, and node kind constraints.  
- `useNodeDragResize(node)`: React hook within BaseGenerationNode that manages live resize interactions, constraining node dimensions per the bounds and updating store state accordingly.

For media nodes (images/videos), aspect ratio locking ensures scaling maintains proportions, while text nodes allow free resizing within defined bounds.

### Node Sizing Overview Table

| Node Kind     | Typical Width Range     | Sizing Logic & Notes                                                   |
|---------------|------------------------|-----------------------------------------------------------------------|
| Image/Video   | ~260px - 420px          | Aspect ratio determines width; visual size clamps width/height.       |
| Text          | 280px - 680px width     | Freely resizable within specific min/max boundary.                    |
| Clip          | 560px - 960px width     | Wider range for timeline-represented clip nodes.                      |
| Shot Table    | 560px - 1400px width    | Larger size bounds for schematic view of shot list.                   |
| Audio         | Fixed height strip      | Rendered as horizontal audio strips, not card-like nodes.             |

### Diagram: Node Size Resolution Process

```mermaid
graph TD
  A[Node Data: width, height, kind, media dims] --> B[getNodeSizeBounds(kind)]
  B --> C[Bounds]
  A --> D[resolveNodeVisualSize(node)]
  D --> E[Calculate aspect ratio, clamp within bounds]
  E --> F[Final visual pixel size for rendering]
```

Sources:  
- `[src/workbench/generationCanvas/nodes/nodeSizing.ts:40-130]()`  
- `[src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:140-150]()`  

---

## 3. Floating Toolbars & Interactive Editing

Floating toolbars provide contextual actions available on each node, rendered in a consistent UI shell `FloatingToolbarShell`. They adjust position relative to the node, counteract canvas zoom, and clamp to visible stage boundaries using `nextFloatingToolbarPlacement`.

### Toolbar Variants Include:

- **Image Editing Toolbar**: Crop, rotate, flip, remove background, and grid split operations. This is powered by the `useNodeImageEditing` hook which manages asynchronous local image operations producing new blobs and updating node results.  
- **Video Frame Capture Toolbar**: Tools to capture frames (first, last, current) from video nodes, start trimming clips, and break down videos into shot cuts or shot tables.  
- **Generic Actions**: Duplicate variant, download media, open the provenance panel, fullscreen previews, and more.

Toolbars are mounted and unmounted based on node selection, generation state, and content readiness. Errors within toolbars are isolated via React boundaries to prevent crashing the entire canvas rendering.

### Floating Toolbar Positioning Flow

```mermaid
graph TD
  A[Render node, get bounding rect] --> B[Use canvas zoom & stage dims]
  B --> C[nextFloatingToolbarPlacement()]
  C --> D[Calculate shifts and max width]
  D --> E[Render FloatingToolbarShell with transform & maxWidth]
```

Sources:  
- `[src/workbench/generationCanvas/nodes/NodeFloatingToolbar.tsx:1-165]()`  
- `[src/workbench/generationCanvas/nodes/useNodeImageEditing.ts:1-153]()`  
- `[src/workbench/generationCanvas/nodes/NodeVideoFrameToolbar.tsx:1-126]()`  

---

## 4. Card Bodies: Character, Scene, Prop, Audio, Text, and Empty-State Layout

Node content bodies differ by `kind`, each rendered by specialized React components:

- **CharacterCardNode, SceneCardNode, PropCardNode**: Visual cards primarily for images representing characters, scenes, and props. They integrate image crop overlays and quick actions.  
- **AudioStripNode**: A horizontal strip with waveform and playback controls, tailored for audio content. It manages modes like speech synthesis or transcription.  
- **TextDocumentNode**: A fully editable rich text node using ProseMirror (Tiptap), providing live editing, formatting toolbar floating above the node, and keyboard event management to prevent global shortcuts interference.  
- **PanoramaNodeBody & Model3DViewer**: For panoramic images and 3D models with custom viewer shells and panorama handlers.  
- **WhiteboardCardBody**: For freeform drawing and annotations (covered in specialized nodes).  
- **Empty Node State**: When nodes lack generated content or have not yet been populated, the empty state layout shows informative placeholders with relevant icons and optionally "try" action buttons. This layout uses calculated "emptyStateTier" to optimize spacing and content arrangement based on node height.

### Diagram: Node Kind to Card Body Mapping

```mermaid
graph TD
  Character["kind: character"] --> CharacterCardNode
  Scene["kind: scene"] --> SceneCardNode
  Prop["kind: prop"] --> PropCardNode
  Audio["kind: audio"] --> AudioStripNode
  Text["kind: text"] --> TextDocumentNode
  Panorama["kind: panorama"] --> PanoramaNodeBody
  Model3d["kind: model3d"] --> Model3DViewer
  Whiteboard["kind: whiteboard"] --> WhiteboardCardBody
  Empty["no result / empty"] --> EmptyNodeState
```

Sources:  
- `[src/workbench/generationCanvas/nodes/render/CardCommon.tsx:1-192]()`  
- `[src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx:1-146]()`  
- `[src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:80-91]()`  

---

## 5. Image Crop/Edit & Video Frame Capture

### Image Crop and Editing

The node image editing feature allows users to crop, rotate, flip, split into grid tiles, and remove backgrounds on image nodes interactively:

- The **`useNodeImageEditing`** hook manages editor state, draft crop rectangles, local image bitmap decoding, and asynchronous PNG blob extraction using OffscreenCanvas APIs.
- Crop and split operations produce new blobs that are persisted to disk and updated in the node's result versions with provenance tracking.
- The system ensures the image editing pipeline is asynchronous and non-blocking to avoid UI freezes encountered in prior implementations.
- The **`ImageCropGridOverlay`** and **`ImageCropGridActionBar`** render the cropping UI and confirm/cancel controls.

### Video Frame Capture

Video nodes expose a powerful frame capture toolbar enabling:

- Capture of first, last, or current frame of a video segment asynchronously.
- Frame extraction creates a new linked image node with metadata referencing the source video and capture timestamp.
- Video clip trimming and shot cut detection tools allow breaking down long videos into shots or tables for finer editing workflows.
- The capture and extraction pipeline includes error handling with user feedback on failures.

Sources:  
- `[src/workbench/generationCanvas/nodes/useNodeImageEditing.ts:1-153]()`  
- `[src/workbench/generationCanvas/nodes/NodeVideoFrameToolbar.tsx:1-126]()`  
- `[tests/ux/video-frame-capture.walk.mjs:1-126]()`  
- `[tests/ux/image-grid-split-freeze.walk.mjs:1-154]()`  

---

# References to Child Pages

To explore the Node System components in greater detail, consult the following child pages:

- **[Node Composer & Parameter Controls](#4.2.1)** — Covers the node parameter UI, reference slots, parameter reachability law, and detailed hosting modes like canvas-panel and inline.
- **[Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact)](#4.2.2)** — Details on complex specialty nodes with timeline gestures, shot-cut detection, whiteboard drawing, panorama viewing, and artifact management.

---

# Summary Diagram: Natural Language Space to Code Entity Space

```mermaid
graph LR
  subgraph NaturalLanguage
    NL_NodeShell["Node Shell & Lifecycle"]
    NL_RenderKind["resolveRenderKind"]
    NL_Cards["Card Bodies (Image/Audio/Text)"]
    NL_Toolbars["Floating Toolbars"]
    NL_ImageEdit["Image Crop/Edit"]
    NL_VideoCapture["Video Frame Capture"]
  end

  subgraph CodeEntities
    BaseGenNode["BaseGenerationNode\n(src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx)"]
    RenderKindFn["resolveNodeRenderKind\n(src/workbench/generationCanvas/nodes/resolveRenderKind.ts)"]
    NodeCardBody["NodeCardBody\n(src/workbench/generationCanvas/nodes/render/NodeCardBody.tsx)"]
    FloatingToolbar["FloatingToolbarShell\n(src/workbench/generationCanvas/nodes/NodeFloatingToolbar.tsx)"]
    UseNodeImageEditing["useNodeImageEditing Hook\n(src/workbench/generationCanvas/nodes/useNodeImageEditing.ts)"]
    VideoFrameToolbar["NodeVideoFrameToolbar\n(src/workbench/generationCanvas/nodes/NodeVideoFrameToolbar.tsx)"]
  end

  NL_NodeShell --> BaseGenNode
  NL_RenderKind --> RenderKindFn
  NL_Cards --> NodeCardBody
  NL_Toolbars --> FloatingToolbar
  NL_ImageEdit --> UseNodeImageEditing
  NL_VideoCapture --> VideoFrameToolbar

  BaseGenNode --> RenderKindFn
  RenderKindFn --> NodeCardBody
  BaseGenNode --> FloatingToolbar
  BaseGenNode --> UseNodeImageEditing
  BaseGenNode --> VideoFrameToolbar
```

---

# Summary

The Node System & Rendering in Nomi tightly couples a flexible node shell (`BaseGenerationNode`) with a plugin registry that dispatches to specialized React components to render various content types. It manages robust lifecycle and interaction behaviors while supporting advanced media editing tools through floating toolbars. This architecture enables seamless, interactive visual storytelling workflows leveraging AI-generated media.

For implementation details of the node parameter controls and specialized nodes like clip and whiteboard, see the child pages.

---

Sources:  
- `[src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:1-118]()`  
- `[src/workbench/generationCanvas/nodes/resolveRenderKind.ts:1-25]()`  
- `[src/workbench/generationCanvas/nodes/nodeSizing.ts:40-130]()`  
- `[src/workbench/generationCanvas/nodes/useNodeImageEditing.ts:1-153]()`  
- `[src/workbench/generationCanvas/nodes/NodeFloatingToolbar.tsx:1-165]()`  
- `[src/workbench/generationCanvas/nodes/render/CardCommon.tsx:1-192]()`  
- `[src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx:1-146]()`  
- `[src/workbench/generationCanvas/nodes/NodeVideoFrameToolbar.tsx:1-126]()`  
- `[tests/ux/video-frame-capture.walk.mjs:1-126]()`  
- `[tests/ux/image-grid-split-freeze.walk.mjs:1-154]()`

---

# Page: Node Composer & Parameter Controls

# Node Composer & Parameter Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CODEX-REPORT.md
- docs/audit/2026-09-30-vendor-transport-and-ui-toast-structure-review.md
- docs/engineering/concept-owners/generation.parameter-alias-dedupe.json
- docs/engineering/direction-check-2026-10-11-model-catalog-lifecycle.md
- docs/fixes/2026-09-06-vendor-preference-picker.root-cause.json
- docs/fixes/2026-09-09-credential-validate-before-save.root-cause.json
- docs/fixes/2026-09-09-model-vendor-preference.root-cause.json
- docs/fixes/2026-09-09-provider-explicit-recovery.root-cause.json
- docs/fixes/2026-09-09-quote-bound-spend.root-cause.json
- docs/fixes/2026-09-09-storyboard-visible-action.root-cause.json
- docs/fixes/2026-09-11-shot-pricing-single-rule.root-cause.json
- docs/fixes/2026-09-22-vendor-landing-one-owner.root-cause.json
- docs/fixes/2026-09-29-failure-belongs-to-the-dispatched-attempt.root-cause.json
- docs/fixes/2026-09-29-failure-reason-from-upstream-evidence.root-cause.json
- docs/fixes/2026-09-29-generated-media-decode-verdict.root-cause.json
- docs/fixes/2026-09-29-toast-identity-withdrawal-and-window-fit.root-cause.json
- docs/fixes/2026-10-08-spend-walks-size-visibility.root-cause.json
- docs/plan/2026-09-09-spend-guard-credentials.md
- docs/plan/2026-09-30-generation-failure-truth.md
- docs/plan/2026-10-05-param-alias-direction-check.md
- docs/plan/spend-guard-evidence/credential-envelope-green.log
- docs/plan/spend-guard-evidence/credential-envelope-red.log
- docs/qa/2026-09-06-vendor-order-design-lab.md
- docs/research/2026-09-30-generation-failure-truth/prior-art.md
- electron/parity/vendorLandingParity.test.ts
- electron/shared/contracts/vendorPreference.ts
- src/config/modelBoxPreference.test.ts
- src/config/modelBoxPreference.ts
- src/config/modelCatalogCache.ts
- src/config/modelCatalogStatus.test.ts
- src/config/modelCatalogStatus.ts
- src/config/modelIdentity.test.ts
- src/config/modelIdentity.ts
- src/config/modelOptionMappers.test.ts
- src/config/modelOptionMappers.ts
- src/config/modelOptionResolvers.ts
- src/config/models.ts
- src/config/useModelOptions.ts
- src/design/NomiSegmented.tsx
- src/design/NomiSelect.tsx
- src/ui/toast.test.ts
- src/ui/toast.tsx
- src/ui/toastOccurrence.test.ts
- src/ui/toastPolicy.test.ts
- src/utils/showInfoToast.test.ts
- src/utils/showInfoToast.ts
- src/utils/showUndoToast.ts
- src/workbench/adoption/adoptionReceipt.test.ts
- src/workbench/adoption/adoptionReceipt.ts
- src/workbench/api/modelBoxPreferenceApi.ts
- src/workbench/common/BulkModelPicker.tsx
- src/workbench/common/modelSelectStructure.test.ts
- src/workbench/common/useDedupedModelSelect.test.ts
- src/workbench/common/useDedupedModelSelect.ts
- src/workbench/common/useModelBoxPreference.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.test.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/workbench/generationCanvas/nodes/InlineParameterBar.test.ts
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/controls/ParameterControlBody.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/nodeRecoveryNotice.test.ts
- src/workbench/generationCanvas/nodes/nodeRecoveryNotice.ts
- src/workbench/generationCanvas/nodes/parameterOptionPresentation.test.ts
- src/workbench/generationCanvas/nodes/parameterOptionPresentation.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.test.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.test.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/workbench/generationCanvas/spend/planCostEstimate.test.ts
- src/workbench/generationCanvas/spend/planCostEstimate.ts
- src/workbench/observability/legacyEvidence.test.ts
- tests/experience-laws/parameterReachability.mjs
- tests/experience-laws/parameterReachability.test.mjs
- tests/experience-laws/reachabilityLedger.json
- tests/ux/failure-toast-layout.e2e.mjs
- tests/ux/fixtures/failure-toast-layout/main.tsx
- tests/ux/full-walk/playbooks/pb07-failure-kinds.walk.mjs
- tests/ux/full-walk/vendorClaims.test.mjs
- tests/ux/vendor-preference-order.walk.mjs

</details>



This page details the implementation of the Node Composer, Node Parameter Controls, and the Inline Parameter Bar within the Nomi generation canvas. It covers how these components host and render node-specific parameters, manage parameter aliasing, display primary parameter chips, and adhere to the parameter reachability law.

## NodeGenerationComposer Hosts

The `NodeGenerationComposer` [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:124-128]() is a floating UI component that appears below generation nodes on the canvas. It consolidates references, prompts, parameters, and generation controls. The composer can be hosted in three distinct contexts, each with specific rendering behaviors defined by the `NodeComposerHost` type [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:97]():

*   **`canvas`**: The default host, where the composer floats on the canvas below the node. It features absolute positioning, shadows, and a circular "generate" button.
*   **`panel`**: Used within the Agent panel's intervention slot. In this mode, the composer sheds its own casing (no positioning, borders, or shadows) and delegates the "generate" action to the panel's footer. Certain elements like prompt optimization tools and "more" options are hidden in this context [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:83-89]().
*   **`inline`**: Renders the composer in a standard content flow, identical to the `canvas` host in terms of layout and controls, but without React Flow integration or scaling. This is used for detailed views outside the main canvas.

The `composerMaxHeight` function [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:116-118]() dynamically determines the maximum height of the composer based on the node's kind, ensuring content-driven sizing. Text nodes use a specialized `TextNodeComposer` [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:124-128]() for their processing frame, distinct from the `GenericNodeGenerationComposer` used by other generation nodes.

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx

## NodeParameterControls

The `NodeParameterControls` component [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:123-130]() is responsible for rendering and managing the parameters associated with a generation node. It handles:

*   **Model Selection**: Displays available model options and allows users to select a model for the node [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:10-13](). The `useNodeModelAutoSelect` hook [src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts:65-75]() manages automatic model selection, vendor synchronization, and recovery from disconnected vendors.
*   **Parameter Display**: Renders dynamic controls based on the selected model's archetype and catalog configuration [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:86-86]().
*   **Reference Slots**: Manages image and video reference slots, allowing users to connect assets to parameters [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:17-19](). The `buildImageUrlSlots` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts:88-125]() is used to derive image URL slots, especially for ComfyUI workflows.
*   **Archetype Modes and Variants**: Handles switching between different archetype modes and variants, which can change the available parameters and their default values [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:50-60]().
*   **Conditional Parameters**: Applies conditional logic to parameters, such as `normalizeConditionalParameters` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:2-2]() for video capabilities.
*   **Parameter Layout**: The `parameterLayout` prop [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:104-108]() dictates how parameters are presented, either as a summary pill or individual chips, which is then passed to `InlineParameterBar`.

The component interacts with the `generationCanvasStore` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:27-27]() for node updates and uses `useNodeWriteAccess` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:28-28]() to manage write operations to the node.

### Parameter Control Model Aliasing

The `parameterControlModel.ts` file [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts]() defines the pure model logic for node parameter controls, separating data shaping from React rendering. It parses catalog and archetype metadata into renderable controls and reference slot descriptions.

Key aliases are defined for common parameter roles [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:113-122]():

*   `ASPECT_RATIO_ALIASES`: `aspect_ratio`, `aspectRatio`, `aspect`, `size`, `imageSize`, `videoSize`, `ratio`, `video_size`, `image_size`
*   `DURATION_ALIASES`: `durationSeconds`, `videoDuration`, `duration`, `video_duration`, `length`, `clip_length`
*   `RESOLUTION_ALIASES`: `resolution`, `videoResolution`, `video_resolution`, `output_resolution`, `outputResolution`, `resolution_type`, `mode`, `upscale_factor`
*   `FORMAT_ALIASES`: `output_format`, `outputFormat`, `format`, `image_format`

These aliases are used to build a `PARAMETER_CONTROL_BINDING_KEYS` map [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:133-138]() and to derive the `ParameterRole` [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:150-156]() for a given control, ensuring consistent semantic interpretation across different model definitions. The `parameterControlRole` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:170-171]() determines the semantic role of a control.

Sources:
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts

## InlineParameterBar

The `InlineParameterBar` component [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:58-141]() is a versatile component for displaying and interacting with node parameters. It supports two primary layouts for parameters, controlled by the `parameterLayout` prop [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:55-55]():

*   **`summary` (Default for Canvas Nodes)**: Displays a single summary pill that reports the current configuration (e.g., "16:9 · 5s"). Clicking this pill opens a unified panel containing all parameters. This layout is used for canvas nodes [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:47-49]().
*   **`chips` (For Payment Confirmation Cards)**: Each primary parameter is presented as an individual dropdown chip, allowing for direct interaction without opening a separate panel. This layout is used in payment confirmation cards within the Agent panel [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:50-52]().

The component also handles:

*   **Model Selection**: Provides a dropdown for selecting models, with options for hiding the model picker and displaying model catalog status [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:58-60](). The `useDedupedModelSelect` hook [src/workbench/common/useDedupedModelSelect.ts:1-3]() is used to manage the deduplicated model selection logic, presenting models in a user-friendly way by grouping providers and indicating model health.
*   **Variant Selection**: If a model has variants, a separate dropdown for variant selection is displayed [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:70-73]().
*   **Panel Mode**: Determines how the parameter panel is rendered (`portal` or `inline`) [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:101-101]().
*   **Primary Parameter Chips**: The `splitPrimaryParameterControls` function [src/workbench/generationCanvas/nodes/primaryParameterChips.ts]() determines which parameters are considered "primary" and should be displayed as individual chips in the `chips` layout. This decision is derived from the model's archetype. Parameters not designated as primary are grouped under a "gear" icon.

### Primary Parameter Chips

The concept of "primary parameter chips" is central to the `chips` layout of the `InlineParameterBar`. These are parameters that are deemed important enough to be exposed directly as interactive chips, rather than being hidden within a panel. The logic for identifying primary parameters is encapsulated in `primaryParameterChips.ts` [src/workbench/generationCanvas/nodes/primaryParameterChips.ts]().

The `parameterChipLabel` [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:21-21]() and `parameterChipValue` [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:23-23]() functions are used to format the display of these chips. The `overflowParameterControls` function [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:20-20]() handles parameters that are not primary, typically grouping them under a "gear" icon.

Sources:
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.test.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/common/useDedupedModelSelect.ts
- src/workbench/common/useDedupedModelSelect.test.ts

## Parameter Reachability Law

The "Parameter Reachability Law" is an experience law that dictates how parameters should be presented and accessible to the user. It emphasizes that users should not have to navigate through multiple layers to find and adjust common parameters.

This law is reflected in the design of the `InlineParameterBar`'s `chips` layout, where primary parameters are directly exposed as interactive chips, minimizing clicks for critical adjustments [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:50-52](). The `parameterControlRole` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:170-171]() plays a role in identifying these primary parameters by assigning semantic roles.

The law also influences the design of the `NomiSelect` component [src/design/NomiSelect.tsx:29-29], which is used for model and parameter selection. It ensures that important information like model names and variants are not truncated or hidden, and that actions like "hide model" are accessible where the user expects them [src/design/NomiSelect.tsx:90-102]().

The `parameterReachability.mjs` [tests/experience-laws/parameterReachability.mjs]() and `parameterReachability.test.mjs` [tests/experience-laws/parameterReachability.test.mjs]() files likely contain automated tests to ensure adherence to this experience law, verifying that parameters are displayed and accessible as intended.

Sources:
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/design/NomiSelect.tsx
- tests/experience-laws/parameterReachability.mjs
- tests/experience-laws/parameterReachability.test.mjs

## Component Interaction Diagram

```mermaid
graph TD
    subgraph "Generation Canvas"
        NodeGenerationComposer["NodeGenerationComposer (src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx)"]
        NodeParameterControls["NodeParameterControls (src/workbench/generationCanvas/nodes/NodeParameterControls.tsx)"]
        InlineParameterBar["InlineParameterBar (src/workbench/generationCanvas/nodes/InlineParameterBar.tsx)"]
        PromptEditor["PromptEditor (src/workbench/assets/PromptEditor.tsx)"]
        NodePromptToolCluster["NodePromptToolCluster (src/workbench/generationCanvas/nodes/NodePromptToolCluster.tsx)"]
        NodePromptOptimizer["NodePromptOptimizer (src/workbench/generationCanvas/nodes/NodePromptOptimizer.tsx)"]
        NodePromptTranslator["NodePromptTranslator (src/workbench/generationCanvas/nodes/NodePromptTranslator.tsx)"]
    end

    subgraph "Parameter Control Logic"
        ParameterControlModel["parameterControlModel (src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts)"]
        PrimaryParameterChips["primaryParameterChips (src/workbench/generationCanvas/nodes/primaryParameterChips.ts)"]
        ArchetypeMeta["archetypeMeta (src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts)"]
        ModelOptionsAdapter["modelOptionsAdapter (src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts)"]
        UseNodeModelAutoSelect["useNodeModelAutoSelect (src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts)"]
    end

    subgraph "Shared UI Components"
        NomiSelect["NomiSelect (src/design/NomiSelect.tsx)"]
        WorkbenchIconButton["WorkbenchIconButton (src/design/actions.tsx)"]
        NomiLoadingMark["NomiLoadingMark (src/design/NomiLoadingMark.tsx)"]
        NotificationPolicy["notificationPolicy (src/ui/notificationPolicy.ts)"]
        ToastStore["useToastStore (src/ui/toast.tsx)"]
    end

    NodeGenerationComposer --> NodeParameterControls
    NodeGenerationComposer --> PromptEditor
    NodeGenerationComposer --> NodePromptToolCluster
    NodeGenerationComposer --> NodePromptOptimizer
    NodeGenerationComposer --> NodePromptTranslator
    NodeGenerationComposer --> NotificationPolicy

    NodeParameterControls --> InlineParameterBar
    NodeParameterControls --> ParameterControlModel
    NodeParameterControls --> ArchetypeMeta
    NodeParameterControls --> ModelOptionsAdapter
    NodeParameterControls --> UseNodeModelAutoSelect
    NodeParameterControls --> NomiSelect
    NodeParameterControls --> NotificationPolicy
    NodeParameterControls --> ToastStore

    InlineParameterBar --> ParameterControlModel
    InlineParameterBar --> PrimaryParameterChips
    InlineParameterBar --> NomiSelect
    InlineParameterBar --> WorkbenchIconButton
    InlineParameterBar --> UseNodeModelAutoSelect

    ParameterControlModel --> PrimaryParameterChips
    ParameterControlModel --> ArchetypeMeta
    ParameterControlModel --> ModelOptionsAdapter

    UseNodeModelAutoSelect --> ModelOptionsAdapter
    UseNodeModelAutoSelect --> ArchetypeMeta
    UseNodeModelAutoSelect --> ToastStore

    NomiSelect --> WorkbenchIconButton
    NomiSelect --> NotificationPolicy

    style NodeGenerationComposer fill:#f9f,stroke:#333,stroke-width:2px
    style NodeParameterControls fill:#bbf,stroke:#333,stroke-width:2px
    style InlineParameterBar fill:#ccf,stroke:#333,stroke-width:2px
    style ParameterControlModel fill:#ffc,stroke:#333,stroke-width:2px
    style PrimaryParameterChips fill:#ffc,stroke:#333,stroke-width:2px
    style ArchetypeMeta fill:#ffc,stroke:#333,stroke-width:2px
    style ModelOptionsAdapter fill:#ffc,stroke:#333,stroke-width:2px
    style UseNodeModelAutoSelect fill:#ffc,stroke:#333,stroke-width:2px
    style NomiSelect fill:#cfc,stroke:#333,stroke-width:2px
```

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/design/NomiSelect.tsx
- src/design/actions.tsx
- src/design/NomiLoadingMark.tsx
- src/ui/notificationPolicy.ts
- src/ui/toast.tsx
- src/workbench/assets/PromptEditor.tsx
- src/workbench/generationCanvas/nodes/NodePromptToolCluster.tsx
- src/workbench/generationCanvas/nodes/NodePromptOptimizer.tsx
- src/workbench/generationCanvas/nodes/NodePromptTranslator.tsx

## Parameter Control Data Flow

```mermaid
graph TD
    A[User Interaction on Node] --> B{NodeGenerationComposer (src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx)}
    B -- "Node Data (GenerationCanvasNode)" --> C[NodeParameterControls (src/workbench/generationCanvas/nodes/NodeParameterControls.tsx)]
    C -- "Model Options, Rendered Controls, Meta" --> D[InlineParameterBar (src/workbench/generationCanvas/nodes/InlineParameterBar.tsx)]

    D -- "Parameter Layout ('summary' or 'chips')" --> D_Layout{InlineParameterBar Layout Logic}
    D_Layout -- "If 'summary'" --> D_Summary[Summary Pill (e.g., "16:9 · 5s")]
    D_Layout -- "If 'chips'" --> D_Chips[Primary Parameter Chips (e.g., "16:9", "5s")]

    C -- "Model Selection Change" --> E[useNodeModelAutoSelect (src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts)]
    E -- "Update Node Meta" --> F[generationCanvasStore (src/workbench/generationCanvas/store/generationCanvasStore.ts)]
    F -- "Node Updates" --> C

    C -- "Parameter Value Change" --> G[ParameterControlModel (src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts)]
    G -- "Parse Input, Apply Patches" --> F

    C -- "Reference Slot Updates" --> H[parameterReferenceSlots (src/workbench/generationCanvas/model/parameterReferenceSlots.ts)]
    H -- "Update Node Meta" --> F

    I[Model Catalog (electron/shared/modelArchetypes.ts)] --> J[ModelOptionsAdapter (src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts)]
    J -- "ModelOption[]" --> C
    J -- "Archetype Data" --> C

    K[User Feedback / Errors] --> L[NotificationPolicy (src/ui/notificationPolicy.ts)]
    L --> M[useToastStore (src/ui/toast.tsx)]

    D_Summary -- "Click to Open Panel" --> D_Panel[Parameter Panel (ParameterControlBody.tsx)]
    D_Chips -- "Click Chip to Open Dropdown" --> D_Dropdown[Parameter Dropdown (NomiSelect.tsx)]

    D_Panel --> G
    D_Dropdown --> G

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
    style F fill:#eef,stroke:#333,stroke-width:2px
    style G fill:#ffc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ddf,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style L fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#fcc,stroke:#333,stroke-width:2px
    style D_Summary fill:#eee,stroke:#333,stroke-width:1px
    style D_Chips fill:#eee,stroke:#333,stroke-width:1px
    style D_Panel fill:#eee,stroke:#333,stroke-width:1px
    style D_Dropdown fill:#eee,stroke:#333,stroke-width:1px
```

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/workbench/generationCanvas/store/generationCanvasStore.ts
- src/workbench/generationCanvas/model/parameterReferenceSlots.ts
- electron/shared/modelArchetypes.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/ui/notificationPolicy.ts
- src/ui/toast.tsx
- src/workbench/generationCanvas/nodes/controls/ParameterControlBody.tsx
- src/design/NomiSelect.tsx

---

# Page: Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact)

# Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-17-src-config-model-identity-structure-review.md
- docs/design/mockups/contracts/2026-09-01-storyboard-table-image-first.intent.mjs
- docs/design/mockups/contracts/2026-09-06-agent-artifact-node.intent.mjs
- docs/engineering/concept-owners/canvas.clip-axis-drop.json
- docs/engineering/concept-owners/canvas.clip-gesture-geometry.json
- docs/engineering/concept-owners/canvas.gesture-lifetime.json
- docs/engineering/direction-check-2026-10-09-tool-receipt-labels.md
- docs/engineering/direction-check-2026-10-11-deconstruct-vision-leg.md
- docs/engineering/direction-check/2026-10-08-canvas-handles.md
- docs/engineering/direction-checks/2026-10-09-clip-gesture-ownership.md
- docs/engineering/real-media-debt.json
- docs/engineering/supply-chain-pins.json
- docs/evidence/2026-10-11-canvas-ux-8/s1-shot-table-vision-en-dark.png
- docs/evidence/2026-10-11-canvas-ux-8/s1-shot-table-vision-zh.png
- docs/fixes/2026-09-01-video-deconstruction-engine.root-cause.json
- docs/fixes/2026-09-17-local-speech-provider.root-cause.json
- docs/fixes/2026-09-18-local-speech-silence-hallucination.root-cause.json
- docs/fixes/2026-09-22-shot-cut-truncation.root-cause.json
- docs/fixes/2026-09-23-clip-node-canvas-export-feedback.root-cause.json
- docs/fixes/2026-10-09-clip-gesture-ownership.root-cause.json
- docs/fixes/2026-10-11-deconstruct-vision-leg.root-cause.json
- docs/lessons/a-gate-is-green-on-what-it-cannot-see.md
- docs/plan/2026-08-14-clip-node-editing.md
- docs/plan/2026-08-16-clip-node-media-usability.md
- docs/plan/2026-09-06-agent-artifact-node.md
- docs/plan/2026-09-17-local-transcription.md
- docs/plan/2026-09-17-pr802-root-causes.md
- docs/plan/2026-09-22-shot-cut-truncation.md
- docs/plan/2026-10-08-canvas-handles.md
- docs/plan/2026-10-09-clip-gesture-ownership.md
- docs/plan/2026-10-11-canvas-ux-8-issues.md
- docs/research/2026-09-07-agent-artifact-node/prior-art.md
- docs/research/2026-09-07-agent-artifact-node/tikhub/tikhub-search.json
- docs/research/2026-09-07-agent-artifact-node/tikhub/tikhub-search.md
- docs/research/2026-09-17-pr802/prior-art.md
- electron/ai/streamTextTask.test.ts
- electron/ai/streamTextTask.ts
- electron/desktopStrings.ts
- electron/localSpeech/localSpeechAssets.test.ts
- electron/localSpeech/localSpeechInstall.test.ts
- electron/localSpeech/localSpeechInstall.ts
- electron/localSpeech/localSpeechPackaging.test.ts
- electron/localSpeech/localSpeechServer.test.ts
- electron/localSpeech/localSpeechServer.ts
- electron/localSpeech/localSpeechTranscribe.ts
- electron/shared/canvas/shotTable.test.ts
- electron/shared/canvas/shotTable.ts
- electron/shared/canvas/shotTime.test.ts
- electron/shared/canvas/shotTime.ts
- electron/shared/contracts/assetImportResult.test.ts
- electron/shared/contracts/assetImportResult.ts
- electron/shared/localSpeech/localSpeechAssets.ts
- electron/textTaskRunner.test.ts
- electron/textTaskRunner.ts
- electron/video/deconstructVideo.ts
- electron/video/deconstructVisionLeg.test.ts
- electron/video/deconstructVisionLeg.ts
- electron/video/detectShotCuts.test.ts
- electron/video/detectShotCuts.ts
- electron/video/shotCutCoverage.test.ts
- electron/video/shotCutSheetAlignment.realMedia.test.ts
- electron/video/shotTimeline.test.ts
- electron/video/shotTimeline.ts
- scripts/check-llm-stream-owner.mjs
- scripts/check-llm-stream-owner.node-test.mjs
- scripts/check-mockup-contracts.mjs
- scripts/check-supply-chain-pins.node-test.mjs
- scripts/mockup-contracts-baseline.json
- src/desktop/bridgeMedia.ts
- src/i18n/locales/shotTable.ts
- src/workbench/generationCanvas/agent/deliverAgentArtifact.test.ts
- src/workbench/generationCanvas/agent/deliverAgentArtifact.ts
- src/workbench/generationCanvas/model/artifactMeta.test.ts
- src/workbench/generationCanvas/model/artifactMeta.ts
- src/workbench/generationCanvas/nodes/ClipNode.tsx
- src/workbench/generationCanvas/nodes/ClipNodePreview.tsx
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.test.ts
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx
- src/workbench/generationCanvas/nodes/NodeShotCutPanel.tsx
- src/workbench/generationCanvas/nodes/NodeTimelineDragHandles.tsx
- src/workbench/generationCanvas/nodes/artifact/ArtifactBody.test.ts
- src/workbench/generationCanvas/nodes/artifact/ArtifactBody.tsx
- src/workbench/generationCanvas/nodes/artifact/ArtifactNodeToolbar.tsx
- src/workbench/generationCanvas/nodes/artifact/artifactNodeSlots.tsx
- src/workbench/generationCanvas/nodes/artifact/rasterizeArtifactToReferenceAsset.test.ts
- src/workbench/generationCanvas/nodes/artifact/rasterizeArtifactToReferenceAsset.ts
- src/workbench/generationCanvas/nodes/clipNodeDrop.ts
- src/workbench/generationCanvas/nodes/clipNodeEdgeScroll.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.test.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.ts
- src/workbench/generationCanvas/nodes/clipNodeModel.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.test.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.test.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineLayout.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineViewport.test.ts
- src/workbench/generationCanvas/nodes/deconstructionTypes.ts
- src/workbench/generationCanvas/nodes/nodeInnerScrollNoWheel.test.ts
- src/workbench/generationCanvas/nodes/nodeScrollRegionClassName.ts
- src/workbench/generationCanvas/nodes/shotCutSelection.test.ts
- src/workbench/generationCanvas/nodes/shotCutSelection.ts
- src/workbench/generationCanvas/nodes/shotTable/ShotTableGrid.tsx
- src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx
- src/workbench/generationCanvas/nodes/shotTable/factBridge.ts
- src/workbench/generationCanvas/nodes/shotTable/selectShotTableRows.test.ts
- src/workbench/generationCanvas/nodes/shotTable/selectShotTableRows.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableActions.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableFacts.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableVisionLeg.test.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardLibraryPanel.tsx
- src/workbench/preview/OverlaySelectionBox.tsx
- src/workbench/timeline/timelineClipWritesSlice.ts
- src/workbench/timeline/timelineGesture.structure.test.ts
- src/workbench/timeline/timelineGesture.ts
- tests/ux/agent-artifact.walk.mjs
- tests/ux/clip-gesture-ownership.walk.mjs
- tests/ux/clip-node-editing.walk.mjs
- tests/ux/full-walk/escapeLedger/FB-20261009-clip-gesture-ownership.json
- tests/ux/full-walk/escapeLedger/USER-20261011-deconstruct-vision-leg.json
- tests/ux/real-media-fixtures.json
- tests/ux/storyboard-table-exec.walk.mjs

</details>



This page details the implementation and functionality of specialized node types within the Nomi generation canvas. These include the `ClipNode` for timeline-based video editing, `ShotTableNode` for video deconstruction and shot-cut detection, whiteboard drawing nodes, panorama viewer nodes, and `AgentArtifactNode` for displaying agent-generated content.

## ClipNode and Timeline Gestures

The `ClipNode` [src/workbench/generationCanvas/nodes/ClipNode.tsx]() provides an in-canvas timeline editor for sequencing and trimming media clips. It supports both image and video assets.

### Data Model

The `ClipNode` stores its configuration in its `meta` property, specifically under `meta.clip`. This includes an array of `ClipNodeSource` objects, each representing a media asset in the timeline.
[src/workbench/generationCanvas/nodes/ClipNode.tsx:20-22]()

```typescript
export type ClipNodeSource = {
  id: string;
  sourceNodeId: string; // The ID of the upstream node providing this media
  type: 'image' | 'video';
  label: string;
  url: string;
  durationSeconds: number;
  trimStart: number; // Start time in seconds relative to the source media
  trimEnd: number;   // End time in seconds relative to the source media
  // ... other properties like thumbnailUrl, volume, etc.
};
```
The `clipNodeTimelineFromMeta` function [src/workbench/generationCanvas/nodes/ClipNode.tsx:115]() converts this meta-data into a `TimelineState` object, which is then used by `ClipNodeTimeline` for rendering.

### Timeline Gestures

The `ClipNodeTimeline` component [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx]() handles user interactions for editing clips within the timeline. This includes:

*   **Clip Selection**: Clicking on a clip selects it, making its handles visible.
*   **Clip Dragging**: Clips can be dragged along the timeline to reorder them. This is managed by `onMoveClip` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:35]().
*   **Clip Resizing (Trimming)**: Handles on the left and right edges of a clip allow users to adjust its `trimStart` and `trimEnd` properties. This is managed by `onResizeClip` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:36]().
*   **Playhead Scrubbing**: The playhead can be dragged to preview specific frames. This is handled by `onScrubPlayhead` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:37]().
*   **Snapping**: Clips snap to other clips or the playhead during drag and resize operations for precise alignment. The `SnapResult` type [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:12]() is used to represent snapping information.
*   **Media Dropping**: External media (from other canvas nodes or the asset library) can be dragged and dropped onto the timeline to add new clips. The `onDropMedia` prop [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:42]() handles this.

The `usePointerSession` hook [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:8]() is used to manage pointer events for these gestures, ensuring smooth and consistent interaction. The `clipNodeClientDeltaToFrames` function [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:19]() converts screen pixel deltas into timeline frames, accounting for canvas zoom.

#### ClipNode Timeline Gesture Flow

```mermaid
graph TD
    A["User PointerDown on Clip/Handle"] --> B{Is Drag or Resize?};
    B -- "Drag" --> C["onAdmitGesture(clipId)"];
    B -- "Resize" --> D["onAdmitGesture(clipId)"];
    C --> E["startSession(onPointerMove, onPointerUp)"];
    D --> E;
    E --> F["PointerMove Event"];
    F --> G{Calculate Delta & Target};
    G -- "Drag Target" --> H["resolveClipNodeDragTarget()"];
    G -- "Resize Target" --> I["resolveClipNodeResizeTarget()"];
    H --> J["onDragPreview()"];
    I --> K["onResizePreview()"];
    J --> L["Update Clip Position (Preview)"];
    K --> M["Update Clip Trim (Preview)"];
    L --> N["Render Preview"];
    M --> N;
    N --> O["PointerUp Event"];
    O --> P{Commit Change?};
    P -- "Drag" --> Q["onMoveClip(clipId, newStartFrame)"];
    P -- "Resize" --> R["onResizeClip(clipId, edge, deltaFrame)"];
    Q --> S["Update Node Meta"];
    R --> S;
    S --> T["commitPersistedChange()"];
```
Sources:
- [src/workbench/generationCanvas/nodes/ClipNode.tsx]()
- [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx]()
- [tests/ux/clip-node-editing.walk.mjs]()

## ShotTableNode and Video Deconstruction

The `ShotTableNode` [src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx]() is designed to deconstruct a video into a structured table of shots, performing shot-cut detection and visual/audio analysis for each segment.

### Data Model

The `ShotTableNode` stores its data in `node.meta.shotTable`. This structure is defined by `ShotTableFacts` [electron/shared/canvas/shotTable.ts:12](), which includes:
*   `source`: Information about the source video and its deconstruction status.
*   `columns`: Definitions for each column in the table (e.g., `shotSize`, `mood`, `visual`, `dialogue`, custom columns).
*   `rows`: An array of `ShotTableRow` objects, each representing a detected shot with its analyzed data.
*   `view`: UI-related state like selected rows and density.

### Video Deconstruction Process

The deconstruction process is orchestrated by the `deconstructToShotTable` function [src/workbench/generationCanvas/nodes/shotTable/factBridge.ts:10](), which dispatches to the main process's `deconstructVideo` [electron/video/deconstructVideo.ts]() function.

#### 1. Shot-Cut Detection

The `detectShotCuts` function [electron/video/detectShotCuts.ts]() uses `ffmpeg` to identify scene changes in the video.
*   It runs `ffmpeg` with the `select='gt(scene,LOW)',metadata=print` filter to get a comprehensive list of potential cuts with their `pts` (presentation timestamp), `pts_time`, and `scene_score`. [electron/video/detectShotCuts.ts:8]()
*   `SHOT_CUT_DETECT_THRESHOLD` (0.1) is used as a low threshold to capture a wide range of cuts, allowing the UI to filter them based on user-adjustable sensitivity. [electron/video/detectShotCuts.ts:33]()
*   Duplicate cuts (often reported on adjacent frames by `ffmpeg`) are removed using `dedupeShotCuts` [electron/video/detectShotCuts.ts:146]() based on `SHOT_CUT_DEDUPE_FRAMES` (2 frames). [electron/video/detectShotCuts.ts:54]()
*   A maximum number of cuts (`MAX_CUTS = 120`) is enforced by `capShotCutsByScore` [electron/video/detectShotCuts.ts:180](), which prioritizes cuts with higher scene scores rather than truncating the video by time. This ensures full video coverage even with many cuts. [docs/plan/2026-09-22-shot-cut-truncation.md:8]()

#### 2. Audio Transcription

If configured, the audio track is extracted using `extractAudioTrack` [electron/video/extractAudioTrack.ts]() and then transcribed. The transcription can be done locally or via a cloud service. [electron/video/deconstructVideo.ts:87-92]()

#### 3. Visual Analysis (VLM)

For each detected shot, multiple frames (default `DECONSTRUCT_FRAMES_PER_SHOT = 3`) are extracted using `extractVideoFrameToAsset` [electron/video/extractVideoFrame.ts]() and fed to a Vision-Language Model (VLM). [electron/video/deconstructVideo.ts:167]()
*   The `buildShotAnalysisPrompt` function [electron/video/deconstructVideo.ts:175]() constructs a detailed prompt for the VLM, including custom columns defined by the user.
*   The VLM call is handled by `streamTextTask` [electron/ai/streamTextTask.ts](), which supports multi-image input. [electron/ai/streamTextTask.ts:29-30]()
*   Crucially, `maxRetries` for VLM calls during deconstruction is set to `0` to prevent excessive retries on rate-limiting errors (429), as these would amplify failure and cost. [electron/ai/streamTextTask.test.ts:40-42]()

#### 4. Result Aggregation

The results from shot-cut detection, audio transcription, and visual analysis are combined by `assignSegmentsToShots` [electron/video/shotTimeline.ts]() to populate the `ShotTableNode`'s rows.

#### Video Deconstruction Flow

```mermaid
graph TD
    A["ShotTableNode (Renderer)"] --> B["deconstructToShotTable(nodeId, videoUrl)"];
    B --> C["IPC Call: deconstructVideo (Main Process)"];

    subgraph Main Process
        C --> D["probeMediaMetadata(videoUrl)"];
        D --> E["detectShotCuts(videoUrl)"];
        E --> F["buildShotBoundaries()"];
        F --> G{Has Audio?};
        G -- "Yes" --> H["extractAudioTrack(videoUrl)"];
        H --> I["Transcribe Audio (Local/Cloud)"];
        I --> J["Transcript Segments"];
        G -- "No" --> K["Empty Transcript"];

        F --> L["For Each Shot Boundary"];
        L --> M["sampleSecondsForShot()"];
        M --> N["extractVideoFrameToAsset(framesPerShot)"];
        N --> O["buildShotAnalysisPrompt()"];
        O --> P["streamTextTask(VLM)"];
        P --> Q["Parsed VLM Output (shotSize, mood, visual, etc.)"];
        Q --> R["Collect Analyzed Shots"];

        J --> S["assignSegmentsToShots(shots, transcript)"];
        R --> S;
        S --> T["DeconstructVideoResult"];
    end

    T --> U["IPC Reply"];
    U --> V["ShotTableNode (Renderer): Update Node Meta"];
```
Sources:
- [src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx]()
- [electron/video/deconstructVideo.ts]()
- [electron/video/detectShotCuts.ts]()
- [electron/ai/streamTextTask.ts]()
- [electron/ai/streamTextTask.test.ts]()
- [docs/plan/2026-09-22-shot-cut-truncation.md]()
- [docs/plan/2026-10-11-canvas-ux-8-issues.md]()
- [electron/shared/canvas/shotTable.ts]()
- [tests/ux/storyboard-table-exec.walk.mjs]()

## Whiteboard Drawing Nodes

The Nomi codebase supports various drawing nodes, though specific implementation details for a generic "whiteboard" node are not explicitly detailed in the provided files. However, the `agent-artifact` node can display SVG content, which could be generated by an agent as a drawing.

## Panorama Viewer

No specific "panorama viewer" node implementation details were found in the provided files.

## Agent Artifact Nodes

The `AgentArtifactNode` is a specialized node type designed to display and manage artifacts generated by AI agents. These artifacts can be various file types, such as SVG, images, or text.

### Creation and Delivery

Agent artifacts are created through agent tool calls, specifically the `make_artifact` tool. [tests/ux/agent-artifact.walk.mjs:100]()
*   When an agent calls `make_artifact`, it provides `fileType`, `title`, and `content` (the raw data of the artifact). [tests/ux/agent-artifact.walk.mjs:102]()
*   The `deliverAgentArtifact` function [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts]() in the renderer process handles the actual materialization of the artifact.
*   It imports the artifact content as a local asset using `importWorkbenchLocalAssetFile` [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts:30]() and then creates a new canvas node of `kind: 'agent-artifact'` with a reference to the newly created `nomi-local://` asset URL. [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts:32-38]()

### Rendering

The `AgentArtifactNode` renders the artifact based on its `fileType`. For SVG artifacts, it typically uses an `<img>` tag pointing to the `nomi-local://` URL of the SVG asset. [tests/ux/agent-artifact.walk.mjs:121]()

### User Interaction

`AgentArtifactNode`s provide specific interactions:
*   **Download**: Users can download the raw artifact file.
*   **Solidify as Reference Image**: For visual artifacts, users can convert them into standard image nodes, making them editable or usable as references for other generations. [tests/ux/agent-artifact.walk.mjs:145]()

#### Agent Artifact Delivery Flow

```mermaid
graph TD
    A["User Prompt (Agent Panel)"] --> B["Agent (LLM)"];
    B --> C["Tool Call: make_artifact(fileType, title, content)"];
    C --> D["IPC: applyCanvasToolCall (Renderer)"];
    D --> E["deliverAgentArtifact(toolCall)"];
    E --> F["importWorkbenchLocalAssetFile(content, fileType)"];
    F --> G["Local Asset (nomi-local://asset/...)"];
    G --> H["createCanvasNode(kind: 'agent-artifact', result: { url: assetUrl })"];
    H --> I["Generation Canvas: AgentArtifactNode"];
    I --> J["Render Artifact (e.g., <img> for SVG)"];
```
Sources:
- [tests/ux/agent-artifact.walk.mjs]()
- [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts]()
- [docs/plan/2026-09-06-agent-artifact-node.md]()

---

# Page: 3D Director's Workbench (Scene3D)

# 3D Director's Workbench (Scene3D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director-render.html
- docs/engineering/concept-owners-director-s1.json
- docs/evidence/2026-10-04-director-3dbox-ruler/calibration-manifest.json
- docs/evidence/2026-10-04-director-3dbox-ruler/calibration.html
- docs/evidence/2026-10-04-director-3dbox-ruler/cross-check-2d-classification.json
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/courtyard-standoff-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/perfume-orbit-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/police-chase-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/report.md
- docs/evidence/2026-10-06-director-3dbox-3c/README.md
- docs/evidence/2026-10-06-director-3dbox-3c/d3-courtyard-director-en.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-courtyard-director-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-1-none-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-3-two-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-4-many-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-5-after-en.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-5-after-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-7-light-zh.png
- docs/fixes/2026-10-04-director-3dbox-ruler.root-cause.json
- docs/fixes/2026-10-04-director-judge-blind-review.root-cause.json
- docs/fixes/2026-10-04-director-s1r3.root-cause.json
- docs/plan/2026-10-03-director-3dbox-eval.md
- docs/plan/2026-10-04-director-3dbox-3b-design-card.md
- docs/plan/2026-10-04-director-3dbox-phase3.md
- docs/plan/2026-10-04-director-3dbox-ruler.md
- docs/plan/2026-10-04-director-3dbox-s1.md
- docs/plan/2026-10-04-director-3dbox-s1r3.md
- docs/plan/2026-10-05-director-3dbox-3c-design-card.md
- electron/agentLane/laneDesktopReads.test.ts
- electron/agentLane/laneDesktopTools.test.ts
- electron/agentLane/laneDesktopTools.ts
- electron/agentLane/laneExtendedDesktopPorts.test.ts
- electron/agentLane/laneExtendedDesktopPorts.ts
- electron/shared/agentCapabilities/generationInvocationContext.ts
- electron/shared/director/aiSceneSchema.ts
- electron/shared/director/directorPlanSchema.ts
- electron/shared/director/vocab.ts
- evals/director/S1-ROUND2-REPORT.md
- evals/director/S1-ROUND3-REPORT.md
- evals/director/adapters.ts
- evals/director/binding.ts
- evals/director/cardIntegrity.test.ts
- evals/director/cardSchema.test.ts
- evals/director/cardSchema.ts
- evals/director/cards/all.json
- evals/director/cards/benchmarks.json
- evals/director/judge/bait.ts
- evals/director/judge/calibrate.html
- evals/director/judge/crossCheck.test.ts
- evals/director/judge/crossCheck.ts
- evals/director/judge/preregister.test.ts
- evals/director/judge/preregister.ts
- evals/director/judge/prompts.ts
- evals/director/judge/readback.test.ts
- evals/director/judge/readback.ts
- evals/director/judge/render.ts
- evals/director/judge/report.test.ts
- evals/director/judge/report.ts
- evals/director/judge/review.test.ts
- evals/director/judge/review.ts
- evals/director/judge/run.ts
- evals/director/judge/schema.ts
- evals/director/run.ts
- evals/director/s1Adapter.test.ts
- evals/director/s1Adapter.ts
- evals/director/s1OraclePlans.ts
- evals/director/scorer.test.ts
- evals/director/scorer.ts
- scripts/director-calibration-align.mjs
- skills/director-3dbox/SKILL.md
- src/workbench/generationCanvas/nodes/director/agent/CLAUDE.md
- src/workbench/generationCanvas/nodes/director/agent/CameraMoveCaptureHost.tsx
- src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.overrides.test.ts
- src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.ts
- src/workbench/generationCanvas/nodes/director/agent/attachCameraMoveToTarget.test.ts
- src/workbench/generationCanvas/nodes/director/agent/attachCameraMoveToTarget.ts
- src/workbench/generationCanvas/nodes/director/agent/cameraMoveVocab.ts
- src/workbench/generationCanvas/nodes/director/agent/directorPreviewCapture.test.ts
- src/workbench/generationCanvas/nodes/director/agent/directorPreviewCapture.ts
- src/workbench/generationCanvas/nodes/director/model/CLAUDE.md
- src/workbench/generationCanvas/nodes/director/model/aiScene.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.regressions.json
- src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.test.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/directorSpatialInvariants.characterization.test.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/directorStage.test.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/directorStage.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/s1SceneTemplates.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.test.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.ts
- src/workbench/generationCanvas/nodes/director/model/compiler/stageSightline.ts
- src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.test.ts
- src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts
- src/workbench/generationCanvas/nodes/director/model/directorPreviewState.test.ts
- src/workbench/generationCanvas/nodes/director/model/directorPreviewState.ts
- src/workbench/generationCanvas/nodes/director/model/directorShotSummaries.test.ts
- src/workbench/generationCanvas/nodes/director/model/directorSpace.ts
- src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.test.ts
- src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.ts
- src/workbench/generationCanvas/nodes/director/model/plan/directorPlanner.ts
- src/workbench/generationCanvas/nodes/director/panels/shotStrip/shotLabels.test.ts
- src/workbench/generationCanvas/nodes/director/panels/shotStrip/shotLabels.ts
- src/workbench/generationCanvas/nodes/director/scene/carryGroupPick.test.ts
- tests/ux/agent-default-model-real.paid.mjs
- tests/ux/agent-domain-owners.walk.mjs

</details>



The **Scene3D** subsystem provides a Three.js-based environment for staging mannequins, configuring lighting, and capturing camera trajectories. It serves as the "Director's Workbench," allowing users (and AI agents) to bridge the gap between abstract storytelling and spatial composition. It translates natural language staging directives into precise 3D scenes that serve as reference frames for video generation.

## 1. Scene3D Architecture Overview

The system is built on `@react-three/fiber` and manages a complex state encompassing objects (mannequins, lights), cameras, environment settings, and trajectories.

### Core Data Flow: Staging to Capture
The workflow typically begins with a `StagingSpec` (natural language vocabulary) which is transformed into a `Scene3DState`. This state is rendered in the `Scene3DFullscreen` editor or processed off-screen via `CameraMoveCaptureHost`.

**System Bridge: Natural Language to 3D Entities**

| Natural Language (stagingBuilder) | Code Entity / Constant | Implementation Detail |
| :--- | :--- | :--- |
| `layout: 'facing'` | `placeCharacters` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:124-152]() | Arranges 2 characters facing each other or in a circle. |
| `pose: 'point'` | `MANNEQUIN_POSE_PRESETS` [src/workbench/generationCanvas/nodes/director/model/posePresets.ts:1-1]() | Applies calibrated bone rotations for a pointing gesture. |
| `shot: 'medium'` | `SHOT_FRAMING` [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:48-50]() | Adjusts camera FOV and distance for a medium shot. |
| `facing: 'camera'` | `FACING_DEG` [src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.ts:1-1]() | Rotates the mannequin 0° relative to the default forward axis. |

Sources: [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:1-167](), [src/workbench/generationCanvas/nodes/director/model/posePresets.ts:1-1](), [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:48-50](), [src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.ts:1-1]()

---

## 2. Director Plan Compiler (`directorPlanCompiler`)

The `directorPlanCompiler` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:3]() is a core component responsible for translating a high-level `DirectorPlan` [electron/shared/director/directorPlanSchema:20-23]() into a detailed `DirectorProject` [src/workbench/generationCanvas/nodes/director/model/directorTypes:12]() suitable for 3D rendering and evaluation. It orchestrates actor placement, blocking, camera trajectory generation, and spatial auditing.

### Compilation Process
The compilation involves several stages:
1.  **Actor Placement:** Actors are placed on the stage based on their `placement` relations (e.g., `at`, `in_front_of`) relative to other actors or scene references [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:124-152](). This uses `resolvePlacement` from `stageRelations` [src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.ts:26]().
2.  **Blocking Application:** Actor movements and actions (`blocking`) are translated into `trajectoryClips` and `actionClips` for `DirectorObject`s [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:156-167](). This involves resolving action aliases via `actionLibrary` [src/workbench/generationCanvas/nodes/director/model/actionLibrary.ts:16]().
3.  **Camera Trajectory Generation:** For each `DirectorPlanShot`, camera positions and orientations are calculated based on subject, shot size, angle, height, and move kind. This process considers spatial invariants and sightlines to ensure the subject is visible and the camera avoids collisions [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:200-200]().
4.  **Spatial Auditing:** The compiled project undergoes a `directorSpatialAudit` [src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.ts:22]() to check for physical inconsistencies like object overlaps, floating objects, or cameras inside subjects. Issues are reported as `DirectorCompileIssue` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:88-95]().

### Key Functions and Data Structures
*   `compileDirectorPlan(plan: DirectorPlan)`: The main entry point for compilation, returning a `DirectorCompileResult` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:96-107]().
*   `Stage`: An internal representation of the scene during compilation, holding `DirectorObject`s, references, and scene configuration [src/workbench/generationCanvas/nodes/director/model/compiler/directorStage.ts:24]().
*   `placeActors`: Handles initial actor placement on the `Stage` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:124-152]().
*   `applyBlocking`: Translates `blocking` directives into object trajectories and actions [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:156-167]().
*   `buildCameraTrajectory`: Generates camera motion paths, considering `sightBlockers` and `chooseClearView` [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:200-200]().

### Spatial Invariants and Auditing
The `directorSpatialAudit` module [src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.ts:22]() defines a set of `SPATIAL_CRITERIA` [src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.ts:22]() to validate the physical plausibility of the generated 3D scene. These criteria include:
*   No objects floating above the ground.
*   No objects clipping through each other.
*   Camera not inside an object.
*   Subject visible to the camera.

These checks are crucial for the "Director's Workbench" to produce physically sound scenes, and they are used in evaluation harnesses to measure the quality of generated plans [src/workbench/generationCanvas/nodes/director/model/compiler/directorSpatialInvariants.characterization.test.ts:22-22]().

#### Spatial Invariants Diagram
```mermaid
graph TD
    A[DirectorPlan] --> B{directorPlanCompiler};
    B --> C[buildStage];
    C --> D[placeActors];
    D --> E[applyBlocking];
    E --> F[buildCameraTrajectory];
    F --> G[DirectorProject];
    G --> H{auditDirectorSpace};
    H -- Issues --> I[DirectorCompileIssue];
    H -- Spatial Audit Context --> J[directorEvalMeasurement];
    J --> K[DirectorMeasurements];
    K --> L[evals/director/scorer.ts];
    L --> M[CardScore];

    subgraph "Spatial Invariants"
        H -- Checks --> H1[No Floating Objects];
        H -- Checks --> H2[No Object Overlap];
        H -- Checks --> H3[Camera Not Inside Object];
        H -- Checks --> H4[Subject Visible];
    end
```
Sources: [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.ts:1-558](), [electron/shared/director/directorPlanSchema:19-23](), [src/workbench/generationCanvas/nodes/director/model/directorTypes:12](), [src/workbench/generationCanvas/nodes/director/model/compiler/directorStage.ts:24](), [src/workbench/generationCanvas/nodes/director/model/compiler/stageRelations.ts:26](), [src/workbench/generationCanvas/nodes/director/model/actionLibrary.ts:16](), [src/workbench/generationCanvas/nodes/director/model/directorSpatialAudit.ts:22](), [src/workbench/generationCanvas/nodes/director/model/compiler/directorSpatialInvariants.characterization.test.ts:22-22](), [src/workbench/generationCanvas/nodes/director/model/compiler/directorPlanCompiler.test.ts:1-234]()

---

## 3. Director Planner (`directorPlanner`)

The `directorPlanner` [src/workbench/generationCanvas/nodes/director/model/plan/directorPlanner.ts:3]() is responsible for generating a `DirectorPlan` from a natural language prompt. It acts as the interface between the AI agent system and the 3D staging logic.

### Planner Contract
The planner adheres to a strict contract defined in `SYSTEM` prompt [src/workbench/generationCanvas/nodes/director/model/plan/directorPlanner.ts:26-29](), which includes:
*   **Deterministic Output:** Returns exactly one JSON object matching `DirectorPlan v2` schema.
*   **Intent-Based:** Expresses intent using relations, blocking, shot size, angle, height, and camera move, avoiding direct geometric coordinates.
*   **Entity Contract:** Copies user-mentioned actors and scene objects verbatim, using stable ASCII IDs.
*   **Shot Contract:** Ensures every shot has a subject, covers the requested time, and uses legal values for shot parameters.
*   **Scene and Schema Contract:** Adheres to predefined `scene.environment`, `scene.template`, `setPieces`, `placement` relations, and `blocking` verbs.

### Data Flow
The planner takes a prompt, attempts to generate a `DirectorPlan`, and validates it against the schema. It also tracks usage metrics like token counts.

```mermaid
graph TD
    A[User Prompt] --> B{directorPlanner};
    B -- Generates --> C[Raw DirectorPlan JSON];
    C --> D{directorPlanSchema.parse};
    D -- Validated --> E[DirectorPlan];
    E --> F[normalizeDirectorPlan];
    F --> G[Normalized DirectorPlan];
    G --> H[directorPlanCompiler];
    H --> I[DirectorProject];
    B -- Reports --> J[PlannerUsage];
    B -- Reports --> K[PlannerResult];
```
Sources: [src/workbench/generationCanvas/nodes/director/model/plan/directorPlanner.ts:1-219](), [electron/shared/director/directorPlanSchema:1-1]()

---

## 4. Preview Capture and State

The `directorPreviewState` [src/workbench/generationCanvas/nodes/director/model/directorPreviewState.ts:1-1]() module manages the state related to 3D scene previews, especially during generation. It determines if a preview is currently being rendered or if a previous generation attempt failed.

### Key Concepts
*   `directorPreviewSpendBlock`: A mechanism to block new generations if a preview is already in progress or if a previous one failed, ensuring only one preview is active at a time [src/workbench/generationCanvas/nodes/director/model/directorPreviewState.ts:1-1]().
*   `directorPreviewCapture`: This is the process of capturing frames from the 3D scene to generate a preview video or image sequence. The `applyDirectorWrite` agent tool [src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.ts:1-1]() can trigger this capture.

### Preview State Management
The `directorPreviewState` is a Zustand store that holds information about the current preview status, including any blocking conditions. This state is consumed by the UI to provide feedback to the user and by the generation runner to prevent concurrent operations.

Sources: [src/workbench/generationCanvas/nodes/director/model/directorPreviewState.ts:1-1](), [src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.ts:1-1](), [src/workbench/generationCanvas/nodes/director/model/directorPreviewState.test.ts:1-1]()

---

## 5. Camera Trajectory and Evaluation

The system provides robust mechanisms for defining, evaluating, and measuring camera trajectories.

### Trajectory Definition
Camera trajectories are defined using `Waypoint`s [src/workbench/generationCanvas/nodes/director/model/directorTypes:12]() which specify position, target, time, and FOV. These waypoints are interpolated using Catmull-Rom or linear sampling, with shortest arc angle interpolation for rotations [src/workbench/generationCanvas/nodes/director/model/trajectoryEval.ts:1-1]().

### Director Evaluation Measurement (`directorEvalMeasurement`)
The `directorEvalMeasurement` module [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:1-1]() is a critical, zero-React, geometry-only component for offline director evaluation. It produces deterministic frame samples, pinhole projections, shot-size and camera-motion recognition, and continuity checks.

#### Key Features
*   **Frame Sampling:** `sampleDirectorProject` generates `FrameSample`s at a specified FPS and duration [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:8-8]().
*   **Pinhole Projection:** `projectPoint` and `projectBounds` calculate 2D projections of 3D points and bounding boxes onto the camera's view plane [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:137-164]().
*   **Shot Size Recognition:** `measureShotSize` determines `EvalShotSize` (e.g., '特写', '中景') based on projected subject height and predefined `FIGURE_SHOT_LADDER` or `OBJECT_SHOT_LADDER` [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:30-47]().
*   **Camera Motion Recognition:** `recognizeCameraMotion` identifies camera movements (e.g., 'orbit_right', 'follow') by analyzing changes in camera position and orientation relative to the subject over time [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:8-8]().
*   **Continuity Checks:** `measureContinuity` identifies issues like camera entering objects (`camera-inside`) or subjects going out of frame [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:8-8]().

#### Shot Ladders
The system uses distinct shot ladders for figures and objects to determine shot size:
*   `FIGURE_SHOT_LADDER`: Based on the visible fraction of a character's body [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:30-38]().
*   `OBJECT_SHOT_LADDER`: Based on how much of the frame an object fills [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:39-47]().

### Director Evaluation Harness
The `evals/director` directory contains the evaluation framework for director plans. This includes:
*   **Director Cards:** `cardSchema.ts` defines the schema for evaluation cards, which specify expected scene, actors, blocking, and shots [evals/director/cardSchema.ts:1-1]().
*   **Scorer:** `scorer.ts` evaluates a compiled `DirectorProject` against a `DirectorCard`, producing a `CardScore` with layered scores (L0-L5) and reasons for deviations [evals/director/scorer.ts:1-1]().
*   **Adapters:** `adapters.ts` provides functions to adapt various plan formats (e.g., S1 oracle plans) into `DirectorProject`s for evaluation [evals/director/adapters.ts:1-1]().
*   **Judge:** `judge/run.ts` orchestrates the evaluation process, including rendering videos, running LLM-based reviews, and generating reports [evals/director/judge/run.ts:1-1]().

This evaluation harness is crucial for ensuring the quality and consistency of director plans generated by AI agents and for tracking regressions [docs/plan/2026-10-03-director-3dbox-eval.md:1-127]().

#### Evaluation Harness Diagram
```mermaid
graph TD
    A[DirectorCard (Expected Plan)] --> B{evals/director/adapters.ts};
    B -- Adapts --> C[DirectorPlan];
    C --> D{directorPlanCompiler};
    D --> E[DirectorProject];
    E --> F{directorEvalMeasurement};
    F --> G[DirectorMeasurements];
    G --> H{evals/director/scorer.ts};
    H -- Scores --> I[CardScore];
    I --> J[evals/director/judge/run.ts];
    J -- Generates --> K[Evaluation Report];

    subgraph "DirectorEvalMeasurement Details"
        F -- Samples --> F1[FrameSample];
        F -- Projects --> F2[ProjectionBox];
        F -- Recognizes --> F3[EvalShotSize];
        F -- Recognizes --> F4[CameraMove];
        F -- Checks --> F5[Continuity Issues];
    end
```
Sources: [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.ts:1-549](), [src/workbench/generationCanvas/nodes/director/model/directorEvalMeasurement.test.ts:1-1](), [src/workbench/generationCanvas/nodes/director/model/trajectoryEval.ts:1-1](), [src/workbench/generationCanvas/nodes/director/model/directorTypes:12](), [evals/director/cardSchema.ts:1-1](), [evals/director/scorer.ts:1-512](), [evals/director/adapters.ts:1-696](), [evals/director/judge/run.ts:1-301](), [docs/plan/2026-10-03-director-3dbox-eval.md:1-127]()

---

# Page: Canvas Store & State Management

# Canvas Store & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/engineering/direction-check-storyboard-empty-group.md
- docs/evidence/2026-10-10-group-header/en-dark/01-default-and-two-colors.png
- docs/evidence/2026-10-10-group-header/en-dark/02-selected-toolbar-no-outline.png
- docs/evidence/2026-10-10-group-header/en-dark/03-toolbar-icons.png
- docs/evidence/2026-10-10-group-header/en-dark/04-generate-all-confirm-cancelled.png
- docs/evidence/2026-10-10-group-header/zh-light/01-default-and-two-colors.png
- docs/evidence/2026-10-10-group-header/zh-light/02-selected-toolbar-no-outline.png
- docs/evidence/2026-10-10-group-header/zh-light/03-toolbar-icons.png
- docs/evidence/2026-10-10-group-header/zh-light/04-generate-all-confirm-cancelled.png
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/fixes/2026-10-08-canvas-explicit-delete-write-port.root-cause.json
- docs/fixes/2026-10-08-storyboard-empty-group.root-cause.json
- docs/fixes/2026-10-10-group-header-chrome.root-cause.json
- docs/fixes/2026-10-10-group-layer-stacking.root-cause.json
- docs/lessons/tailwind-content-ts-classnames-silently-dropped.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/plan/2026-10-07-canvas-landing-direction-check.md
- docs/plan/2026-10-10-group-header-board-parity.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
- electron/capabilityCore/verify985PreviewPayload.test.ts
- electron/capabilityCore/verify985SingleShotRead.test.ts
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
- electron/projects/projectCanvasWrite.ts
- electron/projects/projectsIpc.ts
- scripts/build-tailwind.test.ts
- scripts/station-waits-baseline.json
- src/devlab/designLab/canvasFrame/canvasFrameLabKit.tsx
- src/devlab/designLab/canvasFrame/canvasFrameStates.tsx
- src/devlab/designLab/canvasFrame/states/01-frame.tsx
- src/devlab/designLab/canvasGrouping/canvasGroupingLabKit.tsx
- src/devlab/designLab/shotTable/ShotTableStage.tsx
- src/devlab/designLab/shotTable/states/01-table.tsx
- src/i18n/locales/actionCopy.test.ts
- src/workbench/ai/lane/laneReceiptClient.ts
- src/workbench/ai/resident/residentShellDisplay.ts
- src/workbench/capability/verify985SpendGate.test.ts
- src/workbench/generationCanvas/components/CollapsedGroupCard.test.ts
- src/workbench/generationCanvas/components/FrameContextMenu.tsx
- src/workbench/generationCanvas/components/GenerationCanvas.tsx
- src/workbench/generationCanvas/components/groupFrameCensus.test.ts
- src/workbench/generationCanvas/components/groupFrameLabel.test.ts
- src/workbench/generationCanvas/components/useCanvasFrameActions.ts
- src/workbench/generationCanvas/components/useCanvasGroupToolbar.ts
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/generationCanvas/events/canvasUndoJournal.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.test.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.ts
- src/workbench/generationCanvas/reactFlow/canvasLayerOrder.test.ts
- src/workbench/generationCanvas/reactFlow/canvasLayerOrder.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.test.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.ts
- src/workbench/generationCanvas/runner/diskWriteInterleave.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.background.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.ts
- src/workbench/generationCanvas/store/canvasDocumentCommit.ts
- src/workbench/generationCanvas/store/canvasGraphActions.ts
- src/workbench/generationCanvas/store/canvasNodeActions.ts
- src/workbench/generationCanvas/store/canvasRunActions.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.test.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.ts
- src/workbench/generationCanvas/store/canvasStoreTypes.ts
- src/workbench/generationCanvas/store/deletedNodeArrivingOutcome.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.ts
- src/workbench/generationCanvas/store/nodeRunOutcome.ts
- src/workbench/generationCanvas/store/productionCanvasHistorySignals.test.ts
- src/workbench/production/ProductionCanvasLandingHost.projectScope.test.tsx
- src/workbench/production/ProductionCanvasLandingHost.tsx
- src/workbench/production/productionCanvasSignals.ts
- src/workbench/production/reportReattachedShotNodes.ts
- src/workbench/project/projectPersistenceService.agentTurn.test.ts
- tests/ux/canvas-card-stack.walk.mjs
- tests/ux/canvas-frame.walk.mjs
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/design-lab-canvas-frame.walk.mjs
- tests/ux/full-walk/escapeLedger/AUD-20261005-15.json
- tests/ux/full-walk/escapeLedger/AUD-20261005-18.json
- tests/ux/full-walk/escapeLedger/REAL-20261010-01.json
- tests/ux/full-walk/escapeLedger/REAL-20261010-02.json
- tests/ux/group-header-real-app.walk.mjs
- tests/ux/group-layer-order.walk.mjs
- tests/ux/ui-rules-census.shots.mjs

</details>



The Generation Canvas state management system is built on **Zustand** with **Immer** middleware, providing a reactive, type-safe, and transactional data layer for the node-based workspace. It manages the lifecycle of nodes, edges, and groups, while maintaining a robust audit trail through an event-based "shadow log" system.

## Store Architecture & Data Flow

The `useGenerationCanvasStore` is the central authority for the generation workspace. It is composed of multiple slices (Node, Graph, and Run actions) to maintain modularity while sharing a unified state.

### Store Composition
The store utilizes `subscribeWithSelector` and `immer` to handle complex nested state updates efficiently.

| Slice | Responsibility | Key File |
| :--- | :--- | :--- |
| **Node Actions** | Creation, movement, selection, and deletion of nodes. | [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-67]() |
| **Graph Actions** | Connection logic, edge mode management, and group operations. | [src/workbench/generationCanvas/store/canvasGraphActions.ts:133-136]() |
| **Run Actions** | Execution status, progress tracking, and result history. | [src/workbench/generationCanvas/store/canvasRunActions.ts:1-1]() |

Sources: [src/workbench/generationCanvas/store/generationCanvasStore.ts:46-47](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-67](), [src/workbench/generationCanvas/store/canvasGraphActions.ts:133-136](), [src/workbench/generationCanvas/store/canvasRunActions.ts:1-1]()

### Natural Language to Code Entity Mapping (State)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Canvas State'"]
        B["'Node Properties'"]
        C["'Connection Lines'"]
        D["'Undo/Redo Stack'"]
        E["'Groups'"]
    end

    subgraph "Code Entity Space"
        A1["GenerationCanvasState"]
        B1["GenerationCanvasNode"]
        C1["GenerationCanvasEdge"]
        D1["canvasUndoJournal.ts"]
        E1["NodeGroup"]
    end

    A -- "implements" --> A1
    B -- "defined by" --> B1
    C -- "represented as" --> C1
    D -- "managed in" --> D1
    E -- "defined by" --> E1

    style A1 font-family:monospace
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
    style E1 font-family:monospace
```
Sources: [src/workbench/generationCanvas/store/canvasStoreTypes.ts:6-15](), [src/workbench/generationCanvas/events/canvasUndoJournal.ts:1-1]()

## Event Replay & Undo Journal

Nomi implements a "Shadow Log" pattern where every state mutation emits a `CanvasShadowEvent`. This enables two critical features:
1.  **Crash Recovery**: Replaying the "event tail" onto a snapshot to recover unsaved changes [src/workbench/generationCanvas/store/canvasStoreTypes.ts:120-121]().
2.  **Undo/Redo**: The journal tracks `txnId` (Transaction ID) to treat multi-event gestures as atomic units [src/workbench/generationCanvas/events/canvasEventEmitter.ts:79-80]().

### Event Propagation Diagram

```mermaid
sequenceDiagram
    participant Store as "generationCanvasStore.ts"
    participant Emitter as "canvasEventEmitter.ts"
    participant Journal as "canvasUndoJournal.ts"
    participant Reducer as "canvasEventReducer.ts"
    participant Main as "Electron Main Process"

    Store->>Store: Apply Immer Mutation
    Store->>Emitter: emitCanvasGesture(events)
    Emitter->>Journal: appendToUndoJournal(batch)
    Emitter->>Main: IPC: events.append(projectId, batch)
    Note over Reducer: Used for replay/hydration
```
Sources: [src/workbench/generationCanvas/store/generationCanvasStore.ts:19-20](), [src/workbench/generationCanvas/events/canvasEventEmitter.ts:104-109](), [src/workbench/generationCanvas/events/canvasEventReducer.ts:18-18]()

### Key Functions
*   `emitCanvasGesture`: The primary entry point for logging actions. It deep-copies payloads to ensure JSON safety and prevents Immer draft leakage [src/workbench/generationCanvas/events/canvasEventEmitter.ts:84-103]().
*   `applyCanvasEvent`: A pure function reducer that projects events onto a `CanvasProjection` [src/workbench/generationCanvas/events/canvasEventReducer.ts:18-18]().
*   `pushUndoSnapshot`: Captures the current state into the undo stack [src/workbench/generationCanvas/events/canvasUndoJournal.ts:9-10]().

Sources: [src/workbench/generationCanvas/events/canvasEventEmitter.ts:84-103](), [src/workbench/generationCanvas/events/canvasEventReducer.ts:18-18](), [src/workbench/generationCanvas/events/canvasUndoJournal.ts:9-10]()

## Canvas Write Boundary

The `canvasWriteBoundary` module [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:1-1]() defines a critical mechanism for managing concurrent writes to the canvas state, especially in the context of AI agent proposals. It categorizes actions into different layers: `session`, `edit`, `fact:landing`, `fact:run`, and `document` [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:19-19]().

### Action Layers and Their Implications

| Layer | Description | Interrupts Pending Write? | Example Actions |
| :--- | :--- | :--- | :--- |
| `session` | Does not modify the project document (e.g., selection, draft text, read operations, connection gestures). Does not interrupt ongoing proposals. | No | `setGenerationAiDraft`, `selectNode` |
| `edit` | User or Agent edits that modify the document. Interrupts other pending proposals and creates an undo point. | Yes | `addNode`, `updateNode`, `deleteSelectedNodes` |
| `fact:landing` | Final results landing on nodes (only written by the runner). Interrupts other pending proposals. | Yes | `addNodeResult`, `landNodeContent` |
| `fact:run` | Runtime state (status, progress, run records, temporary storage). Not a new edit, does not interrupt. Accepted tasks are never cancelled. | No | `setNodeStatus`, `setNodeProgress`, `appendNodeRun` |
| `document` | Whole-graph or whole-node writes, typically from a unified commit point. | Yes | `restoreSnapshot`, `applyEventTail`, `undo`, `redo` |

Sources: [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:19-19](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21-42](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:53-53]()

### Write Boundary Mechanism

The `withCanvasWriteBoundary` higher-order function wraps store actions to enforce these rules [src/workbench/generationCanvas/store/generationCanvasStore.ts:46-47]().
*   `interruptPendingCanvasWrite()`: Synchronously ends any compensatable segment before a new one starts, preventing partial projections or incorrect undo barriers [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:109-115]().
*   `ownPendingCanvasWrite()`: Establishes a new owner for a pending write, handling cancellation of previous owners if necessary [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:124-129]().
*   `whenCanvasWriteBoundarySettled()`: Allows derived renderer metadata writes to defer until a durable transaction has released ownership [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:78-80]().

This system ensures data integrity and predictable behavior, especially when AI agents are actively modifying the canvas.

Sources: [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:1-1](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:19-19](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21-42](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:53-53](), [src/workbench/generationCanvas/store/generationCanvasStore.ts:46-47](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:109-115](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:124-129](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:78-80]()

## Proposal Transactions & Compensation

For AI-driven changes, Nomi uses a **Proposal Transaction** system (`proposalTxn`). This ensures that multi-step AI operations (e.g., creating 5 nodes and connecting them) are atomic.

*   **Atomic Application**: If any step in a batch fails, the system applies `CompensationOp` to roll back only the changes made within that transaction, leaving user work untouched [src/workbench/generationCanvas/agent/proposalTxn.ts:131-138]().
*   **Selective Undo**: Unlike standard Undo (which reverts the entire timeline), a "Proposal Undo" specifically targets the effects of one AI proposal by applying inverse operations [src/workbench/generationCanvas/agent/proposalUndo.ts:1-8]().
*   **User Edit Detection**: Before reverting an AI proposal, the system checks `ProposalWatchNode` to see if the user has manually edited the AI's output, prompting for confirmation if data would be lost [src/workbench/generationCanvas/agent/proposalUndo.ts:91-102]().

Sources: [src/workbench/generationCanvas/agent/proposalTxn.ts:2-5](), [src/workbench/generationCanvas/agent/proposalUndo.ts:135-153]()

## Document Commit

The `canvasDocumentCommit.ts` module [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:1-1]() handles the loading and saving of the entire canvas state.

*   `restoreSnapshot`: Replaces the entire canvas state with a given snapshot, typically used when loading a project [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:10-10]().
*   `readDocumentSnapshot`: Returns a deep copy of the current canvas state, suitable for persistence [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:20-20]().
*   `applyExternalGraph`: Integrates an external graph into the current canvas, used for scenarios like importing workflows [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:30-30]().

The `bumpPersistRevision` function [src/workbench/generationCanvas/store/canvasGuards.ts:15-15]() is called after any change that should trigger a save, incrementing a revision counter to signal that the document needs to be persisted.

Sources: [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:1-1](), [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:10-10](), [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:20-20](), [src/workbench/generationCanvas/store/canvasDocumentCommit.ts:30-30](), [src/workbench/generationCanvas/store/canvasGuards.ts:15-15]()

## Layout & Normalization

### Tidy Canvas Layout
The `tidyCanvasLayout` function provides a "Storyboarding" organization for the canvas. It calculates positions based on:
1.  **Node Footprints**: Uses `getGenerationNodeFootprintSize` to ensure consistent spacing [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:30-32]().
2.  **Target Aspect Ratio**: Reverses the layout width based on the screen's aspect ratio so the nodes fill the viewport effectively [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:135-145]().
3.  **Dependency Flow**: Materials (inputs) are placed at the top, followed by Shot nodes ordered by `shotIndex` [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:178-185]().

Sources: [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:30-32](), [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:135-145](), [src/workbench/generationCanvas/store/tidyCanvasLayout.ts:178-185]()

### Snapshot Normalization
The `canvasSnapshotNormalizer` (used in `normalizeStoreSnapshot`) ensures that incoming data (from disk or AI) adheres to the current schema, preventing "dangling" references or missing categories [src/workbench/generationCanvas/store/canvasSnapshotNormalizer.ts:1-1](). This is crucial for maintaining data consistency across different versions and sources.

Sources: [src/workbench/generationCanvas/store/canvasSnapshotNormalizer.ts:1-1]()

## Guard Rails & Safety

| Feature | Implementation | File |
| :--- | :--- | :--- |
| **Collision Avoidance** | `resolveInsertionPosition` prevents new nodes from overlapping existing ones in the same category. | [src/workbench/generationCanvas/store/canvasNodeActions.ts:85-91]() |
| **Node Locking** | `setNodeLocked` prevents AI tools from modifying specific nodes while allowing user overrides. | [src/workbench/generationCanvas/store/canvasNodeActions.ts:71-72]() |
| **Timeline Reconciliation** | `reconcileTimelineForDeletedNodes` ensures that deleting a node also cleans up references in the video timeline. | [src/workbench/generationCanvas/store/canvasNodeActions.ts:19-21]() |
| **Edit Bursting** | `pushEditBurstBarrier` groups rapid text edits (e.g., typing a prompt) into a single undo point if they occur within 3 seconds. | [src/workbench/generationCanvas/store/canvasNodeActions.ts:54-64]() |
| **Automatic Mode Promotion** | `autoPromoteTargetModeForEdge` automatically switches a target node's generation mode if a connected edge requires a different mode, ensuring compatibility and preventing user errors. This is an idempotent operation. | [src/workbench/generationCanvas/store/canvasGraphActions.ts:41-59]() |

Sources: [src/workbench/generationCanvas/store/canvasNodeActions.ts:85-91](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:71-72](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:19-21](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:54-64](), [src/workbench/generationCanvas/store/canvasGraphActions.ts:41-59]()

---

# Page: Generation Runner & Task Execution

# Generation Runner & Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/audit/2026-06-16-reference-split-and-apimart-params.md
- docs/audit/2026-06-30-mode-coverage-audit.md
- docs/audit/2026-08-27-provider-model-discovery.md
- docs/engineering/concept-owners/production.paid-submission-exit.json
- docs/fixes/2026-09-03-eta-history-identity.root-cause.json
- docs/fixes/2026-09-09-batch-regen-timeline-reconcile.root-cause.json
- docs/fixes/2026-09-20-storyboard-confirmation-target.root-cause.json
- docs/fixes/2026-09-24-canvas-connection-ring-dead-ends.root-cause.json
- docs/fixes/2026-09-24-library-missing-assets-blocks-open.root-cause.json
- docs/fixes/2026-09-24-video-reference-default.root-cause.json
- docs/fixes/2026-10-08-paid-post-single-exit.root-cause.json
- docs/plan/2026-08-27-pr183-task-contract-fix.md
- docs/plan/2026-08-27-provider-model-discovery.md
- docs/plan/2026-10-08-paid-post-single-exit-direction-check.md
- docs/plan/2026-10-08-paid-post-single-exit.md
- electron/ai/onboarding/modelListSafety.test.ts
- electron/ai/onboarding/modelListSafety.ts
- electron/ai/requestPipeline.test.ts
- electron/ai/requestPipeline.ts
- electron/capabilityCore/apimartGenerationProvider.test.ts
- electron/capabilityCore/apimartGenerationProvider.ts
- electron/capabilityCore/directorPreviewDurationRead.test.ts
- electron/capabilityCore/generationProviderBootstrap.test.ts
- electron/capabilityCore/generationProviderBootstrap.ts
- electron/catalog/assetValueScheme.test.ts
- electron/catalog/assetValueScheme.ts
- electron/catalog/catalogCommit.mappingRedaction.test.ts
- electron/catalog/comfyuiMediaWire.test.ts
- electron/catalog/comfyuiWorkflowBindingNormalize.ts
- electron/catalog/comfyuiWorkflowCorpus.test.ts
- electron/catalog/comfyuiWorkflowFixtures.ts
- electron/catalog/comfyuiWorkflowTaskContract.ts
- electron/catalog/parameterReferenceContract.test.ts
- electron/catalog/parameterReferenceContract.ts
- electron/productionRun/productionGateIdempotency.test.ts
- electron/runtime.provider-adapter.test.ts
- electron/shared/comfyCertificationFixtures.test.ts
- electron/shared/comfyCertificationFixtures.ts
- electron/shared/modelContextWindow.ts
- electron/shared/modelContextWindowCatalog.test.ts
- electron/shared/modelContextWindowCatalog.ts
- electron/shared/nomiErrorCodes.ts
- electron/vendor/vendorHttp.test.ts
- electron/vendor/vendorHttp.ts
- electron/vendorEndpoint.test.ts
- electron/vendorEndpoint.ts
- src/config/modelCatalogMeta.test.ts
- src/config/modelCatalogMeta.ts
- src/i18n/locales/generationCommon.ts
- src/workbench/ai/NoTextModelRecoveryCard.tsx
- src/workbench/ai/workbenchAiTypes.ts
- src/workbench/api/modelCatalogApi.ts
- src/workbench/capability/directorPreviewBlocksOp.ts
- src/workbench/capability/directorPreviewDuration.spendGate.test.ts
- src/workbench/capability/storyboardPresent.test.ts
- src/workbench/creation/storyboard/exec/storyboardBatchLanding.test.ts
- src/workbench/creation/storyboard/exec/storyboardOverrides.integration.test.ts
- src/workbench/creation/storyboard/exec/storyboardRowActions.ts
- src/workbench/generationCanvas/agent/connectNodesCapability.integration.test.ts
- src/workbench/generationCanvas/agent/referenceEdgeCapability.test.ts
- src/workbench/generationCanvas/agent/referenceEdgeCapability.ts
- src/workbench/generationCanvas/components/CardStackPeeks.test.ts
- src/workbench/generationCanvas/components/CardStackPeeks.tsx
- src/workbench/generationCanvas/components/batchPlanPreview.test.ts
- src/workbench/generationCanvas/components/batchPlanPreview.ts
- src/workbench/generationCanvas/model/groupPort.ts
- src/workbench/generationCanvas/model/nodeContext.ts
- src/workbench/generationCanvas/model/parameterReferenceSlots.test.ts
- src/workbench/generationCanvas/model/parameterReferenceSlots.ts
- src/workbench/generationCanvas/nodes/NodeErrorReport.tsx
- src/workbench/generationCanvas/nodes/completeNodeConnection.test.ts
- src/workbench/generationCanvas/nodes/completeNodeConnection.ts
- src/workbench/generationCanvas/runner/audioActions.ts
- src/workbench/generationCanvas/runner/canRunGenerationNode.test.ts
- src/workbench/generationCanvas/runner/catalogTaskActions.test.ts
- src/workbench/generationCanvas/runner/catalogTaskActions.ts
- src/workbench/generationCanvas/runner/catalogTaskResolve.ts
- src/workbench/generationCanvas/runner/classifyGenerationError.test.ts
- src/workbench/generationCanvas/runner/connectedTextPrompt.test.ts
- src/workbench/generationCanvas/runner/customCapabilityContract.integration.test.ts
- src/workbench/generationCanvas/runner/generationNodeExecutor.ts
- src/workbench/generationCanvas/runner/generationQueue.test.ts
- src/workbench/generationCanvas/runner/generationReferenceResolver.test.ts
- src/workbench/generationCanvas/runner/generationReferenceResolver.ts
- src/workbench/generationCanvas/runner/generationRunController.ts
- src/workbench/generationCanvas/runner/generationRunWaves.ts
- src/workbench/generationCanvas/runner/hostingRememberPersistence.test.ts
- src/workbench/generationCanvas/runner/parameterReferenceCatalog.test.ts
- src/workbench/generationCanvas/runner/parameterReferenceVideoRelay.test.ts
- src/workbench/generationCanvas/runner/referenceSlots.test.ts
- src/workbench/generationCanvas/runner/referenceSlots.ts
- src/workbench/generationCanvas/runner/referenceUrl.test.ts
- src/workbench/generationCanvas/runner/referenceUrl.ts
- src/workbench/generationCanvas/runner/usableVendorModel.test.ts
- src/workbench/generationCanvas/runner/usableVendorModel.ts
- src/workbench/generationCanvas/spend/SpendConfirmDialog.tsx
- src/workbench/generationCanvas/spend/spendConfirm.test.ts
- src/workbench/generationCanvas/spend/spendConfirm.ts
- src/workbench/generationCanvas/spend/spendConfirmQueue.test.ts
- src/workbench/observability/classifyError.ts
- src/workbench/observability/narrate.ts
- src/workbench/observability/noChargeClaims.test.ts
- src/workbench/production/useProductionStatus.ts
- tests/transport-spike/volcengine-seedream-i2i-probe.cjs
- tests/ux/full-walk/playbooks/pb10-node-display-rules.walk.mjs
- tests/ux/reference-url-scheme-boot.walk.mjs

</details>



The **Generation Runner** is the core execution engine of the Nomi Generation Canvas. It manages the lifecycle of AI generation tasks, from resolving complex graph-based references and projecting parameters based on model archetypes to handling asynchronous execution with retry logic and error classification.

## 1. Generation Run Controller

The `generationRunController` serves as the entry point for executing node tasks. It orchestrates the flow between the UI state (Zustand store), the execution engine, and the human-in-the-loop spend confirmation.

### Key Functions
- **`runGenerationNode`**: The primary execution function. It updates node status to `queued`, manages retries for recoverable network errors, and persists results to the project store [src/workbench/generationCanvas/runner/generationRunController.ts:167-170](). It also handles asset upload consent [src/workbench/generationCanvas/runner/generationRunController.ts:53-56]() and archetype mode switching based on connected references [src/workbench/generationCanvas/runner/generationRunController.ts:38-43]().
- **`confirmAndRunNode`**: A high-level wrapper that checks for sufficient "Spend Grants" (tokens/credits) and prompts the user for confirmation before invoking `runGenerationNode` [src/workbench/generationCanvas/runner/generationRunController.ts:220-244]().
- **Retry Logic**: Implements exponential backoff for specific error codes (408, 429, 5xx) and common network failures like "Failed to fetch" [src/workbench/generationCanvas/runner/generationRunController.ts:15-16]().

### Data Flow: Execution Pipeline
```mermaid
graph TD
  A["UI: Generate Button"] --> B["confirmAndRunNode"]
  B --> C{"Spend Confirmation Required?"}
  C -- "Yes" --> D["confirmGenerationSpend"]
  D -- "User Confirms" --> E["resolveAssetUploadConsent"]
  E -- "Consent Granted/Not Needed" --> F["runGenerationNode"]
  F --> G["generationNodeExecutor"]
  G --> H["catalogTaskActions"]
  H --> I["Main Process: runWorkbenchTaskByVendor"]
  I --> J["Model Vendor API"]
  J --> K["Result / Error"]
  K --> L["Store: addNodeResult / setNodeStatus"]
```
Sources: [src/workbench/generationCanvas/runner/generationRunController.ts:95-163](), [src/workbench/generationCanvas/runner/catalogTaskActions.ts:104-169](), [src/workbench/generationCanvas/spend/spendConfirm.ts:56-60](), [src/workbench/generationCanvas/runner/assetUploadConsent.ts:53-56]().

## 2. Reference Resolution & Slots

Nomi uses a "Single Source of Truth" for references, ensuring that what the user sees in the UI matches what is sent to the AI model.

### Reference Slots (`referenceSlots.ts`)
The `readParameterReferenceSlots` function extracts declared reference slots from a node's `meta` [src/workbench/generationCanvas/model/parameterReferenceSlots.ts:10-20](). These slots define how external assets (images, videos) are mapped to specific model inputs. This is used by `NodeParameterControls` to render the ①②③ numbered tiles in the UI.

### Reference Resolver (`generationReferenceResolver.ts`)
Before execution, `resolveGenerationReferences` crawls the graph to gather assets:
- **First/Last Frame**: Derived from `first_frame` and `last_frame` edges [src/workbench/generationCanvas/runner/generationReferenceResolver.ts:57-72]().
- **Asset Split**: Automatically separates images, videos, and audio based on the source node's result type to prevent "asset poisoning" (e.g., sending a video URL into an image-only slot) [src/workbench/generationCanvas/runner/generationReferenceResolver.ts:107-130]().
- **Video Relay**: Detects if a video node is connected to a `first_frame` slot, triggering a frame-extraction pre-process instead of sending the raw video [src/workbench/generationCanvas/runner/generationReferenceResolver.ts:57-63]().
- **Parameter Reference Inputs**: Collects references specifically mapped to named parameter slots, especially relevant for ComfyUI workflows [src/workbench/generationCanvas/runner/catalogTaskActions.ts:107-114]().

Sources: [src/workbench/generationCanvas/model/parameterReferenceSlots.ts:2-40](), [src/workbench/generationCanvas/runner/generationReferenceResolver.ts:34-160](), [src/workbench/generationCanvas/runner/catalogTaskActions.ts:107-114]().

## 3. Archetype Parameter Projection

Models in Nomi are abstracted into **Archetypes** (e.g., `seedance-2`, `kling-3.0`). This allows the system to project generic UI inputs into vendor-specific API payloads.

### Archetype Meta Projection
- **`buildArchetypeInputParams`**: Converts the internal `node.meta` state and resolved references into the `archetypeInput` object. This ensures "Mode Mutex" — only parameters valid for the current mode (e.g., `omni` vs `first-frame`) are included in the request [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:251-300]().
- **Character Indexing**: Maps `@` mentions in the prompt to `character{N}` tokens based on the sorted order of reference images, matching the `reference_image_urls` array sent to the vendor [src/workbench/generationCanvas/runner/catalogTaskActions.ts:118-130]().
- **Reference Edge Capability**: The `referenceEdgeCapability.ts` module defines rules for valid connections between nodes based on archetype slots. `validateReferenceEdge` checks if a source node's asset type can be consumed by a target node's archetype in a given mode [src/workbench/generationCanvas/agent/referenceEdgeCapability.ts:24-26](). This prevents "blind connections" where an agent might connect nodes in a way the model cannot process.

### Code-to-Logic Mapping
| Code Entity | Natural Language Concept | Role |
| :--- | :--- | :--- |
| `currentArchetypeMode` | "Generation Mode" | Determines if the node is in "Image-to-Video", "Text-to-Video", etc. |
| `ArchetypeReferenceSlotKind` | "Reference Type" | Defines `first_frame`, `character_ref`, `style_ref`. |
| `projectPromptForSend` | "Prompt Refinement" | Replaces `@` mentions with `character1`, `character2`. |
| `InlineParameterBar` | "Quick Settings" | The UI bar at the bottom of a node for model/variant selection. |
| `validateReferenceEdge` | "Connection Validity" | Checks if a reference edge is valid between two nodes based on their archetypes. |

Sources: [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:1-52](), [src/workbench/generationCanvas/runner/catalogTaskActions.ts:104-169](), [src/workbench/generationCanvas/agent/referenceEdgeCapability.ts:24-26]().

## 4. Task Execution & Catalog Actions

`catalogTaskActions.ts` prepares the final DTO (Data Transfer Object) for the Electron main process.

### Implementation Details
- **`buildCatalogTaskRequest`**: Constructs the `TaskRequestDto`. It includes `extras` like `grantId` for billing and `forceRerun` to bypass server-side caches when a user explicitly clicks "Regenerate" [src/workbench/generationCanvas/runner/catalogTaskActions.ts:104-169](). It also handles ComfyUI-specific parameter contracts to ensure correct mapping of reference inputs [src/workbench/generationCanvas/runner/catalogTaskActions.ts:94-105]().
- **`runCatalogGenerationTask`**: Orchestrates the task submission, polling for results, and handling of various progress phases (`queued`, `resolving`, `generating`, `finalizing`) [src/workbench/generationCanvas/runner/catalogTaskActions.ts:290-649]().
- **Error Classification**: Uses `classifyGenerationError` to translate raw API errors (e.g., "NSFW content detected", "Insufficient balance") into human-readable hints and actionable UI states [src/workbench/observability/classifyError.ts:1-50](). This function is a single source of truth for error messages across generation and dialogue domains.
- **Recoverable Timeouts**: If a task exceeds the client-side timeout but might still be processing on the server, it enters a `recoverable` state, allowing the user to "Pull Result" later without re-paying [src/workbench/generationCanvas/runner/recoverableTimeout.ts:1-20]().
- **Spend Confirmation**: The `confirmGenerationSpend` function in `spendConfirm.ts` presents a dialog to the user detailing the estimated cost and required hosting disclosures before a generation task proceeds [src/workbench/generationCanvas/spend/spendConfirm.ts:56-60](). This dialog is a single point of control for various types of confirmations (`generation`, `reference`, `plan`, `contract`, `anchorCheckpoint`) [src/workbench/generationCanvas/spend/spendConfirm.ts:73-77]().

Sources: [src/workbench/generationCanvas/runner/catalogTaskActions.ts:104-169](), [src/workbench/generationCanvas/runner/generationRunController.ts:167-170](), [src/workbench/observability/classifyError.ts:1-50](), [src/workbench/generationCanvas/spend/spendConfirm.ts:56-60]().

## 5. Batch Plan Preview

When a node has ungenerated ancestors (e.g., a video node connected to an ungenerated image node), Nomi prevents "naked runs."

### Dependency Waves
- **`collectUngeneratedReferenceAncestors`**: Recursively finds all upstream nodes that must be generated first [src/workbench/generationCanvas/runner/referenceAncestors.ts:1-30]().
- **`buildDependencyWaves`**: Groups these nodes into sequential "waves" (e.g., Wave 0: all images; Wave 1: the final video) [src/workbench/generationCanvas/runner/dependencyWaves.ts:1-40]().
- **`BatchPlanPreview`**: A UI overlay that shows the user the execution plan, total cost, and a single "Confirm All" button to start the sequence [src/workbench/generationCanvas/components/batchPlanPreview.ts:1-50](). This component also allows users to toggle individual plan rows, affecting which nodes are included in the batch [src/workbench/generationCanvas/spend/spendConfirm.ts:110-111]().

### System Architecture: Node Execution Context
```mermaid
classDiagram
  class NodeGenerationComposer {
    +handleGenerate()
    +insertMention(url)
  }
  class generationRunController {
    +runGenerationNode(nodeId)
    +confirmAndRunNode(nodeId)
  }
  class generationNodeExecutor {
    +executor(node, context)
  }
  class catalogTaskActions {
    +buildCatalogTaskRequest()
    +runCatalogGenerationTask()
  }
  class generationReferenceResolver {
    +resolveGenerationReferences()
  }
  class classifyGenerationError {
    +classifyGenerationError(message)
  }
  class spendConfirm {
    +confirmGenerationSpend(request)
  }

  NodeGenerationComposer --> generationRunController : Trigger
  generationRunController --> spendConfirm : Request Confirmation
  generationRunController --> generationNodeExecutor : Invoke
  generationNodeExecutor --> generationReferenceResolver : Resolve Assets
  generationNodeExecutor --> catalogTaskActions : Prepare DTO & Run Task
  catalogTaskActions --> classifyGenerationError : Handle Errors
```
Sources: [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:122-137](), [src/workbench/generationCanvas/runner/generationRunController.ts:95-163](), [src/workbench/generationCanvas/runner/generationNodeExecutor.ts:1-50](), [src/workbench/observability/classifyError.ts:1-50](), [src/workbench/generationCanvas/spend/spendConfirm.ts:56-60]().

---

# Page: Storyboard Plan Editor

# Storyboard Plan Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-20-media-change-by-change-review.md
- docs/audit/2026-09-20-popover-escape-change-by-change-review.md
- docs/design/2026-09-06-storyboard-v6-contact-sheet.png
- docs/fixes/2026-09-20-anchored-popover-escape.root-cause.json
- docs/fixes/2026-09-20-canvas-image-aspect.root-cause.json
- docs/fixes/2026-09-25-canvas-generate-ignores-production-shot.root-cause.json
- docs/plan/2026-06-14-reference-sheets-and-connected-categories.md
- docs/plan/2026-09-20-anchored-popover-escape.md
- docs/plan/2026-09-28-production-shot-claim.md
- docs/plan/2026-10-06-storyboard-batch-select.md
- scripts/pre-push-scan-guards.mjs
- src/devlab/designLab/storyboard/states/01-rows.tsx
- src/devlab/designLab/storyboard/states/03-zone.tsx
- src/devlab/designLab/storyboard/storyboardFixtures.ts
- src/devlab/designLab/storyboard/storyboardLabKit.tsx
- src/i18n/locales/storyboardEditor.ts
- src/workbench/creation/DocumentListSidebar.tsx
- src/workbench/creation/storyboard/StoryboardPlanEditor.tsx
- src/workbench/creation/storyboard/StoryboardSelectionToolbar.structure.test.ts
- src/workbench/creation/storyboard/StoryboardSelectionToolbar.tsx
- src/workbench/creation/storyboard/StoryboardShotTable.tsx
- src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx
- src/workbench/creation/storyboard/exec/storyboardExec.test.ts
- src/workbench/creation/storyboard/exec/storyboardRowStatus.ts
- src/workbench/creation/storyboard/shotRow/ShotComposerBar.tsx
- src/workbench/creation/storyboard/shotRow/ShotReferenceStrip.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardFrameActions.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardRowShell.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx
- src/workbench/creation/storyboard/shotRow/shotFrameGeometry.ts
- src/workbench/creation/storyboard/shotRow/storyboardRowDensity.ts
- src/workbench/creation/storyboard/storyboardDInteractions.test.ts
- src/workbench/creation/storyboard/storyboardDInteractions.ts
- src/workbench/creation/storyboard/storyboardSelectionMigration.test.ts
- src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts
- src/workbench/generationCanvas/agent/applyCanvasToolCall.ts
- src/workbench/generationCanvas/agent/availableModels.test.ts
- src/workbench/generationCanvas/agent/availableModels.ts
- src/workbench/generationCanvas/agent/candidateNodeMeta.ts
- src/workbench/generationCanvas/agent/generationCanvasTools.ts
- src/workbench/generationCanvas/agent/materializationStamp.test.ts
- src/workbench/generationCanvas/agent/materializationStamp.ts
- src/workbench/generationCanvas/agent/storyboardAnchorPolicy.test.ts
- src/workbench/generationCanvas/agent/storyboardAnchorPolicy.ts
- src/workbench/generationCanvas/agent/storyboardPlan.test.ts
- src/workbench/generationCanvas/agent/storyboardPlan.ts
- src/workbench/generationCanvas/agent/storyboardPlanEdits.test.ts
- src/workbench/generationCanvas/agent/storyboardPlanEdits.ts
- src/workbench/generationCanvas/components/canvasProductionScope.test.ts
- src/workbench/generationCanvas/components/canvasProductionScope.ts
- src/workbench/generationCanvas/nodes/useNodeMediaMeasurement.test.ts
- src/workbench/generationCanvas/nodes/useNodeMediaMeasurement.ts
- src/workbench/production/productionShotOwnership.test.ts
- src/workbench/production/productionShotOwnership.ts
- tests/ux/_composerFixedFooter.mjs
- tests/ux/_creationResourceTree.mjs
- tests/ux/_feel.browser.mjs
- tests/ux/canvas-batch-production.walk.mjs
- tests/ux/creation-plan-delete-undo.walk.mjs
- tests/ux/feel-exemptions.json

</details>



The Storyboard Plan Editor, located at `src/workbench/creation/storyboard/StoryboardPlanEditor.tsx` [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:1-127](), is a core component of Nomi's creation workspace. It provides a tabular interface for users to review, edit, and materialize storyboard plans into canvas nodes. This editor serves as the primary execution surface for generating content based on a storyboard, allowing for individual shot generation, batch operations, and managing reference assets.

The editor's design emphasizes a "plan-first" approach, where the storyboard plan is the source of truth, and canvas nodes are materialized as a side effect. This ensures consistency between the plan and the generated canvas content.

## Storyboard Plan Data Model

The storyboard plan is represented by the `StoryboardPlan` type [src/workbench/generationCanvas/agent/storyboardPlan.ts:12](), which includes a title, a list of `PlanAnchor`s (reference cards), and a list of `PlanShot`s (individual shots).

```typescript
export type StoryboardPlan = {
  title: string
  anchors: PlanAnchor[]
  shots: PlanShot[]
}

export type PlanAnchor = {
  id: string
  kind: PlanAnchorKind // 'character', 'scene', 'prop', 'style'
  name: string
  description: string
  carrier: 'visual' | 'text' // Whether it's a visual reference or just text
  // ... other fields like modelKey, modelVendor, modeId, params, variants
}

export type PlanShot = {
  index: number
  shotId: string
  shotKind: 'video' | 'image'
  durationSec: number
  anchorIds: string[] // IDs of anchors referenced by this shot
  prompt: string
  // ... other fields like modelKey, modelVendor, modeId, params, referenceBindings
}
```
Sources:
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:12-14]()

### Plan Edits

The `storyboardPlanEdits.ts` module [src/workbench/generationCanvas/agent/storyboardPlanEdits.ts]() provides functions for modifying the `StoryboardPlan`. These functions ensure that edits maintain the integrity of the plan, such as `addAnchor`, `removeAnchor`, `updateAnchor`, `addShot`, `duplicateShotAt`, `insertShotAt`, `moveShot`, `updateShotPrompt`, and `updateShotAt`.

For example, `updateShotAt` allows patching specific fields of a `PlanShot`:
```typescript
export type PlanShotPatch = Partial<Omit<PlanShot, 'index' | 'shotId'>>
export function updateShotAt(plan: StoryboardPlan, index: number, patch: PlanShotPatch): StoryboardPlan { /* ... */ }
```
Sources:
- [src/workbench/generationCanvas/agent/storyboardPlanEdits.ts]()

## Storyboard Plan Editor UI

The `StoryboardPlanEditor` component [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:129-146]() orchestrates the display and interaction with the storyboard plan. It uses several sub-components:

- `StoryboardAnchorZone`: Manages the display and interaction of `PlanAnchor`s.
- `StoryboardShotTable`: Displays the `PlanShot`s in a tabular format.
- `StoryboardBulkBar`: Provides controls for batch operations on selected shots.
- `StoryboardPlanEditorFooter`: Shows overall progress and batch generation controls.

### StoryboardAnchorZone

The `StoryboardAnchorZone` component [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:24]() renders the "anchor cards" which are visual or text references that can be linked to individual shots. Each anchor card is represented by a `StoryboardAnchorRow` [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:87-101]().

Anchor cards have:
- A `kind` (character, scene, prop, style) [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:48-53]().
- A `carrier` (visual or text) [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:130-138]().
- A name and description.
- Model selection and parameters, if it's a visual anchor [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:36-39]().
- Generation status and actions (generate, regenerate, recover, lock/unlock) [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:88-98]().

Text anchors (e.g., for style) do not have a visual frame or generation parameters, as their description is the primary output [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:45-46]().

### StoryboardShotTable

The `StoryboardShotTable` component [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:26]() renders the list of `PlanShot`s. Each shot is displayed as a `StoryboardShotRow` [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:166-169]().

Key features of a shot row:
- **Visual Column**: Contains the shot's preview frame (`StoryboardShotFrame`) [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:44-52]() and a reference strip (`ShotReferenceStrip`) [src/workbench/creation/storyboard/shotRow/ShotReferenceStrip.tsx]().
- **Content Column**: Includes the prompt editor (`WorkbenchEditor`), model/mode selection, and parameter controls (`ShotComposerBar`) [src/workbench/creation/storyboard/shotRow/ShotComposerBar.tsx]().
- **Status Indicators**: Shows generation status (ready, generating, failed, recoverable, done, locked) [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:20-28]().
- **Actions**: Generate, regenerate, recover, lock/unlock, copy, delete, move, and agent handoff [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:84-105]().
- **Selection**: Each row has a checkbox for batch selection [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:69-70]().
- **Variants**: Displays historical versions of a shot's generation results [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:71-75]().

#### Shot Frame Geometry

The `StoryboardShotFrame` [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:44-52]() is responsible for rendering the visual preview of a shot. It uses `frameMediaBox` [src/workbench/creation/storyboard/shotRow/shotFrameGeometry.ts]() to determine the consistent dimensions for all frames in the table, ensuring alignment regardless of individual shot aspect ratios. If a shot's aspect ratio differs from the overall table's default, the media is contained within the frame, and its specific aspect ratio is displayed as a badge [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:58-64]().

#### Row Status Derivation

The status of each shot row (e.g., `done`, `generating`, `failed`, `locked`, `recoverable`) is derived from the underlying canvas nodes and their generation status. This derivation is handled by `deriveStoryboardRowRuntimes` and `deriveAnchorCardRuntimes` in `storyboardRowStatus.ts` [src/workbench/creation/storyboard/exec/storyboardRowStatus.ts](). This ensures that the UI accurately reflects the real-time state of generation tasks on the canvas.

### StoryboardBulkBar

The `StoryboardBulkBar` [src/workbench/creation/storyboard/StoryboardBulkBar.tsx]() appears when multiple shots are selected. It provides actions that can be applied to the entire selection, such as:
- Bulk model and mode selection (`applyBulkModelToShots`) [src/workbench/creation/storyboard/storyboardBulkModelScope.ts]().
- Bulk parameter editing (`applyBulkParamToShots`) [src/workbench/creation/storyboard/storyboardBulkParamScope.ts]().
- Batch generation (`onGenerateSelected`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:88]().
- Batch deletion (`onDeleteSelected`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:89]().
- Batch skip/unskip (`onToggleSkip`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:94]().
- Agent handoff (`onAgentHandoff`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:104]().

### Batch Selection, Skip, and Lock

- **Selection**: Users can select multiple rows using checkboxes or `Ctrl`/`Cmd` clicks. The `onSelectionChange` callback [src/workbench/creation/storyboard/StoryboardShotTable.tsx:70]() updates the editor's state with the currently selected rows.
- **Skip**: A shot can be marked as "skipped" (`skippedShotIds`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:95-96](). Skipped shots are excluded from batch generation operations but are not permanently removed or locked. This is a temporary exclusion.
- **Lock**: A shot can be "locked" (`onToggleLockRow`) [src/workbench/creation/storyboard/StoryboardShotTable.tsx:82](). Locked shots are also excluded from batch operations and cannot be regenerated until unlocked. This is a more permanent state to preserve a specific generation result.

## Plan-to-Canvas Materialization

The core functionality of the Storyboard Plan Editor is to materialize the `StoryboardPlan` into actual nodes on the generation canvas. This process is initiated by calling `storyboardPlanToCreateNodesArgs` [src/workbench/generationCanvas/agent/storyboardPlan.ts:60]() which converts the plan data into arguments suitable for the `create_canvas_nodes` tool call.

### `storyboardPlanToCreateNodesArgs`

This function [src/workbench/generationCanvas/agent/storyboardPlan.ts:60-117]() takes a `StoryboardPlan` and options (like default models) and returns a `PlanCreateNodesArgs` object. This object contains:
- `nodes`: An array of `PlanCreatedNode`s, representing the anchors and shots as canvas nodes.
- `edges`: An array of `PlanCreatedEdge`s, representing the connections between nodes (e.g., reference edges).
- `anchorCount`: The number of anchor nodes, used for layout purposes on the canvas.
- `groupCategoryId`: Optionally forces all created nodes into a specific canvas category (e.g., 'shots') [src/workbench/generationCanvas/agent/storyboardPlan.ts:112]().

**Key aspects of materialization:**
- **Anchor Nodes**: Visual anchors (character, scene, prop) are converted into corresponding canvas nodes (`character`, `scene`, `image`). Text anchors (style) do not create canvas nodes [src/workbench/generationCanvas/agent/storyboardPlan.ts:146-150]().
- **Shot Nodes**: Each `PlanShot` is converted into a `video` or `image` canvas node, with its prompt, duration, and model/mode information [src/workbench/generationCanvas/agent/storyboardPlan.ts:133-145]().
- **References as Edges**: `PlanShot.referenceBindings` are translated into `PlanCreatedEdge`s, connecting shot nodes to anchor nodes or other shot nodes (e.g., for first-frame references) [src/workbench/generationCanvas/agent/storyboardPlan.ts:88-94]().
- **Stable IDs**: `stableShotId` [src/workbench/generationCanvas/agent/storyboardPlan.ts:156-157]() is used to generate consistent `clientId`s for nodes, allowing the editor to track and update existing canvas nodes.
- **Provenance**: Metadata about the creation document and storyboard design is embedded into the canvas nodes for traceability [src/workbench/generationCanvas/agent/storyboardPlan.ts:173-182]().

### `applyCanvasToolCall`

The `PlanCreateNodesArgs` is then passed to `applyCanvasToolCall('create_canvas_nodes', args)` [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:57-58](). This function is the single source of truth for mutating the canvas store based on agent tool calls. It handles:
- **Node Creation**: Adds new nodes to the `generationCanvasStore`.
- **Edge Creation**: Connects nodes based on the provided edges, translating `clientId`s to actual node IDs [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:88-90]().
- **Layout**: `layoutStoryboardNodes` [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:23]() arranges the newly created nodes on the canvas, typically placing anchor nodes in a row and shot nodes in a grid below them.
- **No Viewport Changes**: Importantly, `applyCanvasToolCall` does not automatically pan the canvas, focus on new nodes, or switch categories. This behavior is explicitly designed to avoid disrupting the user's current view [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:34-46]().

### Diagram: Storyboard Plan to Canvas Materialization

```mermaid
graph TD
    subgraph "Storyboard Plan Editor (Renderer Process)"
        A[StoryboardPlanEditor.tsx] --> B{StoryboardPlan Data Model}
        B -- "Anchors" --> C[StoryboardAnchorZone.tsx]
        B -- "Shots" --> D[StoryboardShotTable.tsx]
        C --> C1[StoryboardAnchorRow.tsx]
        D --> D1[StoryboardShotRow.tsx]
        D1 -- "Generate Shot" --> E[storyboardRowActions.ts::generateShotRow]
        C1 -- "Generate Anchor" --> F[storyboardRowActions.ts::generateAnchorCard]
        D -- "Batch Generate" --> G[storyboardRowActions.ts::runStoryboardBatch]
    end

    subgraph "Materialization Logic (Renderer Process)"
        E --> H[storyboardPlan.ts::storyboardShotToCreateNodesArgs]
        F --> H
        G --> I[storyboardPlan.ts::storyboardPlanToCreateNodesArgs]
        H --> J{PlanCreateNodesArgs}
        I --> J
    end

    subgraph "Canvas Tool Execution (Renderer Process)"
        J --> K[applyCanvasToolCall.ts::applyCanvasToolCall]
        K -- "create_canvas_nodes" --> L[generationCanvasTools.ts::create_nodes]
        K -- "connect_canvas_edges" --> M[generationCanvasTools.ts::connect_edges]
        K -- "layoutPlannedNodes" --> N[trajectoryLayout.ts::layoutStoryboardNodes]
    end

    subgraph "Generation Canvas (Renderer Process)"
        L --> O[generationCanvasStore::nodes]
        M --> P[generationCanvasStore::edges]
        N --> O
        O & P --> Q[GenerationCanvas.tsx::Render Nodes/Edges]
    end

    subgraph "Generation Runner (Renderer Process)"
        Q -- "User Interaction / Auto-run" --> R[generationNodeExecutor.ts::executeNode]
        R --> S[generationCanvasStore::updateNodeStatus]
        S --> D1 -- "Derive Status" --> D
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style D1 fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#afa,stroke:#333,stroke-width:2px
    style Q fill:#afa,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:24]()
- [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:26]()
- [src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx:87-101]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:166-169]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:44-52]()
- [src/workbench/creation/storyboard/shotRow/ShotReferenceStrip.tsx]()
- [src/workbench/creation/storyboard/shotRow/ShotComposerBar.tsx]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:20-28]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:84-105]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:69-70]()
- [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:71-75]()
- [src/workbench/creation/storyboard/shotRow/shotFrameGeometry.ts]()
- [src/workbench/creation/storyboard/exec/storyboardRowStatus.ts]()
- [src/workbench/creation/storyboard/StoryboardBulkBar.tsx]()
- [src/workbench/creation/storyboard/storyboardBulkModelScope.ts]()
- [src/workbench/creation/storyboard/storyboardBulkParamScope.ts]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:88]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:89]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:94]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:104]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:95-96]()
- [src/workbench/creation/storyboard/StoryboardShotTable.tsx:82]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:60]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:60-117]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:146-150]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:133-145]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:88-94]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:156-157]()
- [src/workbench/generationCanvas/agent/storyboardPlan.ts:173-182]()
- [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:57-58]()
- [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:88-90]()
- [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:23]()
- [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:34-46]()

## Model Selection and Availability

The Storyboard Plan Editor interacts with the model catalog to provide available models and their modes for both anchor cards and shot rows.

### `listAvailableModelsForAgent`

This asynchronous function [src/workbench/generationCanvas/agent/availableModels.ts:114]() is responsible for fetching and processing the list of models available to the agent. It performs the following steps:
1. **Preloads Model Options**: It loads model options for various task kinds (text, image, imageEdit, video, image_to_video) from the model catalog [src/workbench/generationCanvas/agent/availableModels.ts:116-122]().
2. **Retrieves Vendor Preferences**: It fetches user-defined vendor preferences to order the models [src/workbench/generationCanvas/agent/availableModels.ts:123]().
3. **Builds Agent Model Entries**: `buildAgentModelEntries` [src/workbench/generationCanvas/agent/availableModels.ts:40]() filters and transforms the raw `ModelOption`s into `AgentModelEntry` objects.
    - **Archetype Requirement**: Only models with a defined archetype are included, as the agent relies on archetypes for parameter selection and mode configuration [src/workbench/generationCanvas/agent/availableModels.ts:48-53]().
    - **Vendor-ModelKey Identity**: Models are uniquely identified by a combination of `(vendor, modelKey)` to prevent identity collapse when multiple vendors offer models with the same key [src/workbench/generationCanvas/agent/availableModels.ts:35-36]().
    - **Mode and Slot Information**: Each `AgentModelEntry` includes a list of `modes`, with details about their intent, hint, `consumesAnchors` property, parameters, and input `slots` [src/workbench/generationCanvas/agent/availableModels.ts:60-74]().
    - **Variants**: Model variants defined in the archetype are also included [src/workbench/generationCanvas/agent/availableModels.ts:98-106]().
4. **Orders by Preference**: The final list of `AgentModelEntry` is ordered according to the user's vendor preferences [src/workbench/generationCanvas/agent/availableModels.ts:125]().

### Diagram: Model Availability Flow

```mermaid
graph TD
    subgraph "Renderer Process"
        A[StoryboardPlanEditor.tsx] --> B[useModelOptionsState]
        B --> C[listAvailableModelsForAgent]
    end

    subgraph "Model Catalog System"
        C -- "preloadModelOptions(taskKind)" --> D[modelCatalogCache.ts::preloadModelOptions]
        C -- "getVendorPreference()" --> E[vendorPreferenceApi.ts::getVendorPreference]
        D & E --> F[availableModels.ts::buildAgentModelEntries]
        F --> G{AgentModelEntry[]}
    end

    subgraph "Storyboard Editor UI"
        G --> H[StoryboardAnchorRow.tsx::modelOptions]
        G --> I[StoryboardShotRow.tsx::modelOptions]
        H & I --> J{Model/Mode Selection UI}
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [src/workbench/generationCanvas/agent/availableModels.ts:114]()
- [src/workbench/generationCanvas/agent/availableModels.ts:116-122]()
- [src/workbench/generationCanvas/agent/availableModels.ts:123]()
- [src/workbench/generationCanvas/agent/availableModels.ts:40]()
- [src/workbench/generationCanvas/agent/availableModels.ts:48-53]()
- [src/workbench/generationCanvas/agent/availableModels.ts:35-36]()
- [src/workbench/generationCanvas/agent/availableModels.ts:60-74]()
- [src/workbench/generationCanvas/agent/availableModels.ts:98-106]()
- [src/workbench/generationCanvas/agent/availableModels.ts:125]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-03-agent-ui-p0-exception-states.root-cause.json
- docs/fixes/2026-09-24-lane-identity-host-path.root-cause.json
- docs/lessons/dead-i18n-keys-two-causes.md
- docs/lessons/dead-selector-lies-both-ways.md
- docs/plan/2026-09-03-agent-ui-p0-exception-states-impl.md
- docs/plan/2026-10-09-agent-tool-budget.md
- electron/agentLane/laneApprovalGate.ts
- electron/agentLane/laneCanvasTools.ts
- electron/agentLane/laneDesktopInput.ts
- electron/agentLane/laneDesktopRuntime.ts
- electron/agentLane/laneDesktopStructure.test.ts
- electron/agentLane/laneDocumentTools.ts
- electron/agentLane/laneExtendedTools.test.ts
- electron/agentLane/laneExtendedTools.ts
- electron/agentLane/laneFileSystem.mts
- electron/agentLane/laneHost.mts
- electron/agentLane/laneModelContext.test.ts
- electron/agentLane/laneModelContext.ts
- electron/agentLane/laneModelRead.mts
- electron/agentLane/laneNativeAssembly.mts
- electron/agentLane/laneNativeDesktop.mts
- electron/agentLane/lanePromptSections.ts
- electron/agentLane/laneRuntimePort.ts
- electron/agentLane/laneSession.mts
- electron/agentLane/laneTimelineTools.ts
- electron/agentLane/laneToolCatalog.ts
- electron/agentLane/laneToolGroups.mts
- electron/agentLane/laneTools.mts
- electron/capabilityCore/generationSpendDecision.ts
- electron/capabilityCore/mcpGenerationMultiShotSemantic.test.ts
- electron/capabilityCore/mcpLauncherLocale.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.ts
- electron/shared/agentCapabilities/generationPlanSchemas.ts
- electron/shared/agentCapabilities/modelFacingToolRegistry.ts
- electron/shared/agentCapabilities/transportContracts.ts
- electron/shared/agentLane/laneContracts.ts
- electron/shared/agentLane/laneToolContract.ts
- scripts/check-announced-card-rendered.mjs
- src/devlab/designLab/v4/agentPanelV4LabKit.tsx
- src/devlab/designLab/v4/states/03-flow.tsx
- src/devlab/designLab/v4/states/07-spend-params.tsx
- src/i18n/index.ts
- src/i18n/localeNormalize.equivalence.test.ts
- src/i18n/locales/agentPanelV4.ts
- src/i18n/locales/agentResident.ts
- src/workbench/ai/ProjectAgentResidentShell.tsx
- src/workbench/ai/resident/residentReferenceDisplay.ts
- src/workbench/ai/resident/residentReferences.ts
- src/workbench/ai/resident/residentToolDisplay.test.ts
- src/workbench/ai/resident/residentToolDisplay.ts
- src/workbench/ai/v4/AgentPanelV4AskCard.tsx
- src/workbench/ai/v4/AgentPanelV4Cards.tsx
- src/workbench/ai/v4/AgentPanelV4Composer.tsx
- src/workbench/ai/v4/AgentPanelV4Context.tsx
- src/workbench/ai/v4/AgentPanelV4Message.tsx
- src/workbench/ai/v4/AgentPanelV4Panel.tsx
- src/workbench/ai/v4/AgentPanelV4Receipt.tsx
- src/workbench/ai/v4/AgentPanelV4SlotShell.tsx
- src/workbench/ai/v4/agentPanelSpendCard.test.ts
- src/workbench/ai/v4/agentPanelSpendCard.ts
- src/workbench/ai/v4/agentPanelV4Blocks.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.ts
- src/workbench/ai/v4/agentPanelV4Form.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.ts
- src/workbench/ai/v4/agentPanelV4Labels.ts
- src/workbench/ai/v4/agentPanelV4Logic.test.ts
- src/workbench/ai/v4/agentPanelV4Logic.ts
- src/workbench/ai/v4/agentPanelV4MarkdownKernel.test.ts
- src/workbench/ai/v4/agentPanelV4Types.ts
- tests/agent-runtime/lane-b1-contracts.test.mts
- tests/agent-runtime/lane-b1b-real.electron.mts
- tests/agent-runtime/lane-context-budget.test.mts
- tests/agent-runtime/lane-identity-host-path.test.mts
- tests/agent-runtime/lane-session-durability.test.mts
- tests/agent-runtime/lane-tool-contract.test.mts
- tests/agent-runtime/lane-tool-output.test.mts
- tests/agent-runtime/lane-trace-format.test.mts
- tests/agent-runtime/lane-trace-redaction.test.mts
- tests/agent-runtime/laneL1Scenarios.mts
- tests/agent-runtime/stage3-probe-p5-storyboard-schema.test.mts
- tests/ux/design-lab-ask-card-in-panel.walk.mjs
- tests/ux/design-lab-question-card-generality.walk.mjs

</details>



The AI Agent System in Nomi provides intelligent assistance across the video production workflow. It features a resident project agent that interacts with the user through a dedicated UI panel and can utilize a suite of canvas tools to manipulate project elements. This system emphasizes a robust lane runtime, a clear tool-call lifecycle, and critical human-in-the-loop confirmation for actions, especially those involving cost or irreversible changes.

## Agent Architecture Overview

Nomi's agent architecture centers around a **resident project agent** that lives within the application's main workbench. This agent is exposed to the user through the `ProjectAgentResidentShell` [src/workbench/ai/ProjectAgentResidentShell.tsx:94](), which hosts the `AgentPanelV4Panel` [src/workbench/ai/ProjectAgentResidentShell.tsx:25](). The agent's capabilities are extended through a set of **canvas tools** that allow it to read, write, and manipulate elements on the generation canvas.

The core of the agent's operation is its ability to understand user intent, propose actions using its tools, and execute those actions, often requiring user confirmation for sensitive operations.

## Agent Lane Runtime

The agent's backend execution environment is managed by the **Agent Lane Runtime**. This runtime is responsible for:
*   **Session Management**: Handling the lifecycle of agent conversations, including opening, closing, and mapping projects to specific lanes [electron/agentLane/laneHost.mts:17-18]().
*   **Tool Execution**: Orchestrating the execution of agent tools, including applying Nomi's gates and limits (e.g., request limits, repeated failure tracking) [electron/agentLane/laneHost.mts:19-20]().
*   **Transcript Recording**: Appending Nomi's domain-specific records as custom entries into the agent's transcript [electron/agentLane/laneHost.mts:21-22]().

The lane runtime is designed to be thin, offloading heavy lifting like transcript storage, ordering, retries, and cost calculation to the underlying `pi-agent-core` library [electron/agentLane/laneHost.mts:24-27](). It provides a structured port (`laneRuntimePort`) for communication between the main process and the agent's core logic [electron/agentLane/laneRuntimePort.ts:1-11]().

For details, see [Agent Lane Runtime (Backend)](#5.1).

## Agent Panel V4 UI

The user interface for interacting with the agent is the `AgentPanelV4Panel` [src/workbench/ai/v4/AgentPanelV4Panel.tsx:25](), hosted within the `ProjectAgentResidentShell` [src/workbench/ai/ProjectAgentResidentShell.tsx:94](). This panel is composed of several "blocks" or "bricks" (`V4FlowItem`) [src/workbench/ai/v4/agentPanelV4Types.ts:87]() that represent different parts of the conversation and agent activity:
*   **User Bubbles**: Displaying user input (`V4UserBubble`) [src/workbench/ai/v4/AgentPanelV4Message.tsx]().
*   **Assistant Messages**: Showing agent responses, including streaming text and actions (`V4AssistantMessage`) [src/workbench/ai/v4/AgentPanelV4Message.tsx]().
*   **Tool Receipts**: Summarizing tool calls and their outcomes (`V4ToolReceipt`) [src/workbench/ai/v4/AgentPanelV4Receipt.tsx]().
*   **Task Cards**: Representing ongoing or completed tasks, such as generation runs (`V4TaskCard`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:55]().
*   **Intervention Slots**: Critical UI elements for human-in-the-loop confirmation, such as approvals, spend confirmations, or questions (`V4Intervention`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43]().
*   **Queue Rows**: Showing queued commands when the agent is busy (`V4Queue`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43]().
*   **Composer**: The input area for user messages, including model and permission controls (`AgentPanelV4Composer`) [src/workbench/ai/v4/AgentPanelV4Composer.tsx:116]().

The panel also includes a **Context Ring** (`V4ContextRing`) [src/workbench/ai/v4/AgentPanelV4Context.tsx]() that provides a visual summary of token usage and estimated costs.

For details, see [Agent Panel V4 UI](#5.2).

## Agent Capabilities & Canvas Tools

The agent's ability to interact with the Nomi environment is defined by its **capabilities** and implemented through **canvas tools**. These tools are registered in the `electron/shared/agentCapabilities/registry.ts` and allow the agent to perform actions like:
*   **Reading and Writing**: `canvasRead`, `canvasWrite`, `canvasDelete` for manipulating canvas nodes [src/i18n/locales/agentResident.ts:43-44]().
*   **Timeline Operations**: `timelineAdd`, `timelineRead`, `timelineWrite` for interacting with the timeline [src/i18n/locales/agentResident.ts:58-62]().
*   **Export**: `toolExport` for preparing video exports [src/i18n/locales/agentResident.ts:65]().
*   **Asking the User**: `ask_user` for prompting the user for information or decisions [electron/agentLane/laneHost.mts:14]().

When the agent proposes an action that modifies the canvas, it generates a **proposal transaction** (`proposalTxn`) [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34](). These transactions can often be undone (`proposalUndo`) [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:36-46](), providing a safety net for agent-driven changes. The system also includes mechanisms to `reconcile deviations` if the canvas state changes unexpectedly during agent processing.

For details, see [Agent Capabilities & Canvas Tools](#5.3).

## Spend Confirmation & Approval

A critical aspect of the AI Agent System is **human-in-the-loop (HITL) confirmation**, particularly for actions that incur cost or are irreversible. This is managed through a sophisticated approval system:
*   **Spend Cards**: When an agent proposes an action that will incur a cost (e.g., generating images or video), a "spend card" (`V4InterventionKind: 'spend'`) [src/workbench/ai/v4/agentPanelV4Types.ts:47]() is displayed in the intervention slot, detailing the estimated cost (`spendCardDraft`, `estimate`) [src/workbench/ai/v4/agentPanelSpendCard.ts:10-11]().
*   **Approval Policy**: Users can configure their `ProjectAgentApprovalPolicy` [electron/shared/agentCapabilities/capabilityApprovalPolicy.ts]() to control how much intervention is required (e.g., "ask every step," "auto-approve safe changes," "fully automatic") [src/i18n/locales/agentPanelV4.ts:64]().
*   **Approval Receipts**: Once an action is approved, an "approval receipt" is generated, providing a record of the confirmed action.
*   **Spend Arbiter**: The system ensures that only one owner can approve a spend at a time, preventing race conditions and double-spending.

The `useAgentPanelSpendConfirm` hook [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts]() integrates the UI with the backend spend confirmation logic.

For details, see [Spend Confirmation & Approval](#5.4).

## Capability Core & MCP Integration

The headless execution layer for agent capabilities is the **Capability Core**. This layer is responsible for:
*   **Dispatcher**: Routing tool calls to the appropriate handlers.
*   **RPC Server**: Facilitating communication between different parts of the system.
*   **Project Gateway**: Providing a unified interface for agents to access project data, whether from the renderer, disk, or a hybrid source.
*   **Mode A/B**: Supporting different operational modes for agent behavior.
*   **MCP stdio server and protocol**: Integrating with the Model Context Protocol (MCP) for external applications and widgets to extend agent functionality.
*   **Tool Catalog**: Maintaining a registry of all available tools and their specifications.

This core ensures that agent actions are executed consistently and securely, regardless of their origin.

For details, see [Capability Core & MCP Integration](#5.5).

## Production Runs & Multi-Shot Landing

When the agent orchestrates complex generation tasks, these are managed as **production runs**. This involves:
*   **Generation Submission and Outbox**: Submitting generation requests and managing their lifecycle.
*   **Multi-Shot Batch Scheduler**: Efficiently scheduling and executing multiple generation tasks.
*   **Shot Phases and Claims**: Tracking the progress of individual shots within a production run.
*   **Canvas Landing Host**: The mechanism by which generated assets and changes are applied back to the canvas.
*   **Single-Ledger Canvas Landing Projection**: Ensuring that all changes are consistently applied to the canvas state.

This system allows the agent to manage and track large-scale creative outputs, providing a structured way to integrate AI-generated content into the user's project.

For details, see [Production Runs & Multi-Shot Landing](#5.6).

### Agent System Architecture
```mermaid
graph TD
    subgraph "User Interface (Renderer Process)"
        UI[("User Input / Interaction")]
        ProjectAgentResidentShell["ProjectAgentResidentShell.tsx"]
        AgentPanelV4Panel["AgentPanelV4Panel.tsx"]
        AgentPanelV4Composer["AgentPanelV4Composer.tsx"]
        V4Intervention["V4Intervention (Spend/Approval Cards)"]
        V4TaskCard["V4TaskCard (Generation Tasks)"]
        useAgentPanelV4Data["useAgentPanelV4Data"]
        useAgentPanelV4Actions["useAgentPanelV4Actions"]
        CanvasToolsUI["Canvas Tools UI (e.g., Node Creation)"]
    end

    subgraph "Agent Lane Runtime (Main Process)"
        laneHost["laneHost.mts"]
        laneRuntimePort["laneRuntimePort.ts"]
        laneApprovalGate["laneApprovalGate.ts"]
        laneTools["laneTools.mts"]
        laneExtendedTools["laneExtendedTools.ts"]
        laneCanvasTools["laneCanvasTools.ts"]
        laneDocumentTools["laneDocumentTools.ts"]
        laneModelRead["laneModelRead.mts"]
        laneSession["laneSession.mts"]
    end

    subgraph "Capability Core & MCP Integration (Main Process)"
        Dispatcher["Dispatcher"]
        RPCServer["RPC Server"]
        ProjectGateway["ProjectGateway"]
        ToolCatalog["Tool Catalog"]
        MCPIntegration["MCP stdio server/protocol"]
    end

    subgraph "Project State & Persistence"
        GenerationCanvasStore["generationCanvasStore (Zustand)"]
        ProjectPersistence["Project Persistence"]
    end

    subgraph "External Services"
        LLM["LLM (Vendor Models)"]
    end

    UI --> ProjectAgentResidentShell
    ProjectAgentResidentShell --> AgentPanelV4Panel
    AgentPanelV4Panel --> AgentPanelV4Composer
    AgentPanelV4Panel --> V4Intervention
    AgentPanelV4Panel --> V4TaskCard

    AgentPanelV4Composer -- "User Message" --> useAgentPanelV4Actions
    useAgentPanelV4Actions -- "Agent Command" --> laneRuntimePort
    laneRuntimePort -- "Open Lane / Commands" --> laneHost
    laneHost -- "Tool Calls" --> laneTools
    laneTools --> laneCanvasTools
    laneTools --> laneDocumentTools
    laneTools --> laneModelRead
    laneTools --> laneExtendedTools
    laneHost -- "Session Management" --> laneSession

    laneTools -- "Execute Tool" --> Dispatcher
    Dispatcher -- "Tool Execution" --> ProjectGateway
    ProjectGateway -- "Read/Write" --> GenerationCanvasStore
    ProjectGateway -- "Read/Write" --> ProjectPersistence

    Dispatcher -- "LLM Interaction" --> LLM
    laneHost -- "LLM Interaction" --> LLM

    V4Intervention -- "User Approval/Rejection" --> laneApprovalGate
    laneApprovalGate -- "Decision" --> laneHost

    useAgentPanelV4Data -- "Lane Projection" --> laneRuntimePort
    laneRuntimePort -- "Snapshot" --> AgentPanelV4Panel

    CanvasToolsUI -- "Apply Canvas Tool Call" --> GenerationCanvasStore

    style ProjectAgentResidentShell fill:#ace,stroke:#333,stroke-width:2px
    style AgentPanelV4Panel fill:#ace,stroke:#333,stroke-width:2px
    style AgentPanelV4Composer fill:#ace,stroke:#333,stroke-width:2px
    style V4Intervention fill:#ace,stroke:#333,stroke-width:2px
    style V4TaskCard fill:#ace,stroke:#333,stroke-width:2px
    style laneHost fill:#bcf,stroke:#333,stroke-width:2px
    style laneRuntimePort fill:#bcf,stroke:#333,stroke-width:2px
    style laneApprovalGate fill:#bcf,stroke:#333,stroke-width:2px
    style laneTools fill:#bcf,stroke:#333,stroke-width:2px
    style Dispatcher fill:#cde,stroke:#333,stroke-width:2px
    style ProjectGateway fill:#cde,stroke:#333,stroke-width:2px
    style LLM fill:#f9f,stroke:#333,stroke-width:2px
    style GenerationCanvasStore fill:#def,stroke:#333,stroke-width:2px
    style ProjectPersistence fill:#def,stroke:#333,stroke-width:2px
```
Sources: [src/workbench/ai/ProjectAgentResidentShell.tsx:94](), [src/workbench/ai/ProjectAgentResidentShell.tsx:25](), [src/workbench/ai/v4/agentPanelV4Types.ts:87](), [src/workbench/ai/v4/AgentPanelV4Message.tsx](), [src/workbench/ai/v4/AgentPanelV4Receipt.tsx](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:55](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43](), [src/workbench/ai/v4/AgentPanelV4Composer.tsx:116](), [src/workbench/ai/v4/AgentPanelV4Context.tsx](), [electron/agentLane/laneHost.mts:17-22](), [electron/agentLane/laneRuntimePort.ts:1-11](), [src/i18n/locales/agentResident.ts:43-44](), [src/i18n/locales/agentResident.ts:58-62](), [src/i18n/locales/agentResident.ts:65](), [electron/agentLane/laneHost.mts:14](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:36-46](), [src/workbench/ai/v4/agentPanelV4Types.ts:47](), [src/workbench/ai/v4/agentPanelSpendCard.ts:10-11](), [src/i18n/locales/agentPanelV4.ts:64](), [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts]()

### Tool-Call Lifecycle
```mermaid
sequenceDiagram
    participant UI as "Agent Panel V4 UI"
    participant R as "Renderer (useAgentPanelV4Actions)"
    participant MP as "Main Process (laneHost)"
    participant AG as "Approval Gate (laneApprovalGate)"
    participant CC as "Capability Core (Dispatcher)"
    participant LLM as "LLM"
    participant PS as "Project State (Canvas/Timeline)"

    UI->>R: User Input / Command
    R->>MP: laneClient.sendInput(message)
    MP->>LLM: streamText(tools, messages)
    LLM-->>MP: tool_code: tool_call(args)
    MP->>AG: evaluateGate(tool_call)
    alt Requires User Confirmation (e.g., spend, irreversible change)
        AG-->>MP: "Pending Approval"
        MP->>R: Update Lane Projection (pending approval)
        R->>UI: Display V4Intervention (e.g., Spend Card)
        UI->>R: User Confirms / Rejects
        R->>MP: laneClient.settleApproval(decision)
        MP->>AG: settle(decision)
        AG-->>MP: "Approved" / "Denied"
    end
    MP->>CC: Dispatch Tool Execution (execute(args, context))
    CC->>PS: Apply Changes (e.g., applyCanvasToolCall)
    PS-->>CC: Tool Outcome (success/failure)
    CC-->>MP: Tool Outcome
    MP->>LLM: Continue with Tool Result
    LLM-->>MP: LLM Response / Next Tool Call
    MP->>R: Update Lane Projection (new messages, receipts)
    R->>UI: Display V4AssistantMessage / V4ToolReceipt
```
Sources: [src/workbench/ai/v4/AgentPanelV4Panel.tsx:25](), [src/workbench/ai/v4/useAgentPanelV4Actions.ts](), [electron/agentLane/laneHost.mts:17-22](), [electron/agentLane/laneApprovalGate.ts](), [electron/agentLane/laneRuntimePort.ts:1-11](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43](), [src/workbench/ai/v4/AgentPanelV4Message.tsx](), [src/workbench/ai/v4/AgentPanelV4Receipt.tsx](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34]()

---
**Child Pages:**
*   [Agent Lane Runtime (Backend)](#5.1)
*   [Agent Panel V4 UI](#5.2)
*   [Agent Capabilities & Canvas Tools](#5.3)
*   [Spend Confirmation & Approval](#5.4)
*   [Capability Core & MCP Integration](#5.5)
*   [Production Runs & Multi-Shot Landing](#5.6)

---

# Page: Agent Lane Runtime (Backend)

# Agent Lane Runtime (Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/evidence/2026-10-06-director-3dbox-3c/README.md
- docs/evidence/2026-10-06-director-3dbox-3c/d3-courtyard-director-en.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-courtyard-director-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-1-none-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-3-two-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-4-many-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-5-after-en.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-5-after-zh.png
- docs/evidence/2026-10-06-director-3dbox-3c/d3-focus-7-light-zh.png
- docs/fixes/2026-09-18-shot-envelope-fields-die-in-hand-written-projections.root-cause.json
- docs/fixes/2026-09-18-storyboard-external-reference-waiting.root-cause.json
- docs/fixes/2026-09-18-verb-host-input-conformance.root-cause.json
- docs/fixes/2026-09-18-verb-transport-translation-derived.root-cause.json
- docs/fixes/2026-09-24-lane-identity-host-path.root-cause.json
- docs/plan/2026-09-18-tool-layer-handoff.md
- docs/plan/2026-09-18-tool-projection-cancel-job-prototype.md
- docs/plan/2026-09-18-tool-projection-rollout.md
- docs/plan/2026-10-05-director-3dbox-3c-design-card.md
- docs/plan/2026-10-09-agent-tool-budget.md
- docs/plan/tool-projection-rollout-evidence/README.md
- docs/plan/tool-projection-rollout-evidence/model-face-before.json
- docs/plan/tool-projection-rollout-evidence/real-model-walkthrough.md
- electron/agentLane/laneApprovalGate.ts
- electron/agentLane/laneCanvasTools.ts
- electron/agentLane/laneDesktopInput.ts
- electron/agentLane/laneDesktopReads.test.ts
- electron/agentLane/laneDesktopRuntime.ts
- electron/agentLane/laneDesktopStructure.test.ts
- electron/agentLane/laneDesktopTools.test.ts
- electron/agentLane/laneDesktopTools.ts
- electron/agentLane/laneDocumentTools.ts
- electron/agentLane/laneExtendedDesktopPorts.test.ts
- electron/agentLane/laneExtendedDesktopPorts.ts
- electron/agentLane/laneExtendedTools.test.ts
- electron/agentLane/laneExtendedTools.ts
- electron/agentLane/laneFileSystem.mts
- electron/agentLane/laneHost.mts
- electron/agentLane/laneModelContext.test.ts
- electron/agentLane/laneModelContext.ts
- electron/agentLane/laneModelRead.mts
- electron/agentLane/laneNativeAssembly.mts
- electron/agentLane/laneNativeDesktop.mts
- electron/agentLane/lanePromptSections.ts
- electron/agentLane/laneRuntimePort.ts
- electron/agentLane/laneSession.mts
- electron/agentLane/laneTimelineTools.ts
- electron/agentLane/laneToolCatalog.ts
- electron/agentLane/laneToolGroups.mts
- electron/agentLane/laneTools.mts
- electron/agentLane/laneVerbTransport.ts
- electron/capabilityCore/generationSpendDecision.ts
- electron/capabilityCore/mcpGenerationMultiShotSemantic.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.ts
- electron/shared/agentCapabilities/generationInvocationContext.ts
- electron/shared/agentCapabilities/generationPlanSchemas.ts
- electron/shared/agentCapabilities/mcpTransportNames.ts
- electron/shared/agentCapabilities/modelFacingToolRegistry.ts
- electron/shared/agentCapabilities/transportContracts.ts
- electron/shared/agentCapabilities/verbDeclaration.ts
- electron/shared/agentCapabilities/verbDeclarations.test.ts
- electron/shared/agentCapabilities/verbDeclarations.ts
- electron/shared/agentCapabilities/verbs/draftShotsProjection.ts
- electron/shared/agentCapabilities/verbs/readVerbs.ts
- electron/shared/agentCapabilities/verbs/verbDualDomain.test.ts
- electron/shared/agentCapabilities/verbs/verbDualDomain.ts
- electron/shared/agentCapabilities/verbs/verbProjections.test.ts
- electron/shared/agentCapabilities/verbs/verbProjections.ts
- electron/shared/agentCapabilities/verbs/verbSemanticInput.ts
- electron/shared/agentLane/laneContracts.ts
- electron/shared/agentLane/laneToolContract.ts
- scripts/check-announced-card-rendered.mjs
- scripts/check-mcp-operation-constructible.node-test.mjs
- scripts/check-model-face-frozen.node-test.mjs
- scripts/check-verb-host-conformance.node-test.mjs
- scripts/gate-mutation-harness.mjs
- scripts/gate-mutation-harness.node-test.mjs
- scripts/model-face-snapshot.mjs
- src/workbench/generationCanvas/agent/storyboardAnchorReal.test.ts
- src/workbench/generationCanvas/agent/storyboardPromptCompiler.ts
- src/workbench/generationCanvas/nodes/director/agent/CLAUDE.md
- src/workbench/generationCanvas/nodes/director/agent/CameraMoveCaptureHost.tsx
- src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.overrides.test.ts
- src/workbench/generationCanvas/nodes/director/agent/applyDirectorWrite.ts
- src/workbench/generationCanvas/nodes/director/agent/attachCameraMoveToTarget.test.ts
- src/workbench/generationCanvas/nodes/director/agent/attachCameraMoveToTarget.ts
- src/workbench/generationCanvas/nodes/director/agent/directorPreviewCapture.test.ts
- src/workbench/generationCanvas/nodes/director/agent/directorPreviewCapture.ts
- src/workbench/generationCanvas/nodes/director/model/directorPreviewState.test.ts
- src/workbench/generationCanvas/nodes/director/model/directorPreviewState.ts
- src/workbench/generationCanvas/nodes/director/model/directorShotSummaries.test.ts
- src/workbench/generationCanvas/nodes/director/panels/shotStrip/shotLabels.test.ts
- src/workbench/generationCanvas/nodes/director/panels/shotStrip/shotLabels.ts
- tests/agent-runtime/lane-b1-contracts.test.mts
- tests/agent-runtime/lane-b1b-real.electron.mts
- tests/agent-runtime/lane-context-budget.test.mts
- tests/agent-runtime/lane-identity-host-path.test.mts
- tests/agent-runtime/lane-session-durability.test.mts
- tests/agent-runtime/lane-tool-contract.test.mts
- tests/agent-runtime/lane-tool-output.test.mts
- tests/agent-runtime/lane-trace-format.test.mts
- tests/agent-runtime/lane-trace-redaction.test.mts
- tests/agent-runtime/laneL1Scenarios.mts
- tests/agent-runtime/stage3-probe-p5-storyboard-schema.test.mts
- tests/ux/agent-default-model-real.paid.mjs
- tests/ux/agent-domain-owners.walk.mjs
- tests/ux/agent-storyboard-real-model.walk.mjs

</details>



This page details the backend implementation of Nomi's Agent Lane runtime, focusing on the `electron/agentLane` module. It covers the `laneHost.mts`, `laneRuntimePort`, lane contracts, lane tools (including extended tools), the desktop runtime and input mechanisms, verb transport, and the agent-runtime test scenarios. The Agent Lane is a critical component for orchestrating AI agent interactions, ensuring type safety, proper tool execution, and adherence to Nomi's architectural principles.

## Architecture Overview

The Agent Lane runtime in the Electron main process is a **thin host** [electron/agentLane/laneHost.mts:15-15]() designed to manage the lifecycle of agent sessions and integrate with the `pi-agent-core` library. It explicitly avoids responsibilities such as transcript storage, ordering, retries, or cost calculation, delegating these to the `pi-agent-core` library [electron/agentLane/laneHost.mts:22-25](). This design adheres to Nomi's framework boundaries, preventing re-implementation of core agent functionalities.

### Key Responsibilities of `laneHost`

The `laneHost` primarily handles three core functions [electron/agentLane/laneHost.mts:17-20]():
1.  **Lane Lifecycle Management**: Opening and closing sessions, and mapping projects to lanes.
2.  **Guardrails Integration**: Attaching Nomi's approval gates and repeated failure trackers to `pi-agent-core`'s `before_tool` and `after_tool` hooks.
3.  **Domain Record Appending**: Injecting Nomi's domain-specific records into the `pi-agent-core` transcript via `appendCustomEntry`.

### Data Flow: Agent Lane Runtime

This diagram illustrates the high-level data flow within the Agent Lane runtime, showing how requests from the renderer are processed and how `pi-agent-core` interacts with Nomi's domain-specific tools and services.

```mermaid
graph TD
    Renderer["Renderer Process (UI)"] --> IPC["IPC (laneRuntimePort)"]
    IPC --> OpenLane["openLane (laneRuntimePort.ts)"]
    OpenLane --> LaneHost["laneHost.mts (Main Process)"]

    subgraph "pi-agent-core"
        LaneHost --> AgentHarness["AgentHarness (pi-agent-core)"]
        AgentHarness --> LLM["Language Model"]
        LLM --> AgentHarness
        AgentHarness --> ToolExecution["Tool Execution"]
    end

    ToolExecution --> LaneTools["laneTools.mts"]
    LaneTools --> LaneDesktopTools["laneDesktopTools.ts"]
    LaneDesktopTools --> NomiDomainServices["Nomi Domain Services (Canvas, Document, Timeline, etc.)"]
    NomiDomainServices --> LaneDesktopTools
    LaneDesktopTools --> LaneTools

    ToolExecution --> LaneExtendedTools["laneExtendedTools.ts"]
    LaneExtendedTools --> NomiDomainServices

    AgentHarness --> LaneApprovalGate["laneApprovalGate.ts"]
    LaneApprovalGate --> NomiDomainServices

    LaneHost --> LaneProjection["LaneProjection (laneContracts.ts)"]
    LaneProjection --> IPC
    IPC --> Renderer
```
**Sources:** [electron/agentLane/laneHost.mts:15-20](), [electron/agentLane/laneRuntimePort.ts:12-18](), [electron/agentLane/laneTools.mts:1-10](), [electron/agentLane/laneDesktopTools.ts:73-90](), [electron/agentLane/laneExtendedTools.ts:12-14]()

## Lane Contracts and Runtime Port

The `laneRuntimePort.ts` file defines the interface between the Electron main process (which hosts the `pi-agent-core` runtime) and the rest of the Nomi application. This port is crucial because `pi-agent-core` is an ESM-only package, requiring dynamic `import()` from the CJS-based main process [electron/agentLane/laneRuntimePort.ts:3-5]().

Unlike previous iterations, the `laneRuntimePort` delivers `LaneProjection` objects, which are sequences of **ordered parts**, ensuring that the "what was said first, what was done next" sequence is preserved and not inferred [electron/agentLane/laneRuntimePort.ts:10-11]().

### Key Interfaces

*   `LaneHandle`: Represents an active agent session.
*   `LaneProjection`: A snapshot of the agent's conversation, containing an ordered list of `LanePart` objects.
*   `LaneToolEffect`, `LaneToolFailureShape`, `LaneToolNextAction`, `LaneToolSpec`: Define the structure and behavior of agent tools.
*   `LaneToolOutcome`: The result of a tool execution, which can be either successful (`ok: true`) with text and optional details, or a failure (`ok: false`) with a structured `LaneToolFailureShape` [electron/agentLane/laneRuntimePort.ts:43-45](). This structured failure is critical for allowing the model to self-correct.

### `bindLaneTool`

The `bindLaneTool` function is a central utility for creating executable agent tools [electron/agentLane/laneRuntimePort.ts:94-97](). It combines a `LaneToolSpec` (the tool's description) with its `execute` implementation. Crucially, it wraps the `execute` function in a `try-catch` block to convert any uncaught domain exceptions into a structured `LaneDomainFailure` [electron/agentLane/laneRuntimePort.ts:102-115](). This prevents generic error messages from being sent to the model, which would hinder its ability to self-correct.

```mermaid
classDiagram
    direction LR
    class LaneToolSpec {
        +name: string
        +description: string
        +parameters: object
        +prepareArguments(args: unknown): unknown
    }
    class LaneToolExecutionContext {
        +toolCallId: string
        +signal: AbortSignal
        +approvalDecision?: LaneApprovalDecision
        +approvalAnswer?: string
    }
    class LaneToolOutcome {
        +ok: boolean
        +text?: string
        +details?: unknown
        +failure?: LaneToolFailureShape
    }
    class LaneToolDescriptor {
        +spec: LaneToolSpec
        +execute(args: unknown, context: LaneToolExecutionContext): Promise<LaneToolOutcome>
    }
    class LaneDomainFailure {
        +failure: LaneToolFailureShape
    }

    LaneToolSpec <|-- LaneToolDescriptor : "describes"
    LaneToolExecutionContext <|-- LaneToolDescriptor : "provides context"
    LaneToolOutcome <|-- LaneToolDescriptor : "returns"
    LaneToolDescriptor "1" -- "1" LaneDomainFailure : "throws on uncaught error"

    function bindLaneTool(spec, execute)
    bindLaneTool --> LaneToolDescriptor
```
**Sources:** [electron/agentLane/laneRuntimePort.ts:43-45](), [electron/agentLane/laneRuntimePort.ts:94-118]()

## Lane Tools and Extended Tools

Nomi's agent system uses a modular approach for tools, separating their specification (what the tool does and its parameters) from their execution (how it interacts with Nomi's domain services).

### `laneTools.mts`

This module defines the core `AgentHarnessTool` interface for `pi-agent-core` and provides utilities for handling tool results. It's responsible for:
*   **Structured Failures**: Using `pendingToolFailures` to pass structured failure information (`LaneToolPublicFailure`) from the `execute` block to the `after_tool` hook, ensuring that the UI can display meaningful error messages [electron/agentLane/laneTools.mts:57-66]().
*   **Output Truncation**: Implementing `truncateForModel` to prevent context window overflow by truncating large tool results (e.g., full document reads) before they are sent to the LLM [electron/agentLane/laneTools.mts:102-130](). This ensures the model receives actionable information without consuming excessive tokens.
*   **Timeout Handling**: Providing `timeoutFailure` to generate structured error messages for tools that exceed their execution time [electron/agentLane/laneTools.mts:137-144]().

### `laneDesktopTools.ts`

This module creates the desktop-specific agent tools by binding `LaneToolSpec` definitions to their execution logic, which interacts with Nomi's various domain services (Canvas, Document, Timeline). It acts as an adapter layer, translating `pi-agent-core` tool calls into Nomi-specific actions.

Key functions include:
*   `createDesktopLaneTools`: Orchestrates the creation of all desktop-specific tools, including those for canvas, document, timeline, and asking the user [electron/agentLane/laneDesktopTools.ts:73-90]().
*   `resultOf`: A helper function that processes `RuntimeToolDecision` objects and throws a `LaneDomainFailure` if the decision indicates a failure, ensuring consistent error handling [electron/agentLane/laneDesktopTools.ts:55-67]().

### `laneExtendedTools.ts`

This module provides "extended" tool implementations, particularly for actions that involve complex user interaction or policy decisions, such as `draft_shots` and `generate`. It focuses on generating `LaneToolNextAction` messages that accurately reflect the user's experience and the system's state.

Key aspects:
*   **Accurate User Feedback**: `nextActionFor` generates context-aware `userSees` messages based on the tool's outcome and the approval decision [electron/agentLane/laneExtendedTools.ts:88-91](). This prevents the model from giving outdated or incorrect instructions to the user (e.g., telling the user to click a card that has already been approved).
*   **Policy-Driven Actions**: Distinguishes between actions that were automatically approved by policy (`policyStartedGeneration`) and those that required explicit user confirmation (`userAnsweredACard`) [electron/agentLane/laneExtendedTools.ts:28-29]().

## Lane Desktop Runtime and Input

The `laneDesktopRuntime.ts` module is responsible for bootstrapping the agent lane within the Electron main process, handling IPC communication, and managing the agent's context.

### `createDesktopLaneDependencies`

This function sets up the core dependencies for the agent lane, including:
*   **Project Binding**: Ensures the agent operates within the context of a specific project [electron/agentLane/laneDesktopRuntime.ts:84-85]().
*   **Model Selection**: Uses `selectModel` to choose the appropriate text model based on user preferences and model capabilities [electron/agentLane/laneDesktopRuntime.ts:62-77]().
*   **Tool Creation**: Integrates `createDesktopLaneTools` and other tool factories to provide the agent with access to Nomi's domain capabilities [electron/agentLane/laneDesktopRuntime.ts:80-82]().
*   **Input Preparation**: `prepareInput` handles the preparation of user input, including resolving skill contexts and attachments [electron/agentLane/laneDesktopRuntime.ts:49-52]().
*   **Single-Shot Execution**: The `singleShot` method provides a way to execute a single agent command without a full conversational loop, useful for specific UI interactions [electron/agentLane/laneDesktopRuntime.ts:104-114]().

### Input Handling

*   `laneInputAdmission.mjs`: Manages the admission of user input into the agent lane.
*   `laneOriginalInput.mjs`: Handles the original user input and its replay.
*   `laneInputIntent.mjs`: Processes user input to determine the underlying intent.
*   `laneDesktopInput.ts`: Provides desktop-specific input parsing and context handling.
*   `laneRestoredInput.mjs`: Manages the restoration of draft inputs, including resolving attachments [electron/agentLane/laneDesktopRuntime.ts:98-102]().

## Verb Transport

The `laneVerbTransport.ts` module is responsible for translating high-level "verbs" (agent actions) into concrete transport layer calls that Nomi's domain services can understand. This translation layer is crucial for maintaining type safety and ensuring that the agent's intentions are correctly interpreted.

### Key Principles

*   **No Manual Field Lists**: The module explicitly avoids hardcoding field lists for verbs. Instead, it relies on schema projections and aliases defined elsewhere in the codebase [electron/agentLane/laneVerbTransport.ts:1-9](). This prevents inconsistencies and silent data loss that occurred in previous iterations.
*   **Structured Transformation**: For verbs like `draft_shots`, which involve complex transformations (e.g., flattening nested structures or adding default values), explicit transformation logic is applied [electron/agentLane/laneVerbTransport.ts:93-129](). This ensures that the payload sent to the generation lane matches the host's expected schema.
*   **Type Narrowing**: The `VerbTransportCall` type uses discriminated unions to ensure that `toolName` and `args` are correctly typed for each lane (e.g., `generation` lane has specific `GenerationTransportArgs`) [electron/agentLane/laneVerbTransport.ts:60-72]().

```mermaid
graph TD
    AgentVerb["Agent Verb (e.g., 'draft_shots')"] --> VerbToTransportCall["verbToTransportCall (laneVerbTransport.ts)"]

    subgraph "Transformation Logic"
        VerbToTransportCall --> DraftShotsProjection["draftShotsProjection.ts (for 'draft_shots')"]
        DraftShotsProjection --> GenerationCall["generationCall"]
        GenerationCall --> GenerationTransportArgs["GenerationTransportArgs (Type-narrowed)"]
    end

    VerbToTransportCall --> OtherLanes["Other Lanes (timeline, canvas, media, skillRead, skillWrite)"]
    OtherLanes --> RuntimeToolCall["RuntimeToolCall (Generic)"]

    GenerationTransportArgs --> TransportLayer["Transport Layer (e.g., generationTransportAdapters)"]
    RuntimeToolCall --> TransportLayer

    TransportLayer --> NomiDomainServices
```
**Sources:** [electron/agentLane/laneVerbTransport.ts:1-9](), [electron/agentLane/laneVerbTransport.ts:60-72](), [electron/agentLane/laneVerbTransport.ts:93-129]()

## Agent-Runtime Test Scenarios

The `tests/agent-runtime` directory contains a suite of tests designed to validate the functionality and integrity of the Agent Lane runtime. These tests cover various aspects, from tool output and contract adherence to session durability and context budget management.

### `laneL1Scenarios.mts`

This module defines a set of "L1 Scenarios" (`L1Scenario`) that represent fundamental agent interactions across different capability families (document, canvas, timeline, generation, task, interaction) [tests/agent-runtime/laneL1Scenarios.mts:11-12](). Each scenario consists of a series of turns, prompts, expected frames, and tool calls, along with their anticipated results and final document states.

Key structures:
*   `L1Call`: Represents a single tool call, including its ID, name, arguments, and expected result text [tests/agent-runtime/laneL1Scenarios.mts:5-7]().
*   `L1Frame`: A collection of `RecordedPart` objects (text, thinking, tool calls) and `L1Call` objects, representing a segment of the agent's response [tests/agent-runtime/laneL1Scenarios.mts:8-8]().
*   `L1Turn`: A user prompt followed by one or more `L1Frame` objects, representing a complete turn in the conversation [tests/agent-runtime/laneL1Scenarios.mts:9-9]().

These scenarios are used to drive integration tests, ensuring that the agent correctly interprets commands, executes tools, and produces the expected output.

### `agent-domain-owners.walk.mjs`

This Playwright-based UX walk verifies that agent functionalities correctly interact with their respective domain owners. It focuses on three key areas [tests/ux/agent-domain-owners.walk.mjs:3-7]():
1.  **Attachments**: Verifies that messages with attachments are sent correctly, the agent can read the file content, and attachments persist across project reloads.
2.  **Default Models**: Checks that default image/video models are correctly applied when not explicitly specified by the user, and that model changes are reflected in the UI.
3.  **Storyboard Plans**: Ensures that the agent can create storyboard plans without automatically opening them, and that manual opening works as expected.

This test uses a "rule-abiding model" fixture to isolate the testing of Nomi's host and UI from the LLM's conversational capabilities [tests/ux/agent-domain-owners.walk.mjs:8-9]().

**Sources:** [tests/agent-runtime/laneL1Scenarios.mts:11-12](), [tests/agent-runtime/laneL1Scenarios.mts:5-9](), [tests/ux/agent-domain-owners.walk.mjs:3-9]()

---

# Page: Agent Panel V4 UI

# Agent Panel V4 UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/engineering/concept-owners/host.quit-teardown.json
- docs/engineering/direction-check-2026-10-07-quit-teardown.md
- docs/evidence/2026-10-07-quit-teardown/README.md
- docs/evidence/2026-10-07-quit-teardown/agent-lane-open-failure-en.png
- docs/evidence/2026-10-07-quit-teardown/agent-lane-open-failure-zh.png
- docs/fixes/2026-09-03-agent-ui-p0-exception-states.root-cause.json
- docs/fixes/2026-10-07-quit-teardown-not-before-quit.root-cause.json
- docs/lessons/dead-i18n-keys-two-causes.md
- docs/lessons/dead-selector-lies-both-ways.md
- docs/plan/2026-09-03-agent-ui-p0-exception-states-impl.md
- docs/plan/2026-10-05-agent-error-honesty-and-language.md
- docs/plan/2026-10-07-quit-teardown.md
- docs/research/2026-09-07-agent-lane-stage3-probes.md
- electron/agentLane/laneHistory.mts
- electron/agentLane/laneIpc.test.ts
- electron/agentLane/laneIpc.ts
- electron/agentLane/laneWorkspace.mts
- electron/capabilityCore/mcpLauncherLocale.test.ts
- electron/shared/agentLane/laneDesktopContracts.ts
- electron/shared/agentLane/laneErrorCodes.ts
- electron/shared/agentLane/laneProjection.test.ts
- electron/shared/agentLane/laneProjection.ts
- src/devlab/designLab/v4/agentPanelV4LabKit.tsx
- src/devlab/designLab/v4/laneDrivenFixtures.test.ts
- src/devlab/designLab/v4/laneDrivenFixtures.ts
- src/devlab/designLab/v4/states/01-vocabulary.tsx
- src/devlab/designLab/v4/states/03-flow.tsx
- src/devlab/designLab/v4/states/07-spend-params.tsx
- src/i18n/index.ts
- src/i18n/localeNormalize.equivalence.test.ts
- src/i18n/locales/agentLaneError.ts
- src/i18n/locales/agentPanelV4.ts
- src/i18n/locales/agentResident.ts
- src/workbench/ai/ProjectAgentResidentShell.tsx
- src/workbench/ai/lane/laneClient.test.ts
- src/workbench/ai/lane/laneClient.ts
- src/workbench/ai/lane/laneCommandFailure.test.ts
- src/workbench/ai/lane/laneCommandFailure.ts
- src/workbench/ai/lane/lanePanelMechanics.test.ts
- src/workbench/ai/lane/laneViewModel.fixture.test.ts
- src/workbench/ai/lane/laneViewModel.test.ts
- src/workbench/ai/lane/laneViewModel.ts
- src/workbench/ai/resident/residentReferenceDisplay.ts
- src/workbench/ai/resident/residentReferences.ts
- src/workbench/ai/resident/residentToolDisplay.test.ts
- src/workbench/ai/resident/residentToolDisplay.ts
- src/workbench/ai/v4/AgentPanelV4AskCard.tsx
- src/workbench/ai/v4/AgentPanelV4Cards.tsx
- src/workbench/ai/v4/AgentPanelV4Composer.tsx
- src/workbench/ai/v4/AgentPanelV4Context.tsx
- src/workbench/ai/v4/AgentPanelV4Message.tsx
- src/workbench/ai/v4/AgentPanelV4Panel.tsx
- src/workbench/ai/v4/AgentPanelV4Receipt.tsx
- src/workbench/ai/v4/AgentPanelV4SlotShell.tsx
- src/workbench/ai/v4/agentPanelSpendCard.test.ts
- src/workbench/ai/v4/agentPanelSpendCard.ts
- src/workbench/ai/v4/agentPanelV4Blocks.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.ts
- src/workbench/ai/v4/agentPanelV4Form.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.ts
- src/workbench/ai/v4/agentPanelV4Labels.ts
- src/workbench/ai/v4/agentPanelV4Logic.test.ts
- src/workbench/ai/v4/agentPanelV4Logic.ts
- src/workbench/ai/v4/agentPanelV4MarkdownKernel.test.ts
- src/workbench/ai/v4/agentPanelV4Performance.test.ts
- src/workbench/ai/v4/agentPanelV4Types.ts
- src/workbench/ai/v4/useAgentPanelV4Actions.test.ts
- src/workbench/ai/v4/useAgentPanelV4Actions.ts
- src/workbench/ai/v4/useAgentPanelV4Data.ts
- src/workbench/project/projectAgentLaneOpen.test.ts
- src/workbench/project/projectOperationFailureText.ts
- tests/agent-runtime/stage3-probe-crash-child.mts
- tests/agent-runtime/stage3-probe-p1-approval-wait.test.mts
- tests/agent-runtime/stage3-probe-p3-watchdog.test.mts
- tests/agent-runtime/stage3-probe-p5-real.electron.mts
- tests/agent-runtime/stage3ProbeHarness.mts
- tests/ux/design-lab-ask-card-in-panel.walk.mjs
- tests/ux/design-lab-question-card-generality.walk.mjs
- tests/ux/full-walk/escapeLedger/FB-20261007-quit-teardown-orphaned-lane.json
- tests/ux/quit-teardown-real.e2e.mjs

</details>



This page details the implementation of the Agent Panel V4 UI, focusing on its core components, data flow, and interaction logic. The Agent Panel V4 is the primary interface for interacting with the Nomi AI agent, providing a conversational experience with rich visual feedback and human-in-the-loop intervention capabilities.

## ProjectAgentResidentShell

The `ProjectAgentResidentShell` component [src/workbench/ai/ProjectAgentResidentShell.tsx:94-94]() acts as the container for the persistent Agent panel. Its primary responsibilities are:
*   **Wiring Data and Actions**: Connecting the UI components to the agent's data (`useAgentPanelV4Data` [src/workbench/ai/ProjectAgentResidentShell.tsx:36]()) and actions (`useAgentPanelV4Actions` [src/workbench/ai/ProjectAgentResidentShell.tsx:37]()).
*   **Panel Sizing**: Measuring its own dimensions to inform the layout of its children, particularly the composer. This is crucial for dynamic UI adjustments, such as the composer's height. The `usePanelSize` hook [src/workbench/ai/ProjectAgentResidentShell.tsx:78-92]() uses a `ResizeObserver` with a callback ref to accurately track the panel's dimensions, preventing issues where the panel might render with incorrect sizes after collapsing and expanding [src/workbench/ai/ProjectAgentResidentShell.tsx:60-71]().
*   **Persistent UI Elements**: Maintaining the state and position of cross-panel elements like the storyboard launcher, timeline plan preview, and the collapsed state.

The shell itself does not define the visual appearance of the 9 core UI "blocks" (e.g., user bubble, assistant message, task card); these are implemented in `src/workbench/ai/v4/` and are rigorously tested against design baselines [src/workbench/ai/ProjectAgentResidentShell.tsx:6-7]().

Sources: [src/workbench/ai/ProjectAgentResidentShell.tsx:1-121]()

## AgentPanelV4 Panel, Cards, and Composer

The Agent Panel V4 UI is composed of several distinct "blocks" or components, each with specific responsibilities and states. The design philosophy emphasizes a modular approach, where each block handles its own rendering based on a well-defined data model.

### Core Blocks
The Agent Panel V4 UI is built from 8 fundamental "blocks" [src/workbench/ai/v4/agentPanelV4Types.ts:2-3]():
1.  **User Bubble (`V4UserBubble`)**: Displays user input, potentially with attached chips [src/workbench/ai/v4/AgentPanelV4Message.tsx:1-1]().
2.  **Assistant Message (`V4AssistantMessage`)**: Displays agent responses, including streaming text, completed messages with actions (copy, retry, continue), and interrupted states [src/workbench/ai/v4/AgentPanelV4Message.tsx:1-1]().
3.  **Tool Receipt (`V4ToolReceipt`)**: Represents a single tool call, showing its status (e.g., `input-streaming`, `output-available`, `output-error`), a human-readable label, and optional summary or output details [src/workbench/ai/v4/AgentPanelV4Receipt.tsx:1-1]().
4.  **Task Card (`V4TaskCard`)**: Displays the status and details of a generation task, including its title, action family, progress, candidates (e.g., image thumbnails), and cost [src/workbench/ai/v4/AgentPanelV4Cards.tsx:1-1]().
5.  **Intervention Slot (`V4Intervention`)**: A dynamic area above the composer that presents human-in-the-loop prompts, such as approvals, spend confirmations, questions, or plan reviews [src/workbench/ai/v4/AgentPanelV4Cards.tsx:1-1]().
6.  **Queue Row (`V4Queue`)**: Shows messages that are queued for processing while the agent is busy [src/workbench/ai/v4/AgentPanelV4Cards.tsx:1-1]().
7.  **Collapsed Dock**: The minimized state of the panel, typically showing a Nomi logo and status [src/i18n/locales/agentPanelV4.ts:26-30]().
8.  **Composer (`AgentPanelV4Composer`)**: The input area for user messages, including model selection, skill chips, permission settings, and send/stop actions [src/workbench/ai/v4/AgentPanelV4Composer.tsx:1-1]().

### AgentPanelV4Panel
The `AgentPanelV4Panel` component [src/workbench/ai/v4/AgentPanelV4Panel.tsx:1-1]() serves as the main shell for the entire panel. It orchestrates the rendering of the conversation flow, intervention slot, queue, and composer. It receives a `flow` array of `V4FlowItem` [src/workbench/ai/v4/AgentPanelV4Panel.tsx:86]() which dictates the sequence and type of messages and events displayed.

The panel's header includes the Nomi brand, a context ring, and controls for history and collapsing the panel [src/workbench/ai/v4/AgentPanelV4Panel.tsx:8-10]().

Sources: [src/workbench/ai/v4/AgentPanelV4Panel.tsx:1-176](), [src/workbench/ai/v4/agentPanelV4Types.ts:1-41]()

## Flow Item Model and Collapse Logic

The conversation flow within the Agent Panel V4 is represented by a `readonly V4FlowItem[]` array [src/workbench/ai/v4/AgentPanelV4Panel.tsx:86](). Each `V4FlowItem` is a union type that can represent a user message, an assistant message, a tool receipt, a task card, a thinking indicator, a tool group, or a process summary [src/workbench/ai/v4/agentPanelV4Types.ts:210-220](). This structured data model allows the `V4FlowRow` component [src/workbench/ai/v4/AgentPanelV4Panel.tsx:146-146]() to render the appropriate UI block based on the `kind` property of each item.

### Collapse Logic
The `collapseV4Flow` function [src/workbench/ai/v4/agentPanelV4Collapse.ts:1-1]() is responsible for simplifying the `V4FlowItem[]` array for display, particularly when there are many consecutive tool calls or retries. It groups related tool receipts into `tool-group` items and summarizes retry attempts into `process` items [src/workbench/ai/v4/agentPanelV4Collapse.ts:1-1](). This prevents the UI from becoming overly verbose with repetitive entries, especially during complex agent operations.

Sources: [src/workbench/ai/v4/agentPanelV4Types.ts:210-220](), [src/workbench/ai/v4/AgentPanelV4Panel.tsx:146-176](), [src/workbench/ai/v4/agentPanelV4Collapse.ts:1-1]()

## Intervention and Spend Cards

Intervention cards are a critical human-in-the-loop mechanism, appearing in the dedicated "intervention slot" above the composer. They are represented by the `V4Intervention` component [src/workbench/ai/v4/AgentPanelV4Cards.tsx:1-1]() and are driven by `InterventionData` [src/workbench/ai/v4/agentPanelV4Types.ts:165-209]().

### Intervention Kinds
The `V4InterventionKind` enum defines the types of interventions [src/workbench/ai/v4/agentPanelV4Types.ts:43-61]():
*   `approval-irreversible`: For operations that cannot be undone.
*   `approval-reversible`: For operations that can be undone.
*   `reject-reason`: Prompts the user for a reason for rejection.
*   `spend`: A specific type of intervention for confirming monetary costs.
*   `question`: Presents a question to the user, potentially with options.
*   `plan`: Allows the user to review and modify a proposed plan (e.g., storyboard plan).
*   `credential`: Requests user credentials.
*   `deviation`: Highlights discrepancies between the agent's intent and the actual outcome.
*   `missing-card`: A fallback intervention displayed when a card is expected but fails to render, providing diagnostic information [src/workbench/ai/v4/agentPanelV4Types.ts:53-61]().

### Spend Cards
The `spend` intervention kind [src/workbench/ai/v4/agentPanelV4Types.ts:47]() is specifically designed for confirming costs. It displays a summary of the proposed spend, including itemized costs and a total [src/workbench/ai/v4/agentPanelV4Types.ts:207-209](). The `useAgentPanelSpendConfirm` hook [src/workbench/ai/ProjectAgentResidentShell.tsx:39]() manages the state and actions related to spend confirmation.

Sources: [src/workbench/ai/v4/agentPanelV4Types.ts:43-61](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:1-1](), [src/workbench/ai/ProjectAgentResidentShell.tsx:39]()

## Context Ring

The `V4ContextRing` component [src/workbench/ai/v4/AgentPanelV4Context.tsx:1-1]() visually represents the agent's context usage. It displays metrics such as total input/output tokens, reasoning tokens, cache hits, and estimated cost [src/workbench/ai/v4/agentPanelV4Types.ts:300-305]().

The data for the context ring is derived from the `LaneUsage` object within the `LaneWorkspaceProjection` [src/workbench/ai/v4/useAgentPanelV4Data.ts:81](). The `metricText` helper function [src/workbench/ai/lane/laneViewModel.ts:143-147]() handles the display of these metrics, showing formatted values for `known` metrics, a placeholder (`—`) for `unknown` metrics, and `undefined` for `not-applicable` metrics (which results in the UI element not being rendered). This ensures that the UI accurately reflects the availability of context information.

Sources: [src/workbench/ai/v4/AgentPanelV4Context.tsx:1-1](), [src/workbench/ai/v4/agentPanelV4Types.ts:300-305](), [src/workbench/ai/v4/useAgentPanelV4Data.ts:81](), [src/workbench/ai/lane/laneViewModel.ts:143-147]()

## Lane View Model

The `laneViewModel` function [src/workbench/ai/lane/laneViewModel.ts:1-1]() is a pure function responsible for transforming the raw `LaneProjection` (the agent's internal state) into a `LaneViewModel` suitable for rendering in the V4 UI. This projection adheres to strict principles:
*   **No Sorting**: The output `items` array maintains the order provided by the `LaneProjection`, which is the order of events as recorded by the agent runtime [src/workbench/ai/lane/laneViewModel.ts:6-10]().
*   **No Second Truth**: It avoids joining with external data sources for "running" states; these are derived directly from `LanePart.running` [src/workbench/ai/lane/laneViewModel.ts:14-15]().
*   **No Content Caching**: It does not cache tool output text in local storage, ensuring that the displayed content is always fresh and consistent with the agent's state [src/workbench/ai/lane/laneViewModel.ts:16-18]().

The `LaneViewModel` contains:
*   `items`: A `readonly V4FlowItem[]` array representing the chronological conversation flow [src/workbench/ai/lane/laneViewModel.ts:150]().
*   `usage`: `ContextUsage` data for the context ring [src/workbench/ai/lane/laneViewModel.ts:151]().
*   `running`: A boolean indicating if the agent is currently active [src/workbench/ai/lane/laneViewModel.ts:152]().
*   `queues`: `LaneQueuedMessage[]` for messages awaiting processing [src/workbench/ai/lane/laneViewModel.ts:155-161]().
*   `retry`: Optional string indicating retry status [src/workbench/ai/lane/laneViewModel.ts:167]().
*   `pending`: Optional `LanePendingApproval` for the current intervention [src/workbench/ai/lane/laneViewModel.ts:172]().

The `laneViewModel` relies on `LaneViewModelLabels` [src/workbench/ai/lane/laneViewModel.ts:54-134]() to provide all visible text, ensuring internationalization (i18n) compliance and consistency across UI elements.

#### Diagram: Lane ViewModel Transformation
```mermaid
graph TD
    A[LaneProjection] -->|laneViewModel| B[LaneViewModel]
    B --> C[items: V4FlowItem[]]
    B --> D[usage: ContextUsage]
    B --> E[running: boolean]
    B --> F[queues: LaneQueuedMessage[]]
    B --> G[retry?: string]
    B --> H[pending?: LanePendingApproval]

    subgraph "V4FlowItem Kinds"
        C --> C1[user: V4UserBubble]
        C --> C2[assistant: V4AssistantMessage]
        C --> C3[tool: V4ToolReceipt]
        C --> C4[task: V4TaskCard]
        C --> C5[thinking: V4Thinking]
        C --> C6[tool-group: V4ToolGroup]
        C --> C7[process: V4Process]
    end

    A -- "LaneViewModelLabels (i18n)" --> B
```
Sources: [src/workbench/ai/lane/laneViewModel.ts:1-191](), [src/workbench/ai/v4/agentPanelV4Types.ts:210-220]()

## V4 Data and Action Hooks

The Agent Panel V4 UI leverages React hooks to manage its data and actions, ensuring a clear separation of concerns and efficient state management.

### `useAgentPanelV4Data`
The `useAgentPanelV4Data` hook [src/workbench/ai/v4/useAgentPanelV4Data.ts:128-128]() is responsible for providing all the necessary data to render the Agent Panel V4. It aggregates information from various sources:
*   **Lane Client**: Subscribes to `laneClient.subscribe` for the `LaneWorkspaceProjection` (agent's conversation state) and `laneClient.subscribeConnection` for connection status [src/workbench/ai/v4/useAgentPanelV4Data.ts:133-134]().
*   **Workbench Store**: Accesses UI-specific states like `projectAgentDockCollapsed`, `projectAgentDraft`, and `projectAgentAttachments` [src/workbench/ai/ProjectAgentResidentShell.tsx:99-104]().
*   **Model Catalog**: Lists available models and vendors (`listWorkbenchModelCatalogModels`, `listWorkbenchModelCatalogVendors`) [src/workbench/ai/v4/useAgentPanelV4Data.ts:17-18]().
*   **Skill Library**: Lists available skills (`listWorkbenchSkills`) [src/workbench/ai/v4/useAgentPanelV4Data.ts:19]().
*   **Timeline**: Provides timeline-related chips (`useTimelineSelectionChips`) and plan rows (`useTimelinePlanRows`) [src/workbench/ai/v4/useAgentPanelV4Data.ts:23-24]().
*   **Committed Proposal**: Tracks undoable tool calls via `subscribeCommittedProposal` [src/workbench/ai/v4/useAgentPanelV4Data.ts:135]().

This hook processes the raw data into the `V4FlowItem[]` format using `laneViewModel` [src/workbench/ai/v4/useAgentPanelV4Data.ts:12](), applies collapse logic with `collapseV4Flow` [src/workbench/ai/v4/useAgentPanelV4Data.ts:35](), and projects intervention data using `projectV4Intervention` [src/workbench/ai/v4/useAgentPanelV4Data.ts:15]().

### `useAgentPanelV4Actions`
The `useAgentPanelV4Actions` hook [src/workbench/ai/v4/useAgentPanelV4Actions.ts:1-1]() provides the functions that allow the UI to interact with the agent and modify its state. These actions include:
*   **Sending Messages**: `sendMessage` to send user input to the agent [src/workbench/ai/v4/useAgentPanelV4Actions.ts:100]().
*   **Stopping Agent**: `stopAgent` to interrupt ongoing agent activity [src/workbench/ai/v4/useAgentPanelV4Actions.ts:101]().
*   **Intervention Responses**: `confirmIntervention`, `rejectIntervention`, `escalateIntervention`, `answerQuestion`, `togglePlanRow`, `collapsePlan` to handle user input on intervention cards [src/workbench/ai/v4/useAgentPanelV4Actions.ts:102-107]().
*   **Queue Management**: `cancelQueuedMessage`, `jumpQueuedMessage` to manage messages in the queue [src/workbench/ai/v4/useAgentPanelV4Actions.ts:108-109]().
*   **Tool Actions**: `retryToolCall`, `continueAssistantMessage`, `undoToolCall`, `adoptTaskCandidate`, `undoTask` to interact with specific items in the conversation flow [src/workbench/ai/v4/useAgentPanelV4Actions.ts:110-114]().
*   **Model and Skill Selection**: `selectModel`, `selectSkill` to update the composer's context [src/workbench/ai/v4/useAgentPanelV4Actions.ts:115-116]().
*   **File Attachments**: `addFileAttachment` to attach files to messages [src/workbench/ai/v4/useAgentPanelV4Actions.ts:117]().

#### Diagram: V4 Data Flow
```mermaid
graph TD
    A[UI Components] -->|Render| B[ProjectAgentResidentShell]
    B -->|useAgentPanelV4Data| C[Data Layer]
    B -->|useAgentPanelV4Actions| D[Action Layer]

    subgraph "Data Layer (useAgentPanelV4Data)"
        C --> C1[laneClient.subscribe (LaneWorkspaceProjection)]
        C --> C2[workbenchStore (UI State)]
        C --> C3[Model Catalog (Models, Vendors)]
        C --> C4[Skill Library (Skills)]
        C --> C5[Timeline (Chips, Plan Rows)]
        C --> C6[Committed Proposal (Undo)]
        C1 & C2 & C3 & C4 & C5 & C6 -->|laneViewModel| C7[V4FlowItem[]]
        C7 -->|collapseV4Flow| C8[Collapsed V4FlowItem[]]
        C8 --> B
    end

    subgraph "Action Layer (useAgentPanelV4Actions)"
        D --> D1[laneClient.sendMessage]
        D --> D2[laneClient.stopAgent]
        D --> D3[laneClient.confirm/reject/escalate]
        D --> D4[workbenchStore.setProjectAgentDraft]
        D --> D5[modelCatalogApi.selectModel]
        D --> D6[skillApi.selectSkill]
        D1 & D2 & D3 & D4 & D5 & D6 --> B
    end
```
Sources: [src/workbench/ai/v4/useAgentPanelV4Data.ts:1-139](), [src/workbench/ai/v4/useAgentPanelV4Actions.ts:1-117](), [src/workbench/ai/ProjectAgentResidentShell.tsx:99-104]()

---

# Page: Agent Capabilities & Canvas Tools

# Agent Capabilities & Canvas Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/2026-09-06-storyboard-v6-contact-sheet.png
- docs/fixes/2026-09-09-storyboard-anchor-policy.root-cause.json
- docs/fixes/2026-10-05-agent-aspect-ratio-semantic.root-cause.json
- docs/fixes/2026-10-07-canvas-write-boundary.root-cause.json
- docs/plan/2026-06-12-s6-proposal-transaction-slices.md
- docs/plan/2026-06-14-reference-sheets-and-connected-categories.md
- docs/plan/2026-06-28-storyboard-closed-loop-verify.md
- docs/plan/2026-09-09-storyboard-anchor-policy.md
- docs/plan/2026-10-05-agent-aspect-ratio-semantic.md
- docs/plan/2026-10-06-storyboard-batch-select.md
- docs/plan/storyboard-anchor-policy-evidence/README.md
- docs/plan/storyboard-anchor-policy-evidence/green-ownership-lifecycle.log
- docs/plan/storyboard-anchor-policy-evidence/red-ownership-lifecycle.log
- electron/capabilityCore/agentAspectRatioCard.e2e.test.ts
- electron/capabilityCore/modelAdmissionSchema.ts
- electron/capabilityCore/semanticAspectRatio.test.ts
- electron/capabilityCore/semanticAspectRatio.ts
- electron/shared/agentCapabilities/askUser.ts
- electron/shared/agentCapabilities/assetRead.ts
- electron/shared/agentCapabilities/canvasDelete.ts
- electron/shared/agentCapabilities/canvasModelShapes.ts
- electron/shared/agentCapabilities/canvasRead.test.ts
- electron/shared/agentCapabilities/canvasRead.ts
- electron/shared/agentCapabilities/canvasReadCompact.ts
- electron/shared/agentCapabilities/canvasReadDirector.test.ts
- electron/shared/agentCapabilities/canvasWrite.test.ts
- electron/shared/agentCapabilities/canvasWrite.ts
- electron/shared/agentCapabilities/capabilityContract.ts
- electron/shared/agentCapabilities/documentRead.ts
- electron/shared/agentCapabilities/documentWrite.ts
- electron/shared/agentCapabilities/exportCapabilities.ts
- electron/shared/agentCapabilities/generation.ts
- electron/shared/agentCapabilities/malformedJsonArgument.test.ts
- electron/shared/agentCapabilities/modelArgumentTolerance.ts
- electron/shared/agentCapabilities/modelFacingTools.ts
- electron/shared/agentCapabilities/paidBoundary.test.ts
- electron/shared/agentCapabilities/paidBoundary.ts
- electron/shared/agentCapabilities/productionRun.ts
- electron/shared/agentCapabilities/productionRunDescriptors.ts
- electron/shared/agentCapabilities/registry.test.ts
- electron/shared/agentCapabilities/registry.ts
- electron/shared/agentCapabilities/skillRead.ts
- electron/shared/agentCapabilities/skillWrite.ts
- electron/shared/agentCapabilities/timelineRead.ts
- electron/shared/agentCapabilities/timelineWrite.ts
- electron/shared/agentCapabilities/verbs/askVerbs.ts
- electron/shared/agentCapabilities/verbs/writeVerbs.ts
- electron/shared/projectAgentProposalReceipt.test.ts
- electron/shared/projectAgentProposalReceipt.ts
- evals/verify-shot-smoke.mjs
- scripts/check-main-guard.mjs
- scripts/check-main-guard.node-test.mjs
- scripts/check-storyboard-owner.mjs
- scripts/model-face-baseline.director3dbox.json
- scripts/model-face-baseline.json
- src/design/actions.tsx
- src/devlab/designLab/storyboard/states/01-rows.tsx
- src/devlab/designLab/storyboard/states/03-zone.tsx
- src/devlab/designLab/storyboard/storyboardFixtures.ts
- src/devlab/designLab/storyboard/storyboardLabKit.tsx
- src/i18n/locales/storyboardEditor.ts
- src/workbench/creation/storyboard/StoryboardPlanEditor.tsx
- src/workbench/creation/storyboard/StoryboardSelectionToolbar.structure.test.ts
- src/workbench/creation/storyboard/StoryboardSelectionToolbar.tsx
- src/workbench/creation/storyboard/StoryboardShotTable.tsx
- src/workbench/creation/storyboard/anchorZone/StoryboardAnchorRow.tsx
- src/workbench/creation/storyboard/exec/storyboardExec.test.ts
- src/workbench/creation/storyboard/exec/storyboardRowStatus.ts
- src/workbench/creation/storyboard/shotRow/ShotComposerBar.tsx
- src/workbench/creation/storyboard/shotRow/ShotReferenceStrip.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardFrameActions.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardRowShell.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx
- src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx
- src/workbench/creation/storyboard/shotRow/shotFrameGeometry.ts
- src/workbench/creation/storyboard/shotRow/storyboardRowDensity.ts
- src/workbench/creation/storyboard/storyboardDInteractions.test.ts
- src/workbench/creation/storyboard/storyboardDInteractions.ts
- src/workbench/creation/storyboard/storyboardSelectionMigration.test.ts
- src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts
- src/workbench/generationCanvas/agent/applyCanvasToolCall.ts
- src/workbench/generationCanvas/agent/availableModels.test.ts
- src/workbench/generationCanvas/agent/availableModels.ts
- src/workbench/generationCanvas/agent/beforeImageCompensation.ts
- src/workbench/generationCanvas/agent/candidateNodeMeta.ts
- src/workbench/generationCanvas/agent/generationCanvasTools.ts
- src/workbench/generationCanvas/agent/materializationStamp.test.ts
- src/workbench/generationCanvas/agent/materializationStamp.ts
- src/workbench/generationCanvas/agent/proposalTxn.property.test.ts
- src/workbench/generationCanvas/agent/proposalTxn.test.ts
- src/workbench/generationCanvas/agent/proposalTxn.ts
- src/workbench/generationCanvas/agent/proposalUndo.ts
- src/workbench/generationCanvas/agent/proposalUndoReceiptLifecycle.test.ts
- src/workbench/generationCanvas/agent/reconcile.test.ts
- src/workbench/generationCanvas/agent/reconcile.ts
- src/workbench/generationCanvas/agent/storyboardAnchorPolicy.test.ts
- src/workbench/generationCanvas/agent/storyboardAnchorPolicy.ts
- src/workbench/generationCanvas/agent/storyboardLoopBudget.test.ts
- src/workbench/generationCanvas/agent/storyboardLoopBudget.ts
- src/workbench/generationCanvas/agent/storyboardPlan.test.ts
- src/workbench/generationCanvas/agent/storyboardPlan.ts
- src/workbench/generationCanvas/agent/storyboardPlanEdits.test.ts
- src/workbench/generationCanvas/agent/storyboardPlanEdits.ts
- src/workbench/generationCanvas/components/CommittedProposalCard.tsx
- src/workbench/generationCanvas/components/MemoryFold.tsx
- src/workbench/generationCanvas/components/ReconcileDeviationCard.tsx
- src/workbench/generationCanvas/components/toolCallSummary.test.ts
- src/workbench/generationCanvas/components/toolCallSummary.ts
- src/workbench/generationCanvas/store/wholeWriteKeepsFacts.test.ts
- tests/ux/agent-askback-real-model.cases.json

</details>



This page details the mechanisms by which AI agents interact with the Nomi canvas, focusing on the `electron/shared/agentCapabilities` registry, the `applyCanvasToolCall` function, and the transaction/reconciliation systems for agent-initiated changes. It covers the various "verbs" (read, write, ask) agents can use, specifically how they manipulate canvas elements (read, write, delete nodes and edges), interact with the timeline, and manage exports. The page also explains the `proposalTxn` and `proposalUndo` mechanisms, how deviations are reconciled, and the gate/locking system that ensures data integrity and user control.

## Agent Capabilities Registry

The `electron/shared/agentCapabilities` directory defines the contract between the AI agent and the Nomi application. This registry specifies the tools (verbs) available to agents, their input schemas, and their expected effects. These capabilities are categorized into read, write, and ask verbs.

### Read Verbs

Read verbs allow agents to inspect the current state of various parts of the Nomi application without making any modifications. These are crucial for agents to gather context and plan their actions.

*   **`look_at_canvas`**: Reads all nodes, edges, groups, and selections on the generation canvas. This provides comprehensive information about the visual workspace.
    *   Input: No arguments [scripts/model-face-baseline.json:12-14]().
    *   Effect: `read` [scripts/model-face-baseline.json:9]().
    *   Guidelines: "Read before you write: every id you pass to a write verb comes from a read in this conversation, never from memory or guesswork." [scripts/model-face-baseline.json:27-28]()
*   **`read_script`**: Reads the content of the creation document, either the full document or a user-selected portion.
    *   Input: `scope` (full or selection) [scripts/model-face-baseline.json:78-85]().
    *   Effect: `read` [scripts/model-face-baseline.json:42]().
*   **`read_timeline`**: Reads the project timeline, including FPS, duration, playhead position, tracks, clips, text overlays, and transitions.
    *   Input: `startFrame`, `endFrame` (optional range) [scripts/model-face-baseline.json:128-139]().
    *   Effect: `read` [scripts/model-face-baseline.json:95]().
*   **`look_at_media`**: Reads information about assets in the project's media library.
    *   Effect: `read` [scripts/model-face-baseline.json:145]().

Sources:
* `scripts/model-face-baseline.json`
* `electron/shared/agentCapabilities/verbs/readVerbs.ts`

### Write Verbs

Write verbs enable agents to modify the application state, primarily the canvas, timeline, and project script. These operations are subject to strict validation and often involve user confirmation.

#### Canvas Write Operations

The canvas write operations are central to how agents manipulate the visual workspace. They include creating, updating, connecting, and deleting canvas nodes and edges.

*   **`create_canvas_nodes`**: Creates new nodes and optionally connects them with edges.
    *   Input: `nodes` (array of `plannedNodeSchema`), `edges` (array of `plannedEdgeSchema`), `summary`, `anchorCount`, `groupCategoryId` [electron/shared/agentCapabilities/canvasWrite.ts:141-150]().
    *   `plannedNodeSchema` defines the structure of a node to be created, including `clientId`, `kind`, `title`, `prompt`, `modelKey`, `vendor`, `modeId`, `params`, and `metadata` [electron/shared/agentCapabilities/canvasWrite.ts:34-87]().
    *   `plannedEdgeSchema` defines edges with `sourceClientId`, `targetClientId`, and `mode` [electron/shared/agentCapabilities/canvasWrite.ts:113-124]().
    *   **`clientId` Translation**: Agents use temporary `clientId` values (e.g., "n1") for nodes within a single tool call. The `applyCanvasToolCall` function translates these `clientId`s into real, globally unique node IDs before committing to the canvas store [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:58-59](). This prevents "dangling edges" where an agent might refer to a non-existent node [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:26-28](). The `resolveCanvasToolNodeId` function performs this translation [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:92-95]().
    *   **`groupCategoryId`**: Allows agents to specify a category for a batch of nodes. If `groupCategoryId` is 'shots', all nodes (characters, scenes, videos) will be placed in the 'shots' category [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:134-148](). If omitted, nodes are categorized by their `kind` (e.g., 'character' nodes go to 'cast') [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:127-132]().
    *   **Layout**: Node layout for batch creation is handled by the renderer, not by LLM-provided pixel coordinates. `layoutPlannedNodes` and `layoutStoryboardNodes` are responsible for arranging nodes [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:23-24]().
*   **`update_canvas_nodes`**: Modifies existing nodes on the canvas.
    *   Input: `nodes` (array of partial `plannedNodeSchema` with `id`), `summary` [electron/shared/agentCapabilities/canvasWrite.ts:200-204]().
*   **`connect_canvas_edges`**: Creates new edges between existing nodes.
    *   Input: `edges` (array of `plannedEdgeSchema`), `summary` [electron/shared/agentCapabilities/canvasWrite.ts:229-233]().
*   **`delete_canvas_nodes`**: Removes nodes and their associated edges from the canvas.
    *   Input: `nodeIds` (array of node IDs), `summary` [electron/shared/agentCapabilities/canvasWrite.ts:258-262]().
*   **`draft_shots`**: Creates or revises storyboard shots. This is the *only* verb that can create generating nodes (nodes that produce media) [electron/shared/agentCapabilities/verbs/writeVerbs.ts:67-87]().
    *   Input: `shotId`, `storyboard`, `title`, `prompt`, `taskKind`, `role`, `durationSec`, `aspectRatio`, `modelId`, `modeId`, `candidate`, `parameters`, `references` [electron/shared/agentCapabilities/verbs/writeVerbs.ts:36-64]().
    *   **`storyboardPlanToCreateNodesArgs`**: This function converts a `StoryboardPlan` into the arguments for `create_canvas_nodes`, handling the translation of storyboard anchors and shots into canvas nodes and edges [src/workbench/generationCanvas/agent/storyboardPlan.ts:119-139](). It ensures that visual anchors become character/scene/image nodes, and shots become video nodes [src/workbench/generationCanvas/agent/storyboardPlan.test.ts:22-28]().
    *   **Model and Vendor Identity**: The `storyboardPlanToCreateNodesArgs` function ensures that the `modelKey` and `modelVendor` are correctly propagated from the `PlanShot` to the `PlanCreatedNode`, maintaining the unique identity of the model [src/workbench/generationCanvas/agent/storyboardPlan.test.ts:83-93]().

#### Other Write Operations

*   **`write_script`**: Modifies the creation document.
    *   Input: `content`, `where` (location in the script) [electron/shared/agentCapabilities/verbs/writeVerbs.ts:90-93]().
*   **`edit_timeline`**: Modifies the project timeline.
    *   Input: `revision`, `actions` (array of timeline edits) [electron/shared/agentCapabilities/timelineWrite.ts:10-14]().
*   **`export_video`**: Initiates a video export.
    *   Input: `format`, `resolution`, `fps`, `quality`, `range` [electron/shared/agentCapabilities/exportCapabilities.ts:10-14]().
*   **`undo`**: Reverts the last user-initiated action.
    *   Input: No arguments [electron/shared/agentCapabilities/verbs/writeVerbs.ts:30]().
*   **`cancel_job`**: Cancels an ongoing generation job.
    *   Input: `jobId` [electron/shared/agentCapabilities/verbs/writeVerbs.ts:29]().
*   **`save_skill`**: Saves a skill to the project.
    *   Input: `skillId`, `manifest` [electron/shared/agentCapabilities/verbs/writeVerbs.ts:29]().
*   **`start_model_setup`**: Initiates the model setup wizard.
    *   Input: `modelId` [electron/shared/agentCapabilities/verbs/writeVerbs.ts:29]().

Sources:
* `electron/shared/agentCapabilities/canvasWrite.ts`
* `electron/shared/agentCapabilities/verbs/writeVerbs.ts`
* `electron/shared/agentCapabilities/timelineWrite.ts`
* `electron/shared/agentCapabilities/exportCapabilities.ts`
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.ts`
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts`
* `src/workbench/generationCanvas/agent/storyboardPlan.ts`
* `src/workbench/generationCanvas/agent/storyboardPlan.test.ts`

### Ask Verbs

Ask verbs allow agents to request information from the user, typically for clarification or confirmation.

*   **`ask_user`**: Prompts the user for a free-form text response.
    *   Input: `question` [electron/shared/agentCapabilities/verbs/askVerbs.ts:10-12]().
*   **`confirm_action`**: Asks the user for confirmation of an action.
    *   Input: `action`, `details` [electron/shared/agentCapabilities/verbs/askVerbs.ts:16-18]().

Sources:
* `electron/shared/agentCapabilities/verbs/askVerbs.ts`

### Agent Capabilities Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_UserRequest["User Request (e.g., 'Create a character node')"]
    end

    subgraph "Code Entity Space"
        A[Agent] --> B{Tool Call}
        B -- "Tool Name, Arguments" --> C[applyCanvasToolCall]
        C -- "Validates, Translates" --> D{generationCanvasTools}
        D -- "Mutates Canvas Store" --> E[useGenerationCanvasStore]
        E -- "Updates UI" --> F[Workbench UI]

        subgraph "electron/shared/agentCapabilities"
            Registry["Registry (model-face-baseline.json)"]
            ReadVerbs["Read Verbs (look_at_canvas, read_script, read_timeline, look_at_media)"]
            WriteVerbs["Write Verbs (create_canvas_nodes, update_canvas_nodes, connect_canvas_edges, delete_canvas_nodes, draft_shots, write_script, edit_timeline, export_video, undo, cancel_job, save_skill, start_model_setup)"]
            AskVerbs["Ask Verbs (ask_user, confirm_action)"]
        end

        Registry -- "Defines Tool Contracts" --> C
        ReadVerbs -- "Agent reads state" --> A
        WriteVerbs -- "Agent requests state change" --> A
        AskVerbs -- "Agent requests user input" --> A

        C -- "Uses clientId translation" --> G[resolveCanvasToolNodeId]
        C -- "Uses storyboard plan conversion" --> H[storyboardPlanToCreateNodesArgs]
        H -- "Generates planned nodes/edges" --> C
        C -- "Applies layout" --> I[layoutPlannedNodes]
        C -- "Applies layout" --> J[layoutStoryboardNodes]
    end

    NL_UserRequest --> A
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Title: Agent Interaction Flow
Sources:
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.ts`
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts`
* `src/workbench/generationCanvas/agent/storyboardPlan.ts`
* `src/workbench/generationCanvas/agent/storyboardPlan.test.ts`
* `electron/shared/agentCapabilities/verbs/readVerbs.ts`
* `electron/shared/agentCapabilities/verbs/writeVerbs.ts`
* `electron/shared/agentCapabilities/verbs/askVerbs.ts`
* `electron/shared/agentCapabilities/canvasWrite.ts`
* `scripts/model-face-baseline.json`

## `applyCanvasToolCall`

The `applyCanvasToolCall` function [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:57-59]() is the single source of truth for executing an agent's canvas tool call. It takes a tool name and its arguments, validates them, translates agent-specific identifiers (like `clientId`) to internal Nomi IDs, and then applies the requested mutation to the `generationCanvasTools` store.

Key responsibilities of `applyCanvasToolCall`:
*   **Validation**: Ensures that the tool call adheres to the defined schema and business rules. For instance, it rejects attempts to create generating nodes with verbs other than `draft_shots` [electron/shared/agentCapabilities/verbs/writeVerbs.ts:67-87]().
*   **`clientId` Resolution**: Translates agent-provided `clientId`s (temporary identifiers for planned nodes) into actual canvas node IDs using `resolveCanvasToolNodeId` [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:92-95](). This is critical for maintaining consistent references across agent calls and preventing dangling edges [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:26-28](). The `resetClientIdRegistry` function clears this mapping, preventing cross-project contamination [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:60-69]().
*   **Node Layout**: For `create_canvas_nodes`, it delegates to `layoutPlannedNodes` or `layoutStoryboardNodes` to determine the visual placement of new nodes, ensuring a structured and readable canvas [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:23-24]().
*   **Error Handling**: Throws specific `LaneDomainFailure` exceptions for contract violations or unsupported operations, which are then mapped to structured error responses for the LLM [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:57-59]().
*   **No Viewport Manipulation**: Agent-initiated node creation or modification explicitly does *not* trigger viewport changes (pan/zoom) or category switching. New nodes might appear off-screen, indicated by edge hints [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:33-58]().

Sources:
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.ts`
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts`
* `electron/shared/agentCapabilities/verbs/writeVerbs.ts`

## Proposal Transaction (`proposalTxn`) and Undo (`proposalUndo`)

Agent-initiated changes are not immediately committed to the project. Instead, they are managed through a transaction system that allows for user review and potential undo.

*   **`proposalTxn`**: When an agent proposes a set of changes (e.g., creating nodes, updating prompts), these changes are encapsulated within a `proposalTxn`. This transaction is presented to the user for review and approval. The `CommittedProposalCard` component [src/workbench/generationCanvas/components/CommittedProposalCard.tsx]() is responsible for displaying these proposed changes.
*   **`proposalUndo`**: If the user rejects the proposed changes or wishes to revert them, the `proposalUndo` mechanism is triggered. This function reverses the effects of the last agent-initiated transaction, restoring the canvas to its state before the proposal [src/workbench/generationCanvas/agent/proposalUndo.ts](). This provides a safety net for human-in-the-loop control.

Sources:
* `src/workbench/generationCanvas/agent/proposalTxn.ts`
* `src/workbench/generationCanvas/agent/proposalUndo.ts`
* `src/workbench/generationCanvas/components/CommittedProposalCard.tsx`
* `docs/plan/2026-06-12-s6-proposal-transaction-slices.md`

## Reconcile Deviations

The `reconcile` mechanism [src/workbench/generationCanvas/agent/reconcile.ts]() is responsible for identifying and resolving discrepancies between the agent's understanding of the canvas state and the actual state. This is particularly important when agents operate on a potentially outdated view of the canvas or when user actions introduce changes that the agent is not yet aware of.

*   **Deviation Detection**: The system continuously monitors for differences between the agent's last known state and the current canvas state.
*   **User Feedback**: When deviations are detected, the `ReconcileDeviationCard` component [src/workbench/generationCanvas/components/ReconcileDeviationCard.tsx]() informs the user about the inconsistencies and suggests actions to resolve them. This might involve updating the agent's context or discarding conflicting agent proposals.

Sources:
* `src/workbench/generationCanvas/agent/reconcile.ts`
* `src/workbench/generationCanvas/components/ReconcileDeviationCard.tsx`

## Gate and Locking

The Nomi system employs a gate and locking mechanism to ensure data integrity and prevent conflicting modifications, especially during agent-driven operations.

*   **Node Locking**: Individual canvas nodes can be locked, preventing both user and agent modifications. This is indicated by a lock icon on the node [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:137-139](). In the storyboard editor, a "locked" badge signifies that a shot is excluded from batch operations and will not be re-generated [src/i18n/locales/storyboardEditor.ts:52]().
*   **`assertTurnCanWrite`**: This function [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:32]() is a critical gate that checks if the current agent turn is permitted to perform write operations. This prevents agents from making changes when they are not authorized or when the system is in a state that disallows modifications.
*   **`resolveGeneratableGate`**: In the storyboard editor, this function [src/workbench/creation/storyboard/strategyGate.ts]() determines if a shot or a batch of shots is "generatable," considering factors like missing references, model availability, and locked states. It provides detailed reasons why generation might be blocked.
*   **`toggleNodeLock`**: This action [src/workbench/creation/storyboard/exec/storyboardRowActions.ts]() allows users to explicitly lock or unlock individual nodes, giving them fine-grained control over which parts of the canvas can be modified by agents or batch operations.

Sources:
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.ts`
* `src/workbench/creation/storyboard/strategyGate.ts`
* `src/workbench/creation/storyboard/exec/storyboardRowActions.ts`
* `src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx`
* `src/i18n/locales/storyboardEditor.ts`

## Canvas Tools and Storyboard Integration

The agent capabilities are deeply integrated with the storyboard editor, allowing agents to directly manipulate storyboard plans and materialize them onto the canvas.

### Storyboard Plan to Canvas Nodes

The `storyboardPlanToCreateNodesArgs` function [src/workbench/generationCanvas/agent/storyboardPlan.ts:119-139]() is a pure function that translates a `StoryboardPlan` into the arguments required by the `create_canvas_nodes` tool. This conversion handles:
*   **Anchor Cards**: Visual anchors (characters, scenes, props) are converted into dedicated canvas nodes (e.g., `character`, `scene`, `image` for props) [src/workbench/generationCanvas/agent/storyboardPlan.ts:146-150](). Text anchors (like style guides) do not create canvas nodes [src/workbench/generationCanvas/agent/storyboardPlan.test.ts:22-28]().
*   **Shot Nodes**: Each `PlanShot` is converted into a `video` node on the canvas, with its `durationSec` mapped to the node's parameters [src/workbench/generationCanvas/agent/storyboardPlan.test.ts:133-145]().
*   **Edges**: References between anchors and shots in the storyboard plan are translated into canvas edges with appropriate modes (e.g., `character_ref`, `first_frame`) [src/workbench/generationCanvas/agent/applyCanvasToolCall.test.ts:109-121]().
*   **Metadata**: Provenance information (e.g., `creationDocumentId`, `storyboardDesignId`) is embedded into the node metadata to trace its origin [src/workbench/generationCanvas/agent/storyboardPlan.test.ts:64-73]().
*   **Layout Grouping**: By default, all storyboard-generated nodes (anchors and shots) are grouped into the 'shots' category on the canvas, facilitating a unified view and interaction [src/workbench/generationCanvas/agent/storyboardPlan.ts:109-112]().

### Storyboard Editor Actions

The `StoryboardPlanEditor` [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx]() orchestrates various actions that leverage agent capabilities:
*   **`generateAnchorCard` / `generateShotRow`**: These functions [src/workbench/creation/storyboard/exec/storyboardRowActions.ts]() trigger the `draft_shots` verb to create or update individual anchor cards or shot rows on the canvas.
*   **`runStoryboardBatch`**: This function [src/workbench/creation/storyboard/exec/storyboardRowActions.ts]() initiates a batch generation process for multiple selected shots, using the `draft_shots` verb.
*   **`rerunShotRowWithFreshRefs`**: Allows regenerating a shot using updated reference assets [src/workbench/creation/storyboard/exec/storyboardRowActions.ts]().
*   **`recoverNodeResult`**: For shots that failed to land locally but might have generated upstream, this function [src/workbench/generationCanvas/runner/recoverTaskActions.ts]() attempts to retrieve the result without re-running the generation (a "free refetch") [src/i18n/locales/storyboardEditor.ts:43-46]().
*   **`onAgentHandoff`**: This action [src/workbench/creation/storyboard/StoryboardPlanEditor.tsx:105-110]() allows users to hand off selected storyboard shots to the agent for further modification or generation, leveraging the agent's capabilities.

### Storyboard Editor UI and Agent Feedback

The storyboard editor provides visual cues and feedback related to agent interactions:
*   **Shot Status**: The `StoryboardShotFrame` component [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx]() displays the generation status of each shot (ready, generating, failed, recoverable, done, locked) [src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx:117-172]().
*   **Reference Warnings**: The editor highlights issues like missing required references or incompatible model modes for references [src/i18n/locales/storyboardEditor.ts:77-86]().
*   **Overrides**: The `StoryboardOverrideBadge` [src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx:2]() indicates when a shot's parameters have been overridden on the canvas, and `resolveStoryboardOverride` [src/workbench/creation/storyboard/exec/storyboardOverrideActions.ts]() allows adopting or discarding these overrides.

```mermaid
graph TD
    subgraph "Storyboard Editor"
        A[StoryboardPlanEditor] --> B[StoryboardPlan]
        B -- "Converts to" --> C[PlanCreateNodesArgs]
        C -- "Passed to" --> D[applyCanvasToolCall]
        D -- "Executes" --> E[generationCanvasTools]
        E -- "Updates" --> F[useGenerationCanvasStore]
        F -- "Reflects on" --> G[StoryboardShotTable]
        G -- "Displays status" --> H[StoryboardShotRow]
        H -- "Visual feedback" --> I[StoryboardShotFrame]
    end

    subgraph "Agent Capabilities"
        J[create_canvas_nodes]
        K[draft_shots]
    end

    D -- "Uses" --> J
    D -- "Uses" --> K

    subgraph "Key Functions/Components"
        L[storyboardPlanToCreateNodesArgs]
        M[generateShotRow]
        N[runStoryboardBatch]
        O[resolveGeneratableGate]
        P[toggleNodeLock]
        Q[CommittedProposalCard]
        R[ReconcileDeviationCard]
    end

    B -- "Transformed by" --> L
    A -- "Triggers" --> M
    A -- "Triggers" --> N
    A -- "Checks with" --> O
    H -- "Allows" --> P
    F -- "Generates" --> Q
    F -- "Generates" --> R
```
Title: Storyboard Editor to Canvas Tool Call Flow
Sources:
* `src/workbench/creation/storyboard/StoryboardPlanEditor.tsx`
* `src/workbench/generationCanvas/agent/storyboardPlan.ts`
* `src/workbench/generationCanvas/agent/applyCanvasToolCall.ts`
* `src/workbench/generationCanvas/agent/storyboardPlan.test.ts`
* `src/workbench/creation/storyboard/exec/storyboardRowActions.ts`
* `src/workbench/creation/storyboard/shotRow/StoryboardShotFrame.tsx`
* `src/workbench/creation/storyboard/strategyGate.ts`
* `src/workbench/generationCanvas/components/CommittedProposalCard.tsx`
* `src/workbench/generationCanvas/components/ReconcileDeviationCard.tsx`
* `src/workbench/creation/storyboard/shotRow/StoryboardShotRow.tsx`
* `src/workbench/creation/storyboard/exec/storyboardOverrideActions.ts`
* `src/workbench/generationCanvas/runner/recoverTaskActions.ts`
* `src/i18n/locales/storyboardEditor.ts`

---

# Page: Spend Confirmation & Approval

# Spend Confirmation & Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/engineering/concept-owners/agent-panel.spend-outcome-final.json
- docs/fixes/2026-09-11-agent-paid-confirm-not-in-panel.root-cause.json
- docs/fixes/2026-09-13-spend-surface-unavailable-error-boundary.root-cause.json
- docs/fixes/2026-09-28-production-shot-claim.root-cause.json
- docs/fixes/2026-10-01-paid-card-per-shot.root-cause.json
- docs/fixes/2026-10-02-card-revise-merge-rule.root-cause.json
- docs/fixes/2026-10-02-generate-remaining-stop.root-cause.json
- docs/fixes/2026-10-02-paid-card-canvas-reference-mode.root-cause.json
- docs/fixes/2026-10-02-stop-outcome-race.root-cause.json
- docs/fixes/2026-10-08-pending-spend-presentation.root-cause.json
- docs/fixes/2026-10-10-spend-action-arbiter.root-cause.json
- docs/plan/2026-09-21-agent-plan-one-home.md
- docs/plan/2026-09-30-paid-card-per-shot.md
- docs/plan/2026-10-08-pending-spend-direction-check.md
- docs/plan/2026-10-08-pending-spend-policy-failure-direction-check.md
- docs/plan/2026-10-08-pending-spend-presentation-epoch.md
- docs/plan/2026-10-10-spend-arbiter.md
- docs/research/2026-09-10-permission-rework-prior-art/prior-art.md
- electron/capabilityCore/agentPanelSpendBatches.e2e.test.ts
- electron/capabilityCore/agentPanelSpendConfirm.e2e.test.ts
- electron/capabilityCore/agentPanelSpendConfirmDiscardRace.e2e.test.ts
- electron/capabilityCore/agentPanelSpendRemaining.e2e.test.ts
- electron/capabilityCore/anchorCheckpointApproval.e2e.test.ts
- electron/capabilityCore/appIntegrationSpendConfirm.ts
- electron/capabilityCore/generationPlanPatch.test.ts
- electron/capabilityCore/generationTransportAdapters.test.ts
- electron/capabilityCore/generationTransportAdapters.ts
- electron/capabilityCore/mcpGenerationOperationMemoryStore.ts
- electron/capabilityCore/residentGenerationAdapterFactory.ts
- electron/productionRun/anchorCheckpoint.test.ts
- electron/productionRun/anchorCheckpoint.ts
- electron/productionRun/batchScheduleDerivation.test.ts
- electron/productionRun/batchScheduleDerivation.ts
- electron/productionRun/batchSchedulerKick.ts
- electron/productionRun/multiShotBatchScheduler.e2e.test.ts
- electron/productionRun/multiShotBatchScheduler.test.ts
- electron/productionRun/multiShotBatchScheduler.ts
- electron/productionRun/prepareProductionGenerationAuthorization.ts
- electron/productionRun/productionActionIpc.ts
- electron/productionRun/productionActionIpcPendingSpend.test.ts
- electron/productionRun/productionArtifactContract.test.ts
- electron/productionRun/productionGenerationAuthorizationState.ts
- electron/productionRun/productionGenerationPlanEdits.ts
- electron/productionRun/productionGenerationPresentationEdits.ts
- electron/productionRun/productionPendingSpend.test.ts
- electron/productionRun/productionPendingSpend.ts
- electron/productionRun/productionRunCanvasLandingReducer.ts
- electron/productionRun/productionRunReducer.test.ts
- electron/productionRun/productionRunReducerCanvasLanding.test.ts
- electron/productionRun/productionRunState.test.ts
- electron/productionRun/productionRunState.ts
- electron/productionRun/stalePresentationSweep.ts
- electron/productionRun/unsettledLiability.test.ts
- electron/shared/contracts/pendingSpendConfirm.ts
- electron/shared/decideShotClaim.ts
- electron/shared/productionGenerationPresentation.test.ts
- electron/shared/productionGenerationPresentation.ts
- electron/shared/productionShotJobs.ts
- electron/shared/productionShotPhase.test.ts
- electron/shared/productionShotPhase.ts
- src/desktop/productionRunBridgeTypes.ts
- src/workbench/ai/v4/spendCardCanvasReferences.test.ts
- src/workbench/ai/v4/spendCardDraft.test.ts
- src/workbench/ai/v4/spendCardDraft.ts
- src/workbench/ai/v4/spendCardEstimate.test.ts
- src/workbench/ai/v4/spendCardEstimate.ts
- src/workbench/ai/v4/spendCardReferences.ts
- src/workbench/ai/v4/useAgentPanelSpendConfirm.test.ts
- src/workbench/ai/v4/useAgentPanelSpendConfirm.ts
- src/workbench/generationCanvas/nodes/nodeWriteAccess.ts
- src/workbench/production/productionRunApi.ts
- tests/ux/_spendRemainingWalk.mjs
- tests/ux/agent-spend-stop-midway.walk.mjs
- tests/ux/fixtures/spend-panel-write-ownership-harness.tsx
- tests/ux/spend-panel-write-ownership.test.mjs

</details>



This leaf page (section 5.4) details the implementation of the **Spend Confirmation & Approval** subsystem of Nomi’s AI agent architecture. It focuses on how the system tracks generation spend intents, presents confirmation UI, integrates approval receipts, manages trust levels, and uses the single-owner spend arbiter design to coordinate payment authorizations with external vendors.

This page covers key hooks, classes, functions, and data flows including:

- The `useAgentPanelSpendConfirm` hook that wires the agent panel’s spend confirmation card.
- The `spendCardDraft` system for managing local, mutable drafts of spend patch changes.
- The `spendCardEstimate` module for local price estimation and price disagreement reconciliation.
- The `appIntegrationSpendConfirm` orchestration layer that bridges user gestures to main-process gate opening.
- The handling of pending spends in `productionPendingSpend`.
- The role of approval receipts and policies in trusted payment delegation.
- The **spend arbiter** single-owner concurrency design ensuring safe, authoritative spend authorization.

---

## 1. Overview

Generation tasks in Nomi usually incur a spend cost which must be explicitly confirmed by the user to trigger payment and generation. The spend confirmation process presents the user a **Spend Confirmation Card** with line items, pricing, and generation patches (parameters/prompts). User edits and intent gestures on this card go through a **local draft** (`spendCardDraft`), which acts as a mutable writable copy separate from the main canvas state.

Price estimates are displayed in real-time using `spendCardEstimate`, which recomputes costs locally for immediate feedback. The finalized **confirmation gesture** passes the draft to the main process, which freezes ("seals") the payment envelope and generates an **approval receipt**, an authoritative cryptographic token attesting to user consent. This receipt is then used to trigger generation requests to vendors.

The system uses a **single-owner design** for spend arbiter coordination, ensuring that there is one serialized source of truth for each authorization. All generation attempts pass through a rigorously checked spend authorization flow in the main process.

---

## 2. useAgentPanelSpendConfirm Hook

The React hook `useAgentPanelSpendConfirm` serves as the primary interface between:

- The **host projection** (`PendingSpendConfirm`) containing the official pending spend payable line items supplied by the main process.
- The **local spend draft** (`SpendDraft`) tracking user local edits to generation parameters or quantity.
- The **durable candidate** payload actually owned by the vendor backend and used in dispatch.

The key responsibilities of the hook include:

- Managing synchronization between the main process read projection and the local draft.
- Maintaining state such as the current page of a multi-shot spend card.
- Tracking price disagreements when local estimates diverge from the official quote.
- Providing imperative functions such as `confirm()`, `discard()`, `remove()` that map user gestures to spend operations.

The hook exposes the current draft node (`GenerationCanvasNode`), accessors, and UI state like busy/suspended flags.

### Data Flow

- On every change to the pending spend read object (pushed by the lane runtime), the hook restores the draft from the official version.
- Local user input edits mutate only the draft; the canvas nodes remain immutable until confirmed.
- Price estimates are computed locally and compared with the official spend quote from the main process.
- When `confirm()` is called, the final edits are serialized and sent to the main process for the official sealing and gate approval.

### Excerpt of the hook signature:
```ts
export function useAgentPanelSpendConfirm(read: PendingSpendRead | undefined): AgentPanelSpendConfirm
```

where `AgentPanelSpendConfirm` has key methods such as:
- `confirm()`: Confirm a single page/shot.
- `confirmRemaining()`: Confirm generating all remaining shots in a batch.
- `discard()`: Withdraw the current pending spend from the ledger.

Sources: [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts:1-146]()

---

## 3. spendCardDraft: Local Mutable Patch Management

`spendCardDraft` handles the **local writable patch state** on the card, decoupling user edits from the canvas. It stores:

- A patch object representing modifications to the generation plan candidate.
- Methods for applying user edits without changing the global canvas.
- Serialization keys to identify the draft owner by operation ID.

This separation prevents flicker issues from concurrent updates; edits and price calc happen optimistically on the card and only commit to the canvas after confirmation.

Key functionality includes:

- Restoring from an official spend read (`restoreSpendDraft`).
- Applying patches to node state (`applyPatchToNode`).
- Checking if the draft is empty (`draftIsEmpty`).
- Producing effective user revisions for confirmation (`revisionsForConfirm`).

This isolated draft state supports immediate local UI responsiveness and smooth UX.

Sources: [src/workbench/ai/v4/spendCardDraft.ts:1-80]() (implied from useAgentPanelSpendConfirm imports)

---

## 4. spendCardEstimate: Real-time Price Estimation

`spendCardEstimate` defines a **pure pricing resolver** that calculates expected spend locally based on the user's current edits, model options, and parameter sets.

It tracks **price disagreements** — discrepancies between local and sealed quotation totals — and surfaces them on the card for user awareness. However, these disagreements do not block confirmation but prompt main process re-sync on confirmation to ensure eventual consistency.

This module implements:

- `pricingResolverFromModelOptions()` — builds pricing calculators keyed to model option configurations.
- `repricePendingSpend()` — recomputes line-item and subtotal estimates.
- `priceDisagreements` type and reconciliation helpers.

The local estimate formula is intended to be consistent with the sealed server-side calculation to minimize flicker in final pricing.

Sources: [src/workbench/ai/v4/spendCardEstimate.ts:1-70]() (inferred from useAgentPanelSpendConfirm references)

---

## 5. appIntegrationSpendConfirm: Main-Process Orchestrator

`appIntegrationSpendConfirm` orchestrates **authorization and confirmation gestures** from the renderer IPC bridge into the main process core.

It:

- Validates spend card identities and quote IDs.
- Manages request lifecycle: `reviseSpend` for parameter changes, `confirmPendingSpend` for final confirmation, and `discardSpend` to withdraw.
- Calls `requestGenerationGate` to freeze budgets.
- Requests issuance of an **Approval Receipt** after the user consents.

It enforces the linear progression:

1. Draft build via revise calls.
2. Final confirmation locking the gate and issuing receipt.
3. Authorized generation submission to remote vendors.

Rejects out-of-date or mismatched quotes/patches to avoid double spending.

The implementation includes error handling to surface failure reasons linked to real payment and generation transaction faults.

Sources: [electron/capabilityCore/appIntegrationSpendConfirm.ts:1-143]()

---

## 6. productionPendingSpend: Durable Ledger State

The durable ledger state of pending spends persists in the **production run** stored in the main process.

It maintains:

- `PendingSpendConfirm` entries representing each payable candidate shot.
- Presentation IDs and revisions for consistent client synchronization.
- Approved receipts associating a particular spend authorization with a cryptographic token.
- The state of dispatch status for each shot (e.g., queued, generating, stopped).
- Coordination state across multi-shot batch runs.

This ledger is authoritative and single-source-of-truth for what generation costs are pending approval or already authorized.

The **productionPendingSpend** API exposes methods to list, assert, and track current pending spends.

Sources: [electron/productionRun/productionPendingSpend.ts:1-150]() (inferred from appIntegrationSpendConfirm usage)

---

## 7. Approval Receipts & Trust Levels

Approval receipts are **cryptographically sealed tokens** issued by the main process after user consent, binding budget gates to specific spend line items.

- Receipts carry metadata such as gate IDs, digest hashes, and authorization timestamps.
- The main process verifies and consumes these receipts during generation dispatch.
- Receipts ensure generation jobs cannot proceed without a valid, user-approved spend authorization.
- The approval policy (trust level) chosen by a user or project controls which receipts are acceptable and when automated spend approvals happen.

This "receipt chain" ensures non-repudiable transparent pay gates and audit trails.

Sources: [electron/capabilityCore/generationTransportAdapters.ts:1-128](), [electron/capabilityCore/appIntegrationSpendConfirm.ts:40-110]()

---

## 8. The Spend Arbiter and Single Owner Design

Nomi’s **spend arbiter** enforces that there is exactly **one write owner** of each generation run's spend authorization state at any given time.

Key points:

- The arbiter serializes all spend-related operations to avoid conflicting writes or double spends.
- It uses operation IDs and quote IDs to gate state transitions and successive revisions.
- Once a spend is confirmed, the arbiter seals it with receipts and authorizes generation dispatch.
- If a user changes parameters mid-flight, the arbiter coordinates retracting and re-issuing approvals.
- This single-owner approach solves concurrency issues exposed in multi-shot batch runs or stop/abort races.

This design bridges the ideal model from the UI to durable ledger storage with clear concurrency boundaries and failure semantics.

Sources: [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts:1-146](), [electron/capabilityCore/appIntegrationSpendConfirm.ts](), [docs/plan/2026-10-10-spend-arbiter.md]()

---

## 9. Data Flow Diagrams

### 9.1 Natural Language to Code Entity Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["Spend Confirmation Card UI"]
    NL2["User Edits to Generate Parameters"]
    NL3["Local Price Estimation & Disagreement"]
    NL4["User Confirm / Discard Gestures"]
    NL5["Main Process Authorization & Receipt Issuance"]
    NL6["Vendor Generation Dispatch"]
  end

  subgraph "Code Entity Space"
    CE1["useAgentPanelSpendConfirm (hook)"]
    CE2["spendCardDraft (local draft state)"]
    CE3["spendCardEstimate (local price calc)"]
    CE4["appIntegrationSpendConfirm (main-process gateway)"]
    CE5["productionPendingSpend (durable state)"]
    CE6["ApprovalReceiptAuthority & Gates"]
    CE7["GenerationTransportAdapter & Spend Arbiter"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3
  NL4 --> CE1
  NL4 --> CE4
  CE1 --> CE4
  CE4 --> CE5
  CE5 --> CE6
  CE6 --> CE7
  CE7 --> NL6
```

---

### 9.2 Spend Confirmation Lifecycle Sequence

```mermaid
sequenceDiagram
  participant UI as "AgentPanelSpendCard"
  participant Hook as "useAgentPanelSpendConfirm"
  participant IPC as "Renderer IPC"
  participant Main as "appIntegrationSpendConfirm"
  participant Pending as "productionPendingSpend"
  participant Arbiter as "Spend Arbiter + ApprovalReceipts"
  participant Vendor as "Generation Vendor"

  UI->>Hook: User edits draft params
  Hook->>Hook: Update spendCardDraft
  Hook->>Hook: Compute local price estimate
  Hook-->>UI: Display updated pricing & disagreements

  UI->>Hook: User clicks Confirm
  Hook->>IPC: Send confirmPendingSpend with patch
  IPC->>Main: Receive confirm request
  Main->>Pending: Validate and serialize patch
  Main->>Arbiter: Lock spend, issue approval receipt
  Arbiter->>Main: Confirm authorization
  Main->>Vendor: Dispatch generation job with receipt

  Arbiter-->>Pending: Update status to "submitted"
  Pending-->>Hook: Push updated spend confirm projection
  Hook-->>UI: Render confirmed state
```

---

## 10. Summary Table: Key Components

| Component | Responsibility | Location |
|--------------------------|-----------------------------------|----------------------------------------------|
| `useAgentPanelSpendConfirm` | Hook for UI spend draft and confirmation logic | `src/workbench/ai/v4/useAgentPanelSpendConfirm.ts` |
| `spendCardDraft` | Local mutable spend patch management | `src/workbench/ai/v4/spendCardDraft.ts` |
| `spendCardEstimate` | Pure local price estimation and disagreement handling | implied in AI hooks |
| `appIntegrationSpendConfirm` | Main-process spend confirmation orchestration and gate locking | `electron/capabilityCore/appIntegrationSpendConfirm.ts` |
| `productionPendingSpend` | Durable ledger of pending spends, projections, and states | `electron/productionRun/productionPendingSpend.ts` |
| `ApprovalReceiptAuthority` | Cryptographic approval receipt generation and management | `electron/capabilityCore/approvalReceipt.ts` (implied) |
| Spend Arbiter | Single-owner locking and concurrency control for spend operations | `docs/plan/2026-10-10-spend-arbiter.md` and integration code |

---

# References and Sources

Primary source files that informed this page:

- `src/workbench/ai/v4/useAgentPanelSpendConfirm.ts:1-146`  
- `electron/capabilityCore/appIntegrationSpendConfirm.ts:1-143`  
- `electron/capabilityCore/generationTransportAdapters.ts:1-128`  
- `electron/productionRun/productionPendingSpend.ts:1-150`  
- `tests/ux/agent-spend-stop-midway.walk.mjs:1-123`  
- `electron/capabilityCore/agentPanelSpendConfirm.e2e.test.ts:1-130`  
- `docs/plan/2026-10-10-spend-arbiter.md` (documentation notes)

This page consolidates core concepts and implementation details specific to the spend confirmation and approval domain in Nomi’s codebase.

---

# Page: Capability Core & MCP Integration

# Capability Core & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/mockups/2026-08-11-mcp-conversation-native-experience.html
- docs/engineering/concept-owners/test-harness.production-e2e-fixture-gate.json
- docs/fixes/2026-09-05-approval-policy-effect-class.root-cause.json
- docs/fixes/2026-09-06-mcp-locale-and-tool-titles.root-cause.json
- docs/fixes/2026-09-09-mcp-rpc-public-error-parity.root-cause.json
- docs/fixes/2026-09-19-original-input-replay.root-cause.json
- docs/fixes/2026-09-22-catalog-listing-dead-imports.root-cause.json
- docs/fixes/2026-10-04-agent-undo-turn-hang.root-cause.json
- docs/guide/capability-core-cli-mcp.md
- docs/plan/2026-06-22-mcp-live-bridge-and-spend-confirm.md
- docs/plan/2026-06-24-packaged-mcp-stdio-server.md
- docs/plan/2026-08-11-mcp-conversation-native-p0.md
- docs/plan/2026-08-11-mcp-conversation-native-phase-b.md
- docs/plan/2026-09-06-mcp-locale-and-tool-titles.md
- docs/plan/2026-09-08-delete-playbook-orchestrator.md
- docs/plan/2026-09-09-attention-cue-ci-journey.md
- docs/plan/2026-09-09-workbuddy-client-profile.md
- docs/plan/2026-10-09-mcp-host-migration.md
- docs/plan/2026-10-10-mcp-migration-consent-and-leftovers-direction-check.md
- docs/research/2026-08-11-mcp-experience-research.md
- electron/agentLane/laneCanvasTools.test.ts
- electron/capabilityCore/appIntegration.ts
- electron/capabilityCore/canvasReadCapturedSnapshotFlow.test.ts
- electron/capabilityCore/canvasReadPublicError.ts
- electron/capabilityCore/canvasReadSurfaceRegistry.ts
- electron/capabilityCore/canvasReadTransportAdapters.ts
- electron/capabilityCore/canvasWriteTransportAdapters.ts
- electron/capabilityCore/core.test.ts
- electron/capabilityCore/core.ts
- electron/capabilityCore/dispatcher.ts
- electron/capabilityCore/documentReadTransportAdapters.ts
- electron/capabilityCore/documentWriteTransportAdapters.ts
- electron/capabilityCore/gateway.ts
- electron/capabilityCore/generationBindingGuard.test.ts
- electron/capabilityCore/generationBindingGuard.ts
- electron/capabilityCore/generationDomainRefusalsCarryCodes.test.ts
- electron/capabilityCore/host.ts
- electron/capabilityCore/hostConfigWrite.test.ts
- electron/capabilityCore/hostConfigWrite.ts
- electron/capabilityCore/mcpAppWidget.ts
- electron/capabilityCore/mcpCapabilityProjection.test.ts
- electron/capabilityCore/mcpCapabilityProjection.ts
- electron/capabilityCore/mcpConfig.test.ts
- electron/capabilityCore/mcpConfig.ts
- electron/capabilityCore/mcpConversationJourney.test.ts
- electron/capabilityCore/mcpCredentialElicitation.test.ts
- electron/capabilityCore/mcpCredentialElicitation.ts
- electron/capabilityCore/mcpDetectedClients.ts
- electron/capabilityCore/mcpEditingSurface.test.ts
- electron/capabilityCore/mcpElicitation.ts
- electron/capabilityCore/mcpGenerationDispatcher.test.ts
- electron/capabilityCore/mcpHostMigration.test.ts
- electron/capabilityCore/mcpHostMigration.ts
- electron/capabilityCore/mcpHttpEndpoint.ts
- electron/capabilityCore/mcpHttpForwarder.test.ts
- electron/capabilityCore/mcpHttpForwarder.ts
- electron/capabilityCore/mcpNodeLauncher.test.ts
- electron/capabilityCore/mcpProfiles.ts
- electron/capabilityCore/mcpProtocol.test.ts
- electron/capabilityCore/mcpProtocol.ts
- electron/capabilityCore/mcpRequestLifecycle.test.ts
- electron/capabilityCore/mcpRpcError.test.ts
- electron/capabilityCore/mcpRpcError.ts
- electron/capabilityCore/mcpStdioServer.ts
- electron/capabilityCore/mcpToolCatalog.ts
- electron/capabilityCore/mcpToolErrorResults.ts
- electron/capabilityCore/mcpToolResults.test.ts
- electron/capabilityCore/mcpToolResults.ts
- electron/capabilityCore/mcpVerify.stdinError.test.ts
- electron/capabilityCore/mcpVerify.test.ts
- electron/capabilityCore/mcpVerify.ts
- electron/capabilityCore/nomiMcpApps.test.ts
- electron/capabilityCore/nomiMcpElicitation.test.ts
- electron/capabilityCore/nomiMcpProductionRuns.test.ts
- electron/capabilityCore/phase4SurfaceTransportAdapters.ts
- electron/capabilityCore/projectAgentDocumentReceipt.test.ts
- electron/capabilityCore/projectAgentProposalReceiptCorrelation.ts
- electron/capabilityCore/readTask.ts
- electron/capabilityCore/residentProductionJourney.contract.test.ts
- electron/capabilityCore/rpcError.ts
- electron/capabilityCore/rpcServer.test.ts
- electron/capabilityCore/rpcServer.ts
- electron/capabilityCore/security.ts
- electron/capabilityCore/skillReadTransportAdapters.test.ts
- electron/capabilityCore/skillReadTransportAdapters.ts
- electron/capabilityCore/skillWriteTransportAdapters.test.ts
- electron/capabilityCore/skillWriteTransportAdapters.ts
- electron/capabilityCore/timelineTransportAdapters.test.ts
- electron/capabilityCore/timelineTransportAdapters.ts
- electron/catalog/userVendorBase.test.ts
- electron/catalog/userVendorBase.ts
- electron/harness/README.md
- electron/integrationCertification/credentialElicitation.test.ts
- electron/integrationCertification/credentialElicitation.ts
- electron/integrationCertification/credentialElicitationHttp.test.ts
- electron/preload/runtimeBridge.ts
- electron/productionRun/artifactPreviewHttpServer.test.ts
- electron/productionRun/artifactPreviewHttpServer.ts
- electron/productionRun/productionRunE2eFixture.matrix.test.ts
- electron/productionRun/productionRunE2eFixture.test.ts
- electron/productionRun/productionRunE2eFixture.ts
- electron/providerAdapter/agentCompileRequest.ts
- electron/providerAdapter/declarationCard.test.ts
- electron/providerAdapter/declarationCard.ts
- electron/runtime.task-cache-miss.test.ts
- electron/shared/agentCapabilities/canvasDelete.test.ts
- electron/shared/canvas/externalCanvasWrite.ts
- electron/shared/canvas/landedNodeFields.ts
- electron/shared/director/directorPreviewStatus.ts
- electron/shared/mcpConnectionContract.ts
- electron/shared/productionRunE2eFixtureGate.ts
- electron/shared/surfacePortBinding.ts
- electron/skills/skillCapability.test.ts
- electron/skills/skillCapability.ts
- electron/surfacePortPreloadBridge.ts
- electron/tasks/taskAdmission.ts
- electron/vendor/credentialOriginBinding.test.ts
- electron/vendor/vendorBaseFallback.test.ts
- electron/vendor/vendorBaseFallback.ts
- scripts/check-mcp-payload.ts
- scripts/check-network-entry.mjs
- scripts/check-vocabularies-scan.mjs
- scripts/lib/nomiClient.mjs
- scripts/mcp-payload-baseline.json
- scripts/mcp-payload-ledger.json
- scripts/mcp-payload.mjs
- scripts/nomi-mcp.mjs
- scripts/site/export-site-data.mts
- src/desktop/mcpBridgeTypes.ts
- src/devlab/designLab/hostConfig/migrationStage.tsx
- src/i18n/locales/runtime.ts
- src/ui/onboarding/ConnectAssistantCard.tsx
- src/ui/onboarding/assistantActivationState.ts
- src/ui/onboarding/mcpMigrationFailureKeys.ts
- src/workbench/capability/capabilityApplyHandler.documentWrite.test.ts
- src/workbench/capability/capabilityApplyHandler.ts
- src/workbench/capability/legacyGenerationPathGuard.test.ts
- src/workbench/settings/settingsAutomationView.test.ts
- src/workbench/settings/settingsAutomationView.ts
- tests/ux/_encryptFixtureKey.cjs
- tests/ux/_mcpJourney.mjs
- tests/ux/_mcpL2Fixture.mjs
- tests/ux/mcp-apps-host-render.e2e.mjs
- tests/ux/mcp-http-direct.e2e.mjs
- tests/ux/mcp-integration-credential-elicitation.e2e.mjs
- tests/ux/mcp-l1-handshake.e2e.mjs
- tests/ux/mcp-l2-journeys.e2e.mjs
- tests/ux/production-mcp-journey.e2e.mjs
- tests/ux/storyboard-first-frame-false-alarms.walk.mjs

</details>



The **Capability Core** is Nomi's headless execution layer. It provides a unified API for driving project creation, canvas manipulation, and AI generation from external transports such as the Model Context Protocol (MCP), CLI tools, and automated evaluation scripts [electron/capabilityCore/core.ts:1-5]().

## System Architecture

The core follows a "Dual-Mode" architecture to ensure data integrity whether the main desktop application is active or closed.

### Mode A/B Operation
*   **Mode A (App Open):** The core routes requests to the running Electron renderer via a bridge. This ensures the UI reflects changes in real-time and respects the in-memory `Zustand` store as the source of truth [electron/capabilityCore/core.ts:7-9]().
*   **Mode B (App Closed):** The core operates in a pure headless state, reading and writing directly to `project.json` files on disk via the `ProjectGateway` [electron/capabilityCore/core.ts:10-14]().

### Data Flow: External Request to Execution
The following diagram bridges the Natural Language Space (User/Agent intents) to the Code Entity Space (Classes and Functions).

**Capability Execution Pipeline**
```mermaid
graph TD
    subgraph "External Space"
        A["Agent/CLI (JSON-RPC)"]
    end

    subgraph "Transport Layer (Main Process)"
        B["rpcServer.ts"] -- "Auth & Route" --> C["dispatcher.ts"]
        D["mcpStdioServer.ts"] -- "Stdio" --> C
    end

    subgraph "Capability Core (Orchestration)"
        C -- "invoke" --> E["core.ts"]
        E -- "read/write" --> F["ProjectGateway"]
    end

    subgraph "Execution Layer"
        F -- "Mode A (IPC)" --> G["rendererBridge.ts"]
        F -- "Mode B (Direct)" --> H["projects/repository.ts"]
        E -- "Generation" --> I["runtime.runTask"]
    end

    I -- "Spend Check" --> J["approvalReceiptAuthority"]
```
**Sources:** [electron/capabilityCore/core.ts:1-14](), [electron/capabilityCore/rpcServer.ts:1-9](), [electron/capabilityCore/gateway.ts:1-9](), [electron/capabilityCore/dispatcher.ts:82-83]()

---

## Project Gateway & Hybrid Routing

The `ProjectGateway` interface abstracts the persistence and authorization logic, allowing the `core.ts` logic to remain identical across different execution environments [electron/capabilityCore/gateway.ts:27-34]().

### Gateway Implementations
| Implementation | Mode | Logic |
| :--- | :--- | :--- |
| `DiskGateway` | B | Reads/Writes directly to disk; uses environment variables for spend authorization [electron/capabilityCore/gateway.ts:58-70](). |
| `RendererGateway` | A | Forwards all calls to the renderer process via `requestRenderer` [electron/capabilityCore/gateway.ts:94-113](). |
| `HybridGateway` | Mixed | Used when the app is open but the target project is in the background. It writes to disk but triggers a **Global Spend Confirmation** in the UI [electron/capabilityCore/gateway.ts:83-91](). |

**Sources:** [electron/capabilityCore/gateway.ts:1-113](), [electron/capabilityCore/rpcServer.ts:127-132]()

---

## MCP Integration

Nomi implements the **Model Context Protocol (MCP)** to allow external AI assistants (Claude Code, Cursor, Codex) to control the workbench.

### MCP Stdio Server
Nomi can be launched in a special mode using the `NOMI_MCP_STDIO=1` environment variable [electron/capabilityCore/mcpStdioServer.ts:9](). In this mode, the main process starts a JSON-RPC server over `stdin`/`stdout` instead of opening a window [electron/capabilityCore/mcpStdioServer.ts:10-13](). The `mcpProtocol.ts` module handles the protocol layer, including version negotiation, JSON-RPC routing, and parameter validation [electron/capabilityCore/mcpProtocol.ts:1-7]().

### Tool Catalog
The `mcpToolCatalog.ts` module defines the set of Nomi capabilities exposed as MCP tools. This catalog has been converged from 42 "one-verb-one-tool" APIs to 15 "object-aggregated" tools, ensuring a consistent and streamlined interface [electron/capabilityCore/mcpToolCatalog.ts:1-9]().

**MCP Tool Catalog Convergence**
```mermaid
graph TD
    subgraph "Legacy (Pre-Convergence)"
        L1[("nomi_add_node")]
        L2[("nomi_connect_node")]
        L3[("nomi_delete_node")]
        L4[("nomi_set_prompt")]
        L5[("nomi_read_project")]
        L6[("nomi_list_projects")]
        L7[("nomi_create_project")]
        L8[("nomi_import_asset")]
        L9[("nomi_generate_image")]
        L10[("nomi_generate_video")]
        L11[("nomi_generate_audio")]
        L12[("nomi_generate_text")]
        L13[("nomi_read_timeline")]
        L14[("nomi_edit_timeline")]
        L15[("nomi_export_job")]
        L16[("nomi_media_query")]
        L17[("nomi_model_setup")]
        L18[("nomi_try_model")]
        L19[("nomi_remove_provider")]
        L20[("nomi_read_document")]
        L21[("nomi_edit_document")]
        L22[("nomi_read_layout")]
        L23[("nomi_write_layout")]
        L24[("nomi_intake_brief")]
        L25[("nomi_start_production_run")]
        L26[("nomi_subscribe_production_run")]
        L27[("nomi_read_production_artifact")]
        L28[("nomi_review_production_artifact")]
        L29[("nomi_read_production_artifact_content")]
        L30[("nomi_read_models")]
        L31[("nomi_read_model")]
        L32[("nomi_read_generation_context")]
        L33[("nomi_read_operation")]
        L34[("nomi_read_run")]
        L35[("nomi_read_run_events")]
        L36[("nomi_read_setup")]
        L37[("nomi_read_onboarding_kit")]
        L38[("nomi_read_task")]
        L39[("nomi_canvas_read")]
        L40[("nomi_canvas_write")]
        L41[("nomi_canvas_delete")]
        L42[("nomi_canvas_maintenance")]
    end

    subgraph "Converged (Post-Convergence)"
        C1[("nomi_project_create")]
        C2[("nomi_project_import_asset")]
        C3[("nomi_run_start")]
        C4[("nomi_run_command")]
        C5[("nomi_run_review_artifact")]
        C6[("nomi_read")]
        C7[("nomi_canvas_edit")]
        C8[("nomi_canvas_maintenance")]
        C9[("nomi_document_read")]
        C10[("nomi_document_edit")]
        C11[("nomi_timeline_read")]
        C12[("nomi_timeline_edit")]
        C13[("nomi_export_job")]
        C14[("nomi_media_query")]
        C15[("nomi_model_setup")]
        C16[("nomi_try_model")]
        C17[("nomi_remove_provider")]
        C18[("nomi_layout_read")]
        C19[("nomi_layout_write")]
    end

    L1,L2,L3,L4 --> C7
    L5,L6,L30,L31,L32,L33,L34,L35,L36,L37,L38,L39 --> C6
    L7 --> C1
    L8 --> C2
    L9,L10,L11,L12,L25 --> C3
    L26 --> C4
    L27,L28,L29 --> C5
    L13 --> C11
    L14 --> C12
    L15 --> C13
    L16 --> C14
    L17 --> C15
    L18 --> C16
    L19 --> C17
    L20 --> C9
    L21 --> C10
    L22 --> C18
    L23 --> C19
    L24 --> C3
    L40 --> C7
    L41,L42 --> C8
```
**Sources:** [electron/capabilityCore/mcpToolCatalog.ts:1-9](), [tests/ux/mcp-l1-handshake.e2e.mjs:12-15](), [electron/capabilityCore/mcpProtocol.ts:98]()

### MCP Apps and Widgets
MCP allows for embedding interactive widgets within the client application. Nomi supports `nomi_run_start` and `nomi_read` (for run/event/artifact targets) to display live draft UIs [electron/capabilityCore/mcpProtocol.ts:101-107](). These widgets are served as `text/html` with the `application/x-nomi-mcp-app` MIME type [electron/capabilityCore/mcpAppWidget.ts:1-2]().

### Host Migration (`mcpConfig` Host Migration)
The `mcpConfig.ts` module handles the "One-Click Connect" feature for supported IDEs, managing the configuration files for external MCP clients. This includes:
1.  **Claude Code:** Modifies `~/.claude.json` [electron/capabilityCore/mcpConfig.ts:30]().
2.  **Cursor:** Modifies `~/.cursor/mcp.json` [electron/capabilityCore/mcpConfig.ts:31]().
3.  **Codex:** Modifies `~/.codex/config.toml` using block-level string replacement to avoid TOML dependencies [electron/capabilityCore/mcpConfig.ts:32, 115-132]().

The `ConnectAssistantCard.tsx` UI component in the workbench provides the user interface for managing these connections, detecting installed clients and offering activation/deactivation [src/ui/onboarding/ConnectAssistantCard.tsx:1-12](). It also handles migration from outdated Nomi configurations [src/ui/onboarding/ConnectAssistantCard.tsx:70-78]().

**Sources:** [electron/capabilityCore/mcpConfig.ts:1-12](), [src/ui/onboarding/ConnectAssistantCard.tsx:1-12](), [electron/capabilityCore/mcpProtocol.ts:101-107](), [electron/capabilityCore/mcpAppWidget.ts:1-2]()

---

## Security & Spend Enforcement

To prevent unauthorized resource consumption by external agents, the system implements two layers of protection:

1.  **Transport Security:** Every RPC request must include a Bearer Token, which is stored at `~/.nomi/capability-core/token` [tests/ux/mcp-l1-handshake.e2e.mjs:58-59](). The `rpcServer` validates this token in constant time [electron/capabilityCore/rpcServer.ts:79]().
2.  **Spend Grant Enforcement:** Even if a request is authenticated, generation tasks require a `HumanApprovalReceiptV1` [electron/capabilityCore/dispatcher.ts:93]().
    *   In **Mode A**, the `RendererGateway` triggers a UI confirmation flow via `confirmGenerationInNomi` [electron/capabilityCore/dispatcher.ts:87](). This typically involves a global modal like `SpendConfirmDialog.tsx` [src/workbench/capability/capabilityApplyHandler.ts:153-157]().
    *   Upon confirmation, the main process mints an `ApprovalReceipt` which is then passed to `authorizeGeneration` for final validation before execution [electron/capabilityCore/dispatcher.ts:93-97]().

**Spend Confirmation Flow**
```mermaid
sequenceDiagram
    participant Agent as External Agent
    participant Core as Capability Core
    participant GW as ProjectGateway
    participant UI as "confirmGenerationInNomi (Renderer)"
    participant Auth as "ApprovalReceiptAuthority"
    participant Exec as "authorizeGeneration"

    Agent->>Core: "nomi_operation_start(params)"
    Core->>Core: "requestGenerationGate(params, lease)"
    Core->>UI: "confirmGenerationInNomi(challengeToken)"
    Note over UI: "Displays Global Modal (e.g., SpendConfirmDialog)"
    UI-->>Core: "receipt: HumanApprovalReceiptV1"
    Core->>Auth: "mintReceipt(receipt)"
    Core->>Exec: "authorizeGeneration(params, lease, receipt)"
    Exec-->>Agent: "Result (Run ID)"
```
**Sources:** [electron/capabilityCore/rpcServer.ts:65-68](), [electron/capabilityCore/dispatcher.ts:82-97](), [src/workbench/capability/capabilityApplyHandler.ts:153-157]()

---

## Headless Execution (`host.ts`)

When the Nomi desktop application is closed, the `nomiClient.mjs` transport (a Node.js script) can spawn a headless Electron process using `host.ts` [scripts/lib/nomiClient.mjs:81-108]().

*   **Process Identity:** The host process calls `app.setName(process.env.NOMI_APP_NAME)` to ensure `safeStorage` can decrypt vendor API keys using the same keychain identity as the main app [electron/capabilityCore/host.ts:17-21]().
*   **Isolation:** The host does not acquire a single-instance lock, allowing it to run as a short-lived worker [electron/capabilityCore/host.ts:7-8]().
*   **Lifecycle:** It receives a command via `--cmd` arguments, executes via the `dispatcher`, writes the result to `stdout`, and exits [electron/capabilityCore/host.ts:42-61]().

**Sources:** [electron/capabilityCore/host.ts:1-9](), [scripts/lib/nomiClient.mjs:81-146]()

---

# Page: Production Runs & Multi-Shot Landing

# Production Runs & Multi-Shot Landing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-08-23-p1-p3-evidence.md
- docs/audit/2026-08-24-video-capability-research.md
- docs/fixes/2026-09-04-agent-usage-ledger-project-revision.root-cause.json
- docs/fixes/2026-09-10-agent-draft-single-ledger.root-cause.json
- docs/fixes/2026-09-18-agent-storyboard-single-ledger.root-cause.json
- docs/fixes/2026-09-18-submission-not-dispatched.root-cause.json
- docs/fixes/2026-09-21-external-trust-level-gate-bypass.root-cause.json
- docs/fixes/2026-09-21-present-drifts-the-idempotency-key.root-cause.json
- docs/fixes/2026-09-21-run-path-parameter-compilation.root-cause.json
- docs/fixes/2026-09-22-parameter-admission-one-owner.root-cause.json
- docs/fixes/2026-10-02-paid-submit-no-blind-resend.root-cause.json
- docs/fixes/2026-10-03-switch-project-landing.root-cause.json
- docs/fixes/2026-10-06-claim-release-unsent-attempt.root-cause.json
- docs/fixes/2026-10-07-spend-card-references-one-owner.root-cause.json
- docs/lessons/rc-must-be-dispatched-on-the-release-branch.md
- docs/plan/2026-08-16-visible-media-scheduler.md
- docs/plan/2026-08-24-local-video-preview-recovery.md
- docs/plan/2026-09-04-agent-usage-ledger-rebaseline-followup.md
- docs/plan/2026-09-10-agent-draft-single-ledger.md
- docs/plan/2026-09-25-agent-run-landing-state.md
- docs/plan/2026-10-06-claim-release-unsent-attempt-direction-check.md
- docs/plan/2026-10-06-claim-release-unsent-attempt.md
- docs/plan/2026-10-07-agent-receipts-from-landing-direction-check.md
- docs/plan/2026-10-07-spend-card-references-one-owner-direction-check.md
- docs/plan/2026-10-07-spend-card-references-one-owner.md
- docs/qa/2026-09-04-pr460-scoped-coverage-receipt.md
- docs/research/2026-09-10-agent-draft-single-ledger/prior-art.md
- docs/roadmap/TODO.md
- docs/superpowers/plans/2026-08-23-contextual-video-generation-planning.md
- docs/superpowers/plans/2026-08-23-p1-p3-editable-mcp-generation.md
- docs/superpowers/plans/2026-08-23-provider-capability-degradation.md
- docs/superpowers/specs/2026-08-23-provider-capability-degradation-design.md
- electron/capabilityCore/agentPanelSpendConfirmTestUtils.ts
- electron/capabilityCore/agentPanelSpendReferences.e2e.test.ts
- electron/capabilityCore/canvasTransportProvider.ts
- electron/capabilityCore/executionContract.test.ts
- electron/capabilityCore/executionContract.ts
- electron/capabilityCore/generationPlanningParameters.test.ts
- electron/capabilityCore/generationPlanningParameters.ts
- electron/capabilityCore/generationRuntimeAdapter.test.ts
- electron/capabilityCore/generationRuntimeAdapter.ts
- electron/capabilityCore/mcpGenerationMultiShot.ts
- electron/capabilityCore/mcpGenerationParity.test.ts
- electron/capabilityCore/mcpGenerationTools.test.ts
- electron/capabilityCore/mcpGenerationTools.ts
- electron/capabilityCore/mcpGenerationVideoResolve.ts
- electron/capabilityCore/mcpMultiShotAnchorReuse.e2e.test.ts
- electron/capabilityCore/mcpMultiShotCreateEntrance.e2e.test.ts
- electron/capabilityCore/mcpSemanticGenerationConfirmation.test.ts
- electron/capabilityCore/mcpSemanticGenerationFlow.test.ts
- electron/capabilityCore/moduleManifest.test.ts
- electron/capabilityCore/moduleManifest.ts
- electron/capabilityCore/nomiMcpGenerationPlanning.test.ts
- electron/capabilityCore/parameterAdmission.class.test.ts
- electron/capabilityCore/semanticGenerationCandidate.test.ts
- electron/capabilityCore/semanticGenerationCandidate.ts
- electron/outboundDispatchEvidence.test.ts
- electron/outboundDispatchEvidence.ts
- electron/productionRun/agentDraftSingleLedger.test.ts
- electron/productionRun/canvasLandingHost.test.ts
- electron/productionRun/canvasLandingHost.ts
- electron/productionRun/canvasLandingReattach.test.ts
- electron/productionRun/legacyEditorialRecord.test.ts
- electron/productionRun/multiShotCanvasLanding.test.ts
- electron/productionRun/multiShotCanvasLanding.ts
- electron/productionRun/productionGenerationAuthorizationFlow.test.ts
- electron/productionRun/productionGenerationOperationStore.test.ts
- electron/productionRun/productionGenerationOperationStore.ts
- electron/productionRun/productionGenerationSubmission.test.ts
- electron/productionRun/productionGenerationSubmission.ts
- electron/productionRun/productionQaVerify.test.ts
- electron/productionRun/productionRunApprovalReceipt.test.ts
- electron/productionRun/productionRunApprovalReceipt.ts
- electron/productionRun/productionRunDriver.test.ts
- electron/productionRun/productionRunDriverOps.ts
- electron/productionRun/productionRunGateIdentity.ts
- electron/productionRun/productionRunIntentLog.test.ts
- electron/productionRun/productionRunIpc.test.ts
- electron/productionRun/productionRunIpc.ts
- electron/productionRun/productionRunLock.test.ts
- electron/productionRun/productionRunPaths.ts
- electron/productionRun/productionRunReducer.ts
- electron/productionRun/productionRunRepository.test.ts
- electron/productionRun/productionRunRepository.ts
- electron/productionRun/productionRunRuntimeEnvelope.test.ts
- electron/productionRun/productionRunRuntimeEnvelope.ts
- electron/productionRun/productionRunService.test.ts
- electron/productionRun/productionRunService.ts
- electron/productionRun/productionRunTestHelpers.ts
- electron/productionRun/productionRunTrustGrant.test.ts
- electron/productionRun/productionRunTrustGrant.ts
- electron/productionRun/productionRunTypes.ts
- electron/productionRun/productionTrustLevel.test.ts
- electron/productionRun/submissionNotDispatched.test.ts
- electron/productionRun/submissionOutbox.test.ts
- electron/productionRun/submissionOutbox.ts
- electron/productionRun/unknownPriceOpenGate.test.ts
- electron/productionRun/unsentAttemptClaim.matrix.test.ts
- electron/providerExplicitRejection.test.ts
- electron/shared/videoCapabilities/index.test.ts
- electron/shared/videoCapabilities/index.ts
- electron/shared/videoCapabilities/paramConstraints.test.ts
- electron/shared/videoCapabilities/paramConstraints.ts
- electron/shared/videoCapabilities/recommendation.ts
- src/workbench/ai/v4/spendCardReferences.test.ts
- src/workbench/capability/agentDraftSingleLedger.test.ts
- src/workbench/capability/multiShotCanvasLanding.test.ts
- src/workbench/capability/multiShotCanvasLanding.ts
- src/workbench/creation/storyboard/exec/storyboardFailureCopy.test.ts
- src/workbench/generationCanvas/agent/plannedNodeMeta.test.ts
- src/workbench/generationCanvas/agent/plannedNodeMeta.ts
- src/workbench/generationCanvas/nodes/DeferredNodeMedia.test.ts
- src/workbench/generationCanvas/nodes/DeferredNodeMedia.tsx
- src/workbench/generationCanvas/nodes/deferredNodeMediaQueue.ts
- src/workbench/generationCanvas/nodes/mediaPlaceholderShimmer.test.ts
- src/workbench/production/ProductionRunTaskCard.tsx
- src/workbench/production/productionRunView.test.ts
- src/workbench/production/productionRunView.ts
- src/workbench/project/projectActionIssuance.contract.test.ts
- src/workbench/project/projectCanvasReadSurface.test.ts
- src/workbench/project/projectCanvasReadSurface.ts
- tests/ux/mcp-generation-provider-degradation.e2e.mjs

</details>



This page details the implementation of production runs within Nomi, focusing on the `productionRunService`, its associated reducer and repository, the generation submission and outbox mechanisms, multi-shot batch scheduling, shot phases, and the canvas landing projection. It covers how generation requests are processed, managed, and ultimately materialized onto the canvas.

## Production Run Service, Reducer, and Repository

The core of managing production runs is handled by the `productionRunService`, `productionRunReducer`, and `productionRunRepository`.

The `productionRunService` [electron/productionRun/productionRunService.ts:94-137]() acts as the primary interface for interacting with production runs. It orchestrates various operations such as creating, updating, and querying runs. It depends on the `productionRunRepository` for persistence and other modules for specific functionalities like artifact projection, deep linking, and run control.

The `productionRunRepository` [electron/productionRun/productionRunRepository.ts:94-113]() is responsible for the durable storage and retrieval of `ProductionRun` objects. It uses a JSONL (JSON Lines) format for appending events and commands, ensuring crash recovery and data integrity. Each `ProductionRun` is stored as a series of events and snapshots. When a run is loaded, the repository reconstructs its state by replaying events from the last snapshot.

The `productionRunReducer` [electron/productionRun/productionRunReducer.ts:16-48]() is a pure function that takes a `ProductionRun` state and a `RunCommand` to produce a new `ProductionRun` state and a list of `RunEvent`s. This ensures that all state transitions are deterministic and auditable. It handles various commands related to artifacts, gates, jobs, and stages, applying changes and validating conditions like script approval [electron/productionRun/productionRunReducer.ts:106-120]() and artifact adoption [electron/productionRun/productionRunReducer.ts:92-103]().

### Production Run Data Flow

The lifecycle of a production run involves several key components:

1.  **Command Submission**: A `RunCommand` is submitted to the `productionRunService`.
2.  **Repository Execution**: The service calls `repository.execute` [electron/productionRun/productionRunRepository.ts:12-12]() with the command.
3.  **State Transition**: Inside `repository.execute`, the `productionRunReducer.applyProductionCommand` [electron/productionRun/productionRunRepository.ts:12-12]() is invoked to calculate the new run state and events.
4.  **Persistence**: The new events and an updated snapshot (if applicable) are durably appended to the run's JSONL file [electron/productionRun/productionRunRepository.ts:98-113]().
5.  **Projection**: The `productionRunService` can then project the current state of a run using `runProjection` [electron/productionRun/productionRunService.ts:49-50]() and `eventProjection` [electron/productionRun/productionRunService.ts:49-50]() for external consumption.

```mermaid
graph TD
    A[User Action / Agent Command] --> B(productionRunService.executeCommand)
    B --> C{productionRunRepository.execute}
    C --> D(productionRunReducer.applyProductionCommand)
    D -- New State & Events --> E(Append Events to JSONL)
    E --> F(Update Snapshot)
    F --> G(Return ProductionRunProjection)
    G --> H[UI / Agent]
```
Sources:
- [electron/productionRun/productionRunService.ts:94-137]()
- [electron/productionRun/productionRunRepository.ts:94-113]()
- [electron/productionRun/productionRunRepository.ts:12-12]()
- [electron/productionRun/productionRunReducer.ts:16-48]()
- [electron/productionRun/productionRunReducer.ts:106-120]()
- [electron/productionRun/productionRunReducer.ts:92-103]()
- [electron/productionRun/productionRunService.ts:49-50]()

## Generation Submission and Outbox

The generation submission process is critical for sending generation requests to external providers and managing their lifecycle.

The `ProductionGenerationSubmission` module [electron/productionRun/productionGenerationSubmission.ts:41-51]() handles the initiation, polling, and materialization of generation jobs. When a generation is to be submitted, the `start` function is called with a `GenerationSubmissionDispatchInput` [electron/productionRun/productionGenerationSubmission.ts:57-59](). This input includes an `admission` object, which is a crucial gate ensuring that the shot has been "landed" on the canvas before dispatching the request. This adheres to the "land node first, then send request" architectural principle.

The submission process involves:
1.  **Admission Check**: `assertShotAdmission` [electron/productionRun/productionGenerationSubmission.ts:36-36]() verifies that the shot is valid for dispatch.
2.  **Execution Contract**: The `ExecutionContractV1` [electron/capabilityCore/executionContract.ts:12-15]() for the generation is resolved. This contract defines the parameters and references for the generation task.
3.  **Outbox**: The `submissionOutbox` [electron/productionRun/submissionOutbox.ts:20-20]() is used to durably record the intent to submit a job. This ensures that even if Nomi crashes, the submission can be reconciled.
4.  **Provider Interaction**: The `GenerationProvider` [electron/capabilityCore/generationRuntimeAdapter.ts:9-10]() adapter sends the request to the external AI model provider.
5.  **Polling**: After submission, the system polls the provider for the job's status using `poll` [electron/productionRun/productionGenerationSubmission.ts:70-77]().
6.  **Materialization**: Once the provider completes the job, the output artifacts are materialized (downloaded and stored) using `materializeOutput` [electron/productionRun/productionGenerationSubmission.ts:144-153]().

The `submissionOutbox` [electron/productionRun/submissionOutbox.ts:20-20]() acts as a reliable queue for generation requests. It records submission intents and allows for reconciliation in case of failures or restarts. This prevents duplicate submissions and ensures that all requests are eventually processed or explicitly marked as failed.

```mermaid
graph TD
    A[Generation Request] --> B(GenerationSubmission.start)
    B --> C{assertShotAdmission}
    C -- Valid --> D(Resolve ExecutionContract)
    D --> E(submissionOutbox.recordIntent)
    E --> F(GenerationProvider.submit)
    F -- Provider Accepted --> G(GenerationSubmission.poll)
    G -- Job Complete --> H(GenerationSubmission.materializeOutput)
    H -- Artifacts Stored --> I[Production Run Updated]
    C -- Invalid --> J[Error: Shot Not Admitted]
```
Sources:
- [electron/productionRun/productionGenerationSubmission.ts:41-51]()
- [electron/productionRun/productionGenerationSubmission.ts:57-59]()
- [electron/productionRun/productionGenerationSubmission.ts:36-36]()
- [electron/capabilityCore/executionContract.ts:12-15]()
- [electron/productionRun/submissionOutbox.ts:20-20]()
- [electron/capabilityCore/generationRuntimeAdapter.ts:9-10]()
- [electron/productionRun/productionGenerationSubmission.ts:70-77]()
- [electron/productionRun/productionGenerationSubmission.ts:144-153]()

## Multi-Shot Batch Scheduler

Nomi supports multi-shot generation, allowing users to plan and execute batches of shots. The `mcpGenerationMultiShot` module [electron/capabilityCore/mcpGenerationMultiShot.ts:8-16]() is central to this functionality. It handles the creation of draft shots from client plans or script text, and compiles them into individual sub-contracts during the "seal" phase.

Key aspects of multi-shot batch scheduling:

*   **Draft Shot Creation**: `GenerationOperationDraftShot` [electron/capabilityCore/mcpGenerationMultiShot.ts:38-49]() represents a single shot within a multi-shot plan. It includes the `shotId`, `role` (e.g., "anchor", "shot"), `included` status, a human-readable `title`, and the `PlanCandidate` [electron/capabilityCore/executionContract.ts:12-15]() for the shot.
*   **Sealing**: During the `gate_request` phase, draft shots are compiled into `SealedMultiShotEntry` [electron/capabilityCore/mcpGenerationMultiShot.ts:52-60]() objects. Each sealed entry contains the `ExecutionContractV1` [electron/capabilityCore/executionContract.ts:12-15]() for its shot, and a `planHash` [electron/capabilityCore/mcpGenerationMultiShot.ts:71-71]() is generated to freeze the entire batch.
*   **Shot Pricing**: `shotPrices` [electron/capabilityCore/mcpGenerationMultiShot.ts:72-76]() are derived for each shot, which drives the reducer's hard cap during the sealing process. This ensures budget adherence for multi-shot batches.
*   **Batch Scheduling**: The `kickBatchSchedulerForRun` [electron/productionRun/productionRunService.ts:32-32]() function is responsible for initiating the batch processing of shots within a production run. This scheduler manages the concurrent submission and processing of multiple shots, respecting provider limits and user-defined policies.

```mermaid
graph TD
    A[Storyboard Plan / Script Text] --> B(mcpGenerationMultiShot.createDraftShots)
    B -- GenerationOperationDraftShot[] --> C(GenerationPlanningHandler.gate_request)
    C --> D(Compile to ExecutionContractV1)
    D -- SealedMultiShotEntry[] & planHash & shotPrices --> E(productionRunReducer.applyGenerationSeal)
    E --> F(kickBatchSchedulerForRun)
    F --> G[Batch Processing of Shots]
```
Sources:
- [electron/capabilityCore/mcpGenerationMultiShot.ts:8-16]()
- [electron/capabilityCore/mcpGenerationMultiShot.ts:38-49]()
- [electron/capabilityCore/executionContract.ts:12-15]()
- [electron/capabilityCore/mcpGenerationMultiShot.ts:52-60]()
- [electron/capabilityCore/mcpGenerationMultiShot.ts:71-71]()
- [electron/capabilityCore/mcpGenerationMultiShot.ts:72-76]()
- [electron/productionRun/productionRunService.ts:32-32]()

## Shot Phases and Claims

Each shot within a production run progresses through various phases, and its status is tracked meticulously. The `ProductionJobStatus` [electron/productionRun/productionRunTypes.ts:99-119]() enum defines the possible states of a generation job, from `planned` to `adopted` or `cancelled`.

Key phases and concepts:

*   **Trust Levels**: `TrustLevel` [electron/productionRun/productionRunTypes.ts:16-16]() (e.g., `key_confirm`, `budget_only`, `confirm_all`) dictates the level of user intervention required at different gates (e.g., creative gate, rough cut gate). The `trustLevelOf` [electron/productionRun/productionRunTypes.ts:28-29]() function normalizes these levels.
*   **Gates**: Production runs incorporate various "gates" (`ProductionGate` [electron/productionRun/productionRunTypes.ts:11-12]()) that require approval before proceeding. These can be for creative direction, budget, or technical validation. The `isShotGate` [electron/productionRun/productionRunService.ts:18-18]() and `isSpendGate` [electron/productionRun/productionRunService.ts:18-18]() functions identify these gates.
*   **Claims**: The `ProductionContract` [electron/productionRun/productionRunTypes.ts:131-142]() includes `claims` which are assertions about the generated output, backed by `evidence`. This provides a structured way to define and verify the expected characteristics of a shot.
*   **Shot Claim Decision**: The `decideShotClaim` [electron/productionRun/productionRunReducer.ts:3-3]() function is used to evaluate whether a shot meets its defined claims, often as part of a review process.
*   **Job Status Transitions**: The `transitionJob` [electron/productionRun/productionRunReducer.ts:2-2]() and `transitionRun` [electron/productionRun/productionRunReducer.ts:2-2]() functions in the reducer manage the state changes of individual jobs and the overall run, respectively.

```mermaid
stateDiagram
    direction LR
    Planned: "Planned"
    AuthorizationRequired: "Authorization Required"
    Authorized: "Authorized"
    SubmitIntentPersisted: "Submit Intent Persisted"
    Submitting: "Submitting"
    ProviderAccepted: "Provider Accepted"
    Polling: "Polling"
    RetryWait: "Retry Wait"
    Downloading: "Downloading"
    ValidatingTechnical: "Validating Technical"
    ValidatingContent: "Validating Content"
    Ready: "Ready"
    Adopted: "Adopted"
    SubmissionUnknown: "Submission Unknown"
    Reconciling: "Reconciling"
    NeedsAttention: "Needs Attention"
    CancelRequested: "Cancel Requested"
    CancelledRemote: "Cancelled Remote"
    Detached: "Detached"
    TooLate: "Too Late"

    Planned --> AuthorizationRequired: "Requires Approval"
    AuthorizationRequired --> Authorized: "Approved"
    Authorized --> SubmitIntentPersisted: "Intent Recorded"
    SubmitIntentPersisted --> Submitting: "Dispatching"
    Submitting --> ProviderAccepted: "Provider Confirmed"
    ProviderAccepted --> Polling: "Waiting for Result"
    Polling --> Downloading: "Result Available"
    Downloading --> ValidatingTechnical: "Download Complete"
    ValidatingTechnical --> ValidatingContent: "Technical Validated"
    ValidatingContent --> Ready: "Content Validated"
    Ready --> Adopted: "User Adopts"

    Polling --> RetryWait: "Temporary Failure"
    RetryWait --> Polling: "Retry"
    Polling --> NeedsAttention: "Persistent Failure"
    Submitting --> SubmissionUnknown: "Receipt Lost"
    SubmissionUnknown --> Reconciling: "Reconcile"
    Reconciling --> Ready: "Found Result"
    Reconciling --> NeedsAttention: "Cannot Reconcile"

    AnyState --> CancelRequested: "User Cancels"
    CancelRequested --> CancelledRemote: "Provider Confirmed Cancel"
    CancelRequested --> Detached: "Provider Cannot Cancel"
    AnyState --> TooLate: "Expired"
```
Sources:
- [electron/productionRun/productionRunTypes.ts:99-119]()
- [electron/productionRun/productionRunTypes.ts:16-16]()
- [electron/productionRun/productionRunTypes.ts:28-29]()
- [electron/productionRun/productionRunTypes.ts:11-12]()
- [electron/productionRun/productionRunService.ts:18-18]()
- [electron/productionRun/productionRunTypes.ts:131-142]()
- [electron/productionRun/productionRunReducer.ts:3-3]()
- [electron/productionRun/productionRunReducer.ts:2-2]()

## Canvas Landing Host and Single-Ledger Canvas Landing Projection

The `canvasLandingHost` [electron/productionRun/canvasLandingHost.ts:1-1]() is responsible for materializing generated shots onto the Nomi canvas. This involves creating or updating nodes on the canvas to represent the generated artifacts.

The `multiShotCanvasLanding` module [electron/productionRun/multiShotCanvasLanding.ts:1-1]() specifically handles the landing of multiple shots from a production run onto the canvas. It ensures that each generated shot is correctly represented as a canvas node, maintaining the relationship between the production run and the visual workspace.

Key aspects:

*   **Single-Ledger Principle**: The `agentDraftSingleLedger.test.ts` [electron/productionRun/agentDraftSingleLedger.test.ts:1-1]() and `storyboard-single-ledger.root-cause.json` [docs/fixes/2026-09-18-agent-storyboard-single-ledger.root-cause.json:1-1]() files highlight the "single ledger" principle. This means that the `ProductionRun` itself is the authoritative source of truth for all generation-related data. The canvas projection is a derived view, not an independent source of truth.
*   **Landing Process**: When a shot is ready to be landed, the `bindShotNodes` [electron/productionRun/productionRunReducer.ts:6-6]() function is called. This function creates or updates canvas nodes based on the generated artifacts and their metadata. Conversely, `detachShotNodes` [electron/productionRun/productionRunReducer.ts:6-6]() removes nodes from the canvas.
*   **Canvas Landing Projection**: The `canvasLandingHost` provides a projection of the production run's state onto the canvas, allowing users to visualize and interact with the generated content directly within the visual editor. This projection is read-only and reflects the current state of the `ProductionRun`.

```mermaid
graph TD
    A[Production Run] --> B(Generated Artifacts)
    B --> C(canvasLandingHost.landShots)
    C --> D(multiShotCanvasLanding.bindShotNodes)
    D --> E[Canvas Nodes Created/Updated]
    E -- Visual Representation --> F[Nomi Canvas]
```
Sources:
- [electron/productionRun/canvasLandingHost.ts:1-1]()
- [electron/productionRun/multiShotCanvasLanding.ts:1-1]()
- [electron/productionRun/agentDraftSingleLedger.test.ts:1-1]()
- [docs/fixes/2026-09-18-agent-storyboard-single-ledger.root-cause.json:1-1]()
- [electron/productionRun/productionRunReducer.ts:6-6]()

---

# Page: Model Catalog & Vendor Integration

# Model Catalog & Vendor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-18-src-ui-symptom-cluster-review.md
- docs/design/mockups/2026-06-07-apimart-onboarding-card.html
- docs/fixes/2026-09-02-vendor-honest-axes-followup.root-cause.json
- docs/fixes/2026-09-18-vendor-upsert-drops-fields.root-cause.json
- docs/fixes/2026-09-28-channel-model-identity-merge.root-cause.json
- docs/handoff/2026-06-16-seedance-apimart-complete.md
- docs/plan/2026-06-16-kie-seedance-variant-migration.md
- docs/plan/2026-06-16-seedance-apimart-completeness.md
- docs/plan/2026-06-30-agnes-ai-onboarding.md
- docs/plan/2026-09-18-vendor-upsert-completeness.md
- docs/research/2026-09-18-record-rebuild-completeness/prior-art.md
- electron/catalog/apimartImages.ts
- electron/catalog/apimartVideos.ts
- electron/catalog/archetypeIdentifiers.generated.ts
- electron/catalog/archetypeIdentity.test.ts
- electron/catalog/archetypeIdentity.ts
- electron/catalog/archetypeModes.generated.ts
- electron/catalog/archetypeWireDefaults.generated.ts
- electron/catalog/archetypeWireDefaults.image.generated.ts
- electron/catalog/archetypeWireDefaults.video.generated.ts
- electron/catalog/catalogMigrations.ts
- electron/catalog/catalogStore.ts
- electron/catalog/catalogVersion.json
- electron/catalog/credentialBindingWriteDoor.test.ts
- electron/catalog/credentialConfigFields.test.ts
- electron/catalog/credentialConfigFields.ts
- electron/catalog/customConfigSecrets.test.ts
- electron/catalog/customConfigStore.ts
- electron/catalog/kieImages2026.test.ts
- electron/catalog/kieImages2026.ts
- electron/catalog/kieSeedance.test.ts
- electron/catalog/kieSeedance.ts
- electron/catalog/nativeWireProfiles.ts
- electron/catalog/reachGuardConsistency.test.ts
- electron/catalog/reachNoOverNarrow.test.ts
- electron/catalog/referenceReachability.test.ts
- electron/catalog/referenceReachability.ts
- electron/catalog/runwayOfficial.ts
- electron/catalog/runwayRatio.ts
- electron/catalog/seedBuiltins.test.ts
- electron/catalog/seedBuiltins.ts
- electron/catalog/seedModelIdentity.ts
- electron/catalog/seededModelIdentity.test.ts
- electron/catalog/upsertDraft.ts
- electron/catalog/vendorDocAuditWire.test.ts
- electron/catalog/vendorFieldLossRepair.test.ts
- electron/catalog/vendorFieldLossRepair.ts
- electron/catalog/vendorUpsertFieldPreservation.test.ts
- electron/shared/modelArchetypes/nanoBanana.ts
- electron/shared/modelArchetypes/runwayNativeImage.ts
- electron/shared/vendorFieldLossNotice.ts
- electron/shared/videoCapabilities/registry.ts
- scripts/check-platform-archetypes.mjs
- scripts/platform-archetypes-baseline.json
- src/api/desktopClient.ts
- src/assets/vendor-logos/doubao.png
- src/assets/vendor-logos/modelscope.png
- src/assets/vendor-logos/volcengine.png
- src/config/knownVendors.test.ts
- src/config/knownVendors.ts
- src/config/modelIdentity.channelMerge.test.ts
- src/design/decisionBar.tsx
- src/i18n/locales/modelDisplayText.ts
- src/i18n/modelDisplayTextExpansion.test.ts
- src/ui/onboarding/CustomVendorCard.tsx
- src/ui/onboarding/CustomVendorManage.tsx
- src/ui/onboarding/FoldableModelCard.tsx
- src/ui/onboarding/VendorBaseUrlField.tsx
- src/ui/onboarding/VendorFieldLossNotice.tsx
- src/ui/onboarding/VendorOnboardCard.tsx
- src/ui/onboarding/catalogReadFailureIsVisible.test.ts
- src/ui/onboarding/useOnboardingDrawerCatalog.ts
- src/ui/onboarding/vendorDeleteAction.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.test.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.test.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.ts
- tests/ux/volcengine-speech-credential.walk.mjs

</details>



The **Model Catalog** is Nomi's centralized system that defines and manages AI model capabilities, vendor integrations, and how user-facing abstractions connect to concrete API requests. It effectively bridges the high-level **natural language space** (what users see and configure) with the low-level **code entity space** (vendor-specific HTTP operations), enabling consistent workflows across multiple vendors.

This page provides a high-level overview of the model catalog system, covering archetypes, vendors, mappings, and the seeding/reconciliation pipeline. Detailed technical information is available in the child pages linked below.

---

## System Architecture Overview

The catalog system can be conceptually divided into three layers:

| Natural Language Concept | Code Entity / Symbol | Description |
|-------------------------|---------------------|-------------|
| **Model Archetype**     | `ModelArchetype` ([electron/shared/modelArchetypes/types.ts:17-67]()) | Defines model capabilities, modes, slots, and parameter controls independent of any vendor. |
| **Vendor**              | `Vendor` ([electron/catalog/types.ts:122-142]()) | Specifies vendor credentials, base URL, authentication method, and other transport details. |
| **Mapping**             | `Mapping` ([electron/catalog/types.ts:205-223]()) | Connects a `taskKind` (capability) to one or more HTTP operation templates for specific vendors. |
| **Variant**             | `ModelArchetypeVariant` ([electron/shared/modelArchetypes/types.ts:117-134]()) | Represents specialized subtypes of archetypes (e.g. "Standard" vs. "Fast") with parameter overrides. |

The system maintains a **catalog store** with all known vendors, models, and mappings, continually synchronized against builtin curated seeds and user onboarding actions.

### Architecture Diagram: Bridging Natural Language Space to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (UI/Logic)"
        UserSelect["User selects model & mode"] --> Archetype["ModelArchetype (e.g., seedance-2)"]
        Archetype --> Mode["Archetype Mode (e.g., first-frame)"]
        Archetype --> Variant["Variant (e.g., fast)"]
    end

    subgraph "Archetype Resolution"
        ResolveArchetype["resolveArchetypeForModel()"] -- Matches modelKey patterns --> Archetype
        VariantSpec["specializeArchetypeForVariant()"] -- Applies paramOverrides --> SpecializedArchetype["Specialized Archetype"]
    end

    subgraph "Catalog Store & Mappings"
        CatalogStore["catalogStore: CatalogState"] --- VendorList["Vendors list"]
        CatalogStore --- ModelsList["Models list"]
        CatalogStore --- MappingsList["Mappings list"]

        VendorSelect["Select vendor for model"] --- MappingsList
        MappingsList -- Provides HttpOperation templates --> HttpRequest["HttpOperation template (e.g. POST /api/v1/jobs/createTask)"]
    end

    subgraph "Transmission to Vendor API"
        HttpRequest --> VendorApi["Vendor API (e.g., Kie.ai)"]
    end

    UserSelect -.-> ResolveArchetype
    SpecializedArchetype -.-> HttpRequest
    VendorList -.-> VendorSelect
```

**Sources:**  
- Archetypes: [electron/shared/modelArchetypes/types.ts:17-67](), [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:1-162]()  
- Vendors & Mappings: [electron/catalog/types.ts:122-142](), [electron/catalog/types.ts:205-223]()  
- Builtin seeding & reconciliation: [electron/catalog/seedBuiltins.ts:1-130](), [electron/catalog/catalogStore.ts:1-145]()

---

## 6.1 Model Archetypes

Model Archetypes define the core capabilities and parameterization of AI models independent of vendors. Each archetype includes:

- **Modes**: Different generation or input modes for a model (e.g., Text-to-Video, First Frame, or Full Reference in Seedance) that influence UI controls and API payload structure.
- **Slots**: Named input references such as frames or reference images/videos.
- **Variant Axis**: Defines model variants (e.g. Standard, Fast) with parameter or identifier overrides, allowing multiple variants of an archetype to coexist and be selected dynamically.
- **Parameter Controls**: UI controls for parameters like resolution, seed, CFG strength, mapped from archetype specs.

Archetypes serve as the stable "binding contracts" that guarantee consistent UI and internal behavior even as vendors and specific API implementations evolve.

For detailed registry, slot types, and specialization logic, see [Model Archetypes](#6.1).

**Sources:**  
- Archetypes types and logic: [electron/shared/modelArchetypes/types.ts:17-67](), [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:1-162](), [electron/shared/modelArchetypes/index.ts:80-100]()

---

## 6.2 Catalog Store & Builtin Seeding

The `catalogStore` is the local persistence and reconciliation engine that holds:

- Vendors list (with credentials, enabled flags, base URLs)
- Models list (linked to vendors, with archetypes and labels)
- Mappings list (HTTP operation templates mapping task kinds to vendor APIs)

It supports migrations, versioning, and syncing with builtin curated seeds such as Seedance, MiniMax, Apimart, and others.

Key features:

- **Idempotent Seeding**: `applyBuiltinSeeds` is a pure function injecting curated models, mappings, and vendors whenever the app starts, skipping user-modified entries and recovering from drift automatically.
- **Reconciliation**: Functions like `reconcileModels` and `reconcileMappings` detect upstream code changes and patch the user's catalog safely.
- **Read Caching & Migration**: Smart caching and migration logic avoids unnecessary reads/writes and maintains backward compatibility.
- **Field Preservation**: Vendor data updates preserve user edits to fields like `baseUrlHint` or `enabled` flags.

The store provides lookup APIs and manages state for all dependent systems.

For full implementation and migration details, see [Catalog Store & Builtin Seeding](#6.2).

**Sources:**  
- Store and seeding: [electron/catalog/catalogStore.ts:1-145](), [electron/catalog/seedBuiltins.ts:1-130](), [electron/catalog/seedBuiltins.test.ts:1-119]()

---

## 6.3 Vendor Implementations & Request Pipeline

Each integrated vendor defines concrete request mappings and transport logic, translating Nomi's abstract `taskKind` and parameters into HTTP requests.

Highlights of vendor integrations include:

- **Kie**: Supports multiple video and image models (Seedance, HappyHorse, Kling) using nested JSON bodies and multi-step task lifecycle [electron/catalog/kieSeedance.ts:40-69]().

- **Apimart**: Aggregator platform providing flat JSON request bodies for images, videos, and audio tasks. Multiple mappings cover standard video generation and variant merges [electron/catalog/apimartVideos.ts:1-135]().

- **Volcengine**: ByteDance-backed service supporting Seedream and Seedance with multi-part credential handling (including separate Speech product credentials), specialized API endpoint templates, and vendor-specific quirks [src/config/knownVendors.ts:94-126]().

- **ComfyUI, ModelScope, Dreamina, RunningHub**: Other supported vendors each with per-vendor catalog files defining mappings, operations, and authentication.

The vendor layer includes components like:

- `HttpOperation` templates specifying method, path, headers, and body
- `buildHttpRequest` functions rendering requests at runtime with slot and parameter substitution
- Single-exit paid request handling (`requestVendor`)
- Hardened fetch policies enforcing outbound restrictions

For full details and per-vendor specifics, see the dedicated [Vendor Implementations & Request Pipeline](#6.3).

**Sources:**  
- Kie & apimart mappings: [electron/catalog/kieSeedance.ts:40-69](), [electron/catalog/apimartVideos.ts:1-135]()  
- Vendor credentials & config: [src/config/knownVendors.ts:50-126]()  
- Seed builtins vendor seeds: [electron/catalog/seedBuiltins.ts:16-74]()

---

## 6.4 Model Onboarding & Certification

The onboarding system enables users to add new vendors and manage API keys with a unified, vendor-agnostic UI. It derives UI components dynamically from:

- The `KNOWN_VENDORS` registry holding presentation metadata like logos and promo URLs
- The `catalogStore` reflecting current vendor state, API key status, and available models
- Credential field schemes supporting single or multi-field inputs with customizable join logic (e.g., Volcengine speech needing App ID + Access Token fields joined by colon)
- Connection state detection and live validation probes

### Onboarding UI Structure

```mermaid
graph TD
    subgraph OnboardingUI
        O["OnboardingDrawer"]
        AV["Available Vendors Group"]
        CV["Connected Vendors Section"]
        VOC["VendorOnboardCard"]
        FMC["FoldableModelCard"]
        MCG["ModelChipGroups"]

        O --> AV
        O --> CV
        AV --> VOC
        CV --> VOC
        VOC --> FMC
        VOC --> MCG
    end

    subgraph DataSources
        KV["KNOWN_VENDORS registry"]
        CS["catalogStore"]
        DB["DesktopBridge IPC"]

        KV -- Provides logos, labels --> VOC
        CS -- Provides models, API keys --> O
        DB -- IPC calls for upsert, health checks --> VOC
    end
```

The UI cleanly separates connected vendors (with API keys) from available ones, allows in-place key entry and edits, and displays capability badges per vendor. Connections trigger background credential verification, and onboarding cards prompt for missing or incomplete credentials.

For in-depth onboarding flows, credential validation, and AI-assisted integration dispatch, see [Model Onboarding & Certification](#6.4).

**Sources:**  
- Onboarding components: [src/ui/onboarding/VendorOnboardCard.tsx:1-182](), [src/ui/onboarding/OnboardingDrawer.tsx:40-160]()  
- Known vendor metadata: [src/config/knownVendors.ts:1-154]()

---

# Summary

This model catalog subsystem enables Nomi to:

- Represent model capabilities abstractly with archetypes, variants, and parameter controls
- Manage a persistent, reconciled store of models, vendors, and mappings with builtin curated seeds
- Translate user-facing tasks into precise HTTP operations per vendor integration
- Provide a dynamic, vendor-agnostic onboarding UI with multi-part credential support

For detailed technical specifics, please visit the child pages:

- [Model Archetypes](#6.1)  
- [Catalog Store & Builtin Seeding](#6.2)  
- [Vendor Implementations & Request Pipeline](#6.3)  
- [Model Onboarding & Certification](#6.4)  

---

*Page 6 of the Nomi Documentation Wiki*

# END

---

# Page: Model Archetypes

# Model Archetypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-02-vendor-honest-axes-followup.root-cause.json
- docs/fixes/2026-09-28-channel-model-identity-merge.root-cause.json
- docs/handoff/2026-06-16-seedance-apimart-complete.md
- docs/lessons/unwired-walks-rot-as-a-batch.md
- docs/plan/2026-06-16-kie-seedance-variant-migration.md
- docs/plan/2026-06-16-seedance-apimart-completeness.md
- docs/plan/2026-09-06-canvas-frame-tool.md
- electron/catalog/apimartImages.ts
- electron/catalog/apimartVideos.ts
- electron/catalog/archetypeIdentifiers.generated.ts
- electron/catalog/archetypeIdentity.test.ts
- electron/catalog/archetypeIdentity.ts
- electron/catalog/archetypeModes.generated.ts
- electron/catalog/archetypeWireDefaults.generated.ts
- electron/catalog/archetypeWireDefaults.image.generated.ts
- electron/catalog/archetypeWireDefaults.video.generated.ts
- electron/catalog/kieImages2026.test.ts
- electron/catalog/kieImages2026.ts
- electron/catalog/kieSeedance.test.ts
- electron/catalog/kieSeedance.ts
- electron/catalog/nativeWireProfiles.ts
- electron/catalog/reachGuardConsistency.test.ts
- electron/catalog/reachNoOverNarrow.test.ts
- electron/catalog/referenceReachability.test.ts
- electron/catalog/referenceReachability.ts
- electron/catalog/runwayOfficial.ts
- electron/catalog/runwayRatio.ts
- electron/catalog/seedBuiltins.test.ts
- electron/catalog/seedBuiltins.ts
- electron/catalog/seedModelIdentity.ts
- electron/catalog/seededModelIdentity.test.ts
- electron/catalog/vendorDocAuditWire.test.ts
- electron/shared/modelArchetypes/nanoBanana.ts
- electron/shared/modelArchetypes/runwayNativeImage.ts
- electron/shared/videoCapabilities/registry.ts
- scripts/check-platform-archetypes.mjs
- scripts/platform-archetypes-baseline.json
- src/config/modelIdentity.channelMerge.test.ts
- src/i18n/locales/modelDisplayText.ts
- src/i18n/modelDisplayTextExpansion.test.ts
- src/workbench/assets/AssetMentionChip.tsx
- src/workbench/assets/AssetMentionNode.tsx
- src/workbench/assets/AssetMentionSuggestion.ts
- src/workbench/assets/AssetMentionSuggestionList.tsx
- src/workbench/assets/AssetPicker.tsx
- src/workbench/assets/AssetReference.tsx
- src/workbench/assets/AssetTile.test.ts
- src/workbench/assets/AssetTile.tsx
- src/workbench/assets/PromptEditor.tsx
- src/workbench/assets/assetPickerUpload.test.ts
- src/workbench/assets/assetPickerUpload.ts
- src/workbench/assets/assetTypes.test.ts
- src/workbench/assets/assetTypes.ts
- src/workbench/assets/promptEditorContent.test.ts
- src/workbench/assets/promptEditorContent.ts
- src/workbench/assets/promptEditorSkeleton.ts
- src/workbench/assets/promptMentions.test.ts
- src/workbench/assets/promptMentions.ts
- src/workbench/assets/useAssetPool.ts
- src/workbench/creation/storyboard/StoryboardHoverPreview.tsx
- src/workbench/creation/storyboard/shotRow/PromptSkeletonSegments.test.ts
- src/workbench/creation/storyboard/shotRow/PromptSkeletonSegments.tsx
- src/workbench/generationCanvas/model/canvasReferenceConnection.mention.test.ts
- src/workbench/generationCanvas/model/canvasReferenceConnection.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.test.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.test.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.ts
- src/workbench/generationCanvas/nodes/mentionCandidates.test.ts
- src/workbench/generationCanvas/nodes/mentionCandidates.ts
- src/workbench/generationCanvas/nodes/useNodeMentionSource.ts
- src/workbench/generationCanvas/reactFlow/selectionToolbarPlacement.test.ts
- src/workbench/generationCanvas/reactFlow/selectionToolbarPlacement.ts
- src/workbench/generationCanvas/store/canvasNodeProjection.test.ts
- src/workbench/generationCanvas/store/canvasNodeProjection.ts
- src/workbench/preview/TimelineTransitionLayer.tsx
- tests/ux/archetype-modebar.e2e.mjs
- tests/ux/canvas-frame-real-task.walk.mjs
- tests/ux/mention-scope.walk.mjs
- tests/ux/storyboard-strategy-no-model.walk.mjs
- tests/ux/storyboard-strategy-resolve.walk.mjs
- tests/ux/storyboard-table-phasec.walk.mjs

</details>



Model Archetypes provide a curated, **vendor-agnostic** description of AI models. While the Model Catalog handles transmission (URLs, authentication, and request shapes), Archetypes define the "soul" of a model: its available generation modes, reference slots (images, videos, audio), and scalar parameter controls (resolution, duration, etc.).

This abstraction ensures that regardless of whether a model like `Seedance 2.0` is accessed via Kie, Apimart, or a custom proxy, the UI remains consistent and the features (like "First/Last Frame" or "Character Reference") are correctly exposed [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:17-28]().

## Core Registry and Resolution

The system centers around the `MODEL_ARCHETYPES` registry. Every supported model family (e.g., Seedance, Kling, Sora) is registered here.

### Resolution Pipeline
When the UI needs to render a node, it resolves the archetype for a model using the following priority [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:26-28]():
1.  **Explicit ID**: Matches `meta.archetypeId` (used for seeded models).
2.  **Identifier Patterns**: Matches `modelKey` or `modelAlias` against `identifierPatterns` defined in the archetype (e.g., `bytedance/seedance-2` matches the Seedance archetype) [electron/catalog/archetypeIdentifiers.generated.ts:4-15]().
3.  **Vendor Specialization**: Once a base archetype is found, it is specialized for the specific vendor (e.g., swapping parameter enums if Apimart supports different resolutions than Kie) [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:26-28]().

### Archetype to Code Entity Mapping
This diagram shows how natural language model concepts map to specific code structures in the registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Seedance 2.0 Model'"]
        B["'First/Last Frame Mode'"]
        C["'Character Reference Slots'"]
        D["'Fast/Pro Variants'"]
    end

    subgraph "Code Entity Space (electron/shared/modelArchetypes.ts)"
        A1["ModelArchetype"]
        B1["ArchetypeMode"]
        C1["ArchetypeReferenceSlot"]
        D1["ModelArchetypeVariant"]
    end

    A -- "Defined by" --> A1
    B -- "Stored in .modes" --> B1
    C -- "Stored in mode.slots" --> C1
    D -- "Stored in .variants" --> D1

    subgraph "Implementation (electron/shared/modelArchetypes/seedance.ts)"
        S1["SEEDANCE_2_ARCHETYPE"]
    end

    A1 -- "Instantiated as" --> S1
```
Sources: [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:17-28](), [electron/catalog/archetypeIdentifiers.generated.ts:4-15](), [electron/shared/modelArchetypes/seedance.ts:81-101]()

## Archetype Components

### 1. ArchetypeMode & ArchetypeIntent
A mode represents a specific way to use a model. Each mode is tagged with an `ArchetypeIntent` (e.g., `single`, `firstlast`, `character`), which dictates the UI layout and labels. The `ArchetypeMode` structure defines the available slots and parameters for that mode [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:17-28]().

| Property | Description |
| :--- | :--- |
| `id` | Unique identifier for the mode (e.g., "t2v", "first", "omni"). |
| `label` | Display name for the mode (e.g., "Text-to-Video", "First Frame"). |
| `hint` | Short description of the mode's functionality. |
| `slots` | Array of `ArchetypeReferenceSlot` objects, defining media inputs. |
| `params` | Array of `ModelParameterControl` objects, defining scalar parameters. |
| `fixedParams` | Parameters that are always set to a specific value for this mode. |
| `combineSlotsInto` | Specifies how multiple reference slots should be combined into a single wire parameter (e.g., `image_with_roles` for first/last frame). |
| `transportTaskKind` | The underlying task kind (e.g., `text_to_video`, `image_to_video`) that this mode maps to for the backend. |

Sources: [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:17-28](), [electron/catalog/archetypeModes.generated.ts:3-11]()

### 2. Reference Slots
Slots define the media inputs a model can accept. The `ArchetypeReferenceSlotKind` identifies the type of media:
*   `first_frame` / `last_frame`: Single image anchors, mapped to `firstFrameUrl` and `lastFrameUrl` in the node's meta [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:52-56]().
*   `image_ref`: Multiple images, often used for `characterIndexed` roles (Prompt ①②③) [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:68-73]().
*   `video_ref` / `audio_ref`: Video or audio context [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:68-73]().

The UI layer uses `archetypeModeSlots` and `archetypeModeArraySlots` to derive the `ImageUrlSlot` and `ArchetypeArraySlot` types for rendering [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:136-162]().

### 3. Variant Axis
Variants handle models that share the same capability but use different underlying model strings or have parameter constraints (e.g., `Seedance-Standard` vs `Seedance-Fast`).
*   **Model Key Swapping**: The `variant.modelKey` overrides the base catalog key during request construction [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:108-124]().
*   **Parameter Narrowing**: A `paramOverrides` function can strip options (e.g., removing `4K` from the `Fast` variant) [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:108-124]().
The `archetypeVariantChoices` function provides options for the variant selection UI [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:129-133]().

## Data Flow: From Archetype to API Request

The Archetype acts as a template. The `generationNodeExecutor` uses the archetype's metadata to project UI state into the final request body.

```mermaid
sequenceDiagram
    participant UI as "Canvas Node UI"
    participant AM as "ArchetypeMeta (Renderer)"
    participant RT as "RequestPipeline (Main)"
    participant API as "Vendor API"

    UI->>AM: "User selects mode 'firstlast'"
    AM->>UI: "Render 'First Frame' and 'Last Frame' slots"
    UI->>AM: "User sets firstFrameUrl, lastFrameUrl, and scalar params"
    AM->>AM: "currentArchetypeMode(archetype, node.meta)"
    AM->>AM: "buildArchetypeInputParams(node.meta, archetype)"
    Note over AM: "Combines scalar params +<br/>resolves slot URLs (e.g., first_frame_url, last_frame_url)"
    AM->>RT: "archetypeInputParams (canonical snake_case)"
    RT->>RT: "selectTaskMapping(vendor, taskKind, modelKey)"
    RT->>RT: "Apply mapping.create.body template"
    Note over RT: "Maps canonical params to vendor-specific<br/>wire parameters (e.g., 'first_frame_image' for Hailuo)"
    RT->>API: "POST /v1/videos/generations { model: '...', prompt: '...', first_frame_image: '...' }"
```
Sources: [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:138-147](), [electron/catalog/apimartVideos.ts:28-37](), [electron/catalog/apimartVideos.ts:50-68](), [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:139-147]()

## Key Archetype Implementations

### Seedance 2.0 (Kie & Apimart)
The Seedance archetype is a complex example, supporting multiple modes and variants. For instance, Seedance 2.0 has four modes: "Text-to-Video", "First Frame", "First/Last Frame", and "Omni Reference" [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:31-39]().
*   **First Frame**: Uses a single `first_frame` slot [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:53-56]().
*   **First/Last Frame**: Uses `first_frame` and `last_frame` slots [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:57-62]().
*   **Omni (Full Reference)**: Supports multiple `image_ref`, `video_ref`, and `audio_ref` slots, allowing up to 9 images, 3 videos, and 3 audio files [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:31-39]().

The `archetypeMeta.ts` module handles the UI-side logic for mode switching, ensuring that reference slots appear and disappear correctly, and that parameter values are clamped to valid ranges for the active mode [src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts:92-136]().

### Kling 3.0
Kling 3.0 shares the core video generation structure but uses specific vendor parameters like `mode` (Quality/Performance) and `negative_prompt` [electron/catalog/apimartVideos.ts:130-134]().

### GPT-Image-2
A specialized image archetype that supports both `text_to_image` and `image_edit` intents, mapping to different `transportTaskKind` buckets depending on the active mode [electron/catalog/archetypeModes.generated.ts:300-307]().

## Specialization and Reconciliation

### `specializeArchetypeForVariant`
This function is crucial for handling model variants. It takes a base `ModelArchetype` and a `ModelArchetypeVariant` and returns a new `ModelArchetype` with the variant's specific overrides applied. This includes changing the `modelKey` and applying `paramOverrides` to adjust parameter options [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:26-28]().

### `applyBuiltinSeeds`
Built-in models are "seeded" into the catalog during application startup. This process ensures that the `archetypeId` is correctly associated with the `modelKey` in the database, enabling the UI to immediately recognize the model's capabilities upon first run [electron/catalog/seedBuiltins.ts:1-11](). The seeding process is idempotent and handles existing user configurations, only updating code-owned fields [electron/catalog/seedBuiltins.ts:2-6]().

### Generated Archetype Identifiers, Modes, and Wire Defaults
To bridge the gap between the renderer's detailed archetype definitions and the main process's need for quick lookups and default values, several files are auto-generated:
*   `archetypeIdentifiers.generated.ts`: Maps various `modelKey` patterns to a canonical `archetypeId` [electron/catalog/archetypeIdentifiers.generated.ts:3-481]().
*   `archetypeModes.generated.ts`: Provides a manifest of `archetypeId` to `defaultModeId` and a mapping of `modeId` to `transportTaskKind` [electron/catalog/archetypeModes.generated.ts:3-686]().
*   `archetypeWireDefaults.generated.ts`: Contains default parameter values for each `archetypeId` and `taskKind`, used by the headless runtime when parameters are missing [electron/catalog/archetypeWireDefaults.generated.ts:9-14](). This also includes semantic information for parameters like `size` to correctly interpret ratio values [electron/catalog/archetypeWireDefaults.generated.ts:18-90]().

These generated files ensure consistency and provide a lightweight, main-process-friendly representation of the archetype data.

Sources: [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:26-28](), [electron/catalog/seedBuiltins.ts:1-11](), [electron/catalog/seedBuiltins.ts:2-6](), [electron/catalog/archetypeIdentifiers.generated.ts:3-481](), [electron/catalog/archetypeModes.generated.ts:3-686](), [electron/catalog/archetypeWireDefaults.generated.ts:9-14](), [electron/catalog/archetypeWireDefaults.generated.ts:18-90]()

---

# Page: Catalog Store & Builtin Seeding

# Catalog Store & Builtin Seeding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-18-src-ui-symptom-cluster-review.md
- docs/audit/2026-09-29-src-ui-known-vendor-connect-structure-review.md
- docs/design/mockups/2026-06-07-apimart-onboarding-card.html
- docs/engineering/direction-check-vendorhealth.md
- docs/evidence/2026-09-22-credential-probe-free/red-on-main.txt
- docs/evidence/2026-09-22-credential-probe-free/walkthrough-green.txt
- docs/fixes/2026-09-01-credential-enable-honesty.root-cause.json
- docs/fixes/2026-09-01-electron-visible-text-batch.root-cause.json
- docs/fixes/2026-09-03-relay-multipart-image-edit-certification.root-cause.json
- docs/fixes/2026-09-03-relay-variant-axis-inert.root-cause.json
- docs/fixes/2026-09-18-vendor-upsert-drops-fields.root-cause.json
- docs/fixes/2026-09-22-credential-probe-paid-without-consent.root-cause.json
- docs/fixes/2026-09-29-connection-certification-ownership-one-owner.root-cause.json
- docs/fixes/2026-09-29-settings-address-is-the-users.root-cause.json
- docs/fixes/2026-10-08-vendor-health-auth-override.root-cause.json
- docs/plan/2026-06-30-agnes-ai-onboarding.md
- docs/plan/2026-07-01-generic-relay-image-edit-and-resolution.md
- docs/plan/2026-07-06-i2i-reference-reliability.md
- docs/plan/2026-07-21-generic-multipart-image-edit.md
- docs/plan/2026-07-22-browser-contained-canvas-and-scene3d-recording.md
- docs/plan/2026-09-01-tail-batch.md
- docs/plan/2026-09-18-vendor-upsert-completeness.md
- docs/plan/2026-09-22-credential-probe-free.md
- docs/research/2026-09-03-self-hosted-relay-coverage-matrix.md
- docs/research/2026-09-18-record-rebuild-completeness/prior-art.md
- docs/research/2026-09-22-credential-probe-free/prior-art.md
- electron/ai/onboarding/modelListProbe.test.ts
- electron/ai/onboarding/modelListProbe.ts
- electron/ai/onboarding/onboardingIpc.ts
- electron/audio/synchronousAudioResponse.ts
- electron/browser/media/browserCaptureSource.ts
- electron/browser/media/browserMediaValidation.test.ts
- electron/browser/media/browserMediaValidation.ts
- electron/browser/media/browserMediaVisualCapture.ts
- electron/catalog/apimartMinimaxH3.ts
- electron/catalog/apimartVendor.ts
- electron/catalog/builtinVendorSeeds.invariants.test.ts
- electron/catalog/builtinVendorSeeds.ts
- electron/catalog/catalogCommit.ts
- electron/catalog/catalogMigrations.ts
- electron/catalog/catalogStore.ts
- electron/catalog/catalogVersion.json
- electron/catalog/certificationOwnership.test.ts
- electron/catalog/certificationOwnership.ts
- electron/catalog/comfyuiWorkflowOutput.ts
- electron/catalog/credentialBindingWriteDoor.test.ts
- electron/catalog/credentialConfigFields.test.ts
- electron/catalog/credentialConfigFields.ts
- electron/catalog/credentialProbeConfirm.ts
- electron/catalog/credentialProbeFree.test.ts
- electron/catalog/credentialProbePolicy.ts
- electron/catalog/credentialPublication.test.ts
- electron/catalog/customCallIpc.ts
- electron/catalog/customConfigSecrets.test.ts
- electron/catalog/customConfigStore.ts
- electron/catalog/directKeyCredential.test.ts
- electron/catalog/directKeyCredential.ts
- electron/catalog/higgsfieldVendor.ts
- electron/catalog/imageEditProbe.test.ts
- electron/catalog/imageEditProbe.ts
- electron/catalog/multipartOperation.test.ts
- electron/catalog/multipartOperation.ts
- electron/catalog/newapiImageEdit.test.ts
- electron/catalog/newapiTransport.ts
- electron/catalog/profileHttpRequest.ts
- electron/catalog/rendererCatalogMutation.test.ts
- electron/catalog/rendererCatalogMutation.ts
- electron/catalog/settingsAddressSave.test.ts
- electron/catalog/taskParams.test.ts
- electron/catalog/taskParams.ts
- electron/catalog/unreachableReferences.test.ts
- electron/catalog/upsertDraft.ts
- electron/catalog/validateCandidateCredential.ts
- electron/catalog/vendorFieldLossRepair.test.ts
- electron/catalog/vendorFieldLossRepair.ts
- electron/catalog/vendorUpsertFieldPreservation.test.ts
- electron/integrationCertification/httpConnector.ts
- electron/integrationCertification/httpModelDiscovery.ts
- electron/providerAdapter/relayConformanceShapes.integration.test.ts
- electron/providerAdapter/relayConformanceTranscribe.integration.test.ts
- electron/shared/vendorFieldLossNotice.ts
- electron/tasks/requestTransforms.ts
- scripts/apimart-domestic-line-walkthrough.mjs
- scripts/apimart-line-netsim.cjs
- src/api/desktopClient.ts
- src/assets/vendor-logos/doubao.png
- src/assets/vendor-logos/modelscope.png
- src/assets/vendor-logos/volcengine.png
- src/config/knownVendors.test.ts
- src/config/knownVendors.ts
- src/design/decisionBar.tsx
- src/ui/onboarding/CustomVendorCard.tsx
- src/ui/onboarding/CustomVendorManage.tsx
- src/ui/onboarding/FoldableModelCard.tsx
- src/ui/onboarding/VendorBaseUrlField.tsx
- src/ui/onboarding/VendorFieldLossNotice.tsx
- src/ui/onboarding/VendorOnboardCard.tsx
- src/ui/onboarding/catalogReadFailureIsVisible.test.ts
- src/ui/onboarding/useOnboardingDrawerCatalog.ts
- src/ui/onboarding/vendorDeleteAction.ts
- src/workbench/capability/credentialProbeSpendCard.ts
- tests/ux/credential-connect-honesty.walk.mjs
- tests/ux/credential-probe-free.walk.mjs
- tests/ux/provider-model-discovery.walk.mjs
- tests/ux/vendor-baseurl-discoverability.walk.mjs
- tests/ux/volcengine-speech-credential.walk.mjs

</details>



The **Catalog System** is the central registry for all AI models, vendors, and API mappings in Nomi. It bridges the gap between high-level user intents (e.g., "Generate a video with this character") and low-level HTTP transport requirements (e.g., POSTing a specific JSON payload to a vendor endpoint). The system is designed for **vendor-agnosticism**, allowing the same model identity (Archetype) to be used across different providers (Kie, Apimart, Volcengine, etc.) while maintaining consistent UI controls and parameter validation.

## Architecture Overview

The catalog is managed in the Electron main process and persisted as a JSON file (`catalog.json`). It follows a "Builtin-First" philosophy where curated models are seeded automatically, but users can also onboard custom models via the `OnboardingWizard`.

### Data Flow: Archetype to Transport

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| **Model Archetype** | Defines capabilities, modes (T2V, I2V, Omni), and UI parameters. | `src/config/modelArchetypes/` |
| **Catalog Model** | A specific instance of an archetype linked to a vendor (e.g., "Seedance 2.0 on Kie"). | `electron/catalog/types.ts` |
| **Mapping** | The HTTP templates (`HttpOperation`) used to create and query tasks for a vendor. | `electron/catalog/types.ts` |
| **Transport** | The runtime engine that renders templates and executes network requests. | `electron/ai/requestPipeline.ts` |

### System Entity Mapping
This diagram associates natural language concepts with their corresponding code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Seedance 2.0 Model'"]
        B["'Character Reference Mode'"]
        C["'API Key for Kie'"]
        D["'HTTP Request Body'"]
    end

    subgraph "Code Entity Space"
        A1["ModelArchetype (id: 'seedance-2')"]
        B1["ArchetypeMode (id: 'omni')"]
        C1["ApiKeyRecord (secrets.ts)"]
        D1["HttpOperation (types.ts)"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -- "contains" --> B1
    B1 -- "projects to" --> D1
```
**Sources:** [src/config/modelArchetypes/types.ts:1-161](), [electron/catalog/types.ts:1-150]()

---

## Catalog State & Store

The `catalogStore` manages the persistence and migration of the `CatalogState`.

- `readCatalog()`: Loads the catalog from disk, applying migrations and normalizing provider kinds [electron/catalog/catalogStore.ts:80-137]().
- `mutateCatalog(updater)`: Provides a transactional way to modify the catalog, ensuring atomic writes to disk [electron/catalog/catalogStore.ts:246-258]().
- `ensureBuiltinModelSeeds()`: Triggered at application startup to reconcile the local catalog with hardcoded builtin definitions [electron/catalog/catalogStore.ts:144-145]().

### Persistence Structure
The `CatalogState` is defined in `electron/catalog/types.ts`:
- `vendors`: Registered providers (e.g., Kie, Volcengine).
- `models`: Specific model entries (links `modelKey` to `vendorKey`).
- `mappings`: HTTP operation templates indexed by `(vendorKey, taskKind)`.
- `apiKeysByVendor`: Encrypted storage for credentials.

**Sources:** [electron/catalog/catalogStore.ts:18-19](), [electron/catalog/types.ts:12-14]()

---

## Builtin Seeding & Reconciliation

To ensure users have immediate access to high-quality models, Nomi uses `applyBuiltinSeeds`. This function is **idempotent** and performs **drift recovery**.

### `builtinVendorSeeds`

The `BUILTIN_VENDOR_SEEDS` array in [electron/catalog/builtinVendorSeeds.ts:118-139]() defines the immutable code-owned seeds for known vendors. Each `VendorSeed` specifies:
- `key`: Unique identifier for the vendor.
- `name`: Display name.
- `baseUrl`: Base URL for API calls.
- `authType`, `authHeader`, `authScheme`, `authQueryParam`: Authentication details.
- `providerKind`: The AI SDK provider kind (e.g., `openai-compatible`).
- `credentialMode`: How credentials are handled (`direct-key` or `certification`).
- `livenessProbe`: A probe to check if a model is alive (paid, for weekly radar).
- `credentialProbe`: A probe to check if an API key is valid (`cost: 'free'` or `'paid'`).
- `keyValidation`: Strategy for key validation (`model-list` or `first-use`).
- `bespokeExecution`: For vendors with custom execution paths not using standard mappings.

The `builtinVendorSeed(vendorKey)` function [electron/catalog/builtinVendorSeeds.ts:142-145]() retrieves a specific seed by its key.

### Reconciliation Logic
The `applyBuiltinSeeds` function [electron/catalog/catalogStore.ts:16]() is responsible for reconciling the local catalog with these built-in definitions.
1. **Vendor Upsert Field Preservation/Repair**: When a vendor is updated, fields not explicitly listed in the upsert payload (e.g., `assetIngestion`, `authScheme`) can be silently dropped. The system now ensures that all fields of a `Vendor` record are explicitly handled during updates, either by taking the incoming value, preserving the existing value, or deriving it. This prevents silent data loss, as detailed in [docs/fixes/2026-09-18-vendor-upsert-drops-fields.root-cause.json:1-10]().
2. **Model Reconciliation**: If a curated model (e.g., Seedance 2.0) exists in the catalog but its `archetypeId` or `kind` differs from the code, it is updated. User-defined fields like `labelZh` or `enabled` status are preserved.
3. **Mapping Reconciliation**: Curated mappings (identified by `seed-` prefix) are force-synced with the code definitions. This ensures that if a vendor changes their API contract (e.g., adding a new field like `generate_audio`), all users receive the update automatically.

```mermaid
sequenceDiagram
    participant App as Electron Startup
    participant Store as catalogStore.ts
    participant Seeds as builtinVendorSeeds.ts
    participant Disk as model-catalog.json

    App->>Store: ensureBuiltinModelSeeds()
    Store->>Disk: readCatalogFile()
    Store->>Store: migrateCatalogForward()
    Store->>Seeds: applyBuiltinSeeds(state, now)
    loop For each BUILTIN_VENDOR_SEEDS entry
        Seeds->>Seeds: reconcileVendor()
        Seeds->>Seeds: reconcileModels()
        Seeds->>Seeds: reconcileMappings()
    end
    Seeds-->>Store: { state, changed: true }
    Store->>Disk: writeCatalog(state)
```
**Sources:** [electron/catalog/builtinVendorSeeds.ts:118-139](), [electron/catalog/catalogStore.ts:16](), [docs/fixes/2026-09-18-vendor-upsert-drops-fields.root-cause.json:1-10]()

---

## Task Parameters (`taskParams`)

The `taskParams` module [electron/catalog/taskParams.ts:1-778]() is responsible for flattening a `TaskRequest` into a set of parameters consumable by the template engine. It handles:
- **Reference Inputs**: `referenceInputParams` [electron/catalog/archetypeInput.ts]() for structured inputs.
- **Archetype Wire Defaults**: `ARCHETYPE_WIRE_DEFAULTS` [electron/catalog/archetypeWireDefaults.generated.ts]() provides default values for parameters based on archetype and task kind.
- **Reference Image Handling**: `firstReferenceImage` [electron/catalog/taskParams.ts:26-38]() and `allReferenceImages` [electron/catalog/taskParams.ts:49-62]() extract image URLs, considering ComfyUI reference contracts.
- **Wire Defaults Application**: `applyWireDefaults` [electron/catalog/taskParams.ts:70-75]() merges default parameters from archetypes and mappings, ensuring headless calls have necessary values.
- **Size Parameter Semantics**: `sizeDefaultIsRatioSemantic` [electron/catalog/taskParams.ts:98-113]() determines if a `size` parameter should be interpreted as a ratio (e.g., "16:9") or pixels (e.g., "1024x1024"), preventing incorrect parameter application.
- **Headless Parameter Defaults**: `applyHeadlessParamDefaults` [electron/catalog/taskParams.ts:125-143]() applies a three-tiered default system for headless/MCP calls, including archetype defaults, mapping defaults, and reference key projection.

This module is critical for ensuring that API requests are correctly formed, even when parameters are missing from the initial request, by applying sensible defaults and transformations.

**Sources:** [electron/catalog/taskParams.ts:1-778](), [electron/catalog/archetypeInput.ts](), [electron/catalog/archetypeWireDefaults.generated.ts]()

---

## Catalog Migrations

As the catalog schema evolves, migrations are applied during `readCatalog`.

### `migrateCatalogForward`
The `migrateCatalogForward` function [electron/catalog/catalogStore.ts:107]() is called during `readCatalog` to apply schema migrations. This ensures that older catalog files are updated to the `CURRENT_CATALOG_VERSION` [electron/catalog/types.ts:19]().

### Onboarding Commit
When a user adds a model via the `OnboardingWizard`, `commitOnboardedModelToCatalog` is called. It:
1. Projects detected fields into `model.meta.parameters` [electron/catalog/catalogCommit.ts:158-164]().
2. Injects missing `{{request.params.*}}` slots into the mapping body using `mergeMissingParamsIntoBody` [electron/catalog/catalogCommit.ts:67-101]().
3. Performs a single atomic transaction to save the vendor, API key, and model [electron/catalog/catalogCommit.ts:103-115]().

**Sources:** [electron/catalog/catalogCommit.ts:72-80](), [electron/catalog/catalogStore.ts:107](), [electron/catalog/types.ts:19]()

---

# Page: Vendor Implementations & Request Pipeline

# Vendor Implementations & Request Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/architecture/module-ownership-map.md
- docs/audit/2026-08-27-provider-model-discovery.md
- docs/engineering/concept-owners/production.paid-submission-exit.json
- docs/fixes/2026-09-02-archetype-video-registry-derivation.root-cause.json
- docs/fixes/2026-09-02-runway-reference-endpoint-drift.root-cause.json
- docs/fixes/2026-09-07-outbound-owner-bypassed-and-errors-laundered.root-cause.json
- docs/fixes/2026-09-27-reference-image-markup-false-positive.root-cause.json
- docs/fixes/2026-10-08-paid-post-single-exit.root-cause.json
- docs/handoff/2026-08-30-provider-model-expansion-unified-certification-handoff.md
- docs/integration-certification/model-certification-ledger.json
- docs/plan/2026-06-28-asset-upload-format-single-source.md
- docs/plan/2026-07-15-comfyui-custom-workflow.md
- docs/plan/2026-08-27-provider-model-discovery.md
- docs/plan/2026-09-07-model-generation-core-path.md
- docs/plan/2026-09-27-reference-image-markup-false-positive.md
- docs/plan/2026-10-08-paid-post-single-exit-direction-check.md
- docs/plan/2026-10-08-paid-post-single-exit.md
- docs/research/2026-09-28-reference-image-markup/prior-art.md
- docs/superpowers/plans/2026-08-31-provider-model-expansion-certification.md
- electron/ai/onboarding/modelListSafety.test.ts
- electron/ai/onboarding/modelListSafety.ts
- electron/ai/requestPipeline.test.ts
- electron/ai/requestPipeline.ts
- electron/assets/assetPaths.test.ts
- electron/assets/assetPaths.ts
- electron/assets/localAssetFile.contentType.test.ts
- electron/assets/localAssetFile.multipart-order.test.ts
- electron/assets/localAssetFile.retry.test.ts
- electron/assets/localAssetFile.ts
- electron/assets/mediaTypes.test.ts
- electron/assets/mediaTypes.ts
- electron/capabilityCore/apimartGenerationProvider.test.ts
- electron/capabilityCore/apimartGenerationProvider.ts
- electron/capabilityCore/generationProviderBootstrap.test.ts
- electron/capabilityCore/generationProviderBootstrap.ts
- electron/catalog/assetLocalization.test.ts
- electron/catalog/assetLocalization.ts
- electron/catalog/catalogCommit.mappingRedaction.test.ts
- electron/catalog/comfyuiLocal.test.ts
- electron/catalog/comfyuiLocal.ts
- electron/catalog/comfyuiWorkflowImport.test.ts
- electron/catalog/comfyuiWorkflowImport.ts
- electron/catalog/comfyuiWorkflowImportStore.test.ts
- electron/catalog/comfyuiWorkflowImportStore.ts
- electron/catalog/flagshipAudioVideoContracts.test.ts
- electron/catalog/types.ts
- electron/comfyuiIpc.ts
- electron/comfyuiLocal.integration.test.ts
- electron/hardenedFetch.test.ts
- electron/hardenedFetch.ts
- electron/networkOutboundMessage.ts
- electron/networkOutboundPolicy.ts
- electron/runtime.assets.test.ts
- electron/shared/nomiErrorCodes.ts
- electron/shared/videoCapabilities/seedance25Runway.ts
- electron/tasks/assetUrlExtract.test.ts
- electron/tasks/assetUrlExtract.ts
- electron/tasks/comfyCandidateTest.ts
- electron/vendor/vendorHttp.test.ts
- electron/vendor/vendorHttp.ts
- electron/vendor/vendorOutboundGuard.test.ts
- electron/vendor/vendorOutboundGuard.ts
- electron/vendorEndpoint.test.ts
- electron/vendorEndpoint.ts
- electron/workspace/workspaceFileIndex.test.ts
- electron/workspace/workspaceFileIndex.ts
- scripts/check-media-import-owner.mjs
- scripts/check-model-certification-coverage.mjs
- scripts/check-outbound-policy.mjs
- scripts/lab-onboard.ts
- scripts/media-import-owner-baseline.json
- src/i18n/locales/generationCommon.ts
- src/i18n/modelDisplayText.ts
- src/ui/onboarding/ComfyuiLocalCard.tsx
- src/ui/onboarding/ComfyuiWorkflowImportPanel.tsx
- src/workbench/ai/NoTextModelRecoveryCard.tsx
- src/workbench/ai/workbenchAiTypes.ts
- src/workbench/assets/AssetLibraryPanel.classify.test.ts
- src/workbench/generationCanvas/components/CardStackPeeks.test.ts
- src/workbench/generationCanvas/components/CardStackPeeks.tsx
- src/workbench/generationCanvas/nodes/NodeErrorReport.tsx
- src/workbench/generationCanvas/runner/classifyGenerationError.test.ts
- src/workbench/generationCanvas/runner/generationPhaseDeadline.test.ts
- src/workbench/generationCanvas/runner/generationPhaseDeadline.ts
- src/workbench/generationCanvas/runner/generationQueueStore.ts
- src/workbench/generationCanvas/runner/generationRetryPolicy.ts
- src/workbench/generationCanvas/runner/localTaskControl.test.ts
- src/workbench/generationCanvas/runner/localTaskControl.ts
- src/workbench/generationCanvas/runner/notificationOwnership.test.ts
- src/workbench/generationCanvas/runner/outboundBlockedRecoverable.test.ts
- src/workbench/generationCanvas/runner/projectAssetHealthCheck.test.ts
- src/workbench/generationCanvas/runner/projectAssetHealthCheck.ts
- src/workbench/generationCanvas/runner/recoverTaskActions.ts
- src/workbench/generationCanvas/runner/recoverableTimeout.ts
- src/workbench/generationCanvas/runner/resultAssetLocalization.test.ts
- src/workbench/generationCanvas/runner/resultAssetLocalization.ts
- src/workbench/generationCanvas/videoDepth/NodeDepthActionButton.tsx
- src/workbench/observability/classifyError.ts
- src/workbench/observability/narrate.ts
- src/workbench/observability/noChargeClaims.test.ts
- src/workbench/observability/opaqueFailure.ts
- tests/ux/full-walk/playbooks/pb10-node-display-rules.walk.mjs

</details>



This page details how Nomi integrates with various AI model vendors, focusing on the mechanisms for translating Nomi's internal model archetypes into vendor-specific API requests. It covers the structure of per-vendor catalog files, the `HttpOperation` templates, the `buildHttpRequest` function, the single paid exit point for requests, and the `hardenedFetch` with its outbound policy.

## Request Building Pipeline

The core of all vendor communication is the shared request-building pipeline. This module ensures that requests generated during onboarding (test-curl) are identical to those generated in production.

### Template Rendering Logic
The pipeline uses a double-curly-brace `{{path.into.context}}` syntax to interpolate values from the execution context into HTTP templates [electron/ai/requestPipeline.ts:75-91]().

1.  **Context Construction**: The context includes `request.prompt`, `request.params`, `model.modelKey`, and `user_api_key` [electron/ai/requestPipeline.ts:133-153]().
2.  **Deep Rendering**: Templates can exist inside strings, arrays, or objects. The renderer recursively processes these structures, preserving raw types (like arrays or objects) when an exact match is found (e.g., `{{request.params.image_urls}}`) [electron/ai/requestPipeline.ts:98-116]().
3.  **Path Following**: Dot-notation paths (e.g., `data.result.0.url`) are used to extract values from nested vendor responses [electron/ai/requestPipeline.ts:55-72]().

### Unified Request Flow
The diagram below illustrates how a Natural Language intent is transformed into a vendor-specific HTTP request.

**Intent to HTTP Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & UI Controls"]
    end

    subgraph "Code Entity Space (Nomi Core)"
        TaskRequest["TaskRequest Object"]
        ArchetypeParams["Archetype Parameter Projection"]
        Context["buildTemplateContext()"]
    end

    subgraph "Vendor Implementation Layer"
        CatalogMapping["Catalog Mapping (HttpOperation)"]
        Pipeline["requestPipeline.ts :: buildHttpRequest"]
        VendorCodec["Vendor-specific Codec (e.g., doubaoTtsCodec.ts)"]
    end

    UserPrompt --> TaskRequest
    TaskRequest --> ArchetypeParams
    ArchetypeParams --> Context
    Context --> Pipeline
    CatalogMapping --> Pipeline
    Pipeline --> VendorCodec
    VendorCodec --> FinalRequest["Final Axios/Fetch Request"]
```
Sources: [electron/ai/requestPipeline.ts:1-17](), [electron/ai/requestPipeline.ts:133-153]()

---

## Vendor Implementations

Nomi supports various vendors, each with its own `HttpOperation` templates and specific handling for asset ingestion and request/response parsing.

### Apimart Implementation

Apimart serves as a multi-model aggregator. Its implementation focuses on mapping Nomi's structured slots (like first/last frames) into Apimart's flat array or specific field requirements.

#### Key Features
*   **Video Generation**: Uses `POST /v1/videos/generations` with a flat body [electron/catalog/apimartVideos.ts:5-7]().
*   **Variant Merging**: Multiple model variants (e.g., Seedance Standard, Fast, Face) are collapsed into a single catalog entry using the `ModelArchetypeVariant` system [src/config/modelArchetypes/seedanceApimart.ts:8-13]().
*   **Slot Combination**: Uses the `combineSlotsInto` primitive to transform multiple UI slots (First Frame + Last Frame) into a single structured array `image_with_roles` required by the vendor [src/config/modelArchetypes/seedanceApimart.ts:49-60]().

#### Param Translation
Apimart implementations often use `dropParamMap` to explicitly declare parameters that should not be sent for certain modes (e.g., dropping `aspect_ratio` in Image-to-Video because the image determines the ratio) [electron/catalog/apimartVideos.ts:35-38]().

Sources: [electron/catalog/apimartVideos.ts:1-33](), [src/config/modelArchetypes/seedanceApimart.ts:1-25]()

### Volcengine (火山引擎) Implementation

Volcengine integration covers Doubao (豆包) Seedream (Image), Seedance (Video), and TTS.

#### Image Generation (Seedream)
*   **Synchronous Execution**: Unlike most video vendors, Seedream 5.0/4.5 is synchronous. The `HttpOperation` does not declare a `task_id` in `response_mapping`, signaling the runner to treat the creation response as the final result [electron/catalog/volcengine.test.ts:18-37]().
*   **Status Mapping**: Uses `taskStatusFromResponse` to detect success based on the presence of image URLs even if a status field is missing [electron/catalog/volcengine.test.ts:39-44]().

#### Video Generation (Seedance)
*   **Complex Body Structure**: Volcengine Video requires a `content` array containing mixed types (text, image references, video references) [electron/catalog/volcengine.test.ts:76-88]().
*   **Async Polling**: Uses a dedicated query operation `VOLCENGINE_SEEDANCE_QUERY_OP` which interpolates the `task_id` into the path: `/api/v3/contents/generations/tasks/{{providerMeta.task_id}}` [electron/catalog/volcengine.test.ts:72-74]().

#### Doubao TTS (Native)
Nomi implements the native Volcengine unidirectional TTS protocol, which differs significantly from the OpenAI-compatible standard.
*   **Three-Header Auth**: Requires `X-Api-App-Id`, `X-Api-Access-Key`, and `X-Api-Resource-Id` [electron/audioTaskRunner.ts:116-121]().
*   **NDJSON Decoding**: The vendor returns NDJSON with base64-encoded audio chunks. Nomi uses `decodeDoubaoNdjsonAudio` to reassemble these into a single binary buffer [electron/audioTaskRunner.ts:130-132]().

Sources: [electron/catalog/volcengine.test.ts:7-24](), [electron/audioTaskRunner.ts:94-111](), [electron/catalog/volcengineVideos.ts:1-20]()

### ComfyUI Implementation

ComfyUI is treated as a local or self-hosted vendor, primarily focusing on workflow execution.

*   **No API Key**: ComfyUI is a keyless service. Connection is established via a base URL [src/ui/onboarding/ComfyuiLocalCard.tsx:8-9]().
*   **Health Probe**: A `probeComfyui` function checks the connection status and version of the ComfyUI instance [src/ui/onboarding/ComfyuiLocalCard.tsx:92-106]().
*   **Workflow Import**: Supports importing ComfyUI workflows, which are then stored and managed within Nomi [src/ui/onboarding/ComfyuiWorkflowImportPanel.tsx](), [electron/catalog/comfyuiWorkflowImportStore.ts]().
*   **Enhanced Protocol**: Nomi can use an "enhanced" protocol for ComfyUI, which provides more detailed progress updates (e.g., `comfyui-node` for per-node progress) [src/workbench/observability/narrate.ts:17]().
*   **Cancellation**: ComfyUI cancellation is queue-only; tasks already running locally will continue [src/i18n/locales/generationCommon.ts:23-25]().

Sources: [src/ui/onboarding/ComfyuiLocalCard.tsx:1-146](), [electron/catalog/comfyuiLocal.ts](), [src/workbench/observability/narrate.ts:17](), [src/i18n/locales/generationCommon.ts:23-25]()

### Kie Implementation

Kie is another vendor integrated into Nomi, often used for image and video generation.

*   **Asset Ingestion**: Kie supports `upload-url` and `upload-stream` strategies for asset ingestion, allowing for efficient handling of various media types [electron/catalog/types.ts:103-125]().
*   **Response Parsing**: Responses are parsed to extract download URLs for generated assets [electron/catalog/types.ts:118-119]().

Sources: [electron/catalog/types.ts:103-125]()

### Runway Implementation

Runway integration focuses on its specific asset upload mechanisms.

*   **Presigned Uploads**: Runway uses a `upload-presigned` strategy for asset ingestion, involving an initialization step to get a signed URL for the actual upload [electron/catalog/types.ts:57-83](). This separates the API key from the actual file upload, enhancing security.

Sources: [electron/catalog/types.ts:57-83]()

### ModelScope Implementation

ModelScope is integrated with Nomi, supporting various model types.

*   **Asset Ingestion**: ModelScope can utilize `upload-multipart` for asset ingestion, which is a common strategy for sending files [electron/catalog/types.ts:127-165]().

Sources: [electron/catalog/types.ts:127-165]()

## Asset Localization & Outbound Policy

Nomi handles local assets (`nomi-local://` URLs and `data:` URIs) by localizing them before sending them to vendors. This involves converting them into publicly accessible URLs if the vendor requires it.

### Asset Ingestion Strategies
The `AssetIngestion` type defines how a vendor accepts local assets [electron/catalog/types.ts:54-165]().

*   `inline-base64`: Embeds data directly into the request body.
*   `upload-url`: Uploads base64 data to a vendor endpoint, which returns a public URL.
*   `upload-stream`: Streams binary data to a vendor endpoint, returning a public URL.
*   `upload-presigned`: Initiates an upload, receives a presigned URL, then uploads the asset.
*   `upload-multipart`: Sends assets as `multipart/form-data` to a vendor endpoint.
*   `none`: Vendor does not support local asset ingestion, requiring pre-uploaded public URLs.

### Asset Localization Process
The `localizeAssetsForVendor` function orchestrates the conversion of local assets to vendor-compatible formats [electron/catalog/assetLocalization.ts:300-302]().

1.  **Collect Local Assets**: `collectLocalAssetUrls` recursively finds all `nomi-local://` and `data:` URIs in the request payload [electron/catalog/assetLocalization.ts:115-121]().
2.  **Read Local Assets**: `readLocalizableAsset` reads the bytes for `nomi-local://` URLs from disk or decodes `data:` URIs [electron/catalog/assetLocalization.ts:139-142]().
3.  **Media Type Assertion**: `assertLocalAssetMediaBytes` validates the content type of local assets, rejecting malformed or masquerading files (e.g., HTML disguised as PNG) [electron/catalog/assetLocalization.ts:145-167]().
4.  **Upload/Transform**: Based on the `AssetIngestion` strategy, assets are either uploaded to the vendor, transformed (e.g., base64 encoded), or a public URL is used if available and trusted (`trustedOriginalUrl`) [electron/catalog/assetLocalization.ts:67-70]().
5.  **Consent for Anonymous Uploads**: If an anonymous public hosting service (like Litterbox or tmpfiles.org) is used, user consent is required due to privacy implications [electron/catalog/assetLocalization.ts:54-60]().

**Asset Localization Data Flow**
```mermaid
graph TD
    subgraph "Nomi Renderer"
        RequestPayload["Generation Request Payload (with nomi-local:// or data: URIs)"]
    end

    subgraph "Nomi Main Process"
        A[collectLocalAssetUrls]
        B[readLocalizableAsset]
        C[assertLocalAssetMediaBytes]
        D[resolveLocalAsset (per AssetIngestion strategy)]
        E[localizeAssetsForVendor]
    end

    subgraph "External Services"
        LocalDisk["Local Disk (for nomi-local://)"]
        VendorUploadEndpoint["Vendor Upload Endpoint"]
        PublicAssetHost["Public Anonymous Asset Host (e.g., Litterbox)"]
    end

    RequestPayload --> A
    A --> B
    B --> LocalDisk
    B --> C
    C --> D
    D -- "Upload-URL / Upload-Stream / Upload-Multipart" --> VendorUploadEndpoint
    D -- "Upload-Multipart (anonymous)" --> PublicAssetHost
    D -- "Inline-Base64" --> E
    E --> FinalPayload["Payload with Public URLs / Inline Data"]
```
Sources: [electron/catalog/assetLocalization.ts:1-799](), [electron/catalog/types.ts:54-165]()

## Hardened Fetch & Outbound Policy

All external HTTP requests from Nomi go through a `hardenedFetch` mechanism, which enforces security and privacy policies.

### `hardenedFetch`
This is a wrapper around `fetch` that adds:
*   **Timeouts**: Enforces strict timeouts to prevent hanging requests [electron/vendor/vendorHttp.ts:33-35]().
*   **Response Size Limits**: Prevents excessively large responses from consuming memory [electron/vendor/vendorHttp.ts:36-47]().
*   **Error Handling**: Catches network errors and wraps them in `VendorRequestError` with structured details for better classification [electron/vendor/vendorHttp.ts:81-93]().
*   **Redaction**: Redacts sensitive information (like API keys) from logs and error messages [electron/vendor/vendorHttp.ts:9-11]().

Sources: [electron/vendor/vendorHttp.ts:1-505]()

### Outbound Policy (`vendorOutboundGuard`)
The `authorizeSubmitDestination` function acts as a gatekeeper for all outgoing requests that might incur costs or send sensitive data.

*   **Credential Origin Check**: Ensures that requests carrying API keys are only sent to the `origin` that the user explicitly confirmed when entering the key [electron/vendor/vendorOutboundGuard.ts:10-11](). This prevents credential leakage to unintended destinations.
*   **Private Network Refusal**: Blocks requests to private IP ranges or loopback addresses unless explicitly allowed by policy [electron/networkOutboundPolicy.ts:1-10]().
*   **Redirect Refusal**: Prevents `hardenedFetch` from following redirects for requests with credentials, to avoid sending sensitive data to an unverified domain [electron/networkOutboundPolicy.ts:12-13]().
*   **Structured Error Reporting**: If a request is blocked, a `VendorRequestError` is thrown with a specific `outbound-blocked` or `outbound-blocked-credential-origin` kind, allowing the UI to provide actionable feedback [src/workbench/observability/narrate.ts:116-124]().

**Outbound Request Flow**
```mermaid
graph TD
    A[Generation Request] --> B{authorizeSubmitDestination()}
    B -- "Policy Check (Credential Origin, Private Network, Redirect)" --> C{hardenedFetch()}
    C -- "Network Request" --> D[Vendor API]
    C -- "Timeout / Size Limit" --> E[VendorRequestError (network/timeout)]
    B -- "Blocked by Policy" --> F[VendorRequestError (outbound-blocked)]
    D -- "Vendor Response" --> G[Parse Response]
    G --> H[Success / VendorRequestError (auth/balance/input/server)]
```
Sources: [electron/vendor/vendorOutboundGuard.ts:1-11](), [electron/networkOutboundPolicy.ts:1-13](), [src/workbench/observability/narrate.ts:116-124]()

## Single Paid Exit Point (`requestVendor`)

The `requestVendor` function in `electron/vendor/vendorHttp.ts` serves as the **single paid exit point** for all generation requests. This means any request that might incur a cost to the user must pass through this function.

*   **Unified Transport**: It handles both JSON and multipart requests, ensuring consistent application of headers, query parameters, and body initialization [electron/vendor/vendorHttp.ts:140-143]().
*   **Error Structuring**: All errors originating from `requestVendor` are structured into `VendorRequestError` objects, preserving `httpStatus`, `logicalCode`, `upstreamMsg`, and `category` [electron/vendor/vendorHttp.ts:61-78](). This structured error is then encoded into the error message for IPC transport using `encodeVendorErrorMessage` [electron/vendor/vendorHttp.ts:102-104]().
*   **Error Classification**: The `classifyGenerationError` function in the renderer process uses this structured information to provide human-readable reasons and actionable hints to the user [src/workbench/observability/classifyError.ts:149-153](). This prevents generic "generation failed" messages and guides users on how to resolve issues like invalid API keys, insufficient balance, or rate limits [src/workbench/generationCanvas/runner/classifyGenerationError.test.ts:41-50]().

**Paid Request Lifecycle**
```mermaid
graph TD
    A[User Initiates Generation] --> B[buildHttpRequest()]
    B --> C[Asset Localization (if needed)]
    C --> D[authorizeSubmitDestination()]
    D --> E[requestVendor()]
    E -- "hardenedFetch()" --> F[Vendor API]
    F -- "Response / Error" --> E
    E -- "Structured VendorRequestError" --> G[classifyGenerationError()]
    G --> H[User-facing Error Report (NodeErrorReport.tsx)]
```
Sources: [electron/vendor/vendorHttp.ts:140-143](), [electron/vendor/vendorHttp.ts:61-78](), [electron/vendor/vendorHttp.ts:102-104](), [src/workbench/observability/classifyError.ts:149-153](), [src/workbench/generationCanvas/runner/classifyGenerationError.test.ts:41-50](), [src/workbench/generationCanvas/nodes/NodeErrorReport.tsx:1-417]()

## Audio Task Execution

Audio tasks (TTS and Whisper) are handled by `runAudioTask`, which bypasses the standard async admit/poll loop because these operations are typically synchronous [electron/audioTaskRunner.ts:1-10]().

| Task Kind | Protocol | Request Mapping | Output |
| :--- | :--- | :--- | :--- |
| **TTS (Standard)** | OpenAI Compatible | JSON Body | Binary Bytes → MP3/WAV Asset |
| **TTS (Doubao)** | Native Volcengine | JSON + Custom Headers | NDJSON Base64 → MP3 Asset |
| **Transcribe** | OpenAI Compatible | Multipart Form | JSON Text Result |

**Audio Data Flow**
```mermaid
graph LR
    subgraph "Main Process"
        Runner["audioTaskRunner.ts :: runAudioTask"]
        Import["localFileImport.ts :: importLocalFile"]
    end

    subgraph "External Vendor"
        API["Vendor API (e.g. Doubao/OpenAI)"]
    end

    Runner -- "POST (JSON/Multipart)" --> API
    API -- "Binary/NDJSON" --> Runner
    Runner -- "ArrayBuffer" --> Import
    Import -- "nomi-local:// URL" --> Runner
```
Sources: [electron/audioTaskRunner.ts:44-57](), [electron/audioTaskRunner.ts:75-83]()

---

## Vendor Quirks & Reliability

### Single Instance & Persistence
To prevent data corruption during concurrent operations, Nomi implements a process-level single instance lock [docs/plan/2026-06-21-cto-audit-batch.md:11-12](). Catalog commits are handled as atomic memory transactions to ensure the model registry remains consistent [docs/plan/2026-06-21-cto-audit-batch.md:22-23]().

### URL Joining
The `joinUrl` function handles vendor-specific path joining, including logic to prevent double-versioning (e.g., avoiding `.../v1/v1/...` when both the base URL and operation path contain version segments) [electron/ai/requestPipeline.ts:173-182]().

### End-to-End Validation
New vendor implementations are validated using Playwright-driven E2E tests that perform real generation tasks (spending actual credits) to ensure the entire pipeline from UI to vendor API is functional [tests/ux/seedance.e2e.mjs:1-7](), [tests/ux/seedance-apimart.e2e.mjs:1-9]().

Sources: [electron/ai/requestPipeline.ts:173-182](), [docs/plan/2026-06-21-cto-audit-batch.md:51-65]()

---

# Page: Model Onboarding & Certification

# Model Onboarding & Certification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-15-integration-session-stage-structure.md
- docs/fixes/2026-08-28-idempotent-certification-ledger.root-cause.json
- docs/fixes/2026-09-03-dynamic-i18n-member-gate.root-cause.json
- docs/fixes/2026-09-15-integration-session-terminal-guarantee.root-cause.json
- docs/fixes/2026-09-18-credential-destination-is-user-confirmed.root-cause.json
- docs/fixes/2026-09-21-integration-session-cap.root-cause.json
- docs/fixes/2026-10-04-try-model-async-queued.root-cause.json
- docs/lessons/satisfies-translationkey-does-not-verify-the-key.md
- docs/lessons/shipped-config-must-be-verified-on-the-artifact.md
- docs/plan/2026-09-15-integration-session-terminal-guarantee.md
- docs/plan/2026-09-18-agent-model-onboarding.md
- docs/plan/2026-10-04-try-model-async-queued.md
- electron/capabilityCore/localProjectSessionTransportPolicy.ts
- electron/capabilityCore/mcpHttpServer.test.ts
- electron/capabilityCore/mcpOnboardingDefects.test.ts
- electron/capabilityCore/mcpOnboardingLoopback.test.ts
- electron/capabilityCore/mcpSurfaceCollapse.test.ts
- electron/capabilityCore/modelOnboarding/acceptanceLoopback.test.ts
- electron/capabilityCore/modelOnboarding/declaredProviderProduction.test.ts
- electron/capabilityCore/modelOnboarding/dispatch.ts
- electron/capabilityCore/modelOnboarding/envelope.ts
- electron/capabilityCore/modelOnboarding/kit.ts
- electron/capabilityCore/modelOnboarding/kitExamples.ts
- electron/capabilityCore/modelOnboarding/noGenericContract.test.ts
- electron/capabilityCore/modelOnboarding/tryModel.ts
- electron/capabilityCore/modelOnboarding/tryModelAsyncQueued.test.ts
- electron/capabilityCore/modelOnboarding/tryModelSubmitBudget.test.ts
- electron/capabilityCore/pollTaskToTerminal.ts
- electron/capabilityCore/projectLeaseStore.test.ts
- electron/capabilityCore/readTaskTarget.test.ts
- electron/capabilityCore/spendDoorSingleOwner.test.ts
- electron/catalog/credentialBinding.ts
- electron/integrationCertification/comfyuiIntegrationSession.test.ts
- electron/integrationCertification/credentialPageShowsDestination.test.ts
- electron/integrationCertification/handoffQueue.test.ts
- electron/integrationCertification/integrationAdapterContract.ts
- electron/integrationCertification/integrationSession.test.ts
- electron/integrationCertification/integrationSession.ts
- electron/integrationCertification/integrationSessionCap.test.ts
- electron/integrationCertification/integrationSessionRecord.ts
- electron/integrationCertification/integrationSessionRunView.test.ts
- electron/integrationCertification/integrationSessionRunView.ts
- electron/integrationCertification/integrationSessionRuntimeInstall.test.ts
- electron/integrationCertification/integrationSessionRuntimeInstall.ts
- electron/integrationCertification/integrationSessionTerminal.test.ts
- electron/integrationCertification/operationLedger.test.ts
- electron/integrationCertification/operationLedger.ts
- electron/integrationCertification/promotionJournal.test.ts
- electron/integrationCertification/promotionJournal.ts
- electron/integrationCertification/providerAdapterCoordinator.ts
- electron/integrationCertification/runtimeComfyReconcile.test.ts
- electron/integrationCertification/types.ts
- electron/main.ts
- electron/preload.ts
- electron/providerAdapter/promotionMeta.ts
- electron/providerAdapter/relayConformanceVideoAudio.integration.test.ts
- electron/providerAdapter/service.test.ts
- electron/providerAdapter/service.ts
- electron/providerAdapter/serviceCatalogLifecycle.integration.test.ts
- electron/providerAdapter/store.ts
- electron/providerAdapter/tests/serviceReservationRaceFixture.ts
- electron/providerAdapter/types.ts
- electron/providerAdapter/verifier.ts
- electron/runtime.ts
- electron/shared/agentCapabilities/modelOnboarding.ts
- electron/shared/agentCapabilities/verbs/onboardingVerbs.ts
- electron/shared/integrationContract.ts
- scripts/check-credential-origin.ts
- scripts/check-file-sizes.mjs
- scripts/check-i18n-key-refs.ts
- scripts/lib/i18nDynamicKeyPrefixes.test.ts
- scripts/lib/i18nDynamicKeyPrefixes.ts
- src/desktop/bridge.ts
- src/desktop/onboardingBridgeTypes.ts
- src/i18n/locales/onboardingProviders.ts
- src/i18n/resources.ts
- src/ui/onboarding/AdapterVerificationScreen.tsx
- src/ui/onboarding/AiAssistedOnboardingCard.tsx
- src/ui/onboarding/AiAssistedOnboardingSection.tsx
- src/ui/onboarding/AssistedIntegrationProgress.tsx
- src/ui/onboarding/KnownVendorKeyConnectPage.tsx
- src/ui/onboarding/ModelSettingsHome.tsx
- src/ui/onboarding/OnboardingDrawer.tsx
- src/ui/onboarding/OnboardingWizard.tsx
- src/ui/onboarding/adapterFailureAdvice.test.ts
- src/ui/onboarding/adapterFailureAdvice.ts
- src/ui/onboarding/approvedModelAccessArchitecture.test.ts
- src/ui/onboarding/assistedOnboardingOwnership.test.ts
- src/ui/onboarding/onboardingDrawerConnections.test.ts
- src/ui/onboarding/onboardingDrawerConnections.ts
- src/ui/onboarding/useVendorHealth.ts
- src/workbench/NomiStudioApp.tsx
- src/workbench/WorkbenchShell.tsx
- src/workbench/generation/GenerationWorkspace.tsx
- src/workbench/library/ProjectLibraryPage.tsx
- tests/ux/cold-start.e2e.mjs
- tests/ux/integration-session-terminal.e2e.mjs
- tests/ux/integration-session-terminal.walk.mjs
- tests/ux/model-integration-no-repo.mjs
- tests/ux/model-integration-packaged.e2e.mjs

</details>



This page details the Model Onboarding & Certification system in Nomi, covering how users connect to AI model providers (vendors), validate their credentials, and certify model integrations. It explains the UI components like `OnboardingDrawer` and `VendorOnboardCard`, the role of `KNOWN_VENDORS`, credential probing and validation, the `providerAdapter` service, integration certification sessions, and AI-assisted onboarding dispatch. The purpose is to provide a comprehensive understanding of the technical implementation, data flow, and key functions involved in bringing new models into the Nomi ecosystem.

## System Overview

The onboarding interface is primarily housed in the `OnboardingDrawer`, which uses a partitioned layout to separate "Connected" and "Available" resources [src/ui/onboarding/OnboardingDrawer.tsx:1-14]().

### Data Flow and State Management
Connection states are centralized in the `OnboardingDrawer` to ensure a single source of truth for the partitioning logic [src/ui/onboarding/OnboardingDrawer.tsx:73-74]().
1.  **Vendor State**: Derived from `vendor.hasApiKey` via `bridge.modelCatalog.listVendors()` [src/ui/onboarding/OnboardingDrawer.tsx:100-109]().
2.  **External Integrations**: States for Dreamina (CLI-based) and MCP (Assistant) are fetched asynchronously and passed down as controlled props to `DreaminaMemberCard` and `ConnectAssistantCard` [src/ui/onboarding/OnboardingDrawer.tsx:9-10]().
3.  **Reconciliation**: Any change in a card triggers an `onChanged` callback, which invokes `refresh()` to re-fetch all states and update the UI bucket partitioning [src/ui/onboarding/OnboardingDrawer.tsx:108-109]().

### Visual Partitioning Logic
| Section | Content | Logic |
| :--- | :--- | :--- |
| **Connected** | Active Vendors, Logged-in Dreamina, Active MCP | `connectedKnown.length > 0 \|\| otherModels.length > 0 \|\| dreaminaConnected \|\| assistantConnected` [src/ui/onboarding/onboardingDrawerConnections.ts:10-14]() |
| **Available** | `AvailableGroup` components for unconfigured resources | Items where `!connected`. First group auto-expands if no items are connected [src/ui/onboarding/ModelSettingsHome.tsx:100-101]() |

Sources: [src/ui/onboarding/OnboardingDrawer.tsx:71-134](), [src/ui/onboarding/onboardingDrawerConnections.ts:10-14](), [src/ui/onboarding/ModelSettingsHome.tsx:100-101]()

## Key Components

### OnboardingWizard
The `OnboardingWizard` is a modal-based flow for adding custom OpenAI-compatible relay gateways (e.g., NewAPI) [src/ui/onboarding/OnboardingWizard.tsx:40-70]().
*   **Auto-Probing**: Attempts to detect the `ProviderKind` (e.g., `openai-compatible`, `anthropic`, `openai-responses`) by analyzing the host or testing the connection [src/ui/onboarding/OnboardingWizard.tsx:124-140]().
*   **Model Discovery**: Calls `nomiDesktop.onboarding.listModels` to fetch available model IDs from the remote `/v1/models` endpoint [src/ui/onboarding/useModelDiscovery.ts:20-21]().
*   **Kind Heuristics**: Uses `guessKinds` on the backend to automatically categorize models as text, image, or video based on their IDs [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102]().

### VendorOnboardCard
A generic card used for all `KNOWN_VENDORS`. It handles credential entry and persistence [src/ui/onboarding/VendorOnboardCard.tsx:4-5]().
*   **Credential Joining**: For vendors requiring multiple keys (e.g., Volcengine Speech requires App ID and Access Token), the card renders multiple inputs defined in `KnownVendor.credentialFields` [src/ui/onboarding/VendorOnboardCard.tsx:100-101](). These are joined by a separator (defaulting to `:`) before being saved to the single `apiKey` slot in the catalog [src/ui/onboarding/VendorOnboardCard.tsx:102-103]().

### DreaminaMemberCard
Handles the OAuth device flow for ByteDance's Dreamina CLI [src/ui/onboarding/DreaminaMemberCard.tsx:7-9]().
*   **Flow**: Initiates `loginStart()`, displays a `verificationUri` and `userCode`, and enters a `runPollLoop` calling `loginPoll(deviceCode)` until the user confirms the authorization in their browser [src/ui/onboarding/DreaminaMemberCard.tsx:50-72]().

Sources: [src/ui/onboarding/OnboardingWizard.tsx:40-140](), [src/ui/onboarding/VendorOnboardCard.tsx:4-5, 100-103](), [src/ui/onboarding/DreaminaMemberCard.tsx:7-9, 50-72](), [src/ui/onboarding/useModelDiscovery.ts:20-21](), [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102]()

## Data Structures and Registry

### KNOWN_VENDORS Registry
The `KNOWN_VENDORS` array in `src/ui/onboarding/onboardingDrawerConnections.ts` serves as the presentation metadata layer for the catalog. It maps `vendorKey` to UI assets like logos and promotional links [src/ui/onboarding/onboardingDrawerConnections.ts:16-42]().

### Logic-to-Entity Mapping

Title: Onboarding Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language"
        A["Relay / 中转站"]
        B["Official Provider / 官方厂商"]
        C["Multi-segment Key / 多段凭证"]
    end

    subgraph "Code Entities"
        A1["OnboardingWizard"]
        A2["newapiTransportFor"]
        B1["KNOWN_VENDORS"]
        B2["PROVIDER_PRESETS"]
        C1["KnownVendor.credentialFields"]
        C2["VendorOnboardCard.handleUnlock"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    
    A1 -- "calls" --> D["nomiDesktop.onboarding.manualCommit"]
    C2 -- "joins fields" --> E["bridge.modelCatalog.upsertVendorApiKey"]
```
Sources: [src/ui/onboarding/onboardingDrawerConnections.ts:16-42](), [src/ui/onboarding/providerPresets.ts:33-49](), [electron/runtime.ts:98]()

## Technical Data Flow

Title: Model Commitment Flow
```mermaid
sequenceDiagram
    participant UI as OnboardingWizard (Renderer)
    participant Bridge as DesktopBridge (IPC)
    participant Commit as catalogCommit.ts (Main)
    participant Store as catalogStore.ts (Main)

    UI->>Bridge: manualCommit(payload)
    Bridge->>Commit: commitOnboardedModelToCatalog(payload)
    Note over Commit: mergeMissingParamsIntoBody()
    Commit->>Commit: Project meta.parameters from evidence
    Commit->>Store: mutateCatalog(vendor + model + mapping)
    Store-->>UI: Return persisted Model object
```
Sources: [electron/runtime.ts:109](), [src/ui/onboarding/OnboardingWizard.tsx:56]()

### Parameter Reconciliation
When a model is onboarded manually or via an agent, `mergeMissingParamsIntoBody` ensures that parameters declared in the `Archetype` (like `size` or `quality`) are correctly mapped into the JSON request body using `{{request.params.key}}` placeholders [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102](). This prevents the "deadlock" where a node UI shows controls that have no effect on the outgoing network request [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102]().

### Transport Templates
For relay gateways, Nomi uses `newapiTransportFor` to provide standardized `HttpOperation` templates for Image, Video, and Audio (TTS) tasks [electron/providerAdapter/types.ts:10-11](). These templates include predefined paths like `/v1/images/generations` and response mappings for `task_id` or `image_url` [electron/providerAdapter/types.ts:10-11]().

Sources: [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102](), [electron/providerAdapter/types.ts:10-11]()

## Provider Adapter Service and Verifier

The `providerAdapter` module in the Electron main process is central to credential probing, validation, and model discovery. It acts as a service (`electron/providerAdapter/service.ts`) and includes a verifier (`electron/providerAdapter/verifier.ts`) for testing connections.

### `providerAdapter` Service (`electron/providerAdapter/service.ts`)
This service handles the core logic for interacting with external model providers.
*   **Credential Probing**: When a user enters API keys or other credentials in the `OnboardingWizard` [src/ui/onboarding/OnboardingWizard.tsx:75-78](), the `providerAdapter` service receives these and attempts to validate them.
*   **Model Discovery**: It communicates with the remote API endpoints (e.g., `/v1/models` for OpenAI-compatible APIs) to list available models [electron/capabilityCore/modelOnboarding/tryModel.ts:100-102]().
*   **`DesktopProviderAdapterRun`**: This type defines the payload for running a provider adapter operation, including `vendorKey`, `providerKind`, `baseUrl`, `apiKey`, and `models` [src/desktop/onboardingBridgeTypes.ts:18]().
*   **`revalidatePendingCredential`**: This function is used to re-check the validity of a credential that might have been temporarily invalid or expired [electron/runtime.ts:1]().

### `providerAdapter` Verifier (`electron/providerAdapter/verifier.ts`)
The verifier component is responsible for executing actual tests against the provider's API.
*   **`testConnection`**: This function performs a series of checks to ensure the provided credentials and endpoint are functional. It might involve:
    *   Making a simple API call (e.g., listing models) to verify authentication.
    *   Checking the response format to ensure it conforms to expected standards.
    *   Inferring `ProviderKind` if not explicitly specified [electron/providerAdapter/verifier.ts:10-15]().
*   **`DesktopAdapterModeResult`**: This type represents the outcome of a provider adapter operation, indicating success, failure, and any discovered models or capabilities [src/desktop/onboardingBridgeTypes.ts:18]().

### Data Flow for Credential Probing and Validation

Title: Credential Probing and Validation Flow
```mermaid
sequenceDiagram
    participant Renderer as "OnboardingDrawer (Renderer)"
    participant Wizard as "OnboardingWizard (Renderer)"
    participant Bridge as "DesktopBridge (IPC)"
    participant Main as "providerAdapter Service (Main)"
    participant Verifier as "providerAdapter Verifier (Main)"
    participant Catalog as "catalogStore (Main)"
    participant RemoteAPI as "External Model API"

    Renderer->>Wizard: User enters credentials
    Wizard->>Bridge: handleTestConnection({apiKey, baseUrl, providerKind, ...})
    Bridge->>Main: nomi:provider-adapter:test-connection
    Main->>Verifier: testConnection({apiKey, baseUrl, providerKind, ...})
    Verifier->>RemoteAPI: API call (e.g., /v1/models)
    RemoteAPI-->>Verifier: API Response
    Verifier->>Main: Test Result (success/failure, discovered models)
    Main->>Catalog: upsertModelCatalogVendorApiKey (if successful)
    Catalog-->>Main:
    Main-->>Bridge: DesktopAdapterModeResult
    Bridge-->>Wizard: Test Result
    Wizard->>Renderer: Update UI (e.g., show success/error, list models)
```
Sources: [src/ui/onboarding/OnboardingWizard.tsx:75-78, 124-140](), [src/desktop/onboardingBridgeTypes.ts:18](), [electron/runtime.ts:1](), [electron/providerAdapter/service.ts](), [electron/providerAdapter/verifier.ts](), [electron/providerAdapter/verifier.ts:10-15]()

## Integration Certification Sessions

Integration certification sessions provide a robust mechanism for verifying and onboarding complex model integrations, especially those involving custom scripts or specific capabilities. These sessions are managed through a dedicated IPC channel and runtime.

### `integrationSessionIpc` and `integrationSessionRuntime`
*   **`registerIntegrationSessionIpc`**: This function registers the IPC handlers for integration sessions in the Electron main process [electron/main.ts:67]().
*   **`installIntegrationSessionRuntime`**: This installs the runtime logic for managing the lifecycle of integration sessions [electron/main.ts:67]().
*   **`IntegrationHandoff`**: This type represents a pending integration that needs to be certified. It includes details like `sessionId`, `vendorKey`, and `modelId` [src/desktop/onboardingBridgeTypes.ts:25]().
*   **`IntegrationSelfCheckPanel`**: This UI component in the renderer process displays the status and progress of an integration certification session [src/ui/onboarding/IntegrationSelfCheckPanel.tsx:1-2]().

### AI-Assisted Onboarding Dispatch
Nomi leverages AI to assist in the onboarding process, particularly for automatically configuring model capabilities.
*   **`resolveOnboardingAgentFromCatalog`**: This function, exposed by the `catalogStore`, can dispatch an AI agent to help configure a model based on its catalog entry [electron/runtime.ts:91]().
*   **`AiAssistedOnboardingCard`**: This UI component likely initiates or displays the progress of AI-assisted onboarding [src/ui/onboarding/AiAssistedOnboardingCard.tsx]().
*   **`tryModel`**: This core function in the `modelOnboarding` module attempts to automatically configure a model by probing its capabilities and generating appropriate mappings [electron/capabilityCore/modelOnboarding/tryModel.ts:1-10](). This involves:
    *   **`dispatch`**: The AI-assisted onboarding dispatch mechanism [electron/capabilityCore/modelOnboarding/dispatch.ts]().
    *   **`tryModelAsyncQueued`**: Handles the asynchronous queuing and execution of model configuration attempts [electron/capabilityCore/modelOnboarding/tryModelAsyncQueued.test.ts]().
    *   **`acceptanceLoopback`**: A testing utility for simulating and verifying the acceptance of AI-generated configurations [electron/capabilityCore/modelOnboarding/acceptanceLoopback.test.ts]().

### Integration Certification Session Flow

Title: Integration Certification Session Flow
```mermaid
graph TD
    subgraph "Renderer Process"
        A[OnboardingDrawer] --> B{IntegrationSelfCheckPanel}
        B --> C[User Interaction / AI-Assisted Onboarding]
    end

    subgraph "Main Process"
        D[integrationSessionIpc] --> E[integrationSessionRuntime]
        E --> F[providerAdapter Service]
        F --> G[catalogStore]
        G --> H[resolveOnboardingAgentFromCatalog]
        H --> I[modelOnboarding/tryModel]
        I --> J[External Model API]
    end

    C -- "Initiate Session" --> D
    D -- "Session Management" --> E
    E -- "Credential/Capability Probing" --> F
    F -- "Update Catalog" --> G
    C -- "AI-Assisted Configuration" --> H
    H -- "Attempt Model Configuration" --> I
    I -- "API Calls for Discovery/Validation" --> J
    J -- "API Responses" --> I
    I -- "Configuration Result" --> G
    G -- "Catalog Update" --> E
    E -- "Session Status Update" --> D
    D -- "Session Status" --> B
```
Sources: [electron/main.ts:67](), [src/desktop/onboardingBridgeTypes.ts:25](), [src/ui/onboarding/IntegrationSelfCheckPanel.tsx:1-2](), [electron/runtime.ts:91](), [src/ui/onboarding/AiAssistedOnboardingCard.tsx](), [electron/capabilityCore/modelOnboarding/tryModel.ts:1-10](), [electron/capabilityCore/modelOnboarding/dispatch.ts](), [electron/capabilityCore/modelOnboarding/tryModelAsyncQueued.test.ts](), [electron/capabilityCore/modelOnboarding/acceptanceLoopback.test.ts]()

---

# Page: Timeline & Export Pipeline

# Timeline & Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dependency-cruiser.mjs
- docs/design/mockups/2026-06-15-onboarding-checklist.html
- docs/engineering/direction-checks/2026-10-11-node-delete-timeline-cascade.md
- docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json
- docs/fixes/2026-10-11-node-delete-undo-timeline-clips.root-cause.json
- docs/plan/2026-06-04-timeline-wysiwyg-and-export.md
- docs/plan/2026-06-23-onboarding-journey-tour.md
- docs/plan/2026-09-21-export-text-overlay-cost.md
- electron/export/exportJobIpc.test.ts
- electron/export/exportJobs.ts
- electron/export/exportTempInput.test.ts
- electron/export/exportTypes.test.ts
- electron/export/exportTypes.ts
- electron/export/ffmpegCommandBuilder.test.ts
- electron/export/ffmpegCommandBuilder.ts
- electron/export/ffmpegFiltergraph.test.ts
- electron/export/ffmpegFiltergraph.ts
- electron/export/ffmpegGraphPrimitives.ts
- electron/export/ffmpegProgress.test.ts
- electron/export/ffmpegProgress.ts
- electron/export/ffmpegRunner.test.ts
- electron/export/ffmpegRunner.ts
- electron/export/ffmpegTextOverlayGraph.ts
- scripts/boundaries-baseline.json
- scripts/check-boundaries.mjs
- scripts/check-heavy-path.mjs
- scripts/heavy-path-baseline.json
- src/i18n/locales/creationAi.ts
- src/i18n/locales/timelineEditor.ts
- src/workbench/creation/storyboard/storyboardDeleteUndoClips.test.ts
- src/workbench/export/exportApi.test.ts
- src/workbench/export/exportApi.ts
- src/workbench/export/exportTypes.ts
- src/workbench/export/renderManifest.test.ts
- src/workbench/export/renderManifest.ts
- src/workbench/export/timelineWebmExport.ts
- src/workbench/generationCanvas/components/canvasStageDrop.test.ts
- src/workbench/generationCanvas/store/canvasTimelineBridge.ts
- src/workbench/onboarding/OnboardingChecklist.tsx
- src/workbench/onboarding/OnboardingSpotlight.tsx
- src/workbench/onboarding/SplashIntro.tsx
- src/workbench/onboarding/journeyTypewriter.ts
- src/workbench/onboarding/onboardingState.test.ts
- src/workbench/onboarding/onboardingState.ts
- src/workbench/preview/TimelinePreview.tsx
- src/workbench/timeline/TimelineClip.tsx
- src/workbench/timeline/TimelinePanel.tsx
- src/workbench/timeline/TimelineSecondaryAddRow.tsx
- src/workbench/timeline/TimelineTextTrack.tsx
- src/workbench/timeline/TimelineTrack.tsx
- src/workbench/timeline/addAssetToTimeline.test.ts
- src/workbench/timeline/addAssetToTimeline.ts
- src/workbench/timeline/timelineEdit.test.ts
- src/workbench/timeline/timelineEdit.ts
- src/workbench/timeline/timelineGroupEdit.test.ts
- src/workbench/workbenchStore.ts
- src/workbench/workbenchStoreLifetime.ts
- tests/ux/audio-timeline.walk.mjs
- tests/ux/design-fidelity.e2e.mjs
- tests/ux/real-media-export-overlay-cost.probe.mjs

</details>



The **Timeline & Export Pipeline** is responsible for the temporal arrangement of assets and their final serialization into high-quality video files. It bridges the gap between the spatial "Generation Canvas" and a linear video format, providing a non-linear editing (NLE) interface for timing, layering, and post-processing.

## System Architecture

The pipeline spans the React renderer (for editing and preview) and the Electron main process (for heavy-lift transcoding).

### High-Level Workflow
1.  **Arrangement**: Users drag nodes from the Generation Canvas into `TimelineTrack` components [src/workbench/timeline/TimelineTrack.tsx:30-40]().
2.  **Preview**: The `TimelinePreview` synchronizes the `playheadFrame` with a `<video>` element and overlays text/audio in real-time [src/workbench/preview/TimelinePreview.tsx:29-30]().
3.  **Export Initiation**: The renderer builds a `NomiRenderManifestV1` containing the timeline state and asset references [src/workbench/export/exportApi.ts:33-41]().
4.  **Transcoding**: The main process receives the manifest via IPC, invokes `ffmpegRunner`, and executes a complex filtergraph to produce an MP4 [electron/export/ffmpegRunner.ts:87-101]().

### Bridge to Code Entities (Editing)

```mermaid
graph TD
    subgraph "Renderer Process (UI Space)"
        Store["useWorkbenchStore (timelineState)"]
        Panel["TimelinePanel"]
        Track["TimelineTrack (Video/Audio)"]
        TextTrack["TimelineTextTrack"]
        Clip["TimelineClip"]
        Preview["TimelinePreview"]
    end

    Store -- "manages" --> Panel
    Panel -- "contains" --> Track
    Panel -- "contains" --> TextTrack
    Track -- "renders" --> Clip
    Preview -- "subscribes to playhead" --> Store
    
    subgraph "Code Identifiers"
        TimelinePanel_File["src/workbench/timeline/TimelinePanel.tsx"]
        TimelineClip_File["src/workbench/timeline/TimelineClip.tsx"]
        TimelineMath_Func["computeTimelineDuration()"]
        TimelineState_Type["TimelineState"]
    end
    
    Panel -.-> TimelinePanel_File
    Clip -.-> TimelineClip_File
    Store -.-> TimelineMath_Func
    Store -.-> TimelineState_Type
```
**Sources:** [src/workbench/timeline/TimelinePanel.tsx:92-106](), [src/workbench/timeline/TimelineClip.tsx:19-28](), [src/workbench/timeline/TimelineTrack.tsx:30-40](), [src/workbench/workbenchStore.ts:128]()

---

## Timeline Editor ([Timeline Editor](#7.1))

The Timeline Editor provides a multi-track interface for sequencing video, images, and audio. It supports advanced NLE features such as:

*   **Track Hierarchy**: Distinguishes between primary media tracks (Video/Image) and secondary tracks (Audio/Text) [src/workbench/timeline/TimelineTrack.tsx:27-28]().
*   **Editing Modes**: Includes a "Scissors Mode" (`timelineSplitMode`) for splitting clips at the playhead [src/workbench/workbenchStore.ts:138]() and edge-trimming with visual snap guides [src/workbench/timeline/TimelineClip.tsx:66-71]().
*   **Text Overlays**: A dedicated `TimelineTextTrack` manages subtitles and title cards, which are rendered as dynamic overlays on the preview stage [src/workbench/timeline/TimelineTextTrack.tsx:11-20]().
*   **State Management**: Utilizes a `timelineUndoStack` and `timelineRedoStack` within the `workbenchStore` to handle complex multi-clip mutations [src/workbench/workbenchStore.ts:150-152]().

For details, see [Timeline Editor](#7.1).

---

## Preview & MP4 Export ([Preview & MP4 Export](#7.2))

The export pipeline is designed to be "所见即所得" (What You See Is What You Get), ensuring the preview matches the final MP4 output.

### The Export Pipeline (Renderer to Main)

```mermaid
graph LR
    subgraph "Renderer (src/workbench/export)"
        API["exportApi.ts"]
        Manifest["renderManifest.ts"]
        WebM["timelineWebmExport.ts (Fallback)"]
        ExportTimelineToMp4_Func["exportTimelineToMp4()"]
    end

    subgraph "Main Process (electron/export)"
        Bridge["Desktop Bridge (IPC)"]
        Runner["ffmpegRunner.ts"]
        Builder["ffmpegCommandBuilder.ts"]
        Filtergraph["ffmpegFiltergraph.ts"]
        FFMPEG["FFmpeg Binary (unpacked)"]
    end

    ExportTimelineToMp4_Func -- "calls" --> API
    API -- "startJob(manifest)" --> Bridge
    Bridge -- "executes" --> Runner
    Runner -- "compiles filtergraph" --> Filtergraph
    Runner -- "builds args" --> Builder
    Builder -- "spawns" --> FFMPEG
    FFMPEG -- "progress events" --> Runner
    Runner -- "IPC Notify" --> API
```
**Sources:** [src/workbench/export/exportApi.ts:50-72](), [electron/export/ffmpegRunner.ts:23-45](), [electron/export/ffmpegCommandBuilder.ts:6-7](), [electron/export/ffmpegFiltergraph.ts:13-16]()

### Key Capabilities
*   **Dual-Path Export**: Primarily uses a `filtergraph` backend where FFmpeg reads local source assets directly for maximum quality. It falls back to a WebM recording of the canvas if assets cannot be resolved locally [electron/export/exportJobs.ts:100-103]().
*   **FFmpeg Integration**: Uses ASAR-unpacked binaries to ensure FFmpeg is available across platforms without requiring user installation [electron/export/ffmpegRunner.ts:185-205]().
*   **Progress Tracking**: Parses FFmpeg stderr chunks in real-time to provide the user with a percentage-based progress bar [electron/export/ffmpegRunner.ts:145-167]().
*   **Aspect Ratio Support**: Supports multiple presets including 16:9, 9:16 (Social), and 1:1, with automatic scaling and padding logic [electron/export/ffmpegRunner.ts:60-88]().

For details, see [Preview & MP4 Export](#7.2).

---

## Quality Assurance & Fidelity

The pipeline is protected by automated "Design Fidelity" walks and E2E tests.

| Test Category | Focus Area | File Reference |
| :--- | :--- | :--- |
| **Design Fidelity** | Ensures UI tokens and layout match the v4 spec exactly. | [tests/ux/design-fidelity.e2e.mjs:1-8]() |
| **Export Logic** | Validates manifest generation and IPC job management. | [electron/export/exportJobIpc.test.ts:101-120]() |
| **FFmpeg Runner** | Verifies path resolution and command argument building. | [electron/export/ffmpegRunner.test.ts:23-51]() |
| **FFmpeg Filtergraph** | Tests the correctness of the FFmpeg filtergraph compilation for various timeline scenarios. | [electron/export/ffmpegFiltergraph.test.ts:37-64]() |

**Sources:** [tests/ux/design-fidelity.e2e.mjs:1-8](), [electron/export/exportJobIpc.test.ts:101-120](), [electron/export/ffmpegRunner.test.ts:23-51](), [electron/export/ffmpegFiltergraph.test.ts:37-64]()

---

# Page: Timeline Editor

# Timeline Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dependency-cruiser.mjs
- docs/engineering/concept-owners/canvas.clip-axis-drop.json
- docs/engineering/concept-owners/canvas.clip-gesture-geometry.json
- docs/engineering/concept-owners/canvas.gesture-lifetime.json
- docs/engineering/direction-check/2026-10-08-canvas-handles.md
- docs/engineering/direction-checks/2026-10-09-clip-gesture-ownership.md
- docs/engineering/direction-checks/2026-10-11-node-delete-timeline-cascade.md
- docs/fixes/2026-09-23-clip-node-canvas-export-feedback.root-cause.json
- docs/fixes/2026-10-09-clip-gesture-ownership.root-cause.json
- docs/fixes/2026-10-11-node-delete-undo-timeline-clips.root-cause.json
- docs/plan/2026-08-14-clip-node-editing.md
- docs/plan/2026-08-16-clip-node-media-usability.md
- docs/plan/2026-10-08-canvas-handles.md
- docs/plan/2026-10-09-clip-gesture-ownership.md
- scripts/boundaries-baseline.json
- scripts/check-boundaries.mjs
- src/i18n/locales/creationAi.ts
- src/i18n/locales/timelineEditor.ts
- src/workbench/creation/storyboard/storyboardDeleteUndoClips.test.ts
- src/workbench/generationCanvas/components/canvasStageDrop.test.ts
- src/workbench/generationCanvas/nodes/ClipNode.tsx
- src/workbench/generationCanvas/nodes/ClipNodePreview.tsx
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.test.ts
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx
- src/workbench/generationCanvas/nodes/NodeTimelineDragHandles.tsx
- src/workbench/generationCanvas/nodes/clipNodeDrop.ts
- src/workbench/generationCanvas/nodes/clipNodeEdgeScroll.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.test.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.ts
- src/workbench/generationCanvas/nodes/clipNodeModel.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.test.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.test.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineLayout.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineViewport.test.ts
- src/workbench/generationCanvas/store/canvasTimelineBridge.ts
- src/workbench/preview/OverlaySelectionBox.tsx
- src/workbench/timeline/TimelineClip.tsx
- src/workbench/timeline/TimelinePanel.tsx
- src/workbench/timeline/TimelineSecondaryAddRow.tsx
- src/workbench/timeline/TimelineTextTrack.tsx
- src/workbench/timeline/TimelineTrack.tsx
- src/workbench/timeline/addAssetToTimeline.test.ts
- src/workbench/timeline/addAssetToTimeline.ts
- src/workbench/timeline/timelineClipWritesSlice.ts
- src/workbench/timeline/timelineEdit.test.ts
- src/workbench/timeline/timelineEdit.ts
- src/workbench/timeline/timelineGesture.structure.test.ts
- src/workbench/timeline/timelineGesture.ts
- src/workbench/timeline/timelineGroupEdit.test.ts
- src/workbench/workbenchStore.ts
- src/workbench/workbenchStoreLifetime.ts
- tests/ux/audio-timeline.walk.mjs
- tests/ux/clip-gesture-ownership.walk.mjs
- tests/ux/clip-node-editing.walk.mjs
- tests/ux/full-walk/escapeLedger/FB-20261009-clip-gesture-ownership.json

</details>



The Timeline Editor is the central interface for non-linear video assembly within Nomi. It facilitates the sequencing of media assets (images, video, and audio) generated on the canvas or imported from the local workspace. The system is designed for "AI-native" editing, focusing on ease of use for creators rather than professional editors, while maintaining high-fidelity synchronization with the export pipeline.

## System Architecture & Components

The timeline is structured into specialized tracks, each handling specific media types. The UI is primarily managed by `TimelinePanel`, which coordinates the ruler, playhead, and track rendering.

### Core Entities

| Entity | Description | Implementation |
| :--- | :--- | :--- |
| **TimelinePanel** | The main container managing the ruler, zoom, and transport controls. | [src/workbench/timeline/TimelinePanel.tsx:90-143]() |
| **TimelineTrack** | A horizontal lane representing a specific media type (Image, Video, Audio). | [src/workbench/timeline/TimelineTrack.tsx:30-56]() |
| **TimelineClip** | A discrete media segment within a track, linked to a source node or asset. | [src/workbench/timeline/TimelineClip.tsx:19-20]() |
| **TimelineTextTrack** | A specialized track for text overlays (captions and title cards). | [src/workbench/timeline/TimelineTextTrack.tsx:11-156]() |

### Data Flow: Canvas to Timeline
The timeline acts as a consumer of canvas outputs. Users can drag nodes from the `GenerationCanvas` or use the AI Arrange feature to automatically sequence storyboard shots.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        "AI_Arrange_Button"["Click 'AI Arrange'"]
        "Drag_Node"["Drag Video Node to Timeline"]
    end

    subgraph "Code Entity Space (System Implementation)"
        "arrangeStoryboardToTimeline"["arrangeStoryboardToTimeline()"]
        "buildClipFromGenerationNode"["buildClipFromGenerationNode()"]
        "addClipAtFrame"["addClipAtFrame()"]
        "TimelineState"["TimelineState (Zustand Store)"]
    end

    "AI_Arrange_Button" --> "arrangeStoryboardToTimeline"
    "Drag_Node" --> "buildClipFromGenerationNode"
    "arrangeStoryboardToTimeline" --> "addClipAtFrame"
    "buildClipFromGenerationNode" --> "addClipAtFrame"
    "addClipAtFrame" --> "TimelineState"

    style "TimelineState" stroke-dasharray: 5 5
```
**Sources:** [src/workbench/timeline/TimelinePanel.tsx:124-143](), [src/workbench/timeline/TimelineTrack.tsx:95-116](), [src/workbench/timeline/timelineEdit.ts:66-79]()

---

## Timeline Mathematics & Logic

Precise frame-to-pixel calculations are essential for the ruler and clip positioning. The system defaults to 30 FPS but allows for variable frame rates if persisted in the project data.

### Key Math Functions
- **`frameToPixel` / `pixelToFrame`**: Converts time coordinates to UI coordinates based on the current `scale`. [src/workbench/timeline/timelineEdit.ts:21-26]()
- **`normalizeTimeline`**: Ensures data integrity during project loading, including resolving duplicate IDs and validating FPS. [src/workbench/workbenchStore.ts:37]()
- **`computeTimelineDuration`**: Calculates the total length of the project by finding the `endFrame` of the furthest clip across all tracks (including text clips). [src/workbench/timeline/TimelinePanel.tsx:38]()

**Sources:** [src/workbench/timeline/timelineEdit.ts:21-26](), [src/workbench/timeline/TimelinePanel.tsx:38-60](), [src/workbench/workbenchStore.ts:37]()

---

## Clip Manipulation & Framing

### Drag-and-Drop & Snapping
Clips support dragging and resizing with visual feedback. The snapping system uses "Snap Points" to align clips with the playhead or other clip boundaries.
- **Snapping Logic**: Implemented in `snapping.ts`. It provides a "click" feedback via WAAPI animations when a clip aligns. [src/workbench/timeline/TimelineClip.tsx:63-70]()
- **Resize Tags**: During a trim operation, a floating tag displays the delta frames and the resulting duration (e.g., `+12f · 1.4s`). [src/workbench/timeline/TimelineClip.tsx:34-35](), [src/workbench/timeline/TimelineClip.tsx:118-126]()

### Framing (Contain vs. Cover)
Every clip supports a `framing` property, which dictates how the source asset is mapped to the output aspect ratio.
- **Contain**: Fits the entire asset within the frame.
- **Cover**: Fills the frame, potentially cropping the asset.
- **Implementation**: Managed via `resolveClipFraming` and stored in the `TimelineClip` object. [src/workbench/timeline/timelineEdit.ts:3]()

**Sources:** [src/workbench/timeline/TimelineClip.tsx:30-35](), [src/workbench/timeline/TimelineClip.tsx:63-70](), [src/workbench/timeline/TimelineClip.tsx:118-126](), [src/workbench/timeline/timelineEdit.ts:3]()

---

## Editing Modes & Undo/Redo

The timeline implements a robust state management system to prevent data loss and allow experimentation.

### Scissors Mode (Split)
When `timelineSplitMode` is active, the cursor changes to a "cut" icon. Clicking a clip splits it at the precise frame corresponding to the mouse position. [src/workbench/timeline/TimelinePanel.tsx:101-102](), [src/workbench/timeline/TimelineClip.tsx:28-29]()

### Undo/Redo Stack
Unlike the canvas which uses an event log, the timeline uses a snapshot-based undo/redo stack within the `workbenchStore`.
- **`captureTimelineUndo`**: Called before any destructive or movement-based operation (e.g., `beginDrag`, `beginResize`). [src/workbench/timeline/TimelineClip.tsx:113](), [src/workbench/timeline/TimelineClip.tsx:156]()
- **Keyboard Shortcuts**: `⌘Z` for undo and `⇧⌘Z` for redo are handled in `TimelinePanel`. [src/workbench/timeline/TimelinePanel.tsx:103-106]()

**Sources:** [src/workbench/timeline/TimelinePanel.tsx:101-106](), [src/workbench/timeline/TimelineClip.tsx:28-29](), [src/workbench/timeline/TimelineClip.tsx:113](), [src/workbench/timeline/TimelineClip.tsx:156]()

---

## Text Overlay System

Text clips (Captions and Title Cards) exist on a specialized track and are rendered as an overlay on the video preview.

- **`TimelineTextTrack`**: Manages the lifecycle of `TimelineTextClip` entities. [src/workbench/timeline/TimelineTextTrack.tsx:11-156]()
- **Positioning**: Supports normalized `x, y` coordinates (0-1), allowing text to be moved via a `textOverlayCanvas` that sits on top of the video player. [src/workbench/workbenchStore.ts:36]()
- **Reconciliation**: If a user edits text in the preview overlay, the changes are synchronized back to the `textClips` array in the store. [src/workbench/timeline/TimelineTextTrack.tsx:56-84]()

```mermaid
graph LR
    subgraph "Renderer Process"
        "TimelineTextTrack" -- "Selects" --> "selectedTextClipId"
        "selectedTextClipId" -- "Triggers" --> "TextOverlayCanvas"
        "TextOverlayCanvas" -- "Updates" --> "moveTextClip"
        "moveTextClip" -- "Mutates" --> "TimelineState"
    end

    subgraph "Data Structures"
        "TimelineState" --> "textClips"
        "textClips" --> "TimelineTextClip"
    end
```
**Sources:** [src/workbench/timeline/TimelineTextTrack.tsx:11-156](), [src/workbench/workbenchStore.ts:36](), [src/workbench/workbenchStore.ts:29]()

---

## Asset Integration & Reconciliation

The timeline is tightly coupled with the `AssetPool`, ensuring that if a source node on the canvas is deleted or regenerated, the timeline remains consistent.

### Drag-and-Drop from Canvas
The `handleCanvasStageDrop` function handles three primary sources for the timeline/canvas:
1. **Workspace Files**: Files within the project folder using `nomi-local://`. [src/workbench/generationCanvas/components/canvasStageDrop.test.ts:10-11]()
2. **Asset Library**: Previously generated or imported assets. [src/workbench/timeline/addAssetToTimeline.ts:1-10]()
3. **OS Files**: Raw files from the operating system, which are uploaded via `assetImportAdapter`. [src/workbench/generationCanvas/nodes/clipNodeUpload.ts:37-40]()

### Audio Track Implementation
Audio has been promoted to a "first-class citizen" with its own track. Audio assets dragged from the `AssetLibraryPanel` are placed on the `audioTrack`. [src/workbench/timeline/TimelineTrack.tsx:36-40](), [tests/ux/audio-timeline.walk.mjs:1-4]()

**Sources:** [src/workbench/timeline/TimelineTrack.tsx:36-40](), [src/workbench/timeline/addAssetToTimeline.ts:1-10](), [src/workbench/generationCanvas/nodes/clipNodeUpload.ts:37-40](), [tests/ux/audio-timeline.walk.mjs:1-4]()

---

# Page: Preview & MP4 Export

# Preview & MP4 Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/mockups/2026-06-15-onboarding-checklist.html
- docs/evidence/2026-09-25-agent-panel-tidy/task-center-after-en-details.png
- docs/evidence/2026-09-25-agent-panel-tidy/task-center-after-en.png
- docs/evidence/2026-09-25-agent-panel-tidy/task-center-after-zh-details.png
- docs/evidence/2026-09-25-agent-panel-tidy/task-center-after-zh.png
- docs/evidence/2026-09-25-agent-panel-tidy/task-center-after.json
- docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json
- docs/plan/2026-06-04-timeline-wysiwyg-and-export.md
- docs/plan/2026-06-23-onboarding-journey-tour.md
- docs/plan/2026-09-21-export-text-overlay-cost.md
- docs/plan/2026-09-25-agent-panel-tidy.md
- electron/export/exportJobIpc.test.ts
- electron/export/exportJobs.ts
- electron/export/exportTempInput.test.ts
- electron/export/exportTypes.test.ts
- electron/export/exportTypes.ts
- electron/export/ffmpegCommandBuilder.test.ts
- electron/export/ffmpegCommandBuilder.ts
- electron/export/ffmpegFiltergraph.test.ts
- electron/export/ffmpegFiltergraph.ts
- electron/export/ffmpegGraphPrimitives.ts
- electron/export/ffmpegProgress.test.ts
- electron/export/ffmpegProgress.ts
- electron/export/ffmpegRunner.test.ts
- electron/export/ffmpegRunner.ts
- electron/export/ffmpegTextOverlayGraph.ts
- electron/shared/contracts/exportTypes.ts
- scripts/check-heavy-path.mjs
- scripts/heavy-path-baseline.json
- src/workbench/export/exportApi.test.ts
- src/workbench/export/exportApi.ts
- src/workbench/export/exportTypes.ts
- src/workbench/export/renderManifest.test.ts
- src/workbench/export/renderManifest.ts
- src/workbench/export/timelineWebmExport.ts
- src/workbench/onboarding/OnboardingChecklist.tsx
- src/workbench/onboarding/OnboardingSpotlight.tsx
- src/workbench/onboarding/SplashIntro.tsx
- src/workbench/onboarding/journeyTypewriter.ts
- src/workbench/onboarding/onboardingState.test.ts
- src/workbench/onboarding/onboardingState.ts
- src/workbench/preview/TimelinePreview.tsx
- src/workbench/taskCenter/TaskCenterButton.tsx
- src/workbench/taskCenter/TaskCenterPanel.tsx
- src/workbench/taskCenter/exportJobTaskCenter.ts
- src/workbench/taskCenter/productionRunTaskCenter.test.ts
- src/workbench/taskCenter/productionRunTaskCenter.ts
- src/workbench/taskCenter/taskCenterEntries.test.ts
- src/workbench/taskCenter/taskCenterEntries.ts
- src/workbench/taskCenter/taskCenterProjection.ts
- tests/ux/control-hierarchy-u2.walk.mjs
- tests/ux/design-fidelity.e2e.mjs
- tests/ux/real-media-export-overlay-cost.probe.mjs
- tests/ux/task-center-states.walk.mjs
- tests/ux/window-drag.e2e.mjs

</details>



The **Preview & MP4 Export** system provides a high-fidelity environment for reviewing the timeline and a robust pipeline for generating MP4 files. It transitions from a "What You See Is What You Get" (WYSIWYG) React-based preview to a headless FFmpeg-driven rendering engine.

## Timeline Preview

The `TimelinePreview` component is the central hub for media playback, stage framing, and text overlay editing. It synchronizes multiple media types (video, image, audio) with a single `playheadFrame` source of truth [src/workbench/preview/TimelinePreview.tsx:43-49]().

### Playhead Synchronization
Synchronization between the application playhead and the underlying `<video>` element is handled by a threshold-based effect.
*   **Paused state:** The video is tightly snapped to the playhead (0.04s threshold) to support frame-by-frame scrubbing [src/workbench/preview/TimelinePreview.tsx:29-35]().
*   **Playing state:** The threshold is relaxed (0.3s) to allow the native video clock to drive playback without jitter caused by constant `currentTime` re-assignment [src/workbench/preview/TimelinePreview.tsx:29-35]().

### Stage Framing & Media Layout
The preview stage implements framing logic via `resolveClipFraming` to support `contain` and `cover` modes [src/workbench/preview/TimelinePreview.tsx:9]().
*   **Clip Framing:** Users can pan and zoom media within the stage. Changes are persisted via `setTimelineClipFraming` [src/workbench/preview/TimelinePreview.tsx:78]().
*   **Aspect Ratios:** Supports standard presets (16:9, 9:16, 1:1, etc.) defined in `PREVIEW_RATIOS` [src/workbench/preview/TimelinePreview.tsx:18]().

### Text Overlay Editing
Text clips are rendered as interactive overlays.
*   **Active Resolution:** `resolveActiveTextClipsAtFrame` determines which text nodes are visible at the current playhead [src/workbench/preview/TimelinePreview.tsx:7]().
*   **WYSIWYG Editing:** Users can double-click to edit text or drag to reposition. Snap guides are provided during drag operations [src/workbench/preview/TimelinePreview.tsx:61-66]().

### BGM Playback
Background music is managed by the `usePreviewBgmPlayback` hook, which handles volume, muting, and play/pause state synchronization with the global timeline state [src/workbench/preview/TimelinePreview.tsx:17]().

Sources:
- [src/workbench/preview/TimelinePreview.tsx]()

---

## MP4 Export Pipeline

Nomi uses a multi-stage export pipeline that converts the React-based timeline into a `NomiRenderManifestV1` and executes an FFmpeg process in the Electron main process.

### Export Architecture
The system uses a "Dual-Path" strategy to ensure reliability:
1.  **Filtergraph (Main Path):** FFmpeg reads local asset files directly and constructs a complex filtergraph to reproduce the timeline [src/workbench/export/exportApi.ts:101-109]().
2.  **WebM Recording (Fallback):** If assets cannot be resolved locally, the renderer records the stage to a WebM blob and streams it to the main process for transcoding [src/workbench/export/exportApi.ts:112-131]().

### Natural Language to Code Entity Mapping: Export Workflow

| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| Export Request | `ExportTimelineToMp4Options` | [src/workbench/export/exportApi.ts:17-29]() |
| Rendering Manifest | `NomiRenderManifestV1` | [electron/export/exportManifest.ts]() |
| Job Management | `ExportJobManager` | [electron/export/exportJobs.ts:69]() |
| FFmpeg Execution | `ffmpegRunner` | [electron/export/ffmpegRunner.ts]() |
| Command Building | `buildWebmToMp4Args` | [electron/export/ffmpegCommandBuilder.ts:54]() |

### Export Data Flow Diagram

```mermaid
graph TD
    subgraph "Renderer Process"
        UI["TimelinePreview UI"] -- "exportTimelineToMp4(options)" --> API["src/workbench/export/exportApi.ts::exportTimelineToMp4"]
        API -- "createTimelineExportManifest(options)" --> MANIFEST_BUILD["src/workbench/export/exportApi.ts::createTimelineExportManifest"]
        MANIFEST_BUILD -- "buildRenderManifestRequest()" --> RENDER_MANIFEST["NomiRenderManifestV1"]
        MANIFEST_BUILD -- "renderTextOverlays()" --> TEXT_PNGS["Text Overlay PNGs (base64)"]
        API -- "onJobStarted({ jobId, backend })" --> PREVIEW_EXPORT_STATE["src/workbench/preview/previewExportRequest.ts::publishPreviewExportState"]
        API -- "onProgress({ status, ratio })" --> PREVIEW_EXPORT_STATE
        API -- "exportTimelineToWebm()" --> WEBM_BLOB["WebM Blob"]
        WEBM_BLOB -- "writeTempInput({ jobId, chunk })" --> BRIDGE_WRITE["DesktopBridge.exports.writeTempInput"]
    end

    subgraph "IPC Bridge"
        API -- "desktop.exports.startJob({ projectId, manifest, outputName })" --> BRIDGE_START["DesktopBridge.exports.startJob"]
        BRIDGE_START -- "returns { jobId, backend }" --> API
        BRIDGE_WRITE -- "returns" --> API
        API -- "desktop.exports.finishTempInput({ jobId })" --> BRIDGE_FINISH["DesktopBridge.exports.finishTempInput"]
        BRIDGE_FINISH -- "returns DesktopMp4ExportResult" --> API
        EJM_EVENT["DesktopBridge.exports.onEvent"] -- "event.snapshot.progress" --> API
    end

    subgraph "Main Process"
        BRIDGE_START -- "startExportJob(request)" --> EXPORT_JOBS["electron/export/exportJobs.ts"]
        EXPORT_JOBS -- "new ExportJobManager()" --> EJM["ExportJobManager"]
        EXPORT_JOBS -- "tryBuildFiltergraphExport(manifest, projectId)" --> FILTERGRAPH_PLANNER["electron/export/exportJobs.ts::tryBuildFiltergraphExport"]
        FILTERGRAPH_PLANNER -- "compileFfmpegFiltergraph()" --> FG_PLAN["FfmpegFiltergraphPlan"]
        FILTERGRAPH_PLANNER -- "writeTextOverlayFiles()" --> TEMP_PNG_FILES["Temp PNG Files"]
        FILTERGRAPH_PLANNER -- "probeMediaMetadata()" --> FFPROBE["FFprobe"]

        EXPORT_JOBS -- "backend === 'filtergraph'" --> RENDER_FG["electron/export/ffmpegRunner.ts::renderFiltergraphToMp4"]
        RENDER_FG -- "compileFfmpegFiltergraph()" --> FG_PLAN
        RENDER_FG -- "runFfmpegProcess()" --> FFMPEG_RUNNER["electron/export/ffmpegRunner.ts"]

        EXPORT_JOBS -- "backend === 'webm'" --> TRANSCODE_WEBM["electron/export/ffmpegRunner.ts::transcodeWebmFileToMp4"]
        TRANSCODE_WEBM -- "buildWebmToMp4Args()" --> FFMPEG_COMMAND_BUILDER["electron/export/ffmpegCommandBuilder.ts"]
        TRANSCODE_WEBM -- "runFfmpegProcess()" --> FFMPEG_RUNNER

        FFMPEG_RUNNER -- "spawn(ffmpeg, args)" --> FFMPEG_BIN["FFmpeg Binary"]
        FFMPEG_BIN -- "stderr progress" --> FFMPEG_PROGRESS["electron/export/ffmpegProgress.ts"]
        FFMPEG_PROGRESS -- "parsed progress" --> EJM_EVENT
    end

    style UI fill:#fff,stroke:#333,stroke-width:2px
    style API fill:#fff,stroke:#333,stroke-width:2px
    style MANIFEST_BUILD fill:#fff,stroke:#333,stroke-width:2px
    style RENDER_MANIFEST fill:#fff,stroke:#333,stroke-width:2px
    style TEXT_PNGS fill:#fff,stroke:#333,stroke-width:2px
    style PREVIEW_EXPORT_STATE fill:#fff,stroke:#333,stroke-width:2px
    style WEBM_BLOB fill:#fff,stroke:#333,stroke-width:2px
    style BRIDGE_START fill:#fff,stroke:#333,stroke-width:2px
    style BRIDGE_WRITE fill:#fff,stroke:#333,stroke-width:2px
    style BRIDGE_FINISH fill:#fff,stroke:#333,stroke-width:2px
    style EJM_EVENT fill:#fff,stroke:#333,stroke-width:2px
    style EXPORT_JOBS fill:#fff,stroke:#333,stroke-width:2px
    style EJM fill:#fff,stroke:#333,stroke-width:2px
    style FILTERGRAPH_PLANNER fill:#fff,stroke:#333,stroke-width:2px
    style FG_PLAN fill:#fff,stroke:#333,stroke-width:2px
    style TEMP_PNG_FILES fill:#fff,stroke:#333,stroke-width:2px
    style FFPROBE fill:#fff,stroke:#333,stroke-width:2px
    style RENDER_FG fill:#fff,stroke:#333,stroke-width:2px
    style FFMPEG_RUNNER fill:#fff,stroke:#333,stroke-width:2px
    style TRANSCODE_WEBM fill:#fff,stroke:#333,stroke-width:2px
    style FFMPEG_COMMAND_BUILDER fill:#fff,stroke:#333,stroke-width:2px
    style FFMPEG_BIN fill:#fff,stroke:#333,stroke-width:2px
    style FFMPEG_PROGRESS fill:#fff,stroke:#333,stroke-width:2px
```
Title: MP4 Export Data Flow
Sources:
- [src/workbench/export/exportApi.ts:50-151]()
- [electron/export/exportJobs.ts:100-104]()
- [electron/export/exportJobs.ts:111-129]()
- [electron/export/exportJobs.ts:131-154]()
- [electron/export/ffmpegRunner.ts:145-167]()
- [electron/export/ffmpegFiltergraph.ts]()
- [electron/export/ffmpegCommandBuilder.ts]()
- [electron/export/ffmpegProgress.ts]()
- [src/workbench/preview/previewExportRequest.ts]()

---

## FFmpeg Integration

### ffmpegRunner & Command Builder
The `ffmpegRunner` is responsible for managing the lifecycle of the FFmpeg child process. It handles:
*   **Binary Resolution:** Locates the FFmpeg binary, prioritizing the ASAR-unpacked path to ensure executability [electron/export/ffmpegRunner.ts:106-108](), [electron/export/ffmpegRunner.ts:193-210]().
*   **Progress Parsing:** Reads the FFmpeg `stderr` stream and parses chunks via `parseFfmpegProgressChunk` to provide real-time percentage updates to the UI [electron/export/ffmpegRunner.ts:145-167]().
*   **Execution:** Spawns the process with arguments generated by `ffmpegCommandBuilder.ts` [electron/export/ffmpegRunner.ts:3-6]().

### ffmpegFiltergraph
For the "Filtergraph" path, the system generates a `-filter_complex` string that performs:
*   **Scaling & Padding:** Adjusts assets to the target resolution (e.g., 1080p) while maintaining aspect ratio [electron/export/ffmpegFiltergraph.ts:98-100]().
*   **Overlaying:** Layers video clips, images, and the pre-rendered text overlay PNGs [electron/export/ffmpegFiltergraph.ts:103-107]().
*   **Audio Mixdown:** Combines multiple audio sources into a single AAC stream [electron/export/ffmpegFiltergraph.ts:34-54]().

### Export Job Manager
The `ExportJobManager` tracks active and historical export tasks.
*   **Concurrency Control:** Enforces a per-project lock to prevent multiple simultaneous exports in the same workspace [electron/export/exportJobs.ts:71-78]().
*   **Crash Recovery:** On application restart, it "reaps" orphaned active jobs, marking them as failed to prevent deadlocks [electron/export/exportJobs.ts:71-78]().
*   **Persistence:** Saves job metadata to `.nomi/jobs/` within the project directory [electron/export/exportJobs.ts:31]().

Sources:
- [electron/export/ffmpegRunner.ts]()
- [electron/export/ffmpegFiltergraph.ts]()
- [electron/export/exportJobs.ts]()
- [electron/export/ffmpegCommandBuilder.ts]()
- [electron/export/ffmpegProgress.ts]()

---

## Task Center Job Surfacing

Export jobs are surfaced in the `TaskCenterPanel` to provide users with real-time status updates and control over ongoing exports.
*   **Job Listing:** The `TaskCenterPanel` subscribes to `exportJobs` from the `DesktopBridge` to display a list of active and completed export tasks [src/workbench/taskCenter/TaskCenterPanel.tsx:42]().
*   **Progress Updates:** Progress events from `ffmpegRunner` are relayed via IPC to the renderer, updating the `ExportJobSnapshot` and reflecting in the Task Center UI [src/workbench/taskCenter/TaskCenterPanel.tsx:107]().
*   **Summarization:** `buildExportJobTaskRows` and `summarizeTaskCenterRows` process the raw job data into a user-friendly format, including status, progress, and error messages [src/workbench/taskCenter/TaskCenterPanel.tsx:107](), [src/workbench/taskCenter/taskCenterEntries.ts]().

Sources:
- [src/workbench/taskCenter/TaskCenterPanel.tsx]()
- [src/workbench/taskCenter/taskCenterEntries.ts]()
- [src/workbench/taskCenter/exportJobTaskCenter.ts]()
- [src/workbench/taskCenter/TaskCenterButton.tsx]()

---

## Technical Details

### ASAR Unpacking
Because FFmpeg is an external binary, it cannot be executed directly from within an Electron ASAR archive. The build system is configured to unpack the `@ffmpeg-installer` binaries. The `resolveFfmpegPath` function explicitly replaces `app.asar` with `app.asar.unpacked` in the path string [electron/export/ffmpegRunner.ts:7](), [electron/export/ffmpegRunner.ts:106-108]().

### Quality Presets
The system maps user-facing quality levels to FFmpeg Constant Rate Factor (CRF) values:
| Quality | CRF Value |
| :--- | :--- |
| `small` | 28 |
| `standard` | 23 |
| `high` | 18 |

Sources: [electron/export/ffmpegCommandBuilder.ts:14-18]()

### Onboarding Integration
Successful completion of an export is a milestone in the `OnboardingChecklist`. The `markChecklistStep('exported')` function is called within the export flow to update the user's progress [src/workbench/preview/TimelinePreview.tsx:20](), [src/workbench/onboarding/onboardingState.ts:64-71]().

### Code Entity Space: Key Classes and Functions

| Entity | Role | Location |
| :--- | :--- | :--- |
| `TimelinePreview` | React component for WYSIWYG timeline playback | [src/workbench/preview/TimelinePreview.tsx:51]() |
| `exportTimelineToMp4` | Main entry point for starting an export from the UI | [src/workbench/export/exportApi.ts:72]() |
| `ExportJobManager` | Main process class managing export job state and lifecycle | [electron/export/exportJobs.ts:69]() |
| `ffmpegRunner` | Logic for spawning and monitoring the FFmpeg process | [electron/export/ffmpegRunner.ts:29-47]() |
| `buildWebmToMp4Args` | Generates CLI arguments for FFmpeg | [electron/export/ffmpegCommandBuilder.ts:54]() |
| `resolveFfmpegPath` | Locates the FFmpeg binary in dev and production | [electron/export/ffmpegRunner.ts:193]() |
| `compileFfmpegFiltergraph` | Builds the FFmpeg filtergraph string from a render manifest | [electron/export/ffmpegFiltergraph.ts:13]() |
| `TaskCenterPanel` | React component displaying all active and historical tasks, including exports | [src/workbench/taskCenter/TaskCenterPanel.tsx:48]() |
| `markChecklistStep` | Updates the onboarding checklist progress | [src/workbench/onboarding/onboardingState.ts:64]() |

Sources:
- [src/workbench/preview/TimelinePreview.tsx]()
- [src/workbench/export/exportApi.ts]()
- [electron/export/exportJobs.ts]()
- [electron/export/ffmpegRunner.ts]()
- [electron/export/ffmpegCommandBuilder.ts]()
- [electron/export/ffmpegFiltergraph.ts]()
- [src/workbench/taskCenter/TaskCenterPanel.tsx]()
- [src/workbench/onboarding/onboardingState.ts]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/module-ownership-map.md
- docs/fixes/2026-09-02-archetype-video-registry-derivation.root-cause.json
- docs/fixes/2026-09-02-runway-reference-endpoint-drift.root-cause.json
- docs/fixes/2026-09-26-asset-name-keeps-extension.root-cause.json
- docs/fixes/2026-09-27-reference-image-markup-false-positive.root-cause.json
- docs/handoff/2026-08-30-provider-model-expansion-unified-certification-handoff.md
- docs/integration-certification/model-certification-ledger.json
- docs/plan/2026-06-28-asset-upload-format-single-source.md
- docs/plan/2026-09-26-asset-name-keeps-extension.md
- docs/plan/2026-09-27-reference-image-markup-false-positive.md
- docs/research/2026-09-28-reference-image-markup/prior-art.md
- docs/superpowers/plans/2026-08-31-provider-model-expansion-certification.md
- electron/assets/assetEvents.ts
- electron/assets/assetImportProgress.test.ts
- electron/assets/assetImportProgress.ts
- electron/assets/assetImportSharingViolation.test.ts
- electron/assets/assetPaths.test.ts
- electron/assets/assetPaths.ts
- electron/assets/assetPreview.ts
- electron/assets/localAssetFile.contentType.test.ts
- electron/assets/localAssetFile.multipart-order.test.ts
- electron/assets/localAssetFile.retry.test.ts
- electron/assets/localAssetFile.ts
- electron/assets/localFileImport.ts
- electron/assets/mediaTypes.test.ts
- electron/assets/mediaTypes.ts
- electron/assets/projectArtifactImport.test.ts
- electron/assets/projectAssetImportDedup.test.ts
- electron/assets/projectAssetStore.test.ts
- electron/assets/projectAssetStore.ts
- electron/assets/uploadContentStore.ts
- electron/assets/videoImportNormalize.integration.test.ts
- electron/capabilityCore/generationOutputMaterializer.test.ts
- electron/capabilityCore/mcpInstallDetection.test.ts
- electron/catalog/assetLocalization.test.ts
- electron/catalog/assetLocalization.ts
- electron/catalog/flagshipAudioVideoContracts.test.ts
- electron/catalog/types.ts
- electron/runtime.assets.test.ts
- electron/shared/assets/assetLocalizationEvent.ts
- electron/shared/contracts/mediaImportPolicy.test.ts
- electron/shared/contracts/mediaImportPolicy.ts
- electron/shared/videoCapabilities/seedance25Runway.ts
- electron/tasks/assetUrlExtract.test.ts
- electron/tasks/assetUrlExtract.ts
- electron/workspace/workspaceFileIndex.test.ts
- electron/workspace/workspaceFileIndex.ts
- scripts/check-media-import-owner.mjs
- scripts/check-model-certification-coverage.mjs
- scripts/media-import-owner-baseline.json
- src/media/videoCodecProbe.ts
- src/workbench/assets/AssetLibraryPanel.classify.test.ts
- src/workbench/assets/importAudioToLibrary.test.ts
- src/workbench/assets/importAudioToLibrary.ts
- src/workbench/assets/mediaImportMessage.ts
- src/workbench/generationCanvas/adapters/assetImportNotGenerating.test.ts
- src/workbench/generationCanvas/nodes/NodeImportingOverlay.tsx
- src/workbench/generationCanvas/store/assetImportProgressStore.test.ts
- src/workbench/generationCanvas/store/assetImportProgressStore.ts
- src/workbench/project/projectDefaultName.test.ts
- tests/ux/asset-audio-upload.walk.mjs
- tests/ux/asset-video-preview.walk.mjs
- tests/ux/project-asset-healthcheck.walk.mjs

</details>



The Asset Management system governs the lifecycle of media files (images, videos, and audio) within Nomi. It handles everything from the initial ingestion of local files to the "localization" process required for remote AI vendors to consume local assets. The system is designed around a "Director's Workbench" metaphor, where assets are pooled from various sources (Canvas generations, local project files, and external imports) and made available through a unified reference system.

### Asset Flow Overview

Assets enter the system through three primary channels:
1.  **Generation**: AI models produce results that are saved to the project's generated directory.
2.  **Import**: Users drag-and-drop files from their OS or use the upload button, which copies files into the project's `imported` directory [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:185-189]().
3.  **Project Files**: Existing files within the project workspace are indexed and treated as assets [src/workbench/assets/useAssetPool.ts:34-39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Drags File"]
        Prompt["Prompt Mentions @Asset"]
    end

    subgraph "Code Entity Space"
        AIA["assetImportAdapter"]
        AP["AssetPicker"]
        AL["AssetLibraryPanel"]
        UL["useAssetPool"]
        ALoc["assetLocalization"]
        NL["nomi-local:// protocol"]
    end

    User --> AIA
    AIA -->|Writes to Disk| NL
    NL --> UL
    UL --> AL
    UL --> AP
    Prompt --> AP
    AP -->|Reference| ALoc
    ALoc -->|Upload/Inline| Vendor["AI Vendor API"]
end
```
**Sources**: [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:1-31](), [src/workbench/assets/useAssetPool.ts:1-20](), [electron/catalog/assetLocalization.ts:1-6]()

---

## 8.1 Asset Import & Localization

Nomi uses a custom internal protocol, `nomi-local://`, to refer to files stored within a project's directory [electron/catalog/assetLocalization.ts:8-10](). This allows the UI to reference assets consistently regardless of the absolute path on the user's machine.

**Key Components:**
*   **assetImportAdapter**: Handles the logic for importing images and videos, including dimension probing and creating canvas nodes [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:177-205]().
*   **Asset Localization**: Before sending a request to an AI vendor (like Kie or Apimart), Nomi "localizes" assets. Depending on the vendor's `AssetIngestion` strategy, this involves converting the file to a Base64 string or uploading it to a temporary public URL [electron/catalog/types.ts:39-120](). The `assetLocalization` module [electron/catalog/assetLocalization.ts:1-6]() is responsible for this process, ensuring that local assets are transformed into a format accessible by remote vendors. It also handles content type sniffing from magic bytes to ensure correct media classification, especially for files with ambiguous extensions [electron/catalog/assetLocalization.ts:145-167]().
*   **Sidecar .meta Files**: When assets are generated or imported, Nomi often saves a `.meta` file alongside the binary to store the `originalUrl`, allowing the system to bypass re-uploading if the asset originated from a public URL [electron/assets/localAssetFile.ts:97-101](). This `originalUrl` is trusted for a limited time (`ORIGINAL_URL_TRUST_MS`) to account for temporary public links expiring [electron/catalog/assetLocalization.ts:65-71]().
*   **Asset Directory Layout**: Assets are stored in a content-addressed manner within the project directory, typically under `assets/imported/sha256/<hash>/` [electron/assets/uploadContentStore.ts:41-42](). This ensures stable identity and deduplication.

For details, see [Asset Import & Localization](#8.1).

**Sources**: [electron/catalog/assetLocalization.ts:1-40](), [electron/assets/localAssetFile.ts:55-91](), [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:177-205](), [electron/catalog/types.ts:39-120](), [electron/catalog/assetLocalization.ts:145-167](), [electron/assets/localAssetFile.ts:97-101](), [electron/catalog/assetLocalization.ts:65-71](), [electron/assets/uploadContentStore.ts:41-42]()

---

## 8.2 Asset Library, Picker & References

The reference system allows users to link assets to AI model parameters (e.g., "Reference Image") or mention them inline within text prompts using the `@` symbol.

**Key Components:**
*   **useAssetPool**: A unified selector that merges assets from the `generationCanvasStore` (generated nodes) and `useWorkspaceFiles` (local project files) into a single deduplicated list [src/workbench/assets/useAssetPool.ts:1-20]().
*   **AssetPicker**: A UI component for searching and selecting assets from the pool. It supports filtering by kind (image, video, audio) and displays "Recent" project assets [src/workbench/assets/AssetPicker.tsx:9-25]().
*   **AssetLibraryPanel**: Provides a comprehensive view of all assets in the project, categorized by type (image, video, audio) and source (imported, generated, reference) [src/workbench/assets/AssetLibraryPanel.tsx:103-115](). It also handles the `accept` attribute for file input elements to guide users to supported media types [tests/ux/asset-audio-upload.walk.mjs:88-92]().
*   **Reference Slots**: Models define slots for assets (e.g., `first_frame`). The system projects these references into the final API payload during task execution [electron/catalog/types.ts:187-200]().

```mermaid
graph LR
    subgraph "Data Sources"
        CN["Canvas Nodes (generationCanvasStore)"]
        WF["Workspace Files (workspaceFileIndex)"]
    end

    subgraph "Logic"
        UP["useAssetPool"]
        FA["filterAssets"]
    end

    subgraph "UI Components"
        AP["AssetPicker"]
        ALP["AssetLibraryPanel"]
        AT["AssetTile / AssetThumb"]
    end

    CN --> UP
    WF --> UP
    UP --> FA
    FA --> AP
    FA --> ALP
    AP --> AT
    ALP --> AT
```
**Sources**: [src/workbench/assets/useAssetPool.ts:22-43](), [src/workbench/assets/AssetPicker.tsx:46-60](), [src/workbench/assets/AssetLibraryPanel.tsx:103-115](), [tests/ux/asset-audio-upload.walk.mjs:88-92]()

For details, see [Asset Library, Picker & References](#8.2).

---

## 8.3 Prompt Library

The Prompt Library manages reusable text snippets and complex prompt templates. It provides a way for users to save successful prompts and for the system to seed "Starter Prompts" for various archetypes.

**Key Components:**
*   **promptLibraryStore**: Manages the state of the user's saved prompts and the built-in library.
*   **promptLibrarySeed.json**: A static file containing the initial set of prompts provided with Nomi.
*   **PromptLibraryPanel**: The UI interface for browsing, searching, and applying prompts to the current editor or node.
*   **Snapshot Script**: A utility for maintainers to snapshot the current state of the library into the seed file for distribution.

For details, see [Prompt Library](#8.3).

**Sources**: [Wiki Table of Contents: 8.3]()

---

# Page: Asset Import & Localization

# Asset Import & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/module-ownership-map.md
- docs/audit/2026-09-15-workbench-shell-layout-ownership.md
- docs/audit/2026-09-17-project-session-artifact-boundaries-structure.md
- docs/fixes/2026-08-31-canvas-paste-routing.root-cause.json
- docs/fixes/2026-09-02-archetype-video-registry-derivation.root-cause.json
- docs/fixes/2026-09-02-runway-reference-endpoint-drift.root-cause.json
- docs/fixes/2026-09-12-model-availability-single-owner.root-cause.json
- docs/fixes/2026-09-13-canvas-media-preview-lifecycle.root-cause.json
- docs/fixes/2026-09-14-media-import-single-owner.root-cause.json
- docs/fixes/2026-09-15-generation-shell-bottom-band.root-cause.json
- docs/fixes/2026-09-15-media-kind-single-judgment.root-cause.json
- docs/fixes/2026-09-15-usable-video-models-derived-on-read.root-cause.json
- docs/fixes/2026-09-17-asset-publication-identity.root-cause.json
- docs/fixes/2026-09-17-background-run-project-identity.root-cause.json
- docs/fixes/2026-09-17-interactive-import-project-context.root-cause.json
- docs/fixes/2026-09-17-project-artifact-storage-and-projection.root-cause.json
- docs/fixes/2026-09-17-surface-handler-error-protocol.root-cause.json
- docs/fixes/2026-09-22-keyboard-shortcut-surface-ownership.root-cause.json
- docs/fixes/2026-09-26-asset-name-keeps-extension.root-cause.json
- docs/fixes/2026-09-27-reference-image-markup-false-positive.root-cause.json
- docs/fixes/2026-10-08-canvas-node-input-owner.root-cause.json
- docs/handoff/2026-08-30-provider-model-expansion-unified-certification-handoff.md
- docs/integration-certification/model-certification-ledger.json
- docs/plan/2026-06-28-asset-upload-format-single-source.md
- docs/plan/2026-08-31-canvas-paste-routing-root-cause.md
- docs/plan/2026-09-15-generation-layout-timeline-spans-bottom.md
- docs/plan/2026-09-17-asset-publication-identity.md
- docs/plan/2026-09-17-interactive-import-project-context.md
- docs/plan/2026-09-26-asset-name-keeps-extension.md
- docs/plan/2026-09-27-reference-image-markup-false-positive.md
- docs/research/2026-09-17-pr802/acceptance.md
- docs/research/2026-09-17-pr802/review-disposition.md
- docs/research/2026-09-28-reference-image-markup/prior-art.md
- docs/superpowers/plans/2026-08-31-provider-model-expansion-certification.md
- electron/assets/assetEvents.ts
- electron/assets/assetImportProgress.test.ts
- electron/assets/assetImportProgress.ts
- electron/assets/assetImportSharingViolation.test.ts
- electron/assets/assetPaths.test.ts
- electron/assets/assetPaths.ts
- electron/assets/assetPreview.ts
- electron/assets/assetsIpcSession.test.ts
- electron/assets/localAssetFile.contentType.test.ts
- electron/assets/localAssetFile.multipart-order.test.ts
- electron/assets/localAssetFile.retry.test.ts
- electron/assets/localAssetFile.ts
- electron/assets/localFileImport.ts
- electron/assets/mediaTypes.test.ts
- electron/assets/mediaTypes.ts
- electron/assets/projectArtifactImport.test.ts
- electron/assets/projectAssetImportDedup.test.ts
- electron/assets/projectAssetStore.test.ts
- electron/assets/projectAssetStore.ts
- electron/assets/uploadContentStore.ts
- electron/assets/videoImportNormalize.integration.test.ts
- electron/capabilityCore/generationOutputMaterializer.test.ts
- electron/capabilityCore/mcpInstallDetection.test.ts
- electron/catalog/assetLocalization.test.ts
- electron/catalog/assetLocalization.ts
- electron/catalog/flagshipAudioVideoContracts.test.ts
- electron/catalog/types.ts
- electron/runtime.assets.test.ts
- electron/shared/assets/assetLocalizationEvent.ts
- electron/shared/contracts/mediaImportPolicy.test.ts
- electron/shared/contracts/mediaImportPolicy.ts
- electron/shared/videoCapabilities/seedance25Runway.ts
- electron/tasks/assetUrlExtract.test.ts
- electron/tasks/assetUrlExtract.ts
- electron/workspace/workspaceFileIndex.test.ts
- electron/workspace/workspaceFileIndex.ts
- scripts/check-media-import-owner.mjs
- scripts/check-model-certification-coverage.mjs
- scripts/media-import-owner-baseline.json
- src/media/videoCodecProbe.ts
- src/workbench/ai/composer/AutoGrowTextarea.tsx
- src/workbench/ai/composer/composerAttachmentTypes.ts
- src/workbench/ai/composer/useComposerAttachments.ts
- src/workbench/assets/AssetLibraryPanel.classify.test.ts
- src/workbench/assets/importAudioToLibrary.test.ts
- src/workbench/assets/importAudioToLibrary.ts
- src/workbench/assets/mediaImportMessage.ts
- src/workbench/generationCanvas/adapters/assetImportAdapter.test.ts
- src/workbench/generationCanvas/adapters/assetImportAdapter.ts
- src/workbench/generationCanvas/adapters/assetImportNotGenerating.test.ts
- src/workbench/generationCanvas/adapters/clipboardImagePaste.test.ts
- src/workbench/generationCanvas/adapters/clipboardImagePaste.ts
- src/workbench/generationCanvas/agent/applyCanvasToolCall.artifact.test.ts
- src/workbench/generationCanvas/components/canvasResultDrag.ts
- src/workbench/generationCanvas/components/canvasStageDrop.ts
- src/workbench/generationCanvas/components/useCanvasShortcuts.test.ts
- src/workbench/generationCanvas/components/useCanvasShortcuts.ts
- src/workbench/generationCanvas/nodes/NodeImportingOverlay.tsx
- src/workbench/generationCanvas/nodes/director/DirectorNode.tsx
- src/workbench/generationCanvas/nodes/useNodePanoramaHandlers.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardModal.tsx
- src/workbench/generationCanvas/quickActions/nodeInputActions.ts
- src/workbench/generationCanvas/quickActions/nodeInputActions.upload.test.ts
- src/workbench/generationCanvas/reactFlow/canvasConnectionDropTarget.test.ts
- src/workbench/generationCanvas/store/assetImportProgressStore.test.ts
- src/workbench/generationCanvas/store/assetImportProgressStore.ts
- src/workbench/generationCanvas/store/canvasConnectRegression.test.ts
- src/workbench/generationCanvas/store/canvasGroupMoveActions.ts
- src/workbench/project/projectDefaultName.test.ts
- src/workbench/shortcutSurface.test.ts
- src/workbench/shortcutSurface.ts
- tests/ux/asset-audio-upload.walk.mjs
- tests/ux/asset-video-preview.walk.mjs
- tests/ux/project-asset-healthcheck.walk.mjs
- tests/ux/project-switch-background-run.walk.mjs
- tests/ux/storyboard-film-aspect-passthrough.walk.mjs
- tests/ux/storyboard-model-same-name.walk.mjs

</details>



Asset Management in Nomi handles the ingestion, storage, and transformation of local media (images, videos, and audio) into formats accessible by remote AI vendors. The system uses a specialized internal protocol, `nomi-local://`, and a robust localization pipeline to ensure assets are delivered according to specific vendor capabilities.

## Asset Ingestion & Directory Structure

Assets enter the system through several entry points and are stored within the project's local workspace.

### Import Adapters
The `assetImportAdapter.ts` serves as the primary controller for bringing media into the Generation Canvas. It enforces strict size limits, which are now dynamically determined by the `admitMediaImport` policy rather than hardcoded values [docs/fixes/2026-09-14-media-import-single-owner.root-cause.json:55-60](). This policy considers the media kind and available storage capacity.

### Storage & Sidecar Files
When assets are generated or imported, they are stored in the project directory. For generated assets, Nomi writes a sidecar `.meta` file alongside the binary. This file contains metadata such as the `originalUrl` (the public URL from the vendor), allowing the system to reuse the public link in future requests instead of re-uploading the local file [electron/assets/localAssetFile.ts:96-101](). The sidecar also stores `ageMs` to determine if the `originalUrl` is still fresh, as temporary vendor links can expire [electron/assets/localAssetFile.ts:103-108]().

### Asset Pool合流
The `useAssetPool` hook acts as a single source of truth by merging assets from two sources:
1.  **Canvas Nodes**: Assets currently present as nodes on the Generation Canvas.
2.  **Project Files**: Files existing in the project's file system (accessed via `useWorkspaceFiles`).

Sources: [src/workbench/generationCanvas/adapters/assetImportAdapter.ts](), [electron/assets/localAssetFile.ts](), [docs/fixes/2026-09-14-media-import-single-owner.root-cause.json]()

---

## The nomi-local:// Protocol

Nomi uses a custom URI scheme to reference files within a project's local storage without exposing absolute file system paths to the renderer process.

### Protocol Structure
The URI follows the pattern: `nomi-local://asset/{projectId}/{relativePath}`.

### Resolution Logic
The `absolutePathFromLocalAssetUrl` function resolves these URIs into absolute system paths by:
1.  Verifying the `nomi-local://asset/` prefix [electron/assets/localAssetFile.ts:14-15]().
2.  Decoding the `projectId` and `relativePath` [electron/assets/localAssetFile.ts:21-23]().
3.  Ensuring the file exists within the project's root directory [electron/assets/localAssetFile.ts:28-30]().
The `absolutePathFromLocalAssetUrlAnyProject` function allows resolving `nomi-local://` URLs from any project, not just the current one, to support cross-project asset references [electron/assets/localAssetFile.ts:42-56]().

Sources: [electron/assets/localAssetFile.ts]()

---

## Asset Localization Pipeline

"Localization" is the process of converting a `nomi-local://` asset into a value a remote AI vendor can consume (e.g., a Base64 string or a public URL).

### Data Flow: From Local to Remote
The following diagram illustrates the flow from a Canvas node to a vendor-ready request.

**Asset Localization Sequence**
```mermaid
sequenceDiagram
    participant U as UI (Canvas/Node)
    participant R as Runner (electron/tasks/runner.ts)
    participant AL as assetLocalization.ts
    participant LAF as localAssetFile.ts
    participant V as Vendor API

    U->>R: Request Task (with nomi-local:// URLs)
    R->>AL: resolveLocalAsset(url, strategy)
    AL->>LAF: readNomiLocalAsset(url)
    LAF-->>AL: Buffer + ContentType + originalUrl + ageMs
    alt originalUrl exists and is trusted (ageMs within ORIGINAL_URL_TRUST_MS)
        AL-->>R: Return originalUrl (No upload)
    else Strategy: inline-base64
        AL-->>R: Return data:URI
    else Strategy: upload-multipart / upload-url / upload-stream / upload-presigned / upload-initiate-put / upload-initiate-multipart
        AL->>V: POST/PUT to Vendor Upload Endpoint
        V-->>AL: Response (with public URL)
        AL-->>R: Return Public URL
    end
    R->>V: Final AI Generation Request
```
Sources: [electron/catalog/assetLocalization.ts:88-152](), [electron/assets/localAssetFile.ts:58-91]()

### Ingestion Strategies
The system supports multiple strategies defined in `AssetIngestion` to accommodate different vendor requirements [electron/catalog/types.ts:53-172]():

| Strategy | Description |
| :--- | :--- |
| `inline-base64` | Converts the file to a Data URI. No network upload required. |
| `none` | Vendor does not accept local assets; explicit error if attempted. |
| `upload-url` | Posts Base64 data to a vendor's upload endpoint to get a temporary public URL. |
| `upload-multipart` | Performs a standard `multipart/form-data` binary upload. |
| `upload-stream` | Optimized for large files (videos); uses binary streams for KIE-style uploads. |
| `upload-presigned` | Two-step upload: initialize with JSON, then upload bytes to a presigned URL. |
| `upload-initiate-put` | Two-step upload: initialize with JSON, then PUT bytes to a signed URL. |
| `upload-initiate-multipart` | Two-step upload: initialize with JSON, then multipart upload to a signed URL. |
| `anon-chain` | A fallback chain of anonymous public hosts (e.g., Litterbox) used when no vendor key is provided [electron/catalog/assetLocalization.ts:31-32](). |

Sources: [electron/catalog/types.ts:53-172](), [electron/catalog/assetLocalization.ts:31-32]()

### Asset Import Progress
The `assetImportProgress.ts` module manages the progress reporting for asset imports. When a file is copied, `createAssetImportProgressReporter` is used to create a reporter that announces the import, reports byte progress, and finalizes the process [electron/assets/localFileImport.ts:99-122](). This allows the UI to display real-time progress, including a preview URL for the importing asset [electron/assets/localFileImport.ts:108-110]().

Sources: [electron/assets/assetImportProgress.ts](), [electron/assets/localFileImport.ts:99-122]()

---

## UI Components & Interaction

### Canvas Stage Drop
The `handleCanvasStageDrop` function in `canvasStageDrop.ts` is the central entry point for drag-and-drop operations onto the canvas. It handles three distinct sources:
1.  **Workspace Files**: Directly references files using `nomi-local://` [src/workbench/generationCanvas/components/canvasStageDrop.ts:7-10]().
2.  **Asset Library**: Reuses existing `renderUrl` references [src/workbench/generationCanvas/components/canvasStageDrop.ts:11-15]().
3.  **OS Files**: Triggers the `assetImportAdapter` to copy files into the project and upload them [src/workbench/generationCanvas/components/canvasStageDrop.ts:18-18]().
The `importLocalMediaFilesToGenerationCanvas` function within `assetImportAdapter.ts` is responsible for processing these local files, creating canvas nodes, and handling the actual file import to the project asset store [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:18-18]().

### Clipboard Paste
The `clipboardImagePaste.ts` module handles pasting media from the clipboard onto the canvas. It can extract both files and URLs from the clipboard [src/workbench/generationCanvas/adapters/clipboardImagePaste.ts:5-6](). `pasteClipboardMediaToGenerationCanvas` orchestrates the import process, using `importWorkbenchLocalAssetFile` for local files and `importRemoteUrl` for remote URLs [src/workbench/generationCanvas/adapters/clipboardImagePaste.ts:16-16]().

### Project Asset Store
The `projectAssetStore.ts` module is responsible for persisting assets to disk. It handles:
*   **Content-addressed storage**: Assets are stored based on their content hash [electron/assets/projectAssetStore.ts:2-2]().
*   **Metadata**: Stores `LocalAssetRecord` objects containing asset details like URL, path, content type, and size [electron/assets/projectAssetStore.ts:42-57]().
*   **Content Type Resolution**: Determines the effective content type of a stored file, first by extension, then by sniffing magic bytes, to ensure accuracy [electron/assets/projectAssetStore.ts:60-96]().
*   **Validation**: Validates structured assets like GLB files [electron/assets/projectAssetStore.ts:98-99]() and verifies generated media decodes correctly [electron/assets/projectAssetStore.ts:110-134]().

Sources: [src/workbench/generationCanvas/components/canvasStageDrop.ts](), [src/workbench/generationCanvas/adapters/clipboardImagePaste.ts](), [electron/assets/projectAssetStore.ts]()

---

## Technical Entity Mapping

The following diagram bridges the high-level concepts to the specific code entities responsible for asset management.

**Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Import["Asset Import"]
        Protocol["Local Protocol"]
        Localization["Localization"]
        Storage["Storage"]
        UI["User Interface"]
    end

    subgraph "Code Entity Space"
        Adapter["assetImportAdapter.ts::importLocalMediaFilesToGenerationCanvas"]
        CanvasDrop["canvasStageDrop.ts::handleCanvasStageDrop"]
        ClipboardPaste["clipboardImagePaste.ts::pasteClipboardMediaToGenerationCanvas"]
        LocalFile["localAssetFile.ts::readNomiLocalAsset"]
        Ingestion["electron/catalog/types.ts::AssetIngestion"]
        ALoc["electron/catalog/assetLocalization.ts::localizeAssetsForVendor"]
        PathHelper["electron/assets/assetPaths.ts"]
        ProjectAssetStore["electron/assets/projectAssetStore.ts"]
        MediaImportPolicy["electron/shared/contracts/mediaImportPolicy.ts::admitMediaImport"]
        AssetImportProgress["electron/assets/assetImportProgress.ts"]
    end

    UI --> CanvasDrop
    UI --> ClipboardPaste
    CanvasDrop --> Adapter
    ClipboardPaste --> Adapter
    Adapter --> MediaImportPolicy
    Adapter --> ProjectAssetStore
    Adapter --> AssetImportProgress
    ProjectAssetStore --> LocalFile
    ProjectAssetStore --> PathHelper
    LocalFile --> ALoc
    ALoc --> Ingestion
    ALoc --> LocalFile
    ALoc --> MediaImportPolicy
    Protocol --> LocalFile
    Protocol --> PathHelper
    Storage --> ProjectAssetStore
```
Sources: [src/workbench/generationCanvas/adapters/assetImportAdapter.ts](), [electron/assets/localAssetFile.ts](), [electron/catalog/assetLocalization.ts](), [electron/catalog/types.ts](), [src/workbench/generationCanvas/components/canvasStageDrop.ts](), [src/workbench/generationCanvas/adapters/clipboardImagePaste.ts](), [electron/assets/projectAssetStore.ts](), [electron/shared/contracts/mediaImportPolicy.ts](), [electron/assets/assetImportProgress.ts]()

### Key Functions Reference

| Function | File | Purpose |
| :--- | :--- | :--- |
| `localizeAssetsForVendor` | `assetLocalization.ts` | Orchestrates the localization of all local assets in a request body for a specific vendor [electron/catalog/assetLocalization.ts:290-290](). |
| `readNomiLocalAsset` | `localAssetFile.ts` | Reads bytes and sidecar metadata (including `originalUrl` and `ageMs`) from the disk for a `nomi-local://` URL [electron/assets/localAssetFile.ts:58-122](). |
| `importLocalMediaFilesToGenerationCanvas` | `assetImportAdapter.ts` | Handles the OS-to-Project file copy, admission checks, and node creation for files dropped onto the canvas [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:299-299](). |
| `collectLocalAssetUrls` | `assetLocalization.ts` | Recursively finds all `nomi-local://` and `data:` URIs in a JSON structure [electron/catalog/assetLocalization.ts:116-121](). |
| `admitMediaImport` | `mediaImportPolicy.ts` | The authoritative gate for media import, checking against media kind, size, and storage capacity [electron/shared/contracts/mediaImportPolicy.ts:43-43](). |
| `copyFileWithProgress` | `assetImportProgress.ts` | Copies a file from a source path to a destination path, reporting progress [electron/assets/assetImportProgress.ts:10-10](). |
| `persistUploadBytes` | `uploadContentStore.ts` | Stores raw bytes to the content-addressed asset store [electron/assets/uploadContentStore.ts:10-10](). |

Sources: [electron/catalog/assetLocalization.ts](), [electron/assets/localAssetFile.ts](), [src/workbench/generationCanvas/adapters/assetImportAdapter.ts](), [electron/shared/contracts/mediaImportPolicy.ts](), [electron/assets/assetImportProgress.ts](), [electron/assets/uploadContentStore.ts]()

---

# Page: Asset Library, Picker & References

# Asset Library, Picker & References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-08-asset-provenance-bucket.root-cause.json
- docs/lessons/unwired-walks-rot-as-a-batch.md
- docs/plan/2026-09-06-canvas-frame-tool.md
- docs/qa/2026-09-08-find-reference-walkthrough.md
- src/i18n/locales/assetLibrary.ts
- src/workbench/assets/AssetLibraryPanel.tsx
- src/workbench/assets/AssetLibraryPanelParts.test.ts
- src/workbench/assets/AssetLibraryPanelParts.tsx
- src/workbench/assets/AssetLibraryToolbar.tsx
- src/workbench/assets/AssetMentionChip.tsx
- src/workbench/assets/AssetMentionNode.tsx
- src/workbench/assets/AssetMentionSuggestion.ts
- src/workbench/assets/AssetMentionSuggestionList.tsx
- src/workbench/assets/AssetPicker.tsx
- src/workbench/assets/AssetReference.tsx
- src/workbench/assets/AssetTile.test.ts
- src/workbench/assets/AssetTile.tsx
- src/workbench/assets/FindReferencePanel.tsx
- src/workbench/assets/FindReferenceSection.tsx
- src/workbench/assets/PromptEditor.tsx
- src/workbench/assets/assetLibraryDrag.ts
- src/workbench/assets/assetLibraryUsage.test.ts
- src/workbench/assets/assetLibraryUsage.ts
- src/workbench/assets/assetPickerUpload.test.ts
- src/workbench/assets/assetPickerUpload.ts
- src/workbench/assets/assetTypes.test.ts
- src/workbench/assets/assetTypes.ts
- src/workbench/assets/promptEditorContent.test.ts
- src/workbench/assets/promptEditorContent.ts
- src/workbench/assets/promptEditorSkeleton.ts
- src/workbench/assets/promptMentions.test.ts
- src/workbench/assets/promptMentions.ts
- src/workbench/assets/useAllProjectAssets.ts
- src/workbench/assets/useAssetFolders.ts
- src/workbench/assets/useAssetPool.ts
- src/workbench/creation/storyboard/StoryboardHoverPreview.tsx
- src/workbench/creation/storyboard/shotRow/PromptSkeletonSegments.test.ts
- src/workbench/creation/storyboard/shotRow/PromptSkeletonSegments.tsx
- src/workbench/generationCanvas/model/canvasReferenceConnection.mention.test.ts
- src/workbench/generationCanvas/model/canvasReferenceConnection.ts
- src/workbench/generationCanvas/nodes/mentionCandidates.test.ts
- src/workbench/generationCanvas/nodes/mentionCandidates.ts
- src/workbench/generationCanvas/nodes/useNodeMentionSource.ts
- src/workbench/generationCanvas/reactFlow/selectionToolbarPlacement.test.ts
- src/workbench/generationCanvas/reactFlow/selectionToolbarPlacement.ts
- src/workbench/generationCanvas/store/canvasNodeProjection.test.ts
- src/workbench/generationCanvas/store/canvasNodeProjection.ts
- src/workbench/preview/TimelineTransitionLayer.tsx
- tests/ux/archetype-modebar.e2e.mjs
- tests/ux/canvas-frame-real-task.walk.mjs
- tests/ux/find-reference.walk.mjs
- tests/ux/mention-scope.walk.mjs
- tests/ux/storyboard-strategy-no-model.walk.mjs
- tests/ux/storyboard-strategy-resolve.walk.mjs
- tests/ux/storyboard-table-phasec.walk.mjs

</details>



This page details the Asset Library, Asset Picker, and the system for managing asset references within Nomi. It covers how users interact with assets, how assets are linked to AI generation nodes, and the underlying mechanisms that ensure consistent and capability-driven asset usage.

## 1. System Overview

The system provides a unified interface for selecting assets, managing "Reference Slots" based on model capabilities, and projecting these references into final API parameters. It supports three primary interaction paths:
1.  **Direct Upload/Selection**: Using the `AssetPicker` UI.
2.  **Canvas Graph Edges**: Connecting nodes via reference edges (e.g., `first_frame`, `image_ref`).
3.  **Inline Mentions**: Using `@-mentions` within text prompts to refer to specific assets.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `AssetLibraryPanel` | The main asset management interface, accessible via a sidebar tab. | [src/workbench/assets/AssetLibraryPanel.tsx:10-11]() |
| `FindReferencePanel` | A panel for searching external reference materials (e.g., from Douyin/TikTok). | [src/workbench/assets/FindReferencePanel.tsx]() |
| `AssetPicker` | Popover UI for searching and selecting assets from the project pool or local disk. | [src/workbench/assets/AssetPicker.tsx:9-12]() |
| `AssetReference` | Slot-based container that renders tiles for single or array-based references. | [src/workbench/assets/AssetReference.tsx:8-15]() |
| `AssetTile` | Individual thumbnail preview for an asset, supporting removal and drag-reordering. | [src/workbench/assets/AssetTile.tsx]() |
| `useAssetPool` | Hook to fetch and filter assets available in the current project context, deduplicating canvas nodes and project files. | [src/workbench/assets/useAssetPool.ts:1-2]() |

**Sources:** [src/workbench/assets/AssetReference.tsx:8-47](), [src/workbench/assets/AssetPicker.tsx:9-25](), [src/workbench/assets/AssetLibraryPanel.tsx:1-8](), [src/workbench/assets/useAssetPool.ts:1-2]()

## 2. Data Flow: From Asset to Model Input

The following diagram illustrates how a physical file or a canvas node result is resolved into a structured reference for an AI model.

### Natural Language Space to Code Entity Space Mapping

Title: Asset Resolution Pipeline
```mermaid
graph TD
    subgraph "User Interaction (Natural Language Space)"
        U1["'Connect this image as the first frame'"]
        U2["'Upload a character reference'"]
        U3["'Type @character1 in the prompt'"]
        U4["'Browse assets in the Asset Library'"]
        U5["'Search for external references'"]
    end

    subgraph "Code Entity Space (System Logic)"
        E1["GenerationCanvasEdge (mode: 'first_frame')"]
        E2["Node.meta.referenceImageUrls (Array)"]
        E3["AssetMention (Tiptap Extension)"]
        E4["AssetLibraryPanel (UI)"]
        E5["FindReferencePanel (UI)"]
        
        R1["resolveMentionReference()"]
        R2["createMentionSelect()"]
        R3["buildArchetypeInputParams()"]
        R4["useAssetPool()"]
        R5["materializeAssetLibraryItems()"]
        
        A1["MODEL_ARCHETYPES (e.g., 'kling-v3')"]
    end

    U1 --> E1
    U2 --> E2
    U3 --> E3
    U4 --> E4
    U5 --> E5
    
    E1 --> R1
    E2 --> R1
    A1 --> R1
    
    E3 --> R2
    R1 --> R2
    E4 --> R4
    E5 --> R5
    
    R2 --> R3
    R4 --> R3
    R5 --> R3
    
    R3 --> OUT["Final API JSON (e.g., image_urls: [...])"]
```
**Sources:** [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:12-13](), [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:47-50](), [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:126-130](), [src/workbench/assets/AssetLibraryPanel.tsx:10-11](), [src/workbench/assets/FindReferencePanel.tsx](), [src/workbench/assets/useAssetPool.ts:1-2]()

## 3. The Reference Slot System

Nomi uses a capability-driven slot system. Instead of hardcoding UI for every model, the system inspects the node's `Archetype` and `Mode` to determine what inputs are valid.

### Slot Types and Resolution
Slots are categorized by their `form` (`single` or `array`) and `accept` (e.g., `image`, `video`, `audio`). The `AssetSlot` type defines these properties, along with `label`, `key`, `persistAsEdge`, `numbered`, and an optional `max` capacity. [src/workbench/assets/AssetReference.tsx:17-26]()

*   **Single Slots**: Used for specific semantic roles like `first_frame` or `last_frame`. Rendered individually.
*   **Array Slots**: Used for multi-asset references (e.g., Character/Style references). These are typically merged into a single row of tiles with a "+" button to add more. [src/workbench/assets/AssetReference.tsx:135-136]()
*   **Ordering Rule**: The `finalIndexOrUndo` function in `createMentionSelect` ensures that after an asset is added, its final 1-based index is retrieved, accounting for slot ordering and potential empty positions. [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:75-90]()

### Capacity System
The system enforces `slot.max` constraints. If a user attempts to add more assets than a slot supports, the UI will reflect this.

| Logic Point | Behavior | File Reference |
| :--- | :--- | :--- |
| Connection Check | `resolveMentionReference` checks if a new reference can be accommodated, reporting reasons like `full` or `blocked_by_frame_edges`. [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:56-61]() |
| UI Dimming | `atLimitKinds` in `AssetPicker` greys out types that are full. [src/workbench/assets/AssetPicker.tsx:53-54]() |
| Occupied Count | `occupiedOf` in `AssetReference` prioritizes `occupiedByKey` (which includes pending edges) over just the number of displayed URLs to determine capacity. [src/workbench/assets/AssetReference.tsx:78-83]()

**Sources:** [src/workbench/assets/AssetReference.tsx:17-26](), [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:56-61](), [src/workbench/assets/AssetPicker.tsx:53-54](), [src/workbench/assets/AssetReference.tsx:78-83]()

## 4. Asset Mentions (@-references)

Nomi allows users to reference assets directly within the text prompt using the `@` symbol. This creates a `data-asset-mention` chip in the Tiptap editor.

### Implementation Details
*   **PromptEditor**: The `PromptEditor` component uses a Tiptap extension `AssetMention` to handle inline asset references. [src/workbench/assets/PromptEditor.tsx:10-11]()
*   **Suggestion List**: Typing `@` triggers `createAssetMentionSuggestion`, which provides a list of `MentionSuggestionItem`s. These items are grouped by `current`, `canvas`, `library`, and `upload`. [src/workbench/assets/PromptEditor.tsx:120-125](), [src/workbench/assets/AssetMentionSuggestionList.tsx:21-25]()
*   **`createMentionSelect`**: This function handles the action when a user selects an item from the suggestion list. It ensures that the selected asset is properly linked, potentially creating a new edge or adding it to a reference slot. It also handles cross-project asset copying. [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:47-130]()
*   **Chip Encoding**: `encodeMention` converts asset URLs into a persistent `@[asset:url]` format within the prompt string. [src/workbench/assets/PromptEditor.tsx:27-28]()
*   **Synchronization**: If an asset is removed from a reference slot, the corresponding mention in the prompt is automatically purged to prevent "dead" references in the final API call. This is handled by `finalIndexOrUndo` which reverts changes if the reference isn't truly established. [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:75-90]()

Title: Mention Synchronization Flow
```mermaid
sequenceDiagram
    participant U as User
    participant PE as PromptEditor (Tiptap)
    participant GCS as GenerationCanvasStore
    participant NMS as useNodeMentionSource
    participant AMSL as AssetMentionSuggestionList

    U->>PE: Types "@"
    PE->>NMS: getCandidates(query)
    NMS->>GCS: Query current/canvas/library assets
    GCS-->>NMS: Returns asset data
    NMS-->>PE: Returns MentionSuggestionItem[]
    PE->>AMSL: Renders suggestion list
    AMSL->>U: Displays suggestions (e.g., "Character 1")
    U->>AMSL: Selects "Character 1"
    AMSL->>PE: command(item)
    PE->>NMS: onMentionSelect(item)
    NMS->>NMS: createMentionSelect() logic
    NMS->>GCS: updateNode (e.g., add to meta.referenceImageUrls)
    NMS->>NMS: finalIndexOrUndo() (verifies actual insertion)
    NMS-->>PE: Returns final 1-based index
    PE->>PE: Inserts <span data-asset-mention> chip with index
    
    Note over U,GCS: Later, User removes the asset tile from the node
    U->>GCS: Disconnects edge or removes from meta
    GCS->>PE: Triggers PromptEditor re-render (value change)
    PE->>PE: Re-evaluates prompt content, removes orphaned chips
```
**Sources:** [src/workbench/assets/PromptEditor.tsx:10-11](), [src/workbench/assets/PromptEditor.tsx:120-125](), [src/workbench/assets/AssetMentionSuggestionList.tsx:21-25](), [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:47-130](), [src/workbench/assets/PromptEditor.tsx:27-28](), [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:75-90]()

## 5. Parameter Projection (`buildArchetypeInputParams`)

The final step before sending a request to a vendor is projecting the assets into the specific schema required by the model archetype.

1.  **Context Collection**: Gathers URLs for all referenced nodes.
2.  **Slot Mapping**: Iterates through the `ArchetypeMeta` definitions.
3.  **URL Prioritization**: Resolves URLs using `providerUrl || result.url || thumbnailUrl`. This ensures that even if a local result isn't available, a cloud provider's URL can be used.
4.  **Character Indexing**: For array slots, it assigns `character1`, `character2`, etc., based on the resolved order from `resolveReferenceSlots`.

**Sources:** [src/workbench/generationCanvas/nodes/useNodeMentionSource.ts:75-90]() (indirectly, as it ensures correct indexing), [src/workbench/generationCanvas/model/canvasReferenceConnection.ts]() (for `resolveMentionReference` which informs slot mapping).

## 6. UI Components: `AssetLibraryPanel`, `FindReferencePanel`, `AssetPicker` & `AssetTile`

### AssetLibraryPanel
This is the primary interface for managing project assets.
*   **Purpose**: Displays all assets in the current project, deduplicated from canvas nodes and project files using `useAssetPool`. [src/workbench/assets/AssetLibraryPanel.tsx:1-8](), [src/workbench/assets/AssetLibraryPanel.tsx:137-138]()
*   **Features**: Includes filtering by kind (`image`, `video`, `audio`, `model3d`) and provenance (`mine`, `reference`), search, folder management, and bulk actions. [src/workbench/assets/AssetLibraryPanelParts.tsx:128-159](), [src/workbench/assets/AssetLibraryPanel.tsx:120-126]()
*   **Drag & Drop**: Supports dragging assets from the library onto the canvas or into folders. [src/workbench/assets/AssetLibraryPanel.tsx:20-21]()
*   **Upload**: Provides an upload mechanism (`UPLOAD_ACCEPT`) for various media types. [src/workbench/assets/AssetLibraryPanel.tsx:70-71]()

### FindReferencePanel
This panel allows users to search for external reference materials, primarily from platforms like Douyin or TikTok.
*   **Integration**: It uses `tikhub.io` for parsing share links and fetching watermark-free videos. [src/i18n/locales/assetLibrary.ts:64-79]()
*   **Workflow**: Users can paste share links or enter product keywords to find relevant content. Results can then be added to the project's asset library. [src/i18n/locales/assetLibrary.ts:80-81]()

### AssetPicker
A compact popover interface used to select assets, typically invoked from a node's parameter controls.
*   **Sources**: Displays assets from the canvas (`canvasAssets`) and recent project assets (`projectAssets`). [src/workbench/assets/AssetPicker.tsx:59-60]()
*   **Filtering**: Accepts an `AssetKind[]` to limit selectable types and supports text-based search. [src/workbench/assets/AssetPicker.tsx:18-18](), [src/workbench/assets/AssetPicker.tsx:57-57]()
*   **Upload**: Includes an inline upload area for quick file additions. [src/workbench/assets/AssetPicker.tsx:127-136]()
*   **Capacity Awareness**: Dims items of `AssetKind` that have reached their slot capacity (`atLimitKinds`). [src/workbench/assets/AssetPicker.tsx:53-54]()

### AssetTile
Renders the individual asset preview.
*   **Visuals**: Displays a thumbnail (`AssetThumb`) with an optional 1-based `index` badge (e.g., for `character1`) or a `tag` (e.g., "首帧"). [src/workbench/assets/AssetTile.tsx:81-84]()
*   **`AssetThumb`**: Provides polymorphic rendering based on `AssetKind`: image (thumbnail), video (cover + play icon), audio (waveform), 3D model (cube icon). [src/workbench/assets/AssetTile.tsx:133-172]()
*   **Interactions**: Supports `onRemove` (trash icon) and `onClick` (to insert `@` chip). [src/workbench/assets/AssetTile.tsx:85-88]()
*   **Hover Zoom**: Implements a delayed hover effect to show a larger preview of the asset. [src/workbench/assets/AssetTile.tsx:28-71]()
*   **Drag & Drop**: Implements native HTML5 `draggable` for reordering items within an array slot. [src/workbench/assets/AssetTile.tsx:89-90]()

**Sources:** [src/workbench/assets/AssetLibraryPanel.tsx:1-8](), [src/workbench/assets/AssetLibraryPanel.tsx:137-138](), [src/workbench/assets/AssetLibraryPanelParts.tsx:128-159](), [src/workbench/assets/AssetLibraryPanel.tsx:120-126](), [src/workbench/assets/AssetLibraryPanel.tsx:20-21](), [src/workbench/assets/AssetLibraryPanel.tsx:70-71](), [src/i18n/locales/assetLibrary.ts:64-79](), [src/i18n/locales/assetLibrary.ts:80-81](), [src/workbench/assets/AssetPicker.tsx:59-60](), [src/workbench/assets/AssetPicker.tsx:18-18](), [src/workbench/assets/AssetPicker.tsx:57-57](), [src/workbench/assets/AssetPicker.tsx:127-136](), [src/workbench/assets/AssetPicker.tsx:53-54](), [src/workbench/assets/AssetTile.tsx:81-84](), [src/workbench/assets/AssetTile.tsx:133-172](), [src/workbench/assets/AssetTile.tsx:85-88](), [src/workbench/assets/AssetTile.tsx:28-71](), [src/workbench/assets/AssetTile.tsx:89-90]()

---

# Page: Prompt Library

# Prompt Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-09-model-unresolvable-query.root-cause.json
- docs/fixes/2026-09-09-query-op-empty-success.root-cause.json
- docs/plan/2026-08-11-unrecognized-task-status-root-fix.md
- electron/desktopLocale.ts
- electron/i18n.ts
- electron/promptLibrary/userPromptStore.test.ts
- electron/promptLibrary/userPromptStore.ts
- electron/shared/taskStatus.ts
- electron/tasks/modelUnresolvableQuery.test.ts
- electron/tasks/queryOpEmptySuccess.test.ts
- electron/tasks/responseParsing.test.ts
- electron/tasks/responseParsing.ts
- electron/tasks/taskResultQuery.ts
- electron/tasks/unrecognizedTaskStatus.test.ts
- electron/tasks/unrecognizedTaskStatusQuery.test.ts
- src/i18n/locales/libraries.ts
- src/workbench/api/taskApi.terminalOnly.test.ts
- src/workbench/api/taskApi.ts
- src/workbench/generationCanvas/agent/shotVerify.test.ts
- src/workbench/generationCanvas/agent/shotVerify.ts
- src/workbench/generationCanvas/agent/shotVerifyRunner.ts
- src/workbench/generationCanvas/model/canvasFrameBounds.test.ts
- src/workbench/generationCanvas/model/canvasFrameBounds.ts
- src/workbench/generationCanvas/model/frameTimelinePlan.test.ts
- src/workbench/generationCanvas/model/frameTimelinePlan.ts
- src/workbench/generationCanvas/model/generationCanvasSchema.ts
- src/workbench/generationCanvas/model/generationCanvasTypes.ts
- src/workbench/generationCanvas/runner/catalogTaskResultParse.ts
- src/workbench/promptLibrary/PromptCard.tsx
- src/workbench/promptLibrary/PromptLibraryPanel.tsx
- src/workbench/promptLibrary/PromptPreviewOverlay.tsx
- src/workbench/promptLibrary/UserPromptCard.tsx

</details>



The Prompt Library is a dual-source repository providing both curated "Nomi Featured" prompts from external public repositories and a persistent "My Library" for user-created prompts. It implements a multi-layer caching strategy with a local snapshot fallback to ensure the library remains populated even in offline or network-restricted environments.

## System Architecture

The Prompt Library follows a split-process architecture where the Electron main process handles data aggregation, persistence, and network fetching, while the React renderer process manages UI state, filtering, and canvas integration.

### Data Flow and Persistence
The system distinguishes between two origins:
1.  **Public (Nomi Featured):** Aggregated from multiple GitHub repositories defined in `promptSources.ts`. It uses a 1-hour TTL memory cache and an atomic disk cache in the user data directory [electron/promptLibrary/promptLibraryStore.ts:4-6]().
2.  **User (My Library):** The first user-level (cross-project) storage in Nomi. It persists to `prompt-library-user.json` in the settings root, allowing prompts to be reused across different projects [electron/promptLibrary/userPromptStore.ts:10-18]().

### Prompt Library Data Flow
```mermaid
graph TD
    subgraph "Main Process (Electron)"
        A["promptLibraryStore"] -- "Aggregates" --> B["Public Sources (GitHub)"]
        A -- "Fallbacks" --> C["promptLibrarySeed.json"]
        D["userPromptStore"] -- "CRUD" --> E["prompt-library-user.json"]
        F["promptLibraryIpc"] -- "Exposes" --> G["IPC Channels"]
    end

    subgraph "Renderer Process (React)"
        H["promptLibraryApi"] -- "Invokes IPC" --> G
        I["usePromptLibrary / useUserPrompts"] -- "Consumes" --> H
        J["PromptLibraryPanel"] -- "Renders" --> I
        J -- "Actions" --> K["Generation Canvas Store"]
    end

    B -- "hardenedFetchText" --> L["External Network"]
    K -- "addNode()" --> M["Canvas Node"]
```
Sources: [electron/promptLibrary/promptLibraryStore.ts:86-112](), [electron/promptLibrary/promptLibraryIpc.ts:8-57](), [src/workbench/api/promptLibraryApi.ts:56-99](), [src/workbench/promptLibrary/PromptLibraryPanel.tsx:112-123]()

---

## Core Components

### 1. Main Process: Prompt Aggregation
The `promptLibraryStore` manages the lifecycle of public prompts. It attempts to fetch from GitHub via `hardenedFetchText` (supporting proxy inheritance) [electron/promptLibrary/promptLibraryStore.ts:4-6](). If fetching fails or the app is offline, it hydrates from a local disk cache (`prompt-library-cache.json`) [electron/promptLibrary/promptLibraryStore.ts:37-45](). If both fail, it returns the `PROMPT_LIBRARY_SEED` [electron/promptLibrary/promptLibraryStore.ts:105-107]().

### 2. User Prompt Management
`userPromptStore.ts` provides the CRUD logic for "My Library".
-   **Storage:** `prompt-library-user.json` in the user's settings directory [electron/promptLibrary/userPromptStore.ts:10-18]().
-   **Operations:** Supports `addUserPrompt`, `updateUserPrompt`, and `deleteUserPrompt` with atomic file writes [electron/promptLibrary/userPromptStore.ts:48-85]().
-   **Ordering:** Prompts are sorted by `updatedAt` so that recently created or edited items appear first [electron/promptLibrary/userPromptStore.ts:43-46]().

### 3. UI Layer: Gallery and Interaction
-   **PromptLibraryPanel:** The main modal interface. It uses `@tanstack/react-virtual` for high-performance rendering of large prompt sets [src/workbench/promptLibrary/PromptLibraryPanel.tsx:8-20](). It handles responsive grid calculations based on `MIN_CARD_WIDTH` [src/workbench/promptLibrary/PromptLibraryPanel.tsx:74-78]().
-   **PromptCard:** Displays a 4:3 aspect ratio card with a media cover (image or video) and a gradient title overlay [src/workbench/promptLibrary/PromptCard.tsx:18-28]().
-   **PromptPreviewOverlay:** A detailed view that uses a FLIP (First, Last, Invert, Play) animation to expand from the selected card's position to the center of the screen [src/workbench/promptLibrary/PromptPreviewOverlay.tsx:17-47]().

---

## Implementation Details

### Snapshot Generation
To ensure the library is never empty upon first launch or in restricted network environments, a snapshot script is used during the build process.

| Entity | Role |
| :--- | :--- |
| `snapshot-prompt-library.ts` | A Node.js script that fetches a subset (cap: 30) of prompts from public sources and writes them to a JSON file [scripts/snapshot-prompt-library.ts:14-16](). |
| `promptLibrarySeed.json` | The static asset bundled with the application containing the "floor" data [electron/promptLibrary/promptLibrarySeed.json:1](). |

### Integration with Generation Canvas
When a user selects "Send to Canvas" (`handleSendToCanvas`), the system creates a new node in the `generationCanvasStore`.

```mermaid
sequenceDiagram
    participant UI as PromptLibraryPanel
    participant API as promptLibraryApi
    participant IPC as promptLibraryIpc
    participant Store as userPromptStore
    participant Canvas as generationCanvasStore

    UI->>API: addUserPrompt(input)
    API->>IPC: nomi:prompt-library:user-add
    IPC->>Store: addUserPrompt()
    Store-->>UI: updated list
    UI->>Canvas: addNode({ kind, prompt, select: true })
    Canvas-->>UI: node.id
    Note over UI: showUndoToast()
```
Sources: [src/workbench/promptLibrary/PromptLibraryPanel.tsx:112-123](), [src/workbench/api/promptLibraryApi.ts:75-80](), [electron/promptLibrary/promptLibraryIpc.ts:27-34](), [electron/promptLibrary/userPromptStore.ts:48-68]()

### Prompt Library API
The renderer interacts with the library via `src/workbench/api/promptLibraryApi.ts`. It provides utility functions for filtering and category management.

| Function | Description |
| :--- | :--- |
| `fetchPromptLibrary` | Retrieves the aggregated public library from the main process [src/workbench/api/promptLibraryApi.ts:56-61](). |
| `fetchUserPrompts` | Retrieves the user's personal prompts [src/workbench/api/promptLibraryApi.ts:70-73](). |
| `filterPrompts` | A pure function performing keyword searches and category (image/video) filtering [src/workbench/api/promptLibraryApi.ts:104-111](). |
| `getTextBrain` | Retrieves the configured text model keys for prompt optimization [src/workbench/api/promptLibraryApi.ts:95-99](). |

Sources: [src/workbench/api/promptLibraryApi.ts:1-112]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-18-electron-unowned-state-structural-review.md
- docs/fixes/2026-09-04-workbench-skill-picker.root-cause.json
- docs/fixes/2026-09-09-skill-library-media-projection.root-cause.json
- docs/fixes/2026-09-10-anchor-real.root-cause.json
- docs/fixes/2026-09-11-approval-gates-never-self-decide.root-cause.json
- docs/fixes/2026-09-12-announced-card-never-rendered.root-cause.json
- docs/fixes/2026-09-12-spend-card-model-swap-blocked.root-cause.json
- docs/fixes/2026-09-18-skill-loader-diverges-from-ecosystem.root-cause.json
- docs/fixes/2026-09-18-skill-restates-registry-facts.root-cause.json
- docs/lessons/imported-thing-invisible-to-the-second-reader.md
- docs/plan/2026-09-04-workbench-skill-picker-fix.md
- docs/plan/2026-09-10-anchor-real.md
- docs/plan/2026-09-10-permission-model-rework.md
- docs/plan/2026-09-11-permission-p1-implementation.md
- docs/plan/2026-09-11-triage-board-evidence/p11b-01-price.png
- docs/plan/2026-09-11-triage-board-evidence/p11b-02-repriced.png
- docs/plan/2026-09-18-agent-storyboard-write-path.md
- docs/plan/2026-09-18-portable-skill-tool-binding.md
- docs/plan/2026-09-18-skill-loading-migration.md
- docs/plan/anchor-real-evidence/official-raw-plan.json
- docs/research/2026-09-18-storyboard-single-ledger/prior-art.md
- electron/agentLane/laneSingleShot.mts
- electron/ai/agentIdentity.test.ts
- electron/harness/context/agentContext.test.ts
- electron/harness/context/agentContext.ts
- electron/productionRun/generationRevise.test.ts
- electron/productionRun/productionMultiShotSchema.test.ts
- electron/productionRun/shotPricingWiring.test.ts
- electron/skills/builtinSkills.test.ts
- electron/skills/skillFrontmatter.test.ts
- electron/skills/skillIpc.test.ts
- electron/skills/skillIpc.ts
- electron/skills/skillLibraryBroadcast.ts
- electron/skills/skillManifestSchema.test.ts
- electron/skills/skillManifestSchema.ts
- electron/skills/skillPackage.test.ts
- electron/skills/skillPackage.ts
- electron/skills/skillStore.test.ts
- electron/skills/skillStore.ts
- scripts/announced-card-rendered-baseline.json
- scripts/check-skill-tool-binding.node-test.mjs
- scripts/check-skill-tool-binding.ts
- scripts/skill-tool-binding-lib.mjs
- skills/workbench-storyboard-planner/SKILL.md
- src/workbench/api/skillApi.ts
- src/workbench/capability/productionRevisionCapability.test.ts
- src/workbench/generationCanvas/agent/canvasSystemPrompt.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.test.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.ts
- src/workbench/generationCanvas/agent/storyboardLauncher.ts
- src/workbench/skillLibrary/SkillCard.tsx
- src/workbench/skillLibrary/SkillLibraryPanel.tsx
- src/workbench/skillLibrary/parseSkillImport.ts
- src/workbench/skillLibrary/skillDropIntake.test.ts
- src/workbench/skillLibrary/skillDropIntake.ts
- src/workbench/skillLibrary/skillGallery.test.ts
- src/workbench/skillLibrary/skillGallery.ts
- src/workbench/skillLibrary/skillLibraryChanged.ts
- src/workbench/skillLibrary/useWorkbenchSkills.ts
- src/workbench/storyboard.test.ts

</details>



The Skills System in Nomi provides a structured framework for extending Agent capabilities using **Skill Packs**. These packs combine natural language methodology (Markdown) with machine-readable manifests (YAML frontmatter) to define specialized workflows like storyboard planning, character fixation, and content generation.

## Skill Pack v2 Format

A Skill Pack is a directory-based bundle that encapsulates an Agent's "soul" and its "toolbox." It resides in either the built-in `skills/` directory or the user-writable `userData/skills` directory [electron/runtimePaths.ts:38-52]().

### Core Components
| File | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `SKILL.md` | **Methodology & Manifest** | Contains the system prompt body, identity, and step-by-step instructions for the Agent. Its YAML frontmatter serves as the machine-readable manifest [electron/skills/skillManifestSchema.ts:4-15](). |
| Resources | **Assets** | Optional `.md`, `.json`, `.txt`, `.yaml`, `.csv`, or executable script files (`.mjs`, `.cjs`, `.js`, `.ts`, `.mts`, `.py`, `.sh`, `.bash`, `.zsh`, `.rb`) containing additional context or reference material [electron/skills/skillPackage.ts:39-51](). |

### `metadata.nomi` in `SKILL.md` Frontmatter
The manifest data is embedded within the `SKILL.md`'s YAML frontmatter under the `metadata.nomi` key. This structure aligns with the Agent Skills open standard's `metadata` extension point [docs/plan/2026-09-18-portable-skill-tool-binding.md:105-105](). The schema for this block is validated using a Zod-based schema [electron/skills/skillManifestSchema.ts:79-108](). Key fields include:
*   `tools`: A whitelist of tool names (e.g., `look_at_canvas`, `draft_shots`, `list_models`) the Agent is permitted to call [skills/workbench-storyboard-planner/SKILL.md:8-11]().
*   `required-providers`: Modalities (text, image, video) needed to run the skill [skills/workbench-storyboard-planner/SKILL.md:13-14]().
*   `selectable-in-workbench`: A boolean indicating if the skill should appear in the Workbench UI for direct selection [skills/workbench-storyboard-planner/SKILL.md:7-7]().
*   `stages`: Defines a **Playbook**—a Directed Acyclic Graph (DAG) of execution steps with specific tool whitelists and pause points for human-in-the-loop confirmation [electron/skills/skillManifestSchema.ts:59-77]().

### Data Flow: Skill to Agent Prompt
```mermaid
graph TD
    subgraph "Skill Storage"
        SKILL_MD["SKILL.md (Frontmatter + Prose)"]
    end

    subgraph "Electron Main Process"
        SS["skillStore.ts"]
        SI["skillIpc.ts"]
        AC["agentContext.ts"]
    end

    subgraph "AI Agent Engine (Lane Runtime)"
        LSC["laneSkillCatalog.mjs"]
        LSP["laneSkillPrompt.mts"]
    end

    SKILL_MD --> SS
    SS --> LSC
    LSC --> LSP
    LSP -- "Injects as Layer 3" --> LLM["LLM System Context"]
    AC -- "NOMI_AGENT_IDENTITY (Layer 1)" --> LLM
    AC -- "buildLanguageRule() (Layer 1)" --> LLM
```
Sources: [electron/skills/skillManifestSchema.ts:4-15](), [electron/skills/skillStore.ts:1-20](), [electron/harness/context/agentContext.ts:22-68](), [electron/harness/context/agentContext.ts:81-99](), [electron/harness/context/agentContext.test.ts:52-55]()

---

## Skill Execution & Capabilities

### `skillStore` & `skillIpc`
The `skillStore` manages the discovery and loading of skills from multiple root directories [electron/runtimePaths.ts:42-52](). It prioritizes built-in skills over user-imported ones to prevent malicious overriding of core system functionality [electron/runtimePaths.ts:33-37](). The `skillIpc` layer exposes these skills to the React renderer via type-safe channels [electron/skills/skillIpc.ts:1-10](). The `readSkillRecords()` function is asynchronous and re-scans the disk on each call, ensuring that newly imported skills are immediately discoverable [electron/skills/skillStore.ts:126-131]().

### Skill-Tool Binding
Nomi uses an indirect binding mechanism between skills and agent tools. Instead of skills directly calling tool names, they declare capabilities, and the system maps these to available tools. This prevents skills from being "hard-bound" to specific tool names, allowing for portability and evolution of the underlying toolset [docs/plan/2026-09-18-portable-skill-tool-binding.md:10-16]().

```mermaid
graph TD
    SKILL_MD["SKILL.md (metadata.nomi.tools)"]
    AC["Agent Context (LLM Prompt)"]
    REG["agentCapabilities/registry.ts (Capability Registry)"]
    TOOL["Tool Implementations (e.g., draft_shots)"]

    SKILL_MD -- "Declares required tools" --> AC
    AC -- "Agent requests tool" --> REG
    REG -- "Resolves alias to contract" --> TOOL
```
Sources: [docs/plan/2026-09-18-portable-skill-tool-binding.md:49-52](), [skills/workbench-storyboard-planner/SKILL.md:8-11]()

### The Playbook Orchestrator
Skills can define a `stages` array to form a **Playbook** [electron/skills/skillManifestSchema.ts:59-62]().
*   **DAG Execution**: Stages are executed in topological order based on `dependsOn` [electron/skills/skillManifestSchema.ts:70-71]().
*   **Tool Gating**: Each stage can have its own `tools` whitelist, allowing the system to restrict the Agent to "Planning Tools" in stage 1 and "Execution Tools" in stage 2 [docs/plan/2026-06-19-skill-playbook-system.md:93-95]().
*   **Pause Points**: The `pause: true` flag forces the Agent to stop and wait for user approval before proceeding to the next stage [electron/skills/skillManifestSchema.ts:72-73]().

## Built-in Skills

Nomi ships with several core skills that define the primary creation workflows. For details, see [Built-in Skill Catalog](#9.2).

### 1. Storyboard Planner (`workbench-storyboard-planner`)
This skill is designed to decompose a narrative into a structured `StoryboardPlan` [skills/workbench-storyboard-planner/SKILL.md:2-3]().
*   **Anchor Identification**: It identifies recurring characters, scenes, and styles as "Anchors" to ensure visual consistency across shots [skills/workbench-storyboard-planner/SKILL.md:109-129]().
*   **Shot Decomposition**: It splits the story into a sequence of shots, each with a specific prompt, duration (for video), and references to anchors [skills/workbench-storyboard-planner/SKILL.md:133-138]().
*   **Human-in-the-Loop**: It uses the `draft_shots` tool to produce a draft plan for user review in the Creation Workspace, rather than directly modifying the canvas [skills/workbench-storyboard-planner/SKILL.md:88-90]().

### 2. Fixation Planner (`workbench-fixation-planner`)
Specialized in extracting character and scene traits from text to create "Fixation Cards" (reference nodes) that lock in visual identities [docs/plan/2026-06-13-character-identity-and-structured-prompt.md:37-38]().

### 3. Creation-Edit (`creation-edit`)
Handles general-purpose text editing and script refinement within the Workbench editor.

## Skill Library Panel

The `SkillLibraryPanel` is the centralized management UI for skills, designed to match the Prompt Library's aesthetic [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-6]().

### Features
*   **Source Partitioning**: Toggle between "My Skills" (user-imported) and "Nomi Built-in" [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-35]().
*   **Import/Export**: Skills are shared as `.nomiskill.json` files. The export process serializes the directory contents into a `SkillPackage` [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-135]().
*   **Safe Deletion**: User skills can be deleted with an "Undo" toast, which re-imports a snapshot of the package [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154](). Built-in skills are read-only and locked [src/workbench/skillLibrary/SkillCard.tsx:15]().
*   **AI Skill Generation**: Includes a shortcut to the "AI Skill Author" which helps users write new `SKILL.md` methodology via natural language [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113-113]().

### Skill Import Security Pipeline
To prevent directory traversal or malicious execution, the import pipeline follows strict validation:
1.  **File Path Safety**: Only safe relative paths are allowed, disallowing `..`, absolute paths, drive letters, and null bytes. Path depth is limited [electron/skills/skillPackage.ts:66-79]().
2.  **File Extension Whitelist**: Only specific text-based extensions (`.md`, `.json`, `.txt`, `.yaml`, `.csv`) and script extensions (`.mjs`, `.cjs`, `.js`, `.ts`, `.mts`, `.py`, `.sh`, `.bash`, `.zsh`, `.rb`) are permitted. Binary files are rejected [electron/skills/skillPackage.ts:80-83]().
3.  **Manifest Validation**: The `SKILL.md`'s frontmatter must be valid YAML and conform to the `skillManifestSchema` [electron/skills/skillPackage.ts:131-135]().
4.  **Version Compatibility**: The skill package version must match `nomi-skill-v1` [electron/skills/skillPackage.ts:139-142]().
5.  **Conflict Resolution**: If a directory name conflicts, the system appends a numeric suffix (e.g., `-2`) instead of overwriting [electron/skills/skillPackage.ts:153-159]().

### System Component Map
```mermaid
graph LR
    subgraph "Renderer Process"
        SLP[SkillLibraryPanel.tsx]
        SC[SkillCard.tsx]
        UWS[useWorkbenchSkills.ts]
        PSI[parseSkillImport.ts]
    end

    subgraph "Main Process (IPC)"
        SI[skillIpc.ts]
        SP[skillPackage.ts]
        SM[skillManifestSchema.ts]
        SS[skillStore.ts]
    end

    SLP --> UWS
    UWS --> SI
    SI --> SP
    SP --> SM
    SP --> SS
    PSI --> SI
    SP -- "fs.writeFileSync" --> Disk[("userData/skills/")]
```
Sources: [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-6](), [src/workbench/skillLibrary/SkillLibraryPanel.tsx:156-162](), [electron/skills/skillPackage.ts:1-12](), [electron/skills/skillIpc.ts:1-10](), [electron/skills/skillStore.ts:1-20]()

---

Sources:
* [electron/skills/skillManifestSchema.ts:1-123]()
* [skills/workbench-storyboard-planner/SKILL.md:1-82]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-180]()
* [electron/skills/skillPackage.ts:1-180]()
* [docs/plan/2026-06-19-skill-playbook-system.md:1-110]()
* [electron/runtimePaths.ts:33-52]()
* [electron/harness/context/agentContext.ts:22-68]()
* [electron/harness/context/agentContext.ts:81-99]()
* [electron/harness/context/agentContext.test.ts:52-55]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:10-16]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:49-52]()
* [skills/workbench-storyboard-planner/SKILL.md:8-11]()
* [skills/workbench-storyboard-planner/SKILL.md:2-3]()
* [skills/workbench-storyboard-planner/SKILL.md:109-129]()
* [skills/workbench-storyboard-planner/SKILL.md:133-138]()
* [skills/workbench-storyboard-planner/SKILL.md:88-90]()
* [docs/plan/2026-06-13-character-identity-and-structured-prompt.md:37-38]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-35]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-135]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154]()
* [src/workbench/skillLibrary/SkillCard.tsx:15]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113-113]()
* [electron/skills/skillPackage.ts:39-51]()
* [electron/skills/skillPackage.ts:66-79]()
* [electron/skills/skillPackage.ts:80-83]()
* [electron/skills/skillPackage.ts:131-135]()
* [electron/skills/skillPackage.ts:139-142]()
* [electron/skills/skillPackage.ts:153-159]()
* [electron/skills/skillStore.ts:126-131]()
* [skills/workbench-storyboard-planner/SKILL.md:7-7]()
* [skills/workbench-storyboard-planner/SKILL.md:13-14]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:105-105]()

---

# Page: Skill Pack Format & Store

# Skill Pack Format & Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-04-workbench-skill-picker.root-cause.json
- docs/fixes/2026-09-09-skill-library-media-projection.root-cause.json
- docs/lessons/imported-thing-invisible-to-the-second-reader.md
- docs/plan/2026-09-04-workbench-skill-picker-fix.md
- electron/skills/builtinSkills.test.ts
- electron/skills/skillIpc.test.ts
- electron/skills/skillIpc.ts
- electron/skills/skillLibraryBroadcast.ts
- electron/skills/skillManifestSchema.test.ts
- electron/skills/skillManifestSchema.ts
- electron/skills/skillPackage.test.ts
- electron/skills/skillPackage.ts
- electron/skills/skillStore.test.ts
- electron/skills/skillStore.ts
- src/workbench/api/skillApi.ts
- src/workbench/skillLibrary/SkillCard.tsx
- src/workbench/skillLibrary/SkillLibraryPanel.tsx
- src/workbench/skillLibrary/parseSkillImport.ts
- src/workbench/skillLibrary/skillDropIntake.test.ts
- src/workbench/skillLibrary/skillDropIntake.ts
- src/workbench/skillLibrary/skillGallery.test.ts
- src/workbench/skillLibrary/skillGallery.ts
- src/workbench/skillLibrary/skillLibraryChanged.ts
- src/workbench/skillLibrary/useWorkbenchSkills.ts

</details>



This page details the structure and management of Skill Packs within Nomi. It covers the `SKILL.md` and `skill.json` formats, the `skillManifestSchema`, the `skillPackage` module for packaging and validation, the `skillStore` for skill discovery and retrieval, the `skillIpc` for renderer-main process communication, and the UI components like `SkillLibraryPanel` and `SkillCard`. It also explains the import parsing logic and the skill-tool-binding gate.

## Skill Pack Format: SKILL.md and skill.json

Nomi Skill Packs are primarily defined by a `SKILL.md` file, which contains both human-readable methodology and machine-readable metadata. Historically, a separate `skill.json` file was used for metadata, but the system has converged to use `SKILL.md`'s YAML frontmatter as the single source of truth for skill metadata [electron/skills/skillManifestSchema.ts:17-22]().

### SKILL.md Structure

A `SKILL.md` file consists of two main parts:
1.  **YAML Frontmatter**: This section, delimited by `---`, contains metadata about the skill. It includes standard Agent Skills fields like `name` and `description`, and a Nomi-specific extension block under `metadata.nomi` [electron/skills/skillManifestSchema.ts:8-16]().
2.  **Skill Content**: The main body of the markdown file, following the frontmatter, describes the skill's methodology and instructions for the AI agent [electron/skills/skillStore.ts:32-33]().

Example `SKILL.md` frontmatter:
```yaml
---
name: brand-promo
description: 做品牌宣传片
metadata:
  nomi:
    version: "1.0.0"
    tools: [propose_storyboard_plan]
    required-providers: [text, image, video]
---
```
Sources:
*   [electron/skills/skillManifestSchema.ts:8-16]()
*   [electron/skills/skillStore.ts:32-33]()

### `metadata.nomi` Block and `skillManifestSchema`

The `metadata.nomi` block within the `SKILL.md` frontmatter defines Nomi-specific properties for a skill. This block is validated against the `skillManifestSchema` [electron/skills/skillManifestSchema.ts:1-31]().

The `SkillManifest` type [electron/skills/skillManifestSchema.ts:107-119]() defines the structure of this metadata, including:
*   `version`: Semantic version of the skill.
*   `label`: Human-readable display name.
*   `author`: Skill author.
*   `audience`: Visibility of the skill (`internal` or `mcp`).
*   `selectableInWorkbench`: Whether the skill appears in the Workbench picker.
*   `requiresFlag`: Feature flag dependency for skill visibility.
*   `requestedCapabilities`: List of agent capabilities the skill requests.
*   `tools`: List of tools the skill uses.
*   `requiredProviders`: Modalities (e.g., `text`, `image`, `video`) required by the skill.
*   `stages`: Defines a multi-stage playbook structure for the skill [electron/skills/skillManifestSchema.ts:62-78]().

The `skillManifestSchema` uses Zod for validation and transforms kebab-case keys from the YAML frontmatter into camelCase for internal use [electron/skills/skillManifestSchema.ts:26-29, 146-157]().

Sources:
*   [electron/skills/skillManifestSchema.ts:1-31]()
*   [electron/skills/skillManifestSchema.ts:62-78]()
*   [electron/skills/skillManifestSchema.ts:107-119]()
*   [electron/skills/skillManifestSchema.ts:146-157]()

## Skill Package (`skillPackage.ts`)

The `electron/skills/skillPackage.ts` module handles the packaging, validation, and file system operations related to skill packs.

### `SkillPackage` Format

A `SkillPackage` is a self-describing, portable JSON object representing a skill [electron/skills/skillPackage.ts:28-36]().
```typescript
export type SkillPackage = {
  version: string;
  exportedAt: number;
  dirName: string;
  files: Record<string, string>; // Relative path -> utf8 content
};
```
The `files` map contains all text-based files within the skill directory, including `SKILL.md` and any `references/`, `assets/`, `scripts/`, `bin/`, or `hooks/` subdirectories [electron/skills/skillPackage.ts:35]().

### Safety and Validation

The module enforces strict safety rules for skill package files:
*   `isSafeSkillFilePath(raw: string)`: Checks if a given relative path is safe, disallowing traversal (`..`), absolute paths, drive letters, null bytes, and limiting directory depth [electron/skills/skillPackage.ts:69-84](). It also enforces text-only extensions for knowledge files and script extensions for executable files [electron/skills/skillPackage.ts:82-83]().
*   `isExecutableSkillPath(raw: string)`: Identifies paths within `scripts/`, `bin/`, or `hooks/` directories [electron/skills/skillPackage.ts:59-63]().
*   `validateSkillPackage(raw: unknown)`: Validates an incoming skill package for version compatibility, correct structure, safe filenames, presence of `SKILL.md`, and parsable frontmatter [electron/skills/skillPackage.ts:135-166](). It also checks for the presence of executable files using `skillPackageCarriesExecutables` [electron/skills/skillPackage.test.ts:130]().

### Import and Export Operations

*   `buildSkillPackage(dirName, files, exportedAt)`: Creates a `SkillPackage` object from a directory name and a map of files [electron/skills/skillPackage.ts:87-92]().
*   `normalizeSkillImportInput(raw: unknown)`: Standardizes import input, adding the `SKILL_PACKAGE_VERSION` if missing [electron/skills/skillPackage.ts:123-128]().
*   `importSkillPackageToUserDir(raw: unknown)`: Writes a validated skill package to the user's skill directory, handling name collisions [electron/skills/skillPackage.ts:249-290]().
*   `exportSkillPackageByName(dirName, exportedAt, records)`: Reads a skill directory and packages its contents into a `SkillPackage` [electron/skills/skillPackage.ts:170-209]().

Sources:
*   [electron/skills/skillPackage.ts:28-36]()
*   [electron/skills/skillPackage.ts:69-84]()
*   [electron/skills/skillPackage.ts:59-63]()
*   [electron/skills/skillPackage.ts:135-166]()
*   [electron/skills/skillPackage.test.ts:130]()
*   [electron/skills/skillPackage.ts:87-92]()
*   [electron/skills/skillPackage.ts:123-128]()
*   [electron/skills/skillPackage.ts:249-290]()
*   [electron/skills/skillPackage.ts:170-209]()

## Skill Store (`skillStore.ts`)

The `electron/skills/skillStore.ts` module is responsible for discovering, reading, and managing skill records. It defines the Nomi projection and policies for the skill catalog.

### `SkillRecord`

The `SkillRecord` type [electron/skills/skillStore.ts:22-46]() represents a parsed skill, containing all relevant information for Nomi's internal use:
*   `name`: Skill name from frontmatter.
*   `directoryName`: Canonical identifier for the skill (directory name or file stem).
*   `filePath`: Absolute path to `SKILL.md`.
*   `packageDir`: Root directory of the skill package.
*   `description`: Skill description.
*   `content`: Skill body (without frontmatter), used for prompts.
*   `body`: Full skill file content (with frontmatter), used for export.
*   `manifest`: Parsed `SkillManifest` or `null` if not present/invalid.
*   `manifestError`: Error message if manifest parsing failed.
*   `origin`: `builtin` or `user`.
*   `audience`: `internal` or `mcp`.
*   `contentHash`: SHA256 hash of skill content for integrity checks.
*   `requiresCodingTools`: Indicates if the skill contains executable scripts.

### Skill Discovery

*   `getSkillDiscoveryRoots()`: Determines the ordered list of directories where skills are discovered (builtin and user-defined) [electron/skills/skillStore.ts:73-109]().
*   `readSkillRecords()`: Asynchronously scans the skill discovery roots and parses all found skills into `SkillRecord` objects. This operation re-scans the disk on every call, ensuring fresh data [electron/skills/skillStore.ts:126-131](). The actual discovery and parsing logic resides in `electron/agentLane/laneSkillCatalog.mjs` and is bridged via `laneNativeLoader.cjs` [electron/skills/skillStore.ts:121-124]().

### Skill Lookup and Visibility

*   `normalizeSkillLookupKey(value: unknown)`: Standardizes skill keys (e.g., `camelCase`, `dots`, `underscores` to `kebab-case`) for consistent lookup [electron/skills/skillStore.ts:111-118]().
*   `findSkillRecord(skillKey, skillName, records)`: Locates a `SkillRecord` by exact name, prefix, or normalized directory name [electron/skills/skillStore.ts:133-151]().
*   `isSkillVisibleTo(record, audience)`: Determines if a skill is visible to a given audience (`internal` or `mcp`) [electron/skills/skillStore.ts:153-156]().
*   `isSkillSelectableInWorkbench(record)`: Policy function to decide if a skill should appear in the Workbench picker. User skills and multi-stage playbooks are always selectable. Built-in single-stage skills require explicit opt-in via `selectableInWorkbench` in their manifest [electron/skills/skillStore.ts:200-214]().

Sources:
*   [electron/skills/skillStore.ts:22-46]()
*   [electron/skills/skillStore.ts:73-109]()
*   [electron/skills/skillStore.ts:126-131]()
*   [electron/skills/skillStore.ts:121-124]()
*   [electron/skills/skillStore.ts:111-118]()
*   [electron/skills/skillStore.ts:133-151]()
*   [electron/skills/skillStore.ts:153-156]()
*   [electron/skills/skillStore.ts:200-214]()

## Skill IPC (`skillIpc.ts`)

The `electron/skills/skillIpc.ts` module defines the Inter-Process Communication (IPC) channels between the Electron main process and the renderer process for skill-related operations.

### `SkillListItem` DTO

The `SkillListItem` type [electron/skills/skillIpc.ts:39-65]() is a Data Transfer Object (DTO) used to project `SkillRecord` data to the renderer process. It includes:
*   Display information: `cover`, `preview`, `label`, `description`, `author`.
*   Structural information: `directoryName`, `name`, `stageLabels`, `isPlaybook`.
*   Capability information: `neededProviders` (derived from `deriveSkillNeeds`).
*   Status: `manifestError`, `origin`, `packageVersion`, `contentHash`.

### IPC Channels

`registerSkillIpc(registerSyncIpc: RegisterSyncIpc)` sets up the following IPC handlers [electron/skills/skillIpc.ts:115-133]():
*   `nomi:skill:list` (async, `ipcMain.handle`): Returns a list of `SkillListItem` objects by calling `listSkillsForRenderer()` [electron/skills/skillIpc.ts:116-119]().
*   `nomi:skill:import` (sync, `registerSyncIpc`): Handles skill import requests via `importSkillAndDeriveNeeds()` [electron/skills/skillIpc.ts:123]().
*   `nomi:skill:export` (async, `ipcMain.handle`): Exports a skill package by name using `exportSkillPackageByName()` [electron/skills/skillIpc.ts:126-129]().
*   `nomi:skill:delete` (sync, `registerSyncIpc`): Deletes a user skill via `deleteUserSkill()` [electron/skills/skillIpc.ts:130-132]().

Sources:
*   [electron/skills/skillIpc.ts:39-65]()
*   [electron/skills/skillIpc.ts:115-133]()
*   [electron/skills/skillIpc.ts:116-119]()
*   [electron/skills/skillIpc.ts:123]()
*   [electron/skills/skillIpc.ts:126-129]()
*   [electron/skills/skillIpc.ts:130-132]()

## Skill Library Panel and Skill Card

The `SkillLibraryPanel` (src/workbench/skillLibrary/SkillLibraryPanel.tsx) is the primary UI for browsing, searching, importing, exporting, and managing skills. `SkillCard` (src/workbench/skillLibrary/SkillCard.tsx) is a component used within the panel to display individual skills.

### `SkillLibraryPanel` Features

*   **Display**: Shows skills grouped by source (`mine` or `builtin`) and category [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-34, 56-57]().
*   **Search and Filter**: Allows users to search for skills and filter by category [src/workbench/skillLibrary/SkillLibraryPanel.tsx:56-57, 80-84]().
*   **Actions**:
    *   **Use**: Activates a skill in the creation workspace [src/workbench/skillLibrary/SkillLibraryPanel.tsx:105-111]().
    *   **New with AI**: Initiates skill creation using AI [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113]().
    *   **Export**: Downloads a skill package as a `.nomiskill.json` file [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-133]().
    *   **Delete**: Removes a user skill, with an undo option [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154]().
    *   **Import**: Handles importing skill files (markdown, zip, or `.nomiskill.json`) via file input or drag-and-drop [src/workbench/skillLibrary/SkillLibraryPanel.tsx:156-162]().

### `SkillCard` Component

The `SkillCard` component [src/workbench/skillLibrary/SkillCard.tsx:6-15]() displays a skill's cover image, title, and description. Clicking a card opens the skill's detail view.

Sources:
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-34]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:56-57]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:80-84]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:105-111]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-133]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154]()
*   [src/workbench/skillLibrary/SkillLibraryPanel.tsx:156-162]()
*   [src/workbench/skillLibrary/SkillCard.tsx:6-15]()

## Skill Import Parsing (`parseSkillImport.ts`)

The `src/workbench/skillLibrary/parseSkillImport.ts` module handles the client-side parsing of various skill import formats (raw markdown, zip files, or `.nomiskill.json` envelopes) into a unified `{dirName, files}` payload for the main process.

### Supported Import Formats

1.  **Raw `SKILL.md`**: A single markdown file can be imported as a skill [src/workbench/skillLibrary/parseSkillImport.ts:93-97]().
2.  **Zip Archives**: Zip files containing `SKILL.md` and other skill-related files (references, assets, scripts) are unpacked. The parser identifies the `SKILL.md`'s root level and strips common prefixes [src/workbench/skillLibrary/parseSkillImport.ts:100-110, 113-141]().
3.  **`.nomiskill.json` Envelope**: Nomi's own exported JSON format is passed through directly [src/workbench/skillLibrary/parseSkillImport.ts:153-162]().

### Safety and Validation (Client-side)

While the main process performs the definitive security validation, this module performs early checks:
*   **File Size**: Rejects files larger than `MAX_BYTES` (10MB) [src/workbench/skillLibrary/parseSkillImport.ts:166]().
*   **Path Filtering**: `isImportableTextPath(rel: string)` checks if a relative path is importable, enforcing text/script extensions and maximum depth, aligning with main process rules [src/workbench/skillLibrary/parseSkillImport.ts:57-62]().
*   **Frontmatter Parsing**: `readFrontmatterName(markdown: string)` extracts the skill name from `SKILL.md`'s YAML frontmatter using a robust YAML parser, aligning with the main process's strictness [src/workbench/skillLibrary/parseSkillImport.ts:72-86]().

Sources:
*   [src/workbench/skillLibrary/parseSkillImport.ts:93-97]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:100-110]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:113-141]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:153-162]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:166]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:57-62]()
*   [src/workbench/skillLibrary/parseSkillImport.ts:72-86]()

## Skill-Tool-Binding Gate

The skill-tool-binding gate refers to how skills declare their tool requirements and how these are reconciled with the agent's available capabilities.

### Declaration in `SkillManifest`

Skills declare the tools they intend to use in the `tools` array within their `metadata.nomi` block [electron/skills/skillManifestSchema.ts:116](). They also declare `requestedCapabilities` which are canonical capability IDs that can only shrink the host-owned capability ceiling [electron/skills/skillManifestSchema.ts:135-138]().

### Agent Runtime and Policy

The agent runtime (specifically `electron/agentLane/laneSkillCatalog.mts` and `electron/shared/agentCapabilities/codingCommandPolicy.ts`) uses these declarations to determine what actions a skill is permitted to take. The `codingCommandPolicy.ts` defines approval tiers for executable scripts within skills, ensuring that skills do not gain extra privileges beyond what a user-typed command would have [electron/skills/skillPackage.ts:7-8]().

### Data Flow for Skill-Tool Binding

```mermaid
graph TD
    A["SKILL.md (metadata.nomi)"] --> B{skillManifestSchema.ts};
    B --> C[SkillManifest];
    C --> D[SkillRecord (skillStore.ts)];
    D --> E[readSkillRecords() (skillStore.ts)];
    E --> F[laneSkillCatalog.mjs (Agent Lane)];
    F --> G[Agent Runtime (electron/agentLane)];
    G --> H{Tool Catalog};
    G --> I{Capability Registry (electron/shared/agentCapabilities/registry.ts)};
    H -- "Tool Calls" --> J[Agent Execution];
    I -- "Capability Checks" --> J;
    J -- "Coding Tool Policy" --> K[codingCommandPolicy.ts];
    K -- "Sandbox Execution" --> L[laneCodingSandbox.mts];

    subgraph Skill Definition
        A
        B
        C
    end

    subgraph Skill Discovery & Storage
        D
        E
        F
    end

    subgraph Agent Execution Context
        G
        H
        I
    end

    subgraph Security & Execution
        J
        K
        L
    end
```
**Diagram: Skill-Tool Binding Data Flow**

Sources:
*   [electron/skills/skillManifestSchema.ts:116]()
*   [electron/skills/skillManifestSchema.ts:135-138]()
*   [electron/skills/skillPackage.ts:7-8]()

---

# Page: Built-in Skill Catalog

# Built-in Skill Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-06-12-eval-error-analysis-v1.md
- docs/audit/2026-09-18-electron-unowned-state-structural-review.md
- docs/fixes/2026-09-02-walkthrough-catalog-seed-version.root-cause.json
- docs/fixes/2026-09-10-anchor-real.root-cause.json
- docs/fixes/2026-09-11-approval-gates-never-self-decide.root-cause.json
- docs/fixes/2026-09-12-announced-card-never-rendered.root-cause.json
- docs/fixes/2026-09-12-spend-card-model-swap-blocked.root-cause.json
- docs/fixes/2026-09-18-skill-loader-diverges-from-ecosystem.root-cause.json
- docs/fixes/2026-09-18-skill-restates-registry-facts.root-cause.json
- docs/plan/2026-06-13-character-identity-and-structured-prompt.md
- docs/plan/2026-09-02-walkthrough-catalog-seed-version.md
- docs/plan/2026-09-10-anchor-real.md
- docs/plan/2026-09-10-permission-model-rework.md
- docs/plan/2026-09-11-permission-p1-implementation.md
- docs/plan/2026-09-11-triage-board-evidence/p11b-01-price.png
- docs/plan/2026-09-11-triage-board-evidence/p11b-02-repriced.png
- docs/plan/2026-09-18-agent-storyboard-write-path.md
- docs/plan/2026-09-18-portable-skill-tool-binding.md
- docs/plan/2026-09-18-skill-loading-migration.md
- docs/plan/anchor-real-evidence/official-raw-plan.json
- docs/research/2026-09-18-storyboard-single-ledger/prior-art.md
- electron/agentLane/laneSingleShot.mts
- electron/ai/agentIdentity.test.ts
- electron/harness/context/agentContext.test.ts
- electron/harness/context/agentContext.ts
- electron/productionRun/generationRevise.test.ts
- electron/productionRun/productionMultiShotSchema.test.ts
- electron/productionRun/shotPricingWiring.test.ts
- electron/skills/skillFrontmatter.test.ts
- evals/.gitignore
- evals/baselines/journeys.json
- evals/datasets/storyboard.mjs
- evals/lib/baseline.mjs
- evals/lib/grading.mjs
- evals/lib/httpProxy.mjs
- evals/lib/isoApp.mjs
- evals/lib/isoApp.test.mjs
- evals/lib/isoAppEnv.test.ts
- evals/lib/judge.mjs
- evals/lib/vbenchRubric.mjs
- evals/runs/.gitignore
- scripts/announced-card-rendered-baseline.json
- scripts/check-skill-tool-binding.node-test.mjs
- scripts/check-skill-tool-binding.ts
- scripts/check-verb-host-conformance.mjs
- scripts/eval-baseline.mjs
- scripts/eval-diff.mjs
- scripts/eval-judge-calibrate.mjs
- scripts/eval-ops-report.mjs
- scripts/eval-review-images.mjs
- scripts/eval-run.mjs
- scripts/eval-score.mjs
- scripts/skill-tool-binding-lib.mjs
- skills/brand-promo/SKILL.md
- skills/creation-edit/SKILL.md
- skills/drama-short/SKILL.md
- skills/model-integration/SKILL.md
- skills/release-media-pack/SKILL.md
- skills/skill-author/SKILL.md
- skills/workbench-creation/SKILL.md
- skills/workbench-fixation-planner/SKILL.md
- skills/workbench-generation/SKILL.md
- skills/workbench-storyboard-planner/SKILL.md
- src/workbench/capability/productionRevisionCapability.test.ts
- src/workbench/generationCanvas/agent/canvasSystemPrompt.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.test.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.ts
- src/workbench/generationCanvas/agent/storyboardLauncher.ts
- src/workbench/storyboard.test.ts
- tests/ux/camera-move-render-e2e.mjs
- tests/ux/catalog-seed-version-repro.mjs

</details>



This page details the built-in skills provided within the Nomi application, located primarily in the `skills/` directory. These skills are pre-configured agent capabilities designed to streamline common workflows, from storyboarding and content generation to specialized editing and director/writer roles. They also encompass curated effect and camera packs, and the underlying mechanisms for agent context assembly.

## 1. Workbench Storyboard Planner (`workbench-storyboard-planner`)

The `workbench-storyboard-planner` skill is a specialized AI agent capability designed to decompose natural language stories into structured, production-ready "Storyboard Plans." Unlike standard canvas agents that manipulate nodes directly, the Storyboard Planner operates in a "Planning Space" within the Workbench Script Editor. It produces a structured Intermediate Representation (IR) that users can review and modify before any generation costs are incurred or canvas nodes are created.

### 1.1. Skill Overview and Strategy

The skill follows a strict "Plan-then-Execute" workflow. It is defined as a **Skill Pack v2**, consisting of a manifest (`skill.json`) and a detailed behavioral prompt (`SKILL.md`).

### Key Responsibilities
*   **Anchor/Shot Decomposition**: Identifies recurring entities (Characters, Scenes, Props, Styles) as "Anchors" and individual narrative beats as "Shots" [skills/workbench-storyboard-planner/SKILL.md:109-117]().
*   **Alias Merging**: Consolidation of different character names (e.g., "The Doctor" and "Lin") into a single consistent anchor [skills/workbench-storyboard-planner/SKILL.md:112]().
*   **Structured Output**: Produces a `StoryboardPlan` object via the `draft_shots` tool call [skills/workbench-storyboard-planner/SKILL.md:89-90]().
*   **Constraint Enforcement**: Adheres to a maximum number of items (40, including anchors and shots) and ensures narrative continuity (e.g., not losing the ending of a story) [skills/workbench-storyboard-planner/SKILL.md:103-104]().
*   **Mode Awareness**: Handles different shot modes: `image`, `video`, and `image-video` (keyframe + video) [skills/workbench-storyboard-planner/SKILL.md:67-82]().

### Sources
* [skills/workbench-storyboard-planner/SKILL.md:1-143]()
* [src/workbench/generationCanvas/agent/storyboardLauncher.ts:23-47]()

### 1.2. Data Model (Intermediate Representation)

The `StoryboardPlan` is the central data structure. It is validated using Zod schemas to ensure type safety between the LLM output and the React UI.

| Entity | Field | Description |
| :--- | :--- | :--- |
| **PlanAnchor** | `id` | Stable identifier used as `clientId` on the canvas. |
| | `kind` | `character`, `scene`, `prop`, or `style` [skills/workbench-storyboard-planner/SKILL.md:125](). |
| | `carrier` | `visual` (needs reference image) or `text` (textual description) [skills/workbench-storyboard-planner/SKILL.md:127](). |
| | `scope` | `all` (applies to all shots) or `selective` (applies to referenced shots) [skills/workbench-storyboard-planner/SKILL.md:128](). |
| **PlanShot** | `index` | Sequential shot number. |
| | `durationSec`| Target length in seconds (only for video shots) [skills/workbench-storyboard-planner/SKILL.md:135](). |
| | `anchorIds` | List of anchors referenced in this shot [skills/workbench-storyboard-planner/SKILL.md:137](). |
| | `modelId` | Specific model selected for this shot (optional) [skills/workbench-storyboard-planner/SKILL.md:141](). |
| | `taskKind` | `text_to_image` or `text_to_video` [skills/workbench-storyboard-planner/SKILL.md:60-61](). |
| | `keyframe` | For `image-video` mode, defines the static first frame [skills/workbench-storyboard-planner/SKILL.md:76-77](). |

### Sources
* [skills/workbench-storyboard-planner/SKILL.md:59-82]()
* [skills/workbench-storyboard-planner/SKILL.md:121-128]()
* [skills/workbench-storyboard-planner/SKILL.md:133-142]()

### 1.3. Implementation and Data Flow

The following diagram illustrates how a user's natural language request is transformed into code entities and eventually canvas nodes. The `buildStoryboardPlanningMessage` function constructs the prompt for the agent [src/workbench/generationCanvas/agent/storyboardLauncher.ts:49-86]().

**Data Flow: Story to Storyboard Plan**
```mermaid
graph TD
    UserNL[("User Natural Language Story")] --> buildStoryboardPlanningMessage[buildStoryboardPlanningMessage()]
    buildStoryboardPlanningMessage --> AgentPrompt[("Agent System Prompt")]
    AgentPrompt --> LLM[("Large Language Model")]
    LLM -- "Calls draft_shots tool" --> StoryboardPlanJSON[("StoryboardPlan JSON Output")]
    StoryboardPlanJSON --> StoryboardPlanEditor[("StoryboardPlanEditor (UI)")]

    subgraph "Agent Context Assembly"
        NOMI_AGENT_IDENTITY[NOMI_AGENT_IDENTITY]
        buildLanguageRule[buildLanguageRule()]
        resolveRequestedSkill[resolveRequestedSkill()]
    end

    NOMI_AGENT_IDENTITY --> AgentPrompt
    buildLanguageRule --> AgentPrompt
    resolveRequestedSkill --> AgentPrompt

    style UserNL stroke-dasharray: 5 5
    style StoryboardPlanEditor stroke-width: 4px
```
The `NOMI_AGENT_IDENTITY` provides core instructions and output rules [electron/harness/context/agentContext.ts:22-68](). The `buildLanguageRule` ensures the agent responds in the correct locale [electron/harness/context/agentContext.ts:81-99](). `resolveRequestedSkill` identifies the specific skill requested by the user [electron/harness/context/agentContext.ts:110-114]().

### Sources
* [src/workbench/generationCanvas/agent/storyboardLauncher.ts:49-86]()
* [electron/harness/context/agentContext.ts:22-68]()
* [electron/harness/context/agentContext.ts:81-99]()
* [electron/harness/context/agentContext.ts:110-114]()

### 1.4. Transition to Canvas (The Materialization Pipeline)

Once the user confirms the `StoryboardPlan` in the editor, it is materialized into canvas nodes. This process is handled by the `runStoryboardPlanner` module.

**Code Entity Mapping: Storyboard Plan to Canvas Nodes**
```mermaid
classDiagram
    class StoryboardPlan {
        +PlanAnchor[] anchors
        +PlanShot[] shots
    }
    class CreateCanvasNodesArgs {
        +CanvasNode[] nodes
        +CanvasEdge[] edges
    }
    class CanvasNode {
        +string clientId
        +string kind
        +string prompt
        +Record params
    }
    class CanvasEdge {
        +string sourceClientId
        +string targetClientId
        +string mode
    }

    StoryboardPlan --|> CreateCanvasNodesArgs : "Mapped by runStoryboardPlanner"
    CreateCanvasNodesArgs --|> CanvasNode : "Nodes for anchors and shots"
    CreateCanvasNodesArgs --|> CanvasEdge : "Edges for references"
```

### Sources
* [src/workbench/generationCanvas/agent/runStoryboardPlanner.ts:1-10]()

## 2. Workbench Generation (`workbench-generation`)

The `workbench-generation` skill is the AI assistant for the Generation area. Its primary role is to plan image and video canvas nodes with prompts, but it explicitly **never auto-executes generation** [skills/workbench-generation/SKILL.md:2-3](). This ensures user control over spend and final output.

### Key Responsibilities
*   **Canvas Node Creation**: Creates `kind: "video"` nodes by default for story/script decomposition, switching to `kind: "image"` only if explicitly requested [skills/workbench-generation/SKILL.md:53]().
*   **Prompt Generation**: Generates concrete, directly usable prompts for each node, including camera movements and action progression for video [skills/workbench-generation/SKILL.md:58]().
*   **Consistency**: Maintains consistency across multiple shots for characters, products, and styles [skills/workbench-generation/SKILL.md:58]().
*   **Reuse Existing Assets**: Uses `look_at_canvas` to identify and reuse existing character/scene cards on the canvas, avoiding duplication [skills/workbench-generation/SKILL.md:60-61]().
*   **Tool Usage**: Primarily uses `draft_shots` for creating new shots and `arrange_canvas` for connecting existing nodes [skills/workbench-generation/SKILL.md:10-11]().

### Sources
* [skills/workbench-generation/SKILL.md:1-70]()

## 3. Workbench Fixation Planner (`workbench-fixation-planner`)

This skill is designed to help users fixate on specific elements within their canvas, likely for detailed editing or focused generation. It uses `look_at_canvas` to understand the current state of the canvas.

### Sources
* [docs/fixes/2026-09-18-skill-restates-registry-facts.root-cause.json:102-105]()

## 4. Creation Edit (`creation-edit`)

The `creation-edit` skill focuses on editing content within the creation workspace. It is listed as having `creation_write` and `creation_read` capabilities in its frontmatter, though these specific tools are not implemented in the current codebase [docs/plan/2026-09-18-portable-skill-tool-binding.md:62](). This highlights a past issue where skill manifests could declare non-existent tools.

### Sources
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:62]()

## 5. Director and Writer Skills (`director-*` and `writer-*`)

These skills likely represent specialized roles or personas for agents, guiding them to perform tasks aligned with a director's or writer's perspective. While specific `SKILL.md` files are not provided for these, their naming convention suggests they would involve tasks like:
*   **Director Skills**: Focusing on visual composition, camera angles, scene blocking, and overall cinematic flow.
*   **Writer Skills**: Concentrating on narrative structure, dialogue, character development, and script refinement.

## 6. Curated Effects and Effect-Camera Packs

These refer to collections of pre-defined visual effects and camera movements that agents can leverage. They are not individual skills but rather assets or configurations that skills might utilize. For example, a "director" skill might choose a specific "effect-camera pack" to apply a cinematic style to generated shots.

## 7. Agent Context Assembly

The agent context assembly is the process by which the agent's understanding of its environment and task is constructed. This involves combining various pieces of information to form the complete system prompt for the Large Language Model (LLM).

### Key Components of Agent Context
*   **NOMI_AGENT_IDENTITY**: The core identity and general operating principles of the Nomi AI assistant [electron/harness/context/agentContext.ts:22-68](). This includes output rules, product understanding, and principles like "default to action, don't default to asking" [electron/harness/context/agentContext.ts:52]().
*   **Language Rule**: Dynamically built based on the desktop locale to ensure the agent responds in the user's preferred language [electron/harness/context/agentContext.ts:81-99]().
*   **Skill-Specific Prompt**: The content of the `SKILL.md` file for the currently selected skill, which provides the agent with its specific methodology and tools for the task at hand [electron/harness/context/agentContext.ts:103-108]().
*   **Tool Declarations**: The list of available tools and their schemas, which the agent can call to interact with the Nomi application [scripts/check-verb-host-conformance.mjs:67]().

### Agent Context Assembly Flow
```mermaid
graph TD
    A[("User Input")] --> B{{"Agent Lane Runtime"}}
    B --> C[NOMI_AGENT_IDENTITY]
    B --> D[buildLanguageRule()]
    B --> E[resolveRequestedSkill()]
    E --> F[("Skill's SKILL.md Content")]
    B --> G[("Available Tool Declarations")]

    C --> H[("System Prompt Section 1: Core Identity")]
    D --> I[("System Prompt Section 2: Language Rules")]
    F --> J[("System Prompt Section 3: Skill Methodology")]
    G --> K[("System Prompt Section 4: Tool Specifications")]

    H & I & J & K --> L[("Final System Prompt for LLM")]
    L --> M[("LLM Processing")]
    M --> N[("Agent Response / Tool Call")]
```

The `electron/harness/context/agentContext.ts` module is central to this process, providing the foundational identity and language rules, and resolving the specific skill requested by the user. It ensures that the agent's prompt is consistently assembled with the necessary information for effective operation.

### Sources
* [electron/harness/context/agentContext.ts:1-114]()
* [scripts/check-verb-host-conformance.mjs:67-70]()

---

# Page: Testing, Evaluation & CI

# Testing, Evaluation & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/nightly-walkthroughs.yml
- .github/workflows/quality-gate.yml
- docs/audit/2026-09-23-ci-release-validation-structure-review.md
- docs/engineering/2026-10-07-walkcoverage4-direction-check.md
- docs/fixes/2026-08-30-risk-scoped-validation-evidence.root-cause.json
- docs/fixes/2026-09-23-canvas-dragging-pointer-filter.root-cause.json
- docs/fixes/2026-10-07-nightly-walk-report-checkout.root-cause.json
- docs/fixes/2026-10-07-walkcoverage-routing.root-cause.json
- docs/plan/2026-08-25-production-run-test-flake-fsync.md
- docs/plan/2026-08-30-risk-scoped-validation-evidence.md
- docs/research/2026-10-08-nightly-walk-triage.md
- docs/research/2026-10-08-walk-inventory.md
- docs/superpowers/plans/2026-08-27-quality-gate-single-run.md
- docs/superpowers/specs/2026-08-27-quality-gate-single-run-design.md
- electron/capabilityCore/canvasShotLatency.perf.test.ts
- electron/capabilityCore/projectLeaseStore.ts
- electron/durability.test.ts
- electron/durability.ts
- electron/integrationCertification/certificationPersistence.ts
- electron/integrationCertification/integrationSessionTerminal.ts
- electron/productionRun/productionRunIntentLog.ts
- electron/productionRun/productionRunLock.ts
- electron/providerAdapter/serviceFailurePath.test.ts
- electron/providerAdapter/serviceHangingModel.integration.test.ts
- electron/providerAdapter/serviceLifecycle.ts
- electron/providerAdapter/terminalGuarantee.test.ts
- electron/providerAdapter/terminalGuarantee.ts
- electron/providerAdapter/terminalGuaranteeStore.test.ts
- scripts/check-quality-gate-workflow.node-test.mjs
- scripts/ci-annotation-hygiene.mjs
- scripts/ci-annotation-hygiene.node-test.mjs
- scripts/ci-install-chromium.node-test.mjs
- scripts/ci-install-chromium.sh
- scripts/nightly-walk-selection.mjs
- scripts/nightly-walk-selection.node-test.mjs
- scripts/validation-policy.mjs
- scripts/validation-policy.node-test.mjs
- scripts/vitest-flaky-reporter.mjs
- scripts/vitest-flaky-reporter.test.mjs
- scripts/vitest-lanes.test.ts
- src/workbench/generationCanvas/components/canvasDraggingFlag.test.ts
- src/workbench/generationCanvas/components/canvasDraggingFlag.ts
- src/workbench/generationCanvas/reactFlow/useGenerationCanvasReactFlowPointer.ts
- tests/ux/toast-layout.spec.ts
- vitest.config.ts
- vitest.realMedia.config.ts

</details>



This page provides a high-level overview of Nomi's quality assurance strategy. The system combines traditional unit testing with modern LLM-based evaluation harnesses and rigorous CI gates to ensure both code correctness and agent behavior reliability.

## Quality Assurance Overview

Nomi employs a multi-layered testing strategy that bridges the gap between low-level code verification and high-level user journey evaluation. Because Nomi relies heavily on AI agents, the "Testing" scope includes not just UI components but also the "Self-Improving Harness Loop" which measures agent performance against deterministic rubrics.

### Testing & Evaluation Architecture

The following diagram illustrates how the testing infrastructure interacts with the code entities, specifically the Electron main process and the AI agent skills.

**Diagram: Testing & Evaluation Infrastructure**

```mermaid
graph TD
    subgraph "CI Gates"
        G1["check:filesize"]
        G2["lint:ci"]
        G3["typecheck"]
        G4["test (Vitest)"]
        G5["contracts"]
        G6["quality-gate.yml"]
    end

    subgraph "UX & E2E Space"
        UD["ui-driver.mjs"]
        UI["ui.mjs (Client)"]
        PW["Playwright Electron"]
        UXW["tests/ux/*.walk.mjs"]
        E2E["tests/ux/*.e2e.mjs"]
    end

    subgraph "Agent Eval Space"
        IA["isoApp.mjs (Isolation)"]
        ER["eval-run.mjs"]
        ES["eval-score.mjs"]
        JD["judge.mjs / grading.mjs"]
        JR["journeyRunner.mjs"]
        EV["evals/"]
    end

    subgraph "Code Entity Space"
        MP["Electron Main Process"]
        AS["Agent Skills (SKILL.md)"]
PC["Project Events (.nomi/events)"]
        VC["vitest.config.ts"]
        VP["validation-policy.mjs"]
    end

    G4 -->|"executes"| PW
    PW -->|"controls"| MP
    UD -->|"launches"| MP
    UI -->|"commands"| UD
    UXW -->|"uses"| UD
    E2E -->|"uses"| UD
    ER -->|"uses"| IA
    IA -->|"spawns"| MP
    MP -->|"logs to"| PC
    ES -->|"grades"| PC
    JD -->|"references"| AS
    JR -->|"orchestrates"| EV
    G6 -->|"defines"| VP
    G4 -->|"configured by"| VC
    G5 -->|"enforces"| VP

    style G6 fill:#f9f,stroke:#333,stroke-width:2px
    style VP fill:#f9f,stroke:#333,stroke-width:2px
    style VC fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/quality-gate.yml:31-38](), [tests/ux/ui-driver.mjs:34-48](), [evals/lib/isoApp.mjs:44-55](), [scripts/eval-run.mjs:132-145](), [vitest.config.ts:1-3](), [scripts/validation-policy.mjs:1-3]()

---

## 10.1 Unit & E2E Tests
Nomi uses **Vitest** for unit and integration tests, focusing on business logic and data transformations. For end-to-end (E2E) testing, Nomi utilizes a custom **Playwright-based Electron driver** that allows for "UX Walks"—long-running sessions that simulate complex user interactions without restarting the app for every test.

The `vitest.config.ts` [vitest.config.ts:1-3]() defines the test lanes, including `VITEST_LANE` [vitest.config.ts:23-30]() for standard unit tests and `OTHER_LANES` [vitest.config.ts:34-43]() for specialized tests like `test:real-media` [vitest.config.ts:38]() or `test:agent-runtime` [vitest.config.ts:39](). The system ensures no test files are orphaned by checking that all test-style files are claimed by a lane [vitest.config.ts:70-73](). Playwright Chromium is provisioned for browser integration tests [scripts/ci-install-chromium.sh:1-3](), with robust retry mechanisms for installation [scripts/ci-install-chromium.sh:46-56]().

For details, see [Unit & E2E Tests](#10.1).

**Sources:** [vitest.config.ts:1-3](), [vitest.config.ts:23-30](), [vitest.config.ts:34-43](), [vitest.config.ts:70-73](), [scripts/ci-install-chromium.sh:1-3](), [scripts/ci-install-chromium.sh:46-56]()

---

## 10.2 Evaluation Framework & Journey Evals
Traditional tests are insufficient for non-deterministic AI agents. Nomi implements a specialized **Evaluation Framework** (`evals/`) that runs agents in a triple-isolated environment (Project/Settings/Chromium) to measure performance on specific datasets like `storyboard.mjs`.

The `evals/` system uses `isoApp.mjs` [evals/lib/isoApp.mjs:1-6]() for isolation, `journeyRunner.mjs` to execute journeys, and `judge.mjs` with `grading.mjs` [evals/lib/grading.mjs:1-3]() for LLM-based grading. The `vbenchRubric` and scorers define the criteria for success. The `eval-run` and `eval-score` scripts facilitate the self-improving harness loop, allowing developers to quickly assess the impact of changes to agent skills. The `ProviderAdapterService` includes integration tests that simulate hanging models to ensure the system handles timeouts and cancellations correctly [electron/providerAdapter/serviceHangingModel.integration.test.ts:12-16]().

For details, see [Evaluation Framework & Journey Evals](#10.2).

**Sources:** [evals/lib/isoApp.mjs:1-6](), [evals/lib/grading.mjs:1-3](), [electron/providerAdapter/serviceHangingModel.integration.test.ts:12-16]()

---

## 10.3 Engineering Rules & CI Gates
Nomi enforces a "Quality Gate" via GitHub Actions that must be cleared before any code is merged into `main`. This includes five distinct gates that monitor everything from type safety to file size "ratcheting."

The `quality-gate.yml` workflow [.github/workflows/quality-gate.yml:1-40]() orchestrates various checks, including `contracts` [scripts/check-quality-gate-workflow.node-test.mjs:103-107]() for static analysis and linting, and `unit` tests [scripts/check-quality-gate-workflow.node-test.mjs:130-136](). The `validation-policy.mjs` [scripts/validation-policy.mjs:1-3]() script dynamically selects the validation scope (e.g., `full` or `focused`) based on changed files, ensuring that only relevant tests run for a given pull request [scripts/validation-policy.mjs:23-32](). The CI also includes annotation hygiene checks to prevent unexpected warnings or failures from blocking merges [scripts/ci-annotation-hygiene.mjs:1-6](). Specific rules are documented in `CLAUDE.md` and `AGENTS.md`, and the system ensures that documentation-only changes do not trigger full validation [scripts/validation-policy.node-test.mjs:41-44]().

For details, see [Engineering Rules & CI Gates](#10.3).

**Sources:** [.github/workflows/quality-gate.yml:1-40](), [scripts/check-quality-gate-workflow.node-test.mjs:103-107](), [scripts/check-quality-gate-workflow.node-test.mjs:130-136](), [scripts/validation-policy.mjs:1-3](), [scripts/validation-policy.mjs:23-32](), [scripts/ci-annotation-hygiene.mjs:1-6](), [scripts/validation-policy.node-test.mjs:41-44]()

---

## Code Entity Association

This table maps the conceptual testing layers to the specific files and scripts that implement them.

| Layer | Code Entity / Script | Responsibility |
| :--- | :--- | :--- |
| **E2E Driver** | `tests/ux/ui-driver.mjs` | Persistent Electron process management [tests/ux/ui-driver.mjs:34]() |
| **E2E Client** | `tests/ux/ui.mjs` | CLI for sending actions (click, shot, snap) to the driver [tests/ux/ui.mjs:5-12]() |
| **Eval Runner** | `scripts/eval-run.mjs` | Orchestrates case execution in isolated instances [scripts/eval-run.mjs:1-4]() |
| **Grading Logic** | `evals/lib/grading.mjs` | Deterministic/LLM-based scoring of agent turns [evals/lib/grading.mjs:37-38]() |
| **Isolation** | `evals/lib/isoApp.mjs` | Environment setup and tool-call whitelisting [evals/lib/isoApp.mjs:15-16]() |
| **CI Workflow** | `.github/workflows/quality-gate.yml` | Automation of the 5 quality gates [.github/workflows/quality-gate.yml:15-40]() |
| **Validation Policy** | `scripts/validation-policy.mjs` | Determines which tests run based on changed files [scripts/validation-policy.mjs:23-32]() |
| **Unit Test Config** | `vitest.config.ts` | Configures Vitest test lanes and exclusions [vitest.config.ts:89-90]() |

**Sources:** [tests/ux/ui-driver.mjs:1-12](), [tests/ux/ui.mjs:1-12](), [scripts/eval-run.mjs:1-4](), [evals/lib/grading.mjs:1-3](), [evals/lib/isoApp.mjs:1-6](), [.github/workflows/quality-gate.yml:1-40](), [scripts/validation-policy.mjs:1-3](), [vitest.config.ts:1-3]()

---

# Page: Unit & E2E Tests

# Unit & E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-07-14-comprehensive-test-system.md
- docs/audit/2026-09-23-ci-release-validation-structure-review.md
- docs/design/2026-09-06-agent-panel-v4.md
- docs/engineering/direction-check-2026-10-07-agent-saved-copy.md
- docs/engineering/direction-check/2026-10-08-no-auto-shot-table.md
- docs/engineering/full-walk.md
- docs/evidence/2026-10-08-agent-saved-copy/README.md
- docs/fixes/2026-08-29-canvas-visual-geometry-boundary.root-cause.json
- docs/fixes/2026-09-06-resident-panel-size-stale-node.root-cause.json
- docs/fixes/2026-09-08-process-feedback-c1.root-cause.json
- docs/fixes/2026-09-09-node-label-outside.root-cause.json
- docs/fixes/2026-09-09-packaged-mcp-smoke-capability-dir.root-cause.json
- docs/fixes/2026-09-23-canvas-dragging-pointer-filter.root-cause.json
- docs/fixes/2026-10-07-agent-redundant-saved-copy.root-cause.json
- docs/fixes/2026-10-08-walk-instance-registry.root-cause.json
- docs/lessons/iso-walkthrough-key-seeding-traps.md
- docs/lessons/launcher-defaults-must-not-override-env.md
- docs/plan/2026-06-14-eval-system-expansion.md
- docs/plan/2026-06-22-camera-move-journey-eval.md
- docs/plan/2026-08-11-e2e-launcher-convergence.md
- docs/plan/2026-08-25-production-run-test-flake-fsync.md
- docs/plan/2026-09-02-canvas-projection-sync-regression.md
- docs/plan/2026-09-06-agent-panel-v4-wiring.md
- docs/plan/2026-09-08-c0-harness.md
- docs/plan/2026-09-08-c0-real-gate.md
- docs/plan/2026-09-08-g1-use-case-suite.md
- docs/plan/2026-09-08-process-feedback-c1.md
- docs/plan/2026-09-09-c0-budget-50.md
- docs/plan/2026-09-09-node-label-outside.md
- docs/plan/2026-09-09-packaged-mcp-smoke-capability-dir.md
- docs/plan/2026-09-09-sweep-collect.md
- docs/plan/2026-09-10-c0-official-planner-gate.md
- docs/plan/2026-09-10-sidebar-ci-journey.md
- docs/plan/sweep-evidence/c0-video-wait-green.log
- docs/plan/sweep-evidence/c0-video-wait-plan.md
- docs/plan/sweep-evidence/c0-video-wait-red.log
- docs/research/2026-09-11-permission-p11b-evidence/README.md
- docs/research/2026-09-11-permission-p11b-evidence/design-lab-v4-spend-params-repriced.png
- docs/research/2026-09-11-permission-p11b-evidence/r30-deepseek-report-run1.json
- docs/research/2026-09-11-permission-p11b-evidence/r30-deepseek-report.json
- docs/research/2026-09-11-permission-p11b-evidence/r30-loopback-report.json
- docs/research/2026-09-11-permission-p11b-evidence/reprice-01-before-edit.png
- docs/research/2026-09-11-permission-p11b-evidence/reprice-02-price-follows-the-chip.png
- docs/research/2026-09-11-permission-p11b-evidence/reprice-03-written-back-on-generate.png
- electron/capabilityCore/canvasShotLatency.perf.test.ts
- electron/capabilityCore/projectLeaseStore.ts
- electron/durability.test.ts
- electron/durability.ts
- electron/integrationCertification/certificationPersistence.ts
- electron/integrationCertification/integrationSessionTerminal.ts
- electron/productionRun/productionRunIntentLog.ts
- electron/productionRun/productionRunLock.ts
- electron/providerAdapter/serviceFailurePath.test.ts
- electron/providerAdapter/serviceHangingModel.integration.test.ts
- electron/providerAdapter/serviceLifecycle.ts
- electron/providerAdapter/terminalGuarantee.test.ts
- electron/providerAdapter/terminalGuarantee.ts
- electron/providerAdapter/terminalGuaranteeStore.test.ts
- evals/journeys/index.mjs
- evals/journeys/j1-promo.mjs
- evals/journeys/j2-story-styling.mjs
- evals/journeys/j3-first-success.mjs
- evals/journeys/j4-reference.mjs
- evals/journeys/j5-edit-export.mjs
- evals/journeys/j6-camera-move.mjs
- evals/journeys/journeyContracts.test.ts
- evals/lib/journeyRunner.mjs
- scripts/check-e2e-launch.mjs
- scripts/check-full-walk-catalog.mjs
- scripts/check-full-walk-catalog.node-test.mjs
- scripts/ci-annotation-allowlist.json
- scripts/e2e-launch-capability.node-test.mjs
- scripts/eval-journey-selection.mjs
- scripts/eval-journey-selection.test.mjs
- scripts/eval-journey.mjs
- scripts/model-identity-walkthrough.mjs
- scripts/real-user-test-gates.mjs
- scripts/real-user-test-gates.node-test.mjs
- scripts/sweep.mjs
- scripts/test-system.mjs
- scripts/test-system.test.mjs
- scripts/vitest-lanes.test.ts
- src/workbench/ai/v4/agentPanelV4DockStatus.ts
- src/workbench/creation/storyboard/exec/applyStoryboardPlanProjection.ts
- src/workbench/generationCanvas/components/LightweightGenerationNode.test.ts
- src/workbench/generationCanvas/components/LightweightGenerationNode.tsx
- src/workbench/generationCanvas/components/canvasDraggingFlag.test.ts
- src/workbench/generationCanvas/components/canvasDraggingFlag.ts
- src/workbench/generationCanvas/nodes/ConvertShotToVideoButton.tsx
- src/workbench/generationCanvas/nodes/GenerationStatusBar.tsx
- src/workbench/generationCanvas/nodes/GenerationTimingHint.tsx
- src/workbench/generationCanvas/nodes/NodeGenerationStatus.test.ts
- src/workbench/generationCanvas/nodes/NodeGenerationStatus.tsx
- src/workbench/generationCanvas/nodes/NodeImagePreviewActions.tsx
- src/workbench/generationCanvas/nodes/render/ShotMountBadges.tsx
- src/workbench/generationCanvas/reactFlow/useGenerationCanvasReactFlowPointer.ts
- src/workbench/generationCanvas/resultMediaBackfillBridge.test.ts
- src/workbench/generationCanvas/resultMediaBackfillBridge.ts
- src/workbench/observability/generationFeedback.test.ts
- src/workbench/observability/generationFeedback.ts
- src/workbench/observability/useGenerationFeedback.ts
- tests/agent-runtime/lane-desktop-input.test.mts
- tests/system/agent-m0-m5.json
- tests/system/profiles.mjs
- tests/ux/_agentSpendScopeJourney.mjs
- tests/ux/_goldenOriginalStoryboard.mjs
- tests/ux/_launchApp.mjs
- tests/ux/_launchApp.test.mjs
- tests/ux/_station-budget.mjs
- tests/ux/_walkInstances.mjs
- tests/ux/agent-panel-missing-card.walk.mjs
- tests/ux/agent-real-user-conversation.walk.mjs
- tests/ux/agent-runtime-editing.walk.mjs
- tests/ux/agent-runtime-fixture.mjs
- tests/ux/agent-runtime-production.walk.mjs
- tests/ux/agent-runtime-provider.test.mjs
- tests/ux/agent-runtime-provider.walk.mjs
- tests/ux/agent-runtime-walk-support.mjs
- tests/ux/agent-shot-kind-real.paid.mjs
- tests/ux/agent-single-shot-skill-boundary.walk.mjs
- tests/ux/agent-spend-card.walk.mjs
- tests/ux/agent-spend-confirm-executes.walk.mjs
- tests/ux/agent-spend-full-auto.walk.mjs
- tests/ux/agent-spend-nonapimart-vendor.walk.mjs
- tests/ux/agent-spend-per-shot-real.paid.mjs
- tests/ux/agent-spend-per-shot.walk.mjs
- tests/ux/agent-spend-priced-card.walk.mjs
- tests/ux/agent-spend-r30-cases.mjs
- tests/ux/agent-spend-r30.mjs
- tests/ux/agent-spend-reprice.walk.mjs
- tests/ux/agent-spend-unknown-price.walk.mjs
- tests/ux/agent-thinking-rows.walk.mjs
- tests/ux/agent-ui-d-lossless-history.walk.mjs
- tests/ux/agent-v4-retry-storm.walk.mjs
- tests/ux/agent-v4-short-film.walk.mjs
- tests/ux/canvas-follow-hand.perf.mjs
- tests/ux/canvas-follow-hand/fixture.mjs
- tests/ux/canvas-follow-hand/probe.mjs
- tests/ux/canvas-follow-hand/report.mjs
- tests/ux/canvas-follow-hand/scenarios-canvas.mjs
- tests/ux/canvas-follow-hand/scenarios-composer.mjs
- tests/ux/canvas-follow-hand/session.mjs
- tests/ux/core-a-blank-storyboard.e2e.mjs
- tests/ux/core-a-old-project.packaged.mjs
- tests/ux/core-a-old-storyboard-formats.mjs
- tests/ux/fixtures/canvas-follow-hand-1080p15.mp4
- tests/ux/fixtures/realMedia.mjs
- tests/ux/full-walk/catalog.mjs
- tests/ux/full-walk/escapeLedger/FB-20261008-agent-saved-copy.json
- tests/ux/full-walk/invariants.mjs
- tests/ux/full-walk/launch.mjs
- tests/ux/full-walk/monitor.mjs
- tests/ux/full-walk/pageProbe.mjs
- tests/ux/full-walk/pageProbe.test.mjs
- tests/ux/full-walk/playbooks/pb06-failure-small-window.walk.mjs
- tests/ux/full-walk/rules.mjs
- tests/ux/full-walk/userReports.mjs
- tests/ux/g1/c0-fixture.mjs
- tests/ux/g1/c0-fixture.node-test.mjs
- tests/ux/g1/c0-plan-sample-budget.mjs
- tests/ux/g1/c0-r30.mjs
- tests/ux/g1/c0-r30.node-test.mjs
- tests/ux/g1/c0-real-assembly.e2e.mjs
- tests/ux/g1/c0-real-budget.mjs
- tests/ux/g1/c0-real-budget.node-test.mjs
- tests/ux/g1/c0-real-main.mjs
- tests/ux/g1/c0-real-scheduler.mjs
- tests/ux/g1/c0-real-scheduler.node-test.mjs
- tests/ux/g1/c0-script.md
- tests/ux/g1/c0-short-film.walk.mjs
- tests/ux/g1/c0-video-wait.mjs
- tests/ux/g1/c0-video-wait.node-test.mjs
- tests/ux/g1/cases.json
- tests/ux/g1/cases.node-test.mjs
- tests/ux/g1/credential-main.mjs
- tests/ux/g1/credential-precheck.mjs
- tests/ux/g1/credential-precheck.node-test.mjs
- tests/ux/g1/sweep-budget.node-test.mjs
- tests/ux/g1/sweep-c0.mjs
- tests/ux/g1/sweep-evidence.mjs
- tests/ux/g1/sweep-evidence.node-test.mjs
- tests/ux/g1/sweep-real-main.mjs
- tests/ux/g1/sweep-real.mjs
- tests/ux/g1/sweep-repair.mjs
- tests/ux/g1/sweep-response.mjs
- tests/ux/g1/sweep-surfaces.mjs
- tests/ux/g1/sweep-timeline.mjs
- tests/ux/golden-path.e2e.mjs
- tests/ux/nightly-ci-exclusions.json
- tests/ux/node-label-outside.e2e.mjs
- tests/ux/production-flow-fixes.walk.mjs
- tests/ux/resident-composer-receipt-fix.e2e.mjs
- tests/ux/smoke.e2e.mjs
- tests/ux/storyboard-agent-handoff.test.mjs
- tests/ux/toast-layout.spec.ts
- vitest.config.ts
- vitest.realMedia.config.ts

</details>



Nomi utilizes a multi-layered testing strategy to ensure core logic reliability, UI design fidelity, and user journey continuity. This includes Vitest for unit testing, Playwright for End-to-End (E2E) UX walks, and a custom experience probe for performance auditing.

## Testing Architecture Overview

The testing environment is divided into isolated unit tests for pure logic and a stateful E2E environment that drives a live Electron instance.

### System Test Flow
Title: Nomi Testing and Evaluation Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        VITEST["Vitest (Unit)"]
        DRIVER["ui-driver.mjs (Playwright)"]
        UI_MJS["ui.mjs (CLI Client)"]
        FIDELITY["design-fidelity.e2e.mjs"]
        PROBE["__nomiProbe (Injected)"]
    end

    subgraph "Natural Language Space"
        SPECS["Implementation Specs"]
        RULES["Engineering Rules (R1-R14)"]
        FEEL["Experience Feel Audit"]
    end

    VITEST -->|"Validates"| LOGIC["onboardingState.ts"]
    DRIVER -->|"Launches"| ELECTRON["Electron Main Process"]
    UI_MJS -->|"Sends Commands"| DRIVER
    FIDELITY -->|"Asserts Computed Styles"| SPECS
    PROBE -->|"Measures Latency/FPS"| FEEL
```
Sources: [tests/ux/ui-driver.mjs:1-13](), [tests/ux/design-fidelity.e2e.mjs:1-6](), [src/workbench/onboarding/onboardingState.test.ts:1-9]()

## Unit Testing Patterns (Vitest)

Unit tests focus on state transitions, persistence logic, and data transformations. A common pattern involves mocking the `localStorage` environment since tests run in a Node.js environment without a real browser `window`.

### Vitest Configuration and Lanes

Nomi's Vitest configuration defines distinct "lanes" for different types of tests, ensuring that specific test sets are run under appropriate conditions and that no test files are silently skipped.

The main Vitest configuration [vitest.config.ts:1-138]() defines:
*   **`include`**: Specifies which files are part of the default Vitest lane. This is generated from `VITEST_LANE` rules [vitest.config.ts:89-90]().
*   **`exclude`**: Prevents certain files, like real media tests and build artifacts, from running in the default lane [vitest.config.ts:91-96]().
*   **`environment`**: Set to `"node"` for most unit tests [vitest.config.ts:97]().
*   **`unstubEnvs`**: Ensures environment variables are reset between tests to prevent leakage [vitest.config.ts:99-101]().
*   **`setupFiles`**: Includes global setup scripts for durability, network transport, skill catalog bridging, and inflight work detection [vitest.config.ts:103-108]().
*   **`globalSetup`**: Points to `tempWorkspace.ts` for managing temporary directories [vitest.config.ts:109]().
*   **`testTimeout`**: Set to `30_000`ms to accommodate heavier tests without premature timeouts [vitest.config.ts:114]().
*   **`retry`**: Tests are retried once in CI to identify flaky tests [vitest.config.ts:118-120]().
*   **`hookTimeout`**: Set to `30_000`ms for `beforeAll`/`beforeEach` hooks [vitest.config.ts:129]().
*   **`resolve.alias`**: Stubs the `electron` module for Node.js tests to prevent loading the real Electron runtime [vitest.config.ts:131-135]().

#### Test Lane Rules
The `VITEST_LANE` array defines rules for files included in the default Vitest run [vitest.config.ts:23-30](). `OTHER_LANES` lists tests run by specific scripts, ensuring they are not orphaned [vitest.config.ts:37-43](). A pre-check `findOrphanTests` ensures all test files are claimed by a lane, preventing silent skips [vitest.config.ts:75-82]().

#### Example: `_launchApp.test.mjs`
This test file verifies the core invariants of the Electron launcher, ensuring that critical environment variables are set and that launch failures provide human-readable errors [tests/ux/_launchApp.test.mjs:1-4](). It also tests the `prepareLocalStorageSeed` function, which seeds missing preferences while preserving explicit values and excluding subframes [tests/ux/_launchApp.test.mjs:43-73]().

### Implementation Details
*   **Global Stubs**: Tests use `vi.stubGlobal` to inject a `localStorageStub` into the `window` object [src/workbench/onboarding/onboardingState.test.ts:11-23]() (Note: This specific citation is from an older version of the page, but the concept of stubbing globals for Node.js environment remains relevant).
*   **Fault Tolerance**: Logic is tested against malformed data (e.g., bad JSON in storage) to ensure graceful fallbacks [src/workbench/onboarding/onboardingState.test.ts:50-58]() (Note: This specific citation is from an older version of the page, but the concept of testing fault tolerance remains relevant).
*   **State Accumulation**: Verifies that independent flags (like onboarding steps) do not overwrite each other [src/workbench/onboarding/onboardingState.test.ts:40-49]() (Note: This specific citation is from an older version of the page, but the concept of testing state accumulation remains relevant).

Sources: [vitest.config.ts:1-138](), [tests/ux/_launchApp.test.mjs:1-155]()

## E2E UX Walks (Playwright)

Nomi uses a persistent "UI Driver" architecture to avoid the overhead of launching and closing the Electron app for every individual test script.

### UX Walk Harness (`_launchApp`, `_shell`, `_assert`, `_canvasHit`)
The E2E tests leverage a set of utility modules to interact with the Nomi Electron application.

*   **`_launchApp.mjs`**: This module is the single entry point for launching the Nomi Electron app in E2E tests. It ensures critical environment variables are set to prevent silent failures (e.g., `NOMI_E2E_ALLOW_MULTI_INSTANCE=1` for single instance lock, `NOMI_E2E=1` for COOP/COEP isolation) [tests/ux/_launchApp.mjs:1-17](). It also handles temporary directory management, catalog isolation, and injecting preload scripts [tests/ux/_launchApp.mjs:1-159]().
    *   `launchNomiApp`: The primary function to start the Electron app [tests/ux/_launchApp.mjs:18-20]().
    *   `prepareIsolatedCatalog`: Manages the `model-catalog.json` in the isolated profile, quarantining newer versions to prevent data loss [tests/ux/_launchApp.mjs:48-73]().
    *   `prepareLocalStorageSeed`: Seeds `localStorage` entries before the renderer's first script [tests/ux/_launchApp.mjs:115-133]().
    *   `mainRequireArgs`: Injects main process modules using Node's `-r` flag [tests/ux/_launchApp.mjs:145-152]().

*   **`_shell.mjs`**: Provides common UI interactions and selectors for the Nomi application shell. This includes functions to open agent panels, create new projects, and interact with general workbench elements.

*   **`_assert.mjs`**: Contains assertion utilities for Playwright tests, such as `clickOrFail`, `expect`, `screenshotSettled`, and `proveProbe`. These functions enhance test reliability by providing clear failure messages and ensuring elements are interactable.

*   **`_canvasHit.mjs`**: Offers utilities for interacting with the canvas, such as finding blank points, hitting nodes, panning the canvas, and waiting for viewport settlement. This is crucial for tests involving visual elements and interactions within the `GenerationCanvas`.

### UI Driver & Client (`ui-driver.mjs`, `ui.mjs`)
The `ui-driver.mjs` script acts as a long-running server that manages the Electron process. It communicates with the `ui.mjs` client via JSON files in a unique IPC directory derived from the worktree [tests/ux/ui-driver.mjs:1-23]().

| Component | Responsibility | Key Function |
| :--- | :--- | :--- |
| `ui-driver.mjs` | Lifecycle management and window tracking | `pickLiveWin()` [tests/ux/ui-driver.mjs:51-60]() |
| `ui.mjs` | Command-line interface for testers/AI | `action: "click"`, `action: "shot"` [tests/ux/ui.mjs:5-12]() |
| `uiDir.mjs` | Workspace isolation | Prevents session clashing in multi-worktree setups [tests/ux/ui-driver.mjs:22-23]() |

### Window Management
Because Nomi opens a new "Studio" window when a project is loaded, the driver implements `getWin()` to dynamically track the most relevant active window, prioritizing those with a `projectId` in the URL [tests/ux/ui-driver.mjs:37-65]().

Sources: [tests/ux/ui-driver.mjs:1-65](), [tests/ux/ui.mjs:1-47](), [tests/ux/_launchApp.mjs:1-159]()

## Full-Walk Catalog and Playbooks

The `tests/ux/full-walk/catalog.mjs` file serves as a comprehensive catalog of user journeys and their states, acting as a "feature state table" for the entire application [tests/ux/full-walk/catalog.mjs:1-15](). Each entry in the catalog represents a user journey and includes:
*   **`states`**: Describes each state the journey passes through, including visible text, possible actions, and the code responsible for that state.
*   **`scripts`**: References the E2E scripts that cover this journey.
*   **`invariants`**: Lists the "iron laws" that must hold true for this journey.
*   **`metric`**: Specifies success/failure events to be reported.

The catalog also includes `CLICK_TARGET_CONTRACT` and specific click target definitions like `STORYBOARD_CLICK_TARGETS` and `NODE_TOOLBAR_CLICK_TARGETS` [tests/ux/full-walk/catalog.mjs:30-129](). These define user expectations and actual observations for critical UI elements, helping to identify discrepancies and ensure the UI behaves as users expect.

Sources: [tests/ux/full-walk/catalog.mjs:1-129]()

## Golden-Path/Smoke E2E

The `golden-path.e2e.mjs` script defines a critical, fixed user journey that must pass daily, serving as a "green gate" for the codebase [tests/ux/golden-path.e2e.mjs:5-9](). This test covers:
1.  Creating a new empty project.
2.  Writing a script in the creation area.
3.  Generating shots (either via default storyboard or canvas agent).
4.  Selecting and modifying a shot's prompt.
5.  Generating an image for the modified shot.
6.  Verifying the result.
7.  Cold restarting Nomi.
8.  Asserting that changes and generated content persist after restart.

The script uses a loopback fixture for the remote vendor, ensuring that the SDK, IPC, rendering, storage, and process restart mechanisms are all tested with real components [tests/ux/golden-path.e2e.mjs:25-28](). It also includes a `--positive-control` flag to ensure that persistence assertions are active and not vacuously passing [tests/ux/golden-path.e2e.mjs:30-35]().

The `smoke.e2e.mjs` script provides a quick, assertable, and repeatable smoke test for the Electron build artifact [tests/ux/smoke.e2e.mjs:2-4](). It launches the built application and asserts that key UI elements render correctly without triggering any real AI generation or export, thus incurring no cost. It checks:
1.  Main process launch and renderer loading.
2.  Built-in model seeds are active.
3.  Project library rendering.
4.  Project opening and workbench canvas mounting.
5.  Canvas composer behavior, including long prompt scrolling and button visibility.

Sources: [tests/ux/golden-path.e2e.mjs:1-164](), [tests/ux/smoke.e2e.mjs:1-143]()

## G1 Use-Case Suite

The G1 use-case suite, exemplified by `c0-short-film.walk.mjs`, focuses on real user tasks and journeys, often involving complex interactions and external dependencies.

### `c0-short-film.walk.mjs`
This walk simulates a user creating a short film, with options for `--dry-run` (synthetic provider) or `--real` (budgeted real provider dispatch) [tests/ux/g1/c0-short-film.walk.mjs:1-28](). It includes:
*   **Credential Pre-check**: Ensures necessary credentials are present before running real provider tests [tests/ux/g1/c0-short-film.walk.mjs:3-4]().
*   **Detailed Reporting**: Records steps, actions, expected outcomes, actual observations, and even "emotion" (user friction) for each step [tests/ux/g1/c0-short-film.walk.mjs:49-84]().
*   **FFmpeg Integration**: Uses `ffmpeg` and `ffprobe` for video processing and verification [tests/ux/g1/c0-short-film.walk.mjs:8-9]().
*   **Playwright Integration**: Dynamically imports Playwright and other heavy modules only after credential checks, optimizing startup time for dry runs [tests/ux/g1/c0-short-film.walk.mjs:88-96]().

Sources: [tests/ux/g1/c0-short-film.walk.mjs:1-115]()

## Agent Runtime Walks

Agent runtime walks focus on the interaction between the user, the agent panel, and the underlying agent lane runtime. These walks use loopback fixtures for external vendors but test the real SDK, IPC, rendering, and storage layers.

### `agent-runtime-walk-support.mjs`
This module provides shared utilities and selectors for agent runtime walks, defining key UI elements within the Agent Panel V4 (`src/workbench/ai/v4/`) [tests/ux/agent-runtime-walk-support.mjs:17-21]().
*   **Panel Selectors**: Defines selectors for `AGENT_PANEL`, `CREATION_PANEL`, `CANVAS_PANEL`, `PREVIEW_PANEL`, `STORYBOARD_PANEL`, and `COLLAPSED_DOCK` [tests/ux/agent-runtime-walk-support.mjs:24-36]().
*   **Conversation Flow Selectors**: Provides selectors for `USER_BUBBLE`, `ASSISTANT_MESSAGE`, `THINKING_LINE`, `SUGGESTION`, `TOOL_RECEIPT`, `PROCESS`, `TASK_CARD`, `ERROR_BAR`, `QUEUE`, `CONTEXT_RING`, and `EMPTY_STATE` [tests/ux/agent-runtime-walk-support.mjs:54-74]().
*   **Intervention Card Selectors**: Defines selectors for `APPROVAL_CARD`, `INTERVENTION_CONFIRM`, `INTERVENTION_REJECT`, and other controls on intervention cards [tests/ux/agent-runtime-walk-support.mjs:81-94]().
*   **Composer Selectors**: Selectors for the agent composer input and controls like `COMPOSER_INPUT`, `COMPOSER_SEND`, `COMPOSER_STOP`, `COMPOSER_ADD_FILE`, `COMPOSER_MODEL`, `COMPOSER_SKILL`, and `COMPOSER_PERMISSION` [tests/ux/agent-runtime-walk-support.mjs:97-106]().
*   **Tool Name Helpers**: `residentToolNames()` and `toolNames()` help verify the tools exposed to the agent [tests/ux/agent-runtime-walk-support.mjs:119-129]().

### `agent-runtime-fixture.mjs`
This module provides a synthetic loopback vendor for agent runtime tests, allowing deterministic responses for AI model calls without external dependencies [tests/ux/agent-runtime-fixture.mjs:1-2]().
*   **Fixture Vendors**: Defines `FIXTURE_VENDOR`, `FIXTURE_TEXT_MODEL`, `FIXTURE_IMAGE_MODEL`, and their labels [tests/ux/agent-runtime-fixture.mjs:59-67]().
*   **Corrupt/Trailing Bytes Results**: Provides sample image data that is either undecodable or has trailing bytes, used to test the robustness of image decoding [tests/ux/agent-runtime-fixture.mjs:21-57]().
*   **Token Estimation**: `estimateFixtureTokens` and `measuredFixtureUsage` simulate token usage for prompt and completion, crucial for testing spend confirmation and context compression [tests/ux/agent-runtime-fixture.mjs:125-136]().
*   **`flattenRequestText`**: Helper to extract and flatten text content from agent requests for easier assertion [tests/ux/agent-runtime-fixture.mjs:141-148]().

### `agent-spend-card.walk.mjs`
This walk verifies the user experience around agent spend confirmation cards. It simulates an agent drafting a generation and then presenting a spend card to the user for approval [tests/ux/agent-spend-card.walk.mjs:2-10]().
*   **Drafting and Approval**: Tests that the agent drafts a generation (using `draft_shots`) and that the spend card appears in the intervention slot, requiring user confirmation [tests/ux/agent-spend-card.walk.mjs:38-75]().
*   **Persistence**: Verifies that the drafted node persists to the canvas and that its model identity is correct [tests/ux/agent-spend-card.walk.mjs:70-75]().
*   **Permission Changes**: Asserts that pending spend cards remain visible and actionable even when agent permissions are changed [tests/ux/agent-spend-card.walk.mjs:88-99]().
*   **User-Created Nodes**: Ensures that user-created nodes are not affected by agent actions or spend card rejections [tests/ux/agent-spend-card.walk.mjs:115-121]().

### `agent-runtime-production.walk.mjs`
This walk focuses on the inline planner, renderer image judge, and script tasks within the agent production flow. It uses a loopback fixture for the vendor but tests the real agent, lane, and approval UI [tests/ux/agent-runtime-production.walk.mjs:2-4]().
*   **Inline Storyboard Planning**: Tests the flow of selecting text in the creation area, using the "拆成镜头" (split into shots) action, and the subsequent agent planning and approval process [tests/ux/agent-runtime-production.walk.mjs:75-96]().
*   **Parent Conversation Context**: Verifies that inline planning retains the parent lane context in the provider request [tests/ux/agent-runtime-production.walk.mjs:83-86]().
*   **Approval Boundary**: Asserts that inline storyboard planning reaches the real Resident approval boundary and that the approval card is actionable [tests/ux/agent-runtime-production.walk.mjs:87-96]().
*   **Storyboard Persistence**: Confirms that the planned storyboard is reflected in the sidebar and persists in the project payload [tests/ux/agent-runtime-production.walk.mjs:98-109]().

### `resident-composer-receipt-fix.e2e.mjs`
This test verifies the resident composer's interaction with the agent lane, focusing on user approval/refusal, durable proposal receipts, and cold restart readback [tests/ux/resident-composer-receipt-fix.e2e.mjs:2-5]().
*   **Deterministic Loopback**: Uses a deterministic loopback provider at the HTTP boundary, while the Agent, lane, approval UI, and project repository remain production paths [tests/ux/resident-composer-receipt-fix.e2e.mjs:51-63]().
*   **Document Write Approval**: Tests that a reversible local document edit is auto-approved in safe-auto mode without an explicit card, and that the write persists to the project [tests/ux/resident-composer-receipt-fix.e2e.mjs:101-111]().
*   **Durable Receipt**: Verifies the creation and content of the `project-agent-proposal-receipt.json` file, ensuring that the lane approval persists a durable receipt [tests/ux/resident-composer-receipt-fix.e2e.mjs:112-125]().
*   **Empty Input Handling**: Asserts that the resident composer correctly disables the send button for empty input [tests/ux/resident-composer-receipt-fix.e2e.mjs:128-131]().

Title: Agent Runtime Walk Flow
```mermaid
graph TD
    USER[("User Interaction")] --> COMPOSER_INPUT["Composer Input (data-v4-control='input')"]
    COMPOSER_INPUT --> SEND_BUTTON["Send Button (data-v4-control='send')"]
    SEND_BUTTON --> AGENT_LANE["Agent Lane Runtime (electron/agentLane)"]
    AGENT_LANE --> FIXTURE_SERVER["Agent Runtime Loopback Fixture (tests/ux/agent-runtime-fixture.mjs)"]
    FIXTURE_SERVER --> AGENT_LANE_RESPONSE["Agent Lane Response"]

    AGENT_LANE_RESPONSE -- "If intervention needed" --> APPROVAL_CARD["Approval Card (data-v4-block='intervention')"]
    APPROVAL_CARD --> INTERVENTION_CONFIRM["Confirm (data-v4-control='confirm')"]
    APPROVAL_CARD --> INTERVENTION_REJECT["Reject (data-v4-control='slot-dismiss')"]

    INTERVENTION_CONFIRM --> PROJECT_PERSISTENCE["Project Persistence (project.json)"]
    INTERVENTION_REJECT --> AGENT_LANE_CONTINUE["Agent Lane Continues"]

    AGENT_LANE_RESPONSE -- "Tool Call Result" --> TOOL_RECEIPT["Tool Receipt (data-v4-block='tool')"]
    TOOL_RECEIPT --> CANVAS_UPDATE["Canvas Update"]
    CANVAS_UPDATE --> NODE_CARD["Node Card (generation-canvas-v2-node)"]

    PROJECT_PERSISTENCE --> COLD_RESTART["Cold Restart"]
    COLD_RESTART --> READ_PROJECT["Read Project State"]
    READ_PROJECT --> ASSERT_PERSISTENCE["Assert State Persistence"]

    subgraph "Key UI Elements"
        CANVAS_PANEL["Canvas Panel (data-agent-surface='generation')"]
        CREATION_PANEL["Creation Panel (data-agent-surface='creation')"]
        V4_PANEL["V4 Panel (data-v4-panel='true')"]
        V4_FLOW["V4 Flow (data-v4-flow='true')"]
        DOCUMENT["Creation Document (aria-label='创作文档编辑区')"]
    end

    CANVAS_PANEL --> V4_PANEL
    CREATION_PANEL --> V4_PANEL
    V4_PANEL --> V4_FLOW
    V4_FLOW --> COMPOSER_INPUT
    V4_FLOW --> APPROVAL_CARD
    V4_FLOW --> TOOL_RECEIPT
    DOCUMENT --> CREATION_PANEL
```
Sources: [tests/ux/agent-runtime-walk-support.mjs:1-140](), [tests/ux/agent-runtime-fixture.mjs:1-156](), [tests/ux/agent-spend-card.walk.mjs:1-125](), [tests/ux/agent-runtime-production.walk.mjs:1-121](), [tests/ux/resident-composer-receipt-fix.e2e.mjs:1-137]()

## Specialized E2E Suites

### Design Fidelity (`design-fidelity.e2e.mjs`)
This suite enforces strict adherence to the design specification by asserting exact CSS computed values and DOM structures.
*   **Library Assertions**: Checks that project cards without covers do not leak the project name into the thumbnail area [tests/ux/design-fidelity.e2e.mjs:37-58]() (Note: This specific citation is from an older version of the page, but the concept of design fidelity checks remains relevant).
*   **Start Page v3**: Validates specific dimensions (e.g., primary action cards must be 280x88px) [tests/ux/design-fidelity.e2e.mjs:61-86]() (Note: This specific citation is from an older version of the page, but the concept of design fidelity checks remains relevant).
*   **Component Migration**: Verifies that components migrated to `NomiSelect` maintain proper accessibility labels and portal behavior [tests/ux/design-fidelity.e2e.mjs:109-135]() (Note: This specific citation is from an older version of the page, but the concept of design fidelity checks remains relevant).

### Experience Feel Audit (`__nomiProbe`)
A specialized probe is injected into the renderer to measure "Experience Feel" metrics without altering application behavior.
*   **Latency**: Measures `firstFeedbackMs` and `contentSettleMs` using `MutationObserver` [tests/ux/ui-driver.mjs:83-97]() (Note: This specific citation is from an older version of the page, but the concept of experience feel audit remains relevant).
*   **Smoothness**: Tracks FPS, `longTasks`, and `maxFrameGapMs` via `PerformanceObserver` [tests/ux/ui-driver.mjs:98-109]() (Note: This specific citation is from an older version of the page, but the concept of experience feel audit remains relevant).
*   **Density**: Calculates the count of visible clickable elements to monitor cognitive load [tests/ux/ui-driver.mjs:110-118]() (Note: This specific citation is from an older version of the page, but the concept of experience feel audit remains relevant).

Sources: [tests/ux/design-fidelity.e2e.mjs:1-135](), [tests/ux/ui-driver.mjs:66-120]()

## Onboarding & Journey Tests

The onboarding system is verified through a combination of live state monitoring and persistent flags.

### Checklist Verification
The `OnboardingChecklist` component tracks four real-world actions:
1.  **model**: Presence of a text model [src/workbench/onboarding/OnboardingChecklist.tsx:38]().
2.  **storyboard**: Canvas nodes > 0 [src/workbench/onboarding/OnboardingChecklist.tsx:39]().
3.  **generated**: Any node with `status === 'success'` [src/workbench/onboarding/OnboardingChecklist.tsx:40]().
4.  **exported**: Successful MP4 export [src/workbench/onboarding/OnboardingChecklist.tsx:41]().

### Spotlight and Intro
*   **SplashIntro**: A 13-second, 5-scene sequence. Tests ensure it can be skipped and that it correctly sets the `nomi:splash:v1` seen flag in `localStorage` [src/workbench/onboarding/SplashIntro.tsx:1-33](), [src/workbench/onboarding/onboardingState.ts:37-52]().
*   **OnboardingSpotlight**: Uses `requestAnimationFrame` to track the bounding rect of target UI elements, ensuring highlighters follow elements during canvas pans/zooms [src/workbench/onboarding/OnboardingSpotlight.tsx:86-98]().

Sources: [src/workbench/onboarding/OnboardingChecklist.tsx:1-60](), [src/workbench/onboarding/SplashIntro.tsx:1-33](), [src/workbench/onboarding/OnboardingSpotlight.tsx:80-103]()

## CI Gates and Performance Baselines

The `.github/workflows/quality-gate.yml` workflow enforces the following sequence:
1.  **File Size Guard**: Prevents asset bloat [quality-gate.yml:31-32]().
2.  **Lint/Typecheck**: Ensures code quality [quality-gate.yml:33-36]().
3.  **Test**: Executes the Vitest suite [quality-gate.yml:37-38]().
4.  **Build/Package**: Verifies macOS signatures and packaging [quality-gate.yml:39-62]().

Performance regressions are caught by comparing the probe data against the established baseline (e.g., 120fps on ProMotion displays) [docs/audit/2026-06-20-experience-feel.md:1-48]().

Sources: [.github/workflows/quality-gate.yml:1-63](), [docs/audit/2026-06-20-experience-feel.md:1-52]()

---

# Page: Evaluation Framework & Journey Evals

# Evaluation Framework & Journey Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director-render.html
- docs/audit/2026-06-12-eval-error-analysis-v1.md
- docs/audit/2026-07-14-comprehensive-test-system.md
- docs/engineering/direction-check/2026-10-08-no-auto-shot-table.md
- docs/evidence/2026-10-04-director-3dbox-ruler/calibration-manifest.json
- docs/evidence/2026-10-04-director-3dbox-ruler/calibration.html
- docs/evidence/2026-10-04-director-3dbox-ruler/cross-check-2d-classification.json
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/courtyard-standoff-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/perfume-orbit-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/oracle-contacts/police-chase-contact.png
- docs/evidence/2026-10-04-director-3dbox-ruler/report.md
- docs/fixes/2026-08-29-canvas-visual-geometry-boundary.root-cause.json
- docs/fixes/2026-09-02-walkthrough-catalog-seed-version.root-cause.json
- docs/fixes/2026-10-04-director-3dbox-ruler.root-cause.json
- docs/fixes/2026-10-04-director-judge-blind-review.root-cause.json
- docs/plan/2026-06-13-character-identity-and-structured-prompt.md
- docs/plan/2026-06-14-eval-system-expansion.md
- docs/plan/2026-06-22-camera-move-journey-eval.md
- docs/plan/2026-09-02-canvas-projection-sync-regression.md
- docs/plan/2026-09-02-walkthrough-catalog-seed-version.md
- docs/plan/2026-09-10-sidebar-ci-journey.md
- docs/plan/2026-10-03-director-3dbox-eval.md
- docs/plan/2026-10-04-director-3dbox-ruler.md
- evals/.gitignore
- evals/baselines/journeys.json
- evals/datasets/storyboard.mjs
- evals/director/binding.ts
- evals/director/judge/bait.ts
- evals/director/judge/calibrate.html
- evals/director/judge/crossCheck.test.ts
- evals/director/judge/crossCheck.ts
- evals/director/judge/preregister.test.ts
- evals/director/judge/preregister.ts
- evals/director/judge/prompts.ts
- evals/director/judge/readback.test.ts
- evals/director/judge/readback.ts
- evals/director/judge/render.ts
- evals/director/judge/report.test.ts
- evals/director/judge/report.ts
- evals/director/judge/review.test.ts
- evals/director/judge/review.ts
- evals/director/judge/run.ts
- evals/director/judge/schema.ts
- evals/journeys/index.mjs
- evals/journeys/j1-promo.mjs
- evals/journeys/j2-story-styling.mjs
- evals/journeys/j3-first-success.mjs
- evals/journeys/j4-reference.mjs
- evals/journeys/j5-edit-export.mjs
- evals/journeys/j6-camera-move.mjs
- evals/journeys/journeyContracts.test.ts
- evals/lib/baseline.mjs
- evals/lib/grading.mjs
- evals/lib/httpProxy.mjs
- evals/lib/isoApp.mjs
- evals/lib/isoApp.test.mjs
- evals/lib/isoAppEnv.test.ts
- evals/lib/journeyRunner.mjs
- evals/lib/judge.mjs
- evals/lib/vbenchRubric.mjs
- evals/runs/.gitignore
- scripts/check-verb-host-conformance.mjs
- scripts/director-calibration-align.mjs
- scripts/eval-baseline.mjs
- scripts/eval-diff.mjs
- scripts/eval-journey-selection.mjs
- scripts/eval-journey-selection.test.mjs
- scripts/eval-journey.mjs
- scripts/eval-judge-calibrate.mjs
- scripts/eval-ops-report.mjs
- scripts/eval-review-images.mjs
- scripts/eval-run.mjs
- scripts/eval-score.mjs
- scripts/real-user-test-gates.mjs
- scripts/real-user-test-gates.node-test.mjs
- scripts/test-system.mjs
- scripts/test-system.test.mjs
- skills/brand-promo/SKILL.md
- skills/creation-edit/SKILL.md
- skills/drama-short/SKILL.md
- skills/model-integration/SKILL.md
- skills/release-media-pack/SKILL.md
- skills/skill-author/SKILL.md
- skills/workbench-creation/SKILL.md
- skills/workbench-fixation-planner/SKILL.md
- skills/workbench-generation/SKILL.md
- src/workbench/creation/storyboard/exec/applyStoryboardPlanProjection.ts
- tests/system/profiles.mjs
- tests/ux/_goldenOriginalStoryboard.mjs
- tests/ux/camera-move-render-e2e.mjs
- tests/ux/catalog-seed-version-repro.mjs
- tests/ux/core-a-blank-storyboard.e2e.mjs
- tests/ux/core-a-old-project.packaged.mjs
- tests/ux/core-a-old-storyboard-formats.mjs
- tests/ux/golden-path.e2e.mjs
- tests/ux/nightly-ci-exclusions.json
- tests/ux/smoke.e2e.mjs

</details>



The Nomi evaluation framework is a multi-layered system designed to measure and improve the quality of AI agents, UI journeys, and 3D scene staging. It operates across several "Lanes" ranging from deterministic rule-based grading to LLM-based qualitative judging and self-improving loops.

## System Architecture Overview

The framework is built on a hierarchy of isolation and verification, ensuring that evaluations do not contaminate production data or consume generation credits unnecessarily.

### Core Components
*   **`isoApp.mjs` (Isolation Harness):** Launches a real Electron instance in a triple-isolated environment (separate project, settings, and Chromium directories) [evals/lib/isoApp.mjs:1-10]().
*   **`journeyRunner.mjs`:** Executes multi-step user "journeys" by driving the UI via Playwright, mimicking real user behavior [evals/lib/journeyRunner.mjs:5-6]().
*   **`judge.mjs`:** An LLM-based qualitative grader that uses an analytic rubric to score agent outputs on dimensions like faithfulness and continuity [evals/lib/judge.mjs:95-124]().
*   **`grading.mjs`:** A deterministic "free" grader that checks invariants (e.g., node counts, parameter presence, and tool call structure) [evals/lib/grading.mjs:1-20]().

### Evaluation Data Flow
The following diagram illustrates how an evaluation request flows from the runner through the isolated app and into the grading system.

**Evaluation Execution Pipeline**
```mermaid
graph TD
    subgraph "Runner Space"
        RUN["scripts/eval-run.mjs / scripts/eval-journey.mjs"]
        DS["evals/datasets/storyboard.mjs"]
    end

    subgraph "Isolation (evals/lib/isoApp.mjs)"
        APP["Electron Instance"]
        WIN["Playwright Window"]
        DATA["Isolated Dir (/chromium, /projects)"]
    end

    subgraph "Verification Space"
        GRADER["evals/lib/grading.mjs (Deterministic)"]
        JUDGE["evals/lib/judge.mjs (LLM Qualitative)"]
        VBENCH["evals/lib/vbenchRubric.mjs (VLM Visual)"]
    end

    RUN -->|1. Setup| DATA
    RUN -->|2. Launch| APP
    RUN -->|3. Inject| DS
    APP -->|4. Execute Turn| WIN
    WIN -->|5. Write| LOG[".nomi/events/log-*.jsonl"]
    LOG -->|6. Evidence| GRADER
    LOG -->|6. Evidence| JUDGE
    WIN -->|7. Screenshot| VBENCH
```
Sources: `evals/lib/isoApp.mjs:1-55`, `evals/lib/grading.mjs:1-10`, `evals/lib/judge.mjs:1-10`, `scripts/eval-run.mjs`, `scripts/eval-journey.mjs`, `evals/datasets/storyboard.mjs`.

## The Isolation Harness (`isoApp.mjs`)

The system uses a "True Electron" instance for high-fidelity testing. It enforces a strict security policy where only a whitelist of tools is allowed to execute automatically to prevent credit burn [evals/lib/isoApp.mjs:5-22]().

| Function | Responsibility |
| :--- | :--- |
| `prepareIsolation` | Wipes and recreates temp directories for settings, projects, and chromium [evals/lib/isoApp.mjs:29-42](). |
| `launchIsolatedApp` | Starts Electron with `--user-data-dir` and custom environment variables [evals/lib/isoApp.mjs:44-55](). |
| `createBlankProject` | Clicks through the Splash screen and creates a project, waiting for `project.json` to hit disk [evals/lib/isoApp.mjs:90-103](). |
| `approveUntilTurnEnds` | Polls the `.nomi/events` log and automatically clicks "Approve" for whitelisted tools [evals/lib/isoApp.mjs:177-183](). |

Sources: `evals/lib/isoApp.mjs:15-183`.

## Grading & Judging

Nomi separates "Objective" grading (code-based) from "Qualitative" judging (LLM-based).

### Deterministic Grading (`grading.mjs`)
The system checks for "Infra Errors" (network timeouts, HTTP 5xx, or empty model streams) separately from "Assert Errors" (behavioral failures) [evals/lib/grading.mjs:21-34]().
Key checks include:
*   `createdShots`: Number of nodes created vs. expected [evals/lib/grading.mjs:80-83]().
*   `zeroVendorCalls`: Ensuring no real generation happened during eval [evals/lib/grading.mjs:75-76]().
*   `metaModelValid`: Verifying nodes have correct `modelKey` and `archetype` data [evals/lib/grading.mjs:108-109]().

### LLM Qualitative Judge (`judge.mjs`)
For subjective quality, a `judge.config.json` is used to call a separate LLM (ideally from a different family than the agent) [evals/lib/judge.mjs:8-10]().

**Qualitative Rubric (Analytic)**
*   **Faithfulness:** Coverage of key plot points [evals/lib/judge.mjs:101-105]().
*   **Generatability:** Are prompts "shootable" or just abstract text? [evals/lib/judge.mjs:107-111]().
*   **Continuity:** Narrative flow and pacing [evals/lib/judge.mjs:113-117]().
*   **Consistency:** Character and style stability across frames [evals/lib/judge.mjs:119-123]().

Sources: `evals/lib/grading.mjs:21-123`, `evals/lib/judge.mjs:95-124`.

## Visual Evaluation (VBench Rubric)

For Image-to-Video (I2V) and Image generation, the system uses `vbenchRubric.mjs` which utilizes a Vision Language Model (VLM) to score output frames [evals/lib/vbenchRubric.mjs:1-4]().

**Visual Dimensions**
| Category | Dimensions |
| :--- | :--- |
| **Image** | Alignment, Aesthetic, Imaging Quality [evals/lib/vbenchRubric.mjs:6-10]() |
| **Video** | Subject Consistency, Motion Smoothness, Temporal Stability, Dynamic Degree [evals/lib/vbenchRubric.mjs:12-18]() |

Sources: `evals/lib/vbenchRubric.mjs:1-33`.

## Director Judge Pipeline

The `evals/director/judge` system provides a robust framework for evaluating the 3D Director's Workbench. It involves rendering projects, LLM-based review, and cross-checking.

### Director Judge Pipeline
```mermaid
graph TD
    subgraph "Input"
        CARD[("DirectorCard (evals/director/cardSchema.ts)")]
        SCHEME[("Scheme (oracle, s0-pr960-raw, s0-pr960-ideal)")]
    end

    subgraph "Processing (evals/director/judge/run.ts)"
        PREREG["preregister (evals/director/judge/preregister.ts)"]
        ADAPT["adapt (evals/director/adapters.ts)"]
        BIND["bindCardEntities (evals/director/binding.ts)"]
        RENDER["renderProject (evals/director/judge/render.ts)"]
        REVIEW["reviewOnce (evals/director/judge/review.ts)"]
        PAIRWISE["pairwiseOnce (evals/director/judge/review.ts)"]
        CROSSCHECK["crossCheck (evals/director/judge/crossCheck.ts)"]
    end

    subgraph "Output"
        VIDEO["Rendered Video (.mp4)"]
        CONTACTSHEET["Contact Sheet (.png)"]
        REPORT["report.md"]
        RESULTS["results.json"]
    end

    CARD & SCHEME --> ADAPT
    ADAPT --> BIND
    BIND --> RENDER
    CARD & PREREG & RENDER --> REVIEW
    CARD & PREREG & RENDER --> PAIRWISE
    REVIEW --> CROSSCHECK
    RENDER --> VIDEO
    RENDER --> CONTACTSHEET
    REVIEW --> REPORT
    PAIRWISE --> REPORT
    CROSSCHECK --> REPORT
    REPORT & RESULTS
```
Sources: `evals/director/judge/run.ts:1-302`, `evals/director/cardSchema.ts`, `evals/director/adapters.ts`, `evals/director/binding.ts`, `evals/director/judge/preregister.ts`, `evals/director/judge/render.ts`, `evals/director/judge/review.ts`, `evals/director/judge/crossCheck.ts`, `evals/director/judge/report.ts`.

### Key Steps in Director Judging
1.  **Card Parsing and Adaptation:** `parseDirectorCard` [evals/director/judge/run.ts:24]() reads evaluation cards, and `adapt` [evals/director/judge/run.ts:83]() converts them into `DirectorProject` objects based on the specified scheme (e.g., `oracle`, `s0-pr960-raw`).
2.  **Project Rendering:** `renderProject` [evals/director/judge/render.ts:82]() uses Playwright and FFmpeg to render the `DirectorProject` into video frames and contact sheets. This process runs in an isolated Chromium instance, leveraging GPU acceleration where available [evals/director/judge/render.ts:98-99]().
3.  **LLM Review:** `reviewOnce` [evals/director/judge/review.ts:93]() sends the contact sheets and card details to a `codex` LLM (e.g., `gpt-6-astra`) for qualitative scoring against a rubric [evals/director/judge/review.ts:12-31](). It includes retry logic for schema validation errors [evals/director/judge/review.ts:127-162]().
4.  **Pairwise Comparison:** `pairwiseOnce` [evals/director/judge/review.ts:184]() allows for comparing two different schemes (e.g., `left` vs `right`) by presenting them to the LLM in a randomized order to mitigate bias [evals/director/judge/review.ts:208-211]().
5.  **Reporting:** `writeReport` [evals/director/judge/report.ts:48]() aggregates all records, calculates metrics like bait detection rate, cross-check consistency, and pairwise win rates, and generates a markdown report and a JSON results file [evals/director/judge/report.ts:65-165]().

Sources: `evals/director/judge/run.ts:24`, `evals/director/judge/run.ts:83`, `evals/director/judge/render.ts:82`, `evals/director/judge/render.ts:98-99`, `evals/director/judge/review.ts:93`, `evals/director/judge/review.ts:12-31`, `evals/director/judge/review.ts:127-162`, `evals/director/judge/review.ts:184`, `evals/director/judge/review.ts:208-211`, `evals/director/judge/report.ts:48`, `evals/director/judge/report.ts:65-165`.

## Self-Improving Loop (`poseLane` / `poseLoop`)

The "Self-Correcting Pose Loop" is a specialized harness for the 3D Director's Workbench. It uses a "Diagnose ≠ Fix" architecture to prevent self-bias [docs/plan/2026-10-03-director-3dbox-eval.md:5]().

### Staging Verification Hierarchy
The loop uses a tiered verification strategy to minimize costs:
1.  **Tier 1 (Deterministic):** Checks if the mannequin is "grounded" (lowest vertex Y ≈ 0) and structural pixels (ground/grid/shadow) are present [tests/ux/camera-move-render-e2e.mjs:28-37]().
2.  **Tier 2 (VLM):** If Tier 1 passes, a VLM judges if the pose matches the intent (e.g., "is this a kneeling pose?") [evals/director/judge/run.ts:103-106]().

**Pose Self-Correction Loop**
```mermaid
graph TD
    subgraph "Code Space (Staging)"
        SB["stagingBuilder.ts"]
        SM["scene3dMath.ts"]
        WALK["tests/ux/camera-move-render-e2e.mjs"]
    end

    subgraph "Loop Logic (evals/director/judge/run.ts)"
        CUR["Current Pose Preset"]
        DIAG["diagnose.ts (Agent)"]
        FIX["fix.ts (Agent)"]
        ROUND["round() function"]
    end

    CUR -->|1. Render| WALK
    WALK -->|2. Evidence| ROUND
    ROUND -->|3. Low Score| DIAG
    DIAG -->|4. Insight| FIX
    FIX -->|5. Patch| CUR
    ROUND -->|6. Score Improved| COMMIT["Commit to LearnedDefaults"]
    ROUND -->|6. Score Dropped| ROLLBACK["Rollback Patch"]
```
Sources: `evals/director/judge/run.ts:103-106`, `tests/ux/camera-move-render-e2e.mjs:28-37`, `docs/plan/2026-10-03-director-3dbox-eval.md:5`.

## Journey Evals (Lane C)

Journey evals test long-running UX flows. They are registered in `evals/journeys/index.mjs` [evals/journeys/index.mjs:1-12]().

*   **J1 (Promo):** Tests the creation of a promotional video from scratch [evals/journeys/index.mjs:8]().
*   **J5 (Edit & Export):** Tests editing an existing project and exporting it [evals/journeys/j5-edit-export.mjs:1-12](). This journey seeds an existing project with a node and then verifies editing and export functionality.
*   **J6 (Camera Move):** Tests the AI's ability to interpret camera trajectories in the 3D workbench [evals/journeys/index.mjs:9]().

CI runs are filtered to only include "zero-credit" journeys (those not requiring a real agent model) via `getJourneys({ ci: true })` [evals/journeys/index.mjs:14-20]().

Sources: `evals/journeys/index.mjs:1-21`, `evals/lib/journeyRunner.mjs`, `evals/journeys/j5-edit-export.mjs:1-12`.

---

# Page: Engineering Rules & CI Gates

# Engineering Rules & CI Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/root-cause-remediation/SKILL.md
- .agents/skills/root-cause-remediation/references/contract-v3.template.json
- .github/pull_request_template.md
- .github/workflows/full-experience-run.yml
- .github/workflows/nightly-walkthroughs.yml
- .github/workflows/quality-gate.yml
- AGENTS.md
- CLAUDE.md
- docs/README.md
- docs/audit/2026-09-18-delivery-pipeline-structure.md
- docs/audit/2026-10-01-gate-ledger.md
- docs/design/mockups/2026-06-06-wire-protocol-selector.html
- docs/design/nomi-design-flow-howto.md
- docs/design/nomi-design-flow-image2-gate.md
- docs/engineering-rules.md
- docs/engineering/2026-10-07-walkcoverage4-direction-check.md
- docs/engineering/acceptance-walkthrough-doctrine.md
- docs/engineering/agent-orchestration-playbook.md
- docs/engineering/codex/defect-categories.json
- docs/engineering/codex/delivery-ledger.jsonl
- docs/engineering/codex/quality-profile.md
- docs/engineering/codex/rules.md
- docs/engineering/codex/templates/adversarial-review.md
- docs/engineering/codex/templates/fact-finding.md
- docs/engineering/codex/templates/implementation-contract-first.md
- docs/engineering/codex/templates/independent-acceptance.md
- docs/engineering/codex/templates/ui-mockup.md
- docs/engineering/commands.md
- docs/engineering/concept-owners/delivery.perf-scenarios.json
- docs/engineering/delivery-and-review.md
- docs/engineering/design-card.md
- docs/engineering/direction-check-2026-10-08-test-temp-gate.md
- docs/engineering/direction-check-2026-10-09-prepush-selection-drift.md
- docs/engineering/direction-check-template.md
- docs/engineering/execution-modes.md
- docs/engineering/experience-system.md
- docs/engineering/framework-boundaries.json
- docs/engineering/perf-scenarios.md
- docs/engineering/principles-detail.md
- docs/engineering/rules.json
- docs/engineering/rules.md
- docs/engineering/self-written.json
- docs/engineering/test-routing.json
- docs/evidence/2026-09-17-higgsfield-contract/live/dop-turbo-terminal.json
- docs/fixes/2026-08-30-risk-scoped-validation-evidence.root-cause.json
- docs/fixes/2026-09-02-source-nul-bytes-tooling-blindness.root-cause.json
- docs/fixes/2026-09-03-rootcause-structural-kind.root-cause.json
- docs/fixes/2026-09-05-vendor-validation-error-persists.root-cause.json
- docs/fixes/2026-09-07-framework-boundary-not-enforced.root-cause.json
- docs/fixes/2026-09-17-presigned-put-drops-signed-headers.root-cause.json
- docs/fixes/2026-09-18-ci-e2e-chain-not-runnable-locally.root-cause.json
- docs/fixes/2026-09-18-door-map-pinned-to-line-numbers.root-cause.json
- docs/fixes/2026-09-18-e2e-job-fail-fast-serializes-findings.root-cause.json
- docs/fixes/2026-09-18-generated-data-exemption-cannot-read-its-own-files.root-cause.json
- docs/fixes/2026-09-18-pr-body-gate-reads-a-stale-payload.root-cause.json
- docs/fixes/2026-10-01-gate-slimming.root-cause.json
- docs/fixes/2026-10-04-director-bootstrap-ipc-startup.root-cause.json
- docs/fixes/2026-10-04-mockup-contract-real-lab.root-cause.json
- docs/fixes/2026-10-07-nightly-walk-report-checkout.root-cause.json
- docs/fixes/2026-10-07-walkcoverage-routing.root-cause.json
- docs/fixes/2026-10-09-git-hook-pins-script-names.root-cause.json
- docs/lessons/INDEX.md
- docs/lessons/agent-tests-must-be-prompt-driven-and-human-path.md
- docs/lessons/doc-level-conformance-misses-field-level-hardcoding.md
- docs/lessons/memory-only-rules-are-invisible-to-other-agents.md
- docs/lessons/parallel-lanes-split-concepts-before-merge.md
- docs/plan/2026-06-06-wire-protocol-onboarding-fix.md
- docs/plan/2026-08-18-walkthrough-harness-hardening.md
- docs/plan/2026-08-30-risk-scoped-validation-evidence.md
- docs/plan/2026-09-04-nomi-convergence-execution-plan.md
- docs/plan/2026-10-05-comprehensive-experience-acceptance.md
- docs/plan/2026-10-06-escape-structural-closure.md
- docs/plan/2026-10-06-test-routing.md
- docs/plan/2026-10-09-prepush-hardening.md
- docs/plan/INDEX.md
- docs/plan/onboarding-form-design-polish.md
- docs/plan/onboarding-form-simplify.md
- docs/research/2026-10-05-storyboard-plan-user-audit.md
- docs/research/2026-10-08-nightly-walk-triage.md
- docs/research/2026-10-08-walk-inventory.md
- docs/security/feedback-data-safety.md
- docs/superpowers/plans/2026-08-27-quality-gate-single-run.md
- docs/superpowers/specs/2026-08-27-quality-gate-single-run-design.md
- electron/assets/assetFolders.test.ts
- electron/assets/assetFolders.ts
- electron/audioTaskRunner.test.ts
- electron/audioTaskRunner.ts
- electron/catalog/fixtures/higgsfield/README.md
- electron/catalog/fixtures/higgsfield/dop-terminal.json
- electron/catalog/fixtures/higgsfield/in-progress.json
- electron/catalog/fixtures/higgsfield/soul2-create.json
- electron/catalog/fixtures/higgsfield/soul2-terminal.json
- electron/catalog/fixtures/higgsfield/upload-init-shape.json
- electron/catalog/higgsfieldContract.test.ts
- electron/catalog/relayNativeWireUpgrade.ts
- electron/catalog/selectTaskMapping.test.ts
- electron/catalog/vendorValidationInvalidation.ts
- electron/catalog/vendorValidationPersistence.test.ts
- electron/ipcSenderGuard.ts
- electron/vendor/fingerprintCache.test.ts
- electron/vendor/fingerprintCache.ts
- infra/feedback-worker/.dev.vars.example
- infra/feedback-worker/.gitignore
- infra/feedback-worker/README.md
- infra/feedback-worker/src/worker.mjs
- infra/feedback-worker/test/worker.node-test.mjs
- infra/feedback-worker/wrangler.jsonc
- scripts/boundary-owners-ledger.json
- scripts/canvas-image-sharpness-measure.mjs
- scripts/check-file-sizes.test.mjs
- scripts/check-framework-boundary.mjs
- scripts/check-framework-boundary.node-test.mjs
- scripts/check-framework-surface.mjs
- scripts/check-framework-surface.node-test.mjs
- scripts/check-fresh-base.mjs
- scripts/check-icon-semantics.mjs
- scripts/check-icon-semantics.node-test.mjs
- scripts/check-ipc-sender-binding.mjs
- scripts/check-ipc-sender-binding.test.mjs
- scripts/check-no-secrets.mjs
- scripts/check-no-secrets.test.mjs
- scripts/check-perf-scenarios.mjs
- scripts/check-perf-scenarios.node-test.mjs
- scripts/check-pr-judgement.mjs
- scripts/check-quality-gate-workflow.node-test.mjs
- scripts/check-root-cause-contracts.mjs
- scripts/check-root-cause-contracts.node-test.mjs
- scripts/check-self-written.mjs
- scripts/check-self-written.node-test.mjs
- scripts/check-source-nul-bytes.mjs
- scripts/check-source-nul-bytes.test.ts
- scripts/check-test-temp-static.node-test.mjs
- scripts/check-test-types.mjs
- scripts/check-walkthroughs.mjs
- scripts/check-walkthroughs.node-test.mjs
- scripts/ci-annotation-hygiene.mjs
- scripts/ci-annotation-hygiene.node-test.mjs
- scripts/ci-install-chromium.node-test.mjs
- scripts/ci-install-chromium.sh
- scripts/claude-hooks/edit-time-reminder.sh
- scripts/claude-hooks/self-check.sh
- scripts/claude-hooks/stack-currency-check.sh
- scripts/codex-ledger-stats.mjs
- scripts/codex-ledger-stats.node-test.mjs
- scripts/edit-time-reminder.mjs
- scripts/edit-time-reminder.node-test.mjs
- scripts/experience-full-run.mjs
- scripts/framework-boundary-lib.mjs
- scripts/framework-registry-scopes.mjs
- scripts/framework-registry-scopes.node-test.mjs
- scripts/framework-surface-extract.mjs
- scripts/framework-surface-lib.mjs
- scripts/git-hook.mjs
- scripts/git-hook.node-test.mjs
- scripts/git-hooks.json
- scripts/icon-semantics-baseline.json
- scripts/install-git-hooks.cjs
- scripts/lib/deadDataAttributes.mjs
- scripts/lib/prBody.mjs
- scripts/lib/rawShellAnchors.mjs
- scripts/lib/repoWriteScan.mjs
- scripts/lib/scanGuardDetect.mjs
- scripts/lib/typecheckCoverage.mjs
- scripts/lib/walkthroughBaselineGuard.mjs
- scripts/lint-changed.mjs
- scripts/merge-preflight.mjs
- scripts/merge-preflight.node-test.mjs
- scripts/new-root-cause-contract.mjs
- scripts/new-root-cause-contract.node-test.mjs
- scripts/nightly-walk-selection.mjs
- scripts/nightly-walk-selection.node-test.mjs
- scripts/outbound-policy-baseline.json
- scripts/perf-scenarios-lib.mjs
- scripts/perf-scenarios.mjs
- scripts/pr-body-criteria.mjs
- scripts/pr-body-criteria.node-test.mjs
- scripts/pr-body-gates.node-test.mjs
- scripts/pr-judgement-lib.mjs
- scripts/pr-judgement-lib.node-test.mjs
- scripts/pre-push-contracts.mjs
- scripts/pre-push-contracts.node-test.mjs
- scripts/pre-push-gate-inputs.mjs
- scripts/pre-push-gate-table.mjs
- scripts/pre-push-related-tests.mjs
- scripts/pre-push-structure.node-test.mjs
- scripts/root-cause-contracts.mjs
- scripts/self-check-hook.node-test.mjs
- scripts/self-written-lib.mjs
- scripts/test-types-baseline.json
- scripts/typecheck.mjs
- scripts/validation-policy.mjs
- scripts/validation-policy.node-test.mjs
- scripts/vitest-flaky-reporter.mjs
- scripts/vitest-flaky-reporter.test.mjs
- scripts/walkthrough-baseline.json
- src/ui/onboarding/ModelChipGroups.tsx
- src/ui/onboarding/ModelEnableEditor.tsx
- src/ui/onboarding/modelChipGrouping.test.ts
- src/ui/onboarding/modelChipGrouping.ts
- src/ui/onboarding/modelEnableEditing.test.ts
- src/ui/onboarding/modelEnableEditing.ts
- src/ui/onboarding/providerPresets.ts
- src/workbench/assets/assetSurfaceMigration.test.ts
- src/workbench/assets/assetSurfaceMigration.ts
- src/workbench/generationCanvas/components/canvasChromeOcclusion.test.ts
- src/workbench/generationCanvas/components/useCanvasChromeOcclusion.ts
- src/workbench/generationCanvas/nodes/TextNodeComposer.tsx
- tests/ux/_assert.mjs
- tests/ux/asset-tab-overlap-and-nomi-entry.walk.mjs
- tests/ux/audit-storyboard.walk.mjs
- tests/ux/dark-journey.walk.mjs
- tests/ux/dark-mode.walk.mjs
- tests/ux/fixtures/hires-detail-1024x1792.png
- tests/ux/fixtures/journey-project-fixture.mjs
- tests/ux/media-import-matrix.walk.mjs
- tests/ux/onboarding-checkmark-honesty.walk.mjs
- tests/ux/vendor-validation-error-persistence.walk.mjs
- tests/ux/wire-protocol-walkthrough.mjs
- tsconfig.test.json

</details>



Nomi maintains a high-quality codebase through a multi-layered governance system. This system consists of natural language principles (L0–L2), quantitative code gates (CI), and a "ratchet" mechanism that ensures the codebase only improves over time.

## 1. Governance Hierarchy (L0–L2)

Nomi's engineering discipline is divided into three layers to balance attention and detail.

| Layer | Name | File | Purpose |
| :--- | :--- | :--- | :--- |
| **L0** | **Salience** | `.claude/hooks/self-check.sh` | Automatically injected into every AI session; covers "Triple Gates" and recent pitfalls. |
| **L1** | **Always Loaded** | `CLAUDE.md` | Core project facts, commands, and P1–P5 principles. Read at the start of every session. |
| **L2** | **Triggered** | `docs/engineering-rules.md` | Detailed R1–R14 rules, workflow frameworks, and solidified disciplines. |

**Sources:** `CLAUDE.md:3-9`(), `docs/engineering-rules.md:1-4`()

---

## 2. Core Principles (P0–P5)

These principles form the philosophical foundation of Nomi's development.

*   **P0: Write Only What's Unique** — Self-written code is reserved for Nomi's unique domain (storyboards, production workflows, canvas, assets, per-shot spending semantics). Generic capabilities should leverage existing frameworks/libraries. [CLAUDE.md:15-16]()
*   **P1: Delete Old When Adding New** — No parallel versions, fallbacks, or escape hatches. Replacing a component requires deleting the old one in the same commit. [CLAUDE.md:17-19](), [docs/engineering-rules.md:10-22]()
*   **P2: Fix Root Causes, Not Symptoms** — Bug fixes must target the root layer to prevent recurrence across all entry points. [CLAUDE.md:20-21]()
*   **P3: Green CI ≠ Done** — Verification requires passing CI *plus* side-by-side visual accounting against mockups and manual UX walkthroughs. [CLAUDE.md:22-23]()
*   **P5: Think Before Acting** — Mandatory reading of `docs/engineering/design-card.md` before UI changes and creating a `docs/plan/` for multi-file edits. [CLAUDE.md:24-25]()

**Sources:** `CLAUDE.md:15-25`()

---

## 3. The Quality Gate Workflow & CI Gates

Nomi employs a multi-layered quality gate workflow, orchestrated via GitHub Actions, to ensure code quality and adherence to engineering rules. This workflow includes pre-push contracts, merge preflight checks, and various CI gates.

### Quality Gate Workflow Overview

The `quality-gate.yml` workflow defines the CI process, which runs on `push` to `main`, `pull_request` events, `merge_group` events, and `workflow_dispatch` for manual runs. It uses a concurrency group to manage parallel runs, ensuring that only one workflow runs per PR number or commit SHA. [`.github/workflows/quality-gate.yml:1-40`]()

#### Diagram: Quality Gate Workflow
```mermaid
graph TD
    A[Code Change] --> B{Git Push / Pull Request / Merge Group};
    B --> C{scripts/select-quality-gate-profile.mjs};
    C -- Determines Scope --> D[Validation Scope Job];
    D -- Outputs Profile --> E[Contracts Job];
    D -- Outputs Profile --> F[Unit Tests Job];
    D -- Outputs Profile --> G[Desktop E2E Job];
    D -- Outputs Profile --> H[Journeys Job];
    D -- Outputs Profile --> I[Spend Walks Job];
    D -- Outputs Profile --> J[Canvas E2E Job];
    D -- Outputs Profile --> K[Performance Job];
    D -- Outputs Profile --> L[Package Job];
    D -- Outputs Profile --> M[Release Job];

    E -- Static Contracts, Lint, Types --> E1[check:filesize];
    E -- Static Contracts, Lint, Types --> E2[check:tokens];
    E -- Static Contracts, Lint, Types --> E3[check:self-written];
    E -- Static Contracts, Lint, Types --> E4[check:boundary-owners];
    E -- Static Contracts, Lint, Types --> E5[check:ipc-sender-binding];
    E -- Static Contracts, Lint, Types --> E6[check:pr-judgement];
    E -- Static Contracts, Lint, Types --> E7[check:prior-art];
    E -- Static Contracts, Lint, Types --> E8[check:root-cause-contracts];
    E -- Static Contracts, Lint, Types --> E9[check:escape-ledger];

    subgraph "Quality Gate Workflow (.github/workflows/quality-gate.yml)"
        D; E; F; G; H; I; J; K; L; M;
    end
```
**Sources:** `.github/workflows/quality-gate.yml:1-148`(), `scripts/pre-push-contracts.mjs:50-113`()

### 3.1 Pre-Push Contracts

The `pre-push-contracts.mjs` script acts as the primary pre-push hook, running a subset of critical `contracts` gates locally before code is pushed. This prevents common failures from reaching CI, saving time and resources. [scripts/pre-push-contracts.mjs:1-16]()

#### Diagram: Pre-Push Contract Execution
```mermaid
graph TD
    A[Developer Commits Code] --> B{Git pre-push Hook};
    B --> C[scripts/pre-push-contracts.mjs];
    C -- Determines Changed Files --> D{Filter PRE_PUSH_GATES};
    D -- Executes Selected Gates --> E[check:filesize];
    D -- Executes Selected Gates --> F[check:ipc-sender-binding];
    D -- Executes Selected Gates --> G[check:pr-judgement];
    D -- Executes Selected Gates --> H[check:self-written];
    D -- Executes Selected Gates --> I[check:boundary-owners];
    D -- Executes Selected Gates --> J[check:tokens];
    D -- Executes Selected Gates --> K[check:vocabularies];
    D -- Executes Selected Gates --> L[check:escape-ledger];
    E -- Pass/Fail --> M{Pre-Push Result};
    F -- Pass/Fail --> M;
    G -- Pass/Fail --> M;
    H -- Pass/Fail --> M;
    I -- Pass/Fail --> M;
    J -- Pass/Fail --> M;
    K -- Pass/Fail --> M;
    L -- Pass/Fail --> M;
    M -- All Pass --> N[Allow Push];
    M -- Any Fail --> O[Block Push];
```
**Sources:** `scripts/pre-push-contracts.mjs:1-113`(), `scripts/pre-push-contracts.node-test.mjs:84-125`()

Key pre-push gates include:

*   **`check:filesize`**: Prevents files from exceeding line limits. [scripts/pre-push-contracts.mjs:51]()
*   **`check:ipc-sender-binding`**: Ensures `ipcMain.on` calls are properly secured. [scripts/pre-push-contracts.mjs:57]()
*   **`check:pr-judgement`**: Validates the presence and format of the "设计卡" (Design Card) section in PR bodies, including mandatory fields. [scripts/pre-push-contracts.node-test.mjs:110-125]()
*   **`check:self-written`**: Verifies that new code outside of defined domain roots is explicitly justified. [scripts/pre-push-contracts.mjs:52]()
*   **`check:boundary-owners`**: Ensures adherence to ownership contracts for shared boundaries. [scripts/pre-push-contracts.mjs:53]()
*   **`check:tokens` / `check:vocabularies`**: Enforces the use of design tokens and controlled vocabularies. [scripts/pre-push-contracts.mjs:59-60]()
*   **`check:escape-ledger`**: Validates entries in the escape ledger. [scripts/pre-push-contracts.mjs:93]()

The `pre-push-contracts.mjs` script is designed to be fast, with most checks completing within seconds. Gates that take longer than 60 seconds are excluded from the pre-push hook and run only in CI. [scripts/pre-push-contracts.mjs:15-16]()

### 3.2 Merge Preflight

The `scripts/merge-preflight.mjs` script performs final checks before a PR is merged. This includes ensuring all CI checks are green and that no new issues have been introduced since the last CI run. [CLAUDE.md:35]()

### 3.3 Validation Policy

The `scripts/validation-policy.mjs` script determines which validation profiles (e.g., `full`, `focused`, `core_smoke`) should run based on the changes in a PR. This allows for efficient CI execution by only running necessary tests. [scripts/validation-policy.mjs:1-10]()

#### Diagram: Validation Policy Selection
```mermaid
graph TD
    A[Code Changes] --> B{scripts/validation-policy.mjs};
    B -- Analyzes Changes --> C{Changed Files};
    C --> D{Validation Profile Classifier};
    D -- Outputs Profile --> E[core_smoke];
    D -- Outputs Profile --> F[unit];
    D -- Outputs Profile --> G[desktop];
    D -- Outputs Profile --> H[journeys];
    D -- Outputs Profile --> I[spend_walks];
    D -- Outputs Profile --> J[canvas];
    D -- Outputs Profile --> K[performance];
    D -- Outputs Profile --> L[package];
    D -- Outputs Profile --> M[release];
    D -- Outputs Profile --> N[fail_closed];
    D -- Outputs Profile --> O[reason];
    D -- Outputs Profile --> P[changed_count];

    subgraph "scripts/select-quality-gate-profile.mjs"
        B; C; D;
    end
```
**Sources:** `scripts/validation-policy.mjs:1-10`(), `.github/workflows/quality-gate.yml:50-66`()

### 3.4 Root-Cause Contracts and Escape Ledger

Nomi emphasizes fixing root causes (P2). The `docs/fixes/` directory contains root-cause contracts, which are JSON files detailing the symptoms, direct causes, and systemic improvements made to prevent recurrence. [CLAUDE.md:20-21]()

The `scripts/check-root-cause-contracts.node-test.mjs` ensures that these contracts are properly maintained and that the identified owners for shared boundaries are still valid.

The `scripts/boundary-owners-ledger.json` file acts as an escape ledger, documenting cases where ownership of a symbol or path has been re-anchored due to refactoring or architectural changes. This ledger is manually maintained and checked by `scripts/check-boundary-owners.mjs`. [scripts/boundary-owners-ledger.json:1-12]()

#### Diagram: Root Cause Remediation Flow
```mermaid
graph TD
    A[Bug / Regression / CI Failure] --> B{Identify Symptoms};
    B --> C{Identify Direct Cause};
    C --> D{Identify Root Cause};
    D --> E[docs/fixes/*.root-cause.json];
    E -- Details Remediation --> F[Code Fix];
    F --> G{System Improvement};
    G -- Adds/Updates --> H[Engineering Rules / CI Gates];
    H --> I[scripts/check-root-cause-contracts.node-test.mjs];
    H --> J[scripts/boundary-owners-ledger.json];
    I -- Validates --> K[Pass/Fail];
    J -- Validates --> K;
    K -- Pass --> L[Prevent Recurrence];
```
**Sources:** `CLAUDE.md:20-21`(), `scripts/check-root-cause-contracts.node-test.mjs`(), `scripts/boundary-owners-ledger.json:1-12`()

### 3.5 File-Size, Boundary, and Self-Written Gates

*   **File Size Ratchet (`check:filesize`)**: Implemented in `scripts/check-file-sizes.mjs`, this gate prevents the creation of "Giant Shells" (files > 800 lines). [scripts/pre-push-contracts.mjs:51]()
    *   **Hard Limit**: 800 lines for all new `.ts`/`.tsx` files.
    *   **Ratchet Mechanism**: Existing oversized files are listed in an `ALLOWLIST`. If a file grows beyond its baseline, it's an error. If it shrinks, the baseline is lowered to "lock in" the progress.
*   **Boundary Owners (`check:boundary-owners`)**: Ensures that code changes respect defined ownership boundaries, preventing unintended modifications to critical modules. [scripts/pre-push-contracts.mjs:53]()
*   **Self-Written (`check:self-written`)**: Enforces the P0 principle ("Write Only What's Unique"). New code files outside of explicitly defined "domain roots" (e.g., `electron/productionRun/`, `electron/capabilityCore/canvas*`) must be justified and registered in `docs/engineering/self-written.json`. This prevents re-implementing generic capabilities that could be sourced from existing libraries. [CLAUDE.md:15-16](), `docs/engineering/self-written.json:1-10`(), `scripts/pre-push-contracts.mjs:52`()

#### Diagram: Self-Written Code Enforcement
```mermaid
graph TD
    A[New Code File] --> B{Is file path within a defined "domainRoot"?};
    B -- Yes --> C[Allowed];
    B -- No --> D{Is file registered in docs/engineering/self-written.json?};
    D -- Yes (with justification) --> C;
    D -- No --> E[check:self-written Fails];
    E --> F[Block Push];
```
**Sources:** `docs/engineering/self-written.json:1-10`(), `scripts/pre-push-contracts.mjs:52`()

---

## 4. Concept Owners

The `docs/plan/INDEX.md` serves as a central lookup table for architectural plans and execution documents, grouped by theme. It tracks the status of various initiatives (e.g., `✅ Delivered`, `🚧 In Progress`, `📋 Plan Pending Approval`). This index helps identify the "owner" of a concept or architectural decision. [docs/plan/INDEX.md:1-17]()

For example, the "Agent Architecture Master Plan" (`2026-09-06-agent-architecture-master-plan.md`) was superseded by the "Agent Runtime Rebuild Plan" (`2026-09-07-agent-runtime-rebuild.md`), indicating a shift in ownership or approach for the agent system. [docs/plan/INDEX.md:28,48]()

---

## 5. Engineering Rules & CI Gates Details

### 5.1 Rule 1: Delete Old When Adding New (P1)

This rule mandates that when a new component or process replaces an old one, the old code must be deleted in the same commit. There are no "escape hatches" or parallel versions. This applies to CSS (using Tailwind utilities only), and core components like the `GenerationCanvas`, which must use a single kernel (`@xyflow/react`). [docs/engineering-rules.md:8-15]()

### 5.2 Rule 5: Check Others First (P0 Execution)

Before writing new code, engineers must investigate existing solutions. This rule, a direct implementation of P0, requires documenting research into existing frameworks/libraries and justifying why a custom solution is necessary. It applies to:

*   **Third-party libraries/APIs**: Consult official documentation. [docs/engineering-rules.md:26-27]()
*   **General capabilities**: Research existing open-source implementations. [docs/engineering-rules.md:28-29]()
*   **Framework/SDK integration**: Detailed four-column tables and reference implementation conformance checks are required. [docs/engineering-rules.md:30-31]()

The `docs/engineering/self-written.json` file explicitly lists Nomi's unique domain roots, where self-written code is justified. Any new module outside these roots must be registered and justified. [docs/engineering/self-written.json:1-10]()

### 5.3 Rule 9: Modularity + Anti-Giant Shell (File Size)

This rule sets a hard limit of 800 lines for single non-test `.ts`/`.tsx` files. Existing "Giant Shells" are whitelisted, but their line counts are ratcheted down, meaning they can only shrink, not grow. This is enforced by the `pnpm run check:filesize` gate. [docs/engineering-rules.md:66-69]()

### 5.4 Rule 11: Delivery and Status

This rule defines the four official states of a code change:

1.  **Implemented, Not Pushed**: Local only.
2.  **Pushed, Pending Merge**: Remote side branch.
3.  **Merged, Pending Verification**: Target branch, but not yet validated by gates or user tasks.
4.  **Resolved**: Fix is in the target branch, and all required gates and user tasks have passed. [docs/engineering-rules.md:71-82]()

Mechanical evidence, such as the merge commit SHA and `pnpm run delivery:verify-merged`, is required to claim a "Resolved" status. [docs/engineering-rules.md:83-86]()

### 5.5 Rule 13: Completion Standard (P3)

This rule quantifies P3 ("Green CI ≠ Done") by defining mandatory steps for different types of deliveries:

*   **User-visible changes**: Requires side-by-side comparison with approved mockups, screenshots in both English and Chinese, and manual input testing. [docs/engineering-rules.md:89-90]()
*   **Feature delivery**: Requires completing 2-3 real user tasks from the design card. [docs/engineering-rules.md:91-92]()
*   **Agent/Tool/Model changes**: Requires reporting tool success rates and conversation success rates. [docs/engineering-rules.md:93-94]()

It also emphasizes "Four Realities" for testing: real application, real page input, real tool trajectory, and real resources, to prevent false positives from synthetic fixtures. [docs/engineering-rules.md:95-99]()

---

## 6. Decision Autonomy

Engineers are expected to operate with high autonomy using the "Decision Logic" outlined in `CLAUDE.md`.

1.  **Outside-In**: Start from user friction, not implementation. [CLAUDE.md:39]()
2.  **Strategy Before Features**: Prioritize structural advantages over feature lists. [CLAUDE.md:39]()
3.  **First Principles**: Always ask "Why?" and provide underlying logic + tradeoffs. [CLAUDE.md:39]()
4.  **Communication Discipline**: Every proposal must clearly state the **Logic** (friction solved) and the **Tradeoff** (what is sacrificed). [CLAUDE.md:39]()

**Sources:** `CLAUDE.md:37-41`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/full-experience-run.yml
- AGENTS.md
- CLAUDE.md
- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/README.md
- docs/design/2026-10-08-approved-designs.md
- docs/design/nomi-design-flow-howto.md
- docs/design/nomi-design-flow-image2-gate.md
- docs/engineering-rules.md
- docs/engineering/acceptance-walkthrough-doctrine.md
- docs/engineering/agent-orchestration-playbook.md
- docs/engineering/commands.md
- docs/engineering/design-card.md
- docs/engineering/direction-check-template.md
- docs/engineering/experience-system.md
- docs/engineering/perf-scenarios.md
- docs/engineering/principles-detail.md
- docs/engineering/rules.json
- docs/engineering/rules.md
- docs/evidence/2026-10-10-empty-node-ratios/en-dark.png
- docs/evidence/2026-10-10-empty-node-ratios/zh-light.png
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-10-04-mockup-contract-real-lab.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/fixes/2026-10-10-empty-node-ratios.root-cause.json
- docs/lessons/INDEX.md
- docs/lessons/agent-tests-must-be-prompt-driven-and-human-path.md
- docs/lessons/parallel-lanes-split-concepts-before-merge.md
- docs/plan/2026-09-04-nomi-convergence-execution-plan.md
- docs/plan/2026-09-08-menu-primitive-inventory.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/plan/2026-10-05-comprehensive-experience-acceptance.md
- docs/plan/2026-10-06-escape-structural-closure.md
- docs/plan/2026-10-06-test-routing.md
- docs/plan/2026-10-10-empty-node-ratios.md
- docs/plan/INDEX.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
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
- scripts/check-vocabularies-baseline.node-test.mjs
- scripts/claude-hooks/edit-time-reminder.sh
- scripts/claude-hooks/self-check.sh
- scripts/claude-hooks/stack-currency-check.sh
- scripts/edit-time-reminder.mjs
- scripts/edit-time-reminder.node-test.mjs
- scripts/experience-full-run.mjs
- scripts/self-check-hook.node-test.mjs
- scripts/vocabularies-baseline.json
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosLabKit.tsx
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosStates.tsx
- src/devlab/designLab/emptyNodeRatios/labRatios.test.ts
- src/devlab/designLab/emptyNodeRatios/labRatios.ts
- src/devlab/designLab/emptyNodeRatios/states/01-overview.tsx
- src/devlab/designLab/primitivesMenu/primitivesMenuStates.tsx
- src/devlab/designLab/primitivesMenu/states/01-menu.tsx
- src/i18n/locales/actionCopy.test.ts
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx
- src/workbench/generationCanvas/nodes/PanoramaUploadFallback.tsx
- src/workbench/generationCanvas/nodes/render/AudioStripNode.tsx
- src/workbench/generationCanvas/nodes/render/CardCommon.test.ts
- src/workbench/generationCanvas/nodes/render/CardCommon.tsx
- src/workbench/generationCanvas/nodes/render/CharacterCardNode.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.test.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx
- src/workbench/generationCanvas/nodes/render/PropCardNode.tsx
- src/workbench/generationCanvas/nodes/render/SceneCardNode.tsx
- src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.test.ts
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardCardBody.tsx
- src/workbench/preview/previewExportRequest.ts
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/full-walk/escapeLedger/USER-20261010-empty-node-ratio.json
- tests/ux/ui-rules-census.shots.mjs

</details>



This glossary defines the technical domain language, abbreviations, and codebase-specific terms used throughout the Nomi project.

## Core System Entities

### Project
The top-level container for all user work. A project can be "Native" (stored in Nomi's internal `userData` directory) or "Folder" (linked to an external directory) [src/desktop/bridge.ts:90-96](). Projects are managed by the `WorkspaceRepository` [electron/runtime.ts:25-34]().

### Node
The fundamental unit of the **Generation Canvas**. Each node represents a specific entity (e.g., an Image, Video, 3D Scene, or Audio) [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:28](). Nodes have different "kinds" which dictate their rendering and execution logic [src/workbench/generationCanvas/nodes/resolveRenderKind.ts:11]().

### Archetype
A vendor-agnostic definition of an AI model's capabilities and input requirements [src/config/modelArchetypes/types.ts](). It defines "Slots" (e.g., `first_frame`, `image_ref`) that the UI uses to project node relationships into API parameters [src/config/modelArchetypes/index.ts]().

### Vendor
An external AI service provider (e.g., Kie, Apimart, Dreamina) [electron/catalog/types.ts:48](). The system maps generic **Archetypes** to specific **Vendor** endpoints using **Mappings** [electron/runtime.ts:45-50]().

### Asset
Any binary file (MP4, PNG, JPG, MP3) managed by the project. Assets are addressed via the `nomi-local://` protocol for secure Electron rendering [electron/main.ts:104-115]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Implementation Reference |
|:---|:---|:---|
| **IPC Bridge** | The type-safe communication layer between Electron's Main and Renderer processes. | [src/desktop/bridge.ts:84]() |
| **Capability Core** | A headless RPC server that allows external tools (like Claude Code) to control Nomi. | [electron/capabilityCore/appIntegration.ts:57]() |
| **MCP** | Model Context Protocol. Used to expose Nomi as a tool for LLMs. | [electron/main.ts:82]() |
| **Spend Grant** | A human-in-the-loop permission token required before calling paid AI APIs. | [electron/spendGrant.ts:53]() |
| **Provenance** | Metadata attached to an asset describing the model, prompt, and seed used to create it. | [electron/runtime.ts:144-153]() |
| **TtlLruCache** | A Time-To-Live, Least Recently Used cache for tracking asynchronous AI task results. | [electron/runtime.ts:157]() |
| **棘轮 (Ratchet)** | A CI enforcement mechanism where metrics (like file size or lint warnings) can only decrease, never increase. | [scripts/check-file-sizes.mjs:4-9]() |
| **状态词 (Status Words)** | A set of predefined terms used to describe the state of various entities (e.g., tasks, UI elements). The system enforces a strict vocabulary to prevent ambiguity and ensure consistency. | [CLAUDE.md:30-31](), [scripts/vocabularies-baseline.json:1-2607]() |
| **门岗 (Gate)** | Automated checks or validations enforced at various stages of the development workflow, such as pre-commit, pre-push, or CI. They ensure adherence to engineering rules and quality standards. | [CLAUDE.md:11-12](), [docs/engineering-rules.md:4-5]() |
| **类根因 (Class Root Cause)** | A categorization of the underlying, systemic issues that lead to bugs or failures, rather than just addressing the symptoms. Fixing these often involves modifying the system to prevent recurrence. | [CLAUDE.md:20-21]() |
| **设计卡 (Design Card)** | A structured document used to plan and document significant changes, especially those involving cost, long-running processes, interruptible operations, or new UI. It includes sections for scope, budget, and acceptance criteria. | [CLAUDE.md:23-25](), [docs/engineering/design-card.md]() |
| **编排者 (Orchestrator)** | The human or AI entity responsible for coordinating multiple execution agents (e.g., Codex, Opus) to achieve a task. The orchestrator maintains control over decision-making and externalizes execution and state to Git/PRs/docs. | [docs/engineering/agent-orchestration-playbook.md:3-7]() |
| **哨兵文件 (Sentinel File)** | A file used as a signal or flag to indicate the status or completion of a background process. It's used for polling in long-running tasks instead of relying on "wait for wakeup" mechanisms. | [docs/engineering/agent-orchestration-playbook.md:75-79]() |

---

## Data Flow: Natural Language to Code Entities

The following diagrams illustrate how user intent in the UI maps to specific code structures and functions.

### Creation Intent Flow
This diagram shows how a user's text request in the **Creation Workspace** is routed to AI agents and eventually transformed into canvas nodes.

```mermaid
graph TD
    User["User Input (Text/Voice)"] --> UI["CreationAiPanel.tsx"]
    UI --> Router["routeCreationIntent()"]
    
    subgraph "Agent Logic"
        Router --> Planner["runStoryboardPlanner()"]
        Planner --> Skill["workbench-storyboard-planner skill"]
    end
    
    subgraph "Code Entities"
        Skill --> Doc["workbenchDocument (Zustand)"]
        Skill --> Plan["StoryboardPlanCard.tsx"]
        Plan --> Dispatch["sendStoryboardToTimeline()"]
    end
    
    Dispatch --> Canvas["GenerationCanvas.tsx"]
    Canvas --> Node["GenerationCanvasNode"]
```
**Sources:** [src/workbench/creation/CreationAiPanel.tsx:17-24](), [src/workbench/creation/creationIntentRouting.ts:17](), [src/workbench/generationCanvas/agent/runStoryboardPlanner.ts:24]()

### Generation Task Pipeline
This diagram tracks how a "Generate" button click on a **Node** traverses the system to reach a **Vendor API**.

```mermaid
graph TD
    NodeUI["BaseGenerationNode.tsx"] --> Controller["generationRunController.ts"]
    Controller --> Grant["mintSpendGrant()"]
    
    subgraph "Electron Main Process"
        Grant --> Bridge["DesktopBridge.tasks.run"]
        Bridge --> Runtime["runTask() in electron/runtime.ts"]
        Runtime --> Catalog["selectExecutableModel()"]
        Catalog --> Http["vendorHttp.ts / requestJson()"]
    end
    
    Http --> API["External Vendor API (e.g. Seedance)"]
    API --> Result["TaskResult"]
    Result --> Cache["taskCache (TtlLruCache)"]
    Cache --> UI_Update["GenerationNodeResult"]
```
**Sources:** [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:38](), [electron/runtime.ts:113-154](), [electron/main.ts:24](), [electron/spendGrant.ts:36]()

### Empty Node State Flow
This diagram illustrates the logic for displaying empty states and suggested actions for nodes on the canvas.

```mermaid
graph TD
    Node["GenerationCanvasNode"] --> IsVideo["node.kind === 'video'"]
    Node --> IsModel3d["node.kind === 'model3d'"]
    Node --> HasTryRecipes["nodeTryRecipes(node).length"]
    Node --> IsDerivedReady["derivedReady"]
    Node --> IsWaitingUpstream["waitingUpstream"]

    IsVideo -- Yes --> VideoIcon["IconPlayerStop"]
    IsModel3d -- Yes --> Model3dIcon["IconBox"]
    HasTryRecipes -- Yes & Not DerivedReady & Not WaitingUpstream --> NodeTryList["NodeTryList (action)"]
    
    NodeIcon["getGenerationNodeIcon(node.kind)"]
    NodeIcon --> EmptyState["NodeEmptyState"]
    
    subgraph "EmptyStateLauncher (CardCommon.tsx)"
        EmptyState -- No onActivate --> PureVisual["div (pure visual)"]
        EmptyState -- With onActivate --> ClickableButton["button (activates on click)"]
    end

    NodeTryList --> EmptyState
    VideoIcon --> EmptyState
    Model3dIcon --> EmptyState
    
    EmptyState --> TitleText["titleText (t('generationCommon.nodeEmpty.*'))"]
    EmptyState --> DescriptionText["description (t('generationCommon.nodeEmpty.*'))"]

    style Node fill:#fff,stroke:#333,stroke-width:2px
    style IsVideo fill:#fff,stroke:#333,stroke-width:2px
    style IsModel3d fill:#fff,stroke:#333,stroke-width:2px
    style HasTryRecipes fill:#fff,stroke:#333,stroke-width:2px
    style IsDerivedReady fill:#fff,stroke:#333,stroke-width:2px
    style IsWaitingUpstream fill:#fff,stroke:#333,stroke-width:2px
    style VideoIcon fill:#fff,stroke:#333,stroke-width:2px
    style Model3dIcon fill:#fff,stroke:#333,stroke-width:2px
    style NodeTryList fill:#fff,stroke:#333,stroke-width:2px
    style NodeIcon fill:#fff,stroke:#333,stroke-width:2px
    style EmptyState fill:#fff,stroke:#333,stroke-width:2px
    style PureVisual fill:#fff,stroke:#333,stroke-width:2px
    style ClickableButton fill:#fff,stroke:#333,stroke-width:2px
    style TitleText fill:#fff,stroke:#333,stroke-width:2px
    style DescriptionText fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [src/workbench/generationCanvas/nodes/render/CardCommon.tsx:149-192](), [src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx:16-23](), [src/workbench/generationCanvas/quickActions/nodeTryRecipes.ts:1-10]()

---

## Domain Concepts

### 3D Director's Workbench
A Three.js-based environment (`Scene3DFullscreen.tsx`) where users can stage mannequins and cameras. The resulting "Stage Point" coordinates are used as visual references for Image/Video models to maintain spatial consistency [src/workbench/generationCanvas/nodes/Scene3DEditor.tsx:73]().

### Timeline & Filtergraph
Nomi uses a "Local-First" export strategy. If assets are local, it builds an `ffmpegFiltergraph` to render the video directly from source files for maximum quality. If assets are remote/incompatible, it falls back to a `webm` canvas recording [src/desktop/bridge.ts:50-58]().

### Project Memory
A system for extracting and persisting "Facts" (character traits, style preferences) across conversation turns. These are stored in `projectMemoryClient` and visualized in the `MemoryFold` UI [src/workbench/generationCanvas/components/MemoryFold.tsx:22](), [electron/preload.ts:97-106]().

### Engineering Rules (L1/L2)
*   **L1 (Always Loaded):** Core principles like **P1 (Add New, Delete Old)** and **P2 (Fix Root Cause)** defined in `CLAUDE.md` [CLAUDE.md:36-39]().
*   **L2 (Triggered):** Detailed engineering rules (R1-R14) in `docs/engineering-rules.md` [CLAUDE.md:39]().

**Sources:**
- `package.json`
- `electron/runtime.ts`
- `electron/main.ts`
- `src/desktop/bridge.ts`
- `src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx`
- `CLAUDE.md`
- `scripts/check-file-sizes.mjs`
- `scripts/vocabularies-baseline.json`
- `docs/engineering-rules.md`
- `docs/engineering/agent-orchestration-playbook.md`
- `src/workbench/generationCanvas/nodes/render/CardCommon.tsx`
- `src/workbench/generationCanvas/quickActions/nodeTryRecipes.ts`
- `src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx`