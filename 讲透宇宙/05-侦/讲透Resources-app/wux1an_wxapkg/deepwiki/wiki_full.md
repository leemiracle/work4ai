# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [main.go](main.go)

</details>



The `wxapkg` codebase implements a cross-platform desktop GUI application built with [Wails](https://wails.io) (Go backend and Vite/Vue frontend) designed for scanning, decrypting, and unpacking WeChat Mini Program (`.wxapkg`) package files [README.md:1-5](), [main.go:1-36](). It allows users to discover local mini-program packages, decrypt them using `wxid`-based keys, extract the original source code structure, and optionally beautify code artifacts [README.md:9-16]().

For details on downloading or installing prebuilt binaries, see [Installation](#1.1). For setting up the local development environment, see [Development Setup](#1.2).

Sources: [README.md:1-5](), [main.go:1-36]()

## Core Purpose and Features

The application provides a unified desktop interface to inspect and recover WeChat Mini Program source code. Key capabilities include:

- **Automatic & Manual Scanning**: Automatically discover WeChat installation directories across operating systems or allow manual specification of files and directories [README.md:9-13](), [app.go:72-79]().
- **Decryption & Unpacking**: Decrypt `.wxapkg` packages and unpack them into readable source directories reflecting the original project structure [README.md:9-13](), [app.go:127-134]().
- **Code Beautification**: Automatically format extracted JSON, HTML, and JavaScript files to improve readability [README.md:9-13]().
- **Desktop Integration**: Native dialogs for folder and file selection, clipboard operations, system file explorer integration, and asynchronous progress events [app.go:47-70](), [app.go:123-149]().

Sources: [README.md:9-16](), [app.go:47-79](), [app.go:123-149]()

## High-Level System Architecture

The application adopts a two-tier desktop architecture: a Go backend (`AppService`) handling core business logic, file system operations, and WeChat unpacking algorithms, paired with a Vue-based frontend rendering the user interface through Wails bindings.

```mermaid
graph TD
    subgraph "Frontend Layer (Vue 3 + PrimeVue)"
        A["App.vue [App Shell]"] -->|Calls IPC Bindings| B["wailsjs/go/main/AppService"]
        A -->|Listens to Events| C["runtime.EventsOn unpack:progress-changed"]
    end

    subgraph "Wails Bridge Layer"
        B --> D["main.go [Wails Runtime]"]
    end

    subgraph "Backend Layer (Go)"
        D -->|Binds & Invokes| E["app.go [AppService struct]"]
        E -->|Scans & Unpacks| F["wechat package [Core Engine]"]
        E -->|Emits Events| G["runtime.EventsEmit"]
    end

    G --> C
```

Sources: [main.go:18-36](), [app.go:20-23](), [app.go:127-134]()

## System Operation Workflow

When the user interacts with the desktop interface, requests flow from the Vue frontend through Wails IPC bindings into the `AppService` backend methods defined in `app.go`.

```mermaid
sequenceDiagram
    participant User as "User (Vue Frontend)"
    participant Wails as "Wails Bridge"
    participant App as "app.go [AppService]"
    participant Wechat as "wechat Package"

    User->>Wails: Invoke ScanWxapkgItem(path, scan)
    Wails->>App: ScanWxapkgItem()
    App->>Wechat: wechat.ScanWxapkgItem()
    Wechat-->>App: []WxapkgItem results
    App-->>User: Return items to frontend DataTable

    User->>Wails: Invoke UnpackWxapkgItem(item, options)
    Wails->>App: UnpackWxapkgItem()
    App->>Wechat: wechat.NewUnpacker().UnpackWithStatusCallback()
    loop Progress Callback
        Wechat-->>App: Status update
        App->>Wails: runtime.EventsEmit(ctx, unpack:progress-changed)
        Wails-->>User: Frontend updates progress bar
    end
```

Sources: [app.go:76-79](), [app.go:127-134]()

## Subsystem Navigation

This wiki is organized into the following major documentation sections:

- [Installation](#1.1) — Instructions for obtaining prebuilt binaries, system requirements, and basic desktop usage.
- [Development Setup](#1.2) — Developer environment configuration, Wails CLI usage, and frontend build commands.
- **Application Architecture** — Detailed breakdown of `main.go`, `app.go` (`AppService`), and IPC bindings.
- **wechat Package: Core Unpacking Engine** — Package discovery, decryption algorithms, unpacking lifecycle, and code beautification.
- **Frontend Application** — Vue 3 + PrimeVue dashboard shell, scan dialogs, unpack dialogs, and styling layers.
- **Build and Release** — GitHub Actions CI/CD workflows, platform bundle configs (`Info.plist`, manifests), and dependencies.
- **Glossary** — Codebase-specific terminology and data structure references.

Sources: [README.md:17-39](), [main.go:1-36](), [app.go:20-23]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/darwin/Info.plist](build/darwin/Info.plist)

</details>



## Purpose and Scope

This page covers the system requirements, installation methods, and basic setup for `wxapkg`, a Wails-based desktop GUI application designed for scanning, decrypting, and unpacking WeChat Mini Program (`.wxapkg`) packages on Windows and macOS [README.md:5](). It details how to acquire prebuilt binaries or build the desktop app from source.

## System Requirements

Running the `wxapkg` desktop application requires the following environment:

- **Operating System**: Windows or macOS [README.md:5]()
- **WeChat Desktop Client**: Required to have downloaded Mini Programs locally so that their encrypted `.wxapkg` files are present on disk [README.md:11-13]()
- **Network Connection**: Required for fetching additional metadata during scanning operations

```mermaid
flowchart TD
    subgraph "System_Requirements"
        A["OS_Windows_macOS"] --> D["MainApp_wxapkg"]
        B["Network_Connection"] -.-> D
        C["WeChat_Desktop_Client"] --> E["MiniProgram_wxapkg_Files"]
        E --> D
    end
    
    D --> F["Scan_And_Unpack_Operations"]
```

Sources: [README.md:5-13]()

## Installation Methods

### Method 1: Pre-built Binaries

The quickest way to use `wxapkg` is to download a precompiled release package:

1. Navigate to the official [GitHub Releases page](https://github.com/wux1an/wxapkg/releases/latest) [README.md:19]().
2. Download the platform-specific archive or executable for Windows or macOS [README.md:5,19]().
3. Extract or place the binary in your preferred directory and launch the application [README.md:19]().

```mermaid
flowchart TD
    A["Start_Release_Download"] --> B["Visit_GitHub_Releases"]
    B --> C["Select_Platform_Windows_macOS"]
    C --> D["Download_Binary"]
    D --> E["Launch_wxapkg_GUI"]
```

Sources: [README.md:5-19]()

### Method 2: Building from Source

To build `wxapkg` from source using the Wails framework and Node.js frontend toolchain, follow these setup steps:

1. Install the Wails CLI and Go dependencies [README.md:27]():
   ```bash
   go install github.com/wailsapp/wails/v2/cmd/wails@latest
   ```
2. Install frontend dependencies [README.md:30]():
   ```bash
   cd frontend && npm install && cd ..
   ```
3. Run or build the application [README.md:36-37]():
   ```bash
   wails dev      # Start development mode with hot reload
   wails build    # Compile production binary into build/bin/
   ```

```mermaid
flowchart TD
    subgraph "Source_Build_Pipeline"
        A["Go_And_Wails_CLI"] --> C["wails_dev_or_build"]
        B["Frontend_npm_Packages"] --> C
        C --> D["Output_Binaries_Build_Bin"]
    end
```

Sources: [README.md:21-38]()

## Platform Bundle Configuration

For macOS distributions, application properties, bundle identifiers, and minimum system versions are declared in bundle property list files such as `build/darwin/Info.plist` [build/darwin/Info.plist:1-27]().

```mermaid
flowchart TD
    subgraph "Bundle_Configuration"
        A["build/darwin/Info.plist"] --> B["CFBundleIdentifier_com_wux1an_wxapkg"]
        A --> C["LSMinimumSystemVersion_10.13.0"]
        A --> D["CFBundleExecutable_OutputFilename"]
    end
```

Sources: [build/darwin/Info.plist:1-27]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [frontend/package.json](frontend/package.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [wails.json](wails.json)

</details>



This page covers the development environment setup and configuration for `wxapkg`. It details the Wails CLI integration, project configuration (`wails.json`), Vite and npm frontend workflow, TypeScript conventions (`tsconfig.json`), and ignore rules (`.gitignore`).

---

## 1. Wails CLI & Project Configuration

The project is built on the [Wails framework](https://wails.io/), which integrates Go backend services with a web-based frontend. To build or run the application locally, you must first install the Wails CLI compatible with your version.

Project metadata, build targets, and hooks are governed by `wails.json` in the root directory.

| Configuration Key | Value / Setting | Description |
|-------------------|-----------------|-------------|
| `$schema` | `https://wails.io/schemas/config.v2.json` | JSON schema for IDE autocompletion [wails.json:2]() |
| `name` | `wxapkg-gui` | Project identifier [wails.json:3]() |
| `outputfilename` | `wxapkg-gui` | Generated executable name [wails.json:4]() |
| `frontend:install` | `npm install` | Command executed by Wails to install frontend dependencies [wails.json:5]() |
| `frontend:build` | `npm run build` | Command executed to bundle the production frontend [wails.json:6]() |
| `frontend:dev:watcher` | `npm run dev` | Command executed during live development to run Vite [wails.json:7]() |
| `frontend:dev:serverUrl` | `auto` | Server URL strategy for Wails development mode [wails.json:8]() |

```mermaid
title "Wails Configuration and Build Flow"
graph TD
    A["Wails CLI"] -->|Reads| B["wails.json"]
    B -->|frontend:install| C["npm install"]
    B -->|frontend:dev:watcher| D["npm run dev (Vite)"]
    B -->|frontend:build| E["npm run build"]
    D --> F["Live Development Window"]
    E --> G["Production Binary Generation"]
```
*Sources: [wails.json:1-20]()*

---

## 2. Running in Development Mode

To start the application with live reloading for both Go and the Vue frontend, use the Wails development command:

```bash
wails dev
```

During `wails dev`:
1. Wails invokes `frontend:dev:watcher` (`npm run dev`) which spins up the Vite development server [wails.json:7]().
2. The Go backend compiles and launches a native webview window pointing to the Vite dev server URL.
3. File changes in `frontend/src/` trigger immediate hot-module replacement (HMR) in the UI, while Go file modifications trigger automatic backend recompilation.

To compile a standalone production binary without debugging symbols:

```bash
wails build
```

Sources: [wails.json:5-8]()

---

## 3. Frontend Setup (Vite & npm)

The frontend lives in the `frontend/` directory and is built using Vue 3, Vite, and PrimeVue [frontend/package.json:12-19](). 

### Vite Configuration
The Vite configuration (`frontend/vite.config.ts`) establishes the Vue plugin pipeline [frontend/vite.config.ts:1-9]():

```typescript
import {defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
    plugins: [
        vue(),
    ],
})
```
*Sources: [frontend/vite.config.ts:1-9]()*

### NPM Scripts
The frontend `package.json` defines scripts for development and building [frontend/package.json:6-11]():
- `npm run dev`: Starts the local Vite server independently [frontend/package.json:7]().
- `npm run build`: Bundles the application for production via Vite [frontend/package.json:9]().
- `npm run build:dev`: Compiles an unminified development bundle [frontend/package.json:8]().

```mermaid
title "Frontend Build Toolchain"
graph LR
    A["frontend/package.json"] -->|vite| B["Vue 3 Components"]
    B --> C["PrimeVue UI Library"]
    C --> D["Vite Bundler"]
    D --> E["frontend/dist Output"]
```
*Sources: [frontend/package.json:1-28](), [frontend/vite.config.ts:1-9]()*

---

## 4. TypeScript & Linting Conventions

TypeScript strict mode is enforced across the frontend codebase via `frontend/tsconfig.json` [frontend/tsconfig.json:1-35]().

Key configuration options include:
- `"target": "ESNext"` and `"module": "ESNext"`: Enables modern ECMAScript features [frontend/tsconfig.json:4-6]().
- `"moduleResolution": "bundler"`: Optimizes module resolution for Vite [frontend/tsconfig.json:7]().
- `"strict": true`: Enforces rigorous type checking [frontend/tsconfig.json:8]().
- `"include"` scope: Monitors all source files under `src/` as well as generated Wails bindings (`bindings`) [frontend/tsconfig.json:21-29]().

```mermaid
title "TypeScript Path Resolution"
graph TD
    A["frontend/tsconfig.json"] -->|Includes| B["frontend/src/**/*.ts"]
    A -->|Includes| C["frontend/src/**/*.vue"]
    A -->|Includes| D["frontend/bindings"]
    B --> E["Type Safe IPC Calls"]
    C --> E
    D --> E
```
*Sources: [.gitignore:1-9](), [frontend/tsconfig.json:1-35]()*

---

## 5. Git Ignore Conventions

The repository uses `.gitignore` to exclude build artifacts, dependencies, and local IDE configurations [.gitignore:1-9]():

- Build outputs and intermediate task states: `.task`, `bin/`, `frontend/dist/` [.gitignore:1-3]()
- Dependency directories: `frontend/node_modules/`, checksum tracking files (`frontend/package.json.md5`) [.gitignore:4-5]()
- Platform bundle installers and caches: `build/linux/appimage/build`, `build/windows/nsis/MicrosoftEdgeWebview2Setup.exe` [.gitignore:6-7]()
- IDE and test directories: `.idea`, `test` [.gitignore:8-9]()

```mermaid
title "Ignored Path Patterns"
graph TD
    A[".gitignore Rules"] --> B["Build Artifacts: bin/, frontend/dist/"]
    A --> C["Dependencies: frontend/node_modules/"]
    A --> D["Platform Installers: build/windows/nsis/"]
    A --> E["IDE Files: .idea/"]
```
*Sources: [.gitignore:1-9]()*

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [main.go](main.go)

</details>



## Overview

The `wxapkg` application is structured around the Wails v2 desktop framework, bridging a Go backend service with a Vue 3 and PrimeVue frontend [main.go:7-10](). The architecture coordinates window lifecycle management, system-level file operations, package scanning, decryption, and real-time frontend event handling through generated IPC bindings [main.go:21-32](), [app.go:20-23]().

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        A["App.vue"]
    end
    subgraph "Wails IPC & Runtime Layer"
        B["wailsjs/go/main/AppService"]
        C["runtime.EventsEmit"]
    end
    subgraph "Go Backend Layer"
        D["main.go"]
        E["app.go: AppService"]
        F["wechat: WxapkgItem"]
    end
    A -->|"RPC Call"| B
    B -->|"IPC Bridge"| E
    E -->|"Emit Event unpack:progress-changed"| C
    C -->|"Event Listener"| A
    D -->|"NewAppService()"| E
    E -->|"storeItem()"| F
```

Sources: [main.go:18-31](), [app.go:20-37](), [app.go:130-133]()

```mermaid
flowchart LR
    subgraph "Go Binaries"
        A["main.go:main()"] --> B["app.go:NewAppService()"]
        B --> C["app.go:UnpackWxapkgItem()"]
    end
    subgraph "WeChat Engine"
        C --> D["wechat.NewUnpacker()"]
    end
    subgraph "Frontend"
        E["frontend/src/App.vue"] --> F["wailsjs/go/main/AppService"]
        F --> B
    end
```

Sources: [main.go:18-31](), [app.go:25-27](), [app.go:127-134]()

---

## Application Entrypoint and Wails Runtime

The application entrypoint is defined in `main.go`, responsible for bootstrapping the Go runtime, embedding frontend assets via `embed.FS`, and registering backend services with the Wails framework [main.go:12-32](). 

For technical details, see [Application Entrypoint and Wails Runtime](#2.1).

Sources: [main.go:1-36]()

---

## AppService Backend API

The core backend business logic resides in `app.go` under the `AppService` struct [app.go:20-23](). It manages state through a thread-safe `sync.Map` store [app.go:22]() and provides exposed RPC methods for path scanning, file dialogs, clipboard utilities, and unpack orchestration [app.go:47-134]().

For technical details, see [AppService Backend API](#2.2).

Sources: [app.go:20-176]()

---

## Frontend–Backend Bindings and Events

Communication across the IPC barrier relies on auto-generated Wails JavaScript/TypeScript bindings (`AppService.js` and `models.ts`) [app.go:127-134](). Asynchronous background operations communicate updates back to the frontend through the Wails runtime event channel using events like `unpack:progress-changed` [app.go:130-133]().

For technical details, see [Frontend–Backend Bindings and Events](#2.3).

Sources: [app.go:127-134]()

---

# Page: Application Entrypoint and Wails Runtime

# Application Entrypoint and Wails Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [wails.json](wails.json)

</details>



This page documents `main.go`, detailing the application entrypoint, embedded frontend assets, window configurations, startup lifecycle hooks, service bindings, and version metadata for the `wxapkg` desktop GUI application.

---

## Application Metadata and Initialization

The application entrypoint is located in `main.go`. It defines global version and repository metadata constants alongside the primary `main()` function responsible for bootstrapping the Wails runtime environment [main.go:1-36]().

Two package-level variables store metadata regarding the release version and source repository:
- `version`: Represents the current application build version (`v2.0.1`) [main.go:15]().
- `github`: Points to the official remote repository URL (`https://github.com/wux1an/wxapkg`) [main.go:16]().

The `main()` function initializes the backend application state by invoking `NewAppService()` and passing the resulting instance into the Wails event and execution lifecycle [main.go:18-32]().

```go
func main() {
	app := NewAppService()

	err := wails.Run(&options.App{
		Title:  "微信小程序解包工具",
		Width:  1024,
		Height: 768,
		AssetServer: &assetserver.Options{
			Assets: assets,
		},
		OnStartup: app.startup,
		Bind: []interface{}{
			app,
		},
	})
	if err != nil {
		log.Fatal(err)
	}
}
```

Sources: [main.go:1-36]()

---

## Embedded Frontend Assets

To distribute a single self-contained binary, the Go backend embeds the compiled Vite/Vue frontend assets directly into the binary at compile time. This is accomplished using Go's `embed` package directives [main.go:3-13]().

- `//go:embed all:frontend/dist`: Instructs the Go compiler to bundle the entire contents of the `frontend/dist` directory into the subsequent variable.
- `var assets embed.FS`: Declares an embedded filesystem variable representing the compiled frontend files, which is later passed to the Wails asset server configuration [main.go:12-13]().

```mermaid
graph TD
  sub1["Embedding Process"]
  Dir["frontend/dist"] -->|go:embed all:frontend/dist| EmbedFS["embed.FS (assets)"]
  EmbedFS -->|assetserver.Options| WailsServer["Wails Asset Server"]
```

Sources: [main.go:3-13]()

---

## Wails Runtime Configuration and Window Options

The Wails framework runtime is configured via the `options.App` struct passed to `wails.Run()` [main.go:21-32](). The configuration defines the native application window characteristics and asset serving behavior:

- **`Title`**: Sets the window title to `"微信小程序解包工具"` [main.go:22]().
- **`Width` & `Height`**: Sets the initial desktop window dimensions to `1024` pixels wide and `768` pixels high [main.go:23-24]().
- **`AssetServer`**: Configures the asset server using `assetserver.Options`, pointing to the embedded `assets` filesystem (`embed.FS`) so the frontend can be rendered locally inside the Wails webview [main.go:25-27]().

Sources: [main.go:21-32]()

---

## Startup Lifecycle and Service Binding

The Wails runtime hooks into backend services through explicit lifecycle callbacks and method bindings [main.go:28-31]().

- **`OnStartup`**: Configured as `app.startup`, this lifecycle callback is invoked immediately after the Wails runtime initializes and the webview window finishes creating [main.go:28](). It initializes background state and context handlers.
- **`Bind`**: Accepts a slice of interface values (`[]interface{}{app}`) that exposes all exported methods of `AppService` to the frontend via automatically generated JavaScript runtime bindings [main.go:29-31]().

```mermaid
graph TD
  sub2["Runtime Lifecycle and Binding"]
  Start["wails.Run()"] -->|Executes| Startup["app.startup()"]
  Start -->|Registers| Bindings["Bind: []interface{}{app}"]
  Bindings -->|Exposes Methods| Frontend["Vue Frontend Runtime"]
```

Sources: [main.go:21-32]()

---

## Code Entity Mapping

The following diagram bridges natural language concepts from the application architecture to the underlying Go code entities inside `main.go`.

```mermaid
graph LR
  sub3["Natural Language Space to Code Entity Space"]
  NL1["Application Entrypoint"] --> CE1["main.go:main()"]
  NL2["Frontend Asset Embedding"] --> CE2["main.go:assets embed.FS"]
  NL3["Window & Asset Configuration"] --> CE3["main.go:options.App"]
  NL4["Service Binding & Lifecycle"] --> CE4["main.go:Bind & OnStartup"]
```

Sources: [main.go:1-36]()

---

# Page: AppService Backend API

# AppService Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)

</details>



The purpose and scope of this section is to document the Go backend API defined in `app.go`. The `AppService` struct serves as the primary bridge between the Wails runtime/frontend and the core WeChat Mini Program unpacking engine (`wechat`), handling package scanning, item state management via `sync.Map`, unpack orchestration, native dialogs, clipboard operations, system shell interactions, and asynchronous progress event dispatching.

Sources: [app.go:1-185]()

---

## 1. AppService Structure and State Management

The core backend state is encapsulated within the `AppService` struct. It holds a Wails application context (`ctx`) used for runtime operations and a thread-safe `sync.Map` named `items` that maps string UUIDs to pointers of `wechat.WxapkgItem` structs.

```go
type AppService struct {
	ctx   context.Context
	items sync.Map // map[string]*wechat.WxapkgItem
}
```

When the Wails application starts, the `startup` method initializes the context reference. Item states can be dynamically cached or retrieved via push-pull helper methods like `storeItem` and `GetWxapkgItem`.

```go
func NewAppService() *AppService {
	return &AppService{}
}

func (a *AppService) startup(ctx context.Context) {
	a.ctx = ctx
}

func (a *AppService) storeItem(item *wechat.WxapkgItem) *wechat.WxapkgItem {
	a.items.Store(item.UUID, item)
	return item
}

func (a *AppService) GetWxapkgItem(uuid string) *wechat.WxapkgItem {
	if val, ok := a.items.Load(uuid); ok {
		return val.(*wechat.WxapkgItem)
	}
	return nil
}
```

### Architectural Overview: Frontend to Backend Mapping

```mermaid
graph TD
    sub5[""Vue Frontend Layer""] -->|"Wails IPC Binding"| sub6[""AppService struct (app.go)""]
    sub6 -->|"wechat.ScanWxapkgItem"| sub7[""wechat Package""]
    sub6 -->|"sync.Map storage"| sub8[""memory storage""]
    sub6 -->|"runtime.EventsEmit"| sub5

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level mapping of frontend interactions to `AppService` code entities.*

Sources: [app.go:20-45]()

---

## 2. Scanning and Path Resolution

`AppService` exposes methods to discover WeChat mini-program packages across local directories and fetch platform-specific default paths.

- `GetDefaultPaths()` delegates directly to `wechat.Platform.GetDefaultPaths()` to locate default WeChat data directories on the host operating system.
- `ScanWxapkgItem(path string, scan bool)` invokes `wechat.ScanWxapkgItem(path, scan)` to parse `.wxapkg` files or directories.
- `generateWxapkgItemDemo()` provides synthetic item sets for testing or mock UI demonstrations when needed.

```go
func (a *AppService) GetDefaultPaths() wechat.PathScanResult {
	return wechat.Platform.GetDefaultPaths()
}

func (a *AppService) ScanWxapkgItem(path string, scan bool) ([]wechat.WxapkgItem, error) {
	return wechat.ScanWxapkgItem(path, scan)
}
```

Sources: [app.go:72-121]()

---

## 3. Unpack Orchestration and Progress Events

Unpacking operations are executed asynchronously to keep the frontend responsive. The `UnpackWxapkgItem` method registers the item in the local `sync.Map` store, instantiates a new `wechat.Unpacker`, and registers a status callback that pushes real-time updates to the frontend.

```go
func (a *AppService) UnpackWxapkgItem(item wechat.WxapkgItem, options wechat.UnpackOptions) {
	itemPtr := a.storeItem(&item)
	ctx := a.ctx
	wechat.NewUnpacker(itemPtr, &options).UnpackWithStatusCallback(func(item *wechat.WxapkgItem) {
		a.items.Store(item.UUID, item)
		runtime.EventsEmit(ctx, "unpack:progress-changed", item.UUID)
	})
}
```

### Unpack Event Data Flow

```mermaid
sequenceDiagram
    participant FE as "Vue Frontend"
    participant AS as "AppService (app.go)"
    participant UN as "wechat.Unpacker"

    FE->>AS: UnpackWxapkgItem(item, options)
    AS->>AS: storeItem() -> sync.Map
    AS->>UN: NewUnpacker().UnpackWithStatusCallback()
    loop Unpack Progress
        UN->>AS: Status Callback (item *WxapkgItem)
        AS->>AS: items.Store(uuid, item)
        AS->>FE: runtime.EventsEmit(ctx, "unpack:progress-changed", uuid)
        FE->>AS: GetWxapkgItem(uuid) (pull state)
    end
```
*Figure 2: Sequence and data flow for asynchronous unpack operations and progress event propagation.*

Sources: [app.go:127-134]()

---

## 4. System Integration and Utilities

`AppService` provides standard desktop integration features via Wails runtime bindings and direct OS execution primitives:

- **Dialogs**: `OpenDirectoryDialog` and `OpenFileDialog` wrap `runtime.OpenDirectoryDialog` and `runtime.OpenFileDialog`, automatically validating path existence before opening modal windows.
- **Clipboard**: `ClipboardSetText` wraps `runtime.ClipboardSetText`.
- **Shell Openers**: `OpenUrl` invokes `runtime.BrowserOpenURL`, while `OpenPath` uses `os/exec` to open files or directories with the native platform file manager (`explorer` on Windows, `open` on macOS, `xdg-open` on Linux).
- **Save Path Computation**: `ComputeSavePath` calculates the default output extraction directory by appending `_unpacked` to the sanitized base name of a `.wxapkg` file path.

```go
func (a *AppService) OpenDirectoryDialog(title string, root string) (string, error) {
	if _, err := os.Stat(root); os.IsNotExist(err) {
		root = ""
	}
	return runtime.OpenDirectoryDialog(a.ctx, runtime.OpenDialogOptions{
		Title:            title,
		DefaultDirectory: root,
	})
}

func (a *AppService) OpenPath(path string) error {
	if path == "" {
		return errors.New("this path is empty")
	}
	var opener = map[string]string{
		"windows": "explorer",
		"darwin":  "open",
		"linux":   "xdg-open",
	}
	cmd, ok := opener[goruntime.GOOS]
	if !ok {
		return fmt.Errorf("unsupported OS: %s", goruntime.GOOS)
	}
	return exec.Command(cmd, path).Start()
}

func (a *AppService) ComputeSavePath(outputDir string, wxapkgPath string) string {
	absDir, err := filepath.Abs(outputDir)
	if err != nil {
		return outputDir
	}
	baseName := filepath.Base(wxapkgPath)
	ext := filepath.Ext(baseName)
	if ext != "" {
		baseName = baseName[:len(baseName)-len(ext)]
	}
	return filepath.Join(absDir, baseName+"_unpacked")
}
```

Sources: [app.go:47-70], [app.go:123-125], [app.go:144-176]()

---

## 5. Application Metadata

Simple property accessors expose build versioning and repository details to the frontend:

```go
func (a *AppService) Version() string {
	return version
}

func (a *AppService) Github() string {
	return github
}
```

Sources: [app.go:136-142]()

---

# Page: Frontend–Backend Bindings and Events

# Frontend–Backend Bindings and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/wailsjs/go/main/AppService.d.ts](frontend/wailsjs/go/main/AppService.d.ts)
- [frontend/wailsjs/go/main/AppService.js](frontend/wailsjs/go/main/AppService.js)
- [frontend/wailsjs/go/models.ts](frontend/wailsjs/go/models.ts)
- [frontend/wailsjs/runtime/runtime.d.ts](frontend/wailsjs/runtime/runtime.d.ts)
- [frontend/wailsjs/runtime/runtime.js](frontend/wailsjs/runtime/runtime.js)

</details>



This page documents the mechanism by which the Vue 3 frontend communicates with the Go backend in `wxapkg`. It covers the auto-generated Wails IPC bindings (`AppService.js` and `AppService.d.ts`), the strongly typed data models (`models.ts`), and the Wails runtime event channel used for asynchronous progress reporting during package unpacking.

---

## 1. Generated IPC Bindings (`AppService.js` and `AppService.d.ts`)

During development or build processes, the Wails CLI inspects the Go backend service methods exposed by `AppService` and auto-generates bridge code in `frontend/wailsjs/go/main/`. These generated files establish the asynchronous RPC channel bridging the frontend JavaScript environment to Go native functions via `window['go']['main']['AppService']`.

The TypeScript definition file `frontend/wailsjs/go/main/AppService.d.ts` provides strict typing for all backend capabilities:
- **Clipboard & Dialogs**: `ClipboardSetText`, `OpenDirectoryDialog`, `OpenFileDialog`, `OpenPath`, `OpenUrl` [frontend/wailsjs/go/main/AppService.d.ts:6-22]().
- **Path & Item Management**: `ComputeSavePath`, `GetDefaultPaths`, `GetWxapkgItem`, `ScanWxapkgItem` [frontend/wailsjs/go/main/AppService.d.ts:8-24]().
- **Unpacking**: `UnpackWxapkgItem` [frontend/wailsjs/go/main/AppService.d.ts:26-26]().
- **Metadata**: `Github`, `Version` [frontend/wailsjs/go/main/AppService.d.ts:14-28]().

The corresponding JavaScript implementation `frontend/wailsjs/go/main/AppService.js` exports ES6 wrapper functions that resolve to promises returning data from the underlying Go runtime:

```javascript
export function UnpackWxapkgItem(arg1, arg2) {
  return window['go']['main']['AppService']['UnpackWxapkgItem'](arg1, arg2);
}
```
*Cited from: [frontend/wailsjs/go/main/AppService.js:45-47]()*

### Diagram: IPC Binding Invocation Flow

```mermaid
graph TD
  VueComponent["Vue Component (App.vue / UnpackDialog.vue)"] -->|Calls function| JSBinding["AppService.js (UnpackWxapkgItem)"]
  JSBinding -->|Invokes native IPC| WailsRuntime["window['go']['main']['AppService']['UnpackWxapkgItem']"]
  WailsRuntime -->|Executes method| GoBackend["Go Backend (AppService.UnpackWxapkgItem)"]

  style VueComponent fill:#fff,stroke:#333,stroke-width:1px
  style JSBinding fill:#fff,stroke:#333,stroke-width:1px
  style WailsRuntime fill:#fff,stroke:#333,stroke-width:1px
  style GoBackend fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `frontend/wailsjs/go/main/AppService.d.ts`, `frontend/wailsjs/go/main/AppService.js`

---

## 2. Strongly Typed Data Models (`models.ts`)

To maintain type safety across the IPC boundary, `frontend/wailsjs/go/models.ts` declares TypeScript classes that mirror Go structs defined in the backend. Each model implements a static `createFrom` helper and a constructor capable of hydrating JSON payloads or plain JavaScript objects.

Key models include:
- `wechat.WxapkgItem`: Represents a discovered Mini Program package or directory, containing tracking attributes like `UUID`, `WxId`, `Location`, `EncryptKey`, and real-time unpacking progress fields (`UnpackStatus`, `UnpackProgress`, `UnpackErrorMessage`) [frontend/wailsjs/go/models.ts:58-96]().
- `wechat.UnpackOptions`: Configures extraction parameters such as `EnableDecrypt`, beautification flags (`EnableJsBeautify`, `EnableHtmlBeautify`, `EnableJsonBeautify`), `OutputDir`, and `SavePath` [frontend/wailsjs/go/models.ts:36-57]().
- `wechat.PathScanResult`: Bundles discovered system paths (`Paths`) alongside diagnostic scanning logs (`Logs`) [frontend/wailsjs/go/models.ts:20-35]().
- `main.FileFilter`: Defines file extension filters (`DisplayName`, `Pattern`) used in native file selection dialogs [frontend/wailsjs/go/models.ts:1-16]().

```typescript
export namespace wechat {
    export class UnpackOptions {
        EnableDecrypt: boolean;
        EnableJsBeautify: boolean;
        EnableHtmlBeautify: boolean;
        EnableJsonBeautify: boolean;
        OutputDir: string;
        SavePath: string;
        // ... constructor and createFrom methods ...
    }
}
```
*Cited from: [frontend/wailsjs/go/models.ts:36-57]()*

Sources: `frontend/wailsjs/go/models.ts`

---

## 3. Runtime Event Channel and Progress Updates

While standard request-response operations use the `AppService` bindings, long-running batch operations like package decryption and unpacking require asynchronous push notifications from the Go backend to the frontend. This is implemented via the Wails runtime event channel (`frontend/wailsjs/runtime/runtime.d.ts`).

The frontend subscribes to unpack progress events using `EventsOn`:
```javascript
import { EventsOn } from '../../wailsjs/runtime/runtime';
```
*Cited from: [frontend/wailsjs/runtime/runtime.d.ts:40-41]()*

### Diagram: Unpack Progress Event Channel Data Flow

```mermaid
sequenceDiagram
  autonumber
  participant VueApp as "App.vue / UnpackDialog.vue"
  participant WailsRuntime as "runtime.d.ts (EventsOn)"
  participant GoEngine as "wechat.Unpacker"
  participant GoBackend as "AppService.UnpackWxapkgItem"

  VueApp->>WailsRuntime: "EventsOn('unpack_progress', callback)"
  VueApp->>GoBackend: "UnpackWxapkgItem(WxapkgItem, UnpackOptions)"
  GoBackend->>GoEngine: "Execute unpacking orchestration"
  loop Progress Update Loop
      GoEngine->>GoBackend: "Invoke progress callback"
      GoBackend->>WailsRuntime: "EventsEmit('unpack_progress', WxapkgItem)"
      WailsRuntime->>VueApp: "Trigger callback(WxapkgItem)"
      VueApp->>VueApp: "Update reactive UI state & progress bar"
  end
  GoBackend-->>VueApp: "Promise resolves"
```

Sources: `frontend/wailsjs/runtime/runtime.d.ts`, `frontend/wailsjs/runtime/runtime.js`

---

# Page: wechat Package: Core Unpacking Engine

# wechat Package: Core Unpacking Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/core.go](wechat/core.go)
- [wechat/util.go](wechat/util.go)

</details>



The `wechat` Go package serves as the core backend engine for discovering, decrypting, parsing, and unpacking WeChat Mini Program `.wxapkg` files. It coordinates the entire extraction pipeline, interfacing with platform-specific system paths and translating binary package structures into readable source code.

For detailed information on specific subsystems, refer to the child sections linked below.

```mermaid
flowchart TB
    subgraph "Core Unpacking Engine (wechat package)"
        direction TB
        A["WxapkgItem\nwechat/core.go:36-53"] --> B["Unpacker\nwechat/core.go:90-97"]
        C["UnpackOptions\nwechat/core.go:27-34"] --> B
        B --> D["analyzeAll()\nwechat/core.go:135-165"]
        D --> E["decryptWxapkgFile()\nwechat/util.go:55-79"]
        D --> F["analyze()\nwechat/core.go:175-254"]
    end
    
    G["Platform Path Scan\nwechat/core.go:79-86"] -.-> A

    Sources: [wechat/core.go:27-97](), [wechat/util.go:55-79]()
```

## Decryption Process

Encrypted `.wxapkg` files utilized by WeChat feature specific magic headers and require key derivation based on the mini program's unique identifier (`wxid`). The engine detects whether a package is encrypted by checking for specific byte markers (`0xBE` and `0xED`) [wechat/core.go:167-173]() and applies a derived key combination of PBKDF2, AES-CBC, and XOR transformations [wechat/util.go:55-79]().

For details, see [Decryption Process](#3.1).

Sources: [wechat/core.go:167-173](), [wechat/util.go:55-79]()

## Unpacking Process

Once decryption is complete (or if the file is already plain text), the `Unpacker` orchestrates the parsing lifecycle [wechat/core.go:90-107](). This involves initializing paths [wechat/core.go:109-133](), analyzing headers and index tables [wechat/core.go:175-254](), avoiding filename collisions via deduplication [wechat/core.go:223-236](), and guarding against path traversal vulnerabilities [wechat/core.go:243-245]().

For details, see [Unpacking Process](#3.2).

Sources: [wechat/core.go:90-254]()

## Code Beautification

To make extracted assets readable, the engine provides optional code beautification capabilities controlled via `UnpackOptions` flags [wechat/core.go:27-34](). These routines format JavaScript, HTML, and JSON files during or after extraction.

For details, see [Code Beautification](#3.3).

Sources: [wechat/core.go:27-34]()

## Platform-Specific Path Detection

The package abstracts host operating systems through the `platform` interface [wechat/core.go:84-86]() to automatically locate default WeChat data and mini program directories on Windows, macOS, and other operating systems, returning results wrapped in `PathScanResult` [wechat/core.go:79-82]().

For details, see [Platform-Specific Path Detection](#3.4).

Sources: [wechat/core.go:79-86]()

---

# Page: Decryption Process

# Decryption Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/core.go](wechat/core.go)

</details>



## Purpose and Scope

This document details the decryption format detection, `wxid`-based key derivation, and decryption algorithm implementation within the `wechat` Go package of the `wxapkg` application. It covers how encrypted WeChat Mini Program package files (`.wxapkg`) are identified via specific binary markers (`0xBE` and `0xED`), how decryption is triggered within the `Unpacker` workflow, and how file structures are validated. For subsequent file extraction and index parsing, see [Unpacking Process](#3.2).

Sources: `[wechat/core.go:135-173]()`

## Encryption Format Detection

When processing `.wxapkg` files, the backend engine inspects the binary content to determine if the package is already decrypted or requires decryption using the provided `EncryptKey` (`wxid`). 

The helper method `isDecryptedWxapkgFile` verifies specific marker bytes at fixed offsets in the file header. A decrypted file must contain the first marker `0xBE` at index `0` and a last marker `0xED` at index `13`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Check Encrypted Status"]
        B["Validate Header Markers"]
    end

    subgraph "CodeEntitySpace"
        C["wechat.Unpacker.analyzeAll()\nwechat/core.go:135-165"]
        D["wechat.Unpacker.isDecryptedWxapkgFile()\nwechat/core.go:167-173"]
    end

    A --> C
    C --> D
    D -->|"data[0] == 0xBE && data[13] == 0xED"| E["Proceed to analyze()"]
    D -->|"Markers missing"| F["Trigger decryptWxapkgFile()"]
```

Sources: `[wechat/core.go:135-173]()`

## Decryption Pipeline and Implementation

The decryption pipeline is embedded within the `analyzeAll` method of the `Unpacker` struct. If a file fails the `isDecryptedWxapkgFile` check, the engine validates whether `EnableDecrypt` is enabled and ensures that an `EncryptKey` (`wxid`) conforming to the regular expression `^wx[0-9a-f]{16}$` is provided.

```mermaid
flowchart TD
    subgraph "DecryptionWorkflow"
        Start["Read .wxapkg File Data\nwechat/core.go:137"] --> CheckDecrypted["isDecryptedWxapkgFile()\nwechat/core.go:167-173"]
        CheckDecrypted -->|"True"| Analyze["analyze()\nwechat/core.go:175-254"]
        CheckDecrypted -->|"False"| CheckFlag["Check EnableDecrypt & EncryptKey\nwechat/core.go:143-148"]
        CheckFlag --> Decrypt["decryptWxapkgFile(EncryptKey, fileData)\nwechat/core.go:150"]
        Decrypt --> Analyze
    end
```

Sources: `[wechat/core.go:17-18](), [wechat/core.go:135-173]()`

## Header and Index Structure Verification

Once the data is verified or decrypted, `analyze` reads the binary header using big-endian byte order (`binary.BigEndian`). The header structure consists of:

- **First Marker**: `1` byte (`0xBE`)
- **Info1**: `4` bytes (`uint32`)
- **Index Info Length**: `4` bytes (`uint32`)
- **Body Info Length**: `4` bytes (`uint32`)
- **Last Marker**: `1` byte (`0xED`)
- **File Count**: `4` bytes (`uint32`)

If `firstMark != 0xBE` or `lastMark != 0xED`, the parser returns an error indicating an illegal file structure.

Sources: `[wechat/core.go:175-194]()`

---

# Page: Unpacking Process

# Unpacking Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/core.go](wechat/core.go)
- [wechat/util.go](wechat/util.go)

</details>



## Purpose and Scope

This document details the implementation of the `wechat.Unpacker` engine located in `wechat/core.go`. The unpacking subsystem is responsible for initializing the unpacking environment, validating and decrypting package files, parsing the binary header and index tables, performing filename deduplication, enforcing path traversal security guards, and reporting real-time progress via status callbacks and `WxapkgItem` states.

Sources: [wechat/core.go:1-108]()

---

## Unpacker Lifecycle

The `Unpacker` lifecycle manages the transition from raw scan items to fully parsed file structures ready for extraction. The lifecycle is orchestrated via `NewUnpacker`, `Unpacker.init()`, and `Unpacker.analyzeAll()`.

```mermaid
flowchart TD
    subgraph "Lifecycle Flow"
        A["NewUnpacker(item, options)"] --> B["Unpacker.init()"]
        B --> C["Unpacker.analyzeAll()"]
        C --> D["Decrypt Check (isDecryptedWxapkgFile)"]
        D -- "Encrypted" --> E["decryptWxapkgFile()"]
        D -- "Decrypted" --> F["Unpacker.analyze()"]
        E --> F
    end
```
Sources: [wechat/core.go:99-165]()

### Initialization (`init`)
The `init()` method normalizes the output directory path to an absolute path using `filepath.Abs`. If the item represents a directory (`item.IsDir`), it recursively scans for all files matching `.wxapkg` using `ListFilesWithExtension` [wechat/util.go:40-53](); otherwise, it treats `item.Location` as a single file path [wechat/core.go:109-133]().

Sources: [wechat/core.go:109-133]()

### Analysis (`analyzeAll`)
`analyzeAll()` iterates over all resolved `.wxapkg` file paths, reads the raw file bytes, verifies if decryption is required via `isDecryptedWxapkgFile()`, and invokes `analyze()` to parse file indices [wechat/core.go:135-165]().

Sources: [wechat/core.go:135-165]()

---

## Header and Index Parsing

Each `.wxapkg` file begins with a binary header containing magic numbers, followed by an index table describing individual files contained within the archive.

```mermaid
flowchart TD
    subgraph "analyze()"
        A["Read Header (0xBE, info1, indexInfoLength, bodyInfoLength, 0xED)"] --> B{"Valid Magic Bytes?"}
        B -- "No" --> C["Return Error"]
        B -- "Yes" --> D["Read fileCount (max 102400)"]
        D --> E["Loop fileCount index entries"]
        E --> F["Read nameLen & nameBytes"]
        F --> G["Read offset & size"]
    end
```
Sources: [wechat/core.go:175-254]()

### Header Structure Validation
The method `analyze` reads the binary header fields using `binary.Read` in `binary.BigEndian` order [wechat/core.go:175-194](). 
- `firstMark`: `uint8` (expected `0xBE`) [wechat/core.go:172]()
- `info1`: `uint32` [wechat/core.go:181]()
- `indexInfoLength`: `uint32` [wechat/core.go:182]()
- `bodyInfoLength`: `uint32` [wechat/core.go:183]()
- `lastMark`: `uint8` (expected `0xED`) [wechat/core.go:172]()

If `firstMark != 0xBE` or `lastMark != 0xED`, parsing aborts with an error [wechat/core.go:192-194]().

Sources: [wechat/core.go:175-194]()

### Index Table Parsing and Limits
After validating the header, `fileCount` is read [wechat/core.go:196-197](). The parser enforces safety limits:
- Maximum file count: `102,400` [wechat/core.go:198-200]()
- Maximum file name length: `1,024` bytes [wechat/core.go:208-210]()
- Maximum file size per entry: `10 MB` [wechat/core.go:246-248]()

Sources: [wechat/core.go:196-254]()

---

## Filename Deduplication and Path Traversal Guards

To prevent collisions and security vulnerabilities during file extraction, `Unpacker.analyze` implements filename deduplication and path traversal checks.

```mermaid
flowchart TD
    subgraph "Security and Deduplication"
        A["Parsed File Item"] --> B{"fileNameMap[name] exists?"}
        B -- "Yes" --> C["Append suffix (-1, -2, etc.)"]
        B -- "No" --> D["Register in fileNameMap"]
        C --> D
        D --> E["Compute absolute savePath"]
        E --> F{"HasPrefix(savePath, UnpackSavePath)?"}
        F -- "No" --> G["Error: Directory Traversal Detected"]
        F -- "Yes" --> H["Accept File Item Structure"]
    end
```
Sources: [wechat/core.go:222-245]()

- **Filename Deduplication**: If a filename already exists in `u.fileNameMap`, the unpacker inserts a numeric suffix (e.g., `a.txt` becomes `a-1.txt`, preserving file extensions) [wechat/core.go:222-235]().
- **Path Traversal Protection**: The target path is joined with `u.item.UnpackSavePath` and converted to an absolute path via `filepath.Abs`. It then verifies that `strings.HasPrefix(item.savePath, u.item.UnpackSavePath)` holds true to prevent arbitrary file write vulnerabilities [wechat/core.go:237-245]().

Sources: [wechat/core.go:222-249]()

---

## Progress Callbacks and Status Types

Unpack status and progress are tracked via `StatusType` constants and updated across the `WxapkgItem` lifecycle.

```mermaid
flowchart TD
    subgraph "Status and Progress"
        A["StatusTypeRunning"] --> B["IncreaseProgress()"]
        B --> C["Update UnpackCurrent / UnpackTotal / UnpackProgress"]
        C --> D{"Success or Error?"}
        D -- "Success" --> E["StatusTypeFinished"]
        D -- "Error" --> F["SetErrorState() -> StatusTypeError"]
    end
```
Sources: [wechat/core.go:19-67]()

### Status Types
Defined as string types in `wechat/core.go`:
- `StatusTypeRunning`: `"running"` [wechat/core.go:22]()
- `StatusTypeFinished`: `"finished"` [wechat/core.go:23]()
- `StatusTypeError`: `"error"` [wechat/core.go:24]()

### Progress Tracking Methods
- `SetErrorState(msg string)`: Sets `UnpackErrorMessage` and transitions `UnpackStatus` to `StatusTypeError` [wechat/core.go:55-58]().
- `IncreaseProgress(currentFile string)`: Increments `UnpackCurrent`, updates `UnpackCurrentFile`, and recalculates `UnpackProgress` percentage [wechat/core.go:60-66]().

Sources: [wechat/core.go:19-67]()

---

# Page: Code Beautification

# Code Beautification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/beautify.go](wechat/beautify.go)

</details>



## Overview

The Code Beautification module in `wechat/beautify.go` enhances the readability of extracted mini program files by automatically formatting JSON, HTML, and JavaScript code. This component processes raw file contents extracted from `.wxapkg` archives to ensure that structured assets conform to clean formatting standards.

Sources: [wechat/beautify.go:1-58]()

## Beautification Process

```mermaid
flowchart TD
    RawData["RawFileBytes"] --> CheckType{"DetermineExtension"}
    CheckType -->|".json"| JsonPath["wechat.PrettyJson"]
    CheckType -->|".html"| HtmlPath["wechat.PrettyHtml"]
    CheckType -->|".js"| JsPath["wechat.PrettyJavaScript"]
    CheckType -->|"Other"| PassThrough["UnmodifiedBytes"]
    JsonPath --> BeautifiedData["BeautifiedBytes"]
    HtmlPath --> BeautifiedData
    JsPath --> BeautifiedData
    PassThrough --> FinalWrite["OutputFileWriter"]
    BeautifiedData --> FinalWrite
```

The beautification workflow inspects file byte arrays and routes them through specialized formatting pipelines depending on their file type. If a formatting error occurs or the file type is unsupported, the raw content is preserved.

Sources: [wechat/beautify.go:16-45]()

## Supported File Types

The beautifier relies on three external Go libraries to handle specific syntax rules:

| File Type | Extension | Function | Library |
|-----------|-----------|----------|---------|
| JSON      | `.json`   | `PrettyJson` | `github.com/tidwall/pretty` [wechat/beautify.go:9]() |
| HTML      | `.html`   | `PrettyHtml` | `github.com/yosssi/gohtml` [wechat/beautify.go:10]() |
| JavaScript| `.js`     | `PrettyJavaScript` | `github.com/ditashi/jsbeautifier-go/jsbeautifier` [wechat/beautify.go:8]() |

Sources: [wechat/beautify.go:8-10]()

## Implementation Details

```mermaid
classDiagram
    class BeautifyModule {
        +Regexp regScriptInHtml
        +JsOptions jsOptions
        +PrettyJson(data []byte) []byte
        +PrettyHtml(data []byte) []byte
        +PrettyJavaScript(data []byte) []byte
        +countLeadingSpaces(data []byte) int
    }
    class PrettyJson {
        <<function>>
    }
    class PrettyHtml {
        <<function>>
    }
    class PrettyJavaScript {
        <<function>>
    }
    BeautifyModule --> PrettyJson: "calls pretty.Pretty"
    BeautifyModule --> PrettyHtml: "calls gohtml.FormatBytes & jsbeautifier"
    BeautifyModule --> PrettyJavaScript: "calls jsbeautifier.Beautify"
```

### JSON Beautification

JSON formatting is handled by `PrettyJson`, which invokes `pretty.Pretty` to adjust indentation, line breaks, and spacing [wechat/beautify.go:16-18]().

```go
func PrettyJson(data []byte) []byte {
	return pretty.Pretty(data)
}
```

Sources: [wechat/beautify.go:16-18]()

### HTML Beautification

HTML beautification (`PrettyHtml`) normalizes markup structure and formats any inline `<script>` tags found within the document [wechat/beautify.go:20-35](). 

1. Trims leading whitespace and formats the raw HTML via `gohtml.FormatBytes` [wechat/beautify.go:21]().
2. Scans for script blocks using `regScriptInHtml` [wechat/beautify.go:13](), [wechat/beautify.go:22]().
3. Computes leading spaces using `countLeadingSpaces` to preserve relative indentation [wechat/beautify.go:23](), [wechat/beautify.go:47-58]().
4. Formats extracted JavaScript code using `jsbeautifier.Beautify` and reinserts it into the HTML structure [wechat/beautify.go:28-31]().

Sources: [wechat/beautify.go:13](), [wechat/beautify.go:20-35](), [wechat/beautify.go:47-58]()

### JavaScript Beautification

JavaScript files and embedded script blocks are processed by `PrettyJavaScript` [wechat/beautify.go:37-45](). It strips leading/trailing whitespace and runs `jsbeautifier.Beautify` with default configuration options (`jsOptions`) [wechat/beautify.go:14](), [wechat/beautify.go:38-39](). If beautification fails, it safely falls back to the original byte slice [wechat/beautify.go:40-42]().

Sources: [wechat/beautify.go:14](), [wechat/beautify.go:37-45]()

## Error Handling and Fallbacks

The functions in `wechat/beautify.go` emphasize non-destructive output:
- `PrettyJavaScript` checks error returns from `jsbeautifier.Beautify` and returns unmodified data if formatting fails [wechat/beautify.go:40-42]().
- `PrettyHtml` checks error returns before replacing script blocks, keeping original script text intact on error [wechat/beautify.go:29-32]().

Sources: [wechat/beautify.go:29-32](), [wechat/beautify.go:40-42]()

---

# Page: Platform-Specific Path Detection

# Platform-Specific Path Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/core_macos.go](wechat/core_macos.go)
- [wechat/core_other.go](wechat/core_other.go)
- [wechat/core_windows.go](wechat/core_windows.go)

</details>



## Purpose and Scope

The platform-specific path detection subsystem within the `wechat` package is responsible for automatically locating WeChat Mini Program (`.wxapkg`) package directories across different operating systems. Because WeChat stores its mini-program data in vastly different locations on Windows and macOS—and relies on system-specific mechanisms like the Windows Registry or container paths—the codebase utilizes Go build tags (`//go:build`) to decouple platform implementations. 

This page details how `GetDefaultPaths` is implemented for Windows (`wechat/core_windows.go`), macOS (`wechat/core_macos.go`), and fallback operating systems (`wechat/core_other.go`), as well as how diagnostic logs are returned via `PathScanResult`.

Sources: [wechat/core_macos.go:1-71](), [wechat/core_windows.go:1-82](), [wechat/core_other.go:1-11]()

## Platform Abstraction and Build Tags

The backend invokes `newPlatform()` to instantiate a platform-specific struct implementing default path discovery. Conditional compilation directives ensure that only the relevant platform file is compiled for the target operating system.

```mermaid
classDiagram
    class platform {
        <<interface>>
        +GetDefaultPaths() PathScanResult
    }
    
    class windowsPlatform {
        +GetDefaultPaths() PathScanResult
    }
    
    class macosPlatform {
        +GetDefaultPaths() PathScanResult
    }
    
    class otherPlatform {
        +GetDefaultPaths() PathScanResult
    }
    
    platform <|-- windowsPlatform : "//go:build windows"
    platform <|-- macosPlatform : "//go:build darwin"
    platform <|-- otherPlatform : "//go:build !darwin && !windows"
```

Sources: [wechat/core_macos.go:1-14](), [wechat/core_windows.go:1-16](), [wechat/core_other.go:1-7]()

## Windows Implementation (`core_windows.go`)

On Windows, `windowsPlatform.GetDefaultPaths()` checks three primary locations: the modern WeChat v4 root applet directory, the legacy WeChat v3 file save path retrieved from the Windows Registry, and multi-user applet subdirectories.

```mermaid
flowchart TD
    A["GetDefaultPaths()"] --> B["Check WeChat v4 Root Path"]
    B --> C["Check Windows Registry for WeChat v3 FileSavePath"]
    C --> D["Scan WeChat v4 Multi-User Directory"]
    D --> E["Return PathScanResult"]
    
    subD["Registry Lookup"]
    C -->|Success| F["Read HKCU\\Software\\Tencent\\WeChat"]
    F --> G["Resolve 'MyDocument' or Custom Path"]
    G --> H["Append 'WeChat Files'"]
```

### Execution Steps
1. **WeChat v4 Root Path**: Queries `os.UserConfigDir()` combined with `Tencent/xwechat/radium/Applet/packages` [wechat/core_windows.go:25-32]().
2. **WeChat v3 Registry Path**: Opens `HKCU\Software\Tencent\WeChat` using `golang.org/x/sys/windows/registry` to read `FileSavePath` [wechat/core_windows.go:34-40](). If the value is `"MyDocument:"`, it resolves to the user's `Documents` folder and appends `WeChat Files` [wechat/core_windows.go:44-47]().
3. **WeChat v4 Multi-User Path**: Iterates through subdirectories under `Tencent/xwechat/radium/users/`, checking each user's `applet/packages` folder [wechat/core_windows.go:57-79]().

Sources: [wechat/core_windows.go:18-82]()

## macOS Implementation (`core_macos.go`)

On macOS, `macosPlatform.GetDefaultPaths()` targets sandbox container paths associated with `com.tencent.xinWeChat`.

```mermaid
flowchart TD
    A["GetDefaultPaths()"] --> B["Check WeChat v3 Container Path"]
    B --> C["Check WeChat v4 Container Path"]
    C --> D["Scan WeChat v4 Multi-User Containers"]
    D --> E["Return PathScanResult"]
    
    subV4["Multi-User Scan"]
    D -->|ReadDir| F["Library/Containers/.../radium/users"]
    F --> G["Check each entry/applet/packages"]
```

### Execution Steps
1. **WeChat v3 Container**: Checks `Library/Containers/com.tencent.xinWeChat/Data/.wxapplet/packages` relative to the user home directory [wechat/core_macos.go:22-35]().
2. **WeChat v4 Container**: Checks `Library/Containers/com.tencent.xinWeChat/Data/Documents/app_data/radium/Applet/packages` [wechat/core_macos.go:38-44]().
3. **WeChat v4 Multi-User Containers**: Inspects `Library/Containers/com.tencent.xinWeChat/Data/Documents/app_data/radium/users` for individual user profiles containing `applet/packages` [wechat/core_macos.go:47-68]().

Sources: [wechat/core_macos.go:16-71]()

## Fallback Implementation (`core_other.go`)

For unsupported operating systems (such as Linux or FreeBSD), `otherPlatform.GetDefaultPaths()` is selected via the negative build tag `//go:build !darwin && !windows`. It returns an empty `PathScanResult` with no discovered paths or logs.

Sources: [wechat/core_other.go:1-11]()

## PathScanResult Logs and Diagnostics

Each platform implementation utilizes a `strings.Builder` closure named `log` to record step-by-step detection outcomes. Successes and failures are formatted with explicit status banners (`【成功】` and `【失败】`) accompanied by target paths or registry keys.

```mermaid
sequenceDiagram
    participant Caller as "AppService"
    participant Platform as "windowsPlatform / macosPlatform"
    participant Builder as "strings.Builder"
    
    Caller->>Platform: GetDefaultPaths()
    Platform->>Builder: log("1. 【成功】检测微信 v4 - 成功...")
    Platform->>Builder: log("2. 【失败】检测微信 v3 - 目录不存在...")
    Platform-->>Caller: PathScanResult{Paths: [...] , Logs: Builder.String()}
```

The resulting `PathScanResult` struct contains:
- `Paths` (`[]string`): A slice of absolute directory paths confirmed to exist on disk.
- `Logs` (`string`): Human-readable diagnostics displayed in the frontend Scan Dialog.

Sources: [wechat/core_macos.go:16-71](), [wechat/core_windows.go:18-82]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.vue](frontend/src/App.vue)
- [frontend/src/main.ts](frontend/src/main.ts)

</details>



The frontend application provides a modern, responsive graphical user interface for the `wxapkg` desktop tool. Built using **Vue 3**, **TypeScript**, and **PrimeVue**, the frontend runs inside the Wails webview container and communicates seamlessly with the Go backend via generated TypeScript bindings (`wailsjs/go/main/AppService`) and runtime event subscriptions (`window.runtime.EventsOn`) [frontend/src/App.vue:1-214](), [frontend/src/main.ts:1-17]().

```mermaid
graph TD
    sub5["Bootstrap"]
    sub5 --> mainTS["main.ts"]
    mainTS --> appVue["App.vue"]

    sub6["Core Components"]
    appVue --> scanDlg["ScanDialog.vue"]
    appVue --> unpackDlg["UnpackDialog.vue"]
    appVue --> settingsDlg["SettingsDialog.vue"]

    sub7["UI Framework"]
    appVue --> primeTable["PrimeVue DataTable"]
    appVue --> primeToast["PrimeVue Toast"]

    style mainTS fill:#fff,stroke:#333,stroke-width:2px
    style appVue fill:#fff,stroke:#333,stroke-width:2px
    style scanDlg fill:#fff,stroke:#333,stroke-width:2px
    style unpackDlg fill:#fff,stroke:#333,stroke-width:2px
    style settingsDlg fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 4.1: High-level Vue component structure bridging entry bootstrap to dashboard shell and modals.*

Sources: `frontend/src/App.vue:1-15`, `frontend/src/main.ts:1-18`

---

## Application Bootstrap and Styling Layer

The application entry point is managed by `frontend/src/main.ts`, which initializes the Vue instance, mounts `App.vue` to the DOM root, and registers essential UI libraries including PrimeVue components, global tooltip directives, and Toast notification services [frontend/src/main.ts:1-17]().

Global styling assets—including custom fonts (`fonts.css`), base application layouts (`style.css`), and PrimeIcons (`primeicons.css`)—are bundled directly into the frontend entry point [frontend/src/main.ts:7-9]().

Sources: `frontend/src/main.ts:1-17`

---

## Component Architecture Overview

The frontend architecture separates concerns into a central dashboard shell (`App.vue`) and discrete modal dialog components for specific user workflows.

```mermaid
sequenceDiagram
    participant Vue as "App.vue"
    participant Wails as "window.runtime"
    participant Go as "AppService"

    Go-->>Wails: "EventUnpackProgress (uuid)"
    Wails-->>Vue: "processProgress(uuid)"
    Vue->>Go: "GetWxapkgItem(uuid)"
    Go-->>Vue: "WxapkgItem data"
    Vue->>Vue: "Update wxapkgItems state & trigger Toast"
```
*Figure 4.2: Sequence flow between backend unpack events and frontend reactive state updates.*

Sources: `frontend/src/App.vue:169-213`

### 1. Main Dashboard (`App.vue`)
The central dashboard shell manages the state of scanned mini programs (`WxapkgItem[]`), search filtering, output directory preference persistence, table rendering via PrimeVue, progress event handling, and notification dispatching [frontend/src/App.vue:32-209]().
* For details, see [Main Dashboard (App.vue)](#4.1).

### 2. Scan Dialog (`ScanDialog.vue`)
Provides controls for discovering WeChat mini program packages, supporting both automated platform path detection and manual directory/file specification [frontend/src/App.vue:3]().
* For details, see [Scan Dialog](#4.2).

### 3. Unpack Dialog (`UnpackDialog.vue`)
Manages the extraction wizard across multiple stages (`config`, `progress`, `complete`, `error`), allowing users to configure `UnpackOptions`, supply decryption keys, and select custom save directories [frontend/src/App.vue:9]().
* For details, see [Unpack Dialog](#4.3).

### 4. Settings and Styling (`SettingsDialog.vue`)
Encapsulates application configuration options, preferences, and modal interactions alongside the global stylesheet and asset layers [frontend/src/App.vue:10]().
* For details, see [Settings and Styling](#4.4).

Sources: `frontend/src/App.vue:1-214`, `frontend/src/main.ts:1-18`

---

# Page: Main Dashboard (App.vue)

# Main Dashboard (App.vue)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.vue](frontend/src/App.vue)
- [frontend/src/entries/entries.ts](frontend/src/entries/entries.ts)
- [frontend/src/entries/util.ts](frontend/src/entries/util.ts)

</details>



### Purpose and Scope
This section documents the technical implementation of the root application shell component, `frontend/src/App.vue` [frontend/src/App.vue:1-216](). It serves as the primary user interface coordinator for the `wxapkg` desktop application, managing item listings, real-time search filtering, output directory preference persistence, asynchronous background event routing via the Wails runtime, and toast notifications.

Sources: `frontend/src/App.vue` [frontend/src/App.vue:1-216]()

---

## 1. Search and Filtering
The main dashboard provides reactive filtering over loaded WeChat Mini Program package records (`WxapkgItem[]`). User input in the search bar updates the `search` reactive reference, which triggers a computed property `filteredItems` to evaluate matches against package identifiers (`WxId`) or file locations (`Location`) [frontend/src/App.vue:32-50]().

```typescript
const filteredItems = computed(() => {
  if (!search.value.trim()) return wxapkgItems.value
  const queryStr = search.value.toLowerCase().trim()
  return wxapkgItems.value.filter(item =>
    item.WxId.toLowerCase().includes(queryStr) ||
    item.Location.toLowerCase().includes(queryStr)
  )
})
```

Sources: `frontend/src/App.vue` [frontend/src/App.vue:32-50]()

---

## 2. Output-Directory Preference Persistence
To maintain user convenience across application restarts, output directory settings are serialized and persisted directly to browser `localStorage` using a versioned storage key `wxapkg:output-directory:preference:v1` [frontend/src/App.vue:27-27]().

The persistence layer relies on two primary routines:
- `loadOutputDirectoryPreference()`: Reads and parses stored JSON from `localStorage`, safely falling back to empty strings upon corruption or absence [frontend/src/App.vue:87-98]().
- `persistOutputDirectoryPreference()`: Serializes `defaultOutputDir` and `lastOutputDir` into JSON format and commits them to `localStorage` [frontend/src/App.vue:100-106]().

```mermaid
graph TD
    A["loadOutputDirectoryPreference()"] --> B["localStorage.getItem()"]
    B --> C{"Parsed Successfully?"}
    C -->|Yes| D["Assign defaultOutputDir & lastOutputDir"]
    C -->|No| E["Fallback to Empty Strings"]
    
    F["handleOutputDirSelected() / saveDefaultOutputDir()"] --> G["persistOutputDirectoryPreference()"]
    G --> H["localStorage.setItem()"]

    sub:Sources
    %% Sources: frontend/src/App.vue [frontend/src/App.vue:87-114], frontend/src/App.vue [frontend/src/App.vue:116-135]
```
Sources: `frontend/src/App.vue` [frontend/src/App.vue:27-27](), `frontend/src/App.vue` [frontend/src/App.vue:87-114](), `frontend/src/App.vue` [frontend/src/App.vue:116-135]()

---

## 3. Progress Event Handling and Toast Notifications
Asynchronous unpacking jobs triggered on the Go backend emit progress updates through Wails runtime events. `App.vue` subscribes to `EventUnpackProgress` upon component mounting (`onMounted`) and unbinds the listener on teardown (`onBeforeUnmount`) [frontend/src/App.vue:202-213]().

The event channel streams a package UUID string [frontend/src/App.vue:204-206](), prompting `processProgress(uuid)` to fetch the latest state from the backend via `AppService.GetWxapkgItem(uuid)` [frontend/src/App.vue:169-170](). 

```mermaid
sequenceDiagram
    participant WailsRuntime as "window.runtime"
    participant AppVue as "App.vue (processProgress)"
    participant AppService as "AppService (Go Backend)"
    participant Toast as "useAppToast()"

    WailsRuntime->>AppVue: "EventsOn(EventUnpackProgress, uuid)"
    AppVue->>AppService: "GetWxapkgItem(uuid)"
    AppService-->>AppVue: "WxapkgItem data"
    AppVue->>AppVue: "Update wxapkgItems state array"
    alt UnpackStatus == Finished (First time)
        AppVue->>Toast: "toast.info('解包完成', ...)"
    else UnpackStatus == Error (First time)
        AppVue->>Toast: "toast.error('解包失败', ...)"
    end

    sub:Sources
    %% Sources: frontend/src/App.vue [frontend/src/App.vue:169-200], frontend/src/entries/entries.ts [frontend/src/entries/entries.ts:14-14]
```

To prevent duplicate alert spamming, notified UUIDs are tracked using a local `Set<string>` named `notifiedUuids` [frontend/src/App.vue:167-167](). Toast messages are constructed via the `useAppToast()` utility wrapper [frontend/src/App.vue:34-34] over PrimeVue's toast service [frontend/src/util.ts:6-28]().

Sources: `frontend/src/App.vue` [frontend/src/App.vue:34-34](), `frontend/src/App.vue` [frontend/src/App.vue:167-213](), `frontend/src/entries/entries.ts` [frontend/src/entries/entries.ts:14-14](), `frontend/src/entries/util.ts` [frontend/src/entries/util.ts:6-28]()

---

# Page: Scan Dialog

# Scan Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ScanDialog.vue](frontend/src/components/ScanDialog.vue)

</details>



## Purpose and Scope

The **Scan Dialog** (`ScanDialog.vue`) is a core modal component within the Vue 3 frontend that enables users to locate and select WeChat Mini Program installation directories, individual `.wxapkg` files, or app-specific directories [frontend/src/components/ScanDialog.vue:1-201](). It serves as the bridge between user interaction and package discovery, supporting both automated path detection via backend IPC bindings and manual file/directory specification [frontend/src/components/ScanDialog.vue:62-78, 24-55]().

For information on how the main dashboard consumes the emitted path items, see [Main Dashboard (App.vue)](#4.1). For details on backend path scanning logic, see [Platform-Specific Path Detection](#3.4).

Sources: [frontend/src/components/ScanDialog.vue:1-201]()

---

## Component Architecture and Reactive State

`ScanDialog.vue` is implemented using Vue 3 Composition API (`<script setup>`) [frontend/src/components/ScanDialog.vue:1]() and PrimeVue's `Dialog` component [frontend/src/components/ScanDialog.vue:2](). It manages internal state using reactive references (`ref`) and a model modifier for visibility control [frontend/src/components/ScanDialog.vue:17-22]().

```mermaid
classDiagram
    class ScanDialog {
        +Boolean visible
        +Boolean loading
        +ScanPathItem[] defaultPaths
        +String activeTab
        +PathScanResult scanResult
        +Boolean logsExpanded
        +selectWxapkgFile()
        +selectAppDir()
        +selectInstallDir()
        +selectDefaultPath(path)
        +loadDefaultPaths()
    }
    class ScanPathItem {
        +String path
        +Boolean isInstallDir
    }
    ScanDialog --> ScanPathItem : "emits confirm"
```

### Key Reactive References

| Reference | Type | Description |
|-----------|------|-------------|
| `visible` | `Model<boolean>` | Controls modal visibility via two-way binding (`v-model:visible`) [frontend/src/components/ScanDialog.vue:17]() |
| `loading` | `boolean` | Indicates whether background path detection is currently running [frontend/src/components/ScanDialog.vue:18]() |
| `defaultPaths` | `ScanPathItem[]` | List of automatically detected installation paths [frontend/src/components/ScanDialog.vue:19]() |
| `activeTab` | `'auto' \| 'manual'` | Active navigation tab between automatic and manual selection [frontend/src/components/ScanDialog.vue:20]() |
| `scanResult` | `PathScanResult \| null` | Raw result returned by `AppService.GetDefaultPaths()`, including diagnostic logs [frontend/src/components/ScanDialog.vue:21]() |
| `logsExpanded` | `boolean` | Controls visibility of the detection log pre-block [frontend/src/components/ScanDialog.vue:22]() |

Sources: [frontend/src/components/ScanDialog.vue:17-22]()

---

## Automatic Path Detection Mode

When the modal becomes visible, a watcher triggers `loadDefaultPaths()` which invokes the Go backend service to discover default WeChat storage directories on the host operating system [frontend/src/components/ScanDialog.vue:62-82]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dialog as "ScanDialog.vue"
    participant AppService as "AppService (Go IPC)"
    
    User->>Dialog: Open Scan Dialog
    Dialog->>Dialog: watch(visible) -> loadDefaultPaths()
    Dialog->>AppService: GetDefaultPaths()
    AppService-->>Dialog: Return PathScanResult (Paths, Logs)
    alt Paths found
        Dialog->>Dialog: Populate defaultPaths list
    else No paths found
        Dialog->>Dialog: Switch activeTab to 'manual'
    end
```

### Detection Workflow

1. **Initialization**: `loadDefaultPaths()` sets `loading.value = true`, clears previous results, and defaults `activeTab.value` to `'auto'` [frontend/src/components/ScanDialog.vue:62-66]().
2. **IPC Execution**: Calls `AppService.GetDefaultPaths()` asynchronously [frontend/src/components/ScanDialog.vue:67]().
3. **Result Processing**: Maps returned paths from `PathScanResult.Paths` into `ScanPathItem` instances with `isInstallDir: true` [frontend/src/components/ScanDialog.vue:68-71]().
4. **Fallback Handling**: If `defaultPaths.value.length === 0` upon completion, the component automatically switches `activeTab.value` to `'manual'` to guide the user [frontend/src/components/ScanDialog.vue:74-76]().
5. **Detection Logs**: If `scanResult.Logs` contains diagnostic messages, an expandable log section is rendered, allowing users to inspect path resolution steps or troubleshoot missing directories [frontend/src/components/ScanDialog.vue:122-128]().

Sources: [frontend/src/components/ScanDialog.vue:62-82, 122-128]()

---

## Manual Specification Mode

The manual tab provides three distinct selection cards, each mapped to specific backend file dialog APIs and configuration flags [frontend/src/components/ScanDialog.vue:156-199]().

```mermaid
flowchart TD
    A["Manual Tab Selection"] --> B{"Choose Mode"}
    B -->|"Install Dir"| C["selectInstallDir()"]
    B -->|"Wxapkg File"| D["selectWxapkgFile()"]
    B -->|"App Directory"| E["selectAppDir()"]
    
    C --> F["AppService.OpenDirectoryDialog()"]
    D --> G["AppService.OpenFileDialog()"]
    E --> H["AppService.OpenDirectoryDialog()"]
    
    F --> I["Emit ScanPathItem(path, true)"]
    G --> J["Emit ScanPathItem(path, false)"]
    H --> K["Emit ScanPathItem(path, false)"]
```

### Manual Selection Handlers

* **Mini Program Installation Directory (`selectInstallDir`)**: Invokes `AppService.OpenDirectoryDialog()`. Emits a `ScanPathItem` with `isInstallDir: true`, enabling automatic decryption key derivation based on folder structures [frontend/src/components/ScanDialog.vue:47-54, 160-167]().
* **Individual `.wxapkg` File (`selectWxapkgFile`)**: Invokes `AppService.OpenFileDialog()` restricted to `*.wxapkg` and `*.*` filters. Emits a `ScanPathItem` with `isInstallDir: false`, requiring manual decryption key input during unpacking [frontend/src/components/ScanDialog.vue:24-34, 170-177]().
* **Single Mini Program Directory (`selectAppDir`)**: Invokes `AppService.OpenDirectoryDialog()`. Emits a `ScanPathItem` with `isInstallDir: false` [frontend/src/components/ScanDialog.vue:37-44, 180-187]().

Sources: [frontend/src/components/ScanDialog.vue:24-55, 156-188]()

---

## Data Emission and Parent Integration

`ScanDialog.vue` communicates its selection to the parent component (`App.vue`) by emitting a `confirm` event carrying a single `ScanPathItem` instance [frontend/src/components/ScanDialog.vue:13-15]().

```typescript
const emit = defineEmits<{
  confirm: [path: ScanPathItem];
}>();
```

Whenever a user selects an automatic path card (`selectDefaultPath`), an individual file, or a directory, the component executes:
1. Instantiation or passing of `ScanPathItem(path, isInstallDir)` [frontend/src/components/ScanDialog.vue:30, 40, 50, 57]()
2. Emission of the `confirm` event [frontend/src/components/ScanDialog.vue:31, 41, 51, 58]()
3. Closing of the modal (`visible.value = false`) [frontend/src/components/ScanDialog.vue:32, 42, 52, 59]()

Sources: [frontend/src/components/ScanDialog.vue:13-15, 30-59]()

---

# Page: Unpack Dialog

# Unpack Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/UnpackDialog.vue](frontend/src/components/UnpackDialog.vue)

</details>



## Overview and Scope

The `UnpackDialog.vue` component provides the graphical modal interface in the Vue 3 frontend for configuring, executing, and monitoring the extraction of WeChat Mini Program (`.wxapkg`) packages. Built using PrimeVue components, it manages user input for decryption keys, code beautification flags, and output directory selection while communicating with the Go backend via Wails bindings (`AppService`).

The dialog transitions through four distinct operational stages (`config`, `progress`, `complete`, and `error`) based on user interaction and ongoing unpack task states.

```mermaid
flowchart TD
    A["User Triggers Unpack"] --> B["UnpackDialog.vue:visible=true"]
    B --> C{"Check currentStage"}
    C -->|"config"| D["Configure UnpackOptions & Decryption Key"]
    C -->|"progress"| E["Monitor Extraction Progress"]
    C -->|"complete"| F["Extraction Finished: Open Directory"]
    C -->|"error"| G["Extraction Error Handled"]
    
    D -->|"Click Start"| H["Call AppService Methods"]
    H --> E
```

Sources: [frontend/src/components/UnpackDialog.vue:1-179]()

---

## Dialog Stages and Lifecycle

The dialog lifecycle is governed by Vue watchers monitoring the modal's `visible` state and the bound `WxapkgItem` model. When the dialog opens, it evaluates the target item's `UnpackStatus` to determine the appropriate initial stage.

| Stage Name (`DialogStage`) | Trigger Condition | Primary Actions / UI Elements |
|----------------------------|-------------------|--------------------------------|
| `config` | `item.value.UnpackStatus` is idle / initial open | Configure decryption, beautification, output path, and start unpacking. [frontend/src/components/UnpackDialog.vue:10-110]() |
| `progress` | `UnpackStatusType.Running` or after clicking start | View active extraction progress, file counts, and status indicators. [frontend/src/components/UnpackDialog.vue:102-103, 160]() |
| `complete` | `UnpackStatusType.Finished` | Success notification, button to open output directory. [frontend/src/components/UnpackDialog.vue:104-105, 122-123]() |
| `error` | `UnpackStatusType.Error` | Error display and retry/dismiss options. [frontend/src/components/UnpackDialog.vue:106-107, 124-125]() |

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dialog as "UnpackDialog.vue"
    participant Watcher as "watch(visible)"
    participant Backend as "AppService"

    User->>Dialog: Select item & open dialog
    Dialog->>Watcher: trigger visible=true
    Watcher->>Watcher: Read item.UnpackStatus
    alt Status is Idle
        Watcher-->>Dialog: Set currentStage = 'config'
    else Status is Running
        Watcher-->>Dialog: Set currentStage = 'progress'
    else Status is Finished
        Watcher-->>Dialog: Set currentStage = 'complete'
    end
    
    User->>Dialog: Click Start Unpack
    Dialog->>Backend: ComputeSavePath() & emit('confirm')
    Dialog-->>Watcher: Set currentStage = 'progress'
```

Sources: [frontend/src/components/UnpackDialog.vue:85-110]()

---

## UnpackOptions and Decryption Key Input

During the `config` stage, users can adjust unpacking parameters encapsulated in the `UnpackOptions` reactive object and provide a custom decryption key.

### `UnpackOptions` Structure

The options object sent to the Go backend includes:
- `EnableDecrypt`: Boolean flag to toggle package decryption [frontend/src/components/UnpackDialog.vue:39]().
- `EnableJsonBeautify`: Formats extracted JSON files [frontend/src/components/UnpackDialog.vue:42]().
- `EnableJsBeautify`: Formats extracted JavaScript files [frontend/src/components/UnpackDialog.vue:41]().
- `EnableHtmlBeautify`: Formats extracted HTML files [frontend/src/components/UnpackDialog.vue:40]().
- `OutputDir`: User-specified base output directory [frontend/src/components/UnpackDialog.vue:43]().
- `SavePath`: Fully computed target directory path [frontend/src/components/UnpackDialog.vue:158]().

### Decryption Key Derivation

The `decryptKey` ref is automatically populated when the dialog opens based on the selected `WxapkgItem`:
1. If `item.value.WxId` starts with `wx`, it is used as the default key [frontend/src/components/UnpackDialog.vue:94-95]().
2. Otherwise, if `item.value.EncryptKey` is present, it uses that value [frontend/src/components/UnpackDialog.vue:96-97]().
3. Falls back to an empty string for manual entry [frontend/src/components/UnpackDialog.vue:98-99]().

```mermaid
graph TD
    A["Open Dialog for WxapkgItem"] --> B{"WxId starts with 'wx'?"}
    B -->|"Yes"| C["Set decryptKey = item.WxId"]
    B -->|"No"| D{"EncryptKey present?"}
    D -->|"Yes"| E["Set decryptKey = item.EncryptKey"]
    D -->|"No"| F["Set decryptKey = ''"]
    C --> G["Render Config Form"]
    E --> G
    F --> G
```

Sources: [frontend/src/components/UnpackDialog.vue:38-51, 94-100]()

---

## Output Directory Selection and Save-Path Computation

Output directory management combines property persistence, platform-aware normalization, and asynchronous backend path computation.

### Initial Directory Resolution

The initial output directory is resolved via `getInitialOutputDir()`, checking session preferences, default configurations, and last-used paths sequentially [frontend/src/components/UnpackDialog.vue:70-75]().

### Save-Path Computation

A Vue watcher monitors changes to `options.OutputDir` and `item.value?.Location`. When both are valid, it asynchronously invokes `AppService.ComputeSavePath` to calculate the exact target directory where unpacked files will reside [frontend/src/components/UnpackDialog.vue:77-83]().

```mermaid
sequenceDiagram
    participant Vue as "UnpackDialog.vue"
    participant AppService as "AppService (Go Backend)"

    Vue->>Vue: options.OutputDir or item.Location changes
    Note over Vue: Trigger watch() callback
    Vue->>AppService: ComputeSavePath(options.OutputDir, item.Location)
    AppService-->>Vue: Return computed actualOutputDir
    Vue->>Vue: Update actualOutputDir ref
```

### Folder Selection and Persistence

Users can trigger a native folder selection dialog using `selectFolder()`, which invokes `AppService.OpenDirectoryDialog` [frontend/src/components/UnpackDialog.vue:130-134](). Upon confirmation, `outputDirSelected` is emitted with settings for default and session persistence [frontend/src/components/UnpackDialog.vue:151-155]().

Sources: [frontend/src/components/UnpackDialog.vue:53-83, 130-155]()

---

## Component Event Flow and Actions

When the user initiates the unpacking process via `startUnpack()`, the component validates paths, updates the item's encryption key, computes the save path if missing, emits configuration events to the parent dashboard, and switches the stage to `progress` [frontend/src/components/UnpackDialog.vue:136-161]().

```mermaid
graph TD
    A["User Clicks Start"] --> B["Validate item.value"]
    B --> C["Assign decryptKey to item.EncryptKey"]
    C --> D{"actualOutputDir empty?"}
    D -->|"Yes"| E["Await AppService.ComputeSavePath()"]
    D -->|"No"| F["Use actualOutputDir"]
    E --> G["Emit outputDirSelected event"]
    F --> G
    G --> H["Emit confirm event with UnpackOptions"]
    H --> I["Set currentStage = 'progress'"]
```

Sources: [frontend/src/components/UnpackDialog.vue:136-161]()

---

# Page: Settings and Styling

# Settings and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/src/assets/css/fonts.css](frontend/src/assets/css/fonts.css)
- [frontend/src/assets/css/style.css](frontend/src/assets/css/style.css)
- [frontend/src/assets/images/logo-universal.png](frontend/src/assets/images/logo-universal.png)
- [frontend/src/components/SettingsDialog.vue](frontend/src/components/SettingsDialog.vue)

</details>



This page documents the frontend application settings dialog (`SettingsDialog.vue`) and the global styling and asset architecture (`style.css`, `fonts.css`, `index.html`, and visual assets). These layers establish the Apple-inspired design system, typography, and configuration persistence for the desktop interface.

## Purpose and Scope

The settings and styling layer governs the visual presentation and user-configurable parameters of the Wails-based Vue 3 frontend:
- **`SettingsDialog.vue`**: Manages user preferences, notably the default output directory for unpacked WeChat Mini Program packages.
- **`style.css`**: Implements a cohesive Apple Design System CSS variable palette, typography scales, scrollbar styling, and standard control classes.
- **`fonts.css` & `index.html`**: Handle font bootstrapping via `@fontsource` (Inter, JetBrains Mono, Noto Sans SC) and mount the Vue application root.
- **Assets**: Bundled universal logos and icons.

Sources: [frontend/src/components/SettingsDialog.vue:1-40](), [frontend/src/assets/css/style.css:1-67](), [frontend/src/assets/css/fonts.css:1-5](), [frontend/src/index.html:1-12]()

---

## 1. SettingsDialog Component (`SettingsDialog.vue`)

The `SettingsDialog.vue` component provides a modal interface for modifying application-wide preferences. Its primary responsibility is managing the default output directory preference used when unpacking `.wxapkg` archives.

### Implementation and Data Flow

The component accepts `defaultOutputDir` as a prop and uses a two-way model binding (`visible`) to control open/closed state. When the modal opens, a Vue `watch` hook initializes a local draft state (`draftOutputDir`) with the current default path.

```
+-------------------------------------------------------------+
|                     App.vue / Dashboard                     |
+-------------------------------------------------------------+
       |                                    ^
       | props.defaultOutputDir             | emit('save', path)
       v                                    |
+-------------------------------------------------------------+
|                 SettingsDialog.vue                          |
|  - watch(visible) -> sets draftOutputDir                    |
|  - selectDirectory() -> AppService.OpenDirectoryDialog()    |
|  - saveSettings() -> emits 'save'                           |
+-------------------------------------------------------------+
```

Sources: [frontend/src/components/SettingsDialog.vue:1-40]()

### Key Functions and Interactions

- **`watch(visible, ...)`**: [frontend/src/components/SettingsDialog.vue:17-21]()  
  Listens to visibility changes. When the dialog opens (`newVal === true`), copies the parent's `defaultOutputDir` prop into `draftOutputDir`.
- **`selectDirectory()`**: [frontend/src/components/SettingsDialog.vue:23-30]()  
  Invokes the Wails backend binding `AppService.OpenDirectoryDialog('选择默认输出目录', draftOutputDir.value)` to open a native directory picker dialog. If a path is selected, it updates `draftOutputDir`.
- **`clearDirectory()`**: [frontend/src/components/SettingsDialog.vue:32-34]()  
  Resets `draftOutputDir` to an empty string.
- **`saveSettings()`**: [frontend/src/components/SettingsDialog.vue:36-39]()  
  Trims whitespace from `draftOutputDir`, emits the `save` event to parent components, and closes the modal by setting `visible.value = false`.

```mermaid
graph TD
  A["User Clicks Settings"] --> B["SettingsDialog.vue visible = true"]
  B --> C["watch(visible) triggers"]
  C --> D["draftOutputDir initialized with defaultOutputDir"]
  D --> E{"User Action"}
  E -->|Click Folder Icon| F["selectDirectory() calls AppService.OpenDirectoryDialog"]
  E -->|Click Clear| G["clearDirectory() clears draftOutputDir"]
  E -->|Click Save| H["saveSettings() emits 'save' and closes dialog"]
  F --> D
  G --> E
  H --> I["Parent Component Persists Output Directory"]

  sub:CodeEntities["Code Entities"]
  style sub:CodeEntities fill:none,stroke:none
  click A "frontend/src/components/SettingsDialog.vue"
  click F "frontend/src/wailsjs/go/main/AppService"
```
Sources: [frontend/src/components/SettingsDialog.vue:17-39]()

---

## 2. Frontend Styling Architecture (`style.css`)

The frontend styling layer is built around an **Apple Design System** theme defined in `frontend/src/assets/css/style.css`. It establishes a comprehensive design token system via CSS custom properties (`:root`).

### CSS Variables and Design Tokens

The `:root` block defines global variables categorized into surfaces, interactive elements, typography stacks, shadows, spacing, and border radii:

```css
:root {
  --color-black: #000000;
  --color-light-gray: #f5f5f7;
  --color-near-black: #1d1d1f;
  --color-apple-blue: #0071e3;
  --color-link-blue: #0066cc;
  --color-white: #ffffff;
  --color-text-secondary: rgba(0, 0, 0, 0.8);
  --color-text-tertiary: rgba(0, 0, 0, 0.48);
  
  --font-display: "Noto Sans SC", "Inter", "SF Pro Display", "Helvetica Neue", sans-serif;
  --font-text: "Noto Sans SC", "Inter", "SF Pro Text", "Helvetica Neue", sans-serif;
  
  --space-1: 4px;
  --space-2: 8px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  
  --radius-standard: 8px;
  --radius-pill: 980px;
}
```

Sources: [frontend/src/assets/css/style.css:6-67]()

### Typography Scale & Scrollbars
- **Typography Classes**: Provides semantic typography utility classes ranging from `.typography-display-hero` (56px) down to `.typography-nano` (10px) and `.typography-body` (17px).
- **Custom Scrollbars**: Customizes webkit scrollbars across both light and dark surfaces with 6px widths and rounded thumbs (`::-webkit-scrollbar`).

Sources: [frontend/src/assets/css/style.css:103-228]()

```mermaid
graph TD
  A["index.html"] -->|Mounts| B["App.vue"]
  B --> C["style.css Root Variables"]
  B --> D["fonts.css (@fontsource imports)"]
  C --> E["Typography Classes (.typography-body, etc.)"]
  C --> F["Component Styles (SettingsDialog.vue, etc.)"]
  D --> C

  sub:CodeEntities["Code Entities"]
  style sub:CodeEntities fill:none,stroke:none
  click A "frontend/index.html"
  click B "frontend/src/App.vue"
  click C "frontend/src/assets/css/style.css"
  click D "frontend/src/assets/css/fonts.css"
  click F "frontend/src/components/SettingsDialog.vue"
```
Sources: [frontend/index.html:1-12](), [frontend/src/assets/css/style.css:1-228](), [frontend/src/assets/css/fonts.css:1-5]()

---

## 3. Fonts and Entrypoint (`fonts.css`, `index.html`)

### Font Bundling (`fonts.css`)
Typography is anchored by `@fontsource` packages imported in `fonts.css`, ensuring offline availability and consistent rendering across Windows and macOS:
- `Inter` (sans-serif text and headings)
- `JetBrains Mono` (monospace code/paths)
- `Noto Sans SC` (Simplified Chinese character support)

Sources: [frontend/src/assets/css/fonts.css:1-5]()

### Application Shell (`index.html`)
The HTML entrypoint sets up the document metadata and mounts the Vue application instance into the `#app` DOM node:

```html
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>微信小程序解包工具</title>
</head>
<body>
<div id="app"></div>
<script type="module" src="/src/main.ts"></script>
</body>
</html>
```

Sources: [frontend/index.html:1-12]()

---
Sources: [frontend/src/components/SettingsDialog.vue:1-40](), [frontend/src/assets/css/style.css:1-67](), [frontend/src/assets/css/fonts.css:1-5](), [frontend/index.html:1-12]()

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page provides an overview of packaging, cross-platform distribution, workflow automation, bundle configurations, and project dependencies for the wxapkg desktop GUI application. 

## Overview

The `wxapkg` tool integrates a Go backend with a Vue 3 frontend using the Wails framework. Distributing this cross-platform desktop application requires orchestrating a multi-stage CI/CD pipeline, configuring platform-specific native bundle assets, and managing both Go and Node.js dependencies.

```mermaid
flowchart TB
    subgraph "CI/CD Pipeline"
        tag["Git Tag v*"] --> workflow[".github/workflows/release.yml"]
        workflow --> matrix["OS Matrix: Windows & macOS"]
        matrix --> build["Wails Build"]
        build --> compress["UPX / Ditto Packaging"]
        compress --> publish["GitHub Releases"]
    end
    
    subgraph "Configuration & Dependencies"
        bundle["Platform Bundles (build/)"]
        deps["Go & NPM Dependencies"]
    end
    
    workflow -.-> bundle
    workflow -.-> deps
```
Sources: [.github/workflows/release.yml:1-101]()

## CI/CD Release Workflow

Releases are fully automated via GitHub Actions (`.github/workflows/release.yml`) [.github/workflows/release.yml:1-101](). Pushing a Git tag matching `v*` [.github/workflows/release.yml:3-6]() triggers a matrix build across Windows and macOS [.github/workflows/release.yml:13-22](). The pipeline installs Go and Node.js [.github/workflows/release.yml:29-38](), compiles the application via the Wails CLI [.github/workflows/release.yml:41-61](), applies UPX compression to Windows executables [.github/workflows/release.yml:65-73](), zips macOS app bundles using `ditto` [.github/workflows/release.yml:62](), and publishes the artifacts to GitHub Releases [.github/workflows/release.yml:81-101]().

For details, see [CI/CD Release Workflow](#5.1).
Sources: [.github/workflows/release.yml:1-101]()

## Platform Bundle Configuration

Native application packaging requires platform-specific bundle assets located in the `build/` directory. These assets define application metadata, executable manifests, icons, and platform requirements. For macOS, this includes `Info.plist` and `Info.dev.plist` configurations; for Windows, it includes `info.json`, `wails.exe.manifest`, and binary resource definitions.

For details, see [Platform Bundle Configuration](#5.2).
Sources: [.github/workflows/release.yml:43-64]()

## Dependencies

The project relies on a dual-ecosystem dependency architecture. The Go backend manages core parsing, decryption, and Wails integration via `go.mod` and `go.sum`. Concurrently, the frontend utilizes npm packages defined in `frontend/package-lock.json` to power the Vue 3 and PrimeVue user interface components.

For details, see [Dependencies](#5.3).
Sources: [.github/workflows/release.yml:32-38]()

---

# Page: CI/CD Release Workflow

# CI/CD Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page details the implementation of the automated release pipeline defined in [.github/workflows/release.yml:1-101](). It covers the release trigger mechanism, operating system execution matrix, dependency setup, platform-specific Wails compilation steps, binary optimization via UPX, archiving via `ditto`, and GitHub release publishing.

---

## 1. Trigger and Matrix Configuration

The workflow is designed to execute automatically whenever a Git tag matching the semantic version pattern `v*` is pushed to the repository [.github/workflows/release.yml:3-6](). It operates under a two-stage architecture: a `release` job that builds binaries across a matrix of operating systems, followed by a `publish` job that aggregates these binaries into a GitHub Release.

The `release` job uses a matrix strategy defined in [.github/workflows/release.yml:13-22]() to handle platform-specific build targets concurrently:
- **Windows Target**: Runs on `windows-latest`, compiles a 64-bit executable designated as `wxapkg-gui-windows-x64` [.github/workflows/release.yml:16-18]().
- **macOS Target**: Runs on `macos-latest`, compiles a universal macOS application bundle designated as `wxapkg-gui-darwin` [.github/workflows/release.yml:19-21]().

```mermaid
graph TD
    Trigger["Push Tag v*"] -->|"[.github/workflows/release.yml:3-6]"| JobRelease["Job: release"]
    JobRelease --> MatrixWin["Matrix: windows-latest"]
    JobRelease --> MatrixMac["Matrix: macos-latest"]
    MatrixWin --> StepWinBuild["Build Windows Executable"]
    MatrixMac --> StepMacBuild["Build macOS Universal App"]
    StepWinBuild --> JobPublish["Job: publish"]
    StepMacBuild --> JobPublish
    JobPublish -->|"[.github/workflows/release.yml:93-102]"| GHRelease["Create GitHub Release"]

    sub:Sources[.github/workflows/release.yml:3-22, .github/workflows/release.yml:93-102]
```
> Sources: [.github/workflows/release.yml:3-22](), [.github/workflows/release.yml:93-101]()

---

## 2. Environment Setup and Tooling

Prior to compiling the application, each runner initializes the required language runtimes and CLI toolchains required by Wails:
1. **Checkout Code**: Uses `actions/checkout@v6` to clone the repository [.github/workflows/release.yml:26-27]().
2. **Go Environment**: Uses `actions/setup-go@v6`, configuring the Go toolchain version specified in `go.mod` [.github/workflows/release.yml:29-33]().
3. **Node.js Environment**: Uses `actions/setup-node@v6` with built-in caching configured for `frontend/package-lock.json` to accelerate frontend dependency installation [.github/workflows/release.yml:34-39]().
4. **Wails CLI**: Installs the latest version of the Wails v2 command-line interface via `go install github.com/wailsapp/wails/v2/cmd/wails@latest` [.github/workflows/release.yml:40-42]().

```mermaid
graph TD
    Start["Runner Start"] --> Checkout["actions/checkout@v6"]
    Checkout --> SetupGo["actions/setup-go@v6 (go.mod)"]
    SetupGo --> SetupNode["actions/setup-node@v6 (package-lock.json)"]
    SetupNode --> InstallWails["go install wails@latest"]
    InstallWails --> BuildStage["Platform Build Stage"]

    sub:Sources[.github/workflows/release.yml:25-42]
```
> Sources: [.github/workflows/release.yml:25-42]()

---

## 3. Platform-Specific Build and Post-Processing

Once the environment is prepared, conditional steps execute based on `${{ matrix.os }}` to build and optimize the binaries.

### Windows Compilation and UPX Compression
For the `windows-latest` target, CGO is disabled (`CGO_ENABLED: 0`) and `wails build` compiles the native executable [.github/workflows/release.yml:43-48](). The resulting binary is renamed to match the matrix artifact naming convention [.github/workflows/release.yml:50-54]().

To minimize binary footprint, UPX (Ultimate Packer for Executables) is downloaded, extracted, and applied [.github/workflows/release.yml:65-74]():
- **Download**: Fetches `upx-4.2.2-win64.zip` from GitHub releases [.github/workflows/release.yml:67-69]().
- **Compression**: Executes `upx.exe --best --lzma` on the compiled binary [.github/workflows/release.yml:71-74]().

### macOS Compilation and Archiving
For the `macos-latest` target, the deployment target is set via `MACOSX_DEPLOYMENT_TARGET: '10.13'` [.github/workflows/release.yml:57-58](). 
- **Compilation**: Runs `wails build -platform darwin/universal` to produce a universal macOS application bundle supporting both Intel and Apple Silicon architectures [.github/workflows/release.yml:59-61]().
- **Archiving**: Uses macOS's native `ditto` utility to create a compressed zip archive preserving resource forks and bundle structure: `ditto -c -k --keepParent build/bin/wxapkg-gui.app build/bin/wxapkg-gui-darwin.app.zip` [.github/workflows/release.yml:61-62]().
- **Cleanup**: Removes the raw `.app` directory after archiving [.github/workflows/release.yml:63-64]().

```mermaid
graph TD
    BuildExec["wails build"] -->|Windows| RenameWin["mv wxapkg-gui.exe to wxapkg-gui-windows-x64.exe"]
    RenameWin --> DownUPX["Download UPX v4.2.2"]
    DownUPX --> CompressUPX["upx.exe --best --lzma"]
    CompressUPX --> UploadWin["Upload Windows Artifact"]

    BuildExec -->|macOS| BuildMac["wails build -platform darwin/universal"]
    BuildMac --> DittoMac["ditto -c -k --keepParent wxapkg-gui.app wxapkg-gui-darwin.app.zip"]
    DittoMac --> CleanMac["rm -rf wxapkg-gui.app"]
    CleanMac --> UploadMac["Upload macOS Artifact"]

    sub:Sources[.github/workflows/release.yml:43-80]
```
> Sources: [.github/workflows/release.yml:43-80]()

---

## 4. Artifact Publishing Stage

After all matrix jobs complete successfully, the `publish` job runs on `ubuntu-latest` to package and release the artifacts [.github/workflows/release.yml:81-87]().

1. **Artifact Download**: Uses `actions/download-artifact@v8` to retrieve all build artifacts into an `artifacts/` directory [.github/workflows/release.yml:88-92]().
2. **Release Creation**: Uses `softprops/action-gh-release@v3` to create a GitHub Release corresponding to the pushed tag [.github/workflows/release.yml:93-101]().
   - `draft`: `false` [.github/workflows/release.yml:96]()
   - `prerelease`: `false` [.github/workflows/release.yml:97]()
   - `generate_release_notes`: `true` [.github/workflows/release.yml:98]()
   - `files`: `artifacts/**/*` [.github/workflows/release.yml:99]()
   - `GITHUB_TOKEN`: Injected automatically via repository secrets [.github/workflows/release.yml:100-101]()

```mermaid
graph TD
    JobPublish["publish job: ubuntu-latest"] --> DownloadArtifacts["actions/download-artifact@v8"]
    DownloadArtifacts --> StageFiles["Aggregate artifacts/**/*"]
    StageFiles --> GhRelease["softprops/action-gh-release@v3"]
    GhRelease -->|"[.github/workflows/release.yml:93-102]"| PubFinal["Published GitHub Release"]

    sub:Sources[.github/workflows/release.yml:81-102]
```
> Sources: [.github/workflows/release.yml:81-101]()

---

# Page: Platform Bundle Configuration

# Platform Bundle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/appicon.png](build/appicon.png)
- [build/darwin/Info.dev.plist](build/darwin/Info.dev.plist)
- [build/darwin/Info.plist](build/darwin/Info.plist)
- [build/darwin/icons.icns](build/darwin/icons.icns)
- [build/windows/icon.ico](build/windows/icon.ico)
- [build/windows/info.json](build/windows/info.json)
- [build/windows/wails.exe.manifest](build/windows/wails.exe.manifest)

</details>



## Purpose and Scope

This document details the platform-specific bundle configuration assets and metadata templates located in the `build/` directory of `wxapkg`. These configuration files are processed and utilized by the Wails build system when compiling and packaging the desktop application for macOS (`darwin`) and Windows platforms. They define application metadata, bundle identifiers, security exceptions for development mode, DPI awareness settings, and binary resources such as application icons.

---

## macOS Bundle Configuration (`Info.plist` & `Info.dev.plist`)

The macOS packaging configuration relies on two property list (`.plist`) templates located under `build/darwin/`. Wails uses Go's template engine to evaluate variables such as `{{.Info.ProductName}}`, `{{.OutputFilename}}`, and `{{.Info.ProductVersion}}` during the build process.

### Production Configuration (`Info.plist`)
The production bundle configuration defines standard macOS application bundle keys:
* **`CFBundleIdentifier`**: Uniquely identifies the application as `com.wux1an.wxapkg` [build/darwin/Info.plist:10-11]().
* **`CFBundleExecutable`**: Dynamically resolves to the compiled binary output name (`{{.OutputFilename}}`) [build/darwin/Info.plist:8-9]().
* **`LSMinimumSystemVersion`**: Sets the minimum required macOS version to `10.13.0` [build/darwin/Info.plist:20-21]().
* **`CFBundleIconFile`**: Points to the packaged icon resource `iconfile` [build/darwin/Info.plist:18-19]().
* **`NSHighResolutionCapable`**: Enabled (`true`) to support Retina displays [build/darwin/Info.plist:22-23]().

Sources: `[build/darwin/Info.plist:1-27]()`

### Development Configuration (`Info.dev.plist`)
The development configuration extends the production plist to facilitate local debugging and hot-reloading:
* **`NSAppTransportSecurity`**: Configures network security exceptions during development. Specifically, it enables `NSAllowsLocalNetworking` set to `true`, allowing the desktop shell to communicate with the local Vite development server without TLS restrictions [build/darwin/Info.dev.plist:26-31]().
* **`CFBundleIconFile`**: References `icons` for development asset resolution [build/darwin/Info.dev.plist:18-19]().

Sources: `[build/darwin/Info.dev.plist:1-32]()`

---

## Windows Bundle Configuration (`info.json` & `wails.exe.manifest`)

Windows packaging uses a JSON-based version resource template and an XML application manifest to configure file metadata and OS-level interactions.

### Version Information (`info.json`)
Located at `build/windows/info.json`, this file supplies version resource metadata embedded directly into the Windows executable properties (visible via File Explorer properties):
* **`file_version`**: Evaluates `{{.Info.ProductVersion}}` for the fixed file version info [build/windows/info.json:2-4]().
* **`info` (LangID `0000`)**: Populates localized product metadata including `ProductVersion`, `CompanyName`, `FileDescription`, `LegalCopyright`, `ProductName`, and `Comments` [build/windows/info.json:5-14]().

Sources: `[build/windows/info.json:1-15]()`

### Application Manifest (`wails.exe.manifest`)
Located at `build/windows/wails.exe.manifest`, the side-by-side assembly manifest specifies execution parameters and compatibility flags:
* **`assemblyIdentity`**: Names the application `com.wuxunpacker` with version `2.1.0` [build/windows/wails.exe.manifest:3]()
* **`common-controls`**: Declares a dependency on `Microsoft.Windows.Common-Controls` version `6.0.0.0` for native themed UI elements [build/windows/wails.exe.manifest:4-8]().
* **`dpiAware` / `dpiAwareness`**: Configures multi-monitor DPI scaling behavior, setting fallback to `true/pm` for Windows 7/8 and `permonitorv2,permonitor` for modern Windows environments [build/windows/wails.exe.manifest:9-14]().
* **`requestedExecutionLevel`**: Requests `asInvoker` privileges, ensuring the application runs under standard user permissions without unnecessary administrator prompts [build/windows/wails.exe.manifest:15-20]().

Sources: `[build/windows/wails.exe.manifest:1-22]()`

---

## Application Icons and Visual Assets

Cross-platform distribution requires platform-native icon containers generated from a master source asset:
* **Master PNG**: `build/appicon.png` serves as the high-resolution source graphic [build/appicon.png:1-40]().
* **Windows Icon**: `build/windows/icon.ico` contains multi-resolution icon layers for Windows shell rendering [build/windows/icon.ico:1-32]().
* **macOS Icon**: `build/darwin/icons.icns` encapsulates multi-resolution icon sets (`ic13`, etc.) adhering to Apple icon family specifications [build/darwin/icons.icns:1-46]().

Sources: `[build/appicon.png:1-40](), [build/windows/icon.ico:1-32](), [build/darwin/icons.icns:1-46]()`

---

## Build Asset Architecture

```mermaid
graph TD
    MasterAsset["appicon.png"] --> WinIco["icon.ico"]
    MasterAsset --> MacIcns["icons.icns"]
    
    SubMac["darwin/"] --> PlistProd["Info.plist"]
    SubMac --> PlistDev["Info.dev.plist"]
    
    SubWin["windows/"] --> WinJson["info.json"]
    SubWin --> WinManifest["wails.exe.manifest"]
    
    WinIco --> WailsBuild["Wails Build CLI"]
    MacIcns --> WailsBuild
    PlistProd --> WailsBuild
    PlistDev --> WailsBuild
    WinJson --> WailsBuild
    WinManifest --> WailsBuild
    
    WailsBuild --> OutputBin["Compiled Desktop Binary"]
```

Sources: `[build/darwin/Info.plist:1-27](), [build/darwin/Info.dev.plist:1-32](), [build/windows/info.json:1-15](), [build/windows/wails.exe.manifest:1-22](), [build/appicon.png:1-40](), [build/windows/icon.ico:1-32](), [build/darwin/icons.icns:1-46]()`

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page documents the external Go and Node.js (npm) dependencies used by the `wxapkg` Wails-based desktop GUI application. It outlines the key libraries powering both the Go backend (cryptography, parsing, beautification, Wails runtime) and the Vue 3 frontend (PrimeVue UI components, fonts, and build tooling).

For details on how these dependencies are packaged during the release process, see [Build and Release](#5).

## Overview of Dependencies

The `wxapkg` architecture is split into a Go-based desktop backend (leveraging Wails v2) and a Vue 3 frontend compiled via Vite. The dependency ecosystem is divided into Go module dependencies and frontend npm dependencies.

```mermaid
graph TD
    subgraph "wxapkg Architecture Dependencies"
        A["Go Backend Dependencies"]
        B["Frontend NPM Dependencies"]
    end
    
    A --> A1["Wails Framework v2.12.0"]
    A --> A2["Cryptography (golang.org/x/crypto)"]
    A --> A3["Code Beautifiers (jsbeautifier-go, pretty, gohtml)"]
    A --> A4["System & Utilities (uuid, errors, sys)"]
    
    B --> B1["UI Framework (Vue 3, PrimeVue, PrimeIcons)"]
    B --> B2["Typography Fonts (Inter, JetBrains Mono, Noto Sans SC)"]
    B --> B3["Build Tooling (Vite, TypeScript, Vue-TSC)"]
```

Sources: [go.mod:1-42](), [frontend/package.json:1-28]()

## Go Backend Dependencies (`go.mod`)

The Go backend manages application logic, system path scanning, decryption, unpacking, and code beautification. It is built on Go 1.25 [go.mod:3-3]().

### Primary Go Direct Dependencies

The table below lists the primary modules declared in `go.mod`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/wailsapp/wails/v2` | v2.12.0 | Desktop application framework bridging Go backend and web frontend |
| `golang.org/x/crypto` | v0.47.0 | Cryptographic operations for WeChat `.wxapkg` package decryption |
| `github.com/ditashi/jsbeautifier-go` | v0.0.0-20141206144643-2520a8026a9c | JavaScript code beautification during extraction |
| `github.com/tidwall/pretty` | v1.2.1 | JSON formatting and beautification |
| `github.com/yosssi/gohtml` | v0.0.0-20201013000340-ee4748c638f4 | HTML formatting and structuring |
| `github.com/google/uuid` | v1.6.0 | UUID generation for session tracking or item identifiers |
| `github.com/pkg/errors` | v0.9.1 | Error wrapping and stack trace handling |
| `golang.org/x/sys` | v0.40.0 | Platform-specific system calls and OS operations |

Sources: [go.mod:5-14]()

```mermaid
graph TD
    subgraph "Go Backend Components"
        WailsRuntime["Wails Desktop Runtime"]
        DecryptEngine["Decryption Engine"]
        Beautifier["Code Beautifier Engine"]
        Utils["System Utilities"]
    end
    
    subgraph "Go Dependencies"
        WailsPkg["github.com/wailsapp/wails/v2"]
        CryptoPkg["golang.org/x/crypto"]
        JSBeautifier["github.com/ditashi/jsbeautifier-go"]
        PrettyPkg["github.com/tidwall/pretty"]
        GoHTML["github.com/yosssi/gohtml"]
        SysPkg["golang.org/x/sys"]
        UUIDPkg["github.com/google/uuid"]
    end
    
    WailsRuntime --> WailsPkg
    DecryptEngine --> CryptoPkg
    Beautifier --> JSBeautifier
    Beautifier --> PrettyPkg
    Beautifier --> GoHTML
    Utils --> SysPkg
    Utils --> UUIDPkg
```

Sources: [go.mod:5-14]()

### Indirect Go Dependencies

In addition to direct requirements, `go.mod` pulls in indirect dependencies supporting web servers (`github.com/labstack/echo/v4`), reflection (`github.com/tkrajina/go-reflector`), webview integration (`github.com/wailsapp/go-webview2`), and cross-platform synchronization (`golang.org/x/net`) [go.mod:16-42]().

Sources: [go.mod:16-42]()

---

## Frontend NPM Dependencies (`frontend/package.json`)

The frontend application is built with Vue 3, styled with PrimeVue components, and bundled with Vite.

### Production Dependencies (`dependencies`)

| Package | Version | Purpose |
|---------|---------|---------|
| `vue` | ^3.5.25 | Progressive JavaScript framework powering the reactive UI components |
| `primevue` | ^4.5.2 | Comprehensive UI component library for Vue 3 (data tables, dialogs, buttons) |
| `primeicons` | ^7.0.0 | Icon library associated with PrimeVue |
| `@fontsource/inter` | ^5.2.8 | Inter font family self-hosted asset |
| `@fontsource/jetbrains-mono` | ^5.2.8 | JetBrains Mono monospace font for code inspection views |
| `@fontsource/noto-sans-sc` | ^5.2.9 | Noto Sans Simplified Chinese font support |

Sources: [frontend/package.json:12-19]()

### Development Dependencies (`devDependencies`)

| Package | Version | Purpose |
|---------|---------|---------|
| `vite` | ^7.2.4 | Frontend build tool and dev server |
| `@vitejs/plugin-vue` | ^6.0.2 | Vite plugin supporting Single File Components (`.vue`) |
| `typescript` | ~5.9.3 | TypeScript compiler and type checking |
| `vue-tsc` | ^3.1.5 | TypeScript type checker for Vue Single File Components |
| `@vue/tsconfig` | ^0.8.1 | Shared TypeScript configuration for Vue projects |
| `@types/node` | ^24.10.1 | Node.js type definitions |

Sources: [frontend/package.json:20-27]()

```mermaid
graph TD
    subgraph "Frontend Architecture"
        VueApp["Vue 3 Single File Components"]
        UIComponents["PrimeVue Component Library"]
        StylingFonts["Typography & Icons"]
        BuildPipeline["Vite Bundler & TypeScript"]
    end
    
    subgraph "NPM Packages"
        VuePkg["vue"]
        PrimeVue["primevue"]
        PrimeIcons["primeicons"]
        Fonts["@fontsource/*"]
        Vite["vite"]
        TS["typescript"]
    end
    
    VueApp --> VuePkg
    UIComponents --> PrimeVue
    StylingFonts --> PrimeIcons
    StylingFonts --> Fonts
    BuildPipeline --> Vite
    BuildPipeline --> TS
```

Sources: [frontend/package.json:12-27]()

---

## Dependency Integration Architecture

The following diagram illustrates how Go backend modules and frontend npm packages interact across the Wails bridge boundary:

```mermaid
flowchart TD
    subgraph "Frontend Layer (Node / npm)"
        Vue["vue ^3.5.25"]
        PV["primevue ^4.5.2"]
        ViteBuild["vite ^7.2.4"]
    end
    
    subgraph "Wails Bridge"
        Bindings["Wails JS Runtime Bindings"]
    end
    
    subgraph "Backend Layer (Go Modules)"
        WailsCore["github.com/wailsapp/wails/v2 v2.12.0"]
        Crypto["golang.org/x/crypto v0.47.0"]
        Beautify["jsbeautifier-go / pretty / gohtml"]
        Sys["golang.org/x/sys v0.40.0"]
    end
    
    Vue --> Bindings
    PV --> Bindings
    ViteBuild --> WailsCore
    
    Bindings --> WailsCore
    WailsCore --> Crypto
    WailsCore --> Beautify
    WailsCore --> Sys
```

Sources: [go.mod:5-14](), [frontend/package.json:12-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [frontend/src/App.vue](frontend/src/App.vue)
- [wechat/core.go](wechat/core.go)

</details>



## Purpose and Scope

This page defines the core codebase-specific terms, data structures, types, and architectural mechanisms used across the `wxapkg` repository. It serves as a centralized reference for developers navigating the Go backend, Wails IPC layer, and Vue 3 frontend. Every term includes direct code pointers and structural context to bridge natural language concepts with code entities.

```mermaid
graph TD
    subgraph "Domain Concepts"
        Wxapkg["wxapkg Format"]
        WxId["wxid Key"]
    end

    subgraph "Core Go Structures [wechat/core.go]"
        Item["WxapkgItem"]
        Options["UnpackOptions"]
        ScanRes["PathScanResult"]
        Status["StatusType"]
    end

    subgraph "Engine & IPC [app.go]"
        Unpacker["Unpacker"]
        Service["AppService (Wails Binding)"]
        Event["EventUnpackProgress"]
    end

    Wxapkg --> Item
    WxId --> Options
    Item --> Unpacker
    Options --> Unpacker
    ScanRes --> Service
    Status --> Item
    Service --> Event
```

Sources: [wechat/core.go:1-97](), [app.go:20-176]()

---

## Core Domain Terms

### wxapkg
The proprietary package file format used by WeChat Mini Programs to bundle compiled JavaScript, templates, stylesheets, and assets. These files start with a magic byte `0xBE` and end with `0xED` when unencrypted [wechat/core.go:167-173]().

Sources: [wechat/core.go:167-173]()

### wxid
A 18-character string identifier for a WeChat Mini Program, matching the regular expression `^wx[0-9a-f]{16}$` [wechat/core.go:17](). In encrypted packages, the `wxid` doubles as the decryption key [wechat/core.go:146-148]().

Sources: [wechat/core.go:17-18](), [wechat/core.go:146-148]()

---

## Data Structures & Types

### WxapkgItem
A Go struct representing a discovered mini program package or directory, containing metadata, location, encryption keys, and current unpacking state [wechat/core.go:36-53](). Exposed to the frontend via Wails bindings [frontend/src/App.vue:12]().

**Fields:**
- `UUID`: Unique identifier for tracking state within `sync.Map` [app.go:22]().
- `WxId`: Mini program identifier.
- `Location`: Absolute path to the `.wxapkg` file or container directory.
- `EncryptKey`: Decryption key (typically the `wxid`).
- `UnpackStatus`: Current execution status (`StatusType`) [wechat/core.go:46]().
- `UnpackProgress`: Calculated percentage complete (`0.0` to `100.0`) [wechat/core.go:49]().

Sources: [wechat/core.go:36-53](), [app.go:20-23]()

### UnpackOptions
A configuration struct passed from the frontend to control decryption and post-processing beautification during extraction [wechat/core.go:27-34]().

**Fields:**
- `EnableDecrypt`: Boolean flag to trigger decryption [wechat/core.go:28]().
- `EnableJsBeautify`: Flag to format extracted JavaScript files [wechat/core.go:29]().
- `EnableHtmlBeautify`: Flag to format HTML/WXML structures [wechat/core.go:30]().
- `EnableJsonBeautify`: Flag to format JSON configuration files [wechat/core.go:31]().
- `OutputDir`: Base directory for output [wechat/core.go:32]().
- `SavePath`: Final computed destination path [wechat/core.go:33]().

Sources: [wechat/core.go:27-34]()

### PathScanResult
A return structure encapsulating default platform path discovery results and associated log output [wechat/core.go:79-82](). Returned by `AppService.GetDefaultPaths()` [app.go:72-74]().

**Fields:**
- `Paths`: Slice of strings representing detected WeChat installation/applet directories [wechat/core.go:80]().
- `Logs`: Detailed string log of the path discovery process [wechat/core.go:81]().

Sources: [wechat/core.go:79-82](), [app.go:72-74]()

### StatusType
A string-based type representing the lifecycle state of an unpacking task [wechat/core.go:19-25]().

**Constants:**
- `StatusTypeRunning`: Task is currently executing (`"running"`) [wechat/core.go:22]().
- `StatusTypeFinished`: Task completed successfully (`"finished"`) [wechat/core.go:23]().
- `StatusTypeError`: Task failed with an error (`"error"`) [wechat/core.go:24]().

Sources: [wechat/core.go:19-25]()

---

## Engine & Controller Classes

### Unpacker
The core Go engine responsible for initializing, analyzing, decrypting, and extracting `.wxapkg` packages [wechat/core.go:90-97](). Managed via `NewUnpacker` [wechat/core.go:99-107]() and executed via `UnpackWithStatusCallback` [wechat/core.go:256]().

Sources: [wechat/core.go:90-107](), [wechat/core.go:256]()

### AppService
The main backend service controller exposed to the Wails runtime [app.go:20-23](). Handles IPC requests from the Vue frontend such as scanning, unpacking orchestration, dialogs, and clipboard utilities [app.go:47-176]().

Sources: [app.go:20-176]()

---

## Architecture & IPC Mechanisms

### Wails Binding
The auto-generated JavaScript/TypeScript bridge (`wailsjs/go/...`) that connects frontend Vue components to Go backend methods on `AppService` [frontend/src/App.vue:14]().

```mermaid
sequenceDiagram
    participant Vue as App.vue (Frontend)
    participant Binding as AppService.js (Wails Binding)
    participant Go as AppService (Go Backend)

    Vue->>Binding: UnpackWxapkgItem(item, options)
    Binding->>Go: IPC Call -> UnpackWxapkgItem()
    Go->>Go: storeItem() & NewUnpacker()
    Go-->>Binding: Return (Async Promise)
    Binding-->>Vue: Resolve
```

Sources: [frontend/src/App.vue:14](), [app.go:20-23](), [app.go:127-134]()

### EventUnpackProgress
The Wails runtime event channel string (`"unpack:progress-changed"`) emitted by the backend whenever an item's unpack progress or status updates [app.go:132](). Subscribed to in the Vue frontend using `window.runtime.EventsOn` [frontend/src/App.vue:204-206]().

Sources: [app.go:127-134](), [frontend/src/App.vue:204-206]()

---

## Configuration & Feature Flags

### Beautify Flags
Boolean flags inside `UnpackOptions` that determine whether decompiled/extracted source code is automatically formatted for readability:
- `EnableJsBeautify`: Controls JavaScript code beautification [wechat/core.go:29]().
- `EnableHtmlBeautify`: Controls HTML/WXML structure beautification [wechat/core.go:30]().
- `EnableJsonBeautify`: Controls JSON configuration beautification [wechat/core.go:31]().

Sources: [wechat/core.go:27-34]()