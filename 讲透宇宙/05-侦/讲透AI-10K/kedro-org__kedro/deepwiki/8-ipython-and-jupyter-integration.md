<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 8 IPython and Jupyter Integration · fetched 2026-11-19 -->

# IPython and Jupyter Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/startup.py](kedro/framework/startup.py)
- [kedro/ipython/__init__.py](kedro/ipython/__init__.py)
- [tests/framework/test_startup.py](tests/framework/test_startup.py)
- [tests/ipython/conftest.py](tests/ipython/conftest.py)
- [tests/ipython/dummy_function_fixtures.py](tests/ipython/dummy_function_fixtures.py)
- [tests/ipython/test_ipython.py](tests/ipython/test_ipython.py)

</details>



This page documents the IPython extension, magic commands, and Jupyter integration features that enable interactive work with Kedro projects in notebooks and shells.

For information about running Kedro's command-line interface, see [Command Line Interface](#7).

## Overview

The `kedro.ipython` module provides an IPython extension that enables interactive access to Kedro project components. The extension registers line magics and loads project components (`context`, `catalog`, `session`, `pipelines`) into the IPython namespace.

**Core IPython Extension Architecture**
```mermaid
flowchart TD
    subgraph "IPython Extension Entry Points"
        load_ipython_extension["load_ipython_extension()"]
        magic_reload_kedro["magic_reload_kedro()"]
        magic_load_node["magic_load_node()"]
    end
    
    subgraph "Core Functions"
        reload_kedro["reload_kedro()"]
        _load_node["_load_node()"]
        _find_node["_find_node()"]
        _resolve_project_path["_resolve_project_path()"]
    end
    
    subgraph "Kedro Integration"
        bootstrap_project["bootstrap_project()"]
        KedroSession["KedroSession.create()"]
        configure_project["configure_project()"]
        pipelines["pipelines registry"]
    end
    
    load_ipython_extension --> magic_reload_kedro
    load_ipython_extension --> magic_load_node
    magic_reload_kedro --> reload_kedro
    magic_load_node --> _load_node
    reload_kedro --> _resolve_project_path
    reload_kedro --> bootstrap_project
    reload_kedro --> KedroSession
    _load_node --> _find_node
    _find_node --> pipelines
```

Sources: [kedro/ipython/__init__.py:55-75](), [kedro/ipython/__init__.py:112-154]()

## Integration Methods

There are two primary ways to integrate Kedro with IPython/Jupyter environments:

### Using `kedro jupyter` Command

The `kedro jupyter notebook` (or `lab`) command launches a Jupyter environment with a custom kernel that automatically loads the Kedro IPython extension, making Kedro project components available immediately.

This method:
1. Creates a custom kernel named after your project
2. Loads the Kedro IPython extension automatically
3. Makes project variables (`catalog`, `context`, `pipelines`, `session`) available

```bash
kedro jupyter notebook  # For notebook interface
kedro jupyter lab       # For JupyterLab interface
```

### Using Kedro IPython Extension Directly

For environments where launching via Kedro commands isn't possible (like Databricks or Google Colab), you can manually load the extension:

```python
%load_ext kedro.ipython
%reload_kedro <optional_project_path>
```

This approach works in any IPython-compatible environment and requires specifying the project path if not run from within a Kedro project directory.

Sources: [kedro/ipython/__init__.py:55-75]()

## Extension Initialization Process

The `load_ipython_extension()` function serves as the main entry point for IPython extension loading. The initialization follows this sequence:

**Extension Loading Sequence**
```mermaid
sequenceDiagram
    participant IPython
    participant load_ipython_extension
    participant find_kedro_project
    participant reload_kedro
    participant bootstrap_project
    participant KedroSession
    
    IPython->>load_ipython_extension: Called by %load_ext
    load_ipython_extension->>IPython: register_magic_function(magic_reload_kedro)
    load_ipython_extension->>IPython: register_magic_function(magic_load_node)
    load_ipython_extension->>find_kedro_project: find_kedro_project(Path.cwd())
    alt Project found
        load_ipython_extension->>reload_kedro: reload_kedro()
        reload_kedro->>bootstrap_project: bootstrap_project(project_path)
        reload_kedro->>KedroSession: KedroSession.create()
        KedroSession-->>reload_kedro: session
        reload_kedro->>IPython: push(variables={context, catalog, session, pipelines})
    else Project not found
        load_ipython_extension->>IPython: logger.warning()
    end
```

