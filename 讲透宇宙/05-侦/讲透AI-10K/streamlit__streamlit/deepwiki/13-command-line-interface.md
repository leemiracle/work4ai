<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 13 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/__main__.py](lib/streamlit/__main__.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)

</details>



The Streamlit CLI provides the primary interface for running Streamlit applications and managing configuration. Implemented using the `click` library, the CLI handles command parsing, configuration option injection, file validation, and application bootstrapping. For configuration system details, see the Configuration System page.

## Entry Points

Streamlit can be invoked in two ways, both resulting in identical behavior:

**Direct binary execution:**
```bash
streamlit run my_app.py
```

**Module execution:**
```bash
python -m streamlit run my_app.py
```

The module execution path is handled by `lib/streamlit/__main__.py`, which calls `main(prog_name="streamlit")` to normalize the program name regardless of invocation method. This ensures consistent command paths in error messages and help text.

Sources: [lib/streamlit/__main__.py:15-20](), [lib/streamlit/web/cli.py:130-151]()

## CLI Command Hierarchy

The CLI is structured as a nested tree of Click groups and commands.

**CLI Command Structure Diagram**
```mermaid
graph TB
    Main["main()<br/>@click.group"]
    
    Run["run<br/>Run Python script"]
    Hello["hello<br/>Run demo app"]
    Help["help<br/>Show help"]
    Version["version<br/>Show version"]
    Docs["docs<br/>Open docs in browser"]
    Init["init<br/>Initialize project"]
    Skills["skills<br/>Install AI-agent skills"]
    
    ConfigGroup["config<br/>@click.group"]
    ConfigShow["show<br/>Display config"]
    
    CacheGroup["cache<br/>@click.group"]
    CacheClear["clear<br/>Clear caches"]
    
    ActivateGroup["activate<br/>@click.group"]
    ActivateReset["reset<br/>Reset credentials"]
    
    TestGroup["test<br/>@click.group<br/>(hidden)"]
    TestProgName["prog_name<br/>Assert program name"]
    
    Main --> Run
    Main --> Hello
    Main --> Help
    Main --> Version
    Main --> Docs
    Main --> Init
    Main --> Skills
    Main --> ConfigGroup
    Main --> CacheGroup
    Main --> ActivateGroup
    Main --> TestGroup
    
    ConfigGroup --> ConfigShow
    CacheGroup --> CacheClear
    ActivateGroup --> ActivateReset
    TestGroup --> TestProgName
```

Sources: [lib/streamlit/web/cli.py:130-448]()

## Configuration Options System

The `configurator_options` decorator dynamically generates CLI flags from the configuration system's `ConfigOption` template. This ensures CLI options stay synchronized with available configuration options defined in `streamlit.config`.

### configurator_options Decorator

The decorator iterates through `_config._config_options_template` in reverse order and converts each `ConfigOption` to a Click option.

**Configuration to Click Conversion Flow**
```mermaid
graph LR
    Template["_config_options_template<br/>Dict[str, ConfigOption]"]
    Decorator["@configurator_options<br/>decorator function"]
    Convert["_convert_config_option_to_click_option()<br/>Converts ConfigOption to dict"]
    CheckSensitive{"Is sensitive?"}
    SensitiveCallback["_make_sensitive_option_callback()<br/>Returns callback that exits"]
    StandardOption["Standard Click option<br/>show_envvar=True"]
    SensitiveOption["Sensitive Click option<br/>expose_value=False, hidden=True"]
    ApplyClick["Apply @click.option<br/>to function"]
    
    Template --> Decorator
    Decorator --> Convert
    Convert --> CheckSensitive
    CheckSensitive -->|Yes| SensitiveCallback
    CheckSensitive -->|No| StandardOption
    SensitiveCallback --> SensitiveOption
    SensitiveOption --> ApplyClick
    StandardOption --> ApplyClick
```

Sources: [lib/streamlit/web/cli.py:44-113]()

