<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 1 Orca Overview · fetched 2026-11-16 -->

# Orca Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/patches/node-pty@1.1.0.patch](config/patches/node-pty@1.1.0.patch)
- [config/scripts/electron-runtime-floor.test.ts](config/scripts/electron-runtime-floor.test.ts)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/site/content/docs/mobile.mdx](docs/site/content/docs/mobile.mdx)
- [docs/site/package.json](docs/site/package.json)
- [docs/site/pnpm-lock.yaml](docs/site/pnpm-lock.yaml)
- [mobile/package.json](mobile/package.json)
- [mobile/patches/query-string@9.5.1.patch](mobile/patches/query-string@9.5.1.patch)
- [mobile/pnpm-lock.yaml](mobile/pnpm-lock.yaml)
- [mobile/pnpm-workspace.yaml](mobile/pnpm-workspace.yaml)
- [mobile/src/navigation/query-string-named-exports.test.ts](mobile/src/navigation/query-string-named-exports.test.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/main/acp/acp-session-events.test.ts](src/main/acp/acp-session-events.test.ts)
- [src/main/acp/acp-session-events.ts](src/main/acp/acp-session-events.ts)
- [src/main/browser/browser-find-frame-traversal.electron.test.ts](src/main/browser/browser-find-frame-traversal.electron.test.ts)
- [src/main/runtime/rpc/dispatcher-request-parsing.test.ts](src/main/runtime/rpc/dispatcher-request-parsing.test.ts)
- [src/main/runtime/rpc/dispatcher-request-parsing.ts](src/main/runtime/rpc/dispatcher-request-parsing.ts)
- [src/main/windows/windows-pty-job.ts](src/main/windows/windows-pty-job.ts)
- [src/main/zod-schema-compilation.test.ts](src/main/zod-schema-compilation.test.ts)
- [src/main/zod-schema-compilation.ts](src/main/zod-schema-compilation.ts)
- [src/renderer/src/components/mobile/mobile-platform-copy.ts](src/renderer/src/components/mobile/mobile-platform-copy.ts)
- [src/renderer/src/components/native-chat/NativeChatResolvedView.prompt-card-composer.test.tsx](src/renderer/src/components/native-chat/NativeChatResolvedView.prompt-card-composer.test.tsx)
- [src/renderer/src/components/native-chat/native-chat-input-clear.ts](src/renderer/src/components/native-chat/native-chat-input-clear.ts)
- [src/renderer/src/components/native-chat/native-chat-observed-send.test.ts](src/renderer/src/components/native-chat/native-chat-observed-send.test.ts)
- [src/renderer/src/components/native-chat/native-chat-observed-send.ts](src/renderer/src/components/native-chat/native-chat-observed-send.ts)
- [src/renderer/src/components/native-chat/use-native-chat-composer-interrupt.ts](src/renderer/src/components/native-chat/use-native-chat-composer-interrupt.ts)
- [src/renderer/src/components/settings/MobileSettingsPane.tsx](src/renderer/src/components/settings/MobileSettingsPane.tsx)
- [src/renderer/src/components/settings/mobile-settings-search.ts](src/renderer/src/components/settings/mobile-settings-search.ts)
- [src/shared/agent-session-context-usage-schema.test.ts](src/shared/agent-session-context-usage-schema.test.ts)
- [src/shared/agent-session-context-usage-schema.ts](src/shared/agent-session-context-usage-schema.ts)
- [src/shared/agent-session-journal-submission-schema.ts](src/shared/agent-session-journal-submission-schema.ts)

</details>



Orca is a cross-platform AI Orchestrator and IDE designed for developers to manage complex workflows across multiple git repositories and worktrees [README.md:19-21](). It provides a unified interface for running AI coding agents (such as Codex, ClaudeCode, OpenCode, or Pi) side-by-side—each within its own isolated git worktree environment—enabling comparison, merging, and seamless parallel feature development [README.md:19-21]().

The application spans multiple product surfaces, including a desktop Electron app (`package.json`) [README.md:11](), a React Native mobile companion app [src/renderer/src/components/settings/MobileSettingsPane.tsx:23-28](), and a cloud relay infrastructure. This page serves as a high-level introduction to Orca's architecture and maps out the various subsystems detailed in child pages.

---

## Core Value Proposition

- **Worktree-Native Workflow**: Orca provides a first-class experience for managing multiple parallel git worktrees without the friction of manual CLI commands [README.md:49-54]().
- **AI Orchestration**: Designed for simultaneous multi-agent workflows, Orca runs AI agents side-by-side in dedicated terminals, tracks their status, and surfaces unread activity markers [README.md:19-21](), [README.md:166-167]().
- **Multi-Surface Control**: Seamlessly connect your desktop environment to mobile companion apps and remote SSH runtimes [README.md:35-39](), [README.md:105-114]().
- **Unified Context**: Deep integration with GitHub PRs, CI checks, and source control presents a consolidated interface that reduces context switching for code review [README.md:91-96]().

Sources: [README.md:19-114](), [src/renderer/src/components/settings/MobileSettingsPane.tsx:23-28]()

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
Sources: [README.md:19-21](), [src/renderer/src/components/settings/MobileSettingsPane.tsx:18-20]()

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

Sources: [README.md:1-168](), [package.json:1-75]()

---

