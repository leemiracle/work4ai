<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 5 Examples and CLI Tool · fetched 2026-11-16 -->

# Examples and CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/decomp-cli/main.c](examples/decomp-cli/main.c)
- [examples/simple/main.c](examples/simple/main.c)
- [examples/simple_capstone/main.c](examples/simple_capstone/main.c)

</details>



This section provides an overview of the practical applications of `libdecomp`, ranging from a full-featured command-line utility to minimal code integration examples. The library is designed to be embedded easily into existing tools, and these examples demonstrate the standard initialization and execution flow.

### High-Level Integration Flow

The following diagram illustrates how the example programs bridge the gap between raw binary data and the `libdecomp` API.

**System Integration Mapping**
```mermaid
graph TD
    subgraph "Native Space"
        BIN["Binary Data (uint8_t[])"]
        DIS["Disassembler (Capstone/Zydis)"]
    end

    subgraph "libdecomp Entity Space"
        DCP["DCProgram"]
        DCB["DCDisassemblerBackend"]
        DCF["DCFormatterContext"]
        QRY["Query Callback"]
    end

    BIN --> DIS
    DIS --> QRY
    QRY -- "provides instruction pointers" --> DCP
    DCB -- "vtable" --> DCP
    DCF -- "syntax config" --> DCP
    DCP -- "DC_ProgramDecompile" --> OUT["High-level Source Code"]
```
Sources: [examples/simple/main.c:13-59](), [examples/simple_capstone/main.c:13-51]()

---

### [5.1] decomp-cli: Command-Line Decompiler

The `decomp-cli` utility is a comprehensive tool that demonstrates the full capabilities of the library. It supports multiple architectures and output languages through a unified command-line interface.

**Key Features:**
*   **Architecture Detection**: Includes logic to identify PE and ELF signatures [examples/decomp-cli/main.c:95-103]().
*   **Dynamic Configuration**: Maps CLI flags to library settings such as optimization levels (`-O`) [examples/decomp-cli/main.c:33]() and address base (`-b`) [examples/decomp-cli/main.c:32]().
*   **Syntax Highlighting**: Implements a terminal-based highlighter using the FNV-1a hash algorithm to identify keywords and types for colored output [examples/decomp-cli/main.c:47-81]().
*   **Multi-Backend Support**: Primarily utilizes the Capstone backend to support `arm64`, `x86`, and `x64` architectures [examples/decomp-cli/main.c:127-141]().

For detailed documentation on flags, highlighting logic, and the internal configuration flow, see **[decomp-cli: Command-Line Decompiler](#5.1)**.

Sources: [examples/decomp-cli/main.c:22-34](), [examples/decomp-cli/main.c:171-235]()

---

### [5.2] Code Examples

The repository includes several minimal examples that show how to link `libdecomp` with different disassembler backends and formatters.

| Example | Backend | Formatter | Purpose |
| :--- | :--- | :--- | :--- |
| `simple` | Zydis | C | Demonstrates x86-64 decompilation using Zydis [examples/simple/main.c:46-49](). |
| `simple_capstone` | Capstone | C | Demonstrates x86-64 decompilation using Capstone [examples/simple_capstone/main.c:38-41](). |
| `memory_fmt` | Variable | Multiple | Shows how different formatters handle memory read/write patterns. |
| `expr_test` | Variable | Expr | Validates the compact `lang_expr` output format. |

**Standard Boilerplate Pattern**
The examples typically follow a three-step setup:
1.  **Instruction Query**: A callback function (`query`) is defined to allow the library to access the disassembler's output buffer [examples/simple/main.c:7-11]().
2.  **State Initialization**: Creating a `DCProgram` and attaching the chosen backend and formatter [examples/simple_capstone/main.c:35-42]().
3.  **Execution**: Calling `DC_ProgramDecompile` to generate the final string [examples/simple_capstone/main.c:53-55]().

For a walkthrough of each example and code snippets for minimal integration, see **[Code Examples](#5.2)**.

Sources: [examples/simple/main.c:43-55](), [examples/simple_capstone/main.c:35-47]()

---

### API Usage Mapping

The following diagram maps the logical steps of the example programs to the specific `libdecomp` API calls.

**Decompilation Execution Flow**
```mermaid
sequenceDiagram
    participant User as "main()"
    participant Lib as "libdecomp API"
    participant Qry as "query() callback"

    User->>Lib: DC_ProgramCreate()
    User->>Lib: DC_ProgramSetImage(program, query, ctx, count)
    User->>Lib: DC_ProgramSetBackend(program, &backend)
    User->>Lib: DC_ProgramSetFormatter(program, &formatter)
    User->>Lib: DC_ProgramDecompile(program, buf, size)
    
    activate Lib
    Lib->>Qry: Request instruction at index
    Qry-->>Lib: Return instruction pointer
    deactivate Lib
    
    Lib-->>User: Populated buffer (C/Zig/Py code)
```
Sources: [examples/simple/main.c:43-57](), [examples/simple_capstone/main.c:35-49]()

---

