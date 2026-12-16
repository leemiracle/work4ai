<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 1 OpenMausBot Overview · fetched 2026-11-19 -->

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

