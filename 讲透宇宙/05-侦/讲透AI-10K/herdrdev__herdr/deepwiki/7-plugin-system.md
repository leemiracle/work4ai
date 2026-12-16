<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 7 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/marketplace.mdx](docs/next/website/src/content/docs/marketplace.mdx)
- [docs/next/website/src/content/docs/plugins.mdx](docs/next/website/src/content/docs/plugins.mdx)
- [src/app/api/plugins/manifest.rs](src/app/api/plugins/manifest.rs)
- [src/app/api/plugins/mod.rs](src/app/api/plugins/mod.rs)
- [src/app/api/plugins/runtime.rs](src/app/api/plugins/runtime.rs)
- [src/cli/plugin.rs](src/cli/plugin.rs)
- [src/persist/plugin_registry.rs](src/persist/plugin_registry.rs)
- [src/plugin_paths.rs](src/plugin_paths.rs)
- [tests/cli/plugins.rs](tests/cli/plugins.rs)

</details>



The `herdr` plugin system provides a framework for extending the application's functionality through shareable, executable workflow packages [docs/next/website/src/content/docs/plugins.mdx:6-11](). Unlike traditional plugin SDKs, `herdr` plugins are language-agnostic and can be written in Bash, JavaScript, Python, Rust, or any other executable command format [docs/next/website/src/content/docs/plugins.mdx:125-133](). 

The system is designed to keep the core `herdr` binary lean by moving specialized workflows—such as custom layout managers, notification hooks, or project boards—into external plugins [docs/next/website/src/content/docs/plugins.mdx:13-17]().

