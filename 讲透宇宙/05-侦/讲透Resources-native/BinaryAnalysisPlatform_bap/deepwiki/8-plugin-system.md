<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 8 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_bundle/bap_bundle.mli](lib/bap_bundle/bap_bundle.mli)
- [lib/bap_main/bap_main_log.ml](lib/bap_main/bap_main_log.ml)
- [lib/bap_plugins/bap_plugins.ml](lib/bap_plugins/bap_plugins.ml)
- [lib/bap_plugins/bap_plugins.mli](lib/bap_plugins/bap_plugins.mli)
- [lib/bap_primus/bap_primus_lisp_resolve.ml](lib/bap_primus/bap_primus_lisp_resolve.ml)
- [lib/bap_traces/bap_trace.ml](lib/bap_traces/bap_trace.ml)
- [lib/bap_traces/bap_trace_binprot.ml](lib/bap_traces/bap_trace_binprot.ml)
- [oasis/glibc-runtime](oasis/glibc-runtime)
- [oasis/patterns](oasis/patterns)
- [plugins/dependencies/dependencies_main.ml](plugins/dependencies/dependencies_main.ml)
- [plugins/disassemble/disassemble_main.ml](plugins/disassemble/disassemble_main.ml)
- [plugins/disassemble/disassemble_main_rules.ml](plugins/disassemble/disassemble_main_rules.ml)
- [plugins/glibc_runtime/glibc_runtime_main.ml](plugins/glibc_runtime/glibc_runtime_main.ml)
- [plugins/patterns/patterns_main.ml](plugins/patterns/patterns_main.ml)
- [plugins/patterns/semantics/pattern-actions.lisp](plugins/patterns/semantics/pattern-actions.lisp)
- [src/bap_mc.ml](src/bap_mc.ml)
- [tools/release.sh](tools/release.sh)

</details>



BAP's plugin system provides an extensible architecture that allows users to add custom analysis capabilities, integrate external tools, and extend the platform's functionality. The plugin system supports both bundled plugins (self-contained `.plugin` files) and package-based plugins (distributed via OPAM).

