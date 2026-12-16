<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 8 Reasonix Studio Desktop Application · fetched 2026-11-13 -->

# Reasonix Studio Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/studio.yml](.github/workflows/studio.yml)
- [cmd/reasonix-studio-host/main.go](cmd/reasonix-studio-host/main.go)
- [cmd/reasonix-studio-host/main_test.go](cmd/reasonix-studio-host/main_test.go)
- [desktop/electron/assets/entitlements.plist](desktop/electron/assets/entitlements.plist)
- [desktop/electron/assets/installer.nsh](desktop/electron/assets/installer.nsh)
- [desktop/electron/electron-builder.yml](desktop/electron/electron-builder.yml)
- [desktop/electron/package.json](desktop/electron/package.json)
- [desktop/electron/packaging/build-host.js](desktop/electron/packaging/build-host.js)
- [desktop/electron/packaging/pe.js](desktop/electron/packaging/pe.js)
- [desktop/electron/packaging/record-artifact-arch.js](desktop/electron/packaging/record-artifact-arch.js)
- [desktop/electron/pnpm-lock.yaml](desktop/electron/pnpm-lock.yaml)
- [desktop/electron/src/badge.js](desktop/electron/src/badge.js)
- [desktop/electron/src/browserguard.js](desktop/electron/src/browserguard.js)
- [desktop/electron/src/browserviews.js](desktop/electron/src/browserviews.js)
- [desktop/electron/src/cua.js](desktop/electron/src/cua.js)
- [desktop/electron/src/editmenu.js](desktop/electron/src/editmenu.js)
- [desktop/electron/src/layout.js](desktop/electron/src/layout.js)
- [desktop/electron/src/main.js](desktop/electron/src/main.js)
- [desktop/electron/src/menu.js](desktop/electron/src/menu.js)
- [desktop/electron/src/preload.js](desktop/electron/src/preload.js)
- [desktop/electron/src/reveal.js](desktop/electron/src/reveal.js)
- [desktop/electron/src/textcontextmenu.js](desktop/electron/src/textcontextmenu.js)
- [desktop/electron/src/uilang.js](desktop/electron/src/uilang.js)
- [desktop/electron/test/browser_fit_live.js](desktop/electron/test/browser_fit_live.js)
- [desktop/electron/test/browser_fit_pages.js](desktop/electron/test/browser_fit_pages.js)
- [desktop/electron/test/browser_live.js](desktop/electron/test/browser_live.js)
- [desktop/electron/test/computer_live.js](desktop/electron/test/computer_live.js)
- [desktop/electron/test/cua-service-fixture.js](desktop/electron/test/cua-service-fixture.js)
- [desktop/electron/test/livekit.js](desktop/electron/test/livekit.js)
- [desktop/electron/test/smoke.js](desktop/electron/test/smoke.js)
- [desktop/electron/test/unit.mjs](desktop/electron/test/unit.mjs)
- [desktop/frontend-next/perf/README.md](desktop/frontend-next/perf/README.md)
- [desktop/frontend-next/perf/harness.tsx](desktop/frontend-next/perf/harness.tsx)
- [desktop/frontend-next/perf/project-header.mjs](desktop/frontend-next/perf/project-header.mjs)
- [desktop/frontend-next/perf/rail-rows-align.mjs](desktop/frontend-next/perf/rail-rows-align.mjs)
- [desktop/frontend-next/perf/rail-rows-typography.mjs](desktop/frontend-next/perf/rail-rows-typography.mjs)
- [desktop/frontend-next/perf/sidebar.mjs](desktop/frontend-next/perf/sidebar.mjs)
- [desktop/frontend-next/src/actions.ts](desktop/frontend-next/src/actions.ts)
- [desktop/frontend-next/src/i18n/en.ts](desktop/frontend-next/src/i18n/en.ts)
- [desktop/frontend-next/src/i18n/en_kernel.ts](desktop/frontend-next/src/i18n/en_kernel.ts)
- [desktop/frontend-next/src/i18n/en_settings.ts](desktop/frontend-next/src/i18n/en_settings.ts)
- [desktop/frontend-next/src/i18n/en_window.ts](desktop/frontend-next/src/i18n/en_window.ts)
- [desktop/frontend-next/src/i18n/kernel.ts](desktop/frontend-next/src/i18n/kernel.ts)
- [desktop/frontend-next/src/main.tsx](desktop/frontend-next/src/main.tsx)
- [desktop/frontend-next/src/port/boundary.ts](desktop/frontend-next/src/port/boundary.ts)
- [desktop/frontend-next/src/port/host.ts](desktop/frontend-next/src/port/host.ts)
- [desktop/frontend-next/src/port/host_reveal.test.ts](desktop/frontend-next/src/port/host_reveal.test.ts)
- [desktop/frontend-next/src/port/host_text_context_menu.test.ts](desktop/frontend-next/src/port/host_text_context_menu.test.ts)
- [desktop/frontend-next/src/port/mock.ts](desktop/frontend-next/src/port/mock.ts)
- [desktop/frontend-next/src/port/mock_boundary.ts](desktop/frontend-next/src/port/mock_boundary.ts)
- [desktop/frontend-next/src/port/port.ts](desktop/frontend-next/src/port/port.ts)
- [desktop/frontend-next/src/port/sse.ts](desktop/frontend-next/src/port/sse.ts)
- [desktop/frontend-next/src/port/sse_boundary.ts](desktop/frontend-next/src/port/sse_boundary.ts)
- [desktop/frontend-next/src/state/prefs.ts](desktop/frontend-next/src/state/prefs.ts)
- [desktop/frontend-next/src/styles/LAYOUT.md](desktop/frontend-next/src/styles/LAYOUT.md)
- [desktop/frontend-next/src/styles/app.css](desktop/frontend-next/src/styles/app.css)
- [desktop/frontend-next/src/styles/studio.css](desktop/frontend-next/src/styles/studio.css)
- [desktop/frontend-next/src/styles/treerows.css](desktop/frontend-next/src/styles/treerows.css)
- [desktop/frontend-next/src/ui/App.tsx](desktop/frontend-next/src/ui/App.tsx)
- [desktop/frontend-next/src/ui/Appearance.tsx](desktop/frontend-next/src/ui/Appearance.tsx)
- [desktop/frontend-next/src/ui/BrowserFailure.tsx](desktop/frontend-next/src/ui/BrowserFailure.tsx)
- [desktop/frontend-next/src/ui/BrowserPanel.tsx](desktop/frontend-next/src/ui/BrowserPanel.tsx)
- [desktop/frontend-next/src/ui/Chrome.tsx](desktop/frontend-next/src/ui/Chrome.tsx)
- [desktop/frontend-next/src/ui/Pane.tsx](desktop/frontend-next/src/ui/Pane.tsx)
- [desktop/frontend-next/src/ui/RemoteProjectMenu.tsx](desktop/frontend-next/src/ui/RemoteProjectMenu.tsx)
- [desktop/frontend-next/src/ui/RowCount.tsx](desktop/frontend-next/src/ui/RowCount.tsx)
- [desktop/frontend-next/src/ui/Settings.tsx](desktop/frontend-next/src/ui/Settings.tsx)
- [desktop/frontend-next/src/ui/Sidebar.tsx](desktop/frontend-next/src/ui/Sidebar.tsx)
- [desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx](desktop/frontend-next/src/ui/browser-panel.interaction.test.tsx)
- [desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx](desktop/frontend-next/src/ui/feedback-no-pane.interaction.test.tsx)
- [desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx](desktop/frontend-next/src/ui/nav-parity.interaction.test.tsx)
- [desktop/frontend-next/src/ui/prefsnav.tsx](desktop/frontend-next/src/ui/prefsnav.tsx)
- [desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx](desktop/frontend-next/src/ui/rail-hierarchy.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remote-group.interaction.test.tsx](desktop/frontend-next/src/ui/remote-group.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx](desktop/frontend-next/src/ui/remote-session-count.interaction.test.tsx)
- [desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx](desktop/frontend-next/src/ui/remotedelete.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-paging.interaction.test.tsx](desktop/frontend-next/src/ui/session-paging.interaction.test.tsx)
- [desktop/frontend-next/src/ui/session-sync.interaction.test.tsx](desktop/frontend-next/src/ui/session-sync.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-first-read.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx](desktop/frontend-next/src/ui/sidebar-machines.interaction.test.tsx)
- [desktop/frontend-next/src/ui/swap.ts](desktop/frontend-next/src/ui/swap.ts)
- [desktop/frontend-next/src/ui/unread-badge.test.tsx](desktop/frontend-next/src/ui/unread-badge.test.tsx)
- [desktop/frontend-next/src/ui/usePaneForSheets.ts](desktop/frontend-next/src/ui/usePaneForSheets.ts)
- [desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx](desktop/frontend-next/src/ui/worktree-project.interaction.test.tsx)
- [desktop/frontend-next/vite.config.ts](desktop/frontend-next/vite.config.ts)
- [docs/STUDIO_SHELL_BOUNDARIES.md](docs/STUDIO_SHELL_BOUNDARIES.md)
- [internal/contract/config/remote_config_test.go](internal/contract/config/remote_config_test.go)
- [internal/contract/surface/surface.go](internal/contract/surface/surface.go)
- [internal/contract/surface/surface_test.go](internal/contract/surface/surface_test.go)
- [internal/frontend/serve/device_share_test.go](internal/frontend/serve/device_share_test.go)
- [internal/frontend/serve/hub.go](internal/frontend/serve/hub.go)
- [internal/frontend/serve/hub_device.go](internal/frontend/serve/hub_device.go)
- [internal/frontend/serve/routes.go](internal/frontend/serve/routes.go)
- [internal/frontend/serve/runtime_device_root_test.go](internal/frontend/serve/runtime_device_root_test.go)
- [internal/session/control/port.go](internal/session/control/port.go)
- [release-notes/studio/unreleased/14658-installer-closes-running-studio.md](release-notes/studio/unreleased/14658-installer-closes-running-studio.md)
- [scripts/verify-linux-appimage.sh](scripts/verify-linux-appimage.sh)

