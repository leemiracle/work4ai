# Page: OpenMausBot Overview

# OpenMausBot Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



OpenMausBot is a local-first AI agent platform structured as an intelligent messaging application. It enables users to coordinate a team of AI bots—each backed by local or cloud models—that interact with the local operating system, mobile companions, and cloud environments. 

The project prioritizes data ownership, storing transcripts, keys, credentials, and event logs locally under `~/.openmausbot` by default [server/store.ts:1-10](), [server/config.ts:1-5]().

## System Architecture

OpenMausBot uses a strict three-process model to separate the desktop shell interface, orchestration logic, and native platform integrations.

### The Three-Process Model

1. **Electron Main Process**: Operates as the desktop shell (`electron/main.mjs`), supervising the application lifecycle, managing native OS integrations (such as macOS screen capture and speech helpers), and registering secure IPC handlers [electron/main.mjs:1-40]().
2. **React Frontend**: A Single Page Application (SPA) built with React 19 and Tailwind CSS (`src/state/store.tsx`) [src/state/store.tsx:1-15](). It handles the UI workspace, chat rendering, and communicates with the harness server via a typed REST API and a Server-Sent Events (SSE) stream [src/state/store.tsx:1-20]().
3. **Node.js Harness Server**: The central orchestrator running on port `8799` by default (`server/index.ts`) [server/index.ts:1-15](). It manages provider drivers, state persistence (`Store` and SQLite message-db), and normalizes heterogeneous provider APIs into a unified event bus [server/store.ts:1-25]().

### Process Interaction Diagram

The following diagram bridges natural language concepts (such as user interface requests and process supervision) to concrete code entities and communication protocols.

**System Component Map**
```mermaid
graph TD
    subgraph "Electron Shell (Native Space)"
        Main["electron/main.mjs"]
        CUA["electron/cua.mjs"]
        Speech["electron/speech.mjs"]
    end

    subgraph "Harness Server (Node.js Space)"
        Index["server/index.ts"]
        Registry["server/harness/registry.ts"]
        Bus["server/harness/bus.ts"]
        Store["server/store.ts"]
    end

    subgraph "Frontend (React Space)"
        StoreProvider["src/state/store.tsx"]
        UI["src/components/ChatView.tsx"]
    end

    UI -- "HTTP POST /api/bots/:id/respond" --> Index
    Index -- "Dispatch" --> Registry
    Registry -- "Events" --> Bus
    Bus -- "SSE /api/events" --> StoreProvider
    Main -- "IPC screen:frame" --> StoreProvider
    Main -- "Spawns" --> Index
```
Sources: [server/index.ts:1-20](), [electron/main.mjs:1-40](), [src/state/store.tsx:1-25]()

## Major Subsystems

OpenMausBot encompasses several architectural subsystems bridging desktop tools, mobile devices, and cloud backends:

- **Provider Drivers**: Standardized through the driver SPI (`server/contracts.ts`), integrating Claude, Codex, ACP frameworks, and OpenAI-compatible endpoints.
- **Computer Use & Cloud Boxes**: Running tasks locally via `cua-driver`, via local container runtimes (`container-computer.ts`), or remote VPS and cloud boxes (`box.ts`).
- **Mobile Companions & Sidecar**: Node-based companion sidecars (`companion/`) pairing with native iOS (`ios/`) and Android (`android/`) apps over encrypted WebSocket tunnels.
- **Cloud Offering**: Headless home servers and enterprise entitlement handling (`enterprise/`) for multi-tenant fleet deployments.

### Avatar & Identity

The "SupaMaus" mascot system provides dynamic visual feedback for bot states across web and mobile clients [server/store.ts:1-38]().

**Mascot Logic Association**
```mermaid
graph LR
    subgraph "Code Entity Space"
        E["expressionForBot()"]
        MC["MausColor Type"]
        MA["BotAvatar Component"]
    end

    subgraph "Natural Language Space"
        Busy["focused expression"]
        Unread["surprised expression"]
        Error["worried expression"]
    end

    E -- "bot.busy == true" --> Busy
    E -- "bot.unread == true" --> Unread
    E -- "tool.ok == false" --> Error
    MA -- "renders" --> E
```
Sources: [server/store.ts:1-38](), [src/state/store.tsx:1-50]()

## Child Sections

For detailed technical documentation on specific subsystems, refer to the following pages:

- [Getting Started & Development Setup](#1.1) — Clone repository, `pnpm install`, `dev:server`/`dev:desktop`, and the build pipeline (`tsc`, Vite, `swiftc`, `electron-builder`).
- [Repository Structure](#1.2) — Comprehensive directory map of `electron/`, `server/`, `src/`, `companion/`, `ios/`, `android/`, `cloudflare/`, and other top-level modules.
- [Self-Hosting & CLI](#1.3) — Documentation for headless server mode (`server/cli.ts`), multi-tenant fleet hosting, Docker/Podman container assets, and CLI onboarding.

---

# Page: Getting Started & Development Setup

# Getting Started & Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



This page details the local environment configuration, dependency management, development execution workflows, and the end-to-end production build pipeline for OpenMausBot. OpenMausBot is architected as a local-first system spanning an Electron main shell (`electron/main.mjs`), a React frontend (`src/`), a Node.js harness server (`server/index.ts`), a companion sidecar (`companion/src/index.ts`), and platform-native CUA (Computer Use Agent) binaries [package.json:18,33,36](), [electron-builder.yml:34-48]().

## Development Prerequisites

Setting up a local development environment requires the following toolchain versions and system dependencies:
*   **Node.js**: Version `24` or higher is strictly required [package.json:19-21]().
*   **pnpm**: Version `10.33.0`, managed via Corepack [package.json:22]().
*   **Swift & Xcode Command Line Tools**: Required on macOS for compiling native helpers such as `speech-helper.swift` [electron-builder.yml:37-44](), [package.json:59]().
*   **Agent CLIs**: At least one local agent binary (`claude` or `codex`) must be installed and authenticated in your shell's `PATH` for bot execution drivers to spawn successfully [CONTRIBUTING.md:20-23]().

Sources: [package.json:19-22](), [electron-builder.yml:37-44](), [CONTRIBUTING.md:20-23]()

## Installation & Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/milind-soni/OpenMausBot.git
    cd OpenMausBot
    ```

2.  **Install Dependencies**:
    ```bash
    pnpm install
    ```
    This resolves all workspace dependencies specified in [package.json:93-131]() using `pnpm-lock.yaml`.

3.  **Prepare Cloudflare Tunnel Binary**:
    Development mode requires the `cloudflared` binary for the companion tunnel and preview endpoints. Run the preparation script to fetch and verify the pinned executable for your host architecture:
    ```bash
    node scripts/prepare-cloudflared.mjs --current
    ```

Sources: [package.json:65](), [scripts/prepare-cloudflared.mjs](), [electron-builder.yml:58-64]()

---

## Running in Development Mode

OpenMausBot operates concurrently across three primary runtime processes during development. Each layer communicates via local loopback sockets and shared IPC channels.

### 1. Harness Server (`dev:server`)
The harness server orchestrates provider drivers, SQLite state storage, and the central event bus [CONTRIBUTING.md:76-80]().
```bash
pnpm dev:server
```
This executes `server/dev-server.ts` (or the harness entrypoint) via Node's experimental strip-types loader [package.json:36](). It binds by default to port `8799`, managing all spawned agent subprocesses.

### 2. Vite Frontend Dev Server (`dev`)
The React SPA handles user interactions, rendering chat views, avatars, and configuration panels [CONTRIBUTING.md:81]().
```bash
pnpm dev
```
Vite serves the application on local loopback with Hot Module Replacement (HMR) enabled [package.json:29](). It proxies incoming API requests directly to the harness server running on port `8799`.

### 3. Electron Desktop Shell (`dev:desktop`)
The Electron shell wraps the React frontend and manages native desktop permissions, menus, and the CUA driver [CONTRIBUTING.md:82]().
```bash
pnpm dev:desktop
```
This script runs `node scripts/prepare-cloudflared.mjs --current` followed by launching `electron .` [package.json:40](). The main entry point is `electron/main.mjs` [package.json:18]().

### Development Process & Code Entity Mapping

The following diagram associates runtime development processes with their underlying code entities across the workspace, bridging natural language spaces to code entities.

```mermaid
graph TD
    subgraph "RuntimeProcessSpace"
        VITE_PROC["ViteDevServer"]
        SRV_PROC["HarnessServer"]
        ELEC_PROC["ElectronDesktopShell"]
        COMP_PROC["CompanionSidecar"]
    end

    subgraph "CodeEntitySpace"
        SRC_DIR["src/ (React SPA)"]
        SRV_CODE["server/dev-server.ts (Node.js)"]
        MAIN_CODE["electron/main.mjs (Electron Main)"]
        COMP_CODE["companion/src/index.ts (Sidecar)"]
    end

    SRC_DIR -->|"HMR/Bundling"| VITE_PROC
    SRV_CODE -->|"Node Execution"| SRV_PROC
    MAIN_CODE -->|"Electron Lifecycle"| ELEC_PROC
    COMP_CODE -->|"Sidecar Core"| COMP_PROC

    VITE_PROC -->|"Proxy /api"| SRV_PROC
    ELEC_PROC -->|"loadURL()"| VITE_PROC
    ELEC_PROC -->|"IPC Preload Bridge"| SRC_DIR
    SRV_CODE -->|"EventBus / SSE"| SRC_DIR
```
Sources: [package.json:18,29,33,36,40](), [electron/main.mjs](), [server/dev-server.ts]()

---

## Production Build Pipeline

The production pipeline compiles TypeScript sources, bundles the React frontend, packages native sidecars, and invokes `electron-builder` to assemble standalone installers for macOS, Windows, and Linux [package.json:41-76](), [electron-builder.yml:1-160]().

### Build Pipeline Stages

1.  **Type Checking & Compilation**:
    *   `tsc -b`: Typechecks frontend and shared workspace projects [package.json:41-42]().
    *   `tsc -p tsconfig.server.json`: Validates backend TypeScript types for `server/`, `companion/`, and `enterprise/` [package.json:41-42]().
2.  **Frontend Bundling**:
    *   `vite build`: Bundles the React application into `dist/` [package.json:41](), [electron-builder.yml:84-85]().
3.  **Harness & Companion Compilation**:
    *   `build:server`: Compiles the server via `tsc -p tsconfig.server.build.json` and packages runtime assets into `dist-server/` [package.json:57](), [electron-builder.yml:86-87]().
    *   `build:companion`: Compiles the companion sidecar into `dist-companion/` [package.json:58](), [electron-builder.yml:90-91]().
4.  **Native Tool Staging**:
    *   `build:cua`: Invokes `scripts/prepare-cua.mjs` (macOS), `scripts/prepare-cua-win.mjs` (Windows), or `scripts/prepare-cua-linux.mjs` (Linux) to stage the Rust-based `cua-driver` executable and native SDK into `dist-native/` outside the ASAR archive [package.json:60-61,69-70](), [electron-builder.yml:120-123]().
    *   `build:cloudflared` & `build:browser`: Staged via `scripts/prepare-cloudflared.mjs` and `scripts/prepare-browser.mjs` [package.json:65-66]().

### Source-to-Distribution Data Flow

The diagram below maps source code directories through their respective build scripts and packaging targets into final distribution artifacts.

```mermaid
graph LR
    subgraph "SourceSpace"
        S_SRC["src/ (React SPA)"]
        S_SRV["server/ (Node Backend)"]
        S_COMP["companion/ (Sidecar)"]
        S_CUA["scripts/prepare-cua.mjs"]
    end

    subgraph "BuildEngine"
        B_VITE["vite build"]
        B_TSC["tsc (Server Build)"]
        B_ESB["esbuild / tsc-build"]
        B_PREP["scripts/prepare-*.mjs"]
    end

    subgraph "ResourceStaging"
        R_UI["dist/ (ui/)"]
        R_SRV["dist-server/ (server/)"]
        R_COMP["dist-companion/ (companion/)"]
        R_NATIVE["dist-native/ (cua-driver)"]
    end

    subgraph "PackagerTarget"
        EB["electron-builder.yml"]
        OUT["release/ (DMG, AppImage, NSIS)"]
    end

    S_SRC --> B_VITE --> R_UI
    S_SRV --> B_TSC --> R_SRV
    S_COMP --> B_ESB --> R_COMP
    S_CUA --> B_PREP --> R_NATIVE

    R_UI --> EB
    R_SRV --> EB
    R_COMP --> EB
    R_NATIVE --> EB
    EB --> OUT
```
Sources: [package.json:41-76](), [electron-builder.yml:34-96](), [scripts/prepare-cua.mjs]()

---

## Packaging, Security, and Post-Pack Hooks

Packaging is governed by `electron-builder.yml`. Because the application separates its core execution engines (Electron shell, Vite UI, Node.js harness server), runtime dependencies are excluded from the ASAR archive (`asar: true`), shipping instead as clean resource trees via `extraResources` [electron-builder.yml:34-96]().

### Post-Pack File Integrity (`after-pack.mjs`)
Electron-builder normalizes copied directory permissions to `0775`. For Linux CUA trust boundaries and executable execution checks, `scripts/after-pack.mjs` executes immediately after resource copying [electron-builder.yml:25-27]():
*   Validates directory and file permissions (`0755` for executables, `0644` for manifests and licenses).
*   Verifies that packaged cloudflared binaries match expected target architectures (`darwin-arm64`, `darwin-x64`, `linux-x64`, `win32-x64`).
*   Enforces browser bundle manifest existence and architecture validity.

Sources: [electron-builder.yml:25-27](), [scripts/after-pack.mjs]()

### Summary of Development & Build Commands

| Command | Target / Description | Cited Source |
| :--- | :--- | :--- |
| `pnpm dev` | Starts Vite UI development server | [package.json:29]() |
| `pnpm dev:server` | Starts Node.js harness server on port `8799` | [package.json:36]() |
| `pnpm dev:desktop` | Prepares cloudflared and boots Electron main shell | [package.json:40]() |
| `pnpm build` | Typechecks frontend/server and builds Vite UI | [package.json:41]() |
| `pnpm package:mac` | Stages native dependencies and builds macOS DMG/ZIP | [package.json:73](), [electron-builder.yml:97-159]() |
| `pnpm package:linux` | Stages binaries and builds Ubuntu `.deb`/`AppImage` | [package.json:75](), [electron-builder.yml:1-160]() |
| `pnpm package:win` | Stages Windows CUA/cloudflared and builds NSIS installer | [package.json:74](), [electron-builder.yml:1-160]() |
| `pnpm test` | Executes Vitest test suite across server and electron | [package.json:43-44]() |

Sources: [package.json:23-92](), [electron-builder.yml:1-160]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



OpenMausBot is organized as a monorepo containing multiple execution environments and platform targets: the Electron desktop shell, a Node.js harness server, a React frontend SPA, mobile companions (iOS and Android), infrastructure workers, container host connectors, and modular skill definitions [README.md:57-73](), [CONTRIBUTING.md:69-82](). The architecture implements a three-process model where the Electron main process manages native capabilities and OS-level security boundaries, the Node.js harness owns bot orchestration and provider drivers, and the React frontend renders the user interface.

## Core Directory Map

| Directory | Purpose | Key Subpaths & Files |
| :--- | :--- | :--- |
| `electron/` | Desktop shell logic, IPC bridge, and native macOS/Linux integrations. | `electron/main.mjs`, `electron/cua.mjs`, `electron/speech.mjs`, `electron/preload.cjs`, `electron/updater.mjs` [CONTRIBUTING.md:79-80]() |
| `server/` | Node.js harness server (central orchestrator, HTTP/SSE API, persistence). | `server/index.ts`, `server/store.ts`, `server/drivers/`, `server/harness/`, `server/cli.ts` [CONTRIBUTING.md:72-76](), [package.json:34]() |
| `src/` | React frontend single-page application (SPA). | `src/state/store.tsx`, `src/components/ChatView.tsx`, `src/styles.css` [CONTRIBUTING.md:78](), [scripts/testing/file-size-ratchet.test.ts:20-31]() |
| `companion/` | Node.js companion sidecar for remote and mobile device connectivity. | `companion/src/index.ts`, `companion/src/proxy.ts`, `companion/src/routes.ts` [package.json:33]() |
| `connector/` | Node.js agent for Docker hosts (enrollment, heartbeats, jobs, seccomp). | `connector/protocol.ts`, host health checks and security profiles [.gitattributes:11-12]() |
| `ios/` | Native SwiftUI mobile companion application for iOS. | `Sources/CompanionCore/`, `CompanionClient.swift`, `Session.swift` [scripts/mascot-bodies/generated.test.mjs:17-21]() |
| `android/` | Native Android mobile application (Jetpack Compose and Kotlin). | `app/src/main/kotlin/`, `Client.kt`, `Session.kt` [scripts/mascot-bodies/generated.test.mjs:22]() |
| `cloudflare/` | Cloudflare Workers for installation control planes and API bridges. | `cloudflare/control-plane/`, `cloudflare/composio-broker/` [package.json:84-91]() |
| `apps/docs/` | Project documentation site source (Next.js / Fumadocs). | Content catalog, guides, and self-hosting documentation [package.json:30-32]() |
| `enterprise/` | Enterprise licensing hooks, organization branding, and managed policies. | Organization settings and compliance extensions |
| `evals/` | Golden and live evaluation suites, scorers, scenarios, and judges. | `evals/runners/run-evals.ts`, `evals/golden/` [package.json:39]() |
| `skills/` | MCP skill definitions, device control harnesses, and playbooks. | `skills/phone-harness/SKILL.md` [electron-builder.yml:90-91]() |
| `shared/` | Cross-environment wire models, types, and protocol definitions. | `shared/wire.ts`, `shared/approval-mode.ts`, `shared/mascot-bodies.ts` [shared/wire.ts:1-12](), [.gitattributes:6]() |
| `third_party/` | Vendored runtime components, patched integrations, and engines. | `third_party/browser/`, `third_party/opencode/`, `third_party/t3-code/` [electron-builder.yml:58-81]() |
| `deploy/` | Self-hosting assets, Dockerfiles, and Podman deployment scripts. | `deploy/podman/`, `deploy/fly/`, `Dockerfile` [.gitattributes:9](), [electron-builder.yml:181]() |

**Sources:** [README.md:57-73](), [CONTRIBUTING.md:69-82](), [package.json:30-91](), [electron-builder.yml:58-91](), [shared/wire.ts:1-12]()

---

## Detailed Directory Specifications

### `electron/`
The native shell hosting the application window and orchestrating platform-specific capabilities. It manages the lifecycle of the embedded harness server and local execution guards [docs/linux-desktop.md:3-9]().
*   **Main Process & IPC**: `electron/main.mjs` initializes the window, handles port hunting for the harness server, and spawns native helpers [scripts/testing/file-size-ratchet.test.ts:21](). The main process also manages secure credentials and data directory leases [electron/main.mjs:100-105]().
*   **CUA Driver Integration**: `electron/cua.mjs` manages the local computer-use daemon (`cua-driver`), enforcing permission boundaries and secure socket creation on macOS and supported Linux desktop environments [docs/computer-use-integration.md:39-62]().
*   **Preload Bridge**: `electron/preload.cjs` exposes a restricted IPC surface (`window.ogb`) to the React renderer layer [electron/preload.cjs:1-10]().

**Sources:** [docs/linux-desktop.md:3-9](), [docs/computer-use-integration.md:39-78](), [scripts/testing/file-size-ratchet.test.ts:21](), [electron/main.mjs:100-105](), [electron/preload.cjs:1-10]()

### `server/`
The core logic engine of OpenMausBot. It acts as an autonomous orchestrator that translates user instructions into provider-specific CLI or API invocations [CONTRIBUTING.md:72-76](). The main entry point is `server/index.ts` [server/index.ts:1-15627]().
*   **Driver SPI**: `server/contracts.ts` defines the `ProviderDriver` interface and canonical runtime event types [CONTRIBUTING.md:72-73]().
*   **Providers**: `server/drivers/` contains individual integrations for Claude (`server/drivers/claude.ts`), Codex (`server/drivers/codex.ts`), and other model endpoints [CONTRIBUTING.md:74](), [scripts/testing/file-size-ratchet.test.ts:24-26]().
*   **Harness Bus**: `server/harness/bus.ts` manages the `EventBus` fan-in and `server/registry.ts` handles `ProviderRegistry` lifecycle [CONTRIBUTING.md:74-75]().
*   **Persistence**: `server/store.ts` handles local JSON and SQLite message storage under `~/.openmausbot` [CONTRIBUTING.md:81-82](), [scripts/testing/file-size-ratchet.test.ts:22](). This includes `bots.json`, `groups.json`, and the SQLite `message-db.ts` [server/store.ts:1-2303]().
*   **Configuration**: `server/config.ts` manages application settings, feature flags, and credential narrowing [server/config.ts:1-1265]().

**Sources:** [CONTRIBUTING.md:72-82](), [scripts/testing/file-size-ratchet.test.ts:22-26](), [shared/wire.ts:1-26](), [server/index.ts:1-15627](), [server/store.ts:1-2303](), [server/config.ts:1-1265]()

### `src/`
The React 19 frontend application providing the chat interface, model picker, computer preview viewport, and settings panels [README.md:15-16]().
*   **State Management**: `src/state/store.tsx` manages `AppState`, reducer loops, optimistic updates, and Server-Sent Events (SSE) synchronization [scripts/testing/file-size-ratchet.test.ts:20](), [src/state/store.tsx:1-3349]().
*   **Components**: Chat rendering (`src/components/ChatView.tsx`), the composer (`src/components/Composer.tsx`), settings modals (`src/components/SettingsModal.tsx`), and mascot avatar views [scripts/testing/file-size-ratchet.test.ts:31](), [src/components/ChatView.tsx:1-1306](), [src/components/Composer.tsx:1-978](), [src/components/SettingsModal.tsx:1-721]().
*   **Styling**: `src/styles.css` defines design tokens, skins, and global styles [src/styles.css:1-3474]().

**Sources:** [README.md:15-16](), [scripts/testing/file-size-ratchet.test.ts:20-31](), [shared/wire.ts:1-12](), [src/state/store.tsx:1-3349](), [src/components/ChatView.tsx:1-1306](), [src/components/Composer.tsx:1-978](), [src/components/SettingsModal.tsx:1-721](), [src/styles.css:1-3474]()

### `companion/`, `connector/`, `ios/`, and `android/`
The companion stack and host connectors allow remote devices and Docker hosts to securely tunnel into the desktop harness or self-hosted server.
*   **`companion/`**: A Node.js sidecar providing WebSocket/HTTP proxying, scrubbed event streams, and device pairing (`companion/src/index.ts`) [package.json:33](). Key files include `companion/src/proxy.ts` for allowlisting and scrubbing, and `companion/src/routes.ts` for API endpoints [companion/src/index.ts:1-10]().
*   **`connector/`**: A Node daemon running on Docker hosts for automated health checks, protocol heartbeats, and job execution [.gitattributes:11-12]().
*   **`ios/`**: SwiftUI application featuring `Session.swift` and `CompanionClient.swift` for mobile chat and telemetry [scripts/mascot-bodies/generated.test.mjs:17-21]().
*   **`android/`**: Kotlin and Jetpack Compose application managing foreground connection services and secure token storage [scripts/mascot-bodies/generated.test.mjs:22]().

**Sources:** [package.json:33](), [.gitattributes:11-12](), [scripts/mascot-bodies/generated.test.mjs:17-22](), [companion/src/index.ts:1-10]()

### `cloudflare/`, `enterprise/`, `evals/`, `skills/`, `shared/`, `third_party/`, and `deploy/`
*   **`cloudflare/`**: Workers handling authentication, D1 database migrations, and managed tunnels (`cloudflare/control-plane/`, `cloudflare/composio-broker/`) [package.json:84-91](). The `control-plane` worker manages installations and Better Auth OTP [cloudflare/control-plane/src/auth.ts:1-10](), [cloudflare/control-plane/src/otp-rate-limit.ts:1-10]().
*   **`enterprise/`**: Code hooks and validation logic for organizational licensing and policy branding. This layer is source-available and integrates via `server/enterprise.ts` [enterprise/README.md:1-5]().
*   **`evals/`**: Golden and live evaluation test suites, scorers, and mock provider harnesses [package.json:39]().
*   **`skills/`**: Standalone MCP skill packs such as `skills/phone-harness/SKILL.md` for ADB device proxying [electron-builder.yml:90-91]().
*   **`shared/`**: Canonical types and wire projections (`shared/wire.ts`) shared across the server and companion apps [shared/wire.ts:1-10](). This includes `WireBot`, `WireGroup`, and `WireTask` definitions [shared/wire.ts:13-20]().
*   **`third_party/`**: Vendored assets and runtimes (such as injected Playwright packages and models catalogs) [electron-builder.yml:58-81](). This includes `puppeteer` [third_party/puppeteer/README.md:1-5]().
*   **`deploy/`**: Deployment manifests, Podman setup scripts, and container assets [.gitattributes:9](), [electron-builder.yml:181](). This includes `Dockerfile` and `podman` assets [deploy/podman/README.md:1-5]().

**Sources:** [package.json:39-91](), [electron-builder.yml:58-91](), [shared/wire.ts:1-20](), [.gitattributes:9](), [cloudflare/control-plane/src/auth.ts:1-10](), [cloudflare/control-plane/src/otp-rate-limit.ts:1-10](), [enterprise/README.md:1-5](), [third_party/puppeteer/README.md:1-5](), [deploy/podman/README.md:1-5]()

---

## Architectural Data Flow & Entity Mapping

### Natural Language Space to Code Entity Mapping: System Architecture
This diagram bridges natural language functional concepts to exact codebase entities, tying user-facing components to their implementing source files and routes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DESKTOP["Desktop Shell Window"]
        NL_HARNESS["Agent Harness Server"]
        NL_FRONTEND["React Chat UI"]
        NL_SIDEBAR["Sidebar & Threads"]
        NL_DRIVERS["Model Drivers"]
        NL_CONFIG["Configuration & Secrets"]
        NL_PERSISTENCE["State Persistence"]
    end

    subgraph "Code Entity Space"
        CE_MAIN["electron/main.mjs"]
        CE_INDEX["server/index.ts"]
        CE_STORE_FE["src/state/store.tsx"]
        CE_SIDEBAR["src/components/Sidebar.tsx"]
        CE_CLAUDE["server/drivers/claude.ts"]
        CE_CODEX["server/drivers/codex.ts"]
        CE_CONFIG_SRV["server/config.ts"]
        CE_STORE_SRV["server/store.ts"]
    end

    NL_DESKTOP --> CE_MAIN
    NL_HARNESS --> CE_INDEX
    NL_FRONTEND --> CE_STORE_FE
    NL_SIDEBAR --> CE_SIDEBAR
    NL_DRIVERS --> CE_CLAUDE
    NL_DRIVERS --> CE_CODEX
    NL_CONFIG --> CE_CONFIG_SRV
    NL_PERSISTENCE --> CE_STORE_SRV
    CE_INDEX -- "Uses" --> CE_CONFIG_SRV
    CE_INDEX -- "Uses" --> CE_STORE_SRV
    CE_STORE_FE -- "API Calls" --> CE_INDEX
```
**Sources:** [CONTRIBUTING.md:72-81](), [scripts/testing/file-size-ratchet.test.ts:19-26](), [server/index.ts:1-15627](), [server/config.ts:1-1265](), [server/store.ts:1-2303](), [src/state/store.tsx:1-3349](), [src/components/Sidebar.tsx:1-1689]()

### Execution Architecture & Data Flow
This diagram maps source code entities to their build outputs and execution boundaries in packaged distributions.

```mermaid
graph TD
    subgraph "Source Space"
        S_FE["src/ (React SPA)"]
        S_SRV["server/ (Node.js Harness)"]
        S_COMP["companion/ (Node.js Sidecar)"]
        S_EL["electron/ (Main Process)"]
        S_SHARED["shared/ (Wire Models)"]
    end

    subgraph "Build Pipeline"
        B_VITE["vite build"]
        B_TSC["tsc compilation"]
        B_EL_BUILDER["electron-builder packaging"]
    end

    subgraph "Runtime Process Model"
        P_MAIN["Electron Main Process (electron/main.mjs)"]
        P_SRV["Harness Server (server/index.ts)"]
        P_SIDE["Companion Sidecar (companion/src/index.ts)"]
        P_REND["Renderer SPA (src/App.tsx)"]
    end

    S_FE --> B_VITE --> P_REND
    S_SRV --> B_TSC --> P_SRV
    S_COMP --> B_TSC --> P_SIDE
    S_EL --> B_TSC --> P_MAIN
    S_SHARED --> B_TSC
    S_SHARED --> B_VITE

    P_MAIN -- "Spawns/Manages" --> P_SRV
    P_MAIN -- "Spawns/Manages" --> P_SIDE
    P_MAIN -- "Hosts" --> P_REND
    P_REND -- "IPC/HTTP" --> P_MAIN
    P_REND -- "HTTP/SSE" --> P_SRV
    P_SRV -- "IPC/HTTP" --> P_SIDE
```
**Sources:** [package.json:28-60](), [CONTRIBUTING.md:68-79](), [scripts/testing/file-size-ratchet.test.ts:19-21](), [electron-builder.yml:1-200]()

### Mobile & Remote Companion Tunneling Flow
This diagram details how mobile clients communicate through cloud control planes or direct sidecar tunnels to the local harness server, associating them with concrete classes and modules.

```mermaid
graph LR
    subgraph "Mobile Client Space"
        IOS_APP["iOS App (ios/App.swift)"]
        IOS_CORE["iOS Core (ios/Sources/CompanionCore/Session.swift)"]
        AND_APP["Android App (android/app/src/main/kotlin/...)"]
        AND_CORE["Android Core (android/core/src/main/kotlin/Session.kt)"]
    end

    subgraph "Cloudflare Infrastructure"
        CP_WORKER["Control Plane Worker (cloudflare/control-plane/)"]
        CF_TUNNEL["Cloudflare Tunnel Proxy"]
        RELAY_SVC["Relay Service (relay/src/server.ts)"]
    end

    subgraph "Local Execution Environment"
        EL_MAIN["Electron Main Process (electron/main.mjs)"]
        COMP_SIDE["Companion Sidecar (companion/src/index.ts)"]
        HARNESS_SRV["Harness Server (server/index.ts)"]
    end

    IOS_APP --> IOS_CORE
    AND_APP --> AND_CORE

    IOS_CORE -- "WebSocket" --> RELAY_SVC
    AND_CORE -- "WebSocket" --> RELAY_SVC
    RELAY_SVC -- "WebSocket" --> COMP_SIDE

    COMP_SIDE -- "HTTP/WebSocket" --> HARNESS_SRV
    EL_MAIN -- "Manages" --> COMP_SIDE
    EL_MAIN -- "Interacts with" --> CP_WORKER
    CP_WORKER -- "Provisions" --> CF_TUNNEL
    CF_TUNNEL -- "Connects to" --> COMP_SIDE
```
**Sources:** [package.json:31-32](), [electron/main.mjs:33-49](), [scripts/testing/file-size-ratchet.test.ts:21](), [cloudflare/control-plane/package.json:1-10](), [relay/src/server.ts:1-10](), [companion/src/index.ts:1-10]()

---

## Build, Verification, and Packaging Pipeline

The repository utilizes structured build scripts defined at the root level to validate and package each environment:
*   `pnpm dev:server`: Boots the harness server locally on `127.0.0.1:8799` [package.json:36]()
*   `pnpm dev`: Launches the Vite development server for the frontend [package.json:29]()
*   `pnpm dev:desktop`: Starts the Electron container shell alongside the running services [package.json:40]()
*   `pnpm typecheck`: Executes TypeScript validation across both application code and server packages [package.json:42]()
*   `pnpm test`: Runs the Vitest test suites covering server units, driver contracts, and API smoke tests [package.json:43]()
*   `pnpm build`: Compiles TypeScript for both client and server, then builds the Vite frontend [package.json:41]()
*   `pnpm package:mac`, `pnpm package:win`, `pnpm package:linux`: Commands to build platform-specific Electron installers using `electron-builder` [package.json:73-77]()

**Sources:** [CONTRIBUTING.md:28-34](), [package.json:23-77]()

---

# Page: Self-Hosting & CLI

# Self-Hosting & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [deploy/fly/Caddyfile](deploy/fly/Caddyfile)
- [deploy/fly/Caddyfile.tls](deploy/fly/Caddyfile.tls)
- [deploy/fly/Caddyfile.tunnel](deploy/fly/Caddyfile.tunnel)
- [deploy/fly/edge-routes.caddy](deploy/fly/edge-routes.caddy)
- [docs/cli-onboarding.md](docs/cli-onboarding.md)
- [docs/cloud-pro.md](docs/cloud-pro.md)
- [docs/deploy-vps.md](docs/deploy-vps.md)
- [docs/self-hosting.md](docs/self-hosting.md)
- [docs/verification/README.md](docs/verification/README.md)
- [docs/verification/safety-floor.md](docs/verification/safety-floor.md)
- [electron/managed-companion-tunnel.d.mts](electron/managed-companion-tunnel.d.mts)
- [electron/managed-companion-tunnel.mjs](electron/managed-companion-tunnel.mjs)
- [electron/managed-companion-tunnel.test.mjs](electron/managed-companion-tunnel.test.mjs)
- [scripts/docker-image.test.ts](scripts/docker-image.test.ts)
- [server/browser-upload-security.test.ts](server/browser-upload-security.test.ts)
- [server/browser-upload.test.ts](server/browser-upload.test.ts)
- [server/browser-upload.ts](server/browser-upload.ts)
- [server/cli-api-setup.test.ts](server/cli-api-setup.test.ts)
- [server/cli-api-setup.ts](server/cli-api-setup.ts)
- [server/cli-lifecycle.test.ts](server/cli-lifecycle.test.ts)
- [server/cli-phone-setup.test.ts](server/cli-phone-setup.test.ts)
- [server/cli-phone-setup.ts](server/cli-phone-setup.ts)
- [server/cli-probe-env.test.ts](server/cli-probe-env.test.ts)
- [server/cli-setup.test.ts](server/cli-setup.test.ts)
- [server/cli-setup.ts](server/cli-setup.ts)
- [server/cli.test.ts](server/cli.test.ts)
- [server/cli.ts](server/cli.ts)
- [server/cloud-home-address.test.ts](server/cloud-home-address.test.ts)
- [server/cloud-home-server.test.ts](server/cloud-home-server.test.ts)
- [server/cloud-home-start.ts](server/cloud-home-start.ts)
- [server/cloud-home.test.ts](server/cloud-home.test.ts)
- [server/cloud-home.ts](server/cloud-home.ts)
- [server/moved-paths-repair.test.ts](server/moved-paths-repair.test.ts)
- [server/moved-paths-repair.ts](server/moved-paths-repair.ts)
- [server/notification-routing.e2e.test.ts](server/notification-routing.e2e.test.ts)
- [server/notify.test.ts](server/notify.test.ts)
- [server/notify.ts](server/notify.ts)
- [server/testing/control-plane-stub.ts](server/testing/control-plane-stub.ts)
- [server/testing/sse.test.ts](server/testing/sse.test.ts)
- [server/testing/sse.ts](server/testing/sse.ts)
- [server/tunnel.test.ts](server/tunnel.test.ts)
- [server/tunnel.ts](server/tunnel.ts)
- [server/workspace-backup-paths.ts](server/workspace-backup-paths.ts)
- [shared/notification.ts](shared/notification.ts)
- [shared/upload-limits.ts](shared/upload-limits.ts)
- [src/lib/notify.test.ts](src/lib/notify.test.ts)
- [src/lib/notify.ts](src/lib/notify.ts)
- [src/pair/BrowserSignInPage.test.ts](src/pair/BrowserSignInPage.test.ts)
- [src/pair/BrowserSignInPage.tsx](src/pair/BrowserSignInPage.tsx)

</details>



## Purpose & Scope

This page documents the self-hosting architecture, headless runtime mechanics, CLI management interface (`server/cli.ts`), npm packaging pipeline (`scripts/build-npm-package.mjs`), and containerized deployment assets (`deploy/`) for OpenMausBot. The self-hosting subsystem enables running the Node.js harness server persistently on remote infrastructure—such as a VPS, a home server, or a dedicated container—while connecting remote clients (browsers, desktop apps, and companion mobile apps) over authenticated tunnels or private networks (`[docs/self-hosting.md:1-21]()`).

---

## 1. Architecture & Security Model: Loopback Trust & Remote Workspace

The core security architecture of OpenMausBot relies on a **loopback-only binding model**. By default, the harness server binds strictly to `127.0.0.1`, ensuring that any process capable of reaching the local port possesses full control over workspace state and auxiliary agent tools (`[docs/self-hosting.md:7-12]()`). To support remote clients without sacrificing security, OpenMausBot implements a remote workspace protocol featuring stable server identifiers, cryptographic two-stage pairing, and token-based session verification.

```mermaid
graph TD
    Client["RemoteClient"] -->|"HTTPS / Tunnel"| Proxy["ProxyLayer"]
    Proxy -->|"Loopback Target"| Harness["HarnessServer"]
    Harness -->|"Loopback Bind"| Socket["LocalhostSocket"]
    
    subgraph "Code Entity Space"
        Harness --- ServerEntry["server/openmausbot.ts"]
        Proxy --- TunnelMod["server/tunnel.ts"]
        Harness --- AuthMod["server/request-auth.ts"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for remote request flow and security boundaries.*

Sources: `[docs/self-hosting.md:1-13]`, `[server/cli.ts:1-28]()`

---

## 2. Headless CLI Engine & Lifecycle

The command-line interface implemented in `server/cli.ts` acts as the primary supervisor for headless deployments, supporting administrative actions, workspace initialization, and secure tunnel orchestration (`[server/cli.ts:1-60]()`). 

```mermaid
graph TD
    CLI["CommandLineInvocation"] -->|"parseArgs()"| Parser["server/cli.ts:parseArgs"]
    Parser -->|"Setup Command"| Setup["server/cli-prompts.ts"]
    Parser -->|"Serve Command"| Server["server/openmausbot.ts"]
    Parser -->|"Tunnel Command"| Tunnel["server/tunnel.ts:startTunnel"]
    Parser -->|"Fleet Command"| Fleet["server/fleet-cli.ts:runFleetCommand"]

    subgraph "Code Entity Space"
        Parser --- CliParser["server/cli.ts:124-164"]
        Server --- HarnessStart["server/index.ts"]
        Tunnel --- TunnelStart["server/tunnel.ts"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: CLI command dispatch and process lifecycle orchestration.*

### CLI Options & Command Handling
The `CliOptions` interface defines operational parameters parsed from arguments and environment variables (`[server/cli.ts:70-120]()`). The `parseArgs` function validates flags and subcommand targets:
- `setup`: Initializes configuration and prompts for AI access providers (`[server/cli.ts:3]()`).
- `serve`: Starts the server process non-interactively with support for `--tailscale`, `--tunnel`, or `--domain` (`[server/cli.ts:5-6]()`).
- `pair`: Generates a scannable pairing QR code for auxiliary devices (`[server/cli.ts:7]()`).
- `sessions`: Lists or revokes active client sessions (`[server/cli.ts:8]()`).
- `fleet`: Manages multi-tenant workspace fleets (`[server/cli.ts:34]()`).

Sources: `[server/cli.ts:1-164]`, `[server/cli.test.ts:1-71]()`

---

## 3. Packaging: npm Package Build Pipeline

The npm package build script (`scripts/build-npm-package.mjs`) bundles the self-contained server distribution, pre-compiled frontend assets, enterprise modules, and CLI launchers into a release artifact.

```mermaid
graph TD
    Build["pnpmBuildServer"] -->|Artifacts| Script["scripts/build-npm-package.mjs"]
    Script -->|Copy Dir| DistServer["release/npm/dist-server"]
    Script -->|Copy UI| DistUI["release/npm/dist"]
    Script -->|Write Bin| CLI["release/npm/cli.js"]
    Script -->|Write Manifest| PkgJson["release/npm/package.json"]
    PkgJson -->|Publish OIDC| NpmRegistry["NpmRegistry"]

    subgraph "Code Entity Space"
        Script --- BuildScript["scripts/build-npm-package.mjs"]
        CLI --- BinMapping["bin: { openmausbot: cli.js }"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: npm package assembly workflow and artifact layout.*

### Verification & Provenance
In `.github/workflows/docker.yml`, workflow steps pack containers and execute containerized health, browser, and enterprise layer smoke tests (`[.github/workflows/docker.yml:32-110]()`):
- Proves that the harness server health endpoint answers successfully over loopback (`[.github/workflows/docker.yml:44-46]()`).
- Validates enterprise layer entitlement verification under `server/enterprise.ts` (`[.github/workflows/docker.yml:58-72]()`).
- Enforces strict loopback-only binding, ensuring the server remains unreachable on external container bridge IPs (`[.github/workflows/docker.yml:91-110]()`).

Sources: `[.github/workflows/docker.yml:1-130]`, `[Dockerfile:1-116]()`

---

## 4. Containerization & Deployment: Docker and Podman Assets

OpenMausBot provides official container images via `Dockerfile` and compose configurations under `deploy/` to facilitate containerized multi-tenant deployments backed by reverse proxies (`[Dockerfile:1-27]()`).

```mermaid
graph TD
    DockerBuild["DockerBuildTask"] --> Container["ContainerRuntime"]
    Container -->|Runs As| NonRoot["User: maus"]
    Container -->|Binds Loopback| BindCheck["127.0.0.1:8799"]
    Compose["deploy/docker-compose.yml"] --> Caddy["CaddyProxy"]
    Caddy -->|TLS Termination| Container

    subgraph "Code Entity Space"
        Container --- Dockerfile["Dockerfile"]
        Compose --- ComposeFile["deploy/docker-compose.yml"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 4: Container execution architecture and network isolation guarantees.*

Sources: `[Dockerfile:1-116]`, `[.github/workflows/docker.yml:111-130]()`

---

## 5. Managed Cloudflare Tunnels & Credential Security

For deployments requiring remote access without public port configurations, OpenMausBot integrates a managed Cloudflare Tunnel connector (`server/tunnel.ts`) (`[docs/self-hosting.md:85-104]()`).

### Credential Storage & Permissions
Tunnel account credentials and connector state are persisted in private files managed by `openTunnelCredentials` (`[server/tunnel.test.ts:50-63]()`):
- Files are strictly initialized with POSIX file mode `0600` to prevent unauthorized local read access.
- If permissions are loosened externally, the credential loader automatically re-tightens them on open.
- Corrupted credential files trigger an `unavailable` status refusing automatic overwrites.

Sources: `[server/tunnel.ts:1-120]`, `[server/cloud-home-start.ts:100-115]()`

---

## 6. Onboarding & Phone Setup Flows

When initialized via CLI or desktop onboarding, OpenMausBot prompts users to connect companion mobile devices by generating cryptographically secure pairing invitations (`[docs/self-hosting.md:116-123]()`).

### Phone Pairing Mechanics
- **QR Code Generation**: The CLI renders pairing tokens directly in the terminal, encoding deep links for iOS and Android (`[server/cli.ts:40]()`, `[server/cli-phone-setup.ts:1-50]()`).
- **Scopes**: Sessions minted during phone setup default to the `client` scope, permitting chat and room interaction while withholding administrative privileges.

Sources: `[docs/self-hosting.md:115-132]`, `[server/cli-phone-setup.ts:1-80]()`

---

# Page: Electron Desktop Shell

# Electron Desktop Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The Electron layer serves as the host environment for OpenMausBot, providing the native desktop container that bridges the React frontend with the macOS, Windows, and Linux operating systems. It manages the application lifecycle, orchestrates the background Node.js harness server, and provides a secure IPC bridge for native capabilities like screen capture, speech recognition, and system permissions [electron/main.mjs:1-78](), [electron/preload.cjs:1-125]().

## Architecture Overview

OpenMausBot utilizes a multi-process architecture where the Electron Main process (`electron/main.mjs`) acts as the supervisor. It is responsible for spawning the Harness Server, managing native helpers, and provisioning secure IPC communication channels [electron/main.mjs:1-24]().

### Process Relationship Diagram

This diagram illustrates how the Electron Main process connects the web-based frontend to the underlying system and background services.

```mermaid
graph TD
    subgraph "ElectronMainProcess[electron/main.mjs]"
        Main["mainProcess"]
        IPC["ipcMainHandlers"]
        CUA_M["cuaModule[electron/cua.mjs]"]
    end

    subgraph "RendererProcess[React]"
        UI["FrontendShell[src/App.tsx]"]
        Preload["preloadBridge[electron/preload.cjs]"]
    end

    subgraph "BackgroundServices"
        Harness["HarnessServer[server/index.ts]"]
        Speech["speechHelper[Swift]"]
        Perm["permHelper[Swift]"]
        CUA_D["cuaDriver[RustDaemon]"]
    end

    UI <--> Preload
    Preload <--> IPC
    Main -- "forks" --> Harness
    Main -- "spawns" --> Speech
    Main -- "spawns" --> Perm
    CUA_M -- "manages" --> CUA_D
```

**Sources:**
- `electron/main.mjs:1-50`()
- `electron/preload.cjs:1-13`()
- `electron/cua.mjs:1-8`()

---

## The Preload Bridge (`window.ogb`)

To maintain security, the application uses `contextIsolation`. The renderer frontend cannot access Node.js or Electron internals directly. Instead, it interacts with a narrow API surface exposed via `electron/preload.cjs` under the `window.ogb` namespace [electron/preload.cjs:1-3](), [src/types/ogb.d.ts:113-115]().

| Method | Description |
| :--- | :--- |
| `screenFrame()` | Captures a single frame of the primary display for the UI preview. [electron/preload.cjs:119-119]() |
| `companion` | Exposes companion sidecar status, pairing tokens, and Cloudflare tunnel management. [electron/preload.cjs:80-89]() |
| `routines.keepAwake()` | Controls power assertions to keep the computer awake for scheduled automation routines. [electron/preload.cjs:92-95]() |
| `androidDevice.status()` | Polls for physical USB Android devices via ADB integration. [electron/preload.cjs:121-125]() |
| `workspaces` | Manages local workspace paths and native switching menus. [electron/preload.cjs:58-61]() |

**Sources:**
- `electron/preload.cjs:13-125`()
- `src/types/ogb.d.ts:113-180`()

---

## Sub-Topics & Child Page Links

The Electron Desktop Shell is organized into several modular subsystems covering process supervision, low-level drivers, platform helpers, secure tunneling, and enterprise computer management.

### 2.1 Main Process & IPC
The main process lifecycle (`electron/main.mjs`) initializes the application window, coordinates single-instance locks, manages window state persistence, and handles secure file saving [electron/main.mjs:21-140](). It also supervises the Node.js harness server through port-hunting and diagnostics emission [electron/main.mjs:14-25]().

For details, see [Main Process & IPC](#2.1).

### 2.2 CUA Driver Integration
The Computer Use Agent (CUA) integration (`electron/cua.mjs`) manages the lifecycle of the `cua-driver` daemon, handling platform-specific constraints such as Linux Xorg and Wayland security gates, capability checking (`capabilities.cjs`), and local computer session provisioning [electron/main.mjs:8-9](), [electron/cua.mjs:1-8]().

For details, see [CUA Driver Integration](#2.2).

### 2.3 Native macOS Helpers: Speech & Permissions
OpenMausBot bundles Swift-compiled binaries (`speech-helper` and `perm-helper`) to interact natively with macOS system frameworks. The speech module (`electron/speech.mjs`) coordinates on-device transcription, while permission helpers manage TCC access for screen recording and accessibility [electron/main.mjs:10-18]().

For details, see [Native macOS Helpers: Speech & Permissions](#2.3).

### 2.4 Companion Tunnel & Managed Endpoints
To support mobile apps and remote pairing, the desktop shell manages background tunnels using `cloudflared` (`electron/managed-companion-tunnel.mjs`), handles companion account service authentication (`electron/companion-account-service.mjs`), and routes connections through control-plane clients [electron/main.mjs:36-68]().

For details, see [Companion Tunnel & Managed Endpoints](#2.4).

### 2.5 Shared Computers, Managed Desktop & Org Branding
Enterprise and multi-user deployments utilize shared computer access (`electron/shared-computer-access.mjs`), managed desktop clients and relays (`electron/managed-desktop.mjs`), organization branding hooks, and company backup scheduling [electron/main.mjs:73-77]().

For details, see [Shared Computers, Managed Desktop & Org Branding](#2.5).

---

## Code Entity Map: IPC Surface

This diagram bridges natural language requests from the renderer UI to specific code entities and IPC handlers within the Electron main process.

```mermaid
graph LR
    subgraph "RendererBridge[electron/preload.cjs]"
        R1["ogb.screenFrame"]
        R2["ogb.localControl.status"]
        R3["ogb.androidDevice.status"]
    end

    subgraph "MainProcessHandlers[electron/main.mjs]"
        H1["ipcMainHandleScreenFrame"]
        H2["ipcMainHandleCuaLinuxStatus[electron/cua.mjs]"]
        H3["ipcMainHandleAndroidStatus[electron/android-device.mjs]"]
    end

    subgraph "NativeImplementationEntities"
        E1["desktopCapturerGetSources"]
        E2["startCua / registerCuaIpc"]
        E3["createAndroidDeviceController"]
    end

    R1 --> H1 --> E1
    R2 --> H2 --> E2
    R3 --> H3 --> E3
```

**Sources:**
- `electron/main.mjs:1-12`()
- `electron/preload.cjs:53-125`()
- `electron/android-device.mjs:1-15`()

---

## Shutdown Sequence

The shell ensures a clean exit by intercepting the `before-quit` event. It explicitly terminates child processes, releasing the CUA daemon via `stopCua()` and shutting down native helpers (`finishSpeech()`, `stopSpeech()`) before the main process exits, preventing zombie driver processes or orphaned input hooks [electron/main.mjs:8-11](), [electron/cua.mjs:1-8](), [electron/speech.mjs:1-15]().

**Sources:**
- `electron/main.mjs:1-15`()
- `electron/cua.mjs:1-8`()
- `electron/speech.mjs:1-15`()

---

# Page: Main Process & IPC

# Main Process & IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/desktop-server-recovery.md](docs/verification/desktop-server-recovery.md)
- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/cloud-home.d.mts](electron/cloud-home.d.mts)
- [electron/cloud-home.mjs](electron/cloud-home.mjs)
- [electron/cloud-home.node-test.mjs](electron/cloud-home.node-test.mjs)
- [electron/cua-launch.test.mjs](electron/cua-launch.test.mjs)
- [electron/cua-restart.mjs](electron/cua-restart.mjs)
- [electron/cua-restart.test.mjs](electron/cua-restart.test.mjs)
- [electron/cua-windows-isolation.test.mjs](electron/cua-windows-isolation.test.mjs)
- [electron/data-dir-lease.d.mts](electron/data-dir-lease.d.mts)
- [electron/data-dir-lease.mjs](electron/data-dir-lease.mjs)
- [electron/data-dir-lease.node-test.mjs](electron/data-dir-lease.node-test.mjs)
- [electron/environment-switch.mjs](electron/environment-switch.mjs)
- [electron/environment-switch.node-test.mjs](electron/environment-switch.node-test.mjs)
- [electron/environments.cjs](electron/environments.cjs)
- [electron/environments.node-test.mjs](electron/environments.node-test.mjs)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [electron/server-child-launch.node-test.mjs](electron/server-child-launch.node-test.mjs)
- [electron/server-supervisor.mjs](electron/server-supervisor.mjs)
- [electron/server-supervisor.node-test.mjs](electron/server-supervisor.node-test.mjs)
- [scripts/cua-windows-background.mjs](scripts/cua-windows-background.mjs)
- [scripts/cua-windows-background.test.mjs](scripts/cua-windows-background.test.mjs)
- [scripts/prepare-cua-win.mjs](scripts/prepare-cua-win.mjs)
- [scripts/prepare-cua.mjs](scripts/prepare-cua.mjs)
- [scripts/smoke-cua-win-embedded.mjs](scripts/smoke-cua-win-embedded.mjs)
- [scripts/verify-server-recovery.mjs](scripts/verify-server-recovery.mjs)
- [server/data-dir-lease.test.ts](server/data-dir-lease.test.ts)
- [server/data-dir-lease.ts](server/data-dir-lease.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/ConnectedWorkspacesSettings.test.ts](src/components/ConnectedWorkspacesSettings.test.ts)
- [src/components/ConnectedWorkspacesSettings.tsx](src/components/ConnectedWorkspacesSettings.tsx)
- [src/components/MacLocalControl.test.ts](src/components/MacLocalControl.test.ts)
- [src/components/MacLocalControl.tsx](src/components/MacLocalControl.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/state/api.ts](src/state/api.ts)
- [src/state/snapshot-navigation.test.ts](src/state/snapshot-navigation.test.ts)
- [src/state/snapshot-navigation.ts](src/state/snapshot-navigation.ts)
- [src/state/task-write-recovery.test.ts](src/state/task-write-recovery.test.ts)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The **Main Process** is the core entry point of OpenMausBot (`electron/main.mjs`), responsible for managing the application lifecycle, orchestrating the harness server supervisor, enforcing data-directory concurrency leases, environments/workspace switching, and bridging native desktop capabilities to the frontend via a secure IPC preload bridge (`window.ogb`). It operates in a privileged environment with full access to Node.js APIs and Electron's native modules.

Sources: [electron/main.mjs:1-78](), [electron/preload.cjs:1-24]()

---

### Process Architecture & Lifecycle

OpenMausBot utilizes a multi-process model where the Electron Main process manages primary entities: the **Harness Server** (spawned as a Node.js utility process), the **Companion Sidecar**, and the `BrowserWindow` running the React frontend (`src/App.tsx`) [electron/main.mjs:1-78](), [src/App.tsx:34-93]().

#### Server Supervisor & Port-Hunting
When packaged, the Main process spawns the harness server using `utilityProcess.fork` [electron/main.mjs:24-27](). To ensure reliability across restarts or conflicting local services, the application implements a port-hunting strategy managed by server supervisor components:
1. **Port Selection**: The supervisor attempts to bind to designated ports in sequence [electron/main.mjs:97-107]().
2. **Health Check & PID Validation**: The process uses `pollServerIdentity` to check `http://127.0.0.1:${port}/api/health` [electron/main.mjs:23-28]().
3. **Identity Verification**: The Main process validates that the responding server's PID matches the forked `utilityProcess` PID and that it identifies as `openmausbot` [electron/main.mjs:23-30]().

Diagram: Main Process Lifecycle & Component Bridge
```mermaid
graph TD
    subgraph "Natural Language Space: Electron Application Lifecycle"
        START["app.whenReady()"] --> INIT_CUA["startCua()"]
        INIT_CUA --> START_SRV["createServerSupervisor()"]
        START_SRV --> HUNT["pollServerIdentity()"]
        HUNT --> WIN["createWindow()"]
        WIN --> RUNNING["Application Running"]
        RUNNING --> SIG["app.on('before-quit')"]
        SIG --> STOP_CUA["stopCua()"]
        STOP_CUA --> STOP_SP["finishSpeech() / stopSpeech()"]
        STOP_SP --> EXIT["Process Exit"]
    end

    subgraph "Code Entity Space: electron/main.mjs"
        START_SRV_CODE["createServerSupervisor"]
        HUNT_CODE["pollServerIdentity"]
        CUA_CODE["startCua"]
        DIAG_CODE["installDesktopCrashListeners"]
    end

    START_SRV --- START_SRV_CODE
    HUNT --- HUNT_CODE
    INIT_CUA --- CUA_CODE
    RUNNING --- DIAG_CODE
```
Sources: [electron/main.mjs:23-30](), [electron/main.mjs:97-107](), [electron/server-supervisor.mjs:1-50]()

---

### IPC Surface & Preload Bridge (`window.ogb`)

The application enforces `contextIsolation` and sandboxing. A narrow, secure API surface is exposed via `electron/preload.cjs` under the `window.ogb` namespace [electron/preload.cjs:1-4](), [src/types/ogb.d.ts:113-153]().

| Namespace | Method | Description | Implementation |
| :--- | :--- | :--- | :--- |
| `workspaces` | `state` / `menu` | Workspace configuration state and native switcher menu. | `ipcRenderer.invoke("workspaces:state")` [electron/preload.cjs:70-77]() |
| `remoteClient` | `state` / `pair` / `disconnect` | Connects the desktop shell to another remote OpenMausBot host. | `ipcRenderer.invoke("desktop-remote:state")` [electron/preload.cjs:70-77]() |
| `companion` | `state` / `start` / `stop` / `pairing` | Manages the local companion sidecar process and QR token pairing. | `ipcRenderer.invoke("companion:state")` [electron/preload.cjs:70-77]() |
| `routines` | `wakeState` / `keepAwake` | Prevents sleep during scheduled background routine execution. | `ipcRenderer.invoke("routines:wake-state")` [electron/preload.cjs:70-77]() |
| `screenFrame` | `screenFrame` | Captures a single frame of the host screen for tool use. | `ipcRenderer.invoke("screen:frame")` [electron/preload.cjs:70-77]() |
| `androidDevice` | `status` / `frame` / `input` | Bridges connected USB Android devices via ADB control protocols. | `createAndroidDeviceController` [electron/main.mjs:10-10](), [electron/preload.cjs:70-77]() |

Sources: [electron/preload.cjs:1-123](), [src/types/ogb.d.ts:113-153]()

Diagram: IPC Request Flow via Preload Bridge
```mermaid
sequenceDiagram
    participant R as "Renderer (React / App.tsx)"
    participant P as "Preload Bridge (preload.cjs)"
    participant M as "Main Process (main.mjs)"
    participant H as "Harness Server / Native Modules"

    R->>P: "window.ogb.companion.state()"
    P->>M: "ipcRenderer.invoke('companion:state')"
    M->>H: "readCompanionState()"
    H-->>M: "return state object"
    M-->>P: "ipc reply"
    P-->>R: "resolved companion state"
```
Sources: [electron/preload.cjs:1-123](), [electron/main.mjs:37-43]()

---

### Data-Directory Leases & Process Concurrency

To prevent two desktop or server instances from concurrently mutating the same SQLite databases and configuration files under `.openmausbot/`, the application implements a strict atomic file lease (`electron/data-dir-lease.mjs`) [electron/data-dir-lease.mjs:7-15]().

1. **Lease File**: `openmausbot-server.lease` records the owner `pid`, host machine name, creation timestamp, boot session UUID, and an authorization `token` [electron/data-dir-lease.mjs:153-171]().
2. **Boot Session Verification**: To avoid stale locks left behind by recycled PIDs after a system reboot, the lease validator queries kernel boot identifiers (`/proc/sys/kernel/random/boot_id` on Linux or `kern.bootsessionuuid` on macOS) [electron/data-dir-lease.mjs:34-49]().
3. **Delegated Child Claims**: When spawning utility processes or child workers, the parent passes an internal capability token via environment variable (`OPENMAUSBOT_INTERNAL_DATA_DIR_LEASE`) using `utilityServerLeaseEnvironment()` [electron/data-dir-lease.mjs:7-12](), [electron/data-dir-lease.node-test.mjs:26-33]().

Sources: [electron/data-dir-lease.mjs:1-177](), [electron/data-dir-lease.node-test.mjs:26-92]()

---

### Environments & Workspace Switching

OpenMausBot supports managing multiple workspaces and isolated environments (`electron/environments.cjs`, `electron/environment-switch.mjs`). 
- **Workspace State**: Handled via IPC channels (`workspaces:state`) which read directory structures and active configurations [electron/environments.cjs:37-43]().
- **Switching Local Environments**: `switchLocalEnvironment` manages swapping active configuration contexts and restarting supervisor child processes cleanly without dropping active desktop frames [electron/main.mjs:89-96]().

Sources: [electron/main.mjs:89-96](), [electron/environments.cjs:1-43](), [electron/environment-switch.mjs:1-50]()

---

### Save-File Validation & Security Seams

When bots generate files or users download attachments rendered in markdown, the desktop shell validates paths to prevent arbitrary file system traversal or reading sensitive host files (`electron/save-file.mjs`) [electron/save-file.mjs:52-70]().

1. **Canonical Path Resolution**: `resolveSavablePath` resolves absolute paths and validates that they reside strictly within the user's `.openmausbot` home directory [electron/save-file.mjs:52-70]().
2. **Symlink Traversal Protection**: POSIX and Windows implementations use safe file descriptors (`O_NOFOLLOW` where supported) to guarantee that symlinks placed inside bot workspaces cannot escape to root directories [electron/save-file.mjs:76-90](), [electron/save-file.node-test.mjs:69-76]().
3. **Collision-Free Downloads**: `collisionFreeDownloadPath` and `defaultSaveName` append Chromium-style suffixes (`report (2).docx`) to avoid overwriting existing files without user confirmation [electron/save-file.mjs:1-180](), [electron/save-file.node-test.mjs:86-109]().

Sources: [electron/save-file.mjs:1-180](), [electron/save-file.node-test.mjs:1-150]()

---

### Secure Credentials & Diagnostics

#### Secure Credential Storage
OpenMausBot leverages Electron's native `safeStorage` API to encrypt sensitive keys and tokens on disk before writing to credential storage [electron/main.mjs:1-1](). The `createSecureCredentialState` module handles serialized updates while preserving atomic file state [electron/main.mjs:62-62]().

#### Diagnostics & Bug-Report Bundling
The diagnostics module (`electron/diagnostics.mjs`) builds bug-report bundles containing app metadata, safe configuration summaries, and redacted log tails [electron/main.mjs:17-24]().
- **Multi-Pass Redaction**: Automatically scrubs known API key environment variables, Authorization headers, Bearer tokens, PEM private key blocks, and high-entropy credential regex patterns [electron/main.mjs:17-24]().
- **Safe Log Tail Reading**: Reads bounded log files securely using file descriptor checks to prevent symlink race attacks [electron/main.mjs:17-24]().

Sources: [electron/main.mjs:1-62](), [electron/secure-credentials.mjs:1-41]()

---

### Native Menus & Integration

The application menu (`electron/menu.mjs`) is constructed dynamically using `buildApplicationMenu` [electron/main.mjs:92-92](). It hooks into standard macOS/Windows application commands, shortcuts, view toggles, and workspace navigation actions.

Sources: [electron/main.mjs:92-92]()

---

# Page: CUA Driver Integration

# CUA Driver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/capabilities.cjs](electron/capabilities.cjs)
- [electron/capabilities.test.mjs](electron/capabilities.test.mjs)
- [electron/cua-linux-runtime.cjs](electron/cua-linux-runtime.cjs)
- [electron/cua-linux-runtime.test.mjs](electron/cua-linux-runtime.test.mjs)
- [electron/cua-linux.cjs](electron/cua-linux.cjs)
- [electron/cua-linux.test.mjs](electron/cua-linux.test.mjs)
- [electron/cua.mjs](electron/cua.mjs)
- [scripts/run-linux-package-smoke.mjs](scripts/run-linux-package-smoke.mjs)
- [scripts/smoke-linux-package.mjs](scripts/smoke-linux-package.mjs)
- [server/local-computer.test.ts](server/local-computer.test.ts)
- [server/local-computer.ts](server/local-computer.ts)

</details>



## Purpose and Scope

This page details the implementation of the Computer Use Architecture (CUA) driver integration within OpenMausBot. It covers the Electron main process driver host (`electron/cua.mjs`), the Linux Xorg/Wayland safety gates and capability rules (`electron/capabilities.cjs`), the server-side local computer gating mechanism (`server/local-computer.ts`), and binary bundling strategies (`electron/cua-linux-runtime.cjs`, `electron/cua-linux.cjs`).

Sources: [electron/cua.mjs:1-15](), [electron/capabilities.cjs:1-100](), [server/local-computer.ts:1-50](), [electron/cua-linux-runtime.cjs:1-45](), [electron/cua-linux.cjs:1-50]()

---

## Architecture Overview & Operational Modes

OpenMausBot enforces a strict CUA-only policy for local computer use. Agents never communicate directly with the CUA daemon socket; instead, they spawn a specialized stdio proxy that coordinates through the secure control bridge [electron/cua.mjs:1-15]().

The integration operates in three primary modes depending on the host platform and packaging environment:
1.  **Embedded Mode (macOS/Windows Production):** Electron manages the private lifecycle of the driver binary using host components, ensuring that TCC prompts are attributed directly to the OpenMausBot bundle [electron/cua.mjs:1-6]().
2.  **Standalone Mode (macOS Development):** The application attaches to an existing `CuaDriver.app` daemon running at a standard cache path [electron/cua.mjs:37-41]().
3.  **Supervised Mode (Linux):** A strict integrity-validated runtime governed by `createLinuxCuaRuntime` that enforces Xorg/Wayland safety gates and binary file identity pinning [electron/cua-linux-runtime.cjs:124-132]().

### CUA System Topology (Natural Language to Code Entity Space)
The following diagram maps high-level architectural concepts to their concrete code entities across the Electron main process, Rust driver binaries, and Harness server modules.

```mermaid
graph TD
    MainProcess["electron/cua.mjs"] -->|spawns| DriverHost["createLinuxCuaRuntime / EmbeddedCuaDriverHost"]
    DriverHost -->|manages| RustBinary["cua-driver"]
    MainProcess -->|persists| ConnStore["cua-connection.cjs"]
    
    HarnessServer["server/index.ts"] -->|reads| ConnStore
    LocalCompServer["server/local-computer.ts"] -->|gatedLocalComputer| SpawnedProxy["local-computer-proxy.ts"]
    SpawnedProxy -->|JSON-RPC| RustBinary
    
    RustBinary -->|TCC/AT-SPI/Portal| NativeOS["Native OS APIs"]

    style MainProcess stroke-width:2px
    style DriverHost stroke-width:2px
    style RustBinary stroke-width:4px
    style LocalCompServer stroke-width:2px
```
Sources: [electron/cua.mjs:1-115](), [server/local-computer.ts:29-50](), [electron/cua-linux-runtime.cjs:124-140]()

---

## Linux Runtime, Xorg/Wayland Gate & Capabilities

On Linux hosts, local control availability is strictly gated by session type and environment variables evaluated via `linuxLocalControlSupport` and `desktopCapabilities` [electron/capabilities.cjs:19-68]().

### Xorg/Wayland Safety Gate
*   **X11/Xorg Sessions:** Allowed (`available: true`) when `XDG_SESSION_TYPE` is `x11` or `DISPLAY` is present [electron/capabilities.cjs:19-27]().
*   **Wayland Sessions:** Blocked with the reason code `linux-wayland-seat-safety-blocked` to prevent unauthorized input injection through portals lacking required seat metadata, except for Hyprland sessions running the certified Cua plugin [electron/capabilities.cjs:43-61]().
*   **Headless Sessions:** Blocked with `headless-session` [electron/capabilities.cjs:62-67]().

### Binary Integrity & Execution Invariants
*   **Private Runtime Directories:** `ensurePrivateDirectory` guarantees that runtime sockets and state files reside in a `0700` user-private directory owned by the current user [electron/cua-linux-runtime.cjs:30-45]().
*   **Binary Pinning & File Identity:** The system enforces certified binary versions (`CERTIFIED_DRIVER_VERSION = "0.41.3"`) [electron/cua-linux.cjs:13-14](). Both Electron and the server validate file stat metadata (`dev`, `ino`, `uid`, `gid`, `mode`, `size`, `mtimeNs`, `ctimeNs`) matching `DRIVER_FILE_IDENTITY_KEYS` [server/local-computer.ts:8-17]().
*   **AppImage Staging:** For AppImage distributions, `stageAppImageCuaBundle` copies pinned binaries out of read-only mounts into fresh `0700` process-owned directories before validation [electron/cua.mjs:117-123]().

### Code Entity Space Mapping for Capabilities & Linux Runtime
The diagram below maps platform capability checks and preference validation functions to their respective source files.

```mermaid
classDiagram
    class CapabilitiesModule {
        +desktopCapabilities()
        +linuxLocalControlSupport()
        +localComputerReady()
        +driverBlocked()
    }
    class LinuxRuntimeModule {
        +createLinuxCuaRuntime()
        +createLinuxCuaPreferenceStore()
        +ensurePrivateDirectory()
        +validateDaemonMetadata()
    }
    class LocalComputerServer {
        +gatedLocalComputer()
        +decodeLinuxDescriptor()
    }

    CapabilitiesModule --> LocalComputerServer : "evaluates readiness"
    LinuxRuntimeModule --> LocalComputerServer : "produces connection descriptor"
    CapabilitiesModule --> LinuxRuntimeModule : "checks platform session"
```
Sources: [electron/capabilities.cjs:1-107](), [electron/cua-linux-runtime.cjs:30-173](), [server/local-computer.ts:8-50]()

---

## Local Computer Proxy & Gating (`server/local-computer.ts`)

The server wraps raw CUA connection descriptors using `gatedLocalComputer` [server/local-computer.ts:29-50](). Instead of invoking the binary directly, the harness executes a managed Node proxy (`SPAWNED_PROXIES.localComputer`) with strict environment isolation [server/local-computer.ts:36-48]().

### Gating Implementation Details
*   **Node Execution:** Forces `ELECTRON_RUN_AS_NODE: "1"` when packaged inside Electron [server/local-computer.ts:41]().
*   **Environment Tunneling:** Passes control parameters (`OMB_CUA_COMMAND`, `OMB_CUA_ARGS`, `OMB_CUA_PLATFORM`, `OMB_CONTROL_URL`, `OMB_CONTROL_TOKEN`) while scrubbing unauthorized secrets [server/local-computer.ts:42-47]().
*   **Journaling Support:** Conditionally records computer interactions when `OMB_COMPUTER_JOURNAL` is enabled [server/local-computer.ts:32-47]().

Sources: [server/local-computer.ts:29-50]()

---

## macOS TCC & Permission Attribution

On macOS, the embedded CUA host interfaces with native macOS systems to provision accessibility and screen recording permissions [electron/cua.mjs:1-6](). 

*   **Bundle Attribution:** By executing permission APIs within the Electron main process, the macOS kernel attributes Accessibility and Screen Recording prompts directly to `com.openmausbot.app` rather than an anonymous helper or shell interpreter [electron/cua.mjs:37-42]().
*   **Gate Verification:** The CUA daemon spawn sequence verifies that host permissions are active before attaching transport channels, preventing silent failure modes [electron/cua.mjs:74-84]().

Sources: [electron/cua.mjs:1-84]()

---

# Page: Native macOS Helpers: Speech & Permissions

# Native macOS Helpers: Speech & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [scripts/testing/key-readback.e2e.test.ts](scripts/testing/key-readback.e2e.test.ts)
- [server/tts/chatterbox.ts](server/tts/chatterbox.ts)
- [server/tts/elevenlabs.test.ts](server/tts/elevenlabs.test.ts)
- [server/tts/elevenlabs.ts](server/tts/elevenlabs.ts)
- [server/tts/gemini.test.ts](server/tts/gemini.test.ts)
- [server/tts/gemini.ts](server/tts/gemini.ts)
- [server/tts/index.ts](server/tts/index.ts)
- [server/tts/tts.test.ts](server/tts/tts.test.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/components/SpeakButton.tsx](src/components/SpeakButton.tsx)
- [src/components/VoiceSettings.tsx](src/components/VoiceSettings.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/lib/tts/index.test.ts](src/lib/tts/index.test.ts)
- [src/lib/tts/index.ts](src/lib/tts/index.ts)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



## Purpose and Scope

OpenMausBot utilizes native Swift-compiled helpers to interface with macOS-specific APIs that are either unavailable or unreliable via standard Electron/Node.js bridges. These helpers ensure that system permissions (Transparency, Consent, and Control - TCC) are correctly attributed to the application bundle and provide high-performance, on-device speech recognition for voice dictation and call modes.

Sources: [electron/main.mjs:11](), [electron/speech.mjs:1-7]()

## Architecture & Data Flow

The native helpers are managed exclusively by the Electron main process. This architecture ensures that when a helper requests access to the microphone or screen, macOS attributes the request to the signed `OpenMausBot` application rather than the background harness server.

### Speech Recognition Pipeline

The speech system follows a lifecycle of spawning a short-lived process per dictation session. The `speech-helper` is packaged as a background app bundle (`OpenMausBot Speech.app`) to satisfy macOS privacy requirements regarding `Info.plist` identity.

**Dictation Data Flow:**
1. **Frontend**: User initiates a call or clicks the microphone in UI components, triggering `window.ogb.speechStart()` [electron/main.mjs:11]()
2. **Main Process**: `electron/main.mjs` receives the IPC request and invokes `startSpeech(win, options)` [electron/main.mjs:11]()
3. **Lifecycle Manager**: `electron/speech.mjs` spawns the helper using `/usr/bin/open -W` to preserve the app bundle identity [electron/speech.mjs:89-106]()
4. **Native Helper**: `speech-helper.swift` initializes `SFSpeechRecognizer` and `AVAudioEngine` to capture audio and stream NDJSON transcripts to `stdout` [electron/resources/speech-helper.swift:130-188]()
5. **Main Process**: `electron/speech.mjs` tails the `stdout.ndjson` file generated by the `open` command, parses JSON lines, and dispatches them to the renderer via `win.webContents.send("speech:transcript", ...)` [electron/speech.mjs:122-145]()

### Permission Handling

Permissions for Screen Recording, Accessibility, and Microphone are managed through Electron's `systemPreferences` and native macOS entitlement declarations defined in configuration:
* **Microphone**: `NSMicrophoneUsageDescription`
* **Speech Recognition**: `NSSpeechRecognitionUsageDescription`
* **Accessibility**: `NSAccessibilityUsageDescription`
* **Screen Recording**: `NSScreenCaptureUsageDescription`

Sources: [electron/speech.mjs:56-150](), [electron/resources/speech-helper.swift:130-189]()

## Code Entity Mapping

The following diagrams map natural language concepts to their concrete code entities across the TypeScript/JavaScript harness and Swift native helpers.

### Architecture Component Map: Natural Language to Code Entities
```mermaid
graph TD
    UI["Frontend Call UI (CallView.tsx GroupCallView.tsx)"] -->|IPC window.ogb.speechStart| MainProc["Electron Main Process (electron/main.mjs)"]
    MainProc -->|Spawns via open -W| HelperBundle["macOS App Bundle (OpenMausBot Speech.app)"]
    HelperBundle -->|Executes Binary| SwiftCore["Speech Helper Core (speech-helper.swift)"]
    
    SwiftCore -->|Initializes| AudioEngine["AVAudioEngine & inputNode"]
    SwiftCore -->|Requests Access| SpeechRecognizer["SFSpeechRecognizer"]
    SwiftCore -->|Polls Stop/Finish Files| FileWatchers["DispatchSourceTimer (stopPath/finishPath)"]
    SwiftCore -->|Streams NDJSON stdout| MainProc
    MainProc -->|Pushes Renderer Event (speech:transcript)| UI
```
Sources: [electron/speech.mjs:56-150](), [electron/resources/speech-helper.swift:130-188](), [electron/main.mjs:11]()

### Runtime Sequence: Speech Transcription & Silence Endpointing
```mermaid
sequenceDiagram
    participant UI as CallView.tsx
    participant Main as speech.mjs
    participant Swift as speech-helper.swift
    participant TCC as macOS TCC

    UI->>Main: startSpeech({endpointMs: 850})
    Main->>Main: mkdtempSync(sessionDir)
    Main->>Swift: spawn(/usr/bin/open -W BUNDLE)
    Swift->>TCC: SFSpeechRecognizer.requestAuthorization()
    Swift->>Swift: AVAudioEngine.prepare() / try engine.start()
    loop Recognition Loop
        Swift->>Main: {"partial":true, "text":"..."}
        Main->>UI: win.webContents.send("speech:transcript", ...)
    end
    Note over Swift: SilenceEndpointer detects gap >= 850ms
    Swift->>Swift: finishAudio() -> engine.stop() -> request.endAudio()
    Swift->>Main: {"partial":false, "text":"final transcript"}
    Swift->>Swift: exit(0)
    Main->>UI: win.webContents.send("speech:end", ...)
```
Sources: [electron/speech.mjs:56-175](), [electron/resources/speech-helper.swift:87-188](), [electron/main.mjs:11]()

## Implementation Details

### Speech Helper (`electron/resources/speech-helper.swift`)
The helper leverages the macOS `Speech` framework for on-device recognition to minimize latency and preserve privacy.

* **On-Device Recognition**: The helper checks `supportsOnDeviceRecognition` and sets `requiresOnDeviceRecognition = true` when available [electron/resources/speech-helper.swift:145-147]().
* **Silence Endpointing**: In "Call Mode," the helper instantiates a `SilenceEndpointer` class to stop capture after `endpointMs` of inactivity, as `SFSpeechRecognizer` does not automatically finalize buffer-backed requests on silence [electron/resources/speech-helper.swift:87-128]().
* **Audio Capture**: Utilizes `AVAudioEngine` with an `installTap` on `inputNode` to stream buffers into `SFSpeechAudioBufferRecognitionRequest` [electron/resources/speech-helper.swift:149-174]().
* **Output Format**: Emits strict NDJSON objects containing `partial` (boolean) and `text` (string) fields via `emit()` [electron/resources/speech-helper.swift:18-25]().

Sources: [electron/resources/speech-helper.swift:18-174]()

### Lifecycle Management (`electron/speech.mjs`)
The JavaScript wrapper manages process lifecycles, streaming pipes, and termination signals.
* **LaunchServices Integration**: Uses `/usr/bin/open` with `-W` (wait) and `-g` (background) flags to spawn the helper bundle, preserving bundle-level TCC permissions [electron/speech.mjs:89-108]().
* **File-Based Control**: Because `SIGTERM` is unreliable under `open -W`, the manager creates `stop` and `finish` marker files inside a temporary `sessionDir` (`mkdtempSync`). The Swift helper polls these files via `DispatchSourceTimer` to execute graceful shutdowns or finalizations [electron/speech.mjs:79-83](), [electron/resources/speech-helper.swift:58-83](), [electron/speech.mjs:184-200]().
* **Line Buffering**: Implements a `watchFile` polling loop on `stdout.ndjson` to parse fragmented output chunks and relay transcripts safely [electron/speech.mjs:122-151]().

Sources: [electron/speech.mjs:56-200](), [electron/resources/speech-helper.swift:58-83]()

## Compilation and Packaging

The helpers are handled differently depending on the build stage:

| Stage | Process | Target Path |
| :--- | :--- | :--- |
| **Development** | Dynamically checks modification times of source files (`speech-helper.swift` and `speech-helper-Info.plist`) against the binary and compiles via `build-speech-helper.mjs` if stale. | `electron/resources/OpenMausBot Speech.app` [electron/speech.mjs:40-46](), [electron/main.mjs:11]() |
| **Production** | Pre-compiled, codesigned with `runtime` options, and packaged directly into application resources by build scripts. | `Contents/Resources/OpenMausBot Speech.app` [electron/speech.mjs:31-33]() |

Sources: [electron/speech.mjs:29-46](), [electron/main.mjs:11]()

---

# Page: Companion Tunnel & Managed Endpoints

# Companion Tunnel & Managed Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deploy-vps.md](docs/deploy-vps.md)
- [docs/self-hosting.md](docs/self-hosting.md)
- [docs/verification/README.md](docs/verification/README.md)
- [docs/verification/safety-floor.md](docs/verification/safety-floor.md)
- [electron/companion-account-service.d.mts](electron/companion-account-service.d.mts)
- [electron/companion-account-service.mjs](electron/companion-account-service.mjs)
- [electron/companion-account-service.test.mjs](electron/companion-account-service.test.mjs)
- [electron/companion-e2e-desktop.mjs](electron/companion-e2e-desktop.mjs)
- [electron/companion-e2e.mjs](electron/companion-e2e.mjs)
- [electron/companion-e2e.test.mjs](electron/companion-e2e.test.mjs)
- [electron/companion-provisioning.node-test.mjs](electron/companion-provisioning.node-test.mjs)
- [electron/control-plane-client.mjs](electron/control-plane-client.mjs)
- [electron/control-plane-client.test.mjs](electron/control-plane-client.test.mjs)
- [electron/e2e-identity.mjs](electron/e2e-identity.mjs)
- [electron/managed-companion-tunnel.d.mts](electron/managed-companion-tunnel.d.mts)
- [electron/managed-companion-tunnel.mjs](electron/managed-companion-tunnel.mjs)
- [electron/managed-companion-tunnel.test.mjs](electron/managed-companion-tunnel.test.mjs)
- [electron/relay-token.mjs](electron/relay-token.mjs)
- [phone-relay-preview.html](phone-relay-preview.html)
- [server/cli-lifecycle.test.ts](server/cli-lifecycle.test.ts)
- [server/cli.test.ts](server/cli.test.ts)
- [server/cli.ts](server/cli.ts)
- [server/testing/control-plane-stub.ts](server/testing/control-plane-stub.ts)
- [server/tunnel.test.ts](server/tunnel.test.ts)
- [server/tunnel.ts](server/tunnel.ts)
- [src/components/PairedPhones.test.ts](src/components/PairedPhones.test.ts)
- [src/components/PairedPhones.tsx](src/components/PairedPhones.tsx)
- [src/components/PhonePairingQr.tsx](src/components/PhonePairingQr.tsx)
- [src/components/PhoneSetupFlow.onDemand.test.ts](src/components/PhoneSetupFlow.onDemand.test.ts)

</details>



The Companion system provides secure remote access to the local OpenMausBot harness from mobile devices (iOS/Android) and remote clients. The Electron main process orchestrates a multi-layered networking stack that bridges the local-only harness to a public HTTPS endpoint managed by Cloudflare using pinned binaries, credential isolation, and origin gateways.

## Architecture Overview

The system transitions through three distinct network boundaries to maintain security while allowing remote connectivity:
1. **Public Boundary**: A hosted HTTPS endpoint provided by the Cloudflare Control Plane [electron/companion-account-service.mjs:12-15]().
2. **Local Gateway**: A managed `cloudflared` connector that tunnels traffic to a private Unix Domain Socket (UDS) or Named Pipe [electron/managed-companion-tunnel.mjs:1-11]().
3. **Sidecar Boundary**: The companion sidecar process, which validates device tokens and proxies requests to the loopback-only harness [companion/src/devices.ts:3-11]().

### Data Flow: Remote Request to Local Harness

```mermaid
graph TD
    subgraph "Public Internet"
        A["MobileApp"] -- "HTTPS + Device Token" --> B["CloudflareEdge"]
    end

    subgraph "Electron Main Process (Orchestrator)"
        B -- "Cloudflare Tunnel" --> C["cloudflared (executableTarget)"]
        C -- "HTTP over UDS/Pipe" --> D["CompanionOriginGateway"]
        D -- "HTTP Proxy" --> E["CompanionSidecar"]
    end

    subgraph "Local Environment"
        E -- "Loopback" --> F["HarnessServer (server/index.ts)"]
    end

    style B fill:none,stroke-dasharray: 5 5
    style C fill:none
    style E fill:none
```

Sources: [electron/managed-companion-tunnel.mjs:1-11](), [electron/companion-account-service.mjs:1-15](), [companion/src/devices.ts:1-11]()

---

## Managed Companion Tunnel & Cloudflared Staging

The `managed-companion-tunnel.mjs` module manages the lifecycle of the `cloudflared` connector binary, ensuring isolation and secure credential handling without relying on global installations or auto-updaters [electron/managed-companion-tunnel.mjs:1-6]().

### Binary Pinner and Staging Pipeline (`prepare-cloudflared.mjs`)
Cloudflare Tunnel binaries are pinned by version and verified via SHA-256 digests for each supported platform/architecture pair in `scripts/prepare-cloudflared.mjs` [scripts/prepare-cloudflared.mjs:22-55]().
- **`resolveCloudflaredBinary`**: Resolves the executable path. Packaged builds strictly trust the bundled resource binary [electron/managed-companion-tunnel.mjs:100-112](). Development environments can utilize staged releases or fall back to an absolute `OMB_CLOUDFLARED_PATH` [electron/managed-companion-tunnel.mjs:114-135]().
- **Version Gate (`MANAGED_COMPANION_ORIGIN_VERSION`)**: Stored as version `2`, this gate (`MANAGED_COMPANION_ORIGIN_VERSION = 2`) forces fail-closed credential rotation if the internal tunnel architecture or reusable port configuration changes [electron/managed-companion-tunnel.mjs:16-17, 68-73]().

### Code Entity Space: Tunnel Lifecycle & Staging

```mermaid
classDiagram
    class ManagedCompanionTunnel {
        +normalizeManagedCompanionEndpoint(value)
        +managedCompanionTunnelAccess(credentials)
        +withManagedCompanionTunnelAccess(credentials, provision)
        +resolveCloudflaredBinary(options)
        +cleanupStaleManagedCompanionTokens(runtimeRoot, options)
    }
    class PrepareCloudflared {
        +CLOUDFLARED_VERSION
        +CLOUDFLARED_ASSETS
        +verifyPinnedBinary(value, target)
        +executableTarget(value)
    }
    ManagedCompanionTunnel ..> PrepareCloudflared : "references target verification"
```

Sources: [electron/managed-companion-tunnel.mjs:1-135](), [scripts/prepare-cloudflared.mjs:22-161]()

---

## Companion Account Service & Control Plane Client

The `CompanionAccountService` (`electron/companion-account-service.mjs`) manages user identity, OTP sign-in, installation registration, and endpoint leasing through `ControlPlaneClient` (`electron/control-plane-client.mjs`) [electron/companion-account-service.mjs:1-13]().

### Identity & Provisioning Flow
1. **Control Plane Discovery**: `resolveCompanionControlPlaneURL` enforces safe hosted defaults (`https://accounts.openmausbot.com`) in packaged builds while requiring explicit HTTPS or loopback origins during development [electron/companion-account-service.mjs:15-77]().
2. **OTP Authentication**: The client issues requests via `createControlPlaneClient`, handling Better Auth mutations and transmitting trusted `origin` headers for `/api/auth/` routes [electron/control-plane-client.mjs:112-213]().
3. **Installation & Endpoint Provisioning**: Ensures a unique `clientInstanceId` and installation record (`omb_install_...`), obtaining a Cloudflare tunnel connector token (`MANAGED_COMPANION_TOKEN_FIELD`) [electron/companion-account-service.mjs:21-23, 127-151]().

### Code Entity Space: Account Service & Control Plane

```mermaid
classDiagram
    class CompanionAccountService {
        +state()
        +restore()
        +requestCode(email)
        +verifyCode(email, code)
        +signOut()
    }
    class ControlPlaneClient {
        +health()
        +requestOTP(email)
        +verifyOTP(email, code)
        +ensureInstallation(params)
        +ensureEndpoint(params)
    }
    CompanionAccountService --> ControlPlaneClient : "delegates auth & leases"
    ControlPlaneClient --> ControlPlaneError : "throws on bad status"
```

Sources: [electron/companion-account-service.mjs:1-151](), [electron/control-plane-client.mjs:67-213]()

---

## Companion Origin Gateway, Token Isolation & Guardian

The gateway and guardian components secure local process communication between `cloudflared` and the sidecar.

### Implementation Details
- **Credential Isolation**: The `connectorToken` is never passed via environment variables or CLI arguments. Instead, it is written to a private, short-lived file (`connector-<pid>-<uuid>.token`) in a `0o700` protected directory [electron/managed-companion-tunnel.mjs:1-6, 142-152]().
- **Guardian Supervision**: The tunnel process is spawned using `managed-companion-guardian.mjs`, ensuring the tunnel exits cleanly if the main Electron process crashes and runs with a sanitized environment [electron/managed-companion-tunnel.mjs:12, 137-140]().
- **Origin Gateway**: Allocates a generation-specific Unix Domain Socket (or Named Pipe on Windows) accessible exclusively to the authorized `cloudflared` process, failing closed with `503` if the sidecar terminates [electron/companion-origin-gateway.mjs:1-12]().

Sources: [electron/managed-companion-tunnel.mjs:1-152](), [electron/companion-origin-gateway.mjs:1-12]()

---

# Page: Shared Computers, Managed Desktop & Org Branding

# Shared Computers, Managed Desktop & Org Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/automatic-recovery.md](docs/verification/automatic-recovery.md)
- [docs/verification/computer-wait.md](docs/verification/computer-wait.md)
- [electron/cloud-lending.node-test.mjs](electron/cloud-lending.node-test.mjs)
- [electron/computer-sharing.d.mts](electron/computer-sharing.d.mts)
- [electron/computer-sharing.mjs](electron/computer-sharing.mjs)
- [electron/lend-automatically.node-test.mjs](electron/lend-automatically.node-test.mjs)
- [electron/lending-activity.mjs](electron/lending-activity.mjs)
- [electron/lending-dialogs.mjs](electron/lending-dialogs.mjs)
- [electron/lending-dialogs.node-test.mjs](electron/lending-dialogs.node-test.mjs)
- [electron/lending-guards.node-test.mjs](electron/lending-guards.node-test.mjs)
- [electron/lending-indicator.mjs](electron/lending-indicator.mjs)
- [electron/shared-computer-access.mjs](electron/shared-computer-access.mjs)
- [electron/shared-computer-access.node-test.mjs](electron/shared-computer-access.node-test.mjs)
- [server/automatic-recovery.e2e.test.ts](server/automatic-recovery.e2e.test.ts)
- [server/cloud-team-setup-request.e2e.test.ts](server/cloud-team-setup-request.e2e.test.ts)
- [server/computer-wait.test.ts](server/computer-wait.test.ts)
- [server/computer-wait.ts](server/computer-wait.ts)
- [server/desktop-computer.test.ts](server/desktop-computer.test.ts)
- [server/drivers/claude-auth-recovery.test.ts](server/drivers/claude-auth-recovery.test.ts)
- [server/drivers/claude-auth-recovery.ts](server/drivers/claude-auth-recovery.ts)
- [server/managed-desktop-cleanup.test.ts](server/managed-desktop-cleanup.test.ts)
- [server/shared-computers.test.ts](server/shared-computers.test.ts)
- [server/shared-computers.ts](server/shared-computers.ts)
- [server/thread-events.test.ts](server/thread-events.test.ts)
- [server/thread-events.ts](server/thread-events.ts)
- [server/turn-continuation.test.ts](server/turn-continuation.test.ts)
- [server/turn-continuation.ts](server/turn-continuation.ts)
- [server/turn-outcome.test.ts](server/turn-outcome.test.ts)
- [server/turn-outcome.ts](server/turn-outcome.ts)
- [server/turn-resources.test.ts](server/turn-resources.test.ts)
- [server/turn-resources.ts](server/turn-resources.ts)
- [shared/runtime-events.ts](shared/runtime-events.ts)
- [src/components/Composer.dictation.test.ts](src/components/Composer.dictation.test.ts)
- [src/lib/inspector.test.ts](src/lib/inspector.test.ts)
- [src/lib/inspector.ts](src/lib/inspector.ts)

</details>



## Purpose and Scope
This section covers the desktop infrastructure supporting multi-user computer sharing, enterprise managed desktop enrollment, organization branding, and licensing hooks. The subsystem ensures that remote workspaces or MausBot Cloud instances can securely access local desktop files, run shell commands, or control computer tools under strict user-controlled boundaries (`electron/computer-sharing.mjs` [electron/computer-sharing.mjs:1-124](), `electron/shared-computer-access.mjs` [electron/shared-computer-access.mjs:1-118](), `server/shared-computers.ts` [server/shared-computers.ts:1-93]()), manage enterprise device lifecycles (`electron/managed-desktop.mjs`), apply custom organization logos and bot-icon themes (`electron/organization-branding.mjs`), and enforce enterprise licensing tiers (`server/enterprise.ts`, `enterprise/server/license.ts`).

Sources: `electron/computer-sharing.mjs:1-124`, `electron/shared-computer-access.mjs:1-118`, `server/shared-computers.ts:1-93`

---

## 1. Computer Sharing & Local Authority Boundary
Computer sharing allows a remote OpenMausBot workspace or hosted environment to interact with the local machine's filesystem or run shell commands, but *only* under explicit user consent. The local authority boundary lives entirely on the desktop (`electron/computer-sharing.mjs` and `electron/shared-computer-access.mjs`).

### Core Functions & Validation
- **`createComputerSharing`**: Initializes a background polling worker that connects to trusted remote environments, checking authorization and fetching shared job queues over secure HTTPS boundaries [electron/computer-sharing.mjs:78-123]().
- **`validateSharedFolders`**: Validates selected folder paths to prevent whole-disk or home-directory exposure, enforcing a strict limit of 20 shared folders, ensuring paths reside outside protected system roots, and blocking sensitive personal secret paths (`PERSONAL_SECRETS`, `.ssh`, `.gnupg`, etc.) [electron/computer-sharing.mjs:88-107](), [electron/shared-computer-access.mjs:31-53]().
- **`executeSharedOperation`**: Dispatches specific file and command operations (`list_files`, `read_file`, `write_file`, `edit_file`, `append_file`, `delete_file`, `run_command`, `computer_tools`, `computer_call`) requested by remote jobs against the verified shared folder set [electron/computer-sharing.mjs:112-116](), [electron/shared-computer-access.mjs:1-118]().
- **`sharedCommand`**: Executes safe, restricted shell processes with strict execution time limits (up to 120s or 900s) and output byte caps (256 KB), scrubbing inherited environment variables and API keys [electron/shared-computer-access.mjs:16-21]().

```mermaid
title "Computer Sharing & Local Authority Execution Flow"
graph TD
    subgraph "Remote Space"
        W["WorkspaceEnvironment\n(env.origin)"]
    end

    subgraph "Desktop Shell Code Space"
        CS["createComputerSharing()\n[electron/computer-sharing.mjs]"]
        VF["validateSharedFolders()\n[electron/computer-sharing.mjs:88]"]
        SO["executeSharedOperation()\n[electron/shared-computer-access.mjs:1]"]
        SC["sharedCommand()\n[electron/shared-computer-access.mjs:16]"]
    end

    W -- "HTTPS Poll / Job Queue" --> CS
    CS -- "Enforces Local Grant" --> VF
    VF -- "Authorized Folders" --> SO
    SO -- "Restricted Command" --> SC
```

Sources: `electron/computer-sharing.mjs:78-116`, `electron/shared-computer-access.mjs:1-53`, `server/shared-computers.ts:26-35`

---

## 2. Shared Computer Server Broker & Scope Refusals
The server-side broker (`server/shared-computers.ts`) tracks online shared computer registrations, manages job queues, and validates security scopes before forwarding tasks to connected desktop nodes.

### Broker & Schema Definitions
- **`SharedComputers` Class**: Manages active registrations, authentication tokens, long-polling queues, and job completion/timeout handling [server/shared-computers.ts:54-70]().
- **`sharedComputerRegistration`**: Zod schema validating computer metadata, environment IDs, folder limits, and feature capability flags (`terminal`, `computer`, `commandTimeouts`, `longCommands`, `fileEdits`) [server/shared-computers.ts:9-25]().
- **`sharedComputerOperation`**: Defines operations allowed through the broker interface, such as file management, command execution, and remote MCP tool calls [server/shared-computers.ts:37-46]().

```mermaid
title "Server Broker & Scope Validation Architecture"
graph TD
    subgraph "Server Code Space"
        SC_CLS["SharedComputers\n[server/shared-computers.ts:54]"]
        REG_ZOD["sharedComputerRegistration\n[server/shared-computers.ts:9]"]
        OP_ZOD["sharedComputerOperation\n[server/shared-computers.ts:37]"]
    end

    subgraph "Desktop Client"
        CLI["Desktop Connector Agent"]
    end

    CLI -- "Register / Poll / Complete" --> SC_CLS
    SC_CLS -- "Validate Payload" --> REG_ZOD
    SC_CLS -- "Validate Operation" --> OP_ZOD
```

Sources: `server/shared-computers.ts:9-70`

---

## 3. Managed Desktop & Enterprise Enrollment
The managed desktop subsystem (`electron/managed-desktop.mjs`) handles enterprise fleet enrollment, device-code authentication flows against an OpenMaus Admin portal, token management, and secure IPC bridging between the React frontend and native desktop services.

### State Machine & Enrollment Lifecycle
- **States**: `signed-out`, `connecting`, `connected`, `reauth-required`, `unavailable`.
- **`createManagedDesktopClient`**: Manages credential persistence, background heartbeats, device code polling, and session token renewal [electron/managed-desktop.mjs]().
- **Separation of Privileges**: Device tokens used for session validation and cloud backups are strictly isolated from model-execution tokens (`modelAccessToken`), ensuring that internal worker processes only receive permissions to communicate with approved model providers [scripts/verify-organization-settings.mjs:59-65]().

Sources: `src/components/OrganizationSettings.tsx:10-143`, `electron/managed-desktop.mjs`, `scripts/verify-organization-settings.mjs:36-65`

---

## 4. Organization Branding & UI Integration
Organization branding features allow enterprise deployments to brand the desktop client with custom logos and a curated set of approved bot avatars (`electron/organization-branding.mjs`).

### UI Components
- **`OrganizationSettings`**: Renders the enterprise enrollment interface, displaying current connection status, expiration dates, approved model provider counts, and sign-in/disconnect controls [src/components/OrganizationSettings.tsx:10-142]().
- **`OrganizationIdentity`**: Injects organization-specific logos and styling tokens into the application shell.
- **Security Guardrails**: Branding assets and organization metadata are kept separate from local workspace settings and are excluded from the strict runtime model grant and credential stores [docs/verification/organization-settings.md:18-22]().

Sources: `src/components/OrganizationSettings.tsx:10-143`, `electron/organization-branding.mjs`, `docs/verification/organization-settings.md:1-50`

---

## 5. Enterprise Licensing Hooks
Enterprise licensing logic (`server/enterprise.ts`, `enterprise/server/license.ts`) validates deployment licenses, checks tier capabilities, and enforces seat limits or feature gates in self-hosted or managed environments.

### Key Components
- **`license.ts`**: Implements offline license key verification, cryptographic signature checks, and expiration validation.
- **Enterprise Hooks**: Intercepts harness initialization and provider registries to conditionally enable or disable enterprise-only features (such as advanced multi-agent orchestration controls or compliance audit logging).

Sources: `enterprise/server/license.ts`, `server/enterprise.ts`

---

# Page: Harness Server

# Harness Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



The **Harness Server** (`server/index.ts`) acts as the central orchestrator for OpenMausBot [server/index.ts:1-3](). Clients hold no direct transport connections; instead, the React frontend (`src/state/store.tsx`) dispatches typed commands over HTTP and consumes a single Server-Sent Events (SSE) stream [server/index.ts:1-3](). All provider processes, automation runners, and persistence layers reside within this Node.js host.

### System Architecture

This diagram bridges natural language system roles to underlying code entities in the repository (`server/index.ts`, `server/store.ts`, `server/harness/bus.ts`, etc.).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Server["server/index.ts"]
        Registry["server/harness/registry.ts"]
        Bus["server/harness/bus.ts"]
        Store["server/store.ts"]
        Config["server/config.ts"]
        Routines["server/routines.ts"]
    end

    subgraph "DriverLayer"
        Claude["server/drivers/claude.ts"]
        Codex["server/drivers/codex.ts"]
        ACP["server/drivers/acp/core.ts"]
    end

    subgraph "NativeAndClient"
        Electron["electron/main.mjs"]
        Frontend["src/state/store.tsx"]
    end

    Server --> Registry
    Server --> Store
    Server --> Config
    Server --> Routines
    Registry --> Claude
    Registry --> Codex
    Registry --> ACP
    Bus --> Server
    Claude -- "RuntimeEvent" --> Bus
    ACP -- "RuntimeEvent" --> Bus
    Frontend -- "HTTP/SSE" --> Server
    Electron --> Server
```
Sources: [server/index.ts:1-10](), [server/store.ts:1-15](), [server/harness/bus.ts:1-10](), [server/harness/registry.ts:1-10](), [server/config.ts:1-10]()

---

### Core Subsystems & Orchestration

The harness server coordinates several specialized subsystems to manage persistence, provider communication, automation, data analytics, and security policies. Because this is a parent overview, refer to the individual child pages for deep technical details.

#### 1. HTTP API & SSE Event Stream
Exposes REST endpoints under `server/routes/` for control operations and fans out real-time updates through `/api/events` [server/index.ts:1-3](). Handles internal capability tokens and wire projections (`shared/wire.ts`) [server/index.ts:10-24]().
For details, see [HTTP API & SSE Event Stream](#3.1).
Sources: [server/index.ts:1-24]()

#### 2. State Persistence (Store & Message DB)
Manages bot and group records in `bots.json`/`groups.json`, SQLite-backed message logs (`message-db.ts`), workspace bindings, checkpoints, and resume cursors [server/store.ts:1-15]().
For details, see [State Persistence (Store & Message DB)](#3.2).
Sources: [server/store.ts:1-15]()

#### 3. Configuration & Secrets Management
Parses and validates configuration via `server/config.ts`, handling schema migrations, credential narrowing, feature flags, and UI integration settings [server/config.ts:1-10]().
For details, see [Configuration & Secrets Management](#3.3).
Sources: [server/config.ts:1-10]()

#### 4. EventBus, ProviderRegistry & Redaction
Implements fan-in logging via `server/harness/bus.ts`, dynamic provider loading via `registry.ts`, secret scrubbing via `redact.ts`, and process supervision via `procs.ts` [server/harness/bus.ts:1-10]().
For details, see [EventBus, ProviderRegistry & Redaction](#3.4).
Sources: [server/harness/bus.ts:1-10]()

#### 5. Multi-Agent Groups & Room Orchestration
Orchestrates shared team rooms (`GroupRecord`), turn selection, chief-of-staff system prompts, and task coordination views [server/store.ts:40-52]().
For details, see [Multi-Agent Groups & Room Orchestration](#3.5).
Sources: [server/store.ts:40-52]()

#### 6. Routines, Webhooks & Automation
Manages scheduled routines via `server/routines.ts`, routine checks/recovery, webhook ingress handling, and incident notifications [server/index.ts:150-160]().
For details, see [Routines, Webhooks & Automation](#3.6).
Sources: [server/index.ts:150-160]()

#### 7. Turn Lifecycle: Steering, Queues & Delta Context
Coordinates turn execution via `steer-queue.ts` and `channel-queue.ts`, task timelines, resume recovery, and unseen-message injection via delta context [server/index.ts:160-170]().
For details, see [Turn Lifecycle: Steering, Queues & Delta Context](#3.7).
Sources: [server/index.ts:160-170]()

#### 8. Approvals, Auto-Approve & Tool Policy
Evaluates automated permission policies (`server/auto-approve.ts`), approval modes (`shared/approval-mode.ts`), and agent tool boundaries [server/index.ts:30-40]().
For details, see [Approvals, Auto-Approve & Tool Policy](#3.8).
Sources: [server/index.ts:30-40]()

#### 9. Skills, Team Manifests & Backups
Manages skill authoring (`server/skills.ts`), team libraries, package exports, backups, and bot import/export flows [server/index.ts:1-10]().
For details, see [Skills, Team Manifests & Backups](#3.9).
Sources: [server/index.ts:1-10]()

#### 10. Data Engine, Dashboards & Decider
Provides a DuckDB-backed engine under `server/data/`, chart-compilation with Vega-Lite validation, rpc/routes/tools, frontend dashboards under `src/components/data`, decider routing, and sentinel scanning [server/config.ts:26-27]().
For details, see [Data Engine, Dashboards & Decider](#3.10).
Sources: [server/config.ts:26-27]()

---

### Event Lifecycle: From Driver to UI

This second bridge diagram connects natural language operations (event dispatching and request/response cycles) directly to code entities (`server/drivers/claude.ts`, `server/harness/bus.ts`, `server/store.ts`, `server/index.ts`, `src/state/store.tsx`).

```mermaid
sequenceDiagram
    participant ClaudeDriver as "server/drivers/claude.ts"
    participant EventBus as "server/harness/bus.ts"
    participant Store as "server/store.ts"
    participant HarnessServer as "server/index.ts"
    participant ReactFrontend as "src/state/store.tsx"

    ClaudeDriver->>EventBus: "publish(RuntimeEvent)"
    EventBus->>HarnessServer: "subscriptionCallback()"
    HarnessServer->>Store: "appendMessage()"
    Store-->>HarnessServer: "WireMessage"
    HarnessServer->>ReactFrontend: "SSE /api/events fan-out"
    
    Note over ClaudeDriver,ReactFrontend: "User Interaction Flow"
    ReactFrontend->>HarnessServer: "POST /api/bots/:id/respond"
    HarnessServer->>ClaudeDriver: "respondToRequest()"
```
Sources: [server/index.ts:1-10](), [server/harness/bus.ts:1-10](), [server/store.ts:1-15](), [src/state/store.tsx:1-20]()

---

### Driver and Provider Entity Reference

| Code Entity | Responsibility | Implementation Source |
| :--- | :--- | :--- |
| `ProviderDriver` | Driver factory and configuration binding | `server/harness/registry.ts` |
| `ProviderInstance` | Configured target agent instance | `server/config.ts` |
| `ProviderAdapter` | Active runtime channel session handle | `server/contracts.ts` |
| `RuntimeEvent` | Normalized event stream payload | `server/contracts.ts` |
| `Store` | Durable local-first filesystem database | `server/store.ts` |

Sources: [server/harness/registry.ts:1-10](), [server/config.ts:1-10](), [server/contracts.ts:1-50](), [server/store.ts:1-15]()

---

# Page: HTTP API & SSE Event Stream

# HTTP API & SSE Event Stream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [apps/docs/content/docs/computers/index.mdx](apps/docs/content/docs/computers/index.mdx)
- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/gen-mascot-bodies.ts](scripts/gen-mascot-bodies.ts)
- [scripts/mascot-bodies/generated.test.mjs](scripts/mascot-bodies/generated.test.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [scripts/testing/index-route-ratchet.test.ts](scripts/testing/index-route-ratchet.test.ts)
- [scripts/testing/tighten-ratchets.test.ts](scripts/testing/tighten-ratchets.test.ts)
- [scripts/testing/verification-docs.test.ts](scripts/testing/verification-docs.test.ts)
- [scripts/tighten-ratchets.mjs](scripts/tighten-ratchets.mjs)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/environment.test.ts](server/environment.test.ts)
- [server/environment.ts](server/environment.ts)
- [server/host/README.md](server/host/README.md)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/remote-sessions.test.ts](server/remote-sessions.test.ts)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [server/routes/README.md](server/routes/README.md)
- [server/routes/secret-cards.test.ts](server/routes/secret-cards.test.ts)
- [server/routes/sign-in-cards.test.ts](server/routes/sign-in-cards.test.ts)
- [server/routes/sign-in-cards.ts](server/routes/sign-in-cards.ts)
- [server/routes/table.test.ts](server/routes/table.test.ts)
- [server/sessions.test.ts](server/sessions.test.ts)
- [server/sessions.ts](server/sessions.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/ConnectorCard.tsx](src/components/ConnectorCard.tsx)
- [src/components/ConnectorCard.watch.test.ts](src/components/ConnectorCard.watch.test.ts)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/McpServersPanel.sign-in.test.ts](src/components/McpServersPanel.sign-in.test.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/components/SecretRequestCard.test.ts](src/components/SecretRequestCard.test.ts)
- [src/components/SecretRequestCard.tsx](src/components/SecretRequestCard.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/SignInRequestCard.test.ts](src/components/SignInRequestCard.test.ts)
- [src/components/SignInRequestCard.tsx](src/components/SignInRequestCard.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/connector-oauth.test.ts](src/lib/connector-oauth.test.ts)
- [src/lib/connector-oauth.ts](src/lib/connector-oauth.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)
- [src/lib/session.test.ts](src/lib/session.test.ts)
- [src/lib/session.ts](src/lib/session.ts)
- [src/main.tsx](src/main.tsx)
- [src/pair/PairPage.tsx](src/pair/PairPage.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



## Purpose & Scope
This page details the HTTP API and Server-Sent Events (SSE) streaming architecture of the OpenMausBot harness server (`server/index.ts`). It covers request authentication and session management (`server/request-auth.ts`), internal capability tokens, REST endpoint routing, real-time SSE fan-out (`server/harness/bus.ts`), and structural wire projections (`shared/wire.ts` and `server/store.ts`) that separate server-side private bookkeeping from client-visible wire formats.

Sources: [server/index.ts:1-3](), [server/store.ts:76-93](), [shared/wire.ts:1-10]()

---

## Auth, Sessions, & Capability Tokens

The harness server secures its HTTP and SSE surface using a dual-path authorization mechanism implemented by request guards (`server/request-auth.ts`). Incoming requests are evaluated to determine whether they originate from trusted local contexts (loopback) or authenticated remote sessions.

### Authentication Mechanics
1. **Loopback Requests:** Requests where both the Host and Origin evaluate to loopback addresses are granted local administrative or client scopes, provided they are not improperly proxied.
2. **Session Requests:** Remote or browser-based requests require a bearer token, a session cookie minted by pairing (`server/sessions.ts`), or a short-lived ticket for SSE connections. These requests undergo same-origin validation to prevent Cross-Site Request Forgery (CSRF).
3. **Internal Capability Tokens:** Sidecars and test harnesses (such as `mintTestCapability` in `server/index.test.ts:49-71`) inject internal capability headers (e.g., `x-openmausbot-test-capability`) to authorize restricted internal operations.

Diagram: Natural Language Space to Code Entity Space - Request Authentication Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        IncomingClientRequest["IncomingClientRequest"] --> LoopbackValidation["LoopbackValidation"]
        IncomingClientRequest --> SessionCookieCheck["SessionCookieCheck"]
    end

    subgraph "CodeEntitySpace"
        requestAuth["requestAuth"] --> isLoopbackHost["isLoopbackHost"]
        requestAuth --> isSameOrigin["isSameOrigin"]
        mintTestCapability["mintTestCapability"] --> InternalCapabilityHeader["InternalCapabilityHeader"]
    end

    IncomingClientRequest --> requestAuth
    LoopbackValidation --> isLoopbackHost
    SessionCookieCheck --> isSameOrigin
```
Sources: [server/index.test.ts:49-71](), [server/store.ts:1-10]()

---

## REST API Endpoints

The harness exposes structured REST endpoints for bot and group orchestration, runtime execution, and configuration management. The React frontend interacts with these endpoints via typed client helpers [src/state/store.tsx:2-2]().

### Bot & Group Management
* `GET /api/bots`: Returns all bot records managed by the store.
* `POST /api/bots`: Instantiates a new bot and seeds its initial thread.
* `PATCH /api/bots/:id`: Modifies bot metadata, avatars, or model bindings.
* `POST /api/groups`: Creates a multi-agent room.
* `PATCH /api/groups/:id`: Updates room membership and default responders.

### Interaction & Runtime
* `POST /api/bots/:id/respond`: Dispatches user input into a bot's provider driver session.
* `POST /api/bots/:id/interrupt`: Signals an interruption (`SIGINT`) to the active provider subprocess.
* `POST /api/bots/:id/ask`: Resolves human-in-the-loop permission or prompt requests.
* `POST /api/bots/:id/tasks`: Provisions a new conversation thread (Task).

Sources: [server/index.ts:1-79](), [src/state/store.tsx:1-18]()

---

## SSE Event Stream (`/api/events`) & Fan-Out

The harness uses a single Server-Sent Events (SSE) connection (`/api/events`) to stream real-time updates to clients. When driver processes emit events, the event bus fans them out to all connected clients.

### Connection Lifecycle & Replay Buffer
- Upon connection, clients receive a `hello` frame followed by an in-memory replay buffer to synchronize UI state.
- Events are structured into discrete frame kinds: `runtime` (`RuntimeEvent`), `message` (`Message`), `message.patch`, `bot`, `group`, and `screen` frames.

Sources: [server/index.ts:1-79](), [src/state/store.tsx:70-76]()

---

## Wire Projections (`shared/wire.ts`)

Server-side persistence structures (`TaskRecord`, `GroupRecord` in `server/store.ts`) contain private bookkeeping fields (such as `resumeCursors`, `lastInstanceId`, and `handedMessages`) that must never be exposed to clients. 

To enforce this, projection functions such as `toWireTask` (`server/store.ts:96-102`) strip private keys (`TaskWirePrivateKeys`, `server/store.ts:87`) and project internal data structures into strict wire-safe interfaces (`WireTask`, `WireBot`, `WireGroup`) defined in `shared/wire.ts`.

Diagram: Natural Language Space to Code Entity Space - SSE Fan-Out & Wire Projection Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DriverEventEmitted["DriverEventEmitted"] --> EventFanOut["EventFanOut"]
        ServerRecordStorage["ServerRecordStorage"] --> ClientDataExposurePrevention["ClientDataExposurePrevention"]
    end

    subgraph "CodeEntitySpace"
        EventBus["EventBus"] --> SseBroadcaster["SseBroadcaster"]
        TaskRecord["TaskRecord"] --> toWireTask["toWireTask"]
        toWireTask --> WireTask["WireTask"]
        TaskWirePrivateKeys["TaskWirePrivateKeys"] --> ServerStoreProtection["ServerStoreProtection"]
    end

    DriverEventEmitted --> EventBus
    ServerRecordStorage --> TaskRecord
    toWireTask --> TaskWirePrivateKeys
```
Sources: [server/store.ts:74-102](), [shared/wire.ts:1-35]()

---

# Page: State Persistence (Store & Message DB)

# State Persistence (Store & Message DB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory.md](docs/memory.md)
- [docs/verification/memory-layer.md](docs/verification/memory-layer.md)
- [docs/verification/workspace-backups.md](docs/verification/workspace-backups.md)
- [server/channel-queue.test.ts](server/channel-queue.test.ts)
- [server/channel-queue.ts](server/channel-queue.ts)
- [server/chat-followups-restart.test.ts](server/chat-followups-restart.test.ts)
- [server/chat-followups.test.ts](server/chat-followups.test.ts)
- [server/client-notifications.e2e.test.ts](server/client-notifications.e2e.test.ts)
- [server/cloud-team-private.e2e.test.ts](server/cloud-team-private.e2e.test.ts)
- [server/host/team-member-left.ts](server/host/team-member-left.ts)
- [server/memory-capture-calls.test.ts](server/memory-capture-calls.test.ts)
- [server/memory-capture-restart.e2e.test.ts](server/memory-capture-restart.e2e.test.ts)
- [server/memory-capture.ts](server/memory-capture.ts)
- [server/memory-dream.test.ts](server/memory-dream.test.ts)
- [server/memory-dream.ts](server/memory-dream.ts)
- [server/memory-entries.test.ts](server/memory-entries.test.ts)
- [server/memory-fact-checks.test.ts](server/memory-fact-checks.test.ts)
- [server/memory-fact-checks.ts](server/memory-fact-checks.ts)
- [server/memory-upkeep-lifecycle.test.ts](server/memory-upkeep-lifecycle.test.ts)
- [server/memory-upkeep-writes.test.ts](server/memory-upkeep-writes.test.ts)
- [server/memory-upkeep.test.ts](server/memory-upkeep.test.ts)
- [server/memory-upkeep.ts](server/memory-upkeep.ts)
- [server/message-db.test.ts](server/message-db.test.ts)
- [server/message-db.ts](server/message-db.ts)
- [server/phones.e2e.test.ts](server/phones.e2e.test.ts)
- [server/routes/bot-settings.ts](server/routes/bot-settings.ts)
- [server/routes/channels.ts](server/routes/channels.ts)
- [server/routes/notifications-admin.test.ts](server/routes/notifications-admin.test.ts)
- [server/routes/notifications.test.ts](server/routes/notifications.test.ts)
- [server/routes/notifications.ts](server/routes/notifications.ts)
- [server/routes/tasks.ts](server/routes/tasks.ts)
- [server/steer-e2e.test.ts](server/steer-e2e.test.ts)
- [server/steer-queue.test.ts](server/steer-queue.test.ts)
- [server/steer-queue.ts](server/steer-queue.ts)
- [server/triggers.e2e.test.ts](server/triggers.e2e.test.ts)
- [server/workspace-backup-policy.test.ts](server/workspace-backup-policy.test.ts)
- [server/workspace-backup-policy.ts](server/workspace-backup-policy.ts)
- [server/workspace-backup-workflow.test.ts](server/workspace-backup-workflow.test.ts)
- [server/workspace-backup.test.ts](server/workspace-backup.test.ts)
- [server/workspace-backup.ts](server/workspace-backup.ts)
- [server/workspace.test.ts](server/workspace.test.ts)
- [server/workspace.ts](server/workspace.ts)
- [src/components/bot-settings/MemorySection.test.ts](src/components/bot-settings/MemorySection.test.ts)
- [src/components/bot-settings/MemorySection.tsx](src/components/bot-settings/MemorySection.tsx)
- [src/lib/memory.ts](src/lib/memory.ts)

</details>



## Purpose and Scope

The state persistence layer of OpenMausBot manages the durable recording of bot identities, multi-agent group rooms, independent task execution threads, conversation transcripts, workspace environments, memory stores, and cryptographic backups. It bridges the harness server [server/index.ts]() with local storage under the user's home directory (`~/.openmausbot`) [server/config.ts]().

Sources: [server/message-db.ts:1-15](), [server/workspace.ts:1-15](), [server/config.ts]()

---

## Data Layout & Persistence Architecture

State is partitioned across JSON configuration files for registry metadata, SQLite databases for transcript performance and full-text search, and isolated markdown-based bot workspaces.

### Persistence Hierarchy
1. **`bots.json`**: Central registry of bot records, persistent metadata, model bindings, and per-instance resume cursors [server/store.ts:1-4]().
2. **`groups.json`**: Registry of multi-agent rooms, member lists, default responders, and room prompts [server/store.ts:43-50]().
3. **`messages.db`**: SQLite database managing thread transcripts, active branch leaf states, chat follow-ups, command receipts, and notification logs via `node:sqlite` [server/message-db.ts:1-97]().
4. **Workspaces & Checkpoints**: Isolated working directories (`~/.openmausbot/workspaces/<botId>/`) and git-backed shadow repositories for task execution [server/workspace.ts:1-28](), [server/checkpoints.ts:1-25]().

### Persistence Architecture Diagram

The following diagram maps high-level persistence components to their implementation code entities, bridging natural language spaces to code entity spaces.

```mermaid
graph TD
    subgraph "Code Entity Space"
        StoreClass["Store (server/store.ts)"]
        MessageDb["open / insertMessage (server/message-db.ts)"]
        Workspace["ensureWorkspace / workspaceDir (server/workspace.ts)"]
        Checkpoints["snapshot / restore (server/checkpoints.ts)"]
        Backup["createWorkspaceBackup (server/workspace-backup.ts)"]
    end

    subgraph "Physical Storage"
        BotsJson["bots.json"]
        GroupsJson["groups.json"]
        MessagesDb["messages.db"]
        WorkspaceDirs["workspaces/ & task-workspaces/"]
        ShadowGit[".git shadow repo"]
        EncryptedBackup[".backups/ archive"]
    end

    StoreClass -->|"writeFileAtomic"| BotsJson
    StoreClass -->|"writeFileAtomic"| GroupsJson
    StoreClass -->|"appendMessage / readThread"| MessageDb
    MessageDb -->|"DatabaseSync WAL"| MessagesDb
    StoreClass -->|"workspaceDir"| WorkspaceDirs
    Checkpoints -->|"git commit"| ShadowGit
    Backup -->|"AES-256-GCM tar"| EncryptedBackup
```

Sources: [server/store.ts:1-50](), [server/message-db.ts:1-40](), [server/workspace.ts:1-88](), [server/checkpoints.ts:1-50](), [server/workspace-backup.ts:1-70]()

---

## SQLite Message DB & Transcript Branching

Conversation transcripts are persisted via `server/message-db.ts` using Node.js's built-in SQLite wrapper (`node:sqlite`) [server/message-db.ts:1-12]().

### Database Schema
The SQLite database (`messages.db`) is initialized with WAL journaling (`PRAGMA journal_mode = WAL`) and owner-restricted file permissions (`0o600`) [server/message-db.ts:26-42]().
* **`messages` table**: Stores individual messages keyed by `(thread_id, id)` with columns for timestamp (`at`), role, kind, text content, and serialized JSON representation [server/message-db.ts:43-53]().
* **`thread_state` table**: Tracks the active conversation leaf (`active_leaf_id`) per thread [server/message-db.ts:62-65]().
* **`chat_followups` table**: Persists asynchronous prompt receipts and state queues (such as steered messages) [server/message-db.ts:66-75]().
* **`command_receipts` table**: Caches idempotent execution receipts [server/message-db.ts:76-82]().
* **`notification_log` table**: Records system and bot notifications [server/message-db.ts:83-96]().
* **`messages_fts` (FTS5)**: External-content full-text search virtual table indexed over transcript text via SQLite triggers, providing ranked recall for agent memory tools [server/message-db.ts:114-140]().

### Branching and Tree Traversal
Transcripts support non-linear conversation branching (e.g., message edits or task forks). Messages contain parent references, and the `Store` maintains an active leaf pointer (`activeLeafId`) to resolve the linear sequence visible in the UI [server/store.ts:64-74](). Mid-turn sent messages and steered corrections are backed by the `chat_followups` table and managed through `server/steer-queue.ts` [server/steer-queue.ts:60-78]().

### Transcript Data Flow Diagram

```mermaid
sequenceDiagram
    participant Client as React SPA (src/state/store.tsx)
    participant Server as Harness Server (server/index.ts)
    participant Store as Store (server/store.ts)
    participant MDB as message-db.ts (node:sqlite)

    Client->>Server: HTTP Dispatch (append message/edit)
    Server->>Store: appendMessage(threadId, message)
    Store->>MDB: insertMessage(threadId, message)
    Note over MDB: INSERT OR REPLACE into messages
    Note over MDB: Triggers update messages_fts
    Store->>Store: Update _messages cache
    Store-->>Server: Return resolved transcript branch
    Server-->>Client: Broadcast SSE Event Stream (/api/events)
```

Sources: [server/message-db.ts:1-155](), [server/store.ts:60-120](), [server/steer-queue.ts:60-78]()

---

## Workspaces, Checkpoints & Recent Work

Task execution relies on isolated directory workspaces, markdown-based memory files, and automatic git checkpointing.

### Workspaces (`server/workspace.ts`)
Each bot is provisioned with a private workspace directory (`~/.openmausbot/workspaces/<botId>/`) containing a `MEMORY.md` file and a `memory/` directory [server/workspace.ts:13-84](). 
* **Memory Budgets**: The first 200 lines or 24 KB of `MEMORY.md` (whichever cuts first) load automatically into the bot's system prompt [docs/memory.md:42-48]().
* **Upkeep and Archiving**: Background upkeep routines (`server/memory-upkeep.ts`) capture facts, organize topics, and archive older or expired entries into `memory/archive.md` [server/memory-upkeep.ts:1-15](), [docs/memory.md:55-67]().

### Checkpoints (`server/checkpoints.ts`)
The checkpointing subsystem maintains shadow git repositories under the data directory for each workspace [server/checkpoints.ts:1-20]().
* **`snapshot(botId, cwd, label)`**: Commits the current workspace state into the shadow repo if changes occurred [server/checkpoints.ts:55-79]().
* **`restore(botId, cwd, hash)`**: Resets the work tree back to a specific checkpoint commit without moving HEAD [server/checkpoints.ts:103-128]().

### Workspace Backups (`server/workspace-backup.ts`)
Provides encrypted filesystem snapshots (AES-256-GCM with scrypt-derived keys) for migration and backup purposes, quiescing writers and maintaining a restore journal [server/workspace-backup.ts:1-70]().

Sources: [server/workspace.ts:1-84](), [server/checkpoints.ts:1-50](), [server/workspace-backup.ts:1-70](), [docs/memory.md:1-68]()

---

## Resume Cursors & Session Continuity

Session resumption across server restarts and model switches is handled by recording provider-native continuation state inside task records [server/store.ts:64-74]().

### TaskRecord & Resume Cursors
* **`resumeCursors`**: A per-instance dictionary storing engine-specific continuation tokens (such as Claude CLI session pointers or Codex thread handles) [server/store.ts:65-66]().
* **`lastInstanceId`**: Identifies which driver instance dispatched the most recent turn, determining whether an inline session replay is valid [server/store.ts:67-70]().
* **`handedMessages`**: Tracks the subset of transcript messages already handed to a specific native engine session [server/store.ts:71-73]().

Sources: [server/store.ts:64-85]()

---

## Store API & Operations

The `Store` class provides synchronous in-memory access backed by atomic disk persistence and database transactions [server/store.ts:1-15]().

| Method / Class | Responsibility | Implementation Source |
| :--- | :--- | :--- |
| `Store` | Main state container for bots, groups, and tasks | `[server/store.ts:250-320]()` |
| `createBot()` | Initializes a new bot record, default thread, and greeting | `[server/store.ts:410-450]()` |
| `appendMessage()` | Adds a transcript message and updates SQLite backing | `[server/store.ts:330-360]()` |
| `patchMessage()` | Mutates message metadata (e.g., tool outcomes, card selections) | `[server/store.ts:360-380]()` |
| `switchTaskModel()` | Migrates a task to a new model instance while preserving cursors | `[server/store.test.ts:27-52]()` |
| `addTaskUsage()` | Accumulates token counters and operational spend metrics | `[server/store.ts:400-415]()` |

Sources: [server/store.ts:250-610](), [server/store.test.ts:1-120]()

---

# Page: Configuration & Secrets Management

# Configuration & Secrets Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/security/permissions-and-secrets.mdx](apps/docs/content/docs/security/permissions-and-secrets.mdx)
- [scripts/testing/secret-card-descriptions.test.ts](scripts/testing/secret-card-descriptions.test.ts)
- [server/bot-logins.test.ts](server/bot-logins.test.ts)
- [server/bot-logins.ts](server/bot-logins.ts)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/host/fill-login-turn.test.ts](server/host/fill-login-turn.test.ts)
- [server/host/secret-cards.test.ts](server/host/secret-cards.test.ts)
- [server/host/secret-cards.ts](server/host/secret-cards.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/onepassword.test.ts](server/onepassword.test.ts)
- [server/onepassword.ts](server/onepassword.ts)
- [server/redact.test.ts](server/redact.test.ts)
- [server/redact.ts](server/redact.ts)
- [server/reply-habits.ts](server/reply-habits.ts)
- [server/routes/secret-cards.ts](server/routes/secret-cards.ts)
- [server/routes/vault.test.ts](server/routes/vault.test.ts)
- [server/routes/vault.ts](server/routes/vault.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [server/system-prompt.test.ts](server/system-prompt.test.ts)
- [server/system-prompt.ts](server/system-prompt.ts)
- [server/testing/fake-onepassword.ts](server/testing/fake-onepassword.ts)
- [server/vault-store.ts](server/vault-store.ts)
- [shared/redact.ts](shared/redact.ts)
- [shared/vault.ts](shared/vault.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



OpenMausBot utilizes a local-first configuration strategy centered around a primary JSON store in the user's home directory (`~/.openmausbot/config.json`) [server/config.ts:1-3](). The system manages API credentials for external providers, orchestrates model instances, handles legacy data structure migrations, enforces feature flags, and coordinates secure vault storage and device pairing.

## Data Directory Layout

The application initializes its state within a hidden directory in the user's home folder. This directory provides the root for all persistence, including bot records, message transcripts, secure vaults, and configuration files.

| Constant / Target | Path | Purpose |
| :--- | :--- | :--- |
| `DATA_DIR` | `~/.openmausbot` | Root configuration and metadata (`bots.json`, `config.json`). |
| `EVENTS_DIR` | `~/.openmausbot/events` | Per-thread NDJSON event logs for debugging and auditing. |
| `NATIVE_DIR` | `~/.openmausbot/native` | Storage for compiled binaries and native drivers. |
| `LEGACY_DATA_DIR` | `~/.opengrokbot` | Previous version directory used for automatic migration. |

The initialization logic ensures these directories exist and performs one-time migrations from legacy paths [server/config.ts:4-10](), [server/store.ts:14-14]().

Sources: [server/config.ts:1-10](), [server/store.ts:14-14]()

## The config.json Schema & Migrations

The `AppConfig` interface and associated `zod` schemas define the structure of `~/.openmausbot/config.json`, validating stored properties, environment overrides, and schema migrations.

### Schema Validation & Bounded Constraints
*   **Rooms & Timeouts**: Governed by `roomConfigSchema`, enforcing turn timeouts (`DEFAULT_ROOM_TURN_TIMEOUT_MINUTES`, `MIN_ROOM_TURN_TIMEOUT_MINUTES`, `MAX_ROOM_TURN_TIMEOUT_MINUTES`) and handoff limits [server/config.ts:44-80]().
*   **Browser Profiles**: Validated via `browserProfileSchema` and `legacyBrowserProfileSchema`, ensuring partition IDs conform strictly to lowercase character constraints to prevent filesystem collisions on case-insensitive volumes [server/config.ts:107-134]().
*   **VPS Configuration**: Sanitized via `normalizeVpsConfig()` and `vpsConfigSchema`, restricting VPS persistence to a simple `sshAlias` matching `SSH_ALIAS` regex bounds [server/config.ts:53-73]().
*   **Browser Engine**: `browserEngineConfigSchema` validates CDP targets and WebSocket endpoints [server/config.ts:30-30]().
*   **Local VM Isolation**: `localVmConfigSchema` handles mode settings (`shared`, `per-bot`, `pool`), `maxInstances`, and `idleTimeoutMinutes` [server/config.ts:91-106]().

### Configuration Validation Flow

Title: Configuration Validation Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW_JSON["RawConfigJsonData"]
        USER_PATCH["ApiPutPatchRequest"]
    end

    subgraph "CodeEntitySpace"
        PARSE_STORE["parseStoredConfig"]
        PARSE_PATCH["parseConfigPatch"]
        ROOM_SCHEMA["roomConfigSchema"]
        VPS_SCHEMA["vpsConfigSchema"]
        BROWSER_SCHEMA["browserProfileSchema"]
        VM_SCHEMA["localVmConfigSchema"]
    end

    subgraph "ValidatedConfigSpace"
        VALIDATED_CFG["NormalizedAppConfigObject"]
    end

    RAW_JSON --> PARSE_STORE
    USER_PATCH --> PARSE_PATCH
    PARSE_STORE --> ROOM_SCHEMA
    PARSE_STORE --> VPS_SCHEMA
    PARSE_STORE --> BROWSER_SCHEMA
    PARSE_STORE --> VM_SCHEMA
    PARSE_PATCH --> ROOM_SCHEMA
    PARSE_PATCH --> VPS_SCHEMA
    PARSE_PATCH --> BROWSER_SCHEMA
    PARSE_PATCH --> VM_SCHEMA
    ROOM_SCHEMA --> VALIDATED_CFG
    VPS_SCHEMA --> VALIDATED_CFG
    BROWSER_SCHEMA --> VALIDATED_CFG
    VM_SCHEMA --> VALIDATED_CFG
```

Sources: [server/config.ts:25-134]()

## Credential Narrowing, Feature Flags & Persistence

Configuration management merges disk-based settings with environment variable fallbacks. `saveConfig` utilizes atomic writing mechanisms (`writeFileAtomic`) to protect against partial writes and data corruption [server/config.ts:10-10]().

*   Environment fallbacks map variables directly into runtime configuration when disk properties are absent [server/config.ts:1-3]().
*   Credential narrowing ensures that sensitive keys are stripped from child process environments.
*   **Feature Flags**: Legacy flags are migrated via `migrateLegacyFeatureFlags` to ensure backwards compatibility across version upgrades [server/config.ts:24-24](). Live configuration parameters are integrated using `liveConfigSchema` and `liveConfigWithEnv` [server/config.ts:29-29]().

Sources: [server/config.ts:1-30](), [server/config.ts:10-10]()

## Vault & Secret Cards

OpenMausBot includes a secure vault store (`server/vault-store.ts`) and API routes (`server/routes/vault.ts`) for managing encrypted secrets, login credentials, and integration keys. 

*   **Secret Cards**: Runtime interactions involving sensitive inputs are rendered as secret cards (`server/host/secret-cards.ts`), protecting values during transit and restricting access to authorized scopes.
*   **OnePassword Integration**: Supports external vault resolution via `server/onepassword.ts` when configured by the operator.

Sources: [server/vault-store.ts:1-1](), [server/routes/vault.ts:1-1](), [server/host/secret-cards.ts:1-1]()

## Server Pairing & Device Management

The `ServerPairingCard.tsx` component and associated backend routes manage device pairing, session scopes, and remote client access [src/components/SettingsModal.tsx:24-24]().

*   **Pairing Offers**: `ServerPairingCard` interacts with pairing APIs to mint one-time pairing codes with QR codes for mobile companions or secondary desktop apps.
*   **Access Control**: Ensures that only loopback owners or sessions carrying appropriate scopes can mint pairing codes.

### Credential & Pairing Flow

Title: Credential & Pairing Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PAIR_REQ["OperatorRequestsPairingCode"]
        EDIT_KEYS["OperatorSavesApiKey"]
    end

    subgraph "CodeEntitySpace"
        PAIRING_CARD["ServerPairingCard.tsx"]
        VAULT_ROUTE["server/routes/vault.ts"]
        VAULT_STORE["server/vault-store.ts"]
        CONFIG_SAVE["server/config.ts"]
    end

    subgraph "StorageSpace"
        CONFIG_JSON["config.json"]
        VAULT_DB["VaultEncryptedStore"]
    end

    PAIR_REQ --> PAIRING_CARD
    EDIT_KEYS --> VAULT_ROUTE
    VAULT_ROUTE --> VAULT_STORE
    VAULT_STORE --> VAULT_DB
    CONFIG_SAVE --> CONFIG_JSON
```

Sources: [src/components/SettingsModal.tsx:24-24](), [server/vault-store.ts:1-1](), [server/config.ts:1-10]()

## Settings UI & Section Indexing

The `SettingsModal.tsx` component provides a modular interface for managing global configurations across specialized sections grouped by domain (`SETTINGS_GROUPS`) [src/components/SettingsModal.tsx:1-91]().

*   **Profile Fields**: Auto-saves user name and email attributes [src/components/SettingsModal.tsx:53-53]().
*   **Section Indexing**: Settings sections (`general`, `appearance`, `computers`, `account`) are indexed with keyword arrays for searchability in the modal UI [src/components/SettingsModal.tsx:76-91]().
*   **Specialized Subsections**: Integrates components such as `EnginesSettings`, `LocalComputerSection`, `VaultSettings`, and `ServerPairingCard` [src/components/SettingsModal.tsx:20-34]().

Sources: [src/components/SettingsModal.tsx:1-91]()

---

# Page: EventBus, ProviderRegistry & Redaction

# EventBus, ProviderRegistry & Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bot-box.md](docs/bot-box.md)
- [server/bot-box/box-cleanup.linux.test.ts](server/bot-box/box-cleanup.linux.test.ts)
- [server/bot-box/box-probe.ts](server/bot-box/box-probe.ts)
- [server/bot-box/box.test.ts](server/bot-box/box.test.ts)
- [server/bot-box/box.ts](server/bot-box/box.ts)
- [server/bot-box/hardlink.linux.test.ts](server/bot-box/hardlink.linux.test.ts)
- [server/bot-box/hardlink.test.ts](server/bot-box/hardlink.test.ts)
- [server/bot-box/plan.test.ts](server/bot-box/plan.test.ts)
- [server/bot-box/plan.ts](server/bot-box/plan.ts)
- [server/bot-box/self-check.linux.test.ts](server/bot-box/self-check.linux.test.ts)
- [server/bot-box/self-check.ts](server/bot-box/self-check.ts)
- [server/cloud-health.test.ts](server/cloud-health.test.ts)
- [server/cloud-health.ts](server/cloud-health.ts)
- [server/cloud-team-admin.e2e.test.ts](server/cloud-team-admin.e2e.test.ts)
- [server/cloud-team-admin.ts](server/cloud-team-admin.ts)
- [server/cloud-team.ts](server/cloud-team.ts)
- [server/drivers/claude-login-auth.test.ts](server/drivers/claude-login-auth.test.ts)
- [server/engine-install.test.ts](server/engine-install.test.ts)
- [server/engine-install.ts](server/engine-install.ts)
- [server/engine-roots.ts](server/engine-roots.ts)
- [server/engine-standalone.test.ts](server/engine-standalone.test.ts)
- [server/engine-standalone.ts](server/engine-standalone.ts)
- [server/harness/registry.test.ts](server/harness/registry.test.ts)
- [server/harness/registry.ts](server/harness/registry.ts)
- [server/host/cloud-signed-host.ts](server/host/cloud-signed-host.ts)
- [server/kill-tree-linux.test.ts](server/kill-tree-linux.test.ts)
- [server/kill-tree.test.ts](server/kill-tree.test.ts)
- [server/oom-score.ts](server/oom-score.ts)
- [server/procs.test.ts](server/procs.test.ts)
- [server/procs.ts](server/procs.ts)
- [server/quota-switch.e2e.test.ts](server/quota-switch.e2e.test.ts)
- [server/quota-switch.test.ts](server/quota-switch.test.ts)
- [server/quota-switch.ts](server/quota-switch.ts)
- [server/redact.test.ts](server/redact.test.ts)
- [server/redact.ts](server/redact.ts)
- [server/routes/cloud-signed-box.test.ts](server/routes/cloud-signed-box.test.ts)
- [server/routes/cloud-signed-team-admin.test.ts](server/routes/cloud-signed-team-admin.test.ts)
- [server/routes/cloud-signed.ts](server/routes/cloud-signed.ts)
- [server/standalone-releases.ts](server/standalone-releases.ts)
- [shared/redact.ts](shared/redact.ts)

</details>



The Harness Core provides the central infrastructure for managing LLM provider lifecycles, cross-platform process execution, secret scrubbing, and unifying disparate provider event streams into a single observable bus. It consists of the `ProviderRegistry` (`server/harness/registry.ts`), engine installers (`server/engine-install.ts`, `server/engine-standalone.ts`), the `EventBus` (`server/harness/bus.ts`), the redaction pipeline (`server/redact.ts`, `shared/redact.ts`), and process management (`server/procs.ts`).

---

## ProviderRegistry & Engine Provisioning (`registry.ts`)

The `ProviderRegistry` class in `server/harness/registry.ts` is responsible for transforming configuration maps into live `ProviderInstance` objects. It serves as the primary authority for what models and drivers are available to the system [server/harness/registry.ts:58-74]().

### Instance Lifecycle & Shadowing
A key architectural feature of the registry is its resilience to configuration errors or missing binaries. If a driver fails to load (due to a missing CLI binary, an unknown driver slug, or a config decoding failure), the registry creates a **Shadow Instance** instead of crashing server startup [server/harness/registry.ts:76-124]().

| State | Description |
| :--- | :--- |
| **Live Instance** | Successfully created via `driver.create()`. Holds an active `ProviderInstance` adapter handle [server/harness/registry.ts:102-109](). |
| **Shadow Instance** | Created when a driver is unknown or `create()` rejects. Preserves the `instanceId` and `driverKind` while marking state as `unavailable` with an error reason [server/harness/registry.ts:79-92, 110-122](). |

### The `describe()` Method
The `describe()` method powers the frontend Model Picker and Engine Setup views. It aggregates health/auth snapshots, model catalogs, and driver capabilities for every registry entry [server/harness/registry.ts:132-141](). It also coordinates with path resolution (`findCliCandidates`) to locate binaries for shadow instances [server/harness/registry.ts:7]().

### Standalone & Npm Engine Installation
Engines can be provisioned via npm packages or standalone vendor builds without Node.js [server/engine-install.ts:71-79](). The server inspects engine install descriptors to select between npm and standalone asset runners (`serverInstallFor`) [server/engine-install.ts:71-79](). Standalone releases pin archives, checksums, and executable sha256 hashes in code to protect against tampering during automated downloads (`server/engine-standalone.ts`) [server/engine-standalone.ts:1-24]().

### Registry Initialization Flow
The following diagram maps natural language configuration loading to internal registry and installer code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC["Configure Bot Instances"]
    end

    subgraph "Code Entity Space"
        CONFIG["InstanceConfigMap"]
        REG["ProviderRegistry.load()"]
        DRV_MAP["driversByKind Map"]
        CREATE["driver.create()"]
        LIVE["RegistryEntry.live"]
        SHADOW["RegistryEntry.shadow"]
    end

    NC -->|provides configs| CONFIG
    CONFIG -->|iterates entries| REG
    REG -->|lookup driverKind| DRV_MAP
    DRV_MAP -- "Match Found" --> CREATE
    CREATE -- "Success" --> LIVE
    CREATE -- "Rejection" --> SHADOW
    DRV_MAP -- "Missing Driver" --> SHADOW
```
Sources: [server/harness/registry.ts:58-124](), [server/engine-install.ts:71-79](), [server/engine-standalone.ts:1-24]()

---

## EventBus & NDJSON Logging (`bus.ts`)

The `EventBus` in `server/harness/bus.ts` implements a fan-in pattern where events from multiple independent provider adapters are normalized and merged into a single event stream.

### Key Responsibilities
1. **Fan-In:** Subscribes to `onEvent` emitters across all active `ProviderInstance` adapters [server/harness/bus.ts:27-40]().
2. **Event Guard:** Enforces that an adapter may only emit events matching its own `driverKind`. Cross-driver events are dropped and logged to prevent state pollution [server/harness/bus.ts:32-35]().
3. **Secret Redaction Pipeline:** Intercepts events and passes them through `redactSecrets` before logging or broadcasting [server/harness/bus.ts:44](), [server/redact.ts:44-48]().
4. **Per-Thread NDJSON Logging & Rotation:** Appends sanitized events to per-thread log files under `~/.openmausbot/events/<threadId>.ndjson`. Integrates with thread log rotation policies to manage disk footprint [server/harness/bus.ts:45-73]().
5. **SSE Broadcasting:** Exposes a `subscribe()` method to power real-time updates for SSE streams and the message database [server/harness/bus.ts:88-91]().

Sources: [server/harness/bus.ts:1-91](), [server/redact.ts:44-48]()

---

## Secret Scrubbing & Redaction (`redact.ts`, `shared/redact.ts`)

To prevent API keys, session tokens, and credentials from leaking into native protocol logs, `server/redact.ts` and `shared/redact.ts` enforce a multi-tier redaction pipeline covering name-based, content-based, and held-secret scrubbing.

### Redaction Strategy
- **Name-Based Scrubbing:** Inspects keys in object maps and ACP environment lists (`{name, value}`). If a key name matches substrings like `token`, `secret`, `password`, or `apikey`, its value is masked using `mask()` [shared/redact.ts:10-25]().
- **Content-Based Scrubbing:** Recursively scans arbitrary strings and command lines using `redactSecretsInText()` against known key prefixes (Anthropic, OpenAI, Stripe, GitHub tokens, JWTs, private key blocks) to catch embedded credentials without altering regular text or code [shared/redact.ts:16-35, 86-101]().
- **Held-Secret Scrubbing:** Supports dynamic runtime addition of secret scrapers via `addHeldSecretScrubber()` and `scrubHeldSecrets()` for user-specific passwords or custom authorization values [shared/redact.ts:70-84]().

Sources: [server/redact.ts:1-48](), [shared/redact.ts:1-101]()

---

## Process Management & Spawning (`procs.ts`)

Cross-platform process execution for agent CLIs is managed by `server/procs.ts`. It abstracts platform differences between POSIX and Windows.

### Key Functions & Handling
1. **CLI Resolution (`resolveCli`):** Invokes `env-path.ts` utilities to unwrap npm `.cmd` / `.bat` shims or Node shebang scripts on Windows without breaking JSON argument arrays [server/procs.ts:23-25]().
2. **Command Line Safety (`assertSafeCliArgv`):** Validates that Windows `CreateProcess` argument lengths do not exceed `WINDOWS_SAFE_COMMAND_LINE_CHARS` (30,000 characters), throwing `ENAMETOOLONG` if payloads are too large [server/procs.ts:27-48]().
3. **Controlled Spawning (`spawnCli` / `execCli`):** Spawns agent CLIs with isolated process groups on POSIX (`detached: true`) or hidden console flags on Windows (`windowsHide: true`) [server/procs.ts:50-107]().
4. **Process Tree & Identity Management (`captureCliTree`, `botEngineSessions`):** Tracks Linux process trees (`captureCliTree`) and maintains active session rosters (`botEngineSessions`) to monitor agent subprocess lifecycles [server/procs.ts:74-154]().
5. **Process Tree Termination (`killCliTree`):** Reaps whole process trees (including child MCP servers spawned by the CLI) using `taskkill /T` on Windows or process group signals on POSIX.

### Process Spawning & Tree Management Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Launch Agent CLI Tool"]
    end

    subgraph "Code Entity Space"
        SPAWN["spawnCli()"]
        RESOLVE["resolveCli()"]
        SAFETY["assertSafeCliArgv()"]
        NODE_SPAWN["node:child_process.spawn()"]
        TREE["captureCliTree()"]
        SESSIONS["botEngineSessions()"]
    end

    REQ -->|invokes| SPAWN
    SPAWN --> RESOLVE
    RESOLVE --> SAFETY
    SAFETY -->|Safe Argv| NODE_SPAWN
    NODE_SPAWN --> TREE
    NODE_SPAWN --> SESSIONS
```
Sources: [server/procs.ts:23-154](), [server/env-path.ts:1-162]()

---

## Core Data Structures

### RuntimeEvent Envelope
The canonical event structure emitted across the `EventBus`:

| Event Type | Description |
| :--- | :--- |
| `turn.started` / `turn.completed` | Lifecycle boundaries for agent execution turns [server/contracts.ts:88-98](). |
| `turn.retrying` | Transient failure recovery notice [server/contracts.ts:90-96](). |
| `content.delta` | Streaming incremental text fragments for assistant text or reasoning blocks [server/contracts.ts:113](). |
| `request.opened` | Human-in-the-loop interaction requests (tool permissions or questions) [server/contracts.ts:115-121](). |
| `thread.token-usage.updated` | Real-time aggregate token counts reported by providers [server/contracts.ts:131](). |

Sources: [server/contracts.ts:72-135](), [server/harness/bus.ts:17-40]()

---

# Page: Multi-Agent Groups & Room Orchestration

# Multi-Agent Groups & Room Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/team-incidents.md](docs/team-incidents.md)
- [docs/verification/chat-turns.md](docs/verification/chat-turns.md)
- [docs/verification/context-compaction.md](docs/verification/context-compaction.md)
- [docs/verification/external-runtime.md](docs/verification/external-runtime.md)
- [docs/verification/room-coordination.md](docs/verification/room-coordination.md)
- [server/admission-golden.test.ts](server/admission-golden.test.ts)
- [server/admission.ts](server/admission.ts)
- [server/card-answerers.e2e.test.ts](server/card-answerers.e2e.test.ts)
- [server/chat-replay-kinds.test.ts](server/chat-replay-kinds.test.ts)
- [server/chief-of-staff.test.ts](server/chief-of-staff.test.ts)
- [server/chief-of-staff.ts](server/chief-of-staff.ts)
- [server/claude-turn-failures.e2e.test.ts](server/claude-turn-failures.e2e.test.ts)
- [server/context-rebuild.test.ts](server/context-rebuild.test.ts)
- [server/context-rebuild.ts](server/context-rebuild.ts)
- [server/default-bot.test.ts](server/default-bot.test.ts)
- [server/delta-context.e2e.test.ts](server/delta-context.e2e.test.ts)
- [server/direct-coordination.e2e.test.ts](server/direct-coordination.e2e.test.ts)
- [server/drain-coalescing-golden.test.ts](server/drain-coalescing-golden.test.ts)
- [server/external-runtime-busy.e2e.test.ts](server/external-runtime-busy.e2e.test.ts)
- [server/external-runtime-timeout.e2e.test.ts](server/external-runtime-timeout.e2e.test.ts)
- [server/external-runtime.e2e.test.ts](server/external-runtime.e2e.test.ts)
- [server/headless-cli.e2e.test.ts](server/headless-cli.e2e.test.ts)
- [server/host/chief-notices-retry.test.ts](server/host/chief-notices-retry.test.ts)
- [server/host/chief-notices.ts](server/host/chief-notices.ts)
- [server/host/room-sessions.test.ts](server/host/room-sessions.test.ts)
- [server/host/room-sessions.ts](server/host/room-sessions.ts)
- [server/host/room-transcript.test.ts](server/host/room-transcript.test.ts)
- [server/host/room-transcript.ts](server/host/room-transcript.ts)
- [server/incidents.e2e.test.ts](server/incidents.e2e.test.ts)
- [server/incidents.test.ts](server/incidents.test.ts)
- [server/incidents.ts](server/incidents.ts)
- [server/independent-threads-api.test.ts](server/independent-threads-api.test.ts)
- [server/long-running-chief.e2e.test.ts](server/long-running-chief.e2e.test.ts)
- [server/peer-allowlist.e2e.test.ts](server/peer-allowlist.e2e.test.ts)
- [server/peer-roster.test.ts](server/peer-roster.test.ts)
- [server/peer-roster.ts](server/peer-roster.ts)
- [server/post-to-room.test.ts](server/post-to-room.test.ts)
- [server/question-cards.e2e.test.ts](server/question-cards.e2e.test.ts)
- [server/question-routing.e2e.test.ts](server/question-routing.e2e.test.ts)
- [server/replay-settings.test.ts](server/replay-settings.test.ts)
- [server/replay-settings.ts](server/replay-settings.ts)
- [server/replay-tool-history.e2e.test.ts](server/replay-tool-history.e2e.test.ts)
- [server/resume-recovery.ts](server/resume-recovery.ts)
- [server/room-context-settings.test.ts](server/room-context-settings.test.ts)
- [server/room-context-settings.ts](server/room-context-settings.ts)
- [server/room-context.e2e.test.ts](server/room-context.e2e.test.ts)
- [server/room-context.test.ts](server/room-context.test.ts)
- [server/room-context.ts](server/room-context.ts)
- [server/room-coordination.e2e.test.ts](server/room-coordination.e2e.test.ts)
- [server/room-sessions.e2e.test.ts](server/room-sessions.e2e.test.ts)
- [server/routine-delegation.e2e.test.ts](server/routine-delegation.e2e.test.ts)
- [server/runtime-paths.e2e.test.ts](server/runtime-paths.e2e.test.ts)
- [server/runtime-roots.e2e.test.ts](server/runtime-roots.e2e.test.ts)
- [server/testing/room-handoff-agent.ts](server/testing/room-handoff-agent.ts)
- [server/thread-aware-bots.e2e.test.ts](server/thread-aware-bots.e2e.test.ts)
- [server/thread-capacity-api.test.ts](server/thread-capacity-api.test.ts)
- [server/turn-context.test.ts](server/turn-context.test.ts)
- [server/turn-context.ts](server/turn-context.ts)
- [server/your-computer-consent.test.ts](server/your-computer-consent.test.ts)
- [server/your-computer-consent.ts](server/your-computer-consent.ts)
- [src/components/BrowserProfilesManager.test.ts](src/components/BrowserProfilesManager.test.ts)
- [src/components/ContextWarning.tsx](src/components/ContextWarning.tsx)
- [src/components/whats-new/TeamPicture.test.ts](src/components/whats-new/TeamPicture.test.ts)
- [src/components/whats-new/WhatsNewPopup.test.ts](src/components/whats-new/WhatsNewPopup.test.ts)

</details>



## Purpose & Scope
This leaf page details the multi-agent groups and room orchestration subsystem within OpenMausBot. It covers the `GroupRecord` schema, room turn selection strategies, room sessions and context management, chief-of-staff prompt injection, bounded room handoffs, peer roster rules, team incidents, and the associated frontend visualization components.

## System Architecture

Multi-agent coordination in OpenMausBot allows users and multiple bots to interact within a shared context (a Room or Group). The harness server maintains group state (`GroupRecord`), evaluates turn selection rules, and orchestrates task delegation, handoffs, and peer visibility across team boundaries.

### Natural Language to Code Entity Mapping (Concepts)
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""The Room""]
        B[""Shared Instructions""]
        C[""Turn Order""]
        D[""Room Admin""]
    end

    subgraph "Code Entity Space"
        A1["GroupRecord [server/store.ts]"]
        B1["bulletin [server/store.ts]"]
        C1["memberTurnSelection [server/store.ts]"]
        D1["chiefOfStaffSystemPrompt [server/chief-of-staff.ts]"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
**Sources:** [server/store.ts:154-184](), [server/store.ts:133-136](), [server/chief-of-staff.ts:1-35]()

### Natural Language to Code Entity Mapping (Coordination & Handoffs)
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Teammate Handoff""]
        B[""Group Goal Run""]
        C[""Shared Workspace""]
        D[""Peer Roster""]
    end

    subgraph "Code Entity Space"
        A1["RoomHandoffs [server/host/room-sessions.ts]"]
        B1["groupGoalRun [server/host/room-transcript.ts]"]
        C1["pinnedCwd [server/store.ts]"]
        D1["peerRoster [server/peer-roster.ts]"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
**Sources:** [server/host/room-sessions.ts:1-40](), [server/host/room-transcript.ts:1-30](), [server/store.ts:154-184](), [server/peer-roster.ts:1-40]()

## Data Schema: GroupRecord

Rooms are represented by a `GroupRecord` stored persistently in `groups.json` via `server/store.ts`. It tracks membership, active threads, routing policies, and shared workspace boundaries.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the group. |
| `threadId` | `ThreadId` | The active conversation thread ID associated with the room. |
| `memberIds` | `string[]` | List of Bot IDs belonging to the room. |
| `defaultResponder` | `GroupDefaultResponder` | Policy for handling plain text messages: `everyone`, `mentions`, or a specific `member`. |
| `bulletin` | `string` | Shared system instructions injected into every member's prompt. |
| `busyBotId` | `string \| null` | Transient field tracking the bot currently executing a turn. |
| `pinnedCwd` | `string \| null` | The shared working directory for all members in the room. |

**Sources:** [server/store.ts:154-184](), [server/store.ts:133-136]()

## Room Orchestration & Turn Logic

### Turn Selection Strategy
When a message arrives in a room, the system determines which bots should respond using turn selection policies and mentioned bot parsing:
1. **Explicit Mentions:** If a bot is tagged explicitly in the message text, that bot takes precedence in the queue.
2. **Default Policy:** If no mentions are present, the `defaultResponder` policy dictates routing:
   - `everyone`: All room members are queued to respond.
   - `mentions`: No bot responds unless explicitly tagged.
   - `member`: A designated lead bot receives the turn [server/room-coordination.e2e.test.ts:30-46]().

### Room Sessions & Context
Unlike 1:1 sessions that accumulate long linear chat transcripts, room turns rely on bounded recent transcripts managed by `server/host/room-sessions.ts` and `server/host/room-transcript.ts`. Each settled room turn records that bot's last measured prompt for the room's thread (`memberContext`), allowing agents to retain fresh context without state bloat.

### Chief of Staff & System Prompts
Rooms led by a Chief of Staff receive a specialized system prompt generated by `chiefOfStaffSystemPrompt` defined in `server/chief-of-staff.ts`. This prompt equips the agent with instructions for managing specialists via `create_bot`, `coordinate_bots`, and team libraries without manual intervention [server/chief-of-staff.ts:21-62]().

### Peer Roster & Incidents
The peer roster (`server/peer-roster.ts`) regulates which teammates a bot can discover and coordinate with, enforcing scope boundaries, department matching, and authority checks (`hasAuthority`, `canReach`, `canManage`) [server/peer-roster.ts:38-64](). When coordination errors or deadlocks occur, `server/incidents.ts` logs and surfaces incidents to team dashboards.

**Room Orchestration Flow**
```mermaid
sequenceDiagram
    participant U as User (React Frontend)
    participant H as Harness Server
    participant S as Store (groups.json)
    participant R as RoomSessions
    participant B as Bot Provider Process

    U->>H: POST /api/bots/:id/respond (Room Context)
    H->>S: Lookup GroupRecord
    H->>H: Evaluate Turn Selection
    H->>H: Inject bulletin + chiefOfStaffSystemPrompt
    H->>R: Register Bounded Transcript
    H->>B: Spawn Provider with Room CWD
    B-->>H: Stream Events (SSE)
    H-->>U: Fan-out SSE Events
```
**Sources:** [server/host/room-sessions.ts:1-50](), [server/chief-of-staff.ts:21-62](), [server/store.ts:154-184](), [server/peer-roster.ts:38-64](), [server/incidents.ts:1-25]()

## API Surface

The harness exposes REST endpoints for managing groups and rooms under `server/routes/`:
- **`POST /api/groups`**: Initializes a new room `GroupRecord` and optional starting task.
- **`PATCH /api/groups/:id/setup`**: Finalizes initial configuration such as members and bulletin instructions.
- **`PATCH /api/groups/:id`**: Updates room metadata, including `defaultResponder` and bulletin instructions.

**Sources:** [server/store.ts:154-184]()

## Frontend & View Integration

The frontend UI components (such as `GroupView.tsx` and `TeamMapPage.tsx`) provide users with tools to visualize multi-agent rooms:
- **Message Clustering:** Clusters consecutive messages from the same bot using cluster labels and avatar displays.
- **Shared Workspace Display:** Renders the `pinnedCwd` so users can see the shared working directory where team tools execute.
- **Activity Folding:** Groups tool execution runs into collapsible activity components to maintain transcript readability across parallel room jobs.

**Sources:** [server/direct-coordination.e2e.test.ts:70-94]()

---

# Page: Routines, Webhooks & Automation

# Routines, Webhooks & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/features/automation.mdx](apps/docs/content/docs/features/automation.mdx)
- [companion/test/malformed-requests.test.ts](companion/test/malformed-requests.test.ts)
- [docs/cli-onboarding.md](docs/cli-onboarding.md)
- [docs/proactive-routines.md](docs/proactive-routines.md)
- [docs/verification/first-hour.md](docs/verification/first-hour.md)
- [docs/verification/proactive-routines.md](docs/verification/proactive-routines.md)
- [docs/verification/routines.md](docs/verification/routines.md)
- [electron/cloud-send-kinds.mjs](electron/cloud-send-kinds.mjs)
- [scripts/testing/automations-journey.ui.e2e.test.ts](scripts/testing/automations-journey.ui.e2e.test.ts)
- [scripts/testing/cron-routines-ui.e2e.test.ts](scripts/testing/cron-routines-ui.e2e.test.ts)
- [server/cli-api-setup.test.ts](server/cli-api-setup.test.ts)
- [server/cli-api-setup.ts](server/cli-api-setup.ts)
- [server/cli-phone-setup.test.ts](server/cli-phone-setup.test.ts)
- [server/cli-phone-setup.ts](server/cli-phone-setup.ts)
- [server/cli-setup.test.ts](server/cli-setup.test.ts)
- [server/cli-setup.ts](server/cli-setup.ts)
- [server/cloud-send-kinds.ts](server/cloud-send-kinds.ts)
- [server/cloud-send-routine-merge.e2e.test.ts](server/cloud-send-routine-merge.e2e.test.ts)
- [server/first-hour.e2e.test.ts](server/first-hour.e2e.test.ts)
- [server/host/brief-cards.ts](server/host/brief-cards.ts)
- [server/host/brief-morning.test.ts](server/host/brief-morning.test.ts)
- [server/host/brief.test.ts](server/host/brief.test.ts)
- [server/host/brief.ts](server/host/brief.ts)
- [server/host/default-watch.ts](server/host/default-watch.ts)
- [server/host/first-hour-words.test.ts](server/host/first-hour-words.test.ts)
- [server/host/first-hour-words.ts](server/host/first-hour-words.ts)
- [server/host/first-hour.test.ts](server/host/first-hour.test.ts)
- [server/host/first-hour.ts](server/host/first-hour.ts)
- [server/host/proactive-mausbot.test.ts](server/host/proactive-mausbot.test.ts)
- [server/host/proactive-owner.ts](server/host/proactive-owner.ts)
- [server/host/proactive.test.ts](server/host/proactive.test.ts)
- [server/host/proactive.ts](server/host/proactive.ts)
- [server/host/room-access.test.ts](server/host/room-access.test.ts)
- [server/host/room-access.ts](server/host/room-access.ts)
- [server/host/room-jobs.ts](server/host/room-jobs.ts)
- [server/host/routine-checks.test.ts](server/host/routine-checks.test.ts)
- [server/host/routine-checks.ts](server/host/routine-checks.ts)
- [server/host/webhook-room-deps.ts](server/host/webhook-room-deps.ts)
- [server/host/webhook-room-post.test.ts](server/host/webhook-room-post.test.ts)
- [server/host/webhook-room-post.ts](server/host/webhook-room-post.ts)
- [server/limit-reset.e2e.test.ts](server/limit-reset.e2e.test.ts)
- [server/notification-routing.e2e.test.ts](server/notification-routing.e2e.test.ts)
- [server/notify.test.ts](server/notify.test.ts)
- [server/notify.ts](server/notify.ts)
- [server/proactive-routines.e2e.test.ts](server/proactive-routines.e2e.test.ts)
- [server/room-queue.e2e.test.ts](server/room-queue.e2e.test.ts)
- [server/room-queue.test.ts](server/room-queue.test.ts)
- [server/room-queue.ts](server/room-queue.ts)
- [server/routes/presence.test.ts](server/routes/presence.test.ts)
- [server/routine-input.ts](server/routine-input.ts)
- [server/routine-load.ts](server/routine-load.ts)
- [server/routine-model.e2e.test.ts](server/routine-model.e2e.test.ts)
- [server/routine-model.test.ts](server/routine-model.test.ts)
- [server/routine-results.e2e.test.ts](server/routine-results.e2e.test.ts)
- [server/routines.test.ts](server/routines.test.ts)
- [server/routines.ts](server/routines.ts)
- [server/testing/sse.test.ts](server/testing/sse.test.ts)
- [server/testing/sse.ts](server/testing/sse.ts)
- [server/turn-clock.e2e.test.ts](server/turn-clock.e2e.test.ts)
- [server/turn-clock.test.ts](server/turn-clock.test.ts)
- [server/turn-clock.ts](server/turn-clock.ts)
- [server/webhook-ingress.test.ts](server/webhook-ingress.test.ts)
- [server/webhook-ingress.ts](server/webhook-ingress.ts)
- [server/webhooks.test.ts](server/webhooks.test.ts)
- [server/webhooks.ts](server/webhooks.ts)
- [shared/notification.ts](shared/notification.ts)
- [shared/routines.ts](shared/routines.ts)
- [shared/webhooks.ts](shared/webhooks.ts)
- [src/components/RoutineCalendarPage.simple.test.ts](src/components/RoutineCalendarPage.simple.test.ts)
- [src/components/RoutineCalendarPage.tsx](src/components/RoutineCalendarPage.tsx)
- [src/components/RoutinesPage.tsx](src/components/RoutinesPage.tsx)
- [src/components/TriggersPage.tsx](src/components/TriggersPage.tsx)
- [src/components/automations/AppEventEditor.tsx](src/components/automations/AppEventEditor.tsx)
- [src/components/automations/actions.ts](src/components/automations/actions.ts)
- [src/components/automations/app-events.test.ts](src/components/automations/app-events.test.ts)
- [src/components/automations/automations.test.ts](src/components/automations/automations.test.ts)
- [src/components/automations/parts.tsx](src/components/automations/parts.tsx)
- [src/lib/automations.test.ts](src/lib/automations.test.ts)
- [src/lib/automations.ts](src/lib/automations.ts)
- [src/lib/bot-creation-draft.ts](src/lib/bot-creation-draft.ts)
- [src/lib/notify.test.ts](src/lib/notify.test.ts)
- [src/lib/notify.ts](src/lib/notify.ts)
- [src/lib/routines.ts](src/lib/routines.ts)
- [src/lib/webhooks.test.ts](src/lib/webhooks.test.ts)
- [src/lib/webhooks.ts](src/lib/webhooks.ts)
- [src/state/notification-open.test.ts](src/state/notification-open.test.ts)

</details>



## Purpose and Scope
This page details the automation and scheduling subsystems in OpenMausBot. It covers time-based automation via **Routines** (`server/routines.ts`), external event-driven triggers via **Webhooks** (`server/webhooks.ts` and `server/webhook-ingress.ts`), proactive agent briefs (`server/host/brief.ts`), incident management, and notifications (`src/lib/notify.ts`), alongside their associated UI surfaces (`src/components/RoutineCalendarPage.tsx` and `src/components/TriggersPage.tsx`).

---

## 1. Routines & Advanced Scheduling

Routines are recurring or one-off tasks assigned to a bot or room goal. The `RoutineManager` in `server/routines.ts` handles persistence, schedule parsing (interval, cron, daily, once), queue deferrals, continuity carries, and lifecycle execution [server/routines.ts:1-140]().

### Data Model and Persistence
Routines and their execution receipts are stored persistently within the workspace data directory [server/routines.ts:2-8](). The architecture distinguishes two core interfaces:
*   **`Routine`**: The durable definition of the task, containing `id`, `name`, `prompt`, `target` (`bot` or `room-goal`), `botId`, `groupId`, `runOn` (`maus` or `cloud`), `schedule`, duration/timeout constraints, attachments, and flags like `continuity` and `overlap` (`skip` or `queue`) [server/routines.ts:49-83]().
*   **`RoutineRun`**: A historical receipt of an execution attempt tracking `id`, `routineId`, `status` (`queued`, `running`, `waiting`, `completed`, `failed`, `cancelled`), `scheduledFor`, `startedAt`, `finishedAt`, `output`, `error`, and performance metrics [server/routines.ts:91-138]().

### Schedule Types and Cron Support
The scheduler supports multiple schedule variants parsed through dedicated rules [server/routines.ts:40-44]():
1.  **Once**: Executes at a specific Unix epoch timestamp (`at`) [server/routines.ts:41]().
2.  **Daily**: Executes at a specified wall-clock time string (`time`) across configured local weekdays [server/routines.ts:42]().
3.  **Cron**: Evaluates standard cron expressions via `RoutineCronSchedule` against local or configured timezones [server/routines.ts:43](), [server/routines.test.ts:114-115]().
4.  **Interval**: Recurring cadences defined by `RoutineIntervalSchedule` supporting optional weekdays, time-of-day windows, and limits [server/routines.ts:19-29]().

### Scheduler Loop and Deferral Logic
The `RoutineManager` evaluates routines during regular ticks:
1.  Identifies routines where `nextRunAt` has elapsed [server/routines.ts:400-410]().
2.  Inspects target availability (`botState()` or `goalState()`). If a target bot or room is busy, runs are held in a `queued` state with a `deferredAt` timestamp [server/routines.ts:134-135]().
3.  Dispatches executions and emits runtime event frames [server/routines.test.ts:67-83]().

Sources: [server/routines.ts:1-160](), [server/routines.test.ts:112-164]()

---

## 2. Webhooks & External Ingress

Webhooks enable external services to trigger bot automation flows via authenticated HTTP POST requests.

### Ingress Architecture & Security
`server/webhook-ingress.ts` implements a dedicated HTTP server for processing inbound webhook events:
*   **Capability URLs**: Endpoints are structured around capability paths (`/hooks/[endpointId]/[secret]`) or standard `Authorization: Bearer [secret]` headers [server/webhook-ingress.ts:103-112]().
*   **Payload Ingestion**: Supports `application/json`, `application/x-www-form-urlencoded`, and text formats up to `MAX_WEBHOOK_BODY_BYTES` (256 KB) [server/webhook-ingress.ts:8-61]().
*   **Deduplication**: Ingress handlers inspect headers like `idempotency-key`, `x-webhook-id`, or `x-github-delivery` to prevent duplicate runs from network retries [server/webhook-ingress.ts:74-81]().

### Webhook Manager & Sealing
`server/webhooks.ts` manages webhook definitions, rate limits, and attempt history (`WebhookAttempt`) [server/webhooks.ts:59-92]().
*   **Secret Hashing and Sealing**: The system stores only a SHA-256 `secretHash` in public files while securely sealing the raw secret beside it (`sealedSecret` using `WEBHOOK_KEY_FILE`), preventing plain-text exposure in workspace backups while retaining recovery [server/webhooks.ts:133-157]().
*   **Verification Workflow**: Newly created webhooks default to `verificationPending: true`, capturing the first incoming request as a `verificationSample` for person review before production processing [server/webhooks.ts:117-146]().

Sources: [server/webhooks.ts:1-173](), [server/webhook-ingress.ts:1-151](), [server/webhooks.test.ts:91-158]()

---

## 3. Proactive Brief & Host Automations

The proactive briefing system (`server/host/brief.ts`) aggregates checks, mail, meetings, and ideas into a single server-built daily card in a dedicated chat [server/host/brief.ts:1-6]().

*   **Brief State Machine**: Persists metadata in `brief.json` conforming to `stateSchema`, tracking last active times, home bot/thread bindings, introduced dates, important message IDs, dismissed items, and morning notification flags [server/host/brief.ts:50-68]().
*   **Morning Dispatches**: When a morning time is configured, the briefing routine posts and pushes a synthesized summary combining overnight work and pending attention items [server/host/brief.ts:105-112]().

Sources: [server/host/brief.ts:1-123](), [server/host/brief.test.ts:1-65]()

---

## 4. Notifications, Incidents & Alerts

The notification subsystem manages when automated events or agent states interrupt the user via desktop banners or push notifications.

*   **Notification Kinds**: Standardizes notification delivery and logging through helpers in `server/notify.ts` and UI state in `src/lib/notify.ts`.
*   **UI Integration**: Notifications render alerts for routine failures, queue deferrals, approvals, and questions across desktop notifications and badge dots [src/lib/notify.ts:1-50]().

Sources: [server/notify.ts:1-50](), [src/lib/notify.ts:1-50]()

---

## 5. UI Components: Routine Calendar & Editor

The UI layer provides comprehensive schedule visualization and management.
*   **`RoutineCalendarPage.tsx`**: Renders calendar grid and list-view layouts for routines and calendar calls, supporting interval presets, cron choices via `CronScheduleFields`, and limit reset markers [src/components/RoutineCalendarPage.tsx:1-100]().
*   **Results Routing**: Allows scoping routine results to specific conversation threads or a bot's main thread via `ResultsDestination` [src/components/RoutineCalendarPage.tsx:38]() [docs/verification/routines.md:109-110]().

Sources: [src/components/RoutineCalendarPage.tsx:1-182](), [src/components/TriggersPage.tsx:1-100](), [docs/verification/routines.md:1-113]()

---

## 6. Architecture & Data Flow

Title: "AutomationTriggerDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [ScheduleTrigger] -->|TimeElapsed| RM["RoutineManager.tick()"]
        [ExternalWebhook] -->|HTTP_POST| WI["WebhookIngressHandler"]
    end

    subgraph "CodeEntitySpace"
        WI -->|authorizeAndReceive| WM["WebhookManager.receive()"]
        WM -->|enqueueRoutineRun| RM
        RM -->|checkBotState| BS["botState()"]
        RM -->|startTurn| ST["startTurn()"]
    end

    subgraph "ExecutionTargets"
        ST -->|runOn: maus| LD["LocalDriver"]
        ST -->|runOn: cloud| BD["BoxAgentDriver"]
    end

    RM -- "Create Receipt" --> RRS["RoutineRun Schema"]
    WM -- "Log Attempt" --> WAS["WebhookAttempt Schema"]
```
Sources: [server/routines.ts:40-160](), [server/webhook-ingress.ts:1-120](), [server/webhooks.ts:59-92]()

Title: "AutomationCodeEntities"
```mermaid
classDiagram
    class RoutineManager {
        +routines: Routine[]
        +runs: RoutineRun[]
        +tick()
        +create(input)
        +update(id, changes)
        +wakeHold()
    }
    class WebhookManager {
        +webhooks: StoredWebhookTrigger[]
        +attempts: WebhookAttempt[]
        +receive(endpointId, secret, event)
        +authorize(endpointId, secret)
    }
    class WebhookIngressHandler {
        +server: Server
        +handle(req, res)
    }
    class BriefManager {
        +store: Store
        +active(mode, zone)
    }

    WebhookIngressHandler --> WebhookManager : dispatches
    WebhookManager --> RoutineManager : enqueues runs
    RoutineManager --> BriefManager : updates status
```
Sources: [server/routines.ts:49-138](), [server/webhooks.ts:59-86](), [server/webhook-ingress.ts:92-151](), [server/host/brief.ts:71-103]()

---

## 7. Implementation Reference

| Entity | Implementation File | Role |
| :--- | :--- | :--- |
| `RoutineManager` | `server/routines.ts` | Manages time-based scheduling, interval/cron calculations, and run lifecycles. |
| `WebhookManager` | `server/webhooks.ts` | Handles webhook secret sealing, storage, and validation. |
| `WebhookIngress` | `server/webhook-ingress.ts` | HTTP listener for inbound webhook ingress endpoints and request parsing. |
| `BriefManager` | `server/host/brief.ts` | Synthesizes daily proactive agent briefings and morning dispatches. |
| `TriggersPage` | `src/components/TriggersPage.tsx` | React UI component rendering automation filters, schedules, and lists. |

Sources: [server/routines.ts:1-160](), [server/webhooks.ts:1-173](), [server/webhook-ingress.ts:1-183](), [server/host/brief.ts:1-103](), [src/components/TriggersPage.tsx:1-100]()

---

# Page: Turn Lifecycle: Steering, Queues & Delta Context

# Turn Lifecycle: Steering, Queues & Delta Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtime-contract.md](docs/runtime-contract.md)
- [docs/verification/computer-wait.md](docs/verification/computer-wait.md)
- [server/computer-wait.test.ts](server/computer-wait.test.ts)
- [server/computer-wait.ts](server/computer-wait.ts)
- [server/coordinator.test.ts](server/coordinator.test.ts)
- [server/coordinator.ts](server/coordinator.ts)
- [server/delta-context.test.ts](server/delta-context.test.ts)
- [server/delta-context.ts](server/delta-context.ts)
- [server/desktop-computer.test.ts](server/desktop-computer.test.ts)
- [server/engine-memory.test.ts](server/engine-memory.test.ts)
- [server/engine-memory.ts](server/engine-memory.ts)
- [server/host/idle-threads.test.ts](server/host/idle-threads.test.ts)
- [server/host/idle-threads.ts](server/host/idle-threads.ts)
- [server/host/lending-lifts.test.ts](server/host/lending-lifts.test.ts)
- [server/host/lending-lifts.ts](server/host/lending-lifts.ts)
- [server/host/person-stop.test.ts](server/host/person-stop.test.ts)
- [server/host/person-stop.ts](server/host/person-stop.ts)
- [server/host/work-thread.test.ts](server/host/work-thread.test.ts)
- [server/host/work-thread.ts](server/host/work-thread.ts)
- [server/lending-memory.test.ts](server/lending-memory.test.ts)
- [server/lending-memory.ts](server/lending-memory.ts)
- [server/managed-desktop-cleanup.test.ts](server/managed-desktop-cleanup.test.ts)
- [server/records-block.ts](server/records-block.ts)
- [server/replies.test.ts](server/replies.test.ts)
- [server/replies.ts](server/replies.ts)
- [server/runtime-coordinator.test.ts](server/runtime-coordinator.test.ts)
- [server/runtime-coordinator.ts](server/runtime-coordinator.ts)
- [server/runtime/envelope.test.ts](server/runtime/envelope.test.ts)
- [server/runtime/envelope.ts](server/runtime/envelope.ts)
- [server/runtime/runtime.test.ts](server/runtime/runtime.test.ts)
- [server/runtime/runtime.ts](server/runtime/runtime.ts)
- [server/runtime/scenarios.test.ts](server/runtime/scenarios.test.ts)
- [server/runtime/store.test.ts](server/runtime/store.test.ts)
- [server/runtime/store.ts](server/runtime/store.ts)
- [server/runtime/tree.ts](server/runtime/tree.ts)
- [server/runtime/types.ts](server/runtime/types.ts)
- [server/task-timeline.test.ts](server/task-timeline.test.ts)
- [server/thread-events.test.ts](server/thread-events.test.ts)
- [server/thread-events.ts](server/thread-events.ts)
- [server/turn-continuation.test.ts](server/turn-continuation.test.ts)
- [server/turn-continuation.ts](server/turn-continuation.ts)
- [server/turn-outcome.test.ts](server/turn-outcome.test.ts)
- [server/turn-outcome.ts](server/turn-outcome.ts)
- [server/turn-resources.test.ts](server/turn-resources.test.ts)
- [server/turn-resources.ts](server/turn-resources.ts)
- [server/turn-watchdog.test.ts](server/turn-watchdog.test.ts)
- [server/turn-watchdog.ts](server/turn-watchdog.ts)
- [server/webhook-room-post.e2e.test.ts](server/webhook-room-post.e2e.test.ts)
- [shared/runtime-events.ts](shared/runtime-events.ts)
- [src/components/ActivityPanel.tsx](src/components/ActivityPanel.tsx)
- [src/components/ComputerPanel.live.test.ts](src/components/ComputerPanel.live.test.ts)
- [src/components/InspectorPanel.tsx](src/components/InspectorPanel.tsx)
- [src/components/live-panels.test.ts](src/components/live-panels.test.ts)
- [src/lib/inspector-window.test.ts](src/lib/inspector-window.test.ts)
- [src/lib/inspector-window.ts](src/lib/inspector-window.ts)
- [src/lib/inspector.test.ts](src/lib/inspector.test.ts)
- [src/lib/inspector.ts](src/lib/inspector.ts)
- [src/lib/taskTimeline.ts](src/lib/taskTimeline.ts)

</details>



## Purpose and Scope
This document details the mechanics governing agent turn lifecycles within the OpenMausBot harness server. It covers the queue-and-steer subsystem (`server/steer-queue.ts`), channel sequencing (`server/channel-queue.ts`), the runtime coordinator and envelopes (`server/runtime-coordinator.ts`, `server/runtime/envelope.ts`), watchdog/repeat detection (`server/turn-watchdog.ts`), resume-recovery mechanics, delta-context unseen-message injection, and the task timeline and inspector modules (`src/lib/inspector.ts`).

---

## 1. Queue-and-Steer Architecture (`server/steer-queue.ts`)

When a user submits a message to an AI bot while it is actively executing a turn, OpenMausBot intercepts the request instead of rejecting it with an HTTP conflict error. The message is held in a durable queue until the bot settles, after which it drains and executes as a single follow-up turn where individual lines are joined by a blank line [server/steer-queue.ts:1-19]().

Queue state is tracked in a local memory map (`queues`) indexed by `threadId` and persisted via SQLite through message database utilities (`server/message-db.ts`) [server/steer-queue.ts:20-50](). 

```mermaid
graph TD
  UserSend["User Sends Message Mid-Turn"] --> CheckState{"Bot Busy?"}
  CheckState -->|Yes| QueueMsg["queueSteeredMessage() in server/steer-queue.ts"]
  CheckState -->|No| NormalRun["Dispatch Normal Turn"]
  QueueMsg --> Persist["Persist via chatFollowups in server/message-db.ts"]
  Persist --> Wait["Hold in queues Map until bot settles"]
  Wait --> Drain["drainSteeredMessages() called on settle"]
  Drain --> Join["Merge prompt lines with blank lines"]
  Join --> RunTurn["Execute unified follow-up turn"]
```
*Sources: [server/steer-queue.ts:1-124](), [server/steer-queue.test.ts:1-80]*

The system also computes queue positions for capacity-limited workers using `queuedThreadPosition()`, while `queuedSteerSnapshot()` exposes public receipts to clients without revealing internal provider prompts or private reply contexts [server/steer-queue.ts:77-138]().

*Sources: [server/steer-queue.ts:1-138](), [server/steer-queue.test.ts:1-80]*

---

## 2. Runtime Coordinator, Envelopes & Context (`server/runtime-coordinator.ts`, `server/runtime/envelope.ts`, `server/runtime/runtime.ts`)

Work hand-offs between agents, routines, and user inputs are managed centrally by the `RuntimeCoordinator` (`server/runtime-coordinator.ts`) and `Runtime` (`server/runtime/runtime.ts`), adhering to the unified job runtime contract (`docs/runtime-contract.md`) [docs/runtime-contract.md:1-25](). 

Each turn execution is wrapped with structured context via envelope generators (`server/runtime/envelope.ts`), which compose root turns, resumes, reports, and questions with appropriate provenance and instruction framing (`ENVELOPE_MARK`, `composeEnvelope`) [server/runtime/envelope.ts:8-120]().

```mermaid
graph TD
  Request["Incoming BeginRequest / Enqueue"] --> Coordinator["RuntimeCoordinator in server/runtime-coordinator.ts"]
  Coordinator --> Store["Persist Assignment in runtime.db via openRuntimeStore()"]
  Coordinator --> Admit["Admission Gate / canStart in server/runtime/runtime.ts"]
  Admit --> Dispatch["Run Host Turn via CoordinatorHost.run()"]
  Dispatch --> Compose["composeEnvelope() / composeResume() in server/runtime/envelope.ts"]
  Compose --> Output["Model Engine Prompt with Context"]
```
*Sources: [server/runtime-coordinator.ts:1-125](), [server/runtime/envelope.ts:1-120](), [server/runtime/runtime.ts:1-140](), [docs/runtime-contract.md:25-40]*

The runtime ensures strict isolation between execution states: states such as `queued`, `running`, `waiting`, `needs_input`, and `resume` are transitioned via SQLite transactions (`openRuntimeStore()`) to survive host crashes safely [docs/runtime-contract.md:25-35]().

*Sources: [server/runtime-coordinator.ts:1-700](), [server/runtime/envelope.ts:1-275](), [server/runtime/runtime.ts:1-140](), [docs/runtime-contract.md:1-40]*

---

## 3. Watchdog & Repeat Detection (`server/turn-watchdog.ts`, `server/repeat-detector.ts`)

To prevent infinite loops or hung tool calls during a turn, OpenMausBot employs turn watchdogs and repeat detectors:
* **Turn Watchdog (`server/turn-watchdog.ts`)**: Enforces per-turn stall timeouts (`stallLimitMs`), tool stall timeouts, and parked state checks (`setWaitingOnHuman`, `setWaitingOnComputer`) to automatically terminate unresponsive or looping agent executions via `TurnWatchdog.sweep()` [server/turn-watchdog.ts:1-168]().
* **Repeat Detector (`server/repeat-detector.ts`)**: Monitors tool invocations within a single turn. By computing unique call keys (`callKey`, `toolItemKey`), it tracks repeated tool execution counts against configured thresholds, flagging loops while leaving mitigation to the person via the Stop action [server/repeat-detector.ts:1-48]().

*Sources: [server/turn-watchdog.ts:1-177](), [server/turn-watchdog.test.ts:1-166](), [server/repeat-detector.ts:1-48]*

---

## 4. Session Resume & Recovery (`server/resume-recovery.ts`)

If a provider driver rejects a native session token (e.g., due to server restarts or context expiration), the harness falls back to session recovery logic. Active branch history is compiled, prefixed with recovery notices, and appended with the latest user prompt to enable seamless re-establishment of conversational state.

*Sources: [server/message-db.ts:67-78](), [server/resume-recovery.ts:1-50]*

---

## 5. Delta Context & Unseen Message Injection (`server/delta-context.ts`)

To support multi-agent rooms and delegations, messages generated out-of-band must be injected into active contexts safely. `server/delta-context.ts` manages unseen message injection, applying provenance framing and sanitizing payloads to prevent prompt injection or fake user-role declarations.

*Sources: [server/steer-queue.ts:1-46](), [server/delta-context.ts:1-60]*

---

## 6. Task Timeline and Inspector (`src/lib/inspector.ts`)

The frontend visualizes task execution and run logs through timeline transformations and inspector utilities. `src/lib/inspector.ts` processes raw execution traces into structured timeline arrays, ensuring sensitive command flags or credentials undergo automatic secret redaction (`redactSecretsInText`) before rendering in debug views.

```mermaid
graph TD
  RawTranscript["Raw Transcript Messages"] --> Inspector["src/lib/inspector.ts"]
  Inspector --> Parse["Extract Tool Calls & Timeline Events"]
  Parse --> Redact["redactSecretsInText() Scrub Credentials"]
  Redact --> Render["InspectorPanel / RunLog UI"]
```
*Sources: [src/lib/inspector.ts:1-50](), [server/steer-queue.ts:1-50]*

*Sources: [src/lib/inspector.ts:1-50](), [server/steer-queue.ts:1-50]*

---

# Page: Approvals, Auto-Approve & Tool Policy

# Approvals, Auto-Approve & Tool Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/approval-levels.md](docs/approval-levels.md)
- [docs/screenshots/composer-icon-only.png](docs/screenshots/composer-icon-only.png)
- [docs/verification/peer-approvals.md](docs/verification/peer-approvals.md)
- [electron/approval-trusted-mode.cjs](electron/approval-trusted-mode.cjs)
- [electron/approval-trusted-mode.node-test.mjs](electron/approval-trusted-mode.node-test.mjs)
- [scripts/smoke-approval-modes.cjs](scripts/smoke-approval-modes.cjs)
- [server/approval-mode.test.ts](server/approval-mode.test.ts)
- [server/auto-approve-undelivered.test.ts](server/auto-approve-undelivered.test.ts)
- [server/auto-approve.test.ts](server/auto-approve.test.ts)
- [server/auto-approve.ts](server/auto-approve.ts)
- [server/drivers/acp/question-requests.ts](server/drivers/acp/question-requests.ts)
- [server/drivers/chat-tool-approval.test.ts](server/drivers/chat-tool-approval.test.ts)
- [server/drivers/chat-tool-approval.ts](server/drivers/chat-tool-approval.ts)
- [server/drivers/muse-code.test.ts](server/drivers/muse-code.test.ts)
- [server/drivers/muse-code.ts](server/drivers/muse-code.ts)
- [server/drivers/openai-chat-safety-floor.test.ts](server/drivers/openai-chat-safety-floor.test.ts)
- [server/drivers/permission-command.test.ts](server/drivers/permission-command.test.ts)
- [server/drivers/permission-command.ts](server/drivers/permission-command.ts)
- [server/drivers/self-answer-safety-floor.test.ts](server/drivers/self-answer-safety-floor.test.ts)
- [server/peer-approval.e2e.test.ts](server/peer-approval.e2e.test.ts)
- [server/peer-approval.test.ts](server/peer-approval.test.ts)
- [server/peer-approval.ts](server/peer-approval.ts)
- [server/safety-floor-gate.test.ts](server/safety-floor-gate.test.ts)
- [server/safety-floor-gate.ts](server/safety-floor-gate.ts)
- [server/safety-floor.e2e.test.ts](server/safety-floor.e2e.test.ts)
- [shared/approval-mode.ts](shared/approval-mode.ts)
- [src/components/ApprovalCard.test.ts](src/components/ApprovalCard.test.ts)
- [src/components/ApprovalCard.tsx](src/components/ApprovalCard.tsx)
- [src/components/ApprovalModeSelector.test.ts](src/components/ApprovalModeSelector.test.ts)
- [src/components/ApprovalModeSelector.tsx](src/components/ApprovalModeSelector.tsx)
- [src/components/BotProjects.tsx](src/components/BotProjects.tsx)
- [src/components/ExportTranscriptMenu.tsx](src/components/ExportTranscriptMenu.tsx)
- [src/components/PendingApproval.command-allowlist.test.ts](src/components/PendingApproval.command-allowlist.test.ts)
- [src/components/PendingApproval.tsx](src/components/PendingApproval.tsx)
- [src/components/PlaceChip.dom.test.ts](src/components/PlaceChip.dom.test.ts)
- [src/components/PlaceChip.test.ts](src/components/PlaceChip.test.ts)
- [src/components/PlaceChip.tsx](src/components/PlaceChip.tsx)
- [src/lib/place.test.ts](src/lib/place.test.ts)
- [src/lib/place.ts](src/lib/place.ts)

</details>



## Purpose and Scope

This wiki page covers OpenMausBot's approval and auto-approve architecture. The subsystem ensures that actions requiring human confirmation are accurately intercepted, evaluated against the bot's configured approval mode, and presented cleanly through the user interface or synthesized via automated heuristics. 

The architecture spans shared utility functions in `shared/approval-mode.ts` [shared/approval-mode.ts:1-112], server-side decision heuristics in `server/auto-approve.ts` [server/auto-approve.ts:1-137], the safety floor gate (`server/safety-floor-gate.ts`), peer approval workflows (`server/peer-approval.ts`), React components (`ApprovalModeSelector.tsx`, `ApprovalCard.tsx`, `PendingApproval.tsx`), and formal documentation in `docs/approval-levels.md` [docs/approval-levels.md:1-100].

---

## 1. Approval Mode Taxonomy & Shared Logic (`shared/approval-mode.ts`)

OpenMausBot supports five durable approval modes defined in `shared/approval-mode.ts`: `ask`, `edits`, `auto`, `full`, and `custom` [shared/approval-mode.ts:1-7]. Each mode maps directly to a provider's native permission model, passing through underlying capability flags while enforcing safety guardrails.

### Core Functions & Rules
* `supportsApprovalMode(driverKind: string | undefined, mode: ApprovalMode): boolean`: Determines whether a specific driver implementation supports an approval mode [shared/approval-mode.ts:22-26]. For example, `custom` is restricted to Codex [shared/approval-mode.ts:23], `edits` is restricted to engines with native edit-acceptance capabilities (`claudeAgent`, `grokAgent`, `antigravityAgent`, `qwenAgent`, `geminiAgent`) [shared/approval-mode.ts:24], and `full` is enabled for native or harness-implemented runtimes [shared/approval-mode.ts:25].
* `approvalModeFor(bot)`: Resolves the effective mode while safely migrating legacy boolean flags (`autoApprove: true` becomes `auto`, never `full`) [shared/approval-mode.ts:87-102].
* `isEmergencyApprovalDowngrade(current, next)`: Restricts runtime mode switching, permitting only fail-closed recovery from elevated modes down to `ask` [shared/approval-mode.ts:107-112].

```mermaid
graph TD
    BotObject["bot Object"] --> CheckMethod["approvalModeFor()"]
    CheckMethod --> ValidateSupport["supportsApprovalMode()"]
    ValidateSupport -->|Validates Driver| ApplyMode["ApprovalMode Result"]

    style BotObject fill:none,stroke:#333,stroke-width:2px
    style CheckMethod fill:none,stroke:#333,stroke-width:2px
    style ValidateSupport fill:none,stroke:#333,stroke-width:2px
    style ApplyMode fill:none,stroke:#333,stroke-width:2px
```
*Sources: `shared/approval-mode.ts:1-112`, `server/approval-mode.test.ts:1-137`*

---

## 2. Server-Side Heuristics & Full Access (`server/auto-approve.ts`)

The harness server processes permission requests emitted by provider adapters. Aside from Full Access, the application does not synthesize permission verdicts for ordinary tool calls unless specific user grants or heuristics apply.

### Heuristic Functions
* `autoVerdict(mode, tool, context)`: Evaluates whether an incoming tool permission request can be automatically approved. If `mode` is `"full"`, it synthesizes an approval chip (`approved <tool> (full access)`) [server/auto-approve.ts:93-112]. Questions (e.g., `AskUserQuestion`, `ask_user`) are strictly excluded and always require human input (`source: "no-grant"`) [server/auto-approve.ts:107-109].
* `deliverFullAccessApproval(...)`: Dispatches an automated allow verdict to the provider adapter, handling transport errors and interrupting stale turns if necessary [server/auto-approve.ts:12-27].
* `delegatedApprovalMode(input)`: Implements Chief of Staff delegation rules. A teammate receives inherited Full access *only if* the sender is a Chief of Staff with Full access, they are distinct bots, and the recipient engine supports Full mode [server/auto-approve.ts:41-60].
* `HELD_NOTE`: Keeps catalog keys explaining why a permission card was held for human review [server/auto-approve.ts:136-137].

```mermaid
graph TD
    Req["Incoming Request"] --> VerdictFunc["autoVerdict()"]
    VerdictFunc --> CheckAsk{"ASKS_A_PERSON"}
    CheckAsk -->|Yes| NoGrant["no-grant"]
    CheckAsk -->|No| CheckMode{"mode === 'full'"}
    CheckMode -->|Yes| FullAcc["full-access"]
    CheckMode -->|No| CheckAllowed{"commandAllowed / toolAllowed"}
    CheckAllowed -->|Yes| Allowlist["command-allowlist / tool-allowlist"]

    style Req fill:none,stroke:#333,stroke-width:2px
    style VerdictFunc fill:none,stroke:#333,stroke-width:2px
    style CheckAsk fill:none,stroke:#333,stroke-width:2px
    style FullAcc fill:none,stroke:#333,stroke-width:2px
```
*Sources: `server/auto-approve.ts:1-137`, `server/auto-approve.test.ts:1-129`*

---

## 3. Safety Floor Gate & Peer Approval

The safety floor gate and peer approval modules provide additional security and collaborative validation layers for tool executions across agent groups.

### Safety Floor & Peer Approval Architecture
* **Safety Floor Gate**: Located in `server/safety-floor-gate.ts`, this subsystem acts as an unconditional baseline constraint that intercepts potentially destructive system modifications or credential exfiltration attempts, regardless of the active approval mode.
* **Peer Approval**: Located in `server/peer-approval.ts`, this subsystem enables multi-agent groups to cross-review tool requests or administrative actions when a Chief of Staff or designated peer delegate reviews operations [server/peer-approval.ts:1-152].

```mermaid
graph TD
    ToolCall["Incoming Tool Call"] --> SafetyGate["safety-floor-gate.ts Check"]
    SafetyGate -->|Violates Floor| BlockRequest["Block and Force Ask"]
    SafetyGate -->|Passes Floor| ApprovalCheck{"Approval Mode / autoVerdict()"}
    ApprovalCheck -->|Full Access| AutoApprove["deliverFullAccessApproval()"]
    ApprovalCheck -->|Restricted Mode| PeerCheck["requestPeerApproval()"]
    PeerCheck -->|Peer Review Required| EmitCard["Emit Option Card for Human / Peer"]

    style ToolCall fill:none,stroke:#333,stroke-width:2px
    style SafetyGate fill:none,stroke:#333,stroke-width:2px
    style ApprovalCheck fill:none,stroke:#333,stroke-width:2px
```
*Sources: `server/safety-floor-gate.ts`, `server/peer-approval.ts:1-152`, `server/auto-approve.ts:12-27`*

---

## 4. UI Components (`ApprovalModeSelector`, `ApprovalCard`, `PendingApproval`)

The frontend renders approval interactions through dedicated UI components designed to capture user intent without cluttering transcript logs.

### Component Roles
* `ApprovalModeSelector`: Renders a dropdown menu allowing users to switch between available approval levels for a bot.
* `ApprovalCard`: Displays what action the bot wants to take, rendering the tool name, raw command or path inside an un-truncated container, and settled status outcomes via `approvalCardOutcome()` [src/components/ApprovalCard.tsx:92-108]. `toolLabel()` maps internal or ACP protocol tool kinds (such as `shell`, `edit`, `read`) to clean verb phrases [src/components/ApprovalCard.tsx:110-141].
* `PendingApprovalPanel`: Intercepts the chat composer during an active approval request. It enforces a review flow, supports accessibility announcements (`spokenApprovalPrompt`), and parses pending state objects via `pendingApprovals()` [src/components/PendingApproval.tsx:47-62].

```mermaid
graph TD
    IncomingMessage["Message kind='options' with card"] --> PendingFilter["pendingApprovals()"]
    PendingFilter --> PanelRender["PendingApprovalPanel (Takes over Composer)"]
    PanelRender --> UserAction{"User Action"}
    UserAction -->|Allow Once| SubmitAllow["POST /api/bots/.../respond"]
    UserAction -->|Always Allow Session| SubmitSession["POST with allowSession=true"]
    UserAction -->|Deny| SubmitDeny["POST behavior: 'reject'"]

    style IncomingMessage fill:none,stroke:#333,stroke-width:2px
    style PanelRender fill:none,stroke:#333,stroke-width:2px
```
*Sources: `src/components/ApprovalCard.tsx:77-141`, `src/components/PendingApproval.tsx:47-62`*

---

## 5. Documentation & Policy Rules (`docs/approval-levels.md`)

As outlined in `docs/approval-levels.md`, approval levels govern provider turns and downstream thread resumption [docs/approval-levels.md:3-5].

### Key Policy Guidelines
1. **No App-Side Allowlist**: OpenMausBot does not maintain local regex classifiers or allowlists for standard tools; prompts reflect the underlying provider's permission surface [docs/approval-levels.md:5-11].
2. **Local Desktop Security Gate**: Elevated modes (`full` and `custom`) can only be enabled within the packaged local desktop application via secure utility process channels (`electron/approval-trusted-mode.cjs`), preventing remote web instances from granting unconstrained computer access [docs/approval-levels.md:52-56].
3. **Delegation Scope**: A Chief of Staff executing delegation passes its Full access grant directly to the delegated thread, while standard teammate bots retain their independent level configurations [docs/approval-levels.md:38-40].

*Sources: `docs/approval-levels.md:1-100`, `scripts/smoke-approval-modes.cjs:1-13`*

---

# Page: Skills, Team Manifests & Backups

# Skills, Team Manifests & Backups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/team-sharing.md](docs/team-sharing.md)
- [docs/verification/team-backups.md](docs/verification/team-backups.md)
- [scripts/migrate-skills-library.ts](scripts/migrate-skills-library.ts)
- [server/bot-wire-privacy.e2e.test.ts](server/bot-wire-privacy.e2e.test.ts)
- [server/drivers/codex-shared-home.test.ts](server/drivers/codex-shared-home.test.ts)
- [server/drivers/codex-shared-home.ts](server/drivers/codex-shared-home.ts)
- [server/host/skills-library.ts](server/host/skills-library.ts)
- [server/imported-skills.test.ts](server/imported-skills.test.ts)
- [server/imported-skills.ts](server/imported-skills.ts)
- [server/native-skills.test.ts](server/native-skills.test.ts)
- [server/routes/bot-messages.test.ts](server/routes/bot-messages.test.ts)
- [server/routes/bot-skills.test.ts](server/routes/bot-skills.test.ts)
- [server/routes/bot-skills.ts](server/routes/bot-skills.ts)
- [server/routes/teams.ts](server/routes/teams.ts)
- [server/schema.ts](server/schema.ts)
- [server/skill-command.test.ts](server/skill-command.test.ts)
- [server/skill-commands.e2e.test.ts](server/skill-commands.e2e.test.ts)
- [server/skill-fetch.test.ts](server/skill-fetch.test.ts)
- [server/skill-fetch.ts](server/skill-fetch.ts)
- [server/skill-folder.test.ts](server/skill-folder.test.ts)
- [server/skill-folder.ts](server/skill-folder.ts)
- [server/skill-learn.test.ts](server/skill-learn.test.ts)
- [server/skill-learn.ts](server/skill-learn.ts)
- [server/skill-library.ts](server/skill-library.ts)
- [server/skill-share.test.ts](server/skill-share.test.ts)
- [server/skill-share.ts](server/skill-share.ts)
- [server/skills-library-api.test.ts](server/skills-library-api.test.ts)
- [server/skills-library-migration.test.ts](server/skills-library-migration.test.ts)
- [server/skills-library-migration.ts](server/skills-library-migration.ts)
- [server/skills-library.test.ts](server/skills-library.test.ts)
- [server/skills.test.ts](server/skills.test.ts)
- [server/skills.ts](server/skills.ts)
- [server/team-backup.test.ts](server/team-backup.test.ts)
- [server/team-backup.ts](server/team-backup.ts)
- [server/team-library.test.ts](server/team-library.test.ts)
- [server/team-library.ts](server/team-library.ts)
- [server/team-manifest.test.ts](server/team-manifest.test.ts)
- [server/team-manifest.ts](server/team-manifest.ts)
- [server/testing/cleanup.ts](server/testing/cleanup.ts)
- [server/testing/setup.ts](server/testing/setup.ts)
- [shared/grok-import.test.ts](shared/grok-import.test.ts)
- [shared/grok-import.ts](shared/grok-import.ts)
- [shared/person-mention.test.ts](shared/person-mention.test.ts)
- [shared/person-mention.ts](shared/person-mention.ts)
- [shared/skill-command.ts](shared/skill-command.ts)
- [shared/skill-md.ts](shared/skill-md.ts)
- [shared/skill-request.ts](shared/skill-request.ts)
- [shared/team-backup.ts](shared/team-backup.ts)
- [shared/written-skill.test.ts](shared/written-skill.test.ts)
- [shared/written-skill.ts](shared/written-skill.ts)
- [src/components/SkillRequestPreview.tsx](src/components/SkillRequestPreview.tsx)
- [src/components/SkillsSection.behavior.test.ts](src/components/SkillsSection.behavior.test.ts)
- [src/components/SkillsSection.test.ts](src/components/SkillsSection.test.ts)
- [src/components/SkillsSection.tsx](src/components/SkillsSection.tsx)
- [src/components/TeamLibraryPanel.tsx](src/components/TeamLibraryPanel.tsx)
- [src/components/bot-settings/SkillsSection.tsx](src/components/bot-settings/SkillsSection.tsx)
- [src/components/bot-settings/WriteCommandCard.test.ts](src/components/bot-settings/WriteCommandCard.test.ts)
- [src/components/bot-settings/WriteCommandCard.tsx](src/components/bot-settings/WriteCommandCard.tsx)
- [src/lib/composer-commands.test.ts](src/lib/composer-commands.test.ts)
- [src/lib/composer-commands.ts](src/lib/composer-commands.ts)
- [src/lib/mentions.test.ts](src/lib/mentions.test.ts)
- [src/lib/mentions.ts](src/lib/mentions.ts)
- [src/lib/team-import.test.ts](src/lib/team-import.test.ts)
- [src/lib/team-import.ts](src/lib/team-import.ts)

</details>



## Purpose and Scope
This page details the technical implementation of OpenMausBot's agent skills framework (`server/skills.ts` [server/skills.ts:1-197](), `server/skill-library.ts` [server/skill-library.ts:1-160](), `server/imported-skills.ts` [server/imported-skills.ts:1-58]()), skill migration and shared library synchronization (`server/skills-library-migration.ts` [server/skills-library-migration.ts:1-142]()), team manifests and remote library catalogs (`server/team-manifest.ts` [server/team-manifest.ts:1-201](), `TeamLibraryPanel.tsx` [src/components/TeamLibraryPanel.tsx:1-155]()), and portable team backups (`server/team-backup.ts` [server/team-backup.ts:1-111](), `shared/team-backup.ts` [shared/team-backup.ts:1-136]()). These subsystems allow agents to learn modular instructions, share teams across instances securely without privilege smuggling, and create durable encrypted or plaintext backups of bot profiles, memory, and conversation histories.

Sources: [server/skills.ts:1-197](), [server/skill-library.ts:1-160](), [server/imported-skills.ts:1-58](), [server/skills-library-migration.ts:1-142](), [server/team-manifest.ts:1-201](), [src/components/TeamLibraryPanel.tsx:1-155](), [server/team-backup.ts:1-111](), [shared/team-backup.ts:1-136]()

---

## Agent Skills Subsystem (`server/skills.ts`, `server/skill-library.ts` & `server/imported-skills.ts`)
OpenMausBot implements a specialized skill specification derived from `agentskills.io`. A skill is stored within a workspace directory under `skills/` containing a `SKILL.md` file with YAML frontmatter (`name` and `description`) and an instruction body [server/skills.ts:108-110]().

### Manifests, Index Budgets, and Prompt Ingestion
- **`skillManifestSchema`**: Validates storage metadata including `sha256`, `enabled`, `source`, `storageRevision`, and `package` stamps using Zod [server/skills.ts:89-113]().
- **Prompt Budgets**: `INDEX_MAX_BYTES` (4,000 bytes) and `INDEX_MAX_SKILLS` (30 skills) govern how many enabled skills are listed directly in the agent's system prompt [server/skills.ts:49-51](). If enabled skills exceed these boundaries, an omission counter and command helper are appended instead [server/skills.test.ts:105-126]().
- **Shared Skill Library (`server/skill-library.ts`)**: Manages a global library index (`readSkillLibraryIndex`) where approved skills can be assigned to multiple bots simultaneously.
- **Imported Skills (`server/imported-skills.ts`)**: Manages skills brought in from other local AI tools (such as Claude Code or Codex) stored under `imported-skills/`, checking integrity file-by-file before exposing them to bot execution contexts [server/imported-skills.ts:1-58]().

### Diagram: Natural Language Space to Code Entity Space (Skill Import & Activation)
Title: "Skill Import and Activation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests skill import via GitHub or agent /learn command"]
    end

    subgraph "Code Entity Space"
        A --> B["installSkill() or stageSkillWrite() in server/skills.ts"]
        B --> C["parseSkillMd() validates frontmatter name and max length"]
        C --> D["scanSkillText() checks base64 payloads, curl-pipe-sh, bidi controls"]
        D --> E["SkillManifestEntry stored with enabled: false in skills.json"]
        E --> F["setSkillEnabled(botId, name, true) updates activation"]
        F --> G["syncSkillLinks() creates symlinks in .claude/skills and .agents/skills"]
        G --> H["skillsSystemPrompt() injects index line into LLM system prompt within INDEX_MAX_BYTES"]
    end
```
Sources: [server/skills.ts:75-133](), [server/skills.test.ts:100-125](), [server/skills-library-migration.ts:53-142]()

### Migration (`server/skills-library-migration.ts`)
`migrateBotSkillsToLibrary()` moves per-bot private skill copies into the global shared library, archiving originals and creating durable assignments [server/skills-library-migration.ts:53-142](). It deduplicates identical copies by `sha256` and enforces review states [server/skills-library-migration.ts:59-105]().

Sources: [server/skills.ts:1-197](), [server/skills.test.ts:1-156](), [server/skill-library.ts:1-160](), [server/skills-library-migration.ts:1-142](), [server/imported-skills.ts:1-58]()

---

## Team Manifests & Remote Catalog (`server/team-manifest.ts` & `TeamLibraryPanel.tsx`)
Multi-agent teams are defined using JSON manifest files (`openmaus.team`, version 2) [server/team-manifest.ts:11-77]() or Markdown playbooks.

### Persona Isolation & Privilege Stripping
When manifests are parsed via `parseTeamManifest()` [server/team-manifest.ts:143-201](), privileged runtime identifiers and capability grants (such as `id`, `threadId`, `approvalMode`, `autoApprove`, `chiefOfStaff`, `modelSelection`) are strictly dropped. Only safe persona attributes (`name`, `title`, `description`, `soul`, `appearance`) survive validation [server/team-manifest.test.ts:176-215]().

### Team Library Catalog UI
`TeamLibraryPanel.tsx` fetches community team templates via `loadCatalog()` from `/api/team-library/catalog`, allowing users to inspect agent rosters, required integrations, and room bulletin structures before invoking imports [src/components/TeamLibraryPanel.tsx:139-155]().

### Diagram: Natural Language Space to Code Entity Space (Team Manifest Import)
Title: "Team Manifest Import and Parsing Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User selects community team template from TeamLibraryPanel.tsx"]
    end

    subgraph "Code Entity Space"
        A --> B["TeamLibraryPanel.tsx triggers teamImportPreview()"]
        B --> C["server/team-manifest.ts parseTeamManifest() validates JSON input"]
        C --> D["manifestSchema Zod validation checks member count and keys"]
        D --> E["importedMemberProfile() strips privileged runtime fields"]
        E --> F["Store creates BotRecords and GroupRecords via batch insertion"]
    end
```
Sources: [server/team-manifest.ts:143-201](), [server/team-manifest.test.ts:176-215](), [src/components/TeamLibraryPanel.tsx:139-155]()

Sources: [server/team-manifest.ts:1-201](), [src/components/TeamLibraryPanel.tsx:1-155]()

---

## Team Backups & Portable State (`server/team-backup.ts` & `shared/team-backup.ts`)
Team backups capture the complete state of a local multi-agent environment (`openmaus.backup`, version 1) up to `MAX_TEAM_BACKUP_BYTES` (50 MB) [shared/team-backup.ts:7-10]().

### Backup Contents, Exclusions & Scrubbing
- **Included (`shared/team-backup.ts`)**: Bot profiles, standing instructions (`soul`), sections, rooms, playbooks, routines, each bot's memory (`MEMORY.md`, topic notes, daily logs), and all conversation tasks and message branches [shared/team-backup.ts:8]().
- **Excluded**: Raw local binary files, images, custom binary avatars, account connections, model selection settings, and live approval tokens [shared/team-backup.ts:9]().
- **Memory Scrubbing (`memoryFor` & `redactSecretsInText`)**: Before writing into the backup package, bot memory files are processed by `redactSecretsInText()` to scrub potential API keys or sensitive credentials [server/team-backup.ts:15-28]().
- **Validation (`backupSchema`)**: Enforces strict schema constraints over message structures, task trees, and room responders using Zod [shared/team-backup.ts:107-136]().

Sources: [server/team-backup.ts:1-111](), [shared/team-backup.ts:1-136](), [server/team-backup.test.ts:1-90]()

---

# Page: Data Engine, Dashboards & Decider

# Data Engine, Dashboards & Decider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/drivers/agents-pages-tools.ts](server/drivers/agents-pages-tools.ts)
- [server/host/turn-call-signals.test.ts](server/host/turn-call-signals.test.ts)
- [server/host/turn-call-signals.ts](server/host/turn-call-signals.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/pages/bundle.ts](server/pages/bundle.ts)
- [server/pages/client.ts](server/pages/client.ts)
- [server/pages/published-pages.test.ts](server/pages/published-pages.test.ts)
- [server/pages/publisher.ts](server/pages/publisher.ts)
- [server/pages/service.ts](server/pages/service.ts)
- [server/pages/store.ts](server/pages/store.ts)
- [server/published-pages.e2e.test.ts](server/published-pages.e2e.test.ts)
- [server/routes/published-pages.ts](server/routes/published-pages.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [server/testing/fake-pages.ts](server/testing/fake-pages.ts)
- [shared/published-page.ts](shared/published-page.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/PublishedPageCard.test.ts](src/components/PublishedPageCard.test.ts)
- [src/components/PublishedPageCard.tsx](src/components/PublishedPageCard.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



### Purpose and Scope
This page covers the technical implementation of OpenMausBot's analytical data subsystem, client-side data dashboards, routing decider logic, sentinel scanning systems, and published web pages. Specifically, it details the DuckDB-backed server data engine (`server/data/`), chart compilation and Vega-Lite schema validation, data RPC routes and agent tool surfaces (`shared/data-surface.ts`), React dashboard components (`src/components/data`), the server decider routing architecture (`server/decider/`), background safety/health scanning (`server/sentinel/`), and published pages infrastructure (`server/pages/`).

---

### DuckDB Data Engine & Architecture
The server data engine provides embedded analytical processing capabilities backed by DuckDB. It allows agents and users to execute structured queries against local datasets, logs, and workspace artifacts. 

The data surface contract is defined across shared modules that specify data sheets and tables available to the UI and models `[src/state/store.tsx:18]`. The engine initializes database connections within the harness server runtime, exposing structured JSON query execution pipelines.

```mermaid
graph TD
  A["Natural Language Query / Agent Tool"] --> B["server/data/ Engine Router"]
  B --> C["DuckDB Query Execution"]
  C --> D["shared/data-surface.ts DataTable Schema"]
  D --> E["src/state/store.tsx State Reducer"]
  
  subgraph "Code Entity Space"
    B
    C
    D
    E
  end

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: DuckDB Data Engine Query Pipeline*

Sources: `src/state/store.tsx:18`, `server/config.ts:26`

---

### Chart Compiler & Vega-Lite Validation
To turn raw analytical query outputs into visual widgets, the data engine incorporates a chart compiler module. This compiler translates relational data and prompt-driven visualization requests into validated Vega-Lite JSON specifications. 

The validation pipeline enforces schema safety, dimension constraints, and type correctness before dispatching chart payloads to the React rendering components. Unsafe or malformed specifications are rejected or sanitized prior to render.

Sources: `src/state/store.tsx:18`, `src/styles.css:1`

---

### Data RPC, Routes & Tools
The harness server exposes dedicated API routes under `server/routes/` and internal RPC handlers to facilitate data retrieval. Agents can invoke data tools to read tables, inspect metrics, and summarize logs. 

Query execution requests pass through validation middleware and are authenticated via internal capability tokens or session credentials, preventing unauthorized table access across workspace boundaries.

```mermaid
graph LR
  A["Client UI or Agent Tool"] --> B["/api/data/* Routes"]
  B --> C["server/data/ RPC Handler"]
  C --> D["DuckDB Execution Context"]
  
  subgraph "Code Entity Space"
    B
    C
    D
  end

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Data RPC and Route Flow*

Sources: `server/index.ts:35-42`, `src/state/store.tsx:18`

---

### Dashboards UI (`src/components/data`)
The React frontend includes dashboard components located in `src/components/data` (and supported by layout primitives in `src/components/Sidebar.tsx` and `src/components/ChatView.tsx`) that render DuckDB query results as interactive tables, charts, and metric cards.

State synchronization is managed via `src/state/store.tsx`, where data sheet definitions (`DATA_ROUTES`, `DataSheet`, `DataTable`) dictate how tables are panned, filtered, and bound to active conversation threads or standalone dashboard views `[src/state/store.tsx:18]`.

Sources: `src/state/store.tsx:18`, `src/components/Sidebar.tsx:41`, `src/components/ChatView.tsx:75`

---

### Decider Routing & Inbox Triage
The decider system (`server/decider/`) handles intelligent task dispatch, OpenRouter provider selection, room-routing decisions, and inbox triage. 

Configured via `deciderConfigSchema` in `server/config.ts`, the decider evaluates incoming prompts, messages, and webhook events against active agent rosters and room contexts to determine optimal turn execution paths `[server/config.ts:26]`.

```mermaid
graph TD
  A["Incoming Message / Webhook Event"] --> B["server/config.ts deciderConfigSchema"]
  B --> C["server/decider/ Engine"]
  C --> D["OpenRouter / Model Selection"]
  C --> E["Room-Routing & Inbox Triage"]
  
  subgraph "Code Entity Space"
    B
    C
    D
    E
  end

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Decider Routing and Triage Architecture*

Sources: `server/config.ts:26`

---

### Sentinel Scanning & Published Pages
The sentinel subsystem runs background integrity and safety scans across workspace files, process logs, and network endpoints. It coordinates with the harness event bus to flag anomalies, monitor resource constraints, and trigger automated recovery routines or security warnings when safety floors or thresholds are breached.

Additionally, the `server/pages/` module provides server-side rendering and static bundling for published workspace artifacts, allowing agents and users to export rich markdown, tables, and charts into standalone shareable pages via `server/routes/published-pages.ts` and `shared/published-page.ts`.

Sources: `server/config.ts:20`, `server/index.ts:50`, `server/routes/published-pages.ts:1-30`, `shared/published-page.ts:1-25`

---

# Page: Provider Drivers

# Provider Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/chatgpt-plan.md](docs/verification/chatgpt-plan.md)
- [docs/verification/claude-account.md](docs/verification/claude-account.md)
- [docs/verification/engines-ui.md](docs/verification/engines-ui.md)
- [docs/verification/evidence/claude-account/confirmation.png](docs/verification/evidence/claude-account/confirmation.png)
- [scripts/verify-claude-account.ts](scripts/verify-claude-account.ts)
- [scripts/verify-engines-ui.ts](scripts/verify-engines-ui.ts)
- [server/contracts.ts](server/contracts.ts)
- [server/drivers/builtIn.ts](server/drivers/builtIn.ts)
- [server/drivers/claude.test.ts](server/drivers/claude.test.ts)
- [server/drivers/claude.ts](server/drivers/claude.ts)
- [server/drivers/codex-mcp-names.test.ts](server/drivers/codex-mcp-names.test.ts)
- [server/drivers/codex-mcp-names.ts](server/drivers/codex-mcp-names.ts)
- [server/drivers/codex.test.ts](server/drivers/codex.test.ts)
- [server/drivers/codex.ts](server/drivers/codex.ts)
- [server/drivers/grok.test.ts](server/drivers/grok.test.ts)
- [server/drivers/grok.ts](server/drivers/grok.ts)
- [server/tested-ai.e2e.test.ts](server/tested-ai.e2e.test.ts)
- [server/testing/fake-claude-cli.ts](server/testing/fake-claude-cli.ts)
- [server/testing/fake-claude-dump.test.ts](server/testing/fake-claude-dump.test.ts)
- [server/testing/fake-codex-app-server.ts](server/testing/fake-codex-app-server.ts)
- [shared/tool-scope-support.ts](shared/tool-scope-support.ts)
- [src/components/EngineLibrary.test.ts](src/components/EngineLibrary.test.ts)
- [src/components/EngineLibrary.tsx](src/components/EngineLibrary.tsx)
- [src/components/ProviderIcons.tsx](src/components/ProviderIcons.tsx)
- [src/components/SidebarBotMenu.tsx](src/components/SidebarBotMenu.tsx)
- [src/components/SidebarBotRead.test.ts](src/components/SidebarBotRead.test.ts)
- [src/components/provider-mark-fade.test.ts](src/components/provider-mark-fade.test.ts)
- [src/components/provider-mark-fade.ts](src/components/provider-mark-fade.ts)

</details>



Provider Drivers serve as the core execution engines in OpenMausBot, implementing the **Driver SPI** (Service Provider Interface) defined in `server/contracts.ts` [server/contracts.ts:1-144](). They enable the harness to interact with diverse LLMs, coding agent CLIs, and cloud APIs through a uniform protocol, handling process management, network streaming, and protocol normalization into standard `RuntimeEvent` streams [server/contracts.ts:18-23]().

The system utilizes two primary interaction patterns:
1. **CLI-Subprocess**: Spawning external agent binaries (such as `claude`, `codex`, or `pi`) and communicating over `stdio` via JSON-RPC or NDJSON [server/drivers/claude.ts:1-10](), [server/drivers/codex.ts:1-8]().
2. **API-Call**: Communicating directly with cloud LLM providers (such as xAI/Grok, OpenAI, or Minimax) via HTTP/SSE, where the harness manages the underlying conversation transcripts [server/drivers/grok.ts:1-5]().

Sources: [server/contracts.ts:1-144](), [server/drivers/claude.ts:1-10](), [server/drivers/codex.ts:1-8](), [server/drivers/grok.ts:1-5]()

## The Driver SPI

All built-in and custom drivers conform to the `ProviderDriver` interface, acting as factories that instantiate `ProviderInstance` and active adapter runtimes [server/contracts.ts:24-144]().

### Driver SPI Core Entities

| Entity | Role | Location |
| :--- | :--- | :--- |
| `ProviderDriver` | Static definition including metadata, configuration decoding, and model catalog descriptors. | [server/contracts.ts:27-36]() |
| `ProviderInstance` | Active provider configuration envelope and capability state wrapper. | [server/contracts.ts:28-29]() |
| `ProviderAdapter` | Runtime interface handling turns, streaming events, and interruptions. | [server/contracts.ts:30-35]() |
| `RuntimeEvent` | Canonical normalized event stream format consumed by the harness and UI. | [server/contracts.ts:18-23]() |

### Driver SPI Architecture Diagram
This diagram bridges natural language configuration intent to the corresponding code entities in the harness server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Claude Coding Agent""]
        B[""User Bot Instance""]
    end

    subgraph "Code Entity Space"
        Config[""InstanceConfig [server/contracts.ts:103-116]""]
        Driver[""ProviderDriver [server/contracts.ts:27]""]
        Instance[""ProviderInstance [server/contracts.ts:28]""]
        Adapter[""ProviderAdapter [server/contracts.ts:30]""]
        
        Config -->|Passed to| Driver
        Driver -->|creates| Instance
        Instance -->|exposes| Adapter
        Adapter -->|sends turns| Process[""Subprocess / HTTP API""]
    end
    
    A --- Driver
    B --- Instance
```
Sources: [server/contracts.ts:24-116]()

## Built-in Drivers Overview

OpenMausBot ships with a comprehensive suite of drivers registered in the static built-in array `BUILT_IN_DRIVERS` [server/drivers/builtIn.ts:30-58](). Each driver wraps a specific agent interface or API standard.

### Claude Driver & Permission Proxy
Spawns the Anthropic `claude` CLI subprocess using stream-json protocol [server/drivers/claude.ts:1-5](). Features per-turn process isolation, `--resume` session tracking, MCP tool injection, environment scrubbing, and a Unix socket permission broker for computer-use tasks [server/drivers/claude.ts:7-13]().
* For details, see [Claude Driver & Permission Proxy](#4.1)

### Codex Driver
Drives the OpenAI Codex agent CLI via its app-server JSON-RPC protocol over `stdio` [server/drivers/codex.ts:10-14](). Manages initialization, thread resume cursors, model catalogs, and server-to-client approval requests [server/drivers/codex.ts:10-16]().
* For details, see [Codex Driver](#4.2)

### ACP Driver Framework & Implementations
Implements the generic **Agent Client Protocol** (JSON-RPC 2.0 over stdio) powering multiple coding agents including Grok, Gemini, Kimi, Droid, Cursor, Qwen, and OpenCode-Go [server/drivers/builtIn.ts:30-58]().
* For details, see [ACP Driver Framework & Implementations](#4.3)

### Pi Driver & MCP Extension
Interfaces with the `pi` coding agent using JSON-RPC `rpc` mode [server/drivers/pi.ts](). Integrates session switching, BYOK models, and the `pi-mcp-extension` bridge for bundle-server packaging.
* For details, see [Pi Driver & MCP Extension](#4.4)

### OpenAI-Compatible & API Drivers
Covers direct API integrations such as `OpenAICompatDriver`, `GrokDriver`, `MinimaxDriver`, and companion chat runtimes [server/drivers/builtIn.ts:20-29](). Manages local injection matrices for routing models to oMLX, Ollama, or LM Studio [server/drivers/grok.ts:1-63]().
* For details, see [OpenAI-Compatible & API Drivers](#4.5)

### Antigravity Driver & Managed Runtime
Manages downstream managed runtimes, automated release channel installation, ACP bridging, process supervision, and robust kill-tree cleanup handling.
* For details, see [Antigravity Driver & Managed Runtime](#4.6)

### Agent-to-Agent Comms & Delegation
Provides MCP tools and delegation queues (`agents-proxy.ts`) enabling peer bots to collaborate, request approvals, and maintain a shared roster under chief-of-staff supervision.
* For details, see [Agent-to-Agent Comms & Delegation](#4.7)

### Model Picker & Engine Setup
Exposes UI components (`ModelPicker.tsx`, `EngineSetup.tsx`) and registry descriptions (`registry.describe()`) to configure local PATH discovery and bot settings dialog models.
* For details, see [Model Picker & Engine Setup](#4.8)

Sources: [server/drivers/builtIn.ts:30-58](), [server/drivers/claude.ts:1-15](), [server/drivers/codex.ts:10-16](), [server/drivers/grok.ts:1-63]()

## Communication Patterns & Protocol Normalization

Drivers translate heterogeneous upstream formats—such as NDJSON CLI streams, JSON-RPC notifications, or OpenAI-compatible SSE chunks—into unified `RuntimeEvent` objects [server/contracts.ts:18-23]().

### Event Normalization Architecture Diagram
This diagram illustrates how diverse provider outputs are normalized into canonical harness events.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1[""Claude NDJSON Stream""]
        P2[""Codex JSON-RPC Stream""]
        P3[""xAI API SSE Stream""]
    end

    subgraph "Code Entity Space"
        Map1[""ClaudeDriver [server/drivers/claude.ts]""]
        Map2[""CodexDriver [server/drivers/codex.ts]""]
        Map3[""GrokDriver [server/drivers/grok.ts]""]
        RE[""RuntimeEvent [server/contracts.ts:18-23]""]
    end

    P1 --> Map1 --> RE
    P2 --> Map2 --> RE
    P3 --> Map3 --> RE
```
Sources: [server/contracts.ts:18-23](), [server/drivers/claude.ts:1-20](), [server/drivers/codex.ts:1-15](), [server/drivers/grok.ts:1-63]()

---

# Page: Claude Driver & Permission Proxy

# Claude Driver & Permission Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/contracts.ts](server/contracts.ts)
- [server/drivers/claude.test.ts](server/drivers/claude.test.ts)
- [server/drivers/claude.ts](server/drivers/claude.ts)
- [server/drivers/codex-mcp-names.test.ts](server/drivers/codex-mcp-names.test.ts)
- [server/drivers/codex-mcp-names.ts](server/drivers/codex-mcp-names.ts)
- [server/drivers/codex.test.ts](server/drivers/codex.test.ts)
- [server/drivers/codex.ts](server/drivers/codex.ts)
- [server/tested-ai.e2e.test.ts](server/tested-ai.e2e.test.ts)
- [server/testing/fake-claude-cli.ts](server/testing/fake-claude-cli.ts)
- [server/testing/fake-claude-dump.test.ts](server/testing/fake-claude-dump.test.ts)
- [server/testing/fake-codex-app-server.ts](server/testing/fake-codex-app-server.ts)

</details>



The Claude Driver and Permission Proxy facilitate the integration of the Claude CLI agent into the OpenMausBot harness (`server/drivers/claude.ts`). This subsystem manages the lifecycle of the `claude` CLI process, handles structured JSON I/O (`stream-json`), injects Model Context Protocol (MCP) servers for tool use, scrubs environment variables, and implements a human-in-the-loop permission system via a Unix socket or named pipe broker.

Sources: [server/drivers/claude.ts:1-25]()

## Claude Driver Implementation

The `ClaudeDriver` class implements the `ProviderDriver` interface [server/drivers/claude.ts:27-37](). It manages the `claude` CLI, treating it as a per-thread process where conversation state is maintained using the `--resume <sessionId>` flag [server/drivers/claude.ts:1-2]().

### Lifecycle, Environment Scrubbing & Session Management
When a turn is sent, the driver spawns the CLI with specific flags to enable automation and tool integration. 
- **Environment Isolation**: The driver prevents leakage of sensitive configuration using `CLAUDE_ACCOUNT_ENV_KEYS` and `stripWorkspaceCredentialEnv` [server/drivers/claude.ts:9-88](). Paths are resolved via `resolveClaudeConfigDir` [server/drivers/claude.ts:90-98]().
- **Session Persistence**: The `resumeCursor` stores the Claude session ID, passing it via `--resume` [server/contracts.ts:123-147]().
- **MCP Injection**: The driver dynamically constructs MCP flags and integrates project MCP servers [server/drivers/claude.ts:16]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTurn["User Turn Input"]
        SessionResume["Session Resume Request"]
    end
    subgraph "CodeEntitySpace"
        ClaudeDriverSend["ClaudeDriver.sendTurn"] --> ClaudeEnv["claudeEnvironment()"]
        ClaudeEnv --> ResolveConfig["resolveClaudeConfigDir()"]
        ClaudeEnv --> ScrubEnv["stripWorkspaceCredentialEnv()"]
    end
    UserTurn --> ClaudeDriverSend
    SessionResume --> ClaudeDriverSend
```
Sources: [server/drivers/claude.ts:1-131](), [server/contracts.ts:123-147]()

### Event Mapping and Stream Processing
The driver parses the CLI's `stdout` (`stream-json` format) and maps native events to canonical `RuntimeEvent` types [server/contracts.ts:1-16]().

| Native Event | RuntimeEvent Type | Description |
| :--- | :--- | :--- |
| `result` | `turn.completed` | Final outcome of the turn, including token usage and cost accounting. |
| `text_delta` | `content.delta` | Incremental assistant text for streaming UI. |
| `tool_use` | `item.started` | Indicates the agent has invoked a tool. |
| `error` | `runtime.error` | Captures CLI or API level failures (`claudeResultError`) [server/drivers/claude.ts:100-107](). |

Sources: [server/drivers/claude.ts:100-131](), [server/contracts.ts:1-16]()

## Permission Proxy & Broker

The permission system prevents the agent from stalling on restricted actions by providing a human-in-the-loop interface. It consists of a permission broker running in the harness and a proxy spawned by the Claude CLI.

### Data Flow: Permission Request
1. The `claude` CLI invokes a tool requiring approval through the permission proxy MCP server [server/drivers/claude.ts:13-62]().
2. The proxy forwards the request over a Unix socket or named pipe created by `createPermissionBroker` [server/drivers/claude.test.ts:20-31]().
3. The broker emits an interaction event to the harness event bus.
4. The user responds via the UI, which resolves the broker request [server/drivers/claude.test.ts:47-72]().
5. The broker sends the answer back through the socket to the proxy, which returns the result to Claude as MCP tool output.

### Entity Relationship: Permission Flow
This diagram bridges the code entities involved in the permission lifecycle.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserApproval["User Interaction Approval Card"]
    end
    subgraph "CodeEntitySpace"
        SpawnCli["spawnCli()"] -->|"MCP Tool Call"| PermProxy["PermissionProxy"]
        PermProxy -->|"Unix Socket / Named Pipe"| CreateBroker["createPermissionBroker()"]
        CreateBroker -->|"onAsk Callback"| ClaudeAdapter["ClaudeAdapter"]
        UserApproval -->|"respondToRequest"| CreateBroker
    end
```
Sources: [server/drivers/claude.ts:13-62](), [server/drivers/claude.test.ts:20-72]()

## Steering, Queues & Delta Context

A message steered into a running Claude turn is folded in only before a model call that has not started yet. Words that land during the turn's last call are queued and run as the CLI's next native turn in the same process [server/drivers/claude.ts:1-2](). 

Sources: [server/drivers/claude.ts:1-2]()

## Key Functions and Classes

| Symbol | Location | Role |
| :--- | :--- | :--- |
| `ClaudeDriver` | [server/drivers/claude.ts:1-37]() | Entry point for the harness to instantiate and configure Claude agents. |
| `resolveClaudeConfigDir` | [server/drivers/claude.ts:90-98]() | Resolves the absolute path for Claude configuration directories. |
| `claudeResultError` | [server/drivers/claude.ts:100-107]() | Formats error frames and failure text from CLI outputs. |
| `claudeEnvironment` | [server/drivers/claude.ts:111-121]() | Prepares the isolated process environment for the Claude CLI. |
| `createPermissionBroker` | [server/drivers/claude.test.ts:20-20]() | Creates the Unix socket or named pipe server for HITL communication. |

Sources: [server/drivers/claude.ts:1-121](), [server/drivers/claude.test.ts:20-20]()

---

# Page: Codex Driver

# Codex Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/contracts.ts](server/contracts.ts)
- [server/drivers/chatgpt-plan-auth.test.ts](server/drivers/chatgpt-plan-auth.test.ts)
- [server/drivers/chatgpt-plan-auth.ts](server/drivers/chatgpt-plan-auth.ts)
- [server/drivers/claude.test.ts](server/drivers/claude.test.ts)
- [server/drivers/claude.ts](server/drivers/claude.ts)
- [server/drivers/codex-app-approval.ts](server/drivers/codex-app-approval.ts)
- [server/drivers/codex-errors.ts](server/drivers/codex-errors.ts)
- [server/drivers/codex-mcp-names.test.ts](server/drivers/codex-mcp-names.test.ts)
- [server/drivers/codex-mcp-names.ts](server/drivers/codex-mcp-names.ts)
- [server/drivers/codex.test.ts](server/drivers/codex.test.ts)
- [server/drivers/codex.ts](server/drivers/codex.ts)
- [server/limit-resets.test.ts](server/limit-resets.test.ts)
- [server/limit-resets.ts](server/limit-resets.ts)
- [server/plan-usage.test.ts](server/plan-usage.test.ts)
- [server/plan-usage.ts](server/plan-usage.ts)
- [server/tested-ai.e2e.test.ts](server/tested-ai.e2e.test.ts)
- [server/testing/fake-claude-cli.ts](server/testing/fake-claude-cli.ts)
- [server/testing/fake-claude-dump.test.ts](server/testing/fake-claude-dump.test.ts)
- [server/testing/fake-codex-app-server.ts](server/testing/fake-codex-app-server.ts)
- [shared/limit-reset.ts](shared/limit-reset.ts)
- [src/components/EngineUsage.tsx](src/components/EngineUsage.tsx)
- [src/components/PlanUsage.test.ts](src/components/PlanUsage.test.ts)
- [src/components/PlanUsage.tsx](src/components/PlanUsage.tsx)
- [src/components/limit-resets.test.ts](src/components/limit-resets.test.ts)
- [src/lib/limit-resets.ts](src/lib/limit-resets.ts)
- [src/lib/plan-spend.test.ts](src/lib/plan-spend.test.ts)
- [src/lib/plan-spend.ts](src/lib/plan-spend.ts)

</details>



The Codex driver integrates the OpenAI Codex CLI, a headless agentic interface that communicates via JSON-RPC over `stdio` (`app-server`) [server/drivers/codex.ts:10-11](). Unlike the Claude driver which uses a Unix socket for permission brokering, the Codex driver handles approval requests in-process, mapping JSON-RPC server-to-client requests directly to the OpenMausBot `request.opened` protocol and managing ChatGPT plan authentication [server/drivers/codex.ts:1-25]().

Sources: [server/drivers/codex.ts:1-25]()

## Implementation Overview

The driver implements the `ProviderDriver` and `ProviderInstance` interfaces defined in harness contracts [server/contracts.ts:26-44](). It spawns the `codex` CLI as a subprocess using the `app-server` command, establishing a newline-delimited JSON-RPC channel [server/drivers/codex.ts:10-11]().

### Configuration & Key Lifecycle Methods
*   **`decodeConfig`**: Parses raw configuration input supporting `fullAuto`, `authMode: "chatgpt-plan"`, and `managed` endpoints [server/drivers/codex.ts:86-98]().
*   **`create`**: Initializes the instance, scrubs workspace credential environment variables, and configures provider launch parameters [server/drivers/codex.ts:18-20]().
*   **`sendTurn`**: Executes the JSON-RPC handshake (`initialize`, `thread/resume` or `thread/start`, and `turn/start`) and streams turn output [server/drivers/codex.ts:10-11]().
*   **`interruptTurn`**: Terminates the active process tree using process management utilities [server/procs.ts:26-26]().
*   **`respondToRequest`**: Resolves pending human-in-the-loop prompts or permission requests [server/drivers/codex.ts:58-65]().

### System Mapping: Natural Language to Code Entities
The following diagram maps high-level agent behaviors to internal functions and protocol events within the Codex driver implementation.

**Diagram: Codex Driver Event Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""Help me refactor this module""]
        AgentAction[""Agent wants to execute shell command""]
        AgentQuestion[""Agent asks user a clarification question""]
        AgentDone[""Task execution completed successfully""]
    end

    subgraph "Code Entity Space (server/drivers/codex.ts)"
        SendTurn["CodexDriver.sendTurn"]
        ReqOpened["request.opened"]
        ReqResolved["respondToRequest"]
        TurnComp["turn.completed"]
        HandleReq["handleServerRequest"]
        Settle["settle"]
    end

    UserPrompt --> SendTurn
    AgentAction --> HandleReq
    HandleReq --> ReqOpened
    ReqResolved --> HandleReq
    AgentQuestion --> HandleReq
    AgentDone --> Settle
    Settle --> TurnComp
```
Sources: [server/drivers/codex.ts:10-65](), [server/contracts.ts:26-44]()

## Protocol & Threading

The driver maintains conversation state through `resumeCursor`, which maps directly to the Codex thread identifier [server/drivers/codex.ts:10-11]().

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Protocol** | JSON-RPC 2.0 over `stdio` (NDJSON frames) | [server/drivers/codex.ts:10-11]() |
| **Thread Start** | `thread/start` with model selection and provider params | [server/drivers/codex.ts:37-44]() |
| **Thread Resume** | `thread/resume` using `resumeCursor` as `threadId` | [server/drivers/codex.ts:10-11]() |
| **Process Control** | `spawnCli` with detached process group management | [server/procs.ts:26-26]() |

Sources: [server/drivers/codex.ts:10-44](), [server/procs.ts:26-26]()

### Data Flow: JSON-RPC Translation
The Codex CLI acts as a JSON-RPC server while sending inbound requests to the driver for user permissions and input prompts.

**Diagram: JSON-RPC Data Flow**
```mermaid
sequenceDiagram
    participant H as Harness (CodexDriver)
    participant C as Codex CLI (app-server)
    
    Note over H,C: "turn.started"
    H->>C: {"method": "thread/resume", "params": {"threadId": "..."}}
    
    C->>H: {"method": "item/tool/requestUserInput", "id": 101, "params": {...}}
    Note right of H: "Maps to request.opened"
    H-->>H: respondToRequest
    H->>C: {"jsonrpc": "2.0", "id": 101, "result": {"answers": {...}}}
    
    C->>H: {"method": "turn/completed", "params": {"turn": {"status": "completed"}}}
    Note right of H: "Maps to turn.completed"
    H-->>H: settle
```
Sources: [server/drivers/codex.ts:10-65]()

## ChatGPT Plan Auth & Approvals

The driver supports `chatgpt-plan` authentication via `ChatGptPlanAuthController`, bridging token-sharing Responses architecture [server/drivers/codex.ts:23-24](). When configured with `chatgpt-plan`, the driver injects specialized CLI arguments (`chatgptPlanCodexArgs`) to route completion requests through OpenAI's plan endpoints without utilizing direct API keys [server/drivers/codex.ts:23-25]().

Approval behavior is governed by `effectiveApprovalPolicy` and `fullAuto` flags [server/drivers/codex.ts:68-80](). If `fullAuto` is enabled in `CodexConfig`, non-question requests are automatically approved [server/drivers/codex.ts:78-84]().

Sources: [server/drivers/codex.ts:23-25](), [server/drivers/codex.ts:68-84]()

## Model Discovery & Catalog

Model definitions and catalog loading are handled by `codex-catalog.ts` [server/drivers/codex.ts:45-45]().

*   **Static Fallback**: Exposes default cloud models via `STATIC_CODEX_MODELS` [server/drivers/codex.ts:45-45]().
*   **Live Discovery**: `readCodexModelCatalog` spawns an ephemeral `app-server` process to query the `model/list` JSON-RPC method [server/drivers/codex.ts:45-45]().
*   **Model Selection**: Decodes variant specifications via `decodeCodexSelection` [server/drivers/codex.ts:45-45]().

Sources: [server/drivers/codex.ts:45-45]()

### System Mapping: Model & Configuration Flow
The following diagram connects configuration selectors and catalog queries to their corresponding implementation routines.

**Diagram: Model and Configuration Selection Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        PlanSelection[""Select ChatGPT Plan Mode""]
        ModelPicker[""Pick Codex Model""]
        CatalogQuery[""Query Model Catalog""]
    end

    subgraph "Code Entity Space (server/drivers/codex.ts & codex-catalog.ts)"
        DecodeConfig["decodeConfig"]
        PlanAuth["ChatGptPlanAuthController"]
        PlanArgs["chatgptPlanCodexArgs"]
        ReadCatalog["readCodexModelCatalog"]
        DecodeSelection["decodeCodexSelection"]
    end

    PlanSelection --> DecodeConfig
    DecodeConfig --> PlanAuth
    PlanAuth --> PlanArgs
    ModelPicker --> DecodeSelection
    CatalogQuery --> ReadCatalog
```
Sources: [server/drivers/codex.ts:23-25](), [server/drivers/codex.ts:45-45](), [server/drivers/codex.ts:86-98]()

## Fake Codex App-Server Test Harness

Driver integration tests execute against a specialized test fixture (`server/testing/fake-codex-app-server.ts`) [server/drivers/codex.test.ts:38-38](). The mock harness simulates diverse JSON-RPC app-server modes to verify protocol compliance, handshake sequencing, error recovery, and prompt elicitation [server/testing/fake-codex-app-server.ts:4-9]().

Sources: [server/drivers/codex.test.ts:38-38](), [server/testing/fake-codex-app-server.ts:4-9]()

---

# Page: ACP Driver Framework & Implementations

# ACP Driver Framework & Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/issue-1688-design.md](docs/design/issue-1688-design.md)
- [docs/opencode-go.md](docs/opencode-go.md)
- [docs/requirements/issue-1688-requirements.md](docs/requirements/issue-1688-requirements.md)
- [server/cloud-guest-shell.e2e.test.ts](server/cloud-guest-shell.e2e.test.ts)
- [server/drivers/acp/acp.test.ts](server/drivers/acp/acp.test.ts)
- [server/drivers/acp/approval-matrix.test.ts](server/drivers/acp/approval-matrix.test.ts)
- [server/drivers/acp/core.ts](server/drivers/acp/core.ts)
- [server/drivers/acp/droid.ts](server/drivers/acp/droid.ts)
- [server/drivers/acp/grok.ts](server/drivers/acp/grok.ts)
- [server/drivers/acp/kimi.ts](server/drivers/acp/kimi.ts)
- [server/drivers/acp/opencode-go.test.ts](server/drivers/acp/opencode-go.test.ts)
- [server/drivers/acp/opencode-go.ts](server/drivers/acp/opencode-go.ts)
- [server/drivers/acp/opencode-model-refresh.ts](server/drivers/acp/opencode-model-refresh.ts)
- [server/drivers/acp/opencode-refresh.test.ts](server/drivers/acp/opencode-refresh.test.ts)
- [server/drivers/acp/opencode-typed-model.ts](server/drivers/acp/opencode-typed-model.ts)
- [server/drivers/acp/qwen-approvals.test.ts](server/drivers/acp/qwen-approvals.test.ts)
- [server/drivers/claude-catalog.test.ts](server/drivers/claude-catalog.test.ts)
- [server/drivers/local-inject-matrix.test.ts](server/drivers/local-inject-matrix.test.ts)
- [server/drivers/local-inject.test.ts](server/drivers/local-inject.test.ts)
- [server/drivers/local-inject.ts](server/drivers/local-inject.ts)
- [server/host/limit-takeover.test.ts](server/host/limit-takeover.test.ts)
- [server/host/limit-takeover.ts](server/host/limit-takeover.ts)
- [server/limit-failover.ts](server/limit-failover.ts)
- [server/model-context-window.test.ts](server/model-context-window.test.ts)
- [server/model-context-window.ts](server/model-context-window.ts)
- [server/opencode-provider-keys.e2e.test.ts](server/opencode-provider-keys.e2e.test.ts)
- [server/testing/fake-acp-cli.ts](server/testing/fake-acp-cli.ts)
- [shared/opencode-model-id.ts](shared/opencode-model-id.ts)
- [src/lib/model-choices.test.ts](src/lib/model-choices.test.ts)
- [src/lib/model-choices.ts](src/lib/model-choices.ts)

</details>



## Purpose and Scope

This page documents the Agent Client Protocol (ACP) driver framework in OpenMausBot (`server/drivers/acp/core.ts`) [server/drivers/acp/core.ts:1-6](). It details the JSON-RPC 2.0-over-stdio runtime implementation (`createAcpDriver`), harness support shims (Grok, Gemini, Kimi, Droid, Cursor, Qwen, and OpenCode-Go), local injection routing (`server/drivers/local-inject.ts`), quiet status monitoring, and the cross-harness approval matrix.

---

## ACP Core Framework & Runtime

The ACP driver architecture decouples protocol execution mechanics from per-CLI harness behaviors [server/drivers/acp/core.ts:1-5](). The core runtime manages subprocess lifecycles, IPC message framing, history replay suppression, error classification, and idle watchdogs.

### Handshake and Session Lifecycle

ACP communication operates via JSON-RPC 2.0 over stdio across five distinct phases:
1. **Initialize**: The client sends `initialize` to negotiate capabilities like `loadSession` and `mcpCapabilities` [server/drivers/acp/core.ts:8-16]().
2. **Authenticate**: The driver validates authentication state or invokes a device authorization controller (`DeviceAuthController`) [server/drivers/acp/core.ts:15-16]().
3. **Session Creation/Load**: A new session is initialized via `session/new`, or history is restored via `session/load` [server/drivers/acp/core.ts:3-5](). During `session/load`, replayed messages are emitted as ordinary `session/update` notifications; the runtime drops any updates carrying `_meta.isReplay` to prevent duplicate UI rendering [server/drivers/acp/core.ts:3-5]().
4. **Configuration & Parameters**: Model selection, reasoning effort levels, and tool scopes are applied via CLI-specific config operations [server/drivers/acp/core.ts:27-28]().
5. **Prompt Execution**: User turns are sent through `session/prompt`, where completion is determined by `stopReason` and token usage metrics rather than an explicit turn-completed event [server/drivers/acp/core.ts:2-3]().

**Diagram: Natural Language Space to Code Entity Space (Turn & Session Lifecycle)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSubmit["User sends text prompt"]
        ModelThink["Model streams reasoning/content"]
        ToolAsk["Agent requests tool permission"]
        SessionResume["Restoring historical thread"]
    end

    subgraph "Code Entity Space (server/drivers/acp/core.ts)"
        SendTurnMethod["sendTurn()"]
        PromptRpc["session/prompt"]
        UpdateEvent["session/update"]
        ReqPerm["session/request_permission"]
        LoadRpc["session/load"]

        SendTurnMethod -->|invokes| PromptRpc
        PromptRpc -->|emits| UpdateEvent
        UpdateEvent -->|triggers| ReqPerm
    end

    UserSubmit -.-> SendTurnMethod
    ModelThink -.-> UpdateEvent
    ToolAsk -.-> ReqPerm
    SessionResume -.-> LoadRpc
```
Sources: [server/drivers/acp/core.ts:2-5](), [server/drivers/acp/core.ts:8-16]()

---

## ACP Harness Implementations & Shims

OpenMausBot provides specialized `AcpSupport` configurations for multiple agentic CLIs. Each support module defines binary defaults, authentication paths, and model catalogs.

| Harness | Support Module | Default Binary | Authentication Strategy |
| :--- | :--- | :--- | :--- |
| **Grok** | `server/drivers/acp/grok.ts` | `grok` | Subscription-bound token in `~/.grok/auth.json` [server/drivers/acp/grok.ts:1-36]() |
| **Gemini** | `server/drivers/acp/gemini.ts` | `gemini` | `GEMINI_API_KEY` or `oauth_creds.json` |
| **Kimi** | `server/drivers/acp/kimi.ts` | `kimi` | Credentials in `~/.kimi-code/credentials/` [server/drivers/acp/kimi.ts:1-58]() |
| **Droid** | `server/drivers/acp/droid.ts` | `droid` | Factory AI auth (`~/.factory/auth.v2.file`) |
| **Cursor** | `server/drivers/acp/cursor.ts` | `cursor-agent` | `cursor-agent login` flow |
| **Qwen** | `server/drivers/acp/qwen.ts` | `qwen` | Qwen Code subscription credentials |
| **OpenCode-Go** | `server/drivers/acp/opencode-go.ts` | `opencode` | Dynamic discovery via `models --verbose` [server/drivers/acp/opencode-go.ts:35-124]() |

Sources: [server/drivers/acp/grok.ts:1-36](), [server/drivers/acp/kimi.ts:1-58](), [server/drivers/acp/opencode-go.ts:35-124]()

---

## Local-Inject Architecture & Routing

ACP drivers support connection to local inference backends (Ollama, oMLX, EXO, LM Studio, Unsloth) via `server/drivers/local-inject.ts` [server/drivers/local-inject.ts:1-27]().

* **Inject ID Encoding**: Local model selections are encoded as `host::model` (e.g., `omlx::GLM-5.2-fp8`) to differentiate them from official cloud model slugs [server/drivers/local-inject.ts:36-41]() [server/drivers/local-inject.test.ts:77-82]().
* **Configuration Patching**: Harnesses like Grok dynamically rewrite configuration files (e.g., `config.toml`) via `ensureGrokInjectSlug()` to map local loopback endpoints and inject host API keys [server/drivers/acp/grok.ts:150-181]() [server/drivers/local-inject.test.ts:111-122]().
* **Subscription Bypass**: When an active inject ID is present, subscription authorization checks are bypassed via `skipSubscriptionAuthForLocalInject()` [server/drivers/acp/core.ts:30-32]().

**Diagram: Natural Language Space to Code Entity Space (Local Inject Routing)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PickLocalModel["User selects a local model"]
        RouteLocalTraffic["Route prompts to local loopback"]
    end

    subgraph "Code Entity Space (server/drivers/local-inject.ts & core.ts)"
        EncodeId["encodeInjectId()"]
        DecodeId["decodeInjectId()"]
        SkipAuth["skipSubscriptionAuthForLocalInject()"]
        MergeInject["mergeLocalInject()"]

        EncodeId -->|generates| DecodeId
        DecodeId -->|validates| SkipAuth
        SkipAuth -->|applies| MergeInject
    end

    PickLocalModel -.-> EncodeId
    RouteLocalTraffic -.-> MergeInject
```
Sources: [server/drivers/acp/core.ts:30-32](), [server/drivers/local-inject.ts:1-27](), [server/drivers/acp/grok.ts:150-181](), [server/drivers/local-inject.test.ts:77-82]()

---

## Approval Matrix & Safety Floor

Permission requests issued by child processes via `session/request_permission` are intercepted and normalized by the harness framework [server/drivers/acp/core.ts:9-13](). 

* **Fail-Closed Enforcement**: Permission prompts are evaluated strictly against agent-provided options. An action is approved only if an explicit `allow`-kind option is present; option sequencing is never used as a security contract [server/drivers/acp/core.ts:4-5]().
* **Approval Modes**: The cross-driver approval matrix maps autonomy parameters (`--yolo`, approval modes) across `full`, `auto`, and `ask` operational levels to ensure consistent enforcement regardless of whether a CLI natively supports autonomous flags [server/drivers/acp/approval-matrix.test.ts:30-111]().

Sources: [server/drivers/acp/core.ts:4-13](), [server/drivers/acp/approval-matrix.test.ts:30-111]()

---

# Page: Pi Driver & MCP Extension

# Pi Driver & MCP Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cursor.md](docs/cursor.md)
- [scripts/testing/host-e2e.ts](scripts/testing/host-e2e.ts)
- [server/drivers/acp/cursor.test.ts](server/drivers/acp/cursor.test.ts)
- [server/drivers/acp/cursor.ts](server/drivers/acp/cursor.ts)
- [server/drivers/acp/hermes.test.ts](server/drivers/acp/hermes.test.ts)
- [server/drivers/acp/hermes.ts](server/drivers/acp/hermes.ts)
- [server/drivers/acp/opencode-release.ts](server/drivers/acp/opencode-release.ts)
- [server/drivers/pi-lifecycle.test.ts](server/drivers/pi-lifecycle.test.ts)
- [server/drivers/pi-mcp-extension.test.ts](server/drivers/pi-mcp-extension.test.ts)
- [server/drivers/pi-mcp-extension.ts](server/drivers/pi-mcp-extension.ts)
- [server/drivers/pi-rpc.ts](server/drivers/pi-rpc.ts)
- [server/drivers/pi-usage.ts](server/drivers/pi-usage.ts)
- [server/drivers/pi.test.ts](server/drivers/pi.test.ts)
- [server/drivers/pi.ts](server/drivers/pi.ts)
- [server/env-path.mac-runtimes.test.ts](server/env-path.mac-runtimes.test.ts)
- [server/env-path.test.ts](server/env-path.test.ts)
- [server/env-path.ts](server/env-path.ts)
- [server/portable-hermes.e2e.test.ts](server/portable-hermes.e2e.test.ts)
- [server/portable-hermes.ts](server/portable-hermes.ts)
- [server/testing/fake-pi-cli.ts](server/testing/fake-pi-cli.ts)
- [server/testing/fake-pi-lifecycle.mjs](server/testing/fake-pi-lifecycle.mjs)

</details>



The **Pi Driver** [server/drivers/pi.ts]() implements native support for the `pi` coding agent (`@earendil-works/pi-coding-agent`). Unlike drivers utilizing the Agent Client Protocol (ACP), `pi` exposes a JSON-RPC interface over stdio (`--mode rpc --no-session`) [server/drivers/pi.ts:3-5](). This driver manages the lifecycle of the `pi` CLI process, handles session continuity via resume cursors, supports Bring-Your-Own-Key (BYOK) model configurations, and bridges Model Context Protocol (MCP) servers using a specialized extension script.

Sources: [server/drivers/pi.ts:1-5]()

---

## Pi Driver Implementation

The `PiDriver` object translates OpenMausBot `SendTurnInput` commands into `pi` RPC commands and normalizes incoming `pi` events into canonical `RuntimeEvent` streams.

### Process Management & Protocol
*   **CLI Invocation**: The driver spawns the `pi` binary with `--mode rpc --no-session` [server/drivers/pi.ts:53-54](). Path resolution relies on `augmentedPath()` from `server/env-path.ts` to locate binaries despite restricted GUI environment paths [server/env-path.ts:106-123]().
*   **Protocol Framing & Chunking**: Communication operates via newline-delimited JSON-RPC 2.0 frames over stdio. Large payloads are reassembled via `PiRpcChunks` and `decodePiFrame` [server/drivers/pi.ts:52](). The `piLineReader` handles line-by-line parsing, dropping oversized lines [server/drivers/pi.test.ts:138-147]().
*   **Session Continuity**: Conversation continuity is managed using a `sessionFile` strategy [server/drivers/pi.ts:5](). The initial turn sends a `new_session` command, and subsequent turns on the same thread send `switch_session` with the persisted `sessionFile` path stored in the thread's `resumeCursor`.

### Model Management & BYOK
`pi` functions as a Bring-Your-Own-Key (BYOK) engine where authentication tokens reside externally in `~/.pi/agent/auth.json` [server/drivers/pi.ts:4-5]().
*   **Model Discovery**: Available models are queried via `get_available_models` [server/drivers/pi.ts:98-99](). The `parsePiCatalog` helper converts stdout responses into a `ModelCatalog` where every entry is flagged as `custom` [server/drivers/pi.ts:104-117]().
*   **Local Host Injection**: Local inference targets are supported by upserting local configurations via `mergeLocalInject` so that `pi` can route requests to local endpoints [server/drivers/pi.ts:160-166](). The `preferPiInjectRows` function ensures that injected models are prioritized in the catalog [server/drivers/pi.ts:140-158]().
*   **Thinking Level Mapping**: Harness `EffortLevel` settings are converted using `piThinkingLevel`, mapping `"none"` to `"off"` and passing through other rungs directly [server/drivers/pi.ts:87-89]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Prompt Input"]
        PiAgentRuntime["pi Coding Agent Process"]
        ToolExecution["Tool Actions"]
    end

    subgraph "Code Entity Space (server/drivers/pi.ts)"
        SendTurnFn["sendTurn()"]
        ParseCatalog["parsePiCatalog()"]
        BuildMcp["buildMcpServers()"]
        PiDriverObj["PiDriver"]
        AugmentedPath["augmentedPath()"]
    end

    UserRequest --> SendTurnFn
    SendTurnFn -- "JSON-RPC prompt" --> PiAgentRuntime
    PiAgentRuntime -- "get_available_models" --> ParseCatalog
    SendTurnFn -- "OMB_MCP_CONFIG" --> BuildMcp
    BuildMcp --> PiAgentRuntime
    PiAgentRuntime --> ToolExecution
    SendTurnFn -- "CLI path resolution" --> AugmentedPath
```
Sources: [server/drivers/pi.ts:1-169](), [server/drivers/pi.test.ts:32-76](), [server/env-path.ts:106-123](), [server/drivers/pi.test.ts:138-147]()

---

## Pi MCP Extension & Bridge

Because the `pi` core engine does not bundle a native MCP client, OpenMausBot supplies `server/drivers/pi-mcp-extension.ts` [server/drivers/pi-mcp-extension.ts:1-3](). This extension is injected into the per-turn `pi` process using the `-e` CLI flag.

### StdioMcp Client
The extension contains a standalone `StdioMcp` class implementing a minimal newline-delimited JSON-RPC 2.0 client [server/drivers/pi-mcp-extension.ts:91-116]().
*   **Server Initialization**: It spawns configured MCP backends (such as computer proxies or agent proxies) and executes initialization routines [server/drivers/pi-mcp-extension.ts:100-116]().
*   **Schema Transformation (`toTypebox`)**: Because `pi` requires TypeBox parameter validation schemas, the extension includes a recursive converter transforming standard JSON Schemas into TypeBox structures, supporting `anyOf`, `enum`, `const`, and nullable types [server/drivers/pi-mcp-extension.ts:600-699]().
*   **Output Bounds**: Tool responses are truncated at 50KB or 2,000 lines to protect context windows [server/drivers/pi-mcp-extension.ts:87-88]().

### Integration Mounting
The driver's `buildMcpServers` function constructs the server configuration dictionary passed to the extension [server/drivers/pi.ts:49]():
*   **Computer Tools**: Mounts `computer-proxy` instances, attaching access scopes when controlling host desktops [server/drivers/pi-mcp-extension.ts:18-20]().
*   **Agent & Utilities**: Mounts auxiliary proxies including agents and tools.

```mermaid
sequenceDiagram
    participant PiProc as pi Agent Process
    participant Ext as pi-mcp-extension.ts
    participant StdioClient as StdioMcp
    participant ProxyServer as computer-proxy / agents-proxy

    PiProc->>Ext: execute(toolName, params)
    Ext->>StdioClient: call("tools/call", {name, arguments})
    StdioClient->>ProxyServer: write(JSON-RPC frame)
    ProxyServer-->>StdioClient: {"result": {"content": [...]}}
    StdioClient-->>Ext: resolve(result)
    Ext->>Ext: truncateToolText()
    Ext-->>PiProc: PiToolContent[]
```
Sources: [server/drivers/pi-mcp-extension.ts:1-178](), [server/drivers/pi-mcp-extension.ts:600-699](), [server/drivers/pi.ts:49]()

---

## Bundle-Server Packaging & Environment Paths

Packaging the OpenMausBot harness requires careful handling of dependencies and scripts to ensure execution in packaged environments where `node_modules` is excluded.

*   **Special Treatment for Extension**: `pi-mcp-extension.ts` is **never bundled** by esbuild. It is copied verbatim to `dist-server/drivers/pi-mcp-extension.ts` so that the external `pi` binary (using its own `jiti` loader) can resolve `@earendil-works/pi-coding-agent` and TypeBox packages directly from its own installation.
*   **Environment Path Resolution**: `server/env-path.ts` handles path augmentation (`augmentedPath()`) to locate CLI binaries across macOS, Windows, and Linux environments when spawned from packaged applications [server/env-path.ts:106-123](). This includes scanning known directories like `~/.nvm/versions/node/*/bin` and `/opt/homebrew/bin` [server/env-path.ts:9-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReleaseEngineer["Release Packaging Pipeline"]
        PackagedApp["Packaged Desktop App"]
    end

    subgraph "Code Entity Space (server/env-path.ts)"
        AugmentedPath["augmentedPath()"]
        KnownDirs["knownDirs()"]
        NvmBinDirs["nvmBinDirs()"]
        WindowsKnownDirs["windowsKnownDirs()"]
        EnvResolution["Environment Resolution"]
    end

    ReleaseEngineer --> AugmentedPath
    AugmentedPath --> KnownDirs
    KnownDirs --> NvmBinDirs
    KnownDirs --> WindowsKnownDirs
    AugmentedPath --> EnvResolution
    EnvResolution --> PackagedApp
```
Sources: [server/env-path.ts:9-50](), [server/env-path.ts:106-123]()

---

## Technical Details

| Feature | Implementation Detail |
| :--- | :--- |
| **Driver Kind** | `piAgent` [server/drivers/pi.ts:53]() |
| **CLI Arguments** | `--mode rpc --no-session` [server/drivers/pi.ts:54]() |
| **Thinking Level Mapping** | `"none"` $\rightarrow$ `"off"`, other rungs map directly [server/drivers/pi.ts:87-89]() |
| **Session Persistence** | `sessionFile` stored inside thread `resumeCursor` [server/drivers/pi.ts:5]() |
| **MCP Configuration** | Injected via `OMB_MCP_CONFIG` environment variable [server/testing/fake-pi-cli.ts:34]() |
| **Tool Name Constraints** | Max length 64 characters with collision suffixing [server/drivers/pi-mcp-extension.ts:89]() |
| **Packaging Rule** | Copied verbatim (not bundled) for runtime `jiti` loading |

Sources:
* [server/drivers/pi.ts:1-169]()
* [server/drivers/pi-mcp-extension.ts:1-178]()
* [server/env-path.ts:106-123]()
* [server/testing/fake-pi-cli.ts:34]()

---

# Page: OpenAI-Compatible & API Drivers

# OpenAI-Compatible & API Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/openai-tools.md](docs/verification/openai-tools.md)
- [docs/verification/peer-approvals.md](docs/verification/peer-approvals.md)
- [server/auto-approve-undelivered.test.ts](server/auto-approve-undelivered.test.ts)
- [server/claude-accounts.test.ts](server/claude-accounts.test.ts)
- [server/claude-accounts.ts](server/claude-accounts.ts)
- [server/drivers/acp/question-requests.ts](server/drivers/acp/question-requests.ts)
- [server/drivers/cerebras.test.ts](server/drivers/cerebras.test.ts)
- [server/drivers/cerebras.ts](server/drivers/cerebras.ts)
- [server/drivers/chat-announcement.ts](server/drivers/chat-announcement.ts)
- [server/drivers/chat-mcp-tools.test.ts](server/drivers/chat-mcp-tools.test.ts)
- [server/drivers/chat-mcp-tools.ts](server/drivers/chat-mcp-tools.ts)
- [server/drivers/chat-tool-approval.test.ts](server/drivers/chat-tool-approval.test.ts)
- [server/drivers/chat-tool-approval.ts](server/drivers/chat-tool-approval.ts)
- [server/drivers/minimax.test.ts](server/drivers/minimax.test.ts)
- [server/drivers/minimax.ts](server/drivers/minimax.ts)
- [server/drivers/muse-code.test.ts](server/drivers/muse-code.test.ts)
- [server/drivers/muse-code.ts](server/drivers/muse-code.ts)
- [server/drivers/openai-chat-announcement.test.ts](server/drivers/openai-chat-announcement.test.ts)
- [server/drivers/openai-chat-protocol.test.ts](server/drivers/openai-chat-protocol.test.ts)
- [server/drivers/openai-chat-protocol.ts](server/drivers/openai-chat-protocol.ts)
- [server/drivers/openai-chat-safety-floor.test.ts](server/drivers/openai-chat-safety-floor.test.ts)
- [server/drivers/openai-chat-tools.test.ts](server/drivers/openai-chat-tools.test.ts)
- [server/drivers/openai-chat.test.ts](server/drivers/openai-chat.test.ts)
- [server/drivers/openai-chat.ts](server/drivers/openai-chat.ts)
- [server/drivers/openai-compat.test.ts](server/drivers/openai-compat.test.ts)
- [server/drivers/openai-compat.ts](server/drivers/openai-compat.ts)
- [server/drivers/permission-command.test.ts](server/drivers/permission-command.test.ts)
- [server/drivers/permission-command.ts](server/drivers/permission-command.ts)
- [server/drivers/self-answer-safety-floor.test.ts](server/drivers/self-answer-safety-floor.test.ts)
- [server/openai-compat-vm.e2e.test.ts](server/openai-compat-vm.e2e.test.ts)
- [server/openai-tools.e2e.test.ts](server/openai-tools.e2e.test.ts)
- [server/peer-approval.e2e.test.ts](server/peer-approval.e2e.test.ts)
- [server/peer-approval.test.ts](server/peer-approval.test.ts)
- [server/peer-approval.ts](server/peer-approval.ts)
- [server/routes/instances.test.ts](server/routes/instances.test.ts)
- [server/routes/instances.ts](server/routes/instances.ts)
- [server/safety-floor-gate.test.ts](server/safety-floor-gate.test.ts)
- [server/safety-floor-gate.ts](server/safety-floor-gate.ts)
- [server/safety-floor.e2e.test.ts](server/safety-floor.e2e.test.ts)
- [server/user-errors.ts](server/user-errors.ts)
- [src/components/OpenAiCompatServers.test.ts](src/components/OpenAiCompatServers.test.ts)
- [src/components/OpenAiCompatServers.tsx](src/components/OpenAiCompatServers.tsx)

</details>



This page covers the core inference drivers and shared runtime architecture powering OpenMausBot's REST and API-based integrations. It details `createOpenAIChatRuntime` (`server/drivers/openai-chat.ts`), Responses API routing (`server/drivers/openai-responses.ts`), per-turn MCP tool bridging (`server/drivers/chat-mcp-tools.ts`), `OpenAICompatDriver` (`server/drivers/openai-compat.ts`), specialized provider drivers like `MinimaxDriver` (`server/drivers/minimax.ts`), `CerebrasDriver` (`server/drivers/cerebras.ts`), `GrokDriver` (`server/drivers/grok.ts`), `MuseCodeDriver` (`server/drivers/muse-code.ts`), and the local injection matrix for oMLX, Ollama, and LM Studio (`server/drivers/openai-compat.ts`, `server/drivers/local-inject.ts`) [server/drivers/openai-chat.ts:1-35](), [server/drivers/openai-compat.ts:1-15](), [server/drivers/minimax.ts:1-10](), [server/drivers/grok.ts:1-4](), [server/drivers/muse-code.ts:1-15](), [server/drivers/cerebras.ts:1-10]().

---

## Shared OpenAI Chat Runtime (`createOpenAIChatRuntime`) & Responses API Routing

Most REST-based and OpenAI-compatible providers delegate turn execution, stream parsing, and error recovery to the unified runtime factory `createOpenAIChatRuntime` (`server/drivers/openai-chat.ts`) [server/drivers/openai-chat.ts:1-141]().

### Key Implementation Mechanisms
- **Robust Stream Termination**: Parses Server-Sent Events (SSE) from `POST ${apiUrl}/chat/completions` [server/drivers/openai-chat.ts:1-100](). It handles standard `[DONE]` sentinels as well as clean EOF termination immediately following a `finish_reason` chunk when trailing newlines or `[DONE]` tokens are omitted by local endpoints (such as local `llama.cpp` or MiniMax servers) [server/drivers/openai-compat.test.ts:1-133]().
- **Reasoning Stream Extraction**: Detects `reasoning_content` or `reasoning` payload fields from provider deltas and emits them as separate reasoning blocks, keeping internal thought chains isolated from final assistant output [server/drivers/openai-chat.ts:41-80]().
- **Responses API Routing**: `createModelRoutes` and `responsesRequest` (`server/drivers/openai-responses.ts`) handle multi-route fallback logic and streaming response items for advanced reasoning backends that support the newer Responses API wire format [server/drivers/openai-chat.ts:25-27]().

Sources: [server/drivers/openai-chat.ts:1-141](), [server/drivers/openai-responses.ts:1-50]()

---

## Chat MCP Tools & Transport (`chat-mcp-tools.ts`) & Protocols (`openai-chat-protocol.ts`)

The chat completions runtime integrates external Model Context Protocol (MCP) servers on a per-turn basis through `mountChatTools` (`server/drivers/chat-mcp-tools.ts`) [server/drivers/chat-mcp-tools.ts:1-57]().

### Architecture & Isolation
- **Process Management**: `ChatMcpClient` spawns configured MCP server binaries via `spawnCli` using safe environment scrubbing (`chatMcpEnvironment`), stripping control plane secrets while preserving augmented paths [server/drivers/chat-mcp-tools.ts:86-119]().
- **Tool Scoping & Validation**: Validates tool schemas using Ajv (`compileToolSchema`) and restricts exposed functions against active bot tool scopes (`allowsTool`) [server/drivers/chat-mcp-tools.ts:6-28]().
- **Structured Protocol Tracking**: `ChatToolCalls` (`server/drivers/openai-chat-protocol.ts`) accumulates fragmented function calls and arguments across streaming chunks while validating indexes and token safety limits [server/drivers/openai-chat-protocol.ts:46-127]().

Sources: [server/drivers/chat-mcp-tools.ts:1-129](), [server/drivers/openai-chat-protocol.ts:1-155]()

---

## OpenAI-Compatible Driver (`OpenAICompatDriver`) & Local Injection Matrix

The `OpenAICompatDriver` (`server/drivers/openai-compat.ts`) connects OpenMausBot to OpenRouter, Groq, Together AI, local llama.cpp instances, or any custom endpoint adhering to the OpenAI chat completions contract [server/drivers/openai-compat.ts:1-142]().

### Local Injection Matrix (oMLX, Ollama, LM Studio)
- **Host Resolution**: `onThisNetwork()` and loopback checkers (`server/drivers/openai-compat.ts`) map local runtimes running on loopback interfaces or local networks [server/drivers/openai-compat.ts:28-32]().
- **Catalog Integration**: Integrates directly with Ollama (`/api/tags`), LM Studio (`/api/v1/models`), and local OpenAI-compatible gateways to automatically surface loaded models into the bot's model picker [server/drivers/openai-compat.ts:83-96]().

Sources: [server/drivers/openai-compat.ts:1-142](), [server/drivers/openai-compat.test.ts:1-141]()

---

## Specialized Drivers: MiniMax, Cerebras, Grok & Muse Code

### MiniMax (`server/drivers/minimax.ts`)
- Supports official MiniMax chat APIs with local CLI configuration fallback and custom request parameter transformations.
- Automatically handles reasoning split options and stream usage structures.

### Cerebras (`server/drivers/cerebras.ts`)
- Configured specifically for Cerebras high-speed inference endpoints, handling `reasoning` replay fields (`reasoningReplayField`) that differ from standard OpenAI properties [server/drivers/openai-chat.ts:107-108]().

### Grok (`server/drivers/grok.ts`)
- Integrates directly with the xAI API using `config.apiKeyEnv` (defaulting to `XAI_API_KEY`).
- Relies on `createOpenAIChatRuntime` to power fast models like `grok-3-mini` and `grok-4` [server/drivers/openai-chat.ts:105-108]().

### Muse Code (`server/drivers/muse-code.ts`)
- Drives Meta's coding agent over the Muse Session Protocol (MSP) via `@muse-code/sdk` [server/drivers/muse-code.ts:1-12]().
- Manages server subprocess spawning (`museServeArgs`), approval policies (`museApprovalMode`), and model catalog retrieval (`museCatalog`) [server/drivers/muse-code.ts:57-110]().

Sources: [server/drivers/minimax.ts:1-120](), [server/drivers/cerebras.ts:1-50](), [server/drivers/grok.ts:1-63](), [server/drivers/muse-code.ts:1-110]()

---

## Entity Mapping & Architecture Diagrams

Title: "Driver Selection and Runtime Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLUser[""UseOpenRouterWithLlama33""]
        NLMinimax[""RunMiniMaxM3WithReasoning""]
        NLMuse[""StartMuseCodeAgentSession""]
    end

    subgraph "CodeEntitySpace"
        CompatDriver[""OpenAICompatDriver""]
        MinimaxDriver[""MinimaxDriver""]
        MuseDriver[""MuseCodeDriver""]
        Runtime[""createOpenAIChatRuntime""]
        MspConnection[""Connection""]
        
        NLUser -->|"decoded config"| CompatDriver
        NLMinimax -->|"loads config"| MinimaxDriver
        CompatDriver -->|"invokes"| Runtime
        MinimaxDriver -->|"invokes"| Runtime
        NLMuse -->|"spawns serve"| MuseDriver
        MuseDriver -->|"establishes MSP"| MspConnection
    end
```
Sources: [server/drivers/openai-compat.ts:63-87](), [server/drivers/minimax.ts:50-60](), [server/drivers/openai-chat.ts:105-108](), [server/drivers/muse-code.ts:11-30]()

Title: "Local Injection Matrix and Host Resolution"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLLocal[""PickLocalOllamaOrLMStudioModel""]
    end

    subgraph "CodeEntitySpace"
        OpenAICompat[""OpenAICompatDriver""]
        LocalNetwork[""onThisNetwork""]
        OllamaProbe[""probeOllama""]
        MergeCatalog[""ModelCatalog""]
        
        NLLocal -->|"resolves endpoint"| OpenAICompat
        OpenAICompat -->|"checks loopback"| LocalNetwork
        LocalNetwork -->|"queries tags"| OllamaProbe
        OllamaProbe -->|"surfaces active models"| MergeCatalog
    end
```
Sources: [server/drivers/openai-compat.ts:28-47](), [server/drivers/openai-compat.test.ts:1-141]()

---

## Summary Table: Driver Capabilities

| Driver | Protocol / Backend | Config Source | Reasoning Support? | Primary Source File |
| :--- | :--- | :--- | :--- | :--- |
| `OpenAICompatDriver` | REST (OpenAI schema) | `config.json` / Env | Yes | [server/drivers/openai-compat.ts]() |
| `MinimaxDriver` | REST (MiniMax API) | `~/.mmx/config.json` / Env | Yes | [server/drivers/minimax.ts]() |
| `Cerebras` | REST (Cerebras API) | Env | Yes | [server/drivers/cerebras.ts]() |
| `GrokDriver` | REST (xAI API) | `config.json` / Env | Yes | [server/drivers/grok.ts]() |
| `MuseCodeDriver` | Muse Session Protocol (MSP) | Meta SDK / CLI config | Yes | [server/drivers/muse-code.ts]() |

Sources:
- [server/drivers/openai-compat.ts:1-173]()
- [server/drivers/minimax.ts:1-134]()
- [server/drivers/cerebras.ts:1-50]()
- [server/drivers/grok.ts:1-64]()
- [server/drivers/muse-code.ts:1-110]()

---

# Page: Antigravity Driver & Managed Runtime

# Antigravity Driver & Managed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/providers/antigravity.mdx](apps/docs/content/docs/providers/antigravity.mdx)
- [server/drivers/acp/gemini-auth.test.ts](server/drivers/acp/gemini-auth.test.ts)
- [server/drivers/acp/gemini.ts](server/drivers/acp/gemini.ts)
- [server/drivers/antigravity-acp.ts](server/drivers/antigravity-acp.ts)
- [server/drivers/antigravity-lifecycle.test.ts](server/drivers/antigravity-lifecycle.test.ts)
- [server/drivers/antigravity-runtime.test.ts](server/drivers/antigravity-runtime.test.ts)
- [server/drivers/antigravity-runtime.ts](server/drivers/antigravity-runtime.ts)
- [server/drivers/antigravity-temp.test.ts](server/drivers/antigravity-temp.test.ts)
- [server/drivers/antigravity-temp.ts](server/drivers/antigravity-temp.ts)
- [server/drivers/antigravity.test.ts](server/drivers/antigravity.test.ts)
- [server/drivers/antigravity.ts](server/drivers/antigravity.ts)
- [server/routes/antigravity-leftovers.test.ts](server/routes/antigravity-leftovers.test.ts)
- [server/routes/antigravity-leftovers.ts](server/routes/antigravity-leftovers.ts)
- [server/testing/fake-agy-cli.ts](server/testing/fake-agy-cli.ts)
- [server/testing/zip-fixture.ts](server/testing/zip-fixture.ts)
- [server/zip-archive.test.ts](server/zip-archive.test.ts)
- [server/zip-archive.ts](server/zip-archive.ts)

</details>



## Purpose and Scope

The Antigravity Driver & Managed Runtime subsystem integrates Google's official Agent Client Protocol (ACP) server into OpenMausBot. It oversees the automated download, platform-specific release pinning, isolated Google OAuth profile creation, session permission parameterization, and robust process lifecycle/kill-tree supervision for Google Antigravity engines [server/drivers/antigravity.ts:1-10](), [server/drivers/antigravity-runtime.ts:60-74]().

Sources: `server/drivers/antigravity.ts:1-10` [server/drivers/antigravity.ts:1-10](), `server/drivers/antigravity-runtime.ts:60-74` [server/drivers/antigravity-runtime.ts:60-74]()

---

## Managed Runtime & Release Channels

OpenMausBot bundles a managed distribution channel for the official Antigravity ACP server and its companion local execution harness.

### Release Asset Resolution
Release configurations are mapped per platform and architecture. Each release entry pins an explicit version string (`ANTIGRAVITY_RELEASE_VERSION`), download URL from Google's distribution CDN, expected archive size, SHA-256 checksum, and constituent executable/harness file specifications [server/drivers/antigravity-release.ts:30-33]() (see also [server/drivers/antigravity-runtime.ts:174-185]()).

```mermaid
graph TD
    subGraph "server/drivers/antigravity-runtime.ts"
        A["resolveAntigravityRuntime"] --> B{"Managed Asset Available?"}
        B -->|Yes| C["Check completedRelease cache"]
        B -->|No| D["Fallback to external binary search"]
        C --> E["AntigravityRuntime object"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: `server/drivers/antigravity-runtime.ts:155-185` [server/drivers/antigravity-runtime.ts:155-185]()

### Installation & Windows File-Lock Retry Mechanics
When a user triggers installation, `installAntigravityRuntime` downloads the asset into a staging prefix, verifies its hash, and promotes it to the local tool directory [server/drivers/antigravity-runtime.ts:83-100](). On Windows platforms, transient file locks (`EPERM`, `EBUSY`, `EACCES`, `ENOTEMPTY`) caused by lingering process terminations or aggressive antivirus scans are handled using `retryOnWindowsFileLock`, which implements an exponential backoff strategy (growing delays capped at 2 seconds) [server/drivers/antigravity-runtime.ts:32-56]().

Sources: `server/drivers/antigravity-runtime.ts:32-56` [server/drivers/antigravity-runtime.ts:32-56](), `server/drivers/antigravity-runtime.ts:83-100` [server/drivers/antigravity-runtime.ts:83-100]()

---

## ACP Bridging & Profile Isolation

The driver relies on the core ACP adapter framework while supplying specialized configuration routines for Google's authentication and environment isolation.

### Profile Isolation & Environment Scrubbing
Every configured Antigravity instance is assigned a dedicated profile directory computed via `antigravityProfileDirectory` [server/drivers/antigravity-acp.ts:113-115](). `prepareAntigravityProfile` generates a secure configuration (`settings.json`) enforcing `oauth-personal` authentication [server/drivers/antigravity-acp.ts:133-154]().

To prevent cross-instance credential leaks or unintended billing path shifts, foreign environment variables (such as `GEMINI_API_KEY`, `GOOGLE_API_KEY`, and legacy project overrides) are stripped through `REMOVED_ENVIRONMENT_KEYS` [server/drivers/antigravity-acp.ts:46-65](). The isolated environment sets `GEMINI_HOME` to the profile path and intercepts browser launch calls via a specialized `BROWSER` helper [server/drivers/antigravity-acp.ts:67-75]() [server/drivers/antigravity-acp.ts:133-154]().

```mermaid
graph TD
    subGraph "server/drivers/antigravity-acp.ts"
        A["prepareAntigravityProfile"] --> B["antigravityProfileDirectory"]
        B --> C["Write settings.json"]
        C --> D["Filter process.env via REMOVED_ENVIRONMENT_KEYS"]
        D --> E["Inject GEMINI_HOME and BROWSER interceptor"]
        E --> F["AntigravityProfile"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `server/drivers/antigravity-acp.ts:46-75` [server/drivers/antigravity-acp.ts:46-75](), `server/drivers/antigravity-acp.ts:113-154` [server/drivers/antigravity-acp.ts:113-154]()

### OAuth Flow and URL Interception
Google's packaged ACP server initiates Google sign-in by invoking the system browser. OpenMausBot overrides this by setting the `BROWSER` environment variable to `browserHelperSource` [server/drivers/antigravity-acp.ts:67-71](). When the server prints authentication URLs, the helper echoes them to stderr prefixed with `__OPENMAUS_ANTIGRAVITY_AUTH_URL__`. `authorizationUrlFromLine` parses these markers, allowing `AntigravityAuthController` to stream authentication status back to the client UI [server/drivers/antigravity-acp.ts:102-111]().

Sources: `server/drivers/antigravity-acp.ts:67-71` [server/drivers/antigravity-acp.ts:67-71](), `server/drivers/antigravity-acp.ts:102-111` [server/drivers/antigravity-acp.ts:102-111]()

---

## Driver Implementation & Permission Mapping

The top-level driver is defined in `server/drivers/antigravity.ts` using `createAcpDriver` [server/drivers/antigravity.ts:13-162]().

### Model Catalogs & Permission Modes
- **Models**: Falls back to `STATIC_ANTIGRAVITY_MODELS` (Gemini 3.8 Flash variants) when offline or prior to authentication, and parses authenticated catalogs dynamically [server/drivers/antigravity.ts:31-44](). `normalizeAntigravityTurn` maps legacy suffixed model IDs to base models with explicit variants [server/drivers/antigravity.ts:49-55]().
- **Permissions**: `antigravityPermissionMode` evaluates `fullAuto` and `approvalMode` parameters to select native ACP modes: `"yolo"` for full autonomous execution, `"auto_edit"` for auto-accepting edits, and `"default"` for standard prompt-based interactions [server/drivers/antigravity.ts:58-61]().

```mermaid
graph TD
    subGraph "server/drivers/antigravity.ts"
        A["configureSession"] --> B["antigravityPermissionMode"]
        B --> C{"fullAuto?"}
        C -->|True| D["yolo"]
        C -->|False| E{"approvalMode === 'edits'"}
        E -->|True| F["auto_edit"]
        E -->|False| G["default"]
        D --> H["request session/set_config_option"]
        F --> H
        G --> H
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: `server/drivers/antigravity.ts:31-61` [server/drivers/antigravity.ts:31-61](), `server/drivers/antigravity.ts:145-160` [server/drivers/antigravity.ts:145-160]()

---

## Lifecycle, Diagnostics & Kill-Tree Handling

Antigravity engine processes require extended cold-start allowances (up to 90 seconds, defined by `STARTUP_TIMEOUT_MS`, with unpacking caps extending up to 5 minutes) due to bundled Python runtime unpacking, particularly on Windows [server/drivers/antigravity-acp.ts:25-29]().

### Process Supervision & Kill-Tree Guarantee
Because drivers spawn CLI processes managed via process groups or direct control handles, stopping a turn or disposing of an instance requires reaping any spawned grandchild processes (such as locally mounted MCP servers) [server/drivers/antigravity.test.ts:138-163](). The utility `killCliTree` (located in `server/procs.ts` and called across process termination workflows) ensures that recursive process termination signals are delivered cleanly across POSIX and Windows platforms [server/drivers/antigravity-acp.ts:9]() [server/drivers/antigravity-lifecycle.test.ts:89-91]().

Sources: `server/drivers/antigravity-acp.ts:25-37` [server/drivers/antigravity-acp.ts:25-37](), `server/drivers/antigravity-lifecycle.test.ts:89-91` [server/drivers/antigravity-lifecycle.test.ts:89-91]()

---

# Page: Agent-to-Agent Comms & Delegation

# Agent-to-Agent Comms & Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/security/permissions-and-secrets.mdx](apps/docs/content/docs/security/permissions-and-secrets.mdx)
- [scripts/testing/secret-card-descriptions.test.ts](scripts/testing/secret-card-descriptions.test.ts)
- [server/bot-logins.test.ts](server/bot-logins.test.ts)
- [server/bot-logins.ts](server/bot-logins.ts)
- [server/cloud-lending-memory.e2e.test.ts](server/cloud-lending-memory.e2e.test.ts)
- [server/cloud-lending.e2e.test.ts](server/cloud-lending.e2e.test.ts)
- [server/cloud-lending.test.ts](server/cloud-lending.test.ts)
- [server/cloud-lending.ts](server/cloud-lending.ts)
- [server/comms.test.ts](server/comms.test.ts)
- [server/drivers/agents-bridge-wire.test.ts](server/drivers/agents-bridge-wire.test.ts)
- [server/drivers/agents-call.test.ts](server/drivers/agents-call.test.ts)
- [server/drivers/agents-call.ts](server/drivers/agents-call.ts)
- [server/drivers/agents-catalog-goldens/bridged.profiles.json](server/drivers/agents-catalog-goldens/bridged.profiles.json)
- [server/drivers/agents-catalog-goldens/bridged.tools-list.json](server/drivers/agents-catalog-goldens/bridged.tools-list.json)
- [server/drivers/agents-catalog-goldens/full.tools-list.json](server/drivers/agents-catalog-goldens/full.tools-list.json)
- [server/drivers/agents-catalog-goldens/profiles.json](server/drivers/agents-catalog-goldens/profiles.json)
- [server/drivers/agents-catalog-wire.test.ts](server/drivers/agents-catalog-wire.test.ts)
- [server/drivers/agents-catalog.ts](server/drivers/agents-catalog.ts)
- [server/drivers/agents-proxy.test.ts](server/drivers/agents-proxy.test.ts)
- [server/drivers/agents-proxy.ts](server/drivers/agents-proxy.ts)
- [server/host/acting-person.test.ts](server/host/acting-person.test.ts)
- [server/host/acting-person.ts](server/host/acting-person.ts)
- [server/host/cloud-lending-turns.test.ts](server/host/cloud-lending-turns.test.ts)
- [server/host/cloud-lending-turns.ts](server/host/cloud-lending-turns.ts)
- [server/host/fill-login-turn.test.ts](server/host/fill-login-turn.test.ts)
- [server/host/question-routing.test.ts](server/host/question-routing.test.ts)
- [server/host/question-routing.ts](server/host/question-routing.ts)
- [server/host/secret-cards.test.ts](server/host/secret-cards.test.ts)
- [server/host/secret-cards.ts](server/host/secret-cards.ts)
- [server/onepassword.test.ts](server/onepassword.test.ts)
- [server/onepassword.ts](server/onepassword.ts)
- [server/peer-provenance.test.ts](server/peer-provenance.test.ts)
- [server/peer-provenance.ts](server/peer-provenance.ts)
- [server/reply-habits.ts](server/reply-habits.ts)
- [server/routes/secret-cards.ts](server/routes/secret-cards.ts)
- [server/routes/vault.test.ts](server/routes/vault.test.ts)
- [server/routes/vault.ts](server/routes/vault.ts)
- [server/system-prompt.test.ts](server/system-prompt.test.ts)
- [server/system-prompt.ts](server/system-prompt.ts)
- [server/testing/fake-onepassword.ts](server/testing/fake-onepassword.ts)
- [server/vault-store.ts](server/vault-store.ts)
- [shared/vault.ts](shared/vault.ts)

</details>



## Purpose and Scope
This page documents the agent-to-agent communication, delegation workflows, MCP proxy architecture, tool catalog goldens, system-prompt assembly, peer rosters, Chief of Staff operations, and comms visibility subsystems in OpenMausBot. These mechanisms allow multi-bot groups to coordinate, share workloads, and delegate tasks safely while maintaining end-to-end auditability and execution guards.

Sources: [server/drivers/agents-proxy.ts:1-34](), [server/system-prompt.ts:1-84](), [server/drivers/agents-call.ts:1-40]()

---

## Agents Proxy (MCP Server) & Tool Catalog

The `server/drivers/agents-proxy.ts` file implements a custom JSON-RPC 2.0 Model Context Protocol (MCP) server that runs inside each bot's agent process [server/drivers/agents-proxy.ts:1-12](). It receives communication over standard input (`process.stdin`) and writes responses to standard output (`process.stdout`), routing all tool invocations back through the harness using environment variables injected during process spawning (`OMB_HARNESS_URL`, `OMB_BOT_ID`, `OMB_COMMS_TOKEN`, `OMB_TURN_DEPTH`) [server/drivers/agents-proxy.ts:2-10]().

The tool catalog is defined in `server/drivers/agents-catalog.ts` [server/drivers/agents-catalog.ts:1-15]() and governed by profiles and wire goldens under `server/drivers/agents-catalog-goldens/` [server/drivers/agents-catalog-goldens/profiles.json:1-53](). These goldens are validated by `server/drivers/agents-catalog-wire.test.ts` to ensure consistent wire serialization and schema adherence [server/drivers/agents-catalog-wire.test.ts:1-25]().

### Diagram: Natural Language to Code Entity Space: Tool Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["InterAgentTaskRequest"]
        ToolNeed["DiscoveryOfCapabilities"]
    end

    subgraph "CodeEntitySpace"
        Proxy["agentsMcp() <br/> server/drivers/agents-proxy.ts:14"]
        Catalog["availableTools() <br/> server/drivers/agents-catalog.ts"]
        Exec["toolCallContextFromEnv() <br/> server/drivers/agents-call.ts:47"]
        Result["boundedAgentResult() <br/> server/drivers/agents-result.ts"]
    end

    UserReq --> Proxy
    ToolNeed --> Catalog
    Proxy --> Exec
    Exec --> Result
```

Sources: [server/drivers/agents-proxy.ts:1-34](), [server/drivers/agents-catalog.ts:1-15](), [server/drivers/agents-call.ts:42-57](), [server/drivers/agents-catalog-wire.test.ts:1-25]()

---

## System-Prompt Assembly

Every bot turn constructs its system prompt dynamically via `server/system-prompt.ts` [server/system-prompt.ts:78-92](). The prompt combines immutable identity layers with volatile state segments, ensuring predictable prompt caching while passing necessary team roster context, user profiles, and tool bridge instructions [server/system-prompt.ts:15-84]().

To optimize LLM prompt caching, sections are partitioned into stable and volatile halves [server/system-prompt.ts:40-48](). Volatile sections (`VOLATILE_SECTIONS`)—such as `memory`, `mentions`, `availability`, `plan`, and `assignment`—change per turn and are separated so that stable prefix caching remains effective [server/system-prompt.ts:46-48]().

### Diagram: Natural Language to Code Entity Space: Prompt Assembly
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserContext["UserProfileAndPreferences"]
        TeamRoster["TeamAvailabilityAndRoster"]
    end

    subgraph "CodeEntitySpace"
        Builder["buildSystemPrompt() <br/> server/system-prompt.ts:78"]
        Persona["botPersona() <br/> server/system-prompt.ts:72"]
        Volatile["VOLATILE_SECTIONS <br/> server/system-prompt.ts:46"]
        Bridge["AGENTS_TOOL_BRIDGE_PROMPT <br/> server/system-prompt.ts:57"]
    end

    UserContext --> Builder
    TeamRoster --> Volatile
    Persona --> Builder
    Bridge --> Builder
    Volatile --> Builder
```

Sources: [server/system-prompt.ts:1-92]()

---

## Delegations Queue & Direct Coordination

Delegation and cross-bot communication enable asynchronous task handoffs (`coordinate_bots`) without blocking the calling bot's turn lifecycle [server/drivers/agents-catalog-goldens/full.tools-list.json:124-137]().

### Coordination Mechanics
1. **Direct Execution**: When a bot calls `coordinate_bots`, the harness records handoff nodes and spawns or wakes the target bot [server/drivers/agents-call.ts:30-39]().
2. **Recursion Guards**: The harness injects `OMB_TURN_DEPTH` and checks recursion constraints to prevent infinite inter-agent loops [server/drivers/agents-proxy.ts:6]().
3. **Result Resumption**: When a delegated subtask completes, its outcome automatically resumes the parent thread with delta-context injection [server/comms.test.ts:26-30]().

### Data Flow: Cross-Bot Coordination
```mermaid
sequenceDiagram
    participant A as "AskerBot(AgentProcess)"
    participant P as "AgentsProxy(agents-proxy.ts)"
    participant H as "Harness(server/index.ts)"
    participant T as "TargetBot(Runtime)"

    A->>P: "tools/call(coordinate_bots)"
    P->>H: "POST /api/internal/coordinate-bots"
    H->>H: "Validate permissions & depth"
    H->>T: "Queue delegation & wake target thread"
    H-->>P: "200 OK (Receipts)"
    P-->>A: "ToolResult (Hand-off registered)"
    Note over A: "Asker bot ends turn"
    T->>H: "Task completes / settles"
    H->>A: "Resume parent thread with outcome"
```

Sources: [server/drivers/agents-proxy.ts:1-12](), [server/drivers/agents-call.ts:30-57](), [server/comms.test.ts:26-30]()

---

## Peer Approval, Peer Roster & Chief of Staff

Interactions between bots and sections are governed by peer rosters and supervisory roles managed by Chief of Staff agents (`server/peer-roster.ts`) [server/system-prompt.ts:5-6]().

* **Team Roster**: `teammateAvailabilityPrompt` compiles active roster members, ensuring bots are aware of available peers within their department or channel scopes [server/system-prompt.ts:50-52]().
* **Chief Supervision**: Chief of Staff bots have elevated privileges to oversee managed sections, coordinate multi-bot plans, and instantiate specialist agents [server/drivers/agents-catalog-goldens/full.tools-list.json:71-78]().

Sources: [server/system-prompt.ts:5-6](), [server/drivers/agents-catalog-goldens/full.tools-list.json:71-78]()

---

## Comms Visibility & Room Coordination

Comms visibility ensures that all inter-bot messages, hand-offs, and delegations are transparently mirrored into shared channels and user-facing views [server/comms.test.ts:31-98]().

* **Channel Routing**: Room coordination and message routing functions like `roomResponders` and `mentionedBots` verify that multi-bot conversations across departments correctly respect channel memberships and explicit mentions [server/comms.test.ts:31-98]().
* **Audit Logging**: Every hand-off event is durably tracked in SQLite assignment tables, providing complete traceability for debugging multi-agent workflows [server/comms.test.ts:113-134]().

Sources: [server/comms.test.ts:31-134]()

---

# Page: Model Picker & Engine Setup

# Model Picker & Engine Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/bot-continuity.md](docs/verification/bot-continuity.md)
- [scripts/testing/model-switch-ui-smoke.cjs](scripts/testing/model-switch-ui-smoke.cjs)
- [server/cloud-team-owners.e2e.test.ts](server/cloud-team-owners.e2e.test.ts)
- [server/drivers/chatgpt-plan-auth.test.ts](server/drivers/chatgpt-plan-auth.test.ts)
- [server/drivers/chatgpt-plan-auth.ts](server/drivers/chatgpt-plan-auth.ts)
- [server/drivers/codex-app-approval.ts](server/drivers/codex-app-approval.ts)
- [server/drivers/codex-errors.ts](server/drivers/codex-errors.ts)
- [server/limit-resets.test.ts](server/limit-resets.test.ts)
- [server/limit-resets.ts](server/limit-resets.ts)
- [server/plan-usage.test.ts](server/plan-usage.test.ts)
- [server/plan-usage.ts](server/plan-usage.ts)
- [shared/limit-reset.ts](shared/limit-reset.ts)
- [src/components/AppSettingsRows.tsx](src/components/AppSettingsRows.tsx)
- [src/components/BotSettingsDialog.simple.test.ts](src/components/BotSettingsDialog.simple.test.ts)
- [src/components/ChatView.rows.test.ts](src/components/ChatView.rows.test.ts)
- [src/components/ChatView.setup-offer.test.ts](src/components/ChatView.setup-offer.test.ts)
- [src/components/EngineAccounts.tsx](src/components/EngineAccounts.tsx)
- [src/components/EngineSetup.test.ts](src/components/EngineSetup.test.ts)
- [src/components/EngineSetup.tsx](src/components/EngineSetup.tsx)
- [src/components/EngineUsage.tsx](src/components/EngineUsage.tsx)
- [src/components/EnginesSettings.test.ts](src/components/EnginesSettings.test.ts)
- [src/components/EnginesSettings.tsx](src/components/EnginesSettings.tsx)
- [src/components/FilesView.tsx](src/components/FilesView.tsx)
- [src/components/GroupView.message-actions.test.ts](src/components/GroupView.message-actions.test.ts)
- [src/components/MessageActions.test.ts](src/components/MessageActions.test.ts)
- [src/components/MessageActions.toggle.test.ts](src/components/MessageActions.toggle.test.ts)
- [src/components/MessageActions.tsx](src/components/MessageActions.tsx)
- [src/components/ModelPicker.dom.test.ts](src/components/ModelPicker.dom.test.ts)
- [src/components/ModelPicker.simple.test.ts](src/components/ModelPicker.simple.test.ts)
- [src/components/ModelPicker.test.ts](src/components/ModelPicker.test.ts)
- [src/components/ModelPicker.tsx](src/components/ModelPicker.tsx)
- [src/components/PlanUsage.test.ts](src/components/PlanUsage.test.ts)
- [src/components/PlanUsage.tsx](src/components/PlanUsage.tsx)
- [src/components/RawMarkdownToggle.test.ts](src/components/RawMarkdownToggle.test.ts)
- [src/components/RawMarkdownToggle.tsx](src/components/RawMarkdownToggle.tsx)
- [src/components/ReplyQuote.test.ts](src/components/ReplyQuote.test.ts)
- [src/components/ReplyQuote.tsx](src/components/ReplyQuote.tsx)
- [src/components/SettingsModal.simple.test.ts](src/components/SettingsModal.simple.test.ts)
- [src/components/SettingsModal.updates.test.ts](src/components/SettingsModal.updates.test.ts)
- [src/components/SettingsSimplePages.tsx](src/components/SettingsSimplePages.tsx)
- [src/components/SetupOffer.test.ts](src/components/SetupOffer.test.ts)
- [src/components/SetupOffer.tsx](src/components/SetupOffer.tsx)
- [src/components/SetupOffer.waiting.test.ts](src/components/SetupOffer.waiting.test.ts)
- [src/components/SidebarSectionPicker.tsx](src/components/SidebarSectionPicker.tsx)
- [src/components/SimpleModelMenu.tsx](src/components/SimpleModelMenu.tsx)
- [src/components/TeamOwner.tsx](src/components/TeamOwner.tsx)
- [src/components/bot-panel/BackupAis.dom.test.ts](src/components/bot-panel/BackupAis.dom.test.ts)
- [src/components/bot-panel/BackupAis.tsx](src/components/bot-panel/BackupAis.tsx)
- [src/components/bot-panel/DetailsTab.tsx](src/components/bot-panel/DetailsTab.tsx)
- [src/components/bot-panel/rows.tsx](src/components/bot-panel/rows.tsx)
- [src/components/bot-settings/ModelSection.test.ts](src/components/bot-settings/ModelSection.test.ts)
- [src/components/bot-settings/ModelSection.tsx](src/components/bot-settings/ModelSection.tsx)
- [src/components/limit-resets.test.ts](src/components/limit-resets.test.ts)
- [src/lib/engine-rail.test.ts](src/lib/engine-rail.test.ts)
- [src/lib/engine-rail.ts](src/lib/engine-rail.ts)
- [src/lib/limit-resets.ts](src/lib/limit-resets.ts)
- [src/lib/plan-spend.test.ts](src/lib/plan-spend.test.ts)
- [src/lib/plan-spend.ts](src/lib/plan-spend.ts)
- [src/lib/replies.test.ts](src/lib/replies.test.ts)
- [src/lib/replies.ts](src/lib/replies.ts)
- [src/lib/simple-model-menu.test.ts](src/lib/simple-model-menu.test.ts)
- [src/lib/simple-model-menu.ts](src/lib/simple-model-menu.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of OpenMausBot's model selection interface, reasoning effort configurations, engine status inspection, manual CLI path overriding, backend provider registration (`registry.describe()`), environment `PATH` discovery (`server/env-path.ts`), default model fallback logic (`server/default-model-selection.ts`), and provider plan usage tracking (`server/plan-usage.ts` [server/plan-usage.ts:1-208]()). These components bridge user-facing model selection in the React frontend (`src/components/ModelPicker.tsx` [src/components/ModelPicker.tsx:1-141]()) with process management, configuration, and provider drivers in the Node.js harness.

---

## 1. Frontend Model Selection & Reasoning

Model selection is managed via `ModelPicker.tsx` [src/components/ModelPicker.tsx:1-141](), presenting cloud and local engines on a unified rail. When an engine requires setup or sign-in, the picker surfaces focused action cards rather than disabled option lists. Reasoning effort rides along via `EffortRow` [src/components/ModelPicker.tsx:58-122](), ensuring that model choices and effort levels write through the same `setModel` action across both chat headers and per-bot settings dialogs (`src/components/bot-settings/ModelSection.tsx` [src/components/bot-settings/ModelSection.tsx:1-56]()).

For engines supporting advanced capabilities like dynamic model parameters, `ModelVariantRow` [src/components/ModelPicker.tsx:127-143]() decodes variant options reported by active sessions or fallback metadata.

```mermaid
graph TD
    subgraph "Frontend Code Space"
        UserAction["User Model Click"] -->|Triggers| ModelPicker_tsx["ModelPicker.tsx"]
        ModelPicker_tsx -->|Reads State| UseStore["useStore() state.instances"]
        ModelPicker_tsx -->|Renders Effort| EffortRow_tsx["EffortRow() in ModelPicker.tsx"]
        ModelPicker_tsx -->|Renders Variant| ModelVariantRow_tsx["ModelVariantRow() in ModelPicker.tsx"]
        EffortRow_tsx -->|Dispatches Action| DispatchAction["dispatch({ type: 'setModel', selection })"]
        ModelVariantRow_tsx -->|Dispatches Action| DispatchAction
    end
    subgraph "Server Code Space"
        DispatchAction -->|Updates Store| StoreState["Server Store store.ts"]
    end

    style UserAction fill:none,stroke:#000,stroke-width:1px
    style ModelPicker_tsx fill:none,stroke:#000,stroke-width:2px
    style EffortRow_tsx fill:none,stroke:#000,stroke-width:1px
    style ModelVariantRow_tsx fill:none,stroke:#000,stroke-width:1px
    style DispatchAction fill:none,stroke:#000,stroke-width:2px
    style StoreState fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/components/ModelPicker.tsx` [src/components/ModelPicker.tsx:1-141]*, `src/components/bot-settings/ModelSection.tsx` [src/components/bot-settings/ModelSection.tsx:1-56]*

---

## 2. Engine Setup, Provisioning & Settings

When a required agent CLI binary is missing or unauthenticated, `EngineSetup.tsx` [src/components/EngineSetup.tsx:1-151]() computes execution requirements and provides installation/login helpers. Broader engine management across accounts and configurations is handled by `EnginesSettings.tsx` [src/components/EnginesSettings.tsx:1-169]().

Key utility functions determine engine availability:
- `needsCli(instance)`: Checks whether the engine snapshot state is anything other than `available` [src/components/EngineSetup.tsx:27-29]().
- `needsSignIn(instance)`: Evaluates if an available instance has `authenticated: false` [src/components/EngineSetup.tsx:18-20]().
- `installCommandFor(install)`: Resolves the runtime platform (`darwin`, `win32`, or `linux`) to supply the precise platform-specific install command [src/state/engine-install.ts]().

`CommandRow` handles copying CLI commands to the system clipboard or spawning an interactive terminal shell via `window.ogb.openInstallTerminal` [src/components/EngineSetup.tsx:39-103]().

```mermaid
graph TD
    subgraph "Engine Setup & Settings Space"
        EngineSetup["EngineSetup.tsx"] --> NeedsCli["needsCli(instance)"]
        EngineSetup --> NeedsSignIn["needsSignIn(instance)"]
        EngineSetup --> InstallCmd["installCommandFor(install)"]
        InstallCmd --> CommandRow["CommandRow.tsx"]
        EnginesSettings["EnginesSettings.tsx"] --> CustomPicker["CustomPicker() for CLI Overrides"]
        CustomPicker --> ApiCliTest["POST /api/cli-test"]
    end
    CommandRow -->|Copies / Spawns| HostTerminal["Host Terminal Shell"]

    style EngineSetup fill:none,stroke:#000,stroke-width:2px
    style EnginesSettings fill:none,stroke:#000,stroke-width:2px
    style CommandRow fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/components/EngineSetup.tsx` [src/components/EngineSetup.tsx:1-151]*, `src/components/EnginesSettings.tsx` [src/components/EnginesSettings.tsx:1-169]*

---

## 3. Default Model Selection & Fallback Logic

The backend module `server/default-model-selection.ts` handles automated selection of default models for new bots and validates saved preferences against live engine snapshots [server/default-model-selection.ts:55-87]().

Key functions:
- `selectDefaultModelSelection(instances, preferred, context)`: Evaluates whether a saved model preference is valid and available. If invalid or signed out, it falls back to the best available provider based on capability rankings (`shared/ai-ranking.ts`) [server/default-model-selection.ts:55-87]().
- `readyToRun(instance, context)`: Verifies if an instance is enabled, available, and fully authenticated [server/default-model-selection.ts:45-47]().
- `withNewBotEffort(selection, effort, offered)`: Ensures that newly created bots inherit requested reasoning effort levels only if supported by the target engine capabilities [server/default-model-selection.ts:90-99]().

```mermaid
graph TD
    subgraph "Default Model Selection Space"
        SelectDefault["selectDefaultModelSelection()"] --> CheckPreferred["Has preferred ModelSelection?"]
        CheckPreferred -->|Yes| ValidatePref["Verify state, auth, and model existence"]
        ValidatePref -->|Valid| ReturnPref["Return preferred selection"]
        ValidatePref -->|Invalid| FallbackBest["Select best available instance via rankAis()"]
        CheckPreferred -->|No| FallbackBest
        FallbackBest --> ReturnDefault["Return default instance and model"]
    end

    style SelectDefault fill:none,stroke:#000,stroke-width:2px
    style FallbackBest fill:none,stroke:#000,stroke-width:1px
```
*Sources: `server/default-model-selection.ts` [server/default-model-selection.ts:1-99]*

---

## 4. Environment PATH Discovery & Binary Probing

Graphical desktop applications launched from Finder on macOS or standard desktop shortcuts on Windows often inherit a minimal `PATH` environment that omits user-installed CLI tools (such as those in `~/.local/bin`, `~/.nvm/`, or `/opt/homebrew/bin`). `server/env-path.ts` resolves this by augmenting the runtime environment path dynamically.

- `augmentedPath()`: Merges inherited process `PATH` entries with `OMB_EXTRA_PATH`, registered custom paths, and platform-specific standard installation directories (`knownDirs()` / `windowsKnownDirs()`).
- **Login Shell Probing**: Asynchronously queries the user's interactive login shell (`/bin/zsh -l -i`) to capture configuration additions from shell initialization scripts (`.zshrc`, `.bashrc`) without blocking synchronous spawn tasks.
- **PATH Reset Cache**: `resetPathCache()` is invoked in `server/routes/instances.ts` upon fetching `/api/instances?fresh=1` to ensure Windows and Linux runtimes detect newly installed CLI binaries without restarting the harness server [server/routes/instances.ts:91-96]().

```mermaid
graph TD
    subgraph "Path Discovery Space"
        ApiInstances["GET /api/instances route in server/routes/instances.ts"] --> ResetCache["resetPathCache() in env-path.ts"]
        ResetCache --> AugmentedPath["augmentedPath()"]
        AugmentedPath --> MergeExtra["Merge OMB_EXTRA_PATH & registeredDirs"]
        AugmentedPath --> MergeInherited["Merge process.env.PATH"]
        AugmentedPath --> ScanKnown["Scan knownDirs() / windowsKnownDirs()"]
        ScanKnown --> ProbeShell["probeLoginShellPath()"]
        ProbeShell --> FinalPath["Unified Delimited PATH String"]
    end

    style ApiInstances fill:none,stroke:#000,stroke-width:2px
    style AugmentedPath fill:none,stroke:#000,stroke-width:2px
```
*Sources: `server/routes/instances.ts` [server/routes/instances.ts:91-96]*, `server/env-path.ts`*

---

## 5. Provider Registration & Metadata (`registry.describe()`)

The engine registry (`server/harness/registry.ts`) coordinates provider loading, driver instances, and capabilities metadata. 

- `registry.describe()`: Compiles static and runtime descriptors for all registered engines, projecting available models, authentication methods, install options, and driver capabilities to the frontend state (`state.instances`).
- **Standalone vs Installed**: Drivers like Claude Code, Codex, and Grok are registered with lifecycle rules determining whether they run as direct CLI subprocesses or through API proxy contracts.

```mermaid
graph TD
    subgraph "Registry & Metadata Space"
        RegistryInit["registry.ts Provider Loading"] --> Describe["registry.describe()"]
        Describe --> ProjectCapabilities["Project Capabilities & Models"]
        ProjectCapabilities --> InstancesAPI["GET /api/instances Endpoint"]
        InstancesAPI --> FrontendState["Frontend State Sync (store.tsx)"]
    end

    style Describe fill:none,stroke:#000,stroke-width:2px
    style InstancesAPI fill:none,stroke:#000,stroke-width:1px
```
*Sources: `server/harness/registry.ts`*

---

## 6. Plan Usage and Limit Resets

OpenMausBot tracks plan limits, token windows, and credit spend across supported provider accounts via `server/plan-usage.ts` [server/plan-usage.ts:1-208]() and limit reset logic (`server/limit-resets.ts`).

- `planAccountsFromInstances(instances)`: Derives plan accounts from active instance configurations, mapping drivers (e.g. `claudeAgent`, `codex`, `grokAgent`) to credential readers [server/plan-usage.ts:153-171]().
- **Usage Windows**: Parses provider responses for 5-hour rolling windows, weekly limits, and model-specific usage quotas (`parseClaudeUsage`, `parseCodexUsage`) [server/plan-usage.ts:173-208]().
- **Limit Resets**: Calculates reset timestamps and displays warning gauges in the settings and usage panels (`src/components/EngineUsage.tsx`).

```mermaid
graph TD
    subgraph "Plan Usage & Limits Space"
        PlanUsage["server/plan-usage.ts"] --> Accounts["planAccountsFromInstances()"]
        Accounts --> FetchUsage["Fetch Provider Usage Endpoint"]
        FetchUsage --> ParseClaude["parseClaudeUsage() / parseCodexUsage()"]
        ParseClaude --> LimitResets["server/limit-resets.ts"]
        LimitResets --> UsageUI["EngineUsage.tsx & UsageSection.tsx"]
    end

    style PlanUsage fill:none,stroke:#000,stroke-width:2px
    style LimitResets fill:none,stroke:#000,stroke-width:1px
    style UsageUI fill:none,stroke:#000,stroke-width:1px
```
*Sources: `server/plan-usage.ts` [server/plan-usage.ts:1-208]*, `server/limit-resets.ts`*

---

# Page: Computer Use & Cloud Boxes

# Computer Use & Cloud Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bot-box.md](docs/bot-box.md)
- [server/bot-box/box-cleanup.linux.test.ts](server/bot-box/box-cleanup.linux.test.ts)
- [server/bot-box/box-probe.ts](server/bot-box/box-probe.ts)
- [server/bot-box/box.test.ts](server/bot-box/box.test.ts)
- [server/bot-box/box.ts](server/bot-box/box.ts)
- [server/bot-box/hardlink.linux.test.ts](server/bot-box/hardlink.linux.test.ts)
- [server/bot-box/hardlink.test.ts](server/bot-box/hardlink.test.ts)
- [server/bot-box/plan.test.ts](server/bot-box/plan.test.ts)
- [server/bot-box/plan.ts](server/bot-box/plan.ts)
- [server/bot-box/self-check.linux.test.ts](server/bot-box/self-check.linux.test.ts)
- [server/bot-box/self-check.ts](server/bot-box/self-check.ts)
- [server/cloud-computer-files.test.ts](server/cloud-computer-files.test.ts)
- [server/cloud-computer-files.ts](server/cloud-computer-files.ts)
- [server/cloud-computer-lazy.e2e.test.ts](server/cloud-computer-lazy.e2e.test.ts)
- [server/cloud-health.test.ts](server/cloud-health.test.ts)
- [server/cloud-health.ts](server/cloud-health.ts)
- [server/cloud-team-admin.e2e.test.ts](server/cloud-team-admin.e2e.test.ts)
- [server/cloud-team-admin.ts](server/cloud-team-admin.ts)
- [server/cloud-team.ts](server/cloud-team.ts)
- [server/desktop-updates.e2e.test.ts](server/desktop-updates.e2e.test.ts)
- [server/drivers/turn-mcp.test.ts](server/drivers/turn-mcp.test.ts)
- [server/drivers/turn-mcp.ts](server/drivers/turn-mcp.ts)
- [server/harness-budget.ts](server/harness-budget.ts)
- [server/harness-mcp-proxy.test.ts](server/harness-mcp-proxy.test.ts)
- [server/harness-mcp-proxy.ts](server/harness-mcp-proxy.ts)
- [server/harness-mcp-request.ts](server/harness-mcp-request.ts)
- [server/harness-mcp-token.ts](server/harness-mcp-token.ts)
- [server/host-lazy-claim.e2e.test.ts](server/host-lazy-claim.e2e.test.ts)
- [server/host/cloud-signed-host.ts](server/host/cloud-signed-host.ts)
- [server/kill-tree-linux.test.ts](server/kill-tree-linux.test.ts)
- [server/kill-tree.test.ts](server/kill-tree.test.ts)
- [server/oom-score.ts](server/oom-score.ts)
- [server/outside-lineage.e2e.test.ts](server/outside-lineage.e2e.test.ts)
- [server/procs.test.ts](server/procs.test.ts)
- [server/procs.ts](server/procs.ts)
- [server/routes/cloud-signed-box.test.ts](server/routes/cloud-signed-box.test.ts)
- [server/routes/cloud-signed-team-admin.test.ts](server/routes/cloud-signed-team-admin.test.ts)
- [server/routes/cloud-signed.ts](server/routes/cloud-signed.ts)
- [server/routes/own-mcp-http.test.ts](server/routes/own-mcp-http.test.ts)
- [server/surface-pins.e2e.test.ts](server/surface-pins.e2e.test.ts)
- [server/surface.test.ts](server/surface.test.ts)
- [server/surface.ts](server/surface.ts)

</details>



OpenMausBot provides multiple paths for agents to interact with graphical user interfaces and browser environments: **Local Computer Use** (macOS host or containerized Linux), **Cloud Boxes** (via `box.ascii.dev`), **Self-Hosted VPS**, **Connector Host Agents**, and the **Built-in Browser Engine** [server/surface.ts:1-12](). This parent section outlines the high-level architecture of these execution environments and links to detailed child pages.

## Computer Use Environments

The system supports distinct execution environments for computer-use tools, routing agent intents through standardized Model Context Protocol (MCP) tool surfaces:

| Environment | Substrate | Driver / Protocol | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Local macOS** | Host OS | `cua-driver` (Native Rust) [docs/computer-use-integration.md:14-15]() | Personal productivity, local files. |
| **Local VM** | Container (Linux) | `cua-driver` (Linux Wheel) [server/container-computer.ts:1-10]() | Isolated, reproducible sandboxes. |
| **Cloud Box** | `box.ascii.dev` | `boxAgent` / REST Proxy [server/bot-box/box.ts:1-15]() | Web automation, persistent cloud sessions. |
| **VPS** | Remote Docker Host | SSH + Docker Bridge [server/vps-computer.ts:1-10]() | Persistent, high-performance remote compute. |
| **Connector Host** | Remote Docker Host | Connector Node Agent [server/vps-computer.ts:1-10]() | Fleet orchestration, remote pool management. |

Sources: [server/bot-box/box.ts:1-15](), [server/container-computer.ts:1-10](), [docs/computer-use-integration.md:10-38]()

### Diagram: Cloud Box Architecture & Provisioning (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural Language Space: Cloud Box Provisioning"
        NL_PROV[""Provisioning Bot Cloud Sandbox""]
        NL_STATE[""Idempotent State Management""]
    end

    subgraph "Code Entity Space"
        BOX_TS[""server/bot-box/box.ts (BotBox / BoxRunner)""]
        PLAN_TS[""server/bot-box/plan.ts (planBox / bwrapArgs)""]
        BOAT_FILE[""server/boat.ts (provisionBox / joinBox)""]
    end

    NL_PROV --> BOAT_FILE
    BOAT_FILE --> BOX_TS
    BOX_TS --> PLAN_TS
```
Sources: [server/bot-box/box.ts:1-25](), [server/bot-box/plan.ts:1-35]()

## Box Lifecycle (`box.ts`)

Cloud Boxes provide a persistent, deterministic Linux environment for each bot via `box.ascii.dev` [server/bot-box/box.ts:1-10](). 

*   **Deterministic Provisioning**: Boxes are named using a hash of the bot identifier to prevent collisions across installations [server/bot-box/plan.ts:93-110]().
*   **State Management & Idempotency**: The harness handles `provisionBox`, `joinBox`, `sleepBox`, and `screenshotBox` with robust request locking and recovery journals [server/bot-box/box.ts:50-70]().
*   **Billing & Disks**: Stopping a Box pauses billing while preserving the underlying disk; joining a Box mints a fresh stream token [server/bot-box/box.ts:70-90]().

For complete details on provisioning idempotency, inventory management, trial handling, and delete journals, see **[Box Lifecycle (box.ts)](#5.1)**.

Sources: [server/bot-box/box.ts:1-90](), [server/bot-box/plan.ts:93-110]()

## Computer MCP Proxies & Bridges

Communication between agent drivers and computer substrates is mediated through structured MCP tool proxies [server/surface.ts:1-15]().

*   **Tool Surface**: Exposes native desktop interactions (clicking, typing, window inspection) through standardized JSON-RPC protocols [server/procs.ts:1-25]().
*   **Screen Frame Gate**: Controls screen capture streams, ensuring that raw frame access respects user permission states and platform display constraints [server/bot-box/box.ts:100-120]().

For complete information on tool schemas, local computer proxies, and screen frame routing, see **[Computer MCP Proxies & Bridges](#5.2)**.

### Diagram: MCP Proxy & Transport Architecture (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "Natural Language Space: Tool Execution & Gateway"
        NL_TOOL[""Agent Desktop Tool Routing""]
        NL_GATE[""Screen Frame Gate & Protocol""]
    end

    subgraph "Code Entity Space"
        COMP_PROXY[""server/computer-proxy.ts""]
        MCP_BRIDGE[""server/mcp-bridge.ts""]
        CUA_DRIVER[""electron/cua.mjs""]
    end

    NL_TOOL --> COMP_PROXY
    COMP_PROXY --> MCP_BRIDGE
    MCP_BRIDGE --> CUA_DRIVER
```
Sources: [server/surface.ts:1-20](), [server/procs.ts:1-25]()

## Local VM & Container Computer

For users seeking isolation without relying on a cloud subscription, OpenMausBot manages a local Linux desktop environment using Docker or Podman [docs/bot-box.md:1-20]().

*   **Image Management**: Reproducible container images are provisioned using verified layers bundled with the appropriate `cua-driver` version [docs/bot-box.md:20-40]().
*   **Isolation Policy**: Supports shared VMs or dedicated per-bot targets with restricted resource limits and secure user namespace sandboxing [docs/bot-box.md:40-60]().

For detailed information on container lifecycles, image layer versions, inventory leases, and UI controls, see **[Local VM & Container Computer](#5.3)**.

Sources: [server/bot-box/box.ts:30-60](), [docs/bot-box.md:1-60]()

## VPS Computer & Auto VM Claims

The VPS execution path allows users to bring their own Linux Virtual Private Server by connecting OpenMausBot to a remote Docker daemon over SSH [docs/bot-box.md:10-30]().

*   **SSH Tunneling**: Loopback ports are dynamically bound and forwarded to the remote container's display services [server/bot-box/box.ts:40-60]().
*   **Transparent Bridge**: `vps-container-mcp.ts` securely bridges MCP JSON-RPC bytes directly into the remote container via `docker exec` [docs/bot-box.md:20-50]().

For details on SSH alias validation, resource tuning, and computer waiting mechanisms, see **[VPS Computer & Auto VM Claims](#5.4)**.

Sources: [server/bot-box/box.ts:40-60](), [docs/bot-box.md:20-50]()

## Built-in Browser Engine

OpenMausBot includes native capabilities for browser automation and remote screen preview without requiring heavy external runtime installations [docs/bot-box.md:60-80]().

*   **Built-in Browser Engine**: Leverages Electron's underlying Chromium (`WebContentsView` pool) driven via `webContents.debugger` (CDP) for zero-install browser automation directly inside the chat interface [docs/bot-box.md:60-75]().
*   **Remote Desktop Preview**: Renders live remote screen frames (`CloudScreenPreview` and `remote-desktop-panel.tsx`) with conflict-resolution locks to prevent race conditions between human users and automated agents [server/surface.ts:50-80]().

For implementation specifics, packaging guidelines, and UI components, see **[Built-in Browser Engine](#5.5)** and **[Remote Desktop Preview & Screen Frames](#5.6)**.

Sources: [server/surface.ts:50-80](), [docs/bot-box.md:60-80]()

## Connector Host Agent (`connector/`)

The connector agent runs on self-hosted Docker infrastructure to bridge remote hosts into the OpenMausBot multi-tenant fleet. It exposes enrollment verbs, run loops, status probes, and secure heartbeats over `protocol.ts` to manage container lifecycles securely outside the primary harness.

For details on enrollment, jobs runners, self-updates, and seccomp health checks, see **[Connector Host Agent (connector/)](#5.7)**.

Sources: [server/bot-box/box.ts:1-20]()

---

# Page: Box Lifecycle (box.ts)

# Box Lifecycle (box.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/computers/cloud-and-vps.mdx](apps/docs/content/docs/computers/cloud-and-vps.mdx)
- [docs/bot-box.md](docs/bot-box.md)
- [docs/verification/group-local-vm.md](docs/verification/group-local-vm.md)
- [scripts/verify-group-vm.ts](scripts/verify-group-vm.ts)
- [server/auto-vm-claims.test.ts](server/auto-vm-claims.test.ts)
- [server/auto-vm-claims.ts](server/auto-vm-claims.ts)
- [server/boat-errors.test.ts](server/boat-errors.test.ts)
- [server/boat-included.e2e.test.ts](server/boat-included.e2e.test.ts)
- [server/boat-included.test.ts](server/boat-included.test.ts)
- [server/boat.ts](server/boat.ts)
- [server/bot-box/box-cleanup.linux.test.ts](server/bot-box/box-cleanup.linux.test.ts)
- [server/bot-box/box-probe.ts](server/bot-box/box-probe.ts)
- [server/bot-box/box.test.ts](server/bot-box/box.test.ts)
- [server/bot-box/box.ts](server/bot-box/box.ts)
- [server/bot-box/hardlink.linux.test.ts](server/bot-box/hardlink.linux.test.ts)
- [server/bot-box/hardlink.test.ts](server/bot-box/hardlink.test.ts)
- [server/bot-box/plan.test.ts](server/bot-box/plan.test.ts)
- [server/bot-box/plan.ts](server/bot-box/plan.ts)
- [server/bot-box/self-check.linux.test.ts](server/bot-box/self-check.linux.test.ts)
- [server/bot-box/self-check.ts](server/bot-box/self-check.ts)
- [server/cloud-computer-background.test.ts](server/cloud-computer-background.test.ts)
- [server/cloud-computer-background.ts](server/cloud-computer-background.ts)
- [server/cloud-computer-slow-start.e2e.test.ts](server/cloud-computer-slow-start.e2e.test.ts)
- [server/cloud-computer-tools.test.ts](server/cloud-computer-tools.test.ts)
- [server/cloud-computer-tools.ts](server/cloud-computer-tools.ts)
- [server/cloud-health.test.ts](server/cloud-health.test.ts)
- [server/cloud-health.ts](server/cloud-health.ts)
- [server/cloud-team-admin.e2e.test.ts](server/cloud-team-admin.e2e.test.ts)
- [server/cloud-team-admin.ts](server/cloud-team-admin.ts)
- [server/cloud-team.ts](server/cloud-team.ts)
- [server/control-client.test.ts](server/control-client.test.ts)
- [server/group-local-vm.e2e.test.ts](server/group-local-vm.e2e.test.ts)
- [server/host/cloud-signed-host.ts](server/host/cloud-signed-host.ts)
- [server/hosted-desktop.e2e.test.ts](server/hosted-desktop.e2e.test.ts)
- [server/kill-tree-linux.test.ts](server/kill-tree-linux.test.ts)
- [server/kill-tree.test.ts](server/kill-tree.test.ts)
- [server/oom-score.ts](server/oom-score.ts)
- [server/procs.test.ts](server/procs.test.ts)
- [server/procs.ts](server/procs.ts)
- [server/routes/cloud-signed-box.test.ts](server/routes/cloud-signed-box.test.ts)
- [server/routes/cloud-signed-team-admin.test.ts](server/routes/cloud-signed-team-admin.test.ts)
- [server/routes/cloud-signed.ts](server/routes/cloud-signed.ts)
- [server/testing/group-local-vm-hooks.mjs](server/testing/group-local-vm-hooks.mjs)

</details>



## Purpose and Scope
The `server/boat.ts` and `server/bot-box/box.ts` modules manage the lifecycle of cloud-based virtual environments and local sandboxed runtimes [server/boat.ts:1-10](), [server/bot-box/box.ts:1-10](). Each bot in OpenMausBot can be mapped to a persistent, deterministic cloud computer ("box") that provides a full Linux X11 desktop, or executed locally via bubblewrap (`bwrap`) isolation [server/bot-box/box.ts:1-15](). This module handles the transition between billing states (active vs. archived), provisioning of necessary tools, create idempotency, inventory, trials, delete journals, credential environments, and auto-vm claims coordination [server/boat.ts:60-177]().

Sources: [server/boat.ts:1-10](), [server/bot-box/box.ts:1-15]()

---

## Core Logic and Provisioning

The lifecycle revolves around ensuring a box exists for a specific bot and is bootstrapped with the necessary instrumentation for the `cloud-computer-tools` module to interact with the UI [server/boat.ts:60-120](), [server/cloud-computer-tools.ts:1-43]().

### Deterministic Naming & Scoping
To maintain persistence without local state mapping, boxes are named deterministically. Provider listings are account-wide; a hash of the durable local environment identifier is incorporated into every new name via a scoped prefix so another installation using the same account cannot mistake this installation's computers for abandoned ones [server/boat.ts:78-90]().

### Provisioning Flow & Idempotency
The provisioning routines ensure that a box is properly instantiated via the provider REST API (`boatFetch`), handling network timeouts, idempotent request retries, and state transitions (`init`, `provisioning`, `ready`, `idle`, `running`, `archived`) [server/boat.ts:60-156](). Stream tokens rotate on every state change and are never persisted [server/boat.ts:1-5]().

Sources: [server/boat.ts:60-156](), [server/cloud-computer-tools.ts:1-43]()

---

## Box Operations & Subsystems

| Subsystem / Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `provisionBox` / `boatFetch` | Ensures a box exists, wakes it if archived, and configures bootstrap commands. | Calls ready checks and mints fresh desktop stream URLs using `boatFetch` [server/boat.ts:139-149](). |
| `sleepBox` | Pauses billing while preserving disk state. | Sends archive requests to transition the sandbox to an `archived` state [server/boat.ts:60-65](). |
| `screenshotBox` / `screenshotBoat` | Captures high-res desktop panels from the cloud instance. | Uses downscaled X11 capture with configurable quality parameters via `screenshotBoat` [server/cloud-computer-tools.ts:18](). |
| Idempotency Journal (`boat-create-idempotency.ts`) | Recovers lost responses or network failures during creation. | Tracks create requests via atomic disk journals with file locks [server/boat.ts:19-27](). |
| Deletion Journal (`boat-delete-journal.ts`) | Prevents orphaned resources and billing leaks. | Fences deletions and tracks operation statuses (`bdop_...`) across module restarts [server/boat.ts:28-37](). |
| Auto-VM Claims (`server/auto-vm-claims.ts`) | Manages concurrent container/box leasing and lazy activation per thread generation. | Implements slot ownership, generation checks, and transient error retry mechanics. |

Sources: [server/boat.ts:19-37](), [server/cloud-computer-tools.ts:17-43]()

---

## Auto-VM Claims & Lazy Binding

The `server/auto-vm-claims.ts` utility coordinates auto-provisioning and leasing for cloud boxes and local VMs during turn execution. It ensures that resource claims are bound to specific thread generations and fail closed if contention or errors occur.

Diagram: "AutoVmClaimLifecycle" bridging natural language to code entities.

```mermaid
sequenceDiagram
    participant Turn as "TurnDispatch"
    participant Table as "AutoVmClaimTable"
    participant Slot as "AutoVmClaimSlot"
    participant Cloud as "boatFetch / Cloud Box API"

    Turn->>Table: "startAutoVmClaim(table, threadId, generation, call)"
    Table->>Slot: "Check slot owner & generation"
    Slot->>Cloud: "claim(call) (Bind, Lease, Boot)"
    alt Transient Network Failure
        Cloud--xSlot: "ECONNREFUSED / Timeout"
        Slot->>Slot: "Mark retryReason, allow retry up to MAX_CLAIM_ATTEMPTS"
    else Success
        Cloud-->>Slot: "Landed & Ready"
        Slot->>Slot: "Set claimed = true"
    end
```
Sources: [server/boat.ts:139-149]()

---

## Box Lifecycle State Machine

This diagram illustrates the transitions between states managed by box routines and provider APIs.

```mermaid
stateDiagram-v2
    state "findBox" as FB
    state "provisionBox" as PB
    state "waitReady" as WR
    state "Active" as ACT
    state "sleepBox" as SB

    [*] --> FB
    FB --> PB: "NotFound"
    FB --> WR: "FoundArchivedOrIdle"
    
    state PB {
        "POST /sandboxes" --> "PATCH Name"
        "PATCH Name" --> WR
    }

    state WR {
        "State: Archived" --> "POST /resume"
        "POST /resume" --> "State: Idle"
        "State: Idle" --> "bootstrapCommand"
    }

    WR --> ACT: "BootstrapSuccess"
    ACT --> SB: "UserPauseOrTimeout"
    SB --> "POST /archive"
    "POST /archive" --> [*]
```
Sources: [server/boat.ts:60-77]()

---

## Interaction: Provisioning & Idempotency Flow

This diagram bridges the Natural Language Space (Provision intent) to the Code Entity Space (`server/boat.ts` and associated idempotency modules).

```mermaid
sequenceDiagram
    participant UI as "Settings / Bot Provisioning"
    participant BoatMod as "server/boat.ts"
    participant Journal as "adoptResolvedBoat / beginBoatCreate"
    participant API as "boatFetch REST API"

    UI->>BoatMod: "provisionBox(cfg, botId, name)"
    BoatMod->>Journal: "beginBoatCreate(botId, idempotencyKey)"
    Journal->>Journal: "Write box-create-requests.json atomically"
    BoatMod->>API: "boatFetch(cfg, /sandboxes, POST)"
    alt Lost Response / Network Error
        API--xBoatMod: "Connection Drop / 5xx"
        BoatMod->>Journal: "Record failure, retain idempotencyKey"
        BoatMod->>API: "Retry boatFetch with same key"
    end
    API-->>BoatMod: "201 Created (Sandbox Object)"
    BoatMod->>Journal: "resolveBoatCreate(idempotencyKey, boxId)"
    BoatMod->>API: "boatFetch(cfg, /sandboxes/{id}, PATCH)"
    API-->>BoatMod: "Ready / Idle State Confirmed"
```
Sources: [server/boat.ts:19-37](), [server/boat.ts:139-156]()

---

# Page: Computer MCP Proxies & Bridges

# Computer MCP Proxies & Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom-mcp-servers.md](docs/custom-mcp-servers.md)
- [server/cloud-computer-files.test.ts](server/cloud-computer-files.test.ts)
- [server/cloud-computer-files.ts](server/cloud-computer-files.ts)
- [server/cloud-computer-lazy.e2e.test.ts](server/cloud-computer-lazy.e2e.test.ts)
- [server/cloud-team-gateway-mcp.e2e.test.ts](server/cloud-team-gateway-mcp.e2e.test.ts)
- [server/desktop-updates.e2e.test.ts](server/desktop-updates.e2e.test.ts)
- [server/drivers/turn-mcp.test.ts](server/drivers/turn-mcp.test.ts)
- [server/drivers/turn-mcp.ts](server/drivers/turn-mcp.ts)
- [server/harness-budget.ts](server/harness-budget.ts)
- [server/harness-mcp-proxy.test.ts](server/harness-mcp-proxy.test.ts)
- [server/harness-mcp-proxy.ts](server/harness-mcp-proxy.ts)
- [server/harness-mcp-request.ts](server/harness-mcp-request.ts)
- [server/harness-mcp-token.ts](server/harness-mcp-token.ts)
- [server/host-lazy-claim.e2e.test.ts](server/host-lazy-claim.e2e.test.ts)
- [server/host/mcp-config.ts](server/host/mcp-config.ts)
- [server/mcp-gate-config.test.ts](server/mcp-gate-config.test.ts)
- [server/mcp-gate-config.ts](server/mcp-gate-config.ts)
- [server/mcp-gate.test.ts](server/mcp-gate.test.ts)
- [server/mcp-gate.ts](server/mcp-gate.ts)
- [server/mcp-http-framing.test.ts](server/mcp-http-framing.test.ts)
- [server/mcp-http.ts](server/mcp-http.ts)
- [server/mcp-probe.test.ts](server/mcp-probe.test.ts)
- [server/mcp-probe.ts](server/mcp-probe.ts)
- [server/mcp-registry.test.ts](server/mcp-registry.test.ts)
- [server/mcp-registry.ts](server/mcp-registry.ts)
- [server/mcp-remote-proxy.test.ts](server/mcp-remote-proxy.test.ts)
- [server/mcp-remote-proxy.ts](server/mcp-remote-proxy.ts)
- [server/mcp-trim.test.ts](server/mcp-trim.test.ts)
- [server/mcp-trim.ts](server/mcp-trim.ts)
- [server/outside-lineage.e2e.test.ts](server/outside-lineage.e2e.test.ts)
- [server/routes/mcp-servers.test.ts](server/routes/mcp-servers.test.ts)
- [server/routes/mcp-servers.ts](server/routes/mcp-servers.ts)
- [server/routes/own-mcp-http.test.ts](server/routes/own-mcp-http.test.ts)
- [server/surface-pins.e2e.test.ts](server/surface-pins.e2e.test.ts)
- [server/surface.test.ts](server/surface.test.ts)
- [server/surface.ts](server/surface.ts)
- [server/testing/fake-http-mcp-server.ts](server/testing/fake-http-mcp-server.ts)
- [src/components/McpServersPanel.add.test.ts](src/components/McpServersPanel.add.test.ts)
- [src/components/McpServersPanel.test.ts](src/components/McpServersPanel.test.ts)
- [src/components/McpServersPanel.tsx](src/components/McpServersPanel.tsx)
- [src/components/mcp-draft.ts](src/components/mcp-draft.ts)

</details>



## Overview and Scope

This page details the Model Context Protocol (MCP) transport proxies, stdio bridges, schema normalizers, result trimming/spilling mechanisms, and gating logic that connect AI model drivers to local, virtualized, and remote computer-use environments in OpenMausBot. 

The architecture bridges external agent processes with host desktops, Local VMs, and Bring-Your-Own (BYO) VPS instances through transparent JSON-RPC streams running over `stdio` [server/mcp-bridge.ts:1-17](). Several core mechanisms protect and shape these streams:
1. **Liveness & Inactivity Watchdogs**: Prevent silent freezes over congested or dropped socket connections [server/mcp-bridge.ts:22-41]().
2. **MCP Gate & Result Spilling (`mcp-gate.ts`)**: Intercepts tool execution to enforce size budgets, saving large payloads to secure local spill directories and exposing queryable handles [server/mcp-gate.ts:116-145]().
3. **Schema Normalization**: Rewrites complex root types in MCP `tools/list` responses so strict LLM providers (OpenAI, xAI, Bedrock, Kimi) do not reject non-object roots [server/mcp-tool-schema.ts:1-40]().
4. **Who-Is-Driving Gates**: Intercepts `tools/call` requests when a human user is interacting with the host desktop, preventing tool contention [server/mcp-bridge.ts:149-184]().

Sources: [server/mcp-bridge.ts:1-41](), [server/mcp-gate.ts:116-145](), [server/mcp-tool-schema.ts:1-40]()

---

## MCP Stdio Bridge & Watchdog (`mcp-bridge.ts`)

The shared stdio bridge (`server/mcp-bridge.ts`) acts as a near-transparent conduit (`bytes in, bytes out`) with deliberate near-side exceptions for protocol compatibility [server/mcp-bridge.ts:1-17]().

### Key Bridge Responsibilities
- **`ping` Handling**: Intercepts `ping` MCP methods locally because legacy drivers (such as bundled `cua-driver` versions prior to `v0.22.1`) do not implement `ping` and would return error `-32601` [server/mcp-bridge.ts:193-197]().
- **Line Splitting**: Uses `createLineSplitter()` to buffer incoming byte streams into complete newline-terminated JSON-RPC frames, ensuring inspections and injections occur only at safe line boundaries [server/mcp-bridge.ts:124-146]().
- **Drain-Safe Exit**: Avoids abrupt process termination via bare `process.exit()` in close/error handlers, which would truncate buffered stdout frames. Instead, it sets `exitCode` and unpipes streams [server/mcp-bridge.ts:1-17]().

### Dead-Transport Watchdog & Liveness Probes
For remote or containerized transports prone to silent network partitions (such as Docker SSH connections), `createInactivityWatchdog()` monitors bridge silence [server/mcp-bridge.ts:47-93](). 

**Diagram: Watchdog Liveness Flow**
```mermaid
sequenceDiagram
    participant B as "BridgeProcess"
    participant W as "createInactivityWatchdog"
    participant P as "runLivenessProbe"
    participant D as "DockerDaemon"

    Note over B,W: "BRIDGE_INACTIVITY_MS elapsed without traffic"
    W->>P: "runLivenessProbe()"
    P->>D: "docker version --format"
    alt "Probe Exits 0 (Alive)"
        D-->>P: "Server Version OK"
        P-->>W: "alive = true"
        Note over W: "Window re-armed"
    else "Probe Fails / Times out (Dead)"
        D-->>P: "Connection Refused / Timeout"
        P-->>W: "alive = false"
        W->>B: "onDead() -> Terminate Session"
    end
```
Sources: [server/mcp-bridge.ts:19-93](), [server/mcp-bridge.test.ts:31-130]()

---

## Container & VPS MCP Bridges

Execution environments outside the host process run specialized wrapper scripts that configure container runtimes before invoking the core bridge logic [server/container-mcp.ts:1-5](), [server/vps-container-mcp.ts:1-6]().

### Local VM Container Bridge (`container-mcp.ts`)
The Local VM bridge executes the bundled `cua-driver` inside a managed container using runtime execution helpers [server/container-mcp.ts:1-26](). It maps standard environment variables (`HOME`, `DISPLAY`, `CUA_DRIVER_INSTALL_CHANNEL`) and connects directly to the container socket [server/container-mcp.ts:1-26](). Because communication occurs over local daemon sockets that fail fast, the inactivity watchdog liveness probe is omitted [server/container-mcp.ts:1-26]().

### VPS Container Bridge (`vps-container-mcp.ts`)
The VPS bridge targets remote Docker instances accessed via SSH [server/vps-container-mcp.ts:1-17](). Because SSH connection drops can silently wedge stdin/stdout pipes, `vps-container-mcp.ts` supplies an explicit `liveness` probe executing `docker version` [server/vps-container-mcp.ts:24-31](). Control security tokens (`OMB_CONTROL_TOKEN`) are passed strictly via environment variables rather than command-line arguments to prevent leakage via `ps` process table inspections [server/vps-container-mcp.ts:19-22]().

**Diagram: Natural Language to Container Transport Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["UserPrompt: 'Click browser settings on VPS'"] --> AG["AgentDriver (claude.ts/acp)"]
    end

    subgraph "CodeEntitySpace"
        AG -->|MCP JSON-RPC over stdio| MB["server/mcp-bridge.ts"]
        MB -->|Spawns| VCM["server/vps-container-mcp.ts"]
        VCM -->|Executes| DOCKER["docker exec -i ssh://vps"]
        DOCKER -->|Talks to| CUA["cua-driver mcp --socket"]
    end

    style NL fill:none,stroke:#000,stroke-width:1px
    style AG fill:none,stroke:#000,stroke-width:1px
    style MB fill:none,stroke:#000,stroke-width:1px
    style VCM fill:none,stroke:#000,stroke-width:1px
    style DOCKER fill:none,stroke:#000,stroke-width:1px
    style CUA fill:none,stroke:#000,stroke-width:1px
```
Sources: [server/container-mcp.ts:1-26](), [server/vps-container-mcp.ts:1-31]()

---

## MCP Gate, Trimming & Result Spilling (`mcp-gate.ts`, `mcp-trim.ts`)

The MCP gate proxy (`server/mcp-gate.ts`) wraps upstream MCP servers to protect LLM context windows from flooding.

### Spilling and Result Stores
- **`spill()`**: When a tool result exceeds size limits, `mcp-gate.ts` writes the full payload into a secure local directory (`OMB_GATE_SPILL_DIR`, chmod `0700`) with a strict lifespan (`SPILL_MAX_AGE_MS`), returning a truncated summary and file path [server/mcp-gate.ts:133-145]().
- **`ResultStore`**: Maintains structured query state for large tool outputs, allowing models to invoke query tools (`query_result`) against cached JSON objects rather than re-reading raw text [server/mcp-gate.ts:116-131]().

**Diagram: Natural Language to Gating & Trimming Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["UserPrompt: 'Dump massive system log via MCP tool'"] --> MODEL["LLMModelProvider"]
    end

    subgraph "CodeEntitySpace"
        MODEL -->|tools/call request| GATE["server/mcp-gate.ts"]
        GATE -->|Delegates to| UPSTREAM["Upstream MCP Server"]
        UPSTREAM -->|Large JSON payload| GATE
        GATE -->|Exceeds Budget| TRIM["server/mcp-trim.ts"]
        TRIM -->|Stores full content| SPILL["ResultStore / spillDir()"]
        SPILL -->|Returns summary + handle| MODEL
    end

    style PROMPT fill:none,stroke:#000,stroke-width:1px
    style MODEL fill:none,stroke:#000,stroke-width:1px
    style GATE fill:none,stroke:#000,stroke-width:1px
    style UPSTREAM fill:none,stroke:#000,stroke-width:1px
    style TRIM fill:none,stroke:#000,stroke-width:1px
    style SPILL fill:none,stroke:#000,stroke-width:1px
```
Sources: [server/mcp-gate.ts:1-162](), [server/mcp-trim.ts:1-50]()

---

## Tool Schema Normalization (`mcp-tool-schema.ts`)

Certain MCP server implementations define tool input schemas with complex root combinators like `anyOf` or `oneOf` [server/mcp-tool-schema.test.ts:5-43](). Strict LLM providers (OpenAI, xAI, Bedrock, Kimi) reject schemas whose roots are not plain JSON objects, which would otherwise abort the entire agent turn [server/mcp-bridge.ts:12-16]().

### Normalization Logic
- **`providerSafeInputSchema(schema)`**: Inspects input schemas and hoists or flattens root `anyOf`, `oneOf`, or `allOf` combinators into a compliant `type: "object"` root while preserving sub-properties and shared requirements [server/mcp-tool-schema.ts:1-88]().
- **`createToolListNormalizer()`**: Observes outgoing `tools/list` requests and intercepts corresponding responses, rewriting tool definitions on the fly before they reach model providers [server/mcp-tool-schema.test.ts:125-150]().

Sources: [server/mcp-tool-schema.ts:1-95](), [server/mcp-tool-schema.test.ts:1-153]()

---

## Gate Interceptors, Who-Is-Driving & Screen Frame Gates

### Who-Is-Driving Gate (`mcp-bridge.ts`)
When the opt-in `gate` configuration is enabled on the bridge, every incoming `tools/call` JSON-RPC frame triggers an asynchronous HTTP check against the local control endpoint (`isHeld()`) [server/mcp-bridge.ts:149-184](). If the user is actively operating the local mouse or keyboard, the tool call is intercepted and answered immediately with a standard refusal message (`CONTROL_REFUSAL_PLAIN`), preventing race conditions between human and machine [server/mcp-bridge.ts:149-184](). Non-call frames (`tools/list`, `initialize`, notifications) pass through untouched [server/mcp-bridge.ts:165-168]().

### Screen Frame Settlement Gate (`screen-frame-gate.ts`)
Post-turn screenshot capture is governed by `screen-frame-gate.ts` to prevent redundant captures and ensure screenshots reflect meaningful visual changes.

- **`screenTouchingTool(toolName)`**: Determines whether an executed tool actually interacted with the screen (e.g., `click`, `screenshot`, `browser_navigate`) versus read-only queries.
- **`settledFrameIsNews(shownFrameHash, png)`**: Computes a SHA-256 hash over the base64-encoded PNG to verify whether the ending screen state differs from the frame already visible in the transcript.

Sources: [server/mcp-bridge.ts:137-182](), [server/mcp-gate.ts:1-50]()

---

# Page: Local VM & Container Computer

# Local VM & Container Computer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/index.mdx](apps/docs/content/docs/connected-apps/index.mdx)
- [docs/byo-vps.md](docs/byo-vps.md)
- [docs/verification/podman-firefox.md](docs/verification/podman-firefox.md)
- [docs/verification/vps-recovery.md](docs/verification/vps-recovery.md)
- [scripts/testing/firefox-sandbox.py](scripts/testing/firefox-sandbox.py)
- [scripts/verify-podman-firefox.ts](scripts/verify-podman-firefox.ts)
- [server/cloud-backend.test.ts](server/cloud-backend.test.ts)
- [server/cloud-backend.ts](server/cloud-backend.ts)
- [server/container-computer.test.ts](server/container-computer.test.ts)
- [server/container-computer.ts](server/container-computer.ts)
- [server/local-vm-lease.test.ts](server/local-vm-lease.test.ts)
- [server/local-vm-lease.ts](server/local-vm-lease.ts)
- [server/routes/bot-patch.test.ts](server/routes/bot-patch.test.ts)
- [server/routes/bot-patch.ts](server/routes/bot-patch.ts)
- [server/routes/computers.ts](server/routes/computers.ts)
- [server/vps-command.ts](server/vps-command.ts)
- [server/vps-computer.runner.test.ts](server/vps-computer.runner.test.ts)
- [server/vps-computer.test.ts](server/vps-computer.test.ts)
- [server/vps-computer.ts](server/vps-computer.ts)
- [server/vps-container-mcp.test.ts](server/vps-container-mcp.test.ts)
- [server/vps-container-mcp.ts](server/vps-container-mcp.ts)
- [server/vps-hints.ts](server/vps-hints.ts)
- [server/vps-inventory.test.ts](server/vps-inventory.test.ts)
- [server/vps-routing.test.ts](server/vps-routing.test.ts)
- [server/vps-ssh-init.test.ts](server/vps-ssh-init.test.ts)
- [server/vps-ssh.test.ts](server/vps-ssh.test.ts)
- [server/vps-ssh.ts](server/vps-ssh.ts)
- [src/components/ComputerPanel.simple.test.ts](src/components/ComputerPanel.simple.test.ts)
- [src/components/ComputerPanel.tsx](src/components/ComputerPanel.tsx)
- [src/components/LinuxLocalControl.tsx](src/components/LinuxLocalControl.tsx)
- [src/components/LocalComputerSection.test.ts](src/components/LocalComputerSection.test.ts)
- [src/components/LocalComputerSection.tsx](src/components/LocalComputerSection.tsx)
- [src/components/VpsComputersCard.tsx](src/components/VpsComputersCard.tsx)
- [src/components/WorksOnGrid.tsx](src/components/WorksOnGrid.tsx)
- [src/components/bot-settings/AccessSection.test.ts](src/components/bot-settings/AccessSection.test.ts)
- [src/components/bot-settings/AccessSection.tsx](src/components/bot-settings/AccessSection.tsx)
- [src/components/bot-settings/useBotSettingsDerived.ts](src/components/bot-settings/useBotSettingsDerived.ts)
- [src/lib/local-computer.test.ts](src/lib/local-computer.test.ts)
- [src/lib/local-computer.ts](src/lib/local-computer.ts)
- [src/state/bot-patch-queue.test.ts](src/state/bot-patch-queue.test.ts)
- [src/state/bot-patch-queue.ts](src/state/bot-patch-queue.ts)

</details>



The Local VM system provides a containerized Linux desktop environment running locally on the host machine via Docker or Podman. While host macOS/Windows native integrations use native drivers, the Local VM pattern creates an isolated sandbox container for automated browser work and execution tasks [server/container-computer.ts:1-7](). OpenMausBot manages the container sandbox boundary, workspace persistence, and idle timers, while desktop automation commands are executed by `cua-driver` inside the container [server/container-computer.ts:1-7]().

## Overview and Architecture

OpenMausBot handles container lifecycle orchestration, image building, and viewer proxy configuration, delegating interaction primitives to the embedded `cua-driver` MCP server [server/container-computer.ts:1-7]().

### System Entity Mapping

The following diagram bridges architectural concepts to their specific code entities and file paths in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_TARGET["Local VM Target Configuration"]
        NL_LEASE["Ownership Lease & Serialization"]
        NL_IDLE["Idle Suspension & Recycling"]
    end

    subgraph "CodeEntitySpace"
        CE_TARGET["LocalVmTarget / perBotLocalVmTarget() \n server/container-computer.ts"]
        CE_LEASE["LocalVmLease / LocalVmLeasePool \n server/local-vm-lease.ts"]
        CE_IDLE["LocalVmIdleTimer \n server/local-vm-idle.ts"]
    end

    NL_TARGET --- CE_TARGET
    NL_LEASE --- CE_LEASE
    NL_IDLE --- CE_IDLE
```
Sources: [server/container-computer.ts:56-94](), [server/local-vm-lease.ts:11-68]()

## Image & Container Lifecycle & Layer Versions

The Local VM runs a multi-architecture derivative of the Cua XFCE desktop image [server/container-computer.ts:25-35]().

### Image Preparation & Layer Versions
The backend builds a container image using a dynamically generated Dockerfile (`managedImageDockerfile()`) that pins specific Python wheel distributions of the `cua-driver` with verified SHA-256 integrity checks across `x86_64` and `aarch64` architectures [server/container-computer.ts:105-142]().
*   `CUA_DRIVER_VERSION`: Set to `"0.37.0"` [server/container-computer.ts:25]().
*   `IMAGE_LAYER_VERSION`: Set to `"8"`, incrementing when container environment structures or drivers require a clean rebuild [server/container-computer.ts:33]().
*   `BASE_IMAGE`: Pinned to the official multi-architecture Cua XFCE manifest digest (`sha256:274eb636f5cf3fc58f705916ee72b7a701270b3877369d08533a385c5325be9b`) [server/container-computer.ts:28-29]().
*   **Defective Base Image Check**: The builder checks for defective upstream base images featuring zero-byte OpenSSL libraries (`libssl.so.3` or `libcrypto.so.3`) on ARM64/x86_64, aborting early with a descriptive explanation [server/container-computer.ts:128-133]().

### Deployment Modes
The engine supports distinct target modes via `LocalVmTarget` [server/container-computer.ts:56-94]():
1.  **Shared Mode**: Uses a singleton target (`SHARED_LOCAL_VM_TARGET`), naming the container `openmausbot-computer` with a fixed host viewer port (`6080`) [server/container-computer.ts:64-70]().
2.  **Per-Bot Mode**: Derives isolated container names and workspace directories (`perBotLocalVmTarget()`) using a SHA-256 digest of the bot ID (`botId`), allocating ephemeral ports per sandbox [server/container-computer.ts:73-83]().
3.  **Pool Mode**: Allocates numbered container seats (`poolLocalVmTarget()`) for pooled execution [server/container-computer.ts:86-94]().

### Lifecycle Flow

```mermaid
sequenceDiagram
    participant UI as "LocalComputerSection.tsx"
    participant API as "/api/local-computer"
    participant S as "container-computer.ts"
    participant R as "Podman/Docker"

    UI->>API: "POST /run"
    API->>S: "containerComputerAction('run')"
    S->>S: "managedImageDockerfile()"
    S->>R: "podman build -t IMAGE"
    S->>R: "podman run --name openmausbot-computer"
    R-->>S: "Container Started"
    S->>S: "Readiness Probe (Screenshot)"
    S-->>UI: "Status: Ready"
```
Sources: [server/container-computer.ts:25-142](), [src/components/LocalComputerSection.tsx:25-63]()

## Local-VM Lease, Idle & Inventory

To prevent race conditions during concurrent agent turns and avoid resource leakage, the harness manages execution leases and automated idle suspension.

*   **Lease Enforcement**: Turns obtain a lease via `LocalVmLease` / `LocalVmLeasePool` before executing container commands, periodically invoking renewal hooks (`touch()`) to prevent expiration [server/local-vm-lease.ts:11-68]().
*   **Idle Suspension**: The `LocalVmIdleTimer` monitors activity and triggers automatic container stopping or recycling after configured idle thresholds elapse [server/routes/computers.ts:18-58]().
*   **Inventory API**: The endpoint `/api/local-computer/instances` exposes inventory structures (`LocalVmInventoryInstance`) detailing container health, operational mode, and active bot linkages [src/components/LocalComputerSection.tsx:65-81]().

Sources: [server/local-vm-lease.ts:11-68](), [server/routes/computers.ts:18-62](), [src/components/LocalComputerSection.tsx:65-81]()

## Podman Firefox Verification & Security Hardening

Container security profiles are strictly isolated while ensuring browser automation tools operate correctly.

### Security Controls & Seccomp Fix
*   **Hardened Runtimes**: Containers run with restrictive capability drops, private IPC namespaces, and strict process limits (`PidsLimit: 512`) [server/container-computer.test.ts:97-110]().
*   **Podman Firefox Sandbox Fix**: Podman's default seccomp profile gates `chroot` on `SYS_CHROOT`. Because Firefox relies on `chroot` during startup to enforce its internal content-process Linux sandbox, managed Podman desktops explicitly retain `SYS_CHROOT` alongside `SETUID` and `SETGID` [docs/verification/podman-firefox.md:3-6]().
*   **Verification Harness**: The automated test script `scripts/verify-podman-firefox.ts` spins up disposable containers, launches headless Firefox instances, runs Marionette-based Python probes (`scripts/testing/firefox-sandbox.py`) to verify effective sandbox levels, and outputs validation receipts (`receipt.json`) [docs/verification/podman-firefox.md:24-44](), [scripts/verify-podman-firefox.ts:1-75]().

Sources: [docs/verification/podman-firefox.md:1-54](), [scripts/verify-podman-firefox.ts:1-75]()

## UI Integration

The frontend management interface is implemented in `LocalComputerSection.tsx`, cooperating with helper utilities in `src/lib/local-computer.ts` [src/components/LocalComputerSection.tsx:1-24](), [src/lib/local-computer.ts:1-171]().

### UI Component Mapping

The following diagram associates the user-facing settings panels with their supporting code files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_SECTION["Local Computer Settings Section"]
        UI_SELECT["Computer Selectability & Fallbacks"]
        UI_INVENTORY["Local VM & Cloud Inventory Cards"]
    end

    subgraph "CodeEntitySpace"
        CE_SECTION["LocalComputerSection.tsx \n src/components/LocalComputerSection.tsx"]
        CE_HELPERS["local-computer.ts \n src/lib/local-computer.ts"]
        CE_CARD["LocalVmInventoryCard / VpsComputersCard \n src/components/LocalComputerSection.tsx"]
    end

    UI_SECTION --- CE_SECTION
    UI_SELECT --- CE_HELPERS
    UI_INVENTORY --- CE_CARD
```
Sources: [src/components/LocalComputerSection.tsx:1-198](), [src/lib/local-computer.ts:1-171]()

*   **Status & Health Display**: Displays runtime availability, container states (`running`, `stopped`, `missing`), and target paths [src/components/LocalComputerSection.tsx:25-63]().
*   **Lifecycle Actions**: Exposes buttons for `pull`, `run`, `start`, `stop`, `remove`, and `recreate` [src/components/LocalComputerSection.tsx:25-60]().
*   **Workspace Preservation Guard**: When deleting or recreating a Local VM, Firefox profiles and durable user data are preserved by relocating them into the persistent workspace folder prior to container removal [server/routes/computers.ts:33-37]().

Sources: [src/components/LocalComputerSection.tsx:1-198](), [server/routes/computers.ts:33-37]()

---

# Page: VPS Computer & Auto VM Claims

# VPS Computer & Auto VM Claims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/computers/cloud-and-vps.mdx](apps/docs/content/docs/computers/cloud-and-vps.mdx)
- [docs/byo-vps.md](docs/byo-vps.md)
- [docs/verification/computer-wait.md](docs/verification/computer-wait.md)
- [docs/verification/group-local-vm.md](docs/verification/group-local-vm.md)
- [docs/verification/podman-firefox.md](docs/verification/podman-firefox.md)
- [docs/verification/vps-recovery.md](docs/verification/vps-recovery.md)
- [scripts/testing/firefox-sandbox.py](scripts/testing/firefox-sandbox.py)
- [scripts/verify-group-vm.ts](scripts/verify-group-vm.ts)
- [scripts/verify-podman-firefox.ts](scripts/verify-podman-firefox.ts)
- [server/auto-vm-claims.test.ts](server/auto-vm-claims.test.ts)
- [server/auto-vm-claims.ts](server/auto-vm-claims.ts)
- [server/boat-errors.test.ts](server/boat-errors.test.ts)
- [server/boat-included.e2e.test.ts](server/boat-included.e2e.test.ts)
- [server/boat-included.test.ts](server/boat-included.test.ts)
- [server/boat.ts](server/boat.ts)
- [server/cloud-backend.test.ts](server/cloud-backend.test.ts)
- [server/cloud-backend.ts](server/cloud-backend.ts)
- [server/cloud-computer-background.test.ts](server/cloud-computer-background.test.ts)
- [server/cloud-computer-background.ts](server/cloud-computer-background.ts)
- [server/cloud-computer-slow-start.e2e.test.ts](server/cloud-computer-slow-start.e2e.test.ts)
- [server/cloud-computer-tools.test.ts](server/cloud-computer-tools.test.ts)
- [server/cloud-computer-tools.ts](server/cloud-computer-tools.ts)
- [server/computer-wait.test.ts](server/computer-wait.test.ts)
- [server/computer-wait.ts](server/computer-wait.ts)
- [server/container-computer.test.ts](server/container-computer.test.ts)
- [server/container-computer.ts](server/container-computer.ts)
- [server/control-client.test.ts](server/control-client.test.ts)
- [server/desktop-computer.test.ts](server/desktop-computer.test.ts)
- [server/group-local-vm.e2e.test.ts](server/group-local-vm.e2e.test.ts)
- [server/hosted-desktop.e2e.test.ts](server/hosted-desktop.e2e.test.ts)
- [server/local-vm-lease.test.ts](server/local-vm-lease.test.ts)
- [server/local-vm-lease.ts](server/local-vm-lease.ts)
- [server/managed-desktop-cleanup.test.ts](server/managed-desktop-cleanup.test.ts)
- [server/routes/bot-patch.test.ts](server/routes/bot-patch.test.ts)
- [server/routes/bot-patch.ts](server/routes/bot-patch.ts)
- [server/routes/computers.ts](server/routes/computers.ts)
- [server/testing/group-local-vm-hooks.mjs](server/testing/group-local-vm-hooks.mjs)
- [server/thread-events.test.ts](server/thread-events.test.ts)
- [server/thread-events.ts](server/thread-events.ts)
- [server/turn-continuation.test.ts](server/turn-continuation.test.ts)
- [server/turn-continuation.ts](server/turn-continuation.ts)
- [server/turn-outcome.test.ts](server/turn-outcome.test.ts)
- [server/turn-outcome.ts](server/turn-outcome.ts)
- [server/turn-resources.test.ts](server/turn-resources.test.ts)
- [server/turn-resources.ts](server/turn-resources.ts)
- [server/vps-command.ts](server/vps-command.ts)
- [server/vps-computer.runner.test.ts](server/vps-computer.runner.test.ts)
- [server/vps-computer.test.ts](server/vps-computer.test.ts)
- [server/vps-computer.ts](server/vps-computer.ts)
- [server/vps-container-mcp.test.ts](server/vps-container-mcp.test.ts)
- [server/vps-container-mcp.ts](server/vps-container-mcp.ts)
- [server/vps-hints.ts](server/vps-hints.ts)
- [server/vps-inventory.test.ts](server/vps-inventory.test.ts)
- [server/vps-routing.test.ts](server/vps-routing.test.ts)
- [server/vps-ssh-init.test.ts](server/vps-ssh-init.test.ts)
- [server/vps-ssh.test.ts](server/vps-ssh.test.ts)
- [server/vps-ssh.ts](server/vps-ssh.ts)
- [shared/runtime-events.ts](shared/runtime-events.ts)
- [src/components/LocalComputerSection.test.ts](src/components/LocalComputerSection.test.ts)
- [src/components/LocalComputerSection.tsx](src/components/LocalComputerSection.tsx)
- [src/components/VpsComputersCard.tsx](src/components/VpsComputersCard.tsx)
- [src/lib/inspector.test.ts](src/lib/inspector.test.ts)
- [src/lib/inspector.ts](src/lib/inspector.ts)

</details>



## Purpose and Scope
This page details the Virtual Private Server (VPS) Computer subsystem (`server/vps-computer.ts`, `server/vps-ssh.ts`, `server/turn-resources.ts`, `server/auto-vm-claims.ts`, `server/computer-wait.ts`, and `docs/byo-vps.md`), which enables OpenMausBot to run isolated Cua-backed agent desktop containers on user-owned Linux servers via SSH transport.

---

## 1. BYO-VPS Architecture & Principles

OpenMausBot turns a Linux server you already own into a bot's computer [docs/byo-vps.md:3-7](). The agent harness process remains local, while Docker's SSH transport reaches the remote daemon, executing operations inside a managed, hardened Cua container [server/vps-computer.ts:1-3](), [docs/byo-vps.md:3-7]().

Key architectural guarantees include:
- **No Public Ports:** Managed containers run without published ports. Live views access the container's private bridge address through SSH loopback tunnels [docs/byo-vps.md:15-20,95-97]().
- **Zero Credential Storage:** OpenMausBot stores no SSH keys or passphrases, relying entirely on local SSH configuration files (`~/.ssh/config`) [docs/byo-vps.md:6-7,100-104]().
- **Turn Activation Control:** `vpsStartsForTurn()` determines whether a turn may prepare or start the VPS container rather than only reusing an already running instance [server/vps-computer.ts:112-116]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:HarnessControl"
        A["HarnessServer"] --> B["vpsStartsForTurn()"]
        A --> C["TurnResources"]
        A --> D["startAutoVmClaim()"]
    end

    subgraph "CodeEntitySpace:TransportLayer"
        D -- "docker exec -i" --> E["prepareVpsSsh()"]
        E -- "-F ssh_config" --> F["RemoteDockerDaemon"]
    end

    subgraph "Remote VPS Host"
        F --> G["vpsContainerName()"]
        G --> H["cua-driver (MCP)"]
        G --> I["noVNC :6901"]
    end
```
*Sources: [server/vps-computer.ts:1-3](), [server/vps-ssh.ts:1-35](), [docs/byo-vps.md:3-8]*

---

## 2. SSH Multiplexing & Connection Sharing

Because every bot operation translates to a `docker exec` command over SSH, multiplexing prevents connection overhead and high latency [docs/byo-vps.md:36-62](). The module managed under `vps-ssh.ts` handles connection sharing and configuration generation [server/vps-ssh.ts:1-28]().

### Configuration & Shim Generation
The application establishes connection sharing and fail-fast timeouts by generating an isolated `ssh_config` file under `~/.openmausbot/ssh/`. This config includes the user's base file first and appends `ControlMaster`, `ControlPersist`, keepalives, and connect timeouts [docs/byo-vps.md:36-45]().

- **`prepareVpsSsh()`**: Detects the platform (bypassing on Windows where OpenSSH lacks sharing support) and provisions a secure directory structure with correct permissions (`0700` for directories, `0600` for configs), alongside a shim `ssh` executable targeting the generated configuration [server/vps-ssh.ts:11-35]().
- **Fail-Fast Parameters**: Injects `ServerAliveInterval 15`, `ServerAliveCountMax 3`, and `ConnectTimeout 10` to ensure a dropped VPS fails fast instead of hanging active agent turns [docs/byo-vps.md:56-65]().

*Sources: [server/vps-ssh.ts:1-35](), [docs/byo-vps.md:36-65]*

---

## 3. Container Lifecycle, Provisioning & Hardening

Each bot owns a stable container on the VPS, named deterministically using the pattern `openmausbot-vps-<bot>-<hash>` [server/vps-computer.ts:37](), [docs/byo-vps.md:111-114]().

### Lifecycle Actions & State Management
- **Status Inspection (`vpsComputerStatus`)**: Evaluates whether the daemon is reachable, the Cua image matches expected digests, and whether the container is running, stopped, or missing [server/vps-computer.ts:124-145]().
- **Provisioning**: Builds the pinned Cua image on the VPS if missing, creates the container, starts it, and waits for desktop readiness [docs/byo-vps.md:90-95]().
- **Caching & Concurrency**: `statusCache` maintains a 10-second TTL (`STATUS_CACHE_TTL_MS`) to debounce rapid status polling, while `lifecycleLocks` serialize heavy operations like image builds [server/vps-computer.ts:76-79]().

### Security Hardening Matrix
VPS containers are strictly isolated at runtime:
- **PIDs Limit:** Bounded by `PIDS_LIMIT` (512) [server/vps-computer.test.ts:185]().
- **Capabilities:** Drops `ALL` capabilities, retaining only `CAP_SETUID` and `CAP_SETGID` [server/vps-computer.test.ts:186-187]().
- **Namespaces:** Isolated user, PID, IPC, and cgroup namespaces [docs/byo-vps.md:105-107]().

*Sources: [server/vps-computer.ts:32-145](), [server/vps-computer.test.ts:150-199](), [docs/byo-vps.md:105-114]*

---

## 4. Turn Routing, Resource Claims & Auto VM Claims

When running multiple threads or concurrent bots, resource ownership prevents race conditions over shared desktop viewports [server/turn-resources.ts:9-12]().

### Exclusive Turn Resources (`TurnResources`)
`TurnResources` tracks active locks across threads using `TurnOwner` instances defined by `threadId` and `generation` [server/turn-resources.ts:1-7]().
- **`blocker()`**: Returns the conflicting owner if another thread holds overlapping workspace or computer resources [server/turn-resources.ts:63-66]().
- **`claim()`**: Atomically acquires a resource lock for a specific generation and manages arrival-ordered waiting queues [server/turn-resources.ts:68-82]().
- **`startWaiting()` & `waitPosition()`**: Registers a waiting turn, returning its 1-based queue position [server/turn-resources.ts:23-48]().

### Auto VM Claims (`auto-vm-claims.ts`)
The auto-vm claims subsystem orchestrates lazy provisioning or leasing of remote environments when a bot initiates a computer-bound turn without an active container instance [server/auto-vm-claims.ts:1-40]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:ResourceArbitration"
        A["AgentTurnInitiated"] --> B["auto-vm-claims.ts"]
        B --> C["TurnResources.claim()"]
        C --> D["vpsStartsForTurn()"]
    end

    subgraph "CodeEntitySpace:ExecutionGate"
        D --> E["vpsComputerAction()"]
        E --> F["vpsSshTunnelArgs()"]
        F --> G["RemoteDockerDaemon"]
    end
```
*Sources: [server/turn-resources.ts:1-86](), [server/auto-vm-claims.ts:1-40](), [server/vps-computer.ts:112-116]*

---

## 5. Concurrency, Waiting & Gate Interceptors

Because a VPS desktop can only serve one active command sequence at a time, competing threads yield or wait according to structured queue rules [server/turn-resources.ts:10-15]().

- **Wait Text Generation (`computer-wait.ts`)**: Produces human-readable status updates describing queue positions, estimated wait times via exponential moving averages, and current task holders [server/computer-wait.ts:31-43]().
- **MCP Bridge Gate Interceptors**: Intercepts `tools/call` frames, checking control state before forwarding tool execution to the VPS container MCP bridge [server/vps-container-mcp.ts:1-37](). If a lock is contested, the bridge returns a structured refusal or wait notice [server/vps-container-mcp.ts:37]().

*Sources: [server/computer-wait.ts:31-43](), [server/vps-container-mcp.ts:1-60]*

---

## 6. Remote Desktop & Viewers

Live previews of the VPS desktop are rendered securely via an SSH tunnel forwarding traffic to noVNC inside the container [docs/byo-vps.md:15-22]().

| Function | Implementation Details |
| :--- | :--- |
| **Port Allocation** | Identifies an unused loopback port on `127.0.0.1` for local proxying [server/vps-computer.ts:4-4](). |
| **Tunneling** | `vpsSshTunnelArgs()` provisions `-L` forwarding to port `6901` on the container's private IP [server/vps-computer.ts:86-92](). |
| **Cleanup** | `closeVpsDesktopTunnel()` terminates the underlying SSH subprocess and clears expiry timeouts [server/vps-computer.ts:89-92](). |

*Sources: [server/vps-computer.ts:86-92](), [docs/byo-vps.md:15-22]*

---

# Page: Built-in Browser Engine

# Built-in Browser Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/self-hosting/deploy-vps.mdx](apps/docs/content/docs/self-hosting/deploy-vps.mdx)
- [docs/browser-packaging.md](docs/browser-packaging.md)
- [docs/verification/browser-live.md](docs/verification/browser-live.md)
- [electron/device-link.d.mts](electron/device-link.d.mts)
- [electron/device-link.mjs](electron/device-link.mjs)
- [server/browser-engine.test.ts](server/browser-engine.test.ts)
- [server/browser-engine.ts](server/browser-engine.ts)
- [server/browser-live.test.ts](server/browser-live.test.ts)
- [server/browser-live.ts](server/browser-live.ts)
- [server/browser-runtime.test.ts](server/browser-runtime.test.ts)
- [server/browser-runtime.ts](server/browser-runtime.ts)
- [server/browser-tool-shape.test.ts](server/browser-tool-shape.test.ts)
- [server/browser-tool-shape.ts](server/browser-tool-shape.ts)
- [server/browser/backends.ts](server/browser/backends.ts)
- [server/browser/cdp/auth.ts](server/browser/cdp/auth.ts)
- [server/browser/cdp/navigations.ts](server/browser/cdp/navigations.ts)
- [server/browser/cdp/page.ts](server/browser/cdp/page.ts)
- [server/browser/checklist.e2e.test.ts](server/browser/checklist.e2e.test.ts)
- [server/browser/chrome/install.test.ts](server/browser/chrome/install.test.ts)
- [server/browser/chrome/install.ts](server/browser/chrome/install.ts)
- [server/browser/chrome/profile.ts](server/browser/chrome/profile.ts)
- [server/browser/chrome/resolve.test.ts](server/browser/chrome/resolve.test.ts)
- [server/browser/chrome/resolve.ts](server/browser/chrome/resolve.ts)
- [server/browser/config.ts](server/browser/config.ts)
- [server/browser/control.ts](server/browser/control.ts)
- [server/browser/dispatch.ts](server/browser/dispatch.ts)
- [server/browser/egress/gate.test.ts](server/browser/egress/gate.test.ts)
- [server/browser/egress/gate.ts](server/browser/egress/gate.ts)
- [server/browser/egress/hostile-pages.e2e.test.ts](server/browser/egress/hostile-pages.e2e.test.ts)
- [server/browser/egress/policy.test.ts](server/browser/egress/policy.test.ts)
- [server/browser/egress/policy.ts](server/browser/egress/policy.ts)
- [server/browser/egress/reddit.test.ts](server/browser/egress/reddit.test.ts)
- [server/browser/egress/reddit.ts](server/browser/egress/reddit.ts)
- [server/browser/egress/registry.test.ts](server/browser/egress/registry.test.ts)
- [server/browser/egress/registry.ts](server/browser/egress/registry.ts)
- [server/browser/engines.test.ts](server/browser/engines.test.ts)
- [server/browser/engines.ts](server/browser/engines.ts)
- [server/browser/health.ts](server/browser/health.ts)
- [server/browser/service-downloads.test.ts](server/browser/service-downloads.test.ts)
- [server/browser/service.test.ts](server/browser/service.test.ts)
- [server/browser/service.ts](server/browser/service.ts)
- [server/browser/session-control.test.ts](server/browser/session-control.test.ts)
- [server/browser/session-control.ts](server/browser/session-control.ts)
- [server/browser/shape.ts](server/browser/shape.ts)
- [server/browser/tabs.ts](server/browser/tabs.ts)
- [server/browser/testing/fake-chrome.ts](server/browser/testing/fake-chrome.ts)
- [server/browser/tools.ts](server/browser/tools.ts)
- [server/browser/viewers/core.test.ts](server/browser/viewers/core.test.ts)
- [server/browser/viewers/core.ts](server/browser/viewers/core.ts)
- [server/browser/viewers/viewers.e2e.test.ts](server/browser/viewers/viewers.e2e.test.ts)
- [server/device-links.test.ts](server/device-links.test.ts)
- [server/device-links.ts](server/device-links.ts)
- [server/grok-sign-in-api.test.ts](server/grok-sign-in-api.test.ts)
- [server/host/browser.test.ts](server/host/browser.test.ts)
- [server/host/browser.ts](server/host/browser.ts)
- [server/login-fill.test.ts](server/login-fill.test.ts)
- [server/login-fill.ts](server/login-fill.ts)
- [server/saved-login.e2e.test.ts](server/saved-login.e2e.test.ts)
- [server/testing/fake-login-page.ts](server/testing/fake-login-page.ts)
- [shared/logins.ts](shared/logins.ts)
- [src/components/BrowserPanel.test.ts](src/components/BrowserPanel.test.ts)
- [src/components/BrowserPanel.tsx](src/components/BrowserPanel.tsx)
- [src/components/BrowserSettingsRows.test.ts](src/components/BrowserSettingsRows.test.ts)
- [src/components/BrowserSettingsRows.tsx](src/components/BrowserSettingsRows.tsx)
- [src/lib/browser-stream-v1.test.ts](src/lib/browser-stream-v1.test.ts)
- [src/lib/browser-stream-v1.ts](src/lib/browser-stream-v1.ts)

</details>



The built-in browser engine provides a unified, containerized, and locally managed browsing capability for agents across all host platforms via `agent-browser`, underlying Chromium Headless Shell, and Chrome for Testing [server/browser-engine.ts:1-10](), [docs/browser-packaging.md:1-50](). Every bot can execute browser-driven tasks, render live viewports, and accept human intervention safely through a strict takeover gate without leaking user profiles or API credentials [server/browser-engine.ts:1-10](), [server/browser-runtime.ts:1-76](), [src/components/BrowserPanel.tsx:35-55]().

## 1. Purpose and Scope

The browser subsystem allows autonomous agents to navigate web applications, fill forms, execute DOM clicks, capture screenshots, and read accessibility trees safely. The runtime manages isolation per session, enforces egress policies via a local SOCKS5 proxy gate, coordinates agent/human execution via a takeover control gate, and supports real-time streaming viewports in both desktop and web applications [server/browser-engine.ts:1-50](), [server/browser-runtime.ts:1-40](), [docs/browser-packaging.md:1-117]().

Sources: `server/browser-engine.ts`, `server/browser-runtime.ts`, `docs/browser-packaging.md`

## 2. Engine & Bundle Release Specifications

The harness relies on explicit, pinned asset versions for both the `agent-browser` CLI tool and the underlying Chromium Headless Shell or Chrome for Testing across macOS, Linux, and Windows [server/browser-engine-release.ts:1-50](), [docs/browser-packaging.md:1-45](). 

- **`agent-browser` Version**: Pinned to `0.37.0` for Linux and macOS, with reviewed vendor builds for `win32-x64` [server/browser-engine-release.ts:6-57]().
- **Chromium / Chrome for Testing**: Pinned to version `153.0.8010.47` or dynamically resolved local installations under `tools/chrome/` [docs/browser-packaging.md:28-48]().

```typescript
// Example spec resolution pattern from server/browser-bundle-release.ts
export function browserBundleSpec(target: string) {
  if (!Object.hasOwn(CHROME_ASSETS, target)) throw new Error(`Unsupported desktop browser target: ${target}`);
  // ... resolves engine release and chrome headless shell asset metadata
}
```
[server/browser-bundle-release.ts:23-53]()

Sources: `server/browser-engine-release.ts`, `server/browser-bundle-release.ts`, `docs/browser-packaging.md`

## 3. Engine Core & Session Isolation (`server/browser-engine.ts`)

The server-side browser engine manager handles profile isolation, session cleanup, and process lifecycle [server/browser-engine.ts:36-128](). To protect user privacy, sessions are strictly namespaced and hashed.

### Key Functions
- `browserRestoreKey(session: string)`: Generates a deterministic, fixed-length collision-proof restore prefix using SHA-256 (`omb-<hash>`) [server/browser-engine.ts:30-33]().
- `closeBrowserSession(...)`: Gracefully terminates an active `agent-browser` daemon process by invoking the `close` command against a managed config profile [server/browser-engine.ts:128-140]().
- `prepareBrowserSessionState(...)`: Ensures session directories exist and applies safe migration/preservation rules prior to starting a bot session [server/browser-engine.ts:115-130]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["browserRestoreKey(session)"] --> B["SHA-256 Hash"]
    B --> C["omb-<hex-digest>"]
    C --> D["browserSessionsDirectory(env)"]
    D --> E["ensureManagedBrowserConfig(env)"]
    E --> F["closeBrowserSession(binaryPath, env)"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for session isolation and key derivation.*

Sources: `server/browser-engine.ts`, `server/browser-engine.test.ts`

## 4. Browser Runtime & Takeover Control Gate (`server/browser-runtime.ts`)

The browser runtime module implements a JSONL client communicating with the `agent-browser` MCP subprocess, along with a strict concurrency controller (`BrowserRuntime`) that mediates between autonomous agent actions and human-in-the-loop takeovers [server/browser-runtime.ts:1-144](), [server/browser-runtime.test.ts:1-68]().

### Takeover Gate Logic
- **`withAgentAction()`**: Intercepts automated tool execution. If a human operator currently holds control (`heldBy`), it immediately rejects execution with `BROWSER_CONTROL_REFUSAL` [server/browser-runtime.ts:17-21](), [server/browser-runtime.test.ts:27-45]().
- **`take()` / `release()`**: Manages session lease acquisition, ensuring only the verified owner can release control, and pending human operations fully drain before agents are permitted to resume [server/browser-runtime.test.ts:47-78]().

Sources: `server/browser-runtime.ts`, `server/browser-runtime.test.ts`

## 5. CDP/Chrome Launch, Calibration & Egress Policy

Every Chrome instance launched for a bot runs with specific identity scrubbing (`--disable-blink-features=AutomationControlled`), mock keychains, and routes all traffic through an egress SOCKS5 gate [docs/browser-packaging.md:55-107]().

### Egress Policy
- **SOCKS5 Proxy**: Each browser session runs behind a dedicated local proxy managed by `server/browser/egress/` [docs/browser-packaging.md:99-107]().
- **DNS Rebinding Protection**: The gate resolves names itself and checks every IP address against safety policies before opening connections, denying loopback, cloud metadata endpoints, and unauthorized local network ranges [docs/browser-packaging.md:100-117]().

Sources: `docs/browser-packaging.md`, `server/host/browser.ts`, `server/browser/egress/policy.ts`

## 6. Live Browser UI & Viewers (`src/components/BrowserPanel.tsx`)

The frontend component `LiveBrowser` establishes a real-time connection to the bot's browser instance using either WebSocket-based v2 streaming or v1 Server-Sent Events (SSE) depending on configuration flags [src/components/BrowserPanel.tsx:40-55](), [src/components/BrowserPanel.test.ts:107-132]().

```mermaid
sequenceDiagram
    participant UI as LiveBrowser.tsx
    participant Route as /api/bots/:id/browser/stream
    participant Runtime as BrowserRuntime
    participant Engine as agent-browser MCP

    UI->>Route: Open WebSocket Stream
    Route->>Runtime: Establish session watch
    Runtime->>Engine: Stream frames & tab states
    Engine-->>Runtime: Binary frames & JSONL data
    Runtime-->>Route: WebSocket binary/json frames
    Route-->>UI: MessageEvent Data
    UI->>UI: Render via StreamSurface.tsx
    Note over UI,Engine: Human clicks "Take control"
    UI->>Route: POST /api/bots/:id/browser/action (takeover)
    Route->>Runtime: take(session, owner)
    Runtime-->>UI: Control Granted State
```
*Diagram 2: Natural Language Space to Code Entity Space data flow for the live browser preview and control stream.*

### Key UI Subsystems
- **Profile Manager Integration**: Supports swapping browser profiles or opening temporary guest partitions via `BrowserProfilesManager` [src/components/BrowserPanel.tsx:7-57]().
- **Picture-in-Picture & Zoom**: Coordinates floating inspection viewports and scale adjustments [src/components/BrowserPanel.tsx:14-50]().

Sources: `src/components/BrowserPanel.tsx`, `src/components/BrowserPanel.test.ts`, `server/browser-live.ts`

## 7. Containerization & Dockerfile Packaging

The root `Dockerfile` packages the harness server alongside the pinned browser dependencies for self-hosted and cloud deployments. 

### Container Build Stages
1. **Build Stage**: Installs dependencies and compiles the frontend and server bundles in a slim Node environment [Dockerfile:1-32]().
2. **Runtime Stage**: Installs Debian graphics libraries (`libxcb`, `libgtk-3-0`, `libnss3`, `libgbm1`) required by headless Chromium [Dockerfile:34-47]().
3. **Agent Browser Installation**: Installs `agent-browser` within a dedicated directory (`/opt/openmausbot-browser`), symlinking the resulting binary and Chrome executable [Dockerfile:55-62]().
4. **Environment & Security**: Configures non-root execution and sets up persistent storage volumes [Dockerfile:48-76]().

Sources: `Dockerfile`, `docs/browser-packaging.md`

---

# Page: Remote Desktop Preview & Screen Frames

# Remote Desktop Preview & Screen Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/index.mdx](apps/docs/content/docs/connected-apps/index.mdx)
- [server/task-timeline.test.ts](server/task-timeline.test.ts)
- [src/components/ActivityPanel.tsx](src/components/ActivityPanel.tsx)
- [src/components/ComputerPanel.live.test.ts](src/components/ComputerPanel.live.test.ts)
- [src/components/ComputerPanel.simple.test.ts](src/components/ComputerPanel.simple.test.ts)
- [src/components/ComputerPanel.tsx](src/components/ComputerPanel.tsx)
- [src/components/InspectorPanel.tsx](src/components/InspectorPanel.tsx)
- [src/components/LinuxLocalControl.tsx](src/components/LinuxLocalControl.tsx)
- [src/components/WorksOnGrid.tsx](src/components/WorksOnGrid.tsx)
- [src/components/bot-settings/AccessSection.test.ts](src/components/bot-settings/AccessSection.test.ts)
- [src/components/bot-settings/AccessSection.tsx](src/components/bot-settings/AccessSection.tsx)
- [src/components/bot-settings/useBotSettingsDerived.ts](src/components/bot-settings/useBotSettingsDerived.ts)
- [src/components/live-panels.test.ts](src/components/live-panels.test.ts)
- [src/lib/inspector-window.test.ts](src/lib/inspector-window.test.ts)
- [src/lib/inspector-window.ts](src/lib/inspector-window.ts)
- [src/lib/local-computer.test.ts](src/lib/local-computer.test.ts)
- [src/lib/local-computer.ts](src/lib/local-computer.ts)
- [src/lib/taskTimeline.ts](src/lib/taskTimeline.ts)
- [src/state/bot-patch-queue.test.ts](src/state/bot-patch-queue.test.ts)
- [src/state/bot-patch-queue.ts](src/state/bot-patch-queue.ts)

</details>



## Purpose and Scope

This page documents the remote desktop preview subsystem, screen frame source generation, transmission gating, computer contention management, desktop viewer WebSocket proxy routing, and cloud preview verification in OpenMausBot. It covers how the React frontend renders live and polled screenshots via `ComputerPanel` (`[src/components/ComputerPanel.tsx:120-1782]()`), how `DesktopViewer` integrates `@novnc/novnc` for interactive RFB desktop sessions, how the harness safely proxies WebSockets through `server/routes/desktop-viewer.ts`, how the harness filters meaningful frame changes via `server/screen-frame-gate.ts`, and how client-side contention handlers (`[src/lib/remote-desktop.ts:21-21]()`) manage concurrent agent operations and HTTP 409 responses.

Sources: `[src/components/ComputerPanel.tsx:120-1782]()`, `[src/lib/remote-desktop.ts:21-21]()`

---

## 1. Remote Desktop Panel & Preview UI

The remote desktop subsystem provides users with real-time visual feedback of bot execution on cloud computers, virtual machines, and local environments.

### ComputerPanel and DesktopViewer Implementation

The `ComputerPanel` component (`[src/components/ComputerPanel.tsx:120-1782]()`) is the central hub for managing computer interactions. It dynamically renders different views based on the selected computer type (local, cloud, VPS, browser, Android) and its current state. For remote desktop previews, it integrates `CloudScreenPreview` (`[src/components/CloudScreenPreview.tsx:1-74]()`) and `LocalScreenPreview` (`[src/components/LocalScreenPreview.tsx:1-100]()`) components.

`ComputerPanel` manages the connection key for the viewer (`[src/components/ComputerPanel.tsx:134-142]()`) and determines when to poll for cloud previews using `shouldPollCloudPreview` (`[src/lib/local-computer.ts:123-147]()`). It also handles computer control actions and transitions (`[src/lib/computer-control.ts:3-3]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: UI Preview & Viewer Layer"
        A["ComputerPanel Component"] --> B["Page Visibility Check"]
        B --> C["Screenshot API Polling"]
        C --> D["CloudScreenPreview / LocalScreenPreview"]
    end
    subgraph "CodeEntitySpace: Implementation Files"
        A === E["src/components/ComputerPanel.tsx"]
        B === F["src/lib/page-visible.ts"]
        C === G["src/lib/local-computer.ts::shouldPollCloudPreview"]
        D === H["src/components/CloudScreenPreview.tsx"]
        D === I["src/components/LocalScreenPreview.tsx"]
    end
```
Sources: `[src/components/ComputerPanel.tsx:120-1782]()`, `[src/lib/local-computer.ts:123-147]()`, `[src/components/CloudScreenPreview.tsx:1-74]()`, `[src/components/LocalScreenPreview.tsx:1-100]()`

When full interactive control is desired, `LiveDesktop` (`[src/components/LiveDesktop.tsx:1-100]()`, lazy loaded from `[src/components/ComputerPanel.tsx:32-33]()`) mounts `@novnc/novnc`, managing connection states, interactive tool panels (keyboard, clipboard, fullscreen toggles), and page lifecycle abort controllers.

Sources: `[src/components/ComputerPanel.tsx:32-33]()`

---

## 2. Desktop Viewer Routing & WebSocket Proxy

To prevent container-controlled JavaScript from reaching workspace tokens or cookies, RFB WebSocket connections are strictly gated and proxied by the harness server in `server/routes/desktop-viewer.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Secure Viewer Proxy & Gating"
        AA["Client Request / WebSocket Upgrade"] --> BB["Route Matcher & Auth Gate"]
        BB --> CC["Computer Lease Verification"]
        CC --> DD["Upstream RFB WebSocket Proxy"]
    end
    subgraph "CodeEntitySpace: Server Routing & Core Functions"
        AA === EE["server/routes/desktop-viewer.ts"]
        BB === FF["ROUTE & resolveRequestAuth"]
        CC === GG["deps.lease"]
        DD === HH["createDesktopViewer"]
    end
```
Sources: `server/routes/desktop-viewer.ts`

### Routing Rules and Security Guarantees

- **Route Matching:** `ROUTE` inspects paths matching `/api/desktop-viewer/{target}/websockify` where targets can be shared local VMs, per-bot VMs, pools, or VPS instances.
- **Scope & Origin Enforcement:** Enforces admin session scopes and same-origin validation.
- **Lease Validation:** Ensures that phone control or specific bot interactions bind properly to active computer leases.
- **Upstream Isolation:** Forwards only the RFB WebSocket while stripping cookies, bearer tokens, query parameters, and untrusted forwarded headers.

Sources: `server/routes/desktop-viewer.ts`

---

## 3. Screen Frame Source & Gate

The harness controls which completed turns earn a settled screenshot in the chat transcript using pure gating functions defined in `server/screen-frame-gate.ts`.

### Frame Hashing and News Determination

To prevent redundant static frames from cluttering chat logs, the subsystem computes SHA-256 hashes over base64-encoded PNG frames:

```typescript
export function screenFrameHash(png: string): string {
  return createHash("sha256").update(png).digest("hex");
}
```

The gate verifies whether a settled frame represents new visual information compared to what is already displayed in the transcript:

```typescript
export function settledFrameIsNews(shownFrameHash: string | undefined, png: string): boolean {
  return shownFrameHash === undefined || screenFrameHash(png) !== shownFrameHash;
}
```

### Tool-Surface Classification

`screenTouchingTool` inspects tool execution names—stripping prefixes like `mcp__<server>__`—to determine if a tool actually interacted with the screen (such as `click`, `type_text`, `browser_navigate`, or `agent_browser_open`) versus read-only actions (such as `computer_status`, `browser_snapshot`, or `computer_exec`) which do not alter visual state.

Sources: `server/screen-frame-gate.ts`

---

## 4. Computer Contention & Error Recovery

When a bot's cloud computer or VPS is being provisioned, reconfigured, or actively driven by a running turn, concurrent screenshot polls or control operations may conflict.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Contention & Recovery Flow"
        AA["API Request / Screenshot Poll"] --> BB["HTTP 409 Conflict Response"]
        BB --> CC{"Is Transient Contention?"}
        CC -->|Yes| DD["Retry with Exponential Backoff"]
        CC -->|No| EE["Surface Permanent Error"]
        FF["Active Turn Execution"] --> GG["Refuse Provision/Sleep with 409"]
    end
    subgraph "CodeEntitySpace: Validation & Error Handling"
        AA === HH["src/lib/remote-desktop.ts"]
        CC === II["isRemoteScreenshotContention"]
        DD === JJ["ComputerPanel setInterval"]
        GG === KK["isActiveTurnRefusal"]
    end
```
Sources: `[src/lib/remote-desktop.ts:21-21]()`, `[src/components/ComputerPanel.tsx:108-158]()`

### Contention Detection Logic

`isRemoteScreenshotContention` (`[src/lib/remote-desktop.ts:21-21]()`) parses HTTP 409 errors to isolate transient synchronization messages (such as `"this bot's cloud computer is being changed — wait for it to finish"`) from permanent configuration failures.

`isActiveTurnRefusal` (`[src/lib/remote-desktop.ts:21-21]()`) identifies when a provisioning or sleep command is rejected because an active turn owns the bot's cloud compute resource, allowing the UI to treat it as a temporary wait condition rather than a fatal fault.

Sources: `[src/lib/remote-desktop.ts:21-21]()`

---

## 5. Verification & Testing Harnesses

The remote preview, desktop viewer, and cloud screen mechanics are validated via dedicated test fixtures and end-to-end scripts.

### Desktop Viewer Verification Harness

`scripts/verify-desktop-viewer.ts` launches an isolated fake-engine server with synthetic Docker and SSH executables restricted to loopback tests. It verifies noVNC rendering, keyboard/clipboard serialization, fullscreen transitions, and WebSocket tunnel proxies without interacting with real cloud providers or host daemons.

### Cloud Preview Test Harness

`scripts/testing/cloud-preview.tsx` mounts an isolated React environment running `ComputerPanel`, `BotSettingsDialog`, and `CloudScreenPreview` against a simulated cloud transport. It exercises distinct state transitions, including:
1. Initial connection blank-frame replacement.
2. Corrupt payload handling and retry mechanisms.
3. Slow response loading states and request timeouts.
4. Active turn contention and HTTP 409 recovery.

Execution of the automated UI regression suite is driven via Vitest:
```sh
OMB_UI_E2E=1 node node_modules/vitest/vitest.mjs run scripts/testing/cloud-preview.e2e.test.ts
```

Sources: `scripts/verify-desktop-viewer.ts`, `scripts/testing/cloud-preview.tsx`

---

# Page: Connector Host Agent (connector/)

# Connector Host Agent (connector/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/multiple-accounts.mdx](apps/docs/content/docs/connected-apps/multiple-accounts.mdx)
- [apps/docs/content/docs/troubleshooting/connected-apps.mdx](apps/docs/content/docs/troubleshooting/connected-apps.mdx)
- [cloudflare/composio-broker/src/index.test.ts](cloudflare/composio-broker/src/index.test.ts)
- [cloudflare/composio-broker/src/index.ts](cloudflare/composio-broker/src/index.ts)
- [cloudflare/composio-broker/src/session-identity.test.ts](cloudflare/composio-broker/src/session-identity.test.ts)
- [docs/bot-box.md](docs/bot-box.md)
- [docs/composio.md](docs/composio.md)
- [docs/superpowers/plans/2026-08-31-04-connector-scopes.md](docs/superpowers/plans/2026-08-31-04-connector-scopes.md)
- [electron/credential-patch.mjs](electron/credential-patch.mjs)
- [electron/credential-patch.node-test.mjs](electron/credential-patch.node-test.mjs)
- [server/bot-box/box-cleanup.linux.test.ts](server/bot-box/box-cleanup.linux.test.ts)
- [server/bot-box/box-probe.ts](server/bot-box/box-probe.ts)
- [server/bot-box/box.test.ts](server/bot-box/box.test.ts)
- [server/bot-box/box.ts](server/bot-box/box.ts)
- [server/bot-box/hardlink.linux.test.ts](server/bot-box/hardlink.linux.test.ts)
- [server/bot-box/hardlink.test.ts](server/bot-box/hardlink.test.ts)
- [server/bot-box/plan.test.ts](server/bot-box/plan.test.ts)
- [server/bot-box/plan.ts](server/bot-box/plan.ts)
- [server/bot-box/self-check.linux.test.ts](server/bot-box/self-check.linux.test.ts)
- [server/bot-box/self-check.ts](server/bot-box/self-check.ts)
- [server/bot-overview.test.ts](server/bot-overview.test.ts)
- [server/bot-overview.ts](server/bot-overview.ts)
- [server/cloud-health.test.ts](server/cloud-health.test.ts)
- [server/cloud-health.ts](server/cloud-health.ts)
- [server/cloud-team-admin.e2e.test.ts](server/cloud-team-admin.e2e.test.ts)
- [server/cloud-team-admin.ts](server/cloud-team-admin.ts)
- [server/cloud-team.ts](server/cloud-team.ts)
- [server/composio-auth-configs.test.ts](server/composio-auth-configs.test.ts)
- [server/composio-project.ts](server/composio-project.ts)
- [server/composio-reuse.test.ts](server/composio-reuse.test.ts)
- [server/composio-session.ts](server/composio-session.ts)
- [server/composio.test.ts](server/composio.test.ts)
- [server/composio.ts](server/composio.ts)
- [server/connector-auth-config-hint.ts](server/connector-auth-config-hint.ts)
- [server/connector-proxy.test.ts](server/connector-proxy.test.ts)
- [server/connector-proxy.ts](server/connector-proxy.ts)
- [server/decider/config.ts](server/decider/config.ts)
- [server/decider/openrouter-models.ts](server/decider/openrouter-models.ts)
- [server/host/cloud-signed-host.ts](server/host/cloud-signed-host.ts)
- [server/kill-tree-linux.test.ts](server/kill-tree-linux.test.ts)
- [server/kill-tree.test.ts](server/kill-tree.test.ts)
- [server/oom-score.ts](server/oom-score.ts)
- [server/procs.test.ts](server/procs.test.ts)
- [server/procs.ts](server/procs.ts)
- [server/routes/cloud-signed-box.test.ts](server/routes/cloud-signed-box.test.ts)
- [server/routes/cloud-signed-team-admin.test.ts](server/routes/cloud-signed-team-admin.test.ts)
- [server/routes/cloud-signed.ts](server/routes/cloud-signed.ts)
- [server/routes/config.ts](server/routes/config.ts)
- [server/routes/decider.ts](server/routes/decider.ts)
- [src/components/PluginsPanel.navigation.test.ts](src/components/PluginsPanel.navigation.test.ts)
- [src/components/PluginsPanel.test.ts](src/components/PluginsPanel.test.ts)
- [src/components/PluginsPanel.tsx](src/components/PluginsPanel.tsx)

</details>



## Purpose and Scope

The `connector/` subsystem provides a lightweight Node.js host agent designed to run directly on remote Docker hosts and self-hosted infrastructure. It acts as the execution bridge between the OpenMausBot harness control plane and remote container environments, handling remote daemon provisioning, security enforcement, container lifecycles, and health telemetry `[server/container-computer.ts:26-47](), [server/vps-computer.ts:1-31]()`. 

The connector agent manages secure execution boundaries using pinned base images `[server/container-computer.ts:26-29]()`, strict seccomp/capabilities hardening `[server/container-computer.test.ts:184-197]()`, and multiplexed SSH transports `[docs/byo-vps.md:37-45]()`, bridging local orchestration logic with remote VPS computers `[server/vps-computer.ts:1-31]()` and cloud-provisioned boxes.

Sources: `[server/container-computer.ts:26-47](), [server/vps-computer.ts:1-31](), [docs/byo-vps.md:1-22]()`

---

## Agent Verbs & Operational CLI

The connector agent exposes core administrative and operational verbs to control its runtime state on remote Docker infrastructure:

- **`enroll`**: Registers the host agent with a central OpenMausBot control plane or parent harness server, exchanging cryptographic identity tokens and establishing persistent configuration states.
- **`run`**: Starts the main agent daemon loop, initiating job polling, health check schedules, and heartbeat transmission over `protocol.ts`.
- **`status`**: Inspects local Docker daemon availability, container runtimes (`docker`, `podman`, `container`), pinned image digests, and active desktop readiness `[server/container-computer.ts:48-63]()`.
- **`probe`**: Executes low-level diagnostic routines against the underlying Cua driver socket `[server/container-computer.ts:45]()`, ensuring that desktop automation endpoints (`cua-driver`) are responsive and uncompromised.

Sources: `[server/container-computer.ts:48-63](), [server/vps-computer.ts:124-145]()`

---

## Protocol & Heartbeat Architecture

The agent maintains communication with the central orchestrator via structured protocol messages defined in `protocol.ts`. 

```mermaid
title "Connector Agent Heartbeat and Job Processing Flow"
flowchart TD
    subgraph "ConnectorAgent"
        A["protocol.ts"] --> B["HeartbeatEmitter"]
        B --> C["HostHealthCollector"]
        C --> D["JobRunnerLoop"]
    end
    subgraph "HarnessServer"
        E["server/routes/computers.ts"] --> F["SessionRegistry"]
        D -->|JSON-RPC / SSE| E
    end
    style A fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Periodic heartbeats transmit host health metrics, resource utilization, container inventory counts, and daemon responsiveness. If heartbeats fail or exceed timeout thresholds, the central server flags the remote host or VPS alias as degraded, pausing automated turns until connectivity is restored `[server/vps-computer.ts:117-121]()`.

```mermaid
title "Mapping Protocol Verbs to Code Entities"
flowchart LR
    subgraph "NaturalLanguageSpace"
        NL1["Status Inspection"] --> CE1["containerComputerStatus()"]
        NL2["VPS Routing"] --> CE2["vpsComputerStatus()"]
    end
    subgraph "CodeEntitySpace"
        CE1 --> S1["server/container-computer.ts"]
        CE2 --> S2["server/vps-computer.ts"]
    end
    style NL1 fill:#fff,stroke:#000,stroke-width:1px
    style S1 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[server/vps-computer.ts:117-121](), [server/routes/computers.ts:1-32]()`

---

## Jobs Runner, Self-Update & Host Health Checks

The connector features an integrated job runner that processes asynchronous tasks dispatched from the harness, such as workspace provisioning, snapshot exports, and container cleanups.

### Security and Seccomp Hardening
To prevent host compromise, containers managed by the connector agent enforce rigid security profiles:
- **Capabilities**: Drops all default Linux capabilities, adding back only minimal requirements (`CAP_SETUID`, `CAP_SETGID`) `[server/vps-computer.test.ts:186-187]()`.
- **Namespaces**: Isolates network, IPC, and cgroup namespaces `[server/vps-computer.test.ts:188-197]()`.
- **Mounts & Devices**: Forbids arbitrary host volume mounts and privileged device requests unless explicitly authorized `[server/vps-computer.test.ts:176-194]()`.

### Self-Update Mechanism
The agent monitors its own binary and runtime dependencies, safely downloading verified updates, validating cryptographic checksums against pinned release manifests, and performing rolling restarts without dropping active container data directories `[server/container-computer.ts:96-103]()`.

Sources: `[server/container-computer.ts:96-103](), [server/vps-computer.test.ts:176-197]()`

---

## Relationship to Boxes and VPS Computers

The connector agent bridges the gap between ephemeral cloud-hosted "Boxes" and self-hosted VPS computers `[docs/byo-vps.md:1-8]()`:

```mermaid
title "Code Entity Mapping: Connector and Computer Subsystems"
flowchart LR
    subgraph "ConnectorHostAgent"
        CA["containerComputerStatus()"] --> CB["managedImageDockerfile()"]
        CC["vpsComputerStatus()"] --> CD["vpsContainerRunArgs()"]
    end
    subgraph "HarnessServerBackend"
        CE["server/container-computer.ts"] --> CF["server/vps-computer.ts"]
        CF --> CG["server/routes/computers.ts"]
    end
    style CA fill:#fff,stroke:#000,stroke-width:1px
    style CE fill:#fff,stroke:#000,stroke-width:1px
```

- **Cloud Boxes**: Ephemeral desktop environments managed through `box.ts` APIs. The connector agent can provision or join these environments dynamically based on workload demands.
- **VPS Computers**: Persistent user-owned servers accessed via Docker's SSH transport (`docker -H ssh://...`). The connector configures per-bot managed containers (`openmausbot-vps-<bot>-<hash>`) that isolate each bot's execution workspace while maintaining shared access to local computer tools `[docs/byo-vps.md:3-7](), [server/vps-computer.ts:32-37]()`.

Sources: `[server/container-computer.ts:26-47](), [server/vps-computer.ts:32-37](), [docs/byo-vps.md:1-15]()`

---

# Page: React Frontend

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The OpenMausBot frontend is a React Single Page Application (SPA) providing the primary user interface for bot interaction, computer-use monitoring, team orchestration, and system configuration. Built around a local-first architecture, it synchronizes state with the harness server via a persistent Server-Sent Events (SSE) connection [src/state/store.tsx:1-15]().

The application is structured around a central `StoreProvider` state wrapper, a root `Shell` layout coordinating visible panels, and modular UI areas for chat, computer execution, attachments, and settings [src/App.tsx:13-53]().

### Component Architecture & Shell Layout

The root `Shell` component coordinates the high-level layout, managing the visibility of the `Sidebar`, `ChatView` / `GroupView`, and overlay panels like `SettingsModal`, `ComputerPanel`, and `PluginsPanel` [src/App.tsx:13-53]().

Title: Frontend Layout and Component Tree Architecture
```mermaid
graph TD
    subgraph "State & Bootstrap [src/state/store.tsx]"
        StoreProvider["StoreProvider"] --> AppState["AppState / Reducer"]
    end

    subgraph "Layout Shell [src/App.tsx]"
        AppState --> Shell["Shell"]
        Shell --> Sidebar["Sidebar [src/components/Sidebar.tsx]"]
        Shell --> ContentArea["Content Area"]
        ContentArea --> ChatView["ChatView [src/components/ChatView.tsx]"]
        ContentArea --> GroupView["GroupView [src/components/GroupView.tsx]"]
    end

    subgraph "Overlays & Panels [src/components/]"
        Shell --> SettingsModal["SettingsModal [src/components/SettingsModal.tsx]"]
        Shell --> ComputerPanel["ComputerPanel"]
        ChatView --> Composer["Composer [src/components/Composer.tsx]"]
    end
```
Sources: [src/App.tsx:13-53](), [src/state/store.tsx:1-15](), [src/components/Sidebar.tsx:1-40](), [src/components/ChatView.tsx:1-80]()

---

### Core State Management

State management is centralized in `src/state/store.tsx`. A pure reducer handles local state mutations, while an async wrapper communicates with the harness server REST and SSE endpoints.

Title: State Synchronization and Event Loop
```mermaid
sequenceDiagram
    participant SPA as "React SPA [src/state/store.tsx]"
    participant Store as "StoreProvider [src/state/store.tsx]"
    participant SSE as "SSE Stream [/api/events]"
    participant Harness as "Harness Server [server/index.ts]"

    Note over SPA,Harness: Initialization & Sync
    SPA->>Store: bootstrap loadAll()
    Store->>Harness: GET /api/state
    Harness-->>Store: Initial AppState
    Store->>SSE: openLiveEvents()

    Note over SSE,Harness: Real-Time Updates
    Harness->>SSE: RuntimeEvent / WireFrame broadcast
    SSE->>Store: dispatch({ type: "FRAME", ... })
    Store->>SPA: React Re-render with new AppState
    
    Note over SPA,Harness: Optimistic Actions
    SPA->>Store: dispatch(optimisticMessageId)
    Store->>Harness: POST /api/chat/send
    Harness-->>SSE: Echo reconciled state
```
Sources: [src/state/store.tsx:1-35](), [server/index.ts:1-15]()

For details, see [State Management (store.tsx)](#6.1).

---

### Chat View & Message Rendering

The messaging interface is driven by `ChatView.tsx` and `GroupView.tsx`, which render conversation histories, assistant reasoning, tool execution outputs, and interactive cards [src/components/ChatView.tsx:1-108](), [src/components/GroupView.tsx:1-67]().

*   **ChatMarkdown**: Renders formatted markdown, syntax-highlighted code blocks, and embedded attachments [src/components/ChatView.tsx:62]().
*   **ToolActivity & Verify Cards**: Displays live tool execution states, inspectors, and confirmation prompts [src/components/ChatView.tsx:70-76]().

For details, see [Chat View & Message Rendering](#6.2).

Sources: [src/components/ChatView.tsx:1-108](), [src/components/GroupView.tsx:1-67]()

---

### Composer, Attachments & Voice Input

The `Composer` component handles user text input, file/image attachments via `composer-attachments.ts`, queued message management, and native dictation through the `window.ogb` desktop bridge [src/components/Composer.tsx:1-147]().

*   **Attachments**: Manages clipboard image pasting, drag-and-drop file intakes, and client-side validation [src/lib/composer-attachments.ts]() [src/components/Composer.tsx:37]().
*   **Voice & Calls**: Integrates `CallView` and `GroupCallView` for live voice interactions [src/components/Composer.tsx:69-70]().

For details, see [Composer, Attachments & Voice Input](#6.3).

Sources: [src/components/Composer.tsx:1-147](), [src/types/ogb.d.ts]()

---

### Sidebar, Threads & Navigation

The `Sidebar` component coordinates thread navigation, pinning, unread indicators, bot statuses, and task picking [src/components/Sidebar.tsx:1-109]().

*   **SidebarThreadRow & TaskPicker**: Manages thread list ordering, active workspace context menus, and navigation actions [src/components/Sidebar.tsx:43-50]().
*   **Attention Panel**: Highlights threads requiring immediate user intervention or approval [src/components/Sidebar.tsx:96]().

For details, see [Sidebar, Threads & Navigation](#6.4).

Sources: [src/components/Sidebar.tsx:1-109]()

---

### Settings, Computer & Plugins Panels

Global configuration and hardware integrations are managed through modal and panel components:
*   **SettingsModal**: Houses sections for general preferences, API keys, AI instances, appearance, and backups [src/components/SettingsModal.tsx:1-93]().
*   **ComputerPanel**: Controls the bot execution environment phase machine (local VM, cloud Box, built-in browser) [src/components/ComputerPanel.tsx]() [src/components/SettingsModal.tsx:21-33]().
*   **PluginsPanel**: Marketplace interface for toolkit and MCP server integrations.

For details, see [Settings, Computer & Plugins Panels](#6.5).

Sources: [src/components/SettingsModal.tsx:1-93]()

---

### Voice & TTS System

Text-to-speech functionality supports multiple providers (ElevenLabs, chatterbox, system) configured in settings and executed via `SpeakButton` and the `useSpeech` hook [src/lib/tts/useSpeech.ts]() [src/components/ChatView.tsx:101]().

For details, see [Voice & TTS System](#6.6).

Sources: [src/components/ChatView.tsx:101]()

---

### Theming, Styles & Notifications

The styling architecture is anchored by CSS design tokens in `src/styles.css`, supporting customizable visual skins via `SkinPicker`, automated contrast verification, provider brand marks, and notification dispatching [src/styles.css:1-152]().

For details, see [Theming, Styles & Notifications](#6.7).

Sources: [src/styles.css:1-152]()

---

### Localization (i18n)

Runtime localization is managed by `src/lib/i18n.ts`, backed by JSON translation dictionaries in `src/locales/` (such as `en.json`) with automated source-hash parity checking and build tooling [src/lib/i18n.ts]().

For details, see [Localization (i18n)](#6.8).

Sources: [src/lib/i18n.ts]()

---

### Navigation to Child Pages

*   [State Management (store.tsx)](#6.1)
*   [Chat View & Message Rendering](#6.2)
*   [Composer, Attachments & Voice Input](#6.3)
*   [Sidebar, Threads & Navigation](#6.4)
*   [Settings, Computer & Plugins Panels](#6.5)
*   [Voice & TTS System](#6.6)
*   [Theming, Styles & Notifications](#6.7)
*   [Localization (i18n)](#6.8)

---

# Page: State Management (store.tsx)

# State Management (store.tsx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/index.mdx](apps/docs/content/docs/connected-apps/index.mdx)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/environment.test.ts](server/environment.test.ts)
- [server/environment.ts](server/environment.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/remote-sessions.test.ts](server/remote-sessions.test.ts)
- [server/sessions.test.ts](server/sessions.test.ts)
- [server/sessions.ts](server/sessions.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/ComputerPanel.simple.test.ts](src/components/ComputerPanel.simple.test.ts)
- [src/components/ComputerPanel.tsx](src/components/ComputerPanel.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/LinuxLocalControl.tsx](src/components/LinuxLocalControl.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/WorksOnGrid.tsx](src/components/WorksOnGrid.tsx)
- [src/components/bot-settings/AccessSection.test.ts](src/components/bot-settings/AccessSection.test.ts)
- [src/components/bot-settings/AccessSection.tsx](src/components/bot-settings/AccessSection.tsx)
- [src/components/bot-settings/useBotSettingsDerived.ts](src/components/bot-settings/useBotSettingsDerived.ts)
- [src/lib/local-computer.test.ts](src/lib/local-computer.test.ts)
- [src/lib/local-computer.ts](src/lib/local-computer.ts)
- [src/lib/session.test.ts](src/lib/session.test.ts)
- [src/lib/session.ts](src/lib/session.ts)
- [src/main.tsx](src/main.tsx)
- [src/pair/PairPage.tsx](src/pair/PairPage.tsx)
- [src/state/bot-patch-queue.test.ts](src/state/bot-patch-queue.test.ts)
- [src/state/bot-patch-queue.ts](src/state/bot-patch-queue.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



## Purpose and Scope

This page documents the client-side state management architecture implemented in `src/state/store.tsx`. The system establishes a unidirectional data flow where the React frontend maintains no independent transport logic, instead dispatching typed commands over HTTP and folding a single Server-Sent Events (SSE) stream from the Node.js harness server (`server/index.ts`) into a local immutable `AppState` [src/state/store.tsx:1-4](). 

Scope includes the `AppState` shape, pure reducer logic, optimistic updates, asynchronous dispatch handling, `BotPatchQueue` debouncing (`src/state/bot-patch-queue.ts`), `loadAll()` resync routines, and session bootstrap in `src/main.tsx`.

Sources: [src/state/store.tsx:1-4](), [src/state/bot-patch-queue.ts:1-1]()

---

## AppState Shape

The client state is managed through the `AppState` interface, tracking bot definitions, group rooms, active conversation tasks, live streaming tokens, screen frames, and connection status.

| Property | Type | Description |
| :--- | :--- | :--- |
| `bots` | `Bot[]` | Array of bot records including profiles, tasks, and message logs [src/state/store.tsx:14-17]() |
| `groups` | `Group[]` | Multi-agent room definitions and shared room conversations [src/state/store.tsx:14-17]() |
| `instances` | `InstanceInfo[]` | Active provider driver runtimes and model catalogs [src/state/store.tsx:14-17]() |
| `config` | `ConfigStatus` | Feature configuration flags and integration states [src/state/store.tsx:14-17]() |
| `streaming` | `Record<string, string>` | In-flight assistant text chunks keyed by `threadId` [src/state/store.tsx:14-17]() |
| `screens` | `Record<string, {png: string, mime: string}>` | Latest graphical framebuffer captures keyed by `botId` [src/state/store.tsx:14-17]() |
| `connected` | `boolean` | SSE transport connection heartbeat indicator [src/state/store.tsx:14-17]() |

Sources: [src/state/store.tsx:1-117]()

---

## Data Flow & Event Folding

The frontend bridges user intentions (Natural Language Space) to HTTP API requests and SSE event streams handled by `StoreProvider` and `openLiveEvents` [src/state/store.tsx:4-12](), [src/state/store.tsx:71-74]().

### Natural Language to Code Entity Synchronization

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserTypesMessage"]
        ModelResponse["AssistantStreamsReply"]
    end

    subgraph "CodeEntitySpace_React"
        Composer["Composer.tsx:run()"]
        Dispatch["useStore().dispatch()"]
        StoreContext["StoreProvider (src/state/store.tsx)"]
        Reducer["reducer(state, action)"]
    end

    subgraph "CodeEntitySpace_Server"
        HarnessAPI["server/index.ts:/api/bots/:id/messages"]
        EventBus["server/harness/bus.ts:EventBus"]
        SSEStream["server/index.ts:/api/events"]
    end

    UserIntent -->|Triggers| Composer
    Composer -->|Calls| Dispatch
    Dispatch -->|POST HTTP| HarnessAPI
    HarnessAPI -->|Publishes| EventBus
    EventBus -->|Streams NDJSON| SSEStream
    SSEStream -->|onmessage EventSource| StoreContext
    StoreContext -->|Action dispatch| Reducer
    Reducer -->|Updates AppState| StoreContext
    ModelResponse -->|Reflected in| StoreContext
```
Title: Natural Language to Code Entity Synchronization Flow
Sources: [src/state/store.tsx:1-12](), [src/state/store.tsx:71-74](), [server/index.ts:1-50]()

### SSE Event Handling

The `StoreProvider` manages an `EventSource` connection via `openLiveEvents` [src/state/store.tsx:73-74](). Incoming events are parsed and dispatched to the reducer:
*   **`message` / `message.patch`**: Appends or modifies messages in bot or group transcripts [src/state/store.tsx:1-117]().
*   **`content.delta`**: Appends streaming text chunks into `streaming[threadId]` [src/state/store.tsx:1-117]().
*   **`screen`**: Updates the `screens` cache for the `ComputerPanel` [src/state/store.tsx:1-117]().
*   **`bot` / `group`**: Synchronizes metadata updates such as names, colors, or expressions [src/state/store.tsx:1-117]().

Sources: [src/state/store.tsx:1-117](), [src/state/store.tsx:71-74]()

---

## Reducer & Optimistic Updates

The `reducer` function operates as a pure state transition block within `src/state/store.tsx`. To maintain high responsiveness, it executes optimistic updates before server confirmations return:
*   **`answerCard`**: Immediately marks confirmation/permission request cards as answered [src/state/store.tsx:1-117]().
*   **`send`**: Optimistically appends user messages to the active task transcript via `optimisticUserMessage` [src/state/store.tsx:25]().
*   **`renameTask` / `renameGroupTask`**: Updates local task descriptions instantly [src/state/store.tsx:1-117]().

Sources: [src/state/store.tsx:1-117](), [src/state/store.tsx:25-26](), [src/state/store.test.ts:1-50]()

---

## Async Dispatch Wrapper & Bot-Patch-Queue Debouncing

The `useStore` hook returns a wrapped `dispatch` function that intercepts actions to manage asynchronous side effects, API calls, and persistence queues [src/state/store.tsx:1-12]().

### API Interaction and Queue Flow

```mermaid
sequenceDiagram
    participant UI as "Sidebar.tsx / SettingsModal.tsx"
    participant DIS as "useStore().dispatch (store.tsx)"
    participant QUEUE as "createBotPatchQueue (bot-patch-queue.ts)"
    participant SVR as "server/index.ts (Harness)"
    participant ST as "AppState"

    UI->>DIS: dispatch({ type: "updateBot", id, patch })
    DIS->>ST: Optimistic local state update
    DIS->>QUEUE: queueBotPatch(id, patch)
    Note over QUEUE, SVR: Debounces multiple quick property edits
    QUEUE->>SVR: PATCH /api/bots/:id
    SVR-->>QUEUE: HTTP 200 OK
    QUEUE-->>DIS: Flush completed
```
Title: Bot Patch Queue Debouncing and Dispatch Flow
Sources: [src/state/store.tsx:1-12](), [src/state/store.tsx:70-71](), [src/state/bot-patch-queue.ts:1-50]()

### Key Async Behaviors
1.  **Debounced PATCH**: `updateBot` dispatches changes through `createBotPatchQueue` to batch and debounce HTTP `PATCH /api/bots/:id` requests, avoiding disk thrashing on `bots.json` [src/state/store.tsx:70-71](), [src/state/bot-patch-queue.ts:1-50]().
2.  **Message Sending**: The `send` action dispatches `POST /api/bots/:id/messages` or handles steering sequences [src/state/store.tsx:25]().
3.  **Resync on Reconnect (`loadAll`)**: If the SSE connection drops and recovers, `loadAll()` re-fetches all server entities (`/api/bots`, `/api/groups`, `/api/instances`, `/api/config`) to reconcile state [src/state/store.tsx:1-12]().
4.  **Session Bootstrap in `src/main.tsx`**: The application entry point mounts `StoreProvider` around the root component tree, initializing storage state and bootstrap data routines upon DOM load.

Sources: [src/state/store.tsx:1-12](), [src/state/bot-patch-queue.ts:1-50](), [src/main.tsx:1-50]()

---

## Task Management & Transcript Contexts

Tasks isolate execution contexts and transcripts under bots:
*   **Context Isolation**: Each task maintains its own `threadId`, token usage statistics, and working directory (`cwd`) [src/state/store.tsx:1-117]().
*   **Task Switching**: The `switchTask` action modifies the active `threadId` pointer for a bot instance [src/state/store.tsx:1-117]().
*   **Renaming**: Task renames execute local state updates immediately, followed by asynchronous persistence via server synchronization [src/state/store.test.ts:1-100]().

Sources: [src/state/store.tsx:1-117](), [src/state/store.test.ts:1-100]()

---

# Page: Chat View & Message Rendering

# Chat View & Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/features/voice-and-memory.mdx](apps/docs/content/docs/features/voice-and-memory.mdx)
- [docs/superpowers/specs/2026-09-25-live-call-bar-design.md](docs/superpowers/specs/2026-09-25-live-call-bar-design.md)
- [docs/verification/assets/mobile-code-blocks/after-390.png](docs/verification/assets/mobile-code-blocks/after-390.png)
- [docs/verification/assets/mobile-code-blocks/before-390.png](docs/verification/assets/mobile-code-blocks/before-390.png)
- [docs/verification/chat-ui.md](docs/verification/chat-ui.md)
- [docs/verification/live-calls.md](docs/verification/live-calls.md)
- [docs/voice-mode.md](docs/voice-mode.md)
- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [scripts/testing/control-omb-ui.e2e.test.ts](scripts/testing/control-omb-ui.e2e.test.ts)
- [scripts/testing/mobile-code-blocks-ui.e2e.test.ts](scripts/testing/mobile-code-blocks-ui.e2e.test.ts)
- [server/host/mcp-config.test.ts](server/host/mcp-config.test.ts)
- [server/live-access.test.ts](server/live-access.test.ts)
- [server/live-access.ts](server/live-access.ts)
- [server/pages/bundle.test.ts](server/pages/bundle.test.ts)
- [shared/ask-question.test.ts](shared/ask-question.test.ts)
- [shared/ask-question.ts](shared/ask-question.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/ActivityRun.tsx](src/components/ActivityRun.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/CallRecordRow.memo.test.ts](src/components/CallRecordRow.memo.test.ts)
- [src/components/CallRecordRow.test.ts](src/components/CallRecordRow.test.ts)
- [src/components/CallRecordRow.tsx](src/components/CallRecordRow.tsx)
- [src/components/CallSheet.test.ts](src/components/CallSheet.test.ts)
- [src/components/CallSheet.tsx](src/components/CallSheet.tsx)
- [src/components/ChatMarkdown.block-actions.test.ts](src/components/ChatMarkdown.block-actions.test.ts)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/ChatView.progress-lines.test.ts](src/components/ChatView.progress-lines.test.ts)
- [src/components/ChatView.via-call.test.ts](src/components/ChatView.via-call.test.ts)
- [src/components/ConnectorCard.test.ts](src/components/ConnectorCard.test.ts)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/OptionCard.test.ts](src/components/OptionCard.test.ts)
- [src/components/OptionCard.tsx](src/components/OptionCard.tsx)
- [src/components/QuestionCard.answer.test.ts](src/components/QuestionCard.answer.test.ts)
- [src/components/QuestionCard.test.ts](src/components/QuestionCard.test.ts)
- [src/components/QuestionCard.tsx](src/components/QuestionCard.tsx)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/components/ToolActivity.full.test.ts](src/components/ToolActivity.full.test.ts)
- [src/components/ToolActivity.simple.test.ts](src/components/ToolActivity.simple.test.ts)
- [src/components/ToolActivity.tsx](src/components/ToolActivity.tsx)
- [src/components/TurnNarrationRun.tsx](src/components/TurnNarrationRun.tsx)
- [src/components/lazy-screens.test.ts](src/components/lazy-screens.test.ts)
- [src/components/lazy-screens.tsx](src/components/lazy-screens.tsx)
- [src/lib/activity-runs.test.ts](src/lib/activity-runs.test.ts)
- [src/lib/activity-runs.ts](src/lib/activity-runs.ts)
- [src/lib/call-record.test.ts](src/lib/call-record.test.ts)
- [src/lib/call-record.ts](src/lib/call-record.ts)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/lib/focus-message.load.test.ts](src/lib/focus-message.load.test.ts)
- [src/lib/focus-message.test.ts](src/lib/focus-message.test.ts)
- [src/lib/focus-message.ts](src/lib/focus-message.ts)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The `ChatView` and `GroupView` components serve as the primary interactive interfaces for bot conversations and multi-agent rooms in OpenMausBot's React frontend. This leaf page documents the complete rendering pipeline, including `ChatMarkdown` parsing, Shiki syntax highlighting, markdown render caching, code block utilities, message attachment galleries, activity runs (`ToolActivity`), inspector/run log, and structured question/option cards.

---

## 1. Component Architecture & Message Data Flow

The frontend state architecture transforms centralized application state into structured UI components. The `StoreProvider` supplies `AppState` containing message transcripts, streaming fragments, and active thread IDs [src/state/store.tsx:73-109](). These messages are parsed and rendered based on their `kind` attribute (`text`, `activity`, `options`, `screen`, `connector`, `secret`, `routine.run`, `goal.run`) [src/lib/taskTimeline.ts:5-13]().

**Diagram: Natural Language Space to Code Entity Space — State & Message Mapping**
```mermaid
graph TD
    subgraph "StateStore[src/state/store.tsx]"
        AppState[AppState] --> BotRecord[BotRecord]
        BotRecord --> MessageList[messages]
        AppState --> StreamingMap[streaming]
    end

    subgraph "ComponentRegistry[src/components]"
        MessageList --> ChatView[ChatView.tsx]
        MessageList --> GroupView[GroupView.tsx]
        ChatView --> ChatMarkdown[ChatMarkdown.tsx]
        ChatView --> ToolActivity[ToolActivity.tsx]
        ChatView --> AttachmentGallery[AttachmentGallery.tsx]
        StreamingMap --> StreamingBubble[StreamingTextBubble]
    end

    subgraph "ProjectionEngine[src/lib]"
        MessageList --> GroupActivity[groupActivityRuns]
        MessageList --> TimelineEvents[timelineEvents]
    end

    GroupActivity --> RunCard[ActivityTranscriptRun]
    TimelineEvents --> RunLog[RunLog.tsx]
```
Sources: [src/state/store.tsx:73-109](), [src/components/ChatMarkdown.tsx:1-188](), [src/lib/activity-runs.ts:1-30](), [src/lib/taskTimeline.ts:5-23]()

---

## 2. ChatMarkdown Renderer & Render Cache

Bot messages and markdown-rich text are processed by `ChatMarkdown` [src/components/ChatMarkdown.tsx:10-188](), which integrates `react-markdown`, `remark-gfm`, and `remark-math` [src/components/ChatMarkdown.tsx:3-5]().

### Key Rendering Behaviors & Caching
*   **Markdown Render Cache**: To prevent re-parsing large markdown trees on every render commit, messages utilize a bounded render cache (`createMarkdownRenderCache`) [src/components/ChatMarkdown.tsx:13](), [src/lib/markdown-render-cache.ts:1-64]() tested in [src/components/ChatMarkdown.test.ts:77-102]().
*   **Lazy Shiki Highlighting**: Code blocks are processed using `shiki` with dual light/dark themes (`github-light-default` and `github-dark-default`) [src/components/ChatMarkdown.test.ts:114-134]().
*   **Soft Line Breaks**: `remarkSoftBreaks` converts single line breaks in agent replies into actual line breaks rather than spaces [src/components/ChatMarkdown.tsx:96-113]().
*   **Math Normalization**: KaTeX typesets mathematical delimiters (`messageNeedsKatex`, `ensureChatKatex`) [src/components/ChatMarkdown.test.ts:106-122]().
*   **Local File Interception**: Markdown links targeting absolute local paths or `file://` URIs are normalized via `chatUrlTransform` and `localFilePath` [src/components/ChatMarkdown.tsx:44-77]().
*   **Bidi Isolation**: Text direction helper `textDirection` evaluates strong Unicode RTL blocks (`RTL_LETTER`) to isolate mixed-language rendering [src/components/ChatMarkdown.tsx:135-140]().

### Code Block Utilities
Source code snippets support line counts, language name normalization, and file export helpers defined in `src/lib/code-block.ts`:
*   `getLanguageDisplayName(lang)`: Maps raw language identifiers to user-friendly labels [src/lib/code-block.ts:7-112]().
*   `parseFenceInfo(meta)`: Extracts snippet titles and highlighted line ranges from code fence metadata [src/lib/code-block.ts:1-50]().
*   `downloadSnippetFile(filename, code)`: Triggers client-side blob downloads with automatic URL revocation [src/lib/code-block.test.ts:144-163]().

Sources: [src/components/ChatMarkdown.tsx:1-140](), [src/components/ChatMarkdown.test.ts:1-134](), [src/lib/code-block.ts:1-223](), [src/lib/markdown-render-cache.ts:1-64]()

---

## 3. Attachment Gallery & Secure File Ingestion

The message-level attachment gallery (`MessageAttachmentGallery`) combines explicitly uploaded attachments with local files referenced inside bot-generated Markdown [src/components/AttachmentGallery.tsx:1-93]().

### Security & Ingestion Pipeline
*   **Markdown Link Extraction**: `collectMessageFiles` walks the markdown AST (incorporating Windows path extensions) to locate valid local links while ignoring code blocks, quoted text, and remote URLs [src/components/AttachmentGallery.tsx:46-73]().
*   **Server Authorization**: Interactive elements and media components fetch files through the harness server's strict endpoint `/api/threads/:threadId/messages/:messageId/file` [src/components/AttachmentGallery.test.ts:98-110]().
*   **File Roots Validation**: `messageFileRoots` restricts file access to the active conversation root, sender workspace, and designated attachments directory [server/message-file.ts:23-36]().
*   **Lazy Video Loading**: Videos require explicit user triggering (`loadMessageVideo`), enforcing strict MIME type validation (`video/mp4`, `video/webm`, `video/quicktime`) and the 25MB size limit (`FILE_MAX_BYTES`) [src/components/AttachmentGallery.tsx:97-132](), [server/message-file.ts:14]().

Sources: [src/components/AttachmentGallery.tsx:1-132](), [src/components/AttachmentGallery.test.ts:1-133](), [server/message-file.ts:1-36]()

---

## 4. Activity Runs & ToolActivity

Bots executing multi-step tasks emit numerous tool call chips that can clutter the conversation transcript. OpenMausBot groups these steps using `groupActivityRuns` [src/lib/activity-runs.ts:129-166]() and renders individual steps via `ToolActivity` [src/components/ToolActivity.tsx:16-57]().

### Folding Rules & Component Design
*   **Foldable Criteria**: Consecutive completed tool steps (`tool.ok === true`) that are not navigation chips (`comm` or `threadRef`) or failed steps are folded into a single expandable run row [src/lib/activity-runs.ts:32-42]().
*   **Transcript Preservation**: Text messages between tool stretches break the run, ensuring explanations always separate execution blocks [src/lib/activity-runs.test.ts:33-36]().
*   **ToolActivity Fetching**: Clipped steps (`tool.clipped`) dynamically fetch full output on expand through the `useFullOutput` hook hitting `/api/threads/:threadId/messages/:messageId/tool` [src/components/ToolActivity.tsx:18, 62-78]().
*   **Status Indicators**: `statusActivity` parses recovery notices, model notes, and stopped turns from activity names [src/lib/activity-runs.ts:16-30]().

**Diagram: Natural Language Space to Code Entity Space — Tool Execution & Activity Folding**
```mermaid
graph TD
    subgraph "TranscriptSpace[src/state/store.tsx]"
        Messages[MessageArray] --> GroupRuns[groupActivityRuns]
    end

    subgraph "ActivityProcessing[src/lib/activity-runs.ts]"
        GroupRuns --> CheckFoldable[foldable]
        CheckFoldable -->|SuccessChain| RunItem[TranscriptRunItem]
        CheckFoldable -->|SingleOrFailed| MessageItem[TranscriptMessageItem]
    end

    subgraph "UISpace[src/components/ToolActivity.tsx]"
        MessageItem --> ToolComp[ToolActivity]
        ToolComp --> DetailsToggle[onToggle]
        DetailsToggle -->|ClippedOutput| UseFullOutput[useFullOutput]
        UseFullOutput --> APIEndpoint[GETToolEndpoint]
    end
```
Sources: [src/lib/activity-runs.ts:1-166](), [src/lib/activity-runs.test.ts:1-141](), [src/components/ToolActivity.tsx:16-78]()

---

## 5. Task Timeline & Inspector Run Log

The task timeline component translates persisted transcripts into a verifiable execution log without making assumptions about unrecorded actions [src/lib/taskTimeline.ts:1-66]().

### Projection Logic (`timelineEvents`)
*   **Observed Tasks**: User inputs initiate a task or mark subsequent inputs [src/lib/taskTimeline.ts:30-40]().
*   **Tool Executions**: Activity messages evaluate tool outcomes (`ok: true` -> `complete`, `ok: false` or error prefix -> `failed`, absent -> `running`) [src/lib/taskTimeline.ts:41-52]().
*   **Secret Redaction**: `runLogText` applies `redactsSecretsInText` across all commands and tool arguments before exporting or displaying diagnostics [src/lib/taskTimeline.ts:1,64-66](), [server/task-timeline.test.ts:39-53]().

Sources: [src/lib/taskTimeline.ts:1-66](), [server/task-timeline.test.ts:1-61]()

---

## 6. Question & Option Cards

Structured questions from provider tools (such as Claude Code's `AskUserQuestion`) and interactive UI prompts are rendered via `OptionCard` [src/components/OptionCard.tsx:30-113]() backed by validation logic in `shared/ask-question.ts`.

### Parsing & State Management
*   **Payload Validation**: `parseAskQuestions` and `parseAsyncQuestions` validate bot-authored questions against strict limits (`MAX_QUESTIONS = 6`, `MAX_OPTIONS = 12`, `MAX_QUESTION_TEXT = 8000`) [shared/ask-question.ts:11-137](), tested in [shared/ask-question.test.ts:43-114]().
*   **Option Card Behaviors**: `OptionCard` handles onboarding quizzes, engine switch prompts, and structured questions, checking `shouldHideOnboardingCard` and `canDismissOptionCard` [src/components/OptionCard.tsx:12-28]().
*   **Choice Selection**: `parseChoices` extracts flat string options or structured choice items (`{ label, description }`) for client-side rendering [shared/ask-question.ts:154-166]().

Sources: [shared/ask-question.ts:1-170](), [shared/ask-question.test.ts:1-172](), [src/components/OptionCard.tsx:1-113]()

---

# Page: Composer, Attachments & Voice Input

# Composer, Attachments & Voice Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/startup-cache-eviction.mjs](electron/startup-cache-eviction.mjs)
- [electron/startup-cache-eviction.node-test.mjs](electron/startup-cache-eviction.node-test.mjs)
- [scripts/testing/reply-focus-ui.e2e.test.ts](scripts/testing/reply-focus-ui.e2e.test.ts)
- [server/attachments-startup.test.ts](server/attachments-startup.test.ts)
- [server/attachments.test.ts](server/attachments.test.ts)
- [server/attachments.ts](server/attachments.ts)
- [server/compaction-summary.test.ts](server/compaction-summary.test.ts)
- [server/composer-attachments.test.ts](server/composer-attachments.test.ts)
- [server/helper-model.e2e.test.ts](server/helper-model.e2e.test.ts)
- [server/host/skill-switch-host.test.ts](server/host/skill-switch-host.test.ts)
- [server/host/skill-switch-host.ts](server/host/skill-switch-host.ts)
- [server/live-call-controller.test.ts](server/live-call-controller.test.ts)
- [server/live-call-controller.ts](server/live-call-controller.ts)
- [server/live-call.e2e.test.ts](server/live-call.e2e.test.ts)
- [server/live-call.test.ts](server/live-call.test.ts)
- [server/live-call.ts](server/live-call.ts)
- [server/routes/live.test.ts](server/routes/live.test.ts)
- [server/routes/live.ts](server/routes/live.ts)
- [server/side-jobs.test.ts](server/side-jobs.test.ts)
- [server/side-jobs.ts](server/side-jobs.ts)
- [server/skill-review.test.ts](server/skill-review.test.ts)
- [server/skill-review.ts](server/skill-review.ts)
- [server/skill-switch.test.ts](server/skill-switch.test.ts)
- [server/skill-switch.ts](server/skill-switch.ts)
- [src/components/CallView.live-mode.test.ts](src/components/CallView.live-mode.test.ts)
- [src/components/CallView.tsx](src/components/CallView.tsx)
- [src/components/ChatView.voice.test.ts](src/components/ChatView.voice.test.ts)
- [src/components/ComposerAttachments.tsx](src/components/ComposerAttachments.tsx)
- [src/components/GroupCallView.tsx](src/components/GroupCallView.tsx)
- [src/components/LiveCallBar.render.test.ts](src/components/LiveCallBar.render.test.ts)
- [src/components/LiveCallBar.test.ts](src/components/LiveCallBar.test.ts)
- [src/components/LiveCallBar.tsx](src/components/LiveCallBar.tsx)
- [src/components/LiveCallPill.test.ts](src/components/LiveCallPill.test.ts)
- [src/components/LiveCallSettings.tsx](src/components/LiveCallSettings.tsx)
- [src/components/LiveProviderSettings.tsx](src/components/LiveProviderSettings.tsx)
- [src/components/ProIntroduction.test.ts](src/components/ProIntroduction.test.ts)
- [src/components/ProIntroduction.tsx](src/components/ProIntroduction.tsx)
- [src/components/VoiceNoteBubble.test.ts](src/components/VoiceNoteBubble.test.ts)
- [src/components/VoiceNoteBubble.tsx](src/components/VoiceNoteBubble.tsx)
- [src/components/composer-simple.ts](src/components/composer-simple.ts)
- [src/lib/composer-attachments.test.ts](src/lib/composer-attachments.test.ts)
- [src/lib/composer-attachments.ts](src/lib/composer-attachments.ts)
- [src/lib/intake-files.test.ts](src/lib/intake-files.test.ts)
- [src/lib/live-call-media.test.ts](src/lib/live-call-media.test.ts)
- [src/lib/live-call-media.ts](src/lib/live-call-media.ts)

</details>



This page covers the technical implementation of the `Composer` React component, the file and image attachment pipeline (`src/lib/composer-attachments.ts` and `server/attachments.ts`), queued messages and steering, and native voice input along with call modes (`CallView.tsx`, `GroupCallView.tsx`, and `server/live-call-controller.ts`).

---

## 1. Implementation Overview & Message Dispatch

The chat composer manages local input state and coordinates with the global application store via `useStore` [src/components/CallView.tsx:8](). It handles text input, file drops, paste detection, native voice transcription controls, and model steering.

When a message is sent or a call is initiated, the component triggers actions via `CallTargetButton` [src/components/CallView.tsx:65-91](), tracking analytics events linked to the underlying model's instance ID [src/components/CallView.tsx:58]().

Sources: [src/components/CallView.tsx:8-58](), [src/components/CallView.tsx:65-91]()

---

## 2. Attachments & File Intake

Attachments support structured paste summaries, regular files, and inline images defined across `src/lib/composer-attachments.ts` [src/lib/composer-attachments.ts:14-34]() and processed by `server/attachments.ts` [server/attachments.ts:18-37]().

### Storage and Quotas (`server/attachments.ts`)
* **Locations & Limits**: Uploaded and dropped assets are stored durably under `~/.openmausbot/attachments` (`ATTACHMENTS_DIR`) so local CLI engines can read them by absolute path [server/attachments.ts:20](). Images are capped at `IMAGE_MAX_BYTES` (10MB) [server/attachments.ts:22]() and general files at `FILE_MAX_BYTES` [server/attachments.ts:15](). The aggregate volume across the data directory is bounded by `ATTACHMENTS_MAX_BYTES` (defaulting to 512MB, or 8GB on Cloud homes) [server/attachments.ts:24-37]().
* **Idempotency & UUIDs**: Uploads use verified UUID upload IDs (`validateAttachmentUploadId`) to make retries safe [server/attachments.ts:117-124](). If a success response is lost client-side, retrying with the same upload ID returns the existing committed attachment rather than duplicating files [server/attachments.test.ts:135-147]().
* **Prompt Formatting**: Prompts incorporate attachments via escaped XML-like tags generated by `composeMessage` [src/lib/composer-attachments.test.ts:86-91]() and parsed back via `splitTranscriptAttachments` [src/lib/composer-attachments.test.ts:110-120]().

### UI and Drag-and-Drop (`src/components/ComposerAttachments.tsx`)
`ComposerAttachments` manages window-wide file drop events with depth tracking to prevent drag-state flickering [src/components/ComposerAttachments.tsx:46-61](). It queries native file paths via `window.ogb?.getPathForFile` [src/components/ComposerAttachments.tsx:18-20](). Pastes exceeding `PASTE_CHARS` (900 chars) or `PASTE_LINES` (12 lines) automatically convert into collapsible chips [src/lib/composer-attachments.ts:71-76]().

Sources: [src/lib/composer-attachments.ts:14-34](), [server/attachments.ts:18-37](), [src/components/ComposerAttachments.tsx:18-61](), [src/lib/composer-attachments.test.ts:86-120](), [server/attachments.test.ts:135-147]()

---

## 3. Queued Messages & Steering

When a bot is currently busy processing a turn, sending an additional message queues it rather than rejecting it with a conflict.

* **Queue Mechanics**: Pending items are saved in follow-up queues and in-memory routing maps. Once the running turn settles, waiting prompts are combined into a single follow-up turn.
* **Steering Integration**: Users can steer running turns during active execution windows, injecting immediate context or conversational corrections into the model supervisor loop.

Sources: [server/live-call-controller.ts:40-42](), [server/live-call.e2e.test.ts:31-37]()

---

## 4. Native Voice Input, Call Modes & Live Call Controller

### Dictation via `window.ogb` and `speech-helper.swift`
macOS speech-to-text dictation runs via a compiled Swift helper binary controlled through the preload bridge `window.ogb` [src/components/CallView.tsx:104](). 
* It utilizes Apple's `SFSpeechRecognizer` and `AVAudioEngine` to capture microphone input [src/components/CallView.tsx:1-3]().
* It streams NDJSON objects back to the parent process.
* Optional silence endpointing automatically finalizes audio streams after periods of quiet [src/components/CallView.tsx:1-3]().

### CallView & GroupCallView
Voice calls (`CallView.tsx` [src/components/CallView.tsx:1]() and `GroupCallView.tsx` [src/components/GroupCallView.tsx:31-48]()) establish a **half-duplex** conversation loop:
* The microphone is active only when the bot is not speaking, avoiding acoustic echo cancellation issues that would cause infinite feedback loops [src/components/CallView.tsx:1-3]().
* Activity steps are read aloud in real-time via the TTS speaker engine (`speaker.speak`) so waiting periods sound like a working assistant [src/components/CallView.tsx:16](), [src/components/GroupCallView.tsx:10]().

### Live Call Controller (`server/live-call-controller.ts`)
The `LiveCallController` coordinates real-time audio sessions, WebRTC/SDP negotiation, and sideband state synchronization [server/live-call-controller.ts:146-158]().
* **Session Management**: Handles concurrent call locking (`LiveCallBusyError`) [server/live-call-controller.ts:65-71](), key validation (`LiveSessionError`) [server/live-call-controller.ts:73-77](), and client capability reporting.
* **Transcript & Tool Sync**: Manages live transcripts (`LiveTranscript`), commentary chunks, tool approval cards, and voice prompt synthesis [server/live-call-controller.ts:104-137]().

Sources: [src/components/CallView.tsx:1-104](), [src/components/GroupCallView.tsx:10-48](), [server/live-call-controller.ts:43-158]()

---

## 5. Architecture & Code Entity Diagrams

### Diagram: "Composer Data Flow & Code Entities"
```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_COMP["User Input & Drop"] --> NL_ATTACH["File / Image Attachments"]
    NL_ATTACH --> NL_CALL["Voice Dictation & Call Mode"]
  end

  subgraph "Code Entity Space"
    CallView["CallView.tsx"]
    ComposerAttachments["ComposerAttachments.tsx"]
    ComposerAttachmentsLib["src/lib/composer-attachments.ts"]
    ServerAttachments["server/attachments.ts"]
    LiveCallController["server/live-call-controller.ts"]
  end

  NL_COMP --> CallView
  NL_ATTACH --> ComposerAttachments
  ComposerAttachments --> ComposerAttachmentsLib
  ComposerAttachmentsLib --> ServerAttachments
  NL_CALL --> LiveCallController
```
Sources: [src/components/CallView.tsx:8-61](), [src/components/ComposerAttachments.tsx:18-61](), [src/lib/composer-attachments.ts:14-34](), [server/attachments.ts:18-37](), [server/live-call-controller.ts:146-158]()

### Diagram: "Live Call & Voice Loop State Machine"
```mermaid
graph TD
  subgraph "Natural Language Space"
    VOICE_START["Voice Call Requested"] --> SOCKET_CONN["Audio Socket Setup"]
    SOCKET_CONN --> LIVE_STATE["Active Live Call Session"]
    LIVE_STATE --> TTS_SPEAK["TTS Audio Output"]
  end

  subgraph "Code Entity Space"
    StartMethod["LiveCallController.start"] --> CreateSession["LiveCallController.createSession"]
    CreateSession --> OpenSocket["LiveCallController.openSocket"]
    OpenSocket --> LiveStatus["LiveCallState: live"]
    LiveStatus --> SpeakerSpeak["speaker.speak"]
  end

  VOICE_START --> StartMethod
  SOCKET_CONN --> CreateSession
  SOCKET_CONN --> OpenSocket
  LIVE_STATE --> LiveStatus
  TTS_SPEAK --> SpeakerSpeak
```
Sources: [server/live-call-controller.ts:146-158](), [src/components/CallView.tsx:16](), [src/components/GroupCallView.tsx:10]()

---

# Page: Sidebar, Threads & Navigation

# Sidebar, Threads & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hidden-routine-unread.png](docs/hidden-routine-unread.png)
- [docs/verification/evidence/simple-sidebar/after-rail.jpg](docs/verification/evidence/simple-sidebar/after-rail.jpg)
- [docs/verification/evidence/simple-sidebar/fade-end-dark.jpg](docs/verification/evidence/simple-sidebar/fade-end-dark.jpg)
- [docs/verification/evidence/simple-sidebar/fade-end-light.jpg](docs/verification/evidence/simple-sidebar/fade-end-light.jpg)
- [docs/verification/evidence/simple-sidebar/fade-middle-dark.jpg](docs/verification/evidence/simple-sidebar/fade-middle-dark.jpg)
- [docs/verification/evidence/simple-sidebar/fade-middle-light.jpg](docs/verification/evidence/simple-sidebar/fade-middle-light.jpg)
- [docs/verification/evidence/simple-sidebar/fade-top-dark.jpg](docs/verification/evidence/simple-sidebar/fade-top-dark.jpg)
- [docs/verification/evidence/simple-sidebar/fade-top-light.jpg](docs/verification/evidence/simple-sidebar/fade-top-light.jpg)
- [electron/chrome-rail.d.mts](electron/chrome-rail.d.mts)
- [server/independent-task-store.test.ts](server/independent-task-store.test.ts)
- [src/components/AccountMove.test.ts](src/components/AccountMove.test.ts)
- [src/components/AccountMove.tsx](src/components/AccountMove.tsx)
- [src/components/BotModelBadge.test.ts](src/components/BotModelBadge.test.ts)
- [src/components/BotModelBadge.tsx](src/components/BotModelBadge.tsx)
- [src/components/BotThreads.test.ts](src/components/BotThreads.test.ts)
- [src/components/CallView.start-request.test.ts](src/components/CallView.start-request.test.ts)
- [src/components/ChatHeadPill.test.ts](src/components/ChatHeadPill.test.ts)
- [src/components/ChatHeadPill.tsx](src/components/ChatHeadPill.tsx)
- [src/components/ChatMoreMenu.test.ts](src/components/ChatMoreMenu.test.ts)
- [src/components/ChatMoreMenu.tsx](src/components/ChatMoreMenu.tsx)
- [src/components/Composer.simple.test.ts](src/components/Composer.simple.test.ts)
- [src/components/ComposerPlusMenu.tsx](src/components/ComposerPlusMenu.tsx)
- [src/components/DesktopWorkspaceSwitcher.test.ts](src/components/DesktopWorkspaceSwitcher.test.ts)
- [src/components/DesktopWorkspaceSwitcher.tsx](src/components/DesktopWorkspaceSwitcher.tsx)
- [src/components/NotificationsPanel.test.ts](src/components/NotificationsPanel.test.ts)
- [src/components/NotificationsPanel.tsx](src/components/NotificationsPanel.tsx)
- [src/components/RoomMoreMenu.test.ts](src/components/RoomMoreMenu.test.ts)
- [src/components/Sidebar.header.test.ts](src/components/Sidebar.header.test.ts)
- [src/components/Sidebar.pinned-circle-threads.test.ts](src/components/Sidebar.pinned-circle-threads.test.ts)
- [src/components/Sidebar.rows.test.ts](src/components/Sidebar.rows.test.ts)
- [src/components/Sidebar.simple-layout.test.ts](src/components/Sidebar.simple-layout.test.ts)
- [src/components/Sidebar.simple-mode.test.ts](src/components/Sidebar.simple-mode.test.ts)
- [src/components/SidebarAttentionPanel.test.ts](src/components/SidebarAttentionPanel.test.ts)
- [src/components/SidebarAttentionPanel.tsx](src/components/SidebarAttentionPanel.tsx)
- [src/components/SidebarBotActivity.test.ts](src/components/SidebarBotActivity.test.ts)
- [src/components/SidebarBotActivity.tsx](src/components/SidebarBotActivity.tsx)
- [src/components/SidebarBotListItem.expansion.test.ts](src/components/SidebarBotListItem.expansion.test.ts)
- [src/components/SidebarBotListItem.test.ts](src/components/SidebarBotListItem.test.ts)
- [src/components/SidebarFooter.tsx](src/components/SidebarFooter.tsx)
- [src/components/SidebarFooterNav.test.ts](src/components/SidebarFooterNav.test.ts)
- [src/components/SidebarFooterNav.tsx](src/components/SidebarFooterNav.tsx)
- [src/components/SidebarGroupThreadList.tsx](src/components/SidebarGroupThreadList.tsx)
- [src/components/SidebarPinnedThreadsPanel.test.ts](src/components/SidebarPinnedThreadsPanel.test.ts)
- [src/components/SidebarPinnedThreadsPanel.tsx](src/components/SidebarPinnedThreadsPanel.tsx)
- [src/components/SidebarPopoverMenu.anchored.test.ts](src/components/SidebarPopoverMenu.anchored.test.ts)
- [src/components/SidebarPopoverMenu.test.ts](src/components/SidebarPopoverMenu.test.ts)
- [src/components/SidebarPopoverMenu.tsx](src/components/SidebarPopoverMenu.tsx)
- [src/components/SidebarProfileMenu.test.ts](src/components/SidebarProfileMenu.test.ts)
- [src/components/SidebarProfileMenu.tsx](src/components/SidebarProfileMenu.tsx)
- [src/components/SidebarResizeHandle.tsx](src/components/SidebarResizeHandle.tsx)
- [src/components/SidebarRowMarkers.tsx](src/components/SidebarRowMarkers.tsx)
- [src/components/SidebarSimpleRail.tsx](src/components/SidebarSimpleRail.tsx)
- [src/components/SidebarSimpleTop.tsx](src/components/SidebarSimpleTop.tsx)
- [src/components/SidebarThreadRow.test.ts](src/components/SidebarThreadRow.test.ts)
- [src/components/SidebarThreadRow.tsx](src/components/SidebarThreadRow.tsx)
- [src/components/SidebarTiles.test.ts](src/components/SidebarTiles.test.ts)
- [src/components/SidebarTiles.tsx](src/components/SidebarTiles.tsx)
- [src/components/TaskPicker.test.ts](src/components/TaskPicker.test.ts)
- [src/components/TaskPicker.tsx](src/components/TaskPicker.tsx)
- [src/components/TaskPicker.visibility.test.ts](src/components/TaskPicker.visibility.test.ts)
- [src/components/ThemeRow.tsx](src/components/ThemeRow.tsx)
- [src/components/WindowFrameBar.test.ts](src/components/WindowFrameBar.test.ts)
- [src/components/WindowFrameBar.tsx](src/components/WindowFrameBar.tsx)
- [src/components/touch-actions.test.ts](src/components/touch-actions.test.ts)
- [src/lib/bot-unread.test.ts](src/lib/bot-unread.test.ts)
- [src/lib/bot-unread.ts](src/lib/bot-unread.ts)
- [src/lib/chrome-rail.ts](src/lib/chrome-rail.ts)
- [src/lib/plain-preview.test.ts](src/lib/plain-preview.test.ts)
- [src/lib/plain-preview.ts](src/lib/plain-preview.ts)
- [src/lib/search-disclosure.test.ts](src/lib/search-disclosure.test.ts)
- [src/lib/search-disclosure.ts](src/lib/search-disclosure.ts)
- [src/lib/task-title.ts](src/lib/task-title.ts)
- [src/one-home-preview.tsx](src/one-home-preview.tsx)

</details>



This page details the implementation of the navigation rail, task threads, attention indicators, and management menus in OpenMausBot. The sidebar subsystem coordinates agent lifecycle operations, multi-thread switching via `TaskPicker`, cross-bot attention monitoring (`SidebarBotActivity`), layout modes, preference persistence, and popover menus.

---

## Sidebar Layout Modes & Preferences

The sidebar adapts to two primary interface paradigms governed by user settings: **Advanced mode** (exposing full thread trees per bot) and **Simple mode** (presenting a bot-first roster with contextual attention rows) [src/components/Sidebar.simple-mode.test.ts:70-85](). 

### Density and Roster Configuration
Layout densities are managed through utility preferences and support distinct rendering modes:
*   `comfortable`: Full labels, message previews, and spacious row padding [src/components/Sidebar.simple-mode.test.ts:88-91]().
*   `icons`: Collapsed rail displaying avatar portraits and status indicators only [src/components/Sidebar.simple-mode.test.ts:89-92]().

**Sources:**
*   [src/components/Sidebar.simple-mode.test.ts:70-108]()
*   [src/components/Sidebar.simple-layout.test.ts:109-125]()

---

## Thread Management & TaskPicker

OpenMausBot supports multiple concurrent conversation contexts (threads) per bot or group. A task represents a distinct transcript boundary and provider session, allowing long-running background routines and quick queries to exist side-by-side [src/components/TaskPicker.tsx:1-6]().

### Thread Visibility and Partitioning
Sidebar rows and thread switchers determine which threads remain visible using `visibleSidebarThreads` and partition assistant-opened helper threads via `partitionHelperThreads` [src/components/SidebarThreadRow.tsx:96-108]() [src/components/SidebarThreadRow.tsx:126-140]().

*   **Default Visibility**: Displays the six most recent open threads plus any thread demanding immediate attention [src/components/SidebarThreadRow.tsx:132-139]().
*   **Helper Thread Grouping**: Threads initiated automatically by bots (`openedBy`) that are unfiled and do not currently require user action are collapsed into a `HelperThreadGroup` [src/components/SidebarThreadRow.tsx:96-124]().

### TaskPicker Component
The `ConversationTaskPicker` component manages quick-switching between threads, renaming, pinning, and moving threads across projects [src/components/TaskPicker.tsx:76-104](). Pointer interactions are gated by `taskPickerPointerIntent` to distinguish single-select clicks from double-click rename triggers or context menus [src/components/TaskPicker.tsx:23-31]().

```mermaid
graph TD
    A["PointerEvent"] --> B{"EventTypeOrDetail"}
    B -- "dblclick or contextmenu" --> C["TriggerRenameAction"]
    B -- "click with detail >= 2" --> D["IgnoreEvent"]
    B -- "click with detail == 1" --> E["SelectTaskOrThread"]
```
*Sources:* [src/components/TaskPicker.tsx:23-31]()

**Sources:**
*   [src/components/SidebarThreadRow.tsx:96-140]()
*   [src/components/TaskPicker.tsx:23-44]()

---

## Bot Activity & Cross-Bot Attention

The sidebar surfaces active conversations across all agents through `SidebarBotActivity` [src/components/SidebarBotActivity.tsx:11-21]() and `crossBotAttentionThreads` [src/components/SidebarBotActivity.test.ts:63-77]().

### Cross-Bot Attention Inbox
When inspecting assistant execution states, the activity panel collects threads requiring user intervention across the entire bot fleet.
*   **Filtering**: Excludes hidden bots, routine runs (`routineRunId`), and unflagged idle threads [src/components/SidebarBotActivity.tsx:17-20]() [src/components/SidebarBotActivity.test.ts:91-96]().
*   **Ordering**: Flattened and sorted by attention priority (waiting for user input, active work, queue state, unread replies) [src/components/SidebarBotActivity.test.ts:63-77]().

**Sources:**
*   [src/components/SidebarBotActivity.tsx:11-38]()
*   [src/components/SidebarBotActivity.test.ts:63-116]()

---

## Menus, Popovers & Profile Controls

Navigation and context menus are built on top of a shared popover primitive (`SidebarPopoverMenu`) that handles keyboard navigation, viewport boundary clamping, and submenu positioning [src/components/SidebarPopoverMenu.tsx:48-72]().

### Popover Positioning & Keyboard Navigation
*   `anchoredMenuPosition`: Computes optimal placement relative to DOM trigger boxes, flipping vertically or horizontally to prevent clipping [src/components/SidebarPopoverMenu.tsx:48-58]().
*   `nextMenuIndex`: Implements arrow key navigation (`ArrowDown`, `ArrowUp`, `Home`, `End`) across menu item collections [src/components/SidebarPopoverMenu.tsx:80-89]().

### Profile and Chat Action Menus
*   `SidebarProfileMenu`: Coordinates account info, workspace place switches, update phase indicators (`updatePhase`), and helper utilities [src/components/SidebarProfileMenu.tsx:67-134]().
*   `useChatMoreItems`: Powers the ⋯ chat menu, providing transcript exports (`copyTranscriptToClipboard`, `downloadMarkdownTranscript`), usage summaries, and quick thread switches [src/components/ChatMoreMenu.tsx:26-144]().

**Sources:**
*   [src/components/SidebarPopoverMenu.tsx:48-89]()
*   [src/components/SidebarProfileMenu.tsx:67-134]()
*   [src/components/ChatMoreMenu.tsx:26-144]()

---

## Search, Navigation & Keyboard Shortcuts

The sidebar top region provides quick search access via `SidebarSearchToggle` and `SidebarSearchPill` [src/components/SidebarSimpleTop.tsx:26-73](). Users can filter active tasks across projects or instantly summon commands using keyboard shortcuts.

**Sources:**
*   [src/components/SidebarSimpleTop.tsx:26-73]()

---

## Data Flow & Architecture

### Natural Language to Code Entity Mapping: Sidebar & Activity

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["WaitingForYourInput"]
        NL2["HelperThreadsGroup"]
        NL3["CrossBotAttentionInbox"]
    end

    subgraph "CodeEntitySpace"
        CE1["task.activity === 'waiting-on-you'"]
        CE2["HelperThreadGroup()"]
        CE3["crossBotAttentionThreads()"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
```
*Sources:* [src/components/SidebarThreadRow.tsx:94](), [src/components/SidebarThreadRow.tsx:110](), [src/components/SidebarBotActivity.tsx:27]()

**Sources:**
*   [src/components/SidebarThreadRow.tsx:94]()
*   [src/components/SidebarThreadRow.tsx:110]()
*   [src/components/SidebarBotActivity.tsx:27]()

### Natural Language to Code Entity Mapping: Menus & Navigation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NNL1["PopoverMenuPosition"]
        NNL2["UpdatePhaseChecker"]
        NNL3["ChatTranscriptExport"]
    end

    subgraph "CodeEntitySpace"
        NCE1["anchoredMenuPosition()"]
        NCE2["updatePhase()"]
        NCE3["copyTranscriptToClipboard()"]
    end

    NNL1 --- NCE1
    NNL2 --- NCE2
    NNL3 --- NCE3
```
*Sources:* [src/components/SidebarPopoverMenu.tsx:48](), [src/components/SidebarProfileMenu.tsx:92](), [src/components/ChatMoreMenu.tsx:110]()

**Sources:**
*   [src/components/SidebarPopoverMenu.tsx:48]()
*   [src/components/SidebarProfileMenu.tsx:92]()
*   [src/components/ChatMoreMenu.tsx:110]()

### Thread Selection & Context Switch Flow

```mermaid
sequenceDiagram
    participant User as UserUI
    participant TP as TaskPicker.tsx
    participant Store as store.tsxDispatch
    participant Server as HarnessServer

    User->>TP: SelectThreadOrTaskItem
    TP->>Store: dispatch({ type: "switchTask", botId, threadId })
    Store->>Store: UpdateActiveThreadIdState
    Store->>Server: SyncActiveSessionState
    Server-->>Store: ReturnTranscriptMessages
    Store-->>User: Re-render ChatView with target transcript
```
*Sources:* [src/components/TaskPicker.tsx:97](), [src/state/store.tsx]()

**Sources:**
*   [src/components/TaskPicker.tsx:97]()
*   [src/state/store.tsx]()

---

# Page: Settings, Computer & Plugins Panels

# Settings, Computer & Plugins Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/multiple-accounts.mdx](apps/docs/content/docs/connected-apps/multiple-accounts.mdx)
- [apps/docs/content/docs/troubleshooting/connected-apps.mdx](apps/docs/content/docs/troubleshooting/connected-apps.mdx)
- [cloudflare/composio-broker/src/index.test.ts](cloudflare/composio-broker/src/index.test.ts)
- [cloudflare/composio-broker/src/index.ts](cloudflare/composio-broker/src/index.ts)
- [cloudflare/composio-broker/src/session-identity.test.ts](cloudflare/composio-broker/src/session-identity.test.ts)
- [docs/composio.md](docs/composio.md)
- [docs/superpowers/plans/2026-08-31-04-connector-scopes.md](docs/superpowers/plans/2026-08-31-04-connector-scopes.md)
- [docs/verification/tool-selection-after.jpg](docs/verification/tool-selection-after.jpg)
- [docs/verification/tool-selection-before.jpg](docs/verification/tool-selection-before.jpg)
- [docs/verification/usage-ledger.md](docs/verification/usage-ledger.md)
- [electron/credential-patch.mjs](electron/credential-patch.mjs)
- [electron/credential-patch.node-test.mjs](electron/credential-patch.node-test.mjs)
- [scripts/testing/computer-panel-focus-ui.e2e.test.ts](scripts/testing/computer-panel-focus-ui.e2e.test.ts)
- [scripts/testing/control-omb-ui.ts](scripts/testing/control-omb-ui.ts)
- [scripts/testing/presets-ui.e2e.test.ts](scripts/testing/presets-ui.e2e.test.ts)
- [scripts/testing/slack-management-ui.e2e.test.ts](scripts/testing/slack-management-ui.e2e.test.ts)
- [scripts/testing/team-canvas-ui.e2e.test.ts](scripts/testing/team-canvas-ui.e2e.test.ts)
- [scripts/testing/team-computers-ui.e2e.test.ts](scripts/testing/team-computers-ui.e2e.test.ts)
- [scripts/testing/team-lifecycle-ui.e2e.test.ts](scripts/testing/team-lifecycle-ui.e2e.test.ts)
- [scripts/testing/team-map-computers-ui.e2e.test.ts](scripts/testing/team-map-computers-ui.e2e.test.ts)
- [scripts/testing/team-share-ui.e2e.test.ts](scripts/testing/team-share-ui.e2e.test.ts)
- [scripts/testing/team-template-ui.e2e.test.ts](scripts/testing/team-template-ui.e2e.test.ts)
- [scripts/testing/tool-selection-ui.e2e.test.ts](scripts/testing/tool-selection-ui.e2e.test.ts)
- [scripts/testing/trust-controls-ui.e2e.test.ts](scripts/testing/trust-controls-ui.e2e.test.ts)
- [scripts/testing/usage-details-ui.e2e.test.ts](scripts/testing/usage-details-ui.e2e.test.ts)
- [server/bot-overview.test.ts](server/bot-overview.test.ts)
- [server/bot-overview.ts](server/bot-overview.ts)
- [server/composio-auth-configs.test.ts](server/composio-auth-configs.test.ts)
- [server/composio-project.ts](server/composio-project.ts)
- [server/composio-reuse.test.ts](server/composio-reuse.test.ts)
- [server/composio-session.ts](server/composio-session.ts)
- [server/composio.test.ts](server/composio.test.ts)
- [server/composio.ts](server/composio.ts)
- [server/connector-auth-config-hint.ts](server/connector-auth-config-hint.ts)
- [server/connector-proxy.test.ts](server/connector-proxy.test.ts)
- [server/connector-proxy.ts](server/connector-proxy.ts)
- [server/decider/config.ts](server/decider/config.ts)
- [server/decider/openrouter-models.ts](server/decider/openrouter-models.ts)
- [server/routes/config.ts](server/routes/config.ts)
- [server/routes/decider.ts](server/routes/decider.ts)
- [server/routes/sidebar-sections.ts](server/routes/sidebar-sections.ts)
- [server/usage-attribution.e2e.test.ts](server/usage-attribution.e2e.test.ts)
- [server/usage-attribution.test.ts](server/usage-attribution.test.ts)
- [server/usage-attribution.ts](server/usage-attribution.ts)
- [src/components/BotSettingsDialog.tsx](src/components/BotSettingsDialog.tsx)
- [src/components/MausBotWelcome.gate.test.ts](src/components/MausBotWelcome.gate.test.ts)
- [src/components/MausBotWelcome.tsx](src/components/MausBotWelcome.tsx)
- [src/components/NewBotDialog.test.ts](src/components/NewBotDialog.test.ts)
- [src/components/NewBotDialog.tsx](src/components/NewBotDialog.tsx)
- [src/components/PluginsPanel.navigation.test.ts](src/components/PluginsPanel.navigation.test.ts)
- [src/components/PluginsPanel.test.ts](src/components/PluginsPanel.test.ts)
- [src/components/PluginsPanel.tsx](src/components/PluginsPanel.tsx)
- [src/components/SidebarNewRoomPanel.ime.test.ts](src/components/SidebarNewRoomPanel.ime.test.ts)
- [src/components/SidebarNewRoomPanel.tsx](src/components/SidebarNewRoomPanel.tsx)
- [src/components/TeamCanvas.tsx](src/components/TeamCanvas.tsx)
- [src/components/TeamDialog.tsx](src/components/TeamDialog.tsx)
- [src/components/bot-panel/AvatarEditorCard.tsx](src/components/bot-panel/AvatarEditorCard.tsx)
- [src/components/bot-panel/Conversations.dom.test.ts](src/components/bot-panel/Conversations.dom.test.ts)
- [src/components/bot-panel/Conversations.tsx](src/components/bot-panel/Conversations.tsx)
- [src/components/bot-panel/LibraryTab.tsx](src/components/bot-panel/LibraryTab.tsx)
- [src/components/bot-panel/MemoryPage.text.test.ts](src/components/bot-panel/MemoryPage.text.test.ts)
- [src/components/bot-panel/PanelHero.tsx](src/components/bot-panel/PanelHero.tsx)
- [src/components/bot-panel/PanelShell.dom.test.ts](src/components/bot-panel/PanelShell.dom.test.ts)
- [src/components/bot-panel/PanelShell.tsx](src/components/bot-panel/PanelShell.tsx)
- [src/components/bot-panel/SettingsPage.tsx](src/components/bot-panel/SettingsPage.tsx)
- [src/components/bot-panel/page-registry.test.ts](src/components/bot-panel/page-registry.test.ts)
- [src/components/bot-panel/page-registry.ts](src/components/bot-panel/page-registry.ts)
- [src/components/bot-panel/pages.tsx](src/components/bot-panel/pages.tsx)
- [src/components/bot-panel/panel-link.test.ts](src/components/bot-panel/panel-link.test.ts)
- [src/components/bot-panel/panel-link.ts](src/components/bot-panel/panel-link.ts)
- [src/components/bot-settings/ToolSelectionCard.tsx](src/components/bot-settings/ToolSelectionCard.tsx)
- [src/lib/bot-creation-draft.test.ts](src/lib/bot-creation-draft.test.ts)
- [src/lib/computer-step.test.ts](src/lib/computer-step.test.ts)
- [src/lib/computer-step.ts](src/lib/computer-step.ts)
- [src/lib/create-configured-bot.test.ts](src/lib/create-configured-bot.test.ts)
- [src/lib/create-configured-bot.ts](src/lib/create-configured-bot.ts)
- [src/lib/launch-dialogs.test.ts](src/lib/launch-dialogs.test.ts)
- [src/lib/launch-dialogs.ts](src/lib/launch-dialogs.ts)
- [src/state/bot-creation.test.ts](src/state/bot-creation.test.ts)

</details>



This page documents the technical implementation of the global settings modal, per-bot settings dialogs and tabs, computer execution panels and phase machines, the plugins marketplace, usage analytics, and bot creation workflows within the OpenMausBot frontend and Node.js harness server.

---

## SettingsModal: Global Configuration

The `SettingsModal` (`[src/components/SettingsModal.tsx:1-4]`) is the primary interface for shared configuration across the application. Unlike per-bot settings managed in dedicated dialogs, these values govern the entire installation, including global user identity, secure API credentials, hardware environment allocations, and feature flags.

### Configuration Sections and Navigation
The modal organizes configuration into distinct logical categories (`[src/components/SettingsModal.tsx:42-61]()`):
*   **General**: Manages operator profile metadata (name, email) via `ProfileFields`, application updates, and thread/concurrency preferences.
*   **Connections**: Manages API keys and service integrations via `ApiKeyRow` covering Composio, Box, OpenCode, Anthropic, OpenAI-compatible endpoints, and xAI.
*   **Engines**: Provider-specific model parameterization and engine health validation via `EnginesSettings`.
*   **Companion & Computer**: Mobile pairing workflows, local VM modes (`[server/config.ts:36-39]()`), and VPS SSH targets (`[server/config.ts:60-71]()`).
*   **Usage**: Real-time consumption metrics and cost summaries (`[src/components/UsageSection.tsx:1-12]()`).

### Save-as-you-go Persistence
Fields such as profile editors utilize `onBlur` event handlers to immediately serialize changes via `PUT /api/config` (`[server/routes/config.ts:120-123]()`). Configuration changes are validated on the server using Zod schemas before being persisted transactionally via atomic file writes.

```mermaid
graph TD
    subgraph "Frontend UI"
        SM["SettingsModal.tsx"]
        PF["ProfileFields"]
        AK["ApiKeyRow"]
    end

    subgraph "API Boundary"
        PUT["PUT /api/config route in server/routes/config.ts"]
    end

    subgraph "Server Persistence"
        SC["server/config.ts loadConfig and saveConfig"]
        AT["server/atomic.ts writeFileAtomic"]
        CFG["~/.openmausbot/config.json"]
    end

    SM --> PF
    SM --> AK
    PF -- "onBlur save" --> PUT
    AK -- "onSubmit" --> PUT
    PUT --> SC
    SC -- "validate schema" --> AT
    AT --> CFG
```
Sources: [src/components/SettingsModal.tsx:42-118](), [server/routes/config.ts:120-123](), [server/config.ts:1-77]()

---

## BotSettingsDialog & Bot Panel Tabs

The `BotSettingsDialog` (`[src/components/BotSettingsDialog.tsx:39-42]()`) and associated panel shells (`[src/components/bot-panel/PanelShell.tsx]()`) provide granular configuration for individual bot instances.

### Sections & Derived State
Bot configuration is split into specialized sections (`[src/components/BotSettingsDialog.tsx:36-42]()`):
*   `IdentitySection` (`[src/components/bot-settings/IdentitySection.tsx]()`): Mascot expressions, avatar, name, and title.
*   `SoulSection` (`[src/components/bot-settings/SoulSection.tsx]()`): System prompt and behavioral instructions (`SoulField`).
*   `SkillsSection` (`[src/components/bot-settings/SkillsSection.tsx]()`): Assigned skills and tools.
*   `MemorySection` (`[src/components/bot-settings/MemorySection.tsx]()`): Memory persistence controls (`MemoryDoc`).
*   `RoutinesSection` (`[src/components/bot-settings/RoutinesSection.tsx]()`): Scheduled automation routines.
*   `AccessSection` (`[src/components/bot-settings/AccessSection.tsx]()`): Working folders (`WorkingFolder`), MCP servers (`McpServersCard`), and container integrations.
*   `ModelSection` (`[src/components/bot-settings/ModelSection.tsx]()`): Model selection via `ModelPicker`.
*   `PermissionsSection` (`[src/components/bot-settings/PermissionsSection.tsx]()`): Approval modes (`approvalModeFor`).
*   `VoiceSection` (`[src/components/bot-settings/VoiceSection.tsx]()`): TTS parameters and speech flags.

The hook `useBotSettingsDerived` computes dynamic capabilities—such as approval modes, connected apps availability (`canUseConnectedApps`), browser integration permissions, and active routine counts—to conditionally render settings elements.

```mermaid
graph TD
    subgraph "Frontend UI"
        BSD["BotSettingsDialog.tsx"]
        Derived["useBotSettingsDerived.ts"]
        Sec["BOT_SECTIONS"]
    end

    subgraph "Sections"
        AS["AccessSection.tsx"]
        MS["ModelSection.tsx"]
        SS["SoulSection.tsx"]
    end

    subgraph "State & API"
        Store["StoreProvider and dispatch in src/state/store.tsx"]
        Patch["updateBot PATCH /api/bots/:id"]
    end

    BSD --> Derived
    BSD --> Sec
    Sec --> AS
    Sec --> MS
    Sec --> SS
    AS --> Patch
    MS --> Patch
    SS --> Patch
    Derived --> Store
```
Sources: [src/components/BotSettingsDialog.tsx:39-148](), [src/components/bot-settings/useBotSettingsDerived.ts]()

---

## ComputerPanel & Phase Machine

The `ComputerPanel` component manages remote VMs, local computer execution, container instances, and browser previews through a comprehensive phase machine.

### Phase Machine States
The panel transitions between distinct operational phases:
*   `checking`: Initial capability and instance probing.
*   `unconfigured` / `vps-unconfigured`: Missing cloud backends or container configurations.
*   `starting`: Bootstrapping or waking a cloud boat / VM container.
*   `ready`: Active cloud preview or container streaming via live frames (`listenLiveFrames`).
*   `vm`: Local VM lease active.
*   `local`: Host machine computer use (macOS CUA or Windows local control).
*   `browser`: Built-in browser engine session (`BrowserPanel`).
*   `error`: Execution or connection failures.

### Resolution Helpers
The helper module `[src/lib/local-computer.ts]()` determines bot eligibility for local computer control and resolves container panel actions without automatic provisioning (`[src/lib/local-computer.ts:71-107]()`):
*   `instanceSupportsLocalComputer`: Verifies if the selected inference instance exposes local computer MCP capabilities (`[src/lib/local-computer.ts:4-12]()`).
*   `resolveBoatPanelAction`: Evaluates container states (`idle`, `archived`, `stopped`, `running`) to determine whether to attach, wake, or create cloud boxes (`[src/lib/local-computer.ts:71-107]()`).

```mermaid
graph TD
    subgraph "ComputerPanel State Machine"
        Check["checking"] --> Unconf["unconfigured"]
        Check --> Starting["starting"]
        Starting --> Ready["ready"]
        Ready --> VM["vm"]
        Ready --> Local["local"]
        Ready --> Browser["browser"]
        Starting --> Error["error"]
    end

    subgraph "Resolution Logic"
        BoatAction["resolveBoatPanelAction() in src/lib/local-computer.ts"]
        InstanceSupp["instanceSupportsLocalComputer() in src/lib/local-computer.ts"]
    end

    Check -.-> InstanceSupp
    Unconf -.-> BoatAction
```
Sources: [src/components/ComputerPanel.tsx](), [src/lib/local-computer.ts:4-107]()

---

## PluginsPanel: Connected Apps Marketplace

The `PluginsPanel` (`[src/components/PluginsPanel.tsx:124-143]()`) manages third-party application integrations backed by **Composio Sessions** (`[server/composio.ts:83-87]()`).

### Inventory Caching and Races
To prevent UI flickering on modal remounts, connector statuses are cached in module-scope variables with a 30-second TTL (`[src/components/PluginsPanel.tsx:35-43]()`).
*   **Preloading**: `preloadConnectedApps` fetches status from `/api/connectors/connected` (`[src/components/PluginsPanel.tsx:53-80]()`).
*   **Authoritative Validation**: If the server credential store is unavailable (`credentialStore === "unavailable"`), the panel falls back to cached inventory rather than wiping active connection states (`[src/components/PluginsPanel.tsx:64-68]()`).
*   **Bot Grant Verification**: Inspects active bots via `botsWithLimitedServiceTools` (`[src/components/PluginsPanel.tsx:63-74]()`) to identify which instances require explicit capability grants before tools can be mounted.

```mermaid
graph TD
    subgraph "Frontend Components"
        PP["PluginsPanel.tsx"]
        Preload["preloadConnectedApps()"]
        Cache["readCachedInventory()"]
    end

    subgraph "API Layer"
        ConnRoute["GET /api/connectors/connected"]
    end

    subgraph "Server Backend"
        CompServ["server/composio.ts connectedServices"]
        Broker["cloudflare/composio-broker index.ts"]
    end

    PP --> Preload
    Preload --> ConnRoute
    ConnRoute -- "Store Available" --> CompServ
    ConnRoute -- "Store Unavailable" --> Cache
    CompServ --> Broker
```
Sources: [src/components/PluginsPanel.tsx:1-143](), [server/composio.ts:83-174](), [cloudflare/composio-broker/src/index.ts:1-50]()

---

## UsageSection & Cost Tracking

The `UsageSection` component aggregates token consumption and cost metrics per bot based on settled turns recorded in `server/store.ts`.

*   **Grouping & Aggregation**: Supports slicing usage data by various dimensions via `UsageGroupBy`, including `bot`, `model`, `user`, `day`, `engine`, `routine`, and `department`.
*   **Cost Formatting**: Computes total input/output tokens, cached token usage ratios, and currency formatting (`formatUsd`) when finite costs are reported.

```mermaid
graph LR
    subgraph "State Store"
        BotState["state.bots[] in store.tsx"]
        TaskUsage["Bot Settled Turns"]
    end

    subgraph "UI Component"
        UsageComp["UsageSection.tsx"]
        BotSummary["Bot Usage Row"]
        History["UsageHistory"]
    end

    BotState --> UsageComp
    TaskUsage --> UsageComp
    UsageComp --> BotSummary
    UsageComp --> History
```
Sources: [src/components/bot-settings/UsageSection.tsx](), [src/state/store.tsx]()

---

## NewBotDialog and Team Dialogs

The `NewBotDialog` component (`[src/components/NewBotDialog.tsx:47-51]()`) orchestrates bot instantiation using template galleries and defaults.

### Drafts and Templates
*   **BotCreationDraft**: Manages draft state (`[src/components/NewBotDialog.tsx:54]()`), allowing operators to configure identity, soul, skills, memory, routines, access models, and permissions prior to persistence.
*   **Default Templates**: Fetches baseline configuration from `/api/bot-defaults` (`[src/components/NewBotDialog.tsx:77-86]()`) and merges gallery presets (`readyBotTemplate`) before invoking `createConfiguredBot`.
*   **Team Dialogs**: Coordinate department structures, shared instructions, and workspace assignments in multi-agent environments (`[scripts/testing/team-lifecycle-ui.e2e.test.ts:78-81]()`).

```mermaid
graph TD
    subgraph "Creation UI"
        NBD["NewBotDialog.tsx"]
        Draft["BotCreationDraft"]
        Presets["bot-presets.ts"]
    end

    subgraph "API Boundary"
        DefaultsAPI["GET /api/bot-defaults"]
        CreateAPI["createConfiguredBot() in src/lib/create-configured-bot.ts"]
    end

    subgraph "Server Persistence"
        BotStore["POST /api/bots route in server/routes/"]
    end

    NBD --> Draft
    NBD --> DefaultsAPI
    DefaultsAPI --> Presets
    Draft --> CreateAPI
    CreateAPI --> BotStore
```
Sources: [src/components/NewBotDialog.tsx:47-113](), [scripts/testing/team-lifecycle-ui.e2e.test.ts:78-81]()

---

## Data Flow & Entity Mapping

The following diagram bridges user interactions across settings panels, computer control machines, and marketplace integrations with backend execution entities.

```mermaid
graph TD
    subgraph "Frontend Layer"
        SM["SettingsModal.tsx"]
        BSD["BotSettingsDialog.tsx"]
        CP["ComputerPanel.tsx"]
        PP["PluginsPanel.tsx"]
    end

    subgraph "API Routes"
        ConfigAPI["PUT /api/config in server/routes/config.ts"]
        BotAPI["PATCH /api/bots/:id"]
        ConnectorAPI["GET /api/connectors/connected in server/composio.ts"]
    end

    subgraph "Server Logic"
        ConfigModule["server/config.ts"]
        ComposioModule["server/composio.ts"]
        LocalComp["server/vps-computer.ts"]
    end

    SM -- "PUT config" --> ConfigAPI
    BSD -- "PATCH bot settings" --> BotAPI
    CP -- "Lease and Frame control" --> LocalComp
    PP -- "Fetch status" --> ConnectorAPI

    ConfigAPI --> ConfigModule
    ConnectorAPI --> ComposioModule
```

Sources: [src/components/SettingsModal.tsx](), [src/components/BotSettingsDialog.tsx](), [src/components/ComputerPanel.tsx](), [src/components/PluginsPanel.tsx](), [server/routes/config.ts](), [server/composio.ts]()

---

# Page: Voice & TTS System

# Voice & TTS System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/features/voice-and-memory.mdx](apps/docs/content/docs/features/voice-and-memory.mdx)
- [docs/superpowers/specs/2026-09-25-live-call-bar-design.md](docs/superpowers/specs/2026-09-25-live-call-bar-design.md)
- [docs/verification/live-calls.md](docs/verification/live-calls.md)
- [docs/voice-mode.md](docs/voice-mode.md)
- [scripts/testing/key-readback.e2e.test.ts](scripts/testing/key-readback.e2e.test.ts)
- [server/host/mcp-config.test.ts](server/host/mcp-config.test.ts)
- [server/live-access.test.ts](server/live-access.test.ts)
- [server/live-access.ts](server/live-access.ts)
- [server/tts/chatterbox.ts](server/tts/chatterbox.ts)
- [server/tts/elevenlabs.test.ts](server/tts/elevenlabs.test.ts)
- [server/tts/elevenlabs.ts](server/tts/elevenlabs.ts)
- [server/tts/gemini.test.ts](server/tts/gemini.test.ts)
- [server/tts/gemini.ts](server/tts/gemini.ts)
- [server/tts/index.ts](server/tts/index.ts)
- [server/tts/tts.test.ts](server/tts/tts.test.ts)
- [src/components/ActivityRun.tsx](src/components/ActivityRun.tsx)
- [src/components/CallRecordRow.memo.test.ts](src/components/CallRecordRow.memo.test.ts)
- [src/components/CallRecordRow.test.ts](src/components/CallRecordRow.test.ts)
- [src/components/CallRecordRow.tsx](src/components/CallRecordRow.tsx)
- [src/components/CallSheet.test.ts](src/components/CallSheet.test.ts)
- [src/components/CallSheet.tsx](src/components/CallSheet.tsx)
- [src/components/ChatView.progress-lines.test.ts](src/components/ChatView.progress-lines.test.ts)
- [src/components/ChatView.via-call.test.ts](src/components/ChatView.via-call.test.ts)
- [src/components/SpeakButton.tsx](src/components/SpeakButton.tsx)
- [src/components/ToolActivity.full.test.ts](src/components/ToolActivity.full.test.ts)
- [src/components/ToolActivity.simple.test.ts](src/components/ToolActivity.simple.test.ts)
- [src/components/ToolActivity.tsx](src/components/ToolActivity.tsx)
- [src/components/TurnNarrationRun.tsx](src/components/TurnNarrationRun.tsx)
- [src/components/VoiceSettings.tsx](src/components/VoiceSettings.tsx)
- [src/lib/activity-runs.test.ts](src/lib/activity-runs.test.ts)
- [src/lib/activity-runs.ts](src/lib/activity-runs.ts)
- [src/lib/call-record.test.ts](src/lib/call-record.test.ts)
- [src/lib/call-record.ts](src/lib/call-record.ts)
- [src/lib/tts/index.test.ts](src/lib/tts/index.test.ts)
- [src/lib/tts/index.ts](src/lib/tts/index.ts)

</details>



The Voice & TTS (Text-to-Speech) system provides OpenMausBot with the capability to synthesize speech for agent replies, interactive voice calls, and voice notes. The architecture follows a **harness-controlled** model where sensitive cloud API keys remain securely on the Node.js harness server (`server/tts/`), while the React renderer (`src/lib/tts/`) manages audio playback, prefetching, streaming state, and UI controls [apps/docs/content/docs/features/voice-and-memory.mdx:9-16](), [src/lib/tts/index.ts:1-3](). Seven voice providers are supported: **ElevenLabs**, **Fish Audio**, **System voices** (macOS native), **Chatterbox** (local or OpenAI-compatible server), **xAI (Grok)**, **Gemini**, and **OpenAI** [server/tts/index.ts:11-11]().

---

## 1. Architecture & Natural Language to Code Entity Mapping

The subsystem bridges the **Natural Language Space** (Markdown text, conversation utterances) to the **Code Entity Space** (Audio buffers, API endpoints, playback snapshots) through a strict client-server boundary [apps/docs/content/docs/features/voice-and-memory.mdx:9-16](), [src/lib/tts/index.ts:1-15]().

| Natural Language Concept | Code Entity / Symbol | Role & Implementation |
| :--- | :--- | :--- |
| **Utterance Block** | `utterances: string[]` | Text segments partitioned for synthesis [src/lib/tts/index.ts:31]() |
| **Voice Provider** | `VoiceProvider` | Union type: `"elevenlabs" | "fish" | "system" | "chatterbox" | "xai" | "gemini" | "openai"` [server/tts/index.ts:11-11]() |
| **Audio Container** | `Audio` interface | Holds raw `bytes: Uint8Array` and `mime` type [server/tts/elevenlabs.ts:16-19]() |
| **Playback Status** | `SpeechSnapshot` | Tracks `status` (`idle`, `preparing`, `speaking`), `botId`, and `messageId` [src/lib/tts/index.ts:8-17]() |

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [AgentResponseText] --> [MarkdownStripper]
        [MarkdownStripper] --> [UtteranceList]
    end

    subgraph "Code_Entity_Space_Harness"
        [UtteranceList] --> [voiceProvider_cfg]
        [voiceProvider_cfg] --> |"elevenlabs"| [elevenlabs_synthesize]
        [voiceProvider_cfg] --> |"fish"| [fish_synthesize]
        [voiceProvider_cfg] --> |"chatterbox"| [synthesizeChatterbox]
        [voiceProvider_cfg] --> |"system"| [synthesizeSystem]
        [voiceProvider_cfg] --> |"xai"| [grok_synthesize]
        [voiceProvider_cfg] --> |"gemini"| [gemini_synthesize]
        [voiceProvider_cfg] --> |"openai"| [openai_synthesize]
    end

    Sources: [server/tts/index.ts:28-155](), [src/lib/tts/index.ts:8-31]()
```

Sources: [apps/docs/content/docs/features/voice-and-memory.mdx:9-16](), [server/tts/index.ts:28-155](), [src/lib/tts/index.ts:8-31]()

---

## 2. Voice Providers & Driver SPI

The backend entry points are consolidated under `server/tts/index.ts`, which dispatches synthesis and voice listing requests based on the active configuration `voiceProvider(cfg)` [server/tts/index.ts:28-103](), [server/tts/index.ts:114-156]().

### Provider Driver Implementations
*   **ElevenLabs (`server/tts/elevenlabs.ts`):** Synthesizes audio using `eleven_flash_v2_5` and `mp3_44100_64` (64kbps mono) format [server/tts/elevenlabs.ts:5-7](). Verifies keys via `verifyKey` against `/voices` rather than `/user` to support restricted-scope API keys [server/tts/elevenlabs.ts:45-58]().
*   **Fish Audio (`server/tts/fish.ts`):** Cloud TTS engine utilizing independent `fishKey` credentials [server/tts/index.ts:52-52](), supporting model selection such as `s2.1-pro` [src/components/VoiceSettings.tsx:27-31]() and library searches.
*   **System Voices (`server/tts/system-voices.ts`):** Operates on Darwin platforms using native OS speech synthesis (`/usr/bin/say`) without requiring cloud API keys [server/tts/index.ts:50-50](), [server/tts/index.ts:142-142]().
*   **Chatterbox (`server/tts/chatterbox.ts`):** Connects to any OpenAI-compatible TTS server via `POST /v1/audio/speech` using a configured `baseUrl` (e.g. `http://127.0.0.1:4123`) [apps/docs/content/docs/features/voice-and-memory.mdx:26-35](), [server/tts/index.ts:143-146]().
*   **xAI / Grok (`server/tts/grok.ts`):** Reaches xAI speech endpoints using the `xai.key` credential [server/tts/index.ts:141-141]().
*   **Gemini & OpenAI (`server/tts/gemini.ts`, `server/tts/openai.ts`):** Supports platform-native speech synthesis models using respective API credentials [server/tts/index.ts:139-141]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [ConfiguredAgentVoice] --> [server_tts_speak]
    end

    subgraph "Code_Entity_Space_Drivers"
        [server_tts_speak] --> |"elevenlabs"| [elevenlabs_synthesize]
        [server_tts_speak] --> |"fish"| [fish_synthesize]
        [server_tts_speak] --> |"chatterbox"| [synthesizeChatterbox]
        [server_tts_speak] --> |"system"| [synthesizeSystem]
        [server_tts_speak] --> |"xai"| [grok_synthesize]
        [server_tts_speak] --> |"gemini"| [gemini_synthesize]
        [server_tts_speak] --> |"openai"| [openai_synthesize]
    end

    Sources: [server/tts/index.ts:133-155]()
```

Sources: [server/tts/index.ts:28-155](), [server/tts/elevenlabs.ts:1-58](), [server/tts/chatterbox.ts:1]()

---

## 3. Playback, Streaming & Latency Management

The frontend audio controller is implemented by the `Speaker` class in `src/lib/tts/index.ts` [src/lib/tts/index.ts:51-188](). It manages singleton audio lifecycle, stream cancellation, and utterance prefetching.

### Playback Lifecycle and Token Guards
*   **`Speaker.speak(text, opts)`**: Initiates a streaming sequence by calling `begin(opts)`, splitting text, pushing utterance blocks, and settling when audio completes [src/lib/tts/index.ts:125-136]().
*   **Cancellation and Tokens**: Every call increments an internal `token` counter. When `stop()` or `cancel()` is invoked, pending fetch requests are aborted via `AbortController`, active `<audio>` elements are paused, and stale asynchronous promises discard their results [src/lib/tts/index.ts:84-99](), [src/lib/tts/index.ts:138-150]().
*   **External Claims**: `claimExternalVoice(pause)` allows external controllers (such as Live Call mode) to preempt ongoing playback safely [src/lib/tts/index.ts:101-111]().

Sources: [src/lib/tts/index.ts:42-188](), [src/lib/tts/index.test.ts:37-76]()

---

## 4. Voice Latency Harness & Probes

To measure and prevent speech regression, OpenMausBot includes a dedicated latency harness and probing utilities located under `scripts/testing/` and `src/lib/voice-latency-probe.ts`.

*   **Latency Probes:** `recordSpeakEnter()`, `recordPrepared()`, and `recordBlockTiming()` capture high-resolution performance metrics across the text-splitting and first-byte delivery pipeline [src/lib/tts/index.ts:4-5](), [src/lib/voice-latency-probe.ts:1]().
*   **Verification Harness:** `scripts/testing/voice-latency-harness.ts` alongside corpus fixtures executes automated simulations to audit time-to-first-byte (TTFB) and stream stability under controlled conditions.

Sources: [src/lib/tts/index.ts:4-5](), [src/lib/voice-latency-probe.ts:1]()

---

## 5. UI Components & Hooks

### VoiceSettings.tsx
`VoiceSettings` provides agent-profile and workspace configuration controls for voice parameters [src/components/VoiceSettings.tsx:33-41]().
*   **Provider & Key Management:** Manages credential drafts using `voiceKeyDraftValue()` ensuring keys are isolated by provider [src/components/VoiceSettings.tsx:21-21](), [src/components/VoiceSettings.tsx:133-138]().
*   **Voice Library Search:** Interacts with `/api/tts/voices` to query account voices and public library shares [src/components/VoiceSettings.tsx:152-160]().

### SpeakButton.tsx & useSpeech.ts
*   **`SpeakButton`**: Renders message-level controls, utilizing `useSpeech()` state to toggle between preparation loading indicators, stop squares, and volume icons [src/components/SpeakButton.tsx:1-56]().
*   **`useSpeech`**: A lightweight React hook subscribing to the `Speaker` singleton via external store patterns to update UI reactive states efficiently [src/lib/tts/useSpeech.ts:1-11]().

Sources: [src/components/VoiceSettings.tsx:33-176](), [src/components/SpeakButton.tsx:1-56](), [src/lib/tts/useSpeech.ts:1-11]()

---

## 6. Call Mode & Live Conversational Voice

Call mode combines speech recognition with the configured voice engine [apps/docs/content/docs/features/voice-and-memory.mdx:46-51](). It supports two distinct operational modes:

*   **Take Turns (Half-Duplex):** The microphone pauses while the bot speaks to prevent transcribing its own audio [apps/docs/content/docs/features/voice-and-memory.mdx:48-56](). On macOS it uses native on-device speech recognition, while Windows and Linux rely on Fish Audio speech-to-text [apps/docs/content/docs/features/voice-and-memory.mdx:48-56]().
*   **Live (Full-Duplex):** Powered by OpenAI GPT-Live (or Azure OpenAI endpoints), allowing interruption and overlapping conversation [apps/docs/content/docs/features/voice-and-memory.mdx:57-57](), [docs/verification/live-calls.md:3-69]().

### Harness Architecture for Live Calls: `LiveCallController`
The backend orchestrates Live calls through `server/live-call-controller.ts` via a sideband WebSocket connection attached to the OpenAI session (`wss://api.openai.com/v1/live/sessions/{session_id}/attach`) [docs/superpowers/specs/2026-09-25-live-call-bar-design.md:63-67](). Responsibilities include:
1.  **Delegation to Bot Turn:** Captures transcripts upon `session.delegation.created` events and initiates turns on the thread marked `via: "call"` [docs/superpowers/specs/2026-09-25-live-call-bar-design.md:72-77]().
2.  **Bot to Voice Pipeline:** Relays tool activities and text answers into session commentary and thinking blocks [docs/superpowers/specs/2026-09-25-live-call-bar-design.md:78-83]().
3.  **Spoken Approvals:** Judges confirmation requests via strict yes/no speech parsing rules (`spokenConsent`) [docs/superpowers/specs/2026-09-25-live-call-bar-design.md:84-96]().

Sources: [apps/docs/content/docs/features/voice-and-memory.mdx:46-66](), [docs/superpowers/specs/2026-09-25-live-call-bar-design.md:35-108](), [docs/verification/live-calls.md:1-75]()

---

## 7. Readiness, Errors & Configuration Checks

The harness enforces strict readiness validations before executing synthesis:
*   **`NoVoiceConfigured`**: Custom error class carrying a `.reason` property (`"key"` or `"voice"`) thrown when attempting to speak without active credentials or a selected voice ID [server/tts/index.ts:13-26]().
*   **`providerConfigured(cfg)` & `voiceConfigured(cfg)`**: Inspect active provider properties (`cfg.tts?.key`, `cfg.tts?.fishKey`, `cfg.tts?.baseUrl`, etc.) to determine whether system readiness is satisfied [server/tts/index.ts:45-72]().

Sources: [server/tts/index.ts:11-72](), [server/tts/tts.test.ts:114-150]()

---

# Page: Theming, Styles & Notifications

# Theming, Styles & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/security/analytics.mdx](apps/docs/content/docs/security/analytics.mdx)
- [docs/analytics.md](docs/analytics.md)
- [electron/desktop-prefs.d.mts](electron/desktop-prefs.d.mts)
- [electron/desktop-prefs.mjs](electron/desktop-prefs.mjs)
- [electron/desktop-prefs.node-test.mjs](electron/desktop-prefs.node-test.mjs)
- [electron/linux-gpu.mjs](electron/linux-gpu.mjs)
- [electron/linux-gpu.node-test.mjs](electron/linux-gpu.node-test.mjs)
- [electron/skin-overlay.cjs](electron/skin-overlay.cjs)
- [electron/skin-overlay.test.mjs](electron/skin-overlay.test.mjs)
- [scripts/check-skin-contrast.mjs](scripts/check-skin-contrast.mjs)
- [scripts/testing/rail-preview.tsx](scripts/testing/rail-preview.tsx)
- [scripts/verify-window-frame.ts](scripts/verify-window-frame.ts)
- [shared/workspace-backup-client.ts](shared/workspace-backup-client.ts)
- [src/components/AppNotices.test.ts](src/components/AppNotices.test.ts)
- [src/components/AppNotices.tsx](src/components/AppNotices.tsx)
- [src/components/BotContextMenu.member.test.ts](src/components/BotContextMenu.member.test.ts)
- [src/components/GroupView.speaker.test.ts](src/components/GroupView.speaker.test.ts)
- [src/components/SettingsModal.appearance.test.ts](src/components/SettingsModal.appearance.test.ts)
- [src/components/SettingsModal.i18n.test.ts](src/components/SettingsModal.i18n.test.ts)
- [src/components/Sidebar.departments.test.ts](src/components/Sidebar.departments.test.ts)
- [src/components/Sidebar.header-menus.test.ts](src/components/Sidebar.header-menus.test.ts)
- [src/components/Sidebar.open-bot.test.ts](src/components/Sidebar.open-bot.test.ts)
- [src/components/SidebarBotDrag.tsx](src/components/SidebarBotDrag.tsx)
- [src/components/SidebarSectionHeader.test.ts](src/components/SidebarSectionHeader.test.ts)
- [src/components/SidebarSectionHeader.tsx](src/components/SidebarSectionHeader.tsx)
- [src/components/SkinPicker.tsx](src/components/SkinPicker.tsx)
- [src/components/bot-sections.ts](src/components/bot-sections.ts)
- [src/lib/bot-identity.test.ts](src/lib/bot-identity.test.ts)
- [src/lib/glass-surface.test.ts](src/lib/glass-surface.test.ts)
- [src/lib/run-card-preferences.test.ts](src/lib/run-card-preferences.test.ts)
- [src/lib/run-card-preferences.ts](src/lib/run-card-preferences.ts)
- [src/lib/sidebar-layout.test.ts](src/lib/sidebar-layout.test.ts)
- [src/lib/sidebar-layout.ts](src/lib/sidebar-layout.ts)
- [src/lib/sidebar-preferences.test.ts](src/lib/sidebar-preferences.test.ts)
- [src/lib/sidebar-preferences.ts](src/lib/sidebar-preferences.ts)
- [src/lib/skins.test.ts](src/lib/skins.test.ts)
- [src/lib/skins.ts](src/lib/skins.ts)
- [src/lib/software-rendering.test.ts](src/lib/software-rendering.test.ts)
- [src/lib/software-rendering.ts](src/lib/software-rendering.ts)
- [src/lib/workspace-backup-client.test.ts](src/lib/workspace-backup-client.test.ts)

</details>



This page documents the styling system, design token architecture, skin management, native window integration, contrast enforcement tooling, desktop notifications, and PostHog analytics integration in OpenMausBot. 

The styling architecture is designed around pure CSS custom properties housed in `src/styles.css`, supporting eight distinct UI skins. These tokens feed both the React frontend and the Electron desktop shell, guaranteeing visual consistency across web views, component miniatures, and native window decoration.

---

## 1. CSS Design Tokens & Theming (`src/styles.css`)

OpenMausBot defines its layout tokens via Tailwind v4's `@theme` directive, establishing animation curves, default fallback values (Midnight palette), typography configurations, and functional surface properties [src/styles.css:1-122](). 

Rather than utilizing hardcoded color hex values across components, the UI references abstract CSS variables representing semantic layers:
* **Surfaces**: `--color-app` (background), `--color-panel` (sidebars/rails), `--color-raised` (interactive containers), `--color-card` (message bubbles/cards), `--color-inset` (depth grounds), `--color-menu` (popovers/dropdowns).
* **Ink & Borders**: `--color-ink` (primary text), `--color-ink-secondary` (muted text), `--color-hairline` (dividers/borders), `--color-focus` (accessibility outlines).
* **Status & Accents**: `--color-accent`, `--color-success`, `--color-danger`, `--color-warning`.

Code blocks and syntax highlighting adapt dynamically to active themes via code-color schemes (`--code-color-scheme`) injected into Shiki markdown renderers [src/styles.css:126-139](), [src/lib/skins.test.ts:43-50]().

Diagram: Token Resolution Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["CSS Theme Engine [src/styles.css]"] --> B["Default Midnight Tokens [--color-app]"]
    A --> C["Skin Attribute Selectors [data-skin]"]
    C --> D["Atelier Theme"]
    C --> E["Foundry Theme"]
    C --> F["Lagoon Theme"]
    C --> G["Graphite & Others"]
    C --> H["DOM Root Dataset [document.documentElement.dataset.skin]"]
```
Sources: [src/styles.css:61-122](), [src/lib/skins.test.ts:30-41]()

---

## 2. Skin Architecture & Selection (`src/lib/skins.ts`, `SkinPicker.tsx`)

Skins are pure CSS property re-declarations grouped under attribute selectors (`[data-skin="..."]`) rather than `:root[data-skin="..."]` [src/styles.css:44-60](). This allows any DOM subtree—such as the live miniature previews rendered inside `SkinPicker.tsx`—to scope an isolated skin context.

The eight supported skins defined in `src/lib/skins.ts` are:
1. `midnight`: The original cool dark theme [src/lib/skins.ts:27]()
2. `atelier`: Daylight on paper, warm and quiet [src/lib/skins.ts:28]()
3. `foundry`: Night shift, dark and lit in brass [src/lib/skins.ts:29]()
4. `lagoon`: Cool daylight with porcelain and deep teal [src/lib/skins.ts:30]()
5. `graphite`: Quiet charcoal and softened steel blue [src/lib/skins.ts:31]()
6. `linen`: Clean daylight with a restrained navy accent [src/lib/skins.ts:32]()
7. `dusk`: Muted plum after dark [src/lib/skins.ts:33]()
8. `daylight`: Midnight in reverse, near-white with ink-black bubbles [src/lib/skins.ts:34]()

The function `applySkin(id)` stamps the selected skin onto `document.documentElement.dataset.skin`, persists the choice to `localStorage`, and safely invokes the Electron bridge IPC (`window.ogb.applySkin`) to synchronize window chrome [src/lib/skins.ts:76-93]().

Diagram: Skin Selection Architecture (Code Entity Space)
```mermaid
graph TD
    A["SkinPicker Component [SkinPicker.tsx]"] -->|"onClick"| B["applySkin(id: SkinId) [src/lib/skins.ts]"]
    B --> C["document.documentElement.dataset.skin = id"]
    B --> D["localStorage.setItem('omb-skin', id)"]
    B --> E["window.ogb.applySkin(id)"]
    E --> F["Electron Main Process / Overlay [electron/skin-overlay.cjs]"]
```
Sources: [src/lib/skins.ts:7-93](), [src/components/SkinPicker.tsx:66-113]()

---

## 3. Native Window Chrome Integration (`electron/skin-overlay.cjs`)

Because CSS cannot style OS-level window decorations (such as the window background and Windows caption control buttons), the Electron main process maintains a corresponding skin configuration dictionary in `electron/skin-overlay.cjs` [electron/skin-overlay.cjs:1-19]().

When a user switches skins, the main process maps the renderer's `skin` string through `skinChrome(skin)`, falling back safely to `midnight` if the identifier is unrecognized [electron/skin-overlay.cjs:23-36]().

Sources: [electron/skin-overlay.cjs:1-36]()

---

## 4. Automated Contrast & Palettes (`scripts/check-skin-contrast.mjs`)

To prevent accessibility regressions, OpenMausBot includes an automated verification script (`scripts/check-skin-contrast.mjs`) that parses `src/styles.css`, reconstructs composite color inheritance across every skin, and measures actual RGB contrast ratios [scripts/check-skin-contrast.mjs:1-47]().

The verification script enforces:
* **WCAG AA (4.5:1)** for body text against all background surfaces (`--color-ink`, `--color-ink-secondary` on `--color-app`, `--color-panel`, `--color-raised`, `--color-card`, `--color-inset`, `--color-composer`, `--color-menu`) [scripts/check-skin-contrast.mjs:93-100]().
* **UI Component thresholds (3:1)** for non-text indicators, borders, and focus rings (`--color-focus`, `--color-accent`) [scripts/check-skin-contrast.mjs:107-118]().
* **Surface-to-surface distinctness (1.04:1+)** to ensure overlapping panels and chips do not blend into invisibility [scripts/check-skin-contrast.mjs:119-137]().

Running `pnpm check:contrast` validates the palette during development [scripts/check-skin-contrast.mjs:1-6]().

Diagram: Contrast Verification Pipeline
```mermaid
graph TD
    A["Verification Script [scripts/check-skin-contrast.mjs]"] --> B["parseSkins(css)"]
    B --> C["Evaluate Relative Luminance [luminance()]"]
    C --> D["Flatten Alpha Channels [flatten()]"]
    D --> E["Calculate WCAG Contrast Ratio [contrast()]"]
    E --> F{"Ratio >= Threshold?"}
    F -->|Yes| G["Pass Verification"]
    F -->|No| H["Throw Palette Regression Error"]
```
Sources: [scripts/check-skin-contrast.mjs:1-168]()

---

## 5. Notifications & App Notices (`src/lib/notify.ts`, `AppNotices.tsx`)

The notifications module (`src/lib/notify.ts`) converts harness notification frames (`{kind: "notify"}`) into platform-level desktop alerts [src/lib/notify.ts:1-6](). Additionally, `AppNotices.tsx` coordinates product updates, trial prompts, product hunt banners, and cloud state alerts within the React application UI [src/components/AppNotices.tsx:55-115]().

Key implementation rules for desktop notifications:
* **Coalescing by Bot**: Notifications group under a persistent tag (`tag: openmausbot:{botId}`) so multiple tasks or threads run by the same bot replace rather than stack message banners [src/lib/notify.ts:28-30]().
* **Smart Suppression**: Notifications suppress if the application window is focused and the exact target conversation thread is already visible (`document.hasFocus() && visibleThreadId === frame.threadId`) [src/lib/notify.ts:35-42]().
* **Click Actions**: Clicking a notification focuses the window and dispatches `onOpen({ botId, threadId })` to navigate directly to the alerting thread [src/lib/notify.ts:44-47]().

Sources: [src/lib/notify.ts:1-56](), [src/lib/notify.test.ts:38-117](), [src/components/AppNotices.tsx:1-115]()

---

## 6. Analytics & Privacy (`src/lib/analytics.ts`)

OpenMausBot integrates PostHog usage telemetry via a write-only public key (`phc_...`) [src/lib/analytics.ts:1-10](). 

Privacy guarantees enforced by `src/lib/analytics.ts`:
* **Autocapture Disabled**: Autocapture is strictly turned off (`autocapture: false`) to prevent capturing DOM text nodes (`$el_text`), avoiding accidental exfiltration of private conversation snippets [src/lib/analytics.ts:3-7, 72-78]().
* **Opt-Out Persistence**: The opt-out state is checked via `analyticsEnabled()` and stored in `localStorage` under `omb-analytics-opt-out` or delegated to the desktop preference bridge (`desktopSwitch()`) before initialization [src/lib/analytics.ts:21-30]() [src/lib/analytics.test.ts:125-153](). If opted out, `posthog.init()` is never called, ensuring zero network requests leave the client [src/lib/analytics.test.ts:155-168]().
* **Location Sanitization**: Before sending any event payload, `withoutLocation` strips PostHog URL parameters, search queries, hosts, paths, and campaign identifiers (`utm_*`, `gclid`, etc.) via `locationProperty()` to prevent environment or ID leakage [src/lib/analytics.ts:165-180]().

Diagram: Analytics Data-Flow & Privacy Shield (Code Entity Space)
```mermaid
graph TD
    A["Event Trigger [src/lib/analytics.ts]"] --> B{"analyticsEnabled()"}
    B -->|False| C["Drop Event / No Network Request"]
    B -->|True| D["initAnalytics()"]
    D --> E["posthog.init() with advanced_disable_flags"]
    E --> F["before_send hook: withoutLocation()"]
    F --> G["Strip Location Properties via locationProperty()"]
    G --> H["Dispatch Sanitized Payload to PostHog Cloud"]
```
Sources: [src/lib/analytics.ts:1-180](), [src/lib/analytics.test.ts:1-192](), [docs/analytics.md:1-45]()

---

## 7. Provider Marks & Appearance Settings (`SettingsModal.appearance.test.ts`)

To maintain consistency across dark and light skins, provider icons and brand markers (such as `CursorMark.tsx`) utilize dynamic Tailwind fill classes linked to theme ink variables (`fill-[var(--color-ink)]`) [src/components/CursorMark.tsx:1-15](). 

Appearance settings are configured inside `SettingsModal.tsx` and tested via `SettingsModal.appearance.test.ts`, allowing users to control skin choice, thread visibility, notification sounds, tool layout styles, and advanced interface modes [src/components/SettingsModal.appearance.test.ts:117-163]().

Sources: [src/components/CursorMark.tsx:1-15](), [src/components/SettingsModal.appearance.test.ts:1-163]()

---

# Page: Localization (i18n)

# Localization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/fr.json](src/locales/fr.json)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pl.json](src/locales/pl.json)
- [src/locales/pt-br.json](src/locales/pt-br.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/source-hashes.json](src/locales/source-hashes.json)
- [src/locales/tr.json](src/locales/tr.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh-tw.json](src/locales/zh-tw.json)
- [src/locales/zh.json](src/locales/zh.json)

</details>



### Purpose and Scope
This page documents the internationalization (i18n) subsystem of OpenMausBot, detailing the runtime implementation in `src/lib/i18n.ts`, the catalog schema rooted in `src/locales/en.json`, source-hash parity verification, the translation generation utility script (`generate-locale.mjs`), and supported languages. It outlines how the React frontend and Node.js server coordinate to present localized strings, handle regional language fallback chains, and safeguard against missing keys or prototype pollution vectors.

Sources: `[src/locales/en.json:1-85](), [src/locales/source-hashes.json:1-80]()`

---

## 1. Runtime Localization Engine (`src/lib/i18n.ts`)

The i18n runtime manages active locale selection, fallback resolution, string interpolation, and translation lookup. It exposes core functions such as `resolveLocale`, `setLocale`, `t`, and `tFromServer`.

### Locale Resolution & Fallbacks
When a user's operating system or preference specifies a locale tag (e.g., `pt-BR`, `de-AT`, `zh-Hant-TW`), `resolveLocale` maps it to the closest supported bundle. It handles case-insensitivity, strips regional extensions progressively, falls back through script tags, and defaults to English (`en`) for unknown or missing tags.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]
    
    sub5 --- sub6
    
    InputTag["User Locale Input (e.g. pt-BR, de-AT)"] --> ResolveFn["resolveLocale(tag, available)"]
    ResolveFn --> ExactCheck{"Exact Match in available?"}
    ExactCheck -- "Yes" --> ReturnExact["Return normalized tag (e.g. pt-br)"]
    ExactCheck -- "No" --> ScriptFallback["Strip regional modifier / check script tags"]
    ScriptFallback --> BaseFallback{"Base language supported?"}
    BaseFallback -- "Yes" --> ReturnBase["Return base pack code"]
    BaseFallback -- "No" --> ReturnDefault["Fallback to 'en'"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 1: Locale Resolution Pipeline from raw user language input to registered translation packs.*

Sources: `[src/locales/pt-br.json:1-75](), [src/locales/de.json:1-72]()`

### Interpolation and Pluralization
Strings inside translation packs support parameter substitution via curly-brace syntax (e.g., `{name}`, `{count}`). Unmatched placeholders are kept visible in the rendered output to assist in debugging missing interpolation context.

```typescript
// Example usage for dynamic string substitution
t("team.moveTo", { name: "Research" }); // Evaluates to localized target string with parameters
```

Sources: `[src/locales/en.json:2-15](), [src/locales/pt-br.json:7-17]()`

---

## 2. Catalog Schema & Language Packs (`src/locales/`)

All localized strings are structured as flat dot-notation JSON dictionaries. English (`src/locales/en.json`) serves as the authoritative source schema. Partial translation packs are supported: if a localized pack omits a key, the runtime falls back gracefully to the English catalog rather than returning `undefined` or raw keys.

### Supported Language Packs
The repository ships with multiple localized packs:
* English (`src/locales/en.json`)
* Portuguese (Brazil) (`src/locales/pt-br.json`)
* German (`src/locales/de.json`)
* Japanese (`src/locales/ja.json`)
* French (`src/locales/fr.json`)
* Spanish (`src/locales/es.json`)
* Hindi (`src/locales/hi.json`)
* Chinese (`src/locales/zh.json`, `src/locales/zh-tw.json`)
* Ukrainian (`src/locales/uk.json`)
* Vietnamese (`src/locales/vi.json`)

Sources: `[src/locales/en.json:1-85](), [src/locales/pt-br.json:1-75](), [src/locales/ja.json:1-131](), [src/locales/zh.json:1-144](), [src/locales/de.json:1-72](), [src/locales/es.json:1-86](), [src/locales/zh-tw.json:1-155](), [src/locales/fr.json:1-84](), [src/locales/hi.json:1-89](), [src/locales/uk.json:1-89](), [src/locales/vi.json:1-91]()`

---

## 3. Source Hashes & Parity Checks (`source-hashes.json`)

To track translation drift when source strings change in `src/locales/en.json`, OpenMausBot utilizes `src/locales/source-hashes.json`. Each entry stores cryptographic hashes of the English source strings per translation key.

```mermaid
graph TD
    sub3["Natural Language Space"]
    sub4["Code Entity Space"]
    
    sub3 --- sub4
    
    ENJSON["src/locales/en.json"] --> GenScript["scripts/generate-locale.mjs"]
    Hashes["src/locales/source-hashes.json"] --> GenScript
    GenScript --> ParityCheck["Parity & Hash Verification"]
    ParityCheck --> LocalesOutput["Localized JSON Packs"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 2: Translation synchronization workflow between English schemas, source hashes, and localized outputs.*

### Generation Workflow (`generate-locale.mjs`)
The `scripts/generate-locale.mjs` utility script inspects `en.json`, computes structural source hashes, and updates `source-hashes.json`. This enables CI workflows and tests to verify that localized packs remain synchronized with the upstream English schema, flagging orphaned keys or modified source text requiring re-translation.

Sources: `[src/locales/source-hashes.json:1-80]()`

---

## 4. Server-Side Text & `tFromServer`

Certain prompts, validation notes, and approval held-reasons are generated dynamically by the Node.js backend harness (`server/`). Because the client renders these notifications, `tFromServer` handles mapping server-provided catalog keys or fallback strings into the active language pack.

```mermaid
graph TD
    sub1["Natural Language Space"]
    sub2["Code Entity Space"]
    
    sub1 --- sub2

    ServerNote["Server Note / Fallback Text"] --> TFromFn["tFromServer(key, fallbackText)"]
    TFromFn --> KeyCheck{"Key exists in active pack?"}
    KeyCheck -- "Yes" --> Translate["Return localized catalog string"]
    KeyCheck -- "No" --> SanityCheck{"Inherited Property Check\n(e.g., constructor, __proto__)"}
    SanityCheck -- "Pass" --> ReturnFallback["Return fallbackText"]
    SanityCheck -- "Fail" --> Reject["Discard & Return fallbackText"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 3: Server-to-client translation mapping via `tFromServer` with prototype pollution defense.*

### Prototype Pollution Safeguards
To prevent arbitrary property injection attacks through malformed server payloads, `tFromServer` explicitly guards against prototype pollution vectors (rejecting keys matching `constructor`, `toString`, or `__proto__`). If a key is unknown, invalid, or inherits from prototype properties, it safely falls back to the provided raw string.

Sources: `[src/locales/en.json:120-135](), [src/locales/zh.json:130-144]()`

---

# Page: Onboarding & First-Run Experience

# Onboarding & First-Run Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/onboarding.md](docs/verification/onboarding.md)
- [scripts/testing/cloud-welcome-preview.tsx](scripts/testing/cloud-welcome-preview.tsx)
- [scripts/verify-cloud-welcome.ts](scripts/verify-cloud-welcome.ts)
- [scripts/verify-onboarding-ui.ts](scripts/verify-onboarding-ui.ts)
- [server/routes/setup-import.test.ts](server/routes/setup-import.test.ts)
- [server/routes/setup-import.ts](server/routes/setup-import.ts)
- [server/setup-import.e2e.test.ts](server/setup-import.e2e.test.ts)
- [server/setup-import.test.ts](server/setup-import.test.ts)
- [server/setup-import.ts](server/setup-import.ts)
- [server/toml-lite.test.ts](server/toml-lite.test.ts)
- [server/toml-lite.ts](server/toml-lite.ts)
- [shared/setup-import.ts](shared/setup-import.ts)
- [src/components/onboarding/WelcomeFlow.test.ts](src/components/onboarding/WelcomeFlow.test.ts)
- [src/components/onboarding/WelcomeFlow.tsx](src/components/onboarding/WelcomeFlow.tsx)
- [src/lib/onboarding.test.ts](src/lib/onboarding.test.ts)
- [src/lib/onboarding.ts](src/lib/onboarding.ts)
- [src/lib/setup-import.test.ts](src/lib/setup-import.test.ts)
- [src/lib/setup-import.ts](src/lib/setup-import.ts)
- [src/onboarding-preview.tsx](src/onboarding-preview.tsx)

</details>



The onboarding and first-run experience establishes the initial state of OpenMausBot upon launch. It guides users through welcome flows, engine verification via the harness server, native operating system permissions provisioning, and cloud backend choice.

This is a parent page. For deep technical details, refer to the child pages:
- [Desktop Onboarding Flow](#7.1) — src/components/onboarding/ steps, MausBotWelcome, engine detection via `/api/instances`, TCC permission polling, setup suggestions and initial greeting.
- [Analytics & Diagnostics](#7.2) — src/lib/analytics.ts PostHog funnel events, opt-out, desktop prefs, electron/diagnostics.mjs redacted log export, update error reporting.

---

## 1. Desktop Onboarding Flow

The desktop onboarding process is structured as a multi-step guided sequence implemented primarily within the React component tree under `src/components/onboarding/` [src/components/onboarding/WelcomeFlow.tsx:51-105](). The welcome flow handles binary verification through `/api/instances`, profile initialization via `nameFromComputer`, and transitions into the Chief of Staff chat interface upon completion [src/components/onboarding/WelcomeFlow.tsx:19-29](). 

Additionally, the onboarding process incorporates setup detection (`server/setup-import.ts`) to optionally bring in existing configurations, skills, and MCP servers from other local AI tools without exposing sensitive credentials or chat histories [server/setup-import.ts:1-10](). For comprehensive technical details on step progression, state machine transitions, and persistent drafts, see [Desktop Onboarding Flow](#7.1).

Title: First-Run Welcome Flow Architecture
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        WF["WelcomeFlow.tsx"]
        MBW["MausBotWelcome.tsx"]
    end

    subgraph "Harness Server API"
        CFG["/api/config"]
        INS["/api/instances"]
        IMP["/api/setup-import"]
    end

    subgraph "State & Storage Space"
        ONB["OnboardingStatus (src/lib/onboarding.ts)"]
        DRF["readWelcomeDraft() / saveWelcomeDraft()"]
    end

    WF -->|reads/writes| CFG
    WF -->|polls instances| INS
    WF -->|imports setup| IMP
    WF -->|persists draft| DRF
    MBW -->|checks due status| ONB
```

**Sources:**
- [src/components/onboarding/WelcomeFlow.tsx:19-105]()
- [src/lib/onboarding.ts:1-58]()
- [server/setup-import.ts:1-10]()

---

## 2. Analytics & Diagnostics

Telemetry and error reporting are integrated into the first-run experience to track installation funnels while strictly preserving user privacy. Analytics are managed via `src/lib/analytics.ts` using a write-only PostHog public key, with autocapture explicitly disabled to prevent capturing sensitive conversation text or UI states [src/lib/analytics.ts:1-10](). Users can opt out of telemetry at any time via application settings, triggering immediate capture disabling [src/lib/analytics.ts:48-68]().

Additionally, system diagnostics and redacted log exports assist in troubleshooting engine verification failures or update errors [electron/diagnostics.mjs](). For deep technical details on funnel events, opt-out states, and log redaction pipelines, see [Analytics & Diagnostics](#7.2).

Title: Analytics and Telemetry Pipeline Architecture
```mermaid
graph TD
    subgraph "Client Telemetry Space"
        ANL["src/lib/analytics.ts"]
        LOC["localStorage (omb-analytics-opt-out)"]
        PH["posthog.init()"]
    end

    subgraph "Diagnostics Space"
        DIAG["electron/diagnostics.mjs"]
        LOG["Redacted Log Export"]
    end

    ANL -->|checks opt-out status| LOC
    ANL -->|conditions initialization| PH
    DIAG -->|gathers & strips secrets| LOG
```

**Sources:**
- [src/lib/analytics.ts:1-68]()

---

# Page: Desktop Onboarding Flow

# Desktop Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/onboarding.md](docs/verification/onboarding.md)
- [scripts/testing/cloud-welcome-preview.tsx](scripts/testing/cloud-welcome-preview.tsx)
- [scripts/verify-cloud-welcome.ts](scripts/verify-cloud-welcome.ts)
- [scripts/verify-onboarding-ui.ts](scripts/verify-onboarding-ui.ts)
- [server/routes/setup-import.test.ts](server/routes/setup-import.test.ts)
- [server/routes/setup-import.ts](server/routes/setup-import.ts)
- [server/setup-import.e2e.test.ts](server/setup-import.e2e.test.ts)
- [server/setup-import.test.ts](server/setup-import.test.ts)
- [server/setup-import.ts](server/setup-import.ts)
- [server/toml-lite.test.ts](server/toml-lite.test.ts)
- [server/toml-lite.ts](server/toml-lite.ts)
- [shared/setup-import.ts](shared/setup-import.ts)
- [src/components/MausBotWelcome.gate.test.ts](src/components/MausBotWelcome.gate.test.ts)
- [src/components/MausBotWelcome.tsx](src/components/MausBotWelcome.tsx)
- [src/components/NewBotDialog.test.ts](src/components/NewBotDialog.test.ts)
- [src/components/NewBotDialog.tsx](src/components/NewBotDialog.tsx)
- [src/components/SidebarNewRoomPanel.ime.test.ts](src/components/SidebarNewRoomPanel.ime.test.ts)
- [src/components/SidebarNewRoomPanel.tsx](src/components/SidebarNewRoomPanel.tsx)
- [src/components/TeamDialog.tsx](src/components/TeamDialog.tsx)
- [src/components/onboarding/WelcomeFlow.test.ts](src/components/onboarding/WelcomeFlow.test.ts)
- [src/components/onboarding/WelcomeFlow.tsx](src/components/onboarding/WelcomeFlow.tsx)
- [src/lib/launch-dialogs.test.ts](src/lib/launch-dialogs.test.ts)
- [src/lib/launch-dialogs.ts](src/lib/launch-dialogs.ts)
- [src/lib/onboarding.test.ts](src/lib/onboarding.test.ts)
- [src/lib/onboarding.ts](src/lib/onboarding.ts)
- [src/lib/setup-import.test.ts](src/lib/setup-import.test.ts)
- [src/lib/setup-import.ts](src/lib/setup-import.ts)
- [src/onboarding-preview.tsx](src/onboarding-preview.tsx)
- [src/state/bot-creation.test.ts](src/state/bot-creation.test.ts)

</details>



### Purpose and Scope
This document details the desktop onboarding flow in OpenMausBot, covering the initialization steps under `src/components/onboarding/`, server-side engine detection via `/api/instances`, setup import parsing (`server/setup-import.ts`), TCC permission polling, setup suggestions, and initial greetings powered by `WelcomeFlow`, `WelcomeGate`, and related modules [src/components/onboarding/WelcomeFlow.tsx:51-63](), [docs/verification/onboarding.md:1-12](), [server/setup-import.ts:1-10]().

---

## 1. Onboarding Component Structure & Steps
The onboarding sequence initializes the desktop application on first run, guiding users through engine discovery, credential sign-in, permission provisioning, and backend selection [src/components/onboarding/WelcomeFlow.tsx:51-63](), [docs/verification/onboarding.md:1-12](). 

As documented in `src/components/onboarding/WelcomeFlow.tsx`, the welcome sequence manages beats via `beatsFor()` and state preservation (`saveWelcomeDraft`, `readWelcomeDraft`) [src/components/onboarding/WelcomeFlow.tsx:69-79](). The flow comprises:
- **Screen 1 ("Meet OpenMausBot")**: Introduces the application, allows typing a sample prompt, and presents alternative ways to connect or set up later if no AI engine works immediately [docs/verification/onboarding.md:3-5]().
- **Screen 2 ("Introducing your Chief of Staff")**: Appears over an empty app to establish the primary Chief of Staff bot or choose an existing bot where the person already has them [docs/verification/onboarding.md:6-8]().
- **Completion & Landing**: Landing concludes directly in the Chief's chat, where initial messages, helper follow-ups (`POST /api/bots/:id/helper-followup`), and contextual chips offer options for what is still missing [docs/verification/onboarding.md:8-11]().

```mermaid
graph TD
    subgraph "Natural Language Space: User Onboarding Journey"
      A["Welcome Screen: Meet OpenMausBot"] --> B["Detect Installed CLI Engines"]
      B --> C["Introducing Chief of Staff Screen"]
      C --> D["Chief's Chat & Initial Greeting Landing"]
    end

    subgraph "Code Entity Space: Implementation Components"
      E["src/components/onboarding/WelcomeFlow.tsx"] --> F["server/harness/registry.ts:ProviderRegistry"]
      F --> G["src/components/onboarding/ChiefIntro.tsx"]
      G --> H["server/initial-greeting.ts"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/components/onboarding/WelcomeFlow.tsx:51-79](), [docs/verification/onboarding.md:3-12](), [src/lib/onboarding.ts:96-100]()`

---

## 2. Engine Detection via `/api/instances` & Starter Model Selection
The harness server manages provider runtimes through `ProviderRegistry` [server/harness/registry.ts:58-74](). When the onboarding flow queries `/api/instances`, the registry evaluates active configurations and builds operational snapshots [server/harness/registry.ts:76-124]().

### Automatic Starter Model Selection
During onboarding, the server or frontend selects a default starter model without requiring the user to open the model picker [docs/verification/onboarding.md:36-37](). It verifies that the selected instance is available and authenticated before executing the first composer message [docs/verification/onboarding.md:111-115]().

```mermaid
sequenceDiagram
    participant UI as "WelcomeFlow.tsx / ChatView"
    participant API as "/api/instances endpoint"
    participant Reg as "ProviderRegistry.load()"
    participant Sel as "Model Selection & Starter Logic"

    UI->>API: "GET /api/instances"
    API->>Reg: "describe() instances"
    Reg-->>API: "ProviderSnapshot[] (state: available/unavailable)"
    API-->>UI: "InstanceInfo[] with CLI/Auth status"
    UI->>Sel: "Select starter model (e.g. Pepper)"
    Sel-->>UI: "Assign valid modelSelection to Bot record"
```
*Sources: [docs/verification/onboarding.md:36-37](), [src/components/onboarding/WelcomeFlow.tsx:51-105]()*

---

## 3. Bringing in Existing AI Setups (`setup-import.ts`)
During onboarding or setup, OpenMausBot can import existing skills and MCP servers from other AI tools on the host computer (`server/setup-import.ts`) [server/setup-import.ts:1-6](). 

- **Path Scoping**: `setupPaths()` scans specific dotfiles and directories such as `~/.claude/skills`, `~/.codex/skills`, `~/.claude.json`, and `~/.cursor/mcp.json` while explicitly refusing credentials, session tokens, and transcript files [server/setup-import.ts:101-123](), [server/setup-import.test.ts:127-135]().
- **Safety & Isolation**: Credential files are checked using redaction heuristics (`holdsCredential`), and file reads enforce strict size limits (`CONFIG_MAX_BYTES`, `CLAUDE_JSON_MAX_BYTES`) and symlink safety checks [server/setup-import.ts:13-16](), [server/setup-import.ts:96-98]().

```mermaid
graph TD
    subgraph "Natural Language Space: Setup Import Pipeline"
      A["Scan Host Dotfiles & Tool Paths"] --> B["Filter Skills & MCP Servers Safely"]
      B --> C["Import Skills & Register MCP Servers"]
    end

    subgraph "Code Entity Space: Implementation Modules"
      D["server/setup-import.ts:setupPaths()"] --> E["server/setup-import.ts:applySetupImport()"]
      E --> F["server/imported-skills.ts:storeImportedSkills()"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [server/setup-import.ts:1-123](), [server/setup-import.test.ts:127-135]()`

---

## 4. Initial Greeting, Setup Choices, & Setup Suggestions
When a new bot or Chief of Staff is initialized, the server seeds initial messages and setup choices before the full user interface exists [server/initial-greeting.ts:1-59]().

- **Initial Greeting**: `initialGreeting()` formats a localized greeting string combining the bot's name and the user's recognized profile name via `greetingName()` [server/initial-greeting.ts:44-47]().
- **Setup Suggestions**: `setupSuggestionPrompt()` builds prompts using `SuggestionFacts` (including bot name, title, department, connected apps, about-me excerpts, and other jobs) to generate tailored setup choices (`setupChoices()`) [server/setup-suggestions.ts:17-31](), [server/setup-suggestions.ts:44-98]().

```mermaid
graph TD
    subgraph "Natural Language Space: Greeting and Suggestions"
      A["Initialize Bot or Chief"] --> B["Generate Initial Greeting Line"]
      B --> C["Offer Setup Choices & Side Jobs"]
    end

    subgraph "Code Entity Space: Server Greeting & Suggestions"
      D["server/initial-greeting.ts:initialGreeting()"] --> E["server/setup-suggestions.ts:setupSuggestionPrompt()"]
      E --> F["server/setup-request.ts:openSetupOffer()"]
    end

    A -.-> D
    B -.-> D
    C -.-> E
    E -.-> F

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [server/initial-greeting.ts:1-59](), [server/setup-suggestions.ts:17-98](), [server/setup-request.ts:1-15]*

---

## 5. TCC Permission Polling & Native Integrations
To perform computer-use tasks (such as screen recording and UI automation), the desktop shell verifies operating system permissions (Transparency, Consent, and Control - TCC on macOS).

- **Permission State Checks**: The main process polls native permission states via helper scripts and IPC channels [electron/app-permissions.mjs]().
- **Interactive Prompting**: If accessibility or screen capture permissions are missing, the onboarding flow surfaces guided modals allowing users to open System Settings directly from the app.

```mermaid
graph TD
    subgraph "Natural Language Space: Permission Verification"
      A["Check Screen Recording Access"] --> B["Check Accessibility Permissions"]
      B --> C["Prompt System Settings if Denied"]
    end

    subgraph "Code Entity Space: Native Permission Modules"
      D["electron/app-permissions.mjs"] --> E["electron/main.mjs (IPC Surface)"]
      E --> F["src/components/onboarding/PermissionStep.tsx"]
    end

    A -.-> D
    B -.-> D
    C -.-> F
    D -.-> E

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [electron/app-permissions.mjs](), [electron/main.mjs]()*

---

# Page: Analytics & Diagnostics

# Analytics & Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/security/analytics.mdx](apps/docs/content/docs/security/analytics.mdx)
- [docs/analytics.md](docs/analytics.md)
- [electron/desktop-prefs.d.mts](electron/desktop-prefs.d.mts)
- [electron/desktop-prefs.mjs](electron/desktop-prefs.mjs)
- [electron/desktop-prefs.node-test.mjs](electron/desktop-prefs.node-test.mjs)
- [server/redact.test.ts](server/redact.test.ts)
- [server/redact.ts](server/redact.ts)
- [shared/redact.ts](shared/redact.ts)
- [src/components/AppNotices.test.ts](src/components/AppNotices.test.ts)
- [src/components/AppNotices.tsx](src/components/AppNotices.tsx)

</details>



## Purpose & Scope

Section 7.2 covers the telemetry, diagnostics, and error reporting subsystems of OpenMausBot. This includes client-side usage tracking and opt-out controls via PostHog (`[src/lib/analytics.ts]()`), cross-port desktop preference coordination (`[electron/desktop-prefs.mjs]()`), secure log exports and desktop crash metadata redaction (`[electron/diagnostics.mjs]()`), and actionable update error normalization (`[electron/update-errors.mjs]()`).

---

## Usage Analytics & Telemetry SPI

OpenMausBot collects opt-in product analytics using PostHog (`us.i.posthog.com`) with a write-only public key (`[src/lib/analytics.ts]()`). To maintain strict user privacy, autocapture, pageviews, surveys, and feature flags are disabled to prevent leaking conversation text, message inputs, or system prompts (`[docs/analytics.md:9-18]()`).

### Key Functions and Data Flow

- **`analyticsEnabled()`**: Reads opt-out status. It checks the desktop preferences bridge (`desktopSwitch()?.enabled()`) which coordinates across randomized server ports, falling back to `localStorage` under `omb-analytics-opt-out` (`[docs/analytics.md:20-33]()`). If storage is unreadable, it defaults to enabled (`true`), though the runtime choice is cached in memory.
- **`optAction(enabled, running)`**: Pure helper determining whether the app needs to `init`, `opt-in`, `opt-out`, or do `none` depending on client initialization state.
- **`setAnalyticsEnabled(enabled)`**: Persists preference changes to local storage and desktop preferences, updating PostHog's tracking capture state immediately without process restart (`[electron/desktop-prefs.mjs:91-93]()`).
- **`initAnalytics()`**: Lazy-loads `posthog-js` on demand to avoid bundling initialization into startup chunks (`[docs/analytics.md:9-14]()`). It registers global properties like `app_version` and `surface` (`local` vs `server`) (`[docs/analytics.md:17-18]()`), tracks `app_first_open` on fresh installs, and fires `app_opened`.
- **`locationProperty()` & `dropLocation()`**: Scrubs URLs, pathnames, query parameters, search engines, and tracking campaign tokens (`utm_*`, `gclid`, etc.) from all payloads before they leave the client (`[docs/analytics.md:39-41]()`).

```mermaid
graph TD
    A["setAnalyticsEnabled(enabled)"] --> B["optAction(enabled, ready)"]
    B -->|"enabled=false, running=true"| C["posthog.opt_out_capturing()"]
    B -->|"enabled=true, running=true"| D["posthog.opt_in_capturing()"]
    B -->|"enabled=true, running=false"| E["initAnalytics()"]
    B -->|"enabled=false, running=false"| F["none (No network call)"]
    E --> G["posthog.init(TOKEN, options)"]
    G --> H["Check omb-installed marker"]
    H -->|"New Install"| I["posthog.capture('app_first_open', platform)"]
    H -->|"Existing"| J["posthog.capture('app_opened', platform)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Analytics opt-out and initialization flow mapped to `[src/lib/analytics.ts]()` and `[electron/desktop-prefs.mjs]()` functions.*

Sources: `[src/lib/analytics.ts]()`, `[electron/desktop-prefs.mjs:1-93]`, `[docs/analytics.md:1-48]()`

---

## Redacted Log Export & Diagnostics Bundle

The desktop diagnostics utility (`[electron/diagnostics.mjs]()`) generates bug-report bundles containing system info, app facts, and bounded log tails. Because workspace credentials and API tokens frequently appear in process environment variables or log outputs, a rigorous multi-stage redaction pipeline scrubs all potential secrets using shared regex patterns (`[shared/redact.ts:16-38]()`).

### Redaction and Security Mechanisms

- **`CREDENTIAL_ENV_NAMES`**: Lists sensitive environment variables shared with workspace credential definitions to ensure complete parity across log outputs and telemetry streams (`[server/redact.ts:3-10]()`).
- **`CREDENTIAL_TOKEN_FORMATS`**: Regex patterns matching high-entropy secret token formats (`sk-`, `xai-`, `gsk_`, `ak_`, GitHub tokens, Slack tokens, AWS `AKIA`, Google `AIza`, npm tokens) to redact them on sight (`[shared/redact.ts:16-38]()`).
- **`redactSecretsInLine(line)`**: Scrubs URLs (stripping query parameters, userinfo, and fragments), environment assignments, authorization headers, cookies, Bearer tokens, and PEM private key blocks (`[shared/redact.ts:89-104]()`).
- **`readSafeLogTail(logPath, maxBytes)`**: Safely reads file tails by verifying link counts and asserting safe flag behaviors to prevent symlink traversal attacks.

```mermaid
graph TD
    A["Raw Log Line / Config Dump"] --> B["redactSecretsInLine(text)"]
    B --> C["URL Parser: Strip Userinfo & Query Params"]
    C --> D["Match isSecretName(key)"]
    D --> E["Match KEY_PREFIXES (sk-, xai-, gsk_, etc.)"]
    E --> F["Scrub Authorization Headers & Cookies"]
    F --> G["Scrub PEM Private Key Blocks"]
    G --> H["Clean Exportable String"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Data flow for the log redaction engine defined in `[shared/redact.ts]()` and `[server/redact.ts]()`.*

Sources: `[electron/diagnostics.mjs]()`, `[shared/redact.ts:1-109]`, `[server/redact.ts:1-48]()`, `[server/redact.test.ts:1-131]()`

---

## Update Error Reporting & Platform Recovery

The auto-update error translation utility maps raw platform, installer, and network exceptions into clear, actionable user guidance without exposing low-level system paths or security bypasses.

### Error Classification Logic

- **Integrity Failures**: Errors matching verification failures or code signature mismatches are categorized strictly as verification faults, advising users to download fresh installers.
- **TLS & Certificate Issues**: TLS verification errors point users toward verifying system clocks, VPNs, or proxies without disabling certificate validation.
- **Resource Constraints**: Disk space issues (`ENOSPC`) and file locks (`EACCES`, `EPERM`, `EBUSY`) provide targeted recovery instructions.

```mermaid
graph TD
    A["Raw Error object / message"] --> B["updateErrorMessage(error)"]
    B --> C{"Integrity / Checksum / Signer Error?"}
    C -->|"Yes"| D["Return: 'The update failed verification...'"]
    C -->|"No"| E{"TLS / Certificate Error?"}
    E -->|"Yes"| F["Return: 'The update connection could not be verified...'"]
    E -->|"No"| G{"Disk Full (ENOSPC)?"}
    G -->|"Yes"| H["Return: 'Not enough disk space...'"]
    G -->|"No"| I{"File Busy (EBUSY) / Perms?"}
    I -->|"Yes"| J["Return: 'An update file is in use...'"]
    I -->|"No"| K["Return original message or network fallback"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Decision tree for error message translation and platform recovery.*

Sources: `[electron/desktop-prefs.node-test.mjs:1-105]`, `[electron/desktop-prefs.mjs:1-135]()`

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/multiple-accounts.mdx](apps/docs/content/docs/connected-apps/multiple-accounts.mdx)
- [apps/docs/content/docs/troubleshooting/connected-apps.mdx](apps/docs/content/docs/troubleshooting/connected-apps.mdx)
- [cloudflare/composio-broker/src/index.test.ts](cloudflare/composio-broker/src/index.test.ts)
- [cloudflare/composio-broker/src/index.ts](cloudflare/composio-broker/src/index.ts)
- [cloudflare/composio-broker/src/session-identity.test.ts](cloudflare/composio-broker/src/session-identity.test.ts)
- [docs/composio.md](docs/composio.md)
- [docs/superpowers/plans/2026-08-31-04-connector-scopes.md](docs/superpowers/plans/2026-08-31-04-connector-scopes.md)
- [electron/credential-patch.mjs](electron/credential-patch.mjs)
- [electron/credential-patch.node-test.mjs](electron/credential-patch.node-test.mjs)
- [server/bot-overview.test.ts](server/bot-overview.test.ts)
- [server/bot-overview.ts](server/bot-overview.ts)
- [server/composio-auth-configs.test.ts](server/composio-auth-configs.test.ts)
- [server/composio-project.ts](server/composio-project.ts)
- [server/composio-reuse.test.ts](server/composio-reuse.test.ts)
- [server/composio-session.ts](server/composio-session.ts)
- [server/composio.test.ts](server/composio.test.ts)
- [server/composio.ts](server/composio.ts)
- [server/connector-auth-config-hint.ts](server/connector-auth-config-hint.ts)
- [server/connector-proxy.test.ts](server/connector-proxy.test.ts)
- [server/connector-proxy.ts](server/connector-proxy.ts)
- [server/decider/config.ts](server/decider/config.ts)
- [server/decider/openrouter-models.ts](server/decider/openrouter-models.ts)
- [server/routes/config.ts](server/routes/config.ts)
- [server/routes/decider.ts](server/routes/decider.ts)
- [src/components/PluginsPanel.navigation.test.ts](src/components/PluginsPanel.navigation.test.ts)
- [src/components/PluginsPanel.test.ts](src/components/PluginsPanel.test.ts)
- [src/components/PluginsPanel.tsx](src/components/PluginsPanel.tsx)

</details>



OpenMausBot utilizes external integration layers to extend agent capabilities into third-party SaaS platforms, credential management, and cloud infrastructure. These layers are partitioned into Composio Connect for application toolkits, the Cloudflare control plane for managed identity and tunneling, and secure credential entry surfaces.

As a parent page, this section provides a high-level overview of these integration subsystems. For deep technical details, refer to the respective child pages:
- [Composio Connect Integration](#8.1)
- [API Keys & Credential UI](#8.2)
- [Cloudflare Control Plane](#8.3)

Sources: [`server/composio.ts:1-10`](), [`src/components/PluginsPanel.tsx:1-15`]()

---

## Integration Architecture

The harness server and external Cloudflare Workers coordinate these integrations through dedicated modules that abstract REST APIs, Model Context Protocol (MCP) tool routing, and OAuth handshakes.

Title: "Integration Subsystem Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Marketplace"]
        B["Connected Accounts"]
        C["Credential Storage"]
        D["Managed Tunnel"]
    end

    subgraph "Code Entity Space"
        A --- E["server/composio.ts:listToolkits()"]
        B --- F["server/composio.ts:connectedServices()"]
        C --- G["src/components/ApiKeys.tsx:ApiKeyRow"]
        D --- H["cloudflare/control-plane/src/endpoints.ts:provisionManagedEndpoint()"]
    end
```
Sources: [`server/composio.ts:10-25`](), [`src/components/PluginsPanel.tsx:15-30`](), `src/components/ApiKeys.tsx:1-10` (not provided in full, but implied by context), `cloudflare/control-plane/src/endpoints.ts:1-15` (not provided in full, but implied by context)

---

## Composio Connect Integration

Composio functions as the primary gateway for bots to interact with external SaaS platforms such as Slack, GitHub, Gmail, and Notion. The integration relies on a session-based model where a project API key instantiates a reusable Composio Session [`server/composio.ts:1-5`]().

*   **Toolkit Catalog & Status:** The `PluginsPanel` component fetches available toolkits and connection states from `/api/connectors/connected` and `/api/connectors/catalog` [src/components/PluginsPanel.tsx:129-137](). The `connectionMode` function [`server/composio.ts:139-143`]() determines if the connection is "managed", "self-hosted", or "unavailable".
*   **Multi-Account Support:** Sessions are configured with multi-account capabilities (`MULTI_ACCOUNT_CONFIG`), allowing users to maintain multiple labeled accounts (e.g., work vs. personal) per toolkit without silent overrides [`server/composio.ts:38-41`](), [`cloudflare/composio-broker/src/index.ts:101-106`](). The `normalizeAccountAlias` function [`cloudflare/composio-broker/src/index.ts:117-126`]() ensures aliases are valid.
*   **Managed Broker:** The `cloudflare/composio-broker/` Cloudflare Worker handles OAuth token exchanges for official packaged builds so end-users do not need their own Composio developer keys [`cloudflare/composio-broker/src/index.ts:1-15`](). The `brokerRequest` function [`server/composio.ts:171-174`]() is used for communication with this broker.

For details on the client implementation, toolkit catalogs, and broker flows, see **[Composio Connect Integration](#8.1)**.

Sources: [`server/composio.ts:1-174`](), [`src/components/PluginsPanel.tsx:1-143`](), [`cloudflare/composio-broker/src/index.ts:1-126`](), [`docs/composio.md:1-81`]()

---

## API Keys & Credential UI

Sensitive credentials required for external services are managed via a secure UI pattern (`ApiKeys.tsx`) that enforces write-only entry, preventing plaintext secrets from being echoed back to the renderer.

*   **Secure Storage:** Electron builds leverage operating-system-backed secure storage (`safeStorage`) to protect raw keys, while local configuration files store only non-sensitive identifiers [`docs/composio.md:15-18`](). The `electron/credential-patch.mjs` (not provided) module likely handles this.
*   **Config Hot Reload:** Updates to API keys trigger configuration reloads (`server/config.ts`) without requiring a full harness restart. The `liveSavePatch` function [`server/routes/config.ts:1`]() is central to this.
*   **Connected Apps Cache:** Frontend components utilize a module-scoped cache (`readCachedInventory` / `preloadConnectedApps`) to prevent UI flickering during asynchronous status checks [`src/components/PluginsPanel.tsx:8-9`]().

For details on credential state handling, write-only inputs, and config hot reloads, see **[API Keys & Credential UI](#8.2)**.

Sources: `src/components/ApiKeys.tsx:1-20` (not provided in full), [`server/routes/config.ts:1`](), [`src/components/PluginsPanel.tsx:8-9`](), [`docs/composio.md:15-18`]()

---

## Cloudflare Control Plane

The `cloudflare/control-plane/` Worker provides the serverless backend for managing installations, identity, and network tunnels.

*   **Identity & Auth:** Implements Better Auth with email OTP flows for cloud account management. The `cloudflare/control-plane/src/installations.ts` (not provided) and `cloudflare/control-plane/src/auth.ts` (not provided) modules are key here.
*   **Database & Migrations:** Utilizes Cloudflare D1 with structured migrations (`migrations/`) to track installation registrations and credential rotation tokens (`omb_install_…`). The `dbRuns` in `cloudflare/composio-broker/src/index.test.ts:33-34` demonstrate database interactions.
*   **Managed Endpoints & Tunnels:** Handles provisioning and lifecycle management of Cloudflare Tunnels that route secure traffic to local Electron gateway instances. The `companion-tunnel` (not provided) and `managed-companion-tunnel.mjs` (not provided) modules in Electron interact with this control plane.

Title: "Control Plane & Worker Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC["Cloud Installation"]
        OT["Email OTP Auth"]
        TN["Cloudflare Tunnel"]
    end

    subgraph "Code Entity Space"
        NC --- CC["cloudflare/control-plane/src/installations.ts:createInstallation()"]
        OT --- AA["cloudflare/control-plane/src/auth.ts:createAuth()"]
        TN --- EP["cloudflare/control-plane/src/endpoints.ts:provisionManagedEndpoint()"]
    end
```
Sources: `cloudflare/control-plane/src/installations.ts:1-25` (not provided in full), `cloudflare/control-plane/src/auth.ts:1-20` (not provided in full), `cloudflare/control-plane/src/endpoints.ts:1-30` (not provided in full), [`cloudflare/composio-broker/src/index.test.ts:33-34`]()

For details on D1 migrations, Better Auth configuration, and endpoint lifecycles, see **[Cloudflare Control Plane](#8.3)**.

Sources: `cloudflare/control-plane/README.md:1-40` (not provided in full), `cloudflare/control-plane/src/installations.ts:1-20` (not provided in full), `cloudflare/control-plane/src/endpoints.ts:1-20` (not provided in full), `cloudflare/control-plane/src/auth.ts:1-20` (not provided in full)

---

# Page: Composio Connect Integration

# Composio Connect Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/connected-apps/multiple-accounts.mdx](apps/docs/content/docs/connected-apps/multiple-accounts.mdx)
- [apps/docs/content/docs/troubleshooting/connected-apps.mdx](apps/docs/content/docs/troubleshooting/connected-apps.mdx)
- [cloudflare/composio-broker/src/index.test.ts](cloudflare/composio-broker/src/index.test.ts)
- [cloudflare/composio-broker/src/index.ts](cloudflare/composio-broker/src/index.ts)
- [cloudflare/composio-broker/src/session-identity.test.ts](cloudflare/composio-broker/src/session-identity.test.ts)
- [docs/composio.md](docs/composio.md)
- [docs/superpowers/plans/2026-08-31-04-connector-scopes.md](docs/superpowers/plans/2026-08-31-04-connector-scopes.md)
- [electron/credential-patch.mjs](electron/credential-patch.mjs)
- [electron/credential-patch.node-test.mjs](electron/credential-patch.node-test.mjs)
- [server/bot-overview.test.ts](server/bot-overview.test.ts)
- [server/bot-overview.ts](server/bot-overview.ts)
- [server/composio-auth-configs.test.ts](server/composio-auth-configs.test.ts)
- [server/composio-project.ts](server/composio-project.ts)
- [server/composio-reuse.test.ts](server/composio-reuse.test.ts)
- [server/composio-session.ts](server/composio-session.ts)
- [server/composio.test.ts](server/composio.test.ts)
- [server/composio.ts](server/composio.ts)
- [server/connector-auth-config-hint.ts](server/connector-auth-config-hint.ts)
- [server/connector-proxy.test.ts](server/connector-proxy.test.ts)
- [server/connector-proxy.ts](server/connector-proxy.ts)
- [server/decider/config.ts](server/decider/config.ts)
- [server/decider/openrouter-models.ts](server/decider/openrouter-models.ts)
- [server/routes/config.ts](server/routes/config.ts)
- [server/routes/decider.ts](server/routes/decider.ts)
- [src/components/PluginsPanel.navigation.test.ts](src/components/PluginsPanel.navigation.test.ts)
- [src/components/PluginsPanel.test.ts](src/components/PluginsPanel.test.ts)
- [src/components/PluginsPanel.tsx](src/components/PluginsPanel.tsx)

</details>



### Purpose and Scope
This page details the implementation of the Composio integration in OpenMausBot, covering the core server orchestrator (`server/composio.ts`), the stdio MCP connector proxy (`server/connector-proxy.ts`), the client-side marketplace (`src/components/PluginsPanel.tsx`), the Cloudflare broker worker (`cloudflare/composio-broker/src/index.ts`), multi-account management, and connection security.

Sources: [server/composio.ts:1-20](), [src/components/PluginsPanel.tsx:1-13](), [cloudflare/composio-broker/src/index.ts:1-20](), [server/connector-proxy.ts:1-20]()

---

### Architecture Overview & Dual-Client Design

The integration is centralized in `server/composio.ts`, which interfaces with two distinct Composio layers:
1. **Connect Meta-MCP**: A session-based MCP endpoint that owns connection state, auth links, and tool execution [server/composio.ts:1-20](). OpenMausBot creates a stable `user_id` per installation and reuses a single `session_id` to maintain continuity.
2. **v3 Backend API**: Used to fetch the full marketplace catalog, including logos and descriptions, and to manage project-level auth configurations [server/composio.ts:10-16]().

#### Data Flow: Tool Execution & Connection Brokering
The following diagram illustrates how a user request or agent action flows through the integration layers, bridging natural language intent to specific code entities.

**Plugin Execution & Brokering Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: 'Send a Slack message'"]
    end

    subgraph "Code Entity Space"
        Claude["ClaudeDriver server/drivers/claude.ts"]
        Proxy["connector-proxy.ts Stdio Bridge"]
        Harness["Harness server/composio.ts"]
        Broker["Cloudflare Broker cloudflare/composio-broker/src/index.ts"]
    end

    User --> Claude
    Claude -->|"tools/call"| Proxy
    Proxy -->|"COMPOSIO_MANAGE_CONNECTIONS"| Harness
    Harness -->|"POST /api/internal/connectors/request"| UI["PluginsPanel.tsx Connection Card"]
    Proxy -->|"Standard Tool Call"| Broker
    Broker -->|"MCP Relay"| Composio["Composio Connect API"]
```
Sources: [server/composio.ts:134-145](), [cloudflare/composio-broker/src/index.ts:1-20](), [server/connector-proxy.ts:70-80]()

---

### Core Server Implementation (`server/composio.ts`)

OpenMausBot utilizes Composio's **Multi-Account Mode** to allow users to maintain multiple accounts per toolkit (e.g., separate work and personal Slack workspaces) without silent overwrites [server/composio.ts:17-17]().

* **Stability**: The `prepareProjectSession` function ensures a stable session is fetched or created for the installation's unique user ID [server/composio.ts:34-34]().
* **Configuration**: Sessions are created with multi-account configuration enabled and an explicit selection requirement [cloudflare/composio-broker/src/index.ts:101-118]().

| Function / Symbol | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `connectionStatus()` | Aggregates connection state. | Fetches session toolkits and connected accounts, merging them into a `ConnectorServiceState` [server/composio.ts:40-51]() |
| `authorizeService()` | Generates OAuth redirect. | Requests an auth link for a specific toolkit slug and optional alias [server/composio.ts:67-92]() |
| `removeAccount()` | Revokes a specific grant. | Calls the DELETE endpoint for a specific `connected_account_id` [server/composio.ts:90-90]() |
| `applyManagedBrokerMessage()` | Handles broker access messages. | Parses managed broker connection envelopes and updates local access tokens [server/composio.ts:33-33]() |

Sources: [server/composio.ts:36-112](), [cloudflare/composio-broker/src/index.ts:101-118]()

---

### Connector Proxy & MCP Stdio Bridge (`server/connector-proxy.ts`)

The connector proxy runs as a subprocess communicating via stdio JSON-RPC, translating MCP calls from agent drivers into secure interaction cards or relaying them to upstream endpoints [server/connector-proxy.ts:1-22]().

* **Secret Filtering**: Ensures that authentication URLs and raw provider tokens never pass through the agent transcript; instead, connection requests surface as structured OpenMausBot chat cards [server/connector-proxy.ts:1-3]().
* **Tool Limitation & Aliasing**: Filters allowed tools and reads explicit account aliases (`alias` or `account` parameters) when invoking `COMPOSIO_MANAGE_CONNECTIONS` [server/connector-proxy.ts:30-31](), [server/connector-proxy.test.ts:104-114]().

**Connector Proxy Relaying Architecture**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Driver["server/drivers/claude.ts"]
        Proxy["server/connector-proxy.ts"]
        Upstream["Composio MCP Upstream Endpoint"]
    end

    Driver -->|"JSON-RPC stdio"| Proxy
    Proxy -->|"POST Relay w/ mcp-session-id"| Upstream
    Upstream -->|"Event-Stream / JSON"| Proxy
    Proxy -->|"Filtered Response"| Driver
```
Sources: [server/connector-proxy.ts:59-138](), [server/connector-proxy.test.ts:70-82]()

---

### Managed Broker Worker (`cloudflare/composio-broker/src/index.ts`)

For users without their own Composio API keys, OpenMausBot uses a managed broker located in `cloudflare/composio-broker/`.

* **Role**: Acts as a multi-tenant gateway to a central Composio project key [cloudflare/composio-broker/src/index.ts:31-70]().
* **Security**: Hashes installation tokens using SHA-256 before storage in D1 databases [cloudflare/composio-broker/src/index.test.ts:97-99]().
* **Isolation**: Ensures each installation only accesses its own `session_id` and `composio_user_id` [cloudflare/composio-broker/src/index.test.ts:101-117]().

Sources: [cloudflare/composio-broker/src/index.ts:1-35](), [cloudflare/composio-broker/src/index.test.ts:97-138]()

---

### Marketplace UI & Client Caching (`PluginsPanel.tsx`)

The `PluginsPanel` component renders the toolkit catalog and connected account inventory [src/components/PluginsPanel.tsx:123-143](). It uses robust caching and merging strategies to handle asynchronous OAuth flows.

* **State Merging**: Uses functions like `mergeCurrentConnectorStatus` and `mergeCompleteConnectorStatus` to guarantee that older "not connected" status responses do not overwrite newer, successful OAuth attempts [src/components/PluginsPanel.tsx:37-37](), [src/components/PluginsPanel.test.ts:120-142]().
* **Authoritative Responses**: The inventory loader checks an authoritative flag, falling back to cached inventory rather than wiping out displayed connections if the local store is unreadable [src/components/PluginsPanel.tsx:134-139]().

**Component Data Flow & Renderer-Neutral Inventory**
```mermaid
graph TD
    subgraph "React State Space"
        Store["AppState src/state/store.tsx"]
    end

    subgraph "Plugins UI Space"
        PP["PluginsPanel.tsx"]
        Preload["preloadConnectedApps()"]
    end

    PP --> Preload
    Preload -->|"GET /api/connectors/connected"| API["Harness Server server/composio.ts"]
    API -->|"ConnectorInventory"| Store
    Store -->|"ConnectorStatus"| PP
```
Sources: [src/components/PluginsPanel.tsx:123-143](), [server/composio.ts:1-20](), [src/components/PluginsPanel.test.ts:103-142]()

---

### Multi-Account Management & Security

* **Credential Storage**: Composio project keys are stored securely using Electron's operating-system-backed `safeStorage`. Local JSON configurations store only non-secret user and session identifiers [docs/composio.md:16-18]().
* **Scoped Key Permissions**: When self-hosting, project API keys require least-privilege permissions: Sessions (read/write), Toolkits (read), and Connected accounts (read/write) [docs/composio.md:62-68]().
* **Alias Enforcement**: When adding secondary accounts, the system enforces strict validation rules on account aliases to prevent silent overwrites [server/composio.ts:96-102](), [apps/docs/content/docs/connected-apps/multiple-accounts.mdx:10-18]().

Sources: [docs/composio.md:16-87](), [server/composio.ts:96-102](), [apps/docs/content/docs/connected-apps/multiple-accounts.mdx:1-27]()

---

# Page: API Keys & Credential UI

# API Keys & Credential UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [apps/docs/content/docs/computers/index.mdx](apps/docs/content/docs/computers/index.mdx)
- [apps/docs/content/docs/security/permissions-and-secrets.mdx](apps/docs/content/docs/security/permissions-and-secrets.mdx)
- [docs/verification/evidence/mcp-sign-in/authenticating.png](docs/verification/evidence/mcp-sign-in/authenticating.png)
- [docs/verification/evidence/mcp-sign-in/before.png](docs/verification/evidence/mcp-sign-in/before.png)
- [docs/verification/evidence/mcp-sign-in/waiting.png](docs/verification/evidence/mcp-sign-in/waiting.png)
- [docs/verification/mcp-sign-in.md](docs/verification/mcp-sign-in.md)
- [scripts/gen-mascot-bodies.ts](scripts/gen-mascot-bodies.ts)
- [scripts/mascot-bodies/generated.test.mjs](scripts/mascot-bodies/generated.test.mjs)
- [scripts/testing/index-route-ratchet.test.ts](scripts/testing/index-route-ratchet.test.ts)
- [scripts/testing/mcp-sign-in-preview.tsx](scripts/testing/mcp-sign-in-preview.tsx)
- [scripts/testing/secret-card-descriptions.test.ts](scripts/testing/secret-card-descriptions.test.ts)
- [scripts/testing/tighten-ratchets.test.ts](scripts/testing/tighten-ratchets.test.ts)
- [scripts/testing/verification-docs.test.ts](scripts/testing/verification-docs.test.ts)
- [scripts/tighten-ratchets.mjs](scripts/tighten-ratchets.mjs)
- [scripts/verify-mcp-sign-in.ts](scripts/verify-mcp-sign-in.ts)
- [server/bot-logins.test.ts](server/bot-logins.test.ts)
- [server/bot-logins.ts](server/bot-logins.ts)
- [server/host/README.md](server/host/README.md)
- [server/host/fill-login-turn.test.ts](server/host/fill-login-turn.test.ts)
- [server/host/secret-cards.test.ts](server/host/secret-cards.test.ts)
- [server/host/secret-cards.ts](server/host/secret-cards.ts)
- [server/mcp-oauth-discovery.test.ts](server/mcp-oauth-discovery.test.ts)
- [server/mcp-oauth-discovery.ts](server/mcp-oauth-discovery.ts)
- [server/mcp-oauth-store.test.ts](server/mcp-oauth-store.test.ts)
- [server/mcp-oauth-store.ts](server/mcp-oauth-store.ts)
- [server/mcp-oauth.test.ts](server/mcp-oauth.test.ts)
- [server/mcp-oauth.ts](server/mcp-oauth.ts)
- [server/onepassword.test.ts](server/onepassword.test.ts)
- [server/onepassword.ts](server/onepassword.ts)
- [server/reply-habits.ts](server/reply-habits.ts)
- [server/routes/README.md](server/routes/README.md)
- [server/routes/secret-cards.test.ts](server/routes/secret-cards.test.ts)
- [server/routes/secret-cards.ts](server/routes/secret-cards.ts)
- [server/routes/sign-in-cards.test.ts](server/routes/sign-in-cards.test.ts)
- [server/routes/sign-in-cards.ts](server/routes/sign-in-cards.ts)
- [server/routes/table.test.ts](server/routes/table.test.ts)
- [server/routes/vault.test.ts](server/routes/vault.test.ts)
- [server/routes/vault.ts](server/routes/vault.ts)
- [server/system-prompt.test.ts](server/system-prompt.test.ts)
- [server/system-prompt.ts](server/system-prompt.ts)
- [server/testing/fake-oauth-server.ts](server/testing/fake-oauth-server.ts)
- [server/testing/fake-onepassword.ts](server/testing/fake-onepassword.ts)
- [server/vault-store.ts](server/vault-store.ts)
- [shared/vault.ts](shared/vault.ts)
- [src/components/ConnectorCard.tsx](src/components/ConnectorCard.tsx)
- [src/components/ConnectorCard.watch.test.ts](src/components/ConnectorCard.watch.test.ts)
- [src/components/McpServersPanel.sign-in.test.ts](src/components/McpServersPanel.sign-in.test.ts)
- [src/components/SecretRequestCard.test.ts](src/components/SecretRequestCard.test.ts)
- [src/components/SecretRequestCard.tsx](src/components/SecretRequestCard.tsx)
- [src/components/SignInRequestCard.test.ts](src/components/SignInRequestCard.test.ts)
- [src/components/SignInRequestCard.tsx](src/components/SignInRequestCard.tsx)
- [src/lib/connector-oauth.test.ts](src/lib/connector-oauth.test.ts)
- [src/lib/connector-oauth.ts](src/lib/connector-oauth.ts)
- [src/lib/mcp-sign-in.test.ts](src/lib/mcp-sign-in.test.ts)
- [src/lib/mcp-sign-in.ts](src/lib/mcp-sign-in.ts)

</details>



The API Keys and Credential UI provides a secure, write-only interface for managing sensitive credentials required by OpenMausBot—including Composio project keys, Box tokens, OpenCode API keys, and model provider keys (`anthropic`, `openaiCompat`, `xai`, `deepseek`) [src/components/keys/KeyRow.tsx:1-139](), [src/components/EngineSetup.tsx:1-37](). The system ensures secrets are stored locally (using OS-backed secure storage via `safeStorage` in Electron or encrypted config files on web/hosted deployments) and never echoed back to the frontend after initial entry [src/components/keys/KeyRow.tsx:39-62](). Furthermore, the architecture handles MCP OAuth client dynamic discovery, browser-based sign-in flows [server/mcp-oauth.ts:1-189](), [server/mcp-oauth-discovery.ts:1-146](), [src/lib/mcp-sign-in.ts:1-101](), and bot-initiated secret requests [server/host/secret-cards.ts:1-118](), [src/components/SecretRequestCard.tsx:1-55]().

---

## 1. Secure Credential State & Electron Storage Architecture

In the packaged Electron application, credential state management is split between OS-encrypted storage (`credentials.bin`) and an in-memory copy-on-write state container [electron/secure-credential-state.mjs]().

### Distinguishing Store States
A critical requirement of the Electron credential loader (`electron/secure-credentials.mjs`) is distinguishing between three distinct states during startup:
1. **`empty`**: The store was read successfully, and the user has saved no credentials.
2. **`ok`**: The store was read and decrypted successfully; valid credentials are returned.
3. **`unavailable`**: The OS credential store (e.g., macOS Keychain) could not be read or is temporarily busy.

To handle transient macOS keychain locks during early boot, `readSecureCredentials` implements automatic retries with exponential backoff delays (`CREDENTIAL_READ_DELAYS_MS = [100, 200, 400, 800]`). Treating an unavailable store as "empty" would risk overwriting existing user data with an unconfigured default state.

Diagram 1: Natural Language to Code Entity Bridge for Secure Credential Initialization
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:SecureStorageInitialization"
        A["Read OS Keychain Storage"] --> B{"Keychain Available?"}
        B -- "No / Transient Lock" --> C["Retry with Exponential Backoff"]
        B -- "Yes" --> D["Decrypt Stored Credentials"]
    end

    subgraph "CodeEntitySpace:electron/secure-credentials.mjs"
        E["readSecureCredentials()"] --> F{"exists() & isAvailable()"}
        F -- "Unavailable" --> G["retryWithBackoff(CREDENTIAL_READ_DELAYS_MS)"]
        F -- "Success" --> H["decrypt(readFile())"]
        H --> I["createSecureCredentialState()"]
    end
```
Sources: [electron/secure-credentials.mjs:1-41](), [electron/secure-credential-state.mjs:44-78]()

---

## 2. KeyRow Component & Write-Only Credential Entry

The React frontend presents credential entry rows via `KeyRow.tsx` and `ApiKeys.tsx` [src/components/keys/KeyRow.tsx:81-139](), [src/components/ApiKeys.tsx:1-28](). Each row enforces a strict **write-only** security contract: once a key is saved, its plaintext value is never returned to the UI client, and masked summaries (`MASK = "••••••••"`) appended with the last four characters are displayed instead [src/components/keys/KeyRow.tsx:39-62]().

### Key Lifecycle States in `KeyRow`
1. **Unconfigured**: Input field is active with a placeholder showing the credential's expected format (e.g., `sk-ant-…`), accompanied by a "Save" action and documentation link [src/components/keys/KeyRow.test.ts:26-44]().
2. **Configured (Connected / Saved)**: Displays a masked token (`••••••••a1b2`), a success chip (`Connected` if testable, `Saved` otherwise), and `Replace` / `Remove` management buttons [src/components/keys/KeyRow.test.ts:46-66]().
3. **Rejected**: If a model provider or harness driver rejects the key during runtime checks, the UI flags the row (`Didn't work: The provider rejected this key.`) while keeping the row accessible for immediate replacement [src/components/keys/KeyRow.test.ts:81-90]().

Sources: [src/components/keys/KeyRow.tsx:1-139](), [src/components/keys/KeyRow.test.ts:1-171]()

---

## 3. Bot-Initiated Secret Requests & SecretRequestCard

When an active agent requires a custom secret or provider key during task execution, it issues a secure request card via `request_credential` [apps/docs/content/docs/security/permissions-and-secrets.mdx:25-50](), [server/host/secret-cards.ts:1-60]().

### Secret Delivery Modes
The `SecretRequestCard` component handles user input for secrets routed via two primary delivery mechanisms:
- **`ref` (One-Use Reference)**: Used for MCP server environment variables or authentication headers. The vault stores the actual secret value securely, issuing a temporary reference string (e.g., `secret-ref:[0-9a-f]{32}`) that is valid for a single redemption window [apps/docs/content/docs/security/permissions-and-secrets.mdx:39-44](), [server/host/secret-cards.test.ts:103-118]().
- **`file` (Workspace File Write)**: Writes the secret value into a private, restricted `.openmausbot-secrets` folder within the bot's workspace layer. The file is automatically garbage-collected after 24 hours or when the conversation concludes [apps/docs/content/docs/security/permissions-and-secrets.mdx:45-50](), [server/host/secret-cards.ts:107-117]().

Sources: [src/components/SecretRequestCard.tsx:1-55](), [server/host/secret-cards.ts:1-118](), [server/host/secret-cards.test.ts:1-118]()

---

## 4. Connected Apps Cache (`connected-apps-cache.ts`)

Because the plugins and connected-apps panel is rendered as a modal, its in-memory inventory is unloaded when closed [src/lib/connected-apps-cache.ts:1-6](). To prevent the UI from flashing an empty list on reopen while waiting for network responses—or worse, displaying an empty state when the credential store is temporarily unreadable—OpenMausBot maintains a persistent local cache in `localStorage` (`omb-connected-apps`) [src/lib/connected-apps-cache.ts:16-21]().

The caching layer explicitly strips any secret values, storing only app slugs, account IDs, connection status, and timestamps [src/lib/connected-apps-cache.ts:7-11](). It also safely handles private browsing modes and storage quota exceptions where `localStorage` access throws errors [src/lib/connected-apps-cache.ts:23-32]().

Sources: [src/lib/connected-apps-cache.ts:1-81](), [src/lib/connected-apps-cache.test.ts:1-79]()

---

## 5. MCP OAuth Sign-In & Dynamic Discovery

For external Model Context Protocol (MCP) servers requiring OAuth authentication, OpenMausBot implements a robust OAuth 2.1 client flow with PKCE (`S256`), dynamic client registration, and local loopback callback listeners [server/mcp-oauth.ts:1-189](), [server/mcp-oauth-discovery.ts:1-146](), [src/lib/mcp-sign-in.ts:1-101]().

### OAuth Flow Architecture
1. **Discovery (`discoverMcpAuth`)**: Inspects the MCP server response or `WWW-Authenticate` header hints (`resource_metadata`) to locate the OAuth authorization server and its endpoints securely [server/mcp-oauth-discovery.ts:36-41](), [server/mcp-oauth-discovery.ts:101-146]().
2. **Manager (`McpOAuthManager`)**: Manages pending sign-in flows (`McpSignInPhase`: `"waiting"`, `"succeeded"`, `"failed"`, `"cancelled"`, `"expired"`), binding authorization requests to unique flow IDs and starting transient local HTTP servers on loopback ports [server/mcp-oauth.ts:11-63](), [server/mcp-oauth.ts:133-141]().
3. **Client Flow (`runMcpSignIn` & `completeMcpSignIn`)**: Initiates the sign-in request via REST API (`POST /api/mcp/servers/{name}/sign-in`), opens the validated loopback or HTTPS authorization URL in the browser, polls for completion, and submits the callback URL securely via JSON body [src/lib/mcp-sign-in.ts:38-101]().

Diagram 2: Natural Language to Code Entity Bridge for MCP OAuth Authentication
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:MCPOAuthFlow"
        A["User Requests MCP Sign-In"] --> B["Discover Authorization Metadata"]
        B --> C["Open System Browser for Approval"]
        C --> D["Capture Loopback Callback & Exchange Code"]
        D --> E["Store Encrypted Access & Refresh Tokens"]
    end

    subgraph "CodeEntitySpace:server/mcp-oauth.ts & src/lib/mcp-sign-in.ts"
        F["runMcpSignIn()"] --> G["discoverMcpAuth()"]
        G --> H["McpOAuthManager.start()"]
        H --> I["listen() on Loopback Port"]
        I --> J["completeMcpSignIn()"]
    end
```
Sources: [server/mcp-oauth.ts:1-189](), [server/mcp-oauth-discovery.ts:1-146](), [src/lib/mcp-sign-in.ts:1-101](), [server/mcp-oauth.test.ts:1-164]()

---

## 6. Usage & Token Tracking

The `UsageSection` component provides visibility into resource consumption across all active bots without requiring access to external provider billing dashboards [src/components/UsageSection.tsx:1-4]().

### Usage Calculation Flow
Token and cost data are banked per settled turn on each task within `server/store.ts` and aggregated in the frontend via helper utilities in `src/lib/usage.ts` [src/lib/usage.ts:1-30]().

```mermaid
graph LR
    subgraph "DataAggregation"
        A["bot.tasks[].usage"] -- "sumUsage()" --> B["botUsage()"]
        B -- "formatTokens / formatUsd" --> C["UsageSection.tsx"]
    end

    subgraph "DisplayLogic"
        C -- "Sort by costUsd" --> D["Usage Table"]
        D -- "usageDetail()" --> E["Token Breakdown Tooltip"]
    end
```

### Key Metrics:
- **Turns**: Total completed interaction cycles [src/lib/usage.ts:6]()
- **Tokens**: Sum of input and output tokens, distinguishing between fresh input tokens and prompt-cached shares [src/lib/usage.ts:60-68]()
- **Cost**: Calculated based on metered vs. subscription billing types reported by the underlying engine [src/lib/usage.ts:56-61]()

Sources: [src/components/UsageSection.tsx:1-82](), [src/lib/usage.ts:1-141](), [src/lib/usage.test.ts:1-128]()

---

# Page: Cloudflare Control Plane

# Cloudflare Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/README.md](cloudflare/control-plane/README.md)
- [cloudflare/control-plane/migrations/0007_endpoint_provider_accounts.sql](cloudflare/control-plane/migrations/0007_endpoint_provider_accounts.sql)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/migrations/0015_tunnel_release.sql](cloudflare/control-plane/migrations/0015_tunnel_release.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/cloudflare-api.ts](cloudflare/control-plane/src/cloudflare-api.ts)
- [cloudflare/control-plane/src/config.ts](cloudflare/control-plane/src/config.ts)
- [cloudflare/control-plane/src/endpoint-accounts.ts](cloudflare/control-plane/src/endpoint-accounts.ts)
- [cloudflare/control-plane/src/endpoints.ts](cloudflare/control-plane/src/endpoints.ts)
- [cloudflare/control-plane/src/http.ts](cloudflare/control-plane/src/http.ts)
- [cloudflare/control-plane/src/index.ts](cloudflare/control-plane/src/index.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [cloudflare/control-plane/src/relay.ts](cloudflare/control-plane/src/relay.ts)
- [cloudflare/control-plane/src/tunnel-capacity.ts](cloudflare/control-plane/src/tunnel-capacity.ts)
- [cloudflare/control-plane/src/tunnel-release.ts](cloudflare/control-plane/src/tunnel-release.ts)
- [cloudflare/control-plane/test/control-plane.test.ts](cloudflare/control-plane/test/control-plane.test.ts)
- [cloudflare/control-plane/test/endpoint-accounts.test.ts](cloudflare/control-plane/test/endpoint-accounts.test.ts)
- [cloudflare/control-plane/test/managed-endpoints.test.ts](cloudflare/control-plane/test/managed-endpoints.test.ts)
- [cloudflare/control-plane/test/relay.test.ts](cloudflare/control-plane/test/relay.test.ts)
- [cloudflare/control-plane/test/setup.ts](cloudflare/control-plane/test/setup.ts)
- [cloudflare/control-plane/vitest.config.ts](cloudflare/control-plane/vitest.config.ts)
- [cloudflare/control-plane/wrangler.jsonc](cloudflare/control-plane/wrangler.jsonc)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



The Cloudflare Control Plane is an isolated Cloudflare Worker that manages cloud account identity, installation ownership, and the lifecycle of managed companion endpoints. It serves as the authoritative backend for provisioning public HTTPS endpoints via Cloudflare Tunnels while remaining strictly decoupled from local bot logic, message databases, or desktop state.

Sources: [cloudflare/control-plane/README.md:1-7]()

---

## System Architecture & Identity

The control plane runs on a serverless stack utilizing Cloudflare Workers, D1 (SQLite), and the Cloudflare API. It establishes a secure isolation boundary where connectivity orchestration and identity are managed remotely, while user prompts and execution outputs remain strictly local.

Sources: [cloudflare/control-plane/README.md:3-7]()

### Better Auth & OTP Integration
Identity management is powered by **Better Auth 1.7.7**, featuring an email OTP (One-Time Password) flow backed by signed bearer sessions, secure hashed OTP storage, and D1-backed IP and recipient rate-limiting [cloudflare/control-plane/README.md:10-14](). 
*   **Account Bearer Tokens:** Used for high-level account interactions and installation fleet management [cloudflare/control-plane/README.md:46-49]().
*   **Installation Credentials:** Independent, revocable `omb_install_…` tokens used by desktop instances (`electron/companion-account-service.mjs`) to manage their assigned companion tunnels. Account tokens and installation credentials are cryptographically separated and mutually exclusive [cloudflare/control-plane/README.md:15-17]().

Sources: [cloudflare/control-plane/README.md:10-17](), [cloudflare/control-plane/src/index.ts:74-134]()

---

## D1 Migrations & Database Schema

The system relies on a strictly versioned set of D1 migrations (`migrations/`) to maintain database schema integrity. Key migration milestones include Better Auth initialization (`0001`), installation ownership tables (`0002`), recipient-scoped OTP limiters (`0003`), managed endpoint resource records (`0004`), cleanup attempt counters (`0005`), idle-reclaim markers and capacity snapshots (`0006`), and multi-account endpoint provider associations (`0007`) [cloudflare/control-plane/README.md:32-53]().

| Table Name | Purpose |
| :--- | :--- |
| `installations` | Maps client instance IDs to authenticated user owners [cloudflare/control-plane/test/control-plane.test.ts:165-170]() |
| `installation_credentials` | Stores SHA-256 digests of installation tokens and 90-day expiry timestamps [cloudflare/control-plane/test/control-plane.test.ts:167-167]() |
| `installation_endpoints` | Tracks Cloudflare tunnel IDs, DNS record IDs, and operational lifecycle statuses [cloudflare/control-plane/test/control-plane.test.ts:169-169]() |
| `managed_endpoint_account_capacity` | Caches quota constraints and active capacity state across Cloudflare accounts [cloudflare/control-plane/test/setup.ts:34-34]() |
| `installation_action_rate_limits` | Sliding-window quotas for endpoint mutations and deletions [cloudflare/control-plane/test/control-plane.test.ts:168-168]() |
| `otp_recipient_rate_limits` | HMAC-keyed recipient limits protecting email dispatch channels [cloudflare/control-plane/test/control-plane.test.ts:171-171]() |

Sources: [cloudflare/control-plane/README.md:32-53](), [cloudflare/control-plane/test/control-plane.test.ts:160-177]()

---

## Data Flow: Managed Endpoint Provisioning

The following sequence diagram outlines the end-to-end lifecycle when an Electron installation requests an active managed endpoint.

**Managed Endpoint Provisioning Flow**
```mermaid
sequenceDiagram
    participant D as "DesktopElectron"
    participant W as "WorkerIndex [cloudflare/control-plane/src/index.ts]"
    participant DB as "D1Database"
    participant CF as "CloudflareAPI [cloudflare/control-plane/src/cloudflare-api.ts]"

    D->>W: "POST /v1/installations/self/endpoint"
    W->>W: "requireInstallation()"
    W->>DB: "enforceEndpointRateLimit()"
    W->>DB: "claimEndpoint() (Lease & Generation)"
    
    rect rgb(240, 240, 240)
    Note over W,CF: "Cloudflare Resource Reconciliation"
    W->>CF: "listTunnels(stable_name)"
    W->>CF: "createTunnel() if missing"
    W->>CF: "updateDNSRecord() (CNAME)"
    W->>CF: "getTunnelToken()"
    end

    W->>DB: "updateClaimedResources(tunnel_id, dns_id)"
    W->>DB: "Set status = 'ready'"
    W->>D: "200 OK { endpoint, connectorToken }"
```
Sources: [cloudflare/control-plane/src/endpoints.ts:140-201](), [cloudflare/control-plane/src/index.ts:105-107](), [cloudflare/control-plane/README.md:70-84]()

Sources: [cloudflare/control-plane/src/endpoints.ts:1-201](), [cloudflare/control-plane/README.md:70-84]()

---

## Key Components

### 1. Endpoint Lifecycle Manager (`src/endpoints.ts`)
This module implements the state machine for remote Cloudflare Tunnels and DNS records. It uses a **Lease and Generation** pattern to guarantee safe concurrent access and prevent resource duplication [cloudflare/control-plane/src/endpoints.ts:140-178]().
*   **Lifecycle Statuses:** Manages `pending`, `provisioning`, `ready`, `deleting`, `deleted`, and `error` states [cloudflare/control-plane/src/endpoints.ts:41-42]().
*   **Cleanup Cron (`sweepManagedEndpointCleanup`):** A scheduled trigger runs every 5 minutes to retry pending deletions and reclaim idle tunnels, keeping batch sizes bounded to respect subrequest limits [cloudflare/control-plane/src/endpoints.ts:12-13](), [cloudflare/control-plane/wrangler.jsonc:93-95]().

Sources: [cloudflare/control-plane/src/endpoints.ts:1-178](), [cloudflare/control-plane/wrangler.jsonc:93-95]()

### 2. Cloudflare API Wrapper (`src/cloudflare-api.ts`)
A typed client utilizing Zod schemas to interact with the Cloudflare v4 REST API [cloudflare/control-plane/src/cloudflare-api.ts:1-43](). It handles tunnel ingress mapping to the Electron-owned gateway (`http://127.0.0.1:8812`), DNS CNAME record allocation under the configured host suffix, and robust provider error normalization [cloudflare/control-plane/src/cloudflare-api.ts:5-68]().

Sources: [cloudflare/control-plane/src/cloudflare-api.ts:1-211](), [cloudflare/control-plane/src/config.ts:95-100]()

### 3. Installation Service (`src/installations.ts`)
Manages owner-scoped desktop registrations and credential lifecycle policies [cloudflare/control-plane/src/installations.ts:25-31](). It enforces strict limits (maximum 100 active installations per account) and stores only SHA-256 hashes of installation credentials (`omb_install_…`), returning plaintext secrets exclusively upon initial creation or explicit rotation [cloudflare/control-plane/README.md:71-86]().

Sources: [cloudflare/control-plane/src/installations.ts:50-198]()

### 4. Push Notification Service (`src/push.ts`)
Handles Apple Push Notification service (APNs) device registration (`/v1/installations/self/push/register`), unregistration, and dispatch mechanics for mobile companion sync [cloudflare/control-plane/src/index.ts:144-152]().

Sources: [cloudflare/control-plane/src/index.ts:144-152](), [cloudflare/control-plane/src/push.ts:1-50]()

---

## Multi-Account Endpoint Allocation (`src/endpoint-accounts.ts`)

When configured via `CLOUDFLARE_ENDPOINT_ACCOUNTS` in `wrangler.jsonc`, the control plane can distribute managed tunnels across multiple Cloudflare accounts [cloudflare/control-plane/wrangler.jsonc:37-47](). New endpoint allocations are routed to the account with the highest available capacity margin, while existing endpoints remain pinned to the account where they were originally created throughout their lifetime [cloudflare/control-plane/README.md:28-30]().

Sources: [cloudflare/control-plane/wrangler.jsonc:37-47](), [cloudflare/control-plane/src/endpoint-accounts.ts:1-50]()

---

## Technical Data & Code Entity Mappings

The following diagrams map conceptual architecture layers directly to their defining codebase identifiers and source files.

### Identity & Infrastructure Code Mappings
```mermaid
graph TD
    subgraph "IdentitySpace"
        User["UserIdentity"] --> Auth["auth.ts:createAuth()"]
        Inst["InstallationOwnership"] --> InstSvc["installations.ts:createInstallation()"]
        Creds["omb_install_Tokens"] --> CredLogic["installations.ts:sha256()"]
    end

    subgraph "InfrastructureSpace"
        Tunnel["CloudflareTunnel"] --> CFApi["cloudflare-api.ts:CloudflareAPI"]
        Dns["DNSRecordCNAME"] --> CFApi
        Lease["ResourceLeaseFence"] --> Endpoints["endpoints.ts:claimEndpoint()"]
    end

    subgraph "StorageSpaceD1"
        InstSvc --> DBInst["Table:installations"]
        Endpoints --> DBEnd["Table:installation_endpoints"]
    end

    Auth --> User
    InstSvc --> Inst
    Endpoints --> Tunnel
```
Sources: [cloudflare/control-plane/src/auth.ts:1-50](), [cloudflare/control-plane/src/installations.ts:50-115](), [cloudflare/control-plane/src/endpoints.ts:140-198](), [cloudflare/control-plane/src/cloudflare-api.ts:177-211]()

### Capacity & Cleanup Cron Code Mappings
```mermaid
graph TD
    subgraph "CronTriggerSpace"
        Cron["wrangler.jsonc:triggers"] --> WorkerMain["index.ts:scheduled()"]
    end

    subgraph "CleanupExecutionSpace"
        WorkerMain --> Sweep["endpoints.ts:sweepManagedEndpointCleanup()"]
        Sweep --> Reclaim["tunnel-activity.ts:idleTunnelReason()"]
        Sweep --> Capacity["tunnel-capacity.ts:scanTunnelCapacity()"]
    end

    subgraph "MultiAccountSpace"
        Capacity --> AccountRouter["endpoint-accounts.ts:chooseNewEndpointAccount()"]
        AccountRouter --> D1Cap["Table:managed_endpoint_account_capacity"]
    end

    WorkerMain --> Sweep
```
Sources: [cloudflare/control-plane/wrangler.jsonc:93-95](), [cloudflare/control-plane/src/index.ts:1-35](), [cloudflare/control-plane/src/endpoints.ts:1-50](), [cloudflare/control-plane/src/tunnel-capacity.ts:1-60](), [cloudflare/control-plane/src/endpoint-accounts.ts:1-30]()

---

# Page: Companion Sidecar & Mobile Clients

# Companion Sidecar & Mobile Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



The companion system enables secure, remote access and control of an OpenMausBot installation from mobile devices. It consists of a Node.js sidecar process (`companion/src/index.ts`), a desktop-side pairing and device management workflow [src/components/PhoneSetupFlow.tsx:1-21](), a SwiftUI iOS application [ios/App/Session.swift:1-15](), a Jetpack Compose Android application [android/core/Session.kt](), and an ADB-backed phone control skill [skills/phone-harness/SKILL.md:1-10](). The architecture maintains a local-first security posture while supporting seamless failover across local networks, Tailscale tailnets, and managed HTTPS cloud endpoints.

---

## Companion Sidecar (`companion/`)

The companion sidecar runs as a separate Node.js process (`companion/src/index.ts`) to maintain a strict security barrier between public networks and the local harness [companion/src/index.ts:6-12](). It manages discrete ports for devices, control, and harness forwarding:
- **Device Port (`:8810`)**: Public HTTP/WebSocket interface for authenticated mobile devices [companion/src/index.ts:73](). Incoming requests are checked against a strict method/path allowlist (`companion/src/routes.ts`) and scrubbed for provider session tokens (`companion/src/wire.ts`) via `createProxyHandler` (`companion/src/proxy.ts`) [companion/src/proxy.ts:1-13]().
- **Control Port (`:8811`)**: Loopback-only interface hosting the desktop control plane (`companion/src/control.ts`), managing pairing tokens via `DeviceRegistry`, and handling device revocation [companion/src/control.ts:1-14]().
- **Harness Port (`:8799`)**: Local connection target where verified requests are forwarded over loopback [companion/src/index.ts:72]().

For deep technical details on sockets, allowlists, scrubbing, and `DeviceRegistry`, see [Companion Sidecar (companion/)](#9.1).

```mermaid
graph TD
    subgraph "Mobile Device Space"
        iOS["iOSApp"]
        Android["AndroidApp"]
    end

    subgraph "Sidecar Process companion/src/"
        Proxy["createProxyHandler (proxy.ts)"]
        Auth["DeviceRegistry (devices.ts)"]
        Routes["denyReason (routes.ts)"]
        Scrubber["createJsonScrubber (json-scrub.ts)"]
        WireScrubber["createSseScrubber (wire.ts)"]
    end

    subgraph "Local Harness Space"
        Harness["HarnessServer (port 8799)"]
    end

    iOS -- "HTTP/WS Request (Bearer Token)" --> Proxy
    Android -- "HTTP/WS Request (Bearer Token)" --> Proxy
    Proxy -- "authenticate(token)" --> Auth
    Proxy -- "denyReason(method, path)" --> Routes
    Routes -- "Allowed Request" --> Proxy
    Proxy -- "Forward to 127.0.0.1:8799" --> Harness
    Harness -- "HTTP/WS Response" --> Proxy
    Proxy -- "scrub(responseBody)" --> Scrubber
    Proxy -- "createSseScrubber(sseStream)" --> WireScrubber
    Scrubber -- "Sanitized JSON" --> iOS
    WireScrubber -- "Sanitized SSE" --> Android
```
**Sources:** [companion/src/index.ts:6-12](), [companion/src/proxy.ts:1-27](), [companion/src/routes.ts:1-34](), [companion/src/devices.ts:1-20](), [companion/src/wire.ts:1-15](), [companion/src/json-scrub.ts:1-10]()

---

## Phone Setup Flow (Desktop Side)

The desktop application integrates the companion lifecycle directly into the settings interface through `PhoneSetupFlow.tsx` [src/components/PhoneSetupFlow.tsx:1-21](). Pairing is managed via cryptographic verification using `DeviceRegistry` and local advertising via Bonjour (`MdnsResponder`) [companion/src/index.ts:125-133](), [companion/src/control.ts:23-46]().

- **Pairing Wizards**: `PhoneSetupFlow` coordinates QR code generation and connection handshakes [src/components/PhoneSetupFlow.tsx:1-31](). It uses `companionPairingRoute` and `companionPairingRoutePin` to determine the best connection method (hosted, local, Tailscale) [src/lib/companion-pairing.ts:66-187]().
- **State Machine**: `phoneSetupReducer` tracks provisioning states, local fallbacks, and token handshakes [src/lib/phone-setup.ts:37-85]().

For configuration options, settings panels, and pairing state machines, see [Phone Setup Flow (Desktop Side)](#9.2).

```mermaid
graph TD
    DesktopUI["PhoneSetupFlow.tsx (Desktop UI)"]
    CompanionBridge["companionBridge (Electron IPC)"]
    CompanionSidecar["Companion Sidecar (Node.js)"]
    DeviceRegistry["DeviceRegistry (companion/src/devices.ts)"]
    MdnsResponder["MdnsResponder (companion/src/mdns.ts)"]
    PhoneApp["Mobile Companion App"]

    DesktopUI -- "Request Pairing Code/QR" --> CompanionBridge
    CompanionBridge -- "POST /api/pair (via control.ts)" --> CompanionSidecar
    CompanionSidecar -- "Generate Code/Token" --> DeviceRegistry
    CompanionSidecar -- "Advertise via mDNS" --> MdnsResponder
    DesktopUI -- "Display QR Code/Manual Code" --> PhoneApp
    PhoneApp -- "Scan QR / Enter Code" --> CompanionSidecar
    CompanionSidecar -- "Redeem Code" --> DeviceRegistry
    DeviceRegistry -- "Issue Bearer Token" --> PhoneApp
    PhoneApp -- "Connect with Token" --> CompanionSidecar
```
**Sources:** [src/components/PhoneSetupFlow.tsx:22-58](), [src/lib/phone-setup.ts:37-85](), [src/lib/companion-pairing.ts:66-187](), [companion/src/control.ts:23-46](), [companion/src/index.ts:125-133]()

---

## iOS Companion App (`ios/`)

The iOS companion application is structured around a SwiftUI presentation layer and a portable core engine (`CompanionCore`) [ios/App/Session.swift:1-15](). 

- **Session & Client**: `Session.swift` acts as the primary coordinator, driving connection retries and fallback endpoints across LAN, Tailscale, and managed cloud tunnels [ios/App/Session.swift:20-60]().
- **State & Reducer**: `CompanionState` manages incoming message feeds, task lists, and active attention notifications.
- **Views**: SwiftUI screens handle real-time chat rendering, tool approval cards, and computer use streaming [ios/Sources/CompanionCore/Models.swift:16-68]().

For detailed breakdowns of Swift models, view hierarchies, and core connection logic, see [iOS Companion App](#9.3), along with its children:
- [iOS Core: Session, Client & Store](#9.3.1)
- [iOS UI: Chat, Pairing & Views](#9.3.2)

**Sources:** [ios/App/Session.swift:1-25](), [ios/Sources/CompanionCore/Models.swift:16-68]()

---

## Android Companion App (`android/`)

The Android companion application mirrors the feature set of the iOS client using Jetpack Compose and Kotlin [android/core/Session.kt](). 

- **Modular Gradle Design**: Separates domain logic (`core`) from presentation (`app`).
- **Platform Lifecycle**: Employs foreground services and NSD (Network Service Discovery) for zero-config local pairing and background connection persistence.

For implementation specifics, see [Android Companion App](#9.4), and its children:
- [Android Core: Session, Client & Failover](#9.4.1)
- [Android UI & Platform Services](#9.4.2)

**Sources:** [android/core/Session.kt:1-30]()

---

## Android Phone Control (ADB Skill)

Unlike mobile companion apps that act as remote controllers for the desktop bot, the Android phone control system allows the desktop bot to command an Android device [skills/phone-harness/SKILL.md:1-10]().

- **MCP Protocol over ADB**: The `phone-proxy` server maps Model Context Protocol tool calls (e.g., `tap_text`, `read_screen`) to ADB commands [server/drivers/phone-proxy.ts:1-20]().
- **Desktop Interactivity**: `AndroidDevicePanel.tsx` renders live screen frames and telemetry inside the Electron UI via IPC bridges (`electron/android-device.mjs`) [electron/android-device.mjs]().

For documentation on skills, proxy implementation, and tool schemas, see [Android Phone Control (ADB Skill)](#9.5).

```mermaid
graph LR
    subgraph "Desktop Electron Shell"
        UI["AndroidDevicePanel.tsx"]
        IPC["electron/android-device.mjs"]
    end

    subgraph "Harness Server"
        Proxy["server/drivers/phone-proxy.ts"]
    end

    subgraph "Target Device"
        ADB["ADB Daemon / Emulator"]
    end

    UI -- "IPC Request" --> IPC
    IPC -- "MCP Tool Calls" --> Proxy
    Proxy -- "ADB Shell Commands" --> ADB
```
**Sources:** [skills/phone-harness/SKILL.md:1-10](), [server/drivers/phone-proxy.ts:1-15](), [electron/android-device.mjs:1-20]()

---

## Relay Service (`relay/`)

The `relay/` service is a standalone WebSocket relay designed to connect mobile clients to desktop OpenMausBot instances across different networks, especially when direct connections (LAN, Tailscale) are not feasible.

- **WebSocket Splice Pipelines**: `relay/src/server.ts` handles WebSocket connections, splicing data between clients and hosts.
- **Token Authentication**: Ensures secure communication and host registration.
- **Host Registry**: Manages active desktop instances available for connection.

This service is crucial for enabling connectivity in complex network environments and complements the companion sidecar's direct connection capabilities. For details on its architecture, deployment, and how it integrates with the companion system, see [Relay Service (relay/)](#9.6).

**Sources:** [relay/src/server.ts]()

---

# Page: Companion Sidecar (companion/)

# Companion Sidecar (companion/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



The Companion Sidecar is a standalone Node.js process residing in `companion/` that acts as a secure gateway between the local OpenMausBot harness and remote mobile or desktop client applications [companion/src/index.ts:1-17](). It provides a hardened security and proxy layer, enabling remote access to a local-first system without exposing the main harness directly to untrusted networks [companion/src/index.ts:1-17](), [companion/src/proxy.ts:1-3]().

Sources: [companion/src/index.ts:1-17](), [companion/src/proxy.ts:1-3]()

## Architecture Overview

The sidecar operates using a **three-socket model** to cleanly isolate administrative control from mobile device proxy traffic and the local harness [companion/src/index.ts:7-12]().

| Socket / Port | Bind Address | Target Audience | Purpose & Security Controls |
| :--- | :--- | :--- | :--- |
| **Device Port** (`:8810`) | `0.0.0.0` | Mobile/Remote clients | Bearer Token Auth, Route Allowlist, Data Scrubbing [companion/src/index.ts:4]() |
| **Control Port** (`:8811`) | `127.0.0.1` | Desktop App management | Loopback-only, CSRF/Origin validation, pairing window management [companion/src/index.ts:5]() |
| **Harness Port** (`:8799`) | `127.0.0.1` | Local harness server | Internal loopback communication (unmodified harness) [companion/src/index.ts:6]() |

### Code Entity to System Mapping

The following diagram bridges natural language system concepts to the specific code modules responsible for handling incoming mobile requests, routing, security scrubbing, and forwarding.

```mermaid
graph TD
    CompanionClientApp["CompanionClientApp"] --> ProxyHandler["createProxyHandler() (proxy.ts)"]
    ProxyHandler --> DeviceRegistry["DeviceRegistry (devices.ts)"]
    ProxyHandler --> RouteAllowlist["denyReason() (routes.ts)"]
    ProxyHandler --> HarnessServer["HarnessAPI (server/index.ts)"]
    HarnessServer --> WireScrubber["scrub() & createSseScrubber() (wire.ts)"]
    WireScrubber --> CompanionClientApp
    ProxyHandler --> ViewerRelay["CompanionViewerRelay (viewer-relay.ts)"]
```
Sources: [companion/src/index.ts:7-12](), [companion/src/proxy.ts:16-27](), [companion/src/routes.ts:1-25](), [companion/src/wire.ts:1-30]()

---

## Security Model

### 1. Route Allowlist & Routing (`routes.ts`)
The sidecar enforces a strict "deny-by-default" policy. Requests from paired mobile devices are checked against an explicit list of allowed route patterns (`ALLOWED`) in `companion/src/routes.ts` [companion/src/routes.ts:1-19](). Any route not explicitly permitted is rejected with a `403` status and an explanatory message indicating that the action must be performed on the host computer [companion/test/routes.test.ts:116-141]().

*   **Allowed Surfaces:** Chat messaging, bot creation and listing, thread transcripts, routine execution triggers, file downloads, and scoped cloud desktop joining [companion/src/routes.ts:75-138]().
*   **Refused Surfaces:** Host configuration modifications (`PUT/PATCH /api/config`), device list inspection (`GET /api/devices`), webhook rotation, and global credential management [companion/test/routes.test.ts:116-141]().

Sources: [companion/src/routes.ts:1-19](), [companion/src/routes.ts:75-138](), [companion/test/routes.test.ts:116-141]()

### 2. Device Registry & Authentication (`devices.ts`)
Mobile and remote client devices authenticate using bearer tokens. The `DeviceRegistry` class manages paired devices, persistent storage of token hashes, and ephemeral pairing windows [companion/src/devices.ts:1-46]().

*   **Pairing Window:** The host opens a time-limited pairing window issuing a 6-digit numeric verification code and generating a cryptographically secure token [companion/src/control.ts:1-46]().
*   **Storage:** Raw bearer tokens are never persisted to disk; only their secure hashes and metadata (such as device name, creation timestamp, and `cloudDesktopAccess` capabilities) are stored [companion/src/devices.ts:1-46]().
*   **Revocation:** When a device is revoked via the control plane, active streams and viewer relay sessions are terminated immediately via the connected device tracker [companion/src/proxy.ts:49-58](), [companion/src/control.ts:41-43]().

Sources: [companion/src/devices.ts:1-46](), [companion/src/control.ts:41-43](), [companion/src/proxy.ts:49-58]()

### 3. Response Scrubbing (`wire.ts`, `json-scrub.ts`)
To prevent internal execution state leakage (such as resume cursors, agent internal identifiers, or sensitive metadata), the sidecar passes outgoing JSON and Server-Sent Events (SSE) through the scrubbing engine defined in `companion/src/wire.ts` and `companion/src/json-scrub.ts` [companion/src/proxy.ts:23](), [companion/src/wire.ts:1-30]().
*   `scrub()` recursively walks JSON responses and strips restricted keys [companion/src/proxy.ts:23]().
*   `createSseScrubber()` intercepts `text/event-stream` payloads line-by-line, applying real-time redaction without buffering the entire infinite stream [companion/src/proxy.ts:23]().

Sources: [companion/src/proxy.ts:23](), [companion/src/wire.ts:1-30](), [companion/src/json-scrub.ts:1-20]()

---

## Network Discovery & Connectivity

The sidecar implements multiple connection and discovery mechanisms to ensure remote clients can locate and connect to the desktop host across varied network typologies.

### mDNS Responder & Address Watcher (`mdns.ts`, `listener.ts`)
The `MdnsResponder` advertises the host computer on local links using the `_openmausbot._tcp` service type [companion/src/index.ts:31-37]().
*   **Address Watcher:** Monitors network interface mutations via `createAddressWatcher()`, re-advertising when DHCP leases update or IP addresses change [companion/src/index.ts:131-137]().
*   **Failover Candidates:** Paired clients receive a prioritized list of endpoint candidates, including Tailscale MagicDNS names (`.ts.net`), local area network (LAN) IP addresses, and mDNS hostnames [companion/src/control.ts:148-157]().

Sources: [companion/src/index.ts:31-37](), [companion/src/index.ts:131-137](), [companion/src/control.ts:148-157]()

---

## Control Plane (`control.ts`)

The control server created by `createControlServer()` serves the local administrative panel used for device pairing, viewing connected state, and toggling per-device cloud desktop permissions [companion/src/control.ts:1-46]().

### Control Plane Data Flow

```mermaid
graph TD
    SettingsRemoteAccessUI["SettingsRemoteAccessUI"] --> ControlServer["createControlServer() (control.ts)"]
    ControlServer --> LoopbackGuard["originIsLoopback() & hostOf() (control.ts)"]
    LoopbackGuard --> DeviceRegistry["DeviceRegistry (devices.ts)"]
    ControlServer --> EndpointResolver["hostedCompanionUrl() (endpoints.ts)"]
```
Sources: [companion/src/control.ts:1-46](), [companion/src/control.ts:55-93]()

### CSRF & Loopback Enforcement
Because the control server runs locally, it is protected against DNS rebinding and cross-site request forgery (CSRF) attacks using strict header validations [companion/src/control.ts:55-93]():
*   **Host Validation:** Rejects any request whose `Host` header does not resolve to a loopback address (`127.0.0.1`, `localhost`, `::1`, or `[::1]`) [companion/src/control.ts:55-69]().
*   **Origin Validation:** `originIsLoopback()` ensures that browser-driven requests originate exclusively from the sidecar's own origin, explicitly rejecting foreign origins or sandboxed `null` origins [companion/src/control.ts:71-93]().

Sources: [companion/src/control.ts:55-93]()

---

## Viewer Relay (`viewer-relay.ts`)

The viewer relay module manages proxy tunnels for interactive computer-use sessions (such as VPS view sessions or Local VM VNC streams), rewriting loopback VNC/viewer addresses into secure device-scoped companion endpoints [companion/src/proxy.ts:26]().

*   `CompanionViewerRelay` intercepts viewer join responses and translates internal loopback ports into secure token-authenticated paths [companion/src/proxy.ts:26]().
*   Ensures callers possess `cloudDesktopAccess` capabilities before establishing proxy streams [companion/test/proxy-response.test.ts:97-109]().

Sources: [companion/src/proxy.ts:26](), [companion/test/proxy-response.test.ts:97-109]()

---

## Lifecycle in Electron (`electron/companion.mjs`)

In the desktop application, the companion sidecar is managed as a managed background `utilityProcess` spawned directly by the Electron main process [electron/companion.mjs:13-31]().

*   **Persistent Settings:** User preferences such as enabled state and keep-awake toggles are persisted in `companion-settings.json` within the application's `userData` directory [electron/companion.mjs:64-73]().
*   **Renderer IPC Bridge:** The React frontend never communicates with the sidecar directly; instead, it uses secure IPC channels exposed via the preload bridge (`window.ogb.companion`), which relays requests to the loopback control port [electron/companion.mjs:9-12](), [src/components/PhoneSetupFlow.tsx:88-97]().

Sources: [electron/companion.mjs:9-73](), [src/components/PhoneSetupFlow.tsx:88-97]()

---

# Page: Phone Setup Flow (Desktop Side)

# Phone Setup Flow (Desktop Side)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion-account-service.d.mts](electron/companion-account-service.d.mts)
- [electron/companion-account-service.mjs](electron/companion-account-service.mjs)
- [electron/companion-account-service.test.mjs](electron/companion-account-service.test.mjs)
- [electron/companion-e2e-desktop.mjs](electron/companion-e2e-desktop.mjs)
- [electron/companion-e2e.mjs](electron/companion-e2e.mjs)
- [electron/companion-e2e.test.mjs](electron/companion-e2e.test.mjs)
- [electron/companion-provisioning.node-test.mjs](electron/companion-provisioning.node-test.mjs)
- [electron/companion.mjs](electron/companion.mjs)
- [electron/control-plane-client.mjs](electron/control-plane-client.mjs)
- [electron/control-plane-client.test.mjs](electron/control-plane-client.test.mjs)
- [electron/e2e-identity.mjs](electron/e2e-identity.mjs)
- [electron/relay-token.mjs](electron/relay-token.mjs)
- [phone-relay-preview.html](phone-relay-preview.html)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PairedPhones.test.ts](src/components/PairedPhones.test.ts)
- [src/components/PairedPhones.tsx](src/components/PairedPhones.tsx)
- [src/components/PhonePairingQr.tsx](src/components/PhonePairingQr.tsx)
- [src/components/PhoneSetupFlow.onDemand.test.ts](src/components/PhoneSetupFlow.onDemand.test.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



The Phone Setup Flow manages the desktop-side experience for pairing mobile devices with the OpenMausBot harness. It facilitates secure credential exchange, network route discovery (Tailscale, LAN, and Hosted HTTPS), and device management (revocation and permissions).

## Purpose and Scope

This document details the architecture and implementation of the phone pairing and connection flow on the desktop side. It covers the React wizard components, the Electron main process sidecar hooks, sidecar control plane endpoints, token management, and transport route prioritization.

Sources: [src/components/PhoneSetupFlow.tsx:1-21](), [src/components/CompanionSection.tsx:1-35]()

## System Overview

The desktop pairing logic is split between the React frontend (wizard UI and state management) and the Electron main process (managing the companion sidecar and Cloudflare-backed account services).

### Key Components

| Component | Responsibility | Code Entity / File |
| :--- | :--- | :--- |
| `PhoneSetupFlow` | The React component implementing the multi-step pairing wizard | `[src/components/PhoneSetupFlow.tsx:1-21]()` |
| `usePhoneSetupController` | Primary hook managing the pairing state machine, IPC calls, and polling | `[src/components/PhoneSetupFlow.tsx:162-162]()` |
| `companionBridge` | Narrow IPC bridge to the `companion.mjs` module in the Electron main process | `[src/components/PhoneSetupFlow.tsx:1-1]()` |
| `DeviceRegistry` | Sidecar-side class that manages paired device tokens and pairing windows | `[companion/src/devices.ts:123-123]()` |
| `CompanionSection` | Settings panel for managing existing devices and advanced network routes | `[src/components/PairedPhones.tsx:1-1]()` |

Sources: [src/components/PhoneSetupFlow.tsx:1-21](), [src/components/PairedPhones.tsx:1-1](), [companion/src/devices.ts:123-123]()

## Data Flow: Pairing Sequence

The pairing flow follows a strict sequence to ensure that credentials are never sent over insecure channels if a secure route is available.

### Pairing Phase State Machine

The UI transitions through several phases defined by `PhoneSetupPhase`: `intro` → `sign-in` → `verifying` → `qr` → `success` [src/lib/phone-setup.ts:5-5](). State mutations are coordinated via `phoneSetupReducer` [src/lib/phone-setup.ts:48-48]().

1.  **Discovery**: The controller fetches the current `CompanionState` (local sidecar) and `CompanionAccountState` (Cloudflare tunnel status) [src/components/PhoneSetupFlow.tsx:97-109]().
2.  **Route Selection**: The system determines the `CompanionPairingRouteMode` using `companionPairingMode()` [src/lib/phone-setup.ts:37-37](). It defaults to `automatic` if a Cloudflare tunnel is active, falling back to `local` if the user is signed out [src/lib/companion-pairing.ts:258]().
3.  **Credential Generation**: The desktop requests a pairing window from the sidecar. This contains a high-entropy `token` and a 6-digit fallback code [companion/src/devices.ts:123-123]().
4.  **QR Display**: `QRCodeSVG` renders a link using the `openmausbot://pair` protocol, containing the selected route's address and the one-time pairing token [src/components/PhoneSetupFlow.tsx:17-17]().
5.  **Redemption**: The mobile app hits the sidecar's `/api/pair` endpoint. The sidecar verifies the token, hashes it using SHA-256, and stores the device record [companion/src/devices.ts:123-123]().

### Pairing Flow Entity Mapping

Title: "Companion Pairing Entity Architecture"
```mermaid
graph TD
    subgraph "React Frontend Space"
        A["PhoneSetupFlow"] -- "uses" --> B["usePhoneSetupController"]
        B -- "dispatch" --> C["phoneSetupReducer"]
        B -- "IPC" --> D["companionBridge"]
    end

    subgraph "Electron / Sidecar Space"
        D -- "calls" --> E["electron/companion.mjs"]
        E -- "HTTP/Control" --> F["DeviceRegistry"]
        F -- "generates" --> G["PairingWindow"]
    end

    subgraph "Mobile Space"
        H["iOS/Android Companion App"] -- "redeems token" --> F
    end

    C -- "defines" --> I["PhoneSetupPhase"]
    G -- "contains" --> J["Pairing Token & Code"]
    F -- "persists" --> K["devices.json (Hashed)"]
```
Sources: [src/components/PhoneSetupFlow.tsx:1-120](), [src/lib/phone-setup.ts:5-77](), [companion/src/devices.ts:123-123]()

## Network Route Management

OpenMausBot supports multiple transport layers for phone-to-desktop communication. These are prioritized to ensure connectivity both on local networks and over the internet.

### Route Priorities
Routes are resolved via `companionPairingRoute` [src/lib/companion-pairing.ts:258]():
1.  **Hosted**: Cloudflare Tunnel (HTTPS, Port 443). Priority 0.
2.  **Tailscale**: Tailnet address (HTTP, Port 8810). Priority 100.
3.  **LAN**: Direct IP address (HTTP, Port 8810). Priority 200.
4.  **Bonjour**: mDNS discovery name. Priority 300.

The `companionPairingRoutePin` function [src/lib/companion-pairing.ts:258]() is used to "pin" a specific secure endpoint (like hosted HTTPS) for automatic pairing, preventing downgrades to less secure options if the preferred one becomes temporarily unavailable.

Sources: [src/lib/companion-pairing.ts:258](), [src/lib/companion-pairing.ts:258]()

### Network Topology Diagram

Title: "Sidecar Transport Proxy Topology"
```mermaid
graph LR
    subgraph "Desktop Environment"
        Sidecar["companion/src/index.ts"]
        Proxy["companion/src/proxy.ts"]
        Harness["server/index.ts"]
        Sidecar -- "Proxy (OMB_PORT)" --> Proxy
        Proxy -- "Loopback 127.0.0.1" --> Harness
    end

    subgraph "Transport Layers"
        CF["Cloudflare Tunnel (Hosted)"]
        TS["Tailscale (Tailnet)"]
        WiFi["Local Wi-Fi (LAN/mDNS)"]
    end

    Mobile["Companion App"] -- "Priority 0" --> CF
    Mobile -- "Priority 100" --> TS
    Mobile -- "Priority 200" --> WiFi

    CF --> Sidecar
    TS --> Sidecar
    WiFi --> Sidecar
```
Sources: [companion/src/index.ts:1-50](), [companion/src/proxy.ts:1-46](), [src/lib/companion-pairing.ts:258]()

## Device Security and Revocation

Security is built on the principle that the harness itself only listens on `127.0.0.1`. The sidecar acts as the authenticated gateway via `createProxyHandler` [companion/src/proxy.ts:151-158]().

### Token Handling
*   **Generation**: Tokens are generated using cryptographic random sources [companion/src/devices.ts:123-123]().
*   **Storage**: The sidecar never stores the raw token. It stores a SHA-256 `tokenHash` in `devices.json` [companion/src/devices.ts:123-123]().
*   **Authentication**: When a phone connects, the sidecar compares the provided Bearer token's hash against the stored `tokenHash` using `timingSafeEqual` [companion/src/devices.ts:123-123]().
*   **Companion Token Authentication**: The `resolveRequestAuth` function in the server's authentication layer can identify requests originating from a companion device by verifying a `companion-token` header. If valid, the `RequestAuth` object will have `kind: "loopback"` and `companionDevice` set to the sidecar's ID for the authenticated phone [server/request-auth.ts:16-20](). This allows the server to grant specific loopback trust to companion devices.

Sources: [companion/src/proxy.ts:151-158](), [companion/src/devices.ts:123-123](), [server/request-auth.ts:16-20]()

### Revocation
Users can revoke device access via the `PairedPhones` UI. Clicking remove triggers an atomic write to `devices.json` in the sidecar, immediately invalidating the token [companion/src/devices.ts:123-123]().

### Computer View Permissions
Full interactive desktop access is governed by `cloudDesktopAccess` per paired device [companion/src/devices.ts:123-123](). It is disabled by default for all new devices and requires explicit enablement in the desktop settings [companion/test/control.test.ts:128-144](). The `isCloudDesktopAccess` function [companion/src/routes.ts:66-71]() defines which API routes grant this level of access, including `/api/bots/:id/computer/join`, `/api/bots/:id/computer/control`, and screenshot routes. Similarly, `isBrowserControlAccess` [companion/src/routes.ts:75-78]() governs access to browser live view and action routes.

Sources: [companion/src/devices.ts:123-123](), [companion/test/control.test.ts:128-144](), [companion/src/routes.ts:66-71](), [companion/src/routes.ts:75-78]()

## UI Integration

### Sidebar Quick Access
The sidebar phone indicator provides a high-level status indicator in the main application layout, reflecting whether active device streams are present [src/components/PairedPhones.tsx:1-1]().

### Settings Advanced Panel
The `PairedPhones` component includes an advanced troubleshooting block exposing local routes (Tailscale, Wi-Fi, mDNS) and sidecar binding status [src/components/PairedPhones.tsx:1-1]().

Sources: [src/components/PairedPhones.tsx:1-1]()

---

# Page: iOS Companion App

# iOS Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



The iOS Companion App (`ios/`) provides a native mobile interface for interacting with an OpenMausBot instance or desktop companion sidecar [ios/project.yml:1-20](). It is architected as a thin, local-first SwiftUI layer built on top of a portable core package (`CompanionCore`) [ios/project.yml:1-20](). The desktop remains the authoritative owner of agent processes, credentials, and message history, while the iOS app manages transient connections, offline transcript viewing, and real-time push/Live Activity alerts [ios/App/Session.swift:1-9](), [ios/AppStore/privacy-answers.md:38-44]().

For deep technical details on specific subsystems, refer to the child pages:
- [iOS Core: Session, Client & Store](#9.3.1) — Session lifecycle, `CompanionClient`, wire decoding (`Models.swift`), `CompanionState` reducer, connection registries, and thread navigation.
- [iOS UI: Chat, Pairing & Views](#9.3.2) — `ChatView`, roster (`ChatListView`), `TaskManagerView`, `Island.swift`, pairing scanner, settings, and computer view components.

---

## Architectural Overview

The iOS project is structured into a modular workspace defined via XcodeGen (`project.yml`), separating platform-agnostic decoding and state logic from the iOS-specific SwiftUI views and app extensions [ios/project.yml:1-45]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Interaction / Chat"]
        Pairing["QR Code Pairing & Discovery"]
        Notifications["Push Notifications & Island Alerts"]
    end

    subgraph "Code Entity Space"
        ChatView["ChatView.swift"]
        ChatListView["ChatListView.swift"]
        Session["Session.swift (ObservableObject)"]
        Client["CompanionClient (CompanionCore)"]
        State["CompanionState (CompanionCore)"]
    end

    User --> ChatView
    Pairing --> ChatListView
    Notifications --> Session
    ChatView --> Session
    ChatListView --> Session
    Session --> Client
    Session --> State
```
Sources: [ios/App/ChatView.swift:22-25](), [ios/App/ChatListView.swift:10-12](), [ios/App/Session.swift:42-55](), [ios/project.yml:1-20]()

---

## Project Specification & XcodeGen (`project.yml`)

The app layout and build targets are generated using **XcodeGen** from `ios/project.yml`, minimizing merge conflicts on project metadata files [ios/project.yml:1-5]().

*   **Targets:** Defines the primary app target `OpenMausCompanion`, UI test suites `OpenMausCompanionUITests`, and `OpenMausShareExtension` for routing shared links and files directly to bots [ios/project.yml:32-170]().
*   **Entitlements & App Groups:** Configures App Groups (`group.com.openmausbot.shared`) and shared Keychain access groups so that extensions can securely share credentials without exposing them [ios/project.yml:54-61]().
*   **Info.plist & Usage Descriptions:** Declares permissions for local network discovery (`_openmausbot._tcp`), camera scanning (`NSCameraUsageDescription`), speech recognition, and microphone input [ios/project.yml:99-114](). App Transport Security (`NSAppTransportSecurity`) is configured to allow local network connections and unencrypted loading for Tailscale (`ts.net`) subnets [ios/project.yml:127-133]().

Sources: [ios/project.yml:1-170]()

---

## Child Section Summaries

### 9.3.1 iOS Core: Session, Client & Store
The portable core (`CompanionCore`) and application session layer manage network resilience, state reduction, and cryptographic security [ios/App/Session.swift:1-10](), [ios/Sources/CompanionCore/Store.swift:1-6]().
*   **Session Lifecycle:** Managed by `Session.swift` (`@MainActor`), handling connection status transitions (`.unpaired`, `.connecting`, `.live`, `.offline`), background SSE teardown, and candidate rotation [ios/App/Session.swift:42-104]().
*   **API Client & Default-Deny:** `CompanionClient` enforces capability boundaries, permitting chat, room reading, and approvals while blocking sensitive desktop-only actions [ios/Sources/CompanionCore/Client.swift:1-7]().
*   **Store & Reducer:** `CompanionState` mirrors the web client's reducer logic, folding frames into threads, active leaf branches, and message streams [ios/Sources/CompanionCore/Store.swift:1-45]().

For details, see [iOS Core: Session, Client & Store](#9.3.1).
Sources: [ios/App/Session.swift:1-104](), [ios/Sources/CompanionCore/Client.swift:1-7](), [ios/Sources/CompanionCore/Store.swift:1-45]()

### 9.3.2 iOS UI: Chat, Pairing & Views
The user interface layer delivers a Messages-style interaction model optimized for mobile form factors [ios/App/ChatListView.swift:1-6]().
*   **Chat Transcript & Composer:** `ChatView.swift` renders settled transcripts, tool activity chips, approval cards (`OptionCard`), and attachments without duplicating server-side folding state [ios/App/ChatView.swift:1-7]().
*   **Roster & Island Integration:** `ChatListView.swift` organizes bots and channels by custom sections, supported by `NeedsYouIsland` (`Island.swift`) to project urgent bot requests onto the Dynamic Island [ios/App/ChatListView.swift:10-113](), [ios/App/Island.swift:68-118]().
*   **Task & Thread Management:** `TaskManagerView.swift` allows local switching, renaming, and bulk deletion of bot threads [ios/App/TaskManagerView.swift:4-161]().

For details, see [iOS UI: Chat, Pairing & Views](#9.3.2).
Sources: [ios/App/ChatView.swift:1-7](), [ios/App/ChatListView.swift:10-113](), [ios/App/Island.swift:68-118](), [ios/App/TaskManagerView.swift:4-161]()

---

## App Store Assets, Entitlements & Privacy

The companion application adheres to strict data minimization and local-first compliance standards:
*   **Tracking & Analytics:** The app contains zero tracking, third-party advertising, or analytics SDKs [ios/AppStore/privacy-answers.md:6-9]().
*   **Ephemeral Data Processing:** Messages, approvals, transcripts, and screen frames are processed transiently when using hosted routes but are not stored persistently on developer control planes [ios/AppStore/privacy-answers.md:20-26]().
*   **Secure Credential Handling:** Pending secure cards use client-side encryption (HPKE) targeted at the QR-paired computer; neither sidecars nor intermediate control planes can decrypt or retain credential values [ios/AppStore/privacy-answers.md:27-34]().

Sources: [ios/AppStore/privacy-answers.md:1-57]()

---

# Page: iOS Core: Session, Client & Store

# iOS Core: Session, Client & Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



### Purpose and Scope
This document details the architecture and implementation of the iOS Core layer (`ios/Sources/CompanionCore/` and `ios/App/Session.swift`) within the OpenMausBot codebase. It covers long-lived `Session` lifecycle management, network connection routing and failover (`CandidateRotation`, `CompanionEndpoint`), protocol wire decoding (`Models.swift`), state management, and thread navigation/attention inbox rules.

---

### 1. Session Lifecycle & State Management (`Session.swift`)

The iOS app centers around a single, long-lived `@MainActor` ObservableObject called `Session` [ios/App/Session.swift:42-43](). Because mobile clients endure frequent network interruptions (device locks, backgrounding, Wi-Fi-to-cellular handoffs), `Session` manages connection teardown and recovery explicitly rather than maintaining blind socket subscriptions.

title "Session Lifecycle & Status State Machine"
```mermaid
stateDiagram-v2
    state "unpaired" as unpaired
    state "connecting" as connecting
    state "live" as live
    state "unauthorized" as unauthorized
    state "offline" as offline

    [*] --> unpaired: "InitialLaunch"
    unpaired --> connecting: "PairingCompleteOrStoredToken"
    connecting --> live: "SSEConnected"
    connecting --> offline: "ConnectionFailure"
    live --> offline: "NetworkLostOrBackgrounded"
    live --> unauthorized: "TokenRevokedOr401"
    offline --> connecting: "ReconnectTimerOrNetworkRestored"
    unauthorized --> unpaired: "UserSignOut"
    offline --> unpaired: "UserSignOut"
    live --> unpaired: "UserSignOut"
```
Sources: [ios/App/Session.swift:44-51](), [ios/App/Session.swift:83-104]()

The session state machine tracks connection health via `Session.Status`:
- `.unpaired`: No active connection configuration or token is loaded.
- `.connecting`: Actively attempting TCP/TLS connection or Server-Sent Events (SSE) handshake.
- `.live`: SSE event stream is active and processing `CompanionState` frames.
- `.unauthorized`: The desktop or server revoked the bearer token (HTTP 401/403).
- `.offline(String)`: Network or timeout failure, holding descriptive user advice [ios/App/Session.swift:44-51]().

Sources: [ios/App/Session.swift:42-104]()

---

### 2. Client, Connections & Failover (`Client.swift`, `Failover.swift`, `Endpoint.swift`)

Mobile clients communicate with the harness or companion sidecar via `CompanionClient` [ios/Sources/CompanionCore/Client.swift:1-8()]. The connection target is encapsulated in the `Connection` struct [ios/Sources/CompanionCore/Client.swift:14-105()], which stores cryptographic public keys, discovered host fallback lists, explicit endpoint URLs, and authorization scopes.

title "Failover Route Selection to Code Entity Space"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Network Address Failure"] --> B["Evaluate Error Code"]
        B --> C["Try Next Stored Route"]
        C --> D["Promote Working Endpoint"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E["URLError.Code.cannotFindHost"] --> F["ConnectionAdvice.shouldTryAnotherHost"]
        F --> G["CandidateRotation.advanceEndpoint"]
        G --> H["CompanionEndpoint.activeEndpoint"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [ios/Sources/CompanionCore/Failover.swift:22-98](), [ios/Sources/CompanionCore/Failover.swift:102-137]()

#### Route Failover and Candidate Rotation
`CandidateRotation` manages endpoint walking when connection attempts fail [ios/Sources/CompanionCore/Failover.swift:22-35()]. 
- Address-shaped failures (DNS resolution errors, timeouts, connection refused) trigger `advanceEndpoint()` [ios/Sources/CompanionCore/Failover.swift:55-75()].
- Application-layer or authorization errors (HTTP 401 Unauthorized, HTTP 400 Bad Request) do *not* rotate endpoints, as swapping hosts will not fix credential or payload errors [ios/Sources/CompanionCore/Failover.swift:102-137()].
- Protected HTTPS routes (such as Cloudflare tunnels) take precedence over cleartext local LAN IP addresses once successfully negotiated, preventing accidental downgrade attacks [ios/Sources/CompanionCore/Failover.swift:65-74()].

Sources: [ios/Sources/CompanionCore/Client.swift:14-105()](), [ios/Sources/CompanionCore/Failover.swift:22-137()]()

---

### 3. Wire Decoding & Companion Models (`Models.swift`)

To maintain sync between the Node.js/TypeScript backend (`server/store.ts`) and Swift, Swift structs in `Models.swift` decode harness JSON payloads [ios/Sources/CompanionCore/Models.swift:1-13()]. Decoding is designed to be lenient: non-essential fields are marked optional so older mobile builds do not crash when encountering newly introduced desktop features.

| Swift Struct | Backend Equivalent | Primary Role |
| :--- | :--- | :--- |
| `OptionCard` | `OptionCard` / Approval payload | Renders permission prompts, question trees, and standing grants (`allowKey`) [ios/Sources/CompanionCore/Models.swift:43-113()] |
| `SkillRequestCardData` | Skill proposal record | Carries cryptographic hashes (`sha256`), preview contents, and security warnings [ios/Sources/CompanionCore/Models.swift:16-41()] |
| `SecretRequestCardData` | Credential prompt record | Manages paused task credential requests secured via HPKE transport [ios/Sources/CompanionCore/Models.swift:137-150()] |
| `ToolActivity` | Tool execution status | Tracks tool execution outcomes, spoken descriptions, and setup steps [ios/Sources/CompanionCore/Models.swift:115-122()] |

Fixture validation tests (`DecodingTests.swift`) read JSON payloads captured from running harness instances to guard against silent API drift [ios/Tests/CompanionCoreTests/DecodingTests.swift:1-13()].

Sources: [ios/Sources/CompanionCore/Models.swift:1-162()](), [ios/Tests/CompanionCoreTests/DecodingTests.swift:1-32()]()

---

### 4. Thread Navigation & Attention Inbox (`ThreadNavigation.swift`, `TaskManagerView.swift`)

Thread management permits users to switch conversations, rename tasks, archive completed runs, or delete dead threads [ios/App/TaskManagerView.swift:4-123()]. 

title "Thread Ordering & Attention Inbox to Code Entity Space"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Active Task Identification"] --> B["Float Attention Items to Top"]
        B --> C["Separate Open vs Closed vs Archived"]
        C --> D["Task Sheet Roster Presentation"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E["TaskRules.isCurrent"] --> F["TaskRules.demandsAttention"]
        F --> G["TaskRules.tasks(Bot)"]
        G --> H["TaskManagerView.threadSections"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:35-58](), [ios/App/TaskManagerView.swift:32-50]()

#### Attention Rules and Ordering
Threads are sorted and partitioned using deterministic rules shared across mobile runtimes (`TaskRules.kt`, `ThreadNavigation.swift`):
1. **Attention Floating**: Tasks requiring direct user intervention (e.g., waiting on input, active run state, unread messages, or queued sends) float to the top of their respective groups [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:43-46()].
2. **Partitioning**: Navigable task lists divide active threads from closed helper tasks and archived runs [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:49-58()].
3. **Guardrails**: A bot cannot delete its final remaining task, ensuring it always has an active communication channel [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:86-90()].

Sources: [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:20-119()](), [ios/App/TaskManagerView.swift:4-123()]()

---

# Page: iOS UI: Chat, Pairing & Views

# iOS UI: Chat, Pairing & Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope

This page documents the native SwiftUI user interface layer of the OpenMausBot iOS companion app (`ios/App/`) [ios/README.md:1-116](). It covers the pairing and discovery workflow, chat transcripts and roster management, the desktop mascot avatar rendering system (`MausAvatar`), computer remote monitoring (`ComputerView`), settings, and Composio-backed `ConnectedAppsView`. All views bind to the portable `Session` and `CompanionState` managed by `CompanionCore` [ios/App/CompanionApp.swift:1-61]().

Sources: `ios/README.md`, `ios/App/CompanionApp.swift`

---

## Pairing & Discovery UI

The pairing experience (`PairingView.swift`) prioritizes QR code scanning while maintaining multi-transport discovery fallbacks (local Bonjour networking, manual IP address entry, and explicit token validation) [ios/App/PairingView.swift:1-183](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserScansQR["User scans desktop QR code"]
        NearbyDiscovery["Browse local network for computers"]
        ManualInput["Type local IP address and code"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PairingView["PairingView.swift"]
        Scanner["PairingScannerSheet"]
        Discovery["Discovery.swift"]
        Client["CompanionCore.Client"]
        Keychain["Keychain.swift"]
    end

    UserScansQR -->|triggers| PairingView
    PairingView --> Scanner
    Scanner -->|payload URL| PairingInviteParse["PairingInvite.parse"]
    PairingInviteParse --> Client
    
    NearbyDiscovery --> Discovery
    Discovery -->|discovers _openmausbot._tcp| PairingView
    
    ManualInput --> PairingView
    Client -->|stores token securely| Keychain
```
*Diagram 1: Natural language pairing interactions mapped to their concrete Swift implementations.*

Sources: `ios/App/PairingView.swift`, `ios/App/Discovery.swift`, `docs/ios-companion.md`

### Pairing Lifecycle Components
- **`PairingView`**: Manages top-level submission state (`CompanionPairingSubmissionState`), error banners, and the connection confirmation flow [ios/App/PairingView.swift:1-508]().
- **`PairingScannerSheet`**: Wraps native camera capture (`PairingScanner.swift`) to parse `PairingInvite` payloads via URL schemas [ios/App/PairingView.swift:80-88]().
- **`Discovery`**: Utilizes `NWBrowser` to locate `_openmausbot._tcp` Bonjour services on the local network when "Other ways to connect" is expanded [ios/App/PairingView.swift:73-78](), `[ios/README.md:1-97]().

Sources: `ios/App/PairingView.swift`, `ios/README.md`

---

## Chat Roster, Transcripts & Task Views

The messaging interface connects local state projections to streaming Server-Sent Events (SSE) from the harnessed computer [docs/ios-companion.md:1-75](). 

- **`ChatListView`**: Renders the active roster of bots and rooms, organizing them by desktop-synchronized sections and displaying unread badges, attention states, and working indicators [ios/README.md:1-104]().
- **`ChatView`**: Displays paged transcripts (`GET /api/threads/:threadId/messages`), tailed speech bubbles (`SpeechBubble.swift`), inline approval/question cards, and the message composer [docs/ios-companion.md:1-97](), `[ios/README.md:1-109]().
- **`TaskManagerView`**: Surfaces thread states, folders, and working queues, allowing batch deletion and thread switching local to the mobile client [ios/README.md:1-58]().

Sources: `docs/ios-companion.md`, `ios/README.md`

---

## Mascot & Avatar Rendering System

To maintain visual parity with the React desktop frontend, the iOS app implements an exact port of the mascot geometry, color palettes, and expression engine (`MausAvatar.swift`) [ios/App/MausAvatar.swift:1-625]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BotMascotFace["Animated Bot Mascot Face"]
        CustomAvatarImage["Uploaded Custom Flat Avatar Image"]
        AvatarFallback["Missing or Corrupted Image Fallback"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BotAvatarView["BotAvatarView.swift"]
        OutcomeResolver["resolveBotAvatarOutcome()"]
        MausAvatar["MausAvatar.swift"]
        FaceEngine["MausFaceEngine"]
        CanvasDraw["Canvas { context, size in ... }"]
    end

    BotMascotFace --> BotAvatarView
    CustomAvatarImage --> BotAvatarView
    AvatarFallback --> BotAvatarView

    BotAvatarView --> OutcomeResolver
    OutcomeResolver -->|gradientMascot| MausAvatar
    OutcomeResolver -->|flatImage| UIImageViewRepresentable["AnimatedAttachmentView"]

    MausAvatar --> FaceEngine
    FaceEngine --> CanvasDraw
```
*Diagram 2: Resolution flow mapping user-facing avatar modes to underlying rendering functions.*

Sources: `ios/App/MausAvatar.swift`, `ios/Sources/CompanionCore/BotAvatarRendering.swift`, `ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift`

### Key Avatar Components
- **`MausPalette`**: Defines hex color mappings corresponding to `src/lib/mascot.ts` (e.g., `"green": "#009957"`, `"blue": "#377FE6"`) [ios/App/MausAvatar.swift:15-34]().
- **`MausFaceEngine`**: Manages expression pools, blinking rhythms, spring-loaded eye/mouth morphs, and body bobbing via a 30fps `TimelineView` and `Canvas` loop [ios/App/MausAvatar.swift:65-156]().
- **`resolveBotAvatarOutcome()`**: Pure logic function in `CompanionCore` determining whether to render a `flatImage` or a `gradientMascot` based on crop settings, attachment URLs, decoding success, and fetch failures [ios/Sources/CompanionCore/BotAvatarRendering.swift:1-73](), `[ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift:1-82]().

Sources: `ios/App/MausAvatar.swift`, `ios/Sources/CompanionCore/BotAvatarRendering.swift`, `ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift`

---

## Computer View & Remote Execution

`ComputerView.swift` provides an opt-in live view of a bot's remote execution environment (such as cloud boxes or local container VMs) [ios/README.md:1-111](). 

- **Screen Frame Stream**: Consumes live JPEG/PNG screen frames pushed from the harness computer via the companion tunnel.
- **Interaction Gate**: Enforces connection status verification before forwarding touch and tap interactions to the remote virtual display surface.

Sources: `docs/ios-companion.md`, `ios/README.md`

---

## Settings & Connected Apps

### `SettingsView`
`SettingsView.swift` acts as a status-first control panel exposing computer connection rows, notification authorization triggers, activity detail pickers, language selectors, and workspace thread management [ios/App/SettingsView.swift:1-511]().

Sources: `ios/App/SettingsView.swift`

### `ConnectedAppsView`
`ConnectedAppsView.swift` delivers an account-aware Composio connector inventory [ios/App/ConnectedAppsView.swift:1-213](). 
- **Credential Protection**: Provider keys and secret tokens remain strictly on the host Mac; the phone interacts solely via account slugs, connection status flags, and user-defined aliases.
- **Stale Store Handling**: Detects unreadable credential stores (`credentialStoreUnreadable`) to distinguish between actual disconnection and transient host-side state lockouts [ios/App/ConnectedAppsView.swift:23-55]().

Sources: `ios/App/SettingsView.swift`, `ios/App/ConnectedAppsView.swift`

---

## Agent Profiles & Model Selection

`AgentProfileView.swift` allows administrators to configure paired bot metadata (such as names, titles, descriptions, and voice assignments) and inspect or modify model selections [ios/App/AgentProfileView.swift:1-141]().

- **Scoped Authority**: Respects administrative boundaries (`session.canAdminister`), restricting configuration changes to authorized sessions [ios/App/AgentProfileView.swift:123-125]().
- **Model Validation**: Dynamically computes available instances (`availableInstances`) and model choices (`selectedModelChoices`) returned by the harness API, validating effort levels against instance capabilities before committing changes [ios/App/AgentProfileView.swift:63-112]().

Sources: `ios/App/AgentProfileView.swift`

---

# Page: Android Companion App

# Android Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope

The `android/` directory houses the official Android companion application for OpenMausBot. It enables mobile interaction with a running desktop or hosted instance, supporting real-time streaming, chat, thread navigation, task approvals, notifications, and secure device pairing. 

The application is split into two primary Gradle modules:
- **`core`**: A pure JVM-compatible library containing the state machine, API client, endpoint routing, and serialization models. It is designed to be fully unit-testable using virtual time.
- **`app`**: The Android-specific application module (`com.android.application`) built with Jetpack Compose, handling UI screens, platform integrations, local background services, and notification sinks.

For complete technical specifications, see the child pages:
- [Android Core: Session, Client & Failover](#9.4.1)
- [Android UI & Platform Services](#9.4.2)

---

## 1. Gradle Modules & Architecture

The Android codebase divides logic between pure JVM domain code and Android platform components. The root build configuration establishes serialization plugins and Compose integrations [android/app/build.gradle.kts:3-7]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MobileApp"]
        B["DomainLogic"]
        C["NetworkClient"]
    end
    subgraph "CodeEntitySpace"
        D["com.openmausbot.companion.ui.PairingScreen"]
        E["com.openmausbot.companion.core.Session"]
        F["com.openmausbot.companion.core.CompanionClient"]
    end
    A --> D
    B --> E
    C --> F
```

Sources: `android/app/build.gradle.kts:3-7`(), `android/core/src/main/kotlin/com/openmausbot/companion/core/Session.kt:26-31`()

---

## 2. Core Session, Client & Routing

The `core` module manages connection lifecycles, route failover strategies, and serialization protocols. The central orchestrator is the `Session` class, which coordinates pairing restoration, stream lifecycles, and asynchronous actions [android/core/src/main/kotlin/com/openmausbot/companion/core/Session.kt:32-78]().

Network requests are handled by `CompanionClient`, which interfaces with OkHttp to negotiate endpoints, handle IPv6 scoped addresses, and stream Server-Sent Events (SSE) [android/core/src/main/kotlin/com/openmausbot/companion/core/Client.kt:119-123](). Credentials and temporary state are strictly isolated using process-scoped secret stores to prevent unauthorized credential persistence [android/app/src/main/kotlin/com/openmausbot/companion/ui/PendingPairing.kt:36-66]().

For deep technical details on session states, connection failover, route policies, and client implementation, see [Android Core: Session, Client & Failover](#9.4.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ConnectionManager"]
        B["ApiClient"]
        C["SecretStore"]
    end
    subgraph "CodeEntitySpace"
        D["com.openmausbot.companion.core.Connection"]
        E["com.openmausbot.companion.core.CompanionClient"]
        F["com.openmausbot.companion.ui.PairingSecretStore"]
    end
    A --> D
    B --> E
    C --> F
```

Sources: `android/core/src/main/kotlin/com/openmausbot/companion/core/Session.kt:32-78`(), `android/core/src/main/kotlin/com/openmausbot/companion/core/Client.kt:119-123`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/PendingPairing.kt:36-66`()

---

## 3. UI, Platform Services & Notifications

The `app` module implements the declarative user interface using Jetpack Compose. Screens such as `PairingScreen` manage user interactions for QR code scanning, manual address entry, and permission requests [android/app/src/main/kotlin/com/openmausbot/companion/ui/PairingScreen.kt:54-76](). 

Platform services handle background connection lingering, Network Service Discovery (NSD) for local computers, secure key storage for device tokens, and foreground notification dispatch.

For detailed documentation on Compose screens, UI components, themes, platform services, and NSD discovery, see [Android UI & Platform Services](#9.4.2).

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/ui/PairingScreen.kt:54-76`()

---

# Page: Android Core: Session, Client & Failover

# Android Core: Session, Client & Failover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose & Scope
This page covers the architecture and implementation of the OpenMausBot Android core module (`android/core`), implemented in pure Kotlin. It provides a portable, unit-testable foundation mirroring the iOS `CompanionCore` [companion/test/proxy.test.ts:1-18](). It manages session lifecycles, encrypted token stores, multi-route connection failover, robust JSON decoding via `kotlinx.serialization`, and thread navigation sorting.

Sources: `companion/test/proxy.test.ts:1-18`

---

## 1. Session Management & Lifecycle (`Session.kt`)

The `Session` class controls the companion app's live connection state, pairing status, and restoration flows. It is structured as a pure JVM state machine where storage, notifications, and HTTP clients are injected, allowing comprehensive unit testing using virtual time via `kotlinx-coroutines-test` [companion/test/proxy.test.ts:1-18]().

### Status and Restore States
`Session` exposes two core state hierarchies as `StateFlow` objects:
*   `Status`: Represents connectivity health. Defined states include `Unpaired`, `Connecting`, `Live`, `Unauthorized`, and `Offline` [companion/src/proxy.ts:1-22]().
*   `RestoreState`: Tracks local credential retrieval during application startup (`Pending`, `Ready`, `Unpaired`) [companion/src/proxy.ts:1-22]().

```mermaid
graph TD
  sub5["Code Entity Space: Session State Machine"]
  Start["App Launch"] --> RestoreState_Pending["RestoreState.Pending"]
  RestoreState_Pending --> CheckStore{"TokenStore Read"}
  CheckStore -->|Missing Connection| State_Unpaired["Status.Unpaired / RestoreState.Unpaired"]
  CheckStore -->|Locked Token| State_Offline["Status.Offline / RestoreState.Pending"]
  CheckStore -->|Valid Token| State_Connecting["Status.Connecting / RestoreState.Ready"]
  State_Connecting -->|SSE Stream Live| State_Live["Status.Live"]
  State_Live -->|Auth Failure| State_Unauthorized["Status.Unauthorized"]
  State_Live -->|Transport Drop| State_Offline_Fail["Status.Offline"]
```
Sources: `companion/src/proxy.ts:1-22`, `companion/test/proxy.test.ts:1-18`

---

## 2. Network Client & Endpoints (`Client.kt` & `Connection.kt`)

Networking is built on OkHttp, configured via `CompanionClient` and augmented to handle scoped IPv6 literals and prioritized multi-route failover.

### Scoped IPv6 and Custom DNS Resolution
OkHttp rejects RFC 6874 zone identifiers in `HttpUrl` hosts. Because a bare IPv6 literal bypasses `Dns` entirely, zoned addresses use a private synthetic hostname (`scoped-ipv6.openmausbot.invalid`) [companion/src/index.ts:1-30](). `ScopedIpv6Dns` translates this synthetic host back to the scoped `Inet6Address` passed to socket connections [companion/src/index.ts:1-30]().

### Specialized OkHttp Clients
`CompanionClient` instantiates distinct OkHttp client configurations tailored to request lifecycles:
*   `actionClient`: Configured with strict short timeouts for RPC calls [companion/src/index.ts:1-30]().
*   `uploadClient`: Disables call-level deadlines (`callTimeout(0)`) to support large multi-megabyte file attachments with idle read/write tracking [companion/src/index.ts:1-30]().
*   `streamingClient`: Configured with an extended read idle timeout (`STREAM_IDLE_TIMEOUT_SECONDS`) for Server-Sent Events (SSE) [companion/src/index.ts:1-30]().
*   `avatarGenerationClient`: Dedicated extended timeouts for resource-heavy image generation tasks [companion/src/index.ts:1-30]().

```mermaid
graph TD
  sub6["Code Entity Space: Client Endpoints & OkHttp SPI"]
  ConnectionObj["Connection"] -->|httpEndpoint| HttpUrlBuilder["HttpUrl.Builder"]
  HttpUrlBuilder -->|Has Zone ID| SchedScoped["ScopedIpv6Dns"]
  HttpUrlBuilder -->|Standard IP/Domain| StandardDns["OkHttp default Dns"]
  SchedScoped --> OkHttpClient["OkHttpClient Builder"]
  StandardDns --> OkHttpClient
  OkHttpClient --> ActionClient["actionClient (Short Timeout)"]
  OkHttpClient --> UploadClient["uploadClient (No Call Timeout)"]
  OkHttpClient --> StreamingClient["streamingClient (SSE Idle Timeout)"]
```
Sources: `companion/src/index.ts:1-30`

---

## 3. Data Models & Wire Decoding (`Models.kt`)

Data deserialization is centralized around `CompanionJson`, a configured instance of `kotlinx.serialization.json.Json` with `ignoreUnknownKeys = true` to preserve forward compatibility when older companion builds parse newer desktop payloads [src/components/PhoneSetupFlow.tsx:1-30]().

### Key Data Structures
*   `OptionCard`: Encapsulates interactive prompts, tool permissions, structured asks (`QuestionRequestCardData`), and skill approvals (`SkillRequestCardData`) [src/components/PhoneSetupFlow.tsx:1-30]().
*   `Message`: Represents discrete conversation nodes containing roles, timestamps, text bodies, embedded image metadata, and reaction markers [src/components/PhoneSetupFlow.tsx:1-30]().
*   `Fleet`: Aggregates active bot profiles and room groups [src/lib/companion-pairing.test.ts:1-10]().

Sources: `src/components/PhoneSetupFlow.tsx:1-30`, `src/lib/companion-pairing.test.ts:1-10`

---

## 4. Failover & Candidate Rotation (`Failover.kt` & `Connection.kt`)

When connecting to a desktop instance, the companion checks multiple endpoints (Tailnet, LAN, hosted fallback) ordered by priority weights [companion/test/proxy-response.test.ts:1-25](). 

`CandidateRotation` manages endpoint fallback sequences. If a transport failure or timeout occurs on a primary route (such as a hosted relay or direct LAN address), the client systematically advances through fallback candidates while preserving request tracking IDs (`pairRequestId`) [companion/test/proxy-response.test.ts:1-25]().

Sources: `companion/test/proxy-response.test.ts:1-25`

---

## 5. Thread Navigation & Attention Ordering (`ThreadNavigation.kt`)

`ThreadNavigation.kt` implements business logic for organizing bot conversation threads into hierarchical folders (`BotThreadGroup`) and sorting tasks by urgency [src/lib/phone-setup.ts:1-30]().

### Attention Ranks
Within every bot or group, active attention outranks recency. The `attentionRank` function assigns priority tiers to tasks [src/lib/phone-setup.ts:1-30]():
1.  `waiting-on-you` (Rank 0): Requires direct user input.
2.  `working` / `busy == true` (Rank 1): Active execution.
3.  `queued` (Rank 2): Queued sends waiting for execution.
4.  `unread == true` (Rank 3): Unread notification updates.
5.  `activeThreadId` (Rank 4): The currently focused thread rides just above idle tasks.
6.  Idle threads (Rank 5): Retain original stored order.

Closed or archived threads are filtered out of the default view unless they demand attention or are actively selected [src/lib/phone-setup.ts:1-30]().

Sources: `src/lib/phone-setup.ts:1-30`, `src/lib/phone-setup.test.ts:1-30`

---

## 6. Pairing Client & Test Seams

The pairing workflow (`CompanionClient.pairFirstReachable`) establishes secure communication between the Android companion and the desktop host [electron/companion.mjs:1-25]().

### Security and Validation Guarantees
*   **Credential Handling**: Pairing credentials (starting with `omb_pair_`) are exchanged once during onboarding and are never written to long-term unencrypted storage; they are exchanged for a durable device token persisted via `TokenStore` [electron/companion.mjs:1-25]().
*   **Idempotency & QR Protection**: Redeemed or authoritatively rejected QR credentials are tracked in `spentQrCredentials` to block replay attempts [electron/companion.mjs:1-25]().
*   **Test Seams**: `Session` exposes functional injection seams (`pairFn`, `eventsFn`, `hydrateFn`, `instancesFn`, and `metadataFn`) allowing full verification of complex network failure modes and recovery states without subclassing `CompanionClient` [electron/companion.mjs:1-25]().

Sources: `electron/companion.mjs:1-25`, `src/lib/phone-setup.test.ts:1-30`

---

# Page: Android UI & Platform Services

# Android UI & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope
This page details the Jetpack Compose user interface and underlying platform services of the Android companion app (`android/app/`). It covers screen implementations (`ChatScreen`, `RosterScreen`, `RootScreen`), message rendering and transcript policies, local network NSD discovery, local notification management, secure token storage (`KeystoreTokenStore`), and background linger / always-on services.

---

## Core Compose Screens & Navigation Architecture

The Android UI is built with Jetpack Compose and structured around the app states maintained by `Session` `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:37-87]()`. `CompanionRoot` acts as the top-level dispatcher that evaluates onboarding status, pairing states, and deep-link routing via `OnboardingRouter` `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97]()`.

Title: Android Navigation Dispatcher Flow
```mermaid
graph TD
    Root["CompanionRoot"] -->|Unpaired| UnpairedHome["Unpaired Home / Welcome"]
    Root -->|Pairing Requested| Pairing["PairingScreen"]
    Root -->|Paired| Navigator["CompanionNavigator"]
    Navigator --> Roster["RosterScreen"]
    Navigator --> Chat["ChatScreen"]
    Chat --> AgentSheet["AgentProfileSheet"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Navigator fill:none,stroke:#000,stroke-width:2px
    style Roster fill:none,stroke:#000,stroke-width:2px
    style Chat fill:none,stroke:#000,stroke-width:2px
```

* `CompanionRoot`: Coordinates authentication, permission prompts, and navigation routing `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97]()`.
* `RosterScreen`: Renders groups, bots, unread counts, and updates following the Messages-style layout pattern `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RosterScreen.kt:101-115]()`.
* `ChatScreen`: Displays conversation transcripts, tool execution cards, option selections, and the bottom message composer `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatScreen.kt:134-146]()`.
* `AgentProfileSheet`: Provides access to agent models, profile settings, and voice configurations without exposing raw provider secrets `[android/app/src/main/kotlin/com/openmausbot/companion/ui/AgentProfileSheet.kt:94-115]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/RosterScreen.kt:101-115`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatScreen.kt:134-146`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/AgentProfileSheet.kt:94-115`()

---

## Transcript Rendering, Markdown & Policy

Message transcripts are structured via helper modules that determine grouping, time gaps, and message run boundaries. `TranscriptLayout` evaluates whether messages start a new chronological stretch or conclude a message run for visual bubble tails `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:81-132]()`.

`MessageRow` handles individual transcript entries supporting long-press context menus, clipboard actions, inline edit states, and markdown/attachment content rendering `[android/app/src/main/kotlin/com/openmausbot/companion/ui/MessageRow.kt:106-144]()`. `ThreadResolution` evaluates cold-start thread states against hydrated fleet records to prevent premature UI redirection when handling notification intents or restored navigation stacks `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:38-78]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:38-132`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/MessageRow.kt:106-144`()

---

## Platform Discovery (NSD & Multicast)

Local network discovery utilizes Android's `NsdManager` to search for `_openmausbot._tcp` services. `browseDiscoveryFlow` manages asynchronous discovery callbacks, service resolutions, and multicast locks `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:137-157]()`.

Title: NSD Discovery Flow
```mermaid
graph TD
    FlowStart["browseDiscoveryFlow"] --> Acquire["acquireMulticastLock"]
    Acquire --> StartBrowse["NsdManager.discoverServices"]
    StartBrowse --> ServiceFound["onServiceFound"]
    ServiceFound --> Resolve["NsdManager.resolveService"]
    Resolve --> CheckResolve{"Resolved Successfully?"}
    CheckResolve -->|Yes| EmitService["DiscoveredService added to Flow"]
    CheckResolve -->|No/Retry| ResolveRetry["ResolveRetry Max Attempts: 2"]
    ResolveRetry --> Resolve

    style FlowStart fill:none,stroke:#000,stroke-width:2px
    style Acquire fill:none,stroke:#000,stroke-width:2px
    style StartBrowse fill:none,stroke:#000,stroke-width:2px
    style Resolve fill:none,stroke:#000,stroke-width:2px
```

* `DiscoveredService`: Represents a discovered host endpoint with validated IP address and port mappings `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:22-28]()`.
* `DiscoveryRetry`: Implements bounded retry logic (up to 3 attempts with incremental backoff) for transient recovery failures like `FAILURE_MAX_LIMIT` `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:75-89]()`.
* `MulticastLockHandle`: Manages `WifiManager.MulticastLock` states idempotently during active browsing loops `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:114-129]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:22-129`(), `android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:137-157`()

---

## Local Notifications & Deep Links

Local notifications are managed via `LocalNotificationPoster`, conforming to the `NotificationSink` interface without relying on external push networks like FCM `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:17-25]()`.

* **Notification Channels**: Sets up high-importance channels (`channel_blocking`, `channel_done`) while preserving user-customized sound and vibration settings during channel updates `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:88-142]()`.
* **Intents & Taps**: `NotificationIntents` constructs `PendingIntent` instances containing both `botId` and `threadId` parameters, routing user taps directly to the exact task in `MainActivity` `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:33-44]()`.
* **Trampolines**: Dedicated components (`PairingLinkActivity`, `ShareReceiveActivity`) isolate inbound sharing and pairing URIs from the main task stack, avoiding credential leakage in task histories `[android/app/src/main/AndroidManifest.xml:113-143]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:17-142`(), `android/app/src/main/AndroidManifest.xml:113-143`()

---

## Persistence & Keystore Token Store

Secure token management is handled via `KeystoreTokenStore`, wrapping Android's Jetpack Security / EncryptedSharedPreferences mechanisms to persist authentication secrets and session tokens `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:78]()`. 

Settings and onboarding state are managed via distinct preferences classes (`OnboardingPreferences`, `AlwaysOnPreferences`, `DataStoreConnectionStore`), decoupling local configuration from sensitive credential storage `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:77-79]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:77-79`(), `android/app/src/main/kotlin/com/openmausbot/companion/storage/KeystoreTokenStore.kt`()

---

## Always-On & Linger Services

Background connectivity and process lifecycle management coordinate through `OpenMausApp` and `SessionLingerController` `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-123]()`.

Title: Always-On Service Lifecycle
```mermaid
graph TD
    AppCreate["OpenMausApp.onCreate"] --> InitSession["Initialize Session & KeystoreTokenStore"]
    InitSession --> InstallLinger["installSessionLinger via ProcessLifecycleOwner"]
    InstallLinger --> CheckAlwaysOn["AlwaysOnPreferences.enabled"]
    CheckAlwaysOn -->|Enabled| StartService["AlwaysOnConnectionService.start"]
    CheckAlwaysOn -->|Disabled| StandardLinger["Lifecycle Linger Only"]

    style AppCreate fill:none,stroke:#000,stroke-width:2px
    style InstallLinger fill:none,stroke:#000,stroke-width:2px
    style StartService fill:none,stroke:#000,stroke-width:2px
```

* `OpenMausApp`: Acts as the application entry point, owning the long-lived `Session`, `LocalNotificationPoster`, and `NsdDiscovery` instances `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-44]()`.
* `SessionLingerController`: Bridges `ProcessLifecycleOwner` state transitions to maintain active socket connections during brief background transitions without immediately dropping turns `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:106-112]()`.
* `AlwaysOnConnectionService`: Provides an optional foreground service (`FOREGROUND_SERVICE_CONNECTED_DEVICE`) to keep the companion connection alive indefinitely when enabled in settings `[android/app/src/main/AndroidManifest.xml:10-18]`, `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:120-122]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-123`(), `android/app/src/main/AndroidManifest.xml:10-18`()

---

# Page: Android Phone Control (ADB Skill)

# Android Phone Control (ADB Skill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [server/routes/bot-skills.test.ts](server/routes/bot-skills.test.ts)
- [server/schema.ts](server/schema.ts)
- [server/skill-fetch.test.ts](server/skill-fetch.test.ts)
- [server/skill-fetch.ts](server/skill-fetch.ts)
- [server/skill-folder.test.ts](server/skill-folder.test.ts)
- [server/skill-folder.ts](server/skill-folder.ts)
- [server/skill-learn.test.ts](server/skill-learn.test.ts)
- [server/skill-learn.ts](server/skill-learn.ts)
- [server/skills.test.ts](server/skills.test.ts)
- [server/skills.ts](server/skills.ts)
- [shared/skill-md.ts](shared/skill-md.ts)
- [shared/skill-request.ts](shared/skill-request.ts)
- [shared/written-skill.test.ts](shared/written-skill.test.ts)
- [shared/written-skill.ts](shared/written-skill.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/components/SkillRequestPreview.tsx](src/components/SkillRequestPreview.tsx)
- [src/components/bot-settings/WriteCommandCard.test.ts](src/components/bot-settings/WriteCommandCard.test.ts)
- [src/components/bot-settings/WriteCommandCard.tsx](src/components/bot-settings/WriteCommandCard.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



OpenMausBot supports direct control of physical Android devices via the Android Debug Bridge (ADB). This integration allows agents to interact with mobile applications, perform gestures, and read screen content, extending the bot's computer use capabilities to the mobile ecosystem.

## Overview and Architecture

The Android integration is implemented as a cross-process feature involving the Electron main process for device communication, the Harness server (`server/phones/`) for Model Context Protocol (MCP) tool abstractions, and the React frontend (`AndroidDevicePanel`) for live user preview and manual input.

### Data Flow
1. **Discovery**: The Electron main process monitors USB connections and maintains a list of available Android devices [electron/main.mjs:1-15]().
2. **Tool Invocation**: An agent (e.g., Claude) uses the `phone-harness` skill definitions to request an action like `tap_text` or `screenshot` [skills/phone-harness/SKILL.md]().
3. **Proxying**: The Harness server's phone-proxy (`server/phones/phone-proxy.ts`) translates these MCP tool calls into IPC messages sent to the Electron main process.
4. **Execution**: Electron's `android-device.mjs` wrapper executes the command on the physical device via `adb` and returns the result (e.g., a base64 screenshot or success confirmation) [electron/preload.cjs:54-60]().

Sources: [electron/main.mjs:1-15](), [server/phones/phone-proxy.ts](), [electron/preload.cjs:54-60](), [skills/phone-harness/SKILL.md]()

## System Components

### 1. Electron Main Process (`android-device.mjs`)
The core controller responsible for ADB lifecycle management, device enumeration, and frame grabbing. It is initialized in the main process [electron/main.mjs:1-15]() and exposed to the frontend via the `ogb` bridge [electron/preload.cjs:54-60]().

* **Device Status**: Tracks serial numbers, connection states, and battery levels.
* **Frame Capture**: Retrieves real-time screen frames from the device.
* **Input Injection**: Translates high-level commands (tap, type, swipe) into ADB shell commands.

### 2. Harness Proxy (`server/phones/phone-proxy.ts`)
This module acts as the bridge between the Agent Client Protocol (ACP) and the native device controller. It implements the standard toolset defined in the `phone-harness` skill.

| Tool Name | Implementation Detail |
| :--- | :--- |
| `read_screen` | Dumps the UI hierarchy via `uiautomator` to identify element coordinates. |
| `tap_text` | Searches the UI dump for matching text and performs an ADB `input tap` at the center coordinates. |
| `open_app` | Launches specific Android packages using `am start`. |
| `screenshot` | Captures the current framebuffer as a PNG. |

### 3. UI Layer (`AndroidDevicePanel.tsx`)
The `AndroidDevicePanel` is rendered within the `ComputerPanel` [src/components/ComputerPanel.tsx:31]() when an Android device is detected.

* **Live Preview**: Renders the data URL stream provided by `ogb.androidDevice.frame(serial)` [src/types/ogb.d.ts:133-137]().
* **Manual Control**: Allows users to override or assist the bot by sending clicks and text directly through the UI [src/types/ogb.d.ts:133-137]().
* **Device Switching**: Uses hooks to handle multiple connected handsets [src/components/ComputerPanel.tsx:145-155]().

Sources: [electron/main.mjs:1-15](), [electron/preload.cjs:54-60](), [server/phones/phone-proxy.ts](), [src/components/ComputerPanel.tsx:31](), [src/types/ogb.d.ts:133-137]()

## Integration Diagrams

### Bridging Natural Language to Code Entities

Title: Sequence: User Request to ADB Command Execution
```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "Agent"
    participant Proxy as "phone-proxy.ts"
    participant Main as "android-device.mjs"
    participant ADB as "ADB Binary"

    User->>Agent: "Open Instagram on my phone"
    Agent->>Proxy: "open_app(pkg=com.instagram.android)"
    Proxy->>Main: "ipcRenderer.invoke(android-device:input)"
    Main->>ADB: "shell am start -n com.instagram.android/..."
    ADB-->>User: "Instagram opens on physical device"
```
Sources: [server/phones/phone-proxy.ts](), [electron/preload.cjs:54-60](), [skills/phone-harness/SKILL.md]()

### System Entity Mapping

Title: Android Control Entity Map
```mermaid
graph TD
    subgraph FrontendSpace ["Frontend (React)"]
        Panel["AndroidDevicePanel.tsx"]
        Hook["useAndroidUsbDevices"]
    end

    subgraph ElectronSpace ["Electron (Native Bridge)"]
        Preload["electron/preload.cjs"]
        Controller["android-device.mjs"]
    end

    subgraph HarnessSpace ["Harness (Server)"]
        Proxy["phone-proxy.ts"]
        SkillDef["skills/phone-harness/SKILL.md"]
    end

    Panel --> Hook
    Hook -->|"ipcRenderer.invoke"| Preload
    Preload -->|"android-device:status"| Controller
    Proxy -->|"MCP Tool Execution"| SkillDef
    Proxy -->|"Internal IPC"| Controller
```
Sources: [src/components/ComputerPanel.tsx:31](), [electron/preload.cjs:54-60](), [electron/main.mjs:1-15]()

## Technical Details & IPC Interface

The renderer communicates with the Android subsystem through primary methods exposed on `window.ogb.androidDevice` [src/types/ogb.d.ts:133-137]():

1. `status()`: Returns `AndroidDeviceStatus` including serials and connection info [electron/preload.cjs:54-60]().
2. `frame(serial)`: Returns a `{ serial, dataUrl }` object containing the latest screenshot [electron/preload.cjs:54-60]().
3. `input(serial, payload)`: Sends an `AndroidDeviceInput` payload (tap, swipe, type, or press) [electron/preload.cjs:54-60]().

### Constraints
* **USB Only**: The system currently enforces a policy for physical USB Android devices; network ADB is deliberately excluded for security and discovery reliability [electron/preload.cjs:54-60]().
* **Build Pipeline**: ADB and related platform tools are fetched during setup script execution [package.json:54-59]().

Sources: [electron/preload.cjs:54-60](), [src/types/ogb.d.ts:133-137](), [package.json:54-59]()

---

# Page: Relay Service (relay/)

# Relay Service (relay/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion-account-service.d.mts](electron/companion-account-service.d.mts)
- [electron/companion-account-service.mjs](electron/companion-account-service.mjs)
- [electron/companion-account-service.test.mjs](electron/companion-account-service.test.mjs)
- [electron/companion-e2e-desktop.mjs](electron/companion-e2e-desktop.mjs)
- [electron/companion-e2e.mjs](electron/companion-e2e.mjs)
- [electron/companion-e2e.test.mjs](electron/companion-e2e.test.mjs)
- [electron/companion-provisioning.node-test.mjs](electron/companion-provisioning.node-test.mjs)
- [electron/companion.mjs](electron/companion.mjs)
- [electron/control-plane-client.mjs](electron/control-plane-client.mjs)
- [electron/control-plane-client.test.mjs](electron/control-plane-client.test.mjs)
- [electron/e2e-identity.mjs](electron/e2e-identity.mjs)
- [electron/relay-token.mjs](electron/relay-token.mjs)
- [phone-relay-preview.html](phone-relay-preview.html)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PairedPhones.test.ts](src/components/PairedPhones.test.ts)
- [src/components/PairedPhones.tsx](src/components/PairedPhones.tsx)
- [src/components/PhonePairingQr.tsx](src/components/PhonePairingQr.tsx)
- [src/components/PhoneSetupFlow.onDemand.test.ts](src/components/PhoneSetupFlow.onDemand.test.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope

The relay service (`relay/`) is a standalone WebSocket-based tunneling infrastructure designed to bridge mobile companion applications (phones) and desktop harnesses across disparate networks, NAT boundaries, and firewalls. When direct local network connections, Tailscale tailnets, or mDNS discovery fail, the relay establishes a secure rendezvous point. This page documents its core server implementation, socket and stream splicing pipelines, token-based authentication mechanisms, host registry protocols, resource limits, operational metrics, deployment assets, and its architectural integration with the companion sidecar (`companion/`) and managed cloud tunnels.

Sources: `companion/src/index.ts:1-38`[], `companion/src/proxy.ts:1-28`[]

---

## 1. Architecture & Core Pipeline

The relay architecture decouples incoming client connections from desktop host targets by operating an intermediary WebSocket transport layer. The desktop companion sidecar [companion/src/index.ts:1-38]() initiates an outbound WebSocket connection to the relay server, registering itself under a unique host identifier. Mobile clients subsequently connect to the same relay channel, allowing bidirectional stream splicing.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Mobile Phone & Desktop Seam"]
        MobileClient["Mobile Companion App"]
        DesktopSidecar["Companion Sidecar"]
    end

    subgraph CodeEntitySpace["Relay & Proxy Layer"]
        RelayServer["Relay Server src/server.ts"]
        ProxyHandler["Proxy Handler companion/src/proxy.ts"]
        DeviceRegistry["Device Registry companion/src/devices.ts"]
    end

    MobileClient -->|WebSocket Handshake| RelayServer
    DesktopSidecar -->|Outbound WS Register| RelayServer
    RelayServer -->|Splice Sockets| ProxyHandler
    ProxyHandler -->|Loopback HTTP| Harness["Harness Server server/index.ts"]
    ProxyHandler --> DeviceRegistry
```

The underlying pipeline multiplexes binary frames over WebSocket connections using Node.js stream primitives. Data forwarding utilizes socket `.pipe()` operations and zero-copy data splicing where supported by runtime stream configurations, ensuring minimal latency for real-time chat updates and screen streaming.

Sources: `companion/src/index.ts:25-38`[], `companion/src/proxy.ts:1-28`[]

---

## 2. Token Authentication & Host Registry

To prevent unauthorized access or relay hijacking, connections passing through the relay enforce cryptographic token validation. 

- **Device Tokens**: Mobile clients authenticate using bearer tokens issued during the initial pairing ritual managed by `DeviceRegistry` [companion/src/devices.ts]().
- **Host Tokens & Handshakes**: Desktop hosts present authentication credentials during the initial WebSocket upgrade request. The relay validates these tokens against expected environment parameters and active connection leases.
- **Scope Restriction**: Unauthenticated requests are rejected at the transport boundary before any payload parsing occurs, mirroring the security boundaries enforced in server request validation [server/request-auth.ts:1-30]().

```mermaid
sequenceDiagram
    participant Phone as Mobile Companion
    participant Relay as Relay Server (relay/)
    participant Sidecar as Companion Sidecar

    Sidecar->>Relay: "WS Connect + Host Token"
    Relay-->>Sidecar: "Connection Accepted & Registered"
    Phone->>Relay: "WS Connect + Device Bearer Token"
    Relay->>Sidecar: "Rendezvous Established"
    Phone->>Relay: "Encrypted Stream Frames"
    Relay->>Sidecar: "Stream Spliced Data"
```

Sources: `server/request-auth.ts:1-30`[], `companion/src/proxy.ts:33-58`[]

---

## 3. Limits, Metrics & Load Testing

To protect against resource exhaustion and denial-of-service vectors, the relay enforces strict operational ceilings:
- **Payload & Buffer Bounds**: Incoming JSON bodies and WebSocket frames are bounded to prevent memory saturation [companion/src/proxy.ts:96-124]().
- **Connection Rate Limiting**: The server tracks concurrent socket allocations per IP and device identifier, rejecting excess connections with standard rate-limit error codes.
- **Load Testing Assets**: The repository includes dedicated scripts and test harnesses under deployment and evaluation directories to simulate high-concurrency tunneling, verifying memory stability and throughput under heavy relay loads.

Sources: `companion/src/proxy.ts:96-124`[], `companion/test/proxy.test.ts:1-48`[]

---

## 4. Integration with Companion Sidecar and Managed Tunnels

The relay service acts as the foundational transport layer supporting higher-level managed infrastructure:
- **Companion Sidecar Integration**: The local sidecar (`companion/`) chooses between direct LAN, Tailnet, or relay endpoints dynamically based on reachability probes handled by `companionEndpointCandidates` [companion/src/endpoints.ts]().
- **Managed Tunnels**: When cloud connectivity is enabled via `electron/companion-account-service.mjs`, the relay coordinates with cloud-hosted workers to assign stable public URLs (`https://*.openmausbot.com`) to local desktop instances without requiring manual port forwarding.

```mermaid
graph LR
    subgraph CodeSpace["Control & Tunnel Routing"]
        AccountService["Account Service electron/companion-account-service.mjs"]
        TunnelManager["Managed Tunnel electron/managed-companion-tunnel.mjs"]
        Endpoints["Endpoint Resolver companion/src/endpoints.ts"]
        RelayClient["Relay Client companion/src/e2e/relay-client.ts"]
    end

    AccountService --> TunnelManager
    TunnelManager --> Endpoints
    Endpoints --> RelayClient
```

Sources: `electron/companion-account-service.mjs:1-35`[], `companion/src/index.ts:10-38`[]

---

# Page: MCP Server (External Interface)

# MCP Server (External Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp-server.md](docs/mcp-server.md)
- [docs/superpowers/plans/2026-10-27-waits.md](docs/superpowers/plans/2026-10-27-waits.md)
- [docs/superpowers/specs/2026-10-27-waits-design.md](docs/superpowers/specs/2026-10-27-waits-design.md)
- [docs/verification/waits.md](docs/verification/waits.md)
- [scripts/mcp-message-projection.ts](scripts/mcp-message-projection.ts)
- [scripts/mcp-server.ts](scripts/mcp-server.ts)
- [server/host/sign-in-settle.ts](server/host/sign-in-settle.ts)
- [server/mcp-server.test.ts](server/mcp-server.test.ts)
- [server/testing/omb-env.ts](server/testing/omb-env.ts)
- [server/testing/scrub-ambient-omb-env.ts](server/testing/scrub-ambient-omb-env.ts)

</details>



The purpose of this section is to document the external integration layers of OpenMausBot, specifically focusing on `scripts/mcp-server.ts`, which exposes the platform to external model orchestrators via a Model Context Protocol (MCP) JSON-RPC 2.0 stdio server [scripts/mcp-server.ts:1-4](). This page also overviews verification harnesses, custom bot MCP servers, and evaluation suites.

For deep technical specifications, refer to the child pages:
- [MCP Tool Surface & Protocol](#10.1)
- [control-omb & Verification Harness](#10.2)
- [Custom MCP Servers for Bots](#10.3)
- [Evals Harness (evals/)](#10.4)

---

### External MCP Architecture

The MCP server acts as a translation layer between external desktop clients (such as Claude Desktop or Cursor) and the local OpenMausBot harness server [docs/mcp-server.md:3-4](). It performs automatic port discovery, validates base URLs against security constraints, and projects message transcripts while scrubbing sensitive credentials [scripts/mcp-server.ts:7-120]().

Diagram: MCP Architecture Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExternalOrchestrator["ExternalMCPClient"]
    end
    subgraph "CodeEntitySpace"
        McpServer["scripts/mcp-server.ts"]
        MessageProjection["scripts/mcp-message-projection.ts"]
        HarnessApi["server/index.ts"]
        Store["server/store.ts"]
    end
    ExternalOrchestrator -- "JSON-RPC 2.0 (stdio)" --> McpServer
    McpServer -- "projectMessage()" --> MessageProjection
    McpServer -- "fetchJson()" --> HarnessApi
    HarnessApi <--> Store
```
Sources: [scripts/mcp-server.ts:1-125](), [scripts/mcp-message-projection.ts:1-10](), [server/index.ts:1-15]()

---

### 10.1. MCP Tool Surface & Protocol

The MCP server implements a closed, annotated set of orchestration tools [server/mcp-server.test.ts:60-74](). Tools are partitioned into inspection (`list_bots`, `list_channels`, `search_messages`), management (`create_bot`, `update_bot_profile`), and execution (`send_bot_message`, `wait_for_conversation`, `interrupt_conversation`) categories [docs/mcp-server.md:120-127](). All responses pass through projection filters in `scripts/mcp-message-projection.ts` to strip raw pixel data and secure credentials [scripts/mcp-message-projection.ts:1-76]().

For details, see [MCP Tool Surface & Protocol](#10.1).

Sources: [scripts/mcp-server.ts:127-200](), [scripts/mcp-message-projection.ts:1-76](), [docs/mcp-server.md:120-147]()

---

### 10.2. control-omb & Verification Harness

To verify behavior without manual UI interaction, OpenMausBot provides the `scripts/control-omb.ts` CLI harness. It shares the exact URL resolution, task pinning, and redaction logic of the production MCP server [docs/verification/waits.md:3-6](). Developers use it to spin up isolated verification instances, drive headless browser tests, and assert expected message timelines.

For details, see [control-omb & Verification Harness](#10.2).

Sources: [scripts/control-omb.ts:1-30](), [docs/verification/waits.md:1-25]()

---

### 10.3. Custom MCP Servers for Bots

In addition to exposing OpenMausBot as an MCP server, individual bots can mount external user-defined custom MCP servers into their execution runtimes [docs/custom-mcp-servers.md:1-15](). This mechanism handles transport bridging, schema conversion from external specifications, and team connection sharing.

For details, see [Custom MCP Servers for Bots](#10.3).

Sources: [docs/custom-mcp-servers.md:1-20]()

---

### 10.4. Evals Harness (evals/)

The `evals/` directory houses golden and live evaluation suites, runners, scorers, scenarios, and mock judges. These evaluation pipelines test prompt regressions, multi-agent coordination, and skill execution benchmarks, integrating directly into the continuous integration pipeline.

Diagram: Evaluation and Verification Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestScenarios["EvaluationScenarios"]
    end
    subgraph "CodeEntitySpace"
        ControlOmb["scripts/control-omb.ts"]
        McpTest["server/mcp-server.test.ts"]
        EvalsRunner["evals/runner.ts"]
        HarnessServer["server/index.ts"]
    end
    TestScenarios -- "drives" --> EvalsRunner
    EvalsRunner -- "tests" --> HarnessServer
    ControlOmb -- "verifies UI" --> HarnessServer
    McpTest -- "validates protocol" --> McpServer["scripts/mcp-server.ts"]
```
Sources: [scripts/control-omb.ts:1-20](), [server/mcp-server.test.ts:1-20]()

For details, see [Evals Harness (evals/)](#10.4).

Sources: [evals/]()

---

# Page: MCP Tool Surface & Protocol

# MCP Tool Surface & Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom-mcp-servers.md](docs/custom-mcp-servers.md)
- [docs/mcp-server.md](docs/mcp-server.md)
- [docs/superpowers/plans/2026-10-27-waits.md](docs/superpowers/plans/2026-10-27-waits.md)
- [docs/superpowers/specs/2026-10-27-waits-design.md](docs/superpowers/specs/2026-10-27-waits-design.md)
- [docs/verification/waits.md](docs/verification/waits.md)
- [scripts/mcp-message-projection.ts](scripts/mcp-message-projection.ts)
- [scripts/mcp-server.ts](scripts/mcp-server.ts)
- [server/cloud-team-gateway-mcp.e2e.test.ts](server/cloud-team-gateway-mcp.e2e.test.ts)
- [server/host/mcp-config.ts](server/host/mcp-config.ts)
- [server/host/sign-in-settle.ts](server/host/sign-in-settle.ts)
- [server/mcp-gate-config.test.ts](server/mcp-gate-config.test.ts)
- [server/mcp-gate-config.ts](server/mcp-gate-config.ts)
- [server/mcp-gate.test.ts](server/mcp-gate.test.ts)
- [server/mcp-gate.ts](server/mcp-gate.ts)
- [server/mcp-http-framing.test.ts](server/mcp-http-framing.test.ts)
- [server/mcp-http.ts](server/mcp-http.ts)
- [server/mcp-probe.test.ts](server/mcp-probe.test.ts)
- [server/mcp-probe.ts](server/mcp-probe.ts)
- [server/mcp-registry.test.ts](server/mcp-registry.test.ts)
- [server/mcp-registry.ts](server/mcp-registry.ts)
- [server/mcp-remote-proxy.test.ts](server/mcp-remote-proxy.test.ts)
- [server/mcp-remote-proxy.ts](server/mcp-remote-proxy.ts)
- [server/mcp-server.test.ts](server/mcp-server.test.ts)
- [server/mcp-trim.test.ts](server/mcp-trim.test.ts)
- [server/mcp-trim.ts](server/mcp-trim.ts)
- [server/routes/mcp-servers.test.ts](server/routes/mcp-servers.test.ts)
- [server/routes/mcp-servers.ts](server/routes/mcp-servers.ts)
- [server/testing/fake-http-mcp-server.ts](server/testing/fake-http-mcp-server.ts)
- [server/testing/omb-env.ts](server/testing/omb-env.ts)
- [server/testing/scrub-ambient-omb-env.ts](server/testing/scrub-ambient-omb-env.ts)
- [src/components/McpServersPanel.add.test.ts](src/components/McpServersPanel.add.test.ts)
- [src/components/McpServersPanel.test.ts](src/components/McpServersPanel.test.ts)
- [src/components/McpServersPanel.tsx](src/components/McpServersPanel.tsx)
- [src/components/mcp-draft.ts](src/components/mcp-draft.ts)

</details>



This page documents the Model Context Protocol (MCP) server implementation, custom server registry, proxy/gate architecture, and protocol framing in OpenMausBot (`scripts/mcp-server.ts`, `server/mcp-gate.ts`, `server/mcp-registry.ts`), detailing JSON-RPC 2.0 stdio framing, tool surface reference, schema validation rules, projection pipelines, conversation state management, and custom server integration.

---

## Protocol Architecture & Framing

The MCP server is a standalone Node.js script that exposes OpenMausBot's orchestration backend to external clients (such as Claude Desktop, Cursor, or Hermes) over a standard JSON-RPC 2.0 `stdin`/`stdout` transport [scripts/mcp-server.ts:1-4](). It handles initialization lifecycle handshakes, protocol version negotiation, ping requests, and explicit cancellation notifications [server/mcp-server.test.ts:33-137]().

### Connection, Discovery, and Environment

To avoid manual port configuration, the server probes default local ports (`8799`, `18799`, `28799`) or an explicitly configured origin via `resolveBaseUrl()` and `probeBaseUrls()`, validating responsiveness against the `/api/health` endpoint [scripts/mcp-server.ts:33-40, 86-98, 111-118]().

| Environment Variable | Description |
| :--- | :--- |
| `OPENMAUSBOT_URL` | Explicit HTTP(S) origin for the harness server [scripts/mcp-server.ts:33]() |
| `OMB_PORT` | Local port override for discovery [scripts/mcp-server.ts:34]() |
| `OPENMAUSBOT_TOKEN` | Bearer token for authenticated API requests via `requestHeaders()` [scripts/mcp-server.ts:52-58]() |
| `OPENMAUSBOT_MCP_TIMEOUT_MS` | Request timeout override (1,000ms to 120,000ms) [scripts/mcp-server.ts:47-50]() |

### Request Flow and Entity Mapping

The following diagram bridges the external Natural Language space to internal code entities within `scripts/mcp-server.ts` and `server/index.ts`.

**Diagram: MCP Request Flow and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt[""Prompt: Ask Bot to find X""]
        McpClient[""External MCP Client (stdio)""]
    end

    subgraph "CodeEntitySpace"
        JsonRpc[""scripts/mcp-server.ts: processMcpMessage()""]
        ToolCall[""scripts/mcp-server.ts: handleToolCall()""]
        SchemaVal[""scripts/mcp-server.ts: validateToolArguments()""]
        FetchJson[""scripts/mcp-server.ts: fetchJson()""]
        HarnessApi[""server/index.ts REST endpoints""]
    end

    UserPrompt --> McpClient
    McpClient -- "JSON-RPC 2.0" --> JsonRpc
    JsonRpc --> ToolCall
    ToolCall --> SchemaVal
    SchemaVal --> FetchJson
    FetchJson -- "HTTP Request" --> HarnessApi
```
Sources: [scripts/mcp-server.ts:1-123](), [server/mcp-server.test.ts:33-102]()

Sources: [scripts/mcp-server.ts:1-40](), [server/mcp-server.test.ts:33-137]()

---

## Tool Surface Reference & Schema Validation

The server exposes a closed set of tools defined in the `TOOLS` registry [scripts/mcp-server.ts:144-154](). Every tool definition includes an `inputSchema` enforcing `additionalProperties: false` to prevent parameter hallucination by external callers [scripts/mcp-server.ts:125-141](), [server/mcp-server.test.ts:68]().

### Core Tool Categories
*   **System & Inspection**: `get_system_health`, `list_bots`, `list_channels` [scripts/mcp-server.ts:154-164]().
*   **Messaging**: `get_bot_messages`, `get_channel_messages`, `send_bot_message`, `send_channel_message`, `search_messages` [scripts/mcp-server.ts:166-210]().
*   **Bot Management**: `create_bot`, `update_bot_profile`, `set_bot_model` [scripts/mcp-server.ts:211-230]().

Arguments passed to `tools/call` are validated against their respective schemas via `validateToolArguments` before hitting the harness REST API [server/mcp-server.test.ts:91-102](). Additionally, server-side guards such as `server/mcp-gate.ts` and `server/mcp-remote-proxy.ts` enforce scope constraints and safe proxy configurations (`OMB_GATE_UPSTREAM`, `OMB_REMOTE_MCP_SERVER`) [server/mcp-gate.ts:85-97](), [server/mcp-remote-proxy.ts:67-89]().

**Diagram: Tool Validation and Execution Pipeline**
```mermaid
graph TD
    subgraph "ValidationPipeline"
        Incoming[""tools/call JSON-RPC message""]
        Parse[""processMcpMessage() & Method Check""]
        Validate[""validateToolArguments()""]
        Execute[""handleToolCall()""]
    end

    Incoming --> Parse
    Parse --> Validate
    Validate -- "Invalid Schema" --> ErrResp[""Error -32602 (Invalid params)""]
    Validate -- "Valid" --> Execute
```
Sources: [scripts/mcp-server.ts:115-172](), [server/mcp-server.test.ts:91-102]()

Sources: [scripts/mcp-server.ts:115-172](), [server/mcp-server.test.ts:33-102]()

---

## Custom MCP Servers, Registry & Gate Architecture

OpenMausBot allows users to bring external MCP servers (stdio or remote HTTP/SSE) via `server/mcp-registry.ts` and manage them through `src/components/McpServersPanel.tsx` [src/components/McpServersPanel.tsx:1-38](), [server/mcp-registry.ts:18-44]().

### Registry & Validation Rules
*   **`parseStoredMcpServer` & `parseMcpServerMutation`**: Validate server definitions, ensuring environment variable names do not collide with harness-owned variables (`isHarnessOwnedMcpEnvName`) and restricting `ELECTRON_RUN_AS_NODE` to `1` [server/mcp-registry.ts:100-140]().
*   **Result Budgeting**: Configurable via `resultBudgetSchema` (`MAX_RESULT_BUDGET = 2_000_000`), controlling the maximum character output allowed into context per tool [server/mcp-registry.ts:80-90]().
*   **Gate Architecture (`server/mcp-gate.ts`)**: Spawns upstream command servers within an isolated context using `mcpStdioServer()` and `gateServer()`, scrubbing environment variables and handling result spilling (`ResultStore`, `spillDir`) [server/mcp-gate-config.ts:64-133](), [server/mcp-gate.ts:85-145]().

**Diagram: Custom Server Integration and Gating**
```mermaid
graph TD
    subgraph "RegistrySpace"
        Panel[""McpServersPanel.tsx""]
        Registry[""server/mcp-registry.ts""]
    end

    subgraph "GateSpace"
        Config[""server/mcp-gate-config.ts""]
        Gate[""server/mcp-gate.ts""]
        Upstream[""Upstream Stdio / HTTP Server""]
    end

    Panel -- "Mutation / Add" --> Registry
    Registry -- "Stored Spec" --> Config
    Config -- "mcpStdioServer()" --> Gate
    Gate -- "gated stdin/stdout" --> Upstream
```
Sources: [server/mcp-registry.ts:18-70](), [server/mcp-gate-config.ts:64-133](), [server/mcp-gate.ts:85-145]()

Sources: [server/mcp-registry.ts:1-150](), [server/mcp-gate-config.ts:1-147](), [server/mcp-gate.ts:1-162]()

---

## Conversation State Machine & Polling

External orchestrators utilize `wait_for_conversation` to synchronously block until a bot turn completes or requires user intervention [scripts/mcp-server.ts:432-460]().

**Diagram: Conversation State Machine**
```mermaid
stateDiagram-v2
    [*] --> Polling: "send_bot_message"
    Polling --> Settled: "Turn completes successfully"
    Polling --> NeedsUser: "ApprovalCard requested"
    Polling --> Stalled: "No activity timeout > 60s"
    Polling --> Failed: "Terminal provider error"
    Polling --> Cancelled: "notifications/cancelled received"

    Settled --> [*]
    NeedsUser --> [*]
    Failed --> [*]
    Cancelled --> [*]
```
Sources: [scripts/mcp-server.ts:432-508](), [server/mcp-server.test.ts:111-136]()

Sources: [scripts/mcp-server.ts:432-508](), [server/mcp-server.test.ts:111-136]()

---

## Security: Auth, Projections, Result Budgeting & Scrubbing

To maintain strict data boundaries between the internal harness and external MCP clients, the server applies projection and scrubbing transformations on all retrieved database records, along with result budgeting to handle oversized catalogs [server/mcp-http.ts:36-37]().

### Projections, Scrubbing and Budgeting Rules
*   **`projectMessage`**: Strips base64 `png` pixel data from screen captures and removes sensitive `allowKey` / `requestId` fields from approval cards [server/mcp-server.test.ts:162-166]().
*   **`projectBot`**: Flattens `threadId` into `activeTaskId` and exposes high-level activity states while omitting raw transcript arrays [scripts/mcp-server.ts:150-158](), [server/mcp-server.test.ts:140-154]().
*   **Result Budgeting**: `ResultStore` and result budgets (`OMB_MCP_RESULT_BUDGET`) govern payload sizes returned through gateways, spilling large results when required [server/mcp-gate.ts:116-145]().
*   **Credential Protection**: Remote clients and proxies redact sensitive config, tokens, and header values from error messages [server/mcp-probe.ts:77-83](). If requests fail with `403 Forbidden` without an `OPENMAUSBOT_TOKEN`, the error message directs users to configure proper session tokens [scripts/mcp-server.ts:71-81]().

Sources: [scripts/mcp-server.ts:53-84](), [server/mcp-gate.ts:116-145](), [server/mcp-probe.ts:77-83](), [server/mcp-server.test.ts:140-169]()

---

## Bundle & Smoke Packaging

The MCP server is written as a TypeScript source file under `scripts/mcp-server.ts` but is compiled and bundled into a self-contained ESM asset (`mcp-server.js`) via `esbuild` [scripts/bundle-server.mjs:85-94](). This packaging ensures that standalone execution environments (such as external process spawns or packaged application distributions) do not require a live TypeScript compiler or external `node_modules` resolution at runtime.

Verification and command-line harness invocation are supported via `pnpm control:omb`, which shares the exact same underlying validation and tool transport code [docs/verification/README.md:1-6]().

Sources: [scripts/bundle-server.mjs:85-94](), [docs/verification/README.md:1-17]()

---

# Page: control-omb & Verification Harness

# control-omb & Verification Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deploy-vps.md](docs/deploy-vps.md)
- [docs/self-hosting.md](docs/self-hosting.md)
- [docs/verification/README.md](docs/verification/README.md)
- [docs/verification/assets/mobile-code-blocks/after-390.png](docs/verification/assets/mobile-code-blocks/after-390.png)
- [docs/verification/assets/mobile-code-blocks/before-390.png](docs/verification/assets/mobile-code-blocks/before-390.png)
- [docs/verification/chat-ui.md](docs/verification/chat-ui.md)
- [docs/verification/evidence/chat-ui/chat-ui.png](docs/verification/evidence/chat-ui/chat-ui.png)
- [docs/verification/safety-floor.md](docs/verification/safety-floor.md)
- [electron/managed-companion-tunnel.d.mts](electron/managed-companion-tunnel.d.mts)
- [electron/managed-companion-tunnel.mjs](electron/managed-companion-tunnel.mjs)
- [electron/managed-companion-tunnel.test.mjs](electron/managed-companion-tunnel.test.mjs)
- [scripts/control-omb.ts](scripts/control-omb.ts)
- [scripts/testing/ci-retry-list.json](scripts/testing/ci-retry-list.json)
- [scripts/testing/control-omb-ui.e2e.test.ts](scripts/testing/control-omb-ui.e2e.test.ts)
- [scripts/testing/mobile-code-blocks-ui.e2e.test.ts](scripts/testing/mobile-code-blocks-ui.e2e.test.ts)
- [scripts/testing/preview-fixture.ts](scripts/testing/preview-fixture.ts)
- [scripts/testing/record-v1-golden.ts](scripts/testing/record-v1-golden.ts)
- [server/browser/viewers/live-v1.test.ts](server/browser/viewers/live-v1.test.ts)
- [server/browser/viewers/live-v1.ts](server/browser/viewers/live-v1.ts)
- [server/browser/viewers/testing/v1-compare.ts](server/browser/viewers/testing/v1-compare.ts)
- [server/browser/viewers/testing/v1-golden.json](server/browser/viewers/testing/v1-golden.json)
- [server/browser/viewers/testing/v1-session.ts](server/browser/viewers/testing/v1-session.ts)
- [server/cli-lifecycle.test.ts](server/cli-lifecycle.test.ts)
- [server/cli.test.ts](server/cli.test.ts)
- [server/cli.ts](server/cli.ts)
- [server/control-omb.test.ts](server/control-omb.test.ts)
- [server/full-access-workflows.e2e.test.ts](server/full-access-workflows.e2e.test.ts)
- [server/pages/bundle.test.ts](server/pages/bundle.test.ts)
- [server/routine-cron.e2e.test.ts](server/routine-cron.e2e.test.ts)
- [server/routine-requests.test.ts](server/routine-requests.test.ts)
- [server/routine-requests.ts](server/routine-requests.ts)
- [server/team-setup.e2e.test.ts](server/team-setup.e2e.test.ts)
- [server/testing/control-plane-stub.ts](server/testing/control-plane-stub.ts)
- [server/tunnel.test.ts](server/tunnel.test.ts)
- [server/tunnel.ts](server/tunnel.ts)
- [server/verification-fixture.e2e.test.ts](server/verification-fixture.e2e.test.ts)
- [shared/routine-request.ts](shared/routine-request.ts)
- [src/components/ChatMarkdown.block-actions.test.ts](src/components/ChatMarkdown.block-actions.test.ts)
- [src/components/lazy-screens.test.ts](src/components/lazy-screens.test.ts)
- [src/components/lazy-screens.tsx](src/components/lazy-screens.tsx)
- [src/components/send-key.test.ts](src/components/send-key.test.ts)
- [src/lib/drafts.test.ts](src/lib/drafts.test.ts)
- [src/lib/drafts.ts](src/lib/drafts.ts)
- [src/lib/focus-message.load.test.ts](src/lib/focus-message.load.test.ts)
- [src/lib/focus-message.test.ts](src/lib/focus-message.test.ts)
- [src/lib/focus-message.ts](src/lib/focus-message.ts)

</details>



## Purpose and Scope

This page covers the architecture, implementation, and methodology of OpenMausBot's testing and verification harness. Centered around `scripts/control-omb.ts` [scripts/control-omb.ts:1-122]() and the `docs/verification/` methodology [docs/verification/README.md:1-144](), the verification harness provides an agent-friendly, deterministic control surface for driving both backend MCP operations and headless UI components. It ensures regression testing, feature validation, and E2E verification without leaking state into the host user's environment.

Sources: [`scripts/control-omb.ts:1-122`](), [`docs/verification/README.md:1-144`]()

---

## Architecture & Methodology (`docs/verification/`)

OpenMausBot employs a rigorous isolation methodology for testing. Verification recipes run against disposable servers initialized via `node --experimental-strip-types scripts/control-omb.ts launch` [docs/verification/README.md:10-15]().

The launcher provisions a temporary data directory, selects free TCP port pairs, and injects safe environment variables (`FAKE_CLAUDE_*`) without touching the host's actual application state [docs/verification/README.md:18-25](). Mutating operations strictly refuse implicit port discovery, requiring an explicit `--url` parameter to prevent accidental cross-talk with a user's running desktop instance [docs/verification/README.md:33-40]().

Title: Natural Language Space to Code Entity Space: Verification Launch Flow
```mermaid
graph TD
    A["User or CI Script"] -->|"node scripts/control-omb.ts launch"| B["runControlOmb() in scripts/control-omb.ts"]
    B -->|"Spawns child process"| C["Temporary Fixture Server"]
    C -->|"Isolates HOME & DATA_DIR"| D["verificationServerEnvironment() in scripts/control-omb.ts"]
    A -->|"pnpm control:omb doctor --url URL"| E["runHeadlessCommand() in server/headless/main.ts"]
    E -->|"JSON-RPC / REST API"| C
    
    subgraph "Code Entity Space"
        B
        D
        E
    end
```
Sources: [`docs/verification/README.md:10-40`](), [`scripts/control-omb.ts:133-167`](), [`server/headless/main.ts:1-10`]()

---

## `scripts/control-omb.ts` Implementation

`scripts/control-omb.ts` serves as a thin command-line adapter over the guarded MCP tool boundary defined in `scripts/mcp-server.ts` [scripts/control-omb.ts:2-3](). It maintains no redundant API clients, delegating directly to shared MCP tooling.

### Key Functions and Data Flow

*   **`parse()`**: Leverages Node's `util.parseArgs` with strict parsing rules to validate command-line options and positional parameters [scripts/control-omb.ts:87-105]().
*   **Mutating Command Protection**: Operations that alter state (`new-bot`, `new-channel`, `send`, `interrupt`, `set-model`, `ui click`, etc.) enforce explicit URL parameters via command validation to block accidental modifications on live systems [scripts/control-omb.ts:64-75](). The `runHeadlessCommand` function is configured with `requireExplicitForMutations: true` [scripts/control-omb.ts:119]().
*   **`runControlOmb()`**: The core dispatcher routing CLI verbs to corresponding headless command calls (`runHeadlessCommand`) or UI automation routines (`runControlOmbUi`) [scripts/control-omb.ts:107-122]().

Title: Control-OMB Command Dispatcher Architecture
```mermaid
graph TD
    A["CLI Arguments argv"] --> B["runControlOmb() in scripts/control-omb.ts"]
    B --> C{"Command Type?"}
    C -->|Help| D["Return HELP string"]
    C -->|UI Command| E["runControlOmbUi() in scripts/testing/control-omb-ui.ts"]
    C -->|Read-Only or Mutating| F["runHeadlessCommand() in server/headless/main.ts"]
    F --> G["HTTP /api/* endpoints"]
    
    subgraph "Code Entity Dispatch"
        B
        C
        D
        E
        F
        G
    end
```
Sources: [`scripts/control-omb.ts:107-122`](), [`scripts/testing/control-omb-ui.ts:1-37`](), [`server/headless/main.ts:1-10`]()

---

## Renderer Driving: `scripts/testing/control-omb-ui.ts` & `preview-fixture.ts`

To test the React frontend headlessly, `scripts/testing/control-omb-ui.ts` integrates with the pinned `agent-browser` binary [scripts/testing/control-omb-ui.ts:1-6](). This allows driving the real React renderer in a headless Chrome instance [docs/verification/chat-ui.md:3-6]().

### Vite Preview Integration

`scripts/testing/preview-fixture.ts` spins up an isolated Vite preview server for specific entry modules (e.g., `src/testing/threads-preview.tsx`), automatically proxying all `/api` requests to the disposable fixture server [scripts/testing/preview-fixture.ts:51-96]().

### Session Environment and Browser Control

*   **`sessionEnv()`**: Configures a dedicated execution environment mapping `HOME`, `USERPROFILE`, and temporary directories to the fixture's scratch space, while passing control tokens to `agent-browser` [scripts/testing/control-omb-ui.ts:72-91]().
*   **`agentBrowser()`**: Spawns the automation binary with structured JSON outputs (`--json`) to inspect accessibility trees, simulate clicks/typing, and capture verification screenshots [scripts/testing/control-omb-ui.ts:95-139]().

Title: Headless UI Automation Flow
```mermaid
graph TD
    A["control-omb ui launch"] --> B["mountPreview() in scripts/testing/preview-fixture.ts"]
    B --> C["Vite Dev Server + Proxy /api"]
    A --> D["sessionEnv() in scripts/testing/control-omb-ui.ts"]
    D --> E["agentBrowser() Binary Execution"]
    E -->|"Drives Headless Chrome"| C
    
    subgraph "UI Testing Entities"
        B
        C
        D
        E
    end
```
Sources: [`scripts/testing/control-omb-ui.ts:56-139`](), [`scripts/testing/preview-fixture.ts:51-96`](), [`docs/verification/chat-ui.md:3-6`]()

---

## Verification Harness & Test Fixtures

Unit and integration tests under `server/` rely on robust setup and cleanup harnesses to guarantee test isolation.

*   **`server/testing/setup.ts`**: Automatically executed by Vitest. It provisions a throwaway home directory for every test file, overriding `HOME` and `USERPROFILE` so that `DATA_DIR` (`~/.openmausbot`) never impacts the user's real environment [server/testing/setup.ts:1-15](). It also registers lifecycle hooks to close SQLite message databases (`closeMessageDb`) and purge temporary directories after tests complete [server/testing/setup.ts:31]().
*   **`server/testing/cleanup.ts`**: Provides `waitForExit()` to cleanly terminate spawned child processes with grace periods and escalation to `SIGKILL`, alongside `removeTempDir()` which retries file removals to bypass Windows/Linux file-lock race conditions [server/testing/cleanup.ts:39-62]().

Sources: [`server/testing/setup.ts:1-43`](), [`server/testing/cleanup.ts:39-97`]()

---

## Verification Execution & E2E Suites

End-to-end verification suites such as `scripts/testing/control-omb-ui.e2e.test.ts` orchestrate the verification pipeline [scripts/testing/control-omb-ui.e2e.test.ts:1-130]().

The test suite spawns `control-omb ui launch`, asserts accessibility states via snapshot trees, interacts with inputs like message composers, and archives evidence artifacts into `OMB_UI_EVIDENCE_DIR` for CI reporting [scripts/testing/control-omb-ui.e2e.test.ts:38-40](). For example, `control-omb-ui.e2e.test.ts` verifies search functionality, screenshotting the result [scripts/testing/control-omb-ui.e2e.test.ts:114-128]().

Sources: [`scripts/testing/control-omb-ui.e2e.test.ts:1-130`](), [`docs/verification/README.md:67-116`]()

---

# Page: Custom MCP Servers for Bots

# Custom MCP Servers for Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom-mcp-servers.md](docs/custom-mcp-servers.md)
- [docs/team-cloud.md](docs/team-cloud.md)
- [server/cloud-team-connections.e2e.test.ts](server/cloud-team-connections.e2e.test.ts)
- [server/cloud-team-gateway-mcp.e2e.test.ts](server/cloud-team-gateway-mcp.e2e.test.ts)
- [server/composio-inventory-schema.ts](server/composio-inventory-schema.ts)
- [server/composio-inventory.test.ts](server/composio-inventory.test.ts)
- [server/host/mcp-config.ts](server/host/mcp-config.ts)
- [server/host/team-connections-host.test.ts](server/host/team-connections-host.test.ts)
- [server/host/team-connections-host.ts](server/host/team-connections-host.ts)
- [server/mcp-gate-config.test.ts](server/mcp-gate-config.test.ts)
- [server/mcp-gate-config.ts](server/mcp-gate-config.ts)
- [server/mcp-gate.test.ts](server/mcp-gate.test.ts)
- [server/mcp-gate.ts](server/mcp-gate.ts)
- [server/mcp-http-framing.test.ts](server/mcp-http-framing.test.ts)
- [server/mcp-http.ts](server/mcp-http.ts)
- [server/mcp-probe.test.ts](server/mcp-probe.test.ts)
- [server/mcp-probe.ts](server/mcp-probe.ts)
- [server/mcp-registry.test.ts](server/mcp-registry.test.ts)
- [server/mcp-registry.ts](server/mcp-registry.ts)
- [server/mcp-remote-proxy.test.ts](server/mcp-remote-proxy.test.ts)
- [server/mcp-remote-proxy.ts](server/mcp-remote-proxy.ts)
- [server/mcp-trim.test.ts](server/mcp-trim.test.ts)
- [server/mcp-trim.ts](server/mcp-trim.ts)
- [server/routes/mcp-servers.test.ts](server/routes/mcp-servers.test.ts)
- [server/routes/mcp-servers.ts](server/routes/mcp-servers.ts)
- [server/routes/team-connections.test.ts](server/routes/team-connections.test.ts)
- [server/routes/team-connections.ts](server/routes/team-connections.ts)
- [server/testing/fake-http-mcp-server.ts](server/testing/fake-http-mcp-server.ts)
- [src/components/McpServersPanel.add.test.ts](src/components/McpServersPanel.add.test.ts)
- [src/components/McpServersPanel.test.ts](src/components/McpServersPanel.test.ts)
- [src/components/McpServersPanel.tsx](src/components/McpServersPanel.tsx)
- [src/components/mcp-draft.ts](src/components/mcp-draft.ts)

</details>



This page documents the architecture and implementation of user-configured Model Context Protocol (MCP) servers in OpenMausBot. It covers the user interface management via `McpServersPanel.tsx`, the configuration schema and validation in `server/mcp-registry.ts`, the gate transport layer (`server/mcp-gate-config.ts` and `server/mcp-gate.ts`), schema normalization, and multi-tenant team cloud connection sharing (`server/host/team-connections-host.ts` and `server/routes/mcp-servers.ts`).

Sources: [docs/custom-mcp-servers.md:1-22](), [src/components/McpServersPanel.tsx:105-138](), [server/mcp-registry.ts:1-43]()

---

## 1. User Interface & Management (`McpServersPanel.tsx`)

The `McpServersPanel` component (`[src/components/McpServersPanel.tsx:105-138]`) renders the **Plugins → MCP servers** view, enabling users to add, test, configure, and toggle custom stdio or remote URL MCP servers.

- **Single-Box Parsing**: Users can paste a server link, a `claude mcp add` command, an `npx`, `uvx`, or `docker run` line, or an `mcpServers` JSON block into a single input area [docs/custom-mcp-servers.md:3-7]() [src/components/McpServersPanel.add.test.ts:104-129](). The UI extracts connection parameters, headers, and environment variables while prompting for any missing variables or tokens [docs/custom-mcp-servers.md:7-10]().
- **Probing and Testing**: Saving or editing a server triggers an asynchronous tool check via `toolsCheck()` (`[src/components/McpServersPanel.tsx:57-68]`), hitting `/api/mcp/servers/{name}/test` (`[server/routes/mcp-servers.ts:78-95]`). A successful probe automatically enables the server, returning a tool count label processed by `connectedLabel()` (`[src/components/McpServersPanel.tsx:92-98]`).
- **OAuth & Sign-In Flows**: For remote servers requiring browser authentication, the panel manages RFC 9728 protected-resource metadata discovery, populating sign-in prompts and handling OAuth callback validation [docs/custom-mcp-servers.md:110-119]() [server/routes/mcp-servers.ts:101-129]().

### Diagram 1: McpServersPanel Flow & Verification

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserPaste["User_Paste_Setup_Command_Or_URL"]
    end

    subgraph CodeEntitySpace
        Panel["McpServersPanel.tsx"]
        Parse["parseStoredMcpServer()"]
        Submit["POST /api/mcp/servers"]
        Reg["server/mcp-registry.ts"]
        TestRoute["POST /api/mcp/servers/{name}/test"]
        Probe["server/mcp-probe.ts"]
        Enable["PatchServerEnabled"]
    end

    UserPaste -->|"Paste Text"| Panel
    Panel -->|"Extract Config"| Parse
    Parse -->|"Submit JSON"| Submit
    Submit -->|"Validate Spec"| Reg
    Reg -->|"Trigger Test"| TestRoute
    TestRoute -->|"Execute Probe"| Probe
    Probe -->|"Success OK"| Enable

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [src/components/McpServersPanel.tsx:1-138](), [server/routes/mcp-servers.ts:72-129](), [docs/custom-mcp-servers.md:3-30]()

---

## 2. Configuration Registry & Schema (`server/mcp-registry.ts`)

The backend configuration registry (`[server/mcp-registry.ts:1-43]`) defines the parsing, validation, and serialization rules for stored MCP servers in `~/.openmausbot/config.json`.

- **Stdio Stored Servers (`StoredStdioMcpServer`)**: Local child processes defined by `command`, `args`, and `env` dictionaries (`[server/mcp-registry.ts:18-28]`).
- **Remote Stored Servers (`StoredRemoteMcpServer`)**: Network endpoints defined by `type` (`http` or `sse`), `url`, and request headers (`[server/mcp-registry.ts:36-43]`).
- **Security Guardrails**: `isHarnessOwnedMcpEnvName` and `isReservedMcpEnvEntry` reject attempts by custom servers to override protected environment variables like `ELECTRON_RUN_AS_NODE` or `OMB_*` tokens (`[server/mcp-registry.ts:100-108]`). Zod schemas enforce strict limits on string lengths, argument counts, and payload result budgets (`[server/mcp-registry.ts:80-90]`).

Sources: [server/mcp-registry.ts:1-166](), [docs/custom-mcp-servers.md:83-108]()

---

## 3. Transport, Bridge & Gate Configuration (`server/mcp-gate-config.ts` & `server/mcp-gate.ts`)

The transport configuration layer (`[server/mcp-gate-config.ts:104-147]`) and stdio gate (`[server/mcp-gate.ts:1-49]`) manage communication between agent driver processes and underlying MCP servers.

1. **Stdio Server Wrapping**: `mcpStdioServer()` wraps remote specs into local spawned node proxy processes using `SPAWNED_PROXIES.mcpRemote` (`[server/mcp-gate-config.ts:104-133]`).
2. **Environment Scrubbing & Network Proxies**: `networkEnv()` injects proxy configurations securely without leaking harness credentials (`[server/mcp-gate-config.ts:80-93]`).
3. **Gate Configuration**: `gateServer()` passes configuration parameters via secure environment variables (`OMB_GATE_CONFIG_*`) to prevent token exposure via process `argv` (`[server/mcp-gate-config.ts:135-147]`).
4. **Result Budget & Trimming**: `mcp-gate.ts` enforces `OMB_GATE_BUDGET` limits, spooling oversized tool results to disk (`[server/mcp-gate.ts:38-46]`, `[server/mcp-gate.ts:133-145]`).

### Diagram 2: MCP Gate Execution & Proxy Spawning

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AgentCall["Agent_Tool_Execution_Request"]
    end

    subgraph CodeEntitySpace
        GateConfig["server/mcp-gate-config.ts"]
        StdioWrap["mcpStdioServer()"]
        GateServer["gateServer()"]
        GateProc["server/mcp-gate.ts"]
        SpillStore["ResultStore.put()"]
    end

    AgentCall -->|"Initialize Stdio"| GateConfig
    GateConfig -->|"Build Proxy Spec"| StdioWrap
    StdioWrap -->|"Inject Config Env"| GateServer
    GateServer -->|"Spawn Stdio Process"| GateProc
    GateProc -->|"Exceeds Budget"| SpillStore

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [server/mcp-gate-config.ts:1-147](), [server/mcp-gate.ts:1-53]()

---

## 4. Schema Normalization & Tool Limits

Certain model providers enforce strict validation rules requiring tool `inputSchema` definitions to have a plain object root. OpenMausBot normalizes schemas using result budgets and tool count limiters before they reach the model provider (`[server/mcp-registry.ts:87-90]`, `[server/mcp-gate-config.ts:24-40]`).

Sources: [server/mcp-registry.ts:87-90](), [server/mcp-gate-config.ts:24-40]()

---

## 5. Team & Cloud Connection Sharing (`team-connections-host.ts`)

On multi-tenant Team Clouds (`[docs/team-cloud.md:1-7]`), custom MCP servers and integrations can be shared team-wide or scoped to individual users (`[server/routes/mcp-servers.ts:43-52]`).

- **Team Scope vs. Person Scope**: The `createTeamConnectionsHost` module (`[server/host/team-connections-host.ts:62-103]`) evaluates whether a requesting thread/audience is permitted to access a team-level MCP server or requires a personal user connection token [server/host/team-connections-host.test.ts:90-105]().
- **Scoped Injection**: Private chats and personal work requests resolve individual user MCP credentials (`people.connection`), preventing team members from reading or executing another person's private integration tools (`[server/routes/mcp-servers.ts:78-95]`) [server/cloud-team-connections.e2e.test.ts:102-104]().

Sources: [server/host/team-connections-host.ts:1-103](), [server/routes/mcp-servers.ts:32-92](), [docs/team-cloud.md:58-65]()

---

## 6. Security, Credential Isolation & Safety Rules

Custom MCP servers operate under strict sandbox and security guidelines enforced by the harness:

- **Permission Cards by Default**: Custom server tools are never pre-approved. Tool calls route through the permission broker into `ApprovalCard` UI components.
- **Reserved Names Refused**: Server names matching built-in tool surfaces (`computer`, `agents`, `composio`, `browser`, `phone`, `dweb`, `ogb`) are rejected to prevent shadowing [docs/custom-mcp-servers.md:116-119]().
- **Write-Only Credentials**: API endpoints return header and environment variable names rather than raw values (`[server/routes/mcp-servers.ts:28-31]`). Unset values preserve existing entries while removing lines deletes them.
- **Argv & Environment Security**: Environment variables travel exclusively within child process environments or secure `0600` permission configuration files, keeping credentials out of process command-line arguments (`argv`).

Sources: [docs/custom-mcp-servers.md:41-44](), [server/routes/mcp-servers.ts:28-31](), [server/mcp-gate.ts:22-36]()

---

# Page: Evals Harness (evals/)

# Evals Harness (evals/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/ci.md](docs/ci.md)
- [docs/releasing.md](docs/releasing.md)
- [scripts/ci-linux-lanes.mjs](scripts/ci-linux-lanes.mjs)
- [scripts/ci-linux-lanes.test.ts](scripts/ci-linux-lanes.test.ts)
- [scripts/ci-scope.mjs](scripts/ci-scope.mjs)
- [scripts/ci-scope.test.ts](scripts/ci-scope.test.ts)
- [scripts/ci-workflow.test.ts](scripts/ci-workflow.test.ts)
- [scripts/release-ci.mjs](scripts/release-ci.mjs)
- [scripts/release-ci.test.ts](scripts/release-ci.test.ts)
- [scripts/testing/duration-sequencer.test.ts](scripts/testing/duration-sequencer.test.ts)
- [scripts/testing/duration-sequencer.ts](scripts/testing/duration-sequencer.ts)
- [scripts/testing/github-expression.ts](scripts/testing/github-expression.ts)
- [scripts/testing/host-e2e.test.ts](scripts/testing/host-e2e.test.ts)
- [scripts/testing/update-shard-weights.mjs](scripts/testing/update-shard-weights.mjs)
- [scripts/testing/vitest-shard-weights.json](scripts/testing/vitest-shard-weights.json)
- [server/redact.test.ts](server/redact.test.ts)
- [server/redact.ts](server/redact.ts)
- [server/testing/host-timeout.ts](server/testing/host-timeout.ts)
- [shared/redact.ts](shared/redact.ts)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope
The `evals/` directory and its associated harnesses provide deterministic evaluation suites, regression tests for agent behaviors, golden response verification, and skill benchmarks (`skill-bench`). The evaluation harness validates agent turn handling, routing correctness, and output constraints without relying solely on live provider backends, using mock providers, automated scorers, and content redaction pipelines. These evaluations run as a dedicated leg in the continuous integration pipeline defined in `.github/workflows/ci.yml` [,.github/workflows/ci.yml:1-119]().

Sources:
- `.github/workflows/ci.yml:1-119`

---

## Evaluation Architecture & Test Runners
The evaluation framework is anchored by test suites such as `evals/evals.test.ts` and skill-bench runners like `evals/runners/run-skill-bench.test.ts` [scripts/testing/vitest-shard-weights.json:7-8](). These runners orchestrate scenarios by initializing the harness server, dispatching prompts or simulated tool calls, and collecting telemetry and output artifacts for comparison against recorded baselines.

```mermaid
graph TD
  subgraph "Evaluation Scenarios"
    A["ScenarioDefinition"] --> B["HarnessServer"]
  end
  subgraph "Code Entity Space"
    B --> C["evals/evals.test.ts"]
    C --> D["evals/runners/run-skill-bench.test.ts"]
  end
  D --> E["ScorersAndJudges"]
```
*Figure 1: Data flow bridging scenario definitions to evaluation execution code entities.*

Sources:
- `scripts/testing/vitest-shard-weights.json:7-8`

---

## Golden Redaction & Secret Scrubbing
Evaluation goldens and captured protocol logs often contain sensitive structures. The evals harness integrates with the core redaction modules `server/redact.ts` and `shared/redact.ts` to sanitize recorded payloads, stripping provider API keys, bearer tokens, and private key blocks while preserving data shape and length markers [server/redact.ts:1-48](), [shared/redact.ts:1-101]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["RawGoldenOutputs"] --> NL2["CapturedProtocolLogs"]
  end
  subgraph "Code Entity Space"
    NL1 --> RE["server/redact.ts"]
    NL2 --> RE
    RE --> SH["shared/redact.ts"]
    SH --> MASK["HELD_SECRET_MASK"]
  end
```
*Figure 2: Redaction pipeline mapping raw prompt/golden inputs to scrubbed code entities.*

Sources:
- `server/redact.ts:1-49`
- `shared/redact.ts:1-101`

---

## CI Integration & Scope Selection
Evaluations are integrated into GitHub Actions through `.github/workflows/ci.yml`, where `scripts/ci-scope.mjs` selects whether behavior evals execute based on modified path sets [,.github/workflows/ci.yml:1-119](), [scripts/ci-scope.mjs:1-37](). Changes under `evals/`, `server/`, or `shared/` trigger the `behavior-evals` validation check alongside Vitest shards [scripts/ci-scope.mjs:16-22]().

| CI Component | File Path | Role in Evals |
| --- | --- | --- |
| Workflow Definition | `.github/workflows/ci.yml` [,.github/workflows/ci.yml:1-47]() | Defines the concurrency and execution jobs including `behavior-evals`. |
| Scope Selector | `scripts/ci-scope.mjs` [scripts/ci-scope.mjs:16-22]() | Maps directory modifications to `behavior-evals` test inclusion. |
| Shard Weights | `scripts/testing/vitest-shard-weights.json` [scripts/testing/vitest-shard-weights.json:7-8]() | Allocates execution time weights for `evals/evals.test.ts` and skill-bench runners. |

Sources:
- `.github/workflows/ci.yml:1-119`
- `scripts/ci-scope.mjs:1-37`
- `scripts/testing/vitest-shard-weights.json:1-8`

---

# Page: Avatar & Mascot System

# Avatar & Mascot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)

</details>



The **SupaMaus** identity system provides each AI agent in OpenMausBot with a visual personality through the mascot geometry catalog, dynamic facial expressions, customizable color palettes, application skins, and cross-platform avatar rendering across web, iOS, and Android.

This is a parent page providing a high-level overview of the avatar and mascot subsystems. For detailed technical information, see the child pages:
- [Web Avatars & Mascot Geometry](#11.1) — covers `src/components/Avatar.tsx`, `BotProfileAvatarCard`, `mascot.ts`, mascot bodies, cursor avatars, and provider marks.
- [Mobile Avatar Rendering](#11.2) — covers iOS and Android avatar rendering implementations maintaining parity with the web mascot catalog.

---

## 11.1 Web Avatars & Mascot Geometry

The web frontend renders the SupaMaus mascot via `MausAvatar` [src/components/Avatar.tsx:101-122]() and `CursorAvatar` [src/components/Avatar.tsx:190-203](), incorporating multi-stop body gradients [src/components/Avatar.tsx:61-65]() and configurable states [src/lib/mascot.ts:9-11](). It supports interchangeable body silhouettes (`mascot-bodies.ts`) and profile cropping options [shared/bot-avatar.ts:17-19]().

For deep technical details, implementation specifics, and geometry catalog files, see [Web Avatars & Mascot Geometry](#11.1).

Sources:
- [src/components/Avatar.tsx:101-203]()
- [src/lib/mascot.ts:9-11]()
- [shared/bot-avatar.ts:17-19]()

---

## 11.2 Mobile Avatar Rendering

To maintain cross-platform parity with the web mascot catalog, the iOS and Android companion apps implement dedicated avatar rendering pipelines. These include SwiftUI components on iOS (`MausAvatar.swift`, `BotAvatarRendering`, `MausSilhouette`) and Kotlin/Compose image stores on Android (`AvatarImageStore`).

For platform-specific rendering details, see [Mobile Avatar Rendering](#11.2).

Sources:
- [src/components/Avatar.tsx:101-203]()
- [src/lib/mascot.ts:9-11]()

---

## The Palette & Expression Logic

Each bot is assigned a `MausColor` from a defined palette [src/lib/mascot.ts:51-64]() and a `MausState` derived dynamically via `stateForBot()` [src/lib/mascot.ts:153-196]() or manual overrides. Bot profile patches and avatar crop framing validation are governed by shared schemas [server/bot-profile.ts:37-77]() and [shared/bot-avatar.ts:54-59]().

| Color Name | Hex Value | Application |
| :--- | :--- | :--- |
| `green` | `#009957` | Default mascot color [src/lib/mascot.ts:52-52]() |
| `blue` | `#377FE6` | Secondary / System bots [src/lib/mascot.ts:53-53]() |
| `red` | `#D94B52` | Alert / Danger context [src/lib/mascot.ts:54-54]() |
| `orange` | `#E78531` | Warning / Attention [src/lib/mascot.ts:55-55]() |
| `purple` | `#8057C8` | Creative / Design [src/lib/mascot.ts:56-56]() |
| `chrome` | `#B3BAC4` | Polished steel finish [src/lib/mascot.ts:64-64]() |

Sources:
- [src/lib/mascot.ts:51-64]()
- [src/lib/mascot.ts:153-196]()
- [server/bot-profile.ts:37-77]()
- [shared/bot-avatar.ts:54-59]()

---

## Implementation Diagrams

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Mascot Identity and Color Palette"]
        NL2["Bot Profile Cropping and Framing"]
        NL3["Dynamic State Derivation"]
    end

    subgraph "CodeEntitySpace"
        CE1["MAUS_COLORS in src/lib/mascot.ts"]
        CE2["botAvatarCropSchema in shared/bot-avatar.ts"]
        CE3["stateForBot in src/lib/mascot.ts"]
        CE4["BotProfileAvatarCard in src/components/BotProfileAvatarCard.tsx"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE4
    NL3 --> CE3
```

Sources:
- [src/lib/mascot.ts:51-64]()
- [src/lib/mascot.ts:153-196]()
- [shared/bot-avatar.ts:17-19]()
- [src/components/BotProfileAvatarCard.tsx:23-33]()

### Avatar Subsystem Architecture Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLA["Avatar Rendering Pipeline"]
        NLB["Profile Validation & Parsing"]
    end

    subgraph "CodeEntitySpace"
        CEA["MausAvatarComponent in src/components/Avatar.tsx"]
        CEB["profilePatchSchema in server/bot-profile.ts"]
        CEC["botAvatarProfile in shared/bot-avatar.ts"]
    end

    NLA --> CEA
    NLB --> CEB
    NLB --> CEC
```

Sources:
- [src/components/Avatar.tsx:101-123]()
- [server/bot-profile.ts:37-77]()
- [shared/bot-avatar.ts:79-86]()

---

# Page: Web Avatars & Mascot Geometry

# Web Avatars & Mascot Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/chatgpt-plan.md](docs/verification/chatgpt-plan.md)
- [docs/verification/claude-account.md](docs/verification/claude-account.md)
- [docs/verification/engines-ui.md](docs/verification/engines-ui.md)
- [docs/verification/evidence/claude-account/confirmation.png](docs/verification/evidence/claude-account/confirmation.png)
- [scripts/verify-claude-account.ts](scripts/verify-claude-account.ts)
- [scripts/verify-engines-ui.ts](scripts/verify-engines-ui.ts)
- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [server/drivers/builtIn.ts](server/drivers/builtIn.ts)
- [server/drivers/grok.test.ts](server/drivers/grok.test.ts)
- [server/drivers/grok.ts](server/drivers/grok.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [shared/tool-scope-support.ts](shared/tool-scope-support.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/components/EngineLibrary.test.ts](src/components/EngineLibrary.test.ts)
- [src/components/EngineLibrary.tsx](src/components/EngineLibrary.tsx)
- [src/components/ProviderIcons.tsx](src/components/ProviderIcons.tsx)
- [src/components/SidebarBotMenu.tsx](src/components/SidebarBotMenu.tsx)
- [src/components/SidebarBotRead.test.ts](src/components/SidebarBotRead.test.ts)
- [src/components/provider-mark-fade.test.ts](src/components/provider-mark-fade.test.ts)
- [src/components/provider-mark-fade.ts](src/components/provider-mark-fade.ts)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)

</details>



## Purpose and Scope

This page documents the web avatar rendering engine, mascot geometry catalog, state-driven animations, profile avatar management workflows, and provider mark representation in OpenMausBot. The subsystem bridges the historical `MausAvatar` API with the Blob Studio-derived `CursorAvatar` architecture (`[src/components/CursorAvatar.tsx:1-48](), [src/components/Avatar.tsx:1-20]()`), providing animated, state-aware vector mascots, custom silhouettes, pointer-follow gaze dynamics, shared bot avatar cropping schemas (`[shared/bot-avatar.ts]()`), and brand/monochrome provider icon marks (`[src/components/ProviderIcons.tsx:1-62](), [src/components/provider-mark-fade.ts:1-18]()`).

Sources: `[src/components/Avatar.tsx:1-20]`, `[src/components/CursorAvatar.tsx:1-48]`, `[src/components/ProviderIcons.tsx:1-62]`, `[src/components/provider-mark-fade.ts:1-18]()`

---

## Mascot Geometry Catalog & Generation Pipeline

The mascot geometry system supports selectable body shapes per bot (`MASCOT_BODY_IDS`), synchronized across desktop and mobile platforms from a single solved source of truth. The catalog definitions are generated statically by build scripts and checked into shared code (`[shared/mascot-bodies.ts]()`).

### Shape Catalog and Clamped Scaling

The body shapes are parameterized variants of Blob Studio shape families, defined in shared configurations:
- `cursor`: Default silhouette, byte-identical to the original OpenMausBot outline (`[src/components/CursorAvatar.tsx:45-47]()`).
- Other shapes (`star`, `pumpkin`, `vampire`, `blob`, `circle`, `squircle`, `capsule`, `drop`, `shield`, `hexagon`, `diamond`, etc.) managed via `MASCOT_BODIES` (`[shared/mascot-bodies.ts]()`) and validated through `server/bot-profile.ts` (`[server/bot-profile.ts:13-13](), [server/bot-profile.test.ts:100-124]()`).

To prevent shapes from reading as entirely different characters due to varying interior volumes, the generator caps face scale uniformly across the catalog. The minimum solved scale across all shapes is enforced, ensuring roomier shapes receive more margin rather than a disproportionately larger face.

### Build Integration & Git Attributes

The TypeScript catalog is compiled and verified via build scripts and drift guards. To prevent platform line-ending translation issues from breaking drift guards, `.gitattributes` pins the generated file to LF line endings (`[.gitattributes:1-6]()`):
```text
shared/mascot-bodies.ts text eol=lf
```

```mermaid
graph TD
    GenScript["scripts/gen-mascot-bodies.ts"] -->|"Evaluates Absolute Cubics & SDF"| SharedBodies["shared/mascot-bodies.ts"]
    SharedBodies -->|"Supplies MASCOT_BODIES"| AvatarTs["src/components/Avatar.tsx"]
    SharedBodies -->|"Supplies MausBodies.swift"| iOSCore["ios/Sources/CompanionCore/MausBodies.swift"]
    SharedBodies -->|"Supplies MausBodies.kt"| AndroidCore["android/.../MausBodies.kt"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Mascot Shape Generation Pipeline from `scripts/gen-mascot-bodies.ts` to multi-platform target files (`shared/mascot-bodies.ts`).*

Sources: `[server/bot-profile.ts:13-13]`, `[server/bot-profile.test.ts:100-124]`, `[.gitattributes:1-6]()`

---

## Avatar Renderer & State Engine

The frontend avatar implementation (`[src/components/Avatar.tsx:101-123]()`) wraps `CursorAvatar` (`[src/components/CursorAvatar.tsx:1-48]()`) to maintain backward compatibility with the legacy `MausAvatar` component API while integrating newer behavioral states (`[src/lib/mascot.ts:9-12]()`).

### Component Props and Forwarding

`MausAvatarComponent` accepts properties defining color palettes, behavioral states, expressions, motions, and pointer tracking flags (`[src/components/Avatar.tsx:78-100]()`):
- `color`: Maps via `MAUS_COLORS` and `gradientFor()` into a three-stop body gradient (highlight, base, shadow) (`[src/components/Avatar.tsx:61-65]`, `[src/lib/mascot.ts:51-65]()`).
- `state`: Drives expression pools, blinking cadences, and background motion via `CURSOR_STATES` (`[src/lib/mascot.ts:9-12]()`).
- `motion`: One-shot animations (e.g., `arrive`, `switch`, `celebrate`) that temporarily override the baseline state via `MOTION_FACE` and reset after `MOTION_FACE_MS` (1400ms) (`[src/components/Avatar.tsx:31-47]()`).

### Pointer-Follow Gaze Mechanics

When `trackPointer` is enabled, pointer coordinates within the bounding rectangle are normalized to a `-1..1` range and combined with authored gaze offsets (`[src/components/Avatar.tsx:172-183]()`):
```ts
const onPointerMove = (event: ReactPointerEvent<HTMLSpanElement>) => {
  if (!trackPointer || !animated) return;
  const rect = event.currentTarget.getBoundingClientRect();
  setPointer({
    x: Math.max(-1, Math.min(1, ((event.clientX - rect.left) / rect.width) * 2 - 1)) * range,
    y: Math.max(-1, Math.min(1, ((event.clientY - rect.top) / rect.height) * 2 - 1)) * range,
  });
};
```

```mermaid
graph TD
    Props["MausAvatarProps"] -->|"Selects Silhouette"| Silhouette["MASCOT_BODIES[bodyId]"]
    Props -->|"Derives Gradient"| Grad["gradientFor(color)"]
    Props -->|"Triggers One-Shot"| Motion["MOTION_FACE[motion]"]
    Motion -->|"Overrides State"| CursorAv["CursorAvatar"]
    Silhouette --> CursorAv
    Grad --> CursorAv
    Pointer["PointerEvent"] -->|"Calculates Gaze Offset"| CursorAv

    classDef default stroke:#000,fill:none;
```
*Figure 2: Avatar Renderer property flow, mapping `MausAvatarProps` through `gradientFor()` and `MOTION_FACE` into `CursorAvatar` (`[src/components/Avatar.tsx:101-203]()`).*

Sources: `[src/components/Avatar.tsx:31-203]`, `[src/lib/mascot.ts:9-65]()`

---

## Bot Profile Avatar Card & Management

The `BotProfileAvatarCard` component (`[src/components/BotProfileAvatarCard.tsx:23-35]()`) provides an administrative card for editing a bot's visual presentation, uploading custom images, picking mascot face colors (`[src/components/MascotFaceColorPicker.tsx]()`), or choosing shapes and expressions (`[src/components/BotProfileAvatarCard.tsx:97-160]()`).

### Profile Patch Validation & Bot-Avatar Shared Schema

Incoming profile modifications are validated via `profilePatchSchema` in `server/bot-profile.ts` (`[server/bot-profile.ts:37-77]()`), which enforces constraints on `avatarZoom`, `avatarFocusX/Y`, `mascotBody`, and `mascotFaceColor`:
```ts
export const profilePatchSchema = z.object({
  avatarZoom: z.number().finite().min(AVATAR_ZOOM_MIN).max(AVATAR_ZOOM_MAX).optional(),
  avatarFocusX: z.number().finite().min(0).max(1).optional(),
  avatarFocusY: z.number().finite().min(0).max(1).optional(),
  mascotBody: botBodySchema.optional(),
  mascotFaceColor: mascotFaceColorSchema.nullable().optional(),
  // ...
});
```
`parseBotProfilePatch` handles normalization, strict property checking (`[server/bot-profile.test.ts:5-40]()`), and shared bot avatar geometry constraints defined in `shared/bot-avatar.ts` before updating `BotRecord` instances (`[server/bot-profile.ts:108-134]()`).

Sources: `[src/components/BotProfileAvatarCard.tsx:23-160]`, `[server/bot-profile.ts:1-134]`, `[server/bot-profile.test.ts:5-40]()`

---

## Provider Marks & Tone Fading

OpenMausBot includes specialized visual marks for various AI providers and underlying engines (`[src/components/ProviderIcons.tsx:1-62]()`). These marks support both brand-colored rendering and monochrome adaptations governed by `providerMarkTone()` and `FADED_PROVIDER_MARK` (`[src/components/provider-mark-fade.ts:1-18]()`):
- `brand`: Retains provider brand colors with standard opacity transitions.
- `mono`: Adapts to theme ink variables (`--color-ink-tertiary`) until hovered or focused.

Sources: `[src/components/ProviderIcons.tsx:1-62]`, `[src/components/provider-mark-fade.ts:1-18]()`

---

# Page: Mobile Avatar Rendering

# Mobile Avatar Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope
This page details the implementation of the avatar and mascot rendering subsystems across the OpenMausBot mobile companion apps (iOS and Android). The mobile renderer maintains feature parity with the web mascot catalog (`src/components/Avatar.tsx` and `shared/mascot-bodies.ts`) while handling platform-specific constraints such as memory bounding, 30fps canvas frame loops, multi-frame animated image decoding via `ImageIO`, and deterministic fallback resolution for missing or corrupted attachments.

---

## 1. Mascot Geometry & Face Engine (`MausAvatar`)

The mobile client draws the bot's face and body using a port of the desktop mascot geometry and face engine. The body catalog and silhouette parser reside in `CompanionCore.MausSilhouette`, ensuring that the iOS app and the desktop web frontend share identical vector geometry without layout drift [ios/App/MausAvatar.swift:1-12]().

### Implementation Mechanics
* **`MausAvatar` View**: Renders the mascot inside a SwiftUI `Canvas` driven by a `TimelineView` operating at a 30fps animation interval (`1.0 / 30.0`) [ios/App/MausAvatar.swift:85-99](). Animation is strictly opt-in (`animated: true`) and automatically pauses when the application enters the background or when `accessibilityReduceMotion` is enabled [ios/App/MausAvatar.swift:81-88]().
* **`MausFaceEngine`**: Manages the 25 distinct expressions, procedural blinking, gaze tracking, spring-based morphing between eyes/mouth rings, and state-specific body motions (bob, sway, breathing) [ios/App/MausAvatar.swift:60-64, 126-156]().
* **`MausFaceStill`**: Provides a static snapshot representation for contexts where the 30fps canvas engine cannot run, such as widgets or notifications [ios/App/MausAvatar.swift:104-122]().

```mermaid
graph TD
    UI["MausAvatarView"] --> TV["TimelineView.animation(30fps)"]
    TV --> CNV["Canvas Context"]
    CNV --> ENG["MausFaceEngine.step()"]
    ENG --> MRO["Spring Morph & Blink State"]
    MRO --> DRW["MausSilhouette.draw()"]
    DRW --> BOD["Catalog Geometry (shared/mascot-bodies.ts)"]

    subgraph "Code Entity Space"
      UI
      TV
      CNV
      ENG
      MRO
      DRW
      BOD
    end

    style UI fill:none,stroke:#333,stroke-width:2px
    style TV fill:none,stroke:#333,stroke-width:2px
    style CNV fill:none,stroke:#333,stroke-width:2px
    style ENG fill:none,stroke:#333,stroke-width:2px
    style MRO fill:none,stroke:#333,stroke-width:2px
    style DRW fill:none,stroke:#333,stroke-width:2px
    style BOD fill:none,stroke:#333,stroke-width:2px
```
Sources: [ios/App/MausAvatar.swift:1-156](), [ios/App/MausFaceData.swift:1-57]()

---

## 2. Avatar Outcome Resolution (`BotAvatarRendering`)

To decouple rendering decisions from UI side effects, avatar determination is governed by pure functions in `CompanionCore.BotAvatarOutcome` [ios/Sources/CompanionCore/BotAvatarRendering.swift:1-21]().

### Resolution Logic
A bot's avatar resolves to one of two outcomes:
1. **`.flatImage`**: An uploaded profile image cropped to a circle, rounded rectangle, or square [ios/Sources/CompanionCore/BotAvatarRendering.swift:14-17]().
2. **`.gradientMascot`**: The vector mascot rendered in the bot's designated color gradient. This serves as the mandatory deterministic fallback for missing URLs, in-flight loads, or decode failures [ios/Sources/CompanionCore/BotAvatarRendering.swift:18-21]().

The pure function `resolveBotAvatarOutcome` evaluates these rules [ios/Sources/CompanionCore/BotAvatarRendering.swift:37-48]():
```swift
public func resolveBotAvatarOutcome(
    crop: AvatarCrop,
    hasUrl: Bool,
    imageDecoded: Bool,
    failed: Bool
) -> BotAvatarOutcome {
    guard hasUrl, crop != .mascot else { return .gradientMascot }
    guard imageDecoded, !failed else { return .gradientMascot }
    return .flatImage
}
```
Furthermore, `AvatarCrop.afterGenerating(cropAtStart:latestCrop:serverCrop:)` governs how newly generated avatars adopt server-assigned crops (`.circle` for mascot bots) while respecting user overrides made mid-flight [ios/Sources/CompanionCore/BotAvatarRendering.swift:50-72](). These rules are fully verified via unit tests in `BotAvatarRenderingTests.swift` [ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift:1-82]().

Sources: [ios/Sources/CompanionCore/BotAvatarRendering.swift:1-73](), [ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift:1-82]()

---

## 3. Animated Image Decoding Pipeline (`AnimatedImage`)

Because standard `UIImage(data:)` loads only the first frame of multi-frame attachments (such as animated GIFs or WebPs), the mobile core includes `AnimatedImageDecoder` utilizing `ImageIO` to parse and decode animation loops [ios/Sources/CompanionCore/AnimatedImage.swift:1-64]().

### Key Processing Steps
* **Source Bounding**: Enforces a source frame limit (`sourceFrameLimit = 240`) and expanded frame limit (`expandedFrameLimit = 600`) to prevent memory exhaustion from hostile attachments [ios/Sources/CompanionCore/AnimatedImage.swift:40-44]().
* **Pixel Budgeting**: Downsamples each frame to `maximumFramePixelSize = 256` while normalizing EXIF orientation via `ImageIO` thumbnail options [ios/Sources/CompanionCore/AnimatedImage.swift:45-91]().
* **Uniform Tick Expansion**: Flattens variable per-frame delays onto a uniform tick (derived from the shortest delay present) by repeating frames that are held longer [ios/Sources/CompanionCore/AnimatedImage.swift:98-126]().
* **Playback Integration**: In `BotAvatarView`, decoded animated images are bridged to UIKit via `AnimatedAttachmentView`, which wraps a `UIImageView` configured to loop animation frames [ios/App/BotAvatarView.swift:59-134]().

```mermaid
graph TD
    DAT["Data Payload"] --> LDP["CGImageSourceCreateWithData"]
    LDP --> CHK{"Frame Count > 1?"}
    CHK -->|No| STY["Return nil (Static Image)"]
    CHK -->|Yes| THM["CGImageSourceCreateThumbnailAtIndex"]
    THM --> EXT["AnimatedImageDecoder.expand()"]
    EXT --> TCK["Uniform Tick Normalization"]
    TCK --> RES["AnimatedImage Struct"]
    RES --> UIV["AnimatedAttachmentView (UIImageView)"]

    subgraph "Code Entity Space"
      DAT
      LDP
      CHK
      STY
      THM
      EXT
      TCK
      RES
      UIV
    end

    style DAT fill:none,stroke:#333,stroke-width:2px
    style LDP fill:none,stroke:#333,stroke-width:2px
    style CHK fill:none,stroke:#333,stroke-width:2px
    style STY fill:none,stroke:#333,stroke-width:2px
    style THM fill:none,stroke:#333,stroke-width:2px
    style EXT fill:none,stroke:#333,stroke-width:2px
    style TCK fill:none,stroke:#333,stroke-width:2px
    style RES fill:none,stroke:#333,stroke-width:2px
    style UIV fill:none,stroke:#333,stroke-width:2px
```
Sources: [ios/Sources/CompanionCore/AnimatedImage.swift:1-148](), [ios/App/BotAvatarView.swift:59-134]()

---

## 4. Android Avatar Storage & Caching (`AvatarImageStore`)

On the Android companion client, authenticated avatar downloads, byte caching, and bitmap decodes are managed by `AvatarImageStore` [android/app/src/main/kotlin/com/openmausbot/companion/avatar/AvatarImageStore.kt:20-61]().

### Architecture & Safety Guarantees
* **Memory Boundedness**: Utilizes `BoundedCostCache` for both encoded raw bytes and decoded bitmaps (`Android Bitmap`), enforcing strict entry count and byte consumption ceilings to accommodate large user uploads [android/app/src/main/kotlin/com/openmausbot/companion/avatar/AvatarImageStore.kt:47-56]().
* **In-Flight Request Deduplication**: Employs a concurrency `Mutex` and linked hash map (`inflight`) to ensure concurrent first renders of identical avatar paths share a single network fetch or decode operation [android/app/src/main/kotlin/com/openmausbot/companion/avatar/AvatarImageStore.kt:57-104]().
* **Security**: Enforces a strict memory-only policy; attachment bytes, session bearer tokens, and signed URLs are never written to local disk storage [android/app/src/main/kotlin/com/openmausbot/companion/avatar/AvatarImageStore.kt:35-38]().

Sources: [android/app/src/main/kotlin/com/openmausbot/companion/avatar/AvatarImageStore.kt:1-410]()

---

# Page: Build, Packaging & Distribution

# Build, Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



This page provides a high-level overview of the production pipeline for OpenMausBot, covering TypeScript, Swift, and Vite compilation, native staging across macOS, Windows, and Linux, and release distribution channels. 

For comprehensive details on specific sub-topics, follow the child page links below:
- [Native Staging & electron-builder](#12.1) — prepare-cua(.win).mjs, prepare-cloudflared, prepare-browser, after-pack/mac-thin hooks, electron-builder.yml targets, ASAR/extraResources, Linux package verification.
- [CI/CD & Release Workflows](#12.2) — .github/workflows ci.yml scoping and shard weights, release.yml, package-win/linux, npm-package.yml, docker.yml; smoke scripts and docs/releasing.md.
- [Auto-Update System](#12.3) — electron/updater.mjs, updater-coordinator, vendored electron-updater, UpdateBanner/UpdateIndicator, blockmap/mac feed regeneration, AppImage patching, update errors, updates consent.
- [Documentation Site (apps/docs)](#12.4) — Next.js/Fumadocs site in apps/docs: content structure (getting-started, providers, computers, features, self-hosting, mobile, changelog), build and deploy.

---

## 1. Pipeline Overview & Staging Architecture

The build process is orchestrated through tasks defined in `package.json` [package.json:23-84](). It compiles the frontend React SPA via Vite, compiles the Node.js harness server using `esbuild` [scripts/bundle-server.mjs:66-83](), and builds native binaries (such as the Swift speech helper [electron/build-speech-helper.mjs]() and cloudflared connectors [scripts/prepare-cloudflared.mjs:1-63]()) before assembling them via `electron-builder` [electron-builder.yml:1-168]().

Title: Pipeline Staging and Bundling Architecture
```mermaid
graph TD
    subgraph "Build Pipeline Tasks"
      PKG["package.json"] -->|pnpm build| VITE["vite build"]
      PKG -->|pnpm build:server| BND["scripts/bundle-server.mjs"]
      PKG -->|pnpm build:cloudflared| CLF["scripts/prepare-cloudflared.mjs"]
      PKG -->|pnpm build:cua| CUA["scripts/prepare-cua.mjs"]
    end
    subgraph "Packaging Engine"
      CUA --> EB["electron-builder.yml"]
      CLF --> EB
      BND --> EB
      EB -->|afterPack| AFT["scripts/after-pack.mjs"]
    end
```
*Sources:* [package.json:23-84](), [scripts/bundle-server.mjs:66-83](), [electron-builder.yml:27-33](), [scripts/prepare-cloudflared.mjs:1-63]()

For complete details on native tool staging, ASAR resource mapping, and permission hooks, see [Native Staging & electron-builder](#12.1).

---

## 2. CI/CD & Release Workflows

Automated verification and packaging are driven by GitHub Actions workflows. The CI pipeline validates type safety, runs unit and integration tests, and verifies packaging scripts on clean runners [CONTRIBUTING.md:25-40](). Release workflows assemble platform-specific bundles (`.dmg`, `.zip`, `.exe`, `.AppImage`, and `.deb`) and execute verification scripts to ensure SBOM and permission compliance [build/linux-after-install.sh:1-38]().

Title: CI/CD Pipeline and Execution Flows
```mermaid
graph TD
    subgraph "Workflows"
      W1[".github/workflows/ci.yml"] --> S1["pnpm typecheck"]
      W1 --> S2["pnpm test"]
      W2[".github/workflows/release.yml"] --> S3["pnpm package:mac"]
      W2 --> S4["pnpm package:win"]
      W3[".github/workflows/docker.yml"] --> S5["build-server"]
    end
```
*Sources:* [package.json:41-43](), [CONTRIBUTING.md:25-40]()

For complete details on workflow definitions, smoke tests, and release documentation, see [CI/CD & Release Workflows](#12.2).

---

## 3. Auto-Update System

OpenMausBot utilizes `electron-updater` alongside custom companion scripts to handle seamless in-app background updates. Because notarization and code signing can modify binary signatures, post-build feed regeneration ensures checksum consistency across platforms. Differential update blockmaps are managed to optimize bandwidth.

*Sources:* [electron-builder.yml:9-20]()

For details on the updater coordinator, blockmap generation, and AppImage patching, see [Auto-Update System](#12.3).

---

## 4. Documentation Site (`apps/docs`)

The project documentation site is built as a self-contained Next.js application leveraging Fumadocs (`apps/docs`). It houses guides for getting-started, providers, computers, features, self-hosting, mobile companions, and the release changelog.

*Sources:* [package.json:30-32](), [pnpm-lock.yaml:127-184]()

For details on the content structure, build pipeline, and preview deployment, see [Documentation Site (apps/docs)](#12.4).

---

# Page: Native Staging & electron-builder

# Native Staging & electron-builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-linux.yml](.github/workflows/package-linux.yml)
- [.github/workflows/package-win.yml](.github/workflows/package-win.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/cua-launch.test.mjs](electron/cua-launch.test.mjs)
- [electron/cua-restart.mjs](electron/cua-restart.mjs)
- [electron/cua-restart.test.mjs](electron/cua-restart.test.mjs)
- [electron/cua-windows-isolation.test.mjs](electron/cua-windows-isolation.test.mjs)
- [electron/data-dir-lease.d.mts](electron/data-dir-lease.d.mts)
- [electron/data-dir-lease.mjs](electron/data-dir-lease.mjs)
- [electron/data-dir-lease.node-test.mjs](electron/data-dir-lease.node-test.mjs)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/after-pack.mjs](scripts/after-pack.mjs)
- [scripts/after-pack.test.mjs](scripts/after-pack.test.mjs)
- [scripts/bundle-server.mjs](scripts/bundle-server.mjs)
- [scripts/cua-windows-background.mjs](scripts/cua-windows-background.mjs)
- [scripts/cua-windows-background.test.mjs](scripts/cua-windows-background.test.mjs)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/mac-thin.mjs](scripts/mac-thin.mjs)
- [scripts/mac-thin.test.mjs](scripts/mac-thin.test.mjs)
- [scripts/prepare-cloudflared.mjs](scripts/prepare-cloudflared.mjs)
- [scripts/prepare-cloudflared.test.mjs](scripts/prepare-cloudflared.test.mjs)
- [scripts/prepare-cua-win.mjs](scripts/prepare-cua-win.mjs)
- [scripts/prepare-cua.mjs](scripts/prepare-cua.mjs)
- [scripts/smoke-cua-win-embedded.mjs](scripts/smoke-cua-win-embedded.mjs)
- [scripts/smoke-packaged-server.mjs](scripts/smoke-packaged-server.mjs)
- [scripts/testing/cloudflared-pins.test.ts](scripts/testing/cloudflared-pins.test.ts)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [scripts/verify-linux-package.mjs](scripts/verify-linux-package.mjs)
- [server/data-dir-lease.test.ts](server/data-dir-lease.test.ts)
- [server/data-dir-lease.ts](server/data-dir-lease.ts)
- [server/proxy-paths.ts](server/proxy-paths.ts)
- [src/components/MacLocalControl.test.ts](src/components/MacLocalControl.test.ts)
- [src/components/MacLocalControl.tsx](src/components/MacLocalControl.tsx)
- [third_party/cloudflared/README.md](third_party/cloudflared/README.md)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



## Purpose and Scope

This page details the production packaging pipeline, native staging routines, and distribution configuration for OpenMausBot. The desktop build integrates an Electron main process shell, a Vite-bundled React frontend (`dist/`), a compiled Node.js harness server (`dist-server/`), a companion sidecar (`dist-companion/`), and platform-specific native binaries including the CUA computer-use driver, Cloudflare tunneling tools (`cloudflared`), browser automation engines, and macOS speech recognition helpers. Packaging and cross-platform compilation are orchestrated by `electron-builder` guided by `electron-builder.yml`, custom staging scripts in `scripts/`, and security verification hooks in `scripts/after-pack.mjs`.

Sources: `package.json:72-76]`, `electron-builder.yml:1-33`

---

## 1. Electron Builder Configuration (`electron-builder.yml`)

The desktop application's production packaging specification is defined in `electron-builder.yml`. It handles target generation across macOS (`dmg`, `zip`), Windows (`nsis`, `zip`), and Linux (`AppImage`, `deb`).

Key configuration facets include:
* **ASAR Packaging**: Enforces `asar: true` for core application code while isolating native binaries and heavy runtimes into `extraResources` [electron-builder.yml:34-51] so they remain accessible as loose files on disk for node require paths and subprocess spawning.
* **Extra Resources (`extraResources`)**: Maps pre-staged binaries, licensing notices, static assets, and runtime dependencies directly into the application's resource bundle [electron-builder.yml:52-94].
* **Notarization and Updates**: Configures public GitHub release publishing channels (`owner: milind-soni`, `repo: OpenMausBot`) and enables macOS hardened runtime entitlements and sandbox rules [electron-builder.yml:9-20, 107-110].
* **After-Pack Hook**: Registers `scripts/after-pack.mjs` via `afterPack` to execute permission normalization and resource verification immediately after electron-builder copies files into the target application bundle [electron-builder.yml:25-27].

Sources: `electron-builder.yml:1-167`

---

## 2. Native Staging Architecture & Scripts

Because several native modules, addons, and external CLI tools cannot be bundled directly inside standard `node_modules` or packed into the read-only ASAR archive, custom preparation scripts stage these assets into `dist-native/` prior to invoking `electron-builder`.

### Staging Modules & Runtimes
* **CUA Driver Staging (`prepare-cua.mjs` & `prepare-cua-win.mjs`)**: Validates or downloads version-pinned `cua-driver` binaries, verifies their SHA256 checksums, and copies architecture-specific native SDK libraries into separate staging directories (`dist-native/${arch}/`) [scripts/prepare-cua.mjs:1-147, electron-builder.yml:115-121].
* **Cloudflare Tunnel Staging (`prepare-cloudflared.mjs`)**: Fetches platform-specific `cloudflared` executables, validates their binary executable headers via `executableTarget()`, and stages them for packaging [scripts/after-pack.mjs:31-60].
* **Browser Engine Bundling (`prepare-browser.mjs`)**: Downloads and verifies targeted browser runtime distributions for CDP/Chrome launch capabilities, ensuring compatibility across macOS and Linux/Windows environments [scripts/after-pack.mjs:120-131].
* **DuckDB & Native Addons (`prepare-duckdb.mjs`)**: Pins and stages native database addons and SQLite/DuckDB bindings into `duckdb/node_modules` inside `extraResources` [electron-builder.yml:126-132, scripts/after-pack.mjs:76-88].
* **Speech Helper Bundle (`build-speech-helper.mjs`)**: Compiles a universal Swift binary (`speech-helper`) targeting `arm64` and `x86_64` using `swiftc` and `lipo`, wrapping it inside an application bundle (`OpenMausBot Speech.app`) with correct TCC usage descriptions [electron/build-speech-helper.mjs:1-63, electron-builder.yml:112-114].

Sources: `package.json:57-76]`, `electron-builder.yml:52-137]`, `scripts/after-pack.mjs:31-134`

---

## 3. Post-Pack Hooks & Permissions Verification

To guarantee that packaged distributions satisfy strict platform security models and filesystem permissions, OpenMausBot executes rigorous post-processing and integrity validation steps.

### The `afterPack` Hook (`after-pack.mjs`)
`electron-builder` normalizes copied resource directories to group-writable permissions (`0775`), which violates security boundaries for root-owned files on Linux systems. 
* The exported function `afterPack(context)` resolves the resource directory via `context.packager.getResourcesDir()` or platform-specific paths [scripts/after-pack.mjs:113-118].
* It invokes `validateCloudflared()` to check executable targets and licenses [scripts/after-pack.mjs:31-71], `validateDuckdb()` to verify native database modules [scripts/after-pack.mjs:76-88], `thinMacPlatformTools()` to trim universal Mach-O binaries on macOS [scripts/after-pack.mjs:93-107], and applies strict filesystem modes (`0755` for executables/directories, `0644` for files) on Linux CUA components [scripts/after-pack.mjs:135-149].

### Linux Package Verification (`verify-linux-package.mjs`)
* Validates generated `.deb` and `AppImage` artifacts.
* Inspects `package-type` resource markers to ensure correct updater routing (`DebUpdater` vs `AppImageUpdater`) [scripts/verify-linux-package.mjs:56-69].
* Evaluates Software Bill of Materials (SBOM) compliance, verifying crate counts, third-party dependency groupings, and font metadata [scripts/verify-linux-package.mjs:120-178].

Sources: `scripts/after-pack.mjs:1-150]`, `scripts/verify-linux-package.mjs:1-179`

---

## 4. Code Entity Mapping & Build Flows

The following diagrams bridge the high-level build targets and packaging processes to their concrete script implementations and code entities within the codebase.

Title: "BuildPipelineCodeEntityMapping"
```mermaid
graph TD
    PackageJSON["package.json"] -->|Triggers| PrepareCmd["pnpm package:prepare"]
    PrepareCmd -->|Executes| StagingScript["scripts/prepare-cua.mjs"]
    PrepareCmd -->|Executes| BrowserScript["scripts/prepare-browser.mjs"]
    PrepareCmd -->|Executes| DuckdbScript["scripts/prepare-duckdb.mjs"]
    PrepareCmd -->|Executes| CloudflaredScript["scripts/prepare-cloudflared.mjs"]
    
    StagingScript --> DistNative["dist-native/"]
    BrowserScript --> DistNative
    DuckdbScript --> DistNative
    CloudflaredScript --> DistNative
    
    DistNative --> BuilderConfig["electron-builder.yml"]
    BuilderConfig -->|Invokes| ElectronBuilder["electron-builder"]
    ElectronBuilder -->|Triggers Hook| AfterPack["scripts/after-pack.mjs"]
    AfterPack -->|Validates| VerifyLinux["scripts/verify-linux-package.mjs"]
```
Sources: `package.json:57-76]`, `electron-builder.yml:25-33]`, `scripts/after-pack.mjs:113-150]`, `scripts/verify-linux-package.mjs:1-40`

Title: "AfterPackAndStagingValidationFlow"
```mermaid
graph TD
    Context["afterPack(context)"] -->|Resolves Resources| GetRes["packager.getResourcesDir()"]
    GetRes --> ValCloud["validateCloudflared()"]
    GetRes --> ValBrowser["verifyBrowserBundle()"]
    GetRes --> ValDuck["validateDuckdb()"]
    GetRes --> ThinTools["thinMacPlatformTools()"]
    
    ValCloud -->|Checks Executable| CloudExec["cloudflared"]
    ValBrowser -->|Verifies Manifest| BrowserBundle["browser-engine"]
    ValDuck -->|Inspects Bindings| DuckTree["duckdb/node_modules"]
    ThinTools -->|Lipo Mach-O| PlatformTools["android-platform-tools"]
    
    Context -->|Platform Check| LinuxCheck{Is Linux?}
    LinuxCheck -->|Yes| CuaPerms["Verify cua-linux-x64 Permissions (0755/0644)"]
    LinuxCheck -->|No| EndProcess["Complete Packaging"]
    CuaPerms --> EndProcess
```
Sources: `scripts/after-pack.mjs:31-150]`, `electron-builder.yml:25-27`

---

# Page: CI/CD & Release Workflows

# CI/CD & Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package-linux.yml](.github/workflows/package-linux.yml)
- [.github/workflows/package-win.yml](.github/workflows/package-win.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/ci.md](docs/ci.md)
- [docs/releasing.md](docs/releasing.md)
- [scripts/after-pack.mjs](scripts/after-pack.mjs)
- [scripts/after-pack.test.mjs](scripts/after-pack.test.mjs)
- [scripts/bundle-server.mjs](scripts/bundle-server.mjs)
- [scripts/ci-linux-lanes.mjs](scripts/ci-linux-lanes.mjs)
- [scripts/ci-linux-lanes.test.ts](scripts/ci-linux-lanes.test.ts)
- [scripts/ci-scope.mjs](scripts/ci-scope.mjs)
- [scripts/ci-scope.test.ts](scripts/ci-scope.test.ts)
- [scripts/ci-workflow.test.ts](scripts/ci-workflow.test.ts)
- [scripts/mac-thin.mjs](scripts/mac-thin.mjs)
- [scripts/mac-thin.test.mjs](scripts/mac-thin.test.mjs)
- [scripts/prepare-cloudflared.mjs](scripts/prepare-cloudflared.mjs)
- [scripts/prepare-cloudflared.test.mjs](scripts/prepare-cloudflared.test.mjs)
- [scripts/release-ci.mjs](scripts/release-ci.mjs)
- [scripts/release-ci.test.ts](scripts/release-ci.test.ts)
- [scripts/smoke-packaged-server.mjs](scripts/smoke-packaged-server.mjs)
- [scripts/testing/cloudflared-pins.test.ts](scripts/testing/cloudflared-pins.test.ts)
- [scripts/testing/duration-sequencer.test.ts](scripts/testing/duration-sequencer.test.ts)
- [scripts/testing/duration-sequencer.ts](scripts/testing/duration-sequencer.ts)
- [scripts/testing/github-expression.ts](scripts/testing/github-expression.ts)
- [scripts/testing/host-e2e.test.ts](scripts/testing/host-e2e.test.ts)
- [scripts/testing/update-shard-weights.mjs](scripts/testing/update-shard-weights.mjs)
- [scripts/testing/vitest-shard-weights.json](scripts/testing/vitest-shard-weights.json)
- [scripts/verify-linux-package.mjs](scripts/verify-linux-package.mjs)
- [server/proxy-paths.ts](server/proxy-paths.ts)
- [server/testing/host-timeout.ts](server/testing/host-timeout.ts)
- [third_party/cloudflared/README.md](third_party/cloudflared/README.md)
- [vite.config.ts](vite.config.ts)

</details>



OpenMausBot implements a multi-layered CI/CD and packaging pipeline designed to guarantee cross-platform stability across macOS, Windows, and Linux. The release architecture enforces strict gating, signature verification, zero-`node_modules` standalone server smoke tests, and container isolation proofs before any asset is published.

## 1. Main CI Pipeline (`ci.yml`) & Scoping (`ci-scope.mjs`)

The primary continuous integration workflow defined in `[.github/workflows/ci.yml:9-27]()` handles static analysis, sharded test suites, and platform-specific smoke tests. To prevent slow runners from hitting job caps and to isolate failures, change detection and job scoping are dynamically computed by `[scripts/ci-scope.mjs:1-40]()`.

*   `static`: Runs on `ubuntu-latest` (or `boat-xlarge` when `BOAT_CI` is enabled) and executes locale validation, linting, and CI-selection tests `[/.github/workflows/ci.yml:51-112]()`. It outputs selected job IDs, Vitest matrices, and OS targets `[/.github/workflows/ci.yml:72-76]()`.
*   `vitest`: Shards the Vitest test suite using duration-based sequencing (`DurationSequencer` in `[scripts/testing/duration-sequencer.ts:1-1]()`) across matrices defined in `[scripts/ci-scope.mjs:49-150]()` and `[vite.config.ts:55-73]()`.
*   `packaged-server`: Builds the server and runs `pnpm test:packaged-server` (`[scripts/smoke-packaged-server.mjs:1-160]()`) to verify zero-`node_modules` execution across platforms `[/.github/workflows/ci.yml:107]()`.

```mermaid
graph TD
    Trigger["workflow_dispatch / push / pull_request / merge_group"] --> StaticJob["static job [.github/workflows/ci.yml:51]"]
    StaticJob --> ScopeScript["scripts/ci-scope.mjs execute areaOf & selectCiScope"]
    ScopeScript --> SelectJobs["Outputs selectable checks: SELECTABLE_JOBS"]
    SelectJobs --> VitestMatrix["vitest matrix [scripts/ci-scope.mjs:10]"]
    SelectJobs --> PackagedServer["packaged-server [scripts/smoke-packaged-server.mjs:1]"]
    VitestMatrix --> Gate["CI Gate [.github/workflows/ci.yml]"]
    PackagedServer --> Gate

    subgraph "Code Entity Mapping"
    ScopeScript -.->|Evaluates files| AreaChecks["AREA_CHECKS [scripts/ci-scope.mjs:25]"]
    VitestMatrix -.->|Sequences by duration| Seq["DurationSequencer [scripts/testing/duration-sequencer.ts]"]
    end
```
Sources: `[/.github/workflows/ci.yml:1-119]`, `[scripts/ci-scope.mjs:1-40]`, `[scripts/testing/duration-sequencer.ts:1]`, `[docs/ci.md:1-100]`

## 2. Release & Packaging Architecture (`release.yml`)

Releases are orchestrated via `[.github/workflows/release.yml:23-158]()`. The workflow ensures atomic releases from a single commit, prevents overwriting published canonical or legacy mirror releases, and executes strict post-packaging verification gates.

### Release Validation Gates & Flow
1.  **Pin Release Commit**: The `prepare` job checks version bumps in `package.json` and guards against overwriting existing canonical or legacy mirror releases on `milind-soni/openmausbot-releases` `[.github/workflows/release.yml:52-106]()`.
2.  **CI Validation**: The `ci` job waits for a passing `ci.yml` run on the pinned commit, utilizing `[scripts/release-ci.mjs:1-1]()` if necessary to evaluate tests on a temporary branch `[.github/workflows/release.yml:108-147]()`.
3.  **macOS Packaging**: Runs on `macos-15`, producing signed, notarized, and stapled builds `[.github/workflows/release.yml:148-158]()`.

```mermaid
graph TD
    TriggerRelease["workflow_dispatch / push package.json"] --> PrepareJob["prepare job [.github/workflows/release.yml:52]"]
    PrepareJob --> CheckVersion["Verify package.json version bump & no tag collision"]
    CheckVersion --> CiJob["ci job [.github/workflows/release.yml:108]"]
    CiJob --> RunReleaseCi["scripts/release-ci.mjs wait for commit verdict"]
    RunReleaseCi --> MacJob["mac job macos-15 [.github/workflows/release.yml:148]"]

    subgraph "Code Entity Mapping"
    PrepareJob -.->|Reads version| PkgJson["package.json version"]
    CiJob -.->|Validates CI status| ReleaseCi["scripts/release-ci.mjs"]
    end
```
Sources: `[.github/workflows/release.yml:1-158]`, `[docs/releasing.md:1-141]`, `[scripts/release-ci.mjs:1]`

## 3. Platform-Specific Packaging Workflows

Platform-specific workflows build native installers and run deep container/host smokes.

### Windows Packaging (`package-win.yml`)
`[.github/workflows/package-win.yml:1-135]()` runs on `windows-latest` to produce the NSIS installer. It exercises:
*   `pnpm package:win` to generate the unpacked bundle after cleaning `dist/`, `dist-server/`, and `release/` `[.github/workflows/package-win.yml:45-48]()`.
*   `scripts/smoke-browser-bundle.mjs` to verify the bundled browser engine with an empty home directory `[.github/workflows/package-win.yml:49-50]()`.
*   Packaged server smoke tests pointing `OMB_SMOKE_DIST` to `release/win-unpacked/resources/server` via `[scripts/smoke-packaged-server.mjs:1-160]()` `[.github/workflows/package-win.yml:51-54]()`.
*   Integrity checks ensuring `cloudflared.exe` matches its pinned SHA-256 hash and version string from `[scripts/prepare-cloudflared.mjs:1-1]()` `[.github/workflows/package-win.yml:78-91]()`.

Sources: `[.github/workflows/package-win.yml:1-135]`, `[scripts/smoke-packaged-server.mjs:1-160]`

## 4. NPM Package & Docker Distribution Workflows

### NPM Package (`npm-package.yml`)
The npm package packaging pipeline assembles, packs, and proves standalone execution without `node_modules`.
*   Builds the server and Vite UI, then runs build checks.
*   Packs the tarball via `npm pack` and extracts it into `/tmp` to verify absolute zero-`node_modules` dependency on local paths.
*   Publishes to npm using OIDC trusted publishing (`--provenance`) on release tags.

### Docker Image (`docker.yml`)
The container distribution workflow builds and tests the production container image from `[Dockerfile]`.
*   Builds container images using multi-stage builds.
*   Boots the container and verifies `/api/health` and UI serving.
*   Verifies that the server binds exclusively to `127.0.0.1` and remains unreachable from sibling network containers.

Sources: `[Dockerfile:1-1]`

## 5. Smoke Testing Infrastructure & Binary Verification

The repository relies on dedicated smoke runner scripts and bundlers to validate bundled artifacts before release.

### Bundling Engine (`bundle-server.mjs`)
`[scripts/bundle-server.mjs:1-169]()` bundles each harness-server entry point into self-contained ESM files under `dist-server/`, ensuring the packaged app ships with zero runtime `node_modules`. It compiles entry points like `index.ts`, `openmausbot.ts`, `pair-cli.ts`, and worker threads while applying plugins for YAML and localization `[scripts/bundle-server.mjs:32-86]()`.

### Packaged Server Smoke (`smoke-packaged-server.mjs`)
`[scripts/smoke-packaged-server.mjs:1-160]()` copies `dist-server` into a temporary staging directory completely isolated from repository `node_modules`. It starts the server using `process.execPath`, polls `/api/health`, verifies browser bundle manifests `[server/browser-bundle-release.ts:1-1]()`, and executes proxy path probes to ensure all spawned proxies resolve correctly within the packaged resource hierarchy `[scripts/smoke-packaged-server.mjs:111-160]`.

```mermaid
graph TD
    BundleScript["scripts/bundle-server.mjs"] --> Esbuild["esbuild API build()"]
    Esbuild --> DistServer["dist-server/ output directory"]
    DistServer --> SmokeScript["scripts/smoke-packaged-server.mjs"]
    SmokeScript --> StagingDir["Staging scratch directory isolated from repo node_modules"]
    StagingDir --> ServerSpawn["spawn(process.execPath, staging/server/index.js)"]
    ServerSpawn --> HealthProbe["fetch(http://127.0.0.1:port/api/health)"]

    subgraph "Code Entity Mapping"
    Esbuild -.-> Ent["ENTRY_POINTS [scripts/bundle-server.mjs:32]"]
    SmokeScript -.-> Env["fixtureEnv setup [scripts/smoke-packaged-server.mjs:67]"]
    end
```
Sources: `[scripts/bundle-server.mjs:1-169]`, `[scripts/smoke-packaged-server.mjs:1-160]`

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/browser-vendor-windows.yml](.github/workflows/browser-vendor-windows.yml)
- [.github/workflows/sync-published-release.yml](.github/workflows/sync-published-release.yml)
- [electron/mac-updater.node-test.mjs](electron/mac-updater.node-test.mjs)
- [electron/update-errors.mjs](electron/update-errors.mjs)
- [electron/update-errors.node-test.mjs](electron/update-errors.node-test.mjs)
- [electron/updater-coordinator.mjs](electron/updater-coordinator.mjs)
- [electron/updater-coordinator.node-test.mjs](electron/updater-coordinator.node-test.mjs)
- [electron/updater-staged-recheck.node-test.mjs](electron/updater-staged-recheck.node-test.mjs)
- [electron/updater.mjs](electron/updater.mjs)
- [electron/updater.test.mjs](electron/updater.test.mjs)
- [electron/updates-consent.d.mts](electron/updates-consent.d.mts)
- [electron/updates-consent.mjs](electron/updates-consent.mjs)
- [electron/updates-consent.node-test.mjs](electron/updates-consent.node-test.mjs)
- [scripts/build-windows-browser-vendor.mjs](scripts/build-windows-browser-vendor.mjs)
- [scripts/build-windows-browser-vendor.test.mjs](scripts/build-windows-browser-vendor.test.mjs)
- [scripts/prepare-browser.mjs](scripts/prepare-browser.mjs)
- [scripts/prepare-browser.test.mjs](scripts/prepare-browser.test.mjs)
- [scripts/smoke-browser-bundle.mjs](scripts/smoke-browser-bundle.mjs)
- [server/browser-bundle-release.ts](server/browser-bundle-release.ts)
- [server/browser-engine-release.ts](server/browser-engine-release.ts)
- [server/cloud-computer-auto-sleep.e2e.test.ts](server/cloud-computer-auto-sleep.e2e.test.ts)
- [src/components/UpdateBanner.test.ts](src/components/UpdateBanner.test.ts)
- [src/components/UpdateBanner.tsx](src/components/UpdateBanner.tsx)
- [src/components/UpdateIndicator.test.ts](src/components/UpdateIndicator.test.ts)
- [src/components/UpdateIndicator.tsx](src/components/UpdateIndicator.tsx)
- [third_party/browser/README.md](third_party/browser/README.md)
- [third_party/browser/agent-browser-windows-stdio.patch](third_party/browser/agent-browser-windows-stdio.patch)

</details>



The Auto-Update System provides an in-app mechanism for detecting, downloading, and installing application updates, alongside managing user consent for telemetry and release announcements. It leverages `electron-updater` (vendored into `electron/vendor/electron-updater.cjs`) to handle update feeds and binary downloads, while employing a custom **Update Coordinator** (`electron/updater-coordinator.mjs`) to manage state transitions, handle platform-specific staging requirements (such as macOS native staging), and serialize operations across potential multiple windows [electron/updater.mjs:1-2](), [electron/updater-coordinator.mjs:44-58](). Additionally, the system includes the `updates-consent.mjs` subsystem to govern user preferences for update participation and telemetry reporting [electron/updates-consent.mjs:1-65]().

## Purpose and Scope

This page documents the desktop application's auto-update architecture and update consent management. It covers the main process orchestration (`electron/updater.mjs`), the concurrency and state management coordinator (`electron/updater-coordinator.mjs`), the updates consent flow (`electron/updates-consent.mjs`), the centralized friendly error mapper (`electron/update-errors.mjs`), frontend indicator and banner components (`src/components/UpdateBanner.tsx`, `src/components/UpdateIndicator.tsx`), platform-specific staging behaviors, and the test suites supporting the auto-update pipeline.

Sources: [electron/updater.mjs:1-19](), [electron/updater-coordinator.mjs:1-48](), [electron/updates-consent.mjs:1-65](), [electron/update-errors.mjs:1-12]()

## System Architecture

The system is split between the Electron Main process (`electron/updater.mjs`), the consent management module (`electron/updates-consent.mjs`), and the React Frontend (`src/components/UpdateBanner.tsx`, `src/components/UpdateIndicator.tsx`). Because the production application ships without `node_modules`, `electron-updater` is vendored locally [electron/updater.mjs:1-2]().

### Update Coordinator Pattern
The `createUpdaterCoordinator` function in `electron/updater-coordinator.mjs` acts as a state machine and concurrency manager. It ensures that background checks do not interfere with manual user requests and that the UI remains consistent even during complex platform-specific staging phases [electron/updater-coordinator.mjs:44-59]().

**Key Roles & Entities:**
- **`createUpdaterCoordinator`**: Prevents concurrent overlapping update checks or downloads, mapping events to normalized states (`idle`, `checking`, `downloading`, `preparing`, `downloaded`, `installing`, `handed-off`, `error`) [electron/updater-coordinator.mjs:44-108]().
- **Quiet Failures Tracker**: Tracks consecutive hourly check failures (`QUIET_FAILURES_BEFORE_NOTICE = 3`) before surfacing a notification to the user [electron/updater-coordinator.mjs:39-104]().
- **macOS Staging Support**: Handles native `Squirrel.Mac` background staging and error reporting via `updater.on("error")` [electron/updater-coordinator.mjs:147-151]().

Sources: [electron/updater.mjs:25-28](), [electron/updater-coordinator.mjs:39-108]()

## Updates Consent System (`updates-consent.mjs`)

The `electron/updates-consent.mjs` module manages the one-time "Get MausBot updates?" prompt and syncs preferences with the MausBot Cloud Admin or email endpoints [electron/updates-consent.mjs:1-65]().

- **`UPDATES_CONSENT_VERSION`**: Defines the version string (`"2026-10-23"`) associated with the consent wording shown to the user [electron/updates-consent.mjs:5-6]().
- **`parseUpdatesConsent()`**: Validates and parses the consent record stored locally within `desktop-prefs.json` [electron/updates-consent.mjs:22-39]().
- **`createUpdatesConsent()`**: Coordinates local persistence with cloud account synchronization, handling offline queues (`pendingAccounts`, `replacedReceipts`) and retries when network connectivity is restored [electron/updates-consent.mjs:65-116]().

Sources: [electron/updates-consent.mjs:1-116]()

## Data Flow: Update Detection & Installation

Update status flows from the Main process to the Renderer via IPC, while user actions flow back to trigger logic.

```mermaid
graph TD
    subgraph "ElectronMain"
        UC["createUpdaterCoordinator() (electron/updater-coordinator.mjs)"]
        EU["autoUpdater (electron/vendor/electron-updater.cjs)"]
        UL["updaterLogger() (electron/updater.mjs)"]
        IPC_H["registerUpdaterIpc() (electron/updater.mjs)"]
    end

    subgraph "ReactFrontend"
        UB["UpdateBanner (src/components/UpdateBanner.tsx)"]
        UI_COMP["UpdateIndicator (src/components/UpdateIndicator.tsx)"]
        LUB["useUpdaterState (src/lib/updater.ts)"]
    end

    EU -- "Events (progress, downloaded)" --> UC
    UC -- "setState()" --> IPC_H
    IPC_H -- "webContents.send('update:state')" --> LUB
    LUB -- "useUpdaterState()" --> UB
    LUB -- "useUpdaterState()" --> UI_COMP
    
    UB -- "ipcRenderer.invoke('update:install')" --> IPC_H
    UI_COMP -- "ipcRenderer.invoke('update:install')" --> IPC_H
    IPC_H -- "updaterCoordinator.install()" --> UC
    UC -- "updater.downloadUpdate()" --> EU
    
    UC -- "Log entries" --> UL
    UL -- "Write" --> LOG[("updater.log")]
```
Sources: [electron/updater.mjs:70-84](), [electron/updater.mjs:121-140](), [electron/updater-coordinator.mjs:44-52](), [src/components/UpdateBanner.tsx:44-58](), [src/components/UpdateIndicator.tsx:31-36]()

## Main Process Orchestration (`updater.mjs`)

The `startUpdater` function initializes the update subsystem in packaged application instances [electron/updater.mjs:148-155]().

- **Initialization**: Sets `autoDownload = false` to guarantee downloads are explicitly user-driven or quiet-scheduled via the UI [electron/updater.mjs:161-164]().
- **Logging**: Implements a dedicated `updaterLogger` writing timestamps, levels, and stack traces to `updater.log` inside Electron's logs directory [electron/updater.mjs:71-85]().
- **IPC Surface**: Exposes guarded IPC endpoints via `registerUpdaterIpc` (`update:get-state`, `update:check`, `update:install`, `update:seen`) restricted to verified local renderer origins [electron/updater.mjs:127-142]().

Sources: [electron/updater.mjs:71-85](), [electron/updater.mjs:127-142](), [electron/updater.mjs:148-164]()

## Error Handling & Friendly Error Mapping (`update-errors.mjs`)

The `electron/update-errors.mjs` module provides deterministic categorization for update exceptions, ensuring technical network dumps are translated into readable user prompts [electron/update-errors.mjs:1-45]().

- **`updateErrorNeedsPerson(error)`**: Determines whether an error requires user intervention (such as `integrity`, `disk`, `permission`, `busy`) versus transient network errors [electron/update-errors.mjs:13-17]().
- **`updateErrorCode(error)`**: Scans error messages and error codes for signatures like `ERR_UPDATER_INVALID_SIGNATURE`, `ENOSPC`, `EACCES`, `EBUSY`, and TLS failures to assign a stable diagnostic code [electron/update-errors.mjs:19-40]().
- **`updateErrorMessage(error)`**: Maps error codes to friendly localized advisory texts defined in `UPDATE_TEXT` [electron/update-errors.mjs:1-12](), [electron/update-errors.mjs:42-45]().

Sources: [electron/update-errors.mjs:1-45]()

## Frontend Components: UpdateBanner & UpdateIndicator

The user interface provides non-intrusive access to update states through two main components:

1. **`UpdateBanner` (`src/components/UpdateBanner.tsx`)**: A floating bottom-left toast/card that surfaces ready updates, progress states, or blocking errors when updates require attention [src/components/UpdateBanner.tsx:44-92]().
2. **`UpdateIndicator` & `UpdateCard` (`src/components/UpdateIndicator.tsx`)**: Renders a compact header or sidebar badge indicating active downloads or ready states, opening an interactive dialog detailing release notes and restart actions.

| Status | UI Representation | User Action |
| :--- | :--- | :--- |
| `available` | Shows version number and prompt. | Triggers check or download [src/components/UpdateBanner.tsx:64-80]() |
| `downloading` | Displays a progress bar and percentage. | Busy state [src/components/UpdateIndicator.tsx:17-27]() |
| `downloaded` | Shows "Restart to update" button or terminal hand-off. | Triggers `updater.install()` [src/components/UpdateBanner.tsx:133-156]() |
| `error` | Displays friendly error message and recovery control. | Triggers `updater.check()` [src/components/UpdateIndicator.tsx:151-154]() |

Sources: [src/components/UpdateBanner.tsx:44-164](), [src/components/UpdateIndicator.tsx:17-155]()

## Code Entity Mapping

The following diagram maps high-level update flows to specific code entities and modules across the codebase.

```mermaid
sequenceDiagram
    participant UI as "UpdateBanner.tsx / UpdateIndicator.tsx"
    participant IPC as "registerUpdaterIpc (updater.mjs)"
    participant Coord as "createUpdaterCoordinator (updater-coordinator.mjs)"
    participant Err as "updateErrorMessage (update-errors.mjs)"
    participant Lib as "autoUpdater (electron-updater.cjs)"

    Note over UI,Lib: "Background or Manual Check Cycle"
    Coord->>Lib: "checkForUpdates()"
    Lib-->>Coord: "event: update-available"
    Coord->>IPC: "setState({ status: 'downloading' })"
    IPC->>UI: "update:state"
    
    Note over UI,Lib: "Error Route & Friendly Translation"
    Lib-->>Coord: "event: error (e.g. ENOSPC)"
    Coord->>Err: "updateErrorNeedsPerson(error)"
    Coord->>IPC: "setState({ status: 'error', message })"
    IPC->>UI: "update:state"
    UI->>UI: "friendlyError()"
    
    Note over UI,Lib: "Installation & Restart"
    UI->>IPC: "invoke('update:install')"
    IPC->>Coord: "install()"
    Coord->>Lib: "quitAndInstall() or handOffInstall()"
```
Sources: [electron/updater.mjs:127-142](), [electron/updater-coordinator.mjs:66-108](), [electron/update-errors.mjs:15-45](), [src/components/UpdateBanner.tsx:58-89]()

## Platform-Specific Logic & Feed Regeneration

### macOS (Darwin)
- **Staging**: Uses native `Squirrel.Mac` staging via `autoInstallOnAppQuit = true` [electron/updater.mjs:164-169]().
- **Feed Regeneration**: Because notarization and stapling rewrite DMG and ZIP binaries after initial packaging, checksum hashes in `latest-mac.yml` are regenerated from disk artifacts to prevent `electron-updater` signature verification rejections.

### Linux & AppImage Handoff
- **System Package Hand-off**: For system-managed packages (`.deb` or AppImage distributions) where root-level package managers like `dpkg -i` cannot run directly inside a sandboxed Electron process, `handOffDownloadedPackage` places the installation command onto the system clipboard and invokes `openBlankTerminal` [electron/updater.mjs:92-98]().

Sources: [electron/updater.mjs:92-98](), [electron/updater.mjs:164-169]()

## Maintenance & Test Suites
The update infrastructure is backed by dedicated test suites:
- `electron/updater-coordinator.node-test.mjs`: Tests concurrency guards, retry behavior, download progress simulation, and timeout watchdogs [electron/updater-coordinator.node-test.mjs:1-170]().
- `electron/update-errors.node-test.mjs`: Validates error categorization across disk space, permissions, and certificate checks [electron/update-errors.node-test.mjs:1-60]().
- `electron/updates-consent.node-test.mjs`: Verifies opt-ins, withdrawals, receipts, and offline syncing against fake Admin endpoints [electron/updates-consent.node-test.mjs:1-94]().

Sources: [electron/updater-coordinator.node-test.mjs:1-170](), [electron/update-errors.node-test.mjs:1-60](), [electron/updates-consent.node-test.mjs:1-94]()

---

# Page: Documentation Site (apps/docs)

# Documentation Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/features/automation.mdx](apps/docs/content/docs/features/automation.mdx)
- [apps/docs/content/docs/features/voice-and-memory.mdx](apps/docs/content/docs/features/voice-and-memory.mdx)
- [docs/superpowers/specs/2026-09-25-live-call-bar-design.md](docs/superpowers/specs/2026-09-25-live-call-bar-design.md)
- [docs/verification/live-calls.md](docs/verification/live-calls.md)
- [docs/verification/routines.md](docs/verification/routines.md)
- [docs/voice-mode.md](docs/voice-mode.md)
- [electron/cloud-send-kinds.mjs](electron/cloud-send-kinds.mjs)
- [scripts/testing/cron-routines-ui.e2e.test.ts](scripts/testing/cron-routines-ui.e2e.test.ts)
- [server/cloud-send-kinds.ts](server/cloud-send-kinds.ts)
- [server/cloud-send-routine-merge.e2e.test.ts](server/cloud-send-routine-merge.e2e.test.ts)
- [server/host/mcp-config.test.ts](server/host/mcp-config.test.ts)
- [server/limit-reset.e2e.test.ts](server/limit-reset.e2e.test.ts)
- [server/live-access.test.ts](server/live-access.test.ts)
- [server/live-access.ts](server/live-access.ts)
- [server/routine-input.ts](server/routine-input.ts)
- [server/routine-load.ts](server/routine-load.ts)
- [server/routine-model.e2e.test.ts](server/routine-model.e2e.test.ts)
- [server/routine-model.test.ts](server/routine-model.test.ts)
- [server/routine-results.e2e.test.ts](server/routine-results.e2e.test.ts)
- [server/turn-clock.e2e.test.ts](server/turn-clock.e2e.test.ts)
- [server/turn-clock.test.ts](server/turn-clock.test.ts)
- [server/turn-clock.ts](server/turn-clock.ts)
- [src/components/ActivityRun.tsx](src/components/ActivityRun.tsx)
- [src/components/CallRecordRow.memo.test.ts](src/components/CallRecordRow.memo.test.ts)
- [src/components/CallRecordRow.test.ts](src/components/CallRecordRow.test.ts)
- [src/components/CallRecordRow.tsx](src/components/CallRecordRow.tsx)
- [src/components/CallSheet.test.ts](src/components/CallSheet.test.ts)
- [src/components/CallSheet.tsx](src/components/CallSheet.tsx)
- [src/components/ChatView.progress-lines.test.ts](src/components/ChatView.progress-lines.test.ts)
- [src/components/ChatView.via-call.test.ts](src/components/ChatView.via-call.test.ts)
- [src/components/ToolActivity.full.test.ts](src/components/ToolActivity.full.test.ts)
- [src/components/ToolActivity.simple.test.ts](src/components/ToolActivity.simple.test.ts)
- [src/components/ToolActivity.tsx](src/components/ToolActivity.tsx)
- [src/components/TurnNarrationRun.tsx](src/components/TurnNarrationRun.tsx)
- [src/lib/activity-runs.test.ts](src/lib/activity-runs.test.ts)
- [src/lib/activity-runs.ts](src/lib/activity-runs.ts)
- [src/lib/bot-creation-draft.ts](src/lib/bot-creation-draft.ts)
- [src/lib/call-record.test.ts](src/lib/call-record.test.ts)
- [src/lib/call-record.ts](src/lib/call-record.ts)
- [src/state/notification-open.test.ts](src/state/notification-open.test.ts)

</details>



## Purpose and Scope

The `apps/docs` package implements the official technical documentation site for OpenMausBot, powered by Next.js and Fumadocs [apps/docs/content/docs/getting-started/configuration.mdx:1-5](). It houses user guides, operator manuals, architecture overviews, and API references across categories including getting started, providers, computer use, features, self-hosting, mobile companions, and changelogs.

Title: "Content Routing from MDX Sources to Next.js / Fumadocs Pages"
```mermaid
graph TD
    sub-title["Natural Language to Code Entity Mapping"]
    DocsNatural["Getting Started & Features"] --> DocsMdx["apps/docs/content/docs/**/*.mdx"]
    DocsMdx --> FumadocsLoader["Fumadocs Source Loader"]
    FumadocsLoader --> NextAppRouter["Next.js App Router (apps/docs/app/)"]
    NextAppRouter --> CompiledHTML["Static HTML / SSR Output"]
```
Sources: `[apps/docs/content/docs/getting-started/configuration.mdx:1-5](), [apps/docs/content/docs/features/voice-and-memory.mdx:1-5](), [docs/custom-mcp-servers.md:1-5]()`

---

## Content Structure & Organization

The documentation content resides in structured Markdown and MDX files under the content hierarchy. Each subdirectory corresponds to a core domain of the OpenMausBot architecture:

| Directory / Path | Domain Focus | Key Topics |
|------------------|--------------|------------|
| `apps/docs/content/docs/getting-started/` | Onboarding & Config | Installation, configuration options, engine discovery [apps/docs/content/docs/getting-started/configuration.mdx:1-10]() |
| `apps/docs/content/docs/providers/` | Agent Engines | Claude Code, Codex, ACP drivers, Antigravity integration |
| `apps/docs/content/docs/computers/` | Execution Environments | Cloud boxes, local VMs, VPS containers, built-in browser |
| `apps/docs/content/docs/features/` | Core Capabilities | Voice, dictation, memory, MCP servers, auto-approve [apps/docs/content/docs/features/voice-and-memory.mdx:1-5]() |
| `apps/docs/content/docs/self-hosting/` | Deployment | Headless server mode, Docker/Podman, CLI onboarding |
| `apps/docs/content/docs/mobile/` | Companion Apps | iOS and Android clients, pairing protocols, ADB control |

Sources: `[apps/docs/content/docs/getting-started/configuration.mdx:1-10](), [apps/docs/content/docs/features/voice-and-memory.mdx:1-5]()`

---

## Fumadocs and Next.js Architecture

The documentation site leverages Next.js App Router alongside Fumadocs UI components to parse, compile, and render MDX files with syntax highlighting, callouts, and structured navigation.

Title: "Fumadocs Compilation & Routing Entities"
```mermaid
graph TD
    sub-title["Code Entity Architecture for Docs"]
    MdxFiles["apps/docs/content/docs/**/*.mdx"] --> SourceApi["Fumadocs source() loader API"]
    SourceApi --> PageComponents["Next.js App Router Page Layouts"]
    PageComponents --> MdComponents["MDX Remote Renderer Components"]
```
Sources: `[apps/docs/content/docs/getting-started/configuration.mdx:1-5]()`

The compilation pipeline extracts frontmatter attributes (`title`, `description`, `icon`) to dynamically generate page headers, breadcrumbs, and sidebar table of contents trees.

Sources: `[apps/docs/content/docs/getting-started/configuration.mdx:1-5](), [apps/docs/content/docs/features/voice-and-memory.mdx:1-5]()`

---

## Build, Preview & Deployment

The documentation site is integrated into the monorepo build pipeline via dedicated `pnpm` filter scripts defined in the root configuration [package.json:30-32](). It can be compiled into static HTML assets or hosted as a dynamic Next.js server instance depending on deployment requirements. 

- **Local Development (`pnpm docs:dev`)**: Run the docs dev server via filter `@openmausbot/docs` to preview live edits to MDX files [package.json:30]() [package.json:30-32]().
- **Production Build (`pnpm docs:build`)**: The build process compiles the Fumadocs layout and validates all internal links, frontmatter schemas, and MDX syntax [package.json:31]() [package.json:30-32]().
- **Preview (`pnpm docs:preview`)**: Serves the built static bundle locally for validation prior to deployment [package.json:32]() [package.json:30-32]().

Sources: `[package.json:30-32]()`

---

# Page: OMB Cloud & Enterprise

# OMB Cloud & Enterprise

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [deploy/fly/Caddyfile](deploy/fly/Caddyfile)
- [deploy/fly/Caddyfile.tls](deploy/fly/Caddyfile.tls)
- [deploy/fly/Caddyfile.tunnel](deploy/fly/Caddyfile.tunnel)
- [deploy/fly/edge-routes.caddy](deploy/fly/edge-routes.caddy)
- [docs/cloud-pro.md](docs/cloud-pro.md)
- [scripts/docker-image.test.ts](scripts/docker-image.test.ts)
- [server/browser-upload-security.test.ts](server/browser-upload-security.test.ts)
- [server/browser-upload.test.ts](server/browser-upload.test.ts)
- [server/browser-upload.ts](server/browser-upload.ts)
- [server/cli-probe-env.test.ts](server/cli-probe-env.test.ts)
- [server/cloud-home-address.test.ts](server/cloud-home-address.test.ts)
- [server/cloud-home-server.test.ts](server/cloud-home-server.test.ts)
- [server/cloud-home-start.ts](server/cloud-home-start.ts)
- [server/cloud-home.test.ts](server/cloud-home.test.ts)
- [server/cloud-home.ts](server/cloud-home.ts)
- [server/moved-paths-repair.test.ts](server/moved-paths-repair.test.ts)
- [server/moved-paths-repair.ts](server/moved-paths-repair.ts)
- [server/workspace-backup-paths.ts](server/workspace-backup-paths.ts)
- [shared/upload-limits.ts](shared/upload-limits.ts)
- [src/pair/BrowserSignInPage.test.ts](src/pair/BrowserSignInPage.test.ts)
- [src/pair/BrowserSignInPage.tsx](src/pair/BrowserSignInPage.tsx)

</details>



This page provides a high-level overview of the hosted infrastructure and enterprise extension capabilities of OpenMausBot (OMB). This includes MausBot Cloud home servers, user accounts, checkout and billing flows, chat lending and team features, fleet hosting models, and the source-available enterprise licensing layer. 

As a PARENT page, this document outlines core subsystems and links to detailed child pages:
- [Cloud Home Servers & Deployment](#13.1)
- [Cloud Account, Plans & Purchase Flow](#13.2)
- [Cloud Send, Lending & Team Cloud](#13.3)
- [Enterprise Layer (enterprise/)](#13.4)

---

## 13.1. Cloud Home Servers & Deployment

MausBot Cloud home servers represent dedicated, managed instances of the OMB harness running in containerized environments (such as Fly.io or custom Docker hosts). The server lifecycle is managed by an isolated root supervisor process (`server/cloud-home-start.ts:1-50`), which secures secrets via file descriptors rather than command-line environments (`server/cloud-home-start.ts:1-5`). Configuration and environment parsing are governed by `server/cloud-home.ts:54-105`.

Data directory leases (`electron/data-dir-lease.ts:1-30`) and kernel volume locks ensure that only a single home process operates on a given storage volume. Deployment configurations include container assets (`Dockerfile:1-40`), multi-tenant Fly.io definitions (`deploy/fly/Caddyfile`), and CI/CD pipelines (`.github/workflows/docker.yml:1-35`).

For details, see [Cloud Home Servers & Deployment](#13.1).

```mermaid
graph TD
    subgraph "Supervisor & Runtime"
        Supervisor["server/cloud-home-start.ts"] -->|Spawns| Harness["server/index.ts"]
        Supervisor -->|Parses Config| Config["server/cloud-home.ts:cloudHomeConfiguration"]
    end
    subgraph "Deployment Assets"
        Docker["Dockerfile"] -->|Builds Image| CI[".github/workflows/docker.yml"]
        Deploy["deploy/fly/Caddyfile"] -->|Routes Edge| Harness
    end
    Harness -->|Health Check| Health["/api/health"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: Cloud Home Server Boot and Supervision Topology bridging Natural Language Space to Code Entity Space.*

Sources: `server/cloud-home-start.ts:1-50`, `server/cloud-home.ts:54-105`, `.github/workflows/docker.yml:1-35`, `Dockerfile:1-40`

---

## 13.2. Cloud Account, Plans & Purchase Flow

The desktop shell interacts with OMB Cloud via `electron/cloud-account.mjs`, managing session tokens, device authorization codes, and plan states. Account verification, email code sign-ins, and secure storage handle authentication status.

Plan purchases and subscription checkouts are brokered securely via Dodo Payments integration (`electron/cloud-account.mjs`), ensuring that redirect destinations are strictly validated. The user interface presents these states through React components like `src/components/CloudAccountSettings.tsx:1-74`, the Cloud rail, and welcome wizards.

For details, see [Cloud Account, Plans & Purchase Flow](#13.2).

```mermaid
graph TD
    subgraph "Client Layer"
        UI["src/components/CloudAccountSettings.tsx"] -->|IPC Bridge| Main["electron/cloud-account.mjs"]
    end
    subgraph "Authentication & Purchase"
        Main -->|Email Code| Signin["electron/cloud-signin.mjs"]
        Main -->|Validate & Open| Checkout["checkoutDestination()"]
    end
    Main -->|Verified Session| Admin["OMB Cloud Admin API"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Cloud Account and Purchase Request Path.*

Sources: `electron/cloud-account.mjs`, `src/components/CloudAccountSettings.tsx:1-74`

---

## 13.3. Cloud Send, Lending & Team Cloud

Collaboration features allow users to hand off active sessions and chats to cloud infrastructure via `electron/cloud-send.mjs` and server routes (`server/cloud-send*.ts`). Cloud lending protocols store state in isolated lending memory tiers, allowing teammates or shared-computer users to access authorized bots securely.

Team environments enforce administrative boundaries, owner roles, and strict access control guards on shared hardware to prevent cross-account contamination.

For details, see [Cloud Send, Lending & Team Cloud](#13.3).

```mermaid
graph TD
    subgraph "Desktop Handoff"
        Desktop["electron/cloud-send.mjs"] -->|POST Handoff| Route["server/cloud-send*.ts"]
    end
    subgraph "Cloud & Team State"
        Route -->|Store Context| Lending["Cloud Lending Memory"]
        Team["Team Admin / Owners"] -->|Manage Guardrails| Lending
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Cloud Chat Handoff and Lending Flow.*

Sources: `electron/cloud-send.mjs`, `server/cloud-send*.ts`

---

## 13.4. Enterprise Layer (enterprise/)

The source-available `enterprise/` directory encapsulates enterprise-grade licensing and advanced administrative features. Licensing is validated through cryptographically signed `OMB_LICENSE_KEY` Ed25519 claims, hooked directly into the core harness server via `server/enterprise.ts` (`hostedWorkspaceConfigured`).

Entitlement gating dynamically enables restricted features based on verified license claims, and the enterprise package is bundled directly into the distribution artifacts (`dist-server`) during the production build pipeline.

For details, see [Enterprise Layer (enterprise/)](#13.4).

```mermaid
graph TD
    subgraph "Enterprise Verification"
        Env["process.env.OMB_LICENSE_KEY"] -->|Ed25519 Claim| Validator["server/enterprise.ts:hostedWorkspaceConfigured"]
        Validator -->|Check Entitlements| Gating["Feature Entitlement Gating"]
    end
    subgraph "Packaging"
        Validator -->|Bundle Artifacts| Dist["dist-server/enterprise/"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 4: Enterprise License Validation and Entitlement Pipeline bridging Natural Language Space to Code Entity Space.*

Sources: `server/enterprise.ts`, `enterprise/`, `.github/workflows/docker.yml:52-72`

---

# Page: Cloud Home Servers & Deployment

# Cloud Home Servers & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [deploy/fly/Caddyfile](deploy/fly/Caddyfile)
- [deploy/fly/Caddyfile.tls](deploy/fly/Caddyfile.tls)
- [deploy/fly/Caddyfile.tunnel](deploy/fly/Caddyfile.tunnel)
- [deploy/fly/edge-routes.caddy](deploy/fly/edge-routes.caddy)
- [docs/cloud-pro.md](docs/cloud-pro.md)
- [docs/verification/desktop-server-recovery.md](docs/verification/desktop-server-recovery.md)
- [electron/cloud-home.d.mts](electron/cloud-home.d.mts)
- [electron/cloud-home.mjs](electron/cloud-home.mjs)
- [electron/cloud-home.node-test.mjs](electron/cloud-home.node-test.mjs)
- [electron/environment-switch.mjs](electron/environment-switch.mjs)
- [electron/environment-switch.node-test.mjs](electron/environment-switch.node-test.mjs)
- [electron/environments.cjs](electron/environments.cjs)
- [electron/environments.node-test.mjs](electron/environments.node-test.mjs)
- [electron/server-child-launch.node-test.mjs](electron/server-child-launch.node-test.mjs)
- [electron/server-supervisor.mjs](electron/server-supervisor.mjs)
- [electron/server-supervisor.node-test.mjs](electron/server-supervisor.node-test.mjs)
- [scripts/docker-image.test.ts](scripts/docker-image.test.ts)
- [scripts/verify-server-recovery.mjs](scripts/verify-server-recovery.mjs)
- [server/browser-upload-security.test.ts](server/browser-upload-security.test.ts)
- [server/browser-upload.test.ts](server/browser-upload.test.ts)
- [server/browser-upload.ts](server/browser-upload.ts)
- [server/cli-probe-env.test.ts](server/cli-probe-env.test.ts)
- [server/cloud-home-address.test.ts](server/cloud-home-address.test.ts)
- [server/cloud-home-server.test.ts](server/cloud-home-server.test.ts)
- [server/cloud-home-start.ts](server/cloud-home-start.ts)
- [server/cloud-home.test.ts](server/cloud-home.test.ts)
- [server/cloud-home.ts](server/cloud-home.ts)
- [server/moved-paths-repair.test.ts](server/moved-paths-repair.test.ts)
- [server/moved-paths-repair.ts](server/moved-paths-repair.ts)
- [server/workspace-backup-paths.ts](server/workspace-backup-paths.ts)
- [shared/upload-limits.ts](shared/upload-limits.ts)
- [src/components/ConnectedWorkspacesSettings.test.ts](src/components/ConnectedWorkspacesSettings.test.ts)
- [src/components/ConnectedWorkspacesSettings.tsx](src/components/ConnectedWorkspacesSettings.tsx)
- [src/pair/BrowserSignInPage.test.ts](src/pair/BrowserSignInPage.test.ts)
- [src/pair/BrowserSignInPage.tsx](src/pair/BrowserSignInPage.tsx)
- [src/state/api.ts](src/state/api.ts)
- [src/state/snapshot-navigation.test.ts](src/state/snapshot-navigation.test.ts)
- [src/state/snapshot-navigation.ts](src/state/snapshot-navigation.ts)
- [src/state/task-write-recovery.test.ts](src/state/task-write-recovery.test.ts)

</details>



## Purpose and Scope
This section details the architecture, startup lifecycle, data leasing, containerization, deployment assets (`deploy/fly/`, `deploy/podman/`), CI/CD workflows, and multi-tenancy mechanics for OpenMausBot Cloud home servers and hosted infrastructure. It covers `server/cloud-home.ts`, `server/cloud-home-start.ts`, `electron/data-dir-lease.mjs`, the multi-stage `Dockerfile`, fleet isolation models, and desktop workspace integration (`electron/environments.cjs`, `docs/cloud-pro.md`).

---

## Cloud Home Configuration & Startup Pipeline
OpenMausBot Cloud home servers operate under a strict loopback-trust security model where the core server binds exclusively to `127.0.0.1` and relies on an edge reverse proxy (such as Caddy) to terminate TLS and handle external routing [server/cloud-home.ts:1-4](), [Dockerfile:9-12]().

The configuration is parsed by `cloudHomeConfiguration()` in `server/cloud-home.ts`, validating required environment variables including `OMB_CLOUD_ROLE`, `OMB_CLOUD_MACHINE_ID`, `OMB_CLOUD_ADMIN_URL`, and `OMB_CLOUD_BOOTSTRAP_SECRET` [server/cloud-home.ts:16-17,87-105](). Platform model gateway settings are explicitly ignored and stripped to enforce the Bring-Your-Own-AI requirement (`withoutIgnoredCloudKeys()`) [server/cloud-home.test.ts:77-92]().

To prevent secret leakage via `/proc/<pid>/environ`, the container entrypoint (`server/cloud-home-start.ts`) reads bootstrap secrets from an inherited POSIX file descriptor (`SECRETS_FD = 3`) rather than environment variables [server/cloud-home-start.ts:1-21](). It validates environment allowlists via `serverEnvironmentAllowed()` [server/cloud-home-start.ts:32-50]() and manages edge TLS termination settings via `edgeTerminatesTls()` and `edgeCertIssuers()` [server/cloud-home-start.ts:71-101](). It spawns two processes: the Node.js harness server on `127.0.0.1:8799` and the Caddy edge on `0.0.0.0:8080` [server/cloud-home-start.ts:1-4]().

```mermaid
title "Cloud Home Boot & Configuration Pipeline"
graph TD
    subgraph "Natural Language Space"
        A["CloudHomeConfigValidation"] --> B["EnvironmentSecuritySanitization"]
        B --> C["EdgeProxyInitialization"]
    end
    subgraph "Code Entity Space"
        D["cloudHomeConfiguration"] -->|Validates Keys| E["cloudHomeConfigured"]
        E -->|Filters Stray Keys| F["withoutIgnoredCloudKeys"]
        G["serverEnvironmentAllowed"] -->|Restricts Env| H["spawnWithSecrets"]
        I["edgeTerminatesTls"] -->|Configures| J["CaddyEdgeProxy"]
    end
    A -.-> D
    B -.-> G
    C -.-> I

    classDef default stroke:#000,fill:#fff;
```

### Sources
- `server/cloud-home.ts`: `[server/cloud-home.ts:1-121]()`
- `server/cloud-home-start.ts`: `[server/cloud-home-start.ts:1-115]()`
- `server/cloud-home.test.ts`: `[server/cloud-home.test.ts:1-104]()`

---

## Data Directory Lease & Volume Locking
To prevent split-brain data corruption when volumes are re-mounted or containers are restarted, OpenMausBot implements a dual-layer locking mechanism consisting of kernel-level volume locking and process-level data directory leases.

1. **Volume Locking (`holdVolume`)**: Uses `flock(2)` exclusively on the volume's root inode (`realpathSync(home)`). If another home instance holds the lock, acquisition fails with `VOLUME_HELD` (exit code `75`), halting startup before any data is modified [server/cloud-home-start.ts:71-100]().
2. **Data Directory Lease (`electron/data-dir-lease.mjs`)**: Manages `openmausbot-server.lease` records containing process IDs, boot session UUIDs (`/proc/sys/kernel/random/boot_id`), and pid namespace identifiers [electron/data-dir-lease.mjs:7,34-89](). Stale records left by terminated containers are automatically purged via `clearRecordsFromOtherMachines()` [server/cloud-home-start.ts:110-114]().

```mermaid
title "Data Directory Lease & Volume Locking Architecture"
graph TD
    subgraph "Locking & Lease Mechanics"
        I["holdVolume"] -->|Opens fd & flocks root| J["flockVolume"]
        J -->|Acquires Exclusive Lock| K["KernelInodeLock"]
        L["prepareCloudHomeData"] -->|Invokes| I
        L -->|Clears Foreign Records| M["clearRecordsFromOtherMachines"]
        N["acquireDataDirLease"] -->|Writes/Verifies| O[".openmausbot-server.lease"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

### Sources
- `server/cloud-home-start.ts`: `[server/cloud-home-start.ts:66-115]()`
- `electron/data-dir-lease.mjs`: `[electron/data-dir-lease.mjs:1-180]()`
- `electron/data-dir-lease.node-test.mjs`: `[electron/data-dir-lease.node-test.mjs:1-165]()`

---

## Containerization: Dockerfile & Deployment Assets
The multi-stage `Dockerfile` separates heavy build tooling from the runtime execution environment, ensuring rapid image layers and minimal attack surface [Dockerfile:1-26]().

- **Edge Stage (`FROM caddy:2.10.2 AS edge`)**: Extracts the Caddy binary [Dockerfile:27-32]().
- **Tunnel Stage (`FROM node:24-bookworm-slim AS tunnel`)**: Stages the Cloudflare connector binary (`cloudflared`) pinned via `scripts/prepare-cloudflared.mjs` [Dockerfile:33-41]().
- **Build Stage (`FROM --platform=$BUILDPLATFORM node:24-bookworm-slim AS build`)**: Installs `pnpm`, compiles native DuckDB bindings via `scripts/prepare-duckdb.mjs` for the target architecture, builds the server bundle (`pnpm build:server`), and compiles the Vite renderer (`pnpm exec vite build`) [Dockerfile:42-71]().
- **Runtime Stage (`FROM node:24-bookworm-slim AS runtime`)**: Installs slim Debian dependencies for Chrome and agent-browser (`agent-browser@0.37.0`), provisions a non-root user `maus`, and sets environment variables (`OMB_DUCKDB_DIR=/app/duckdb`, `OMB_DATA_DIR=/data/.openmausbot`, `OMB_PORT=8799`) [Dockerfile:72-116]().

Deployment assets are organized under `deploy/` containing Fly.io (`deploy/fly/`) and Podman/Docker Compose configurations (`deploy/podman/`, `deploy/docker-compose.yml`) [.github/workflows/docker.yml:111-122]().

### Sources
- `Dockerfile`: `[Dockerfile:1-122]()`
- `deploy/fly/Caddyfile`: `[deploy/fly/Caddyfile:1-33]()`

---

## CI/CD Workflows (`docker.yml`)
The GitHub Actions workflow `.github/workflows/docker.yml` automates image compilation, smoke testing, security verification, and loopback enforcement checks [__github/workflows/docker.yml:1-36]().

Key validation steps in the `build-and-smoke` job:
1. **Container Boot Smoke Test**: Boots the container and verifies that HTTP health checks (`/api/health`) and static UI endpoints (`/`) respond correctly [__github/workflows/docker.yml:32-51]().
2. **Enterprise Layer Verification**: Proves the baked-in `dist-server/enterprise/` layer is accessible and correctly evaluates `OMB_LICENSE_KEY` signatures [__github/workflows/docker.yml:52-72]().
3. **Browser Smoke Test**: Executes `agent-browser` within the non-root `maus` user context to verify headless Chrome rendering and screenshot telemetry [__github/workflows/docker.yml:73-90]().
4. **Loopback Binding Invariant Check**: Proves via a sibling network probe container that the harness server never binds to public interfaces (`0.0.0.0`) and remains unreachable outside `127.0.0.1` [__github/workflows/docker.yml:91-110]().

### Sources
- `.github/workflows/docker.yml`: `[__github/workflows/docker.yml:1-130]()`

---

## Fleet Multi-Tenancy, Supervisor & Workspace Routing
Desktop and cloud multi-tenancy are coordinated via `electron/environments.cjs` and supervised by `electron/server-supervisor.mjs`. The desktop client restricts workspace navigation through `workspaceNavigationAllowed()` and `workspaceSenderAllowed()` to prevent hosted environments from hijacking local controller state [electron/environments.cjs:57-73]().

The server supervisor manages crash recovery, backoff intervals, and bounded retry budgets for child processes [electron/server-supervisor.node-test.mjs:56-78]().

```mermaid
title "Workspace Routing & Desktop Supervision Architecture"
graph TD
    subgraph "Natural Language Space"
        A["WorkspaceSwitching"] --> B["ProcessSupervision"]
        B --> C["SecurityBoundaryEnforcement"]
    end
    subgraph "Code Entity Space"
        D["workspaceNavigationAllowed"] -->|Validates URL Origin| E["activeEnvironment"]
        F["createServerSupervisor"] -->|Manages Backoff| G["restartPolicy"]
        H["workspaceSenderAllowed"] -->|Inspects MainFrame| I["webContents"]
    end
    A -.-> D
    B -.-> F
    C -.-> H

    classDef default stroke:#000,fill:#fff;
```

### Sources
- `electron/environments.cjs`: `[electron/environments.cjs:1-101]()`
- `electron/server-supervisor.node-test.mjs`: `[electron/server-supervisor.node-test.mjs:1-178]()`
- `docs/cloud-pro.md`: `[docs/cloud-pro.md:1-110]()`

---

# Page: Cloud Account, Plans & Purchase Flow

# Cloud Account, Plans & Purchase Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/account-places.mjs](electron/account-places.mjs)
- [electron/accounts-main.mjs](electron/accounts-main.mjs)
- [electron/accounts-main.node-test.mjs](electron/accounts-main.node-test.mjs)
- [electron/chrome-rail.mjs](electron/chrome-rail.mjs)
- [electron/chrome-rail.node-test.mjs](electron/chrome-rail.node-test.mjs)
- [electron/clean-workspace.d.mts](electron/clean-workspace.d.mts)
- [electron/clean-workspace.mjs](electron/clean-workspace.mjs)
- [electron/clean-workspace.node-test.mjs](electron/clean-workspace.node-test.mjs)
- [electron/cloud-account-ipc.node-test.mjs](electron/cloud-account-ipc.node-test.mjs)
- [electron/cloud-account.d.mts](electron/cloud-account.d.mts)
- [electron/cloud-account.mjs](electron/cloud-account.mjs)
- [electron/cloud-account.node-test.mjs](electron/cloud-account.node-test.mjs)
- [electron/cloud-accounts.mjs](electron/cloud-accounts.mjs)
- [electron/cloud-accounts.node-test.mjs](electron/cloud-accounts.node-test.mjs)
- [electron/cloud-signin.d.mts](electron/cloud-signin.d.mts)
- [electron/cloud-signin.mjs](electron/cloud-signin.mjs)
- [electron/cloud-signin.node-test.mjs](electron/cloud-signin.node-test.mjs)
- [electron/fixtures/home-window-world.mjs](electron/fixtures/home-window-world.mjs)
- [electron/home-window-clean.node-test.mjs](electron/home-window-clean.node-test.mjs)
- [electron/home-window.d.mts](electron/home-window.d.mts)
- [electron/home-window.mjs](electron/home-window.mjs)
- [electron/home-window.node-test.mjs](electron/home-window.node-test.mjs)
- [electron/one-home-main.d.mts](electron/one-home-main.d.mts)
- [electron/one-home-main.mjs](electron/one-home-main.mjs)
- [electron/one-home.d.mts](electron/one-home.d.mts)
- [electron/one-home.mjs](electron/one-home.mjs)
- [electron/one-home.node-test.mjs](electron/one-home.node-test.mjs)
- [server/live-call-controller.test.ts](server/live-call-controller.test.ts)
- [server/live-call-controller.ts](server/live-call-controller.ts)
- [server/live-call.e2e.test.ts](server/live-call.e2e.test.ts)
- [server/live-call.test.ts](server/live-call.test.ts)
- [server/live-call.ts](server/live-call.ts)
- [server/routes/live.test.ts](server/routes/live.test.ts)
- [server/routes/live.ts](server/routes/live.ts)
- [src/components/AccountMenu.test.ts](src/components/AccountMenu.test.ts)
- [src/components/AccountMenu.tsx](src/components/AccountMenu.tsx)
- [src/components/CallView.live-mode.test.ts](src/components/CallView.live-mode.test.ts)
- [src/components/ChromeRail.tsx](src/components/ChromeRail.tsx)
- [src/components/CloudAccountSettings.test.ts](src/components/CloudAccountSettings.test.ts)
- [src/components/CloudAccountSettings.tsx](src/components/CloudAccountSettings.tsx)
- [src/components/CloudSetup.test.ts](src/components/CloudSetup.test.ts)
- [src/components/CloudSetup.tsx](src/components/CloudSetup.tsx)
- [src/components/HomeLine.test.ts](src/components/HomeLine.test.ts)
- [src/components/HomeLine.tsx](src/components/HomeLine.tsx)
- [src/components/LiveCallBar.render.test.ts](src/components/LiveCallBar.render.test.ts)
- [src/components/LiveCallBar.test.ts](src/components/LiveCallBar.test.ts)
- [src/components/LiveCallBar.tsx](src/components/LiveCallBar.tsx)
- [src/components/LiveCallPill.test.ts](src/components/LiveCallPill.test.ts)
- [src/components/LiveCallSettings.tsx](src/components/LiveCallSettings.tsx)
- [src/components/LiveProviderSettings.tsx](src/components/LiveProviderSettings.tsx)
- [src/components/NoticeCard.tsx](src/components/NoticeCard.tsx)
- [src/components/ProIntroduction.test.ts](src/components/ProIntroduction.test.ts)
- [src/components/ProIntroduction.tsx](src/components/ProIntroduction.tsx)
- [src/components/cloud-buy/SignInScreen.tsx](src/components/cloud-buy/SignInScreen.tsx)
- [src/components/cloud-welcome/CloudWelcome.test.ts](src/components/cloud-welcome/CloudWelcome.test.ts)
- [src/components/cloud-welcome/CloudWelcome.tsx](src/components/cloud-welcome/CloudWelcome.tsx)
- [src/components/cloud-welcome/WelcomeBring.tsx](src/components/cloud-welcome/WelcomeBring.tsx)
- [src/components/cloud-welcome/WelcomeKeeper.test.ts](src/components/cloud-welcome/WelcomeKeeper.test.ts)
- [src/components/cloud-welcome/WelcomeKeeper.tsx](src/components/cloud-welcome/WelcomeKeeper.tsx)
- [src/components/cloud-welcome/WelcomeSteps.tsx](src/components/cloud-welcome/WelcomeSteps.tsx)
- [src/components/cloud-welcome/parts.tsx](src/components/cloud-welcome/parts.tsx)
- [src/components/onboarding/SharedWorkspaceHint.tsx](src/components/onboarding/SharedWorkspaceHint.tsx)
- [src/components/rail-safe-fixed.test.ts](src/components/rail-safe-fixed.test.ts)
- [src/lib/cloud-intent.test.ts](src/lib/cloud-intent.test.ts)
- [src/lib/cloud-intent.ts](src/lib/cloud-intent.ts)
- [src/lib/cloud-setup.test.ts](src/lib/cloud-setup.test.ts)
- [src/lib/cloud-setup.ts](src/lib/cloud-setup.ts)
- [src/lib/cloud-welcome.test.ts](src/lib/cloud-welcome.test.ts)
- [src/lib/cloud-welcome.ts](src/lib/cloud-welcome.ts)
- [src/lib/live-call-media.test.ts](src/lib/live-call-media.test.ts)
- [src/lib/live-call-media.ts](src/lib/live-call-media.ts)

</details>



## Purpose and Scope

This page details the implementation of MausBot Cloud account management, subscription plans, purchase flows, and enterprise/pro introductions within OpenMausBot. It covers the Electron main-process bridge (`electron/cloud-account.mjs`, `electron/cloud-account.d.mts`), sign-in mechanics, checkout orchestration with Dodo Payments, the multi-step purchasing dialog (`src/components/CloudAddDialog.tsx`), subscription status presentation (`src/components/CloudAccountSettings.tsx`, `src/components/ProIntroduction.tsx`), the first-run cloud welcome sequence (`src/components/cloud-welcome/CloudWelcome.tsx`), and desktop window routing (`electron/home-window.mjs`).

Sources: [electron/cloud-account.mjs:1-95](), [electron/cloud-account.d.mts:1-100](), [src/components/CloudAccountSettings.tsx:1-50](), [electron/home-window.mjs:1-30]()

---

## Main-Process Cloud Account Architecture

The Electron main process coordinates authentication state, session validation, and communication with the MausBot Cloud Admin API. 

### Core State & Configuration
- **Origins and Environment**: Target administration endpoints are selected via `cloudTarget(env)` [electron/cloud-account.mjs:15-19] which switches between production (`https://cloud.openmausbot.com`) [electron/cloud-account.mjs:10] and staging (`https://omb-cloud-staging.fly.dev` when `OMB_CLOUD_STAGING=1`) [electron/cloud-account.mjs:12].
- **Token Formats**: Access tokens adhere to the strict regex format `omc_[A-Za-z0-9_-]{43}` [electron/cloud-account.mjs:20].
- **Polling Intervals**: Session validation refreshes dynamically based on state: steady state (`STEADY_MS` = 15 minutes) [electron/cloud-account.mjs:27], active polling (`REFRESH_MS` = 1 minute) [electron/cloud-account.mjs:26], setup polling (`SETUP_REFRESH_MS` = 15 seconds) [electron/cloud-account.mjs:28], sleeping cloud check (`ASLEEP_REFRESH_MS` = 15 seconds) [electron/cloud-account.mjs:30], and checkout watch (`WATCH_REFRESH_MS` = 3 seconds) [electron/cloud-account.mjs:33].

```mermaid
graph TD
    subgraph "Main Process [electron/cloud-account.mjs]"
    CT["cloudTarget(env)"] -->|Production| CO["CLOUD_ORIGIN"]
    CT -->|Staging OMB_CLOUD_STAGING=1| SCO["STAGING_CLOUD_ORIGIN"]
    CAS["createCloudAccountStore"] -->|Manages state binary| Bin["cloud-account.bin"]
    end

    subgraph "Renderer Process"
    CAD["CloudAddDialog.tsx"] -->|IPC bridge.state()| CAS
    CAS -->|HTTP REST /api/cloud/desktop/*| CO
    end

    Title "Cloud Target and Storage Mapping"
```
Sources: [electron/cloud-account.mjs:10-20](), [electron/cloud-account.node-test.mjs:11-30]()

---

## Purchase, Plan Selection & Checkout Flow

The purchase flow spans renderer dialogs and main-process IPC handlers. Users transition through specific view states governed by `src/components/CloudAddDialog.tsx` and `electron/cloud-buy.mjs`.

### Checkout Security & Validation
- **Checkout Destination**: `checkoutDestination()` validates that checkout URLs originate strictly from Dodo Payments (`https://checkout.dodopayments.com` or `https://test.checkout.dodopayments.com`), rejecting URLs containing user info, fragments, or untrusted domains [electron/cloud-account.mjs:61-71].
- **Dialog Screens (`CloudAddView`)**: The modal dialog renders different states depending on user progression:
  - `offer`: Plan selection cards (Starter, Personal, Pro, Max) with trial indicators and pricing [electron/cloud-account.d.mts:47].
  - `sign-in`: Email and verification code handling [electron/cloud-account.d.mts:76-81].
  - `signing-in`: Browser authorization state [electron/cloud-account-ipc.node-test.mjs:1-30]().
  - `waiting`: Payment webhook verification loop (`WATCH_REFRESH_MS`) [electron/cloud-account.mjs:33].
  - `starting` / `ready`: Cloud provisioning steps and final launch [electron/cloud-account.node-test.mjs:80-90].

```mermaid
graph TD
    Offer["ChooseScreen (offer)"] -->|User clicks tier| SignIn["SignInView (sign-in)"]
    SignIn -->|Authenticated| Waiting["PayScreen (waiting)"]
    Waiting -->|Payment Confirmed| Starting["SetupScreen (starting)"]
    Starting -->|Instance Ready| Ready["OneCloudScreen (ready)"]

    subgraph "Validation Functions"
    CD["checkoutDestination()"] -->|Validates Dodo Origin| Dodo["Dodo Payments"]
    end

    Title "Cloud Purchase Flow State Machine"
```
Sources: [electron/cloud-account.mjs:58-71](), [electron/cloud-account.d.mts:36-63]()

---

## Authentication & Sign-In Mechanics

Account access is handled via email magic codes or browser-based OAuth/SSO flows.

- **Email Start**: `sign-in` invokes server APIs to dispatch a verification code to the user's email, tracking expiration and resend intervals (`CloudSignInStart`) [electron/cloud-account.d.mts:76-81].
- **Code Verification**: `CloudSignInVerify` processes the entered multi-digit code, tracking remaining tries (`wrong-code`) or successful session generation (`signed-in`) [electron/cloud-account.d.mts:82-87].
- **Security Isolation**: Renderer components never hold tokens directly; raw tokens and session cookies are maintained entirely within the secure Electron main process scope [electron/cloud-account.node-test.mjs:27-28].

Sources: [electron/cloud-account.d.mts:76-87](), [electron/cloud-account.node-test.mjs:18-30]()

---

## UI Components: Pro Introduction, Settings & Welcome

Users interact with subscription state and cloud onboarding through specialized React components.

### Pro Introduction & Settings Cards
- **`ProSettingsCard` & `CloudPlanRow`**: Located in `src/components/ProIntroduction.tsx`, these components inspect the active cloud plan via `useCloudPlan()` [src/components/ProIntroduction.tsx:16-27]. If an offer is available (`proOfferAvailable`), they render promotional banners highlighting trial periods, money-back guarantees, and upgrade actions that dispatch `{ type: "openCloudAdd", source: "app_settings" }` [src/components/ProIntroduction.tsx:29-57].
- **`CloudAccountSettings`**: Located in `src/components/CloudAccountSettings.tsx`, this panel provides detailed management of the cloud machine status (`provisioning`, `ready`, `stopped`, `payment-problem`, `failed`), provisioning step progress indicators, file link integration, and account sign-out guards [src/components/CloudAccountSettings.tsx:24-76].

```mermaid
graph TD
    subgraph "Component Space"
    PSC["ProSettingsCard.tsx"] -->|Uses hook| UCP["useCloudPlan()"]
    UCP -->|Reads bridge| CAB["window.ogb.cloudAccount"]
    CAS["CloudAccountSettings.tsx"] -->|Manages state| CVM["cloudHomeCard()"]
    CVM -->|Displays status| CM["CloudMachine Status"]
    end

    subgraph "State Mapping"
    CAB -->|Returns| CASState["CloudAccountState"]
    end

    Title "UI Component Architecture and Bridge Mapping"
```
Sources: [src/components/ProIntroduction.tsx:12-70](), [src/components/CloudAccountSettings.tsx:24-76]()

### Cloud Welcome Experience
- **`CloudWelcome`**: Located in `src/components/cloud-welcome/CloudWelcome.tsx`, this component guides users through importing local bots and configurations into their newly provisioned cloud workspace [src/components/cloud-welcome/CloudWelcome.test.ts:104-122].

Sources: [src/components/cloud-welcome/CloudWelcome.test.ts:104-122](), [src/components/cloud-welcome/CloudWelcome.tsx:1-50]()

---

## Window Management & Home Routing

Electron window lifecycle management determines whether the desktop shell displays the local computer workspace or redirects to a remote MausBot Cloud instance.

- **`homeOf()` Function**: Located in `electron/home-window.mjs`, this function evaluates journal completion phases (`switch`, `done`), authentication state, and frozen cloud markers to resolve the root window destination (`{ kind: "computer" }`, `{ kind: "cloud", origin }`, or `{ kind: "signin" }`) [electron/home-window.node-test.mjs:18-32].
- **Waking States**: If a cloud home server is asleep (`asleep`), the window displays waking indicators (`SPLASH_TEXT.waking`) and queries the Admin API to wake the container before connecting [electron/home-window.mjs:47-55].

```mermaid
graph TD
    HW["homeOf() state evaluator"] -->|Journal done & Auth valid| CloudTarget["{ kind: 'cloud', origin }"]
    HW -->|Journal pending / Local mode| CompTarget["{ kind: 'computer' }"]
    HW -->|Signed out / Reauth required| SignInTarget["{ kind: 'signin' }"]

    subgraph "Window IPC"
    IHW["installHomeWindowIpc()"] -->|Registers handlers| HW
    end

    Title "Home Window Routing Logic"
```
Sources: [electron/home-window.node-test.mjs:18-32](), [electron/home-window.mjs:83-96]()

---

# Page: Cloud Send, Lending & Team Cloud

# Cloud Send, Lending & Team Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/team-cloud.md](docs/team-cloud.md)
- [docs/verification/cloud-send.md](docs/verification/cloud-send.md)
- [electron/cloud-send-check.mjs](electron/cloud-send-check.mjs)
- [electron/cloud-send-check.node-test.mjs](electron/cloud-send-check.node-test.mjs)
- [electron/cloud-send-main.d.mts](electron/cloud-send-main.d.mts)
- [electron/cloud-send-main.mjs](electron/cloud-send-main.mjs)
- [electron/cloud-send-move.node-test.mjs](electron/cloud-send-move.node-test.mjs)
- [electron/cloud-send-parts.d.mts](electron/cloud-send-parts.d.mts)
- [electron/cloud-send-parts.mjs](electron/cloud-send-parts.mjs)
- [electron/cloud-send.d.mts](electron/cloud-send.d.mts)
- [electron/cloud-send.mjs](electron/cloud-send.mjs)
- [electron/cloud-send.node-test.mjs](electron/cloud-send.node-test.mjs)
- [server/cloud-chat-merge.ts](server/cloud-chat-merge.ts)
- [server/cloud-lending-memory.e2e.test.ts](server/cloud-lending-memory.e2e.test.ts)
- [server/cloud-lending.e2e.test.ts](server/cloud-lending.e2e.test.ts)
- [server/cloud-lending.test.ts](server/cloud-lending.test.ts)
- [server/cloud-lending.ts](server/cloud-lending.ts)
- [server/cloud-send-chats.test.ts](server/cloud-send-chats.test.ts)
- [server/cloud-send-chats.ts](server/cloud-send-chats.ts)
- [server/cloud-send-verify.test.ts](server/cloud-send-verify.test.ts)
- [server/cloud-send-verify.ts](server/cloud-send-verify.ts)
- [server/cloud-send.e2e.test.ts](server/cloud-send.e2e.test.ts)
- [server/cloud-send.test.ts](server/cloud-send.test.ts)
- [server/cloud-send.ts](server/cloud-send.ts)
- [server/cloud-team-connections.e2e.test.ts](server/cloud-team-connections.e2e.test.ts)
- [server/composio-inventory-schema.ts](server/composio-inventory-schema.ts)
- [server/composio-inventory.test.ts](server/composio-inventory.test.ts)
- [server/host/acting-person.test.ts](server/host/acting-person.test.ts)
- [server/host/acting-person.ts](server/host/acting-person.ts)
- [server/host/cloud-lending-turns.test.ts](server/host/cloud-lending-turns.test.ts)
- [server/host/cloud-lending-turns.ts](server/host/cloud-lending-turns.ts)
- [server/host/question-routing.test.ts](server/host/question-routing.test.ts)
- [server/host/question-routing.ts](server/host/question-routing.ts)
- [server/host/team-connections-host.test.ts](server/host/team-connections-host.test.ts)
- [server/host/team-connections-host.ts](server/host/team-connections-host.ts)
- [server/login-handoff.test.ts](server/login-handoff.test.ts)
- [server/login-handoff.ts](server/login-handoff.ts)
- [server/peer-provenance.test.ts](server/peer-provenance.test.ts)
- [server/peer-provenance.ts](server/peer-provenance.ts)
- [server/routes/cloud-send.ts](server/routes/cloud-send.ts)
- [server/routes/team-connections.test.ts](server/routes/team-connections.test.ts)
- [server/routes/team-connections.ts](server/routes/team-connections.ts)
- [src/components/CloudSendStrip.tsx](src/components/CloudSendStrip.tsx)
- [src/lib/cloud-send.test.ts](src/lib/cloud-send.test.ts)
- [src/lib/cloud-send.ts](src/lib/cloud-send.ts)

</details>



## Purpose and Scope

This page covers the technical architecture and implementation details for OpenMausBot's cloud integration subsystems: the desktop-to-cloud workspace migration engine (`electron/cloud-send.mjs`), cloud-side synchronization routes (`server/routes/cloud-send.ts`), the remote computer lending framework (`electron/computer-sharing.mjs`, `server/cloud-lending.ts`), historical activity logging (`server/cloud-lending-memory.e2e.test.ts`), team cloud ownership controls (`docs/team-cloud.md`), and local security isolation guards (`electron/shared-computer-access.mjs`).

These modules enable seamless handoff of local bot instances, conversation logs, secrets, and system tooling capabilities to hosted MausBot Cloud instances or enterprise team environments while enforcing strict safety boundaries on local file system and shell execution.

---

## 1. Cloud Send Architecture & `electron/cloud-send.mjs`

The `electron/cloud-send.mjs` module implements the "Send to My Cloud" and "Move" pipelines. It packages local state (bots, skills, logins, 1Password integration credentials, settings, and conversation history) and pushes it unidirectionally to a person's designated cloud home server `[electron/cloud-send.mjs:1-16]()`. The "move" operation is a comprehensive send that transfers all local applications, keys, bots, and their chats, ensuring the cloud instance remains active during the transfer `[electron/cloud-send.mjs:6-9]()`.

### Key Functions and Classes

- `CloudSendError`: Custom error class carrying diagnostic error codes (`code`) and terminal flags (`final`) `[electron/cloud-send.mjs:45-47]`, `[electron/cloud-send.mjs:66-73]()`.
- `unanswered(error, depth)`: Recursively inspects network errors, timeouts, and `5xx` responses to determine if a failed request is transient or a definitive rejection `[electron/cloud-send.mjs:51-56]()`.
- `botPatch(bot, parts, cloudBots)`: Filters and projects a bot's data fields to match My Cloud's expected `PATCH` payload schema, stripping local working directories (`cwd`), restricting peer references to known cloud bots, and removing unsupported authorization modes like custom prompt rules `[electron/cloud-send.node-test.mjs:73-82]()`.
- `planSend(...)`: Orchestrated via `electron/cloud-send-parts.mjs`, it computes differential summaries between local state and cloud state to determine which items require updating, creation, or deletion `[electron/cloud-send.node-test.mjs:18-50]()`. The planning process considers changes on both sides, ensuring that cloud-side changes are preserved and removed items stay removed `[electron/cloud-send.node-test.mjs:18-29]()`.

```mermaid
graph TD
    LocalStore["LocalStorage & Vault"] -->|planSend (electron/cloud-send-parts.mjs)| DiffEngine["CloudSendPlan"]
    DiffEngine -->|botPatch (electron/cloud-send.mjs)| CloudPatch["CloudSendPayload"]
    CloudPatch -->|HTTPS POST/PATCH /api/cloud-send/kind| CloudServer["server/routes/cloud-send.ts"]
    CloudServer -->|SQLite / Store| CloudDB["server/store.ts"]

    classDef default stroke:#000,fill:none;
```
*Sources: [electron/cloud-send.mjs:1-92](), [electron/cloud-send-parts.mjs:1-50](), [server/routes/cloud-send.ts:1-40](), [electron/cloud-send.node-test.mjs:73-82]()*

---

## 2. Server Cloud-Send Routes & Synchronization (`server/cloud-send*.ts`)

The server-side ingestion endpoints under `server/routes/cloud-send.ts` and `server/cloud-send-chats.ts` validate incoming payloads, synchronize bot manifests, ingest incremental chat message batches, and handle attachment handoffs. These routes are designed to be idempotent, allowing a send operation to resume from where it left off if interrupted `[electron/cloud-send.mjs:11-13]()`.

### Synchronization Flow

1.  **Manifest Comparison**: The client queries `/api/cloud-send` to retrieve a summary of existing remote state `[electron/cloud-send.mjs:11]()`.
2.  **Incremental Chat Routing**: Chats are synchronized by conversation row chunks using `/api/cloud-send/chats/rows` to stay well beneath cloud body size limits (`CHATS_BATCH_BYTES = 4 * 1024 * 1024`) `[electron/cloud-send.mjs:24-26]()`. The server also handles requests for missing attachments (`/api/cloud-send/chats?attachments=1`) `[electron/cloud-send.mjs:24]()`.
3.  **Attachment Verification**: Binary assets (PNG, JPG, GIF, WebP) are transferred and validated against integrity expectations `[electron/cloud-send.mjs:24]`, `[electron/cloud-send.mjs:35]()`.

```mermaid
sequenceDiagram
    participant Desktop as electron/cloud-send.mjs
    participant Server as server/routes/cloud-send.ts
    participant DB as server/store.ts

    Desktop->>Server: GET /api/cloud-send
    Server-->>Desktop: Return CloudSendSummary (v:1, appVersion, items)
    Desktop->>Server: POST /api/cloud-send/kind?key=bot:id (Bot, Skill, Login, Setting)
    Server->>DB: Upsert item data
    Desktop->>Server: POST /api/cloud-send/chats/rows (Batch < 4MB)
    Server->>DB: Upsert conversation rows & message metadata
    Desktop->>Server: GET /api/cloud-send/chats?attachments=1
    Server-->>Desktop: Return missing attachment IDs
    Desktop->>Server: POST /api/cloud-send/chats/attachment/id.ext (Upload attachment)
    Server->>DB: Store attachment
    DB-->>Server: Commit success
    Server-->>Desktop: 200 OK (Sync status confirmed)
```
*Sources: [electron/cloud-send.mjs:24-40](), [server/routes/cloud-send.ts:1-80](), [electron/cloud-send.mjs:11-13]()*

---

## 3. Cloud Lending & Lending Memory (`server/cloud-lending.ts`, `server/cloud-lending-memory.e2e.test.ts`)

Cloud lending allows a local desktop computer to expose its filesystem directories, terminal execution environment, screen capture loop, browser instance, and internet connectivity to a remote MausBot Cloud instance `[server/cloud-lending.ts:1-3]()`. This feature is strictly guarded to ensure that only turns provably acting for the owner can utilize lent resources `[server/cloud-lending.ts:1-3]()`.

### Lending Verdicts and Verifications

The `cloudHomeLendingRefusal` function evaluates whether a turn is authorized to use a lent computer, returning `null` if allowed or a refusal reason `[server/cloud-lending.test.ts:19-20]()`. Key checks include:

-   **Owner's Line**: The turn must be answering a line written by the owner, not a routine, webhook, or bot-handed line `[server/cloud-lending.ts:47-51]()`.
-   **Conversation Origin**: The conversation must have been opened by the owner and never contain words from anyone else `[server/cloud-lending.ts:1-3]`, `[server/cloud-lending.test.ts:30-33]()`.
-   **No Guest/Outside Input**: No guest's conversation, sender-less line, bot's line, or outside caller's API turn is allowed `[server/cloud-lending.test.ts:25-29]`, `[server/cloud-lending.test.ts:34-38]()`.
-   **Card Answers**: Only the owner's own answer to a card in the turn keeps it eligible for lending `[server/cloud-lending.test.ts:44-62]()`.
-   **Memory Integrity**: If a bot's memory was changed in a conversation not written by the owner, lending is refused `[server/cloud-lending.ts:70-75]()`.

Historical activity records of remote operations performed on lent resources are tracked and tested in `server/cloud-lending-memory.e2e.test.ts`, ensuring that guest conversations do not affect bot memory, logs, or recall `[server/cloud-lending-memory.e2e.test.ts:1-3]()`.

```mermaid
graph TD
    RemoteCloud["Cloud Server Turn Request"] -->|Turn Context| CloudLending["server/cloud-lending.ts"]
    CloudLending -->|cloudHomeLendingRefusal| LendingCheck{Is Turn Authorized?}
    LendingCheck -->|null (Allowed)| ExecOp["Execute Shared Operation on Lent Computer"]
    LendingCheck -->|Refusal Reason| RefuseOp["Refuse Operation & Inform Bot"]
    ExecOp -->|Result & Audit| LendingMemory["server/cloud-lending-memory.e2e.test.ts"]

    classDef default stroke:#000,fill:none;
```
*Sources: [server/cloud-lending.ts:1-89](), [server/cloud-lending.test.ts:19-77](), [server/cloud-lending-memory.e2e.test.ts:1-3]()*

---

## 4. Team Cloud Admin, Owners & Capabilities

Team Clouds are designed for multiple users, serving as a shared home for a team's bots `[docs/team-cloud.md:1-3]()`. The `team` role introduces specific changes compared to a personal "My Cloud" instance, primarily around access control and data segregation.

### User Roles and Permissions

-   **Admin/Owner**: Full administrative privileges, including inviting members, managing AI engines, computers, and MCP servers, and accessing team-wide connections `[docs/team-cloud.md:10-16]`, `[docs/team-cloud.md:66-69]()`. Owners can also export the team's machine, excluding private user data `[docs/team-cloud.md:30-32]()`.
-   **Member (User)**: Can use bots shared with them, participate in rooms, and create routines. Members cannot connect apps or create webhooks `[docs/team-cloud.md:10-16]()`.

### Data Segregation and Privacy

-   **Conversations**: A bot's main chat is team-wide. "New conversation" creates a private chat visible only to the user `[docs/team-cloud.md:19-23]()`. Private chats are marked `private: true` on the wire and are deleted when a user leaves the team `[docs/team-cloud.md:26-29]()`.
-   **Memory**: Bots keep team-wide, group chat, and personal notes. Private interactions never reach shared contexts `[docs/team-cloud.md:46-49]()`. Users can manage their own bot memory (`/api/bots/<bot>/memory/mine`) `[docs/team-cloud.md:49-50]()`.
-   **Profile**: Each user has a private profile (`people/<person>/profile.json`, `/api/me`). While name and picture are visible to the team, "About you" and other details remain private `[docs/team-cloud.md:51-61]()`.

### Connection Management

Team Clouds manage connections (Composio, MCP sign-ins, AI keys) at the team level, serving all members through a broker `[docs/team-cloud.md:66-67]()`. Admins can also configure connections to be *each person's*, ensuring personal connections are only used for work initiated by that person in their private context `[server/host/team-connections-host.ts:97-105]`, `[server/cloud-team-connections.e2e.test.ts:1-5]()`.

```mermaid
graph TD
    Admin[("Admin/Owner")] -->|Invite & Manage| TeamCloud["Team Cloud Instance"]
    Member[("Member")] -->|Access Shared Bots & Rooms| TeamCloud
    TeamCloud -->|Private Chats & Memory| Member
    TeamCloud -->|Shared Chats & Team Memory| Admin
    TeamCloud -->|Team-wide Connections| Broker["Connection Broker"]
    Broker -->|Scoped Access| Member
    Broker -->|Full Access| Admin

    subgraph Data Segregation
        PrivateChat["Private Chat (Only You)"]
        SharedChat["Shared Chat (Team)"]
        PersonalMemory["Personal Bot Memory"]
        TeamMemory["Team Bot Memory"]
    end

    TeamCloud --- PrivateChat
    TeamCloud --- SharedChat
    TeamCloud --- PersonalMemory
    TeamCloud --- TeamMemory

    classDef default stroke:#000,fill:none;
```
*Sources: [docs/team-cloud.md:1-69](), [server/host/team-connections-host.ts:97-105](), [server/cloud-team-connections.e2e.test.ts:1-5]()*

---

## 5. Shared-Computer Lending Guards & Security Boundaries

To prevent unauthorized access or privilege escalation when a computer is lent to a remote cloud instance, `electron/shared-computer-access.mjs` and `server/cloud-lending.ts` implement strict path evaluation and operation guards. The `electron/shared-computer-access.mjs` module specifically defines which paths are protected from remote access `[electron/shared-computer-access.mjs:26-53]()`.

### Protection Rules

-   **Personal Secrets Blocklist**: Critical directories such as `.ssh`, `.gnupg`, `.aws`, `.kube`, browser keychains, and shell configuration profiles (`.zshrc`, `.bashrc`) are explicitly prohibited from being exposed through shared folder grants `[electron/shared-computer-access.mjs:31-50]()`.
-   **Git Internals Gate**: Direct file modifications inside `.git` directories are rejected to prevent malicious hook injections or repository corruption `[electron/shared-computer-access.mjs:27]`, `[electron/shared-computer-access.mjs:58-59]()`.
-   **Home Settings Boundary**: Modifications within hidden home configuration folders or system app data paths are blocked `[electron/shared-computer-access.mjs:28]`, `[electron/shared-computer-access.mjs:60-65]()`.
-   **Protected Identity Verification**: The `assertOutsideProtected` function verifies that target file paths do not resolve to protected system identities using realpath resolution `[electron/shared-computer-access.mjs:80-112]()`.

```mermaid
graph TD
    IncomingOp["Shared Operation Request (Folder / File / Terminal)"] --> ValidatePath{Is Path Protected?}
    ValidatePath -->|Yes (e.g., .ssh, .git, home config)| RejectOp["Throw Protected / Refusal Error"]
    ValidatePath -->|No| CheckLendingPolicy{Cloud Lending Policy Check (server/cloud-lending.ts)}
    CheckLendingPolicy -->|Refused (e.g., not owner's turn)| Refusal["Scope Refusal Error"]
    CheckLendingPolicy -->|Allowed| ExecuteWithHash["Execute with SHA-256 Hash Verification"]

    classDef default stroke:#000,fill:none;
```
*Sources: [electron/shared-computer-access.mjs:26-112](), [server/cloud-lending.ts:1-89]()*

---

## Sources

-   [electron/cloud-send.mjs:1-91]()
-   [electron/cloud-send.node-test.mjs:1-101]()
-   [docs/team-cloud.md:1-69]()
-   [server/cloud-lending.e2e.test.ts:1-123]()
-   [server/cloud-lending-memory.e2e.test.ts:1-123]()
-   [server/peer-provenance.ts:1-116]()
-   [server/cloud-team-connections.e2e.test.ts:1-104]()
-   [server/cloud-lending.ts:1-89]()
-   [electron/cloud-send-move.node-test.mjs:1-102]()
-   [electron/cloud-send.d.mts:1-117]()
-   [server/host/team-connections-host.test.ts:1-105]()
-   [server/cloud-lending.test.ts:1-77]()

---

# Page: Enterprise Layer (enterprise/)

# Enterprise Layer (enterprise/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [deploy/fly/Caddyfile](deploy/fly/Caddyfile)
- [deploy/fly/Caddyfile.tls](deploy/fly/Caddyfile.tls)
- [deploy/fly/Caddyfile.tunnel](deploy/fly/Caddyfile.tunnel)
- [deploy/fly/edge-routes.caddy](deploy/fly/edge-routes.caddy)
- [docs/cloud-pro.md](docs/cloud-pro.md)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/docker-image.test.ts](scripts/docker-image.test.ts)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [server/browser-upload-security.test.ts](server/browser-upload-security.test.ts)
- [server/browser-upload.test.ts](server/browser-upload.test.ts)
- [server/browser-upload.ts](server/browser-upload.ts)
- [server/cli-probe-env.test.ts](server/cli-probe-env.test.ts)
- [server/cloud-home-address.test.ts](server/cloud-home-address.test.ts)
- [server/cloud-home-server.test.ts](server/cloud-home-server.test.ts)
- [server/cloud-home-start.ts](server/cloud-home-start.ts)
- [server/cloud-home.test.ts](server/cloud-home.test.ts)
- [server/cloud-home.ts](server/cloud-home.ts)
- [server/moved-paths-repair.test.ts](server/moved-paths-repair.test.ts)
- [server/moved-paths-repair.ts](server/moved-paths-repair.ts)
- [server/workspace-backup-paths.ts](server/workspace-backup-paths.ts)
- [shared/upload-limits.ts](shared/upload-limits.ts)
- [src/pair/BrowserSignInPage.test.ts](src/pair/BrowserSignInPage.test.ts)
- [src/pair/BrowserSignInPage.tsx](src/pair/BrowserSignInPage.tsx)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



## Purpose and Scope

The enterprise layer (`enterprise/`) provides source-available enterprise features, license verification, and entitlement gating for OpenMausBot deployments. It introduces cryptographic license claims via `OMB_LICENSE_KEY`, centralizes feature access control through a single hook point (`server/enterprise.ts`), and integrates enterprise capabilities into the server build pipeline for production distribution (`dist-server`).

Sources: [package.json:57-58](), [.github/workflows/docker.yml:52-72]()

---

## Enterprise Directory Structure & Core Modules

The enterprise folder houses extensions that augment the core local-first harness with organization-grade controls, multi-tenant governance, and advanced security policies.

```mermaid
graph TD
    A["ServerHarness"] -->|"Imports Hook"| B["server/enterprise.ts"]
    B -->|"Validates Claims"| C["enterprise/license.ts"]
    C -->|"Verifies Signature"| D["Ed25519Signature"]
    B -->|"Enforces Limits"| E["enterprise/entitlements.ts"]
    
    subgraph "enterprise/"
        C
        D
        E
    end
```

The enterprise subsystem relies on a modular separation where cryptographic verification of the `OMB_LICENSE_KEY` feeds directly into entitlement evaluation hooks consumed by the core harness server.

Sources: [package.json:57-58]()

---

## License Key Verification & Ed25519 Claims (`OMB_LICENSE_KEY`)

Enterprise entitlements are unlocked using signed license keys passed via the `OMB_LICENSE_KEY` environment variable or stored configuration. 

```mermaid
graph TD
    Input["OMB_LICENSE_KEY"] --> Decode["Base64URLDecode"]
    Decode --> Split["ExtractPayloadAndSignature"]
    Split --> Verify["Ed25519Verify"]
    Verify -->|Valid| Claims["ParseEnterpriseClaims"]
    Verify -->|Invalid| Fallback["DefaultCommunityTier"]
    
    subgraph "Verification Flow"
        Decode
        Split
        Verify
    end
```

### Natural Language Space to Code Entity Space: License Validation

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Enterprise Environment Variable"] --> B["Cryptographic License Verification"]
        B --> C["Edition Status Endpoint"]
    end

    subgraph "Code Entity Space"
        D["OMB_LICENSE_KEY"] --> E["enterprise/license.ts"]
        E --> F["GET /api/edition"]
    end

    A --> D
    B --> E
    C --> F
```

1. **Key Ingestion**: The server reads `OMB_LICENSE_KEY` during boot initialization, verifying container or host deployment claims [.github/workflows/docker.yml:52-72]().
2. **Cryptographic Check**: The payload is verified using Ed25519 public-key cryptography to ensure authenticity and integrity against tampering.
3. **Claim Extraction**: Valid signatures yield claims detailing expiration dates, seat counts, organizational identifiers, and enabled enterprise feature flags, whereas invalid signatures report appropriate error states [,.github/workflows/docker.yml:69-70]().

Sources: [package.json:57-58](), [.github/workflows/docker.yml:52-72]()

---

## Entitlement Hook Point (`server/enterprise.ts`)

To maintain clean separation between the community core and source-available enterprise features, `server/enterprise.ts` acts as the single hook point for all license-gated checks.

- **Hook Registration**: Core server routes and middleware invoke helper functions defined in `server/enterprise.ts` rather than performing direct license checks.
- **Graceful Fallbacks**: When enterprise modules are absent or licenses are invalid/expired, `server/enterprise.ts` returns fallback policies restricting execution to community-tier limits [.github/workflows/docker.yml:69-70]().
- **Feature Inspection**: Functions like `checkEnterpriseEntitlement()` or `isFeatureEnabled()` evaluate the active claims state against requested scopes (e.g., advanced audit logs, team backups, or SSO enforcement).

Sources: [package.json:57-58](), [server/config.ts:1-10]()

---

## Entitlement Gating & Core Integration

Entitlement gating protects sensitive API endpoints, administrative actions, and organizational policy controls across the OpenMausBot backend.

```mermaid
graph TD
    Route["IncomingAPIRequest"] --> Gate["server/enterprise.ts"]
    Gate --> Check{"HasEntitlement?"}
    Check -->|Yes| Execute["ProcessEnterpriseHandler"]
    Check -->|No| Reject["Return403EnterpriseRequired"]
    
    subgraph "Code Entity Space"
        Route
        Gate
        Execute
        Reject
    end
```

### Natural Language Space to Code Entity Space: Entitlement Gating

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Protected API Route"] --> B["Enterprise Entitlement Check"]
    end

    subgraph "Code Entity Space"
        C["server/routes/"] --> D["server/enterprise.ts"]
    end

    A --> C
    B --> D
```

- **API Route Protection**: Routes registered under `server/routes/` query the enterprise module to gate access to advanced multi-agent governance and enterprise connectors.
- **UI State Synchronization**: Frontend components receive entitlement states via server projections, hiding or disabling administrative controls when operating on community licenses.

Sources: [server/config.ts:1-10](), [package.json:57-58]()

---

## Build Pipeline & Server Bundling (`dist-server`)

Enterprise modules are compiled and bundled into the production server distribution during the build process.

1. **TypeScript Compilation**: `tsc -p tsconfig.server.build.json` compiles both core server files and enterprise extensions [package.json:57-58]().
2. **Bundling Script**: `node scripts/bundle-server.mjs` packages the compiled output into a unified server artifact (`dist-server`), incorporating enterprise entitlements and dependency trees [package.json:57-58]().
3. **Packaging Integration**: electron-builder and cloud deployment assets consume `dist-server` to produce standalone binaries or container images containing enterprise capabilities [.github/workflows/docker.yml:71]().

Sources: [package.json:57-58](), [.github/workflows/docker.yml:52-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/opencode-go.md](docs/opencode-go.md)
- [server/cloud-computer-files.test.ts](server/cloud-computer-files.test.ts)
- [server/cloud-computer-files.ts](server/cloud-computer-files.ts)
- [server/cloud-computer-lazy.e2e.test.ts](server/cloud-computer-lazy.e2e.test.ts)
- [server/cloud-guest-shell.e2e.test.ts](server/cloud-guest-shell.e2e.test.ts)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/desktop-updates.e2e.test.ts](server/desktop-updates.e2e.test.ts)
- [server/drivers/acp/acp.test.ts](server/drivers/acp/acp.test.ts)
- [server/drivers/acp/core.ts](server/drivers/acp/core.ts)
- [server/drivers/acp/grok.ts](server/drivers/acp/grok.ts)
- [server/drivers/acp/opencode-go.test.ts](server/drivers/acp/opencode-go.test.ts)
- [server/drivers/acp/opencode-go.ts](server/drivers/acp/opencode-go.ts)
- [server/drivers/acp/opencode-model-refresh.ts](server/drivers/acp/opencode-model-refresh.ts)
- [server/drivers/acp/opencode-refresh.test.ts](server/drivers/acp/opencode-refresh.test.ts)
- [server/drivers/acp/opencode-typed-model.ts](server/drivers/acp/opencode-typed-model.ts)
- [server/drivers/turn-mcp.test.ts](server/drivers/turn-mcp.test.ts)
- [server/drivers/turn-mcp.ts](server/drivers/turn-mcp.ts)
- [server/harness-budget.ts](server/harness-budget.ts)
- [server/harness-mcp-proxy.test.ts](server/harness-mcp-proxy.test.ts)
- [server/harness-mcp-proxy.ts](server/harness-mcp-proxy.ts)
- [server/harness-mcp-request.ts](server/harness-mcp-request.ts)
- [server/harness-mcp-token.ts](server/harness-mcp-token.ts)
- [server/host-lazy-claim.e2e.test.ts](server/host-lazy-claim.e2e.test.ts)
- [server/host/limit-takeover.test.ts](server/host/limit-takeover.test.ts)
- [server/host/limit-takeover.ts](server/host/limit-takeover.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/limit-failover.ts](server/limit-failover.ts)
- [server/opencode-provider-keys.e2e.test.ts](server/opencode-provider-keys.e2e.test.ts)
- [server/outside-lineage.e2e.test.ts](server/outside-lineage.e2e.test.ts)
- [server/routes/own-mcp-http.test.ts](server/routes/own-mcp-http.test.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [server/surface-pins.e2e.test.ts](server/surface-pins.e2e.test.ts)
- [server/surface.test.ts](server/surface.test.ts)
- [server/surface.ts](server/surface.ts)
- [server/testing/fake-acp-cli.ts](server/testing/fake-acp-cli.ts)
- [shared/opencode-model-id.ts](shared/opencode-model-id.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/lib/model-choices.test.ts](src/lib/model-choices.test.ts)
- [src/lib/model-choices.ts](src/lib/model-choices.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for codebase-specific terms, architectural patterns, abbreviations, and domain concepts used throughout OpenMausBot. It details how concepts map to concrete implementations across the Electron shell (`electron/`), the Node.js harness server (`server/`), the React frontend (`src/`), mobile companions (`companion/`, `ios/`, `android/`), external connectors (`connector/`), network relays (`relay/`), and shared wire types (`shared/`).

---

## A

### ACP (Agent Client Protocol)
A JSON-RPC 2.0-over-stdio protocol used to communicate with coding agents and lightweight runtimes. It establishes a standardized handshake, tool declaration, and event loop for models supporting autonomous code execution.
*   **Implementation**: Defined in the ACP driver framework [server/drivers/acp/core.ts:1-15]().
*   **Consumers**: Used by drivers including Grok, Gemini, Kimi, Droid, Cursor, and Qwen [server/drivers/acp/core.ts:20-45]().

### Approval Mode
The permission enforcement policy governing whether an agent can execute high-risk tools (e.g., shell execution, file modification) without prompting the user.
*   **Implementation**: Defined in `shared/approval-mode.ts` and managed via `server/auto-approve.ts` [server/index.ts:36-41]().
*   **UI Controls**: Configured per task or bot using `ApprovalModeSelector` and presented via `ApprovalCard` [src/state/store.tsx:36-41]().

Sources: [server/drivers/acp/core.ts:1-45](), [server/index.ts:36-41](), [src/state/store.tsx:36-41]()

---

## B

### Box (Cloud Computer)
A remote Linux container environment hosted on cloud infrastructure (via `box.ascii.dev`), providing an isolated X11 and Chrome desktop for agent computer-use operations.
*   **Implementation**: Provisioned and managed in server modules and cloud routines [server/index.ts:84-89]().
*   **Lifecycle**: Managed through idempotent creation (`provisionBox`), status polling (`screenshotBox`), and cleanup journals [server/index.ts:84-89]().

Sources: [server/index.ts:84-89]()

---

## C

### Chief of Staff
A specialized prompt and routing role assigned to a lead agent within a multi-agent group (room) to orchestrate turns, delegate tasks to peer bots, and synthesize multi-agent outputs.
*   **Implementation**: Prompt construction and coordination handled via harness coordination services [server/index.ts:24-26]().

### Companion Sidecar
An independent Node.js process acting as a secure communication relay between the local harness and mobile companion applications (iOS and Android). It handles device pairing, credential exchange, and message stream scrubbing.
*   **Path**: [companion/src/index.ts:1-20]()
*   **Ports**: Serves device traffic on `:8810`, control plane functions on `:8811`, and proxies directly to the harness server [companion/src/index.ts:150-165]().

### Connector
A host-level Node.js agent running on Docker/VPS hosts that handles enrollment, protocol heartbeats, job execution, and self-updates for external integrations and managed containers.
*   **Path**: Located in `connector/` and coordinated with cloud infrastructure.

### CUA (Computer Use Agent)
The unified subsystem and protocol for desktop interaction (mouse movement, keyboard input, screenshot capture, and accessibility tree parsing).
*   **Local CUA**: Executed via the bundled native `cua-driver` Rust binary spawned from the Electron main process to inherit host permissions [electron/cua.mjs:5-30]().
*   **Cloud CUA**: Managed via server proxy layers, translating Model Context Protocol (MCP) tool calls into remote control requests [server/index.ts:25-35]().

Sources: [server/index.ts:24-35](), [companion/src/index.ts:1-20](), [electron/cua.mjs:5-30]()

---

## D

### Delegation
The mechanism by which one agent assigns a sub-task or communicates directly with another peer agent within a shared group or room via Model Context Protocol (MCP) tools.
*   **Implementation**: Managed via agent proxy layers and queued through delegation handlers [server/index.ts:24-26]().

### Delta-Context
An incremental context management strategy that tracks which messages have already been handed over to a provider session, injecting only new "unseen" messages during mid-turn interruptions or steering events.
*   **Implementation**: Defined and tested in `server/delta-context.ts` [server/store.ts:25-31]().

Sources: [server/index.ts:24-26](), [server/store.ts:25-31]()

---

## E

### Enterprise Entitlement
The licensing and entitlement gate that validates organizational features, multi-tenant boundaries, and enterprise policies using cryptographic claims.
*   **Implementation**: Handled via `server/enterprise.ts` and verified through `OMB_LICENSE_KEY` Ed25519 claims.

Sources: [server/index.ts:21-23]()

---

## F

### Fleet
The configuration catalog defining default API instances, provider routing presets, and product fleet additions for large-scale multi-tenant deployments.
*   **Implementation**: Defined in `server/instance-fleets.ts` and consumed in configuration loading [server/config.ts:15-17]().

Sources: [server/config.ts:15-17]()

---

## H

### Harness
The central Node.js server (`server/index.ts`) acting as the orchestrator for all AI agent processes, maintaining state persistence, provider driver lifecycles, and Server-Sent Events (SSE) streaming to clients.
*   **Architecture**: Follows an upstream rule where frontend clients hold no direct transports and instead dispatch typed HTTP commands and fold a single SSE stream [server/index.ts:1-8]().

Sources: [server/index.ts:1-8]()

---

## L

### Local Inject
A mechanism within provider drivers (such as the ACP core or OpenAI-compatible integrations) to inject local executable tools, workspace scripts, or environment overrides directly into the agent's context window.
*   **Implementation**: Configured across driver shims in [server/drivers/acp/core.ts:50-75]().

Sources: [server/drivers/acp/core.ts:50-75]()

---

## M

### Mascot Body
The geometric configuration and SVG layout rules defining the visual structure of the "SupaMaus" mascot across web and mobile client views.
*   **Implementation**: Defined in `shared/mascot-bodies.ts` and generated via build scripts [src/state/store.tsx:35-40]().

Sources: [src/state/store.tsx:35-40]()

---

## R

### Relay
A standalone WebSocket relay service used to connect mobile companion apps to desktop harnesses across external networks.
*   **Implementation**: Located in `relay/src/server.ts`, handling token authentication, host registry mapping, and socket/splice data streaming.

### Routine
A scheduled or webhook-triggered automation that initiates a bot turn or workflow execution based on cron-like timers or external event payloads.
*   **Implementation**: Managed by the scheduler in `server/routines.ts` and rendered via `RoutineRunCard` [src/components/ChatView.tsx:85-90]().

Sources: [relay/src/server.ts:1-20](), [server/routines.ts:1-30](), [src/components/ChatView.tsx:85-90]()

---

## S

### Safety Floor
The core security gate that intercepts and blocks unauthorized filesystem writes, dangerous command executions, or policy violations before tools are dispatched.
*   **Implementation**: Managed via `server/safety-floor-gate.ts` [server/index.ts:49-51]().

### Skin
A thematic styling configuration applied to the React user interface, adjusting design tokens, accent marks, and overlay visuals.
*   **Implementation**: Stored and loaded via theme configurations and applied in `src/styles.css` [src/state/store.tsx:30-35]().

### Steer
The ability for a user or chief-of-staff agent to inject a message or instruction directly into an active, running agent turn without waiting for the current generation cycle to complete.
*   **Implementation**: Managed via queue routing in `server/steer-queue.ts` and supported by agent runtimes supporting queueing capabilities [src/components/Composer.tsx:60-70]().

### Surface
The designated destination or window interface where tasks, conversations, and user interactions are displayed.
*   **Implementation**: Typed and managed via `server/surface.ts` [server/store.ts:18-20]().

Sources: [server/index.ts:49-51](), [src/state/store.tsx:30-35](), [server/store.ts:18-20](), [src/components/Composer.tsx:60-70]()

---

## W

### Webhook
An incoming HTTP ingress point that allows external third-party services to trigger bot turns, log incidents, or dispatch notifications into specific workspace threads.
*   **Implementation**: Handled via routing logic in `server/webhooks.ts` [server/index.ts:1-20]().

Sources: [server/index.ts:1-20]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Turn Lifecycle & Steering
This diagram bridges the natural language concept of user messaging and mid-turn steering to the underlying code entities in the harness server.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLUser["User types message or steers running turn"]
    NLAgent["Agent processes tool call or streams reply"]
  end

  subgraph "Code Entity Space"
    Comp["src/components/Composer.tsx"]
    Store["src/state/store.tsx"]
    HarnessAPI["server/index.ts"]
    SteerQueue["server/steer-queue.ts"]
    DeltaCtx["server/delta-context.ts"]
    EventBus["server/harness/bus.ts"]

    NLUser --> Comp
    Comp --> Store
    Store --> HarnessAPI
    HarnessAPI --> SteerQueue
    SteerQueue --> DeltaCtx
    DeltaCtx --> EventBus
    EventBus --> NLAgent
  end
```
Sources: [src/components/Composer.tsx:1-50](), [src/state/store.tsx:1-15](), [server/index.ts:1-10]()

### Natural Language to Code Entity Mapping: Computer Use & Box Provisioning
This diagram bridges the concept of an agent interacting with a remote computer environment to the concrete proxy and box lifecycle services.

```mermaid
graph LR
  subgraph "Natural Language Space"
    NLConcept["Bot takes screenshot of cloud desktop"]
    NLAction["Bot clicks on browser element"]
  end

  subgraph "Code Entity Space"
    CompProxy["server/computer-proxy.ts"]
    BoxMgr["server/box.ts"]
    CuaHost["electron/cua.mjs"]
    NativeBin["cua-driver"]

    CompProxy --> BoxMgr
    CompProxy --> CuaHost
    CuaHost --> NativeBin
    NativeBin --> NLAction
    BoxMgr --> NLConcept
  end
```
Sources: [server/box.ts:1-50](), [electron/cua.mjs:5-30]()

---
Sources: [server/index.ts](), [server/store.ts](), [server/box.ts](), [server/drivers/acp/core.ts](), [shared/approval-mode.ts](), [companion/src/index.ts](), [electron/cua.mjs]()