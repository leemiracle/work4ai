<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 7 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/__init__.py](metaflow/__init__.py)
- [metaflow/exception.py](metaflow/exception.py)
- [metaflow/extension_support/__init__.py](metaflow/extension_support/__init__.py)
- [metaflow/extension_support/plugins.py](metaflow/extension_support/plugins.py)
- [metaflow/plugins/__init__.py](metaflow/plugins/__init__.py)
- [metaflow/plugins/cards/card_datastore.py](metaflow/plugins/cards/card_datastore.py)
- [metaflow/plugins/cards/card_modules/__init__.py](metaflow/plugins/cards/card_modules/__init__.py)
- [metaflow/plugins/cards/card_modules/card.py](metaflow/plugins/cards/card_modules/card.py)
- [metaflow/plugins/cards/card_modules/renderer_tools.py](metaflow/plugins/cards/card_modules/renderer_tools.py)
- [metaflow/plugins/cards/component_serializer.py](metaflow/plugins/cards/component_serializer.py)
- [metaflow/plugins/env_escape/__init__.py](metaflow/plugins/env_escape/__init__.py)
- [metaflow/util.py](metaflow/util.py)
- [metaflow/version.py](metaflow/version.py)
- [test/core/tests/task_exception.py](test/core/tests/task_exception.py)

</details>



## Purpose and Scope

Metaflow's plugin system provides an extensibility mechanism that allows core functionality to be augmented with new decorators, CLI commands, environments, and other components. Plugins are registered via descriptor lists (`*_DESC`) in `metaflow/plugins/__init__.py`, processed by `process_plugins()`, and resolved to actual classes by `resolve_plugins()`. This system supports both built-in plugins distributed with Metaflow and external extension packages.

For details on the registration, processing, and resolution internals, see page [7.1](). For the extension discovery mechanism (how third-party `metaflow_extensions` packages are found and loaded), see page [7.2]().

## Plugin Architecture Overview

The plugin system is built around a central registration and resolution mechanism that categorizes plugins by type and manages their lifecycle from discovery to runtime integration.

**Plugin Architecture Components**

```mermaid
graph TB
    subgraph "Plugin Registry"
        PluginInit["metaflow/plugins/__init__.py"]
        PluginDescLists["*_DESC Lists"]
        ProcessPlugins["process_plugins()"]
    end
    
    subgraph "Plugin Categories"
        StepDecorators["STEP_DECORATORS_DESC"]
        FlowDecorators["FLOW_DECORATORS_DESC"] 
        Environments["ENVIRONMENTS_DESC"]
        Datastores["DATASTORES_DESC"]
        MetadataProviders["METADATA_PROVIDERS_DESC"]
        CLIs["CLIS_DESC"]
    end
    
    subgraph "Plugin Processing"
        ResolvePlugins["resolve_plugins()"]
        GetPlugin["get_plugin()"]
        MergeExtensions["Extension Integration"]
    end
    
    subgraph "Runtime Integration"
        DecoratorImport["_import_plugin_decorators()"]
        CLIGeneration["CLI Command Generation"]
        EnvBootstrap["Environment Bootstrap"]
    end
    
    PluginInit --> PluginDescLists
    PluginDescLists --> StepDecorators
    PluginDescLists --> FlowDecorators
    PluginDescLists --> Environments
    PluginDescLists --> Datastores
    PluginDescLists --> MetadataProviders
    PluginDescLists --> CLIs
    
    ProcessPlugins --> ResolvePlugins
    ResolvePlugins --> GetPlugin
    GetPlugin --> MergeExtensions
    
    MergeExtensions --> DecoratorImport
    MergeExtensions --> CLIGeneration
    MergeExtensions --> EnvBootstrap
```

Sources: [metaflow/plugins/__init__.py:1-272](), [metaflow/extension_support/plugins.py:1-274]()

## Core Plugin Categories

