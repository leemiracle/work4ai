<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 3 CLI Tool · fetched 2026-11-16 -->

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/analyze.h](include/rex/codegen/analyze.h)
- [include/rex/codegen/phases.h](include/rex/codegen/phases.h)
- [include/rex/codegen/progress_reporter.h](include/rex/codegen/progress_reporter.h)
- [src/rexglue/CMakeLists.txt](src/rexglue/CMakeLists.txt)
- [src/rexglue/cli_utils.h](src/rexglue/cli_utils.h)
- [src/rexglue/commands/codegen_command.cpp](src/rexglue/commands/codegen_command.cpp)
- [src/rexglue/commands/codegen_command.h](src/rexglue/commands/codegen_command.h)
- [src/rexglue/main.cpp](src/rexglue/main.cpp)
- [src/rexglue/ui/progress.cpp](src/rexglue/ui/progress.cpp)
- [src/rexglue/ui/progress.h](src/rexglue/ui/progress.h)
- [src/rexglue/ui/ui.cpp](src/rexglue/ui/ui.cpp)
- [src/rexglue/ui/ui.h](src/rexglue/ui/ui.h)

</details>



The `rexglue` executable serves as the primary command-line interface to the ReXGlue SDK's offline tooling ecosystem. This page provides a high-level overview of the CLI architecture, the `CliContext` shared runtime state, and the core commands exposed by the tool. Detailed technical coverage of command internals and workflows is delegated to dedicated child pages.

---

## Overview

The CLI tool orchestrates major SDK capabilities such as binary analysis, project scaffolding, and test generation from the command line. It comprises a single executable built from the source files in [src/rexglue/](), linking against the `rexcodegen` static library as configured in [src/rexglue/CMakeLists.txt:3-24]().

The `rexglue` command exposes three primary subcommands reflecting the core phases of the SDK workflow:

- **`init`** — Create a new recompilation project with CMake and source templates.
- **`codegen`** — Perform static recompilation, analyzing Xbox 360 binaries to generate portable C++ code.
- **`recompile-tests`** — Generate and run Catch2 test cases validating the PowerPC instruction recompiler.

Internally, these subcommands are registered as `DeferredAction` callbacks and share runtime flags encapsulated in `CliContext`. The CLI integration leverages the CLI11 library for argument parsing.

### CLI Architecture Diagram

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        main["main.cpp<br/>main()"]
        cli_ctx["CliContext<br/>rexglue/cli_utils.h"]
    end

    subgraph "Subcommands"
        init_cmd["InitProject()<br/>init_command.cpp"]
        codegen_cmd["RecompileProject()<br/>codegen_command.cpp"]
        test_cmd["RegisterRecompileTests()<br/>test_recompiler.cpp"]
    end

    subgraph "Core Libraries"
        rexcodegen["rexcodegen.lib"]
        manifest["ManifestConfig<br/>include/rex/codegen/manifest.h"]
        templates["TemplateRegistry<br/>resources/templates"]
    end

    main --> cli_ctx
    main --> init_cmd
    main --> codegen_cmd
    main --> test_cmd

    init_cmd --> templates
    codegen_cmd --> manifest
    codegen_cmd --> rexcodegen
```

Sources: [src/rexglue/main.cpp:58-121](), [src/rexglue/CMakeLists.txt:3-24](), [src/rexglue/commands/codegen_command.cpp:30-120]()

---

## Startup Sequence

When launched, `rexglue` executes a methodical initialization series to configure logging, parse command-line arguments, and prepare the user interface:

1. **Early Logging Setup** — Initializes logging sinks immediately to start capturing diagnostic messages (`rex::InitLoggingEarly()`) [src/rexglue/main.cpp:75-78]().

2. **Environment Variables Applied** — Environment variables starting with `REX_` override default configuration flags to influence the runtime [src/rexglue/main.cpp:79]().

3. **Subcommand Registration** — Each major subcommand (`codegen`, `init`, `recompile-tests`) registers its CLI handler functions, linking their deferred execution to the main app [src/rexglue/main.cpp:80-85]().

4. **Global CLI Options Parsed** — Common flags such as `--log-level`, `--log-file`, `--verbose`, and `--force` are parsed along with subcommand-specific options [src/rexglue/main.cpp:72-77]().

5. **UI Initialization** — A TTY-detection step determines if colored output and progress spinners are enabled, and the UI layer is initialized accordingly [src/rexglue/main.cpp:103-104]().

6. **Deferred Action Execution** — The selected subcommand's immediate code runs; its result determines the exit code and any summary/log output [src/rexglue/main.cpp:107-120]().

### User Input to Initialization Flow Diagram

```mermaid
flowchart TD
    subgraph "User Inputs"
        args["CLI Arguments<br/> e.g. 'rexglue codegen --log-level=debug'"]
        env["Environment Variables<br/> e.g. 'REX_LOG_LEVEL=trace'"]
    end

    subgraph "Startup Steps"
        early_log["rex::InitLoggingEarly()"]
        cvar_env["rex::cvar::ApplyEnvironment()"]
        cli_parse["CLI11_PARSE() - Argument parsing and validation"]
        ui_init["rexglue::ui::Init() - Console UI setup"]
        exec_cmd["DeferredAction execution of subcommand"]
    end

    env --> cvar_env
    early_log --> cli_parse
    cvar_env --> cli_parse
    args --> cli_parse
    cli_parse --> ui_init
    ui_init --> exec_cmd
