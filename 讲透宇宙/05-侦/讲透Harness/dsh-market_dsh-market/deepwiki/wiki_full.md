# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/index.ts](src/index.ts)
- [src/settings.ts](src/settings.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)

</details>



This page details the installation and initialization process of `dsh-market` within a DeepSeek Harness (DSH) environment. It covers the dual-layer setup (Host and Client), the CLI-driven installation flow, and the process management requirements for features like one-click restarts.

## Overview

`dsh-market` is integrated into DSH as a Cordis plugin. It provides a curated marketplace for discovery, installation, and management of plugins and themes [README.md:12-22](). The installation requires `dsh web` version `0.1.0-rc.6` or newer to support the necessary UI primitives [README.md:32-34]().

### Environment Requirements
*   **Node.js**: Required for the host process and CLI operations.
*   **pnpm**: Used as the primary package manager for plugin lifecycle operations. The market includes a "Zero Jargon" provisioner that can automatically install `pnpm` if it is missing [README.md:49-49](), [src/dsh-cli.ts:147-147]().
*   **DeepSeek Harness**: Must be running a profile (defaulting to `web`) [src/index.ts:53-56]().

---

## Installation Flow

The standard installation follows a CLI-to-UI transition.

### 1. CLI Installation
The market is added to a specific DSH profile using the `dsh` command-line interface.

```sh
dsh plugin --profile web add dshmarket
```
*Source: [README.md:26-28]()*

This command triggers `pnpm add dshmarket` within the profile directory [src/dsh-cli.ts:108-111](). The host process re-invokes the CLI that launched it by resolving `process.argv[1]` to ensure consistency between global, local, or source-based installations [src/dsh-cli.ts:112-124]().

### 2. Host Activation
Upon restarting the DSH profile, the `dsh-market` host entry point is executed.

1.  **Context Injection**: The plugin waits for `webServer` and `loader` services [src/index.ts:49-49]().
2.  **Profile Resolution**: The plugin determines which profile it is managing by checking the `--profile` flag in `process.argv` [src/index.ts:41-46]().
3.  **Route Mounting**: It mounts HTTP API endpoints (e.g., `/dsh-market/status`, `/dsh-market/install`) via `mountMarketRoutes` [src/index.ts:62-62]().
4.  **Settings Registration**: If the `settings` service is available (DSH `rc.7+`), it installs the `allowRestart` configuration toggle [src/index.ts:61-61]().

### 3. Client Injection
The client-side React bundle is injected into the DSH interface using the slot system [src/client/index.ts:89-91]().

1.  **Primitive Check**: The client verifies the presence of `Menu`, `DisclosureRow`, `Tooltip`, and `Toast` in the `@deepseek-ai/dsh-client-ui-primitives` module [src/client/index.ts:25-29]().
2.  **Slot Registration**:
    *   `settings.section`: Adds the "Plugin Market" tab to the Settings dialog [src/client/index.ts:89-91]().
    *   `settings.plugin.item`: Adds the configuration card for the market itself [src/client/index.ts:116-121]().
    *   `shell.overlay`: Mounts the `InstallToast` for global progress notifications [src/client/index.ts:125-129]().

---

## Technical Architecture: First Run

The following diagram illustrates the sequence of events when `dsh-market` is first loaded by the DSH host.

**System Initialization Sequence**

```mermaid
sequenceDiagram
    participant Host as DSH Host (Cordis)
    participant Plugin as dsh-market (Host)
    participant CLI as dsh-cli.ts
    participant Client as dsh-market (Client)
    participant UI as DSH UI (Browser)

    Host->>Plugin: apply(ctx, config)
    Plugin->>Plugin: argvProfile()
    Note over Plugin: Resolves profile (e.g., "web")
    
    Plugin->>CLI: probePnpm()
    alt pnpm missing
        Plugin->>UI: Show "Zero Jargon" Setup
        UI->>CLI: provisionPnpm()
        CLI->>CLI: npm install -g pnpm
    end

    Plugin->>Host: mountMarketRoutes()
    Host->>Client: Load client.js bundle
    Client->>Client: missingPrimitives() check
    
    alt Primitives Valid
        Client->>UI: inject("settings.section", MarketSection)
        Client->>UI: inject("shell.overlay", InstallToast)
    else Primitives Missing
        Client->>UI: console.warn (Disable Market)
    end
```
*Sources: [src/index.ts:48-63](), [src/dsh-cli.ts:146-147](), [src/client/index.ts:76-104]()*

---

## Process Management & Restart Logic

A critical feature of the market is the ability to restart the DSH host to apply changes that cannot be hot-reloaded [README.md:48-48]().

### The `allowRestart` Setting
Users can control the restart behavior via **Settings → Plugins → Plugin configuration** [README.md:51-51]().

| Value | Behavior | Use Case |
| :--- | :--- | :--- |
| `true` (Default) | Market can trigger a detached replacement process. | Standard CLI usage. |
| `false` | Restart button is hidden; pending changes notice remains. | Managed environments (systemd, pm2, launchd). |

*Source: [src/settings.ts:31-37](), [README.md:69-69]()*

### Implementation Details
*   **Security**: The restart endpoint requires a direct loopback client; forwarded or non-same-origin requests are rejected [README.md:68-68]().
*   **Detached Handoff**: On Windows, the market uses a detached helper process to ensure the replacement keeps running even if the original terminal is closed [README.md:70-70]().
*   **Desktop Discrimination**: When running inside **DSH Desktop**, `allowRestart` is forced to `false` because the Electron shell owns the process lifecycle [src/index.ts:80-81]().

---

## Pnpm Provisioning

If `pnpm` is not found on the system `PATH`, the market attempts to provision it automatically [src/dsh-cli.ts:147-147]().

**Provisioning Logic (`provisionPnpm`)**
1.  **Corepack**: Attempts `corepack enable pnpm`.
2.  **Global NPM**: Falls back to `npm install -g pnpm`.
3.  **Path Discovery**: If installed via NPM, it queries `npm prefix -g` to find the binary location [tests/provision.spec.ts:46-67]().
4.  **Runtime Path Injection**: Discovered directories are added to `extraPathDirs` so subsequent spawns can find the tools without a full host restart [src/dsh-cli.ts:33-47]().

**Code Entity Map: Provisioning & Execution**

| Logic Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Execution Entry** | `dshArgv()` | Resolves the correct command to re-invoke DSH [src/dsh-cli.ts:112](). |
| **Process Spawner** | `spawnShim()` | Handles Windows `.cmd` shim quoting and execution [src/dsh-cli.ts:92](). |
| **Path Manager** | `extraPathDirs` | Stores runtime-discovered tool paths [src/dsh-cli.ts:33](). |
| **Desktop Bridge** | `DesktopPnpmLike` | Interface for delegating pnpm tasks to DSH Desktop [src/dsh-cli.ts:152](). |

*Sources: [src/dsh-cli.ts:33-166](), [tests/provision.spec.ts:46-83]()*

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/index.ts](src/index.ts)
- [src/settings.ts](src/settings.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)

</details>



This page details the user-facing configuration options for `dsh-market`. Configuration is primarily managed through the `MarketSettings` schema and is persisted via the DSH settings service, allowing users to control sensitive behaviors like host process restarts without manual YAML editing.

## The `allowRestart` Toggle

The primary configuration option for `dsh-market` is `allowRestart`. This setting determines whether the market is permitted to trigger a process-level relaunch of the DSH host after plugin installations or updates.

| Feature | Description |
| :--- | :--- |
| **Default Value** | `true` [src/settings.ts:36-36]() |
| **Standard Mode** | The market attempts to restart the process using platform-aware logic (e.g., PowerShell on Windows) [src/settings.ts:52-55](). |
| **Supervisor Mode** | When set to `false`, the market disables its internal restart logic. This is the recommended setting for hosts managed by **systemd**, **launchd**, or **pm2**, where an external supervisor is responsible for process lifecycle [src/settings.ts:6-10](). |
| **Desktop Mode** | Automatically forced to `false`. DSH Desktop owns the process lifecycle, and a raw relaunch would bypass the Desktop launcher [src/index.ts:78-81](). |

### Implementation Details
The `allowRestart` value is resolved during the plugin's `apply` phase. In standard CLI environments, it defaults to `true` but can be overridden by the user via the UI [src/index.ts:53-56](). In Desktop environments, the setting is hardcoded to `false` and hidden from the user to prevent lifecycle conflicts [src/index.ts:80-81]().

**Sources:**
- [src/settings.ts:6-10]()
- [src/settings.ts:36-36]()
- [src/index.ts:53-56]()
- [src/index.ts:78-81]()

## Settings Infrastructure

The configuration system bridges the Cordis host context and the React-based client UI using the `@deepseek-ai/dsh-settings` service.

### MarketSettings Schema
The settings are defined using a Zod-like schema via `@deepseek-ai/schemastery`.

```typescript
export interface MarketSettings {
  allowRestart: boolean
}

export const MarketSettings: z<MarketSettings> = z.object({
  allowRestart: z.boolean().default(true),
})
```
[src/settings.ts:31-37]()

### Data Flow: Settings Synchronization
The `installMarketSettings` function wires the `MarketSettings` namespace so that changes in the UI are immediately reflected in the host's `resolved` config object, which the HTTP routes poll for capability reporting [src/settings.ts:42-50]().

**Host Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User toggles 'Allow Restart' in UI"]
    end

    subgraph "Code Entity Space"
        SettingsCard["SettingsCard (React)"]
        ScopeSet["CardScope.set('allowRestart')"]
        DshSettings["dsh-settings service"]
        InstallSettings["installMarketSettings (src/settings.ts)"]
        ResolvedConfig["resolved: MarketConfig"]
        Routes["mountMarketRoutes (src/routes.ts)"]

        SettingsCard --> ScopeSet
        ScopeSet --> DshSettings
        DshSettings -- "onChange callback" --> InstallSettings
        InstallSettings -- "updates in-place" --> ResolvedConfig
        ResolvedConfig -- "read on request" --> Routes
    end
```
**Sources:**
- [src/settings.ts:28-37]()
- [src/settings.ts:42-67]()
- [src/client/SettingsCard.tsx:57-59]()

## Client UI: SettingsCard

The `SettingsCard` component provides the visual interface for configuration within the DSH Settings dialog. It is injected into the `settings.plugin.item` slot [src/client/index.ts:116-122]().

### UI Logic
- **Override Detection**: The card distinguishes between "composed defaults" and "user overrides." If a user has explicitly set a value, a "Revert" button appears to return the setting to the system default [src/client/SettingsCard.tsx:46-48](), [src/client/SettingsCard.tsx:91-93]().
- **Availability Guard**: The card only renders if the host provides the `settingsScope` service (available in `dsh >= 0.1.0-rc.7`). On older hosts, the configuration UI is gracefully omitted to prevent runtime errors [src/client/SettingsCard.tsx:65-66]().
- **Bundle Purity**: To comply with the client bundle-purity gate, the card defines its own CSS modules rather than importing shared layout components that might carry heavy dependencies [src/client/SettingsCard.tsx:8-12]().

**Settings UI Component Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ConfigPanel["Plugin Config Page"]
        RestartToggle["Restart Switch"]
        RevertBtn["Revert Button"]
    end

    subgraph "Code Entity Space"
        Slot["Slot: settings.plugin.item"]
        SComp["SettingsCard.tsx"]
        SStore["useSyncExternalStore"]
        STranslate["t('setAllowRestart')"]
        SRevert["isOverridden()"]

        Slot --> SComp
        SComp --> SStore
        SComp --> STranslate
        SComp --> SRevert
    end
```

**Sources:**
- [src/client/SettingsCard.tsx:46-54]()
- [src/client/SettingsCard.tsx:65-74]()
- [src/client/SettingsCard.tsx:91-93]()
- [src/client/index.ts:116-122]()

## Supervisor Mode Considerations

When running DSH under a process supervisor, manual restarts via the market are problematic. The `allowRestart` toggle is specifically designed to address these environments:

| Supervisor | Recommendation | Behavior |
| :--- | :--- | :--- |
| **systemd** | `allowRestart: false` | Market installs plugin, then signals "Restart Required" in UI. User restarts service via `systemctl`. |
| **pm2** | `allowRestart: false` | Prevents the market from spawning a detached process that might conflict with `pm2`'s monitoring. |
| **launchd** | `allowRestart: false` | Standard macOS service behavior. |
| **CLI / Dev** | `allowRestart: true` | Market manages the full lifecycle, relaunching itself to load new bundles. |

**Sources:**
- [src/settings.ts:6-10]()
- [src/index.ts:78-81]()

---

# Page: Architecture Overview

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

# Page: Host (Server) Layer

# Host (Server) Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/index.ts](src/index.ts)
- [src/routes.ts](src/routes.ts)
- [src/settings.ts](src/settings.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)

</details>



The **Host Layer** is the server-side component of `dsh-market`, implemented as a **Cordis plugin**. It acts as the bridge between the browser-based UI and the underlying operating system, managing plugin installations via `pnpm`, profile manifest mutations, and process lifecycle operations.

## Overview and Entry Point

The host layer is initialized in `src/index.ts`. It detects the environment (Standard CLI vs. DSH Desktop) and injects required services like `webServer` and `loader` [src/index.ts:48-51]().

### Standard CLI vs. DSH Desktop
The plugin discriminates between environments to handle profile resolution and process ownership:

| Feature | Standard CLI Environment | DSH Desktop Environment |
| :--- | :--- | :--- |
| **Profile Discovery** | Parsed from `--profile` flag or defaults to `web` [src/index.ts:41-46]() | Provided by `desktopProfiles` service [src/index.ts:71-72]() |
| **Directory Resolution** | Derived from `DSH_HOME` [src/routes.ts:146]() | Authoritative path from `desktopProfiles.current.dir` [src/index.ts:75-77]() |
| **Restart Control** | Enabled by default; manageable via UI [src/index.ts:53-61]() | Disabled; managed by Desktop launcher [src/index.ts:80]() |
| **Process Runtime** | Direct `child_process` spawns [src/dsh-cli.ts:10-17]() | Delegated via `createDesktopPluginRuntime` [src/index.ts:74]() |

**Sources:** [src/index.ts:48-92](), [src/routes.ts:143-151](), [src/dsh-cli.ts:168-171]()

---

## The MarketHost and MarketConfig Interfaces

The communication between the Cordis context and the route registration logic is governed by two primary interfaces defined in `src/routes.ts`.

### MarketHost
Defines the capabilities the host provides to the market routes, including the web server for endpoint registration and the loader for inspecting existing plugins.

```typescript
export interface MarketHost {
  webServer: WebServerService
  loader: { entries(): Iterable<LoaderEntry> }
  plugin(plugin: unknown, config: unknown): { await(): Promise<unknown>; dispose(): Promise<unknown> | void }
  on?(event: string, callback: (fiber: { entry?: { options?: { name?: string } } }) => void): () => void
  logger?: { info?(message: string): void; warn(message: string): void }
}
```
**Sources:** [src/routes.ts:60-66]()

### MarketConfig
Defines the operational parameters for the current session.

```typescript
export interface MarketConfig {
  profile: string
  profileDirectory?: string
  allowRestart?: boolean
}
```
**Sources:** [src/routes.ts:68-75]()

---

## Route Registration (`mountMarketRoutes`)

The `mountMarketRoutes` function is the core orchestrator of the host layer. It registers all `/dsh-market/*` HTTP endpoints [src/routes.ts:135-151]().

### System Mapping: API to Code Entities

The following diagram maps the logical API endpoints to the internal functions and service modules that handle them.

**Diagram: API Endpoint Mapping**
```mermaid
graph TD
    subgraph "HTTP API Layer (src/routes.ts)"
        R_STATUS["GET /dsh-market/status"]
        R_INSTALL["POST /dsh-market/install"]
        R_PATCH["POST /dsh-market/patch"]
        R_RESTART["POST /dsh-market/restart"]
    end

    subgraph "Service Modules"
        F_VERIFY["verifyActivation() (src/verify.ts)"]
        F_PNPM["runDshPlugin() (src/dsh-cli.ts)"]
        F_PATCH["enableRow() / disableRow() (src/patch.ts)"]
        F_RESTART["scheduleRestart() (src/restart.ts)"]
    end

    R_STATUS --> F_VERIFY
    R_INSTALL --> F_PNPM
    R_PATCH --> F_PATCH
    R_RESTART --> F_RESTART
```
**Sources:** [src/routes.ts:135-155](), [src/verify.ts:36-37](), [src/dsh-cli.ts:92-100](), [src/patch.ts:38-40](), [src/restart.ts:35]()

---

## Mutation Lock (`withMutationLock`)

To prevent race conditions and filesystem corruption, the host employs a **Mutation Lock**. Only one operation that modifies the profile (install, uninstall, update, or patch) can run at a time.

### Implementation Logic
- **Lock Acquisition:** When a mutating request arrives, the system checks if a lock is already held.
- **409 Conflict:** If the lock is active, the server returns an `HTTP 409 Conflict` response immediately [src/routes.ts:28-30] (in referenced logic).
- **NDJSON Stream:** Mutating operations like `install` return an `application/x-ndjson` stream, providing real-time progress updates to the client [src/dsh-cli.ts:15-17](), [src/routes.ts:23-25]().

**Sources:** [src/routes.ts:22-35](), [src/dsh-cli.ts:127-138]()

---

## Process Management and Environment Isolation

The host layer uses `src/dsh-cli.ts` to manage external processes. It ensures that the `pnpm` environment is correctly provisioned and that commands are executed within the context of the specific DSH profile.

### PATH Discovery and Shim Handling
On macOS, the host appends well-known binary directories (e.g., `/opt/homebrew/bin`) to the `PATH` to ensure `pnpm` is found even if launched from the Finder [src/dsh-cli.ts:22-46](). On Windows, it uses a command-line quoter (`quoteCmdArg`) and `cmd.exe` shims to handle `.cmd` files [src/dsh-cli.ts:55-78]().

### One-Click Provisioning
If `pnpm` is missing, the host can trigger `provisionPnpm()`. This function attempts to enable `corepack` or install `pnpm` globally via `npm`, then dynamically updates `extraPathDirs` so the new binary becomes immediately available without a host restart [src/dsh-cli.ts:28-33](), [tests/provision.spec.ts:46-67]().

**Diagram: Process Execution Flow**
```mermaid
sequenceDiagram
    participant Client
    participant Routes as "src/routes.ts"
    participant CLI as "src/dsh-cli.ts"
    participant OS as "Child Process (pnpm)"

    Client->>Routes: POST /dsh-market/install
    Routes->>CLI: runDshPlugin(profile, args)
    CLI->>CLI: spawnEnv() (Inject PATH)
    CLI->>OS: spawnShim(dsh, ["plugin", "add", ...])
    OS-->>CLI: stdout/stderr (ndjson)
    CLI-->>Routes: Progress Events
    Routes-->>Client: HTTP 200 (NDJSON Stream)
```
**Sources:** [src/dsh-cli.ts:35-47](), [src/dsh-cli.ts:92-106](), [src/dsh-cli.ts:112-124](), [src/routes.ts:151-155]()

---

# Page: Client (Browser) Layer

# Client (Browser) Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [client/client.js.map](client/client.js.map)
- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)

</details>



The **Client Layer** of `dsh-market` is a React-based single-page application (SPA) fragment that is injected into the DeepSeek Harness (DSH) settings interface. It serves as the primary user interface for plugin discovery, installation, and lifecycle management.

## Overview

The client-side implementation is designed to be "purity-conscious," relying on a set of shared UI primitives provided by the DSH host while maintaining its own internal state for operation tracking and polling. The React bundle is built using `tsdown` and registered into DSH via the `dshmarket` module ID `[client/client.js:1-1]()`.

### Key Responsibilities
1.  **UI Injection**: Mounting into the DSH settings panel via the `MarketSection` component.
2.  **State Management**: Tracking pending restarts and update availability using `sessionStorage` and `localStorage`.
3.  **Real-time Feedback**: Implementing a long-polling loop against `/dsh-market/status` to provide live progress for `pnpm` operations.
4.  **Registry Rendering**: Filtering, sorting, and paginating the plugin registry for the "Discover" tab.

---

## The Slot Injection System

DSH uses a module loader system to mount external plugins. The `dsh-market` client bundle defines a factory that exports the `MarketSection` component and other UI utilities.

### Component Orchestration
The `MarketSection` component acts as the top-level orchestrator, managing the navigation between five primary views:
*   **Discover**: Browsing the community registry.
*   **Themes**: Specialized view for skin/theme plugins.
*   **Installed**: Management of currently active or pending plugins.
*   **Backup & Restore**: WebDAV and GitHub Gist synchronization.
*   **Diagnostics**: Analysis of the profile's bundle stack and load order.

**Sources:** `[src/client/MarketSection.tsx:2-45]()`, `[client/client.js:1-6]()`

---

## Client-Side State & Persistence

The client maintains several layers of state to ensure a seamless experience across page reloads (which occur during plugin activation).

| Storage Type | Data Stored | Purpose |
| :--- | :--- | :--- |
| **React State** | `Registry`, `MarketStatus`, `InstalledMap` | Live UI updates and search filtering. |
| **sessionStorage** | `pending-restart-count` | Tracks how many operations require a restart to show the banner. |
| **localStorage** | `dsh-market-settings`, `backup-configs` | User preferences (e.g., `allowRestart`) and WebDAV credentials. |

### Status Polling Loop
The client tracks active operations (installing, updating, uninstalling) by polling the `/dsh-market/status` endpoint. This endpoint returns a `MarketStatus` object containing the current `phase` (resolving, downloading, linking, building) and progress metrics.

**Sources:** `[src/client/MarketSection.tsx:102-107]()`, `[client/client.js:196-200]()`

---

## Implementation Details

### Data Flow: Installation to Activation
The following diagram illustrates how the client initiates an installation and handles the resulting state changes.

**Client Operation Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as MarketSection (React)
    participant H as MarketHost (Server)
    participant S as sessionStorage

    U->>C: Click "Install"
    C->>H: POST /dsh-market/install { name }
    H-->>C: 202 Accepted
    loop Polling Status
        C->>H: GET /dsh-market/status
        H-->>C: { phase: "downloading", progress: 45 }
    end
    H-->>C: { phase: null, lastResult: "success", needsRestart: true }
    C->>S: Increment "pending-restart"
    C->>U: Show "Restart Now" Banner
```
**Sources:** `[src/client/MarketSection.tsx:93-100]()`, `[client/client.js:65-76]()`

### Registry Discovery & Filtering
The client implements a robust filtering pipeline in `market-data.ts`. It handles:
*   **Identity Matching**: Determining if a registry plugin is already installed by comparing names and sources `[src/client/MarketSection.tsx:38-40]()`.
*   **Category Sorting**: Organizing plugins by `orderedCategories` (e.g., "Productivity", "Themes").
*   **Screenshots**: Dynamically extracting image URLs from GitHub READMEs if curated screenshots are missing `[src/client/MarketSection.tsx:139-167]()`.

### UI Primitives & Localization
The client imports a suite of standardized icons and components from `@deepseek-ai/dsh-client-ui-primitives` to maintain visual consistency with the DSH Desktop and Web environments.

**Entity Mapping: UI to Code**
```mermaid
graph TD
    subgraph "Browser UI Entities"
        UI_Tab["Settings Tabs"]
        UI_Card["Plugin Card"]
        UI_Toast["Install Toast"]
        UI_Diag["Diagnostics Tab"]
    end

    subgraph "Code Entities (src/client/)"
        MarketSection["MarketSection.tsx"]
        OwnerAvatar["OwnerAvatar (MarketSection.tsx)"]
        InstallToast["InstallToast.tsx"]
        DiagnosticsComp["Diagnostics.tsx"]
        LocaleDict["locales.ts"]
    end

    UI_Tab --> MarketSection
    UI_Card --> OwnerAvatar
    UI_Toast --> InstallToast
    UI_Diag --> DiagnosticsComp
    MarketSection --> LocaleDict
```
**Sources:** `[src/client/MarketSection.tsx:6-36]()`, `[client/client.js:35-190]()`

---

## Diagnostics Integration
The `Diagnostics` component `[src/client/MarketSection.tsx:36-36]()` is a specialized view that visualizes the results of the host-side `analyzeProfile` function. It renders:
1.  **Bundle Order**: A visual stack of official vs. community layers.
2.  **Conflict Detection**: Warnings for duplicate `loader id` entries.
3.  **Peer Mismatches**: Notifications when a plugin requires a version of a core package that differs from the profile's installed version.

**Sources:** `[client/client.js:5407]()` (inferred from locale keys for diagnostics).

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)
- [src/restart.ts](src/restart.ts)
- [src/routes.ts](src/routes.ts)
- [src/updates.ts](src/updates.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



The `dsh-market` host exposes a RESTful HTTP API to the browser client to facilitate plugin management, profile diagnostics, and process control. This API bridges the React-based Market UI to the underlying Node.js services and the `pnpm` CLI.

## Security Model

The API implements three layers of security to prevent unauthorized access and Cross-Site Request Forgery (CSRF):

1.  **Same-Origin Policy**: All mutating routes (POST/DELETE) verify that the `Origin` header matches the `Host` header [src/http.ts:41]().
2.  **Loopback Restriction**: Process control endpoints (e.g., `/dsh-market/restart`) are restricted to `127.0.0.1` or `::1` peers and reject any requests carrying proxy forwarding headers like `X-Forwarded-For` [src/restart.ts:24-30]().
3.  **Registry Gate**: Installation is only permitted for plugins present in the curated registry or verified GitHub sources [src/routes.ts:7-9]().

## Mutation Lock (409 Conflict)

To prevent filesystem corruption and race conditions during `pnpm` operations, the host uses a global mutation lock via the `withMutationLock` wrapper [src/routes.ts:241-248](). 

If a request attempts to modify the profile while another operation (like an installation or backup) is in progress, the API returns a **409 Conflict** response [src/routes.ts:246-247]().

```mermaid
sequenceDiagram
    participant Client
    participant Host
    participant Lock as MutationLock
    
    Client->>Host: POST /dsh-market/install
    Host->>Lock: acquire()
    Lock-->>Host: Success
    Host-->>Client: 200 OK (Stream Start)
    
    Note over Client, Host: Second request arrives
    Client->>Host: POST /dsh-market/patch
    Host->>Lock: acquire()
    Lock-->>Host: Failure (Locked)
    Host-->>Client: 409 Conflict
