<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 10 Configuration Reference · fetched 2026-11-16 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/configuration.mdx](docs/next/website/src/content/docs/configuration.mdx)
- [docs/next/website/src/content/docs/ja/configuration.mdx](docs/next/website/src/content/docs/ja/configuration.mdx)
- [docs/next/website/src/content/docs/zh-cn/configuration.mdx](docs/next/website/src/content/docs/zh-cn/configuration.mdx)
- [docs/next/website/src/data/config-reference.json](docs/next/website/src/data/config-reference.json)
- [src/config/io.rs](src/config/io.rs)
- [src/config/theme.rs](src/config/theme.rs)
- [src/ui/sidebar.rs](src/ui/sidebar.rs)

</details>



This page serves as a high-level parent guide to Herdr's configuration system, detailing `config.toml` sections, path resolution, hot-reload mechanics, and the underlying schema references [docs/next/website/src/content/docs/configuration.mdx:6-8](). Herdr functions out-of-the-box without any configuration file, but allows deep customization of shortcuts, themes, worktrees, terminal defaults, and remote connection behaviors [docs/next/website/src/content/docs/configuration.mdx:6]().

---

## Configuration Locations and Loading

Herdr resolves the configuration file path based on standard platform conventions [docs/next/website/src/content/docs/configuration.mdx:15-17](). The path resolution logic is implemented in `config_path()` within `[src/config/io.rs:195-200]()`, supporting the `HERDR_CONFIG_PATH` environment variable override `[src/config/io.rs:196-198]()`. 

When the application boots, `Config::load()` reads the optional config file, normalizes UTF-8 byte-order marks (`normalize_utf8_bom`), validates top-level sections against known keys (`KNOWN_TOP_LEVEL_CONFIG_KEYS`), collects diagnostics, and constructs the primary `Config` model `[src/config/io.rs:7-20]`, `[src/config/io.rs:103-120]`, `[src/config/io.rs:130-181]()`.

Config Loading Pipeline:
```mermaid
graph TD
    FS["FileSystem"]
    TOML["config.toml"]
    ConfigIO["src/config/io.rs:130-181"]
    Loader["read_optional_config"]
    Model["Config"]
    AppState["app::state::AppState"]

    FS --> TOML
    TOML --> ConfigIO
    ConfigIO --> Loader
    Loader --> Model
    Model --> AppState
```
Sources: [docs/next/website/src/content/docs/configuration.mdx:15-17](), [src/config/io.rs:7-20](), [src/config/io.rs:103-120](), [src/config/io.rs:130-181](), [src/config/io.rs:195-200]()

---

## Hot-Reloading and State Partitioning

Running servers can hot-reload configuration changes on-the-fly without restarting active terminal PTY sessions by executing `herdr server reload-config` or triggering the action from the global UI menu `[docs/next/website/src/content/docs/configuration.mdx:41-49]()`. 

Settings are partitioned between client-local presentation properties and server-side execution attributes:
- **Client-Local Settings:** Themes, sidebar layouts, copy behavior, and local keybindings [docs/next/website/src/content/docs/configuration.mdx:53]().
- **Server-Side Settings:** Pane defaults, git worktree roots, integration rules, and custom command keybindings [docs/next/website/src/content/docs/configuration.mdx:53]().

Config Reload Workflow:
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ReloadCmd["herdr server reload-config"]
    end

    subgraph "CodeEntitySpace"
        ReloadFn["server::reload_config"]
        ClientConfig["ClientLocalState"]
        ServerConfig["Config::load"]
    end

    ReloadCmd --> ReloadFn
    ReloadFn --> ClientConfig
    ReloadFn --> ServerConfig