The extension performs these operations:
1. Registers `magic_reload_kedro` and `magic_load_node` as line magics using `ipython.register_magic_function()`
2. Calls `find_kedro_project(Path.cwd())` to locate the project
3. If found, invokes `reload_kedro()` to initialize project components
4. If not found, logs a warning message

Sources: [kedro/ipython/__init__.py:55-75](), [kedro/ipython/__init__.py:112-154]()

## Available Magic Commands

### `%reload_kedro` Magic

The `magic_reload_kedro` function implements the `%reload_kedro` line magic that reloads the Kedro project and pushes project components into the IPython namespace.

```python
# Basic usage
%reload_kedro

# With project path
%reload_kedro /path/to/project

# With additional parameters
%reload_kedro --env=production --params=key1:value1,key2:value2 --conf-source=custom_conf
```

**Magic Implementation Details**
| Parameter | Type | Description | Argument Processing |
|-----------|------|-------------|-------------------|
| `path` | `str` | Project root path | `nargs="?"`, `default=None` |
| `--env` | `str` | Environment name | Passed to `KedroSession.create()` |
| `--params` | `dict` | Runtime parameters | Processed by `_split_params()` |
| `--conf-source` | `str` | Configuration directory | Passed to `KedroSession.create()` |

The magic uses `@magic_arguments()` decorator and `parse_argstring()` to handle command-line style arguments. It then calls `reload_kedro()` with the parsed parameters.

Sources: [kedro/ipython/__init__.py:78-110](), [kedro/framework/cli/project.py:35-36]()

### `%load_node` Magic

The `magic_load_node` function implements the `%load_node` line magic that extracts a pipeline node's code and generates debugging cells.

```python
%load_node node_name
```

**Node Loading Implementation Flow**
```mermaid
flowchart TD
    subgraph "magic_load_node Function"
        parse_argstring["parse_argstring()"]
        _load_node["_load_node()"]
        _guess_run_environment["_guess_run_environment()"]
        _create_cell_with_text["_create_cell_with_text()"]
        _print_cells["_print_cells()"]
    end
    
    subgraph "_load_node Helper Functions"
        _find_node["_find_node()"]
        _prepare_imports["_prepare_imports()"]
        _prepare_function_body["_prepare_function_body()"]
        _get_node_bound_arguments["_get_node_bound_arguments()"]
        _prepare_node_inputs["_prepare_node_inputs()"]
        _format_node_inputs_text["_format_node_inputs_text()"]
        _prepare_function_call["_prepare_function_call()"]
    end
    
    subgraph "Generated Cell Content"
        inputs_cell["catalog.load() statements"]
        imports_cell["import statements"]
        function_cell["function definition"]
        call_cell["function call"]
    end
    
    parse_argstring --> _load_node
    _load_node --> _find_node
    _load_node --> _prepare_imports
    _load_node --> _prepare_function_body
    _load_node --> _get_node_bound_arguments
    _get_node_bound_arguments --> _prepare_node_inputs
    _prepare_node_inputs --> _format_node_inputs_text
    _get_node_bound_arguments --> _prepare_function_call
    
    _format_node_inputs_text --> inputs_cell
    _prepare_imports --> imports_cell
    _prepare_function_body --> function_cell
    _prepare_function_call --> call_cell
```

The magic generates up to 4 cells:
1. **Input loading cell**: `catalog.load()` statements for node inputs
2. **Imports cell**: Import statements extracted from the node's source file
3. **Function definition cell**: The complete function body
4. **Function call cell**: A function call with properly bound arguments

Sources: [kedro/ipython/__init__.py:220-251](), [kedro/ipython/__init__.py:300-332]()

## Available Kedro Components

The `reload_kedro()` function pushes four key variables into the IPython namespace using `get_ipython().push()`:

| Variable | Type | Source | Description |
|----------|------|--------|-------------|
| `catalog` | `DataCatalog` | `context.catalog` | Dataset registry and I/O operations |
| `context` | `KedroContext` | `session.load_context()` | Project context with catalog and config |
| `pipelines` | `_ProjectPipelines` | `kedro.framework.project.pipelines` | Lazy-loaded pipeline registry |
| `session` | `KedroSession` | `KedroSession.create()` | Session orchestrating pipeline runs |

