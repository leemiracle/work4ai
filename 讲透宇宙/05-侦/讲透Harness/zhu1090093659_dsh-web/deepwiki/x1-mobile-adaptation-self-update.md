<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Mobile Adaptation & Self-Update · fetched 2026-11-13 -->

# Mobile Adaptation & Self-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.md](.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.md](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.md)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.zh.md](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.i18n.yaml](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.i18n.yaml)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.md](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.md)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.zh.md](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.zh.md)
- [packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx](packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx](packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/index.ts](packages/dsh-remote-web-ui/src/client/index.ts)
- [packages/dsh-remote-web-ui/src/client/mobile-adapt.ts](packages/dsh-remote-web-ui/src/client/mobile-adapt.ts)
- [packages/dsh-remote-web-ui/src/client/update-api.ts](packages/dsh-remote-web-ui/src/client/update-api.ts)
- [packages/dsh-remote-web-ui/src/update.ts](packages/dsh-remote-web-ui/src/update.ts)
- [packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts](packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts)
- [packages/dsh-remote-web-ui/tests/update-entry.spec.tsx](packages/dsh-remote-web-ui/tests/update-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/update.spec.ts](packages/dsh-remote-web-ui/tests/update.spec.ts)

</details>



This section details the implementation of mobile adaptation gestures and CSS for the dsh-web remote web UI, as well as the self-update mechanism leveraging npm and pnpm update flows. It covers the client-side entry, the injected mobile adaptation layer, the host-driven update logic in `update.ts`, and the React-based update panel components managing user interactions and update state presentation.

---

## 4.2.3.1 Mobile Adaptation

### Purpose & Scope

The dsh-web remote web UI adapts the official desktop Web GUI for portrait-oriented mobile touch devices by injecting a CSS and gesture infrastructure layer on top of the existing single-page app (SPA), without maintaining a separate mobile UI. This approach leverages the official layout's existing responsive behaviors (such as auto-collapsing the sidebar below 1024px width) and adds mobile-specific ergonomics:

- Increased touch target sizing for sidebar rail buttons and panel icons.
- Safe-area padding compatible with device notches.
- A floating "whale" button to trigger the collapsed sidebar.
- Swipe gestures (left/right) for toggling sidebar and session view.
- Long-press menus on session rows.
- A compact, bottom-sheet style composer picker for model/effort/permission menus.
- Suppression of desktop-only decoration layers (like the desktop pet).
- Compacted header and composer UI for smaller viewports.

The mobile adaptation layer activates only when the viewport signals mobile portrait orientation with a coarse pointer (i.e., touch), and is disabled by a manual sessionStorage opt-out (`dsh-remote-force-desktop=1`).

### Key Implementation Details

#### Entry and Lifecycle

The mobile adaptation is installed and managed by the remote web UI plugin client entry (`client/index.ts`):

- The exported `apply` function from `client/index.ts` calls `startMobileAdapt()` on plugin lifecycle activation.
- Disabling the plugin via Cordis patch disables the adaptation by calling `setEnabled(false)`.
- The adaptation saves global state and hooks onto official layout services for toggling the sidebar or closing details panels.

#### Window Global Interface

The `RemoteAdaptGlobal` interface on the window holds the adaptation's API:

```ts
interface RemoteAdaptGlobal {
  evaluate(): void;                      // Re-evaluate adaptation state on viewport or config changes
  toggleSidebar: (() => void) | null;   // Wired to official layout toggle sidebar function
  closeDetails: (() => void) | null;    // Wired to official layout close details panel function
  translate: ((key: RemoteKey) => string) | null; // Locale translation function for labels
  setEnabled(on: boolean): void;         // Master on/off switch
  flushCloseDetails(): void;             // Replay closeDetails when layout is wired late
}
```

#### Viewport Detection

The `isMobilePortrait()` function combines multiple conditions to detect mobile portrait mode:

- Window matchMedia supports orientation: portrait
- Pointer: coarse (touch input)
- Width under 1100px
- Session storage key `dsh-remote-force-desktop` unset or `0`

This ensures desktop or landscape devices remain unaffected.

#### Injected CSS

The adaptation injects a scoped stylesheet with mobile-specific rules, including but not limited to:

- Full viewport height for the main app frame.
- Larger touch targets on sidebar rail buttons and panel icons: minimum 44x44 px.
- Padding adjustments for message lists and composer inputs.
- Input font size size increased to 16px to disable iOS zoom on focus.
- Collapse and reposition sidebar columns for mobile layouts.
- Hide desktop pet plugin decorations.
- Compact header row actions positioning and clipping fixes.

The CSS module is referenced by the fixed injection id `dsh-remote-web-ui/mobile-adapt.css`.

#### Whale Floating Button

The "whale" button (`#dshRemoteWhale`) is a floating UI element displayed when the sidebar rail is collapsed. It:

- Presents a stable touch target to toggle the sidebar open.
- Supports drag positioning, persisted in local storage under key `dsh-remote-whale-pos`.
- When activated, toggles the sidebar and closes detail panels through wired official layout functions.
- Has a fallback toggle for cohorts where the layout face is not yet wired.
- The button label and accessibility are localized using the `translate` function on the window global.

#### Gesture Handling

Swipe gestures respond to pointer events with careful filtering:

- Only single-finger horizontal swipes are recognized.
- Left/right swipes trigger sidebar toggle and session activity changes.
- Gesture cancellation and pointer cancel events clear suppress flags.
- The whale button click is suppressed after swipe invoke to prevent double events.

#### Composer Picker & Header Actions

Two compact picker buttons drill into existing model and effort selection menus. They open the bottom sheet with structural fallback drills supporting multiple locales.

Header action buttons (for example, mode tabs and task badges) are visually repositioned with a transform applied but left in their original DOM location, preserving React reconciliation anchors and interactive behavior.

### Bug Fixes and Refinements

Several issues were addressed to harden the mobile adaptation layer, recorded in detail in agent notes:

- Interaction blocked by skin decoration on sidebar "New Session" button fixed by setting `pointer-events:none` on the skin's pseudo-elements.
- Color theme adaptation for pairing CTA button for universal visibility.
- Session row CSS selectors switched from suffix matching `[class$="_sessionRow"]` to substring matching `[class*="_sessionRow"]` to accommodate official UI state-modified classes.
- App frame selector refined to `[data-dsh-frame], [class*="_frame"]:has([class*="_centerCol")]` for semantic targeting.
- Composer input detection moved to rely on `data-composer-input` attribute and input elements inside the composer to fix enter key handling.
- Header action elements painting fixed to not relocate nodes, preventing clipping, and missing buttons.

---

### Mobile Adaptation Architecture Diagram

```mermaid
flowchart TB
  subgraph MobileAdaptLayer
    A[Mobile Portrait Check]
    B[Inject CSS styles]
    C[Whale Floating Button]
    D[Gesture Handlers]
    E[Compact Pickers & Header Adjustment]
  end

  subgraph OfficialLayoutServices
    L1(Toggle Sidebar)
    L2(Close Details Panel)
  end

  WGlobal["window.__dshRemoteAdapt : RemoteAdaptGlobal"]

  A -- "if true" --> B
  B --> C
  B --> D
  B --> E
  C -- "toggleSidebar action" --> L1
  C -- "closeDetails action" --> L2
  D -- "swipe left/right" --> L1 & L2
  WGlobal -- "API wiring" --> C & D & E

  classDef layer fill:#eee,stroke:#333,stroke-dasharray: 5 5
  class MobileAdaptLayer layer
```

---

## 4.2.3.2 Client Entry (`client/index.ts`)

The main entry point for the remote web UI plugin registers services and mounts UI seats including the mobile adaptation:

- Calls `startMobileAdapt()` inside the plugin lifecycle `apply()` so the adaptation is only active when the plugin is enabled.
- Integrates localization dictionaries under the `remote` namespace.
- Installs sidebar footer remote-control entries and pairing flow components.
- Reports anonymous daily heartbeat telemetry scoped to the package.
- Manages lifecycle dispose to disable adaptation on unload.

This ensures adapting the official UI for mobile is seamless and controllable within the Cordis plugin system.