```
Sources: [docs/next/website/src/content/docs/configuration.mdx:41-54](), [src/config/io.rs:130-181]()

---

## Configuration File Sections Overview

Herdr's configuration is structured into distinct top-level TOML sections, validated against `KNOWN_TOP_LEVEL_CONFIG_KEYS` [src/config/io.rs:7-20]():

### `[keys]` — Keybindings
Configures prefix keys, direct shortcuts, navigation mode bindings, indexed bindings, and custom shell/pane/popup commands [docs/next/website/src/content/docs/configuration.mdx:121-143]().
> For syntax rules, action contexts, conflict detection, and custom commands, see [Keybindings Configuration](#10.1).

Sources: [docs/next/website/src/content/docs/configuration.mdx:121-143](), [src/config/io.rs:10]()

### `[theme]` — UI Appearance and Themes
Controls color tokens and automatic theme switching via `ThemeConfig` and `CustomThemeColors` in `[src/config/theme.rs:59-126]()`. Built-in themes include `catppuccin`, `tokyo-night`, `nord`, `gruvbox`, and others enumerated in `THEME_NAMES` `[src/config/theme.rs:4-23]()`.

Sources: [src/config/theme.rs:4-126](), [src/config/io.rs:16]()

### `[worktrees]` — Git Worktree Integration
Defines check-out root directories for Git worktrees created from the sidebar and managed under `WorktreeSpace` groupings `[docs/next/website/src/content/docs/configuration.mdx:98-109]()`.
> For worktree creation/removal APIs, status caching, and git discovery mechanics, see [Git Worktree Integration](#10.2).

Sources: [docs/next/website/src/content/docs/configuration.mdx:98-112](), [src/config/io.rs:19]()

---

## Technical Configuration Schema Reference

Herdr maintains a structured JSON schema (`config-reference.json`) documenting all config keys, default values, and types `[docs/next/website/src/data/config-reference.json:1-25]()`.

The relationship between natural language configuration parameters and their underlying Rust code models is mapped below:

Natural Language to Code Entity Mapping:
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        keys_prefix["keys.prefix"]
        theme_name["theme.name"]
        update_channel["update.channel"]
        terminal_shell["terminal.default_shell"]
        server_cols["server.headless_cols"]
    end

    subgraph "CodeEntitySpace"
        Config["struct Config"]
        KeysConfig["struct KeysConfig"]
        ThemeConfig["struct ThemeConfig"]
        UpdateConfig["struct UpdateConfig"]
        TerminalConfig["struct TerminalConfig"]
        ServerConfig["struct ServerConfig"]
    end

    keys_prefix --> KeysConfig
    theme_name --> ThemeConfig
    update_channel --> UpdateConfig
    terminal_shell --> TerminalConfig
    server_cols --> ServerConfig
    KeysConfig --> Config
    ThemeConfig --> Config
    UpdateConfig --> Config
    TerminalConfig --> Config
    ServerConfig --> Config
```
Sources: [src/config/io.rs:7-20](), [src/config/theme.rs:59-72](), [docs/next/website/src/data/config-reference.json:1-25]()

---

## Summary of Sections

| Section | Purpose | Code Entity / Reference |
| --- | --- | --- |
| `[keys]` | User interaction and shortcut configuration | `KeysConfig` [docs/next/website/src/content/docs/configuration.mdx:121]() |
| `[theme]` | UI colors, themes, and auto-switching | `ThemeConfig` [src/config/theme.rs:59-72]() |
| `[terminal]` | Shell and terminal startup behaviors | `TerminalConfig` [docs/next/website/src/content/docs/configuration.mdx:67-95]() |
| `[session]` | Session persistence and agent resume behavior | `SessionConfig` [src/config/io.rs:14]() |
| `[update]` | Self-update system channel and checking options | `UpdateConfig` [src/config/io.rs:18]() |
| `[worktrees]` | Git worktree directories and sidebar integration | `WorktreeConfig` [docs/next/website/src/content/docs/configuration.mdx:98-103]() |
| `[remote]` | SSH config management for remote attach | `RemoteConfig` [docs/next/website/src/content/docs/configuration.mdx:113-123]() |
| `[server]` | Headless terminal sizing and elevation settings | `ServerConfig` [docs/next/website/src/content/docs/configuration.mdx:55-64]() |
| `[ui]` | User interface layout tokens | `UiConfig` [src/config/io.rs:17]() |

Sources: [src/config/io.rs:7-20](), [src/config/theme.rs:59-72](), [docs/next/website/src/content/docs/configuration.mdx:55-123]()

---

# Section 10 Child Pages

- [Keybindings Configuration](#10.1) — Detailed guide on `BindingConfig` syntax, action contexts, indexed bindings, conflict detection, custom commands, and unsafe binding rules.
- [Git Worktree Integration](#10.2) — Overview of `WorktreeSpace` grouping, worktree creation/removal APIs, git discovery, status caching, and deferred worktree execution.

---

