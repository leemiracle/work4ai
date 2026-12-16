<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 2 Application System · fetched 2026-11-22 -->

# Application System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)

</details>



## Purpose and Scope

The Application System coordinates Vector’s command-line entry, configuration preparation, topology startup, and runtime control. This parent page summarizes how those responsibilities fit together; detailed explanations are in the child pages listed below. [src/app.rs:49-63](), [src/app.rs:65-125](), [src/cli.rs:22-30]()

- [Application Lifecycle and CLI](#2.1)
- [Configuration Loading and Compilation](#2.2)
- [Topology Construction](#2.3)
- [Runtime Management and Hot Reloading](#2.4)

Sources: [src/app.rs:49-63](), [src/app.rs:65-125](), [src/cli.rs:22-30]()

---

## Application Lifecycle Overview

At a high level, CLI options determine how configuration paths and runtime settings are supplied. `ApplicationConfig::from_opts` prepares those paths and related startup options, loads configuration, and delegates to `from_config`; the latter starts an initialized, validated `RunningTopology`. [src/cli.rs:77-102](), [src/app.rs:65-100](), [src/app.rs:102-125]()

### Initialization Sequence

```mermaid
flowchart TB
    subgraph "CLI and startup"
        A["Opts::get_matches()"]
        B["Application::prepare_start()"]
        A --> B
    end

    subgraph "Configuration"
        C["ApplicationConfig::from_opts()"]
        D["load_configs()"]
        E["ApplicationConfig::from_config()"]
        C --> D
        D --> E
    end

    subgraph "Topology"
        F["RunningTopology::start_init_validated()"]
        E --> F
    end

    B --> C
```

The diagram maps the user-facing startup sequence to the available code entities. The shown implementation confirms `Opts::get_matches`, `Application::prepare_start`, the configuration-loading call, and topology initialization; it does not show the full runtime event loop. [src/cli.rs:32-39](), [src/app.rs:65-100](), [src/app.rs:102-115](), [src/app.rs:185-202]()

Sources: [src/cli.rs:32-39](), [src/app.rs:65-100](), [src/app.rs:102-115](), [src/app.rs:185-202]()

---

## CLI Argument Parsing and Application Lifecycle

`Opts` contains `RootOpts` and an optional `SubCommand`; `Opts::get_matches` uses Clap to parse arguments. Root options include configuration file and directory paths, thread and health-check settings, logging controls, and configuration watching. [src/cli.rs:22-39](), [src/cli.rs:77-102](), [src/cli.rs:134-180]()

The CLI module imports command handlers including `validate`, `unit_test`, and `graph`, with `top` and `tap` included under feature flags. The application startup path is represented by `Application::run` and `prepare_start`. See [Application Lifecycle and CLI](#2.1) for command execution and lifecycle details. [src/cli.rs:10-20](), [src/app.rs:185-202]()

```mermaid
graph TB
    A["Opts"] --> B["RootOpts"]
    A --> C["SubCommand"]
    B --> D["config_paths"]
    B --> E["config_dirs"]
    B --> F["threads"]
    B --> G["watch_config"]
    C --> H["validate"]
    C --> I["unit_test"]
    C --> J["graph"]
    C --> K["top feature-gated"]
    C --> L["tap feature-gated"]
```

This diagram associates CLI concepts with symbols and handlers present in the code. `top` and `tap` imports are conditional on their respective features. [src/cli.rs:10-20](), [src/cli.rs:22-30](), [src/cli.rs:77-102](), [src/cli.rs:134-180]()

Sources: [src/cli.rs:10-20](), [src/cli.rs:22-39](), [src/cli.rs:77-102](), [src/cli.rs:134-180](), [src/app.rs:185-202]()

For details, see [Application Lifecycle and CLI](#2.1).

Sources: [src/cli.rs:10-39](), [src/app.rs:185-202]()

---

## Configuration Loading and Compilation

`ConfigPath` represents either a file—with an optional format hint—or a directory. `Config` holds global and schema options alongside configured sources, transforms, sinks, enrichment tables, tests, secrets, and graceful-shutdown duration. [src/config/mod.rs:122-126](), [src/config/mod.rs:154-168]()

`ConfigBuilder` is the intermediate configuration structure. Its `build_with_warnings` method delegates to `compiler::compile`, which performs component and graph validation, resolves configured inputs into output IDs, validates sinks, and propagates acknowledgements before returning a compiled `Config`. [src/config/builder.rs:14-18](), [src/config/builder.rs:154-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:87-146]()

```mermaid
flowchart LR
    A["ConfigPath: File or Dir"] --> B["ApplicationConfig::from_opts()"]
    B --> C["load_configs()"]
    C --> D["Config"]
    D --> E["RunningTopology::start_init_validated()"]
    F["ConfigBuilder"] --> G["build_with_warnings()"]
    G --> H["compiler::compile()"]
    H --> I["Graph::new()"]
    H --> J["validate_sinks()"]
    H --> K["propagate_acknowledgements()"]
```

The diagram separates the application startup route from the builder compilation route: the shown `ApplicationConfig` code calls `load_configs` and then `RunningTopology::start_init_validated`, while `ConfigBuilder` delegates compilation to `compiler::compile`. [src/app.rs:65-100](), [src/app.rs:102-115](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:132-146]()

Sources: [src/config/mod.rs:122-126](), [src/config/mod.rs:154-168](), [src/app.rs:65-115](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:132-146]()

For configuration sources, secret and provider handling, enrichment tables, and compilation details, see [Configuration Loading and Compilation](#2.2). [src/config/builder.rs:32-66](), [src/config/mod.rs:30-51]()

Sources: [src/config/builder.rs:32-66](), [src/config/mod.rs:30-51]()

---

## Topology Construction

The compiled configuration is the input to topology startup: `ApplicationConfig::from_config` invokes `RunningTopology::start_init_validated` and returns an error exit code if startup does not produce a topology. [src/app.rs:102-125]()

Configuration compilation prepares graph connections and checks graph inputs, types, and cycles. The `Graph` represents nodes and edges; its input resolution uses available outputs and records unresolved-input diagnostics. See [Topology Construction](#2.3) for component instantiation, task spawning, and acknowledgement details. [src/config/compiler.rs:66-85](), [src/config/graph.rs:99-120](), [src/config/graph.rs:130-153]()

```mermaid
flowchart LR
    A["ConfigBuilder"] --> B["compiler::compile()"]
    B --> C["graph_builder::expanded_nodes()"]
    C --> D["Graph::new()"]
    D --> E["Graph::check_inputs()"]
    D --> F["Graph::typecheck()"]
    D --> G["Graph::check_for_cycles()"]
    B --> H["RunningTopology::start_init_validated()"]
```

This maps configuration graph entities to the startup call. The compiler builds expanded nodes and checks the graph; application startup subsequently passes the compiled configuration to `RunningTopology::start_init_validated`. [src/config/compiler.rs:47-85](), [src/app.rs:102-115]()

Sources: [src/config/compiler.rs:47-85](), [src/config/graph.rs:99-153](), [src/app.rs:102-115]()

For topology assembly and execution mechanics, see [Topology Construction](#2.3).

Sources: [src/config/compiler.rs:47-85](), [src/app.rs:102-115]()

---

## Runtime Management and Hot Reloading

The application’s configuration contains the primary `RunningTopology`, a graceful-crash receiver, and a list for internal topologies. When API support is enabled, it also stores API options; `setup_api` starts a gRPC server when configured as enabled and signals an API failure through the topology abort channel if startup fails. [src/app.rs:49-63](), [src/app.rs:144-181]()

`SignalTo` defines control messages for component reloads, disk or builder-based configuration reloads, enrichment-table reloads, shutdown, and immediate quit. `SignalPair::new` creates a handler/receiver pair and connects OS signals to the handler. See [Runtime Management and Hot Reloading](#2.4) for reload orchestration, graceful shutdown, and utilization tracking. [src/signal.rs:15-31](), [src/signal.rs:64-85]()

### Runtime Control Messages

| Runtime concern | Code entity | Role |
|---|---|---|
| Application configuration | `ApplicationConfig` | Holds the running topology and related startup state. [src/app.rs:49-63]() |
| Topology startup | `RunningTopology::start_init_validated` | Starts the topology from a configuration. [src/app.rs:102-115]() |
| Reload and shutdown requests | `SignalTo` | Represents reload, shutdown, and quit control messages. [src/signal.rs:15-31]() |
| OS signal forwarding | `SignalPair::new` | Sets up signal handling and returns the handler/receiver pair. [src/signal.rs:64-85]() |

Sources: [src/app.rs:49-63](), [src/app.rs:102-115](), [src/signal.rs:15-31](), [src/signal.rs:64-85]()

For details, see [Runtime Management and Hot Reloading](#2.4).

Sources: [src/app.rs:49-63](), [src/signal.rs:15-31](), [src/signal.rs:64-85]()

---

## Summary

The application runtime connects CLI parsing to configuration loading, configuration compilation, and topology startup. Runtime control messages provide the application with a vocabulary for reload and shutdown requests. The child pages cover each stage in detail. [src/cli.rs:22-39](), [src/app.rs:65-125](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/signal.rs:15-31]()

| Subsystem | Responsibility | Child page |
|---|---|---|
| Application lifecycle and CLI | Parse options and coordinate startup. [src/cli.rs:22-39](), [src/app.rs:185-202]() | [Application Lifecycle and CLI](#2.1) |
| Configuration loading and compilation | Load configuration and compile a validated `Config`. [src/app.rs:65-100](), [src/config/builder.rs:139-164]() | [Configuration Loading and Compilation](#2.2) |
| Topology construction | Validate graph connections and start the topology. [src/config/compiler.rs:66-85](), [src/app.rs:102-115]() | [Topology Construction](#2.3) |
| Runtime management and hot reloading | Represent runtime control and reload/shutdown signals. [src/signal.rs:15-31]() | [Runtime Management and Hot Reloading](#2.4) |

Sources: [src/cli.rs:22-39](), [src/app.rs:65-125](), [src/app.rs:185-202](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/signal.rs:15-31]()

---

