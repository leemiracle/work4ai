<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 5 Session and Context · fetched 2026-11-19 -->

# Session and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/context/context.py](kedro/framework/context/context.py)
- [kedro/framework/hooks/specs.py](kedro/framework/hooks/specs.py)
- [kedro/framework/project/__init__.py](kedro/framework/project/__init__.py)
- [kedro/framework/session/session.py](kedro/framework/session/session.py)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py](kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py)
- [tests/framework/context/test_context.py](tests/framework/context/test_context.py)
- [tests/framework/project/test_settings.py](tests/framework/project/test_settings.py)
- [tests/framework/session/conftest.py](tests/framework/session/conftest.py)
- [tests/framework/session/test_session.py](tests/framework/session/test_session.py)
- [tests/framework/session/test_session_extension_hooks.py](tests/framework/session/test_session_extension_hooks.py)

</details>



This document covers Kedro's session and context management system, which handles project lifecycle orchestration and configuration access. The `KedroSession` manages the execution lifecycle of Kedro runs, while `KedroContext` provides access to project configuration, catalogs, and parameters.

For information about configuration loading mechanisms, see [Configuration System](#6). For details about pipeline execution strategies, see [Runner System](#4).

## Overview

Kedro's session and context system provides a two-layer architecture for project management:

- **KedroSession**: High-level orchestrator that manages the complete lifecycle of a Kedro run, including initialization, execution, and cleanup
- **KedroContext**: Configuration and resource manager that provides access to catalogs, parameters, and project settings

The session creates and manages the context, ensuring proper initialization order and resource cleanup.

### Session-Context Architecture

```mermaid
graph TB
    subgraph "Session Layer"
        A["KedroSession"] --> B["Session Store"]
        A --> C["Hook Manager"]
        A --> D["Config Loader"]
    end
    
    subgraph "Context Layer"
        E["KedroContext"] --> F["DataCatalog"]
        E --> G["Parameters"]
        E --> H["Credentials"]
    end
    
    subgraph "Configuration"
        I["settings.py"] --> J["CONTEXT_CLASS"]
        I --> K["CONFIG_LOADER_CLASS"]
        I --> L["SESSION_STORE_CLASS"]
    end
    
    A --> |"load_context()"| E
    D --> E
    C --> E
    J --> E
    K --> D
    L --> B
    
    E --> |"catalog property"| F
    E --> |"params property"| G
```

Sources: [kedro/framework/session/session.py:234-250](), [kedro/framework/context/context.py:164-206](), [kedro/framework/project/__init__.py:113-157]()

## KedroSession Lifecycle Management

The `KedroSession` class orchestrates the complete lifecycle of a Kedro project run, from initialization through execution to cleanup.

### Session Creation and Initialization

```mermaid
graph TD
    A["KedroSession.create()"] --> B["generate_timestamp()"]
    A --> C["validate_settings()"]
    A --> D["_create_hook_manager()"]
    A --> E["collect_session_data"]
    
    E --> F["project_path"]
    E --> G["session_id"]
    E --> H["CLI context"]
    E --> I["environment"]
    E --> J["runtime_params"]
    E --> K["git_info"]
    E --> L["username"]
    
    B --> G
    D --> M["Hook Registration"]
    M --> N["settings.HOOKS"]
    M --> O["plugin_entry_points"]
    
    E --> P["Session Store"]
    P --> Q["BaseSessionStore"]
```

Sources: [kedro/framework/session/session.py:131-193](), [kedro/framework/session/session.py:39-62](), [kedro/framework/session/session.py:65-71]()

### Session Run Execution

The session's `run()` method coordinates pipeline execution with comprehensive logging and hook integration:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `pipeline_name` | Name of pipeline to execute | `"__default__"` |
| `runner` | Execution strategy instance | `SequentialRunner()` |
| `tags` | Node filtering by tags | `None` |
| `node_names` | Specific nodes to run | `None` |
| `from_nodes`/`to_nodes` | Pipeline boundaries | `None` |
| `load_versions` | Dataset version constraints | `None` |

```mermaid
graph TD
    A["session.run()"] --> B["Check _run_called"]
    B --> |"if True"| C["KedroSessionError"]
    B --> |"if False"| D["load_context()"]
    
    D --> E["Get pipeline from registry"]
    E --> F["Filter pipeline"]
    F --> G["Create record_data"]
    
    G --> H["before_pipeline_run hook"]
    H --> I["runner.run()"]
    I --> |"success"| J["after_pipeline_run hook"]
    I --> |"error"| K["on_pipeline_error hook"]
    
    J --> L["Return run_result"]
    K --> M["Re-raise exception"]
    
    I --> N["Set _run_called = True"]
```

Sources: [kedro/framework/session/session.py:280-432](), [kedro/framework/session/session.py:332-337]()

## KedroContext Configuration Management

The `KedroContext` class provides centralized access to project configuration and resources, serving as the primary interface for accessing catalogs, parameters, and credentials.

### Context Initialization

```mermaid
graph LR
    A["KedroContext.__init__"] --> B["project_path"]
    A --> C["config_loader"]
    A --> D["env"]
    A --> E["package_name"]
    A --> F["hook_manager"]
    A --> G["runtime_params"]
    
    B --> H["Path normalization"]
    H --> I["_expand_full_path()"]
    
    G --> J["deepcopy()"]
    J --> K["Isolated runtime params"]
```

Sources: [kedro/framework/context/context.py:163-194](), [kedro/framework/context/context.py:144-145]()

### Resource Access Properties

The context provides lazy-loaded access to key project resources:

```mermaid
graph TD
    A["KedroContext"] --> B["catalog property"]
    A --> C["params property"]
    
    B --> D["_get_catalog()"]
    D --> E["config_loader['catalog']"]
    D --> F["_convert_paths_to_absolute_posix()"]
    D --> G["_get_config_credentials()"]
    D --> H["DataCatalog.from_config()"]
    D --> I["_get_parameters()"]
    D --> J["_validate_transcoded_datasets()"]
    D --> K["after_catalog_created hook"]
    
    C --> L["config_loader['parameters']"]
    C --> M["_update_nested_dict()"]
    M --> N["runtime_params override"]
    
    L --> |"MissingConfigException"| O["Warning + empty dict"]
```

Sources: [kedro/framework/context/context.py:196-222](), [kedro/framework/context/context.py:224-273](), [kedro/framework/context/context.py:275-305]()

### Parameter Processing

The context processes parameters into multiple formats for different use cases:

```mermaid
graph TD
    A["_get_parameters()"] --> B["self.params"]
    B --> C["parameters dict"]
    
    C --> D["params:param_name"]
    C --> E["params:nested.param"]
    
    D --> F["Full parameter objects"]
    E --> G["Individual nested values"]
    
    H["Example"] --> I["param_name = {'b': 1}"]
    I --> J["params:param_name = {'b': 1}"]
    I --> K["params:param_name.b = 1"]
```

Sources: [kedro/framework/context/context.py:275-305](), [kedro/framework/context/context.py:281-300]()

## Session-Context Integration Patterns

### Context Loading Pattern

The session creates contexts on-demand using the configured context class and passes all necessary dependencies:

```python
# In KedroSession.load_context()
context_class = settings.CONTEXT_CLASS
context = context_class(
    package_name=self._package_name,
    project_path=self._project_path,
    config_loader=config_loader,
    env=env,
    runtime_params=runtime_params,
    hook_manager=self._hook_manager,
)
```

Sources: [kedro/framework/session/session.py:234-250]()

### Configuration Loader Integration

Both session and context work with the same config loader instance, ensuring consistency:

```mermaid
graph LR
    A["KedroSession"] --> B["_get_config_loader()"]
    B --> C["CONFIG_LOADER_CLASS"]
    C --> D["OmegaConfigLoader"]
    
    A --> |"load_context()"| E["KedroContext"]
    E --> F["config_loader instance"]
    
    F --> G["catalog config"]
    F --> H["parameters config"]
    F --> I["credentials config"]
    
    D --> |"shared instance"| F
```

Sources: [kedro/framework/session/session.py:252-263](), [kedro/framework/context/context.py:239](), [kedro/framework/context/context.py:309-316]()

## Configuration and Customization

### Settings-Based Customization

The session and context system can be customized through project settings:

| Setting | Purpose | Default |
|---------|---------|---------|
| `CONTEXT_CLASS` | Custom context implementation | `KedroContext` |
| `SESSION_STORE_CLASS` | Session data persistence | `BaseSessionStore` |
| `SESSION_STORE_ARGS` | Store configuration | `{}` |
| `CONFIG_LOADER_CLASS` | Configuration loading strategy | `OmegaConfigLoader` |
| `CONFIG_LOADER_ARGS` | Loader configuration | `{"base_env": "base", "default_run_env": "local"}` |

Sources: [kedro/framework/project/__init__.py:119-141](), [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:14-46]()

### Hook Integration Points

The session and context provide multiple hook integration points for extending functionality:

```mermaid
graph TD
    A["Session Hooks"] --> B["before_pipeline_run"]
    A --> C["after_pipeline_run"]
    A --> D["on_pipeline_error"]
    
    E["Context Hooks"] --> F["after_context_created"]
    E --> G["after_catalog_created"]
    
    H["Session Run"] --> I["before_pipeline_run hook"]
    I --> J["Context Creation"]
    J --> K["after_context_created hook"]
    K --> L["Catalog Creation"]
    L --> M["after_catalog_created hook"]
    M --> N["Pipeline Execution"]
    N --> O["after_pipeline_run hook"]
```

Sources: [kedro/framework/hooks/specs.py:135-244](), [kedro/framework/hooks/specs.py:294-308](), [kedro/framework/session/session.py:405-431]()

### Error Handling and Session State

The session maintains strict state management to ensure clean execution:

- Only one `run()` call allowed per session instance
- Automatic exception logging to session store
- Context manager protocol for proper cleanup
- Session data persistence through configurable store backends

Sources: [kedro/framework/session/session.py:332-337](), [kedro/framework/session/session.py:214-223](), [kedro/framework/session/session.py:272-278](), [kedro/framework/session/session.py:195-212]()

---

