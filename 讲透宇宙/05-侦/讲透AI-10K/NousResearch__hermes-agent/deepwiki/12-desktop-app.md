<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 12 Desktop App · fetched 2026-11-19 -->

# Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [apps/bootstrap-installer/package.json](apps/bootstrap-installer/package.json)
- [apps/desktop/e2e/legacy-desktop-history.spec.ts](apps/desktop/e2e/legacy-desktop-history.spec.ts)
- [apps/desktop/electron/main.ts](apps/desktop/electron/main.ts)
- [apps/desktop/electron/preload.ts](apps/desktop/electron/preload.ts)
- [apps/desktop/electron/profile-session-routing.test.ts](apps/desktop/electron/profile-session-routing.test.ts)
- [apps/desktop/electron/profile-session-routing.ts](apps/desktop/electron/profile-session-routing.ts)
- [apps/desktop/electron/ssh-shared-profile-backend.test.ts](apps/desktop/electron/ssh-shared-profile-backend.test.ts)
- [apps/desktop/electron/ssh-shared-profile-backend.ts](apps/desktop/electron/ssh-shared-profile-backend.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/app/chat/sidebar/profile-scope.test.ts](apps/desktop/src/app/chat/sidebar/profile-scope.test.ts)
- [apps/desktop/src/app/chat/sidebar/profile-scope.ts](apps/desktop/src/app/chat/sidebar/profile-scope.ts)
- [apps/desktop/src/global.d.ts](apps/desktop/src/global.d.ts)
- [apps/desktop/src/i18n/ar.ts](apps/desktop/src/i18n/ar.ts)
- [apps/desktop/src/i18n/de.ts](apps/desktop/src/i18n/de.ts)
- [apps/desktop/src/i18n/en.ts](apps/desktop/src/i18n/en.ts)
- [apps/desktop/src/i18n/es.ts](apps/desktop/src/i18n/es.ts)
- [apps/desktop/src/i18n/fr.ts](apps/desktop/src/i18n/fr.ts)
- [apps/desktop/src/i18n/ja.ts](apps/desktop/src/i18n/ja.ts)
- [apps/desktop/src/i18n/ru.ts](apps/desktop/src/i18n/ru.ts)
- [apps/desktop/src/i18n/types.ts](apps/desktop/src/i18n/types.ts)
- [apps/desktop/src/i18n/zh-hant.ts](apps/desktop/src/i18n/zh-hant.ts)
- [apps/desktop/src/i18n/zh.ts](apps/desktop/src/i18n/zh.ts)
- [apps/shared/package.json](apps/shared/package.json)
- [apps/shared/src/index.ts](apps/shared/src/index.ts)
- [apps/shared/src/skill-scaffold.test.ts](apps/shared/src/skill-scaffold.test.ts)
- [apps/shared/src/skill-scaffold.ts](apps/shared/src/skill-scaffold.ts)
- [locales/_keys.desktop.json](locales/_keys.desktop.json)
- [package.json](package.json)
- [scripts/whatsapp-bridge/package-lock.json](scripts/whatsapp-bridge/package-lock.json)
- [scripts/whatsapp-bridge/package.json](scripts/whatsapp-bridge/package.json)
- [tests-js/package.json](tests-js/package.json)
- [tests/hermes_cli/test_whatsapp_setup_ordering.py](tests/hermes_cli/test_whatsapp_setup_ordering.py)
- [ui-tui/package.json](ui-tui/package.json)
- [ui-tui/packages/hermes-ink/ambient.d.ts](ui-tui/packages/hermes-ink/ambient.d.ts)
- [ui-tui/packages/hermes-ink/index.js](ui-tui/packages/hermes-ink/index.js)
- [ui-tui/packages/hermes-ink/package.json](ui-tui/packages/hermes-ink/package.json)
- [web/package.json](web/package.json)
- [website/.npmrc](website/.npmrc)
- [website/docusaurus.config.ts](website/docusaurus.config.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)

</details>



## Purpose and scope

Hermes Desktop is an Electron application with a renderer-facing API exposed as `window.hermesDesktop`. This parent page outlines how the desktop UI, Electron shell, gateway connections, profile management, and bootstrap installer fit together; it links to child pages for implementation details. [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-108]()

Sources: [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-108]()

## System Architecture

The Electron main process coordinates native application and backend concerns, while the renderer uses the preload bridge to request desktop capabilities. The bridge exposes connection and gateway URL methods, profile routes, and window-management APIs. [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-108]()

### Process Model and Responsibilities

| Component | High-level responsibility | Code pointers |
|---|---|---|
| Electron main process | Starts and coordinates desktop-side backend and connection operations; imports gateway, connection, and bootstrap-related modules. | [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/main.ts:139-190]() |
| Preload bridge | Exposes a constrained `window.hermesDesktop` API backed by Electron IPC. | [apps/desktop/electron/preload.ts:32-70]() |
| Renderer | Calls the desktop bridge for connection resolution, profile routes, and window operations. | [apps/desktop/src/global.d.ts:34-108]() |

Sources: [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/main.ts:139-190](), [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-108]()

