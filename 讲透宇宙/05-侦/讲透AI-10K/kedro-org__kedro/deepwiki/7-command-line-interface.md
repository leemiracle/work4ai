<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 7 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/run.feature](features/run.feature)
- [features/steps/cli_steps.py](features/steps/cli_steps.py)
- [kedro/framework/cli/cli.py](kedro/framework/cli/cli.py)
- [kedro/framework/cli/jupyter.py](kedro/framework/cli/jupyter.py)
- [kedro/framework/cli/project.py](kedro/framework/cli/project.py)
- [kedro/framework/cli/utils.py](kedro/framework/cli/utils.py)
- [tests/framework/cli/conftest.py](tests/framework/cli/conftest.py)
- [tests/framework/cli/test_cli.py](tests/framework/cli/test_cli.py)
- [tests/framework/cli/test_jupyter.py](tests/framework/cli/test_jupyter.py)
- [tests/framework/cli/test_project.py](tests/framework/cli/test_project.py)

</details>



This document covers the Kedro CLI system architecture, including command discovery, loading mechanisms, and the hierarchical structure of global and project-specific commands. The CLI serves as the primary entry point for all Kedro operations, orchestrating project management, pipeline execution, and integration with external tools.

For information about specific project commands like `kedro run`, see [Project Commands](#7.1). For pipeline management commands, see [Pipeline Management Commands](#7.2). For project creation and templates, see [Project Starters](#7.3).

## Architecture Overview

The Kedro CLI system is built around a hierarchical command structure that dynamically discovers and loads commands from plugins and built-in modules. The system distinguishes between global commands (available anywhere) and project-specific commands (only available within Kedro projects).

The main entry point is the `main()` function in [kedro/framework/cli/cli.py:254-261](), which creates a `KedroCLI` instance and delegates command execution to it.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main_func["main()"]
        find_kedro_project["find_kedro_project()"]
        KedroCLI_init["KedroCLI.__init__()"]
    end
    
    subgraph "Project Detection"
        is_kedro_project["is_kedro_project()"]
        bootstrap_project["bootstrap_project()"]
        ProjectMetadata["ProjectMetadata"]
    end
    
    subgraph "Command Groups Assembly"
        global_groups_prop["KedroCLI.global_groups"]
        project_groups_prop["KedroCLI.project_groups"]
        CommandCollection_init["CommandCollection.__init__()"]
    end
    
    subgraph "Global Commands"
        cli_info["cli (info, version)"]
        global_commands["global_commands (new, starter)"]
        global_plugins["load_entry_points('global')"]
    end
    
    subgraph "Project Commands"
        project_commands_lazy["project_commands (LazyGroup)"]
        project_plugins["load_entry_points('project')"]
        custom_cli["custom cli.py"]
    end
    
    subgraph "Lazy Command Mapping"
        lazy_run["'run': 'kedro.framework.cli.project.run'"]
        lazy_jupyter["'jupyter': 'kedro.framework.cli.jupyter.jupyter'"]
        lazy_pipeline["'pipeline': 'kedro.framework.cli.pipeline.pipeline'"]
        lazy_catalog["'catalog': 'kedro.framework.cli.catalog.catalog'"]
        lazy_package["'package': 'kedro.framework.cli.project.package'"]
        lazy_ipython["'ipython': 'kedro.framework.cli.project.ipython'"]
        lazy_registry["'registry': 'kedro.framework.cli.registry.registry'"]
    end
    
    main_func --> find_kedro_project
    find_kedro_project --> KedroCLI_init
    KedroCLI_init --> is_kedro_project
    is_kedro_project --> bootstrap_project
    bootstrap_project --> ProjectMetadata
    
    KedroCLI_init --> CommandCollection_init
    CommandCollection_init --> global_groups_prop
    CommandCollection_init --> project_groups_prop
    
    global_groups_prop --> cli_info
    global_groups_prop --> global_plugins
    global_groups_prop --> global_commands
    
    project_groups_prop --> custom_cli
    project_groups_prop --> project_plugins
    project_groups_prop --> project_commands_lazy
    
    project_commands_lazy --> lazy_run
    project_commands_lazy --> lazy_jupyter
    project_commands_lazy --> lazy_pipeline
    project_commands_lazy --> lazy_catalog
    project_commands_lazy --> lazy_package
    project_commands_lazy --> lazy_ipython
    project_commands_lazy --> lazy_registry
```

Sources: [kedro/framework/cli/cli.py:254-261](), [kedro/framework/cli/cli.py:126-141](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/utils.py:35-43]()

## Command Discovery and Loading

The CLI system uses Python entry points to discover commands from plugins and built-in modules. The `load_entry_points` function handles the discovery process, while `LazyGroup` provides lazy loading of commands to improve startup performance.

```mermaid
graph TB
    subgraph "Entry Point Groups"
        ENTRY_POINT_GROUPS["ENTRY_POINT_GROUPS"]
        global_group["'global': 'kedro.global_commands'"]
        project_group["'project': 'kedro.project_commands'"]
        init_group["'init': 'kedro.init'"]
        hooks_group["'hooks': 'kedro.hooks'"]
        cli_hooks_group["'cli_hooks': 'kedro.cli_hooks'"]
    end
    
    subgraph "Loading Process"
        _get_entry_points["_get_entry_points()"]
        _safe_load_entry_point["_safe_load_entry_point()"]
        load_entry_points["load_entry_points()"]
    end
    
    subgraph "Lazy Loading"
        LazyGroup["LazyGroup"]
        lazy_subcommands["lazy_subcommands dict"]
        _lazy_load["_lazy_load()"]
        import_module["import_module()"]
    end
    
    subgraph "Command Resolution"
        list_commands["list_commands()"]
        get_command["get_command()"]
        resolve_command["resolve_command()"]
    end
    
    ENTRY_POINT_GROUPS --> global_group
    ENTRY_POINT_GROUPS --> project_group
    ENTRY_POINT_GROUPS --> init_group
    ENTRY_POINT_GROUPS --> hooks_group
    ENTRY_POINT_GROUPS --> cli_hooks_group
    
    global_group --> _get_entry_points
    project_group --> _get_entry_points
    _get_entry_points --> _safe_load_entry_point
    _safe_load_entry_point --> load_entry_points
    
    lazy_subcommands --> LazyGroup
    LazyGroup --> list_commands
    LazyGroup --> get_command
    get_command --> _lazy_load
    _lazy_load --> import_module
    
    resolve_command --> get_command
```

Sources: [kedro/framework/cli/utils.py:355-374](), [kedro/framework/cli/utils.py:510-547](), [kedro/framework/cli/utils.py:332-336]()

## Command Groups Structure

The CLI organizes commands into two main categories: global commands and project-specific commands. Each category can contain multiple command groups from different sources.

| Command Type | Description | Entry Point Group | Available When | Examples |
|--------------|-------------|------------------|----------------|----------|
| Global Commands | Available everywhere | `kedro.global_commands` | Always | `info`, `version`, `new`, `starter` |
| Project Commands | Require Kedro project | `kedro.project_commands` | Inside project directory | `run`, `jupyter`, `package`, `pipeline` |
| Init Hooks | Initialization hooks | `kedro.init` | At startup | Plugin initialization |
| CLI Hooks | Command lifecycle hooks | `kedro.cli_hooks` | During command execution | Pre/post command hooks |

### Command Resolution Hierarchy

The `KedroCLI` class manages command resolution through a specific hierarchy where later sources override earlier ones:

```mermaid
graph TB
    subgraph "Global Commands Hierarchy"
        cli_group["cli (info, version)"]
        global_entry_points["load_entry_points('global')"]
        global_commands_group["global_commands (new, starter)"]
    end
    
    subgraph "Project Commands Hierarchy"
        project_commands_builtin["project_commands (built-in)"]
        project_entry_points["load_entry_points('project')"] 
        custom_cli_py["custom cli.py"]
    end
    
    subgraph "LazyGroup Commands"
        lazy_subcommands_dict["`lazy_subcommands = {`<br/>`'registry': 'kedro.framework.cli.registry.registry',`<br/>`'catalog': 'kedro.framework.cli.catalog.catalog',`<br/>`'ipython': 'kedro.framework.cli.project.ipython',`<br/>`'run': 'kedro.framework.cli.project.run',`<br/>`'package': 'kedro.framework.cli.project.package',`<br/>`'jupyter': 'kedro.framework.cli.jupyter.jupyter',`<br/>`'pipeline': 'kedro.framework.cli.pipeline.pipeline'`<br/>`}`"]
    end
    
    subgraph "Override Priority"
        override_arrow1["Lower Priority"]
        override_arrow2["Higher Priority"]
    end
    
    cli_group --> global_entry_points
    global_entry_points --> global_commands_group
    
    project_commands_builtin --> project_entry_points
    project_entry_points --> custom_cli_py
    
    project_commands_builtin --> lazy_subcommands_dict
    
    override_arrow1 --> override_arrow2
```

### Project Command Loading Logic

The project command loading follows this decision tree in [kedro/framework/cli/cli.py:229-251]():

```mermaid
flowchart TD
    check_metadata["self._metadata exists?"]
    return_empty["return []"]
    load_plugins["plugins = load_entry_points('project')"]
    try_import["try: import {package_name}.cli"]
    import_success["Import successful?"]
    has_cli_attr["hasattr(project_cli, 'cli')?"]
    raise_error["raise KedroCliError"]
    return_with_custom["return [user_defined, *plugins, project_commands]"]
    return_without_custom["return [*plugins, project_commands]"]
    
    check_metadata -->|No| return_empty
    check_metadata -->|Yes| load_plugins
    load_plugins --> try_import
    try_import --> import_success
    import_success -->|No (ModuleNotFoundError)| return_without_custom
    import_success -->|Yes| has_cli_attr
    has_cli_attr -->|No| raise_error
    has_cli_attr -->|Yes| return_with_custom
```

Sources: [kedro/framework/cli/cli.py:213-251](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/cli.py:131-135]()

## Key Components and Responsibilities

### KedroCLI Class

The `KedroCLI` class extends `CommandCollection` and serves as the main orchestrator for command discovery and execution.

**Key Methods:**
- `__init__`: Initializes project metadata and CLI hook manager
- `global_groups`: Returns global command groups from plugins and built-ins
- `project_groups`: Returns project command groups based on project detection
- `main`: Handles command execution with hook integration

### CommandCollection Class

The `CommandCollection` class merges multiple command groups and provides command resolution with suggestion capabilities.

**Key Features:**
- Merges commands from multiple sources with precedence rules
- Provides command suggestions for typos using `difflib.get_close_matches`
- Handles help text aggregation from multiple sources
- Supports grouped command display

### LazyGroup Class

The `LazyGroup` class provides lazy loading of commands to improve CLI startup performance by only importing command modules when they are actually invoked.

**Key Methods and Attributes:**
- `lazy_subcommands`: Dictionary mapping command names to import paths
- `_lazy_load()`: Dynamically imports and returns command objects  
- `list_commands()`: Lists both regular and lazy commands
- `get_command()`: Resolves commands with lazy loading support

```mermaid
graph TB
    subgraph "LazyGroup Initialization"
        LazyGroup_init["LazyGroup.__init__()"]
        lazy_subcommands_param["lazy_subcommands parameter"]
        store_mapping["self.lazy_subcommands = lazy_subcommands"]
    end
    
    subgraph "Command Discovery"
        list_commands_call["list_commands(ctx)"]
        base_commands["base = super().list_commands(ctx)"]
        lazy_keys["lazy = sorted(self.lazy_subcommands.keys())"]
        return_combined["return base + lazy"]
    end
    
    subgraph "Command Resolution"
        get_command_call["get_command(ctx, cmd_name)"]
        check_lazy["cmd_name in self.lazy_subcommands?"]
        _lazy_load_call["self._lazy_load(cmd_name)"]
        super_get_command["super().get_command(ctx, cmd_name)"]
    end
    
    subgraph "Lazy Loading Process"
        import_path_lookup["import_path = self.lazy_subcommands[cmd_name]"]
        rsplit_call["modname, cmd_object_name = import_path.rsplit('.', 1)"]
        import_module_call["mod = import_module(modname)"]
        getattr_call["cmd_object = getattr(mod, cmd_object_name)"]
        return_object["return cmd_object"]
    end
    
    LazyGroup_init --> lazy_subcommands_param
    lazy_subcommands_param --> store_mapping
    
    list_commands_call --> base_commands
    list_commands_call --> lazy_keys
    base_commands --> return_combined
    lazy_keys --> return_combined
    
    get_command_call --> check_lazy
    check_lazy -->|Yes| _lazy_load_call
    check_lazy -->|No| super_get_command
    
    _lazy_load_call --> import_path_lookup
    import_path_lookup --> rsplit_call
    rsplit_call --> import_module_call
    import_module_call --> getattr_call
    getattr_call --> return_object
```

### Actual Lazy Commands Mapping

The project commands `LazyGroup` in [kedro/framework/cli/cli.py:89-104]() defines these lazy command mappings:

| Command | Module Path | Function/Object |
|---------|-------------|-----------------|
| `registry` | `kedro.framework.cli.registry` | `registry` |
| `catalog` | `kedro.framework.cli.catalog` | `catalog` |
| `ipython` | `kedro.framework.cli.project` | `ipython` |
| `run` | `kedro.framework.cli.project` | `run` |
| `package` | `kedro.framework.cli.project` | `package` |
| `jupyter` | `kedro.framework.cli.jupyter` | `jupyter` |
| `pipeline` | `kedro.framework.cli.pipeline` | `pipeline` |

Sources: [kedro/framework/cli/utils.py:510-547](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/utils.py:526-546]()

## Plugin System Integration

The CLI system integrates with Kedro's plugin architecture through entry points, allowing plugins to register commands and hooks.

### Entry Point Groups

The `ENTRY_POINT_GROUPS` constant defines the available entry point groups:

```python
ENTRY_POINT_GROUPS = {
    "global": "kedro.global_commands",
    "project": "kedro.project_commands", 
    "init": "kedro.init",
    "line_magic": "kedro.line_magic",
    "hooks": "kedro.hooks",
    "cli_hooks": "kedro.cli_hooks",
    "starters": "kedro.starters",
}
```

### Plugin Command Discovery

The `load_entry_points` function discovers and loads commands from plugins:

1. **Discovery**: Uses `importlib_metadata.entry_points()` to find registered entry points
2. **Loading**: Safely loads each entry point using `_safe_load_entry_point`
3. **Error Handling**: Logs warnings for failed entry points without stopping execution
4. **Integration**: Returns loaded command groups for integration with the CLI

### CLI Hooks

The CLI system supports hooks for command lifecycle events through the `_cli_hook_manager` in [kedro/framework/cli/cli.py:135]():

- `before_command_run`: Called before any command execution
- `after_command_run`: Called after command completion with exit code

```mermaid
graph TB
    subgraph "Hook Manager Setup"
        KedroCLI_init["KedroCLI.__init__()"]
        get_cli_hook_manager["get_cli_hook_manager()"]
        cli_hook_manager_attr["self._cli_hook_manager"]
    end
    
    subgraph "Command Execution Flow"
        main_method["KedroCLI.main()"]
        parse_sys_argv["args = sys.argv[1:] if args is None else list(args)"]
        before_hook_call["self._cli_hook_manager.hook.before_command_run()"]
        try_block["try: super().main()"]
        catch_SystemExit["except SystemExit as exc"]
        catch_Exception["except Exception"]
        after_hook_success["hook.after_command_run(exit_code=exc.code)"]
        after_hook_error["hook.after_command_run(exit_code=1)"]
    end
    
    subgraph "Hook Parameters"
        project_metadata_param["project_metadata=self._metadata"]
        command_args_param["command_args=args"]
        exit_code_param["exit_code=exc.code or 1"]
    end
    
    subgraph "Hook Implementations"
        before_command_run_spec["before_command_run(project_metadata, command_args)"]
        after_command_run_spec["after_command_run(project_metadata, command_args, exit_code)"]
    end
    
    KedroCLI_init --> get_cli_hook_manager
    get_cli_hook_manager --> cli_hook_manager_attr
    
    main_method --> parse_sys_argv
    parse_sys_argv --> before_hook_call
    before_hook_call --> try_block
    try_block --> catch_SystemExit
    try_block --> catch_Exception
    catch_SystemExit --> after_hook_success
    catch_Exception --> after_hook_error
    
    before_hook_call --> project_metadata_param
    before_hook_call --> command_args_param
    after_hook_success --> project_metadata_param
    after_hook_success --> command_args_param
    after_hook_success --> exit_code_param
    
    before_hook_call --> before_command_run_spec
    after_hook_success --> after_command_run_spec
    after_hook_error --> after_command_run_spec
```

### Hook Entry Points

Plugins can register CLI hooks using the `kedro.cli_hooks` entry point group defined in [kedro/framework/cli/utils.py:41]():

```python
ENTRY_POINT_GROUPS = {
    # ...
    "cli_hooks": "kedro.cli_hooks",
    # ...
}
```

Sources: [kedro/framework/cli/cli.py:142-211](), [kedro/framework/cli/cli.py:135](), [kedro/framework/cli/utils.py:35-43]()

## Error Handling and User Experience

The CLI system provides comprehensive error handling and user experience features:

### Command Suggestions

The `CommandCollection.resolve_command` method provides suggestions for mistyped commands using `difflib.get_close_matches`:

- **Threshold**: Uses `CUTOFF = 0.5` similarity threshold
- **Limit**: Shows up to `MAX_SUGGESTIONS = 3` suggestions
- **Formatting**: Differentiates between single and multiple suggestions

### Project Detection and Error Messages

The CLI provides helpful messages when project-specific commands are run outside of Kedro projects. The error handling logic is in [kedro/framework/cli/cli.py:177-206]():

- **Detection**: Uses `is_kedro_project()` to check for `pyproject.toml`
- **Error Pattern**: Catches `"click.exceptions.UsageError: No such command"` in traceback
- **Conditional Display**: Only shows project warning when no project groups are available
- **Messaging**: Shows clear error messages with hints about missing files
- **Guidance**: Suggests checking for `pyproject.toml` in current directory

```mermaid
graph TB
    subgraph "Error Detection"
        catch_SystemExit["except SystemExit as exc"]
        catch_exception_check["catch_exception = 'click.exceptions.UsageError: No such command'"]
        traceback_check["catch_exception in traceback.format_exc()"]
        project_groups_check["not self.project_groups"]
    end
    
    subgraph "Error Message Assembly"
        warn_message["warn = 'Kedro project not found in this directory.'"]
        result_message["result = 'Project specific commands such as run or jupyter...'"]
        hint_message["hint = 'Hint: Kedro is looking for pyproject.toml...'"]
        click_echo["click.echo(message + hint)"]
    end
    
    subgraph "Styled Output"
        orange_style["fg=ORANGE, bold=True"]
        cyan_style["fg='cyan'"]
        magenta_style["fg='magenta'"]
        bright_black_style["fg=BRIGHT_BLACK"]
    end
    
    catch_SystemExit --> catch_exception_check
    catch_exception_check --> traceback_check
    traceback_check --> project_groups_check
    project_groups_check --> warn_message
    
    warn_message --> orange_style
    result_message --> cyan_style
    hint_message --> magenta_style
    hint_message --> bright_black_style
    
    warn_message --> click_echo
    result_message --> click_echo
    hint_message --> click_echo
```

Sources: [kedro/framework/cli/cli.py:177-206](), [kedro/framework/cli/cli.py:133-134](), [kedro/utils.py]()

### Error Classes

The `KedroCliError` class provides structured error handling:

- **Verbose Mode**: Controlled by `--verbose` flag
- **Stack Traces**: Shows full traces in verbose mode
- **Formatted Output**: Provides clean error messages in normal mode
- **Color Coding**: Uses click styling for better visibility

Sources: [kedro/framework/cli/utils.py:91-106](), [kedro/framework/cli/utils.py:228-260](), [kedro/framework/cli/cli.py:177-206]()

---

