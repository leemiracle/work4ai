<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.i18n.yaml](README.i18n.yaml)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/community-qq-group.jpg](assets/community-qq-group.jpg)
- [assets/community-wechat-group.png](assets/community-wechat-group.png)
- [docs/architecture.md](docs/architecture.md)
- [dsh-community-fabric/README.i18n.yaml](dsh-community-fabric/README.i18n.yaml)
- [dsh-community-fabric/README.md](dsh-community-fabric/README.md)
- [dsh-community-fabric/README.zh.md](dsh-community-fabric/README.zh.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml](dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml)
- [dsh-community-fabric/docs/architecture/compatibility-layer.md](dsh-community-fabric/docs/architecture/compatibility-layer.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.zh.md](dsh-community-fabric/docs/architecture/compatibility-layer.zh.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml](dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md)
- [dsh-community-fabric/scripts/verify-docs.mjs](dsh-community-fabric/scripts/verify-docs.mjs)
- [dsh-community-market/src/api-types.ts](dsh-community-market/src/api-types.ts)
- [dsh-community-market/src/client/MarketOverlay.tsx](dsh-community-market/src/client/MarketOverlay.tsx)
- [dsh-community-market/src/client/MarketSettingsTab.tsx](dsh-community-market/src/client/MarketSettingsTab.tsx)
- [dsh-community-market/src/client/locales.ts](dsh-community-market/src/client/locales.ts)
- [dsh-community-market/src/client/styles.ts](dsh-community-market/src/client/styles.ts)
- [dsh-community-market/tests/browser-plugin.spec.ts](dsh-community-market/tests/browser-plugin.spec.ts)
- [dsh-community-market/tests/client-api.spec.ts](dsh-community-market/tests/client-api.spec.ts)
- [dsh-community-market/tests/client-overlay.spec.tsx](dsh-community-market/tests/client-overlay.spec.tsx)
- [dsh-community-market/tests/market-settings-tab.spec.tsx](dsh-community-market/tests/market-settings-tab.spec.tsx)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/client/AdvancedFrame.tsx](dsh-plugin-desktop/src/client/AdvancedFrame.tsx)
- [dsh-plugin-desktop/src/client/extended-styles.ts](dsh-plugin-desktop/src/client/extended-styles.ts)
- [dsh-plugin-desktop/src/client/index.ts](dsh-plugin-desktop/src/client/index.ts)
- [dsh-plugin-desktop/src/client/styles.ts](dsh-plugin-desktop/src/client/styles.ts)
- [dsh-plugin-desktop/src/electron-runtime.ts](dsh-plugin-desktop/src/electron-runtime.ts)
- [dsh-plugin-desktop/src/electron-shell-generation.ts](dsh-plugin-desktop/src/electron-shell-generation.ts)
- [dsh-plugin-desktop/src/index.ts](dsh-plugin-desktop/src/index.ts)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/module-resolution.ts](dsh-plugin-desktop/src/module-resolution.ts)
- [dsh-plugin-desktop/src/packaged-runtime-path.ts](dsh-plugin-desktop/src/packaged-runtime-path.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/src/runtime.ts](dsh-plugin-desktop/src/runtime.ts)
- [dsh-plugin-desktop/tests/client-environment.spec.ts](dsh-plugin-desktop/tests/client-environment.spec.ts)
- [dsh-plugin-desktop/tests/desktop-cli.spec.ts](dsh-plugin-desktop/tests/desktop-cli.spec.ts)
- [dsh-plugin-desktop/tests/electron-runtime.spec.ts](dsh-plugin-desktop/tests/electron-runtime.spec.ts)
- [dsh-plugin-desktop/tests/module-resolution.spec.ts](dsh-plugin-desktop/tests/module-resolution.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/plugin.spec.ts](dsh-plugin-desktop/tests/plugin.spec.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)
- [package.json](package.json)
- [upstream.json](upstream.json)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific abbreviations used within the DSH Desktop codebase. It serves as a reference for onboarding engineers to map natural language concepts to specific code entities and implementation details.

