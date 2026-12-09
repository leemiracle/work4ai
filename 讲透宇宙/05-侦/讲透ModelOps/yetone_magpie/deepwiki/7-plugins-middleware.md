<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 7 Plugins & Middleware · fetched 2026-11-28 -->

# Plugins & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/provider-plugins.md](docs/subsystems/provider-plugins.md)
- [internal/gateway/plugin_head_wait_test.go](internal/gateway/plugin_head_wait_test.go)
- [internal/gateway/plugin_stream_admit_test.go](internal/gateway/plugin_stream_admit_test.go)
- [internal/gateway/plugin_test.go](internal/gateway/plugin_test.go)
- [internal/plugin/host.go](internal/plugin/host.go)
- [internal/plugin/host.js](internal/plugin/host.js)
- [internal/plugin/host_flow_test.go](internal/plugin/host_flow_test.go)
- [internal/plugin/host_send_test.go](internal/plugin/host_send_test.go)
- [internal/plugin/host_test.go](internal/plugin/host_test.go)
- [internal/plugin/info_once_test.go](internal/plugin/info_once_test.go)
- [internal/plugin/plugin_test.go](internal/plugin/plugin_test.go)
- [internal/plugin/providers.go](internal/plugin/providers.go)
- [internal/plugin/store_test.go](internal/plugin/store_test.go)
- [internal/plugin/testdata/fake/index.js](internal/plugin/testdata/fake/index.js)
- [internal/provider/plugins.go](internal/provider/plugins.go)

</details>



Magpie hosts JavaScript and TypeScript plugins (targeting the OpenCode v1 plugin API) to support third-party provider subscriptions, custom authentication flows, and gateway middleware [internal/plugin/host.js:1-17](). Plugins run under **Bun** in an isolated subprocess (`host.js`) managed by the Go runtime (`host.go`), communicating via line-delimited JSON over `stdin`/`stdout` [internal/plugin/host.js:1-12](), [internal/plugin/host.go:29-37](). Additionally, Magpie incorporates a modular built-in Go plugin architecture (`plugins/*`) and extension points for gateway middleware and UI embedding [docs/subsystems/provider-plugins.md:1-21]().

This page serves as an architectural overview of the plugin and middleware subsystems. As a parent page, it introduces the core components and links to dedicated child pages for deep technical details.

Title: "Plugin Subsystem Architecture"
```mermaid
graph TD
    subgraph "GoCoreEngine"
        A["provider.PluginID"] -->|Invokes| B["plugin.Providers"]
        B -->|RPC| C["plugin.Call"]
        D["middleware.States"] -->|Runs| E["GatewayMiddleware"]
        F["pluginrt.Register"] -->|Loads| G["plugins/*"]
    end

    subgraph "SubprocessRuntime"
        C -->|stdio| H["internal/plugin/host.js"]
        H -->|Loads| I["OpenCodePlugins"]
        I -->|Fetches| J["VendorAPIs"]
    end
```
Sources: [internal/plugin/host.js:1-16](), [internal/plugin/host.go:29-41](), [internal/provider/plugins.go:39-47](), [docs/subsystems/provider-plugins.md:1-21]()

Title: "Natural Language Space to Code Entity Space: Plugin Execution & Built-ins"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["PluginHostProcess"]
        NL2["ProviderIntegration"]
        NL3["BuiltinPluginRegistry"]
        NL4["GatewayMiddleware"]
    end

    subgraph "CodeEntitySpace"
        CE1["internal/plugin/host.go"]
        CE2["internal/provider/plugins.go"]
        CE3["internal/plugin/providers.go"]
        CE4["internal/middleware"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [internal/plugin/host.go:31-38](), [internal/provider/plugins.go:20-58](), [internal/plugin/providers.go:1-24]()

---

## 7.1. Plugin Host & Provider Plugins

The plugin host architecture bridges Go and Node.js/Bun by executing provider plugins that implement authentication loaders, OAuth PKCE flows, dynamic model lists, and request interception [internal/plugin/host.js:1-27](), [internal/plugin/host.go:1-35](). 

Go communicates with `host.js` using a line-delimited JSON-RPC mechanism featuring bounded credit windows and backpressure control [internal/plugin/host.js:40-112](), [internal/plugin/host.go:83-149](). Providers declared by plugins are registered as dynamic subscriptions in Magpie's provider layer, enabling seamless integration with existing request routing, model catalogs, and fallback mechanisms [internal/provider/plugins.go:20-47](). Additionally, built-in legacy subscriptions can be migrated onto community plugins via `provider.Moved` without disrupting agent configurations [docs/subsystems/provider-plugins.md:1-21]().

For deep technical details on the process lifecycle, memory budgeting, streaming chunks, OAuth authentication states, and usage reporting, see [Plugin Host & Provider Plugins](#7.1).

Sources: [internal/plugin/host.js:1-27](), [internal/plugin/host.go:83-164](), [internal/provider/plugins.go:20-47](), [docs/subsystems/provider-plugins.md:1-21]()

---

## 7.2. Plugin Market & UI

Magpie features an integrated plugin marketplace and settings view (`plugins.js`, `plugins.css`) that allows users to discover, install, update, and configure plugins from npm, git repositories, or local file paths [docs/subsystems/provider-plugins.md:1-21]().

The backend GUI service aggregates installed plugins, status errors, middleware states, and available marketplace listings. Users can manage plugins via the graphical interface or through terminal commands (`magpie plugin add`, `magpie plugin rm`, `magpie plugin update`) [docs/subsystems/provider-plugins.md:1-21]().

For detailed coverage of the catalog schema (`market.json`), GUI component bindings, CLI actions, and safe replacement or migration flows, see [Plugin Market & UI](#7.2).

Sources: [docs/subsystems/provider-plugins.md:1-21]()

---

## 7.3. Built-in Plugin Pages & Gateway Middleware

Magpie implements internal features and modular optional capabilities as built-in Go plugin packages located under `plugins/*` (`gateway`, `routing`, `usage`, `sessions`, `library`, `redact`, `budget`, `otel`, `rotation`, `search`, `tools`, `warmups`) [internal/provider/plugins.go:1-22](). Managed by the internal plugin framework, these plugins register services, config schemas, and UI components that reconcile dynamically based on user configuration and active system state.

Furthermore, third-party community plugins and extension points can register sandboxed custom UI pages (`internal/gui/pluginpage.go`, `pagebridge.js`) and execute gateway middleware functions for request inspection, transformation, and privacy masking [internal/gui/pluginpage.go:28-48]().

For deep technical details on Go plugin lifecycles, schema validation, CSP-sandboxed plugin pages, and middleware execution hooks, see [Built-in Plugin Pages & Gateway Middleware](#7.3).

Sources: [internal/provider/plugins.go:1-22](), [internal/gui/pluginpage.go:28-48]()

---

