<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Python CLI Tools · fetched 2026-11-16 -->

# Python CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/libghidra/tools/cli.py](python/src/libghidra/tools/cli.py)
- [python/src/libghidra/tools/cmd_decompile.py](python/src/libghidra/tools/cmd_decompile.py)

</details>



## Purpose and Scope

This page documents the Python command-line interface (CLI) tools provided by the `libghidra` Python package, located under `python/src/libghidra/tools/` [python/src/libghidra/tools/cli.py:1](). The CLI acts as a swiss-army-knife for reverse engineering tasks, supporting both remote execution via a Ghidra HTTP server (`--url`) and offline static analysis via the local backend (`--local`) [python/src/libghidra/tools/cmd_decompile.py:22-24](). It exposes robust dispatch mechanics, shared argument paradigms, output formatting (`table`, `json`, `csv`), and specialized validation flags such as `--require-exact` for strict decompilation verification [python/src/libghidra/tools/cli.py:27-35](), [python/src/libghidra/tools/cmd_decompile.py:31-34]().

---

## CLI Dispatch and Argument Architecture (`cli.py`)

The main entry point for the CLI is `libghidra.tools.cli:main`, which configures a top-level `argparse` argument parser and routes subcommands [python/src/libghidra/tools/cli.py:56-87](). 

### Shared Parent Parser and `SUPPRESS` Semantics

To allow global options like `--format` and `--debug` to be passed either *before* or *after* the subcommand name (e.g., `libghidra --format json info` vs `libghidra info --format json`), `cli.py` defines a shared parent parser `_common` [python/src/libghidra/tools/cli.py:17-41](). 

```python
_COMMON_DEFAULTS = {"format": "table", "debug": False}
_common = argparse.ArgumentParser(add_help=False)
_common.add_argument(
    "--format", "-f",
    choices=["table", "json", "csv"],
    default=argparse.SUPPRESS,
    help="Output format (default: table)",
)
_common.add_argument(
    "--debug",
    action="store_true",
    default=argparse.SUPPRESS,
    help="Show full tracebacks on error",
)
```
*Cited from [python/src/libghidra/tools/cli.py:27-41]()*

Using `argparse.SUPPRESS` prevents `argparse` from injecting default values at the parent level, which would otherwise override user-supplied subcommand options. Instead, `_apply_common_defaults()` explicitly applies the fallback defaults after parsing completes [python/src/libghidra/tools/cli.py:44-49]().

```mermaid
graph TD
    UserCmd["User Command Line"] --> MainParser["build_parser() (cli.py:56)"]
    MainParser --> Common["_common parent parser (cli.py:29)"]
    Common --> Subparsers["subparsers.add_subparsers() (cli.py:63)"]
    Subparsers --> RegInfo["cmd_info.register() (cli.py:66)"]
    Subparsers --> RegStatus["cmd_status.register() (cli.py:69)"]
    Subparsers --> RegFuncs["cmd_functions.register() (cli.py:70)"]
    Subparsers --> RegDecomp["cmd_decompile.register() (cli.py:71)"]
    MainParser --> ParseArgs["parser.parse_args() (cli.py:78)"]
    ParseArgs --> ApplyDefaults["_apply_common_defaults() (cli.py:44)"]
    ApplyDefaults --> Dispatch["args.func(args) execution (cli.py:86)"]
```
*Diagram 1: CLI Argument Parsing and Dispatch Flow*

Sources: [python/src/libghidra/tools/cli.py:11-87]()

---

## Subcommand Ecosystem

The CLI registers several functional modules via subcommand handlers in `build_parser()` [python/src/libghidra/tools/cli.py:56-73]():

| Subcommand Module | Registered Name | Description |
| :--- | :--- | :--- |
| `cmd_info.py` [python/src/libghidra/tools/cli.py:15]() | `info` | Displays program summary, architecture, memory layout, and compiler headers. |
| `cmd_strings.py` [python/src/libghidra/tools/cli.py:15]() | `strings` | Scans and filters string constants across memory blocks. |
| `cmd_disasm.py` [python/src/libghidra/tools/cli.py:15]() | `disasm` | Disassembles machine code at specific addresses or ranges. |
| `cmd_status.py` [python/src/libghidra/tools/cli.py:15]() | `status` | Queries server health, session state, or local analysis readiness. |
| `cmd_functions.py` [python/src/libghidra/tools/cli.py:15]() | `functions` | Enumerates and queries program functions. |
| `cmd_decompile.py` [python/src/libghidra/tools/cli.py:15]() | `decompile` | Invokes the Ghidra decompiler engine for single functions or batch processing [python/src/libghidra/tools/cmd_decompile.py:20](). |

