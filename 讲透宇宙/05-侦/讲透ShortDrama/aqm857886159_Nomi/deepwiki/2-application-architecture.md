<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 2 Application Architecture · fetched 2026-11-12 -->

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

