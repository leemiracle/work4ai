<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 8 Examples and Test Cases · fetched 2026-11-16 -->

# Examples and Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/asmjs/Makefile](test/asmjs/Makefile)
- [test/asmjs/main.c](test/asmjs/main.c)
- [test/disasm/emcc.c](test/disasm/emcc.c)
- [test/emcc/Makefile](test/emcc/Makefile)
- [test/emcc/main.c](test/emcc/main.c)
- [test/wasm/emcc.wasm](test/wasm/emcc.wasm)
- [test/wasm/emcc.wast](test/wasm/emcc.wast)

</details>



This document covers wasmdec's test suite and practical examples, demonstrating the decompiler's capabilities across different WebAssembly input formats and compilation scenarios. The examples serve both as validation test cases and as practical demonstrations of wasmdec's decompilation process.

For information about the testing framework infrastructure, see [Testing Framework](#7.1). For details about the core decompilation engine being tested, see [Core Decompilation Engine](#4).

## Test Case Organization

wasmdec's test cases are organized into format-specific directories that demonstrate different input scenarios and compilation toolchains:

```mermaid
graph TB
    subgraph "test/"
        EMCC["test/emcc/<br/>Emscripten WASM"]
        WASM["test/wasm/<br/>WASM binaries & text"]
        ASMJS["test/asmjs/<br/>Asm.js modules"]
        DISASM["test/disasm/<br/>Decompiled output"]
    end
    
    subgraph "Input Sources"
        C_SRC["C source files<br/>main.c"]
        MAKE["Build scripts<br/>Makefile"]
    end
    
    subgraph "Generated Artifacts"
        WASM_BIN["WebAssembly binary<br/>.wasm files"]
        WAST_TXT["WebAssembly text<br/>.wast files"]  
        ASMJS_OUT["Asm.js output<br/>.js files"]
        DECOMP_C["Decompiled C<br/>.c files"]
    end
    
    C_SRC --> EMCC
    C_SRC --> ASMJS
    MAKE --> EMCC
    MAKE --> ASMJS
    
    EMCC --> WASM_BIN
    EMCC --> WAST_TXT
    ASMJS --> ASMJS_OUT
    
    WASM_BIN --> WASM
    WAST_TXT --> WASM
    
    WASM --> DISASM
    EMCC --> DISASM
    ASMJS --> DISASM
    
    DISASM --> DECOMP_C
```

Sources: [test/emcc/Makefile:1-9](), [test/asmjs/Makefile:1-2](), [test/emcc/main.c:1-22](), [test/asmjs/main.c:1-8]()

## Core Example: Emscripten Test Case

The primary test case demonstrates a complete compilation and decompilation cycle using Emscripten-generated WebAssembly:

### Original C Source

The test begins with a simple C program that exercises key language features:

| Feature | Code Location | Purpose |
|---------|---------------|---------|
| Function definitions | [test/emcc/main.c:3-5]() | Tests function call decompilation |
| Control flow | [test/emcc/main.c:9-14]() | Tests loop and conditional decompilation |
| Standard library calls | [test/emcc/main.c:15,20]() | Tests import handling |
| Arithmetic operations | [test/emcc/main.c:4,17,19]() | Tests expression parsing |

### Compilation Process

The build process uses Emscripten with specific flags to generate WebAssembly:

```mermaid
flowchart LR
    SRC["main.c<br/>Original C source"]
    EMCC["emcc compiler<br/>-g -s WASM=1 -s SIDE_MODULE=1"]
    WASM_OUT["emcc.wasm<br/>Binary output"]
    WAST_OUT["emcc.wast<br/>Text representation"]
    
    SRC --> EMCC
    EMCC --> WASM_OUT
    EMCC --> WAST_OUT
    
    subgraph "Compilation Flags"
        DEBUG["-g: Debug info"]
        WASM_FLAG["-s WASM=1: WebAssembly target"]
        SIDE["-s SIDE_MODULE=1: Standalone module"]
    end
```

Sources: [test/emcc/Makefile:3,7]()

### Decompilation Output Structure

The decompiled output demonstrates wasmdec's systematic approach to code generation:

```mermaid
graph TB
    subgraph "Decompiled Structure"
        PREAMBLE["Preamble<br/>Lines 1-26"]
        IMPORTS["Import Declarations<br/>Lines 28-94"]
        GLOBALS["Global Variables<br/>Lines 95-114"]
        FUNCTIONS["Function Definitions<br/>Lines 116-312"]
        EXPORTS["Export Metadata<br/>Lines 294-312"]
    end
    
    subgraph "Preamble Components"
        INCLUDES["#include directives<br/>stdint.h, math.h"]
        TYPEDEFS["Type definitions<br/>float32_t, wasm_table_t"]
        HELPERS["Helper functions<br/>_rotl, _rotr"]
        MACROS["Utility macros<br/>MAX, MIN"]
        HOST_FUNCS["Host function declarations"]
    end
    
    subgraph "Function Categories"
        STACK_MGMT["Stack Management<br/>fn_stackAlloc, fn_stackSave"]
        USER_FUNCS["User Functions<br/>fn__doubleValue, fn__main"]
        RUNTIME["Runtime Functions<br/>fn___post_instantiate"]
    end
    
    PREAMBLE --> INCLUDES
    PREAMBLE --> TYPEDEFS
    PREAMBLE --> HELPERS
    PREAMBLE --> MACROS
    PREAMBLE --> HOST_FUNCS
    
    FUNCTIONS --> STACK_MGMT
    FUNCTIONS --> USER_FUNCS
    FUNCTIONS --> RUNTIME
```

Sources: [test/disasm/emcc.c:1-26](), [test/disasm/emcc.c:28-94](), [test/disasm/emcc.c:95-114](), [test/disasm/emcc.c:116-312]()

## Input Format Coverage

### WebAssembly Binary Format

The binary format test demonstrates wasmdec's ability to process compiled `.wasm` files directly:

- **Input**: [test/wasm/emcc.wasm:1-27]() - Binary WebAssembly module
- **Processing**: Direct binary parsing through the decompilation pipeline
- **Output**: Complete C source reconstruction with all module components

### WebAssembly Text Format

The text format provides human-readable WebAssembly for debugging and analysis:

Key structural elements parsed from WAST:
- Module type signatures: [test/wasm/emcc.wast:2-4]()
- Import declarations: [test/wasm/emcc.wast:5-15]()
- Global variable definitions: [test/wasm/emcc.wast:16-33]()
- Function implementations: [test/wasm/emcc.wast:40-312]()
- Export specifications: [test/wasm/emcc.wast:36-39]()

### Asm.js Format

The Asm.js test case validates backwards compatibility:

```mermaid
graph LR
    ASM_SRC["main.c<br/>Simple C program"]
    ASM_BUILD["emcc -Os -s WASM=0<br/>Asm.js compilation"]
    ASM_OUT["out.asm.js<br/>JavaScript output"]
    ASM_DECOMP["Decompiled C<br/>wasmdec processing"]
    
    ASM_SRC --> ASM_BUILD
    ASM_BUILD --> ASM_OUT
    ASM_OUT --> ASM_DECOMP
```

Sources: [test/asmjs/main.c:1-8](), [test/asmjs/Makefile:2]()

## Feature Validation Through Examples

### Expression Handling

The test cases validate wasmdec's expression parsing capabilities:

| Expression Type | Original C | WebAssembly | Decompiled Result |
|----------------|------------|-------------|-------------------|
| Arithmetic | `value * 2` | `i32.shl (get_local $2) (i32.const 1)` | `local_3 = local_2 << 1` |
| Function calls | `doubleValue(val)` | `call $_doubleValue` | `fn__doubleValue(local_7)` |
| Control flow | `while(1) { ... break; }` | `loop $while-in ... br $while-out` | `while (1) { ... break; }` |

Sources: [test/emcc/main.c:4](), [test/wasm/emcc.wast:139-142](), [test/disasm/emcc.c:198]()

### Memory Operations

Stack allocation and memory access patterns:

```mermaid
graph TB
    subgraph "Stack Management Pattern"
        SAVE["fn_stackSave()<br/>Save current stack"]
        ALLOC["fn_stackAlloc(size)<br/>Allocate stack space"]
        USE["Function execution<br/>Use allocated space"]
        RESTORE["fn_stackRestore(saved)<br/>Restore stack state"]
    end
    
    SAVE --> ALLOC
    ALLOC --> USE
    USE --> RESTORE
    
    subgraph "Generated Code Structure"
        STACK_VAR["local_13 = global$3"]
        STACK_GROW["global$3 = global$3 + 32"]
        STACK_CHECK["if (global$3 >= global$4)"]
        OVERFLOW_CALL["import$7(32)"]
    end
```

Sources: [test/disasm/emcc.c:123-135](), [test/disasm/emcc.c:224-229]()

### Import and Export Handling

The test cases demonstrate wasmdec's systematic handling of module boundaries:

- **Import processing**: Environment functions like `_printf` become `extern` declarations [test/disasm/emcc.c:80-82]()
- **Export metadata**: Function export information preserved in comments [test/disasm/emcc.c:294-312]()
- **Global import resolution**: Imported globals become `extern` variables [test/disasm/emcc.c:34-70]()

## Build and Execution Patterns

### Multi-Target Build Strategy

```mermaid
graph TB
    subgraph "Source Management"
        SHARED_SRC["Shared C sources<br/>main.c"]
        EMCC_MAKE["test/emcc/Makefile<br/>WASM target"]
        ASMJS_MAKE["test/asmjs/Makefile<br/>Asm.js target"]
    end
    
    subgraph "Output Validation"
        WASM_VALIDATE["WASM binary validation"]
        WAST_VALIDATE["WAST text validation"]
        ASMJS_VALIDATE["Asm.js validation"]
        DECOMP_VALIDATE["Decompilation validation"]
    end
    
    SHARED_SRC --> EMCC_MAKE
    SHARED_SRC --> ASMJS_MAKE
    
    EMCC_MAKE --> WASM_VALIDATE
    EMCC_MAKE --> WAST_VALIDATE
    ASMJS_MAKE --> ASMJS_VALIDATE
    
    WASM_VALIDATE --> DECOMP_VALIDATE
    WAST_VALIDATE --> DECOMP_VALIDATE
    ASMJS_VALIDATE --> DECOMP_VALIDATE
```

### Test Execution Workflow

The test cases support both individual validation and comprehensive testing:

1. **Individual format testing**: Each directory can be built and tested independently
2. **Cross-format validation**: Same logical program compiled through different toolchains
3. **Regression testing**: Decompiled output compared against expected results
4. **Feature coverage**: Each test case exercises specific decompilation capabilities

Sources: [test/emcc/Makefile:6-9](), [test/asmjs/Makefile:1-2]()