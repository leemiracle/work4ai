<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 7 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This page provides an overview of OPA's plugin architecture: the core interfaces, the `Manager`, plugin lifecycle, plugin states, and the built-in plugin implementations. For details on specific plugins, see the child pages: [Plugin Architecture](#7.1), [Decision Logs Plugin](#7.2), [Status Plugin](#7.3), [Bundle Plugin](#7.4), and [Discovery Plugin](#7.5). For how plugins are initialized at runtime, see [Runtime System](#4.2).

---

## Purpose

The plugin system gives OPA a structured extension point. Both OPA's own internal subsystems (bundle downloading, decision logging, status reporting, discovery) and user-defined components are managed as plugins. The `Manager` acts as the central coordinator: it holds shared resources (storage, compiler, configuration), manages plugin lifecycle, and routes status updates.

---

## Core Concepts

The plugin system is defined in [plugins/plugins.go](), which re-exports types from the canonical implementation in `v1/plugins`.

### Key Interfaces and Types

| Type | Role |
|------|------|
| `Factory` | Defines the interface OPA uses to instantiate a plugin from configuration. [v1/plugins/plugins.go:88-91]() |
| `Plugin` | Defines the lifecycle interface for starting, stopping, and reconfiguring plugins. [v1/plugins/plugins.go:105-109]() |
| `Triggerable` | Optional interface for plugins that support manual trigger signals (e.g., forced bundle download). [v1/plugins/plugins.go:112-114]() |
| `Manager` | Implements lifecycle management and gives plugins access to engine-wide components like storage. [v1/plugins/plugins.go:191-224]() |
| `State` | Enum representing a plugin's current health state (OK, Error, Warning, etc.). [v1/plugins/plugins.go:126-145]() |
| `Status` | Carries a `State` value plus an optional human-readable message. [v1/plugins/plugins.go:169-172]() |
| `TriggerMode` | Controls whether plugin activity (like log uploads) is periodic, immediate, or manual. [v1/plugins/plugins.go:149-163]() |

Sources: [plugins/plugins.go:26-141](), [v1/plugins/plugins.go:88-163]()

---

### Plugin States

Plugins report their current condition via `State`. The `Manager` aggregates these for the status plugin to expose.

| Constant | Meaning |
|----------|---------|
| `StateNotReady` | Indicates the plugin is not in an error state but isn't ready for operation (initialization time). [v1/plugins/plugins.go:132-132]() |
| `StateOK` | Signifies that the plugin is operating normally. [v1/plugins/plugins.go:135-135]() |
| `StateErr` | Indicates the plugin is in an error state and is not functional. [v1/plugins/plugins.go:139-139]() |
| `StateWarn` | Indicates the plugin is operating but in a degraded or noteworthy state. [v1/plugins/plugins.go:144-144]() |

Sources: [plugins/plugins.go:96-113](), [v1/plugins/plugins.go:128-145]()

---

### Trigger Modes

| Constant | Behavior |
|----------|----------|
| `TriggerPeriodic` | Represents periodic polling mechanism. [v1/plugins/plugins.go:157-157]() |
| `TriggerImmediate` | Represents uploading/processing chunks when ready, flushed by periodic polling. [v1/plugins/plugins.go:153-154]() |
| `TriggerManual` | Represents manual triggering mechanism. [v1/plugins/plugins.go:160-160]() |
| `DefaultTriggerMode` | Set to `periodic` by default. [v1/plugins/plugins.go:163-163]() |

Sources: [plugins/plugins.go:116-131](), [v1/plugins/plugins.go:149-163]()

---

## Factory and Plugin Interfaces

**Plugin Registration and Instantiation Flow**

```mermaid
sequenceDiagram
    participant "v1/runtime" as "v1/runtime"
    participant "Manager" as "v1/plugins.Manager"
    participant "Factory" as "v1/plugins.Factory"
    participant "Plugin" as "v1/plugins.Plugin"

    "v1/runtime"->>+"Manager": "New(raw, id, store, opts...)"
    "Manager"-->>-"v1/runtime": "*Manager"
    "v1/runtime"->>+"Manager": "RegisterPlugin(name, factory)"
    Note over "v1/runtime", "Manager": via runtime.RegisterPlugin [v1/runtime/runtime.go:92-96]
    "Manager"->>+"Factory": "Validate(manager, config_bytes)"
    "Factory"-->>-"Manager": "parsed_config, error"
    "Manager"->>+"Factory": "New(manager, parsed_config)"
    "Factory"-->>-"Manager": "Plugin instance"
    "Manager"->>+"Plugin": "Start(ctx)"
    "Plugin"-->>-"Manager": "error"
```

