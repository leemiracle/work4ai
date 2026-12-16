<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/protobuf-inspector · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the two ways to use `protobuf-inspector`: as a command-line tool and as a Python library. It provides a practical orientation before the more detailed sub-pages.

- For installation instructions, see [Installation](#1.1).
- For the full configuration file reference, see [Configuration Reference](#3).
- For internal architecture details, see [Architecture](#4).

---

## Usage Modes at a Glance

`protobuf-inspector` can be used in two modes:

| Mode | Entry Point | Primary Audience |
|---|---|---|
| CLI | `protobuf_inspector` command (or `main.py`) | Reverse-engineering, one-off inspection |
| Programmatic | `StandardParser` class in `protobuf_inspector.types` | Scripting, automation, integration |

Both modes share the same parsing logic. The CLI adds configuration file discovery, argument parsing, and exit code behavior on top of the library.

---

## How the Two Modes Relate to Each Other

**Diagram: Entry Points and Shared Parsing Core**

```mermaid
flowchart TD
    CLI["\"CLI: protobuf_inspector command\""]
    PROG["\"Programmatic: import StandardParser\""]

    CLI --> DUNDER["\"protobuf_inspector/__main__.py\nargument parsing + config loading\""]
    PROG --> TYPES["\"protobuf_inspector/types.py\nStandardParser\""]

    DUNDER -->|"instantiates"| TYPES
    DUNDER -->|"loads protobuf_config.py\n(upward directory search)"| CFG["\"protobuf_config.py\n(user-supplied)\""]
    CFG -->|"populates parser.types\nparser.native_types"| TYPES

    TYPES -->|"extends"| PARSER["\"protobuf_inspector/parser.py\nParser base class\""]
    PARSER -->|"calls"| CORE["\"protobuf_inspector/core.py\nread_varint / read_identifier / read_value\""]
    CORE --> BYTES["\"stdin.buffer or open() file handle\""]
```

Sources: [README.md:85-100](), [protobuf_inspector/__main__.py]()

---

## Command-Line Interface

The `protobuf_inspector` command reads a raw protobuf blob from `stdin` and writes a formatted, colored representation to `stdout`.

**Basic invocation:**

```
protobuf_inspector < my-protobuf-blob
```

**With an explicit root message type:**

```
protobuf_inspector request < my-protobuf-blob
```

If no type argument is given, the blob is parsed as a message of type `"root"`. The positional argument is matched against the `types` dictionary that may be populated by `protobuf_config.py`. See [Defining Messages and Fields](#3.1).

**Diagram: CLI Invocation to Output**

```mermaid
flowchart LR
    shell["\"shell invocation\nprotobuf_inspector [root_type]\""]
    stdin["\"stdin.buffer\n(raw protobuf bytes)\""]

    shell -->|"argv[1] or 'root'"| DUNDER["\"__main__.py\nmain()\""]
    stdin --> DUNDER

    DUNDER -->|"runpy.run_path()\nfound protobuf_config.py"| CFG["\"protobuf_config.py\""]
    CFG --> DUNDER

    DUNDER -->|"safe_call(\n  match_handler('message'),\n  stdin.buffer,\n  root_type\n)"| SP["\"StandardParser\nparse_message()\""]

    SP --> stdout["\"stdout\ncolored indented text\""]
    SP -->|"errors_produced > 0"| exit1["\"exit code 1\""]
    SP -->|"no errors"| exit0["\"exit code 0\""]
```

Sources: [README.md:31-84](), [protobuf_inspector/__main__.py]()

### Output Format

Each field is printed on one or more lines. The format reflects the wire type and resolved type of each field:

| Wire Type | Default Heuristic Display |
|---|---|
| varint (0) | Both signed and unsigned decimal values |
| 64-bit (1) | As `int64`, `uint64`, and `double` |
| length-delimited (2) | Tries embedded message, then UTF-8 string, then hex dump |
| 32-bit (5) | As `int32`, `uint32`, and `float` |

When a field type is declared in `protobuf_config.py`, the heuristic cascade is bypassed entirely in favor of the declared type. See [Command-Line Interface](#2.1) for a worked example and [Iterative Reverse-Engineering Workflow](#2.2) for the recommended process.

### Exit Code

The CLI exits with `1` if any parsing error occurred during the run, and `0` if the parse completed without errors. This is determined by `parser.errors_produced` after the top-level `safe_call` returns. See [Error Handling](#2.4) for details.

Sources: [README.md:59-60]()

---

## Programmatic API

`StandardParser` (defined in `protobuf_inspector/types.py`) can be imported and used directly.

**Minimal usage pattern:**

```python
from protobuf_inspector.types import StandardParser

parser = StandardParser()
with open('my-blob', 'rb') as fh:
    output = parser.parse_message(fh, "message")
print(output)
```

Sources: [README.md:85-100]()

**Key points:**

- `StandardParser()` registers all built-in native type handlers in its `__init__`. No configuration file is loaded automatically when using the library directly.
- `parse_message(fh, type_name)` takes any binary file-like object (`io.RawIOBase` or `io.BufferedIOBase`) and a message type name string.
- The return value is a formatted string (with ANSI escape codes if the terminal supports it).
- To supply field definitions programmatically, populate `parser.types` and `parser.native_types` directly before calling `parse_message`. For the exact dictionary structures, see [Defining Messages and Fields](#3.1) and [Custom Native Types](#3.4).
- `parser.errors_produced` (a list) accumulates errors across calls; inspect it after parsing to detect failures.

**Diagram: StandardParser Public Interface**

```mermaid
flowchart TD
    user["\"caller code\""]

    user -->|"StandardParser()"| init["\"StandardParser.__init__()\nregisters all parse_* handlers\nin self.native_types\""]
    user -->|"parser.types[name] = {...}"| types_dict["\"parser.types\ndict: message_name → {field_num → type_str}\""]
    user -->|"parser.native_types[name] = fn"| native_dict["\"parser.native_types\ndict: type_name → parse function\""]
    user -->|"parser.parse_message(fh, type_name)"| pm["\"parse_message()\niterates wire fields,\ndispatches to handlers\""]

    pm -->|"returns"| output["\"formatted string\n(ANSI colored)\""]
    pm -->|"appends to"| errors["\"parser.errors_produced\nlist of errors\""]
```

Sources: [README.md:85-100](), [protobuf_inspector/types.py](), [protobuf_inspector/parser.py]()

> **API stability note:** The project was not initially designed as a library. The API may change between versions. For a more complete usage example, refer to [protobuf_inspector/__main__.py]().

---

## Tips for Common Situations

| Situation | Recommended Action |
|---|---|
| Varint with unknown sign, no zig-zag | Leave as `varint`; both signed and unsigned are shown |
| Varint with zig-zag encoding | Use `sint64` (or `sint32` if 32-bit is confirmed) |
| Chunk wrongly parsed as message or packed | Force it to `bytes` to see raw hex |
| Chunk should be a message but isn't detected as one | Force it to `message` to see the failure reason |
| Need to extract a raw chunk to a file | Use type `dump`; creates `dump.0`, `dump.1`, etc. |

Sources: [README.md:63-84]()

---

## Sub-Pages

| Page | Content |
|---|---|
| [Command-Line Interface](#2.1) | Full CLI reference: stdin, arguments, output format, worked example |
| [Iterative Reverse-Engineering Workflow](#2.2) | Step-by-step process for incrementally annotating a blob |
| [Programmatic API](#2.3) | Detailed `StandardParser` usage and API notes |
| [Error Handling](#2.4) | How errors are isolated, displayed, and reported via exit code |

---

