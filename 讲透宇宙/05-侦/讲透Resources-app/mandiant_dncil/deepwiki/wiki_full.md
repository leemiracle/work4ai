# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [dncil/__init__.py](dncil/__init__.py)

</details>



`dncil` is a pure-Python Common Intermediate Language (`CIL`) disassembly library designed to parse headers, instructions, and exception handlers of `.NET` managed methods [README.md:9](). By providing a Python-native alternative to C#-based libraries like `dnlib`, `dncil` enables developers to analyze `.NET` binaries programmatically without requiring a `C#` development environment or runtime [README.md:11-15](), while serving as a direct port of core CIL parsing routines inspired by `dnlib` [README.md:139]().

## Scope and Design Goals

The primary goal of `dncil` is to bridge the gap between `.NET` managed execution concepts and Python-based security research, static analysis, and tooling pipelines. It focuses exclusively on method body disassembly and structure representation rather than full PE file loading or high-level metadata editing. 

When analyzing real-world binaries, `dncil` is typically paired with PE metadata parsing libraries like `dnfile` to locate managed methods via Relative Virtual Addresses (RVAs) and resolve metadata tokens [README.md:19-35](). The library exposes an object-oriented API where managed method bodies are represented by `CilMethodBody` [README.md:50]() and individual instructions are represented by `Instruction` [README.md:71]().

```mermaid
graph TD
    DNFile["dnfile"] -->|ResolvesMethodRVA| MethodBytes["BytesStream"]
    MethodBytes -->|ParsedBy| MethodReader["CilMethodBodyReaderBase"]
    MethodReader -->|Instantiates| MethodBody["CilMethodBody"]
    MethodBody -->|Contains| InsnList["Instruction"]
    OpCodeTable["OpCodes"] -->|DecodesMnemonic| InsnList
```
Sources: [README.md:9-72](), [README.md:139]()

## Child Pages and Documentation Structure

Because `dncil` is structured around modular disassembly components, this wiki is divided into focused child pages:

- [Getting Started](#1.1) — Details installation via `pip`, Python version requirements, development extras installation, and a minimal usage example reading a method body directly from bytes.
- [Example Scripts](#1.2) — Provides a walkthrough of `scripts/print_cil_from_bytes.py` and `scripts/print_cil_from_dn_file.py`, detailing the `dnfile` adapter reader and metadata token resolution.

Sources: [README.md:1-139]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dncil/cil/opcode.py](dncil/cil/opcode.py)
- [dncil/version.py](dncil/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The purpose of this page is to guide developers through installing `dncil`, understanding its Python environment requirements, configuring development dependencies (`dev` extras), and writing a minimal usage example that parses and disassembles a .NET Common Intermediate Language (`CIL`) method body directly from raw byte streams. 

This document serves as the primary entry point for setting up a working `dncil` environment for both usage as a library dependency and active development.

Sources:
- `README.md:9-16`
- `setup.py:28-66`

---

## Python Version Requirements and Installation

`dncil` requires a modern Python runtime and targets Python 3.10 or newer. Package metadata defined in `setup.py` enforces this requirement [setup.py:65]().

### Standard Installation
To install the stable release of `dncil` from PyPI using `pip`, execute:

```bash
$ pip install dncil
```

If you need to install a specific version or install from a local source checkout, use `pip` pointing to your local directory [README.md:114]():

```bash
$ pip install /local/path/to/src
```

Sources:
- `README.md:95-102`
- `setup.py:65-65`

---

## Development Extras and Environment Setup

For contributors or users who wish to run tests, execute linting checks, or run example scripts that parse full Portable Executable (`PE`) files (which require `dnfile`), `dncil` provides a `dev` extra installation target [setup.py:40-53]().

### Development Dependencies
The `dev` extra installs a curated set of tools for testing, static analysis, and parsing:
- **Testing**: `pytest` (v9.1.1), `pytest-sugar`, `pytest-instafail`, `pytest-cov` [setup.py:42-45]()
- **Code Style & Linting**: `pycodestyle`, `black` (v26.5.1), `isort` (v8.0.1), `mypy` [setup.py:46-49]()
- **Parsing & Utilities**: `dnfile` (v0.18.0) for PE metadata access, `hexdump` for byte visualization [setup.py:50-51]()

To install `dncil` locally with all development extras enabled:

```bash
$ pip install /local/path/to/src[dev]
```

### Verification Commands
Once installed, you can verify your environment by running the test suite and checking code style constraints [README.md:121-135]():

```bash
# Run test suite via pytest
$ pytest /local/path/to/src/tests

# Check formatting and typing via linters
$ black -l 120 -c /local/path/to/src
$ isort --profile black --length-sort --line-width 120 -c /local/path/to/src
$ mypy --config-file /local/path/to/src/.github/mypy/mypy.ini /local/path/to/src/dncil/ /local/path/to/src/scripts/ /local/path/to/src/tests/
```

```mermaid
graph TD
    User["UserEnvironment"] -->|pip install .[dev]| Setup["setup.py"]
    Setup -->|installs| Core["dncil Core Package"]
    Setup -->|installs| DevDeps["Development Dependencies"]
    DevDeps --> PyTest["pytest"]
    DevDeps --> MyPy["mypy"]
    DevDeps --> DnFile["dnfile"]
    
    sub: "Sources"
    style Setup fill:none,stroke:none
```
Sources:
- `setup.py:40-66`
- `README.md:107-135`

---

## Minimal Usage Example: Reading a Method Body from Bytes

`dncil` is designed to parse method bodies independently of container file formats. A method body can be read directly from an in-memory byte stream (such as raw bytes extracted from a PE file's .text section).

Below is a minimal conceptual flow showing how raw method bytes are handled by `CilMethodBody` and broken down into individual `Instruction` objects.

```mermaid
graph TD
    RawBytes["RawByteStream"] -->|passed to| MethodBody["CilMethodBody"]
    MethodBody -->|parses header| Header["MethodHeader"]
    MethodBody -->|parses instructions| Insts["InstructionList"]
    Insts -->|contains| SingleInst["Instruction"]
    SingleInst -->|exposes| Mnemonic["insn.mnemonic"]
    SingleInst -->|exposes| Operand["insn.operand"]
    
    sub: "Code Entities"
    style MethodBody fill:none,stroke:none
    style SingleInst fill:none,stroke:none
```
Sources:
- `README.md:50-93`

### Usage Pattern
While complete scripts like `scripts/print_cil_from_bytes.py` and `scripts/print_cil_from_dn_file.py` demonstrate end-to-end integration, the core programmatic interaction relies on instantiating a method reader over a byte buffer. 

For example, inspecting instructions programmatically involves iterating over `instructions` retrieved from the parsed method body [README.md:74-93]():

```python
import hexdump
from dncil.cil.body import CilMethodBody
# (Assuming method_bytes is a bytes object containing a valid tiny or fat .NET method header and CIL code)

# Parse method body from raw bytes
# main_method_body = CilMethodBody(method_bytes)

# Inspect instructions
# for insn in main_method_body.instructions:
#     print(f"{insn.offset:04X}    {insn.mnemonic}    {insn.operand}")
```

Sources:
- `README.md:17-106`

---

# Page: Example Scripts

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/print_cil_from_bytes.py](scripts/print_cil_from_bytes.py)
- [scripts/print_cil_from_dn_file.py](scripts/print_cil_from_dn_file.py)

</details>



## Purpose and Scope

This page provides a technical walkthrough of the example scripts provided in the `scripts/` directory of `dncil`: `scripts/print_cil_from_bytes.py` and `scripts/print_cil_from_dn_file.py`. These scripts demonstrate how to integrate `dncil` with raw byte streams and full .NET PE files (using `dnfile`), implement custom method body readers, resolve metadata tokens, and format operands for display.

Sources: `scripts/print_cil_from_bytes.py:1-34`(), `scripts/print_cil_from_dn_file.py:1-150`()

---

## Raw Bytes Script (`scripts/print_cil_from_bytes.py`)

The `scripts/print_cil_from_bytes.py` script illustrates the simplest usage pattern for `dncil`: reading raw binary data representing a single managed method body from disk and disassembling it directly without PE metadata context.

### Execution Flow

1. Opens the target file in binary read mode (`"rb"`) and loads its contents into memory (`scripts/print_cil_from_bytes.py:16-17`()).
2. Invokes `reader.read_method_body_from_bytes(dn)` to parse the method body header, flags, code size, and instructions (`scripts/print_cil_from_bytes.py:20`()).
3. Catches any `MethodBodyFormatError` exceptions raised during malformed header or instruction decoding (`scripts/print_cil_from_bytes.py:21-23`()).
4. Iterates over the decoded instructions and prints their string representations (`scripts/print_cil_from_bytes.py:25-26`()).

Sources: `scripts/print_cil_from_bytes.py:15-33`()

---

## .NET PE File Script (`scripts/print_cil_from_dn_file.py`)

The `scripts/print_cil_from_dn_file.py` script provides a complete example of disassembling all managed methods within a .NET PE file. It bridges `dnfile`'s high-level metadata structures with `dncil`'s low-level CIL parser by implementing a custom reader adapter and a token resolution layer.

### The dnfile Adapter Reader (`DnfileMethodBodyReader`)

To allow `dncil` to consume method bodies directly from a `dnfile` PE instance (`dnPE`), `scripts/print_cil_from_dn_file.py` defines `DnfileMethodBodyReader`, which inherits from `CilMethodBodyReaderBase` (`scripts/print_cil_from_dn_file.py:30`()).

```mermaid
graph TD
    A["DnfileMethodBodyReader"] --> B["CilMethodBodyReaderBase"]
    C["dnPE"] -->|get_offset_from_rva| A
    A -->|read| D["dnPE.get_data"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Adapter pattern bridging `dnfile` PE structures to `dncil` method body reading.*

Sources: `scripts/print_cil_from_dn_file.py:30-50`()

- `__init__(self, pe: dnPE, row: MethodDefRow)`: Computes the initial file offset from the method definition row's RVA (`scripts/print_cil_from_dn_file.py:31-34`()).
- `read(self, n: int) -> bytes`: Fetches `n` bytes from the PE file using the current offset and advances it (`scripts/print_cil_from_dn_file.py:36-40`()).
- `tell(self) -> int` and `seek(self, offset: int)`: Manage internal stream positioning required during fat header and exception header parsing (`scripts/print_cil_from_dn_file.py:42-49`()).

### Token Resolution and User Strings

CIL instructions often contain metadata tokens (e.g., `Field`, `MethodDef`, `TypeRef`, or string tokens). `scripts/print_cil_from_dn_file.py` implements token resolution helpers to translate raw tokens into readable metadata table rows or strings.

- `read_dotnet_user_string(pe: dnfile.dnPE, token: StringToken)`: Fetches user strings from the `#US` metadata stream using `token.rid` (`scripts/print_cil_from_dn_file.py:52-62`()).
- `resolve_token(pe: dnPE, token: Token) -> Any`: Dispatches resolution based on token type. If it is a `StringToken`, it calls `read_dotnet_user_string` (`scripts/print_cil_from_dn_file.py:67-68`()). Otherwise, it looks up the target metadata table via `DOTNET_META_TABLES_BY_INDEX` and retrieves the corresponding row `table.rows[token.rid - 1]` (`scripts/print_cil_from_dn_file.py:70-84`()).

Sources: `scripts/print_cil_from_dn_file.py:52-85`()

### Operand Formatting

The `format_operand(pe: dnPE, operand: Any) -> str` function translates raw instruction operands into human-readable strings based on their underlying types:
- Resolves `Token` instances via `resolve_token` (`scripts/print_cil_from_dn_file.py:94-95`()).
- Wraps string operands in double quotes (`scripts/print_cil_from_dn_file.py:97-98`()).
- Formats integers as hex values (`scripts/print_cil_from_dn_file.py:99-100`()).
- Formats branch target lists as hexadecimal lists (`scripts/print_cil_from_dn_file.py:101-102`()).
- Extracts fully qualified names for `MemberRefRow`, `TypeRefRow`, `FieldRow`, and `MethodDefRow` (`scripts/print_cil_from_dn_file.py:103-109`()).

Sources: `scripts/print_cil_from_dn_file.py:92-113`()

### Main Execution Loop

The `main` function coordinates PE loading and instruction iteration:
1. Instantiates `dnfile.dnPE(args.path)` (`scripts/print_cil_from_dn_file.py:118`()).
2. Iterates over all rows in `pe.net.mdtables.MethodDef`, filtering out abstract or PInvoke methods that lack managed bodies (`scripts/print_cil_from_dn_file.py:120-123`()).
3. Calls `read_method_body(pe, row)` to construct a `CilMethodBody` instance via `DnfileMethodBodyReader` (`scripts/print_cil_from_dn_file.py:87-89`(), `scripts/print_cil_from_dn_file.py:126`()).
4. Prints instruction offsets, raw instruction bytes, opcodes, and formatted operands (`scripts/print_cil_from_dn_file.py:135-142`()).

```mermaid
graph TD
    A["dnfile.dnPE"] -->|MethodDef rows| B["main"]
    B -->|read_method_body| C["DnfileMethodBodyReader"]
    C -->|CilMethodBody| D["CilMethodBody"]
    D -->|instructions| E["format_operand"]
    E -->|resolve_token| F["dnfile.net.mdtables"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow across `dnfile`, `DnfileMethodBodyReader`, token resolution, and operand formatting.*

Sources: `scripts/print_cil_from_dn_file.py:116-149`()

---

# Page: CIL Disassembly Core

# CIL Disassembly Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dncil/cil/__init__.py](dncil/cil/__init__.py)

</details>



The `dncil/cil` package serves as the core parsing and disassembly engine of `dncil`, translating raw byte streams or .NET metadata structures into structured Common Intermediate Language (`CIL`) method bodies, instructions, and exception handlers. 

This parent page provides a high-level architectural overview of the core disassembly components, including method bodies, readers, instructions, opcode tables, and error handling. For deep technical implementation details, refer to the respective child pages linked below.

```mermaid
graph TD
    subgraph "CIL Disassembly Core Architecture"
        A["CilMethodBody"] --> B["CilMethodBodyReaderBase"]
        B --> C["Instruction"]
        C --> D["OpCode"]
    end
```
Sources: [README.md:50-93]()

---

## 2.1. Method Body Parsing (`CilMethodBody`)

Managed methods in .NET are structured using either tiny or fat method headers, determined by flags embedded in the initial byte of the method body. The `CilMethodBody` class manages the parsing of these headers, code size calculations, and the iteration loop that decodes raw bytes into individual instructions.

For details, see [Method Body Parsing (CilMethodBody)](#2.1).

Sources: [README.md:50-70]()

---

## 2.2. Method Body Readers

Method body readers provide an abstract interface (`CilMethodBodyReaderBase`) and concrete implementations (such as `CilMethodBodyReaderBytes`) to handle the sequential extraction of primitive types, metadata tokens, branch targets, and operands from method byte streams. 

For details, see [Method Body Readers](#2.2).

Sources: [README.md:19-35]()

---

## 2.3. Instructions

Each individual `CIL` instruction is represented by the `Instruction` class. It encapsulates the instruction's byte offset, opcode, variable-length operand, total size, mnemonic string, and helper predicates (such as `is_ldstr()`) to simplify analysis patterns.

For details, see [Instructions](#2.3).

Sources: [README.md:71-93]()

---

## 2.4. Opcode Tables and Enums

The package maintains a centralized registry of opcodes (`OpCode` and `OpCodes`) supporting both single-byte and multi-byte instruction prefixes. Associated enums such as `OperandType`, `FlowControl`, `StackBehaviour`, and `CorILMethod` define how opcodes behave and how their operands are parsed.

For details, see [Opcode Tables and Enums](#2.4).

Sources: [README.md:71-93]()

---

## 2.5. Error Handling

Malformed method headers, unexpected end-of-stream conditions, or invalid instruction encodings are managed through `MethodBodyFormatError`. This ensures that corruption during header, instruction, or section parsing is cleanly caught and reported.

For details, see [Error Handling](#2.5).

Sources: [README.md:9-15]()

---

```mermaid
graph TD
    subgraph "Parsing Flow Space"
        RawBytes["RawMethodBytes"] --> Reader["CilMethodBodyReaderBytes"]
        Reader --> Body["CilMethodBody"]
        Body --> Insn["Instruction"]
    end
```
Sources: [README.md:50-93]()

---

# Page: Method Body Parsing (CilMethodBody)

# Method Body Parsing (CilMethodBody)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/__init__.py](dncil/cil/body/__init__.py)
- [dncil/cil/body/flags.py](dncil/cil/body/flags.py)

</details>



## Purpose and Scope

The `CilMethodBody` class is responsible for parsing managed .NET method bodies from a CIL byte stream. It handles method header decoding (distinguishing between tiny and fat formats), flag evaluation, instruction stream iteration, byte reconstruction helpers, and extra data section dispatch. 

This page provides a high-level overview of method body parsing structures. For detailed information regarding exception handler tables and clauses, see [Exception Handlers](#2.1.1).

Sources: `dncil/cil/body/__init__.py:25-58`()

---

## Method Body Initialization and Structure

When a method body is instantiated, `CilMethodBody.__init__` coordinates the sequential parsing steps: recording the starting offset via the reader, parsing the header, reading instructions, handling extra data sections, and capturing raw body bytes.

```mermaid
graph TD
    A["CilMethodBody.__init__"] --> B["CilMethodBody.parse_header"]
    B --> C["CilMethodBody.parse_instructions"]
    C --> D["CilMethodBody.parse_exception_handlers"]
    D --> E["Raw Byte Extraction get_bytes"]
```
*Figure 1: High-level parsing flow inside `CilMethodBody`.*

Sources: `dncil/cil/body/__init__.py:28-54`()

---

## Method Headers and Flags

The method header format is determined by inspecting the initial header byte using `CorILMethod.FormatMask`. Method bodies adopt either a **Tiny** or **Fat** format:

* **Tiny Format**: Used for small methods with a code size less than 64 bytes, no local variables, and a maximum stack depth of 8. The header occupies a single byte, where code size is stored in the upper 6 bits (`header_byte >> 2`).
* **Fat Format**: Used when methods require local variables, a custom maximum stack size, or code sizes exceeding the tiny format limit. The fat header occupies multiple 32-bit integer slots, containing flags, `max_stack`, `code_size`, and an optional `local_var_sig_tok` referencing local variable type signatures.

Header flags are wrapped by the `CilMethodBodyFlags` class, which exposes boolean properties such as `TinyFormat`, `FatFormat`, `MoreSects`, and `InitLocals`.

```mermaid
graph TD
    A["CilMethodBody.parse_header"] --> B{"CorILMethod.FormatMask"}
    B -->|TinyFormat| C["Parse Tiny Header: max_stack=8, header_size=1"]
    B -->|FatFormat| D["Parse Fat Header: CilMethodBodyFlags, max_stack, code_size"]
    D --> E["Token Resolution local_var_sig_tok"]
```
*Figure 2: Method header parsing dispatch logic.*

Sources: `dncil/cil/body/__init__.py:78-114`(), `dncil/cil/body/flags.py:14-52`()

---

## Instruction Parsing and Byte Reconstruction

Once the header is parsed, `CilMethodBody.parse_instructions` iterates sequentially through the code stream. It invokes the reader to decode individual instructions until the total `code_size` is exhausted.

`CilMethodBody` also provides several helper methods to slice raw byte arrays corresponding to specific regions of the method body:
* `get_bytes()`: Returns the complete raw byte sequence of the method body.
* `get_header_bytes()`: Retrieves the method header bytes.
* `get_instruction_bytes()`: Extracts the CIL instruction stream bytes.
* `get_exception_handler_bytes()`: Yields trailing exception handler or extra data section bytes.

Sources: `dncil/cil/body/__init__.py:62-77`(), `dncil/cil/body/__init__.py:115-125`()

---

## Exception Handlers and Extra Sections

If the `MoreSects` flag is set in `CilMethodBodyFlags`, the method body contains extra data sections following the instruction stream. These sections typically house exception handling clauses.

For detailed documentation on tiny and fat exception handler layouts, clause structures, and boundary alignments, see [Exception Handlers](#2.1.1).

Sources: `dncil/cil/body/__init__.py:126-152`()

---

# Page: Exception Handlers

# Exception Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/__init__.py](dncil/cil/body/__init__.py)
- [dncil/cil/exception.py](dncil/cil/exception.py)

</details>



The purpose and scope of this page is to detail how `dncil` parses and represents exception handler clauses associated with managed method bodies. This includes handling extra data sections, aligning to 4-byte boundaries, parsing tiny and fat exception handler formats, and representing individual clauses via the `ExceptionHandler` class.

## Overview of Exception Handler Parsing

Exception handlers are stored in extra data sections appended to a method body, indicated by the `MoreSects` flag in the method body flags (`CilMethodBodyFlags`) [dncil/cil/body/__init__.py:128-131](). When present, extra data sections start at the first 4-byte aligned boundary following the instruction stream [dncil/cil/body/__init__.py:133-134]().

The section header begins with a header byte that determines whether the section uses a tiny or fat format [dncil/cil/body/__init__.py:137-149](). 

```mermaid
graph TD
    A["CilMethodBody.parse_exception_handlers"] --> B{{"self.flags.MoreSects"}}
    B -->|False| C["Return (No Exception Handlers)"]
    B -->|True| D["Align to 4-byte boundary"]
    D --> E["Read section header byte"]
    E --> F{{"KindMask == 1 and FatFormat"}}
    F -->|Fat Format| G["parse_fat_exception_handlers"]
    F -->|Tiny Format| H["parse_tiny_exception_handlers"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dncil/cil/body/__init__.py:126-152]()*

## Tiny vs Fat Exception Handler Sections

Exception handler sections come in two layouts:
1. **Tiny Sections**: Used when the exception clauses fit within small size constraints. A tiny section header consists of a single header byte followed by 3 padding bytes (or directly preceding clauses if properly aligned), where the section size specifies total bytes. Tiny exception clauses are 12 bytes each (`ExceptionHandler.TINY_SIZE`) [dncil/cil/exception.py:22]().
2. **Fat Sections**: Used when larger offsets or more clauses are required. Indicated by `CorILMethodSect.FatFormat` [dncil/cil/body/__init__.py:144](). The fat header uses 4 bytes (8 bits of flags and 24 bits of total size) [dncil/cil/body/__init__.py:155-157](). Fat exception clauses are 24 bytes each (`ExceptionHandler.FAT_SIZE`) [dncil/cil/exception.py:23]().

### Parsing Implementation Details

Method body parsing logic delegates to `parse_tiny_exception_handlers` or `parse_fat_exception_handlers` depending on the `CorILMethodSect.FatFormat` flag.

```mermaid
classDiagram
    class CilMethodBody {
        +parse_exception_handlers(reader)
        +parse_fat_exception_handlers(reader)
        +parse_tiny_exception_handlers(reader)
        +exception_handlers: List[ExceptionHandler]
    }
    class ExceptionHandler {
        +int TINY_SIZE
        +int FAT_SIZE
        +int exception_type
        +int try_start
        +int try_end
        +int filter_start
        +int handler_start
        +int handler_end
        +Token catch_type
        +is_catch() bool
        +is_filter() bool
        +is_finally() bool
        +is_fault() bool
    }
    CilMethodBody --> ExceptionHandler : contains list

    style CilMethodBody fill:#fff,stroke:#333,stroke-width:2px
    style ExceptionHandler fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dncil/cil/body/__init__.py:126-161](), [dncil/cil/exception.py:19-49]()*

## The `ExceptionHandler` Structure

Each exception clause defines ranges for the `try` block, the exception filter or handler block, and metadata tokens for catch types. The `ExceptionHandler` class exposes predicate methods to inspect the clause type (`is_catch`, `is_filter`, `is_finally`, and `is_fault`) based on bitmasks applied to `exception_type` [dncil/cil/exception.py:35-49]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `exception_type` | `int` | Flags indicating clause type (Catch, Filter, Finally, Fault) |
| `try_start` | `int` | Byte offset where the try block starts |
| `try_end` | `int` | Byte offset where the try block ends |
| `filter_start` | `int` | Byte offset for the filter block (if filter clause) |
| `handler_start` | `int` | Byte offset where the handler block starts |
| `handler_end` | `int` | Byte offset where the handler block ends |
| `catch_type` | `Optional[Token]` | Metadata token for the caught exception type (if catch clause) |

*Sources: [dncil/cil/exception.py:19-49]()*

Sources: [dncil/cil/body/__init__.py:1-203](), [dncil/cil/exception.py:1-49]()

---

# Page: Method Body Readers

# Method Body Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/reader.py](dncil/cil/body/reader.py)

</details>



## Purpose and Scope

Section 2.2 covers the method body reading infrastructure in `dncil`, centered around the `CilMethodBodyReaderBase` abstract base class [dncil/cil/body/reader.py:30-46](). This component provides stream navigation primitives, signed and unsigned integer/float unpacking helpers, and foundational methods required to parse CIL method byte streams. 

For detailed information on how instruction operands, branch targets, switches, and metadata tokens are decoded, see [Operand Decoding](#2.2.1).

Sources: `dncil/cil/body/reader.py:30-46`

---

## CilMethodBodyReaderBase Abstract Interface

The `CilMethodBodyReaderBase` class serves as the abstract blueprint for all method body readers in `dncil` [dncil/cil/body/reader.py:30-46](). Subclasses must implement three core stream manipulation methods:
- `read(n)`: Retrieves `n` bytes from the underlying stream [dncil/cil/body/reader.py:33-36]().
- `tell()`: Returns the current stream offset/RVA [dncil/cil/body/reader.py:38-41]().
- `seek(rva)`: Jumps to a specific absolute offset or RVA within the stream [dncil/cil/body/reader.py:43-46]().

Built on top of these abstract primitives, the base class implements a robust `_unpack()` helper method that coordinates struct unpacking while catching stream exhaustion and raising a `MethodBodyFormatError` when malformed headers or truncated method bodies are encountered [dncil/cil/body/reader.py:48-60]().

```mermaid
classDiagram
    direction TB
    class "CilMethodBodyReaderBase" {
        <<abstract>>
        +read(n: int) bytes
        +tell() int
        +seek(rva: int) int
        +_unpack(data_format: str) Tuple
        +read_uint8() Tuple
        +read_int32() Tuple
        +read_double64() Tuple
    }
    class "CilMethodBodyReaderBytes" {
        +read(n: int) bytes
        +tell() int
        +seek(rva: int) int
    }
    CilMethodBodyReaderBase <|-- CilMethodBodyReaderBytes : "inherits"
```

Sources: `dncil/cil/body/reader.py:30-60`

---

## Primitive Unpacking Helpers

To facilitate low-level parsing of CIL instruction streams and headers, `CilMethodBodyReaderBase` provides a suite of helper methods wrapping Python's `struct` module with little-endian (`<`) formatting [dncil/cil/body/reader.py:73-112](). Each helper returns a tuple containing the decoded value and the raw bytes consumed.

Available primitive readers include:
- **Integers**: `read_uint8`, `read_int8`, `read_uint16`, `read_int16`, `read_uint32`, `read_int32`, `read_uint64`, `read_int64` [dncil/cil/body/reader.py:73-104]()
- **Floating-point numbers**: `read_float32`, `read_double64` [dncil/cil/body/reader.py:105-112]()

Sources: `dncil/cil/body/reader.py:73-112`

---

## Implementing Custom Readers

Custom readers extend `CilMethodBodyReaderBase` to adapt different backing stores (such as raw byte arrays or live PE metadata structures via `dnfile`) into a uniform stream interface consumed by `CilMethodBody` [dncil/cil/body/reader.py:30-46](). By overriding `read`, `tell`, and `seek`, a custom implementation can seamlessly feed instruction decoders without changing higher-level parsing logic.

For details on operand parsing routines invoked during method body iteration, see [Operand Decoding](#2.2.1).

Sources: `dncil/cil/body/reader.py:30-46`

---

# Page: Operand Decoding

# Operand Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/reader.py](dncil/cil/body/reader.py)
- [dncil/cil/enums.py](dncil/cil/enums.py)

</details>



## Purpose and Scope

This page details the operand decoding mechanisms implemented in the `dncil` package. Specifically, it covers the `CilMethodBodyReaderBase` class and its concrete methods responsible for parsing variable-length instruction operands following CIL opcode prefixes, computing branch targets, unpacking inline switch tables, resolving local variables and method arguments, and instantiating CLR metadata token wrappers.

Sources: `[dncil/cil/body/reader.py:30-185]()`, `[dncil/cil/enums.py:12-277]()`

---

## 1. The OperandType Dispatch Mechanism

Instruction operands in Common Intermediate Language (CIL) vary in size and format depending on the instruction's `OperandType`. The `CilMethodBodyReaderBase` class provides a suite of specialized reader functions mapped to these operand types, abstracting stream manipulation and primitive unpacking.

```mermaid
graph TD
    A["CilMethodBodyReaderBase"] --> B["read_inline_none"]
    A --> C["read_inline_i / read_inline_i8"]
    A --> D["read_inline_br_target"]
    A --> E["read_inline_switch"]
    A --> F["read_inline_field / read_inline_method"]
    A --> G["read_inline_string"]
    
    B --> H["Returns (None, b'')"]
    C --> I["Returns (int/float, raw_bytes)"]
    D --> J["Computes Absolute Target Offset"]
    E --> K["Parses Count and Branch Array"]
    F --> L["Returns Token"]
    G --> M["Returns StringToken"]
```
*Figure 1: Operand Reader Dispatch Architecture in Code Entity Space.*

Sources: `[dncil/cil/body/reader.py:30-185]`, `[dncil/cil/enums.py:12-277]`

---

## 2. Branch Target Computation

Conditional and unconditional branch instructions in CIL include inline branch offsets (either 8-bit short forms or 32-bit full forms). The reader calculates absolute instruction offsets for targets using the current instruction's offset, its total size, and the unpacked signed offset value.

Method `read_inline_br_target` reads a 32-bit signed integer (`read_int32`) and resolves the target offset relative to the end of the current instruction:

$$\text{Target Offset} = \text{insn.offset} + \text{insn.size} + \text{branch\_offset}$$

```mermaid
graph LR
    subcode["Stream Pointer"] -->|"Read int32"| Unpack["CilMethodBodyReaderBase._unpack"]
    Unpack -->|"branch_offset"| Calc["CilMethodBodyReaderBase.read_inline_br_target"]
    Calc -->|"insn.offset + insn.size + branch_offset"| Target["Absolute Target Offset"]
```
*Figure 2: Branch Target Resolution Data Flow.*

Sources: `[dncil/cil/body/reader.py:113-120]()`

---

## 3. Inline Switch Decoding

The `switch` CIL instruction takes a variable-length operand table consisting of a 32-bit integer count followed by an array of 32-bit signed branch offsets. 

The `read_inline_switch` method performs the following steps:
1. Reads the count of branch targets using `read_uint32`.
2. Calculates the absolute boundary offset after the instruction and its table.
3. Iterates to parse each individual branch offset from the stream.

Sources: `[dncil/cil/body/reader.py:173-185]()`

---

## 4. Variable and Argument Resolution

Method bodies frequently load or store local variables and method arguments (`arg` and `loc` families of instructions). The reader exposes `is_arg_operand_instruction` to classify instructions that operate on method parameters, distinguishing them from local variable accesses.

Instructions checked by `is_arg_operand_instruction` include:
* `Ldarg`, `Ldarg_S`, `Ldarga`, `Ldarga_S`, `Starg`, `Starg_S`

Sources: `[dncil/cil/body/reader.py:62-72]()`, `[dncil/cil/enums.py:107-114]`, `[dncil/cil/enums.py:207-208]`

---

## 5. Token Operands

CIL instructions referencing metadata tables (such as fields, methods, signatures, and strings) embed 32-bit metadata tokens. `CilMethodBodyReaderBase` provides dedicated helper methods to wrap these raw integers into domain-specific token objects:

* `read_inline_field`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a field metadata entry.
* `read_inline_method`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a method metadata entry.
* `read_inline_sig`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a standalone signature.
* `read_inline_string`: Unpacks a 32-bit uint and wraps it in a `StringToken` instance pointing to the User String (`#US`) heap.

Sources: `[dncil/cil/body/reader.py:121-172]()`, `[dncil/clr/token.py]`

---

# Page: Instructions

# Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/instruction.py](dncil/cil/instruction.py)

</details>



## Purpose and Scope

This page covers the technical implementation of the `Instruction` class located in `dncil/cil/instruction.py`. The `Instruction` class serves as the primary data structure for representing individual Common Intermediate Language (CIL) instructions within managed method bodies. It encapsulates instruction metadata including stream offset, opcode, operands, raw byte sequences, calculated sizes, mnemonics, and a comprehensive set of inspection predicates and helper methods.

Sources: [dncil/cil/instruction.py:22-311]()

---

## 1. The Instruction Data Model

The `Instruction` class is initialized without parameters, setting up core attributes that are subsequently populated by method body readers during disassembly [dncil/cil/instruction.py:22-31]:

- `self.offset`: The integer byte offset of the instruction relative to the start of the method body.
- `self.opcode`: An `OpCode` instance representing the instruction's operation code.
- `self.opcode_bytes`: The raw `bytes` comprising the opcode (one-byte or two-byte prefix format).
- `self.operand`: The decoded operand, which may be a `Token`, `Local`, `Argument`, `list` (for switch targets), `int`, `float`, or `None`.
- `self.operand_bytes`: The raw `bytes` representing the encoded operand.

```mermaid
graph TD
    subcode["Natural Language to Code Entity Space"]
    InstructionClass["Instruction"]
    OffsetAttr["self.offset"]
    OpcodeAttr["self.opcode"]
    OperandAttr["self.operand"]
    OpcodeBytesAttr["self.opcode_bytes"]
    OperandBytesAttr["self.operand_bytes"]

    InstructionClass --> OffsetAttr
    InstructionClass --> OpcodeAttr
    InstructionClass --> OperandAttr
    InstructionClass --> OpcodeBytesAttr
    InstructionClass --> OperandBytesAttr
```

Sources: [dncil/cil/instruction.py:22-31]()

---

## 2. Size Calculation and Byte Accessors

The size of a CIL instruction depends on its base opcode size and the specific `OperandType` associated with the opcode [dncil/cil/instruction.py:53-87]. The `@property` `size` evaluates the operand type to dynamically compute the total instruction length in bytes [dncil/cil/instruction.py:53-87]:

- **Inline tokens, methods, fields, strings, and 32-bit immediates** (`InlineBrTarget`, `InlineField`, `InlineI`, `InlineMethod`, `InlineSig`, `InlineString`, `InlineTok`, `InlineType`, `ShortInlineR`): `opcode.size + 4` [dncil/cil/instruction.py:57-68].
- **64-bit integers and floating-point numbers** (`InlineI8`, `InlineR`): `opcode.size + 8` [dncil/cil/instruction.py:70-71].
- **Switch targets** (`InlineSwitch`): `opcode.size + 4 + (len(targets) * 4)` [dncil/cil/instruction.py:72-74].
- **Variables / Arguments** (`InlineVar`): `opcode.size + 2` [dncil/cil/instruction.py:75-76].
- **Short forms** (`ShortInlineBrTarget`, `ShortInlineI`, `ShortInlineVar`): `opcode.size + 1` [dncil/cil/instruction.py:77-82].
- **None / Phi** (`InlineNone`, `InlinePhi`): `opcode.size` [dncil/cil/instruction.py:83-84].

```mermaid
graph TD
    subcode2["Code Entity Space - Size Resolution"]
    InstructionSize["Instruction.size"]
    OpCodeOperandType["OpCode.operand_type"]
    InlineCheck{"OperandType Category"}
    Size4["opcode.size + 4"]
    Size8["opcode.size + 8"]
    SizeSwitch["opcode.size + 4 + len(targets) * 4"]
    Size2["opcode.size + 2"]
    Size1["opcode.size + 1"]
    SizeNone["opcode.size"]

    InstructionSize --> OpCodeOperandType
    OpCodeOperandType --> InlineCheck
    InlineCheck -->|InlineI, InlineMethod, etc.| Size4
    InlineCheck -->|InlineI8, InlineR| Size8
    InlineCheck -->|InlineSwitch| SizeSwitch
    InlineCheck -->|InlineVar| Size2
    InlineCheck -->|ShortInlineBrTarget, etc.| Size1
    InlineCheck -->|InlineNone, InlinePhi| SizeNone
```

A set of byte accessor methods allows granular retrieval of raw components [dncil/cil/instruction.py:104-114]:
- `get_bytes()`: Concatenates `opcode_bytes` and `operand_bytes` [dncil/cil/instruction.py:104-106].
- `get_opcode_bytes()`: Returns `opcode_bytes` [dncil/cil/instruction.py:108-110].
- `get_operand_bytes()`: Returns `operand_bytes` [dncil/cil/instruction.py:112-114].
- `get_size()`, `get_opcode_size()`, `get_operand_size()`: Return integer lengths [dncil/cil/instruction.py:92-102].

Sources: [dncil/cil/instruction.py:53-114]()

---

## 3. Predicate and Helper Methods

To simplify analysis and control-flow graph construction, `Instruction` provides specialized predicate methods matching instruction families and opcodes [dncil/cil/instruction.py:116-184]:

- **Control Flow & Branching**:
  - `is_leave()`: Checks for `leave` or `leave.s` [dncil/cil/instruction.py:116-119].
  - `is_br()`: Checks for unconditional `br` or `br.s` [dncil/cil/instruction.py:120-123].
  - `is_br_false()`: Checks for `brfalse` / `brfalse.s` [dncil/cil/instruction.py:124-127].
  - `is_br_true()`: Checks for `brtrue` / `brtrue.s` [dncil/cil/instruction.py:128-131].
  - `is_cond_br()`: Returns `True` for comparison and conditional branch instructions (`bge`, `blt`, `beq`, `bne.un`, etc.) [dncil/cil/instruction.py:132-159].
- **Constants and Strings**:
  - `is_ldstr()`: Checks for `ldstr` [dncil/cil/instruction.py:161-164].
  - `is_ldc()`: Identifies load constant operations including optimized forms (`ldc.i4.m1` through `ldc.i4.8`, `ldc.i4.s`, `ldc.i4`, `ldc.i8`, `ldc.r4`, `ldc.r8`) [dncil/cil/instruction.py:165-183].
  - `get_ldc()`: Extracts and returns the underlying scalar constant value (`int` or `float`) for load constant instructions [dncil/cil/instruction.py:185-196].

Sources: [dncil/cil/instruction.py:116-196]()

---

## 4. String Representation

The `Instruction` class implements standard Python magic methods for formatting and casting [dncil/cil/instruction.py:32-46]:
- `__str__`: Formats the instruction as a disassembly line containing its hexadecimal offset, raw instruction bytes (padded), mnemonic, and operand representation [dncil/cil/instruction.py:32-39].
- `__repr__`: Delegates directly to `__str__` [dncil/cil/instruction.py:41-42].
- `__int__`: Returns the integer `offset` of the instruction [dncil/cil/instruction.py:44-46].

Sources: [dncil/cil/instruction.py:32-46]()

---

# Page: Opcode Tables and Enums

# Opcode Tables and Enums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/enums.py](dncil/cil/enums.py)
- [dncil/cil/opcode.py](dncil/cil/opcode.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This section documents the opcode architecture of `dncil`, focusing on how Common Intermediate Language (CIL) instructions are represented, categorized, and looked up. It covers the `OpCode` metadata wrapper class, the `OpCodes` registry containing predefined instruction definitions, and the supporting enumeration types (`OpCodeValue`, `FlowControl`, and `OpCodeType`) located in the `dncil/cil` package.

Sources: [dncil/cil/opcode.py:1-49](), [dncil/cil/enums.py:1-276]()

---

## The `OpCode` Class and `OpCodes` Registry

CIL instructions are described structurally by the `OpCode` class (`[dncil/cil/opcode.py:17-37]()`), which encapsulates metadata such as the instruction mnemonic name, its numeric value, operand format, flow control characteristics, classification type, and stack manipulation behavior.

```mermaid
graph TD
    sub-name["OpCode Name (str)"] --> OpCodeObj["OpCode Class\ndncil/cil/opcode.py:17"]
    val["OpCodeValue (IntEnum)"] --> OpCodeObj
    operand["OperandType"] --> OpCodeObj
    flow["FlowControl"] --> OpCodeObj
    opt["OpCodeType"] --> OpCodeObj
    push["StackBehaviour (Push)"] --> OpCodeObj
    pop["StackBehaviour (Pop)"] --> OpCodeObj

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Opcode Definitions.*

Sources: [dncil/cil/opcode.py:17-37]()

The `OpCode` class defines a `size` property (`[dncil/cil/opcode.py:38-42]`) which determines whether an instruction takes one or two bytes based on its numeric value:

```python
    @property
    def size(self) -> int:
        """get opcode size"""
        return 1 if self.value < 0x100 or self.value == OpCodeValue.UNKNOWN1 else 2
```
Sources: [dncil/cil/opcode.py:38-42]()

The `OpCodes` registry class (`[dncil/cil/opcode.py:50-239]()`) holds class-level attributes mapping to standard `OpCode` instances, modeled after dnlib specifications. These include primitive, macro, and internal opcodes such as `Nop`, `Break`, `Ldarg_0`, and various prefixed/short-form instructions.

Sources: [dncil/cil/opcode.py:50-239]()

---

## Opcode Enums and Classifications

Instruction semantics are governed by several enumerations defined in `dncil/cil/enums.py`. These enums categorize execution flow, instruction grouping, and numerical byte codes.

```mermaid
graph TD
    subgraph EnumsSpace["dncil/cil/enums.py"]
        OCV["OpcodeValue\nIntEnum: 0x0000 - 0xFE1E"]
        FC["FlowControl\nBranch, Call, Next, Return, etc."]
        OCT["OpCodeType\nPrimitive, Macro, Prefix, etc."]
    end

    subgraph OpcodeSpace["dncil/cil/opcode.py"]
        OC["OpCode\nClass"]
        OG["OpCodes\nRegistry"]
    end

    OCV --> OC
    FC --> OC
    OCT --> OC
    OC --> OG

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data Flow from Enumeration Spaces to Opcode Registries.*

Sources: [dncil/cil/enums.py:12-276](), [dncil/cil/opcode.py:17-239]()

### Summary of Core Enums

| Enum Name | File Path | Description |
| :--- | :--- | :--- |
| `OpCodeValue` | `[dncil/cil/enums.py:12-246]()` | Integer enumeration of all recognized CIL operation codes and multi-byte prefixes (e.g., `Add = 0x0058`, `Call = 0x0028`, `Prefix1 = 0x00FE`). |
| `FlowControl` | `[dncil/cil/enums.py:248-262]()` | Specifies how an instruction alters control flow (e.g., `Branch`, `Call`, `Cond_Branch`, `Next`, `Return`, `Throw`). |
| `OpCodeType` | `[dncil/cil/enums.py:264-276]()` | Defines the category of the opcode (e.g., `Primitive`, `Macro`, `Prefix`, `Annotation`, `Objmodel`). |

Sources: [dncil/cil/enums.py:12-276]()

---

Sources: [dncil/cil/opcode.py:1-239](), [dncil/cil/enums.py:1-276]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/reader.py](dncil/cil/body/reader.py)
- [dncil/cil/error.py](dncil/cil/error.py)

</details>



## Purpose and Scope

The error handling architecture in `dncil` is designed to capture, classify, and report malformed or truncated .NET managed method bodies encountered during CIL disassembly. Because method bodies can originate from untrusted Portable Executable (PE) files or memory dumps, `dncil` relies on a centralized exception type—`MethodBodyFormatError`—to signal structural discrepancies, missing bytes, or out-of-bounds stream accesses during parsing.

This page details the implementation of `MethodBodyFormatError`, the underlying stream reading failure modes within `CilMethodBodyReaderBase._unpack`, and how header, instruction, and exception handler section parsing handle corrupt inputs.

Sources: `dncil/cil/error.py:12-20`(), `dncil/cil/body/reader.py:30-61`()

---

## The `MethodBodyFormatError` Exception

All parsing-related failures in `dncil` raise `MethodBodyFormatError`, which inherits directly from Python's built-in `Exception` class. It encapsulates a descriptive string explaining the exact structural violation or buffer exhaustion point.

```mermaid
graph TD
    A["Exception"] --> B["MethodBodyFormatError"]
    B --> C["__init__(value: str)"]
    B --> D["__str__()"]
    
    style B stroke:#333,stroke-width:2px
```
*Figure 2.5.1: Class hierarchy of `MethodBodyFormatError` bridging to code entities.*

The class is defined with a simple string payload and representation override:

* `MethodBodyFormatError`: Defined in `[dncil/cil/error.py:12-19]()`. Stores a `value` string and returns it via `repr()` when converted to a string.

Sources: `dncil/cil/error.py:12-20`()

---

## Stream Unpacking and Low-Level Failure Modes

Low-level binary parsing is managed by `CilMethodBodyReaderBase`, which provides helper methods for extracting primitive types (`uint8`, `int32`, `float64`, etc.). The core primitive extraction routine is `_unpack()`, located in `[dncil/cil/body/reader.py:48-60]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Stream Read Request"] --> B["Buffer Truncation Check"]
        B --> C["Format Exception Trigger"]
    end

    subgraph "Code Entity Space"
        D["CilMethodBodyReaderBase._unpack()"] --> E["CilMethodBodyReaderBase.read()"]
        E --> F{"len(unpack_bytes) != unpack_size?"}
        F -- Yes --> G["MethodBodyFormatError"]
        F -- No --> H["struct.unpack()"]
        E -- Exception --> G
    end

    A -.-> D
    B -.-> F
    C -.-> G

    style D stroke:#333,stroke-width:2px
    style G stroke:#333,stroke-width:2px
```
*Figure 2.5.2: Mapping natural language parsing failure modes to `CilMethodBodyReaderBase._unpack` execution.*

### The `_unpack` Implementation Logic

When `_unpack(data_format: str)` executes:
1. It calculates the expected size using `struct.calcsize(data_format)` (`[dncil/cil/body/reader.py:50]()`).
2. It records the current stream offset (`[dncil/cil/body/reader.py:51]()`).
3. It attempts to read the requested number of bytes via `self.read(unpack_size)` (`[dncil/cil/body/reader.py:53]()`). If an underlying stream exception occurs, it is intercepted and converted into a `MethodBodyFormatError` (`[dncil/cil/body/reader.py:54-55]()`).
4. It validates that the number of bytes read matches the requested size and is non-empty (`[dncil/cil/body/reader.py:56-60]()`). If a mismatch occurs, a `MethodBodyFormatError` is raised indicating insufficient data at the specific stream offset.

Sources: `dncil/cil/body/reader.py:30-61`()

---

## Header, Instruction, and Section Parsing Failure Modes

During the construction of a `CilMethodBody` and its associated instructions and exception clauses, several distinct failure modes can trigger a `MethodBodyFormatError`:

### 1. Header Parsing Failures
* **Truncated Headers**: If the stream ends before the tiny header flags or fat header size fields can be read, `_unpack` raises `MethodBodyFormatError`.
* **Invalid Fat Header Size/Flags**: Inconsistent header flags (such as reserved bits set or invalid size indicators) cause header validation checks to fail, raising format exceptions.

### 2. Instruction Parsing Failures
* **Unexpected End of Stream**: While iterating through the code size of a method body, encountering an incomplete instruction (e.g., missing 4-byte operand for an inline branch or token) causes `_unpack` to throw a `MethodBodyFormatError` due to buffer exhaustion.
* **Invalid Opcodes**: Unrecognized single-byte or prefix (two-byte) opcodes that fail lookup in `OpCodes` trigger parsing errors during instruction decoding.

### 3. Exception Handler Section Failures
* **Malformed Sections**: When processing the MoreSects flag, fat or tiny exception handler tables that specify invalid clause counts or overlap with instruction streams trigger structural validation errors.
* **Unaligned or Truncated Clauses**: Exception handler blocks that end prematurely before reading all required try/handler offsets and lengths raise `MethodBodyFormatError`.

Sources: `dncil/cil/body/reader.py:48-61`()

---

# Page: CLR Metadata Abstractions

# CLR Metadata Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/clr/__init__.py](dncil/clr/__init__.py)

</details>



The `dncil/clr` package provides the foundational metadata abstractions required to interpret CIL instruction operands [dncil/clr/__init__.py:1-1](). In Common Intermediate Language (CIL) execution, instructions frequently reference external metadata tokens (such as types, methods, fields, and user strings) or frame-local constructs (such as method arguments and local variables). This module bridges raw binary operands and structured Python representations.

For detailed information, refer to the child pages:
- [Metadata Tokens](#3.1) — Token bit layout, table identifiers, and specialized token wrappers.
- [Arguments and Locals](#3.2) — Value objects representing method parameters and stack locals, including equality and hashing semantics.

---

## Overview of CLR Operands

When parsing instruction streams, the disassembly core encounters operands that point outside the immediate instruction stream into the .NET PE metadata tables or the method's local variable signature. The `dncil/clr` abstractions categorize these operands to ensure type safety and straightforward manipulation during analysis.

```mermaid
graph TD
    sub:Instruction["Instruction Operand"] --> tok["Metadata Token"]
    sub:Instruction --> arg["Argument"]
    sub:Instruction --> loc["Local Variable"]

    tok --> |"References"| md["Metadata Tables / #US Heap"]
    arg --> |"References"| param["Method Parameters"]
    loc --> |"References"| lvars["Local Variable Signature"]

    style sub:Instruction fill:none,stroke:#000,stroke-width:2px
    style tok fill:none,stroke:#000,stroke-width:2px
    style arg fill:none,stroke:#000,stroke-width:2px
    style loc fill:none,stroke:#000,stroke-width:2px
    style md fill:none,stroke:#000,stroke-width:2px
    style param fill:none,stroke:#000,stroke-width:2px
    style lvars fill:none,stroke:#000,stroke-width:2px
```
*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Metadata Tokens

Metadata tokens in .NET are 4-byte integers where the upper byte designates the metadata table (e.g., `TypeDef`, `MethodDef`, `MemberRef`) and the lower three bytes represent the Row Index (RID). The `dncil` library models these tokens to enable clean identification and manipulation without requiring full metadata parsing engines out of the box, while remaining compatible with external resolvers like `dnfile`.

For details, see [Metadata Tokens](#3.1).

*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Arguments and Locals

Instructions like `ldarg`, `stloc`, and their optimized variants reference method arguments and local variables by index. The `dncil/clr` package defines dedicated value objects to encapsulate these entities, providing robust equality, hashing semantics, and clear differentiation between stack-allocated local variables and method parameters.

For details, see [Arguments and Locals](#3.2).

*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Code Entity Mapping

The following diagram maps the high-level concepts of CLR metadata and stack storage to their corresponding conceptual design spaces within the `dncil/clr` package.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Token["Metadata Token"]
        NL_String["User String"]
        NL_Arg["Method Argument"]
        NL_Local["Local Variable"]
    end

    subgraph "CodeEntitySpace"
        CE_Init["dncil/clr/__init__.py"]
        CE_Invalid["InvalidToken"]
        CE_String["StringToken"]
        CE_ArgObj["Argument"]
        CE_LocalObj["Local"]
    end

    NL_Token --> CE_Init
    NL_String --> CE_String
    NL_Arg --> CE_ArgObj
    NL_Local --> CE_LocalObj

    style NL_Token fill:none,stroke:#000,stroke-width:2px
    style NL_String fill:none,stroke:#000,stroke-width:2px
    style NL_Arg fill:none,stroke:#000,stroke-width:2px
    style NL_Local fill:none,stroke:#000,stroke-width:2px
    style CE_Init fill:none,stroke:#000,stroke-width:2px
    style CE_Invalid fill:none,stroke:#000,stroke-width:2px
    style CE_String fill:none,stroke:#000,stroke-width:2px
    style CE_ArgObj fill:none,stroke:#000,stroke-width:2px
    style CE_LocalObj fill:none,stroke:#000,stroke-width:2px
```
*Sources: [dncil/clr/__init__.py:1-1]()*

---

# Page: Metadata Tokens

# Metadata Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/clr/token.py](dncil/clr/token.py)
- [tests/test_token.py](tests/test_token.py)

</details>



## Purpose and Scope

This section details the implementation of Common Language Runtime (CLR) metadata tokens within `dncil`. Metadata tokens are 32-bit values encoded in .NET assemblies that uniquely identify metadata tables and rows (or heaps, such as the User String heap). The `dncil/clr/token.py` module provides the core `Token` value object along with specialized subclasses (`InvalidToken` and `StringToken`) used during instruction operand decoding and metadata reference resolution.

Sources: `dncil/clr/token.py:1-66`

---

## Token Bit Layout and Constants

A .NET metadata token is a 32-bit unsigned integer where the upper 8 bits specify the metadata table index (or heap type), and the lower 24 bits specify the Row Identifier (RID) within that table. 

The `Token` class defines critical bit manipulation constants and properties to extract these components [dncil/clr/token.py:12-46]():

- `RID_MASK`: Defined as `0x00FFFFFF`, used to isolate the lower 24 bits [dncil/clr/token.py:15]().
- `RID_MAX`: Set equal to `RID_MASK` [dncil/clr/token.py:16]().
- `TABLE_SHIFT`: Defined as `24`, representing the bit shift offset required to isolate the upper 8 table-identifier bits [dncil/clr/token.py:17]().

```mermaid
graph LR
    TokenVal["Token Integer (32-bit)"] --> TableBits["Upper 8 Bits: Table Index (TABLE_SHIFT = 24)"]
    TokenVal --> RidBits["Lower 24 Bits: Row ID (RID_MASK = 0x00FFFFFF)"]
    
    subclass TableBits nodeStyle
    subclass RidBits nodeStyle
```
Sources: `dncil/clr/token.py:12-31`

### Token Properties and Methods

The `Token` class wraps the raw integer value and provides properties and comparison magic methods [dncil/clr/token.py:12-46]():

- `Token.rid`: Returns the 24-bit row index via `self.value & Token.RID_MASK` [dncil/clr/token.py:23-26]().
- `Token.table`: Returns the table index via `self.value >> Token.TABLE_SHIFT` [dncil/clr/token.py:27-30]().
- `__eq__` and `__hash__`: Allow tokens to be compared and used in collections based on their underlying integer values [dncil/clr/token.py:41-45]().

```mermaid
graph TD
    TokenInstance["Token(0x06000001)"] --> GetRid["rid Property (dncil/clr/token.py:23-26)"]
    TokenInstance --> GetTable["table Property (dncil/clr/token.py:27-30)"]
    GetRid --> ExtRid["Returns 0x1"]
    GetTable --> ExtTableIcon["Returns 0x6"]
```
Sources: `dncil/clr/token.py:12-46`, `tests/test_token.py:12-18`

---

## Token Subclasses: InvalidToken and StringToken

To distinguish special token categories or malformed values during disassembly, `dncil` implements specialized subclasses inheriting from `Token` [dncil/clr/token.py:48-65]():

- `InvalidToken`: Represents an unrecognized or malformed metadata token. It overrides `__str__` to output `invalid token(0xXXXXXXXX)` [dncil/clr/token.py:48-57]().
- `StringToken`: Represents a token pointing directly into the User String (`#US`) metadata heap. It overrides `__str__` to format as `string token(0xXXXXXXXX)` [dncil/clr/token.py:58-65]().

```mermaid
graph TD
    NaturalConcept["Metadata Token Concepts"] --> BaseToken["Token (dncil/clr/token.py:12)"]
    NaturalConcept --> InvalidConcept["Malformed Token"]
    NaturalConcept --> StringConcept["User String Heap Reference"]
    
    BaseToken --> TokenImpl["Token Class"]
    InvalidConcept --> InvalidTokenImpl["InvalidToken (dncil/clr/token.py:48)"]
    StringConcept --> StringTokenImpl["StringToken (dncil/clr/token.py:58)"]
    
    InvalidTokenImpl -.->|inherits| TokenImpl
    StringTokenImpl -.->|inherits| TokenImpl
```
Sources: `dncil/clr/token.py:48-66`

---

# Page: Arguments and Locals

# Arguments and Locals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/clr/argument.py](dncil/clr/argument.py)
- [dncil/clr/local.py](dncil/clr/local.py)

</details>



## Purpose and Scope
This section covers the `Argument` and `Local` value objects implemented in the `dncil` library. These classes represent managed method parameters (arguments) and local variables when CIL instructions (such as `ldarg`, `ldloc`, `starg`, `stloc`) reference variable slots by index. We examine their internal data structures, custom magic methods for string formatting, type conversion, value-based equality, hashing semantics, and how operand decoding utilizes them.

Sources:
- `dncil/clr/argument.py:1-32`
- `dncil/clr/local.py:1-32`

---

## Argument Value Object
The `Argument` class (`dncil/clr/argument.py`) encapsulates a reference to a method parameter by its numerical index. 

Managed methods receive parameters starting at index `0` for instance methods (`this` pointer) or static methods, incrementing sequentially. The `Argument` class stores this index and provides helper dunder methods for representation and comparisons:

- `__init__(self, index: int)`: Initializes the argument with a zero-based integer index `[dncil/clr/argument.py:15-16]()`.
- `__str__(self)` and `__repr__(self)`: Return a formatted string representation structured as `"argument(0x%04X)"` using hexadecimal formatting for the index `[dncil/clr/argument.py:18-22]()`.
- `__int__(self)`: Casts the `Argument` object back to its integer index `[dncil/clr/argument.py:24-25]()`.

Sources:
- `dncil/clr/argument.py:12-26`

---

## Local Value Object
The `Local` class (`dncil/clr/local.py`) encapsulates a reference to a method local variable by its numerical index. 

Local variables are declared in the method body's local variable signature blob and allocated on the evaluation stack frame. The `Local` class mirrors the structure of `Argument` but identifies local variable slots:

- `__init__(self, index: int)`: Initializes the local variable with a zero-based integer index `[dncil/clr/local.py:15-16]()`.
- `__str__(self)` and `__repr__(self)`: Return a formatted string representation structured as `"local(0x%04X)"` using hexadecimal formatting for the index `[dncil/clr/local.py:18-22]()`.
- `__int__(self)`: Casts the `Local` object back to its integer index `[dncil/clr/local.py:24-25]()`.

Sources:
- `dncil/clr/local.py:12-26`

---

## Equality and Hashing Semantics
Both `Argument` and `Local` implement strict value-based equality and hashing semantics. Two instances are considered equal if and only if they are instances of the same class and contain identical numerical indices.

- **Equality (`__eq__`)**:
  - `Argument` checks `isinstance(other, Argument) and self.index == other.index` `[dncil/clr/argument.py:27-28]()`.
  - `Local` checks `isinstance(other, Local) and self.index == other.index` `[dncil/clr/local.py:27-28]()`.
- **Hashing (`__hash__`)**:
  - Both delegate hashing directly to their underlying index integer via `hash(self.index)` `[dncil/clr/argument.py:30-31](), [dncil/clr/local.py:30-31]()`.

This structural equality ensures that `Argument` and `Local` instances can be safely used as dictionary keys or stored within sets during analysis passes (e.g., def-use chains or liveness analysis).

Sources:
- `dncil/clr/argument.py:27-32`
- `dncil/clr/local.py:27-32`

---

## Operand Resolution and Selection
When the CIL instruction reader decodes instruction operands (such as inline variable indices from opcodes like `ldloc.s` or `ldarg`), it translates raw bytecode integer indices into high-level domain objects (`Argument` or `Local`). 

The distinction depends entirely on the instruction's operand type and opcode family (e.g., loading/storing local variables versus method arguments). 

### Architecture Mapping Diagram
The following diagram bridges the natural language concepts of argument and local operands to their concrete Python code representations in `dncil`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Arg[""Method Argument Operand""]
        NL_Local[""Local Variable Operand""]
    end

    subgraph "CodeEntitySpace"
        ArgClass[""Argument(dncil/clr/argument.py)""]
        LocalClass[""Local(dncil/clr/local.py)""]
        
        MethodReader[""CilMethodBodyReaderBytes (Operand Decoding)""]
    end

    NL_Arg -->|"Decoded by"| MethodReader
    NL_Local -->|"Decoded by"| MethodReader
    
    MethodReader -->|"Instantiates"| ArgClass
    MethodReader -->|"Instantiates"| LocalClass
```

Sources:
- `dncil/clr/argument.py:12-32`
- `dncil/clr/local.py:12-32`

---

# Page: Development and Infrastructure

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.cfg](setup.cfg)

</details>



This page provides an overview of the development, testing, continuous integration, code quality enforcement, packaging, and release infrastructure for the `dncil` library. For in-depth technical breakdowns of individual tooling components, refer to the child sections below.

```mermaid
graph TD
    A["DevelopmentAndInfrastructure"] --> B["Testing (#4.1)"]
    A --> C["CIPipelinesAndCodeStyle (#4.2)"]
    A --> D["PackagingAndRelease (#4.3)"]
    C --> E["StyleConfig [setup.cfg:1-3]"]
```
Sources: `setup.cfg:1-3`

---

## 4.1 Testing

The testing infrastructure validates CIL instruction decoding, method body parsing, exception handler extraction, and token resolution against known-good .NET binary fixtures. 

For details, see [Testing](#4.1).

Sources: `setup.cfg:1-3`

---

## 4.2 CI Pipelines and Code Style

Continuous integration ensures that code contributions adhere to strict formatting, typing, and correctness standards across multiple Python versions. Code style enforcement leverages linters and type checkers, with formatting parameters such as maximum line length explicitly defined in `[pycodestyle]` blocks [setup.cfg:1-3].

For details, see [CI Pipelines and Code Style](#4.2).

Sources: `setup.cfg:1-3`

---

## 4.3 Packaging and Release

Packaging and distribution tooling handles build artifact generation, version extraction from source metadata, and secure publishing to PyPI via `twine`.

For details, see [Packaging and Release](#4.3).

Sources: `setup.cfg:1-3`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_method_body.py](tests/test_method_body.py)
- [tests/test_token.py](tests/test_token.py)

</details>



## Purpose and Scope
This section details the testing infrastructure of the `dncil` library. It covers the layout of the `pytest` test suite, the usage of static byte fixtures representing tiny and fat .NET method bodies, and the assertions used to validate parsed CIL structures, flags, instructions, and metadata tokens.

---

## Test Suite Layout and Organization
The test suite resides in the `tests/` directory and utilizes `pytest` as the test runner. It contains modules dedicated to testing method body parsing, token manipulation, and sample binary location resolution.

- `tests/test_method_body.py`: Contains comprehensive tests for parsing tiny and fat CIL method headers, instruction streams, exception handler sections, and malformed inputs [tests/test_method_body.py:1-177]().
- `tests/test_token.py`: Validates metadata token bit-packing, table identification, and RID extraction [tests/test_token.py:1-17]().
- `tests/fixtures.py`: Provides helper utilities like `get_data_path_by_name()` to locate integration test files such as sample PE binaries under `tests/data/` [tests/fixtures.py:9-19]().

```mermaid
graph TD
    TestRunner["pytest Execution Engine"] --> TestMethodBody["tests/test_method_body.py"]
    TestRunner --> TestToken["tests/test_token.py"]
    TestRunner --> TestFixtures["tests/fixtures.py"]
    TestFixtures --> DataPath["tests/data/hello-world/hello-world.exe"]
    TestMethodBody --> CilMethodBody["dncil.cil.body.CilMethodBody"]
    TestToken --> Token["dncil.clr.token.Token"]

    subgraph "Code Entity Space"
        TestMethodBody
        TestToken
        TestFixtures
        CilMethodBody
        Token
    end
```
*Sources: [tests/test_method_body.py:1-177](), [tests/fixtures.py:9-19](), [tests/test_token.py:1-17]()*

---

## Method Body Fixtures (Tiny vs Fat)
`tests/test_method_body.py` defines raw hexadecimal byte strings representing compiled CIL methods [tests/test_method_body.py:56-74](). These serve as deterministic test fixtures without requiring external PE files for unit tests.

### Tiny Method Body Fixture
The tiny method body represents a simple constructor (`.ctor`) with a header size of 1 byte and 7 bytes of code [tests/test_method_body.py:60-73]().
- Defined via `binascii.unhexlify("1E02280C00000A2A")` [tests/test_method_body.py:73]().
- Tested in `test_read_tiny_header()` and `test_read_tiny_header_instructions()` [tests/test_method_body.py:90-137]().

### Fat Method Body Fixture
The fat method body represents a complex `Main` method featuring exception handlers (`.try`, `catch`, `finally`), a 12-byte header, and 37 bytes of code [tests/test_method_body.py:19-58]().
- Defined via `binascii.unhexlify(...)` [tests/test_method_body.py:56-58]().
- Tested in `test_read_fat_header()` and `test_read_fat_header_instructions()` [tests/test_method_body.py:139-177]().

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        TinyConcept["Tiny Method Body Format"]
        FatConcept["Fat Method Body with Handlers"]
    end
    subgraph "Code Entity Space"
        TinyBytes["method_body_tiny tests/test_method_body.py:73"]
        FatBytes["method_body_fat tests/test_method_body.py:56"]
        TinyTest["test_read_tiny_header() tests/test_method_body.py:90"]
        FatTest["test_read_fat_header() tests/test_method_body.py:139"]
    end
    TinyConcept --> TinyBytes
    TinyBytes --> TinyTest
    FatConcept --> FatBytes
    FatBytes --> FatTest
```
*Sources: [tests/test_method_body.py:19-74](), [tests/test_method_body.py:90-177]()*

---

## Assertions on Parsed Structures
The test suite exercises data flow from raw byte arrays through `CilMethodBodyReaderBytes` into `CilMethodBody` and `Token` instances, applying strict assertions [tests/test_method_body.py:76-177]().

```mermaid
graph TD
    RawBytes["Raw Byte Fixture tests/test_method_body.py:56"] --> Reader["CilMethodBodyReaderBytes tests/test_method_body.py:17"]
    Reader --> MethodBody["CilMethodBody instance tests/test_method_body.py:13"]
    MethodBody --> AssertHeader["Header & Flags Assertions tests/test_method_body.py:94-101"]
    MethodBody --> AssertInsn["Instruction Stream Assertions tests/test_method_body.py:118-130"]
    MethodBody --> AssertSize["Size & Byte Reconstruction tests/test_method_body.py:104-111"]

    subgraph "Code Entity Space"
        Reader
        MethodBody
        AssertHeader
        AssertInsn
        AssertSize
    end
```
*Sources: [tests/test_method_body.py:13-17](), [tests/test_method_body.py:90-137]() *

### Key Assertion Categories
1. **Header Format Validation**:
   - Ensures invalid or empty byte buffers correctly raise `MethodBodyFormatError` via `test_invalid_header_format()` and `test_empty_method_body()` [tests/test_method_body.py:76-88]().
   - Validates header flag parsing (`CorILMethod` enums), `max_stack`, `code_size`, and `local_var_sig_tok` [tests/test_method_body.py:90-112](), [tests/test_method_body.py:139-157]().

2. **Instruction Decoding**:
   - Asserts instruction count, offsets, opcodes (`OpCodeValue`), mnemonics, and operand types [tests/test_method_body.py:114-137](), [tests/test_method_body.py:159-177]().
   - Validates metadata tokens extracted as operands, checking table and RID attributes (e.g., `Token` validation in `test_token_fields()`) [tests/test_token.py:12-17]().

3. **Round-Trip Byte Reconstruction**:
   - Verifies that `body.get_bytes()` matches the original fixture input bytes [tests/test_method_body.py:108](), [tests/test_method_body.py:153]().
   - Confirms that component-wise reconstruction (`get_header_bytes() + get_instruction_bytes() + get_exception_handler_bytes()`) equates to the total method body length [tests/test_method_body.py:110](), [tests/test_method_body.py:155]().

Sources: [tests/test_method_body.py:76-177](), [tests/test_token.py:12-17]()

---

# Page: CI Pipelines and Code Style

# CI Pipelines and Code Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)

</details>



## Purpose and Scope

This page documents the continuous integration (CI) infrastructure, code style enforcement gates, matrix testing strategies, and automated dependency management configurations for `dncil`. The CI pipeline is implemented via GitHub Actions and ensures that all contributions adhere to strict formatting standards, type annotations, and pass cross-platform unit tests across multiple Python versions.

Sources: [.github/workflows/tests.yml:1-10]()

---

## CI Pipeline Architecture

The CI pipeline is triggered automatically on pushes and pull requests targeting the `main` branch [.github/workflows/tests.yml:3-7](). It is partitioned into two sequential jobs defined in `.github/workflows/tests.yml`: `code_style` and `tests` [.github/workflows/tests.yml:9-59](). The `tests` job explicitly declares a dependency on the successful completion of the `code_style` job (`needs: code_style`), ensuring that improperly formatted or statically unsound code never reaches the test execution phase [.github/workflows/tests.yml:29-32]().

```mermaid
graph TD
    Trigger["GitHubActionsTrigger"] --> CS["code_style Job"]
    CS -->|LintPassed| T["tests Job Matrix"]
    
    subgraph code_style
        CS1["CheckoutCode"] --> CS2["SetupPython310"]
        CS2 --> CS3["InstallPipDev"]
        CS3 --> CS4["RunIsort"]
        CS4 --> CS5["RunBlack"]
        CS5 --> CS6["RunMypy"]
    end

    subgraph tests
        T1["CheckoutSubmodules"] --> T2["SetupMatrixPython"]
        T2 --> T3["InstallPipDev"]
        T3 --> T4["RunPytest"]
    end
```

Sources: [.github/workflows/tests.yml:1-59]()

---

## Code Style and Static Analysis Gates

Before any tests are executed, the `code_style` job runs on `ubuntu-latest` using Python `3.10` to enforce formatting and type correctness [.github/workflows/tests.yml:11-19](). It installs the package in editable mode with development extras (`pip install -e .[dev]`) [.github/workflows/tests.yml:20-21]() and executes three distinct verification tools:

1. **Import Sorting (`isort`)**: Verifies import block formatting using the Black profile, length-based sorting, a line width of 120 characters, and check-only mode [.github/workflows/tests.yml:22-23]():
   ```bash
   isort --profile black --length-sort --line-width 120 -c .
   ```
2. **Code Formatting (`black`)**: Ensures all source files adhere to Black's opinionated formatting rules with a line length of 120, running in check mode [.github/workflows/tests.yml:24-25]():
   ```bash
   black -l 120 --check .
   ```
3. **Type Checking (`mypy`)**: Performs static type analysis on `dncil/`, `scripts/`, and `tests/` using the configuration specified in `.github/mypy/mypy.ini` [.github/workflows/tests.yml:26-27]():
   ```bash
   mypy --config-file .github/mypy/mypy.ini dncil/ scripts/ tests/
   ```

The `mypy` configuration file relaxes strict import checking specifically for external dependencies lacking type stubs, such as `dnfile` [.github/mypy/mypy.ini:1-4]():
```ini
[mypy]

[mypy-dnfile.*]
ignore_missing_imports = True
```

```mermaid
graph TD
    CodeStyleJob["code_style"] --> Isort["isort --profile black"]
    CodeStyleJob --> Black["black -l 120 --check"]
    CodeStyleJob --> Mypy["mypy --config-file .github/mypy/mypy.ini"]
    Mypy --> MypyIni[".github/mypy/mypy.ini"]
```

Sources: [.github/workflows/tests.yml:11-28](), [.github/mypy/mypy.ini:1-4]()

---

## Matrix Testing Strategy

Once the `code_style` gate passes, the `tests` job fans out across a matrix of operating systems and Python versions [.github/workflows/tests.yml:29-37](). 

The matrix strategy is configured with `fail-fast: false` [.github/workflows/tests.yml:34]() to ensure that a failure on one platform or Python version does not cancel test runs on other configurations. The matrix covers:
- **Operating Systems**: `ubuntu-latest`, `windows-latest`, `macos-latest` [.github/workflows/tests.yml:36]()
- **Python Versions**: Python `3.10` and `3.14` across all operating systems, with extended coverage for Python `3.11`, `3.12`, and `3.13` on `ubuntu-latest` [.github/workflows/tests.yml:38-46]()

The test job steps check out the repository with git submodules enabled, set up the targeted Python version, install the development environment, and invoke `pytest` [.github/workflows/tests.yml:48-59]():
```bash
pytest -v tests/
```

Sources: [.github/workflows/tests.yml:29-59]()

---

## Automated Dependency Management with Dependabot

Dependency maintenance is automated via Dependabot configured in `.github/dependabot.yml` [.github/dependabot.yml:1-6](). Dependabot is configured to check for updates to `pip` packages on a weekly schedule from the repository root [.github/dependabot.yml:3-6]():
```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
```

Sources: [.github/dependabot.yml:1-6]()

---

# Page: Packaging and Release

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [dncil/cil/opcode.py](dncil/cil/opcode.py)
- [dncil/version.py](dncil/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page details the packaging configuration, version extraction mechanics, and automated distribution infrastructure for `dncil`. It covers the metadata defined in `setup.py`, how package versions are shared between the codebase and setup scripts, and the GitHub Actions workflow used to publish releases to the Python Package Index (PyPI) via `twine`.

---

## 1. Package Metadata and `setup.py` Configuration

The `dncil` package uses `setuptools` for distribution and dependency management. The configuration resides in `setup.py`, which specifies project metadata, minimum Python requirements, and optional development dependencies (`[setup.py:11-66]`).

Key components of `setup.py`:
- **Core Metadata**: Defines the package name (`dncil`), description, authors, repository URL, and license classifiers (`[setup.py:28-36]`, `[setup.py:56-64]`).
- **Long Description**: Reads `README.md` dynamically to populate PyPI documentation description with markdown support (`[setup.py:22-25]`, `[setup.py:32-33]`).
- **Python Version Gate**: Enforces Python `3.10` or newer via `python_requires` (`[setup.py:65]`).
- **Development Extras**: Defines a `dev` extra bundle containing testing frameworks (`pytest`), linters (`pycodestyle`, `black`, `isort`), type checkers (`mypy`), and utilities (`dnfile`, `hexdump`) (`[setup.py:40-53]`).

```mermaid
graph TD
    sub5["setup.py"]
    sub3["dncil/version.py"]
    sub1["README.md"]
    
    SetupConfig["setuptools.setup()"] --> Name["name='dncil'"]
    SetupConfig --> Version["version=__version__"]
    SetupConfig --> Req["python_requires='>=3.10'"]
    SetupConfig --> Extras["extras_require={'dev': ...}"]
    
    sub3 -->|"exec(f.read())"| Version
    sub1 -->|"read()"| LongDesc["long_description"]
    LongDesc --> SetupConfig
```
*Diagram 1: Setup Metadata Architecture and Code Entity Mapping*

Sources: `setup.py`, `dncil/version.py`

---

## 2. Dynamic Version Extraction

To avoid maintaining version strings in multiple locations, `setup.py` extracts the version directly from `dncil/version.py` at runtime. 

The version string is stored as a single variable in `dncil/version.py` (`[dncil/version.py:1-1]()`):
```python
__version__ = "1.0.2"
```

During packaging execution, `setup.py` opens `dncil/version.py` and executes its content locally within the script's namespace using `exec()` to populate the `__version__` variable before passing it to `setuptools.setup()` (`[setup.py:18-19]`, `[setup.py:30]()`).

```mermaid
graph LR
    VersionFile["dncil/version.py"] -->|"open() & exec()"| SetupPy["setup.py"]
    SetupPy -->|"__version__"| Setuptools["setuptools.setup()"]
    Setuptools -->|"sdist/bdist_wheel"| Artifacts["dist/*"]
```
*Diagram 2: Version Extraction Data Flow*

Sources: `setup.py`, `dncil/version.py`

---

## 3. Publish-to-PyPI Workflow

Automated publishing is handled by GitHub Actions via the workflow defined in `.github/workflows/publish.yml` (`[.github/workflows/publish.yml:4-29]()`). 

### Workflow Trigger
The workflow runs automatically whenever a new GitHub release is published (`[.github/workflows/publish.yml:6-8]()`).

### Pipeline Steps
1. **Checkout**: Checks out the repository source code at the tagged release commit (`[.github/workflows/publish.yml:14]()`).
2. **Environment Setup**: Provisions a Python runtime environment (`[.github/workflows/publish.yml:15-18]()`).
3. **Dependency Installation**: Upgrades `pip` and installs packaging dependencies: `setuptools`, `wheel`, and `twine` (`[.github/workflows/publish.yml:19-22]()`).
4. **Build and Upload**: 
   - Executes `python setup.py sdist bdist_wheel` to generate source and binary distribution archives under `dist/` (`[.github/workflows/publish.yml:28]()`).
   - Uploads the generated archives to PyPI using `twine upload --skip-existing dist/*`, authenticating via `TWINE_USERNAME` and `TWINE_PASSWORD` GitHub secrets (`[.github/workflows/publish.yml:25-29]()`).

Sources: `.github/workflows/publish.yml`, `setup.py`

---

# Page: Glossary

# 5. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dncil/cil/enums.py](dncil/cil/enums.py)
- [dncil/cil/opcode.py](dncil/cil/opcode.py)
- [dncil/clr/token.py](dncil/clr/token.py)
- [setup.py](setup.py)

</details>



This page provides definitions and technical context for Common Intermediate Language (CIL), Common Language Runtime (CLR), and `dncil`-specific terminology, alongside direct code pointers to their implementations within the codebase.

---

## 5.1 Overview and Architecture Domain

To bridge high-level .NET architecture concepts with the `dncil` Python codebase, the following diagram maps conceptual domain terms to concrete code entities and classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PE["Portable Executable"]
        DNFile["dnfile Library"]
        CLR["Common Language Runtime"]
        CIL["Common Intermediate Language"]
    end

    subgraph "Code Entity Space"
        SetupPy["setup.py"]
        TokenClass["dncil/clr/token.py:Token"]
        OpCodeClass["dncil/cil/opcode.py:OpCode"]
        InstructionClass["dncil/cil/instruction.py:Instruction"]
        BodyClass["dncil/cil/body/__init__.py:CilMethodBody"]
    end

    PE -->|Parsed by| DNFile
    DNFile -->|Provides offsets for| BodyClass
    CIL -->|Disassembled into| InstructionClass
    InstructionClass -->|Contains| OpCodeClass
    InstructionClass -->|References| TokenClass
```
*Sources: [`README.md:9-35`](), [`setup.py:40-52`](), [`dncil/clr/token.py:12-46`](), [`dncil/cil/opcode.py:17-37`]()*

---

## 5.2 Term Definitions and Code Pointers

### Argument
* **Definition**: A value object representing a parameter passed to a managed method (e.g., `arg.0`, `arg.1`). Instructions reference arguments by index or short-form offsets.
* **Code Pointer**: [`dncil/clr/token.py`](()) (Managed parameters are decoded during operand resolution).

### CIL (Common Intermediate Language)
* **Definition**: The CPU-agnostic instruction set defined by the CLI specification. Managed source code compiles into CIL instructions, which are executed by the CLR.
* **Code Pointer**: [`README.md:9-10`](), [`dncil/cil/opcode.py:50-2125`]().

### CLR (Common Language Runtime)
* **Definition**: The execution engine for .NET applications that provides services such as memory management, exception handling, and JIT compilation of CIL to native machine code.
* **Code Pointer**: [`README.md:35-35`]().

### Exception Handler Clause
* **Definition**: A structured exception handling block (Try, Catch, Filter, Fault, Finally) associated with a method body, detailing offsets and lengths for protected blocks and handlers.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Flow Control
* **Definition**: An enumeration classifying how an instruction affects control flow execution (e.g., `Branch`, `Cond_Branch`, `Call`, `Next`, `Return`, `Throw`).
* **Code Pointer**: [`dncil/cil/enums.py:248-262`]().

### InitLocals
* **Definition**: A method header flag instructing the CLR whether to zero-initialize local variables upon method entry.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Local
* **Definition**: A value object representing a local variable allocated within the stack frame of a managed method.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Local Var Sig Token
* **Definition**: A metadata token pointing to the local variable signature blob in the metadata blob heap, describing the types of all local variables in a method.
* **Code Pointer**: [`dncil/clr/token.py:12-46`]().

### Macro Opcode
* **Definition**: High-level pseudo-opcodes (`OpCodeType.Macro`) that are expanded or shorthand representations of primitive opcodes (e.g., `ldloc.0`, `ldarg.s`).
* **Code Pointer**: [`dncil/cil/enums.py:264-276`](), [`dncil/cil/opcode.py:71-239`]().

### Metadata Token
* **Definition**: A 32-bit integer identifier consisting of a table index (upper 8 bits) and a row index (lower 24 bits) referencing a row in a .NET metadata table.
* **Code Pointer**: [`dncil/clr/token.py:12-46`]().

### Method Body
* **Definition**: The container structure for a managed method's header, CIL instruction stream, and optional exception handling sections.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### MethodBodyFormatError
* **Definition**: An exception raised when parsing malformed or truncated method headers, instructions, or exception handler tables.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Mnemonic
* **Definition**: The human-readable string representation of a CIL instruction operation (e.g., `nop`, `ldstr`, `call`).
* **Code Pointer**: [`dncil/cil/opcode.py:17-49`]().

### MoreSects
* **Definition**: A method header flag indicating the presence of additional trailing sections (such as exception handler tables) following the main instruction stream.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Opcode
* **Definition**: The binary operation code (1 or 2 bytes) defining a CIL instruction's behavior, stack operations, and operand type.
* **Code Pointer**: [`dncil/cil/opcode.py:17-49`]().

### Operand Type
* **Definition**: An enumeration specifying the format and size of an instruction's operand (e.g., `InlineNone`, `InlineBrTarget`, `InlineMethod`, `ShortInlineVar`).
* **Code Pointer**: [`dncil/cil/enums.py`](()).

### PE (Portable Executable)
* **Definition**: The file format for executables, object code, and DLLs used in Windows and .NET environments, containing headers, sections, and .NET metadata directories.
* **Code Pointer**: [`README.md:35-35`]().

### Prefix Opcode
* **Definition**: An opcode (`OpCodeType.Prefix`) that modifies the behavior of the immediately following instruction (e.g., `volatile.`, `unaligned.`).
* **Code Pointer**: [`dncil/cil/enums.py:264-276`]().

### RID (Row Identifier)
* **Definition**: The lower 24 bits of a metadata token that specifies the 1-based row index within a specific metadata table.
* **Code Pointer**: [`dncil/clr/token.py:15-25`]().

### RVA (Relative Virtual Address)
* **Definition**: The offset of a section or structure from the base address where the image is loaded into memory.

### Stack Behaviour
* **Definition**: An enumeration defining how an instruction pushes values onto or pops values off the evaluation stack (`StackBehaviour.Push0`, `StackBehaviour.Pop1`, etc.).
* **Code Pointer**: [`dncil/cil/opcode.py:27-36`]().

### Table Index
* **Definition**: The upper 8 bits of a metadata token indicating which metadata table (e.g., `TypeDef`, `MethodDef`, `MemberRef`) is being referenced.
* **Code Pointer**: [`dncil/clr/token.py:17-30`]().

### Tiny/Fat Format
* **Definition**: The two primary header formats for method bodies. Tiny format uses a 1-byte header for short methods without locals or extra sections; fat format uses a 12-byte header supporting larger code sizes, local variables, and exception handlers.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### User String Heap (#US)
* **Definition**: The metadata heap storing literal user strings referenced by `ldstr` instructions via string tokens.
* **Code Pointer**: [`dncil/clr/token.py:58-66`]().

---

## 5.3 Token and Instruction Parsing Relationships

```mermaid
graph TD
    subgraph "Token Domain"
        Token["Token (0x70000001)"]
        RID["rid property: lower 24 bits"]
        Table["table property: upper 8 bits"]
        StringTok["StringToken (#US Heap)"]
    end

    subgraph "Instruction Domain"
        Insn["Instruction"]
        Op["OpCode"]
        Operand["Operand Value"]
    end

    Token --> RID
    Token --> Table
    Token <|-- StringTok
    Insn --> Op
    Insn --> Operand
    Operand -->|Encodes| Token
```
*Sources: [`dncil/clr/token.py:12-66`](), [`dncil/cil/opcode.py:17-49`]()*