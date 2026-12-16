<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 9 Extension Points and Hooks · fetched 2026-11-19 -->

# Extension Points and Hooks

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



Extension Points and Hooks provide Kedro's mechanism for extending functionality at specific points in the execution lifecycle without modifying core code. This page explains how hooks are defined, implemented, and registered within a Kedro project.

For implementation examples, see [Common use cases](#7).

## Hook System Architecture

Kedro's hook system is built on [pytest's pluggy](https://pluggy.readthedocs.io/en/latest/) library, which provides a robust plugin framework. The system consists of hook specifications (extension points) defined by Kedro, and hook implementations (plugins) created by users.

```mermaid
graph TD
    subgraph "Hook System Components"
        Specs["Hook Specifications"]
        Impl["Hook Implementations"]
        Manager["Hook Manager"]
        Registry["Hook Registry"]
    end
    
    subgraph "Code Entities"
        Specs --> SpecsClass["kedro.framework.hooks.specs.py"]
        Impl --> UserHooks["<package_name>.hooks.py"]
        Manager --> CreateHookManager["_create_hook_manager()"]
        Registry --> Settings["HOOKS in settings.py"]
        Registry --> EntryPoints["kedro.hooks entry points"]
    end
    
    Manager --> Specs
    Impl --> Specs
    Registry --> Impl
    Manager --> Registry
```

Sources: [kedro/framework/hooks/specs.py:1-311](), [kedro/framework/session/session.py:122-125]()

## Hook Specifications

Kedro defines hook specifications that represent points in the execution lifecycle where custom behavior can be injected. These are organized into five namespaces:

| Namespace | Description | Execution Point |
|-----------|-------------|----------------|
| `KedroContextSpecs` | Hooks for `KedroContext` lifecycle | After context creation |
| `DataCatalogSpecs` | Hooks for `DataCatalog` lifecycle | After catalog creation |
| `PipelineSpecs` | Hooks for `Pipeline` lifecycle | Before/after pipeline run, on error |
| `NodeSpecs` | Hooks for `Node` lifecycle | Before/after node run, on error |
| `DatasetSpecs` | Hooks for dataset operations | Before/after dataset load/save |

Below is a complete diagram of all available hook specifications and when they execute:

```mermaid
graph TD
    subgraph "KedroSession Lifecycle"
        Session["KedroSession.create()"] --> Context["load_context()"]
        Context --> Catalog["_get_catalog()"]
        Context --> Run["session.run()"]
        Run --> Pipeline["pipeline execution"]
        Pipeline --> Node["node execution"]
        Node --> Dataset["dataset operations"]
    end
    
    subgraph "Hook Specifications"
        H1["after_context_created"] --> Context
        H2["after_catalog_created"] --> Catalog
        H3["before_pipeline_run"] --> Pipeline
        H4["after_pipeline_run"] --> Pipeline
        H5["on_pipeline_error"] --> Pipeline
        H6["before_node_run"] --> Node
        H7["after_node_run"] --> Node
        H8["on_node_error"] --> Node
        H9["before_dataset_loaded"] --> Dataset
        H10["after_dataset_loaded"] --> Dataset
        H11["before_dataset_saved"] --> Dataset
        H12["after_dataset_saved"] --> Dataset
    end
```

Sources: [kedro/framework/hooks/specs.py:19-312](), [kedro/framework/session/session.py:282-418]()

### Hook Specification Details

Let's look more closely at each hook specification:

#### Context Hooks
- `after_context_created(self, context)`: Called after `KedroContext` is created.

#### Catalog Hooks
- `after_catalog_created(self, catalog, conf_catalog, conf_creds, feed_dict, save_version, load_versions)`: Called after `DataCatalog` is created.

#### Pipeline Hooks
- `before_pipeline_run(self, run_params, pipeline, catalog)`: Called before pipeline execution.
- `after_pipeline_run(self, run_params, run_result, pipeline, catalog)`: Called after pipeline execution.
- `on_pipeline_error(self, error, run_params, pipeline, catalog)`: Called when pipeline execution errors.

#### Node Hooks
- `before_node_run(self, node, catalog, inputs, is_async, session_id)`: Called before node execution.
- `after_node_run(self, node, catalog, inputs, outputs, is_async, session_id)`: Called after node execution.
- `on_node_error(self, error, node, catalog, inputs, is_async, session_id)`: Called when node execution errors.

#### Dataset Hooks
- `before_dataset_loaded(self, dataset_name, node)`: Called before dataset loading.
- `after_dataset_loaded(self, dataset_name, data, node)`: Called after dataset loading.
- `before_dataset_saved(self, dataset_name, data, node)`: Called before dataset saving.
- `after_dataset_saved(self, dataset_name, data, node)`: Called after dataset saving.

Sources: [kedro/framework/hooks/specs.py:19-311]()

## Creating Hook Implementations

To implement hooks, create a class with methods that match the hook specification names and decorate them with the `@hook_impl` decorator:

```python
# src/<package_name>/hooks.py
from kedro.framework.hooks import hook_impl
from kedro.pipeline.node import Node

class ProjectHooks:
    @hook_impl
    def before_node_run(self, node: Node) -> None:
        print(f"About to run node: {node.name}")
        
    @hook_impl
    def after_node_run(self, node: Node, outputs: dict) -> None:
        print(f"Completed node: {node.name}")
```

A single hook implementation doesn't need to implement all specification methods - it can implement any subset needed for your use case.

Sources: [docs/source/hooks/introduction.md:54-98]()

## Hook Registration

Hooks must be registered with Kedro to be called during execution. There are two ways to register hooks:

### Project-Level Registration

Register hooks in your project's `settings.py` file:

```python
# src/<package_name>/settings.py
from <package_name>.hooks import ProjectHooks

HOOKS = (ProjectHooks(),)
```

The `HOOKS` variable takes a tuple of hook implementation instances. When a `KedroSession` is created, these hooks are registered with the hook manager.

Sources: [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:5-9](), [kedro/framework/session/session.py:122-124]()

### Plugin-Level Registration

For Kedro plugins, hooks can be registered via entry points in the plugin's `setup.py`:

```python
setup(
    name="kedro-myplugin",
    entry_points={"kedro.hooks": ["myplugin = kedro_myplugin.hooks:hooks"]},
)
```

When a `KedroSession` is created, it automatically discovers and registers hooks from plugins.

Sources: [docs/source/hooks/introduction.md:121-134](), [kedro/framework/session/session.py:124]()

## Hook Execution

The following sequence diagram shows the execution flow and when hooks are invoked during a Kedro pipeline run:

```mermaid
sequenceDiagram
    participant User
    participant KSession as "KedroSession"
    participant KContext as "KedroContext"
    participant KCatalog as "DataCatalog"
    participant Pipeline
    participant Node
    
    User->>KSession: create()
    KSession->>KContext: load_context()
    Note over KContext: after_context_created
    KContext->>KCatalog: _get_catalog()
    Note over KCatalog: after_catalog_created
    
    User->>KSession: run()
    Note over KSession: before_pipeline_run
    
    loop For each node in pipeline
        Note over Node: before_node_run
        
        loop For each input dataset
            Note over KCatalog: before_dataset_loaded
            Node->>KCatalog: load(dataset_name)
            KCatalog-->>Node: data
            Note over KCatalog: after_dataset_loaded
        end
        
        Node->>Node: execute node function
        
        loop For each output dataset
            Note over KCatalog: before_dataset_saved
            Node->>KCatalog: save(dataset_name, data)
            Note over KCatalog: after_dataset_saved
        end
        
        Note over Node: after_node_run
    end
    
    Note over KSession: after_pipeline_run
```

Sources: [kedro/framework/session/session.py:282-418](), [kedro/framework/context/context.py:245-262]()

## Hook Execution Order

Hooks are executed in LIFO (Last-In-First-Out) order, which means the hook implementations registered last will be executed first.

The registration order is:
1. Plugin hooks (in alphabetical order of plugin names)
2. Project hooks (in the order specified in `HOOKS` in settings.py, but in reverse)

You can control execution order using the `tryfirst` and `trylast` arguments:

```python
@hook_impl(tryfirst=True)
def before_node_run(self, node: Node) -> None:
    """This hook will try to run before other hooks."""
    pass
```

Sources: [docs/source/hooks/introduction.md:138-146]()

## Disabling Plugin Hooks

You can disable hooks from specific plugins using the `DISABLE_HOOKS_FOR_PLUGINS` setting:

```python
# src/<package_name>/settings.py
DISABLE_HOOKS_FOR_PLUGINS = ("kedro-viz",)
```

This prevents hooks from the specified plugins from being registered, even if the plugin is installed.

Sources: [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:11-12](), [kedro/framework/session/session.py:124]()

## Implementation in the Kedro Framework

Let's look at how hooks are implemented within Kedro's framework:

```mermaid
graph TD
    subgraph "Kedro Session Creation"
        SC["KedroSession.create()"] --> Init["__init__(...)"]
        Init --> CreateHM["_create_hook_manager()"]
        CreateHM --> RegHooks["_register_hooks(hook_manager, settings.HOOKS)"]
        RegHooks --> RegEP["_register_hooks_entry_points(...)"]
    end
    
    subgraph "Kedro Session Execution"
        Run["session.run()"] --> BPR["hook_manager.hook.before_pipeline_run()"]
        BPR --> RunPipeline["runner.run(pipeline, catalog, hook_manager, session_id)"]
        RunPipeline --> APR["hook_manager.hook.after_pipeline_run()"]
        RunPipeline -- error --> OPE["hook_manager.hook.on_pipeline_error()"]
    end
```

In `KedroSession.__init__`, hooks are registered from both settings and entry points:

```python
hook_manager = _create_hook_manager()
_register_hooks(hook_manager, settings.HOOKS)
_register_hooks_entry_points(hook_manager, settings.DISABLE_HOOKS_FOR_PLUGINS)
self._hook_manager = hook_manager
```

During `session.run()`, hooks are invoked at appropriate points:

```python
hook_manager.hook.before_pipeline_run(
    run_params=record_data, pipeline=filtered_pipeline, catalog=catalog
)
try:
    run_result = runner.run(filtered_pipeline, catalog, hook_manager, session_id)
    self._run_called = True
except Exception as error:
    hook_manager.hook.on_pipeline_error(
        error=error, run_params=record_data, pipeline=filtered_pipeline, catalog=catalog,
    )
    raise
    
hook_manager.hook.after_pipeline_run(
    run_params=record_data, run_result=run_result, 
    pipeline=filtered_pipeline, catalog=catalog,
)
```

Sources: [kedro/framework/session/session.py:122-125](), [kedro/framework/session/session.py:395-417]()

## Common Use Cases

Here are some of the most common use cases for hooks:

1. **Logging and Monitoring**: Track execution time, memory usage, or log node inputs/outputs.
2. **Data Validation**: Validate datasets before or after they are loaded or saved.
3. **Credential Management**: Load credentials from external sources like cloud key vaults.
4. **Debugging**: Set up post-mortem debugging when nodes or pipelines fail.
5. **Metrics Collection**: Collect metrics about pipeline execution for monitoring.

For more details and examples, see the [common use cases documentation](../hooks/common_use_cases.md).

Sources: [docs/source/hooks/common_use_cases.md:3-290](), [docs/source/hooks/examples.md:1-291]()

## Summary

Kedro's Extension Points and Hooks system provides a powerful mechanism for extending the framework's functionality at key points in the execution lifecycle. By implementing hooks, you can add custom behavior without modifying Kedro's core code.

Key points:
- Hooks are defined as specifications in `kedro.framework.hooks.specs`
- Hook implementations are created with the `@hook_impl` decorator
- Hooks can be registered in project settings or via plugin entry points
- Hooks execute in LIFO order, with control via `tryfirst` and `trylast`
- Hooks can be disabled for specific plugins

This extensibility mechanism is central to Kedro's design, allowing both core framework extension and project-specific customization.

Sources: [kedro/framework/hooks/specs.py:1-311](), [kedro/framework/session/session.py:105-129](), [docs/source/hooks/introduction.md:1-153]()

---