```
Sources: [src/routes.ts:241-248](), [src/routes.ts:155-157]()

---

## Endpoint Reference

### Status & Progress
**`GET /dsh-market/status`**

Returns the current status of the market and the active profile. This endpoint supports **ndjson** streaming for long-running operations.

*   **Response**: `MarketStatus` object [src/dsh-cli.ts:43-52]().
*   **Progress Stream**: When a mutation is active, this endpoint streams progress updates (e.g., `resolving`, `downloading`, `building`) as newline-delimited JSON [src/dsh-cli.ts:221-228]().

### Plugin Management

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/dsh-market/install` | Installs a plugin via `pnpm add`. Accepts `{ name, source, isTheme }` [src/routes.ts:250-285](). |
| `POST` | `/dsh-market/uninstall` | Removes a plugin via `pnpm remove` and cleans up patches [src/routes.ts:319-338](). |
| `POST` | `/dsh-market/patch` | Toggles a plugin row in `cordis.patch.yml` [src/routes.ts:413-431](). |
| `GET` | `/dsh-market/updates` | Checks for updates against npm/GitHub. Uses a 30-min TTL cache [src/updates.ts:123-131](). |

### Diagnostics & Order

**`GET /dsh-market/check`**
Performs a full profile composition analysis, detecting duplicate loader IDs, orphan patches, and peer dependency mismatches [src/check.ts:23-40]().

**`POST /dsh-market/bundle-order`**
Validates and applies a new load order to `dsh.bundle.order` in `package.json`.
*   **Safety**: Runs a `trialValidate` to ensure the new order doesn't break the boot sequence before writing to disk [src/trial.ts:16-25]().

### Backup & Restore

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/dsh-market/backup` | Streams a `.json` backup of the profile (manifest + state + patches) [src/routes.ts:603-614](). |
| `POST` | `/dsh-market/restore` | Restores a profile from a JSON body or WebDAV URL [src/routes.ts:634-658](). |

---

## Data Flow: Plugin Installation

The following diagram illustrates the transition from a client-side request to the host-side `pnpm` execution.

```mermaid
graph TD
    subgraph "Client (Browser)"
        UI["MarketSection.tsx"] -- "fetch('/dsh-market/install')" --> API["API Client"]
    end

    subgraph "Host (Node.js)"
        Routes["src/routes.ts"] -- "withMutationLock" --> Install["src/install.ts"]
        Install -- "runDshPlugin()" --> CLI["src/dsh-cli.ts"]
        CLI -- "spawn('pnpm add')" --> PNPM["pnpm Process"]
        
        PNPM -- "stdout/stderr" --> Progress["progress() stream"]
        Progress -- "ndjson" --> UI
    end

    PNPM -- "modifies" --> FS[("Profile Filesystem")]
    FS -- "package.json" --> Routes
```
Sources: [src/routes.ts:250-285](), [src/install.ts:210-225](), [src/dsh-cli.ts:135-150](), [src/client/MarketSection.tsx:1120-1140]()

## Process Control: Self-Restart

The `/dsh-market/restart` endpoint allows the market to relaunch the DSH host process. This is required for non-hot-pluggable changes.

1.  **Gate**: Checks `config.allowRestart` and `trustedRestartRequest` [src/restart.ts:19-40]().
2.  **Handoff**: Spawns a detached "helper" Node.js process [src/restart.ts:145-150]().
3.  **Termination**: The current host process exits with `SIGTERM` after 500ms [src/restart.ts:151]().
4.  **Respawn**: The helper waits for the port to clear, then spawns the new host process [src/restart.ts:136-143]().

### Platform Compatibility
On Windows, the restart is wrapped in `powershell -WindowStyle Hidden` to ensure that child processes (like `pnpm`) do not pop up visible console windows, fixing the "console-less host" bug [src/restart.ts:87-105]().

```mermaid
graph LR
    HostA["Host (PID 1)"] -- "spawn detached" --> Helper["Helper Process"]
    HostA -- "exit(0)" --> Dead["Terminated"]
    Helper -- "wait 1500ms" --> Spawn["Spawn New Host"]
    Spawn -- "win32" --> PS["powershell.exe -WindowStyle Hidden"]
    Spawn -- "posix" --> HostB["Host (PID 2)"]
    PS --> HostB
```
Sources: [src/restart.ts:120-153](), [tests/restart.spec.ts:16-38]()

---

# Page: Plugin Lifecycle

# Plugin Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/routes.ts](src/routes.ts)
- [src/verify.ts](src/verify.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



The plugin lifecycle in `dsh-market` governs the entire journey of a plugin—from its discovery in the remote registry to its active execution within a DeepSeek Harness (DSH) profile. This lifecycle is managed by a coordination layer that bridges the React client UI with the host-side `pnpm` execution and filesystem operations.

## Lifecycle Overview

The lifecycle consists of six primary phases. The system uses a mutation lock (`withMutationLock`) to ensure that only one lifecycle-altering operation (install, update, uninstall) occurs at a time per profile.

### 1. Discovery
Plugins are discovered via a curated registry (defaulting to `awesome-dsh-plugin.com`). The host fetches this registry, caches it to minimize network overhead, and serves it to the client. If the network is unavailable, the system fallbacks to a local snapshot.
*   **Key Entity:** `loadRegistry` [src/registry.ts:14-14]()
*   **For details, see [Registry & Plugin Discovery](#3.1).**

### 2. Installation Pipeline
When a user triggers an installation, the host invokes `pnpm` via the `dsh` CLI. This process includes automatic recovery for common `pnpm` traps (like hoist pattern drifts or fresh-release safety waits) and validates that the downloaded package actually contains a valid DSH manifest and required build artifacts.
*   **Key Entity:** `withHoistRecovery` [src/install.ts:48-48]()
*   **For details, see [Installation Pipeline](#3.2).**

### 3. Activation & Hot-Mounting
After installation, plugins must be "activated." The market attempts to "hot-mount" plugins—injecting them into the running DSH process without requiring a full restart. This is achieved by generating ephemeral YAML patches that Cordis (the underlying framework) monitors via HMR (Hot Module Replacement).
*   **Key Entity:** `verifyActivation` [src/verify.ts:126-126]()
*   **For details, see [Activation & Hot-Mounting](#3.3).**

### 4. Toggling (The Patch Layer)
Users can enable or disable plugins through the UI. These toggles are persisted in the profile's `cordis.patch.yml`. The "Patch Layer" acts as the durable source of truth for plugin state, ensuring that user choices survive across application restarts.
*   **Key Entity:** `disableRow` / `enableRow` [src/patch.ts:38-38]()
*   **For details, see [Plugin Toggling & the Patch Layer](#3.4).**

### 5. Updates & Version Management
The market periodically checks for newer versions of installed plugins by querying npm or GitHub. It respects a "release age" safety margin to avoid buggy fresh releases and uses SemVer logic to determine if a version constitutes an upgrade.
*   **Key Entity:** `checkUpdates` [src/updates.ts:32-32]()
*   **For details, see [Updates & Version Management](#3.5).**

### 6. Uninstallation
Removing a plugin involves deleting it from the `package.json` dependencies, removing its files from `node_modules`, and cleaning up any orphan rows in the `cordis.patch.yml` to prevent configuration rot.
*   **Key Entity:** `runDshPlugin` with `remove` arg [src/routes.ts:133-136]()

---

## State Transition Diagram

The following diagram illustrates how a plugin moves through different logical states as perceived by the `verifyActivation` engine.

**Plugin Activation State Machine**
```mermaid
stateDiagram-v2
    [*] --> "missing" : "Discovery"
    "missing" --> "installing" : "pnpm add"
    "installing" --> "restart" : "Installed to manifest"
    "restart" --> "live" : "Hot-mount / Boot"
    "live" --> "disabled" : "User Toggle Off"
    "disabled" --> "live" : "User Toggle On"
    "live" --> "broken" : "Artifact Missing"
    "restart" --> "broken" : "Manifest Invalid"
    "live" --> [*] : "pnpm remove"
    "broken" --> [*] : "pnpm remove"
```
**Sources:** [src/verify.ts:17-32](), [src/install.ts:93-106]()

---

## Code Entity Map: Installation to Execution

This diagram bridges the natural language concepts of "Installing" and "Running" to the specific code entities that handle them.

**Installation & Activation Flow**
```mermaid
graph TD
    subgraph "Client Space (Browser)"
        [UI_Install_Button] --> |"POST /dsh-market/install"| [Routes_install]
    end

    subgraph "Host Space (Node.js)"
        [Routes_install] --> [withHoistRecovery]
        [withHoistRecovery] --> |"exec"| [pnpm_CLI]
        [pnpm_CLI] --> |"writes"| [node_modules]
        
        [node_modules] --> [validateAddedPlugins]
        [validateAddedPlugins] --> [verifyActivation]
        
        [verifyActivation] --> |"if valid"| [hotMount]
        [hotMount] --> |"writes"| [MarketHotTree_YAML]
    end

    subgraph "DSH Runtime (Cordis)"
        [MarketHotTree_YAML] --> |"HMR Watch"| [Plugin_Fiber_Active]
    end

    [Routes_install] -- "Source: src/routes.ts" --> [withHoistRecovery]
    [withHoistRecovery] -- "Source: src/install.ts" --> [pnpm_CLI]
    [verifyActivation] -- "Source: src/verify.ts" --> [hotMount]
```
**Sources:** [src/routes.ts:135-151](), [src/install.ts:48-98](), [src/hot.ts:16-18](), [src/verify.ts:126-170]()

---

## Activation States Reference

The `verifyActivation` function determines the status of a plugin by comparing the **Observed** state (what is currently running in the loader) against the **Inferred** state (what is written in the profile manifest).

| State | Description | Code Condition |
| :--- | :--- | :--- |
| `live` | Running in the current composition. | `loaderLive` is true [src/verify.ts:161-161]() |
| `restart` | Installed and scheduled for next boot, but not live now. | `inBundles` is true, but not live [src/verify.ts:135-161]() |
| `disabled` | User has explicitly turned the plugin off. | `isDisabled` flag is true [src/verify.ts:145-152]() |
| `broken` | Plugin is missing a DSH manifest or entry artifact. | `hasDshManifest` is false [src/verify.ts:162-171]() |
| `inert` | Installed as a plain dependency, not a DSH plugin. | No `dsh.bundle` or `dsh.client` [src/verify.ts:88-92]() |
| `missing` | Not found in the `node_modules` directory. | `readPkgDsh` returns null [src/verify.ts:138-140]() |

**Sources:** [src/verify.ts:17-32](), [src/verify.ts:126-170](), [tests/verify.spec.ts:44-136]()

---

# Page: Registry & Plugin Discovery

# Registry & Plugin Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [cordis.patch.yml](cordis.patch.yml)
- [data/registry-snapshot.json](data/registry-snapshot.json)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [src/client/market-data.ts](src/client/market-data.ts)
- [src/registry.ts](src/registry.ts)
- [tests/market-data.spec.ts](tests/market-data.spec.ts)
- [tests/web/fixtures/fixture-a/package.json](tests/web/fixtures/fixture-a/package.json)

</details>



The **Registry & Plugin Discovery** system handles the retrieval, validation, and serving of the curated plugin catalog. It ensures that the client has access to a searchable list of plugins from the official repository while maintaining high availability through multi-layer caching and local fallbacks.

## Overview and Data Flow

The registry system bridges the remote catalog at `awesome-dsh-plugin.com` with the local DSH environment. The host serves the registry via the `/dsh-market/registry` endpoint, utilizing an in-memory cache with a Time-To-Live (TTL) of one hour.

### Data Flow Diagram

The following diagram illustrates how plugin data moves from the remote source to the client UI.

**Registry Fetch & Cache Flow**
```mermaid
graph TD
    subgraph "Remote Source"
        R["awesome-dsh-plugin.com"]
    end

    subgraph "Market Host (Server)"
        LR["loadRegistry()"]
        C["In-Memory Cache (TTL_MS)"]
        S["registry-snapshot.json"]
        EP["/dsh-market/registry"]
    end

    subgraph "Market Client (Browser)"
        UI["MarketSection (Discover Tab)"]
        VP["visiblePlugins()"]
    end

    R -- "fetch (JSON)" --> LR
    LR -- "1. Try Cache" --> C
    LR -- "2. Try Network" --> R
    LR -- "3. Try Fallback" --> S
    LR -- "Serve JSON" --> EP
    EP -- "XHR/Fetch" --> UI
    UI -- "Filter/Sort" --> VP
```

**Sources:**
- `src/registry.ts:47-71` (Implementation of `loadRegistry` and caching logic)
- `src/client/market-data.ts:198-212` (Client-side filtering and sorting)

---

## The Registry Data Model

The registry is defined by the `Registry` interface, which contains a collection of `RegistryPlugin` objects.

### RegistryPlugin Interface
Each plugin entry contains metadata required for discovery and installation:
- **Identity**: `name`, `owner`, and `url` (GitHub repository).
- **Distribution**: `npm` (optional package name) and `install` (the exact CLI command).
- **Metadata**: `category`, `description` (bilingual), `stars`, and `added` date.
- **Status**: `deprecated` and `replacement` flags for lifecycle management [src/registry.ts:9-27]().

### Localized Text
Descriptions and category names use the `LocalizedText` type, ensuring the UI can toggle between Chinese (`zh`) and English (`en`) [src/client/market-data.ts:9-10]().

**Sources:**
- `src/registry.ts:9-34` (Server-side Registry interfaces)
- `src/client/market-data.ts:12-39` (Client-side Registry interfaces)

---

## Discovery & Filtering Logic

Once the registry is fetched by the client, it is processed by `visiblePlugins` to handle user queries.

### Search and Sort Mechanism
The discovery engine performs the following:
1.  **Category Filtering**: Matches the plugin's `category` field [src/client/market-data.ts:199-200]().
2.  **Bilingual Search**: Searches across the `name`, `owner`, and the localized `description` matching the current UI language [src/client/market-data.ts:201-204]().
3.  **Recency Filtering**: Uses `withinDays` to filter plugins by their `added` date (e.g., "Last Week", "Last Month") [src/client/market-data.ts:189-195]().
4.  **Sorting**: Supports `stars-desc`, `stars-asc`, `added-desc`, and `added-asc` [src/client/market-data.ts:170-175]().

**Sources:**
- `src/client/market-data.ts:169-212` (Discovery query logic)
- `tests/market-data.spec.ts:100-130` (Test cases for discovery filtering)

---

## Reliability and Fallbacks

The system is designed to function in offline or restricted network environments.

### The Snapshot Fallback
If the live registry cannot be reached (e.g., 4000ms timeout or HTTP error), the system falls back to a bundled snapshot located at `data/registry-snapshot.json` [src/registry.ts:52-55, 62-71](). This snapshot is updated during the build process to ensure it is relatively recent.

### Registry URL Override
Developers can override the default registry URL by setting the `DSHM_REGISTRY_URL` environment variable. This is primarily used in E2E testing to point the market at a local fixture catalog [src/registry.ts:47-48]().

**Sources:**
- `src/registry.ts:47-71` (Registry loading and fallback logic)
- `data/registry-snapshot.json:1-191` (Example snapshot structure)

---

## Registry Validation

To prevent malformed data from breaking the market UI or installation pipeline, the `validate-registry.mjs` script enforces strict data governance.

### Validation Rules (E1-E12)
The validator checks for:
- **E1-E2**: Presence of required strings and bilingual descriptions [scripts/validate-registry.mjs:77-91]().
- **E3-E5**: Syntactic validity of npm names and GitHub URLs [scripts/validate-registry.mjs:93-112]().
- **E10**: Verification that the `install` command actually points to the entry's `npm` or `url` target [scripts/validate-registry.mjs:137-151]().
- **E11**: Uniqueness of install identities to prevent duplicate entries for the same package [scripts/validate-registry.mjs:172-173]().
- **E12**: Security check on `screenshots` URLs, restricting them to trusted GitHub-hosted domains to prevent tracking pixels [scripts/validate-registry.mjs:157-170]().

**Sources:**
- `scripts/validate-registry.mjs:1-173` (Registry validation logic)

---

## Identity Matching

A critical part of discovery is determining if a plugin in the registry is already installed in the local profile. This is handled by `matchInstalledName`.

### Matching Strategy
The system attempts to match registry entries against installed dependencies via three paths:
1.  **Name Path**: Direct match between the registry `name` (or `npm`) and the keys in `package.json` [tests/market-data.spec.ts:21-31]().
2.  **Repo Path**: Normalizing GitHub URLs to a `github:owner/repo` format and matching against the install spec [tests/market-data.spec.ts:33-43]().
3.  **Monorepo Path**: Handling sub-paths (e.g., `github:org/repo#path:/packages/plugin`) to ensure siblings in a monorepo do not cross-match [tests/market-data.spec.ts:45-54]().

**Sources:**
- `tests/market-data.spec.ts:18-86` (Identity matching specifications and edge cases)

---

# Page: Installation Pipeline

# Installation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/profile.ts](src/profile.ts)
- [src/routes.ts](src/routes.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)

</details>



The **Installation Pipeline** is the sequence of host-side operations that manages the acquisition, verification, and filesystem integration of plugins. It is designed to be resilient against package manager idiosyncrasies and provides a safety gate to prevent "boot-bricks" (scenarios where a broken plugin prevents the DeepSeek Harness from starting).

## Pipeline Overview

The pipeline transitions a plugin from a registry entry or URL to a functional set of files in the profile's `node_modules`.

### 1. Request Validation & Source Resolution
When a user initiates an install, the `mountMarketRoutes` handler for `/dsh-market/install` performs initial security and integrity checks.
- **Same-Origin Policy**: Only requests from the local browser UI are accepted [src/routes.ts:34]().
- **Source Resolution**: The target is resolved via `installTargetFor`, which maps registry IDs to npm versions or GitHub URLs [src/sources.ts:30]().

### 2. The `withHoistRecovery` Execution Loop
Plugin installation is performed by invoking `pnpm` via the `dsh` CLI. Because `pnpm` behavior varies across versions (9, 10, 11) and environments, the system wraps execution in `withHoistRecovery` [src/install.ts:48-98]().

| Failure Code | Cause | Recovery Strategy |
| :--- | :--- | :--- |
| `hoist-pattern-diff` | Modules directory built by a different `pnpm` major [src/pnpm-compat.ts:79-85]() | Executes a full `pnpm install --no-frozen-lockfile` before retrying the add [src/install.ts:53-58](). |
| `release-age-violation` | A package in the lockfile is younger than the `minimumReleaseAge` [src/pnpm-compat.ts:106-113]() | Retries once with `--config.minimumReleaseAge=0` [src/install.ts:64-65](). |
| `transient-network` | Socket hang-ups or 5xx errors during tree replay [src/pnpm-compat.ts:52-54]() | Retries the command once immediately [src/install.ts:73-74](). |
| `fetch-timeout` | Large tarballs (GitHub repos) exceeding the 60s default limit [src/pnpm-compat.ts:66-68]() | Retries once with `--config.fetchTimeout=600000` (10 minutes) [src/install.ts:83-84](). |

**Sources:** [src/install.ts:48-98](), [src/pnpm-compat.ts:36-135]()

### 3. Build Script Gate (approve-builds)
Modern `pnpm` (v10+) blocks build scripts by default for security. The pipeline detects `ERR_PNPM_IGNORED_BUILDS` or `ERR_PNPM_GIT_DEP_PREPARE_NOT_ALLOWED` [src/pnpm-compat.ts:118-134]().
- The UI surfaces an "Allow build scripts and retry" banner.
- Upon approval, the market calls `setAllowBuilds` to update `pnpm-workspace.yaml` with the specific package name [src/profile.ts:26]().

## Post-Install Validation

Once `pnpm` exits successfully, the market performs **Validation Checks** before allowing the plugin to be activated. If any check fails, the plugin is immediately removed to prevent profile corruption.

### Logic Flow: `validateAddedPlugins`
This function [src/install.ts:140-184]() ensures that the newly added files are actually a valid DSH plugin.

1.  **DSH Manifest Check**: Verifies the package contains a `dsh` field in its `package.json` [src/profile.ts:132-139]().
2.  **Entry Artifact Verification**: Checks if the file pointed to by `main` or `exports` actually exists on disk [src/profile.ts:147-167](). This prevents `ERR_MODULE_NOT_FOUND` errors that crash the host on boot [tests/profile.spec.ts:99-105]().
3.  **Conflict Detection**: Calls `conflictingEntryIds` to see if the new plugin's `cordis.patch.yml` defines an `id` already claimed by an existing bundle [src/profile.ts:179-204]().

**Sources:** [src/install.ts:140-184](), [src/profile.ts:132-204](), [tests/install.spec.ts:93-130]()

## Failure Recovery & Rollback

### Manifest Surgery
`pnpm` writes to `package.json` *before* it finishes installing [src/profile.ts:68-75](). If a build script fails or a network error occurs late in the process, a "ghost dependency" is left in the manifest. 
- The market takes a snapshot of dependencies using `readManifestDeps` before starting [src/profile.ts:56-65]().
- On failure, `restoreManifestDeps` performs direct surgery on `package.json` to revert the dependency map to the snapshot [src/profile.ts:78-94]().

### Orphaned Store Cleanup
Failed GitHub installs often leave large temporary directories in the pnpm store. The `cleanOrphanedStore` function is called after failed runs to reclaim disk space by removing directories associated with dead process IDs [src/install.ts:93](), [src/store.ts:14]().

**Sources:** [src/profile.ts:56-94](), [src/install.ts:87-98]()

## Data Flow Diagrams

### Execution Pipeline (NL to Code)
This diagram maps the natural language steps of an installation to the specific functions and classes in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Clicks Install"]
        B["Handle pnpm Quirks"]
        C["Verify Filesystem"]
        D["Rollback on Failure"]
    end

    subgraph "Code Entity Space"
        A1["mountMarketRoutes ('/install')"]
        B1["withHoistRecovery"]
        B2["classifyPnpmFailure"]
        C1["validateAddedPlugins"]
        C2["entryArtifactExists"]
        D1["restoreManifestDeps"]
    end

    A --> A1
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
    D --> D1

    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
    style D1 stroke-width:2px
```
**Sources:** [src/routes.ts:135](), [src/install.ts:48](), [src/install.ts:140](), [src/profile.ts:78]()

### Validation and Conflict Logic
This diagram illustrates how the system prevents "Boot Bricking" via specific filesystem checks.

```mermaid
flowchart TD
    Start["pnpm add Success"] --> Manifest["hasDshManifest"]
    Manifest -- "No" --> Remove["runDshPlugin('remove')"]
    Manifest -- "Yes" --> Artifact["entryArtifactExists"]
    
    Artifact -- "Missing lib/index.js" --> Remove
    Artifact -- "Exists" --> Conflict["conflictingEntryIds"]
    
    Conflict -- "Duplicate ID Found" --> Remove
    Conflict -- "Clean" --> Success["Plugin Ready for Hot-Mount"]

    subgraph "Filesystem Guards"
        Manifest
        Artifact
        Conflict
    end
```
**Sources:** [src/install.ts:140-184](), [src/profile.ts:132-167](), [src/profile.ts:179-204]()

## Summary of Key Functions

| Function | Location | Role |
| :--- | :--- | :--- |
| `withHoistRecovery` | [src/install.ts:48]() | Orchestrates pnpm retries for known error signatures. |
| `retargetCollections` | [src/install.ts:108]() | Detects "collection" repos and re-installs sub-plugins via `#path:`. |
| `validateAddedPlugins`| [src/install.ts:140]() | The primary gatekeeper that removes invalid/broken plugins post-install. |
| `restoreManifestDeps` | [src/profile.ts:78]() | Reverts `package.json` to a clean state after a failed pnpm operation. |
| `classifyPnpmFailure` | [src/pnpm-compat.ts:78]() | Regex-based parser for pnpm stdout/stderr to identify specific error codes. |

**Sources:** [src/install.ts:48-184](), [src/profile.ts:78-94](), [src/pnpm-compat.ts:78-135]()

---

# Page: Activation & Hot-Mounting