### ConfigOption to Click Option Mapping

The `_convert_config_option_to_click_option()` function transforms a `ConfigOption` into a dictionary suitable for `click.option`:

| ConfigOption Property | Click Option Property | Example Transformation |
|----------------------|----------------------|------------------------|
| `key` | `option` (with `--` prefix) | `"server.port"` → `"--server.port"` |
| `key` | `param` (dots to underscores) | `"server.port"` → `"server_port"` |
| `description` | `help` | Combined with deprecation text if applicable |
| `type` | `type` | `int`, `str`, `bool`, etc. |
| `env_var` | `envvar` | `"STREAMLIT_SERVER_PORT"` |
| `multiple` | `multiple` | `True` for options like `secrets.files` |

Sensitive options (e.g., `mapbox.token`, `server.cookieSecret`) are handled with `expose_value=False` and `hidden=True` to prevent accidental leakage in logs or help text. If a user attempts to set a sensitive option via CLI, a callback returned by `_make_sensitive_option_callback` will exit with an error.

Sources: [lib/streamlit/web/cli.py:44-113](), [lib/streamlit/config_option.py:101-315]()

### Environment Variable Support

Each configuration option has a corresponding environment variable. The naming convention is handled within the `ConfigOption` class:
1. Convert key to snake_case.
2. Prepend `STREAMLIT_`.
3. Convert to uppercase.

Example: `server.port` → `STREAMLIT_SERVER_PORT`.

Sources: [lib/streamlit/config_option.py:310-314]()

## Main Commands

