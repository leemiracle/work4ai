<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



This page provides a high-level overview of the main runtime components in the HumanLayer (RIPTIDE) architecture: the Hono/oRPC API service, the host daemon, the web UI, desktop shells (Electron and Tauri), CLI tools, and the cloud admin application. It explains their roles and how they communicate across machines and client environments.

For deep technical details, see the child pages:
- [Riptide API (oRPC + Hono)](#2.1)
- [Riptide Daemon](#2.2)
- [Riptide UI](#2.3)
- [Desktop Shells (Electron and Tauri)](#2.4)
- [CLI Tools](#2.5)
- [Riptide Cloud Admin App](#2.6)

---

## Component Architecture Overview

```mermaid
graph TB
    subgraph ClientSpace["Client Applications"]
        UI["AppLayout<br/>apps/riptide-ui"]
        Cloud["CloudAdminApp<br/>apps/riptide-cloud"]
        Native["TauriWrapper<br/>apps/riptide-native"]
        Electron["ElectronMain<br/>apps/riptide-electron"]
    end

    subgraph EdgeProxy["Sync & Proxy"]
        Proxy["ElectricProxy<br/>apps/riptide-electric-proxy"]
    end

    subgraph CoreBackend["Backend Services"]
        API["ApiBootstrap<br/>apps/riptide-api/src/app.ts"]
        Daemon["DaemonRunner<br/>apps/riptide-daemon"]
    end

    subgraph CLIApps["CLI & Tooling"]
        CLI["HumanLayerCLI<br/>apps/cli"]
        LinearCLI["LinearCLI<br/>apps/linear-cli"]
    end

    UI -->|"oRPC Client"| API
    Cloud -->|"Electric SQL Sync"| Proxy
    Native --> UI
    Electron -->|"Effect RPC"| UI
    Proxy --> API
    Daemon -->|"Daemon Contract"| API
    CLI -->|"Daemon / API"| Daemon
    LinearCLI --> CLI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Figure 2.1:** High-level topology of RIPTIDE runtime components, mapping client entrypoints, synchronization boundaries, and core backend services.

Sources: [README.md:9-20](), [CLAUdes.md:8-25]()

---

## 2.1 Riptide API (oRPC + Hono)

`apps/riptide-api` serves as the primary backend orchestration hub built with Hono and oRPC [README.md:13](). It bootstraps via `app.ts`, exposing structured routers split into separate API-side and daemon-side contract hierarchies (`riptide-api-contract`) [CLAUDE.md:24]. It manages authentication through WorkOS integration, handles webhooks, executes business logic via an effects layer, and interacts with the Postgres database.

For complete implementation details, see [Riptide API (oRPC + Hono)](#2.1).

Sources: [README.md:13](), [CLAUDE.md:14,24]()

---

## 2.2 Riptide Daemon

`apps/riptide-daemon` is a Bun and TypeScript daemon that runs locally on user machines [README.md:11](). It manages agent process lifecycles (such as `claudecode` and `codelayer`), synchronizes local state collections via Electric SQL and TanStack DB, runs event subscriptions and plugins, and handles managed daemon startup.

For complete implementation details, see [Riptide Daemon](#2.2).

Sources: [README.md:11](), [CLAUDE.md:16]()

---

## 2.3 Riptide UI

`apps/riptide-ui` provides the primary web and embedded application interface [README.md:9](). Built using TanStack Router for navigation and TanStack DB collections synced via the electric proxy, it organizes views into domains and modules, integrates an oRPC client, provides a comprehensive hotkeys catalog, and supports minimalist and mobile variants.

For complete implementation details, see [Riptide UI](#2.3).

Sources: [README.md:9](), [CLAUDE.md:21]()

---

## 2.4 Desktop Shells (Electron and Tauri)

Desktop packaging is handled across two packages: `apps/riptide-electron` (featuring a main process communicating with the renderer via Effect RPC) and `apps/riptide-native` (a Tauri wrapper around `riptide-ui`) [README.md:10](). These shells manage native window capabilities, tray icons, distribution packaging, and auto-updater integrations.

For complete implementation details, see [Desktop Shells (Electron and Tauri)](#2.4).

Sources: [README.md:10](), [CLAUDE.md:19,25]()

---

## 2.5 CLI Tools

`apps/cli` packages the HumanLayer command-line interface for daemon management, authentication, and command dispatch, while also shipping the bundled daemon [README.md:12](). Additionally, `apps/linear-cli` provides specialized workflows for Linear ticket interactions.

For complete implementation details, see [CLI Tools](#2.5).

Sources: [README.md:12,19](), [CLAUDE.md:9,10]()

---

## 2.6 Riptide Cloud Admin App

`apps/riptide-cloud` is a Vite and React application dedicated to cloud-side administration [README.md:15](). It manages organizations, user invites, settings, and install flows, leveraging Electric SQL sync and an oRPC client connection to communicate with the hosted backend.

For complete implementation details, see [Riptide Cloud Admin App](#2.6).

Sources: [README.md:15](), [CLAUDE.md:15]()

---

## Inter-Component Communication Flow

```mermaid
graph LR
    subgraph DaemonHost["Local Host Machine"]
        DaemonApp["RiptideDaemon<br/>apps/riptide-daemon"]
        AgentProc["CodingAgentProcess<br/>claudecode / codelayer"]
    end

    subgraph CloudCloud["Cloud Infrastructure"]
        CloudAPI["RiptideApi<br/>apps/riptide-api"]
        PostgresDB["PostgreSQL<br/>packages/db"]
        ProxyLayer["ElectricProxy<br/>apps/riptide-electric-proxy"]
    end

    subgraph UserClients["User Interfaces"]
        DesktopUI["RiptideUI / Electron / Native<br/>apps/riptide-ui"]
    end

    DaemonApp -->|"Daemon oRPC Contracts"| CloudAPI
    DaemonApp -->|"Spawns & Monitors"| AgentProc
    CloudAPI -->|"Persists state"| PostgresDB
    PostgresDB -->|"Replication Shapes"| ProxyLayer
    ProxyLayer -->|"Electric Sync"| DesktopUI
    DesktopUI -->|"API oRPC Calls"| CloudAPI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Figure 2.2:** End-to-end communication pathways between local daemon hosts, cloud API services, synchronization proxies, and client user interfaces.

Sources: [README.md:9-17](), [CLAUDE.md:14-24]()

---

