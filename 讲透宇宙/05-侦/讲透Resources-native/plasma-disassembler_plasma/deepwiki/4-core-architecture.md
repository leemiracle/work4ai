<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 4 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/analyzer.py](plasma/lib/analyzer.py)
- [plasma/lib/api.py](plasma/lib/api.py)
- [plasma/lib/disassembler.py](plasma/lib/disassembler.py)
- [plasma/lib/output.py](plasma/lib/output.py)
- [tests/analyzer/arrays.py](tests/analyzer/arrays.py)

</details>



This document describes PLASMA's internal architecture, focusing on the core system components and how they interact to provide disassembly and analysis capabilities. This covers the fundamental building blocks including the analysis engine, API layer, disassembler integration, and output systems.

For information about user interfaces and entry points, see [User Guide](#3). For architecture-specific implementations, see [Architecture Support](#5). For database and memory management details, see [Database and Memory Management](#4.3).

## System Overview

PLASMA follows a layered architecture with clear separation between analysis, API, disassembly, and output concerns. The system is built around a background analysis thread that communicates through message queues with the main API layer.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Core System Layer"
        GCTX["GlobalContext<br/>gctx"]
        API["Api<br/>plasma.lib.api.Api"]
        ANALYZER["Analyzer<br/>plasma.lib.analyzer.Analyzer"]
        DB["Database<br/>gctx.db"]
    end
    
    subgraph "Disassembly Layer"
        DIS["Disassembler<br/>plasma.lib.disassembler.Disassembler"]
        BINARY["Binary<br/>fileformat.binary"]
        MEM["Memory<br/>plasma.lib.memory.Memory"]
    end
    
    subgraph "Output Layer"
        OUTPUT["OutputAbs<br/>plasma.lib.output.OutputAbs"]
        ARCH_OUTPUT["Architecture Output<br/>arch.*.output"]
    end
    
    subgraph "Analysis Layer"
        ARCH_ANALYZER["Architecture Analyzer<br/>arch.*.analyzer"]
        CAPSTONE["Capstone Engine<br/>self.md"]
    end
    
    GCTX --> API
    GCTX --> ANALYZER
    GCTX --> DIS
    GCTX --> DB
    
    API --> ANALYZER
    ANALYZER --> DIS
    ANALYZER --> ARCH_ANALYZER
    
    DIS --> BINARY
    DIS --> MEM
    DIS --> CAPSTONE
    
    API --> OUTPUT
    OUTPUT --> ARCH_OUTPUT
    
    ARCH_ANALYZER --> CAPSTONE
```

**Sources:** [plasma/lib/analyzer.py:30-58](), [plasma/lib/api.py:34-44](), [plasma/lib/disassembler.py:34-130](), [plasma/lib/output.py:30-50]()

## Core Classes and Responsibilities

### Analyzer Thread

The `Analyzer` class is the heart of PLASMA's analysis engine, running as a background thread that processes analysis requests through a message queue.

```mermaid
graph LR
    subgraph "Analyzer Class Structure"
        ANALYZER_INIT["init()<br/>Queue setup"]
        ANALYZER_SET["set(gctx, arch_analyzer)<br/>Context binding"]
        ANALYZER_RUN["run()<br/>Message processing"]
        ANALYZER_FLOW["analyze_flow()<br/>Control flow analysis"]
    end
    
    subgraph "Message Queue System"
        MSG_QUEUE["self.msg<br/>Queue()"]
        PENDING["self.pending<br/>set()"]
        WAIT_QUEUE["queue_response<br/>Queue()"]
    end
    
    subgraph "Analysis Methods"
        FLOW_ANALYSIS["analyze_flow()"]
        IMM_ANALYSIS["analyze_imm()"]
        PROLOG_CHECK["has_prolog()"]
        CODE_CHECK["first_inst_are_code()"]
    end
    
    ANALYZER_RUN --> MSG_QUEUE
    MSG_QUEUE --> FLOW_ANALYSIS
    FLOW_ANALYSIS --> IMM_ANALYSIS
    FLOW_ANALYSIS --> PROLOG_CHECK
    FLOW_ANALYSIS --> CODE_CHECK
    
    PENDING --> FLOW_ANALYSIS
    WAIT_QUEUE --> ANALYZER_RUN
```

Key responsibilities:
- **Message Processing**: Handles analysis requests via `self.msg` queue [plasma/lib/analyzer.py:79-110]()
- **Flow Analysis**: Performs control flow analysis in `analyze_flow()` [plasma/lib/analyzer.py:486-571]()
- **Immediate Analysis**: Analyzes immediate values for addresses in `analyze_imm()` [plasma/lib/analyzer.py:282-344]()
- **Function Detection**: Detects function prologs and code patterns [plasma/lib/analyzer.py:240-270]()

**Sources:** [plasma/lib/analyzer.py:30-810]()

### API Layer

The `Api` class provides the main interface for interacting with PLASMA's analysis capabilities, abstracting the complexity of the underlying systems.

```mermaid
graph TB
    subgraph "Api Class Methods"
        API_INIT["__init__(gctx, analyzer)"]
        API_CONTROL["Analysis Control"]
        API_DATA["Data Definition"]
        API_SYMBOL["Symbol Management"]
        API_READ["Data Reading"]
    end
    
    subgraph "Analysis Control Methods"
        SET_CODE["set_code(ad)"]
        SET_FUNC["set_function(ad)"]
        UNDEFINE["undefine(ad)"]
    end
    
    subgraph "Data Definition Methods"
        SET_BYTE["set_byte(ad)"]
        SET_WORD["set_word(ad)"]
        SET_OFFSET["set_offset(ad, ty)"]
        SET_ARRAY["set_array(ad, nb_entries, entry_type)"]
        SET_ASCII["set_ascii(ad)"]
    end
    
    subgraph "Symbol Management Methods"
        ADD_SYM["add_symbol(ad, name)"]
        RM_SYM["rm_symbol(ad)"]
        GET_SYM["get_symbol(ad)"]
        GET_ADDR["get_addr_from_symbol(name)"]
    end
    
    API_CONTROL --> SET_CODE
    API_CONTROL --> SET_FUNC
    API_CONTROL --> UNDEFINE
    
    API_DATA --> SET_BYTE
    API_DATA --> SET_WORD
    API_DATA --> SET_OFFSET
    API_DATA --> SET_ARRAY
    API_DATA --> SET_ASCII
    
    API_SYMBOL --> ADD_SYM
    API_SYMBOL --> RM_SYM
    API_SYMBOL --> GET_SYM
    API_SYMBOL --> GET_ADDR
```

Key features:
- **Synchronous Interface**: Provides synchronous wrappers around asynchronous analysis [plasma/lib/api.py:136-152]()
- **Data Type Management**: Handles different data types (bytes, words, offsets, arrays) [plasma/lib/api.py:158-313]()
- **Symbol Management**: Manages symbol table operations [plasma/lib/api.py:470-514]()
- **Cross-Reference Tracking**: Maintains xref relationships [plasma/lib/api.py:579-613]()

**Sources:** [plasma/lib/api.py:34-792]()

### Disassembler Integration

The `Disassembler` class manages Capstone integration and provides the core disassembly functionality.

```mermaid
graph TB
    subgraph "Disassembler Components"
        DIS_INIT["__init__()<br/>Capstone setup"]
        DIS_BINARY["Binary Management"]
        DIS_CACHE["Instruction Cache"]
        DIS_GRAPH["Graph Generation"]
    end
    
    subgraph "Binary Management"
        LOAD_BINARY["instanciate_binary()"]
        LOAD_SYMBOLS["load_symbols()"]
        DETECT_ARCH["Architecture Detection"]
    end
    
    subgraph "Instruction Processing"
        LAZY_DISASM["lazy_disasm(ad)"]
        CAPSTONE_CACHE["self.capstone_inst"]
        CAPSTONE_ENGINE["self.md"]
    end
    
    subgraph "Graph Generation"
        GET_GRAPH["get_graph(entry)"]
        FLOW_GRAPH["Control Flow Graph"]
        BLOCK_ANALYSIS["Block Analysis"]
    end
    
    DIS_INIT --> LOAD_BINARY
    DIS_INIT --> DETECT_ARCH
    DIS_INIT --> CAPSTONE_ENGINE
    
    DIS_BINARY --> LOAD_SYMBOLS
    
    DIS_CACHE --> LAZY_DISASM
    DIS_CACHE --> CAPSTONE_CACHE
    
    DIS_GRAPH --> GET_GRAPH
    GET_GRAPH --> FLOW_GRAPH
    GET_GRAPH --> BLOCK_ANALYSIS
```

Key features:
- **Architecture Detection**: Automatically detects binary architecture [plasma/lib/disassembler.py:131-155]()
- **Lazy Disassembly**: Caches instructions with `lazy_disasm()` [plasma/lib/disassembler.py:661-692]()
- **Graph Generation**: Builds control flow graphs in `get_graph()` [plasma/lib/disassembler.py:710-850]()
- **Multi-Architecture Support**: Supports x86, ARM, and MIPS [plasma/lib/disassembler.py:38-82]()

**Sources:** [plasma/lib/disassembler.py:34-851]()

## Communication Patterns

### Message Queue System

PLASMA uses a message-based architecture for communication between the API layer and the analysis engine.

```mermaid
sequenceDiagram
    participant API as "Api"
    participant QUEUE as "analyzer.msg<br/>Queue"
    participant ANALYZER as "Analyzer Thread"
    participant WAIT as "queue_response<br/>Queue"
    
    API->>QUEUE: put((ad, entry_is_func, force, add_if_code, wait_queue))
    ANALYZER->>QUEUE: get() - blocking
    ANALYZER->>ANALYZER: analyze_flow(ad, ...)
    ANALYZER->>WAIT: put(1) - completion signal
    API->>WAIT: get() - blocking wait
    API-->>API: return to caller
```

Message format: `(ad, entry_is_func, force, add_if_code, queue_response)` [plasma/lib/analyzer.py:86-91]()

Special control messages:
- `"exit"`: Terminates analyzer thread [plasma/lib/analyzer.py:94-95]()
- `"pass_scan_mem"`: Triggers memory scanning pass [plasma/lib/analyzer.py:97-105]()

**Sources:** [plasma/lib/analyzer.py:79-110](), [plasma/lib/api.py:136-152]()

### Data Flow Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        BINARY_INPUT["Binary File"]
        SECTION_PARSE["Section Parsing"]
        SYMBOL_LOAD["Symbol Loading"]
    end
    
    subgraph "Analysis Pipeline"
        ENTRY_ANALYSIS["Entry Point Analysis"]
        FLOW_ANALYSIS["Control Flow Analysis"]
        FUNC_DETECTION["Function Detection"]
        DATA_ANALYSIS["Data Analysis"]
    end
    
    subgraph "Storage Layer"
        MEMORY["Memory Map"]
        DATABASE["Symbol Database"]
        XREFS["Cross References"]
        FUNCTIONS["Function Table"]
    end
    
    subgraph "Output Generation"
        AST_GEN["AST Generation"]
        OUTPUT_FORMAT["Output Formatting"]
        DISPLAY["Display/Export"]
    end
    
    BINARY_INPUT --> SECTION_PARSE
    SECTION_PARSE --> SYMBOL_LOAD
    
    SYMBOL_LOAD --> ENTRY_ANALYSIS
    ENTRY_ANALYSIS --> FLOW_ANALYSIS
    FLOW_ANALYSIS --> FUNC_DETECTION
    FLOW_ANALYSIS --> DATA_ANALYSIS
    
    FUNC_DETECTION --> MEMORY
    DATA_ANALYSIS --> DATABASE
    FLOW_ANALYSIS --> XREFS
    FUNC_DETECTION --> FUNCTIONS
    
    MEMORY --> AST_GEN
    DATABASE --> OUTPUT_FORMAT
    XREFS --> OUTPUT_FORMAT
    FUNCTIONS --> AST_GEN
    
    AST_GEN --> DISPLAY
    OUTPUT_FORMAT --> DISPLAY
```

**Sources:** [plasma/lib/analyzer.py:181-270](), [plasma/lib/disassembler.py:157-179](), [plasma/lib/output.py:30-50]()

## Threading Model

PLASMA employs a multi-threaded architecture with the main thread handling user interaction and a background thread performing analysis.

### Thread Roles and Synchronization

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN_UI["User Interface"]
        MAIN_API["API Calls"]
        MAIN_WAIT["Queue Synchronization"]
    end
    
    subgraph "Analyzer Thread"
        BG_LOOP["Message Loop"]
        BG_ANALYSIS["Flow Analysis"]
        BG_DETECTION["Function Detection"]
        BG_MEMORY["Memory Scanning"]
    end
    
    subgraph "Synchronization"
        MSG_QUEUE["analyzer.msg<br/>Queue()"]
        RESPONSE_QUEUE["queue_response<br/>Queue()"]
        PENDING_SET["self.pending<br/>set()"]
    end
    
    MAIN_UI --> MAIN_API
    MAIN_API --> MSG_QUEUE
    MSG_QUEUE --> BG_LOOP
    
    BG_LOOP --> BG_ANALYSIS
    BG_LOOP --> BG_DETECTION
    BG_LOOP --> BG_MEMORY
    
    BG_ANALYSIS --> RESPONSE_QUEUE
    RESPONSE_QUEUE --> MAIN_WAIT
    MAIN_WAIT --> MAIN_API
    
    BG_ANALYSIS --> PENDING_SET
    PENDING_SET --> BG_ANALYSIS
```

Key synchronization mechanisms:
- **Message Queue**: Thread-safe communication via `Queue()` [plasma/lib/analyzer.py:33]()
- **Response Queue**: Synchronous API calls use response queues [plasma/lib/api.py:42]()
- **Pending Set**: Prevents recursive analysis with `self.pending` [plasma/lib/analyzer.py:34]()

**Sources:** [plasma/lib/analyzer.py:30-40](), [plasma/lib/analyzer.py:79-110](), [plasma/lib/api.py:136-152]()

## Output System Architecture

The output system provides formatted display of analysis results through an abstract base class with architecture-specific implementations.

### Output Class Hierarchy

```mermaid
graph TB
    subgraph "Output System"
        OUTPUT_ABS["OutputAbs<br/>plasma.lib.output.OutputAbs"]
        ARCH_OUTPUT["Architecture Output<br/>arch.*.output.Output"]
        TOKENS["Token System"]
        FORMATTING["Formatting Methods"]
    end
    
    subgraph "Token Management"
        TOKEN_LINES["self.token_lines[]<br/>[(string, color, is_bold)]"]
        LINES["self.lines[]<br/>Complete strings"]
        LINE_ADDR["self.line_addr{}<br/>line -> address"]
        ADDR_LINE["self.addr_line{}<br/>address -> line"]
    end
    
    subgraph "Formatting Methods"
        ADD_METHODS["_add(), _comment(), _error()"]
        LABEL_METHODS["_label(), _address(), _symbol()"]
        DATA_METHODS["_word(), _string(), _imm()"]
        LAYOUT_METHODS["_tabs(), _new_line(), _pad_width()"]
    end
    
    OUTPUT_ABS --> TOKEN_LINES
    OUTPUT_ABS --> LINES
    OUTPUT_ABS --> LINE_ADDR
    OUTPUT_ABS --> ADDR_LINE
    
    OUTPUT_ABS --> ADD_METHODS
    OUTPUT_ABS --> LABEL_METHODS
    OUTPUT_ABS --> DATA_METHODS
    OUTPUT_ABS --> LAYOUT_METHODS
    
    ARCH_OUTPUT --> OUTPUT_ABS
```

Key features:
- **Token-Based Rendering**: Separates content from formatting [plasma/lib/output.py:32-36]()
- **Address Mapping**: Maintains bidirectional address-to-line mapping [plasma/lib/output.py:34-35]()
- **Colored Output**: Supports syntax highlighting with color tokens [plasma/lib/output.py:78-178]()
- **Architecture Extensibility**: Abstract methods for architecture-specific formatting [plasma/lib/output.py:795-805]()

**Sources:** [plasma/lib/output.py:30-806]()

---

