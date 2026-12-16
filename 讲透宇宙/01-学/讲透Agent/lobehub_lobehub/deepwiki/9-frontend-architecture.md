<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 9 Frontend Architecture · fetched 2026-11-13 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.stylelintignore](.stylelintignore)
- [apps/desktop/src/overlay/entry.tsx](apps/desktop/src/overlay/entry.tsx)
- [packages/python-interpreter/src/__tests__/interpreter.test.ts](packages/python-interpreter/src/__tests__/interpreter.test.ts)
- [packages/python-interpreter/src/__tests__/worker.test.ts](packages/python-interpreter/src/__tests__/worker.test.ts)
- [packages/python-interpreter/src/index.ts](packages/python-interpreter/src/index.ts)
- [packages/python-interpreter/src/interpreter.ts](packages/python-interpreter/src/interpreter.ts)
- [packages/python-interpreter/src/types.ts](packages/python-interpreter/src/types.ts)
- [packages/python-interpreter/src/worker.ts](packages/python-interpreter/src/worker.ts)
- [packages/python-interpreter/vitest.config.mts](packages/python-interpreter/vitest.config.mts)
- [plugins/vite/stylexDevCss.test.ts](plugins/vite/stylexDevCss.test.ts)
- [plugins/vite/vercelSkewProtection.ts](plugins/vite/vercelSkewProtection.ts)
- [public/_dangerous_local_dev_proxy.html](public/_dangerous_local_dev_proxy.html)
- [scripts/copySpaBuild.test.ts](scripts/copySpaBuild.test.ts)
- [scripts/copySpaBuildCore.ts](scripts/copySpaBuildCore.ts)
- [src/components/BootErrorBoundary/index.test.tsx](src/components/BootErrorBoundary/index.test.tsx)
- [src/components/BootErrorBoundary/index.tsx](src/components/BootErrorBoundary/index.tsx)
- [src/components/DebugNode.tsx](src/components/DebugNode.tsx)
- [src/components/Error/index.tsx](src/components/Error/index.tsx)
- [src/const/appVersion.ts](src/const/appVersion.ts)
- [src/features/AgentGoals/types.ts](src/features/AgentGoals/types.ts)
- [src/features/AgentMockDevtools/index.tsx](src/features/AgentMockDevtools/index.tsx)
- [src/features/Conversation/WorkingSidebar/OverviewSlot.tsx](src/features/Conversation/WorkingSidebar/OverviewSlot.tsx)
- [src/features/HomeSidebar/Body/CustomizeSidebarModal.test.ts](src/features/HomeSidebar/Body/CustomizeSidebarModal.test.ts)
- [src/features/HomeSidebar/Body/CustomizeSidebarModal.tsx](src/features/HomeSidebar/Body/CustomizeSidebarModal.tsx)
- [src/features/Settings/about/features/appVersion.test.ts](src/features/Settings/about/features/appVersion.test.ts)
- [src/features/Settings/about/features/appVersion.ts](src/features/Settings/about/features/appVersion.ts)
- [src/features/SkillStore/index.tsx](src/features/SkillStore/index.tsx)
- [src/hooks/useNavLayout.test.tsx](src/hooks/useNavLayout.test.tsx)
- [src/hooks/useNavLayout.ts](src/hooks/useNavLayout.ts)
- [src/initialize.test.ts](src/initialize.test.ts)
- [src/initialize.ts](src/initialize.ts)
- [src/layout/GlobalProvider/FaviconProvider.tsx](src/layout/GlobalProvider/FaviconProvider.tsx)
- [src/layout/SPAGlobalProvider/index.test.tsx](src/layout/SPAGlobalProvider/index.test.tsx)
- [src/layout/SPAGlobalProvider/index.tsx](src/layout/SPAGlobalProvider/index.tsx)
- [src/routes/(main)/agent/_layout/index.test.tsx](src/routes/(main)/agent/_layout/index.test.tsx)
- [src/routes/(main)/agent/_layout/index.tsx](src/routes/(main)/agent/_layout/index.tsx)
- [src/routes/(main)/agent/features/Conversation/Header/WorkingPanelToggle/index.tsx](src/routes/(main)/agent/features/Conversation/Header/WorkingPanelToggle/index.tsx)
- [src/routes/(main)/community/_layout/index.tsx](src/routes/(main)/community/_layout/index.tsx)
- [src/routes/(main)/group/_layout/index.tsx](src/routes/(main)/group/_layout/index.tsx)
- [src/spa/entry.auth.tsx](src/spa/entry.auth.tsx)
- [src/spa/entry.desktop.tsx](src/spa/entry.desktop.tsx)
- [src/spa/entry.mobile.tsx](src/spa/entry.mobile.tsx)
- [src/spa/entry.popup.tsx](src/spa/entry.popup.tsx)
- [src/spa/entry.web.tsx](src/spa/entry.web.tsx)
- [src/spa/initialize/bootstrap.ts](src/spa/initialize/bootstrap.ts)
- [src/spa/router/authRouter.config.tsx](src/spa/router/authRouter.config.tsx)
- [src/store/global/action.test.ts](src/store/global/action.test.ts)
- [src/store/global/actions/__tests__/general.test.ts](src/store/global/actions/__tests__/general.test.ts)
- [src/store/global/actions/general.ts](src/store/global/actions/general.ts)
- [src/store/global/actions/workspacePane.ts](src/store/global/actions/workspacePane.ts)
- [src/store/global/initialState.ts](src/store/global/initialState.ts)
- [src/store/global/selectors/systemStatus.test.ts](src/store/global/selectors/systemStatus.test.ts)
- [src/store/global/selectors/systemStatus.ts](src/store/global/selectors/systemStatus.ts)
- [src/utils/chunkError.ts](src/utils/chunkError.ts)
- [src/utils/router.tsx](src/utils/router.tsx)
- [tsconfig.json](tsconfig.json)
- [vitest.config.mts](vitest.config.mts)

