<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 12 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)

</details>



This document provides an overview of the development environment, build system, and workflow for contributors working on Wirebrowser. It covers how to set up the development environment, run the application in development mode, understand the build pipeline, and navigate the codebase structure.

For detailed information about specific development topics, see:
- Project file organization and directory structure: [Project Structure](#12.1)
- External dependencies and their roles: [Dependencies](#12.2)
- Testing infrastructure and writing tests: [Testing](#12.3)
- Utility function reference: [Utilities Reference](#12.4)

## Development Environment

Wirebrowser is built using modern JavaScript tooling with ES modules throughout. The application requires Node.js (version compatible with Electron 30.0.0) and uses npm for package management.

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Application Shell | Electron 30.0.0 | Cross-platform desktop application framework |
| Frontend Framework | React 19.1.1 | UI component library and state management |
| UI Components | Ant Design 5.27.1 | Pre-built component library |
| Build Tool | Vite 5.0.0 | Fast development server and production bundler |
| Browser Automation | Puppeteer 24.17.1 | Chrome DevTools Protocol client |
| Persistence | lowdb 7.0.1 | JSON file-based database for settings |
| HTTP Client | got 14.4.8 | HTTP request library for network module |

The project uses ES modules exclusively (`"type": "module"` in [package.json:5]()) with import path aliases configured to simplify imports.

### Import Path Configuration

Wirebrowser uses two import path systems:

**Node.js Subpath Imports**: The `#src/*` alias maps to `./src/*` for backend code [package.json:6-8]()
```javascript
// In electron/main process modules
import SettingsManager from "#src/app/settings-manager.js";
import Network from "#src/app/network/index.js";
```

**Vite Path Aliases**: The `@` alias maps to `./src/gui` for frontend code
```javascript
// In React components
import { GlobalContext } from "@/global-context";
import Network from "@/modules/network";
```

Sources: [package.json:1-48]()

---

## Running the Application

### Development Mode

Development mode runs both the Vite dev server (for React hot module replacement) and Electron with live reloading:

```bash
npm run dev
```

This executes two processes concurrently [package.json:12]():
- `npm run react-dev`: Vite dev server on port 5173
- `npm run electron-dev`: Electron with `ELECTRON_DEV=true` environment variable

The `ELECTRON_DEV` environment variable is used throughout the main process to enable development-specific behavior such as loading from the Vite dev server instead of built files.

### Production Mode

To run the built application:

```bash
npm run build        # Build React app with Vite
npm run wirebrowser  # Launch Electron with built files
```

The build process compiles the React application into static assets that Electron loads from the file system [package.json:13,16]().

### Development-Only Scripts

Individual process execution for debugging [package.json:10-11]():
- `npm run react-dev`: Vite dev server only
- `npm run electron-dev`: Electron only (requires Vite dev server running separately)

Sources: [package.json:9-16]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        ElectronSrc["src/electron/<br/>main.js, network/, memory/, automation/"]
        GuiSrc["src/gui/<br/>App.jsx, modules/, components/"]
        AppSrc["src/app/<br/>Shared utilities and managers"]
        ExtSrc["src/chrome-extension/<br/>wirebrowser_background.js"]
    end
    
    subgraph "Build Tools"
        Vite["Vite 5.0.0<br/>React Plugin, Tailwind Plugin"]
        ESLint["ESLint 9.36.0<br/>React, JSX-a11y plugins"]
        Less["Less 4.4.1<br/>Ant Design styling"]
    end
    
    subgraph "Development Workflow"
        ViteDev["vite<br/>Dev server :5173<br/>HMR enabled"]
        ElectronDev["electron main.js<br/>ELECTRON_DEV=true<br/>Loads from Vite"]
        Concurrently["concurrently<br/>Runs both processes"]
    end
    
    subgraph "Production Build"
        ViteBuild["vite build<br/>Bundles React app"]
        DistFiles["dist/<br/>Static HTML/JS/CSS"]
        ElectronProd["electron main.js<br/>Loads from dist/"]
    end
    
    ElectronSrc --> ElectronDev
    GuiSrc --> ViteDev
    AppSrc --> ElectronDev
    AppSrc --> ViteDev
    ExtSrc --> ElectronDev
    ExtSrc --> ElectronProd
    
    ViteDev --> Vite
    GuiSrc --> Vite
    Vite --> Less
    
    ViteDev --> ElectronDev
    ElectronDev --> Concurrently
    ViteDev --> Concurrently
    
    GuiSrc --> ViteBuild
    ViteBuild --> Vite
    ViteBuild --> DistFiles
    DistFiles --> ElectronProd
    ElectronSrc --> ElectronProd
    AppSrc --> ElectronProd
```

**Build Pipeline Flow**

The build system separates the Electron main process (Node.js backend) from the React renderer process (GUI frontend):

1. **Main Process**: Electron loads `src/electron/main.js` directly as ES modules. No bundling or compilation occurs for backend code - it runs directly in Node.js.

2. **Renderer Process**: Vite compiles the React application from `src/gui/` with:
   - React plugin for JSX transformation
   - Tailwind CSS via Vite plugin
   - Less compilation for Ant Design component styles
   - Monaco Editor integration for code editing components

3. **Shared Code**: The `src/app/` directory contains modules used by both processes. Backend code imports these directly; frontend code imports them through Vite's bundling.

4. **Chrome Extension**: The `src/chrome-extension/` code is loaded directly by Chromium without any build step.

Sources: [package.json:1-48]()

---

## Project Structure Overview

```mermaid
graph TB
    subgraph "Root Directory"
        PackageJson["package.json<br/>Dependencies, scripts, aliases"]
        SrcRoot["src/<br/>All source code"]
    end
    
    subgraph "src/"
        Electron["electron/<br/>Main process (Node.js)"]
        Gui["gui/<br/>Renderer process (React)"]
        App["app/<br/>Shared business logic"]
        Extension["chrome-extension/<br/>Browser extension code"]
    end
    
    subgraph "src/electron/"
        MainJs["main.js<br/>Application entry point"]
        Preload["preload.js<br/>IPC bridge"]
    end
    
    subgraph "src/gui/"
        AppJsx["App.jsx<br/>React root component"]
        Modules["modules/<br/>network, memory, automation"]
        Components["components/<br/>UI components"]
        Utils["utils.js<br/>Frontend utilities"]
    end
    
    subgraph "src/app/"
        SettingsMgr["settings-manager.js<br/>Configuration storage"]
        PagesMgr["pages-manager.js<br/>Browser page tracking"]
        IdMgr["id-manager.js<br/>Unique ID generation"]
        NetworkMod["network/<br/>Request interception"]
        MemoryMod["memory/<br/>Heap analysis"]
        AutoMod["automation/<br/>Script execution"]
        Tests["tests/<br/>Test utilities and fixtures"]
    end
    
    PackageJson --> SrcRoot
    SrcRoot --> Electron
    SrcRoot --> Gui
    SrcRoot --> App
    SrcRoot --> Extension
    
    Electron --> MainJs
    Electron --> Preload
    
    Gui --> AppJsx
    Gui --> Modules
    Gui --> Components
    Gui --> Utils
    
    App --> SettingsMgr
    App --> PagesMgr
    App --> IdMgr
    App --> NetworkMod
    App --> MemoryMod
    App --> AutoMod
    App --> Tests
    
    MainJs -.imports.-> SettingsMgr
    MainJs -.imports.-> PagesMgr
    MainJs -.imports.-> NetworkMod
    MainJs -.imports.-> MemoryMod
    MainJs -.imports.-> AutoMod
    
    AppJsx -.imports.-> Modules
    Modules -.imports via IPC.-> NetworkMod
```

**Directory Responsibilities**

- **`src/electron/`**: Main process code that runs in Node.js. Contains `main.js` (application orchestrator) and `preload.js` (IPC security bridge).

- **`src/gui/`**: Renderer process code running in Chromium. React components, UI modules, and frontend utilities.

- **`src/app/`**: Shared business logic modules accessed by both processes. Contains the three core functional modules (Network, Memory, Automation) and shared managers.

- **`src/chrome-extension/`**: Extension code injected into the controlled Chromium instance for enhanced page coordination.

For detailed breakdown of each directory and file, see [Project Structure](#12.1).

Sources: [package.json:1-48](), [src/gui/App.jsx:1-201]()

---

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NPM as npm run dev
    participant Vite as Vite Dev Server
    participant Electron as Electron Process
    participant Browser as Chromium
    
    Dev->>NPM: Start development
    NPM->>Vite: npm run react-dev
    NPM->>Electron: npm run electron-dev
    
    Note over Vite: Compile React app<br/>Start HMR server :5173
    Vite-->>NPM: Ready
    
    Note over Electron: Set ELECTRON_DEV=true<br/>Load main.js
    Electron->>Vite: Request index.html
    Vite-->>Electron: Serve React app
    
    Electron->>Browser: Launch Puppeteer browser
    Note over Browser: Load chrome-extension/<br/>Create CDP sessions
    
    Browser-->>Electron: Browser ready
    Electron-->>NPM: Application running
    
    Dev->>Vite: Edit React component
    Note over Vite: Detect change<br/>HMR update
    Vite->>Electron: Push update
    Note over Electron: Renderer hot reload<br/>State preserved
    
    Dev->>Electron: Edit main.js
    Note over Dev: Manual restart required
    Dev->>NPM: Ctrl+C, restart dev
```

**Hot Module Replacement (HMR)**

Changes to React components and frontend code trigger instant updates without restarting the application. Vite's HMR system preserves application state during updates.

**Main Process Changes**

Modifications to `src/electron/main.js` or `src/app/` modules require restarting the development process. The main Electron process does not support hot reloading.

**Debugging**

- **Renderer Process**: Open Chromium DevTools in the Electron window (standard web debugging)
- **Main Process**: Use `--inspect` flag with Node.js or attach VSCode debugger
- **Puppeteer Browser**: DevTools auto-open for the controlled browser with `--auto-open-devtools-for-tabs`

Sources: [package.json:9-16]()

---

## Testing Infrastructure

Wirebrowser includes test utilities for module testing with Puppeteer integration:

```mermaid
graph TB
    subgraph "Test Utilities"
        TestUtils["test-utils.js<br/>Testing helper functions"]
        PatchModule["patchModule(module, listeners)<br/>Setup test environment"]
        RunHttpServer["runHttpServer(port, htmlPath)<br/>Local test server"]
        CompareObjects["compareObjects(obj1, obj2)<br/>Deep equality check"]
    end
    
    subgraph "Test Environment Setup"
        Browser["Puppeteer Browser<br/>Headless: false<br/>Extension loaded"]
        UIEvents["TestUIEvents<br/>Mock IPC system"]
        PagesMgr["PagesManager<br/>Track test pages"]
    end
    
    subgraph "Test Fixtures"
        HTMLFiles["tests/html/<br/>heap-search-snapshot.html<br/>memory analysis test pages"]
    end
    
    TestUtils --> PatchModule
    TestUtils --> RunHttpServer
    TestUtils --> CompareObjects
    
    PatchModule --> Browser
    PatchModule --> UIEvents
    PatchModule --> PagesMgr
    
    RunHttpServer --> HTMLFiles
    Browser --> HTMLFiles
```

**Test Utilities API** [src/app/tests/test-utils.js:1-160]()

| Function | Purpose | Usage |
|----------|---------|-------|
| `patchModule(module, uiEventListeners)` | Initializes a module with test infrastructure | Sets up `browser`, `pagesManager`, and mock `uiEvents` |
| `runHttpServer(port, htmlPath)` | Starts local HTTP server for test HTML | Serves test fixtures from `tests/html/` directory |
| `compareObjects(obj1, obj2)` | Deep structural comparison | Normalizes key order and serializes for comparison |
| Color functions (`green`, `red`, `yellow`, `cyan`) | Terminal output formatting | Test result visualization |

**Test HTML Fixtures**

Test pages in `src/app/tests/html/` provide controlled environments for testing memory analysis features. For example, [src/app/tests/html/heap-search-snapshot.html:1-147]() creates diverse data structures for testing heap snapshot search with classes, Maps, Sets, cyclic references, and DOM elements.

For comprehensive testing documentation, see [Testing](#12.3).

Sources: [src/app/tests/test-utils.js:1-160](), [src/app/tests/html/heap-search-snapshot.html:1-147]()

---

## Code Quality Tools

### Linting

ESLint 9.36.0 is configured with React-specific rules [package.json:18-26]():

```bash
npm run lint         # Check all src/**/*.{js,jsx} files
npm run lint-quiet   # Only show errors, suppress warnings
```

**ESLint Plugins**:
- `eslint-plugin-react`: React component best practices
- `eslint-plugin-react-hooks`: Hooks rules enforcement
- `eslint-plugin-jsx-a11y`: Accessibility checks for JSX

### Code Organization Principles

**Module Isolation**: Each functional module (Network, Memory, Automation) is self-contained in `src/app/` with minimal coupling.

**Shared Infrastructure**: Common functionality (Settings Manager, Pages Manager, ID Manager) is centralized and used by all modules.

**Event-Driven Communication**: All main-to-renderer communication flows through the UI Events bus to maintain loose coupling.

**Type Safety Through Structure**: While not using TypeScript, the codebase maintains strong structural patterns with documented data models (e.g., Request/Response models in Network module).

Sources: [package.json:14-26]()

---

## Extending Wirebrowser

### Adding a New Module

New functional modules follow the established pattern:

1. Create module directory in `src/app/your-module/`
2. Implement module entry point with `init(browser, settings, pagesManager, uiEvents)` function
3. Register module in `src/electron/main.js` initialization sequence
4. Create corresponding React UI in `src/gui/modules/your-module/`
5. Add module tab to `App.jsx` tabItems array [src/gui/App.jsx:59-86]()

**Required Module Interface**:
```javascript
export default {
  init: async (browser, settings, pagesManager, uiEvents) => {
    // Setup module listeners
    uiEvents.on('yourModule.action', async (data) => {
      // Handle action
      uiEvents.dispatch('yourModule.result', result);
    });
  }
}
```

### Adding UI Components

React components in `src/gui/components/` should:
- Use Ant Design components for consistency
- Access global state via `GlobalContext` [src/gui/App.jsx:146]()
- Communicate with backend via `dispatchGlobalApiEvent` utility
- Follow the resizable panel pattern using `react-resizable-panels`

### Working with the Event System

All backend-to-frontend communication uses the IPC event system:

**Backend Dispatch** (from modules):
```javascript
uiEvents.dispatch('eventName', data);
```

**Frontend Listener** (in React components):
```javascript
useEffect(() => {
  const handler = (e) => {
    const data = e.detail.data;
    // Handle event
  };
  window.addEventListener('api.eventName', handler);
  return () => window.removeEventListener('api.eventName', handler);
}, []);
```

For architecture details, see [State Management](#3.3).

Sources: [src/gui/App.jsx:1-201](), [package.json:1-48]()

---

## Development Resources

### Additional Documentation

- **Module System**: See [Module System](#3.2) for integration patterns
- **Settings Management**: See [Settings and Configuration](#9) for configuration system
- **Network Module**: See [Network Interceptor](#4) for request/response handling
- **Memory Module**: See [Memory Analysis](#5) for heap inspection features
- **Automation Module**: See [Automation](#6) for script execution system

### Key Files to Understand

| File | Purpose | Critical for |
|------|---------|--------------|
| `src/electron/main.js` | Application orchestrator | Overall flow, module initialization |
| `src/gui/App.jsx` | React root component | UI structure, state management |
| `src/app/settings-manager.js` | Configuration system | Understanding settings flow |
| `src/app/pages-manager.js` | Browser page tracking | Page/tab management |
| `package.json` | Dependencies and scripts | Build system, dependencies |

### Common Development Tasks

**Adding a Dependency**:
```bash
npm install package-name           # Runtime dependency
npm install -D package-name        # Development dependency
```

**Updating Dependencies**:
```bash
npm update                         # Update all to latest allowed
npm outdated                       # Check for newer versions
```

**Building for Distribution**: Currently manual - copy built files and Electron main process code. Future versions may include electron-builder configuration.

Sources: [package.json:1-48](), [src/gui/App.jsx:1-201]()

---