## Core Architectural Concepts

### Generation
A **Generation** represents a single lifecycle instance of the DSH Host and its associated native resources (windows, tray, listeners).
*   **Implementation**: Managed by `ElectronShellGeneration` [dsh-plugin-desktop/src/electron-shell-generation.ts]().
*   **Data Flow**: When a profile is switched or the app restarts, the current generation is disposed of via a `release()` call, and a new one is instantiated [docs/architecture.md:31-33]().
*   **Invariants**: Service references and subprocess handles cannot be cached across generations [docs/architecture.md:31-33]().

### Host-Client Model
DSH Desktop follows a decoupled model where the "Host" provides services and the "Client" provides the UI.
*   **Host**: The Cordis-based root process managing agents, models, and desktop services like `desktopProfiles` [docs/architecture.md:35-36]().
*   **Client**: The sandboxed React-based Web UI that communicates with the Host via a loopback carrier [docs/architecture.md:37-37]().

### Loopback Carrier
A security-constrained HTTP and WebSocket bridge that exposes the Host's capabilities to the sandboxed Electron renderer.
*   **Security**: Restricted to `127.0.0.1` to prevent external access [docs/architecture.md:5-6]().
*   **Implementation**: Handled by the `webserver` export in the desktop plugin [dsh-plugin-desktop/package.json:34-37]().

### Presentation Modes
The desktop shell supports three distinct visual and functional modes for the renderer:
| Mode | Description | Code Reference |
| :--- | :--- | :--- |
| **Compatibility** | Runs the upstream UI with a minimal 36px desktop frame. | `compatibility` [dsh-plugin-desktop/src/electron-runtime.ts:67-67]() |
| **Extended** | Replaces the official root layout with a desktop-owned sidebar and frame. | `extended` [dsh-plugin-desktop/src/electron-runtime.ts:67-67]() |
| **Advanced** | A high-density mode with compact caption geometry. | `advanced` [dsh-plugin-desktop/src/electron-runtime.ts:68-68]() |

---

## Code Entity Mapping: Startup & Recovery

The following diagram bridges the natural language startup phases to the specific classes and controllers responsible for them.