</details>



The LobeHub frontend is a high-performance React application built primarily on the **Next.js** framework and supplemented by SPA runtimes (`[src/layout/SPAGlobalProvider/index.tsx:1-142]()`). It incorporates a modular and scalable state management system implemented with **Zustand**, a layered UI architecture leveraging both Ant Design and the custom `@lobehub/ui` library, and a comprehensive internationalization (i18n) solution. The frontend is optimized to deliver consistent experiences across web (PWA), desktop (Electron), and mobile contexts.

Sources: `[src/store/global/initialState.ts:1-220]`, `[src/store/global/selectors/systemStatus.ts:1-67]`, `[src/layout/SPAGlobalProvider/index.tsx:1-142]()`

---

## State Management with Zustand

LobeHub employs **Zustand** for frontend state management using a "slice" composition pattern. This architecture modularizes state by domain, enabling manageable development and clear boundaries:

- **Global Store**: Centralizes UI state such as system status (`SystemStatus`), panel layouts, expanded/collapsed sections (`expandSessionGroupKeys`, `collapsedTopicGroupKeysByMode`), language preferences, and workspace-specific overlays. The system status state is persisted and dynamically scoped by workspace via `routeOverlayWrites` and `readOverridableField`, allowing workspace-specific UI preferences without polluting personal mode [src/store/global/initialState.ts:145-220](), [src/store/global/selectors/systemStatus.ts:21-65]().

- **Chat Store**: Manages conversation-centric state, including active sessions, topics, message maps, thread portals, and input buffers. It supports thread creation, message replacement, and state transitions for conversation UIs [src/store/global/actions/general.ts:50-112](). 

- **Session Store** and **Agent Store**: Track active agents and sessions, their metadata, and related configurations.

- **AI Infra Store**: Maintains enabled AI model providers and runtime configurations for multi-provider support.

