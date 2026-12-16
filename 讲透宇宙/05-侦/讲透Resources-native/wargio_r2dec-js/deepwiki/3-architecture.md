<!-- source: DeepWiki mcp.deepwiki.com · repo wargio/r2dec-js · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/r2dec-plugin.c](c/r2dec-plugin.c)
- [c/r2dec.c](c/r2dec.c)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)
- [js/r2dec-plugin.js](js/r2dec-plugin.js)

</details>



This document provides a technical overview of r2dec's internal architecture and design. It covers the multi-layer plugin system, JavaScript runtime integration, and decompilation pipeline that transforms assembly code into pseudo-C output.

For information about using r2dec commands and options, see [User Guide](#2). For details about building and extending r2dec, see [Development](#4).

## System Overview

r2dec implements a multi-layer architecture that bridges radare2's C-based plugin system with a JavaScript-based decompilation engine. The system consists of four primary layers that work together to process assembly code and generate pseudo-C output.

### Architecture Layers

```mermaid
graph TB
    subgraph "radare2 Integration Layer"
        A["radare2 Core"] --> B["RCorePlugin Interface"]
        B --> C["pdd Command Registration"]
    end
    
    subgraph "Plugin Bridge Layer" 
        D["r2dec-plugin.c"] --> E["ExecContext Management"]
        E --> F["Command Parsing"]
        F --> G["r2dec.c Runtime"]
    end
    
    subgraph "JavaScript Runtime Layer"
        H["QuickJS Engine"] --> I["Global Objects Setup"]
        I --> J["radare2.command Interface"]
        I --> K["console.log Interface"]
        J --> L["r2dec-plugin.js"]
    end
    
    subgraph "Decompilation Engine Layer"
        M["libdec.core.session"] --> N["Architecture Detection"]
        N --> O["Instruction Processing"]
        O --> P["Control Flow Analysis"] 
        P --> Q["Pseudo-C Generation"]
    end
    
    C --> D
    G --> H
    L --> M
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec-plugin.c:245-259](), [c/r2dec.c:177-235](), [js/r2dec-plugin.js:1-114](), [js/libdec/core.js:222-230]()

### Component Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **radare2 Integration** | `RCorePlugin`, command handlers | Command registration, radare2 API integration |
| **Plugin Bridge** | `r2dec-plugin.c`, `ExecContext` | C-JS bridge, memory management, command dispatch |
| **JavaScript Runtime** | QuickJS engine, global objects | JavaScript execution environment, API bindings |
| **Decompilation Engine** | `libdec` modules, architecture handlers | Assembly parsing, decompilation logic, output generation |

Sources: [c/r2dec-plugin.c:11-17](), [c/r2dec.c:12-15](), [js/r2dec-plugin.js:16-22]()

## Plugin Integration Architecture

The plugin integration layer handles r2dec's registration with radare2 and manages the bridge between radare2's C environment and the JavaScript decompilation engine.

### Command Registration and Dispatch

```mermaid
graph TB
    subgraph "radare2 Command System"
        A["User Input: pdd"] --> B["radare2 Command Parser"]
        B --> C["r_cmd_pdd Function"]
    end
    
    subgraph "r2dec Plugin Registration"
        D["core_plugin_r2dec"] --> E["RCorePlugin Structure"] 
        E --> F["call: r_cmd_pdd"]
        E --> G["init: r_cmd_pdd_init"]
    end
    
    subgraph "Command Handling"
        H["_cmd_pdd Switch Statement"] --> I["pdd: NULL"]
        H --> J["pdda: --assembly"]
        H --> K["pddb: --blocks"] 
        H --> L["pddi: --issue"]
        H --> M["pdd*: --as-comment"]
    end
    
    subgraph "Execution Context"
        N["r2dec_main"] --> O["ExecContext Creation"]
        O --> P["r2dec_create"]
        P --> Q["QuickJS Runtime Setup"]
    end
    
    C --> F
    F --> H
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style N fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec-plugin.c:150-199](), [c/r2dec-plugin.c:245-259](), [c/r2dec-plugin.c:113-128]()

### Configuration System Integration

The plugin integrates with radare2's configuration system through evaluable variables that can be set in `.radare2rc` files or via command line arguments.

| Configuration Variable | Default | Purpose |
|------------------------|---------|---------|
| `r2dec.asm` | `false` | Show pseudo code next to assembly |
| `r2dec.blocks` | `false` | Show only scope blocks |
| `r2dec.casts` | `false` | Hide/show casts in pseudo code |
| `r2dec.debug` | `false` | Enable exception debugging |
| `r2dec.paddr` | `false` | Use physical addresses for xrefs |
| `r2dec.slow` | `false` | Load all data upfront |
| `r2dec.xrefs` | `false` | Show xrefs in pseudo code |