Every plugin category has a corresponding `*_DESC` list in `metaflow/plugins/__init__.py` and an entry in the `_plugin_categories` dict in `metaflow/extension_support/plugins.py`. The `_plugin_categories` dict maps a category key to the function used to extract a plugin's name from its class (or `None` for unnamed plugins like sidecars).

| Category Key | `*_DESC` List | Name Extractor | Example Plugins |
|---|---|---|---|
| `step_decorator` | `STEP_DECORATORS_DESC` | `x.name` | `BatchDecorator`, `KubernetesDecorator`, `CondaStepDecorator` |
| `flow_decorator` | `FLOW_DECORATORS_DESC` | `x.name` | `ScheduleDecorator`, `ProjectDecorator`, `TriggerDecorator` |
| `environment` | `ENVIRONMENTS_DESC` | `x.TYPE` | `CondaEnvironment`, `PyPIEnvironment`, `UVEnvironment` |
| `datastore` | `DATASTORES_DESC` | `x.TYPE` | `S3Storage`, `LocalStorage`, `AzureStorage` |
| `dataclient` | `DATACLIENTS_DESC` | `x.TYPE` | `S3`, `Local`, `Azure` |
| `metadata_provider` | `METADATA_PROVIDERS_DESC` | `x.TYPE` | `ServiceMetadataProvider`, `LocalMetadataProvider` |
| `cli` | `CLIS_DESC` | first command name | `batch`, `kubernetes`, `card`, `argo-workflows` |
| `runner_cli` | `RUNNER_CLIS_DESC` | `x.name` | _(empty by default)_ |
| `sidecar` | `SIDECARS_DESC` | _(None)_ | `SaveLogsPeriodicallySidecar`, `MetadataHeartBeat` |
| `logging_sidecar` | `LOGGING_SIDECARS_DESC` | _(None)_ | `DebugEventLogger`, `NullEventLogger` |
| `monitor_sidecar` | `MONITOR_SIDECARS_DESC` | _(None)_ | `DebugMonitor`, `NullMonitor` |
| `secrets_provider` | `SECRETS_PROVIDERS_DESC` | `x.TYPE` | `InlineSecretsProvider`, `AwsSecretsManagerSecretsProvider` |
| `aws_client_provider` | `AWS_CLIENT_PROVIDERS_DESC` | `x.name` | `Boto3ClientProvider` |
| `gcp_client_provider` | `GCP_CLIENT_PROVIDERS_DESC` | `x.name` | `GcpDefaultClientProvider` |
| `azure_client_provider` | `AZURE_CLIENT_PROVIDERS_DESC` | `x.name` | `AzureDefaultClientProvider` |
| `deployer_impl_provider` | `DEPLOYER_IMPL_PROVIDERS_DESC` | `x.TYPE` | `ArgoWorkflowsDeployer`, `StepFunctionsDeployer` |
| `tl_plugin` | `TL_PLUGINS_DESC` | _(None)_ | `yaml_parser`, `namespaced_event_name` |

`SIDECARS`, `LOGGING_SIDECARS`, and `MONITOR_SIDECARS` are merged into a single `SIDECARS` dict at resolution time. `TL_PLUGINS` are injected into the top-level `metaflow` namespace via `_import_tl_plugins()`.

**Plugin Category to Code Entity Mapping**

```mermaid
graph LR
    subgraph "_plugin_categories [metaflow/extension_support/plugins.py:182-202]"
        StepDec["step_decorator\nx.name"]
        FlowDec["flow_decorator\nx.name"]
        Env["environment\nx.TYPE"]
        DS["datastore\nx.TYPE"]
        MP["metadata_provider\nx.TYPE"]
        CLI["cli\nfirst command"]
        SC["sidecar\nNone"]
        TL["tl_plugin\nNone"]
    end

    subgraph "STEP_DECORATORS_DESC examples [plugins/__init__.py:31-58]"
        BatchDec["BatchDecorator"]
        K8sDec["KubernetesDecorator"]
        CardDec["CardDecorator"]
    end

    subgraph "ENVIRONMENTS_DESC [plugins/__init__.py:76-80]"
        CondaEnv["CondaEnvironment"]
        PyPIEnv["PyPIEnvironment"]
        UVEnv["UVEnvironment"]
    end

    subgraph "TL_PLUGINS_DESC [plugins/__init__.py:174-180]"
        YAMLParser["yaml_parser"]
        EventName["namespaced_event_name"]
    end

    StepDec --> BatchDec
    StepDec --> K8sDec
    StepDec --> CardDec
    Env --> CondaEnv
    Env --> PyPIEnv
    Env --> UVEnv
    TL --> YAMLParser
    TL --> EventName
```