This is a parent page. For deep technical details, see the child pages:
- **[Plugin Authoring and Manifest](#7.1)** — `herdr-plugin.toml` schema, placement strategies, `PluginInvocationContext`.
- **[Plugin Runtime and Marketplace](#7.2)** — Installation, execution, environment injection, output capping, `plugins.json` persistence, marketplace discovery.

---

## System Architecture

The plugin system bridges the `App` state with external processes using a manifest-driven approach. Each plugin is described by a manifest file (`herdr-plugin.toml`) that declares its metadata, supported platforms, build steps, runtime actions, event hooks, panes, and link handlers.

The core `App` struct manages installed plugins, orchestrates plugin command executions, and maintains a persistent plugin registry (`plugins.json`) on disk to track installed plugins and their enabled state [src/app/api/plugins/mod.rs:27-46](), [src/persist/plugin_registry.rs:11-13]().

Plugins execute as external processes launched from their specified commands, with dynamically injected environment variables conveying context such as workspace, tab, pane, and plugin identity [src/app/api/plugins/runtime.rs:16-81]().

Diagram: Plugin Architecture and State Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Manifest"]
        B["Plugin Marketplace"]
        C["Plugin Lifecycle"]
    end

    subgraph "Code Entity Space"
        A --- D["RawPluginManifest"]
        D --- E["InstalledPluginInfo"]
        B --- F["GithubPluginSource"]
        C --- G["App::handle_plugin_link"]
        C --- H["App::start_plugin_command"]
    end

    D -- "Deserializes TOML" --> E
    G -- "Links plugin, updates registry" --> E
    H -- "Spawns external process" --> I["std::process::Command"]
```
Sources: [src/app/api/plugins/manifest.rs:11-34](), [src/app/api/plugins/mod.rs:68-88](), [src/app/api/plugins/runtime.rs:16-24](), [src/cli/plugin.rs:95-132]()

---

## Core Components

### 1. Manifest Format (`herdr-plugin.toml`)

The manifest is the contract between `herdr` and the plugin, defining key metadata and entrypoints [docs/next/website/src/content/docs/plugins.mdx:55-59]():
- **Metadata**: Unique `id`, human-readable `name`, `version`, and minimum required `herdr` version (`min_herdr_version`) [src/app/api/plugins/manifest.rs:12-34]().
- **Build and Startup**: Optional build commands and startup hooks to prepare plugin environments and keep background services running [src/app/api/plugins/manifest.rs:37-48]().
- **Actions**: Named commands tied to UI contexts, each with a command array to execute [src/app/api/plugins/manifest.rs:51-61]().
- **Event Hooks**: Commands triggered on events such as `worktree.created` [src/app/api/plugins/manifest.rs:64-69]().
- **Panes**: Terminal UI components (`overlay`, `popup`, `split`, `tab`) launched from commands with placement strategies and optional sizing [src/app/api/plugins/manifest.rs:72-86]().
- **Link Handlers**: Regex-based handlers to intercept terminal hyperlinks and dispatch plugin actions [src/app/api/plugins/manifest.rs:89-96]().

For detailed schema specifications, see **[Plugin Authoring and Manifest](#7.1)**.

Sources: [docs/next/website/src/content/docs/plugins.mdx:55-99](), [src/app/api/plugins/manifest.rs:1-96]()

---

### 2. Installation and Persistence

Plugins can be installed directly from GitHub repositories or linked locally for development [src/cli/plugin.rs:52-92](), [src/cli/plugin.rs:134-159]().
- **Installation**: `herdr plugin install owner/repo[/subdir...]` downloads, validates, and persists plugin manifests and binaries.
- **Linking**: `herdr plugin link /path/to/plugin` registers a plugin from a local directory without installation.
- **Registry**: Installed plugins are stored in a global JSON file `plugins.json` inside the config directory, guarded by a lockfile (`.plugins.lock`) to ensure atomic updates [src/persist/plugin_registry.rs:11-32](), [src/persist/plugin_registry.rs:80-90]().

Diagram: Plugin Installation and Registry Persistence
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Marketplace Listing"]
        B["GitHub Repository"]
        C["Local Link"]
    end

    subgraph "Code Entity Space"
        A --- D["InstalledPluginInfo"]
        B --- E["GithubPluginSource"]
        C --- F["App::handle_plugin_link"]
        E --- G["git_checkout"]
        D --- H["plugin_registry::try_load"]
    end

    B -- "Clones repo" --> G
    C -- "Validates path" --> F
    F -- "Persists to registry" --> H
```
Sources: [src/cli/plugin.rs:52-92](), [src/persist/plugin_registry.rs:80-100](), [src/app/api/plugins/mod.rs:68-88]()

For details on installation flows, persistence formats, and marketplace discovery, see **[Plugin Runtime and Marketplace](#7.2)**.

---

### 3. Runtime Environment and Invocation

When a plugin command is executed, `herdr` injects runtime context via environment variables and launches the external process [src/app/api/plugins/runtime.rs:39-81]():
- `HERDR_BIN_PATH`: Absolute path to the currently running `herdr` binary for invoking CLI commands.
- `HERDR_PLUGIN_ID`: The unique identifier of the current plugin.
- `HERDR_PLUGIN_CONTEXT_JSON`: Serialized `PluginInvocationContext` JSON describing active workspace, tab, pane, and optional clicked URL or link handler.
- `HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`, `HERDR_PANE_ID`: IDs scoped to the current invocation.

`herdr` limits the maximum number of concurrent plugin commands (`MAX_PLUGIN_COMMANDS_IN_FLIGHT` set to 32) and caps their stdout/stderr output at 64 KB to maintain server stability [src/app/api/plugins/runtime.rs:11-13]().

Diagram: Plugin Command Execution Sequence
```mermaid
sequenceDiagram
    participant CLI as "herdr plugin action invoke"
    participant App as "App (AppState)"
    participant Registry as "plugin_registry.rs"
    participant Proc as "External Process"

    CLI->>App: Method::PluginActionInvoke(PluginActionInvokeParams)
    App->>Registry: load_plugin_manifest(path, enabled)
    App->>App: start_plugin_command(plugin, action_id, event, command, context, event_json)
    App->>Proc: spawn(program, args, cwd) with injected environment variables
    Proc->>CLI: call back via HERDR_BIN_PATH
    Proc->>App: communicate via socket JSON-RPC
    App->>App: push_plugin_command_log(PluginCommandLogInfo)
```
Sources: [src/app/api/plugins/mod.rs:154-175](), [src/app/api/plugins/runtime.rs:16-159](), [docs/next/website/src/content/docs/plugins.mdx:24-31]()

---

## Child Pages

- **[Plugin Authoring and Manifest](#7.1)** — `herdr-plugin.toml` schema, placement strategies, `PluginInvocationContext`.
- **[Plugin Runtime and Marketplace](#7.2)** — Installation, execution, environment injection, output capping, `plugins.json` persistence, marketplace discovery.

---