Sources: [c/r2dec-plugin.c:221-228](), [js/libdec/r2util.js:187-220]()

## JavaScript Runtime Environment

The JavaScript runtime layer uses QuickJS to execute the decompilation logic while providing a bridge to radare2's functionality through global objects and functions.

### Runtime Initialization

```mermaid
graph TB
    subgraph "QuickJS Runtime Setup"
        A["JS_NewRuntime"] --> B["JS_NewContextRaw"]
        B --> C["JS_AddIntrinsic* Functions"]
        C --> D["Global Object Setup"]
    end
    
    subgraph "Global Objects Configuration"
        E["radare2 Object"] --> F["radare2.command Function"]
        E --> G["radare2.version Property"]
        H["console Object"] --> I["console.log Function"]
        J["process Object"] --> K["process.args Array"]
        L["Global Function"] --> M["Shared Object Access"]
    end
    
    subgraph "API Bridge Functions"
        N["js_command"] --> O["r_core_cmd_str Execution"]
        P["js_console_log"] --> Q["r_cons_print Output"]
        R["js_get_global"] --> S["Shared Property Access"]
    end
    
    subgraph "Module Loading"
        T["js_load_all_modules"] --> U["Bytecode Module Loading"]
        U --> V["JS_ReadObject from bytecode"]
        V --> W["JS_EvalFunction Execution"]
    end
    
    D --> E
    D --> H  
    D --> J
    D --> L
    F --> N
    I --> P
    M --> R
    C --> T
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style T fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec.c:177-235](), [c/r2dec-plugin.c:72-105](), [c/r2dec.c:80-110]()

### Memory Management and Context

The `ExecContext` structure manages the relationship between radare2's core and the JavaScript environment, handling console output suspension and shared object storage.

```c
typedef struct exec_context_t {
    RCore *core;
    void *bed;
    JSValue shared;
} ExecContext;
```

Sources: [c/r2dec-plugin.c:13-17](), [c/r2dec-plugin.c:37-47]()

## Decompilation Pipeline

The decompilation pipeline processes assembly instructions through multiple analysis phases to generate pseudo-C code. The pipeline is implemented in `libdec/core.js` and follows a structured approach with pre-analysis, decompilation, and post-analysis phases.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "Session Initialization"
        A["r2util.data"] --> B["Architecture Detection"]
        B --> C["libdec.core.session Creation"]
        C --> D["Instruction Loading"]
    end
    
    subgraph "Pre-Analysis Phase"
        E["libdec.core.analysis.pre"] --> F["arch.preanalisys"]
        F --> G["Block Setup"]
        G --> H["Instruction Copying"]
    end
    
    subgraph "Decompilation Phase"  
        I["libdec.core.decompile"] --> J["Instruction Iteration"]
        J --> K["arch.instructions Lookup"]
        K --> L["Instruction Handler Execution"]
    end
    
    subgraph "Post-Analysis Phase"
        M["libdec.core.analysis.post"] --> N["ControlFlow Analysis"]
        N --> O["arch.postanalisys"]
        O --> P["Routine Creation"]
    end
    
    subgraph "Output Generation"
        Q["libdec.core.print"] --> R["Session Print"]
        R --> S["Block Print"]
        S --> T["Comment/Code Line Output"]
    end
    
    D --> E
    H --> I
    L --> M
    P --> Q
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
    style N fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Q fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/libdec/core.js:66-72](), [js/libdec/core.js:80-92](), [js/libdec/core.js:38-56](), [js/libdec/core.js:98-143]()

### Session Data Structure

The `_session` function creates the core data structure that maintains state throughout the decompilation process:

| Property | Type | Purpose |
|----------|------|---------|
| `blocks` | `Array<Block>` | Basic blocks containing instructions |
| `instructions` | `Array<Instruction>` | Filtered and deduplicated instruction list |
| `routine_name` | `String` | Function name from radare2 analysis |
| `routine` | `Scope.routine` | Generated routine with signature and locals |

Sources: [js/libdec/core.js:150-220]()

### Architecture Interface

Each supported architecture must implement a specific interface for the pipeline to function:

```javascript
// Required architecture methods
arch.preanalisys(instructions, context)    // Pre-processing
arch.instructions[mnemonic](instr, context, instructions)  // Instruction handlers
arch.postanalisys(instructions, context)   // Post-processing
arch.context(data)                        // Context creation
arch.returns(context)                     // Return type determination
arch.arguments(context)                   // Function arguments
arch.localvars(context)                   // Local variables
arch.globalvars(context)                  // Global variables
```

Sources: [js/libdec/core.js:66-72](), [js/libdec/core.js:38-56](), [js/libdec/core.js:47-54]()

## Data Flow and Processing

The system processes data through several distinct phases, transforming radare2's analysis output into structured pseudo-C code.

### Data Extraction and Transformation

```mermaid
graph TB
    subgraph "radare2 Data Sources"
        A["agj: Function Graph"] --> B["Graph Block Processing"]
        C["aflj: Function List"] --> D["Function Metadata"]
        E["afvj: Variables"] --> F["Variable Processing"]
        G["isj: Symbols"] --> H["Symbol Resolution"]
        I["Csj: Strings"] --> J["String References"]
    end
    
    subgraph "r2util.data Processing"
        K["Architecture Detection"] --> L["r2_arch Function"]
        M["Data Collection"] --> N["XRefs Object Creation"]
        N --> O["Symbols, Strings, Classes"]
        N --> P["Functions, Arguments"]
    end
    
    subgraph "Instruction Processing"
        Q["Block Sorting"] --> R["Instruction Filtering"] 
        R --> S["Symbol/String Attachment"]
        S --> T["Instruction Object Creation"]
    end
    
    subgraph "Session Assembly"
        U["Max Length Calculation"] --> V["Address Formatting"]
        V --> W["Deduplication"]
        W --> X["Final Instruction Array"]
    end
    
    B --> M
    D --> M  
    F --> M
    H --> M
    J --> M
    L --> M
    O --> Q
    P --> Q
    T --> U
    X --> Y["Session Ready"]
    
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Q fill:#f9f9f9,stroke:#333,stroke-width:2px
    style U fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/libdec/r2util.js:273-290](), [js/libdec/core.js:160-203]()

