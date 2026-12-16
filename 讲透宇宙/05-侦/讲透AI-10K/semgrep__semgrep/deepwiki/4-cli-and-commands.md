<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 4 CLI and Commands · fetched 2026-11-19 -->

# CLI and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



This page provides an overview of Semgrep's command-line interface (CLI) architecture, the available commands, their implementation, and execution flow. It covers the structure of the CLI, how commands are dispatched, and the capability-based security model that underpins Semgrep's command execution.

For information about specific commands like `scan`, `ci`, or `test`, see their dedicated wiki pages ([Scan Command](#3.1), [CI Command](#3.2), [Test Command](#3.3)).

## CLI Architecture Overview

Semgrep has a dual-frontend design with both Python and OCaml implementations. The system is undergoing a gradual migration from the Python implementation (`pysemgrep`) to OCaml (`osemgrep`) for better performance and type safety.

```mermaid
flowchart TD
    User(["User"]) -- "semgrep [command]" --> EntryPoint["CLI Entry Point\nentrypoint.py"]
    EntryPoint --> Experimental{"--experimental\nflag?"}
    Experimental -- "Yes" --> OCamlFrontend["OCaml Frontend\n(osemgrep)"]
    Experimental -- "No" --> Legacy{"--legacy\nflag?"}
    Legacy -- "Yes" --> PythonFrontend["Python Frontend\n(pysemgrep)"]
    Legacy -- "No" --> OCamlFrontend
    
    OCamlFrontend --> CommandSupported{"Command\nSupported?"}
    CommandSupported -- "Yes" --> ExecuteCommand["Execute Command\nin OCaml"]
    CommandSupported -- "No" --> Fallback["Fallback to pysemgrep"]
    
    ExecuteCommand --> Results["Results Processing"]
    Fallback --> Results
    PythonFrontend --> Results
    
    Results --> OutputFormatters["Output Formatters"]
    OutputFormatters --> TextOutput["Text Output"]
    OutputFormatters --> JSONOutput["JSON Output"]
    OutputFormatters --> SARIFOutput["SARIF Output"]
```

Sources: [cli/src/semgrep/console_scripts/entrypoint.py:146-158](), [src/osemgrep/cli/CLI.ml:116-221]()

## Command Structure and Dispatch

Semgrep follows a subcommand-based CLI structure. When a command is entered, the CLI determines which subcommand to execute and dispatches to the appropriate handler.

```mermaid
flowchart TD
    CLI["CLI.main"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> SubcommandCheck{"Known\nSubcommand?"}
    SubcommandCheck -- "Yes" --> Dispatch["Dispatch to Subcommand"]
    SubcommandCheck -- "No" --> DefaultCommand["Use Default Command\n(scan)"]
    DefaultCommand --> Dispatch
    
    Dispatch --> ScanCmd["scan_subcommand.main"]
    Dispatch --> CICmd["ci_subcommand.main"]
    Dispatch --> LoginCmd["login_subcommand.main"]
    Dispatch --> LogoutCmd["logout_subcommand.main"]
    Dispatch --> LSPCmd["lsp_subcommand.main"]
    Dispatch --> TestCmd["test_subcommand.main"]
    Dispatch --> ShowCmd["show_subcommand.main"]
    Dispatch --> ValidateCmd["validate_subcommand.main"]
    Dispatch --> InstallProCmd["install_semgrep_pro_subcommand.main"]
    Dispatch --> InstallCICmd["install_ci_subcommand.main"]
    Dispatch --> PublishCmd["publish (Pro only)"]
    
    Dispatch --> Experimental{"Experimental\n& Unsupported?"}
    Experimental -- "Yes" --> Error["Abort with error"]
    Experimental -- "No" --> FallbackToPython["Fallback to pysemgrep"]
```

Sources: [src/osemgrep/cli/CLI.ml:122-136](), [src/osemgrep/cli/CLI.ml:138-221]()

### Available Commands

Semgrep includes the following commands:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `scan` | Main scanning functionality for finding patterns in code | OCaml with Python fallback |
| `ci` | CI-specific functionality, with reporting to Semgrep App | OCaml with Python fallback |
| `login` | Authenticate with Semgrep App | OCaml (requires `--experimental`) |
| `logout` | End authentication session | OCaml |
| `lsp` | Language Server Protocol functionality | OCaml |
| `test` | Validate rules against test cases | OCaml |
| `show` | Display information about rules and patterns | OCaml |
| `validate` | Validate rule configurations | OCaml |
| `install-semgrep-pro` | Install Semgrep Pro capabilities | OCaml |
| `install-ci` | Install CI integration | OCaml |
| `publish` | Publish findings (Pro only) | Hook-based (Pro feature) |

Sources: [src/osemgrep/cli/CLI.ml:122-136](), [src/osemgrep/cli/CLI.ml:190-212]()

## Command Execution Flow

When you run Semgrep from the command line, the following sequence occurs:

1. The entry point script (`entrypoint.py`) determines whether to use OCaml or Python implementation
2. The main implementation (`CLI.ml` for OCaml) parses arguments and determines the subcommand
3. The appropriate subcommand handler is called with the necessary capabilities
4. The command executes and generates results
5. Results are formatted according to the specified output format
6. An exit code is returned based on the execution outcome

```mermaid
sequenceDiagram
    participant User
    participant Entry as "entrypoint.py"
    participant CLI as "CLI.ml"
    participant Dispatch as "dispatch_subcommand"
    participant Command as "Specific Command"
    participant Engine as "Semgrep Core Engine"
    participant Output as "Output Formatter"
    
    User->>Entry: semgrep command
    Entry->>CLI: main(argv)
    CLI->>CLI: setup logging/metrics
    CLI->>Dispatch: dispatch_subcommand
    Dispatch->>Dispatch: identify subcommand
    Dispatch->>Command: command.main(caps, argv)
    Command->>Engine: execute core functionality
    Engine->>Command: return results
    Command->>Output: format results
    Output->>User: display output
    Command->>CLI: return exit_code
    CLI->>Entry: return exit_code
    Entry->>User: exit with code
```

Sources: [src/osemgrep/cli/CLI.ml:269-338](), [cli/src/semgrep/console_scripts/entrypoint.py:146-257]()

## Capability-Based Security

Semgrep uses a capability-based security model to control what operations commands can perform. This model ensures that commands only have access to the resources they explicitly need.

```mermaid
flowchart TD
    subgraph "CLI Capabilities"
        Caps["capabilities type\n(CLI.caps)"] --- Stdout["Cap.stdout\nStandard output access"]
        Caps --- Network["Cap.network\nNetwork access"]
        Caps --- Exec["Cap.exec\nCommand execution"]
        Caps --- Random["Cap.random\nRandom number generation"]
        Caps --- Signal["Cap.signal\nSignal handling"]
        Caps --- Tmp["Cap.tmp\nTemporary file creation"]
        Caps --- Readdir["Cap.readdir\nDirectory reading"]
        Caps --- Chdir["Cap.chdir\nDirectory changing"]
        Caps --- Fork["Cap.fork\nProcess forking"]
        Caps --- TimeLimit["Cap.time_limit\nTime limit setting"]
        Caps --- MemoryLimit["Cap.memory_limit\nMemory limit setting"]
    end
    
    CLI["CLI.main"] -- "passes capabilities" --> Commands["Command Handlers"]
    
    Commands --> Safe["Safe Command Execution\nvia capability objects"]
    
    Safe --> CapExec["CapExec\n(safe command execution)"]
    Safe --> CapTmp["CapTmp\n(safe temporary files)"]
    Safe --> Other["Other capability modules"]
```

Sources: [src/osemgrep/cli/CLI.ml:39-50](), [src/osemgrep/cli/CLI.mli:4-15](), [libs/commons/CapExec.ml:10-17]()

Each command receives a capability object that limits what it can do. For example, the `login` command only receives the capabilities it needs (`Cap.stdout` and `Cap.network`), preventing it from executing arbitrary code or accessing the file system.

## Exit Codes and Error Handling

Semgrep uses a standardized set of exit codes to indicate the outcome of command execution:

| Exit Code | Description | Constant |
|-----------|-------------|----------|
| 0 | Success - no issues found | `Exit_code.ok` |
| 1 | Findings detected | `Exit_code.findings` |
| 2 | Fatal error | `Exit_code.fatal` |
| 3 | Invalid target code | `Exit_code.invalid_code` |
| 4 | Invalid pattern | `Exit_code.invalid_pattern` |
| 5 | Unparseable YAML | `Exit_code.unparseable_yaml` |
| 7 | Missing configuration | `Exit_code.missing_config` |
| 8 | Invalid language | `Exit_code.invalid_language` |
| 13 | Invalid API key | `Exit_code.invalid_api_key` |
| 14 | Scan failure | `Exit_code.scan_fail` |
| 99 | Not implemented in osemgrep | `Exit_code.not_implemented_in_osemgrep` |

Sources: [src/osemgrep/core/Exit_code.ml:27-47](), [src/osemgrep/core/Exit_code.ml:59-76]()

Error handling is implemented in the `safe_run` function, which catches exceptions and converts them to appropriate exit codes:

```mermaid
flowchart TD
    SafeRun["safe_run function"] --> DebugCheck{"Debug Mode?"}
    DebugCheck -- "Yes" --> RunDirect["Run directly\n(no error handling)"]
    DebugCheck -- "No" --> TryCatch["Try-catch block"]
    
    TryCatch --> ExecCommand["Execute command"]
    ExecCommand --> Success["Return result"]
    
    ExecCommand -- "Exception" --> ExceptionHandler["Exception handler"]
    ExceptionHandler --> SemgrepError{"Semgrep_error?"}
    SemgrepError -- "Yes" --> GetCode["Get exit code\nfrom error"]
    SemgrepError -- "No" --> ExitCode{"Exit_code?"}
    ExitCode -- "Yes" --> ReturnCode["Return provided code"]
    ExitCode -- "No" --> OtherError{"Other error?"}
    OtherError -- "Yes" --> LogError["Log error and\nstacktrace"]
    LogError --> ReturnFatal["Return fatal error"]
    
    GetCode --> ReturnResult["Return exit code"]
    ReturnCode --> ReturnResult
    ReturnFatal --> ReturnResult
```

Sources: [src/osemgrep/cli/CLI.ml:231-253]()

## Python to OCaml Transition

Semgrep is transitioning from a Python-based implementation (`pysemgrep`) to an OCaml-based implementation (`osemgrep`). During this transition, commands that haven't been fully ported to OCaml fall back to the Python implementation.

```mermaid
flowchart TD
    Command["Command Execution"] --> Experimental{"--experimental\nFlag?"}
    Experimental -- "Yes" --> OCamlSupported{"Command fully\nsupported in OCaml?"}
    Experimental -- "No" --> UsePython["Use pysemgrep\n(Python implementation)"]
    
    OCamlSupported -- "Yes" --> UseOCaml["Use osemgrep\n(OCaml implementation)"]
    OCamlSupported -- "No" --> Fallback["Fallback to pysemgrep\nvia Pysemgrep.fallback"]
    
    UseOCaml --> Result["Command Result"]
    UsePython --> Result
    Fallback --> UsePython
```

Sources: [src/osemgrep/cli/CLI.ml:188-221](), [src/osemgrep/core/Pysemgrep.ml:31-57](), [cli/src/semgrep/console_scripts/entrypoint.py:245-257]()

The transition mechanism uses several components:

1. The `entrypoint.py` script decides whether to use `pysemgrep` or `osemgrep`
2. The `Pysemgrep.Fallback` exception is used to trigger fallback to Python
3. The `pysemgrep` function in `Pysemgrep.ml` handles the actual fallback execution

## Extensibility with Hooks

Semgrep uses hooks to allow extensions and overrides of behavior, particularly for Pro features:

```mermaid
flowchart LR
    subgraph "Hook System"
        Create["Hook.create\nCreate hook with default"] --> Get["Hook.get\nRetrieve current value"]
        Create --> Set["Hook.with_hook_set\nTemporarily change hook"]
    end
    
    CLI["CLI Module"] -- "Defines hooks" --> PublishHook["hook_semgrep_publish"]
    CLI -- "Defines hooks" --> ShowHook["hook_semgrep_show"]
    
    PublishHook -- "Default implementation" --> DefaultPublish["Failure message\n(Pro feature)"]
    ShowHook -- "Default implementation" --> Show["Show_subcommand.main"]
    
    ProCode["Pro Code\n(not in OSS repo)"] -- "Can override" --> PublishHook
```

Sources: [src/osemgrep/cli/CLI.ml:60-66](), [libs/commons/Hook.ml:36-48]()

## Command Execution Security

Semgrep takes security seriously, using a capability-based approach to limit what commands can do:

```mermaid
flowchart TD
    subgraph "Command Execution Security"
        Command["Command Execution"] --> CapExec["CapExec\n(Safe command wrapper)"]
        CapExec --> Cmd["Cmd\n(Command building)"]
        Cmd --> Bos["Bos\n(Basic OS interaction)"]
    end
    
    TCB["Trusted Computing Base\nRules"] -- "Enforces" --> ForbidExec["forbid-exec rule\nPrevents direct execution"]
    TCB -- "Enforces" --> ForbidExit["forbid-exit rule\nPrevents direct exit"]
    TCB -- "Enforces" --> ForbidNetwork["forbid-network rule\nPrevents direct network"]
    TCB -- "Enforces" --> ForbidTmp["forbid-tmp rule\nPrevents direct temp files"]
```

Sources: [libs/commons/CapExec.ml:10-17](), [libs/commons/Cmd.ml:37-41](), [TCB/forbid_exec.jsonnet:26-52](), [TCB/forbid_exit.jsonnet:4-23](), [TCB/forbid_network.jsonnet:12-39](), [TCB/forbid_tmp.jsonnet:13-33]()

Semgrep's Trusted Computing Base (TCB) includes rules that prevent direct use of potentially unsafe operations, forcing code to use capability-aware wrappers.

## Conclusion

Semgrep's CLI architecture provides a flexible, secure command execution system with gradual migration from Python to OCaml. The capability-based security model ensures that commands only have access to the resources they need, while the hook system allows for extensibility and Pro features.

The command structure follows a consistent pattern of subcommand dispatch, with standardized error handling and exit codes. As the transition to OCaml progresses, more commands are being natively implemented in OCaml, with fallback to Python for commands not yet fully ported.

---

