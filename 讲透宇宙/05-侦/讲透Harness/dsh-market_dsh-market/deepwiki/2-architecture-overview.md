<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 2 Architecture Overview · fetched 2026-11-13 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/index.ts](src/index.ts)
- [src/routes.ts](src/routes.ts)
- [src/settings.ts](src/settings.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)

</details>



The `dsh-market` plugin implements a dual-layered architecture designed to bridge the gap between a web-based user interface and the underlying Node.js host environment of DeepSeek Harness (DSH). It leverages the **Cordis** plugin framework to integrate seamlessly with both the server-side DSH runtime and the client-side React application.

## Dual Host/Client Architecture

The system is split into two distinct execution environments that communicate over a local HTTP API. This separation ensures that heavy filesystem operations and process management (like `pnpm` execution) remain on the host, while the user interaction remains fluid in the browser.

### System Overview Diagram

This diagram maps the high-level conceptual layers to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Client (Browser Space)"
        A["MarketSection (React)"] -- "fetches" --> B["/dsh-market/status"]
        A -- "triggers" --> C["/dsh-market/install"]
        D["InstallToast"] -- "notifies" --> A
    end

    subgraph "Host (Node.js Space)"
        E["mountMarketRoutes"] -- "registers" --> F["HTTP Endpoints"]
        F -- "calls" --> G["runDshPlugin (pnpm)"]
        F -- "reads/writes" --> H["package.json / cordis.patch.yml"]
        I["MarketHost"] -- "provides" --> E
    end

    C -.-> F
    B -.-> F
```
**Sources:** [src/routes.ts:2-9](), [src/client/index.ts:71-76](), [src/index.ts:48-50]()

## Core Architectural Layers

### 1. Host (Server) Layer
The host layer is a Cordis plugin that mounts HTTP routes and provides the execution engine for plugin management. It handles the complexity of distinguishing between standard CLI environments and the **DSH Desktop** runtime.

*   **Entry Point:** The `apply` function in `src/index.ts` [src/index.ts:48-92]() initializes the host.
*   **Routing:** `mountMarketRoutes` registers all `/dsh-market/*` endpoints [src/routes.ts:135-154]().
*   **Execution:** The `PluginCommandRuntime` abstraction allows the market to run `pnpm` commands either via a direct shell or through a delegated Desktop service [src/routes.ts:22-25](), [src/index.ts:71-74]().

For details, see [Host (Server) Layer](#2.1).

### 2. Client (Browser) Layer
The client is a React-based UI bundle injected into the DSH settings interface via the **Slot system**. It provides a "Market" section where users can browse, install, and configure plugins.

*   **Injection:** Uses `ctx.slots.inject` to place the `MarketSection` into the `settings.section` slot [src/client/index.ts:89-91]().
*   **State:** Manages local UI state and polls the host's status endpoint to reflect real-time installation progress [src/client/MarketSection.tsx:96-104]().
*   **Localization:** Integrates with the DSH locale service for English and Chinese support [src/client/index.ts:86-87]().

For details, see [Client (Browser) Layer](#2.2).

### 3. HTTP API Bridge
The two sides communicate via a set of RESTful endpoints. This bridge is secured by a **Same-Origin Policy** and a **Mutation Lock** (`withMutationLock`) to prevent concurrent modifications to the profile's `package.json`.

| Endpoint | Purpose | Key Function |
| :--- | :--- | :--- |
| `/dsh-market/status` | Returns current profile state and active task progress | `readInstalled` [src/routes.ts:26]() |
| `/dsh-market/install` | Triggers `pnpm add` for a specific plugin | `runDshPlugin` [src/routes.ts:23]() |
| `/dsh-market/patch` | Toggles plugins via `cordis.patch.yml` | `enableRow` / `disableRow` [src/routes.ts:38]() |
| `/dsh-market/restart` | Requests a host process relaunch | `scheduleRestart` [src/routes.ts:35]() |

For details, see [HTTP API Reference](#2.3).

## Slot-Based UI Injection Model

The client-side integration relies on the `SlotsService`. Instead of modifying the DSH core UI, `dsh-market` registers its components to specific "slots" defined by the host application.

```mermaid
graph LR
    subgraph "DSH Shell"
        S1["'settings.section' Slot"]
        S2["'shell.overlay' Slot"]
        S3["'settings.plugin.item' Slot"]
    end

    subgraph "dsh-market Components"
        C1["MarketSection"] -- "registers to" --> S1
        C2["InstallToast"] -- "registers to" --> S2
        C3["SettingsCard"] -- "registers to" --> S3
    end
```
**Sources:** [src/client/index.ts:89-129]()

## Configuration & Settings

The market's own behavior (such as `allowRestart`) is managed through the `dsh-settings` service. This allows users to toggle host-level capabilities directly from the plugin configuration UI, which are then persisted in the profile's configuration files.

*   **Settings Schema:** Defined using `schemastery` in `src/settings.ts` [src/settings.ts:34-37]().
*   **Persistence:** Changes to `MarketSettings` are immediately reflected in the `resolved` config used by the host routes [src/settings.ts:51-66]().

**Sources:** [src/settings.ts:1-21](), [src/client/SettingsCard.tsx:50-60]()

---

