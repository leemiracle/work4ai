<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · extra page CLI Commands Reference · fetched 2026-11-16 -->

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/pyghidra_mcp_cli/commands/callgraph.py](cli/src/pyghidra_mcp_cli/commands/callgraph.py)
- [cli/src/pyghidra_mcp_cli/commands/decompile.py](cli/src/pyghidra_mcp_cli/commands/decompile.py)
- [cli/src/pyghidra_mcp_cli/commands/delete.py](cli/src/pyghidra_mcp_cli/commands/delete.py)
- [cli/src/pyghidra_mcp_cli/commands/goto.py](cli/src/pyghidra_mcp_cli/commands/goto.py)
- [cli/src/pyghidra_mcp_cli/commands/import_cmd.py](cli/src/pyghidra_mcp_cli/commands/import_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/list.py](cli/src/pyghidra_mcp_cli/commands/list.py)
- [cli/src/pyghidra_mcp_cli/commands/metadata.py](cli/src/pyghidra_mcp_cli/commands/metadata.py)
- [cli/src/pyghidra_mcp_cli/commands/open_cmd.py](cli/src/pyghidra_mcp_cli/commands/open_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/read.py](cli/src/pyghidra_mcp_cli/commands/read.py)
- [cli/src/pyghidra_mcp_cli/commands/rename.py](cli/src/pyghidra_mcp_cli/commands/rename.py)
- [cli/src/pyghidra_mcp_cli/commands/search.py](cli/src/pyghidra_mcp_cli/commands/search.py)
- [cli/src/pyghidra_mcp_cli/commands/set_cmd.py](cli/src/pyghidra_mcp_cli/commands/set_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/xref.py](cli/src/pyghidra_mcp_cli/commands/xref.py)
- [cli/tests/integration/conftest.py](cli/tests/integration/conftest.py)
- [cli/tests/integration/test_cli_commands.py](cli/tests/integration/test_cli_commands.py)
- [cli/tests/unit/test_main.py](cli/tests/unit/test_main.py)

</details>



This page is a complete reference for every command available in the `pyghidra-mcp-cli` companion package. It covers parameters, defaults, and usage patterns for each command. For an overview of the CLI client's architecture and installation, see the parent page [3.4](). For the underlying MCP tools that each CLI command invokes on the server, see [4]().

---

## Command Structure

`pyghidra-mcp-cli` is a Click-based CLI organized into top-level commands and specialized command groups: `search`, `list`, `set`, `rename`, and `open`. Every command connects to a running `pyghidra-mcp` HTTP server at a configurable host and port.

**Command tree:**

```mermaid
graph TD
    CLI["pyghidra-mcp-cli"]

    CLI --> decompile["decompile"]
    CLI --> search["search (group)"]
    CLI --> list_cmd["list (group)"]
    CLI --> set_cmd["set (group)"]
    CLI --> rename_cmd["rename (group)"]
    CLI --> open_cmd["open (group)"]
    CLI --> goto["goto"]
    CLI --> xref["xref"]
    CLI --> callgraph["callgraph"]
    CLI --> read["read"]
    CLI --> import_cmd["import"]
    CLI --> delete["delete"]
    CLI --> metadata["metadata"]

    search --> search_code["search code"]
    search --> search_symbols["search symbols"]
    search --> search_strings["search strings"]

    list_cmd --> list_binaries["list binaries"]
    list_cmd --> list_imports["list imports"]
    list_cmd --> list_exports["list exports"]
    list_cmd --> list_open["list open-programs"]

    set_cmd --> set_var["set variable-type"]
    set_cmd --> set_proto["set function-prototype"]
    set_cmd --> set_comm["set comment"]
    set_cmd --> set_curr["set current-program"]

    rename_cmd --> ren_func["rename function"]
    rename_cmd --> ren_var["rename variable"]

    open_cmd --> open_prog["open program"]
```

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:22-43](), [cli/src/pyghidra_mcp_cli/commands/search.py:20-23](), [cli/src/pyghidra_mcp_cli/commands/list.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/rename.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/open_cmd.py:11-14](), [cli/src/pyghidra_mcp_cli/commands/goto.py:11-30]()

---

## Common Conventions

### The `--binary` / `-b` option
All commands that target a specific binary require `--binary` (`-b`). This is the Ghidra project name for the binary. Use `list binaries` to discover valid names. Each command module defines a local `binary_option` decorator to apply this consistently [cli/src/pyghidra_mcp_cli/commands/list.py:11-19]().

### Output format
The global `--format` flag (set at the CLI root) controls rendering: `json`, `text`, or `table`. Results are processed via `format_output` in `utils.py`.

### Error handling
All commands catch exceptions via `handle_command_error`. Connection failures to the HTTP server produce standardized messages with server startup instructions.

---

## Command-to-Client-Method Map

The diagram below maps each CLI command to the `PyGhidraMcpClient` method it calls and the underlying MCP tool on the server.

