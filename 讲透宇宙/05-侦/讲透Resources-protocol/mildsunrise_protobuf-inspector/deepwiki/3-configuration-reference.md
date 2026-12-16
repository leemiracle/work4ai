<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/protobuf-inspector · page 3 Configuration Reference · fetched 2026-11-16 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [protobuf_inspector/__main__.py](protobuf_inspector/__main__.py)

</details>



This page describes `protobuf_config.py` — the file used to supply field type definitions, enum declarations, and custom parsing functions to protobuf-inspector. It covers file discovery, the structure of the two top-level dictionaries (`types` and `native_types`), and how each is applied to the parser at startup.

For step-by-step usage examples, see the [User Guide](#2). For the internal mechanics of how types are resolved during parsing, see [StandardParser and Type Handlers](#4.4). For a detailed breakdown of each native type and how to build custom ones, see [Native Type Reference](#3.3) and [Custom Native Types](#3.4).

---

## File Discovery

The CLI searches for `protobuf_config.py` by walking **upward** from the current working directory, stopping at the filesystem mount point. The first file found is loaded; no further directories are searched.

**Config discovery sequence — `__main__.py`:**

```mermaid
flowchart TD
    START["Start: directory = \".\""]
    CHECK{"ismount(directory)?"}
    EXISTS{"exists(protobuf_config.py\nin directory)?"}
    LOAD["run_path(filename)\n→ config dict"]
    PARENT["directory = join(directory, \"..\")"]
    NOOP["config = {} (empty)"]
    DONE["Proceed with config"]

    START --> CHECK
    CHECK -->|"Yes"| NOOP
    CHECK -->|"No"| EXISTS
    EXISTS -->|"Yes"| LOAD
    EXISTS -->|"No"| PARENT
    PARENT --> CHECK
    LOAD --> DONE
    NOOP --> DONE
```

Sources: [protobuf_inspector/__main__.py:13-19]()

The file is executed via `runpy.run_path()`, so it is a plain Python script. Its global variables are captured as a dictionary. Only two variable names are significant: `types` and `native_types`.

---

## Top-Level Variables

| Variable | Type | Required | Purpose |
|---|---|---|---|
| `types` | `dict[str, dict]` | No | Define message types, field types, and enums |
| `native_types` | `dict[str, tuple]` | No | Register custom parsing functions |

### How they are applied

After loading `protobuf_config.py`, `__main__.py` merges the config into a `StandardParser` instance:

**Config application — `__main__.py`:**

```mermaid
sequenceDiagram
    participant CFG as "protobuf_config.py (config dict)"
    participant Main as "__main__.py"
    participant SP as "StandardParser (parser)"

    Main->>SP: "StandardParser() — built-in types pre-registered"
    opt "\"types\" in config"
        loop "for type, value in config[\"types\"].items()"
            Main->>Main: "assert type not in parser.types"
            Main->>SP: "parser.types[type] = value"
        end
    end
    opt "\"native_types\" in config"
        loop "for type, value in config[\"native_types\"].items()"
            Main->>SP: "parser.native_types[type] = value"
        end
    end
    Main->>SP: "ensure root_type in parser.types"
    Main->>SP: "parser.types[root_type][\"compact\"] = False"
```

Sources: [protobuf_inspector/__main__.py:22-33]()

Two important behavioral differences between the two dictionaries:

- **`types`**: Insertion is **strict** — an `assert` fires if a key already exists in `parser.types`. You cannot redefine a built-in message type name.
- **`native_types`**: Insertion is **permissive** — existing keys are silently overwritten. This allows overriding built-in native types like `varint` or `float`.

---

## The `types` Dictionary

`types` maps **type names** (strings) to **field definitions** (dicts). There are two kinds of entries:

### Message type entries

A message type entry maps integer field numbers to field specifications.

```python
types = {
  "root": {
    1: ("uint32", "timestamp"),   # (native_type, field_name)
    2: ("string", "username"),
    7: ("packed varint"),          # (native_type,) — no name
    14: ("item", "available_items"),  # "item" is another message type
  },
  "item": {
    1: ("string", "name"),
    2: ("varint", "price"),
  },
}
```

Field specifications follow this structure:

| Form | Effect |
|---|---|
| `("type_name",)` | Parse with given type; display type name in angle brackets |
| `("type_name", "field_name")` | Parse with given type; display field name instead of angle brackets |
| `"type_name"` | Equivalent to `("type_name",)` (string shorthand) |

If `"type_name"` does not match any built-in native type, the parser treats it as a **message type name** and looks it up in `parser.types`. See [Defining Messages and Fields](#3.1) for the full mechanics.

### Enum type entries

Enum entries use the key pattern `"enum <name>"` and map integer values to symbolic names:

```python
types = {
  "enum request_type": {
    1: "CONNECT",
    2: "DISCONNECT",
    3: "JOIN",
  },
}
```

To use a defined enum, reference it as `"enum request_type"` in a field specification at any varint field. See [Enum Definitions](#3.2) for details.

### The `compact` key

The special key `"compact"` inside a message type dict controls whether the message is rendered inline or block-style. The CLI unconditionally sets `parser.types[root_type]["compact"] = False` so the root message is always expanded.

Sources: [CONFIG.md:1-186](), [protobuf_inspector/__main__.py:32-33]()

---

## The `native_types` Dictionary

`native_types` maps type name strings to `(parse_function, wire_type_int)` tuples.

```python
def parse_milliseconds_timestamp(x, type):
    from time import ctime
    return ctime(x / 1000.0)

native_types = {
    "milliseconds_timestamp": (parse_milliseconds_timestamp, 0),
}
```

| Component | Description |
|---|---|
| Key (string) | The type name used in field specs inside `types` |
| `parse_function` | Callable `(value, type_str) -> str` |
| Wire type int | Must match the wire type of fields where this type is used |

Wire type integers:

| Integer | Wire type |
|---|---|
| `0` | varint |
| `1` | 64-bit |
| `2` | length-delimited |
| `5` | 32-bit |

Custom native types registered in `native_types` are stored in `parser.native_types` and are resolved by `match_native_type` during field parsing. Because insertion overwrites existing entries, built-in types such as `varint` or `float` can be replaced. See [Custom Native Types](#3.4) for the full function signature and more examples.

Sources: [CONFIG.md:188-274](), [protobuf_inspector/__main__.py:26-29]()

---

## Relationship Between Config Variables and Parser Internals

The diagram below maps configuration constructs to their runtime locations in the parser:

```mermaid
graph LR
    subgraph "protobuf_config.py"
        T["types dict"]
        NT["native_types dict"]
    end

    subgraph "StandardParser instance"
        PT["parser.types\n(dict: str → dict)"]
        PNT["parser.native_types\n(dict: str → (fn, wire_type))"]
    end

    subgraph "Resolution at parse time"
        MH["match_handler(type_str)\n→ parse_* function"]
        MNT["match_native_type(type_str)\n→ (fn, wire_type)"]
        PM["parse_message()\nfield dispatch loop"]
    end

    T -->|"merged with assert-no-collision"| PT
    NT -->|"merged with overwrite"| PNT
    PT --> MH
    PNT --> MNT
    MH --> PM
    MNT --> PM
```

Sources: [protobuf_inspector/__main__.py:22-33](), [CONFIG.md:84-107]()

---

## Quick Reference: Built-in Native Types

The following types are pre-registered in `parser.native_types` by `StandardParser` and can be used in field specs without any configuration. See [Native Type Reference](#3.3) for full descriptions.

| Wire type | Type name | Description |
|---|---|---|
| 0 | `varint` | Generic varint; displays signed and unsigned interpretations |
| 0 | `uint32`, `uint64` | Unsigned varint with size constraint |
| 0 | `int32`, `int64` | Signed varint with size constraint |
| 0 | `sint32`, `sint64` | Zigzag-decoded varint |
| 0 | `bool` | Boolean |
| 0 | `enum <name>` | Maps integer to symbolic name from `types["enum <name>"]` |
| 1 | `64bit` | Generic 8-byte value; displays as int64, uint64, double |
| 1 | `sfixed64`, `fixed64` | 64-bit integer, signed / unsigned |
| 1 | `double` | IEEE 754 double |
| 2 | `chunk` | Heuristic: try message, then UTF-8, then hex dump |
| 2 | `bytes` | Hex dump |
| 2 | `string` | Force UTF-8 decode |
| 2 | `message` | Force nested message parse with unknown type |
| 2 | `packed <T>` | Packed repeated field of type `<T>` |
| 2 | `dump` | Write raw bytes to `dump.N` file |
| 5 | `32bit` | Generic 4-byte value; displays as int32, uint32, float |
| 5 | `sfixed32`, `fixed32` | 32-bit integer, signed / unsigned |
| 5 | `float` | IEEE 754 single-precision float |

Sources: [CONFIG.md:84-107]()

---

