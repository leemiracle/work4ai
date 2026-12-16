<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 2 Platform Packages · fetched 2026-11-19 -->

# Platform Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/README.md](packages/electron/README.md)
- [packages/electron/main.mjs](packages/electron/main.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/electron/ssh-manager.mjs](packages/electron/ssh-manager.mjs)
- [packages/electron/ssh-manager.test.mjs](packages/electron/ssh-manager.test.mjs)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/App.tsx](packages/ui/src/App.tsx)
- [packages/ui/src/contexts/theme-storage.test.ts](packages/ui/src/contexts/theme-storage.test.ts)
- [packages/ui/src/contexts/theme-storage.ts](packages/ui/src/contexts/theme-storage.ts)
- [packages/ui/src/lib/runtime-switch.runtime-key.test.ts](packages/ui/src/lib/runtime-switch.runtime-key.test.ts)
- [packages/ui/src/lib/runtime-switch.test.ts](packages/ui/src/lib/runtime-switch.test.ts)
- [packages/ui/src/lib/runtime-switch.ts](packages/ui/src/lib/runtime-switch.ts)
- [packages/ui/src/stores/useQuotaStore.same-origin.test.ts](packages/ui/src/stores/useQuotaStore.same-origin.test.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This parent page introduces the four platform-specific deployment packages within the OpenChamber monorepo:

- **Web application** (`packages/web`) [packages/web/package.json:2-10]()
- **Desktop application** (`packages/electron`) [packages/electron/package.json:2-10]()
- **VS Code extension** (`packages/vscode`) [packages/vscode/package.json:1-41]()
- **Mobile application** (`packages/mobile`) [bun.lock:108-112]()

Each platform package wraps the shared React UI component library in `@openchamber/ui` (`packages/ui`) [packages/ui/package.json:2-3]() and provides a platform-tailored host environment, backend integration, and lifecycle management for that target.

For the common React UI layer shared across all these packages, see [Shared UI Library](#3). For the backend Express API and OpenCode integration, see [Backend Services](#5).

---

## Package Layout

The OpenChamber monorepo uses a bun workspace managing packages under `packages/*` [package.json:8-10]().

| Directory | npm Package | Published | Description |
|-----------|-------------|-----------|-------------|
| `packages/web` | `@openchamber/web` [packages/web/package.json:2-3]() | ✅ Public [packages/web/package.json:11-13]() | CLI (`bin/cli.js`), Express server (`server/index.js`), PWA, daemon mode [packages/web/package.json:6-10]() |
| `packages/electron` | `@openchamber/electron` [packages/electron/package.json:2-3]() | ❌ Private [packages/electron/package.json:4-4]() | Electron native desktop app (`main.mjs`, `entry.mjs`) [packages/electron/package.json:9-9](), [packages/electron/README.md:1-5]() |
| `packages/vscode` | `openchamber` [packages/vscode/package.json:2-2]() | ❌ Private [packages/vscode/package.json:7-7]() | VS Code extension sidebar and panels (`dist/extension.js`) [packages/vscode/package.json:35-42]() |
| `packages/mobile` | `@openchamber/mobile` [bun.lock:109-110]() | ❌ Private [bun.lock:110-110]() | Capacitor iOS/Android mobile shell (`@capacitor/core`) [bun.lock:111-119]() |
| `packages/ui` | `@openchamber/ui` [packages/ui/package.json:2-3]() | ❌ Private [packages/ui/package.json:4-4]() | Shared React component library (`src/main.tsx`) [packages/ui/package.json:6-6]() |

Sources: [package.json:8-10](), [packages/web/package.json:2-13](), [packages/electron/package.json:2-9](), [packages/vscode/package.json:1-42](), [packages/ui/package.json:2-6](), [bun.lock:108-119]()

---

## Architecture and Code Entity Mapping

The platform packages depend on the shared UI library and interact with the OpenCode AI backend via `@opencode/client` [package.json:133-134](). 

Title: Monorepo Package Dependency and Code Entity Mapping
```mermaid
graph TD
  subgraph "CodeEntitySpace[Monorepo Packages]"
    ui["packages/ui\n(@openchamber/ui)"]
    web["packages/web\n(@openchamber/web)"]
    electron["packages/electron\n(@openchamber/electron)"]
    vscode["packages/vscode\n(openchamber)"]
    mobile["packages/mobile\n(@openchamber/mobile)"]
  end

  web -->|"workspace:*"| ui
  electron -->|"workspace:*"| web
  vscode -->|"workspace:*"| ui
  mobile -->|"workspace:*"| ui

  ui -->|"@opencode/client"| opencode["OpenCodeBackend\n(native AI backend process)"]
  web -->|"server/index.js HTTP proxy"| opencode
```
Sources: [package.json:8-13](), [packages/web/package.json:34-36](), [packages/ui/package.json:15-50](), [packages/electron/package.json:13-14](), [packages/vscode/package.json:35-36]()

---

## Hosting and Runtime Execution Flow

All platform packages render the same React `@openchamber/ui` application [packages/ui/package.json:6-6]() but differ in their hosting entry points and runtime IPC or proxy shims.

Title: Platform Hosting Runtime Execution Flow
```mermaid
flowchart LR
  subgraph "PackageWeb[packages/web]"
    webCLI["bin/cli.js\n(CLI entry)"]
    webServer["server/index.js\n(Express server)"]
    webDist["dist/\n(Vite build)"]
    webCLI -->|"spawns"| webServer
    webServer -->|"serves"| webDist
  end

  subgraph "PackageElectron[packages/electron]"
    electronMain["dist-bundle/main.mjs\n(Main Process)"]
    preload["preload.mjs\n(IPC Shim)"]
    sidecarWeb["packages/web/server/index.js\n(Sidecar Server)"]
    electronMain -->|"starts sidecar"| sidecarWeb
    electronMain -.->|"bridges IPC"| preload
  end

  subgraph "PackageVscode[packages/vscode]"
    extEntry["dist/extension.js\n(ESBuild bundle)"]
    webviewDist["dist/webview/\n(Webview UI)"]
    extEntry -->|"loads UI webview"| webviewDist
  end

  subgraph "PackageMobile[packages/mobile]"
    capCore["@capacitor/core\n(Native bridge)"]
    mobileApp["MobileApp Renderer\n(React UI)"]
    capCore -->|"native communication"| mobileApp
  end

  browser["Browser / PWA"]
  elecWebview["Electron Chromium"]
  vscodeWebview["VS Code Webview"]
  mobileShell["iOS/Android Native Shell"]

  webDist --> browser
  electronMain --> elecWebview
  webviewDist --> vscodeWebview
  mobileApp --> mobileShell
```
Sources: [packages/web/package.json:6-10](), [packages/electron/package.json:8-10](), [packages/vscode/package.json:35-36](), [bun.lock:114-125]()

---

## Web Application (`packages/web`)

This foundational platform package provides a full web server runtime with CLI support. It is published as `@openchamber/web` [packages/web/package.json:2-13]().

- **CLI (`bin/cli.js`)**: Implements commands like `serve`, `stop`, `restart`, and `status`, managing the Express server lifecycle and update checks [packages/web/package.json:9-10]().
- **Express server (`server/index.js`)**: Serves UI assets, API routes such as session management, Git integration, terminals, tunnels, and skill execution.
- **PWA support**: Includes manifest, service worker, and offline capabilities via `vite-plugin-pwa` [packages/web/package.json:101-101]().
- **Daemon mode**: Supports background operation.
- **Cloudflare Tunnel integration**: Enables exposing local servers securely to the internet.
- **Update mechanism**: Self-updating support coordinated via CLI.

For details, see [Web Application](#2.1).

Sources: [packages/web/package.json:1-114]()

---

## Desktop Application (`packages/electron`)

The Electron package provides a native desktop app for macOS, Windows, and Linux [packages/electron/package.json:2-8]().

- Runs the main Electron process at `dist-bundle/main.mjs` controlling app lifecycle, native menus, system tray, and update process [packages/electron/package.json:9-16]().
- Spins up the local sidecar OpenChamber server by importing `@openchamber/web/server/index.js` in `main.mjs` [packages/electron/README.md:9-11]().
- Uses `preload.mjs` as an IPC shim exposing safe APIs between the UI and Node context [packages/electron/package.json:73-73]().
- Provides SSH remote support with `ssh-manager.mjs` [packages/electron/main.mjs:15-15]().
- Supports Mini Chat window, frameless window controls, Linux AppImage packaging, macOS menu integrations, and a browser/preview panel [packages/electron/package.json:60-167]().
- Implements self-update logic via `electron-updater` [packages/electron/package.json:16-17]().
- Includes "Open in" Linux app discovery and file associations via `linux-app-discovery.mjs` [packages/electron/main.mjs:91-96]().

For details, see [Desktop Application](#2.2).

Sources: [packages/electron/package.json:1-213](), [packages/electron/README.md:1-98](), [packages/electron/main.mjs:1-150]()

---

## VS Code Extension (`packages/vscode`)

This package delivers the integration of OpenChamber into VS Code as an extension sidebar and editor panels [packages/vscode/package.json:1-41]().

- Manages VS Code extension activation lifecycle (`dist/extension.js`) [packages/vscode/package.json:35-35]().
- Implements managers and webview panel providers: `OpenCodeManager`, `ChatViewProvider`, `AgentManagerPanelProvider`, and `SessionEditorPanelProvider`.
- Registers commands to support chat interactions, agent control, code explanation, commenting, and session management [packages/vscode/package.json:62-171]().
- Hosts the React UI inside VS Code webviews, using bridge runtimes for filesystem, Git, configuration, and system interactions to communicate with the native backend.
- Provides localization through `l10n` files under the `l10n` directory [packages/vscode/package.json:36-36]().
- Supports activation on commands and view visibility events [packages/vscode/package.json:37-42]().

For details, see [VSCode Extension](#2.3).

Sources: [packages/vscode/package.json:1-329]()

---

## Mobile Application (`packages/mobile`)

The mobile package enables OpenChamber on iOS and Android using Capacitor as a native shell [bun.lock:108-119]().

- Implements a Capacitor iOS/Android shell combining native APIs with React UI rendering (`MobileApp`) [bun.lock:114-119]().
- Manages connection onboarding workflows, including QR pairing via `@capacitor-mlkit/barcode-scanning` [bun.lock:113-113]() and persistent mobile connections (`mobileConnections.ts`).
- Supports native push notification registration and handling via `@capacitor/push-notifications` [bun.lock:117-117]().
- Handles deep linking into the app.
- Includes mobile-specific UI shells and styling (`mobile.css`) for optimized mobile experience.
- Provides a build pipeline integrating web assets and native project code.

For details, see [Mobile Application](#2.4).

Sources: [package.json:33-33](), [bun.lock:108-128]()

---

## Shared Build Commands

The monorepo root `package.json` defines coordinated build and development scripts to build each platform package and the shared UI:

| Script | Description |
|---------------------|----------------------------------------------|
| `bun run build:web` | Build the web package with Vite [package.json:28-28](). |
| `bun run build:ui` | Build the shared React UI components [package.json:30-30](). |
| `bun run build:electron` | Build the Electron desktop app bundle [package.json:32-32](). |
| `bun run build:mobile` | Build the mobile assets [package.json:33-33](). |
| `bun run vscode:build` | Build the VSCode extension bundle [package.json:78-78](). |

These scripts enable parallel incremental builds for smooth development and release workflows.

Sources: [package.json:24-106]()

---

For deep-dive documentation, please see the respective child pages:

- [Web Application](#2.1)
- [Desktop Application](#2.2)
- [VSCode Extension](#2.3)
- [Mobile Application](#2.4)

---