Sources: [plugins/plugins.go:26-88](), [v1/plugins/plugins.go:88-109](), [v1/runtime/runtime.go:92-96]()

The `Factory` interface is invoked in two steps:

1. **`Validate(manager *Manager, config []byte) (any, error)`** — Deserializes and validates the raw config section. Returns a typed config object. [v1/plugins/plugins.go:89-89]()
2. **`New(manager *Manager, config any) Plugin`** — Constructs the plugin from the validated config object. [v1/plugins/plugins.go:90-90]()

The `Plugin` interface requires:

- **`Start(ctx context.Context) error`** — Called once at startup to spawn goroutines or perform initialization. [v1/plugins/plugins.go:106-106]()
- **`Stop(ctx context.Context)`** — Called during graceful shutdown. [v1/plugins/plugins.go:107-107]()
- **`Reconfigure(ctx context.Context, config any)`** — Called when discovery delivers new configuration. [v1/plugins/plugins.go:108-108]()

---

## Manager

The `Manager` is the central hub of the plugin system. It is created via `New(raw []byte, id string, store storage.Store, opts ...func(*Manager))` in [v1/plugins/plugins.go:344-365]().

**Manager responsibilities:**

- Holds a reference to the storage layer (`storage.Store`) and the shared `ast.Compiler`. [v1/plugins/plugins.go:192-198]()
- Owns the map of registered `Factory` and live `Plugin` instances. [v1/plugins/plugins.go:211-212]()
- Propagates `Status` updates from plugins to `StatusListener` callbacks. [v1/plugins/plugins.go:187-187]()
- Provides shared logger, Prometheus registerer, and OpenTelemetry tracer to plugins. [v1/plugins/plugins.go:203-207]()
- Manages `TriggerMode` per plugin. [v1/plugins/plugins.go:213-213]()
- Stores runtime information for `opa.runtime()` built-in calls via the `Info` field. [v1/plugins/plugins.go:195-195]()

**Manager option functions** (defined in [v1/plugins/plugins.go:231-342]()):

| Option Function | Effect |
|-----------------|--------|
| `Info(term)` | Sets `opa.runtime()` data. [v1/plugins/plugins.go:231-233]() |
| `InitBundles(bundles)` | Provides initial bundles at startup. [v1/plugins/plugins.go:238-240]() |
| `InitFiles(result)` | Provides initial data/policy files. [v1/plugins/plugins.go:245-247]() |
| `MaxErrors(n)` | Sets compiler error limit. [v1/plugins/plugins.go:252-254]() |
| `GracefulShutdownPeriod(n)` | Sets shutdown timeout. [v1/plugins/plugins.go:259-261]() |
| `Logger(logger)` | Sets structured logger. [v1/plugins/plugins.go:266-268]() |
| `ConsoleLogger(logger)` | Sets console logger for plugins. [v1/plugins/plugins.go:273-275]() |
| `EnablePrintStatements(bool)` | Enables `print()` in policies. [v1/plugins/plugins.go:280-282]() |
| `PrintHook(hook)` | Sets print statement hook. [v1/plugins/plugins.go:287-289]() |
| `WithRouter(mux)` | Injects HTTP router. [v1/plugins/plugins.go:294-296]() |
| `WithPrometheusRegister(reg)` | Sets Prometheus registerer. [v1/plugins/plugins.go:301-303]() |
| `WithTracerProvider(tp)` | Sets OpenTelemetry tracer provider. [v1/plugins/plugins.go:308-310]() |
| `WithParserOptions(opts)` | Sets Rego parser options. [v1/plugins/plugins.go:315-317]() |
| `WithHooks(hooks)` | Injects lifecycle hooks. [v1/plugins/plugins.go:333-335]() |

Sources: [plugins/plugins.go:139-281](), [v1/plugins/plugins.go:191-342]()

---

## Built-in Plugin Implementations