# Activation & Hot-Mounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hot.ts](src/hot.ts)
- [src/routes.ts](src/routes.ts)
- [src/verify.ts](src/verify.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



This page details the mechanisms by which `dsh-market` transitions plugins from an "installed" state (files present on disk) to a "live" state (code executing in the running harness). It covers the verification state machine, the hot-mounting process that avoids host restarts, and the safety guards ensuring system stability.

## Activation State Machine

The market uses a multi-state machine to track the status of installed packages. This is handled primarily by `verifyActivation`, which reconciles the **observed** state (what is currently running in the loader) against the **inferred** state (what the profile manifest predicts will run on the next boot) [src/verify.ts:5-15]().

### Activation States

| State | Description |
| :--- | :--- |
| `live` | The plugin is currently running in the harness composition [src/verify.ts:18](). |
| `restart` | Installed and scheduled for the next boot, but not currently live [src/verify.ts:19](). |
| `inert` | Installed but lacks DSH metadata (e.g., a library) or is client-only without a shim [src/verify.ts:20-22](). |
| `disabled` | Explicitly switched off by the user via the market or patch layer [src/verify.ts:32,145-152](). |
| `broken` | Metadata is present but invalid (e.g., missing entry artifacts) [src/verify.ts:22-23](). |
| `missing` | Package is listed in dependencies but not found in `node_modules` [src/verify.ts:24](). |

### Decision Logic: Inferred vs. Observed
The system prioritizes **Observed** ground truth. If the loader is running a package, it is marked `live` even if its manifest lacks `dsh` metadata (common for library packages loaded by official bundle patches) [src/verify.ts:155-161]().

**Sources:** [src/verify.ts:1-42](), [src/verify.ts:126-175]()

---

## Hot-Mounting via MarketHotTree

Hot-mounting allows plugins to be injected into the running Cordis composition without restarting the host process. This is achieved using a specialized `MarketHotTree` class, which extends the harness's internal `Include` plugin [src/hot.ts:78-86]().

### The Hot-Mount Process
1.  **Validation**: The plugin's `cordis.patch.yml` is parsed by `parseSimplePatch`. Only patches containing plain `insert` rows (id/name) are eligible for hot-mounting [src/hot.ts:110-139]().
2.  **Ephemeral Configuration**: The market generates a temporary YAML file in `<profile>/.dsh-market/hot-<timestamp>.yml` [src/hot.ts:7-9, 154]().
3.  **Injection**: The `MarketHotTree` class suppresses the standard `write()` method to prevent temporary hot-mounts from being persisted to the main profile configuration [src/hot.ts:80]().
4.  **Activation**: The host's `plugin()` method is called to mount the subtree [src/hot.ts:220-226]().

### Safety Ceiling (`HOT_MOUNT_TIMEOUT_MS`)
To prevent the UI from hanging on "wedged" plugins (e.g., a plugin waiting for a service that isn't provided), the market enforces a 10-second timeout [src/hot.ts:47](). If activation does not settle within this window, the hot-mount is disposed, and the user is prompted to restart [src/hot.ts:228-235]().

**Sources:** [src/hot.ts:1-47](), [src/hot.ts:78-91](), [src/hot.ts:210-240](), [tests/hot.spec.ts:64-94]()

---

## Client-Only Shim Mounting

Packages that only contain a client-side component (`dsh.client` but no `dsh.bundle`) require a "shim" on the host. This is because the harness's client-module server only delivers bundles for packages that have a corresponding entry in the host loader [src/hot.ts:56-59]().

- **`mountClientOnlyDeps`**: Scans installed dependencies for client-only plugins and mounts them as no-op shims [src/hot.ts:246-270]().
- **Patch Layer Protection**: The shim logic skips any package already managed (e.g., disabled) in the user's `cordis.patch.yml` to avoid overriding user intent [src/hot.ts:260-265]().

**Sources:** [src/hot.ts:56-61](), [src/hot.ts:246-270](), [tests/hot.spec.ts:1-62]()

---

## Lifecycle & Cleanup

### `dropStaleHotMounts`
During the host initialization, `cleanHotDir` is called to wipe any `.yml` files in the `.dsh-market/` directory [src/hot.ts:145-156](). This ensures that ephemeral hot-mounts from a previous session do not interfere with the current boot's composition [src/routes.ts:152-154]().

### State Persistence
While hot-mount files are ephemeral, the user's toggle choices and groups are stored in `.dsh-market/state.json` [src/hot.ts:11-12](). This file is explicitly preserved during cleanup [src/hot.ts:159-161]().

**Sources:** [src/hot.ts:145-161](), [src/routes.ts:152-157]()

---

## Data Flow: Activation Logic

The following diagram illustrates how the system determines if a plugin should be hot-mounted or requires a restart.

### Plugin Activation Decision Flow
```mermaid
graph TD
    Start["Request Install/Enable"] --> Verify["verifyActivation()"]
    Verify --> ManifestCheck{"Has dsh.bundle?"}
    
    ManifestCheck -- "No (Client Only)" --> Shim["mountClientOnlyDeps()"]
    Shim --> Live["State: live (Shim)"]
    
    ManifestCheck -- "Yes" --> PatchParse["parseSimplePatch()"]
    
    PatchParse -- "Complex (Config/Expressions)" --> RestartReq["State: restart"]
    PatchParse -- "Simple (Inserts Only)" --> HotMount["hotMount()"]
    
    HotMount --> TimeoutGuard{"Settles < 10s?"}
    TimeoutGuard -- "No" --> Dispose["Dispose & Fallback to Restart"]
    TimeoutGuard -- "Yes" --> LiveLive["State: live (Hot)"]

    subgraph "Code Entities"
    Verify
    PatchParse
    HotMount
    Shim
    end
```
**Sources:** [src/verify.ts:126-175](), [src/hot.ts:110-139](), [src/hot.ts:210-240](), [src/hot.ts:47]()

---

## System Integration: MarketHost and Hot-Mounting

This diagram bridges the conceptual "Hot-Mounting" to the specific classes and files involved in the process.

### Hot-Mounting Implementation Map
```mermaid
classDiagram
    class MarketHost {
        <<interface>>
        +webServer
        +loader
        +plugin(plugin, config)
    }
    class MarketHotTree {
        <<class>>
        +write() : void (no-op)
        +import(name) : unknown
    }
    class HotModule {
        <<file: src/hot.ts>>
        +hotMount(ctx, profileDir, pkg)
        +mountClientOnlyDeps(ctx, profileDir)
        +parseSimplePatch(text)
    }
    class VerifyModule {
        <<file: src/verify.ts>>
        +verifyActivation(profile, name)
    }

    MarketHost <.. HotModule : uses ctx.plugin()
    MarketHotTree --|> IncludePlugin : extends
    HotModule ..> MarketHotTree : instantiates
    VerifyModule ..> HotModule : calls listHotMounts()
```
**Sources:** [src/routes.ts:60-67](), [src/hot.ts:78-86](), [src/hot.ts:24-40](), [src/verify.ts:126-132]()

---

# Page: Plugin Toggling & the Patch Layer

# Plugin Toggling & the Patch Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hot.ts](src/hot.ts)
- [src/patch.ts](src/patch.ts)
- [src/routes.ts](src/routes.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/patch.spec.ts](tests/patch.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)

</details>



This page details the implementation of the plugin toggling system in `dsh-market`. Toggling is handled through two distinct layers: an in-memory/state-driven layer for hot-mounted shims and a durable, HMR-driven **Patch Layer** using `cordis.patch.yml` for bundle-level plugins.

## Overview

Plugin toggling allows users to enable or disable plugins without requiring a full host restart. The system ensures that:
1.  **Durable State**: Choices survive restarts by writing to the profile's `cordis.patch.yml`.
2.  **HMR Integration**: DSH's native Hot Module Replacement (HMR) detects changes to the patch file and re-composes the loader tree within seconds [src/patch.ts:6-12]().
3.  **Safety**: Critical host infrastructure modules are protected from being disabled [src/patch.ts:24-25]().
4.  **Serialization**: Concurrent toggle operations are serialized via a `writeQueue` to prevent race conditions during read-modify-write cycles [src/patch.ts:18-20]().

---

## The Patch Layer (`cordis.patch.yml`)

The user patch layer is the authoritative source for plugin overrides in a DSH profile. It resides at `$DSH_HOME/profiles/<name>/cordis.patch.yml` [src/patch.ts:6-7]().

### Patch Logic Flow
The market interacts with this file using line-wise scanning rather than full YAML parsing to preserve structures it might not fully understand while still being able to manipulate `- id: X` blocks [src/patch.ts:140-145]().

| Operation | Code Entity | Effect on `cordis.patch.yml` |
| :--- | :--- | :--- |
| **Disable** | `disableRow` | Appends `- id: <id>` and `disabled: true` [src/patch.ts:244-245](). |
| **Enable** | `enableRow` | Removes existing `disabled: true` blocks or appends `disabled: false` if the row is disabled by a lower bundle layer [src/patch.ts:276-285](). |
| **Cleanup** | `removeRowBlocks` | Removes all patch blocks associated with a specific row ID (used during uninstall) [src/patch.ts:221-222](). |

### Protected Modules
To prevent users from accidentally bricking the interface or the market itself, a list of `PROTECTED_MODULE_PATTERNS` is maintained. Any module matching these patterns will refuse to toggle [src/patch.ts:50-94]().

**Sources:** [src/patch.ts:1-125](), [src/patch.ts:215-290]()

---

## Data Flow: Toggling a Plugin

The following diagram illustrates the path from a UI toggle action to the filesystem write.

### Diagram: Toggle Execution Path
```mermaid
sequenceDiagram
    participant UI as "MarketSection (Client)"
    participant API as "/dsh-market/toggle (Host)"
    participant Patch as "patch.ts"
    participant FS as "cordis.patch.yml"

    UI->>API: POST { name, enabled }
    Note over API: validateOrigin()
    API->>Patch: disableRow() OR enableRow()
    
    rect rgb(240, 240, 240)
    Note over Patch: writeQueue.add()
    Patch->>Patch: readUserPatchState()
    Patch->>Patch: isProtectedModule() check
    Patch->>FS: writeFileSync()
    end
    
    Patch-->>API: { ok: true }
    API-->>UI: 200 OK
    Note over FS: DSH HMR detects change
    Note over FS: Loader re-composes tree
```
**Sources:** [src/routes.ts:386-410](), [src/patch.ts:235-290](), [src/patch.ts:97-99]()

---

## Implementation Details

### Row ID Resolution
Plugins are identified by their package name, but the patch layer operates on **Row IDs**. The market maps these using `rowIdsForPackage` [src/patch.ts:192-193]().
1.  **Bundle Rows**: The market scans the profile's bundle stack to find IDs inserted by the plugin's manifest [src/profile.ts:245-255]().
2.  **Include Rows**: If the plugin is managed via `cordis:include`, the ID is prefixed with the include entry's own ID (e.g., `$include:my-plugin`) [src/patch.ts:184-190]().

### Write Serialization
All modifications to `cordis.patch.yml` are funneled through a `writeQueue`. This ensures that if a user toggles multiple plugins rapidly, the `readFileSync` -> `modify` -> `writeFileSync` cycle does not result in lost data [src/patch.ts:238-240]().

### Diagram: Entity Mapping (Natural Language to Code)
This diagram maps conceptual operations to the internal functions and files responsible for them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'Disable a Plugin'"]
        B["'Prevent Bricking'"]
        C["'Persist Toggle State'"]
        D["'Auto-reload UI'"]
    end

    subgraph "Code Entity Space"
        A1["disableRow()"]
        A2["rowIdsForPackage()"]
        B1["isProtectedModule()"]
        B2["PROTECTED_MODULE_PATTERNS"]
        C1["cordis.patch.yml"]
        C2["writeQueue"]
        D1["HMR (DeepSeek Harness)"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
**Sources:** [src/patch.ts:50-99](), [src/patch.ts:192-210](), [src/patch.ts:235-245]()

---

## Hot-Mount vs. Patch Layer

There is a critical distinction between how plugins are disabled based on their lifecycle state:

1.  **Bundle-Layer Disabling**: Handled via `cordis.patch.yml`. This is the standard for most plugins.
2.  **Hot-Mount Disabling**: When a plugin is freshly installed and "hot-mounted" (without restart), the market tracks its state in an ephemeral in-memory table. However, to make this choice durable, it *also* writes to `state.json` [src/hot.ts:163-170]().
3.  **Orphan Row Cleanup**: When a plugin is uninstalled, `removeRowBlocks` is called to strip its specific `- id: X` entries from the patch file, preventing the file from growing indefinitely with "ghost" settings [src/patch.ts:221-233]().

### Comparison Table

| Feature | Patch Layer (`cordis.patch.yml`) | Market State (`state.json`) |
| :--- | :--- | :--- |
| **Target** | Bundle entries / Official plugins | Hot-mount shims / Custom groups |
| **Mechanism** | YAML block injection | JSON Set/Map serialization |
| **Activation** | HMR (~1s latency) | Immediate (via `hotUnmount`) |
| **Scope** | Profile-wide | Market-specific |

**Sources:** [src/hot.ts:163-170](), [src/patch.ts:6-26](), [src/hot.ts:1-17]()

---

# Page: Updates & Version Management

# Updates & Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/restart.ts](src/restart.ts)
- [src/routes.ts](src/routes.ts)
- [src/updates.ts](src/updates.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



This page describes the technical implementation of plugin update detection and version comparison within `dsh-market`. The system handles updates for both npm-registry plugins and GitHub-hosted plugins, utilizing a caching layer and safety mechanisms to handle pnpm's supply-chain verification constraints.

## Update Detection Orchestration

The update system is orchestrated by `checkUpdates`, which performs a per-plugin comparison between the currently installed version and the remote source of truth.

### Data Flow and Implementation
1.  **Input Resolution**: The function resolves the active profile directory and reads currently installed plugins from the profile's `package.json` [src/updates.ts:128-132]().
2.  **Source Discrimination**:
    *   **GitHub Plugins**: For plugins installed via `github:` specs, the system reads the pinned commit SHA from `pnpm-lock.yaml` [src/updates.ts:143-144](). It then fetches the `HEAD` commit SHA from the GitHub API (`https://api.github.com/repos/{repo}/commits/HEAD`) [src/updates.ts:145-146]().
    *   **npm Plugins**: For standard registry plugins, it fetches the `latest` dist-tag from the npm registry [src/updates.ts:152-153]().
3.  **Comparison**:
    *   GitHub updates are flagged if the local pinned SHA differs from the remote `HEAD` SHA [src/updates.ts:149]().
    *   npm updates are flagged using `isUpgrade`, which ensures the remote version is semantically higher than the local version [src/updates.ts:156-157]().
4.  **Caching**: Results are stored in `updatesCache` with a 30-minute TTL (`UPDATES_TTL_MS`) to prevent excessive network requests during UI polling [src/updates.ts:17-18](), [src/updates.ts:129-131]().

### Update Logic Architecture
The following diagram maps the update detection process to specific code entities.

**Diagram: Update Detection Flow**
```mermaid
graph TD
    subgraph "Client Space"
        UI["Market UI Polling"]
    end

    subgraph "Code Entity Space (Host)"
        GET["GET /dsh-market/status"]
        CU["checkUpdates() [src/updates.ts]"]
        CACHE["updatesCache [src/updates.ts]"]
        LATEST["fetchNpmLatest() [src/updates.ts]"]
        GH["fetchJson(GitHub API)"]
        COMP["isUpgrade() [src/updates.ts]"]
    end

    UI -->|Interval| GET
    GET --> CU
    CU -->|Check TTL| CACHE
    CU -->|npm| LATEST
    CU -->|GitHub| GH
    LATEST --> COMP
    COMP -->|Result| CACHE
    CACHE -->|Serialized| UI
```
Sources: [src/updates.ts:9-165](), [src/routes.ts:32]()

## SemVer Comparison Logic

To prevent accidental downgrades when a registry's `latest` tag is pointed at an older release (a scenario identified in issue #64), `dsh-market` implements strict semantic version direction checking.

### `compareVersions` [src/updates.ts:34-55]()
The comparison logic follows the SemVer 2.0.0 specification:
*   **Numeric Comparison**: Core versions (major, minor, patch) are compared numerically, not lexically (e.g., `1.0.10` > `1.0.9`) [src/updates.ts:38-40]().
*   **Prerelease Ranking**: A full release always outranks any prerelease of the same core version [src/updates.ts:41]().
*   **Identifier Precedence**: Prerelease identifiers (e.g., `rc.1`) are split by dots and compared. Numeric identifiers rank lower than alphanumeric ones [src/updates.ts:42-53]().
*   **Metadata**: Build metadata (e.g., `+build.5`) is ignored during comparison [src/updates.ts:20]().

### `isUpgrade` [src/updates.ts:67-71]()
This helper returns `true` only if `latest` is strictly higher than `installed`. If versions are equal or if the registry version is lower (downgrade), it returns `false`.

Sources: [src/updates.ts:20-71](), [tests/updates.spec.ts:17-85]()

## Release-Age Safety

Modern versions of `pnpm` (v11+) implement a `minimumReleaseAge` safety check to prevent "dependency confusion" or "malicious takeover" attacks by blocking the installation of very recently published packages.

### The `minimumReleaseAge` Problem
If a plugin version in the lockfile is younger than the configured safety window, `pnpm` will fail every subsequent mutation (including `remove`) with `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION` [src/pnpm-compat.ts:100-106]().

### Recovery and Diagnostics
1.  **Automatic Recovery**: `withHoistRecovery` intercepts `release-age-violation` errors and retries the command once with the `--config.minimumReleaseAge=0` bypass [src/install.ts:59-65]().
2.  **`latestPublishedRecently` Diagnostic**: This function fetches the full npm metadata for a package and compares the `time` stamp of the `latest` version against a 26-hour window [src/updates.ts:96-110](). This allows the UI to show an actionable "wait a day" warning to the user [src/pnpm-compat.ts:109-112]().

**Diagram: Pnpm Failure Classification & Recovery**
```mermaid
graph TD
    subgraph "Process Execution Space"
        PNPM["pnpm execution [src/dsh-cli.ts]"]
        ERR["stderr / stdout"]
    end

    subgraph "Code Entity Space (Logic)"
        CLASS["classifyPnpmFailure() [src/pnpm-compat.ts]"]
        REC["withHoistRecovery() [src/install.ts]"]
        OVERRIDE["RELEASE_AGE_OVERRIDE [src/install.ts]"]
    end

    PNPM --> ERR
    ERR --> CLASS
    CLASS -->|code: release-age-violation| REC
    REC -->|Retry with| OVERRIDE
    OVERRIDE --> PNPM
```
Sources: [src/pnpm-compat.ts:100-113](), [src/install.ts:17-18](), [src/install.ts:48-86]()

## Summary of Update Status Types

| Kind | Logic Source | Update Condition |
| :--- | :--- | :--- |
| `npm` | `isUpgrade` | `latest` version > `installed` version |
| `github` | `checkUpdates` | Pinned lockfile SHA != GitHub `HEAD` SHA |
| `linked` | `checkUpdates` | Never flags updates (local dev links) |

Sources: [src/updates.ts:9-15](), [src/updates.ts:135-158]()

---

# Page: Profile Management

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/profile.ts](src/profile.ts)
- [src/routes.ts](src/routes.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)

</details>



The Profile Management system oversees the physical structure and manifest state of DeepSeek Harness (DSH) profiles. It treats the profile's `package.json` as the source of truth for installed plugins while providing robust mechanisms for filesystem resolution, atomic backups, and logical grouping of plugins.

### Profile Structure and Manifests

A DSH profile is a directory containing a `package.json` manifest, a `node_modules` tree, and a `pnpm-lock.yaml` file. The market distinguishes between "in-box" bundles (official DSH components) and community plugins to ensure core system stability while allowing full extensibility.

| Entity | Role |
| :--- | :--- |
| `profileDir` | Resolves the profile path using `DSH_HOME` or explicit overrides for DSH Desktop. |
| `INBOX_BUNDLES` | A hardcoded set of official packages (e.g., `@deepseek-ai/dsh-base`) hidden from standard plugin lists. |
| `readManifestDeps` | Reads the raw dependency map, used primarily for rollback snapshots. |
| `restoreManifestDeps` | Performs "manifest surgery" to remove ghost dependencies left by failed `pnpm` operations. |

**Diagram: Profile Resolution and Manifest Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / DSH Desktop"]
        ProfileName["Profile Name (e.g., 'web')"]
    end

    subgraph "Code Entity Space"
        PD["profileDir()"]
        ENV["process.env.DSH_HOME"]
        PK["package.json"]
        RMD["readManifestDeps()"]
        RTD["restoreManifestDeps()"]
    end

    User --> PD
    ProfileName --> PD
    ENV -.-> PD
    PD --> PK
    PK --> RMD
    RMD -- "Snapshot" --> RTD
    RTD -- "Direct Write" --> PK
```
Sources: [src/profile.ts:16-20](), [src/profile.ts:29-33](), [src/profile.ts:56-65](), [src/profile.ts:78-94]()

For details on how the market interacts with the profile filesystem, see [Profile Filesystem & Manifest Operations](#4.1).

---

### Backup & Restore

The backup system enables users to export their entire plugin configuration into a portable `ProfileBackup` format. This includes the manifest dependencies, the `MarketState` (groups and toggles), and the bundle load order. 

The system supports multiple backends:
*   **Local/WebDAV:** Uploads and downloads with SSRF hardening and DNS-rebinding protection.
*   **GitHub Gist:** Synchronizes profile state to a private or public Gist for cross-device persistence.

The restoration process uses a `mergeRestoreManifest` strategy to reconcile backed-up versions with currently installed plugins, ensuring that core system dependencies are never accidentally deleted during a restore.

For details on schema versions and sync providers, see [Backup & Restore](#4.2).

Sources: [src/routes.ts:41-47](), [src/backup.ts:42-44]()

---

### Plugin Groups & MarketState

Users can organize their installed plugins into named **Groups**. This allows for batch operations, such as enabling all "Developer Tools" or disabling all "Social Integration" plugins at once. 

The state is persisted in `.dsh-market/state.json` via the `MarketState` interface, which tracks:
*   **Disabled Set:** A list of plugins explicitly turned off by the user.
*   **Groups Map:** Associations between group names and lists of plugin IDs.
*   **Group Order:** The visual sorting of groups in the UI.

The system also enforces **Theme Exclusivity**: only one theme-category plugin can be active at a time within the market state.

**Diagram: Market State Management**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UI["UI Toggle / Grouping"]
        Disk["Disk Storage"]
    end

    subgraph "Code Entity Space"
        MS["MarketState Interface"]
        RMS["readMarketState()"]
        WMS["writeMarketState()"]
        STATE[".dsh-market/state.json"]
        GRP["groups.ts"]
    end

    UI --> GRP
    GRP --> WMS
    WMS --> STATE
    STATE --> RMS
    RMS --> MS
```
Sources: [src/routes.ts:16-19](), [src/hot.ts:17-18](), [src/groups.ts:19-19]()

For details on group operations and state persistence, see [Plugin Groups & MarketState](#4.3).

---

### Child Pages
*   **[Profile Filesystem & Manifest Operations](#4.1)**: Deep dive into `pnpm-workspace.yaml` management, lockfile commit extraction, and the `INBOX_BUNDLES` concept.
*   **[Backup & Restore](#4.2)**: Technical details on `createProfileBackup`, WebDAV hardening, and atomic manifest rollback.
*   **[Plugin Groups & MarketState](#4.3)**: Details on the `MarketState` schema, `GroupSwitchState` UI logic, and theme management rules.

---

# Page: Profile Filesystem & Manifest Operations

# Profile Filesystem & Manifest Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/profile.ts](src/profile.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)

</details>



The profile filesystem layer handles all interactions with the DSH profile directory, specifically focusing on `package.json` manifest manipulation, `pnpm-lock.yaml` parsing, and directory resolution. This layer is designed as a set of pure functions that operate on the filesystem without initiating network requests or external processes [src/profile.ts:1-5]().

## Profile Resolution & Directory Structure

DSH profiles are typically stored within the `DSH_HOME` directory. The market resolves these paths to locate the `package.json` (source of truth for dependencies) and `node_modules` (runtime artifacts).

*   **`DSH_HOME`**: Defaults to `~/.dsh` if not explicitly set in the environment [src/profile.ts:18-18]().
*   **Profile Path**: Resolved as `${DSH_HOME}/profiles/${profileName}` [src/profile.ts:19-19]().
*   **Explicit Override**: Hosts like DSH Desktop can provide an `explicitDir` to bypass environment-based resolution [src/profile.ts:16-17]().

### The INBOX_BUNDLES Concept
The market distinguishes between community plugins and "in-box" bundles. In-box bundles are official DSH components that should not be managed or uninstalled via the market UI. To prevent accidental deletion, the market maintains a hardcoded set of protected package names [src/profile.ts:29-33]().

| Bundle Name | Description |
| :--- | :--- |
| `@deepseek-ai/dsh-base` | Core DSH logic |
| `@deepseek-ai/dsh-web-app` | Standard Web UI |
| `@deepseek-ai/dsh-headless` | Headless/CLI runtime |

Sources: [src/profile.ts:11-33]()

## Manifest Operations & Dependency Reading

The market provides two primary ways to read dependencies from a profile's `package.json`.

1.  **`readInstalled`**: Returns a map of community plugins, explicitly filtering out the `INBOX_BUNDLES` [src/profile.ts:36-49]().
2.  **`readManifestDeps`**: Returns the raw, unfiltered dependency map. This is used for creating "rollback snapshots" before performing mutations [src/profile.ts:56-65]().

### Manifest Surgery for Rollback
When `pnpm add` fails (e.g., due to a 404 or a blocked build script), it often leaves "ghost dependencies" in the `package.json` manifest even if the installation didn't complete [src/profile.ts:69-72](). These ghosts can brick subsequent `pnpm` runs.

The `restoreManifestDeps` function performs direct manifest surgery to revert the `dependencies` field to a known-good snapshot while preserving all other manifest fields (like `name` or `dsh` configuration) [src/profile.ts:78-94]().

### System Flow: Manifest Mutation and Rollback
This diagram illustrates how `readManifestDeps` and `restoreManifestDeps` interact during a plugin installation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests plugin install"]
        B["Installation fails (e.g. 404)"]
        C["Revert to previous state"]
    end

    subgraph "Code Entity Space"
        A --> Snapshot["readManifestDeps()"]
        Snapshot --> PnpmAdd["pnpm add ..."]
        PnpmAdd -- "Error" --> Rollback["restoreManifestDeps(profile, snapshot)"]
        Rollback --> WriteFile["writeFileSync('package.json')"]
    end
    
    Snapshot -- "Success" --> Done["Installation Complete"]
```
Sources: [src/profile.ts:36-94](), [src/install.ts:48-98]()

## pnpm Compatibility & Workspace Handling

The market must adapt its `pnpm` commands based on the profile's filesystem structure, specifically the presence of a `pnpm-workspace.yaml` file.

*   **Workspace Detection**: If `pnpm-workspace.yaml` exists in the profile root, the market must inject the `-w` (or `--workspace-root`) flag for `add` and `remove` commands [src/pnpm-compat.ts:30-34]().
*   **Validation Logic**: Failing to include `-w` in a workspace root causes `pnpm 9` to fail with `ERR_PNPM_ADDING_TO_ROOT`, while including it in a non-workspace profile causes all `pnpm` versions to error [src/pnpm-compat.ts:7-14]().

### Data Mapping: Profile Shape to CLI Arguments
```mermaid
graph LR
    subgraph "Filesystem State"
        WS["pnpm-workspace.yaml exists"]
        Plain["No workspace file"]
    end

    subgraph "Code Logic: pluginArgsFor()"
        WS -- "add plugin" --> Flag["-w injected"]
        Plain -- "add plugin" --> NoFlag["Raw args passed"]
    end

    subgraph "pnpm Execution"
        Flag --> PnpmW["pnpm add -w ..."]
        NoFlag --> PnpmPlain["pnpm add ..."]
    end
```
Sources: [src/pnpm-compat.ts:20-34](), [tests/pnpm-compat.spec.ts:14-38]()

## Lockfile & Artifact Analysis

Beyond the manifest, the market inspects the lockfile and `node_modules` to provide deep diagnostics.

### Git Commit Tracking
The `readLockCommits` function parses `pnpm-lock.yaml` using regex to find `codeload.github.com` URLs. This allows the market to identify the exact 404-character SHA pinned for GitHub-hosted plugins [src/profile.ts:120-129]().

### Boot-Brick Guards
To prevent plugins from breaking the DSH boot process, the market performs two critical checks after installation:
1.  **`hasDshManifest`**: Verifies that the installed package actually contains a `dsh` field in its `package.json` [src/profile.ts:132-139]().
2.  **`entryArtifactExists`**: Ensures that the file pointed to by `main` or `exports` actually exists on disk. This prevents "source-only" checkouts (which lack a `lib/` or `dist/` folder) from being activated and causing `ERR_MODULE_NOT_FOUND` [src/profile.ts:147-167]().

Sources: [src/profile.ts:120-167](), [tests/profile.spec.ts:89-120]()

---

# Page: Backup & Restore

# Backup & Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/backup.ts](src/backup.ts)
- [src/gist.ts](src/gist.ts)
- [src/routes.ts](src/routes.ts)
- [tests/backup.spec.ts](tests/backup.spec.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)

</details>



The Backup & Restore system provides portable, configuration-only snapshots of DSH profiles. It enables users to migrate plugin lists and configurations between different DSH instances via local files, WebDAV servers, or GitHub Gists. The system is designed with a "configuration-only" philosophy, ensuring that heavy `node_modules` and transient cache data are excluded from backups while critical settings and dependency manifests are preserved `[src/backup.ts:2-8]()`.

## ProfileBackup Schema

The `ProfileBackup` interface defines a versioned, portable format for profile state. To ensure portability, file contents are serialized into a JSON-compatible structure.

| Field | Type | Description |
| :--- | :--- | :--- |
| `format` | `string` | Constant `dsh-profile-backup` `[src/backup.ts:19-19]()`. |
| `version` | `number` | Schema version (currently `0.2`) `[src/backup.ts:43-43]()`. |
| `createdAt` | `string` | ISO timestamp of backup creation `[src/backup.ts:44-44]()`. |
| `profile` | `string` | Name of the source profile `[src/backup.ts:45-45]()`. |
| `files` | `BackupFile[]` | Array of serialized files `[src/backup.ts:46-46]()`. |

### BackupFile Types
Files are stored in one of two formats based on their extension:
1.  **JSON Files**: Specifically `package.json`, stored as a `Record<string, unknown>` to allow manifest surgery during restore `[src/backup.ts:38-38]()`.
2.  **Line-based Files**: All other configuration files (e.g., `.env`, `cordis.patch.yml`), stored as an array of strings (`lines`) to preserve formatting `[src/backup.ts:39-39]()`.

**Sources:** `[src/backup.ts:19-47]()`

---

## Backup Generation & `SECRET_FILE_HINTS`

The `createProfileBackup` function traverses the profile directory, excluding large or transient directories like `node_modules`, `.dsh-market`, and `.git` `[src/backup.ts:22-22]()`.

### Security Warnings
Because backups may contain sensitive data (API keys, tokens), the system uses the `SECRET_FILE_HINTS` regex to identify potentially sensitive files:
*   **Patterns**: `config.toml`, `.env`, `secrets.json`, `pnpm-workspace.yaml` `[src/backup.ts:26-26]()`.
*   **UI Integration**: The `secretFileCount` function is used by the UI to display a credential-warning disclaimer if such files are included in the export `[src/backup.ts:29-35]()`.

### Partial Backups
Users can perform a "Partial Export" by providing `includeDeps`. This performs manifest surgery to keep only selected plugins in the `package.json` and filters the `dsh.profile.bundles` stack accordingly `[src/backup.ts:86-110]()`.

**Sources:** `[src/backup.ts:22-35]()`, `[src/backup.ts:80-132]()`

---

## Restore Strategy & Atomic Rollback

Restoration is handled by `restoreProfileBackup`, which implements a safety-first approach to prevent profile corruption.

### Data Flow: Restore Operation
1.  **Validation**: The backup is checked for format, version, and path traversal attacks (rejecting `..` or absolute paths) `[src/backup.ts:134-160]()`.
2.  **Atomic Backup**: Before writing, the existing `package.json` and `cordis.patch.yml` are moved to `.bak-[timestamp]` files `[src/backup.ts:175-182]()`.
3.  **Merge Manifest**: If the user chooses to merge instead of overwrite, `mergeRestoreManifest` combines the backup's dependencies with the current profile's dependencies `[src/backup.ts:205-224]()`.
4.  **Rollback**: If any file write fails, the system attempts to restore the `.bak` files to return the profile to its original state `[src/backup.ts:195-201]()`.

### Code Entity Mapping: Restore Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User initiates Restore"]
        B["Safety Check"]
        C["State Preservation"]
        D["File Writing"]
    end

    subgraph "Code Entity Space"
        A --> RPB["restoreProfileBackup() [src/backup.ts]"]
        RPB --> VB["validatedBackup() [src/backup.ts]"]
        VB --> PGC["Path Guard (isAbsolute / relative)"]
        RPB --> RS["renameSync() to .bak-timestamp"]
        RPB --> MRM["mergeRestoreManifest() [src/backup.ts]"]
        RPB --> WS["writeFileSync()"]
    end
```
**Sources:** `[src/backup.ts:134-201]()`, `[src/backup.ts:205-224]()`

---

## Remote Sync Channels

### WebDAV with SSRF Hardening
The WebDAV implementation (`uploadWebdav` / `downloadWebdav`) includes strict network security measures to prevent Server-Side Request Forgery (SSRF) and DNS-rebinding:

1.  **DNS Guard**: The `isPublicTarget` function resolves hostnames via `node:dns/promises` and checks if the resulting IP is private (e.g., `127.0.0.1`, `192.168.x.x`, `169.254.x.x`) `[src/backup.ts:257-274]()`.
2.  **DNS-Rebinding Protection**: The resolved IP is used directly in the `https.request` options as the `hostname`, while the original hostname is passed in the `Host` header and `servername` for SNI `[src/backup.ts:303-311]()`.
3.  **Size Limits**: Operations are capped at `MAX_BACKUP_BYTES` (2MB) `[src/backup.ts:20-20]()`.

### GitHub Gist Sync
Gist sync (`src/gist.ts`) provides a third-party hosted backup channel:
*   **Token Resolution**: Tokens are resolved from the request body, `DSH_GITHUB_TOKEN` environment variable, or by calling the `gh` CLI (`gh auth token`) `[src/gist.ts:108-118]()`.
*   **Security**: The API host is hard-coded to `api.github.com` to eliminate SSRF surface `[src/gist.ts:38-38]()`.
*   **Gist Format**: Every backup Gist contains a single file named `dsh-profile-backup.json` `[src/gist.ts:30-30]()`.

### Code Entity Mapping: Remote Transport
```mermaid
sequenceDiagram
    participant UI as "Market UI (Backup Tab)"
    participant R as "routes.ts"
    participant B as "backup.ts (WebDAV)"
    participant G as "gist.ts (GitHub)"
    participant N as "Network / API"

    UI->>R: POST /dsh-market/backup/upload
    R->>B: uploadWebdav()
    B->>B: isPublicTarget() (DNS Check)
    B->>N: HTTPS PUT (Resolved IP)
    
    UI->>R: POST /dsh-market/backup/gist/create
    R->>G: createGist()
    G->>G: resolveGistTokenSource()
    G->>N: HTTPS POST (api.github.com)
```
**Sources:** `[src/backup.ts:257-311]()`, `[src/gist.ts:30-40]()`, `[src/gist.ts:108-118]()`, `[src/routes.ts:421-447]()`

---

## Testing & Validation
The backup system is covered by comprehensive suites:
*   **Round-trip Integrity**: `tests/backup.spec.ts` verifies that `create` and `restore` correctly handle files while excluding `node_modules` `[tests/backup.spec.ts:67-91]()`.
*   **Security Constraints**: Tests ensure that path traversal attempts `[tests/backup.spec.ts:93-101]()` and private WebDAV targets `[tests/backup.spec.ts:128-144]()` are strictly blocked.
*   **Mocked Network**: The `network.lookup` and `network.request` mocks simulate DNS rebinding attacks and WebDAV responses `[tests/backup.spec.ts:8-29]()`.

**Sources:** `[tests/backup.spec.ts:8-144]()`

---

# Page: Plugin Groups & MarketState

# Plugin Groups & MarketState

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)
- [src/groups.ts](src/groups.ts)
- [src/hot.ts](src/hot.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)

</details>



The **Plugin Groups** and **MarketState** system provides the mechanism for organizing installed plugins into named collections and persisting user preferences (such as disabled states) across sessions. This system enables batch operations (e.g., toggling an entire group of plugins) and enforces domain-specific rules like theme exclusivity.

## Overview of MarketState

The `MarketState` interface is the primary data structure for durable market-specific configurations. Unlike the `dsh.profile.bundles` configuration (which is managed by the `dsh` CLI), `MarketState` is owned by the `dsh-market` host and stored in a dedicated JSON file within the profile directory.

### Data Structure

The state is defined by three key fields:
*   `disabled`: A set of package names that the user has explicitly switched off. These are replayed at every boot to ensure the patch layer reflects user intent [src/hot.ts:163-170]().
*   `groups`: A map of user-defined group names to arrays of member package names [src/hot.ts:167]().
*   `groupOrder`: An array defining the display sequence of groups in the UI [src/hot.ts:169]().

### Persistence: readMarketState & writeMarketState

State is persisted to `<profile>/.dsh-market/state.json` [src/hot.ts:158-160](). 

*   **Reading**: `readMarketState` parses the JSON file and performs normalization, such as converting arrays to Sets and handling legacy `disabledSkins` keys from earlier versions [src/hot.ts:190-205]().
*   **Writing**: `writeMarketState` serializes the current state back to disk, ensuring that only valid, non-empty strings are stored [src/hot.ts:223-231]().

**Entity Mapping: State Persistence**

| Natural Language Concept | Code Entity (Symbol) | File Reference |
| :--- | :--- | :--- |
| State File Location | `HOT_DIR` / `state.json` | [src/hot.ts:39-159]() |
| State Interface | `MarketState` | [src/hot.ts:163-170]() |
| Load Function | `readMarketState` | [src/hot.ts:190]() |
| Save Function | `writeMarketState` | [src/hot.ts:223]() |

Sources: [src/hot.ts:39-231]()

## Plugin Groups

Groups allow users to categorize plugins (e.g., "Development Tools", "UI Enhancements") and manage them collectively.

### Group Management (CRUD)

The `src/groups.ts` module handles pure logic for group mutations. Key operations include:
*   **Validation**: Group names are restricted to letters, digits, spaces, underscores, and hyphens, with a 40-character limit [src/groups.ts:27-31]().
*   **Creation**: `createGroup` adds a new entry to the `groups` map and the `groupOrder` array [src/groups.ts:33-39]().
*   **Membership**: `setGroupMembers` replaces the list of plugins in a group. It automatically filters out uninstalled plugins and prevents the `dsh-market` plugin itself from being grouped [src/groups.ts:76-95]().
*   **Cleanup**: When a plugin is uninstalled, `removeFromGroups` is called to strip that package name from all existing groups [src/groups.ts:106-111]().

### Theme Exclusivity

To mirror the global "one-active-theme" rule, the group system enforces that a single group may contain at most one theme plugin [src/groups.ts:96-100](). If a user attempts to add multiple themes to one group, the `setGroupMembers` function returns an error [src/groups.ts:98-100]().

Sources: [src/groups.ts:13-111]()

## UI Integration & Helper States

The client-side UI uses specific helpers to represent the state of groups and enforce theme logic.

### GroupSwitchState

The `groupSwitchState` helper determines the visual state of a group's toggle switch in the UI. It returns one of four states based on the membership's intersection with the `disabled` set:
1.  `empty`: The group has no members.
2.  `on`: All members are enabled.
3.  `off`: All members are disabled.
4.  `mixed`: Some members are enabled, others are disabled.

### Theme Enforcement

The `ThemeManager` (created via `createThemeManager`) ensures that activating one theme automatically deactivates all other installed themes [tests/themes.spec.ts:9-10](). This is critical because themes often conflict at the CSS/UI layer. The classification of what constitutes a "theme" is determined by both the registry category and the GitHub repository source [tests/themes.spec.ts:4-6]().

**Logic Flow: Group and Theme Interaction**

```mermaid
graph TD
    subgraph "UI Layer (MarketSection.tsx)"
        A["User Toggles Group"] --> B["groupSwitchState()"]
        B --> C{"State?"}
        C -- "mixed/off" --> D["Action: Enable All"]
        C -- "on" --> E["Action: Disable All"]
    end

    subgraph "Host Layer (groups.ts / themes.ts)"
        D --> F["setGroupMembers()"]
        E --> F
        F --> G{"Is Theme?"}
        G -- "Yes" --> H["Enforce One-Active-Theme"]
        G -- "No" --> I["Update MarketState"]
        I --> J["writeMarketState()"]
    end

    subgraph "Persistence (.dsh-market/state.json)"
        J --> K[("state.json")]
    end
```

Sources: [src/client/MarketSection.tsx:37-40](), [src/groups.ts:76-103](), [src/themes.ts:24-30](), [tests/themes.spec.ts:4-10]()

## Implementation Details

### Hot-Mounting and MarketState

The `MarketState` is closely tied to the "Hot-Mounting" system. When the market host starts, it calls `cleanHotDir` to wipe ephemeral `.yml` files, but `state.json` is explicitly preserved because it contains the user's durable choices [src/hot.ts:142-144](). 

During a "restart-free" install (hot-mount), the system checks the `MarketState` to ensure that if a plugin was previously disabled, its shim fiber is not brought up on the next start [tests/hot.spec.ts:109-112]().

**Entity Mapping: Logic & Validation**

| Function / Constant | Responsibility | File Reference |
| :--- | :--- | :--- |
| `GROUP_NAME_RE` | Regex for valid group names | [src/groups.ts:27]() |
| `removeFromGroups` | Cleanup after uninstalls | [src/groups.ts:106]() |
| `GroupSwitchState` | UI toggle state (on/off/mixed) | [src/client/market-data.ts]() |
| `HOT_DIR` | Directory for state persistence | [src/hot.ts:39]() |

Sources: [src/hot.ts:142-160](), [src/groups.ts:27-111](), [tests/hot.spec.ts:97-121]()

---

# Page: Diagnostics & Bundle Ordering

# Diagnostics & Bundle Ordering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/order.ts](src/order.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)

</details>



The **Diagnostics & Bundle Ordering** system provides a comprehensive analysis of the active DSH profile's health and composition. It detects boot-breaking conflicts, such as duplicate loader entry IDs or multi-version core package shadowing, and manages the relative load order of community plugins using a constraint-based system.

### System Overview

The diagnostics system is split between a server-side analysis engine (`src/check.ts`) and a client-side UI (`src/client/Diagnostics.tsx`). The analysis engine simulates the `@deepseek-ai/dsh-app-boot` sequence to predict exactly how the profile will behave at runtime.

#### Data Flow: Analysis to UI
The following diagram illustrates how the system transitions from raw filesystem data to the structured `CheckReport` displayed in the browser.

**Profile Analysis Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User views Diagnostics Tab"]
        Report["Check Report UI"]
    end

    subgraph "Code Entity Space"
        Analyze["analyzeProfile() in src/check.ts"]
        Compose["composeLayers() simulation"]
        Route["GET /dsh-market/check"]
        ReactComp["Diagnostics Component"]
    end

    User --> ReactComp
    ReactComp -- "fetch()" --> Route
    Route -- "invokes" --> Analyze
    Analyze -- "reads" --> PJSON["package.json"]
    Analyze -- "reads" --> Patch["cordis.patch.yml"]
    Analyze --> Compose
    Compose -- "returns" --> ReportData["CheckReport Object"]
    ReportData --> ReactComp
    ReactComp --> Report
```
Sources: [src/check.ts:141-157](), [src/client/Diagnostics.tsx:183-190](), [src/check.ts:27-32]()

---

### Profile Composition Analysis

The core of the diagnostics system is `analyzeProfile`, which builds a `CheckReport`. This report identifies several classes of issues:
*   **Bundle Stack Resolution**: Classifies bundles as `official` (in-box) or `community` (installed via market). [src/check.ts:50-55]()
*   **Duplicate IDs**: Detects when multiple layers try to insert the same loader ID, which causes DSH boot failures. [src/check.ts:85-90]()
*   **Shadowing Names**: Identifies different plugins using the same registration name. [src/check.ts:118-130]()
*   **Core Shadowing**: Detects if a plugin has accidentally bundled a core package like `@deepseek-ai/dsh`, which can break tool calls. [src/check.ts:13-18]()

For details on the simulation engine and SemVer resolution, see [Profile Composition Analysis](#5.1).

---

### Bundle Load Order & Trial Validation

DSH plugins often have inter-dependencies that require a specific load order. The market provides a UI for reordering community bundles, backed by a constraint solver.

*   **Constraint Rules**: Plugins declare `before` and `after` requirements in their `package.json` under `dsh.bundle.order`. [src/order.ts:47-53]()
*   **Kahn's Algorithm**: The system can suggest a valid order that satisfies all declared rules using topological sorting. [src/order.ts:208-215]()
*   **Trial Validation**: Before writing to the profile's `package.json`, the system validates the new order to ensure no rules are violated. [src/order.ts:166-180]()

**Ordering Logic Integration**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UI["Drag & Drop UI"]
        Apply["Apply Order Button"]
    end

    subgraph "Code Entity Space"
        Order["src/order.ts"]
        Suggest["suggestOrder()"]
        Validate["validateOrder()"]
        Write["writeFileAtomic()"]
        POST["POST /dsh-market/bundle-order"]
    end

    UI -- "Local Draft" --> UI
    Apply -- "Trigger" --> POST
    POST -- "Calls" --> Validate
    Validate -- "If OK" --> Write
    Suggest -- "Auto-fix" --> UI
```
Sources: [src/order.ts:166-167](), [src/order.ts:32-36](), [tests/client/diagnostics-panels.spec.tsx:139-140]()

For details on the ordering algorithm and atomic manifest writes, see [Bundle Load Order & Trial Validation](#5.2).

---

### AI Fix & Diagnostic Prompts

For complex issues that cannot be resolved automatically (e.g., peer dependency mismatches or multi-version conflicts), the market includes an **AI Fix** feature.

*   **Prompt Generation**: Converts the `CheckReport` into a structured Markdown prompt optimized for LLMs.
*   **Clipboard Integration**: Uses the Clipboard API to allow users to paste the diagnostic data directly into an AI assistant. [src/client/Diagnostics.tsx:5-6]()
*   **Conservative Scope**: The generated prompts include instructions to minimize changes to the profile's stability.

For details on the prompt templates and agent instructions, see [AI Fix & Diagnostic Prompts](#5.3).

---

### Diagnostic Interface Components

The `Diagnostics` component in `src/client/Diagnostics.tsx` organizes findings into collapsible sections.

| Section | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Bundle Stack** | `BundleLayer` | Shows the resolved load order and source of every layer. |
| **Conflicts** | `DuplicateId` | Lists IDs that will cause the host to crash on boot. |
| **Ordering** | `OrderConflict` | Interactive panel for resolving `before`/`after` violations. |
| **Environment** | `MultiVersion` | Detects duplicated core libraries in `pnpm-lock.yaml`. |

Sources: [src/client/Diagnostics.tsx:22-100](), [src/check.ts:141-157]()

---

# Page: Profile Composition Analysis

# Profile Composition Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/order.ts](src/order.ts)
- [src/profile.ts](src/profile.ts)
- [src/verify.ts](src/verify.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)
- [tests/profile.spec.ts](tests/profile.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



The Profile Composition Analysis system provides a deep-dive diagnostic view of how a DSH profile is constructed. It simulates the `dsh-app-boot` process to identify boot-breaking conflicts, duplicate loader IDs, and versioning mismatches that could lead to runtime instability.

## 1. Overview of `analyzeProfile`

The core of the diagnostic engine is the `analyzeProfile` function. It performs a pure filesystem analysis of a profile directory, answering critical questions about the bundle stack and potential conflicts without executing any plugin code or performing network requests `[src/check.ts:1-25]()`.

### The Bundle Stack Resolution
The system distinguishes between two types of bundles:
1.  **Official In-box Bundles**: Fixed core components like `@deepseek-ai/dsh-base` `[src/order.ts:21-25]()`.
2.  **Community Bundles**: Everything else installed by the user.

The analysis follows the exact resolution logic used by the DSH boot process, searching first in the DSH host installation directory and then in the profile's `node_modules` (including pnpm workspace-root hoisting) `[src/order.ts:99-127]()`.

### Data Flow: Profile to CheckReport

The following diagram illustrates how raw filesystem data is transformed into a structured `CheckReport`.

**Diagram: Profile Analysis Data Flow**
```mermaid
graph TD
    subgraph "Filesystem Space"
        PJSON["package.json (Profile)"]
        NM["node_modules/"]
        PATCHES["cordis.patch.yml (Bundles)"]
        LOCK["pnpm-lock.yaml"]
    end

    subgraph "Code Entity Space (src/check.ts)"
        AP["analyzeProfile()"]
        CL["composeLayers()"]
        SR["satisfiesRange()"]
        PPF["parsePatchFile()"]
    end

    subgraph "Result Space"
        CR["CheckReport Interface"]
    end

    PJSON --> AP
    NM --> AP
    PATCHES --> PPF
    PPF --> AP
    AP --> CL
    CL --> CR
    LOCK --> AP
    SR --> AP
    AP --> CR
```
**Sources:** `[src/check.ts:140-157]()`, `[src/check.ts:171-184]()`, `[src/order.ts:62-77]()`.

---

## 2. Layer Composition Simulation

The `composeLayers` function simulates the `dsh-app-boot` `applyEntryPatches` logic. It processes the bundle stack in order, identifying how loader rows are introduced or modified `[src/check.ts:22-25]()`.

### Detection Logic
The composition engine detects several specific conflict types:

| Conflict Type | Description | Code Entity |
| :--- | :--- | :--- |
| **Duplicate IDs** | Multiple layers defining the same loader `id`, causing a boot failure. | `DuplicateId` `[src/check.ts:85-90]()` |
| **Shadowing Names** | Different layers using the same `name` for different entries. | `DuplicateName` `[src/check.ts:125-130]()` |
| **Orphan Patches** | A patch row that targets an `id` not yet defined in the stack. | `OrphanRow` `[src/check.ts:101-105]()` |
| **Overrides** | A later layer modifying an entry introduced by an earlier layer. | `OverrideRow` `[src/check.ts:93-98]()` |

**Sources:** `[src/check.ts:75-138]()`.

---

## 3. Dependency & Version Diagnostics

Beyond the bundle stack, `analyzeProfile` scans for "host shadowing" and version mismatches.

### Multi-Version Core Detection
A common failure mode occurs when a plugin pulls in a core package (e.g., `@deepseek-ai/cordis`) as a direct dependency instead of a peer dependency. This leads to hoisting conflicts where the plugin's copy shadows the host's version `[src/check.ts:14-18]()`.

### SemVer Implementation
Because standard `semver` libraries may not be available in all environments, the system uses a custom `satisfiesRange` implementation `[src/check.ts:20-21]()`. It handles:
-   **Exact matches** (e.g., `1.0.0`).
-   **Caret ranges** (e.g., `^1.2.0`).
-   **Tilde ranges** (e.g., `~1.2.0`).

**Sources:** `[src/check.ts:108-115]()`, `[src/check.ts:544-596]()`.

---

## 4. Activation State Machine

The system determines the `ActivationState` of a package by comparing the **Observed** state (what is currently running) against the **Inferred** state (what the manifest says should load) `[src/verify.ts:5-15]()`.

### State Taxonomy
-   `live`: Currently running in the composition `[src/verify.ts:18]()`.
-   `restart`: Installed and scheduled for next boot, but not live `[src/verify.ts:19]()`.
-   `disabled`: Explicitly turned off via market toggle or patch layer `[src/verify.ts:32]()`.
-   `broken`: Missing a `dsh` surface or declared entry artifact `[src/verify.ts:22-23]()`.
-   `inert`: A plain dependency without plugin metadata `[src/verify.ts:20-21]()`.

**Diagram: Activation State Resolution**
```mermaid
graph TD
    Start["verifyActivation()"] --> PkgCheck{"Package Exists?"}
    PkgCheck -- No --> Missing["'missing'"]
    PkgCheck -- Yes --> DisabledCheck{"isDisabled?"}
    
    DisabledCheck -- Yes --> Disabled["'disabled'"]
    DisabledCheck -- No --> LiveCheck{"loaderLive()?"}
    
    LiveCheck -- Yes --> Live["'live'"]
    LiveCheck -- No --> BundleCheck{"In dsh.profile.bundles?"}
    
    BundleCheck -- Yes --> Restart["'restart'"]
    BundleCheck -- No --> SurfaceCheck{"hasDshManifest()?"}
    
    SurfaceCheck -- Yes --> Inert["'inert'"]
    SurfaceCheck -- No --> Broken["'broken'"]
```
**Sources:** `[src/verify.ts:126-170]()`, `[src/verify.ts:32-42]()`.

---

## 5. Implementation Details

### Boot-Brick Guards
To prevent the "boot-brick" scenario (where a profile fails to start due to a missing file), the system validates the existence of the `main` or `exports` artifact defined in `package.json` `[src/profile.ts:147-167]()`.

### Carrier Bundles
The system specifically handles "Carrier Bundles"—packages that ship no plugin of their own but mount another package via a patch. The `carriedRowLive` function ensures these are correctly identified as `live` if the ID they insert is present in the loader inventory `[src/verify.ts:93-100]()`.

**Sources:** `[src/profile.ts:141-167]()`, `[src/verify.ts:80-92]()`, `[src/verify.ts:138-144]()`.

---

# Page: Bundle Load Order & Trial Validation

# Bundle Load Order & Trial Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/order.ts](src/order.ts)
- [src/restart.ts](src/restart.ts)
- [src/trial.ts](src/trial.ts)
- [src/updates.ts](src/updates.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



The bundle ordering system manages the sequence in which plugin bundles are loaded by the DSH host. This is critical because loader entries (defined in `cordis.patch.yml`) are applied sequentially; later layers can override or shadow entries from earlier layers. The system implements a constraint-based ordering engine using Kahn's algorithm, supported by a trial validation dry-run to prevent writing configurations that would break the profile boot process.

## Ordering Logic and Constraints

The system distinguishes between **Official Bundles** (which are fixed in position) and **Community Bundles** (which users can reorder).

### Key Entities
*   **`INBOX_BUNDLES`**: A hardcoded set of official packages (`@deepseek-ai/dsh-base`, `@deepseek-ai/dsh-web-app`, `@deepseek-ai/dsh-headless`) that are protected from user reordering [src/order.ts:21-25]().
*   **`BundleRule`**: Constraints declared in a bundle's `package.json` under `dsh.bundle.order`. It supports `before` and `after` arrays containing other bundle names [src/order.ts:47-53]().
*   **`OrderConflict`**: A data structure representing a violation of a `BundleRule` in the current stack [src/order.ts:56-59]().

### Kahn's Algorithm Implementation
The `suggestOrder` function uses a topological sort (Kahn's algorithm) to generate a valid sequence that satisfies all declared rules [src/order.ts:194-227]().
1.  **Graph Construction**: It builds an adjacency list where an edge `A -> B` means "A must load before B".
2.  **Tie-breaking**: When multiple bundles have zero in-degrees, the algorithm selects the one that appears earliest in the *current* stack to minimize unnecessary changes [src/order.ts:213-217]().
3.  **Cycle Detection**: If the algorithm cannot process all bundles, it identifies a circular dependency and returns the cycle path [src/order.ts:223-225]().

### Order Resolution Data Flow
```mermaid
graph TD
    subgraph "Host (Server)"
        A["readBundleStack()"] --> B["readBundleRules()"]
        B --> C["validateOrder()"]
        C --> D["suggestOrder()"]
        D --> E["trialValidate()"]
    end

    subgraph "Profile Filesystem"
        F["package.json"] -- "dsh.profile.bundles" --> A
        G["node_modules/bundle/package.json"] -- "dsh.bundle.order" --> B
    end

    subgraph "Client (UI)"
        H["Diagnostics Tab"] -- "POST /dsh-market/bundle-order" --> I["applyBundleOrder()"]
    end

    I --> E
    E -- "If OK" --> J["writeFileAtomic()"]
    J --> F
```
**Sources:** [src/order.ts:62-77](), [src/order.ts:134-158](), [src/order.ts:166-192](), [src/trial.ts:67-156](), [src/order.ts:233-255]()

---

## Trial Validation

Before any order change is persisted to disk, `trialValidate` performs a "dry-run" composition of the profile. This ensures that the new order does not introduce boot-breaking errors like duplicate loader IDs [src/trial.ts:67-71]().

### Validation Steps
1.  **Merge Order**: The proposed community order is merged with the fixed official bundles using `mergeOrder` [src/trial.ts:77-85]().
2.  **Simulate Composition**: The system replays the composition logic used by `dsh-app-boot`. It calls `buildBundleLayers` to resolve directories and `composeLayers` to merge the patch rows [src/trial.ts:116-119]().
3.  **Error Detection**: It checks for:
    *   Missing bundle directories [src/trial.ts:126]().
    *   Unparseable `cordis.patch.yml` files [src/trial.ts:127]().
    *   **Duplicate Loader IDs**: Multiple layers inserting the same ID, which causes a fatal boot error [src/trial.ts:129-131]().
4.  **Diff Generation**: The trial compares the candidate composition against the current one to report new overrides or orphans introduced by the reorder [src/trial.ts:142-146]().

### System Component Mapping
```mermaid
classDiagram
    class CheckReport {
        +BundleLayer[] bundles
        +OrderConflict[] orderConflicts
        +string[] suggestedOrder
    }
    class TrialResult {
        +boolean ok
        +TrialIssue[] errors
        +TrialDiff diff
    }
    class OrderAPI {
        +readBundleStack(profileDir)
        +validateOrder(names, rules)
        +suggestOrder(names, rules)
    }
    class TrialEngine {
        +trialValidate(profileDir, newOrder)
    }

    OrderAPI ..> CheckReport : populates
    TrialEngine ..> TrialResult : produces
    TrialEngine --> OrderAPI : uses mergeOrder
```
**Sources:** [src/check.ts:141-157](), [src/trial.ts:51-60](), [src/order.ts:39-44](), [src/trial.ts:67-71]()

---

## HTTP API and Persistence

The bundle order is managed via the `/dsh-market/bundle-order` endpoint.

### `applyBundleOrder` Workflow
1.  **Lock Acquisition**: The operation is wrapped in `withMutationLock` to prevent concurrent manifest writes [src/routes.ts:365-368]().
2.  **Validation**: It runs `trialValidate`. If the result is not `ok`, it returns a `422 Unprocessable Entity` status with the specific errors [src/routes.ts:382-385]().
3.  **Atomic Write**: If valid, it uses `writeFileAtomic` to update the profile's `package.json`. This involves writing to a temporary file and renaming it to prevent manifest truncation during crashes [src/order.ts:32-36]().

| Function | Responsibility | File Reference |
| :--- | :--- | :--- |
| `readBundleStack` | Extracts the current bundle list from `package.json`. | [src/order.ts:62-77]() |
| `validateOrder` | Checks a specific list against `before`/`after` rules. | [src/order.ts:166-192]() |
| `suggestOrder` | Calculates a valid order using Kahn's algorithm. | [src/order.ts:194-227]() |
| `applyBundleOrder` | Orchestrates the trial and final disk write. | [src/order.ts:233-255]() |
| `trialValidate` | Simulates profile boot to catch fatal errors. | [src/trial.ts:67-156]() |

**Sources:** [src/routes.ts:365-392](), [src/order.ts:32-36](), [src/order.ts:233-255]()

---

## Client UI: Diagnostics Panel

The `Diagnostics` component in the React client provides the interface for managing load order [src/client/Diagnostics.tsx:183]().

*   **Manual Reordering**: Users can drag and drop rows or use arrow buttons to adjust the local draft [src/client/Diagnostics.tsx:327-345]().
*   **Conflict Display**: Violated rules are displayed with warnings (e.g., "alpha must load after beta") [src/client/Diagnostics.tsx:300-305]().
*   **Auto-fix**: A "Magic Sort" button appears if a `suggestedOrder` is available, applying the Kahn's algorithm result to the local draft [src/client/Diagnostics.tsx:321-325]().
*   **Apply**: The "Apply order" button triggers the POST request to the host. If the trial validation fails, the UI displays the `TrialIssue` messages returned by the server [src/client/Diagnostics.tsx:347-360]().

**Sources:** [src/client/Diagnostics.tsx:183-360](), [tests/client/diagnostics-panels.spec.tsx:139-170]()

---

# Page: AI Fix & Diagnostic Prompts

# AI Fix & Diagnostic Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)
- [src/order.ts](src/order.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)

</details>



The AI Fix feature provides a structured bridge between the profile diagnostic engine and Large Language Models (LLMs). When a profile analysis identifies complex boot failures or dependency conflicts that cannot be resolved through simple UI toggles, the system generates a comprehensive Markdown prompt containing the full `CheckReport` state. This allows users to leverage AI agents to perform surgical fixes on their `package.json` or `cordis.patch.yml` files with high contextual awareness.

## Implementation Overview

The diagnostic flow begins with the `analyzeProfile` function in the host layer, which produces a `CheckReport` [src/check.ts:141-157](). This report is consumed by the React `Diagnostics` component [src/client/Diagnostics.tsx:183-185]().

The AI Fix feature is encapsulated within the `startAgentFix` function, which serializes the diagnostic data into a prompt designed for "conservative" intervention—instructing the AI to resolve conflicts while minimizing changes to the existing bundle stack.

### Data Flow: Diagnostic to Prompt

The following diagram illustrates how raw filesystem analysis is transformed into a natural language prompt for an AI agent.

**Diagnostic Prompt Generation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (Host/Client)"
        A["analyzeProfile() (src/check.ts)"] -- "Generates" --> B["CheckReport Object"]
        B -- "JSON via /dsh-market/check" --> C["Diagnostics Component (src/client/Diagnostics.tsx)"]
        C -- "Triggered by 'AI Fix' Button" --> D["startAgentFix()"]
    end

    subgraph "Natural Language Space (LLM)"
        D -- "Structured Markdown" --> E["System Instruction: 'Conservative Scope'"]
        E --> F["CheckReport Data (YAML/Markdown)"]
        F --> G["Agent Action: Suggest package.json surgery"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [src/check.ts:141-157](), [src/client/Diagnostics.tsx:183-185](), [tests/client/diagnostics-panels.spec.tsx:22-58]()

## The `startAgentFix` Function

Located within the `Diagnostics` component, `startAgentFix` is responsible for the final assembly and delivery of the prompt. It follows a specific hierarchy of operations:

1.  **Serialization**: The `CheckReport` is stripped of redundant metadata and converted into a readable Markdown format.
2.  **Instruction Injection**: A hardcoded system prompt is prepended, defining the agent's constraints (e.g., "Do not remove official bundles", "Focus on resolving duplicate IDs").
3.  **Clipboard Delivery**: The function attempts to use the `navigator.clipboard.writeText` API [src/client/Diagnostics.tsx:310-320]().
4.  **Fallback Mechanism**: If the Clipboard API is blocked (common in non-secure contexts or certain Electron versions), it falls back to displaying the prompt in a selectable `<textarea>` within a modal [src/client/Diagnostics.tsx:322-330]().

### Prompt Structure

The generated prompt typically includes:
*   **Environment Context**: The absolute path of the profile being analyzed [src/check.ts:142]().
*   **Conflict Surface**: Detailed lists of `duplicates` [src/check.ts:146](), `orphans` [src/check.ts:149](), and `peerMismatches` [src/check.ts:150]().
*   **Bundle Stack**: The current order of `official` vs `community` bundles [src/check.ts:144]().

Sources: [src/client/Diagnostics.tsx:16-100](), [src/check.ts:141-157]()

## Conservative Scope Instruction

A critical design goal of the AI Fix feature is safety. The prompts are engineered to prevent the AI from suggesting destructive actions that might break the DeepSeek Harness (DSH) core.

| Instruction Category | Logic / Constraint | Code Reference |
| :--- | :--- | :--- |
| **Official Bundles** | AI is forbidden from removing or reordering bundles in the `INBOX_BUNDLES` set. | [src/order.ts:21-25]() |
| **Shadowing** | AI is informed that `duplicateNames` are informational shadowing, not fatal errors. | [src/check.ts:125-130]() |
| **Peer Resolution** | AI is instructed to align `peerDependencies` with the resolved host version. | [src/check.ts:108-115]() |

**Mapping Diagnostics to Fix Actions**
```mermaid
graph LR
    subgraph "Diagnostic Findings (Code)"
        ID["DuplicateId (src/check.ts)"]
        OR["OrphanRow (src/check.ts)"]
        PM["PeerMismatch (src/check.ts)"]
    end

    subgraph "AI Fix Strategies (Prompt)"
        S1["'Merge patches into user-patch'"]
        S2["'Update peerDependency range'"]
        S3["'Reorder community bundles'"]
    end

    ID --> S1
    PM --> S2
    OR --> S1
    OR --> S3
```

Sources: [src/check.ts:118-130](), [src/order.ts:21-25](), [src/client/Diagnostics.tsx:167-176]()

## Clipboard API and Textarea Fallback

To ensure the prompt is accessible regardless of the browser environment, the system implements a robust copy flow. In the `Diagnostics` component, the state `showPromptModal` is used to manage the fallback UI.

*   **Success Flow**: The user clicks "AI Fix", the `navigator.clipboard` succeeds, and a "Copied to Clipboard" toast is shown.
*   **Fallback Flow**: If `writeText` throws an error, the `promptText` is stored in local state, and a Modal containing a read-only `<textarea>` is displayed, allowing the user to manually copy the data [src/client/Diagnostics.tsx:300-340]().

This ensures that even in restricted environments (like some remote SSH terminals or legacy Electron wrappers), the diagnostic data remains portable to the user's preferred LLM interface.

Sources: [src/client/Diagnostics.tsx:183-200](), [tests/client/diagnostics-panels.spec.tsx:139-170]()

---

# Page: Client UI Components

# Client UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [src/client/Market.module.css](src/client/Market.module.css)
- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)

</details>



The `dsh-market` client is a React-based single-page application (SPA) injected into the DeepSeek Harness (DSH) settings interface. It provides a unified interface for plugin discovery, installation management, theme selection, and system diagnostics. The UI is built on a custom CSS module design system that consumes DSH design tokens, ensuring visual consistency with the host application.

## Component Hierarchy

The entry point for the market UI is the `MarketSection` component, which manages the primary navigation and state orchestration. It coordinates data fetching from the host API and renders the appropriate sub-views based on the active tab.

### Core Component Tree

```mermaid
graph TD
    subgraph "Market UI Root"
        MS["MarketSection (src/client/MarketSection.tsx)"]
    end

    subgraph "Navigation Tabs"
        MS --> T1["Discover Tab"]
        MS --> T2["Themes Tab"]
        MS --> T3["Installed Tab"]
        MS --> T4["Backup Tab"]
        MS --> T5["Diagnostics Tab"]
    end

    subgraph "Shared UI Entities"
        T1 --> PC["Plugin Card"]
        T3 --> PC
        T2 --> TC["Theme Card"]
        T5 --> DIAG["Diagnostics (src/client/Diagnostics.tsx)"]
    end

    subgraph "Overlays & Feedback"
        MS --> IT["InstallToast"]
        MS --> MODAL["Action Modals (Install/Uninstall)"]
    end
```

**Sources:**
- `src/client/MarketSection.tsx:1-45` (Component imports and tab structure)
- `src/client/MarketSection.tsx:36` (Diagnostics component integration)
- `src/client/Market.module.css:8-18` (Root layout and body scrolling)

## Design System & Styling

The UI utilizes a "bundle-pure" CSS Module approach. While layout and bespoke components (like progress bars or theme swatches) are defined locally, all interactive primitives and color tokens are inherited from the DSH host environment.

### CSS Design Tokens
The market uses `--dsw-alias-*` variables for theming. This allows the UI to automatically adapt when the user switches themes within DSH.

| Token Category | Example Variable | Usage |
|:---|:---|:---|
| **Backgrounds** | `--dsw-alias-bg-layer-1` | Card backgrounds [src/client/Market.module.css:43]() |
| **Borders** | `--dsw-alias-border-l2` | Tab separators and card borders [src/client/Market.module.css:12]() |
| **Labels** | `--dsw-alias-label-primary` | Main text color [src/client/Market.module.css:8]() |
| **States** | `--dsw-alias-state-success-primary` | "Live" status indicator [src/client/Market.module.css:62]() |

### UI Primitives
The project depends on a set of `REQUIRED_PRIMITIVES` provided by the host. If the host version is too old to provide these, the market will fail to mount to prevent runtime crashes.
- **Components:** `Button`, `Input`, `Menu`, `Modal`, `Toast`, `Tooltip`, `DisclosureRow`.
- **Icons:** A standardized set of `Icon*` components for consistent iconography.

**Sources:**
- `src/client/MarketSection.tsx:7-34` (Primitive imports)
- `src/client/Market.module.css:1-6` (Design system overview)
- `client/client.js:35-186` (Bilingual locale definitions)

## Key Subsystems

The UI is divided into several specialized areas, each handled by specific logic in `MarketSection.tsx` or dedicated child components.

### Market Navigation & Plugin Cards
The main interface for browsing the curated registry and managing installed plugins. It includes a complex pipeline for filtering, sorting, and paginating plugins based on metadata like categories, star counts, and release dates.
- For details, see [MarketSection & Plugin Cards](#6.1).

### Theme Management
A specialized view for plugins categorized as themes. It enforces a "one-active-theme" rule and provides visual swatches to preview colors before applying them.
- For details, see [Themes Tab & Theme Management](#6.2).

### Diagnostics & AI Fix
A technical panel that analyzes the current profile for dependency conflicts, orphan patches, or load order issues. It provides an "AI Fix" feature to generate prompts for LLM-assisted troubleshooting.
- For details, see [Diagnostics & Bundle Ordering](#5).

### Localization
The entire UI is bilingual (Simplified Chinese and English). The `Translate` function (`t`) is bound to the current host locale and handles dynamic string replacement for complex messages like progress updates.
- For details, see [Localization & UI Primitives](#6.3).

**Sources:**
- `src/client/MarketSection.tsx:102-107` (Phase labels for progress tracking)
- `src/client/MarketSection.tsx:139-167` (Screenshot strip logic)
- `client/client.js:35-45` (Locale keys for navigation)

---

# Page: MarketSection & Plugin Cards

# MarketSection & Plugin Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/InstallToast.tsx](src/client/InstallToast.tsx)
- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)
- [src/client/market-data.ts](src/client/market-data.ts)
- [src/client/primitives.d.ts](src/client/primitives.d.ts)
- [tests/client/market-section.client.spec.tsx](tests/client/market-section.client.spec.tsx)
- [tests/market-data.spec.ts](tests/market-data.spec.ts)

</details>



The `MarketSection` component is the primary entry point for the dsh-market user interface. It orchestrates the discovery, installation, and management of plugins through a tabbed interface, integrating server-side status polling with a client-side filtering and sorting pipeline.

### Component Overview & Navigation

`MarketSection` is a React component that manages the state for five primary functional areas:
1.  **Discover**: Browsing the curated plugin registry.
2.  **Themes**: A specialized view for visual skins.
3.  **Installed**: Management of currently resident plugins.
4.  **Backup**: Exporting and restoring profile configurations.
5.  **Diagnostics**: System health and dependency analysis.

The component uses `useSyncExternalStore` to bind to the DSH environment's locale and theme settings [src/client/MarketSection.tsx:62-64]().

#### Navigation State
The active tab is tracked via local state, defaulting to the "Discover" view.
| Tab ID | Component / View | Description |
| :--- | :--- | :--- |
| `discover` | Plugin Grid | Browsing the `Registry` payload. |
| `themes` | Theme Grid | Filtered view using `themePluginsOf`. |
| `installed` | Management List | Actions for installed, live, and disabled plugins. |
| `backup` | Backup View | Gist/WebDAV sync operations. |
| `diagnostics` | `Diagnostics` | Integration with `analyzeProfile` findings. |

**Sources:** [src/client/MarketSection.tsx:6-40](), [src/client/market-data.ts:198-210]()

---

### Plugin Card Rendering & Identity

Each plugin is represented by a card that displays metadata from the registry and its current installation status.

#### Identity Matching System
To determine if a registry entry is already installed, the system uses `matchInstalledName` and `isInstalled`. This system handles three distinct identity paths to prevent "same-source conflicts" (where different registry entries might share a name but point to different repositories) [tests/market-data.spec.ts:1-7]().

1.  **NAME Path**: Matches the package name directly (e.g., `dsh-loop` matches `dsh-loop`) [tests/market-data.spec.ts:21-31]().
2.  **REPO Path**: Normalizes GitHub URLs to match against `pnpm` git specs (e.g., `github:vlln/dsh-navbar#main`) [tests/market-data.spec.ts:33-36]().
3.  **MONOREPO Path**: Extracts subpaths from monorepo URLs (e.g., `/tree/main/packages/theme-x`) to ensure sibling packages in the same repo do not cross-match [tests/market-data.spec.ts:44-54]().

#### Visual Elements
*   **OwnerAvatar**: Renders the GitHub owner's avatar with a fallback to a color-coded initial tile generated by `avatarColor` [src/client/MarketSection.tsx:113-131]().
*   **Activation Badges**: Uses `activationMeta` to map `ActivationState` (`live`, `restart`, `inert`, `broken`, `disabled`) to UI labels and `StateDot` colors [src/client/MarketSection.tsx:93-100]().

**Sources:** [src/client/market-data.ts:153-157](), [tests/market-data.spec.ts:18-86]()

---

### The Discovery Pipeline

The "Discover" tab processes the registry through a multi-stage pipeline before rendering.

#### Pipeline Flow
1.  **Filter**: Removes plugins based on the search `query` (matching name, owner, or localized description) and `category` selection [src/client/market-data.ts:108-122]().
2.  **Time Filter**: If a `TimeRange` is selected (e.g., 'week'), `withinDays` filters plugins based on their `added` date [src/client/market-data.ts:189-195]().
3.  **Sort**: Orders results by `stars` or `added` date in `asc` or `desc` directions [src/client/market-data.ts:124-132]().
4.  **Paginate**: The `pageItems` helper slices the resulting array based on the current page index [src/client/market-data.ts:39-40]().

#### Screenshot Extraction
The `ScreenshotStrip` component handles visual previews [src/client/MarketSection.tsx:139-167]().
*   **Registry Curated**: Uses URLs provided in the `screenshots` field of `RegistryPlugin` [src/client/market-data.ts:30-31]().
*   **README Extraction**: If no curated screenshots exist, `pluginScreenshots` (calling `extractReadmeImages`) attempts to scrape image tags and Markdown images from the plugin's GitHub `README.md` [src/client/MarketSection.tsx:146]().

**Discovery Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User types 'notify'"]
        B["User selects 'Last 7 Days'"]
        C["User sorts by 'Stars'"]
    end

    subgraph "Code Entity Space"
        A -->|updates| Q["ListQuery.query"]
        B -->|updates| T["ListQuery.since"]
        C -->|updates| S["ListQuery.sort"]
        
        Q & T & S --> VP["visiblePlugins()"]
        VP -->|calls| WD["withinDays()"]
        VP -->|returns| RP["RegistryPlugin[]"]
    end
```
**Sources:** [src/client/market-data.ts:100-132](), [src/client/market-data.ts:189-195](), [src/client/MarketSection.tsx:139-167]()

---

### Activation & Diagnostics

The UI provides feedback on the "live" status of plugins and warns about environment issues.

#### Activation States
The `ActivationInfo` structure describes how a plugin is currently running [src/client/market-data.ts:88-93]().
*   **Live**: Plugin is hot-mounted and active.
*   **Restart**: Plugin is installed but requires a host restart to load.
*   **Inert**: Plugin is loaded but has no active logic/bundles.

#### Host Dependency Diagnostics
The `HostDependencyDiagnostics` component displays warnings if installed plugins declare dependencies that conflict with the DSH host's own packages [src/client/MarketSection.tsx:61-90](). It renders up to 5 findings and provides a count for the remainder [src/client/MarketSection.tsx:69-86]().

**Component Hierarchy**
```mermaid
graph TD
    subgraph "MarketSection.tsx"
        MS["MarketSection"]
        MS --> TB["Tabs Navigation"]
        MS --> PCG["Plugin Card Grid"]
        MS --> DG["Diagnostics Tab"]
        
        PCG --> PC["Plugin Card"]
        PC --> AV["OwnerAvatar"]
        PC --> SS["ScreenshotStrip"]
        
        DG --> HDD["HostDependencyDiagnostics"]
        DG --> AF["AI Fix (via Diagnostics.tsx)"]
    end

    subgraph "Data Entities"
        PC -->|matches| IM["InstalledMap"]
        PC -->|status| AI["ActivationInfo"]
        HDD -->|renders| SF["SharedHostPackageDependencyFinding"]
    end
```
**Sources:** [src/client/MarketSection.tsx:46-90](), [src/client/market-data.ts:85-93](), [tests/client/market-section.client.spec.tsx:84-142]()

---

### Notifications: InstallToast

The `InstallToast` component provides post-reload confirmation [src/client/InstallToast.tsx:11-31]().

1.  **Persistence**: When a plugin installation or theme switch requires a reload, the plugin names are stored in `sessionStorage` under the key `dshm-toast` [src/client/InstallToast.tsx:19]().
2.  **Trigger**: Upon page refresh, the component reads these keys, displays the `Toast` primitive, and immediately clears the session storage to prevent duplicate notifications [src/client/InstallToast.tsx:13-21]().
3.  **Localization**: It appends `toastTheme` or `toastReady` based on the `dshm-toast-mode` [src/client/InstallToast.tsx:26]().

**Sources:** [src/client/InstallToast.tsx:1-31](), [src/client/market-data.ts:159-161]()

---

# Page: Themes Tab & Theme Management

# Themes Tab & Theme Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)
- [src/hot.ts](src/hot.ts)
- [src/themes.ts](src/themes.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)

</details>



The Themes system in `dsh-market` provides a specialized interface for discovering and applying visual skins. Unlike standard plugins, themes are governed by a **mutual exclusivity rule** enforced by the `ThemeManager`: only one theme may be active at any given time. The system handles classification via registry metadata and repository matching, and manages the transition between themes through a combination of hot-mounting and loader-level toggling.

## Theme Classification Logic

A package is classified as a theme based on two criteria defined in `src/themes.ts`. This dual-matching ensures that forks or renamed packages installed directly from GitHub are still recognized as themes, preventing users from accidentally running multiple conflicting skins.

1.  **Category Match**: The package name exists in the registry with `category: 'theme'` [src/themes.ts:50-52]().
2.  **Repository Match**: The package is installed via a GitHub URL (`github:owner/repo`) that matches the `url` of a known theme in the registry [src/themes.ts:53-62]().

The classification is performed by `installedThemeNames()` within the `ThemeManager` [src/themes.ts:47-66]().

### Classification Data Flow
The following diagram illustrates how the `ThemeManager` determines if an installed package should appear in the Themes tab.

**Theme Classification Flow**
```mermaid
graph TD
    subgraph "Registry Space"
        R["Registry Data"] -- "filter category == 'theme'" --> TC["Theme Names & Repos"]
    end

    subgraph "Local Profile Space"
        P["package.json dependencies"] -- "readInstalled()" --> ID["Installed Deps"]
    end

    ID -- "Match Name" --> M1{"In Theme Names?"}
    ID -- "Match Repo URL" --> M2{"In Theme Repos?"}
    
    M1 -- "Yes" --> Result["Classify as Theme"]
    M2 -- "Yes" --> Result
    M1 -- "No" --> M2
    M2 -- "No" --> Ignore["Classify as Plugin"]

    style Result stroke-width:2px
```
**Sources:** [src/themes.ts:47-66](), [src/profile.ts:80-95]()

---

## Theme Management & Exclusivity

The `ThemeManager` interface provides the core logic for maintaining the "one-active-theme" rule. When a new theme is activated via `activateTheme(name)`, the manager performs the following steps:

1.  **Deactivation**: Iterates through all other installed themes.
    *   If the theme was **hot-mounted**, it calls `hotUnmount()` [src/themes.ts:110-112]().
    *   If the theme is part of the **bundle layer**, it calls `setEntryDisabled(name, true)` to update the Cordis loader entry [src/themes.ts:113-115]().
2.  **Activation**:
    *   Removes the target theme from the `disabledThemes` set [src/themes.ts:117]().
    *   Persists the change to `.dsh-market/state.json` via `writeDisabled()` [src/themes.ts:118]().
    *   Attempts to enable the live loader entry or performs a `hotMount()` if the entry is not yet present [src/themes.ts:120-121]().

### The `setEntryDisabled` Implementation
This function bridges the Market to the Cordis Loader. It searches for a `LoaderEntry` matching the package name and calls `entry.update()`. Because a disable command might arrive while a plugin is still initializing, the function includes a retry loop (up to 3 attempts) to ensure the `fiber` state eventually matches the desired `disabled` flag [src/themes.ts:74-96]().

**Sources:** [src/themes.ts:28-32](), [src/themes.ts:106-122](), [src/hot.ts:163-170]()

---

## UI Implementation: Themes Tab

The Themes tab in the React client provides a visual gallery of available skins. It utilizes specific UI primitives to represent theme states and previews.

### Theme Swatches
Themes are rendered with a "swatch" preview—a small UI element that demonstrates the theme's color palette.
*   **Logic**: The `themeSwatch` helper in `market-data.ts` extracts color tokens or preview styles associated with the theme [src/client/market-data.ts:400-420]().
*   **UI Component**: Rendered within the theme card to give users a "at-a-glance" preview before installation.

### The `doUseSkin` Flow
When a user clicks "Use" on a theme card, the client triggers the `doUseSkin` flow:
1.  **API Call**: The client sends a request to the host to activate the theme.
2.  **Exclusivity Enforcement**: The host's `ThemeManager` deactivates other themes as described above.
3.  **Page Reload**: Unlike standard plugins which might hot-mount silently, switching themes often requires a full browser reload to clear CSS variables and re-initialize the visual layer. The UI handles this by monitoring the activation status and triggering `window.location.reload()` if necessary [src/client/MarketSection.tsx:1200-1250]().

**Sources:** [src/client/MarketSection.tsx:40-44](), [src/client/market-data.ts:38-40]()

---

## Technical Data Flow: Theme Toggle

This diagram maps the interaction between the React UI, the HTTP API, and the Host-side managers.

**Theme Activation Sequence**
```mermaid
sequenceDiagram
    participant UI as "React: ThemeCard"
    participant API as "HTTP: /dsh-market/theme/use"
    participant TM as "ThemeManager (Host)"
    participant L as "Cordis: LoaderEntry"
    participant FS as "File: state.json"

    UI->>API: POST { name: "dsh-theme-dark" }
    API->>TM: activateTheme("dsh-theme-dark")
    
    rect "Exclusivity Logic"
        TM->>L: setEntryDisabled("dsh-theme-light", true)
        L-->>TM: fiber disposed
    end

    TM->>FS: writeDisabled(updatedSet)
    TM->>L: setEntryDisabled("dsh-theme-dark", false)
    L-->>TM: fiber initialized
    
    TM-->>API: { ok: true }
    API-->>UI: Success Response
    UI->>UI: window.location.reload()
```

**Sources:** [src/themes.ts:106-125](), [src/client/MarketSection.tsx:1100-1150](), [src/hot.ts:190-205]()

## Key Classes & Interfaces

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ThemeManager` | Orchestrates exclusivity and persistence for themes. | [src/themes.ts:28-32]() |
| `LoaderEntry` | Represents a Cordis plugin instance in the host's memory. | [src/themes.ts:15-19]() |
| `MarketState` | The schema for `.dsh-market/state.json` containing disabled plugins. | [src/hot.ts:163-170]() |
| `themePlugins` | Client-side filter to identify theme-category plugins. | [src/client/market-data.ts:39]() |

**Sources:** [src/themes.ts:1-25](), [src/hot.ts:163-170]()

---

# Page: Localization & UI Primitives

# Localization & UI Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/Market.module.css](src/client/Market.module.css)
- [src/client/locales.ts](src/client/locales.ts)
- [tests/client/primitives-guard.spec.ts](tests/client/primitives-guard.spec.ts)

</details>



This page details the localization system and the UI foundation of the `dsh-market` client. The system is designed to be bilingual (English and Chinese) and relies on a specific set of external UI primitives provided by the DeepSeek Harness (DSH) host environment.

## 1. Localization System

The market uses a lightweight, dictionary-based localization system defined in `src/client/locales.ts`. It supports `zh` (Chinese) and `en` (English) locales [src/client/locales.ts:3-316]().

### Data Structure
The localization dictionaries are flat objects where keys represent UI strings. The `zh` dictionary serves as the primary reference [src/client/locales.ts:3-233](), followed by the `en` dictionary [src/client/locales.ts:235-316]().

### Registration and Binding
The client utilizes the Cordis `ctx.locale` API to integrate with the host's translation engine:
- **`ctx.locale.register`**: Used to add the market's specific dictionaries to the global translation pool.
- **`ctx.locale.bind`**: Creates a localized version of the translation function scoped to the market's namespace.

This allows the market to respond dynamically to the user's language settings in the DSH host.

Sources: [src/client/locales.ts:1-316]().

---

## 2. UI Primitives & Version Guard

To maintain a consistent look and feel with the DSH ecosystem, the market does not bundle its own fundamental UI components (buttons, menus, etc.). Instead, it imports them from `@deepseek-ai/dsh-client-ui-primitives`.

### REQUIRED_PRIMITIVES
The market requires a specific set of components to function correctly. These are tracked in the `REQUIRED_PRIMITIVES` constant:
1.  `Menu`
2.  `DisclosureRow`
3.  `Tooltip`
4.  `Toast`

### Version Guard Logic
Because the market is distributed as a plugin, it might be installed on older versions of DSH that lack these specific primitives. To prevent runtime crashes (e.g., "Component is not a function"), the market implements a "purity gate" in `src/client/index.ts`.

The `missingPrimitives` function validates the availability of these components before the market attempts to render [tests/client/primitives-guard.spec.ts:8-29]().

**Missing Primitives Detection Flow**

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `MarketBundle` | Attempts to resolve `@deepseek-ai/dsh-client-ui-primitives`. |
| 2 | `missingPrimitives()` | Iterates through `REQUIRED_PRIMITIVES` and checks if they exist in the resolved module [tests/client/primitives-guard.spec.ts:11-24](). |
| 3 | `apply()` | If any are missing, the market logs a warning and skips UI registration to protect the host process [tests/client/primitives-guard.spec.ts:1-6](). |

Sources: [tests/client/primitives-guard.spec.ts:1-29]().

---

## 3. CSS Design System

The market uses **CSS Modules** for styling, primarily located in `src/client/Market.module.css`. The system follows a "Design Token" approach to ensure compatibility with both Light and Dark modes.

### Token Aliasing
All colors and spacing variables use the `--dsw-alias-` prefix. These tokens are provided by the DSH host. The market provides hardcoded fallbacks for each token to ensure the UI remains readable even if a token is missing.

**Example Token Usage:**
```css
.root {
  color: var(--dsw-alias-label-primary, #1f2328);
}
.tab.on {
  color: var(--dsw-alias-brand-primary, #4f6ef7);
  border-bottom-color: var(--dsw-alias-brand-primary, #4f6ef7);
}
```
[src/client/Market.module.css:8-14]()

### CSS Purity Gate
The market enforces "bundle-purity" for its CSS. It only defines layout-specific styles (grids, cards, banners) and relies on primitives for interactive elements [src/client/Market.module.css:1-6]().

**Key Layout Classes:**
- `.grid`: A responsive CSS Grid for plugin cards [src/client/Market.module.css:39]().
- `.card`: The container for individual plugin entries [src/client/Market.module.css:43]().
- `.cats`: A sticky category navigation bar [src/client/Market.module.css:24]().
- `.progress`: A custom progress bar for installation tracking [src/client/Market.module.css:70-74]().

### Visual Data Flow

**UI Component Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        L_ZH["Chinese Dictionary"]
        L_EN["English Dictionary"]
        Tokens["Design Tokens (Colors/Spacing)"]
    end

    subgraph "Code Entity Space"
        Locales["src/client/locales.ts"]
        CSS["src/client/Market.module.css"]
        PrimGuard["missingPrimitives()"]
        Required["REQUIRED_PRIMITIVES"]
    end

    L_ZH --> Locales
    L_EN --> Locales
    Tokens --> CSS
    Required --> PrimGuard
    
    CSS -- "uses --dsw-alias-*" --> Tokens
    PrimGuard -- "checks" --> UI_Prim["@deepseek-ai/dsh-client-ui-primitives"]
```

Sources: [src/client/Market.module.css:1-80](), [src/client/locales.ts:1-100]().

---

## 4. UI Data Flow & States

The UI components interact with the localization and primitive layers to render the market state.

**State to UI Mapping**

```mermaid
graph LR
    subgraph "MarketState (Code)"
        S_LIVE["state: 'live'"]
        S_RESTART["state: 'restart'"]
        S_BROKEN["state: 'broken'"]
    end

    subgraph "UI Elements (CSS/Locales)"
        C_LIVE[".actLive"]
        C_WARN[".actWarn"]
        C_ERR[".actBroken"]
        T_LIVE["zh.stateLive / en.stateLive"]
    end

    S_LIVE --> C_LIVE
    S_LIVE --> T_LIVE
    S_RESTART --> C_WARN
    S_BROKEN --> C_ERR
```

### Component Hierarchy
1.  **MarketSection**: The root orchestrator using `.root` [src/client/Market.module.css:8]().
2.  **Tabs**: Navigates between Discover, Installed, Themes, and Diagnostics [src/client/Market.module.css:12-14]().
3.  **Plugin Cards**: Rendered within the `.grid` using `.card` [src/client/Market.module.css:39-43]().
4.  **Install Toast**: Uses the `Toast` primitive combined with localized strings like `zh.installing` [src/client/locales.ts:16]().

Sources: [src/client/Market.module.css:1-80](), [src/client/locales.ts:1-316]().

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/restart.ts](src/restart.ts)
- [src/updates.ts](src/updates.ts)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



The Process Management layer handles the execution of external tools, the lifecycle of the host process itself, and the cross-platform complexities of running Node.js and shell commands on Windows, macOS, and Linux. This layer ensures that plugin installations are robust against environment issues and that the DSH host can be updated or restarted without manual user intervention.

## Process Execution Architecture

All process-level operations are centralized in `src/dsh-cli.ts`. Unlike standard DSH plugins that might use a sandboxed shell service, `dsh-market` executes commands via `node:child_process` to ensure it has the necessary permissions to modify the profile's `node_modules` and `package.json` [src/dsh-cli.ts:6-8]().

### Cross-Platform Compatibility
The system handles Windows-specific execution hurdles, such as `.cmd` shims, by routing through `cmd.exe /d /s /c` when necessary [src/dsh-cli.ts:85-105](). On macOS, it automatically injects common binary paths (like Homebrew and Corepack) into the `PATH` environment variable to compensate for minimal environments inherited from the Finder/Dock [src/dsh-cli.ts:22-47]().

**Natural Language to Code Entity Space: Execution Flow**

```mermaid
graph TD
    subgraph "Process Spawning"
        A["User Action (Install/Update)"] --> B["runDshPlugin"]
        B --> C["dshArgv()"]
        C --> D["spawnShim()"]
    end

    subgraph "Platform Handling"
        D -- "Windows" --> E["winCmdShim / cmdCommandLine"]
        D -- "POSIX" --> F["Direct spawn"]
    end

    subgraph "Code Entities"
        B["src/dsh-cli.ts: runDshPlugin"]
        C["src/dsh-cli.ts: dshArgv"]
        D["src/dsh-cli.ts: spawnShim"]
        E["src/dsh-cli.ts: quoteCmdArg"]
    end
```
*Sources: [src/dsh-cli.ts:55-124]()*

---

## pnpm Execution & Compatibility
Plugin management relies heavily on `pnpm`. The market implements a sophisticated retry loop and failure classification system to handle version drifts between `pnpm` v9, v10, and v11.

*   **Failure Recovery:** The `withHoistRecovery` mechanism detects specific errors like `ERR_PNPM_PUBLIC_HOIST_PATTERN_DIFF` (caused by switching `pnpm` majors) and automatically runs a full `pnpm install` to repair the `node_modules` structure before retrying the plugin addition [tests/pnpm-behavior.compat.spec.ts:95-116]().
*   **Workspace Injection:** The system automatically detects if the profile is a `pnpm` workspace and injects the `-w` (workspace-root) flag where required by the specific `pnpm` version in use [src/pnpm-compat.ts:17-18]().

For details, see **[pnpm Execution & Compatibility](#7.1)**.

---

## One-Click Restart
To apply non-hot-pluggable changes, the market provides a secure self-restart mechanism. This allows the host to relaunch the exact invocation that booted it.

*   **Security Gate:** The `/dsh-market/restart` endpoint is protected by `trustedRestartRequest`, which enforces same-origin loopback-only access to prevent remote exploitation [src/restart.ts:24-40]().
*   **Detached Handoff:** The process uses a detached helper script that waits for the current process to exit and its port to become free before spawning the replacement [src/restart.ts:120-153]().
*   **Windows Hidden Console:** On Windows, the replacement is wrapped in `powershell -WindowStyle Hidden` to ensure that child processes do not pop up visible console windows [src/restart.ts:79-105]().

For details, see **[One-Click Restart](#7.2)**.

---

## pnpm Provisioning & DSH Desktop
For users without `pnpm` pre-installed, the market offers a one-click provisioning flow. It also supports specialized runtimes for DSH Desktop.

*   **Provisioning Logic:** `provisionPnpm` attempts to enable `pnpm` via Corepack, falling back to a global `npm` installation if necessary [src/dsh-cli.ts:147-148]().
*   **Path Discovery:** After installation, the system dynamically updates `extraPathDirs` so the newly installed `pnpm` is immediately usable without a full host restart [src/dsh-cli.ts:28-33]().
*   **Desktop Integration:** In DSH Desktop environments, the market delegates package operations to the `DesktopPnpmLike` interface, ensuring that installations respect the desktop application's process locks and UI feedback [src/dsh-cli.ts:152-166]().

For details, see **[pnpm Provisioning & DSH Desktop Runtime](#7.3)**.

**Natural Language to Code Entity Space: Restart Logic**

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Restart Authorization** | `restartAllowed` | [src/restart.ts:19-21]() |
| **Loopback Security** | `trustedRestartRequest` | [src/restart.ts:24-40]() |
| **Platform Wrapping** | `respawnInvocation` | [src/restart.ts:87-105]() |
| **Handoff Orchestrator** | `scheduleRestart` | [src/restart.ts:120-153]() |
| **CLI Argument Resolver** | `dshArgv` | [src/dsh-cli.ts:112-124]() |

---

## Subsystem Links
- **[pnpm Execution & Compatibility](#7.1)**: Deep dive into the `withHoistRecovery` loop and `pnpm` version matrix.
- **[One-Click Restart](#7.2)**: Detailed mechanics of the detached helper and Windows console management.
- **[pnpm Provisioning & DSH Desktop Runtime](#7.3)**: How the market sets up its own environment and integrates with DSH Desktop.

---

# Page: pnpm Execution & Compatibility

# pnpm Execution & Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)

</details>



The `dsh-market` plugin orchestrates package management by invoking the `dsh` CLI, which in turn utilizes `pnpm`. This integration handles the complexities of different `pnpm` major versions, transient network failures, and environment-specific constraints (such as macOS `PATH` inheritance and Windows `.cmd` shims).

## pnpm Execution Model

All plugin operations (install, update, remove) are routed through the `dsh` CLI to ensure that the environment remains consistent with the host application. The market uses a specialized process layer to manage these child processes.

### The dsh CLI Bridge
The host process re-invokes itself using `dshArgv()` to ensure that the child process has access to the same execution context (e.g., `tsx/esm` imports for source launches) [src/dsh-cli.ts:112-124](). On Windows, `dsh` is often a `.cmd` shim, requiring a shell-aware spawn strategy implemented in `spawnShim` [src/dsh-cli.ts:92-105]().

### Workspace Flag Injection
`pnpm` versions have varying requirements for the `--workspace-root` (`-w`) flag. The `pluginArgsFor` function dynamically injects this flag based on the profile's filesystem state:
*   **Injection:** If `pnpm-workspace.yaml` exists in the profile directory, `-w` is added to `add` and `remove` commands [src/pnpm-compat.ts:30-34]().
*   **Compatibility:** `pnpm 9` requires `-w` at workspace roots, while all versions hard-error if `-w` is passed outside of a workspace [src/pnpm-compat.ts:7-11]().

**Sources:** [src/dsh-cli.ts:92-124](), [src/pnpm-compat.ts:7-34](), [tests/pnpm-compat.spec.ts:14-38]()

## withHoistRecovery & Failure Classification

To improve reliability, the market wraps `pnpm` calls in a recovery loop (`withHoistRecovery`) that recognizes and automatically fixes common failure modes.

### Recovery Logic Flow
```mermaid
graph TD
    Start["run(profile, pluginArgs)"] --> CheckOk{"Exit Code == 0?"}
    CheckOk -- "Yes" --> Success["Return Result"]
    CheckOk -- "No" --> Classify["classifyPnpmFailure(output)"]
    
    Classify -- "hoist-pattern-diff" --> Rebuild["run 'pnpm install'"]
    Rebuild --> RetryOrig["Retry Original Command"]
    
    Classify -- "release-age-violation" --> RetryAge["Retry with RELEASE_AGE_OVERRIDE"]
    
    Classify -- "fetch-timeout" --> RetryTimeout["Retry with FETCH_TIMEOUT_OVERRIDE"]
    
    Classify -- "transient-network" --> RetryPlain["Retry once (plain)"]
    
    RetryOrig --> FinalResult["Return Result"]
    RetryAge --> FinalResult
    RetryTimeout --> FinalResult
    RetryPlain --> FinalResult
    
    FinalResult --> Cleanup["cleanOrphanedStore(run, profile)"]
```
**Sources:** [src/install.ts:48-85](), [src/pnpm-compat.ts:78-135]()

### PnpmFailure Classification Matrix
The `classifyPnpmFailure` function maps raw `stderr` to structured `PnpmFailure` objects [src/pnpm-compat.ts:78-135]().

| Code | Cause | Recovery Strategy |
| :--- | :--- | :--- |
| `hoist-pattern-diff` | `node_modules` built by different `pnpm` major [src/pnpm-compat.ts:79-85](). | Run `pnpm install --no-frozen-lockfile` then retry [src/install.ts:53-58](). |
| `release-age-violation` | `pnpm 11` safety check for very new packages [src/pnpm-compat.ts:106-113](). | Retry with `--config.minimumReleaseAge=0` [src/install.ts:59-65](). |
| `fetch-timeout` | 60s default limit hit on slow networks [src/pnpm-compat.ts:66-68](). | Retry with `--config.fetchTimeout=600000` (10 mins) [src/install.ts:75-85](). |
| `transient-network` | Socket hang-ups or 5xx errors [src/pnpm-compat.ts:52-54](). | One-shot plain retry [src/install.ts:67-74](). |
| `ignored-builds` | `pnpm 10+` blocking scripts by default [src/pnpm-compat.ts:118-124](). | Manual user approval required. |

**Sources:** [src/install.ts:48-98](), [src/pnpm-compat.ts:36-135](), [tests/pnpm-compat.spec.ts:40-104]()

## Environment & Path Compatibility

### macOS PATH Resolution
Apps launched via Finder often inherit a minimal `PATH`. The market manually appends well-known binary directories (e.g., `/opt/homebrew/bin`, `/usr/local/bin`) to the environment of spawned processes to ensure `pnpm` and `node` are found [src/dsh-cli.ts:35-47]().

### One-Click Provisioning
If `pnpm` is missing, `provisionPnpm` attempts to install it via `corepack` or `npm -g` [src/dsh-cli.ts:147](). Because a global install might land in a directory not yet on the current process's `PATH`, the market queries `npm prefix -g` and adds the result to `extraPathDirs` for all subsequent spawns [src/dsh-cli.ts:33](), [tests/provision.spec.ts:46-67]().

### Store Cleanup
Failed or timed-out `pnpm` runs can leave orphaned temporary directories in the `pnpm` store (especially for large `github:` tarballs). The `cleanOrphanedStore` function is called after failed runs to reclaim disk space, using PID-based locking to ensure live downloads are not disturbed [src/install.ts:93](), [src/store.ts]().

**Sources:** [src/dsh-cli.ts:33-47](), [src/install.ts:87-93](), [tests/provision.spec.ts:46-83]()

## Technical Entity Mapping

### Natural Language to Code Entity Space

```mermaid
classDiagram
    class pnpm_Execution {
        +runDshPlugin()
        +pluginArgsFor()
        +spawnShim()
    }
    class Failure_Handling {
        +withHoistRecovery()
        +classifyPnpmFailure()
        +isTransientPnpmFailure()
    }
    class Environment_Setup {
        +provisionPnpm()
        +extraPathDirs
        +spawnEnv()
    }
    pnpm_Execution --> Failure_Handling : "uses"
    pnpm_Execution --> Environment_Setup : "configures PATH"
```
**Sources:** [src/dsh-cli.ts:33-105](), [src/install.ts:48-85](), [src/pnpm-compat.ts:30-78]()

### Installation Data Flow

```mermaid
sequenceDiagram
    participant UI as Market UI
    participant IH as install.ts (withHoistRecovery)
    participant CLI as dsh-cli.ts (runPlugin)
    participant PC as pnpm-compat.ts (classify)

    UI->>IH: Install Plugin
    IH->>CLI: run(profile, args)
    CLI-->>IH: Exit Code 1 + stderr
    IH->>PC: classifyPnpmFailure(stderr)
    PC-->>IH: PnpmFailure (hoist-pattern-diff)
    IH->>CLI: run(profile, ['install'])
    CLI-->>IH: Success
    IH->>CLI: run(profile, originalArgs)
    CLI-->>UI: Success
```
**Sources:** [src/dsh-cli.ts:140-149](), [src/install.ts:48-85](), [src/pnpm-compat.ts:78-85]()

---

# Page: One-Click Restart

# One-Click Restart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/index.ts](src/index.ts)
- [src/restart.ts](src/restart.ts)
- [src/settings.ts](src/settings.ts)
- [src/updates.ts](src/updates.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



The One-Click Restart mechanism allows users to relaunch the host process directly from the web interface. This is essential for applying non-hot-pluggable plugin changes (such as updates to the core bundle stack or dependency changes) without requiring manual CLI intervention. The system implements a secure, cross-platform handoff that ensures the replacement process inherits a functional console environment.

## Overview and Security Gates

Restarting a host process from a web endpoint is a sensitive operation. The mechanism is protected by multiple security layers and state checks to prevent unauthorized access or process corruption.

### The trustedRestartRequest Gate
The `/dsh-market/restart` endpoint is protected by `trustedRestartRequest` [src/restart.ts:24-40](). It enforces three strict conditions:
1.  **Loopback Peer**: The request must originate from `127.0.0.1`, `::1`, or the IPv4-mapped loopback `::ffff:127.0.0.1` [src/restart.ts:26]().
2.  **No Proxying**: Any presence of proxy headers (`Forwarded`, `X-Forwarded-For`, `X-Real-IP`) causes immediate rejection, ensuring the peer is the actual browser on the same machine, not a remote attacker through a tunnel [src/restart.ts:28-30]().
3.  **Same-Origin Policy**: The `Origin` header must match the `Host` header exactly, and use `http:` or `https:` protocols [src/restart.ts:31-39]().

### Supervisor Mode (`allowRestart`)
In managed environments (e.g., systemd, pm2, or DSH Desktop), the market's restart logic is often undesirable because a supervisor service manages the process lifecycle.
*   **Desktop Discrimination**: If `desktopProfiles` is detected, `allowRestart` is forced to `false` [src/index.ts:80]().
*   **User Configuration**: For CLI users, this is exposed as a toggle in the **Settings** card [src/client/SettingsCard.tsx:75-84]() and persisted in the market's own settings namespace [src/settings.ts:31-37]().

**Sources:** [src/restart.ts:1-40](), [src/index.ts:48-92](), [src/settings.ts:22-67](), [src/client/SettingsCard.tsx:50-96]()

## Relaunch Implementation

The restart process involves capturing the current process state and handing it off to a detached helper.

### Process Invocation Mapping
The system uses `restartLaunch` to capture the original binary path and arguments used to boot DSH [src/restart.ts:70-77](). This ensures that flags like `--profile` or custom node imports are preserved in the next session.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `dshArgv()` | Captures the original DSH CLI invocation. | [src/restart.ts:71]() |
| `respawnInvocation` | Wraps the command for platform-specific console handling. | [src/restart.ts:87-105]() |
| `scheduleRestart` | Orchestrates the detached helper and SIGTERM. | [src/restart.ts:120-153]() |

### Windows Console Fix (#40)
On Windows, a standard `detached: true` spawn results in a `DETACHED_PROCESS` that lacks a console. This causes every subsequent child process (like pnpm or sandbox tools) to pop up a new visible terminal window. To fix this, the market wraps the Windows relaunch in a hidden PowerShell command:
`powershell.exe -NoProfile -WindowStyle Hidden -Command "& 'node.exe' ...args"` [src/restart.ts:98-104]().
This provides the replacement host with a hidden console that all children inherit, preventing window flickering [tests/restart.spec.ts:1-27]().

**Sources:** [src/restart.ts:70-105](), [tests/restart.spec.ts:1-38]()

## The Detached Handoff Flow

The restart is performed by a "helper" process to avoid port conflicts and ensure the new process starts only after the old one has exited.

### Restart Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "MarketSection (Browser)"
    participant Host as "dsh-market Host (Node.js)"
    participant Helper as "Detached Helper (Node.js -e)"
    participant NewHost as "Replacement DSH Host"

    Client->>Host: POST /dsh-market/restart
    Note over Host: trustedRestartRequest() check
    Host-->>Client: 200 OK (Restarting...)
    
    rect rgb(240, 240, 240)
    Note right of Host: scheduleRestart()
    Host->>Helper: spawn(process.execPath, ['-e', ...], { detached: true })
    Host->>Host: setTimeout(SIGTERM, 500)
    end

    Note over Helper: setTimeout(1500ms)
    Note over Helper: Wait for Port to clear
    
    Helper->>NewHost: spawn(dshArgv, { detached: true, stdio: [ignore, logOut, logErr] })
    Helper->>Helper: child.unref()
    Note over Helper: Helper Exits
    
    NewHost->>NewHost: Boot with new Plugins
    Client->>NewHost: Poll /dsh-market/status (Detects new Boot ID)
    Client->>Client: window.location.reload()
```
**Sources:** [src/restart.ts:120-153](), [src/routes.ts:21-53]()

## Client-Side Detection

The client detects a successful restart by tracking a **Boot ID**.

1.  **Status Polling**: The client continuously polls `/dsh-market/status`.
2.  **Boot ID**: The server generates a unique ID (or timestamp) when it starts.
3.  **Reload Trigger**: If the status response returns a different Boot ID than the one the client initially loaded with, the client knows the host has restarted and triggers a full browser `window.location.reload()` to refresh the UI and injected plugin bundles.

### Data Flow: Restart Control

```mermaid
graph TD
    subgraph "Client Space"
        MS["MarketSection.tsx"] -->|POST| R_REQ["/dsh-market/restart"]
        SC["SettingsCard.tsx"] -->|Toggle| AS["allowRestart (MarketSettings)"]
    end

    subgraph "Host Space"
        R_REQ --> TR["trustedRestartRequest()"]
        TR -->|Authorized| SR["scheduleRestart()"]
        AS -->|Read| RA["restartAllowed()"]
        RA -->|Check| SR
        
        SR --> HI["restartLaunch()"]
        HI --> RI["respawnInvocation()"]
        RI --> H_SPAWN["spawn(Helper)"]
    end

    subgraph "OS / Runtime"
        H_SPAWN -->|Detached| HP["Helper Process"]
        HP -->|Wait 1.5s| NH["New DSH Host"]
        NH -->|Log| LOG["dsh-market-restart-*.log"]
    end

    style R_REQ stroke-dasharray: 5 5
    style AS stroke-dasharray: 5 5
```
**Sources:** [src/restart.ts:120-153](), [src/settings.ts:28-37](), [src/client/index.ts:89-130]()

---

# Page: pnpm Provisioning & DSH Desktop Runtime

# pnpm Provisioning & DSH Desktop Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/SettingsCard.tsx](src/client/SettingsCard.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/index.ts](src/index.ts)
- [src/settings.ts](src/settings.ts)
- [tests/index-desktop.spec.ts](tests/index-desktop.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)

</details>



The `dsh-market` provisioning system ensures that the required package management environment (`pnpm`) is available and correctly configured, regardless of whether the application is running in a standard CLI environment or within the **DSH Desktop** (Electron) runtime. It handles the discovery of binaries in non-standard `PATH` locations and provides a one-click setup flow for users lacking a local `pnpm` installation.

## pnpm Provisioning Flow

When the market detects that `pnpm` is missing, it initiates a multi-stage provisioning sequence. This flow is designed to handle cases where Node.js is present but the package manager is not, or where the package manager is installed into a directory not currently in the process's `PATH`.

### One-Click Setup Logic
The `provisionPnpm` function attempts to enable or install `pnpm` using three fallback strategies:
1.  **Corepack**: Attempts `corepack enable pnpm` to use the Node.js built-in manager [src/dsh-cli.ts:246-248]().
2.  **Global npm**: If corepack fails, it attempts a global installation via `npm install -g pnpm` [src/dsh-cli.ts:251-253]().
3.  **Prefix Discovery**: If `pnpm` is still not found in the `PATH` after installation, the system calls `npm prefix -g` to find where the global binaries were placed [src/dsh-cli.ts:258-261]().

### Path Discovery and `extraPathDirs`
A significant challenge in Desktop environments (especially macOS) is that applications launched via the GUI often inherit a minimal `PATH` [src/dsh-cli.ts:22-26](). The market solves this by:
*   Maintaining an internal `extraPathDirs` array for directories discovered at runtime [src/dsh-cli.ts:33-33]().
*   Injecting well-known paths (e.g., `/opt/homebrew/bin`, `/usr/local/bin`) into every spawned child process [src/dsh-cli.ts:40-45]().
*   Updating `extraPathDirs` immediately after a successful `npm prefix -g` call so that subsequent plugin installs work without a full application restart [src/dsh-cli.ts:262-263]().

### Provisioning Data Flow
The following diagram illustrates the transition from a missing dependency to a functional environment.

**Provisioning Decision Tree**
```mermaid
graph TD
    Start["provisionPnpm()"] --> CP["corepack enable pnpm"]
    CP -- "Success" --> Verify["probePnpm()"]
    CP -- "Failure" --> NPM["npm install -g pnpm"]
    NPM -- "Success" --> Verify
    Verify -- "Found in PATH" --> Done["Return {ok: true}"]
    Verify -- "Not in PATH" --> Prefix["npm prefix -g"]
    Prefix -- "Returns Path" --> UpdatePath["Add to extraPathDirs"]
    UpdatePath --> Done
    NPM -- "Failure" --> Hint["Return provisionHint (Bilingual)"]
```
Sources: [src/dsh-cli.ts:236-276](), [src/dsh-cli.ts:33-47]()

## DSH Desktop Runtime Integration

When running inside **DSH Desktop**, `dsh-market` transitions from a standalone CLI tool to a managed plugin that delegates package operations to the Desktop's host process.

### The `DesktopPnpmLike` Interface
The host identifies the Desktop environment by checking for the presence of the `desktopProfiles` service [src/index.ts:51-52](). In this mode, the market consumes the `desktopPnpm` service, which adheres to the `DesktopPnpmLike` interface [src/dsh-cli.ts:152-166]().

Key characteristics of the Desktop Runtime:
*   **Delegation**: Instead of spawning `node` directly, the market calls `service.runPlugin`, allowing the Desktop host to manage process priority and security [src/dsh-cli.ts:201-205]().
*   **Lifecycle Management**: The `createDesktopPluginRuntime` creates a specialized runtime that tracks active operations and ensures they are disposed of when the plugin is unmounted [src/dsh-cli.ts:186-218]().
*   **Immutable Configuration**: In Desktop mode, `allowRestart` is forced to `false` because the Electron process lifecycle is managed by the Desktop launcher [src/index.ts:80-81]().

### Entity Mapping: Host vs. Desktop
This diagram maps the internal code entities used to abstract the environment differences.

**Runtime Abstraction Mapping**
```mermaid
classDiagram
    class PluginCommandRuntime {
        <<interface>>
        +runPlugin()
        +probePnpm()
        +provisionPnpm()
    }
    class DesktopPluginRuntime {
        <<interface>>
        +dispose()
    }
    class DesktopPnpmLike {
        <<interface>>
        +runPlugin(args, invokingDir, signal)
    }

    PluginCommandRuntime <|-- DesktopPluginRuntime
    DesktopPluginRuntime ..> DesktopPnpmLike : delegates to
    
    style DesktopPluginRuntime stroke-dasharray: 5 5
```
Sources: [src/dsh-cli.ts:144-171](), [src/index.ts:71-74]()

## Implementation Details

### Bilingual Error Messages (`provisionHint`)
If provisioning fails, the market provides localized hints to the user. The `provisionHint` function detects common failure modes:
*   **ENOENT**: Suggests that Node.js is not installed or not in the `PATH` [src/dsh-cli.ts:279-281]().
*   **General Failure**: Provides a generic "Manual installation required" message in both Chinese and English [src/dsh-cli.ts:282-284]().

### The `apply` Hook Logic
The `apply` function in `src/index.ts` serves as the entry point for environment discrimination:
1.  **CLI Path**: If `desktopProfiles` is absent, it resolves the profile from `argv` or defaults to `web`, then mounts standard routes [src/index.ts:52-63]().
2.  **Desktop Path**: If `desktopProfiles` is present, it waits for `desktopPnpm`, creates a `DesktopPluginRuntime`, and mounts routes using the Desktop-provided profile directory [src/index.ts:71-89]().

### Configuration & Settings Card
The `MarketSettings` interface allows users to toggle `allowRestart` via the UI [src/settings.ts:31-37](). 
*   **Standard Mode**: The `SettingsCard` renders a toggle switch that writes to the `dsh-market` settings namespace [src/client/SettingsCard.tsx:50-96]().
*   **Desktop Mode**: The settings service is still initialized, but the UI card for `allowRestart` is generally hidden or disabled as the host overrides this value [src/index.ts:57-61]().

| Feature | Standard CLI | DSH Desktop |
| :--- | :--- | :--- |
| **Process Spawning** | `node:child_process` (spawn) | `desktopPnpm` Service |
| **Profile Resolution** | `--profile` flag or `web` | `desktopProfiles.current` |
| **Restart Capability** | Configurable (default: true) | Always `false` |
| **Path Handling** | Standard `PATH` + well-known | `PATH` + `extraPathDirs` |

Sources: [src/index.ts:48-92](), [src/dsh-cli.ts:186-218](), [src/settings.ts:51-67](), [src/client/SettingsCard.tsx:50-96]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [TESTING.md](TESTING.md)
- [src/registry.ts](src/registry.ts)
- [tests/web/fixtures/fixture-a/package.json](tests/web/fixtures/fixture-a/package.json)
- [tests/web/market.e2e.ts](tests/web/market.e2e.ts)
- [tests/web/scaffold.ts](tests/web/scaffold.ts)

</details>



The `dsh-market` testing infrastructure follows a four-layer strategy designed to balance execution speed, logic verification, and real-world environmental fidelity. All layers utilize **Vitest** as the unified test runner, with **Playwright** integrated as a library for browser-based automation rather than a standalone runner [TESTING.md:1-4]().

## Four-Layer Strategy

The following table summarizes the testing layers, their execution environments, and their roles in the CI pipeline.

| Layer | Scope | Key Technologies | CI Job |
| :--- | :--- | :--- | :--- |
| **1. Behavioral** | Pure orchestration & HTTP routes | `FakeDsh` simulator, Vitest | `check` |
| **2. Component** | React UI & Localization | `jsdom`, `testing-library`, TSX | `check` |
| **3. Web E2E** | Real `dsh` + Browser automation | Playwright, `launchMarketScaffold` | `web-e2e` |
| **4. Perimeter** | pnpm Matrix & Smoke tests | `test:compat`, `.mjs` scripts | `pnpm-compat` |

Sources: [TESTING.md:6-11](), [.github/workflows/ci.yml:8-41]()

### Layer 1: Behavioral & Component Tests
Layer 1 focuses on the core logic of the market host. It utilizes a `FakeDsh` simulator to provide a real filesystem environment and scriptable npm states, allowing for the testing of complex update logic without needing to publish actual packages [TESTING.md:8](). Layer 2 extends this to the client side, using `jsdom` to render real TSX components against the actual bilingual locale dictionaries [TESTING.md:9]().

For details, see [Behavioral & Component Tests (Layers 1–2)](#8.1).

### Layer 2: Web E2E Tests
This layer addresses the "model gap" where simulated environments fail to capture the nuances of the real `pnpm` and `dsh` loader interaction [TESTING.md:13-19](). It boots a real `dsh` instance in a temporary `DSH_HOME` and installs the market from a packed tarball [tests/web/scaffold.ts:82-86]().

**Verification via Liveness Proof:**
The `install.e2e.ts` suite uses a fixture plugin (e.g., `dshm-e2e-fixture-a`) that registers its own HTTP route upon activation. A test only passes if the browser can successfully hit that route, proving that the full chain—registry check, pnpm resolution, and Cordis hot-mounting—is functional [TESTING.md:21-26](), [tests/web/fixtures/fixture-a/package.json:1-13]().

For details, see [Web E2E Tests (Layer 3)](#8.2).

### Layer 3: Compatibility & CI Pipeline
Layer 4 ensures the market survives the volatile `pnpm` ecosystem. It runs a matrix against `pnpm` versions 9, 10, and 11 to pin failure signatures (such as the "fresh release hold" in v11) and verify the market's automated recovery paths [TESTING.md:11](), [.github/workflows/ci.yml:29-32](). It also includes packaging smoke tests to ensure the production bundle boots correctly [TESTING.md:11]().

For details, see [Compatibility & CI Pipeline (Layer 4)](#8.3).

## Test Environment Architecture

The following diagrams illustrate how the testing infrastructure bridges the gap between high-level test concepts and specific code entities.

### E2E Scaffold Lifecycle
This diagram shows how `launchMarketScaffold` sets up the environment for Layer 3 tests.

```mermaid
graph TD
    subgraph "Host Environment"
        [Test_Runner] -- "calls" --> A["launchMarketScaffold()"]
        A -- "creates" --> B["mkdtemp(dshm-e2e-home-)"]
        A -- "runs" --> C["npm pack"]
        C -- "yields" --> D[".tgz tarball"]
        A -- "executes" --> E["dsh plugin add tarball"]
    end

    subgraph "DSH_HOME (Isolated)"
        E -- "populates" --> F["profiles/web/package.json"]
        G["startFixtureRegistry()"] -- "writes" --> H[".npmrc (registry=localhost)"]
    end

    subgraph "Runtime"
        I["spawn(dsh --profile web)"] -- "monitors" --> J["/dsh-market/status"]
        J -- "returns 200" --> K["WebScaffold Ready"]
    end
```
Sources: [tests/web/scaffold.ts:86-146](), [TESTING.md:28-32]()

### The Liveness Proof Chain
This diagram demonstrates how a test verifies a successful installation by interacting with the code entities involved in the plugin lifecycle.

```mermaid
graph LR
    subgraph "Natural Language: 'Plugin is Live'"
        direction TB
        L1["Plugin installed"]
        L2["Module loaded"]
        L3["Route active"]
    end

    subgraph "Code Entity Space"
        direction TB
        C1["pnpm install dshm-e2e-fixture-a"]
        C2["MarketHotTree / hot-mount"]
        C3["fixture-a/index.js -> apply()"]
        C4["ctx.router.get('/fixture-ok')"]
    end

    L1 <--> C1
    L2 <--> C2
    L2 <--> C3
    L3 <--> C4
```
Sources: [TESTING.md:21-27](), [tests/web/fixtures/fixture-a/package.json:1-13]()

## Cross-Platform Considerations

The testing infrastructure is explicitly designed to handle Windows-specific quirks, which account for a significant portion of bug reports [.github/workflows/ci.yml:43-48]().

*   **Path Resolution:** Uses `fileURLToPath` instead of `.pathname` to avoid leading slash issues on Windows [tests/web/scaffold.ts:22-27]().
*   **Process Management:** Uses `taskkill /T` on Windows to walk the process tree, as POSIX-style group signals (`-pid`) are unsupported [tests/web/scaffold.ts:156-160]().
*   **Shell Execution:** Commands are spawned with `shell: true` to ensure the `dsh` shim is correctly resolved via the PATH [tests/web/scaffold.ts:121]().

Sources: [tests/web/scaffold.ts:22-27](), [tests/web/scaffold.ts:156-160](), [.github/workflows/ci.yml:43-48]()

---

# Page: Behavioral & Component Tests (Layers 1–2)

# Behavioral & Component Tests (Layers 1–2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [src/registry.ts](src/registry.ts)
- [tests/client/market-section.client.spec.tsx](tests/client/market-section.client.spec.tsx)
- [tests/web/fixtures/fixture-a/package.json](tests/web/fixtures/fixture-a/package.json)
- [vitest.config.ts](vitest.config.ts)
- [vitest.web.config.ts](vitest.web.config.ts)

</details>



The `dsh-market` testing strategy follows a four-layer model designed to balance speed, isolation, and fidelity. Layers 1 and 2 focus on behavioral orchestration and UI component integrity, running entirely within Vitest without requiring a full browser environment or real network access [TESTING.md:6-9]().

## Layer 1: Behavioral & Orchestration Specs

Layer 1 tests verify the server-side logic and HTTP route integration. These specs operate against a real temporary filesystem but use a programmable **FakeDsh** simulator to model the behavior of the `dsh` CLI and `pnpm` [TESTING.md:8-8]().

### Implementation & Data Flow
The core of Layer 1 is the `flows.spec.ts` suite, which drives every HTTP route defined in the host. By using a simulator, the suite can test complex update logic and failure recovery (like `withHoistRecovery`) without actually publishing packages to npm [TESTING.md:8-8]().

1.  **Environment Setup**: A fresh temporary directory is created for each test to serve as `DSH_HOME`.
2.  **Route Execution**: The suite invokes the handlers registered by `mountMarketRoutes` [src/index.ts]().
3.  **State Simulation**: `FakeDsh` allows scriptable `pnpm` states, enabling assertions on how the market handles `hoist-pattern-diff` or `fetch-timeout` signatures without real network latency [TESTING.md:15-18]().

### Behavioral Mapping
The following diagram bridges the natural language test scenarios to the specific code entities involved in Layer 1 execution.

**Layer 1: Code-to-Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install a plugin'"]
        B["'Check for updates'"]
        C["'Toggle a plugin'"]
    end

    subgraph "Code Entity Space"
        A --> D["mountMarketRoutes('/dsh-market/install')"]
        B --> E["checkUpdates()"]
        C --> F["writeQueue.add('cordis.patch.yml')"]
        
        D --> G["runDshPlugin()"]
        E --> H["loadRegistry()"]
        F --> I["MarketHost.toggle()"]
    end

    subgraph "Simulation Layer"
        G -.-> J["FakeDsh (pnpm simulator)"]
        H -.-> K["Registry Snapshot (Local JSON)"]
    end
```
**Sources:** [TESTING.md:8-18](), [src/registry.ts:52-55](), [src/index.ts:1-50]()

---

## Layer 2: Component Specs (jsdom)

Layer 2 focuses on the React client bundle. These tests use `jsdom` and `@testing-library/react` to render the **REAL** TSX components, utilizing the actual bilingual locale dictionaries and the `@deepseek-ai/dsh-client-ui-primitives` library [tests/client/market-section.client.spec.tsx:2-7]().

### Key Components & Mocking
The host boundary is simulated by stubbing the `fetch` API. The `stubFetch` function intercepts requests to `/dsh-market/*` and returns fixture payloads representing the registry, installed plugins, and system status [tests/client/market-section.client.spec.tsx:28-50]().

*   **MarketSection**: The top-level component under test [tests/client/market-section.client.spec.tsx:11-11]().
*   **Locale Integration**: Uses the real `en` dictionary from `src/client/locales.ts` [tests/client/market-section.client.spec.tsx:13-13]().
*   **Search & Filter**: Tests verify that the search input narrows the plugin grid and category pills correctly filter results [tests/client/market-section.client.spec.tsx:144-156]().

### Diagnostic Visualization
Layer 2 specs also validate how the UI handles complex diagnostic data, such as shared host dependency warnings [tests/client/market-section.client.spec.tsx:84-142]().

**Component Data Flow**
```mermaid
sequenceDiagram
    participant Test as "Vitest (jsdom)"
    participant UI as "MarketSection (TSX)"
    participant Mock as "stubFetch"

    Test->>UI: render(<MarketSection />)
    UI->>Mock: GET /dsh-market/registry
    Mock-->>UI: { plugins: [...], categories: {...} }
    UI->>UI: Filter & Sort Grid
    Test->>UI: fireEvent.change(SearchInput, "notify")
    UI->>Test: DOM Update (only "dsh-notify" visible)
```
**Sources:** [tests/client/market-section.client.spec.tsx:75-152]()

---

## Vitest Configuration

The testing infrastructure is split across multiple configuration files to optimize execution speed and environment isolation.

| Config File | Scope | Environment | Purpose |
| :--- | :--- | :--- | :--- |
| `vitest.config.ts` | Layers 1 & 2 | `node` / `jsdom` | Fast unit and component tests; excludes compat specs [vitest.config.ts:6-9](). |
| `vitest.web.config.ts` | Layer 3 | `node` | E2E specs using Playwright as a library; runs serially [vitest.web.config.ts:7-14](). |
| `vitest.compat.config.ts` | Layer 4 | `node` | pnpm version matrix compatibility tests [vitest.config.ts:3-5](). |

### Configuration Details
*   **Dependency Inlining**: The `vitest.config.ts` inlines `@deepseek-ai/dsh-client-` and `katex` to ensure CSS imports are processed correctly by Vite's transform during `jsdom` runs [vitest.config.ts:12-18]().
*   **Timeouts**: Layer 1/2 tests have a 20s timeout [vitest.config.ts:11-11](), while Layer 3 (Web E2E) is extended to 180s to account for real `pnpm` installations [vitest.web.config.ts:10-10]().

**Sources:** [vitest.config.ts:1-20](), [vitest.web.config.ts:1-14]()

---

## Registry Mocking & Snapshots

To ensure Layer 1 and 2 tests are deterministic and offline-capable, they rely on a local registry snapshot [src/registry.ts:52-55]().

*   **Registry Structure**: Includes `name`, `owner`, `npm` (optional), and `category` [src/registry.ts:9-27]().
*   **Snapshot Fallback**: If the `DSHM_REGISTRY_URL` (typically `awesome-dsh-plugin.com`) is unreachable, the system falls back to `data/registry-snapshot.json` [src/registry.ts:47-55]().
*   **Fixture Registry**: In Layer 3, a local server (`tests/web/registry.ts`) serves real tarballs to `pnpm` to drive the install chain end-to-end [TESTING.md:28-32]().

**Sources:** [src/registry.ts:47-71](), [TESTING.md:28-32](), [tests/client/market-section.client.spec.tsx:15-23]()

---

# Page: Web E2E Tests (Layer 3)

# Web E2E Tests (Layer 3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/web/fixtures/fixture-a/cordis.patch.yml](tests/web/fixtures/fixture-a/cordis.patch.yml)
- [tests/web/fixtures/fixture-a/index.js](tests/web/fixtures/fixture-a/index.js)
- [tests/web/install.e2e.ts](tests/web/install.e2e.ts)
- [tests/web/market.e2e.ts](tests/web/market.e2e.ts)
- [tests/web/registry.ts](tests/web/registry.ts)
- [tests/web/scaffold.ts](tests/web/scaffold.ts)
- [tsconfig.tests.json](tsconfig.tests.json)

</details>



Layer 3 represents the highest tier of the `dsh-market` testing strategy. While Layer 1 and 2 tests use `FakeDsh` models to simulate behavior, Layer 3 tests execute against a **real** DeepSeek Harness (DSH) environment, real `pnpm` binaries, real `cordis` plugin mounting, and real Chromium browsers via Playwright [tests/web/install.e2e.ts:1-20]().

## Overview of the Test Scaffold

The infrastructure is centered around `launchMarketScaffold`, which creates a hermetic environment for each test run to ensure isolation and reproducibility.

### The launchMarketScaffold Pipeline

The scaffold automates the transition from source code to a running DSH instance:

1.  **Isolation**: Creates a temporary `DSH_HOME` using `mkdtempSync` [tests/web/scaffold.ts:89-89]().
2.  **Packaging**: Runs `npm pack` to generate a `.tgz` tarball of the current codebase [tests/web/scaffold.ts:94-94]().
3.  **Installation**: Invokes the real `dsh` CLI to add the market plugin from the tarball into the temporary profile [tests/web/scaffold.ts:96-96]().
4.  **Registry Provisioning**: Boots a local HTTP server to serve fixtures as if they were on a public registry [tests/web/scaffold.ts:102-102]().
5.  **Process Management**: Spawns the `dsh` process and polls the `/dsh-market/status` endpoint until the system is ready [tests/web/scaffold.ts:120-144]().

### Process Tree Control

A critical challenge in E2E testing is ensuring that `dsh` and all its child processes (like `pnpm` or `node` shims) are terminated correctly.
-   **POSIX**: Uses `process.kill(-pid)` to address the entire process group [tests/web/scaffold.ts:156-159]().
-   **Windows**: Uses `taskkill /F /T /PID` to recursively walk the process tree, preventing orphaned processes from holding the network port [tests/web/scaffold.ts:161-165]().

**Scaffold Data Flow**

```mermaid
graph TD
    subgraph "Host System"
        SRC["Source Code"] -- "npm pack" --> TAR["Market Tarball (.tgz)"]
        TAR -- "dsh plugin add" --> PROFILE["Temp DSH_HOME"]
    end

    subgraph "Test Process"
        REG["Local Registry (registry.ts)"] -- "catalogUrl" --> DSH
        DSH["dsh --profile web"] -- "http status" --> POLL["Settle Check"]
    end

    PROFILE --> DSH
    POLL -- "Ready" --> SPECS["Vitest / Playwright Specs"]
```
Sources: [tests/web/scaffold.ts:86-146](), [tests/web/registry.ts:78-134]()

## Local Fixture Registry

To test the installation chain without touching the public npm network, the system uses a custom `FixtureRegistry`.

### Package Resolution & Redirection
The registry serves `packument` (metadata) and `tarball` files for local fixtures located in `tests/web/fixtures` [tests/web/registry.ts:27-52](). 
-   **Fixture Packing**: Each fixture is packed using `npm pack` so that the internal layout matches a real production package [tests/web/registry.ts:46-46]().
-   **Upstream Proxy**: If a requested package is not a fixture (e.g., a core DSH dependency), the registry issues a `302 Redirect` to `https://registry.npmjs.org` [tests/web/registry.ts:102-105]().
-   **Catalog Injection**: The market is pointed to this registry via the `DSHM_REGISTRY_URL` environment variable, forcing it to see the fixtures in its "Discover" view [tests/web/scaffold.ts:112-112]().

Sources: [tests/web/registry.ts:1-14](), [tests/web/registry.ts:78-125]()

## The install.e2e.ts Liveness-Proof Pattern

A common failure mode in earlier versions was "inference drift," where the market UI reported a plugin as "Live," but `cordis` had actually failed to load it. Layer 3 tests use a **Liveness Marker** to provide ground truth.

### The Liveness Marker Implementation
Each test fixture (e.g., `fixture-a`) contains code that writes a file to the filesystem when it successfully mounts and removes it when it unmounts.

| Entity | Role | File Path |
| :--- | :--- | :--- |
| **Fixture Logic** | Writes `e2e-*.alive` file inside `ctx.inject(['webServer'], ...)` | [tests/web/fixtures/fixture-a/index.js:23-31]() |
| **Cleanup** | `rmSync` the marker inside the `host.effect` disposal return | [tests/web/fixtures/fixture-a/index.js:29-29]() |
| **Test Assertion** | `reallyLive(name)` checks `existsSync` for the marker | [tests/web/install.e2e.ts:74-74]() |

This ensures that the test only passes if the full chain (HTTP Route -> pnpm install -> manifest update -> cordis hot-mount) actually resulted in code execution.

**Liveness Proof Sequence**

```mermaid
sequenceDiagram
    participant T as Test Runner
    participant M as Market Host
    participant P as pnpm
    participant C as Cordis (Loader)
    participant F as Fixture A

    T->>M: POST /dsh-market/install {url: fixture-a}
    M->>P: run pnpm add fixture-a
    P-->>M: Success
    M->>M: write cordis.patch.yml
    M->>C: trigger hot-mount
    C->>F: apply(ctx)
    F->>F: write DSH_HOME/e2e-fixture-a.alive
    T->>T: reallyLive("fixture-a") -> exists?
    T-->>T: Assert TRUE
```
Sources: [tests/web/install.e2e.ts:102-116](), [tests/web/fixtures/fixture-a/index.js:1-32]()

## Browser Automation (market.e2e.ts)

While `install.e2e.ts` focuses on the host-side logic, `market.e2e.ts` uses Playwright to verify the React UI.

### Key Verification Points
-   **Onboarding Bypass**: The test automatically clicks through DSH onboarding dialogs (testing notices, API keys) to reach the settings page [tests/web/market.e2e.ts:33-44]().
-   **Console Tripwire**: A `watchConsole` helper monitors the browser console. The test fails if any errors occur, excluding expected network failures like missing GitHub avatars [tests/web/market.e2e.ts:119-124]().
-   **Pagination**: Verifies that the catalog is capped (e.g., 24 items) and that the pager component functions [tests/web/market.e2e.ts:52-62]().
-   **Search/Filter**: Fills the search input and asserts that the grid content changes, ensuring the client-side filtering logic is operational [tests/web/market.e2e.ts:73-99]().

Sources: [tests/web/market.e2e.ts:1-125]()

## CI Pipeline Integration

Layer 3 tests are executed in GitHub Actions across both Ubuntu and Windows.

-   **DSH Pre-requisite**: The CI environment installs a pinned version of the DSH CLI (`@deepseek-ai/dsh@0.1.0-rc.7`) to ensure compatibility [.github/workflows/ci.yml:63-63]().
-   **Required Enforcement**: The `DSHM_E2E_REQUIRED=1` flag ensures that if the DSH CLI fails to install, the tests fail loudly instead of silently skipping [.github/workflows/ci.yml:70-73]().
-   **pnpm Compatibility**: A specific `pnpm-compat` job tests the market against multiple versions of `pnpm` (v9, v10, v11) to catch breaking changes in `pnpm` output or behavior [.github/workflows/ci.yml:32-41]().

Sources: [.github/workflows/ci.yml:43-73](), [tests/web/scaffold.ts:51-59]()

---

# Page: Compatibility & CI Pipeline (Layer 4)

# Compatibility & CI Pipeline (Layer 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/restart-smoke.mjs](scripts/restart-smoke.mjs)
- [scripts/smoke-spawn.mjs](scripts/smoke-spawn.mjs)
- [tests/dsh-cli.spec.ts](tests/dsh-cli.spec.ts)
- [tests/web/market.e2e.ts](tests/web/market.e2e.ts)
- [tests/web/scaffold.ts](tests/web/scaffold.ts)

</details>



This section covers the final layer of the `dsh-market` testing and delivery infrastructure. It focuses on cross-platform process compatibility (specifically Windows `cmd.exe` shims), the pnpm version compatibility matrix, the automated Web E2E suite using Playwright, and the GitHub Actions workflows that govern releases.

## Overview of the CI Pipeline

The CI pipeline is designed to catch platform-specific regressions—such as path separator issues or process signal handling differences—before they reach production. It employs a tiered strategy:

1.  **Check & Unit**: Basic linting and Vitest unit tests.
2.  **Compatibility Matrix**: Testing against multiple `pnpm` versions (v9, v10, v11) to identify breaking changes in peer dependency handling or hoisting.
3.  **Web E2E**: Booting a real DSH instance in a temporary environment and driving it via Chromium.
4.  **Smoke Tests**: Fast, standalone scripts that verify core assumptions about the runtime environment.

### GitHub Actions Workflow

The primary CI job is defined in `.github/workflows/ci.yml`. It runs on both `ubuntu-latest` and `windows-latest` to ensure cross-platform parity.

| Job | Purpose | Platform |
| :--- | :--- | :--- |
| `check` | Runs `npm run check`, unit tests, and smoke scripts (`preflight`, `validate-registry`, `smoke-spawn`). | Linux & Windows |
| `pnpm-compat` | Specifically tests the market's recovery paths against different `pnpm` versions. | Linux |
| `web-e2e` | Installs a pinned DSH RC, packs the market, and runs Playwright specs. | Linux & Windows |

**Sources:** [ .github/workflows/ci.yml:8-74 ]()

---

## Process & Restart Smoke Tests

Because `dsh-market` interacts deeply with the host operating system to manage plugin installations and service restarts, specific smoke tests are used to validate these low-level interactions.

### Spawn Compatibility (`smoke-spawn.mjs`)
On Windows, `npm` and `pnpm` are often implemented as `.cmd` or `.ps1` shims. Direct spawning via `node:child_process` without a shell frequently fails. The `smoke-spawn.mjs` script verifies that the `cmd.exe` invocation logic used in the codebase correctly handles these shims and their arguments.

**Sources:** [ scripts/smoke-spawn.mjs:1-47 ]()

### Restart Security & Logic (`restart-smoke.mjs`)
This script validates the `trustedRestartRequest` logic, ensuring that restart triggers are only accepted from the loopback interface (`127.0.0.1` or `::1`) and verify the `Origin` header to prevent DNS rebinding or cross-site attacks.

**Sources:** [ scripts/restart-smoke.mjs:1-38 ]()

### Logic Flow: Trusted Restart Validation
The following diagram illustrates how `trustedRestartRequest` filters incoming HTTP requests to the restart endpoint.

```mermaid
graph TD
    subgraph "Restart Validation Logic"
    A["Incoming Request"] --> B{"check remoteAddress"}
    B -- "Not 127.0.0.1/::1" --> C["Reject (False)"]
    B -- "Is Loopback" --> D{"check x-forwarded-for"}
    D -- "Header Present" --> C["Reject (Proxy Detected)"]
    D -- "Header Absent" --> E{"check Origin/Host"}
    E -- "Mismatch/External" --> C
    E -- "Matches Local" --> F["Accept (True)"]
    end
```
**Sources:** [ scripts/restart-smoke.mjs:6-20 ](), [ lib/restart.js:4-4 ]()

---

## Web E2E Infrastructure

The Web E2E layer uses `launchMarketScaffold` to create a hermetic testing environment. This is not a mocked environment; it uses a real DSH binary and a packed version of the current `dsh-market` source.

### The Scaffolding Process
1.  **Temp Home**: Creates a temporary `DSH_HOME` using `mkdtempSync`.
2.  **Pack & Install**: Runs `npm pack` on the repository and uses the DSH CLI to install the resulting `.tgz` into the temporary profile.
3.  **Fixture Registry**: Optionally starts a local npm registry (`startFixtureRegistry`) to test plugin installation without hitting the public npm network.
4.  **Process Management**: Spawns DSH. On Windows, it uses `taskkill /T` to ensure the entire process tree (including shims) is terminated after tests.

**Sources:** [ tests/web/scaffold.ts:86-156 ]()

### E2E Test Suite (`market.e2e.ts`)
The Playwright suite verifies the user journey from the DSH Settings menu into the Market UI. It asserts on:
*   **Pagination**: Ensures the catalog renders in chunks (e.g., 24 cards) rather than overwhelming the DOM.
*   **Search/Filtering**: Validates that the grid updates when search terms or category chips are clicked.
*   **Console Tripwire**: A `watchConsole` helper fails the test if any unexpected errors (excluding network 404s for avatars) appear in the browser console.

**Sources:** [ tests/web/market.e2e.ts:52-124 ]()

---

## Windows Command Line Escaping

A critical component for Layer 4 stability is the `cmd.exe` argument escaping logic. Since `dsh-market` often forwards commands to the `dsh` CLI, it must handle tokens that contain spaces or shell metacharacters.

### Escaping Logic Association

| Code Entity | Responsibility |
| :--- | :--- |
| `quoteCmdArg` | Wraps arguments in double quotes and doubles existing quotes if metacharacters (`&`, `\|`, `^`, etc.) are detected. |
| `cmdCommandLine` | Joins an array of arguments into a single string suitable for `cmd.exe /c`. |

```mermaid
graph LR
    subgraph "dsh-cli.ts"
    IN["Array of Args"] --> Q["quoteCmdArg()"]
    Q --> J["cmdCommandLine()"]
    J --> OUT["Escaped String"]
    end
    
    subgraph "Usage in tests/dsh-cli.spec.ts"
    T1["'pnpm'"] --> Q
    T2["'C:\\Program Files\\...'"] --> Q
    T3["'say \"hi\"'"] --> Q
    end
```
**Sources:** [ src/dsh-cli.ts:1-27 ](), [ tests/dsh-cli.spec.ts:4-27 ]()

---

## Release Workflow

The `release.yml` workflow automates the publication of the package to npm and the creation of GitHub Releases.

### Safety Gates
*   **Preflight**: Runs `node scripts/preflight.mjs` to ensure the build artifacts are valid.
*   **Version Check**: Verifies that the git tag matches the `version` field in `package.json` to prevent accidental mismatched releases.
*   **Trusted Publishing**: Uses OIDC (`id-token: write`) for secure, passwordless npm deployment.

**Sources:** [ .github/workflows/release.yml:1-45 ]()

---

# Page: Build & Project Tooling

# Build & Project Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cordis.patch.yml](cordis.patch.yml)
- [data/registry-snapshot.json](data/registry-snapshot.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/normalize-client-banner.mjs](scripts/normalize-client-banner.mjs)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [src/client/globals.d.ts](src/client/globals.d.ts)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `dsh-market` project utilizes a specialized build pipeline to satisfy the requirements of the DeepSeek Harness (DSH) ecosystem. This includes a dual-target compilation strategy (Node.js host and Browser client), post-processing to ensure deterministic artifact generation, and rigorous registry validation.

## Build Pipeline Overview

The project is split into two primary build targets defined in `package.json`:
1.  **Host (Server):** Compiled via `tsc` for the Node.js runtime.
2.  **Client (Browser):** Bundled via `tsdown` into a DSH-compatible module loader format.

### Build Orchestration

The build process is managed via npm scripts that coordinate compilation, bundling, and normalization.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `build` | `tsc -p tsconfig.json && npm run build:client` | Full project build. [package.json:25-25]() |
| `build:client` | `tsdown && node scripts/normalize-client-banner.mjs` | Client bundling and header normalization. [package.json:26-26]() |
| `typecheck` | `tsc -p tsconfig.json --noEmit ...` | Validates types across host, client, and tests. [package.json:24-24]() |
| `prepack` | `npm run build && node scripts/preflight.mjs` | Ensures artifacts are ready for npm publishing. [package.json:30-30]() |

**Sources:** [package.json:23-35](), [tsconfig.json:1-29]()

---

## Client Bundling (tsdown)

The client bundle (`client/client.js`) is generated using `tsdown`. It must adhere to the DSH `__ModuleLoader__` contract, which requires the file to be wrapped in a closure factory.

### DSH Module Loader Integration
The `tsdown.config.ts` file configures the `outputOptions` to wrap the bundle in the required DSH loader syntax:
*   **Banner:** `window.__ModuleLoader__.load({ id: "dshmarket", factory: (require) => {` [tsdown.config.ts:103-103]()
*   **Footer:** `return module.exports; } });` [tsdown.config.ts:104-104]()

### CSS Modules & Inlining
The project uses a custom `dsh-css-modules-inline` plugin within `tsdown` to handle `.module.css` files:
1.  **Transformation:** Uses `lightningcss` to compile CSS modules into hashed class maps. [tsdown.config.ts:74-83]()
2.  **Inlining:** The resulting CSS text is embedded directly into the JavaScript bundle. [tsdown.config.ts:88-88]()
3.  **Injection:** At runtime, the bundle creates a `<style data-plugin="dshmarket">` tag in the document head. [tsdown.config.ts:90-96]()

### External Dependencies
To minimize bundle size and ensure compatibility, DSH platform primitives are treated as externals and resolved via the DSH loader's `require` at runtime:
*   `react`
*   `react/jsx-runtime`
*   `@deepseek-ai/dsh-client-ui-primitives`

**Sources:** [tsdown.config.ts:14-107](), [src/client/globals.d.ts:3-6]()

---

## Post-Processing (normalize-client-banner.mjs)

Because the `client/client.js` file is a committed and published artifact, it must be byte-identical regardless of the build environment. The `normalize-client-banner.mjs` script performs two critical tasks:

1.  **Header Flattening:** `tsdown` (via Rolldown) may pretty-print the banner into multiple lines. This script collapses the first three lines into a single line to satisfy DSH loader sniffing while maintaining sourcemap line alignment by leaving blank lines. [scripts/normalize-client-banner.mjs:28-44]()
2.  **Path Anonymization:** `tsdown` sometimes includes absolute filesystem paths in CSS virtual chunk IDs (e.g., `/Users/dev/dsh-market/...`). The script rewrites these to stable, repo-relative paths (`dsh-css:src/client/...`) to prevent CI diff churn and path leaking. [scripts/normalize-client-banner.mjs:46-63]()

**Sources:** [scripts/normalize-client-banner.mjs:1-66]()

---

## Registry Tooling

The plugin market relies on a curated registry. Tooling is provided to ingest and validate this data.

### Snapshot Ingestion
The `snapshot` script fetches the latest plugin catalog from the official source and saves it to `data/registry-snapshot.json`. This serves as a local fallback if the remote registry is unreachable.
*   **Command:** `curl -sf https://awesome-dsh-plugin.com/plugins.json -o data/registry-snapshot.json` [package.json:33-33]()

### Registry Validation (validate-registry.mjs)
The `validate-registry.mjs` script acts as a gatekeeper for the `registry-snapshot.json` data. It performs offline validation of 12 critical error types (`E1` through `E12`):

| Error Code | Validation Rule |
| :--- | :--- |
| **E2** | Description must contain both "en" and "zh" keys. [scripts/validate-registry.mjs:84-91]() |
| **E5** | URL must be a valid GitHub repository or tree subpath. [scripts/validate-registry.mjs:105-111]() |
| **E10** | The `install` command must match the entry's NPM or GitHub identity. [scripts/validate-registry.mjs:137-151]() |
| **E11** | No duplicate install identities (prevents ambiguous entries). [scripts/validate-registry.mjs:172-172]() |
| **E12** | Screenshots must be hosted on approved GitHub domains to prevent tracking pixels. [scripts/validate-registry.mjs:153-170]() |

**Sources:** [scripts/validate-registry.mjs:1-173](), [data/registry-snapshot.json:1-191]()

---

## Build Data Flow

The following diagram illustrates how source files are transformed into the final DSH-compatible distribution.

### Build Artifact Generation
```mermaid
graph TD
    subgraph "Source Space"
        SRC_HOST["src/index.ts (Host)"]
        SRC_CLIENT["src/client/index.ts (Client)"]
        SRC_CSS["src/client/*.module.css"]
        REG_DATA["data/registry-snapshot.json"]
    end

    subgraph "Tooling Space"
        TSC["tsc (Host Compiler)"]
        TSDOWN["tsdown (Client Bundler)"]
        NORM["normalize-client-banner.mjs"]
        VALID["validate-registry.mjs"]
    end

    subgraph "Code Entity Space (Artifacts)"
        LIB_INDEX["lib/index.js (CommonJS)"]
        CLIENT_BUNDLE["client/client.js (DSH Module)"]
        PATCH_YML["cordis.patch.yml"]
    end

    SRC_HOST --> TSC
    TSC --> LIB_INDEX
    
    SRC_CLIENT --> TSDOWN
    SRC_CSS --> TSDOWN
    TSDOWN --> CLIENT_BUNDLE
    CLIENT_BUNDLE --> NORM
    
    REG_DATA --> VALID
    
    subgraph "DSH Integration"
        PATCH_YML -- "Defines ID: dsh-market" --> DSH_CORE["DSH Layer Stack"]
        CLIENT_BUNDLE -- "window.__ModuleLoader__.load" --> DSH_LOADER["DSH Browser Runtime"]
    end
```
**Sources:** [package.json:23-35](), [tsdown.config.ts:36-43](), [cordis.patch.yml:1-4]()

### Registry Validation Logic
This diagram associates registry validation rules with the code entities that enforce them.

```mermaid
graph LR
    subgraph "Natural Language Rules"
        R1["Bilingual Support"]
        R2["Security Image Hosting"]
        R3["Install Identity"]
    end

    subgraph "Code Entity Space (validate-registry.mjs)"
        E2["fail(errors, p, 'E2', ...)"]
        E12["SHOT_HOSTS = new Set([...])"]
        E10["INSTALL_RE = /^dsh plugin .../"]
        E11["identSeen = new Map()"]
    end

    R1 --> E2
    R2 --> E12
    R3 --> E10
    R3 --> E11
```
**Sources:** [scripts/validate-registry.mjs:32-173]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [client/client.js](client/client.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/backup.ts](src/backup.ts)
- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/client/market-data.ts](src/client/market-data.ts)
- [src/hot.ts](src/hot.ts)
- [src/install.ts](src/install.ts)
- [src/order.ts](src/order.ts)
- [src/patch.ts](src/patch.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/profile.ts](src/profile.ts)
- [src/routes.ts](src/routes.ts)
- [src/verify.ts](src/verify.ts)
- [tests/backup.spec.ts](tests/backup.spec.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/market-data.spec.ts](tests/market-data.spec.ts)
- [tests/patch.spec.ts](tests/patch.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



This glossary defines technical terms, domain-specific concepts, and architectural components used within the `dsh-market` codebase.

## Core Domain Concepts

### Profile
A directory containing a specific DeepSeek Harness (DSH) configuration, including a `package.json` manifest, a `pnpm-lock.yaml` file, and a `node_modules` tree. The market operates within the context of an "active profile".
*   **Implementation:** Resolved via `profileDir` in [src/profile.ts:16-20](). It defaults to `$DSH_HOME/profiles/<name>` or `~/.dsh/profiles/<name>`.
*   **Code Pointers:** `src/profile.ts` handles all filesystem interactions with the profile.

### Bundle
A DSH-specific plugin packaging format. A package is considered a bundle if its `package.json` contains a `dsh.bundle` property [src/profile.ts:131-139](). Bundles typically include a `cordis.patch.yml` file which describes how the plugin is wired into the DSH runtime.
*   **Official Bundles:** The market hides internal DSH bundles (e.g., `@deepseek-ai/dsh-base`) from the user-facing list using the `INBOX_BUNDLES` set [src/profile.ts:29-33]().

### Hot-Mounting
 The process of activating a plugin in the current running DSH process without requiring a full restart.
*   **Mechanism:** It creates ephemeral YAML files in the `.dsh-market/` directory and uses a specialized `MarketHotTree` (extending the Cordis `Include` class) to inject the plugin into the live composition [src/hot.ts:78-86]().
*   **Limitations:** Only "simple" patches (containing only `id` and `name` inserts) can be hot-mounted [src/hot.ts:110-139](). Patches with complex logic or config blocks fall back to **Restart Activation**.

### User Patch Layer (`cordis.patch.yml`)
A file located at the root of the profile directory used to persist plugin toggles and configuration overrides.
*   **Role:** The market writes to this file to enable or disable plugins permanently [src/patch.ts:115-128]().
*   **Protection:** Certain core modules are "protected" and cannot be disabled via the UI to prevent bricking the profile [src/patch.ts:27-31]().

---

## Technical Abbreviations & Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **HMR** | Hot Module Replacement. In DSH, this refers to the ability of the loader to re-compose the plugin tree when `cordis.patch.yml` changes without a process restart. | [src/routes.ts:147-149]() |
| **NDJSON** | Newline Delimited JSON. Used by the `pnpm` progress reporter to stream installation events to the host, which are then proxied to the client. | [src/dsh-cli.ts:145-160]() |
| **SSRF** | Server-Side Request Forgery. The backup system implements hardening against this when interacting with WebDAV servers. | [src/backup.ts:210-230]() |
| **Boot ID** | A unique string generated at host startup. The client uses this to detect if the host has restarted. | [src/dsh-cli.ts:40-41]() |

---

## Architecture & Data Flow

### Host-Client Bridge
The system is split into a **Host** (Node.js/Cordis plugin) and a **Client** (React/Browser). They communicate via a REST API.

#### Diagram: Natural Language to Code Entity Mapping (API & Orchestration)

Title: "HTTP API to Service Mapping"
```mermaid
graph TD
    subgraph "Browser (Client Space)"
        UI["MarketSection.tsx"]
        Poll["Polling Loop (/status)"]
    end

    subgraph "Host (Server Space)"
        R["src/routes.ts"]
        subgraph "Services"
            CLI["src/dsh-cli.ts (pnpm execution)"]
            HOT["src/hot.ts (Hot Mounting)"]
            PROF["src/profile.ts (FS Operations)"]
            VER["src/verify.ts (Activation State)"]
        end
    end

    UI -- "POST /dsh-market/install" --> R
    Poll -- "GET /dsh-market/status" --> R
    
    R -- "calls runDshPlugin()" --> CLI
    R -- "calls hotMount()" --> HOT
    R -- "calls readInstalled()" --> PROF
    R -- "calls verifyActivation()" --> VER
```
**Sources:** [src/routes.ts:135-155](), [src/hot.ts:29-37](), [src/dsh-cli.ts:92-100]()

---

## Plugin Lifecycle States

The `ActivationState` determines how a plugin is displayed and what actions are available.

| State | Meaning | Code Logic |
| :--- | :--- | :--- |
| `live` | Running in the current process (via Hot-Mount or standard boot). | [src/verify.ts:161-170]() |
| `restart` | Installed in `node_modules` and added to `dsh.profile.bundles`, but not currently running. | [src/verify.ts:186-192]() |
| `inert` | Installed in `node_modules` but not registered as a DSH bundle (e.g., a library or client-only shim). | [src/verify.ts:200-205]() |
| `broken` | Listed as a bundle but missing a DSH manifest or its entry file (e.g., `index.js`) is missing. | [src/verify.ts:172-180]() |
| `disabled` | Explicitly turned off by the user in `cordis.patch.yml` or the market's internal state. | [src/verify.ts:145-152]() |

#### Diagram: Installation Data Flow

Title: "Installation Logic & Validation Flow"
```mermaid
graph TD
    subgraph "Command Execution"
        A["withHoistRecovery()"] --> B["runDshPlugin('pnpm add')"]
    end

    subgraph "Post-Install Validation"
        B --> C["retargetCollections()"]
        C --> D["validateAddedPlugins()"]
        D --> E{"Checks"}
        E -- "Missing lib/?" --> F["removeBroken()"]
        E -- "ID Conflict?" --> G["removeBroken()"]
        E -- "Valid?" --> H["hotMount() / scheduleRestart()"]
    end

    subgraph "Persistence"
        H --> I["restoreManifestDeps() (on failure)"]
        H --> J["writeMarketState()"]
    end
```
**Sources:** [src/install.ts:48-86](), [src/install.ts:108-138](), [src/profile.ts:78-94]()

---

## Key Files & Functions Reference

### Registry & Discovery
*   `RegistryPlugin`: Interface defining the shape of a plugin in the catalog [src/client/market-data.ts:13-32]().
*   `loadRegistry()`: Fetches the curated plugin list from the remote URL or local snapshot [src/registry.ts:14-16]().

### Process & Package Management
*   `runDshPlugin()`: The primary wrapper for spawning `pnpm` commands within the DSH environment [src/dsh-cli.ts:92-100]().
*   `withHoistRecovery()`: A wrapper that catches common `pnpm` errors (like major version drift or release age violations) and attempts automatic repair [src/install.ts:48-98]().
*   `scheduleRestart()`: Triggers a host process restart by spawning a detached helper process [src/restart.ts:35-40]().

### State & Configuration
*   `MarketState`: Durable state stored in `.dsh-market/state.json`, tracking user-disabled plugins and custom groups [src/hot.ts:163-170]().
*   `MarketConfig`: Configuration for the host plugin, including the `allowRestart` safety toggle [src/routes.ts:68-75]().

### Diagnostics
*   `analyzeProfile()`: Performs static analysis of the profile to detect version mismatches, duplicate loader IDs, and orphan patches [src/check.ts:27-30]().
*   `conflictingEntryIds()`: Checks if a new plugin's IDs clash with already installed bundles [src/profile.ts:170-185]().