<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 5 Extensions, Plugins & Marketplace · fetched 2026-11-13 -->

# Extensions, Plugins & Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CAPABILITY_DIAGNOSTICS.md](docs/CAPABILITY_DIAGNOSTICS.md)
- [docs/CHILD_FILE_VIEW_SECURITY.md](docs/CHILD_FILE_VIEW_SECURITY.md)
- [docs/EXTENSIONS.md](docs/EXTENSIONS.md)
- [docs/EXTENSION_PROTOCOL.md](docs/EXTENSION_PROTOCOL.md)
- [docs/EXTENSION_RUNTIME_V2.md](docs/EXTENSION_RUNTIME_V2.md)
- [docs/EXTENSION_RUNTIME_V2_PERF.md](docs/EXTENSION_RUNTIME_V2_PERF.md)
- [docs/MARKET_AUTHOR_GUIDE.md](docs/MARKET_AUTHOR_GUIDE.md)
- [docs/PLUGIN_PACKAGES.md](docs/PLUGIN_PACKAGES.md)
- [docs/SKILLS.md](docs/SKILLS.md)
- [internal/assembly/boot/effect_fileview_owner_test.go](internal/assembly/boot/effect_fileview_owner_test.go)
- [internal/assembly/boot/effect_shared_project_skill_test.go](internal/assembly/boot/effect_shared_project_skill_test.go)
- [internal/assembly/boot/effect_skill_requires_mcp_test.go](internal/assembly/boot/effect_skill_requires_mcp_test.go)
- [internal/ext/extension/dispatch/answer_test.go](internal/ext/extension/dispatch/answer_test.go)
- [internal/ext/extension/protocol/dto_intercept.go](internal/ext/extension/protocol/dto_intercept.go)
- [internal/runtime/agent/child_registry.go](internal/runtime/agent/child_registry.go)
- [internal/runtime/agent/file_views_test.go](internal/runtime/agent/file_views_test.go)
- [internal/runtime/agent/mcp_identity_allowlist_test.go](internal/runtime/agent/mcp_identity_allowlist_test.go)
- [internal/runtime/usecap/local_binding_test.go](internal/runtime/usecap/local_binding_test.go)
- [internal/runtime/usecap/usecapability.go](internal/runtime/usecap/usecapability.go)
- [internal/tools/builtin/fileviews_binding.go](internal/tools/builtin/fileviews_binding.go)
- [internal/tools/builtin/fileviews_binding_test.go](internal/tools/builtin/fileviews_binding_test.go)

</details>



This wiki page provides an overview of Reasonix's extensibility stack, spanning the Model Context Protocol (MCP) plugin client (`internal/ext/plugin`), plugin package manifests and installation planners (`internal/ext/pluginpkg`, `internal/ext/installsource`), out-of-process extension runtimes and the Go SDK (`internal/ext/extension`, `sdk/go`), and theme packs/extension market integration (`internal/ext/theme`).

Reasonix enables modular capabilities through both declarative assets (skills, prompts, themes, MCP servers) and full-trust code extension sidecars communicating via strict JSON-RPC and NDJSON protocols.

---

### Extensibility Architecture Overview

The following diagram bridges the Natural Language Space (where the agent evaluates user intent) to the Code Entity Space (where transport wrappers and extension sidecars execute).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Agent & Tool Execution]"
        A["agent.RunLoop"] --> B["tool.Registry"]
    end

    subgraph "CodeEntitySpace[internal/ext/plugin]"
        B -- "Lookup" --> C["plugin.remoteTool"]
        C -- "Execute" --> D["plugin.Client"]
        D -- "call()" --> E["plugin.reconnectingTransport"]
        E -- "JSON-RPC" --> F["transport_stdio.go"]
    end
```
Sources: [internal/ext/plugin/plugin.go:1-7](), [internal/ext/plugin/plugin.go:152-163](), [internal/ext/plugin/transport_reconnect.go:39-55]()

---

## 5.1 MCP Plugin Host & Client Lifecycle

The MCP subsystem manages connections to external tools and resources through the `plugin.Host` and `plugin.Client` types [internal/ext/plugin/plugin.go:1-12](). Transports include newline-delimited JSON-RPC over `stdio`, Streamable HTTP, and legacy SSE. 

The client handles modern protocol negotiation (`internal/ext/plugin/protocol_modern.go`), automatic reconnection (`internal/ext/plugin/transport_reconnect.go`), OAuth authentication flowing through `internal/ext/plugin/oauth.go`, and disabled tool filtering.

For details, see [MCP Plugin Host & Client Lifecycle](#5.1).
Sources: [internal/ext/plugin/plugin.go:67-122](), [internal/ext/plugin/protocol_modern.go:16-42](), [internal/ext/plugin/transport_reconnect.go:39-72]()

---

## 5.2 Plugin Packages & Install Sources

Plugin packages bundle skills, prompts, themes, hooks, and MCP servers into single installable units managed under `~/.reasonix/plugins` [docs/PLUGIN_PACKAGES.md:10-41](). The package planner (`internal/ext/installsource`) evaluates manifests (`reasonix-plugin.json` or legacy equivalents) supporting Claude compatibility (`claude_compat`), local developer linking via `--link`, and dry-run preview plans [docs/PLUGIN_PACKAGES.md:54-88]().

For details, see [Plugin Packages & Install Sources](#5.2).
Sources: [docs/PLUGIN_PACKAGES.md:37-92](), [docs/SKILLS.md:10-31]()

---

## 5.3 Extension Runtime & Go SDK

Code extensions run as full-trust out-of-process sidecars communicating via the `reasonix.extension.v2` protocol over NDJSON [docs/EXTENSION_PROTOCOL.md:8-33](). The runtime core (`internal/ext/extension`) governs lifecycle staging, parallel sidecar startup budgets, 17 frozen interception hook points, replacement strategy slots, and effect ownership [docs/EXTENSION_RUNTIME_V2.md:21-45](). The `sdk/go` package offers a standard-library-only implementation for building custom sidecars [docs/EXTENSIONS.md:124-138]().

The interaction between the core execution loop and code extension sidecars is illustrated below:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Turn Dispatch]"
        A["controller.TurnSubmit"] --> B["extension.Dispatcher"]
    end

    subgraph "CodeEntitySpace[internal/ext/extension]"
        B -- "extension/intercept" --> C["extension.SidecarProcess"]
        C -- "NDJSON Pipe" --> D["sdk/go Client"]
        C -- "Effect & Recovery" --> E["RuntimeOwner / EffectScope"]
    end
```
Sources: [docs/EXTENSION_PROTOCOL.md:10-29](), [docs/EXTENSION_RUNTIME_V2.md:8-29](), [docs/EXTENSIONS.md:45-65]()

For details, see [Extension Runtime & Go SDK](#5.3).
Sources: [docs/EXTENSION_RUNTIME_V2.md:8-47](), [docs/EXTENSIONS.md:23-69]()

---

## 5.4 Theme Packs & Extension Market

Theme packs and marketplace interactions allow users to discover, validate, and install community extensions and custom styling tokens (`internal/ext/theme`) [docs/PLUGIN_PACKAGES.md:13-32](). The market client coordinates registry fetching, while crash-report workers validate package schema integrity. Desktop UI components render management screens for installed packages and theme switching [docs/PLUGIN_PACKAGES.md:174-188]().

For details, see [Theme Packs & Extension Market](#5.4).
Sources: [docs/PLUGIN_PACKAGES.md:13-32](), [docs/PLUGIN_PACKAGES.md:174-188]()

---

