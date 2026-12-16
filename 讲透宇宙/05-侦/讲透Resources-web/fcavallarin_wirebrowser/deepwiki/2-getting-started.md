<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page guides you through installing Wirebrowser, configuring prerequisites, and launching the application for the first time. It covers the installation process, platform-specific configuration requirements, and verification steps to ensure the system is properly initialized.

For information about the overall system architecture and how components interact, see [Architecture](#3). For details on configuring browser settings and module options after installation, see [Settings and Configuration](#9).

---

## Prerequisites

Wirebrowser requires Node.js and npm to be installed on your system. The application is built on Electron and uses Puppeteer to control a bundled Chromium browser instance.

**Required Software**

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Node.js | 18.x | JavaScript runtime for Electron main process and build tools |
| npm | 8.x | Package manager for dependency installation |
| Git | Any | Source code retrieval |

**Platform Support**

Wirebrowser runs on Linux, macOS, and Windows. Linux users may need additional configuration (see [Linux Sandbox Configuration](#linux-sandbox-configuration)).

Sources: [README.md:78-106]()

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/fcavallarin/wirebrowser.git
cd wirebrowser
```

### Install Dependencies

```bash
npm install
```

This installs all runtime and development dependencies specified in [package.json](), including:

- **electron** - Application shell for the main and renderer processes
- **puppeteer** - Browser automation library and bundled Chromium
- **react** / **react-dom** - UI framework for the renderer process
- **antd** - UI component library
- **lowdb** - Persistent settings storage
- **got** - HTTP client for network operations

The full dependency list is available at [package.json:32-47]().

### Build the Application

```bash
npm run build
```

This executes `vite build` to compile the React application into static assets. The build output is generated in the `dist` directory and consumed by Electron's renderer process.

**Build Process Flow**

```mermaid
graph LR
    subgraph "Build Process"
        A["npm run build"] --> B["vite build"]
        B --> C["Compile JSX/JS"]
        C --> D["Bundle React App"]
        D --> E["Generate dist/ artifacts"]
    end
    
    subgraph "Runtime Loading"
        F["electron main.js"] --> G["Load index.html from dist/"]
        G --> H["Initialize Renderer Process"]
    end
    
    E --> F
```

Sources: [package.json:13](), [README.md:81-86]()

---

## Running Wirebrowser

### Production Mode

Start the application in production mode:

```bash
npm run wirebrowser
```

This executes `electron ./src/electron/main.js`, launching the Electron application with the built React UI.

### Development Mode

For development with hot reload:

```bash
npm run dev
```

This runs two concurrent processes:
- **react-dev**: Vite development server on port 5173
- **electron-dev**: Electron with `ELECTRON_DEV=true` environment variable

**NPM Scripts Reference**

| Script | Command | Purpose |
|--------|---------|---------|
| `wirebrowser` | `electron ./src/electron/main.js` | Launch production build |
| `dev` | `concurrently "npm run react-dev" "npm run electron-dev"` | Development mode with hot reload |
| `react-dev` | `vite` | Start Vite dev server |
| `electron-dev` | `cross-env ELECTRON_DEV=true electron ./src/electron/main.js` | Launch Electron in dev mode |
| `build` | `vite build` | Build production assets |
| `lint` | `eslint "src/**/*.{js,jsx}"` | Run linter |

Sources: [package.json:9-17]()

---

## Application Initialization Flow

When Wirebrowser starts, the following initialization sequence occurs:

```mermaid
graph TB
    Start["npm run wirebrowser"] --> Main["src/electron/main.js"]
    
    Main --> InitManagers["Initialize Core Managers"]
    InitManagers --> SettingsMgr["SettingsManager<br/>(lowdb + defaults.js)"]
    InitManagers --> PagesMgr["PagesManager<br/>(tabId tracking)"]
    InitManagers --> IdMgr["IdManager<br/>(unique ID generation)"]
    
    Main --> LaunchBrowser["Launch Puppeteer Browser<br/>(with settings from SettingsManager)"]
    LaunchBrowser --> ChromiumInstance["Chromium Browser Instance<br/>(bundled with Puppeteer)"]
    
    Main --> CreateWindow["Create BrowserWindow"]
    CreateWindow --> LoadUI["Load dist/index.html"]
    LoadUI --> ReactApp["React Application<br/>(App.jsx)"]
    
    Main --> InitModules["Initialize Functional Modules"]
    InitModules --> NetworkMod["Network Module<br/>(Request Interception)"]
    InitModules --> MemoryMod["Memory Module<br/>(Heap Analysis)"]
    InitModules --> AutoMod["Automation Module<br/>(Script Execution)"]
    
    Main --> IPCBus["UI Events Bus<br/>(IPC Communication)"]
    
    NetworkMod --> IPCBus
    MemoryMod --> IPCBus
    AutoMod --> IPCBus
    ReactApp --> IPCBus
```

**Key Application Entry Points**

- **Main Process Entry**: [src/electron/main.js]() - Orchestrates application startup, module initialization, and browser launch
- **Renderer Entry**: [src/App.jsx]() - React application root component
- **Settings Defaults**: [src/electron/defaults.js]() - Default configuration values
- **Build Entry**: [index.html]() - HTML shell loaded by Electron renderer

Sources: Based on architecture diagrams provided, [package.json:4](), [README.md:88-91]()

---

## Linux Sandbox Configuration

On some Linux distributions, Electron may fail to start due to process sandboxing restrictions enforced by AppArmor. The error message typically appears as:

```
The SUID sandbox helper binary was found, but is not configured correctly.
```

This is a known issue in Electron (see [electron/electron#42510](https://github.com/electron/electron/issues/42510)).

**Solution**

Disable AppArmor restrictions for unprivileged user namespaces:

```bash
sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
```

**Notes**

- This setting affects system-wide sandboxing policy
- The setting does not persist across reboots; add it to `/etc/sysctl.conf` for persistence
- Alternative solutions may be distribution-specific (consult your distribution's documentation)

Sources: [README.md:93-105]()

---

## Verifying Installation

After launching Wirebrowser, verify that the application is functioning correctly:

### 1. Application Window Opens

The Electron window should appear with the React UI loaded. The interface displays multiple panels for Network, Memory, Automation, and other modules.

### 2. Browser Instance Launches

Wirebrowser automatically launches a Chromium browser instance controlled by Puppeteer. This browser is separate from your system browser and appears with a message indicating it is controlled by automation.

### 3. Settings Load Successfully

The application reads settings from persistent storage (lowdb). On first launch, default settings from [src/electron/defaults.js]() are applied.

**First Launch Directory Structure**

```mermaid
graph TB
    Root["wirebrowser/"]
    Root --> Src["src/"]
    Root --> Dist["dist/<br/>(created by npm run build)"]
    Root --> NodeMods["node_modules/<br/>(created by npm install)"]
    Root --> DataDir["data/<br/>(created on first run)"]
    
    Src --> Electron["electron/<br/>main.js, defaults.js, etc."]
    Src --> Components["components/<br/>React UI components"]
    Src --> Modules["modules/<br/>network, memory, automation"]
    
    DataDir --> SettingsDB["settings.json<br/>(lowdb persistent storage)"]
```

### 4. Check Console Output

The application console (Electron main process) should display initialization messages without errors. Common initialization logs include:

- Puppeteer browser launch
- Settings manager initialization
- Module registration
- IPC handler setup

Sources: Based on architecture diagrams and common Electron patterns

---

## Runtime Architecture Overview

This diagram shows the relationship between installed components and runtime entities:

```mermaid
graph TB
    subgraph "Installed Dependencies<br/>(node_modules/)"
        Electron["electron<br/>Application Shell"]
        Puppeteer["puppeteer<br/>Browser Control + Bundled Chromium"]
        React["react + react-dom<br/>UI Framework"]
        Antd["antd<br/>UI Components"]
        Lowdb["lowdb<br/>Settings Persistence"]
        Got["got<br/>HTTP Client"]
    end
    
    subgraph "Application Code<br/>(src/)"
        MainJS["electron/main.js<br/>Application Entry"]
        AppJSX["App.jsx<br/>React Root"]
        NetworkModule["modules/network/<br/>Interception System"]
        MemoryModule["modules/memory/<br/>Heap Analysis"]
        AutoModule["modules/automation/<br/>Script Execution"]
        SettingsManager["electron/settings-manager.js<br/>Configuration Management"]
    end
    
    subgraph "Runtime Processes"
        MainProcess["Main Process<br/>(Node.js)"]
        RendererProcess["Renderer Process<br/>(Chromium + React)"]
        BrowserProcess["Controlled Browser<br/>(Puppeteer Chromium)"]
    end
    
    Electron --> MainProcess
    Electron --> RendererProcess
    React --> RendererProcess
    Antd --> RendererProcess
    
    MainJS --> MainProcess
    AppJSX --> RendererProcess
    
    Puppeteer --> MainProcess
    Puppeteer --> BrowserProcess
    
    NetworkModule --> MainProcess
    MemoryModule --> MainProcess
    AutoModule --> MainProcess
    SettingsManager --> MainProcess
    
    Lowdb --> SettingsManager
    Got --> NetworkModule
    
    MainProcess -.IPC.-> RendererProcess
    MainProcess -.CDP.-> BrowserProcess
```

**Component Purposes**

| Component | Location | Purpose |
|-----------|----------|---------|
| `main.js` | [src/electron/main.js]() | Application orchestrator, initializes managers and modules |
| `App.jsx` | [src/App.jsx]() | React root component, renders UI modules |
| Network Module | [src/modules/network/]() | HTTP request/response interception via CDP |
| Memory Module | [src/modules/memory/]() | Heap analysis (live search, snapshots, BDHS) |
| Automation Module | [src/modules/automation/]() | Script execution in browser and Node contexts |
| Settings Manager | [src/electron/settings-manager.js]() | Configuration storage and retrieval |
| Pages Manager | [src/electron/pages-manager.js]() | Maps tab IDs to Puppeteer page objects |

Sources: [package.json:32-47](), architecture diagrams provided

---

## Next Steps

After successfully installing and launching Wirebrowser:

1. **Configure Browser Settings** - Customize browser launch options, data directory, and cache settings. See [Global Browser Settings](#9.1).

2. **Explore Network Interception** - Set up request/response interception rules. See [Network Interceptor](#4).

3. **Try Memory Analysis** - Use live object search or heap snapshots to inspect JavaScript memory. See [Memory Analysis](#5).

4. **Create Automation Scripts** - Write scripts to interact with pages or automate browser actions. See [Automation](#6).

5. **Review Module Settings** - Configure module-specific options for Network, Memory, and Automation. See [Module Settings](#9.2).

**Development Resources**

- **Project Structure**: See [Project Structure](#12.1) for codebase organization
- **Dependencies Reference**: See [Dependencies](#12.2) for detailed dependency information
- **Testing**: See [Testing](#12.3) for running and writing tests

Sources: Table of contents structure provided

---

