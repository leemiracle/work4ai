<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 6 Extension System · fetched 2026-11-19 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/extensions.md](packages/coding-agent/docs/extensions.md)
- [packages/coding-agent/examples/extensions/README.md](packages/coding-agent/examples/extensions/README.md)
- [packages/coding-agent/src/core/agent-session.ts](packages/coding-agent/src/core/agent-session.ts)
- [packages/coding-agent/src/core/extensions/index.ts](packages/coding-agent/src/core/extensions/index.ts)
- [packages/coding-agent/src/core/extensions/loader.ts](packages/coding-agent/src/core/extensions/loader.ts)
- [packages/coding-agent/src/core/extensions/runner.ts](packages/coding-agent/src/core/extensions/runner.ts)
- [packages/coding-agent/src/core/extensions/types.ts](packages/coding-agent/src/core/extensions/types.ts)
- [packages/coding-agent/src/core/sdk.ts](packages/coding-agent/src/core/sdk.ts)
- [packages/coding-agent/src/index.ts](packages/coding-agent/src/index.ts)
- [packages/coding-agent/src/modes/interactive/interactive-mode.ts](packages/coding-agent/src/modes/interactive/interactive-mode.ts)
- [packages/coding-agent/src/modes/print-mode.ts](packages/coding-agent/src/modes/print-mode.ts)
- [packages/coding-agent/src/modes/rpc/rpc-mode.ts](packages/coding-agent/src/modes/rpc/rpc-mode.ts)
- [packages/coding-agent/test/extensions-discovery.test.ts](packages/coding-agent/test/extensions-discovery.test.ts)
- [packages/coding-agent/test/extensions-runner.test.ts](packages/coding-agent/test/extensions-runner.test.ts)

</details>



## Purpose and scope

Pi extensions are TypeScript modules that can participate in agent lifecycle events, register tools and commands, and add UI behavior. This page outlines how extensions fit into the coding-agent architecture and points to the child pages for API and implementation details. Extensions run inside the Pi process with the same operating-system permissions, so only load extensions from trusted sources. [packages/coding-agent/docs/extensions.md:5-9]()