OPA ships with several built-in plugins. Each lives in its own sub-package and delegates to the `v1/plugins/` implementation.

**Built-in Plugin Overview**

```mermaid
graph TD
    Manager["v1/plugins.Manager\n(v1/plugins/plugins.go)"]

    Manager --> DecisionLogs["DecisionLogs Plugin\n(plugins/logs/plugin.go)"]
    Manager --> Status["Status Plugin\n(plugins/status/plugin.go)"]
    Manager --> Bundle["Bundle Plugin\n(v1/plugins/bundle/)"]
    Manager --> Discovery["Discovery Plugin\n(plugins/discovery/discovery.go)"]

    DecisionLogs --> LogsConfig["v1/plugins/logs.Config\n(logs.Config)"]
    DecisionLogs --> EventV1["v1/plugins/logs.EventV1\n(logs.EventV1)"]
    DecisionLogs --> LogsLogger["v1/plugins/logs.Logger\n(logs.Logger)"]

    Status --> StatusConfig["v1/plugins/status.Config\n(status.Config)"]
    Status --> UpdateRequestV1["v1/plugins/status.UpdateRequestV1\n(status.UpdateRequestV1)"]
    Status --> StatusLogger["v1/plugins/status.Logger\n(status.Logger)"]
    Status --> PrometheusConfig["v1/plugins/status.PrometheusConfig\n(status.PrometheusConfig)"]

    Discovery --> DiscoveryConfig["v1/plugins/discovery.Config\n(discovery.Config)"]
    Discovery --> DiscoveryFactories["v1/plugins/discovery.Factories\n(discovery.Factories)"]
```

Sources: [plugins/logs/plugin.go](), [plugins/status/plugin.go](), [plugins/discovery/discovery.go](), [plugins/status/metrics.go]()

---

### Decision Logs Plugin (`plugins/logs`)

Registered under the name stored in `logs.Name`. Buffers and uploads decision log events to a configured service.

| Symbol | Purpose |
|--------|---------|
| `Logger` | Interface for decision logging plugins. [plugins/logs/plugin.go:14-14]() |
| `EventV1` | Represents a single decision log event. [plugins/logs/plugin.go:20-20]() |
| `BundleInfoV1` | Describes a bundle associated with an event. [plugins/logs/plugin.go:23-23]() |
| `RequestContext` / `HTTPRequestContext` | Context carried in an event. [plugins/logs/plugin.go:25-27]() |
| `Config` / `ReportingConfig` | Plugin and reporting behavior configuration. [plugins/logs/plugin.go:30-37]() |
| `Plugin` | Implements decision log buffering and uploading. [plugins/logs/plugin.go:40-40]() |
| `New(parsedConfig, manager)` | Returns a new Plugin with the given config. [plugins/logs/plugin.go:55-57]() |
| `Lookup(manager)` | Returns the decision logs plugin registered with the manager. [plugins/logs/plugin.go:63-65]() |
| `ParseConfig(config, services, pluginList)` | Validates and parses raw config bytes. [plugins/logs/plugin.go:42-44]() |

Sources: [plugins/logs/plugin.go]()

---

### Status Plugin (`plugins/status`)

Registered under `status.Name`. Reports plugin and bundle health to external HTTP endpoints or Prometheus.

| Symbol | Purpose |
|--------|---------|
| `Logger` | Interface for status plugins. [plugins/status/plugin.go:14-14]() |
| `UpdateRequestV1` | Payload sent to remote HTTP endpoints. [plugins/status/plugin.go:18-18]() |
| `Config` | Plugin configuration. [plugins/status/plugin.go:24-24]() |
| `PrometheusConfig` / `Collectors` | Prometheus settings and collectors. [plugins/status/metrics.go:7-9]() |
| `Plugin` | Implements status reporting. [plugins/status/plugin.go:21-21]() |
| `New(parsedConfig, manager)` | Constructs the plugin instance. [plugins/status/plugin.go:43-45]() |
| `Lookup(manager)` | Retrieves the registered instance. [plugins/status/plugin.go:51-53]() |
| `ParseConfig(config, services, pluginsList)` | Validates and injects defaults. [plugins/status/plugin.go:30-32]() |

Sources: [plugins/status/plugin.go](), [plugins/status/metrics.go]()

