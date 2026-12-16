<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/protobuf-inspector · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [protobuf_inspector/core.py](protobuf_inspector/core.py)
- [protobuf_inspector/parser.py](protobuf_inspector/parser.py)
- [protobuf_inspector/types.py](protobuf_inspector/types.py)

</details>



This page describes the internal structure of the `protobuf-inspector` package for contributors: how its modules are organized, what each layer is responsible for, and how a raw byte stream travels through the system to become formatted text output. For information about how to use the CLI or programmatic API, see [User Guide](#2). For configuration file structure, see [Configuration Reference](#3).

---

## Module Stack

The package is built as three distinct layers, each with a clearly bounded responsibility. Higher layers depend on lower ones; lower layers have no knowledge of higher ones.

**Three-Layer Module Stack**

```mermaid
graph BT
    A["core.py\nread_varint / read_identifier / read_value"]
    B["parser.py\nParser class\nDispatch, error handling, formatting"]
    C["types.py\nStandardParser class\nAll parse_* handlers"]
    D["__main__.py\nCLI entry point\nConfig loading"]

    A --> B
    B --> C
    C --> D
```

Sources: [protobuf_inspector/core.py:1-47](), [protobuf_inspector/parser.py:1-113](), [protobuf_inspector/types.py:1-253](), [protobuf_inspector/__main__.py]()

| Layer | File | Key Exports | Role |
|---|---|---|---|
| Wire I/O | `core.py` | `read_varint`, `read_identifier`, `read_value` | Reads raw bytes according to protobuf wire encoding; no interpretation |
| Dispatch & Safety | `parser.py` | `Parser` class | Type registry, handler resolution, error isolation, ANSI formatting |
| Type Handlers | `types.py` | `StandardParser` class, `parse_*` methods | All high-level parsing logic; heuristics; output formatting |
| CLI / Config | `protobuf_inspector/__main__.py` | `main()` | Config discovery, argument parsing, invocation |

---

## Entry Points

There are two entry points into the system:

- **`main.py`** — a thin wrapper at the repository root that imports and calls `main()` from `protobuf_inspector/__main__.py`. It exists for direct invocation without installation.
- **`protobuf_inspector/__main__.py`** — the real CLI entry point, registered as the `protobuf_inspector` console script via `setup.py`. It handles argument parsing, upward directory search for `protobuf_config.py`, parser initialization, and exit code.

**Entry Point to Parser Initialization**

```mermaid
flowchart TD
    A["main.py"] -->|"calls main()"| B["__main__.py main()"]
    C["setup.py console_scripts"] -->|"protobuf_inspector command"| B
    B -->|"runpy.run_path()"| D["protobuf_config.py\n(upward dir search)"]
    B -->|"StandardParser()"| E["types.py StandardParser.__init__"]
    D -->|"config['types']"| F["parser.types dict"]
    D -->|"config['native_types']"| G["parser.native_types dict"]
    E --> F
    E --> G
    B -->|"safe_call(match_handler('message'), stdin.buffer, root_type)"| H["parse_message()"]
```

Sources: [main.py](), [protobuf_inspector/__main__.py](), [setup.py]()

---

## Layer 1 — Wire Format (`core.py`)

`core.py` contains three functions that perform mechanical byte-level deserialization with no interpretation of field semantics.

| Function | Input | Output | Notes |
|---|---|---|---|
| `read_varint(file)` | file handle | `int` or `None` | Accumulates 7-bit groups until MSB is 0; returns `None` on EOF |
| `read_identifier(file)` | file handle | `(field_number, wire_type)` | Calls `read_varint`; splits result as `id >> 3` and `id & 0x07` |
| `read_value(file, wire_type)` | file handle, wire type int | `int`, `bytes`, `BytesIO`, or `bool` | Dispatches by wire type; length-delimited returns a `BytesIO` |

Wire type dispatch in `read_value`:

| Wire Type | Constant | Return Type | Read Strategy |
|---|---|---|---|
| `0` | varint | `int` | `read_varint()` |
| `1` | 64-bit | `bytes` (8 bytes) | `file.read(8)` |
| `2` | length-delimited | `BytesIO` | read length varint, then that many bytes |
| `3` / `4` | start/end group | `bool` | returns `True` / `False` sentinel |
| `5` | 32-bit | `bytes` (4 bytes) | `file.read(4)` |

Sources: [protobuf_inspector/core.py:1-47]()

---

## Layer 2 — Parser Base Class (`parser.py`)

`parser.py` defines `Parser`, which all parsing infrastructure inherits from. It does not implement any specific protobuf type; it provides the machinery that `StandardParser` plugs handlers into.

**Key responsibilities of `Parser`:**

- **Type registry** — `self.types` (dict of message type name → field definitions) and `self.native_types` (dict of type name → `(handler_fn, wire_type)` tuple).
- **Handler resolution** — `match_native_type(type)` finds the correct native handler for a type string. `match_handler(type, wire_type)` additionally validates that the wire type on the wire matches what the registered handler expects, raising a descriptive error on mismatch.
- **Error isolation** — `safe_call(handler, x, *args)` wraps every handler call. On exception, it appends the exception to `self.errors_produced`, captures the current position in the stream, and returns a formatted error string (with stack trace and hex dump) in place of the field output. Parsing at the parent level continues unaffected.
- **Hex dump** — `hex_dump(file, mark)` formats a `BytesIO` into a hex+ASCII grid with a position marker showing where parsing stopped.
- **Compact display** — `to_display_compactly(type, lines)` decides whether a message or packed array should be rendered on one line or multiple lines, based on line count and length thresholds.
- **ANSI formatting** — module-level functions `fg`, `bold`, `dim`, and generated helpers `fg0`–`fg9`, `FG0`–`FG9` emit ANSI escape sequences for colored terminal output.

**`Parser` class structure:**

```mermaid
classDiagram
    class Parser {
        +dict types
        +dict native_types
        +list errors_produced
        +str default_handler
        +dict default_handlers
        +indent(text, indent)
        +to_display_compactly(type, lines) bool
        +hex_dump(file, mark) tuple
        +safe_call(handler, x, args) str
        +match_native_type(type) tuple
        +match_handler(type, wire_type) callable
    }
    class StandardParser {
        +int dump_index
        +str dump_prefix
        +parse_message(file, gtype, endgroup)
        +parse_chunk(file, type)
        +parse_varint(x, type)
        +parse_32bit(x, type)
        +parse_64bit(x, type)
        +parse_string(file, type)
        +parse_bytes(file, type)
        +parse_packed(file, gtype)
        +parse_dump(file, type)
        +parse_sint32(x, type)
        +parse_sint64(x, type)
        +parse_int32(x, type)
        +parse_int64(x, type)
        +parse_uint32(x, type)
        +parse_uint64(x, type)
        +parse_enum(x, type)
    }
    Parser <|-- StandardParser
```

Sources: [protobuf_inspector/parser.py:8-113]()

---

## Layer 3 — Type Handlers (`types.py`)

`StandardParser` extends `Parser` and registers all built-in type handlers in `__init__`. Each handler is a method named `parse_<type>` and is stored in `self.native_types` as a `(method_ref, wire_type_int)` tuple.

**Registration pattern in `StandardParser.__init__`:**

```
types_to_register = {
    0: ["varint", "sint32", "sint64", ...],
    1: ["64bit", "sfixed64", ...],
    2: ["chunk", "bytes", "string", "message", "packed", "dump"],
    5: ["32bit", "sfixed32", "fixed32", "float"],
}
```

For each `type` in each list, `self.native_types[type] = (self.parse_<type>, wire_type)`.

Sources: [protobuf_inspector/types.py:25-33]()

### `parse_message` — Field Iteration Loop

`parse_message(file, gtype, endgroup=None)` is the central recursive function. It loops calling `read_identifier` + `read_value` from `core.py`, looks up the field number in `self.types[gtype]` to get the declared type, then calls `safe_call(match_handler(type, wire_type), raw_value, type)` for each field. Results are collected as formatted strings and assembled into the output block.

Sources: [protobuf_inspector/types.py:49-89]()

### `parse_chunk` — Heuristic Cascade

When a length-delimited field has no declared type, the default handler `parse_chunk` is invoked. It tries three strategies in order:

```mermaid
flowchart TD
    A["parse_chunk(file, type)"]
    B{"parse_message()\nsucceeds?"}
    C{"parse_packed()\nsucceeds?\n(len >= 5)"}
    D{"UTF-8 decode\n+ is_probable_string()\nsucceeds?"}
    E["return parse_message() result"]
    F["return parse_packed() result"]
    G["return parse_string() result"]
    H["return parse_bytes() hex dump"]

    A --> B
    B -->|"yes"| E
    B -->|"no"| C
    C -->|"yes"| F
    C -->|"no"| D
    D -->|"yes"| G
    D -->|"no"| H
```

`is_probable_string` accepts a decoded string only if fewer than 10% of characters are control characters and at least 50% are alphanumeric.

Sources: [protobuf_inspector/types.py:115-140](), [protobuf_inspector/types.py:104-113]()

---

## End-to-End Data Flow

The following diagram maps the full path from stdin bytes to output, using concrete function and class names.

**End-to-End Data Flow: Binary Input → Formatted Output**

```mermaid
flowchart LR
    stdin["stdin.buffer\nraw bytes"]

    subgraph core ["core.py"]
        ri["read_identifier()"]
        rv["read_value()"]
    end

    subgraph parser ["parser.py — Parser"]
        mh["match_handler()"]
        sc["safe_call()"]
        ep["errors_produced list"]
    end

    subgraph types ["types.py — StandardParser"]
        pm["parse_message()"]
        pc["parse_chunk()"]
        pv["parse_varint()"]
        p32["parse_32bit()"]
        p64["parse_64bit()"]
        ppk["parse_packed()"]
        pdump["parse_dump()"]
    end

    subgraph output ["Output"]
        stdout["stdout\ncolored text"]
        dumpfiles["dump.N files"]
        exitcode["exit code\n0 or 1"]
    end

    stdin --> ri
    ri --> rv
    rv --> pm
    pm -->|"wire_type 2, no declared type"| pc
    pm -->|"wire_type 0"| pv
    pm -->|"wire_type 5"| p32
    pm -->|"wire_type 1"| p64
    pm -->|"recurse"| pm
    pc --> ppk
    pc --> pdump
    sc --> ep
    ep -->|"len > 0"| exitcode
    pm --> sc
    sc --> mh
    types --> stdout
    pdump --> dumpfiles
```

Sources: [protobuf_inspector/core.py:1-47](), [protobuf_inspector/parser.py:66-93](), [protobuf_inspector/types.py:49-140]()

---

## Subpage Reference

| Subpage | Covers |
|---|---|
| [Package Structure](#4.1) | Repository layout, entry point wiring, role of each file |
| [Wire Format Deserialization](#4.2) | `core.py` in detail: `read_varint`, `read_identifier`, `read_value` |
| [Parser Base Class](#4.3) | `parser.py` in detail: registries, `safe_call`, `hex_dump`, ANSI formatting |
| [StandardParser and Type Handlers](#4.4) | `types.py` in detail: all `parse_*` handlers, `parse_chunk` heuristics, zigzag decoding |

---

