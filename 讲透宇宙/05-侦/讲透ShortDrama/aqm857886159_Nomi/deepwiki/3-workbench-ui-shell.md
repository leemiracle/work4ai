<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 3 Workbench UI Shell · fetched 2026-11-12 -->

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

