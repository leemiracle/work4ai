<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/protobuf-inspector · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page describes what `protobuf-inspector` is, what problem it solves, and its two primary usage modes. For installation steps, see [Installation](#1.1). For detailed CLI and programmatic usage, see the [User Guide](#2). For configuration of field definitions, see the [Configuration Reference](#3). For internal architecture, see [Architecture](#4).

---

## What It Is

`protobuf-inspector` is a tool for parsing and displaying [Google Protocol Buffers](https://developers.google.com/protocol-buffers) encoded binary blobs (wire format versions 2 and 3) **without a compiled `.proto` schema**. It produces a colored, indented, human-readable representation of the binary content, inferring field types from wire-format heuristics when no user configuration is present.

It is useful for:

- Reverse-engineering unknown protobuf payloads
- Validating binary protobuf encoding during development
- Learning the protobuf wire format by inspecting real blobs

Sources: [README.md:1-23]()

---

## The Core Problem

Protobuf's wire format encodes each field as a `(field_number, wire_type, value)` triple. The wire type constrains the *shape* of the data (varint, fixed 32-bit, fixed 64-bit, length-delimited) but not its *semantic meaning*. Without a `.proto` definition, you cannot know:

- Whether a varint is signed, unsigned, or zig-zag encoded
- Whether a length-delimited chunk is a string, bytes, a nested message, or a packed repeated field
- What each field number corresponds to

`protobuf-inspector` addresses this through a **heuristic cascade** that produces a best-effort interpretation, and an optional `protobuf_config.py` file that lets you supply field definitions incrementally as you reverse-engineer the schema.

Sources: [README.md:8-23]()

---

## What Is and Is Not Preserved

| Information | Available from wire format | Notes |
|---|---|---|
| Field numbers | ✅ Yes | Always present |
| Wire type | ✅ Yes | Constrains data shape |
| Nested message structure | ✅ Usually | Heuristically detected |
| Strings (UTF-8) | ✅ Usually | Heuristically detected |
| Field names | ❌ No | Lost at encode time |
| Varint signedness | ❌ No | Both shown by default |
| Zig-zag encoding | ❌ No | Not assumed by default |
| Float vs. integer (32/64-bit) | ❌ No | Both shown by default |

Sources: [README.md:8-15]()

---

## Two Usage Modes

### 1. Command-Line Interface

Feed a protobuf blob on `stdin`:

```
protobuf_inspector < my-protobuf-blob
```

An optional positional argument specifies the root message type (defaults to `"root"`):

```
protobuf_inspector request < my-protobuf-blob
```

The entry point is registered by `setup.py` as the `protobuf_inspector` console script, wired to `protobuf_inspector.__main__:main`. See [Command-Line Interface](#2.1) for full details.

Sources: [README.md:25-40](), [setup.py:16-19]()

### 2. Programmatic API

Import `StandardParser` from `protobuf_inspector.types` directly:

```python
from protobuf_inspector.types import StandardParser

parser = StandardParser()
with open('my-blob', 'rb') as fh:
    output = parser.parse_message(fh, "message")
print(output)
```

> **Note:** The API was not originally designed for library use and may change between versions.

See [Programmatic API](#2.3) for details.

Sources: [README.md:85-101]()

---

## High-Level Data Flow

**Diagram: Binary input to formatted output**

```mermaid
flowchart LR
    stdin["stdin.buffer\n(raw protobuf bytes)"]

    subgraph core["core.py"]
        read_identifier["read_identifier()"]
        read_value["read_value()"]
    end

    subgraph parser["parser.py"]
        safe_call["safe_call()"]
        match_handler["match_handler()"]
    end

    subgraph types["types.py — StandardParser"]
        parse_message["parse_message()"]
        parse_chunk["parse_chunk()"]
        parse_varint["parse_varint()"]
    end

    subgraph config["protobuf_config.py (optional)"]
        types_dict["types dict"]
        native_types_dict["native_types dict"]
    end

    stdout["stdout\n(colored, indented text)"]
    exitcode["exit code\n0 = clean / 1 = errors"]

    stdin --> read_identifier
    read_identifier --> read_value
    read_value --> safe_call
    safe_call --> match_handler
    match_handler --> parse_message
    parse_message --> parse_chunk
    parse_message --> parse_varint
    parse_chunk -->|"nested"| parse_message
    types_dict --> match_handler
    native_types_dict --> match_handler
    parse_message --> stdout
    safe_call --> exitcode
```

Sources: [README.md:25-60](), [setup.py:1-27]()

---

## Component Map

**Diagram: Code modules and their roles**

```mermaid
graph TD
    subgraph entrypoints["Entry Points"]
        mainpy["main.py\n(thin wrapper)"]
        dunder["protobuf_inspector/__main__.py\nmain() — CLI orchestration\nconfig discovery via runpy.run_path()"]
    end

    subgraph package["protobuf_inspector/ package"]
        types_py["types.py\nStandardParser\nparse_message, parse_chunk\nparse_varint, parse_32bit\nparse_64bit, parse_packed\nparse_dump"]
        parser_py["parser.py\nParser base class\nmatch_handler, match_native_type\nsafe_call, hex_dump"]
        core_py["core.py\nread_varint\nread_identifier\nread_value"]
    end

    subgraph userconfig["User Config (optional, runtime)"]
        cfg["protobuf_config.py\ntypes dict\nnative_types dict"]
    end

    mainpy -->|"calls main()"| dunder
    dunder -->|"imports"| types_py
    dunder -->|"loads via runpy"| cfg
    types_py -->|"extends"| parser_py
    types_py -->|"calls"| core_py
    cfg -->|"populates parser.types\nparser.native_types"| dunder
```

Sources: [README.md:85-101](), [setup.py:1-27]()

---

## Heuristic Cascade for Length-Delimited Fields

When no user type is defined for a field, `parse_chunk` in `types.py` applies the following fallback order for `wire_type = 2` (length-delimited) fields:

1. **Try to parse as a nested message** — if `parse_message` succeeds without errors, display recursively
2. **Try to decode as UTF-8 string** — if valid UTF-8, display as string
3. **Fall back to hex dump** — display raw bytes

When a user type *is* defined in `protobuf_config.py`, heuristics are skipped entirely and the declared type is applied directly. See [Configuration Reference](#3) and [StandardParser and Type Handlers](#4.4) for details.

Sources: [README.md:15-23](), [README.md:62-83]()

---

## Error Handling Summary

Errors are **field-scoped**: if parsing fails for one field, parsing resumes at the enclosing message level. The stack trace and a hex dump are printed in place of the failed field's output. The process exits with code `1` if any errors occurred during a run.

See [Error Handling](#2.4) for full details.

Sources: [README.md:43-60]()

---

## Key Limitations

- Field names are never recoverable from the wire format alone
- Varint signedness and zig-zag encoding cannot be auto-detected; they must be configured explicitly
- Heuristic message detection can misclassify small binary chunks as nested messages
- The programmatic API (`StandardParser`) has no stability guarantee across versions

Sources: [README.md:8-23](), [README.md:97-100]()

---

