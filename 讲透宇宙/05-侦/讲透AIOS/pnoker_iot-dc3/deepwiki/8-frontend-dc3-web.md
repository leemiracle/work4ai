<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 8 Frontend (dc3-web) · fetched 2026-11-16 -->

# Frontend (dc3-web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-web/Dockerfile](dc3-web/Dockerfile)
- [dc3-web/Makefile](dc3-web/Makefile)
- [dc3-web/README.md](dc3-web/README.md)
- [dc3-web/eslint.config.mjs](dc3-web/eslint.config.mjs)
- [dc3-web/index.html](dc3-web/index.html)
- [dc3-web/package.json](dc3-web/package.json)
- [dc3-web/playwright.config.ts](dc3-web/playwright.config.ts)
- [dc3-web/pnpm-lock.yaml](dc3-web/pnpm-lock.yaml)
- [dc3-web/pnpm-workspace.yaml](dc3-web/pnpm-workspace.yaml)
- [dc3-web/src/App.vue](dc3-web/src/App.vue)
- [dc3-web/src/components/layout/Layout.vue](dc3-web/src/components/layout/Layout.vue)
- [dc3-web/src/config/plugins/element/element.ts](dc3-web/src/config/plugins/element/element.ts)
- [dc3-web/src/config/plugins/index.ts](dc3-web/src/config/plugins/index.ts)
- [dc3-web/src/config/types/agentic.ts](dc3-web/src/config/types/agentic.ts)
- [dc3-web/src/main.ts](dc3-web/src/main.ts)
- [dc3-web/src/mock/db.ts](dc3-web/src/mock/db.ts)
- [dc3-web/src/mock/fetch.ts](dc3-web/src/mock/fetch.ts)
- [dc3-web/src/mock/handlers/agentic.ts](dc3-web/src/mock/handlers/agentic.ts)
- [dc3-web/src/mock/handlers/dashboard.ts](dc3-web/src/mock/handlers/dashboard.ts)
- [dc3-web/src/mock/index.ts](dc3-web/src/mock/index.ts)
- [dc3-web/src/mock/seed/auth.ts](dc3-web/src/mock/seed/auth.ts)
- [dc3-web/src/mock/seed/dashboard.ts](dc3-web/src/mock/seed/dashboard.ts)
- [dc3-web/src/mock/seed/entities.ts](dc3-web/src/mock/seed/entities.ts)
- [dc3-web/src/mock/seed/manager.ts](dc3-web/src/mock/seed/manager.ts)
- [dc3-web/src/mock/seed/menuTree.ts](dc3-web/src/mock/seed/menuTree.ts)
- [dc3-web/src/views/login/Login.vue](dc3-web/src/views/login/Login.vue)
- [dc3-web/tests/component/layout.test.ts](dc3-web/tests/component/layout.test.ts)
- [dc3-web/tests/e2e/specs/responsive.spec.ts](dc3-web/tests/e2e/specs/responsive.spec.ts)
- [dc3-web/tests/guardrails/ai-guardrails.test.ts](dc3-web/tests/guardrails/ai-guardrails.test.ts)
- [dc3-web/tests/guardrails/breakpoint-contract.test.ts](dc3-web/tests/guardrails/breakpoint-contract.test.ts)
- [dc3-web/tests/unit/mock-adapter.test.ts](dc3-web/tests/unit/mock-adapter.test.ts)
- [dc3-web/vite.config.ts](dc3-web/vite.config.ts)
- [dc3/dependencies/nginx/certs/dc3.site/fullchain.cer](dc3/dependencies/nginx/certs/dc3.site/fullchain.cer)

</details>



The `dc3-web` module is a modern Single Page Application (SPA) built with **Vue 3**, **TypeScript**, and **Element Plus** [dc3-web/package.json:6-6](). It serves as the primary administrative console for the IoT-DC3 platform, providing interfaces for device management, driver configuration, data visualization, and AI-assisted operations.

The application is designed with a "three-terminal" responsive strategy, ensuring a consistent and functional experience across mobile, tablet, and desktop viewports [dc3-web/src/components/layout/Layout.vue:22-23]().

### Core Technology Stack

The frontend utilizes a robust ecosystem of tools to manage state, routing, and internationalization:

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | `Vue 3.5` | Component-based UI development using the Composition API [dc3-web/package.json:66-66](). |
| **Build Tool** | `Vite 8.1` | Fast HMR and optimized production bundling [dc3-web/package.json:93-93](). |
| **State Management** | `Pinia 4.0` | Centralized store for auth, menus, and AI sessions [dc3-web/package.json:65-65](). |
| **UI Library** | `Element Plus` | Enterprise-grade component library [dc3-web/package.json:62-62](). |
| **Visualization** | `AntV G2/G6` | Data charting and relationship graphing [dc3-web/package.json:56-57](). |
| **I18n** | `vue-i18n` | Multi-language support (EN/ZH) [dc3-web/package.json:68-68](). |

