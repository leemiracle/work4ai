<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 6 Web Console (Frontend) · fetched 2026-11-19 -->

# Web Console (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/package-lock.json](console/package-lock.json)
- [console/package.json](console/package.json)
- [console/src/api/config.ts](console/src/api/config.ts)
- [console/src/api/modules/harness.test.ts](console/src/api/modules/harness.test.ts)
- [console/src/components/AgentSelector/AgentSelector.test.tsx](console/src/components/AgentSelector/AgentSelector.test.tsx)
- [console/src/components/AgentSelector/index.module.less](console/src/components/AgentSelector/index.module.less)
- [console/src/components/AgentSelector/index.tsx](console/src/components/AgentSelector/index.tsx)
- [console/src/components/AgentSelector/useAgentLongPress.ts](console/src/components/AgentSelector/useAgentLongPress.ts)
- [console/src/components/AgentStatusIndicator/AgentStatusIndicator.test.tsx](console/src/components/AgentStatusIndicator/AgentStatusIndicator.test.tsx)
- [console/src/components/AgentStatusIndicator/index.tsx](console/src/components/AgentStatusIndicator/index.tsx)
- [console/src/layouts/Header.tsx](console/src/layouts/Header.tsx)
- [console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx](console/src/layouts/MainLayout/MainLayout.accessibility.test.tsx)
- [console/src/layouts/MainLayout/MainLayout.settings.test.tsx](console/src/layouts/MainLayout/MainLayout.settings.test.tsx)
- [console/src/layouts/MainLayout/index.tsx](console/src/layouts/MainLayout/index.tsx)
- [console/src/layouts/Sidebar.tsx](console/src/layouts/Sidebar.tsx)
- [console/src/layouts/constants.ts](console/src/layouts/constants.ts)
- [console/src/layouts/index.module.less](console/src/layouts/index.module.less)
- [console/src/layouts/registry/capabilities.test.ts](console/src/layouts/registry/capabilities.test.ts)
- [console/src/layouts/registry/capabilities.ts](console/src/layouts/registry/capabilities.ts)
- [console/src/main.tsx](console/src/main.tsx)
- [console/src/pages/Chat/OptionsPanel/defaultConfig.ts](console/src/pages/Chat/OptionsPanel/defaultConfig.ts)
- [console/src/pages/Settings/Models/useProviders.ts](console/src/pages/Settings/Models/useProviders.ts)
- [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx](console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx)
- [console/src/pages/SettingsCenter/index.module.less](console/src/pages/SettingsCenter/index.module.less)
- [console/src/pages/SettingsCenter/index.module.test.ts](console/src/pages/SettingsCenter/index.module.test.ts)
- [console/src/pages/SettingsCenter/index.test.tsx](console/src/pages/SettingsCenter/index.test.tsx)
- [console/src/pages/SettingsCenter/index.tsx](console/src/pages/SettingsCenter/index.tsx)
- [console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts](console/src/pages/SettingsCenter/usePluginSettingsNavigation.ts)
- [console/src/pages/SettingsCenter/useSidebarEntryGroups.ts](console/src/pages/SettingsCenter/useSidebarEntryGroups.ts)
- [console/src/plugins/hostExternals.ts](console/src/plugins/hostExternals.ts)
- [console/vite.config.ts](console/vite.config.ts)
- [website/src/pages/Home/components/QuickStart.tsx](website/src/pages/Home/components/QuickStart.tsx)

</details>



## Purpose and Scope

The Web Console is QwenPaw’s React Single Page Application (SPA) serving as the operator dashboard and desktop control interface. This page provides a high-level overview of the console's application shell, routing and authentication boundaries, build setup, and major page areas. Detailed implementation specifics for individual subsystems are covered in the designated child pages. [console/package.json:25-76](), [console/src/ConsoleApp.tsx:1-13]()

Sources: `console/package.json:25-76`, `console/src/ConsoleApp.tsx:1-13`

---

## System Overview

The console is built with React and React Router, orchestrated via Vite. Its UI component architecture combines Ant Design primitives with custom layout controllers. Application-wide states—such as theme contexts, plugin registries, user permissions, and internationalization—are injected at the root shell level [console/src/ConsoleApp.tsx:1-13](), [console/src/layouts/MainLayout/index.tsx:32-173]().

The `MainLayout` component acts as the primary layout coordinator, assembling the collapsible navigation sidebar, top header, status pollers, and routed content regions [console/src/layouts/MainLayout/index.tsx:32-173](), [console/src/layouts/Sidebar.tsx:123-126]().

