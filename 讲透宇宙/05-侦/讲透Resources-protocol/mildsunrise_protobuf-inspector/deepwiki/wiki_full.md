# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page covers how to install `protobuf-inspector` and what the installation provides. For information on how to use the installed command, see [Command-Line Interface](#2.1). For programmatic usage, see [Programmatic API](#2.3).

---

## Requirements

| Requirement | Value |
|---|---|
| Python version | `>= 3.3` |
| External dependencies | None |

The Python version constraint is declared in [setup.py:26]().

---

## Installing via pip

Install the package from PyPI using pip:

```
pip install protobuf-inspector
```

This registers the `protobuf_inspector` console script on your `PATH`.

Sources: [README.md:27-29](), [setup.py:6-27]()

---

## What Gets Installed

The installation provides two things:

**The `protobuf_inspector` package** — located under `protobuf_inspector/`, containing:

| Module | Role |
|---|---|
| `protobuf_inspector/__main__.py` | CLI entry point and config loading |
| `protobuf_inspector/types.py` | `StandardParser` and all `parse_*` handlers |
| `protobuf_inspector/parser.py` | `Parser` base class, handler dispatch, formatting |
| `protobuf_inspector/core.py` | Wire-level reading (`read_varint`, `read_value`, etc.) |

**The `protobuf_inspector` console script** — a shell command that invokes `protobuf_inspector.__main__:main` directly.

The entry point wiring is declared in [setup.py:16-20]():

```python
entry_points={
    'console_scripts': [
        'protobuf_inspector=protobuf_inspector.__main__:main',
    ],
},
```

Sources: [setup.py:6-27](), [README.md:31-34]()

---

## Entry Point Diagram

The following diagram shows how the installed console script maps to code.

**Console script → module resolution**

```mermaid
flowchart LR
    shell["\"protobuf_inspector\" command\n(console_scripts entry)"]
    main["\"protobuf_inspector/__main__.py\"\nfunction: main()"]
    mainpy["\"main.py\"\n(thin wrapper, calls main())"]
    parser["\"protobuf_inspector/types.py\"\nclass: StandardParser"]

    shell -->|"calls"| main
    mainpy -->|"calls main()"| main
    main -->|"imports"| parser
```

Sources: [setup.py:16-20](), [README.md:27-34](), [README.md:86-100]()

---

## Verifying Installation

After installation, confirm the command is available:

```
protobuf_inspector --help
```

Or confirm the package is importable in Python:

```python
from protobuf_inspector.types import StandardParser
```

Sources: [README.md:86-96]()

---

# Page: User Guide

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

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [my-blob](my-blob)
- [protobuf_inspector/__main__.py](protobuf_inspector/__main__.py)

</details>