**Sources:** [dc3-web/package.json:55-70](), [dc3-web/src/main.ts:18-25]()

---

### System Integration and Entry Point

The application initializes by setting up global stores and internationalization before mounting the router to prevent "light-mode flashes" or unauthenticated access during the initial load [dc3-web/src/main.ts:53-63]().

#### Application Bootstrapping Flow
The `bootstrap` function in `main.ts` manages the sequence of plugin installation and optional mock service activation.

```mermaid
graph TD
    Start["main.ts: bootstrap()"] --> ModeCheck{"Check import.meta.env.MODE"}
    ModeCheck -- "mode === 'mock'" --> SetupMock["setupMock(): Install Axios Adapter"]
    ModeCheck -- "mode === 'production'" --> SkipMock["Skip Mocking"]
    
    SetupMock --> PluginInstall["Install Pinia, i18n, & Plugins"]
    SkipMock --> PluginInstall
    
    PluginInstall --> AppStoreInit["useAppStore().init(): Apply Theme"]
    AppStoreInit --> RouterReady["router.isReady()"]
    RouterReady --> Mount["app.mount('#app')"]
    
    subgraph "Code Entities"
        SetupMock -.-> [dc3-web/src/mock/index.ts:46-46]
        PluginInstall -.-> [dc3-web/src/config/plugins/index.ts:1-1]
        AppStoreInit -.-> [dc3-web/src/store/modules/app.ts:1-1]
    end
```
**Sources:** [dc3-web/src/main.ts:42-64](), [dc3-web/src/mock/index.ts:46-67]()

---

### Key Modules

#### 1. Frontend Architecture
The architecture emphasizes a clean separation between the API layer (Axios), state management (Pinia), and the view layer. It includes a specialized `mock` mode that allows the entire frontend to run without a backend by intercepting network requests with a custom Axios adapter.

For details, see [Frontend Architecture](#8.1).

#### 2. UI Views and Components
The UI is organized into several functional domains:
*   **Device Management:** Drivers, Profiles, and Devices.
*   **Data Exploration:** Point value history and real-time monitoring.
*   **Settings:** RBAC (Roles, Users, Resources), Groups, Labels, and MCP (Model Context Protocol) configurations.
*   **Agentic Assistant:** A persistent AI chat interface (`AgenticAssistant.vue`) integrated into the global layout [dc3-web/src/components/layout/Layout.vue:128-128]().

For details, see [UI Views and Components](#8.2).

---

### Responsive Shell Adaptation
The application uses the `useBreakpoint` composable to adapt the shell dynamically [dc3-web/src/components/layout/Layout.vue:143-143]().

*   **Mobile (< 768px):** Navigation moves to a `nav-drawer` triggered by a hamburger menu [dc3-web/src/components/layout/Layout.vue:93-102]().
*   **Tablet (768px - 1200px):** Navigation uses a compact icon-only strip [dc3-web/src/components/layout/Layout.vue:37-37]().
*   **Desktop (> 1200px):** Full horizontal menu and visible user details [dc3-web/src/components/layout/Layout.vue:75-76]().

```mermaid
graph LR
    subgraph "Layout.vue Components"
        Header["header.header"]
        Body["div.body"]
        Assistant["agentic-assistant"]
    end

    Header --> NavMenu["nav-menu"]
    Header --> User["el-dropdown (User)"]
    
    Body --> Breadcrumb["el-breadcrumb"]
    Body --> View["router-view"]
    
    NavMenu -- "Mobile" --> Drawer["el-drawer (nav-drawer)"]
    NavMenu -- "Desktop" --> Strip["Horizontal Strip"]

    subgraph "Entity Space"
        NavMenu -.-> [dc3-web/src/components/layout/NavMenu.vue]
        Assistant -.-> [dc3-web/src/components/agentic/AgenticAssistant.vue]
        View -.-> [dc3-web/src/config/router.ts]
    end
```
**Sources:** [dc3-web/src/components/layout/Layout.vue:19-137](), [dc3-web/tests/e2e/specs/responsive.spec.ts:88-131]()

---

### Deployment and Build
The frontend is containerized using a multi-stage `Dockerfile`.
1.  **Builder Stage:** Uses `pnpm` to compile the Vue application into static assets in the `/dist` folder [dc3-web/Dockerfile:20-32]().
2.  **Runtime Stage:** Uses `Nginx` to serve the static files, with `envsubst` used at startup to inject backend API host and port variables into the Nginx configuration [dc3-web/Dockerfile:35-50]().

**Sources:** [dc3-web/Dockerfile:1-50](), [dc3-web/package.json:26-32]()

---