### Desktop Architecture: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Desktop shell"
        Main["apps/desktop/electron/main.ts"]
        Gateway["apps/desktop/electron/local-gateway.ts"]
    end
    subgraph "Renderer boundary"
        Preload["apps/desktop/electron/preload.ts"]
        API["window.hermesDesktop"]
        Types["apps/desktop/src/global.d.ts"]
    end
    Main -->|"imports gateway helpers"| Gateway
    Preload -->|"exposes IPC methods"| API
    API -->|"typed renderer contract"| Types
```

Sources: [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-51]()

## Gateway Connections and Profiles

The renderer can resolve a connection by profile using `getConnection`, or use registry-scoped methods such as `getConnectionFor` and `getGatewayWsUrlFor`. The type contract also describes routes across registered connections and supports opening app or session windows with an explicit `connectionId` or `profile`. [apps/desktop/electron/preload.ts:53-70](), [apps/desktop/src/global.d.ts:36-75](), [apps/desktop/src/global.d.ts:95-108]()

The main process imports connection configuration and routing helpers, including `resolveProfileBackendRoute`, `resolveProfileApiRequest`, and `connectionScopeKey`. These establish the code-level boundary for profile-aware backend routing; connection types and lifecycle details belong in the child page. [apps/desktop/electron/main.ts:147-181]()

Sources: [apps/desktop/electron/preload.ts:53-70](), [apps/desktop/src/global.d.ts:36-75](), [apps/desktop/src/global.d.ts:95-108](), [apps/desktop/electron/main.ts:147-181]()

### Profile-to-Gateway Flow: Natural Language to Code Entities

```mermaid
sequenceDiagram
    participant UI as "Desktop renderer"
    participant Bridge as "window.hermesDesktop"
    participant Main as "apps/desktop/electron/main.ts"
    participant Route as "resolveProfileBackendRoute"

    UI->>Bridge: "getConnectionFor(connectionId, profile)"
    Bridge->>Main: "hermes:connection:for"
    Main->>Route: "resolve profile route"
    UI->>Bridge: "getGatewayWsUrlFor(connectionId, profile)"
    Bridge->>Main: "hermes:gateway:ws-url-for"
    Main-->>UI: "GatewayWsUrlResult"
```

Sources: [apps/desktop/electron/preload.ts:56-63](), [apps/desktop/src/global.d.ts:36-51](), [apps/desktop/electron/main.ts:147-181]()

## Core Functional Areas

### 1. Electron Shell and Gateway Connection

The Electron main process imports local-gateway helpers and connection-routing utilities. The preload bridge exposes connection resolution and gateway WebSocket URL operations to the renderer through IPC. For the main process, connection registry, gateway probes, OAuth handling, updater, and plugin SDK details, see [Electron Shell and Gateway Connection](#12.1). [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/main.ts:147-181](), [apps/desktop/electron/preload.ts:53-67]()

Sources: [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/main.ts:147-181](), [apps/desktop/electron/preload.ts:53-67]()

### 2. Desktop UI Components and Profile Management

The renderer-facing contract includes profile-aware connection methods and APIs for opening windows on a specified profile or connection. Desktop translations are typed through `Translations`; the locale type lists bundled locales and allows runtime locale identifiers. For React components, profile-switching workflows, and settings UI, see [Desktop UI Components](#12.2). [apps/desktop/src/global.d.ts:36-51](), [apps/desktop/src/global.d.ts:95-108](), [apps/desktop/src/i18n/types.ts:39-46]()

Sources: [apps/desktop/src/global.d.ts:36-51](), [apps/desktop/src/global.d.ts:95-108](), [apps/desktop/src/i18n/types.ts:39-46]()

### 3. HUD, Panes, and Window Management

The desktop bridge includes APIs for opening session, app, and browser windows, relaying messages between windows, and controlling a pet overlay. For the HUD shell, overlays, pane layout, and broader windowing design, see [HUD, Panes, and Window Management](#12.3). [apps/desktop/electron/preload.ts:68-85](), [apps/desktop/electron/preload.ts:107-120](), [apps/desktop/src/global.d.ts:95-121]()

Sources: [apps/desktop/electron/preload.ts:68-85](), [apps/desktop/electron/preload.ts:107-120](), [apps/desktop/src/global.d.ts:95-121]()

## Bootstrap Installer

The bootstrap and installation subsystems cover initializing the desktop application environment, bootstrapping native binaries, and validating system dependencies. The Electron main process integrates bootstrap modules such as `runBootstrap` and `bootstrapSnapshot` during startup routines [apps/desktop/electron/main.ts:103-112](). For complete details on the Tauri-based installer bootstrap and setup sequences, see the relevant deployment and packaging references.

Sources: [apps/desktop/electron/main.ts:103-112]()

## Further reading

- [Electron Shell and Gateway Connection](#12.1) — Electron main process, gateway connections, IPC, updater, and plugin integration.
- [Desktop UI Components](#12.2) — React frontend, profile workflows, chat, and settings.
- [HUD, Panes, and Window Management](#12.3) — Overlays, panes, and desktop window surfaces.

Sources: [apps/desktop/electron/main.ts:1-9](), [apps/desktop/electron/preload.ts:32-70](), [apps/desktop/src/global.d.ts:34-108]()

---