**Diagram: Application Shell to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Console Application Shell"]
        B["Layout Coordinator"]
        C["Sidebar Navigation"]
    end
    subgraph "Code Entity Space"
        D["ConsoleApp.tsx:1-13"]
        E["MainLayout/index.tsx:32-173"]
        F["Sidebar.tsx:123-126"]
    end
    A --> D
    D --> E
    E --> F
```

Sources: `console/src/ConsoleApp.tsx:1-13`, `console/src/layouts/MainLayout/index.tsx:32-173`, `console/src/layouts/Sidebar.tsx:123-126`

---

## Core Layout & Routing

`MainLayout` renders the primary navigational framework, evaluating the active route against the registry using `useRoutes()` and `pickSelectedKey()` [console/src/layouts/MainLayout/index.tsx:47-84](). The sidebar navigation filters menu definitions using agent capabilities and extension hooks [console/src/layouts/Sidebar.tsx:64-75](), [console/src/layouts/registry/capabilities.ts:62-82]().

The settings center subsystem utilizes dedicated navigation handlers to maintain context across plugins and search targets [console/src/pages/SettingsCenter/index.tsx:1-85](), [console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx:8-25](). For deep architectural details on plugin route integration, refer to [Plugin System & App Center](#6.4).

**Diagram: Settings and Navigation Capabilities to Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        G["Settings Center & Search"]
        H["Agent Capability Filtering"]
    end
    subgraph "Code Entity Space"
        I["SettingsCenter/index.tsx:1-115"]
        J["SettingsSearchNavigation.tsx:8-25"]
        K["layouts/registry/capabilities.ts:62-82"]
    end
    G --> I
    I --> J
    H --> K
```

Sources: `console/src/layouts/MainLayout/index.tsx:47-84`, `console/src/layouts/Sidebar.tsx:64-75`, `console/src/layouts/registry/capabilities.ts:62-82`, `console/src/pages/SettingsCenter/index.tsx:1-115`, `console/src/pages/SettingsCenter/SettingsSearchNavigation.tsx:8-25`

---

## API & Authentication

The frontend communicates with the FastAPI backend through centralized request wrappers [console/src/pages/SettingsCenter/index.tsx:42-42]() and modular API bindings [console/src/layouts/Sidebar.tsx:44-45](). Session tokens and authentication states are managed via helper utilities (`getApiToken`, `clearAuthToken`) [console/src/layouts/Sidebar.tsx:43-43](). Additionally, background polling services run continuously within `MainLayout` to synchronize agent statuses and notifications [console/src/layouts/MainLayout/index.tsx:129-133]().

Sources: `console/src/pages/SettingsCenter/index.tsx:42-42`, `console/src/layouts/Sidebar.tsx:43-45`, `console/src/layouts/MainLayout/index.tsx:129-133`

---

## Major Page Areas

The console interface is partitioned into several distinct functional areas, accessible via the sidebar and dynamic route registries [console/src/layouts/Sidebar.tsx:64-72](), [console/src/layouts/MainLayout/index.tsx:148-172]():

| Page Area | Scope & Purpose | Details Link |
|---|---|---|
| **Chat Interface** | Real-time messaging, session management, and assistant interactions. | [Chat Interface](#6.1) |
| **Agent Pages** | Workspace configurations, skills management, tools, and checkpoints. | [Agent Pages (Workspace, Skills, Tools, Config)](#6.2) |
| **Settings & Control Pages** | Global configuration, security settings, cron jobs, and diagnostics. | [Settings & Control Pages](#6.3) |
| **Plugin System & App Center** | Extension management, marketplace, and the windowed Desktop OS shell. | [Plugin System & App Center](#6.4) |

Sources: `console/src/layouts/Sidebar.tsx:64-72`, `console/src/layouts/MainLayout/index.tsx:148-172`

---

## Build Tooling & Development

Build processes, linting, and development servers are managed through Vite and configured via `console/package.json` [console/package.json:6-23]() and `console/vite.config.ts`. The build pipeline supports standard web deployments as well as bundled Tauri desktop targets.

Sources: `console/package.json:6-23`, `console/vite.config.ts:1-95`

---

## Child Pages

- [Chat Interface](#6.1) — Chat page, session API, message lifecycle, multimodal handling, and slash commands.
- [Agent Pages (Workspace, Skills, Tools, Config)](#6.2) — Agent-scoped workspace and configuration experiences.
- [Settings & Control Pages](#6.3) — Global settings and operational control pages.
- [Plugin System & App Center](#6.4) — Plugin architecture, App Center, and Desktop OS shell.
- [Internationalization & Locales](#6.5) — Console localization catalogs and translation key conventions.

Sources: `console/src/layouts/MainLayout/index.tsx:43-50`, `console/src/ConsoleApp.tsx:1-13`

---