**Component Initialization and Access**
```mermaid
flowchart LR
    subgraph "reload_kedro Function"
        bootstrap_project["bootstrap_project()"]
        KedroSession_create["KedroSession.create()"]
        load_context["session.load_context()"]
        get_catalog["context.catalog"]
        get_pipelines["pipelines registry"]
        push_variables["get_ipython().push()"]
    end
    
    subgraph "IPython Namespace"
        session_var["session"]
        context_var["context"]
        catalog_var["catalog"]
        pipelines_var["pipelines"]
    end
    
    bootstrap_project --> KedroSession_create
    KedroSession_create --> load_context
    load_context --> get_catalog
    get_catalog --> push_variables
    get_pipelines --> push_variables
    
    push_variables --> session_var
    push_variables --> context_var
    push_variables --> catalog_var
    push_variables --> pipelines_var
```

### Working with Components

```python
# DataCatalog operations
catalog.list()
companies_data = catalog.load("companies")
catalog.save("companies_processed", modified_data)

# Pipeline exploration
pipelines.keys()  # Available pipeline names
pipelines["__default__"].inputs()
pipelines["__default__"].nodes

# Session-based execution
session.run()
session.run(pipeline_name="data_processing", tags=["preprocessing"])
```

Sources: [kedro/ipython/__init__.py:137-144](), [kedro/framework/project/__init__.py:38-42]()

## Debugging in Interactive Environments

Kedro's IPython integration provides several approaches for debugging pipeline nodes:

### Using the `%load_node` Magic

The `%load_node` magic is the most direct way to debug a node:

1. Identify the node that's failing
2. Load it into your notebook: `%load_node failing_node_name`
3. Run the generated cells to see the exact inputs and function behavior
4. Modify code as needed to fix issues

### Using Python Debuggers

For more complex debugging, you can use Python's built-in debugging tools:

1. Load a node with `%load_node`
2. Add the `%debug` or `%pdb` magic before running the cell with the function call
3. Step through code execution using debugger commands:

```python
# After loading a node with %load_node
%debug
function_call(input1, input2)  # This will start the debugger when run
```

For automatic debugging on errors:

```python
%pdb on  # Enable automatic debugging on exceptions
```

Common debugger commands:

| Command | Description |
|---------|-------------|
| `list` | Show current location in code |
| `p variable` | Print variable value |
| `n` | Execute next line |
| `s` | Step into function |
| `c` | Continue execution |
| `q` | Quit debugger |

Sources: [kedro/ipython/__init__.py:220-251](), [kedro/ipython/__init__.py:300-332]()

## Implementation Details

### Project Detection and Session Management

The `_resolve_project_path()` function determines the project path using multiple fallback strategies:

**Project Path Resolution Logic**
```mermaid
flowchart TD
    _resolve_project_path["_resolve_project_path()"]
    path_arg["path argument provided?"]
    local_context["local_namespace['context'] exists?"]
    find_kedro_project["find_kedro_project(Path.cwd())"]
    
    _resolve_project_path --> path_arg
    path_arg -->|Yes| resolve_path["Path(path).expanduser().resolve()"]
    path_arg -->|No| local_context
    local_context -->|Yes| context_path["local_namespace['context'].project_path"]
    local_context -->|No| find_kedro_project
    find_kedro_project --> return_path["Return discovered path or None"]
    
    resolve_path --> return_path
    context_path --> return_path
```

The `reload_kedro()` function orchestrates project initialization:

1. **Path Resolution**: Uses `_resolve_project_path()` with fallback logic
2. **Project Bootstrap**: Calls `bootstrap_project(project_path)` from `kedro.framework.startup`
3. **Module Cache Cleanup**: Removes cached modules with `_remove_cached_modules()`
4. **Session Creation**: Creates `KedroSession` with environment and parameters
5. **Variable Injection**: Pushes variables into IPython namespace using `get_ipython().push()`

### Node Loading Process

The `_load_node()` function generates debugging code through a multi-step process:

**Code Generation Pipeline**
```mermaid
flowchart TD
    subgraph "Node Analysis"
        _find_node["_find_node(node_name, pipelines)"]
        get_function["node.func"]
        _get_node_bound_arguments["_get_node_bound_arguments(node)"]
    end
    
    subgraph "Code Extraction"
        _prepare_imports["_prepare_imports(node_func)"]
        _prepare_function_body["_prepare_function_body(node_func)"]
        _prepare_node_inputs["_prepare_node_inputs(bound_args)"]
        _format_node_inputs_text["_format_node_inputs_text()"]
        _prepare_function_call["_prepare_function_call()"]
    end
    
    subgraph "Cell Generation"
        inputs_cell["Input loading cell"]
        imports_cell["Imports cell"]
        function_cell["Function definition cell"]
        call_cell["Function call cell"]
    end
    
    _find_node --> get_function
    get_function --> _get_node_bound_arguments
    get_function --> _prepare_imports
    get_function --> _prepare_function_body
    _get_node_bound_arguments --> _prepare_node_inputs
    _prepare_node_inputs --> _format_node_inputs_text
    _get_node_bound_arguments --> _prepare_function_call
    
    _format_node_inputs_text --> inputs_cell
    _prepare_imports --> imports_cell
    _prepare_function_body --> function_cell
    _prepare_function_call --> call_cell
```

The `_NodeBoundArguments` class extends `inspect.BoundArguments` to handle variable-length arguments and provides the `input_params_dict` property for generating input loading code.

Sources: [kedro/ipython/__init__.py:156-195](), [kedro/ipython/__init__.py:300-445](), [kedro/ipython/__init__.py:253-281]()

## Environment Detection and Adaptation

The `_guess_run_environment()` function detects the IPython environment to adapt cell generation behavior:

**Environment Detection Logic**
```mermaid
flowchart TD
    _guess_run_environment["_guess_run_environment()"]
    check_vscode["os.environ.get('VSCODE_PID/VSCODE_CWD')"]
    check_databricks["_is_databricks()"]
    check_jupyter["hasattr(get_ipython(), 'kernel')"]
    
    _guess_run_environment --> check_vscode
    check_vscode -->|Found| vscode_env["return 'vscode'"]
    check_vscode -->|Not Found| check_databricks
    check_databricks -->|True| databricks_env["return 'databricks'"]
    check_databricks -->|False| check_jupyter
    check_jupyter -->|True| jupyter_env["return 'jupyter'"]
    check_jupyter -->|False| ipython_env["return 'ipython'"]
```

Based on the detected environment, the `magic_load_node` function chooses the appropriate output method:

| Environment | Output Method | Implementation |
|-------------|---------------|----------------|
| `"ipython"`, `"vscode"`, `"jupyter"` | `_create_cell_with_text()` | Uses `get_ipython().set_next_input()` |
| Others (`"databricks"`, `"colab"`) | `_print_cells()` | Uses `rich.Console().print()` or `print()` |

The `_print_cells()` function uses the Rich library when available (`RICH_INSTALLED: Final = importlib.util.find_spec("rich") is not None`) to provide syntax highlighting with `rich.syntax.Syntax`.

Sources: [kedro/ipython/__init__.py:206-217](), [kedro/ipython/__init__.py:242-250](), [kedro/ipython/__init__.py:283-297]()

## Best Practices

1. **Project Path Management**: 
   - Run `%reload_kedro` with a path argument when working outside your project directory
   - For repeated use, set the path once and then use `%reload_kedro` without arguments

2. **Pipeline Exploration**:
   - Use `pipelines.keys()` to see available pipelines
   - Explore pipeline structure with `pipelines["pipeline_name"].describe()`

3. **Efficient Debugging**:
   - Use `%load_node` to isolate specific nodes
   - Enable `%pdb on` for automatic debugging of exceptions
   - Remember that `%reload_kedro` clears previous session state

4. **Environment-Specific Considerations**:
   - For VS Code: Use Kedro kernel from the kernel selector
   - For Databricks: Load extension manually with absolute project path
   - For Google Colab: Mount your project directory before loading the extension

Sources: [docs/source/notebooks_and_ipython/kedro_and_notebooks.md:402-435](https://github.com/kedro-org/kedro/blob/main/docs/source/notebooks_and_ipython/kedro_and_notebooks.md)

---

