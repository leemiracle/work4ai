<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 4 Static Analysis · fetched 2026-11-16 -->

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira_webstatic.py](middleware/qira_webstatic.py)
- [static2/loader.py](static2/loader.py)
- [static2/model.py](static2/model.py)
- [static2/static2.py](static2/static2.py)
- [static2/testing.py](static2/testing.py)
- [tests_auto/autogen.py](tests_auto/autogen.py)
- [web/client/compatibility/highlight.js](web/client/compatibility/highlight.js)
- [web/client/static/static.js](web/client/static/static.js)
- [web/qira_new.css](web/qira_new.css)

</details>



The static analysis system in QIRA provides binary code analysis capabilities that complement its dynamic analysis features. This page documents the architecture, data model, and key components of QIRA's static analysis subsystem, which enables code understanding without execution through function identification, basic block analysis, and address tagging.

For information about using static analysis results in the QIRA UI, see [User Interface](#3) and [Memory and Register Views](#3.3). For information about IDA Pro integration, see [IDA Integration](#6).

## Static Analysis Architecture

The static analysis system consists of several key components that work together to analyze binary files:

```mermaid
flowchart TD
    subgraph "Static Analysis System"
    Binary["Binary File"] --> Static["Static Class"]
    Static --> Tags["Tags System"]
    Static --> Functions["Function Analysis"]
    Static --> Blocks["Basic Block Analysis"]
    Static --> Memory["Memory Model"]
    
    Loader["Loader Module"] --> Static
    Analyzer["Analyzer Module"] --> Static
    
    Tags --> WebInterface["Web Interface"]
    Functions --> WebInterface
    Blocks --> WebInterface
    end
    
    WebInterface --> CFG["Control Flow Graph"]
    WebInterface --> FunctionList["Function List"]
    WebInterface --> TagDisplay["Address Tags Display"]
    
    IDAPlugin["IDA Plugin"] <--> Static
```

The static analysis system processes binary files to identify functions, analyze basic blocks, and tag addresses with metadata. This information is stored in a tag database and made available to QIRA's web UI, which displays it as control flow graphs, function lists, and address-specific information.

Sources: [static2/static2.py:48-107](), [middleware/qira_webstatic.py:24-43]()

## Static Class

The core of the static analysis system is the `Static` class, which serves as the main interface for all static analysis operations. It manages tags, functions, blocks, and memory, and coordinates the loading and analysis of binary files.

```mermaid
classDiagram
    class Static {
        +tags
        +global_tags
        +base_memory
        +path
        +rnames
        +__init__(path, debug)
        +process()
        +set_name(address, name)
        +get_address_by_name(name)
        +get_tags(filt, addresses)
        +memory(address, ln)
        +add_memory_chunk(address, dat)
    }
    
    Static --> Tags : manages
    Static --> Function : contains
    Static --> Block : contains
    Static --> "Memory Chunks" : contains
    
    class Tags {
        +backing
        +static
        +address
        +__getitem__(tag)
        +__setitem__(tag, val)
        +todict()
    }
    
    class Function {
        +start
        +blocks
        +abi
        +nargs
        +add_block(block)
    }
    
    class Block {
        +addresses
        +start()
        +end()
        +add(address)
    }
```

The `Static` class creates and manages a comprehensive metadata repository for a binary, allowing various components to query and manipulate static analysis results.

Sources: [static2/static2.py:48-97](), [static2/model.py:469-502]()

## Tags System

The tags system is a flexible key-value store that associates metadata with memory addresses. It's the foundation of QIRA's static analysis, storing information like instruction bytes, names, comments, and cross-references.

### Common Tag Types

| Tag Name | Description | Example |
|----------|-------------|---------|
| `name` | Function or variable name | `"main"` |
| `comment` | User or generated comment | `"allocates memory"` |
| `instruction` | Disassembled instruction | `"mov eax, 0x1"` |
| `len` | Number of bytes in this item | `4` |
| `type` | Type of data at address | `"instruction"`, `"data"`, `"string"` |
| `arch` | Architecture of instruction | `"x86-64"` |
| `crefs` | Code cross-references | Set of addresses |
| `function` | Function object if address is a function start | Function object |

Tags can be queried by type and address, allowing efficient lookup of specific metadata.

```mermaid
flowchart LR
    subgraph "Tags System"
    Address["Memory Address"] --> Tags["Tags Object"]
    Tags --> Name["name: 'main'"]
    Tags --> Comment["comment: 'entry point'"]
    Tags --> Type["type: 'instruction'"]
    Tags --> Instruction["instruction: 'push rbp'"]
    Tags --> Length["len: 1"]
    Tags --> Refs["crefs: [0x401020, 0x401030]"]
    end
```

Sources: [static2/static2.py:16-29](), [static2/model.py:503-552](), [middleware/qira_webstatic.py:40-67]()

## Function and Block Analysis

QIRA's static analysis identifies functions and breaks them down into basic blocks to understand program structure and control flow.

### Function Analysis

Functions are identified through various heuristics, including:
- Symbol information from the binary
- Entry point analysis
- Control flow patterns
- Call instruction targets

Each identified function is stored as a `Function` object with:
- Start address
- Set of basic blocks
- Calling convention (ABI)
- Number of arguments

### Basic Block Analysis

A basic block is a sequence of instructions with:
- One entry point (the first instruction)
- One exit point (the last instruction)
- No branching except at the end

Basic blocks are connected by control flow edges, which can be:
- Unconditional jumps
- Conditional jumps
- Function calls
- Implicit fall-through to the next instruction

```mermaid
flowchart TD
    subgraph "Function Analysis"
    direction LR
    Binary["Binary File"] --> Analyzer["Analyzer"]
    Analyzer --> FunctionDetection["Function Detection"]
    FunctionDetection --> FunctionObjects["Function Objects"]
    FunctionObjects --> BlockAnalysis["Basic Block Analysis"]
    BlockAnalysis --> CFG["Control Flow Graph"]
    end
    
    subgraph "Basic Block Structure"
    direction TB
    Block1["Block: 0x400500"] --> |"unconditional"| Block2["Block: 0x400510"]
    Block1 --> |"conditional"| Block3["Block: 0x400530"]
    Block2 --> |"call"| Block4["Block: 0x400600"]
    Block2 --> |"implicit"| Block5["Block: 0x400520"]
    end
```

The resulting control flow information is used to visualize the program structure in the web UI and helps with understanding program logic.

Sources: [static2/model.py:469-502](), [static2/static2.py:236-266]()

## Instruction Analysis

QIRA's static analysis disassembles binary code into instructions, which are analyzed to determine:
- Instruction type (arithmetic, jump, call, etc.)
- Affected registers (read/write)
- Memory accesses
- Control flow destinations

QIRA uses Capstone as its disassembly engine, supporting multiple architectures:
- x86 and x86-64
- ARM and Thumb
- AArch64
- MIPS and MIPSEL
- PowerPC

Each instruction is stored with its address, bytes, disassembled text, and analysis results. This information is used for code navigation, cross-referencing, and visualization.

```mermaid
flowchart LR
    subgraph "Instruction Analysis"
    Memory["Binary Memory"] --> Disasm["Disassembler (Capstone)"]
    Disasm --> Instruction["Instruction Object"]
    Instruction --> Type["Instruction Type"]
    Instruction --> Registers["Register Access"]
    Instruction --> MemAccess["Memory Access"]
    Instruction --> Destinations["Control Flow Destinations"]
    end
```

Sources: [static2/model.py:16-457]()

## Memory Model

The static analysis system maintains a memory model that represents the binary's memory space. This model:
- Stores memory contents loaded from the binary
- Maps virtual addresses to byte values
- Supports reading arbitrary memory regions
- Associates metadata with memory addresses via tags

Memory chunks are loaded from the binary's segments and sections, preserving the original memory layout. This allows for accurate analysis of memory references and data structures.

```mermaid
flowchart LR
    subgraph "Memory Model"
    Binary["Binary File"] --> Segments["ELF Segments"]
    Segments --> MemoryChunks["Memory Chunks"]
    MemoryChunks --> AddressSpace["Address Space"]
    AddressSpace --> Reads["Memory Reads"]
    end
```

Sources: [static2/static2.py:202-234](), [static2/loader.py:1-97]()

## Web UI Integration

Static analysis results are visualized in QIRA's web UI, providing several views:

### Flat View
A linear view of instructions and data, suitable for browsing code sequentially.

### Function View
A graph view showing the function's basic blocks and control flow, suitable for understanding program logic.

### Tag Display
Shows tags associated with addresses, such as names, comments, and cross-references.

The web UI can also modify static analysis data, allowing users to:
- Add or edit names and comments
- Mark memory regions as code, data, or strings
- Create or modify functions

```mermaid
flowchart TD
    subgraph "Static Analysis UI Integration"
    Static["Static Analysis"] --> WebServer["Web Server"]
    WebServer --> WebSocket["WebSocket API"]
    WebSocket --> Views["UI Views"]
    Views --> FlatView["Flat View"]
    Views --> FunctionView["Function View"]
    Views --> TagView["Tag Display"]
    end
```

Sources: [middleware/qira_webstatic.py:100-214](), [web/client/static/static.js:1-142]()

## Static Analysis Testing

QIRA includes a testing framework for evaluating static analysis quality, particularly function detection accuracy:

1. The testing module compares statically detected functions against debug information (DWARF)
2. It supports testing across multiple architectures and binary types
3. It provides metrics on how many functions were correctly identified
4. It helps identify areas where static analysis can be improved

This testing framework ensures that QIRA's static analysis works reliably across different binaries and architectures.

Sources: [static2/testing.py:42-147]()

## Interaction with Other QIRA Components

The static analysis system interacts with other QIRA components:

### Interaction with Trace Database
- Static analysis provides context for dynamic trace data
- Function boundaries help organize trace events
- Basic blocks help visualize program flow during execution

### Interaction with Web UI
- Static analysis results are visualized in the web UI
- Users can navigate code using static analysis information
- Static and dynamic views are synchronized

### Interaction with IDA Plugin
- Static analysis data can be exported to IDA Pro
- IDA Pro analysis can be imported into QIRA
- Comments and names can be synchronized between the two tools

Sources: [middleware/qira_webstatic.py:24-95]()

## Limitations and Future Work

While QIRA's static analysis provides valuable insights, it has some limitations:

1. More advanced static analysis techniques (symbolic execution, taint analysis) are not currently implemented
2. Function signature recovery is limited
3. Type information recovery is minimal

Future work could include:
- More sophisticated function detection algorithms
- Better type recovery
- Enhanced integration with dynamic analysis
- Support for more binary formats

Sources: [static2/static2.py:1-16]()

---

