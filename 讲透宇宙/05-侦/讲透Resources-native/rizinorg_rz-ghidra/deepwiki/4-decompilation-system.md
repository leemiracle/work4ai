<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 4 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeXMLParse.cpp](src/CodeXMLParse.cpp)
- [src/CodeXMLParse.h](src/CodeXMLParse.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [src/rz_ghidra.h](src/rz_ghidra.h)

</details>



## Purpose and Scope

The decompilation system is the core functionality of rz-ghidra that transforms binary machine code into high-level C-like source code. This system orchestrates the interaction between Rizin's analysis database and Ghidra's decompilation engine, converting functions from binary form through intermediate pcode representation into annotated, human-readable code.

This page documents the overall architecture and components of the decompilation system. For details on specific aspects, see:
- [Command Interface and Configuration](#4.1) - Command handlers and configuration variables
- [Decompilation Pipeline](#4.2) - Detailed step-by-step decompilation flow
- [Output Formats and Annotations](#4.3) - Output formatting and annotation system
- [Integration Bridge Components](#3) - RizinArchitecture, RizinScope, and type conversion

## System Architecture

The decompilation system consists of four primary layers that work together to produce decompiled code:

```mermaid
graph TB
    subgraph "Command Layer"
        PDGCmd["pdg Command Handlers<br/>(pdg, pdgj, pdgx, pdgo, pdg*)"]
        DecompileCmd["DecompileCmd()<br/>src/core_ghidra.cpp:250"]
    end
    
    subgraph "Orchestration Layer"
        Decompile["Decompile()<br/>src/core_ghidra.cpp:127"]
        DecompilerLock["DecompilerLock<br/>Thread Synchronization"]
        ConfigVars["ConfigVar System<br/>ghidra.* variables"]
    end
    
    subgraph "Integration Layer"
        RizinArch["RizinArchitecture<br/>Bridge to Ghidra"]
        RizinScope["RizinScope<br/>Symbol Management"]
        TypeFactory["RizinTypeFactory<br/>Type Conversion"]
        PcodeFixup["PcodeFixupPreprocessor<br/>x86-specific fixes"]
    end
    
    subgraph "Ghidra Engine"
        Funcdata["Funcdata<br/>Function representation"]
        ActionPipeline["Action Pipeline<br/>Decompilation transforms"]
        PrintC["PrintC<br/>Code generation"]
    end
    
    subgraph "Output Processing"
        XMLOutput["XML Generation<br/>func->encode()"]
        ParseCodeXML["ParseCodeXML()<br/>src/CodeXMLParse.cpp:341"]
        RzAnnotatedCode["RzAnnotatedCode<br/>Final output structure"]
    end
    
    PDGCmd --> DecompileCmd
    DecompileCmd --> DecompilerLock
    DecompileCmd --> Decompile
    Decompile --> ConfigVars
    Decompile --> RizinArch
    RizinArch --> RizinScope
    RizinArch --> TypeFactory
    RizinArch --> Funcdata
    Decompile --> PcodeFixup
    PcodeFixup --> Funcdata
    Funcdata --> ActionPipeline
    ActionPipeline --> PrintC
    PrintC --> XMLOutput
    XMLOutput --> ParseCodeXML
    ParseCodeXML --> RzAnnotatedCode
```

**Sources:** [src/core_ghidra.cpp:1-750](), [src/CodeXMLParse.cpp:1-366]()

## Core Components

### Decompilation Entry Point

The main decompilation function `Decompile()` [src/core_ghidra.cpp:127-223]() coordinates the entire decompilation process:

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | Function Retrieval | Get `RzAnalysisFunction` from Rizin at specified address |
| 2 | Architecture Setup | Create `RizinArchitecture` with Sleigh ID and configuration |
| 3 | Initialization | Call `arch.init()` to set up decompiler environment |
| 4 | Function Lookup | Find `Funcdata` in global scope for the target function |
| 5 | Print Configuration | Apply `PrintC` configuration from `ghidra.*` variables |
| 6 | Fixup Processing | Run `PcodeFixupPreprocessor` for x86 architectures |
| 7 | Action Execution | Execute Ghidra's decompilation action pipeline |
| 8 | Output Generation | Generate XML or annotated code based on mode |

**Sources:** [src/core_ghidra.cpp:127-223]()

### DecompilerLock: Thread Safety

The decompilation system uses a recursive mutex `decompiler_mutex` [src/core_ghidra.cpp:81]() to ensure thread-safe operation. The `DecompilerLock` class [src/core_ghidra.cpp:84-101]() provides RAII-based locking with console sleep integration:

```mermaid
graph LR
    subgraph "Thread Safety Mechanism"
        TryLock["try_lock()"]
        ConsSleep["rz_cons_sleep_begin()"]
        Lock["mutex.lock()"]
        ConsWake["rz_cons_sleep_end()"]
        Unlock["mutex.unlock()"]
    end
    
    TryLock -->|fails| ConsSleep
    ConsSleep --> Lock
    Lock --> ConsWake
    TryLock -->|succeeds| DecompOps["Decompilation Operations"]
    ConsWake --> DecompOps
    DecompOps --> Unlock
```

This mechanism prevents multiple threads from accessing Ghidra's decompiler simultaneously while allowing the console to sleep during blocking operations.

**Sources:** [src/core_ghidra.cpp:81-101]()

### Configuration System

The decompilation system is controlled by configuration variables in the `ghidra.*` namespace [src/core_ghidra.cpp:35-77]():

| Variable | Type | Purpose |
|----------|------|---------|
| `ghidra.sleighhome` | string | Path to Sleigh specification files |
| `ghidra.lang` | string | Override Sleigh ID (e.g. "x86:LE:32:default") |
| `ghidra.cmt.cpp` | bool | Use C++ style comments (`//`) |
| `ghidra.cmt.indent` | int | Comment indentation level |
| `ghidra.nl.brace` | bool | Newline before opening brace |
| `ghidra.nl.else` | bool | Newline before else keyword |
| `ghidra.indent` | int | Indentation increment |
| `ghidra.linelen` | int | Maximum line length |
| `ghidra.maximplref` | int | Max references before explicit variable |
| `ghidra.rawptr` | bool | Show unknown globals as raw addresses |
| `ghidra.ropropagate` | bool | Propagate read-only memory as constants |
| `ghidra.verbose` | bool | Show verbose warnings |

These variables are applied through the `ApplyPrintCConfig()` function [src/core_ghidra.cpp:107-125]() which configures the `PrintC` object that generates output.

**Sources:** [src/core_ghidra.cpp:64-77](), [src/core_ghidra.cpp:107-125]()

## Decompilation Modes

The system supports multiple output modes defined by the `DecompileMode` enum [src/core_ghidra.cpp:103]():

```mermaid
graph TD
    DecompileMode["DecompileMode Enum"]
    
    DecompileMode --> DEFAULT["DEFAULT<br/>Standard C code with annotations"]
    DecompileMode --> XML["XML<br/>Raw XML with function data"]
    DecompileMode --> DEBUG_XML["DEBUG_XML<br/>Full architecture state dump"]
    DecompileMode --> OFFSET["OFFSET<br/>Code with address offsets"]
    DecompileMode --> STATEMENTS["STATEMENTS<br/>Comment commands format"]
    DecompileMode --> JSON["JSON<br/>Structured JSON output"]
    
    DEFAULT --> ParseCode["ParseCodeXML()"]
    OFFSET --> ParseCode
    STATEMENTS --> ParseCode
    JSON --> ParseCode
    
    XML --> DirectOutput["Direct XML string"]
    DEBUG_XML --> DirectOutput
    
    ParseCode --> RzAnnotatedCode["RzAnnotatedCode"]
    RzAnnotatedCode --> PrintFuncs["rz_core_annotated_code_print_*()"]
    DirectOutput --> Console["rz_cons_printf()"]
```

Each mode determines how the decompiler output is processed and formatted before presentation to the user.

**Sources:** [src/core_ghidra.cpp:103](), [src/core_ghidra.cpp:181-223]()

## XML to Annotated Code Conversion

The `ParseCodeXML()` function [src/CodeXMLParse.cpp:341-365]() converts Ghidra's XML output into `RzAnnotatedCode`:

```mermaid
graph TB
    subgraph "XML Parsing"
        XMLDoc["pugi::xml_document<br/>Parse XML string"]
        RootNode["<function> root node"]
        ParseContext["ParseCodeXMLContext<br/>ops, varnodes, symbols maps"]
    end
    
    subgraph "DFS Traversal"
        ParseNode["ParseNode()<br/>Recursive traversal"]
        Annotators["Annotator Callbacks<br/>statement, op, variable, etc."]
    end
    
    subgraph "Annotation Types"
        OprefAnnot["OFFSET<br/>AnnotateOpref()"]
        FuncAnnot["FUNCTION_NAME<br/>AnnotateFunctionName()"]
        VarAnnot["VARIABLE<br/>AnnotateVariable()"]
        ColorAnnot["SYNTAX_HIGHLIGHT<br/>AnnotateColor()"]
        CommentAnnot["OFFSET<br/>AnnotateCommentOffset()"]
    end
    
    subgraph "Output"
        CodeStream["stringstream<br/>Text accumulation"]
        AnnotationList["vector<RzCodeAnnotation><br/>Annotation collection"]
        FinalCode["RzAnnotatedCode<br/>code + annotations"]
    end
    
    XMLDoc --> RootNode
    RootNode --> ParseContext
    ParseContext --> ParseNode
    ParseNode --> Annotators
    
    Annotators --> OprefAnnot
    Annotators --> FuncAnnot
    Annotators --> VarAnnot
    Annotators --> ColorAnnot
    Annotators --> CommentAnnot
    
    ParseNode --> CodeStream
    OprefAnnot --> AnnotationList
    FuncAnnot --> AnnotationList
    VarAnnot --> AnnotationList
    ColorAnnot --> AnnotationList
    CommentAnnot --> AnnotationList
    
    CodeStream --> FinalCode
    AnnotationList --> FinalCode
```

The parser performs a depth-first traversal of the XML AST, extracting text content into a string stream while building annotations that mark semantic regions (offsets, variables, function names, syntax highlighting).

**Sources:** [src/CodeXMLParse.cpp:282-339](), [src/CodeXMLParse.cpp:341-365]()

## Annotation System

Annotations are generated by specialized functions that extract semantic information from Ghidra's XML:

| Annotation Type | XML Element | Extractor Function | Information Extracted |
|----------------|-------------|-------------------|----------------------|
| `RZ_CODE_ANNOTATION_TYPE_OFFSET` | `<statement>`, `<op>`, `<comment>` | `AnnotateOpref()` [src/CodeXMLParse.cpp:60-78]() | Assembly offset from pcode op |
| `RZ_CODE_ANNOTATION_TYPE_FUNCTION_NAME` | `<funcname>` | `AnnotateFunctionName()` [src/CodeXMLParse.cpp:79-120]() | Function name and address |
| `RZ_CODE_ANNOTATION_TYPE_VARIABLE` | `<variable>` | `AnnotateVariable()` [src/CodeXMLParse.cpp:221-258]() | Variable name, scope, type |
| `RZ_CODE_ANNOTATION_TYPE_SYNTAX_HIGHLIGHT` | All elements with `color` attribute | `AnnotateColor()` [src/CodeXMLParse.cpp:141-189]() | Token class (keyword, type, etc.) |

The `ParseCodeXMLContext` structure [src/CodeXMLParse.cpp:21-45]() maintains lookup tables that map Ghidra internal IDs to objects:

```cpp
struct ParseCodeXMLContext {
    Funcdata *func;
    std::map<uintm, PcodeOp *> ops;                    // opref -> PcodeOp
    std::map<unsigned long long, Varnode *> varnodes;   // varref -> Varnode
    std::map<unsigned long long, Symbol *> symbols;     // symref -> Symbol
};
```

**Sources:** [src/CodeXMLParse.cpp:21-45](), [src/CodeXMLParse.cpp:60-258](), [src/CodeXMLParse.cpp:260-269]()

## Public API

The system exposes a single public C API function [src/rz_ghidra.h:14]():

```c
RZ_API RzAnnotatedCode *rz_ghidra_decompile_annotated_code(RzCore *core, ut64 addr);
```

This function [src/core_ghidra.cpp:225-248]() provides a simplified interface for external consumers (like Cutter) that:
1. Acquires the decompiler lock
2. Calls `Decompile()` with `DecompileMode::DEFAULT`
3. Returns `RzAnnotatedCode` on success
4. Returns error message in `RzAnnotatedCode` on failure

**Sources:** [src/rz_ghidra.h:14](), [src/core_ghidra.cpp:225-248]()

## Library Initialization

The Ghidra decompiler library requires initialization before use. Reference counting is used to handle multiple plugin instances [src/core_ghidra.cpp:82](), [src/core_ghidra.cpp:670-685]():

| Function | Purpose | Called By |
|----------|---------|-----------|
| `rz_ghidra_lib_init()` [src/core_ghidra.cpp:670-675]() | Increment refcount, call `startDecompilerLibrary()` | Plugin initialization |
| `rz_ghidra_lib_fini()` [src/core_ghidra.cpp:677-685]() | Decrement refcount, call `shutdownDecompilerLibrary()` when zero | Plugin cleanup |

The `lib_init_refcount` variable [src/core_ghidra.cpp:82]() tracks how many plugin instances are active, ensuring the library is only shut down when no instances remain.

**Sources:** [src/core_ghidra.cpp:82](), [src/core_ghidra.cpp:670-685]()

## Error Handling

The decompilation system uses exception handling to report errors. The main error type is `LowlevelError` from Ghidra's library:

```mermaid
graph TD
    TryBlock["try { Decompile() }"]
    DecompOps["Decompilation Operations"]
    Success["Return RzAnnotatedCode"]
    
    TryBlock --> DecompOps
    DecompOps -->|Success| Success
    DecompOps -->|LowlevelError| Catch["catch(LowlevelError &error)"]
    
    Catch --> CheckMode{Output Mode?}
    CheckMode -->|JSON| JSONError["PJ error object"]
    CheckMode -->|Other| StdError["eprintf() to stderr"]
    CheckMode -->|Annotated| ErrorCode["RzAnnotatedCode with error message"]
    
    JSONError --> Return["Return/Exit"]
    StdError --> Return
    ErrorCode --> Return
```

In debug builds, exceptions can be disabled with `#define DEBUG_EXCEPTIONS` [src/core_ghidra.cpp:105]() to allow debugger breakpoints on error conditions.

**Sources:** [src/core_ghidra.cpp:153-166](), [src/core_ghidra.cpp:229-247](), [src/core_ghidra.cpp:254-309]()

## Integration with Rizin

The decompilation system integrates into Rizin through the `RzCorePlugin` structure [src/core_ghidra.cpp:731-739]():

```cpp
RzCorePlugin rz_core_plugin_ghidra = {
    .name = "ghidra",
    .desc = "Ghidra integration",
    .license = "LGPL3",
    .author = "thestr4ng3r",
    .init = rz_ghidra_init,    // Register commands and config vars
    .fini = rz_ghidra_fini     // Cleanup and unregister
};
```

The initialization function [src/core_ghidra.cpp:687-718]() registers all `pdg` commands and `ghidra.*` configuration variables with Rizin's command and configuration systems.

**Sources:** [src/core_ghidra.cpp:687-739]()

---