This page covers every aspect of using `protobuf-inspector` as a command-line tool: how to invoke it, what arguments it accepts, how to read its output, and what the exit code means. For configuring field definitions to improve parse quality, see the Configuration Reference ([3](#3)). For using `protobuf-inspector` as a Python library instead, see Programmatic API ([2.3](#2.3)).

---

## Invocation

The package installs a single console script, `protobuf_inspector` (registered via `setup.py`). Input is always read from **stdin**; there are no file path arguments.

```
protobuf_inspector [root_type] < my-protobuf-blob
```

The only optional positional argument is `root_type`, the name of the message type to use as the top-level parse context.

| Argument | Required | Default | Description |
|---|---|---|---|
| `root_type` | No | `"root"` | Message type name to parse the input as. Must exist in `parser.types` (created empty if absent). |

Sources: [README.md:34-83](), [protobuf_inspector/__main__.py:1-37]()

---

## Argument Handling

**Diagram: argv → root_type resolution**

```mermaid
flowchart LR
    A["argv"] --> B{"len(argv) >= 2?"}
    B -->|"Yes"| C["root_type = argv[1]"]
    B -->|"No"| D["root_type = \"root\""]
    C --> E["parser.types[root_type]\ncreated as empty dict\nif not already defined"]
    D --> E
    E --> F["parser.types[root_type][\"compact\"] = False"]
```

The `compact` flag is always forced to `False` for the root type. This ensures the root message always uses the expanded multi-line output format, regardless of how compact display would otherwise be applied to nested messages.

Sources: [protobuf_inspector/__main__.py:8-33]()

---

## stdin and Binary Input

`protobuf_inspector` reads the raw binary protobuf blob from `stdin.buffer` (the unbuffered binary stream). This means the caller must ensure no text-mode line ending conversion occurs.

```
# Pipe from a file
protobuf_inspector < my-blob

# Pipe from another process
some-tool --export-proto | protobuf_inspector

# Specify a root type name other than "root"
protobuf_inspector request < my-blob
```

The full blob is passed directly to `parser.safe_call(parser.match_handler("message"), stdin.buffer, root_type)` at [protobuf_inspector/__main__.py:36]().

Sources: [protobuf_inspector/__main__.py:36](), [README.md:34-84]()

---

## Configuration Discovery

Before parsing, the CLI searches for a `protobuf_config.py` file, walking **upward** from the current working directory until a filesystem mount point is reached. The first file found is loaded; if none is found, parsing proceeds with only the built-in type handlers.

**Diagram: config file search**

```mermaid
flowchart TD
    CWD["directory = \".\""]
    CWD --> CHECK{"ismount(directory)?"}
    CHECK -->|"Yes"| STOP["No config loaded\nconfig = {}"]
    CHECK -->|"No"| EXISTS{"exists(join(directory,\n\"protobuf_config.py\"))?"}
    EXISTS -->|"Yes"| LOAD["run_path(filename)\nconfig = returned dict"]
    EXISTS -->|"No"| UP["directory = join(directory, \"..\")"]
    UP --> CHECK
    LOAD --> APPLY["Apply config[\"types\"]\nand config[\"native_types\"]\nto parser"]
```

Sources: [protobuf_inspector/__main__.py:13-29]()

---

## Output Format

The output is printed to stdout as colored, indented text. Each field in the message is displayed on its own line with:

- Field number
- Wire type hint
- Parsed value or nested block

Nested messages are shown as indented blocks. ANSI color codes are included when the terminal supports them (handled inside `parser.py`).

**Example output (from `my-blob` sample file):**

The file `my-blob` [my-blob:1-4]() contains a binary protobuf blob. Running:

```
protobuf_inspector < my-blob
```

produces a multi-line, indented representation of all fields, with heuristic guesses for any fields not defined in a `protobuf_config.py`. Fields containing embedded messages are recursively expanded; fields containing binary data that cannot be interpreted as a message or valid UTF-8 string are shown as hex dumps.

**Diagram: stdin → stdout data flow (code-level)**

```mermaid
flowchart LR
    stdin["stdin.buffer"]
    subgraph main["__main__.py: main()"]
        SC["parser.safe_call(\n  parser.match_handler(\"message\"),\n  stdin.buffer,\n  root_type\n)"]
    end
    subgraph parser["types.py: StandardParser"]
        PM["parse_message()"]
        PC["parse_chunk()"]
        PV["parse_varint()"]
    end
    stdout["stdout\n(print output + newline)"]

    stdin --> SC
    SC --> PM
    PM --> PC
    PM --> PV
    PM --> PM
    SC --> stdout
```

Sources: [protobuf_inspector/__main__.py:36](), [README.md:5-23]()

---

## Heuristic Behavior Without Config

When no `protobuf_config.py` is found (or a field has no explicit type defined), the parser applies heuristics based on wire type:

| Wire Type | Heuristic Applied |
|---|---|
| `0` (varint) | Display both signed and unsigned decimal representations |
| `1` (64-bit) | Display as `int64`, `uint64`, and `double` |
| `5` (32-bit) | Display as `int32`, `uint32`, and `float` |
| `2` (length-delimited) | Try parse as nested message → try UTF-8 string → fall back to hex dump |

This is the baseline output before any field definitions are added. Misidentifications are common for small or ambiguous chunks.

Sources: [README.md:9-19]()

---

## Exit Code

`main()` at [protobuf_inspector/__main__.py:37]() returns:

| Exit Code | Meaning |
|---|---|
| `0` | Parsing completed with no errors |
| `1` | One or more field-level parsing errors occurred |

The decision is based on `len(parser.errors_produced)`. Errors are field-scoped — parsing continues at the parent level even when a field fails — so a non-zero exit does not mean the entire output is invalid. See Error Handling ([2.4](#2.4)) for details on what errors look like in the output.

Sources: [protobuf_inspector/__main__.py:37](), [README.md:43-60]()

---

## Entry Point Wiring

There are two ways the CLI can be launched:

**Diagram: entry points to `main()`**

```mermaid
flowchart TD
    A["protobuf_inspector\n(console_scripts entry point\nregistered in setup.py)"] --> B["protobuf_inspector/__main__.py\nmain()"]
    C["main.py\n(direct script invocation)"] -->|"from protobuf_inspector.__main__ import main"| B
    B --> D["StandardParser()"]
    B --> E["stdin.buffer"]
    B --> F["exit code 0 or 1"]
```

- `main.py` [main.py:1-4]() is a thin wrapper for direct invocation (`python main.py`).
- `protobuf_inspector/__main__.py` [protobuf_inspector/__main__.py:1-40]() contains all actual logic and is also invocable via `python -m protobuf_inspector`.
- `setup.py` registers `protobuf_inspector` as a console script pointing to `protobuf_inspector.__main__:main`.

Sources: [main.py:1-4](), [protobuf_inspector/__main__.py:39-40]()

---

## Worked Example: Specifying a Root Type

If you have multiple message types defined in `protobuf_config.py`, you can select which one is used as the parse root:

```
protobuf_inspector request < my-blob
protobuf_inspector response < my-blob
```

This passes `"request"` or `"response"` as `argv[1]`, which becomes `root_type`. The type must be defined in `protobuf_config.py`; if it is not, an empty definition is created automatically at [protobuf_inspector/__main__.py:32](), which causes the fields to be parsed heuristically.

Sources: [README.md:79-83](), [protobuf_inspector/__main__.py:8-9](), [protobuf_inspector/__main__.py:32-33]()

---

# Page: Iterative Reverse-Engineering Workflow

# Iterative Reverse-Engineering Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [README.md](README.md)

</details>



This page describes the recommended workflow for using protobuf-inspector to recover an unknown protobuf schema from binary blobs. It covers the full loop: starting from a blind parse, interpreting heuristic output, adding field definitions, and re-running until the schema is fully recovered.

For CLI invocation syntax and output format details, see [2.1](#2.1). For the complete `protobuf_config.py` syntax reference, see [3](#3) and its sub-pages. For how heuristics work internally, see [4.4](#4.4).

---

## How the Loop Works

The core workflow is a read–annotate–refine cycle. Each iteration narrows the number of fields whose types are still unknown.

**Workflow: Iterative Schema Recovery**

```mermaid
flowchart TD
    A["Run protobuf_inspector\nwith no config"] --> B["Read heuristic output\n(varint, chunk, 32bit, 64bit)"]
    B --> C{"All fields\nunderstood?"}
    C -->|"Yes"| Z["Schema fully recovered"]
    C -->|"No"| D["Identify field types\nby value inspection"]
    D --> E["Add/update definitions\nin protobuf_config.py"]
    E --> F["Re-run protobuf_inspector\nwith updated config"]
    F --> G["Check output:\nerrors, label changes,\nnested messages"]
    G --> C
```

Sources: [README.md:35-41](), [CONFIG.md:1-35]()

---

## Step 1: First Run — Blind Heuristic Parse

Run the tool with no `protobuf_config.py` present:

```
protobuf_inspector < my-blob
```

The parser (`StandardParser` in `protobuf_inspector/types.py`) applies heuristics via `parse_chunk` for every length-delimited field. The output uses angle-bracket labels to indicate that a type was guessed rather than declared:

```
root:
    1 <varint> = 1469046243471
    2 <chunk> = "kotlin46"
    7 <chunk> = bytes (5)
        0000   00 01 03 04 07                                                           .....
    9 <varint> = 250
    10 <32bit> = 0x43480000 / 1128792064 / 200.000
    14 <chunk> = message:
        1 <chunk> = "POKECOIN"
```

**Reading the angle-bracket labels:**

| Label shown | What it means | Defined by |
|---|---|---|
| `<varint>` | Wire type 0; sign/encoding unknown | `parse_varint` in `types.py` |
| `<chunk>` | Wire type 2; type guessed by `parse_chunk` | `parse_chunk` in `types.py` |
| `<32bit>` | Wire type 5; shown as hex + int32 + float | `parse_32bit` in `types.py` |
| `<64bit>` | Wire type 1; shown as hex + int64 + double | `parse_64bit` in `types.py` |
| `message:` | `parse_chunk` tried to parse as nested message and succeeded | `parse_message` in `types.py` |

When a label is *not* in angle brackets (e.g., `timestamp`, `username`), it was declared in `protobuf_config.py` with an explicit name.

Sources: [README.md:8-23](), [CONFIG.md:18-33]()

---

## Step 2: Identifying Field Types

Examine the heuristic output and cross-reference with domain knowledge about the data. Common patterns:

| Observation | Likely type | Action |
|---|---|---|
| Large `<varint>` (e.g., `1469046243471`) | Millisecond timestamp | Declare `uint64` or a custom native type |
| `<varint>` with value 0 or 1 only | Boolean | Declare `bool` |
| `<32bit>` where the float column looks right | Float | Declare `float` |
| `<32bit>` where the integer column looks right | `fixed32` or `sfixed32` | Declare accordingly |
| `<varint>` with large negative values via two's complement | Signed with zigzag | Declare `sint32` or `sint64` |
| `<chunk>` auto-decoded as string | UTF-8 string | Declare `string` to suppress guessing |
| `<chunk>` decoded as `bytes (N)` with regular structure | Packed repeated | Declare `packed <T>` |
| `<chunk>` decoded as `message:` | Nested message | Declare a new message type name |
| `<chunk>` decoded as `bytes (N)` with no obvious structure | Unknown binary | Use `dump` to extract to file |

### Forcing a Specific Interpretation

Sometimes the heuristic gets the wrong answer. Use these override types to force a specific view:

- `bytes` — bypass all guessing; show raw hexdump
- `message` — force nested message parse; if it fails, the error explains why
- `dump` — write raw bytes to `dump.0`, `dump.1`, etc. for external analysis

Sources: [README.md:64-77](), [CONFIG.md:84-106]()

---

## Step 3: Writing `protobuf_config.py`

Create `protobuf_config.py` in the working directory (or any parent directory — the tool searches upward). Define a `types` dict mapping message names to field-number dictionaries.

**Config file discovery path (from `__main__.py`):**

```mermaid
flowchart LR
    CWD["Current working directory"] --> P1["Check for\nprotobuf_config.py"]
    P1 -->|"Found"| LOAD["Load via runpy.run_path()\nExtract 'types' and 'native_types'"]
    P1 -->|"Not found,\nnot mount point"| UP["Move to parent\ndirectory"]
    UP --> P1
    UP2["Mount point\nreached"] --> NONE["No config loaded\nUse empty types dict"]
```

Sources: [protobuf_inspector/__main__.py](), [README.md:25-41]()

**Anatomy of a `protobuf_config.py` entry:**

```python
types = {
  "root": {
    1: ("uint32", "timestamp"),   # (type, field_name)
    2: ("string", "username"),
    7: ("packed varint"),         # name omitted — angle brackets shown
    10: ("float"),
    14: ("item", "available_items"),  # "item" is a message type, not a native type
  },
  "item": {
    1: ("string", "name"),
    2: ("varint", "price"),
  },
}
```

Each value in the field-number dict is either a `str` (type only) or a `(str, str)` tuple (type, name). If a type string matches no entry in `parser.native_types`, the parser treats it as a message type name and looks it up in `parser.types`.

Sources: [CONFIG.md:41-66](), [CONFIG.md:109-148]()

---

## Step 4: Re-run and Compare

After saving `protobuf_config.py`, re-run the same command:

```
protobuf_inspector < my-blob
```

Declared fields now show without angle brackets. Errors from wrong type declarations appear inline with a stack trace and hexdump — the parse continues at the parent level regardless.

**Before and after declaring fields:**

```
# Before (heuristic):
    1 <varint> = 1469046243471
    10 <32bit> = 0x43480000 / 1128792064 / 200.000
    14 <chunk> = message:
        1 <chunk> = "POKECOIN"

# After (declared in protobuf_config.py):
    1 timestamp = 1469046243471
    10 <float> = 200.000
    14 available_items = item(1 name = "POKECOIN")
```

Key things to look for on each re-run:

- **Angle brackets removed** — field was recognized and parsed by the declared handler
- **Inline error + hexdump** — declared type is wrong; revisit
- **`compact` inline display** for nested messages — indicates no errors and message is simple
- **New fields visible** — previously masked fields may become visible once a containing message is correctly declared

Sources: [CONFIG.md:68-82](), [CONFIG.md:148-161](), [README.md:43-60]()

---

## Decision Guide for Common Situations

**Deciding how to handle a `<chunk>` field:**

```mermaid
flowchart TD
    CHUNK["<chunk> field encountered\nin heuristic output"]
    CHUNK --> Q1{"Auto-decoded as\n'message:'?"}
    Q1 -->|"Yes, structure\nlooks right"| MSG["Declare as a named\nmessage type"]
    Q1 -->|"Yes, but structure\nlooks wrong"| BYTES["Declare 'bytes' to\nsee raw hexdump"]
    Q1 -->|"No — decoded as\na string"| Q2{"Is it always\nvalid UTF-8?"}
    Q2 -->|"Yes"| STR["Declare 'string'"]
    Q2 -->|"No"| Q3{"Regular binary\nstructure?"}
    Q1 -->|"No — decoded as\n'bytes (N)'"| Q3
    Q3 -->|"Looks like repeated\nencoded values"| PACK["Declare 'packed <T>'\nfor the element type"]
    Q3 -->|"Opaque binary"| DUMP["Declare 'dump' to\nextract to file,\nthen inspect externally"]
```

**Deciding how to handle a `<varint>` field:**

```mermaid
flowchart TD
    V["<varint> field\nshowing both signed\nand unsigned values"]
    V --> QZ{"Could the value\nbe negative via\nzigzag?"}
    QZ -->|"Yes"| SINT["Declare 'sint32' or\n'sint64'"]
    QZ -->|"No"| QS{"Is value always\nnon-negative?"}
    QS -->|"Yes"| QSZ{"Known 32-bit\nmax?"}
    QSZ -->|"Yes"| U32["Declare 'uint32'"]
    QSZ -->|"No"| U64["Declare 'uint64'"]
    QS -->|"No"| QSN{"Two's complement\nnegative values\npossible?"}
    QSN -->|"Yes"| INT["Declare 'int32' or\n'int64'"]
    QSN -->|"Unsure"| KEEP["Leave as 'varint'\n(shows both interpretations)"]
```

Sources: [README.md:64-77](), [CONFIG.md:84-106]()

---

## Full Worked Example

The following maps the complete CONFIG.md tutorial to the code entities involved at each step.

| Iteration | Action in `protobuf_config.py` | Code path invoked | Output change |
|---|---|---|---|
| 0 (blind) | No config | `parse_chunk` heuristics for all fields | All fields show `<type>` |
| 1 | Add `1: ("uint32", "timestamp")` | `parse_varint` with `uint32` constraint | `1 timestamp = ...` |
| 1 | Add `2: ("string", "username")` | `parse_chunk` → forced UTF-8 path | `2 username = "..."` |
| 1 | Add `7: ("packed varint")` | `parse_packed` over varint elements | `7 <packed varint> = [0, 1, 3, 4, 7]` |
| 1 | Add `10: ("float")` | `parse_32bit` with `float` mode | `10 <float> = 200.000` |
| 2 | Add `14: ("item", "available_items")` + define `"item"` type | `parse_message` with `"item"` type dict | `14 available_items = item(...)` |
| 2 | Add `"item": {1: ("string", "name"), 2: ("varint", "price")}` | Nested `parse_message` for `"item"` | Fields inside item labeled |
| 3 | Define `parse_milliseconds_timestamp` + add to `native_types` | Custom function registered in `parser.native_types` | `1 timestamp = Wed Jul 20 ...` |

Sources: [CONFIG.md:34-274](), [README.md:35-41]()

---

## Tips for Faster Schema Recovery

These are taken from the README "Tricks" section ([README.md:63-84]()):

1. **Zigzag uncertainty**: If a varint is not obviously zigzag-encoded but sign is unclear, leave it as `varint`. Only switch to `sint32`/`sint64` once you are confident about zigzag encoding.

2. **Forcing raw view**: If `parse_chunk` wrongly identifies a field as a packed array or nested message, declare `bytes` to see the raw hexdump and inspect manually.

3. **Extracting for external tools**: Declare a field as `dump` to write its raw bytes to `dump.0`, `dump.1`, etc. Use this for blobs that need to be analyzed with other tools (e.g., another protobuf decoder, a hex editor).

4. **Multiple root types**: If you have many message types defined and want to parse a blob as something other than `root`, pass the type name as a positional argument:
   ```
   protobuf_inspector request < my-blob
   ```
   This causes `__main__.py` to call `match_handler("message")` with the named type rather than `"root"`.

Sources: [README.md:63-84]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [protobuf_inspector/__main__.py](protobuf_inspector/__main__.py)
- [protobuf_inspector/types.py](protobuf_inspector/types.py)

</details>



This page documents how to use `protobuf_inspector` as a Python library rather than through the CLI. It covers importing `StandardParser`, configuring it, invoking parsing, and interpreting the result. For CLI usage, see [2.1](#2.1). For configuration file syntax used with the CLI, see [3](#3).

> **Stability note:** The library was not originally designed for programmatic use. The API may change between releases. The `protobuf_inspector/__main__.py` module is the authoritative reference for how the parser is assembled and invoked.

---

## Entry Point: `StandardParser`

The single public class for programmatic use is `StandardParser`, defined in `protobuf_inspector/types.py`.

**Minimal working example** (from [README.md:89-95]()):

```python
from protobuf_inspector.types import StandardParser

parser = StandardParser()
with open('my-blob', 'rb') as fh:
    output = parser.parse_message(fh, "message")
print(output)
```

The call to `parse_message` reads all bytes from `fh` treating the content as a protobuf message of the named type, and returns a formatted string.

Sources: [README.md:85-100](), [protobuf_inspector/types.py:9-33]()

---

## Class and Method Map

**Diagram: Core API Surface**

```mermaid
classDiagram
    class Parser {
        +types dict
        +native_types dict
        +errors_produced list
        +safe_call(handler, data, args)
        +match_handler(type, wire_type)
        +match_native_type(type)
        +hex_dump(file)
    }
    class StandardParser {
        +message_compact_max_lines int
        +packed_compact_max_lines int
        +dump_prefix str
        +dump_index int
        +parse_message(file, gtype, endgroup)
        +parse_chunk(file, type)
        +parse_varint(x, type)
        +parse_32bit(x, type)
        +parse_64bit(x, type)
        +parse_packed(file, gtype)
        +parse_string(file, type)
        +parse_bytes(file, type)
        +parse_dump(file, type)
        +parse_enum(x, type)
    }
    Parser <|-- StandardParser
```

Sources: [protobuf_inspector/types.py:9-33](), [protobuf_inspector/parser.py]()

---

## `parse_message` — Primary Parsing Method

**Signature** ([protobuf_inspector/types.py:49]()):

```python
def parse_message(self, file, gtype, endgroup=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `file` | file-like object | Open in binary mode (`'rb'`). Reads until EOF or end-group marker. |
| `gtype` | `str` | Name of the message type to use. Must exist in `parser.types` or be `"message"` (the default catch-all). |
| `endgroup` | `list` or `None` | Internal use for protobuf groups. Pass `None` from user code. |

**Return value:** A formatted `str` containing the human-readable representation of the message. The string may contain ANSI escape codes for color. If the message is short enough (≤ `message_compact_max_lines` fields), it is returned as a single-line `"typename(field=value, ...)"` string; otherwise, it is a multi-line indented block.

**Raises:** `Exception` if `gtype` is not in `parser.types` and is not the default handler string.

Sources: [protobuf_inspector/types.py:49-89]()

---

## Configuring the Parser

After constructing `StandardParser()`, populate `parser.types` and `parser.native_types` before calling `parse_message`. These are plain Python dicts and can be assigned to directly.

### `parser.types`

Maps message type names to their field definitions. Each key is a type name (`str`), and its value is a dict mapping field numbers (`int`) to type strings or `(type, label)` tuples.

```python
parser.types["MyRequest"] = {
    1: "string",
    2: ("uint32", "user_id"),
    3: ("MyResponse", "response"),
}
```

The `"message"` type (an empty dict `{}`) is pre-registered by `StandardParser.__init__` and acts as the untyped catch-all. Setting `"compact": False` on a type dict disables single-line compaction for that type — the CLI does this for the root type ([protobuf_inspector/__main__.py:33]()).

### `parser.native_types`

Maps type name strings to `(handler_function, wire_type_int)` tuples. All built-in types are pre-registered here by `StandardParser.__init__` ([protobuf_inspector/types.py:25-33]()). You can override or extend by assigning directly:

```python
parser.native_types["my_type"] = (my_parse_function, 2)  # wire type 2 = length-delimited
```

For detailed field type definitions and enum configuration, see [3.1](#3.1) and [3.2](#3.2). For custom native types, see [3.4](#3.4).

Sources: [protobuf_inspector/types.py:9-34](), [protobuf_inspector/__main__.py:21-33]()

---

## Parser Initialization Flow

**Diagram: Sequence from construction to result**

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant SP as "StandardParser (types.py)"
    participant P as "Parser base (parser.py)"
    participant PM as "parse_message()"
    participant SC as "safe_call()"

    U->>SP: "StandardParser()"
    SP->>P: "super().__init__()\ninitializes types, native_types, errors_produced"
    SP->>SP: "registers all parse_* into native_types"
    SP->>SP: "types['message'] = {}"

    U->>SP: "parser.types['MyMsg'] = {...}"
    U->>SP: "parser.native_types['my_type'] = (...)"

    U->>SP: "parse_message(fh, 'MyMsg')"
    SP->>PM: "reads fields via read_identifier + read_value"
    PM->>SC: "safe_call(handler, raw_value, type)"
    SC-->>PM: "formatted string or error block"
    PM-->>U: "complete formatted string"
```

Sources: [protobuf_inspector/types.py:11-33](), [protobuf_inspector/types.py:49-89](), [protobuf_inspector/__main__.py:21-37]()

---

## Error Handling in Programmatic Use

`parse_message` does not raise exceptions for field-level parse errors. Instead, errors are caught by `safe_call` ([protobuf_inspector/parser.py]()) and appended to `parser.errors_produced`. The formatted string returned by `parse_message` will contain the stack trace and hex dump inline where the failing field would have appeared.

After calling `parse_message`, check `parser.errors_produced` to determine if any errors occurred:

```python
output = parser.parse_message(fh, "MyMsg")
print(output)
if parser.errors_produced:
    print(f"{len(parser.errors_produced)} parse error(s) occurred")
```

The CLI maps this to a non-zero exit code ([protobuf_inspector/__main__.py:37]()). `errors_produced` is a list that accumulates errors across multiple calls on the same parser instance.

For the full description of error isolation behavior, see [2.4](#2.4).

Sources: [protobuf_inspector/__main__.py:36-37](), [README.md:43-60]()

---

## Relationship to CLI Internals

The CLI (`__main__.py`) is a reference implementation of programmatic use. The key steps it performs that are also relevant to library users:

**Diagram: CLI vs. library setup compared**

```mermaid
flowchart TD
    subgraph "CLI (__main__.py)"
        C1["StandardParser()"]
        C2["load protobuf_config.py\nvia runpy.run_path()"]
        C3["populate parser.types\nparser.native_types"]
        C4["parser.types[root_type]['compact'] = False"]
        C5["safe_call(match_handler('message'),\nstdin.buffer, root_type)"]
        C6["check errors_produced\nfor exit code"]
        C1 --> C2 --> C3 --> C4 --> C5 --> C6
    end

    subgraph "Library (user code)"
        L1["StandardParser()"]
        L2["manually assign\nparser.types[...]\nparser.native_types[...]"]
        L3["parse_message(fh, type_name)"]
        L4["check errors_produced\nif needed"]
        L1 --> L2 --> L3 --> L4
    end
```

The CLI uses `safe_call(parser.match_handler("message"), stdin.buffer, root_type)` rather than calling `parse_message` directly ([protobuf_inspector/__main__.py:36]()). Both approaches are equivalent for well-formed input; calling `parse_message` directly is simpler for library use.

Sources: [protobuf_inspector/__main__.py:1-40](), [README.md:85-100]()

---

## Instance Attributes of Note

| Attribute | Default | Description |
|-----------|---------|-------------|
| `parser.types` | `{"message": {}}` | Message type registry. Extend with field definitions. |
| `parser.native_types` | All built-in types | Wire-type handler registry. Override to add custom types. |
| `parser.errors_produced` | `[]` | Accumulates error records from `safe_call`. |
| `parser.message_compact_max_lines` | `4` | Max fields before a message is printed multi-line. |
| `parser.packed_compact_max_lines` | `20` | Max elements before a packed field is printed multi-line. |
| `parser.dump_prefix` | `"dump."` | Filename prefix for `dump` typed fields. |
| `parser.dump_index` | `0` | Auto-incrementing suffix for dump files. |

Sources: [protobuf_inspector/types.py:11-34]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [protobuf_inspector/__main__.py](protobuf_inspector/__main__.py)
- [protobuf_inspector/parser.py](protobuf_inspector/parser.py)

</details>



This page describes how `protobuf-inspector` reports and isolates parsing failures at runtime: what triggers an error, what the user sees, how parsing continues after one, and what the exit code signals. For information on how field types are resolved (which can itself trigger errors), see [Field Type Resolution](#3.1). For the programmatic API, see [Programmatic API](#2.3).

---

## Scope of an Error

Errors in `protobuf-inspector` are **field-scoped**. When an exception is raised while parsing a single field, parsing stops for that field and its contents, but resumes normally for all sibling fields and parent messages.

This means a single corrupt or mistyped field does not abort the entire parse. The rest of the message is still decoded and printed.

---

## The `safe_call` Mechanism

All handler invocations go through `safe_call` in [protobuf_inspector/parser.py:66-79](). This function is the single point that enforces field-scoped isolation.

**What `safe_call` does:**

1. Attempts to buffer the raw input bytes by calling `x.read()` before invoking the handler. This allows the hex dump to show the full input chunk even if the handler only partially consumed it.
2. Calls the handler. If it succeeds, returns its output normally.
3. On any exception:
   - Appends the exception to `self.errors_produced` ([parser.py:19]()).
   - Generates a hex dump of the input bytes, with the position where the stream was left (via `x.tell()`) used as a visual marker — bytes at or after that position are dimmed using `dim()` to indicate unread data.
   - Returns a formatted error string containing the `ERROR` label, the full Python stack trace (via `format_exc()`), and the hex dump if available.

The returned error string is inserted into the output exactly where the field's value would have appeared. Because it is a return value rather than a raised exception, the caller (`parse_message`) continues iterating over subsequent fields.

**Error output format:**

```
ERROR: <stack trace>

<hex dump, with unread bytes dimmed>
```

The `ERROR` label is colored using `fg1()` (ANSI red). The hex dump is indented to match the surrounding output tree.

Sources: [protobuf_inspector/parser.py:66-79](), [protobuf_inspector/parser.py:49-62]()

---

## What Triggers an Error

| Situation | Example |
|---|---|
| Declared type does not match wire type | Field declared `uint32` but encoded as 64-bit |
| Varint value exceeds declared bit width | `uint32` but varint value > 2³²−1 |
| Forced `message` parse fails | Field declared `message` but bytes are not valid protobuf |
| Forced `string` parse fails | Field declared `string` but bytes are not valid UTF-8 |
| Custom native type raises an exception | User-supplied parser function throws |
| Wire-level read error | Truncated data, invalid varint encoding |

In the heuristic path (no configuration), the cascade in `parse_chunk` is designed so that failures are caught internally before reaching `safe_call`; only the outermost parse is wrapped. Explicitly declared types bypass that cascade and can surface errors directly.

Sources: [README.md:44-60](), [protobuf_inspector/parser.py:66-79]()

---

## Error Propagation Flow

**Diagram: safe_call isolation at the field level**

```mermaid
flowchart TD
    PM["parse_message()\niterates fields"]
    SC["safe_call(handler, data, *args)"]
    BUF["buffer input bytes\n(x.read())"]
    CALL["handler(x, *args)"]
    OK["return handler output\n(normal field value)"]
    ERR["exception raised"]
    APPEND["errors_produced.append(e)"]
    HEX["hex_dump(BytesIO(chunk), x.tell())\nmark = bytes consumed"]
    FMT["return formatted error string\n'ERROR: <traceback>\\n\\n<hexdump>'"]
    NEXT["continue to next field"]

    PM --> SC
    SC --> BUF
    BUF --> CALL
    CALL -->|"success"| OK
    CALL -->|"exception"| ERR
    ERR --> APPEND
    APPEND --> HEX
    HEX --> FMT
    FMT --> NEXT
    OK --> NEXT
```

Sources: [protobuf_inspector/parser.py:66-79]()

---

## The `errors_produced` List

`self.errors_produced` is a plain Python list initialized in `Parser.__init__` ([parser.py:19]()). Every exception caught by `safe_call` is appended to it. Its only role in the base class is accumulation.

The CLI layer ([protobuf_inspector/__main__.py:37]()) checks its length after the parse completes:

```
return 1 if len(parser.errors_produced) else 0
```

This means the **exit code** is:

| Exit code | Meaning |
|---|---|
| `0` | Parse completed with no errors |
| `1` | One or more fields produced errors |

When using the programmatic API, callers can inspect `parser.errors_produced` directly after calling `parse_message` to determine whether any failures occurred.

Sources: [protobuf_inspector/__main__.py:35-40](), [protobuf_inspector/parser.py:19]()

---

## Hex Dump Marker

When an error occurs on a length-delimited field (i.e., a bufferable `BytesIO` chunk), the hex dump shows the full bytes of that field's value. Bytes that were consumed before the error are shown normally; bytes at the position where the stream stopped (`x.tell()`) and beyond are rendered in dim text using `dim()` from [parser.py:106-108]().

This makes it visually clear how far the parser got before it failed.

**Diagram: hex_dump mark position**

```mermaid
flowchart LR
    subgraph "hex_dump(file, mark=x.tell())"
        A["bytes 0 .. mark-1\n(normal brightness)"]
        B["bytes mark .. end\n(dim — unread)"]
    end
    A --> B
```

If the input could not be buffered (e.g., it was a plain stream rather than a `BytesIO`), the `chunk is False` guard ([parser.py:78]()) skips the hex dump and only the stack trace is printed.

Sources: [protobuf_inspector/parser.py:49-62](), [protobuf_inspector/parser.py:66-79]()

---

## Code Entity Map

**Diagram: error handling code entities and their relationships**

```mermaid
graph TD
    main["__main__.py\nmain()"]
    SP["StandardParser\n(types.py)"]
    P["Parser\n(parser.py)"]
    SC["Parser.safe_call()"]
    EP["Parser.errors_produced\n(list)"]
    HD["Parser.hex_dump()"]
    FE["format_exc()\n(traceback module)"]
    DIM["dim()\nANSI formatting"]
    EXITCODE["exit code 0 or 1"]
    OUTPUT["error string\nin place of field value"]

    main -->|"calls"| SC
    SP -->|"inherits"| P
    P -->|"owns"| SC
    P -->|"owns"| EP
    P -->|"owns"| HD
    SC -->|"appends to"| EP
    SC -->|"calls on failure"| HD
    SC -->|"calls on failure"| FE
    HD -->|"uses"| DIM
    SC -->|"returns"| OUTPUT
    main -->|"len(errors_produced) > 0"| EXITCODE
```

Sources: [protobuf_inspector/parser.py:1-113](), [protobuf_inspector/__main__.py:1-40]()

---

# Page: Configuration Reference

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

# Page: Defining Messages and Fields

# Defining Messages and Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)

</details>



This page covers the structure and syntax of the `types` dictionary inside `protobuf_config.py` — the primary mechanism for telling `protobuf-inspector` what each field in a protobuf message means. It explains how to name messages, declare fields by number, assign types, attach human-readable field names, and compose nested message structures.

For how `protobuf_config.py` is discovered and loaded at runtime, see the parent section [Configuration Reference](#3). For the full list of built-in type strings you can assign to fields, see [Native Type Reference](#3.3). For enum definitions, see [Enum Definitions](#3.2). For custom native types, see [Custom Native Types](#3.4).

---

## The `types` Dictionary

`protobuf_config.py` must expose a top-level variable named `types`. It is a Python `dict` mapping **message type name strings** to **field definition dicts**.

```
types = {
    "<message_name>": {
        <field_number>: <field_spec>,
        ...
    },
    ...
}
```

When `protobuf-inspector` encounters a message of a given type name (starting from `"root"` by default), it looks up that name in `parser.types` to resolve each field's declared type. This lookup happens inside `match_handler()` in [protobuf_inspector/parser.py]().

Sources: [CONFIG.md:10-15](), [CONFIG.md:109-147]()

---

## Field Specification Syntax

Each entry in a message's field dict maps an **integer field number** to a **field spec**. There are two forms:

| Form | Syntax | Effect |
|---|---|---|
| Type only | `field_number: ("type_string")` | Parse with given type; field label shows `<type_string>` |
| Type + name | `field_number: ("type_string", "field_name")` | Parse with given type; field label shows `field_name` |

The field name is purely cosmetic — it appears in place of the angle-bracket type label in the output, but has no effect on how the value is parsed.

**Examples:**

```python
types = {
    "root": {
        1: ("uint32"),              # type only
        2: ("string", "username"), # type + human-readable name
        7: ("packed varint"),      # type only, no name
        10: ("float"),
    },
}
```

**Before naming:**
```
1 <uint32> = 1469046243471
2 <string> = "kotlin46"
```

**After adding names:**
```
1 timestamp = 1469046243471
2 username = "kotlin46"
```

Sources: [CONFIG.md:41-82]()

---

## How Type Strings Are Resolved

When a field spec is encountered during parsing, the type string is matched first against `parser.native_types` (built-in handlers like `uint32`, `string`, `float`, etc.), and if not found there, it is treated as a **message type name** to look up recursively in `parser.types`.

**Resolution flow:**

```mermaid
flowchart TD
    FIELDSPEC["Field spec encountered\n(field_number, type_string)"]
    FIELDSPEC --> NATIVE{"type_string in\nparser.native_types?"}
    NATIVE -->|"Yes"| CALL["Call registered\nnative type handler"]
    NATIVE -->|"No"| MSGTYPE{"type_string in\nparser.types?"}
    MSGTYPE -->|"Yes"| PARSEMSG["parse_message()\nwith named type"]
    MSGTYPE -->|"No"| ERROR["KeyError —\nunknown type"]
```

This is implemented in `match_handler()` in [protobuf_inspector/parser.py]() and invoked from `parse_message()` in [protobuf_inspector/types.py]().

Sources: [CONFIG.md:109-147](), [protobuf_inspector/types.py](), [protobuf_inspector/parser.py]()

---

## Nested Message Types

To declare that a length-delimited field contains a sub-message of a known type, use the name of another entry in `types` as the type string. `protobuf-inspector` will recursively parse the bytes of that field using the referenced message's field definitions.

**Example — defining a nested `item` message:**

```python
types = {
    "root": {
        1:  ("uint32", "timestamp"),
        2:  ("string", "username"),
        14: ("item",   "available_items"),  # references the "item" message type
    },
    "item": {
        1: ("string", "name"),
        2: ("varint", "price"),
    },
}
```

Field `14` in `root` is length-delimited. Because `"item"` is not a native type, the parser calls `parse_message()` with the `"item"` type, which applies the `item` field definitions to the embedded bytes.

**Output:**
```
14 available_items = item(1 name = "POKECOIN")
14 available_items = item(1 name = "STARDUST", 2 price = 100)
```

Sources: [CONFIG.md:109-161]()

---

## Structure Diagram

The following diagram maps the `types` dict structure to the code entities that consume it.

```mermaid
graph TD
    subgraph "protobuf_config.py"
        TYPES["types dict\n{message_name -> {field_num -> field_spec}}"]
    end

    subgraph "__main__.py"
        LOAD["runpy.run_path()\nconfig loading loop"]
        ASSIGN["parser.types[k] = v\nassert no collision"]
    end

    subgraph "parser.py — Parser"
        PTYPES["parser.types\ndict registry"]
        MH["match_handler(type_name)\nresolves string to callable"]
    end

    subgraph "types.py — StandardParser"
        PM["parse_message(stream, type_name)\niterates field_number -> field_spec"]
    end

    TYPES --> LOAD
    LOAD --> ASSIGN
    ASSIGN --> PTYPES
    PTYPES --> MH
    MH -->|"type_name is native"| NATIVE["native type handler"]
    MH -->|"type_name in parser.types"| PM
    PM -->|"recurse for nested message"| PM
```

Sources: [protobuf_inspector/__main__.py](), [protobuf_inspector/parser.py](), [protobuf_inspector/types.py]()

---

## Field Spec Anatomy Diagram

```mermaid
flowchart LR
    FIELDNUM["Integer key\nfield_number\ne.g. 14"]
    TUPLE["Tuple value\nfield_spec"]
    TYPE["Element 0\ntype string\ne.g. \"item\", \"uint32\",\n\"packed varint\""]
    NAME["Element 1 (optional)\nfield name string\ne.g. \"available_items\""]

    FIELDNUM -->|"maps to"| TUPLE
    TUPLE --> TYPE
    TUPLE --> NAME

    TYPE -->|"native type"| NATIVEH["Native handler\nin parser.native_types"]
    TYPE -->|"other string"| MSGH["Message type\nin parser.types"]
    NAME -->|"cosmetic label\nin output only"| OUTPUT["Printed field label\ne.g. '14 available_items = ...'"]
```

Sources: [CONFIG.md:41-82](), [CONFIG.md:109-147]()

---

## Summary Table

| Concept | Syntax | Notes |
|---|---|---|
| Top-level variable | `types = { ... }` | Must be named `types` |
| Message definition | `"message_name": { ... }` | Keys are strings; `"root"` is the default entry point |
| Field without name | `field_num: ("type")` | Label shown as `<type>` |
| Field with name | `field_num: ("type", "name")` | Label shown as `name`; no parsing effect |
| Nested message | `field_num: ("other_msg_name", ...)` | `other_msg_name` must exist as a key in `types` |
| Unknown fields | *(omit from dict)* | Heuristic parsing applies (see [Overview](#1)) |

Sources: [CONFIG.md:1-82](), [CONFIG.md:109-161]()

---

# Page: Enum Definitions

# Enum Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)

</details>



This page describes how to define and use enum types in `protobuf_config.py`. Enums let you map raw integer varint values to symbolic string names, making output more readable when a field carries a known set of discrete values.

For the broader configuration file structure and how it is discovered at runtime, see [Configuration Reference](#3). For defining message types and general field type syntax, see [Defining Messages and Fields](#3.1). For all available non-enum built-in types, see [Native Type Reference](#3.3).

---

## What an Enum Does

In the protobuf wire format, enum fields are transmitted as varints (wire type 0). Without a schema, the inspector displays them as raw integers. An enum definition tells the parser to replace that integer with a human-readable identifier in the output.

**Without enum definition:**
```
9 <varint> = 3
```

**With enum definition:**
```
9 request_type = JOIN
```

---

## Defining an Enum

Enum types live in the top-level `types` dictionary in `protobuf_config.py`, alongside message type definitions. The key that identifies an enum entry uses the prefix `"enum "` followed by the enum's name. The value is a plain dictionary mapping integer values to their symbolic name strings.

[CONFIG.md:163-185]()

```python
types = {
  "root": {
    # ...
  },

  "enum request_type": {
    1: "CONNECT",
    2: "DISCONNECT",
    3: "JOIN",
    4: "LEAVE",
    5: "TALK",
  },
}
```

The integers on the left are the raw varint values that will appear on the wire. The strings on the right are the identifiers displayed in output.

---

## Referencing an Enum from a Field

To use a defined enum, specify `"enum <name>"` as the type string for a varint field in any message definition. The name must match exactly what appears after `"enum "` in the `types` key.

```python
types = {
  "root": {
    9: ("enum request_type", "request_type"),
  },

  "enum request_type": {
    1: "CONNECT",
    2: "DISCONNECT",
    3: "JOIN",
    4: "LEAVE",
    5: "TALK",
  },
}
```

The second element of the tuple (`"request_type"` above) is an optional display name for the field. See [Defining Messages and Fields](#3.1) for details on the `(type, name)` tuple syntax.

---

## Key Naming Convention

The `"enum "` prefix in the `types` dictionary key is what distinguishes an enum definition from a message definition. The parser identifies any key starting with `"enum "` as an enum rather than a message type.

**Diagram: Enum Lookup Flow**

```mermaid
flowchart TD
    FIELD["Field encountered\n(field_number, wire_type=0, raw_int)"]
    LOOKUP{"Field type string\nin types dict?"}
    ISVARINT{"Wire type\n== 0?"}
    ISENUMTYPE{"Type string\nstarts with 'enum '?"}
    ENUMDICT{"'enum <name>'\nkey in types?"}
    RESOLVE["Look up integer\nin enum dict\n→ symbolic name string"]
    FALLBACK["Parse as plain\nvarint (no enum mapping)"]
    OUTPUT["Display symbolic name\nin output"]

    FIELD --> LOOKUP
    LOOKUP -->|"Yes"| ISVARINT
    ISVARINT -->|"Yes"| ISENUMTYPE
    ISENUMTYPE -->|"Yes: 'enum <name>'"| ENUMDICT
    ENUMDICT -->|"Found"| RESOLVE
    RESOLVE --> OUTPUT
    ENUMDICT -->|"Not found"| FALLBACK
    ISENUMTYPE -->|"No"| FALLBACK
    ISVARINT -->|"No (wrong wire type)"| FALLBACK
    LOOKUP -->|"No"| FALLBACK
```

Sources: [CONFIG.md:163-185]()

---

## Enum vs. Message Entry Structure

Both enums and messages use the `types` dictionary, but their internal structure differs:

| Aspect | Message entry | Enum entry |
|---|---|---|
| Key format | `"<name>"` (e.g. `"item"`) | `"enum <name>"` (e.g. `"enum request_type"`) |
| Value type | `dict[int, tuple]` — field number → type info | `dict[int, str]` — wire value → identifier string |
| Used from field as | `"item"` | `"enum request_type"` |
| Wire type | 2 (length-delimited) | 0 (varint) |

---

## Relationship Between Configuration Entries and the Parser

**Diagram: types dict entries and their roles in `StandardParser`**

```mermaid
flowchart LR
    subgraph protobuf_config["protobuf_config.py — types dict"]
        MSG["\"root\": { 9: (\"enum request_type\", ...) }"]
        ENUMDEF["\"enum request_type\": { 1: \"CONNECT\", ... }"]
    end

    subgraph parser["StandardParser (types.py)"]
        PT["parser.types\n(populated from config)"]
        MATCH["match_handler(type_str)\nresolves 'enum request_type'"]
        PARSE_VARINT["parse_varint()\n→ reads raw integer"]
        ENUM_LOOKUP["enum value dict lookup\nint → str"]
    end

    MSG -->|"loaded into"| PT
    ENUMDEF -->|"loaded into"| PT
    PT --> MATCH
    MATCH --> PARSE_VARINT
    PARSE_VARINT --> ENUM_LOOKUP
    ENUM_LOOKUP -->|"symbolic name"| OUTPUT["formatted output"]
```

Sources: [CONFIG.md:163-185]()

---

## Behavior for Unknown Values

If a varint value appears on the wire that does not exist as a key in the enum's dictionary, the parser displays the raw integer rather than a symbolic name. No error is raised; the output simply shows the unmapped integer.

---

## Complete Example

Building on the example from `CONFIG.md`, here is a self-contained configuration showing an enum definition alongside a message definition:

[CONFIG.md:163-185]()

```python
types = {
  "root": {
    1:  ("uint32", "timestamp"),
    2:  ("string", "username"),
    9:  ("enum request_type", "request_type"),
    14: ("item", "available_items"),
  },
  "item": {
    1: ("string", "name"),
    2: ("varint", "price"),
  },
  "enum request_type": {
    1: "CONNECT",
    2: "DISCONNECT",
    3: "JOIN",
    4: "LEAVE",
    5: "TALK",
  },
}
```

With field 9 carrying value `3` on the wire, output becomes:

```
9 request_type = JOIN
```

---

## Summary

| Step | What to write |
|---|---|
| Declare the enum | Add `"enum <name>": { int: "NAME", ... }` to `types` |
| Reference the enum | Use `"enum <name>"` as the type string in a message field definition |
| Wire type required | The field must be wire type 0 (varint) |
| Unknown values | Displayed as raw integers; no error is produced |

Sources: [CONFIG.md:163-185]()

---

# Page: Native Type Reference

# Native Type Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [protobuf_inspector/types.py](protobuf_inspector/types.py)

</details>



This page is a complete reference for every built-in native type understood by `protobuf-inspector`. These are the string identifiers you use in the `types` dictionary of `protobuf_config.py` to declare how a field should be parsed.

For how to declare field types in `protobuf_config.py`, see [Defining Messages and Fields](#3.1). For how to create and register your own native types, see [Custom Native Types](#3.4). For how enum types are defined and referenced, see [Enum Definitions](#3.2).

---

## Wire Type Overview

Every native type is bound to exactly one protobuf wire type. The parser enforces this: a type declared for a field is only called when the on-wire data arrives with the matching wire type. Types 3 and 4 (group start/end) are handled transparently by the parser and never appear in the native type system.

**Wire Type → Native Type Mapping**

The following diagram shows the relationship between wire type integers, their handler functions in `types.py`, and the type strings users write in `protobuf_config.py`.

```mermaid
graph TD
    subgraph "Wire Type 0 (varint)"
        WT0["wire_type = 0"]
        WT0 --> pv["parse_varint\n→ 'varint'"]
        WT0 --> ps32["parse_sint32\n→ 'sint32'"]
        WT0 --> ps64["parse_sint64\n→ 'sint64'"]
        WT0 --> pi32["parse_int32\n→ 'int32'"]
        WT0 --> pi64["parse_int64\n→ 'int64'"]
        WT0 --> pu32["parse_uint32\n→ 'uint32'"]
        WT0 --> pu64["parse_uint64\n→ 'uint64'"]
        WT0 --> pb["parse_bool\n→ 'bool'"]
        WT0 --> pe["parse_enum\n→ 'enum name'"]
    end
    subgraph "Wire Type 1 (64-bit)"
        WT1["wire_type = 1"]
        WT1 --> p64["parse_64bit\n→ '64bit'"]
        WT1 --> pf64["parse_fixed64\n→ 'fixed64'"]
        WT1 --> psf64["parse_sfixed64\n→ 'sfixed64'"]
        WT1 --> pd["parse_double\n→ 'double'"]
    end
    subgraph "Wire Type 2 (length-delimited)"
        WT2["wire_type = 2"]
        WT2 --> pch["parse_chunk\n→ 'chunk'"]
        WT2 --> pby["parse_bytes\n→ 'bytes'"]
        WT2 --> pst["parse_string\n→ 'string'"]
        WT2 --> pm["parse_message\n→ 'message'"]
        WT2 --> pp["parse_packed\n→ 'packed T'"]
        WT2 --> pdump["parse_dump\n→ 'dump'"]
    end
    subgraph "Wire Type 5 (32-bit)"
        WT5["wire_type = 5"]
        WT5 --> p32["parse_32bit\n→ '32bit'"]
        WT5 --> pf32["parse_fixed32\n→ 'fixed32'"]
        WT5 --> psf32["parse_sfixed32\n→ 'sfixed32'"]
        WT5 --> pfl["parse_float\n→ 'float'"]
    end
```

Sources: [protobuf_inspector/types.py:25-33]()

---

## Wire Type 0 — Varint

Varint fields carry an unsigned integer encoded as a variable-length integer. The raw value is always a non-negative Python `int` in the range `[0, 2^64)` before the handler interprets it.

| Type string | Handler | Output | Assertion checked |
|---|---|---|---|
| `varint` | `parse_varint` | Signed + unsigned guess | None |
| `uint32` | `parse_uint32` | Unsigned decimal | `0 ≤ x < 2^32` |
| `uint64` | `parse_uint64` | Unsigned decimal | `0 ≤ x < 2^64` |
| `int32` | `parse_int32` | Signed decimal | Fits in `[-2^31, 2^31)` |
| `int64` | `parse_int64` | Signed decimal | Fits in `[-2^63, 2^63)` |
| `sint32` | `parse_sint32` | Zigzag-decoded decimal | `0 ≤ x < 2^32` |
| `sint64` | `parse_sint64` | Zigzag-decoded decimal | `0 ≤ x < 2^64` |
| `bool` | `parse_bool` | `True` / `False` | `x ∈ {0, 1}` |
| `enum <name>` | `parse_enum` | Symbolic name string | Value exists in enum table |

> **Assertion behavior:** When a type declares a size or sign constraint and the raw value violates it, the handler raises an `AssertionError`. This is caught by `safe_call` in `parser.py`, which prints an error and hex dump in place of the field value. The parent message continues parsing.

Sources: [protobuf_inspector/types.py:94-102](), [protobuf_inspector/types.py:157-186](), [protobuf_inspector/types.py:229-235]()

### `varint` — Generic Varint Heuristic

`parse_varint` applies a heuristic to detect small negative numbers. If the raw value `x` satisfies `(2^64 - 20000) ≤ x < 2^64`, the display shows both the raw value and `x - 2^64` (its two's-complement signed interpretation). Otherwise only the raw value is shown.

This handles the protobuf encoding of `int32` / `int64` negative values, which fill the full 64-bit width.

Sources: [protobuf_inspector/types.py:94-102]()

### Zigzag Encoding (`sint32`, `sint64`)

Zigzag encoding maps signed integers to unsigned ones: `0 → 0, -1 → 1, 1 → 2, -2 → 3, ...`. The decode formula implemented by the `zigzag` function is:

- If `x & 1` (odd): result is `-(x >> 1) - 1`
- If `x & 1` is 0 (even): result is `x >> 1`

Use `sint32` / `sint64` only when the field is known to use zigzag encoding (the protobuf `sint32` / `sint64` schema types). Do not use them for `int32` / `int64`, which use standard two's complement over 64 bits.

Sources: [protobuf_inspector/types.py:249-252]()

### `enum <name>` — Enum Lookup

The type string must be `"enum <name>"` where `<name>` matches a key in the `types` dict of the form `"enum <name>"`. The raw integer value is looked up in that dict and the associated string is returned.

If the value is not found in the enum table, or the enum type is not defined, `parse_enum` raises an exception. See [Enum Definitions](#3.2) for how to define enum types.

Sources: [protobuf_inspector/types.py:229-235]()

---

## Wire Type 1 — 64-bit

64-bit fields deliver exactly 8 bytes to the handler, passed as a `bytes` object in little-endian order.

| Type string | Handler | Output |
|---|---|---|
| `64bit` | `parse_64bit` | Hex + signed int64 + unsigned uint64 + double |
| `fixed64` | `parse_fixed64` | Signed int64 decimal |
| `sfixed64` | `parse_sfixed64` | Unsigned uint64 decimal |
| `double` | `parse_double` | Double-precision float (`%#.8g` format) |

> **Note on `fixed64` vs `sfixed64`:** The implementations use `struct.unpack("<q", ...)` (signed) for `fixed64` and `struct.unpack("<Q", ...)` (unsigned) for `sfixed64`. See [protobuf_inspector/types.py:211-224]().

The generic `64bit` type displays all three numeric interpretations at once (hex, signed, double) and is the default applied when no type is declared for a wire-type-1 field.

Sources: [protobuf_inspector/types.py:148-152](), [protobuf_inspector/types.py:211-227]()

---

## Wire Type 5 — 32-bit

32-bit fields deliver exactly 4 bytes to the handler as a `bytes` object in little-endian order.

| Type string | Handler | Output |
|---|---|---|
| `32bit` | `parse_32bit` | Hex + signed int32 + unsigned uint32 + float |
| `fixed32` | `parse_fixed32` | Signed int32 decimal |
| `sfixed32` | `parse_sfixed32` | Unsigned uint32 decimal |
| `float` | `parse_float` | Single-precision float (`%#g` format) |

The generic `32bit` type displays all three interpretations (hex, signed, float) and is the default for wire-type-5 fields with no declared type.

Example `32bit` output: `0x43480000 / 1128792064 / 200.000`

> **Note on `fixed32` vs `sfixed32`:** Parallel to the 64-bit case, `fixed32` uses `struct.unpack("<i", ...)` (signed) and `sfixed32` uses `struct.unpack("<I", ...)` (unsigned). See [protobuf_inspector/types.py:211-218]().

Sources: [protobuf_inspector/types.py:142-146](), [protobuf_inspector/types.py:211-218]()

---

## Wire Type 2 — Length-Delimited

Length-delimited fields pass a `BytesIO` file-like object to the handler. The handler reads the entire blob from it.

| Type string | Handler | Behavior |
|---|---|---|
| `chunk` | `parse_chunk` | Heuristic cascade (see below) |
| `bytes` | `parse_bytes` | Hex dump, no interpretation |
| `string` | `parse_string` | Decode as UTF-8, error on invalid |
| `message` | `parse_message` | Force parse as unnamed nested message |
| `packed <T>` | `parse_packed` | Parse as packed repeated field of type `T` |
| `dump` | `parse_dump` | Write raw bytes to `dump.N` file on disk |

### `chunk` — Heuristic Cascade

`chunk` is the default type applied to wire-type-2 fields when no type is declared. `parse_chunk` tries a sequence of interpretations and uses the first one that succeeds.

**Heuristic cascade for `parse_chunk`:**

```mermaid
flowchart TD
    A["Raw bytes from field"]
    A --> B{"Empty?"}
    B -->|"yes"| C["\"empty chunk\""]
    B -->|"no"| D{"Try parse_message\non BytesIO(chunk)"}
    D -->|"succeeds"| E["Display as nested message"]
    D -->|"raises exception"| F{"len(chunk) >= 5?\nTry parse_packed as 'packed chunk'"}
    F -->|"succeeds"| G["Display as packed repeated chunks"]
    F -->|"raises exception"| H{"Decode as UTF-8\nand is_probable_string()?"}
    H -->|"yes"| I["Display as quoted string via parse_string"]
    H -->|"no"| J["Display as hex dump via parse_bytes"]
```

The `is_probable_string` heuristic (defined at [protobuf_inspector/types.py:104-113]()) rejects strings where more than 10% of characters are control characters, or fewer than 50% are alphanumeric.

Sources: [protobuf_inspector/types.py:115-140]()

### `bytes` — Hex Dump

`parse_bytes` reads all bytes from the file handle and renders them as a formatted hex dump using `self.hex_dump()` from `parser.py`. The output includes the byte count and offset annotations.

Use `bytes` when you know a field is opaque binary data and do not want any heuristic interpretation attempted.

Sources: [protobuf_inspector/types.py:192-194]()

### `string` — UTF-8 String

`parse_string` calls `.decode("utf-8")` on the blob. If the bytes are not valid UTF-8, a `UnicodeDecodeError` is raised and caught by `safe_call`, producing an error indication in the output.

Sources: [protobuf_inspector/types.py:188-190]()

### `message` — Unnamed Nested Message

Using `message` as the type forces the blob to be parsed as a nested protobuf message without any field type definitions (i.e., using the `"message"` entry from `self.types`, which is an empty dict). All fields in the nested message fall back to heuristic display.

To parse a nested message with known field types, declare the field as a named message type string (e.g., `"item"`) that is defined in `types`. See [Defining Messages and Fields](#3.1).

Sources: [protobuf_inspector/types.py:14](), [protobuf_inspector/types.py:49-89]()

### `packed <T>` — Packed Repeated Field

The type string must be `"packed <T>"` where `<T>` is any native type name (e.g., `"packed varint"`, `"packed sint32"`, `"packed double"`). `parse_packed` strips the `"packed "` prefix, resolves the handler and wire type for `T` via `match_native_type`, then reads successive values of that wire type from the blob until EOF.

Each element is parsed through the handler for `T`. Results are displayed as a compact list `[a, b, c, ...]` if the count is within `packed_compact_max_lines` (default: 20), otherwise as an indented block.

Sources: [protobuf_inspector/types.py:196-209]()

### `dump` — Write to File

`parse_dump` writes the raw bytes of the field to a file named `dump.<N>` in the current working directory, where `N` is an auto-incrementing index (`dump_index`) starting at 0. The filename prefix is controlled by `dump_prefix` (default: `"dump."`).

The display output is a confirmation message: `N bytes written to dump.M`.

This is a convenience type for extracting binary payloads (e.g., images, sub-messages in unknown formats) for separate inspection.

Sources: [protobuf_inspector/types.py:240-246]()

---

## Registration in `StandardParser.__init__`

All built-in native types are registered in a single loop inside `StandardParser.__init__`. The `types_to_register` dict maps wire type integers to lists of type name strings. For each name, the corresponding `parse_<name>` method is looked up by attribute name and stored in `self.native_types` as a `(handler_function, wire_type)` tuple.

```mermaid
flowchart LR
    A["types_to_register\n{wire_type: [name, ...]}"]
    A --> B["for wire_type, names in ...:\n  for name in names:"]
    B --> C["getattr(self, 'parse_' + name)"]
    C --> D["self.native_types[name] =\n(handler, wire_type)"]
```

Sources: [protobuf_inspector/types.py:25-33]()

The `native_types` dict lives on the `Parser` base class (in `parser.py`) and is shared with the resolution methods `match_handler` and `match_native_type`, which are used at parse time to look up the correct function for a given type string.

---

## Quick Reference Table

| Wire Type | Type String | When to Use |
|---|---|---|
| 0 | `varint` | Unknown signed/unsigned integer; shows both interpretations |
| 0 | `uint32` / `uint64` | Known unsigned integer with size constraint |
| 0 | `int32` / `int64` | Known signed integer (two's complement, not zigzag) |
| 0 | `sint32` / `sint64` | Known zigzag-encoded signed integer |
| 0 | `bool` | Field is a boolean (0 or 1) |
| 0 | `enum <name>` | Field is an enum; `<name>` must be defined in `types` |
| 1 | `64bit` | Unknown 64-bit value; shows all three interpretations |
| 1 | `fixed64` | 64-bit signed integer (little-endian) |
| 1 | `sfixed64` | 64-bit unsigned integer (little-endian) |
| 1 | `double` | IEEE 754 double-precision float |
| 2 | `chunk` | Unknown blob; apply heuristics (default) |
| 2 | `bytes` | Binary data, display as hex dump only |
| 2 | `string` | UTF-8 text |
| 2 | `message` | Nested message, no field type definitions |
| 2 | `packed <T>` | Packed repeated field of native type `T` |
| 2 | `dump` | Extract raw bytes to `dump.N` file |
| 5 | `32bit` | Unknown 32-bit value; shows all three interpretations |
| 5 | `fixed32` | 32-bit signed integer (little-endian) |
| 5 | `sfixed32` | 32-bit unsigned integer (little-endian) |
| 5 | `float` | IEEE 754 single-precision float |

Sources: [CONFIG.md:84-107](), [protobuf_inspector/types.py:25-33]()

---

# Page: Custom Native Types

# Custom Native Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [protobuf_inspector/types.py](protobuf_inspector/types.py)

</details>



This page documents how to define and register custom native types in `protobuf_config.py`. Custom native types extend the parser's field-rendering vocabulary beyond the [built-in native types](#3.3) by associating a Python function with a wire type integer. For information on defining message types and standard field annotations, see [Defining Messages and Fields](#3.1).

---

## What a Custom Native Type Is

Every field the parser encounters is dispatched to a handler function. Built-in handlers like `parse_varint` or `parse_string` are pre-registered in `StandardParser.__init__` ([protobuf_inspector/types.py:25-33]()). The `native_types` registry (a dict on the `Parser` base class) maps a type-name string to a `(function, wire_type)` tuple.

A custom native type is simply an additional entry in that same registry, supplied by the user via `protobuf_config.py`. Once registered, the type name can be used anywhere a built-in type name can.

---

## The `native_types` Registry

**Diagram: `native_types` registry structure**

```mermaid
graph TD
    NT["native_types dict\n(parser.native_types)"]
    NT --> B1["\"varint\" → (parse_varint, 0)"]
    NT --> B2["\"string\" → (parse_string, 2)"]
    NT --> B3["\"float\" → (parse_float, 5)"]
    NT --> B4["\"double\" → (parse_double, 1)"]
    NT --> U1["\"milliseconds_timestamp\" → (parse_milliseconds_timestamp, 0)"]
    style U1 stroke-dasharray: 5 5
```

> Dashed entry = user-supplied custom type. All entries follow the same structure.

Sources: [protobuf_inspector/types.py:25-33]()

---

## Wire Type Integer Reference

The second element of the `native_types` tuple declares which wire type the handler accepts. This determines what Python value `x` will be when the function is called.

| Wire type integer | Protobuf wire type | Python type of `x` passed to handler |
|---|---|---|
| `0` | varint | `int` (unsigned 64-bit) |
| `1` | 64-bit | `bytes` (8 bytes) |
| `2` | length-delimited | `BytesIO` file-like object |
| `5` | 32-bit | `bytes` (4 bytes) |

Sources: [protobuf_inspector/types.py:25-33](), [CONFIG.md:84-107]()

---

## Function Signature

A custom parse function must accept exactly two positional arguments:

| Parameter | Type | Description |
|---|---|---|
| `x` | varies by wire type | The raw decoded value (see wire type table above) |
| `type` | `str` | The full type string as written in the `types` dict |

The function must return a `str` that will appear in the formatted output in place of the field value.

The `type` parameter passes through the exact string the user wrote in the field definition. For simple types this is just the type name. This allows a single function to serve multiple type aliases if needed.

Sources: [CONFIG.md:224-226]()

---

## Registering a Custom Native Type

**Diagram: registration flow from `protobuf_config.py` to the parser**

```mermaid
sequenceDiagram
    participant CFG as "protobuf_config.py"
    participant Main as "__main__.py"
    participant SP as "StandardParser (parser.native_types)"

    CFG->>Main: "native_types = { \"milliseconds_timestamp\": (fn, 0) }"
    Main->>SP: "parser.native_types[k] = v  (overwrites — permissive)"
    Note over SP: "Custom type now resolves\nvia match_native_type()"
```

The loader in `__main__.py` applies the `native_types` dict from the config with a simple assignment loop. Unlike `types`, collisions with existing keys are silently overwritten, so custom types can shadow built-ins.

Sources: [CONFIG.md:228-230]()

---

## Worked Example: Millisecond Timestamp

The following example from `CONFIG.md` demonstrates defining and using a custom varint handler that converts a millisecond epoch value to a human-readable date string.

### Step 1 — Define the parse function

```python
def parse_milliseconds_timestamp(x, type):
    from time import ctime
    return ctime(x / 1000.0)
```

`x` is an `int` (wire type `0` = varint). The function returns a plain string.

### Step 2 — Register it in `native_types`

```python
native_types = {
    "milliseconds_timestamp": (parse_milliseconds_timestamp, 0),
}
```

The `0` declares this handler accepts varint fields.

### Step 3 — Use it in a field definition

```python
types = {
    "root": {
        1: ("milliseconds_timestamp", "timestamp"),
        # ...
    },
}
```

### Resulting output

```
root:
    1 timestamp = Wed Jul 20 22:24:03 2016
```

Sources: [CONFIG.md:207-274]()

---

## Dispatch Path for Custom Types

**Diagram: how a custom type name resolves to a handler call**

```mermaid
flowchart TD
    F["field encountered\n(field_number=1, wire_type=0)"]
    F --> L["types dict lookup\n→ type string = \"milliseconds_timestamp\""]
    L --> MH["match_handler(\"milliseconds_timestamp\", wire_type=0)\nin parser.py"]
    MH --> MNT["match_native_type(\"milliseconds_timestamp\")\n→ (parse_milliseconds_timestamp, 0)"]
    MNT --> WC["assert handler wire_type == field wire_type"]
    WC --> SC["safe_call(handler, x, type)\nin parser.py"]
    SC --> FN["parse_milliseconds_timestamp(x, \"milliseconds_timestamp\")\n→ str result"]
    FN --> OUT["printed output line"]
```

`match_handler` and `match_native_type` are methods on the `Parser` base class (in `protobuf_inspector/parser.py`). `safe_call` wraps the invocation to isolate any exceptions — if the function raises, a hex dump and traceback are printed for that field, and parsing continues. See [Error Handling](#2.4) for details on `safe_call` behavior.

Sources: [protobuf_inspector/types.py:79-80](), [CONFIG.md:224-260]()

---

## Constraints and Notes

- **Wire type must match the field.** If the wire type integer in the `native_types` entry does not match the wire type the parser reads from the binary data, `match_handler` raises an error for that field (caught by `safe_call`).
- **Return value must be a plain string.** The parser concatenates the returned string directly into the output line. ANSI color helpers (`fg0`–`fg9`, `bold`, `dim`) are importable from `protobuf_inspector.parser` if colored output is desired.
- **Custom types can shadow built-ins.** Because the loader does a direct assignment into `parser.native_types`, any built-in key (e.g. `"varint"`, `"string"`) can be overridden. Do this with care.
- **`type` string is forwarded verbatim.** For `packed <T>` fields, the inner type name `T` is extracted and resolved via `match_native_type`. A custom type registered as `"mytype"` is therefore usable as `packed mytype` automatically, provided its wire type is consistent with packed encoding (wire types `0`, `1`, or `5`).

Sources: [protobuf_inspector/types.py:196-209](), [CONFIG.md:228-260]()

---

# Page: Architecture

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

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [protobuf_inspector/__init__.py](protobuf_inspector/__init__.py)
- [protobuf_inspector/__main__.py](protobuf_inspector/__main__.py)
- [setup.py](setup.py)

</details>



This page describes the physical layout of the `protobuf-inspector` repository and the role of every file and module. It covers entry points, the internal package structure, and how packaging is configured. For the behavior of the parsing logic inside these modules, see [Wire Format Deserialization](#4.2), [Parser Base Class](#4.3), and [StandardParser and Type Handlers](#4.4).

---

## Repository Layout

The repository is shallow and flat. There are two entry points, one package directory, and standard packaging files.

**Top-level file inventory:**

| Path | Role |
|---|---|
| `main.py` | OS-level executable wrapper; delegates to `__main__.main()` |
| `setup.py` | Package metadata; registers the `protobuf_inspector` console script |
| `protobuf_inspector/__init__.py` | Empty; marks directory as a Python package, exposes no public API |
| `protobuf_inspector/__main__.py` | CLI entry point: argument parsing, config discovery, parser initialization |
| `protobuf_inspector/core.py` | Wire-level binary reading: `read_varint`, `read_identifier`, `read_value` |
| `protobuf_inspector/parser.py` | `Parser` base class: handler dispatch, error isolation, formatting |
| `protobuf_inspector/types.py` | `StandardParser`: all built-in `parse_*` handlers, heuristic logic |

Sources: [main.py:1-4](), [setup.py:1-27](), [protobuf_inspector/__init__.py:1-1](), [protobuf_inspector/__main__.py:1-41]()

---

## Entry Points

There are two ways the program can be launched. Both converge on the same `main()` function.

**Diagram: Entry point call graph**

```mermaid
graph TD
    mainpy["main.py\n(shebang executable)"]
    dunder["protobuf_inspector/__main__.py\nmain()"]
    setuppy["setup.py\nconsole_scripts entry point"]
    shell1["$ python main.py"]
    shell2["$ protobuf_inspector"]
    shell3["$ python -m protobuf_inspector"]

    shell1 --> mainpy
    shell2 --> setuppy
    shell3 --> dunder
    mainpy -->|"from protobuf_inspector.__main__ import main"| dunder
    setuppy -->|"protobuf_inspector=protobuf_inspector.__main__:main"| dunder
```

Sources: [main.py:1-4](), [setup.py:16-19](), [protobuf_inspector/__main__.py:39-40]()

### `main.py`

[main.py:1-4]() is a three-line file. It imports `main` from `protobuf_inspector.__main__` and calls it, passing the return value to `exit()`. Its only purpose is to provide a runnable file in the repository root for users who clone the repo directly without installing it.

### `console_scripts` Entry Point

[setup.py:16-19]() registers `protobuf_inspector` as a console script that calls `protobuf_inspector.__main__:main`. When the package is installed via pip, the Python packaging toolchain generates a platform-appropriate wrapper script that invokes this function directly. This is the standard installed invocation path.

### `protobuf_inspector/__main__.py`

This module contains all CLI logic. When invoked as `python -m protobuf_inspector`, Python automatically runs `__main__.py`. The `main()` function at [protobuf_inspector/__main__.py:6-37]() performs:

1. **Argument parsing** — reads `argv[1]` as the root type name, defaulting to `"root"` [protobuf_inspector/__main__.py:8-9]()
2. **Config discovery** — walks parent directories upward until a mount point, loading the first `protobuf_config.py` found via `runpy.run_path()` [protobuf_inspector/__main__.py:13-19]()
3. **Parser initialization** — constructs a `StandardParser`, merges `types` and `native_types` from config [protobuf_inspector/__main__.py:22-29]()
4. **Root type setup** — ensures the root type exists in `parser.types` and marks it non-compact [protobuf_inspector/__main__.py:32-33]()
5. **Parsing and output** — calls `parser.safe_call(parser.match_handler("message"), stdin.buffer, root_type)` and prints the result [protobuf_inspector/__main__.py:36]()
6. **Exit code** — returns `1` if `parser.errors_produced` is non-empty, otherwise `0` [protobuf_inspector/__main__.py:37]()

For full configuration semantics, see [Configuration Reference](#3). For error behavior, see [Error Handling](#2.4).

---

## Package Modules

The `protobuf_inspector/` directory contains four files. Three carry logic; one is empty.

**Diagram: Module dependency stack**

```mermaid
graph BT
    core["protobuf_inspector/core.py\nread_varint()\nread_identifier()\nread_value()"]
    parser["protobuf_inspector/parser.py\nParser\nmatch_handler()\nmatch_native_type()\nsafe_call()\nhex_dump()"]
    types["protobuf_inspector/types.py\nStandardParser\nparse_message()\nparse_chunk()\nparse_varint()\nparse_32bit()\nparse_64bit()\nparse_packed()\nparse_dump()"]
    dunder["protobuf_inspector/__main__.py\nmain()"]
    init["protobuf_inspector/__init__.py\n(empty)"]

    core -->|"imported by"| types
    parser -->|"extended by"| types
    types -->|"imported by"| dunder
```

Sources: [protobuf_inspector/__main__.py:4](), [protobuf_inspector/__init__.py:1-1]()

### `__init__.py`

The file is intentionally empty [protobuf_inspector/__init__.py:1-1](). It marks `protobuf_inspector/` as a Python package but exposes no public API at the package level. Users who want to use the library programmatically import directly from `protobuf_inspector.types`. See [Programmatic API](#2.3).

### `core.py`

Lowest layer. Contains three functions that operate directly on byte streams:

| Function | Input | Output |
|---|---|---|
| `read_varint(stream)` | `BytesIO` | `int` |
| `read_identifier(stream)` | `BytesIO` | `(field_number, wire_type)` |
| `read_value(wire_type, stream)` | `int`, `BytesIO` | `int` or `bytes` or `BytesIO` |

No dependency on any other module in the package. For full documentation, see [Wire Format Deserialization](#4.2).

### `parser.py`

Middle layer. Defines the `Parser` base class, which manages:

- `types` dict: message/field definitions
- `native_types` dict: type name → parse function mapping
- `match_handler(type_name)` and `match_native_type(wire_type)` for handler resolution
- `safe_call(handler, data, ...)` for exception-isolated dispatch
- `hex_dump()` for binary formatting
- ANSI color/indent formatting utilities

`Parser` does not import from `core.py` directly; the concrete subclass in `types.py` does. For full documentation, see [Parser Base Class](#4.3).

### `types.py`

Top layer. Defines `StandardParser`, which extends `Parser` and:

- Registers all built-in `parse_*` methods as native type handlers in `__init__`
- Imports and calls `read_identifier` and `read_value` from `core.py` inside `parse_message()`
- Implements the heuristic cascade in `parse_chunk()` (try message → try UTF-8 → hex dump)

For full documentation, see [StandardParser and Type Handlers](#4.4).

---

## Packaging Configuration

[setup.py:1-27]() uses `setuptools`. Key declarations:

| Field | Value |
|---|---|
| `name` | `"protobuf-inspector"` |
| `version` | `"0.2"` |
| `packages` | `find_packages()` — auto-discovers `protobuf_inspector/` |
| `python_requires` | `>=3.3` |
| `entry_points` | `protobuf_inspector` → `protobuf_inspector.__main__:main` |

The `find_packages()` call picks up `protobuf_inspector/` automatically because of the `__init__.py` present. No explicit package list is required.

Sources: [setup.py:1-27]()

---

# Page: Wire Format Deserialization

# Wire Format Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protobuf_inspector/core.py](protobuf_inspector/core.py)

</details>



This page documents `protobuf_inspector/core.py`, the lowest layer of the system. It is responsible for decoding raw bytes from a protobuf binary stream into typed Python values. No field-type inference or heuristics occur here — this layer strictly implements the protobuf wire format specification. For higher-level dispatch, type resolution, and output formatting, see [Parser Base Class](#4.3) and [StandardParser and Type Handlers](#4.4).

---

## Role in the Stack

`core.py` sits at the base of a three-layer stack. Every field parsed by the system passes through these three functions in order:

**Figure 1: Call flow from binary input through core.py**

```mermaid
flowchart LR
    BIN["stdin.buffer\n(raw bytes)"]
    RI["read_identifier()\nreads field_number + wire_type"]
    RV["read_value()\nreads payload by wire_type"]
    UPPER["parser.py / types.py\nupper layers"]

    BIN --> RI
    RI -->|"calls internally"| RVI["read_varint()"]
    RI --> RV
    RV -->|"wire_type == 0"| RVI2["read_varint()"]
    RV -->|"wire_type == 1 or 5"| RAW["file.read(8 or 4)"]
    RV -->|"wire_type == 2"| LEN["read_varint() then file.read(length)"]
    RV -->|"wire_type == 3 or 4"| BOOL["return bool sentinel"]
    RV --> UPPER
```

Sources: [protobuf_inspector/core.py:1-47]()

---

## `read_varint`

[protobuf_inspector/core.py:6-19]()

Reads a variable-length integer from a file-like object. The protobuf varint encoding works as follows:

- Each byte contributes 7 bits of payload (bits 0–6).
- Bit 7 (the MSB) is a **continuation flag**: `1` means more bytes follow, `0` means this is the last byte.
- Bytes are in **little-endian order** — the first byte holds the least significant 7 bits.

The function accumulates bits into `result` using `pos` as the current bit offset, incrementing by 7 each iteration.

**Figure 2: read_varint byte loop**

```mermaid
flowchart TD
    START["read_varint(file)"]
    INIT["result = 0, pos = 0"]
    READ["b = file.read(1)"]
    CHECKEOF{"len(b) == 0?"}
    ASSERTEOF["assert pos == 0\nreturn None (EOF)"]
    ACC["result |= (b & 0x7F) << pos\npos += 7"]
    CONT{"b & 0x80 set?"}
    ASSERTTRAIL["assert: no trailing zero byte\n(b != 0 or pos == 7)"]
    RETURN["return result"]

    START --> INIT --> READ --> CHECKEOF
    CHECKEOF -->|"yes"| ASSERTEOF
    CHECKEOF -->|"no"| ACC
    ACC --> CONT
    CONT -->|"yes (more bytes)"| READ
    CONT -->|"no (last byte)"| ASSERTTRAIL --> RETURN
```

Sources: [protobuf_inspector/core.py:6-19]()

### EOF and Error Behavior

| Condition | Behavior |
|---|---|
| EOF at the very start of a varint (no bytes read yet) | Returns `None` — clean end of stream |
| EOF mid-varint (partial read) | `assert(not pos)` fires — raises `AssertionError` |
| Trailing zero byte (e.g. `0x00` as a non-first byte) | `assert(b != 0 or pos == 7)` fires — disallows redundant encodings |

The `None` return for clean EOF is the standard signal used by `read_identifier` to detect end-of-message.

---

## `read_identifier`

[protobuf_inspector/core.py:21-24]()

Reads a single varint from the stream and decodes it as a protobuf field tag. The protobuf wire format encodes the **field number** and **wire type** together in one varint:

```
tag = (field_number << 3) | wire_type
```

`read_identifier` reverses this:

- `field_number = id >> 3`
- `wire_type = id & 0x07` (low 3 bits)

If `read_varint` returns `None` (clean EOF), `read_identifier` returns `(None, None)` — the sentinel used by `parse_message` in `types.py` to terminate the field loop.

**Figure 3: read_identifier bit layout**

```mermaid
packet-beta
0-2: "wire_type (3 bits)"
3-31: "field_number (29 bits)"
```

Sources: [protobuf_inspector/core.py:21-24]()

---

## `read_value`

[protobuf_inspector/core.py:26-47]()

Dispatches on `wire_type` to read the appropriate payload from the stream. The six wire types defined by the protobuf specification are handled as follows:

**Figure 4: read_value dispatch by wire_type**

```mermaid
flowchart TD
    RV["read_value(file, wire_type)"]
    W0{"wire_type == 0\n(varint)"}
    W1{"wire_type == 1\n(64-bit)"}
    W2{"wire_type == 2\n(length-delimited)"}
    W34{"wire_type == 3 or 4\n(group start/end)"}
    W5{"wire_type == 5\n(32-bit)"}
    WX["raise Exception\n'Unknown wire type N'"]

    RV --> W0
    W0 -->|"yes"| RET0["return read_varint(file)\n→ int or None"]
    W0 -->|"no"| W1
    W1 -->|"yes"| RET1["file.read(8)\n→ bytes (8 bytes)"]
    W1 -->|"no"| W2
    W2 -->|"yes"| RET2["read_varint() → length\nfile.read(length)\n→ io.BytesIO(chunk)"]
    W2 -->|"no"| W34
    W34 -->|"yes"| RET34["return wire_type == 3\n→ True (start) or False (end)"]
    W34 -->|"no"| W5
    W5 -->|"yes"| RET5["file.read(4)\n→ bytes (4 bytes)"]
    W5 -->|"no"| WX
```

Sources: [protobuf_inspector/core.py:26-47]()

### Return Types by Wire Type

| Wire Type | Numeric ID | Description | Return Type | EOF Returns |
|---|---|---|---|---|
| varint | 0 | Variable-length integer | `int` | `None` |
| 64-bit | 1 | Fixed 8 bytes (int64, double, etc.) | `bytes` (8 bytes) | `None` |
| length-delimited | 2 | Length-prefixed blob (string, bytes, embedded message) | `io.BytesIO` | `None` (via `read_varint`) |
| group start | 3 | Deprecated group delimiter | `True` | *(not applicable)* |
| group end | 4 | Deprecated group delimiter | `False` | *(not applicable)* |
| 32-bit | 5 | Fixed 4 bytes (int32, float, etc.) | `bytes` (4 bytes) | `None` |

### Notable Design Decisions

- **Wire type 2 wraps the payload in `io.BytesIO`** ([protobuf_inspector/core.py:39]()). This allows the upper layers to treat the embedded blob as a seekable stream and attempt multiple parse strategies (e.g., try as a nested message, then as a UTF-8 string) without consuming the original stream.

- **Wire types 3 and 4 return a boolean sentinel** ([protobuf_inspector/core.py:40-41]()). Groups are a deprecated protobuf feature; no bytes are read for these wire types. The boolean encodes which delimiter was encountered (`True` = start, `False` = end).

- **Partial reads on fixed-width types raise `AssertionError`** ([protobuf_inspector/core.py:32-33](), [protobuf_inspector/core.py:44-46]()). If the stream ends mid-field (e.g., only 5 of 8 bytes available), `assert(len(c) == 8)` fires. These assertions propagate up through `safe_call` in `parser.py`, which isolates them to the affected field.

- **Unknown wire types raise `Exception`** ([protobuf_inspector/core.py:47]()). Wire type values 6 and 7 are not defined by the protobuf specification and will cause an explicit exception rather than silent misparse.

Sources: [protobuf_inspector/core.py:26-47]()

---

## Summary: Function Signatures

| Function | Signature | Returns |
|---|---|---|
| `read_varint` | `read_varint(file)` | `int` or `None` |
| `read_identifier` | `read_identifier(file)` | `(field_number: int, wire_type: int)` or `(None, None)` |
| `read_value` | `read_value(file, wire_type)` | `int`, `bytes`, `io.BytesIO`, `bool`, or `None` |

All three functions accept any file-like object with a `.read(n)` method. In practice this is always either `sys.stdin.buffer` (top-level) or an `io.BytesIO` instance (for nested length-delimited fields).

Sources: [protobuf_inspector/core.py:1-47]()

---

# Page: Parser Base Class

# Parser Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protobuf_inspector/parser.py](protobuf_inspector/parser.py)

</details>



This page documents `protobuf_inspector/parser.py`: the `Parser` base class, its type and handler registries, handler resolution logic, error isolation via `safe_call`, output formatting utilities, and ANSI terminal helpers. It covers infrastructure shared by all parsers.

For the concrete subclass that registers all protobuf wire-type handlers, see [StandardParser and Type Handlers](#4.4). For the lower-level binary deserialization that feeds values into this layer, see [Wire Format Deserialization](#4.2).

---

## Overview

`Parser` is an abstract base class. It holds no parsing logic itself; instead it provides:

- **Registries** for user-defined message types and native type handlers.
- **Handler resolution** to map a type name to a callable and its expected wire type.
- **Safe invocation** that catches exceptions and formats an error report in place of the failed field.
- **Output formatting** for indentation, compact display, and hex dumps.
- **ANSI terminal helpers** for colorized output.

`StandardParser` in `types.py` inherits from `Parser` and populates the registries with all built-in handlers.

---

## Class Initialization and Registries

[protobuf_inspector/parser.py:8-29]()

`Parser.__init__` initializes two registries and several formatting constants:

| Attribute | Type | Purpose |
|---|---|---|
| `types` | `dict` | Maps message-type names to field-number→type dictionaries (user config) |
| `native_types` | `dict` | Maps type-name strings to `(handler_fn, wire_type_int)` tuples |
| `default_indent` | `str` | Four spaces; used by `indent()` |
| `compact_max_line_length` | `int` | Max chars per line before forcing multi-line display (35) |
| `compact_max_length` | `int` | Max total chars before forcing multi-line display (70) |
| `bytes_per_line` | `int` | Columns in hex dump output (24) |
| `errors_produced` | `list` | Accumulates exceptions for exit-code reporting |
| `default_handler` | `str` | Fallback type name `"message"` |
| `default_handlers` | `dict` | Maps wire-type integer → default type name string |

The `default_handlers` mapping is:

| Wire type int | Name |
|---|---|
| 0 | `"varint"` |
| 1 | `"64bit"` |
| 2 | `"chunk"` |
| 3 | `"startgroup"` |
| 4 | `"endgroup"` |
| 5 | `"32bit"` |

Sources: [protobuf_inspector/parser.py:8-29]()

---

## Handler Resolution

**Diagram: Handler Resolution Call Chain**

```mermaid
flowchart TD
    caller["Caller\n(e.g. parse_message)"]
    caller -->|"match_handler(type, wire_type)"| MH["match_handler()\n[parser.py:89-93]"]
    MH -->|"match_native_type(type)"| MNT["match_native_type()\n[parser.py:83-87]"]
    MNT -->|"type.split(' ')[0]\nin self.native_types?"| CHECK{"type_primary\nin native_types?"}
    CHECK -->|"yes"| NATIVE["return native_types[type_primary]\n→ (handler_fn, wire_type_int)"]
    CHECK -->|"no"| FALLBACK["return native_types[self.default_handler]\n→ native_types['message']"]
    MH -->|"wire_type mismatch?"| ERR["raise Exception\n'Found wire type X, wanted type Y'"]
    MH -->|"wire_type matches or None"| RET["return native_type[0]\n→ handler_fn"]
```

Sources: [protobuf_inspector/parser.py:83-93]()

### `match_native_type(type)`

[protobuf_inspector/parser.py:83-87]()

Strips the first space-separated token from `type` (e.g., `"enum Foo"` → `"enum"`) and looks it up in `self.native_types`. If not found, falls back to the `default_handler` (`"message"`).

Returns a `(callable, wire_type_int)` tuple.

### `match_handler(type, wire_type=None)`

[protobuf_inspector/parser.py:89-93]()

Calls `match_native_type` then optionally validates the wire type against the handler's registered wire type. Raises a descriptive exception if they disagree. Returns only the callable (the first element of the tuple).

The `wire_type=None` path skips validation; this is used when the caller already knows the type is correct or when invoking from a top-level context.

---

## Error Isolation: `safe_call`

[protobuf_inspector/parser.py:66-79]()

`safe_call` wraps any handler invocation in a try/except. It serves two goals:

1. **Field-scoped isolation**: a failure in one field does not abort parsing of the whole message; the parent caller receives a formatted error string and continues.
2. **Error accumulation**: every caught exception is appended to `self.errors_produced`, which `__main__.py` checks for a non-zero exit code.

**Diagram: `safe_call` Execution Flow**

```mermaid
flowchart TD
    SC["safe_call(handler, x, *wargs)"]
    SC --> TRY1["Attempt x.read()\n→ buffer chunk bytes"]
    TRY1 -->|"success: x is file-like"| WRAP["x = BytesIO(chunk)\nchunk stored for dump"]
    TRY1 -->|"exception: x is not readable"| SKIP["chunk = False\nno hex dump available"]
    WRAP --> INVOKE["handler(x, *wargs)"]
    SKIP --> INVOKE
    INVOKE -->|"success"| RETURN["return handler result"]
    INVOKE -->|"exception e"| CATCH["self.errors_produced.append(e)"]
    CATCH --> HEXD["hex_dump(BytesIO(chunk), x.tell())\nmarks byte offset at point of failure"]
    HEXD --> ERRSTR["return formatted string:\n'ERROR: <traceback>\\n<hex dump>'"]
```

Sources: [protobuf_inspector/parser.py:66-79]()

Key behaviors:

- The pre-read of `x` before the handler call stores the raw bytes so the hex dump can be produced even after the stream has been partially consumed.
- `x.tell()` at failure time is passed as the `mark` argument to `hex_dump`, which dims bytes after the failure point.
- The returned error string is used inline in the output tree, not raised, so the caller can continue.

---

## Hex Dump Generation

[protobuf_inspector/parser.py:49-62]()

`hex_dump(file, mark=None)` reads from a `file`-like object and produces a formatted two-column hex dump. Each line shows:

```
<offset>   <hex bytes padded to bytes_per_line>  <printable ASCII>
```

Non-printable bytes are replaced with `.` (rendered with `fg3`). Bytes at or after the `mark` offset are dimmed using `dim()`, which signals where parsing failed.

Returns a `(string, total_byte_count)` tuple.

| Parameter | Meaning |
|---|---|
| `file` | Readable byte stream (typically `BytesIO`) |
| `mark` | Byte offset after which content is dimmed; `None` = no dimming |

Sources: [protobuf_inspector/parser.py:49-62]()

---

## Compact Display Logic

[protobuf_inspector/parser.py:38-47]()

`to_display_compactly(type, lines)` decides whether a parsed value should be printed on a single line (compact) or across multiple lines. The logic, in priority order:

1. If `self.types[type]` contains a `"compact"` key, its boolean value is used directly (explicit override).
2. If any line contains a newline or exceeds `compact_max_line_length` (35), returns `False`.
3. If the total character count across all lines exceeds `compact_max_length` (70), returns `False`.
4. Otherwise returns `True`.

This is used by `StandardParser.parse_message` in `types.py` to decide how to format nested message fields.

Sources: [protobuf_inspector/parser.py:38-47]()

---

## ANSI Formatting Utilities

[protobuf_inspector/parser.py:96-112]()

The module defines terminal coloring helpers as module-level functions, not methods. They wrap strings in ANSI escape sequences:

| Function | Escape | Effect |
|---|---|---|
| `fg(x, n)` | `\x1b[3Nm` | Foreground color N (0–9) |
| `bold(x)` | `\x1b[1m` | Bold text |
| `dim(x)` | `\x1b[2m` | Dim text |

`genfg(n)` generates two functions per color index and injects them into the module's global namespace:

- `fg0` through `fg9`: shorthand for `fg(x, n)` (standard color).
- `FG0` through `FG9`: bold variant via `bold(fg(x, n))`.

All functions check if `x` already ends with the reset sequence `\x1b[m` before appending it, avoiding redundant resets.

**Diagram: ANSI Utility Structure**

```mermaid
graph TD
    genfg["genfg(n)\n[parser.py:109-112]"]
    genfg -->|"registers"| fgN["fg0..fg9\nlambda x: fg(x, n)"]
    genfg -->|"registers"| FGN["FG0..FG9\nlambda x: bold(fg(x, n))"]
    fgN --> fg["fg(x, n)\n[parser.py:98-101]"]
    FGN --> bold["bold(x)\n[parser.py:102-104]"]
    bold --> fg
    dim["dim(x)\n[parser.py:105-107]"]
```

Concrete usage within `parser.py`:

- `fg1(...)` (red) — used by `safe_call` for the `"ERROR:"` prefix.
- `fg3(...)` (yellow) — used by `hex_dump` for non-printable character placeholders.
- `dim(...)` — used by `hex_dump` for bytes after the failure mark.

Sources: [protobuf_inspector/parser.py:96-112]()

---

## Relationship to Subclass

**Diagram: Parser Class and Subclass Responsibilities**

```mermaid
classDiagram
    class Parser {
        +types dict
        +native_types dict
        +errors_produced list
        +default_handler str
        +default_handlers dict
        +match_native_type(type)
        +match_handler(type, wire_type)
        +safe_call(handler, x, args)
        +hex_dump(file, mark)
        +to_display_compactly(type, lines)
        +indent(text, indent)
    }

    class StandardParser {
        +__init__()
        +parse_message(file, type)
        +parse_chunk(file, type)
        +parse_varint(file, type)
        +parse_32bit(file, type)
        +parse_64bit(file, type)
        +parse_packed(file, type)
        +parse_dump(file, type)
    }

    Parser <|-- StandardParser : "extends"
```

`Parser` owns all infrastructure; `StandardParser` populates `native_types` in its `__init__` and defines all `parse_*` methods. See [StandardParser and Type Handlers](#4.4) for details.

Sources: [protobuf_inspector/parser.py:8-93]()

---

# Page: StandardParser and Type Handlers

# StandardParser and Type Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protobuf_inspector/core.py](protobuf_inspector/core.py)
- [protobuf_inspector/parser.py](protobuf_inspector/parser.py)
- [protobuf_inspector/types.py](protobuf_inspector/types.py)

</details>



This page documents `protobuf_inspector/types.py`: how `StandardParser` extends the base `Parser` class, how native type handlers are registered, and the behavior of each `parse_*` method. It covers the heuristic logic in `parse_chunk`, the field iteration loop in `parse_message`, packed repeated field handling, and zigzag decoding.

For the base class infrastructure (`types`, `native_types`, `safe_call`, `match_handler`), see [Parser Base Class](#4.3). For the wire-level reading functions (`read_varint`, `read_identifier`, `read_value`) that `parse_message` calls, see [Wire Format Deserialization](#4.2). For configuration of field types and enums that influence dispatch, see [Configuration Reference](#3).

---

## StandardParser Initialization

`StandardParser` ([protobuf_inspector/types.py:9-33]()) subclasses `Parser` and registers all built-in type handlers in its `__init__`. The key work of `__init__` is populating `self.native_types` with a `(handler_function, wire_type)` tuple for every known type name, by iterating a static mapping and using `getattr` to locate the matching `parse_*` method.

**Type registration map (from `__init__`):**

| Wire Type | Registered Type Names |
|-----------|----------------------|
| `0` (varint) | `varint`, `sint32`, `sint64`, `int32`, `int64`, `uint32`, `uint64`, `enum`, `bool` |
| `1` (64-bit) | `64bit`, `sfixed64`, `fixed64`, `double` |
| `2` (length-delimited) | `chunk`, `bytes`, `string`, `message`, `packed`, `dump` |
| `5` (32-bit) | `32bit`, `sfixed32`, `fixed32`, `float` |

[protobuf_inspector/types.py:25-33]()

Additionally, `__init__` sets several instance-level configuration attributes:

| Attribute | Default | Purpose |
|-----------|---------|---------|
| `message_compact_max_lines` | `4` | Max field lines before switching to expanded output |
| `packed_compact_max_lines` | `20` | Max element lines before switching to expanded output |
| `dump_prefix` | `"dump."` | Filename prefix for `parse_dump` output |
| `dump_index` | `0` | Counter incremented per dump file written |
| `wire_types_not_matching` | `False` | Set to `True` if same field number appears with different wire types |
| `groups_observed` | `False` | Set to `True` if wire type 3/4 group fields are encountered |

[protobuf_inspector/types.py:16-23]()

Sources: [protobuf_inspector/types.py:9-33]()

---

## Class Hierarchy

**Diagram: Inheritance and delegation chain**

```mermaid
graph TD
    A["Parser\n(parser.py)"]
    B["StandardParser\n(types.py)"]
    C["parse_message()"]
    D["parse_chunk()"]
    E["parse_varint() / parse_sint32() / ..."]
    F["parse_32bit() / parse_64bit()"]
    G["parse_packed()"]
    H["parse_dump()"]
    I["parse_enum()"]

    B -->|"extends"| A
    B -->|"defines"| C
    B -->|"defines"| D
    B -->|"defines"| E
    B -->|"defines"| F
    B -->|"defines"| G
    B -->|"defines"| H
    B -->|"defines"| I

    A -->|"provides safe_call()"| C
    A -->|"provides match_handler()"| C
    A -->|"provides to_display_compactly()"| C
    A -->|"provides hex_dump()"| D
```

Sources: [protobuf_inspector/types.py:1-33](), [protobuf_inspector/parser.py:8-93]()

---

## `parse_message`: Field Iteration Loop

`parse_message(file, gtype, endgroup=None)` ([protobuf_inspector/types.py:49-89]()) is the central recursive function. It reads fields one at a time until EOF (or an end-group tag), formats each one, and returns a formatted string.

**Diagram: parse_message control flow**

```mermaid
flowchart TD
    START["parse_message(file, gtype)"]
    CHECK["gtype in self.types?"]
    ERR1["raise Exception: Unknown message type"]
    LOOP["read_identifier(file)\n→ key, wire_type"]
    EOF["key is None → break"]
    READVAL["read_value(file, wire_type)"]
    ENDGRP["wire_type == 4?\n(end group tag)"]
    SETEND["endgroup[0] = key, break"]
    LOOKUP["get_message_field_entry(gtype, key)\n→ type, field"]
    GRPCHECK["wire_type == 3?\n(start group)"]
    GRPPARSE["parse_message(file, type, end)\nrecurse into group"]
    DEFAULT["type = default_handlers[wire_type]\n(varint/chunk/32bit/64bit)"]
    SAFECALL["safe_call(\n  match_handler(type, wire_type)(x, type)\n)"]
    APPENDLINE["lines.append(key + field + result)"]
    COMPACT["to_display_compactly?\n(≤ message_compact_max_lines lines)"]
    INLINED["return 'gtype(field, field, ...)'"]
    EXPANDED["return 'gtype:\\n  field\\n  field...'"]

    START --> CHECK
    CHECK -->|"no"| ERR1
    CHECK -->|"yes"| LOOP
    LOOP -->|"None"| EOF
    LOOP -->|"key, wire_type"| READVAL
    READVAL --> ENDGRP
    ENDGRP -->|"yes"| SETEND
    ENDGRP -->|"no"| LOOKUP
    LOOKUP --> GRPCHECK
    GRPCHECK -->|"yes"| GRPPARSE
    GRPCHECK -->|"no"| DEFAULT
    DEFAULT -->|"user type defined"| SAFECALL
    DEFAULT -->|"fallback to wire default"| SAFECALL
    GRPPARSE --> APPENDLINE
    SAFECALL --> APPENDLINE
    APPENDLINE --> LOOP
    EOF --> COMPACT
    COMPACT -->|"yes"| INLINED
    COMPACT -->|"no"| EXPANDED
```

Sources: [protobuf_inspector/types.py:49-89]()

### Field Name and Type Resolution

`get_message_field_entry(gtype, key)` ([protobuf_inspector/types.py:38-47]()) looks up `self.types[gtype][key]`. The entry can be:
- A plain string: `"string"` → type is `"string"`, field name is `None` (displayed as `<string>`)
- A tuple: `("string", "username")` → type is `"string"`, field name is `"username"`

If no entry exists, both `type` and `field` are `None`, and the wire-type default is used as the type.

### Compact vs. Expanded Output

`to_display_compactly` (inherited from `Parser`) checks whether the message type has an explicit `"compact"` key in `self.types`, then falls back to checking line count and total character length against `compact_max_line_length` and `compact_max_length`. In `parse_message`, this check is additionally gated by `message_compact_max_lines` (default: 4).

---

## `parse_chunk`: Heuristic Cascade

`parse_chunk(file, type)` ([protobuf_inspector/types.py:115-140]()) is the default handler for wire type 2 (length-delimited) when no explicit type is declared. It tries interpretations in order, returning the first that succeeds.

**Diagram: parse_chunk heuristic cascade**

```mermaid
flowchart TD
    IN["parse_chunk(file, type)\nraw bytes chunk"]
    EMPTY["chunk is empty?\nreturn 'empty chunk'"]
    TRY_MSG["Try: parse_message(BytesIO(chunk), 'message')"]
    MSG_OK["Return nested message output"]
    TRY_PACKED["Try: parse_packed(...)\n(only if len(chunk) >= 5)"]
    PACKED_OK["Return packed repeated output"]
    TRY_STR["Try: chunk.decode('utf-8')\n+ is_probable_string() check"]
    STR_OK["Return parse_string output"]
    FALLBACK["Fallback: parse_bytes()\n→ hex dump"]

    IN --> EMPTY
    EMPTY -->|"no"| TRY_MSG
    TRY_MSG -->|"success"| MSG_OK
    TRY_MSG -->|"exception"| TRY_PACKED
    TRY_PACKED -->|"success"| PACKED_OK
    TRY_PACKED -->|"exception"| TRY_STR
    TRY_STR -->|"success + probable"| STR_OK
    TRY_STR -->|"UnicodeError or improbable"| FALLBACK
```

Sources: [protobuf_inspector/types.py:115-140]()

### `is_probable_string` Heuristic

`is_probable_string(string)` ([protobuf_inspector/types.py:104-113]()) applies two thresholds to a decoded UTF-8 string:

| Check | Threshold | Rejects if... |
|-------|-----------|---------------|
| Control character ratio | 10% | `controlchars / total > 0.1` |
| Alphanumeric ratio | 50% | `alnum / total < 0.5` |

Both checks must pass for the string to be considered "probable". This filters out binary data that happens to be valid UTF-8.

Sources: [protobuf_inspector/types.py:104-113]()

---

## Varint Type Handlers

All varint handlers accept an integer `x` (the raw decoded varint) and a `type` string.

**Diagram: varint handler dispatch**

```mermaid
flowchart LR
    RAW["raw varint x (uint64)"]
    PV["parse_varint(x, type)\nheuristic signed display"]
    PS32["parse_sint32(x, type)\nzigzag decode, assert < 2^32"]
    PS64["parse_sint64(x, type)\nzigzag decode, assert < 2^64"]
    PI32["parse_int32(x, type)\nsign-extend, assert in int32 range"]
    PI64["parse_int64(x, type)\nsign-extend to int64"]
    PU32["parse_uint32(x, type)\nassert < 2^32"]
    PU64["parse_uint64(x, type)\nassert < 2^64"]
    PB["parse_bool(x, type)\nassert x in {0,1}"]
    PE["parse_enum(x, type)\nlookup in self.types[type]"]

    RAW --> PV
    RAW --> PS32
    RAW --> PS64
    RAW --> PI32
    RAW --> PI64
    RAW --> PU32
    RAW --> PU64
    RAW --> PB
    RAW --> PE
```

Sources: [protobuf_inspector/types.py:94-102](), [protobuf_inspector/types.py:157-186](), [protobuf_inspector/types.py:229-235]()

### `parse_varint` (default, heuristic)

[protobuf_inspector/types.py:94-102]()

Displays the raw unsigned value. If the value is within 20000 of `2^64` (i.e., it would be a small negative number in two's-complement int64), it also prepends the negative interpretation. Example output: `-3 (18446744073709551613)`.

### Signed/Unsigned Varint Types

| Handler | Assertion | Transformation |
|---------|-----------|----------------|
| `parse_sint32` | `0 ≤ x < 2^32` | `zigzag(x)` |
| `parse_sint64` | `0 ≤ x < 2^64` | `zigzag(x)` |
| `parse_int32` | result in `[-2^31, 2^31)` | sign-extend from uint64, then range check |
| `parse_int64` | `0 ≤ x < 2^64` | sign-extend: if `x ≥ 2^63`, subtract `2^64` |
| `parse_uint32` | `0 ≤ x < 2^32` | none |
| `parse_uint64` | `0 ≤ x < 2^64` | none |
| `parse_bool` | `x ∈ {0, 1}` | `bool(x)` |

Sources: [protobuf_inspector/types.py:157-186]()

### Zigzag Decoding

`zigzag(x)` ([protobuf_inspector/types.py:249-252]()) is a module-level function used by `parse_sint32` and `parse_sint64`:

- If the lowest bit is `1` (negative): returns `-(( x >> 1) + 1)`
- If the lowest bit is `0` (non-negative): returns `x >> 1`

This is the standard protobuf zigzag encoding that interleaves positive and negative integers: `0 → 0`, `1 → -1`, `2 → 1`, `3 → -2`, etc.

Sources: [protobuf_inspector/types.py:249-252]()

### `parse_enum`

[protobuf_inspector/types.py:229-235]()

Looks up `x` in `self.types[type]`. Raises exceptions if the enum type is not defined in `self.types` or if the integer value has no mapping. Returns the symbolic name as a colored string.

---

## Fixed-Width Type Handlers

### 32-bit types

| Handler | `struct` format | Output |
|---------|----------------|--------|
| `parse_32bit` (default) | `<i`, `<I`, `<f` | `"0xHHHHHHHH / signed / float"` |
| `parse_sfixed32` | `<I` (unsigned) | unsigned decimal |
| `parse_fixed32` | `<i` (signed) | signed decimal |
| `parse_float` | `<f` | float decimal |

> **Note:** `parse_sfixed32` and `parse_fixed32` use the opposite `struct` format from what their names imply — this is an existing behavior in the source.

[protobuf_inspector/types.py:142-146](), [protobuf_inspector/types.py:211-218]()

### 64-bit types

| Handler | `struct` format | Output |
|---------|----------------|--------|
| `parse_64bit` (default) | `<q`, `<Q`, `<d` | `"0xHHH...HHH / signed / double"` |
| `parse_sfixed64` | `<Q` (unsigned) | unsigned decimal |
| `parse_fixed64` | `<q` (signed) | signed decimal |
| `parse_double` | `<d` | double decimal |

[protobuf_inspector/types.py:148-152](), [protobuf_inspector/types.py:220-227]()

---

## Length-Delimited Type Handlers

### `parse_string`

[protobuf_inspector/types.py:188-190]()

Decodes the byte content as UTF-8 (raises `UnicodeDecodeError` on failure) and formats it as a quoted, `repr`-escaped string.

### `parse_bytes`

[protobuf_inspector/types.py:192-194]()

Calls `self.hex_dump(file)` (inherited from `Parser`) and returns the hex dump with a byte count header.

### `parse_packed`

[protobuf_inspector/types.py:196-209]()

Handles packed repeated fields. The `gtype` argument must be in the form `"packed <element_type>"` (e.g., `"packed sint32"`). The function:

1. Strips the `"packed "` prefix to get the element type.
2. Resolves the element type's handler and wire type via `match_native_type`.
3. Reads successive values of that wire type until EOF, calling `safe_call(handler, x, type)` for each.
4. Applies the same compact/expanded display logic as `parse_message`, gated by `packed_compact_max_lines`.

Compact output: `[val1, val2, val3]`  
Expanded output:
```
packed:
    val1
    val2
    ...
```

Sources: [protobuf_inspector/types.py:196-209]()

### `parse_dump`

[protobuf_inspector/types.py:240-246]()

Writes the raw bytes to a file named `dump_prefix + str(dump_index)` (e.g., `dump.0`, `dump.1`) and increments `dump_index`. Returns a summary string like `"42 bytes written to dump.0"`. Useful for extracting binary blobs embedded in a protobuf message for separate analysis.

---

## Complete Handler Reference

**Diagram: All parse_* methods mapped to wire types and type name strings**

```mermaid
flowchart LR
    subgraph WT0 ["Wire Type 0 (varint)"]
        direction TB
        PVA["parse_varint\n→ 'varint'"]
        PS3["parse_sint32\n→ 'sint32'"]
        PS6["parse_sint64\n→ 'sint64'"]
        PI3["parse_int32\n→ 'int32'"]
        PI6["parse_int64\n→ 'int64'"]
        PU3["parse_uint32\n→ 'uint32'"]
        PU6["parse_uint64\n→ 'uint64'"]
        PBO["parse_bool\n→ 'bool'"]
        PEN["parse_enum\n→ 'enum'"]
    end

    subgraph WT1 ["Wire Type 1 (64-bit)"]
        direction TB
        P64["parse_64bit\n→ '64bit'"]
        PSF6["parse_sfixed64\n→ 'sfixed64'"]
        PF64["parse_fixed64\n→ 'fixed64'"]
        PDO["parse_double\n→ 'double'"]
    end

    subgraph WT2 ["Wire Type 2 (length-delimited)"]
        direction TB
        PCH["parse_chunk\n→ 'chunk'"]
        PBY["parse_bytes\n→ 'bytes'"]
        PST["parse_string\n→ 'string'"]
        PME["parse_message\n→ 'message'"]
        PPA["parse_packed\n→ 'packed'"]
        PDU["parse_dump\n→ 'dump'"]
    end

    subgraph WT5 ["Wire Type 5 (32-bit)"]
        direction TB
        P32["parse_32bit\n→ '32bit'"]
        PSF3["parse_sfixed32\n→ 'sfixed32'"]
        PF32["parse_fixed32\n→ 'fixed32'"]
        PFL["parse_float\n→ 'float'"]
    end
```

Sources: [protobuf_inspector/types.py:25-33](), [protobuf_inspector/types.py:94-252]()

---

## Error Conditions and Assertions

Each handler uses Python `assert` statements to enforce protobuf type constraints. A failed assertion propagates as an `AssertionError` and is caught by `safe_call` in the parent `parse_message`, which records the error and emits a hex dump in place of the field's value. This means a single malformed field does not abort parsing of the entire message.

| Handler | Failure condition |
|---------|------------------|
| `parse_sint32` | `x ≥ 2^32` |
| `parse_sint64` | `x ≥ 2^64` |
| `parse_int32` | signed result outside `[-2^31, 2^31)` |
| `parse_uint32` | `x ≥ 2^32` |
| `parse_bool` | `x > 1` |
| `parse_enum` | type not in `self.types`, or value not in type dict |
| `parse_packed` | `gtype` does not start with `"packed "` |
| `parse_message` | unknown message type, unexpected end-group, group not ended |

Sources: [protobuf_inspector/types.py:157-235](), [protobuf_inspector/parser.py:66-79]()