```

Sources: [src/rexglue/main.cpp:31-121](), [src/rexglue/ui/ui.cpp:27-220]()

---

## CliContext & Shared Configuration

`CliContext` is a minimal struct defined in [src/rexglue/cli_utils.h](). It centralizes common flags and runtime state shared across subcommands:

```cpp
struct CliContext {
  bool verbose = false;                 // Enable trace-level logs
  bool overwrite_existing = false;     // Bypass confirmation prompts
  bool generate_despite_errors = false; // Continue codegen despite non-fatal errors
};
```

This object is initialized in `main()` and updated from global CLI flags. It is passed by reference into subcommand handlers to avoid duplication and enforce consistent behavior.

Additionally, the `codegen` subcommand relies heavily on a JSON-like **manifest configuration** represented by the `ManifestConfig` class (defined in [include/rex/codegen/manifest.h]()). This manifest describes:

- Project metadata, including project name and SDK version.
- Entrypoint binary path and output directories.
- A list of modules and DLLs to analyze and recompile.

The manifest enables complex multi-binary projects to be specified and processed consistently by the CLI.

Sources: [src/rexglue/cli_utils.h:15-25](), [include/rex/codegen/manifest.h](), [src/rexglue/commands/codegen_command.cpp:68-150]()

---

## Commands

### `codegen`

Handles the core recompilation pipeline, analyzing Xbox 360 binaries and producing portable C++ code output.

- Entry point function: `RecompileProject()` in [src/rexglue/commands/codegen_command.cpp]().

- Uses `ManifestConfig` to parse and validate project manifests, then invokes the `ProjectRecompiler` class to run all recompilation phases.

- Reports progress via the `ui::ProgressView` interface which manages console spinner and task-list rendering.

- Detects outdated projects needing migration based on SDK version comparisons.

For comprehensive details on the full static recompilation pipeline, configuration, and emitted outputs, see the [Code Generation Command](#3.1) child page.

---

### `init` & `migrate`

Project management commands:

- `init` scaffolds new recompilation projects using the `InitProject()` function ([src/rexglue/commands/init_command.cpp]()).

- This sets up directory structures, CMake configurations, and inja-rendered source templates found under `resources/templates/init/`.

- `migrate` handles project upgrades keeping source files compatible with SDK changes, integrated into the codegen workflow.

Refer to the [Project Management Commands](#3.2) page for template structure and detailed project lifecycle management.

---

### `recompile-tests`

Test suite generation:

- This command generates and validates Catch2 unit tests covering PowerPC recompilation correctness.

- Implemented in `test_recompiler.cpp` and integrated into the CLI with `RegisterRecompileTests()`.

- Helps ensure correctness and stability of instruction dispatch and builder code mappings.

See the [Test Recompiler Command](#3.3) page for pipeline internals and test template usage.

---

## Summary

The `rexglue` CLI tool is central to the ReXGlue SDK developer workflow, providing a unified interface to project creation, static recompilation, and test generation. Its architecture decouples commands cleanly via shared context and deferred execution, supported by comprehensive UI feedback.

### Overview & Navigation

| Subtopic                          | Description                                             | Link  |
|----------------------------------|---------------------------------------------------------|-------|
| Code Generation Command           | Binary analysis and C++ code emission pipeline          | [3.1] |
| Project Management Commands       | Project scaffolding and migration tools                  | [3.2] |
| Test Recompiler Command           | Unit test generation and validation                      | [3.3] |

Sources: [src/rexglue/main.cpp:58-121](), [src/rexglue/cli_utils.h:15-25](), [src/rexglue/commands/codegen_command.cpp:30-192](), [src/rexglue/commands/init_command.cpp](), [src/rexglue/commands/test_recompiler.cpp](), [src/rexglue/ui/ui.cpp:12-248]()

---

## Diagrams Bridging Natural Language and Code Entities

### CLI Execution Flow to Code Entities

```mermaid
graph TD
    args["User CLI Args (e.g. 'rexglue codegen')"]
    env_vars["Environment Variables (REX_*)"]

    main_cpp["main.cpp<br/>main(argc, argv)"]
    cli_ctx["CliContext<br/>cli_utils.h"]
    cli11["CLI11 Arg Parser"]

    reg_codegen["RegisterCodegen() - codegen_command.cpp"]
    reg_init["RegisterInit() - init_command.cpp"]
    reg_test["RegisterRecompileTests() - test_recompiler.cpp"]

    codegen_func["RecompileProject() - codegen_command.cpp"]
    init_func["InitProject() - init_command.cpp"]
    test_func["TestRecompiler Run - test_recompiler.cpp"]

    ui_layer["UI Init: rexglue::ui with ProgressView"]

    args --> cli11
    env_vars --> cli_ctx
    cli11 --> main_cpp
    main_cpp --> cli_ctx
    main_cpp --> reg_codegen
    main_cpp --> reg_init
    main_cpp --> reg_test

    reg_codegen --> codegen_func
    reg_init --> init_func
    reg_test --> test_func

    main_cpp --> ui_layer
```

---

### `codegen` Command Natural Language to Code

```mermaid
graph TD
    manifest_file["Project Manifest (*.toml)"]

    manifest_cfg["ManifestConfig<br/>include/rex/codegen/manifest.h"]
    proj_recomp["ProjectRecompiler<br/>codegen_command.cpp"]
    pipeline["Recompilation Pipeline:<br/>Analyze(), Scan(), Discover(), Emit()"]
    progress_ui["ProgressView - rexglue::ui"]

    manifest_file --> manifest_cfg
    manifest_cfg --> proj_recomp
    proj_recomp --> pipeline
    pipeline --> progress_ui
```

---

This page summarizes the CLI tool architecture and usage surface. For detailed command implementations, workflows, and pipelines, please consult the child pages:

- [Code Generation Command](#3.1)
- [Project Management Commands](#3.2)
- [Test Recompiler Command](#3.3)

---

