<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 2 Frontend Architecture (chat2db-client) · fetched 2026-11-19 -->

# Frontend Architecture (chat2db-client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.umirc.prod.desktop.ts](chat2db-client/.umirc.prod.desktop.ts)
- [chat2db-client/.umirc.prod.ts](chat2db-client/.umirc.prod.ts)
- [chat2db-client/.umirc.ts](chat2db-client/.umirc.ts)
- [chat2db-client/package.json](chat2db-client/package.json)
- [chat2db-client/src/blocks/AppTitleBar/index.less](chat2db-client/src/blocks/AppTitleBar/index.less)
- [chat2db-client/src/blocks/AppTitleBar/index.tsx](chat2db-client/src/blocks/AppTitleBar/index.tsx)
- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/Iconfont/index.less](chat2db-client/src/components/Iconfont/index.less)
- [chat2db-client/src/components/Iconfont/index.tsx](chat2db-client/src/components/Iconfont/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/hooks/usePollRequestService.ts](chat2db-client/src/hooks/usePollRequestService.ts)
- [chat2db-client/src/layouts/GlobalLayout/index.less](chat2db-client/src/layouts/GlobalLayout/index.less)
- [chat2db-client/src/layouts/GlobalLayout/index.tsx](chat2db-client/src/layouts/GlobalLayout/index.tsx)
- [chat2db-client/src/layouts/init/init.ts](chat2db-client/src/layouts/init/init.ts)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/misc.tsx](chat2db-client/src/service/misc.tsx)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)
- [chat2db-client/src/utils/file.ts](chat2db-client/src/utils/file.ts)
- [chat2db-client/src/utils/url.ts](chat2db-client/src/utils/url.ts)
- [chat2db-client/typings.d.ts](chat2db-client/typings.d.ts)
- [chat2db-client/yarn.lock](chat2db-client/yarn.lock)

</details>



The Chat2DB frontend is a modern React application built on the **UmiJS** framework. It is designed to run in two primary modes: as a standard web application and as a cross-platform desktop application powered by **Electron**. The architecture emphasizes a modular service layer, a centralized state management system, and a flexible theming engine to support diverse database management workflows.

### High-Level Architecture

The frontend follows a layered approach, separating the UI components from the business logic and API interactions.

```mermaid
graph TD
    subgraph "View Layer (React/AntD)"
        A["MainPage (Shell)"]
        B["Workspace Module"]
        C["Dashboard Module"]
        D["Connections Module"]
    end

    subgraph "Application Logic"
        E["UmiJS Router"]
        F["Zustand/Dva Stores"]
        G["i18n Engine"]
    end

    subgraph "Service Layer"
        H["createRequest (umi-request)"]
        I["API Modules (sql, ai, connection)"]
    end

    subgraph "Environment Bridge"
        J["Web (Browser)"]
        K["Electron (Desktop Shell)"]
    end

    A --> E
    E --> B
    E --> C
    E --> D
    B & C & D --> F
    F --> I
    I --> H
    H --> J
    H --> K
    K -- "IPC Bridge" --> J
```
**Sources:** [chat2db-client/.umirc.ts:22-57](), [chat2db-client/src/pages/main/index.tsx:73-236](), [chat2db-client/src/service/base.ts:128-221]()

---

### Build System & Environment Modes

Chat2DB uses UmiJS for its build pipeline, with specific configurations for web and desktop environments.

*   **Web Mode**: Standard build targeting modern browsers. The `publicPath` and `base` are typically set to `/` [chat2db-client/.umirc.ts:19-20]().
*   **Desktop Mode**: Built with `UMI_ENV=desktop`. This mode triggers specific logic, such as using the `electronApi` for window controls and platform-specific pathing [chat2db-client/package.json:18](), [chat2db-client/src/pages/main/index.tsx:83-88]().

| Script | Purpose | Environment Variables |
| :--- | :--- | :--- |
| `npm run start:web` | Local web development | `UMI_ENV=local` |
| `npm run build:desktop` | Production desktop build | `UMI_ENV=desktop` |
| `npm run build:prod` | Production web build | `UMI_ENV=prod` |

**Sources:** [chat2db-client/package.json:11-27](), [chat2db-client/.umirc.ts:118-123]()

---

### Electron Desktop Shell
In desktop mode, the application is wrapped in an Electron shell. This provides access to native OS features like window management, file system access, and the ability to spawn the Java backend as a sidecar process. Communication between the React frontend and the Electron main process occurs via a secure IPC bridge exposed as `window.electronApi`.

For details, see [Electron Desktop Shell](#2.1).

---

### Routing, Layout & Navigation
The application uses UmiJS's conventional and configuration-based routing. The `GlobalLayout` acts as the entry point, while the `MainPage` serves as the primary shell containing the navigation sidebar and the dynamic content area.

*   **Main Navigation**: Includes Workspace, Dashboard, Connections, and Team [chat2db-client/src/pages/main/index.tsx:38-71]().
*   **Dynamic Loading**: Components like `Workspace` and `Dashboard` are loaded into the `layoutRight` container based on the active tab [chat2db-client/src/pages/main/index.tsx:225-234]().

For details, see [Routing, Layout & Navigation](#2.2).

---

### Theming & Internationalization
Chat2DB supports multiple themes (Light, Dark) and languages. The system uses CSS variables injected into the document head to manage colors and spacing globally.

*   **Theming**: Custom variables are defined in `.less` files and integrated with Ant Design's design tokens [chat2db-client/src/styles/global.less:1-3]().
*   **i18n**: A key-based translation system supports English, Chinese, Japanese, and Turkish [chat2db-client/src/pages/main/index.tsx:9]().
*   **Icons**: A custom `Iconfont` component manages the loading and rendering of vector icons [chat2db-client/src/components/Iconfont/index.tsx:33-62]().

For details, see [Theming & Internationalization](#2.3).

---

### Service Layer & API Client
All backend communication is centralized in the service layer. It uses `umi-request` and a factory function `createRequest` to handle:
*   **Base URL Resolution**: Automatically switches between the local Electron sidecar (port 10824) and the web server origin [chat2db-client/src/service/base.ts:46-54]().
*   **Interceptors**: Injects the `Chat2db` token into headers for authentication and handles `NEED_LOGGED_IN` error codes by redirecting to `/login` [chat2db-client/src/service/base.ts:95-126]().
*   **Error Handling**: Centralized toast notifications for API failures [chat2db-client/src/service/base.ts:193-207]().

For details, see [Service Layer & API Client](#2.4).

### System Entity Mapping

This diagram maps high-level frontend concepts to their corresponding code entities.

```mermaid
graph LR
    subgraph "Logical Concept"
        LC1["API Request Pipeline"]
        LC2["Navigation State"]
        LC3["App Settings"]
        LC4["UI Theme"]
    end

    subgraph "Code Entity"
        CE1["createRequest() in base.ts"]
        CE2["useMainStore in main.ts"]
        CE3["useSettingStore in setting.ts"]
        CE4["GlobalLayout & global.less"]
    end

    LC1 <--> CE1
    LC2 <--> CE2
    LC3 <--> CE3
    LC4 <--> CE4
```
**Sources:** [chat2db-client/src/service/base.ts:128](), [chat2db-client/src/pages/main/store/main.ts](), [chat2db-client/src/store/setting.ts](), [chat2db-client/src/styles/global.less:1-3]()

---