Sources: [python/src/libghidra/tools/cli.py:11-73](), [python/src/libghidra/tools/cmd_decompile.py:18-36]()

---

## Decompilation and `--require-exact` Semantics (`cmd_decompile.py`)

The `decompile` subcommand offers comprehensive features for target resolution, output formatting, batch iteration (`--all`), and strict validation via `--require-exact` [python/src/libghidra/tools/cmd_decompile.py:18-36]().

```mermaid
graph TD
    DecompCmd["libghidra decompile target"] --> ClientSelect["_get_client(args) (cmd_decompile.py:38)"]
    ClientSelect --> LocalChk{args.local set?}
    LocalChk -- Yes --> LocalInit["local(arch=args.arch).open_program() (cmd_decompile.py:40-42)"]
    LocalChk -- No --> RemoteInit["connect(args.url) (cmd_decompile.py:45)"]
    LocalInit --> TargetRes["_decompile_single / _decompile_all"]
    RemoteInit --> TargetRes
    TargetRes --> ParseTarget["_parse_address or _resolve_function (cmd_decompile.py:84-86)"]
    ParseTarget --> GetDecomp["client.get_decompilation() (cmd_decompile.py:92)"]
    GetDecomp --> StatusEval["_decompilation_status(dec) (cmd_decompile.py:71)"]
    StatusEval --> ExactCheck{"status == 'ok'?"}
    ExactCheck -- Yes --> OutputOk["Output Valid Pseudocode (cmd_decompile.py:101-122)"]
    ExactCheck -- No --> StrictCheck{"--require-exact enabled?"}
    StrictCheck -- Yes --> FailExit["Exit Code 1 (Incomplete/Fallback) (cmd_decompile.py:125-129)"]
    StrictCheck -- No --> OutputFallback["Allow Fallback / Incomplete Output (cmd_decompile.py:116)"]
```
*Diagram 2: Decompilation Subcommand Execution and Exactness Validation*

### Target Resolution

When executing `libghidra decompile <target>`, the CLI accepts either a hexadecimal address (with or without `0x` prefix) or a function symbol name [python/src/libghidra/tools/cmd_decompile.py:21](). 
- `_parse_address()` attempts to parse the target string as hexadecimal [python/src/libghidra/tools/cmd_decompile.py:49-59]().
- If parsing fails, `_resolve_function()` queries `client.list_functions()` to find a matching function name (case-insensitive) and retrieves its entry address [python/src/libghidra/tools/cmd_decompile.py:62-68]().

### Decompilation Status Categories

Decompilation outputs are classified into three distinct states via `_decompilation_status()` [python/src/libghidra/tools/cmd_decompile.py:71-77]():
1. **`ok`**: Completed successfully with exact native semantics (`dec.completed and not dec.is_fallback`).
2. **`fallback`**: Generated using synthetic or placeholder pseudocode (`dec.is_fallback`).
3. **`incomplete`**: Timed out or failed structural analysis without a clean resolution.

### `--require-exact` Semantics

By default, the tool outputs whatever pseudocode the decompiler produces (even if marked as a fallback or incomplete). When `--require-exact` is passed:
- If `status != "ok"`, the tool rejects the decompilation output [python/src/libghidra/tools/cmd_decompile.py:125-129]().
- It prints an error message to `stderr` indicating whether the result was incomplete or a fallback [python/src/libghidra/tools/cmd_decompile.py:126-127]().
- The process terminates with a non-zero exit code (`1`), enabling strict quality gates in automated CI/CD static analysis pipelines [python/src/libghidra/tools/cmd_decompile.py:129]().

Sources: [python/src/libghidra/tools/cmd_decompile.py:1-192]()

---

