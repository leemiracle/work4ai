<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 5 Web Frontend · fetched 2026-11-12 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/resources.ts
- apps/web/src/components/settings/panels/developer/index.vue
- apps/web/src/main.ts
- apps/web/src/types/components.d.ts

</details>



## Purpose and Scope

This page documents the web frontend architecture located in `apps/web`, built as a Single Page Application using Vue 3, Vite, Pinia, and Vue Flow. It serves as the primary user interface for Toonflow, communicating with the Express/Bun backend service [apps/web/src/main.ts:29-35]() and providing an infinite canvas workspace, agent conversation panels, workspace file management, and application settings.

For details on startup sequence and app shell, see [Bootstrap, Routing & App Shell](#5.1).
For details on the canvas workspace, see [Infinite Canvas Workspace](#5.2).
For details on the agent chat UI, see [Agent Conversation UI](#5.3).
For details on settings panels, see [Settings UI](#5.4).

Sources: [apps/web/src/main.ts:1-45](), [apps/web/src/router/index.ts:1-29]()

---

## Architecture & Component Map

The frontend application initializes through `apps/web/src/main.ts`, which performs desktop environment detection, WebView2 capability checks [apps/web/src/main.ts:22-24](), Pinia state store setup with persisted settings [apps/web/src/main.ts:41](), and Vue Router initialization [apps/web/src/router/index.ts:1-29]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Main["main.ts<br/>(apps/web/src/main.ts)"]
        Router["router/index.ts<br/>(apps/web/src/router/index.ts)"]
        App["App.vue<br/>(apps/web/src/App.vue)"]
        SettingsStore["settings.ts<br/>(apps/web/src/stores/settings.ts)"]
        HelloStore["hello.ts<br/>(apps/web/src/stores/hello.ts)"]
        WorkspacePage["workspace/index.vue<br/>(apps/web/src/pages/workspace/index.vue)"]
        DeveloperPanel["developer/index.vue<br/>(apps/web/src/components/settings/panels/developer/index.vue)"]
    end

    Main -->|"createApp(App)"| App
    Main -->|"app.use(router)"| Router
    Main -->|"loadSettings()"| SettingsStore
    Router -->|"route:/workspace"| WorkspacePage
    HelloStore -->|"manages"| SettingsStore
    App -->|"renders"| DeveloperPanel
```

Sources: [apps/web/src/main.ts:1-78](), [apps/web/src/router/index.ts:1-29](), [apps/web/src/stores/hello.ts:1-30]()

---

## 5.1. Bootstrap, Routing & App Shell

The application bootstrap sequence (`apps/web/src/main.ts`) detects whether the UI is running inside the Electrobun desktop wrapper or a standard web browser, validates Microsoft Edge WebView2 runtime capabilities on Windows [apps/web/src/main.ts:22-24](), initializes Pinia state management with persisted storage [apps/web/src/main.ts:41](), and notifies the backend when ready via `/api/desktop/ready` [apps/web/src/main.ts:27-35](). 

The Vue Router (`apps/web/src/router/index.ts`) manages navigation between the onboarding greeting flow (`/hello`), the home dashboard (`/home`), and the primary canvas workspace (`/workspace`) [apps/web/src/router/index.ts:6-27](). The `hello` store tracks initial setup completion and ensures model configurations are present before allowing entry [apps/web/src/stores/hello.ts:5-30]().

For details, see [Bootstrap, Routing & App Shell](#5.1).

Sources: [apps/web/src/main.ts:1-78](), [apps/web/src/router/index.ts:1-29](), [apps/web/src/stores/hello.ts:1-30]()

---

## 5.2. Infinite Canvas Workspace

The infinite canvas workspace (`/workspace`) is powered by Vue Flow, offering an interactive surface for visual node-based video, image, and text generation. It orchestrates canvas hosting, autosaving, serialization, undo/redo history tracking, menus, shortcuts, and canvas tool integrations.

The workspace file management library (`apps/web/src/lib/workspaceFiles.ts`) facilitates reading, writing, binary streaming, and snapshot management for project files over `/api/workspaces/files` [apps/web/src/lib/workspaceFiles.ts:8-114]().

For details, see [Infinite Canvas Workspace](#5.2).

Sources: [apps/web/src/router/index.ts:20-26](), [apps/web/src/lib/workspaceFiles.ts:1-149]()

---

## 5.3. Agent Conversation UI

The agent conversation component suite (`apps/web/src/components/agent/`) provides an interactive chat interface featuring an `xSender` markdown editor [apps/web/src/components/messageMarkdown.vue:1-61](), virtualized message lists, reply stream parsing, tool execution displays, attachment handling, and a context-aware mention system [apps/web/src/types/components.d.ts:15-111](). Markdown rendering uses `vue-stream-markdown` with customized image resolvers (`apps/web/src/components/markdownImage.vue`) that safely fetch and render workspace assets [apps/web/src/components/markdownImage.vue:1-44]().

For details, see [Agent Conversation UI](#5.3).

Sources: [apps/web/src/types/components.d.ts:12-111](), [apps/web/src/components/messageMarkdown.vue:1-61](), [apps/web/src/components/markdownImage.vue:1-44]()

---

## 5.4. Settings UI

The settings dialog system (`apps/web/src/components/settings/`) organizes configuration into multiple specialized panels [apps/web/src/types/components.d.ts:14-110](). These include language and media model providers, account and recharge management, plugin market exploration, about/update information, and advanced developer tools [apps/web/src/components/settings/panels/developer/index.vue:1-120]().

The developer panel (`apps/web/src/components/settings/panels/developer/index.vue`) provides tools for inspecting `localStorage` state [apps/web/src/components/settings/panels/developer/index.vue:73-109](), manually installing plugins [apps/web/src/components/settings/panels/developer/index.vue:52-72](), toggling DevTools [apps/web/src/components/settings/panels/developer/index.vue:4-11](), resetting the welcome guide [apps/web/src/components/settings/panels/developer/index.vue:13-19](), and editing agent system prompts [apps/web/src/components/settings/panels/developer/index.vue:34-40]().

For details, see [Settings UI](#5.4).

Sources: [apps/web/src/types/components.d.ts:12-111](), [apps/web/src/components/settings/panels/developer/index.vue:1-121]()

---

