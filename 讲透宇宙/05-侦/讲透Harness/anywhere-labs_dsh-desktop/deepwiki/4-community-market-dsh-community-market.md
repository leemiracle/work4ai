<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 4 Community Market (dsh-community-market) · fetched 2026-11-13 -->

# Community Market (dsh-community-market)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-community-market/README.i18n.yaml](dsh-community-market/README.i18n.yaml)
- [dsh-community-market/README.md](dsh-community-market/README.md)
- [dsh-community-market/README.zh.md](dsh-community-market/README.zh.md)
- [dsh-community-market/SECURITY.i18n.yaml](dsh-community-market/SECURITY.i18n.yaml)
- [dsh-community-market/SECURITY.md](dsh-community-market/SECURITY.md)
- [dsh-community-market/SECURITY.zh.md](dsh-community-market/SECURITY.zh.md)
- [dsh-community-market/docs/market-shell.i18n.yaml](dsh-community-market/docs/market-shell.i18n.yaml)
- [dsh-community-market/docs/market-shell.md](dsh-community-market/docs/market-shell.md)
- [dsh-community-market/docs/market-shell.zh.md](dsh-community-market/docs/market-shell.zh.md)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [yarn.lock](yarn.lock)

</details>



The **Community Market** is the built-in plugin discovery and management subsystem for DSH Desktop. It provides a sandboxed environment for users to discover community-contributed plugins and perform managed installations into the active desktop profile [dsh-community-market/README.md:5-7]().

## Purpose and Scope
The market acts as a "product shell" around existing DSH capabilities. It does not define new plugin formats or package managers; instead, it orchestrates standard npm operations through a secure, recoverable boundary [dsh-community-market/docs/market-shell.md:7-8]().

Key architectural invariants include:
*   **Read-Only Discovery**: Browsing a catalog never triggers an installation or executes remote code [dsh-community-market/README.md:40-41]().
*   **Source Isolation**: Users can save multiple sources but browse exactly one at a time. Every source is isolated behind a reviewed or standard adapter [dsh-community-market/README.md:20-22]().
*   **Managed Operations**: Installations are limited to exact, stable npm versions and are protected by a Write-Ahead Log (WAL) for startup recovery [dsh-community-market/SECURITY.md:13-19]().

## Architecture Layers

The marketplace is divided into three primary layers that bridge the sandboxed Renderer to the privileged Host environment.

### 1. Market Client (UI)
The client-side implementation provides the user interface within the Desktop's settings and sidebar. It consumes normalized data from the Host and manages the user's "browsing session" (search, filtering, and pagination).
*   **Entry Points**: Injected into `dsh-client-ui-settings` and `dsh-client-ui-sidebar` [dsh-community-market/package.json:39-49]().
*   **Key Views**: Discover, Installable, Installed, and Sources [dsh-community-market/README.md:11-17]().
*   **For details, see [Market Client UI](#4.1)**.

### 2. Market Host (Routes & Services)
The Host layer manages catalog I/O, source persistence, and the normalization of remote data. It acts as a gatekeeper, ensuring that no raw HTML, scripts, or provider-supplied commands reach the UI.
*   **Catalog Service**: Orchestrates fetching and indexing from providers like **1024Store** and **dshfind** [dsh-community-market/README.md:30-34]().
*   **Adapters**: Convert heterogeneous provider APIs into a unified internal schema [dsh-community-market/docs/market-shell.md:56-61]().
*   **For details, see [Market Host Routes & Catalog Service](#4.2)**.

### 3. Install Lifecycle & Contracts
This layer handles the "Two-Step Handshake" (Preview → Execute) for plugin modifications. It integrates with `desktopPnpm` to perform atomic workspace updates and `desktopProfiles` to ensure changes only affect the active profile.
*   **Contracts**: Strict JSON schemas (validated via `ajv`) define the boundary between Host and Client [dsh-community-market/package.json:74-75]().
*   **Recovery**: Uses a configuration-level snapshot of `package.json` and lockfiles to recover from failed plugin starts [dsh-community-market/docs/market-shell.md:128-130]().
*   **For details, see [Plugin Install Lifecycle & Contracts](#4.3)**.

## System Interaction Diagram

This diagram illustrates how the Market subsystem bridges the "Natural Language" user intent to the "Code Entity" operations.

### Market Operation Flow
```mermaid
graph TD
    subgraph "Renderer (Client Space)"
        UI["MarketSettingsTab"] -- "User Clicks Card" --> UI_Preview["previewMarketOperation"]
        UI_Preview -- "User Confirms" --> UI_Exec["executeMarketOperation"]
    end

    subgraph "Host (Privileged Space)"
        Routes["/api/community-market/*"]
        Catalog["CatalogService"]
        Adapter["SourceAdapter (e.g., 1024Store)"]
        Pnpm["desktopPnpm.installPlugin"]
        Snapshot["InstallRecoveryStore"]
    end

    UI -- "GET /api/community-market/catalog" --> Routes
    Routes --> Catalog
    Catalog --> Adapter
    
    UI_Preview -- "POST /preview" --> Routes
    Routes -- "Verify npm Registry" --> Pnpm
    
    UI_Exec -- "POST /execute" --> Routes
    Routes -- "1. Snapshot" --> Snapshot
    Routes -- "2. Atomic Add" --> Pnpm
    Pnpm -- "Update" --> Profile["active-profile/package.json"]
```
**Sources:** [dsh-community-market/docs/market-shell.md:33-44](), [dsh-community-market/README.md:18-18](), [dsh-community-market/docs/market-shell.md:117-124]()

## Data Normalization Boundary

The Market Host ensures that remote, untrusted provider data is transformed into a safe, internal representation before reaching the UI.

| Entity in Code | Role | Constraint |
| :--- | :--- | :--- |
| `CatalogSource` | Persisted user source config | HTTPS only, no credentials allowed [dsh-community-market/SECURITY.md:37-39]() |
| `CatalogProviderPage` | Raw data from remote API | Must pass AJV schema validation [dsh-community-market/package.json:74-75]() |
| `MarketInstallReceipt` | Local proof of Market ownership | Used to identify which bundles can be uninstalled [dsh-community-market/README.md:15-15]() |
| `DesktopInstallRecoveryStore` | WAL for plugin operations | Stores snapshots of `package.json`, `pnpm-lock.yaml` [dsh-community-market/docs/market-shell.md:128-130]() |

### Code Entity Mapping
```mermaid
classDiagram
    class CatalogService {
        +readMarketCatalog()
        +readMarketState()
        +mutateMarketSource()
    }
    class SourceAdapter {
        <<interface>>
        +normalize(raw)
    }
    class InstallService {
        +previewMarketOperation()
        +executeMarketOperation()
    }
    class desktopPnpm {
        +installPlugin()
        +rollback()
    }

    CatalogService --> SourceAdapter : "Uses"
    InstallService --> desktopPnpm : "Orchestrates"
    InstallService --> CatalogService : "Validates against"
```
**Sources:** [dsh-community-market/package.json:23-37](), [dsh-community-market/docs/market-shell.md:46-48](), [dsh-community-market/docs/market-shell.md:117-122]()

---