</details>



The Reasonix Studio desktop application is an Electron-based cross-platform GUI that wraps the Go kernel process in a native desktop shell, providing a React-driven frontend-next renderer (`desktop/frontend-next/src/ui/App.tsx`) and a robust IPC bridge via `AgentPort` and `HubPort` interfaces defined in `desktop/frontend-next/src/port/port.ts`.

### Architecture Overview

The desktop application decouples window lifecycle management from the execution kernel. The main Electron shell launches and supervises the Go kernel host process, while the React renderer communicates with the kernel through server-sent events (SSE) and HTTP endpoints.

Diagram: Studio Architecture & Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ElectronDesktopApp"] --> B["GoKernelProcess"]
        B --> C["ReactFrontendRenderer"]
    end

    subgraph "CodeEntitySpace"
        D["ElectronShellMain (desktop/electron/src/main.js)"] --> E["KernelHostProcess"]
        C --> F["ReactApp (desktop/frontend-next/src/ui/App.tsx)"]
        F --> G["PaneView (desktop/frontend-next/src/ui/Pane.tsx)"]
        F --> H["SettingsPanel (desktop/frontend-next/src/ui/Settings.tsx)"]
        F --> I["AgentPortAndHubPort (desktop/frontend-next/src/port/port.ts)"]
    end