Sources: [metaflow/plugins/__init__.py:30-180](), [metaflow/extension_support/plugins.py:182-202]()

## Plugin Registration and Discovery

Each plugin is registered as a tuple `(name, class_path)` in a `*_DESC` list. Relative class paths (starting with `.`) are resolved to absolute paths by `_resolve_relative_paths()` based on the declaring package.

**Plugin Registration and Processing Flow**

```mermaid
flowchart TD
    subgraph "metaflow/plugins/__init__.py"
        DescLists["STEP_DECORATORS_DESC, FLOW_DECORATORS_DESC,\nENVIRONMENTS_DESC, DATASTORES_DESC, ..."]
        CallProcess["process_plugins(globals())"]
    end

    subgraph "metaflow/extension_support/plugins.py: process_plugins()"
        ResolveRel["_resolve_relative_paths(module_globals)\nConverts '.' paths to absolute"]
        InitEnabled["ENABLED_* = from_conf('ENABLED_*')\n_TOGGLE_* = []"]
        CorePlugins["_get_ext_plugins(module_globals, category)\nReads *_DESC from globals"]
        GetModules["get_modules('plugins')\nDiscovers extension packages"]
        ExtLoop["For each extension module:\nread TOGGLE_*, ENABLED_*, *_DESC"]
        BuildDict["Build _all_*s_dict\n{name: class_path}"]
        ResolveEnabled["Merge ENABLED_* with _TOGGLE_*"]
    end

    DescLists --> CallProcess
    CallProcess --> ResolveRel
    ResolveRel --> InitEnabled
    InitEnabled --> CorePlugins
    CorePlugins --> GetModules
    GetModules --> ExtLoop
    ExtLoop --> BuildDict
    BuildDict --> ResolveEnabled
```

After `process_plugins()` runs, the module holds `ENABLED_<CATEGORY>` (a list of active plugin names) and `_all_<category>s_dict` (a dict of all known `{name: class_path}` pairs) for every category.

Sources: [metaflow/plugins/__init__.py:182](), [metaflow/extension_support/plugins.py:9-84](), [metaflow/extension_support/plugins.py:227-273]()

## Plugin Resolution and Loading

`resolve_plugins(category)` is called at module load time (bottom of `metaflow/plugins/__init__.py`) to produce the final lists and dicts of active plugin classes.

**`resolve_plugins()` Internals**

```mermaid
flowchart TD
    subgraph "resolve_plugins(category) [plugins.py:121-168]"
        ReadEnabled["Read ENABLED_<CATEGORY>\n(list of name strings)"]
        BuildSet["Build set_of_plugins\nHandle +/- prefixes"]
        ForEach["For each name in set_of_plugins"]
        LookupPath["Look up class_path in\n_all_<category>s_dict"]
        CallGetPlugin["get_plugin(category, class_path, name)"]
        ReturnResult["Return List[class] or Dict[name, class]"]
    end

    subgraph "get_plugin(category, class_path, name) [plugins.py:96-118]"
        SplitPath["Split class_path into\nmodule path + class name"]
        ImportMod["importlib.import_module(path)"]
        GetAttr["getattr(module, cls_name)"]
        ValidateName["get_plugin_name() and\nvalidate matches expected name"]
        StoreGlobal["globals()[cls_name] = cls"]
    end

    ReadEnabled --> BuildSet
    BuildSet --> ForEach
    ForEach --> LookupPath
    LookupPath --> CallGetPlugin
    CallGetPlugin --> SplitPath
    SplitPath --> ImportMod
    ImportMod --> GetAttr
    GetAttr --> ValidateName
    ValidateName --> StoreGlobal
    StoreGlobal --> ReturnResult
```