### Output Format Options

The system supports multiple output formats through command-line arguments and configuration options:

| Format | Command | Implementation |
|--------|---------|----------------|
| **Standard** | `pdd` | Console text output with syntax highlighting |
| **With Assembly** | `pdda` | Side-by-side pseudo-C and assembly |
| **Blocks Only** | `pddb` | Scope blocks without instruction details |
| **As Comments** | `pdd*` | Injects pseudo-C as radare2 comments |
| **As Code Lines** | `pddc` | Injects as file:line code annotations |
| **JSON Output** | `pddj` | Structured JSON format |
| **Issue Data** | `pddi` | Debug data for issue reporting |

Sources: [js/libdec/r2util.js:187-270](), [js/libdec/core.js:103-143]()

## Architecture Support System

r2dec uses a modular architecture system that allows adding support for different processor architectures through a standardized interface. Each architecture is implemented as a separate module that handles instruction parsing and code generation specific to that processor family.

### Architecture Registration

```mermaid
graph TB
    subgraph "Architecture Module System"
        A["libdec.archs Object"] --> B["Architecture Registration"]
        B --> C["arm.js Module"]
        B --> D["x86.js Module"] 
        B --> E["riscv.js Module"]
        B --> F["Additional Architectures"]
    end
    
    subgraph "Architecture Detection"
        G["r2util.evars"] --> H["asm.arch Variable"]
        H --> I["Architecture Lookup"]
        I --> J["libdec.archs[arch]"]
    end
    
    subgraph "Module Interface"
        K["Instruction Handlers"] --> L["instructions Object"]
        M["Context Management"] --> N["context Function"]
        O["Analysis Functions"] --> P["preanalisys/postanalisys"]
        Q["Type System"] --> R["returns/arguments/localvars"]
    end
    
    C --> K
    C --> M
    C --> O  
    C --> Q
    D --> K
    D --> M
    D --> O
    D --> Q
    J --> K
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/r2dec-plugin.js:58-101](), [js/libdec/r2util.js:12-22]()

### Supported Architecture Matrix

r2dec currently supports the following processor architectures with varying levels of maturity:

| Architecture | Status | Bit Width | Key Features |
|-------------|--------|-----------|--------------|
| **ARM** | Stable | 16/32/64 | Full instruction set support |
| **x86/x64** | Stable | 32/64 | Intel syntax, complex addressing |
| **MIPS** | Stable | 32/64 | Branch delay slots |
| **PowerPC** | Stable | 32/64 | VLE instruction support |
| **RISC-V** | Experimental | 32/64 | Basic instruction set |
| **SPARC** | Stable | 32/64 | Register windows |
| **AVR** | Stable | 8/16 | Microcontroller focus |
| **6502** | Experimental | 8 | Retro computing |
| **8051** | Experimental | 8 | Microcontroller |
| **m68k** | Experimental | 32 | Motorola 68000 family |
| **WASM** | Experimental | Stack | WebAssembly bytecode |

Sources: [README.md:97-113]()

---

