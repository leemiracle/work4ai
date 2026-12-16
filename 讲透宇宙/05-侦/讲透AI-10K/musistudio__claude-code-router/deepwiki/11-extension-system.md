<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 11 Extension System · fetched 2026-11-19 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/extensions.md](docs/src/content/docs/en/configuration/extensions.md)
- [docs/src/content/docs/zh/configuration/extensions.md](docs/src/content/docs/zh/configuration/extensions.md)
- [packages/core/src/plugins/marketplace.ts](packages/core/src/plugins/marketplace.ts)
- [packages/core/src/plugins/service.ts](packages/core/src/plugins/service.ts)

</details>



The purpose of this page is to provide a high-level overview of the Claude Code Router (CCR) Extension System. CCR supports modular extensions that customize the runtime environment, inject local HTTP routes, handle proxy capture, and extend the core gateway protocol [docs/src/content/docs/en/configuration/extensions.md:8-16](). 

As a parent page, this document outlines the core concepts of wrapper vs. core gateway plugins, the extension loading lifecycle, the bundled marketplace, and references detailed child pages for deeper technical implementation [docs/src/content/docs/en/configuration/extensions.md:8-66]().

---

## Extension Types and Architecture

CCR divides extensions into two primary execution layers based on where they run and what capabilities they access: **Wrapper Plugins** (operating in the desktop/Electron environment to provide local routing, UI apps, and proxy interception) and **Core Gateway Plugins** (injecting directly into the core gateway runtime for upstream provider management and custom routing rules) [docs/src/content/docs/en/configuration/extensions.md:8-16]().

An extension package (`plugins[]`) can expose three independent runtime surfaces (`apps`, `gateway`, and `provider`) [docs/src/content/docs/en/configuration/extensions.md:19-28](). The `GatewayPluginService` manages their lifecycle, including manifest parsing, module resolution, `setup(ctx)` invocation, and teardown cleanup [packages/core/src/plugins/service.ts:141-156]().

Title: "CCR Extension Loading and Surface Routing Architecture"
```mermaid
graph TB
    subgraph "Configuration Space"
        AppConfig["AppConfig.plugins[]"]
    end

    subgraph "Core Service Space"
        PluginService["GatewayPluginService<br/>packages/core/src/plugins/service.ts"]
        Marketplace["getPluginMarketplace<br/>packages/core/src/plugins/marketplace.ts"]
    end

    subgraph "Execution Surfaces"
        AppSurf["App Surface<br/>surfaces.apps"]
        GatewaySurf["Gateway Surface<br/>gatewayRoutes & proxyRoutes"]
        ProviderSurf["Provider Surface<br/>coreGateway.providerPlugins"]
    end

    subgraph "Runtime Plugin Module"
        SetupFn["setup(ctx) / activate(ctx)<br/>GatewayPluginContext API"]
    end

    AppConfig --> PluginService
    Marketplace --> PluginService
    PluginService --> AppSurf
    PluginService --> GatewaySurf
    PluginService --> ProviderSurf
    PluginService --> SetupFn
```

For comprehensive details on manifest discovery, module resolution, permissions (`trusted-code`), and the `setup(ctx)` context API, see [Extension Architecture](#11.1).

**Sources:**
- [docs/src/content/docs/en/configuration/extensions.md:8-28]()
- [packages/core/src/plugins/service.ts:141-156]()

---

## Bundled Plugins and Marketplace

CCR maintains a bundled marketplace and repository of official plugins. The marketplace client (`getPluginMarketplace`) fetches manifests from remote registries (or falls back to local cache) to populate the desktop UI extension picker [packages/core/src/plugins/marketplace.ts:27-51]().

Bundled plugins—located under `packages/electron/bundled-plugins`—include specialized integrations such as `claude-design` (which injects CDP routines and asset stores for Claude Desktop) and provider account connectors for balance and quota metering [docs/src/content/docs/en/configuration/extensions.md:14-15]().

Title: "Plugin Marketplace and Bundled Module Resolution"
```mermaid
graph LR
    subgraph "Marketplace and Storage"
        FetchMarket["getPluginMarketplace()<br/>packages/core/src/plugins/marketplace.ts"]
        CacheFile["marketplaceManifestCacheFile<br/>plugins.json"]
    end

    subgraph "Bundled Packages"
        BundledDir["packages/electron/bundled-plugins"]
        ClaudeDesign["claude-design"]
        AccountConnector["new-api-account"]
    end

    subgraph "Runtime Application"
        DesktopUI["Desktop UI / Settings"]
    end

    FetchMarket --> CacheFile
    CacheFile --> DesktopUI
    BundledDir --> ClaudeDesign
    BundledDir --> AccountConnector
    ClaudeDesign --> DesktopUI
    AccountConnector --> DesktopUI
```

For detailed specifications on bundled plugins, `plugin.json` formats, plugin app URLs, and account metering, see [Bundled Plugins](#11.2).

**Sources:**
- [packages/core/src/plugins/marketplace.ts:27-51]()
- [docs/src/content/docs/en/configuration/extensions.md:14-16]()

---

## Creating Custom Extensions

Developers can author custom extensions by defining a `plugin.json` manifest and an entry point module (typically `index.cjs`) [docs/src/content/docs/en/configuration/extensions.md:101-128](). The module exports a `setup(ctx)` or `activate(ctx)` function receiving the `GatewayPluginContext` [docs/src/content/docs/en/configuration/extensions.md:37-65]().

Through `ctx`, extensions can register custom gateway routes (`registerGatewayRoute`), start isolated HTTP backends (`registerHttpBackend`), configure proxy forwarding (`registerProxyRoute`), mount browser application views (`registerApp`), open SQLite stores (`openSqliteStore`), and hook into provider account meters [docs/src/content/docs/en/configuration/extensions.md:67-88]().

For a step-by-step guide on writing, registering, and debugging custom extensions, see [Creating Custom Extensions](#11.3).

**Sources:**
- [packages/core/src/plugins/service.ts:141-179]()
- [docs/src/content/docs/en/configuration/extensions.md:37-88]()

---

## Child Pages

- [Extension Architecture](#11.1) — Detailed specifications for the plugin service, manifest discovery, module resolution, `setup(ctx)` API, and config lifecycles.
- [Bundled Plugins](#11.2) — Documentation for bundled plugins in `packages/electron/bundled-plugins`, including `claude-design`, account connectors, and plugin URL routing.
- [Creating Custom Extensions](#11.3) — Developer guide covering the module shape, registration APIs (`apps`, `gatewayRoutes`, `proxyRoutes`, `coreGateway`), and troubleshooting.

---