`+name` adds a plugin; `-name` removes one. If `ENABLED_*` is `None` at startup, it is auto-populated with all discovered plugin names plus any `_TOGGLE_*` additions from extensions.

For sidecars and `tl_plugin` (where the name extractor is `None`), `resolve_plugins()` returns a `dict` instead of a list.

Sources: [metaflow/extension_support/plugins.py:96-168]()

## Plugin Configuration and Enablement

Plugin enablement is controlled by `ENABLED_<CATEGORY>` variables (read via `from_conf()` at startup) and `TOGGLE_<CATEGORY>` lists contributed by extension packages.

| Variable | Set By | Effect |
|---|---|---|
| `ENABLED_<CATEGORY>` | Config file / env var / extension override | If non-`None`, exactly this list is used; extension toggles are ignored |
| `TOGGLE_<CATEGORY>` | Extension `mfextinit_*.py` modules | Appended to auto-discovered list when `ENABLED_*` is `None` |

**Toggle syntax** (used inside `ENABLED_*` lists):
- `"name"` — enable plugin
- `"+name"` — add plugin (toggle on)
- `"-name"` — remove plugin (toggle off)

**Configuration Precedence**

```mermaid
flowchart TD
    A["from_conf('ENABLED_<CATEGORY>')"]
    B{"Is ENABLED_* non-None?"}
    C["Use ENABLED_* list as-is\n(ignores TOGGLE_ from extensions)"]
    D["Auto-populate:\nAll discovered names\n+ _TOGGLE_* from extensions"]
    E["resolve_plugins() applies\n+/- prefixes to build final set"]

    A --> B
    B -- "Yes (user/extension set it)" --> C
    B -- "No (None)" --> D
    C --> E
    D --> E
```

Sources: [metaflow/extension_support/plugins.py:14-83](), [metaflow/extension_support/plugins.py:128-139]()

## Runtime Plugin Integration

Once plugins are resolved, they are integrated into the Metaflow runtime through several mechanisms including decorator generation, CLI command registration, and environment setup.

**Plugin Runtime Integration**

```mermaid
graph LR
    subgraph "Plugin Resolution"
        ResolvedPlugins["Resolved Plugin Classes"]
        StepDecorators["STEP_DECORATORS"]
        FlowDecorators["FLOW_DECORATORS"]
        Environments["ENVIRONMENTS"]
        CLICommands["CLI Commands"]
    end
    
    subgraph "Integration Points"
        DecoratorGen["_import_plugin_decorators()<br/>metaflow/__init__.py:136"]
        CLIGen["get_plugin_cli()<br/>metaflow/plugins/__init__.py:182"]
        EnvInit["Environment.init_environment()"]
        RuntimeAccess["current.decorator_name"]
    end
    
    subgraph "User Interface"
        FlowCode["@batch<br/>@conda<br/>@kubernetes"]
        CLIUsage["metaflow batch list<br/>metaflow kubernetes logs"]
        EnvBootstrap["Environment Bootstrap"]
    end
    
    ResolvedPlugins --> StepDecorators
    ResolvedPlugins --> FlowDecorators
    ResolvedPlugins --> Environments
    ResolvedPlugins --> CLICommands
    
    StepDecorators --> DecoratorGen
    CLICommands --> CLIGen
    Environments --> EnvInit
    
    DecoratorGen --> FlowCode
    CLIGen --> CLIUsage
    EnvInit --> EnvBootstrap
    DecoratorGen --> RuntimeAccess
```

The integration process ensures that plugins are available both as importable symbols in the `metaflow` namespace and as runtime components that can be accessed through the `current` object.

Sources: [metaflow/__init__.py:134-136](), [metaflow/plugins/__init__.py:181-194](), [metaflow/plugins/__init__.py:197-219]()

---