For detailed information on specific CLI commands, see [CLI Commands & Entrypoints](#13.1).

### streamlit run

The primary command for executing Streamlit applications. It accepts a target script path, directory, or URL.

**Signature:**
```python
@main.command("run")
@configurator_options
@click.argument("target", default="streamlit_app.py", envvar="STREAMLIT_RUN_TARGET")
@click.argument("args", nargs=-1)
def main_run(target: str, args: list[str] | None = None, **kwargs: Any) -> None:
```

**Target Resolution Logic**
```mermaid
graph TD
    Target["Target argument"]
    IsURL{"is_url(target)?"}
    IsDir{"path.is_dir()?"}
    CheckExt["_check_extension_or_raise()"]
    CheckExists{"path.exists()?"}
    
    DownloadURL["Download to temp file"]
    AppendStreamlitApp["Append 'streamlit_app.py'"]
    
    MainRun["_main_run()"]
    Error["Raise BadParameter"]
    
    Target --> IsURL
    IsURL -->|Yes| CheckExt
    CheckExt --> DownloadURL
    DownloadURL --> MainRun
    
    IsURL -->|No| IsDir
    IsDir -->|Yes| AppendStreamlitApp
    AppendStreamlitApp --> CheckExists
    IsDir -->|No| CheckExt
    CheckExt --> CheckExists
    CheckExists -->|Yes| MainRun
    CheckExists -->|No| Error
```

**File Validation:**
- **Extensions:** Accepted extensions are defined as `("py", "py3")`. The `_check_extension_or_raise()` function validates the extension and provides specific error messages for common mistakes like `.doc`.
- **URLs:** If the target is a URL, `url_util.is_url()` validates the scheme. GitHub blob URLs are converted to raw URLs via `url_util.process_gitblob_url()`. The file is downloaded to a `TemporaryDirectory` before execution.

**Bootstrap Process:**
The `_main_run()` function orchestrates application startup by calling into the `bootstrap` module. For details on the server startup sequence, see [Bootstrap & Skills CLI](#13.2).

```mermaid
sequenceDiagram
    participant CLI as _main_run()
    participant Config as _config
    participant Bootstrap as bootstrap
    participant Credentials as check_credentials()
    participant Server as bootstrap.run()
    
    CLI->>Config: Set _main_script_path
    CLI->>Bootstrap: load_config_options(flag_options)
    Note over Bootstrap: Parses TOML files, env vars, CLI flags
    CLI->>Credentials: check_credentials()
    alt Headless mode or no email prompt
        Credentials->>Credentials: Print telemetry message
    else Interactive mode
        Credentials->>Credentials: Prompt for email activation
    end
    CLI->>Server: bootstrap.run(file, is_hello, args, flag_options)
    Note over Server: Starts Tornado server, Runtime singleton
```

Sources: [lib/streamlit/web/cli.py:198-309](), [lib/streamlit/web/cli.py:254-267]()

### streamlit hello

Runs the built-in demonstration application. It resolves the path to `streamlit.hello.streamlit_app` and delegates to `_main_run()`.

Sources: [lib/streamlit/web/cli.py:188-196]()

### streamlit config show

Displays all configuration options with their current values, defaults, and descriptions. It uses `_config.show_config()` which formats the output for the terminal, including source information (e.g., whether a value came from a TOML file or an environment variable).

Sources: [lib/streamlit/web/cli.py:343-351](), [lib/streamlit/config_util.py:66-189]()

### streamlit cache clear

Clears both `@st.cache_data` and `@st.cache_resource` caches. Since the full runtime is not initialized, it creates a `cache_storage_manager` to clear disk-based caches and calls `cache_resource.clear()` for in-memory caches.

Sources: [lib/streamlit/web/cli.py:320-332]()

### streamlit skills

This command is used to install AI-agent skills, which help AI coding assistants build Streamlit applications. It supports project-specific installations (default) or global installations (`--global`). For more details on the skills installation flow, see [Bootstrap & Skills CLI](#13.2).

Sources: [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md:154-171]()

## Credentials and Activation System

### Credentials Singleton

The `Credentials` class manages the user's activation state. It stores credentials in `~/.streamlit/credentials.toml` (resolved via `file_util.get_streamlit_file_path`).

Sources: [lib/streamlit/runtime/credentials.py:114-138]()

### check_credentials() Flow

Called during `streamlit run` to ensure the user has seen the telemetry notice or activated their installation.

**Activation Logic**
```mermaid
graph TD
    CheckCreds["check_credentials()"]
    FileExists{"Credential<br/>file exists?"}
    Headless{"server.headless<br/>== True?"}
    ShowPrompt{"server.showEmailPrompt<br/>== True?"}
    
    PrintTelemetry["Print telemetry message"]
    CheckActivated["_check_activated()"]
    AutoResolve["Load or activate<br/>auto_resolve=True"]
    
    Return["Return"]
    
    CheckCreds --> FileExists
    FileExists -->|No| Headless
    Headless -->|Yes| PrintTelemetry
    Headless -->|No| ShowPrompt
    ShowPrompt -->|No| PrintTelemetry
    ShowPrompt -->|Yes| CheckActivated
    PrintTelemetry --> Return
    CheckActivated --> AutoResolve
    
    FileExists -->|Yes| CheckActivated
    AutoResolve --> Return
```

In headless mode or when `server.showEmailPrompt` is false, Streamlit skips the interactive prompt and simply prints the telemetry collection notice.

Sources: [lib/streamlit/runtime/credentials.py:337-355](), [lib/streamlit/runtime/credentials.py:64-66]()

## Command-Line Utilities

### _get_command_line_as_string()

Reconstructs the full command line string from the `click` context. This is used for internal logging. It explicitly blocks the unsupported invocation path `python -m streamlit.cli`.

Sources: [lib/streamlit/web/cli.py:269-284]()

### Help and Version Commands

The `help` and `version` commands are implemented by modifying `sys.argv` and re-invoking the main Click group, delegating to Click's built-in flag handling.

Sources: [lib/streamlit/web/cli.py:153-176]()

## Testing Infrastructure

The CLI includes a hidden `test` command group used for regression testing. For example, `streamlit test prog_name` asserts that the program name is correctly identified as `streamlit test` rather than the underlying python module path.

Sources: [lib/streamlit/web/cli.py:373-403]()

---

