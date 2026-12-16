<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 7 Extensibility and Plugins · fetched 2026-11-19 -->

# Extensibility and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [docs/development/plugin_configuration.md](docs/development/plugin_configuration.md)
- [mkdocs.yml](mkdocs.yml)
- [src/mvt/common/module_loader.py](src/mvt/common/module_loader.py)
- [src/mvt/plugin.py](src/mvt/plugin.py)
- [tests/common/test_module_loader.py](tests/common/test_module_loader.py)
- [tests/common/test_plugin.py](tests/common/test_plugin.py)
- [tests/plugin_fixtures.py](tests/plugin_fixtures.py)
- [tests/test_custom_modules.py](tests/test_custom_modules.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Mobile Verification Toolkit's (MVT) extension mechanisms [docs/development/index.md:1-4](). MVT supports adding custom forensic modules [docs/development/index.md:49-56](), registering custom CLI commands [docs/development/custom_commands.md:3-8](), and managing namespaced plugin configurations [docs/development/plugin_configuration.md:1-8](). 

As a parent page, this document outlines the core extension workflows and links to specialized child pages for deeper technical implementation details.

Sources: `docs/development/index.md:1-4`, `docs/development/custom_commands.md:3-8`, `docs/development/plugin_configuration.md:1-8`

---

## 7.1. Custom Modules

MVT allows developers to write custom forensic modules that integrate into existing execution pipelines [docs/development/index.md:49-56](). Custom modules can be distributed as installable Python packages registering through the `mvt.modules` entry point group [src/mvt/common/module_loader.py:26] or loaded locally via the `--load-module` CLI flag and the `MVT_CUSTOM_MODULES` environment variable [docs/development/index.md:58-62](). 

Modules subclass `MVTModule` or platform-specific extraction helpers (`IOSExtraction`, `SysdiagnoseExtraction`, `AndroidQFModule`, `AndroidBackupModule`, or `BugReportModule`) and declare the commands they support in `supported_commands` [docs/development/index.md:85-142]().

For detailed documentation on module loading mechanics, entry points, module replacement, and logging namespaces (`mvt.ext`), see [Custom Modules](#7.1).

```mermaid
graph TD
    A["CustomModuleFile"] -->|"--load-module"| B["load_custom_modules_from_path()"]
    C["InstalledPythonPackage"] -->|"mvt.modules"| D["discover_mvt_modules()"]
    B --> E["MVTModule"]
    D --> E
    E --> F["CmdIOSCheckBackup"]
```
*Diagram: Flow of custom module discovery and loading into MVT execution commands.*

Sources: `docs/development/index.md:49-142`, `src/mvt/common/module_loader.py:25-28`

---

## 7.2. Custom Commands and CLI Plugins

In addition to analysis modules, MVT supports extending the command-line interface by registering custom top-level commands or subcommands on `mvt`, `mvt-ios`, and `mvt-android` [docs/development/custom_commands.md:3-5](). Click-based command packages expose their operations via the `mvt.cli_plugins`, `mvt.ios.cli_plugins`, and `mvt.android.cli_plugins` entry point groups [docs/development/custom_commands.md:36-48](). 

During development, commands can be loaded dynamically using `--load-command` or the `MVT_*_CUSTOM_COMMANDS` environment variables [docs/development/custom_commands.md:118-126](). Modules that orchestrate their own execution flows inherit from the `Command` base class [docs/development/custom_commands.md:128-135]().

For details on command registration, execution hooks, and the `mvt plugins` management commands, see [Custom Commands and CLI Plugins](#7.2).

```mermaid
graph TD
    A["PluginPackage"] -->|"mvt.ios.cli_plugins"| B["Click Command Group"]
    C["--load-command"] -->|Path Loading| D["cli"]
    E["Environment Variables"] -->|"MVT_IOS_CUSTOM_COMMANDS"| D
    B --> F["mvt-ios CLI"]
    D --> F
```
*Diagram: Integration of CLI plugins into MVT console entry points.*

Sources: `docs/development/custom_commands.md:3-8,36-48,118-135`, `src/mvt/plugin.py:16`

---

## 7.3. Plugin Configuration and Updates

To safely persist credentials, API keys, and operational state without interfering with MVT's internal configuration (`config.yaml`), plugins utilize a namespaced configuration architecture [docs/development/plugin_configuration.md:1-14](). The stable public API for plugin development is exposed via `src/mvt/plugin.py`, providing unified access to logging, data directories, timestamp utilities, and configuration classes [src/mvt/plugin.py:6-80]().

Plugin settings subclass `MVTPluginSettings`, automatically resolving values from direct arguments, environment variables (`MVT_PLUGIN_*`), and isolated YAML files located under `~/.config/mvt/plugins/` [docs/development/plugin_configuration.md:16-23,70-87,140-147]().

For detailed specifications on the metadata API, settings validation, and plugin update checks, see [Plugin Configuration and Updates](#7.3).

```mermaid
graph TD
    A["MVTPluginSettings Subclass"] -->|Load Settings| B["~/.config/mvt/plugins/*.yaml"]
    A -->|Plugin Data| C["plugin_data_folder()"]
    D["src/mvt/plugin.py"] -->|Exposes API| E["Custom Plugin Modules"]
```
*Diagram: Plugin settings and data isolation structures.*

Sources: `docs/development/plugin_configuration.md:1-23,70-87,140-147`, `src/mvt/plugin.py:1-80`

---