```mermaid
flowchart LR
    subgraph "CLI Commands"
        decompile["decompile"]
        search_code["search code"]
        list_binaries["list binaries"]
        set_comment["set comment"]
        rename_func["rename function"]
        goto_cmd["goto"]
        read_cmd["read"]
    end

    subgraph "PyGhidraMcpClient (client.py)"
        m1["decompile_function()"]
        m2["search_code()"]
        m3["list_project_binaries()"]
        m4["set_comment()"]
        m5["rename_function()"]
        m6["goto()"]
        m7["read_bytes()"]
    end

    decompile --> m1
    search_code --> m2
    list_binaries --> m3
    set_comment --> m4
    rename_func --> m5
    goto_cmd --> m6
    read_cmd --> m7
```

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:46-52](), [cli/src/pyghidra_mcp_cli/commands/search.py:115-124](), [cli/src/pyghidra_mcp_cli/commands/list.py:40](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:124](), [cli/src/pyghidra_mcp_cli/commands/rename.py:42](), [cli/src/pyghidra_mcp_cli/commands/goto.py:36](), [cli/src/pyghidra_mcp_cli/commands/read.py:37]()

---

## `decompile`

Decompiles a function and prints C pseudocode.

**Source:** [cli/src/pyghidra_mcp_cli/commands/decompile.py:22-43]()

### Parameters
| Parameter | Type | Default | Description |
|---|---|---|---|
| `function_name_or_address` | argument | required | Function name or hex address |
| `--binary` (`-b`) | option | required | Binary name in project |
| `--callees` | flag | False | Include callee function names |
| `--strings` | flag | False | Include referenced string literals |
| `--xrefs` | flag | False | Include cross-references to this function |

---

## `search` Group

### `search code`
Searches decompiled code using vector similarity or substring matching.

**Source:** [cli/src/pyghidra_mcp_cli/commands/search.py:62-106]()

| Parameter | Default | Description |
|---|---|---|
| `query` | required | Search query string |
| `--mode` (`-m`) | `semantic` | `semantic` (ChromaDB) or `literal` |
| `--similarity-threshold` (`-t`) | `0.0` | Min score for semantic search |
| `--full-code` / `--preview` | `--full-code` | Return full code or truncated preview |

---

## `set` Group

Commands to modify the Ghidra database or GUI state.

**Source:** [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:22-154]()

### `set comment`
Sets a comment at a specific target.
- **Arguments**: `target` (address/name), `comment` (string).
- **Options**: `--type` (`decompiler`, `plate`, `pre`, `eol`, `post`, `repeatable`).

### `set variable-type`
Sets a parameter or local variable type.
- **Arguments**: `function_name_or_address`, `variable_name`, `type_name`.

---

## `rename` Group

### `rename function`
Renames a function at an address or by its current name.
- **Arguments**: `function_name_or_address`, `new_name`.
[cli/src/pyghidra_mcp_cli/commands/rename.py:28-51]()

### `rename variable`
Renames a local variable or parameter within a function.
- **Arguments**: `function_name_or_address`, `variable_name`, `new_name`.
[cli/src/pyghidra_mcp_cli/commands/rename.py:53-86]()

---

## `list` Group

### `list binaries`
Lists all binaries in the current Ghidra project.
[cli/src/pyghidra_mcp_cli/commands/list.py:28-56]()

### `list open-programs`
Lists programs currently open in the Ghidra GUI CodeBrowser.
[cli/src/pyghidra_mcp_cli/commands/list.py:58-79]()

---

## `goto`

Navigates the Ghidra GUI to a specific location.

**Source:** [cli/src/pyghidra_mcp_cli/commands/goto.py:11-45]()

### Parameters
- `target`: Address or function name.
- `--type` (`-t`): `address` or `function`.
- `--binary` (`-b`): Target binary.

---

## `read`

Reads raw bytes from memory.

**Source:** [cli/src/pyghidra_mcp_cli/commands/read.py:22-46]()

### Parameters
- `address`: Hex address to read from.
- `--size` (`-s`): Number of bytes (default 32).

---

## `import` and `delete`

- **`import`**: Takes a local file path and imports it into the server's project [cli/src/pyghidra_mcp_cli/commands/import_cmd.py:11-32]().
- **`delete`**: Removes a binary and its embeddings from the project [cli/src/pyghidra_mcp_cli/commands/delete.py:22-43]().

---

## `metadata`

Retrieves binary info (arch, compiler, language ID).

**Source:** [cli/src/pyghidra_mcp_cli/commands/metadata.py:20-43]()

---

## `callgraph`

Generates a call graph in `calling` or `called` direction. Supports condensation for large graphs.

**Source:** [cli/src/pyghidra_mcp_cli/commands/callgraph.py:22-102]()

---

## `xref`

Lists cross-references to a symbol or address.

**Source:** [cli/src/pyghidra_mcp_cli/commands/xref.py:22-44]()

---

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:1-61](), [cli/src/pyghidra_mcp_cli/commands/search.py:1-163](), [cli/src/pyghidra_mcp_cli/commands/list.py:1-133](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:1-154](), [cli/src/pyghidra_mcp_cli/commands/rename.py:1-86](), [cli/src/pyghidra_mcp_cli/commands/open_cmd.py:1-48](), [cli/src/pyghidra_mcp_cli/commands/goto.py:1-45](), [cli/src/pyghidra_mcp_cli/commands/read.py:1-46](), [cli/src/pyghidra_mcp_cli/commands/import_cmd.py:1-32](), [cli/src/pyghidra_mcp_cli/commands/delete.py:1-43](), [cli/src/pyghidra_mcp_cli/commands/metadata.py:1-43](), [cli/src/pyghidra_mcp_cli/commands/callgraph.py:1-102](), [cli/src/pyghidra_mcp_cli/commands/xref.py:1-44]()

---

