<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page Other Commands · fetched 2026-11-16 -->

# Other Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/deps.rs](cli/src/commands/deps.rs)
- [cli/src/commands/dump.rs](cli/src/commands/dump.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/deps.rs](cli/src/tests/deps.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [proto-json/Cargo.toml](proto-json/Cargo.toml)
- [proto-json/build.rs](proto-json/build.rs)
- [proto-json/src/lib.rs](proto-json/src/lib.rs)
- [proto-json/src/tests/test.proto](proto-json/src/tests/test.proto)
- [proto-json/src/tests/testdata/1.in](proto-json/src/tests/testdata/1.in)
- [proto-json/src/tests/testdata/1.out](proto-json/src/tests/testdata/1.out)
- [proto-yaml/Cargo.toml](proto-yaml/Cargo.toml)
- [proto/Cargo.toml](proto/Cargo.toml)

</details>



This document covers the CLI commands provided by YARA-X other than the scan command. These commands provide functionality for rule compilation, formatting, validation, debugging, and utility operations. For information about the scan command, see [Scan Command](#4.1.1). For details about the format command's implementation, see [Format Command](#4.1.3).

## Command Architecture

The YARA-X CLI implements a modular command structure where each command is defined as a separate module within the `cli/src/commands/` directory. The main CLI dispatcher in `main.rs` routes to these individual command implementations based on the subcommand provided.

```mermaid
graph TD
    A["main()"] --> B["cli()"]
    B["cli()"] --> C["Command Dispatcher"]
    C --> D["exec_check()"]
    C --> E["exec_compile()"]
    C --> F["exec_dump()"]
    C --> G["exec_fix()"]
    C --> H["exec_completion()"]
    C --> I["exec_debug()"]
    C --> J["exec_deps()"]
    
    D --> K["ParWalker"]
    E --> L["compile_rules()"]
    F --> M["Module Output"]
    G --> N["exec_fix_encoding()"]
    G --> O["exec_fix_warnings()"]
```

Sources: [cli/src/main.rs:84-95](), [cli/src/commands/mod.rs:1-20]()

## Command Registration and Parsing

All commands are registered in the main CLI definition through a centralized command structure that uses the `clap` crate for argument parsing. Subcommands are defined in their respective files and aggregated in `cli/src/commands/mod.rs`.

| Subcommand | Implementation File | Description |
|------------|---------------------|-------------|
| `compile` | `commands/compile.rs` | Compiles YARA source files into binary rules. |
| `check` | `commands/check.rs` | Validates syntax and metadata/tag requirements. |
| `fix` | `commands/fix.rs` | Fixes encodings and automatically applies rule patches. |
| `dump` | `commands/dump.rs` | Shows data produced by modules for a specific file. |
| `deps` | `commands/deps.rs` | Lists dependencies between rules. |
| `debug` | `commands/debug.rs` | Internal diagnostic tools (requires `debug-cmd` feature). |

Sources: [cli/src/commands/mod.rs:67-79](), [cli/src/main.rs:84-95]()

## Check Command

The `check` command validates YARA source files for syntactic correctness and applies configurable linting rules. It uses `ParWalker` for parallel directory traversal.

### Metadata and Tag Validation
The linter system allows enforcing specific metadata fields and types (e.g., `SHA256`, `MD5`, `Boolean`) via the `.yara-x.toml` configuration file.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["exec_check()"]
        B["ParWalker"]
        C["linters::metadata()"]
        D["Config::check"]
        E["MetaValueType"]
    end

    A --> B
    A --> D
    D --> E
    A --> C
    C --> F["Compiler::add_source()"]
```

Sources: [cli/src/commands/check.rs:66-177](), [cli/src/config.rs:75-87](), [cli/src/config.rs:40-73]()

## Fix Command

The `fix` command provides two primary subcommands: `encoding` and `warnings`.

### Encoding Fix
The `encoding` subcommand uses `chardetng` to detect file encodings and convert them to UTF-8. This is necessary because YARA-X enforces strict UTF-8 validation.

### Warning Fix (Patch Subsystem)
The `warnings` subcommand automatically applies fixes for warnings that provide a `Patch`. It collects patches per file origin and applies them in order of their span start position to avoid offset corruption.

```mermaid
graph TD
    A["exec_fix_warnings()"] --> B["compile_rules()"]
    B --> C["rules.warnings()"]
    C --> D["warning.patches()"]
    D --> E["HashMap<Origin, Vec<Patch>>"]
    E --> F["fs::write(origin, patched_content)"]
```

Sources: [cli/src/commands/fix.rs:177-240](), [cli/src/commands/fix.rs:89-175](), [cli/src/help.rs:107-120]()

## Dump Command

The `dump` command allows inspecting the information extracted by YARA modules for a given file. It leverages the `proto-json` and `proto-yaml` crates to serialize the internal Protocol Buffer representation of module outputs.

### Module Output Inspection
Users can specify one or more modules via `--module`. If none are specified, all modules that produced data are shown.

| Feature | Description |
|---------|-------------|
| **Module Selection** | Filter output to specific modules (e.g., `pe`, `elf`, `dotnet`). |
| **Output Formats** | Supports YAML (default) and JSON serialization. |
| **Input** | Can read from a file path or `stdin`. |

Sources: [cli/src/help.rs:46-59](), [cli/src/commands/dump.rs:1-50]()

## Compile Command

The `compile` command transforms YARA source files into a serialized binary format. This format can be loaded later by the `scan` command using the `-C` or `--compiled-rules` flag, significantly reducing startup time for large rule sets.

```mermaid
graph LR
    A["YARA Source"] --> B["Compiler::new()"]
    B --> C["Compiler::add_source()"]
    C --> D["Compiler::build()"]
    D --> E["Rules::serialize_into()"]
    E --> F["Binary Rule File"]
```

Sources: [cli/src/commands/compile.rs:1-90](), [cli/src/help.rs:6-9]()

## Shared Infrastructure

Commands share utility functions for argument parsing defined in `cli/src/commands/mod.rs`:

*   `create_compiler`: Initializes a `yara_x::Compiler` with external variables, ignored modules, and include directories derived from CLI flags. [cli/src/commands/mod.rs:153-217]()
*   `path_with_namespace_parser`: Handles the `[NAMESPACE:]PATH` syntax for rule files. [cli/src/commands/mod.rs:131-145]()
*   `external_var_parser`: Parses `VAR=VALUE` strings into `serde_json::Value` for external variable definition. [cli/src/commands/mod.rs:94-108]()

Sources: [cli/src/commands/mod.rs:81-151]()

---

