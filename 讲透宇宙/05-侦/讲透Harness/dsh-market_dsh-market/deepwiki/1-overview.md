<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/index.ts](src/index.ts)
- [src/settings.ts](src/settings.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)

</details>



`dsh-market` is the visual plugin marketplace for the **DeepSeek Harness (DSH)** ecosystem. It allows users to browse, search, and perform one-click installations of community plugins directly from the DSH settings interface, eliminating the need for manual CLI operations or YAML configuration for most common tasks.

### Purpose and Scope
The primary goal of `dsh-market` is to lower the barrier to entry for DSH customization. It bridges the gap between the curated plugin registry and the local DSH profile by managing the full lifecycle of plugin acquisition, dependency resolution (via `pnpm`), and hot-mounting into the running application.

The codebase is split into two primary layers:
1.  **Host (Server):** A Node.js-based Cordis plugin that runs alongside the DSH server, managing filesystem operations, process restarts, and `pnpm` execution.
2.  **Client (Browser):** A React-based UI injected into the DSH settings panel, providing a modern App Store-like experience.

### System Integration
`dsh-market` operates as a standard Cordis plugin within DSH [src/index.ts:11-11](). It integrates with core DSH services including `webServer`, `loader`, `slots`, and `locale` [src/client/index.ts:75-75]().

#### Architecture Bridge
The following diagram illustrates how natural language concepts map to specific code entities and services within the DSH ecosystem.

**DSH Market Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Market UI"]
        B["One-Click Install"]
        C["Process Restart"]
        D["Configuration"]
    end

    subgraph "Code Entity Space"
        A1["MarketSection Component"]
        B1["mountMarketRoutes /install"]
        C1["scheduleRestart function"]
        D1["MarketSettings Schema"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    subgraph "DSH Services (Cordis)"
        S1["ctx.webServer"]
        S2["ctx.slots"]
        S3["ctx.loader"]
        S4["ctx.desktopPnpm"]
    end

    B1 -.-> S1
    A1 -.-> S2
    C1 -.-> S3
    B1 -.-> S4
```
**Sources:** [src/index.ts:48-50](), [src/client/index.ts:89-92](), [src/settings.ts:31-37](), [src/routes.ts:8-8]().

### Subsystem Navigation

The project is organized into several major subsystems, each detailed in its own documentation page:

#### 1. Getting Started & Installation
Covers the initial setup using the `dsh plugin` CLI command and environment requirements like `pnpm` and Node.js.
*   **Key Concept:** `dsh plugin --profile web add dshmarket` [README.md:26-28]().
*   **Details:** See [Getting Started & Installation](#1.1).

#### 2. Configuration Reference
Details user-facing settings, specifically the `allowRestart` toggle which is critical for users running DSH under process supervisors like `systemd` or `pm2`.
*   **Key Code:** `MarketSettings` interface [src/settings.ts:31-33]().
*   **Details:** See [Configuration Reference](#1.2).

#### 3. Architecture & Layers
Deep dive into the dual-layer architecture.
*   **Host Layer:** Manages the `webServer` routes and `loader` interactions [src/index.ts:49-49]().
*   **Client Layer:** Handles React injection via the `settings.section` slot [src/client/index.ts:89-89]().
*   **API:** REST endpoints for status, installation, and diagnostics.

#### 4. Plugin Lifecycle
The journey of a plugin from discovery in the `awesome-dsh-plugin` registry to hot-mounting in the browser.
*   **Key Concept:** `cordis.patch.yml` as the durable toggle layer [README.md:47-47]().

#### 5. Profile & Diagnostics
How the market analyzes the `package.json` and `pnpm-lock.yaml` of a DSH profile to detect conflicts and suggest optimal load orders.
*   **Key Concept:** The `AI Fix` feature for diagnostic resolution [README.md:55-56]().

### Environment Discrimination
The market behaves differently depending on whether it is running in a standard CLI environment or inside **DSH Desktop**. In Desktop mode, process management is delegated to the shell, and `allowRestart` is forcibly disabled to prevent bypassing the Electron lifecycle [src/index.ts:71-81]().

**Host Environment Logic**
```mermaid
graph TD
    node_start["apply(ctx, config)"]
    check_desktop{"ctx.get('desktopProfiles')?"}
    
    check_desktop -- "No (CLI)" --> cli_flow["installMarketSettings()"]
    cli_flow --> mount_routes["mountMarketRoutes(host, resolved)"]
    
    check_desktop -- "Yes (Desktop)" --> desktop_inject["inject(['desktopPnpm'])"]
    desktop_inject --> create_runtime["createDesktopPluginRuntime()"]
    create_runtime --> mount_desktop["mountMarketRoutes(host, resolved, runtime)"]
    
    subgraph "Settings Behavior"
        cli_flow --> restart_true["allowRestart: user controlled"]
        mount_desktop --> restart_false["allowRestart: false (forced)"]
    end
```
**Sources:** [src/index.ts:48-92](), [src/settings.ts:51-67](), [tests/index-desktop.spec.ts:85-111]().

---