For details, see [State Management with Zustand](#9.1).

Sources: `[src/store/global/initialState.ts:145-220]()`, `[src/store/global/selectors/systemStatus.ts:21-65]()`, `[src/store/global/actions/general.ts:50-112]()`

---

## UI Component Library and Theming

The frontend UI leverages a hybrid component stack managed at the application root via `SPAGlobalProvider` [src/layout/SPAGlobalProvider/index.tsx:76-138]():

- **Ant Design (antd)** for mature, accessible base components and consistent interactions.

- **@lobehub/ui** as a custom component library that wraps and extends antd components with LobeHub’s branding, style system, and integration.

- **Emotion** for CSS-in-JS styling, supporting dynamic theming and scoped styles.

- **StyleRegistry** enables correct style injection for SSR in Next.js and for the Electron environment, ensuring style correctness across platforms.

The UI architecture supports layout elements such as collapsible sidebars (`showLeftPanel`, `showRightPanel`), draggable panels (agent builder, portal sidebar), multi-tab navigation (`workingSidebarTab`), and responsiveness for mobile vs desktop [src/store/global/actions/workspacePane.ts:85-173](). Panel widths and visibility toggles persist in the global system status to maintain UI continuity between sessions [src/store/global/initialState.ts:157-220]().

For details, see [UI Component Library and Theming](#9.2).

Sources: `[src/layout/SPAGlobalProvider/index.tsx:76-138]()`, `[src/store/global/actions/workspacePane.ts:85-173]`, `[src/store/global/initialState.ts:157-220]()`

---

## Localization and i18n

LobeHub supports multiple languages through a layered localization system:

- Translations are maintained in structured default locale source files under `src/locales/default/*.ts`.

- The UI uses the `react-i18next` framework, employing the `useTranslation` hook to consume localized strings reactively.

- A dedicated workflow integrates the `lobe-i18n` tool to automate translation updates and manage locale synchronization.

- Namespace files separate translations by feature domain (e.g., `common`, `error`), helping maintain clarity and scalability of language resources.

For details, see [Localization and i18n](#9.3).

Sources: `[src/components/Error/index.tsx:20-20]()`

---

## Core Frontend Feature Areas

### Chat Interface
The chat area is a central domain, featuring a session/topic sidebar, virtualized message rendering, threaded conversation support with portals, and input action bars. For details, see [Chat Interface Components](#9.4).

### Settings and Configuration UI
Settings are organized into tabs (`SettingsTabs`) defined in `src/store/global/initialState.ts`, covering LLM providers, appearance, agent system parameters, billing, and labs preferences [src/store/global/initialState.ts:65-113](). For details, see [Settings and Configuration UI](#9.5).

### Workspace and Navigation
Sidebar navigation uses `SidebarTabKey` enums (`[src/store/global/initialState.ts:8-23]()`) and workspace-aware paths (`buildWorkspaceAwarePath`), supported by hooks like `useNavLayout` (`[src/hooks/useNavLayout.ts:42-146]()`) to render top navigation items, bottom menu items, and user panels. For details, see [Agent and Plugin Marketplace](#9.6), [Progressive Web App and Desktop Shell](#9.7), [Pages and Document Editor](#9.8), and [Chat Terminal and Working Directory](#9.9).

Sources: `[src/store/global/initialState.ts:8-113]()`, `[src/hooks/useNavLayout.ts:42-146]()`

---

## Frontend Domain to Code Entity Mapping Diagrams

### 1. Frontend Store Domain Mapping

Bridging natural language elements to Zustand store keys:

```mermaid
graph TD
    A["UserLanguage"] --> A1["GlobalStore.status.language"]
    B["PanelLayouts"] --> B1["SystemStatus.leftPanelWidth"]
    B --> B2["SystemStatus.showRightPanel"]
    C["ActiveSession"] --> C1["SessionStore.activeAgentId"]
    D["NavigationTab"] --> D1["GlobalStore.status.workingSidebarTab"]
```
Sources: `[src/store/global/initialState.ts:1-220]()`, `[src/store/global/selectors/systemStatus.ts:1-67]()`

### 2. UI Layout Persistence Mapping

How UI components map to persisted UI-related system status keys:

```mermaid
graph LR
    UI1["AgentSidebar"] --> S1["SystemStatus.showLeftPanel"]
    UI1 --> S4["SystemStatus.hiddenSidebarSections"]
    UI1 --> S5["SystemStatus.expandSessionGroupKeys"]
    UI2["AgentBuilderPanel"] --> S2["SystemStatus.agentBuilderPanelWidth"]
    UI3["PortalPanel"] --> S3["SystemStatus.portalWidth"]
```
Sources: `[src/store/global/initialState.ts:145-220]()`, `[src/store/global/selectors/systemStatus.ts:1-67]()`

---

## Child Pages

For deep technical details on each aspect of the frontend architecture, refer to the following child pages:

- [State Management with Zustand](#9.1) — Zustand store slices, composition, and workspace overlay pattern.
- [UI Component Library and Theming](#9.2) — Use of antd, @lobehub/ui, emotion CSS-in-JS, and theming strategies.
- [Localization and i18n](#9.3) — Translation files, auto-translation flows, and i18n hooks.
- [Chat Interface Components](#9.4) — Chat UI widgets including threads, messages, portals.
- [Settings and Configuration UI](#9.5) — Settings pages for LLM providers, appearance, agent, and billing.
- [Agent and Plugin Marketplace](#9.6) — Marketplace UI and API layers.
- [Progressive Web App and Desktop Shell](#9.7) — PWA setup, Electron shell, IPC, and desktop integration.
- [Pages and Document Editor](#9.8) — Editor runtime, AI-assisted page agents.
- [Chat Terminal and Working Directory](#9.9) — Terminal UI, Git integration, and heterogeneous agent workflows.
- [Projects and Working Directories](#9.10) — Projects workspace and dashboard UI bindings.

Sources: `[src/store/global/initialState.ts:1-220]()`, `[src/store/global/selectors/systemStatus.ts:1-67]()`

---