Sources:  
- `packages/dsh-remote-web-ui/src/client/index.ts:1-154`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md`  
- `packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts:1-150`  

---

## 4.2.3.3 Self-Update Mechanism

### Overview

The dsh-web remote web UI supports autonomous updates via probing releases on the npm registry, detecting installed package versions in the user's dsh profile, and executing `pnpm update --latest` commands. The update system comprises:

- Host-side logic in `update.ts` that robustly resolves package version state, outwardly fetches npm versions and GitHub release notes, identifies the host-installed dsh profile, and performs update runs.
- A client-side React component hierarchy (`UpdateEntry.tsx` and `UpdatePanel.tsx`) implementing the update UI flows.
- An API surface at `/api/update` providing status and run endpoints secured by loopback-only controls.

### Host-Side Update Logic (`update.ts`)

The `update.ts` module contains pure update logic with injected seams to enable extensive unit testing without real IO or network calls. Key features:

#### Version Parsing & Comparison

- Semantic version parser `parseSemver()` parses release and prerelease versions strictly per Semver 2.0.
- `compareVersions()` compares versions with Semver precedence rules, including sorting prereleases below releases and numeric identifiers compared numerically.

#### Profile & Package Resolution

- Profiles detected by searching ancestors of an installed package's manifest file for package.json named with prefix `dsh-profile-`.
- `findProfile()` walks directory ancestors up to a max depth (12) to locate the owning profile directory and name.
- Differentiates between aggregate package `@linxin666/dsh-web-all` and direct installations of family packages for update anchor.
- Checks for linked local dependencies that override family children to handle local dev installs gracefully.

#### Update Status and Package State

- Constructs `UpdatePackageStatus` records comparing local installed versions and npm registry latest versions.
- Defines update modes: "npm", "link" (local package), "missing" (not found).
- Caches GitHub release notes with a TTL for display in the client.

#### Update Execution

- Runs `pnpm update --latest` on the detected profile directory using child process spawn.
- Streams output and returns structured results (success, exit code, output).
- Includes error detection and encoding guards for Windows and ENOSPC conditions.

### Client-Side Update UI

#### `UpdateEntry.tsx`

- Sidebar button presenting an update icon (`IconDownloadOutline16`) with conditional badge.
- Manages local React state for the update check view (`checking`, `result`, `updating`, `done`, `error`).
- Fetches update status on mount and on user panel open via `/api/update/status`.
- Only triggers actual `pnpm update` upon explicit user confirmation (#507).
- Uses tokens to avoid race conditions and stale state updates.
- Integrates localization (`remote` namespace).

#### `UpdatePanel.tsx`

- Presents the update check progress, results, and update run status within a modal dialog.
- Shows comparative versions and structured release notes if available.
- Displays restart hints on success or translated error messages on failure.
- Includes buttons for retrying checks and starting the update.
- Falls back display gracefully to package list when release notes are absent.

---

### Self-Update Data Flow Diagram

```mermaid
sequenceDiagram
  participant Client as Browser UI (UpdateEntry/Panel)
  participant API as /api/update (Host HTTP)
  participant Logic as update.ts (Host Update Logic)
  participant NPM as npm Registry
  participant FS as File System (Profile & Package Manifests)
  participant ChildProc as pnpm child process

  Client->>API: GET /api/update/status  // Fetch version and profile state
  API->>Logic: Retrieve installed package versions
  Logic->>FS: Read package.json manifest files
  Logic->>NPM: Query npm registry for latest versions
  Logic-->>API: Return UpdateStatus JSON
  API-->>Client: Respond with status

  Client->>API: POST /api/update/run   // User triggers update
  API->>Logic: Execute pnpm update in profile
  Logic->>ChildProc: Spawn pnpm update process
  ChildProc-->>Logic: Process exits with output
  Logic-->>API: Send back run result
  API-->>Client: Respond with result
```

---

### Code Entities & System Components Relationship

```mermaid
graph TB
  subgraph RemoteWebUI_Client
    UpdateEntry["UpdateEntry.tsx"] --> UpdatePanel["UpdatePanel.tsx"]
    UpdateEntry --> updateAPI["update-api.ts (fetchUpdateStatus, runUpdate)"]
    UpdatePanel --> updateAPI
    UpdateEntry & UpdatePanel --> locales["locales.ts (remote NS)"]
    MobileAdapt["mobile-adapt.ts"] --> ClientEntry["index.ts"]
  end

  subgraph UpdateLogic_Host
    update_ts["update.ts"]
    npmRegistry["npm Registry (network)"]
    fs["File System (profile manifests)"]
    childProc["child_process (pnpm run)"]
    update_ts --> npmRegistry
    update_ts --> fs
    update_ts --> childProc
  end

  ClientEntry --> MobileAdapt
  ClientEntry --> UpdateEntry
  ClientEntry --> updateAPI
  updateAPI --> update_ts

  MobileAdapt -.->|window.__dshRemoteAdapt| ClientEntry
```

---

## Summary

The mobile adaptation layer enhances the official dsh-web desktop UI with a robust touch-friendly overlay that activates only on qualifying portrait-mode devices. It provides important ergonomic improvements without creating a separate UI and includes extensive gestures and UI polish aligned with official layout behavior.

The self-update system integrates tightly with the npm ecosystem and the dsh profile package configuration, exposing an update panel in the sidebar that allows users to check for and apply updates safely. The update logic operates in the host process with injectable seams for full test coverage and coherent error handling.

This section ties the user-facing mobile experience and the robust self-update capability together to improve usability and maintenance for dsh-web remote users.

---

# Sources

- `packages/dsh-remote-web-ui/src/client/mobile-adapt.ts:1-154`  
- `packages/dsh-remote-web-ui/src/client/index.ts:1-154`  
- `packages/dsh-remote-web-ui/src/update.ts:1-177`  
- `packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx:1-144`  
- `packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx:1-173`  
- `packages/dsh-remote-web-ui/src/client/update-api.ts:1-50`  
- `packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts:1-150`  
- `packages/dsh-remote-web-ui/tests/update.spec.ts:1-183`  
- `packages/dsh-remote-web-ui/tests/update-entry.spec.tsx:1-161`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md`

---

