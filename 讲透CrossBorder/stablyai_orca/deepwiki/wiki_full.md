# Page: Orca Overview

# Orca Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/readme-downloads.svg](docs/assets/readme-downloads.svg)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.tr.md](docs/readme/README.tr.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/site/content/docs/mobile.mdx](docs/site/content/docs/mobile.mdx)
- [src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts](src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts)

</details>



Orca is a cross-platform AI Orchestrator and IDE designed for developers to manage complex workflows across multiple git repositories and worktrees [README.md:19-21](). It provides a unified interface for running AI coding agents (such as Codex, Claude Code, OpenCode, or Pi) side-by-side—each within its own isolated git worktree environment—enabling comparison, merging, and seamless parallel feature development [README.md:19-21]().

The application spans multiple product surfaces, including a desktop Electron app (`package.json`) [README.md:11](), a React Native mobile companion app [src/renderer/src/components/settings/MobileSettingsPane.tsx](), and a cloud relay infrastructure. This page serves as a high-level introduction to Orca's architecture and maps out the various subsystems detailed in child pages.

Sources: [README.md:19-21](), [src/renderer/src/components/settings/MobileSettingsPane.tsx]()

---

## Core Value Proposition

- **Worktree-Native Workflow**: Orca provides a first-class experience for managing multiple parallel git worktrees without the friction of manual CLI commands [README.md:49-54]().
- **AI Orchestration**: Designed for simultaneous multi-agent workflows, Orca runs AI agents side-by-side in dedicated terminals, tracks their status, and surfaces unread activity markers [README.md:19-21](), [README.md:166-167]().
- **Multi-Surface Control**: Seamlessly connect your desktop environment to mobile companion apps and remote SSH runtimes [README.md:35-39](), [README.md:105-114]().
- **Unified Context**: Deep integration with GitHub PRs, CI checks, and source control presents a consolidated interface that reduces context switching for code review [README.md:91-96]().

Sources: [README.md:19-114](), [src/renderer/src/components/settings/MobileSettingsPane.tsx]()

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Desktop Shell** | Electron | Cross-platform native desktop container [README.md:11]() |
| **Frontend UI** | React + TypeScript | Component-based, type-safe UI framework |
| **Terminal Emulator** | xterm.js + node-pty | High-performance terminal emulation with native pseudo-terminals [README.md:65-66]() |
| **Code Editor** | Monaco Editor | VS Code-based code editing experience [README.md:135-136]() |
| **Mobile App** | React Native / Expo | Cross-platform mobile companion app for remote agent monitoring |
| **Cloud Relay** | Node.js / WebSocket | Cloud/push relay infrastructure connecting mobile apps to desktop hosts |

Sources: [README.md:11](), [README.md:65-66](), [README.md:135-136]()

---

## System Map: Bridging Natural Language Concepts to Code Entities

### 1. Process & Communication Flow
This diagram maps high-level UI actions to specific IPC handlers and persistent storage layers in the codebase.

```mermaid
graph TD
    subgraph "Renderer Process (UI Space)"
        UI_Interaction["UI Interaction"] --> useAppStore_Zustand["useAppStore (src/renderer/src/store/index.ts)"]
        useAppStore_Zustand --> window_api_contextBridge["window.api (contextBridge)"]
    end

    subgraph "Preload Process (Secure Bridge)"
        window_api_contextBridge --> ipcRenderer_invoke_send["ipcRenderer.invoke/send"]
    end

    subgraph "Main Process (System Space)"
        ipcRenderer_invoke_send --> ipcMain_handle_on["ipcMain.handle/on"]
        ipcMain_handle_on --> Store_orca_data_json["Store (orca-data.json)"]
        ipcMain_handle_on --> AutomationService["AutomationService"]
        ipcMain_handle_on --> node_pty_NativePTY["node-pty (node-pty)"]
        ipcMain_handle_on --> ssh2_RemoteConnections["ssh2 (Remote Connections)"]
    end
```
Sources: [README.md:19-21](), [src/renderer/src/components/settings/MobileSettingsPane.tsx]()

### 2. Native Runtime & Build Contract
This diagram associates native runtimes and packaging configurations with their respective system components.

```mermaid
graph LR
    subgraph "Native Providers"
        Orca_Computer_Use_app["Orca Computer Use app"] --- MacOS_Accessibility["macOS Accessibility"]
        node_pty["node-pty"] --- Pseudo_terminal["Pseudo-terminal"]
        sherpa_onnx["sherpa-onnx"] --- Audio_ONNX_Models["Audio ONNX Models"]
    end

    subgraph "Packaging (electron-builder)"
        electron_builder_config["electron-builder config"] --- extraResources["extraResources"]
        extraResources --- out_relay["out/relay"]
        extraResources --- resources_plugins_launch["resources/plugins/launch"]
    end

    subgraph "Release Lifecycle"
        release_cut_yml["release-cut.yml"] --> Git_Tag["Git Tag"]
        Git_Tag --> AppImage_DMG_EXE["AppImage/DMG/EXE"]
    end
```
Sources: [README.md:11-12](), [README.md:165-166]()

---

## Subsystems & Child Pages Reference

For a granular breakdown of each subsystem, consult the following child pages:

1. **[Getting Started](#1.1)** — Prerequisites (`Node.js`, `pnpm`, `gh` CLI), installation, dev mode, production builds, and native dependency rebuilding. For details, see [Getting Started](#1.1).
2. **[Architecture Overview](#1.2)** — Three-process Electron model, IPC communication via `contextBridge`, shared types layer, and disk persistence flow. For details, see [Architecture Overview](#1.2).
3. **Main Process & Services** — Lifecycle management, IPC routing, persistence layer (`orca-data.json`), Git utilities, GitHub integration, auto-updater, SSH connections, CLI runtime RPC, automations, and plugin systems.
4. **Renderer & State Management** — Zustand store architecture, worktree lifecycle, UI components, and localization catalogs (`en`, `zh`, `ko`, `ja`, `es`, `fr`, `pt`).
5. **Terminal & Agent Systems** — `Terminal.tsx` orchestration, PTY layer, tab management, xterm.js addons, native chat interfaces, and IME/keyboard link handling.
6. **Editor & Right Sidebar** — Monaco editor view modes, file explorer, source control slices, checks panel, rich markdown, and integrations (Linear, Jira).
7. **Settings & Browser Pane** — General, terminal, agent, and speech settings alongside integrated Chromium browser panes and Design Mode.
8. **Mobile Companion & Cloud Relay** — React Native companion app, WebSocket pairing transport, terminal streaming, and cloud relay infrastructure.
9. **Build, Packaging & Release** — CI/CD workflows, test suites, agent skills governance, telemetry gates, and documentation asset management.

Sources: [README.md:1-168](), [package.json]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/actions/install-node-dependencies/action.yml](.github/actions/install-node-dependencies/action.yml)
- [.github/actions/prepare-native-runtime/action.yml](.github/actions/prepare-native-runtime/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci-cache-warmup-platform-jobs.yml](.github/workflows/ci-cache-warmup-platform-jobs.yml)
- [.github/workflows/ci-cache-warmup-platforms.yml](.github/workflows/ci-cache-warmup-platforms.yml)
- [.github/workflows/ci-cache-warmup.yml](.github/workflows/ci-cache-warmup.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/mobile.yml](.github/workflows/mobile.yml)
- [.github/workflows/pr-test-loc.yml](.github/workflows/pr-test-loc.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/unit-plan.yml](.github/workflows/unit-plan.yml)
- [.github/workflows/unit-selection-evidence.yml](.github/workflows/unit-selection-evidence.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [cloud/apps/push/package.json](cloud/apps/push/package.json)
- [cloud/apps/relay-fence-broker/package.json](cloud/apps/relay-fence-broker/package.json)
- [cloud/apps/relay/package.json](cloud/apps/relay/package.json)
- [cloud/pnpm-lock.yaml](cloud/pnpm-lock.yaml)
- [cloud/pnpm-workspace.yaml](cloud/pnpm-workspace.yaml)
- [config/audit-tools/package.json](config/audit-tools/package.json)
- [config/audit-tools/pnpm-lock.yaml](config/audit-tools/pnpm-lock.yaml)
- [config/audit-tools/pnpm-workspace.yaml](config/audit-tools/pnpm-workspace.yaml)
- [config/build-plugins/dev-rolldown-runtime-env.ts](config/build-plugins/dev-rolldown-runtime-env.ts)
- [config/build-plugins/dev-serve-config.ts](config/build-plugins/dev-serve-config.ts)
- [config/build-plugins/renderer-bundled-dev.ts](config/build-plugins/renderer-bundled-dev.ts)
- [config/build-plugins/worker-thread-entry-names.ts](config/build-plugins/worker-thread-entry-names.ts)
- [config/docker/headless-pairing/Dockerfile.build](config/docker/headless-pairing/Dockerfile.build)
- [config/patches/dependency-security.md](config/patches/dependency-security.md)
- [config/patches/node-pty@1.1.0.patch](config/patches/node-pty@1.1.0.patch)
- [config/patches/vitest@5.0.5.patch](config/patches/vitest@5.0.5.patch)
- [config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs](config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs)
- [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs](config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs)
- [config/scripts/orcad-distribution/template/build-orcad-template.mjs](config/scripts/orcad-distribution/template/build-orcad-template.mjs)
- [config/scripts/preflight/changed-checks/check-changed.mjs](config/scripts/preflight/changed-checks/check-changed.mjs)
- [config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs](config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs)
- [config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs](config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs)
- [config/vitest.config.ts](config/vitest.config.ts)
- [docs/agents-md-refs/component-fixtures.md](docs/agents-md-refs/component-fixtures.md)
- [docs/agents-md-refs/cross-platform-support.md](docs/agents-md-refs/cross-platform-support.md)
- [docs/agents-md-refs/git-workflow.md](docs/agents-md-refs/git-workflow.md)
- [docs/agents-md-refs/test-antipatterns.md](docs/agents-md-refs/test-antipatterns.md)
- [docs/development.md](docs/development.md)
- [docs/readme/ci-runners.md](docs/readme/ci-runners.md)
- [docs/site/package.json](docs/site/package.json)
- [docs/site/pnpm-lock.yaml](docs/site/pnpm-lock.yaml)
- [docs/site/pnpm-workspace.yaml](docs/site/pnpm-workspace.yaml)
- [mobile/package.json](mobile/package.json)
- [mobile/pnpm-lock.yaml](mobile/pnpm-lock.yaml)
- [mobile/pnpm-workspace.yaml](mobile/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts](src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts)
- [src/main/agent-hooks/identity/agent-identity-demand.ts](src/main/agent-hooks/identity/agent-identity-demand.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-client.ts](src/main/agent-hooks/identity/agent-identity-worker-client.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-entry.ts](src/main/agent-hooks/identity/agent-identity-worker-entry.ts)
- [src/main/daemon/daemon-entry.ts](src/main/daemon/daemon-entry.ts)
- [src/main/windows/windows-pty-job.win32.test.ts](src/main/windows/windows-pty-job.win32.test.ts)

</details>



This page provides the technical setup instructions for developers contributing to Orca. It covers environment prerequisites, dependency management, native dependency rebuilding via patches, the `electron-vite` based development workflow, pnpm scripts, and production build processes for both the desktop app and the mobile companion.

## Prerequisites

Orca requires the following toolchain to be installed on the host system:

*   **Node.js**: The runtime environment for Electron processes and build tooling. Node.js version 24 is specified for local development and build operations [.github/CONTRIBUTING.md:9]().
*   **pnpm**: The canonical package manager for the workspace. Orca enforces `pnpm` version 12.14.0 [pnpm-lock.yaml:100-103]().
*   **Bun**: Required for workflow validation and script execution, aligned with the version defined in `config/.bun-version` [.github/CONTRIBUTING.md:9]().
*   **GitHub CLI (`gh`)**: Required for core integrations such as fetching pull requests, issues, and managing CI checks.
*   **Platform-specific build tools**: Required for compiling native addons (e.g., `build-essential` and `python3` on Linux, Visual Studio Build Tools on Windows, or Xcode Command Line Tools on macOS) [.github/CONTRIBUTING.md:9]().

Sources: [.github/CONTRIBUTING.md:9](), [pnpm-lock.yaml:100-103]()

## Repository Setup and Native Dependency Rebuilding

Clone the repository and run workspace installation commands using `pnpm`:

```bash
git clone https://github.com/stablyai/orca.git
cd orca
pnpm install
pnpm -C mobile install --frozen-lockfile
```

### Workspace Configuration & Patches
The workspace layout is defined in `pnpm-workspace.yaml`, which explicitly pins workspace roots and managed native packages such as `native/windows-registry` and `native/windows-security` [pnpm-workspace.yaml:4-8](). 

Orca relies on native modules like `node-pty` for terminal emulation and manages them via patched dependencies [pnpm-workspace.yaml:104-107](). 
*   **Patched Dependencies**: The patch files under `config/patches/` (such as `config/patches/node-pty@1.1.0.patch`) adjust C++ standard definitions, force library linking on Linux, and ensure robust platform integration [pnpm-workspace.yaml:107]().
*   **Release Installs**: For cross-architecture builds or release targets, developers run `pnpm install:release` to fetch CPU-specific variants [package.json:14]().

Sources: [pnpm-workspace.yaml:4-8,104-107](), [package.json:14](), [.github/CONTRIBUTING.md:12-15]()

## Development Workflow and `electron-vite`

Orca uses `electron-vite` to coordinate compilation, bundling, and Hot Module Replacement (HMR) across the Electron main, preload, and renderer processes.

### Running in Development Mode
To launch the desktop application in development mode with HMR enabled:

```bash
pnpm dev
```

### Mobile Companion Development
The mobile companion app uses Expo and React Native with a custom postinstall build step for embedded webview engines [mobile/pnpm-lock.yaml:180-194](). To start the mobile development server:

```bash
cd mobile
pnpm start
```

### Build and Compilation Flow

Title: "Orca Build and Execution Pipeline"
```mermaid
graph TD
    subgraph "SourceSpace"
        TS_Main["src/main/index.ts"]
        TS_Preload["src/preload/index.ts"]
        TS_Web["src/renderer/src/main.tsx"]
        TS_CLI["src/cli/index.ts"]
        TS_Mobile["mobile/app/index.tsx"]
    end

    subgraph "BuildTooling"
        EV_Dev["electron_vite_dev"]
        CLI_Build["pnpm_build_cli"]
        Expo_Start["mobile_pnpm_start"]
    end

    subgraph "OutputSpace"
        Out_Main["out/main/index.js"]
        Out_Preload["out/preload/index.js"]
        Out_Web["out/renderer/index.html"]
        Out_CLI["out/cli/index.js"]
        Out_Mobile["ExpoMetroBundle"]
    end

    TS_Main --> EV_Dev
    TS_Preload --> EV_Dev
    TS_Web --> EV_Dev

    EV_Dev --> Out_Main
    EV_Dev --> Out_Preload
    EV_Dev --> Out_Web
    
    TS_CLI --> CLI_Build
    CLI_Build --> Out_CLI

    TS_Mobile --> Expo_Start
    Expo_Start --> Out_Mobile
```
Sources: [package.json:7-11](), [mobile/pnpm-lock.yaml:180-194]()

## Production Scripts and pnpm Task Reference

The root `package.json` defines various verification, build, and test tasks utilized by both local workflows and continuous integration pipelines [package.json:12-67]().

| Script Name | Command / Target | Description |
| :--- | :--- | :--- |
| `pnpm dev` | `electron-vite dev` | Starts desktop app with HMR. |
| `pnpm test` | `vitest run` | Runs test suites across node and web runners [package.json:40](). |
| `pnpm lint` | `run-lint.mjs` | Executes comprehensive linter checks [package.json:19](). |
| `pnpm typecheck` | Parallel tsc execution | Runs type checking across project tsconfigs. |
| `pnpm format` | `oxfmt --write .` | Formats codebase files [package.json:18](). |

Sources: [package.json:12-67]()

## Natural Language Space to Code Entity Mapping

Title: "Developer Intent to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Setup["SetupProjectDependencies"]
        RunDev["StartDesktopAppWithHMR"]
        RebuildNative["RebuildNativeNodePty"]
        VerifyTypes["RunTypeScriptChecks"]
        RunMobile["StartMobileCompanion"]
    end

    subgraph "CodeEntitySpace"
        Script_Install["pnpm_install"]
        Script_Dev["electron_vite_dev"]
        Script_Post["pnpm_install_release"]
        Script_Check["pnpm_typecheck"]
        Script_Mobile["mobile_pnpm_start"]
    end

    subgraph "RuntimeSystemSpace"
        Modules["node_modules_virtual_store"]
        HMR["electron_vite_hmr_server"]
        PTY["node_pty_addon_so"]
        TSC["typescript_compiler_noEmit"]
        Expo["expo_metro_bundler"]
    end

    Setup --> Script_Install
    Script_Install --> Modules
    Script_Install --> Script_Post
    
    RunDev --> Script_Dev
    Script_Dev --> HMR

    RebuildNative --> Script_Post
    Script_Post --> PTY

    VerifyTypes --> Script_Check
    Script_Check --> TSC

    RunMobile --> Script_Mobile
    Script_Mobile --> Expo
```
Sources: [package.json:12-67](), [pnpm-workspace.yaml:104-107]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/browser/agent-browser/agent-browser-bridge.ts](src/main/browser/agent-browser/agent-browser-bridge.ts)
- [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts](src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts)
- [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts](src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts)
- [src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts](src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts)
- [src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts](src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts)
- [src/main/browser/backends/offscreen-browser-backend.ts](src/main/browser/backends/offscreen-browser-backend.ts)
- [src/main/browser/backends/offscreen-page-idle-freeing.ts](src/main/browser/backends/offscreen-page-idle-freeing.ts)
- [src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts](src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts)
- [src/main/browser/extensions/browser-extension-startup.ts](src/main/browser/extensions/browser-extension-startup.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.ts)
- [src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts](src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts)
- [src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts](src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts)
- [src/main/browser/extensions/web-store/browser-extension-webstore-service.ts](src/main/browser/extensions/web-store/browser-extension-webstore-service.ts)
- [src/main/ipc/app.test.ts](src/main/ipc/app.test.ts)
- [src/main/ipc/app.ts](src/main/ipc/app.ts)
- [src/main/ipc/macos-keyboard-input-source.ts](src/main/ipc/macos-keyboard-input-source.ts)
- [src/main/menu/app-menu-reload-devtools-items.ts](src/main/menu/app-menu-reload-devtools-items.ts)
- [src/main/runtime/agent-session/structured-agent-session-startup-reconcile.test.ts](src/main/runtime/agent-session/structured-agent-session-startup-reconcile.test.ts)
- [src/main/runtime/browser/commands/browser-command-contracts.ts](src/main/runtime/browser/commands/browser-command-contracts.ts)
- [src/main/runtime/browser/commands/browser-command-targets.ts](src/main/runtime/browser/commands/browser-command-targets.ts)
- [src/main/runtime/orca-runtime.ts](src/main/runtime/orca-runtime.ts)
- [src/main/runtime/orchestration/terminal-authority/legacy-worker-runtime-recovery.ts](src/main/runtime/orchestration/terminal-authority/legacy-worker-runtime-recovery.ts)
- [src/main/runtime/orchestration/terminal-authority/startup-worker-authority-restore.ts](src/main/runtime/orchestration/terminal-authority/startup-worker-authority-restore.ts)
- [src/main/runtime/sidebar-inputs/sidebar-inputs-feed-domains.ts](src/main/runtime/sidebar-inputs/sidebar-inputs-feed-domains.ts)
- [src/main/runtime/terminal/driver/terminal-driver-resources.ts](src/main/runtime/terminal/driver/terminal-driver-resources.ts)
- [src/main/startup/main-process-ipc-bootstrap.ts](src/main/startup/main-process-ipc-bootstrap.ts)
- [src/main/startup/main-process-ready-foundation.ts](src/main/startup/main-process-ready-foundation.ts)
- [src/main/window/createMainWindow.ts](src/main/window/createMainWindow.ts)
- [src/main/window/main-window/main-window-close-lifecycle.ts](src/main/window/main-window/main-window-close-lifecycle.ts)
- [src/main/window/main-window/main-window-shortcut-actions.ts](src/main/window/main-window/main-window-shortcut-actions.ts)
- [src/main/window/renderer-relays/native-unload-coordinator.test.ts](src/main/window/renderer-relays/native-unload-coordinator.test.ts)
- [src/main/window/renderer-relays/native-unload-coordinator.ts](src/main/window/renderer-relays/native-unload-coordinator.ts)
- [src/preload/api/app-api.ts](src/preload/api/app-api.ts)
- [src/preload/api/app-bridge.ts](src/preload/api/app-bridge.ts)
- [src/preload/renderer/renderer-runtime.ts](src/preload/renderer/renderer-runtime.ts)
- [src/renderer/src/app-shell/use-app-session-persistence.ts](src/renderer/src/app-shell/use-app-session-persistence.ts)
- [src/renderer/src/app-shell/use-app-startup-hydration.ts](src/renderer/src/app-shell/use-app-startup-hydration.ts)
- [src/renderer/src/startup/startup-degraded-recovery.test.ts](src/renderer/src/startup/startup-degraded-recovery.test.ts)
- [src/renderer/src/startup/startup-degraded-recovery.ts](src/renderer/src/startup/startup-degraded-recovery.ts)
- [src/renderer/src/web/preload-api/web-app-api.ts](src/renderer/src/web/preload-api/web-app-api.ts)
- [src/shared/rpc-contract/rpc-params-catalog.generated.ts](src/shared/rpc-contract/rpc-params-catalog.generated.ts)

</details>



Orca is built on the Electron framework, utilizing a multi-process architecture to separate the user interface, system-level operations, and secure communication. This page details the responsibilities of the Main, Preload, and Renderer processes, their communication via Inter-Process Communication (IPC) and `contextBridge`, the shared types layer, and the data flow from UI interactions to disk persistence.

## Process Model

Orca follows the standard Electron security model, splitting the application into three distinct execution environments.

### 1. Main Process
The **Main Process** runs in a Node.js environment and has full access to the operating system. It is responsible for the application lifecycle, window management, and hosting heavy-duty services.
- **Entry Point & Foundation**: `src/main/startup/main-process-ready-foundation.ts` [src/main/startup/main-process-ready-foundation.ts:68-126]() handles app readiness, proxy settings, and hang watchdogs.
- **Responsibilities**:
    - Initializing the persistence layer and managing application data paths.
    - Managing `BrowserWindow` instances via `createMainWindow` [src/main/window/createMainWindow.ts:86-143]().
    - Registering IPC handlers for system operations via `registerAppHandlers` [src/main/ipc/app.ts:126-151]().
    - Hosting the `OrcaRuntimeService` [src/main/runtime/orca-runtime.ts:77-88]() for runtime orchestration.

Sources: [src/main/startup/main-process-ready-foundation.ts:68-126](), [src/main/window/createMainWindow.ts:86-143](), [src/main/ipc/app.ts:126-151](), [src/main/runtime/orca-runtime.ts:77-88]()

### 2. Preload Script
The **Preload Script** acts as a secure bridge between the privileged Main process and the unprivileged Renderer process. It uses `contextBridge` to expose a limited, type-safe API to the UI.
- **Implementation**: `src/preload/api/app-bridge.ts` [src/preload/api/app-bridge.ts:20-115]() provides the `appApi` implementation.
- **Responsibilities**:
    - Exposing namespaces such as `window.api.app`, `repos`, `worktrees`, `pty`, and `settings`.
    - Facilitating type-safe IPC communication across execution boundaries.

Sources: [src/preload/api/app-bridge.ts:20-115]()

### 3. Renderer Process
The **Renderer Process** is the React-based frontend where the UI is rendered. It cannot access the file system or shell directly; it must request these actions via `window.api` exposed by the preload script.
- **Responsibilities**:
    - Managing UI state via Zustand stores and slices.
    - Synchronizing local state on startup through hooks like `useAppStartupHydration` [src/renderer/src/app-shell/use-app-startup-hydration.ts:51-116]().

Sources: [src/renderer/src/app-shell/use-app-startup-hydration.ts:51-116]()

---

## Communication & Data Flow

### IPC Architecture & contextBridge
Communication between the Renderer and Main process is strictly governed by IPC. The preload bindings and shared type contracts ensure type safety across the IPC boundary.

Title: "IPC Request and Response Cycle"
```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant P as "Preload Bridge (app-bridge.ts)"
    participant M as "Main IPC Handler (app.ts)"
    participant S as "Store / Runtime Service"

    R->>P: "window.api.app.getIdentity()"
    P->>M: "ipcRenderer.invoke('app:getIdentity')"
    M->>S: "getDevInstanceIdentity()"
    S-->>M: "Return AppIdentity"
    M-->>P: "Resolve AppIdentity"
    P-->>R: "Resolve Promise<AppIdentity>"
    
    R->>P: "window.api.app.isProfileStateSaveDelayed()"
    P->>M: "ipcRenderer.invoke('app:isProfileStateSaveDelayed')"
    M->>S: "isProfileStateSaveDelayed()"
    S-->>M: "Return boolean"
    M-->>P: "Resolve boolean"
```
Sources: [src/preload/api/app-bridge.ts:20-31](), [src/main/ipc/app.ts:126-134]()

### Shared Types & RPC Contract Layer
To ensure consistency across process boundaries, Orca uses a shared types and RPC parameter catalog layer (`src/shared/rpc-contract/rpc-params-catalog.generated.ts`). This serves as the source of truth for parameter structures and validation schemas passed over IPC.
- **Key Files**:
    - `src/shared/rpc-contract/rpc-params-catalog.generated.ts` [src/shared/rpc-contract/rpc-params-catalog.generated.ts:1-50](): Generated Zod validation schemas for RPC parameters.
    - `src/main/runtime/orca-runtime.ts` [src/main/runtime/orca-runtime.ts:77-88](): `OrcaRuntimeService` maintaining service state.

Sources: [src/shared/rpc-contract/rpc-params-catalog.generated.ts:1-50](), [src/main/runtime/orca-runtime.ts:77-88]()

---

## Technical Data Flow: UI Action to Persistence

This diagram bridges natural language actions and code entities involved in system operations and state persistence.

Title: "System Action and Persistence Data Flow"
```mermaid
graph TD
    subgraph "Renderer Process"
        A["useAppStartupHydration"] -->|invokes| B["window.api.app.getIdentity"]
    end

    subgraph "Preload Layer"
        B -->|calls| C["appApi.getIdentity"]
        C -->|ipcRenderer.invoke| D["app:getIdentity"]
    end

    subgraph "Main Process"
        D -->|handled by| E["registerAppHandlers"]
        E -->|defined in| F["src/main/ipc/app.ts"]
        F -->|queries| G["getDevInstanceIdentity"]
        G -->|reads state| H["Store / Persistence Layer"]
    end
```
Sources: [src/preload/api/app-bridge.ts:20-31](), [src/main/ipc/app.ts:126-134](), [src/renderer/src/app-shell/use-app-startup-hydration.ts:51-116]()

---

# Page: Main Process

# Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/browser/guest-lifecycle/popups/browser-popup-new-tab-intent.ts](src/main/browser/guest-lifecycle/popups/browser-popup-new-tab-intent.ts)
- [src/main/browser/routing/guest-authority/browser-route-guest-popups.ts](src/main/browser/routing/guest-authority/browser-route-guest-popups.ts)
- [src/main/browser/routing/guest-authority/browser-route-webcontents-registry-dependencies.ts](src/main/browser/routing/guest-authority/browser-route-webcontents-registry-dependencies.ts)
- [src/main/browser/routing/guest-authority/browser-route-webcontents-registry.ts](src/main/browser/routing/guest-authority/browser-route-webcontents-registry.ts)
- [src/main/browser/routing/sessions/browser-route-session-runtime.ts](src/main/browser/routing/sessions/browser-route-session-runtime.ts)
- [src/main/ipc/workspace-space/workspace-space-window.ts](src/main/ipc/workspace-space/workspace-space-window.ts)
- [src/main/runtime/client/events/runtime-notifier-contract.ts](src/main/runtime/client/events/runtime-notifier-contract.ts)
- [src/main/runtime/rpc/core.ts](src/main/runtime/rpc/core.ts)
- [src/main/runtime/rpc/dispatcher.ts](src/main/runtime/rpc/dispatcher.ts)
- [src/main/startup/main-process-ready-runtime.ts](src/main/startup/main-process-ready-runtime.ts)
- [src/main/window/runtime-window-lifecycle-terminal-reveal.test.ts](src/main/window/runtime-window-lifecycle-terminal-reveal.test.ts)
- [src/main/window/runtime-window-lifecycle.ts](src/main/window/runtime-window-lifecycle.ts)
- [src/preload/api/window-ui/ui-bridge-terminal-and-session-tabs.ts](src/preload/api/window-ui/ui-bridge-terminal-and-session-tabs.ts)
- [src/preload/api/window-ui/ui-command-event-api.ts](src/preload/api/window-ui/ui-command-event-api.ts)
- [src/renderer/src/components/LinearIssueMarkdownToolbar.tsx](src/renderer/src/components/LinearIssueMarkdownToolbar.tsx)
- [src/renderer/src/components/browser-pane/agent-cursor/browser-agent-activity-state.ts](src/renderer/src/components/browser-pane/agent-cursor/browser-agent-activity-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-elements.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-elements.ts)
- [src/renderer/src/components/native-chat/tools/runs/NativeChatBrowserPageButton.tsx](src/renderer/src/components/native-chat/tools/runs/NativeChatBrowserPageButton.tsx)
- [src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-lifecycle-effects.ts](src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-lifecycle-effects.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/use-keyboard.ts](src/renderer/src/components/sidebar/worktree-list/navigation/use-keyboard.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/use-selection.ts](src/renderer/src/components/sidebar/worktree-list/navigation/use-selection.ts)
- [src/renderer/src/components/tab-bar/open-tab-selection-routing.ts](src/renderer/src/components/tab-bar/open-tab-selection-routing.ts)
- [src/renderer/src/components/terminal-pane/mounting/terminal-pane-mount-events.ts](src/renderer/src/components/terminal-pane/mounting/terminal-pane-mount-events.ts)
- [src/renderer/src/constants/terminal.ts](src/renderer/src/constants/terminal.ts)
- [src/renderer/src/hooks/ipc-events/app-lifetime-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/app-lifetime-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/browser-state-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/browser-state-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/linear-linked-issue-refresh-targets.ts](src/renderer/src/hooks/ipc-events/linear-linked-issue-refresh-targets.ts)
- [src/renderer/src/hooks/ipc-events/terminal-presentation-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-presentation-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/terminal-tab-mount-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-tab-mount-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/terminal-ui-routing-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-ui-routing-ipc-bridge.ts)
- [src/renderer/src/hooks/use-list-multi-selection.ts](src/renderer/src/hooks/use-list-multi-selection.ts)
- [src/renderer/src/lib/browser/palette/open-client-hosted-link-beside-page.ts](src/renderer/src/lib/browser/palette/open-client-hosted-link-beside-page.ts)
- [src/renderer/src/lib/text-input/focus/editable-focus-preservation.ts](src/renderer/src/lib/text-input/focus/editable-focus-preservation.ts)
- [src/renderer/src/lib/workspace/search/tabs/workspace-tab-palette-activation.ts](src/renderer/src/lib/workspace/search/tabs/workspace-tab-palette-activation.ts)
- [src/renderer/src/lib/workspace/tabs/activate-tab-and-focus-pane.ts](src/renderer/src/lib/workspace/tabs/activate-tab-and-focus-pane.ts)
- [src/renderer/src/runtime/browser/creation/web-runtime-browser-creation.ts](src/renderer/src/runtime/browser/creation/web-runtime-browser-creation.ts)
- [src/renderer/src/store/github/refresh/refresh-sweep-actions.ts](src/renderer/src/store/github/refresh/refresh-sweep-actions.ts)
- [src/shared/browser/client-hosting/browser-client-automation-protocol.ts](src/shared/browser/client-hosting/browser-client-automation-protocol.ts)
- [tests/e2e/sidebar-click-terminal-focus.spec.ts](tests/e2e/sidebar-click-terminal-focus.spec.ts)
- [tests/e2e/worktree-delete-shortcut.spec.ts](tests/e2e/worktree-delete-shortcut.spec.ts)

</details>



The **Main Process** is the backbone of the Orca application. It is responsible for managing the application lifecycle, orchestrating window creation, hosting core services (Git, GitHub, PTY, SSH, and AI Runtime), and persisting user data to disk. It acts as the privileged layer that interacts with the operating system, exposing secure APIs to the renderer process via a structured IPC bridge.

## Application Lifecycle & Startup

The entry point for the main process is `src/main/index.ts` [src/main/index.ts:1-1](). Upon startup, it performs critical environment configuration and initializes various components through sequential readiness gates.

The application follows a standard Electron lifecycle:
1.  **Preflight**: `runMainProcessPreflight` is executed to handle single-instance locks and initial command-line arguments [src/main/index.ts:90-93]().
2.  **IPC Handler Registration**: `registerMainProcessIpcHandlers` sets up communication channels between the main and renderer processes [src/main/index.ts:120-120]().
3.  **Ready**: Once the Electron `app` is ready, `initializeMainProcessReady` opens the main window and initializes ready runtime services like `initializeReadyRuntimeServices()` in `src/main/startup/main-process-ready-runtime.ts` [src/main/startup/main-process-ready-runtime.ts:60-64]().
4.  **Deep Links & File Handling**: The main process registers handlers for `open-url` (for skill share deep links) and `open-file` (for OS-opened markdown files) [src/main/index.ts:97-115]().
5.  **Shutdown**: `installMainProcessQuitHandlers` ensures proper cleanup when the application exits [src/main/index.ts:123-123]().

### Main Process Entity Map

The following diagram maps high-level startup and runtime responsibilities to specific code entities in the main process.

```mermaid
graph TD
    subgraph "Lifecycle Space"
        Entry["src/main/index.ts"] --> Preflight["runMainProcessPreflight"]
        Entry --> IpcBootstrap["registerMainProcessIpcHandlers"]
        Entry --> Ready["initializeMainProcessReady"]
    end

    subgraph "Runtime Initialization Space"
        Ready --> ReadyRuntime["initializeReadyRuntimeServices"]
        ReadyRuntime --> RuntimeService["OrcaRuntimeService"]
        ReadyRuntime --> AccountServices["initializeMainProcessAccountServices"]
        ReadyRuntime --> PluginStartup["initializeMainProcessPlugins"]
        ReadyRuntime --> Automations["initializeMainProcessAutomations"]
    end

    classDef fileNode stroke-dasharray: 5 5
    classDef classNode font-weight:bold

    Preflight:::fileNode IpcBootstrap:::fileNode Ready:::fileNode ReadyRuntime:::fileNode RuntimeService:::classNode AccountServices:::fileNode PluginStartup:::fileNode Automations:::fileNode
```
Sources: [src/main/index.ts:1-174](), [src/main/startup/main-process-ready-runtime.ts:60-76]()

## Window Management & Runtime Interop

Window creation and service attachment are coordinated across startup controllers and window modules. The primary window controller opens the main `BrowserWindow` [src/main/index.ts:31-33](), while Orca-specific logic and IPC services are injected via `attachMainWindowServices` [src/main/window/attach-main-window-services.ts:50-72]().

Key window responsibilities include:
*   **Window Creation**: `createMainWindow` [src/main/window/createMainWindow.ts:60-63]() initializes the `BrowserWindow` with specific dimensions, styling, and `webPreferences` such as sandboxing and preload scripts [src/main/window/createMainWindow.ts:134-143]().
*   **Runtime Window Lifecycle**: `registerRuntimeWindowLifecycle` attaches window references and configures notification senders to push state updates like `worktrees:changed` directly to the renderer [src/main/window/runtime-window-lifecycle.ts:26-47]().
*   **Security & Permissions**: Configures permission request handlers for media access (camera/microphone) and pointer lock, essential for the integrated browser and AI features [src/main/window/attach-main-window-services.ts:132-143]().

Sources: [src/main/window/runtime-window-lifecycle.ts:26-47](), [src/main/window/createMainWindow.ts:60-145](), [src/main/window/attach-main-window-services.ts:50-143]()

## IPC Handler Registration & Dispatch

Orca uses a tiered registration system for IPC handlers to separate global services from window-specific services. Global registration is coordinated via `registerMainProcessIpcHandlers` [src/main/index.ts:122-122](), whereas complex remote procedure calls are processed through `RpcDispatcher` [src/main/runtime/rpc/dispatcher.ts:52-65]().

### RPC Dispatch Architecture

The following diagram bridges natural language request handling to the `RpcDispatcher` and method registry codebase entities.

```mermaid
graph TD
    subgraph "Transport & Request Layer"
        ClientReq["RpcRequest"] --> Dispatcher["RpcDispatcher.dispatch"]
        Dispatcher --> Admit["admitRpcRequest"]
    end

    subgraph "Execution & Streaming Space"
        Admit --> CheckFeature["rpcMethodFeatureWait"]
        CheckFeature --> UnaryInvoke["invokeUnary"]
        Dispatcher --> Streaming["dispatchStreamingObjects"]
        Streaming --> StreamEmitter["createDispatcherStreamingFeatureEmitter"]
    end

    classDef classNode font-weight:bold

    Dispatcher:::classNode Admit:::classNode Streaming:::classNode UnaryInvoke:::classNode
```
Sources: [src/main/runtime/rpc/dispatcher.ts:52-180](), [src/main/runtime/rpc/core.ts:87-102]()

## Core Subsystems

The main process hosts several critical subsystems that provide foundational functionality for the Orca desktop application. Each subsystem is detailed in its respective child page:

- **[IPC API Reference](#2.1)** — Reference for all IPC channels exposed via preload `contextBridge` and the `window.api` surface [src/preload/api-types.ts:69-153]().
- **[Persistence Layer](#2.2)** — `Store` class managing `orca-data.json`, schema migrations, atomic writes, and debounced saves [src/main/persistence.ts:1-6]().
- **[Git & GitHub Integration](#2.3)** — Main-process Git utilities, repository detection, worktree CRUD operations, and the `orca.yaml` hooks system [src/shared/constants.ts:142-152]().
- **[Auto-Updater](#2.4)** — `electron-updater` integration handling update checks, background downloads, and quit-and-install flows [src/main/window/attach-main-window-services.ts:39-39]().
- **[SSH & Remote Connections](#2.5)** — SSH subsystem managing connection lifecycles, provider dispatch for FS, Git, and PTY over remote connections [src/main/ipc/ssh.ts]().
- **[CLI & Runtime RPC](#2.6)** — The `orca` CLI tool and `RuntimeClient`/`RuntimeRpcServer` transport facilitating remote and paired client agent RPC usage [src/main/window/attach-main-window-services.ts:50-53]().
- **[Automations & Orchestration](#2.7)** — `AutomationService` managing scheduled or triggered headless workspaces and multi-agent DAG dispatch [src/main/window/attach-main-window-services.ts:50-70]().
- **[Daemon, Relay, and Provider Abstractions](#2.8)** — Out-of-process daemon/relay model for PTY, FS, and Git providers supporting local, SSH, and remote-runtime selection [src/main/ipc/pty-management.ts]().
- **[Plugin System](#2.9)** — Plugin manifests, capability gates, sandboxed worker/panel execution, marketplace installation, and event bus routing [src/main/window/attach-main-window-services.ts:1-100]().
- **[WSL & Windows Host Integration](#2.10)** — Windows-specific subsystems including WSL distro discovery, guest agent relay transport, move/storage dispositions, and ConPTY handling.

Sources: [src/preload/api-types.ts:69-153](), [src/main/persistence.ts:1-6](), [src/main/window/attach-main-window-services.ts:39-70]()

---

# Page: IPC API Reference

# IPC API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/external-editors/default-app-location-open.ts](src/main/external-editors/default-app-location-open.ts)
- [src/main/github/client/lookup/rest-stack-metadata-validation.ts](src/main/github/client/lookup/rest-stack-metadata-validation.ts)
- [src/main/ipc/repos/repo-folder-picker-handlers.ts](src/main/ipc/repos/repo-folder-picker-handlers.ts)
- [src/main/ipc/shell.test.ts](src/main/ipc/shell.test.ts)
- [src/main/ipc/shell.ts](src/main/ipc/shell.ts)
- [src/main/ipc/single-flight-open-dialog.ts](src/main/ipc/single-flight-open-dialog.ts)
- [src/main/runtime/orca-runtime.ts](src/main/runtime/orca-runtime.ts)
- [src/main/runtime/sidebar-inputs/sidebar-inputs-feed-domains.ts](src/main/runtime/sidebar-inputs/sidebar-inputs-feed-domains.ts)
- [src/main/wsl/discovery/wsl-distro-holder-record.ts](src/main/wsl/discovery/wsl-distro-holder-record.ts)
- [src/preload/api/terminal/shell-api.ts](src/preload/api/terminal/shell-api.ts)
- [src/preload/api/terminal/shell-bridge.ts](src/preload/api/terminal/shell-bridge.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts](src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts)
- [src/renderer/src/components/terminal-pane/links/terminal-link-click-fallback.test.ts](src/renderer/src/components/terminal-pane/links/terminal-link-click-fallback.test.ts)
- [src/renderer/src/web/preload-api/web-shell-api.ts](src/renderer/src/web/preload-api/web-shell-api.ts)
- [src/shared/rpc-contract/rpc-params-catalog.generated.ts](src/shared/rpc-contract/rpc-params-catalog.generated.ts)
- [src/shared/shell/opening/shell-open-types.ts](src/shared/shell/opening/shell-open-types.ts)

</details>



The IPC (Inter-Process Communication) API serves as the primary conduit enabling secure communication between Electron's **Main Process** (running with Node.js privileges) and the **Renderer Process** (presenting the React user interface). This communication is structured via a `contextBridge` implementation in `[src/preload/index.ts:1-3]`, exposing a curated `window.api` object conforming to the `PreloadApi` specification in `[src/preload/api-types.ts:73-165]`. This design enforces process isolation, prevents runtime type drift, and centralizes IPC contracts.

Sources: `[src/preload/index.ts:1-3]`, `[src/preload/api-types.ts:73-165]`

---

## 1. Architecture Overview

Orca coordinates IPC through standard Electron patterns:
- `ipcRenderer.invoke`: Handles asynchronous request/response channels from Renderer to Main (`[src/preload/index.ts:90-97]()`).
- `ipcRenderer.send`: Manages fire-and-forget event transmissions without immediate response requirements.

The preload script acts as an explicit gatekeeper defining the `window.api` surface. Corresponding main process handlers register under matching channel identifiers to process domain-specific logic.

### Data Flow: External Editor Opening

Below is the sequence diagram illustrating how a renderer action (`window.api.shell.openInExternalEditor`) bridges to the main-process handler `registerShellHandlers` in `[src/main/ipc/shell.ts:153-176]()`.

```mermaid
sequenceDiagram
    participant RendererUI as "TerminalFileOpenRouting[src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts]"
    participant PreloadBridge as "PreloadApi[src/preload/api-types.ts]"
    participant MainHandler as "registerShellHandlers[src/main/ipc/shell.ts]"
    participant EditorLauncher as "launchExternalEditor[src/main/external-editors/default-app-location-open.ts]"

    Note over RendererUI: User clicks external link/file
    RendererUI->>PreloadBridge: window.api.shell.openInExternalEditor(request)
    PreloadBridge->>MainHandler: ipcRenderer.invoke("shell:openInExternalEditor", request)
    Note over MainHandler: openInExternalEditor resolves command spec
    MainHandler->>EditorLauncher: launchExternalEditor(remoteLaunch.launchSpec)
    EditorLauncher-->>MainHandler: Returns execution status
    MainHandler-->>PreloadBridge: Resolves ShellOpenExternalEditorResult
    PreloadBridge-->>RendererUI: Returns result to renderer
```
*Figure 1: Shell open and external editor IPC flow connecting UI requests to main process handlers.*

Sources: `[src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts:64-156]`, `[src/preload/api-types.ts:73-165]`, `[src/main/ipc/shell.ts:153-176]`

---

## 2. IPC `window.api` Namespace Reference

The `window.api` object partitions operations into domain-specific namespaces. Each namespace corresponds to a distinct subsystem:

| Namespace | Key Methods / Properties | Description |
| --- | --- | --- |
| `repos` | `list()`, `add(args)`, `remove(args)` | Repository registration and management (`[src/preload/api-types.ts:78-80]()`). |
| `worktrees` | `create(args)`, `remove(args)`, `updateMeta(args)` | Git worktree creation, lineage management, and catalog scanning (`[src/preload/api-types.ts:83-83]()`). |
| `pty` | `spawn()`, `write()`, `resize()`, `onData()` | Pseudoterminal session orchestration and data streaming (`[src/preload/api-types.ts:87-87]()`). |
| `shell` | `openPath()`, `openInExternalEditor()`, `openUrl()` | Local and remote file operations, external editors, and default app integration (`[src/preload/api-types.ts:110-120]()`). |
| `automations` | `create()`, `list()`, `update()` | Headless workspace automation control (`[src/preload/api-types.ts:157-163]()`). |

Sources: `[src/preload/api-types.ts:78-163]`

---

## 3. PTY Subsystem Architecture & Dispatch

Terminal management relies on streaming IPC events and request routing managed by `OrcaRuntimeService` (`[src/main/runtime/orca-runtime.ts:32-93]()`).

```mermaid
graph TD
    subgraph Renderer_Process
        TerminalUI["TerminalPane.tsx"]
        TerminalUI -->|pty.write| WinApiPty["window.api.pty"]
    end

    subgraph Preload_Script
        WinApiPty -->|ipcRenderer.invoke| PtyBridge["PreloadApi[src/preload/api-types.ts]"]
    end

    subgraph Main_Process
        PtyBridge -->|dispatch| OrcaRuntime["OrcaRuntimeService[src/main/runtime/orca-runtime.ts]"]
        OrcaRuntime -->|spawn/read| PtyProvider["IPtyProvider (Local/SSH/WSL)"]
        PtyProvider -->|stdout/stderr| PtyBridge
        PtyBridge -->|ipcRenderer.send| WinApiPty
    end
```
*Figure 2: PTY subsystem routing and execution architecture connecting renderer terminal actions to underlying runtime host providers.*

Sources: `[src/preload/api-types.ts:87-87]`, `[src/main/runtime/orca-runtime.ts:32-93]`

---

## 4. Shell and File Operations IPC Implementation

Main-process handlers for file and shell operations enforce safety checks, validation, and single-flight execution constraints.

- **Single-Flight Dialogs:** File pickers such as `repos:pickFolder` and `repos:pickDirectory` utilize `showSingleFlightOpenDialog` in `[src/main/ipc/single-flight-open-dialog.ts:12-27]` to prevent overlapping native dialog prompts.
- **Shell Handler Registration:** `registerShellHandlers` in `[src/main/ipc/shell.ts:153-176]` registers IPC routes for `shell:openPath`, `shell:openInFileManager`, `shell:openInExternalEditor`, and `shell:openUrl`, validating path absolute-ness and host permissions.

Sources: `[src/main/ipc/single-flight-open-dialog.ts:12-27]`, `[src/main/ipc/shell.ts:153-176]`, `[src/main/ipc/repos/repo-folder-picker-handlers.ts:5-46]`

---

## 5. Security & Validation Practices

Orca maintains stringent security boundaries across all IPC endpoints:
1. **Context Isolation:** Node.js integration is disabled in renderer web preferences; communication passes exclusively via `contextBridge` (`[src/preload/index.ts:1-3]()`).
2. **Type Safety & Zod Contracts:** RPC parameters and dynamic request shapes are validated against generated Zod schemas in `[src/shared/rpc-contract/rpc-params-catalog.generated.ts:1-20]()`.
3. **Execution Gating:** Filesystem targets and terminal actions undergo validation via helper modules (`[src/main/ipc/shell.ts:33-38]()`) to prevent unauthorized path traversal or remote host execution.

Sources: `[src/preload/index.ts:1-3]`, `[src/shared/rpc-contract/rpc-params-catalog.generated.ts:1-20]`, `[src/main/ipc/shell.ts:33-38]`

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/main-layout-writer-baseline.txt](config/main-layout-writer-baseline.txt)
- [config/renderer-layout-writer-baseline.txt](config/renderer-layout-writer-baseline.txt)
- [config/ts-nocheck-baseline.txt](config/ts-nocheck-baseline.txt)
- [config/workspace-record-read-baseline.txt](config/workspace-record-read-baseline.txt)
- [src/main/ipc/worktrees/listing/authoritative-local-worktree-metadata-pruning.ts](src/main/ipc/worktrees/listing/authoritative-local-worktree-metadata-pruning.ts)
- [src/main/orca-profiles/project-transfer/profile-project-session-field-disposition.ts](src/main/orca-profiles/project-transfer/profile-project-session-field-disposition.ts)
- [src/main/orca-profiles/project-transfer/profile-project-session-state.ts](src/main/orca-profiles/project-transfer/profile-project-session-state.ts)
- [src/main/persistence/loading-store/workspace-sessions/session-host-partitions.ts](src/main/persistence/loading-store/workspace-sessions/session-host-partitions.ts)
- [src/main/persistence/restoring-sessions/session-owner-fields.ts](src/main/persistence/restoring-sessions/session-owner-fields.ts)
- [src/main/persistence/restoring-sessions/session-owner-removal.test.ts](src/main/persistence/restoring-sessions/session-owner-removal.test.ts)
- [src/main/persistence/restoring-sessions/session-owner-removal.ts](src/main/persistence/restoring-sessions/session-owner-removal.ts)
- [src/main/persistence/tracking-repos/missing-local-worktree-metadata-pruning.test.ts](src/main/persistence/tracking-repos/missing-local-worktree-metadata-pruning.test.ts)
- [src/main/persistence/tracking-repos/missing-local-worktree-metadata-pruning.ts](src/main/persistence/tracking-repos/missing-local-worktree-metadata-pruning.ts)
- [src/main/runtime/workspaces/session-hosts/get-runtime-id.ts](src/main/runtime/workspaces/session-hosts/get-runtime-id.ts)
- [src/renderer/src/hooks/worktree-head-identity-apply.ts](src/renderer/src/hooks/worktree-head-identity-apply.ts)
- [src/renderer/src/store/slices/worktrees/listing/detected-worktree-host-merge.ts](src/renderer/src/store/slices/worktrees/listing/detected-worktree-host-merge.ts)
- [src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts](src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts)
- [src/renderer/src/store/slices/worktrees/listing/worktree-listing-branch-switch.ts](src/renderer/src/store/slices/worktrees/listing/worktree-listing-branch-switch.ts)
- [src/renderer/src/store/slices/worktrees/metadata/detached-hosted-review-owners.ts](src/renderer/src/store/slices/worktrees/metadata/detached-hosted-review-owners.ts)
- [src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-mutation.ts](src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-mutation.ts)
- [src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-update-encoding.ts](src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-update-encoding.ts)
- [src/renderer/src/store/slices/worktrees/metadata/update-worktree-meta.ts](src/renderer/src/store/slices/worktrees/metadata/update-worktree-meta.ts)
- [src/renderer/src/store/slices/worktrees/metadata/workspace-attachment-review-selection.ts](src/renderer/src/store/slices/worktrees/metadata/workspace-attachment-review-selection.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-copy-review-clear.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-copy-review-clear.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-git-identity-update.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-git-identity-update.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-meta-persist.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-meta-persist.ts)
- [src/renderer/src/store/terminals/hydration/startup-fallback-slept-worktree.test.ts](src/renderer/src/store/terminals/hydration/startup-fallback-slept-worktree.test.ts)
- [src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts](src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts)
- [src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts](src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts)

</details>



The persistence layer in Orca manages application state on disk. It centers around a single JSON file, `orca-data.json`, which stores repository configurations, worktree metadata, user preferences, and session states. The system ensures high reliability through an atomic write strategy, debounced saves to minimize I/O overhead, structured initialization, robust session restoration, and strict catalog read/write boundaries governed by architectural ratchets.

Sources: [src/main/persistence.ts:1-6](), [src/shared/constants.ts:37-37]()

---

## The Store Class & Atomic Writes

The `Store` class in the main process serves as the central authority for data persistence [src/main/persistence.ts:1-1](). It manages the lifecycle of the application state, including loading from disk, providing accessors for data slices, and scheduling updates. Layout writes and workspace state updates are constrained by strict baselines to prevent uncontrolled mutations [config/main-layout-writer-baseline.txt:1-78]().

### Implementation and Data Flow

The `Store` initializes by loading the data file from the Electron `userData` path, handled by `getCanonicalUserDataPath()` and `initDataPath()` [src/main/persistence.ts:3-4]().

**Key Responsibilities:**
- **State Management**: Holds the `PersistedState` object in memory for synchronous reads.
- **Debounced Writing**: Batches updates via a timer to prevent excessive disk writes.
- **Hydration**: Enriches raw persisted data with runtime-calculated values.
- **PTY Source Binding**: Manages expectations for PTY sources during session restoration [src/main/persistence.ts:1-1]().

### Atomic Write Strategy

To prevent corruption during crashes, the `Store` uses an atomic write-then-rename flow:
1. **Write to Temporary**: Data serializes to a unique temporary file.
2. **Generation Check**: Validates the write generation before finalizing.
3. **Rename**: Replaces the target `orca-data.json` via a transactional file rename.
4. **Flush**: Executes a synchronous write during application shutdown.

Title: "Persistence Data Flow"
```mermaid
graph TD
    subgraph "Renderer Process"
        Z["usePersistedUIWriter"] -- "window.api.session.set()" --> IPC["IPCHandler"]
    end

    subgraph "Main Process"
        IPC -- "store.setWorkspaceSession()" --> S["Store.state"]
        S -- "this.scheduleSave()" --> T["writeTimer"]
        T -- "OnExpiry" --> W["writeToDiskAsync()"]
        W -- "fs.writeFile()" --> TMP[".tmpFile"]
        TMP -- "fs.rename()" --> D[("orca-data.json")]
        D -- "this.load()" --> S
    end
    
    style D stroke-width:2px
```
Sources: [src/main/persistence.ts:1-6](), [src/shared/constants.ts:37-37](), [config/main-layout-writer-baseline.txt:1-78]()

---

## Data Schema & Versioning

The persistence layer relies on a strictly typed schema shared between the main and renderer processes.

### Schema Versioning
The `SCHEMA_VERSION` constant tracks the data structure version [src/shared/constants.ts:37-37](). The system uses version `1`, deep-merging loaded data with defaults from `getDefaultPersistedState()` [src/shared/constants.ts:154-168]().

### Core Entities

| Entity | Type | Description |
| :--- | :--- | :--- |
| **GlobalSettings** | `GlobalSettings` | App-wide preferences (themes, fonts, workspace directories) [src/shared/constants.ts:1-1]() |
| **PersistedState** | `PersistedState` | Root object containing all persistent data [src/shared/constants.ts:3-3]() |
| **WorktreeMeta** | `WorktreeMeta` | User metadata for worktrees (comments, linked PRs) |
| **WorkspaceSessionState** | `WorkspaceSessionState` | Current UI session state (active tabs, layouts) [src/shared/constants.ts:6-6]() |

Title: "Code Entity Relationship"
```mermaid
classDiagram
    class PersistedState {
        +number schemaVersion
        +GlobalSettings settings
        +Record~string, WorktreeMeta~ worktreeMeta
        +WorkspaceSessionState workspaceSession
    }

    class WorktreeMeta {
        +string displayName
        +string comment
        +boolean isArchived
    }

    class WorkspaceSessionState {
        +string activeWorktreeId
        +Record tabsByWorktree
        +Record terminalLayoutsByTabId
    }

    class GlobalSettings {
        +string workspaceDir
        +string appFontFamily
        +number editorAutoSaveDelayMs
    }

    PersistedState *-- WorktreeMeta : "indexes by worktreeId"
    PersistedState *-- WorkspaceSessionState : "hydrates on startup"
    PersistedState *-- GlobalSettings : "application preferences"
```
Sources: [src/shared/constants.ts:1-168]()

---

## Schema Migration and Normalization

Orca performs deep merges with default state generators during startup to handle missing or legacy fields.

### Normalization Logic
- **UI Selection**: Normalized to prevent invalid tab references [src/main/persistence.ts:7-7]().
- **Onboarding State**: Sanitized for flow versioning [src/main/persistence.ts:8-8]().
- **Worktree Properties**: Card properties normalized using default generators [src/shared/constants.ts:11-35]().

Title: "Store Initialization Sequence"
```mermaid
sequenceDiagram
    participant H as useAppStartupHydration
    participant S as Store
    participant FS as Filesystem
    participant C as Constants

    H->>S: window.api.session.get()
    S->>S: load()
    S->>FS: readFileSync()
    alt File Exists
        FS-->>S: Raw JSON String
        S->>S: JSON.parse()
        S->>C: getDefaultSettings()
        S->>S: Deep Merge (Defaults + Parsed)
    else File Missing
        S->>C: getDefaultSettings()
        S->>S: Use Defaults
    end
    S-->>H: Hydrated State
```
Sources: [src/main/persistence.ts:1-6](), [src/shared/constants.ts:110-168]()

---

## Session Restore and Workspace Record Reads

When the application boots or switches workspaces, persisted workspace sessions are rehydrated and reconciled against live local repositories and remote execution hosts.

### Session Hydration and Fallback
Session rehydration is driven by `hydrateWorkspaceSession` in the renderer store [src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts:33-146](). When an active worktree is missing or marked as sleeping upon restart, `pickFallbackActiveWorktree` selects the most recently visited awake workspace or the primary repo worktree [src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts:7-36]().

### Session Owner Pruning
When worktrees or repositories are deleted or pruned, cleanup routines such as `removeWorkspaceSessionOwner` and `deleteOwnerKeyedSessionFields` systematically purge associated tabs, open file records, terminal layouts, and browser workspaces from the `WorkspaceSessionState` [src/main/persistence/restoring-sessions/session-owner-removal.ts:124-143](), [src/main/persistence/restoring-sessions/session-owner-fields.ts:42-111]().

### Workspace Record Read Ratchets
Direct reads of core workspace collections (`worktreesByRepo`, `folderWorkspaces`, `detectedWorktreesByRepo`) outside designated catalog selectors are guarded by strict test ratchets to ensure state encapsulation and prevent silent fallbacks [config/workspace-record-read-baseline.txt:1-6]().

Title: "Session Restoration & Fallback Pipeline"
```mermaid
graph TD
    subgraph "Main Process"
        Store["Store.getWorkspaceSession()"] --> IPC["IPC Bridge"]
    end
    
    subgraph "Renderer Process"
        IPC --> Hydration["hydrateWorkspaceSession()"]
        Hydration --> RowPlan["buildWorkspaceTerminalRowPlan()"]
        RowPlan --> FallbackCheck{{"Active Worktree Valid?"}}
        FallbackCheck -- "No" --> PickFallback["pickFallbackActiveWorktree()"]
        FallbackCheck -- "Yes" --> Activate["Set Active Worktree & Tabs"]
        PickFallback --> Activate
    end

    style Hydration stroke-width:2px
```
Sources: [src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts:33-146](), [src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts:7-36](), [src/main/persistence/restoring-sessions/session-owner-removal.ts:124-143](), [config/workspace-record-read-baseline.txt:1-6]()

---

## Runtime Home & Account Persistence

In addition to `orca-data.json`, Orca manages isolated state for AI agent runtimes:
- **Managed Homes**: `CodexAccountService` organizes isolated home directories per account [src/main/codex-accounts/service.ts:80-145]().
- **Runtime Sync**: Mirrors active account configurations into PTY execution environments.

Sources: [src/main/codex-accounts/service.ts:80-145](), [src/main/codex-accounts/service.test.ts:38-75]()

---

# Page: Git & GitHub Integration

# Git & GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/git/command-runner/git-exec-file.ts](src/main/git/command-runner/git-exec-file.ts)
- [src/main/git/command-runner/git-exec-options.ts](src/main/git/command-runner/git-exec-options.ts)
- [src/main/git/command-runner/host-routing/wsl-path-translation.ts](src/main/git/command-runner/host-routing/wsl-path-translation.ts)
- [src/main/git/worktrees/creation/worktree-add-local-base-refresh.test.ts](src/main/git/worktrees/creation/worktree-add-local-base-refresh.test.ts)
- [src/main/git/worktrees/creation/worktree-add.ts](src/main/git/worktrees/creation/worktree-add.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh-contention.test.ts](src/main/git/worktrees/creation/worktree-base-refresh-contention.test.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh-lock-real-git.test.ts](src/main/git/worktrees/creation/worktree-base-refresh-lock-real-git.test.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh.ts](src/main/git/worktrees/creation/worktree-base-refresh.ts)
- [src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts](src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts)
- [src/main/git/worktrees/creation/worktree-sparse-add.ts](src/main/git/worktrees/creation/worktree-sparse-add.ts)
- [src/main/github/client/lookup/branch-lookup-resolution.ts](src/main/github/client/lookup/branch-lookup-resolution.ts)
- [src/main/github/client/lookup/branch-review-heads-real-git.test.ts](src/main/github/client/lookup/branch-review-heads-real-git.test.ts)
- [src/main/github/client/lookup/branch-review-heads.ts](src/main/github/client/lookup/branch-review-heads.ts)
- [src/main/github/client/lookup/client-configured-push-head.test.ts](src/main/github/client/lookup/client-configured-push-head.test.ts)
- [src/main/github/client/lookup/implicit-default-branch-pr.ts](src/main/github/client/lookup/implicit-default-branch-pr.ts)
- [src/main/github/client/lookup/pr-branch-lookup.ts](src/main/github/client/lookup/pr-branch-lookup.ts)
- [src/main/github/client/lookup/pr-number-lookup.ts](src/main/github/client/lookup/pr-number-lookup.ts)
- [src/main/github/client/lookup/pull-request-lookup-data.ts](src/main/github/client/lookup/pull-request-lookup-data.ts)
- [src/main/github/client/lookup/pull-request-sidebar-query.test.ts](src/main/github/client/lookup/pull-request-sidebar-query.test.ts)
- [src/main/github/client/lookup/pull-request-sidebar-query.ts](src/main/github/client/lookup/pull-request-sidebar-query.ts)
- [src/main/github/pull-requests/refresh/merged-pr-commit-membership.ts](src/main/github/pull-requests/refresh/merged-pr-commit-membership.ts)
- [src/main/github/pull-requests/refresh/merged-pr-head-membership.ts](src/main/github/pull-requests/refresh/merged-pr-head-membership.ts)
- [src/main/github/repositories/github-api-repository-remote-probe.ts](src/main/github/repositories/github-api-repository-remote-probe.ts)
- [src/main/github/repositories/github-enterprise-repository.ts](src/main/github/repositories/github-enterprise-repository.ts)
- [src/main/source-control/repo-default-branch.ts](src/main/source-control/repo-default-branch.ts)
- [src/shared/worktree/base-refs/local-base-branch-fast-forward-real-git.test.ts](src/shared/worktree/base-refs/local-base-branch-fast-forward-real-git.test.ts)

</details>



Orca provides a deep integration with Git and GitHub, centered around the management of multiple worktrees, high-performance status scanning, concurrency-limited GitHub CLI (`gh`) execution, repository default branch resolution, and structured PR lookups. The system combines low-level Git CLI utilities with robust cross-platform runner abstractions.

Sources: [src/main/git/command-runner/git-exec-file.ts:37-45](), [src/main/git/command-runner/git-exec-options.ts:6-39]()

---

## Git Infrastructure & Command Runner

The Git integration is structured around centralized command execution utilities located in `src/main/git/command-runner/git-exec-file.ts` [src/main/git/command-runner/git-exec-file.ts:37-41]() and configured via `src/main/git/command-runner/git-exec-options.ts` [src/main/git/command-runner/git-exec-options.ts:6-39]().

### Centralized Command Runner and WSL Support
All subprocess execution for `git` is channeled through `gitExecFileAsyncUnlocked`, which applies instrumentation spans (`withGitSpan`), environment preparations, Windows-host environment adaptations (`prepareWindowsHostGitEnvironment`), and subsystem admissions (`acquireGitAdmission`) [src/main/git/command-runner/git-exec-file.ts:37-80]().
- **Execution Options**: `GitExecOptions` structures parameters such as `cwd`, `encoding`, `timeout`, `env`, `signal`, `admissionTier`, and `admissionClass` [src/main/git/command-runner/git-exec-options.ts:6-39]().
- **Buffer & Stream Backstops**: `DEFAULT_GIT_MAX_BUFFER` limits process capture output to prevent V8 string overflows (`10 * 1024 * 1024` bytes) [src/main/git/command-runner/git-exec-options.ts:2-2](). Stream options support fine-grained stderr sizing and chunk handlers (`GitStreamOptions`) [src/main/git/command-runner/git-exec-options.ts:57-76]().

Sources: [src/main/git/command-runner/git-exec-file.ts:37-80](), [src/main/git/command-runner/git-exec-options.ts:2-39]()

### Repository and Worktree Management
Orca treats repositories as primary containers for worktrees. Worktree creation handles base context resolution, sparse checkouts, and finalization workflows:
- **Base Context Resolution**: `resolveWorktreeAddBaseContext` determines effective base references, manages pending local base ref refreshes asynchronously, and sets up update suggestions [src/main/git/worktrees/creation/worktree-add.ts:40-95]().
- **Sparse Worktrees**: `addSparseWorktree` initializes sparse cone checkouts (`sparse-checkout init --cone`), sets target directories, and guarantees safe transactional rollbacks if creation fails [src/main/git/worktrees/creation/worktree-sparse-add.ts:14-81]().
- **Preparation Finalization**: `performPreparedWorktreeFinalization` verifies preparation locks, validates target commits against prepared checkouts (`rev-parse`), resets heads if needed, and executes git worktree moves (`git worktree move -f -f`) [src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts:23-180]().
- **Local Base Refresh**: `refreshLocalBaseRefForWorktreeCreate` handles remote-tracking local base reference fast-forward operations with keyed runner coalescing [src/main/git/worktrees/creation/worktree-base-refresh.ts:70-98]().

### Worktree Creation Data Flow & Code Entities
The following diagram bridges natural language intent to code entities during worktree creation and finalization.

**Title: Worktree Creation and Finalization Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserCreatesWorktree"] --> B["ResolveBaseAndSparseDirectories"]
    end

    subgraph "CodeEntitySpace"
        B --> C["resolveWorktreeAddBaseContext"]
        C --> D["addSparseWorktree"]
        D --> E["performPreparedWorktreeFinalization"]
        E --> F["gitExecFileAsync"]
        F --> G["fast-forward or reset --hard"]
    end
```
Sources: [src/main/git/worktrees/creation/worktree-add.ts:40-95](), [src/main/git/worktrees/creation/worktree-sparse-add.ts:14-81](), [src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts:23-180]()

Sources: [src/main/git/worktrees/creation/worktree-add.ts:40-95](), [src/main/git/worktrees/creation/worktree-sparse-add.ts:14-81](), [src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts:23-180](), [src/main/git/worktrees/creation/worktree-base-refresh.ts:70-98]()

---

## GitHub CLI Client & API Lookups

GitHub pull request resolution, repo candidates, and branch matching are managed via specialized lookup modules under `src/main/github/client/lookup/`.

### Branch and PR Lookup Resolution
- **PR Branch Outcome**: `resolvePRForBranchOutcome` coordinates repository candidate resolution, exact PR number lookups, and branch name lookups [src/main/github/client/lookup/branch-lookup-resolution.ts:34-62]().
- **Implicit Default Branch Policy**: `createImplicitDefaultBranchPRPolicy` establishes acceptance rules, filters foreign same-named heads, and rejects hidden PRs [src/main/github/client/lookup/implicit-default-branch-pr.ts:34-70]().
- **Branch Lookup**: `lookupPRByBranchName` queries open and recent PRs using REST and fallback CLI lists (`getRestPRForBranch`, `getFallbackPRListForBranch`), applying exact hydration (`hydrateBranchLookupWithExactPR`) [src/main/github/client/lookup/pr-branch-lookup.ts:135-199]().
- **Number Lookup**: `getPRByNumber` reads shared sidebar queries or falls back to `gh pr view` and REST pull request endpoints (`getRestPRByNumber`), validating stack metadata and mapping status responses [src/main/github/client/lookup/pr-number-lookup.ts:32-191]().

### Default Branch and Remote Head Resolution
- **Repo Default Branch**: `getRepoDefaultBranchName` resolves the primary base reference via executor execution with short-lived memory caching and concurrency coalescing (`repoDefaultBranchCache`, `repoDefaultBranchInFlight`) [src/main/source-control/repo-default-branch.ts:79-108]().
- **Review Visibility**: `shouldHideNonOpenReviewOnDefaultBranch` ensures closed, merged, or locked reviews on default branches are filtered appropriately [src/main/source-control/repo-default-branch.ts:153-183]().

### GitHub Resolution Data Flow
This diagram maps natural language queries to the underlying GitHub client lookup functions.

**Title: GitHub Pull Request Lookup Resolution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["CheckPRForCurrentBranch"] --> I["FindRepositoryCandidates"]
    end

    subgraph "CodeEntitySpace"
        I --> J["resolvePRForBranchOutcome"]
        J --> K["lookupPRByBranchName"]
        K --> L["getRestPRForBranch"]
        K --> M["getPRByNumber"]
        M --> N["revalidateGitHubRestJson"]
    end
```
Sources: [src/main/github/client/lookup/branch-lookup-resolution.ts:34-62](), [src/main/github/client/lookup/pr-branch-lookup.ts:135-199](), [src/main/github/client/lookup/pr-number-lookup.ts:32-69](), [src/main/source-control/repo-default-branch.ts:79-108]()

Sources: [src/main/github/client/lookup/branch-lookup-resolution.ts:34-62](), [src/main/github/client/lookup/implicit-default-branch-pr.ts:34-70](), [src/main/github/client/lookup/pr-branch-lookup.ts:135-199](), [src/main/github/client/lookup/pr-number-lookup.ts:32-191](), [src/main/source-control/repo-default-branch.ts:79-183]()

---

## Hooks System (orca.yaml)

Orca supports a repository-specific hooks system configured via an `orca.yaml` file at the repository root.
- **Lifecycle Triggers**: Executes automated scripts upon worktree creation, validation, or clean-up.
- **Service Integration**: Managed by backend hook services and reflected in repository settings.

Sources: [orca.yaml:1-1]()

---

# Page: Auto-Updater

# Auto-Updater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-dependency-audit/action.yml](.github/actions/prepare-dependency-audit/action.yml)
- [.github/workflows/adhoc-mac-build.yml](.github/workflows/adhoc-mac-build.yml)
- [.github/workflows/daily-mac-build.yml](.github/workflows/daily-mac-build.yml)
- [.github/workflows/dependency-security.yml](.github/workflows/dependency-security.yml)
- [.github/workflows/dev-channel-win-build.yml](.github/workflows/dev-channel-win-build.yml)
- [.github/workflows/dev-channel-win-publish.yml](.github/workflows/dev-channel-win-publish.yml)
- [.github/workflows/hourly-mac-build.yml](.github/workflows/hourly-mac-build.yml)
- [.github/workflows/node-server-tests.yml](.github/workflows/node-server-tests.yml)
- [.github/workflows/release-cut.yml](.github/workflows/release-cut.yml)
- [.github/workflows/release-mac-build.yml](.github/workflows/release-mac-build.yml)
- [.github/workflows/ssh-hostile-hosts.yml](.github/workflows/ssh-hostile-hosts.yml)
- [.github/workflows/ssh-windows-hosts.yml](.github/workflows/ssh-windows-hosts.yml)
- [.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml](.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml)
- [.github/workflows/wsl-orcad-e2e.yml](.github/workflows/wsl-orcad-e2e.yml)
- [config/cargo-deny.toml](config/cargo-deny.toml)
- [config/dependency-security.md](config/dependency-security.md)
- [config/main-sync-fs-baseline.txt](config/main-sync-fs-baseline.txt)
- [config/main-sync-spawn-baseline.txt](config/main-sync-spawn-baseline.txt)
- [config/process-host-direct-import-baseline.txt](config/process-host-direct-import-baseline.txt)
- [config/recurring-timer-baseline.txt](config/recurring-timer-baseline.txt)
- [config/scripts/release/publication/create-draft-release.mjs](config/scripts/release/publication/create-draft-release.mjs)
- [config/scripts/release/publication/create-draft-release.test.mjs](config/scripts/release/publication/create-draft-release.test.mjs)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SessionLockProbe.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SessionLockProbe.swift)
- [src/cli/runtime/serve/supervision/serve-install-hold.ts](src/cli/runtime/serve/supervision/serve-install-hold.ts)
- [src/cli/workspaces/folder-workspace-removal-process.test.ts](src/cli/workspaces/folder-workspace-removal-process.test.ts)
- [src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs](src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs)
- [src/main/computer/macos-permissions/macos-computer-use-permission-status-gate.ts](src/main/computer/macos-permissions/macos-computer-use-permission-status-gate.ts)
- [src/main/computer/macos-permissions/macos-computer-use-permission-status.ts](src/main/computer/macos-permissions/macos-computer-use-permission-status.ts)
- [src/main/computer/macos-permissions/macos-computer-use-permissions.ts](src/main/computer/macos-permissions/macos-computer-use-permissions.ts)
- [src/main/emulator/android/android-command-runner.ts](src/main/emulator/android/android-command-runner.ts)
- [src/main/orcad/browser-providers/orcad-browser-install-park.ts](src/main/orcad/browser-providers/orcad-browser-install-park.ts)
- [src/main/orcad/browser-providers/orcad-browser-provider.test.ts](src/main/orcad/browser-providers/orcad-browser-provider.test.ts)
- [src/main/orcad/browser-providers/orcad-browser-provider.ts](src/main/orcad/browser-providers/orcad-browser-provider.ts)
- [src/main/runtime/repositories/runtime-project-group-controller-folder-unique-mutation.test.ts](src/main/runtime/repositories/runtime-project-group-controller-folder-unique-mutation.test.ts)
- [src/main/speech/model-download-catalog.ts](src/main/speech/model-download-catalog.ts)
- [src/main/speech/model-manager.ts](src/main/speech/model-manager.ts)
- [src/main/speech/speech-model-dir-swap.ts](src/main/speech/speech-model-dir-swap.ts)
- [src/main/speech/speech-model-download-cleanup.ts](src/main/speech/speech-model-download-cleanup.ts)
- [src/main/speech/speech-vad-model.ts](src/main/speech/speech-vad-model.ts)
- [src/main/startup/quit/main-process-quit.ts](src/main/startup/quit/main-process-quit.ts)
- [src/main/updater/lifecycle/serve-supervisor-install-park.ts](src/main/updater/lifecycle/serve-supervisor-install-park.ts)
- [src/main/updater/mac-install/updater-mac-install-preflight.ts](src/main/updater/mac-install/updater-mac-install-preflight.ts)
- [src/main/updater/mac-install/updater-mac-install.ts](src/main/updater/mac-install/updater-mac-install.ts)
- [src/renderer/src/store/folder-workspaces/folder-workspace-owner-routed-mutations.test.ts](src/renderer/src/store/folder-workspaces/folder-workspace-owner-routed-mutations.test.ts)
- [src/shared/remote-runtime/serve-supervisor/serve-bundle-coordination.ts](src/shared/remote-runtime/serve-supervisor/serve-bundle-coordination.ts)
- [src/shared/remote-runtime/serve-supervisor/serve-bundle-park.ts](src/shared/remote-runtime/serve-supervisor/serve-bundle-park.ts)

</details>



The Auto-Updater subsystem in Orca manages the application lifecycle regarding software updates, utilizing `electron-updater` for multi-platform delivery and integrating with native frameworks like macOS `Squirrel.Mac` to ensure reliable installations. It exposes a reactive state machine over IPC, synchronizing Main process updater events with the Renderer UI, supporting multi-channel release feeds, prerelease mining, and specialized Linux recovery.

Sources: [src/main/updater.ts:1-101](), [src/main/updater-events.ts:1-63]()

## Update State Machine

The updater's runtime behavior is governed by a state machine tracking the `UpdateStatus` type [`src/shared/update-status-types.ts`](). The Main process (`UpdaterSetup`) manages transitions and broadcasts state changes to the Renderer.

| State | Description | Code Symbol / Handler |
| :--- | :--- | :--- |
| `idle` | No update activity in progress. | `UpdaterSetup` default state |
| `checking` | Querying update feeds (GitHub Releases or Atom feeds). | `autoUpdater.on('checking-for-update')` [src/main/updater-events.ts:76-87]() |
| `available` | A new version is detected but not yet downloaded (includes changelog). | `autoUpdater.on('update-available')` [src/main/updater-events.ts:89-124]() |
| `downloading` | Update package is transferring (includes transfer progress percentage). | `autoUpdater.on('download-progress')` |
| `downloaded` | Update artifact is fully staged and ready for application install. | `autoUpdater.on('update-downloaded')` |
| `not-available` | Running build is confirmed up to date. | `autoUpdater.on('update-not-available')` |
| `error` | Check or download failure (includes error message and recovery metadata). | `autoUpdater.on('error')` |

### Implementation Details
- **Service Container**: All public API calls and event listeners are centralized in the `UpdaterSetup` class instantiated in `src/main/updater.ts` [src/main/updater.ts:18]().
- **Broadcast Mechanism**: The `sendStatus()` function pushes state changes via `webContents.send('updater:status', status)` to the renderer [src/main/updater-events.ts:56]().
- **Polling Intervals**: Automatic background checks fire every 24 hours (`AUTO_UPDATE_CHECK_INTERVAL_MS = 24 * 60 * 60 * 1000`), with hourly retries (`AUTO_UPDATE_RETRY_INTERVAL_MS = 60 * 60 * 1000`) upon transient failures [src/main/updater-events.ts:20-21]().

Sources: [src/main/updater.ts:17-28](), [src/main/updater-events.ts:20-87](), [src/shared/update-status-types.ts:1-6]()

## Process Architecture & Data Flow

The Auto-Updater bridges the Electron Main process and Renderer process through an IPC bridge registered via `registerUpdaterHandlers` [src/main/window/main-window-updater.ts:130-141]().

### Diagram: Updater Code Entity Mapping
The following diagram maps natural language system components to their precise code file paths and function symbols across the IPC boundary.

```mermaid
graph TD
    subgraph "MainProcess[Main Process Code Space]"
        US["UpdaterSetup\n(src/main/updater/updater-setup.ts)"]
        RAH["registerAutoUpdaterHandlers\n(src/main/updater-events.ts)"]
        MWU["registerUpdaterHandlers\n(src/main/window/main-window-updater.ts)"]
        AU["electron-updater.autoUpdater\n(electron-updater)"]
        FC["fetchChangelog\n(src/main/updater-changelog.ts)"]
    end

    subgraph "RendererProcess[Renderer Process Code Space]"
        ST["Zustand Store\n(src/renderer/src/store/index.ts)"]
        RCS["ReleaseChannelSection\n(src/renderer/src/components/settings/ReleaseChannelSection.tsx)"]
        UC["UpdateCard\n(src/renderer/src/components/UpdateCard.tsx)"]
    end

    MWU -- "ipcMain.handle('updater:check')" --> US
    MWU -- "ipcMain.handle('updater:listBuilds')" --> LBA["listAvailableReleaseBuilds\n(src/main/updater.ts:81)"]
    RCS -- "window.api.updater.listBuilds()" --> MWU
    UC -- "window.api.updater.quitAndInstall()" --> MWU
    US -- "invokes" --> AU
    AU --> RAH
    RAH -- "on update-available" --> FC
    FC --> US
    US -- "webContents.send('updater:status')" --> ST
    ST --> UC
```
Sources: [src/main/updater.ts:53-101](), [src/main/updater-events.ts:23-63](), [src/main/window/main-window-updater.ts:130-178](), [src/renderer/src/components/settings/ReleaseChannelSection.tsx:119-153]()

## Prerelease & Fallback Logic

Orca supports multiple release channels and fallback handling for network anomalies or feed gaps.

### Release Channels
Managed via `src/shared/release-channel.ts`, channels include `stable`, `rc`, `hourly`, `daily`, and `adhoc` [src/shared/release-channel.ts:3]().
- **Dedicated Repositories**: Dev channels (`hourly`, `daily`, `adhoc`) publish to dedicated GitHub repositories (`stablyai/orca-hourly`, `stablyai/orca-daily`, `stablyai/orca-adhoc`) to prevent evicting stable releases from the primary 10-entry atom feed [src/shared/release-channel.ts:24-27]() [src/main/updater-release-builds.test.ts:36-38]().
- **Manual Dev Install Gate**: On Windows, switching from a signed stable build to an unsigned dev build requires manual installation due to `electron-updater` Authenticode verification rules enforced by `requiresManualDevChannelInstall()` [src/shared/release-channel.ts:101-112]().

### Benign Failure Handling
When background update checks fail due to temporary network drops or publishing delays, `isBenignCheckFailure()` suppresses disruptive UI error states, silently scheduling retry cadences [src/main/updater-fallback.ts:62-106](). User-initiated checks always surface errors directly.

Sources: [src/shared/release-channel.ts:3-40](), [src/shared/release-channel.ts:101-112](), [src/main/updater-fallback.ts:62-106](), [src/main/updater-release-builds.test.ts:36-38]()

## Platform Specifics

### macOS (Squirrel.Mac) Readiness
On macOS, `electron-updater` coordinates with the native `Squirrel.Mac` framework. Orca intercepts the `update-downloaded` event, holding the update status until `handleMacInstallerReady()` verifies Squirrel staging completion [src/main/updater-mac-install.ts:25-34](). If the user attempts to quit during staging, `deferMacQuitUntilInstallerReady()` prevents premature termination [src/main/updater-mac-install.ts:134-174]().

### Linux Package Recovery
On Linux targets, package manager issues or missing external permissions are diagnosed via `src/main/linux-package-update-recovery.ts`. The UI surfaces manual recovery instructions and allows revealing downloaded artifacts via `showLinuxPackage()` [src/main/updater.ts:77-79]().

Sources: [src/main/updater.ts:73-79](), [src/main/updater-mac-install.ts:25-34](), [src/main/updater-mac-install.ts:134-174](), [src/main/linux-package-update-recovery.ts:1-20]()

## Shutdown & Installation Procedure

When an update is staged and the user initiates installation, `quitAndInstall()` performs teardown sequences before handing off to the native installer.

### Diagram: Shutdown and Installation Flow
```mermaid
sequenceDiagram
    participant Renderer as UpdateCard
    participant UpdaterModule as updater.ts
    participant UpdaterSetup as UpdaterSetup
    participant PTY as PTY Manager
    participant AutoUpdater as electron-updater

    Renderer->>UpdaterModule: window.api.updater.quitAndInstall()
    UpdaterModule->>UpdaterSetup: updater.quitAndInstall()
    UpdaterSetup->>UpdaterSetup: markMacQuitAndInstallInFlight()
    UpdaterSetup->>PTY: killAllPty()
    Note over UpdaterSetup: Arm update install exit watchdog
    UpdaterSetup->>AutoUpdater: autoUpdater.quitAndInstall(false, true)
    AutoUpdater--->NativeInstaller: Native Application Replacement
```
Sources: [src/main/updater.ts:65-67](), [src/main/updater-mac-install.ts:98-101](), [src/main/updater.mac-install.test.ts:108-110]()

## IPC Bridge Reference

The preload script exposes the `window.api.updater` surface, routing calls to Main process handlers:

| IPC Channel | Main Process Function | Description |
| :--- | :--- | :--- |
| `updater:getStatus` | `getUpdateStatus()` | Returns the current `UpdateStatus` snapshot [src/main/window/main-window-updater.ts:142]() |
| `updater:getVersion` | `app.getVersion()` | Returns running application version string [src/main/window/main-window-updater.ts:143]() |
| `updater:check` | `checkForUpdatesFromMenu(options)` | Triggers an immediate update check [src/main/window/main-window-updater.ts:144-147]() |
| `updater:download` | `downloadUpdate()` | Downloads available update artifact [src/main/window/main-window-updater.ts:148]() |
| `updater:quitAndInstall` | `quitAndInstall()` | Tears down PTYs and launches native installer [src/main/window/main-window-updater.ts:149]() |
| `updater:listBuilds` | `listAvailableReleaseBuilds(channel, options)` | Lists GitHub release builds for channel selection [src/main/window/main-window-updater.ts:162-177]() |

Sources: [src/main/window/main-window-updater.ts:130-178](), [src/main/updater.ts:1-101]()

---

# Page: SSH & Remote Connections

# SSH & Remote Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/automations/dispatch/precheck-runner.ts](src/main/automations/dispatch/precheck-runner.ts)
- [src/main/managed-server/host-state/orcad-machine-claim-command.ts](src/main/managed-server/host-state/orcad-machine-claim-command.ts)
- [src/main/managed-server/host-state/orcad-machine-home.test.ts](src/main/managed-server/host-state/orcad-machine-home.test.ts)
- [src/main/managed-server/host-state/orcad-machine-home.ts](src/main/managed-server/host-state/orcad-machine-home.ts)
- [src/main/managed-server/host-state/orcad-machine-name-home.ts](src/main/managed-server/host-state/orcad-machine-name-home.ts)
- [src/main/managed-server/host-state/orcad-state-newest-mtime.ts](src/main/managed-server/host-state/orcad-state-newest-mtime.ts)
- [src/main/managed-server/host-state/orcad-state-snapshot-members.ts](src/main/managed-server/host-state/orcad-state-snapshot-members.ts)
- [src/main/managed-server/host-state/orcad-state-snapshot-shell.test.ts](src/main/managed-server/host-state/orcad-state-snapshot-shell.test.ts)
- [src/main/managed-server/host-state/orcad-state-snapshot-space.test.ts](src/main/managed-server/host-state/orcad-state-snapshot-space.test.ts)
- [src/main/managed-server/host-state/orcad-state-snapshot-space.ts](src/main/managed-server/host-state/orcad-state-snapshot-space.ts)
- [src/main/managed-server/host-state/orcad-state-snapshot.ts](src/main/managed-server/host-state/orcad-state-snapshot.ts)
- [src/main/managed-server/host-state/remote-filesystem-space.ts](src/main/managed-server/host-state/remote-filesystem-space.ts)
- [src/main/managed-server/install/orcad-remote-context.ts](src/main/managed-server/install/orcad-remote-context.ts)
- [src/main/managed-server/install/orcad-remote-host-support.ts](src/main/managed-server/install/orcad-remote-host-support.ts)
- [src/main/managed-server/install/orcad-remote-launch-file-modes.test.ts](src/main/managed-server/install/orcad-remote-launch-file-modes.test.ts)
- [src/main/managed-server/install/orcad-remote-launch-setsid.test.ts](src/main/managed-server/install/orcad-remote-launch-setsid.test.ts)
- [src/main/managed-server/install/orcad-remote-launch.ts](src/main/managed-server/install/orcad-remote-launch.ts)
- [src/main/managed-server/install/orcad-remote-readiness-wait.test.ts](src/main/managed-server/install/orcad-remote-readiness-wait.test.ts)
- [src/main/managed-server/install/orcad-remote-readiness-wait.ts](src/main/managed-server/install/orcad-remote-readiness-wait.ts)
- [src/main/managed-server/install/orcad-remote-runtime-control.ts](src/main/managed-server/install/orcad-remote-runtime-control.ts)
- [src/main/managed-server/install/orcad-remote-runtime.ts](src/main/managed-server/install/orcad-remote-runtime.ts)
- [src/main/managed-server/install/orcad-remote-shell-commands.integration.test.ts](src/main/managed-server/install/orcad-remote-shell-commands.integration.test.ts)
- [src/main/managed-server/install/remote-install-transport.ts](src/main/managed-server/install/remote-install-transport.ts)
- [src/main/managed-server/lifecycle/orcad-rollback-transition.ts](src/main/managed-server/lifecycle/orcad-rollback-transition.ts)
- [src/main/memory/host-malloc-tunables-claim.ts](src/main/memory/host-malloc-tunables-claim.ts)
- [src/main/memory/host-malloc-tunables.ts](src/main/memory/host-malloc-tunables.ts)
- [src/main/persistence/profile-state/profile-state-worker-authority.ts](src/main/persistence/profile-state/profile-state-worker-authority.ts)
- [src/main/ssh/connection/channels/ssh-connection-session-channels.ts](src/main/ssh/connection/channels/ssh-connection-session-channels.ts)
- [src/main/ssh/connection/ssh-connection-system-transport.test.ts](src/main/ssh/connection/ssh-connection-system-transport.test.ts)
- [src/main/ssh/connection/ssh-connection.ts](src/main/ssh/connection/ssh-connection.ts)
- [src/main/ssh/connection/ssh-exec-options.ts](src/main/ssh/connection/ssh-exec-options.ts)
- [src/main/ssh/connection/testing/ssh-connection-test-harness.ts](src/main/ssh/connection/testing/ssh-connection-test-harness.ts)
- [src/main/ssh/filesystem/ssh-remote-directory-browse.test.ts](src/main/ssh/filesystem/ssh-remote-directory-browse.test.ts)
- [src/main/ssh/filesystem/ssh-remote-directory-browse.ts](src/main/ssh/filesystem/ssh-remote-directory-browse.ts)
- [src/main/ssh/remote-exec/remote-exec-command.test.ts](src/main/ssh/remote-exec/remote-exec-command.test.ts)
- [src/main/ssh/system-transport/file-transfer/system-ssh-file-binary-transfer.ts](src/main/ssh/system-transport/file-transfer/system-ssh-file-binary-transfer.ts)
- [src/main/ssh/system-transport/file-transfer/system-ssh-windows-upload.test.ts](src/main/ssh/system-transport/file-transfer/system-ssh-windows-upload.test.ts)
- [src/main/ssh/system-transport/file-transfer/system-ssh-windows-write-strategy.ts](src/main/ssh/system-transport/file-transfer/system-ssh-windows-write-strategy.ts)
- [src/main/ssh/system-transport/system-ssh-command.ts](src/main/ssh/system-transport/system-ssh-command.ts)
- [tests/e2e/ssh-orcad-idle-exit.spec.ts](tests/e2e/ssh-orcad-idle-exit.spec.ts)

</details>



The SSH subsystem in Orca provides robust infrastructure for connecting to remote environments, extending the application's core capabilities (Filesystem, Git, and PTY) to remote hosts. It employs a hybrid architecture utilizing the `ssh2` Node.js library for primary protocol handling, system SSH fallback for security keys, GSSAPI, or ControlMaster multiplexing [src/main/ssh/connection/ssh-connection.ts:37-43](), [src/main/ssh/system-transport/system-ssh-command.ts:31-76](), and the managed `orcad` remote deployment launcher for high-performance remote operations [src/main/managed-server/install/orcad-remote-launch.ts:78-145]().

Sources:
[src/main/ssh/connection/ssh-connection.ts:37-43](), [src/main/ssh/system-transport/system-ssh-command.ts:31-76](), [src/main/managed-server/install/orcad-remote-launch.ts:78-145]()

## SSH Connection Lifecycle & Transport Selection

The `SshConnection` class (`[src/main/ssh/connection/ssh-connection.ts:93]`) manages the state, transport selection, and connectivity of a remote target. It coordinates retry loops, credential caching (`SshCachedCredentials`), and fallback paths.

### Connect & Fallback Strategy

- **Initial Connection:** Established via an `ssh2` client instance with configurable timeouts and keepalive configurations.
- **System SSH Routing & Fallback:** When features like ControlMaster (`getOrcaControlSocketPath`), `ProxyUseFdpass`, FIDO2 security keys (`requiresSystemSshForSecurityKey`), or GSSAPI are required, `SshConnection` invokes system SSH commands via `spawnSystemSshCommand` (`[src/main/ssh/system-transport/system-ssh-command.ts:51-76]()`) and `spawnSystemSsh` (`[src/main/ssh/system-transport/system-ssh-command.ts:31-50]()`).
- **Credential Flow & Caching:** When authentication prompts or passphrases are needed, `SshConnection` caches valid credentials in memory (`SshCachedCredentials`) to prevent repeated prompting during background reconnections (`[src/main/ssh/connection/ssh-connection.ts:88-89]()`).

```mermaid
graph TD
    subgraph "Main Process Space"
        A["SshConnection.connect()"] --> B{"shouldUseSystemSshTransport()"}
        B -- "No" --> C["runSsh2Handshake()"]
        B -- "Yes" --> D["spawnSystemSshCommand()"]
        C -- "Auth Error / Passphrase" --> E["onCredentialRequest()"]
        E --> F["SshCachedCredentials Cache"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram Title: SSH Connection Dispatch and Transport Selection**
Sources:
[src/main/ssh/connection/ssh-connection.ts:93-167](), [src/main/ssh/system-transport/system-ssh-command.ts:31-76]()

## Orcad Remote Deploy & Multiplexing

To execute remote file operations, Git commands, and terminal PTY sessions efficiently, Orca deploys the managed `orcad` server to remote targets (`[src/main/managed-server/install/orcad-remote-launch.ts:78-145]()`).

### Remote Context Resolution & Launch

1. **Context Resolution:** `resolveOrcadRemoteContext` detects remote host architecture and platform specs via `detectRemoteHostPlatform`, resolving paths and state directories (`[src/main/managed-server/install/orcad-remote-context.ts:53-70]()`).
2. **Launch & Detach Specification:** `orcadLaunchCommand` builds shell execution strings (`[src/main/managed-server/install/orcad-remote-launch.ts:78-145]()`) supporting `nohup` or `setsid` detach modes, applying V8 runtime flags (`ORCAD_RUNTIME_V8_FLAGS = '--max-semi-space-size=8'` at `[src/main/managed-server/install/orcad-remote-launch.ts:75]()`), and binding designated TCP ports.
3. **State Snapshots & Serialization:** Host state mutations and rollbacks are coordinated safely through serialized state mutation commands (`serializedStateMutationCommand` at `[src/main/managed-server/host-state/orcad-state-snapshot.ts:59-115]()`).

```mermaid
graph TD
    subgraph "Remote Deployment Space"
        A["resolveOrcadRemoteContext()"] --> B["detectRemoteHostPlatform()"]
        B --> C["resolveOrcadMachineHome()"]
        C --> D["orcadLaunchCommand()"]
        D --> E["serializedStateMutationCommand()"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram Title: Orcad Remote Context Resolution and Launch Flow**
Sources:
[src/main/managed-server/install/orcad-remote-context.ts:53-131](), [src/main/managed-server/install/orcad-remote-launch.ts:78-145](), [src/main/managed-server/host-state/orcad-state-snapshot.ts:59-115]()

## Provider Dispatch & File Transfers

Orca abstracts local and remote capabilities through polymorphic provider interfaces, choosing system SFTP or PowerShell/OpenSSH fallback mechanisms depending on host platform characteristics (`[src/main/ssh/system-transport/file-transfer/system-ssh-windows-upload.test.ts:1-34]`).

- **Filesystem & Binary Transfers:** Functions like `writeBufferViaSystemSsh` and `uploadFileViaSystemSsh` manage binary transfers with strict permission enforcement (e.g., creating private 0600 temp files) (`[src/main/ssh/system-transport/file-transfer/system-ssh-windows-upload.test.ts:163-187]()`).
- **Command Channels:** `spawnSystemSshCommand` wraps local child processes into duplex command streams for remote execution (`[src/main/ssh/system-transport/system-ssh-command.ts:51-76]()`).

Sources:
[src/main/ssh/system-transport/system-ssh-command.ts:51-76](), [src/main/ssh/system-transport/file-transfer/system-ssh-windows-upload.test.ts:1-187]()

---

# Page: CLI & Runtime RPC

# CLI & Runtime RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/orca-server-artifact.yml](.github/workflows/orca-server-artifact.yml)
- [config/scripts/orcad-distribution/server-artifact/pack-orcad-server-artifact.mjs](config/scripts/orcad-distribution/server-artifact/pack-orcad-server-artifact.mjs)
- [config/scripts/orcad-distribution/server-artifact/smoke-orcad-server-artifact.mjs](config/scripts/orcad-distribution/server-artifact/smoke-orcad-server-artifact.mjs)
- [docs/site/content/docs/cli/automations.mdx](docs/site/content/docs/cli/automations.mdx)
- [docs/site/content/docs/cli/reference.mdx](docs/site/content/docs/cli/reference.mdx)
- [docs/site/content/docs/remote-servers.mdx](docs/site/content/docs/remote-servers.mdx)
- [skill-guides/orca-cli.md](skill-guides/orca-cli.md)
- [skill-guides/orca-cli/references/automations.md](skill-guides/orca-cli/references/automations.md)
- [src/cli/discovery/command-suggestion-destructive-families.test.ts](src/cli/discovery/command-suggestion-destructive-families.test.ts)
- [src/cli/index.test.ts](src/cli/index.test.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/cli/orchestration/agent-view.test.ts](src/cli/orchestration/agent-view.test.ts)
- [src/cli/runtime/client.ts](src/cli/runtime/client.ts)
- [src/cli/runtime/launch.test.ts](src/cli/runtime/launch.test.ts)
- [src/cli/runtime/launch.ts](src/cli/runtime/launch.ts)
- [src/cli/specs/automations.ts](src/cli/specs/automations.ts)
- [src/cli/specs/core.ts](src/cli/specs/core.ts)
- [src/cli/specs/index.ts](src/cli/specs/index.ts)
- [src/cli/specs/serve.ts](src/cli/specs/serve.ts)
- [src/main/browser/client-hosts/file-transfers/browser-client-file-channel-reconnect.test.ts](src/main/browser/client-hosts/file-transfers/browser-client-file-channel-reconnect.test.ts)
- [src/main/browser/client-hosts/file-transfers/browser-client-upload-buffer-retention.test.ts](src/main/browser/client-hosts/file-transfers/browser-client-upload-buffer-retention.test.ts)
- [src/shared/agent-launch/startup/automation-extra-agent-args.ts](src/shared/agent-launch/startup/automation-extra-agent-args.ts)

</details>



The Orca CLI and Runtime RPC system provide a live control plane that allows external tools and AI agents to orchestrate the IDE. This architecture bridges the gap between the local shell environment and the running Electron application, enabling programmatic management of worktrees, repositories, terminal sessions, and the integrated browser.

## System Architecture & Purpose

The system operates across three distinct layers to expose a unified control surface:
1. **Orca CLI (`orca`)**: A Node.js-based command-line interface that discovers running instances, parses command specifications [src/cli/index.ts:79-82](), and dispatches JSON-RPC requests via `RuntimeClient` [src/cli/runtime/client.ts:95-99]().
2. **Runtime RPC Server (`OrcaRuntimeRpcServer`)**: A socket-based server hosted in the Electron main process that authenticates and routes requests [src/main/runtime/runtime-rpc.ts:13-17]().
3. **Runtime & Terminal Methods**: Authoritative handlers (`TERMINAL_METHODS`, worktree managers) that execute actions against persistent storage and local processes [src/main/runtime/rpc/methods/terminal.ts:13-21]().

### Data Flow: CLI to IDE Runtime

```mermaid
graph TD
    subgraph "Shell Environment"
        CLI["src/cli/index.ts"]
        Client["RuntimeClient src/cli/runtime/client.ts"]
        Metadata["runtime-metadata.json"]
    end

    subgraph "Electron Main Process"
        Server["OrcaRuntimeRpcServer src/main/runtime/runtime-rpc.ts"]
        Dispatcher["RpcDispatcher"]
        Service["RuntimeService"]
    end

    subgraph "Electron Renderer"
        RendererUI["React Renderer / UI"]
    end

    CLI -- "1. Read endpoint & token" --> Metadata
    Client -- "2. JSON-RPC over Socket" --> Server
    Server -- "3. Authenticate & Frame" --> Dispatcher
    Dispatcher -- "4. Invoke Method" --> Service
    Service -- "5. State Persistence" --> RendererUI
```
**Sources:** [src/main/runtime/runtime-rpc.ts:1-17](), [src/cli/index.ts:108-113](), [src/cli/runtime/client.ts:95-99]()

---

## Orca CLI & Command Specifications

The `orca` CLI tool is the primary entry point for developers and AI coding agents. It supports machine-readable outputs via `--json` flags [docs/site/content/docs/cli/reference.mdx:44-45]().

### Binary Resolution and Environment Handling
Depending on the host platform and build mode, the CLI executable name resolves differently to avoid system conflicts:
- **Development builds**: Uses `orca-dev` via `./config/scripts/orca-dev.mjs` [skill-guides/orca-cli.md:23-24]().
- **Linux packaged builds**: Uses `orca-ide` to avoid namespace collisions with the GNOME screen reader (`/usr/bin/orca`) [docs/site/content/docs/cli/reference.mdx:14-18]().
- **Standard packaged builds**: Uses `orca` [docs/site/content/docs/cli/reference.mdx:18]().

### Core Commands & Selectors
Defined under `CORE_COMMAND_SPECS` [src/cli/specs/core.ts:12-140]() and auxiliary specs [src/cli/specs/index.ts:40-78](), the CLI covers major orchestration areas:
- `open`: Launches Orca and waits for the runtime socket to become reachable [src/cli/specs/core.ts:13-20]().
- `status`: Reports readiness of the application, runtime, and graph [src/cli/specs/core.ts:25-33]().
- `repo`: Manages registered repositories (`list`, `add`, `show`, `set-base-ref`) [src/cli/specs/core.ts:46-46]().
- `worktree`: Controls worktree lifecycles, lineage paths, and agent spawning (`list`, `show`, `current`, `create`, `rm`, `ps`) [src/cli/specs/core.ts:48-119]().
- `serve`: Starts an Orca runtime server in the foreground without opening a desktop window [src/cli/specs/serve.ts:6-27]().

Selectors (such as `--worktree active`, `id:<repoId>`, `path:<absPath>`, `branch:<name>`, or `issue:<num>`) allow precise targeting across local and remote instances [docs/site/content/docs/cli/reference.mdx:46-59]().

**Sources:** [src/cli/specs/core.ts:1-140](), [src/cli/specs/serve.ts:1-55](), [docs/site/content/docs/cli/reference.mdx:1-69](), [skill-guides/orca-cli.md:15-35]()

---

## Runtime RPC Transport & Security

Communication between external clients (CLI, mobile companions) and the Electron main process relies on structured socket endpoints managed by `OrcaRuntimeRpcServer` [src/main/runtime/runtime-rpc.ts:13-17]() and `WebSocketTransport` [src/main/runtime/rpc/ws-transport.ts:50-100]().

### Metadata Publication and Authentication
- **Metadata Files**: Upon boot, transport details (socket path or port, and `authToken`) are written via `createRuntimeTransportMetadata` to a secure user-data path [src/main/runtime/runtime-rpc/runtime-rpc-socket-metadata.ts:20-23]().
- **Socket Sweeping**: `sweepOrphanedRuntimeSockets` cleans up stale listener sockets left behind by unclean process exits [src/main/runtime/runtime-rpc/runtime-rpc-socket-metadata.ts:20-23]().
- **WebSocket Security**: Remote and paired mobile clients connect via authenticated WebSockets managed by `WebSocketTransport`, enforcing strict admission limits (`WEBSOCKET_TRANSPORT_MAX_CONNECTIONS`) and periodic heartbeat sweeps to prune half-open dead sessions [src/main/runtime/rpc/ws-transport.ts:18-28]().

**Sources:** [src/main/runtime/runtime-rpc.ts:1-23](), [src/main/runtime/runtime-rpc/runtime-rpc-socket-metadata.ts:1-23](), [src/main/runtime/rpc/ws-transport.ts:1-100]()

---

## RPC Dispatch and Terminal Methods

Methods exposed over the runtime RPC contract are assembled into distinct registries. For instance, terminal operations are organized via `TERMINAL_METHODS`, which aggregates query, send, lifecycle, multiplexing, subscription, and viewport strategies [src/main/runtime/rpc/methods/terminal.ts:13-21]().

### Agent Launch and Execution Flow

```mermaid
graph TD
    Client["RuntimeClient src/cli/runtime/client.ts"] -- "agent.launch" --> Server["OrcaRuntimeRpcServer src/main/runtime/runtime-rpc.ts"]
    Server -- "RpcDispatcher" --> Executor["agent-launch-executor.ts"]
    Executor -- "Pre-flight checks" --> TargetCheck{"Target Type?"}
    TargetCheck -- "Reuse Terminal" --> ValidateTerm["Validate Reused Terminal"]
    TargetCheck -- "Create Worktree" --> CreateWt["Create Worktree"]
    CreateWt -- "Host Dispatch" --> ModeResolve["Resolve Agent Launch Mode"]
    ModeResolve -- "Structured" --> StructSession["Create Structured Session"]
    ModeResolve -- "Terminal" --> TermAgent["Spawn Terminal Agent"]
    StructSession -- "Fallback on Refusal" --> TermAgent
```
**Sources:** [src/cli/runtime/client.ts:95-99](), [src/main/runtime/runtime-rpc.ts:13-17](), [src/main/runtime/rpc/methods/terminal.ts:13-21]()

---

## CLI Installation & PATH Management

The `CliInstaller` class (inheriting from `CliPathRegistration`) handles platform-specific wrapper creation and shell PATH configuration [src/main/cli/cli-installer.ts:18-30]().

- **macOS & Linux Symlinks**: Creates lightweight shell wrappers or symlinks pointing back to the internal application launcher [src/main/cli/cli-installer.test.ts:60-87]().
- **AppImage Handling on Linux**: Automatically unpacks and extracts AppImage squashfs payloads via `ensureAppImageExtractedRoot` to guarantee reliable CLI execution independent of FUSE mount state [src/main/cli/appimage-extracted-root.ts:139-168](), alongside `installLinuxBareOrcaDispatcher` for managed terminal PATH bridging [src/main/cli/linux-bare-orca-dispatcher.ts:59-80]().
- **Windows User PATH**: Manages user-level environment wrappers (`orca.exe`) inside `%LOCALAPPDATA%` without requiring administrator privileges [src/main/cli/cli-installer.ts:140-151]().

**Sources:** [src/main/cli/cli-installer.ts:18-165](), [src/main/cli/cli-installer.test.ts:60-87](), [src/main/cli/appimage-extracted-root.ts:139-168](), [src/main/cli/linux-bare-orca-dispatcher.ts:59-80]()

---

## Entity Mapping

```mermaid
classDiagram
    class RuntimeClient {
        +userDataPath: string
        +call(method, params, options) Promise
    }
    class OrcaRuntimeRpcServer {
        +constructor(options: OrcaRuntimeRpcServerOptions)
    }
    class CliInstaller {
        +install() Promise<CliInstallStatus>
        +getStatus() Promise<CliInstallStatus>
        +remove() Promise<CliInstallStatus>
    }
    class WebSocketTransport {
        +start() Promise<void>
        +terminateClientConnections(clientId) number
    }
    class RuntimeRpcShutdown {
        <<base>>
    }

    OrcaRuntimeRpcServer --|> RuntimeRpcShutdown : "extends"
    RuntimeClient ..> OrcaRuntimeRpcServer : "communicates via RPC with"
    CliInstaller ..> OrcaRuntimeRpcServer : "registers command for"
    WebSocketTransport ..> OrcaRuntimeRpcServer : "provides transport"
```
**Sources:** [src/cli/runtime/client.ts:60-99](), [src/main/runtime/runtime-rpc.ts:13-17](), [src/main/cli/cli-installer.ts:18-30](), [src/main/runtime/rpc/ws-transport.ts:50-100]()

---

# Page: Automations & Orchestration

# Automations & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/content/docs/cli/orchestration.mdx](docs/site/content/docs/cli/orchestration.mdx)
- [skill-guides/orchestration.md](skill-guides/orchestration.md)
- [skill-guides/orchestration/references/coordinator-loop.md](skill-guides/orchestration/references/coordinator-loop.md)
- [skill-guides/orchestration/references/low-level-topology.md](skill-guides/orchestration/references/low-level-topology.md)
- [skill-guides/orchestration/references/placement-and-remote.md](skill-guides/orchestration/references/placement-and-remote.md)
- [skill-guides/orchestration/references/recovery-and-cleanup.md](skill-guides/orchestration/references/recovery-and-cleanup.md)
- [src/cli/agents/agent-launch-request.ts](src/cli/agents/agent-launch-request.ts)
- [src/cli/discovery/root-help-text-primary.ts](src/cli/discovery/root-help-text-primary.ts)
- [src/cli/index-agent-launch.test.ts](src/cli/index-agent-launch.test.ts)
- [src/cli/orchestration/messages/message-inbox-handlers.ts](src/cli/orchestration/messages/message-inbox-handlers.ts)
- [src/cli/orchestration/orchestration-entry.test.ts](src/cli/orchestration/orchestration-entry.test.ts)
- [src/cli/specs/agent-launch.ts](src/cli/specs/agent-launch.ts)
- [src/cli/specs/orchestration-worker-specs.ts](src/cli/specs/orchestration-worker-specs.ts)
- [src/cli/specs/orchestration.ts](src/cli/specs/orchestration.ts)
- [src/main/browser/cookies/browser-cookie-delete-by-name.test.ts](src/main/browser/cookies/browser-cookie-delete-by-name.test.ts)
- [src/main/pi/rpc/options/rpc-model-options.ts](src/main/pi/rpc/options/rpc-model-options.ts)
- [src/main/runtime/orchestration/db/contract-constants.ts](src/main/runtime/orchestration/db/contract-constants.ts)
- [src/main/runtime/orchestration/db/lifecycle-transition.test.ts](src/main/runtime/orchestration/db/lifecycle-transition.test.ts)
- [src/main/runtime/orchestration/db/lifecycle-transition.ts](src/main/runtime/orchestration/db/lifecycle-transition.ts)
- [src/main/runtime/orchestration/db/maintenance/orchestration-db-maintenance.ts](src/main/runtime/orchestration/db/maintenance/orchestration-db-maintenance.ts)
- [src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.test.ts](src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.test.ts)
- [src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.ts](src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.ts)
- [src/main/runtime/orchestration/db/orchestration-db.ts](src/main/runtime/orchestration/db/orchestration-db.ts)
- [src/main/runtime/orchestration/db/remaining-dispatch-statement-compilation.test.ts](src/main/runtime/orchestration/db/remaining-dispatch-statement-compilation.test.ts)
- [src/main/runtime/orchestration/db/runs/worker-run-binding.ts](src/main/runtime/orchestration/db/runs/worker-run-binding.ts)
- [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts](src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts)
- [src/main/runtime/orchestration/db/schema/create-core-tables-sql.ts](src/main/runtime/orchestration/db/schema/create-core-tables-sql.ts)
- [src/main/runtime/orchestration/db/schema/migrate.ts](src/main/runtime/orchestration/db/schema/migrate.ts)
- [src/main/runtime/orchestration/db/schema/structured-worker-orca-session-backfill.ts](src/main/runtime/orchestration/db/schema/structured-worker-orca-session-backfill.ts)
- [src/main/runtime/orchestration/db/worker-dispatch/failed-start-circuit-breaker.test.ts](src/main/runtime/orchestration/db/worker-dispatch/failed-start-circuit-breaker.test.ts)
- [src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-abandon.test.ts](src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-abandon.test.ts)
- [src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-abandon.ts](src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-abandon.ts)
- [src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.ts](src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.ts)
- [src/main/runtime/orchestration/db/worker-terminal/worker-terminal-archive.ts](src/main/runtime/orchestration/db/worker-terminal/worker-terminal-archive.ts)
- [src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-reconciliation.ts](src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-reconciliation.ts)
- [src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-runtime.ts](src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-runtime.ts)
- [src/main/runtime/orchestration/terminal-authority/runtime-legacy-worker-terminal-recovery-persistence.ts](src/main/runtime/orchestration/terminal-authority/runtime-legacy-worker-terminal-recovery-persistence.ts)
- [src/main/runtime/orchestration/workers/approvals/worker-approval-report.ts](src/main/runtime/orchestration/workers/approvals/worker-approval-report.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/check-methods.ts](src/main/runtime/rpc/methods/orchestration/messaging/check-methods.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/check-run-pending-mail.ts](src/main/runtime/rpc/methods/orchestration/messaging/check-run-pending-mail.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/check-worker.ts](src/main/runtime/rpc/methods/orchestration/messaging/check-worker.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts](src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.test.ts](src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.test.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts](src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/reply-method.ts](src/main/runtime/rpc/methods/orchestration/messaging/reply-method.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/run-bound-mailbox-history.test.ts](src/main/runtime/rpc/methods/orchestration/messaging/run-bound-mailbox-history.test.ts)
- [src/main/runtime/rpc/methods/orchestration/messaging/run-bound-mailbox-safety.test.ts](src/main/runtime/rpc/methods/orchestration/messaging/run-bound-mailbox-safety.test.ts)
- [src/main/runtime/rpc/methods/orchestration/runs/runs.test.ts](src/main/runtime/rpc/methods/orchestration/runs/runs.test.ts)
- [src/main/runtime/rpc/methods/orchestration/runs/runs.ts](src/main/runtime/rpc/methods/orchestration/runs/runs.ts)
- [src/main/runtime/workspaces/lineage/runtime-worktree-lineage-recording.ts](src/main/runtime/workspaces/lineage/runtime-worktree-lineage-recording.ts)
- [src/renderer/src/components/dashboard/rows/agent-row-lineage-model.test.ts](src/renderer/src/components/dashboard/rows/agent-row-lineage-model.test.ts)
- [src/shared/agent-launch/choices/agent-launch-model-preferences.ts](src/shared/agent-launch/choices/agent-launch-model-preferences.ts)
- [src/shared/agent-launch/contracts/agent-launch-runtime-capability.ts](src/shared/agent-launch/contracts/agent-launch-runtime-capability.ts)
- [src/shared/wsl-move/wsl-move-storage-dispositions.ts](src/shared/wsl-move/wsl-move-storage-dispositions.ts)

</details>



This section covers the mechanisms Orca uses for headless task execution, scheduled automations, and structured multi-agent coordination. Orca distinguishes between **Automations** (scheduled or recurring headless workspace creation via `AutomationService`) and **Orchestration** (structured, multi-agent DAG dispatch, lifecycle management, and message passing via `OrchestrationDb` and RPC methods).

Sources: [skill-guides/orchestration.md:1-16](), [docs/site/content/docs/cli/orchestration.mdx:1-11](), [src/main/runtime/orchestration/db/orchestration-db.ts:24-40]()

---

## 1. Automation System

The Automation system enables scheduled, headless execution of persistent or ad-hoc workflows in Orca, primarily for codebase maintenance, CI-like runs, or automated agent-driven audits.

### AutomationService & Dispatch Logic

Automations are triggered via the `AutomationService` which communicates with the renderer to handle workspace creation and agent launching. The renderer-side logic is managed by `handleAutomationDispatchRequest` [src/renderer/src/hooks/automation-dispatch-handler.ts](), which is registered via the `useAutomationDispatchEvents` hook [src/renderer/src/hooks/useAutomationDispatchEvents.ts:4-10]().

- **Triggering**: Automations can be triggered via the `automations.onDispatchRequested` IPC channel [src/renderer/src/hooks/useAutomationDispatchEvents.ts:6-6]().
- **Workspace Management**: The system can create new worktrees for a run or reuse existing ones. `automation-dispatch-workspace.ts` handles the `createWorktree` logic, while `automation-session-reuse.ts` attempts to find existing sessions [src/renderer/src/hooks/automation-dispatch-workspace.ts](), [src/renderer/src/lib/automation-session-reuse.ts]().
- **Agent Execution**: Headless sessions are launched using `launchAgentBackgroundSession`, which spawns a PTY and creates a hidden tab bound to that PTY [src/renderer/src/lib/launch-agent-background-session.ts:47-101]().
- **Persistence**: Automation runs and their outputs are tracked, with terminal snapshots captured via `createAutomationRunOutputSnapshotBuffer` [src/renderer/src/components/automations/automation-run-output-snapshot.ts]().

Sources: [src/renderer/src/hooks/useAutomationDispatchEvents.ts:4-10](), [src/renderer/src/lib/launch-agent-background-session.ts:47-101](), [src/renderer/src/components/automations/automation-run-output-snapshot.ts](), [src/renderer/src/hooks/automation-dispatch-handler.ts](), [src/renderer/src/hooks/automation-dispatch-workspace.ts](), [src/renderer/src/lib/automation-session-reuse.ts]()

### Automation Scheduling

Automations can be scheduled using cron expressions or RRULEs. The `AutomationService` evaluates due runs periodically [src/main/automations/service.ts:117-118]().

- **Cron Expressions**: Supported for custom schedules. The `classifyAutomationCronSchedule` function [src/shared/automation-schedules.ts:137-145]() parses and classifies cron strings into human-readable labels.
- **RRULEs**: Used for predefined schedules like hourly, daily, weekly, and weekdays. Functions like `buildAutomationRrule` and `parseAutomationRrule` [src/shared/automation-schedules.test.ts:8-12]() handle their creation and parsing.
- **Occurrence Calculation**: `latestAutomationOccurrenceAtOrBefore` and `nextAutomationOccurrenceAfter` [src/shared/automation-schedules.test.ts:10-11]() determine when an automation should run.

**Example Schedule Classification:**

| Schedule Expression        | `kind`     | `label` (example)         |
| :------------------------- | :--------- | :------------------------ |
| `15 * * * *`               | `hourly`   | `Hourly at :15`           |
| `15 9 * * *`               | `daily`    | `Daily at 9:15 AM`        |
| `15 9 * * 1-5`             | `weekdays` | `Weekdays at 9:15 AM`     |
| `15 9 * * 0`               | `weekly`   | `Sundays at 9:15 AM`      |
| `0 0 1 * *`                | `custom`   | `Custom schedule`         |
| `invalid-cron`             | `invalid`  | `Invalid schedule`        |

Sources: [src/main/automations/service.ts:117-118](), [src/shared/automation-schedules.ts:137-145](), [src/shared/automation-schedules.test.ts:8-12]()

### Automations vs. Full Handoffs

| Aspect | Automations | Full Handoffs |
| :--- | :--- | :--- |
| Managed by | `AutomationService` (headless runs) | User-triggered CLI e.g. `orca worktree create --agent` |
| Execution model | Scheduled or manual headless runs | Interactive with UI-attached agent terminal |
| Lifecycle tracking | `AutomationRun` entities with history | Explicit task delegation; agent owns terminal |
| Typical use case | Recurring maintenance, audits, automated tests | Explicit task delegation or agent role switching |

Sources: [src/renderer/src/hooks/useAutomationDispatchEvents.ts:4-10](), [src/renderer/src/lib/launch-agent-background-session.ts:47-101](), [src/renderer/src/hooks/automation-dispatch-handler.ts]()

---

## 2. Orchestration Database & Core Architecture (`OrchestrationDb`)

Multi-agent coordination relies heavily on `OrchestrationDb` [src/main/runtime/orchestration/db/orchestration-db.ts:24-106](), a SQLite database instance managed via `RuntimeOrchestrationDatabaseAccess` [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts:12-46]().

### Database Initialization & Configuration

The `OrchestrationDbCore` constructor sets up performance and reliability PRAGMAs, executes schema creation and migrations, and initializes triggers [src/main/runtime/orchestration/db/orchestration-db.ts:40-101]():
- **WAL Mode**: Configured with `journal_mode = WAL`, `synchronous = NORMAL`, `busy_timeout = 5000`, and `journal_size_limit = 8388608` [src/main/runtime/orchestration/db/orchestration-db.ts:44-48]().
- **Schema & Migrations**: Automatically runs `createTables` and `migrate` followed by index optimization and backfilling routines [src/main/runtime/orchestration/db/orchestration-db.ts:51-77]().
- **Database Access Class**: `RuntimeOrchestrationDatabaseAccess` manages database lazy-loading, maintenance startup (`OrchestrationDbMaintenance`), mail hand-backs, and worker auto-release schedulers [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts:26-46]().

Sources: [src/main/runtime/orchestration/db/orchestration-db.ts:24-106](), [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts:12-46]()

---

## 3. Workers, Dispatches & CLI Commands

Orchestration tasks and worker dispatches are governed through precise command-line specifications and lifecycle rules.

### Worker Commands & Lifecycle
- **`orchestration.worker-start`**: Spawns a supervised worker on the Run home or a connected server [src/cli/specs/orchestration-worker-specs.ts:4-10](). Supports options such as `--task`, `--spec`, `--worktree` (`current`, `new-child`, `new-top-level`), `--agent`, `--model`, and `--effort` [src/cli/specs/orchestration-worker-specs.ts:8-10]().
- **`orchestration.worker-show`**: Inspects a specific supervised worker dispatch context [src/cli/specs/orchestration-worker-specs.ts:62-65]().
- **`orchestration.worker-read`**: Reads bounded output (`--source auto`, `transcript`, or `terminal`) from a supervised worker [src/cli/specs/orchestration-worker-specs.ts:73-76]().
- **`orchestration.worker-stop` / `worker-abandon` / `worker-release`**: Handles termination, fencing, and cleanup of worker resources [skill-guides/orchestration/references/recovery-and-cleanup.md:38-56]().

Sources: [src/cli/specs/orchestration-worker-specs.ts:4-82](), [src/cli/specs/orchestration.ts:6-123](), [skill-guides/orchestration/references/recovery-and-cleanup.md:19-62]()

---

## 4. Inter-Agent Messaging & Recipient Routing

Agents communicate asynchronously via durable messages stored in `OrchestrationDb`. 

### Recipient Routing & Deliverability
- **`assertDispatchMailboxDeliverable`**: Verifies whether an active reader remains on a dispatch mailbox. If a dispatch is settled (`completed` or `failed`), it refuses direct routing and returns follow-up suggestions or redirects mail to the owning run [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts:27-58]().
- **`currentDispatchAssigneeRun`**: Resolves the runtime execution context and coordinator key for a given dispatch assignee [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts:61-79]().
- **Message Methods (`ORCHESTRATION_MESSAGE_METHODS`)**: Provides RPC endpoints for `orchestration.inbox`, `orchestration.taskCreate`, `orchestration.taskList`, and `orchestration.taskUpdate` [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:16-144]().

Sources: [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts:27-168](), [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:16-144]()

---

## 5. System Mapping: Natural Language to Code

### Diagram: Orchestration Dispatch & Messaging Flow
This diagram bridges the natural language orchestration flow to the underlying code entities handling RPC methods, message routing, and database interactions.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_CLI["CLI Command: orca orchestration send"]
    NL_CHECK["Check Messages & Mailboxes"]
    NL_DB["Orchestration Database"]
  end

  subgraph "CodeEntitySpace"
    RPC_M["ORCHESTRATION_MESSAGE_METHODS\nsrc/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts"]
    ROUTE_S["assertDispatchMailboxDeliverable\nsrc/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts"]
    DB_CORE["OrchestrationDb\nsrc/main/runtime/orchestration/db/orchestration-db.ts"]
    DB_ACCESS["RuntimeOrchestrationDatabaseAccess\nsrc/main/runtime/orchestration/db/runtime-orchestration-database-access.ts"]
  end

  NL_CLI -->|JSON-RPC Call| RPC_M
  RPC_M -->|Validate Deliverability| ROUTE_S
  ROUTE_S -->|Query State| DB_CORE
  NL_CHECK -->|Fetch Inbox| DB_CORE
  DB_ACCESS -->|Initialize & Maintain| DB_CORE
```
Sources: [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:16-46](), [src/main/runtime/rpc/methods/orchestration/messaging/recipient-routing.ts:27-58](), [src/main/runtime/orchestration/db/orchestration-db.ts:24-106](), [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts:26-46]()

### Diagram: Automation Execution & Session Flow
This diagram maps automated background dispatch requests from scheduling definitions to background session launch routines and PTY allocations.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Sched["Automation Schedule Trigger"]
    BG_PTY["Background PTY Spawn"]
    HiddenTab["Hidden Workspace Tab"]
  end

  subgraph "CodeEntitySpace"
    IPC_D["automations.onDispatchRequested\nsrc/renderer/src/hooks/useAutomationDispatchEvents.ts"]
    H_DISP["handleAutomationDispatchRequest\nsrc/renderer/src/hooks/automation-dispatch-handler.ts"]
    L_AGENT["launchAgentBackgroundSession\nsrc/renderer/src/lib/launch-agent-background-session.ts"]
    R_ID["reserveAgentBackgroundSessionIdentity\nsrc/renderer/src/lib/adopt-agent-background-session-tab.ts"]
  end

  Sched --> IPC_D
  IPC_D --> H_DISP
  H_DISP --> L_AGENT
  L_AGENT --> R_ID
  L_AGENT -->|window.api.pty.spawn| BG_PTY
```
Sources: [src/renderer/src/hooks/useAutomationDispatchEvents.ts:4-10](), [src/renderer/src/lib/launch-agent-background-session.ts:47-101](), [src/renderer/src/lib/adopt-agent-background-session-tab.ts]()

---

## 6. Orchestration CLI Commands Reference

The CLI handlers map flags directly to RPC methods defined in the runtime backend.

| Command Group | Command | Purpose | Code Reference |
| :--- | :--- | :--- | :--- |
| **Runs** | `run-create` | Initialize a new lightweight orchestration Run | [src/cli/specs/orchestration.ts:8-18]() |
| | `run-use` | Resume coordinating an existing Run | [src/cli/specs/orchestration.ts:20-29]() |
| **Messages** | `send` | Send inter-agent mail (supports `--task-id`, `--outcome`) | [src/cli/specs/orchestration.ts:50-90]() |
| | `check` | Retrieve messages (supports `--wait`, `--ack`, `--peek`) | [src/cli/specs/orchestration.ts:93-122]() |
| **Tasks** | `task-create` | Define a unit of work in the DAG | [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:48-89]() |
| | `taskList` | View task statuses for a Run | [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:91-125]() |
| **Workers** | `worker-start` | Spawn a supervised worker on a connected server or Run home | [src/cli/specs/orchestration-worker-specs.ts:4-60]() |

Sources: [src/cli/specs/orchestration.ts:6-123](), [src/cli/specs/orchestration-worker-specs.ts:4-60](), [src/main/runtime/rpc/methods/orchestration/messaging/message-methods.ts:16-144]()

---

# Page: Daemon, Relay, and Provider Abstractions

# Daemon, Relay, and Provider Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ast-grep/rules/claude-chat-entrypoint.yml](config/ast-grep/rules/claude-chat-entrypoint.yml)
- [config/scripts/static-analysis/process-boundaries/check-main-sync-spawn-ratchet.mjs](config/scripts/static-analysis/process-boundaries/check-main-sync-spawn-ratchet.mjs)
- [src/main/acp/discovery/acp-model-catalog-probe.ts](src/main/acp/discovery/acp-model-catalog-probe.ts)
- [src/main/claude/structured/launch/claude-structured-child-env.ts](src/main/claude/structured/launch/claude-structured-child-env.ts)
- [src/main/codex/app-server/codex-app-server-session.ts](src/main/codex/app-server/codex-app-server-session.ts)
- [src/main/codex/structured/catalog/codex-model-catalog-probe.test.ts](src/main/codex/structured/catalog/codex-model-catalog-probe.test.ts)
- [src/main/codex/structured/catalog/codex-model-catalog-probe.ts](src/main/codex/structured/catalog/codex-model-catalog-probe.ts)
- [src/main/codex/structured/catalog/codex-project-config-isolation.ts](src/main/codex/structured/catalog/codex-project-config-isolation.ts)
- [src/main/daemon/pty-subprocess/spawn-environment.ts](src/main/daemon/pty-subprocess/spawn-environment.ts)
- [src/main/git/command-runner/git-exec-admission-lifetime.test.ts](src/main/git/command-runner/git-exec-admission-lifetime.test.ts)
- [src/main/git/command-runner/git-exec-file-sync.ts](src/main/git/command-runner/git-exec-file-sync.ts)
- [src/main/git/command-runner/git-spawn.ts](src/main/git/command-runner/git-spawn.ts)
- [src/main/git/command-runner/process-capture/exec-file-capture-resolution.test.ts](src/main/git/command-runner/process-capture/exec-file-capture-resolution.test.ts)
- [src/main/git/command-runner/process-capture/exec-file-capture.ts](src/main/git/command-runner/process-capture/exec-file-capture.ts)
- [src/main/git/command-runner/process-capture/worker-exec-file.ts](src/main/git/command-runner/process-capture/worker-exec-file.ts)
- [src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot-persistence.ts](src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot-persistence.ts)
- [src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot-recorder.ts](src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot-recorder.ts)
- [src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot.test.ts](src/main/host-repo-catalog-snapshot/host-repo-catalog-snapshot.test.ts)
- [src/main/ipc/pty/host-env/assembly.ts](src/main/ipc/pty/host-env/assembly.ts)
- [src/main/ipc/pty/host-env/opencode-config.ts](src/main/ipc/pty/host-env/opencode-config.ts)
- [src/main/ipc/pty/host-env/opencode-hook-installation.test.ts](src/main/ipc/pty/host-env/opencode-hook-installation.test.ts)
- [src/main/ipc/pty/host-env/pi-agent.ts](src/main/ipc/pty/host-env/pi-agent.ts)
- [src/main/ipc/pty/managed-data-account-spawn-environment.test.ts](src/main/ipc/pty/managed-data-account-spawn-environment.test.ts)
- [src/main/ipc/pty/spawn-options-assembly.ts](src/main/ipc/pty/spawn-options-assembly.ts)
- [src/main/ipc/repos.ts](src/main/ipc/repos.ts)
- [src/main/ipc/repos/project-host-setup-wsl-move-fence.test.ts](src/main/ipc/repos/project-host-setup-wsl-move-fence.test.ts)
- [src/main/ipc/repos/repo-catalog-handlers.ts](src/main/ipc/repos/repo-catalog-handlers.ts)
- [src/main/ipc/repos/repo-ipc-wsl-move-fence.test.ts](src/main/ipc/repos/repo-ipc-wsl-move-fence.test.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-account-list.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-account-list.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-discovery.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-discovery.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-fingerprint.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-fingerprint.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-listing-waiters.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-listing-waiters.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-lookup.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-lookup.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-models.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-models.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-scope.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-scope.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-service-contract.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-service-contract.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-snapshot.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-snapshot.ts)
- [src/main/providers/local-pty/local-pty-spawn-environment.ts](src/main/providers/local-pty/local-pty-spawn-environment.ts)
- [src/main/runtime/agent-session/environment/structured-agent-shell-environment-catalog.test.ts](src/main/runtime/agent-session/environment/structured-agent-shell-environment-catalog.test.ts)
- [src/main/runtime/agent-session/environment/structured-agent-shell-environment.ts](src/main/runtime/agent-session/environment/structured-agent-shell-environment.ts)
- [src/main/runtime/agent-session/installation/runtime-structured-agent-host.ts](src/main/runtime/agent-session/installation/runtime-structured-agent-host.ts)
- [src/main/runtime/agent-session/installation/structured-agent-runtime-metadata.ts](src/main/runtime/agent-session/installation/structured-agent-runtime-metadata.ts)
- [src/main/runtime/agent-session/installation/structured-agent-runtime-registration-types.ts](src/main/runtime/agent-session/installation/structured-agent-runtime-registration-types.ts)
- [src/main/runtime/agent-session/launch/structured-agent-availability.ts](src/main/runtime/agent-session/launch/structured-agent-availability.ts)
- [src/main/runtime/agent-session/launch/structured-agent-launch-support.ts](src/main/runtime/agent-session/launch/structured-agent-launch-support.ts)
- [src/main/runtime/construction/runtime-host-services.ts](src/main/runtime/construction/runtime-host-services.ts)
- [src/main/runtime/orca-runtime-tests/terminal-sleep-and-teardown-part-02.spec.ts](src/main/runtime/orca-runtime-tests/terminal-sleep-and-teardown-part-02.spec.ts)
- [src/main/runtime/orca-runtime-tests/terminal-sleep-and-teardown-part-03.spec.ts](src/main/runtime/orca-runtime-tests/terminal-sleep-and-teardown-part-03.spec.ts)
- [src/main/runtime/session-tabs/explicit-terminal-close-stops.ts](src/main/runtime/session-tabs/explicit-terminal-close-stops.ts)
- [src/main/runtime/session-tabs/paired-host-terminal-close.ts](src/main/runtime/session-tabs/paired-host-terminal-close.ts)
- [src/main/runtime/session-tabs/structured-session-account-home.ts](src/main/runtime/session-tabs/structured-session-account-home.ts)
- [src/main/runtime/session-tabs/structured-session-cli-writer-host.ts](src/main/runtime/session-tabs/structured-session-cli-writer-host.ts)
- [src/main/runtime/terminal/stop/exact-terminal-stop-liveness.test.ts](src/main/runtime/terminal/stop/exact-terminal-stop-liveness.test.ts)
- [src/main/runtime/terminal/stop/project-terminal-stop.ts](src/main/runtime/terminal/stop/project-terminal-stop.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-sleep-key.ts](src/main/runtime/terminal/stop/worktree-terminal-sleep-key.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-sleep-result.ts](src/main/runtime/terminal/stop/worktree-terminal-sleep-result.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-sleep.ts](src/main/runtime/terminal/stop/worktree-terminal-sleep.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-stop-options.ts](src/main/runtime/terminal/stop/worktree-terminal-stop-options.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-stop-targets.ts](src/main/runtime/terminal/stop/worktree-terminal-stop-targets.ts)
- [src/main/runtime/terminal/stop/worktree-terminal-stop.ts](src/main/runtime/terminal/stop/worktree-terminal-stop.ts)
- [src/packages/process-host/package.json](src/packages/process-host/package.json)
- [src/packages/process-host/src/growing-byte-buffer.test.ts](src/packages/process-host/src/growing-byte-buffer.test.ts)
- [src/packages/process-host/src/isolated-detached-spawn.test.ts](src/packages/process-host/src/isolated-detached-spawn.test.ts)
- [src/packages/process-host/src/isolated-detached-spawn.ts](src/packages/process-host/src/isolated-detached-spawn.ts)
- [src/packages/process-host/src/native-process-spawn.test.ts](src/packages/process-host/src/native-process-spawn.test.ts)
- [src/packages/process-host/src/posix-lsof-probe.test.ts](src/packages/process-host/src/posix-lsof-probe.test.ts)
- [src/packages/process-host/src/process-spec.ts](src/packages/process-host/src/process-spec.ts)
- [src/packages/process-host/src/process-tree-termination.test.ts](src/packages/process-host/src/process-tree-termination.test.ts)
- [src/packages/process-host/src/process-tree-termination.ts](src/packages/process-host/src/process-tree-termination.ts)
- [src/packages/process-host/src/run-process-bytes.test.ts](src/packages/process-host/src/run-process-bytes.test.ts)
- [src/packages/process-host/src/run-process-sync.ts](src/packages/process-host/src/run-process-sync.ts)
- [src/packages/process-host/src/run-process-termination-failure.test.ts](src/packages/process-host/src/run-process-termination-failure.test.ts)
- [src/packages/process-host/src/run-process-windows-tree-kill.test.ts](src/packages/process-host/src/run-process-windows-tree-kill.test.ts)
- [src/packages/process-host/src/run-process.test.ts](src/packages/process-host/src/run-process.test.ts)
- [src/packages/process-host/src/run-process.ts](src/packages/process-host/src/run-process.ts)
- [src/packages/process-host/src/windows-command-line.test.ts](src/packages/process-host/src/windows-command-line.test.ts)
- [src/packages/process-host/src/windows-tree-kill.test.ts](src/packages/process-host/src/windows-tree-kill.test.ts)
- [src/packages/process-host/src/windows-tree-kill.ts](src/packages/process-host/src/windows-tree-kill.ts)
- [src/shared/agent-launch/startup/parent-agent-session-env.ts](src/shared/agent-launch/startup/parent-agent-session-env.ts)

</details>



This page details the out-of-process daemon and relay architectural model in Orca, which underpins PTY (pseudo-terminal), filesystem, Git integration, and headless capabilities. It covers key provider interfaces, session management strategies, reliability gates, and selection logic between local, SSH, and remote-runtime providers.

---

## Overview

Orca splits core OS-interfacing capabilities into long-lived out-of-process services called **daemons** (local) and **relays** (remote). These processes expose stable JSON-RPC/NDJSON endpoints for terminal management (PTYs), virtual filesystem access, and Git operations. This decoupling supports headless operation via `orcad`, smooth desktop/mobile UI integration, and reliable session persistence.

**Key components:**

- **Daemon (local)**: Electron main process or standalone invocation spawns and communicates with a long-lived local daemon process (`DaemonServer`) that handles PTY and filesystem/Git operations off the main thread [src/main/daemon/daemon-server.ts:32-73]().
- **Relay (remote)**: A lightweight daemon-like relay runs on remote machines accessed over SSH. It proxies similar PTY, FS, and Git abstractions over SSH exec/stderr/stdout multiplexing, exposing JSON-RPC [src/relay/pty-handler.ts:1-145]().
- **Providers**: Abstract interfaces implemented by different subsystems that encapsulate PTY (`IPtyProvider`), Git, and FS functionality [src/main/providers/local-pty-provider.ts:64-64](), [src/main/daemon/daemon-pty-adapter.ts:17-65]().
- **Session Management**: The system manages session lifecycles robustly through `TerminalHost` and `Session` to reconnect broken channels, track live terminals, and clean up stale sessions [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/session.ts:24-97]().
- **Reliability Gates**: Critical lifecycle aspects are guarded by health probes such as `checkPtySpawnHealth` and recovery logic to ensure daemon survivability and recovery [src/main/daemon/pty-subprocess.ts:41-61]().

Sources: [src/main/daemon/daemon-server.ts:32-73](), [src/main/daemon/daemon-pty-adapter.ts:17-65](), [src/main/providers/local-pty-provider.ts:64-64](), [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/session.ts:24-97](), [src/main/daemon/pty-subprocess.ts:41-61]()

---

## 1. Daemon and Relay Model

### 1.1 Daemon

The local daemon runs as a separate Node.js process (`daemon-entry.ts`) providing key capabilities asynchronously. It manages PTYs, filesystem, and Git/GitHub operations with the following features:

- **IPC Communication**: The daemon exposes a Unix domain socket (or a Windows named pipe) endpoint authenticated via a token file (`daemon-entry.ts`). Clients connect and communicate using a framed NDJSON protocol [src/main/daemon/daemon-server.ts:105-154](), [src/main/daemon/daemon-entry.ts:1-50]().
- **PTY Management**: The `TerminalHost` within the daemon manages `Session` objects that own the lifecycle of `node-pty` subprocesses [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/session.ts:24-97]().
- **Headless Runtime (`orcad`)**: The runtime can be served without Electron via `orcad`, establishing identical RPC and PTY control semantics for headless or remote container deployments [src/main/orcad/orcad-entry.ts:1-70]().
- **Resilience**: The system includes health probes for both the macOS system resolver and PTY spawn health to detect "wedged" states [src/main/daemon/pty-subprocess.ts:41-61]().

Sources: [src/main/daemon/daemon-server.ts:105-154](), [src/main/daemon/daemon-entry.ts:1-50](), [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/session.ts:24-97](), [src/main/orcad/orcad-entry.ts:1-70](), [src/main/daemon/pty-subprocess.ts:41-61]()

### 1.2 Relay

The relay runs as a remote JSON-RPC server over SSH exec channels, allowing consistent APIs for remote terminal access:

- **PTY Adapter & Handlers**: The `DaemonPtyAdapter` tracks PTY incarnation IDs, initial working directories, and buffers output to handle reconnection without data loss [src/main/daemon/daemon-pty-adapter.ts:17-65]().
- **Flow Control**: Implements producer-side flow control (`pauseProducer`/`resumeProducer`) to prevent remote PTYs from flooding the SSH transport [src/main/daemon/types.ts:138-156](), [src/main/daemon/session.ts:170-173]().
- **Replay & Recovery**: Supports recovery protocols to allow a client to resume a session by specifying the last accepted state or incarnation identity [src/main/daemon/daemon-pty-adapter.ts:126-164]().

Sources: [src/main/daemon/daemon-pty-adapter.ts:17-164](), [src/main/daemon/types.ts:138-156](), [src/main/daemon/session.ts:170-173]()

---

## 2. Provider Selection and Mapping

### Natural Language to Code Entity Mapping (Subsystem Architecture)

This diagram associates high-level system concepts with the specific classes and files that implement them.

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Daemon["Out-of-process daemon"]
    NL_Relay["SSH Relay / Remote PTY"]
    NL_Provider["Provider Interfaces"]
    NL_Session["PTY Session Lifecycle"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CODE_DaemonServer["DaemonServer (src/main/daemon/daemon-server.ts)"]
    CODE_PtyAdapter["DaemonPtyAdapter (src/main/daemon/daemon-pty-adapter.ts)"]
    CODE_IPtyProvider["IPtyProvider (src/main/providers/pty-provider-contract.ts)"]
    CODE_Session["Session (src/main/daemon/session.ts)"]
    CODE_Subprocess["createPtySubprocess (src/main/daemon/pty-subprocess.ts)"]
  end

  NL_Daemon --- CODE_DaemonServer
  NL_Relay --- CODE_PtyAdapter
  NL_Provider --- CODE_IPtyProvider
  NL_Session --- CODE_Session
  NL_Session --- CODE_Subprocess
```
Sources: [src/main/daemon/daemon-server.ts:32-48](), [src/main/daemon/daemon-pty-adapter.ts:17-65](), [src/main/daemon/session.ts:24-97](), [src/main/daemon/pty-subprocess.ts:70-116]()

### Natural Language to Code Entity Mapping (Domain Abstractions)

This diagram links provider abstractions to their respective interface contracts.

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Pty["PTY Domain"]
    NL_Local["Local PTY Execution"]
    NL_DaemonAdapter["Daemon PTY Adapter"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CODE_PtyContract["IPtyProvider (src/main/providers/pty-provider-contract.ts)"]
    CODE_LocalProvider["LocalPtyProvider (src/main/providers/local-pty-provider.ts)"]
    CODE_DaemonAdapter["DaemonPtyAdapter (src/main/daemon/daemon-pty-adapter.ts)"]
    CODE_HeadlessEmulator["HeadlessEmulator (src/main/daemon/headless-emulator.ts)"]
  end

  NL_Pty --- CODE_PtyContract
  NL_Local --- CODE_LocalProvider
  NL_DaemonAdapter --- CODE_DaemonAdapter
  CODE_PtyContract --- CODE_HeadlessEmulator
```
Sources: [src/main/providers/local-pty-provider.ts:64-64](), [src/main/daemon/daemon-pty-adapter.ts:17-17](), [src/main/daemon/headless-emulator.ts:63-63]()

### Provider Selection Logic

Orca dynamically selects the appropriate implementation of the domain interfaces based on the target environment.

| Context | Selected Provider | Description |
| :--- | :--- | :--- |
| **Local (Direct)** | `LocalPtyProvider` | Uses `node-pty` directly in the local process space [src/main/providers/local-pty-provider.ts:64-83](). |
| **Local (Daemon)** | `DaemonPtyAdapter` | Proxies requests to the out-of-process `DaemonServer` via NDJSON socket transport [src/main/daemon/daemon-pty-adapter.ts:17-65](). |
| **Remote (SSH / Runtime)** | `DaemonPtyAdapter` / Relay | Manages PTYs and runtime operations on a remote host over SSH or runtime RPC [src/main/daemon/daemon-pty-adapter.ts:17-17](), [src/main/orcad/orcad-entry.ts:1-70](). |

Sources: [src/main/providers/local-pty-provider.ts:64-83](), [src/main/daemon/daemon-pty-adapter.ts:17-65](), [src/main/orcad/orcad-entry.ts:1-70]()

---

## 3. PTY Subprocess Lifecycle and Headless Emulator

The creation of a PTY involves environment normalization, shell launch planning, and health preflights.

```mermaid
sequenceDiagram
    participant Adapter as DaemonPtyAdapter
    participant Server as DaemonServer
    participant Host as TerminalHost
    participant Sub as pty-subprocess
    
    Adapter->>Server: createOrAttach (JSON-RPC)
    Server->>Host: createOrAttach()
    Host->>Sub: createPtySubprocess(opts)
    Note over Sub: normalizePtySize()
    Note over Sub: createDaemonPtyEnvironment()
    Sub->>Sub: preflightPtySpawn()
    Sub->>Sub: spawnNativeDaemonPty()
    Sub-->>Host: SubprocessHandle
    Host-->>Server: CreateOrAttachResult
    Server-->>Adapter: Success (Session ID)
```
Sources: [src/main/daemon/pty-subprocess.ts:70-116](), [src/main/daemon/terminal-host.ts:69-126](), [src/main/daemon/daemon-server.ts:32-158](), [src/main/daemon/daemon-pty-adapter.ts:17-65]()

### Key Functions in Spawn and Emulation Flow
- `createDaemonPtyEnvironment`: Prepares the environment object, including specialized Orca variables [src/main/daemon/pty-subprocess.ts:72-72]().
- `preflightPtySpawn`: Validates the working directory and checks for cancellation before the native spawn occurs [src/main/daemon/pty-subprocess.ts:75-80]().
- `spawnNativeDaemonPty`: The platform-specific call to `node-pty.spawn` [src/main/daemon/pty-subprocess.ts:87-96]().
- `HeadlessEmulator`: Wraps `@xterm/headless` and serialize addons on the daemon side to maintain session snapshots, cursor attributes, and replay states without a GUI renderer [src/main/daemon/headless-emulator.ts:63-109]().

Sources: [src/main/daemon/pty-subprocess.ts:70-116](), [src/main/daemon/headless-emulator.ts:63-109]()

---

## 4. Reliability, Session Recovery, and Health Monitoring

### 4.1 Health Monitoring
The daemon periodically runs `checkPtySpawnHealth` which executes a probe to ensure the native PTY system is still capable of spawning new processes, allowing for retries before throwing a terminal error [src/main/daemon/pty-subprocess.ts:41-61](). Additionally, adapters query async IO health via `getAsyncIoHealth` [src/main/daemon/daemon-pty-adapter.ts:18-42]().

Sources: [src/main/daemon/pty-subprocess.ts:41-61](), [src/main/daemon/daemon-pty-adapter.ts:18-42]()

### 4.2 Session Continuity
The `TerminalHost` class in the daemon acts as the coordinator for terminal instances, handling lifecycle management, command execution, and reaps [src/main/daemon/terminal-host.ts:40-75]().
- **Output Pipeline & Batching**: Buffers and batches data to the client efficiently via `DaemonStreamDataBatcher` [src/main/daemon/daemon-server.ts:38-109]().
- **Session Controller**: Manages state transitions (`created`, `spawning`, `running`, `exiting`, `exited`) and handles cleanup via `Session` [src/main/daemon/session.ts:24-97]().
- **Startup Ingress**: Manages authority over the PTY during the initial shell prompt sequence [src/main/daemon/daemon-pty-adapter.ts:117-127]().

Sources: [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/daemon-server.ts:38-109](), [src/main/daemon/session.ts:24-97](), [src/main/daemon/daemon-pty-adapter.ts:117-127]()

### 4.3 Flow Control
To prevent overwhelming the transport layer, Orca implements `pauseProducer` and `resumeProducer`. When paused, the daemon stops reading from the PTY file descriptor, causing the child process to block once its own output buffers are full [src/main/daemon/types.ts:138-156](), [src/main/daemon/session.ts:170-173]().

Sources: [src/main/daemon/types.ts:138-156](), [src/main/daemon/session.ts:170-173]()

---

## 5. Implementation Summary

| Interface / Class | File Path | Key Role |
| :--- | :--- | :--- |
| `IPtyProvider` | `src/main/providers/pty-provider-contract.ts` | The core aggregate contract for all PTY implementations [src/main/providers/pty-provider-contract.ts:1-50]() |
| `LocalPtyProvider` | `src/main/providers/local-pty-provider.ts` | Main-process direct implementation using local `node-pty` [src/main/providers/local-pty-provider.ts:64-83]() |
| `DaemonPtyAdapter` | `src/main/daemon/daemon-pty-adapter.ts` | Client-side adapter connecting to the local daemon or remote relay [src/main/daemon/daemon-pty-adapter.ts:17-65]() |
| `DaemonServer` | `src/main/daemon/daemon-server.ts` | The JSON-RPC/NDJSON server for the local daemon process [src/main/daemon/daemon-server.ts:32-73]() |
| `TerminalHost` | `src/main/daemon/terminal-host.ts` | Manages PTY sessions, attachments, and tombstones in daemon [src/main/daemon/terminal-host.ts:40-75]() |
| `Session` | `src/main/daemon/session.ts` | Owns terminal process execution state, pipelines, and readiness [src/main/daemon/session.ts:24-97]() |
| `HeadlessEmulator` | `src/main/daemon/headless-emulator.ts` | Headless terminal model using `@xterm/headless` for state tracking [src/main/daemon/headless-emulator.ts:63-109]() |
| `createPtySubprocess` | `src/main/daemon/pty-subprocess.ts` | Logic for spawning native PTY processes with preflight checks [src/main/daemon/pty-subprocess.ts:70-116]() |

Sources: [src/main/providers/pty-provider-contract.ts:1-50](), [src/main/providers/local-pty-provider.ts:64-83](), [src/main/daemon/daemon-pty-adapter.ts:17-65](), [src/main/daemon/daemon-server.ts:32-73](), [src/main/daemon/terminal-host.ts:40-75](), [src/main/daemon/session.ts:24-97](), [src/main/daemon/headless-emulator.ts:63-109](), [src/main/daemon/pty-subprocess.ts:70-116]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/build-plugins/cli-main-entry-names.ts](config/build-plugins/cli-main-entry-names.ts)
- [config/build-plugins/rollup-warning-filter.ts](config/build-plugins/rollup-warning-filter.ts)
- [config/electron-builder.config.cjs](config/electron-builder.config.cjs)
- [config/scripts/development/launch/run-electron-vite-dev.mjs](config/scripts/development/launch/run-electron-vite-dev.mjs)
- [config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs](config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs)
- [config/scripts/web-build/execution/run-vite-web-build.mjs](config/scripts/web-build/execution/run-vite-web-build.mjs)
- [docs/reference/plugin-authoring.md](docs/reference/plugin-authoring.md)
- [docs/reference/plugin-host-api.md](docs/reference/plugin-host-api.md)
- [docs/reference/plugin-listing-policy.md](docs/reference/plugin-listing-policy.md)
- [docs/reference/plugin-manifest.md](docs/reference/plugin-manifest.md)
- [docs/schemas/plugins/orca-plugin.v2.schema.json](docs/schemas/plugins/orca-plugin.v2.schema.json)
- [docs/site/content/docs/telemetry.mdx](docs/site/content/docs/telemetry.mdx)
- [electron.vite.config.ts](electron.vite.config.ts)
- [resources/plugins/declarative/orca-test-hooks.mjs](resources/plugins/declarative/orca-test-hooks.mjs)
- [resources/plugins/declarative/orca-testing.mjs](resources/plugins/declarative/orca-testing.mjs)
- [resources/plugins/declarative/orca.d.ts](resources/plugins/declarative/orca.d.ts)
- [resources/plugins/types/orca-host.d.ts](resources/plugins/types/orca-host.d.ts)
- [skill-guides/orca-cli/references/plugins.md](skill-guides/orca-cli/references/plugins.md)
- [skill-guides/orca-plugin-authoring.md](skill-guides/orca-plugin-authoring.md)
- [skill-guides/orca-plugin-authoring/references/cli.md](skill-guides/orca-plugin-authoring/references/cli.md)
- [skill-guides/orca-plugin-authoring/references/events.md](skill-guides/orca-plugin-authoring/references/events.md)
- [skill-guides/orca-plugin-authoring/references/host-api.md](skill-guides/orca-plugin-authoring/references/host-api.md)
- [skill-guides/orca-plugin-authoring/references/manifest.md](skill-guides/orca-plugin-authoring/references/manifest.md)
- [skill-guides/orca-plugin-authoring/references/recipes.md](skill-guides/orca-plugin-authoring/references/recipes.md)
- [skill-guides/orca-plugin-authoring/references/workflow.md](skill-guides/orca-plugin-authoring/references/workflow.md)
- [src/cli/plugins/authoring/plugin-folder-validation.ts](src/cli/plugins/authoring/plugin-folder-validation.ts)
- [src/cli/specs/plugin-view.ts](src/cli/specs/plugin-view.ts)
- [src/cli/specs/plugin.ts](src/cli/specs/plugin.ts)
- [src/main/ipc/plugin-marketplaces.test.ts](src/main/ipc/plugin-marketplaces.test.ts)
- [src/main/ipc/plugin-marketplaces.ts](src/main/ipc/plugin-marketplaces.ts)
- [src/main/ipc/plugins-panel-document-lifetime.test.ts](src/main/ipc/plugins-panel-document-lifetime.test.ts)
- [src/main/ipc/plugins.ts](src/main/ipc/plugins.ts)
- [src/main/ipc/telemetry.ts](src/main/ipc/telemetry.ts)
- [src/main/plugins/appearance/plugin-appearance.test.ts](src/main/plugins/appearance/plugin-appearance.test.ts)
- [src/main/plugins/artifacts/plugin-contained-artifact.ts](src/main/plugins/artifacts/plugin-contained-artifact.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.test.ts](src/main/plugins/artifacts/plugin-host-call-validation.test.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.ts](src/main/plugins/artifacts/plugin-host-call-validation.ts)
- [src/main/plugins/catalog/plugin-auto-updater.ts](src/main/plugins/catalog/plugin-auto-updater.ts)
- [src/main/plugins/catalog/plugin-community-marketplace-seed.ts](src/main/plugins/catalog/plugin-community-marketplace-seed.ts)
- [src/main/plugins/catalog/plugin-marketplace-install-origin.ts](src/main/plugins/catalog/plugin-marketplace-install-origin.ts)
- [src/main/plugins/catalog/plugin-marketplace-installer.test.ts](src/main/plugins/catalog/plugin-marketplace-installer.test.ts)
- [src/main/plugins/catalog/plugin-marketplace-installer.ts](src/main/plugins/catalog/plugin-marketplace-installer.ts)
- [src/main/plugins/catalog/plugin-marketplace-service.ts](src/main/plugins/catalog/plugin-marketplace-service.ts)
- [src/main/plugins/catalog/plugin-marketplace-shared-refresh.ts](src/main/plugins/catalog/plugin-marketplace-shared-refresh.ts)
- [src/main/plugins/catalog/plugin-marketplace-store.ts](src/main/plugins/catalog/plugin-marketplace-store.ts)
- [src/main/plugins/panels/plugin-panel-bridge.ts](src/main/plugins/panels/plugin-panel-bridge.ts)
- [src/main/plugins/workers/host-api/plugin-host-method-bindings.ts](src/main/plugins/workers/host-api/plugin-host-method-bindings.ts)
- [src/main/plugins/workers/host-api/plugin-host-methods.ts](src/main/plugins/workers/host-api/plugin-host-methods.ts)
- [src/main/plugins/workers/host-api/plugin-host-runtime-call.ts](src/main/plugins/workers/host-api/plugin-host-runtime-call.ts)
- [src/main/telemetry/plugin-install-telemetry.test.ts](src/main/telemetry/plugin-install-telemetry.test.ts)
- [src/main/telemetry/plugin-install-telemetry.ts](src/main/telemetry/plugin-install-telemetry.ts)
- [src/shared/plugins/authoring/plugin-host-typings.ts](src/shared/plugins/authoring/plugin-host-typings.ts)
- [src/shared/plugins/capabilities/plugin-capabilities.ts](src/shared/plugins/capabilities/plugin-capabilities.ts)
- [src/shared/plugins/declarative/testing/testing-host.ts](src/shared/plugins/declarative/testing/testing-host.ts)
- [src/shared/plugins/installation/plugin-host-version.ts](src/shared/plugins/installation/plugin-host-version.ts)
- [src/shared/plugins/workers/plugin-host-api-1-8.ts](src/shared/plugins/workers/plugin-host-api-1-8.ts)
- [src/shared/plugins/workers/plugin-host-api-1-9.ts](src/shared/plugins/workers/plugin-host-api-1-9.ts)
- [src/shared/plugins/workers/plugin-host-api-appearance.ts](src/shared/plugins/workers/plugin-host-api-appearance.ts)
- [src/shared/plugins/workers/plugin-host-api-editor-typography.ts](src/shared/plugins/workers/plugin-host-api-editor-typography.ts)
- [src/shared/plugins/workers/plugin-host-api-panel-methods.ts](src/shared/plugins/workers/plugin-host-api-panel-methods.ts)
- [src/shared/plugins/workers/plugin-host-api-reference-doc.ts](src/shared/plugins/workers/plugin-host-api-reference-doc.ts)
- [src/shared/plugins/workers/plugin-host-api-worker-actions.ts](src/shared/plugins/workers/plugin-host-api-worker-actions.ts)
- [src/shared/plugins/workers/plugin-host-api-workspace-methods.ts](src/shared/plugins/workers/plugin-host-api-workspace-methods.ts)
- [src/shared/plugins/workers/plugin-host-api.ts](src/shared/plugins/workers/plugin-host-api.ts)
- [vite.web.config.ts](vite.web.config.ts)

</details>



This page documents the Orca plugin subsystem, covering the version 2 plugin manifest format (`orca-plugin.json`), execution profiles, capability gates, worker and panel sandboxing architectures, marketplace installation and trust verification pipelines, the internal event bus, host API dispatch mechanisms, and reference implementations.

---

## 1. Plugin Manifest Format & Execution Profiles

Orca extensions and plugins define their metadata, entry points, execution boundaries, and contributions via structured manifests adhering to schema version 2 (`docs/schemas/plugins/orca-plugin.v2.schema.json`) [docs/schemas/plugins/orca-plugin.v2.schema.json:1-19]().

*   **Execution Profiles**: Manifests declare an `execution` level that governs the maximum authority required, enforcing the principle of least privilege [docs/schemas/plugins/orca-plugin.v2.schema.json:20-33](), [docs/reference/plugin-authoring.md:46-61]():
    *   `data`: Restrictive profile for themes, syntax highlighters, icon packs, and localization translation catalogs.
    *   `declarative`: Enables static command mappings, keybinding shortcuts, and workflow recipes.
    *   `sandboxed-ui`: Provisions UI panels and custom editor views inside isolated web frames interacting through `window.orca` [docs/reference/plugin-authoring.md:52-57]().
    *   `trusted-worker`: Full-access profile executing a dedicated Node.js worker process (`main`), supporting background event listeners, stateful services, and agent hooks [docs/reference/plugin-authoring.md:58-61]().
*   **Identity & Publisher Derivation**: Plugin IDs are kebab-case strings (`id`) [docs/schemas/plugins/orca-plugin.v2.schema.json:34-43](). Install identity resolves to `<publisher>.<id>`, where Orca automatically derives the publisher from the repository owner (e.g., repository owners on GitHub become the publisher namespace) [docs/reference/plugin-authoring.md:23-33](). Reserved namespaces (such as `stablyai`, `official`, `anthropic`, `openai`, `github`, or any prefix starting with `orca`) are restricted to official catalogs [docs/schemas/plugins/orca-plugin.v2.schema.json:44-54]().
*   **Version Constraints**: `engines.orca` dictates the minimum host version required (e.g., `>=1.4.245`), preventing incompatible hosts from loading newer manifests [docs/schemas/plugins/orca-plugin.v2.schema.json:151-170]().

Sources: [docs/schemas/plugins/orca-plugin.v2.schema.json:1-33](), [docs/schemas/plugins/orca-plugin.v2.schema.json:151-178](), [docs/reference/plugin-authoring.md:11-64]()

---

## 2. Capability Gates and Security Model

Orca enforces strict authorization boundaries over every host method invocation and state mutation:

*   **Strict Parameter Validation**: All host method parameters are validated against strict JSON schemas prior to execution; unexpected or unknown fields are rejected with `invalid_params` rather than silently ignored [docs/reference/plugin-host-api.md:5-8]().
*   **Capability Enforcement**: Methods require explicit capability grants declared in the manifest (e.g., `workspace:read`, `terminal:send`, `storage:own`, `secrets:own`) and explicitly approved by the user upon installation [docs/reference/plugin-host-api.md:7-9]().
*   **Audit Logging**: State-mutating calls and capability accesses are recorded in the system audit log under namespaces structured as `plugin:<publisher>.<id>` [docs/reference/plugin-host-api.md:7-8]().
*   **Transient User Activation**: Privileged operations such as `shell.openExternal` and `files.saveAs` require transient user interaction (e.g., a recent mouse click or key press in the calling frame) and enforce strict rate limits [docs/reference/plugin-host-api.md:9-10]().

Sources: [docs/reference/plugin-host-api.md:5-10](), [resources/plugins/types/orca-host.d.ts:25-35]()

---

## 3. Worker and Panel Sandboxing

Execution surfaces are strictly partitioned to safeguard the host application from untrusted plugin code:

*   **Out-of-Process Workers**: Plugins requesting the `trusted-worker` profile execute their `main` script in an isolated out-of-process Node.js runtime [docs/reference/plugin-authoring.md:58-61](). Workers communicate exclusively through serialized IPC mechanisms and expose APIs via `activate(orca)` [skill-guides/orca-plugin-authoring/references/host-api.md:9]().
*   **Isolated UI Frames (`window.orca`)**: Panels and custom editors operate inside sandboxed frames where global access is limited to a frozen, read-only `window.orca` bridge object [docs/reference/plugin-authoring.md:66-70](). Direct DOM or Node bindings are unavailable [docs/reference/plugin-authoring.md:66-70]().
*   **Theme Integration**: Host appearance variables (such as `--orca-background`, `--orca-foreground`, `--orca-primary`) are dynamically injected into UI panels via CSS custom properties, ensuring theme consistency without exposing native style contexts [docs/reference/plugin-authoring.md:55-57](), [skill-guides/orca-plugin-authoring/references/host-api.md:45-69]().

Sources: [docs/reference/plugin-authoring.md:52-84](), [skill-guides/orca-plugin-authoring/references/host-api.md:9-11](), [skill-guides/orca-plugin-authoring/references/host-api.md:45-69]()

---

## 4. Marketplace Install and Trust Pipeline

The plugin marketplace layer manages discovery, installation pinning, cryptographic verification, and updates across registered catalog sources.

*   **Catalog Services**: `PluginMarketplaceService` maintains repository registry indexes and cached listings, seeding official and community repositories when enabled [src/main/ipc/plugin-marketplaces.ts:82-90]().
*   **Installation & Approval**: `PluginMarketplaceInstaller` previews and downloads plugin releases, while `installCatalogReleaseWithApproval` coordinates user consent acquisition before activation [src/main/ipc/plugin-marketplaces.ts:111-128]().
*   **Commit Locking**: Installs enforce commit pinning (`PLUGIN_COMMIT_PATTERN`) and expected cryptographic fingerprints to ensure reproducibility and prevent supply chain tampering [src/main/ipc/plugin-marketplaces.ts:44-53]().

### Diagram: Marketplace Installation Pipeline
```mermaid
graph TD
    A["RendererCatalogUI"] -->|"ipcRenderer.invoke('plugins:installMarketplacePlugin', args)"| B["src/main/ipc/plugin-marketplaces.ts"]
    B --> C["installCatalogReleaseWithApproval"]
    C --> D["PluginMarketplaceInstaller"]
    D --> E["applyPluginConsent"]
    E --> F["StorePersistence"]
```
Sources: [src/main/ipc/plugin-marketplaces.ts:58-128]()

---

## 5. Event Bus and Host API

Plugins interact with host services through a typed RPC and event bus architecture bridging workers, frames, and main process handlers.

*   **Host Method Dispatch**: Renderer panels forward host calls via `plugins:frameHostCall`, where `src/main/ipc/plugins.ts` validates permissions, surfaces, and capability requirements before executing methods [src/main/ipc/plugins.ts:158-159]().
*   **Worker-Panel Protocol**: Plugins with both workers and UI panels define typed contracts (`PluginRequests` and `PluginPanelEvents`), allowing panels to invoke worker handlers via `plugin.request` and receive push notifications via event subscriptions [skill-guides/orca-plugin-authoring/references/recipes.md:12-21]().

### Diagram: Plugin Host API Dispatch Bridge
```mermaid
graph TD
    A["RendererPanel"] -->|"window.orca.host.call"| B["ipcMain.handle('plugins:frameHostCall', handler)"|
    B --> C["src/main/ipc/plugins.ts"]
    C --> D["PluginService"]
    D --> E["src/main/plugins/workers/host-api/plugin-host-methods.ts"]
    E --> F["HostMethodExecution"]
```
Sources: [src/main/ipc/plugins.ts:158-159](), [src/main/plugins/workers/host-api/plugin-host-methods.ts:1-20]()

---

## 6. Reference Implementations and Bundled Resources

Orca includes reference implementations and built-in fixtures under `resources/plugins/launch` and `examples/plugins` [config/electron-builder.config.cjs:156-160](), [docs/reference/plugin-authoring.md:17-22]().

*   **Bundled Launch Resources**: Essential plugins are bundled directly into application resources at packaging time to guarantee availability during initial boot [config/electron-builder.config.cjs:156-160]().
*   **Example Plugins**: Reference plugins such as `orca-gleam-syntax`, `hello-tsx`, `hello-worker-panel`, and `hello-orca` demonstrate syntax contributions, sandboxed UI panels, and trusted worker event processing [docs/reference/plugin-authoring.md:17-22]().
*   **Type Generation**: Authoring type definitions (`orca-host.d.ts`) are automatically generated from core schemas to provide static typing for plugin developers [skill-guides/orca-plugin-authoring/references/host-api.md:1-3](), [resources/plugins/types/orca-host.d.ts:1-3]().

Sources: [config/electron-builder.config.cjs:156-160](), [docs/reference/plugin-authoring.md:17-22](), [skill-guides/orca-plugin-authoring/references/host-api.md:1-3](), [resources/plugins/types/orca-host.d.ts:1-3]()

---

# Page: WSL & Windows Host Integration

# WSL & Windows Host Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/preflight-cli-platforms.yml](.github/workflows/preflight-cli-platforms.yml)
- [cloud/packages/cloud-database/src/cloud-notifications.test.ts](cloud/packages/cloud-database/src/cloud-notifications.test.ts)
- [cloud/packages/postgres-schema/src/schema-lock-target.test.ts](cloud/packages/postgres-schema/src/schema-lock-target.test.ts)
- [config/flaky-test-pattern-baseline.txt](config/flaky-test-pattern-baseline.txt)
- [config/reliability-gates.jsonc](config/reliability-gates.jsonc)
- [config/scripts/ci/sharding/ci-shard-timings.json](config/scripts/ci/sharding/ci-shard-timings.json)
- [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs](config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs)
- [src/main/ephemeral-vm/pending-vm-checkouts.ts](src/main/ephemeral-vm/pending-vm-checkouts.ts)
- [src/main/ipc/wsl/wsl-host-handlers-user-actions.test.ts](src/main/ipc/wsl/wsl-host-handlers-user-actions.test.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts)
- [src/main/network/best-effort-socket-type-of-service.test.ts](src/main/network/best-effort-socket-type-of-service.test.ts)
- [src/main/network/best-effort-socket-type-of-service.ts](src/main/network/best-effort-socket-type-of-service.ts)
- [src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts](src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts)
- [src/main/runtime/construction/orca-runtime.test.ts](src/main/runtime/construction/orca-runtime.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-hosts.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-hosts.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-link.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-link.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.test.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.integration.test.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.integration.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.test.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts)
- [src/main/runtime/orchestration/db/contract-constants.ts](src/main/runtime/orchestration/db/contract-constants.ts)
- [src/main/runtime/orchestration/db/lifecycle-transition.test.ts](src/main/runtime/orchestration/db/lifecycle-transition.test.ts)
- [src/main/runtime/orchestration/db/lifecycle-transition.ts](src/main/runtime/orchestration/db/lifecycle-transition.ts)
- [src/main/runtime/orchestration/db/maintenance/orchestration-db-maintenance.ts](src/main/runtime/orchestration/db/maintenance/orchestration-db-maintenance.ts)
- [src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.test.ts](src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.test.ts)
- [src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.ts](src/main/runtime/orchestration/db/maintenance/settled-chat-output-copy-prune.ts)
- [src/main/runtime/orchestration/db/orchestration-db.ts](src/main/runtime/orchestration/db/orchestration-db.ts)
- [src/main/runtime/orchestration/db/remaining-dispatch-statement-compilation.test.ts](src/main/runtime/orchestration/db/remaining-dispatch-statement-compilation.test.ts)
- [src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts](src/main/runtime/orchestration/db/runtime-orchestration-database-access.ts)
- [src/main/runtime/orchestration/db/schema/create-core-tables-sql.ts](src/main/runtime/orchestration/db/schema/create-core-tables-sql.ts)
- [src/main/runtime/orchestration/db/schema/migrate.ts](src/main/runtime/orchestration/db/schema/migrate.ts)
- [src/main/runtime/orchestration/db/schema/structured-worker-orca-session-backfill.ts](src/main/runtime/orchestration/db/schema/structured-worker-orca-session-backfill.ts)
- [src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.ts](src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.ts)
- [src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-reconciliation.ts](src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-reconciliation.ts)
- [src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-runtime.ts](src/main/runtime/orchestration/terminal-authority/release/worker-terminal-release-runtime.ts)
- [src/main/runtime/orchestration/terminal-authority/runtime-legacy-worker-terminal-recovery-persistence.ts](src/main/runtime/orchestration/terminal-authority/runtime-legacy-worker-terminal-recovery-persistence.ts)
- [src/main/runtime/orchestration/workers/approvals/worker-approval-report.ts](src/main/runtime/orchestration/workers/approvals/worker-approval-report.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts)
- [src/main/runtime/rpc/server/runtime-rpc-pairing.ts](src/main/runtime/rpc/server/runtime-rpc-pairing.ts)
- [src/main/speech/openai-compatible-speech-provider-store.test.ts](src/main/speech/openai-compatible-speech-provider-store.test.ts)
- [src/main/startup/configure-process.test.ts](src/main/startup/configure-process.test.ts)
- [src/main/startup/configure-process.ts](src/main/startup/configure-process.ts)
- [src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts](src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts)
- [src/main/startup/windows-startup/windows-user-data-acl.test.ts](src/main/startup/windows-startup/windows-user-data-acl.test.ts)
- [src/main/workspaces/creation/worktree-create-in-flight.test.ts](src/main/workspaces/creation/worktree-create-in-flight.test.ts)
- [src/main/wsl/execution/wsl-command-channel.test.ts](src/main/wsl/execution/wsl-command-channel.test.ts)
- [src/main/wsl/host-lifecycle/wsl-host-gate.ts](src/main/wsl/host-lifecycle/wsl-host-gate.ts)
- [src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx](src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts](src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts](src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts](src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts)
- [src/shared/mcp/configuration/mcp-config.test.ts](src/shared/mcp/configuration/mcp-config.test.ts)
- [src/shared/wsl-move/wsl-move-storage-dispositions.ts](src/shared/wsl-move/wsl-move-storage-dispositions.ts)
- [tests/e2e/helpers/paired-mobile-client.ts](tests/e2e/helpers/paired-mobile-client.ts)
- [tests/e2e/helpers/settings-pane-visits.ts](tests/e2e/helpers/settings-pane-visits.ts)
- [tests/e2e/helpers/workspace-layout-oracle-stream.ts](tests/e2e/helpers/workspace-layout-oracle-stream.ts)
- [tests/e2e/helpers/wsl-host-fake-desktop.ts](tests/e2e/helpers/wsl-host-fake-desktop.ts)
- [tests/e2e/wsl-host-no-background-boot.spec.ts](tests/e2e/wsl-host-no-background-boot.spec.ts)
- [tests/e2e/wsl-host-paired-phone.spec.ts](tests/e2e/wsl-host-paired-phone.spec.ts)
- [tests/e2e/wsl-move-dialog.spec.ts](tests/e2e/wsl-move-dialog.spec.ts)

</details>



This page covers the Windows-specific subsystems within Orca, focusing on Windows Subsystem for Linux (WSL) distro discovery, guest agent hook relays, cross-environment storage and move dispositions, and native Windows ConPTY terminal integration alongside Windows ACL permission hardening.

---

## 1. WSL Distro Discovery & Host Integration

Orca discovers installed WSL distributions via host execution queries (`wsl.exe -l -v`) and mounts them into the workspace catalog as first-class runtime environments. The main process scans available distributions during startup to configure path resolution, environment variable injection, and remote execution bridges.

```mermaid
graph TD
    A["MainProcessStartup"] --> B["WslDistroDiscovery"]
    B --> C["wsl.exe -l -v"]
    C --> D["ParseDistroList"]
    D --> E["RegisterWslRuntimeEnvironments"]
    E --> F["WslHostCatalog"]
    
    subsources["Sources: .github/workflows/preflight-cli-platforms.yml:1-52"]
    style subsources fill:none,stroke:none
```
Sources: `.github/workflows/preflight-cli-platforms.yml:1-52`

WSL host integration allows users to run worktrees directly inside Linux distros from a Windows desktop host, bridging filesystem paths, environment variables, and toolchains transparently.

---

## 2. WSL-Guest Agent Hook Relay & Transport

When AI agents execute inside a WSL guest distribution, they emit lifecycle events, telemetry, and hooks that must reach the Windows host orchestrator or local daemon. Orca establishes a wsl-guest agent hook transport channel that relays messages across the VM barrier.

```mermaid
graph TD
    A["WslGuestAgent"] -->| "HTTP/Unix Socket Hook" | B["WslGuestRelayAdapter"]
    B -->| "NamedPipe/TCP Bridge" | C["WindowsHostDaemon"]
    C --> D["OrchestrationDb"]
    
    subsources["Sources: config/flaky-test-pattern-baseline.txt:43-43"]
    style subsources fill:none,stroke:none
```
Sources: `config/flaky-test-pattern-baseline.txt:43-43`

The relay transport translates guest loopback traffic into host-compatible IPC payloads, ensuring real-time state synchronization for agent status and task completion without requiring manual port forwarding by the user.

---

## 3. WSL Move & Storage Dispositions

When moving worktrees or converting project storage boundaries between Windows native paths and WSL mounts, Orca applies strict disposition rules. These dispositions govern whether renderer storage, configuration records, or SQLite databases require path rewriting or local retention.

The census of renderer storage modules and their dispositions is maintained in `src/shared/wsl-move/wsl-move-storage-dispositions.ts`:

```typescript
// Example census mapping structure from src/shared/wsl-move/wsl-move-storage-dispositions.ts
export const LOCAL_STORAGE_MODULE_DISPOSITIONS: Record<string, WslMoveFieldDisposition> = {
  'src/renderer/src/lib/files/search/quick-open-file-history.ts': {
    disposition: 'rewrite-desktop',
    item: 42
  },
  'src/renderer/src/lib/agent-session/launch/structured-agent-session-launch-persistence.ts':
    notApplicableDisposition(
      44,
      'Chats stay local on the desktop (owner decision C), so their launch records stay as written.'
    ),
  ...
}
```
*Sources: [src/shared/wsl-move/wsl-move-storage-dispositions.ts:1-105]()*, [tests/e2e/wsl-move-dialog.spec.ts:1-1]()

```mermaid
graph TD
    A["WslMoveInitiated"] --> B["InspectStorageCensus"]
    B --> C{"CheckModuleDisposition"}
    C -->| "rewrite-desktop" | D["RewritePathReferences"]
    C -->| "not-applicable" | E["PreserveLocalState"]
    D --> F["CommitMoveTransaction"]
    E --> F
    
    subsources["Sources: src/shared/wsl-move/wsl-move-storage-dispositions.ts:1-40"]
    style subsources fill:none,stroke:none
```
Sources: `src/shared/wsl-move/wsl-move-storage-dispositions.ts:1-40`

---

## 4. ConPTY & Windows ACL/Permission Handling

On Windows hosts, terminal emulation relies on the Windows Console Pseudoterminal (`ConPTY`) API rather than legacy winpty backends. This provides native VT sequence support, robust window resizing, and accurate stream reads.

To ensure multi-user and enterprise security compliance, Orca enforces rigorous Access Control List (ACL) configurations during application startup and installation.

```mermaid
graph TD
    A["WindowsHostStartup"] --> B["VerifyUserDataACL"]
    B --> C["ApplyInstallDirAclRepair"]
    C --> D["InitializeConPTY"]
    D --> E["SpawnProcessWithJobObject"]
    E --> F["HandleStreamReadAndAclErrors"]
    
    subsources["Sources: src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts:1-1(), src/main/startup/windows-startup/windows-user-data-acl.test.ts:1-1()"]
    style subsources fill:none,stroke:none
```
Sources: `src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts:1-1()`, `src/main/startup/windows-startup/windows-user-data-acl.test.ts:1-1()`

### Key Implementation Aspects

- **ConPTY Stream Reads**: Integrated into the terminal subsystem to process output without dropped escape sequences or multibyte character corruption [src/main/runtime/construction/orca-runtime.test.ts:1-90]().
- **ACL Hardening**: Automatically detects and repairs insecure permission masks on user data directories and package installation folders, preventing unauthorized local process tampering.
- **Job Objects**: Terminal processes and their child subtrees are tied to Windows Job Objects to guarantee clean teardown and prevent orphaned background processes upon session termination.

---

# Page: Renderer Process & State Management

# Renderer Process & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test-fixture.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test-fixture.ts)
- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test.ts)
- [src/renderer/src/app-shell/appearance/use-app-theme-paint.ts](src/renderer/src/app-shell/appearance/use-app-theme-paint.ts)
- [src/renderer/src/app-shell/use-document-appearance.ts](src/renderer/src/app-shell/use-document-appearance.ts)
- [src/renderer/src/attention/unread/unread-badge-count-selector.ts](src/renderer/src/attention/unread/unread-badge-count-selector.ts)
- [src/renderer/src/attention/unread/unread-bucket-record-equality.ts](src/renderer/src/attention/unread/unread-bucket-record-equality.ts)
- [src/renderer/src/component-fixtures/FixtureCodeBackdrop.tsx](src/renderer/src/component-fixtures/FixtureCodeBackdrop.tsx)
- [src/renderer/src/component-fixtures/component-fixture-explorer.tsx](src/renderer/src/component-fixtures/component-fixture-explorer.tsx)
- [src/renderer/src/components/agent/AgentLaunchPicker.focus.test.tsx](src/renderer/src/components/agent/AgentLaunchPicker.focus.test.tsx)
- [src/renderer/src/components/agent/AgentLaunchPicker.tsx](src/renderer/src/components/agent/AgentLaunchPicker.tsx)
- [src/renderer/src/components/agent/AgentLaunchPickerMenu.tsx](src/renderer/src/components/agent/AgentLaunchPickerMenu.tsx)
- [src/renderer/src/components/agent/AgentLaunchPickerMenuRow.tsx](src/renderer/src/components/agent/AgentLaunchPickerMenuRow.tsx)
- [src/renderer/src/components/browser-extension-install-dialog.tsx](src/renderer/src/components/browser-extension-install-dialog.tsx)
- [src/renderer/src/components/browser-pane/assemble-chrome/browser-page-toolbar.tsx](src/renderer/src/components/browser-pane/assemble-chrome/browser-page-toolbar.tsx)
- [src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts](src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts](src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts)
- [src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts](src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts)
- [src/renderer/src/components/browser-pane/stream-remote/remote-browser-page-context-menu.tsx](src/renderer/src/components/browser-pane/stream-remote/remote-browser-page-context-menu.tsx)
- [src/renderer/src/components/browser-pane/workspace-doc/doc-preview-overflow-menu.tsx](src/renderer/src/components/browser-pane/workspace-doc/doc-preview-overflow-menu.tsx)
- [src/renderer/src/components/browser-pane/workspace-doc/doc-preview-toolbar.tsx](src/renderer/src/components/browser-pane/workspace-doc/doc-preview-toolbar.tsx)
- [src/renderer/src/components/native-chat/messages/agent-senders/NativeChatAgentMessageSenders.tsx](src/renderer/src/components/native-chat/messages/agent-senders/NativeChatAgentMessageSenders.tsx)
- [src/renderer/src/components/settings/terminal/configuration/TerminalConfigImportModal.tsx](src/renderer/src/components/settings/terminal/configuration/TerminalConfigImportModal.tsx)
- [src/renderer/src/components/sidebar/workspace-actions/context-menu/WorktreeContextMenuView.tsx](src/renderer/src/components/sidebar/workspace-actions/context-menu/WorktreeContextMenuView.tsx)
- [src/renderer/src/components/tab-bar/CopyTabIdMenuItem.tsx](src/renderer/src/components/tab-bar/CopyTabIdMenuItem.tsx)
- [src/renderer/src/components/tab-bar/SortableTabContextMenu.fixture.tsx](src/renderer/src/components/tab-bar/SortableTabContextMenu.fixture.tsx)
- [src/renderer/src/components/terminal-quick-commands/TerminalQuickCommandDialog.test.tsx](src/renderer/src/components/terminal-quick-commands/TerminalQuickCommandDialog.test.tsx)
- [src/renderer/src/components/terminal-search-long-wrapped-line.test.ts](src/renderer/src/components/terminal-search-long-wrapped-line.test.ts)
- [src/renderer/src/components/terminal/terminal-tab-close-running-confirm.test.ts](src/renderer/src/components/terminal/terminal-tab-close-running-confirm.test.ts)
- [src/renderer/src/components/ui/button.tsx](src/renderer/src/components/ui/button.tsx)
- [src/renderer/src/components/ui/context-menu.fixture.tsx](src/renderer/src/components/ui/context-menu.fixture.tsx)
- [src/renderer/src/components/ui/context-menu.tsx](src/renderer/src/components/ui/context-menu.tsx)
- [src/renderer/src/components/ui/dropdown-menu.tsx](src/renderer/src/components/ui/dropdown-menu.tsx)
- [src/renderer/src/components/ui/menu-item.ts](src/renderer/src/components/ui/menu-item.ts)
- [src/renderer/src/components/ui/menu-surface.ts](src/renderer/src/components/ui/menu-surface.ts)
- [src/renderer/src/components/ui/toggle-group.tsx](src/renderer/src/components/ui/toggle-group.tsx)
- [src/renderer/src/hooks/use-split-divider-setting.ts](src/renderer/src/hooks/use-split-divider-setting.ts)
- [src/renderer/src/main.tsx](src/renderer/src/main.tsx)
- [src/renderer/src/popout.tsx](src/renderer/src/popout.tsx)
- [src/renderer/src/space.tsx](src/renderer/src/space.tsx)
- [src/renderer/src/store/slices/worktrees/worktrees-slice-test-harness.ts](src/renderer/src/store/slices/worktrees/worktrees-slice-test-harness.ts)
- [src/renderer/src/web/WebConnect.tsx](src/renderer/src/web/WebConnect.tsx)
- [src/renderer/src/web/main.tsx](src/renderer/src/web/main.tsx)

</details>



The Renderer process is a React-based single-page application (SPA) that serves as the primary user interface for Orca across its desktop window surfaces (`src/renderer/src/main.tsx`), popouts (`src/renderer/src/popout.tsx`), and secondary windows (`src/renderer/src/space.tsx`) [src/renderer/src/main.tsx:71-88](), [src/renderer/src/popout.tsx:97-115](), [src/renderer/src/space.tsx:29-94](). It manages persistent user settings, ephemeral UI states (such as split sizes and layout configurations), and deeply nested session data including PTY terminals, Monaco editors, and browser workspace panels.

State and reactivity are coordinated using **Zustand** as the central state container, backed by an asynchronous IPC synchronization loop that ensures changes made in the Renderer are durably persisted to disk by the Main process.

---

## App Shell & Layout

The root of the Renderer UI mounts specialized window roots depending on the process target. The primary application shell is initialized via `RendererRoot` in `src/renderer/src/main.tsx`, while dedicated tool windows mount `SpaceWindowRoot` (`src/renderer/src/space.tsx`) or `DashboardPopoutRoot` (`src/renderer/src/popout.tsx`).

The primary layout regions managed by the shell include:
- **Sidebar**: Provides navigation for repositories and worktrees.
- **Terminal/Editor Area**: A unified tab system hosting PTY terminals, Monaco editors, and browser workspace panels.
- **Right Sidebar**: Contains utility panels such as the File Explorer, Source Control, Checks, and Workspace Ports.

### App Shell to Code Entity Mapping

```mermaid
graph TD
    RendererRoot["RendererRoot (src/renderer/src/main.tsx)"] --> App["App (src/renderer/src/App.tsx)"]
    SpaceWindowRoot["SpaceWindowRoot (src/renderer/src/space.tsx)"] --> WorkspaceSpacePage["WorkspaceSpacePage"]
    PopoutRoot["PopoutRoot (src/renderer/src/popout.tsx)"] --> DashboardPopoutRoot["DashboardPopoutRoot"]
    
    App -.-> useAppStore["useAppStore (src/renderer/src/store/index.ts)"]
    SpaceWindowRoot -.-> useAppStore
    PopoutRoot -.-> useAppStore
```
Sources: [src/renderer/src/main.tsx:71-88](), [src/renderer/src/space.tsx:29-94](), [src/renderer/src/popout.tsx:97-115]()

---

## State Hydration, Persistence & IPC Sync Loop

On startup, windows synchronize their state models asynchronously from the Main process. For example, popouts seed settings synchronously using `window.api.settings.getSync()` before establishing asynchronous subscriptions via `window.api.settings.onChanged()` [src/renderer/src/popout.tsx:42-50](), [src/renderer/src/popout.tsx:69-82](). Specialized windows like the workspace space manager coordinate window state updates via `window.api.workspaceSpace` IPC channels [src/renderer/src/space.tsx:37-63]().

### IPC State Sync & Window Hydration Flow

```mermaid
sequenceDiagram
    participant WindowRoot as "SpaceWindowRoot (space.tsx)"
    participant Preload as "window.api.workspaceSpace"
    participant MainStore as "Main Process Store"
    participant useAppStore as "useAppStore"

    WindowRoot->>Preload: "api.workspaceSpace.requestWindowState()"
    Preload->>MainStore: "Query persisted workspace state"
    MainStore-->>Preload: "Return window state payload"
    Preload-->>WindowRoot: "onWindowState callback"
    WindowRoot->>useAppStore: "useAppStore.setState(incomingAnalysis)"
```
Sources: [src/renderer/src/space.tsx:37-63](), [src/renderer/src/popout.tsx:69-82]()

---

## Global Keybindings, Appearance & Focus Management

Window behavior, appearance, and keyboard shortcuts are initialized during renderer bootstrap. Global keybinding routers (`installAppKeyboardRouter`) and crash diagnostic hooks (`installRendererCrashDiagnostics`) are established prior to mounting React root elements [src/renderer/src/main.tsx:39-41]().

Document appearance—including fonts, theme resolution, and background opacity—is synchronized reactively via hooks like `useDocumentAppearance` [src/renderer/src/app-shell/use-document-appearance.ts:35-164]() and `useAppThemePaint` [src/renderer/src/space.tsx:34-34]().

Sources: [src/renderer/src/main.tsx:39-41](), [src/renderer/src/app-shell/use-document-appearance.ts:35-164](), [src/renderer/src/space.tsx:29-34]()

---

## Child Pages

This page provides a high-level overview of the Renderer process architecture. For detailed technical specifications, refer to the following child pages:

- [Zustand Store Architecture](#3.1) — Slice composition, cross-slice cascades on deletion, session hydration/validation, selectors, runtime status slice, session-tabs sync loop.
- [Worktree Lifecycle in the Renderer](#3.2) — Worktree lifecycle: creation composer, switching context, metadata editing, deletion cascades, archiving, sleeping/resume, renderer↔main reconciliation.
- [Internationalization & Localization](#3.3) — i18n catalogs (en/zh/ko/ja/es/fr/pt/de/ru/tr), runtime-required catalogs, translate helper usage, locale key override scripts, localization coverage test gates.

Sources: [src/renderer/src/main.tsx:71-88](), [src/renderer/src/store/index.ts:78-137]()

---

# Page: Zustand Store Architecture

# Zustand Store Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/persistence/applying-settings/ui-state-read.ts](src/main/persistence/applying-settings/ui-state-read.ts)
- [src/renderer/src/app-shell/use-persisted-ui-writer.ts](src/renderer/src/app-shell/use-persisted-ui-writer.ts)
- [src/renderer/src/attention/agent-finish-drop-breadcrumb.ts](src/renderer/src/attention/agent-finish-drop-breadcrumb.ts)
- [src/renderer/src/components/native-chat/session/native-chat-removed-tab-retirement.test.ts](src/renderer/src/components/native-chat/session/native-chat-removed-tab-retirement.test.ts)
- [src/renderer/src/components/native-chat/session/native-chat-removed-tab-retirement.ts](src/renderer/src/components/native-chat/session/native-chat-removed-tab-retirement.ts)
- [src/renderer/src/components/native-chat/subagents/native-chat-open-subagent.ts](src/renderer/src/components/native-chat/subagents/native-chat-open-subagent.ts)
- [src/renderer/src/components/sidebar/index.tsx](src/renderer/src/components/sidebar/index.tsx)
- [src/renderer/src/components/terminal-pane/agent-completion/agent-completion-hook-observer.ts](src/renderer/src/components/terminal-pane/agent-completion/agent-completion-hook-observer.ts)
- [src/renderer/src/components/terminal-pane/notifications/terminal-notification-liveness.ts](src/renderer/src/components/terminal-pane/notifications/terminal-notification-liveness.ts)
- [src/renderer/src/components/terminal-pane/notifications/unread-agent-session-membership.ts](src/renderer/src/components/terminal-pane/notifications/unread-agent-session-membership.ts)
- [src/renderer/src/hooks/agent-hook-completion-notifications.ts](src/renderer/src/hooks/agent-hook-completion-notifications.ts)
- [src/renderer/src/hooks/agent-hook-completion-revision-hold.ts](src/renderer/src/hooks/agent-hook-completion-revision-hold.ts)
- [src/renderer/src/runtime/local-structured-session-tabs-sync/inventory-refresh.ts](src/renderer/src/runtime/local-structured-session-tabs-sync/inventory-refresh.ts)
- [src/renderer/src/runtime/local-structured-session-tabs-sync/retired-epoch-repair.ts](src/renderer/src/runtime/local-structured-session-tabs-sync/retired-epoch-repair.ts)
- [src/renderer/src/runtime/local-structured-session-tabs-sync/snapshot-apply.ts](src/renderer/src/runtime/local-structured-session-tabs-sync/snapshot-apply.ts)
- [src/renderer/src/runtime/sync-runtime-graph/editor-draft-hash.ts](src/renderer/src/runtime/sync-runtime-graph/editor-draft-hash.ts)
- [src/renderer/src/runtime/sync-runtime-graph/graph-publication.ts](src/renderer/src/runtime/sync-runtime-graph/graph-publication.ts)
- [src/renderer/src/runtime/sync-runtime-graph/graph-state.ts](src/renderer/src/runtime/sync-runtime-graph/graph-state.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-dirty-workspaces.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-dirty-workspaces.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-editor-tabs.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-editor-tabs.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-snapshots.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-snapshots.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-surfaces.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-surfaces.ts)
- [src/renderer/src/runtime/sync-runtime-graph/sync-key.ts](src/renderer/src/runtime/sync-runtime-graph/sync-key.ts)
- [src/renderer/src/runtime/sync-runtime-graph/sync-projections.ts](src/renderer/src/runtime/sync-runtime-graph/sync-projections.ts)
- [src/renderer/src/runtime/sync-runtime-graph/types.ts](src/renderer/src/runtime/sync-runtime-graph/types.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/global-session-events.ts](src/renderer/src/runtime/web-session-tabs-sync/global-session-events.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/layout-groups.ts](src/renderer/src/runtime/web-session-tabs-sync/layout-groups.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/load-initial.ts](src/renderer/src/runtime/web-session-tabs-sync/load-initial.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/publisher-identity-fences.ts](src/renderer/src/runtime/web-session-tabs-sync/publisher-identity-fences.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/retired-epoch-census.ts](src/renderer/src/runtime/web-session-tabs-sync/retired-epoch-census.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/session-tabs-authority-repair.ts](src/renderer/src/runtime/web-session-tabs-sync/session-tabs-authority-repair.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/state.ts](src/renderer/src/runtime/web-session-tabs-sync/state.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/store-patch.ts](src/renderer/src/runtime/web-session-tabs-sync/store-patch.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/tracking-lifecycle.ts](src/renderer/src/runtime/web-session-tabs-sync/tracking-lifecycle.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/tracking-mappings.ts](src/renderer/src/runtime/web-session-tabs-sync/tracking-mappings.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/visibility-resume-repair.ts](src/renderer/src/runtime/web-session-tabs-sync/visibility-resume-repair.ts)
- [src/renderer/src/store/slices/tabs/moved-tab-selection.ts](src/renderer/src/store/slices/tabs/moved-tab-selection.ts)
- [src/renderer/src/store/slices/tabs/tabs-close-actions.ts](src/renderer/src/store/slices/tabs/tabs-close-actions.ts)
- [src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts](src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts](src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts](src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts)
- [src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts](src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts](src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts)
- [src/renderer/src/store/slices/workspace-attention/workspace-attention-slice.ts](src/renderer/src/store/slices/workspace-attention/workspace-attention-slice.ts)
- [src/renderer/src/web/preload-api/web-preference-normalization.ts](src/renderer/src/web/preload-api/web-preference-normalization.ts)
- [src/shared/constants.ts](src/shared/constants.ts)
- [src/shared/persisted-ui-state-types.ts](src/shared/persisted-ui-state-types.ts)
- [src/shared/rpc-contract/client-ui/client-ui-params.ts](src/shared/rpc-contract/client-ui/client-ui-params.ts)
- [src/shared/workspace-layout/old-client/old-client-session-editor-rows.ts](src/shared/workspace-layout/old-client/old-client-session-editor-rows.ts)
- [src/shared/workspace-layout/old-client/old-client-session-tabs-projection.ts](src/shared/workspace-layout/old-client/old-client-session-tabs-projection.ts)
- [src/shared/workspace-layout/workspace-layout-command-types.ts](src/shared/workspace-layout/workspace-layout-command-types.ts)
- [src/shared/workspace-layout/workspace-layout-commands.ts](src/shared/workspace-layout/workspace-layout-commands.ts)
- [src/shared/wsl-move/wsl-move-ui-dispositions.ts](src/shared/wsl-move/wsl-move-ui-dispositions.ts)
- [tests/e2e/sidebar-desktop-reads-main.spec.ts](tests/e2e/sidebar-desktop-reads-main.spec.ts)
- [tests/e2e/tab-sidebar-closed-overlap.spec.ts](tests/e2e/tab-sidebar-closed-overlap.spec.ts)

</details>



Orca leverages Zustand for efficient and modular state management in the renderer process. This architecture enables live UI state management with persistence and orchestration deferred to the main process services via IPC. The store serves as the canonical client-side UI state repository, synchronizing with Electron main process persistence.

## Purpose and Scope

This document specifies the architecture of the renderer-process Zustand store (`useAppStore`), detailing its slice composition, cross-slice cascade behaviors upon entity deletion, session hydration and remote runtime synchronization mechanisms, advanced selector patterns, the runtime status slice, and the session-tabs synchronization loop.

---

## Slice Composition

The Zustand store employs a slice-based architecture where the complete application state (`AppState`) is the union of multiple domain-specific slices. Each slice defines a cohesive segment of state and related actions but merges into one global store accessed via the `useAppStore` hook [src/renderer/src/store/index.ts:78-137]().

### Key Store Slices and Their Responsibilities

| Slice | Responsibilities | Key Code Entities |
| :--- | :--- | :--- |
| **Repos** | Manages repository registrations, project groups, and folder workspaces. | `RepoSlice` [src/renderer/src/store/index.ts:86]() |
| **Worktrees** | Tracks Git worktrees lifecycle, metadata, lineage, and deletion state. | `WorktreeSlice` [src/renderer/src/store/index.ts:88]() |
| **Terminals** | Manages PTY sessions, tab navigation, layout serialization, and reconnection. | `TerminalSlice` [src/renderer/src/store/index.ts:89]() |
| **Agent Status** | Tracks real-time AI agent progress, TUI session resumes, and retained completions. | `AgentStatusSlice` [src/renderer/src/store/index.ts:112]() |
| **Runtime Status** | Monitors remote runtime environment connectivity and versioning. | `RuntimeStatusSlice` [src/renderer/src/store/slices/runtime-status.ts:43-51]() |

### Store Composition and IPC Interaction

```mermaid
graph TD
    subgraph "RendererProcess"
        Store["useAppStore"]
        Store --> RepoSlice["RepoSlice"]
        Store --> WTSlice["WorktreeSlice"]
        Store --> TermSlice["TerminalSlice"]
        Store --> AgentSlice["AgentStatusSlice"]
        Store --> RuntimeStatusSlice["RuntimeStatusSlice"]
    end

    subgraph "ElectronMainProcess"
        Persistence["Store"]
        GitService["GitService"]
        PTYService["PTYManager"]
        RuntimeService["OrcaRuntimeService"]
    end

    RepoSlice -- "window.api.repos" --> GitService
    GitService --> Persistence
    WTSlice -- "window.api.worktrees" --> GitService
    TermSlice -- "window.api.pty" --> PTYService
    AgentSlice -- "agentHooks" --> PTYService
    RuntimeStatusSlice -- "window.api.runtimeEnvironments" --> RuntimeService
```
Title: Store Composition and IPC Interaction
Sources: [src/renderer/src/store/index.ts:78-137](), [src/renderer/src/store/slices/runtime-status.ts:43-51]()

---

## Cross-Slice Cascades on Deletion

Maintaining consistency on entity removals requires coordinated cascades across multiple slices because of the hierarchical relationships: repositories own worktrees; worktrees own tabs and terminals.

### Worktree Removal Cascade
When a worktree is removed via `removeWorktree`, the store ensures that all ephemeral and persistent data associated with that worktree is purged [src/renderer/src/store/slices/worktrees.ts:76-112]().

1.  **PTY Session Termination:** The store triggers PTY kills for all tabs associated with the worktree via `closeUnifiedTab` and `closeTab` [src/renderer/src/store/slices/tabs/tabs-close-actions.ts:43-67]().
2.  **State Purge:** The project and worktree removal logic clears tabs, PTY maps, and terminal layout trees [src/shared/workspace-layout/workspace-layout-commands.ts:117-183]().
3.  **Cleanup of One-Shot Guards:** Ephemeral flags, tracking lifecycles, and session mappings are wiped to prevent memory leaks [src/renderer/src/runtime/web-session-tabs-sync/tracking-lifecycle.ts:136-159]().

### Repository Deletion Cascade
Removing a repository triggers a broad sweep:
- Clears the repository entry from the `repos` array.
- Removes all associated worktrees and their terminal/tab state.
- Resets the active repository state if the deleted repository was currently selected.

Sources: [src/renderer/src/store/slices/repos.ts:3-5](), [src/renderer/src/store/slices/worktrees.ts:76-112](), [src/renderer/src/store/slices/tabs/tabs-close-actions.ts:43-67]()

---

## Session Hydration and Validation

Upon renderer startup, the store hydrates state from disk persistence (`hydratePersistedUI`) [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts:85-135](). However, because disk files or PTY environments may have changed while offline, validation occurs during hydration.

- **Width and Coordinate Sanitization:** Ensures window bounds, sidebar widths, and panel widths fall within valid range bounds (`sanitizePersistedSidebarWidth`) [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts:110-114]().
- **Repo Filtering and WSL Retention:** Validates repository IDs against active filesystem catalogs and retains valid WSL-moved project mappings (`withWslMovedRepoIds`) [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts:89-95]().

Sources: [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts:82-135](), [src/shared/constants.ts:119-151]()

---

## Session-Tabs Sync Loop

The session-tabs synchronization loop (`src/renderer/src/runtime/web-session-tabs-sync/`) reconciles remote runtime session graphs with local client state. It manages publication epochs, snapshot frames, and store patches.

### Sync Lifecycle & State Tracking
- **Publication Epochs:** Tracks publishing epochs per worktree using `latestSessionTabsSnapshotByWorktree` and `sessionTabsPublicationEpochHistoryByWorktree` to drop stale frames [src/renderer/src/runtime/web-session-tabs-sync/state.ts:88-136]().
- **Store Patches:** `applyWebSessionTabsStorePatch` commits reconciliation patches to `useAppStore` while updating agent status boundaries and notifications [src/renderer/src/runtime/web-session-tabs-sync/store-patch.ts:36-67]().

```mermaid
graph TD
    Host["RemoteRuntimeOrDaemon"] -->|StreamSnapshot| Sync["WebSessionSyncLoop"]
    Sync -->|ValidateEpoch| Sync
    Sync -->|applyWebSessionTabsStorePatch| Store["useAppStore"]
    Sync -->|ReportVisibleTabPicks| Host
```
Title: Session-Tabs Synchronization Loop Data Flow
Sources: [src/renderer/src/runtime/web-session-tabs-sync/state.ts:30-37](), [src/renderer/src/runtime/web-session-tabs-sync/store-patch.ts:36-47]()

---

## The Selectors Layer

Orca uses a selector pattern to derive complex UI state from raw slice data. This prevents redundant state and ensures the UI remains reactive to deep changes.

### Workspace & Worktree Lookups
The `WorktreeSlice` provides lookups to resolve worktrees across mapped structures.

- **`allWorktrees`**: Flattens the repository-grouped map into a single list for global search.
- **`getKnownWorktreeById`**: A fast lookup for worktree metadata.
- **`activeWorkspaceKey`**: Normalizes the currently focused context, whether it is a Git worktree or a standard folder workspace.

### Identity Normalization: Workspaces

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Branch["GitBranchName"]
        Path["LocalDirectoryPath"]
    end

    subgraph "CodeEntitySpace"
        WTID["worktreeId"]
        WSKey["WorkspaceKey"]
    end

    Branch --> WTID
    Path --> WTID
    WTID --> WSKey
```
Title: Workspace Identity Normalization: Natural Language to Code Entity Space
Sources: [src/renderer/src/store/slices/worktrees.ts:76-112]()

### Identity Normalization: Agent Sessions

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["ChatPromptText"]
        AgentTypeName["AgentTypeName"]
    end

    subgraph "CodeEntitySpace"
        PaneKey["paneKey"]
        StructTabId["structuredAgentSessionTabId"]
        StatusMap["agentStatusByPaneKey"]
    end

    UserPrompt --> StatusMap
    AgentTypeName --> PaneKey
    PaneKey --> StatusMap
    StructTabId --> PaneKey
```
Title: Agent Session Identity Resolution: Natural Language to Code Entity Space
Sources: [src/renderer/src/store/slices/agent-status.ts:1-10](), [src/renderer/src/store/slices/runtime-status.ts:43-51]()

---

## Runtime Status Slice

The `RuntimeStatusSlice` [src/renderer/src/store/slices/runtime-status.ts:43-51]() is responsible for managing the connection status and metadata of remote runtime environments. This includes tracking availability, compatibility, and connection generations.

-   **`runtimeEnvironments`**: An array of `PublicKnownRuntimeEnvironment` objects representing all known remote environments [src/renderer/src/store/slices/runtime-status.ts:47]().
-   **`runtimeStatusByEnvironmentId`**: A map storing `RuntimeEnvironmentStatus` for each environment keyed by `environmentId` [src/renderer/src/store/slices/runtime-status.ts:50]().
-   **`connectionGeneration`**: A critical counter that advances when an environment's connection identity changes (e.g., re-pairing), invalidating cached session mirrors and ensuring fresh data subscriptions [src/renderer/src/store/slices/runtime-status.ts:87]().

Sources: [src/renderer/src/store/slices/runtime-status.ts:43-60](), [src/renderer/src/store/slices/runtime-status.ts:87]()

---

## Memory Management & Diagnostics

Because the Zustand store can grow significantly in long-running sessions, Orca includes built-in memory profiling and state tracking hooks [src/renderer/src/store/index.ts:59-66]().

- **Collection Size Summaries:** Registers contributors to track the size and entry counts of major state collections [src/renderer/src/store/index.ts:65]().
- **Byte Estimation:** Estimates memory footprints of store slices to identify heavy allocations [src/renderer/src/store/index.ts:67]().

Sources: [src/renderer/src/store/index.ts:59-68]()

---

# Page: Worktree Lifecycle in the Renderer

# Worktree Lifecycle in the Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/workspace-record-read-baseline.txt](config/workspace-record-read-baseline.txt)
- [src/main/agent-launch/agent-launch-pane-attachment.ts](src/main/agent-launch/agent-launch-pane-attachment.ts)
- [src/main/ipc/worktrees-remove-preflight.test.ts](src/main/ipc/worktrees-remove-preflight.test.ts)
- [src/main/ipc/worktrees/removal/execute-worktree-removal.ts](src/main/ipc/worktrees/removal/execute-worktree-removal.ts)
- [src/main/ipc/worktrees/removal/register-worktree-forget-handlers.ts](src/main/ipc/worktrees/removal/register-worktree-forget-handlers.ts)
- [src/main/ipc/worktrees/removal/remove-folder-workspace.ts](src/main/ipc/worktrees/removal/remove-folder-workspace.ts)
- [src/main/ipc/worktrees/removal/remove-registered-local-worktree.ts](src/main/ipc/worktrees/removal/remove-registered-local-worktree.ts)
- [src/main/ipc/worktrees/removal/remove-unregistered-worktree.ts](src/main/ipc/worktrees/removal/remove-unregistered-worktree.ts)
- [src/main/ipc/worktrees/removal/retry-failed-local-worktree-removal.ts](src/main/ipc/worktrees/removal/retry-failed-local-worktree-removal.ts)
- [src/main/ipc/worktrees/removal/worktree-removal-ownership.ts](src/main/ipc/worktrees/removal/worktree-removal-ownership.ts)
- [src/main/runtime/orca-runtime-tests/worktree-removal-and-reconciliation-part-03.spec.ts](src/main/runtime/orca-runtime-tests/worktree-removal-and-reconciliation-part-03.spec.ts)
- [src/main/runtime/orca-runtime-tests/worktree-removal-failed-retry.spec.ts](src/main/runtime/orca-runtime-tests/worktree-removal-failed-retry.spec.ts)
- [src/main/runtime/workspaces/workspace-removal-target.ts](src/main/runtime/workspaces/workspace-removal-target.ts)
- [src/renderer/src/components/dashboard/navigation/agent-destination-navigation.integration.test.tsx](src/renderer/src/components/dashboard/navigation/agent-destination-navigation.integration.test.tsx)
- [src/renderer/src/hooks/worktree-head-identity-apply.ts](src/renderer/src/hooks/worktree-head-identity-apply.ts)
- [src/renderer/src/store/folder-workspaces/folder-workspace-catalog-actions.ts](src/renderer/src/store/folder-workspaces/folder-workspace-catalog-actions.ts)
- [src/renderer/src/store/folder-workspaces/folder-workspace-catalog.ts](src/renderer/src/store/folder-workspaces/folder-workspace-catalog.ts)
- [src/renderer/src/store/folder-workspaces/folder-workspace-mutations.ts](src/renderer/src/store/folder-workspaces/folder-workspace-mutations.ts)
- [src/renderer/src/store/project-groups/project-group-catalog-actions.ts](src/renderer/src/store/project-groups/project-group-catalog-actions.ts)
- [src/renderer/src/store/projects/project-host-routing.ts](src/renderer/src/store/projects/project-host-routing.ts)
- [src/renderer/src/store/projects/project-host-setup-actions.ts](src/renderer/src/store/projects/project-host-setup-actions.ts)
- [src/renderer/src/store/repos/all-host-repo-catalog-actions.ts](src/renderer/src/store/repos/all-host-repo-catalog-actions.ts)
- [src/renderer/src/store/repos/dropped-repo-worktree-rows.ts](src/renderer/src/store/repos/dropped-repo-worktree-rows.ts)
- [src/renderer/src/store/repos/owner-routing.ts](src/renderer/src/store/repos/owner-routing.ts)
- [src/renderer/src/store/repos/repo-add-actions.ts](src/renderer/src/store/repos/repo-add-actions.ts)
- [src/renderer/src/store/repos/repo-catalog-actions.ts](src/renderer/src/store/repos/repo-catalog-actions.ts)
- [src/renderer/src/store/repos/repo-catalog-identity.ts](src/renderer/src/store/repos/repo-catalog-identity.ts)
- [src/renderer/src/store/repos/repo-catalog-merge.ts](src/renderer/src/store/repos/repo-catalog-merge.ts)
- [src/renderer/src/store/repos/repo-removal-host-twin-attribution.ts](src/renderer/src/store/repos/repo-removal-host-twin-attribution.ts)
- [src/renderer/src/store/repos/repo-removal-host-twin-teardown.ts](src/renderer/src/store/repos/repo-removal-host-twin-teardown.ts)
- [src/renderer/src/store/repos/repo-removal-publisher-index.ts](src/renderer/src/store/repos/repo-removal-publisher-index.ts)
- [src/renderer/src/store/repos/repo-removal.ts](src/renderer/src/store/repos/repo-removal.ts)
- [src/renderer/src/store/repos/runtime-project-terminal-stop.ts](src/renderer/src/store/repos/runtime-project-terminal-stop.ts)
- [src/renderer/src/store/repos/runtime-repo-catalog-actions.ts](src/renderer/src/store/repos/runtime-repo-catalog-actions.ts)
- [src/renderer/src/store/slices/workspace-attention/workspace-unread-flag.ts](src/renderer/src/store/slices/workspace-attention/workspace-unread-flag.ts)
- [src/renderer/src/store/slices/worktrees/listing/detected-worktree-host-merge.ts](src/renderer/src/store/slices/worktrees/listing/detected-worktree-host-merge.ts)
- [src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts](src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts)
- [src/renderer/src/store/slices/worktrees/listing/worktree-listing-branch-switch.ts](src/renderer/src/store/slices/worktrees/listing/worktree-listing-branch-switch.ts)
- [src/renderer/src/store/slices/worktrees/metadata/detached-hosted-review-owners.ts](src/renderer/src/store/slices/worktrees/metadata/detached-hosted-review-owners.ts)
- [src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-mutation.ts](src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-mutation.ts)
- [src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-update-encoding.ts](src/renderer/src/store/slices/worktrees/metadata/hosted-review-link-update-encoding.ts)
- [src/renderer/src/store/slices/worktrees/metadata/update-worktree-meta.ts](src/renderer/src/store/slices/worktrees/metadata/update-worktree-meta.ts)
- [src/renderer/src/store/slices/worktrees/metadata/workspace-attachment-review-selection.ts](src/renderer/src/store/slices/worktrees/metadata/workspace-attachment-review-selection.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-copy-review-clear.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-copy-review-clear.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-git-identity-update.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-git-identity-update.ts)
- [src/renderer/src/store/slices/worktrees/metadata/worktree-meta-persist.ts](src/renderer/src/store/slices/worktrees/metadata/worktree-meta-persist.ts)
- [src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts](src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts)
- [src/renderer/src/store/slices/worktrees/teardown/host-twin-worktree-purge.ts](src/renderer/src/store/slices/worktrees/teardown/host-twin-worktree-purge.ts)
- [src/renderer/src/store/slices/worktrees/teardown/remove-worktree-store-cleanup.ts](src/renderer/src/store/slices/worktrees/teardown/remove-worktree-store-cleanup.ts)
- [src/renderer/src/store/slices/worktrees/teardown/removed-workspace-unsaved-files.ts](src/renderer/src/store/slices/worktrees/teardown/removed-workspace-unsaved-files.ts)
- [src/renderer/src/store/slices/worktrees/teardown/worktree-purge-state.ts](src/renderer/src/store/slices/worktrees/teardown/worktree-purge-state.ts)
- [src/renderer/src/store/terminals/hydration/startup-fallback-slept-worktree.test.ts](src/renderer/src/store/terminals/hydration/startup-fallback-slept-worktree.test.ts)
- [src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts](src/renderer/src/store/terminals/hydration/workspace-terminal-fallback-worktree.ts)
- [src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts](src/renderer/src/store/terminals/hydration/workspace-terminal-hydration.ts)
- [tests/e2e/paired-client-host-repo-id-change-rows.spec.ts](tests/e2e/paired-client-host-repo-id-change-rows.spec.ts)

</details>



This page details the lifecycle of a Git worktree from the perspective of the React renderer in Orca. It covers the creation composer and submission pipeline, context switching, identity renaming, state purification, deletion cascades, and reconciliation between the renderer state and main process storage.

---

## 1. Creation Composer & Submission Flow

Worktree creation is initiated through modal and card composers, backed by state management hooks `useComposerState` [src/renderer/src/hooks/useComposerState.ts:90-109](). The renderer coordinates asynchronous preflight checks, smart naming from work items (GitHub or Linear), and background execution handles via `runBackgroundWorktreeCreation` [src/renderer/src/lib/worktree-creation-flow.ts:67-85]().

When a submission occurs, the renderer invokes IPC mechanisms or runtime RPC wrappers to trigger the Main process provisioning disk space and running setup hooks [src/main/ipc/worktree-logic.ts:36-62]().

```mermaid
graph TD
    UserIntent["User pastes issue/PR URL or types workspace name"] --> ComposerModal["NewWorkspaceComposerModal.tsx"]
    ComposerModal --> ComposerCard["NewWorkspaceComposerCard.tsx"]
    ComposerCard --> ComposerHook["useComposerState.ts"]
    ComposerHook --> SmartNaming["Auto-derived Branch & Workspace Name"]
    ComposerHook --> CreationFlow["runBackgroundWorktreeCreation()"]
    CreationFlow --> PendingStore["pendingWorktreeCreations (Zustand)"]
    CreationFlow --> MainIPC["window.api.worktrees.create"]
    MainIPC --> GitRunner["git worktree add & setup script"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for worktree creation and submission.*

**Sources:**
[src/renderer/src/components/NewWorkspaceComposerCard.tsx:57-147](),
[src/renderer/src/components/NewWorkspaceComposerModal.tsx:60-156](),
[src/renderer/src/hooks/useComposerState.ts:90-109](),
[src/renderer/src/lib/worktree-creation-flow.ts:67-85](),
[src/main/ipc/worktree-logic.ts:36-62]().

---

## 2. Context Switching & Identity Renaming

When a worktree is renamed or its filesystem path updates, the Zustand store must rekey all associated maps, editor buffers, layouts, and visit histories without losing stable tab or file IDs. This coordination is driven by `buildWorktreeRenameState` [src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts:51-55]().

### Identity Migration Mechanics
1. **Map Rekeying**: Iterates over inventory keys (`worktreeLineageById`, `deleteStateByWorktreeId`, `baseStatusByWorktreeId`, `gitStatusByWorktree`, etc.) and replaces old worktree IDs with new worktree IDs [src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts:20-48]().
2. **Visit Recency Remapping**: Preserves host prefixes while migrating path-derived identities in `lastVisitedAtByWorktreeId` to prevent host twin collisions [src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts:110-127]().
3. **Snapshot and Terminal Cwd Remapping**: Updates absolute startup working directories (`startupCwd`) in recently closed terminal snapshots when paths change [src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts:133-137]().

**Sources:**
[src/renderer/src/store/slices/worktrees/session/worktree-identity-rename-state.ts:20-137]().

---

## 3. Deletion Cascades & State Purging

Deleting or purging a worktree requires clearing auxiliary warning records, purging host twin scopes, and cleaning up associated terminal tabs and uncommitted file edits. This is orchestrated through bulk cleanup functions like `buildWorktreePurgeState` [src/renderer/src/store/slices/worktrees/teardown/worktree-purge-state.ts:35-39]() and `applyRemoveWorktreeSuccessState` [src/renderer/src/store/slices/worktrees/teardown/remove-worktree-store-cleanup.ts:19-25]().

### Deletion and Purge Workflow
* **Host-Scoped Ref Collection**: `getKnownRepoWorktreeIds` resolves target worktree IDs belonging to a specific project and host ID [src/renderer/src/store/repos/repo-removal.ts:48-52]().
* **Purge State Construction**: `buildWorktreePurgeState` handles multi-host twin cleanup scopes and prunes visit recency entries, delete states, and sleeping agent session ommitters [src/renderer/src/store/slices/worktrees/teardown/worktree-purge-state.ts:35-91]().
* **Success State Cleanup**: `applyRemoveWorktreeSuccessState` clears per-file editor states, removes unread workspace state, clears worktree layout mappings, and resets active worktree pointers if the active workspace was deleted [src/renderer/src/store/slices/worktrees/teardown/remove-worktree-store-cleanup.ts:19-117]().

```mermaid
graph TD
    TriggerDeletion["User triggers worktree deletion"] --> RepoRemoval["removeProject() or worktree delete"]
    RepoRemoval --> CollectIDs["getKnownRepoWorktreeIds()"]
    CollectIDs --> PurgeState["buildWorktreePurgeState()"]
    PurgeState --> SuccessCleanup["applyRemoveWorktreeSuccessState()"]
    SuccessCleanup --> OmitMaps["Omit records in worktreesByRepo, lineages & views"]
    SuccessCleanup --> ClearLayout["removeWorktreeLayout() & clear buffers"]
```
*Figure 2: Deletion cascade pipeline from store trigger to state purification.*

**Sources:**
[src/renderer/src/store/repos/repo-removal.ts:48-52](),
[src/renderer/src/store/slices/worktrees/teardown/worktree-purge-state.ts:35-91](),
[src/renderer/src/store/slices/worktrees/teardown/remove-worktree-store-cleanup.ts:19-117]().

---

## 4. Catalog Reconciliation & Merge Policies

When refreshing worktree catalogs from remote endpoints or local IPC responses, the renderer reconciles incoming data with existing store state. This prevents race conditions where an incoming refresh response might overwrite an optimistic manual drag-order update or a pinned display name.

### Reconciliation Functions
* **Manual Order Preservation**: `preserveConcurrentManualOrder` checks if drag order changed locally during an in-flight refresh request and retains the newer renderer rank [src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts:41-65]().
* **Display Name Preservation**: `preserveConcurrentDisplayName` ensures pinned display names or CLI-provenance labels are not overwritten by stale automated branch-derived names [src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts:67-138]().
* **Catalog Merging**: `mergeFetchedWorktrees` coordinates authoritative scans, purges worktrees removed externally, and captures terminal notice retirements [src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts:140-166]().

**Sources:**
[src/renderer/src/store/slices/worktrees/listing/fetched-worktree-merge.ts:41-166]().

---

## 5. Renderer↔Main Reconciliation

Reconciliation bridges cached renderer store state and disk state managed by the Electron main process:
* **Drift and Invalidation**: Periodic and event-driven scans execute through worktree change invalidators [src/main/ipc/worktrees/listing/worktree-change-invalidators.ts:1-21]().
* **Orphaned State Pruning**: External filesystem changes or terminal deletions trigger background cleanup routines that reconcile active workspace pointers and drop stale session records [src/main/runtime/workspaces/workspace-removal-target.ts:12-14]().

**Sources:**
[src/main/ipc/worktrees/listing/worktree-change-invalidators.ts:1-21](),
[src/main/runtime/workspaces/workspace-removal-target.ts:12-14]().

---

# Page: Internationalization & Localization

# Internationalization & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/i18n/main-i18n.ts](src/main/i18n/main-i18n.ts)
- [src/renderer/src/i18n/I18nProvider.tsx](src/renderer/src/i18n/I18nProvider.tsx)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)
- [src/renderer/src/i18n/i18n.ts](src/renderer/src/i18n/i18n.ts)
- [src/renderer/src/i18n/language-catalog-timeout.test.tsx](src/renderer/src/i18n/language-catalog-timeout.test.tsx)
- [src/renderer/src/i18n/locales/de.json](src/renderer/src/i18n/locales/de.json)
- [src/renderer/src/i18n/locales/en.json](src/renderer/src/i18n/locales/en.json)
- [src/renderer/src/i18n/locales/es.json](src/renderer/src/i18n/locales/es.json)
- [src/renderer/src/i18n/locales/fr.json](src/renderer/src/i18n/locales/fr.json)
- [src/renderer/src/i18n/locales/ja.json](src/renderer/src/i18n/locales/ja.json)
- [src/renderer/src/i18n/locales/ko.json](src/renderer/src/i18n/locales/ko.json)
- [src/renderer/src/i18n/locales/pt.json](src/renderer/src/i18n/locales/pt.json)
- [src/renderer/src/i18n/locales/ru.json](src/renderer/src/i18n/locales/ru.json)
- [src/renderer/src/i18n/locales/tr.json](src/renderer/src/i18n/locales/tr.json)
- [src/renderer/src/i18n/locales/zh-Hant.json](src/renderer/src/i18n/locales/zh-Hant.json)
- [src/renderer/src/i18n/locales/zh.json](src/renderer/src/i18n/locales/zh.json)
- [src/shared/plugins/plugin-language-pack-i18n-resources.ts](src/shared/plugins/plugin-language-pack-i18n-resources.ts)

</details>



This page details Orca's internationalization (i18n) and localization (l10n) subsystem. It covers the structure of translation catalogs (`en`, `zh`, `ko`, `ja`, `es`, `fr`, `pt`, `de`, `ru`, `tr`), runtime-required catalogs, `translate` helper usage in both React components and background logic, locale key override scripts, and automated test gates for translation coverage and mistranslation prevention.

Sources:
- `src/renderer/src/i18n/locales/en.json`
- `src/renderer/src/i18n/locales/zh.json`
- `src/renderer/src/i18n/locales/ko.json`
- `src/renderer/src/i18n/locales/ja.json`
- `src/renderer/src/i18n/locales/es.json`
- `src/renderer/src/i18n/locales/fr.json`
- `src/renderer/src/i18n/locales/pt.json`
- `src/renderer/src/i18n/locales/tr.json`
- `src/renderer/src/i18n/locales/ru.json`
- `src/renderer/src/i18n/locales/de.json`
- `src/renderer/src/i18n/en-runtime-required.json`

## Translation Catalogs

Orca supports a comprehensive set of locales (`en`, `zh`, `ko`, `ja`, `es`, `fr`, `pt`, `de`, `ru`, `tr`), with translation catalogs stored as structured JSON files under `src/renderer/src/i18n/locales/` [src/renderer/src/i18n/locales/en.json:1-120](). Each file corresponds to a target locale, mapping hierarchical keys or auto-generated hashes to localized strings supporting ICU-style placeholders (e.g., `{{percent}}`, `{{column}}`, `{{value0}}`). 

For instance, the English catalog `en.json` defines system prompts and error messages:

```json
{
  "agentLaunch": {
    "connectSsh": "Connect to this workspace’s SSH host, then try again.",
    "sshUnavailable": "Terminal launch is unavailable on this SSH host. Open a terminal in the workspace and start the agent there."
  }
}
```
[src/renderer/src/i18n/locales/en.json:1-16]()

Corresponding regional catalogs, such as `zh.json`, `ko.json`, and `ja.json`, provide local terminology mappings [src/renderer/src/i18n/locales/zh.json:1-16](), [src/renderer/src/i18n/locales/ko.json:1-16](), [src/renderer/src/i18n/locales/ja.json:1-16]().

Sources:
- `src/renderer/src/i18n/locales/en.json`
- `src/renderer/src/i18n/locales/zh.json`
- `src/renderer/src/i18n/locales/ko.json`
- `src/renderer/src/i18n/locales/ja.json`

## Runtime-Required Catalogs

In addition to standard UI catalogs, Orca maintains runtime-required translation sets such as `src/renderer/src/i18n/en-runtime-required.json` [src/renderer/src/i18n/en-runtime-required.json:1-102](). These catalogs contain critical dynamic strings required by core background subsystems, AI Vault scanners [src/renderer/src/i18n/en-runtime-required.json:27-56](), modal dialogs, and asynchronous error handlers where delayed loading or fallback translation failure would compromise background state rendering.

Sources:
- `src/renderer/src/i18n/en-runtime-required.json`
- `src/renderer/src/i18n/I18nProvider.tsx`

## Translate Helper Usage

The `translate` helper function resolves localization keys at runtime. It accepts a unique localization key, a fallback string, and an optional parameters object for string interpolation.

### Usage in React Components

Components invoke `translate` (provided via `I18nProvider.tsx` and `i18n.ts`) to render localized labels, tooltips, and status messages:

```typescript
  const moreActionsLabel =
    review.provider === 'gitlab'
      ? translate('auto.components.right.sidebar.ChecksPanel.gitlabMoreActions', 'More MR actions')
      : translate('auto.components.right.sidebar.ChecksPanel.653c105ecc', 'More PR actions')
  const openTitle = translate(
    'auto.components.right.sidebar.ChecksPanel.5c88c6db07',
    'Open on {{value0}}',
    { value0: reviewHostLabel }
  )
```
[src/renderer/src/components/right-sidebar/ChecksPanel.tsx:67-74]()

### Usage in Non-React Logic

The helper is also consumed by helper modules and dropdown state factories (e.g., `source-control-dropdown-items.ts`) to produce localized UI descriptors outside component render trees:

```typescript
  return entries.map((entry) =>
    entry.kind === 'separator'
      ? entry
      : {
          ...entry,
          title: translate(
            'auto.components.right.sidebar.source.control.dropdown.items.7aad2c0240',
            'Hosted review operation in progress…'
          ),
          disabled: true
        }
  )
```
[src/renderer/src/components/right-sidebar/source-control-dropdown-items.ts:55-67]()

### Diagram: Natural Language Space to Code Entity Space (Catalog Resolution)

Title: "Catalog Resolution Flow from Natural Language Keys"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_PR_ACTIONS[""More PR actions""]
        NL_OPEN_ON[""Open on {{value0}}""]
        NL_REVIEW_PROGRESS[""Hosted review operation in progress…""]
    end

    subgraph "Code_Entity_Space"
        C_CHECKS_PANEL["ChecksPanel.tsx"]
        C_DROPDOWN_ITEMS["source-control-dropdown-items.ts"]
        C_I18N["i18n.ts"]
        C_PROVIDER["I18nProvider.tsx"]
        C_EN_JSON["en.json"]
        C_ZH_JSON["zh.json"]

        C_CHECKS_PANEL -->|"translate()"| C_I18N
        C_DROPDOWN_ITEMS -->|"translate()"| C_I18N
        C_PROVIDER -->|"provides context"| C_I18N
        C_I18N -->|"lookupCatalogKey()"| C_EN_JSON
        C_I18N -->|"lookupCatalogKey()"| C_ZH_JSON

        NL_PR_ACTIONS -->|"key lookup"| K1["auto.components.right.sidebar.ChecksPanel.653c105ecc"]
        NL_OPEN_ON -->|"key lookup"| K2["auto.components.right.sidebar.ChecksPanel.5c88c6db07"]
        NL_REVIEW_PROGRESS -->|"key lookup"| K3["auto.components.right.sidebar.source.control.dropdown.items.7aad2c0240"]
    end
```

Sources:
- `src/renderer/src/components/right-sidebar/ChecksPanel.tsx`
- `src/renderer/src/components/right-sidebar/source-control-dropdown-items.ts`
- `src/renderer/src/i18n/i18n.ts`
- `src/renderer/src/i18n/I18nProvider.tsx`
- `src/renderer/src/i18n/locales/en.json`

## Locale Key Override Scripts

To correct mistranslations or tailor specific regional terms without altering the source generation pipelines directly, Orca maintains explicit key override maps and configuration scripts. 

Override maps such as `config/scripts/locale-ko-key-overrides.json` intercept specific hash keys and substitute authoritative translations for given target locales:

```json
{
  "auto.App.03a14f6b5b": {
    "ko": "페이지를 다시 시도하거나 다른 Orca 화면으로 이동하세요."
  },
  "auto.App.8d1e160ed1": {
    "ko": "사이드바를 다시 시도하거나 탭을 전환해 이 화면을 다시 불러오세요."
  }
}
```
[config/scripts/locale-ko-key-overrides.json:2-7]()

These overrides are orchestrated during build and test verification via scripts like `config/scripts/locale-translation-policy.mjs`, `config/scripts/locale-key-overrides.mjs`, and `config/scripts/locale-value-overrides.mjs`.

Sources:
- `config/scripts/locale-ko-key-overrides.json`
- `config/scripts/locale-translation-policy.mjs`
- `config/scripts/locale-key-overrides.mjs`
- `config/scripts/locale-value-overrides.mjs`

## Localization Coverage and Mistranslation Test Gates

To prevent regressions, broken interpolation strings, or literal machine-translation artifacts, the test harness runs strict localization coverage and mistranslation validation gates.

### Test Gate Architecture

Verification rules are enforced through dedicated test files (e.g., `src/renderer/src/i18n/language-catalog-timeout.test.tsx`) and policy scripts (`config/scripts/locale-translation-policy.mjs`). These gates scan catalog parity against `en.json`, verify placeholder matching across templates, check for prohibited literal strings, and validate timeout behavior during runtime catalog injection.

### Diagram: Natural Language Space to Code Entity Space (Test Gate Validation)

Title: "Localization Policy Test Gate Validation Flow"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_RULES["Regional Glossaries and Semantic Rules"]
        NL_CATALOGS["Multilingual Catalog Strings en/zh/ko/ja/es/fr/pt/de/ru/tr"]
    end

    subgraph "Code_Entity_Space"
        POLICY_SCRIPT["locale-translation-policy.mjs"]
        VALUE_OVERRIDES["locale-value-overrides.mjs"]
        TEST_SUITE["language-catalog-timeout.test.tsx"]
        CI_PIPELINE["GitHub Actions CI Test Runner"]

        NL_RULES --> POLICY_SCRIPT
        NL_CATALOGS --> POLICY_SCRIPT
        POLICY_SCRIPT --> TEST_SUITE
        TEST_SUITE --> CI_PIPELINE
        VALUE_OVERRIDES --> POLICY_SCRIPT
    end
```

Sources:
- `src/renderer/src/i18n/language-catalog-timeout.test.tsx`
- `config/scripts/locale-translation-policy.mjs`
- `config/scripts/locale-value-overrides.mjs`

---

# Page: Sidebar

# Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/persistence/applying-settings/ui-state-read.ts](src/main/persistence/applying-settings/ui-state-read.ts)
- [src/renderer/src/app-shell/use-persisted-ui-writer.ts](src/renderer/src/app-shell/use-persisted-ui-writer.ts)
- [src/renderer/src/components/sidebar/index.tsx](src/renderer/src/components/sidebar/index.tsx)
- [src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts](src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts](src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts](src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts)
- [src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts](src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts](src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts)
- [src/renderer/src/web/preload-api/web-preference-normalization.ts](src/renderer/src/web/preload-api/web-preference-normalization.ts)
- [src/shared/constants.ts](src/shared/constants.ts)
- [src/shared/persisted-ui-state-types.ts](src/shared/persisted-ui-state-types.ts)
- [src/shared/rpc-contract/client-ui/client-ui-params.ts](src/shared/rpc-contract/client-ui/client-ui-params.ts)
- [src/shared/wsl-move/wsl-move-ui-dispositions.ts](src/shared/wsl-move/wsl-move-ui-dispositions.ts)
- [tests/e2e/tab-sidebar-closed-overlap.spec.ts](tests/e2e/tab-sidebar-closed-overlap.spec.ts)

</details>



The Sidebar is the primary navigation surface for Orca, providing a centralized interface to manage repositories and git worktrees. It serves as the entry point for switching contexts between different feature branches, monitoring AI agent activity, and organizing work via a virtualized list or a Kanban-style board.

For detailed information on the inner workings of individual worktrees, see [Worktree List & Cards](#4.1). For controls, filters, grouping/sorting, and toolbar functions, see [Sidebar Controls & Toolbar](#4.2).

## Overview & Architecture

The sidebar component (`Sidebar`) is composed of several functional layers that interact with the global Zustand store (`useAppStore`) to provide real-time updates on PR status, terminal activity, and worktree metadata [src/renderer/src/components/sidebar/index.tsx:1-51](). It handles responsive width adjustments, layout caching, and asynchronous project loading.

### Core Components

- **SidebarNav**: Provides top-level navigation buttons for switching between main views including the workspace list, Automations, Agents (Activity), and the Orca Mobile companion app [src/renderer/src/components/sidebar/index.tsx:6]().
- **SidebarHeader**: Contains primary actions for creating new workspaces and provides a menu for the Workspace Board (Kanban) [src/renderer/src/components/sidebar/index.tsx:5](), [src/renderer/src/components/sidebar/index.tsx:13]().
- **WorktreeList**: A virtualized scrolling container managing efficient rendering of worktree rows, filtering, and grouping [src/renderer/src/components/sidebar/index.tsx:9](). For details, see [Worktree List & Cards](#4.1).
- **SidebarToolbar**: Fixed at the bottom, providing profile switching, settings menus, and toggles [src/renderer/src/components/sidebar/index.tsx:12](). For details, see [Sidebar Controls & Toolbar](#4.2).
- **WorkspaceKanbanDrawer**: A slide-out drawer displaying worktrees organized by status lanes, managed via `useWorkspaceBoardPanel` [src/renderer/src/components/sidebar/index.tsx:13](), [src/renderer/src/components/sidebar/index.tsx:19]().

Sources:
[src/renderer/src/components/sidebar/index.tsx:1-51](),
[src/renderer/src/components/sidebar/index.tsx:5-19]()

## Data Flow & Store Interaction

The Sidebar leverages `useAppStore` to react to state modifications across the application. During startup, it guards against premature repository scans by verifying `startupWorktreeRefreshCompleted` before triggering `fetchAllWorktrees` when repository counts change [src/renderer/src/components/sidebar/index.tsx:72](), [src/renderer/src/components/sidebar/index.tsx:130-137]().

```mermaid
graph TD
    subgraph "Renderer UI Surface"
        SB["Sidebar"] --> SN["SidebarNav"]
        SB --> SH["SidebarHeader"]
        SB --> WL["WorktreeList"]
        SB --> STB["SidebarToolbar"]
        SB --> WKD["WorkspaceKanbanDrawer"]
    end

    subgraph "Zustand Store"
        REPOS["repos"]
        SETTINGS["settings"]
        STATE["sidebarOpen, sidebarWidth"]
        STARTUP["startupWorktreeRefreshCompleted"]
        
        SB -- "reads" --> REPOS
        SB -- "reads" --> SETTINGS
        SB -- "reads/writes" --> STATE
        SB -- "checks" --> STARTUP
    end

    subgraph "Main Process Services"
        GIT["Git Worktree Service"]
        REPOS -- "IPC Sync" --> GIT
    end
```
Sources:
[src/renderer/src/components/sidebar/index.tsx:68-76](),
[src/renderer/src/components/sidebar/index.tsx:130-137]()

## Mapping Natural Language Features to Code Entities

The following diagram bridges natural language feature requests in the sidebar to their implementing hooks and store actions (`useSidebarResize`, `useSidebarProjectDrop`, `useWorkspaceBoardPanel`).

```mermaid
graph LR
    User["User Action"] -->|Resize Sidebar| ResizeHook["useSidebarResize"]
    User -->|Drop Folder| DropHook["useSidebarProjectDrop"]
    User -->|Toggle Kanban| BoardHook["useWorkspaceBoardPanel"]
    User -->|Create Workspace| Composer["openModal('worktree-palette')"]

    ResizeHook -->|Updates| StoreWidth["Store: sidebarWidth"]
    DropHook -->|Triggers| IPC_AddRepo["IPC: repos:add"]
    BoardHook -->|Updates| StoreBoard["Store: workspaceBoardOpen"]
    Composer -->|Triggers| WorktreeModal["Modal: worktree-palette"]

    subgraph "Sidebar Hooks"
        ResizeHook
        DropHook
        BoardHook
    end
```
Sources:
[src/renderer/src/components/sidebar/index.tsx:4]() [src/renderer/src/components/sidebar/index.tsx:18]() [src/renderer/src/components/sidebar/index.tsx:19]()

---

## Related Child Pages

- [Worktree List & Cards](#4.1)
- [Sidebar Controls & Toolbar](#4.2)

---

# Page: Worktree List & Cards

# Worktree List & Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/src/components/AgentStateDot.fixture.tsx](src/renderer/src/components/AgentStateDot.fixture.tsx)
- [src/renderer/src/components/AgentStateDot.tsx](src/renderer/src/components/AgentStateDot.tsx)
- [src/renderer/src/components/cmd-j/palette-project-results.ts](src/renderer/src/components/cmd-j/palette-project-results.ts)
- [src/renderer/src/components/dashboard/DashboardAgentRow.tsx](src/renderer/src/components/dashboard/DashboardAgentRow.tsx)
- [src/renderer/src/components/settings/advanced/ExperimentalPane.tsx](src/renderer/src/components/settings/advanced/ExperimentalPane.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardExperimental.fixture.tsx](src/renderer/src/components/sidebar/WorktreeCardExperimental.fixture.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardSlot.tsx](src/renderer/src/components/sidebar/WorktreeCardSlot.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardsIntroNotice.fixture.tsx](src/renderer/src/components/sidebar/WorktreeCardsIntroNotice.fixture.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardsIntroNotice.tsx](src/renderer/src/components/sidebar/WorktreeCardsIntroNotice.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardsUpdateNotice.fixture.tsx](src/renderer/src/components/sidebar/WorktreeCardsUpdateNotice.fixture.tsx)
- [src/renderer/src/components/sidebar/WorktreeCardsUpdateNotice.tsx](src/renderer/src/components/sidebar/WorktreeCardsUpdateNotice.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-agent-keyed-summary.tsx](src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-agent-keyed-summary.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-agent-summary.ts](src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-agent-summary.ts)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agent-row.tsx](src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agent-row.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx](src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx)
- [src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-foundation.ts](src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-foundation.ts)
- [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx](src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx)
- [src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-option-items.tsx](src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-option-items.tsx)
- [src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-title-status.tsx](src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-title-status.tsx)
- [src/renderer/src/components/sidebar/worktree-card-style-telemetry.ts](src/renderer/src/components/sidebar/worktree-card-style-telemetry.ts)
- [src/renderer/src/components/sidebar/worktree-list/controls/SidebarWorkspaceOptionsMenu.tsx](src/renderer/src/components/sidebar/worktree-list/controls/SidebarWorkspaceOptionsMenu.tsx)
- [src/renderer/src/components/sidebar/worktree-list/controls/workspace-options-menu-items.tsx](src/renderer/src/components/sidebar/worktree-list/controls/workspace-options-menu-items.tsx)
- [src/renderer/src/components/sidebar/worktree-list/listing/review-cache-inputs.ts](src/renderer/src/components/sidebar/worktree-list/listing/review-cache-inputs.ts)
- [src/renderer/src/components/sidebar/worktree-list/listing/use-collapsed-groups.ts](src/renderer/src/components/sidebar/worktree-list/listing/use-collapsed-groups.ts)
- [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts](src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/folder-reveal.ts](src/renderer/src/components/sidebar/worktree-list/navigation/folder-reveal.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/pending-reveal-inputs.ts](src/renderer/src/components/sidebar/worktree-list/navigation/pending-reveal-inputs.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/reveal-ancestors.ts](src/renderer/src/components/sidebar/worktree-list/navigation/reveal-ancestors.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/worktree-reveal-group-keys.ts](src/renderer/src/components/sidebar/worktree-list/navigation/worktree-reveal-group-keys.ts)
- [src/renderer/src/components/sidebar/worktree-list/rows/ProjectHeaderActions.tsx](src/renderer/src/components/sidebar/worktree-list/rows/ProjectHeaderActions.tsx)
- [src/renderer/src/components/sidebar/worktree-list/rows/SectionHeader.tsx](src/renderer/src/components/sidebar/worktree-list/rows/SectionHeader.tsx)
- [src/renderer/src/components/sidebar/worktree-list/rows/folder-row.tsx](src/renderer/src/components/sidebar/worktree-list/rows/folder-row.tsx)
- [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx](src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx)
- [src/renderer/src/components/sidebar/worktree-list/rows/project-header-host-context.ts](src/renderer/src/components/sidebar/worktree-list/rows/project-header-host-context.ts)
- [src/renderer/src/components/sidebar/worktree-list/rows/repo-header-action-button-class.ts](src/renderer/src/components/sidebar/worktree-list/rows/repo-header-action-button-class.ts)
- [src/renderer/src/components/sidebar/worktree-list/rows/repo-header-project-actions.tsx](src/renderer/src/components/sidebar/worktree-list/rows/repo-header-project-actions.tsx)
- [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx](src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx)
- [src/renderer/src/components/sidebar/worktree-list/viewport/viewport-props.ts](src/renderer/src/components/sidebar/worktree-list/viewport/viewport-props.ts)
- [src/renderer/src/components/sidebar/worktree-list/viewport/virtual-row-context.ts](src/renderer/src/components/sidebar/worktree-list/viewport/virtual-row-context.ts)
- [src/shared/sidebar-list/row-types.ts](src/shared/sidebar-list/row-types.ts)
- [src/shared/sidebar-list/sidebar-row-plan.ts](src/shared/sidebar-list/sidebar-row-plan.ts)
- [src/shared/telemetry/schemas/telemetry-worktree-card-event-schemas.ts](src/shared/telemetry/schemas/telemetry-worktree-card-event-schemas.ts)

</details>



This page details the technical implementation, data flow, virtualization pipeline, and interactive components of the Worktree List and Worktree Cards within Orca's sidebar navigation.

---

## WorktreeList Virtualization & Data Pipeline

The sidebar worktree list architecture separates data planning, virtualization, and individual row rendering to maintain high performance when hundreds of worktrees are loaded across multiple execution hosts.

### Row Planning and Section Management
The row configuration is planned via `useSidebarSectionRows`, which integrates host options, repository metadata, and workspace grouping parameters [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts:90-110]().
*   **`planSidebarRows`**: Computes the ordered hierarchy of groups and worktrees based on `groupBy` (repository, workspace status, PR status, or project collection) [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts:144-158]().
*   **Host Scoping**: Manages execution host separation and filtering through `createSidebarHostOptionsSelector()` and `buildSidebarHostOptions()` [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts:44-82]().

### Virtualization & Viewport Management
`VirtualizedWorktreeViewport` orchestrates the TanStack Virtual instance, binding rendered row collections to DOM elements and handling scroll anchoring [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx:48-152]().
*   **`buildWorktreeVirtualRowContext`**: Assembles the runtime state, drag-and-drop callbacks, active row identifiers, and project actions into a unified context passed down to individual virtual rows [src/renderer/src/components/sidebar/worktree-list/viewport/virtual-row-context.ts:56-132]().
*   **Sticky Headers**: `renderWorktreeSectionHeaderRow` handles sticky section/repository headers with collapse affordances and host-scoped identifiers [src/renderer/src/components/sidebar/worktree-list/rows/SectionHeader.tsx:54-108]().

Sources: [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts:44-158](), [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx:48-152](), [src/renderer/src/components/sidebar/worktree-list/viewport/virtual-row-context.ts:56-132](), [src/renderer/src/components/sidebar/worktree-list/rows/SectionHeader.tsx:54-108]()

---

## WorktreeCard & Status Indicators

`WorktreeCard` renders individual workspaces or folder-backed workspace options (`renderWorktreeItemRow` [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:56-61]() and `renderFolderWorkspaceOption` [src/renderer/src/components/sidebar/worktree-list/rows/folder-row.tsx:85-93]()). 

### Status Slots & Unread Alerts
`WorktreeCardStatusSlot` manages status indicators, sleeping states, review statuses, and unread badges [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx:124-140]().
*   **Unread Indicators**: `overlayNewCardUnreadStatus` injects an unread alert pill (`newCardUnreadAlertClassName`) into the card status lane without disrupting layout geometry [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx:73-93]().
*   **Review & Checks Summaries**: Pull Request (PR) display states and provider checks outcomes are calculated via `getProviderChecksOutcome` and rendered with contextual review icons [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx:95-122]().
*   **Agent State Representation**: `AgentStateDot` provides localized, accessible state markers for agent states such as `working`, `monitoring`, `blocked`, `waiting`, `interrupted`, `failed`, `done`, and `permission` [src/renderer/src/components/AgentStateDot.tsx:24-48]() with optional progress rings (`progressRing`) [src/renderer/src/components/AgentStateDot.tsx:67-77]().

Sources: [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:56-61](), [src/renderer/src/components/sidebar/worktree-list/rows/folder-row.tsx:85-93](), [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx:73-140](), [src/renderer/src/components/AgentStateDot.tsx:24-77]()

---

## Agent Rows & Compact Summaries

Worktree cards incorporate agent telemetry through compact summaries and inline agent row renderers when agents are active within a workspace.

### Compact Agent Summaries
*   **`CompactAgentSummaryButton`**: Aggregates multiple agent states into collapsible summary pills showing group counts, status icons, and unread counts [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx:85-115]().
*   **`CompactAgentExpansion`**: Provides a height-clipped animation container for expanded sub-agent rows [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx:45-80]().
*   **`CompactAgentRow`**: Renders individual agent status lines, tool previews (`formatAgentToolPreview`), program status alerts (`resolveRowProgramStatus`), and elapsed time indicators [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agent-row.tsx:116-149]().
*   **`DashboardAgentRow`**: Provides full-surface agent row control supporting click activation, drop targets, and dismissal handlers [src/renderer/src/components/dashboard/DashboardAgentRow.tsx:112-131]().

Sources: [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx:45-115](), [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agent-row.tsx:116-149](), [src/renderer/src/components/dashboard/DashboardAgentRow.tsx:112-131]()

---

## Lineage Nesting, Quick Actions, and Deletion Flows

### Lineage Nesting
Worktrees maintain parent-child relationships through lineage data projections (`useLineageRowProjection`) [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx:12-12](). Indentation, lineage connector lines, and depth calculation are handled during row framing (`LineageRowFrame`) [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:59-62]() to maintain proper tree visualization.

### Quick Actions and Context Menus
*   Row interactions support multi-selection (`isMultiSelected`), native drag-and-drop operations, and pointer down handlers [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:65-102]().
*   Context menus (`onContextMenuSelect`) provide repository actions, visibility toggles, and workspace management shortcuts [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:37-40]().

Sources: [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx:12-12](), [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:37-102]()

---

## Diagrams

### Sidebar Row Data Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
  subgraph "Store State Layer"
    Store["useAppStore()"]
  end

  subgraph "Sidebar Row Planning Space"
    SSR["useSidebarSectionRows.ts"]
    PSR["planSidebarRows()"]
    HO["buildSidebarHostOptions()"]
  end

  subgraph "Virtualization Space"
    VWV["VirtualizedWorktreeViewport.tsx"]
    VRC["buildWorktreeVirtualRowContext()"]
  end

  subgraph "Rendering Entity Space"
    IR["renderWorktreeItemRow()"]
    SH["renderWorktreeSectionHeaderRow()"]
    WC["WorktreeCard.tsx"]
  end

  Store --> SSR
  SSR --> PSR
  SSR --> HO
  PSR --> VWV
  VWV --> VRC
  VRC --> IR
  VRC --> SH
  IR --> WC
```
Sources: [src/renderer/src/components/sidebar/worktree-list/listing/use-section-rows.ts:90-158](), [src/renderer/src/components/sidebar/worktree-list/viewport/VirtualizedWorktreeViewport.tsx:48-152](), [src/renderer/src/components/sidebar/worktree-list/viewport/virtual-row-context.ts:56-132](), [src/renderer/src/components/sidebar/worktree-list/rows/item-row.tsx:56-61](), [src/renderer/src/components/sidebar/worktree-list/rows/SectionHeader.tsx:54-65]()

### WorktreeCard & Agent Status Architecture (Natural Language to Code Entity Space)

```mermaid
graph LR
  subgraph "Status & Review Slot"
    CSS["WorktreeCardStatusSlot.tsx"]
    UAS["overlayNewCardUnreadStatus()"]
  end

  subgraph "Agent Representation"
    ASD["AgentStateDot.tsx"]
    CAR["CompactAgentRow.tsx"]
    CAS["CompactAgentSummaryButton.tsx"]
  end

  subgraph "Controller Layer"
    WCC["WorktreeCard.tsx"]
  end

  WCC --> CSS
  CSS --> UAS
  WCC --> CAS
  CAS --> CAR
  CAR --> ASD
```
Sources: [src/renderer/src/components/sidebar/workspace-card/surface/WorktreeCardStatusSlot.tsx:73-140](), [src/renderer/src/components/AgentStateDot.tsx:93-101](), [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agents.tsx:85-115](), [src/renderer/src/components/sidebar/workspace-card/activity/worktree-card-compact-agent-row.tsx:116-133]()

---

# Page: Sidebar Controls & Toolbar

# Sidebar Controls & Toolbar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/persistence/applying-settings/ui-state-read.ts](src/main/persistence/applying-settings/ui-state-read.ts)
- [src/renderer/src/app-shell/use-persisted-ui-writer.ts](src/renderer/src/app-shell/use-persisted-ui-writer.ts)
- [src/renderer/src/components/agent/AgentSurfaceLaunchButton.tsx](src/renderer/src/components/agent/AgentSurfaceLaunchButton.tsx)
- [src/renderer/src/components/agent/agent-combobox-surface-items.tsx](src/renderer/src/components/agent/agent-combobox-surface-items.tsx)
- [src/renderer/src/components/cmd-j/native-chat-split-quick-actions.ts](src/renderer/src/components/cmd-j/native-chat-split-quick-actions.ts)
- [src/renderer/src/components/cmd-j/quick-action-context.ts](src/renderer/src/components/cmd-j/quick-action-context.ts)
- [src/renderer/src/components/cmd-j/quick-actions.ts](src/renderer/src/components/cmd-j/quick-actions.ts)
- [src/renderer/src/components/floating-terminal/FloatingTerminalWindowControls.tsx](src/renderer/src/components/floating-terminal/FloatingTerminalWindowControls.tsx)
- [src/renderer/src/components/reopen-closed-workspace-tab.ts](src/renderer/src/components/reopen-closed-workspace-tab.ts)
- [src/renderer/src/components/sidebar/index.tsx](src/renderer/src/components/sidebar/index.tsx)
- [src/renderer/src/components/tab-bar/QuickLaunchButton.tsx](src/renderer/src/components/tab-bar/QuickLaunchButton.tsx)
- [src/renderer/src/components/tab-bar/use-new-tab-agent-menu-host-preferences.test.tsx](src/renderer/src/components/tab-bar/use-new-tab-agent-menu-host-preferences.test.tsx)
- [src/renderer/src/components/tab-bar/use-new-tab-agent-menu-rows.ts](src/renderer/src/components/tab-bar/use-new-tab-agent-menu-rows.ts)
- [src/renderer/src/components/tab-bar/use-tab-bar-create-menu-controller.ts](src/renderer/src/components/tab-bar/use-tab-bar-create-menu-controller.ts)
- [src/renderer/src/components/terminal-agent-tab-shortcut.ts](src/renderer/src/components/terminal-agent-tab-shortcut.ts)
- [src/renderer/src/components/terminal-workspace-keydown.test.ts](src/renderer/src/components/terminal-workspace-keydown.test.ts)
- [src/renderer/src/components/terminal-workspace-keydown.ts](src/renderer/src/components/terminal-workspace-keydown.ts)
- [src/renderer/src/components/use-terminal-create-actions.ts](src/renderer/src/components/use-terminal-create-actions.ts)
- [src/renderer/src/components/use-terminal-keyboard-shortcuts.ts](src/renderer/src/components/use-terminal-keyboard-shortcuts.ts)
- [src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts](src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts](src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts](src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts)
- [src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts](src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts](src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts)
- [src/renderer/src/web/preload-api/web-preference-normalization.ts](src/renderer/src/web/preload-api/web-preference-normalization.ts)
- [src/shared/constants.ts](src/shared/constants.ts)
- [src/shared/persisted-ui-state-types.ts](src/shared/persisted-ui-state-types.ts)
- [src/shared/rpc-contract/client-ui/client-ui-params.ts](src/shared/rpc-contract/client-ui/client-ui-params.ts)
- [src/shared/wsl-move/wsl-move-ui-dispositions.ts](src/shared/wsl-move/wsl-move-ui-dispositions.ts)
- [tests/e2e/tab-sidebar-closed-overlap.spec.ts](tests/e2e/tab-sidebar-closed-overlap.spec.ts)

</details>



The sidebar controls and toolbar provide key interactive elements within Orca’s primary navigation interface (`SidebarNav.tsx`, `SidebarToolbar.tsx`). They handle workspace grouping and sorting, filtration, search, navigation links to auxiliary views, onboarding indicators, add-repository workflows, and integration with the quick jump palette (`WorktreeJumpPalette.tsx`).

## Sidebar Header & Workspace Creation

The `SidebarHeader` component anchors the top of the sidebar UI and offers workspace/project creation and grouping controls.

- **Dynamic Title:** Depending on the current grouping mode (`groupBy` in Zustand), the header title toggles between "Projects" (repository grouped) and "Workspaces" (flat list). It determines this title by observing the slicing state from the store and applying localization keys [src/renderer/src/components/sidebar/SidebarHeader.tsx:20-22]().
- **Activity & Notification Popover:** Integrates a notification/activity toggle button with an intro popover for migrated experimental views (`agentsSidebarMigratedFromExperimental`) [src/renderer/src/components/sidebar/SidebarHeader.tsx:28-36]().
- **Options Menu:** The `SidebarWorkspaceOptionsMenu` component exposes filtering, sorting, and display toggles with badges tracking active filters [src/renderer/src/components/sidebar/SidebarWorkspaceOptionsMenu.tsx:21-35]().

Title: "Sidebar Header Component Layout and State Flow"
```mermaid
graph TD
    subgraph "SidebarHeader.tsx"
        SH["SidebarHeader"]
        SW["groupByState"]
        SB["sidebarBodyState"]
        OM["SidebarWorkspaceOptionsMenu"]
    end
    subgraph "Zustand Store"
        Z["useAppStore"]
    end
    SH -->|"Reads groupBy"| Z
    SH -->|"Reads sidebarBody"| Z
    SH --> OM
    OM -->|"Filters/Options"| Z
```
Sources: [src/renderer/src/components/sidebar/SidebarHeader.tsx:1-137](), [src/renderer/src/components/sidebar/SidebarWorkspaceOptionsMenu.tsx:1-92]()

## Sidebar Navigation Links

The `SidebarNav` component presents primary navigation buttons that lead to various functional views of Orca.

- **Global Search Button:** Triggers the worktree jump palette modal (`worktree-palette`) and displays keyboard shortcut badges [src/renderer/src/components/sidebar/SidebarNav.tsx:93-121]().
- **Feature-Gated Buttons:** Conditionally renders artifact, skills, automations, and mobile companion views based on global settings (`shouldShowArtifactsButton`, `shouldShowAutomationsButton`, `shouldShowMobileButton`) [src/renderer/src/components/sidebar/SidebarNav.tsx:21-49]().
- **Setup Guide & Tasks:** Embeds `SetupGuideSidebarEntry` and `SidebarTaskNavButton` for onboarding progress tracking [src/renderer/src/components/sidebar/SidebarNav.tsx:122-123]().

Title: "Sidebar Navigation and Feature-Gate Logic"
```mermaid
graph TD
    subgraph "SidebarNav.tsx"
        SN["SidebarNavComponent"]
        SG["SetupGuideSidebarEntry"]
        ST["SidebarTaskNavButton"]
        MB["MobileCompanionButton"]
        AB["AutomationsButton"]
    end
    subgraph "GlobalSettings"
        GS["GlobalSettingsSlice"]
    end
    GS -->|"showMobileButton"| MB
    GS -->|"showAutomationsButton"| AB
    SN --> SG
    SN --> ST
```
Sources: [src/renderer/src/components/sidebar/SidebarNav.tsx:1-288]()

## Sidebar Filters & Visible Worktrees

The sidebar relies on visibility computation functions to filter and order worktrees based on user preferences and environmental contexts, as defined in `PersistedUIState` (`src/shared/persisted-ui-state-types.ts`).

- **`computeVisibleWorktrees`:** Evaluates archived states, device filters (`isWorkspaceFromOtherDevice`), default branch inclusion, automation-generated tags, detached HEAD checks, and execution host scopes [src/renderer/src/components/sidebar/visible-worktrees.ts:91-140]().
- **Sleeping Workspaces Sweep:** Automatically filters out inactive workspaces unless exempted by `isSleepingSweepExemptWorkspace` or user options [src/renderer/src/components/sidebar/visible-worktrees.ts:143]().

Title: "Visible Worktree Filtering Pipeline"
```mermaid
graph TD
    FW["computeVisibleWorktrees"] -->|"Filter Archived"| FA["ArchivedCheck"]
    FA -->|"Filter Other Devices"| OD["DeviceFilter"]
    OD -->|"Filter Default Branch"| DB["DefaultBranchCheck"]
    DB -->|"Filter Sleeping Workspaces"| SW["SleepingWorkspaceSweep"]
    SW -->|"Apply Sort Order"| SO["RenderedWorktreeList"]
```
Sources: [src/renderer/src/components/sidebar/visible-worktrees.ts:1-143](), [src/shared/persisted-ui-state-types.ts:38-126]()

## Add Repository Flow

The add repository modal (`AddRepoDialog`) manages a multi-step user flow supporting local folders, clone URLs, remote SSH paths, and project creation.

- **Host Selection:** `useAddRepoHostSelection` handles switching between local, SSH, and runtime-hosted environments [src/renderer/src/components/sidebar/AddRepoDialog.tsx:52]().
- **Project Creation (`CreateStep`):** Validates workspace names, parent paths, and Git availability (`CreateStep`) before triggering project creation IPC calls [src/renderer/src/components/sidebar/AddRepoCreateStep.tsx:41-71]().
- **Nested Repositories:** Scans for nested Git repositories using `useAddRepoNestedReviewController` [src/renderer/src/components/sidebar/AddRepoDialog.tsx:77-87]().

Title: "Add Repository Dialog State Machine"
```mermaid
graph TD
    subgraph "AddRepoDialog.tsx"
        ARD["AddRepoDialog"]
        HS["useAddRepoHostSelection"]
        CS["CreateStepComponent"]
        NC["useAddRepoNestedReviewController"]
    end
    subgraph "Main Process IPC"
        IPC_CREATE["window.api.repos.createProject"]
        IPC_SCAN["window.api.repos.scanNested"]
    end
    ARD --> HS
    ARD --> CS
    ARD --> NC
    CS -->|"Submit"| IPC_CREATE
    NC -->|"Scan Path"| IPC_SCAN
```
Sources: [src/renderer/src/components/sidebar/AddRepoDialog.tsx:1-406](), [src/renderer/src/components/sidebar/AddRepoCreateStep.tsx:1-271]()

## Sidebar Toolbar & Workspace Board

The `SidebarToolbar` component anchors the bottom of the sidebar, providing quick access to settings, help, workspace scrolling, and the Kanban workspace board (`WorkspaceKanbanDrawer`).

- **Workspace Board Toggle:** Controls the visibility of the workspace Kanban board. It supports drag preview states (`workspaceBoardDragPreviewOpen`) and migration hint timeouts (`WORKSPACE_BOARD_MOVED_HINT_STORAGE_KEY`) [src/renderer/src/components/sidebar/SidebarToolbar.tsx:15-65]().
- **Settings & Help Menu:** Renders `SidebarSettingsHelpMenu` for accessing user preferences and documentation links [src/renderer/src/components/sidebar/SidebarToolbar.tsx:76]().

Title: "Sidebar Toolbar Component Integration"
```mermaid
graph TD
    subgraph "SidebarToolbar.tsx"
        ST["SidebarToolbar"]
        WBT["WorkspaceBoardToggle"]
        SHM["SidebarSettingsHelpMenu"]
        SCT["ScrollToCurrentWorkspaceToolbarButton"]
    end
    subgraph "Store State"
        UI_READY["persistedUIReady"]
        INTERACT["featureInteractions"]
    end
    ST --> WBT
    ST --> SHM
    ST --> SCT
    UI_READY --> ST
    INTERACT -->|"workspace-board"| WBT
```
Sources: [src/renderer/src/components/sidebar/SidebarToolbar.tsx:1-114]()

## Worktree Jump Palette Integration

The `WorktreeJumpPalette` component provides global quick navigation (`Cmd+J`), closely integrated with keyboard shortcuts and terminal handlers (`src/renderer/src/components/terminal-workspace-keydown.ts`).

- **Visibility & Lingering State:** Controlled by `activeModal === 'worktree-palette'` in Zustand, using a lingering timer (`PALETTE_CLOSE_LINGER_MS`) to ensure smooth animation teardowns [src/renderer/src/components/WorktreeJumpPalette.tsx:9-18]().
- **Controller & Surface:** Uses `useWorktreeJumpPaletteController` and `WorktreeJumpPaletteSurface` to render fuzzy search results across worktrees, browser tabs, and recent documents [src/renderer/src/components/WorktreeJumpPalette.tsx:43-48]().

Title: "Jump Palette Activation and Surface Flow"
```mermaid
graph TD
    subgraph "WorktreeJumpPalette.tsx"
        WJP["WorktreeJumpPalette"]
        WJPC["useWorktreeJumpPaletteController"]
        WJPS["WorktreeJumpPaletteSurface"]
    end
    subgraph "Zustand Store"
        AM["activeModal == worktree-palette"]
    end
    AM --> WJP
    WJP -->|"Lingering Check"| WJPC
    WJPC --> WJPS
```
Sources: [src/renderer/src/components/WorktreeJumpPalette.tsx:1-49](), [src/renderer/src/components/terminal-workspace-keydown.ts:36-111]()

---

# Page: Terminal System

# Terminal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/runtime/agent-state-rules/blocked-text-layer.ts](src/main/runtime/agent-state-rules/blocked-text-layer.ts)
- [src/main/runtime/construction/runtime-construction-services.ts](src/main/runtime/construction/runtime-construction-services.ts)
- [src/main/runtime/construction/runtime-service-state.ts](src/main/runtime/construction/runtime-service-state.ts)
- [src/main/runtime/multi-client-terminal.integration.test.ts](src/main/runtime/multi-client-terminal.integration.test.ts)
- [src/main/runtime/orca-runtime-tests/terminal-creation-and-readiness-part-10.spec.ts](src/main/runtime/orca-runtime-tests/terminal-creation-and-readiness-part-10.spec.ts)
- [src/main/runtime/terminal/input/agent-prompt-permission-hold.ts](src/main/runtime/terminal/input/agent-prompt-permission-hold.ts)
- [src/main/runtime/terminal/input/agent-prompt-submission-runtime-test-fixture.ts](src/main/runtime/terminal/input/agent-prompt-submission-runtime-test-fixture.ts)
- [src/main/runtime/terminal/input/terminal-agent-prompt-submit.ts](src/main/runtime/terminal/input/terminal-agent-prompt-submit.ts)
- [src/main/runtime/terminal/layout/mobile-terminal-activity.ts](src/main/runtime/terminal/layout/mobile-terminal-activity.ts)
- [src/main/runtime/terminal/layout/mobile-terminal-subscribe-internal.ts](src/main/runtime/terminal/layout/mobile-terminal-subscribe-internal.ts)
- [src/main/runtime/terminal/layout/terminal-desktop-reclaim.ts](src/main/runtime/terminal/layout/terminal-desktop-reclaim.ts)
- [src/main/runtime/terminal/layout/terminal-display-mode.ts](src/main/runtime/terminal/layout/terminal-display-mode.ts)
- [src/main/runtime/terminal/layout/terminal-layout-application.ts](src/main/runtime/terminal/layout/terminal-layout-application.ts)
- [src/main/runtime/terminal/lifecycle/floating-session-liveness.ts](src/main/runtime/terminal/lifecycle/floating-session-liveness.ts)
- [src/main/runtime/terminal/lifecycle/pty-exit-lifecycle.ts](src/main/runtime/terminal/lifecycle/pty-exit-lifecycle.ts)
- [src/main/runtime/terminal/lifecycle/pty-registration.ts](src/main/runtime/terminal/lifecycle/pty-registration.ts)
- [src/main/runtime/terminal/lifecycle/terminal-view-resources.ts](src/main/runtime/terminal/lifecycle/terminal-view-resources.ts)
- [src/main/runtime/terminal/output/headless-buffer-snapshot.ts](src/main/runtime/terminal/output/headless-buffer-snapshot.ts)
- [src/main/runtime/terminal/output/headless-snapshot-stream-position.test.ts](src/main/runtime/terminal/output/headless-snapshot-stream-position.test.ts)
- [src/main/runtime/terminal/output/headless-terminal-hydration.ts](src/main/runtime/terminal/output/headless-terminal-hydration.ts)
- [src/main/runtime/terminal/output/headless-terminal-state.ts](src/main/runtime/terminal/output/headless-terminal-state.ts)
- [src/main/runtime/terminal/output/terminal-buffer-operations.ts](src/main/runtime/terminal/output/terminal-buffer-operations.ts)
- [src/main/runtime/terminal/output/terminal-buffer-selection.ts](src/main/runtime/terminal/output/terminal-buffer-selection.ts)
- [src/main/runtime/terminal/output/terminal-output-generation.ts](src/main/runtime/terminal/output/terminal-output-generation.ts)
- [src/main/runtime/terminal/output/terminal-visible-state.ts](src/main/runtime/terminal/output/terminal-visible-state.ts)
- [src/main/runtime/terminal/wait/terminal-wait-blocked-checks.ts](src/main/runtime/terminal/wait/terminal-wait-blocked-checks.ts)
- [src/main/runtime/terminal/wait/terminal-wait-permission.ts](src/main/runtime/terminal/wait/terminal-wait-permission.ts)
- [src/main/runtime/terminal/wait/terminal-wait-settlements.ts](src/main/runtime/terminal/wait/terminal-wait-settlements.ts)
- [src/renderer/src/components/floating-terminal/FloatingTerminalPanelSurface.tsx](src/renderer/src/components/floating-terminal/FloatingTerminalPanelSurface.tsx)
- [src/renderer/src/components/tab-bar/BrowserTab.tsx](src/renderer/src/components/tab-bar/BrowserTab.tsx)
- [src/renderer/src/components/tab-bar/ClientHostedBrowserTab.tsx](src/renderer/src/components/tab-bar/ClientHostedBrowserTab.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTab.tsx](src/renderer/src/components/tab-bar/EditorFileTab.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTabContextMenu.tsx](src/renderer/src/components/tab-bar/EditorFileTabContextMenu.tsx)
- [src/renderer/src/components/tab-bar/SortableTab.tsx](src/renderer/src/components/tab-bar/SortableTab.tsx)
- [src/renderer/src/components/tab-bar/SortableTabContextMenu.tsx](src/renderer/src/components/tab-bar/SortableTabContextMenu.tsx)
- [src/renderer/src/components/tab-bar/TabBar.fixture.tsx](src/renderer/src/components/tab-bar/TabBar.fixture.tsx)
- [src/renderer/src/components/tab-bar/TabHoverCard.tsx](src/renderer/src/components/tab-bar/TabHoverCard.tsx)
- [src/renderer/src/components/tab-bar/TerminalTabLeadingIcon.tsx](src/renderer/src/components/tab-bar/TerminalTabLeadingIcon.tsx)
- [src/renderer/src/components/tab-bar/tab-width-rules.ts](src/renderer/src/components/tab-bar/tab-width-rules.ts)
- [src/shared/terminal/input/opencode-composer.test.ts](src/shared/terminal/input/opencode-composer.test.ts)
- [src/shared/terminal/input/opencode-composer.ts](src/shared/terminal/input/opencode-composer.ts)
- [tests/e2e/floating-workspace-pane-height.spec.ts](tests/e2e/floating-workspace-pane-height.spec.ts)

</details>



The **Terminal System** is Orca’s integrated terminal interface that orchestrates PTY sessions, terminal tabs, and pane layouts within the renderer process [src/renderer/src/components/Terminal.tsx:5-7](). It provides a high-performance environment for managing terminals alongside editor and browser panes, supporting flexible layouts, multi-pane splits, and advanced tab interactions [src/renderer/src/components/tab-bar/TabBar.tsx:14-114]().

At its core, the `Terminal` component serves as the root orchestrator, managing terminal lifecycle, tab state, and pane layout interactions [src/renderer/src/components/Terminal.tsx:5-9](). This component works alongside background rendering layers like `TerminalPaneOverlayLayer` to manage memory, mounting only active or explicitly requested worktree terminals [src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts:59-78]().

---

## System Orchestration Overview

Orca’s terminal orchestration follows a **worktree-first** strategy. Instead of spawning PTY sessions for all known worktrees immediately, only active worktrees or those requested through background mount events are rendered.

Terminals, editors, and browsers share a **unified tab model** managed via the tabs store and tab components like `SortableTab`, `EditorFileTab`, and `BrowserTab` [src/renderer/src/components/tab-bar/SortableTab.tsx:39-48](), [src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-42](), [src/renderer/src/components/tab-bar/BrowserTab.tsx:73-89](). This shared model enables consistent drag-drop, reorder, and pane split functionality across different content types.

### Diagram: Terminal System - Natural Language to Code Entity Mapping

```mermaid
graph TD
  subgraph "RendererProcess"
    Terminal["Terminal.tsx"]
    TabBar["TabBar.tsx"]
    SortableTab["SortableTab.tsx"]
    EditorFileTab["EditorFileTab.tsx"]
    BrowserTab["BrowserTab.tsx"]
  end

  subgraph "StoreAndSharedLayer"
    AppStore["useAppStore"]
  end

  Terminal --> SortableTab
  TabBar --> SortableTab
  TabBar --> EditorFileTab
  TabBar --> BrowserTab
  SortableTab --> AppStore
  EditorFileTab --> AppStore
  BrowserTab --> AppStore
```

*Sources:*
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:39-48](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-42](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-89]()

---

## Component Hierarchy and Responsibilities

The terminal system UI comprises several interrelated components forming a hierarchy that supports flexible pane configurations and quick command palettes:

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `Terminal` | Root orchestrator for worktree activation and global terminal state. | [src/renderer/src/components/Terminal.tsx:1-9]() |
| `TabBar` | Manages tab strips, overflow scrolling, drag-and-scroll handlers, and entry menus. | [src/renderer/src/components/tab-bar/TabBar.tsx:14-114]() |
| `SortableTab` | Individual terminal or AI chat tab row supporting drag-and-drop, rename, and activity badges. | [src/renderer/src/components/tab-bar/SortableTab.tsx:39-48]() |
| `EditorFileTab` | Tab row for file editing views, supporting dirty indicators, diff modes, and renaming. | [src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-42]() |
| `BrowserTab` | Tab row for integrated browser pages, managing live URL descriptors and context actions. | [src/renderer/src/components/tab-bar/BrowserTab.tsx:73-89]() |

*Sources:*
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:39-48](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-42](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-89]()

---

## Major Subsystems

Each major subsystem is encapsulated in dedicated modules, documented in detail in child pages.

### 1. PTY Layer & Tab Management
This subsystem establishes PTY sessions via transports and dispatchers. It handles PTY spawning, writing, and data reading workflows, supporting local, SSH, and remote daemon backends. It manages the terminal tab lifecycle, including graceful shutdown per-worktree, remote/daemon adapters, and dead-session reconciliation.
*For details, see [PTY Layer & Tab Management](#5.1).*

### 2. Pane Manager & Terminal Pane Lifecycle
Terminal panes are managed via split and merge primitives, drag reordering, and layout serialization. This layer coordinates xterm.js addons, output scheduling, visibility resume, and recovery workflows across worktree transitions.
*For details, see [Pane Manager & Terminal Pane Lifecycle](#5.2).*

### 3. Terminal Themes & Appearance
The theming system resolves effective color schemes and font styles. It applies terminal CSS, geometry utilities, and supports importing Ghostty and Warp theme definitions.
*For details, see [Terminal Themes & Appearance](#5.3).*

### 4. Agent Completion & Notifications
Orca monitors PTY output and hooks for agent completion patterns. This subsystem manages process inspection queues, notification dispatch, and floating terminal attention UX.
*For details, see [Agent Completion & Notifications](#5.4).*

### 5. Native Chat Interface
For agent-enabled workflows, Orca provides a native chat overlay rendering AI agent conversations as structured messages, supporting message windowing, a composer, tool runs, and interactive question cards.
*For details, see [Native Chat Interface](#5.5).*

### 6. Keyboard, IME & Terminal Links
This subsystem handles custom keyboard shortcut policies, xterm bypass rules, Input Method Editor (IME) composition events, and terminal link detection and routing.
*For details, see [Keyboard, IME & Terminal Links](#5.6).*

---

## Tab Dragging and Layout Interaction

The system supports advanced drag-and-drop interactions using `@dnd-kit/sortable` [src/renderer/src/components/tab-bar/SortableTab.tsx:3-3](), [src/renderer/src/components/tab-bar/EditorFileTab.tsx:4-4](). Tabs maintain stable anchoring while sorting and dropping across pane groups.

### Diagram: Tab Drag Interaction to Layout Update Flow

```mermaid
graph LR
  subgraph "UIInteractionLayer"
    TabBar["TabBar.tsx"] --> SortableTab["SortableTab.tsx"]
  end

  subgraph "LogicAndStateLayer"
    SortableTab --> DndContext["useSortable"]
    DndContext --> AppStore["useAppStore"]
  end

  subgraph "LayoutRenderer"
    AppStore --> TabBar
  end
```

*Sources:*
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:3-142](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:4-79]()

---

**Sources:**
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:3-142](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:4-79](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-89](),
[src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts:59-78]()

---

# Page: PTY Layer & Tab Management

# PTY Layer & Tab Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/scripts/performance/terminal-stream/terminal-multiplex-ack-pacing-benchmark.mjs](config/scripts/performance/terminal-stream/terminal-multiplex-ack-pacing-benchmark.mjs)
- [src/main/ipc/pty/host-env/spawn-cwd.ts](src/main/ipc/pty/host-env/spawn-cwd.ts)
- [src/main/ipc/pty/host-env/types.ts](src/main/ipc/pty/host-env/types.ts)
- [src/main/ipc/pty/ipc/spawn-absent-binding-swap.ts](src/main/ipc/pty/ipc/spawn-absent-binding-swap.ts)
- [src/main/ipc/pty/ipc/spawn-commit.ts](src/main/ipc/pty/ipc/spawn-commit.ts)
- [src/main/ipc/pty/ipc/spawn-env-codex.ts](src/main/ipc/pty/ipc/spawn-env-codex.ts)
- [src/main/ipc/pty/ipc/spawn-options.ts](src/main/ipc/pty/ipc/spawn-options.ts)
- [src/main/ipc/pty/ipc/spawn-preflight.ts](src/main/ipc/pty/ipc/spawn-preflight.ts)
- [src/main/ipc/pty/ipc/spawn-state.ts](src/main/ipc/pty/ipc/spawn-state.ts)
- [src/main/ipc/pty/ipc/spawn-types.ts](src/main/ipc/pty/ipc/spawn-types.ts)
- [src/main/ipc/pty/pane/absent-pane-owner.ts](src/main/ipc/pty/pane/absent-pane-owner.ts)
- [src/main/ipc/pty/pane/pane-owner-replacement.ts](src/main/ipc/pty/pane/pane-owner-replacement.ts)
- [src/main/ipc/pty/pane/stable-owner.ts](src/main/ipc/pty/pane/stable-owner.ts)
- [src/main/ipc/pty/provider/local-configure.ts](src/main/ipc/pty/provider/local-configure.ts)
- [src/main/ipc/pty/pty-daemon-spawn-session-identity.test.ts](src/main/ipc/pty/pty-daemon-spawn-session-identity.test.ts)
- [src/main/ipc/pty/register-handlers.ts](src/main/ipc/pty/register-handlers.ts)
- [src/main/ipc/pty/runtime/controller-deps.ts](src/main/ipc/pty/runtime/controller-deps.ts)
- [src/main/ipc/pty/runtime/spawn-commit-response.ts](src/main/ipc/pty/runtime/spawn-commit-response.ts)
- [src/main/ipc/pty/runtime/spawn-commit.ts](src/main/ipc/pty/runtime/spawn-commit.ts)
- [src/main/ipc/pty/runtime/spawn-options.ts](src/main/ipc/pty/runtime/spawn-options.ts)
- [src/main/ipc/pty/runtime/spawn-preflight-wsl-background-hold.test.ts](src/main/ipc/pty/runtime/spawn-preflight-wsl-background-hold.test.ts)
- [src/main/ipc/pty/runtime/spawn-preflight.ts](src/main/ipc/pty/runtime/spawn-preflight.ts)
- [src/main/ipc/pty/runtime/spawn-state.ts](src/main/ipc/pty/runtime/spawn-state.ts)
- [src/main/ipc/pty/spawn-commit-assembly.ts](src/main/ipc/pty/spawn-commit-assembly.ts)
- [src/main/ipc/pty/spawn-commit-binding.ts](src/main/ipc/pty/spawn-commit-binding.ts)
- [src/main/ipc/pty/spawn-commit-publication.ts](src/main/ipc/pty/spawn-commit-publication.ts)
- [src/main/ipc/pty/spawn-host-env.ts](src/main/ipc/pty/spawn-host-env.ts)
- [src/main/ipc/pty/spawn-startup-target.ts](src/main/ipc/pty/spawn-startup-target.ts)
- [src/main/project-groups/folder-workspace-path-status.ts](src/main/project-groups/folder-workspace-path-status.ts)
- [src/main/runtime/browser/screencast/browser-screencast-subscriber-frame-delivery.ts](src/main/runtime/browser/screencast/browser-screencast-subscriber-frame-delivery.ts)
- [src/main/runtime/browser/screencast/orca-runtime-browser-screencast-frame-credit.test.ts](src/main/runtime/browser/screencast/orca-runtime-browser-screencast-frame-credit.test.ts)
- [src/main/runtime/browser/screencast/remote-browser-screencast-frame-admission.ts](src/main/runtime/browser/screencast/remote-browser-screencast-frame-admission.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-ack-window.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-ack-window.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-cleanup.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-cleanup.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-connection.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-connection.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-flow-control.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-flow-control.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-frame-delivery.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-frame-delivery.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-initial-snapshot.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-initial-snapshot.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-link-estimate.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-link-estimate.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-method.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-method.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-slot-frames.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-slot-frames.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-multiplex-yielded-queries.ts](src/main/runtime/rpc/methods/terminal/terminal-multiplex-yielded-queries.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-output-credit.ts](src/main/runtime/rpc/methods/terminal/terminal-output-credit.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-snapshot-publication.ts](src/main/runtime/rpc/methods/terminal/terminal-snapshot-publication.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-stream-extraction-characterization.test.ts](src/main/runtime/rpc/methods/terminal/terminal-stream-extraction-characterization.test.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-stream-replay.ts](src/main/runtime/rpc/methods/terminal/terminal-stream-replay.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-stream-resume-ledger.ts](src/main/runtime/rpc/methods/terminal/terminal-stream-resume-ledger.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-stream-tokens.ts](src/main/runtime/rpc/methods/terminal/terminal-stream-tokens.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-stream-types.ts](src/main/runtime/rpc/methods/terminal/terminal-stream-types.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-control-frames.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-control-frames.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-live.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-live.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-resume.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-resume.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-snapshot.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-snapshot.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-json-and-lease.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-json-and-lease.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-method.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-method.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-recovery-snapshot.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-recovery-snapshot.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscribe-types.ts](src/main/runtime/rpc/methods/terminal/terminal-subscribe-types.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscription-registration.test.ts](src/main/runtime/rpc/methods/terminal/terminal-subscription-registration.test.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-subscription-registration.ts](src/main/runtime/rpc/methods/terminal/terminal-subscription-registration.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-viewport-methods.ts](src/main/runtime/rpc/methods/terminal/terminal-viewport-methods.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-viewport-update.ts](src/main/runtime/rpc/methods/terminal/terminal-viewport-update.ts)
- [src/main/runtime/terminal/launch/terminal-create.ts](src/main/runtime/terminal/launch/terminal-create.ts)
- [src/main/runtime/terminal/launch/terminal-launch-result.ts](src/main/runtime/terminal/launch/terminal-launch-result.ts)
- [src/main/runtime/terminal/launch/terminal-split-surface.ts](src/main/runtime/terminal/launch/terminal-split-surface.ts)
- [src/main/runtime/terminal/layout/terminal-layout-queue.ts](src/main/runtime/terminal/layout/terminal-layout-queue.ts)
- [src/main/runtime/terminal/output/terminal-published-output-ring.ts](src/main/runtime/terminal/output/terminal-published-output-ring.ts)
- [src/main/workspace-hooks/hooks.ts](src/main/workspace-hooks/hooks.ts)
- [src/shared/git/commands/git-credential-prompt-env.ts](src/shared/git/commands/git-credential-prompt-env.ts)
- [src/shared/git/compatibility/git-binary-compatibility.test.ts](src/shared/git/compatibility/git-binary-compatibility.test.ts)
- [src/shared/shell/launch/terminal-git-credential-guard.ts](src/shared/shell/launch/terminal-git-credential-guard.ts)

</details>



The PTY Layer and Tab Management subsystem orchestrates terminal PTY process spawning, preflight checks, environment assembly, bidirectional data streaming, terminal tab lifecycle management, transports, multiplex/subscribe stream dispatchers, shutdown per-worktree, remote/daemon adapters, and dead-session reconciliation. It bridges native or remote shell processes to the Renderer UI (`xterm.js`) while maintaining stable tab configurations and robust recovery pipelines.

---

## PTY Spawn Preflight, Write & Data Flow

Orca's PTY subsystem handles the creation and lifetime of terminal sessions across local and remote environments. Spawning involves rigorous preflight checks, workspace admission verification, startup target resolution (including CWD fallbacks and WSL session context), and option assembly.

### Preflight and Startup Flow
1. **Admission & Provider Routing:** Spawning requests initiate through `prepareRuntimePtySpawn` [src/main/ipc/pty/runtime/spawn-preflight.ts:28-30]() or `preparePtyIpcSpawnPreflight` [src/main/ipc/pty/ipc/spawn-options.ts:12-12](), which verify workspace acceptance via `assertWorkspaceAcceptsNewPty` and resolve the execution host provider via `getProvider` [src/main/ipc/pty/runtime/spawn-preflight.ts:33-46]().
2. **Startup Target & CWD Resolution:** `resolvePtySpawnStartupTarget` inspects the project execution runtime, shell overrides, and resolves startup working directories with proper fallback handling [src/main/ipc/pty/spawn-startup-target.ts:82-84]().
3. **Option Assembly & Environment Patching:** Environment variables, deletion keys, and daemon flags are compiled via `buildPtyIpcSpawnOptions` and `assemblePtySpawnLaunchOptions` [src/main/ipc/pty/ipc/spawn-options.ts:12-27]().
4. **Data Flow & Transports:** The core renderer transport interface is defined by `PtyTransport` [src/renderer/src/components/terminal-pane/pty-transport-types.ts:1-143](), with local IPC transport implemented in `createIpcPtyTransport` [src/renderer/src/components/terminal-pane/pty-transport.ts:11-121]() and remote runtimes handled via `createRemoteRuntimePtyTransport` [src/renderer/src/components/terminal-pane/remote-runtime-pty-transport.ts:1-157]().

```mermaid
sequenceDiagram
    participant XTerm as "XTermRenderer"
    participant Transport as "createIpcPtyTransport"
    participant Dispatcher as "ensurePtyDispatcher"
    participant Preflight as "prepareRuntimePtySpawn"
    participant Provider as "LocalPtyProvider"

    XTerm->>Transport: "sendInput(data)"
    Transport->>Preflight: "Spawn / Reattach Request"
    Preflight->>Provider: "Initialize / Spawn Subprocess"
    Provider-->>Dispatcher: "Subprocess Data Chunk"
    Dispatcher-->>Transport: "Deliver PTY Data (Deferred Ack)"
    Transport-->>XTerm: "Write data to view"
```

**Sources:**
[src/main/ipc/pty/runtime/spawn-preflight.ts:28-30](), [src/main/ipc/pty/spawn-startup-target.ts:82-84](), [src/main/ipc/pty/ipc/spawn-options.ts:12-27](), [src/renderer/src/components/terminal-pane/pty-transport.ts:11-121](), [src/renderer/src/components/terminal-pane/remote-runtime-pty-transport.ts:1-157]()

---

## Transports and Multiplex/Subscribe Stream Dispatchers

To prevent listener leaks and manage out-of-process RPC data streams efficiently, Orca uses a multiplex connection model and binary stream subscription handlers.

### Stream Dispatch and Multiplexing
- **Slot Frame Installation:** `installMultiplexSlotFrames` configures opcodes for unsubscription, acknowledgments, input injection, pause states, output cadence, and viewport claims [src/main/runtime/rpc/methods/terminal/terminal-multiplex-slot-frames.ts:44-62]().
- **Binary Subscriptions:** `runTerminalBinarySubscription` sets up stream tokens, output batchers, and credit management to prevent buffer overflows [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary.ts:34-74]().
- **Multiplex Initialization:** `initializeMultiplexStream` establishes client capabilities, handles subscription listeners, and registers remote terminal view subscribers [src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts:21-39]().

```mermaid
graph TD
    A["ClientRequest"] --> B["initializeMultiplexStream"]
    B --> C["installMultiplexSlotFrames"]
    C --> D["TerminalStreamOpcode.Input"]
    C --> E["TerminalStreamOpcode.Output"]
    C --> F["TerminalStreamOpcode.Resize"]
    C --> G["TerminalStreamOpcode.SnapshotRequest"]
```

**Sources:**
[src/main/runtime/rpc/methods/terminal/terminal-multiplex-slot-frames.ts:44-62](), [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary.ts:34-74](), [src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts:21-39]()

---

## Tab Lifecycle & Worktree Integration

Terminal tabs represent user-facing containers bound to specific worktrees, governed by runtime creation and splitting mechanisms.

### Tab Lifecycle Actions
- **Terminal Creation:** `createTerminal` allocates terminal pane identities, manages idempotency callbacks, and commits workspace execution scopes [src/main/runtime/terminal/launch/terminal-create.ts:43-68]().
- **Split PTY Backed Terminals:** `OrcaRuntimeWithSplitPtyBackedTerminal` handles split operations (`splitPtyBackedTerminal`), calculating viewport placement, binding host session state, and establishing parent-child tab lineage [src/main/runtime/terminal/launch/terminal-split-surface.ts:35-58]().
- **Shutdown per Worktree:** Worktree removal cascades cleanups across active PTY controllers, terminating associated child processes and releasing stored view bindings.

**Sources:**
[src/main/runtime/terminal/launch/terminal-create.ts:43-68](), [src/main/runtime/terminal/launch/terminal-split-surface.ts:35-58]()

---

## Remote & Daemon Adapters

When running in distributed modes or utilizing out-of-process daemons, PTY operations are routed through specialized adapters and RPC endpoints.

- **Snapshot Publication:** `publishTerminalSubscribeBinarySnapshot` manages mobile fits, rendering mounts, recovery snapshots, and fallback buffering when client views reconnect [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-snapshot.ts:24-50]().
- **Remote Runtime Multiplexer:** Coordinates state synchronization across remote execution hosts, handling stream recovery, snapshot validation, and retry backoffs.

```mermaid
graph TD
    subgraph "RemoteClient"
        A["TerminalSubscriber"]
    end
    subgraph "MainRuntimeRPC"
        B["runTerminalBinarySubscription"]
        C["publishTerminalSubscribeBinarySnapshot"]
    end
    A --> B
    B --> C
```

**Sources:**
[src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary-snapshot.ts:24-50]()

---

## Dead-Session Reconciliation & Error Handling

When network partitions occur, daemons restart, or remote connections drop, sessions may become orphaned or unreattachable. 

- **Reconciliation & Adoption:** Spawning hooks check for pre-adopted stable panes and handle fresh spawn provider routing recoveries [src/main/ipc/pty/runtime/spawn-preflight.ts:32-52]().
- **Endpoint Loss Notification:** Multiplex streams subscribe to PTY endpoint losses to emit `WriteUnavailable` codes before client keystrokes fail [src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts:133-139]().

**Sources:**
[src/main/ipc/pty/runtime/spawn-preflight.ts:32-52](), [src/main/runtime/rpc/methods/terminal/terminal-multiplex-stream-initialization.ts:133-139]()

---

## Summary Diagram: Code Entity Mapping

This diagram maps natural language system concepts to their concrete code entities within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RuntimePtyPreflight"]
        B["MultiplexSlotFrames"]
        C["BinarySubscription"]
        D["TerminalSplitting"]
    end

    subgraph "CodeEntitySpace"
        A1["prepareRuntimePrerunSpawning[spawn-preflight.ts]"]
        B1["installMultiplexSlotFrames[terminal-multiplex-slot-frames.ts]"]
        C1["runTerminalBinarySubscription[terminal-subscribe-binary.ts]"]
        D1["OrcaRuntimeWithSplitPtyBackedTerminal[terminal-split-surface.ts]"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```

**Sources:**
[src/main/ipc/pty/runtime/spawn-preflight.ts:28-30](), [src/main/runtime/rpc/methods/terminal/terminal-multiplex-slot-frames.ts:44-44](), [src/main/runtime/rpc/methods/terminal/terminal-subscribe-binary.ts:34-34](), [src/main/runtime/terminal/launch/terminal-split-surface.ts:35-40]()

---

# Page: Pane Manager & Terminal Pane Lifecycle

# Pane Manager & Terminal Pane Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/styleguide/components.md](docs/styleguide/components.md)
- [src/main/codex/structured/catalog/codex-structured-service-tier.ts](src/main/codex/structured/catalog/codex-structured-service-tier.ts)
- [src/main/ipc/pty/provider/bind-listeners.ts](src/main/ipc/pty/provider/bind-listeners.ts)
- [src/main/ipc/pty/pty-write-ipc-validation.test.ts](src/main/ipc/pty/pty-write-ipc-validation.test.ts)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/first-run-guide.meta.json](src/main/runtime/__fixtures__/dsh-tui-0.17/first-run-guide.meta.json)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/first-run-guide.txt](src/main/runtime/__fixtures__/dsh-tui-0.17/first-run-guide.txt)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-draft-starting.meta.json](src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-draft-starting.meta.json)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-draft-starting.txt](src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-draft-starting.txt)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-empty.meta.json](src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-empty.meta.json)
- [src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-empty.txt](src/main/runtime/__fixtures__/dsh-tui-0.17/launchpad-empty.txt)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-02.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-02.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-03.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-03.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-04.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-04.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-05.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-05.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-07.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-07.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs.spec.ts)
- [src/main/runtime/orca-runtime-tests/orca-runtime-test-fixtures.spec.ts](src/main/runtime/orca-runtime-tests/orca-runtime-test-fixtures.spec.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-send-method.ts](src/main/runtime/rpc/methods/terminal/terminal-send-method.ts)
- [src/main/runtime/session-graph/session-graph-authority.ts](src/main/runtime/session-graph/session-graph-authority.ts)
- [src/main/runtime/session-lifecycle/close/close-mobile-session-tab.ts](src/main/runtime/session-lifecycle/close/close-mobile-session-tab.ts)
- [src/main/runtime/session-lifecycle/close/has-live-or-persisted-serve-or-ssh-owned-pty-binding.ts](src/main/runtime/session-lifecycle/close/has-live-or-persisted-serve-or-ssh-owned-pty-binding.ts)
- [src/main/runtime/session-lifecycle/projection/prune-mobile-session-tab-group-layout.ts](src/main/runtime/session-lifecycle/projection/prune-mobile-session-tab-group-layout.ts)
- [src/main/runtime/session-tabs/headless-tab-properties.ts](src/main/runtime/session-tabs/headless-tab-properties.ts)
- [src/main/runtime/session-tabs/headless-terminal-tab-close.ts](src/main/runtime/session-tabs/headless-terminal-tab-close.ts)
- [src/main/runtime/session-tabs/main-session-tab-group-placement.ts](src/main/runtime/session-tabs/main-session-tab-group-placement.ts)
- [src/main/runtime/session-tabs/main-session-tab-order.ts](src/main/runtime/session-tabs/main-session-tab-order.ts)
- [src/main/runtime/session-tabs/main-session-tab-rows.ts](src/main/runtime/session-tabs/main-session-tab-rows.ts)
- [src/main/runtime/session-tabs/mobile-session-hydration.ts](src/main/runtime/session-tabs/mobile-session-hydration.ts)
- [src/main/runtime/session-tabs/mobile-session-preservation.ts](src/main/runtime/session-tabs/mobile-session-preservation.ts)
- [src/main/runtime/session-tabs/mobile-session-publication-preservation.ts](src/main/runtime/session-tabs/mobile-session-publication-preservation.ts)
- [src/main/runtime/session-tabs/pty-backed-session-publication.ts](src/main/runtime/session-tabs/pty-backed-session-publication.ts)
- [src/main/runtime/session-tabs/session-tab-prototype-dispatch.test.ts](src/main/runtime/session-tabs/session-tab-prototype-dispatch.test.ts)
- [src/main/runtime/session-tabs/session-tabs-change-publication.ts](src/main/runtime/session-tabs/session-tabs-change-publication.ts)
- [src/main/runtime/session-tabs/session-tabs-headless-main-change.test.ts](src/main/runtime/session-tabs/session-tabs-headless-main-change.test.ts)
- [src/main/runtime/session-tabs/session-tabs-inventory.ts](src/main/runtime/session-tabs/session-tabs-inventory.ts)
- [src/main/runtime/session-tabs/session-tabs-main-rows-parity.test.ts](src/main/runtime/session-tabs/session-tabs-main-rows-parity.test.ts)
- [src/main/runtime/session-tabs/structured-session-tab-restoration.ts](src/main/runtime/session-tabs/structured-session-tab-restoration.ts)
- [src/main/runtime/terminal/input/terminal-agent-prompt-render.ts](src/main/runtime/terminal/input/terminal-agent-prompt-render.ts)
- [src/main/runtime/terminal/input/terminal-agent-prompt-resubmit.ts](src/main/runtime/terminal/input/terminal-agent-prompt-resubmit.ts)
- [src/main/runtime/terminal/input/terminal-agent-prompt.ts](src/main/runtime/terminal/input/terminal-agent-prompt.ts)
- [src/main/runtime/terminal/input/terminal-input-dispatch.ts](src/main/runtime/terminal/input/terminal-input-dispatch.ts)
- [src/main/runtime/terminal/layout/terminal-view-presence.ts](src/main/runtime/terminal/layout/terminal-view-presence.ts)
- [src/main/runtime/terminal/lifecycle/main-daemon-attachments.ts](src/main/runtime/terminal/lifecycle/main-daemon-attachments.ts)
- [src/main/runtime/terminal/recovery/resolve-terminal-pane.ts](src/main/runtime/terminal/recovery/resolve-terminal-pane.ts)
- [src/main/runtime/terminal/surface/main-terminal-surfaces.ts](src/main/runtime/terminal/surface/main-terminal-surfaces.ts)
- [src/main/runtime/terminal/surface/terminal-surface-index.ts](src/main/runtime/terminal/surface/terminal-surface-index.ts)
- [src/main/runtime/terminal/surface/terminal-surface-replies-main.test.ts](src/main/runtime/terminal/surface/terminal-surface-replies-main.test.ts)
- [src/main/runtime/terminal/wait/launched-agent-composer-readiness.ts](src/main/runtime/terminal/wait/launched-agent-composer-readiness.ts)
- [src/main/runtime/terminal/wait/terminal-delivery-refusal.ts](src/main/runtime/terminal/wait/terminal-delivery-refusal.ts)
- [src/main/runtime/terminal/wait/terminal-idle-polls.ts](src/main/runtime/terminal/wait/terminal-idle-polls.ts)
- [src/main/runtime/terminal/wait/terminal-wait.ts](src/main/runtime/terminal/wait/terminal-wait.ts)
- [src/main/runtime/terminal/wait/terminal-waiter.ts](src/main/runtime/terminal/wait/terminal-waiter.ts)
- [src/main/runtime/terminal/wait/titleless-pane-agent-identity.ts](src/main/runtime/terminal/wait/titleless-pane-agent-identity.ts)
- [src/main/runtime/terminal/wait/tui-idle-evidence-source.ts](src/main/runtime/terminal/wait/tui-idle-evidence-source.ts)
- [src/renderer/src/components/agent/AgentLaunchPicker.form.test.tsx](src/renderer/src/components/agent/AgentLaunchPicker.form.test.tsx)
- [src/renderer/src/components/agent/AgentLaunchSetupButton.retention.test.tsx](src/renderer/src/components/agent/AgentLaunchSetupButton.retention.test.tsx)
- [src/renderer/src/components/agent/AgentLaunchSetupButton.tsx](src/renderer/src/components/agent/AgentLaunchSetupButton.tsx)
- [src/renderer/src/components/agent/AgentLaunchSetupPanel.prompt.test.tsx](src/renderer/src/components/agent/AgentLaunchSetupPanel.prompt.test.tsx)
- [src/renderer/src/components/agent/AgentLaunchSetupPanel.tsx](src/renderer/src/components/agent/AgentLaunchSetupPanel.tsx)
- [src/renderer/src/components/agent/AgentLaunchSetupSubmenu.tsx](src/renderer/src/components/agent/AgentLaunchSetupSubmenu.tsx)
- [src/renderer/src/components/agent/agent-launch-picker-omnibox.test-fixture.tsx](src/renderer/src/components/agent/agent-launch-picker-omnibox.test-fixture.tsx)
- [src/renderer/src/components/agent/agent-launch-setup-option-rows.ts](src/renderer/src/components/agent/agent-launch-setup-option-rows.ts)
- [src/renderer/src/components/agent/launch-settings/AgentChoiceControls.tsx](src/renderer/src/components/agent/launch-settings/AgentChoiceControls.tsx)
- [src/renderer/src/components/agent/use-setup-model-highlight.ts](src/renderer/src/components/agent/use-setup-model-highlight.ts)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatModelCombobox.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatModelCombobox.tsx)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionOptionPickers.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionOptionPickers.tsx)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionOptionRows.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionOptionRows.tsx)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionSpeedButton.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatSessionSpeedButton.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntryRow.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntryRow.tsx)
- [src/renderer/src/components/tab-bar/tab-agent-launch-options.ts](src/renderer/src/components/tab-bar/tab-agent-launch-options.ts)
- [src/renderer/src/components/tab-bar/tab-bar-surface.tsx](src/renderer/src/components/tab-bar/tab-bar-surface.tsx)
- [src/renderer/src/components/tab-group/TabGroupPaneActionsMenu.tsx](src/renderer/src/components/tab-group/TabGroupPaneActionsMenu.tsx)
- [src/renderer/src/components/tab-group/TabGroupPanel.tsx](src/renderer/src/components/tab-group/TabGroupPanel.tsx)
- [src/renderer/src/components/tab-group/tab-drag-collision.ts](src/renderer/src/components/tab-group/tab-drag-collision.ts)
- [src/renderer/src/components/tab-group/tab-drag-hover-preview.ts](src/renderer/src/components/tab-group/tab-drag-hover-preview.ts)
- [src/renderer/src/components/tab-group/tab-drag-preview-activation.ts](src/renderer/src/components/tab-group/tab-drag-preview-activation.ts)
- [src/renderer/src/components/tab-group/useTabDragSplit.ts](src/renderer/src/components/tab-group/useTabDragSplit.ts)
- [src/renderer/src/components/terminal-pane/pty-transport/remote-runtime/remote-runtime-pty-transport-unpublished-host-graph.test.ts](src/renderer/src/components/terminal-pane/pty-transport/remote-runtime/remote-runtime-pty-transport-unpublished-host-graph.test.ts)
- [src/renderer/src/components/ui/button.fixture.tsx](src/renderer/src/components/ui/button.fixture.tsx)
- [src/renderer/src/components/ui/select.tsx](src/renderer/src/components/ui/select.tsx)
- [src/renderer/src/components/ui/toggle.tsx](src/renderer/src/components/ui/toggle.tsx)
- [src/renderer/src/runtime/files/mutations/runtime-file-write-disk-precondition.test.ts](src/renderer/src/runtime/files/mutations/runtime-file-write-disk-precondition.test.ts)
- [src/renderer/src/runtime/hosted-terminals/recovery/evidence/web-session-terminal-orphan-recovery-cache.ts](src/renderer/src/runtime/hosted-terminals/recovery/evidence/web-session-terminal-orphan-recovery-cache.ts)
- [src/renderer/src/runtime/hosted-terminals/recovery/panes/web-session-terminal-orphan-recovery-pane.ts](src/renderer/src/runtime/hosted-terminals/recovery/panes/web-session-terminal-orphan-recovery-pane.ts)
- [src/renderer/src/runtime/hosted-terminals/recovery/panes/web-session-terminal-pending-handle-recovery.test.ts](src/renderer/src/runtime/hosted-terminals/recovery/panes/web-session-terminal-pending-handle-recovery.test.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-terminal-tabs.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-terminal-tabs.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/terminal-build.ts](src/renderer/src/runtime/web-session-tabs-sync/terminal-build.ts)
- [src/renderer/src/store/slices/tabs/create-tabs-slice.ts](src/renderer/src/store/slices/tabs/create-tabs-slice.ts)
- [src/renderer/src/store/slices/tabs/tabs-drag-preview-actions.ts](src/renderer/src/store/slices/tabs/tabs-drag-preview-actions.ts)
- [src/shared/agent-launch/picker/agent-launch-picker-catalog.ts](src/shared/agent-launch/picker/agent-launch-picker-catalog.ts)
- [src/shared/agent-launch/picker/agent-launch-picker-search.ts](src/shared/agent-launch/picker/agent-launch-picker-search.ts)
- [src/shared/agent-launch/picker/agent-launch-picker.ts](src/shared/agent-launch/picker/agent-launch-picker.ts)
- [tests/e2e/narrow-tab-group-drag-handle.spec.ts](tests/e2e/narrow-tab-group-drag-handle.spec.ts)
- [tests/e2e/native-chat-startup-option-pickers.unit.test.ts](tests/e2e/native-chat-startup-option-pickers.unit.test.ts)
- [tests/e2e/tab-drag-scrolled-strip.spec.ts](tests/e2e/tab-drag-scrolled-strip.spec.ts)

</details>



This page provides an in-depth technical overview of the pane manager subsystem in Orca, detailing how terminal panes are created, split, merged, reordered, themed, and managed through their lifecycle. The focus lies on the `PaneManager` class, terminal pane lifecycle hooks, global effects for visibility and resource management, integration of `xterm.js` addons, output scheduling, and layout serialization for persistence.

---

## Pane Manager Engine

The `PaneManager` class is the core orchestrator of terminal pane layout and lifecycle in Orca's renderer process. It is a non-React, DOM-driven system managing panes as DOM containers, split dividers, and embedded `xterm.js` terminals [src/renderer/src/lib/pane-manager/pane-manager.ts:73-121]().

### Key Responsibilities

- **Pane Creation and Initialization**  
  The method `createInitialPane` creates a terminal pane and its corresponding DOM nodes via `createInitialManagedPane`, instantiates and opens an `xterm.js` terminal with essential addons (WebGL, Fit, Search, Serialize, Unicode11, WebLinks), and mounts the pane container inside a root element [src/renderer/src/lib/pane-manager/pane-manager.ts:123-125]() and [src/renderer/src/lib/pane-manager/pane-dom-creation.ts:33-162](). The terminal is opened into a dedicated `xtermContainer` and configured with lifecycle hooks [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:34-133]().

- **Splitting and Merging Panes**  
  Splitting is implemented via `splitPane` (routing to `splitPaneOnManager`), which wraps the current pane container in a new split container (vertical or horizontal) and creates a new sibling pane beside it [src/renderer/src/lib/pane-manager/pane-manager.ts:127-133]() and [src/renderer/src/lib/pane-manager/pane-manager-tree-mutations.ts](). This involves creating a draggable splitter divider for user-adjustable split sizes [src/renderer/src/lib/pane-manager/pane-manager.ts:108](). Merging is performed by closing panes (`closePane`), promoting sibling containers to replace merged splits, and cleaning redundant DOM wrappers [src/renderer/src/lib/pane-manager/pane-manager.ts:150-152]().

- **Drag Reordering**  
  Drag-to-reorder operations are supported by hook-based drag state management, initiated via pointer events (`beginPaneDragFromPointerDown`), tracked by `createDragReorderState`, and resolved with `handlePaneDrop` [src/renderer/src/lib/pane-manager/pane-manager.ts:18,87]().

- **Rendering & GPU Resource Control**  
  The manager applies GPU acceleration selectively per pane, attaching the WebGL addon if enabled and supported (`shouldUseTerminalWebgl`), and suspends terminal rendering when panes are hidden to conserve GPU resources [src/renderer/src/lib/pane-manager/pane-manager.ts:94](), [src/renderer/src/lib/pane-manager/pane-rendering-control.ts](), and [src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts:89-97](). WebGL is disposed and rebuilt as needed on visibility toggles and context loss events [src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts:128-160,162-176]().

- **ID and Identity Management**  
  A `PaneIdentityRegistry` assigns durable numeric IDs to panes keyed by their stable leaf UUIDs (`TerminalLeafId`). This enables persistent pane identity through React re-renders or remounts and consistency in layout serialization [src/renderer/src/lib/pane-manager/pane-manager.ts:83]() and [src/renderer/src/lib/pane-manager/pane-manager-types.ts:115-121]().

### Diagram: Pane Manager and Code Entities

Title: "Pane Manager and Code Entities"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["PaneManagerCore"]
    B["TerminalInstances"]
    C["LayoutSplitting"]
  end
  subgraph "CodeEntitySpace"
    PM["PaneManager\n(src/renderer/src/lib/pane-manager/pane-manager.ts)"] -->|Manages| P["ManagedPaneInternal\n(src/renderer/src/lib/pane-manager/pane-manager-types.ts)"]
    P -->|Wraps| T["Terminal\n(@xterm/xterm)"]
    PM -->|Splits via| SO["splitPaneOnManager\n(src/renderer/src/lib/pane-manager/pane-manager.ts)"]
    SO -->|Creates DOM| DOM["createPaneDOM\n(src/renderer/src/lib/pane-manager/pane-dom-creation.ts)"]
  end
  A -.-> PM
  B -.-> T
  C -.-> SO
```
Sources: [src/renderer/src/lib/pane-manager/pane-manager.ts:73-133](), [src/renderer/src/lib/pane-manager/pane-manager-types.ts:115-128](), [src/renderer/src/lib/pane-manager/pane-dom-creation.ts:23-31]()

---

## Terminal Pane Lifecycle & Visibility

Managing terminal panes involves tracking UI visibility and resource constraints, particularly Chromium's WebGL context limits. These effects are orchestrated globally via `useTerminalPaneGlobalEffects` [src/renderer/src/components/terminal-pane/use-terminal-pane-global-effects.ts:64-183]().

### Visibility Lifecycle

- **`hideTerminalVisibility`**  
  Invoked when panes become hidden (`isVisible` or `isWorktreeActive` drops), this function captures viewport positions, suspends terminal rendering and GPU resources, and marks the pane hidden reason (e.g., `'surface'` or `'tab'`) [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:142-162]().

- **`resumeTerminalVisibility`**  
  On pane reveal, clears stale link hover caches, synchronizes viewport scroll intents, restores scrollback buffers, reattaches WebGL rendering, fits pane size, and triggers repaint [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:62-140](). Two paths exist: a "light" resume for intra-worktree tab switches (`shouldUseLightTabResume`) and a "heavy" resume for full reattachment [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:85-112]().

- **`recoverVisibleTerminalWindowWake`**  
  Handles system-level wake events by forcing flushes, refreshing scroll state, and resetting glyph atlases on all visible panes to maintain consistent rendering after OS sleep [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:55-60]().

### Diagram: Terminal Visibility and Code Entities

Title: "Terminal Visibility and Code Entities"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    V["VisibilityEffects"]
    R["ResumeTerminal"]
    W["WindowWakeRecovery"]
  end
  subgraph "CodeEntitySpace"
    E["useTerminalPaneGlobalEffects\n(src/renderer/src/components/terminal-pane/use-terminal-pane-global-effects.ts)"] -->|Calls| RV["resumeTerminalVisibility\n(src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts)"]
    RV -->|Reattaches GPU| WGL["attachWebgl\n(src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts)"]
    E -->|Recovers Wake| WK["recoverVisibleTerminalWindowWake\n(src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts)"]
  end
  V -.-> E
  R -.-> RV
  W -.-> WK
```
Sources: [src/renderer/src/components/terminal-pane/use-terminal-pane-global-effects.ts:64-183](), [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:55-162](), [src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts:89-97]()

---

## xterm.js Addon Configuration & Management

Orca adds multiple `xterm.js` addons to terminal panes to enhance capabilities and performance.

### Addons Loaded on Terminal Open (Function: `openTerminal`)

- **FitAddon**: Dynamically fits terminal size based on container changes [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:59]().
- **SearchAddon**: Enables text search within the terminal buffer [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:60]().
- **SerializeAddon**: Allows capturing terminal content for restoration [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:61]().
- **Unicode11Addon**: Correctly handles complex CJK and emoji wide characters [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:62]().
- **WebLinksAddon**: Auto-detects URLs for clickable interaction [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:63]().
- **WebglAddon**: Conditionally attaches GPU-accelerated rendering [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:119-121]().

### Additional Addon Features and Lifecycle

- **LigaturesAddon**: Supports runtime toggling of font ligatures. Enabling ligatures triggers a WebGL atlas rebuild to incorporate new glyph shapes [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:112-114]().
- **Terminal IME Candidate Anchor**: Synchronizes the IME candidate window's position with the terminal cursor [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:106]().
- **Mouse Wheel Sensitivity**: Applies multipliers, configurable via settings, for smooth scrolling [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:64-66]().

Sources: [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:34-133]()

---

## Output Scheduler

The `pane-terminal-output-scheduler.ts` module manages how terminal output is written to `xterm.js` instances, optimizing for performance and responsiveness, especially when terminals are hidden or have large backlogs.

### Key Functions

- **`writeTerminalOutput`**: The primary entry point for writing data to a terminal. It queues output and dispatches it based on foreground/background status and latency sensitivity [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:51-57]().
- **`flushTerminalOutput`**: Forces queued output to be written to the terminal immediately, optionally with a character limit. This is crucial for visibility resume and recovery scenarios [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:59-64]().
- **`requestTerminalBacklogRecovery`**: Initiates a recovery process for terminals with pending output, ensuring that hidden output eventually renders [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:66-69]().
- **`waitForTerminalOutputParsed`**: Returns a Promise that resolves when all pending output for a terminal has been parsed by `xterm.js`. This is used to ensure the terminal state is settled before further operations, such as serialization or rendering updates [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:71-105]().

### Scheduling Logic

The scheduler distinguishes between foreground and background writes:
- **Background writes**: Coalesced and drained periodically to avoid overwhelming the renderer, especially for hidden terminals [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.test.ts:34-47]().
- **Foreground writes**: Prioritized and drained more frequently to maintain responsiveness for visible terminals [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.test.ts:117-138]().

The scheduler also includes mechanisms to detect and recover from stalled write pipelines, ensuring terminal output eventually appears even under adverse conditions [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:1-5]().

Sources: [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:1-105](), [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.test.ts:34-47,117-138]()

---

## Layout Serialization & Recovery

### Layout Serialization

The pane manager serializes the tree structure of pane splits into a layout snapshot preserving:
- The tree shape of splits (vertical/horizontal).
- The flex ratio of sibling panes for size persistence.
- Leaf pane IDs (`leafId`) used to restore persistent state [src/renderer/src/lib/pane-manager/pane-manager-types.ts:115-121]().

### Scroll State Persistence

`ScrollState` records the current buffer type, viewport position, and logical line anchors [src/renderer/src/lib/pane-manager/pane-manager-types.ts:147-155](). Recovery helpers ensure that scroll positions are maintained even after terminal resizing (reflow) by using markers to track specific content.

Sources: [src/renderer/src/lib/pane-manager/pane-manager-types.ts:115-121,147-155]()

---

## Summary Table of Key Code Entities

| Feature                      | Code Entity / File                                       | Description                                                  |
|-----------------------------|----------------------------------------------------------|--------------------------------------------------------------|
| Pane Manager Class           | `PaneManager` — `src/renderer/src/lib/pane-manager/pane-manager.ts`                       | Core layout, creation/destruction, split & drag logic        |
| Pane Lifecycle Hooks         | `openTerminal()` — `src/renderer/src/lib/pane-manager/pane-lifecycle.ts` | Imperative DOM and addon setup/teardown                      |
| Split Tree Ops               | `splitPane()` — `src/renderer/src/lib/pane-manager/pane-manager.ts` | Low-level DOM split manipulation                             |
| Visibility Control           | `resumeTerminalVisibility()`, `hideTerminalVisibility()` — `src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts`| Rendering suspension and resource recovery logic             |
| Output Scheduling            | `writeTerminalOutput()`, `flushTerminalOutput()` — `src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts` | Manages efficient terminal output to `xterm.js` instances |
| GPU Rendering                | `attachWebgl()`, `disposeWebgl()` — `src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts`               | WebGL lifecycle and texture atlas management                 |

Sources: [src/renderer/src/lib/pane-manager/pane-manager.ts:73-121](), [src/renderer/src/lib/pane-manager/pane-lifecycle.ts:34-133](), [src/renderer/src/components/terminal-pane/terminal-visibility-resume.ts:62-162](), [src/renderer/src/lib/pane-manager/pane-terminal-output-scheduler.ts:51-64](), [src/renderer/src/lib/pane-manager/pane-webgl-renderer.ts:128-160]()

---

# Page: Terminal Themes & Appearance

# Terminal Themes & Appearance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/plugin-syntax.md](docs/reference/plugin-syntax.md)
- [docs/reference/plugin-theme-tokens.md](docs/reference/plugin-theme-tokens.md)
- [docs/reference/plugin-themes.md](docs/reference/plugin-themes.md)
- [src/renderer/src/app-shell/appearance/plugin-theme-contrast-rules.ts](src/renderer/src/app-shell/appearance/plugin-theme-contrast-rules.ts)
- [src/renderer/src/app-shell/appearance/use-app-theme-paint.ts](src/renderer/src/app-shell/appearance/use-app-theme-paint.ts)
- [src/renderer/src/app-shell/use-document-appearance.ts](src/renderer/src/app-shell/use-document-appearance.ts)
- [src/renderer/src/assets/main.css](src/renderer/src/assets/main.css)
- [src/renderer/src/attention/unread/unread-badge-count-selector.ts](src/renderer/src/attention/unread/unread-badge-count-selector.ts)
- [src/renderer/src/attention/unread/unread-bucket-record-equality.ts](src/renderer/src/attention/unread/unread-bucket-record-equality.ts)
- [src/renderer/src/component-fixtures/component-fixture-explorer.tsx](src/renderer/src/component-fixtures/component-fixture-explorer.tsx)
- [src/renderer/src/components/browser-extension-install-dialog.tsx](src/renderer/src/components/browser-extension-install-dialog.tsx)
- [src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts](src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts](src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts)
- [src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts](src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts)
- [src/renderer/src/components/right-sidebar/activity-bar/activity-bar-buttons.tsx](src/renderer/src/components/right-sidebar/activity-bar/activity-bar-buttons.tsx)
- [src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-header.tsx](src/renderer/src/components/sidebar/workspace-card/surface/worktree-card-header.tsx)
- [src/renderer/src/components/sidebar/workspace-card/template/card-identity-parts.tsx](src/renderer/src/components/sidebar/workspace-card/template/card-identity-parts.tsx)
- [src/renderer/src/components/tab-bar/ThemeSelection.fixture.tsx](src/renderer/src/components/tab-bar/ThemeSelection.fixture.tsx)
- [src/renderer/src/hooks/use-split-divider-setting.ts](src/renderer/src/hooks/use-split-divider-setting.ts)
- [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts](src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts)
- [src/renderer/src/main.tsx](src/renderer/src/main.tsx)
- [src/renderer/src/popout.tsx](src/renderer/src/popout.tsx)
- [src/renderer/src/space.tsx](src/renderer/src/space.tsx)
- [src/renderer/src/web/WebConnect.tsx](src/renderer/src/web/WebConnect.tsx)
- [src/renderer/src/web/main.tsx](src/renderer/src/web/main.tsx)
- [src/shared/plugins/artifacts/plugin-icon-theme-artifact.test.ts](src/shared/plugins/artifacts/plugin-icon-theme-artifact.test.ts)
- [src/shared/plugins/artifacts/plugin-syntax-artifact.test.ts](src/shared/plugins/artifacts/plugin-syntax-artifact.test.ts)
- [src/shared/plugins/artifacts/plugin-syntax-artifact.ts](src/shared/plugins/artifacts/plugin-syntax-artifact.ts)
- [src/shared/plugins/artifacts/plugin-theme-artifact.ts](src/shared/plugins/artifacts/plugin-theme-artifact.ts)
- [src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts](src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts)
- [src/shared/plugins/artifacts/plugin-theme-token-reference-doc.ts](src/shared/plugins/artifacts/plugin-theme-token-reference-doc.ts)
- [src/shared/plugins/manifest/plugin-schema-field-docs.ts](src/shared/plugins/manifest/plugin-schema-field-docs.ts)

</details>



The terminal theming and document appearance system in Orca provides a comprehensive framework for managing the appearance of integrated terminal panes using `xterm.js` (`src/renderer/src/lib/terminal-theme.ts` [src/renderer/src/lib/terminal-theme.ts:7-26](), `src/renderer/src/components/terminal-pane/terminal-appearance.ts` [src/renderer/src/components/terminal-pane/terminal-appearance.ts:35-177]()), alongside a robust plugin app-theme token engine, contrast validation rules, and background composition (`src/renderer/src/app-shell/use-document-appearance.ts` [src/renderer/src/app-shell/use-document-appearance.ts:35-164](), `docs/reference/plugin-themes.md` [docs/reference/plugin-themes.md:1-54]()). 

This page details the implementation of the terminal and application appearance systems, covering theme definitions, resolution logic, plugin theme tokens, contrast enforcement rules, previews, terminal CSS/geometry, and external theme imports (Ghostty and Warp).

---

## Theme Definitions & Resolution

Orca includes an extensive collection of terminal themes structured as `ITheme` objects compatible with `xterm.js`. The theme catalog and resolution logic are implemented in the shared terminal theme library and terminal appearance layers.

Themes are grouped into predefined categories:
- **Defaults**: Core Orca default dark and light themes (e.g., "Ghostty Default Style Dark", "Builtin Tango Light").
- **Built-in**: Standard dark/light, classic, and extended themes enumerated by `getBuiltinTheme()` [src/renderer/src/lib/terminal-theme.ts:7-10]().

Users can customize colors at a granular level by overriding specific color slots through settings (`terminalColorOverrides`), which are layered atop base theme objects during composition [src/renderer/src/components/terminal-pane/terminal-appearance.ts:72-76]().

The theme resolution pipeline produces the effective terminal appearance by combining:
1. The current theme name or explicit theme object from settings or system fallback.
2. User overrides for colors, cursor opacity, and background opacity.
3. Alignment with system dark/light mode via `systemPrefersDark`.

The core resolving function is `resolveEffectiveTerminalAppearance()`, which returns the resolved theme alongside appearance mode metadata [src/renderer/src/lib/terminal-theme.ts:25-26]().

Sources: [src/renderer/src/lib/terminal-theme.ts:7-26](), [src/renderer/src/components/terminal-pane/terminal-appearance.ts:35-92]()

---

## Plugin Theme Tokens & Contrast Rules

Plugins contribute app-level themes (`orca-plugin.json` `contributes.themes`), terminal themes, and icon themes (`docs/reference/plugin-themes.md` [docs/reference/plugin-themes.md:1-7]()). 

### Token Architecture & Fallbacks

App themes define token mappings over CSS custom properties (`src/renderer/src/assets/main.css` [src/renderer/src/assets/main.css:60-146](), `src/shared/plugins/artifacts/plugin-theme-token-reference-doc.ts` [src/shared/plugins/artifacts/plugin-theme-token-reference-doc.ts:14-93]()). When optional tokens are omitted, they fall back through structured derivation rules (`src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts` [src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts:19-80](), `docs/reference/plugin-theme-tokens.md` [docs/reference/plugin-theme-tokens.md:7-75]()):
- `--background` and `--foreground` are required.
- Secondary surfaces (`--card`, `--popover`, `--sidebar`, etc.) derive safely from background and foreground fills when omitted.
- Translucent or specialized slots (`--worktree-sidebar-active`, `--chat-user-message`, `--chat-selection`) compute color-mix expressions against canvas layers.

### Contrast Enforcement Rules

To prevent unreadable text or broken UIs, Orca enforces strict contrast ratchets during plugin theme parsing and code editor theme derivation (`docs/reference/plugin-themes.md` [docs/reference/plugin-themes.md:31-43](), `src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts` [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts:11-16]()):
- **Text / Surface Pairs**: Every text and surface pair (e.g., `--background`/`--foreground`, `--primary`/`--primary-foreground`) must maintain an opaque contrast ratio of at least **4.5:1**. Failing pairs are dropped back to built-in fallbacks.
- **Syntax Contrast**: Built-in syntax highlighting scopes checked against the editor background require at least **3:1** contrast (`MIN_SYNTAX_CONTRAST`) [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts:11-16]().
- **Special Tokens**: `--text-link` requires 4.5:1 on `--editor-surface`, `--editor-selection` requires 4.5:1 under `--foreground`, and git decorations require 3:1 on `--sidebar`.

Sources: [docs/reference/plugin-themes.md:31-43](), [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts:11-83](), [src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts:19-80]()

---

## Data Flow: Theme Resolution & Application

The following diagram illustrates how terminal and document appearance properties flow from global settings and plugin stores into active runtime components (`xterm.js`, Monaco, and CSS root variables).

```mermaid
graph TD
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        NLS_Settings["Global Settings & Plugin Themes"]
        NLS_Resolution["Theme Resolution & Contrast Gates"]
        NLS_Application["Terminal & Editor Application"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        GS["GlobalSettings Object"]
        RETA["resolveEffectiveTerminalAppearance src/renderer/src/lib/terminal-theme.ts"]
        CATT["composeActiveTerminalTheme src/renderer/src/components/terminal-pane/terminal-appearance.ts"]
        UDA["useDocumentAppearance src/renderer/src/app-shell/use-document-appearance.ts"]
        PMT["derivePluginMonacoTheme src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts"]
        ATA["applyTerminalAppearance src/renderer/src/components/terminal-pane/terminal-appearance.ts"]
    end

    NLS_Settings --> GS
    GS --> RETA
    GS --> UDA
    NLS_Resolution --> RETA
    RETA --> CATT
    UDA --> PMT
    NLS_Application --> CATT
    CATT --> ATA
    PMT --> ATA
```
Sources: [src/renderer/src/lib/terminal-theme.ts:7-26](), [src/renderer/src/components/terminal-pane/terminal-appearance.ts:54-177](), [src/renderer/src/app-shell/use-document-appearance.ts:35-164](), [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts:58-147]()

---

## Previews & Document Appearance

Document appearance is orchestrated globally by the `useDocumentAppearance()` hook [src/renderer/src/app-shell/use-document-appearance.ts:35-164]() and applied during bootstrap in renderer entry points (`src/renderer/src/main.tsx` [src/renderer/src/main.tsx:55-60](), `src/renderer/src/popout.tsx` [src/renderer/src/popout.tsx:33-52](), `src/renderer/src/space.tsx` [src/renderer/src/space.tsx:27-28]()).

### Background Images & Videos

Plugins may contribute background images and looping video layers (`docs/reference/plugin-themes.md` [docs/reference/plugin-themes.md:96-120]()):
- Background opacity, sizing, and position attributes are parsed and validated via `tolerantPluginThemeBackgroundRegistration` [src/renderer/src/app-shell/use-document-appearance.ts:70-73]().
- Videos (`videoPath`) are conditioned on user reduced motion settings, window active states, and surface opacity thresholds (`surfaceOpacity < 1`) [src/renderer/src/app-shell/use-document-appearance.ts:120-136]() to prevent unnecessary GPU decoding overhead.

### Terminal Settings Preview

The `TerminalSettingsPreview` component provides a live preview of terminal typography, sizing, line height, cursor style, and theme options [src/renderer/src/components/settings/TerminalSettingsPreview.tsx:52-145](). It instantiates an isolated `xterm.js` terminal, applies theme composition functions, and mirrors production configuration flags such as `minimumContrastRatio` [src/renderer/src/components/dashboard-popout/preview-terminal-options.test.ts:63-78]().

Sources: [src/renderer/src/app-shell/use-document-appearance.ts:35-164](), [src/renderer/src/components/settings/TerminalSettingsPreview.tsx:52-159](), [docs/reference/plugin-themes.md:96-120]()

---

## Terminal CSS, Geometry & Application

The terminal layout and visual styles are governed by stylesheet rules (`src/renderer/src/assets/terminal.css`) and integration layers:
- **`terminal-container`**: Manages the flex containment ensuring terminal views occupy available space [src/renderer/src/assets/terminal.css:3-7]().
- **`pane-manager-root`**: Handles multi-pane layouts, resizable splits (`pane-divider`, `pane-drag-handle`), and drop overlays [src/renderer/src/assets/terminal.css:15-116]().
- **`applyTerminalAppearance()`**: Directly updates active terminal panes managed by `PaneManager` (`src/renderer/src/lib/pane-manager/pane-manager.ts` [src/renderer/src/lib/pane-manager/pane-manager.ts:73-121]()). It compares composed themes using `composedTerminalThemesEqual` to avoid redundant WebGL or DOM canvas reloads [src/renderer/src/components/terminal-pane/terminal-appearance.ts:113-136]().
- **OSC 10/11 Synchronization**: Publishes terminal view attributes so external queries and TUI streams correctly receive window background and foreground color feedback [src/renderer/src/components/terminal-pane/terminal-appearance.ts:151-153]().

Sources: [src/renderer/src/components/terminal-pane/terminal-appearance.ts:113-177](), [src/renderer/src/lib/pane-manager/pane-manager.ts:73-121]()

---

## Theme Import Pipelines: Ghostty & Warp

Orca supports importing external terminal color schemes from third-party terminal emulators such as Ghostty and Warp.

- **Ghostty Import**: The main process parses Ghostty configuration files, mapping numeric config values and extended color palettes to Orca's theme structure (`src/main/ghostty/mapper-extended.test.ts` [src/main/ghostty/mapper-extended.test.ts:4-27]()). It handles parameters like `split-divider-color`, `unfocused-split-opacity`, and window padding dimensions [src/main/ghostty/mapper-extended.test.ts:4-166](). Safe integer parsing (`parseStrictInt`) and padding average calculations prevent malformed inputs [src/main/ghostty/numeric-config-values.ts:1-26]().
- **Warp Import**: Converts Warp YAML theme definitions into compatible `ITheme` structures for runtime application.

Sources: [src/main/ghostty/mapper-extended.test.ts:4-166](), [src/main/ghostty/numeric-config-values.ts:1-26]()

---

## Entity Mapping: Theming & Appearance Subsystems

The diagram below maps abstract appearance workflows directly to the codebase entities responsible for theme resolution, validation, and application.

```mermaid
graph LR
    subgraph "Natural_Language_Concepts" ["Natural Language Concepts"]
        Concept_Resolution["Theme Resolution"]
        Concept_Tokens["Plugin Token Validation"]
        Concept_Contrast["Contrast Ratio Ratchets"]
        Concept_Application["Terminal Appearance Sync"]
    end

    subgraph "Code_Entities" ["Code Entities"]
        CE_Theme["resolveEffectiveTerminalAppearance src/renderer/src/lib/terminal-theme.ts"]
        CE_Compose["composeActiveTerminalTheme src/renderer/src/components/terminal-pane/terminal-appearance.ts"]
        CE_Contrast["contrastRatio src/shared/color/rgba-contrast.ts"]
        CE_Apply["applyTerminalAppearance src/renderer/src/components/terminal-pane/terminal-appearance.ts"]
        CE_DocApp["useDocumentAppearance src/renderer/src/app-shell/use-document-appearance.ts"]
    end

    Concept_Resolution --> CE_Theme
    Concept_Resolution --> CE_Compose
    Concept_Tokens --> CE_DocApp
    Concept_Contrast --> CE_Contrast
    Concept_Application --> CE_Apply
```
Sources: [src/renderer/src/lib/terminal-theme.ts:7-26](), [src/renderer/src/components/terminal-pane/terminal-appearance.ts:54-177](), [src/renderer/src/app-shell/use-document-appearance.ts:35-164]()

---

## Summary

Orca's terminal and appearance subsystem provides a performant, reactive pipeline by:
- Resolving effective themes dynamically from settings, system dark mode state, and user overrides.
- Enforcing WCAG contrast ratchets (4.5:1 for text pairs, 3:1 for syntax scopes) to ensure readability.
- Optimizing WebGL and canvas renderers via value-equality checks (`composedTerminalThemesEqual`).
- Supporting rich customization including background images, looping videos, and external theme imports from Ghostty and Warp.

Complete Sources:
- [src/renderer/src/assets/main.css:1-146]()
- [src/renderer/src/app-shell/use-document-appearance.ts:35-164]()
- [docs/reference/plugin-themes.md:1-120]()
- [docs/reference/plugin-theme-tokens.md:1-75]()
- [src/shared/plugins/artifacts/plugin-theme-token-reference-doc.ts:14-93]()
- [src/shared/plugins/artifacts/plugin-theme-css-fallbacks.ts:19-80]()
- [src/renderer/src/lib/editor/appearance/plugin-monaco-theme.ts:11-147]()
- [src/renderer/src/components/terminal-pane/terminal-appearance.ts:35-177]()
- [src/renderer/src/lib/terminal-theme.ts:7-26]()
- [src/main/ghostty/mapper-extended.test.ts:4-166]()
- [src/main/ghostty/numeric-config-values.ts:1-26]()

---

# Page: Agent Completion & Notifications

# Agent Completion & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/STYLEGUIDE.md](docs/STYLEGUIDE.md)
- [src/main/agent-hooks/README.md](src/main/agent-hooks/README.md)
- [src/main/agent-hooks/server/agent-exit-evidence.ts](src/main/agent-hooks/server/agent-exit-evidence.ts)
- [src/main/agent-hooks/server/program-status/facet-store.ts](src/main/agent-hooks/server/program-status/facet-store.ts)
- [src/main/agent-hooks/server/program-status/hook-precedence.ts](src/main/agent-hooks/server/program-status/hook-precedence.ts)
- [src/main/agent-hooks/server/revisioned-map.ts](src/main/agent-hooks/server/revisioned-map.ts)
- [src/main/agent-hooks/server/server-authority-aliases.ts](src/main/agent-hooks/server/server-authority-aliases.ts)
- [src/main/agent-hooks/server/server-authority-evidence.ts](src/main/agent-hooks/server/server-authority-evidence.ts)
- [src/main/agent-hooks/server/server-claude-status-rules.ts](src/main/agent-hooks/server/server-claude-status-rules.ts)
- [src/main/agent-hooks/server/server-cleanup.ts](src/main/agent-hooks/server/server-cleanup.ts)
- [src/main/agent-hooks/server/server-constants.ts](src/main/agent-hooks/server/server-constants.ts)
- [src/main/agent-hooks/server/server-hydration.ts](src/main/agent-hooks/server/server-hydration.ts)
- [src/main/agent-hooks/server/server-ingest-normalization.ts](src/main/agent-hooks/server/server-ingest-normalization.ts)
- [src/main/agent-hooks/server/server-ingest-remote.ts](src/main/agent-hooks/server/server-ingest-remote.ts)
- [src/main/agent-hooks/server/server-ingest-terminal.ts](src/main/agent-hooks/server/server-ingest-terminal.ts)
- [src/main/agent-hooks/server/server-lifecycle.ts](src/main/agent-hooks/server/server-lifecycle.ts)
- [src/main/agent-hooks/server/server-persistence.ts](src/main/agent-hooks/server/server-persistence.ts)
- [src/main/agent-hooks/server/server-relay-sessions.ts](src/main/agent-hooks/server/server-relay-sessions.ts)
- [src/main/agent-hooks/server/server-remote-envelope-normalization.ts](src/main/agent-hooks/server/server-remote-envelope-normalization.ts)
- [src/main/agent-hooks/server/server-row-ownership.ts](src/main/agent-hooks/server/server-row-ownership.ts)
- [src/main/agent-hooks/server/server-state.ts](src/main/agent-hooks/server/server-state.ts)
- [src/main/agent-hooks/server/server-status-inference.ts](src/main/agent-hooks/server/server-status-inference.ts)
- [src/main/agent-hooks/server/server-status-retries.ts](src/main/agent-hooks/server/server-status-retries.ts)
- [src/main/agent-hooks/server/server-status-update.ts](src/main/agent-hooks/server/server-status-update.ts)
- [src/main/agent-hooks/server/server-tab-cleanup.ts](src/main/agent-hooks/server/server-tab-cleanup.ts)
- [src/main/agent-hooks/server/server-types.ts](src/main/agent-hooks/server/server-types.ts)
- [src/main/agent-hooks/server/testing/server.test-fixtures.ts](src/main/agent-hooks/server/testing/server.test-fixtures.ts)
- [src/main/dsh/dsh-home-patch.ts](src/main/dsh/dsh-home-patch.ts)
- [src/main/dsh/dsh-hook-packages.ts](src/main/dsh/dsh-hook-packages.ts)
- [src/main/dsh/hook-service.test.ts](src/main/dsh/hook-service.test.ts)
- [src/main/dsh/hook-service.ts](src/main/dsh/hook-service.ts)
- [src/main/dsh/hook-settings.ts](src/main/dsh/hook-settings.ts)
- [src/main/ipc/pty/provider/state-cleanup.ts](src/main/ipc/pty/provider/state-cleanup.ts)
- [src/main/muse/hook-settings.ts](src/main/muse/hook-settings.ts)
- [src/main/persistence/atomic-snapshot-writer.test.ts](src/main/persistence/atomic-snapshot-writer.test.ts)
- [src/main/persistence/atomic-snapshot-writer.ts](src/main/persistence/atomic-snapshot-writer.ts)
- [src/main/runtime/construction/runtime-construction-dependencies.ts](src/main/runtime/construction/runtime-construction-dependencies.ts)
- [src/main/runtime/construction/runtime-construction.ts](src/main/runtime/construction/runtime-construction.ts)
- [src/main/runtime/terminal/adoption/adopt-terminal-orphans-from-inventory.ts](src/main/runtime/terminal/adoption/adopt-terminal-orphans-from-inventory.ts)
- [src/main/runtime/terminal/output/terminal-derived-agent-facts.ts](src/main/runtime/terminal/output/terminal-derived-agent-facts.ts)
- [src/main/sqlite/node-sqlite-reader-api.ts](src/main/sqlite/node-sqlite-reader-api.ts)
- [src/renderer/src/app-shell/appearance/document-theme.ts](src/renderer/src/app-shell/appearance/document-theme.ts)
- [src/renderer/src/app-shell/appearance/notice-surface-tokens.test.ts](src/renderer/src/app-shell/appearance/notice-surface-tokens.test.ts)
- [src/renderer/src/app-shell/appearance/notice-surface-tokens.ts](src/renderer/src/app-shell/appearance/notice-surface-tokens.ts)
- [src/renderer/src/components/CodexRestartChip.tsx](src/renderer/src/components/CodexRestartChip.tsx)
- [src/renderer/src/components/NotificationCardStack.tsx](src/renderer/src/components/NotificationCardStack.tsx)
- [src/renderer/src/components/star-nag/StarNagToastHost.tsx](src/renderer/src/components/star-nag/StarNagToastHost.tsx)
- [src/renderer/src/components/tab-bar/terminal-tab-activity-status.ts](src/renderer/src/components/tab-bar/terminal-tab-activity-status.ts)
- [src/renderer/src/components/tab-bar/use-terminal-tab-activity.ts](src/renderer/src/components/tab-bar/use-terminal-tab-activity.ts)
- [src/renderer/src/components/ui/sonner.fixture.tsx](src/renderer/src/components/ui/sonner.fixture.tsx)
- [src/renderer/src/components/ui/sonner.tsx](src/renderer/src/components/ui/sonner.tsx)
- [src/renderer/src/components/ui/toaster-modal-layer.ts](src/renderer/src/components/ui/toaster-modal-layer.ts)
- [src/renderer/src/hooks/ipc-events/agent-status-partial-updates.ts](src/renderer/src/hooks/ipc-events/agent-status-partial-updates.ts)
- [src/renderer/src/lib/pane-manager/pane-manager-pane-creation.ts](src/renderer/src/lib/pane-manager/pane-manager-pane-creation.ts)
- [src/renderer/src/lib/pane-manager/pane-manager-spawn-placement.test.ts](src/renderer/src/lib/pane-manager/pane-manager-spawn-placement.test.ts)
- [src/shared/__fixtures__/claude-permission-approve-deny-hooks.jsonl](src/shared/__fixtures__/claude-permission-approve-deny-hooks.jsonl)
- [src/shared/__fixtures__/claude-permission-approve-deny-hooks.meta.json](src/shared/__fixtures__/claude-permission-approve-deny-hooks.meta.json)
- [src/shared/agent-hook-listener/claude-settled-permission-requests.test.ts](src/shared/agent-hook-listener/claude-settled-permission-requests.test.ts)
- [src/shared/agent-hook-listener/claude-settled-permission-requests.ts](src/shared/agent-hook-listener/claude-settled-permission-requests.ts)
- [src/shared/agent-hook-listener/listener-event.ts](src/shared/agent-hook-listener/listener-event.ts)
- [src/shared/agent-hook-listener/listener-state.ts](src/shared/agent-hook-listener/listener-state.ts)
- [src/shared/agent-hook-listener/providers/dsh/dsh-events.test.ts](src/shared/agent-hook-listener/providers/dsh/dsh-events.test.ts)
- [src/shared/agent-hook-listener/providers/dsh/dsh-events.ts](src/shared/agent-hook-listener/providers/dsh/dsh-events.ts)
- [src/shared/agent-hook-listener/providers/muse/muse-events.ts](src/shared/agent-hook-listener/providers/muse/muse-events.ts)
- [src/shared/agent-hook-listener/providers/muse/muse-pane-state.ts](src/shared/agent-hook-listener/providers/muse/muse-pane-state.ts)
- [src/shared/agent-hook-listener/reverse-file-region-scan.test.ts](src/shared/agent-hook-listener/reverse-file-region-scan.test.ts)
- [src/shared/agent-hook-listener/transcript-poll-policy.ts](src/shared/agent-hook-listener/transcript-poll-policy.ts)
- [src/shared/agent-hook-listener/transcripts/agent-transcript-poll-scheduler.ts](src/shared/agent-hook-listener/transcripts/agent-transcript-poll-scheduler.ts)
- [src/shared/agent-status/identity/agent-status-identity.ts](src/shared/agent-status/identity/agent-status-identity.ts)
- [src/shared/program-status/agent-status-projector.ts](src/shared/program-status/agent-status-projector.ts)
- [src/shared/program-status/presentation.ts](src/shared/program-status/presentation.ts)
- [src/shared/workspace-cleanup/workspace-cleanup-policy.test.ts](src/shared/workspace-cleanup/workspace-cleanup-policy.test.ts)
- [tests/e2e/add-project-error-toast-stacking.spec.ts](tests/e2e/add-project-error-toast-stacking.spec.ts)
- [tests/e2e/agent-send-picker-reveal.spec.ts](tests/e2e/agent-send-picker-reveal.spec.ts)
- [tests/e2e/claude-sidebar-agent-view.spec.ts](tests/e2e/claude-sidebar-agent-view.spec.ts)
- [tests/e2e/codex-account-switch-dismiss.spec.ts](tests/e2e/codex-account-switch-dismiss.spec.ts)
- [tests/e2e/codex-ctrl-c-status.spec.ts](tests/e2e/codex-ctrl-c-status.spec.ts)
- [tests/e2e/default-branch-visibility.spec.ts](tests/e2e/default-branch-visibility.spec.ts)
- [tests/e2e/helpers/page-evaluate-polled.ts](tests/e2e/helpers/page-evaluate-polled.ts)
- [tests/e2e/helpers/repo-with-workspaces.ts](tests/e2e/helpers/repo-with-workspaces.ts)
- [tests/e2e/helpers/seeded-ssh-workspaces.ts](tests/e2e/helpers/seeded-ssh-workspaces.ts)
- [tests/e2e/terminal-ime-preedit-continuity.spec.ts](tests/e2e/terminal-ime-preedit-continuity.spec.ts)
- [tests/e2e/worktree-active-delete-scroll-position.spec.ts](tests/e2e/worktree-active-delete-scroll-position.spec.ts)
- [tests/e2e/worktree-card-downward-drag.spec.ts](tests/e2e/worktree-card-downward-drag.spec.ts)
- [tests/e2e/worktree-lineage-state.ts](tests/e2e/worktree-lineage-state.ts)
- [tests/e2e/worktree-lineage-toggle-shortcut.spec.ts](tests/e2e/worktree-lineage-toggle-shortcut.spec.ts)
- [tests/e2e/worktree-lineage.spec.ts](tests/e2e/worktree-lineage.spec.ts)
- [tests/e2e/worktree-reveal-host-sections.spec.ts](tests/e2e/worktree-reveal-host-sections.spec.ts)
- [tests/e2e/worktree-scroll-to-current.spec.ts](tests/e2e/worktree-scroll-to-current.spec.ts)

</details>



## Purpose and Scope
This page details the implementation of agent completion detection from PTY output and hooks, hook server status precedence, process inspection queues/monitors, notification dispatch, and floating terminal attention UX in Orca. It covers how the main process and renderer coordinate multi-source evidence (PTY output streams, structured HTTP hook events, OSC 7501 program status facets, and process table snapshots) to alert users when AI agent turns finish or require attention.

---

## Agent Completion Detection & Hook State Management

The core agent hook server and listener subsystems manage the lifecycle state of agents running inside terminal panes. The server maintains per-listener caches and routing structures through `HookListenerState` [src/shared/agent-hook-listener/listener-state.ts:36-102]().

### Status Updates and Normalization
- **Status Mutations:** `AgentHookServerStatusUpdate` handles incoming hook payloads, validating session boundaries, terminal ownership, and applying normalized status changes via `applyNormalizedStatus()` [src/main/agent-hooks/server/server-status-update.ts:31-40]().
- **Terminal Ingestion:** `AgentHookServerIngestTerminal` processes launch resume identities (`recordLaunchResumeIdentity`) and program status facets (`ingestProgramStatusFacet`), bridging terminal-level status signals with hook telemetry [src/main/agent-hooks/server/server-ingest-terminal.ts:23-101]().
- **State Caching:** `HookListenerState` tracks maps such as `lastPromptByPaneKey`, `lastToolByPaneKey`, `claudeSubagentRosterByPaneKey`, and `codexLeadStateByPaneKey` to maintain continuity across turn boundaries [src/shared/agent-hook-listener/listener-state.ts:36-102]().

Sources: [src/shared/agent-hook-listener/listener-state.ts:36-102](), [src/main/agent-hooks/server/server-status-update.ts:31-40](), [src/main/agent-hooks/server/server-ingest-terminal.ts:23-101]()

---

## Hook Server Status Precedence & Ingestion

Orca operates an HTTP server inside the main process to accept agent hooks and status lines securely using token-based headers (`x-orca-agent-hook-token`) [src/main/agent-hooks/server/server-lifecycle.ts:61-80]().

### Precedence and OSC 7501 Projection
- **Server Lifecycle:** `AgentHookServerLifecycle` handles connection establishment, slowloris request protection (`HOOK_REQUEST_SLOWLORIS_MS`), and routing hook payloads to appropriate provider handlers [src/main/agent-hooks/server/server-lifecycle.ts:26-80]().
- **Hook vs. Program Status Precedence:** `programStatusHookYieldEndsAt()` determines when a silent agent hook yields control back to terminal program status (OSC 7501) or vice versa, enforcing silent window thresholds like `HOOK_SILENCE_BEFORE_PROGRAM_STATUS_FALLBACK_MS` [src/main/agent-hooks/server/program-status/hook-precedence.ts:7-88]().
- **Program Status Projector:** `createProgramStatusProjector()` scans incoming PTY byte streams for OSC 7501 control sequences, projecting raw status records onto standard agent status payloads [src/shared/program-status/agent-status-projector.ts:114-122]().

Sources: [src/main/agent-hooks/server/server-lifecycle.ts:26-80](), [src/main/agent-hooks/server/program-status/hook-precedence.ts:7-88](), [src/shared/program-status/agent-status-projector.ts:114-122]()

---

## Process Inspection Queue & Monitor

The renderer-side completion coordinator collaborates with main process utilities to verify whether an expected agent process remains active in the PTY foreground.

- **Adaptive Polling:** The completion coordinator manages visibility-based polling tiers (active, idle, hidden) to check process liveness without excessive CPU overhead [src/renderer/src/components/terminal-pane/agent-completion-coordinator.ts:49-62]().
- **Foreground Resolution:** Helpers such as `resolveAgentForegroundProcessWithAvailability()` and `confirmShellForegroundProcess()` inspect process table snapshots to confirm whether an agent binary is actively running or has exited [src/main/providers/agent-foreground-process.ts:71-76](), [src/main/providers/agent-foreground-process.ts:127-131]().

Sources: [src/renderer/src/components/terminal-pane/agent-completion-coordinator.ts:49-62](), [src/main/providers/agent-foreground-process.ts:71-76](), [src/main/providers/agent-foreground-process.ts:127-131]()

---

## Notification Dispatch & Floating Terminal Attention UX

When an agent completes a task or enters a `waiting` or `blocked` state, Orca dispatches toast notifications and handles window focus attention.

### Sonner Toaster & Modal Interaction Guards
- **Toaster Integration:** The UI utilizes `Sonner` via the `Toaster` component (`[src/renderer/src/components/ui/sonner.tsx:63-117]()`) configured with customized offsets (`TOASTER_OFFSET`) and notice surface tokens (`--notice-surface`, `--notice-border`) ensuring legibility over chat, editor, and terminal surfaces.
- **Modal Layering & Interaction Blocking:** `useToasterModalLayer()` and helper functions like `isModalOverlayOpen()` and `blockModalToastInteraction()` control whether pointer events on notifications are intercepted or permitted when blocking modals are open [src/renderer/src/components/ui/sonner.tsx:31-75]().

Sources: [src/renderer/src/components/ui/sonner.tsx:31-117]()

---

Data Flow & Entity Space

### Diagram: Natural Language to Code Entity Space (Hook Ingestion & Precedence)
This diagram maps high-level hook events and OSC sequences to the main process hook server and precedence resolution logic.

```mermaid
graph TD
    NL1["Agent Hook POST / OSC 7501 Stream"] --> HS["AgentHookServerLifecycle"]
    HS --> INGEST["AgentHookServerIngestTerminal"]
    INGEST --> STAT["AgentHookServerStatusUpdate"]
    STAT --> PREC["programStatusHookYieldEndsAt"]
    PREC --> PROJ["createProgramStatusProjector"]
    
    subgraph "Hook Server Code Space"
        HS
        INGEST
        STAT
        PREC
        PROJ
    end
```
Sources: [src/main/agent-hooks/server/server-lifecycle.ts:26-80](), [src/main/agent-hooks/server/server-status-update.ts:31-40](), [src/main/agent-hooks/server/server-ingest-terminal.ts:23-101](), [src/main/agent-hooks/server/program-status/hook-precedence.ts:7-88](), [src/shared/program-status/agent-status-projector.ts:114-122]()

### Diagram: Natural Language to Code Entity Space (Notification Delivery & UX)
This diagram bridges task completion / attention needs to the Sonner toaster and modal layer interaction controller.

```mermaid
graph TD
    NL2["Task Complete / Attention Needed"] --> DTD["dispatchTerminalNotification"]
    DTD --> TOAST["Toaster"]
    TOAST --> SONNER["Sonner"]
    SONNER --> LAYER["useToasterModalLayer"]
    
    subgraph "Notification Code Space"
        DTD
        TOAST
        SONNER
        LAYER
    end
```
Sources: [src/renderer/src/components/ui/sonner.tsx:31-117](), [src/renderer/src/components/terminal-pane/pty-connection-types.ts:117-124]()

---

## Summary
- **AgentHookServerLifecycle** and **AgentHookServerStatusUpdate** ingest secure HTTP webhook events and manage state transitions across pane keys [src/main/agent-hooks/server/server-lifecycle.ts:26-80](), [src/main/agent-hooks/server/server-status-update.ts:31-40]().
- **programStatusHookYieldEndsAt** governs precedence between structured agent hooks and OSC 7501 program status facets [src/main/agent-hooks/server/program-status/hook-precedence.ts:7-88]().
- **Toaster** (powered by Sonner) handles transient alerts with modal-aware interaction gating and notice-surface styling [src/renderer/src/components/ui/sonner.tsx:31-117]().

Sources: [src/main/agent-hooks/server/server-lifecycle.ts:26-80](), [src/main/agent-hooks/server/server-status-update.ts:31-40](), [src/main/agent-hooks/server/program-status/hook-precedence.ts:7-88](), [src/renderer/src/components/ui/sonner.tsx:31-117]()

---

# Page: Native Chat Interface

# Native Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/main-blocking-sqlite-baseline.txt](config/main-blocking-sqlite-baseline.txt)
- [mobile/src/session/native-chat/transcript/turn-state/use-mobile-native-chat-turn-disclosure.ts](mobile/src/session/native-chat/transcript/turn-state/use-mobile-native-chat-turn-disclosure.ts)
- [src/main/codex/structured/items/codex-image-item-translation.ts](src/main/codex/structured/items/codex-image-item-translation.ts)
- [src/main/codex/structured/items/codex-unfinished-item-body.ts](src/main/codex/structured/items/codex-unfinished-item-body.ts)
- [src/main/codex/structured/journal/codex-structured-journal-items.ts](src/main/codex/structured/journal/codex-structured-journal-items.ts)
- [src/main/codex/structured/journal/codex-structured-journal-settlement.ts](src/main/codex/structured/journal/codex-structured-journal-settlement.ts)
- [src/main/codex/structured/journal/codex-structured-journal-translation.test.ts](src/main/codex/structured/journal/codex-structured-journal-translation.test.ts)
- [src/main/native-chat/agent-session-journal/database/journal-domain-database.test.ts](src/main/native-chat/agent-session-journal/database/journal-domain-database.test.ts)
- [src/main/native-chat/agent-session-journal/database/journal-domain-database.ts](src/main/native-chat/agent-session-journal/database/journal-domain-database.ts)
- [src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts](src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.test.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.test.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-source-receipt.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-source-receipt.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-import-rows.ts](src/main/native-chat/agent-session-journal/journal-domain-import-rows.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-import.ts](src/main/native-chat/agent-session-journal/journal-domain-import.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts](src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts)
- [src/renderer/src/components/native-chat/NativeChatMessageList.tsx](src/renderer/src/components/native-chat/NativeChatMessageList.tsx)
- [src/renderer/src/components/native-chat/NativeChatResolvedView.tsx](src/renderer/src/components/native-chat/NativeChatResolvedView.tsx)
- [src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx](src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx)
- [src/renderer/src/components/native-chat/conversation/slots/native-chat-response-actions-hang.ts](src/renderer/src/components/native-chat/conversation/slots/native-chat-response-actions-hang.ts)
- [src/renderer/src/components/native-chat/conversation/slots/native-chat-transcript-input.ts](src/renderer/src/components/native-chat/conversation/slots/native-chat-transcript-input.ts)
- [src/renderer/src/components/native-chat/conversation/slots/native-chat-transcript-slots.ts](src/renderer/src/components/native-chat/conversation/slots/native-chat-transcript-slots.ts)
- [src/renderer/src/components/native-chat/conversation/slots/use-native-chat-transcript-slots.ts](src/renderer/src/components/native-chat/conversation/slots/use-native-chat-transcript-slots.ts)
- [src/renderer/src/components/native-chat/messages/actions/NativeChatAgentControls.tsx](src/renderer/src/components/native-chat/messages/actions/NativeChatAgentControls.tsx)
- [src/renderer/src/components/native-chat/messages/actions/use-native-chat-reveal-latest.ts](src/renderer/src/components/native-chat/messages/actions/use-native-chat-reveal-latest.ts)
- [src/renderer/src/components/native-chat/messages/rows/NativeChatAssistantMessageRow.tsx](src/renderer/src/components/native-chat/messages/rows/NativeChatAssistantMessageRow.tsx)
- [src/renderer/src/components/native-chat/messages/rows/NativeChatMessageRow.tsx](src/renderer/src/components/native-chat/messages/rows/NativeChatMessageRow.tsx)
- [src/renderer/src/components/native-chat/messages/rows/NativeChatTranscriptRow.tsx](src/renderer/src/components/native-chat/messages/rows/NativeChatTranscriptRow.tsx)
- [src/renderer/src/components/native-chat/messages/rows/native-chat-message-row-words.ts](src/renderer/src/components/native-chat/messages/rows/native-chat-message-row-words.ts)
- [src/renderer/src/components/native-chat/pane/actions/NativeChatContextMenuItems.tsx](src/renderer/src/components/native-chat/pane/actions/NativeChatContextMenuItems.tsx)
- [src/renderer/src/components/native-chat/viewport/find/use-native-chat-find-matches.ts](src/renderer/src/components/native-chat/viewport/find/use-native-chat-find-matches.ts)
- [src/renderer/src/components/native-chat/viewport/rail/native-chat-message-rail-items.ts](src/renderer/src/components/native-chat/viewport/rail/native-chat-message-rail-items.ts)
- [src/renderer/src/components/native-chat/viewport/virtualization/NativeChatTranscriptItems.tsx](src/renderer/src/components/native-chat/viewport/virtualization/NativeChatTranscriptItems.tsx)
- [src/renderer/src/components/native-chat/viewport/virtualization/native-chat-row-height-estimate.ts](src/renderer/src/components/native-chat/viewport/virtualization/native-chat-row-height-estimate.ts)
- [src/shared/agent-session/agent-session-conversation-outline.ts](src/shared/agent-session/agent-session-conversation-outline.ts)
- [src/shared/agent-session/view/structured-agent-session-turn-timing.ts](src/shared/agent-session/view/structured-agent-session-turn-timing.ts)
- [src/shared/native-chat/native-chat-generated-image.ts](src/shared/native-chat/native-chat-generated-image.ts)
- [src/shared/native-chat/transcript/folding/native-chat-turn-fold.test.ts](src/shared/native-chat/transcript/folding/native-chat-turn-fold.test.ts)
- [src/shared/native-chat/transcript/folding/native-chat-turn-fold.ts](src/shared/native-chat/transcript/folding/native-chat-turn-fold.ts)
- [src/shared/native-chat/transcript/images/native-chat-generated-image-answers.ts](src/shared/native-chat/transcript/images/native-chat-generated-image-answers.ts)

</details>



The **Native Chat Interface** is a structured UI overlay that renders AI agent conversations as high-fidelity chat messages within terminal tabs. It transforms raw ANSI terminal output or journaled SQLite sessions into a conversation view featuring message bubbles, interactive question cards, tool-run summaries, background tasks, and subagent rosters. 

For deep technical detail on session protocols, see [Agent Session Protocols & Adapters](#5.5.1).

---

## Architecture and Data Flow

The interface is routed through `NativeChatView`, which switches between structured session rendering (`NativeChatStructuredSession`) and legacy bridge views (`NativeChatResolvedView`) [src/renderer/src/components/native-chat/NativeChatView.tsx:13-32](). On the backend, `StructuredAgentSessionHost` handles durable journal mutations, subscriber delivery, and task queue processing [src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-92]().

```mermaid
graph TD
  "ChatViewRouter"["NativeChatView (src/renderer/src/components/native-chat/NativeChatView.tsx)"] --> "StructuredSession"["NativeChatStructuredSession (src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx)"]
  "StructuredSession" --> "MessageList"["NativeChatMessageList (src/renderer/src/components/native-chat/NativeChatMessageList.tsx)"]
  "StructuredSession" --> "Composer"["NativeChatComposer (src/renderer/src/components/native-chat/NativeChatComposer.tsx)"]
  "StructuredSession" --> "HostBridge"["StructuredAgentSessionHost (src/main/native-chat/agent-session-wire/structured-agent-session-host.ts)"]
  "MessageList" --> "MessageRow"["MessageRow (src/renderer/src/components/native-chat/NativeChatMessageRow.tsx)"]
  "MessageRow" --> "ToolRun"["NativeChatToolRun (src/renderer/src/components/native-chat/NativeChatToolRun.tsx)"]
```
Sources:
[src/renderer/src/components/native-chat/NativeChatView.tsx:13-32](),
[src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-92](),
[src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx:64-95](),
[src/renderer/src/components/native-chat/NativeChatMessageList.tsx:76-128](),
[src/renderer/src/components/native-chat/NativeChatMessageRow.tsx:77-116](),
[src/renderer/src/components/native-chat/NativeChatToolRun.tsx:55-100]()

---

## Main Process Host & Wire Layer

The main process manages structured agent interactions using `StructuredAgentSessionHost`, which coordinates command controllers, journal storage, and provider adapters [src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-89](). Runtime persistence checks are verified via `hasPersistedStructuredAgentSessionStore` [src/main/runtime/structured-agent-session-runtime.ts:70-85]().

```mermaid
graph TD
  "RuntimeStore"["hasPersistedStructuredAgentSessionStore (src/main/runtime/structured-agent-session-runtime.ts)"] --> "SessionHost"["StructuredAgentSessionHost (src/main/native-chat/agent-session-wire/structured-agent-session-host.ts)"]
  "SessionHost" --> "Conversations"["StructuredAgentSessionConversations"]
  "SessionHost" --> "ClientDelivery"["StructuredAgentSessionClientDelivery"]
  "SessionHost" --> "AdapterRouter"["StructuredAgentSessionAdapterRouter"]
  "AdapterRouter" --> "Adapter"["AgentSessionAcquisition (src/main/native-chat/agent-session-wire/structured-agent-session-adapter.ts)"]
```
Sources:
[src/main/runtime/structured-agent-session-runtime.ts:70-85](),
[src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-89](),
[src/main/native-chat/agent-session-wire/structured-agent-session-adapter.ts:111-125]()

---

## Native Chat Composer

The `NativeChatComposer` component manages text input, draft persistence, slash commands, file mentions, and image attachments [src/renderer/src/components/native-chat/NativeChatComposer.tsx:47-76]().

- **Draft Scoping**: Drafts are maintained via `useNativeChatDraft` keyed against `draftScopeKey` to survive tab switches and PTY reconnections [src/renderer/src/components/native-chat/NativeChatComposer.tsx:82-85]().
- **Attachment Handling**: `useNativeChatComposerAttachments` processes dropped or pasted files and images [src/renderer/src/components/native-chat/NativeChatComposer.tsx:158-165]().
- **Autocomplete**: `useNativeChatPickerState` coordinates slash command listings and `@file` completions [src/renderer/src/components/native-chat/NativeChatComposer.tsx:116-129]().

Sources:
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:47-76](),
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:82-85](),
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:116-129](),
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:158-165]()

---

## Message List, Windowing & Rows

`NativeChatMessageList` and its underlying row structures handle rendering and windowing of conversation turns [src/renderer/src/components/native-chat/NativeChatMessageList.tsx:76-128]().

- **Virtualization**: Uses `useNativeChatTranscriptWindow` to manage viewport item visibility and performance [src/renderer/src/components/native-chat/NativeChatMessageList.tsx:37-37]().
- **Row Memoization**: `MessageRow` uses `memo` with `sameMessageRowProps` to prevent unnecessary re-renders when stream chunks update transcript items [src/renderer/src/components/native-chat/NativeChatMessageRow.tsx:77-184]().

Sources:
[src/renderer/src/components/native-chat/NativeChatMessageList.tsx:37-37](),
[src/renderer/src/components/native-chat/NativeChatMessageList.tsx:76-128](),
[src/renderer/src/components/native-chat/NativeChatMessageRow.tsx:77-184]()

---

## Tool Runs, Asides & Question Cards

The `NativeChatToolRun` component aggregates tool execution sequences, presenting them in a collapsible format [src/renderer/src/components/native-chat/NativeChatToolRun.tsx:55-100]().

- **Subagent & Background Tasks**: Renders subagent group rosters via `NativeChatSubagentRun` and background tasks via `NativeChatBackgroundTaskRun` [src/renderer/src/components/native-chat/NativeChatToolRun.tsx:128-148]().
- **Asks and Prompts**: Parses ask blocks via `nativeChatAskRunBlocks` to handle interactive question cards and pending user inputs [src/renderer/src/components/native-chat/NativeChatToolRun.tsx:149-153]().

Sources:
[src/renderer/src/components/native-chat/NativeChatToolRun.tsx:55-100](),
[src/renderer/src/components/native-chat/NativeChatToolRun.tsx:128-148](),
[src/renderer/src/components/native-chat/NativeChatToolRun.tsx:149-153]()

---

## Component Reference

| Component | Responsibility | File |
| :--- | :--- | :--- |
| `NativeChatView` | Routes between structured sessions and terminal bridge views. | [src/renderer/src/components/native-chat/NativeChatView.tsx:13-32]() |
| `StructuredAgentSessionHost` | Manages backend session leases, journal queues, and dispatches. | [src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-92]() |
| `NativeChatStructuredSession` | Orchestrates structured chat UI state, controllers, and error notices. | [src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx:64-95]() |
| `NativeChatMessageList` | Renders virtualized chat transcripts, rail items, and jump controls. | [src/renderer/src/components/native-chat/NativeChatMessageList.tsx:76-128]() |
| `MessageRow` | Renders and memoizes individual message items, user prompts, and reasoning rows. | [src/renderer/src/components/native-chat/NativeChatMessageRow.tsx:77-181]() |
| `NativeChatToolRun` | Displays collapsible tool call executions, subagent groups, and ask prompts. | [src/renderer/src/components/native-chat/NativeChatToolRun.tsx:55-100]() |
| `NativeChatComposer` | Provides prompt entry, autocomplete, attachment ingestion, and draft management. | [src/renderer/src/components/native-chat/NativeChatComposer.tsx:47-76]() |

Sources:
[src/renderer/src/components/native-chat/NativeChatView.tsx:13-32](),
[src/main/native-chat/agent-session-wire/structured-agent-session-host.ts:54-92](),
[src/renderer/src/components/native-chat/NativeChatStructuredSession.tsx:64-95](),
[src/renderer/src/components/native-chat/NativeChatMessageList.tsx:76-128](),
[src/renderer/src/components/native-chat/NativeChatMessageRow.tsx:77-181](),
[src/renderer/src/components/native-chat/NativeChatToolRun.tsx:55-100](),
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:47-76]()

---

## Technical Constraints and Safety

- **Journal Persistence Verification**: Sessions must verify backing store validity via `hasPersistedStructuredAgentSessionStore` before launching structured service hosts [src/main/runtime/structured-agent-session-runtime.ts:70-85]().
- **Draft Preservation**: Draft scope keys prevent text loss during workspace reconnections and PTY lifecycle swaps [src/renderer/src/components/native-chat/NativeChatComposer.tsx:78-85]().
- **Adapter Safety**: Provider acquisition failures throw controlled acquisition refusals (`AgentSessionAcquisitionRefusal`) rather than degrading unhandled promise rejections [src/main/native-chat/agent-session-wire/structured-agent-session-adapter.ts:68-86]().

Sources:
[src/main/runtime/structured-agent-session-runtime.ts:70-85](),
[src/renderer/src/components/native-chat/NativeChatComposer.tsx:78-85](),
[src/main/native-chat/agent-session-wire/structured-agent-session-adapter.ts:68-86]()

---

# Page: Agent Session Protocols & Adapters

# Agent Session Protocols & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.test.ts](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.test.ts)
- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.tsx](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.tsx)
- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionRows.tsx](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionRows.tsx)
- [mobile/src/session/native-chat/input/session-options/mobile-native-chat-permission-mode-icons.tsx](mobile/src/session/native-chat/input/session-options/mobile-native-chat-permission-mode-icons.tsx)
- [mobile/src/session/native-chat/input/session-options/mobile-native-chat-session-option-labels.ts](mobile/src/session/native-chat/input/session-options/mobile-native-chat-session-option-labels.ts)
- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-option-state.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-option-state.ts)
- [src/main/acp/acp-dialects/acp-dialect.ts](src/main/acp/acp-dialects/acp-dialect.ts)
- [src/main/acp/acp-dialects/grok-dialect.ts](src/main/acp/acp-dialects/grok-dialect.ts)
- [src/main/acp/acp-dialects/omp-dialect.ts](src/main/acp/acp-dialects/omp-dialect.ts)
- [src/main/acp/acp-dialects/opencode-child-sessions.ts](src/main/acp/acp-dialects/opencode-child-sessions.ts)
- [src/main/acp/acp-dialects/opencode-dialect.ts](src/main/acp/acp-dialects/opencode-dialect.ts)
- [src/main/acp/conversation-copy/acp-conversation-copy.ts](src/main/acp/conversation-copy/acp-conversation-copy.ts)
- [src/main/acp/discovery/acp-listing-session-models.ts](src/main/acp/discovery/acp-listing-session-models.ts)
- [src/main/acp/fixtures/antigravity-v1.4.1-options.json](src/main/acp/fixtures/antigravity-v1.4.1-options.json)
- [src/main/acp/fixtures/opencode-v2-subagent-background.jsonl](src/main/acp/fixtures/opencode-v2-subagent-background.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-close.jsonl](src/main/acp/fixtures/opencode-v2-subagent-close.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-foreground.jsonl](src/main/acp/fixtures/opencode-v2-subagent-foreground.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-rerun.jsonl](src/main/acp/fixtures/opencode-v2-subagent-rerun.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-stop.jsonl](src/main/acp/fixtures/opencode-v2-subagent-stop.jsonl)
- [src/main/acp/launch/acp-client-info.ts](src/main/acp/launch/acp-client-info.ts)
- [src/main/acp/launch/acp-launch-command.ts](src/main/acp/launch/acp-launch-command.ts)
- [src/main/acp/launch/acp-launch-contract.ts](src/main/acp/launch/acp-launch-contract.ts)
- [src/main/acp/launch/acp-structured-launch-resolution.ts](src/main/acp/launch/acp-structured-launch-resolution.ts)
- [src/main/acp/process/acp-agent-connection.ts](src/main/acp/process/acp-agent-connection.ts)
- [src/main/acp/process/acp-structured-connection.ts](src/main/acp/process/acp-structured-connection.ts)
- [src/main/acp/process/testing/acp-scripted-connection.test-fixture.ts](src/main/acp/process/testing/acp-scripted-connection.test-fixture.ts)
- [src/main/acp/protocol/acp-request-retry.ts](src/main/acp/protocol/acp-request-retry.ts)
- [src/main/acp/session/acp-structured-acquire.ts](src/main/acp/session/acp-structured-acquire.ts)
- [src/main/acp/session/acp-structured-location-support.ts](src/main/acp/session/acp-structured-location-support.ts)
- [src/main/acp/session/acp-structured-restore-retry.test.ts](src/main/acp/session/acp-structured-restore-retry.test.ts)
- [src/main/acp/session/acp-structured-session-adapter-resume.test.ts](src/main/acp/session/acp-structured-session-adapter-resume.test.ts)
- [src/main/acp/session/start/acp-session-reopen-failure.ts](src/main/acp/session/start/acp-session-reopen-failure.ts)
- [src/main/acp/session/start/acp-startup-outcome.ts](src/main/acp/session/start/acp-startup-outcome.ts)
- [src/main/acp/session/start/acp-structured-handshake.ts](src/main/acp/session/start/acp-structured-handshake.ts)
- [src/main/acp/text-task/acp-text-task.ts](src/main/acp/text-task/acp-text-task.ts)
- [src/main/acp/transport/acp-errors.ts](src/main/acp/transport/acp-errors.ts)
- [src/main/agent-hooks/server/server-ingest-structured.ts](src/main/agent-hooks/server/server-ingest-structured.ts)
- [src/main/antigravity/antigravity-acp-client-info.test.ts](src/main/antigravity/antigravity-acp-client-info.test.ts)
- [src/main/antigravity/antigravity-acp-environment-sanitizer.ts](src/main/antigravity/antigravity-acp-environment-sanitizer.ts)
- [src/main/antigravity/antigravity-acp-environment.ts](src/main/antigravity/antigravity-acp-environment.ts)
- [src/main/antigravity/antigravity-acp-launch-spec.ts](src/main/antigravity/antigravity-acp-launch-spec.ts)
- [src/main/antigravity/antigravity-acp-runtime.ts](src/main/antigravity/antigravity-acp-runtime.ts)
- [src/main/antigravity/antigravity-browser-helper.test.ts](src/main/antigravity/antigravity-browser-helper.test.ts)
- [src/main/antigravity/antigravity-browser-helper.ts](src/main/antigravity/antigravity-browser-helper.ts)
- [src/main/antigravity/antigravity-chat-sign-in.test.ts](src/main/antigravity/antigravity-chat-sign-in.test.ts)
- [src/main/antigravity/antigravity-chat-sign-in.ts](src/main/antigravity/antigravity-chat-sign-in.ts)
- [src/main/antigravity/antigravity-host-acp.ts](src/main/antigravity/antigravity-host-acp.ts)
- [src/main/antigravity/antigravity-sign-in-models.ts](src/main/antigravity/antigravity-sign-in-models.ts)
- [src/main/antigravity/antigravity-sign-in-server.ts](src/main/antigravity/antigravity-sign-in-server.ts)
- [src/main/claude/claude-stream-json-connection.ts](src/main/claude/claude-stream-json-connection.ts)
- [src/main/claude/structured/claude-kill-delivered-exit-receipt.ts](src/main/claude/structured/claude-kill-delivered-exit-receipt.ts)
- [src/main/claude/structured/claude-structured-acquisition-release.ts](src/main/claude/structured/claude-structured-acquisition-release.ts)
- [src/main/claude/structured/claude-structured-execution-observations.ts](src/main/claude/structured/claude-structured-execution-observations.ts)
- [src/main/claude/structured/claude-structured-option-confirmation.test.ts](src/main/claude/structured/claude-structured-option-confirmation.test.ts)
- [src/main/claude/structured/claude-structured-session-acquisition.ts](src/main/claude/structured/claude-structured-session-acquisition.ts)
- [src/main/claude/structured/claude-structured-session-adapter.ts](src/main/claude/structured/claude-structured-session-adapter.ts)
- [src/main/claude/structured/claude-structured-session-close.ts](src/main/claude/structured/claude-structured-session-close.ts)
- [src/main/claude/structured/claude-structured-session-publication.ts](src/main/claude/structured/claude-structured-session-publication.ts)
- [src/main/claude/structured/claude-structured-session-startup.ts](src/main/claude/structured/claude-structured-session-startup.ts)
- [src/main/claude/structured/claude-structured-session-state.ts](src/main/claude/structured/claude-structured-session-state.ts)
- [src/main/claude/structured/launch/claude-structured-catalog-listing.ts](src/main/claude/structured/launch/claude-structured-catalog-listing.ts)
- [src/main/claude/structured/launch/claude-structured-message-options.ts](src/main/claude/structured/launch/claude-structured-message-options.ts)
- [src/main/claude/structured/launch/claude-structured-options.ts](src/main/claude/structured/launch/claude-structured-options.ts)
- [src/main/claude/structured/launch/claude-structured-session-acquisition-options.ts](src/main/claude/structured/launch/claude-structured-session-acquisition-options.ts)
- [src/main/claude/structured/launch/claude-structured-session-options.ts](src/main/claude/structured/launch/claude-structured-session-options.ts)
- [src/main/codex/structured/session-lifecycle/codex-structured-session-adapter.ts](src/main/codex/structured/session-lifecycle/codex-structured-session-adapter.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-entry.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-entry.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-live-listings.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-live-listings.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-status-reads.test.ts](src/main/native-chat/agent-session-journal/journal-domain-status-reads.test.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-async-questions.ts](src/main/native-chat/agent-session-journal/journal-sql-status-async-questions.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-items.ts](src/main/native-chat/agent-session-journal/journal-sql-status-items.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-state.ts](src/main/native-chat/agent-session-journal/journal-sql-status-state.ts)
- [src/main/native-chat/agent-session-journal/journal-status-items.ts](src/main/native-chat/agent-session-journal/journal-status-items.ts)
- [src/main/native-chat/agent-session-journal/journal-status-state.ts](src/main/native-chat/agent-session-journal/journal-status-state.ts)
- [src/main/native-chat/agent-session-wire/host/testing/structured-conversation-command.test.ts](src/main/native-chat/agent-session-wire/host/testing/structured-conversation-command.test.ts)
- [src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary-equality.ts](src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary-equality.ts)
- [src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary.ts](src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary.ts)
- [src/main/native-chat/agent-session-wire/operations/structured-agent-session-host-mutations.ts](src/main/native-chat/agent-session-wire/operations/structured-agent-session-host-mutations.ts)
- [src/main/native-chat/agent-session-wire/options/structured-agent-session-option-intent.ts](src/main/native-chat/agent-session-wire/options/structured-agent-session-option-intent.ts)
- [src/main/native-chat/agent-session-wire/options/structured-agent-session-options-read.ts](src/main/native-chat/agent-session-wire/options/structured-agent-session-options-read.ts)
- [src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter-router.ts](src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter-router.ts)
- [src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter.ts](src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter.ts)
- [src/main/provider-process/managed-provider-process.ts](src/main/provider-process/managed-provider-process.ts)
- [src/main/provider-process/provider-process-close.ts](src/main/provider-process/provider-process-close.ts)
- [src/main/provider-process/provider-process-supervisor.integration.test.ts](src/main/provider-process/provider-process-supervisor.integration.test.ts)
- [src/main/provider-process/provider-process-supervisor.ts](src/main/provider-process/provider-process-supervisor.ts)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatPermissionModePicker.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatPermissionModePicker.tsx)
- [src/renderer/src/components/native-chat/session/options/structured/use-structured-agent-session-option-state.ts](src/renderer/src/components/native-chat/session/options/structured/use-structured-agent-session-option-state.ts)
- [src/renderer/src/components/native-chat/session/status/structured-agent-session-status-projection.ts](src/renderer/src/components/native-chat/session/status/structured-agent-session-status-projection.ts)
- [src/shared/agent-session/agent-session-wire.ts](src/shared/agent-session/agent-session-wire.ts)
- [src/shared/agent-session/options/structured-agent-session-options.ts](src/shared/agent-session/options/structured-agent-session-options.ts)
- [src/shared/agent-session/view/structured-agent-session-agent-status.ts](src/shared/agent-session/view/structured-agent-session-agent-status.ts)
- [src/shared/agent-session/view/structured-agent-session-async-questions.ts](src/shared/agent-session/view/structured-agent-session-async-questions.ts)
- [src/shared/agent-session/view/structured-agent-session-projection.ts](src/shared/agent-session/view/structured-agent-session-projection.ts)
- [src/shared/native-chat/input/native-chat-session-options.ts](src/shared/native-chat/input/native-chat-session-options.ts)

</details>



## Purpose and Scope
This page details the architecture and implementation of Orca's multi-agent session protocols, ACP (Agent Control Protocol) dialects, Claude stream-json connection adapters, Codex/structured session runners, wire contracts, and model catalog resolution mechanisms. Orca abstracts diverse AI coding engines (`opencode`, `omp`, `grok`, `antigravity`, Claude Code, and Codex) into a unified structured session and journal projection layer (`src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:1-342]()).

---

## 1. Agent Control Protocol (ACP) & Dialects

Orca interacts with external AI providers using ACP over structured JSON-RPC or piped streams. Because different backends (`opencode`, `omp`, `grok`, `antigravity`) vary in their notification formats, tool result telemetry, compaction errors, and command semantics, Orca defines a extensible `AcpDialect` interface (`src/main/acp/acp-dialects/acp-dialect.ts` [src/main/acp/acp-dialects/acp-dialect.ts:137-172]()).

```mermaid
graph TD
  A["AcpDialectRegistry"] --> B["OMPACPDIALECT"]
  A --> C["OPENCODEACPDIALECT"]
  A --> D["ANTIGRAVITYACPDIALECT"]
  B --> E["OMPDialectNormalization"]
  C --> F["OpenCodeChildSessionMapping"]
  D --> G["AntigravityAuthAndRules"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: ACP Dialect dispatch architecture linking agent backend requirements to dialect definitions.*

### Dialect Specifications
- **OMP Dialect (`OMP_ACP_DIALECT`)**: Implements strict tool output command normalization, parsing exit codes and wall times from raw output payloads, and handling `/model` command replacements (`src/main/acp/acp-dialects/omp-dialect.ts` [src/main/acp/acp-dialects/omp-dialect.ts:42-124]()).
- **OpenCode Dialect (`OPENCODE_ACP_DIALECT`)**: Manages OpenCode 2.x session folders, child session caps (`OPENCODE_CHILD_SESSION_CAPABILITY`), and custom provider quota/rate-limit extraction (`src/main/acp/acp-dialects/opencode-dialect.ts` [src/main/acp/acp-dialects/opencode-dialect.ts:19-132]()).
- **Antigravity Dialect (`ANTIGRAVITY_ACP_DIALECT`)**: Manages proxy environments, OAuth token selection, session rules meta, and specialized launch gates (`src/main/antigravity/antigravity-acp-launch-spec.ts` [src/main/antigravity/antigravity-acp-launch-spec.ts:57-98]()).

Sources:
- `src/main/acp/acp-dialects/acp-dialect.ts` [src/main/acp/acp-dialects/acp-dialect.ts:1-172]()
- `src/main/acp/acp-dialects/omp-dialect.ts` [src/main/acp/acp-dialects/omp-dialect.ts:1-163]()
- `src/main/acp/acp-dialects/opencode-dialect.ts` [src/main/acp/acp-dialects/opencode-dialect.ts:1-132]()
- `src/main/antigravity/antigravity-acp-launch-spec.ts` [src/main/antigravity/antigravity-acp-launch-spec.ts:1-98]()

---

## 2. Claude Stream-JSON Connection & SDK Transport

Claude Code runs through an asynchronous stream-json connection managed by `openClaudeStreamJsonConnection` (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:96-142]()). It wraps Anthropic's Claude Agent SDK `query` function, mediating user message queues, tool-use approvals (`CanUseTool`), dialog callbacks (`OnUserDialog`), and process life-cycle proofs.

```mermaid
graph TD
  A["openClaudeStreamJsonConnection"] --> B["loadClaudeAgentSdk"]
  A --> C["createClaudeCodeProcessSpawn"]
  A --> D["withoutRejectedClaudeApiKey"]
  A --> E["createClaudeUserMessageQueue"]
  
  C --> F["spawnProcess"]
  E --> G["ClaudeSDKQuery"]
  G --> H["ClaudeStreamJsonHandlers"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow and initialization pipeline for Claude stream-json connection handles.*

### Key Functions and Lifecycle
- **`loadClaudeAgentSdk()`**: Lazy-imports `@anthropic-ai/claude-agent-sdk` to isolate environment checks and SDK-specific error failures (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:33-40]()).
- **`createClaudeUserMessageQueue()`**: Buffers asynchronous prompts sent to the SDK query stream (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:112-114]()).
- **`ClaudeStreamJsonConnection`**: Exposes `send`, `close`, `pauseReading`, `resumeReading`, and error reporting handlers (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:79-94]()).

Sources:
- `src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:1-142]()

---

## 3. Structured Sessions & Handshake Protocol

When launching an ACP agent or structured Codex/Antigravity session, Orca executes an asynchronous handshake via `initializeAcpStructuredSession` (`src/main/acp/session/start/acp-structured-handshake.ts` [src/main/acp/session/start/acp-structured-handshake.ts:62-108]()). This protocol verifies protocol versions, establishes session roots, handles workspace relocations (when a session moves folders), and manages lane replication.

```mermaid
graph TD
  A["initializeAcpStructuredSession"] --> B["connection.initialize"]
  B --> C["observeAcpForkSupport"]
  C --> D["options.adoptInitialize"]
  D --> E["connection.start"]
  E --> F["acpSessionOtherFolder"]
  F --> G["acpReopenTakeover"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 3: Structured session handshake and folder takeover control flow.*

### Launch Resolution
The underlying parameters and environment variables are compiled via `resolveAcpLaunchInvocation` (`src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:102-113]()). This function overlays shell environment variables, scrubs restricted secrets (like leaked API keys), sets working directories, and injects visual delivery folders (`src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:115-151]()).

Sources:
- `src/main/acp/session/start/acp-structured-handshake.ts` [src/main/acp/session/start/acp-structured-handshake.ts:1-151]()
- `src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:1-155]()

---

## 4. Structured Agent Session Projection & Wire Contracts

To render native chat components and mobile companion views, Orca projects raw agent journal items (`AgentJournalRenderItem`) into structured native chat messages (`NativeChatMessage`) using `projectStructuredItemsToNativeChat` (`src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:159-170]()).

```mermaid
graph TD
  A["projectStructuredItemsToNativeChat"] --> B["projectStructuredItemToNativeChat"]
  B --> C["itemBlocks"]
  C --> D["NativeChatMessage"]
  
  C --> E["messageKindMessage"]
  C --> F["isStructuredAgentSessionToolAction"]
  C --> G["messageKindApproval"]
  C --> H["messageKindQuestion"]
  C --> I["messageKindStatus"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 4: Journal projection mapping raw items to Native Chat message blocks.*

### Wire Protocol Contracts
Communication between Orca's main process, renderer, and remote cloud relays (`cloud/` workspace) relies on type-safe wire contracts defined in `src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:1-152]():
- **`AgentSessionHistoryPage`**: Delivers paginated history items, epoch state, fencing numbers, tombstones, and queued drafts (`src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:77-117]()).
- **`AgentSessionJournalBatch`**: Transmits cursor-qualified reduced state changes rather than deltas to ensure deterministic convergence across distributed relays (`src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:136-141]()).

Sources:
- `src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:1-176]()
- `src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:1-152]()

---

## 5. Model Catalogs & Session Options

Model configuration and option states are managed via `structuredAgentSessionOptionCatalog` (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:39-56]()). This module reconciles catalog providers, discovered models, fast-mode support, thinking levels, and permission modes.

### Option State Machine
- **`createStructuredAgentSessionOptionState`**: Initializes seed catalogs and default records for agents (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:91-102]()).
- **`applyStructuredAgentSessionModelCatalog`**: Updates discovered models and synchronizes configuration options when new launch descriptors are received from the host agent (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:117-150]()).

Sources:
- `src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:1-150]()

---

# Page: Keyboard, IME & Terminal Links

# Keyboard, IME & Terminal Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/content/docs/agents/native-chat.mdx](docs/site/content/docs/agents/native-chat.mdx)
- [docs/site/content/docs/settings.mdx](docs/site/content/docs/settings.mdx)
- [src/main/external-editors/default-app-location-open.ts](src/main/external-editors/default-app-location-open.ts)
- [src/main/github/client/lookup/rest-stack-metadata-validation.ts](src/main/github/client/lookup/rest-stack-metadata-validation.ts)
- [src/main/ipc/repos/repo-folder-picker-handlers.ts](src/main/ipc/repos/repo-folder-picker-handlers.ts)
- [src/main/ipc/shell.test.ts](src/main/ipc/shell.test.ts)
- [src/main/ipc/shell.ts](src/main/ipc/shell.ts)
- [src/main/ipc/single-flight-open-dialog.ts](src/main/ipc/single-flight-open-dialog.ts)
- [src/main/keybindings/keybinding-file-parser.ts](src/main/keybindings/keybinding-file-parser.ts)
- [src/main/keybindings/keybinding-file.test.ts](src/main/keybindings/keybinding-file.test.ts)
- [src/main/keybindings/keybinding-file.ts](src/main/keybindings/keybinding-file.ts)
- [src/main/keybindings/keybinding-service.test.ts](src/main/keybindings/keybinding-service.test.ts)
- [src/main/keybindings/keybinding-service.ts](src/main/keybindings/keybinding-service.ts)
- [src/main/persistence/persistence-cohort-and-identity-migration.test.ts](src/main/persistence/persistence-cohort-and-identity-migration.test.ts)
- [src/main/wsl/discovery/wsl-distro-holder-record.ts](src/main/wsl/discovery/wsl-distro-holder-record.ts)
- [src/preload/api/terminal/shell-api.ts](src/preload/api/terminal/shell-api.ts)
- [src/preload/api/terminal/shell-bridge.ts](src/preload/api/terminal/shell-bridge.ts)
- [src/renderer/src/components/agent/AgentSurfaceLaunchButton.tsx](src/renderer/src/components/agent/AgentSurfaceLaunchButton.tsx)
- [src/renderer/src/components/agent/agent-combobox-surface-items.tsx](src/renderer/src/components/agent/agent-combobox-surface-items.tsx)
- [src/renderer/src/components/cmd-j/native-chat-split-quick-actions.ts](src/renderer/src/components/cmd-j/native-chat-split-quick-actions.ts)
- [src/renderer/src/components/cmd-j/quick-action-context.ts](src/renderer/src/components/cmd-j/quick-action-context.ts)
- [src/renderer/src/components/cmd-j/quick-actions.ts](src/renderer/src/components/cmd-j/quick-actions.ts)
- [src/renderer/src/components/floating-terminal/FloatingTerminalWindowControls.tsx](src/renderer/src/components/floating-terminal/FloatingTerminalWindowControls.tsx)
- [src/renderer/src/components/reopen-closed-workspace-tab.ts](src/renderer/src/components/reopen-closed-workspace-tab.ts)
- [src/renderer/src/components/tab-bar/QuickLaunchButton.tsx](src/renderer/src/components/tab-bar/QuickLaunchButton.tsx)
- [src/renderer/src/components/tab-bar/use-new-tab-agent-menu-host-preferences.test.tsx](src/renderer/src/components/tab-bar/use-new-tab-agent-menu-host-preferences.test.tsx)
- [src/renderer/src/components/tab-bar/use-new-tab-agent-menu-rows.ts](src/renderer/src/components/tab-bar/use-new-tab-agent-menu-rows.ts)
- [src/renderer/src/components/tab-bar/use-tab-bar-create-menu-controller.ts](src/renderer/src/components/tab-bar/use-tab-bar-create-menu-controller.ts)
- [src/renderer/src/components/terminal-agent-tab-shortcut.ts](src/renderer/src/components/terminal-agent-tab-shortcut.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts](src/renderer/src/components/terminal-pane/links/files/terminal-file-open-routing.ts)
- [src/renderer/src/components/terminal-pane/links/terminal-link-click-fallback.test.ts](src/renderer/src/components/terminal-pane/links/terminal-link-click-fallback.test.ts)
- [src/renderer/src/components/terminal-workspace-keydown.test.ts](src/renderer/src/components/terminal-workspace-keydown.test.ts)
- [src/renderer/src/components/terminal-workspace-keydown.ts](src/renderer/src/components/terminal-workspace-keydown.ts)
- [src/renderer/src/components/use-terminal-create-actions.ts](src/renderer/src/components/use-terminal-create-actions.ts)
- [src/renderer/src/components/use-terminal-keyboard-shortcuts.ts](src/renderer/src/components/use-terminal-keyboard-shortcuts.ts)
- [src/renderer/src/web/preload-api/web-keybinding-normalization.ts](src/renderer/src/web/preload-api/web-keybinding-normalization.ts)
- [src/renderer/src/web/preload-api/web-keybindings-api.ts](src/renderer/src/web/preload-api/web-keybindings-api.ts)
- [src/renderer/src/web/preload-api/web-shell-api.ts](src/renderer/src/web/preload-api/web-shell-api.ts)
- [src/renderer/src/web/web-preload-api-keybindings.test.ts](src/renderer/src/web/web-preload-api-keybindings.test.ts)
- [src/shared/keybindings/definitions-core-1.ts](src/shared/keybindings/definitions-core-1.ts)
- [src/shared/keybindings/definitions.ts](src/shared/keybindings/definitions.ts)
- [src/shared/keybindings/effective.ts](src/shared/keybindings/effective.ts)
- [src/shared/keybindings/formatting.ts](src/shared/keybindings/formatting.ts)
- [src/shared/shell/opening/shell-open-types.ts](src/shared/shell/opening/shell-open-types.ts)

</details>



This page details the implementation of keyboard input handling, Input Method Editor (IME) composition, window shortcut policies, and terminal link detection/routing within Orca's integrated terminal and desktop shell. It covers how keyboard shortcuts are processed, how IME input is managed, and how file paths, terminal handles, and task links displayed in the terminal are identified and routed.

Sources:
* [src/renderer/src/components/terminal-workspace-keydown.ts:36-111]()
* [src/shared/keybindings/definitions-core-1.ts:5-40]()
* [src/shared/keybindings/formatting.ts:139-205]()
* [src/renderer/src/components/terminal-agent-tab-shortcut.ts:67-93]()
* [src/main/ipc/shell.ts:68-117]()

## Keyboard Handlers and Shortcut Policy

Orca's terminal and desktop shell process keyboard events through a structured policy layer that resolves shortcut overrides, manages command execution, and arbitrates conflicts between terminal application bindings and Orca workspace commands.

The core keydown orchestration logic for workspace terminals is managed by `handleTerminalWorkspaceKeyDown` [src/renderer/src/components/terminal-workspace-keydown.ts:36-40](), which evaluates effective keybindings using `keybindingMatchesAction` and respects active `terminalShortcutPolicy` modes (such as `orca-first`). Keybindings are defined across modular registry arrays like `KEYBINDING_DEFINITION_CORE_1` [src/shared/keybindings/definitions-core-1.ts:5-6]() and validated for conflicts via `findKeybindingConflicts` [src/shared/src/keybindings/formatting.ts:139-145]().

```mermaid
graph TD
    UserEvent["User Keydown Event"] --> KeydownHandler["handleTerminalWorkspaceKeyDown()"]
    KeydownHandler --> MatcherCheck{"keybindingMatchesAction()"}
    MatcherCheck -->|Matches Action| ActionDispatcher["launchAgentTabShortcut() / Tab Action"]
    MatcherCheck -->|No Match| XtermBypass["Pass to xterm.js / Terminal PTY"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        KeydownHandler["handleTerminalWorkspaceKeyDown"]
        MatcherCheck["keybindingMatchesAction"]
        ActionDispatcher["launchAgentTabShortcut"]
        XtermBypass["TerminalWorkspaceKeyDown"]
    end
```
**Figure 1: Window Shortcut Resolution Flow and Code Mapping**

Sources:
* [src/renderer/src/components/terminal-workspace-keydown.ts:36-111]()
* [src/shared/keybindings/definitions-core-1.ts:5-40]()
* [src/shared/keybindings/formatting.ts:139-145]()

## IME Composition Handling

Input Method Editors (IMEs) are critical for composing complex character sets, especially for East Asian languages. Orca's terminal integrates specialized guards and event handlers to ensure composition sessions remain uninterrupted by terminal shortcut dispatchers.

During active IME composition, key sequences such as candidate selection digits or preedit modifiers are preserved and routed directly to the native IME layer or renderer composition target before any custom terminal shortcut evaluation occurs. Event targets inside focused IME preedit regions bypass window shortcut dispatching.

Sources:
* [src/renderer/src/components/terminal-workspace-keydown.ts:54-56]()

## Terminal Link Detection, Handles & Routing

Orca's terminal provides robust detection and routing for file paths, terminal handles (`term_...`), and orchestration tasks (`task_...`), allowing users to click or trigger actions directly from terminal output buffers. Shell and external editor integrations are managed via main process handlers such as `openInExternalEditor` [src/main/ipc/shell.ts:68-117]().

### File Link Providers and Path Routing

File paths found in terminal output buffers are parsed by link providers and routed through validation logic. When a file link is activated, the action is passed to IPC handlers and external application resolvers.

### Terminal Handles and Orchestration Tasks

Specialized link providers scan for prefixed tokens such as terminal handles (`term_...`) and orchestration tasks (`task_...`). Activating these links switches active tabs, focuses the corresponding PTY pane, or invokes runtime RPC calls.

```mermaid
graph TD
    BufferText["Terminal Buffer Line Text"] --> ExtractHandles["extractTerminalHandleLinks()"]
    BufferText --> ExtractTasks["extractOrchestrationTaskLinks()"]
    BufferText --> ExtractFiles["createFilePathLinkProvider()"]
    
    ExtractHandles --> FindTarget["findTerminalHandleTarget()"]
    FindTarget --> FocusTerminal["focusRendererTerminalHandle()"]
    
    ExtractTasks --> FocusTask["focusRuntimeOrchestrationTask()"]
    
    ExtractFiles --> ResolveFile["openDetectedFilePath()"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        ExtractHandles["extractTerminalHandleLinks"]
        ExtractTasks["extractOrchestrationTaskLinks"]
        FindTarget["findTerminalHandleTarget"]
        FocusTerminal["focusRendererTerminalHandle"]
        FocusTask["focusRuntimeOrchestrationTask"]
        ResolveFile["openDetectedFilePath"]
    end
```
**Figure 2: Terminal Link Detection, Parsing, and Navigation Routing**

Sources:
* [src/main/ipc/shell.ts:68-117]()
* [src/renderer/src/components/terminal-agent-tab-shortcut.ts:67-93]()

---

# Page: Editor & Right Sidebar

# Editor & Right Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/src/components/editor/EditorPanel.tsx](src/renderer/src/components/editor/EditorPanel.tsx)
- [src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx](src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx)
- [src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx](src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts)
- [src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx](src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx](src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/inline-comments.ts](src/renderer/src/components/pull-request-page/files/inline-comments.ts)
- [src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts)
- [src/renderer/src/hooks/use-editor-typography.ts](src/renderer/src/hooks/use-editor-typography.ts)
- [src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx](src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx)

</details>



The **Editor & Right Sidebar** subsystem forms the core interactive environment in Orca for editing code and managing repository-related tasks. The foundation is a Monaco-based editor panel centered on code editing experiences with rich diffing, conflict resolution, and markdown support. Alongside it, the right sidebar hosts utility tabs that provide access to file browsing, source control management, workspace search, and continuous integration/pull request checks. These UI regions communicate closely with the application’s state store (`useAppStore`), IPC services, and Git/GitHub integration to enable a seamless developer workflow inside the desktop Orca app [src/renderer/src/store/slices/editor.ts:22-42]().

---

### System Layout and High-Level Interaction

Orca’s main UI arranges the workspace across major vertical zones: the Terminal panel, the Monaco Editor Panel (`EditorPanel`), and the Right Sidebar panels (`RightSidebar`). The application shell orchestrates rendering these zones and controlling their visibility, layout, and active context based on user preferences and the active worktree [src/renderer/src/hooks/useEditorExternalWatch.ts:30-83]().

The Right Sidebar introduces multiple utility tabs that can be toggled and loaded on demand. Each tab interfaces with core IPC services to reflect and modify repository and workspace state including the file system, Git status, GitHub pull request data, search indices, and checks run statuses [src/renderer/src/store/slices/editor.ts:2-5]().

**Natural Language to Code Entity Space Mapping**

```mermaid
graph TD
    subgraph "Renderer Process [Code Entity Space]"
        AppShell["AppShell"]
        Terminal["Terminal"]
        EditorPanel["EditorPanel"]
        RightSidebar["RightSidebar"]
        
        AppShell -- "renders" --> Terminal
        Terminal -- "loads" --> EditorPanel
        AppShell -- "renders" --> RightSidebar
        
        subgraph "Right Sidebar Tabs"
            FileExplorer["FileExplorer"]
            SourceControl["SourceControl"]
            Search["SearchPanel"]
            ChecksPanel["ChecksPanel"]
        end
        
        RightSidebar -- "controls" --> FileExplorer
        RightSidebar -- "controls" --> SourceControl
        RightSidebar -- "controls" --> Search
        RightSidebar -- "controls" --> ChecksPanel
    end

    subgraph "Zustand Store [Natural Language Space]"
        AppStore["useAppStore"]
        AppStore -- "activeWorktreeId, openFiles, editorDrafts" --> EditorPanel
        AppStore -- "rightSidebarTab" --> RightSidebar
    end

    subgraph "Electron Main Process [IPC Services]"
        FsAPI["window.api.fs"]
        GitAPI["window.api.git"]
        GhAPI["window.api.gh"]
    end

    FileExplorer -- "fs:readDir, fs:operations" --> FsAPI
    SourceControl -- "git:status, git:stage, git:commit" --> GitAPI
    ChecksPanel -- "gh:PR/checks API" --> GhAPI
```

**Sources:**
[src/renderer/src/store/slices/editor.ts:2-42](),
[src/renderer/src/hooks/useEditorExternalWatch.ts:30-83]()

---

## 6.1 Monaco Editor Panel

At the heart of Orca’s editing capabilities is the editor panel infrastructure (`EditorPanel`), which leverages the Monaco Editor framework for a full-featured code editor experience [src/renderer/src/components/editor/EditorPanel.tsx:1-45](). File states, dirty detection, autosave coordination via `attachEditorAutosaveController`, and external file watching are orchestrated by Zustand slices and helper modules [src/renderer/src/store/slices/editor.ts:22-23](), [src/renderer/src/components/editor/editor-autosave.ts:82-93](), [src/renderer/src/components/editor/editor-autosave-controller.ts:23-27]().

### Key Features
- **View Modes:** Supports `edit`, `diff`, and combined diff modes, along with specialized conflict resolution views [src/renderer/src/store/slices/editor.ts:10-20]().
- **Dirty State & Autosave:** Tracks unsaved changes via `editorDrafts` and manages robust autosave schedules, external file watching, and self-write throttling [src/renderer/src/hooks/useEditorExternalWatch.ts:30-121](), [src/renderer/src/components/editor/editor-autosave.ts:82-114]().
- **Language Detection & Viewers:** Automatically detects file types for syntax highlighting via `detectLanguage` and provides specialized support such as the Jupyter notebook (`.ipynb`) viewer [src/renderer/src/components/editor/EditorPanel.tsx:1-5](), [src/renderer/src/components/editor/EditorPanelShell.tsx:98-133]().

For details, see [Monaco Editor Panel](#6.1).

**Sources:**
[src/renderer/src/store/slices/editor.ts:1-42](),
[src/renderer/src/hooks/useEditorExternalWatch.ts:30-121](),
[src/renderer/src/components/editor/editor-autosave.ts:82-114](),
[src/renderer/src/components/editor/EditorPanel.tsx:1-45](),
[src/renderer/src/components/editor/editor-autosave-controller.ts:23-27]()

---

## 6.2 Right Sidebar Panels

The Right Sidebar consolidates several essential utility tabs aiding navigation, version control, searching, and status monitoring.

### Sidebar Tabs Overview

| Panel | Component / Module | Primary Role |
| :--- | :--- | :--- |
| **File Explorer** | `FileExplorer` | Virtualized tree for file operations (CRUD, drag-and-drop) with cross-platform path helpers [src/renderer/src/store/slices/editor.ts:2-5]() |
| **Source Control** | `SourceControl` | Git UI for staging, committing, and conflict resolution [src/renderer/src/store/slices/editor.ts:2-5]() |
| **Search** | `SearchPanel` | Workspace-wide text search with debounced results [src/renderer/src/store/slices/editor.ts:2-5]() |
| **Checks** | `ChecksPanel` | CI/CD status, PR comments, and GitHub Actions integration [src/renderer/src/store/slices/editor.ts:2-5]() |

For details, see [Right Sidebar Panels](#6.2).

**Sources:**
[src/renderer/src/store/slices/editor.ts:1-5]()

---

## 6.3 GitHub PR & Checks Integration

Orca tightly integrates GitHub’s pull request and checks APIs into its environment, handled primarily through store slices and main process clients [src/renderer/src/store/slices/editor.ts:1-5]().

### Highlights
- **State Caching:** Manages caches for PRs, issues, checks, and comments.
- **PR Actions:** Supports merging, auto-merging, and review thread resolution.
- **Checks Polling:** Maintains data freshness with adaptive backoff and polling hooks.

For details, see [GitHub PR & Checks Integration](#6.3).

**Sources:**
[src/renderer/src/store/slices/editor.ts:1-5]()

---

## 6.4 Rich Markdown & Image Editors

Orca provides a sophisticated environment for authoring and previewing Markdown documents, moving beyond plain text editing [src/renderer/src/components/editor/editor-autosave.ts:62-68]().

### Capabilities
- **Rich Editor & Preview:** Supports serialization, round-trip normalization, and GFM / Mermaid diagrams [src/renderer/src/components/editor/EditorPanelShell.tsx:134-164]().
- **Internal Linking & Images:** Resolves document links and handles local image picking within the workspace [src/renderer/src/components/editor/editor-autosave.ts:62-68]().

For details, see [Rich Markdown & Image Editors](#6.4).

**Sources:**
[src/renderer/src/components/editor/editor-autosave.ts:62-68](),
[src/renderer/src/components/editor/EditorPanelShell.tsx:134-164]()

---

## 6.5 Task Trackers: Linear, Jira & Integrations

Orca integrates with popular task tracking systems like Linear and Jira to streamline workflow management directly within the application [src/renderer/src/store/slices/editor.ts:1-5]().

### Highlights
- **Store Slices & Clients:** Integrations maintain state within Zustand store slices while main-process clients communicate with external APIs.
- **Settings & Tasks Surfaces:** Users can configure integrations through settings cards and view work items in dedicated task page surfaces.

For details, see [Task Trackers: Linear, Jira & Integrations](#6.5).

**Sources:**
[src/renderer/src/store/slices/editor.ts:1-5]()

---

## Workspace Layout & State Persistence

Editor and right sidebar visibility, sizing, and tab state are persisted via the `EditorSlice` Zustand store slice [src/renderer/src/store/slices/editor.ts:22-23]().

**Natural Language to Code Entity Space Mapping**

```mermaid
classDiagram
    class useAppStore {
        +number rightSidebarWidth
        +boolean rightSidebarOpen
        +RightSidebarTab rightSidebarTab
    }
    class EditorSlice {
        +OpenFile[] openFiles
        +string activeFileId
        +Map~string, string~ editorDrafts
    }
    class OpenFile {
        +string filePath
        +boolean isDirty
        +EditorViewMode mode
    }

    useAppStore --|> EditorSlice : "Includes"
    EditorSlice "1" -- "*" OpenFile : "Manages"
    OpenFile --|> EditorPanel : "Controls View Mode"
```

**Sources:**
[src/renderer/src/store/slices/editor.ts:7-23]()

---

# Page: Monaco Editor Panel

# Monaco Editor Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/render-path-translate-baseline.txt](config/render-path-translate-baseline.txt)
- [src/renderer/src/components/diff-comments/DiffCommentPopover.tsx](src/renderer/src/components/diff-comments/DiffCommentPopover.tsx)
- [src/renderer/src/components/editor/EditorPanel.tsx](src/renderer/src/components/editor/EditorPanel.tsx)
- [src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx](src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx)
- [src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx](src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts)
- [src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx](src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx)
- [src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx](src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx)
- [src/renderer/src/components/github-item-dialog/discuss-item/conversation-tab-comment-group.tsx](src/renderer/src/components/github-item-dialog/discuss-item/conversation-tab-comment-group.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx](src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/inline-comments.ts](src/renderer/src/components/pull-request-page/files/inline-comments.ts)
- [src/renderer/src/components/right-sidebar/checks-panel/comments/comment-controls.tsx](src/renderer/src/components/right-sidebar/checks-panel/comments/comment-controls.tsx)
- [src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts)
- [src/renderer/src/hooks/use-editor-typography.ts](src/renderer/src/hooks/use-editor-typography.ts)
- [src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx](src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx)

</details>



The Monaco Editor Panel serves as the core editing and review surface within Orca's renderer process, built on top of the Visual Studio Code Monaco Editor framework. It manages complex viewing paradigms—including single-file editing (`edit`), side-by-side or inline diffs (`diff`), unified multi-file combined diffs (`combined diff`), interactive merge conflicts, IPython notebooks (`.ipynb`), and markdown authoring—alongside dirty-state synchronization, autosave flows, and inline review comments.

---

## EditorPanel View Modes

The central coordinator for editor states is `EditorPanelInner` (`src/renderer/src/components/editor/EditorPanel.tsx`), which evaluates active file properties (`OpenFile.mode`, `diffSource`, and editor view mode selections) to mount the appropriate sub-surface view renderer [src/renderer/src/components/editor/EditorPanel.tsx:39-140]().

| View Mode | Component / Renderer | File / Implementation Reference | Description |
| :--- | :--- | :--- | :--- |
| **Edit** | `MonacoEditor` | `src/renderer/src/components/editor/EditorPanel.tsx` | Single-file editor supporting full language server integration, syntax highlighting, and cursor tracking. |
| **Diff** | `DiffViewer` | `src/renderer/src/components/editor/EditorPanel.tsx` | Side-by-side or inline file comparison between revisions. |
| **Combined Diff** | `CombinedDiffViewer` | `src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx` | Scrollable multi-file diff supporting virtualized section rendering, file tree navigation, and view persistence [src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx:45-139](). |
| **IPython Notebook** | `IpynbViewer` | `src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx` | Structured notebook viewer parsing JSON cells, handling execution prompts and cell updates [src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:43-172](). |
| **Changes Mode** | Inline Diff Surface | `src/renderer/src/components/editor/EditorPanel.tsx` | Direct inline editing over staged/unstaged revisions [src/renderer/src/components/editor/EditorPanel.tsx:121-139](). |

### Diagram 1: Editor Sub-Surface Routing

```mermaid
graph TD
    A["EditorPanelInner[EditorPanel.tsx]"] --> B{"activeFile?.mode"}
    B -->|edit| C["MonacoEditor"]
    B -->|diff| D["DiffViewer"]
    B -->|combined-diff| E["CombinedDiffViewer[CombinedDiffViewer.tsx]"]
    B -->|notebook| F["IpynbViewer[IpynbViewer.tsx]"]
    C --> G["useEditorPanelContentState"]
    D --> G
    E --> H["useCombinedDiffViewRestore"]
    F --> I["useIpynbDocumentEditing"]
```
Sources:
- `src/renderer/src/components/editor/EditorPanel.tsx:39-140`
- `src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx:45-139`
- `src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:43-172`

---

## Data Flow: Content Loading and View Caching

Content loading is handled asynchronously via hooks that isolate fetch operations and protect against out-of-order race conditions. For unified reviews, `CombinedDiffViewer` relies on a robust view memory and caching layer (`src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts`) that retains scroll positions, section expansion states, and unsaved drafts across tab mounts and dismounts [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:4-37]().

Key mechanisms include:
- **`CachedCombinedDiffViewState`**: Stores entry signatures, section metadata, loaded indices, and section heights [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:4-10]().
- **View Leases**: `claimCombinedDiffView` and `releaseCombinedDiffView` manage memory ownership per view key, ensuring dirty drafts are never evicted while unmounted [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:56-62], [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:118-153]().
- **Scroll Anchor Restoration**: `useCombinedDiffViewRestore` seeds initial scroll positions and anchors from memory cache before first paint [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts:93-124]().

Sources:
- `src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:4-170`
- `src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts:38-124`

### Diagram 2: Combined Diff State Lifecycle

```mermaid
graph TD
    A["CombinedDiffViewer[CombinedDiffViewer.tsx]"] --> B["useCombinedDiffViewRestore"]
    B --> C["readCombinedDiffViewMemory"]
    C -->|Memory Exists| D["Seed ScrollAnchor & Heights"]
    C -->|No Memory| E["Initialize Default View State"]
    A --> F["claimCombinedDiffView"]
    F --> G["Register Mounted Lease"]
    G --> H["useCombinedDiffViewPersist"]
    H -->|Unmount| I["releaseCombinedDiffView"]
    I --> J{"Has Unsaved Edits?"}
    J -->|Yes| K["Retain in memoryByViewKey"]
    J -->|No| L["Eligible for LRU Eviction"]
```
Sources:
- `src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts:44-170`
- `src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts:38-124`

---

## Monaco Editor Setup, Language Detection, and Zoom

Monaco configuration is initialized globally to support multi-language environments and precise zoom controls.

- **Zoom IPC Bridge**: `registerZoomIpcBridge` (`src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts`) listens to window zoom channels and computes editor font sizes via `computeEditorFontSize`, updating font zoom levels and dispatching sizing events [src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts:22-64]().
- **Language Detection**: Files are mapped to Monaco languages using extension and filename lookups in `detectLanguage` (`src/renderer/src/lib/language-detect.ts`), falling back to `plaintext` for unrecognized formats.

Sources:
- `src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts:22-78`

---

## IPython Notebook (`.ipynb`) Viewer & Inline Diff Comments

### IPython Notebook Viewer

Notebook files are parsed and rendered via `IpynbViewer` (`src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx`), which manages document cell state, execution state via `useIpynbCellExecution`, and autosave hooks [src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:43-106]().
- Cell inputs support Shift+Enter (run and advance) and Cmd/Ctrl+Enter (run in place) [src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:120-141]().
- Invalid notebook JSON yields a rendered error boundary card with localized messages [src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:143-160]().

### Diff Comment Popovers

Inline reviews and diff comments are authored using `DiffCommentPopover` (`src/renderer/src/components/diff-comments/DiffCommentPopover.tsx`), which mounts an auto-resizing text area over diff rows [src/renderer/src/components/diff-comments/DiffCommentPopover.tsx:15-48]().
- **Positioning**: `measureResolvedTop` resolves popover placement relative to viewport boundaries, flipping or clamping positions to prevent clipping [src/renderer/src/components/diff-comments/DiffCommentPopover.tsx:80-100]().
- **Submission Rules**: `getCommentBodySubmitState` validates comment text payloads before committing changes through `onSubmit` [src/renderer/src/components/diff-comments/DiffCommentPopover.tsx:154-180]().

Sources:
- `src/renderer/src/components/editor/notebook/document/IpynbViewer.tsx:43-172`
- `src/renderer/src/components/diff-comments/DiffCommentPopover.tsx:36-190`

---

# Page: Right Sidebar Panels

# Right Sidebar Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/content/docs/telemetry.mdx](docs/site/content/docs/telemetry.mdx)
- [src/main/git/command-runner/git-exec-file.ts](src/main/git/command-runner/git-exec-file.ts)
- [src/main/git/command-runner/git-exec-options.ts](src/main/git/command-runner/git-exec-options.ts)
- [src/main/git/command-runner/host-routing/wsl-path-translation.ts](src/main/git/command-runner/host-routing/wsl-path-translation.ts)
- [src/main/git/worktrees/creation/worktree-add-local-base-refresh.test.ts](src/main/git/worktrees/creation/worktree-add-local-base-refresh.test.ts)
- [src/main/git/worktrees/creation/worktree-add.ts](src/main/git/worktrees/creation/worktree-add.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh-contention.test.ts](src/main/git/worktrees/creation/worktree-base-refresh-contention.test.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh-lock-real-git.test.ts](src/main/git/worktrees/creation/worktree-base-refresh-lock-real-git.test.ts)
- [src/main/git/worktrees/creation/worktree-base-refresh.ts](src/main/git/worktrees/creation/worktree-base-refresh.ts)
- [src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts](src/main/git/worktrees/creation/worktree-preparation-finalization-work.ts)
- [src/main/git/worktrees/creation/worktree-sparse-add.ts](src/main/git/worktrees/creation/worktree-sparse-add.ts)
- [src/main/ipc/plugin-marketplaces.test.ts](src/main/ipc/plugin-marketplaces.test.ts)
- [src/main/ipc/plugin-marketplaces.ts](src/main/ipc/plugin-marketplaces.ts)
- [src/main/ipc/plugins-panel-document-lifetime.test.ts](src/main/ipc/plugins-panel-document-lifetime.test.ts)
- [src/main/ipc/plugins.ts](src/main/ipc/plugins.ts)
- [src/main/ipc/telemetry.ts](src/main/ipc/telemetry.ts)
- [src/main/plugins/catalog/plugin-auto-updater.ts](src/main/plugins/catalog/plugin-auto-updater.ts)
- [src/main/plugins/catalog/plugin-community-marketplace-seed.ts](src/main/plugins/catalog/plugin-community-marketplace-seed.ts)
- [src/main/plugins/catalog/plugin-marketplace-install-origin.ts](src/main/plugins/catalog/plugin-marketplace-install-origin.ts)
- [src/main/plugins/catalog/plugin-marketplace-installer.test.ts](src/main/plugins/catalog/plugin-marketplace-installer.test.ts)
- [src/main/plugins/catalog/plugin-marketplace-installer.ts](src/main/plugins/catalog/plugin-marketplace-installer.ts)
- [src/main/plugins/catalog/plugin-marketplace-service.ts](src/main/plugins/catalog/plugin-marketplace-service.ts)
- [src/main/plugins/catalog/plugin-marketplace-shared-refresh.ts](src/main/plugins/catalog/plugin-marketplace-shared-refresh.ts)
- [src/main/plugins/catalog/plugin-marketplace-store.ts](src/main/plugins/catalog/plugin-marketplace-store.ts)
- [src/main/telemetry/plugin-install-telemetry.test.ts](src/main/telemetry/plugin-install-telemetry.test.ts)
- [src/main/telemetry/plugin-install-telemetry.ts](src/main/telemetry/plugin-install-telemetry.ts)
- [src/shared/worktree/base-refs/local-base-branch-fast-forward-real-git.test.ts](src/shared/worktree/base-refs/local-base-branch-fast-forward-real-git.test.ts)

</details>



The Right Sidebar in Orca provides a suite of utility tabs tailored to the currently active worktree context. It comprises five main panels:

- **File Explorer**: A virtualized directory tree for navigation, file operations, drag-and-drop, and caching.
- **Source Control**: Git status, staging, commit creation, and primary action resolution (push/pull/sync).
- **Search and Quick-Open**: Workspace-scoped full-text search integrated with `ripgrep` or `git grep` fallbacks.
- **Checks Panel**: GitHub CI status, pull request feedback, comments, and triage actions with polling and adaptive backoff.
- **Plugin Panels**: Custom views and frames contributed by installed plugins through extension points and IPC bridge handlers [src/main/ipc/plugins.ts:13-16]().

All panels integrate tightly with the renderer's global Zustand store (`useAppStore`) for shared client-side state and communicate asynchronously via IPC channels to the Electron main process for filesystem, Git, and plugin services.

The sidebar remains mounted even when closed to optimize performance and state retention, using CSS techniques (`overflow-hidden` on the container) to prevent UI bleeding when width collapses to zero.

---

## File Explorer

The **File Explorer** panel displays the active worktree's filesystem hierarchy as an interactive, virtualized file tree.

### Implementation Details

- **Tree Data & Virtualization**:
  - The directory tree is managed by custom hooks combined in `FileExplorer.tsx` [src/renderer/src/components/right-sidebar/FileExplorer.tsx:21-27]().
  - It uses virtualized rendering to handle large directory structures efficiently [src/renderer/src/components/right-sidebar/FileExplorer.tsx:113-167]().
  - The tree state includes expanded folder paths per worktree ID, tracked globally in the Zustand store under `expandedDirs` [src/renderer/src/components/right-sidebar/FileExplorer.tsx:39-63]().

- **Directory Loading and Caching**:
  - The `useFileExplorerTree` hook fetches folder contents asynchronously via IPC filesystem calls managed by the main process [src/renderer/src/components/right-sidebar/FileExplorer.tsx:65-65]().
  - It maintains a `dirCache` mapping folder paths to loaded directory nodes, enabling quick refresh and incremental updates [src/renderer/src/components/right-sidebar/FileExplorer.tsx:97-97]().

- **Selection and Operations**:
  - Selection state and active file highlighting are synchronized with the global store [src/renderer/src/components/right-sidebar/FileExplorer.tsx:41-43]().
  - Inline operations such as rename and new file/folder creation use the `FileExplorerRow` component [src/renderer/src/components/right-sidebar/FileExplorerRow.tsx:48-50]().
  - File deletion is handled with confirmation dialogs, coordinated to save dirty editor buffers before permitting deletes.

- **Drag and Drop Support**:
  - Implements drag and drop within the file tree for moving files and folders using `useFileExplorerRowDrag` [src/renderer/src/components/right-sidebar/FileExplorerRow.tsx:107-118]().
  - Supports native OS file imports and multi-select drag ghosts [src/renderer/src/components/right-sidebar/FileExplorerRow.tsx:159-167]().

### Data Flow and Component Structure

Diagram: File Explorer Architecture and IPC Data Flow
```mermaid
graph TD
  subgraph "Renderer_State"
    activeWorktreeId["activeWorktreeId"]
    expandedDirs["expandedDirs map by worktree"]
    FileExplorerTree["useFileExplorerTree (dirCache)"]
    Selection["Selected Paths + activeFileId"]
  end

  subgraph "UI_Components"
    FileExplorerTree --> Virtualizer["FileExplorerVirtualRows"]
    Virtualizer --> FileExplorerRow["FileExplorerRow (rendering, drag/drop, context menus)"]
    FileExplorerRow --> ContextMenu["FileExplorerRowContextMenu"]
  end

  subgraph "IPC_Main_Process"
    FileExplorerTree -- "fs.readDir / fs.stat IPC" --> MainFS["Electron Main Process filesystem IPC"]
    FileOperations["rename/delete/move/download"] --> MainFS
  end

  activeWorktreeId --> FileExplorerTree
  expandedDirs --> FileExplorerTree
  Selection --> FileExplorerRow
```
Sources: [src/renderer/src/components/right-sidebar/FileExplorer.tsx:1-176](), [src/renderer/src/components/right-sidebar/FileExplorerRow.tsx:1-200]()

---

## Source Control Panel

The **Source Control** tab surfaces the Git status of the active worktree repository, showing staged, unstaged, and untracked changes, along with commit staging and push/pull controls [src/renderer/src/components/right-sidebar/SourceControl.tsx:1-61]().

### Git Status Polling and Refresh

- Polling for Git status is managed inside the renderer by the `useGitStatusPolling` hook, which orchestrates refresh requests via IPC calls to the main process Git utilities (such as `gitExecFileAsync` [src/main/git/command-runner/git-exec-file.ts:37-41]() with execution options [src/main/git/command-runner/git-exec-options.ts:6-39]()).
- Polling adapts intelligently, respecting app window visibility and applying exponential backoff on slow or failing queries.
- SSH connection status affects polling: for SSH-connected repos, polling suspends until the SSH connection enters a `connected` state.

### UI Integration

- The Source Control UI components consume the store's Git status to update file listings and commit message editors [src/renderer/src/components/right-sidebar/SourceControl.tsx:20-36]().
- The `CommitArea` component derives its primary actions (commit, push, pull, sync) from Git status, upstream, and conflict data [src/renderer/src/components/right-sidebar/SourceControl.tsx:20-20]().
- AI integration provides prompts for resolving conflicts and fixing commit/push failures [src/renderer/src/components/right-sidebar/SourceControl.tsx:42-51]().

### Source Control Status Data Flow

Diagram: Source Control Status and Action Resolution
```mermaid
graph TD

  subgraph "Main_Process"
    GitCLI["Git CLI commands (gitExecFileAsync)"] --> GitStatusResult["GitStatusResult"]
    GitStatusResult --> UpstreamStatus["upstreamStatus (ahead/behind)"]
  end

  subgraph "Renderer_Zustand"
    GitStatusResult --> useGitStatusPolling["useGitStatusPolling Hook"]
    useGitStatusPolling --> setGitStatus["setGitStatus (Zustand store)"]
    setGitStatus --> CommitArea["CommitArea component"]
  end

  subgraph "Action_Resolution"
    CommitArea --> resolvePrimaryAction["resolvePrimaryAction()"]
    resolvePrimaryAction -- "ahead > 0" --> PushAction["Push button"]
    resolvePrimaryAction -- "behind > 0" --> PullAction["Pull button"]
  end
```
Sources: [src/renderer/src/components/right-sidebar/SourceControl.tsx:1-61](), [src/renderer/src/components/right-sidebar/CommitArea.test.tsx:1-198](), [src/main/git/command-runner/git-exec-file.ts:37-41](), [src/main/git/command-runner/git-exec-options.ts:6-39]()

---

## Search and Quick-Open

The **Search** tab provides workspace-scoped full-text search capabilities with advanced filters.

### Functional Highlights

- Activated by the Zustand actions `showRightSidebarSearch` and `showRightSidebarFiles` [src/renderer/src/components/right-sidebar/FileExplorer.tsx:32-35]().
- Search results are presented in a dedicated `SearchResultsPane` [src/renderer/src/components/right-sidebar/FileExplorer.tsx:15-15]().
- The UI includes `SearchFilters` and `SearchQueryRow` for refining queries [src/renderer/src/components/right-sidebar/FileExplorer.tsx:13-14]().
- It integrates with `ripgrep` or `git grep` via the main process to perform the actual search operations, falling back to git file listing utilities when necessary.

Sources: [src/renderer/src/components/right-sidebar/FileExplorer.tsx:13-16, 32-35, 77-87]()

---

## Checks Panel

The **Checks** panel integrates GitHub CI status and Pull Request (PR) feedback, including conflict detection, comments, and triage actions.

### Implementation and State

- The panel uses a multi-layered controller architecture including `useChecksPanelControllerState`, `useChecksPanelReviewState`, and `useChecksPanelPolling` [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:151-155]().
- GitHub check statuses are fetched and cached within the `GitHubSlice` of the Zustand store [src/renderer/src/store/slices/github.ts:31, 80]().
- The panel supports both GitHub and GitLab providers, mapping PR/MR states to specific icons and colors [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:63-65, 97-101]().
- Localization for the Checks panel is available, with specific translations for extended actions [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:68-70]().

### Polling and Backoff

- The panel polls GitHub for PR check results using IPC calls through the `window.api.gh` namespace [src/main/ipc/github.ts:6-7]().
- Caching with TTL is handled in the `GitHubSlice` to avoid excessive API calls [src/renderer/src/store/slices/github.ts:91-104]().
- Poll intervals use adaptive backoff managed by `useChecksPanelPolling` [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:27-27]().

### Checks Panel Data Flow Sequence

Diagram: Checks Panel Polling and Caching Sequence
```mermaid
sequenceDiagram
    participant UI as ChecksPanel
    participant Store as GitHubSlice
    participant Main as GH Service
    participant GH as GitHub API

    UI->>Store: getPRChecks(repo, pr)
    alt Cache valid
        Store-->>UI: cached PR checks
    else Cache expired
        Store->>Main: IPC: getPRChecks
        Main->>GH: gh pr checks --json
        GH-->>Main: JSON data
        Main-->>Store: PRCheckDetail[]
        Store-->>UI: PRCheckDetail[]
    end
    UI->>UI: adjustPolling(backoff)
```
Sources: [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:1-160](), [src/renderer/src/store/slices/github.ts:1-104](), [src/main/ipc/github.ts:1-21]()

---

## Plugin Panels

The **Plugin Panels** tab system allows registered plugins to project custom UI views, panels, and status bars into the right sidebar [src/main/ipc/plugins.ts:13-16]().

### Implementation and Integration

- **Panel State & Lifecycle**:
  - Managed by main-process handlers like `handlePluginPanelStateRequest` [src/main/ipc/plugins.ts:13-13]() and registered via `registerPluginPanelPushHandlers` [src/main/ipc/plugins.ts:16-16]().
  - Guest frame sessions and guest isolation are bound via `bindPluginFrameGuests` [src/main/ipc/plugins.ts:22-24]() to sandbox plugin UI execution.
- **Capabilities & Interaction**:
  - Renderer frames forward host calls to main, which enforces capability gates and consent checks (e.g., `parsePluginConsentArgs` [src/main/ipc/plugins.ts:37-39]()).
  - Content packs, themes, and views declared in plugin manifests populate dynamically into the sidebar and workbench utility slots.

Sources: [src/main/ipc/plugins.ts:1-159]()

---

# Page: GitHub PR & Checks Integration

# GitHub PR & Checks Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/github/client/lookup/branch-lookup-resolution.ts](src/main/github/client/lookup/branch-lookup-resolution.ts)
- [src/main/github/client/lookup/branch-review-heads-real-git.test.ts](src/main/github/client/lookup/branch-review-heads-real-git.test.ts)
- [src/main/github/client/lookup/branch-review-heads.ts](src/main/github/client/lookup/branch-review-heads.ts)
- [src/main/github/client/lookup/client-configured-push-head.test.ts](src/main/github/client/lookup/client-configured-push-head.test.ts)
- [src/main/github/client/lookup/implicit-default-branch-pr.ts](src/main/github/client/lookup/implicit-default-branch-pr.ts)
- [src/main/github/client/lookup/pr-branch-lookup.ts](src/main/github/client/lookup/pr-branch-lookup.ts)
- [src/main/github/client/lookup/pr-number-lookup.ts](src/main/github/client/lookup/pr-number-lookup.ts)
- [src/main/github/client/lookup/pull-request-lookup-data.ts](src/main/github/client/lookup/pull-request-lookup-data.ts)
- [src/main/github/client/lookup/pull-request-sidebar-query.test.ts](src/main/github/client/lookup/pull-request-sidebar-query.test.ts)
- [src/main/github/client/lookup/pull-request-sidebar-query.ts](src/main/github/client/lookup/pull-request-sidebar-query.ts)
- [src/main/github/pull-requests/refresh/merged-pr-commit-membership.ts](src/main/github/pull-requests/refresh/merged-pr-commit-membership.ts)
- [src/main/github/pull-requests/refresh/merged-pr-head-membership.ts](src/main/github/pull-requests/refresh/merged-pr-head-membership.ts)
- [src/main/github/repositories/github-api-repository-remote-probe.ts](src/main/github/repositories/github-api-repository-remote-probe.ts)
- [src/main/github/repositories/github-enterprise-repository.ts](src/main/github/repositories/github-enterprise-repository.ts)
- [src/main/source-control/repo-default-branch.ts](src/main/source-control/repo-default-branch.ts)
- [src/renderer/src/components/editor/EditorPanel.tsx](src/renderer/src/components/editor/EditorPanel.tsx)
- [src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx](src/renderer/src/components/editor/combined-diff/CombinedDiffViewer.tsx)
- [src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx](src/renderer/src/components/editor/combined-diff/load-sections/combined-diff-metadata-retention.test.tsx)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-cache.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts](src/renderer/src/components/editor/combined-diff/remember-view/combined-diff-view-memory.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-persist.ts)
- [src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts](src/renderer/src/components/editor/combined-diff/remember-view/use-combined-diff-view-restore.ts)
- [src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx](src/renderer/src/components/editor/combined-diff/scroll-viewport/combined-diff-section-list.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-body.tsx)
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx](src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx](src/renderer/src/components/pull-request-page/files/combined-diff-viewer.tsx)
- [src/renderer/src/components/pull-request-page/files/inline-comments.ts](src/renderer/src/components/pull-request-page/files/inline-comments.ts)
- [src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/zoom-ipc-bridge.ts)
- [src/renderer/src/hooks/use-editor-typography.ts](src/renderer/src/hooks/use-editor-typography.ts)
- [src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx](src/renderer/src/hooks/useEditorExternalWatch-switch-back.test.tsx)

</details>



This page provides a technical explanation of how Orca integrates with GitHub and GitLab, focusing on Pull Requests (PRs), Merge Requests (MRs), Checks, and related UI components. It covers the architecture of the GitHub client, lookup resolution strategies, renderer state slices, polling and backoff logic, merge actions, and the item dialog / PR page surfaces.

---

## Purpose and Scope

The GitHub and Checks subsystem bridges local worktree contexts with remote code-hosting platforms (GitHub and GitLab). Its responsibilities include:
- Managing CLI (`gh`) execution, repository identity discovery, and concurrency control.
- Resolving pull requests by branch names and exact numbers using multi-candidate fallback and REST/GraphQL queries.
- Managing caching, TTL, and state synchronization inside the renderer `GitHubSlice` [src/renderer/src/store/slices/github.ts:1-106]().
- Orchestrating background polling, visibility tracking, and exponential backoff for CI/CD checks.
- Exposing interactive surfaces such as `ChecksPanel` [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:1-150](), `GitHubItemDialog`, and `PRFilesCombinedDiffViewer` [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx:41-72]().

Sources:
- [src/renderer/src/store/slices/github.ts:1-106]()
- [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:1-150]()
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx:41-72]()

---

## GitHub CLI Client Architecture & Lookup Resolution

Orca’s GitHub integration in the main process centers on a modular CLI client and lookup resolution layer that executes GitHub CLI (`gh`) commands with structured JSON output, concurrency control, and fallback candidate processing.

### Branch and Number Lookup Routing

When resolving a PR for a given local branch, `resolvePRForBranchOutcome` evaluates exact repository candidates and checks whether a linked PR number or branch name is specified [src/main/github/client/lookup/branch-lookup-resolution.ts:34-55]().
- **Exact Number Lookup:** If `linkedPRNumber` is supplied, `lookupPRByNumber` queries the specific PR using `getPRByNumber` or REST fallbacks [src/main/github/client/lookup/pr-number-lookup.ts:65-191]().
- **Branch Name Lookup:** If only `branchName` is present, `lookupPRByBranchName` iterates over repository candidates, reading via `getRestPRForBranch` or `getFallbackPRListForBranch`, and applies implicit default branch validation policies [src/main/github/client/lookup/pr-branch-lookup.ts:135-199]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Lookup["Resolve PR for Branch"]
  end

  subgraph "Code Entity Space"
    NL_Lookup -->|calls| Fn_Resolve["resolvePRForBranchOutcome()\nsrc/main/github/client/lookup/branch-lookup-resolution.ts"]
    Fn_Resolve -->|has linkedPRNumber| Fn_NumLookup["lookupPRByNumber()\nsrc/main/github/client/lookup/pr-number-lookup.ts"]
    Fn_Resolve -->|has branchName| Fn_BranchLookup["lookupPRByBranchName()\nsrc/main/github/client/lookup/pr-branch-lookup.ts"]
    Fn_BranchLookup -->|reads REST/GraphQL| Fn_RestBranch["getRestPRForBranch()\nsrc/main/github/client/lookup/pr-branch-lookup.ts"]
  end
```

Sources:
- [src/main/github/client/lookup/branch-lookup-resolution.ts:34-174]()
- [src/main/github/client/lookup/pr-branch-lookup.ts:135-199]()
- [src/main/github/client/lookup/pr-number-lookup.ts:65-191]()

---

## Implicit Default Branch Policies & Caching

To prevent false-positive PR associations on default branches (e.g. `main` or `master`), Orca enforces strict filtering policies via `createImplicitDefaultBranchPRPolicy` and repo default branch resolution [src/main/github/client/lookup/implicit-default-branch-pr.ts:34-70]().

- **Default Branch Resolution:** `getRepoDefaultBranchName` resolves the default base reference via Git execution, caching results with a 30-second TTL (`REPO_DEFAULT_BRANCH_CACHE_TTL_MS`) to protect against subprocess storms [src/main/source-control/repo-default-branch.ts:79-93]().
- **Non-Open Review Filtering:** `shouldHideNonOpenReviewOnDefaultBranch` hides closed, merged, or locked reviews when they coincide with the default branch unless explicitly linked [src/main/source-control/repo-default-branch.ts:153-183]().

Sources:
- [src/main/github/client/lookup/implicit-default-branch-pr.ts:34-70]()
- [src/main/source-control/repo-default-branch.ts:79-183]()

---

## GitHub State Management Slice (`GitHubSlice`)

The renderer process maintains its GitHub-related state using a Zustand slice defined in `src/renderer/src/store/slices/github.ts` [src/renderer/src/store/slices/github.ts:1-106](). This slice centralizes caching, request coordination, and mutation dispatching for PRs, issues, project views, checks, and comments.

### Cache Design and TTL

The slice manages multiple scoped caches:
- `prCache`: Stores Pull Request details and mergeability states [src/renderer/src/store/slices/github.ts:29-29]().
- `issueCache`: Stores Issue payloads [src/renderer/src/store/slices/github.ts:30-30]().
- `checksCache`: Stores CI/CD check suites and run results [src/renderer/src/store/slices/github.ts:31-31]().
- `commentsCache`: Stores PR and issue conversation threads [src/renderer/src/store/slices/github.ts:32-32]().

### Refresh State and Expiration

Active refreshes use sequence tokens (`prRefreshSequences` and `prRefreshStates`) to prevent race conditions. The `expireGitHubPRRefreshState` method manages token expiration, pruning stale or timed-out refresh states [src/renderer/src/store/slices/github.ts:45-74]().

### Persistence

On startup, `initGitHubCache` hydrates the store from disk via `window.api.cache.getGitHub()` [src/renderer/src/store/slices/github.ts:93-105](). Stale entries are evicted automatically using `evictStaleEntries` [src/renderer/src/store/slices/github.ts:98-98]().

Sources:
- [src/renderer/src/store/slices/github.ts:1-106]()

---

## Checks Panel & Polling Behavior

The `ChecksPanel` component provides the primary UI surface for inspecting PR status, reviewing CI checks, and triggering workflow actions.

### Polling, Pacing, and Backoff

Polling and backoff logic reside in the main process under `pr-refresh-coordinator.ts`:
- **Queue & Pacing:** `PRRefreshQueue` enqueues candidates, while `PRRefreshPacing` manages request rate limits and bursts.
- **Retry State:** `PRRefreshRetryState` implements exponential backoff for failed network or upstream errors.
- **Manual Refresh:** `refreshPRNow()` bypasses standard pacing queues to immediately query `resolvePRForBranchOutcome()`.

Sources:
- [src/renderer/src/components/right-sidebar/ChecksPanel.tsx:1-150]()
- [src/main/github/client/lookup/branch-lookup-resolution.ts:34-44]()

---

## PR Actions: Merge & Auto-Merge

Users can manage PR lifecycles directly from the `ChecksPanel` and source control views.

### Merge Operations and Mutations

- `mergePR()` executes the final merge operation supporting various strategies (merge, squash, rebase) [src/main/github/client.ts:32-32]().
- `setPRAutoMerge()` schedules auto-merging once required CI checks pass [src/main/github/client.ts:36-36]().
- Review interactions include `addPRReviewComment()` [src/main/github/client.ts:10-10](), `resolveReviewThread()` [src/main/github/client.ts:35-35](), and `requestPRReviewers()` [src/main/github/client.ts:33-33]().

```mermaid
graph LR
  subgraph "Natural Language Space"
    NL_Merge["'Merge PR' Click"]
    NL_AutoMerge["'Enable Auto-merge' Click"]
  end

  subgraph "Code Entity Space"
    NL_Merge -->|dispatches action| StoreAction["createPullRequestActions()\nsrc/renderer/store/slices/github.ts"]
    StoreAction -->|IPC message| IPC_Merge["github.mergePR\nsrc/main/ipc/github.ts"]
    IPC_Merge -->|calls| Fn_Merge["mergePR()\nsrc/main/github/client.ts"]
    
    NL_AutoMerge -->|dispatches action| StoreAction2["createPullRequestActions()\nsrc/renderer/store/slices/github.ts"]
    StoreAction2 -->|IPC message| IPC_Auto["github.setPRAutoMerge\nsrc/main/ipc/github.ts"]
    IPC_Auto -->|calls| Fn_Auto["setPRAutoMerge()\nsrc/main/github/client.ts"]

    Fn_Merge -->|spawns command| GhExec["ghExecFileAsync()\nsrc/main/git/command-runner/hosted-cli/gh-exec-file.ts"]
    Fn_Auto -->|spawns command| GhExec
  end
```

Sources:
- [src/main/github/client.ts:10-36]()
- [src/renderer/src/store/slices/github.ts:1-106]()

---

## GitHub/GitLab Item Dialogs and PR Page

Orca provides dedicated dialogs and full pages for inspecting work items across multiple repository origins.

### Item Dialogs and PR Diff Viewing

- **`GitHubItemDialog`:** Renders work item details, comments, and review threads.
- **`PRFilesCombinedDiffViewer`:** Manages virtualized combined diff views for pull request files, maintaining section load state, inline comments, and viewed checkboxes [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx:41-72]().

Sources:
- [src/renderer/src/components/github-item-dialog/inspect-pull-request/pr-files-combined-diff-viewer.tsx:41-183]()

---

# Page: Rich Markdown & Image Editors

# Rich Markdown & Image Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/src/assets/markdown-preview.css](src/renderer/src/assets/markdown-preview.css)
- [src/renderer/src/assets/rich-markdown-editor.css](src/renderer/src/assets/rich-markdown-editor.css)
- [src/renderer/src/components/markdown-github-callout.tsx](src/renderer/src/components/markdown-github-callout.tsx)
- [src/renderer/src/components/native-chat/markdown/native-chat-markdown.css](src/renderer/src/components/native-chat/markdown/native-chat-markdown.css)
- [src/renderer/src/components/sidebar/CommentMarkdown.parse-validity.test.tsx](src/renderer/src/components/sidebar/CommentMarkdown.parse-validity.test.tsx)
- [src/renderer/src/components/sidebar/CommentMarkdown.tsx](src/renderer/src/components/sidebar/CommentMarkdown.tsx)
- [src/renderer/src/components/sidebar/CommentMarkdown.unknown-html.test.tsx](src/renderer/src/components/sidebar/CommentMarkdown.unknown-html.test.tsx)
- [src/renderer/src/components/sidebar/comment-markdown-block-pipeline.tsx](src/renderer/src/components/sidebar/comment-markdown-block-pipeline.tsx)
- [src/renderer/src/components/sidebar/comment-markdown-element-renderers.tsx](src/renderer/src/components/sidebar/comment-markdown-element-renderers.tsx)
- [src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts](src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts)
- [src/renderer/src/components/sidebar/comment-markdown-word-fade.ts](src/renderer/src/components/sidebar/comment-markdown-word-fade.ts)
- [src/renderer/src/components/sidebar/markdown-top-level-blocks.ts](src/renderer/src/components/sidebar/markdown-top-level-blocks.ts)

</details>



The Orca editor panel supports a comprehensive suite of rich media editors and viewers that extend beyond the standard Monaco text editor. These editors facilitate robust Markdown authoring, real-time previewing, round-trip normalization, diff-aware views, code block widgets, and complex review workflows involving annotations and comments. Additionally, specialized viewers serve images, CSVs, Mermaid diagrams, and Jupyter notebooks. This page details the architecture, data flows, core components, and supporting hooks underlying the rich Markdown and image editing experience used throughout Orca's review, documentation, and chat flows.

---

## Rich Markdown Editor & Comment Pipelines

The rich Markdown rendering and authoring subsystems combine Tiptap/ProseMirror WYSIWYG surfaces with `CommentMarkdown` pipeline components used in sidebars, chat bubbles, and review dialogs.

### Implementation Details

- **Core Component**: `CommentMarkdown.tsx` orchestrates memoized markdown block parsing, custom element renderers, sanitize rules, and word-fade animations for streaming responses [src/renderer/src/components/sidebar/CommentMarkdown.tsx:1-247]().
- **Block Pipeline & Top-Level Splits**: `splitMarkdownTopLevelBlocks` in `markdown-top-level-blocks.ts` segments documents into top-level blocks (`MarkdownBlock`) to optimize re-renders during live text streaming, reusing settled blocks and tracking math or cross-block reference constraints [src/renderer/src/components/sidebar/markdown-top-level-blocks.ts:71-155]().
- **Memoized Pipelines**: `MemoizedMarkdown` in `comment-markdown-block-pipeline.tsx` caches parsed MDAST trees per block so streaming increments only parse and render the active tail [src/renderer/src/components/sidebar/comment-markdown-block-pipeline.tsx:18-54]().
- **Sanitization & Unknown HTML**: `remarkUnknownHtmlAsText` in `comment-markdown-unknown-html-as-text.ts` evaluates tag safety against `commentMarkdownAllowedTagNames`, rendering dangerous or unknown HTML tags (such as `<script>`) as literal text rather than stripping them entirely [src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts:1-80](). Verified by `CommentMarkdown.unknown-html.test.tsx` [src/renderer/src/components/sidebar/CommentMarkdown.unknown-html.test.tsx:1-27]().
- **GitHub Callouts**: `MarkdownGitHubCallout` renders advisory boxes (notes, tips, important, warning, caution) mapped from GitHub Markdown callout extensions [src/renderer/src/components/markdown-github-callout.tsx:1-76]().

### Review Mode Integration

This editor tightly integrates with Orca’s review infrastructure:

- Displays inline review comments anchored to text ranges, rendered as diff comment cards embedded in the editor view.
- Manages lifecycle and selection of review comments through `useRichMarkdownReviewController`, which orchestrates adding, modifying, and deleting diff comments within the editor context.
- Communicates with global store callbacks (`addDiffComment`, `updateDiffComment`, `deleteDiffComment`) to synchronize comment state across the UI.

### Diagram: Rich Markdown & Comment Pipeline Data Flow

```mermaid
graph TD
    CM_Comp["CommentMarkdown.tsx"]
    Block_Split["splitMarkdownTopLevelBlocks"]
    Memo_Markdown["MemoizedMarkdown"]
    Unknown_HTML["remarkUnknownHtmlAsText"]
    Element_Render["createCompactCommentMarkdownComponents"]
    Callout_Comp["MarkdownGitHubCallout"]

    CM_Comp -->|splits blocks via| Block_Split
    CM_Comp -->|sanitizes HTML via| Unknown_HTML
    CM_Comp -->|renders via| Memo_Markdown
    Memo_Markdown -->|uses components| Element_Render
    Element_Render -->|renders callouts via| Callout_Comp
```
Sources:
[src/renderer/src/components/sidebar/CommentMarkdown.tsx:1-247]()
[src/renderer/src/components/sidebar/markdown-top-level-blocks.ts:71-155]()
[src/renderer/src/components/sidebar/comment-markdown-block-pipeline.tsx:18-54]()
[src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts:1-80]()
[src/renderer/src/components/sidebar/CommentMarkdown.unknown-html.test.tsx:1-27]()
[src/renderer/src/components/markdown-github-callout.tsx:1-76]()

---

## Round-Trip Normalization & Diff-Aware Views

Orca guarantees lossless round-trip serialization between ProseMirror document nodes and raw Markdown source files via specialized codec and normalization modules tested extensively in `markdown-round-trip.test.ts`.

### Key Normalization Principles

- **Preservation of Inline and Block HTML**: Raw HTML tags inside paragraphs, MDX-like tags, block comments, and custom HTML attributes (such as `<details data-orca-toggle="heading-1">`) are preserved across edits without unintended canonicalization.
- **Three-Way Source Reconciliation**: Edits patch onto original source baselines rather than regenerating the entire document tree from scratch, preserving user-defined indentation, whitespace, and formatting styles in unmodified sections.
- **List and Toggle Repairs**: Empty lists, trailing paragraph nodes, and nested list items are automatically normalized on mount and during editing to prevent schema validation errors or dirty-state flagging.

Sources:
[src/renderer/src/components/editor/markdown-round-trip.test.ts:1-27]()
[src/renderer/src/components/editor/RichMarkdownEditor.tsx:78-84]()
[src/renderer/src/components/editor/rich-markdown-extensions.ts:41-44]()

---

## Markdown Preview, FrontMatter & CSS Assets

The `MarkdownPreview` component provides performant side-by-side Markdown rendering backed by modular styling in `markdown-preview.css`, `rich-markdown-editor.css`, and `native-chat-markdown.css`.

### Features

- The `MarkdownPreview` component serves as the entry point for rendering Markdown documents, orchestrating foundation, viewport, and annotation hooks.
- **FrontMatter & Document Routing**: Resolves source worktrees, relative paths, and opened edit files across multi-worktree contexts.
- **Search Highlighting**: Search hits within previews are painted using the CSS Custom Highlight API (`::highlight(markdown-preview-search-match)`), avoiding DOM mutation overhead [src/renderer/src/assets/markdown-preview.css:238-248]().
- **CSS Stylesheets**: `rich-markdown-editor.css` provides shell, toolbar, and annotation selection styling (`.rich-markdown-editor-shell`, `.rich-markdown-annotation-selection`) [src/renderer/src/assets/rich-markdown-editor.css:1-242](). `native-chat-markdown.css` establishes typography, inline code blocks, and word-fade transition rules (`@starting-style` opacity transitions) [src/renderer/src/components/native-chat/markdown/native-chat-markdown.css:1-92]().

Sources:
[src/renderer/src/assets/markdown-preview.css:238-248]()
[src/renderer/src/assets/rich-markdown-editor.css:1-242]()
[src/renderer/src/components/native-chat/markdown/native-chat-markdown.css:1-92]()

---

## Code Block Widgets & Details Blocks

Specialized widgets enhance code blocks and toggle sections within Markdown documents:

- **Code Block Lowlight (`RichMarkdownCodeBlockLowlight`)**: Integrates syntax highlighting using `lowlight` with common language definitions.
- **Position-Stable Node Views**: `RichMarkdownCodeBlock` utilizes `safeReactNodeViewRenderer` with position-stable updates (`positionStableNodeViewUpdate`) to prevent re-rendering code blocks when surrounding document edits shift their positions.
- **Interactive Details / Toggle Blocks**: `<details>` blocks support toggle headings at scales 1–5 (`heading-1` through `heading-5`), parsed and serialized cleanly via `details-markdown-html.ts`.

Sources:
[src/renderer/src/components/editor/rich-markdown-extensions.ts:43-95]()
[src/renderer/src/components/editor/details-markdown-html.ts:1-92]()

---

## Natural Language Space to Code Entity Space

### Diagram 1: Rich Markdown Authoring & Rendering Pipeline
This diagram maps conceptual editing features to their corresponding files and functions in the codebase.

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_WYSIWYG["WYSIWYG Markdown Authoring"]
    NL_RoundTrip["Round-Trip Normalization"]
    NL_CodeBlocks["Syntax Highlighted Code Blocks"]
    NL_Details["Collapsible Toggle Headings"]
  end

  subgraph "CodeEntitySpace"
    CE_Editor["RichMarkdownEditor.tsx"]
    CE_Codec["commitRichMarkdownSerialization"]
    CE_Lowlight["RichMarkdownCodeBlockLowlight"]
    CE_Details["details-markdown-html.ts"]
  end

  NL_WYSIWYG --> CE_Editor
  NL_RoundTrip --> CE_Codec
  NL_CodeBlocks --> CE_Lowlight
  NL_Details --> CE_Details
```
Sources:
[src/renderer/src/components/editor/RichMarkdownEditor.tsx]()
[src/renderer/src/components/editor/rich-markdown-extensions.ts]()
[src/renderer/src/components/editor/details-markdown-html.ts]()

### Diagram 2: Markdown Stream Pipeline & Sanitization
This diagram connects stream block segmentation and HTML sanitization to their underlying implementation files.

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    PR_Stream["Streaming Markdown Chunks"]
    PR_Sanitize["Unknown HTML Fallback"]
    PR_Callouts["GitHub Callout Blocks"]
  end

  subgraph "CodeEntitySpace"
    CE_Pipeline["markdown-top-level-blocks.ts"]
    CE_Unknown["comment-markdown-unknown-html-as-text.ts"]
    CE_Callout["markdown-github-callout.tsx"]
  end

  PR_Stream --> CE_Pipeline
  PR_Sanitize --> CE_Unknown
  PR_Callouts --> CE_Callout
```
Sources:
[src/renderer/src/components/sidebar/markdown-top-level-blocks.ts]()
[src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts]()
[src/renderer/src/components/markdown-github-callout.tsx]()

---

## Technical Summary

- Orca's rich Markdown editing utilizes Tiptap/ProseMirror with an extensive extension stack enabling task lists, tables, superscript links, local images, code blocks, and review annotations.
- Round-trip serialization preserves inline HTML, MDX tags, and collapsible details blocks without introducing diff noise.
- Markdown preview employs a modular hook architecture combined with CSS Custom Highlight search matching and stylesheet layers (`rich-markdown-editor.css`, `markdown-preview.css`, `native-chat-markdown.css`).
- Streaming markdown pipelines utilize block-level memoization (`markdown-top-level-blocks.ts`, `comment-markdown-block-pipeline.tsx`) and robust unknown HTML sanitization (`comment-markdown-unknown-html-as-text.ts`).
- Code block widgets use position-stable node views combined with lowlight syntax highlighting.
- All components integrate tightly with global Zustand slices for open files, edit buffers, and diff comments.

Sources:
[src/renderer/src/components/sidebar/CommentMarkdown.tsx]()
[src/renderer/src/components/sidebar/markdown-top-level-blocks.ts]()
[src/renderer/src/components/sidebar/comment-markdown-block-pipeline.tsx]()
[src/renderer/src/components/sidebar/comment-markdown-unknown-html-as-text.ts]()
[src/renderer/src/components/markdown-github-callout.tsx]()
[src/renderer/src/assets/rich-markdown-editor.css]()
[src/renderer/src/assets/markdown-preview.css]()
[src/renderer/src/components/native-chat/markdown/native-chat-markdown.css]()

---

# Page: Task Trackers: Linear, Jira & Integrations

# Task Trackers: Linear, Jira & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/focus-setting-read-baseline.txt](config/focus-setting-read-baseline.txt)
- [src/renderer/src/components/task-page/TaskPage.tsx](src/renderer/src/components/task-page/TaskPage.tsx)
- [src/renderer/src/components/task-page/use-task-page-global-effects.ts](src/renderer/src/components/task-page/use-task-page-global-effects.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)

</details>



This page details Orca's integration with external task tracking systems like Linear and Jira. It covers the architecture of these integrations, including how data is managed in the renderer process via Zustand slices, how the main process and remote runtime clients interact with Linear and Jira APIs through IPC and runtime RPC, the settings integration UI cards, and the tasks page surfaces and issue drawer/workspace components (`LinearItemDrawer`, `LinearIssueWorkspace`, `JiraIssueWorkspace`, and `TaskPage`) used to start work with linked context.

## Renderer Process: Zustand Slices for Linear & Jira

The renderer process manages the state for task tracking integrations using dedicated Zustand stores and slices initialized by `createLinearSlice` [src/renderer/src/store/slices/linear.ts:28-58]() and associated GitHub/Jira slices [src/renderer/src/store/slices/github.ts:28-40](). These slices coordinate connection status, issue caches, team lists, projects, and comment mutation queues.

### Slice Structures & State Composition

The `LinearSlice` contract [src/renderer/src/store/slices/linear.ts:18-18]() defines state shapes and actions:
- `linearStatus`: Connection status and viewer profile data (`connected`, `viewer`, `workspaces`).
- `linearStatusChecked`: Boolean indicating whether the connection probe has completed.
- Entity caches: `linearIssueCache`, `linearSearchCache`, `linearListCache`, `linearTeamCache`, `linearProjectCache`, and `linearCustomViewCache`.
- `linearListInvalidationToken`: Token used to invalidate cached issue and project lists [src/renderer/src/store/slices/linear.ts:43-43]().

Similarly, Jira integration state flows through runtime-aware read coordination (`getJiraReadIdentity`) and optimistic mutation queues (`enqueueJiraIssueMutation`) [src/renderer/src/components/JiraIssueWorkspace.tsx:23-46]().

```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        A[""AppStore State""] --> B[""Linear Slice Hook""]
    end
    subgraph "Code Entity Space"
        B --> C[""createLinearSlice()""]
        C --> D[""linearIssueCache""]
        C --> E[""linearStatus""]
        E --> F[""jiraStatus(settings)""]
        F --> G[""callRuntimeRpc() or window.api.jira""]
    end
    classDef default stroke:#000,fill:#fff;
```

**Diagram: Zustand Store Slice Composition for Task Trackers bridging Natural Language to Code Entities**

Sources:
- [src/renderer/src/store/slices/linear.ts:28-58]()
- [src/renderer/src/store/slices/github.ts:28-40]()
- [src/renderer/src/components/JiraIssueWorkspace.tsx:23-46]()

---

## Main Process: Linear and Jira Clients & IPC Handlers

The main process hosts the core logic for communicating with external APIs (Linear GraphQL and Jira REST/GraphQL endpoints) and exposes these capabilities to the renderer via Electron IPC handlers registered in `registerJiraHandlers()` [src/main/ipc/jira.ts:43-46]() and corresponding Linear IPC modules.

### Jira IPC Handlers & Parameter Normalization

IPC channels under the `jira:` namespace handle remote communication securely across the Electron bridge:
- `jira:connect`: Validates site URL, email, and API token, establishing authenticated sessions [src/main/ipc/jira.ts:44-62]().
- `jira:disconnect`: Clears active site states and resets preflight caches [src/main/ipc/jira.ts:64-67]().
- `jira:searchIssues`: Executes cancellable JQL searches via `JiraCancellableRequests` [src/main/ipc/jira.ts:85-103]().
- `jira:updateIssue`: Normalizes issue fields and dispatches updates through `updateIssue()` [src/main/ipc/jira.ts:193-202]().

```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        A[""Jira Search Action""] --> B[""jiraSearchIssuesForTarget()""]
    end
    subgraph "Code Entity Space"
        B --> C[""ipcRenderer.invoke('jira:searchIssues')""]
        C --> D[""registerJiraHandlers() in main/ipc/jira.ts""]
        D --> E[""searchRequests.run()""]
        E --> F[""searchIssues() in main/jira/issues.ts""]
    end
    classDef default stroke:#000,fill:#fff;
```

**Diagram: Jira IPC Handler Routing and Execution**

Sources:
- [src/main/ipc/jira.ts:43-167]()
- [src/renderer/src/runtime/runtime-jira-client.ts:121-149]()

---

## Runtime RPC & Provider Routing for Work Items

Orca supports remote runtime environments (such as SSH targets or daemon-managed remote servers). When an active remote environment is configured, Linear and Jira calls proxy through the Runtime RPC subsystem rather than local IPC.

### Target Resolution & Method Dispatch

The `runtime-jira-client.ts` module checks `getJiraRuntimeTarget(settings)` [src/renderer/src/runtime/runtime-jira-client.ts:28-76]() to determine whether to execute local IPC (`window.api.jira.*`) or remote calls via `callRuntimeRpc<T>()`.

```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        A[""Jira Issue Workspace Component""] --> B[""jiraUpdateIssueForTarget()""]
    end
    subgraph "Code Entity Space"
        B --> C[""getJiraRuntimeTarget(settings)""]
        C -- "kind === 'environment'" --> D[""callRuntimeRpc(target, 'jira.updateIssue', args)""]
        C -- "kind === 'local'" --> E[""window.api.jira.updateIssue(args)""]
        D --> F[""RuntimeRpcServer""]
        E --> G[""main/ipc/jira.ts""]
    end
    classDef default stroke:#000,fill:#fff;
```

**Diagram: Work Item Runtime RPC vs Local IPC Dispatch**

Sources:
- [src/renderer/src/runtime/runtime-jira-client.ts:65-119]()
- [src/main/ipc/jira.ts:193-202]()

---

## Settings Integration Cards

The `IntegrationsPane` component renders dedicated configuration cards for managing external service credentials and connection states.

### Integration Card Architecture

- `LinearIntegrationCard`: Manages Linear API keys, workspace selection, and connection testing flows [config/focus-setting-read-baseline.txt:53-53]().
- `JiraIntegrationCard`: Manages Jira Cloud or self-hosted site instances, API tokens, site verification tests, and explicit disconnect actions [config/focus-setting-read-baseline.txt:52-52]().

Both components integrate with `IntegrationCardShell` and `ProviderHostScopeControl` to clearly indicate whether credentials are stored locally on the client or synchronized with a managed remote runtime environment.

Sources:
- [config/focus-setting-read-baseline.txt:52-53]()
- [src/renderer/src/store/slices/github.ts:93-105]()

---

## Tasks Page Surfaces, Drawers & Workspaces

To inspect, edit, and initiate work items without leaving Orca, the application provides specialized drawer and modal workspace components coordinated by the top-level `TaskPage` orchestrator [src/renderer/src/components/task-page/TaskPage.tsx:44-86]().

### Global Effects and Lifecycle Management

The `useTaskPageGlobalEffects` hook manages critical event listeners, such as global keyboard shortcut handlers (`Escape` dismissal when no modal or input is active), and connection health checks (`checkLinearConnection`, `checkJiraConnection`, and `refreshPreflightStatus`) [src/renderer/src/components/task-page/use-task-page-global-effects.ts:4-118]().

### Jira Issue Workspace & Optimistic Mutations

The `JiraIssueWorkspace` component provides a sheet-based slide-over interface (`SheetContent`) for inspecting and updating Jira issues [src/renderer/src/components/JiraIssueWorkspace.tsx:34-190](). It coordinates:
- Comment authoring and optimistic injection via `useJiraIssueCommentSubmission` [src/renderer/src/components/JiraIssueWorkspace.tsx:84-94]().
- Field patch execution with rollback safety via `enqueueJiraIssueMutation` [src/renderer/src/components/JiraIssueWorkspace.tsx:128-141]().
- Reactive state updates synchronized through `useJiraIssueMutationState` [src/renderer/src/components/JiraIssueWorkspace.tsx:95-105]().

```mermaid
graph TD
    subgraph "UI Component Layer"
        A[""TaskPage""] --> B[""useTaskPageGlobalEffects()""]
        B --> C[""JiraIssueWorkspace""]
    end
    subgraph "Mutation & Queue Layer"
        C --> D[""enqueueJiraIssueMutation()""]
        D --> E[""jiraUpdateIssueForTarget()""]
    end
    subgraph "Persistence / API Layer"
        E --> F[""Runtime RPC / IPC Bridge""]
        F --> G[""Jira Backend""]
    end
    classDef default stroke:#000,fill:#fff;
```

**Diagram: Jira Issue Mutation and Optimistic Update Flow**

Sources:
- [src/renderer/src/components/task-page/TaskPage.tsx:44-86]()
- [src/renderer/src/components/task-page/use-task-page-global-effects.ts:4-118]()
- [src/renderer/src/components/JiraIssueWorkspace.tsx:34-182]()
- [src/renderer/src/runtime/runtime-jira-client.ts:106-120]()

---

# Page: Settings

# Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/content/docs/agents/native-chat.mdx](docs/site/content/docs/agents/native-chat.mdx)
- [docs/site/content/docs/settings.mdx](docs/site/content/docs/settings.mdx)
- [src/main/keybindings/keybinding-file-parser.ts](src/main/keybindings/keybinding-file-parser.ts)
- [src/main/keybindings/keybinding-file.test.ts](src/main/keybindings/keybinding-file.test.ts)
- [src/main/keybindings/keybinding-file.ts](src/main/keybindings/keybinding-file.ts)
- [src/main/keybindings/keybinding-service.test.ts](src/main/keybindings/keybinding-service.test.ts)
- [src/main/keybindings/keybinding-service.ts](src/main/keybindings/keybinding-service.ts)
- [src/main/persistence/persistence-cohort-and-identity-migration.test.ts](src/main/persistence/persistence-cohort-and-identity-migration.test.ts)
- [src/renderer/src/web/preload-api/web-keybinding-normalization.ts](src/renderer/src/web/preload-api/web-keybinding-normalization.ts)
- [src/renderer/src/web/preload-api/web-keybindings-api.ts](src/renderer/src/web/preload-api/web-keybindings-api.ts)
- [src/renderer/src/web/web-preload-api-keybindings.test.ts](src/renderer/src/web/web-preload-api-keybindings.test.ts)
- [src/shared/default-global-settings.ts](src/shared/default-global-settings.ts)
- [src/shared/global-settings-base.ts](src/shared/global-settings-base.ts)
- [src/shared/global-settings-types.ts](src/shared/global-settings-types.ts)
- [src/shared/keybindings/definitions-core-1.ts](src/shared/keybindings/definitions-core-1.ts)
- [src/shared/keybindings/definitions.ts](src/shared/keybindings/definitions.ts)
- [src/shared/keybindings/effective.ts](src/shared/keybindings/effective.ts)
- [src/shared/keybindings/formatting.ts](src/shared/keybindings/formatting.ts)

</details>



The Settings panel in Orca provides a centralized interface for configuring application behavior, appearance, terminal defaults, repository configurations, AI agents, and integration features. These settings are persisted locally through the main process persistence layer via `GlobalSettings` [src/shared/global-settings-types.ts:51-125](), ensuring durable storage and synchronization between the React renderer UI and the Electron main process.

---

## Configuration Architecture

Orca uses a unified `GlobalSettings` data structure [src/shared/global-settings-types.ts:51-125]() initialized with comprehensive defaults [src/shared/default-global-settings.ts:37-137]() to manage user preferences. The Settings UI organizes panes via navigation metadata and search indices, allowing users to filter settings via keyboard shortcuts and keyword matching [docs/site/content/docs/settings.mdx:5-32]().

### Settings Data Flow Pattern

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Settings UI & Store"]
        UI["SettingsPanel"]
        Store["useAppStore"]
        Nav["SettingsNavigationMetadata"]
        UI -->|"invokes action"| Store
        UI -->|"builds metadata"| Nav
    end

    subgraph CodeEntitySpace ["Code Entity Space: IPC & Persistence"]
        Store -->|"IPC request"| IPC["window.api.settings.update"]
        IPC -->|"ipcMain handle"| Persister["Store"]
        Persister -->|"atomic write"| Disk["orca-data.json"]
    end
```
Sources: [src/shared/global-settings-types.ts:51-125](), [src/shared/default-global-settings.ts:37-137]()

---

## Settings Panes Overview

Orca’s Settings UI is composed of specialized panes grouped by functional domains, covering capabilities, setup, workflows, interface preferences, and remote connections [docs/site/content/docs/settings.mdx:5-83]().

| Pane Group | Description | Key Sections |
| :--- | :--- | :--- |
| **Capabilities** | AI and Workflow features | `agents`, `orchestration`, `computer-use`, `voice`, `linear` |
| **Set Up** | Core application configuration | `orca-account`, `setup-guide`, `general`, `integrations`, `mobile` |
| **Workflows** | Developer productivity tools | `automations`, `artifacts`, `share-skills`, `floating-workspace`, `shortcuts` |
| **Interface** | Visual and UX preferences | `appearance`, `terminal`, `browser`, `notifications` |
| **Remote** | Connection and environment management | `ssh`, `servers`, `developer-permissions`, `advanced` |

Sources: [docs/site/content/docs/settings.mdx:5-83]()

---

## Appearance & General Settings

This pane governs preferences related to the general UI, themes, zoom, language selection, version display, update/restart behavior, and the experimental feature pane [docs/site/content/docs/settings.mdx:7-33](). Global defaults are defined in `buildDefaultSettings` [src/shared/default-global-settings.ts:23-36]().

For details on UI themes, zoom, language, version display, update/restart UX, and the experimental pane, see [Appearance & General Settings](#7.1).

Sources: [src/shared/default-global-settings.ts:23-36](), [docs/site/content/docs/settings.mdx:7-33]()

---

## Terminal & Repository Settings

The Terminal system allows deep configuration of integrated `xterm.js` instances, hook editors, worktree defaults, font weights, scrollback policies, and mobile pairing [docs/site/content/docs/settings.mdx:42-57]().

For details on terminal settings, repository configuration, hook editors, and the mobile pairing pane, see [Terminal & Repository Settings](#7.2).

Sources: [docs/site/content/docs/settings.mdx:42-57]()

---

## Agent & AI Settings

Manages agent platform settings, agent catalogs, skill discovery, managed account services (such as Claude and Codex integrations), and rate-limit displays [docs/site/content/docs/settings.mdx:58-73]().

For details, see [Agent & AI Settings](#7.3).

Sources: [docs/site/content/docs/settings.mdx:58-73]()

---

## Voice, Dictation, and Speech Models

This section covers speech subsystem configuration, model catalogs, STT worker architecture, and dictation UI preferences on desktop and mobile clients [src/shared/default-global-settings.ts:35]().

For details, see [Voice, Dictation, and Speech Models](#7.4).

Sources: [src/shared/default-global-settings.ts:35]()

---

## Developer Permissions & Security

Orca manages OS-level permissions required for developer tools, particularly on macOS. The permission subsystem tracks and requests access across multiple developer features via IPC handlers and notification hooks.

### Permission Lifecycle Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Developer Permissions UI"]
        UI["DeveloperPermissionsPane"]
        Notice["useMacosTccPromptNotice"]
        UI -->|"triggers permission request"| Req["requestPermission"]
    end

    subgraph CodeEntitySpace ["Code Entity Space: IPC & OS Primitives"]
        Req --> IPC["DeveloperPermissionsIpc"]
        IPC --> TCC["systemPreferences.askForMediaAccess"]
        IPC --> FDA["getMacosFullDiskAccessStatus"]
        Notice --> Sub["subscribeToMacosTccPromptNotice"]
        Sub --> Tally["macosTccPromptNoticeTracker"]
    end
```
Sources: [docs/site/content/docs/settings.mdx:5-83]()

---

## Onboarding Checklist

Orca includes a setup guide tracked via settings navigation metadata. This guide surfaces at the top of the Settings sidebar until all setup milestones are completed.

Sources: [docs/site/content/docs/settings.mdx:5-33]()

---

For in-depth technical details on each domain, please see the dedicated child pages:

- [Appearance & General Settings](#7.1)
- [Terminal & Repository Settings](#7.2)
- [Agent & AI Settings](#7.3)
- [Voice, Dictation, and Speech Models](#7.4)

Sources:
[src/shared/global-settings-types.ts:51-125](),
[src/shared/default-global-settings.ts:23-137](),
[docs/site/content/docs/settings.mdx:5-83]()

---

# Page: Appearance & General Settings

# Appearance & General Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/src/app-shell/appearance/use-app-theme-paint.ts](src/renderer/src/app-shell/appearance/use-app-theme-paint.ts)
- [src/renderer/src/app-shell/use-document-appearance.ts](src/renderer/src/app-shell/use-document-appearance.ts)
- [src/renderer/src/attention/unread/unread-badge-count-selector.ts](src/renderer/src/attention/unread/unread-badge-count-selector.ts)
- [src/renderer/src/attention/unread/unread-bucket-record-equality.ts](src/renderer/src/attention/unread/unread-bucket-record-equality.ts)
- [src/renderer/src/component-fixtures/component-fixture-explorer.tsx](src/renderer/src/component-fixtures/component-fixture-explorer.tsx)
- [src/renderer/src/components/browser-extension-install-dialog.tsx](src/renderer/src/components/browser-extension-install-dialog.tsx)
- [src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts](src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts](src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts)
- [src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts](src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts)
- [src/renderer/src/hooks/use-split-divider-setting.ts](src/renderer/src/hooks/use-split-divider-setting.ts)
- [src/renderer/src/main.tsx](src/renderer/src/main.tsx)
- [src/renderer/src/popout.tsx](src/renderer/src/popout.tsx)
- [src/renderer/src/space.tsx](src/renderer/src/space.tsx)
- [src/renderer/src/web/WebConnect.tsx](src/renderer/src/web/WebConnect.tsx)
- [src/renderer/src/web/main.tsx](src/renderer/src/web/main.tsx)
- [src/shared/default-global-settings.ts](src/shared/default-global-settings.ts)
- [src/shared/global-settings-base.ts](src/shared/global-settings-base.ts)
- [src/shared/global-settings-types.ts](src/shared/global-settings-types.ts)

</details>



This page details the configuration, persistence, and execution flow of global user preferences, interface themes, release channels, update/restart UX, typography, internationalization, and experimental capabilities within Orca.

---

## 1. Purpose and Scope

Orca’s configuration layer is organized around global settings models defined in `src/shared/global-settings-types.ts` and `src/shared/default-global-settings.ts`. These settings dictate UI themes, fonts, update policies, accessibility flags, and runtime defaults across the Electron main process, renderer app shell (`src/renderer/src/App.tsx`), popout windows (`src/renderer/src/popout.tsx`), and the web client (`src/renderer/src/web/main.tsx`).

Sources:
[src/shared/default-global-settings.ts:23-36]()
[src/shared/global-settings-types.ts:51-125]()

---

## 2. Global Settings Schema & Default Values

Global settings are assembled via `buildDefaultSettings()` which merges feature-specific modules into the comprehensive `GlobalSettings` type via `GlobalSettingsBase` [src/shared/default-global-settings.ts:23-36](), [src/shared/global-settings-base.ts:35-66]().

Key default parameters handled in `buildDefaultSettings`:
- Workspace configuration (`workspaceDir`, `nestWorkspaces`) [src/shared/default-global-settings.ts:38-41]()
- Appearance and themes (`theme`, `leftSidebarAppearanceMode`, `appIcon`) [src/shared/default-global-settings.ts:50-62]()
- Typography (`appFontFamily`, `terminalFontSize`, `terminalFontFamily`, `terminalFontWeight`) [src/shared/default-global-settings.ts:63-83]()
- Terminal runtime preferences (`terminalGpuAcceleration`, `terminalLigatures`, `terminalInlineImages`, `terminalCursorStyle`) [src/shared/default-global-settings.ts:90-97]()

```mermaid
graph TD
    subNat["Natural Language Space"]
    subCode["Code Entity Space"]

    subNat -->|"Initialize Default Settings"| A["buildDefaultSettings"]
    A -->|"Composes Base Groups"| B["GlobalSettingsBase"]
    B -->|"Produces Full Schema"| C["GlobalSettings"]
    C -->|"Hydrates State"| D["useAppStore"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Settings initialization flow from `buildDefaultSettings` to `useAppStore`.*

Sources:
[src/shared/default-global-settings.ts:23-137]()
[src/shared/global-settings-types.ts:51-125]()
[src/shared/global-settings-base.ts:35-66]()

---

## 3. Appearance & Theme Management

The UI appearance is managed by appearance hooks like `useAppThemePaint()` and `useDocumentAppearance()`, which synchronize document roots, code editor themes, and terminal color palettes.

### Theme Resolution and Painting

Orca supports three primary UI theme modes: `system`, `dark`, and `light`. The `useAppThemePaint()` hook resolves active dark/light states, reads registered plugin themes, and invokes `applyDocumentTheme()` or `applyPluginAppTheme()` [src/renderer/src/app-shell/appearance/use-app-theme-paint.ts:68-113]().

```mermaid
graph TD
    subNat["Natural Language Space"]
    subCode["Code Entity Space"]

    subNat -->|"User Selects Theme Mode"| A["useAppThemePaint"]
    A -->|"Reads Document Dark Theme"| B["useDocumentDarkTheme"]
    A -->|"Synthesizes Theme Artifact"| C["synthesizeTerminalAppTheme"]
    C -->|"Applies DOM Styles"| D["applyDocumentTheme"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Theme resolution and application pipeline in `useAppThemePaint`.*

Sources:
[src/renderer/src/app-shell/appearance/use-app-theme-paint.ts:68-113]()
[src/renderer/src/app-shell/use-document-appearance.ts:35-73]()

### Document Appearance Synchronization

The `useDocumentAppearance()` hook coordinates application font families, split divider settings, code editor themes, sidebar tints, and background video sync [src/renderer/src/app-shell/use-document-appearance.ts:35-73]().

Sources:
[src/renderer/src/app-shell/use-document-appearance.ts:35-174]()

---

## 4. UI Zoom, Typography, and Language

- **Zoom Levels**: Interface scaling controls adjust global zoom levels outside of terminal-specific font configurations via native application menus and store state.
- **Typography**: Configured via `appFontFamily` and `terminalFontFamily`, injected dynamically into `document.documentElement` styles [src/renderer/src/app-shell/use-document-appearance.ts:157-162]().
- **Language Selection**: Internationalization catalogs support multiple locales stored under `uiLanguage` [src/shared/default-global-settings.ts:60]().

Sources:
[src/shared/default-global-settings.ts:60-83]()
[src/renderer/src/app-shell/use-document-appearance.ts:157-162]()

---

## 5. Release Channels & Update Lifecycle

Orca supports multiple release channels (`stable`, `rc`, `hourly`, `daily`, `adhoc`) defined in shared release routing modules [src/shared/release-channel.ts:3-11](). Application updates are managed via `electron-updater` wrappers in the main process, synchronized through IPC bridges (`window.api.updater`).

Sources:
[src/shared/release-channel.ts:3-40]()

---

## 6. Experimental Pane & Global Settings Coordination

The experimental pane groups unreleased or beta features behind user toggles. Changes to settings in any window (such as popouts or secondary views) are synchronized in real-time via `window.api.settings.onChanged` listeners feeding into the Zustand store (`useAppStore`) [src/renderer/src/popout.tsx:60-95]().

Sources:
[src/renderer/src/popout.tsx:60-95]()

---

## 7. Code Entity Architecture

```mermaid
classDiagram
    class GlobalSettings {
        +string workspaceDir
        +string theme
        +boolean nestWorkspaces
        +string uiLanguage
        +string appFontFamily
        +number terminalFontSize
        +string terminalThemeDark
    }

    class useAppStore {
        +GlobalSettings settings
        +updateSettings(updates) void
        +hydrateWorkspaceSpaceFromCache() void
    }

    class useAppThemePaint {
        +string theme
        +boolean dark
        +boolean requestedDark
        +TerminalAppTheme appTheme
    }

    class useDocumentAppearance {
        +void syncThemeBackgroundVideo()
        +void paintCodeEditorColors()
    }

    GlobalSettings <|-- useAppStore : "stores active state"
    useAppThemePaint ..> useAppStore : "reads settings theme"
    useDocumentAppearance ..> useAppStore : "reads typography & opacity"
```
*Diagram 3: Class and hook architecture for global settings and appearance orchestration.*

Sources:
[src/shared/global-settings-types.ts:51-125]()
[src/renderer/src/app-shell/appearance/use-app-theme-paint.ts:53-113]()
[src/renderer/src/app-shell/use-document-appearance.ts:35-73]()

---

# Page: Terminal & Repository Settings

# Terminal & Repository Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/ipc/pty/ipc/spawn-env.ts](src/main/ipc/pty/ipc/spawn-env.ts)
- [src/main/ipc/pty/spawn-pane-env.ts](src/main/ipc/pty/spawn-pane-env.ts)
- [src/main/ipc/terminal-startup-color-query-replies.ts](src/main/ipc/terminal-startup-color-query-replies.ts)
- [src/main/jcode/hook-config.test.ts](src/main/jcode/hook-config.test.ts)
- [src/main/jcode/hook-config.ts](src/main/jcode/hook-config.ts)
- [src/main/jcode/hook-gate-script.test.ts](src/main/jcode/hook-gate-script.test.ts)
- [src/main/jcode/hook-service.test.ts](src/main/jcode/hook-service.test.ts)
- [src/main/jcode/hook-service.ts](src/main/jcode/hook-service.ts)
- [src/main/jcode/hook-settings.ts](src/main/jcode/hook-settings.ts)
- [src/renderer/src/i18n/locales/de.json](src/renderer/src/i18n/locales/de.json)
- [src/renderer/src/i18n/locales/en.json](src/renderer/src/i18n/locales/en.json)
- [src/renderer/src/i18n/locales/es.json](src/renderer/src/i18n/locales/es.json)
- [src/renderer/src/i18n/locales/fr.json](src/renderer/src/i18n/locales/fr.json)
- [src/renderer/src/i18n/locales/ja.json](src/renderer/src/i18n/locales/ja.json)
- [src/renderer/src/i18n/locales/ko.json](src/renderer/src/i18n/locales/ko.json)
- [src/renderer/src/i18n/locales/pt.json](src/renderer/src/i18n/locales/pt.json)
- [src/renderer/src/i18n/locales/ru.json](src/renderer/src/i18n/locales/ru.json)
- [src/renderer/src/i18n/locales/tr.json](src/renderer/src/i18n/locales/tr.json)
- [src/renderer/src/i18n/locales/zh-Hant.json](src/renderer/src/i18n/locales/zh-Hant.json)
- [src/renderer/src/i18n/locales/zh.json](src/renderer/src/i18n/locales/zh.json)

</details>



This page covers the technical implementation of terminal configuration (font, size, scrollback, theme), repository configuration, hook editors, new-workspace defaults, and the mobile pairing pane. It bridges renderer UI components, Zustand stores, and main-process Electron services.

---

## Terminal Settings

Terminal settings control the embedded `xterm.js` terminal emulator and its underlying `node-pty` process integration. These settings reside within `GlobalSettings` [src/renderer/src/components/settings/TerminalPane.tsx:35-51]() and sync across the renderer and main process.

### Configuration Aspects
- **Font & Size**: Configured via `terminalFontFamily`, `terminalFontSize`, and `terminalFontWeight`. Platform-specific fallbacks apply (e.g., `"SF Mono"` on macOS, `"Consolas"` on Windows) [src/renderer/src/components/settings/TerminalPane.tsx:53-78]().
- **Scrollback Buffer**: Managed through `terminalScrollbackRows` (default 5,000 lines), toggleable via preset or custom modes [src/renderer/src/components/settings/TerminalPane.tsx:37-38]().
- **Theme & Appearance**: Supported via `terminalThemeDark` and `terminalThemeLight`. Opacity, cursor styles, blinking, and font ligatures are composed via `terminal-appearance` utilities [src/renderer/src/components/settings/TerminalAppearanceSection.tsx:15-100]().
- **Interaction Behavior**: Includes right-click paste (`terminalRightClickToPaste`), clipboard on select, and OSC 52 remote clipboard writes [src/renderer/src/components/settings/TerminalPane.tsx:15-25]().

### Implementation & Data Flow

```mermaid
graph TD
    TerminalPane["TerminalPane.tsx"] -->|TerminalSettingsModel| ZustandStore["useAppStore"]
    TerminalAppearanceSection["TerminalAppearanceSection.tsx"] -->|ThemeState| ZustandStore
    ZustandStore -->|persistSettings| Store["Store (orca-data.json)"]
    ZustandStore -->|applyOptions| XtermInstance["xterm.js Instance"]
    XtermInstance --> NodePty["node-pty PTY Service"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Terminal Settings configuration flow.*

Sources:
[src/renderer/src/components/settings/TerminalPane.tsx:34-78](),
[src/renderer/src/components/settings/terminal-search.ts:1-25](),
[src/shared/default-global-settings.ts:100-120]()

---

## Repository Settings & Hook Editor

Repository settings configure individual Git or folder repositories, including badge colors, icon pickers, default branches, worktree defaults, and WSL/Windows runtime preferences [src/renderer/src/components/settings/RepositoryPane.tsx:38-71]().

### Key Features
- **Badge Colors & Icons**: Stored per project/repo to identify repositories across sidebars and worktree cards [src/renderer/src/components/settings/RepositoryPane.tsx:21-23]().
- **Worktree Defaults**: Base branch strategies and prefix settings combine with global worktree settings [src/renderer/src/components/settings/RepositoryWorktreeDefaultsSection.tsx:15-32]().
- **Project Removal**: Protected by confirmation workflows and state cascades cleaning associated project objects [src/renderer/src/components/settings/RepositoryPane.tsx:119-154]().

### Hook Editor UX & Hook Settings
- **Lifecycle Hooks**: Repositories support declarative lifecycle hooks (`setup`, `archive`) via `orca.yaml` or local overrides (`RepoHookSettings`) [src/renderer/src/components/settings/RepositoryHooksSection.tsx:1-15]() [src/main/hooks.ts:119-131](). Managed handlers like `JcodeHookService` handle hook script deployment and event routing [src/main/jcode/hook-service.ts:1-35]() [src/main/jcode/hook-gate-script.test.ts:16-32]().
- **Policies**: Execution policies include `ask`, `run-by-default`, and `skip-by-default` [src/renderer/src/lib/new-workspace.ts:145-184]().

#### Repository Settings Data Flow

```mermaid
graph TD
    RepositoryPane["RepositoryPane.tsx"] -->|updateRepo| RepoUpdate["createRepoUpdateActions"]
    RepositoryHooksSection["RepositoryHooksSection.tsx"] -->|hookSettings updates| RepositoryPane
    RepositoryWorktreeDefaultsSection["RepositoryWorktreeDefaultsSection.tsx"] -->|worktree defaults| RepositoryPane
    RepoUpdate --> MainStore["Store (orca-data.json)"]
    MainStore -->|read orca.yaml| HooksParser["hooks.ts:parseOrcaYaml"]
    HooksParser --> JcodeHookService["JcodeHookService"]
```
*Diagram 2: Bridging repository UI components to backing configuration parsers and hook services.*

Sources:
[src/renderer/src/components/settings/RepositoryPane.tsx:38-160](),
[src/renderer/src/components/settings/RepositoryHooksSection.tsx:1-50](),
[src/main/hooks.ts:119-138](),
[src/main/jcode/hook-service.ts:1-35]()

---

## New Workspace Defaults

New workspaces leverage repository settings and global configuration to pre-populate environment contexts and agent execution plans [src/renderer/src/lib/new-workspace.ts:55-86]().

- **Default Tabs & Setup**: `orca.yaml` defines `defaultTabs` and `scripts.setup`, parsed via `getSetupConfig()` to run shell commands or spawn terminal tabs on initialization [src/renderer/src/lib/new-workspace.ts:61-86,145-184]().
- **Issue Templates**: Fallbacks like `DEFAULT_ISSUE_COMMAND_TEMPLATE` (`Complete {{artifact_url}}`) interpolate linked work items into agent prompts [src/renderer/src/lib/new-workspace.ts:53-54,93-106]().

Sources:
[src/renderer/src/lib/new-workspace.ts:55-184]()

---

## Mobile Pairing Pane & Mobile Settings

The mobile pairing pane (`MobilePane.tsx`) and `MobileSettingsPane.tsx` permit users to connect the mobile companion app to the desktop host for remote terminal streaming and companion features [src/renderer/src/components/settings/MobilePane.tsx:31-40]() [src/renderer/src/components/settings/MobileSettingsPane.tsx:17-98]().

### Key Features
- **QR Code Generation**: Minting pairing offerings via `window.api.mobile.getPairingQR()` [src/renderer/src/components/settings/MobilePane.tsx:33-40]() [src/renderer/src/components/mobile/MobilePage.tsx:92-106]().
- **Network Interface Selection**: Binds pairing to specific LAN IP addresses, VPNs, or Tailscale interfaces [src/renderer/src/components/settings/MobilePane.tsx:42-44,105-116]().
- **Connection Modes**: Supports `automatic` (relay fallback) and `local-only` modes [src/renderer/src/components/settings/MobilePane.tsx:47-48]().
- **Device Management**: Revocation of runtime access grants for paired devices [src/renderer/src/components/settings/MobilePane.tsx:64-69]().
- **App Store & APK Distribution**: Links directly to public App Store channels, TestFlight previews, and pinned APK assets via `mobile-platform-copy.ts` [src/renderer/src/components/settings/MobileSettingsPane.tsx:38-62]() [src/renderer/src/components/mobile/mobile-platform-copy.ts:12-19]().

#### Mobile Pairing Data Flow

```mermaid
graph TD
    MobilePane["MobilePane.tsx"] -->|getPairingQR| IpcMain["ipcMain"]
    MobileSettingsPane["MobileSettingsPane.tsx"] -->|updateSettings| ZustandStore["useAppStore"]
    IpcMain -->|rpcServer.createMobilePairingOffer| RpcServer["OrcaRuntimeRpcServer"]
    RpcServer -->|encode| MobilePairingQr["mobile-pairing-qr.ts"]
    MobilePane -->|listRuntimeAccessGrants| IpcMain
    IpcMain --> DeviceRegistry["device-registry.ts"]
```
*Diagram 3: Mobile pairing architecture linking UI controls to RPC and device registry logic.*

Sources:
[src/renderer/src/components/settings/MobilePane.tsx:31-145](),
[src/renderer/src/components/settings/MobileSettingsPane.tsx:17-98](),
[src/renderer/src/components/mobile/MobilePage.tsx:27-106](),
[src/renderer/src/components/mobile/mobile-platform-copy.ts:1-19]()

---

## References

- **Terminal Settings**: [src/renderer/src/components/settings/TerminalPane.tsx:34-78](), [src/renderer/src/components/settings/terminal-search.ts:1-25]()
- **Repository Settings**: [src/renderer/src/components/settings/RepositoryPane.tsx:38-160](), [src/main/hooks.ts:119-138]()
- **New Workspaces**: [src/renderer/src/lib/new-workspace.ts:55-184]()
- **Mobile Pairing**: [src/renderer/src/components/settings/MobilePane.tsx:31-145](), [src/renderer/src/components/settings/MobileSettingsPane.tsx:17-98](), [src/renderer/src/components/mobile/MobilePage.tsx:27-106]()

---

# Page: Agent & AI Settings

# Agent & AI Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ast-grep/rules/claude-chat-entrypoint.yml](config/ast-grep/rules/claude-chat-entrypoint.yml)
- [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs](config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs)
- [docs/site/content/docs/cli/computer-use.mdx](docs/site/content/docs/cli/computer-use.mdx)
- [native/computer-use-linux/runtime.py](native/computer-use-linux/runtime.py)
- [native/computer-use-linux/runtime_accessibility_bus_test.py](native/computer-use-linux/runtime_accessibility_bus_test.py)
- [native/computer-use-linux/runtime_keyboard_test.py](native/computer-use-linux/runtime_keyboard_test.py)
- [native/computer-use-linux/runtime_render_test.py](native/computer-use-linux/runtime_render_test.py)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift)
- [native/computer-use-windows/runtime.ps1](native/computer-use-windows/runtime.ps1)
- [skill-guides/orca-computer-use.md](skill-guides/orca-computer-use.md)
- [src/cli/computer/computer-format.ts](src/cli/computer/computer-format.ts)
- [src/cli/skills/bundled-skill-guides.ts](src/cli/skills/bundled-skill-guides.ts)
- [src/cli/specs/computer.ts](src/cli/specs/computer.ts)
- [src/main/acp/discovery/acp-model-catalog-probe.ts](src/main/acp/discovery/acp-model-catalog-probe.ts)
- [src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts](src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts](src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts)
- [src/main/claude/structured/launch/claude-structured-child-env.ts](src/main/claude/structured/launch/claude-structured-child-env.ts)
- [src/main/codex/app-server/codex-app-server-session.ts](src/main/codex/app-server/codex-app-server-session.ts)
- [src/main/codex/structured/catalog/codex-model-catalog-probe.test.ts](src/main/codex/structured/catalog/codex-model-catalog-probe.test.ts)
- [src/main/codex/structured/catalog/codex-model-catalog-probe.ts](src/main/codex/structured/catalog/codex-model-catalog-probe.ts)
- [src/main/codex/structured/catalog/codex-project-config-isolation.ts](src/main/codex/structured/catalog/codex-project-config-isolation.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.ts)
- [src/main/computer/desktop-script/desktop-script-provider-client.ts](src/main/computer/desktop-script/desktop-script-provider-client.ts)
- [src/main/computer/desktop-script/desktop-script-provider-types.ts](src/main/computer/desktop-script/desktop-script-provider-types.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts](src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts)
- [src/main/daemon/pty-subprocess/spawn-environment.ts](src/main/daemon/pty-subprocess/spawn-environment.ts)
- [src/main/ipc/pty/host-env/assembly.ts](src/main/ipc/pty/host-env/assembly.ts)
- [src/main/ipc/pty/host-env/opencode-config.ts](src/main/ipc/pty/host-env/opencode-config.ts)
- [src/main/ipc/pty/host-env/opencode-hook-installation.test.ts](src/main/ipc/pty/host-env/opencode-hook-installation.test.ts)
- [src/main/ipc/pty/host-env/pi-agent.ts](src/main/ipc/pty/host-env/pi-agent.ts)
- [src/main/ipc/pty/managed-data-account-spawn-environment.test.ts](src/main/ipc/pty/managed-data-account-spawn-environment.test.ts)
- [src/main/ipc/pty/spawn-options-assembly.ts](src/main/ipc/pty/spawn-options-assembly.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-account-list.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-account-list.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-discovery.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-discovery.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-fingerprint.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-fingerprint.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-listing-waiters.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-listing-waiters.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-lookup.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-lookup.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-models.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-models.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-scope.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-scope.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-service-contract.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-service-contract.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-snapshot.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-snapshot.ts)
- [src/main/providers/local-pty/local-pty-spawn-environment.ts](src/main/providers/local-pty/local-pty-spawn-environment.ts)
- [src/main/runtime/agent-session/environment/structured-agent-shell-environment-catalog.test.ts](src/main/runtime/agent-session/environment/structured-agent-shell-environment-catalog.test.ts)
- [src/main/runtime/agent-session/environment/structured-agent-shell-environment.ts](src/main/runtime/agent-session/environment/structured-agent-shell-environment.ts)
- [src/main/runtime/agent-session/installation/runtime-structured-agent-host.ts](src/main/runtime/agent-session/installation/runtime-structured-agent-host.ts)
- [src/main/runtime/agent-session/installation/structured-agent-runtime-metadata.ts](src/main/runtime/agent-session/installation/structured-agent-runtime-metadata.ts)
- [src/main/runtime/agent-session/installation/structured-agent-runtime-registration-types.ts](src/main/runtime/agent-session/installation/structured-agent-runtime-registration-types.ts)
- [src/main/runtime/agent-session/launch/structured-agent-availability.ts](src/main/runtime/agent-session/launch/structured-agent-availability.ts)
- [src/main/runtime/agent-session/launch/structured-agent-launch-support.ts](src/main/runtime/agent-session/launch/structured-agent-launch-support.ts)
- [src/main/runtime/session-tabs/structured-session-account-home.ts](src/main/runtime/session-tabs/structured-session-account-home.ts)
- [src/shared/agent-launch/startup/parent-agent-session-env.ts](src/shared/agent-launch/startup/parent-agent-session-env.ts)
- [tests/e2e/computer-windows-background.e2e.ts](tests/e2e/computer-windows-background.e2e.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.ts](tests/e2e/helpers/windows-semantic-controls-fixture.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1](tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1)

</details>



The Agent & AI Settings subsystem in Orca manages the configuration, runtime environment selection, skill discovery and installation, managed account integrations, and usage/rate-limit displays for AI agents. It provides a unified platform for handling multiple AI providers such as Codex, Claude, Gemini, and others by coordinating managed account services, runtime selection (host vs. WSL on Windows), skill installation UX via PTY terminals, and comprehensive usage reporting surfaced in both Settings UI and Status Bar.

---

## Agents Configuration (`AgentsPane`)

The `AgentsPane` React component is the central UI surface for configuring AI agents [src/renderer/src/components/settings/AccountsPane.tsx](). It supports:

- **Agent detection and catalog**: Detects installed TUI (terminal UI) agents locally or scoped to a remote runtime.
- **Runtime selection on Windows**: Enables choice between native Windows host vs. WSL distro for agent execution.
- **Agent enable/disable toggles**: Controls which agents are enabled, and command overrides.
- **User-focused settings**: Exposes controls like keeping the computer awake during agent runs.

### Agent Catalog and Detection

Orca maintains a catalog of supported AI agents with detailed metadata specifying prompt injection methods, detection criteria, and UI details:

- Prompt injection modes are defined by `AgentPromptInjectionMode` [src/shared/tui-agent-config.ts:4-11]() and include:
  - `argv`: prompt passed as process argument.
  - `flag-prompt`: dedicated prompt flag after launch.
  - `stdin-after-start`: interactive stdin input.
  
- Each agent is identified with default executable names and fallback commands for detection on the system PATH, defined in `TuiAgentConfig` [src/shared/tui-agent-config.ts:27-162]() and resolved via `resolveTuiAgentConfig` [src/shared/tui-agent-config.ts:19-25](). For example, `claude` uses `detectCmd: 'claude'` and `promptInjectionMode: 'argv'` [src/shared/tui-agent-config.ts:28-35](). `codex` also uses `argv` injection but has specific `windowsInputRecordPasteNewline` and `preflightTrust` settings [src/shared/tui-agent-config.ts:64-72]().

- UI metadata for agents, such as `label`, `cmd`, `iconUrl`, `faviconDomain`, and `homepageUrl`, is defined in `AgentCatalogEntry` [src/renderer/src/lib/agent-catalog.tsx:19-31]() and populated by `getAgentCatalog` [src/renderer/src/lib/agent-catalog.tsx:33](). Mobile companion shares matching fallback definitions via `MOBILE_TUI_AGENT_AUTO_PICK_ORDER` and `MOBILE_TUI_AGENT_FAVICON_DOMAINS` [mobile/src/tasks/mobile-tui-agents.ts:13-55]().

The detection system uses detection hooks which consider the selected runtime environment (`local` vs. `runtime` with environmentId) for precision detection. Agent detection logic also involves `TuiAgentDetectionRuntime` [src/shared/tui-agent-config.ts:10]() to specify unsupported runtimes for certain agents, like `claude-agent-teams` not being supported on `win32` or `wsl` [src/shared/tui-agent-config.ts:43]().

Diagram: Agent Detection & Catalog Resolution (Natural Language Space to Code Entity Space)
```mermaid
graph TD
  UI["AccountsPane"] -->|callsHooks| Hooks["useDetectedAgents"]
  Hooks -->|reads| Settings["GlobalSettings"]
  Hooks -->|calls| Detection["resolveTuiAgentConfig"]
  Detection -->|returns| Config["TUI_AGENT_CONFIG"]
  UI -->|renders| Catalog["getAgentCatalog"]

  subgraph CodeEntitySpace
    AccountsPane["src/renderer/src/components/settings/AccountsPane.tsx"]
    resolveTuiAgentConfig["src/shared/tui-agent-config.ts:19"]
    TUI_AGENT_CONFIG["src/shared/tui-agent-config.ts:27"]
    getAgentCatalog["src/renderer/src/lib/agent-catalog.tsx:33"]
  end
```
Sources:
[src/shared/tui-agent-config.ts:4-11]()
[src/shared/tui-agent-config.ts:19-25]()
[src/shared/tui-agent-config.ts:27-162]()
[src/shared/tui-agent-config.ts:28-35]()
[src/shared/tui-agent-config.ts:43]()
[src/shared/tui-agent-config.ts:64-72]()
[src/renderer/src/lib/agent-catalog.tsx:19-31]()
[src/renderer/src/lib/agent-catalog.tsx:33]()
[mobile/src/tasks/mobile-tui-agents.ts:13-55]()
[src/shared/tui-agent-config.ts:10]()

---

## Agent Skill Setup (`AgentSkillSetupPanel`)

AI agents can be augmented with specialized "skills" that extend capabilities into desktop automation, web browser control, remote operations, etc. Skills live as CLI tools managed per runtime environment.

### CLI Registration & Runtime Setup

Each skill requires the Orca CLI installed in the respective runtime environment:

- `ensureOrcaCliAvailableForAgentSkillTerminal` ensures the CLI is available and registered in native runtimes [src/renderer/src/components/settings/CliSection.tsx:13-15]().
- For Windows WSL runtimes, WSL CLI availability is registered inside WSL distros [src/renderer/src/components/settings/CliSkillRuntimeSetup.tsx]() via `buildSkillCommandForRuntime` [src/renderer/src/components/settings/CliSkillRuntimeSetup.tsx:81-100]().

This ensures skill commands invoked by the UI or PTY terminal execute correctly. The `CliSection` component manages the Orca CLI installation status and provides UI for installation and updates [src/renderer/src/components/settings/CliSection.tsx:75-190]().

### Skill Installation Flow

Skill installation is performed via an interactive terminal session driven by the Orca CLI.

- The `AgentSkillSetupPanel` component [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:21-55]() manages a terminal UI component (`OnboardingInlineCommandTerminal`) that spawns a PTY running the install command asynchronously [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:62-63]().
- The `openSetupTerminal` function handles the logic for opening the terminal, setting up snapshots via `createTerminalSnapshot`, and managing readiness states [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:82-112]().
- The UI streams installation progress and allows recheck or update triggers after installation. The `handleSetupCommandFinished` callback processes the exit code from the terminal command and triggers surface rechecks [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:115-129]().
- Terminal exit codes are tracked to detect success or failure of the install command and refresh UI state.
- Installation and update labels are customizable via `installLabel` and `installedInstallLabel` props [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:47-48](), and the panel exposes copy-to-clipboard features for the install command [src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:185-189]().
- The `useInstalledAgentSkill` hook [src/renderer/src/hooks/useInstalledAgentSkills.ts:115-120]() is used to determine the installation status of a skill, providing `installed`, `loading`, and `error` states [src/renderer/src/hooks/useInstalledAgentSkills.ts:48-60]().

Diagram: Skill Installation & Discovery Flow (Natural Language Space to Code Entity Space)
```mermaid
sequenceDiagram
    participant UI as "AgentSkillSetupPanel"
    participant API as "window.api.cli"
    participant Main as "CliService"
    participant PTY as "OnboardingInlineCommandTerminal"

    UI->>API: getInstallStatus()
    API->>Main: handleGetInstallStatus()
    Main-->>UI: "not_installed"
    
    UI->>UI: openSetupTerminal()
    UI->>PTY: render(command, worktreeId)
    Note over PTY: Spawns PTY, runs "orca skill install ..."
    PTY-->>UI: stream output to inline terminal
    
    loop Skill Status Check
        UI->>Hooks: useInstalledAgentSkill()
        Hooks->>Main: discoverInstalledAgentSkills()
        Main-->>Hooks: SkillDiscoveryResult
        Hooks-->>UI: { installed: true }
    end
    UI->>UI: update UI to "Installed"

    subgraph CodeEntitySpace
        AgentSkillSetupPanel["src/renderer/src/components/settings/AgentSkillSetupPanel.tsx"]
        CliSection["src/renderer/src/components/settings/CliSection.tsx"]
        useInstalledAgentSkills["src/renderer/src/hooks/useInstalledAgentSkills.ts"]
    end
```
Sources:
[src/renderer/src/components/settings/CliSection.tsx:13-15]()
[src/renderer/src/components/settings/CliSkillRuntimeSetup.tsx]()
[src/renderer/src/components/settings/CliSkillRuntimeSetup.tsx:81-100]()
[src/renderer/src/components/settings/CliSection.tsx:75-190]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:21-55]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:62-63]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:82-112]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:115-129]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:47-48]()
[src/renderer/src/components/settings/AgentSkillSetupPanel.tsx:185-189]()
[src/renderer/src/hooks/useInstalledAgentSkills.ts:115-120]()
[src/renderer/src/hooks/useInstalledAgentSkills.ts:48-60]()

---

## Managed AI Accounts & Rate Limit Services

Orca integrates credential and usage management for multiple managed AI providers including Claude, Codex, Gemini, Kimi, Grok, MiniMax, and OpenCode Go.

### Claude Runtime Authentication Service

- Manages Claude credentials scoped per runtime environment (host or WSL) [src/main/claude-accounts/runtime-auth-service.ts]().
- On macOS, stores credentials in user keychain scoped to runtime home directory to avoid CLI conflicts.
- Supports injecting credentials as encoded environment variables and installs inside WSL filesystems if needed [src/main/claude-accounts/service.ts]().
- Proactively refreshes OAuth tokens to maintain live sessions.

### Codex Hook and Trust Management

- Codex requires trusted lifecycle hooks to be declared in its `config.toml` [src/main/codex/config-toml-trust.ts]().
- Orca generates trusted hashes and applies them by editing the `config.toml` file byte-wise to add or replace `trusted_hash` entries under the hooks section.
- The service writes JSON hook files (`permissions_request.json`, `post_tool_use.json`) to enable Orca to receive webhook callbacks for Codex events [src/main/codex/hook-service.ts]().

### Rate Limit Service

- `fetchCodexRateLimits` centralizes polling AI providers’ usage and quota endpoints in the main process [src/main/rate-limits/codex-fetcher.ts:159-172]().
- It caches results, debounces refreshes, and handles transient errors or throttled responses via `fetchViaRpc` [src/main/rate-limits/codex-fetcher.ts:85-115]() and backend usage queries [src/main/rate-limits/codex-fetcher.ts:143-157]().
- Updated usage snapshots are pushed via IPC to all renderer windows to update UI surfaces.

```mermaid
graph TD
  AccountsUI["AccountsPane"] -->|triggers| Fetcher["fetchCodexRateLimits"]
  Fetcher -->|checksAuth| AuthPresence["probeCodexAuthPresence"]
  Fetcher -->|spawnsRpc| SpawnWorker["spawnProcessOnWorkerThread"]
  Fetcher -->|queriesBackend| Backend["fetchCodexRateLimitsViaBackend"]
  Backend -->|returns| Limits["ProviderRateLimits"]

  subgraph CodeEntitySpace
    AccountsPane["src/renderer/src/components/settings/AccountsPane.tsx"]
    fetchCodexRateLimits["src/main/rate-limits/codex-fetcher.ts:159"]
    fetchViaRpc["src/main/rate-limits/codex-fetcher.ts:85"]
    fetchBackendUsage["src/main/rate-limits/codex-fetcher.ts:143"]
  end
```
Sources:
[src/main/claude-accounts/runtime-auth-service.ts]()
[src/main/claude-accounts/service.ts]()
[src/main/codex/hook-service.ts]()
[src/main/codex/config-toml-trust.ts]()
[src/main/rate-limits/codex-fetcher.ts:85-115]()
[src/main/rate-limits/codex-fetcher.ts:143-157]()
[src/main/rate-limits/codex-fetcher.ts:159-172]()
[src/renderer/src/components/settings/AccountsPane.tsx]()

---

## Specialized Settings Panes for Agent Skills and Orchestration

Orca includes additional panes for managing skill-specific flows and agent orchestration:

- **Browser Use Pane**: Manages setup of the `browser-use` skill for Chromium and Firefox browsers including skill CLI install and native cookie import [src/renderer/src/components/settings/BrowserUsePane.tsx]().
- **Orchestration Pane**: Enables the `orca-orchestration` skill, providing UI for lifecycle and readiness monitoring of agent orchestration tasks [src/renderer/src/components/settings/OrchestrationPane.tsx](). The `ORCHESTRATION_SKILL_NAME` constant is used to identify this skill [src/renderer/src/hooks/useInstalledAgentSkills.ts:9]().
- **Computer Use Pane**: Manages desktop automation skills with permission checks (e.g., macOS accessibility) and native helper installation [src/renderer/src/components/settings/ComputerUsePane.tsx]().
- **Mobile Emulator Agent Control Row**: Provides controls for agents interacting with mobile emulators [src/renderer/src/components/settings/MobileEmulatorAgentControlRow.tsx]().

These panes use the `AgentSkillSetupPanel` and related UI patterns for terminal-driven install commands and status feedback.

Sources:
[src/renderer/src/components/settings/BrowserUsePane.tsx]()
[src/renderer/src/components/settings/OrchestrationPane.tsx]()
[src/renderer/src/hooks/useInstalledAgentSkills.ts:9]()
[src/renderer/src/components/settings/ComputerUsePane.tsx]()
[src/renderer/src/components/settings/MobileEmulatorAgentControlRow.tsx]()

---

## Agent Detection and Status in Terminal Tabs

Orca actively detects and displays the status of AI agents running within terminal tabs. This involves analyzing terminal titles, process information, and agent-specific signals.

### Agent Type Resolution

The `useTabAgent` hook is central to determining the active agent in a terminal tab. It leverages several signals:
- **Launch Agent**: The agent initially launched in the tab.
- **Hook Agent**: An agent detected via runtime hooks.
- **Terminal Title**: The current title of the terminal, which can explicitly indicate an agent.
- **Process Information**: The foreground process in the terminal.

The `resolveTabAgentFromSignals` function combines these signals to determine the most accurate agent type, mapping specific titles like "OpenClaude" or "Codex" to their distinct agent types.

### Agent Status Detection

The `detectAgentStatusFromTitle` function analyzes terminal titles to infer the agent's current status (e.g., `working`, `idle`, `permission`). Working agent status counts and mappings are managed via working agent getters and visual status mappers.

### Agent Startup and Prompt Injection

The `tui-agent-startup` module handles the complex process of launching TUI agents and injecting prompts:
- `buildAgentStartupPlan` creates a plan for launching an agent, considering the agent type, prompt, platform, and shell [src/shared/tui-agent-startup.ts:39-53]().
- `promptInjectionMode` from `TuiAgentConfig` [src/shared/tui-agent-config.ts:4-11]() dictates how the prompt is delivered (e.g., `argv`, `flag-prompt`, `stdin-after-start`).
- The system correctly handles shell-specific quoting for arguments and prompts across POSIX, PowerShell, and CMD [src/shared/tui-agent-startup.test.ts:37-104]().
- Special handling exists for agents like `grok` to terminate options before flag-shaped prompts using `--` [src/shared/tui-agent-startup.test.ts:119-152]().
- Draft paste orchestration is handled by `pasteDraftWhenAgentReady` and `pasteDraftToAgentPtyWhenReady`, which wait for DECSET 2004 bracketed paste readiness signals before injecting content [src/renderer/src/lib/agent-paste-draft.ts:62-136]().

```mermaid
graph TD
  Startup["buildAgentStartupPlan"] -->|resolves| Config["TUI_AGENT_CONFIG"]
  Config -->|checks| Mode["promptInjectionMode"]
  Mode -->|ifArgv| Argv["argvPromptSeparator"]
  Mode -->|ifFlagPrompt| Flag["buildFlagPromptStartupPlan"]
  Startup -->|outputs| Plan["AgentStartupPlan"]

  subgraph CodeEntitySpace
    buildAgentStartupPlan["src/shared/tui-agent-startup.ts:39"]
    TUI_AGENT_CONFIG["src/shared/tui-agent-config.ts:27"]
    buildFlagPromptStartupPlan["src/shared/tui-agent-startup.ts:20"]
    pasteDraftWhenAgentReady["src/renderer/src/lib/agent-paste-draft.ts:62"]
  end
```
Sources:
[src/shared/tui-agent-startup.ts:39-53]()
[src/shared/tui-agent-config.ts:4-11]()
[src/shared/tui-agent-startup.test.ts:37-104]()
[src/shared/tui-agent-startup.test.ts:119-152]()
[src/renderer/src/lib/agent-paste-draft.ts:62-136]()
[src/shared/tui-agent-startup.ts:20]()

---

## Usage & Rate Limit Displays in Settings and Status Bar

Orca surfaces dynamic AI account usage and rate limit information via:

- **Status Bar Components**: Compositional React components provide rich usage progress bars, error messages, and reset timers for each AI account and provider on all runtime targets.
- **Settings Pane Accounts View**: Comprehensive usage displays with detailed charts, troubleshooting hints, and managed account status [src/renderer/src/components/settings/AccountsPane.tsx]().
- **Rate Limit Fetching**: The rate limit services in the main process orchestrate refresh cycles, debounces, and stale-data handling for all supported providers and push updates to the UI [src/main/rate-limits/codex-fetcher.ts:159-172]().

Sources:
[src/renderer/src/components/settings/AccountsPane.tsx]()
[src/main/rate-limits/codex-fetcher.ts:159-172]()

---

# Page: Voice, Dictation, and Speech Models

# Voice, Dictation, and Speech Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/dictation/dictation-reply-schema.ts](mobile/src/dictation/dictation-reply-schema.ts)
- [mobile/src/dictation/mobile-dictation-setup.ts](mobile/src/dictation/mobile-dictation-setup.ts)
- [mobile/src/hooks/mobile-dictation-audio-chunk.ts](mobile/src/hooks/mobile-dictation-audio-chunk.ts)
- [mobile/src/hooks/mobile-dictation-desktop-start.ts](mobile/src/hooks/mobile-dictation-desktop-start.ts)
- [mobile/src/hooks/mobile-dictation-held-audio.ts](mobile/src/hooks/mobile-dictation-held-audio.ts)
- [mobile/src/hooks/mobile-dictation-meter.ts](mobile/src/hooks/mobile-dictation-meter.ts)
- [mobile/src/hooks/mobile-dictation-pending-audio-budget.ts](mobile/src/hooks/mobile-dictation-pending-audio-budget.ts)
- [mobile/src/hooks/mobile-dictation-send-window.test.tsx](mobile/src/hooks/mobile-dictation-send-window.test.tsx)
- [mobile/src/hooks/mobile-dictation-session-state.ts](mobile/src/hooks/mobile-dictation-session-state.ts)
- [mobile/src/hooks/use-mobile-dictation.ts](mobile/src/hooks/use-mobile-dictation.ts)
- [mobile/src/session/mobile-dictation-session-outcomes.test.tsx](mobile/src/session/mobile-dictation-session-outcomes.test.tsx)
- [mobile/src/session/use-mobile-session-native-chat-dictation.ts](mobile/src/session/use-mobile-session-native-chat-dictation.ts)
- [src/main/host/electron-speech-services.ts](src/main/host/electron-speech-services.ts)
- [src/main/ipc/speech.ts](src/main/ipc/speech.ts)
- [src/main/runtime/speech/runtime-mobile-dictation-controller.ts](src/main/runtime/speech/runtime-mobile-dictation-controller.ts)
- [src/main/runtime/speech/runtime-mobile-speech-catalog.ts](src/main/runtime/speech/runtime-mobile-speech-catalog.ts)
- [src/main/speech/openai-api-key-verification.ts](src/main/speech/openai-api-key-verification.ts)
- [src/main/speech/openai-transcription-client.test.ts](src/main/speech/openai-transcription-client.test.ts)
- [src/main/speech/openai-transcription-client.ts](src/main/speech/openai-transcription-client.ts)
- [src/main/speech/stt-live-decode.ts](src/main/speech/stt-live-decode.ts)
- [src/main/speech/stt-offline-audio-chunker.ts](src/main/speech/stt-offline-audio-chunker.ts)
- [src/main/speech/stt-recognizer.ts](src/main/speech/stt-recognizer.ts)
- [src/main/speech/stt-service.test.ts](src/main/speech/stt-service.test.ts)
- [src/main/speech/stt-service.ts](src/main/speech/stt-service.ts)
- [src/main/speech/stt-session-start.ts](src/main/speech/stt-session-start.ts)
- [src/main/speech/stt-session-state.ts](src/main/speech/stt-session-state.ts)
- [src/main/speech/stt-session-stop.ts](src/main/speech/stt-session-stop.ts)
- [src/main/speech/stt-transcribe-cpp-recognizer.ts](src/main/speech/stt-transcribe-cpp-recognizer.ts)
- [src/main/speech/stt-vad-pause-segmenter.ts](src/main/speech/stt-vad-pause-segmenter.ts)
- [src/main/speech/stt-worker-cpu-fallback.test.ts](src/main/speech/stt-worker-cpu-fallback.test.ts)
- [src/main/speech/stt-worker-cpu-fallback.ts](src/main/speech/stt-worker-cpu-fallback.ts)
- [src/main/speech/stt-worker-forked-process.ts](src/main/speech/stt-worker-forked-process.ts)
- [src/main/speech/stt-worker-parent-port.ts](src/main/speech/stt-worker-parent-port.ts)
- [src/main/speech/stt-worker-process.ts](src/main/speech/stt-worker-process.ts)
- [src/main/speech/stt-worker-startup.ts](src/main/speech/stt-worker-startup.ts)
- [src/main/speech/stt-worker-stop.ts](src/main/speech/stt-worker-stop.ts)
- [src/main/speech/stt-worker-utility-process.ts](src/main/speech/stt-worker-utility-process.ts)
- [src/main/speech/stt-worker.ts](src/main/speech/stt-worker.ts)
- [src/renderer/src/components/dictation/DictationController.tsx](src/renderer/src/components/dictation/DictationController.tsx)
- [src/renderer/src/components/dictation/DictationIndicator.fixture.tsx](src/renderer/src/components/dictation/DictationIndicator.fixture.tsx)
- [src/renderer/src/components/dictation/DictationIndicator.tsx](src/renderer/src/components/dictation/DictationIndicator.tsx)
- [src/renderer/src/components/dictation/DictationPillFailure.tsx](src/renderer/src/components/dictation/DictationPillFailure.tsx)
- [src/renderer/src/components/dictation/dictation-control-events.ts](src/renderer/src/components/dictation/dictation-control-events.ts)
- [src/renderer/src/components/dictation/dictation-insertion-target.ts](src/renderer/src/components/dictation/dictation-insertion-target.ts)
- [src/renderer/src/components/dictation/dictation-kept-recording.ts](src/renderer/src/components/dictation/dictation-kept-recording.ts)
- [src/renderer/src/components/dictation/dictation-retry-overlap.ts](src/renderer/src/components/dictation/dictation-retry-overlap.ts)
- [src/renderer/src/components/dictation/dictation-toasts.ts](src/renderer/src/components/dictation/dictation-toasts.ts)
- [src/renderer/src/components/dictation/dictation-transcript-delivery.ts](src/renderer/src/components/dictation/dictation-transcript-delivery.ts)
- [src/renderer/src/components/dictation/use-dictation-controls.ts](src/renderer/src/components/dictation/use-dictation-controls.ts)
- [src/renderer/src/components/dictation/use-dictation-queued-send.ts](src/renderer/src/components/dictation/use-dictation-queued-send.ts)
- [src/renderer/src/components/dictation/use-dictation-speech-events.ts](src/renderer/src/components/dictation/use-dictation-speech-events.ts)
- [src/renderer/src/components/dictation/use-hold-dictation-gesture.ts](src/renderer/src/components/dictation/use-hold-dictation-gesture.ts)
- [src/renderer/src/components/native-chat/queue/editing/use-native-chat-composer-edit-session.ts](src/renderer/src/components/native-chat/queue/editing/use-native-chat-composer-edit-session.ts)
- [src/renderer/src/components/terminal-pane/input/paste/use-terminal-dictation-insert-event.ts](src/renderer/src/components/terminal-pane/input/paste/use-terminal-dictation-insert-event.ts)
- [src/renderer/src/store/slices/dictation/dictation.ts](src/renderer/src/store/slices/dictation/dictation.ts)
- [src/renderer/src/web/preload-api/web-speech-api.ts](src/renderer/src/web/preload-api/web-speech-api.ts)

</details>



This page documents the speech subsystem within Orca, focusing on voice and dictation features. It details the architecture of the model catalog, model downloading and management, explains the Speech-to-Text (STT) worker design, and describes how dictation and voice settings are configured and surfaced in the user interface across desktop and mobile.

---

## Overview

Orca integrates advanced voice and dictation capabilities by managing local and cloud speech models that enable offline and online Speech-to-Text (STT) processing. This subsystem includes:

- A catalog of available speech models with metadata and download capabilities.
- A model manager responsible for tracking model state, downloading, storing, and readiness.
- An STT worker running in a separate worker process or thread that performs real-time transcription on audio input.
- State slices and UI components enabling users to configure voice/dictation settings and control speech sessions.

Together, these form a tightly coordinated speech subsystem spanning Electron main, renderer processes, and mobile companion clients.

---

## 1. Speech Model Catalog and Management

### 1.1 Model Catalog

The speech model catalog is defined in [src/main/speech/model-catalog.ts:4-152](). It exports the constant `SPEECH_MODEL_CATALOG`, an array of `SpeechModelManifest` objects. Each manifest contains:

- **Identification and description**: fields `id`, `label`, `description`.
- **Model type** such as `transducer`, `paraformer`, `whisper`, `senseVoice`, `nemo-ctc`, or cloud-based `openai` [src/shared/speech/speech-types.ts:1-7]().
- **Provider**: either `"local"` (models downloaded and run locally) or `"openai"` (cloud transcription) [src/shared/speech/speech-types.ts:8]().
- **Supported languages**: specific or multilingual.
- **Download metadata**: download URLs, expected file names, SHA256 hashes, and sizes to verify integrity [src/shared/speech/speech-types.ts:12-17]().
- **Attributes**: sample rate, streaming support, modeling unit [src/shared/speech/speech-types.ts:10-10]().
- **Recommended flag** to highlight preferred models.

Utility functions facilitate catalog access:

- `getCatalogModel(id: string)` looks up a speech model manifest by its identifier [src/main/speech/model-catalog.ts:149-151]().
- `isLocalSpeechModel(manifest)` checks if the model is for local use [src/main/speech/model-catalog.ts:153-155]().

Sources:
- [src/main/speech/model-catalog.ts]()
- [src/shared/speech/speech-types.ts]()

### 1.2 Model Manager (`ModelManager`)

The `ModelManager` class, implemented in [src/main/speech/model-manager.ts:29-47](), is responsible for:

- Preparing the persistent model cache directory, defaulting to Electron's user data path `app.getPath('userData')/speech-models` [src/main/speech/model-manager.ts:39]().
- Migrating older cache formats asynchronously without blocking UI responsiveness [src/main/speech/model-manager.ts:43-47]().
- Tracking per-model download states (`not-downloaded`, `downloading`, `extracting`, `ready`, `error`) [src/shared/speech/speech-types.ts:35-35]().
- Downloading model files with HTTPS, using Electron's `net.request`.
- Verifying every downloaded file's SHA256 checksum before final installation.
- Download staging with `.partial` directories ensuring atomic moves into the final directory [src/main/speech/model-manager.ts:173-173]().
- Managing active downloads with abort capability [src/main/speech/model-manager.ts:33]().
- Reporting progress via registered callbacks [src/main/speech/model-manager.ts:35]().
- Deleting installed models on request [src/main/ipc/speech.ts:72-79]().

**Key methods and properties:**

| Method                              | Description                                                             |
|-----------------------------------|-------------------------------------------------------------------------|
| `constructor(customModelsDir?)`   | Prepares model storage directory and triggers cache migration [src/main/speech/model-manager.ts:37-47]().          |
| `setProgressCallback(cb)`          | Register/unregister progress event callbacks [src/main/speech/model-manager.ts:50-56]().                           |
| `getModelsDir()`                   | Get absolute path to model directory [src/main/speech/model-manager.ts:58-60]().                                  |
| `getModelState(modelId)`           | Resolves current state for a specified model asynchronously [src/main/speech/model-manager.ts:88-115]().            |
| `downloadModel(modelId)`           | Starts secure download of model files, verifies & atomically installs [src/main/speech/model-manager.ts:148-200]().  |
| `deleteModel(modelId)`             | Deletes local files and resets the model state [src/main/ipc/speech.ts:72-79]().                         |
| `getModelDir(modelId)`             | Returns model directory path for a given ID [src/main/speech/model-manager.ts:117-119]().                           |

Sources:
- [src/main/speech/model-manager.ts]()
- [src/shared/speech/speech-types.ts]()
- [src/main/ipc/speech.ts]()

---

## 2. STT Worker Architecture

### 2.1 STT Worker Thread (`stt-worker.ts`)

STT inference is executed in a dedicated Node.js worker/utility process, implemented in [src/main/speech/stt-worker.ts:1-158]():

- Loads platform-specific `transcribe-cpp` or `sherpa-onnx` native addon for speech decoding via [src/main/speech/stt-transcribe-cpp-recognizer.ts:55-73]().
- Supports multiple model architectures (e.g., transducer, paraformer, whisper, nemo-ctc, senseVoice).
- Differentiates between streaming and offline recognition modes.
- Accepts audio samples via `feed` messages with raw float32 PCM [src/main/speech/stt-worker.ts:41-50]().
- Decodes audio chunks into text transcriptions and coordinates message communication through `connectSttWorkerParentPort()` [src/main/speech/stt-worker.ts:16-16]().
- Handles direct desktop audio message port streaming via `attachAudioPort()` [src/main/speech/stt-worker.ts:52-93]().
- Implements stream cancellation (`cancelStream`, `handleDiscard`) to discard unneeded queued inference work immediately [src/main/speech/stt-worker.ts:115-129]().

Sources:
- [src/main/speech/stt-worker.ts]()
- [src/main/speech/stt-transcribe-cpp-recognizer.ts]()

### 2.2 STT Service (`SttService`)

The `SttService` class, located in [src/main/speech/stt-service.ts:45-161](), orchestrates STT sessions:

- Manages the lifecycle of active dictation sessions, enforcing exclusive ownership per owner (e.g., `"desktop"`, mobile remote IDs) [src/main/speech/stt-service.ts:74-90]().
- Handles starting dictation sessions with a specified model and sink for transcription events, applying a cleaning text pipeline [src/main/speech/stt-service.ts:81-90]().
- Accepts audio samples (`feedAudio`) and routes them either to the STT worker or to an `OpenAiTranscriptionSession` cloud target transparently [src/main/speech/stt-service.ts:92-109]().
- Supports audio port attachments for low-latency direct stream piping (`attachAudioPort`) [src/main/speech/stt-service.ts:112-118]().
- Implements an idle teardown timeout and pre-warming mechanisms (`prewarm`, `unloadIdleModel`) [src/main/speech/stt-service.ts:128-150]().

Sources:
- [src/main/speech/stt-service.ts]()
- [src/main/speech/stt-session-start.ts]()
- [src/main/speech/stt-session-stop.ts]()

---

## 3. Dictation UI, Desktop & Mobile Configuration

### 3.1 Desktop Dictation Flow & Controller

Dictation on desktop is orchestrated by `DictationController.tsx` [src/renderer/src/components/dictation/DictationController.tsx:47-430]() and state machines:

- Manages audio recording capture via `useAudioCapture` [src/renderer/src/components/dictation/DictationController.tsx:55-62]().
- Transitions session states through `transitionDictationSession` (`DictationSessionMachine`) [src/renderer/src/components/dictation/DictationController.tsx:86-113]().
- Handles finish callbacks, waiting on stopped sessions before cleanup [src/renderer/src/components/dictation/DictationController.tsx:115-153]().
- Surfaces visual indicators via `DictationIndicator` [src/renderer/src/components/dictation/DictationIndicator.tsx:55-69]() and audio level meters (`DictationMeterStore`) [src/renderer/src/components/dictation/DictationIndicator.tsx:128-146]().

### 3.2 Mobile Companion Dictation Integration

Mobile dictation mirrors desktop capabilities using React Native hooks:
- Implemented via `useMobileDictation` in [mobile/src/hooks/use-mobile-dictation.ts:36-296]() and integrated into native chat via `useMobileSessionNativeChatDictation` [mobile/src/session/use-mobile-session-native-chat-dictation.ts:12-106]().
- Coordinates mobile audio capture, fallback retries, and host RPC streaming [mobile/src/hooks/use-mobile-dictation.ts:41-42]().

Sources:
- [src/renderer/src/components/dictation/DictationController.tsx]()
- [src/renderer/src/components/dictation/DictationIndicator.tsx]()
- [mobile/src/hooks/use-mobile-dictation.ts]()
- [mobile/src/session/use-mobile-session-native-chat-dictation.ts]()

---

## 4. Data Flow Diagram: Speech Model Management and Usage

Title: "Speech Model Management and Usage Data Flow"

```mermaid
flowchart TD
  UI_Settings["VoiceSpeechModelSection.tsx"]
  Renderer_Store["dictation.ts"]
  IPC_MainHandler["src/main/ipc/speech.ts"]
  SpeechModelManager["ModelManager"]
  ModelCatalog["SPEECH_MODEL_CATALOG"]
  DiskStorage["speech-models/"]
  STTWorker["stt-worker.ts"]
  DictationController["DictationController.tsx"]
  STTService["SttService"]

  UI_Settings -- "User selects/downloads model" --> Renderer_Store
  Renderer_Store -- "Dispatch 'speech:downloadModel' IPC" --> IPC_MainHandler
  IPC_MainHandler -- "Calls ModelManager.downloadModel()" --> SpeechModelManager
  SpeechModelManager <--> ModelCatalog
  SpeechModelManager -- "Stores model files" --> DiskStorage
  SpeechModelManager -- "Notifies download progress" --> IPC_MainHandler
  IPC_MainHandler -- "Pushes 'speech:downloadProgress' IPC" --> Renderer_Store
  
  DictationController -- "User starts dictation" --> DictationController
  DictationController -- "Calls 'speech:startDictation' IPC" --> IPC_MainHandler
  IPC_MainHandler -- "Calls SttService.startDictation()" --> STTService
  STTService -- "Spawns/manages worker" --> STTWorker
  DictationController -- "Feeds audio via 'speech:feedAudio' IPC" --> IPC_MainHandler
  IPC_MainHandler -- "Calls SttService.feedAudio()" --> STTService
  STTService -- "Sends audio to worker" --> STTWorker
  STTWorker -- "Transcription events (partial/final)" --> STTService
  STTService -- "Sends events to IPC sink" --> IPC_MainHandler
  IPC_MainHandler -- "Pushes 'speech:partial'/'speech:final' IPC" --> Renderer_Store
  Renderer_Store -- "Updates transcription" --> DictationController
```

Sources:
- [src/main/speech/model-manager.ts]()
- [src/main/speech/model-catalog.ts]()
- [src/main/speech/stt-worker.ts]()
- [src/main/speech/stt-service.ts]()
- [src/main/ipc/speech.ts]()

---

## 5. Overall Summary Diagram: Voice & Dictation Code Entity Mapping

Title: "Voice and Dictation Code Entity Subsystem State Machine"

```mermaid
stateDiagram-v2
  state "VoiceSpeechModelSection.tsx" as UI_Settings_State
  state "dictation.ts" as Renderer_Store_State
  state "src/main/ipc/speech.ts" as IPC_MainHandler_State
  state "ModelManager" as SpeechModelManager_State
  state "speech-models/" as DiskStorage_State
  state "SttService" as STTService_State
  state "stt-worker.ts" as STTWorker_State

  [*] --> UI_Settings_State : "User Opens Voice Settings"
  UI_Settings_State --> Renderer_Store_State : "Select Model / Start Download"
  Renderer_Store_State --> IPC_MainHandler_State : "Send Download Request (speech:downloadModel)"
  IPC_MainHandler_State --> SpeechModelManager_State : "Initiate Model Download (downloadModel)"
  SpeechModelManager_State --> DiskStorage_State : "Store Model Files"
  DiskStorage_State --> SpeechModelManager_State : "Confirm Write"
  SpeechModelManager_State --> IPC_MainHandler_State : "Progress Updates (speech:downloadProgress)"
  IPC_MainHandler_State --> Renderer_Store_State : "Update Download Progress"

  UI_Settings_State --> STTService_State : "Start Dictation Session"
  STTService_State --> STTWorker_State : "Spawn/Manage Worker"
  STTWorker_State --> STTService_State : "Transcription Text (partial/final)"
  STTService_State --> IPC_MainHandler_State : "Send Transcription Events"
  IPC_MainHandler_State --> Renderer_Store_State : "Update Transcript (speech:partial/final)"

  [*] --> Idle : "No Dictation / No Model Downloading"
```

Sources:
- [src/main/speech/model-manager.ts]()
- [src/main/speech/stt-worker.ts]()
- [src/main/speech/stt-service.ts]()
- [src/main/ipc/speech.ts]()
- [src/renderer/src/components/settings/VoiceSpeechModelSection.tsx]()
- [src/shared/speech/speech-types.ts]()

---

## 6. References for Code Entities

| System Name               | Code Entity & Location                                           |
|--------------------------|-----------------------------------------------------------------|
| Speech Model Catalog      | [src/main/speech/model-catalog.ts]()                            |
| Speech Model Manager      | [src/main/speech/model-manager.ts]()                            |
| STT Worker                | [src/main/speech/stt-worker.ts]()                               |
| Transcribe Cpp Recognizer | [src/main/speech/stt-transcribe-cpp-recognizer.ts]()            |
| STT Service               | [src/main/speech/stt-service.ts]()                              |
| Speech IPC Handlers       | [src/main/ipc/speech.ts]()                                        |
| Dictation Controller      | [src/renderer/src/components/dictation/DictationController.tsx]() |
| Dictation Indicator       | [src/renderer/src/components/dictation/DictationIndicator.tsx]()  |
| Mobile Dictation Hook     | [mobile/src/hooks/use-mobile-dictation.ts]()                    |

Sources:
- [src/main/speech/model-catalog.ts]()
- [src/main/speech/model-manager.ts]()
- [src/main/speech/stt-worker.ts]()
- [src/main/speech/stt-transcribe-cpp-recognizer.ts]()
- [src/main/speech/stt-service.ts]()
- [src/main/ipc/speech.ts]()
- [src/renderer/src/components/dictation/DictationController.tsx]()
- [src/renderer/src/components/dictation/DictationIndicator.tsx]()
- [mobile/src/hooks/use-mobile-dictation.ts]()

---

# Page: Browser Pane & AI Agent Features

# Browser Pane & AI Agent Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/browser/agent-browser/agent-browser-bridge.ts](src/main/browser/agent-browser/agent-browser-bridge.ts)
- [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts](src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts)
- [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts](src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts)
- [src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts](src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts)
- [src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts](src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts)
- [src/main/browser/backends/offscreen-browser-backend.ts](src/main/browser/backends/offscreen-browser-backend.ts)
- [src/main/browser/backends/offscreen-page-idle-freeing.ts](src/main/browser/backends/offscreen-page-idle-freeing.ts)
- [src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts](src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts)
- [src/main/browser/extensions/browser-extension-startup.ts](src/main/browser/extensions/browser-extension-startup.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.ts)
- [src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts](src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts)
- [src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts](src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts)
- [src/main/browser/extensions/web-store/browser-extension-webstore-service.ts](src/main/browser/extensions/web-store/browser-extension-webstore-service.ts)
- [src/main/runtime/browser/commands/browser-command-contracts.ts](src/main/runtime/browser/commands/browser-command-contracts.ts)
- [src/main/runtime/browser/commands/browser-command-targets.ts](src/main/runtime/browser/commands/browser-command-targets.ts)
- [src/main/runtime/terminal/driver/terminal-driver-resources.ts](src/main/runtime/terminal/driver/terminal-driver-resources.ts)
- [src/main/startup/main-process-ready-foundation.ts](src/main/startup/main-process-ready-foundation.ts)

</details>



Orca integrates a full-featured browser pane with advanced AI agent tracking capabilities. This combined system enables seamless in-IDE web browsing with session isolation, offscreen/headless execution (`OffscreenBrowserBackend`), and element "grab" functionality while simultaneously monitoring AI agent activity across multiple platforms [src/main/browser/backends/offscreen-browser-backend.ts:30]().

This page provides a high-level overview of these capabilities and links to dedicated child pages covering system internals, lifecycle, UI, and integrations.

---

## Integrated Browser Pane

The Browser Pane hosts Chromium-based web content via Electron’s `WebContentsView` or offscreen windows managed by `OffscreenBrowserBackend` and `BrowserManager` [src/main/browser/backends/offscreen-browser-backend.ts:30](). Key architectural elements include:

- **Isolated Browser Sessions & Profiles:** Managed via `browserSessionRegistry`, supporting persistent partitions, cookie management, and browser extensions [src/main/browser/sessions/profiles/browser-session-registry.ts](), [src/main/browser/extensions/browser-extension-startup.ts:40]().
- **Offscreen & Memory Saver Support:** Background and headless modes utilize `OffscreenBrowserBackend` and `OffscreenPageIdleClock` to free idle pages based on memory saver policies [src/main/browser/backends/offscreen-browser-backend.ts:30](), [src/main/browser/backends/offscreen-page-idle-freeing.ts:41]().
- **Agent Browser Bridge:** The `AgentBrowserBridge` class and its subclasses (`AgentBrowserBridgeTabs`, `AgentBrowserBridgeLifecycle`) enable AI agents to execute browser commands, manage cookies, inspect network logs, and manipulate viewports via CDP proxies (`CdpWsProxy`) [src/main/browser/agent-browser/agent-browser-bridge.ts:31](), [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11](), [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts:10]().

For full technical detail on UI workflows, session lifecycles, cookie import, and design/grab modes, see the child page **[Integrated Browser Pane](#8.1)**.

### Browser Backend & Offscreen Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["UserOpensOrRestoresTab"]
        AgentNav["AgentNavigatesBrowser"]
    end

    subgraph "CodeEntitySpace"
        BrowserManager["BrowserManager (browser-manager.ts)"]
        OffscreenBackend["OffscreenBrowserBackend (offscreen-browser-backend.ts)"]
        BrowserRegistry["browserSessionRegistry (browser-session-registry.ts)"]
        IdleClock["OffscreenPageIdleClock (offscreen-page-idle-freeing.ts)"]
        Bridge["AgentBrowserBridge (agent-browser-bridge.ts)"]
    end

    UserAction -->|"Spawns tab"| BrowserManager
    BrowserManager -->|"Delegates partition"| BrowserRegistry
    BrowserManager -->|"Manages hidden window"| OffscreenBackend
    OffscreenBackend -->|"Tracks idle timeout"| IdleClock
    AgentNav -->|"Executes commands"| Bridge
    Bridge -->|"Targets WebContents"| OffscreenBackend
```

Sources:
[src/main/browser/backends/offscreen-browser-backend.ts:30](),
[src/main/browser/backends/offscreen-page-idle-freeing.ts:41](),
[src/main/browser/agent-browser/agent-browser-bridge.ts:31]()

---

## AI Agent Tracking, Accounts & Usage

Orca monitors AI agent activity running inside integrated terminal panes and runtime RPC layers through explicit hooks and status heuristics [src/main/runtime/terminal/driver/terminal-driver-resources.ts:101](). 

- **Agent Status Detection:** Tracks process liveness and inspects terminal incarnation state via `checkTerminalAgentPresence` [src/main/runtime/terminal/driver/terminal-driver-resources.ts:101]().
- **Managed Accounts & Usage:** Coordinates provider accounts (`RuntimeAccountController`), handles runtime home materialization, and tracks rate limits [src/main/runtime/terminal/driver/terminal-driver-resources.ts:88]().
- **Browser Command Routing:** Manages tab selection policy for agents vs. users via `AgentBrowserBridgeTabs`, ensuring agent commands target the correct `browserPageId` without overriding active human inspection [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11]().

For deeper details on agent detection expressions, lifecycle hooks, and account integration, refer to **[AI Agent Tracking, Accounts & Usage](#8.2)**.

### Agent Browser Command Routing & Execution Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AIRequest["AIAgentRequestsDOMElement"]
        HumanOverride["HumanSelectsAlternativeTab"]
    end

    subgraph "CodeEntitySpace"
        BridgeTabs["AgentBrowserBridgeTabs (agent-browser-bridge-tabs.ts)"]
        BridgeLifecycle["AgentBrowserBridgeLifecycle (agent-browser-bridge-lifecycle.ts)"]
        CdpProxy["CdpWsProxy (cdp-ws-proxy.ts)"]
        BrowserBackend["OffscreenBrowserBackend (offscreen-browser-backend.ts)"]
    end

    AIRequest -->|"Resolves routed page"| BridgeTabs
    HumanOverride -->|"Triggers selectForPerson"| BridgeTabs
    BridgeTabs -->|"Ensures session"| BridgeLifecycle
    BridgeLifecycle -->|"Starts proxy"| CdpProxy
    CdpProxy -->|"Drives debugger"| BrowserBackend
```

Sources:
[src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11](),
[src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts:10](),
[src/main/browser/backends/offscreen-browser-backend.ts:30]()

---

## Computer Use & Desktop Automation

Orca extends AI agent capabilities into desktop automation across native platforms (macOS Swift, Windows PowerShell, Linux Python) [src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]():
- Traversal of the accessibility tree to perceive GUI widget hierarchies.
- Capturing screenshots and simulating programmatic keyboard/mouse input actions.
- Sidecar transport management and permission flows.

See **[Computer Use & Desktop Automation](#8.3)** for accessibility tree traversal, input action synthesis, and sidecar transport mechanics.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]()

---

## Mobile Emulator Pane

Orca integrates a mobile emulator pane supporting iOS Simulator and Android Emulator workflows [src/main/runtime/terminal/driver/terminal-driver-resources.ts:91]():
- Live video streaming of the device screen.
- Programmatic gesture sending, taps, scrolls, and keyboard injection.
- Session registry integration for agent interaction via CLI and skills.

Refer to **[Mobile Emulator Pane](#8.4)** for emulator UI surfaces, video streaming, and agent skill integration.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:91]()

---

## AI Vault & Session Scanner

The AI Vault subsystem performs persistent session scanning and parsing across multiple AI agent products [src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]():
- Scanning conversation and interaction histories using foreign SQLite readers and data extractors.
- Providing virtualized session lists and feeding activity surfaces.

For comprehensive details on the AI Vault, session extraction logic, and cross-agent session management, see **[AI Vault & Session Scanner](#8.5)**.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]()

---

## Summary Table: Subsystem Navigation

| Subsystem | Primary Code Module / Class | Role | Child Page Reference |
|---|---|---|---|
| **Integrated Browser Pane** | `OffscreenBrowserBackend`, `BrowserManager` | Webview lifecycle, partitions, idle freeing | **[Integrated Browser Pane](#8.1)** |
| **Agent Browser Bridge** | `AgentBrowserBridge`, `AgentBrowserBridgeTabs` | CDP proxying, agent command routing | **[Integrated Browser Pane](#8.1)** |
| **AI Agent Tracking** | `RuntimeAccountController`, `checkTerminalAgentPresence` | Agent liveness, account management, rate limits | **[AI Agent Tracking, Accounts & Usage](#8.2)** |
| **Computer Use** | Native providers (macOS/Windows/Linux) | Accessibility tree traversal, input simulation | **[Computer Use & Desktop Automation](#8.3)** |
| **Mobile Emulator** | Emulator session registry | Stream management, gesture routing | **[Mobile Emulator Pane](#8.4)** |
| **AI Vault** | Session scanners, SQLite readers | Conversation parsing and history extraction | **[AI Vault & Session Scanner](#8.5)** |

Sources:
[src/main/browser/backends/offscreen-browser-backend.ts:30](),
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:88]()

---

# Page: Integrated Browser Pane

# Integrated Browser Pane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skill-guides/orca-cli/references/browser.md](skill-guides/orca-cli/references/browser.md)
- [src/cli/arguments/command-body-input.ts](src/cli/arguments/command-body-input.ts)
- [src/cli/arguments/flag-or-stdin-payload.ts](src/cli/arguments/flag-or-stdin-payload.ts)
- [src/cli/browser/browser-fill-stdin.test.ts](src/cli/browser/browser-fill-stdin.test.ts)
- [src/cli/browser/browser-interact.ts](src/cli/browser/browser-interact.ts)
- [src/cli/computer/computer-action-flags.ts](src/cli/computer/computer-action-flags.ts)
- [src/cli/discovery/flag-help-text.ts](src/cli/discovery/flag-help-text.ts)
- [src/cli/discovery/root-help-text-secondary.ts](src/cli/discovery/root-help-text-secondary.ts)
- [src/cli/specs/browser-basic.ts](src/cli/specs/browser-basic.ts)
- [src/main/browser/agent-browser/agent-browser-bridge.ts](src/main/browser/agent-browser/agent-browser-bridge.ts)
- [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts](src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts)
- [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts](src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts)
- [src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts](src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts)
- [src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts](src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts)
- [src/main/browser/backends/offscreen-browser-backend.ts](src/main/browser/backends/offscreen-browser-backend.ts)
- [src/main/browser/backends/offscreen-page-idle-freeing.ts](src/main/browser/backends/offscreen-page-idle-freeing.ts)
- [src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts](src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts)
- [src/main/browser/extensions/browser-extension-startup.ts](src/main/browser/extensions/browser-extension-startup.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.ts)
- [src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts](src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts)
- [src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts](src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts)
- [src/main/browser/extensions/web-store/browser-extension-webstore-service.ts](src/main/browser/extensions/web-store/browser-extension-webstore-service.ts)
- [src/main/runtime/browser/commands/browser-command-contracts.ts](src/main/runtime/browser/commands/browser-command-contracts.ts)
- [src/main/runtime/browser/commands/browser-command-targets.ts](src/main/runtime/browser/commands/browser-command-targets.ts)
- [src/main/runtime/terminal/driver/terminal-driver-resources.ts](src/main/runtime/terminal/driver/terminal-driver-resources.ts)
- [src/main/startup/main-process-ready-foundation.ts](src/main/startup/main-process-ready-foundation.ts)
- [src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.test.tsx](src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.test.tsx)
- [src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx](src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx)
- [src/renderer/src/components/browser-pane/annotate/MarkupOverlay.tsx](src/renderer/src/components/browser-pane/annotate/MarkupOverlay.tsx)
- [src/renderer/src/components/browser-pane/annotate/browser-guest-annotate-overlays.tsx](src/renderer/src/components/browser-pane/annotate/browser-guest-annotate-overlays.tsx)
- [src/renderer/src/components/browser-pane/annotate/browser-page-annotation-tray.tsx](src/renderer/src/components/browser-pane/annotate/browser-page-annotation-tray.tsx)
- [src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx](src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx)
- [src/renderer/src/components/browser-pane/assemble-chrome/browser-page-viewport-overlays.tsx](src/renderer/src/components/browser-pane/assemble-chrome/browser-page-viewport-overlays.tsx)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-registry.test.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-registry.test.ts)
- [src/renderer/src/components/browser-pane/client-hosted-browser-pane-test-rig.ts](src/renderer/src/components/browser-pane/client-hosted-browser-pane-test-rig.ts)
- [src/renderer/src/components/browser-pane/describe-page/browser-page-types.ts](src/renderer/src/components/browser-pane/describe-page/browser-page-types.ts)
- [src/renderer/src/web/preload-api/web-browser-api.ts](src/renderer/src/web/preload-api/web-browser-api.ts)

</details>



The Integrated Browser Pane embeds a Chromium-based web browser directly inside Orca's interface (`BrowserPagePane` `[src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx:46-61]()` and `ClientHostedBrowserPagePane` `[src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx:51-62]()`). This pane enables developers to preview web content, access documentation, manage remote runtimes, and perform structured "AI Grabs" — selecting DOM elements, extracting metadata, capturing viewport screenshots, and injecting this contextual information into AI agents via the CLI and backend services.

This page covers the core implementation of the browser components, offscreen browser backends (`OffscreenBrowserBackend` `[src/main/browser/backends/offscreen-browser-backend.ts:30-30]()`), session profiles and partitions (`BrowserSessionRegistry`), cookie import policies, client-hosted routing, Design and Grab modes, and the `AgentBrowserBridge` `[src/main/browser/agent-browser/agent-browser-bridge.ts:31-31]()`.

---

## Architecture Overview

The browser architecture spans the Electron main process, client renderers, and headless execution backends:

| Component | Code Entity | Responsibility |
|---|---|---|
| **Main Process Manager** | `BrowserManager` | Manages `<webview>` and offscreen guest lifecycle, registry, security policies, and downloads. |
| **Offscreen Backend** | `OffscreenBrowserBackend` | Manages headless `BrowserWindow` instances for `orca serve` and remote environments `[src/main/browser/backends/offscreen-browser-backend.ts:30-30]()`. |
| **Renderer UI (Desktop)** | `BrowserPagePane` | React component managing local webview elements, chrome header, address bar, zoom, and overlays `[src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx:46-61]()`. |
| **Renderer UI (Client)** | `ClientHostedBrowserPagePane` | React component handling client-hosted browser views and runtime placements `[src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx:51-62]()`. |
| **Agent Bridge** | `AgentBrowserBridge` | Routes high-level automation commands (`goto`, `click`, `fill`, `snapshot`, `cookies`) to the registered browser guest `[src/main/browser/agent-browser/agent-browser-bridge.ts:31-31]()`. |

### Data Flow: Code Entity Space vs Natural Language Space

The following diagram bridges natural language navigation concepts to the underlying code entities handling browser operations across main and renderer processes.

```mermaid
graph TD
    NL_Nav["User Address Bar Input / Navigation"] --> Code_Pane["ClientHostedBrowserPagePane.tsx"]
    NL_Grab["DOM Element Grab / Annotation"] --> Code_Grab["useBrowserPageGrabAnnotations"]
    NL_Agent["AI Agent Browser Automation"] --> Code_Bridge["AgentBrowserBridge.ts"]
    
    Code_Pane --> Code_Mgr["OffscreenBrowserBackend.ts"]
    Code_Grab --> Code_Mgr
    Code_Bridge --> Code_Mgr
    
    Code_Mgr --> Code_Win["BrowserWindow (Electron)"]
    Code_Mgr --> Code_Reg["BrowserSessionRegistry"]
```
Sources: `[src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx:51-62]()`, `[src/main/browser/backends/offscreen-browser-backend.ts:30-30]()`, `[src/main/browser/agent-browser/agent-browser-bridge.ts:31-31]()`

---

## Offscreen Backends & BrowserManager Lifecycle

When Orca runs in headless or server mode (`orca serve`), there is no local Electron renderer available to host interactive `<webview>` DOM nodes. To support automation, testing, and remote inspection, Orca implements `OffscreenBrowserBackend` `[src/main/browser/backends/offscreen-browser-backend.ts:30-30]`.

### Offscreen Browser Lifecycle
- **Window Creation:** `OffscreenBrowserBackend.createTab()` instantiates a hidden `BrowserWindow` configured with `offscreen: true`, disabling visible painting (`win.webContents.stopPainting()`) while preserving compositor capture capabilities `[src/main/browser/backends/offscreen-browser-backend.ts:77-97]()`.
- **Idle Freeing:** Unused saved pages are automatically freed from memory via `OffscreenPageIdleClock` after an idle timeout elapses, preserving their navigation history for quick restoration `[src/main/browser/backends/offscreen-browser-backend.ts:53-56]()`, `[src/main/browser/backends/offscreen-page-idle-freeing.ts]()`.
- **Owner Retirement:** When a page or tab closes, `retirePageOwner()` awaits asynchronous bridge cleanup and unregisters the guest from the `BrowserManager` safely `[src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts:110-138]()`.

```mermaid
sequenceDiagram
    participant Caller as "Client / Serve Runtime"
    participant Backend as "OffscreenBrowserBackend"
    participant Win as "BrowserWindow (Offscreen)"
    participant Mgr as "BrowserManager"

    Caller->>Backend: createTab(params)
    Backend->>Win: new BrowserWindow({ offscreen: true })
    Win->>Win: win.webContents.stopPainting()
    Backend->>Mgr: registerOffscreenGuest(params)
    Mgr-->>Backend: Registration verdict (success)
    Backend->>Win: loadURL(params.url)
    Note over Win: Guest active and tracked in OffscreenPageIdleClock
```
Sources: `[src/main/browser/backends/offscreen-browser-backend.ts:30-150]()`, `[src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts:110-172]()`

---

## Session Profiles & Partitions

Orca isolates browser state, cookies, and cache partitions using Electron session partitioning strategies.

- **Default Partition:** Tabs operating without an isolated profile map to `persist:orca-browser` `[src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts:76-81]()`.
- **Profile Registry:** `browserSessionRegistry` tracks custom session profiles, handling extension attachments (`browserSessionRegistry.attachExtensions`) and partition scopes `[src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts:76-81]()`.
- **Session Startup:** Main process initialization ensures browser session handlers and certificate trust controllers are installed prior to spawning any guest contents `[src/main/startup/main-process-ready-foundation.ts:91-104]()`.

Sources: `[src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts:76-81]()`, `[src/main/startup/main-process-ready-foundation.ts:91-104]()`

---

## Cookie Import Policy & Pipeline

To establish authenticated browsing sessions automatically, Orca supports importing cookies from system browsers (`importCookiesFromBrowser`):
1. **Detection & Decryption:** Locates system browser profiles and decrypts cookies using platform-specific keychain services or DPAPI.
2. **Staging:** Writes decrypted cookies into temporary isolated SQLite staging databases.
3. **Policy Validation:** Enforces domain-scoped replacement and strict top-level-domain matching rules (`browser-cookie-import-policy.ts`) before injecting them into the target Electron partition store.

Sources: `[src/main/browser/browser-cookie-import.ts:26-72]()`, `[src/main/browser/browser-cookie-import-policy.ts:15-166]()`

---

## Client-Hosted Routing & Browser Pane UI

The renderer process features two main page pane implementations depending on layout and hosting topology:
- **`BrowserPagePane`:** Manages native `<webview>` embedding, scroll reporting, zoom feedback, find-in-page shortcuts, and grab overlays `[src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx:46-61]()`.
- **`ClientHostedBrowserPagePane`:** Coordinates client-hosted initialization (`useClientHostedPageInitialization`), address bar sessions, popup notices, and permission prompts `[src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx:51-62]()`.

Sources: `[src/renderer/src/components/browser-pane/ClientHostedBrowserPagePane.tsx:51-62]()`, `[src/renderer/src/components/browser-pane/assemble-chrome/browser-page-pane.tsx:46-61]()`

---

## Design & Grab Modes

Orca provides interactive inspection modes for users and AI agents:
- **Grab Mode (`useBrowserPageGrabAnnotations`):** Allows selecting elements via accessibility refs (e.g., `@e1`, `@e3`) to capture metadata, markup snapshots, and viewport segments `[src/renderer/src/components/browser-pane/describe-page/browser-page-types.ts:60-97]()`, `[skill-guides/orca-cli/references/browser.md:1-71]()`.
- **Design Mode:** Enables injecting visual overlays and markup controllers (`MarkupModeController`) into the browser viewport for rich annotation and inspection.

Sources: `[src/renderer/src/components/browser-pane/describe-page/browser-page-types.ts:60-97]()`, `[skill-guides/orca-cli/references/browser.md:1-71]()`

---

## Agent Browser Bridge

The `AgentBrowserBridge` class handles remote and local automation command execution for AI agents, exposing methods like `cookieGet`, `cookieSet`, `cookieDelete`, `setViewport`, `setGeolocation`, `interceptEnable`, and `interceptDisable` `[src/main/browser/agent-browser/agent-browser-bridge.ts:31-205]()`.

Commands are queued and dispatched via target-aware wrappers that validate web contents liveness, attach CDP debugging sessions when necessary, and translate high-level parameters into low-level CDP commands (e.g., `Emulation.setDeviceMetricsOverride`) `[src/main/browser/agent-browser/agent-browser-bridge.ts:92-138]()`.

### Code Entity Relationship: Agent Browser Bridge

```mermaid
graph TD
    CLI_Cmd["orca snapshot / click / fill"] --> Bridge["AgentBrowserBridge.ts"]
    Bridge --> CmdCommands["AgentBrowserBridgeInteractionCommands"]
    CmdCommands --> CDP["sendGuestCdpCommand()"]
    CDP --> WebContents["Electron WebContents (Debugger)"]
    Bridge --> CookieHandler["cookieGet / cookieSet / cookieDelete"]
    CookieHandler --> SessionPartition["Electron Session Partition"]
```
Sources: `[src/main/browser/agent-browser/agent-browser-bridge.ts:31-205]()`, `[src/cli/specs/browser-basic.ts:27-70]()`

---

# Page: AI Agent Tracking, Accounts & Usage

# AI Agent Tracking, Accounts & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/agent-hooks/server/agent-exit-evidence.ts](src/main/agent-hooks/server/agent-exit-evidence.ts)
- [src/main/agent-hooks/server/revisioned-map.ts](src/main/agent-hooks/server/revisioned-map.ts)
- [src/main/agent-hooks/server/server-authority-aliases.ts](src/main/agent-hooks/server/server-authority-aliases.ts)
- [src/main/agent-hooks/server/server-authority-evidence.ts](src/main/agent-hooks/server/server-authority-evidence.ts)
- [src/main/agent-hooks/server/server-claude-status-rules.ts](src/main/agent-hooks/server/server-claude-status-rules.ts)
- [src/main/agent-hooks/server/server-cleanup.ts](src/main/agent-hooks/server/server-cleanup.ts)
- [src/main/agent-hooks/server/server-constants.ts](src/main/agent-hooks/server/server-constants.ts)
- [src/main/agent-hooks/server/server-hydration.ts](src/main/agent-hooks/server/server-hydration.ts)
- [src/main/agent-hooks/server/server-ingest-normalization.ts](src/main/agent-hooks/server/server-ingest-normalization.ts)
- [src/main/agent-hooks/server/server-ingest-remote.ts](src/main/agent-hooks/server/server-ingest-remote.ts)
- [src/main/agent-hooks/server/server-ingest-terminal.ts](src/main/agent-hooks/server/server-ingest-terminal.ts)
- [src/main/agent-hooks/server/server-lifecycle.ts](src/main/agent-hooks/server/server-lifecycle.ts)
- [src/main/agent-hooks/server/server-persistence.ts](src/main/agent-hooks/server/server-persistence.ts)
- [src/main/agent-hooks/server/server-relay-sessions.ts](src/main/agent-hooks/server/server-relay-sessions.ts)
- [src/main/agent-hooks/server/server-remote-envelope-normalization.ts](src/main/agent-hooks/server/server-remote-envelope-normalization.ts)
- [src/main/agent-hooks/server/server-state.ts](src/main/agent-hooks/server/server-state.ts)
- [src/main/agent-hooks/server/server-status-inference.ts](src/main/agent-hooks/server/server-status-inference.ts)
- [src/main/agent-hooks/server/server-status-retries.ts](src/main/agent-hooks/server/server-status-retries.ts)
- [src/main/agent-hooks/server/server-status-update.ts](src/main/agent-hooks/server/server-status-update.ts)
- [src/main/agent-hooks/server/server-types.ts](src/main/agent-hooks/server/server-types.ts)
- [src/main/ipc/pty/provider/state-cleanup.ts](src/main/ipc/pty/provider/state-cleanup.ts)
- [src/main/persistence/atomic-snapshot-writer.test.ts](src/main/persistence/atomic-snapshot-writer.test.ts)
- [src/main/persistence/atomic-snapshot-writer.ts](src/main/persistence/atomic-snapshot-writer.ts)
- [src/main/runtime/construction/runtime-construction-dependencies.ts](src/main/runtime/construction/runtime-construction-dependencies.ts)
- [src/main/runtime/construction/runtime-construction.ts](src/main/runtime/construction/runtime-construction.ts)
- [src/main/runtime/terminal/adoption/adopt-terminal-orphans-from-inventory.ts](src/main/runtime/terminal/adoption/adopt-terminal-orphans-from-inventory.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)
- [src/shared/__fixtures__/claude-permission-approve-deny-hooks.jsonl](src/shared/__fixtures__/claude-permission-approve-deny-hooks.jsonl)
- [src/shared/__fixtures__/claude-permission-approve-deny-hooks.meta.json](src/shared/__fixtures__/claude-permission-approve-deny-hooks.meta.json)
- [src/shared/agent-hook-listener/claude-settled-permission-requests.test.ts](src/shared/agent-hook-listener/claude-settled-permission-requests.test.ts)
- [src/shared/agent-hook-listener/claude-settled-permission-requests.ts](src/shared/agent-hook-listener/claude-settled-permission-requests.ts)
- [src/shared/agent-hook-listener/listener-event.ts](src/shared/agent-hook-listener/listener-event.ts)
- [src/shared/agent-hook-listener/reverse-file-region-scan.test.ts](src/shared/agent-hook-listener/reverse-file-region-scan.test.ts)
- [src/shared/agent-hook-listener/transcript-poll-policy.ts](src/shared/agent-hook-listener/transcript-poll-policy.ts)
- [src/shared/agent-hook-listener/transcripts/agent-transcript-poll-scheduler.ts](src/shared/agent-hook-listener/transcripts/agent-transcript-poll-scheduler.ts)
- [src/shared/agent-status/identity/agent-status-identity.ts](src/shared/agent-status/identity/agent-status-identity.ts)
- [tests/e2e/codex-ctrl-c-status.spec.ts](tests/e2e/codex-ctrl-c-status.spec.ts)

</details>



Orca provides a comprehensive subsystem that covers AI agent status detection and tracking via the backend hook server (`AgentHookServerLifecycle`, `AgentHookServerStatusUpdate`), the management of Codex, Claude, and Grok accounts as managed AI service identities, runtime home materialization for these managed accounts, and usage/rate-limit tracking. This system enables runtime credential isolation, active status indicators for AI agents, user-driven account switching, and precise usage and rate-limit visibility both programmatically and within the UI.

---

## Agent Status Detection & Hook Server Architecture

Agent status detection tracks AI agents running inside terminal PTY sessions by analyzing terminal output, OSC title sequences, and HTTP agent hook events delivered to the main process hook server.

### Implementation and Core Classes

- **`AgentHookServerLifecycle`**: Manages the HTTP server lifecycle (`start` [src/main/agent-hooks/server/server-lifecycle.ts:29-31]()), listening on a local port with token authorization (`x-orca-agent-hook-token`) and slowloris protections (`HOOK_REQUEST_SLOWLORIS_MS`) [src/main/agent-hooks/server/server-lifecycle.ts:67-80]().
- **`AgentHookServerIngestTerminal`**: Handles terminal status ingestion (`ingestTerminalStatus`) and launch resume identity seeding (`recordLaunchResumeIdentity`) [src/main/agent-hooks/server/server-ingest-terminal.ts:21-57]().
- **`AgentHookServerStatusUpdate`**: Evaluates normalized incoming status events, previewing process presence transitions (`previewHookPresence`) and resolving agent identities via `resolveAgentStatusIdentity` [src/main/agent-hooks/server/server-status-update.ts:31-149]().
- **`AgentHookServerState`**: Maintains in-memory maps of status by pane key (`lastStatusByPaneKey`), process exit evidence, and canonical status store instances (`canonicalStatusStore`) [src/main/agent-hooks/server/server-state.ts:47-88]().
- **`AgentHookServerPersistence`**: Manages atomic serialization of status entries, authority commitments, and dead pane cleanups via `buildStatusFile` and `scheduleStatusPersist` [src/main/agent-hooks/server/server-persistence.ts:24-144]().

### Diagram: Hook Ingestion & Status Transition Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
  AgentHook["Agent Hook HTTP POST"] -->|IncomingMessage| HookServer["AgentHookServerLifecycle.start"]
  HookServer -->|Route Matching| IngestTerminal["AgentHookServerIngestTerminal.ingestTerminalStatus"]
  IngestTerminal -->|Normalize Payload| StatusUpdate["AgentHookServerStatusUpdate.applyNormalizedStatus"]
  StatusUpdate -->|Preview Presence| HookPresence["previewHookPresence"]
  HookPresence -->|Resolve Identity| StatusIdentity["resolveAgentStatusIdentity"]
  StatusIdentity -->|Commit Mutation| ServerState["AgentHookServerState.state"]
```

Sources:
[src/main/agent-hooks/server/server-lifecycle.ts:29-171](),
[src/main/agent-hooks/server/server-ingest-terminal.ts:21-101](),
[src/main/agent-hooks/server/server-status-update.ts:31-149](),
[src/main/agent-hooks/server/server-state.ts:47-159]()

---

## Agent States and UI Indications

| State | Description | UI Indicator |
| :---------- | :---------------------------------------- | :---------------------------------------- |
| `working` | Agent actively processing requests | Pulsing blue or green dot |
| `blocked` | Agent encountered blocking condition/error | Red alert icon |
| `waiting` | Agent awaiting input or approval | Amber pulsing dot |
| `done` | Agent task completed successfully | Green checkmark |
| `idle` | Agent CLI open but inactive | Gray dot |

Sources:
[src/renderer/src/lib/use-tab-agent.ts:1-155](),
[src/renderer/src/components/status-bar/StatusBar.tsx:1-4]()

---

## Managed Codex and Claude Account Services

Orca supports full lifecycle management of multiple Codex and Claude AI accounts within its settings, enabling users to switch active accounts that serve as billing and credential identities in runtime AI interactions.

### Account Models and Persistence

- Managed Codex and Claude accounts are declared arrays stored in global app settings: `codexManagedAccounts` and `claudeManagedAccounts`.
- Each account object contains identifiers, email, workspace labels, creation/update timestamps, and associated managed home paths.
- The active selected account per service is tracked via properties like `activeCodexManagedAccountId` and `activeClaudeManagedAccountId`.

### Runtime Home Materialization and Isolation

- To maintain credential and runtime environment isolation, each Codex managed account is provisioned a dedicated **runtime home directory** under the app's user data folder.
- The runtime construction dependencies support home resolution methods such as `prepareCodexStructuredLaunchFn` and `resolveCodexStructuredLaunchHomeFn` [src/main/runtime/construction/runtime-construction-dependencies.ts:85-90]().
- Managed account runtime homes contain only the credentials and sanitized config relevant to the selected account, preventing credential cross-contamination between sessions.

Sources:
[src/renderer/src/components/status-bar/StatusBar.tsx:1-4](),
[src/main/runtime/construction/runtime-construction-dependencies.ts:26-101]()

---

## AI Usage & Rate Limit Tracking

Orca centralizes AI usage and rate-limit tracking across multiple provider types in the main process's `RateLimitService` [src/main/rate-limits/service.ts:10-10]().

### Provider-specific Fetching Strategies

- **Claude:**
  - Primary source is the OAuth token-backed API fetching usage metrics via `fetchActiveClaudeRateLimits` [src/main/rate-limits/claude-fetcher.ts:14-18]().
  - Fallback PTY scraper runs the CLI `claude /usage` command to parse usage from TUI output via `fetchManagedAccountUsage` [src/main/rate-limits/claude-fetcher.ts:20-25]().
- **Codex:**
  - Queries the Codex Runtime JSON-RPC API for snippets of usage data via `fetchViaRpc` [src/main/rate-limits/codex-fetcher.ts:103-133]().
  - Uses a reset credit system to handle temporary soft rate limits via `consumeCodexRateLimitResetCredit` [src/main/rate-limits/codex-fetcher.ts:157-162]().

### Diagram: Status Persistence & Storage Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
  StatusUpdate["AgentHookServerStatusUpdate"] -->|Schedule Persist| Persistence["AgentHookServerPersistence.scheduleStatusPersist"]
  Persistence -->|Build File Snapshot| BuildFile["AgentHookServerPersistence.buildStatusFile"]
  BuildFile -->|Read Selected Entries| SelectedEntries["selectedStatusEntries"]
  BuildFile -->|Store Store| LastStore["LastStatusStore"]
  LastStore -->|Atomic Write| DiskPersistence["orca-data.json / Status Store"]
```

Sources:
[src/main/agent-hooks/server/server-persistence.ts:24-144](),
[src/main/rate-limits/service.ts:1-10](),
[src/main/rate-limits/codex-fetcher.ts:1-168](),
[src/main/rate-limits/claude-fetcher.ts:1-25]()

---

## AI Agent Hooks & Trust Management

Orca provides a robust system for managing AI agent hooks, allowing the application to inject custom commands into the agent's environment at specific lifecycle events.

### Hook Services

- **`CodexHookService`** [src/main/codex/hook-service.ts:20-20](): Manages hooks for Codex agents. It handles legacy cleanup, script generation, WSL runtime integration, and trust management.
- **`OpenCodeHookService`** [src/main/opencode/hook-service.ts:31-31](): Manages plugin sources and endpoint routing for OpenCode sessions. It handles the installation of status plugins and configuration overlays for OpenCode 1 and 2 [src/main/opencode/hook-service.ts:124-149]().

### Hook Trust Management (Codex)

- **`CodexTrustEntry`** [src/main/codex/config-toml-trust.ts:32-55](): Represents a single entry in the hook trust configuration, including source path, event label, command, and hash.
- **`computeTrustedHash`** [src/main/codex/config-toml-trust.ts:64-66](): Computes a hash for a hook entry to verify its integrity.
- **`upsertHookTrustEntries`** [src/main/codex/config-toml-trust.ts:102-111](): Adds or updates hook trust entries in the configuration file.

Sources:
[src/main/codex/hook-service.ts:1-28](),
[src/main/opencode/hook-service.ts:31-149](),
[src/main/codex/config-toml-trust.ts:32-111]()

---

## Usage and Rate-Limit UI Components

Orca exposes live usage, rate limit, and account information in the renderer via specialized UI components:

- **`StatusBar`** [src/renderer/src/components/status-bar/StatusBar.tsx:4](): Displays active accounts, usage percentage bars, and quick switcher menus.
- **`InlineUsageBars`** [src/renderer/src/components/status-bar/StatusBar.tsx:4](): Renders usage bars for various providers.
- **`ProviderDetailsMenu`** [src/renderer/src/components/status-bar/StatusBar.tsx:4](): Provides a menu for detailed provider information.
- **`ResourceUsageStatusSegment`** [src/renderer/src/components/status-bar/ResourceUsageStatusSegment.tsx:24-158](): Provides detailed resource tracking and popover summaries for background processes and agent states.

Sources:
[src/renderer/src/components/status-bar/StatusBar.tsx:1-4](),
[src/renderer/src/components/status-bar/ResourceUsageStatusSegment.tsx:1-158]()

---

# Page: Computer Use & Desktop Automation

# Computer Use & Desktop Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-pull-request-job-timeouts.mjs](.github/scripts/check-pull-request-job-timeouts.mjs)
- [.github/workflows/ci-closed-pr-caches.yml](.github/workflows/ci-closed-pr-caches.yml)
- [.github/workflows/cloud-verify.yml](.github/workflows/cloud-verify.yml)
- [.github/workflows/computer-e2e.yml](.github/workflows/computer-e2e.yml)
- [.github/workflows/computer-macos-native.yml](.github/workflows/computer-macos-native.yml)
- [.github/workflows/computer-task-benchmark.yml](.github/workflows/computer-task-benchmark.yml)
- [.github/workflows/release-javascript-benchmark.yml](.github/workflows/release-javascript-benchmark.yml)
- [config/benchmarks/computer-use/README.md](config/benchmarks/computer-use/README.md)
- [config/benchmarks/computer-use/bench.py](config/benchmarks/computer-use/bench.py)
- [config/benchmarks/computer-use/electron/main.js](config/benchmarks/computer-use/electron/main.js)
- [config/benchmarks/computer-use/fixture_gtk.py](config/benchmarks/computer-use/fixture_gtk.py)
- [config/benchmarks/computer-use/fixture_win.ps1](config/benchmarks/computer-use/fixture_win.ps1)
- [config/benchmarks/computer-use/linux_focus_probe.py](config/benchmarks/computer-use/linux_focus_probe.py)
- [config/benchmarks/computer-use/obs_win.py](config/benchmarks/computer-use/obs_win.py)
- [config/benchmarks/computer-use/obs_x11.py](config/benchmarks/computer-use/obs_x11.py)
- [config/benchmarks/computer-use/process_scope.py](config/benchmarks/computer-use/process_scope.py)
- [config/benchmarks/computer-use/providers.py](config/benchmarks/computer-use/providers.py)
- [config/benchmarks/computer-use/trial_contract.py](config/benchmarks/computer-use/trial_contract.py)
- [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs](config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs)
- [docs/site/content/docs/cli/computer-use.mdx](docs/site/content/docs/cli/computer-use.mdx)
- [native/computer-use-linux/runtime.py](native/computer-use-linux/runtime.py)
- [native/computer-use-linux/runtime_accessibility_bus_test.py](native/computer-use-linux/runtime_accessibility_bus_test.py)
- [native/computer-use-linux/runtime_keyboard_test.py](native/computer-use-linux/runtime_keyboard_test.py)
- [native/computer-use-linux/runtime_render_test.py](native/computer-use-linux/runtime_render_test.py)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift)
- [native/computer-use-windows/runtime.ps1](native/computer-use-windows/runtime.ps1)
- [skill-guides/orca-computer-use.md](skill-guides/orca-computer-use.md)
- [src/cli/computer/computer-format.ts](src/cli/computer/computer-format.ts)
- [src/cli/skills/bundled-skill-guides.ts](src/cli/skills/bundled-skill-guides.ts)
- [src/cli/specs/computer.ts](src/cli/specs/computer.ts)
- [src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts](src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts](src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.ts)
- [src/main/computer/desktop-script/desktop-script-provider-client.ts](src/main/computer/desktop-script/desktop-script-provider-client.ts)
- [src/main/computer/desktop-script/desktop-script-provider-types.ts](src/main/computer/desktop-script/desktop-script-provider-types.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts](src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts)
- [tests/e2e/computer-windows-background.e2e.ts](tests/e2e/computer-windows-background.e2e.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.ts](tests/e2e/helpers/windows-semantic-controls-fixture.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1](tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1)

</details>



The **Computer Use & Desktop Automation** subsystem provides AI agents and users with the ability to inspect, control, and automate native desktop applications running on the host OS across macOS, Windows, and Linux. It enables traversing accessibility trees of running apps, capturing screenshots, and synthesizing native input events (clicks, keystrokes, scrolls, drags) on arbitrary UI elements, complementing Orca’s internal browser and terminal automation capabilities.

This page documents the architecture, native provider implementations across macOS, Swift, Windows PowerShell, and Linux Python, sidecar transport protocols, permissions management, verification harnesses, and integration into AI agent skills.

Sources:
[src/main/computer/desktop-script/desktop-script-provider-bridge.ts:22-50](),
[config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs:9-60]()

---

## Architecture & Data Flow

The Computer Use architecture connects AI agents' natural language intents with deep native OS automation through multiple coordinated layers:

- **Natural Language / CLI / Orca Runtime Layer**: Agents express user goals like "click the Send button" which are parsed and routed into automation commands via `RuntimeRpcServer` and `OrcaRuntimeService`.
- **Electron Main Process TypeScript Client (`DesktopScriptProviderClient` & `execBridge`)**: Responsible for lifecycle management and communication with native provider helpers over Unix Domain Sockets (UDS) or standard I/O [src/main/computer/desktop-script/desktop-script-provider-bridge.ts:22-50](). Exposes core methods such as `listApps()`, `listWindows()`, `snapshot()`, and `action()`.
- **Sidecar Transport Layer**: A JSON-RPC-like line-delimited protocol connecting the Electron main client to native platform providers via script bridges (`execBridge` in `desktop-script-provider-bridge.ts`).
- **Native Providers**: Platform-specific executables (`OrcaComputerUseMacOS`, `runtime.ps1`, `runtime.py`) interacting with OS accessibility and input frameworks.

### Natural Language to Code Entity Flow

```mermaid
graph TD
    Intent["Natural Language Intent: 'Click element'"] --> CLI["orca computer action"]
    CLI --> RPC["RuntimeRpcServer"]
    RPC --> RTSvc["OrcaRuntimeService"]
    RTSvc --> Client["DesktopScriptProviderClient"]
    Client --> Bridge["execBridge() in desktop-script-provider-bridge.ts"]
    Bridge --> Sidecar["BridgeProcessFailure / runBridgeProcess()"]

    Sidecar --> MacOS["OrcaComputerUseMacOS (main.swift)"]
    Sidecar --> Windows["runtime.ps1 (PowerShell)"]
    Sidecar --> Linux["runtime.py (Python)"]

    style Intent fill:none,stroke:#333,stroke-width:2px
    style CLI fill:none,stroke:#333,stroke-width:2px
    style RPC fill:none,stroke:#333,stroke-width:2px
    style RTSvc fill:none,stroke:#333,stroke-width:2px
    style Client fill:none,stroke:#333,stroke-width:2px
    style Bridge fill:none,stroke:#333,stroke-width:2px
    style Sidecar fill:none,stroke:#333,stroke-width:2px
    style MacOS fill:none,stroke:#333,stroke-width:2px
    style Windows fill:none,stroke:#333,stroke-width:2px
    style Linux fill:none,stroke:#333,stroke-width:2px
```

Sources:
[src/main/computer/desktop-script/desktop-script-provider-bridge.ts:22-50](),
[native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:10-60]()

---

## Native Provider: macOS

The macOS native provider, **`OrcaComputerUseMacOS`**, is a Swift executable communicating over a Unix Domain Socket with the Electron main process client. It leverages macOS's Accessibility API and system frameworks to gather UI state, capture screenshots, and synthesize input.

### Accessibility Tree Traversal & App Descriptors

- Recursive inspection of UI elements is performed via the `AXUIElement` API [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:86-114]().
- `AppDescriptor` evaluates whether an application requires manual accessibility mode (such as Chromium, Electron, or Gecko-based XUL apps like Firefox) [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:86-114]().
- The provider builds a `Snapshot` including application metadata, window titles, screen-space bounds, window `CGWindowID`, and layering [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:165-187](). Each `ElementRecord` captures a unique index, `AXUIElement` handle, local frame, supported actions, signature, and disabled status [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:141-157]().

### Screenshot Capture & Input Actions

- Uses **`ScreenCaptureKit`** (macOS 12+) or CoreGraphics fallback (`CGWindowListCreateImage`) for screenshots.
- Supported input actions include `click`, `performSecondaryAction`, `setValue`, `typeText`, `pressKey`, `hotkey`, `scroll`, and `drag`.

Sources:
[native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:10-140]()

---

## Native Provider: Windows

The Windows native provider, **`runtime.ps1`**, is a PowerShell script that communicates with the Electron main process client over standard I/O [native/computer-use-windows/runtime.ps1:1-15]().

- Uses `UIAutomationClient` to inspect UI elements and construct a JSON UI tree representation [native/computer-use-windows/runtime.ps1:16-37]().
- Utilizes `System.Drawing` for capturing screenshots and Win32 API interop (`SendInput`, `PostMessage`, `GetWindowRect`) via dynamic C# compilation (`Add-Type`) in `OrcaDesktopWin32` for robust input synthesis [native/computer-use-windows/runtime.ps1:38-160]().

Sources:
[native/computer-use-windows/runtime.ps1:1-120]()

---

## Native Provider: Linux

The Linux native provider, **`runtime.py`**, is a Python script communicating over standard I/O [native/computer-use-linux/runtime.py:1-10]().

- Employs `pyatspi` for AT-SPI accessibility tree traversal after verifying the desktop bus via `ensure_desktop_bus()` [native/computer-use-linux/runtime.py:104-127]().
- Handles GTK4 coordinate offsets using `Placement` and `GeometryReader` utilities [native/computer-use-linux/runtime.py:152-217]().
- Relies on system tools for screenshots and event simulation.

Sources:
[native/computer-use-linux/runtime.py:1-115]()

---

## Sidecar Transport & Bridge Execution

The Electron main process invokes platform-specific runtimes via `execBridge` in `src/main/computer/desktop-script/desktop-script-provider-bridge.ts` [src/main/computer/desktop-script/desktop-script-provider-bridge.ts:22-50]().

- **Windows Execution Policy Handling**: Automatically handles PowerShell execution policy restrictions, retrying with `Bypass` policy if default execution policies block the script start [src/main/computer/desktop-script/desktop-script-provider-bridge.ts:30-50]().
- **Linux Python Interpreter Fallback**: Attempts `python3` from `PATH` first, falling back to `/usr/bin/python3` if PyGObject is missing in virtual environments or alternative interpreters [src/main/computer/desktop-script/desktop-script-provider-bridge.ts:53-100]().
- **Timeouts & Process Lifecycle**: Enforces strict request timeouts (30s) with graceful `SIGTERM` followed by forced `SIGKILL` escalation via `runBridgeProcess()` [src/main/computer/desktop-script/desktop-script-provider-bridge.ts:141-205]().

### Bridge Execution Flow

```mermaid
graph TD
    Call["execBridge(platform, scriptPath, operationPath)"] --> CheckPlatform{Platform == windows?}
    CheckPlatform -- Yes --> WinRun["Run PowerShell with preferred policy"]
    WinRun --> WinPolicyCheck{Blocked by Policy?}
    WinPolicyCheck -- Yes --> WinRetry["Retry with Bypass execution policy"]
    WinPolicyCheck -- No --> WinSuccess["Return stdout/stderr"]

    CheckPlatform -- No --> LinuxRun["Run python3 script"]
    LinuxRun --> LinuxImportCheck{PyGObject Available?}
    LinuxImportCheck -- No --> LinuxFallback["Retry with /usr/bin/python3"]
    LinuxImportCheck -- Yes --> LinuxSuccess["Return stdout/stderr"]

    style Call fill:none,stroke:#333,stroke-width:2px
    style CheckPlatform fill:none,stroke:#333,stroke-width:2px
    style WinRun fill:none,stroke:#333,stroke-width:2px
    style WinPolicyCheck fill:none,stroke:#333,stroke-width:2px
    style WinRetry fill:none,stroke:#333,stroke-width:2px
    style WinSuccess fill:none,stroke:#333,stroke-width:2px
    style LinuxRun fill:none,stroke:#333,stroke-width:2px
    style LinuxImportCheck fill:none,stroke:#333,stroke-width:2px
    style LinuxFallback fill:none,stroke:#333,stroke-width:2px
    style LinuxSuccess fill:none,stroke:#333,stroke-width:2px
```

Sources:
[src/main/computer/desktop-script/desktop-script-provider-bridge.ts:22-100]()

---

## Permissions & Verification Harness

Computer use requires OS accessibility permissions. Verification scripts (`verify-computer-native.mjs`) test native provider handshakes, Python package imports, and platform test suites across macOS, Windows, and Linux [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs:9-60]().

- **Windows Handshake**: Spawns `runtime.ps1` with a test operation payload to verify UIA assembly loading and JSON output formatting [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs:125-160]().
- **Linux Tests**: Runs portal file tests and accessibility bus checks [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs:17-48]().
- **CI Pipelines**: Workflows in `.github/workflows/computer-e2e.yml` execute native integration tests and benchmark suites [/.github/workflows/computer-e2e.yml:70-111]().

Sources:
[config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs:9-60](),
[.github/workflows/computer-e2e.yml:70-111]()

---

## AI Agent Integration & Skills

Computer Use functionality is exposed to AI agents via the bundled **`orca-computer-use` skill** and CLI commands (`orca computer`) [skills/orca-computer-use.md:1-20]().

- **Core Loop**: Agents follow a structured cycle of capabilities check, app listing, state inspection (`get-app-state`), action execution (`click`, `set-value`, `type-text`), and condition waiting (`wait`) [skills/orca-computer-use.md:25-70]().
- **Documentation**: Detailed agent guidance is maintained in `skills/orca-computer-use.md` and user-facing docs in `docs/site/content/docs/cli/computer-use.mdx` [docs/site/content/docs/cli/computer-use.mdx:1-50]().

Sources:
[skills/orca-computer-use.md:1-46](),
[docs/site/content/docs/cli/computer-use.mdx:1-50]()

---

# Page: Mobile Emulator Pane

# Mobile Emulator Pane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/discovery/command-suggestion-destructive-families.test.ts](src/cli/discovery/command-suggestion-destructive-families.test.ts)
- [src/cli/index.test.ts](src/cli/index.test.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/cli/orchestration/agent-view.test.ts](src/cli/orchestration/agent-view.test.ts)
- [src/cli/runtime/client.ts](src/cli/runtime/client.ts)
- [src/main/browser/client-hosts/file-transfers/browser-client-file-channel-reconnect.test.ts](src/main/browser/client-hosts/file-transfers/browser-client-file-channel-reconnect.test.ts)
- [src/main/browser/client-hosts/file-transfers/browser-client-upload-buffer-retention.test.ts](src/main/browser/client-hosts/file-transfers/browser-client-upload-buffer-retention.test.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)

</details>



The **Mobile Emulator Pane** integrates iOS Simulator and Android Emulator functionality into the Orca desktop environment. It enables live video streaming of mobile device screens, gesture and keyboard input injection, session lifecycle management, and AI agent orchestration of mobile devices using CLI commands and skills. This allows users and AI agents to remotely control mobile emulators for testing, automation, and interaction from within Orca.

This page documents the full technical implementation of this subsystem, covering the renderer UI surface that renders video and captures input, the main process registry and service layer that manages emulator sessions and native subprocesses, and the CLI/skill integration that exposes emulator controls to AI agents.

---

## 1. System Architecture Overview

The Mobile Emulator Pane spans multiple process layers coordinating together with native tooling to provide smooth emulation and input handling:

### Renderer Process Components

- **`EmulatorPane.tsx`**
  A React component responsible for rendering the live MJPEG video stream of the emulator screen and capturing user gestures (taps, swipes, typing). It normalizes input coordinates and forwards gestures to the main process via IPC.

- **`GestureSender.ts`**
  A utility abstracting gesture event normalization and sending these events over the IPC `emulator:input` channel to the main process.

- **`MJPEGStreamRenderer`**
  An optimized MJPEG decoder and canvas renderer that displays real-time frames streamed from native emulator tools.

- **`useMobileEmulatorAgentSetupState`**
  A React hook that monitors the installation and versioning state of the native emulator CLI skill, driving UI readiness status and hints.

### Main Process Components

- **`EmulatorRegistry`**
  The core singleton managing active emulator sessions keyed by device identifiers. It spawns native emulator subprocesses (such as `scrcpy` or `simctl`), manages their lifecycle, routes input events from the renderer to platform-specific injection commands, and forwards streamed MJPEG data back to the renderer.

- **`EmulatorService`**
  Abstracts platform-specific details, handling the mechanics of launching native mobile emulator tools, managing subprocess IO streams (video and input), and providing an API for sending emulator control commands.

- **`RuntimeClient` / `RuntimeRpcServer`**
  Exposes emulator-related CLI commands over Orca's runtime JSON-RPC transport [src/cli/runtime/client.ts:60-100]() to allow AI agents and CLI clients (`src/cli/index.ts:50-110`()) to control emulator sessions programmatically.

### External Emulator Tools

- **Android**
  - `scrcpy`: Streams device screens over MJPEG via socket and accepts input injection for gestures through TCP/local socket connections.
  - `adb`: Android Debug Bridge to issue shell commands such as input tap/swipe/text for interaction emulation.

- **iOS**
  - `simctl`: The Xcode command-line tool capable of launching/shutting down iOS simulators and injecting input events including simulated touches and keyboard input.

### High-Level Data Flow Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
  subgraph RendererProcess ["Renderer Process"]
    EP[""EmulatorPane.tsx""]
    GS[""GestureSender.ts""]
    MVS[""MJPEGStreamRenderer""]
    MEAS[""useMobileEmulatorAgentSetupState""]
  end

  subgraph MainProcess ["Main Process"]
    ERS[""EmulatorRegistry""]
    ES[""EmulatorService""]
    RPC[""RuntimeRpcServer""]
    CLI[""main() in src/cli/index.ts""]
  end

  subgraph ExternalTools ["External Tools"]
    SCR[""scrcpy (Android)""]
    ADB[""adb""]
    SIM[""simctl (iOS)""]
  end

  EP --> GS
  GS -- "IPC: emulator:input" --> ES
  ES -- "stdin/socket" --> SCR
  ES -- "shell command" --> SIM
  SCR -- "MJPEG Stream" --> MVS
  MEAS -- "window.api.cli.getInstallStatus" --> CLI

  CLI_BIN[""orca emulator CLI""] -- "JSON-RPC via RuntimeClient" --> RPC
  RPC --> ERS
  ERS --> ES
```

Sources:
`src/cli/index.ts:50-110`(),
`src/cli/runtime/client.ts:60-100`()

---

## 2. Emulator Registry and Session Management

The **`EmulatorRegistry`** in the main process centrally orchestrates emulator session lifecycles and multiplexes input and output channels.

### Key Responsibilities

- **Session Lifecycle Management**
  Maintains an in-memory map of active emulator sessions keyed by device IDs. Creates sessions on request, shuts down inactive sessions, and manages native subprocess handles. Supports multiple simultaneous emulator instances.

- **Video Stream Forwarding**
  Bridges native MJPEG video streams received from `scrcpy` to renderer IPC subscribers over the `emulator:stream` channel.

- **Input Event Routing & Injection**
  Receives normalized gesture commands from renderer IPC (`emulator:input`), converts them to platform-specific commands:
  - Android: sends `adb shell input` tap/swipe/text commands or forwards input packets over scrcpy socket.
  - iOS: executes `simctl` CLI commands to simulate taps, swipes, and keyboard input.

- **Concurrency and Ownership Locks**
  Implements exclusive input ownership per emulator session, ensuring one controlling user or AI agent at a time to avoid conflicting inputs.

- **Resource Cleanup**
  Detects closed UI tabs or idle sessions and gracefully shuts down native emulator subprocesses, releases IPC resources, and cleans up session state.

### Core Classes

- **`EmulatorRegistry`**
  - Tracks active sessions using an internal session mapping.
  - Public API to create, attach, release, and query sessions.
  - Registers IPC handlers for events and commands.
  - Handles concurrency lock verification before routing input.

- **`EmulatorService`**
  - Platform abstraction spawning and communicating with native tools (`scrcpy` for Android, `simctl` for iOS).
  - Manages subprocess lifecycle and streams (MJPEG video output, input socket).
  - Provides methods to inject tap, swipe, and type events in device coordinates.

Sources:
`src/cli/index.ts:1-50`(),
`src/cli/runtime/client.ts:1-60`()

---

## 3. AI Agent Interaction via Emulator CLI and Skills

Orca exposes mobile emulation control to AI agents through a dedicated CLI skill, enabling scripted mobile automation via command dispatching (`src/cli/index.ts:110-163`()).

### Emulator CLI Commands

| Command                     | Description                                   |
| :-------------------------- | :-------------------------------------------- |
| `orca emulator list`        | Lists currently active emulator sessions/devices. |
| `orca emulator attach <id>` | Attaches agent input focus to a session/device.     |
| `orca emulator tap <x> <y>` | Sends a tap gesture at normalized coordinates.       |
| `orca emulator swipe ...`   | Sends a swipe gesture with start/end points and timing. |
| `orca emulator type <text>` | Sends text input to the focused emulator.             |

Agents script these commands via the CLI to automate and interact with mobile emulator UIs through the `RuntimeClient` transport layer [src/cli/runtime/client.ts:95-150]().

### Agent CLI to Runtime Flow Diagram (Code Entity Space)

```mermaid
graph LR
  subgraph ReactRenderer ["React Renderer"]
    EP[""EmulatorPane.tsx""]
    ASSP[""AgentSkillSetupPanel.tsx""]
  end

  subgraph SharedResources ["Shared Resources & Config"]
    CM[""current-manifest.json""]
    BSG[""bundled-skill-guides.ts""]
  end

  subgraph CliAgentSpace ["CLI & Agent Runtime Space"]
    CLI[""main() in src/cli/index.ts""]
    RC[""RuntimeClient.call() in src/cli/runtime/client.ts""]
  end

  EP -- "requires skill" --> CLI
  ASSP -- "verifies versions" --> BSG
  BSG -- "refer to" --> CM
  CLI -- "invokes RPC" --> RC
```

Sources:
`src/cli/index.ts:110-163`(),
`src/cli/runtime/client.ts:95-150`()

---

## 4. UI Implementation: EmulatorPane Component

The user-facing UI component is the `EmulatorPane.tsx` React component within the renderer process.

### Functional Overview

- **Live Screen Display**
  Renders the emulator screen by decoding MJPEG frames received from main process IPC and drawing them on a canvas using the `MJPEGStreamRenderer` component.

- **User Gesture Capture**
  Listens for pointer and touch events on the emulator video area, capturing taps, drags/swipes, and keystrokes. Converts absolute pixel positions to normalized coordinates in `[0.0, 1.0]` relative to the device screen.

- **Sending Gestures**
  Normalized gestures are forwarded to the main process using the `GestureSender` utility via IPC on the `emulator:input` channel.

- **Agent Skill Setup State**
  Uses `useMobileEmulatorAgentSetupState` hook to track CLI and skill installation/versioning status and display hints or badge overlays about readiness.

- **Multi-Session Support**
  Supports switching between multiple connected device sessions, coordinating session state with AI agents and user input.

Sources:
`src/cli/index.ts:1-30`(),
`src/cli/runtime/client.ts:1-30`()

---

## 5. Dependency & Versioning Management

Orca’s mobile emulator integration ensures stable and secure operation by tightly controlling skill and CLI versions through programmatic checks and robust runtime error handling [src/cli/runtime/client.ts:20-50]().

### Mechanisms

- **Skill & CLI Installation Checks**
  The UI hook `useMobileEmulatorAgentSetupState` verifies skill presence, CLI binary version, and that agent platforms are supported before enabling emulator features.
- **Binary Packaging**
  Bundled native CLI executables and resources are verified during packaging with electron-builder configuration, ensuring shipped apps have correct native tools.

Sources:
`src/cli/index.ts:30-65`(),
`src/cli/runtime/client.ts:20-50`()

---

# Page: AI Vault & Session Scanner

# AI Vault & Session Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/main-blocking-sqlite-baseline.txt](config/main-blocking-sqlite-baseline.txt)
- [src/main/native-chat/agent-session-journal/database/journal-domain-database.test.ts](src/main/native-chat/agent-session-journal/database/journal-domain-database.test.ts)
- [src/main/native-chat/agent-session-journal/database/journal-domain-database.ts](src/main/native-chat/agent-session-journal/database/journal-domain-database.ts)
- [src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts](src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.test.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.test.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-source-receipt.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-source-receipt.ts)
- [src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts](src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-import-rows.ts](src/main/native-chat/agent-session-journal/journal-domain-import-rows.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-import.ts](src/main/native-chat/agent-session-journal/journal-domain-import.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts](src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)

</details>



The **AI Vault** subsystem in Orca serves as the centralized platform for scanning, parsing, and extracting session data from multiple AI agent products. The subsystem is responsible for consolidating session histories and usage metrics spanning different agent products into a single coherent store, incorporating foreign SQLite database readers, domain profile importing, and virtualized session UI lists.

---

## Purpose and Scope

The AI Vault subsystem bridges external AI agent products (such as Claude, Codex, OpenCode, and legacy journal stores) with Orca's internal state machine and activity surfaces. Its responsibilities include:
- Scanning agent transcript files and foreign SQLite databases across local and remote hosts.
- Managing incremental parse caching and schema transitions.
- Providing virtualized session lists and resume capabilities in the renderer.

Sources:
[src/renderer/src/i18n/en-runtime-required.json:27-56]()

---

## Session Scanner Architecture

The session scanner comprises multiple parsers, each tailored to a specific AI agent product session data format or foreign SQLite reader.

### Supported Agent Session Sources & Foreign SQLite Readers

- **Claude & Codex Sessions**
  JSON Lines logs encoding conversation turns, timestamps, and usage counts.
- **OpenCode Sessions**
  SQLite databases tracking operational token usage, cache hits, and session events via `session-scanner-opencode-sqlite.ts` [config/main-blocking-sqlite-baseline.txt:21-26]().
- **Journal Domain & Legacy Databases**
  Chat journals migrated via `importJournalDomainProfile` [src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts:13-16]() and reconciled through `reconcileJournalLegacySource` [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts:33]() using readers like `openJournalLegacySource` [src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts:10-13]() and worker entrypoints (`journal-sql-reader-entry.ts`) [src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts:1-25]().

Sources:
[src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts:1-60](),
[src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts:1-22](),
[src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts:1-43]()

---

### Parsing, Domain Profile Import & Data Flow

When upgrading legacy chat stores or scanning foreign SQLite structures, Orca copies immutable domain profiles without re-interpreting raw transcripts:

```mermaid
flowchart TD
  subgraph Source["Foreign / Legacy SQLite DB"]
    LD["journal_sessions\n& agent_session_records\n(src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts)"]
  end

  subgraph Import["Domain Profile Import"]
    IMP["importJournalDomainProfile()\n(src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)"]
    CAT["copyChatCatalog()\n(src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)"]
    PROF["copyProfileTable()\n(src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)"]
  end

  subgraph Destination["Incremental Store"]
    DEST["agent-session-domain.db\n(src/main/native-chat/agent-session-journal/database/journal-domain-database.ts)"]
  end

  LD --> IMP
  IMP --> CAT
  IMP --> PROF
  CAT --> DEST
  PROF --> DEST
```
Sources:
[src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts:13-114](),
[src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts:10-47](),
[src/main/native-chat/agent-session-journal/database/journal-domain-database.ts:33-84]()

---

## AI Vault Panel & Virtualized UI Surfaces

The **AI Vault Panel** in the renderer provides an interface to explore parsed session histories with robust error handling for locked databases or missing scanners (tracked via keys like `aiVault.scanIssues.openCodeDatabaseBusy` and `aiVault.scanIssues.scannerMissing`) [src/renderer/src/i18n/en-runtime-required.json:28-45]().

### Key Features
- **Virtualized Session Lists:** Renders thousands of sessions efficiently.
- **Session Resumption & Continuation:** Restores precise CLI arguments and environment variables.
- **Error & Busy State Management:** Gracefully handles locked SQLite WAL files and unreadable write-ahead logs (`aiVault.scanIssues.openCodeWriteAheadLogUnreadable`) [src/renderer/src/i18n/en-runtime-required.json:36]().

Sources:
[src/renderer/src/i18n/en-runtime-required.json:27-56]()

---

## Summary Diagram: Natural Language Space to Code Entity Space

```mermaid
flowchart TD
  subgraph NLSpace["Natural Language Space"]
    A["AI Vault Session Scanner"]
    B["Foreign SQLite Reader"]
    C["Legacy Journal Reconciler"]
  end

  subgraph CodeSpace["Code Entity Space"]
    SCANNER["scanAiVaultSessions()\n(src/main/ai-vault/session-scanner.ts)"]
    IMPORT["importJournalDomainProfile()\n(src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts)"]
    RECONCILE["reconcileJournalLegacySource()\n(src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts)"]
    WORKER["journalSqlReaderEntry\n(src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts)"]
  end

  A --> SCANNER
  B --> WORKER
  C --> IMPORT
  C --> RECONCILE
```
Sources:
[config/main-blocking-sqlite-baseline.txt:3-26](),
[src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts:13-60](),
[src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts:33-73](),
[src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts:1-43]()

---

## References and Source Files

- Runtime localization & Vault scan issue error catalogs:
  [src/renderer/src/i18n/en-runtime-required.json:27-56]()
- Domain profile import implementation:
  [src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts:1-114]()
- Domain database initialization and schema versioning:
  [src/main/native-chat/agent-session-journal/database/journal-domain-database.ts:33-152]()
- Legacy source opening and schema projection:
  [src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts:1-102]()
- Legacy source reconciliation after downgrade:
  [src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts:33-73]()
- SQL reader worker entrypoint:
  [src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts:1-43]()
- Main thread blocking SQLite baseline rules:
  [config/main-blocking-sqlite-baseline.txt:3-26]()

Sources:
[src/renderer/src/i18n/en-runtime-required.json](),
[src/main/native-chat/agent-session-journal/database/journal-domain-profile-import.ts](),
[src/main/native-chat/agent-session-journal/database/journal-domain-database.ts](),
[src/main/native-chat/agent-session-journal/database/journal-legacy-source.ts](),
[src/main/native-chat/agent-session-journal/database/journal-legacy-reconcile.ts](),
[src/main/native-chat/agent-session-journal/journal-sql-reader-entry.ts](),
[config/main-blocking-sqlite-baseline.txt]()

---

# Page: Build, Packaging & Release

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-dependency-audit/action.yml](.github/actions/prepare-dependency-audit/action.yml)
- [.github/workflows/adhoc-mac-build.yml](.github/workflows/adhoc-mac-build.yml)
- [.github/workflows/daily-mac-build.yml](.github/workflows/daily-mac-build.yml)
- [.github/workflows/dependency-security.yml](.github/workflows/dependency-security.yml)
- [.github/workflows/dev-channel-win-build.yml](.github/workflows/dev-channel-win-build.yml)
- [.github/workflows/dev-channel-win-publish.yml](.github/workflows/dev-channel-win-publish.yml)
- [.github/workflows/hourly-mac-build.yml](.github/workflows/hourly-mac-build.yml)
- [.github/workflows/node-server-tests.yml](.github/workflows/node-server-tests.yml)
- [.github/workflows/release-cut.yml](.github/workflows/release-cut.yml)
- [.github/workflows/release-mac-build.yml](.github/workflows/release-mac-build.yml)
- [.github/workflows/ssh-hostile-hosts.yml](.github/workflows/ssh-hostile-hosts.yml)
- [.github/workflows/ssh-windows-hosts.yml](.github/workflows/ssh-windows-hosts.yml)
- [.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml](.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml)
- [.github/workflows/wsl-orcad-e2e.yml](.github/workflows/wsl-orcad-e2e.yml)
- [config/build-plugins/cli-main-entry-names.ts](config/build-plugins/cli-main-entry-names.ts)
- [config/build-plugins/rollup-warning-filter.ts](config/build-plugins/rollup-warning-filter.ts)
- [config/cargo-deny.toml](config/cargo-deny.toml)
- [config/dependency-security.md](config/dependency-security.md)
- [config/electron-builder.config.cjs](config/electron-builder.config.cjs)
- [config/scripts/development/launch/run-electron-vite-dev.mjs](config/scripts/development/launch/run-electron-vite-dev.mjs)
- [config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs](config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs)
- [config/scripts/release/publication/create-draft-release.mjs](config/scripts/release/publication/create-draft-release.mjs)
- [config/scripts/release/publication/create-draft-release.test.mjs](config/scripts/release/publication/create-draft-release.test.mjs)
- [config/scripts/web-build/execution/run-vite-web-build.mjs](config/scripts/web-build/execution/run-vite-web-build.mjs)
- [docs/reference/plugin-authoring.md](docs/reference/plugin-authoring.md)
- [docs/reference/plugin-listing-policy.md](docs/reference/plugin-listing-policy.md)
- [electron.vite.config.ts](electron.vite.config.ts)
- [skill-guides/orca-cli/references/plugins.md](skill-guides/orca-cli/references/plugins.md)
- [skill-guides/orca-plugin-authoring.md](skill-guides/orca-plugin-authoring.md)
- [skill-guides/orca-plugin-authoring/references/cli.md](skill-guides/orca-plugin-authoring/references/cli.md)
- [skill-guides/orca-plugin-authoring/references/recipes.md](skill-guides/orca-plugin-authoring/references/recipes.md)
- [skill-guides/orca-plugin-authoring/references/workflow.md](skill-guides/orca-plugin-authoring/references/workflow.md)
- [src/cli/plugins/authoring/plugin-folder-validation.ts](src/cli/plugins/authoring/plugin-folder-validation.ts)
- [src/cli/specs/plugin-view.ts](src/cli/specs/plugin-view.ts)
- [src/cli/specs/plugin.ts](src/cli/specs/plugin.ts)
- [src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs](src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs)
- [src/main/plugins/artifacts/plugin-contained-artifact.ts](src/main/plugins/artifacts/plugin-contained-artifact.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.test.ts](src/main/plugins/artifacts/plugin-host-call-validation.test.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.ts](src/main/plugins/artifacts/plugin-host-call-validation.ts)
- [src/main/plugins/panels/plugin-panel-bridge.ts](src/main/plugins/panels/plugin-panel-bridge.ts)
- [vite.web.config.ts](vite.web.config.ts)

</details>



This page provides a high-level overview of how Orca's source code is built, packaged, and released as production-ready applications. It focuses on packaging configurations using `electron-builder` [config/electron-builder.config.cjs:1-5](), platform-specific build/signing/notarization requirements, native dependency management [config/scripts/rebuild-native-deps.mjs:1-10](), and GitHub Actions pipelines for continuous integration and release control [`.github/workflows/release-cut.yml:1-10]()]. 

As a parent page, this section summarizes high-level concerns. For detailed technical implementation, workflows, and subsystem assets, refer to the child pages:
- For CI pipelines, test sharding, and E2E suites, see [CI/CD & Testing](#9.1).
- For AI agent skills, repo guidelines, and lint ratchets, see [Agent Skills & AI Coding Guidelines](#9.2).
- For telemetry events, crash reporting, and operational reliability gates, see [Diagnostics, Telemetry & Reliability Gates](#9.3).
- For the Next.js documentation site and release assets, see [Documentation Site & Assets](#9.4).

---

## Packaging Configuration

Orca uses `electron-builder` to produce distributable applications for Windows, macOS, and Linux. The main packaging configuration resides in `config/electron-builder.config.cjs`, defining platform-specific resource inclusions, exclusions, native binary handling, and post-package verification [config/electron-builder.config.cjs:1-154]().

### Diagram: Packaging Architecture (Code Entity Space)
```mermaid
graph TD
    Config["electron-builder.config.cjs \n \"config/electron-builder.config.cjs\""] --> AsarPack["ASAR Archive \"app.asar\" \n \"config/electron-builder.config.cjs\""]
    Config --> ExtraRes["extraResources \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Relay["out/relay \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Skills["resources/skills \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Plugins["resources/plugins/launch \n \"config/electron-builder.config.cjs\""]
    Config --> Rebuild["electronBuilderNativeRebuild \n \"config/electron-builder.config.cjs\""]
```
Sources: [config/electron-builder.config.cjs:1-154]()

- **ASAR Packaging:** Most runtime code is compressed inside `app.asar`. Critical runtime binaries, CLI tools (`out/cli/**`), and process hosts are left unpacked as `extraResources` for direct execution [config/electron-builder.config.cjs:108-154]().
- **Source Exclusion:** Development trees (`src/`, `config/`, `mobile/`, `native/`) and tests are pruned from packaged builds to optimize download sizes [config/scripts/electron-builder-config.test.mjs:25-44]().

Sources: [config/electron-builder.config.cjs:1-154](), [config/scripts/electron-builder-config.test.mjs:25-44]()

---

## macOS Hardened Runtime & Notarization

macOS builds leverage Apple's Hardened Runtime and automated notarization via environment flags (`ORCA_MAC_RELEASE`, `ORCA_MAC_HOURLY`, `ORCA_MAC_ADHOC`) [config/electron-builder.config.cjs:65-80](). Helper executables such as notification status handlers are signed with specialized entitlements and placed under `Contents/MacOS` [config/scripts/electron-builder-config.test.mjs:122-128]().

Sources: [config/electron-builder.config.cjs:65-80](), [config/scripts/electron-builder-config.test.mjs:122-128]()

---

## Release Pipeline & Channels

Release orchestration is managed through GitHub Actions (`.github/workflows/release-cut.yml`, `.github/workflows/hourly-mac-build.yml`, `.github/workflows/daily-mac-build.yml`), automating version bumping, artifact matrices, code signing, and publishing [`.github/workflows/release-cut.yml:1-50](), [.github/workflows/hourly-mac-build.yml:1-35](), [.github/workflows/daily-mac-build.yml:1-35]()].

### Diagram: Release Orchestration Flow (Code Entity Space)
```mermaid
graph TD
    WorkflowDispatch["release-cut.yml \n \".github/workflows/release-cut.yml\""] --> ResolveRef["resolveRefSha() \n \".github/workflows/release-cut.yml\""]
    ResolveRef --> DraftRel["createDraftRelease() \n \"config/scripts/create-draft-release.mjs\""]
    DraftRel --> BuildMatrix["build matrix (win32, darwin, linux) \n \"config/electron-builder.config.cjs\""]
    BuildMatrix --> SignPath["SignPath Windows Signing \n \"config/electron-builder.config.cjs\""]
    BuildMatrix --> Notarize["macOS Notarization \n \"config/electron-builder.config.cjs\""]
```
Sources: [`.github/workflows/release-cut.yml:1-50](), [config/electron-builder.config.cjs:1-154](), [config/scripts/create-draft-release.mjs:1-50]()

Sources: [`.github/workflows/release-cut.yml:1-50](), [.github/workflows/hourly-mac-build.yml:1-35](), [.github/workflows/daily-mac-build.yml:1-35]()

---

## Native Dependency Management

Native modules like `node-pty` and `@vscode/windows-process-tree` require strict ABI compatibility with the Electron runtime. Rebuilding and validation scripts ensure binary compatibility across platforms [config/scripts/rebuild-native-deps.mjs:1-10]().

- **Rebuild Script:** `config/scripts/rebuild-native-deps.mjs` handles module compilation against the target Electron version [config/scripts/rebuild-native-deps.mjs:1-169]().
- **Pruning:** `config/packaged-runtime-node-modules.cjs` strips out-of-architecture binaries prior to packaging [config/packaged-runtime-node-modules.cjs:199-203]().

Sources: [config/scripts/rebuild-native-deps.mjs:1-169](), [config/packaged-runtime-node-modules.cjs:199-203]()

---

## Child Pages & Detailed Scoping

For detailed technical guides and deep dives into specific subsystems, refer to the child pages:
- **[CI/CD & Testing](#9.1)** — Detailed breakdowns of GitHub Actions workflow files, PR validation matrices, E2E sharding, and test execution harnesses.
- **[Agent Skills & AI Coding Guidelines](#9.2)** — Documentation on `skills/`, repo rules (`AGENTS.md`/`CLAUDE.md`), and validation scripts.
- **[Diagnostics, Telemetry & Reliability Gates](#9.3)** — Telemetry collection, crash reporting schemas, and operational ratchets.
- **[Documentation Site & Assets](#9.4)** — Next.js docs site (`docs/`), reference materials, and asset generation pipelines.

---

# Page: CI/CD & Testing

# CI/CD & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-pinned-orca-release/action.yml](.github/actions/download-pinned-orca-release/action.yml)
- [.github/actions/install-node-dependencies/action.yml](.github/actions/install-node-dependencies/action.yml)
- [.github/actions/prepare-native-runtime/action.yml](.github/actions/prepare-native-runtime/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci-cache-warmup-platform-jobs.yml](.github/workflows/ci-cache-warmup-platform-jobs.yml)
- [.github/workflows/ci-cache-warmup-platforms.yml](.github/workflows/ci-cache-warmup-platforms.yml)
- [.github/workflows/ci-cache-warmup.yml](.github/workflows/ci-cache-warmup.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/golden-e2e-experiment.yml](.github/workflows/golden-e2e-experiment.yml)
- [.github/workflows/linux-wayland-gpu-sandbox.yml](.github/workflows/linux-wayland-gpu-sandbox.yml)
- [.github/workflows/mobile-ios-release.yml](.github/workflows/mobile-ios-release.yml)
- [.github/workflows/mobile.yml](.github/workflows/mobile.yml)
- [.github/workflows/packaged-browser-e2e.yml](.github/workflows/packaged-browser-e2e.yml)
- [.github/workflows/performance-contracts.yml](.github/workflows/performance-contracts.yml)
- [.github/workflows/pr-test-loc.yml](.github/workflows/pr-test-loc.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/preflight-cli-platforms.yml](.github/workflows/preflight-cli-platforms.yml)
- [.github/workflows/terminal-perf.yml](.github/workflows/terminal-perf.yml)
- [.github/workflows/unit-plan.yml](.github/workflows/unit-plan.yml)
- [.github/workflows/unit-selection-evidence.yml](.github/workflows/unit-selection-evidence.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/windows-wsl-e2e.yml](.github/workflows/windows-wsl-e2e.yml)
- [.oxlintrc.json](.oxlintrc.json)
- [cloud/apps/push/package.json](cloud/apps/push/package.json)
- [cloud/apps/relay-fence-broker/package.json](cloud/apps/relay-fence-broker/package.json)
- [cloud/apps/relay/package.json](cloud/apps/relay/package.json)
- [cloud/packages/cloud-database/src/cloud-notifications.test.ts](cloud/packages/cloud-database/src/cloud-notifications.test.ts)
- [cloud/packages/postgres-schema/src/schema-lock-target.test.ts](cloud/packages/postgres-schema/src/schema-lock-target.test.ts)
- [cloud/pnpm-lock.yaml](cloud/pnpm-lock.yaml)
- [cloud/pnpm-workspace.yaml](cloud/pnpm-workspace.yaml)
- [config/audit-tools/package.json](config/audit-tools/package.json)
- [config/audit-tools/pnpm-lock.yaml](config/audit-tools/pnpm-lock.yaml)
- [config/audit-tools/pnpm-workspace.yaml](config/audit-tools/pnpm-workspace.yaml)
- [config/benchmarks/computer-use/electron/package.json](config/benchmarks/computer-use/electron/package.json)
- [config/build-plugins/react-compiler-uncompiled-files.mjs](config/build-plugins/react-compiler-uncompiled-files.mjs)
- [config/build-plugins/react-compiler.ts](config/build-plugins/react-compiler.ts)
- [config/build-plugins/vitest-compiler-runtime-fallback.ts](config/build-plugins/vitest-compiler-runtime-fallback.ts)
- [config/build-plugins/vitest-react-compiler.ts](config/build-plugins/vitest-react-compiler.ts)
- [config/docker/headless-pairing/Dockerfile.build](config/docker/headless-pairing/Dockerfile.build)
- [config/flaky-test-pattern-baseline.txt](config/flaky-test-pattern-baseline.txt)
- [config/oxlint-anti-slop.json](config/oxlint-anti-slop.json)
- [config/oxlint-code-quality-type-aware.json](config/oxlint-code-quality-type-aware.json)
- [config/oxlint-performance-audit-type-aware.json](config/oxlint-performance-audit-type-aware.json)
- [config/oxlint-performance-audit.json](config/oxlint-performance-audit.json)
- [config/oxlint-plugins/anti-slop-prefilter.mjs](config/oxlint-plugins/anti-slop-prefilter.mjs)
- [config/oxlint-plugins/app-store-performance.mjs](config/oxlint-plugins/app-store-performance.mjs)
- [config/oxlint-plugins/ime-enter-guard.mjs](config/oxlint-plugins/ime-enter-guard.mjs)
- [config/oxlint-plugins/quadratic-buffer-concat.mjs](config/oxlint-plugins/quadratic-buffer-concat.mjs)
- [config/oxlint-plugins/renderer-scrollbar-style.mjs](config/oxlint-plugins/renderer-scrollbar-style.mjs)
- [config/oxlint-react-doctor.json](config/oxlint-react-doctor.json)
- [config/package.json](config/package.json)
- [config/patches/dependency-security.md](config/patches/dependency-security.md)
- [config/patches/node-pty@1.1.0.patch](config/patches/node-pty@1.1.0.patch)
- [config/patches/vitest@5.0.5.patch](config/patches/vitest@5.0.5.patch)
- [config/performance-audit.md](config/performance-audit.md)
- [config/react-compiler-hazard-baseline.txt](config/react-compiler-hazard-baseline.txt)
- [config/reliability-gates.jsonc](config/reliability-gates.jsonc)
- [config/scripts/ci/sharding/ci-shard-timings.json](config/scripts/ci/sharding/ci-shard-timings.json)
- [config/scripts/preflight/changed-checks/secondary-scan-directive-pattern.mjs](config/scripts/preflight/changed-checks/secondary-scan-directive-pattern.mjs)
- [config/scripts/static-analysis/ratchets/react-compiler/check-react-compiler-compat-ratchet.mjs](config/scripts/static-analysis/ratchets/react-compiler/check-react-compiler-compat-ratchet.mjs)
- [config/scripts/static-analysis/ratchets/react-compiler/react-compiler-hazards.mjs](config/scripts/static-analysis/ratchets/react-compiler/react-compiler-hazards.mjs)
- [config/scripts/static-analysis/ratchets/react-compiler/react-compiler-hazards.test.mjs](config/scripts/static-analysis/ratchets/react-compiler/react-compiler-hazards.test.mjs)
- [config/scripts/static-analysis/repository-layout/check-workspace-layout-rules.mjs](config/scripts/static-analysis/repository-layout/check-workspace-layout-rules.mjs)
- [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs](config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs)
- [config/scripts/workflow/source-routing/pr-feature-area-e2e-source-routes.mjs](config/scripts/workflow/source-routing/pr-feature-area-e2e-source-routes.mjs)
- [config/tsconfig.node.json](config/tsconfig.node.json)
- [config/tsconfig.tc.cli.json](config/tsconfig.tc.cli.json)
- [config/tsconfig.tc.web.json](config/tsconfig.tc.web.json)
- [config/tsconfig.test.pane-launch.json](config/tsconfig.test.pane-launch.json)
- [config/tsconfig.web.json](config/tsconfig.web.json)
- [config/vitest.performance.config.ts](config/vitest.performance.config.ts)
- [docs/readme/ci-runners.md](docs/readme/ci-runners.md)
- [docs/readme/terminal-perf.md](docs/readme/terminal-perf.md)
- [docs/site/package.json](docs/site/package.json)
- [docs/site/pnpm-lock.yaml](docs/site/pnpm-lock.yaml)
- [docs/site/pnpm-workspace.yaml](docs/site/pnpm-workspace.yaml)
- [mobile/Gemfile](mobile/Gemfile)
- [mobile/Gemfile.lock](mobile/Gemfile.lock)
- [mobile/package.json](mobile/package.json)
- [mobile/pnpm-lock.yaml](mobile/pnpm-lock.yaml)
- [mobile/pnpm-workspace.yaml](mobile/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/main/daemon/daemon-entry.ts](src/main/daemon/daemon-entry.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts)
- [src/main/network/best-effort-socket-type-of-service.test.ts](src/main/network/best-effort-socket-type-of-service.test.ts)
- [src/main/network/best-effort-socket-type-of-service.ts](src/main/network/best-effort-socket-type-of-service.ts)
- [src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts](src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts)
- [src/main/runtime/construction/orca-runtime.test.ts](src/main/runtime/construction/orca-runtime.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts)
- [src/main/speech/openai-compatible-speech-provider-store.test.ts](src/main/speech/openai-compatible-speech-provider-store.test.ts)
- [src/main/startup/configure-process.test.ts](src/main/startup/configure-process.test.ts)
- [src/main/startup/configure-process.ts](src/main/startup/configure-process.ts)
- [src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts](src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts)
- [src/main/startup/windows-startup/windows-user-data-acl.test.ts](src/main/startup/windows-startup/windows-user-data-acl.test.ts)
- [src/main/windows/windows-pty-job.win32.test.ts](src/main/windows/windows-pty-job.win32.test.ts)
- [src/main/workspaces/creation/worktree-create-in-flight.test.ts](src/main/workspaces/creation/worktree-create-in-flight.test.ts)
- [src/main/wsl/execution/wsl-command-channel.test.ts](src/main/wsl/execution/wsl-command-channel.test.ts)
- [src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx](src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts](src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts)
- [src/renderer/src/components/terminal-pane/layout/split/pane-split-startup.ts](src/renderer/src/components/terminal-pane/layout/split/pane-split-startup.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts](src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/pane-transport-options.ts](src/renderer/src/components/terminal-pane/pty-connection/pane-transport-options.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/startup/pty-pane-startup.ts](src/renderer/src/components/terminal-pane/pty-connection/startup/pty-pane-startup.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts](src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts)
- [src/renderer/src/components/terminal-pane/pty-transport/delivery/pty-dispatcher-pi-routing.test.ts](src/renderer/src/components/terminal-pane/pty-transport/delivery/pty-dispatcher-pi-routing.test.ts)
- [src/renderer/src/components/terminal-pane/pty-transport/input/pty-input-write-queue.test.ts](src/renderer/src/components/terminal-pane/pty-transport/input/pty-input-write-queue.test.ts)
- [src/renderer/src/components/terminal-pane/pty-transport/input/pty-preconnect-input-buffer.test.ts](src/renderer/src/components/terminal-pane/pty-transport/input/pty-preconnect-input-buffer.test.ts)
- [src/renderer/src/hooks/ipc-events/terminal-request-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-request-ipc-bridge.ts)
- [src/renderer/src/store/terminals/terminal-actions.ts](src/renderer/src/store/terminals/terminal-actions.ts)
- [src/renderer/src/store/terminals/terminal-contracts.ts](src/renderer/src/store/terminals/terminal-contracts.ts)
- [src/renderer/src/store/terminals/terminal-state.ts](src/renderer/src/store/terminals/terminal-state.ts)
- [src/shared/mcp/configuration/mcp-config.test.ts](src/shared/mcp/configuration/mcp-config.test.ts)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [tests/e2e/agent-auto-permissions.spec.ts](tests/e2e/agent-auto-permissions.spec.ts)
- [tests/e2e/agent-descendant-process-kill.spec.ts](tests/e2e/agent-descendant-process-kill.spec.ts)
- [tests/e2e/helpers/headless-layout-oracle-hosts.ts](tests/e2e/helpers/headless-layout-oracle-hosts.ts)
- [tests/e2e/helpers/layout-compat-baseline.ts](tests/e2e/helpers/layout-compat-baseline.ts)
- [tests/e2e/helpers/packaged-old-orca.ts](tests/e2e/helpers/packaged-old-orca.ts)
- [tests/e2e/helpers/startup-exec-readiness-oracle.ts](tests/e2e/helpers/startup-exec-readiness-oracle.ts)
- [tests/e2e/helpers/workspace-layout-oracle-compare.ts](tests/e2e/helpers/workspace-layout-oracle-compare.ts)
- [tests/e2e/helpers/workspace-layout-oracle-feed.ts](tests/e2e/helpers/workspace-layout-oracle-feed.ts)
- [tests/e2e/helpers/workspace-layout-oracle-markers.ts](tests/e2e/helpers/workspace-layout-oracle-markers.ts)
- [tests/e2e/helpers/workspace-layout-oracle-model.ts](tests/e2e/helpers/workspace-layout-oracle-model.ts)
- [tests/e2e/helpers/workspace-layout-oracle-session.ts](tests/e2e/helpers/workspace-layout-oracle-session.ts)
- [tests/e2e/helpers/workspace-layout-oracle-views.ts](tests/e2e/helpers/workspace-layout-oracle-views.ts)
- [tests/e2e/helpers/workspace-layout-oracle-watch.ts](tests/e2e/helpers/workspace-layout-oracle-watch.ts)
- [tests/e2e/helpers/workspace-layout-oracle.ts](tests/e2e/helpers/workspace-layout-oracle.ts)
- [tests/e2e/layout-compat-new-desktop-on-old-server.spec.ts](tests/e2e/layout-compat-new-desktop-on-old-server.spec.ts)
- [tests/e2e/layout-compat-old-desktop-on-new-server.spec.ts](tests/e2e/layout-compat-old-desktop-on-new-server.spec.ts)
- [tests/e2e/layout-compat-old-phone-on-new-server.spec.ts](tests/e2e/layout-compat-old-phone-on-new-server.spec.ts)
- [tests/e2e/layout-compat-serve-restart-keeps-at-at-terminals.spec.ts](tests/e2e/layout-compat-serve-restart-keeps-at-at-terminals.spec.ts)
- [tests/e2e/workspace-layout-oracle-headless.spec.ts](tests/e2e/workspace-layout-oracle-headless.spec.ts)
- [tests/e2e/workspace-layout-oracle-known-on-main.ts](tests/e2e/workspace-layout-oracle-known-on-main.ts)

</details>



## Purpose and Scope

This page details the automated workflows, test execution strategies, runtime admission rules, Playwright harnesses, performance load scenarios, and static analysis/ratchet toolchains used across the Orca codebase. Orca's CI/CD pipeline is architected to handle a complex multi-process Electron application supporting native modules (`node-pty`), remote SSH/runtime connections, multi-worktree Git orchestration, and mobile companion companion apps.

---

## GitHub Actions Workflows, Sharding & Routing

Orca relies on GitHub Actions for continuous integration, preliminary path filtering, parallelized E2E sharding, and release delivery.

### PR Validation Pipeline (`pr.yml`)

The primary pull request validation workflow (`.github/workflows/pr.yml`) triggers on pull request events and uses an initial path-detection job (`code_paths`) to determine which downstream verification steps need to execute.

- **Sparse Checkouts & Diff Bases**: The checkout step uses `actions/checkout@v6` with `fetch-depth: 50` and `filter: blob:none` with sparse-checkout patterns to minimize fetch overhead [,.github/workflows/pr.yml:60-68]().
- **Root Directory Protection**: Prevents unauthorized root-level additions via `check-root-directory-entries.mjs` [.github/workflows/pr.yml:96-101]().
- **Path-Based Routing**: Outputs boolean flags for mobile dependencies, static analysis, typechecking, shell contracts, unit tests, relay integration, and e2e test files [.github/workflows/pr.yml:31-60]().

```mermaid
flowchart TD
    PR["Pull Request Event"] --> Checkout["Sparse Checkout (blob:none)"]
    Checkout --> RootGuards["Check Root Directory Entries"]
    RootGuards --> DetectPaths["Detect Changed Code Paths"]
    DetectPaths --> Classify["Classify & Route Jobs"]
    Classify --> Lint["Oxc Static Analysis & Linters"]
    Classify --> TypeCheck["TypeScript Compiler Checks"]
    Classify --> UnitTests["Vitest Unit & Integration Suites"]
    Classify --> E2ESelection["Playwright E2E Shard Allocation"]
```
Sources: [.github/workflows/pr.yml:1-125](), [config/scripts/workflow/source-routing/pr-feature-area-e2e-source-routes.mjs:1-158]()

### E2E Sharding and Routing (`e2e.yml`)

The reusable end-to-end workflow (`.github/workflows/e2e.yml`) compiles the application in E2E mode (`VITE_EXPOSE_STORE: 'true'`) and distributes test files across parallel runner shards [,.github/workflows/e2e.yml:1-100]().

- **Test Selection**: Integrates with script-based selectors (`ci-e2e-job-selection.mjs`) to run either the full test suite or a targeted set of changed specs [.github/workflows/e2e.yml:111-120]().
- **Virtual Framebuffer**: Executes headless Electron instances under `xvfb-run` across multiple parallel shards.
- **Artifact Retention**: Collects Playwright traces, console logs, and failure screenshots for inspection.

Sources: [.github/workflows/e2e.yml:1-120](), [config/scripts/workflow/source-routing/pr-feature-area-e2e-source-routes.mjs:1-158]()

---

## Unit Test Strategy and Runtime Admission

Orca executes unit and integration tests using Vitest. Depending on module requirements (such as `node:sqlite` usage, native bindings, V8 retention guarantees, or real `node-pty` streams), tests are explicitly admitted to run under the Node.js runtime rather than Bun.

### Runtime Admission Rules (`vitest-node-runtime-files.mjs`)

The module `config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs` defines explicit path inclusions for tests requiring Node.js execution:

- **SQLite & Persistence**: All tests under `src/main/sqlite/`, `src/main/persistence/`, and AI Vault parsers requiring `node:sqlite` [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs:16-53]().
- **Native PTY & Shell Interactions**: Live shell tests, real PTY integration tests (`src/**/*.node-pty.test.ts`), and shell readiness verifications [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs:58-64]().
- **Worker Threads & IPC**: Worker thread supervision, IPC socket liveness, and native messaging backpressure checks [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs:21-81]().

```mermaid
graph TD
    TestRunner["Vitest Test Suite Dispatcher"] --> ScanTests["Scan Test Files"]
    ScanTests --> CheckAdmission{"Matches NODE_RUNTIME_INCLUDE?"}
    CheckAdmission -- Yes --> NodeRuntime["Execute under Node.js Runtime"]
    CheckAdmission -- No --> DefaultRuntime["Execute under Default Runtime / Bun"]
    NodeRuntime --> SqliteTests["src/main/sqlite/**/*.test.ts"]
    NodeRuntime --> PtyTests["src/**/*.node-pty.test.ts"]
    NodeRuntime --> PersistenceTests["src/main/persistence/**/*.test.ts"]
```
Sources: [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs:1-104]()

---

## Playwright Test Harnesses

E2E testing uses Playwright's Electron automation APIs combined with robust test fixtures and environment bootstrap helpers.

### Electron App Fixture (`orca-app.ts`)

- **Isolated User Data**: Each test launches with a distinct temporary `userDataDir` to prevent state contamination [tests/e2e/helpers/orca-app.ts:144-147]().
- **Seeded Git Workspaces**: Automatically provisions a temporary Git repository with an initial commit and a pre-configured secondary worktree [tests/e2e/helpers/orca-app.ts:151-155]().
- **Onboarding Suppression**: Bypasses first-run flows by provisioning completed configuration profiles [tests/e2e/helpers/orca-app.ts:44-47]().

```mermaid
flowchart LR
    Playwright["Playwright Test"] --> LaunchFixture["orca-app.ts electron.launch()"]
    LaunchFixture --> TempData["Create Isolated userDataDir"]
    LaunchFixture --> SeedRepo["Seed Test Git Repository & Worktree"]
    LaunchFixture --> BypassOnboarding["Inject Dismissed Onboarding State"]
    BypassOnboarding --> AppReady["Electron App Ready for Interaction"]
```
Sources: [tests/e2e/helpers/orca-app.ts:1-165]()

---

## Performance & Load Scenarios

Orca includes dedicated stress tests and benchmarking suites to monitor terminal rendering health, buffer backpressure, and input latency under high-volume output conditions (referred to as OpenCode scenarios).

### Pressure Test Categories

- **Hidden Pressure Scenario**: Tests background terminals outputting data while hidden behind renderer ACK gating, ensuring output queues remain within bounds [tests/e2e/artificial-opencode-hidden-pressure-scenario.ts:99-125]().
- **Main Pressure Scenario**: Flushes massive data volumes through main-process PTYs to stress-test output schedulers.
- **Revisit Pressure Scenario**: Measures redraw latency and event loop recovery when re-focusing heavy terminal panes.

Debug hooks exposed on the renderer (`window.__terminalOutputSchedulerDebug`, `window.__terminalPtyAckGate`) permit programmatic assertions on dropped frames, queue lengths, and timer drift during test runs [tests/e2e/artificial-opencode-terminal-load.spec.ts:40-57]().

Sources: [tests/e2e/artificial-opencode-hidden-pressure-scenario.ts:1-193](), [tests/e2e/artificial-opencode-terminal-load.spec.ts:31-80]()

---

## Lint Ratchets, Static Analysis & Reliability Gates

Code quality is strictly enforced via static analysis scripts, Oxc linter configurations, ratcheted baselines, and reliability gate declarations.

### Reliability Gates (`reliability-gates.jsonc`)

The reliability gate manifest tracks experimental and production features, outlining runtime budgets, failure thresholds, and promotion criteria [config/reliability-gates.jsonc:1-81](). For example, the `terminal-output.resize-parse-barrier` gate tracks parse-barrier FIFO order during xterm resizing under various providers [config/reliability-gates.jsonc:14-37]().

### Ratchets and Static Checks (`package.json`)

The codebase enforces strict ratchets where metric counts may only decrease over time:
- **Flaky Test Pattern Baseline**: `config/flaky-test-pattern-baseline.txt` tracks disallowed test anti-patterns (such as imports of actual modules in test mocks or unauthorized polling loops) checked via `pnpm check:flaky-test-pattern-ratchet` [config/flaky-test-pattern-baseline.txt:1-87](), [package.json:55]().
- **Source Budget & Line Limits**: Enforced via `check-max-lines-ratchet` [package.json:49]().
- **Process Boundaries & State Ratchets**: Scripts such as `check-runtime-electron-ratchet.mjs` and `check-id-only-store-write-ratchet` maintain architectural separation between the Electron main process, preload bridge, and React renderer [config/scripts/ci/sharding/ci-shard-timings.json:35-36](), [package.json:60]().

```mermaid
flowchart TD
    CheckTrigger["CI / Local Lint Check"] --> RunRatchets["pnpm run check:ratchets"]
    RunRatchets --> MaxLines["Max Lines Ratchet"]
    RunRatchets --> FlakyBaseline["Flaky Test Pattern Ratchet"]
    RunRatchets --> ReliabilityGates["Reliability Gate Manifest Validation"]
    RunRatchets --> ProcessBoundaries["Electron Process Boundary Ratchets"]
    FlakyBaseline --> CheckFail{"Count > Baseline?"}
    CheckFail -- Yes --> FailCI["Fail Build (Ratchet Violation)"]
    CheckFail -- No --> PassCI["Pass Static Analysis"]
```
Sources: [config/reliability-gates.jsonc:1-81](), [config/flaky-test-pattern-baseline.txt:1-87](), [package.json:40-67](), [config/scripts/ci/sharding/ci-shard-timings.json:35-36]()

---

# Page: Agent Skills & AI Coding Guidelines

# Agent Skills & AI Coding Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [config/build-plugins/dev-rolldown-runtime-env.ts](config/build-plugins/dev-rolldown-runtime-env.ts)
- [config/build-plugins/dev-serve-config.ts](config/build-plugins/dev-serve-config.ts)
- [config/build-plugins/renderer-bundled-dev.ts](config/build-plugins/renderer-bundled-dev.ts)
- [config/build-plugins/worker-thread-entry-names.ts](config/build-plugins/worker-thread-entry-names.ts)
- [config/react-compiler-bailout-baseline.txt](config/react-compiler-bailout-baseline.txt)
- [config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs](config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs)
- [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs](config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs)
- [config/scripts/orcad-distribution/template/build-orcad-template.mjs](config/scripts/orcad-distribution/template/build-orcad-template.mjs)
- [config/scripts/preflight/changed-checks/check-changed.mjs](config/scripts/preflight/changed-checks/check-changed.mjs)
- [config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs](config/scripts/runtime-verification/desktop-transport/verify-computer-native.mjs)
- [config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs](config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs)
- [config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs](config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs)
- [config/vitest.config.ts](config/vitest.config.ts)
- [docs/agents-md-refs/component-fixtures.md](docs/agents-md-refs/component-fixtures.md)
- [docs/agents-md-refs/cross-platform-support.md](docs/agents-md-refs/cross-platform-support.md)
- [docs/agents-md-refs/git-workflow.md](docs/agents-md-refs/git-workflow.md)
- [docs/agents-md-refs/test-antipatterns.md](docs/agents-md-refs/test-antipatterns.md)
- [docs/development.md](docs/development.md)
- [docs/site/content/docs/cli/automations.mdx](docs/site/content/docs/cli/automations.mdx)
- [docs/site/content/docs/cli/computer-use.mdx](docs/site/content/docs/cli/computer-use.mdx)
- [docs/site/content/docs/cli/reference.mdx](docs/site/content/docs/cli/reference.mdx)
- [native/computer-use-linux/runtime.py](native/computer-use-linux/runtime.py)
- [native/computer-use-linux/runtime_accessibility_bus_test.py](native/computer-use-linux/runtime_accessibility_bus_test.py)
- [native/computer-use-linux/runtime_keyboard_test.py](native/computer-use-linux/runtime_keyboard_test.py)
- [native/computer-use-linux/runtime_render_test.py](native/computer-use-linux/runtime_render_test.py)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/AccessibilityWindowIdentity.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/BackgroundInputTransport.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/ForegroundEffect.swift)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SyntheticMouseClickDelivery.swift)
- [native/computer-use-windows/runtime.ps1](native/computer-use-windows/runtime.ps1)
- [skill-guides/orca-cli.md](skill-guides/orca-cli.md)
- [skill-guides/orca-cli/references/automations.md](skill-guides/orca-cli/references/automations.md)
- [skill-guides/orca-computer-use.md](skill-guides/orca-computer-use.md)
- [src/cli/computer/computer-format.ts](src/cli/computer/computer-format.ts)
- [src/cli/skills/bundled-skill-guides.ts](src/cli/skills/bundled-skill-guides.ts)
- [src/cli/specs/automations.ts](src/cli/specs/automations.ts)
- [src/cli/specs/computer.ts](src/cli/specs/computer.ts)
- [src/cli/specs/core.ts](src/cli/specs/core.ts)
- [src/cli/specs/index.ts](src/cli/specs/index.ts)
- [src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts](src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts)
- [src/main/agent-hooks/identity/agent-identity-demand.ts](src/main/agent-hooks/identity/agent-identity-demand.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-client.ts](src/main/agent-hooks/identity/agent-identity-worker-client.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-entry.ts](src/main/agent-hooks/identity/agent-identity-worker-entry.ts)
- [src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts](src/main/agent-hooks/server/testing/telemetry/server-prompt-sent-telemetry.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-manager.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts](src/main/agent-hooks/wsl-relay/wsl-hook-relay-sentinel.test.ts)
- [src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts](src/main/agent-hooks/wsl-relay/wsl-opencode-settings-lifetime.test.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.test.ts)
- [src/main/computer/desktop-script/desktop-script-provider-bridge.ts](src/main/computer/desktop-script/desktop-script-provider-bridge.ts)
- [src/main/computer/desktop-script/desktop-script-provider-client.ts](src/main/computer/desktop-script/desktop-script-provider-client.ts)
- [src/main/computer/desktop-script/desktop-script-provider-types.ts](src/main/computer/desktop-script/desktop-script-provider-types.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts](src/main/computer/desktop-script/snapshots/desktop-script-snapshot-rendering.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.test.ts)
- [src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts](src/main/computer/desktop-script/snapshots/desktop-script-subtree-snapshot.ts)
- [src/renderer/src/components/native-chat/composer/editor/NativeChatComposerField.tsx](src/renderer/src/components/native-chat/composer/editor/NativeChatComposerField.tsx)
- [src/renderer/src/components/native-chat/composer/editor/NativeChatPromptEditor.test.tsx](src/renderer/src/components/native-chat/composer/editor/NativeChatPromptEditor.test.tsx)
- [src/renderer/src/components/native-chat/composer/editor/NativeChatPromptEditor.tsx](src/renderer/src/components/native-chat/composer/editor/NativeChatPromptEditor.tsx)
- [src/renderer/src/components/native-chat/composer/editor/native-chat-agent-reference.tsx](src/renderer/src/components/native-chat/composer/editor/native-chat-agent-reference.tsx)
- [src/renderer/src/components/native-chat/composer/editor/native-chat-composer-editor-owner.tsx](src/renderer/src/components/native-chat/composer/editor/native-chat-composer-editor-owner.tsx)
- [src/renderer/src/components/native-chat/composer/editor/native-chat-composer-editor-retention.test.tsx](src/renderer/src/components/native-chat/composer/editor/native-chat-composer-editor-retention.test.tsx)
- [src/renderer/src/components/native-chat/composer/editor/native-chat-hard-break-paragraphs.ts](src/renderer/src/components/native-chat/composer/editor/native-chat-hard-break-paragraphs.ts)
- [src/renderer/src/components/native-chat/composer/editor/native-chat-prompt-document-text.ts](src/renderer/src/components/native-chat/composer/editor/native-chat-prompt-document-text.ts)
- [src/renderer/src/components/native-chat/pane/routing/StructuredAgentSessionPaneOverlayLayer.tsx](src/renderer/src/components/native-chat/pane/routing/StructuredAgentSessionPaneOverlayLayer.tsx)
- [src/renderer/src/components/sidebar/workspace-actions/deletion/use-delete-worktree-status-hydration.ts](src/renderer/src/components/sidebar/workspace-actions/deletion/use-delete-worktree-status-hydration.ts)
- [src/renderer/src/components/tab-bar/use-native-chat-naming-failure.ts](src/renderer/src/components/tab-bar/use-native-chat-naming-failure.ts)
- [src/shared/agent-launch/startup/automation-extra-agent-args.ts](src/shared/agent-launch/startup/automation-extra-agent-args.ts)
- [tests/e2e/computer-windows-background.e2e.ts](tests/e2e/computer-windows-background.e2e.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.ts](tests/e2e/helpers/windows-semantic-controls-fixture.ts)
- [tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1](tests/e2e/helpers/windows-semantic-controls-fixture.winforms.ps1)

</details>



This page documents the specialized skill sets, repo conventions (`AGENTS.md`), bundled skill guidance generation/validation pipelines, and code-quality lint ratchets governing AI agents (such as Claude or Codex) operating within the Orca codebase [AGENTS.md:1-66](), [.github/CONTRIBUTING.md:25-33]().

---

## 1. Core Agent Rules & Environment Constraints

The foundational AI agent coding standards and environmental rules are gathered in the [`AGENTS.md`](AGENTS.md) file. They prescribe imperative conventions that agents and their skills must observe to maintain system safety, scalability, and uniform code quality [AGENTS.md:1-66]().

### Primary Directory & Worktree Safety
- Agents must **operate exclusively within the primary working directory (worktree)** for all file reads and edits [AGENTS.md:16-21](). They must never follow absolute file paths produced by subagents that refer back to the main repository root, ensuring changes remain isolated [AGENTS.md:16-21]().

### Commenting & Documentation
- Writing clear, **concise, and non-obvious comments only** is required [AGENTS.md:41-44](). Comments should explain *why* a design choice was made rather than describing *how* the code works line by line [AGENTS.md:41-44]().

### File and Module Naming
- Avoid vague filenames or module names such as `helpers`, `utils`, `common`, `misc`, or `shared-stuff` [AGENTS.md:46-49](). Instead, use **domain-specific descriptive names** that precisely describe the contents (e.g., `tab-group-state.ts`, `terminal-orphan-cleanup.ts`) [AGENTS.md:46-49]().

### Cross-Platform Support
- All platform-dependent logic must be guarded by runtime checks to support macOS, Linux, and Windows [AGENTS.md:54-61](). Keyboard shortcuts, paths (`path.join`), and shell processes must be handled robustly across environments [.github/CONTRIBUTING.md:27-31]().

Sources:
[AGENTS.md:1-66]()
[.github/CONTRIBUTING.md:25-33]()

---

## 2. Orca CLI Skill & Execution Dispatch

The `orca-cli` skill provides AI agents with access to Orca’s CLI commands, enabling them to manipulate Orca-managed worktrees, terminals, repos, automations, artifacts, and embedded browsers [skill-guides/orca-cli.md:1-13]().

### CLI Command Surface & Resolution
Agents resolve the correct CLI executable for the session following environment and path precedence outlined in `skill-guides/orca-cli.md` (`ORCA_CLI_COMMAND`, `ORCA_DEV_REPO_ROOT`, `orca-ide`, or `orca`) [skill-guides/orca-cli.md:20-25](). Key namespaces include `orca repo`, `orca worktree`, `orca agent`, `orca terminal`, and `orca computer` [skill-guides/orca-cli.md:1-78]().

### Natural Language to Code Entity Bridge: CLI Dispatch

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["UserPrompt: 'Create a new worktree named agent-task with Codex'"]
    end

    subgraph "CodeEntitySpace"
        SKILL_STUB["SkillDiscoveryStub [skill-guides/orca-cli.md]()"]
        CLI_INDEX["CLIEntrypoint [src/cli/index.ts]()"]
        CORE_SPEC["CommandSpecs [src/cli/specs/core.ts]()"]
        RT_CLIENT["RuntimeClient [src/cli/runtime-client.ts]()"]
        RPC_SERVER["RpcMethods [src/main/runtime/rpc/methods/worktree.ts]()"]
    end

    NL_REQ --> SKILL_STUB
    SKILL_STUB --> CLI_INDEX
    CLI_INDEX --> CORE_SPEC
    CORE_SPEC --> RT_CLIENT
    RT_CLIENT --> RPC_SERVER
```

Sources:
[skill-guides/orca-cli.md:1-78]()
[src/cli/specs/core.ts:1-143]()

---

## 3. Computer Use & Desktop Automation Skills

The `orca-computer-use` skill drives the GUI of local application windows in the background through `orca computer`, without bringing windows forward or seizing the user's input devices where supported [skill-guides/orca-computer-use.md:1-12]().

### Core Loop & Snapshot Mechanics
- Interaction follows an iterative snapshot-act-snapshot loop: `list-apps`, `get-app-state`, and semantic actions like `click`, `set-value`, or `type-text` [docs/site/content/docs/cli/computer-use.mdx:28-41]().
- Element indexes are short-lived, sparse, and derived from `result.snapshot.treeText` [skill-guides/orca-computer-use.md:36-39]().
- Native bridges implement platform-specific accessibility APIs, such as AT-SPI on Linux (`native/computer-use-linux/runtime.py`) and Accessibility APIs on macOS (`native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift`) [native/computer-use-linux/runtime.py:1-47](), [native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:1-12]().

Sources:
[skill-guides/orca-computer-use.md:1-101]()
[docs/site/content/docs/cli/computer-use.mdx:1-106]()
[native/computer-use-linux/runtime.py:1-47]()
[native/computer-use-macos/Sources/OrcaComputerUseMacOS/main.swift:1-12]()

---

## 4. Bundled Guidance Generation & Validation

Orca bundles specialized skill guides within the CLI package. These guides are compiled and verified through automated build scripts to maintain synchronicity between markdown guides and executable CLI interfaces [src/cli/skills/bundled-skill-guides.ts:1-16]().

### Natural Language to Code Entity Bridge: Guidance Generation & Validation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_GUIDE["Authoring agent skill documentation in markdown"]
    end

    subgraph "CodeEntitySpace"
        SKILL_GUIDES["SkillGuides [skill-guides/orca-cli.md]()"]
        GEN_SCRIPT["BundleGenerator [config/scripts/skills/bundle-generation/generate-bundled-skill-guides.mjs]()"]
        BUNDLED_TS["BundledSkillGuides [src/cli/skills/bundled-skill-guides.ts]()"]
        CLI_HELP["CliHelpDispatcher [src/cli/help.ts]()"]
    end

    NL_GUIDE --> SKILL_GUIDES
    SKILL_GUIDES --> GEN_SCRIPT
    GEN_SCRIPT --> BUNDLED_TS
    BUNDLED_TS --> CLI_HELP
```

Sources:
[src/cli/skills/bundled-skill-guides.ts:1-38]()
[skill-guides/orca-cli.md:1-25]()

---

## 5. Code-Quality Lint Ratchets & Baselines

Orca enforces strict static analysis via `oxlint` rules and custom AST linters configured across the workspace [.oxlintrc.json](). To prevent regressions while accommodating legacy code paths, Orca employs file-level ratchets and baselines:

- **React Compiler Bailouts**: The [`config/react-compiler-bailout-baseline.txt`](config/react-compiler-bailout-baseline.txt:1-10) file tracks functions and files skipped by the React compiler [config/react-compiler-bailout-baseline.txt:1-2](). This baseline acts as a strict ratchet: entries may only shrink or be pruned over time [config/react-compiler-bailout-baseline.txt:1-2]().
- **Max Lines & `@ts-nocheck` Baselines**: Oversized files and legacy untyped modules are capped via static baselines. New entries are disallowed by CI check scripts.

Sources:
[config/react-compiler-bailout-baseline.txt:1-10]()

---

# Page: Diagnostics, Telemetry & Reliability Gates

# Diagnostics, Telemetry & Reliability Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/preflight-cli-platforms.yml](.github/workflows/preflight-cli-platforms.yml)
- [cloud/packages/cloud-database/src/cloud-notifications.test.ts](cloud/packages/cloud-database/src/cloud-notifications.test.ts)
- [cloud/packages/postgres-schema/src/schema-lock-target.test.ts](cloud/packages/postgres-schema/src/schema-lock-target.test.ts)
- [config/flaky-test-pattern-baseline.txt](config/flaky-test-pattern-baseline.txt)
- [config/main-sync-fs-baseline.txt](config/main-sync-fs-baseline.txt)
- [config/main-sync-spawn-baseline.txt](config/main-sync-spawn-baseline.txt)
- [config/process-host-direct-import-baseline.txt](config/process-host-direct-import-baseline.txt)
- [config/recurring-timer-baseline.txt](config/recurring-timer-baseline.txt)
- [config/reliability-gates.jsonc](config/reliability-gates.jsonc)
- [config/scripts/ci/sharding/ci-shard-timings.json](config/scripts/ci/sharding/ci-shard-timings.json)
- [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs](config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs)
- [native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SessionLockProbe.swift](native/computer-use-macos/Sources/OrcaComputerUseMacOSCore/SessionLockProbe.swift)
- [src/cli/runtime/serve/supervision/serve-install-hold.ts](src/cli/runtime/serve/supervision/serve-install-hold.ts)
- [src/cli/workspaces/folder-workspace-removal-process.test.ts](src/cli/workspaces/folder-workspace-removal-process.test.ts)
- [src/main/computer/macos-permissions/macos-computer-use-permission-status-gate.ts](src/main/computer/macos-permissions/macos-computer-use-permission-status-gate.ts)
- [src/main/computer/macos-permissions/macos-computer-use-permission-status.ts](src/main/computer/macos-permissions/macos-computer-use-permission-status.ts)
- [src/main/computer/macos-permissions/macos-computer-use-permissions.ts](src/main/computer/macos-permissions/macos-computer-use-permissions.ts)
- [src/main/emulator/android/android-command-runner.ts](src/main/emulator/android/android-command-runner.ts)
- [src/main/ipc/onboarding.ts](src/main/ipc/onboarding.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts)
- [src/main/network/best-effort-socket-type-of-service.test.ts](src/main/network/best-effort-socket-type-of-service.test.ts)
- [src/main/network/best-effort-socket-type-of-service.ts](src/main/network/best-effort-socket-type-of-service.ts)
- [src/main/orcad/browser-providers/orcad-browser-install-park.ts](src/main/orcad/browser-providers/orcad-browser-install-park.ts)
- [src/main/orcad/browser-providers/orcad-browser-provider.test.ts](src/main/orcad/browser-providers/orcad-browser-provider.test.ts)
- [src/main/orcad/browser-providers/orcad-browser-provider.ts](src/main/orcad/browser-providers/orcad-browser-provider.ts)
- [src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts](src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts)
- [src/main/runtime/construction/orca-runtime.test.ts](src/main/runtime/construction/orca-runtime.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts)
- [src/main/runtime/repositories/runtime-project-group-controller-folder-unique-mutation.test.ts](src/main/runtime/repositories/runtime-project-group-controller-folder-unique-mutation.test.ts)
- [src/main/speech/model-download-catalog.ts](src/main/speech/model-download-catalog.ts)
- [src/main/speech/model-manager.ts](src/main/speech/model-manager.ts)
- [src/main/speech/openai-compatible-speech-provider-store.test.ts](src/main/speech/openai-compatible-speech-provider-store.test.ts)
- [src/main/speech/speech-model-dir-swap.ts](src/main/speech/speech-model-dir-swap.ts)
- [src/main/speech/speech-model-download-cleanup.ts](src/main/speech/speech-model-download-cleanup.ts)
- [src/main/speech/speech-vad-model.ts](src/main/speech/speech-vad-model.ts)
- [src/main/startup/configure-process.test.ts](src/main/startup/configure-process.test.ts)
- [src/main/startup/configure-process.ts](src/main/startup/configure-process.ts)
- [src/main/startup/quit/main-process-quit.ts](src/main/startup/quit/main-process-quit.ts)
- [src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts](src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts)
- [src/main/startup/windows-startup/windows-user-data-acl.test.ts](src/main/startup/windows-startup/windows-user-data-acl.test.ts)
- [src/main/telemetry/chat-ui-launch-tip-cohort.ts](src/main/telemetry/chat-ui-launch-tip-cohort.ts)
- [src/main/telemetry/client-deferred-start.test.ts](src/main/telemetry/client-deferred-start.test.ts)
- [src/main/telemetry/client-lifecycle.test.ts](src/main/telemetry/client-lifecycle.test.ts)
- [src/main/telemetry/client-test-harness.ts](src/main/telemetry/client-test-harness.ts)
- [src/main/telemetry/client.ts](src/main/telemetry/client.ts)
- [src/main/telemetry/consent.ts](src/main/telemetry/consent.ts)
- [src/main/telemetry/experiment-cohort-props.ts](src/main/telemetry/experiment-cohort-props.ts)
- [src/main/telemetry/posthog-client-start.ts](src/main/telemetry/posthog-client-start.ts)
- [src/main/telemetry/posthog-transport.ts](src/main/telemetry/posthog-transport.ts)
- [src/main/updater/lifecycle/serve-supervisor-install-park.ts](src/main/updater/lifecycle/serve-supervisor-install-park.ts)
- [src/main/updater/mac-install/updater-mac-install-preflight.ts](src/main/updater/mac-install/updater-mac-install-preflight.ts)
- [src/main/updater/mac-install/updater-mac-install.ts](src/main/updater/mac-install/updater-mac-install.ts)
- [src/main/workspaces/creation/worktree-create-in-flight.test.ts](src/main/workspaces/creation/worktree-create-in-flight.test.ts)
- [src/main/wsl/execution/wsl-command-channel.test.ts](src/main/wsl/execution/wsl-command-channel.test.ts)
- [src/renderer/src/app-shell/use-onboarding-and-feature-tips.ts](src/renderer/src/app-shell/use-onboarding-and-feature-tips.ts)
- [src/renderer/src/components/feature-tips/FeatureTipsModal.tsx](src/renderer/src/components/feature-tips/FeatureTipsModal.tsx)
- [src/renderer/src/components/feature-tips/feature-tip-telemetry.ts](src/renderer/src/components/feature-tips/feature-tip-telemetry.ts)
- [src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx](src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts](src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts](src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts](src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts)
- [src/renderer/src/store/folder-workspaces/folder-workspace-owner-routed-mutations.test.ts](src/renderer/src/store/folder-workspaces/folder-workspace-owner-routed-mutations.test.ts)
- [src/shared/mcp/configuration/mcp-config.test.ts](src/shared/mcp/configuration/mcp-config.test.ts)
- [src/shared/remote-runtime/serve-supervisor/serve-bundle-coordination.ts](src/shared/remote-runtime/serve-supervisor/serve-bundle-coordination.ts)
- [src/shared/remote-runtime/serve-supervisor/serve-bundle-park.ts](src/shared/remote-runtime/serve-supervisor/serve-bundle-park.ts)

</details>



This page covers Orca’s systems for recording telemetry events, enforcing reliability gates, managing diagnostics, and implementing operational safety baselines. These subsystems ensure high product reliability, enable operational safety checks, support onboarding telemetry, provide user feature nags, and guard against uncaught errors or lifecycle violations.

---

## 1. Telemetry Event Infrastructure & Validator

Orca's telemetry client orchestrates event validation, consent verification, burst capping, sampling, and transmission via PostHog `[src/main/telemetry/client.ts:1-19]()`. 

### Key Implementation Components
- **Initialization & Consent (`initTelemetry`)**: Binds store references, resets session burst caps, and registers protected milestones `[src/main/telemetry/client.ts:54-63]()`. It requires both an official build identity (`stable` or `rc`) and an injected PostHog write key before creating a transport client `[src/main/telemetry/client.ts:35-38]`, `[src/main/telemetry/client.ts:65-75]()`.
- **Validation Pipeline (`track`)**: Every captured event name and payload passes through Zod schema validation (`commonPropsSchema`, `validate`) before transmission `[src/main/telemetry/client.ts:18]`, `[src/main/telemetry/client.ts:84-89]()`.
- **Burst Capping & Sampling**: Session-level rate limits are governed by burst token consumption (`consumeBurstToken`) to bound renderer flood costs, alongside per-event sample rates (`telemetryEventSampleRate`) `[src/main/telemetry/client.ts:9]`, `[src/main/telemetry/client.ts:10]`, `[src/main/telemetry/client.ts:141-157]()`.

```mermaid
graph TD
  UI["RendererUIAction"] -->| "ipcRenderer.invoke(telemetry:track)" | Preload["PreloadBridgeApi"]
  Preload -->| "MainIPCListener" | TelemetryClient["TelemetryClient_track"]
  TelemetryClient -->| "Check Consent" | ConsentGate["resolveConsent"]
  ConsentGate -->| "Check Burst Cap" | BurstFilter["consumeBurstToken"]
  BurstFilter -->| "Sample Rate" | SampleFilter["telemetryEventSampleRate"]
  SampleFilter -->| "Zod Schema Validate" | Validator["commonPropsSchema_validate"]
  Validator -->| "PostHog Transport" | PostHogNode["PostHogNodeClient"]
```
Sources:
- [src/main/telemetry/client.ts:1-163]()
- [src/preload/index.ts:91]()

---

## 2. Reliability Gates & Operational Safety Baselines

Reliability gates in Orca are declaratively defined in `config/reliability-gates.jsonc` and enforced across test suites and CI pipelines `[config/reliability-gates.jsonc:1-12]()`.

### Maturity Levels and Promotion Criteria
The policy defines five maturity levels: `experimental`, `soak`, `blocking`, `accepted-gap`, and `deprecated` `[config/reliability-gates.jsonc:5]()`. Promoting a gate to blocking status requires:
- A minimum of `100` soak runs `[config/reliability-gates.jsonc:7]()`.
- At least `14` soak days `[config/reliability-gates.jsonc:8]()`.
- Zero unexplained flakes (`maximumUnexplainedFlakes: 0`) `[config/reliability-gates.jsonc:9]()`.

### Ratchets and Safety Baselines
Operational safety is further governed by static analysis ratchets that prevent regressions in codebase complexity, synchronous filesystem calls, process spawning, and flaky test patterns:
- **Flaky Test Pattern Baseline**: `config/flaky-test-pattern-baseline.txt` tracks structural test anti-patterns (such as improper imports or polling loops) as a strict ratchet where counts may only decrease `[config/flaky-test-pattern-baseline.txt:1-3]()`.
- **Sync FS and Spawn Baselines**: `config/main-sync-fs-baseline.txt` and `config/main-sync-spawn-baseline.txt` restrict synchronous blocking Node operations `[config/main-sync-fs-baseline.txt:1-4]`, `[config/main-sync-spawn-baseline.txt:1-7]()`.

```mermaid
graph TD
  Manifest["config/reliability-gates.jsonc"] -->| "Defines Invariants & Orchas" | GateValidator["CI_ReliabilityGateValidator"]
  RatchetFlaky["config/flaky-test-pattern-baseline.txt"] -->| "Enforces Zero Growth" | AstGrep["AstGrepFlakyTestLint"]
  RatchetSync["config/main-sync-fs-baseline.txt"] -->| "Monitors Blocking Calls" | StaticAnalysis["StaticAnalysisRatchets"]
  GateValidator -->| "Blocks Merge on Failure" | CIWorkflow["GitHubActionsPRWorkflow"]
  StaticAnalysis -->| "Blocks Merge on Growth" | CIWorkflow
```
Sources:
- [config/reliability-gates.jsonc:1-81]()
- [config/flaky-test-pattern-baseline.txt:1-40]()
- [config/main-sync-fs-baseline.txt:1-10]()
- [config/main-sync-spawn-baseline.txt:1-10]()

---

## 3. Diagnostics Workflows: Onboarding Telemetry & Nags

Diagnostics include user onboarding telemetry collection, feature engagement nags, and crash-loop prevention guards.

### Onboarding Flow and Telemetry
The `useOnboardingFlow` hook manages step transitions, persistence via `usePersistCurrentStep`, and telemetry emission for step completions or skips `[src/renderer/src/components/onboarding/use-onboarding-flow.ts:26-63]()`. The `OnboardingFlow` component renders UI steps while coordinating user input and keyboard bindings `[src/renderer/src/components/onboarding/OnboardingFlow.tsx:125-182]()`.

### Feature Nags & Error Guards
- **Feature Nags**: Components like `StarNagCard.tsx` prompt user engagement based on telemetry cohorts, suppressing repetitions once completed or dismissed.
- **Process Error Guards**: The daemon entry point `src/main/daemon/daemon-entry.ts` establishes uncaught exception handlers to isolate native PTY failures and prevent cascading crash loops.

Sources:
- [src/renderer/src/components/onboarding/use-onboarding-flow.ts:1-139]()
- [src/renderer/src/components/onboarding/OnboardingFlow.tsx:1-192]()
- [src/renderer/src/components/StarNagCard.tsx]()
- [src/main/daemon/daemon-entry.ts]()

---

## 4. Crash Reporting, Breadcrumbs & Process Gone

Orca records application errors, child process exits, and event histories in a dedicated breadcrumb store.

### CrashBreadcrumbStore
Managed in `src/main/crash-reporting/crash-breadcrumb-store.ts`, the breadcrumb store maintains a fixed-size ring buffer:
- **`recordCrashBreadcrumb`**: Sanitizes and records application events up to `MAX_BREADCRUMBS` (30) using fair-share eviction index policies `[src/main/crash-reporting/crash-breadcrumb-store.ts:36-107]()`.
- **Coalesced & Retained Breadcrumbs**: `recordCoalescedCrashBreadcrumb` suppresses repetitive events within a time interval `[src/main/crash-reporting/crash-breadcrumb-store.ts:166-177]()`, while critical items like `renderer_memory_highwater` are stored separately in `retainedBreadcrumbs` `[src/main/crash-reporting/crash-breadcrumb-store.ts:37]()`.

### ProcessGoneRecorder & IPC Wiring
`src/main/crash-reporting/process-gone-recorder.ts` monitors renderer and helper process exits, using `ProcessGoneDedupe` to prevent duplicate log submissions during crash loops `[src/main/crash-reporting/process-gone-recorder.ts:21]()`. IPC handlers exposed in `src/main/ipc/crash-reporting.ts` allow renderer components (such as `CrashReportDialog.tsx`) to retrieve pending reports, record breadcrumbs, and submit diagnostics `[src/main/ipc/crash-reporting.ts:49-115]`, `[src/renderer/src/components/crash-report/CrashReportDialog.tsx:16-82]()`.

Sources:
- [src/main/crash-reporting/crash-breadcrumb-store.ts:1-179]()
- [src/main/crash-reporting/process-gone-recorder.ts]()
- [src/main/ipc/crash-reporting.ts:1-115]()
- [src/renderer/src/components/crash-report/CrashReportDialog.tsx:1-116]()

---

# End of 9.3 Diagnostics, Telemetry & Reliability Gates

---

# Page: Documentation Site & Assets

# Documentation Site & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/readme-downloads.svg](docs/assets/readme-downloads.svg)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.tr.md](docs/readme/README.tr.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/site/content/docs/agents/native-chat.mdx](docs/site/content/docs/agents/native-chat.mdx)
- [docs/site/content/docs/mobile.mdx](docs/site/content/docs/mobile.mdx)
- [docs/site/content/docs/settings.mdx](docs/site/content/docs/settings.mdx)
- [src/main/keybindings/keybinding-file-parser.ts](src/main/keybindings/keybinding-file-parser.ts)
- [src/main/keybindings/keybinding-file.test.ts](src/main/keybindings/keybinding-file.test.ts)
- [src/main/keybindings/keybinding-file.ts](src/main/keybindings/keybinding-file.ts)
- [src/main/keybindings/keybinding-service.test.ts](src/main/keybindings/keybinding-service.test.ts)
- [src/main/keybindings/keybinding-service.ts](src/main/keybindings/keybinding-service.ts)
- [src/main/persistence/persistence-cohort-and-identity-migration.test.ts](src/main/persistence/persistence-cohort-and-identity-migration.test.ts)
- [src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts](src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts)
- [src/renderer/src/web/preload-api/web-keybinding-normalization.ts](src/renderer/src/web/preload-api/web-keybinding-normalization.ts)
- [src/renderer/src/web/preload-api/web-keybindings-api.ts](src/renderer/src/web/preload-api/web-keybindings-api.ts)
- [src/renderer/src/web/web-preload-api-keybindings.test.ts](src/renderer/src/web/web-preload-api-keybindings.test.ts)
- [src/shared/keybindings/definitions-core-1.ts](src/shared/keybindings/definitions-core-1.ts)
- [src/shared/keybindings/definitions.ts](src/shared/keybindings/definitions.ts)
- [src/shared/keybindings/effective.ts](src/shared/keybindings/effective.ts)
- [src/shared/keybindings/formatting.ts](src/shared/keybindings/formatting.ts)

</details>



This page details the `docs/` directory, which encompasses the documentation website (`docs/site`), multilingual READMEs (`docs/readme/`), reference documentation, and dynamically generated README badges (`docs/assets/`). The documentation site is built using Next.js and provides content management, versioning, and deployment capabilities. Multilingual READMEs ensure broad global accessibility, while generated badges provide real-time project metrics.

## Multilingual READMEs

The Orca project provides its main `README.md` in multiple languages to cater to an international developer community. These translated READMEs are located under `docs/readme/`.

The root `README.md` [README.md:1-161]() includes a language selector at the top, linking to its translated variants. For instance, the Simplified Chinese edition is linked at `docs/readme/README.zh-CN.md` [README.md:15](). Each translated README—such as Simplified Chinese [docs/readme/README.zh-CN.md:1-175](), Korean [docs/readme/README.ko.md:1-165](), Spanish [docs/readme/README.es.md:1-154](), Japanese [docs/readme/README.ja.md:1-165](), French [docs/readme/README.fr.md:1-152](), and Portuguese [docs/readme/README.pt.md:1-154]()—maintains the same structural layout and visual assets as the English original, with localized prose.

The directory layout for multilingual documentation comprises:
- `README.md`: English (project root)
- `docs/readme/README.zh-CN.md`: Simplified Chinese
- `docs/readme/README.ja.md`: Japanese
- `docs/readme/README.ko.md`: Korean
- `docs/readme/README.es.md`: Spanish
- `docs/readme/README.fr.md`: French
- `docs/readme/README.pt.md`: Portuguese

These files are standard Markdown documents referencing shared repository assets like `resources/build/icon.png` and `docs/assets/readme-hero.jpg` via relative paths [README.md:26]().

Sources:
- [README.md:1-161]()
- [docs/readme/README.zh-CN.md:1-175]()
- [docs/readme/README.ko.md:1-165]()
- [docs/readme/README.es.md:1-154]()
- [docs/readme/README.ja.md:1-165]()
- [docs/readme/README.fr.md:1-152]()
- [docs/readme/README.pt.md:1-154]()

## Generated README Badges

The project uses dynamically generated badges to display real-time repository information, such as cumulative release downloads. These badges are static SVG graphics updated automatically via scheduled GitHub Actions workflows.

### Downloads Badge

The downloads badge, located at `docs/assets/readme-downloads.svg` [docs/assets/readme-downloads.svg:1-21](), renders the total download count across all GitHub releases. This badge is embedded directly into the primary `README.md` [README.md:7]() and all localized README variants [docs/readme/README.zh-CN.md:7]().

#### Downloads Badge Generation Workflow

The GitHub Actions workflow `.github/workflows/readme-downloads-badge.yml` automates badge updates.

**Workflow Triggers:**
- `workflow_dispatch`: Manual execution.
- `schedule`: Automated cron execution every 6 hours.
- `release`: Triggered upon `published`, `edited`, or `deleted` release lifecycle events.

**Workflow Execution Steps:**
1.  **Checkout main**: Checks out the target branch.
2.  **Render downloads badge**: Invokes the Node.js automation script `render-readme-downloads-badge.mjs` to query release assets and re-render the SVG.
3.  **Commit badge update**: If the newly generated SVG differs from the committed version, it commits `docs/assets/readme-downloads.svg` and pushes changes back to `main`.

#### Downloads Badge Script (`render-readme-downloads-badge.mjs`)

The badge generator script `.github/scripts/render-readme-downloads-badge.mjs` performs the following programmatic phases:

1.  **Configuration**: Sets up API targets (`stablyai/orca`), authentication tokens (`GITHUB_TOKEN`), and target output paths (`docs/assets/readme-downloads.svg`).
2.  **API Transport (`fetchJson`)**: Authenticated helper making GET queries to the GitHub REST API.
3.  **Aggregation (`getTotalReleaseDownloads`)**: Paginates through repository releases (100 items per page) and sums the `download_count` property across all attached assets, bypassing draft releases.
4.  **Formatting (`formatDownloads`)**: Converts raw integers into human-readable shorthand strings (e.g., `185m`) [docs/assets/readme-downloads.svg:18-19]().
5.  **SVG Rendering (`renderBadge`)**: Dynamically constructs XML text blocks representing badge pill dimensions, label backgrounds, and font nodes.

```mermaid
graph TD
    A["GitHub Release Event / Schedule / Manual Trigger"] --> B["README Downloads Badge Workflow (.github/workflows/readme-downloads-badge.yml)"]
    B --> C["Checkout main branch"]
    C --> D["Run render-readme-downloads-badge.mjs"]
    D -- "Queries releases" --> E["GitHub REST API"]
    E -- "JSON asset counts" --> D
    D -- "Sums counts" --> F["formatDownloads()"]
    F -- "Formatted string" --> G["renderBadge()"]
    G -- "Raw SVG markup" --> H["docs/assets/readme-downloads.svg"]
    H --> I{"Git Diff Check"}
    I -- "Modified" --> J["Commit and Push to main"]
    I -- "Unchanged" --> K["Exit 0"]

    subgraph render-readme-downloads-badge.mjs
        D --> D_config["Config & Env"]
        D_config --> D_fetch["fetchJson()"]
        D_fetch --> D_total["getTotalReleaseDownloads()"]
        D_total --> F
        G --> D_write["fs.writeFileSync()"]
    end
```
**Diagram: Downloads Badge Generation Flow**

Sources:
- [docs/assets/readme-downloads.svg:1-21]()
- [README.md:7]()
- [docs/readme/README.zh-CN.md:7]()
- [.github/workflows/readme-downloads-badge.yml]()
- [.github/scripts/render-readme-downloads-badge.mjs]()

## Documentation Site (`docs/site`)

The `docs/site` directory contains the Next.js application powering the official Orca documentation website (`onorca.dev/docs`). It features MDX-based content rendering, version selectors, and built-in search.

### Mobile Companion App Integration & Links

Both the Next.js documentation site and the desktop client settings reference canonical mobile companion links. These URLs are centralized in configuration modules like `src/renderer/src/components/mobile/mobile-platform-copy.ts` and rendered via `src/renderer/src/components/settings/MobileSettingsPane.tsx`.

-   **iOS App Store URL**: `https://apps.apple.com/app/orca-ide/id6766130217`
-   **iOS TestFlight URL**: `https://testflight.apple.com/join/YjeGMQBA`
-   **Android APK URL**: `https://www.onorca.dev/download/android`
-   **Android Install Guide URL**: `https://www.onorca.dev/docs/android-apk`

The `MobileSettingsPane` component renders these download endpoints inside the application settings panel, using `getInstallCopy` to adapt UI labels based on host platform selections.

Sources:
- [docs/site/content/docs/mobile.mdx:1-66]()

---

# Page: Mobile Companion App

# Mobile Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mobile-android-release.yml](.github/workflows/mobile-android-release.yml)
- [.github/workflows/release-mirror-r2.yml](.github/workflows/release-mirror-r2.yml)
- [config/scripts/release/publication/mirror-release-to-r2.sh](config/scripts/release/publication/mirror-release-to-r2.sh)
- [mobile/README.md](mobile/README.md)
- [mobile/app.config.js](mobile/app.config.js)
- [mobile/app.json](mobile/app.json)
- [mobile/fastlane/Fastfile](mobile/fastlane/Fastfile)
- [mobile/fingerprint.config.js](mobile/fingerprint.config.js)
- [mobile/google-services.json](mobile/google-services.json)
- [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt](mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt)
- [mobile/modules/orca-play-store-presence/src/index.ts](mobile/modules/orca-play-store-presence/src/index.ts)
- [mobile/plugins/android-navigation-bar-theme.js](mobile/plugins/android-navigation-bar-theme.js)
- [mobile/plugins/android-release-signing.js](mobile/plugins/android-release-signing.js)
- [mobile/plugins/android-window-density.js](mobile/plugins/android-window-density.js)
- [mobile/scripts/native-build-cache.cjs](mobile/scripts/native-build-cache.cjs)
- [mobile/scripts/native-build-cache.test.ts](mobile/scripts/native-build-cache.test.ts)
- [mobile/scripts/native-client.mjs](mobile/scripts/native-client.mjs)
- [mobile/scripts/prepare-android-release.mjs](mobile/scripts/prepare-android-release.mjs)
- [mobile/src/app-move/new-app-download.ts](mobile/src/app-move/new-app-download.ts)
- [mobile/src/app-update/app-update-runtime.ts](mobile/src/app-update/app-update-runtime.ts)
- [mobile/src/app-update/github-release-update-source.ts](mobile/src/app-update/github-release-update-source.ts)
- [mobile/src/app-update/google-play-preference.test.ts](mobile/src/app-update/google-play-preference.test.ts)
- [mobile/src/app-update/google-play-preference.ts](mobile/src/app-update/google-play-preference.ts)
- [mobile/src/app-update/use-wall-app-update.ts](mobile/src/app-update/use-wall-app-update.ts)
- [mobile/src/app-update/use-wall-app-update.web.ts](mobile/src/app-update/use-wall-app-update.web.ts)
- [mobile/src/components/host-connection/ProtocolBlockScreen.tsx](mobile/src/components/host-connection/ProtocolBlockScreen.tsx)
- [mobile/src/diagnostics/connection-diagnostics-submission.ts](mobile/src/diagnostics/connection-diagnostics-submission.ts)
- [mobile/src/i18n/locales/de.json](mobile/src/i18n/locales/de.json)
- [mobile/src/i18n/locales/en.json](mobile/src/i18n/locales/en.json)
- [mobile/src/i18n/locales/es.json](mobile/src/i18n/locales/es.json)
- [mobile/src/i18n/locales/fr.json](mobile/src/i18n/locales/fr.json)
- [mobile/src/i18n/locales/ja.json](mobile/src/i18n/locales/ja.json)
- [mobile/src/i18n/locales/ko.json](mobile/src/i18n/locales/ko.json)
- [mobile/src/i18n/locales/pt.json](mobile/src/i18n/locales/pt.json)
- [mobile/src/i18n/locales/ru.json](mobile/src/i18n/locales/ru.json)
- [mobile/src/i18n/locales/tr.json](mobile/src/i18n/locales/tr.json)
- [mobile/src/i18n/locales/zh-Hant.json](mobile/src/i18n/locales/zh-Hant.json)
- [mobile/src/i18n/locales/zh.json](mobile/src/i18n/locales/zh.json)

</details>



The **Mobile Companion App** is a React Native (Expo) application located in `mobile/` [mobile/app.json:1-10]() that serves as a mobile "second screen" and control plane for the Orca desktop environment. It enables real-time monitoring and interaction with AI agents, worktrees, and terminals on desktop hosts via an authenticated WebSocket/RPC connection.

For detailed implementations, refer to the child pages:
- **[Mobile Transport & Pairing](#10.1)** — WebSocket/RPC transport, QR/deep-link pairing, authorization grants, and credential storage.
- **[Mobile Terminal & UI](#10.2)** — TerminalWebView/xterm bridge, session screens, streaming subscription protocol, settings, and notifications.
- **[Mobile Source Control & Tasks](#10.3)** — Mobile source control surfaces, diff review workflows, and task provider integrations (GitHub, Linear, Jira).

---

## Architecture Overview

The mobile application acts as an RPC client communicating with the desktop main process runtime server, handling deep-link URLs, push notifications, and local storage preferences. The core application entry point is `mobile/app/index.tsx` [mobile/app/index.tsx:1-3](), which renders the home navigation container. Navigation within the app, including host-specific screens like `HostListScreen` [mobile/app/h/[hostId]/index.tsx:22-59]() and `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49](), is managed by `expo-router` as declared in `mobile/app.json` [mobile/app.json:102-102](). Localization catalogs are defined under `mobile/src/i18n/locales/` [mobile/app.json:11-23]().

### Diagram 1: Mobile Companion Component Topology

```mermaid
graph TD
    MobileHomeScreen["MobileHomeScreen [mobile/app/index.tsx]"] --> HostListScreen["HostListScreen [mobile/app/h/[hostId]/index.tsx]"]
    MobileHomeScreen --> MobileTasksRoute["MobileTasksRoute [mobile/app/h/[hostId]/tasks.tsx]"]
    HostListScreen --> MobileWebShellScreen["MobileWebShellScreen [mobile/src/mobile-web-shell/MobileWebShellScreen.tsx]"]
    MobileTasksRoute --> MobileWebShellScreen
    HostListScreen --> HostScreen["HostScreen [mobile/src/host-screen/HostScreen.tsx]"]
    MobileTasksRoute --> MobileTasksScreen["MobileTasksScreen [mobile/src/tasks/MobileTasksScreen.tsx]"]
```
Sources: [mobile/app/index.tsx:1-3](), [mobile/app/h/[hostId]/index.tsx:22-59](), [mobile/app/h/[hostId]/tasks.tsx:15-49](), [mobile/app.json:102-102]().

---

## Core Subsystems

### 1. Transport & Pairing

The app handles secure host onboarding via QR code scanning or deep-link uniform resource locators (`orca://pair?...`). Once a pairing offer is confirmed, the client establishes a persistent connection. The `MobileHostCard` component [mobile/src/components/MobileHostCard.tsx:13-41]() displays the connection status and provides actions for paired hosts.

For detailed pairing flow logic, QR code deep-linking, authorization grant handling, and host registry storage, see **[Mobile Transport & Pairing](#10.1)**.

Sources: [mobile/src/components/MobileHostCard.tsx:13-41]().

---

### 2. Terminal Streaming & UI

Terminal sessions are rendered via web-based terminal bridges supporting custom font scales, auto-restore fit timers, and terminal autocomplete preferences. The application supports multi-language UI localization via catalog configuration in `mobile/app.json` [mobile/app.json:11-23]() and translated strings in `mobile/src/i18n/locales/en.json` [mobile/src/i18n/locales/en.json:1-15]().

For comprehensive coverage of the terminal streaming protocol, `TerminalWebView`, viewport refitting, and notification channels, see **[Mobile Terminal & UI](#10.2)**.

Sources: [mobile/app.json:11-23](), [mobile/src/i18n/locales/en.json:1-15]().

---

### 3. Source Control & Tasks

The mobile app surfaces source control diff review screens and integrates with remote task trackers to give developers full visibility into active work items while away from their primary workstations. The `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49]() handles navigation to task-related screens, rendering task management dashboards and provider integrations.

For full details on diff navigation and task provider integrations, see **[Mobile Source Control & Tasks](#10.3)**.

Sources: [mobile/app/h/[hostId]/tasks.tsx:15-49]().

---

## Release Pipeline & CI/CD

The mobile application utilizes Fastlane and GitHub Actions to automate multi-platform builds and releases. Application metadata, permissions, and build plugins are centrally configured in `mobile/app.json` [mobile/app.json:1-161]().

### iOS and Android Release Workflows

- **iOS Releases:** Managed via workflows and Fastlane [mobile/fastlane/Fastfile:1-35](). It provisions distribution certificates in an ephemeral keychain, builds the workspace via Xcode, and uploads binaries to TestFlight with closed-train validation guards.
- **Android Releases:** Managed via Gradle build tasks and release scripts like `prepare-android-release.mjs` [mobile/scripts/prepare-android-release.mjs](), publishing APK artifacts and managing application presence properties via native modules [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt]().

### Diagram 2: Release Pipeline Code Entities

```mermaid
graph TD
    GitHubWorkflowIOS["GitHubWorkflowIOS [.github/workflows/mobile-ios-release.yml]"] --> Fastfile["Fastfile [mobile/fastlane/Fastfile]"]
    Fastfile --> AppConfigIOS["AppConfigIOS [mobile/app.json]"]
    
    GitHubWorkflowAndroid["GitHubWorkflowAndroid [.github/workflows/mobile-android-release.yml]"] --> PrepareAndroidReleaseScript["PrepareAndroidReleaseScript [mobile/scripts/prepare-android-release.mjs]"]
    PrepareAndroidReleaseScript --> AppConfigAndroid["AppConfigAndroid [mobile/app.json]"]
    GitHubWorkflowAndroid --> StorePresenceModule["StorePresenceModule [mobile/modules/orca-play-store-presence]"]

    subgraph "ConfigurationAndModules"
        AppConfigIOS
        AppConfigAndroid
        StorePresenceModule
    end
```
Sources: [mobile/app.json:1-161](), [mobile/fastlane/Fastfile:1-35](), [mobile/scripts/prepare-android-release.mjs](), [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt]().

---

## Related Child Pages

- [Mobile Transport & Pairing](#10.1)
- [Mobile Terminal & UI](#10.2)
- [Mobile Source Control & Tasks](#10.3)

Sources: [mobile/app.json:1-161](), [mobile/fastlane/Fastfile:1-35]().

---

# Page: Mobile Transport & Pairing

# Mobile Transport & Pairing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/app/h/[hostId]/session/[worktreeId].tsx](mobile/app/h/[hostId]/session/[worktreeId].tsx)
- [mobile/rpc-foundation/pilot-scenarios.json](mobile/rpc-foundation/pilot-scenarios.json)
- [mobile/src/agents/MobileAgentListRows.tsx](mobile/src/agents/MobileAgentListRows.tsx)
- [mobile/src/agents/agent-list-model.ts](mobile/src/agents/agent-list-model.ts)
- [mobile/src/agents/agent-list-preferences.ts](mobile/src/agents/agent-list-preferences.ts)
- [mobile/src/agents/use-agent-list-row-actions.tsx](mobile/src/agents/use-agent-list-row-actions.tsx)
- [mobile/src/files/session-documents/use-mobile-session-markdown-actions.ts](mobile/src/files/session-documents/use-mobile-session-markdown-actions.ts)
- [mobile/src/home/tabs/MobileHomeAgentsTab.tsx](mobile/src/home/tabs/MobileHomeAgentsTab.tsx)
- [mobile/src/home/use-mobile-home-host-connections.ts](mobile/src/home/use-mobile-home-host-connections.ts)
- [mobile/src/mobile-web-shell/MobileWebShellScreen.tsx](mobile/src/mobile-web-shell/MobileWebShellScreen.tsx)
- [mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts](mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts)
- [mobile/src/navigation/host-stack-navigation.ts](mobile/src/navigation/host-stack-navigation.ts)
- [mobile/src/navigation/use-open-host-stack-route.ts](mobile/src/navigation/use-open-host-stack-route.ts)
- [mobile/src/navigation/use-reported-page-location.web.ts](mobile/src/navigation/use-reported-page-location.web.ts)
- [mobile/src/navigation/use-shell-open-target.web.ts](mobile/src/navigation/use-shell-open-target.web.ts)
- [mobile/src/session/mobile-session-route.ts](mobile/src/session/mobile-session-route.ts)
- [mobile/src/session/use-mobile-session-foundation.ts](mobile/src/session/use-mobile-session-foundation.ts)
- [mobile/src/test-support/rpc-recording/README.md](mobile/src/test-support/rpc-recording/README.md)
- [src/main/ephemeral-vm/pending-vm-checkouts.ts](src/main/ephemeral-vm/pending-vm-checkouts.ts)
- [src/main/ipc/wsl/wsl-host-handlers-user-actions.test.ts](src/main/ipc/wsl/wsl-host-handlers-user-actions.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-hosts.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-hosts.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-link.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay-link.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.test.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.ts](src/main/runtime/mobile-desktop-relay/mobile-desktop-relay.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.integration.test.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.integration.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.test.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.test.ts)
- [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts](src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts)
- [src/main/runtime/rpc/server/runtime-rpc-pairing.ts](src/main/runtime/rpc/server/runtime-rpc-pairing.ts)
- [src/main/wsl/host-lifecycle/wsl-host-gate.ts](src/main/wsl/host-lifecycle/wsl-host-gate.ts)
- [tests/e2e/helpers/paired-mobile-client.ts](tests/e2e/helpers/paired-mobile-client.ts)
- [tests/e2e/helpers/phone-feed-list.ts](tests/e2e/helpers/phone-feed-list.ts)
- [tests/e2e/helpers/settings-pane-visits.ts](tests/e2e/helpers/settings-pane-visits.ts)
- [tests/e2e/helpers/workspace-layout-oracle-stream.ts](tests/e2e/helpers/workspace-layout-oracle-stream.ts)
- [tests/e2e/helpers/wsl-host-fake-desktop.ts](tests/e2e/helpers/wsl-host-fake-desktop.ts)
- [tests/e2e/ssh-orcad-phone-feed-list.spec.ts](tests/e2e/ssh-orcad-phone-feed-list.spec.ts)
- [tests/e2e/wsl-host-no-background-boot.spec.ts](tests/e2e/wsl-host-no-background-boot.spec.ts)
- [tests/e2e/wsl-host-paired-phone.spec.ts](tests/e2e/wsl-host-paired-phone.spec.ts)
- [tests/e2e/wsl-move-dialog.spec.ts](tests/e2e/wsl-move-dialog.spec.ts)

</details>



This page provides a comprehensive technical overview of the mobile companion app’s transport, pairing, authorization, pilot scenarios, and credential management subsystems in Orca. It details the WebSocket/RPC transport layer (`RpcClient`, `StableLogicalRpcClient`, `createBridgeRpcClient`), RPC foundation goldens and pilot scenarios (`pilot-scenarios.json`), QR and deep-link pairing workflows, authorization grants, protocol compatibility, and host catalog registry storage (`MobileRelayHostCatalog`, `RuntimeRpcPairing`).

---

## WebSocket & RPC Transport Layer

The mobile companion app communicates with the desktop or relay server via a secure, encrypted WebSocket transport carrying a JSON-RPC protocol. To provide seamless network transitions, Orca implements a stable logical RPC layer (`StableLogicalRpcClient`) that wraps physical WebSocket sessions alongside bridge RPC clients (`createBridgeRpcClient`) [mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts:58]().

### WebSocket RPC Client & Bridge Integration

- **Physical Connection Establishment:**
  `connect()` in `mobile/src/transport/rpc-client.ts` establishes a secure WebSocket connection using device tokens and public keys [mobile/src/transport/rpc-client.ts:67-78](). It enforces an authentication and E2EE ready handshake timeout [mobile/src/transport/rpc-client.test.ts:127-145]().
- **Bridge RPC Client (`createBridgeRpcClient`):**
  Managed in `mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts`, this client handles serialization, frame size enforcement against caps (`isBridgeFrameWithinCap`), request tracking (`BridgeClientRequests`), and subscription multiplexing (`BridgeClientSubscriptions`) [mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts:58-97]().
- **Logical Cutovers (`migrateTo`):**
  When a better connection path becomes available, `migrateTo()` provisions a replacement physical session, authenticates it, replays active subscriptions, and retires the old session [mobile/src/transport/stable-logical-rpc-client.test.ts:88-122]().
- **Paired Mobile Client Helpers (`pairMobileClient`):**
  E2E testing utilities in `tests/e2e/helpers/paired-mobile-client.ts` wrap pairing offers (`decodePairingOffer`) to simulate authenticated phone requests and socket streams (`openPairedSocket`) [tests/e2e/helpers/paired-mobile-client.ts:68-121]().

#### Transport & Client Entity Mapping

```mermaid
graph TD
  subgraph "Code Entity Space: Transport Subsystem"
  BridgeClient["createBridgeRpcClient (mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts)"]
  StableClient["createStableLogicalRpcClient (mobile/src/transport/stable-logical-rpc-client.ts)"]
  PairClient["pairMobileClient (tests/e2e/helpers/paired-mobile-client.ts)"]
  OpenSocket["openPairedSocket (tests/e2e/helpers/paired-mobile-client.ts)"]
  end

  subgraph "Network Layer"
  WebSocket["WebSocketTransport"]
  end

  PairClient --> OpenSocket
  OpenSocket --> WebSocket
  BridgeClient --> WebSocket
  StableClient --> WebSocket
```

Sources:
[mobile/src/mobile-web-shell/bridge/bridge-rpc-client.ts:58-97](), [mobile/src/transport/rpc-client.ts:67-78](), [tests/e2e/helpers/paired-mobile-client.ts:68-121]()

---

## RPC Foundation Goldens & Pilot Scenarios

Orca implements a declarative test-support infrastructure for verifying mobile RPC interactions without requiring live physical devices or continuous desktop runtimes.

### Pilot Scenarios (`pilot-scenarios.json`)

- **Scenario Declarations:**
  `mobile/rpc-foundation/pilot-scenarios.json` defines structured test scenarios (such as `b1` workspace file inventory and `b3` linear issue details) containing operations, families, schedules, and ordered execution steps [mobile/rpc-foundation/pilot-scenarios.json:1-160]().
- **Recording & Replay Architecture:**
  Described in `mobile/src/test-support/rpc-recording/README.md`, test scenarios bind logical operations to small mount adapters [mobile/src/test-support/rpc-recording/README.md:1-10](). They utilize deterministic timers, seeded mock generation, and `createStableLogicalRpcClient` request tracking to assert exact wire payloads and error codes [mobile/src/test-support/rpc-recording/README.md:64-90]().

#### Scenario Execution Flow

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant PilotJson as "pilot-scenarios.json"
    participant MountAdapter as "Mount Adapters"
    participant LogicalClient as "StableLogicalRpcClient"

    TestRunner->>PilotJson: "Load scenario step definitions"
    PilotJson->>MountAdapter: "Execute action (mount/query/select)"
    MountAdapter->>LogicalClient: "Dispatch method request"
    LogicalClient-->>MountAdapter: "Return deterministic RPC response / mock reply"
    MountAdapter->>TestRunner: "Assert projected state and checkpoints"
```

Sources:
[mobile/rpc-foundation/pilot-scenarios.json:1-160](), [mobile/src/test-support/rpc-recording/README.md:1-90]()

---

## Pairing Flow, Deep-Link Authorization & Grants

Orca establishes trust between a mobile device and a desktop runtime through secure cryptographic pairing offers and authorization grants managed by the main process.

### Pairing Sequence & Authorization

- **Deep Link Reception:**
  The mobile app intercepts `orca://pair?...` URIs via deep-linking handlers (`mobile/app/h/[hostId]/index.tsx`) and extracts pairing parameters.
- **Main Process Exposure (`RuntimeRpcPairing`):**
  `RuntimeRpcPairing` in `src/main/runtime/rpc/server/runtime-rpc-pairing.ts` controls device registries (`getDeviceRegistry`), E2EE keypairs (`getE2EEPublicKey`), and relay bindings (`setMobileRelayBinding`) [src/main/runtime/rpc/server/runtime-rpc-pairing.ts:38-86]().
- **Authorization Grants:**
  Device permissions and scoping (`DeviceScope`, `RuntimeDeviceGrant`) restrict unauthenticated access, requiring explicit relay revocation handling (`relayRevokeOutbox`) when switching desktop host associations [src/main/runtime/rpc/server/runtime-rpc-pairing.ts:63-80]().

#### Pairing & Authorization Entity Mapping

```mermaid
graph TD
  subgraph "Code Entity Space: Desktop Pairing & Relay"
  RuntimePairing["RuntimeRpcPairing (src/main/runtime/rpc/server/runtime-rpc-pairing.ts)"]
  DeviceReg["DeviceRegistry"]
  RelayBinding["RelayDeviceBinding"]
  MobileRelay["MobileDesktopRelay"]
  end

  subgraph "Mobile Client"
  PairCoord["PreProfilePairingCoordinator"]
  end

  PairCoord --> RuntimePairing
  RuntimePairing --> DeviceReg
  RuntimePairing --> RelayBinding
  RuntimePairing --> MobileRelay
```

Sources:
[src/main/runtime/rpc/server/runtime-rpc-pairing.ts:38-86]()

---

## Host Registry, Host Catalog & Credential Storage

The mobile app and desktop backend coordinate via host registries and catalog services to maintain multi-host connectivity and persistent credentials.

### Host Catalog & Connection Wiring

- **`MobileRelayHostCatalog` (`src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts`):**
  Manages server worktree rows, workspace context resolution (`workspaceContext`), and host list announcements (`publishListChanges`) [src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts:59-168]().
- **Mobile Home Connection Hooks (`useMobileHomeHostConnections`):**
  `mobile/src/home/use-mobile-home-host-connections.ts` manages background auto-connection status, reconnections, and wires per-desktop event subscriptions (`wireMobileHomeHostSubscriptions`) [mobile/src/home/use-mobile-home-host-connections.ts:24-61]().
- **Credential Storage:**
  Secure device tokens and host profiles are stored using native secure storage integrations, supporting automatic reconnection cycles from the home screen.

#### Host Catalog Architecture

```mermaid
graph TB
  subgraph "Code Entity Space: Host Catalog & Subscriptions"
  HostCatalog["MobileRelayHostCatalog (src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts)"]
  ServerRows["ServerWorktreeRows"]
  HomeConns["useMobileHomeHostConnections (mobile/src/home/use-mobile-home-host-connections.ts)"]
  end

  subgraph "Storage & RPC"
  RpcClient["RpcClient"]
  SecureStore["Secure Credential Store"]
  end

  HomeConns --> RpcClient
  HostCatalog --> ServerRows
  ServerRows --> RpcClient
  HomeConns --> SecureStore
```

Sources:
[src/main/runtime/mobile-desktop-relay/mobile-relay-host-catalog.ts:59-168](), [mobile/src/home/use-mobile-home-host-connections.ts:24-114]()

---

## Protocol Compatibility & Stream Subscriptions

To ensure robust interoperability across versions, Orca implements strict protocol versioning and stream management.

- **Notification Subscriptions:**
  `subscribeToDesktopNotifications` manages `notifications.subscribe` streams, handling ready acknowledgments (`SubscribeResult`), catchup reconciliation, and push dismissals [mobile/src/notifications/mobile-notifications.ts:18-37]().
- **Stream Registry:**
  `RpcClientStreamRegistry` manages multiplexed RPC streams across physical session reconnections without losing subscriber callbacks or terminal state.
- **Protocol Versioning:**
  `src/shared/remote-runtime/protocol/protocol-version.ts` defines runtime capabilities (`RuntimeCapability`) that ensure backward compatibility between older mobile clients and upgraded desktop runtimes.

Sources:
[mobile/src/notifications/mobile-notifications.ts:18-37](), [src/shared/remote-runtime/protocol/protocol-version.ts:1-20]()

---

# Page: Mobile Terminal & UI

# Mobile Terminal & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/scripts/mobile-web-app/preview/mobile-web-app-held-press-probe-routes.mjs](config/scripts/mobile-web-app/preview/mobile-web-app-held-press-probe-routes.mjs)
- [config/scripts/mobile-web-app/preview/mobile-web-app-render-harness.mjs](config/scripts/mobile-web-app/preview/mobile-web-app-render-harness.mjs)
- [config/scripts/mobile-web-app/session/mobile-web-app-native-chat-touch-scroll-render.test.mjs](config/scripts/mobile-web-app/session/mobile-web-app-native-chat-touch-scroll-render.test.mjs)
- [config/scripts/mobile-web-app/session/mobile-web-app-native-chat-visual-frame.test.mjs](config/scripts/mobile-web-app/session/mobile-web-app-native-chat-visual-frame.test.mjs)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellChatVisualFrame.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellChatVisualFrame.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellCsp.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellCsp.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellDocument.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellDocument.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellLoadState.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellLoadState.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellNavigationPolicy.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellNavigationPolicy.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellNetworkApiBlocker.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellNetworkApiBlocker.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellResponseHeaders.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellResponseHeaders.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellSelectionView.java](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellSelectionView.java)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellSparePool.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellSparePool.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellView.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/MobileWebShellView.kt)
- [mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/OrcaMobileWebShellModule.kt](mobile/modules/orca-mobile-web-shell/android/src/main/java/expo/modules/orcamobilewebshell/OrcaMobileWebShellModule.kt)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellChatVisualFrame.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellChatVisualFrame.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellCsp.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellCsp.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellDocument.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellDocument.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellKeyboardWarmup.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellKeyboardWarmup.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellLoadState.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellLoadState.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellNavigationPolicy.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellNavigationPolicy.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellResponseHeaders.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellResponseHeaders.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellSparePool.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellSparePool.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift)
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellWarmUp.swift](mobile/modules/orca-mobile-web-shell/ios/MobileWebShellWarmUp.swift)
- [mobile/modules/orca-mobile-web-shell/ios/OrcaMobileWebShellModule.swift](mobile/modules/orca-mobile-web-shell/ios/OrcaMobileWebShellModule.swift)
- [mobile/modules/orca-mobile-web-shell/src/index.ts](mobile/modules/orca-mobile-web-shell/src/index.ts)
- [mobile/modules/orca-mobile-web-shell/src/spare-document.ts](mobile/modules/orca-mobile-web-shell/src/spare-document.ts)
- [mobile/modules/orca-mobile-web-shell/tests/MobileWebShellChecks.swift](mobile/modules/orca-mobile-web-shell/tests/MobileWebShellChecks.swift)
- [mobile/packages/expo-two-way-audio/README.md](mobile/packages/expo-two-way-audio/README.md)
- [mobile/packages/expo-two-way-audio/android/build.gradle](mobile/packages/expo-two-way-audio/android/build.gradle)
- [mobile/packages/expo-two-way-audio/android/src/main/AndroidManifest.xml](mobile/packages/expo-two-way-audio/android/src/main/AndroidManifest.xml)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/AudioEngine.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/AudioEngine.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/ExpoTwoWayAudioLifeCycleListener.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/ExpoTwoWayAudioLifeCycleListener.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/ExpoTwoWayAudioModule.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/ExpoTwoWayAudioModule.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/MlKitSpeechEngine.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/MlKitSpeechEngine.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/OnDeviceSpeech.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/OnDeviceSpeech.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/PacedPcmPipe.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/PacedPcmPipe.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/PlatformSpeechEngine.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/PlatformSpeechEngine.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/SpeechLocale.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/SpeechLocale.kt)
- [mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/SpeechSession.kt](mobile/packages/expo-two-way-audio/android/src/main/java/expo/modules/twowayaudio/SpeechSession.kt)
- [mobile/packages/expo-two-way-audio/ios/AudioEngine.swift](mobile/packages/expo-two-way-audio/ios/AudioEngine.swift)
- [mobile/packages/expo-two-way-audio/ios/ExpoTwoWayAudioModule.swift](mobile/packages/expo-two-way-audio/ios/ExpoTwoWayAudioModule.swift)
- [mobile/packages/expo-two-way-audio/ios/OnDeviceSpeechController.swift](mobile/packages/expo-two-way-audio/ios/OnDeviceSpeechController.swift)
- [mobile/packages/expo-two-way-audio/ios/OnDeviceSpeechSession.swift](mobile/packages/expo-two-way-audio/ios/OnDeviceSpeechSession.swift)
- [mobile/packages/expo-two-way-audio/ios/RecordingInterruptionIntent.swift](mobile/packages/expo-two-way-audio/ios/RecordingInterruptionIntent.swift)
- [mobile/packages/expo-two-way-audio/src/ExpoTwoWayAudioModule.web.ts](mobile/packages/expo-two-way-audio/src/ExpoTwoWayAudioModule.web.ts)
- [mobile/packages/expo-two-way-audio/src/core.ts](mobile/packages/expo-two-way-audio/src/core.ts)
- [mobile/packages/expo-two-way-audio/src/events.ts](mobile/packages/expo-two-way-audio/src/events.ts)
- [mobile/src/home/use-home-spare-page.ts](mobile/src/home/use-home-spare-page.ts)
- [mobile/src/hooks/mobile-dictation-background.test.tsx](mobile/src/hooks/mobile-dictation-background.test.tsx)
- [mobile/src/host-screen/host-screen-header.tsx](mobile/src/host-screen/host-screen-header.tsx)
- [mobile/src/host-screen/use-host-screen-controller.ts](mobile/src/host-screen/use-host-screen-controller.ts)
- [mobile/src/host-screen/use-host-screen-state.ts](mobile/src/host-screen/use-host-screen-state.ts)
- [mobile/src/i18n/en-runtime-required.json](mobile/src/i18n/en-runtime-required.json)
- [mobile/src/session/MobileSessionActiveContent.tsx](mobile/src/session/MobileSessionActiveContent.tsx)
- [mobile/src/session/MobileSessionCommandDock.tsx](mobile/src/session/MobileSessionCommandDock.tsx)
- [mobile/src/session/MobileSessionRouteScreen.tsx](mobile/src/session/MobileSessionRouteScreen.tsx)
- [mobile/src/session/__mocks__/mobile-prompt-controller.ts](mobile/src/session/__mocks__/mobile-prompt-controller.ts)
- [mobile/src/session/native-chat/MobileNativeChatOverlay.tsx](mobile/src/session/native-chat/MobileNativeChatOverlay.tsx)
- [mobile/src/session/native-chat/MobileNativeChatView.tsx](mobile/src/session/native-chat/MobileNativeChatView.tsx)
- [mobile/src/session/native-chat/composer/MobileNativeChatComposer.tsx](mobile/src/session/native-chat/composer/MobileNativeChatComposer.tsx)
- [mobile/src/session/native-chat/transcript/messages/MobileNativeChatMessage.tsx](mobile/src/session/native-chat/transcript/messages/MobileNativeChatMessage.tsx)
- [mobile/src/session/native-chat/transcript/notices/MobileNativeChatNoticeRow.tsx](mobile/src/session/native-chat/transcript/notices/MobileNativeChatNoticeRow.tsx)
- [mobile/src/session/native-chat/transcript/notices/native-chat-restart-note-copy.ts](mobile/src/session/native-chat/transcript/notices/native-chat-restart-note-copy.ts)
- [mobile/src/session/native-chat/transcript/viewport/mobile-native-chat-pinch-zoom.tsx](mobile/src/session/native-chat/transcript/viewport/mobile-native-chat-pinch-zoom.tsx)
- [mobile/src/session/session-preference-read.ts](mobile/src/session/session-preference-read.ts)
- [mobile/src/session/use-mobile-session-controller.ts](mobile/src/session/use-mobile-session-controller.ts)
- [mobile/src/session/use-mobile-session-lifecycle.ts](mobile/src/session/use-mobile-session-lifecycle.ts)
- [mobile/src/session/use-mobile-session-preference-focus.ts](mobile/src/session/use-mobile-session-preference-focus.ts)
- [mobile/src/session/use-mobile-session-presentation.ts](mobile/src/session/use-mobile-session-presentation.ts)
- [mobile/src/session/use-mobile-session-screen-state.ts](mobile/src/session/use-mobile-session-screen-state.ts)
- [mobile/src/worktree/use-workspace-sections.ts](mobile/src/worktree/use-workspace-sections.ts)
- [mobile/vitest.config.ts](mobile/vitest.config.ts)
- [mobile/web-entry/web-overrides.json](mobile/web-entry/web-overrides.json)
- [src/main/claude/structured/journal/claude-internal-message-content.ts](src/main/claude/structured/journal/claude-internal-message-content.ts)
- [src/main/claude/transcripts/claude-transcript-prompt.ts](src/main/claude/transcripts/claude-transcript-prompt.ts)
- [src/main/native-chat/transcript-decoding/transcript-line-decoders-claude.ts](src/main/native-chat/transcript-decoding/transcript-line-decoders-claude.ts)
- [src/main/native-chat/transcript-hand-back-turns.test.ts](src/main/native-chat/transcript-hand-back-turns.test.ts)
- [src/main/native-chat/transcript-reader.ts](src/main/native-chat/transcript-reader.ts)
- [src/main/native-chat/transcript-tail-reader.ts](src/main/native-chat/transcript-tail-reader.ts)
- [src/main/runtime/orchestration/workers/transcripts/worker-transcript-read.ts](src/main/runtime/orchestration/workers/transcripts/worker-transcript-read.ts)
- [src/renderer/src/components/automations/listing/automation-list-host.ts](src/renderer/src/components/automations/listing/automation-list-host.ts)
- [src/renderer/src/components/automations/use-automations-page-presentation-state.ts](src/renderer/src/components/automations/use-automations-page-presentation-state.ts)
- [src/renderer/src/components/native-chat/messages/notices/NativeChatNoticeRow.tsx](src/renderer/src/components/native-chat/messages/notices/NativeChatNoticeRow.tsx)
- [src/renderer/src/components/native-chat/messages/notices/agent-session-restart-note-text.ts](src/renderer/src/components/native-chat/messages/notices/agent-session-restart-note-text.ts)
- [src/renderer/src/components/native-chat/pane/ownership/use-structured-agent-session-host-label.ts](src/renderer/src/components/native-chat/pane/ownership/use-structured-agent-session-host-label.ts)
- [src/renderer/src/components/settings/repository/RepositoryRemoveProjectSection.tsx](src/renderer/src/components/settings/repository/RepositoryRemoveProjectSection.tsx)
- [src/shared/native-chat/native-chat-noise.ts](src/shared/native-chat/native-chat-noise.ts)
- [src/shared/native-chat/native-chat-terminal-turn.ts](src/shared/native-chat/native-chat-terminal-turn.ts)
- [src/shared/native-chat/transcript/row-content/native-chat-row-content.ts](src/shared/native-chat/transcript/row-content/native-chat-row-content.ts)

</details>



The Orca Mobile Companion app provides a fully integrated terminal experience optimized for iOS and Android. The mobile terminal runs inside a React Native WebView containing an `xterm.js` emulator, maintaining consistency with the desktop's terminal UX while adapting interactions and viewport layout for mobile devices.

This page covers the following key areas in technical detail:

- The `TerminalWebView` component and its communication bridge with the `xterm.js` terminal emulator
- Native web shell modules on iOS and Android (`OrcaMobileWebShellView`, `MobileWebShellDocument`)
- The terminal streaming subscription protocol between mobile and desktop hosts
- Session UI screens including worktree selection and presence locking
- Viewport refitting strategies for responsive terminal layout amid screen and keyboard changes
- Mobile native chat features, settings, and notification system integrations
- Web-app bundle generation and route switching

---

## TerminalWebView & xterm.js Bridge

### Overview

The mobile terminal is realized through the React Native component `TerminalWebView`, which wraps a React Native `WebView` hosting an embedded `xterm.js` terminal. This approach reuses the desktop-level terminal rendering engine on mobile, preserving appearance and functionality while adapting to mobile interaction paradigms.

### Implementation Details

- `TerminalWebView` is defined as a React component using `forwardRef` that exposes imperative methods controlling terminal state: `write`, `init`, `resize`, `reflow`, `measureFitDimensions`, and others for external manipulation of the terminal instance [mobile/src/terminal/TerminalWebView.tsx:15-102]().

- The WebView loads a large, concatenated HTML bundle (`XTERM_HTML`), constructed from modular script and style fragments in `terminal-webview-html.ts`. This bundle implements terminal initialization, write queueing, mouse mode scanning, scroll handling, and input routing inside the WebView context, tightly coupling with `xterm.js` [mobile/src/terminal/terminal-webview-html.ts:18-22](). The `xtermWebViewSource` function injects initial `textScale` and `shown` values into the HTML before loading [mobile/src/terminal/terminal-webview-html.ts:27-40]().

- To handle the extremely high write rate (~200 stream frames/second), `TerminalWebView` implements a write-coalescer to batch writes before sending them to the WebView via `postMessage`. This throttling dramatically improves performance and energy use on mobile devices [mobile/src/terminal/terminal-webview-scroll-routing.test.ts:131-141](). The `MAX_PENDING_WEB_WRITE_BYTES` and `MAX_PENDING_WEB_WRITE_MESSAGES` constants define the limits for this queue [mobile/src/terminal/terminal-webview-scroll-routing.test.ts:131-132]().

- Incoming messages from the WebView (e.g., selection events, terminal input, haptic requests, URL taps) are routed to callbacks via `dispatchTerminalWebViewNotification`, enabling the mobile React app to respond to user interaction and runtime conditions such as on-haptic feedback requests or `onTerminalTap` events [mobile/src/terminal/TerminalWebView.tsx:45-56]().

- The WebView enforces a fixed `textZoom={100}` to disable Android system font scaling which would break terminal cell grid alignment, ensuring pixel-perfect layout equivalence across devices [mobile/src/terminal/TerminalWebView.tsx:86-87]().

- An engine error state is tracked internally to detect and recover from WebView rendering engine failures; an error overlay is shown if the terminal fails to initialize correctly, with automatic retries and an error callback hook [mobile/src/terminal/TerminalWebView.tsx:96-98](). `onContentProcessDidTerminate` handles WKWebView content process loss by resetting readiness and reloading [mobile/src/terminal/TerminalWebView.tsx:63-69]().

#### Terminal Data Flow & Bridge Integration

```mermaid
sequenceDiagram
    participant DesktopPTY as "DesktopPTY"
    participant RpcClient as "RpcClient"
    participant TerminalWebView as "TerminalWebView"
    participant MobileSessionActiveContent as "MobileSessionActiveContent"

    DesktopPTY->>RpcClient: "terminal.subscribe stream"
    RpcClient->>TerminalWebView: "postMessage({ type: 'write', data })"
    TerminalWebView->>MobileSessionActiveContent: "onHaptic / onTerminalInput"
    MobileSessionActiveContent->>RpcClient: "terminal.write RPC"
    RpcClient->>DesktopPTY: "JSON-RPC write request"
```
Sources:
- [mobile/src/terminal/TerminalWebView.tsx:15-102]()
- [mobile/src/terminal/terminal-webview-html.ts:18-22]()
- [mobile/src/terminal/terminal-webview-html.ts:27-40]()
- [mobile/src/terminal/terminal-webview-scroll-routing.test.ts:131-141]()
- [mobile/src/terminal/TerminalWebView.tsx:45-56]()
- [mobile/src/terminal/TerminalWebView.tsx:86-87]()
- [mobile/src/terminal/TerminalWebView.tsx:63-69]()
- [mobile/src/session/MobileSessionActiveContent.tsx:1-158]()

---

## Web Shell Native Modules (iOS & Android)

### Overview

The companion app utilizes native modules under `mobile/modules/orca-mobile-web-shell/` to encapsulate WKWebView (iOS) and Android WebView instances, managing CSP policies, load state machines, spare document pools, and bridge messaging.

### Implementation Details

- **iOS View Integration**: `OrcaMobileWebShellView` inherits from `ExpoView` and implements `MobileWebShellDocumentSink`, managing back-edge swipe gesture recognizers, frame layout constraints, and event dispatchers (`onLoadState`, `onBridgeMessage`, `onExternalNavigation`, `onBackEdgeSwipe`) [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift:5-11]().
- **Navigation Policy**: `MobileWebShellNavigationPolicy` enforces framework-free navigation verdicts, ensuring that only allowed sources (`about:srcdoc`, chat visual frames, and shell-loaded documents) are permitted while foreign gestured URLs are handed to the host opener [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellNavigationPolicy.swift:14-45]().
- **Checks & State Machine**: `MobileWebShellChecks` and `MobileWebShellLoadStateMachine` validate manifest structures, asset entrypoints, CSP rules, and document commitment life-cycles independently without requiring a physical device [mobile/modules/orca-mobile-web-shell/tests/MobileWebShellChecks.swift:13-101]().

Sources:
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift:5-11]()
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellNavigationPolicy.swift:14-45]()
- [mobile/modules/orca-mobile-web-shell/tests/MobileWebShellChecks.swift:13-101]()

---

## Streaming Subscription Protocol

The mobile terminal subscribes to a streaming protocol delivering PTY output frames from the desktop host with minimal latency and overhead:

- Mobile opens a `terminal.subscribe` RPC subscription over the paired WebSocket RPC transport to receive live PTY output frames [mobile/src/session/mobile-session-startup-source.test.ts:101-102](). The `useMobileSessionTabsReconciliation` hook handles this subscription [mobile/src/session/mobile-session-startup-source.test.ts:98]().

- The protocol uses raw binary frames to avoid costly base64 or string encoding, crucial for responsive terminal updates over mobile networks.

- The mobile client periodically issues `terminal.updateViewport` RPCs reporting current terminal dimensions (rows and columns), measured dynamically by viewport refitting hooks to inform the desktop PTY window size.

- The desktop adjusts the pseudo-terminal window on receipt of viewport updates, which triggers a reflow of the terminal output and line wrapping on the host [mobile/src/terminal/terminal-viewport-refit.ts:100-160]().

- Initial subscription includes detection of server capabilities such as `TERMINAL_QUERY_REPLY_INPUT_RUNTIME_CAPABILITY` to enable advanced input and query-reply features [mobile/app/h/[hostId]/session/[worktreeId].tsx:120-121]().

Sources:
- [mobile/src/session/mobile-session-startup-source.test.ts:101-102]()
- [mobile/src/session/mobile-session-startup-source.test.ts:98]()
- [mobile/src/terminal/terminal-viewport-refit.ts:100-160]()
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:120-121]()

---

## Session Screens & UI Components

The core terminal session UI on mobile is implemented in route components and active content controllers:

- Session lifecycle management covers terminal tab lists, active terminal handles, input gating, and session metadata [mobile/app/h/[hostId]/session/[worktreeId].tsx:1-7](). The `MobileSessionRouteScreen` component serves as the native container for terminal and chat surfaces [mobile/app/h/[hostId]/session/[worktreeId].tsx:3]().
- `MobileSessionActiveContent` coordinates child views including `TerminalPaneView`, `MobileBrowserPane`, and `MobileNativeChatOverlay` [mobile/src/session/MobileSessionActiveContent.tsx:1-38]().
- Terminal input is gated and throttled (`isTerminalLiveInputWithinByteLimit`) to avoid saturating the native bridge with excessive bursts [mobile/src/terminal/use-terminal-live-input-commit.ts:138-162]().
- Foreground recovery listens to app lifecycle events via `AppState.addEventListener` and triggers resynchronization and terminal state recovery using `recoverActiveTerminalAfterForeground` [mobile/src/session/mobile-session-startup-source.test.ts:103-108]().

Sources:
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:1-7]()
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:3]()
- [mobile/src/session/MobileSessionActiveContent.tsx:1-38]()
- [mobile/src/terminal/use-terminal-live-input-commit.ts:138-162]()
- [mobile/src/session/mobile-session-startup-source.test.ts:103-108]()

---

## Viewport Refit Strategy

The hook `useTerminalViewportRefit` contains the core logic for responsive terminal layout adaptation:

- Inputs monitored include current active terminal handle, terminal WebView refs, viewport sizing state, keyboard visibility, device token, connection state, text scale, and tab strip visibility [mobile/src/terminal/terminal-viewport-refit.ts:46-159]().

- It manages a debounced timer that asynchronously measures the terminal WebView’s optimal rows and columns to fit current frame height and width using `measureFitDimensions()` [mobile/src/terminal/terminal-viewport-refit.ts:120-170]().

- Upon detecting viewport size changes, it issues a `terminal.updateViewport` RPC to the desktop host and updates internal viewport state [mobile/src/terminal/terminal-viewport-refit.ts:120-170]().

- The refit mechanism defers if a native chat overlay covers the terminal to avoid sending viewport sizes to a PTY unseen by the user, saving resources.

- It implements safety guards to avoid terminal resizing mid-keystroke by examining keyboard open state transitions and delays [mobile/src/terminal/terminal-viewport-refit.ts:80-150]().

Sources:
- [mobile/src/terminal/terminal-viewport-refit.ts:46-159]()
- [mobile/src/terminal/terminal-viewport-refit.ts:120-170]()
- [mobile/src/terminal/terminal-viewport-refit.ts:80-150]()

---

## Mobile Native Chat Features

Orca’s Mobile Terminal includes a native chat capability integrated with the terminal session for AI agent conversations:

- `useMobileNativeChatController` composes multiple hooks handling chat session state, draft management, streaming data, prompts, permission requests, and user input lifecycle [mobile/src/session/__mocks__/mobile-prompt-controller.ts:1-180]().
- `MobileNativeChatOverlay` manages visibility state and wraps `MobileNativeChatView` to persist rows and parsed markdown when toggled behind terminal views [mobile/src/session/native-chat/MobileNativeChatOverlay.tsx:68-86]().
- `MobileNativeChatComposer` handles user input, attachment management, dictation integration, and structured agent commands [mobile/src/session/native-chat/composer/MobileNativeChatComposer.tsx:1-133]().
- `MobileNativeChatMessage` renders individual chat rows, handling tool runs, reasoning blocks, subagent groups, and prompt resolution receipts [mobile/src/session/native-chat/transcript/messages/MobileNativeChatMessage.tsx:51-135](). Transcript tail reading utilities in `readNativeChatTranscriptTailFile` decode lines from various agent dialects [src/main/native-chat/transcript-tail-reader.ts:55-174]().

Sources:
- [mobile/src/session/__mocks__/mobile-prompt-controller.ts:1-180]()
- [mobile/src/session/native-chat/MobileNativeChatOverlay.tsx:68-86]()
- [mobile/src/session/native-chat/composer/MobileNativeChatComposer.tsx:1-133]()
- [mobile/src/session/native-chat/transcript/messages/MobileNativeChatMessage.tsx:51-135]()
- [src/main/native-chat/transcript-tail-reader.ts:55-174]()

---

## Settings & Notifications

### Terminal Settings & Preferences

User preferences on mobile terminal appearance and behavior are persisted and loaded through storage utilities:
- **Text Scale**: Managed via `loadTerminalTextScale()` and `saveTerminalTextScale()`.
- **i18n & Catalogs**: Runtime catalogs such as `en-runtime-required.json` provide localization strings for chat metrics, automation failures, and terminal settings counts [mobile/src/i18n/en-runtime-required.json:1-126]().

### Notifications & Deep Linking

- Notifications generated by the host or the terminal subsystem are delivered through Expo’s notification subsystem, even while the app is in the foreground, enhancing awareness of terminal activity.
- Notification taps trigger deep linking to route users directly to the correct terminal session screen within the mobile app [mobile/app/h/[hostId]/session/[worktreeId].tsx:21-27](). The `paneKey` parameter is used for tab switching within an already open session [mobile/app/h/[hostId]/session/[worktreeId].tsx:21-27]().

Sources:
- [mobile/src/i18n/en-runtime-required.json:1-126]()
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:21-27]()

---

## Web-App Bundle

The mobile companion app can also render certain routes as a web-app bundle within a `MobileWebShellScreen`. This allows for a flexible approach where some parts of the UI can be served directly from the desktop's bundle or from the mobile app's own bundle [mobile/app/h/[hostId]/session/[worktreeId].tsx:9-11]().

### Bundle Configuration & Overrides

`web-overrides.json` lists React Native Web gaps and native module shims (e.g., `client-context.web.tsx`, `use-back-claim.web.ts`, `host-store.web.ts`, `haptics.web.ts`) ensuring that the web-rendered shell correctly adapts to browser or bridge constraints [mobile/web-entry/web-overrides.json:1-69]().

Sources:
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:9-11]()
- [mobile/web-entry/web-overrides.json:1-69]()

---

## Mobile UI & Native Shell Architecture

This diagram bridges natural language subsystem descriptions to exact code entities across the mobile terminal and native web shell architecture.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Mobile Session Route"]
        NS2["Terminal WebView"]
        NS3["Native Web Shell"]
        NS4["Native Chat Overlay"]
    end

    subgraph "CodeEntitySpace"
        CE1["MobileSessionScreen (mobile/app/h/[hostId]/session/[worktreeId].tsx)"]
        CE2["TerminalWebView (mobile/src/terminal/TerminalWebView.tsx)"]
        CE3["OrcaMobileWebShellView (mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift)"]
        CE4["MobileNativeChatOverlay (mobile/src/session/native-chat/MobileNativeChatOverlay.tsx)"]
    end

    NS1 -->|renders| CE1
    NS2 -->|embeds xterm.js| CE2
    NS3 -->|manages WKWebView| CE3
    NS4 -->|displays transcript| CE4
```
Sources:
- [mobile/app/h/[hostId]/session/[worktreeId].tsx:1-104]()
- [mobile/src/terminal/TerminalWebView.tsx:15-102]()
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift:5-11]()
- [mobile/src/session/native-chat/MobileNativeChatOverlay.tsx:69-86]()

---

## Summary

The Orca Mobile Terminal & UI subsystem integrates a React Native WebView-hosted `xterm.js` terminal emulator, native iOS/Android web shell modules, and a high-performance streaming subscription protocol. Through responsive viewport refitting, robust native chat overlays, localized settings, and web-app bundle overrides, Orca delivers a seamless terminal and AI orchestration experience on mobile devices.

Sources:
- [mobile/src/terminal/TerminalWebView.tsx:15-102]()
- [mobile/modules/orca-mobile-web-shell/ios/MobileWebShellView.swift:5-11]()
- [mobile/src/session/mobile-session-startup-source.test.ts:101-102]()
- [mobile/src/terminal/terminal-viewport-refit.ts:46-159]()
- [mobile/src/session/native-chat/MobileNativeChatOverlay.tsx:69-86]()
- [mobile/web-entry/web-overrides.json:1-69]()

---

# Page: Mobile Source Control & Tasks

# Mobile Source Control & Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/repo-host-read-baseline.txt](config/repo-host-read-baseline.txt)
- [mobile/src/i18n/locales/de.json](mobile/src/i18n/locales/de.json)
- [mobile/src/i18n/locales/en.json](mobile/src/i18n/locales/en.json)
- [mobile/src/i18n/locales/es.json](mobile/src/i18n/locales/es.json)
- [mobile/src/i18n/locales/fr.json](mobile/src/i18n/locales/fr.json)
- [mobile/src/i18n/locales/ja.json](mobile/src/i18n/locales/ja.json)
- [mobile/src/i18n/locales/ko.json](mobile/src/i18n/locales/ko.json)
- [mobile/src/i18n/locales/pt.json](mobile/src/i18n/locales/pt.json)
- [mobile/src/i18n/locales/ru.json](mobile/src/i18n/locales/ru.json)
- [mobile/src/i18n/locales/tr.json](mobile/src/i18n/locales/tr.json)
- [mobile/src/i18n/locales/zh-Hant.json](mobile/src/i18n/locales/zh-Hant.json)
- [mobile/src/i18n/locales/zh.json](mobile/src/i18n/locales/zh.json)
- [src/main/external-conversations/external-conversation-reopen.ts](src/main/external-conversations/external-conversation-reopen.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-02.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-02.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-03.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-03.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-04.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-04.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-05.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-05.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-07.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-07.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-09.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-part-09.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs-targeted-agent-resume.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs-targeted-agent-resume.spec.ts)
- [src/main/runtime/orca-runtime-tests/mobile-session-tabs.spec.ts](src/main/runtime/orca-runtime-tests/mobile-session-tabs.spec.ts)
- [src/main/runtime/orca-runtime-tests/orca-runtime-test-fixtures.spec.ts](src/main/runtime/orca-runtime-tests/orca-runtime-test-fixtures.spec.ts)
- [src/main/runtime/rpc/methods/terminal/terminal-lifecycle-methods.ts](src/main/runtime/rpc/methods/terminal/terminal-lifecycle-methods.ts)
- [src/main/runtime/session-construction/agent-session/get-agent-session-execution-namespace.ts](src/main/runtime/session-construction/agent-session/get-agent-session-execution-namespace.ts)
- [src/main/runtime/session-graph/session-graph-authority.ts](src/main/runtime/session-graph/session-graph-authority.ts)
- [src/main/runtime/session-lifecycle/close/close-mobile-session-tab.ts](src/main/runtime/session-lifecycle/close/close-mobile-session-tab.ts)
- [src/main/runtime/session-lifecycle/close/has-live-or-persisted-serve-or-ssh-owned-pty-binding.ts](src/main/runtime/session-lifecycle/close/has-live-or-persisted-serve-or-ssh-owned-pty-binding.ts)
- [src/main/runtime/session-lifecycle/close/refuse-unattributed-mobile-session-tab-close.ts](src/main/runtime/session-lifecycle/close/refuse-unattributed-mobile-session-tab-close.ts)
- [src/main/runtime/session-lifecycle/projection/agent-session-resume-claims.ts](src/main/runtime/session-lifecycle/projection/agent-session-resume-claims.ts)
- [src/main/runtime/session-lifecycle/projection/agent-session-resume-ownership.ts](src/main/runtime/session-lifecycle/projection/agent-session-resume-ownership.ts)
- [src/main/runtime/session-lifecycle/projection/apply-mobile-session-tab-navigation.ts](src/main/runtime/session-lifecycle/projection/apply-mobile-session-tab-navigation.ts)
- [src/main/runtime/session-lifecycle/projection/hook-row-pane-resume-record.ts](src/main/runtime/session-lifecycle/projection/hook-row-pane-resume-record.ts)
- [src/main/runtime/session-lifecycle/projection/perform-mobile-session-pty-records-refresh.ts](src/main/runtime/session-lifecycle/projection/perform-mobile-session-pty-records-refresh.ts)
- [src/main/runtime/session-lifecycle/projection/prune-mobile-session-tab-group-layout.ts](src/main/runtime/session-lifecycle/projection/prune-mobile-session-tab-group-layout.ts)
- [src/main/runtime/session-lifecycle/projection/reconcile-headless-mobile-session-browser-tabs.ts](src/main/runtime/session-lifecycle/projection/reconcile-headless-mobile-session-browser-tabs.ts)
- [src/main/runtime/session-lifecycle/projection/restored-pane-materialize.ts](src/main/runtime/session-lifecycle/projection/restored-pane-materialize.ts)
- [src/main/runtime/session-lifecycle/projection/resume-agent-session-in-workspace.ts](src/main/runtime/session-lifecycle/projection/resume-agent-session-in-workspace.ts)
- [src/main/runtime/session-tabs/headless-tab-group-moves.ts](src/main/runtime/session-tabs/headless-tab-group-moves.ts)
- [src/main/runtime/session-tabs/headless-tab-properties.ts](src/main/runtime/session-tabs/headless-tab-properties.ts)
- [src/main/runtime/session-tabs/headless-terminal-tab-close.ts](src/main/runtime/session-tabs/headless-terminal-tab-close.ts)
- [src/main/runtime/session-tabs/main-session-tab-group-placement.ts](src/main/runtime/session-tabs/main-session-tab-group-placement.ts)
- [src/main/runtime/session-tabs/main-session-tab-order.ts](src/main/runtime/session-tabs/main-session-tab-order.ts)
- [src/main/runtime/session-tabs/main-session-tab-rows.ts](src/main/runtime/session-tabs/main-session-tab-rows.ts)
- [src/main/runtime/session-tabs/mobile-session-hydration.ts](src/main/runtime/session-tabs/mobile-session-hydration.ts)
- [src/main/runtime/session-tabs/mobile-session-preservation.ts](src/main/runtime/session-tabs/mobile-session-preservation.ts)
- [src/main/runtime/session-tabs/mobile-session-publication-preservation.ts](src/main/runtime/session-tabs/mobile-session-publication-preservation.ts)
- [src/main/runtime/session-tabs/pty-backed-session-publication.ts](src/main/runtime/session-tabs/pty-backed-session-publication.ts)
- [src/main/runtime/session-tabs/session-tab-prototype-dispatch.test.ts](src/main/runtime/session-tabs/session-tab-prototype-dispatch.test.ts)
- [src/main/runtime/session-tabs/session-tabs-change-publication.ts](src/main/runtime/session-tabs/session-tabs-change-publication.ts)
- [src/main/runtime/session-tabs/session-tabs-headless-main-change.test.ts](src/main/runtime/session-tabs/session-tabs-headless-main-change.test.ts)
- [src/main/runtime/session-tabs/session-tabs-inventory.ts](src/main/runtime/session-tabs/session-tabs-inventory.ts)
- [src/main/runtime/session-tabs/session-tabs-main-rows-parity.test.ts](src/main/runtime/session-tabs/session-tabs-main-rows-parity.test.ts)
- [src/main/runtime/session-tabs/structured-session-tab-close.ts](src/main/runtime/session-tabs/structured-session-tab-close.ts)
- [src/main/runtime/session-tabs/structured-session-tab-restoration.ts](src/main/runtime/session-tabs/structured-session-tab-restoration.ts)
- [src/main/runtime/terminal/launch/mobile-terminal-chat-fork.ts](src/main/runtime/terminal/launch/mobile-terminal-chat-fork.ts)
- [src/main/runtime/terminal/launch/mobile-terminal-create.ts](src/main/runtime/terminal/launch/mobile-terminal-create.ts)
- [src/main/runtime/terminal/launch/mobile-terminal-owned-create.ts](src/main/runtime/terminal/launch/mobile-terminal-owned-create.ts)
- [src/main/runtime/terminal/launch/mobile-terminal-startup.ts](src/main/runtime/terminal/launch/mobile-terminal-startup.ts)
- [src/main/runtime/terminal/launch/terminal-create-deduplication.ts](src/main/runtime/terminal/launch/terminal-create-deduplication.ts)
- [src/main/runtime/terminal/launch/terminal-workspace-scope.ts](src/main/runtime/terminal/launch/terminal-workspace-scope.ts)
- [src/main/runtime/terminal/surface/main-terminal-surfaces.ts](src/main/runtime/terminal/surface/main-terminal-surfaces.ts)
- [src/main/runtime/terminal/surface/terminal-surface-index.ts](src/main/runtime/terminal/surface/terminal-surface-index.ts)
- [src/main/runtime/terminal/surface/terminal-surface-replies-main.test.ts](src/main/runtime/terminal/surface/terminal-surface-replies-main.test.ts)
- [src/main/runtime/workspaces/workspace-host-notifications.ts](src/main/runtime/workspaces/workspace-host-notifications.ts)
- [src/renderer/src/runtime/sync-runtime-graph/mobile-session-terminal-tabs.ts](src/renderer/src/runtime/sync-runtime-graph/mobile-session-terminal-tabs.ts)
- [src/renderer/src/runtime/web-session-tabs-sync/terminal-build.ts](src/renderer/src/runtime/web-session-tabs-sync/terminal-build.ts)

</details>



## Purpose and Scope

The Orca Mobile Companion App extends the desktop application's source control and task management capabilities into a React Native environment optimized for mobile devices. It enables users to view repository status, stage and commit changes, review diffs, and manage work items sourced from integrated task providers such as GitHub, Linear, and Jira.

Communication between the mobile app and the desktop backend occurs over a WebSocket RPC bridge implemented by `RpcClient` `[mobile/src/transport/rpc-client.ts:66-73]()`. This remote procedure call infrastructure allows mobile users seamless access to full-featured backend services for source control and task workflows.

This page documents the detailed implementation, data flows, key components/classes, and workflow diagrams for mobile source control surfaces, diff review flows, and task provider integrations exposed in the Orca Mobile Companion.

Sources:  
- `mobile/src/transport/rpc-client.ts:66-73`()

---

## Mobile Source Control Flow

The mobile app presents a focused subset of desktop source control features, tailored for mobile screen constraints and touch interaction.

### Implementation Details

- The mobile UI invokes backend Git operations via RPC calls on `RpcClient` `[mobile/src/transport/rpc-client.ts:66-73]()`, which connects over a WebSocket transport.
- Common Git commands such as staging (`git.stage`), unstaging (`git.unstage`), committing (`git.commit`), and status querying (`worktree.ps`) are routed through the mobile IPC handler implemented in the Electron main process `[src/main/ipc/mobile.ts:10-80]()` which interacts with core Git services.
- The desktop backend processes the Git commands using the `GitService` abstraction `[src/main/git/git-utils.ts:15-120]()` handling native Git operations and worktree state reconciliation.
- Mobile UI components invoke these commands and maintain synchronized repository state through events and RPC responses.
- Commit messages are entered via modals on mobile, validated locally before submission.
- The mobile app receives updated worktree and file status from backend events and updates the UI accordingly.

### Mobile Source Control Data Flow

```mermaid
graph TD
    MobileUI["MobileSourceControlUI"]
    RPC["RpcClient"]
    WS["WebSocketTransport"]
    MobileIPC["MobileIpcHandler"]
    GitService["GitService"]
    GitNative["GitNativeCommands"]
    FileSystem["LocalFileSystem"]

    MobileUI -->|Command: stage/unstage/commit/status| RPC
    RPC --> WS
    WS --> MobileIPC
    MobileIPC --> GitService
    GitService --> GitNative
    GitNative --> FileSystem
```

Sources:  
- `mobile/src/transport/rpc-client.ts:66-73`()  
- `src/main/ipc/mobile.ts:10-80`()  
- `src/main/git/git-utils.ts:15-120`()  
- `mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105`()

---

## Mobile Task Providers Integration

Orca Mobile integrates several external task providers — notably GitHub, Linear, and Jira — for displaying, creating, and managing work items directly from the mobile app.

### Features and Workflow

- Task provider information is fetched asynchronously and normalized in the app, with logic in `mobile/app/index.tsx` controlling which providers are visible and active `[mobile/app/index.tsx:1-20]`.
- Users can browse assigned issues, pull requests, or tickets from connected providers.
- Selecting a task triggers a backend RPC command `worktree.create` to create or activate a worktree branch linked to the task.
- Worktree and branch metadata link to task and PR information, allowing inline contextual displays and operations on mobile session screens `[mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105]()`.
- Task provider backend clients implement API bindings and caching, exposing GraphQL and REST operations with IPC and Zustand store slices synchronizing state bi-directionally.

### Task-to-Worktree Lifecycle

```mermaid
graph TD
    TaskProviderAPI["TaskProviderAPI"]
    TaskListScreen["TaskListScreen"]
    UserSelection["UserSelection"]
    RPCCreateWT["worktree.create RPC call"]
    GitService["GitService"]
    WorktreeDisk["WorktreeDisk"]
    ZustandStore["ZustandStore"]
    MobileUIRenderer["MobileUIRenderer"]

    TaskProviderAPI -->|Fetch tasks/issues| TaskListScreen
    TaskListScreen --> UserSelection
    UserSelection --> RPCCreateWT
    RPCCreateWT --> GitService
    GitService --> WorktreeDisk
    WorktreeDisk --> ZustandStore
    ZustandStore --> MobileUIRenderer
```

Sources:  
- `mobile/app/index.tsx:1-20`()  
- `src/renderer/src/components/TaskPage.tsx:1-196`()  
- `mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105`()  
- `src/main/ipc/mobile.ts:10-80`()  
- `src/main/git/git-utils.ts:15-120`()

---

## Diff Review Workflows on Mobile

The mobile companion provides diff review surfaces for pull requests and commit changes with touch-optimized diff viewers, inline commenting, and thread resolution.

### Implementation Details

- The diff review UI lives primarily in the session screen at `[mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105]()` which renders unified diffs with proper tokenization.
- Diff parsing and tokenization functions reside in `[mobile/src/session/mobile-diff-comments.ts:1-100]()` and facilitate mapping raw diffs into syntax-highlighted, comment-bearing presentation lines.
- Comment thread management functions, including add/edit/format/normalize/remove operations, are implemented with APIs in the same module.
- Comment resolution flows update the UI and synchronize with desktop backend comment threads using RPC commands.
- Users can expand, collapse files and mark review threads resolved, with state syncing bi-directionally.
- Comments and review threads are integrated into the pull request workflows and cached in backend stores seen on mobile.

### Diff Review Data Flow

```mermaid
graph TD
    MobileDiffUI["MobileDiffReviewUI"]
    DiffComments["MobileDiffComments"]
    CommentHandlers["CommentActionHandlers"]
    RpcClient["RpcClient"]
    DesktopBackend["DesktopGitHubAndGitServices"]

    MobileDiffUI -->|Parse & Tokenize diff| DiffComments
    MobileDiffUI -->|Manage comments| CommentHandlers
    CommentHandlers -->|Sync comment threads| RpcClient
    RpcClient -->|Fetch diffs & update comments| DesktopBackend
```

Sources:  
- `mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105`()  
- `mobile/src/session/mobile-diff-comments.ts:1-100`()  
- `src/renderer/src/components/TaskPage.tsx:1-196`()  
- `src/renderer/src/components/settings/IntegrationsPane.tsx:10-58`()

---

## Work Item / Task Provider Integrations in Mobile UI

Orca's mobile app surfaces integrated task providers consolidating state and actions through client libraries, store slices, and UI components.

| Provider | Mobile UI Components | Backend & IPC Integration |
|----------|---------------------|---------------------------|
| **GitHub** | GitHubItemDialog, integrated task page parts `[src/renderer/src/components/TaskPage.tsx:1-196]()` | GitHub API client and cache in `[src/main/github/client.ts]()` exposing PRs, issues, comments, review actions; sync via mobile RPC |
| **Linear** | Linear issue workspace UI, hooks in task page `[src/renderer/src/components/TaskPage.tsx:1-196]()` | Linear GraphQL client in `[src/main/linear/client.ts:1-70]()`, managing token, issue sync, and state updates |
| **Jira** | Jira-specific cards and handlers in TaskPage components | Jira API client and integration in `[src/main/jira/client.ts:1-120]()` managing projects, issues, and auth |

These integrations enable browsing, selecting, and interacting with tasks; creating linked worktrees; and synchronizing statuses, comments, and metadata with desktop.

Sources:  
- `src/renderer/src/components/TaskPage.tsx:1-196`()  
- `src/main/linear/client.ts:1-70`()  
- `src/main/jira/client.ts:1-120`()  
- `src/renderer/src/components/settings/IntegrationsPane.tsx:1-58`()  
- `src/renderer/src/store/slices/linear.ts:28-58`()  
- `src/main/ipc/linear.ts:10-47`()  
- `src/renderer/src/store/slices/linear.test.ts:66-87`()

---

## Mobile Source Control & Tasks Component Mapping

This diagram links natural language system names with code entities, detailing relationships of key classes and components implementing mobile source control and task surfaces.

```mermaid
graph TD
    UI["MobileSourceControlAndTaskUI"]
    RPC["RpcClient"]
    IPC["MobileIpcHandler"]
    GitService["GitService"]

    TaskProvidersUI["TaskProviderUI"]
    GitHubClient["GitHubClient"]
    LinearClient["LinearClient"]
    JiraClient["JiraClient"]

    DiffViewer["MobileSessionDiffViewer"]
    DiffComments["MobileDiffComments"]

    UI -->|Git commands (stage, commit)| RPC
    RPC --> IPC
    IPC --> GitService

    UI -->|Task browsing/selection| TaskProvidersUI
    TaskProvidersUI --> GitHubClient
    TaskProvidersUI --> LinearClient
    TaskProvidersUI --> JiraClient

    UI -->|Diff Review| DiffViewer
    DiffViewer --> DiffComments
```

Sources:  
- `mobile/src/transport/rpc-client.ts:66-73`()  
- `src/main/ipc/mobile.ts:10-80`()  
- `src/main/git/git-utils.ts:15-120`()  
- `mobile/app/index.tsx:1-20`()  
- `src/main/github/client.ts`()  
- `src/main/linear/client.ts:1-70`()  
- `src/main/jira/client.ts:1-120`()  
- `mobile/app/h/[hostId]/session/[worktreeId].tsx:1-105`()  
- `mobile/src/session/mobile-diff-comments.ts:1-100`()  
- `src/renderer/src/components/TaskPage.tsx:1-196`()

---

# Page: Cloud Relay & Push Infrastructure

# Cloud Relay & Push Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/apps/relay/src/app.ts](cloud/apps/relay/src/app.ts)
- [cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts](cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts)
- [cloud/apps/relay/src/config.ts](cloud/apps/relay/src/config.ts)
- [cloud/apps/relay/src/database/database.ts](cloud/apps/relay/src/database/database.ts)
- [cloud/apps/relay/src/edge-admin-client.ts](cloud/apps/relay/src/edge-admin-client.ts)
- [cloud/apps/relay/src/edge-relay-cohort.ts](cloud/apps/relay/src/edge-relay-cohort.ts)
- [cloud/apps/relay/src/edge-relay-control.ts](cloud/apps/relay/src/edge-relay-control.ts)
- [cloud/apps/relay/src/edge-relay-evacuation.ts](cloud/apps/relay/src/edge-relay-evacuation.ts)
- [cloud/apps/relay/src/edge-relay-fence.ts](cloud/apps/relay/src/edge-relay-fence.ts)
- [cloud/apps/relay/src/edge-relay-phase2.test.ts](cloud/apps/relay/src/edge-relay-phase2.test.ts)
- [cloud/apps/relay/src/edge-relay-postgres.test.ts](cloud/apps/relay/src/edge-relay-postgres.test.ts)
- [cloud/apps/relay/src/edge-relay.test.ts](cloud/apps/relay/src/edge-relay.test.ts)
- [cloud/apps/relay/src/edge-relay.ts](cloud/apps/relay/src/edge-relay.ts)
- [cloud/apps/relay/src/relay-server.ts](cloud/apps/relay/src/relay-server.ts)

</details>



This page provides a high-level overview of the cloud-based components within the Orca ecosystem, specifically focusing on the `cloud/` pnpm workspace. This workspace encompasses the Relay service [cloud/apps/relay/src/relay-server.ts:133-141](), which facilitates WebSocket session splicing between mobile and desktop clients, the Push Gateway for delivering notifications, shared wire contracts that define communication protocols, operational tooling, and the underlying Terraform infrastructure.

The cloud infrastructure is critical for enabling seamless interaction between Orca's desktop and mobile applications, as well as for delivering timely notifications. Each major component is designed for scalability, security, and reliability.

## Cloud Workspace Structure

The `cloud/` pnpm workspace is a monorepo containing several applications and packages that form the backbone of Orca's cloud services, including the core relay service [cloud/apps/relay/src/relay-server.ts:133-141]() (`cloud/apps/relay`), the edge assignment and routing system [cloud/apps/relay/src/edge-relay.ts:50-57]() (`cloud/apps/relay`), and control infrastructure [cloud/apps/relay/src/edge-relay-control.ts:81-105]().

Diagram: Orca Cloud Workspace Architecture
```mermaid
graph TD
    A["cloud/package.json"] --> B["cloud/apps/relay"]
    A --> C["cloud/apps/push"]
    A --> D["cloud/apps/relay-fence-broker"]
    A --> E["cloud/apps/relay-ops"]
    A --> F["cloud/packages/relay-contract"]
    A --> G["cloud/packages/push-contract"]
    A --> H["cloud/dev/scripts"]
    A --> I["Terraform Infrastructure"]
```
Sources:
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/edge-relay.ts:50-57]()
- [cloud/apps/relay/src/edge-relay-control.ts:81-105]()

## Relay Service & Wire Contract

The Relay service is a core component responsible for splicing WebSocket sessions between Orca's mobile companion app and the desktop application. It acts as an intermediary, enabling real-time communication and data exchange. The Relay operates with distinct roles, such as director and cell, managing connections and traffic efficiently using SQLite or PostgreSQL persistence layers [cloud/apps/relay/src/config.ts:39-60](). It handles pairing and splice state machines, admission budgets to control resource usage, and defines specific close codes. Communication between clients and the Relay is governed by shared wire contracts. The system also supports advanced routing features like the relay edge and edge control flags [cloud/apps/relay/src/edge-relay-control.ts:16-28]().

For a detailed explanation of the Relay's architecture, its roles, state machines, edge control, and the wire contract, see [Relay Service & Wire Contract](#11.1).

Sources:
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/config.ts:39-60]()
- [cloud/apps/relay/src/edge-relay-control.ts:16-28]()

## Push Gateway

The Push Gateway, implemented in `cloud/apps/push`, is responsible for delivering notifications to mobile devices. It integrates with platform-specific push notification services like Apple Push Notification service (APNs) and Firebase Cloud Messaging (FCM). Security is paramount, with host authentication handled via X25519 cryptography. The gateway manages push token registration, enforces quotas to prevent abuse, and ensures the persistence of notification events. The communication protocol and data structures for push notifications are defined in `packages/push-contract`.

For more information on push token registration, authentication, and delivery mechanisms, see [Push Gateway](#11.2).

Sources:
- [cloud/apps/relay/src/app.ts:111-150]()

## Relay Ops, Fence Broker & Infrastructure

This section covers the operational aspects of the Relay service, including monitoring, incident response, and infrastructure management. The `relay-ops` console provides tools for incident monitoring and pre-flight checks. The `relay-fence-broker` manages mutation leases and implements an IAM model for secure operations. The entire cloud infrastructure is defined and managed using Terraform, ensuring consistent and reproducible deployments. Development scripts in `cloud/dev/scripts` and the `cloud-verify` CI workflow are used for testing and validating cloud deployments.

For an in-depth look at the operational tools, the fence broker's role, and the Terraform infrastructure, see [Relay Edge, Ops & Infrastructure](#11.3).

Sources:
- [cloud/apps/relay/src/edge-relay-evacuation.ts:32-50]()

## Cloud Infrastructure Overview

The cloud infrastructure for Orca is managed through Terraform, ensuring that all resources are provisioned and configured consistently. This includes compute instances for the Relay and Push Gateway, networking components, databases, and monitoring services. The configuration is parsed through robust validation schemas [cloud/apps/relay/src/config.ts:39-160]() supporting distributed operations across multiple regions and edge routing policies [cloud/apps/relay/src/edge-relay-cohort.ts:10-28]().

Diagram: Cloud Infrastructure and Relay Subsystems
```mermaid
graph TD
    TF["TerraformConfiguration"] --> CI["ComputeInstances"]
    TF --> NET["NetworkingAndLoadBalancers"]
    TF --> DB["PostgreSQLDatabases"]
    
    subgraph "RelayService"
        RS["createRelayServer"]
        APP["createRelayApp"]
        EDGE["EdgeAssignments"]
        CTRL["startEdgeControl"]
    end

    CI --> RS
    RS --> APP
    APP --> EDGE
    CTRL --> EDGE
```
Sources:
- [cloud/apps/relay/src/config.ts:39-160]()
- [cloud/apps/relay/src/edge-relay-cohort.ts:10-28]()
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/edge-relay.ts:50-57]()
- [cloud/apps/relay/src/edge-relay-control.ts:81-105]()

---

# Page: Relay Service & Wire Contract

# Relay Service & Wire Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/apps/relay/src/app.ts](cloud/apps/relay/src/app.ts)
- [cloud/apps/relay/src/assignment/assignment-connection-headroom-postgres.test.ts](cloud/apps/relay/src/assignment/assignment-connection-headroom-postgres.test.ts)
- [cloud/apps/relay/src/assignment/assignment-connection-headroom-query.ts](cloud/apps/relay/src/assignment/assignment-connection-headroom-query.ts)
- [cloud/apps/relay/src/assignment/assignment-connection-headroom.test.ts](cloud/apps/relay/src/assignment/assignment-connection-headroom.test.ts)
- [cloud/apps/relay/src/assignment/assignment-dead-reserve-cell-postgres.test.ts](cloud/apps/relay/src/assignment/assignment-dead-reserve-cell-postgres.test.ts)
- [cloud/apps/relay/src/assignment/assignment-deployment-status-postgres.test.ts](cloud/apps/relay/src/assignment/assignment-deployment-status-postgres.test.ts)
- [cloud/apps/relay/src/assignment/assignment-headroom-scope.test.ts](cloud/apps/relay/src/assignment/assignment-headroom-scope.test.ts)
- [cloud/apps/relay/src/assignment/assignment-home-cell-unavailable.test.ts](cloud/apps/relay/src/assignment/assignment-home-cell-unavailable.test.ts)
- [cloud/apps/relay/src/assignment/assignment-isolated-cell-replacement-postgres.test.ts](cloud/apps/relay/src/assignment/assignment-isolated-cell-replacement-postgres.test.ts)
- [cloud/apps/relay/src/assignment/assignment-lease.test.ts](cloud/apps/relay/src/assignment/assignment-lease.test.ts)
- [cloud/apps/relay/src/assignment/assignment-store.test.ts](cloud/apps/relay/src/assignment/assignment-store.test.ts)
- [cloud/apps/relay/src/assignment/assignment-store.ts](cloud/apps/relay/src/assignment/assignment-store.ts)
- [cloud/apps/relay/src/assignment/reserve-placement/reserve-assignment.ts](cloud/apps/relay/src/assignment/reserve-placement/reserve-assignment.ts)
- [cloud/apps/relay/src/cell/admission/cell-admission-selector.ts](cloud/apps/relay/src/cell/admission/cell-admission-selector.ts)
- [cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts](cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts)
- [cloud/apps/relay/src/config.ts](cloud/apps/relay/src/config.ts)
- [cloud/apps/relay/src/database/database.ts](cloud/apps/relay/src/database/database.ts)
- [cloud/apps/relay/src/edge-admin-client.ts](cloud/apps/relay/src/edge-admin-client.ts)
- [cloud/apps/relay/src/edge-relay-cohort.ts](cloud/apps/relay/src/edge-relay-cohort.ts)
- [cloud/apps/relay/src/edge-relay-control.ts](cloud/apps/relay/src/edge-relay-control.ts)
- [cloud/apps/relay/src/edge-relay-evacuation.ts](cloud/apps/relay/src/edge-relay-evacuation.ts)
- [cloud/apps/relay/src/edge-relay-fence.ts](cloud/apps/relay/src/edge-relay-fence.ts)
- [cloud/apps/relay/src/edge-relay-phase2.test.ts](cloud/apps/relay/src/edge-relay-phase2.test.ts)
- [cloud/apps/relay/src/edge-relay-postgres.test.ts](cloud/apps/relay/src/edge-relay-postgres.test.ts)
- [cloud/apps/relay/src/edge-relay.test.ts](cloud/apps/relay/src/edge-relay.test.ts)
- [cloud/apps/relay/src/edge-relay.ts](cloud/apps/relay/src/edge-relay.ts)
- [cloud/apps/relay/src/relay-server.ts](cloud/apps/relay/src/relay-server.ts)
- [cloud/apps/relay/src/relay.blackbox.test.ts](cloud/apps/relay/src/relay.blackbox.test.ts)
- [cloud/apps/relay/vitest.config.ts](cloud/apps/relay/vitest.config.ts)
- [cloud/packages/relay-contract/package.json](cloud/packages/relay-contract/package.json)
- [src/main/ephemeral-vm/runtime-service.test.ts](src/main/ephemeral-vm/runtime-service.test.ts)
- [tests/e2e/cross-version-wire/agent-session-stop-event-downgrade.unit.test.ts](tests/e2e/cross-version-wire/agent-session-stop-event-downgrade.unit.test.ts)
- [tests/e2e/cross-version-wire/cross-version-agent-session-wire.unit.test.ts](tests/e2e/cross-version-wire/cross-version-agent-session-wire.unit.test.ts)
- [tests/e2e/cross-version-wire/release-checkout.unit.test.ts](tests/e2e/cross-version-wire/release-checkout.unit.test.ts)
- [tests/e2e/cross-version-wire/release-missing-packages.ts](tests/e2e/cross-version-wire/release-missing-packages.ts)
- [tests/e2e/cross-version-wire/release-missing-packages.unit.test.ts](tests/e2e/cross-version-wire/release-missing-packages.unit.test.ts)

</details>



This page documents the Relay Service, its database and assignment orchestration layer, and its Wire Contract within the Orca codebase (`cloud/apps/relay` and `@orca-cloud/relay-contract`). It covers the director vs. cell roles (`ORCA_RELAY_ROLE`), the pairing/splice state machine, `RelayAssignmentStore` state management, database concurrency controls (`RelayDatabase`), admission budgets, close codes, relay edge cohorts, and blackbox integration tests.

This is a leaf page focusing on the full technical details of the cloud relay service implementation, data flows, key classes, and protocol structure.

---

## 1. Relay Service Roles: Director vs. Cell

The Relay Service runs in distinct roles controlled by environment configuration (`ORCA_RELAY_ROLE`), supporting `combined`, `director`, or `cell` modes [cloud/apps/relay/src/config.ts:47]():

- **Director**: Acts as the central orchestrator and router of WebSocket connections between paired clients (e.g., desktop and mobile apps). It manages authentication, pairing sessions, admission budgets, edge routing, and forwarding of data frames.
- **Cell**: Represents an endpoint or agent instance in the relay ecosystem. A cell connection pairs with a director session for message relay and forwarding.
- **Combined**: Runs both director and cell subsystems within the same process instance for local or standalone deployments.

Role configuration is initialized within `createRelayServer` (`cloud/apps/relay/src/relay-server.ts`) and governs cluster assignment synchronization and heartbeat handling [cloud/apps/relay/src/relay-server.ts:133-141]().

### Diagram: Relay Role Code Entities Mapping

```mermaid
graph TD
    subgraph cloud/apps/relay/src
      A["RelayAssignmentStore"] -->|Manages| B["RelayAssignment"]
      A -->|Tracks| C["CellHeartbeat"]
      D["createRelayServer"] -->|Orchestrates| A
      E["EdgeAssignments"] -->|ManagesEdge| F["EDGE_CELL_ID"]
    end

    subgraph @orca-cloud/relay-contract
      G["RelayRegion"]
      H["RELAY_ADMISSION_BUDGETS"]
      I["RELAY_PROTOCOL_LIMITS"]
    end

    D -.->|Configured via| J["ORCA_RELAY_ROLE='director'"]
    D -.->|Configured via| K["ORCA_RELAY_ROLE='cell'"]
```

Sources: [cloud/apps/relay/src/config.ts:47](), [cloud/apps/relay/src/relay-server.ts:133-141](), [cloud/apps/relay/src/edge-relay.ts:48-56]()

---

## 2. Pairing, Splice State Machine & Assignment Store

The relay's core functionality revolves around pairing two WebSocket peers—a director session and a cell session—into a **splice** connection, allowing them to exchange messages securely over a controlled channel.

The `RelayAssignmentStore` class ([cloud/apps/relay/src/assignment-store.ts]()) administers client assignments, migration leases, and cell capacity budgets across the fleet.

### State Machine Lifecycle
- **Proving**: Initial handshake and authentication phase for a host connection [cloud/apps/relay/src/relay.blackbox.test.ts:140-164]().
- **Active**: The host connection is authenticated via challenge-response cryptographic proofs and ready to handle splices.
- **Orphaned**: The host's control connection is lost, but its assignment remains valid for a brief grace period to permit seamless reconnection.
- **Drain-Only**: The host refuses new splices while actively draining existing ones.
- **Closed**: The host session is terminated.
- **Spliced**: Two connections are linked, allowing bidirectional message forwarding.

### Diagram: Splice State Machine and Assignment Flow

```mermaid
stateDiagram-v2
    direction LR
    state "HostSocket" as Socket
    state "Proving" as Proving
    state "Active" as Active
    state "Orphaned" as Orphaned
    state "Spliced" as Spliced
    state "Closed" as Closed

    [*] --> Proving: "host-hello received"
    Proving --> Active: "host-challenge-ack verified"
    Active --> Orphaned: "control socket dropped"
    Orphaned --> Active: "host re-authenticates"
    Orphaned --> Closed: "lease timeout expires"
    Active --> Spliced: "splice request accepted"
    Spliced --> Active: "splice teardown"
    Active --> Closed: "explicit close"
    Proving --> Closed: "authentication failure"
```

Sources: [cloud/apps/relay/src/relay.blackbox.test.ts:140-194](), [cloud/apps/relay/src/relay-server.ts:38-42]()

---

## 3. Database Abstraction & Concurrency Control

Persistence and concurrency are managed through the `RelayDatabase` interface, supporting SQLite for testing (`openInMemoryRelayDatabase`) and PostgreSQL (`openRelayDatabase`) for production operations [cloud/apps/relay/src/database.ts:36]().

### Key Database Mechanics
- **`RelayDatabase` Interface**: Defines standard connection pooling, transactions, and locked query routines with bounded acquisition timeouts [cloud/apps/relay/src/database.ts:36-40]().
- **Inventory Locking**: Fleet operations acquire row locks on inventory tables (e.g., `relay_cells`, `relay_assignments`) with strict timeouts to prevent deadlocks [cloud/apps/relay/src/edge-relay.ts:79-84]().
- **Connection Pools**: Configured via environment variables like `ORCA_RELAY_DATABASE_POOL_MAX` (defaulting to 10 general pool max or 3 for directors) [cloud/apps/relay/src/config.ts:88](), [cloud/apps/relay/src/config.ts:12-13]().

### Diagram: Database Abstraction and Lock Control Flow

```mermaid
graph TD
    subgraph cloud/apps/relay/src
      A["RelayDatabase"] -->|Implemented by| B["PostgresDatabase"]
      A -->|Implemented by| C["SqliteDatabase"]
      D["EdgeAssignments"] -->|Queries transaction| A
      E["RelayAssignmentStore"] -->|Executes queryLocked| A
    end

    A -->|ManagesPool| F["RELAY_DATABASE_POOL_MAX"]
    B -->|ConnectsTo| G["PostgreSQL Instance"]
    C -->|ConnectsTo| H["In-Memory SQLite"]
```

Sources: [cloud/apps/relay/src/database.ts:36-40](), [cloud/apps/relay/src/config.ts:12-13](), [cloud/apps/relay/src/edge-relay.ts:79-84]()

---

## 4. Admission Budgets & Resource Control

The relay enforces **admission budgets** as quotas and membership limits controlling:
- Maximum allowed connections per cell and aggregate capacity requests, defined by `RELAY_ADMISSION_BUDGETS` and `cellPlacementCeiling` [cloud/apps/relay/src/relay-server.ts:2]().
- Cell connection hard caps and unobserved bounds (`ORCA_RELAY_CELL_CONNECTION_HARD_CAP`, `ORCA_RELAY_CELL_CONNECTION_UNOBSERVED_BOUND`) [cloud/apps/relay/src/config.ts:56-66]().
- Admission lanes and queuing metrics managed through `Hono` app request pipelines (`ORCA_RELAY_PUBLIC_ASSIGNMENT_QUEUE_MAX`, `ORCA_RELAY_PUBLIC_ASSIGNMENT_WAIT_MS`) [cloud/apps/relay/src/config.ts:133-144]().

Sources: [cloud/apps/relay/src/relay-server.ts:2](), [cloud/apps/relay/src/config.ts:56-66](), [cloud/apps/relay/src/config.ts:133-144]()

---

## 5. Close Codes & Disconnection Semantics

When WebSocket connections in the relay close, specific **close codes** and reasons are communicated:
- Regular close (`1000`) indicates normal closure.
- Protocol errors, handshake mismatches, or resource exhaustion utilize standardized integers defined in `RELAY_CLOSE_CODE` [cloud/apps/relay/src/relay-server.ts:4]().
- Connection loss triggers cleanup routines in `closeRelayWebSocket` to propagate disconnection semantics to paired multiplexers [cloud/apps/relay/src/relay-server.ts:49]().

Sources: [cloud/apps/relay/src/relay-server.ts:4](), [cloud/apps/relay/src/relay-server.ts:49]()

---

## 6. Relay Wire Contract & Frame Shapes

The wire contract (`@orca-cloud/relay-contract`) defines JSON-RPC message frame shapes, message types, and encoding schemes for communication over relay WebSockets.

- **Control Messages**: Includes `HostHelloSchema`, `HostChallengeAckSchema`, and capabilities negotiation headers (`RELAY_HOST_CAPABILITIES_HEADER`, `RELAY_ASSIGNMENT_LEASE_HEADER`) [cloud/apps/relay/src/relay-server.ts:3]().
- **Host Proof Transcripts**: Cryptographic verification protocols generate secure HMAC inputs and challenge-response nonces to authenticate connected hosts [cloud/apps/relay/src/relay.blackbox.test.ts:13-15](), [cloud/apps/relay/src/relay.blackbox.test.ts:166-192]().

Sources: [cloud/apps/relay/src/relay-server.ts:3](), [cloud/apps/relay/src/relay.blackbox.test.ts:13-15](), [cloud/apps/relay/src/relay-server.ts:166-192]()

---

## 7. Relay Edge Integration & Cohorts

Directors support an optional **Relay Edge** abstraction via `EdgeAssignments` (`cloud/apps/relay/src/edge-relay.ts`), enabling a portion of hosts to be routed to an edge object store and proxy cluster [cloud/apps/relay/src/edge-relay.ts:50]().

- **Edge Cohort Membership**: Determined by `inEdgeCohort` using hash bucketing (`edgeCohortBucket`) and rollout configurations (`ORCA_RELAY_EDGE_ROLLOUT_PERCENT`) [cloud/apps/relay/src/edge-relay-cohort.ts:40-67]().
- **Epoch Floor Tracking**: `mapEpochFloor` ensures edge assignments mint strictly newer assignment epochs than any existing reserve or phone records [cloud/apps/relay/src/edge-relay-cohort.ts:120-128]().
- **Fence Retry Loop**: When hosts leave the edge, `fenceEdge` and `retryPendingFences` ensure edge objects are updated with the host's new cell destination, with exponential backoff handling unavailable edge admin APIs [cloud/apps/relay/src/edge-relay-fence.ts:21-42](), [cloud/apps/relay/src/edge-relay-fence.ts:68-101]().

Sources: [cloud/apps/relay/src/edge-relay.ts:50](), [cloud/apps/relay/src/edge-relay-cohort.ts:40-67](), [cloud/apps/relay/src/edge-relay-cohort.ts:120-128](), [cloud/apps/relay/src/edge-relay-fence.ts:21-42](), [cloud/apps/relay/src/edge-relay-fence.ts:68-101]()

---

## 8. Summary Table of Key Classes and Functions

| Name | Location | Role / Description |
| :--- | :--- | :--- |
| `createRelayServer` | `cloud/apps/relay/src/relay-server.ts` | Entrypoint for establishing HTTP/WebSocket server, upgrading sockets, and handling admission capacity |
| `createRelayApp` | `cloud/apps/relay/src/app.ts` | Hono application container defining `/v1/assign`, `/v1/resolve`, and administrative routes |
| `EdgeAssignments` | `cloud/apps/relay/src/edge-relay.ts` | Manages edge cell registration, host migrations to the relay edge, and device synchronization |
| `EdgeEvacuation` | `cloud/apps/relay/src/edge-relay-evacuation.ts` | Sweeps edge rows whose hosts left the cohort and coordinates background edge draining |
| `RelayAssignmentStore` | `cloud/apps/relay/src/assignment/assignment-store.ts` | Manages assignments, migrations, cell heartbeats, and regional rehoming state |
| `RelayDatabase` | `cloud/apps/relay/src/database/database.ts` | Database abstraction interface supporting transactions and locked queries across SQLite and PostgreSQL |
| `HostSessionRegistry` | `cloud/apps/relay/src/connections/host-session-registry.ts` | Manages host control sessions, authentication state transitions, and splice coordination |
| `retryPendingFences` | `cloud/apps/relay/src/edge-relay-fence.ts` | Retries failed edge fence operations with exponential backoff |

Sources: [cloud/apps/relay/src/relay-server.ts:133](), [cloud/apps/relay/src/app.ts:111](), [cloud/apps/relay/src/edge-relay.ts:50](), [cloud/apps/relay/src/edge-relay-evacuation.ts:32](), [cloud/apps/relay/src/assignment/assignment-store.ts:29](), [cloud/apps/relay/src/database/database.ts:36](), [cloud/apps/relay/src/connections/host-session-registry.ts:38](), [cloud/apps/relay/src/edge-relay-fence.ts:107]

---

# Page: Push Gateway

# Push Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/preflight-cli-platforms.yml](.github/workflows/preflight-cli-platforms.yml)
- [cloud/apps/relay/src/app.ts](cloud/apps/relay/src/app.ts)
- [cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts](cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts)
- [cloud/apps/relay/src/config.ts](cloud/apps/relay/src/config.ts)
- [cloud/apps/relay/src/database/database.ts](cloud/apps/relay/src/database/database.ts)
- [cloud/apps/relay/src/edge-admin-client.ts](cloud/apps/relay/src/edge-admin-client.ts)
- [cloud/apps/relay/src/edge-relay-cohort.ts](cloud/apps/relay/src/edge-relay-cohort.ts)
- [cloud/apps/relay/src/edge-relay-control.ts](cloud/apps/relay/src/edge-relay-control.ts)
- [cloud/apps/relay/src/edge-relay-evacuation.ts](cloud/apps/relay/src/edge-relay-evacuation.ts)
- [cloud/apps/relay/src/edge-relay-fence.ts](cloud/apps/relay/src/edge-relay-fence.ts)
- [cloud/apps/relay/src/edge-relay-phase2.test.ts](cloud/apps/relay/src/edge-relay-phase2.test.ts)
- [cloud/apps/relay/src/edge-relay-postgres.test.ts](cloud/apps/relay/src/edge-relay-postgres.test.ts)
- [cloud/apps/relay/src/edge-relay.test.ts](cloud/apps/relay/src/edge-relay.test.ts)
- [cloud/apps/relay/src/edge-relay.ts](cloud/apps/relay/src/edge-relay.ts)
- [cloud/apps/relay/src/relay-server.ts](cloud/apps/relay/src/relay-server.ts)
- [cloud/packages/cloud-database/src/cloud-notifications.test.ts](cloud/packages/cloud-database/src/cloud-notifications.test.ts)
- [cloud/packages/postgres-schema/src/schema-lock-target.test.ts](cloud/packages/postgres-schema/src/schema-lock-target.test.ts)
- [config/flaky-test-pattern-baseline.txt](config/flaky-test-pattern-baseline.txt)
- [config/reliability-gates.jsonc](config/reliability-gates.jsonc)
- [config/scripts/ci/sharding/ci-shard-timings.json](config/scripts/ci/sharding/ci-shard-timings.json)
- [config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs](config/scripts/test-runtime/sqlite-admission/vitest-node-runtime-files.mjs)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-persistence.ts)
- [src/main/network/best-effort-socket-type-of-service.test.ts](src/main/network/best-effort-socket-type-of-service.test.ts)
- [src/main/network/best-effort-socket-type-of-service.ts](src/main/network/best-effort-socket-type-of-service.ts)
- [src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts](src/main/runtime/agent-session/records/structured-agent-session-mobile-restore.test.ts)
- [src/main/runtime/construction/orca-runtime.test.ts](src/main/runtime/construction/orca-runtime.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.test.ts)
- [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts](src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts)
- [src/main/speech/openai-compatible-speech-provider-store.test.ts](src/main/speech/openai-compatible-speech-provider-store.test.ts)
- [src/main/startup/configure-process.test.ts](src/main/startup/configure-process.test.ts)
- [src/main/startup/configure-process.ts](src/main/startup/configure-process.ts)
- [src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts](src/main/startup/windows-install-permissions/windows-install-dir-package-acl-repair.test.ts)
- [src/main/startup/windows-startup/windows-user-data-acl.test.ts](src/main/startup/windows-startup/windows-user-data-acl.test.ts)
- [src/main/workspaces/creation/worktree-create-in-flight.test.ts](src/main/workspaces/creation/worktree-create-in-flight.test.ts)
- [src/main/wsl/execution/wsl-command-channel.test.ts](src/main/wsl/execution/wsl-command-channel.test.ts)
- [src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx](src/renderer/src/components/right-sidebar/plugin-panels/PluginPanel.test.tsx)
- [src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts](src/renderer/src/components/sidebar/workspace-card/activity/worktree-agent-rows-projection.test.ts)
- [src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts](src/renderer/src/components/terminal-pane/links/files/terminal-worktree-path-link.test.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts](src/renderer/src/components/terminal-pane/pty-connection/tests/pty-connection-completion-and-notification.test.ts)
- [src/shared/mcp/configuration/mcp-config.test.ts](src/shared/mcp/configuration/mcp-config.test.ts)

</details>



The Push Gateway component within the Orca cloud infrastructure (`cloud/apps/push` and `packages/push-contract`) handles mobile notification delivery, X25519 host authentication, push token registration, and APNs/FCM dispatches. It also enforces usage quotas, manages notification event persistence, and coordinates with local dismissal stores on client runtimes.

## Purpose and Scope

The Push Gateway acts as the central ingestion and routing nexus for push notifications targeted at the Orca mobile companion app. It relies on `packages/push-contract` for shared wire schemas and utilizes cryptographic primitives to verify communication between desktop hosts, relay services, and mobile clients. 

Key responsibilities include:
*   **X25519 Host Authentication**: Securing payload routing via public-key cryptography.
*   **Push Token Registration**: Managing APNs (Apple) and FCM (Firebase) tokens submitted by mobile devices.
*   **APNs/FCM Delivery**: Interfacing with downstream notification push networks.
*   **Quotas & Rate Limiting**: Preventing notification floods and managing resource consumption.
*   **Notification Event Persistence & Dismissals**: Recording delivery states, dispatch history, and handling local notification dismissal state machines.

Sources:
*   [cloud/apps/push/package.json]()
*   [cloud/packages/push-contract/package.json]()
*   [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts]()

## Architecture and Data Flow

The Push Gateway interacts with the mobile companion app, the desktop host via the Relay Service, and external notification push networks, while local runtimes track dismissal events via specialized persistence stores.

### High-Level Data Flow and Code Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["Mobile Companion App"]
        D["Desktop App"]
        R["Relay Service"]
    end

    subgraph "CodeEntitySpace"
        PG["PushGatewayService"]
        DISC["MobileNotificationDismissalStore"]
        APNS["ApnsClient"]
        FCM["FcmClient"]
        DB["NotificationEventStore"]
    end

    M -- "Register Token" --> PG
    D -- "Dispatch Event" --> R
    R -- "Forward Request" --> PG
    PG -- "Deliver iOS" --> APNS
    PG -- "Deliver Android" --> FCM
    PG -- "Persist Audit" --> DB
    M -- "Dismiss Notification" --> DISC
```

1.  **Push Token Registration**: The mobile companion app registers its APNs or FCM token with the Push Gateway upon establishing credentials.
2.  **Notification Dispatches**: When a desktop instance triggers an alert, the request travels through the Relay Service into the Push Gateway.
3.  **Delivery, Persistence & Dismissal**: The gateway routes the payload to either `ApnsClient` or `FcmClient`, records the transition using audit logs, and synchronizes dismissal actions through `MobileNotificationDismissalStore`.

Sources:
*   [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts]()
*   [cloud/apps/relay/src/relay-server.ts]()

## Key Components and Implementation Details

### `cloud/apps/push` & X25519 Authentication

The `cloud/apps/push` workspace implements the gateway server logic, token state machines, authorization gates, and payload translation. X25519 host authentication ensures that only cryptographically verified desktop hosts and relay nodes can dispatch notifications on behalf of a user session.

```mermaid
graph TD
    subgraph "cloud/apps/push"
        API["ApiRouter"]
        AUTH["X25519AuthMiddleware"]
        REG["TokenRegistry"]
        DISP["NotificationDispatcher"]
        QUOTA["QuotaManager"]
    end

    API -- "Verify X25519 Signature" --> AUTH
    AUTH -- "Authorized" --> REG
    AUTH -- "Authorized" --> DISP
    DISP -- "Enforce Limits" --> QUOTA
```

*   **`ApiRouter`**: Exposes HTTP endpoints for token registration and notification dispatch.
*   **`X25519AuthMiddleware`**: Validates request signatures using curve25519/Ed25519 keypairs and shared session secrets.
*   **`TokenRegistry`**: Stores associations between `hostId`, `deviceToken`, and target operating systems.
*   **`NotificationDispatcher`**: Determines whether to target APNs or FCM based on registered tokens.
*   **`QuotaManager`**: Tracks host-level rates to drop excessive outbound notifications.

Sources:
*   [cloud/apps/push/package.json]()
*   [cloud/apps/relay/src/app.ts]()

### Notification Event Persistence and Dismissal Stores

Client and server coordination requires robust state tracking for notification delivery and user interactions (such as dismissals). The dismissal store architecture ensures that cleared or dismissed notifications do not repeatedly nag the user across devices.

*   **`MobileNotificationDismissalStore`**: Manages durable records of dismissed notification IDs and sync state.
*   **`MobileNotificationDismissalEntries`**: Encapsulates data models and payload transformers for dismissal synchronization.

```mermaid
graph TD
    subgraph "packages/push-contract & Runtime"
        REQ["PushTokenRegistrationRequest"]
        SEND["NotificationSendRequest"]
        DISC_STORE["MobileNotificationDismissalStore"]
        DISC_ENT["MobileNotificationDismissalEntries"]
    end

    REQ --> SEND
    DISC_STORE --> DISC_ENT
```

*   **`PushTokenRegistrationRequest`**: Carries device-specific tokens and host identifiers.
*   **`NotificationSendRequest`**: Contains payload fields (`title`, `body`, `source`) routed from the desktop host.
*   **`MobileNotificationDismissalStore`**: Persists dismissal entries locally to prevent redundant UI alerts.

Sources:
*   [src/main/runtime/push/notifications/mobile-notification-dismissal-store.ts]()
*   [src/main/runtime/push/notifications/mobile-notification-dismissal-entries.ts]()

---

# Page: Relay Edge, Ops & Infrastructure

# Relay Edge, Ops & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-pull-request-job-timeouts.mjs](.github/scripts/check-pull-request-job-timeouts.mjs)
- [.github/workflows/ci-closed-pr-caches.yml](.github/workflows/ci-closed-pr-caches.yml)
- [.github/workflows/cloud-verify.yml](.github/workflows/cloud-verify.yml)
- [.github/workflows/computer-e2e.yml](.github/workflows/computer-e2e.yml)
- [.github/workflows/computer-macos-native.yml](.github/workflows/computer-macos-native.yml)
- [.github/workflows/computer-task-benchmark.yml](.github/workflows/computer-task-benchmark.yml)
- [.github/workflows/release-javascript-benchmark.yml](.github/workflows/release-javascript-benchmark.yml)
- [cloud/apps/relay-edge/src/admin.ts](cloud/apps/relay-edge/src/admin.ts)
- [cloud/apps/relay-edge/src/alerts-cloudflare.ts](cloud/apps/relay-edge/src/alerts-cloudflare.ts)
- [cloud/apps/relay-edge/src/alerts-probe.ts](cloud/apps/relay-edge/src/alerts-probe.ts)
- [cloud/apps/relay-edge/src/alerts-rules.ts](cloud/apps/relay-edge/src/alerts-rules.ts)
- [cloud/apps/relay-edge/src/alerts.ts](cloud/apps/relay-edge/src/alerts.ts)
- [cloud/apps/relay-edge/src/env.ts](cloud/apps/relay-edge/src/env.ts)
- [cloud/apps/relay-edge/src/health.ts](cloud/apps/relay-edge/src/health.ts)
- [cloud/apps/relay-edge/src/host-relay-base.ts](cloud/apps/relay-edge/src/host-relay-base.ts)
- [cloud/apps/relay-edge/src/host-relay-control.ts](cloud/apps/relay-edge/src/host-relay-control.ts)
- [cloud/apps/relay-edge/src/host-relay-handshake.ts](cloud/apps/relay-edge/src/host-relay-handshake.ts)
- [cloud/apps/relay-edge/src/host-relay-phones.ts](cloud/apps/relay-edge/src/host-relay-phones.ts)
- [cloud/apps/relay-edge/src/host-relay.ts](cloud/apps/relay-edge/src/host-relay.ts)
- [cloud/apps/relay-edge/src/index.ts](cloud/apps/relay-edge/src/index.ts)
- [cloud/apps/relay-edge/src/jwks-persist.ts](cloud/apps/relay-edge/src/jwks-persist.ts)
- [cloud/apps/relay-edge/src/jwt.ts](cloud/apps/relay-edge/src/jwt.ts)
- [cloud/apps/relay-edge/src/metrics.ts](cloud/apps/relay-edge/src/metrics.ts)
- [cloud/apps/relay-edge/src/preauth.ts](cloud/apps/relay-edge/src/preauth.ts)
- [cloud/apps/relay-edge/test/alerts.ts](cloud/apps/relay-edge/test/alerts.ts)
- [cloud/apps/relay-edge/test/harness-mvp-object.ts](cloud/apps/relay-edge/test/harness-mvp-object.ts)
- [cloud/apps/relay-edge/test/mvp-object-hardening.ts](cloud/apps/relay-edge/test/mvp-object-hardening.ts)
- [cloud/apps/relay-edge/test/mvp-object.ts](cloud/apps/relay-edge/test/mvp-object.ts)
- [cloud/apps/relay-edge/wrangler.alerts.jsonc](cloud/apps/relay-edge/wrangler.alerts.jsonc)
- [cloud/packages/relay-contract/src/control-messages.ts](cloud/packages/relay-contract/src/control-messages.ts)
- [config/benchmarks/computer-use/README.md](config/benchmarks/computer-use/README.md)
- [config/benchmarks/computer-use/bench.py](config/benchmarks/computer-use/bench.py)
- [config/benchmarks/computer-use/electron/main.js](config/benchmarks/computer-use/electron/main.js)
- [config/benchmarks/computer-use/fixture_gtk.py](config/benchmarks/computer-use/fixture_gtk.py)
- [config/benchmarks/computer-use/fixture_win.ps1](config/benchmarks/computer-use/fixture_win.ps1)
- [config/benchmarks/computer-use/linux_focus_probe.py](config/benchmarks/computer-use/linux_focus_probe.py)
- [config/benchmarks/computer-use/obs_win.py](config/benchmarks/computer-use/obs_win.py)
- [config/benchmarks/computer-use/obs_x11.py](config/benchmarks/computer-use/obs_x11.py)
- [config/benchmarks/computer-use/process_scope.py](config/benchmarks/computer-use/process_scope.py)
- [config/benchmarks/computer-use/providers.py](config/benchmarks/computer-use/providers.py)
- [config/benchmarks/computer-use/trial_contract.py](config/benchmarks/computer-use/trial_contract.py)

</details>



This page details the operational and infrastructural aspects of Orca's cloud tier, focusing on the `relay-edge` Cloudflare Worker architecture (host relay state management, Workers Analytics Engine metrics, and alerts), the `relay-ops` console and incident monitor, the `relay-fence-broker` mutation leasing and IAM model, the underlying Terraform infrastructure, cloud development scripts, and the `cloud-verify` CI workflow.

---

## Relay Edge & Worker Architecture

The `relay-edge` component runs as a Cloudflare Worker leveraging Durable Objects (`HostRelay`) to manage host control connections, device credentials, and connection multiplexing (`SpliceRelay`) [cloud/apps/relay-edge/src/host-relay.ts:1-8](). 

### Host Relay and State Management
Each relay host is governed by a single `HostRelay` Durable Object instance subclassing `HostRelayPhones`, `HostRelayControl`, `HostRelayHandshake`, and `HostRelayBase` [cloud/apps/relay-edge/src/host-relay.ts:25](). It handles:
*   **Director Admin Operations**: Methods such as `adminAssign()`, `adminExport()`, `adminErase()`, `adminDrain()`, and `adminVerify()` process signed administrative directives from the director service [cloud/apps/relay-edge/src/host-relay.ts:31-114]().
*   **Control Handshakes & Rebinds**: Validates host public keys, assignment epochs, and manages session rebinds within grace periods using `canRebind()` [cloud/apps/relay-edge/src/host-relay-handshake.ts:1-113]().
*   **Liveness & Silence Detection**: Monitors control frames, pongs, keepalives, and closes silent connections via `closeSilentControls()` and `deadControlMetric()` [cloud/apps/relay-edge/src/host-relay-control.ts:19-44]().

### Metrics Engine
Metrics are routed through the Cloudflare Workers Analytics Engine via the `metric()` function defined in `cloud/apps/relay-edge/src/metrics.ts` [cloud/apps/relay-edge/src/metrics.ts:1-73](). It records structured `MetricEvent` types across control loops, database ops, auth refreshes, and pre-auth throttling:

```typescript
export type MetricEvent =
  | 'control_active'
  | 'control_close'
  | 'phone_open'
  | 'phone_close'
  | 'alarm_lag_ms'
  | 'pong_rtt_ms'
  | 'splice_bytes'
  | 'refuse'
  | 'db_op'
  | 'sweep'
  | 'admin'
  | 'auth_refresh'
  | 'control_upgrade'
  | 'auth_expired_close'
  | 'silence_close'
  | 'reconnect_gap'
  | 'preauth_limited'
  | 'not_on_edge'
  | 'ingress_refused'
  | 'ingress_rejected'
  | 'ingress_config_invalid'
```
*(See `cloud/apps/relay-edge/src/metrics.ts:4-50]()`)*

Heartbeat events (`alarm_lag_ms`, `pong_rtt_ms`) are sampled using `HEARTBEAT_FACTOR` to control telemetry volume without affecting the relay data path [cloud/apps/relay-edge/src/metrics.ts:55-73]().

### Relay Edge Architecture & Data Flow

```mermaid
graph TD
    subgraph "Cloudflare Edge Worker"
        A[ClientRequest /v1/connect] --> B[preauth.ts]
        C[ControlSocket /host-control] --> D[HostRelay DurableObject]
        D --> E[HostRelayBase]
        E --> F[HostRelayHandshake]
        F --> G[HostRelayControl]
        G --> H[metrics.ts metric()]
    end

    subgraph "Telemetry & Storage"
        H -- "writeDataPoint()" --> I[Workers Analytics Engine]
        D -- "SQLite / ObjectStore" --> J[Durable Object Storage]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   `cloud/apps/relay-edge/src/metrics.ts`
*   `cloud/apps/relay-edge/src/host-relay.ts`
*   `cloud/apps/relay-edge/src/host-relay-handshake.ts`
*   `cloud/apps/relay-edge/src/host-relay-base.ts`
*   `cloud/apps/relay-edge/src/host-relay-control.ts`

---

## Relay Ops Console and Incident Monitor

The `relay-ops` console monitors and manages the Orca cloud relay service. The incident monitor (`cloud/apps/relay-ops/src/incident-monitor.ts` and `cloud/apps/relay-ops/src/incident-live-preflight-cli.ts`) probes relay endpoints, Cloud Monitoring data, compute inventory, and director status [cloud/docs/relay-incident-monitor.md:3-5]().

The monitor operates in two primary modes:
*   `dry-run`: A 15-minute pre-drain gate [cloud/docs/relay-incident-monitor.md:13]().
*   `monitor`: A 90-minute incident watch [cloud/docs/relay-incident-monitor.md:14]().

It enforces strict or recover-forward migration policies, polling every 60 seconds and recording aggregate evidence [cloud/docs/relay-incident-monitor.md:18-37](). State JSON, checkpoint JSONL, and Markdown reports are archived for 14 days without sensitive payload data [cloud/docs/relay-incident-monitor.md:38-39]().

Evaluation relies on `INCIDENT_MONITOR_THRESHOLDS`, checking active probe freshness, Cloud SQL health metrics (CPU, memory, backends, lock waits, deadlocks), connection pool wait times, and Director service concurrency [cloud/apps/relay-ops/src/incident-monitor.ts:8-112]().

### Incident Monitor Data Flow

```mermaid
graph TD
    subgraph "Monitoring Targets"
        A[Relay Instances]
        B[Director Service]
        C[Cloud SQL & Monitoring]
    end

    subgraph "Relay Ops Subsystems"
        D[incident-live-preflight-cli.ts] --> E[incident-monitor-sources.ts]
        E --> F[incident-monitor.ts]
        F --> G[INCIDENT_MONITOR_THRESHOLDS Evaluation]
    end

    A -- "Endpoint Probes" --> E
    B -- "Admin API Status" --> E
    C -- "Cloud Metrics" --> E
    G -- "State & Checkpoints" --> H[.relay-incidents/ Storage]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   `cloud/apps/relay-ops/src/incident-monitor.ts`
*   `cloud/apps/relay-ops/src/incident-live-preflight-cli.ts`
*   `cloud/apps/relay-ops/src/incident-monitor-sources.ts`
*   `cloud/docs/relay-incident-monitor.md`

---

## Relay Fence Broker, Lease & IAM Model

The `relay-fence-broker` manages access and mutations across the relay infrastructure via a mutation leasing and IAM model.

Key responsibilities include:
*   **Mutation Leasing**: Grants temporary, revocable permissions for resource modifications to prevent conflicts and ensure data integrity.
*   **IAM Integration**: Authenticates and authorizes users/services interacting with the relay via Google Cloud IAM.

The `cloud/infra/terraform/relay.tf` defines the `google_cloud_run_v2_service.relay_fence_broker` Cloud Run service [cloud/infra/terraform/relay.tf](). Production environments bind Workload Identity pools using `PRODUCTION_GCP_RELAY_FENCE_WORKLOAD_IDENTITY_PROVIDER` and `PRODUCTION_GCP_RELAY_FENCE_SERVICE_ACCOUNT` [cloud/docs/relay-workflows.md:66-67]().

### Fence Broker Interaction Model

```mermaid
graph TD
    A[ClientService] --> B[relay_fence_broker]
    B -- "Verify IAM & Lease" --> C[GCP IAM Service]
    C -- "Grant/Deny Token" --> B
    B -- "Issue Lease Token" --> A
    A -- "Execute Mutation" --> D[RelayInfrastructure]
    D -- "Validate Lease" --> B

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   `cloud/infra/terraform/relay.tf`
*   `cloud/docs/relay-workflows.md`
*   `cloud/dev/fixtures/terraform-root-partition/families.json`

---

## Terraform Infrastructure & Environments

Orca's cloud infrastructure is managed as Infrastructure as Code (IaC) using Terraform (`cloud/infra/terraform`) [cloud/infra/terraform/README.md](). These configurations provision virtual machines, networking, databases, load balancers, and Cloud Run services.

Environment-specific configurations in `cloud/infra/terraform/environments/staging.tfvars` and `production.tfvars` define project IDs, regions, machine types, boot images, and connection caps [cloud/infra/terraform/environments/staging.tfvars:1-138](), [cloud/infra/terraform/environments/production.tfvars:1-142](). Scripts such as `cloud/dev/scripts/relay-same-cap-script-census.test.mjs` parse these tfvars files to ensure consistency between Terraform variables and runtime startup scripts [cloud/dev/scripts/relay-same-cap-script-census.test.mjs:1-43]().

### Terraform Provisioning Architecture

```mermaid
graph TD
    A[DeveloperCommit] --> B[TerraformConfiguration]
    B --> C[TerraformCLI]
    C -- "terraform apply" --> D[GCPCloudProvider]
    D --> E[RelayService]
    D --> F[PushGateway]
    D --> G[FenceBroker]
    D --> H[CloudSQL]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   `cloud/infra/terraform/README.md`
*   `cloud/docs/relay-workflows.md`
*   `cloud/dev/scripts/relay-same-cap-script-census.test.mjs`
*   `cloud/infra/terraform/environments/staging.tfvars`
*   `cloud/infra/terraform/environments/production.tfvars`

---

## Cloud Development Scripts & Census

The `cloud` workspace includes utility scripts for local testing, plan validation, and wave deployments:
*   **Capacity Plan Validation**: `cloud/dev/scripts/validate-relay-capacity-plan.mjs` verifies hard caps, unobserved bounds, and image digests [cloud/dev/scripts/validate-relay-capacity-plan.mjs:39-99]().
*   **Same-Cap Wave Management**: `cloud/dev/scripts/relay-production-same-cap-wave.mjs` resolves cell admission classes, selector wave deltas, and drain pace windows [cloud/dev/scripts/relay-production-same-cap-wave.mjs:7-60]().
*   **Workflow & Census Tests**: `cloud/dev/scripts/relay-repository.mjs` and `cloud/dev/scripts/relay-same-script-census.test.mjs` test consistency across Terraform root partitions and workflow definitions [cloud/dev/scripts/relay-same-cap-script-census.test.mjs:1-171]().

These scripts are wrapped by `pnpm` tasks defined in `cloud/package.json` (`infra:apply`, `infra:plan`, `ops:relay`, `incident:relay`) [cloud/package.json:11-18]().

Sources:
*   `cloud/dev/scripts/validate-relay-capacity-plan.mjs`
*   `cloud/dev/scripts/relay-production-same-cap-wave.mjs`
*   `cloud/dev/scripts/relay-repository.mjs`
*   `cloud/dev/scripts/relay-same-cap-script-census.test.mjs`
*   `cloud/package.json`

---

## Cloud-Verify CI Workflow & Deployments

The `cloud-verify` CI workflow validates cloud changes prior to deployment. Reusable workflows like `cloud/.github/workflows/cloud-deploy-relay-production-same-cap-job.yml` govern verification, application, and rollback steps [cloud/.github/workflows/cloud-deploy-relay-production-same-cap-job.yml:4-21]().

Key pipeline steps include input validation, checkout, Node/pnpm dependency installation, Terraform configuration setup, cell admission class resolution (`relay-production-same-cap-wave.mjs`), GCP Workload Identity authentication, and Cloud SQL rollout lease acquisition [cloud/.github/workflows/cloud-deploy-relay-production-same-cap-job.yml:78-145]().

### Cloud-Verify Workflow Execution

```mermaid
graph TD
    A[WorkflowTrigger] --> B[cloud-deploy-relay-production-same-cap-job.yml]
    B --> C[ValidateInputs]
    C --> D[SetupNodeAndPnpm]
    D --> E[SetupTerraform]
    E --> F[ResolveCellAdmissionClass relay-production-same-cap-wave.mjs]
    F --> G[AuthenticateGCP WorkloadIdentity]
    G --> H[AcquireCloudSqlLease]
    H --> I[ExecuteTerraformApply]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   `cloud/.github/workflows/cloud-deploy-relay-production-same-cap-job.yml`
*   `cloud/docs/relay-incident-monitor.md`
*   `cloud/docs/relay-workflows.md`
*   `cloud/dev/scripts/relay-production-same-cap-wave.mjs`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [config/build-plugins/dev-rolldown-runtime-env.ts](config/build-plugins/dev-rolldown-runtime-env.ts)
- [config/build-plugins/dev-serve-config.ts](config/build-plugins/dev-serve-config.ts)
- [config/build-plugins/renderer-bundled-dev.ts](config/build-plugins/renderer-bundled-dev.ts)
- [config/build-plugins/worker-thread-entry-names.ts](config/build-plugins/worker-thread-entry-names.ts)
- [config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs](config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs)
- [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs](config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs)
- [config/scripts/orcad-distribution/template/build-orcad-template.mjs](config/scripts/orcad-distribution/template/build-orcad-template.mjs)
- [config/scripts/preflight/changed-checks/check-changed.mjs](config/scripts/preflight/changed-checks/check-changed.mjs)
- [config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs](config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs)
- [config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs](config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs)
- [config/vitest.config.ts](config/vitest.config.ts)
- [docs/agents-md-refs/component-fixtures.md](docs/agents-md-refs/component-fixtures.md)
- [docs/agents-md-refs/cross-platform-support.md](docs/agents-md-refs/cross-platform-support.md)
- [docs/agents-md-refs/git-workflow.md](docs/agents-md-refs/git-workflow.md)
- [docs/agents-md-refs/test-antipatterns.md](docs/agents-md-refs/test-antipatterns.md)
- [docs/development.md](docs/development.md)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.tr.md](docs/readme/README.tr.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/site/content/docs/mobile.mdx](docs/site/content/docs/mobile.mdx)
- [src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts](src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts)
- [src/main/agent-hooks/identity/agent-identity-demand.ts](src/main/agent-hooks/identity/agent-identity-demand.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-client.ts](src/main/agent-hooks/identity/agent-identity-worker-client.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-entry.ts](src/main/agent-hooks/identity/agent-identity-worker-entry.ts)
- [src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts](src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and technical abstractions used within Orca. It serves as a bridge between high-level functional requirements and the underlying implementation details in the Electron and React layers. The definitions here include relevant file pointers and implementation notes to aid developers in locating and understanding key concepts across the codebase.

---

## Core Domain Entities

### Repo (Repository)
In Orca, a **Repo** represents a registered base or parent Git repository, forming the foundational unit for managing source code workspaces.

- **Definition**: Contains metadata such as `id`, `path`, `badgeColor`, and optional `gitRemoteIdentity`. Supports remote attributes like `executionHostId` for SSH/WSL remote hosts.
- **Implementation**: Defined in TypeScript types in `src/shared/types.ts` [src/shared/types.ts:81-123]().
- **Persistence**: Stored persistently in the global state JSON file (`orca-data.json`) managed by the `Store` class [src/main/persistence.ts:1-8]().

Sources:
[src/shared/types.ts:81-123](), [src/main/persistence.ts:1-8]()

### Worktree
A **Worktree** is a Git worktree—an isolated checkout directory linked to a parent `Repo` sharing the same Git history.

- **Identification**: Uses composite IDs encoding repository and worktree context, including floating terminal worktree IDs for synthetic terminals.
- **Metadata**: `WorktreeMeta` holds UI-related data such as display name, badge colors, linked GitHub PR/issue info, last checked timestamps, and unread markers.
- **Lifecycle**: Managed client-side in a Zustand store slice (`WorktreeSlice`), with synchronization provided by `OrcaRuntimeService` in the main process [src/main/runtime/orca-runtime.ts:47-53]().
- **Relevant Types**: `Worktree`, `WorktreeMeta`, `WorktreeLineage`.
- **Key Files**: [src/shared/types.ts:220-250](), [src/renderer/src/store/slices/worktrees.ts:20-60](), [src/main/runtime/orca-runtime.ts:47-53]().

Sources:
[src/shared/types.ts:220-250](), [src/renderer/src/store/slices/worktrees.ts:20-60](), [src/main/runtime/orca-runtime.ts:47-53]()

### PTY (Pseudo-Terminal)
The process abstraction used to spawn and interact with shell processes, enabling terminal emulation.

- **Implementation**: Managed by `node-pty` in the main process, wrapped by providers such as `LocalPtyProvider`, `SshPtyProvider`, and `DaemonPtyProvider`.
- **IPC Transport**: PTY commands and streaming data are exchanged over IPC channels (`pty:write`, `pty:data`) between main and renderer [src/main/ipc/pty.ts:1-39]().
- **Control and Lifecycle**: PTY lifecycle management includes spawn, write, resize, kill commands, and output data dispatchers.
- **Relevant Files**: [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]().

Sources:
[src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]()

---

## Architecture & Communication

### Electron IPC & ContextBridge
Electron follows a three-process model: Main (backend logic), Preload (secure IPC exposure), and Renderer (UI).

- **ContextBridge**: The preload script exposes defined IPC APIs on `window.api` for safe interaction between renderer and main process [src/preload/index.ts:1-156]().
- **IPC Channels**: Used extensively for commands related to repos, worktrees, PTYs, Git/GitHub operations, and settings.
- **Key Files**: API registrations in [src/preload/index.ts:1-156]() and IPC handlers in [src/main/ipc/pty.ts:1-39]().

Sources:
[src/preload/index.ts:1-156](), [src/main/ipc/pty.ts:1-39]()

### Runtime RPC & Automation
Orca exposes an RPC server (`OrcaRuntimeRpcServer`) to enable CLI tools and AI agents to perform programmatic control of worktrees, terminals, and sessions.

- **OrcaRuntimeService**: Core main-process service managing mutable live graphs of worktrees, PTYs, agent activity, and automation [src/main/runtime/orca-runtime.ts:5-11]().
- **AutomationService**: Embedded in `OrcaRuntimeService`, it manages scheduled and triggered headless workspace creation and task orchestration [src/main/runtime/orca-runtime.ts:16-18]().

Sources:
[src/main/runtime/orca-runtime.ts:5-11](), [src/main/runtime/orca-runtime.ts:16-18]()

---

## Code Entity Mapping: Natural Language to Implementation

### Overview Diagram from User Concepts to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Repo["Repo (Repository)"]
    NL_Worktree["Worktree (Git Worktree)"]
    NL_PTY["PTY (Pseudo-Terminal)"]
    NL_Agent["AI Agent / Activity"]
    NL_Automation["Automation (Scheduled Tasks)"]
    NL_Storage["Persistent Storage / State"]
    NL_Relay["Relay (Cloud Service)"]
    NL_NativeChat["Native Chat (AI Conversation UI)"]
    NL_AIVault["AI Vault (Session Scanning)"]
    NL_ReliabilityGate["Reliability Gate (Feature Validation)"]
  end

  subgraph "Code Entity Space"
    CE_RepoData["Repo Type & ProjectHostSetup (src/shared/types.ts)"]
    CE_WorktreeMeta["WorktreeMeta (UI Metadata, src/shared/types.ts)"]
    CE_PTYProvider["LocalPtyProvider / SshPtyProvider (src/main/providers/local-pty-provider.ts)"]
    CE_RuntimeService["OrcaRuntimeService (src/main/runtime/orca-runtime.ts)"]
    CE_AgentStatus["Agent Status Detection (OrcaRuntimeService)"]
    CE_AutomationSvc["AutomationsApi (src/preload/api-types.ts)"]
    CE_Store["Store – persistence to orca-data.json (src/main/persistence.ts)"]
    CE_IPCPreload["Preload Context Bridge (src/preload/index.ts)"]
    CE_RelayService["Relay Service (cloud/apps/relay)"]
    CE_NativeChatApi["NativeChatApi (src/preload/api-types.ts)"]
    CE_AIVaultApi["AiVaultApi (src/preload/api-types.ts)"]
    CE_ReliabilityGatesConfig["reliability-gates.jsonc (config/reliability-gates.jsonc)"]
  end

  NL_Repo --> CE_RepoData
  NL_Worktree --> CE_WorktreeMeta
  NL_PTY --> CE_PTYProvider
  NL_Agent --> CE_AgentStatus
  NL_Automation --> CE_AutomationSvc
  NL_Storage --> CE_Store
  NL_Relay --> CE_RelayService
  NL_NativeChat --> CE_NativeChatApi
  NL_AIVault --> CE_AIVaultApi
  NL_ReliabilityGate --> CE_ReliabilityGatesConfig

  CE_Store --> CE_RepoData
  CE_Store --> CE_WorktreeMeta
  CE_IPCPreload --> CE_PTYProvider
  CE_IPCPreload --> CE_Store
  CE_IPCPreload --> CE_RuntimeService
  CE_IPCPreload --> CE_AutomationSvc
  CE_IPCPreload --> CE_NativeChatApi
  CE_IPCPreload --> CE_AIVaultApi
```
Sources:
[src/shared/types.ts:81-250](), [src/main/persistence.ts:1-8](), [src/main/runtime/orca-runtime.ts:5-18](), [src/preload/index.ts:1-156](), [src/preload/api-types.ts:1-172](), [config/reliability-gates.jsonc:1-106]()

---

## Technical Terms & Abbreviations

| Term | Definition | File Reference |
|---|---|---|
| **ACP Dialect** | Agent Communication Protocol dialect (e.g. opencode, omp, grok, antigravity) defining wire contracts for structured sessions. | [src/renderer/src/i18n/en-runtime-required.json:20-25]() |
| **Agent Hook** | A mechanism for AI agents to interact with the Orca environment, often through terminal output or specific hooks. | [src/preload/api-types.ts:10]() |
| **Agent Status** | Tracks AI agent activity in terminal sessions by detecting specific terminal titles and OSC data. | [src/main/runtime/orca-runtime.ts:35]() |
| **AI Vault** | A subsystem for scanning and parsing agent session data across various AI products, extracting information for activity surfaces. | [src/preload/api-types.ts:20](), [src/renderer/src/i18n/en-runtime-required.json:27-56]() |
| **Automation** | Headless workflow and task orchestration system for scheduled or triggered automations. | [src/preload/api-types.ts:22](), [src/preload/index.ts:82]() |
| **Base Ref** | Default branch name (e.g., `main`) from which new worktrees branch. | [src/shared/types.ts:104-112]() |
| **Cell/Director (Relay)**| Roles within the cloud relay service. A "director" manages connections and routes traffic to "cells" which handle the actual data splicing. | [cloud/apps/relay/src/assignment-store.ts]() |
| **Context Bridge** | Electron pattern exposing secure IPC APIs from main/preload to renderer (`window.api`). | [src/preload/index.ts:1-2](), [src/preload/api-types.ts:73-75]() |
| **Orcad Daemon** | Out-of-process helper service used for PTY, FS, and Git operations, for remote or headless usage. | [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs]() |
| **Execution Host** | Abstracts runtime environment where worktrees execute: local, SSH, WSL, or remote runtime. | [src/shared/types.ts:110-130]() |
| **Hydration** | Process of loading persisted state from disk into memory, syncing worktrees and sessions. | [src/renderer/src/store/slices/worktrees.ts:77-78]() |
| **Native Chat** | An overlay rendering AI agent conversations as structured messages directly within terminal tabs. | [src/preload/api-types.ts:41](), [src/renderer/src/i18n/en-runtime-required.json:71-88]() |
| **PTY Provider** | Interface for spawning/managing PTYs; supports local, SSH, and daemon backends. | [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]() |
| **Ratchet** | Automated quality, test, or lint gate that enforces tightening standards (e.g., test anti-patterns or code quality ratchets). | [AGENTS.md:5]() |
| **Reliability Gate** | A configuration entry defining criteria and evidence for promoting features, ensuring stability and performance. | [config/reliability-gates.jsonc:1-106]() |
| **Relay** | A cloud service that splices mobile and desktop WebSocket sessions, enabling remote access and functionality. | [cloud/apps/relay/src/assignment-store.ts]() |
| **Runtime RPC** | RPC interface enabling CLI & AI agents to interact with Orca programmatically. | [src/main/runtime/orca-runtime.ts:3-11]() |
| **Shell-Ready Barrier** | A mechanism to ensure a shell is fully initialized and ready to accept commands before further interaction. | [src/main/ipc/pty.ts:1]() |
| **Worktree Lineage** | Parent-child relationships among worktrees for nested workspace organization. | [src/renderer/src/store/slices/worktrees.ts:10-12]() |
| **WSL Host** | Windows Subsystem for Linux integration providing guest agent hook relays, distro discovery, and storage dispositions. | [src/renderer/src/i18n/en-runtime-required.json:37-54]() |

Sources:
[src/shared/types.ts:81-250](), [src/main/persistence.ts:1-8](), [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:3-53](), [src/preload/index.ts:1-156](), [src/preload/api-types.ts:1-41](), [src/renderer/src/i18n/en-runtime-required.json:20-88](), [config/reliability-gates.jsonc:1-106](), [cloud/apps/relay/src/assignment-store.ts](), [AGENTS.md:5]()

---

## System Data Flow

### Terminal Data Flow & Agent Status Detection

```mermaid
sequenceDiagram
  participant UI as "Renderer: xterm.js (TerminalPane.tsx)"
  participant Preload as "Preload: window.api.pty"
  participant Main as "Main process: IPC ipcMain (pty:write, pty:data)"
  participant Runtime as "OrcaRuntimeService"
  participant PTY as "LocalPtyProvider (node-pty)"

  UI->>Preload: pty.write(ptyId, user_input)
  Preload->>Main: ipcRenderer.send('pty:write', user_input)
  Main->>PTY: LocalPtyProvider.write(user_input)
  PTY-->>Main: onData(output_data)
  Main->>Runtime: notifyOutput(ptyId, output_data)
  Runtime->>Runtime: detectAgentStatusFromTitle(output_data)
  Runtime-->>Main: emit('pty:data', output_data)
  Main-->>Preload: webContents.send('pty:data', output_data)
  Preload-->>UI: terminal.write(output_data)
```

- `OrcaRuntimeService` analyzes terminal output streams to detect agent status by looking for known terminal title patterns and OSC sequences.
- Supports local and remote PTYs through provider abstractions.

Sources:
[src/renderer/src/components/terminal-pane/TerminalPane.tsx:7](), [src/preload/index.ts:116](), [src/main/ipc/pty.ts:37](), [src/main/runtime/orca-runtime.ts:35]()

---

## Specialized Components

### Agent Activity Tracking & Vault
- Detects AI agent status from terminal title changes and OSC data, tracking states like working, idle, or stale [src/main/runtime/orca-runtime.ts:35]().
- **AI Vault**: Scans and parses agent session history across providers, extracting transcripts and metadata for activity dashboards [src/renderer/src/i18n/en-runtime-required.json:27-56]().

Sources:
[src/main/runtime/orca-runtime.ts:35](), [src/renderer/src/i18n/en-runtime-required.json:27-56]()

### Automation Service & Orchestration
- Provides headless orchestration for scheduled and trigger-based automation tasks within workspaces [src/main/runtime/orca-runtime.ts:16-18]().
- Manages dispatching multi-agent directed acyclic graphs (DAGs) of tasks.

Sources:
[src/main/runtime/orca-runtime.ts:16-18]()