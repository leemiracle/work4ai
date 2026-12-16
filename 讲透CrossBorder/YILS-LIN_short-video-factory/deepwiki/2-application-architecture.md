<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 2 Application Architecture · fetched 2026-11-17 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [package.json](package.json)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)

</details>



This document describes the overall technical architecture of the AI Short Video Factory application, focusing on the Electron framework structure, process separation model, and core technology stack integration. This page provides a high-level architectural overview that establishes the foundation for understanding the application's design patterns and component relationships.

For detailed information about specific architectural components, see [Electron Framework Setup](#2.1), [Inter-Process Communication](#2.2), and [Frontend Architecture](#2.3). For information about the AI processing systems, see [Core Systems](#3).

## Architecture Overview

The AI Short Video Factory is built as an Electron desktop application that deploys web technologies across Windows, macOS, and Linux. The architecture follows Electron's dual-process model with strict isolation between the main process (Node.js environment) and renderer process (browser environment).

### Dual-Process Architecture

```mermaid
graph TB
    subgraph MainProcess["Main Process (Node.js Context)"]
        mainTS["electron/main.ts<br/>createWindow()<br/>buildMenu()"]
        ipcTS["electron/ipc.ts<br/>initIPC()"]
        sqliteInit["electron/sqlite/index.ts<br/>initSqlite()"]
        i18nMain["electron/i18n/index.ts<br/>initI18n()"]
        ffmpegModule["electron/ffmpeg/index.ts"]
        ttsModule["electron/tts/index.ts"]
    end
    
    subgraph SecurityBoundary["Context Bridge"]
        preloadJS["electron/preload.js<br/>contextBridge.exposeInMainWorld()"]
    end
    
    subgraph RendererProcess["Renderer Process (Browser Context)"]
        indexHTML["index.html<br/>#app mount point"]
        mainTS2["src/main.ts<br/>createApp(App)"]
        appVue["src/App.vue<br/><RouterView />"]
        layoutVue["src/layout/default.vue<br/>Window controls + nav"]
        storeIndex["src/store/index.ts<br/>useAppStore()"]
        routerIndex["src/router/index.ts"]
        i18nTS["src/lib/i18n.ts<br/>i18nInitialized()"]
    end
    
    subgraph ExposedAPIs["window.* APIs"]
        windowElectron["window.electron.*<br/>Window controls"]
        windowIpcRenderer["window.ipcRenderer.*<br/>IPC invoke/on"]
        windowSqlite["window.sqlite.*<br/>DB operations"]
        windowI18n["window.i18n.*<br/>Language switching"]
    end
    
    mainTS --> ipcTS
    mainTS --> sqliteInit
    mainTS --> i18nMain
    ipcTS --> ffmpegModule
    ipcTS --> ttsModule
    
    mainTS --> preloadJS
    preloadJS --> windowElectron
    preloadJS --> windowIpcRenderer
    preloadJS --> windowSqlite
    preloadJS --> windowI18n
    
    indexHTML --> mainTS2
    mainTS2 --> appVue
    appVue --> layoutVue
    mainTS2 --> storeIndex
    mainTS2 --> routerIndex
    mainTS2 --> i18nTS
    
    layoutVue --> windowElectron
    layoutVue --> windowI18n
    storeIndex --> windowSqlite
```

**Key Architectural Components:**

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **createWindow()** | electron/main.ts:39-71 | Creates BrowserWindow with frameless UI, initializes webPreferences |
| **initIPC()** | electron/ipc.ts | Registers all IPC handlers for cross-process communication |
| **initSqlite()** | electron/sqlite | Initializes better-sqlite3 database connection |
| **preload.js** | electron/preload.js | Exposes secure APIs from main process to renderer via contextBridge |
| **createApp(App)** | src/main.ts:35-61 | Initializes Vue application with plugins (Vuetify, Router, Pinia, i18n) |
| **useAppStore()** | src/store/index.ts | Pinia store managing global state with SQLite persistence |

Sources: [electron/main.ts:39-71](), [src/main.ts:35-61](), [src/layout/default.vue:1-148](), [package.json:1-84]()

## Technology Stack

The application leverages a modern web development stack within the Electron framework, combining frontend and backend technologies to create a cohesive desktop experience.

| Layer | Technology | Purpose | Key Dependencies |
|-------|------------|---------|------------------|
| **Desktop Framework** | Electron 22.3.27 | Cross-platform desktop app wrapper | `electron`, `electron-builder` |
| **Frontend Framework** | Vue.js 3.5.17 | Reactive user interface | `vue`, `vue-router`, `@vitejs/plugin-vue` |
| **UI Components** | Vuetify 3.9.0 | Material Design component library | `vuetify`, `@mdi/font` |
| **State Management** | Pinia 3.0.3 | Application state store | `pinia`, `pinia-plugin-persistedstate` |
| **Build System** | Vite 7.0.3 | Development server and bundler | `vite`, `vite-plugin-electron` |
| **Database** | SQLite (better-sqlite3) | Local data persistence | `better-sqlite3` |
| **Video Processing** | FFmpeg | Video encoding and manipulation | `ffmpeg-static` |
| **AI Integration** | OpenAI SDK | LLM text generation | `@ai-sdk/openai`, `ai` |
| **Development** | TypeScript 5.6.2 | Type safety and tooling | `typescript`, `vue-tsc` |
| **Package Manager** | pnpm 10.12.4 | Dependency management | Configured in `engines` |

Sources: [package.json:21-59](), [package.json:60-64]()

## Application Initialization Sequence

The application follows a specific initialization order to ensure all subsystems are ready before the window becomes visible to the user.

### Startup Flow

```mermaid
sequenceDiagram
    participant AppReady as app.whenReady()
    participant MainTS as electron/main.ts
    participant SQLite as initSqlite()
    participant I18n as initI18n()
    participant IPC as initIPC()
    participant Window as createWindow()
    participant Browser as BrowserWindow
    participant Preload as preload.js
    participant HTML as index.html
    participant VueMain as src/main.ts
    participant VueApp as Vue Application
    
    AppReady->>MainTS: Application ready event
    MainTS->>SQLite: Initialize database
    SQLite-->>MainTS: Database ready
    MainTS->>I18n: Initialize i18next backend
    I18n-->>MainTS: i18n ready
    MainTS->>IPC: Register IPC handlers
    IPC-->>MainTS: IPC channels registered
    MainTS->>Window: Call createWindow()
    Window->>Browser: new BrowserWindow({...})
    Note over Browser: width: 80% screen<br/>height: 80% screen<br/>frame: false<br/>show: false
    Browser->>Preload: Load preload script
    Preload->>Preload: contextBridge.exposeInMainWorld()
    Note over Preload: Expose: electron, ipcRenderer,<br/>sqlite, i18n APIs
    Browser->>HTML: Load index.html
    HTML->>VueMain: Execute src/main.ts
    VueMain->>VueMain: Initialize plugins
    Note over VueMain: Vuetify, Toast,<br/>Router, Pinia
    VueMain->>I18n: i18nInitialized()
    I18n-->>VueMain: Frontend i18n ready
    VueMain->>VueApp: app.mount('#app')
    VueApp-->>Browser: Mounted
    Browser->>Window: 'ready-to-show' event
    Window->>Browser: win.show()
    Note over Browser: Window visible to user
```

**Initialization Steps:**

1. **app.whenReady()** ([electron/main.ts:182]()) - Electron app lifecycle hook
2. **initSqlite()** ([electron/main.ts:183]()) - Initializes better-sqlite3 connection
3. **initI18n()** ([electron/main.ts:184]()) - Configures i18next with fs-backend
4. **initIPC()** ([electron/main.ts:185]()) - Registers all IPC message handlers
5. **createWindow()** ([electron/main.ts:186]()) - Creates hidden BrowserWindow instance
6. **buildMenu()** ([electron/main.ts:189]()) - Rebuilds native menu on language change
7. **win.show()** ([electron/main.ts:58]()) - Shows window after 'ready-to-show' event

Sources: [electron/main.ts:39-71](), [electron/main.ts:182-198](), [src/main.ts:35-61]()

## Process Isolation and Security

The architecture enforces process isolation through Electron's security model while allowing necessary system access for video processing workflows.

### Security Configuration

| Setting | Value | Location | Purpose |
|---------|-------|----------|---------|
| **frame** | `false` | electron/main.ts:49 | Enables custom window controls in layout |
| **webSecurity** | `false` | electron/main.ts:51 | Allows local file access for video assets |
| **preload** | electron/preload.js | electron/main.ts:52 | Injects secure API bridge |
| **nodeIntegration** | implicit `false` | Default | Prevents direct Node.js access in renderer |
| **contextIsolation** | implicit `true` | Default | Isolates preload context from page context |

**Additional Security Bypasses:**

- `app.commandLine.appendSwitch('disable-features', 'OutOfBlinkCors')` ([electron/main.ts:195]()) - Disables CORS for external API access
- `app.commandLine.appendSwitch('disable-features', 'BlockInsecurePrivateNetworkRequests')` ([electron/main.ts:197]()) - Allows local network requests for development
- `useCookieAllowCrossSite()` ([electron/main.ts:193]()) - Enables cross-site cookie handling for AI APIs

These security modifications are required for the video processing pipeline to access local file systems, communicate with external AI services, and manage media assets across different storage locations.

Sources: [electron/main.ts:49-53](), [electron/main.ts:193-197]()

## Core System Integration

The application architecture supports a complex AI-driven video generation pipeline through modular system design. Each major functional area operates as a semi-independent service within the Electron framework.

### Key Architectural Principles

1. **Process Isolation**: The main process handles system operations, file I/O, and native module interactions, while the renderer process manages the user interface and application state.

2. **Security Model**: Web security is disabled ([electron/main.ts:50]()) and CORS is bypassed ([electron/main.ts:101-103]()) to enable local file access and external API communication required for AI processing workflows.

3. **Native Module Integration**: Critical native dependencies like `better-sqlite3` and `ffmpeg-static` are managed through the workspace configuration ([pnpm-workspace.yaml:1-12]()) to ensure proper compilation across target platforms.

4. **Cross-Platform Compatibility**: The build system targets Node.js 22.17.0+ and pnpm 10.12.4+ ([package.json:61-64]()) to maintain consistent behavior across Windows, macOS, and Linux environments.

5. **Development Optimization**: The application uses Vite for fast development iteration with hot module replacement, while maintaining production build compatibility through `electron-builder`.

The architecture enables seamless integration between web-based UI components and computationally intensive backend operations like video processing and AI inference, while maintaining the responsiveness expected from modern desktop applications.

Sources: [electron/main.ts:49-53](), [electron/main.ts:101-104](), [pnpm-workspace.yaml:1-12](), [package.json:61-64](), [electron/lib/cookie-allow-cross-site.ts:1-18]()

---