For information about the overall BAP architecture and core framework components, see [Core Framework](#3). For details about specific analysis plugins like Primus, see [Analysis Frameworks](#6).

## Plugin Architecture Overview

BAP's plugin system is built around a modular architecture that separates plugin discovery, loading, and execution into distinct phases.

```mermaid
graph TB
    subgraph "Plugin Discovery"
        Discovery["Plugin Discovery"] --> BundleSearch["Bundle Search<br/>(.plugin files)"]
        Discovery --> PackageSearch["Package Search<br/>(OPAM packages)"]
        BundleSearch --> PluginPaths["Plugin Paths<br/>BAP_PLUGIN_PATH<br/>System paths"]
        PackageSearch --> DuneSites["Dune Sites<br/>bap.plugins"]
    end
    
    subgraph "Plugin Management"
        PluginType["Plugin.t"] --> BundleType["Bundle Plugin<br/>{path, bundle}"]
        PluginType --> PackageType["Package Plugin<br/>{name}"]
        LoaderBackend["Bap_plugins_loader_backend"] --> DynamicLoad["Dynlink.loadfile"]
        Units["Bap_plugins_units"] --> UnitRegistry["Unit Registry<br/>prevent double loading"]
    end
    
    subgraph "Plugin Loading Process"
        ValidateUnit["validate_unit"] --> LoadEntries["load_entries"]
        LoadEntries --> LoadEntry["load_entry"]
        LoadEntry --> LoadUnit["load_unit"]
        LoadUnit --> DynamicLoad
        DynamicLoad --> UnitRegistry
    end
    
    subgraph "Plugin System API"
        PluginsRun["Plugins.run"] --> PluginsList["Plugins.list"]
        PluginsList --> CollectBundles["collect_bundles"]
        CollectBundles --> Discovery
        PluginsRun --> PluginsLoad["Plugins.load"]
        PluginsLoad --> LoaderBackend
    end
    
    Discovery --> PluginType
    PluginType --> ValidateUnit
    PluginsLoad --> ValidateUnit
```

**Plugin System Architecture**

The system operates through several key components that handle different aspects of plugin management, from discovery to execution.

Sources: [lib/bap_plugins/bap_plugins.ml:1-431](), [lib/bap_plugins/bap_plugins.mli:1-233]()

## Plugin Types and Structure

BAP supports two distinct types of plugins, each with different packaging and distribution mechanisms.

```mermaid
graph LR
    subgraph "Bundle Plugins"
        BundleFile[".plugin file"] --> BundleStruct["Bundle Structure"]
        BundleStruct --> Manifest["manifest.scm<br/>name, version<br/>requires, provides<br/>main entry point"]
        BundleStruct --> Code["Compiled Code<br/>.cmxs/.cma files"]
        BundleStruct --> Data["Data Files<br/>configurations<br/>signatures"]
        BundleStruct --> Dependencies["Dependencies<br/>bundled libraries"]
    end
    
    subgraph "Package Plugins"
        DunePackage["OPAM Package"] --> DuneSites["Dune Sites<br/>bap.plugins"]
        DuneSites --> MetaFile["META file<br/>requires"]
        DuneSites --> PluginCode["Plugin Files<br/>in site directory"]
    end
    
    subgraph "Plugin Interface"
        PluginT["Plugin.t"] --> Name["name: string"]
        PluginT --> Body["body: Bundle | Package"]
        PluginT --> Loaded["loaded: unit future"]
        PluginT --> Finish["finish: unit promise"]
    end
    
    BundleFile --> PluginT
    DunePackage --> PluginT
```

**Plugin Types and Internal Structure**

Bundle plugins are self-contained archives that include all dependencies, while package plugins leverage the OPAM ecosystem for dependency management.

| Plugin Type | File Format | Dependencies | Distribution |
|-------------|-------------|--------------|--------------|
| Bundle | `.plugin` (zip archive) | Self-contained | Manual installation |
| Package | OPAM package | External via OPAM | Package manager |

Sources: [lib/bap_plugins/bap_plugins.ml:19-31](), [lib/bap_plugins/bap_plugins.ml:53-72]()

## Plugin Discovery and Loading

The plugin system implements a sophisticated discovery and loading mechanism that handles both bundled and package-based plugins.

```mermaid
flowchart TD
    Start["Plugins.run()"] --> CheckLoaded["Future.is_decided loaded?"]
    CheckLoaded -->|Yes| Return["Return []"]
    CheckLoaded -->|No| SetUnsafe["Dynlink.allow_unsafe_modules true"]
    
    SetUnsafe --> CollectPlugins["collect() env provides library"]
    CollectPlugins --> ListPackages["list_packages()"]
    CollectPlugins --> CollectBundles["collect_bundles()"]
    
    ListPackages --> DuneSearch["Search Dune sites<br/>Bap_common.Plugins.paths"]
    DuneSearch --> Deduplicate["deduplicate()<br/>MD5 digest check"]
    
    CollectBundles --> PluginPaths["plugin_paths()"]
    PluginPaths --> EnvPaths["BAP_PLUGIN_PATH"]
    PluginPaths --> SystemPath["Bap_plugins_config.plugindir"]
    PluginPaths --> ReadDir["Sys.readdir<br/>*.plugin files"]
    
    ReadDir --> PluginOfPath["Plugin.of_path"]
    PluginOfPath --> IsSelected["is_selected<br/>check tags & constraints"]
    
    Deduplicate --> FilterExcluded["Filter excluded plugins"]
    IsSelected --> FilterExcluded
    
    FilterExcluded --> LoadLoop["For each plugin"]
    LoadLoop --> PluginLoad["Plugin.load"]
    
    PluginLoad --> TryLoad["try_load"]
    TryLoad --> ValidateProvided["validate_provided"]
    ValidateProvided --> LoadEntries["load_entries"]
    LoadEntries --> LoadMainEntry["load_entry ~main:true"]
    LoadMainEntry --> Fulfill["Promise.fulfill finish"]
    
    Fulfill --> NotifyLoaded["notify `Loaded"]
    NotifyLoaded --> NextPlugin["Next plugin"]
    NextPlugin --> LoadLoop
    NextPlugin --> FulfillFinished["Promise.fulfill finished"]
```

**Plugin Discovery and Loading Flow**

The loading process ensures plugins are discovered from multiple sources, validated for compatibility, and loaded with proper dependency resolution.

Sources: [lib/bap_plugins/bap_plugins.ml:372-388](), [lib/bap_plugins/bap_plugins.ml:196-211](), [lib/bap_plugins/bap_plugins.ml:284-301]()

## Plugin Development Pattern

BAP plugins follow a consistent development pattern using the Extension API for registration and configuration.

```mermaid
graph TB
    subgraph "Plugin Development Structure"
        PluginFile["plugin_main.ml"] --> Includes["open Core_kernel<br/>open Bap.Std<br/>open Bap_main"]
        Includes --> Documentation["let doc = \"...\""]
        Documentation --> Configuration["Extension.Configuration"]
        Configuration --> Parameters["Extension.Command<br/>parameters & flags"]
        Parameters --> Implementation["Implementation<br/>functions"]
        Implementation --> Registration["Extension.declare"]
    end
    
    subgraph "Extension Registration"
        ExtensionDeclare["Extension.declare"] --> DocString["~doc"]
        ExtensionDeclare --> Provides["~provides: features"]
        ExtensionDeclare --> Requires["~requires: features"]
        ExtensionDeclare --> Handler["handler function"]
    end
    
    subgraph "Common Plugin Patterns"
        PassRegistration["Project.register_pass"] --> PassName["pass name"]
        PassRegistration --> PassFunc["pass function"]
        CommandRegistration["Extension.Command.declare"] --> CmdName["command name"]
        CommandRegistration --> CmdArgs["argument specification"]
        CommandRegistration --> CmdHandler["command handler"]
    end
    
    Registration --> ExtensionDeclare
    Handler --> PassRegistration
    Handler --> CommandRegistration
```

**Plugin Development Pattern and Registration**

Most BAP plugins follow this standard pattern for declaring functionality and integrating with the platform.

### Plugin Example Structure

```ocaml
(* Standard plugin structure from disassemble_main.ml *)
let doc = "Plugin documentation..."

(* Configuration parameters *)
let param = Extension.Command.parameter type "name" ~doc:"..."
let flag = Extension.Command.flag "flag-name" ~doc:"..."

(* Implementation *)
let analyze project = (* analysis implementation *)

(* Registration *)
let () = Extension.declare ~doc ~provides:["feature"] @@ fun ctxt ->
  Project.register_pass analyze;
  Ok ()
```

Sources: [plugins/disassemble/disassemble_main.ml:519-539](), [plugins/glibc_runtime/glibc_runtime_main.ml:192-196](), [plugins/patterns/patterns_main.ml:1-109]()

## Core Plugin System Components

The plugin system is implemented through several key modules that handle different aspects of plugin management.

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `Plugin` | [lib/bap_plugins/bap_plugins.ml:11-252]() | Individual plugin management |
| `Plugins` | [lib/bap_plugins/bap_plugins.ml:254-421]() | Batch plugin operations |
| `Units` | [lib/bap_plugins/bap_plugins_units.ml]() | Compilation unit tracking |
| `Package` | [lib/bap_plugins/bap_plugins_package.ml]() | Package plugin support |
| `Loader_backend` | [lib/bap_plugins/bap_plugins_loader_backend.ml]() | Dynamic loading backend |

### Plugin System Events

The plugin system provides an event stream for monitoring plugin loading activities:

```ocaml
type system_event = [
  | `Opening  of string        (* Bundle being opened *)
  | `Loading of t             (* Plugin loading started *)
  | `Linking of string        (* Library being linked *)
  | `Loaded  of t            (* Plugin successfully loaded *)
  | `Errored of string * Error.t  (* Loading failed *)
]
```

Sources: [lib/bap_plugins/bap_plugins.ml:35-41](), [lib/bap_plugins/bap_plugins.ml:44-45]()

## Key Built-in Plugins

BAP includes several essential plugins that provide core functionality and serve as examples for plugin development.

### Disassemble Plugin

The primary command-line interface for BAP, implementing the `disassemble` command.

```mermaid
graph LR
    DisassembleCmd["bap disassemble"] --> Features["Features Used"]
    Features --> Semantics["semantics"]
    Features --> FunctionStarts["function-starts"]
    Features --> Disassembler["disassembler"]
    Features --> Lifter["lifter"]
    Features --> Symbolizer["symbolizer"]
    Features --> Rooter["rooter"]
    Features --> Reconstructor["reconstructor"]
    Features --> Brancher["brancher"]
    Features --> Loader["loader"]
    Features --> ABI["abi"]
```

**Disassemble Plugin Feature Dependencies**

Sources: [plugins/disassemble/disassemble_main.ml:99-110](), [plugins/disassemble/disassemble_main.ml:524-525]()

### Analysis Plugins

| Plugin | Purpose | Key Features |
|--------|---------|--------------|
| `glibc_runtime` | glibc runtime support | Detects `main` and `__libc_start_main` |
| `patterns` | Pattern matching | Applies semantic actions to byte patterns |
| `dependencies` | Dependency analysis | Outputs program dependencies and symbols |

### Plugin Command Integration

Plugins can register commands using the Extension Command API:

```ocaml
Extension.Command.declare "command-name" ~doc ~requires:features args @@
fun arg1 arg2 ctxt ->
  (* command implementation *)
  Ok ()
```

Sources: [plugins/glibc_runtime/glibc_runtime_main.ml:1-197](), [plugins/patterns/patterns_main.ml:1-109](), [plugins/dependencies/dependencies_main.ml:391-406]()

## Plugin Configuration and Environment

The plugin system supports various configuration mechanisms and environment variables for customization.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `BAP_PLUGIN_PATH` | Additional plugin search paths | None |
| `BAP_DEBUG` | Enable debug mode for plugins | "0" |
| `BAP_BACKLOG` | Maximum number of log files | 99 |

### Plugin Search Paths

1. User-specified library paths
2. `BAP_PLUGIN_PATH` environment variable (colon-separated)
3. System plugin directory (`Bap_plugins_config.plugindir`)
4. Dune sites for package plugins

### Plugin Selection Criteria

Plugins are selected based on:
- **Features**: Plugins providing required features
- **Environment**: Plugins compatible with runtime environment
- **Tags**: Plugin metadata tags matching requirements
- **Constraints**: Plugin constraint satisfaction

Sources: [lib/bap_plugins/bap_plugins.ml:255-277](), [lib/bap_plugins/bap_plugins.ml:94-96](), [lib/bap_plugins/bap_plugins.ml:284-301]()

---