---

### Discovery Plugin (`plugins/discovery`)

Registered under `discovery.Name`. Periodically downloads a discovery bundle and reconfigures OPA based on its contents.

| Symbol | Purpose |
|--------|---------|
| `Discovery` | Implements configuration discovery. [plugins/discovery/discovery.go:23-23]() |
| `New(manager, opts...)` | Returns a new discovery plugin. [plugins/discovery/discovery.go:45-47]() |
| `Lookup(manager)` | Retrieves the discovery plugin from the manager. [plugins/discovery/discovery.go:49-52]() |
| `Factories(fs)` | Option func: sets factory functions for custom plugins. [plugins/discovery/discovery.go:27-29]() |
| `Metrics(m)` | Option func: provides a metrics provider. [plugins/discovery/discovery.go:32-34]() |
| `Hooks(hs)` | Option func: injects lifecycle hooks. [plugins/discovery/discovery.go:36-38]() |
| `BootConfig(bootConfig)` | Option func: sets initial boot configuration. [plugins/discovery/discovery.go:40-42]() |

Sources: [plugins/discovery/discovery.go]()

---

## Plugin Lifecycle

**Full Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> "StateNotReady": "Factory.New() called"
    "StateNotReady" --> "StateOK": "Plugin.Start() succeeds"
    "StateNotReady" --> "StateErr": "Plugin.Start() fails"
    "StateOK" --> "StateErr": "Operational error"
    "StateOK" --> "StateWarn": "Degraded condition"
    "StateWarn" --> "StateOK": "Condition resolved"
    "StateErr" --> "StateOK": "Error resolved"
    "StateOK" --> "StateOK": "Plugin.Reconfigure() on new config"
    "StateOK" --> [*]: "Plugin.Stop() called"
```

Sources: [plugins/plugins.go:75-113](), [v1/plugins/plugins.go:128-145]()

1. **Validate** — `Factory.Validate()` parses and validates the raw config section from the OPA config file. [v1/plugins/plugins.go:89-89]()
2. **New** — `Factory.New()` constructs the plugin object. [v1/plugins/plugins.go:90-90]()
3. **Start** — `Manager` calls `Plugin.Start(ctx)` for each registered plugin on OPA startup. [v1/plugins/plugins.go:106-106]()
4. **Reconfigure** — When discovery delivers new config, `Manager` calls `Factory.Validate()` then `Plugin.Reconfigure(ctx, config)`. [v1/plugins/plugins.go:108-108]()
5. **Stop** — `Manager` calls `Plugin.Stop(ctx)` on graceful shutdown. [v1/plugins/plugins.go:107-107]()

---

## Compiler and WASM Resolver Context Helpers

The plugin package provides helpers that allow bundle activation to pass a pre-compiled `ast.Compiler` or WASM resolvers through a `storage.Context`, avoiding redundant compilation:

- `SetCompilerOnContext(context, compiler)` / `GetCompilerOnContext(context)` — Attach or retrieve a compiled `ast.Compiler` on a storage context. [plugins/plugins.go:147-154]()
- `SetWasmResolversOnContext(context, rs)` — Attach pre-initialized `wasm.Resolver` instances on a storage context. [plugins/plugins.go:160-162]()

Sources: [plugins/plugins.go:144-162]()

---

## Package Structure Summary

```mermaid
graph LR
    plugins["plugins/\nplugins.go"]
    v1plugins["v1/plugins/\nplugins.go"]
    logs["plugins/logs/\nplugin.go"]
    status["plugins/status/\nplugin.go"]
    discovery["plugins/discovery/\ndiscovery.go"]

    plugins -- "re-exports via alias" --> v1plugins
    logs -- "re-exports via alias" --> v1plugins
    status -- "re-exports via alias" --> v1plugins
    discovery -- "re-exports via alias" --> v1plugins
```

All types in `plugins/` are type aliases or thin wrappers delegating to their counterparts in `v1/plugins/`. This ensures backward-compatible import paths while keeping the canonical implementation in the versioned `v1/` tree.

Sources: [plugins/plugins.go:23-24](), [plugins/logs/plugin.go:9-10](), [plugins/status/plugin.go:9-10](), [plugins/discovery/discovery.go:9-12]()

---

