<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 3 Application Architecture · fetched 2026-11-13 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/patch-libsql.cjs](.erb/scripts/patch-libsql.cjs)
- [README.md](README.md)
- [assets/installer.nsh](assets/installer.nsh)
- [electron-builder.yml](electron-builder.yml)
- [electron.vite.config.ts](electron.vite.config.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/main/knowledge-base/index.ts](src/main/knowledge-base/index.ts)
- [src/main/main.ts](src/main/main.ts)
- [src/renderer/components/common/CompressionModal.tsx](src/renderer/components/common/CompressionModal.tsx)
- [src/renderer/index.html](src/renderer/index.html)
- [src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts](src/renderer/routes/settings/provider/chatbox-ai/-components/useLicenseActivation.ts)
- [src/renderer/stores/premiumActions.ts](src/renderer/stores/premiumActions.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This page provides a comprehensive overview of Chatbox's technical architecture, including its process model, module organization, technology stack, and build system. It establishes the foundational concepts needed to understand the detailed subsystems documented in subsequent sections.

For specific architectural subsystems, see:
- Electron process structure and IPC: [Electron Application Structure](#3.1)
- Build and packaging details: [Build System and Packaging](#3.2)
- State management implementation: [State Management with Jotai](#3.3)
- Data persistence: [Data Storage and Migration](#3.4)
- Navigation system: [Routing and Navigation](#3.5)
- Platform adaptations: [Cross-Platform Abstractions](#3.6)

## Technology Stack

Chatbox is built on a modern web technology stack that enables cross-platform deployment while maintaining a native application experience.

| Layer | Technologies | Purpose |
|-------|-------------|---------|
| **Desktop Runtime** | Electron | Native desktop application framework providing system integration |
| **Mobile Runtime** | Capacitor 7.x | Cross-platform mobile app framework wrapping web code |
| **Web Runtime** | Static HTML/JS | Browser-based deployment without installation |
| **UI Framework** | React 18.x | Component-based user interface |
| **Build System** | Vite (electron-vite) | Fast bundling, type safety, and compilation |
| **State Management** | Jotai 2.x / Zustand | Atomic and store-based state management |
| **Routing** | TanStack Router 1.x | Type-safe routing with file-based conventions |
| **Styling** | Mantine 7.x, Material-UI 5.x | Component libraries and utility-first CSS |
| **Storage** | libsql (SQLite), electron-store | Structured data and configuration persistence |
| **AI Integration** | Vercel AI SDK, custom abstractions | Unified interface for multiple AI providers |

**Sources:** [package.json:1-163](), [electron.vite.config.ts:1-220]()

## Application Structure Overview

Chatbox follows a modular architecture organized by functional domains. The codebase separates concerns between the main process (Node.js environment), renderer process (browser environment), and shared code.

```mermaid
graph TB
    subgraph "Repository Root"
        PackageJSON["package.json<br/>Project configuration"]
        ViteConfig["electron.vite.config.ts<br/>Build pipeline config"]
        Assets["assets/<br/>Application icons & resources"]
    end
    
    subgraph "Source Code - src/"
        Main["src/main/<br/>Electron Main Process<br/>Node.js APIs"]
        Renderer["src/renderer/<br/>React Application<br/>Browser APIs"]
        Shared["src/shared/<br/>Type definitions<br/>Common utilities"]
        Preload["src/preload/<br/>IPC Bridge"]
    end
    
    subgraph "Build Configurations"
        BuilderConfig["electron-builder.yml<br/>Packaging config"]
        Capacitor["ios/, android/<br/>Mobile platform projects"]
    end
    
    subgraph "Output Artifacts"
        OutMain["release/app/dist/main/<br/>Compiled main process"]
        OutRenderer["release/app/dist/renderer/<br/>Compiled renderer"]
        Release["release/build/<br/>Packaged applications"]
    end
    
    PackageJSON --> Main
    PackageJSON --> Renderer
    Main --> OutMain
    Renderer --> OutRenderer
    OutMain --> Release
    OutRenderer --> Release
    OutRenderer --> Capacitor
    
    Main -.IPC.-> Renderer
```

**Directory Structure:**

| Directory | Purpose |
|-----------|---------|
| `src/main/` | Electron main process: system integration, IPC handlers, native APIs |
| `src/renderer/` | React application: UI components, state management, routing |
| `src/shared/` | Common type definitions and utilities shared between processes |
| `src/preload/` | Preload scripts for secure IPC communication |
| `assets/` | Application icons, images, and static resources |
| `release/` | Build output directory for packaged applications and installers |
| `team-sharing/` | Docker-based proxy server for team API key sharing |

**Sources:** [package.json:11-61](), [electron.vite.config.ts:139-209](), [electron-builder.yml:73-76](), [team-sharing/README.md:1-32]()

## Process Architecture

Chatbox uses Electron's multi-process architecture, which provides security and stability through process isolation.

```mermaid
graph TB
    subgraph "Main Process - Node.js Runtime"
        MainEntry["main.ts<br/>Application Lifecycle"]
        IPCHandlers["IPC Handlers<br/>ipcMain.handle()"]
        WindowMgmt["Window Management<br/>BrowserWindow"]
        SystemAPIs["System Integration<br/>Menu, Tray, Shortcuts"]
        StoreNode["store-node.ts<br/>Native Storage Access"]
        KBIndex["knowledge-base/index.ts<br/>RAG Initialization"]
        MCPIpc["mcp/ipc-stdio-transport.ts<br/>MCP Process Management"]
    end
    
    subgraph "Preload Bridge - Isolated Context"
        Preload["index.ts<br/>contextBridge.exposeInMainWorld"]
    end
    
    subgraph "Renderer Process - Chromium"
        ReactApp["React Application"]
        PlatformAdapter["platform/index.ts<br/>Platform Abstraction"]
        Stores["Jotai Atoms / Zustand<br/>State management"]
        Router["TanStack Router"]
    end
    
    MainEntry --> WindowMgmt
    MainEntry --> SystemAPIs
    MainEntry --> KBIndex
    WindowMgmt --> Preload
    
    IPCHandlers <-->|"contextBridge"| Preload
    StoreNode <--> IPCHandlers
    MCPIpc <--> IPCHandlers
    
    Preload <-->|"IPC invoke/on"| PlatformAdapter
    PlatformAdapter --> ReactApp
    ReactApp --> Stores
    ReactApp --> Router
```

### Main Process Responsibilities

The main process runs in Node.js and has full access to system APIs. It is responsible for:

- **Application Lifecycle:** Window creation, app-level event handling, and protocol registration (e.g., `chatbox://`) [src/main/main.ts:61-71, 242-243]().
- **System Integration:** Native menus, system tray icons [src/main/main.ts:157-186](), and global keyboard shortcuts like `quickToggle` [src/main/main.ts:134-149]().
- **Storage Operations:** Direct access to the local file system and secure configuration via `store-node.ts` [src/main/main.ts:29-37]().
- **Knowledge Base:** Initializing the RAG (Retrieval-Augmented Generation) system, database, and background workers [src/main/knowledge-base/index.ts:11-45]().
- **MCP Integration:** Managing communication with Model Context Protocol servers via stdio transport [src/main/main.ts:26-26]().

### Renderer Process Responsibilities

The renderer process runs in Chromium and is sandboxed. It handles:

- **User Interface:** React component tree, including the chat interface, settings, and model configurations.
- **State Management:** Using Jotai atoms for reactive UI state and Zustand for global stores like `settingsStore` [src/renderer/stores/settingsStore.ts]().
- **Routing:** Type-safe navigation using TanStack Router with file-based routing [electron.vite.config.ts:205-210]().
- **Platform Abstraction:** Using a platform adapter pattern to bridge the gap between the web app and Electron's main process or mobile APIs [src/renderer/platform/index.ts]().

**Sources:** [src/main/main.ts:1-243](), [src/main/knowledge-base/index.ts:1-64](), [electron.vite.config.ts:104-216]()

## IPC Communication Pattern

Inter-Process Communication (IPC) follows a request-response pattern. The main process exposes functionality that the renderer invokes via the preload bridge.

| Handler / Utility | Purpose | Source |
|-------------------|---------|--------|
| `getSettings` | Retrieve global application settings from `electron-store` | [src/main/main.ts:32-32]() |
| `setStoreBlob` | Save binary data (images, attachments) to local storage | [src/main/main.ts:35-35]() |
| `mcpIpc` | Transport layer for Model Context Protocol communication | [src/main/main.ts:26-26]() |
| `globalShortcut` | Register system-wide hotkeys for showing/hiding the app | [src/main/main.ts:142-145]() |

**Sources:** [src/main/main.ts:26-37, 134-153]()

## Data Management and Storage

Chatbox employs a tiered storage strategy to handle configuration, conversation history, and large binary blobs.

| Tier | Technology | Purpose | Implementation |
|------|------------|---------|----------------|
| **Metadata/Settings** | `electron-store` | Global app settings, API keys, license info | [src/main/main.ts:36-37]() |
| **Conversations** | `libsql` (SQLite) | Message history, threads, and RAG vector data | [src/main/knowledge-base/index.ts:21-22]() |
| **Blobs/Files** | File System / `getStoreBlob` | Images, PDFs, and other file attachments | [src/main/main.ts:33-35]() |
| **UI State** | Jotai Atoms | Runtime state, transient UI toggles | [src/renderer/stores/atoms.ts]() |

**Sources:** [src/main/main.ts:29-37](), [src/main/knowledge-base/index.ts:21-22](), [electron-builder.yml:4-6]()

## Build Targets and Platform Variants

Chatbox compiles to multiple platform targets from a single codebase using `electron-vite` and environment variables.

```mermaid
graph LR
    Source["Source Code<br/>src/"]
    
    subgraph "Build Configurations"
        ViteMain["Vite Main<br/>target: node"]
        ViteRenderer["Vite Renderer<br/>target: es2020"]
    end
    
    subgraph "Desktop Builds"
        ElectronWin["Windows<br/>Setup.exe (nsis)"]
        ElectronMac["macOS<br/>.dmg / .app"]
        ElectronLinux["Linux<br/>AppImage / .deb"]
    end
    
    subgraph "Mobile & Web"
        iOS["iOS<br/>Capacitor"]
        Android["Android<br/>Capacitor"]
        WebApp["Web Version<br/>Static SPA"]
    end
    
    Source --> ViteMain
    Source --> ViteRenderer
    
    ViteMain --> ElectronWin
    ViteMain --> ElectronMac
    ViteMain --> ElectronLinux
    
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=ios"| iOS
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=android"| Android
    ViteRenderer -->|"CHATBOX_BUILD_PLATFORM=web"| WebApp
```

### Platform-Specific Logic
The build system uses environment variables like `CHATBOX_BUILD_PLATFORM` and `CHATBOX_BUILD_TARGET` to inject platform-specific code and configurations [electron.vite.config.ts:106-108, 164-165](). For instance, desktop builds include specific viewport settings to avoid Chromium's Virtual Keyboard API issues on macOS [electron.vite.config.ts:65-75]().

**Sources:** [package.json:12-61](), [electron.vite.config.ts:65-109](), [electron-builder.yml:20-72]()

## Key Architectural Patterns

### Atomic and Store-based State
State is managed using a combination of Jotai for atomic UI state and Zustand for complex stores like `settingsStore`. This allows components to reactively subscribe to specific configuration changes, such as license validation status [src/renderer/stores/premiumActions.ts:11-21]().

### License and Premium Integration
Chatbox includes a license validation system (`activate`, `deactivate`, `validateLicense`) that enables premium features like built-in MCP servers and Chatbox AI cloud services [src/renderer/stores/premiumActions.ts:19-190]().

### Team Sharing Proxy
For enterprise or team environments, Chatbox supports a Docker-based proxy server (`chatbox-team`) that allows sharing a single OpenAI API key across multiple users without exposing the key to the client [team-sharing/README.md:1-32]().

**Sources:** [src/renderer/stores/premiumActions.ts:19-190](), [team-sharing/README.md:22-32]()

---

