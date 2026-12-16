<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 2 CLI Layer (cmd/aotopsy) · fetched 2026-11-16 -->

# CLI Layer (cmd/aotopsy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/cmd_export_dart.go](cmd/aotopsy/cmd_export_dart.go)
- [cmd/aotopsy/commands.go](cmd/aotopsy/commands.go)
- [cmd/aotopsy/main.go](cmd/aotopsy/main.go)

</details>



The command-line interface (CLI) layer residing in `cmd/aotopsy/` serves as the primary orchestration and entry point for AOTopsy [cmd/aotopsy/main.go:1-80](). It processes command-line arguments, manages build metadata (`version`, `commit`, `date`) [cmd/aotopsy/main.go:11-15](), and dispatches requests through a unified command registry structure defined in `cmd/aotopsy/commands.go` [cmd/aotopsy/commands.go:9-80]().

The CLI design separates top-level analysis workflows from low-level debugging utilities. By registering commands into `primaryCommands` and `debugCommands` slices, the dispatcher avoids sprawling switch-case blocks, enabling clean extension of subcommand families [cmd/aotopsy/commands.go:31-80](). It also supports positional shortcut syntax (e.g., passing `libapp.so` directly as `aotopsy <libapp.so>`) to launch the full analysis pipeline immediately [cmd/aotopsy/main.go:57-65]().

Sources: [cmd/aotopsy/main.go:1-80](), [cmd/aotopsy/commands.go:9-80]()

---

### Command Dispatch Architecture

The diagram below illustrates how natural language user intents map to the code entities within `cmd/aotopsy/`.

```mermaid
graph TD
    User["User CLI Input"] --> Main["main() / cmd/aotopsy/main.go"]
    Main --> Check{"Command Type?"}
    
    Check -->|"-h / version"| VersionHelp["Print Usage or Version"]
    Check -->|"<libapp.so> or flag"| RunPipeline["cmdRun() / Core Pipeline"]
    Check -->| "Primary Subcommand" | PrimaryReg["findCommand(primaryCommands, cmd)"]
    Check -->| "_debug <subcmd>" | DebugReg["findCommand(debugCommands, cmd)"]

    PrimaryReg -->| "meta, doctor, etc." | CoreCmd["Command.Run() / Command.Special()"]
    DebugReg -->| "dump, decompile-native, etc." | DebugCmd["Command.Run() (Debug: true)"]
    CoreCmd -->| "export-dart" | ExportDart["cmdExportDart() / cmd_export_dart.go"]

    subclass DefaultStyle fill:none,stroke:#333,stroke-width:1px;
```
*Figure 2.1: Command Dispatch and Registry Routing Flow.*

Sources: [cmd/aotopsy/main.go:17-80](), [cmd/aotopsy/commands.go:31-90]()

---

## Subcommand Families Overview

The CLI layer exposes three primary operational tiers: core analysis and metadata generation commands, whole-project code export utilities, and internal diagnostic subcommands under `_debug`.

### Core Commands: run, signal, meta, doctor, find-libapp
The core command family handles standard analysis tasks such as executing the full ELF analysis pipeline, performing behavioural signal classification, generating metadata summaries (`flutter_meta.json`), running diagnostic environment scans, and locating Dart snapshot payloads within container applications (`find-libapp`). These commands establish common flag parsing conventions and output layouts.
- For details, see [Core Commands: run, signal, meta, doctor, find-libapp](#2.1).

Sources: [cmd/aotopsy/commands.go:31-36]()

### export-dart and Project Synthesis
The `export-dart` subcommand reconstructs complete, organized `.dart` source trees directly from binary snapshot metadata and decompiled intermediate representations [cmd/aotopsy/cmd_export_dart.go:17-27](). It maps code object references to their owning libraries, sanitizes identifiers [cmd/aotopsy/cmd_export_dart.go:178-186](), and emits structured class and method declarations [cmd/aotopsy/cmd_export_dart.go:189-209]().
- For details, see [export-dart and Project Synthesis](#2.2).

Sources: [cmd/aotopsy/cmd_export_dart.go:1-236](), [cmd/aotopsy/commands.go:46]()

### _debug Subcommands and Diagnostics
The `_debug` subcommand family exposes low-level inspection tools for developers and reverse engineers. These utilities include standalone native decompilation (`decompile-native`), cluster parsing, object pool dumping, string extraction, instruction tracing (`ffi-trace`), build fingerprinting, and call graph diffing.
- For details, see [_debug Subcommands and Diagnostics](#2.3).

Sources: [cmd/aotopsy/commands.go:60-80]()

---

### Natural Language to Code Entity Mapping

The following diagram links functional user requirements to their respective Go functions and files within the CLI layer.

```mermaid
graph LR
    NL_FullAnalysis["Full Analysis Pipeline"] --> CE_CmdRun["cmdRun() / main.go"]
    NL_ExportDart["Synthesize .dart Files"] --> CE_ExportDart["cmdExportDart() / cmd_export_dart.go"]
    NL_DebugTools["Internal Diagnostics"] --> CE_Debug["cmdDebug() / commands.go"]
    NL_Registry["Command Routing"] --> CE_Registry["findCommand() / commands.go"]
    NL_Metadata["Generate Meta JSON"] --> CE_Meta["cmdMeta() / commands.go"]

    subclass DefaultStyle fill:none,stroke:#333,stroke-width:1px;
```
*Figure 2.2: Mapping User Analysis Actions to Code Symbols.*

Sources: [cmd/aotopsy/main.go:57-75](), [cmd/aotopsy/commands.go:31-80](), [cmd/aotopsy/cmd_export_dart.go:17-20]()

---

