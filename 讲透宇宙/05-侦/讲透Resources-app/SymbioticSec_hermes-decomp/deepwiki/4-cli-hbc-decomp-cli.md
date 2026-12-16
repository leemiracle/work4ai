<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 4 CLI: hbc-decomp-cli · fetched 2026-11-16 -->

# CLI: hbc-decomp-cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/cli_args.rs](crates/hbc-decomp-cli/src/cli_args.rs)
- [crates/hbc-decomp-cli/src/commands/mod.rs](crates/hbc-decomp-cli/src/commands/mod.rs)
- [crates/hbc-decomp-cli/src/helpers.rs](crates/hbc-decomp-cli/src/helpers.rs)
- [crates/hbc-decomp-cli/src/main.rs](crates/hbc-decomp-cli/src/main.rs)
- [docs/USAGE.md](docs/USAGE.md)

</details>



The `hbc-decomp-cli` crate provides the primary user-facing binary, `hermes-decomp`. It serves as the orchestration layer for the `hbc_decomp` library, providing a rich set of commands for bytecode inspection, disassembly, decompilation, and binary modification. The CLI is designed to handle large-scale React Native bundles, offering both a traditional command-line interface and an interactive Terminal User Interface (TUI).

## Command Structure and Argument Parsing

The CLI uses `clap` for declarative argument parsing [crates/hbc-decomp-cli/src/cli_args.rs:1-10](). The entry point in `main.rs` initializes the environment logger and configures the Rayon thread pool with an increased stack size to prevent overflows during deep recursive decompilation of large bundles [crates/hbc-decomp-cli/src/main.rs:13-19]().

### Main Command Dispatcher
The `main` function matches the parsed `Command` enum to specific handler logic, often delegating to modules within the `commands/` directory [crates/hbc-decomp-cli/src/main.rs:23-130]().

| Command | Purpose | Code Entity |
| :--- | :--- | :--- |
| `info` | Displays bytecode header and section metadata. | `Command::Info` |
| `versions` | Lists supported HBC opcode versions (40-99). | `Command::Versions` |
| `tui` | Launches the interactive terminal interface. | `Command::Tui` |
| `disasm` | Converts bytecode to Hermes Assembly (HASM). | `Command::Disasm` |
| `decompile` | High-level JS reconstruction from bytecode. | `Command::Decompile` |
| `update` | Manages binary self-updates via GitHub. | `Command::Update` |

### System Architecture: CLI to Library Bridge

The following diagram illustrates how the CLI translates user input into library calls and manages the file lifecycle.

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry (main.rs)"
        A["main()"] --> B["Cli::parse()"]
        B --> C["configure_thread_pool()"]
        C --> D{"Match Command"}
    end

    subgraph "Helpers (helpers.rs)"
        E["load_file_with_bytes()"]
        F["load_format()"]
        G["write_output()"]
    end

    subgraph "Command Handlers (commands/)"
        D -- "decompile" --> H["Decompile Logic"]
        D -- "tui" --> I["tui::run_tui()"]
        D -- "update" --> J["update_cmd"]
    end

    H --> E
    H --> F
    H --> K["hbc_decomp::PipelineContext"]
    I --> E
    
    K --> G
```
Sources: [crates/hbc-decomp-cli/src/main.rs:13-23](), [crates/hbc-decomp-cli/src/helpers.rs:6-13](), [crates/hbc-decomp-cli/src/cli_args.rs:13-149]()

## File Loading and Format Resolution

The CLI includes specialized helpers to handle the nuances of Hermes bytecode versions and file layouts.

*   **Layout Detection**: The `load_file_with_bytes` helper manages the initial parsing. It supports `Auto`, `Legacy` (pre-v97), and `Modern` (v97+) header layouts [crates/hbc-decomp-cli/src/helpers.rs:15-33]().
*   **Format Mapping**: Since HBC opcode tables can change between versions, `load_format` maps the file's version to the nearest supported opcode table in the library [crates/hbc-decomp-cli/src/helpers.rs:50-62]().
*   **Input Parsing**: Helpers like `parse_id_ranges` and `parse_globs` allow users to target specific Metro modules or functions using syntax like `--modules 100-150,200` or `--module-name "Auth*"` [crates/hbc-decomp-cli/src/helpers.rs:86-118]().

**Entity Mapping: Argument to Internal Type**
```mermaid
graph LR
    subgraph "User Input (cli_args.rs)"
        L_ARG["LayoutArg"]
        FL_ARG["FunctionLayoutArg"]
        FV_ARG["format_version (u32)"]
    end

    subgraph "Core Types (hbc-decomp library)"
        HL["HeaderLayout"]
        FHL["FunctionHeaderLayout"]
        BF["BytecodeFormat"]
    end

    L_ARG -- "resolve_function_layout" --> HL
    FL_ARG -- "resolve_function_layout" --> FHL
    FV_ARG -- "load_format" --> BF
```
Sources: [crates/hbc-decomp-cli/src/helpers.rs:35-48](), [crates/hbc-decomp-cli/src/helpers.rs:50-55]()

## Feature Areas

### Decompilation and Analysis
The `decompile` command is the most complex, supporting numerous flags to control the transformation pipeline. It handles progress reporting on `stderr` for long-running batch jobs and manages the `.hdcache` analysis cache to speed up subsequent runs [crates/hbc-decomp-cli/src/main.rs:158-186](). For details, see [CLI Commands Reference](#4.1).

### Interactive Exploration
The `tui` command provides a multi-pane interface for browsing functions, viewing cross-references, and comparing different bytecode versions side-by-side [crates/hbc-decomp-cli/src/main.rs:41-88](). For details, see [Interactive TUI](#4.2).

### Binary Patching (Write Path)
Commands such as `patch-string`, `patch-function`, and `inject-stub` allow for direct modification of the HBC binary. These commands operate on the raw bytecode level rather than recompiling JavaScript [docs/USAGE.md:92-106](). For details, see [CLI Commands Reference](#4.1).

### Maintenance
The `update` command integrates with the GitHub Releases API to allow the binary to update itself [crates/hbc-decomp-cli/src/main.rs:21](). For details, see [Self-Update Mechanism](#4.3).

## Child Pages

*   **[CLI Commands Reference](#4.1)**: Exhaustive list of all commands, flags, and their specific behaviors.
*   **[Interactive TUI](#4.2)**: Guide to the terminal interface, keyboard shortcuts, and navigation.
*   **[Self-Update Mechanism](#4.3)**: Technical details on how the CLI verifies and installs updates.

Sources: [crates/hbc-decomp-cli/src/main.rs:1-130](), [crates/hbc-decomp-cli/src/cli_args.rs:1-166](), [crates/hbc-decomp-cli/src/helpers.rs:1-119](), [docs/USAGE.md:1-155]()

---

