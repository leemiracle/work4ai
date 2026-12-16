<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 12 Addon System · fetched 2026-11-12 -->

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/goals.ts](apps/frontend/src/adapters/shared/goals.ts)
- [apps/frontend/src/addons/addons-runtime-context.ts](apps/frontend/src/addons/addons-runtime-context.ts)
- [apps/frontend/src/addons/type-bridge.ts](apps/frontend/src/addons/type-bridge.ts)
- [apps/tauri/src/commands/addon.rs](apps/tauri/src/commands/addon.rs)
- [apps/tauri/src/menu.rs](apps/tauri/src/menu.rs)
- [crates/ai/src/tools/goals.rs](crates/ai/src/tools/goals.rs)
- [crates/core/src/addons/service.rs](crates/core/src/addons/service.rs)
- [crates/core/src/addons/tests.rs](crates/core/src/addons/tests.rs)
- [docs/addons/addon-api-reference.md](docs/addons/addon-api-reference.md)
- [docs/addons/addon-architecture.md](docs/addons/addon-architecture.md)
- [docs/addons/index.md](docs/addons/index.md)
- [packages/addon-sdk/CHANGELOG.md](packages/addon-sdk/CHANGELOG.md)
- [packages/addon-sdk/README.md](packages/addon-sdk/README.md)
- [packages/addon-sdk/src/data-types.ts](packages/addon-sdk/src/data-types.ts)
- [packages/addon-sdk/src/goal-progress.ts](packages/addon-sdk/src/goal-progress.ts)
- [packages/addon-sdk/src/host-api.ts](packages/addon-sdk/src/host-api.ts)
- [packages/addon-sdk/src/index.ts](packages/addon-sdk/src/index.ts)
- [packages/addon-sdk/src/permissions.ts](packages/addon-sdk/src/permissions.ts)

</details>



The Addon System provides a secure, type-safe extensibility framework for third-party developers to enhance Wealthfolio with custom analytics, visualizations, and integrations. It is built on a sandboxed architecture that bridges the React-based frontend with the Rust-based core while maintaining strict user-controlled permissions.

## Architecture Overview

The system is divided into a development-time SDK and a production-time runtime. Addons are distributed as ZIP archives containing a `manifest.json` and a JavaScript bundle.

### System Entity Mapping

The following diagram bridges the high-level concepts to specific code entities across the SDK, Frontend, and Rust Core.

**Addon System Bridge**
```mermaid
graph TD
    subgraph "SDK Space (packages/addon-sdk)"
        SDK["@wealthfolio/addon-sdk"]
        Manifest["AddonManifest [manifest.ts]"]
        HAPI["HostAPI [host-api.ts]"]
    end

    subgraph "Runtime Space (apps/frontend)"
        RTC["AddonRuntimeContext [addons-runtime-context.ts]"]
        Bridge["createSDKHostAPIBridge [type-bridge.ts]"]
        Nav["dynamicNavItems [addons-runtime-context.ts]"]
    end

    subgraph "Core Space (crates/core)"
        AS["AddonService [addons/service.rs]"]
        PD["detect_addon_permissions [addons/service.rs]"]
        AM["AddonManifest [addons/models.rs]"]
    end

    SDK -- "defines" --> Manifest
    Manifest -- "parsed by" --> AM
    RTC -- "uses" --> Bridge
    Bridge -- "maps to" --> HAPI
    AS -- "runs" --> PD
```
Sources: [packages/addon-sdk/src/manifest.ts:47-56](), [apps/frontend/src/addons/addons-runtime-context.ts:167-217](), [crates/core/src/addons/service.rs:150-153]()

## Key Components

### 1. Addon SDK & Developer Tools
The SDK provides the contract between the host and the addon. It includes comprehensive TypeScript definitions for Wealthfolio's domain models (Accounts, Activities, Holdings) and the `HostAPI` interface.

*   **Host API**: Organized by domain (e.g., `AccountsAPI`, `PortfolioAPI`, `MarketDataAPI`) [packages/addon-sdk/src/host-api.ts:57-229]().
*   **Permissions**: A granular system where functions are categorized by `RiskLevel` (low, medium, high) [packages/addon-sdk/src/permissions.ts:8-12]().
*   **Lifecycle**: Addons export an `enable(ctx: AddonContext)` function to initialize and register cleanup via `ctx.onDisable` [packages/addon-sdk/src/index.ts:103-107]().

For details, see [Addon SDK & Developer Tools](#12.1).

### 2. Addon Runtime & Host Integration
The runtime manages the execution of addons within the Wealthfolio shell. It handles the dynamic registration of UI elements and enforces security boundaries.

*   **Type Bridge**: Maps internal application commands to the public SDK interfaces [apps/frontend/src/addons/type-bridge.ts:53-196]().
*   **Dynamic UI**: Allows addons to inject sidebar items via `sidebar.addItem` and register custom pages via `router.add` [apps/frontend/src/addons/addons-runtime-context.ts:169-213]().
*   **Static Analysis**: The Rust backend performs static analysis of addon code during installation to detect undeclared API usage [crates/core/src/addons/service.rs:150-250]().

For details, see [Addon Runtime & Host Integration](#12.2).

## Data Flow: Addon Interaction

The diagram below illustrates how an addon interacts with the Wealthfolio core via the `AddonContext`.

**Addon Execution Flow**
```mermaid
sequenceDiagram
    participant A as Addon (JS Bundle)
    participant RTC as AddonRuntimeContext
    participant TB as TypeBridge
    participant C as Rust Core (Tauri Commands)

    Note over A: enable(ctx) called
    A->>RTC: ctx.sidebar.addItem({ label: "My Addon" })
    RTC->>RTC: Update dynamicNavItems Map
    A->>RTC: ctx.api.portfolio.getHoldings(id)
    RTC->>TB: createSDKHostAPIBridge call
    TB->>C: invoke("get_holdings", { accountId })
    C-->>TB: Vec<Holding>
    TB-->>A: Promise<Holding[]>
```
Sources: [apps/frontend/src/addons/addons-runtime-context.ts:167-253](), [apps/frontend/src/addons/type-bridge.ts:218-221](), [apps/frontend/src/adapters/shared/goals.ts:16-23]()

## Security Model

The system operates on a "Declared + Detected" permission model:
1.  **Declared**: The developer specifies required permissions in `manifest.json` [packages/addon-sdk/src/manifest.ts:191-203]().
2.  **Detected**: The `AddonService` in the Rust core scans the JavaScript bundle for function calls matching known API patterns [crates/core/src/addons/service.rs:150-210]().
3.  **Enforcement**: The user must explicitly grant these permissions during installation or activation.

Sources: [packages/addon-sdk/src/permissions.ts:55-210](), [crates/core/src/addons/service.rs:150-250](), [crates/core/src/addons/tests.rs:120-147]()

---