**Startup and Recovery Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Startup Entry"]
        B["Recovery Logic"]
        C["Profile Selection"]
        D["Health Check"]
    end

    subgraph "Code Entity Space"
        A1["main.ts / boot()"]
        B1["DesktopStartupRecoveryController"]
        C1["prepareDesktopProfile()"]
        D1["DesktopRendererHealthGate"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> C1
    C1 --> D1
    D1 -- "Failure" --> B1
    B1 --> A1
```
**Sources**: [dsh-plugin-desktop/src/main.ts:1-82](), [dsh-plugin-desktop/src/renderer-health.ts:36-40](), [dsh-plugin-desktop/src/profile.ts:86-88]().

---

## Domain Terms & Abbreviations

### ASAR (Electron Archive)
The read-only archive format used to package the application.
*   **Unpacked Policy**: Files requiring physical execution (like `pnpm` or `node-pty`) are excluded from the ASAR via `asarUnpack` and placed in `app.asar.unpacked` [dsh-plugin-desktop/tests/package.spec.ts:32-32]().
*   **Path Translation**: Handled by `packagedDependencyPath` to resolve real filesystem paths from within the ASAR [dsh-plugin-desktop/src/packaged-runtime-path.ts]().

### Cordis
The underlying plugin framework used by both upstream DeepSeek Harness and DSH Desktop.
*   **Role**: Manages service injection, lifecycle events, and plugin composition [README.md:146-147]().

### DSH CLI
A specialized bootstrap utility used to run commands within the context of a specific profile.
*   **Implementation**: `lib/bin.js` (aliased as `dsh-desktop`) [dsh-plugin-desktop/package.json:17-20]().
*   **Function**: Handles `ELECTRON_RUN_AS_NODE` sanitization and injects profile-specific environment variables [dsh-plugin-desktop/src/main.ts:111-112]().

### Last-Known-Good (LKG)
A mechanism that records a profile's state only after the renderer successfully boots and passes health checks.
*   **Logic**: If a startup fails, the system can offer to roll back to the LKG state [dsh-plugin-desktop/src/main.ts:29-30]().
*   **Storage**: Managed by `DesktopProfileCheckpoint` [dsh-plugin-desktop/src/main.ts:89-89]().

### Profile Layering
The process of composing a runtime environment by merging different configuration sources.
1.  **Base Bundles**: Upstream DSH core.
2.  **Desktop Layer**: Native shell and services.
3.  **Third-Party**: Community plugins.
4.  **User Patches**: Local overrides defined in `profile.patch.yml`.
*   **Source**: `prepareDesktopProfile` [dsh-plugin-desktop/src/profile.ts:86-88]().

---

## Code Entity Mapping: Plugin Marketplace

This diagram maps the Community Market UI concepts to the host-side services and data structures.

**Marketplace Data Flow**
```mermaid
graph LR
    subgraph "Renderer (UI)"
        UI["MarketSettingsTab.tsx"]
        Overlay["MarketOverlay.tsx"]
    end

    subgraph "Host (Logic)"
        Catalog["CatalogService"]
        Receipt["MarketInstallReceipt"]
        Store["SourceStore"]
    end

    UI -- "fetch catalog" --> Catalog
    UI -- "request install" --> Receipt
    Overlay -- "read sources" --> Store
```
**Sources**: [dsh-community-market/src/client/MarketSettingsTab.tsx](), [dsh-community-market/src/api-types.ts]().

---

## Service Contracts

The desktop plugin exposes two primary services to the Cordis registry for use by other plugins.

### `desktopProfiles`
Handles profile lifecycle management.
*   **Key Methods**:
    *   `list()`: Returns all available profiles [dsh-plugin-desktop/src/main.ts:58-58]().
    *   `select(name)`: Switches the active profile and triggers a restart [dsh-plugin-desktop/src/main.ts:62-62]().
    *   `current`: Property returning the active profile metadata [dsh-plugin-desktop/src/profile-manager.ts]().

### `desktopPnpm`
Provides a managed interface to the bundled `pnpm` runtime.
*   **Key Methods**:
    *   `run(args)`: Executes a raw pnpm command [dsh-plugin-desktop/src/main.ts:20-20]().
    *   `runPlugin(plugin, args)`: Executes a command scoped to a specific plugin's directory [docs/architecture.md:54-55]().

---

## System Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ACL** | Access Control List | Windows-specific permissions runner (`windows-acl-runner`) [dsh-plugin-desktop/tsdown.config.ts](). |
| **NSIS** | Nullsoft Scriptable Install System | The Windows installer packaging format [dsh-plugin-desktop/package.json:135-135](). |
| **DMG** | Disk Image | The macOS distribution format [dsh-plugin-desktop/package.json:134-134](). |
| **WAL** | Write-Ahead Log | Used by `DesktopInstallRecoveryStore` to track plugin operations safely [dsh-plugin-desktop/src/install-recovery.ts:49-53](). |
| **IPC** | Inter-Process Communication | Electron's message passing (minimized in this architecture in favor of Loopback) [docs/architecture.md:5-6](). |

**Sources**:
*   Architecture and Core Concepts: [docs/architecture.md:1-71](), [README.md:1-152]()
*   Plugin and Service Definitions: [dsh-plugin-desktop/package.json:1-170](), [dsh-plugin-desktop/src/electron-runtime.ts:1-165]()
*   Startup and Main Entry: [dsh-plugin-desktop/src/main.ts:1-185]()
*   CI and Build Infrastructure: [.github/workflows/ci.yml:1-172](), [dsh-plugin-desktop/tsdown.config.ts]()