```
Sources: [desktop/electron/src/main.js:1-50](), [desktop/frontend-next/src/ui/App.tsx:70-135](), [desktop/frontend-next/src/port/port.ts:1-40]().

Diagram: State & Action Pipeline
```mermaid
graph LR
    subgraph "InteractionSpace"
        J["UserClick"] --> K["UIActionRegistry"]
    end

    subgraph "CodeEntitySpace"
        K --> L["ACTIONS (desktop/frontend-next/src/actions.ts)"]
        L --> M["PaneReducer (desktop/frontend-next/src/ui/Pane.tsx)"]
        M --> N["HubPortInterface (desktop/frontend-next/src/port/port.ts)"]
    end
```
Sources: [desktop/frontend-next/src/actions.ts:1-50](), [desktop/frontend-next/src/ui/Pane.tsx:100-110](), [desktop/frontend-next/src/port/port.ts:1-40]().

### Sub-Topics & Child Pages

The architecture and implementation of Reasonix Studio are organized into five primary child pages:

- **Electron Shell & Host Process** — Covers the `desktop/electron` boot sequence, kernel process spawning, `BrowserWindow` configuration, application menus, system tray, preload IPC surface (`desktop/electron/src/preload.js`), browser guards, and native helpers. For details, see [Electron Shell & Host Process](#8.1).
- **Frontend-Next Runtime & Ports** — Explores `desktop/frontend-next/src/main.tsx` bootstrapping, `App` orchestration, `AgentPort` and `HubPort` type definitions (`desktop/frontend-next/src/port/port.ts`), SSE transport implementation (`desktop/frontend-next/src/port/sse.ts`), i18n catalogs (`desktop/frontend-next/src/i18n/en.ts`), and the `studio.css` styling framework (`desktop/frontend-next/src/styles/studio.css`). For details, see [Frontend-Next Runtime & Ports](#8.2).
- **Studio Panels, Navigation & Settings** — Details the workspace chrome, session rails, panels (`PaneView`, `WorkbenchPanel`, `Settings`), and action registries (`desktop/frontend-next/src/actions.ts`). For details, see [Studio Panels, Navigation & Settings](#8.3).
- **Frontend Quality Tooling: perf, audits & tests** — Documents performance harnesses, audit sweeps, contrast checkers, internationalization drift guards, and `wireparity` repolint checks managed via `.github/workflows/studio.yml`. For details, see [Frontend Quality Tooling: perf, audits & tests](#8.4).
- **Desktop Build, Signing, Updater & Distribution** — Outlines `electron-builder` packaging, NSIS installers, Windows Authenticode signing, delta update distribution, and release automation. For details, see [Desktop Build, Signing, Updater & Distribution](#8.5).

Sources: [desktop/frontend-next/src/ui/App.tsx:1-120](), [desktop/frontend-next/src/port/port.ts:1-50](), [desktop/frontend-next/src/actions.ts:1-50](), [desktop/frontend-next/src/styles/studio.css:1-50](), [.github/workflows/studio.yml:1-50]().

---

