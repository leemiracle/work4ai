<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Plugin SDK and Protocol · fetched 2026-11-19 -->

# Plugin SDK and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts)
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/examples/devtools-sample-plugin/README.md](apps/stage-tamagotchi/src/main/services/airi/plugins/examples/devtools-sample-plugin/README.md)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/examples/devtools-sample-plugin/devtools-sample-plugin.mjs](apps/stage-tamagotchi/src/main/services/airi/plugins/examples/devtools-sample-plugin/devtools-sample-plugin.mjs)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts](apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts)
- [apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts](apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts)
- [apps/stage-tamagotchi/src/shared/eventa/plugin/tools.ts](apps/stage-tamagotchi/src/shared/eventa/plugin/tools.ts)
- [integrations/vscode/vscode-airi/package.json](integrations/vscode/vscode-airi/package.json)
- [packages/plugin-protocol/package.json](packages/plugin-protocol/package.json)
- [packages/plugin-sdk-tamagotchi/src/index.test.ts](packages/plugin-sdk-tamagotchi/src/index.test.ts)
- [packages/plugin-sdk-tamagotchi/src/tools/index.ts](packages/plugin-sdk-tamagotchi/src/tools/index.ts)
- [packages/plugin-sdk/package.json](packages/plugin-sdk/package.json)
- [packages/plugin-sdk/src/extension/index.test.ts](packages/plugin-sdk/src/extension/index.test.ts)
- [packages/plugin-sdk/src/extension/shared.ts](packages/plugin-sdk/src/extension/shared.ts)
- [packages/plugin-sdk/src/plugin-host/core.test.ts](packages/plugin-sdk/src/plugin-host/core.test.ts)
- [packages/plugin-sdk/src/plugin-host/core.ts](packages/plugin-sdk/src/plugin-host/core.ts)
- [packages/plugin-sdk/src/plugin-host/runtimes/node/loaders/fs.ts](packages/plugin-sdk/src/plugin-host/runtimes/node/loaders/fs.ts)
- [packages/plugin-sdk/src/plugin-host/shared/index.ts](packages/plugin-sdk/src/plugin-host/shared/index.ts)
- [packages/plugin-sdk/src/plugin-host/shared/kits.ts](packages/plugin-sdk/src/plugin-host/shared/kits.ts)
- [packages/plugin-sdk/src/plugin-host/shared/types.ts](packages/plugin-sdk/src/plugin-host/shared/types.ts)
- [packages/plugin-sdk/src/plugin/apis/protocol/capabilities/index.ts](packages/plugin-sdk/src/plugin/apis/protocol/capabilities/index.ts)
- [packages/stage-pages/src/pages/devtools/plugin-host.vue](packages/stage-pages/src/pages/devtools/plugin-host.vue)
- [packages/stage-ui/src/stores/devtools/plugin-host-debug.test.ts](packages/stage-ui/src/stores/devtools/plugin-host-debug.test.ts)
- [packages/stage-ui/src/stores/devtools/plugin-host-debug.ts](packages/stage-ui/src/stores/devtools/plugin-host-debug.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page documents the internal architecture, protocol definitions, and host implementation of AIRI's plugin system. It covers the core packages `plugin-sdk`, `plugin-sdk-tamagotchi`, and `plugin-protocol`, detailing extension manifest validation, the `ExtensionHost` lifecycle, session permission scoping, kit bindings, capability orchestration, and transport adapters used across Electron, Node.js, and web runtimes.

Sources: [packages/plugin-sdk/src/plugin-host/core.ts:1-76](), [packages/plugin-sdk/src/plugin-host/core.test.ts:8-30]()

---

## Overview of Packages

AIRI's plugin ecosystem is partitioned into dedicated packages to separate protocol contracts, core host orchestration, and platform-specific desktop integrations:

| Package | Role | Key Responsibilities |
| :--- | :--- | :--- |
| `plugin-protocol` | Contract | Defines transport-agnostic event schemas, module identities, state types, and resource contracts [packages/plugin-protocol/package.json:1-39](). |
| `plugin-sdk` | Runtime | Implements manifest validation (`extension.airi.json`), `ExtensionHost`, `FileSystemLoader`, session isolation, and permission models [packages/plugin-sdk/package.json:1-55](), [packages/plugin-sdk/src/plugin-host/core.ts:79-208](), [packages/plugin-sdk/src/plugin-host/core.test.ts:8-30](). |
| `plugin-sdk-tamagotchi` | Desktop SDK | Provides high-level client kits (`gameletKit`, `toolKit`), tool registries, and IPC bridges for the Tamagotchi desktop environment [packages/plugin-sdk-tamagotchi/src/index.test.ts:166-200](). |

Sources: [packages/plugin-protocol/package.json:1-39](), [packages/plugin-sdk/package.json:1-55](), [packages/plugin-sdk/src/plugin-host/core.ts:79-208](), [packages/plugin-sdk/src/plugin-host/core.test.ts:8-30](), [packages/plugin-sdk-tamagotchi/src/index.test.ts:166-200]()

---

## Plugin Architecture and Data Flow

The extension system relies on a host-guest runtime model where `ExtensionHost` loads manifest files, validates permissions, and establishes secure execution scopes. Communication between the host and extension modules is built on top of `@moeru/eventa`, supporting both local IPC and remote WebSocket transports.

### Plugin System Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ExtensionManifest["Extension Manifest File"]
        ExtensionHostConcept["Extension Host Orchestrator"]
        ExtensionSessionConcept["Active Extension Session"]
    end

    subgraph "Code_Entity_Space"
        extensionManifestV2Schema["extensionManifestV2Schema"]
        ExtensionHostClass["ExtensionHost"]
        ExtensionSessionInterface["ExtensionSession"]
    end

    ExtensionManifest --- extensionManifestV2Schema
    ExtensionHostConcept --- ExtensionHostClass
    ExtensionSessionConcept --- ExtensionSessionInterface
```
Sources: [packages/plugin-sdk/src/plugin-host/core.ts:88-117](), [packages/plugin-sdk/src/plugin-host/core.test.ts:13-30]()

### Extension Initialization Data Flow

1. The host invokes manifest loaders via `FileSystemLoader` to scan registered plugin directories [packages/plugin-sdk/src/plugin-host/core.ts:39-48]().
2. Manifests are parsed and validated against `extensionManifestV2Schema` [packages/plugin-sdk/src/plugin-host/core.test.ts:13-30]().
3. An `ExtensionSession` is initialized with isolated subscriptions and permission scopes [packages/plugin-sdk/src/plugin-host/core.ts:88-117]().
4. The extension entrypoint's `setup(ctx)` function executes, registering runtime modules and requesting required `Kits` [packages/plugin-sdk/src/plugin-host/core.ts:58-69]().
5. Kit bindings and capabilities are negotiated through Eventa RPC channels [packages/plugin-sdk/src/plugin-host/core.ts:30-38]().

Sources: [packages/plugin-sdk/src/plugin-host/core.ts:30-117](), [packages/plugin-sdk/src/plugin-host/core.test.ts:13-30]()

---

## Plugin Host Lifecycle and Permissions

The `ExtensionHost` class manages the full lifecycle of installed packages, overseeing state transitions from discovery to disposal.

### Extension Session Management

Each active extension runs within an `ExtensionSession` structure containing session identity metadata, loaded entrypoints, module registries, subscription stores (`DisposableStore`), and a two-layered permission ceiling [packages/plugin-sdk/src/plugin-host/core.ts:88-117]().

### Two-Layered Permission Model

Permission validation is split into package-level and module-level constraints:
- **Extension Grant:** Acts as the absolute security ceiling defined by the extension manifest.
- **Module Grant:** Derived from the intersection of the extension grant and individual module requests. Any unauthorized capability or API access throws a `PermissionDeniedError` [packages/plugin-sdk/src/plugin-host/core.ts:71-83]().

### Extension Initialization Sequence

```mermaid
sequenceDiagram
    participant Host as "ExtensionHost"
    participant Loader as "FileSystemLoader"
    participant Ext as "ExtensionEntrypoint"

    Host->>Loader: "resolveEntrypointFor(manifest)"
    Loader-->>Host: "Resolved Entrypoint Path"
    Host->>Ext: "setup(ctx: ExtensionSetupContext)"
    Ext->>Host: "ctx.modules.register(...)"
    Ext->>Host: "ctx.kits.use(kitRef)"
    Host-->>Ext: "Kit Client Instance"
    Ext->>Host: "Announce Bindings & Capabilities"
    Host->>Host: "phase = 'ready'"
```
Sources: [packages/plugin-sdk/src/plugin-host/core.ts:39-69](), [packages/plugin-sdk/src/plugin-host/core.ts:88-117]()

---

## Capability and Resource Management

Plugins interact with host services and other modules using registered `Kits` and capability descriptors.

### Kit Bindings and Resource Keys

Kits represent functional subsystems (such as tool execution or gamelet embedding). Modules request kits via `ctx.kits.use(kit)`, which produces bound clients [packages/plugin-sdk-tamagotchi/src/index.test.ts:84-116](). Bindings are tracked in memory using unique resource keys derived from module and kit identifiers [packages/plugin-sdk/src/plugin-host/core.ts:30-38]().

### Capability States and Discovery

Capabilities allow modules to advertise runtime features. The protocol tracks announcement, update, and withdrawal events across the message bus via dedicated capability state definitions, enabling dynamic service discovery without hard-coded dependencies [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:9-14]().

Sources: [packages/plugin-sdk/src/plugin-host/core.ts:30-38](), [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:9-14](), [packages/plugin-sdk-tamagotchi/src/index.test.ts:84-116]()

---

## Tamagotchi-Specific Extensions and Transport Adapters

The desktop application (`stage-tamagotchi`) extends the base SDK with specialized kits (`gameletKit`, `toolKit`) and Electron IPC bindings [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:107-111]().

### Tool and Kit System Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ToolRegistryConcept["Tamagotchi Tool Registry"]
        GameletKitConcept["Gamelet Iframe Kit"]
        HostServiceConcept["Extension Host Service"]
    end

    subgraph "Code_Entity_Space"
        TamagotchiToolRegistryClass["TamagotchiToolRegistry"]
        gameletKitRef["gameletKit"]
        SetupExtensionHostFunction["setupExtensionHost"]
    end

    ToolRegistryConcept --- TamagotchiToolRegistryClass
    GameletKitConcept --- gameletKitRef
    HostServiceConcept --- SetupExtensionHostFunction
```
Sources: [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:107-111](), [packages/plugin-sdk-tamagotchi/src/index.test.ts:176-200]()

### Tamagotchi Plugin Tool Integration Flow

The main process hosts extension management APIs and exposes them to renderer windows via Eventa IPC adapters (`electronPluginList`, `electronPluginInvokeTool`, `electronPluginListXsaiTools`) [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:116-170](), [apps/stage-tamagotchi/src/shared/eventa/plugin/tools.ts:1-35]().

```mermaid
graph TD
    subgraph Renderer_Process
        RendererInvoke["electronPluginInvokeTool"]
    end

    subgraph Main_Process
        IpcHandler["defineInvokeHandler"]
        HostService["setupExtensionHost"]
        ToolRegistry["TamagotchiToolRegistry"]
    end

    RendererInvoke -- "IPC Request" --> IpcHandler
    IpcHandler -- "Execute" --> HostService
    HostService -- "Dispatch" --> ToolRegistry
```
Sources: [apps/stage-tamagotchi/src/main/services/airi/plugins/index.ts:116-170](), [apps/stage-tamagotchi/src/shared/eventa/plugin/tools.ts:1-35]()

---

## Technical Reference

### Key Interfaces and Classes

| Class / Interface | File Path | Role |
| :--- | :--- | :--- |
| `ExtensionHost` | `packages/plugin-sdk/src/plugin-host/core.ts` [packages/plugin-sdk/src/plugin-host/core.ts:1-200]() | Orchestrates extension loading, sessions, permissions, and kits. |
| `ExtensionSession` | `packages/plugin-sdk/src/plugin-host/core.ts` [packages/plugin-sdk/src/plugin-host/core.ts:88-117]() | Represents runtime state and subscriptions for a loaded extension package. |
| `usePluginHostInspectorStore` | `packages/stage-ui/src/stores/devtools/plugin-host-debug.ts` [packages/stage-ui/src/stores/devtools/plugin-host-debug.ts:27-102]() | Provides frontend inspection state management for plugin debugging in devtools. |

Sources: [packages/plugin-sdk/src/plugin-host/core.ts:1-117](), [packages/stage-ui/src/stores/devtools/plugin-host-debug.ts:27-102]()

---