For details, see [Extension API and Lifecycle Events](#6.1), [Extension Loading, Packages, and Resource Discovery](#6.2), [Extension Examples and Patterns](#6.3), [MCP Integration (Model Context Protocol)](#6.4), and [Codemode Sandbox](#6.5).

Sources: [packages/coding-agent/docs/extensions.md:5-20]()

## Architecture Overview

Extensions connect resource discovery and module loading to a runtime associated with an `AgentSession`. The coding-agent package exports the extension loader, runtime factory, runner, and extension types as part of its public API. [packages/coding-agent/src/index.ts:53-55](), [packages/coding-agent/src/index.ts:205-221]()

### Discovery and loading

Extensions can be loaded from global and project-local locations, or supplied explicitly. The extension guide documents auto-discovery locations and configured paths; project-local extensions load only after the project is trusted. [packages/coding-agent/docs/extensions.md:9-9](), [packages/coding-agent/docs/extensions.md:123-154]()

The loader uses `jiti` to load TypeScript extension modules and provides module aliases so extensions can resolve Pi packages through the host’s copies. For the discovery, package, trust, and reload details, see [Extension Loading, Packages, and Resource Discovery](#6.2). [packages/coding-agent/src/core/extensions/loader.ts:1-3](), [packages/coding-agent/src/core/extensions/loader.ts:50-56](), [packages/coding-agent/src/core/extensions/loader.ts:91-129]()

Sources: [packages/coding-agent/docs/extensions.md:9-9](), [packages/coding-agent/docs/extensions.md:123-154](), [packages/coding-agent/src/core/extensions/loader.ts:1-3](), [packages/coding-agent/src/core/extensions/loader.ts:50-56](), [packages/coding-agent/src/core/extensions/loader.ts:91-129]()

### Extension runtime

An extension module provides a factory that receives an `ExtensionAPI`; the factory can use the API to subscribe to events and register capabilities. The `ExtensionRunner` manages extension execution, while `createExtensionRuntime()` supplies a runtime whose action methods are initially unavailable until the runtime is initialized. [packages/coding-agent/docs/extensions.md:68-112](), [packages/coding-agent/src/core/extensions/runner.ts:1-3](), [packages/coding-agent/src/core/extensions/loader.ts:160-176]()

The session abstraction imports the extension runner and related types, and the SDK returns an `extensionsResult` alongside the created session. This connects extension setup to session creation without making extensions specific to interactive mode. [packages/coding-agent/src/core/agent-session.ts:85-117](), [packages/coding-agent/src/core/sdk.ts:108-116]()

Sources: [packages/coding-agent/docs/extensions.md:68-112](), [packages/coding-agent/src/core/extensions/runner.ts:1-3](), [packages/coding-agent/src/core/extensions/loader.ts:160-176](), [packages/coding-agent/src/core/agent-session.ts:85-117](), [packages/coding-agent/src/core/sdk.ts:108-116]()

### Session binding and interaction

Extensions use context objects to interact with the host. `ExtensionUIContext` defines UI operations such as `select`, `confirm`, `input`, and `notify`; the type documentation notes that each run mode supplies its own UI implementation. [packages/coding-agent/src/core/extensions/types.ts:160-187]()

The interactive, print, and RPC modes bind extensions with mode-specific behavior. For example, print mode binds extensions with command actions and an error handler, while RPC mode implements extension UI requests over its JSON protocol. [packages/coding-agent/src/modes/print-mode.ts:83-127](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:138-166]()

Sources: [packages/coding-agent/src/core/extensions/types.ts:160-187](), [packages/coding-agent/src/modes/print-mode.ts:83-127](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:138-166]()

### Natural-language concepts mapped to code entities

Diagram: Extension terms and their code entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "extension module" --> "register a tool"
        "session lifecycle" --> "handle an event"
        "ask the user" --> "request UI interaction"
    end

    subgraph "Code Entity Space"
        "extension module" --> "ExtensionFactory"
        "register a tool" --> "ExtensionAPI"
        "handle an event" --> "ExtensionRunner"
        "request UI interaction" --> "ExtensionUIContext"
        "session lifecycle" --> "AgentSession"
    end

    "ExtensionFactory" --> "ExtensionAPI"
    "ExtensionAPI" --> "ExtensionRunner"
    "ExtensionRunner" --> "AgentSession"
    "ExtensionRunner" --> "ExtensionUIContext"
```

Sources: [packages/coding-agent/src/core/extensions/types.ts:160-187](), [packages/coding-agent/src/core/extensions/runner.ts:28-64](), [packages/coding-agent/src/core/agent-session.ts:85-117]()

Diagram: Resource loading and session integration

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "find extension resources" --> "load extension modules"
        "connect extensions to a session" --> "bind extension runtime"
        "provide external tools" --> "register MCP server"
    end

    subgraph "Code Entity Space"
        "find extension resources" --> "DefaultResourceLoader"
        "load extension modules" --> "discoverAndLoadExtensions"
        "bind extension runtime" --> "AgentSession"
        "register MCP server" --> "McpServerRegistry"
        "load extension modules" --> "createExtensionRuntime"
    end

    "DefaultResourceLoader" --> "discoverAndLoadExtensions"
    "discoverAndLoadExtensions" --> "createExtensionRuntime"
    "createExtensionRuntime" --> "AgentSession"
    "McpServerRegistry" --> "ExtensionAPI"
```

Sources: [packages/coding-agent/src/index.ts:205-221](), [packages/coding-agent/src/core/agent-session.ts:85-117](), [packages/coding-agent/src/core/extensions/loader.ts:160-176](), [packages/coding-agent/src/core/extensions/loader.ts:19-21]()

## Extension API and Lifecycle Events

The `ExtensionAPI` is the extension-facing integration point. The documented API supports lifecycle subscriptions, custom tools, commands, user interaction, and session persistence. Extension context types provide the associated context and UI interfaces. [packages/coding-agent/docs/extensions.md:11-20](), [packages/coding-agent/src/core/extensions/types.ts:160-187]()

For the complete API, event catalog, and context objects, see [Extension API and Lifecycle Events](#6.1). [packages/coding-agent/src/index.ts:53-55](), [packages/coding-agent/src/index.ts:95-116]()

Sources: [packages/coding-agent/docs/extensions.md:11-20](), [packages/coding-agent/src/core/extensions/types.ts:160-187](), [packages/coding-agent/src/index.ts:53-55](), [packages/coding-agent/src/index.ts:95-116]()

## Extension Loading, Packages, and Resource Discovery

Discovery covers global, project-local, and configured resources; loading uses `jiti` for extension modules. Project-local extensions require project trust, and auto-discovered extensions can be reloaded with `/reload`. [packages/coding-agent/docs/extensions.md:9-9](), [packages/coding-agent/docs/extensions.md:123-154]()

For package sources, resource-loader behavior, trust handling, and reload mechanics, see [Extension Loading, Packages, and Resource Discovery](#6.2). [packages/coding-agent/src/core/extensions/loader.ts:1-3]()

Sources: [packages/coding-agent/docs/extensions.md:9-9](), [packages/coding-agent/docs/extensions.md:123-154](), [packages/coding-agent/src/core/extensions/loader.ts:1-3]()

### Extension loading lifecycle

Diagram: From extension resource to session event handler

```mermaid
sequenceDiagram
    participant "ResourceLoader"
    participant "ExtensionLoader"
    participant "ExtensionFactory"
    participant "ExtensionRunner"
    participant "AgentSession"

    "ResourceLoader"->>"ExtensionLoader": "provide discovered extension"
    "ExtensionLoader"->>"ExtensionFactory": "load module"
    "ExtensionFactory"->>"ExtensionRunner": "register API handlers"
    "AgentSession"->>"ExtensionRunner": "emit lifecycle event"
    "ExtensionRunner"->>"ExtensionFactory": "invoke handler"
```

Sources: [packages/coding-agent/src/core/extensions/loader.ts:1-3](), [packages/coding-agent/src/core/extensions/loader.ts:160-176](), [packages/coding-agent/src/core/extensions/runner.ts:1-3](), [packages/coding-agent/src/core/agent-session.ts:85-117]()

## Extension Examples and Patterns

The examples cover lifecycle and safety hooks, custom tools, commands and UI, Git integration, prompt and compaction customization, and resource discovery. [packages/coding-agent/examples/extensions/README.md:15-27](), [packages/coding-agent/examples/extensions/README.md:30-62](), [packages/coding-agent/examples/extensions/README.md:83-109]()

For the example catalog and patterns, see [Extension Examples and Patterns](#6.3). [packages/coding-agent/examples/extensions/README.md:15-27]()

Sources: [packages/coding-agent/examples/extensions/README.md:15-27](), [packages/coding-agent/examples/extensions/README.md:30-62](), [packages/coding-agent/examples/extensions/README.md:83-109]()

## MCP Integration (Model Context Protocol)

The extension loader imports `mcpNamespace` from `@earendil-works/pi-mcp`, and extension types include MCP server configuration and registry types. These are the extension system’s visible integration points for MCP. [packages/coding-agent/src/core/extensions/loader.ts:10-20](), [packages/coding-agent/src/core/extensions/types.ts:64-69]()

For the client library, built-in extension, transports, OAuth, tool namespacing, and CLI, see [MCP Integration (Model Context Protocol)](#6.4). [packages/coding-agent/docs/extensions.md:19-20]()

Sources: [packages/coding-agent/src/core/extensions/loader.ts:10-20](), [packages/coding-agent/src/core/extensions/types.ts:64-69](), [packages/coding-agent/docs/extensions.md:19-20]()

## Codemode Sandbox

Codemode is a built-in extension topic within the extension system. Its sandbox implementation and execution model are covered in the child page rather than here.

For details, see [Codemode Sandbox](#6.5).

Sources: [packages/coding-agent/src/core/extensions/types.ts:88-104]()

---

