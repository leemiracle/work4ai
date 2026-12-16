# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



## Purpose and Scope

This document introduces E9Patch, a powerful static binary rewriting system for x86-64 binaries. It explains the system's purpose, architecture, core components, and design philosophy. This overview is intended for developers who want to understand how E9Patch works at a high level before diving into specific subsystems.

For detailed usage information, see the User Guide ([7](#7)). For information on extending E9Patch, see the Developer Guide ([6](#6)). For details on writing instrumentation code, see the Instrumentation section ([5](#5)).

**Sources:** [README.md:1-176](), [doc/e9tool-user-guide.md:1-75]()

---

## What is E9Patch?

E9Patch is a static binary rewriting system that transforms x86-64 binaries by inserting instrumentation code at specified instruction locations. Unlike dynamic binary instrumentation tools, E9Patch produces a modified binary file that can be executed directly as a drop-in replacement for the original.

### Target Platforms

E9Patch supports:
- **Linux ELF binaries**: Executables (PIE and non-PIE) and shared objects
- **Windows PE binaries**: Executables and DLLs

The system handles both position-independent code (PIE/DSO) and absolute-addressed executables, as defined by the `BinaryType` enum in [src/e9tool/e9tool.h:60-67]().

**Sources:** [README.md:3-4](), [src/e9tool/e9tool.h:60-67]()

### Key Design Philosophy

E9Patch's most distinctive design choice is its **avoidance of control flow recovery (CFR) in the default mode**. Traditional binary rewriters rely on CFR to identify basic blocks and function boundaries, but CFR is fundamentally undecidable and often produces errors on complex binaries.

Instead, E9Patch uses a sophisticated instruction relocation mechanism with multiple patching tactics (T0, B1, B2, T1, T2, T3, B0) that can patch most instructions without needing complete CFR. CFR is available as an optional optimization mode (`-CFR` flag) for applications that can tolerate some heuristic-based analysis.

This design philosophy enables three key characteristics:

| Characteristic | Description | Impact |
|---------------|-------------|---------|
| **Scalability** | Can rewrite large binaries (>100MB, e.g., web browsers) | Handles complex real-world software |
| **Robustness** | No CFR errors in default mode | More reliable than CFR-dependent tools |
| **Compatibility** | Patched binary is a drop-in replacement | No runtime dependencies or special setup |

**Sources:** [README.md:5-14](), [doc/e9tool-user-guide.md:107-141]()

---

## System Architecture

E9Patch consists of three major subsystems that work together to transform binaries:

```mermaid
graph TB
    subgraph "Input"
        Binary["Target Binary<br/>(ELF/PE x86-64)"]
        InstCode["Instrumentation Code<br/>(C/C++/Assembly)"]
        MatchRules["Match Rules<br/>(-M expression)"]
        PatchSpec["Patch Specification<br/>(-P specification)"]
    end
    
    subgraph "E9Tool Frontend"
        E9Tool["e9tool binary<br/>src/e9tool/"]
        Disasm["Zydis Disassembler<br/>contrib/zydis/"]
        Parser["Match/Patch Parser<br/>src/e9tool/e9parser.cpp"]
        Metadata["Metadata Generator<br/>src/e9tool/e9metadata.cpp"]
    end
    
    subgraph "E9Compile Toolchain"
        E9Compile["e9compile.sh<br/>script"]
        Stdlib["stdlib.c<br/>no-libc implementation"]
        InstBinary["Instrumentation Binary<br/>(.so file)"]
    end
    
    subgraph "E9Patch Backend"
        E9Patch["e9patch binary<br/>src/e9patch/"]
        JSONParser["JSON-RPC Parser<br/>e9api.cpp"]
        Tactics["Patching Tactics<br/>e9tactics.cpp"]
        Allocator["Memory Allocator<br/>e9alloc.cpp"]
        Emitter["Binary Emitter<br/>e9elf.cpp / e9pe.cpp"]
        Loader["Runtime Loader<br/>e9loader_elf.cpp"]
    end
    
    subgraph "Output"
        PatchedBinary["Patched Binary<br/>with embedded loader"]
    end
    
    Binary --> E9Tool
    MatchRules --> E9Tool
    PatchSpec --> E9Tool
    InstCode --> E9Compile
    
    E9Tool --> Disasm
    E9Tool --> Parser
    E9Tool --> Metadata
    
    E9Compile --> Stdlib
    E9Compile --> InstBinary
    
    E9Tool -->|"JSON-RPC messages"| E9Patch
    InstBinary -->|"referenced by"| E9Tool
    
    E9Patch --> JSONParser
    E9Patch --> Tactics
    E9Patch --> Allocator
    E9Patch --> Emitter
    E9Patch --> Loader
    
    E9Patch --> PatchedBinary
```

**Sources:** [README.md:38-43](), [doc/e9tool-user-guide.md:39-57](), [src/e9tool/e9tool.h:1-20]()

---

## Core Components

### E9Tool: The Frontend

`e9tool` is the default frontend that analyzes binaries and orchestrates the rewriting process. Located in [src/e9tool/](), it performs:

1. **Binary Parsing**: Reads ELF or PE headers and sections ([src/e9tool/e9elf.h:80-135]())
2. **Disassembly**: Uses Zydis to decode x86-64 instructions linearly
3. **Matching**: Evaluates user-defined patterns against instructions using the matching DSL ([src/e9tool/e9parser.cpp:1-665](), [src/e9tool/e9action.cpp:290-721]())
4. **Metadata Generation**: Creates trampoline templates with instruction metadata
5. **Communication**: Sends JSON-RPC messages to e9patch backend

Key data structures:
- `ELF` struct ([src/e9tool/e9elf.h:82-135]()) - Represents the parsed binary
- `Instr` struct - Represents a disassembled instruction with metadata
- `MatchExpr` ([src/e9tool/e9action.h:361-387]()) - AST for match expressions
- `Patch` ([src/e9tool/e9action.h:407-455]()) - Patch specification

**Sources:** [doc/e9tool-user-guide.md:39-75](), [src/e9tool/e9tool.h:1-20](), [src/e9tool/e9elf.h:80-135](), [src/e9tool/e9action.h:361-455]()

### E9Patch: The Backend

`e9patch` is the backend that performs the actual binary transformation. It receives JSON-RPC instructions from e9tool and applies sophisticated patching tactics to rewrite instructions without breaking the binary.

Core responsibilities:
1. **JSON-RPC Protocol**: Parses incoming messages (binary, instruction, patch, emit)
2. **Patching Tactics**: Applies seven tactics in order: T0 → B1 → B2 → T1 → T2 → T3 → B0
3. **Memory Management**: Uses interval tree allocator for trampoline placement
4. **Instruction Relocation**: Adjusts PC-relative instructions and control flow transfers
5. **Binary Generation**: Emits modified ELF/PE with embedded loader

The backend implements a **fallback strategy** where if one tactic fails (e.g., instruction too small for direct jump), it tries the next tactic until one succeeds.

**Sources:** [doc/e9tool-user-guide.md:39-44]()

### E9Compile: Instrumentation Toolchain

`e9compile.sh` is a specialized compilation script for building instrumentation code that will be injected into target binaries. The key requirement is that instrumentation must **not depend on libc** to avoid conflicts with the target program's runtime environment.

Features:
- Compiles C/C++/assembly into position-independent code
- Links with custom [stdlib.c]() that implements syscalls directly
- Produces `.so` files that e9tool can reference

The custom stdlib implements essential functions (I/O, strings, memory, threading) using raw system calls, ensuring zero libc dependencies.

**Sources:** [README.md:89-111](), [doc/e9tool-user-guide.md:1-75]()

---

## Binary Rewriting Workflow

The following diagram shows the complete workflow from input binary to patched output:

```mermaid
sequenceDiagram
    participant User
    participant E9Tool as "e9tool<br/>(Frontend)"
    participant Zydis as "Zydis<br/>(Disassembler)"
    participant E9Patch as "e9patch<br/>(Backend)"
    participant Output as "Patched Binary"
    
    User->>E9Tool: Invoke with -M match -P patch binary
    
    rect rgb(240, 240, 240)
        Note over E9Tool,Zydis: Analysis Phase
        E9Tool->>E9Tool: Parse ELF/PE headers
        E9Tool->>Zydis: Disassemble .text section
        Zydis-->>E9Tool: Return instruction stream
        E9Tool->>E9Tool: Optional: Build targets/BBs/Fs
    end
    
    rect rgb(240, 240, 240)
        Note over E9Tool: Matching Phase
        E9Tool->>E9Tool: Parse match expression
        E9Tool->>E9Tool: Evaluate against each instruction
        E9Tool->>E9Tool: Build set of matching instructions
    end
    
    rect rgb(240, 240, 240)
        Note over E9Tool,E9Patch: Code Generation Phase
        E9Tool->>E9Tool: Generate trampoline templates
        E9Tool->>E9Tool: Generate metadata (args, state)
        E9Tool->>E9Patch: Send "binary" message
        E9Tool->>E9Patch: Send "trampoline" messages
        E9Tool->>E9Patch: Send "instruction" messages
        E9Tool->>E9Patch: Send "patch" messages (reverse order)
        E9Tool->>E9Patch: Send "emit" message
    end
    
    rect rgb(240, 240, 240)
        Note over E9Patch,Output: Transformation Phase
        E9Patch->>E9Patch: Try patching tactics (T0→B1→B2→T1→T2→T3→B0)
        E9Patch->>E9Patch: Allocate trampolines (interval tree)
        E9Patch->>E9Patch: Relocate instructions
        E9Patch->>E9Patch: Build loader configuration
        E9Patch->>E9Patch: Embed loader code
        E9Patch->>Output: Write patched binary
    end
    
    Output-->>User: Executable drop-in replacement
```

### Workflow Details

1. **Analysis Phase**: E9Tool parses the binary format, performs linear disassembly using Zydis, and optionally builds control flow information (targets, basic blocks, functions) if requested.

2. **Matching Phase**: The match expression (e.g., `mnemonic == "call"`) is parsed into an AST ([src/e9tool/e9action.h:361-387]()) and evaluated against each instruction. The `matchEval` function determines which instructions should be patched.

3. **Code Generation Phase**: For each matching instruction, e9tool generates a trampoline template containing the instrumentation code and metadata. These are sent to e9patch via JSON-RPC messages in **reverse order** (highest offset first) to ensure correct relative offset calculations.

4. **Transformation Phase**: E9Patch applies patching tactics to each instruction, allocates memory for trampolines, relocates any PC-relative instructions, embeds the runtime loader, and writes the final binary.

**Sources:** [doc/e9tool-user-guide.md:39-75](), [src/e9tool/e9action.h:361-387]()

---

## JSON-RPC Communication Protocol

E9Tool and E9Patch communicate using a JSON-RPC protocol. The messages must be sent in a specific order:

| Order | Message Type | Purpose | Example |
|-------|-------------|---------|---------|
| 1 | `binary` | Specify input binary | `{"jsonrpc":"2.0","method":"binary","params":{"filename":"xterm"}}` |
| 2 | `options` | Pass configuration options | `{"jsonrpc":"2.0","method":"options","params":{"argv":["--option"]}}` |
| 3 | `trampoline` | Define trampoline templates | Contains bytes, macros, labels |
| 4 | `instruction` | Register instructions near patches | Provides address, size, offset |
| 5 | `patch` | Apply patch to instruction | **Must be in reverse offset order** |
| 6 | `emit` | Generate output binary | `{"jsonrpc":"2.0","method":"emit","params":{"filename":"a.out"}}` |

The **reverse ordering** of patch messages (step 5) is critical: patches at higher offsets must be sent before patches at lower offsets. This ensures that when calculating relative jumps, the backend knows the final layout of all higher-offset code.

**Sources:** [doc/e9tool-user-guide.md:39-57]()

---

## Rewriting Modes

E9Patch supports three distinct rewriting modes, each with different trade-offs:

### Default Mode (No Flags)

The "official" mode for benchmarking and robustness:
- **Performance**: ⭐⭐ (Moderate)
- **Robustness**: ⭐⭐⭐ (High - no CFR errors)
- **Coverage**: ⭐⭐ (Good)
- No control flow recovery
- Uses conservative instruction patching
- Most reliable for complex binaries

### CFR Mode (`-CFR` flag)

Enables control flow recovery for optimization:
- **Performance**: ⭐⭐⭐ (High - faster execution)
- **Robustness**: ⭐½ (Medium - heuristic-based)
- **Coverage**: ⭐⭐½ (Better)
- Uses heuristic-based CFR analysis
- Can optimize trampoline placement
- May have rewriting errors on complex binaries

### Full-Coverage Mode (`-100` flag)

Guarantees 100% patching coverage:
- **Performance**: 0 (Low - uses SIGILL handlers)
- **Robustness**: ⭐⭐⭐ (High)
- **Coverage**: ⭐⭐⭐ (Complete)
- Uses illegal opcodes and signal handlers
- Patches even unpatchable instructions
- Breaks transparency (blocks SIGILL handler installation)

The modes can be combined (e.g., `-CFR -100`) for optimized full coverage.

**Sources:** [doc/e9tool-user-guide.md:103-188]()

---

## File Organization

The E9Patch repository is organized as follows:

```
e9patch/
├── src/
│   ├── e9tool/          # Frontend source code
│   │   ├── e9tool.h     # Main header with data structures
│   │   ├── e9parser.cpp # Match/patch DSL parser
│   │   ├── e9action.cpp # Match evaluation & action handling
│   │   ├── e9elf.h      # ELF parsing structures
│   │   └── e9dwarf.cpp  # DWARF debug info parsing
│   └── e9patch/         # Backend source code (not shown)
├── contrib/
│   ├── zydis/           # Zydis x86-64 disassembler library
│   └── libdw/           # DWARF debug info library
├── examples/            # Example instrumentation code
├── doc/
│   ├── e9tool-user-guide.md      # User documentation
│   └── e9patch-programming-guide.md # Programmer documentation
├── build.sh            # Build script
├── e9compile.sh        # Instrumentation compiler script
└── README.md           # Overview and quick start
```

**Sources:** [README.md:1-176](), [src/e9tool/e9tool.h:1-20](), [contrib/zydis/Makefile:1-33]()

---

## Key Data Structures

Understanding these core data structures is essential for working with E9Patch:

### Binary Representation: `ELF` struct

Defined in [src/e9tool/e9elf.h:82-135](), this structure represents a parsed binary file:

```cpp
struct ELF {
    const char *filename;           // Binary filename
    const uint8_t *data;            // Raw file data
    size_t size;                    // File size
    intptr_t base;                  // Base address
    
    SectionInfo sections;           // Section headers
    SymbolInfo dynsyms;             // Dynamic symbols
    GOTInfo got;                    // GOT entries
    PLTInfo plt;                    // PLT entries
    
    BinaryType type;                // ELF_EXE, ELF_PIE, etc.
    bool reloc;                     // Needs relocation?
    bool dynlink;                   // Dynamically linked?
    
    Targets targets;                // Jump/call targets [optional]
    BBs bbs;                        // Basic blocks [optional]
    Fs fs;                          // Functions [optional]
    Lines lines;                    // Source lines [optional]
};
```

### Patching Specification: `Patch` struct

Defined in [src/e9tool/e9action.h:407-455](), this represents a patch to apply:

```cpp
struct Patch {
    const char *name;              // Patch name
    PatchKind kind;                // PATCH_CALL, PATCH_PRINT, etc.
    PatchPos pos;                  // POS_BEFORE, POS_REPLACE, POS_AFTER
    
    // For PATCH_CALL:
    const char *filename;          // Instrumentation .so file
    const char *entry;             // Entry point function name
    CallABI abi;                   // ABI_CLEAN or ABI_NAKED
    std::vector<Argument> args;    // Function arguments
};
```

### Match Expression: `MatchExpr` struct

Defined in [src/e9tool/e9action.h:361-387](), represents the AST for match expressions:

```cpp
struct MatchExpr {
    MatchOp op;                    // Operation (AND, OR, EQ, etc.)
    union {
        const MatchExpr *lhs;      // Left operand (for binary ops)
        const MatchArg arg;        // Argument (for leaf nodes)
    };
    const MatchExpr *rhs;          // Right operand (for binary ops)
};
```

**Sources:** [src/e9tool/e9elf.h:82-135](), [src/e9tool/e9action.h:361-455]()

---

## Integration Methods

E9Patch can be used in three ways:

1. **Command-Line Tool** (Most Common): Use `e9tool` directly with match/patch specifications
   ```bash
   e9tool -M 'call' -P 'print' binary
   ```

2. **JSON-RPC Interface**: Send messages directly to `e9patch` for programmatic control
   - Useful for custom frontends
   - Full control over patching process

3. **Plugin API**: Write C/C++ plugins that extend e9tool's functionality
   - Custom matching logic
   - Custom code generation
   - Defined in [src/e9tool/e9plugin.h]()

**Sources:** [README.md:44-69](), [doc/e9tool-user-guide.md:39-75]()

---

## Related Documentation

- **System Architecture** ([2](#2)): Detailed architecture diagrams and component interactions
- **E9Tool Frontend** ([3](#3)): Command-line interface, matching language, patching language
- **E9Patch Backend** ([4](#4)): JSON-RPC protocol, patching tactics, binary transformation
- **Instrumentation** ([5](#5)): Writing instrumentation code, call trampolines, custom stdlib
- **User Guide** ([7](#7)): Basic usage, examples, common workflows
- **Developer Guide** ([6](#6)): Building from source, testing, extending the system

---

# Page: What is E9Patch?

# What is E9Patch?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



E9Patch is a powerful static binary rewriting system for x86-64 binaries. It performs transformations on binaries before execution, generating a modified binary file that serves as a drop-in replacement for the original.

## Target Platforms and Binary Formats

E9Patch supports two major binary formats:

| Platform | Binary Format | Types Supported |
|----------|---------------|-----------------|
| **Linux** | ELF (Executable and Linkable Format) | Executables (PIE and non-PIE), Shared Objects (.so) |
| **Windows** | PE (Portable Executable) | Executables (.exe), Dynamic Link Libraries (.dll) |

The system is specifically designed for the **x86-64** (64-bit x86) instruction set architecture. Binary format support is determined by the `BinaryType` enumeration [src/e9tool/e9tool.h:60-67]():

```
BINARY_TYPE_ELF_DSO    // Linux ELF Shared object
BINARY_TYPE_ELF_PIE    // Linux ELF PIE Executable
BINARY_TYPE_ELF_EXE    // Linux ELF non-PIE Executable
BINARY_TYPE_PE_DLL     // Windows PE DLL
BINARY_TYPE_PE_EXE     // Windows PE Executable
```

Sources: [README.md:1-4](), [src/e9tool/e9tool.h:60-67]()

## Design Philosophy: Binary Rewriting Without Control Flow Recovery

E9Patch's fundamental design philosophy distinguishes it from traditional binary rewriters: it **does not require comprehensive control flow recovery** (CFR) for basic rewriting operations. This design choice enables several key advantages:

### Why Avoid Control Flow Recovery?

Traditional binary rewriters typically require complete control flow graphs (CFGs) before performing any transformations. This approach has significant drawbacks:

1. **Scalability**: CFG recovery becomes increasingly unreliable for large, complex binaries
2. **Robustness**: Incomplete or incorrect CFG information can lead to rewriting errors
3. **Compatibility**: Binaries with mixed code/data or obfuscation break CFG recovery

E9Patch inverts this paradigm by making CFR **optional** rather than mandatory. The default rewriting mode operates without CFR, using sophisticated patching tactics that work on individual instructions regardless of control flow structure.

### Static vs Dynamic Rewriting

E9Patch performs **static binary rewriting**:

- **Static**: Transformations are applied to the binary file before execution. The output is a modified binary file.
- **Dynamic**: Transformations are applied at runtime through instrumentation frameworks like Pin or DynamoDB.

Static rewriting produces a **drop-in replacement** binary with no runtime dependencies on instrumentation frameworks, resulting in lower overhead and simpler deployment.

Sources: [README.md:5-21](), [doc/e9tool-user-guide.md:107-114]()

## Optional Control Flow Recovery Mode

While E9Patch does not require CFR, it offers an **optional CFR mode** (`-CFR` flag) [doc/e9tool-user-guide.md:143-161]() that provides performance optimizations when CFR analysis is acceptable for the use case:

| Mode | CFR Used | Performance | Robustness | Coverage |
|------|----------|-------------|------------|----------|
| **Default** | No | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| **CFR** (`-CFR`) | Yes | ⭐⭐⭐ | ⭐½ | ⭐⭐½ |
| **100%** (`-100`) | Optional | Low | ⭐⭐⭐ | ⭐⭐⭐ |

The CFR mode uses heuristic-based analysis to identify jump/call targets, basic blocks, and functions [src/e9tool/e9tool.h:123-126]():

```
Targets targets;    // Jump/Call targets [optional]
BBs bbs;           // Basic blocks [optional]
Fs fs;             // Functions [optional]
```

Sources: [doc/e9tool-user-guide.md:103-161](), [src/e9tool/e9tool.h:123-126]()

## System Components

E9Patch is composed of two main binaries that work together:

**High-Level System Architecture**
```mermaid
graph LR
    InputBinary["Input Binary<br/>(ELF/PE)"] --> e9tool["e9tool<br/>(Frontend)"]
    e9tool -->|"JSON-RPC Protocol"| e9patch["e9patch<br/>(Backend)"]
    e9patch --> OutputBinary["Patched Binary<br/>(Drop-in Replacement)"]
    
    InstrCode["Instrumentation<br/>Code (C/C++)"] --> e9compile["e9compile.sh<br/>(Toolchain)"]
    e9compile --> InstBinary["Instrumentation<br/>Binary"]
    InstBinary -.referenced by.-> e9tool
```

### Component Responsibilities

| Component | Role | Key Files |
|-----------|------|-----------|
| **e9tool** | Frontend that analyzes binaries, matches instructions based on user-specified patterns, and orchestrates the rewriting process | [src/e9tool/]() |
| **e9patch** | Backend that performs the actual binary transformation using sophisticated patching tactics | [src/e9patch/]() |
| **e9compile.sh** | Specialized toolchain for compiling instrumentation code with a custom stdlib that avoids libc dependencies | [e9compile.sh]() |

The separation between frontend and backend through JSON-RPC [doc/e9patch-programming-guide.md:130-139]() enables:
- Alternative frontends to be developed
- Language-agnostic integration
- Clear separation of concerns between analysis (frontend) and transformation (backend)

Sources: [README.md:38-42](), [doc/e9patch-programming-guide.md:130-139]()

## The Patching Mechanism

E9Patch operates by redirecting execution flow from original instructions to **trampolines** - blocks of code that execute instrumentation and then continue normal program execution. This fundamental mechanism enables various use cases from simple instruction counting to complex program transformations.

**Basic Patching Concept**
```mermaid
graph TB
    subgraph "Original Binary"
        OrigInstr["Original Instruction<br/>at address 0x401000"]
    end
    
    subgraph "Patched Binary"
        PatchPoint["Jump Instruction<br/>(replaced original)"]
        Trampoline["Trampoline Code<br/>• Save state<br/>• Execute instrumentation<br/>• Restore state<br/>• Execute original instruction<br/>• Return to next instruction"]
    end
    
    OrigInstr -.replaced by.-> PatchPoint
    PatchPoint -->|"jump"| Trampoline
    Trampoline -->|"continue"| NextInstr["Next Instruction<br/>at address 0x401000 + size"]
```

The E9Patch backend implements seven patching tactics (B0, B1, B2, T1, T2, T3, T0) that are tried in order to find the best approach for each instruction. The specific tactics are covered in detail in [Patching Tactics](#4.5).

Sources: [README.md:18-21]()

## Key Capabilities

E9Patch's design enables several key capabilities that distinguish it from other binary rewriters:

| Capability | Description | Impact |
|------------|-------------|--------|
| **Scalability** | Successfully rewrites large, complex binaries including web browsers (>100MB) | Can handle production-scale software |
| **Compatibility** | Generates drop-in replacements with no runtime dependencies | Simplified deployment with no instrumentation framework required |
| **Speed** | Rewrites most binaries in seconds | Fast development iteration |
| **Low Overhead** | Minimal performance and memory impact on rewritten binaries | Suitable for production deployment |
| **No Mandatory CFR** | Works without complete control flow graph recovery | Robust handling of complex/obfuscated binaries |
| **Programmability** | Designed for integration via C API, JSON-RPC, or plugins | Extensible for various use cases |

Sources: [README.md:5-16]()

## Usage Overview

A simple example of using E9Patch via the e9tool frontend [README.md:44-68]():

```bash
# Instrument all 'xor' instructions to print when executed
$ ./e9tool -M 'asm=/xor.*/' -P print xterm

# Run the patched binary
$ ./a.out
xorl %ebp, %ebp
xorl %ebx, %ebx
xorl %eax, %eax
...
```

The `-M` flag specifies a **match expression** (which instructions to patch), and the `-P` flag specifies a **patch action** (what to do with matched instructions). This high-level interface abstracts away the complexity of binary rewriting.

For more complex instrumentation, users can write custom C/C++ functions and compile them using `e9compile.sh`, then reference them in patch actions. Details are covered in [Instrumentation](#5).

Sources: [README.md:44-111]()

## Academic Background

E9Patch was introduced in the PLDI 2020 paper:

> Gregory J. Duck, Xiang Gao, Abhik Roychoudhury, **"Binary Rewriting without Control Flow Recovery"**, Programming Language Design and Implementation (PLDI), 2020.

The paper presents the core insight that binary rewriting can be performed effectively without requiring comprehensive control flow recovery, which was traditionally considered a prerequisite. This design philosophy enables E9Patch to handle complex binaries that would break traditional CFG-based rewriters.

The current implementation [README.md:150-161]() includes significant improvements over the original PLDI'2020 prototype:
- New optimizations generating up to 2x faster binaries (enabled with `-O2`)
- Improved Physical Page Grouping space optimization
- Slightly improved patching coverage
- Additional features documented in user and programmer guides

Sources: [README.md:23-27](), [README.md:150-161]()

## Example Use Cases

E9Patch has been used in various projects, including:

- **Binary hardening systems**: Like RedFat, which is based on low-fat pointers
- **Instrumentation for fuzzing**: E9AFL automatically inserts AFL instrumentation into binaries
- **System call interception**: E9Syscall performs system call interception using static binary rewriting
- **Test case generation**: Hopper generates automatic fuzzing test cases for libraries
- **Program environment fuzzing**: EnvFuzz for fuzzing program environments
- **Concurrency testing**: RFF performs greybox fuzzing for concurrency testing
- **Source line tracing**: AutoTrace implements simple source line-based tracing

These diverse applications demonstrate E9Patch's flexibility and utility in various domains of program analysis and transformation.

Sources: [README.md:116-133]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



## Purpose and Scope

This page describes the key features and capabilities of E9Patch, highlighting what makes it suitable for static binary rewriting tasks. For detailed information about the system architecture and how these features are implemented, see [System Architecture](#2). For practical usage instructions, see [User Guide](#7).

## Overview

E9Patch is designed around five core principles that distinguish it from other binary rewriting systems:

| Feature | Description | Implementation Level |
|---------|-------------|---------------------|
| **Scalability** | Handles binaries >100MB | Production-ready |
| **Compatibility** | Drop-in replacement, no dependencies | Production-ready |
| **Performance** | Fast rewriting + low runtime overhead | Production-ready |
| **Programmability** | Multiple integration methods | Production-ready |
| **Cross-Platform** | Linux ELF and Windows PE support | Production-ready |

Sources: [README.md:5-16](), [doc/e9tool-user-guide.md:1-75]()

---

## Scalability

E9Patch can reliably rewrite large and complex binaries that other tools struggle with, including web browsers and system libraries.

### Supported Binary Characteristics

```mermaid
graph TB
    subgraph "Binary Size Support"
        Small["Small Binaries<br/>(< 1MB)"]
        Medium["Medium Binaries<br/>(1-10MB)"]
        Large["Large Binaries<br/>(10-100MB)"]
        VeryLarge["Very Large Binaries<br/>(> 100MB)<br/>e.g., Chrome, Firefox"]
    end
    
    subgraph "Complexity Support"
        Stripped["Stripped Binaries<br/>No Debug Info"]
        Mixed["Mixed Code/Data<br/>in .text Section"]
        Optimized["Heavily Optimized<br/>-O3, LTO"]
        Obfuscated["Obfuscated Code"]
    end
    
    E9Patch["E9Patch System"]
    
    E9Patch --> Small
    E9Patch --> Medium
    E9Patch --> Large
    E9Patch --> VeryLarge
    
    E9Patch --> Stripped
    E9Patch --> Mixed
    E9Patch --> Optimized
    E9Patch --> Obfuscated
```

**Scalability Mechanisms:**

- **Streaming JSON-RPC Protocol**: E9Tool sends patches to E9Patch incrementally, avoiding memory bottlenecks
- **Reverse-Order Patching**: Processes patches from high to low addresses, enabling accurate offset calculations
- **Interval Tree Allocator**: Efficiently manages virtual address space for trampolines in large binaries
- **Memory-Mapped I/O**: Uses `mmap()` for efficient file operations on large binaries
- **Physical Page Grouping**: Advanced compression technique that minimizes output file bloat

Sources: [README.md:7-8](), [doc/e9tool-user-guide.md:96-100](), [src/e9tool/e9tool.h:1-68]()

---

## Compatibility

Rewritten binaries are drop-in replacements that maintain full compatibility with the original binary's behavior and environment.

### Compatibility Features

```mermaid
graph LR
    subgraph "Original Binary Properties"
        OrigDeps["Dependencies<br/>libc, libm, etc."]
        OrigArgs["Command-Line Args"]
        OrigEnv["Environment Vars"]
        OrigSigs["Signal Handlers"]
        OrigThreads["Threading"]
    end
    
    subgraph "Patched Binary Properties"
        PatchDeps["Same Dependencies<br/>+ Zero New Deps"]
        PatchArgs["Same Args"]
        PatchEnv["Same Env Vars"]
        PatchSigs["Same Signals*"]
        PatchThreads["Same Threading"]
    end
    
    OrigDeps --> PatchDeps
    OrigArgs --> PatchArgs
    OrigEnv --> PatchEnv
    OrigSigs --> PatchSigs
    OrigThreads --> PatchThreads
    
    Note["* Except SIGILL in 100% mode"]
    PatchSigs -.-> Note
```

**Binary Type Support:**

| Binary Type | Linux (ELF) | Windows (PE) |
|-------------|-------------|--------------|
| Shared Object / DLL | ✓ | ✓ |
| PIE Executable | ✓ | ✓ |
| Non-PIE Executable | ✓ | ✓ |
| Stripped | ✓ | ✓ |
| Debug Info | ✓ | ✓ |

**Compatibility Guarantees:**

1. **No Additional Dependencies**: Instrumentation uses custom stdlib with direct system calls
2. **Original Entry Point Preserved**: Loader executes before jumping to original entry
3. **ABI Compatibility**: All registers and flags are saved/restored around instrumentation
4. **Address Space Layout**: Original virtual address space is preserved where possible
5. **Dynamic Linking Preserved**: `.got.plt`, `.plt` sections remain functional

Sources: [README.md:9-11](), [doc/e9tool-user-guide.md:176-184](), [src/e9tool/e9tool.h:60-67]()

---

## Performance

E9Patch achieves high performance during both the rewriting phase and runtime execution of patched binaries.

### Rewriting Performance

```mermaid
graph TB
    subgraph "E9Tool Frontend Performance"
        LinearDisasm["Linear Disassembly<br/>Zydis Decoder<br/>~10M inst/sec"]
        CFRAnalysis["CFR Analysis<br/>Target/BB/Function<br/>Optional, Fast"]
        MatchEval["Match Evaluation<br/>Compiled Expressions<br/>Cached Results"]
    end
    
    subgraph "E9Patch Backend Performance"
        TacticSelect["Tactic Selection<br/>T0→B1→B2→T1→T2→T3→B0<br/>Efficient Fallback"]
        Allocation["Memory Allocation<br/>Interval Tree<br/>O(log n) Lookups"]
        BinaryEmit["Binary Emission<br/>Memory-Mapped I/O<br/>Parallel Mapping"]
    end
    
    FastRewrite["Fast Rewriting:<br/>Most binaries in seconds"]
    
    LinearDisasm --> FastRewrite
    CFRAnalysis --> FastRewrite
    MatchEval --> FastRewrite
    TacticSelect --> FastRewrite
    Allocation --> FastRewrite
    BinaryEmit --> FastRewrite
```

**Rewriting Speed:**
- Small binaries (<1MB): < 1 second
- Medium binaries (1-10MB): 1-5 seconds
- Large binaries (10-100MB): 5-30 seconds
- Very large binaries (>100MB): 30-120 seconds

Sources: [README.md:11-12]()

### Runtime Performance

E9Patch provides three rewriting modes with different performance/coverage trade-offs:

| Mode | Option | Performance | Robustness | Coverage | Best For |
|------|--------|-------------|------------|----------|----------|
| **Default** | (none) | ★★☆ | ★★★ | ★★☆ | General-purpose rewriting |
| **CFR** | `-CFR` | ★★★ | ★½☆ | ★★½ | Performance-critical applications |
| **100%** | `-100` | ☆☆☆ | ★★★ | ★★★ | Full coverage requirements |

**Performance Optimization Levels:**

```mermaid
graph LR
    O0["-O0<br/>No Optimization<br/>Debug Mode"]
    O1["-O1<br/>Conservative<br/>Safe Optimizations"]
    O2["-O2<br/>Default<br/>Balanced Performance"]
    O3["-O3<br/>Aggressive<br/>Maximum Performance"]
    Os["-Os<br/>Space<br/>Minimize Size"]
    
    O0 -->|Enable| O1
    O1 -->|Enable| O2
    O2 -->|Enable| O3
    O2 -->|Switch| Os
    
    O2Opts["O2 Optimizations:<br/>• Instruction batching (T0)<br/>• Register allocation<br/>• Jump punning (B2)<br/>• Eviction strategies (T2, T3)"]
    
    O2 -.-> O2Opts
```

**Runtime Overhead Sources:**
- **Instrumentation Execution**: Depends on user code
- **Trampoline Jumps**: 5-byte jumps add ~1-2 cycles
- **Batching (T0 Mode)**: Multiple instructions share one trampoline, reducing overhead
- **CFR Mode**: Eliminates many unnecessary trampolines, reducing overhead by 50-90%

Sources: [doc/e9tool-user-guide.md:77-141](), [README.md:12]()

---

## Programmability

E9Patch provides multiple ways to integrate binary rewriting into other projects and tools.

### Integration Methods

```mermaid
graph TB
    subgraph "Integration Methods"
        CLI["Command-Line Interface<br/>e9tool + e9patch<br/>Shell Scripts"]
        JSONRPC["JSON-RPC Protocol<br/>Direct e9patch API<br/>Custom Frontends"]
        Plugins["Plugin System<br/>.so Plugins<br/>C/C++ Extensions"]
    end
    
    subgraph "Use Cases"
        SimpleInst["Simple Instrumentation<br/>Print, Count, Trace"]
        CustomAnalysis["Custom Analysis<br/>Taint Tracking, CFI"]
        ToolIntegration["Tool Integration<br/>Fuzzers, Sanitizers"]
    end
    
    CLI --> SimpleInst
    CLI --> CustomAnalysis
    
    JSONRPC --> ToolIntegration
    JSONRPC --> CustomAnalysis
    
    Plugins --> CustomAnalysis
    Plugins --> ToolIntegration
```

### 1. Command-Line Interface

The simplest integration method uses the `e9tool` frontend with command-line options.

**Basic Usage Pattern:**
```bash
e9tool -M 'MATCH_EXPRESSION' -P 'PATCH_SPECIFICATION' binary
```

**Match Language Features:**
- Boolean expressions with operators: `and`, `or`, `not`, `==`, `!=`, `<`, `>`, etc.
- Instruction attributes: `addr`, `mnemonic`, `asm`, `size`, `bytes[]`, etc.
- Operand queries: `op[i]`, `src[i]`, `dst[i]`, `mem[i]`, `reg[i]`, `imm[i]`
- Control flow: `BB.*`, `F.*` (basic blocks and functions with `-CFR`)
- Regular expressions: `/pattern/`
- CSV integration: `NAME[i]` for external data

**Patch Language Features:**
- Builtin trampolines: `empty`, `print`, `trap`, `break`, `exit(N)`, `signal(N)`
- Call trampolines: `entry(arg1,arg2,...)@library`
- Position control: `before`, `replace`, `after`
- Conditional execution: `if entry(...) break`, `if entry(...) goto`

Sources: [doc/e9tool-user-guide.md:39-75](), [doc/e9tool-user-guide.md:223-821](), [src/e9tool/e9parser.cpp:1-395]()

### 2. JSON-RPC Protocol

For custom frontends or tool integration, E9Patch exposes a JSON-RPC interface.

**Message Types:**

| Message | Purpose | Example |
|---------|---------|---------|
| `binary` | Initialize binary | `{"method":"binary","params":{"filename":"a.out"}}` |
| `options` | Configure options | `{"method":"options","params":{"argv":["--mem-granularity=4096"]}}` |
| `reserve` | Reserve address space | `{"method":"reserve","params":{"address":0x400000,"length":4096}}` |
| `trampoline` | Define template | `{"method":"trampoline","params":{"name":"print","template":[...]}}` |
| `instruction` | Register instruction | `{"method":"instruction","params":{"address":0x401000,"length":5}}` |
| `patch` | Apply patch | `{"method":"patch","params":{"trampoline":"print","offset":100}}` |
| `emit` | Generate output | `{"method":"emit","params":{"filename":"a.out","format":"binary"}}` |

**Protocol Characteristics:**
- **Streaming**: Messages processed incrementally
- **Reverse Order**: Patches sent from highest to lowest offset
- **Stateful**: Backend maintains binary state across messages
- **Error Reporting**: JSON error responses with diagnostics

Sources: [doc/e9tool-user-guide.md:1-75]()

### 3. Plugin System

Plugins provide the most flexibility, allowing custom C/C++ code to integrate deeply with E9Tool.

**Plugin API Structure:**

```mermaid
graph TB
    subgraph "Plugin Lifecycle"
        Init["e9_plugin_init()<br/>Called once at startup<br/>Returns context"]
        Event["e9_plugin_event()<br/>Per-event callbacks<br/>BEFORE/AFTER hooks"]
        Match["e9_plugin_match()<br/>Custom matching logic<br/>Returns integer"]
        Patch["e9_plugin_patch()<br/>Custom patch generation<br/>Returns trampoline"]
        Fini["e9_plugin_fini()<br/>Called at shutdown<br/>Cleanup"]
    end
    
    Init --> Event
    Event --> Match
    Event --> Patch
    Patch --> Fini
    
    Context["Plugin Context<br/>Persistent state<br/>Shared across calls"]
    
    Init -.-> Context
    Event -.-> Context
    Match -.-> Context
    Patch -.-> Context
    Fini -.-> Context
```

**Plugin Capabilities:**
- Access to full instruction details via `InstrInfo *I`
- Custom matching logic beyond DSL capabilities
- Dynamic trampoline generation
- Shared state across plugin invocations
- Integration with external libraries

Sources: [doc/e9tool-user-guide.md:1-75](), [src/e9tool/e9action.h:34-48]()

---

## Call Trampolines and Instrumentation

Call trampolines enable users to execute custom code at instrumented locations.

### Call Trampoline Architecture

```mermaid
graph TB
    subgraph "Original Binary"
        OrigInstr["Original Instruction<br/>e.g., mov %rax, %rbx"]
    end
    
    subgraph "Patched Binary"
        Jump["Jump to Trampoline<br/>5-byte jmp"]
        TrampolineCode["Trampoline Code"]
        SaveState["1. Save CPU State<br/>push regs, flags"]
        PrepArgs["2. Prepare Arguments<br/>mov args to ABI regs"]
        CallUser["3. Call User Function<br/>call entry@library"]
        RestoreState["4. Restore CPU State<br/>pop regs, flags"]
        ExecOrig["5. Execute Original Instr<br/>Relocated if needed"]
        Return["6. Return to Next Instr"]
    end
    
    subgraph "User Instrumentation"
        UserCode["User Entry Function<br/>void entry(args...)"]
        CustomStdlib["Custom stdlib.c<br/>No libc dependency<br/>Direct syscalls"]
    end
    
    OrigInstr -.Replaced.-> Jump
    Jump --> TrampolineCode
    TrampolineCode --> SaveState
    SaveState --> PrepArgs
    PrepArgs --> CallUser
    CallUser --> UserCode
    UserCode --> CustomStdlib
    CallUser --> RestoreState
    RestoreState --> ExecOrig
    ExecOrig --> Return
```

**Argument Passing:**

E9Tool automatically extracts instruction metadata and passes it to user functions:

| Argument | Type | Description | Example |
|----------|------|-------------|---------|
| `addr` | `void *` | Instruction address | `0x401000` |
| `instr` | `const uint8_t *` | Instruction bytes | `{0x48, 0x89, 0xc3}` |
| `size` | `size_t` | Instruction size | `3` |
| `asm` | `const char *` | Assembly string | `"mov %rax, %rbx"` |
| `asm_len` | `size_t` | Assembly string length | `15` |
| `op[i]` | `const OpInfo *` | Operand info | `{type:REG, reg:RAX}` |
| `src[i]` | `const OpInfo *` | Source operand | Same as above |
| `dst[i]` | `const OpInfo *` | Dest operand | Same as above |
| `&mem[i]` | `void *` | Memory operand address | Runtime address |
| `state` | `const State *` | Full CPU state | All registers |

**ABI Support:**

| ABI | State Management | Performance | Use Case |
|-----|------------------|-------------|----------|
| `clean` | Full save/restore | Slower | General instrumentation |
| `naked` | No save/restore | Faster | Custom state management |

Sources: [doc/e9tool-user-guide.md:1-75](), [src/e9tool/e9tool.h:80-98]()

### Custom Standard Library

E9Patch includes a custom standard library that avoids libc dependencies, ensuring compatibility.

**Custom stdlib Features:**

```mermaid
graph LR
    subgraph "No-libc stdlib.c"
        Syscalls["System Calls<br/>open, read, write<br/>mmap, mprotect"]
        IO["I/O Functions<br/>printf, fprintf<br/>snprintf"]
        String["String Functions<br/>strlen, strcmp<br/>memcpy, memset"]
        Memory["Memory Functions<br/>malloc, free<br/>realloc"]
        Threading["Threading<br/>mutex, atomic<br/>TLS support"]
    end
    
    DirectSyscall["Direct Syscall Interface<br/>No libc interposition<br/>No initialization deps"]
    
    Syscalls --> DirectSyscall
    IO --> Syscalls
    String --> Syscalls
    Memory --> Syscalls
    Threading --> Syscalls
```

**Why No-libc?**
1. **Zero Dependencies**: Instrumented code doesn't require linking against libc
2. **No Initialization**: Avoids libc initialization order issues
3. **Transparency**: User code cannot interfere with target's libc state
4. **Compatibility**: Works with any libc version or alternative C libraries

Sources: [doc/e9tool-user-guide.md:1-75]()

---

## Cross-Platform Support

E9Patch supports both Linux ELF and Windows PE binary formats.

### Platform Support Matrix

```mermaid
graph TB
    subgraph "Linux ELF"
        ELF_DSO["Shared Objects<br/>.so files<br/>PIC/PIE code"]
        ELF_PIE["PIE Executables<br/>Position Independent<br/>ASLR compatible"]
        ELF_EXE["Static Executables<br/>Fixed addresses<br/>Non-PIE"]
    end
    
    subgraph "Windows PE"
        PE_DLL["Dynamic Libraries<br/>.dll files<br/>Relocatable"]
        PE_EXE["Executables<br/>.exe files<br/>Fixed/Relocatable"]
    end
    
    subgraph "Common Features"
        Stripped["Stripped Binaries<br/>No symbol table"]
        Debug["Debug Binaries<br/>DWARF/PDB info"]
        Intel_CET["Intel CET<br/>IBT + Shadow Stack"]
    end
    
    E9Patch["E9Patch System"]
    
    E9Patch --> ELF_DSO
    E9Patch --> ELF_PIE
    E9Patch --> ELF_EXE
    E9Patch --> PE_DLL
    E9Patch --> PE_EXE
    
    E9Patch --> Stripped
    E9Patch --> Debug
    E9Patch --> Intel_CET
```

**Format-Specific Handlers:**

| Component | ELF Implementation | PE Implementation |
|-----------|-------------------|-------------------|
| Parser | `parseELF()` | `parsePE()` |
| Section Handling | `.text`, `.data`, `.bss`, etc. | `.text`, `.data`, `.rdata`, etc. |
| Relocation | GOT/PLT handling | Import Address Table (IAT) |
| Loader | `e9loader_elf.cpp` | `e9loader_pe.cpp` |
| Entry Point | `e_entry` | `AddressOfEntryPoint` |
| Dynamic Linking | `.dynamic` section | Import Directory |

**Intel CET Support:**

E9Patch respects Intel Control-flow Enforcement Technology (CET) properties:
- **IBT (Indirect Branch Tracking)**: Ensures trampolines are valid branch targets
- **Shadow Stack**: Maintains shadow stack integrity across instrumentation

Sources: [src/e9tool/e9tool.h:60-67](), [src/e9tool/e9elf.h:17-38]()

---

## Patching Tactics

E9Patch implements seven patching tactics that provide fallback strategies for different instruction sizes and contexts.

### Tactic Hierarchy

```mermaid
graph TB
    TryTactic["Try Patching Tactics"]
    
    T0["T0: Batch Instructions<br/>Multiple instrs → 1 trampoline<br/>Requires: Not jump targets<br/>Most efficient"]
    
    B1["B1: Replace with Jump<br/>Direct 5-byte jump<br/>Requires: size >= 5 bytes<br/>Very efficient"]
    
    B2["B2: Punned Jump<br/>Overlapping jump encoding<br/>Requires: size < 5 bytes<br/>Moderately efficient"]
    
    T1["T1: Add Prefix to Enable Punning<br/>Add REX prefix<br/>Requires: size == 4 bytes<br/>Moderately efficient"]
    
    T2["T2: Evict Successor<br/>Evict following instr<br/>Requires: successor evictable<br/>Less efficient"]
    
    T3["T3: Evict Neighbor<br/>Evict preceding instr<br/>Requires: neighbor evictable<br/>Less efficient"]
    
    B0["B0: Trap Instruction<br/>Illegal opcode + SIGILL<br/>Always succeeds (100% mode)<br/>Least efficient"]
    
    Success["Patch Applied"]
    
    TryTactic --> T0
    T0 -->|Success| Success
    T0 -->|Fail| B1
    B1 -->|Success| Success
    B1 -->|Fail| B2
    B2 -->|Success| Success
    B2 -->|Fail| T1
    T1 -->|Success| Success
    T1 -->|Fail| T2
    T2 -->|Success| Success
    T2 -->|Fail| T3
    T3 -->|Success| Success
    T3 -->|Fail| B0
    B0 --> Success
```

**Tactic Characteristics:**

| Tactic | Success Rate | Performance | Prerequisites |
|--------|-------------|-------------|---------------|
| T0 | ~30% | ★★★★★ | Not jump target, allows batching |
| B1 | ~60% | ★★★★☆ | Instruction size >= 5 bytes |
| B2 | ~80% | ★★★☆☆ | Allows jump punning |
| T1 | ~85% | ★★★☆☆ | Size == 4, can add prefix |
| T2 | ~92% | ★★☆☆☆ | Successor is evictable |
| T3 | ~96% | ★★☆☆☆ | Predecessor is evictable |
| B0 | 100% | ★☆☆☆☆ | 100% mode enabled |

**Default vs CFR vs 100% Mode:**

- **Default Mode**: Uses T0→B1→B2→T1→T2→T3 (no B0)
- **CFR Mode**: More T0 opportunities due to better control flow knowledge
- **100% Mode**: Adds B0 as last resort, guarantees 100% coverage

Sources: [doc/e9tool-user-guide.md:103-188]()

---

## Advanced Features

### Control Flow Recovery (CFR)

When enabled with `-CFR`, E9Tool performs heuristic-based control flow analysis:

**CFR Analysis Outputs:**
- **Targets**: Addresses of jump/call destinations
- **Basic Blocks**: Single-entry, single-exit instruction sequences
- **Functions**: Groups of basic blocks with function entry points

**CFR Benefits:**
- More efficient batching (T0 tactic)
- Higher patching coverage
- Faster rewriting
- Instruction-level attributes: `BB.*`, `F.*`

**CFR Limitations:**
- Heuristic-based, may be incomplete
- Can produce incorrect results on obfuscated code
- Not suitable for safety-critical applications

Sources: [doc/e9tool-user-guide.md:143-161]()

### Compression

E9Patch supports compression levels 0-9 to control output file size:

**Compression Trade-offs:**

| Level | File Size | Memory Mappings | Use Case |
|-------|-----------|-----------------|----------|
| 0 | Largest | Fewest | Development, debugging |
| 5 | Medium | Medium | Balanced |
| 9 | Smallest | Most (1000s) | Production, distribution |

Higher compression uses more `mmap()` calls to map original pages into the patched binary, reducing file size but increasing runtime initialization time.

Sources: [doc/e9tool-user-guide.md:90-101]()

### CSV Integration

E9Tool can match against external data stored in CSV files:

**Example CSV (`data.csv`):**
```
0x400100,1,"Monday",0xaaa
0x400105,2,"Tuesday",0xbbb
0x40010a,3,"Wednesday",0xccc
```

**Matching Against CSV:**
```bash
e9tool -M 'data[1] == 2' -P print binary
```

This enables integration with external binary analysis tools (IDA Pro, Binary Ninja, angr, etc.).

Sources: [doc/e9tool-user-guide.md:700-726]()

---

## Summary

E9Patch's key features make it a production-ready binary rewriting system:

1. **Scalability**: Handles binaries from 1KB to 100MB+ through efficient algorithms and streaming protocol
2. **Compatibility**: Drop-in replacement with zero additional dependencies via custom stdlib
3. **Performance**: Sub-minute rewriting and low runtime overhead through intelligent tactics
4. **Programmability**: Three integration methods (CLI, JSON-RPC, Plugins) for different use cases
5. **Cross-Platform**: Unified architecture supporting both Linux ELF and Windows PE formats

These features are implemented through a sophisticated frontend-backend architecture with multiple patching tactics, an embedded loader system, and a flexible instrumentation framework.

Sources: [README.md:1-176](), [doc/e9tool-user-guide.md:1-75](), [src/e9tool/e9tool.h:1-68]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



This page provides a high-level overview of E9Patch's system architecture, describing the core components, their interactions, and the data flow during binary rewriting. E9Patch follows a frontend-backend architecture where analysis and transformation are separated, communicating via JSON-RPC.

For details about specific subsystems:
- Frontend analysis and matching: see [E9Tool Frontend](#3)
- Backend transformation mechanics: see [E9Patch Backend](#4)
- Instrumentation code development: see [Instrumentation](#5)

---

## Component Architecture

E9Patch consists of three primary architectural components that operate in sequence:

### E9Tool Frontend

The frontend component (`e9tool`) performs binary analysis and instruction matching. It is responsible for:
- Disassembling the target binary using the Zydis library
- Identifying instructions that match user-specified patterns
- Generating trampoline metadata for matched instructions
- Communicating patch specifications to the backend via JSON-RPC

The frontend is implemented primarily in [src/e9tool/e9tool.cpp]() and [src/e9tool/e9frontend.cpp]().

### E9Patch Backend

The backend component (`e9patch`) applies patches to the binary using sophisticated tactics. It handles:
- Receiving JSON-RPC messages specifying what to patch and how
- Allocating virtual address space for trampolines
- Applying patching tactics (B0, B1, B2, T0, T1, T2, T3)
- Emitting the rewritten binary with embedded loader

The backend is implemented in [src/e9patch/e9patch.cpp]() and [src/e9patch/e9api.cpp]().

### Runtime Loader

The loader is embedded into the patched binary and executes during program initialization. It:
- Maps trampoline code into memory
- Sets up trap handlers (for B0 tactic)
- Initializes instrumentation code
- Transfers control to the original program entry point

The loader source is in `src/e9patch/e9loader.cpp`, which is compiled and embedded as byte arrays into E9Patch.

**Component Diagram with Key Classes**

```mermaid
graph TB
    subgraph "E9Tool Frontend Process"
        E9ToolMain["e9tool main()<br/>(e9tool.cpp:694)"]
        BinaryParse["parseBinary()<br/>(e9frontend.cpp:885)"]
        DisasmEngine["Zydis Disassembler<br/>(ZydisDecoder)"]
        MatchEngine["Match Evaluation<br/>matchEval()"]
        MetaGen["Metadata Generation<br/>(e9metadata.cpp)"]
        MsgSend["JSON-RPC Sender<br/>sendMessageHeader()"]
        
        E9ToolMain --> BinaryParse
        BinaryParse --> DisasmEngine
        E9ToolMain --> MatchEngine
        E9ToolMain --> MetaGen
        MetaGen --> MsgSend
    end
    
    subgraph "E9Patch Backend Process"
        E9PatchMain["e9patch main()<br/>(e9patch.cpp)"]
        JSONParser["parseMessage()<br/>(e9json.cpp)"]
        PatchQueue["PatchQueue<br/>(e9patch.h:524)"]
        TacticsEngine["patch()<br/>(e9tactics.cpp)"]
        Allocator["Allocator<br/>(e9alloc.cpp)"]
        Emitter["emitBinary()<br/>(e9emit.cpp)"]
        
        E9PatchMain --> JSONParser
        JSONParser --> PatchQueue
        PatchQueue --> TacticsEngine
        TacticsEngine --> Allocator
        E9PatchMain --> Emitter
    end
    
    subgraph "Embedded Components"
        LoaderELF["e9loader_elf<br/>(e9loader.cpp)"]
        LoaderPE["e9loader_pe<br/>(e9loader.cpp)"]
        CustomStdlib["stdlib.c<br/>(examples/stdlib.c)"]
    end
    
    MsgSend -->|"JSON-RPC<br/>via pipe"| JSONParser
    Emitter -->|embeds| LoaderELF
    Emitter -->|embeds| LoaderPE
    
    style E9ToolMain fill:#f9f9f9
    style E9PatchMain fill:#f9f9f9
    style LoaderELF fill:#f9f9f9
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9tool/e9frontend.cpp:885-1600](), [src/e9patch/e9patch.cpp](), [src/e9patch/e9api.cpp](), [src/e9patch/e9patch.h:524]()

---

## JSON-RPC Communication Protocol

E9Tool and E9Patch communicate via JSON-RPC 2.0 messages over a pipe. The protocol defines a strict message ordering that enables the backend to reconstruct the binary's structure without performing its own analysis.

### Message Types and Flow

```mermaid
sequenceDiagram
    participant E9Tool
    participant Pipe
    participant E9Patch
    
    Note over E9Tool,E9Patch: Phase 1: Initialization
    E9Tool->>Pipe: binary message<br/>{filename, mode}
    Pipe->>E9Patch: parseBinary()
    E9Patch-->>Pipe: ACK
    
    E9Tool->>Pipe: options message<br/>{argv[]}
    Pipe->>E9Patch: parseOptions()
    
    E9Tool->>Pipe: reserve messages<br/>{address, length, ...}
    Pipe->>E9Patch: allocate reserved space
    
    Note over E9Tool,E9Patch: Phase 2: Template Definition
    E9Tool->>Pipe: trampoline messages<br/>{name, template[]}
    Pipe->>E9Patch: parseTrampoline()
    Note right of E9Patch: Store in Binary.Ts<br/>TrampolineSet
    
    Note over E9Tool,E9Patch: Phase 3: Instruction Registration
    loop For nearby instructions
        E9Tool->>Pipe: instruction message<br/>{address, length, offset}
        Pipe->>E9Patch: parseInstruction()
        Note right of E9Patch: Create Instr objects<br/>Store in Binary.Is
    end
    
    Note over E9Tool,E9Patch: Phase 4: Patching (REVERSE ORDER)
    loop From highest to lowest address
        E9Tool->>Pipe: patch message<br/>{offset, trampoline, metadata}
        Pipe->>E9Patch: parsePatch()
        Note right of E9Patch: Apply tactics:<br/>T0→B1→B2→T1→T2→T3→B0
    end
    
    Note over E9Tool,E9Patch: Phase 5: Emission
    E9Tool->>Pipe: emit message<br/>{filename, format}
    Pipe->>E9Patch: emitBinary()
    E9Patch-->>E9Tool: Exit with status
```

**Sources:** [src/e9tool/e9frontend.cpp:133-357](), [src/e9patch/e9api.cpp:129-815](), [doc/e9patch-programming-guide.md:129-397]()

### Key Protocol Characteristics

| Aspect | Description |
|--------|-------------|
| **Ordering** | Messages must be sent in reverse address order for patches |
| **Format** | JSON-RPC 2.0 with hexadecimal string extension |
| **Transport** | Unix pipe (stdin of E9Patch process) |
| **Synchronization** | Backend processes messages incrementally |
| **ID Assignment** | Sequential message IDs starting from 0 |

The reverse ordering requirement [src/e9patch/e9api.cpp:59-61]() is critical: patches at higher addresses are applied first, allowing the backend to accurately calculate relative offsets for patches at lower addresses.

**Sources:** [src/e9tool/e9frontend.cpp:133-180](), [src/e9patch/e9api.cpp:56-126]()

---

## Core Data Structures

### Binary Representation

The `Binary` struct [src/e9patch/e9patch.h:524-572]() is the central data structure representing the binary being rewritten:

```mermaid
classDiagram
    class Binary {
        +const char* filename
        +size_t size
        +Mode mode
        +bool pic
        +InstrSet Is
        +TrampolineSet Ts
        +EntrySet Es
        +Allocator allocator
        +PatchQueue Q
        +original.bytes
        +patched.bytes
        +patched.state
    }
    
    class InstrSet {
        +Instr* lb
        +Instr* ub
        +find(offset)
        +lower_bound(offset)
    }
    
    class Instr {
        +offset: size_t
        +addr: intptr_t
        +size: size_t
        +pcrel32_idx: size_t
        +is_patched: bool
        +metadata: Metadata*
        +T: Trampoline*
        +getOrig()
        +getPatch()
        +getState()
    }
    
    class Trampoline {
        +prot: int
        +num_entries: unsigned
        +entries: Entry[]
    }
    
    class Entry {
        +kind: EntryKind
        +length: unsigned
        +bytes: uint8_t*
        +macro: char*
        +label: char*
    }
    
    class Allocator {
        +tree: Tree
        +begin()
        +find(addr)
    }
    
    class Alloc {
        +lb: intptr_t
        +ub: intptr_t
        +I: Instr*
        +T: Trampoline*
        +entry: unsigned
    }
    
    Binary --> InstrSet
    Binary --> Allocator
    InstrSet --> Instr
    Instr --> Trampoline
    Instr --> Metadata
    Trampoline --> Entry
    Allocator --> Alloc
    Alloc --> Instr
    Alloc --> Trampoline
```

**Key Data Structure Relationships:**

- `Binary.Is` (InstrSet): Ordered collection of all instructions [src/e9patch/e9patch.h:559]()
- `Binary.Ts` (TrampolineSet): Map of trampoline names to templates [src/e9patch/e9patch.h:560]()
- `Binary.allocator` (Allocator): Manages virtual address space via interval tree [src/e9patch/e9patch.h:564]()
- `Binary.Q` (PatchQueue): Instructions queued for patching [src/e9patch/e9patch.h:557]()

**Sources:** [src/e9patch/e9patch.h:259-315](), [src/e9patch/e9patch.h:320-331](), [src/e9patch/e9patch.h:217-223](), [src/e9patch/e9patch.h:524-572]()

### Instruction State Machine

Each instruction byte has an associated state [src/e9patch/e9patch.h:47-53]():

```
STATE_UNKNOWN (0x0)
    ↓
STATE_INSTRUCTION (0x1) ← Initial state after disassembly
    ↓
STATE_QUEUED (0x5) ← Queued for patching
    ↓
STATE_PATCHED (0x2) ← Successfully patched
    ↓
STATE_FREE (0x3) ← Made available for reuse
```

The state array `Binary.patched.state` [src/e9patch/e9patch.h:552]() tracks the state of every byte in the binary, enabling the tactics engine to determine what memory is safe to use.

**Sources:** [src/e9patch/e9patch.h:45-53](), [src/e9patch/e9patch.h:550-554]()

---

## Binary Rewriting Workflow

The complete workflow from input binary to patched output follows these phases:

```mermaid
flowchart TD
    Input["Input Binary<br/>(ELF/PE)"]
    
    subgraph "E9Tool: Analysis Phase"
        Parse["parseBinary()<br/>Load & Parse"]
        Disasm["Disassemble<br/>(Zydis)"]
        CFR["Control Flow Recovery<br/>(Optional)"]
        Match["Match Evaluation<br/>matchEval()"]
    end
    
    subgraph "E9Tool: Code Generation"
        GenMeta["Generate Metadata<br/>sendMetadata()"]
        GenTramp["Build Trampolines<br/>sendTrampoline()"]
        SendPatch["Send Patches<br/>sendPatchMessage()"]
    end
    
    subgraph "E9Patch: Transformation"
        RecvMsg["Receive Messages<br/>parseMessage()"]
        QueuePatch["Queue Patches<br/>PatchQueue"]
        ApplyTactic["Apply Tactics<br/>patch()"]
        Allocate["Allocate Memory<br/>allocate()"]
    end
    
    subgraph "E9Patch: Emission"
        BuildMapping["Build Mappings<br/>buildMappings()"]
        OptimizeMapping["Optimize<br/>optimizeMappings()"]
        EmbedLoader["Embed Loader<br/>emitLoader()"]
        EmitBinary["Write Output<br/>emitBinary()"]
    end
    
    Output["Patched Binary"]
    
    Input --> Parse
    Parse --> Disasm
    Disasm --> CFR
    CFR --> Match
    Match --> GenMeta
    GenMeta --> GenTramp
    GenTramp --> SendPatch
    
    SendPatch -->|"JSON-RPC"| RecvMsg
    RecvMsg --> QueuePatch
    QueuePatch --> ApplyTactic
    ApplyTactic --> Allocate
    
    Allocate --> BuildMapping
    BuildMapping --> OptimizeMapping
    OptimizeMapping --> EmbedLoader
    EmbedLoader --> EmitBinary
    
    EmitBinary --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9patch/e9api.cpp:56-815](), [src/e9patch/e9tactics.cpp:652-900]()

### Patching Tactics Fallback Chain

E9Patch employs a sophisticated fallback mechanism where tactics are tried in order from most efficient to least efficient:

| Tactic | Description | Precondition | Location |
|--------|-------------|--------------|----------|
| **T0** | Batch multiple instructions | Instructions form contiguous group | [e9tactics.cpp:619-651]() |
| **B1** | Direct jump (size ≥ 5 bytes) | `instr.size >= 5` | [e9tactics.cpp:452-464]() |
| **B2** | Punned jump (size < 5 bytes) | `instr.size < 5`, free bytes available | [e9tactics.cpp:469-480]() |
| **T1** | Prefixed punned jump | Can add prefixes | [e9tactics.cpp:497-518]() |
| **T2** | Evict successor instruction | Successor can be evicted | [e9tactics.cpp:523-557]() |
| **T3** | Evict neighbor instruction | Neighbor can be evicted | [e9tactics.cpp:562-613]() |
| **B0** | Trap instruction (SIGILL) | Last resort, requires handler | [e9tactics.cpp:436-447]() |

The tactics engine [src/e9patch/e9tactics.cpp:652-900]() tries each tactic in sequence until one succeeds or all fail.

**Sources:** [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:652-900]()

---

## Memory Allocation Architecture

E9Patch uses an interval tree-based allocator [src/e9patch/e9alloc.cpp]() to manage virtual address space for trampolines:

```mermaid
graph TB
    subgraph "Virtual Address Space"
        VA1["Region 1<br/>Trampoline A"]
        VA2["Region 2<br/>Trampoline B"]
        VA3["Region 3<br/>Reserved"]
    end
    
    subgraph "Allocator (e9alloc.cpp)"
        Tree["Interval Tree<br/>Tree.root"]
        Node1["Node<br/>{lb, ub, Alloc*}"]
        Node2["Node<br/>{lb, ub, Alloc*}"]
        Node3["Node<br/>{lb, ub, Alloc*}"]
        
        Tree --> Node1
        Tree --> Node2
        Tree --> Node3
    end
    
    subgraph "Allocation Constraints"
        Bounds["Bounds<br/>{lb, ub}"]
        JumpRange["32-bit Jump Range<br/>±2GB"]
        PICConstraint["PIC Constraints<br/>PC-relative addressing"]
        UserBounds["User Bounds<br/>--mem-lb, --mem-ub"]
        
        Bounds --> JumpRange
        Bounds --> PICConstraint
        Bounds --> UserBounds
    end
    
    subgraph "Physical Layout (e9mapping.cpp)"
        Mapping1["Mapping<br/>{base, size, offset}"]
        Mapping2["Mapping<br/>{base, size, offset}"]
        PhysPage["Physical Pages<br/>in Output File"]
        
        Mapping1 --> PhysPage
        Mapping2 --> PhysPage
    end
    
    VA1 -.maps to.-> Node1
    VA2 -.maps to.-> Node2
    VA3 -.maps to.-> Node3
    
    Node1 --> Bounds
    
    Node1 -.physical.-> Mapping1
    Node2 -.physical.-> Mapping2
```

**Allocation Process:**

1. **Calculate Bounds** [src/e9patch/e9tactics.cpp:182-269](): Determine valid address range based on:
   - Jump instruction offset constraints (32-bit relative)
   - Position-independent code (PIC) requirements
   - User-specified bounds (`option_mem_lb`, `option_mem_ub`)

2. **Search Interval Tree** [src/e9patch/e9alloc.cpp](): Find free address space within bounds

3. **Allocate & Insert** [src/e9patch/e9alloc.cpp:allocate()](): Create `Alloc` object and insert into tree

4. **Build Physical Mappings** [src/e9patch/e9mapping.cpp:292-318](): Group virtual allocations into physical pages

5. **Optimize Mappings** [src/e9patch/e9mapping.cpp:600-800](): Merge compatible mappings to reduce file size

**Sources:** [src/e9patch/e9alloc.cpp](), [src/e9patch/e9tactics.cpp:182-269](), [src/e9patch/e9mapping.cpp:292-318]()

---

## Integration Methods

E9Patch provides three primary integration methods, each with different trade-offs:

### 1. Call Trampolines (High-Level)

Users write instrumentation in C/C++, compile with `e9compile.sh`, and specify via command line:

```bash
./e9tool -M 'asm=/j.*/' -P 'entry()@counter' xterm
```

Implementation: [src/e9tool/e9tool.cpp:824-850](), [examples/]()

### 2. JSON-RPC Interface (Low-Level)

Direct JSON-RPC communication with E9Patch backend for maximum control:

- **Message Construction**: [src/e9tool/e9frontend.cpp:133-357]()
- **Message Parsing**: [src/e9patch/e9json.cpp]()
- **Protocol Spec**: [doc/e9patch-programming-guide.md:129-397]()

### 3. Plugin API (Extension)

Implement custom matching/code generation logic as shared libraries:

- **Plugin Loading**: [src/e9tool/e9tool.cpp:166-222]()
- **Plugin Context**: [src/e9tool/e9plugin.h]()
- **Lifecycle Hooks**: `e9_plugin_init()`, `e9_plugin_match()`, `e9_plugin_code()`, etc.

For detailed information on each method, see [Integration Methods](#2.3).

**Sources:** [src/e9tool/e9tool.cpp:166-222](), [doc/e9patch-programming-guide.md:12-127]()

---

## Process Lifecycle

The complete E9Patch process lifecycle:

```mermaid
stateDiagram-v2
    [*] --> E9ToolStart: User invokes e9tool
    
    E9ToolStart --> ParseArgs: Parse command line
    ParseArgs --> LoadPlugins: Load plugins
    LoadPlugins --> SpawnBackend: Fork e9patch
    
    SpawnBackend --> SendBinary: Send binary message
    SendBinary --> SendOptions: Send options
    SendOptions --> SendReserve: Send reserves
    SendReserve --> SendTrampoline: Send trampolines
    
    SendTrampoline --> DisassembleLoop: Disassemble binary
    DisassembleLoop --> MatchLoop: Match instructions
    MatchLoop --> SendInstr: Send instruction msgs
    SendInstr --> SendPatch: Send patch msgs
    
    state SendPatch {
        [*] --> HighestAddr
        HighestAddr --> NextAddr: Descending order
        NextAddr --> LowestAddr
        LowestAddr --> [*]
    }
    
    SendPatch --> SendEmit: Send emit message
    SendEmit --> WaitBackend: Wait for backend
    
    state "E9Patch Backend" as Backend {
        [*] --> ParseMsg: Parse message
        ParseMsg --> QueueOrApply: Queue or apply?
        QueueOrApply --> ApplyTactics: Apply
        ApplyTactics --> BuildLoader: Build loader
        BuildLoader --> EmitFile: Emit binary
        EmitFile --> [*]
    }
    
    WaitBackend --> Backend
    Backend --> [*]
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9patch/e9patch.cpp]()

---

# Page: Frontend-Backend Architecture

# Frontend-Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9json.cpp](src/e9patch/e9json.cpp)
- [src/e9patch/e9json.h](src/e9patch/e9json.h)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



## Purpose and Scope

This document describes the separation between E9Tool (the frontend) and E9Patch (the backend) in the E9Patch binary rewriting system. It covers their respective responsibilities, the JSON-RPC communication protocol that connects them, and the rationale for this architectural split.

For information about the complete binary rewriting workflow, see [Binary Rewriting Workflow](#2.2). For details on integration methods, see [Integration Methods](#2.3).

## Architectural Overview

E9Patch employs a clean separation between frontend and backend processes, communicating via a unidirectional JSON-RPC protocol over a Unix pipe. The frontend performs analysis and orchestration, while the backend handles binary transformation and emission.

### Component Responsibilities

```mermaid
graph TB
    subgraph "E9Tool Frontend Process"
        E9Tool["e9tool binary<br/>(src/e9tool/e9tool.cpp)"]
        Disasm["Zydis Disassembler<br/>x86_64 Decoding"]
        Match["Match Evaluator<br/>(e9parser.cpp)"]
        CFR["Control Flow Recovery<br/>(e9cfg.cpp)"]
        MetaGen["Metadata Generator<br/>(e9metadata.cpp)"]
        Plugin["Plugin System<br/>(e9plugin.h)"]
    end
    
    subgraph "JSON-RPC Stream"
        Pipe["Unix Pipe<br/>stdout -> stdin"]
    end
    
    subgraph "E9Patch Backend Process"
        E9Patch["e9patch binary<br/>(src/e9patch/e9patch.cpp)"]
        JSONParser["Message Parser<br/>(e9json.cpp)"]
        Queue["Patch Queue<br/>(PatchQueue)"]
        Tactics["Tactics Engine<br/>(e9tactics.cpp)"]
        Alloc["Interval Allocator<br/>(e9alloc.cpp)"]
        Emit["Binary Emitter<br/>(e9elf.cpp, e9pe.cpp)"]
    end
    
    E9Tool --> Disasm
    E9Tool --> Match
    E9Tool --> CFR
    E9Tool --> MetaGen
    E9Tool --> Plugin
    
    E9Tool --> Pipe
    Pipe --> E9Patch
    
    E9Patch --> JSONParser
    JSONParser --> Queue
    Queue --> Tactics
    Tactics --> Alloc
    Tactics --> Emit
```

**Sources:** [src/e9tool/e9tool.cpp:101-136](), [src/e9patch/e9patch.cpp:1-100](), [src/e9patch/e9api.cpp:41-52]()

### Process Communication

| Aspect | Details |
|--------|---------|
| **Communication Method** | Unix pipe (`pipe()` syscall) |
| **Protocol** | JSON-RPC 2.0 (custom parser) |
| **Direction** | Unidirectional (frontend → backend) |
| **Process Spawning** | Frontend spawns backend via `fork()` + `execvp()` |
| **Stream Handling** | Backend reads from `stdin`, frontend writes to `stdout` |

**Sources:** [src/e9tool/e9tool.cpp:101-136]()

## E9Tool Frontend

### Core Responsibilities

The frontend process (`e9tool`) performs all binary analysis and orchestrates the rewriting process. It operates as the "brain" of the system.

```mermaid
graph LR
    Input["Input Binary<br/>(ELF/PE)"]
    
    subgraph "Frontend Pipeline"
        Parse["Binary Parser<br/>parseELF/parsePE"]
        Disasm["Disassembly<br/>getInstrInfo"]
        CFRAnalysis["CFR Analysis<br/>buildTargets<br/>buildBBs<br/>buildFuncs"]
        MatchEval["Match Evaluation<br/>matchEval"]
        CodeGen["Code Generation<br/>sendMetadata"]
    end
    
    Output["JSON-RPC<br/>Messages"]
    
    Input --> Parse
    Parse --> Disasm
    Disasm --> CFRAnalysis
    CFRAnalysis --> MatchEval
    MatchEval --> CodeGen
    CodeGen --> Output
```

**Sources:** [src/e9tool/e9tool.cpp:694-1800](), [src/e9tool/e9frontend.cpp:885-1463]()

### Key Components

#### Binary Analysis

The frontend uses the Zydis disassembler for x86-64 instruction decoding:

| Component | File | Key Functions |
|-----------|------|---------------|
| **ELF Parser** | `e9elf.h` | `parseELF()`, `parseELFSection()` |
| **PE Parser** | `e9pe.h` | `parsePE()`, `parsePESection()` |
| **Disassembler** | Zydis library | `ZydisDecoderDecodeBuffer()` |
| **Instruction Info** | `e9x86_64.h` | `getInstrInfo()`, `getInstrString()` |

**Sources:** [src/e9tool/e9frontend.cpp:885-1007]()

#### Matching System

The frontend evaluates user-specified match expressions against each instruction:

```mermaid
graph TD
    Rules["Match Rules<br/>-M expression"]
    
    subgraph "Matching Engine"
        ParseDSL["Parse DSL<br/>parseMatch()"]
        BuildTree["Build AST<br/>MatchExpr tree"]
        Evaluate["Evaluate<br/>matchEval()"]
        Cache["Result Cache<br/>MatchingCache"]
    end
    
    Instrs["Instruction<br/>Stream"]
    Actions["Matched<br/>Actions"]
    
    Rules --> ParseDSL
    ParseDSL --> BuildTree
    Instrs --> Evaluate
    BuildTree --> Evaluate
    Evaluate --> Cache
    Cache --> Actions
```

**Sources:** [src/e9tool/e9tool.cpp:458-509](), [src/e9tool/e9parser.h:1-50]()

#### Metadata Generation

For each matched instruction, the frontend generates metadata describing how to invoke instrumentation:

| Metadata Type | Description | Generator Function |
|---------------|-------------|-------------------|
| **Register State** | Save/restore register values | `sendSaveRegToStack()` |
| **Memory Operands** | Load memory operand addresses | `sendLoadFromMemOpToR64()` |
| **Arguments** | Pass arguments to instrumentation | `sendLoadValueMetadata()` |
| **Call Setup** | ABI-compliant function calls | `sendMetadata()` |

**Sources:** [src/e9tool/e9metadata.cpp:1-3000]()

### Frontend Data Structures

```mermaid
classDiagram
    class Backend {
        +FILE* out
        +pid_t pid
    }
    
    class ELF {
        +filename: char*
        +base: intptr_t
        +size: size_t
        +type: BinaryType
        +pic: bool
    }
    
    class Instr {
        +offset: size_t
        +addr: intptr_t
        +size: size_t
        +pcrel32_idx: size_t
        +target: bool
    }
    
    class Action {
        +match: MatchExpr*
        +patch: vector~Patch*~
    }
    
    class MatchExpr {
        +op: MatchOp
        +lhs: MatchExpr*
        +rhs: MatchExpr*
    }
    
    class Patch {
        +kind: PatchKind
        +name: char*
        +pos: Position
    }
    
    Backend --> ELF: processes
    ELF --> Instr: contains
    Action --> MatchExpr: evaluates
    Action --> Patch: applies
```

**Sources:** [src/e9tool/e9tool.cpp:71-96](), [src/e9tool/e9action.h:1-100]()

## E9Patch Backend

### Core Responsibilities

The backend process (`e9patch`) receives JSON-RPC messages and performs all binary modifications, memory allocation, and file emission.

```mermaid
graph TB
    Input["JSON-RPC<br/>stdin"]
    
    subgraph "Backend Pipeline"
        Parse["Parse Messages<br/>getMessage()"]
        Queue["Queue Patches<br/>PatchQueue"]
        Apply["Apply Tactics<br/>patch()"]
        Allocate["Allocate Memory<br/>allocate()"]
        Optimize["Optimize Layout<br/>buildMappings()"]
        Emit["Emit Binary<br/>emitElf/emitPE"]
    end
    
    Output["Rewritten<br/>Binary"]
    
    Input --> Parse
    Parse --> Queue
    Queue --> Apply
    Apply --> Allocate
    Allocate --> Optimize
    Optimize --> Emit
    Emit --> Output
```

**Sources:** [src/e9patch/e9patch.cpp:1-700](), [src/e9patch/e9api.cpp:54-449]()

### Key Components

#### JSON-RPC Parser

The backend implements a custom JSON-RPC parser optimized for speed:

```mermaid
graph LR
    Stream["stdin Stream"]
    
    subgraph "Parser Components"
        Lexer["Lexer<br/>peekToken()<br/>getToken()"]
        Parser["Parser<br/>parseMessage()"]
        Validator["Validator<br/>Parameter checks"]
    end
    
    Messages["Message<br/>Structures"]
    
    Stream --> Lexer
    Lexer --> Parser
    Parser --> Validator
    Validator --> Messages
```

| Message Type | Handler Function | Key Parameters |
|--------------|------------------|----------------|
| `binary` | `parseBinary()` | filename, mode, version |
| `options` | `parseOptions()` | argv[] |
| `reserve` | `parseReserve()` | address, length, bytes |
| `trampoline` | `parseTrampoline()` | name, template[] |
| `instruction` | `parseInstruction()` | address, length, offset |
| `patch` | `parsePatch()` | offset, trampoline, metadata |
| `emit` | `parseEmit()` | filename, format |

**Sources:** [src/e9patch/e9json.cpp:1-1300](), [src/e9patch/e9api.cpp:129-449]()

#### Patching Tactics

The backend applies seven tactics in fallback order to patch each instruction:

```mermaid
graph TD
    Start["Instruction<br/>to Patch"]
    
    T0{"T0: Batch<br/>Eligible?"}
    B1{"B1: Direct Jump<br/>size >= 5?"}
    B2{"B2: Punned Jump<br/>overlap ok?"}
    T1{"T1: Prefix Jump<br/>prefix available?"}
    T2{"T2: Evict Succ<br/>successor free?"}
    T3{"T3: Evict Neighbor<br/>neighbor free?"}
    B0["B0: Trap<br/>SIGILL handler"]
    
    Success["Patch<br/>Applied"]
    
    Start --> T0
    T0 -->|No| B1
    T0 -->|Yes| Success
    B1 -->|No| B2
    B1 -->|Yes| Success
    B2 -->|No| T1
    B2 -->|Yes| Success
    T1 -->|No| T2
    T1 -->|Yes| Success
    T2 -->|No| T3
    T2 -->|Yes| Success
    T3 -->|No| B0
    T3 -->|Yes| Success
    B0 --> Success
```

| Tactic | Description | Condition | Statistics |
|--------|-------------|-----------|------------|
| **T0** | Batch consecutive instructions | Not jump targets | `stat_num_T0` |
| **B1** | Replace with 5-byte `jmpq` | `size >= 5` | `stat_num_B1` |
| **B2** | Punned jump (partial overlap) | Partial overlap safe | `stat_num_B2` |
| **T1** | Add prefix to enable B2 | Prefix space available | `stat_num_T1` |
| **T2** | Evict successor instruction | Successor can be evicted | `stat_num_T2` |
| **T3** | Evict neighbor instruction | Neighbor can be evicted | `stat_num_T3` |
| **B0** | Trap instruction (`int3`) | Always succeeds | `stat_num_B0` |

**Sources:** [src/e9patch/e9tactics.cpp:52-900]()

#### Memory Allocator

The backend uses an interval tree to allocate virtual address space for trampolines:

```mermaid
graph TD
    subgraph "Allocator Structure"
        Tree["Interval Tree<br/>(Tree/Node)"]
        Alloc1["Alloc<br/>lb, ub, I, T"]
        Alloc2["Alloc<br/>lb, ub, I, T"]
        Alloc3["Alloc<br/>lb, ub, I, T"]
    end
    
    Request["Allocation Request<br/>allocate(lb, ub, T)"]
    Search["Tree Search<br/>findSpace()"]
    Insert["Tree Insert<br/>insertAlloc()"]
    
    Request --> Search
    Search --> Tree
    Tree --> Alloc1
    Tree --> Alloc2
    Tree --> Alloc3
    Search --> Insert
```

**Sources:** [src/e9patch/e9alloc.cpp:1-1000](), [src/e9patch/e9patch.h:319-394]()

### Backend Data Structures

```mermaid
classDiagram
    class Binary {
        +filename: char*
        +size: size_t
        +mode: Mode
        +original: bytes
        +patched: bytes
        +state: bytes
        +Q: PatchQueue
        +allocator: Allocator
    }
    
    class Instr {
        +offset: size_t
        +addr: intptr_t
        +size: size_t
        +T: Trampoline*
        +metadata: Metadata*
        +is_patched: bool
    }
    
    class Trampoline {
        +prot: int
        +num_entries: unsigned
        +entries: Entry[]
    }
    
    class Entry {
        +kind: EntryKind
        +length: unsigned
        +bytes/macro/label: union
    }
    
    class Alloc {
        +lb: intptr_t
        +ub: intptr_t
        +I: Instr*
        +T: Trampoline*
        +entry: unsigned
    }
    
    class Allocator {
        +tree: Tree
        +begin(): iterator
        +find(): iterator
    }
    
    Binary --> Instr: processes
    Binary --> Allocator: uses
    Instr --> Trampoline: references
    Trampoline --> Entry: contains
    Allocator --> Alloc: manages
    Alloc --> Instr: associated
    Alloc --> Trampoline: instantiates
```

**Sources:** [src/e9patch/e9patch.h:259-395](), [src/e9patch/e9patch.h:167-223]()

## JSON-RPC Communication Protocol

### Message Flow

The frontend sends messages to the backend in a specific order. Most critically, `patch` messages must be sent in **reverse order** (highest offset to lowest).

```mermaid
sequenceDiagram
    participant E9Tool
    participant Stream as JSON-RPC Stream
    participant E9Patch
    
    Note over E9Tool,E9Patch: Initialization
    E9Tool->>Stream: binary {filename, mode, version}
    Stream->>E9Patch: Load & parse binary
    
    E9Tool->>Stream: options {argv[]}
    Stream->>E9Patch: Configure backend
    
    loop Reserve address space
        E9Tool->>Stream: reserve {address, length, bytes}
        Stream->>E9Patch: Mark memory reserved
    end
    
    Note over E9Tool,E9Patch: Template Definition
    loop Define trampolines
        E9Tool->>Stream: trampoline {name, template[]}
        Stream->>E9Patch: Store trampoline
    end
    
    Note over E9Tool,E9Patch: Instruction Registration
    loop Near patch locations
        E9Tool->>Stream: instruction {address, length, offset}
        Stream->>E9Patch: Register instruction
    end
    
    Note over E9Tool,E9Patch: Patching (REVERSE ORDER)
    loop From high to low offset
        E9Tool->>Stream: patch {offset, trampoline, metadata}
        Stream->>E9Patch: Queue & apply patch
    end
    
    Note over E9Tool,E9Patch: Finalization
    E9Tool->>Stream: emit {filename, format}
    Stream->>E9Patch: Generate output
    E9Patch-->>E9Tool: Exit status
```

**Sources:** [src/e9tool/e9tool.cpp:1800-2100](), [src/e9patch/e9api.cpp:129-449]()

### Message Formats

#### `binary` Message

```json
{
  "jsonrpc": "2.0",
  "method": "binary",
  "params": {
    "filename": "/path/to/binary",
    "mode": "elf.exe",
    "version": "1.0.0"
  },
  "id": 0
}
```

**Purpose:** Initialize the backend with the input binary.

**Sources:** [src/e9tool/e9frontend.cpp:287-302]()

#### `trampoline` Message

```json
{
  "jsonrpc": "2.0",
  "method": "trampoline",
  "params": {
    "name": "$my_trampoline",
    "template": [
      {"bytes": [0x50, 0x51]},
      {"int32": 42},
      {"rel32": ".Ltarget"},
      {"macro": "$metadata"}
    ]
  },
  "id": 5
}
```

**Purpose:** Define a reusable trampoline template.

**Template Entry Types:**
- `bytes`: Raw byte sequence
- `int8/int16/int32/int64`: Integer constants
- `rel8/rel32`: PC-relative offsets
- `macro`: Reference to another trampoline
- `label`: Named location
- `instr`: Original instruction bytes

**Sources:** [src/e9patch/e9json.cpp:500-800](), [src/e9patch/e9trampoline.cpp:1-200]()

#### `instruction` Message

```json
{
  "jsonrpc": "2.0",
  "method": "instruction",
  "params": {
    "address": "0x401234",
    "length": 5,
    "offset": 4660
  },
  "id": 10
}
```

**Purpose:** Register an instruction near a patch location (for tactics T2/T3).

**Sources:** [src/e9tool/e9frontend.cpp:327-342]()

#### `patch` Message

```json
{
  "jsonrpc": "2.0",
  "method": "patch",
  "params": {
    "offset": 4660,
    "trampoline": "$my_trampoline",
    "metadata": {
      "$arg1@my_trampoline": [...],
      "$arg2@my_trampoline": [...]
    }
  },
  "id": 15
}
```

**Purpose:** Request patching of an instruction at the given offset.

**Metadata Format:** Maps macro names to their instantiated trampoline definitions.

**Sources:** [src/e9patch/e9api.cpp:361-427]()

#### `emit` Message

```json
{
  "jsonrpc": "2.0",
  "method": "emit",
  "params": {
    "filename": "a.out",
    "format": "binary"
  },
  "id": 1000
}
```

**Purpose:** Finalize and write the rewritten binary.

**Formats:** `binary`, `patch`, `patch.gz`, `patch.bz2`, `patch.xz`

**Sources:** [src/e9tool/e9frontend.cpp:346-358]()

### Reverse Order Requirement

The backend processes `patch` messages in reverse order (highest offset first) for a critical reason:

1. **Offset Stability:** When a patch at offset N is applied, it may modify bytes beyond N
2. **Dependency Chain:** Patches at lower offsets depend on knowing the exact state of higher offsets
3. **Jump Target Calculation:** PC-relative offsets must be calculated after all higher patches are applied

```mermaid
graph TD
    P1["Patch at offset 1000"]
    P2["Patch at offset 2000"]
    P3["Patch at offset 3000"]
    
    P3 -->|"Apply first"| P2
    P2 -->|"Apply second"| P1
    P1 -->|"Apply last"| Done["All patches<br/>applied"]
    
    Note1["Ensures offsets<br/>remain stable"]
    Note2["Allows accurate<br/>jump calculations"]
    
    P3 -.-> Note1
    P1 -.-> Note2
```

**Sources:** [src/e9patch/e9api.cpp:57-63](), [src/e9tool/e9tool.cpp:1995-2100]()

## Separation of Concerns

### Why Split Frontend and Backend?

The architectural separation provides several key benefits:

| Benefit | Frontend Advantage | Backend Advantage |
|---------|-------------------|-------------------|
| **Modularity** | Can be replaced with different analysis tools | Can support different architectures |
| **Testability** | Analysis can be tested independently | Transformation can be tested via JSON |
| **Parallelism** | Multiple frontends can feed one backend | Backend can process batches efficiently |
| **Language Flexibility** | Frontend uses C++ with Zydis | Backend uses optimized C++ |
| **Complexity Management** | Analysis complexity isolated | Transformation complexity isolated |

**Sources:** [src/e9tool/e9tool.cpp:101-161]()

### Interface Contract

The JSON-RPC protocol defines a strict contract:

```mermaid
graph LR
    subgraph "Frontend Contract"
        F1["Must send messages<br/>in correct order"]
        F2["Must provide valid<br/>trampoline templates"]
        F3["Must send patches<br/>in reverse offset order"]
        F4["Must register nearby<br/>instructions"]
    end
    
    subgraph "Backend Contract"
        B1["Must parse all<br/>message types"]
        B2["Must apply tactics<br/>to find valid patch"]
        B3["Must allocate<br/>trampoline space"]
        B4["Must emit valid<br/>binary output"]
    end
    
    F1 --> B1
    F2 --> B2
    F3 --> B3
    F4 --> B4
```

**Sources:** [src/e9patch/e9json.h:28-115]()

### Error Handling

Both processes implement strict error checking:

- **Frontend:** Validates binary format, instruction sequences, match expressions
- **Backend:** Validates message format, parameter ranges, allocation constraints
- **Communication:** Both check version compatibility at startup

If either process encounters an error, it calls `error()` which prints a message and exits with `EXIT_FAILURE`. This causes the other process to detect the pipe closure and terminate.

**Sources:** [src/e9tool/e9frontend.cpp:75-90](), [src/e9patch/e9patch.cpp:104-118]()

## Complete Data Flow

### End-to-End Example

This example traces the complete flow for patching one instruction:

```mermaid
sequenceDiagram
    participant User
    participant E9Tool
    participant Pipe
    participant E9Patch
    participant Output
    
    User->>E9Tool: e9tool -M 'true' -P 'print' input.exe
    
    Note over E9Tool: Parse input binary
    E9Tool->>E9Tool: parseELF(input.exe)
    E9Tool->>E9Tool: Disassemble all instructions
    
    Note over E9Tool: Analyze & match
    E9Tool->>E9Tool: buildTargets(), buildBBs()
    E9Tool->>E9Tool: matchEval() for each instr
    
    Note over E9Tool: Generate metadata
    E9Tool->>E9Tool: sendMetadata() for matches
    
    E9Tool->>Pipe: binary {input.exe, elf.exe}
    Pipe->>E9Patch: parseBinary()
    E9Patch->>E9Patch: Load & parse binary
    
    E9Tool->>Pipe: trampoline {$print, [...]}
    Pipe->>E9Patch: parseTrampoline()
    E9Patch->>E9Patch: Store template
    
    loop For each matched instruction (reverse order)
        E9Tool->>Pipe: instruction {addr, length, offset}
        Pipe->>E9Patch: parseInstruction()
        E9Patch->>E9Patch: Register in InstrSet
        
        E9Tool->>Pipe: patch {offset, $print, metadata}
        Pipe->>E9Patch: parsePatch()
        E9Patch->>E9Patch: queuePatch()
        E9Patch->>E9Patch: patch() - try tactics
        E9Patch->>E9Patch: allocate() - find space
        E9Patch->>E9Patch: buildTrampoline()
    end
    
    E9Tool->>Pipe: emit {a.out, binary}
    Pipe->>E9Patch: parseEmit()
    E9Patch->>E9Patch: buildMappings()
    E9Patch->>E9Patch: emitElf()
    E9Patch->>Output: Write rewritten binary
    
    E9Patch-->>E9Tool: Exit status
    E9Tool-->>User: Success
```

**Sources:** [src/e9tool/e9tool.cpp:694-2100](), [src/e9patch/e9api.cpp:54-449]()

### Data Structure Evolution

| Stage | Frontend Structures | Backend Structures |
|-------|-------------------|-------------------|
| **Input** | `ELF`, raw bytes | - |
| **Analysis** | `Instr` (disassembled), `MatchExpr` | - |
| **Matching** | `Action`, `Matching`, `MatchingCache` | - |
| **Generation** | `Metadata`, trampoline templates | - |
| **Transmission** | JSON-RPC messages | - |
| **Reception** | - | `Message`, parsed parameters |
| **Queueing** | - | `PatchQueue`, `PatchEntry` |
| **Patching** | - | `Patch`, `Binary`, `Instr` |
| **Allocation** | - | `Allocator`, `Alloc`, `Tree` |
| **Optimization** | - | `Mapping`, `MappingSet` |
| **Output** | - | Modified binary bytes, ELF/PE headers |

**Sources:** Multiple files across both directories

This architecture allows E9Patch to maintain clean separation between analysis (which requires complex parsing and heuristics) and transformation (which requires precise memory management and binary manipulation). The JSON-RPC protocol provides a well-defined, debuggable interface that can be monitored, logged, or even replayed for testing purposes.

---

# Page: Binary Rewriting Workflow

# Binary Rewriting Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This document provides a step-by-step walkthrough of E9Patch's complete binary rewriting workflow, from input binary to patched output. It covers the four main phases: analysis, matching, patching, and emission, along with the JSON-RPC communication protocol that bridges the frontend and backend components.

For details on the frontend-backend architecture, see [Frontend-Backend Architecture](#2.1). For information on specific integration methods, see [Integration Methods](#2.3).

---

## Workflow Overview

The binary rewriting workflow follows a pipeline architecture with clear separation between analysis (E9Tool) and transformation (E9Patch):

```mermaid
graph LR
    Input["Input Binary<br/>(ELF/PE)"]
    E9Tool["E9Tool Frontend<br/>Analysis & Matching"]
    JSONRPC["JSON-RPC<br/>Messages"]
    E9Patch["E9Patch Backend<br/>Transformation"]
    Output["Patched Binary<br/>with Loader"]
    
    Input --> E9Tool
    E9Tool -->|"1. binary"| JSONRPC
    E9Tool -->|"2. options"| JSONRPC
    E9Tool -->|"3. reserve"| JSONRPC
    E9Tool -->|"4. trampoline"| JSONRPC
    E9Tool -->|"5. instruction"| JSONRPC
    E9Tool -->|"6. patch (reverse)"| JSONRPC
    E9Tool -->|"7. emit"| JSONRPC
    JSONRPC --> E9Patch
    E9Patch --> Output
```

**Message Flow Characteristics:**
- Messages are sent sequentially via JSON-RPC
- `patch` messages **must** be sent in reverse order (highest to lowest offset)
- Backend processes patches incrementally or in batch mode
- Communication uses standard input/output streams

Sources: [src/e9tool/e9tool.cpp:694-1089](), [src/e9patch/e9api.cpp:131-251]()

---

## Phase 1: Initialization and Setup

### 1.1 Frontend Initialization

The workflow begins when E9Tool is invoked with match and patch specifications:

```mermaid
graph TB
    Start["e9tool invocation<br/>-M MATCH -P PATCH binary"]
    ParseOpts["parseOptions()<br/>Parse command-line"]
    ParseBinary["parseBinary()<br/>Load and parse binary"]
    SpawnBackend["spawnBackend()<br/>Fork e9patch process"]
    
    Start --> ParseOpts
    ParseOpts --> ParseBinary
    ParseBinary --> SpawnBackend
    
    subgraph "Binary Parsing"
        ParseBinary --> CheckType["Determine type:<br/>ELF/PE, EXE/DSO"]
        CheckType --> ParseELF["parseELF()<br/>Parse ELF structures"]
        CheckType --> ParsePE["parsePE()<br/>Parse PE structures"]
    end
    
    subgraph "Backend Process"
        SpawnBackend --> Fork["fork()"]
        Fork --> Pipe["Setup pipe for<br/>JSON-RPC"]
        Pipe --> Exec["execvp(e9patch)"]
    end
```

**Key Data Structures Created:**
- `ELF` structure containing binary metadata
- `Backend` structure with process ID and output stream
- `Actions` vector from parsed match/patch specifications

Sources: [src/e9tool/e9tool.cpp:694-967](), [src/e9tool/e9tool.cpp:101-136](), [src/e9tool/e9frontend.cpp:885-1006]()

### 1.2 Backend Initialization

The backend receives messages via standard input and initializes its state:

```mermaid
graph TB
    BackendStart["e9patch process starts"]
    ReadBinary["parseBinary()<br/>Receive 'binary' message"]
    LoadFile["Open and mmap<br/>binary file"]
    CreateBinary["Create Binary struct"]
    
    BackendStart --> ReadBinary
    ReadBinary --> LoadFile
    LoadFile --> CreateBinary
    
    subgraph "Binary Structure"
        CreateBinary --> OrigBytes["original.bytes<br/>(read-only mmap)"]
        CreateBinary --> PatchBytes["patched.bytes<br/>(writable mmap)"]
        CreateBinary --> StateBytes["patched.state<br/>(tracking array)"]
    end
    
    subgraph "Mode Detection"
        CreateBinary --> ModeELF["MODE_ELF_EXE<br/>MODE_ELF_DSO"]
        CreateBinary --> ModePE["MODE_PE_EXE<br/>MODE_PE_DLL"]
    end
```

**Memory Layout:**
- Original bytes: Shared, read-only mapping of input file
- Patched bytes: Private, writable copy for modifications
- State array: Tracks byte-level patching status (instruction, free, locked, etc.)

Sources: [src/e9patch/e9api.cpp:131-251](), [src/e9patch/e9patch.cpp:433-610]()

---

## Phase 2: Message Exchange Protocol

### 2.1 Message Sequence

E9Tool sends a specific sequence of JSON-RPC messages to configure and instrument the binary:

```mermaid
sequenceDiagram
    participant E9Tool
    participant Pipe as JSON-RPC Stream
    participant E9Patch
    
    Note over E9Tool,E9Patch: Initialization Phase
    E9Tool->>Pipe: {"method":"binary","params":{filename,mode}}
    Pipe->>E9Patch: Parse binary format
    
    E9Tool->>Pipe: {"method":"options","params":{argv[]}}
    Pipe->>E9Patch: Configure optimization<br/>and tactics
    
    Note over E9Tool,E9Patch: Reservation Phase
    loop For each instrumentation binary
        E9Tool->>Pipe: {"method":"reserve","params":{address,bytes,protection}}
        Pipe->>E9Patch: Reserve address space<br/>for code/data
    end
    
    Note over E9Tool,E9Patch: Template Phase
    loop For each trampoline template
        E9Tool->>Pipe: {"method":"trampoline","params":{name,template[]}}
        Pipe->>E9Patch: Store template by name
    end
    
    Note over E9Tool,E9Patch: Analysis Phase
    loop For instructions near patches
        E9Tool->>Pipe: {"method":"instruction","params":{address,length,offset}}
        Pipe->>E9Patch: Register instruction<br/>in Is vector
    end
    
    Note over E9Tool,E9Patch: Patching Phase (REVERSE ORDER)
    loop From highest to lowest offset
        E9Tool->>Pipe: {"method":"patch","params":{offset,trampoline,metadata}}
        Pipe->>E9Patch: Queue patch<br/>or apply immediately
    end
    
    Note over E9Tool,E9Patch: Emission Phase
    E9Tool->>Pipe: {"method":"emit","params":{filename,format}}
    Pipe->>E9Patch: Generate output binary
```

**Critical Ordering Constraint:**
The `patch` messages **must** be sent in reverse order (highest offset first) because:
- Later patches may affect the size/location of earlier patches
- Jump offsets need to be calculated based on already-applied patches
- This ensures deterministic patching without backtracking

Sources: [src/e9tool/e9tool.cpp:1094-1482](), [src/e9patch/e9api.cpp:253-444]()

### 2.2 Trampoline Templates

Trampoline templates define the instrumentation code structure:

```mermaid
graph TB
    Template["Trampoline Template"]
    
    Template --> Entries["Entry Array"]
    
    Entries --> Bytes["ENTRY_BYTES<br/>Raw instruction bytes"]
    Entries --> Macro["ENTRY_MACRO<br/>$name (substituted)"]
    Entries --> Label["ENTRY_LABEL<br/>.Lname (jump target)"]
    Entries --> Rel32["ENTRY_REL32<br/>PC-relative reference"]
    Entries --> Int32["ENTRY_INT32<br/>32-bit constant"]
    Entries --> Instr["ENTRY_INSTR<br/>Relocated instruction"]
    Entries --> Break["ENTRY_BREAK<br/>Control flow exit"]
    
    subgraph "Built-in Macros"
        Macro --> Static["$STATIC (static addr)"]
        Macro --> Continue["$CONTINUE (return addr)"]
        Macro --> Next["$NEXT (next instr)"]
    end
```

**Template Processing:**
1. Templates are stored by name in `Binary.Ts` map
2. Macros are expanded during instantiation with instruction-specific values
3. Labels are resolved to relative offsets
4. PC-relative references are adjusted for final location

Sources: [src/e9patch/e9api.cpp:318-416](), [src/e9patch/e9trampoline.cpp:300-800]()

---

## Phase 3: Analysis and Matching

### 3.1 Binary Disassembly

E9Tool performs linear disassembly using the Zydis library:

```mermaid
graph TB
    Sections["Executable Sections<br/>(SHF_EXECINSTR)"]
    LinearDisasm["Linear Disassembly<br/>ZydisDecoderDecodeBuffer()"]
    InstrVec["std::vector&lt;Instr&gt;<br/>All instructions"]
    
    Sections --> LinearDisasm
    LinearDisasm --> DecodeLoop["Decode loop<br/>byte-by-byte"]
    DecodeLoop --> ValidInstr["Valid instruction?"]
    ValidInstr -->|Yes| CreateInstr["Create Instr struct"]
    ValidInstr -->|No| Skip["Skip byte"]
    CreateInstr --> InstrVec
    Skip --> DecodeLoop
    
    subgraph "Instruction Info"
        CreateInstr --> Address["addr (virtual address)"]
        CreateInstr --> Offset["offset (file offset)"]
        CreateInstr --> Size["size (1-15 bytes)"]
        CreateInstr --> PCRel["pcrel32_idx, pcrel8_idx"]
    end
```

**Instruction Representation:**
- Each `Instr` contains decoded information and patching state
- PC-relative operand indices enable quick identification of relocatable instructions
- Instructions are stored in a sorted vector for efficient lookup

Sources: [src/e9tool/e9frontend.cpp:1007-1200](), [src/e9tool/e9tool.cpp:1244-1400]()

### 3.2 Control Flow Recovery (Optional)

When `-CFR` mode is enabled, E9Tool performs heuristic control flow analysis:

```mermaid
graph TB
    CFRStart["CFR Analysis<br/>(option_CFR)"]
    
    CFRStart --> Targets["buildTargets()<br/>Identify jump targets"]
    Targets --> BBs["buildBBs()<br/>Construct basic blocks"]
    BBs --> Funcs["buildFs()<br/>Identify functions"]
    
    subgraph "Target Identification"
        Targets --> DirectJmp["Direct jumps/calls<br/>(static targets)"]
        Targets --> PCRel["PC-relative refs<br/>(data access)"]
        Targets --> SymTab[".symtab entries<br/>(STT_FUNC)"]
    end
    
    subgraph "Basic Blocks"
        BBs --> BBStart["BB starts at targets"]
        BBs --> BBEnd["BB ends at CFT instrs"]
    end
    
    subgraph "Functions"
        Funcs --> FuncEntry["Function entries"]
        Funcs --> FuncHeur["Heuristics:<br/>- padding patterns<br/>- endbr64 detection"]
    end
```

**CFR Benefits:**
- Enables more aggressive optimization (better jump peephole)
- Reduces patching overhead by avoiding non-targets
- May miss indirect control flow (acceptable trade-off)

Sources: [src/e9tool/e9cfg.cpp:30-500]() (not shown but referenced)

### 3.3 Pattern Matching

Instructions are matched against user-defined patterns:

```mermaid
graph TB
    MatchSpec["-M 'expression'<br/>Match specification"]
    ParseMatch["parseMatch()<br/>Build AST"]
    MatchExpr["MatchExpr tree"]
    
    MatchSpec --> ParseMatch
    ParseMatch --> MatchExpr
    
    subgraph "Expression Evaluation"
        MatchExpr --> EvalLoop["For each instruction I"]
        EvalLoop --> EvalExpr["matchEval(expr, I)"]
        EvalExpr --> CheckOp["Check operators:<br/>mnemonic, size, operands"]
        CheckOp --> Result["true/false"]
        Result -->|true| AddMatch["Add to matching set"]
        Result -->|false| EvalLoop
    end
    
    subgraph "Matching Cache"
        AddMatch --> Cache["MatchingCache"]
        Cache --> Dedupe["Deduplicate identical<br/>action combinations"]
    end
```

**Matching Process:**
1. Parse match expression into AST
2. Evaluate expression for each instruction
3. Cache matching sets to avoid duplicate metadata generation
4. Group instructions by their action set

Sources: [src/e9tool/e9tool.cpp:458-509](), [src/e9tool/e9parser.cpp:1-2000](), [src/e9tool/e9action.cpp:1-3000]()

---

## Phase 4: Metadata Generation

### 4.1 Call Trampoline Metadata

For `call` patches, E9Tool generates metadata describing how to invoke the instrumentation function:

```mermaid
graph TB
    CallSpec["-P 'call entry@instrumentation.so'"]
    GenMeta["generateMetadata()<br/>For each argument"]
    
    CallSpec --> ParsePatch["parsePatch()<br/>Parse call specification"]
    ParsePatch --> GenMeta
    
    subgraph "Argument Types"
        GenMeta --> RegArg["Register args<br/>e.g., %rax, %rdi"]
        GenMeta --> MemArg["Memory args<br/>e.g., &op[0]"]
        GenMeta --> StaticArg["Static args<br/>e.g., asm, addr"]
        GenMeta --> CallInfoArg["Call state args<br/>e.g., state, clean"]
    end
    
    subgraph "Code Generation"
        RegArg --> PushReg["Push/save registers"]
        MemArg --> LoadMem["Load memory operand<br/>into arg register"]
        StaticArg --> LoadStatic["Load constant<br/>into arg register"]
        CallInfoArg --> SetupCall["Setup ABI<br/>save/restore"]
    end
    
    subgraph "Output"
        PushReg --> MetaJSON["metadata JSON<br/>for patch message"]
        LoadMem --> MetaJSON
        LoadStatic --> MetaJSON
        SetupCall --> MetaJSON
    end
```

**Metadata Contents:**
- Register save/restore instructions
- Argument preparation code (mov, lea, etc.)
- Call instruction to trampoline entry
- Return handling (conditional/unconditional)

Sources: [src/e9tool/e9metadata.cpp:1-3000](), [src/e9tool/e9action.cpp:500-1500]()

### 4.2 Trampoline Message Construction

The frontend sends trampoline template definitions before patching:

```mermaid
graph LR
    UserTramp["User Trampoline<br/>(print, call, etc.)"]
    Template["Template Array"]
    
    UserTramp --> GenBytes["Generate bytes"]
    GenBytes --> Template
    
    Template --> Entry1["push %rax"]
    Template --> Entry2["mov $ADDR, %rdi"]
    Template --> Entry3["call entry"]
    Template --> Entry4["pop %rax"]
    Template --> Entry5["$break"]
    
    Entry1 --> JSON["JSON-RPC<br/>trampoline message"]
    Entry2 --> JSON
    Entry3 --> JSON
    Entry4 --> JSON
    Entry5 --> JSON
```

Sources: [src/e9tool/e9frontend.cpp:454-551](), [src/e9tool/e9metadata.cpp:2000-3000]()

---

## Phase 5: Patching

### 5.1 Patch Queue Processing

E9Patch processes patches incrementally or in batch mode:

```mermaid
graph TB
    PatchMsg["patch message<br/>(offset, trampoline, metadata)"]
    Queue["PatchQueue B.Q<br/>(front insertion)"]
    
    PatchMsg --> QueuePatch["queuePatch()"]
    QueuePatch --> MarkQueued["Mark bytes as<br/>STATE_QUEUED"]
    MarkQueued --> Queue
    
    Queue --> FlushDecision{"option_batch?"}
    FlushDecision -->|No| QueueFlush["queueFlush()<br/>immediate processing"]
    FlushDecision -->|Yes| WaitBatch["Wait for all patches"]
    
    QueueFlush --> PopBack["Pop from back<br/>(REVERSE ORDER)"]
    PopBack --> ApplyPatch["patch(B, I, T)"]
    
    WaitBatch --> EmitMsg["emit message"]
    EmitMsg --> FlushAll["Flush entire queue"]
    FlushAll --> ApplyPatch
```

**Queue Properties:**
- `std::deque<PatchEntry>` with front insertion, back removal
- Ensures reverse-order processing
- Supports both incremental and batch modes

Sources: [src/e9patch/e9api.cpp:56-126](), [src/e9patch/e9tactics.cpp:500-1500]()

### 5.2 Patching Tactics

E9Patch attempts seven tactics in order of efficiency:

```mermaid
graph TB
    Start["patch(B, I, T)"]
    
    Start --> T0{"T0: Batch<br/>instructions?"}
    T0 -->|Success| Done["stat_num_T0++<br/>Return"]
    T0 -->|Fail| B1{"B1: Replace with<br/>jump (size >= 5)?"}
    
    B1 -->|Success| DoneB1["stat_num_B1++<br/>Return"]
    B1 -->|Fail| B2{"B2: Punned jump<br/>(overlap possible)?"}
    
    B2 -->|Success| DoneB2["stat_num_B2++<br/>Return"]
    B2 -->|Fail| T1{"T1: Prefix punning<br/>(can add prefix)?"}
    
    T1 -->|Success| DoneT1["stat_num_T1++<br/>Return"]
    T1 -->|Fail| T2{"T2: Successor eviction<br/>(can evict next)?"}
    
    T2 -->|Success| DoneT2["stat_num_T2++<br/>Return"]
    T2 -->|Fail| T3{"T3: Neighbor eviction<br/>(can evict nearby)?"}
    
    T3 -->|Success| DoneT3["stat_num_T3++<br/>Return"]
    T3 -->|Fail| B0{"B0: Trap<br/>(option_tactic_B0)?"}
    
    B0 -->|Success| DoneB0["stat_num_B0++<br/>Return"]
    B0 -->|Fail| Failed["stat_num_failed++<br/>Return false"]
```

**Tactic Descriptions:**

| Tactic | Description | Requirement | Overhead |
|--------|-------------|-------------|----------|
| **T0** | Batch adjacent instructions into single trampoline | Instructions not jump targets | Lowest |
| **B1** | Replace instruction with direct jump | Size ≥ 5 bytes | Low |
| **B2** | Pun instruction bytes with jump encoding | Instruction allows overlap | Medium |
| **T1** | Add prefix to enable B2 punning | Prefix compatible | Medium |
| **T2** | Evict successor instruction | Successor not critical | High |
| **T3** | Evict neighboring instruction | Neighbor available | Higher |
| **B0** | Use trap instruction (int3/illegal opcode) | `-100` mode | Highest |

Sources: [src/e9patch/e9tactics.cpp:1-1500]()

### 5.3 Trampoline Allocation

Virtual address space is allocated using an interval tree:

```mermaid
graph TB
    AllocReq["Allocation request<br/>(T, I, bounds)"]
    IntervalTree["Allocator.tree<br/>Interval Tree"]
    
    AllocReq --> CalcBounds["calculateBounds(I)<br/>Compute reachable range"]
    CalcBounds --> FindSpace["findSpace(tree, bounds)"]
    
    FindSpace --> Search["Binary search tree<br/>for free interval"]
    Search --> Found{"Free space?"}
    
    Found -->|Yes| Allocate["Insert allocation<br/>Update tree"]
    Found -->|No| Expand{"Can expand file?"}
    
    Expand -->|Yes| ExtendFile["Extend binary<br/>Add new section"]
    Expand -->|No| AllocFailed["Allocation failed"]
    
    Allocate --> AllocInfo["Alloc struct<br/>{lb, ub, I, T}"]
    ExtendFile --> AllocInfo
```

**Interval Tree Properties:**
- Maintains non-overlapping allocations
- Supports efficient range queries
- Tracks both virtual and physical mappings

Sources: [src/e9patch/e9alloc.cpp:1-2000](), [src/e9patch/e9mapping.cpp:1-1000]()

### 5.4 Trampoline Instantiation

Templates are instantiated with instruction-specific values:

```mermaid
graph TB
    Template["Template Entries"]
    Instr["Target Instruction I"]
    
    Template --> Process["processEntries()"]
    Instr --> Process
    
    Process --> Loop["For each entry"]
    
    Loop --> CheckType{"Entry type?"}
    
    CheckType --> Bytes["ENTRY_BYTES<br/>Copy verbatim"]
    CheckType --> Macro["ENTRY_MACRO<br/>Expand macro"]
    CheckType --> Label["ENTRY_LABEL<br/>Resolve offset"]
    CheckType --> InstrEntry["ENTRY_INSTR<br/>Relocate instruction"]
    
    Macro --> Expand["expandMacro(name, I)<br/>$name → value"]
    Expand --> MacroTypes{"Macro name?"}
    
    MacroTypes --> Static["$STATIC → I.addr"]
    MacroTypes --> Continue["$CONTINUE → return addr"]
    MacroTypes --> Next["$NEXT → I.addr + I.size"]
    
    InstrEntry --> Relocate["relocateInstr(I)<br/>Adjust PC-relative"]
    
    Bytes --> Buffer["Output buffer"]
    Static --> Buffer
    Continue --> Buffer
    Next --> Buffer
    Label --> Buffer
    Relocate --> Buffer
```

Sources: [src/e9patch/e9trampoline.cpp:500-2000]()

---

## Phase 6: Emission

### 6.1 Output Generation

The final phase generates the patched binary:

```mermaid
graph TB
    EmitMsg["emit message"]
    
    EmitMsg --> Refactor["refactorPhysical()<br/>Organize memory layout"]
    Refactor --> BuildLoader["buildLoader()<br/>Generate loader config"]
    BuildLoader --> EmbedLoader["embedLoader()<br/>Inject loader code"]
    EmbedLoader --> ModifyHeaders["modifyHeaders()<br/>Update ELF/PE"]
    ModifyHeaders --> WriteOutput["Write output file"]
    
    subgraph "Loader Components"
        BuildLoader --> ConfigStruct["e9_config_s struct<br/>Runtime configuration"]
        BuildLoader --> TrapTable["Trap table<br/>(for B0 tactics)"]
        BuildLoader --> InitFuncs["Init/fini functions"]
    end
    
    subgraph "Binary Modifications"
        ModifyHeaders --> AddPHDR["Add PT_LOAD segments"]
        ModifyHeaders --> ModifyEntry["Modify entry point"]
        ModifyHeaders --> AdjustPHDRs["Adjust existing PHDRs"]
    end
```

**Output File Structure:**

```
┌─────────────────────────────┐
│   Original ELF/PE Headers   │
├─────────────────────────────┤
│   Original Code/Data        │
│   (with patched jumps)      │
├─────────────────────────────┤
│   Trampolines               │
│   (allocated regions)       │
├─────────────────────────────┤
│   Loader Code               │
│   (e9loader_elf/pe)         │
├─────────────────────────────┤
│   Configuration Data        │
│   (e9_config_s)             │
└─────────────────────────────┘
```

Sources: [src/e9patch/e9emit.cpp:1-2000](), [src/e9patch/e9elf.cpp:1-3000](), [src/e9patch/e9pe.cpp:1-2000]()

### 6.2 Runtime Initialization

When the patched binary executes, the embedded loader runs first:

```mermaid
sequenceDiagram
    participant OS
    participant Loader as e9loader
    participant Main as Original Entry
    
    OS->>Loader: Start execution at loader entry
    Loader->>Loader: e9init()<br/>Initialize runtime
    
    Note over Loader: Memory Mapping Phase
    Loader->>Loader: Map level 0 regions<br/>(reserves, static data)
    Loader->>Loader: Map level 1 regions<br/>(trampolines)
    
    Note over Loader: Handler Setup
    Loader->>Loader: Install SIGILL handler<br/>(for B0 traps)
    
    Note over Loader: Finalize
    Loader->>Loader: Call preinit functions
    Loader->>Main: Jump to original entry point
    
    Note over Main: Normal Execution
    Main->>Main: Execute until trap/patch
    Main->>Loader: Hit patched instruction<br/>(trap or jump)
    Loader->>Main: Execute trampoline
    Main->>Main: Continue execution
```

**Loader Responsibilities:**
1. Map trampolines and data into memory
2. Install signal handlers for traps
3. Execute initialization functions
4. Transfer control to original entry point

Sources: [src/e9patch/e9loader.h:1-200](), [src/e9patch/e9emit.cpp:1500-2000]()

---

## Complete Workflow Summary

The following table summarizes the complete workflow with file references:

| Phase | E9Tool Actions | E9Patch Actions | Key Files |
|-------|----------------|-----------------|-----------|
| **Initialization** | Parse binary, spawn backend | Load binary, create state | `e9tool.cpp:694-1089`<br/>`e9api.cpp:131-251` |
| **Configuration** | Send options/reserve messages | Configure tactics, reserve space | `e9tool.cpp:1110-1200`<br/>`e9api.cpp:253-317` |
| **Template Setup** | Send trampoline definitions | Store templates by name | `e9frontend.cpp:454-551`<br/>`e9api.cpp:318-416` |
| **Analysis** | Disassemble, match patterns | Register instructions | `e9tool.cpp:1244-1400`<br/>`e9api.cpp:254-276` |
| **Metadata** | Generate call arguments | N/A | `e9metadata.cpp:1-3000` |
| **Patching** | Send patch messages (reverse) | Apply tactics, allocate | `e9tool.cpp:1401-1480`<br/>`e9tactics.cpp:1-1500` |
| **Emission** | Send emit message, wait | Generate output file | `e9tool.cpp:1481-1482`<br/>`e9emit.cpp:1-2000` |

**Critical Design Points:**
- **Reverse ordering**: Patches are applied from high to low addresses to ensure offset correctness
- **Incremental processing**: Backend can apply patches immediately (non-batch) or defer until emit
- **State tracking**: Each byte has a state (instruction, patched, free, locked) to prevent conflicts
- **Tactic fallback**: Seven tactics with decreasing efficiency ensure maximum coverage
- **Transparent loader**: Embedded loader is position-independent and runs before program initialization

Sources: [src/e9tool/e9tool.cpp:694-1482](), [src/e9patch/e9api.cpp:1-600](), [src/e9patch/e9tactics.cpp:1-1500]()

---

# Page: Integration Methods

# Integration Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



## Purpose and Scope

This document provides an overview of the three integration methods for using E9Patch to perform binary rewriting. These methods vary in complexity, flexibility, and performance characteristics, allowing developers to choose the approach that best fits their use case. For implementation details of the patching language, see [Patching System](#3.4). For details on writing instrumentation code, see [Call Trampolines](#5.1). For JSON-RPC message formats, see [JSON-RPC Protocol](#4.1).

## Overview of Integration Methods

E9Patch supports three distinct integration methods, each targeting different levels of the rewriting pipeline:

1. **Call Trampolines**: High-level instrumentation using compiled C/C++ functions
2. **JSON-RPC Interface**: Low-level direct communication with the E9Patch backend
3. **Plugin API**: Mid-level extension of E9Tool with custom matching and patching logic

The choice between these methods depends on the application's requirements for performance, flexibility, and implementation complexity.

Sources: [doc/e9patch-programming-guide.md:12-26](), [doc/e9tool-user-guide.md:21-36]()

## Integration Architecture

```mermaid
graph TB
    subgraph User["User Integration Code"]
        InstrC["Instrumentation Code<br/>(C/C++/Assembly)"]
        FrontendCode["Custom Frontend<br/>(Python/C++/Other)"]
        PluginCode["Plugin Shared Object<br/>(.so file)"]
    end
    
    subgraph Method1["Method 1: Call Trampolines"]
        E9Compile["e9compile.sh"]
        InstrBinary["Instrumentation Binary"]
        E9ToolCLI["e9tool CLI<br/>-M match -P 'func()@binary'"]
    end
    
    subgraph Method2["Method 2: JSON-RPC Interface"]
        CustomFrontend["Custom Frontend"]
        JSONMessages["JSON-RPC Messages<br/>binary/trampoline/patch/emit"]
    end
    
    subgraph Method3["Method 3: Plugin API"]
        E9ToolPlugin["e9tool CLI<br/>--match plugin(...) --patch plugin(...)"]
        PluginFuncs["Plugin Functions<br/>e9_plugin_init/match/patch/fini"]
    end
    
    subgraph E9System["E9Patch System"]
        E9ToolCore["E9Tool Frontend<br/>(Disassembly + Analysis)"]
        E9PatchBackend["E9Patch Backend<br/>(Binary Transformation)"]
    end
    
    InstrC --> E9Compile
    E9Compile --> InstrBinary
    InstrBinary --> E9ToolCLI
    E9ToolCLI --> E9ToolCore
    
    FrontendCode --> CustomFrontend
    CustomFrontend --> JSONMessages
    JSONMessages --> E9PatchBackend
    
    PluginCode --> PluginFuncs
    PluginFuncs --> E9ToolPlugin
    E9ToolPlugin --> E9ToolCore
    
    E9ToolCore --> E9PatchBackend
    
    E9PatchBackend --> Output["Patched Binary"]
    
    style Method1 fill:#f9f9f9
    style Method2 fill:#f9f9f9
    style Method3 fill:#f9f9f9
```

**Diagram: Integration Method Architecture**

This diagram shows how each integration method interfaces with the E9Patch system. Method 1 operates entirely through E9Tool's CLI, Method 2 bypasses E9Tool and communicates directly with E9Patch, and Method 3 extends E9Tool through the plugin interface.

Sources: [doc/e9patch-programming-guide.md:12-26]()

## Method 1: Call Trampolines

### Description

Call trampolines allow instrumentation code to be written as ordinary functions in C, C++, or assembly. These functions are compiled into a special binary using [e9compile.sh]() and injected into the target program. E9Tool automatically generates the necessary trampolines to call these functions while preserving the CPU state.

### Workflow

```mermaid
graph LR
    InstrSource["counter.c<br/>void entry(void)"]
    Compile["e9compile.sh<br/>compile with -fPIC<br/>link with stdlib.c"]
    InstrBin["counter<br/>(instrumentation binary)"]
    E9ToolCmd["e9tool -M match<br/>-P 'entry()@counter'<br/>xterm"]
    PatchedBin["a.out<br/>(patched binary)"]
    
    InstrSource --> Compile
    Compile --> InstrBin
    InstrBin --> E9ToolCmd
    E9ToolCmd --> PatchedBin
```

**Diagram: Call Trampoline Workflow**

Sources: [doc/e9patch-programming-guide.md:49-119]()

### Key Characteristics

| Characteristic | Details |
|---------------|---------|
| **Complexity** | Low - write normal C/C++ functions |
| **Flexibility** | Limited - restricted to function call semantics |
| **Performance** | Moderate - includes call overhead and state save/restore |
| **CPU State** | Automatically saved/restored by E9Tool-generated trampolines |
| **ABI Support** | Two modes: `clean` (full state save) and `naked` (minimal) |
| **Arguments** | Extensive metadata available via special argument syntax |

Sources: [doc/e9tool-user-guide.md:826-1175]()

### Code Interface

The instrumentation function is invoked via the `-P` (patch) option:

```
-P 'entry()@counter'           # Call entry() from counter binary
-P 'func(addr, asm)@patch'     # Pass instruction address and assembly
-P 'naked func()@patch'        # Use naked ABI (no state save)
-P 'if func() goto'            # Conditional control-flow redirection
```

E9Tool recognizes these special argument names:

| Argument | Type | Description |
|----------|------|-------------|
| `addr` | `void*` | Instruction virtual address |
| `asm` | `const char*` | Instruction assembly string |
| `bytes` | `const uint8_t*` | Instruction bytes |
| `size` | `size_t` | Instruction size |
| `state` | `const void*` | Complete CPU state structure |

Sources: [doc/e9tool-user-guide.md:827-895](), [src/e9tool/e9action.cpp:1239-1582]()

### Example Usage

From [doc/e9patch-programming-guide.md:64-119]():

```c
// counter.c
static unsigned long counter = 0;
static unsigned long max = 100000;

void entry(void) {
    counter++;
    if (counter >= max)
        asm volatile ("int3");
}
```

```bash
./e9compile.sh counter.c
./e9tool -M 'asm=/j.*/' -P 'entry()@counter' xterm
```

The `entry()` function is called before each jump instruction in the `xterm` binary.

### When to Use

- Simple instrumentation tasks (counting, logging, basic checks)
- Rapid prototyping
- Cases where code maintainability is more important than performance
- Applications that don't require deep control over the patching process

Sources: [doc/e9patch-programming-guide.md:21-26]()

## Method 2: JSON-RPC Interface

### Description

The JSON-RPC interface provides direct, low-level access to the E9Patch backend. A custom frontend sends JSON-RPC messages describing the binary, trampolines, and patches. This method offers maximum flexibility but requires the frontend to handle disassembly, analysis, and template generation.

### Message Flow

```mermaid
sequenceDiagram
    participant Frontend as Custom Frontend
    participant E9Patch as E9Patch Backend
    participant Output as Patched Binary
    
    Frontend->>E9Patch: {"method":"binary", "params":{"filename":"app", "mode":"elf.exe"}}
    Note over Frontend,E9Patch: Initialize patching session
    
    Frontend->>E9Patch: {"method":"options", "params":{"argv":["-O2"]}}
    Note over Frontend,E9Patch: Configure options
    
    Frontend->>E9Patch: {"method":"reserve", "params":{"address":..., "length":...}}
    Note over Frontend,E9Patch: Reserve memory regions
    
    Frontend->>E9Patch: {"method":"trampoline", "params":{"name":"$print", "template":[...]}}
    Note over Frontend,E9Patch: Define trampoline templates
    
    loop For instructions near patches
        Frontend->>E9Patch: {"method":"instruction", "params":{"address":..., "length":..., "offset":...}}
    end
    Note over Frontend,E9Patch: Register instructions
    
    loop From highest to lowest offset
        Frontend->>E9Patch: {"method":"patch", "params":{"offset":..., "trampoline":"$print", ...}}
    end
    Note over Frontend,E9Patch: Apply patches (reverse order)
    
    Frontend->>E9Patch: {"method":"emit", "params":{"filename":"a.out", "format":"binary"}}
    E9Patch->>Output: Generate patched binary
```

**Diagram: JSON-RPC Message Sequence**

Sources: [doc/e9patch-programming-guide.md:129-575]()

### Message Types

| Message | Purpose | Key Parameters |
|---------|---------|----------------|
| `binary` | Start patching session | `filename`, `mode` (elf.exe/elf.so) |
| `options` | Configure E9Patch options | `argv` (command-line options) |
| `reserve` | Reserve address space | `address`, `length`, `bytes`, `protection` |
| `trampoline` | Define trampoline template | `name`, `template` (byte sequence) |
| `instruction` | Register instruction info | `address`, `length`, `offset` |
| `patch` | Apply patch to instruction | `offset`, `trampoline`, `metadata` |
| `emit` | Generate output binary | `filename`, `format` |

Sources: [doc/e9patch-programming-guide.md:153-161]()

### Trampoline Template Format

Templates consist of elements from [doc/e9patch-programming-guide.md:230-254]():

```json
{
  "method": "trampoline",
  "params": {
    "name": "$myTrampoline",
    "template": [
      72, 141, 164, 36, 0, 192, 255, 255,  // bytes (lea -0x4000(%rsp),%rsp)
      87,                                   // byte (push %rdi)
      "$instr",                             // macro (relocated instruction)
      {"int32": 1000},                      // 32-bit integer
      {"rel32": ".Llabel"},                 // relative offset
      {"string": "hello\n"},                // string data
      ".Llabel",                            // label
      "$BREAK"                              // builtin macro (return)
    ]
  }
}
```

**Builtin Macros** (from [doc/e9patch-programming-guide.md:256-282]()):
- `$bytes`: Original instruction bytes
- `$instr`: Relocated instruction (handles PC-relative adjustments)
- `$break`: Thin break (single `jmpq rel32`)
- `$BREAK`: Fat break (optimized, may be larger)
- `$take`: Branch-taken case for conditional jumps

**Builtin Labels**:
- `.Lbreak`: Address of break continuation
- `.Ltake`: Address of taken branch
- `.Linstr`: Address of matching instruction
- `.Lconfig`: Address of E9Patch config structure

Sources: [doc/e9patch-programming-guide.md:207-375]()

### Patch Message Requirements

Critical constraint from [doc/e9patch-programming-guide.md:499-504]():

> Patch messages should be sent in ***reverse order*** as they appear in the binary file. That is, the patch location with the highest file offset should be sent first.

This reverse ordering is required to correctly handle dependencies between patches.

### When to Use

- Custom analysis requirements not supported by E9Tool
- Alternative disassemblers or analysis frameworks
- Frontends in languages other than C++ (Python, Rust, etc.)
- Applications requiring precise control over every aspect of patching
- Research or experimental binary rewriting techniques

Sources: [doc/e9patch-programming-guide.md:129-179]()

## Method 3: Plugin API

### Description

The Plugin API allows developers to extend E9Tool with custom matching and patching logic while leveraging E9Tool's built-in disassembly and analysis. Plugins are shared objects (`.so` files) that export specific functions called at different stages of the rewriting process.

### Plugin Interface

```mermaid
graph TB
    subgraph Plugin["Plugin Shared Object (myPlugin.so)"]
        InitFunc["e9_plugin_init()<br/>Initialize plugin context"]
        EventFunc["e9_plugin_event()<br/>Handle system events"]
        MatchFunc["e9_plugin_match()<br/>Return match score"]
        CodeFunc["e9_plugin_code()<br/>Generate trampoline code"]
        DataFunc["e9_plugin_data()<br/>Generate trampoline data"]
        PatchFunc["e9_plugin_patch()<br/>Emit patch"]
        FiniFunc["e9_plugin_fini()<br/>Cleanup"]
    end
    
    subgraph E9Tool["E9Tool Frontend"]
        LoadPlugin["dlopen() plugin"]
        Disasm["Disassemble binary"]
        MatchLoop["For each instruction:<br/>evaluate matches"]
        PatchLoop["For each match:<br/>emit patches"]
    end
    
    subgraph Context["Context Structure"]
        Out["out (JSON-RPC stream)"]
        Argv["argv (plugin options)"]
        Elf["elf (binary info)"]
        Is["Is (instruction vector)"]
        I["I (current instruction)"]
    end
    
    LoadPlugin --> InitFunc
    InitFunc --> Disasm
    Disasm --> EventFunc
    EventFunc --> MatchLoop
    MatchLoop --> MatchFunc
    MatchFunc --> PatchLoop
    PatchLoop --> CodeFunc
    PatchLoop --> DataFunc
    PatchLoop --> PatchFunc
    PatchLoop --> FiniFunc
    
    InitFunc -.reads/writes.-> Context
    MatchFunc -.reads.-> Context
    CodeFunc -.writes.-> Context
    PatchFunc -.writes.-> Context
    
    CodeFunc -.writes JSON-RPC.-> Out
    PatchFunc -.writes JSON-RPC.-> Out
```

**Diagram: Plugin Execution Flow**

Sources: [doc/e9patch-programming-guide.md:577-666]()

### Plugin Functions

From [src/e9tool/e9action.h:33-48]() and [doc/e9patch-programming-guide.md:590-605]():

```c
typedef void *(*PluginInit)(const Context *cxt);
typedef void (*PluginEvent)(const Context *cxt, Event event);
typedef intptr_t (*PluginMatch)(const Context *cxt);
typedef void (*PluginCode)(const Context *cxt);
typedef void (*PluginData)(const Context *cxt);
typedef void (*PluginPatch)(const Context *cxt);
typedef void (*PluginFini)(const Context *cxt);
```

| Function | Called When | Purpose |
|----------|-------------|---------|
| `e9_plugin_init` | Once, before disassembly | Initialize plugin state, return context |
| `e9_plugin_event` | On system events | Handle events (DISASSEMBLY_COMPLETE, etc.) |
| `e9_plugin_match` | For each instruction | Return match score (0 = no match) |
| `e9_plugin_code` | For trampoline generation | Emit trampoline code template |
| `e9_plugin_data` | For trampoline generation | Emit trampoline data template |
| `e9_plugin_patch` | For each patch location | Emit patch message to E9Patch |
| `e9_plugin_fini` | Once, after all patches | Cleanup plugin state |

All functions are optional except at least one must be defined.

Sources: [doc/e9patch-programming-guide.md:590-638]()

### Context Structure

From [doc/e9patch-programming-guide.md:611-625]():

```c
struct Context {
    FILE *out;                    // JSON-RPC output stream
    std::vector<char *> argv;     // Plugin command-line options
    void *context;                // Plugin-defined context (from init)
    const ELF *elf;              // Input binary information
    const std::vector<Instr> *Is; // All disassembled instructions
    size_t idx;                   // Current instruction index
    const InstrInfo *I;           // Current instruction details
    unsigned id;                  // Current patch ID
};
```

**Field Availability**:
- `out`: Always available
- `argv`: Always available
- `context`: Available after `e9_plugin_init()` returns
- `elf`: Available after binary is loaded
- `Is`: Available after disassembly completes
- `I`: Only available in match/patch functions
- `idx`: Only available in match/patch functions

Sources: [doc/e9patch-programming-guide.md:611-637]()

### Invocation Syntax

Plugins are invoked through E9Tool's matching and patching language:

```bash
# Compile plugin
g++ -std=c++11 -fPIC -shared -o myPlugin.so myPlugin.cpp -I src/e9tool/

# Use in matching
./e9tool -M 'plugin(myPlugin).match() > 0x333' -P 'print' xterm

# Use in patching
./e9tool -M 'true' -P 'plugin(myPlugin).patch()' xterm

# Pass arguments to plugin
./e9tool --plugin myPlugin --option1 --option2 \
         -M 'plugin(myPlugin).match()' -P 'plugin(myPlugin).patch()' xterm
```

Sources: [doc/e9patch-programming-guide.md:647-666]()

### When to Use

- Custom matching logic beyond E9Tool's DSL capabilities
- Complex patch generation requiring programmatic control
- Need for E9Tool's disassembly but custom analysis logic
- Sharing state between match and patch operations
- Integration with existing C++ codebases

Sources: [doc/e9patch-programming-guide.md:21-26]()

## Method Comparison

### Feature Matrix

| Feature | Call Trampolines | JSON-RPC | Plugin API |
|---------|-----------------|----------|------------|
| **Implementation Language** | C/C++/Assembly | Any (Python, C++, Rust, etc.) | C++ |
| **Disassembly** | Automatic (E9Tool) | Manual (frontend provides) | Automatic (E9Tool) |
| **Control-Flow Analysis** | Automatic (optional `-CFR`) | Manual (frontend provides) | Automatic (optional `-CFR`) |
| **Trampoline Generation** | Automatic | Manual (template specification) | Programmatic (plugin generates) |
| **CPU State Management** | Automatic (via ABI) | Manual (in template) | Manual (in template) |
| **Performance Overhead** | Moderate (call + state save) | Low (can optimize precisely) | Low to moderate (configurable) |
| **Development Effort** | Low | High | Moderate |
| **Flexibility** | Low | Very High | High |
| **Learning Curve** | Gentle | Steep | Moderate |
| **E9Tool Features** | Full access via DSL | No access (direct to E9Patch) | Full access + extensible |

Sources: [doc/e9patch-programming-guide.md:12-26]()

### Performance Characteristics

```mermaid
graph LR
    subgraph Overhead["Instrumentation Overhead (Time)"]
        CT["Call Trampolines<br/>★★☆☆☆<br/>Moderate<br/>(call + state save/restore)"]
        JSON["JSON-RPC<br/>★★★★★<br/>Lowest<br/>(fully optimized trampolines)"]
        Plugin["Plugin API<br/>★★★☆☆ to ★★★★☆<br/>Variable<br/>(depends on implementation)"]
    end
    
    subgraph Dev["Development Complexity"]
        CT2["Call Trampolines<br/>★☆☆☆☆<br/>Lowest<br/>(write normal functions)"]
        JSON2["JSON-RPC<br/>★★★★★<br/>Highest<br/>(handle everything manually)"]
        Plugin2["Plugin API<br/>★★★☆☆<br/>Moderate<br/>(C++ + E9Tool API)"]
    end
    
    subgraph Flex["Flexibility & Control"]
        CT3["Call Trampolines<br/>★★☆☆☆<br/>Limited<br/>(function call semantics)"]
        JSON3["JSON-RPC<br/>★★★★★<br/>Maximum<br/>(complete control)"]
        Plugin3["Plugin API<br/>★★★★☆<br/>High<br/>(extensible E9Tool)"]
    end
```

**Diagram: Integration Method Trade-offs**

### Selection Guide

**Choose Call Trampolines if:**
- Implementing simple instrumentation (logging, counting, basic checks)
- Development speed is more important than runtime performance
- Team is familiar with C/C++ but not binary rewriting
- No custom matching logic required beyond E9Tool's DSL

**Choose JSON-RPC Interface if:**
- Need maximum control over patching process
- Implementing custom disassembly or analysis
- Building a frontend in a non-C++ language
- Performance is critical and overhead must be minimized
- Willing to invest in understanding low-level details

**Choose Plugin API if:**
- Need custom matching logic not expressible in E9Tool's DSL
- Want to leverage E9Tool's disassembly but add custom analysis
- Implementing complex instrumentation requiring programmatic control
- Building a reusable component for multiple projects
- Working in C++ and familiar with E9Tool internals

Sources: [doc/e9patch-programming-guide.md:21-26]()

## Code References

### Call Trampolines

- Patch parsing: [src/e9tool/e9action.cpp:1157-1582]()
- Call trampoline generation: [src/e9tool/e9metadata.cpp]() (referenced in e9action.cpp)
- E9Compile script: [e9compile.sh]()
- Custom stdlib: [examples/stdlib.c]()

### JSON-RPC Interface

- Message documentation: [doc/e9patch-programming-guide.md:181-575]()
- E9Patch JSON-RPC parser: [src/e9patch/e9api.cpp]() (handles `binary`, `trampoline`, `patch`, etc.)
- Message handler: [src/e9patch/e9patch.cpp]() (main event loop)

### Plugin API

- Plugin structure: [src/e9tool/e9action.h:34-48]()
- Plugin loading: [src/e9tool/e9frontend.cpp]() (contains `openPlugin()`)
- Context structure: [src/e9tool/e9plugin.h]()
- Plugin invocation in matching: [src/e9tool/e9action.cpp:619-673]()
- Plugin invocation in patching: [src/e9tool/e9action.cpp:1583-1649]()

Sources: [src/e9tool/e9action.h:1-482](), [src/e9tool/e9action.cpp:1-100](), [doc/e9patch-programming-guide.md:1-1200]()

---

# Page: E9Tool Frontend

# E9Tool Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



The E9Tool Frontend is the primary user interface and processing component of the E9Patch binary rewriting system. It handles command-line input, binary disassembly, instruction matching, and coordinates with the E9Patch backend to perform the actual binary rewriting operations. This page describes the architecture, components, and workflow of the E9Tool Frontend.

For information about the backend system that performs the actual binary modifications, see [E9Patch Backend](#4).

## Architecture Overview

E9Tool serves as the frontend for the E9Patch binary rewriting system. It provides a high-level interface for users to specify which instructions to match in a binary and how to patch them. The frontend communicates with the E9Patch backend through a JSON-RPC interface to perform the actual binary modifications.

```mermaid
flowchart TD
    User["User"]-->|"Command-line\nArguments"|E9Tool["E9Tool Frontend"]
    E9Tool-->|"Binary Parsing\nDisassembly\nMatching"|InternalProcessing["Internal Processing"]
    E9Tool-->|"JSON-RPC\nMessages"|E9Patch["E9Patch Backend"]
    E9Patch-->OutputBinary["Patched Binary"]

    subgraph "Frontend Components"
        CLI["Command-line Parser"]
        BinaryParser["Binary Parser (ELF)"]
        MatchSystem["Instruction Matcher"]
        PatchSpec["Patch Specification"]
        BackendComm["Backend Communication"]
    end

    E9Tool---Frontend Components
```

Sources: [src/e9tool/e9tool.cpp:11-21](), [src/e9tool/e9frontend.cpp:22-42]()

## Core Components

The E9Tool Frontend consists of several key components that work together to process binaries, match instructions, and coordinate patching operations.

### Command Line Interface

E9Tool's command-line interface processes user options to specify what to patch and how to patch it. The primary options include:

- `-M/--match`: Specifies which instructions to match
- `-P/--patch`: Specifies how to patch matching instructions
- `--format`: Controls output format (binary, json, patch)
- `-O`: Sets optimization level (0-3 or s)
- `-c`: Sets compression level (0-9)
- Various control flags like `-CFR` (Control Flow Recovery) and `-100` (100% matching)

The command-line processing is primarily handled in the `main_2` function in `e9tool.cpp`.

```mermaid
flowchart TD
    CLI["Command-line Arguments"]-->OptionParsing["Option Parsing\n(getopt_long)"]
    OptionParsing-->|"Match Expressions"|MatchParsing["Match Parsing"]
    OptionParsing-->|"Patch Expressions"|PatchParsing["Patch Parsing"]
    OptionParsing-->|"General Options"|BackendOptions["Backend Options"]
    OptionParsing-->|"Output Options"|FormatOptions["Format Options"]
    
    MatchParsing-->|"Generates"|Actions["Action Objects"]
    PatchParsing-->|"Generates"|Patches["Patch Objects"]
    
    Actions-->|"Input to"|Workflow["E9Tool Workflow"]
    Patches-->|"Input to"|Workflow
    BackendOptions-->|"Configure"|BackendProcess["Backend Process"]
    FormatOptions-->|"Configure"|OutputGeneration["Output Generation"]
```

Sources: [src/e9tool/e9tool.cpp:693-971](), [src/e9tool/e9tool.cpp:52-66]()

### Binary Parsing

E9Tool parses the input binary (primarily ELF files) to extract information needed for instruction matching and patching. The binary parsing functionality is encapsulated in the `parseELF` function at [src/e9tool/e9frontend.cpp:885](), which builds an `ELF` structure containing all relevant information. The main entry point `parseBinary` at [src/e9tool/e9frontend.cpp:2152]() handles both ELF and PE formats.

**Key parsing components:**

| Component | Function | Description |
|-----------|----------|-------------|
| ELF Header | `parseELF` | Validates magic numbers, architecture (x86_64), binary type |
| Sections | `parseELF` | Extracts section headers, identifies executable sections |
| Symbols | `parseSymbols` | Parses symbol tables (`.symtab`, `.dynsym`) |
| GOT | `parseGOT` | Extracts Global Offset Table entries |
| PLT | `parsePLT` | Parses Procedure Linkage Table entries |

The `ELF` structure at [src/e9tool/e9elf.h:82-134]() serves as the central repository for parsed binary information:

```mermaid
flowchart TD
    InputBinary["Input Binary\n(ELF/PE)"]-->|"parseBinary()"|BinaryParser["Binary Format\nDetection"]
    BinaryParser-->|"ELF format"|ELFParser["parseELF()\n[e9frontend.cpp:885]"]
    BinaryParser-->|"PE format"|PEParser["parsePE()\n[e9frontend.cpp:1699]"]
    
    ELFParser-->|"Builds"|ELFStruct["ELF Structure\n[e9elf.h:82]"]
    PEParser-->|"Converts to"|ELFStruct
    
    subgraph "ELF Structure Contents"
        Data["data: uint8_t*\nsize: size_t\nbase: intptr_t"]
        Sections["sections:\nSectionInfo\n[e9tool.h:52]"]
        Symbols["dynsyms, syms:\nSymbolInfo\n[e9tool.h:53]"]
        Tables["got: GOTInfo\nplt: PLTInfo\n[e9tool.h:54-55]"]
        Metadata["type: BinaryType\nreloc: bool\ndynlink: bool"]
    end
    
    ELFStruct---ELF Structure Contents
    
    ELFStruct-->|"Input for"|Disassembly["Disassembly via Zydis"]
    Disassembly-->|"Generates"|Instructions["Instruction List:\nvector<Instr>"]
    Instructions-->|"Input for"|Matching["matchEval()\nInstruction Matching"]
```

Sources: [src/e9tool/e9frontend.cpp:885-1025](), [src/e9tool/e9frontend.cpp:2152-2241](), [src/e9tool/e9elf.h:82-134](), [src/e9tool/e9tool.h:52-55]()

### Disassembly Engine

E9Tool uses the **Zydis disassembler** for x86-64 instruction decoding. Zydis is integrated as a static library (`libZydis.a`) and provides comprehensive x86-64 instruction analysis. The disassembly process is handled by `disassemble` at [src/e9tool/e9frontend.cpp:1337]().

**Disassembly workflow:**

```mermaid
flowchart TD
    ExeSections["Executable Sections\n(from ELF.exes)"]-->|"For each section"|Disasm["disassemble()\n[e9frontend.cpp:1337]"]
    
    Disasm-->|"Zydis decoder"|Decode["ZydisDecoderDecodeInstruction()"]
    Decode-->|"Parse instruction"|Analyze["getInstrInfo()\n[e9x86_64.cpp:1647]"]
    
    Analyze-->|"Extract"|OpInfo["Operand Info:\ntype, access, size"]
    Analyze-->|"Extract"|RegInfo["Register Usage:\nreads, writes"]
    Analyze-->|"Extract"|MemInfo["Memory Operands:\nseg, base, index, scale"]
    
    OpInfo-->InstrInfo["InstrInfo Structure\n[e9x86_64.h:1217]"]
    RegInfo-->InstrInfo
    MemInfo-->InstrInfo
    
    InstrInfo-->InstrList["Instruction List:\nvector<Instr>\n[e9tool.cpp:1799]"]
    
    subgraph "InstrInfo Fields"
        Addr["address: intptr_t"]
        Mnem["mnemonic: Mnemonic"]
        Ops["op[]: OpInfo[MAX_OP]"]
        Regs["regs, reads, writes"]
        Bytes["bytes[]: uint8_t"]
    end
    
    InstrInfo---InstrInfo Fields
```

The disassembler can be overridden using the `--use-disasm` option at [src/e9tool/e9tool.cpp:921-922](), which allows integration with external disassemblers via CSV files.

Sources: [src/e9tool/e9frontend.cpp:1337-1408](), [src/e9tool/e9tool.cpp:921-922](), [src/e9tool/e9x86_64.cpp:1647]()

### Control Flow Recovery

E9Tool implements a conservative **Control Flow Recovery (CFR)** analysis to identify jump/call targets, basic blocks, and functions. This is enabled with the `-CFR` or `-X` option at [src/e9tool/e9tool.cpp:769-771]().

**CFR Components:**

| Component | Function | Description |
|-----------|----------|-------------|
| Targets | `buildTargets` | Identifies all jump/call target addresses |
| Basic Blocks | `buildBBs` | Constructs basic block boundaries |
| Functions | `buildFs` | Detects function entries using heuristics |

```mermaid
flowchart TD
    Instructions["Instruction List"]-->|"buildTargets()\n[e9cfg.cpp]"|Targets["Targets:\nset<intptr_t>"]
    
    Targets-->|"Direct jumps/calls"|DirectTargets["Direct Targets:\nstatic analysis"]
    Targets-->|"Indirect jumps/calls"|IndirectTargets["Indirect Targets:\nheuristics"]
    
    Targets-->|"buildBBs()"|BBAnalysis["Basic Block\nAnalysis"]
    
    BBAnalysis-->|"Split at"|BBBoundaries["BB Boundaries:\n- Function entries\n- Jump targets\n- After control flow"]
    
    BBBoundaries-->|"Creates"|BBs["Basic Blocks:\nmap<intptr_t, BB>"]
    
    Targets-->|"buildFs()"|FuncAnalysis["Function\nAnalysis"]
    
    FuncAnalysis-->|"Heuristics"|FuncDetection["Function Detection:\n- ENDBR64 instructions\n- Call targets\n- Symbol information\n- Prologue patterns"]
    
    FuncDetection-->|"Creates"|Funcs["Functions:\nmap<intptr_t, F>"]
    
    subgraph "BB Structure [e9types.h:135]"
        BBEntry["entry: bool"]
        BBExit["exit: bool"]
        BBAddr["addr: intptr_t"]
        BBLen["len: size_t"]
    end
    
    BBs---BB Structure [e9types.h:135]
    
    subgraph "F Structure [e9types.h:153]"
        FAddr["addr: intptr_t"]
        FSize["size: size_t"]
        FName["name: const char*"]
    end
    
    Funcs---F Structure [e9types.h:153]
```

The CFR information can be overridden using `--use-targets` at [src/e9tool/e9tool.cpp:924-925]() for integration with external analysis tools.

**CFR Heuristics:**
- **ENDBR64 detection**: Intel CET indirect branch tracking markers
- **Call target analysis**: Addresses targeted by `call` instructions
- **Prologue patterns**: Common function entry sequences
- **Symbol table**: Symbol information from `.symtab` section

Sources: [src/e9tool/e9tool.cpp:769-771](), [src/e9tool/e9tool.cpp:924-925](), [src/e9tool/e9types.h:135-154]()

### Matching System

The matching system implements a Domain Specific Language (DSL) that allows users to specify which instructions should be patched using Boolean expressions. The DSL is parsed at [src/e9tool/e9action.cpp:1412]() by `parseMatch()` and evaluated at [src/e9tool/e9action.cpp:329]() by `matchEval()`.

**Matching DSL Grammar:**

```
MATCH ::= EXPR
EXPR  ::= VALUE | VARIABLE | defined(EXPR) | (EXPR)
        | not EXPR | EXPR and EXPR | EXPR or EXPR
        | EXPR == EXPR | EXPR != EXPR | EXPR < EXPR | ...
        | EXPR + EXPR | EXPR - EXPR | EXPR * EXPR | ...
```

**Key Matching Components:**

| Component | Structure/Function | File | Description |
|-----------|-------------------|------|-------------|
| Parser | `Parser` class | [e9parser.h:157-186]() | Tokenizes and parses match expressions |
| Expression Tree | `MatchExpr` | [e9action.h:361-387]() | Represents parsed expression as AST |
| Evaluator | `matchEval()` | [e9action.cpp:329]() | Evaluates expression against instruction |
| Variables | `MatchVar` | [e9action.h:272-289]() | Represents instruction properties |
| Values | `MatchVal` | [e9action.h:88-167]() | Represents literal values |

```mermaid
flowchart TD
    MatchSpec["Match Specification:\n-M 'expression'"]-->|"parseMatch()\n[e9action.cpp:1412]"|Parser["Parser\n[e9parser.h:157]"]
    
    Parser-->|"getToken()"|Tokenizer["Tokenizer:\nTOKEN_* values"]
    Tokenizer-->|"Builds"|ExprTree["MatchExpr Tree\n[e9action.h:361]"]
    
    ExprTree-->|"Tree structure"|OpNode["MatchOp:\nMATCH_OP_AND/OR/NOT\nMATCH_OP_EQ/NEQ/LT\nMATCH_OP_ADD/SUB/MUL"]
    ExprTree-->|"Leaf nodes"|ArgNode["MatchArg:\nMatchVar or MatchVal"]
    
    subgraph "Match Variables [e9action.h:272]"
        VarKind["match: MatchKind\n(MATCH_MNEMONIC, etc)"]
        VarIdx["i, j: int\n(operand index)"]
        VarField["field: MatchField\n(type, size, access)"]
    end
    
    ArgNode---Match Variables [e9action.h:272]
    
    InstrInfo["InstrInfo\n[e9x86_64.h:1217]"]-->|"matchEval()\n[e9action.cpp:329]"|Evaluator["Match Evaluator"]
    ExprTree-->|"Evaluate"|Evaluator
    
    Evaluator-->|"getOperandValue()"|OpAccess["Operand Access:\ntype, size, reg, mem"]
    Evaluator-->|"getRegValue()"|RegAccess["Register Access:\nreads, writes"]
    Evaluator-->|"matchArg()"|ValueCompare["Value Comparison"]
    
    Evaluator-->|"true/false"|MatchResult["Match Result:\nboolean"]
    
    MatchResult-->|"Collected in"|MatchCache["Matching Cache:\nmap<Matching*, size_t>"]
```

**Example Match Expressions:**
- `jmp`: Matches all jump instructions (uses `MATCH_JUMP`)
- `mnemonic == "mov"`: Matches MOV instructions
- `op[0].type == reg`: Matches instructions with register operand
- `addr >= 0x400000 and addr < 0x500000`: Address range matching
- `asm =~ /.*%rax.*/`: Regular expression matching on assembly string

The matching system evaluates expressions lazily, caching results in `Matching` structures at [src/e9tool/e9tool.cpp:423-453]().

Sources: [src/e9tool/e9action.cpp:1412](), [src/e9tool/e9action.cpp:329-437](), [src/e9tool/e9parser.h:157-186](), [src/e9tool/e9action.h:361-387](), [src/e9tool/e9action.h:272-289](), [src/e9tool/e9tool.cpp:423-453]()

### Patching System

The patching system specifies how to modify matched instructions. Patch specifications are parsed by `parsePatch()` at [src/e9tool/e9action.cpp:1074]() and converted into `Patch` structures at [src/e9tool/e9action.h:407-455]().

**Patch Types:**

| Type | Constant | Description | Function |
|------|----------|-------------|----------|
| Empty | `PATCH_EMPTY` | No-op placeholder | - |
| Break | `PATCH_BREAK` | Control flow break | - |
| Trap | `PATCH_TRAP` | INT3 trap instruction | `sendTrapTrampolineMessage` |
| Print | `PATCH_PRINT` | Print instruction info | `sendPrintTrampolineMessage` |
| Exit | `PATCH_EXIT` | Terminate process | `sendExitTrampolineMessage` |
| Signal | `PATCH_SIGNAL` | Raise signal | `sendSignalTrampolineMessage` |
| Call | `PATCH_CALL` | Call instrumentation function | `sendMetadata` |
| Plugin | `PATCH_PLUGIN` | Custom plugin behavior | Plugin functions |

```mermaid
flowchart TD
    PatchSpec["Patch Specification:\n-P 'specification'"]-->|"parsePatch()\n[e9action.cpp:1074]"|Parser["Patch Parser"]
    
    Parser-->|"Parse patch kind"|PatchKind["Patch Kind Detection"]
    
    PatchKind-->|"print"|PrintPatch["PATCH_PRINT\nsendPrintTrampolineMessage()"]
    PatchKind-->|"trap"|TrapPatch["PATCH_TRAP\nsendTrapTrampolineMessage()"]
    PatchKind-->|"exit(N)"|ExitPatch["PATCH_EXIT\nsendExitTrampolineMessage()"]
    PatchKind-->|"signal(N)"|SignalPatch["PATCH_SIGNAL\nsendSignalTrampolineMessage()"]
    PatchKind-->|"call FUNC(...)"|CallPatch["PATCH_CALL\nparseCallPatch()"]
    PatchKind-->|"plugin(...)"|PluginPatch["PATCH_PLUGIN\nPlugin API"]
    
    CallPatch-->|"Parse arguments"|ArgParsing["Argument Parsing:\nparseArguments()\n[e9action.cpp:764]"]
    
    ArgParsing-->|"Creates"|Arguments["Argument Structures:\nvector<Argument>"]
    
    subgraph "Argument Types [e9types.h:237]"
        ArgReg["ARGUMENT_REG"]
        ArgImm["ARGUMENT_IMM"]
        ArgMem["ARGUMENT_MEM"]
        ArgAddr["ARGUMENT_ADDR"]
        ArgAsm["ARGUMENT_ASM"]
        ArgState["ARGUMENT_STATE"]
    end
    
    Arguments---Argument Types [e9types.h:237]
    
    CallPatch-->|"Creates"|CallInfo["Call Object:\nfilename, entry, ABI"]
    
    CallInfo-->|"sendMetadata()\n[e9metadata.cpp:1752]"|Metadata["Metadata Generation"]
    
    Metadata-->|"Generates"|Trampoline["Trampoline Template:\nregister saves\nargument setup\nfunction call\nregister restores"]
    
    PrintPatch-->|"JSON-RPC"|Backend["E9Patch Backend"]
    TrapPatch-->|"JSON-RPC"|Backend
    ExitPatch-->|"JSON-RPC"|Backend
    SignalPatch-->|"JSON-RPC"|Backend
    Trampoline-->|"JSON-RPC"|Backend
    PluginPatch-->|"JSON-RPC"|Backend
    
    Backend-->|"Applies"|PatchedBinary["Patched Binary"]
```

**Patch Position:**

Patches can be applied at three positions (defined in `PatchPos` at [src/e9tool/e9tool.h:72-78]()):
- `POS_BEFORE`: Before instruction execution
- `POS_REPLACE`: Replace instruction entirely
- `POS_AFTER`: After instruction execution

Sources: [src/e9tool/e9action.cpp:1074-1408](), [src/e9tool/e9action.h:407-455](), [src/e9tool/e9tool.h:72-78](), [src/e9tool/e9types.h:237](), [src/e9tool/e9metadata.cpp:1752]()

### Metadata Generation

For `PATCH_CALL` patches, E9Tool generates detailed metadata that describes how to set up the call trampoline. This is handled by `sendMetadata()` at [src/e9tool/e9metadata.cpp:1752]().

**Metadata Components:**

```mermaid
flowchart TD
    CallPatch["Call Patch:\ncall FUNC(args)"]-->|"sendMetadata()\n[e9metadata.cpp:1752]"|MetadataGen["Metadata Generator"]
    
    MetadataGen-->|"Analyze arguments"|ArgAnalysis["Argument Analysis"]
    
    ArgAnalysis-->|"For each arg"|ArgType["Determine Argument Type"]
    
    ArgType-->|"Register"|RegArg["ARGUMENT_REG:\nExtract register value"]
    ArgType-->|"Immediate"|ImmArg["ARGUMENT_IMM:\nExtract constant value"]
    ArgType-->|"Memory"|MemArg["ARGUMENT_MEM:\nCalculate effective address"]
    ArgType-->|"Address"|AddrArg["ARGUMENT_ADDR:\nInstruction address"]
    ArgType-->|"Assembly"|AsmArg["ARGUMENT_ASM:\nAssembly string"]
    ArgType-->|"State"|StateArg["ARGUMENT_STATE:\nCPU state pointer"]
    
    ArgAnalysis-->|"Creates"|CallInfo["CallInfo Structure:\nABI, register usage"]
    
    CallInfo-->|"sendPush()"|SaveRegs["Save Registers:\nPush used registers"]
    CallInfo-->|"sendLoadArg()"|LoadArgs["Load Arguments:\nSet up %rdi, %rsi, etc"]
    CallInfo-->|"sendCall()"|CallFunc["Call Function:\nGenerate call instruction"]
    CallInfo-->|"sendPop()"|RestoreRegs["Restore Registers:\nPop saved registers"]
    
    SaveRegs-->|"Generates"|TrampolineCode["Trampoline Code:\nByte sequences"]
    LoadArgs-->|"Generates"|TrampolineCode
    CallFunc-->|"Generates"|TrampolineCode
    RestoreRegs-->|"Generates"|TrampolineCode
    
    TrampolineCode-->|"sendDefinition()"|JSONOutput["JSON-RPC Output:\nTrampoline message"]
    
    subgraph "CallInfo [e9metadata.cpp:40]"
        RSave["rsave: int*\nCaller-save registers"]
        RegInfo["info: map<Register, RegInfo>\nRegister state tracking"]
        RPush["pushed: vector<Register>\nPush order"]
    end
    
    CallInfo---CallInfo [e9metadata.cpp:40]
```

**Register Management:**

The metadata generator tracks register usage to minimize overhead:
1. **Caller-save registers**: Automatically saved/restored based on ABI
2. **Clobbered registers**: Marked as modified by the call
3. **Used registers**: Marked as needed by arguments

The `CallInfo` class at [src/e9tool/e9metadata.cpp:40-357]() manages this state, implementing helper methods:
- `push()`: Emulate register save
- `pop()`: Emulate register restore
- `getScratch()`: Find available scratch register
- `isSaved()`, `isClobbered()`, `isUsed()`: Query register state

Sources: [src/e9tool/e9metadata.cpp:1752](), [src/e9tool/e9metadata.cpp:40-357](), [src/e9tool/e9types.h:237-283]()

### Backend Communication

E9Tool communicates with the E9Patch backend using a JSON-RPC protocol. This communication involves several message types:

- Binary message: Specifies the input binary
- Options message: Passes command-line options to the backend
- Trampoline message: Defines trampolines
- Instruction message: Identifies instructions to patch
- Emit message: Requests generation of the output binary

The communication is handled primarily through the `send*Message` functions in `e9frontend.cpp`.

```mermaid
flowchart LR
    E9Tool["E9Tool Frontend"]-->|"1. Binary Message"|Backend["E9Patch Backend"]
    E9Tool-->|"2. Options Message"|Backend
    E9Tool-->|"3. Trampoline Messages"|Backend
    E9Tool-->|"4. Instruction Messages"|Backend
    E9Tool-->|"5. Patch Messages"|Backend
    E9Tool-->|"6. Emit Message"|Backend
    
    Backend-->|"Patched Binary"|Output["Output File"]
    
    subgraph "Message Flow"
        direction TB
        Init["Initialization\n(Binary/Options)"]-->Templates["Trampoline Templates"]
        Templates-->Instructions["Instruction Specifications"]
        Instructions-->Patches["Patch Applications"]
        Patches-->Finalize["Finalization\n(Emit)"]
    end
```

Sources: [src/e9tool/e9frontend.cpp:132-357](), [src/e9tool/e9tool.cpp:100-161]()

## Plugin System

E9Tool includes a plugin system that allows extending its functionality. Plugins can provide custom matching and patching behavior through a defined API.

Key components of the plugin system include:

- Plugin loading and initialization
- Event notification for instruction processing
- Custom match and patch functions
- Plugin context management

```mermaid
flowchart TD
    PluginFile["Plugin .so File"]-->|"dlopen()"|Loader["Plugin Loader"]
    Loader-->|"Creates"|PluginObj["Plugin Object"]
    
    PluginObj-->|"Calls"|InitFunc["e9_plugin_init()"]
    InitFunc-->|"Creates"|Context["Plugin Context"]
    
    E9ToolMain["E9Tool Main Process"]-->|"For each instruction"|EventNotify["notifyPlugins()"]
    EventNotify-->|"Calls"|EventFunc["e9_plugin_event()"]
    
    E9ToolMain-->|"For matching"|MatchCall["matchPlugins()"]
    MatchCall-->|"Calls"|MatchFunc["e9_plugin_match()"]
    
    E9ToolMain-->|"For patching"|PatchFunc["e9_plugin_patch()"]
    
    E9ToolMain-->|"At end"|FiniFunc["e9_plugin_fini()"]
```

Sources: [src/e9tool/e9tool.cpp:165-222](), [src/e9tool/e9tool.cpp:227-271]()

## Workflow

The E9Tool Frontend follows a multi-stage workflow from command-line processing to backend communication. The main entry point is `main_2()` at [src/e9tool/e9tool.cpp:694]().

```mermaid
sequenceDiagram
    participant User
    participant main_2 as main_2()<br/>[e9tool.cpp:694]
    participant parseELF as parseELF()<br/>[e9frontend.cpp:885]
    participant disassemble as disassemble()<br/>[e9frontend.cpp:1337]
    participant matchEval as matchEval()<br/>[e9action.cpp:329]
    participant sendMetadata as sendMetadata()<br/>[e9metadata.cpp:1752]
    participant Backend as E9Patch Backend
    
    User->>main_2: ./e9tool -M 'expr' -P 'spec' binary
    
    Note over main_2: Stage 1: Parse Options
    main_2->>main_2: getopt_long_only()<br/>[e9tool.cpp:757]
    main_2->>main_2: parseMatch() for -M<br/>[e9tool.cpp:982]
    main_2->>main_2: parsePatch() for -P<br/>[e9tool.cpp:989]
    
    Note over main_2: Stage 2: Parse Binary
    main_2->>parseELF: Parse input binary
    parseELF-->>main_2: ELF structure
    
    Note over main_2: Stage 3: Initialize Backend
    main_2->>Backend: spawnBackend()<br/>[e9tool.cpp:101]
    main_2->>Backend: sendBinaryMessage()<br/>[e9frontend.cpp:288]
    main_2->>Backend: sendOptionsMessage()<br/>[e9frontend.cpp:307]
    
    Note over main_2: Stage 4: Initialize Plugins
    main_2->>main_2: initPlugins()<br/>[e9tool.cpp:261]
    
    Note over main_2: Stage 5: Disassemble Binary
    main_2->>disassemble: Disassemble executable sections
    disassemble->>disassemble: ZydisDecoderDecodeInstruction()
    disassemble->>disassemble: getInstrInfo()<br/>[e9x86_64.cpp:1647]
    disassemble-->>main_2: Instruction list (vector<Instr>)
    
    Note over main_2: Stage 6: Build CFR (if -CFR)
    opt CFR Mode
        main_2->>main_2: buildTargets()<br/>[e9tool.cpp:2157]
        main_2->>main_2: buildBBs()<br/>[e9tool.cpp:2175]
        main_2->>main_2: buildFs()<br/>[e9tool.cpp:2193]
    end
    
    Note over main_2: Stage 7: Send Trampolines
    main_2->>Backend: sendEmptyTrampolineMessage()
    main_2->>Backend: sendTrapTrampolineMessage()
    main_2->>Backend: sendPrintTrampolineMessage()
    opt Call Patches
        main_2->>sendMetadata: Generate call metadata
        sendMetadata-->>main_2: Trampoline code
        main_2->>Backend: sendTrampolineMessage()
    end
    
    Note over main_2: Stage 8: Match & Patch
    loop For each instruction
        main_2->>matchEval: Evaluate match expressions
        matchEval-->>main_2: Match result (bool)
        
        alt Instruction matches
            main_2->>Backend: sendInstructionMessage()<br/>[e9frontend.cpp:328]
        end
    end
    
    Note over main_2: Stage 9: Send Patches
    loop For matching instructions (reverse order)
        main_2->>Backend: sendPatchMessage()<br/>[e9tool.cpp:2335]
    end
    
    Note over main_2: Stage 10: Emit Output
    main_2->>Backend: sendEmitMessage()<br/>[e9frontend.cpp:347]
    main_2->>Backend: waitBackend()<br/>[e9tool.cpp:141]
    Backend-->>User: Patched binary file
```

**Key Workflow Stages:**

| Stage | Function | Line | Description |
|-------|----------|------|-------------|
| 1 | Option Parsing | [e9tool.cpp:754-935]() | Parse command-line arguments |
| 2 | Binary Parsing | [e9tool.cpp:963-967]() | Parse input binary (ELF/PE) |
| 3 | Backend Init | [e9tool.cpp:1043-1109]() | Spawn and initialize E9Patch |
| 4 | Plugin Init | [e9tool.cpp:261-271]() | Initialize loaded plugins |
| 5 | Disassembly | [e9tool.cpp:1799-2149]() | Disassemble executable sections |
| 6 | CFR Analysis | [e9tool.cpp:2157-2217]() | Build targets/BBs/functions |
| 7 | Trampolines | [e9tool.cpp:2227-2313]() | Send trampoline definitions |
| 8 | Matching | [e9tool.cpp:2314-2331]() | Match instructions |
| 9 | Patching | [e9tool.cpp:2332-2351]() | Send patch messages (reverse order) |
| 10 | Emission | [e9tool.cpp:2352-2356]() | Generate patched binary |

Sources: [src/e9tool/e9tool.cpp:694-2356](), [src/e9tool/e9frontend.cpp:885](), [src/e9tool/e9frontend.cpp:1337](), [src/e9tool/e9action.cpp:329](), [src/e9tool/e9metadata.cpp:1752]()

## Key Data Structures

The E9Tool Frontend uses several important data structures to represent and process information:

### Action Structure

Actions represent the combination of match expressions and patch specifications:

```mermaid
classDiagram
    class Action {
        MatchExpr* match
        vector~const Patch*~ patch
    }
    
    class MatchExpr {
        MatchOp op
        MatchExpr* lhs
        MatchExpr* rhs
        MatchArg arg
    }
    
    class Patch {
        const char* name
        PatchKind kind
        PatchPos pos
        union {
            int status
            int signal
        }
        const char* filename
        const char* entry
        CallABI abi
        CallJump jump
    }
    
    Action --> "1" MatchExpr: match
    Action --> "*" Patch: patch
```

Sources: [src/e9tool/e9action.h:988-1003](), [src/e9tool/e9action.h:358-388](), [src/e9tool/e9action.h:405-429]()

### ELF Structure

The `ELF` structure represents the parsed binary file and contains all the information needed for disassembly and matching:

```mermaid
classDiagram
    class ELF {
        const char* filename
        const uint8_t* data
        size_t size
        intptr_t base
        intptr_t end
        SectionInfo sections
        SymbolInfo dynsyms
        SymbolInfo syms
        GOTInfo got
        PLTInfo plt
        BinaryType type
        bool reloc
        bool dynlink
    }
    
    class SectionInfo {
        map~const char*, const Elf64_Shdr*~
    }
    
    class SymbolInfo {
        map~const char*, const Elf64_Sym*~
    }
    
    ELF --> "1" SectionInfo: sections
    ELF --> "1" SymbolInfo: dynsyms
    ELF --> "1" SymbolInfo: syms
```

Sources: [src/e9tool/e9elf.h:82-134]()

### Backend Structure

The `Backend` structure represents the connection to the E9Patch backend:

```mermaid
classDiagram
    class Backend {
        FILE* out
        pid_t pid
    }
```

Sources: [src/e9tool/e9tool.cpp:71-75]()

## Integration Points

E9Tool Frontend integrates with various components of the system:

1. **User Interface**: Through command-line options and arguments
2. **E9Patch Backend**: Via JSON-RPC communication for binary rewriting
3. **Plugin System**: Through the plugin API for custom matching and patching
4. **Binary Analysis Tools**: Through CSV file integration for disassembly and control flow information

```mermaid
flowchart TD
    User["User"]-->|"Command-line\nInterface"|E9Tool["E9Tool Frontend"]
    
    E9Tool-->|"JSON-RPC"|E9Patch["E9Patch Backend"]
    
    E9Tool-->|"Plugin API"|Plugins["Custom Plugins"]
    
    ExternalTools["External Binary\nAnalysis Tools"]-->|"CSV Files"|E9Tool
    
    E9Tool-->|"E9Compile"|Instrumentation["Instrumentation\nBinaries"]
    
    E9Patch-->PatchedBinary["Patched Binary"]
```

Sources: [src/e9tool/e9tool.cpp:693-735](), [src/e9tool/e9frontend.cpp:285-358](), [src/e9tool/e9tool.cpp:165-222]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This page documents the command-line interface provided by the `e9tool` binary. The `e9tool` executable is the primary user-facing frontend that accepts command-line arguments, parses them, and orchestrates the binary rewriting process by communicating with the `e9patch` backend via JSON-RPC messages.

## Overview

The `e9tool` command-line interface is implemented in [src/e9tool/e9tool.cpp](), with the main entry point in the `main_2` function [src/e9tool/e9tool.cpp:694-935](). The interface uses GNU `getopt_long` for option parsing [src/e9tool/e9tool.cpp:757-758]() and processes options defined in the `Option` enum [src/e9tool/e9tool.cpp:623-653]().

**Command Format:**
```
e9tool -M MATCH -P PATCH [OPTIONS] INPUT_BINARY
```

**Key Components:**
- **Option Parser**: Processes command-line arguments using `getopt_long` with `long_options` array [src/e9tool/e9tool.cpp:702-732]()
- **Action Builder**: Constructs `Action` objects from `-M`/`-P` pairs [src/e9tool/e9tool.cpp:972-996]()
- **Backend Spawner**: Forks and executes `e9patch` process via `spawnBackend` [src/e9tool/e9tool.cpp:101-136]()
- **Message Sender**: Transmits JSON-RPC messages through `FILE *out` stream [src/e9tool/e9tool.cpp:1090-1289]()

```mermaid
flowchart TD
    main_2["main_2()"] --> getopt_long["getopt_long() loop"]
    getopt_long --> ProcessOpts["Process each option\n(lines 761-934)"]
    ProcessOpts --> BuildActions["Build Action objects\n(lines 972-996)"]
    BuildActions --> ParseELF["parseELF()\nBinary analysis"]
    ParseELF --> spawnBackend["spawnBackend()\nFork e9patch process"]
    spawnBackend --> SendBinary["sendBinaryMessage()"]
    SendBinary --> SendOptions["sendOptionsMessage()"]
    SendOptions --> SendInstr["sendInstructionMessage()\nfor each instruction"]
    SendInstr --> SendPatch["Send patch messages"]
    SendPatch --> SendEmit["sendEmitMessage()"]
    SendEmit --> waitBackend["waitBackend()"]
```

Sources: [src/e9tool/e9tool.cpp:694-1289](), [src/e9tool/e9frontend.cpp:133-358]()

## Basic Usage

The basic usage of E9Tool follows this pattern:

```
e9tool -M MATCH -P PATCH [options] binary
```

Where:
- `binary` is the input binary file to be rewritten (executable or shared object)
- `-M MATCH` specifies which instructions to match for patching 
- `-P PATCH` specifies how the matching instructions should be patched
- `[options]` are additional configuration parameters

The default output is written to `a.out` for executables or `a.so` for shared libraries, but this can be changed with the `-o` option.

Sources: [src/e9tool/e9tool.cpp:936-961](), [doc/e9tool-user-guide.md:47-60]()

## Option Categories

The `e9tool` command-line options are defined in the `Option` enum [src/e9tool/e9tool.cpp:623-653]() and the `long_options` array [src/e9tool/e9tool.cpp:702-732](). Options are categorized as follows:

```mermaid
flowchart TD
    Options["Option enum\n(lines 623-653)"]
    Options --> Core["Core Options\nOPTION_MATCH\nOPTION_PATCH\nOPTION_OUTPUT"]
    Options --> Mode["Mode Options\nOPTION_CFR\nOPTION_100\nOPTION_TRAP_ALL"]
    Options --> Format["Format Options\nOPTION_FORMAT\nOPTION_COMPRESSION"]
    Options --> Debug["Debug Options\nOPTION_DEBUG\nOPTION_DUMP_ALL"]
    Options --> Advanced["Advanced Options\nOPTION_PLUGIN\nOPTION_USE_DISASM\nOPTION_USE_TARGETS"]
```

Sources: [src/e9tool/e9tool.cpp:623-653](), [src/e9tool/e9tool.cpp:702-732]()

### Input and Output Options

These options control input binary processing and output file generation:

| Option | Code Constant | Handled At | Description |
|--------|---------------|------------|-------------|
| `-o FILE`<br/>`--output=FILE` | `OPTION_OUTPUT` | [lines 862-864]() | Sets `option_output` string. Default determined by binary type [lines 1045-1059]() |
| `--format=FORMAT` | `OPTION_FORMAT` | [lines 800-811]() | Sets `option_format` to `binary`, `json`, `patch`, `patch.gz`, `patch.bz2`, or `patch.xz` |
| `--executable` | `OPTION_EXECUTABLE` | [lines 797-798]() | Sets `option_executable = true` for ELF type resolution [lines 964-965]() |
| `--shared` | `OPTION_SHARED` | [lines 890-891]() | Sets `option_shared = true` for ELF type resolution [lines 964-965]() |
| `-s`<br/>`--static-loader` | `OPTION_STATIC_LOADER` | [lines 893-895]() | Adds `--loader-static` to backend options [lines 1121-1122]() |

Sources: [src/e9tool/e9tool.cpp:800-811](), [src/e9tool/e9tool.cpp:862-895](), [src/e9tool/e9tool.cpp:1045-1122]()

### Matching and Patching Options

These options define which instructions to match and how to patch them. Multiple `-M`/`-P` pairs can be specified to create multiple `Action` objects [src/e9tool/e9tool.cpp:972-996]():

| Option | Code Constant | Handled At | Description |
|--------|---------------|------------|-------------|
| `-M EXPR`<br/>`--match=EXPR` | `OPTION_MATCH` | [lines 821-833]() | Adds match expression to `option_match` vector. Parsed by `parseMatch()` [line 982]() |
| `-P TRAMP`<br/>`--patch=TRAMP` | `OPTION_PATCH` | [lines 835-844]() | Adds patch specification to `option_patch` vector. Parsed by `parsePatch()` [line 989]() |
| `-E RANGE`<br/>`--exclude=RANGE` | `OPTION_EXCLUDE` | [lines 793-795]() | Adds exclusion range to `option_exclude`. Parsed by `parseExclude()` [line 1012]() |
| `--plt` | `OPTION_PLT` | [lines 846-847]() | Sets `option_plt = true` to enable PLT patching |
| `--syntax=SYNTAX` | `OPTION_SYNTAX` | [lines 897-904]() | Sets `option_intel_syntax` boolean (true for `intel`, false for `ATT`) |

**Action Building Process:**

```mermaid
flowchart LR
    OptMatch["-M expressions\nin option_match"] --> BuildAction["Build Action objects\n(lines 972-996)"]
    OptPatch["-P specifications\nin option_patch"] --> BuildAction
    BuildAction --> ParseMatch["parseMatch()\nCreate MatchExpr"]
    BuildAction --> ParsePatch["parsePatch()\nCreate Patch objects"]
    ParseMatch --> ActionObj["Action object\n(match, patch[])"]
    ParsePatch --> ActionObj
    ActionObj --> ActionsVec["actions vector\nstd::vector<Action*>"]
```

Sources: [src/e9tool/e9tool.cpp:821-904](), [src/e9tool/e9tool.cpp:972-996](), [src/e9tool/e9action.cpp:475-1103]()

### Optimization and Performance Options

These options control backend optimization strategies and are translated into backend option arguments [src/e9tool/e9tool.cpp:1129-1169]():

| Option | Code Constant | Handled At | Backend Options Generated |
|--------|---------------|------------|---------------------------|
| `-O0` | (via `-O` handling) | [lines 866-876]() | `-Oprologue=0`, `-Oprologue-size=0`, `-Oepilogue=0`, `-Oepilogue-size=0`, `-Opeephole=false`, `-Oorder=false`, `-Oscratch-stack=false`, `--mem-granularity=128` |
| `-O1` | (via `-O` handling) | [lines 866-876]() | `-Oprologue=0`, `-Oprologue-size=0`, `-Oepilogue=8`, `-Oepilogue-size=16`, `-Oorder=false`, `-Opeephole=true`, `-Oscratch-stack=true`, `--mem-granularity=128` |
| `-O2` | (via `-O` handling) | [lines 866-876]() | `-Oprologue=0`, `-Oprologue-size=0`, `-Oepilogue=32`, `-Oepilogue-size=64`, `-Oorder=true`, `-Opeephole=true`, `-Oscratch-stack=true`, `--mem-granularity=128` (default) |
| `-O3` | (via `-O` handling) | [lines 866-876]() | `--batch`, `-Oprologue=64`, `-Oprologue-size=512`, `-Oepilogue=64`, `-Oepilogue-size=512`, `-Oorder=true`, `-Opeephole=true`, `-Oscratch-stack=true` |
| `-Os` | (via `-O` handling) | [lines 866-876]() | `-Oprologue=0`, `-Oprologue-size=0`, `-Oepilogue=0`, `-Oepilogue-size=0`, `-Oorder=false`, `-Opeephole=true`, `-Oscratch-stack=true`, `--mem-granularity=4096` |
| `-c N` | `OPTION_COMPRESSION` | [lines 773-776]() | Sets `option_compression_level` (0-9). Determines `--mem-mapping-size` value from `mapping_size` array [lines 1114-1119]() |

**Optimization Level Processing:**

```mermaid
flowchart TD
    OptLevel["option_optimization_level\n(lines 738, 866-876)"] --> Switch["Switch on level\n(lines 1129-1169)"]
    Switch --> O0["Case '0':\nDisable optimization"]
    Switch --> O1["Case '1':\nConservative opts"]
    Switch --> O2["Case '2':\nStandard opts (default)"]
    Switch --> O3["Case '3':\nAggressive opts"]
    Switch --> Os["Case 's':\nSize optimization"]
    O0 --> PushOpts["Push options to\noptions vector"]
    O1 --> PushOpts
    O2 --> PushOpts
    O3 --> PushOpts
    Os --> PushOpts
    PushOpts --> SendOpts["sendOptionsMessage()\n(line 1172)"]
```

Sources: [src/e9tool/e9tool.cpp:773-776](), [src/e9tool/e9tool.cpp:866-876](), [src/e9tool/e9tool.cpp:1114-1172]()

### Mode Options

These options control the binary rewriting mode and trap insertion behavior:

| Option | Code Constant | Handled At | Effect |
|--------|---------------|------------|--------|
| `--CFR`<br/>`-X` | `OPTION_CFR` | [lines 769-771]() | Sets `option_CFR = true`. Adds `-OCFR=true` to backend options [lines 1127-1128]() |
| `--100` | `OPTION_100` | [lines 763-764]() | Sets `option_100 = true`. Adds `--tactic-B0` to backend options [lines 1125-1126]() |
| `--trap-all` | `OPTION_TRAP_ALL` | [lines 918-919]() | Sets `option_trap_all = true`. Adds `--trap-all` to backend options [lines 1123-1124]() |
| `--trap=ADDR` | `OPTION_TRAP` | [lines 906-916]() | Parses address with `strtoul()`, inserts into `option_trap` set (type `std::set<intptr_t>`) |

**CFR Mode:** When enabled, the `option_CFR` flag triggers control flow recovery analysis which enables more aggressive optimizations in the backend. This improves performance but requires CFR heuristics [lines 769-771, 1127-1128]().

**100% Mode:** When enabled, the `option_100` flag forces the backend to use the `B0` tactic (trap instruction) as a fallback, ensuring all matching instructions are patched even at the cost of performance [lines 763-764, 1125-1126]().

Sources: [src/e9tool/e9tool.cpp:763-771](), [src/e9tool/e9tool.cpp:906-919](), [src/e9tool/e9tool.cpp:1123-1128]()

### Debugging and Analysis Options

These options control debugging output and analysis behavior:

| Option | Code Constant | Handled At | Effect |
|--------|---------------|------------|--------|
| `--debug` | `OPTION_DEBUG` | [lines 786-787]() | Sets `option_debug = true` enabling `debug()` messages [src/e9tool/e9frontend.cpp:113-128]() |
| `--dump-all` | `OPTION_DUMP_ALL` | [lines 789-791]() | Sets `option_targets`, `option_bbs`, `option_fs`, `option_dump_all` to true |
| `--no-warnings` | `OPTION_NO_WARNINGS` | [lines 878-879]() | Sets `option_no_warnings = true` disabling `warning()` messages [src/e9tool/e9frontend.cpp:95-108]() |
| `--Dsync=N` | `OPTION_DSYNC` | [lines 778-780]() | Sets `option_sync` (0-65535) controlling disassembly synchronization |
| `--Dthreshold=N` | `OPTION_DTHRESHOLD` | [lines 782-784]() | Sets `option_threshold` (0-10) controlling disassembly threshold |
| `--use-disasm=FILE` | `OPTION_USE_DISASM` | [lines 921-922]() | Sets `option_use_disasm` to CSV file path for external disassembly |
| `--use-targets=FILE` | `OPTION_USE_TARGETS` | [lines 924-925]() | Sets `option_use_targets` to CSV file path for external target analysis |

Sources: [src/e9tool/e9tool.cpp:778-791](), [src/e9tool/e9tool.cpp:878-879](), [src/e9tool/e9tool.cpp:921-925]()

## Command Processing Implementation

The command processing workflow is implemented in the `main_2()` function [src/e9tool/e9tool.cpp:694-1289](). The following sequence shows the execution flow:

```mermaid
sequenceDiagram
    participant main_2 as main_2()
    participant getopt as getopt_long()
    participant parseBinary as parseBinary()
    participant spawnBackend as spawnBackend()
    participant backend as e9patch process
    
    main_2->>getopt: Parse argv (lines 754-935)
    Note over getopt: Process each option<br/>Build option_actions
    getopt-->>main_2: optind = input file index
    
    main_2->>parseBinary: Parse input binary (line 967)
    Note over parseBinary: Returns ELF* with sections,<br/>symbols, phdrs, etc.
    parseBinary-->>main_2: ELF *elf
    
    main_2->>main_2: Build Action objects<br/>(lines 972-996)
    Note over main_2: parseMatch() and parsePatch()<br/>for each -M/-P pair
    
    main_2->>spawnBackend: Fork backend (line 1088)
    Note over spawnBackend: fork() + execvp("e9patch")
    spawnBackend-->>main_2: Backend pid and FILE *out
    
    main_2->>backend: sendBinaryMessage() (line 1109)
    main_2->>backend: sendOptionsMessage() (line 1172)
    
    loop For each instruction to patch
        main_2->>backend: sendInstructionMessage()
        main_2->>backend: Send patch messages
    end
    
    main_2->>backend: sendEmitMessage() (line 1289)
    main_2->>main_2: waitBackend() (line 1291)
    Note over main_2: Wait for backend to finish<br/>Check exit status
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `main_2()` | [lines 694-1295]() | Main entry point, orchestrates entire process |
| `spawnBackend()` | [lines 101-136]() | Forks and executes `e9patch` binary |
| `waitBackend()` | [lines 141-161]() | Waits for backend process and checks exit status |
| `parseBinary()` | [src/e9tool/e9frontend.cpp:2042-2211]() | Parses ELF/PE binary, returns `ELF*` structure |
| `parseMatch()` | [src/e9tool/e9action.cpp:1106-1124]() | Parses match expression string into `MatchExpr*` |
| `parsePatch()` | [src/e9tool/e9action.cpp:1127-1269]() | Parses patch specification string into `Patch*` |

Sources: [src/e9tool/e9tool.cpp:694-1295](), [src/e9tool/e9tool.cpp:101-161](), [src/e9tool/e9frontend.cpp:2042-2211]()

## Option Parsing Loop

The option parsing is implemented using GNU `getopt_long_only()` [src/e9tool/e9tool.cpp:757]() with the `long_options` array:

```mermaid
flowchart TD
    Start["main_2() line 694"] --> InitOpts["Initialize option variables\n(lines 735-752)"]
    InitOpts --> GetOptLoop["getopt_long_only() loop\n(lines 754-934)"]
    GetOptLoop --> SwitchOpt["Switch on opt\n(lines 761-934)"]
    SwitchOpt --> SetVars["Set option variables\noption_*, etc."]
    SetVars --> GetOptLoop
    GetOptLoop --> |"opt < 0"| ValidateArgs["Validate arguments\n(lines 936-959)"]
    ValidateArgs --> ParseBinary["parseBinary(argv[optind])\n(line 967)"]
    ParseBinary --> BuildActions["Build actions vector\n(lines 972-996)"]
    BuildActions --> ParseExcludes["Parse exclusions\n(lines 1009-1040)"]
    ParseExcludes --> SpawnBackend["spawnBackend()\n(line 1088)"]
```

**Long Options Definition:**

The `long_options` array [lines 702-732]() maps option strings to `Option` enum values:

```c
static const struct option long_options[] =
{
    {"100",           no_arg,  nullptr, OPTION_100},
    {"backend",       req_arg, nullptr, OPTION_BACKEND},
    {"CFR",           no_arg,  nullptr, OPTION_CFR},
    // ... (30+ options defined)
    {nullptr,         no_arg,  nullptr, 0}
};
```

**Option Processing:**

Each option case in the switch statement [lines 761-934]() sets global or local variables that are later used to:
1. Build `Action` objects from match/patch pairs
2. Generate backend option strings in the `options` vector
3. Configure binary parsing (executable vs shared object)
4. Control output format and compression

Sources: [src/e9tool/e9tool.cpp:702-732](), [src/e9tool/e9tool.cpp:754-996]()

## Usage Examples

Basic usage patterns with corresponding command-line syntax:

**Example 1: Print all jump instructions**
```bash
e9tool -M 'jmp' -P print xterm
```
- Sets `option_match = {"jmp"}` and `option_patch = {"print"}`
- Creates `Action` with `parseMatch("jmp")` and `parsePatch("print")`

**Example 2: Instrument memory reads**
```bash
e9tool -M 'op[0].access == r' -P 'entry(addr, op[0])@memtrace.so' -o instrumented.out xterm
```
- Match expression evaluates operand access type
- Calls `entry()` function in `memtrace.so` with instruction address and operand
- Output written to `instrumented.out` (via `option_output`)

**Example 3: CFR mode with call instrumentation**
```bash
e9tool --CFR -M 'call' -P 'entry()@counter.so' xterm
```
- `option_CFR = true` adds `-OCFR=true` to backend options
- Enables control flow recovery for better performance

**Example 4: Optimization and compression**
```bash
e9tool -c 6 -O3 -M 'asm=/xor.*/' -P print xterm
```
- `option_compression_level = 6` sets `--mem-mapping-size=131072` [line 1118]()
- `option_optimization_level = '3'` enables aggressive optimization [lines 1161-1169]()
- Match expression uses regex to match XOR instructions

**Example 5: Exclude section from patching**
```bash
e9tool -M 'true' -P print -E '.plt' xterm
```
- `-E '.plt'` parsed by `parseExclude()` to create `Exclude` struct
- Instructions in `.plt` section skipped during patching [lines 514-531]()

Sources: [src/e9tool/e9tool.cpp:822-844](), [src/e9tool/e9tool.cpp:1114-1169](), [src/e9tool/e9tool.cpp:514-531]()

## Exit Status

The e9tool command returns the following exit status codes:

| Code | Description |
|------|-------------|
| 0 | Success |
| 1 | Error (with error message printed to stderr) |

If an error occurs during processing, e9tool will print an error message to stderr and exit with status 1.

Sources: [src/e9tool/e9frontend.cpp:75-90]()

---

# Page: Disassembly and Instruction Analysis

# Disassembly and Instruction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9x86_64.cpp](src/e9tool/e9x86_64.cpp)
- [test/regtest/14.in](test/regtest/14.in)
- [test/regtest/condjump.in](test/regtest/condjump.in)
- [test/regtest/reads_rflags.in](test/regtest/reads_rflags.in)
- [test/regtest/write_bug.exp](test/regtest/write_bug.exp)
- [test/regtest/write_bug.in](test/regtest/write_bug.in)

</details>



## Purpose and Scope

This page documents E9Tool's disassembly and instruction analysis subsystem, which uses the Zydis library to decode x86-64 instructions and extract semantic information. This analysis forms the foundation for all subsequent matching and patching operations.

For information about how disassembled instructions are matched against user-defined patterns, see [Matching System](#3.3). For details on control flow analysis built on top of disassembly, see [Control Flow Recovery](#3.5).

## Overview

E9Tool performs two-stage disassembly:
1. **Minimal decoding** - Fast linear scan to determine instruction boundaries
2. **Full decoding** - Detailed analysis to extract operands, registers, flags, and encoding details

This approach allows E9Tool to efficiently scan large binaries while performing detailed analysis only when needed.

Sources: [src/e9tool/e9x86_64.cpp:1-120]()

## Disassembly Pipeline

```mermaid
graph TB
    subgraph "Initialization"
        Init["initDisassembler()"]
        DecoderInit["ZydisDecoderInit<br/>decoder & decoder_minimal"]
        FormatterInit["ZydisFormatterInit<br/>ATT or Intel syntax"]
    end
    
    subgraph "Minimal Decode Phase"
        Binary["Binary Data<br/>(uint8_t*)"]
        Decode["decode()<br/>Fast boundary detection"]
        Instr["Instr Structure<br/>{address, offset, size, data}"]
    end
    
    subgraph "Full Decode Phase"
        GetInfo["getInstrInfo()"]
        ZydisFull["ZydisDecoderDecodeFull<br/>Operands & metadata"]
        Convert["Type Conversion<br/>Zydis → E9Tool"]
        InstrInfo["InstrInfo Structure<br/>Complete analysis"]
    end
    
    subgraph "Instruction Representation"
        Mnemonic["Mnemonic & Category"]
        Operands["Operands<br/>OpInfo[8]"]
        Registers["Register Sets<br/>read/write/condread/condwrite"]
        Flags["CPU Flags<br/>read/write"]
        Encoding["Encoding Offsets<br/>rex/vex/modrm/sib/disp/imm"]
        String["Disassembly String"]
    end
    
    Init --> DecoderInit
    Init --> FormatterInit
    
    Binary --> Decode
    Decode --> Instr
    
    Instr --> GetInfo
    GetInfo --> ZydisFull
    ZydisFull --> Convert
    Convert --> InstrInfo
    
    InstrInfo --> Mnemonic
    InstrInfo --> Operands
    InstrInfo --> Registers
    InstrInfo --> Flags
    InstrInfo --> Encoding
    InstrInfo --> String
```

Sources: [src/e9tool/e9x86_64.cpp:42-82](), [src/e9tool/e9x86_64.cpp:85-120](), [src/e9tool/e9x86_64.cpp:122-373]()

## Zydis Integration

E9Tool integrates the Zydis disassembler library through a thin wrapper layer that converts Zydis types to E9Tool's internal representation.

### Initialization

The `initDisassembler()` function initializes Zydis with the following configuration:

| Component | Configuration |
|-----------|---------------|
| Machine Mode | `ZYDIS_MACHINE_MODE_LONG_64` (x86-64) |
| Stack Width | `ZYDIS_STACK_WIDTH_64` (64-bit) |
| Minimal Decoder | Enabled for fast boundary detection |
| Formatter Style | ATT or Intel syntax (configurable) |
| Formatter Options | Force size prefixes, relative RIP-relative addresses, disabled padding |

Sources: [src/e9tool/e9x86_64.cpp:48-82]()

### Decoders

E9Tool maintains two separate Zydis decoder instances:

```mermaid
graph LR
    subgraph "Decoder Instances"
        DecoderMinimal["decoder_minimal<br/>ZYDIS_DECODER_MODE_MINIMAL"]
        DecoderFull["decoder<br/>Full mode"]
    end
    
    subgraph "Usage"
        LinearScan["Linear Scan<br/>Instruction boundaries"]
        DetailedAnalysis["Detailed Analysis<br/>Operands & semantics"]
    end
    
    DecoderMinimal --> LinearScan
    DecoderFull --> DetailedAnalysis
    
    LinearScan -.->|Fast| Performance["O(n) scan"]
    DetailedAnalysis -.->|Selective| Performance
```

**decoder_minimal**: Used by `decode()` for rapid instruction boundary detection during linear disassembly. Only extracts instruction length.

**decoder**: Used by `getInstrInfo()` for complete instruction analysis including operands, register usage, and encoding details.

Sources: [src/e9tool/e9x86_64.cpp:42-44](), [src/e9tool/e9x86_64.cpp:55-60]()

## Instruction Representation

### Instr Structure

The `Instr` structure represents a minimal instruction descriptor used during linear disassembly:

| Field | Type | Description |
|-------|------|-------------|
| `address` | `size_t` | Virtual address of instruction |
| `offset` | `size_t` | File offset of instruction |
| `size` | `size_t` | Instruction length in bytes |
| `data` | `bool` | True if byte cannot be decoded as instruction |

Sources: [src/e9tool/e9x86_64.cpp:87-119]()

### InstrInfo Structure

The `InstrInfo` structure contains comprehensive instruction analysis:

```mermaid
graph TB
    InstrInfo["InstrInfo"]
    
    subgraph "Basic Information"
        Addr["address: intptr_t"]
        Off["offset: off_t"]
        Size["size: size_t"]
        Mnem["mnemonic: Mnemonic"]
        Cat["category: uint16_t"]
        Rel["relative: bool<br/>Has PC-relative operand"]
    end
    
    subgraph "Operands"
        OpArr["op[8]: OpInfo[]"]
        OpCount["count.op: unsigned"]
    end
    
    subgraph "Register Usage"
        RegsRead["regs.read[]"]
        RegsWrite["regs.write[]"]
        RegsCondRead["regs.condread[]"]
        RegsCondWrite["regs.condwrite[]"]
    end
    
    subgraph "CPU Flags"
        FlagsRead["flags.read: uint8_t"]
        FlagsWrite["flags.write: uint8_t"]
    end
    
    subgraph "Encoding Details"
        EncSize["encoding.size.disp/imm"]
        EncOff["encoding.offset.rex/vex/evex/opcode/modrm/sib/disp/imm"]
    end
    
    subgraph "String Representation"
        StrInstr["string.instr: char[256]<br/>Disassembly"]
        StrMnem["string.mnemonic: const char*"]
        StrSec["string.section: const char*"]
    end
    
    InstrInfo --> Addr
    InstrInfo --> Off
    InstrInfo --> Size
    InstrInfo --> Mnem
    InstrInfo --> Cat
    InstrInfo --> Rel
    InstrInfo --> OpArr
    InstrInfo --> OpCount
    InstrInfo --> RegsRead
    InstrInfo --> RegsWrite
    InstrInfo --> RegsCondRead
    InstrInfo --> RegsCondWrite
    InstrInfo --> FlagsRead
    InstrInfo --> FlagsWrite
    InstrInfo --> EncSize
    InstrInfo --> EncOff
    InstrInfo --> StrInstr
    InstrInfo --> StrMnem
    InstrInfo --> StrSec
```

Sources: [src/e9tool/e9x86_64.cpp:125-373]()

## Operand Analysis

### OpInfo Structure

Each operand is represented by an `OpInfo` structure:

| Field | Description |
|-------|-------------|
| `type` | Operand type: `OPTYPE_REG`, `OPTYPE_MEM`, `OPTYPE_IMM` |
| `access` | Access mode: `ACCESS_READ`, `ACCESS_WRITE` |
| `size` | Operand size in bytes |
| **For OPTYPE_REG** |
| `reg` | Register identifier |
| **For OPTYPE_MEM** |
| `mem.seg` | Segment register |
| `mem.disp` | Displacement (int32_t) |
| `mem.base` | Base register |
| `mem.index` | Index register |
| `mem.scale` | Scale factor (1, 2, 4, 8) |
| **For OPTYPE_IMM** |
| `imm` | Immediate value (int64_t) |

### Operand Type Classification

```mermaid
graph TB
    Operand["Operand"]
    
    subgraph "Register Operand"
        Reg["OPTYPE_REG"]
        RegVal["reg: Register"]
    end
    
    subgraph "Memory Operand"
        Mem["OPTYPE_MEM"]
        MemCalc["Address = seg:base + index*scale + disp"]
        MemSeg["mem.seg: Segment"]
        MemBase["mem.base: Base register"]
        MemIdx["mem.index: Index register"]
        MemScale["mem.scale: 1/2/4/8"]
        MemDisp["mem.disp: int32_t"]
    end
    
    subgraph "Immediate Operand"
        Imm["OPTYPE_IMM"]
        ImmVal["imm: int64_t"]
        ImmRel["May be PC-relative"]
    end
    
    Operand --> Reg
    Operand --> Mem
    Operand --> Imm
    
    Reg --> RegVal
    Mem --> MemCalc
    MemCalc --> MemSeg
    MemCalc --> MemBase
    MemCalc --> MemIdx
    MemCalc --> MemScale
    MemCalc --> MemDisp
    Imm --> ImmVal
    Imm --> ImmRel
```

Sources: [src/e9tool/e9x86_64.cpp:296-326]()

### Access Mode Detection

E9Tool tracks operand access patterns by analyzing Zydis operand actions:

| Zydis Action | E9Tool Mapping |
|--------------|----------------|
| `ZYDIS_OPERAND_ACTION_READ` | `ACCESS_READ` |
| `ZYDIS_OPERAND_ACTION_WRITE` | `ACCESS_WRITE` |
| `ZYDIS_OPERAND_ACTION_CONDREAD` | `ACCESS_READ` (conditional) |
| `ZYDIS_OPERAND_ACTION_CONDWRITE` | `ACCESS_WRITE` (conditional) |

Special case: NOP instructions have all access modes cleared to avoid false dependencies.

Sources: [src/e9tool/e9x86_64.cpp:247-257](), [src/e9tool/e9x86_64.cpp:321-323]()

## Register and Flag Tracking

### Register Classification

Instructions are analyzed to determine register usage across four categories:

```mermaid
graph TB
    Instruction["Instruction Analysis"]
    
    subgraph "Register Usage Categories"
        Read["regs.read[]<br/>Registers read<br/>Includes implicit & memory operands"]
        Write["regs.write[]<br/>Registers written<br/>Includes outputs"]
        CondRead["regs.condread[]<br/>Conditionally read<br/>Based on flags/conditions"]
        CondWrite["regs.condwrite[]<br/>Conditionally written<br/>Based on flags/conditions"]
    end
    
    subgraph "Sources"
        ExplicitOp["Explicit Operands<br/>In instruction encoding"]
        ImplicitOp["Implicit Operands<br/>Architectural behavior"]
        MemOp["Memory Operands<br/>base/index/segment"]
    end
    
    Instruction --> Read
    Instruction --> Write
    Instruction --> CondRead
    Instruction --> CondWrite
    
    ExplicitOp --> Read
    ExplicitOp --> Write
    ImplicitOp --> Read
    ImplicitOp --> Write
    MemOp --> Read
```

**Memory operand register extraction**: For memory operands, E9Tool automatically extracts and records segment, base, and index registers in the `regs.read[]` array, even though they may not be explicit in the disassembly syntax.

Sources: [src/e9tool/e9x86_64.cpp:230-287]()

### CPU Flags Analysis

E9Tool tracks RFLAGS register usage at bit-level granularity:

| Flag Bit | Mask | Zydis Mapping |
|----------|------|---------------|
| CF (Carry) | `FLAG_CF` | `ZYDIS_CPUFLAG_CF` |
| PF (Parity) | `FLAG_PF` | `ZYDIS_CPUFLAG_PF` |
| AF (Auxiliary) | `FLAG_AF` | `ZYDIS_CPUFLAG_AF` |
| ZF (Zero) | `FLAG_ZF` | `ZYDIS_CPUFLAG_ZF` |
| SF (Sign) | `FLAG_SF` | `ZYDIS_CPUFLAG_SF` |
| OF (Overflow) | `FLAG_OF` | `ZYDIS_CPUFLAG_OF` |

The analysis distinguishes between:
- **flags.read**: Flags tested by the instruction (e.g., conditional jumps)
- **flags.write**: Flags modified by the instruction (includes set_0, set_1, modified, undefined)

Sources: [src/e9tool/e9x86_64.cpp:194-228]()

## Instruction Encoding Information

### Encoding Structure

E9Tool extracts detailed encoding information useful for instruction relocation and modification:

```mermaid
graph LR
    subgraph "Encoding Offsets (from instruction start)"
        Rex["rex: int8_t<br/>REX prefix offset"]
        Vex["vex: int8_t<br/>VEX prefix offset"]
        Evex["evex: int8_t<br/>EVEX prefix offset"]
        Opcode["opcode: uint8_t<br/>After all prefixes"]
        ModRM["modrm: int8_t<br/>ModR/M byte offset"]
        Sib["sib: int8_t<br/>SIB byte offset"]
        Disp["disp: int8_t<br/>Displacement offset"]
        Imm["imm: int8_t<br/>Immediate offset"]
    end
    
    subgraph "Encoding Sizes"
        DispSize["size.disp: int8_t<br/>Displacement size in bytes"]
        ImmSize["size.imm: int8_t<br/>Immediate size in bytes"]
    end
    
    Rex -.-> Vex
    Vex -.-> Evex
    Evex -.-> Opcode
    Opcode -.-> ModRM
    ModRM -.-> Sib
    Sib -.-> Disp
    Disp -.-> Imm
```

**Offset values**: -1 indicates the field is not present in the instruction encoding. Otherwise, the offset is relative to the instruction start address.

**Use case**: These offsets are critical for the instruction relocation engine ([see 4.3](#4.3)) to adjust PC-relative displacements and immediates when instructions are moved.

Sources: [src/e9tool/e9x86_64.cpp:174-192]()

### PC-Relative Detection

The `relative` field in `InstrInfo` indicates whether an instruction contains PC-relative addressing:

- **RIP-relative memory operands**: `base == REGISTER_RIP`
- **Relative immediate operands**: Branch targets, call targets

This information is essential for determining which instructions require relocation when moved to trampolines.

Sources: [src/e9tool/e9x86_64.cpp:173](), [src/e9tool/e9x86_64.cpp:301-302](), [src/e9tool/e9x86_64.cpp:316]()

## Type Conversion System

E9Tool converts Zydis enumeration types to its own internal representation for independence from the disassembler library.

### Register Conversion

The `convert(ZydisRegister)` function maps Zydis register identifiers to E9Tool `Register` enum:

| Zydis Register Range | E9Tool Mapping |
|---------------------|----------------|
| `ZYDIS_REGISTER_NONE` | `REGISTER_NONE` |
| `ZYDIS_REGISTER_RAX` - `ZYDIS_REGISTER_R15` | 64-bit GPRs |
| `ZYDIS_REGISTER_EAX` - `ZYDIS_REGISTER_R15D` | 32-bit GPRs |
| `ZYDIS_REGISTER_AX` - `ZYDIS_REGISTER_R15W` | 16-bit GPRs |
| `ZYDIS_REGISTER_AL` - `ZYDIS_REGISTER_R15B` | 8-bit GPRs (low) |
| `ZYDIS_REGISTER_AH` - `ZYDIS_REGISTER_BH` | 8-bit GPRs (high) |
| `ZYDIS_REGISTER_XMM0` - `ZYDIS_REGISTER_ZMM31` | Vector registers |
| `ZYDIS_REGISTER_RIP` | `REGISTER_RIP` |
| `ZYDIS_REGISTER_EFLAGS` | `REGISTER_RFLAGS` |

Sources: [src/e9tool/e9x86_64.cpp:382-723]()

### Mnemonic Conversion

The `convert(ZydisMnemonic)` function maps Zydis mnemonic identifiers to E9Tool `Mnemonic` enum, covering all x86-64 instructions from legacy through AVX-512.

Sources: [src/e9tool/e9x86_64.cpp:728-1540]()

### Category Conversion

The `convert(ZydisInstructionCategory, ZydisISAExt)` function combines instruction category and ISA extension information into a single 16-bit value for efficient instruction classification:

| Category Bits | Purpose |
|---------------|---------|
| Lower 8 bits | Instruction category (arithmetic, logic, control flow, etc.) |
| Upper 8 bits | ISA extension (SSE, AVX, AVX2, AVX-512, etc.) |

Sources: [src/e9tool/e9x86_64.cpp:1545-1844]()

## Decode Process Details

### Minimal Decode (Fast Path)

The `decode()` function performs minimal instruction decoding:

```mermaid
sequenceDiagram
    participant Code as "Binary Code"
    participant Decode as "decode()"
    participant Zydis as "ZydisDecoderDecodeInstruction<br/>decoder_minimal"
    participant Instr as "Instr"
    
    Code->>Decode: code, size, offset, address
    Decode->>Zydis: Decode minimal
    alt Success
        Zydis-->>Decode: D.length
        Decode->>Instr: address, offset, size, data=false
    else Decode failure
        Decode->>Instr: address, offset, size=1, data=true
    end
    Decode-->>Code: Updated pointers
```

**Performance optimization**: Minimal decoding is O(n) with respect to binary size and processes only the instruction prefix, opcode, and ModR/M bytes necessary to determine instruction length.

**Data bytes**: When decoding fails, E9Tool treats the byte as data (`data=true`) and advances by 1 byte to resynchronize.

Sources: [src/e9tool/e9x86_64.cpp:87-120]()

### Full Decode (Detailed Analysis)

The `getInstrInfo()` function performs complete instruction analysis:

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant GetInfo as "getInstrInfo()"
    participant Section as "Section Lookup"
    participant Zydis as "ZydisDecoderDecodeFull<br/>decoder"
    participant Convert as "Type Conversion"
    participant Format as "ZydisFormatterFormatInstruction"
    participant Info as "InstrInfo"
    
    Caller->>GetInfo: elf, Instr, InstrInfo
    GetInfo->>Section: Binary search for section
    Section-->>GetInfo: Elf64_Shdr*
    GetInfo->>Zydis: Decode with operands
    Zydis-->>GetInfo: D, operands[ZYDIS_MAX_OPERAND_COUNT]
    GetInfo->>Convert: Mnemonic, Category, Registers
    Convert-->>GetInfo: E9Tool types
    GetInfo->>GetInfo: Extract operands
    GetInfo->>GetInfo: Extract register usage
    GetInfo->>GetInfo: Extract flag usage
    GetInfo->>GetInfo: Extract encoding details
    GetInfo->>Format: Format instruction string
    Format-->>GetInfo: Disassembly text
    GetInfo->>Info: Populate all fields
```

**Section lookup**: Binary search through `elf->exes[]` to find the containing section, which provides the section name for context.

**Operand order**: E9Tool reverses operand order for ATT syntax to match source-destination ordering conventions.

Sources: [src/e9tool/e9x86_64.cpp:125-373]()

## String Formatting

### Disassembly String Generation

E9Tool uses Zydis formatter to generate human-readable disassembly strings:

| Format Style | Configuration |
|--------------|---------------|
| ATT Syntax | `ZYDIS_FORMATTER_STYLE_ATT` (default) |
| Intel Syntax | `ZYDIS_FORMATTER_STYLE_INTEL` (--syntax intel) |
| Size Prefixes | Always shown (`FORCE_SIZE = ZYAN_TRUE`) |
| RIP-relative | Show as relative (`FORCE_RELATIVE_RIPREL = ZYAN_TRUE`) |
| Padding | Disabled for all components |

**ATT syntax correction**: For indirect jumps and calls, Zydis omits the required `*` prefix in ATT syntax. E9Tool post-processes the string to insert it.

Sources: [src/e9tool/e9x86_64.cpp:62-82](), [src/e9tool/e9x86_64.cpp:341-371]()

## Integration with Matching System

The instruction analysis results are used extensively by the matching system ([see 3.3](#3.3)):

```mermaid
graph LR
    subgraph "InstrInfo Fields"
        Mnem["mnemonic"]
        Cat["category"]
        Ops["op[]"]
        Regs["regs.*"]
        Flags["flags.*"]
        Addr["address"]
        Size["size"]
    end
    
    subgraph "Match Expressions (examples)"
        Match1["asm == 'push %rax'"]
        Match2["mnemonic == 'jmp'"]
        Match3["op[0].type == 'mem'"]
        Match4["rax in writes"]
        Match5["rflags in reads"]
    end
    
    Mnem --> Match2
    Ops --> Match3
    Regs --> Match4
    Flags --> Match5
    Addr -.-> Match1
    Size -.-> Match1
```

**Example match expressions**:
- `jcc` - Matches conditional jumps by category
- `rflags in reads` - Uses flag analysis
- `imm[0] == 0x6 && %r9 in writes` - Combines operand and register analysis

Sources: [test/regtest/condjump.in:1](), [test/regtest/reads_rflags.in:1](), [test/regtest/write_bug.in:1]()

---

# Page: Matching System

# Matching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



The **Matching System** is E9Tool's domain-specific language (DSL) for specifying which instructions should be instrumented. It provides a flexible expression language that can query instruction properties (mnemonics, operands, addresses, etc.) and combine them using Boolean and arithmetic operators. The system parses user-supplied match expressions into an abstract syntax tree, evaluates them against each instruction during the analysis phase, and caches the results for efficient patching.

For information about the patching language (what to do with matched instructions), see [Patching System](#3.4). For details on control-flow analysis that provides additional matching attributes, see [Control Flow Recovery](#3.5).

---

## System Architecture

The matching system sits at the core of E9Tool's instruction selection pipeline. It receives match expressions from the command line (`-M` flag), parses them into an abstract syntax tree, and evaluates them against each disassembled instruction.

```mermaid
graph TB
    subgraph "Input"
        CLI["Command Line<br/>-M 'expression'"]
    end
    
    subgraph "Parsing Phase"
        Parser["Parser<br/>e9parser.cpp"]
        TokenStream["Token Stream"]
        ParseMatch["parseMatch()<br/>e9action.cpp"]
    end
    
    subgraph "Match Expression Tree"
        MatchExpr["MatchExpr<br/>Expression Nodes"]
        MatchArg["MatchArg<br/>Arguments"]
        MatchVal["MatchVal<br/>Constant Values"]
        MatchVar["MatchVar<br/>Instruction Variables"]
    end
    
    subgraph "Evaluation Phase"
        InstrLoop["Instruction Loop<br/>e9tool.cpp:458"]
        MatchEval["matchEval()<br/>e9action.cpp"]
        GetValue["getValue()<br/>Extract Properties"]
    end
    
    subgraph "Result Storage"
        MatchingCache["MatchingCache<br/>e9tool.cpp:449"]
        Actions["Action Vector<br/>Per Instruction"]
    end
    
    CLI --> Parser
    Parser --> TokenStream
    TokenStream --> ParseMatch
    ParseMatch --> MatchExpr
    MatchExpr --> MatchArg
    MatchArg --> MatchVal
    MatchArg --> MatchVar
    
    MatchExpr --> InstrLoop
    InstrLoop --> MatchEval
    MatchEval --> GetValue
    MatchEval --> MatchingCache
    MatchingCache --> Actions
    
    style MatchExpr fill:#f9f9f9
    style MatchEval fill:#f9f9f9
```

**Sources:** [src/e9tool/e9tool.cpp:458-468](), [src/e9tool/e9action.cpp:290-383](), [src/e9tool/e9action.h:361-387]()

The matching process follows these steps:

1. **Parse**: Convert DSL string into token stream
2. **Build AST**: Construct expression tree from tokens
3. **Evaluate**: Walk instruction stream, evaluate expression for each
4. **Cache**: Store results in `MatchingCache` for efficient lookup
5. **Apply**: Use cached results during patching phase

---

## Match Expression Data Structures

The matching system uses a hierarchical data structure to represent expressions as abstract syntax trees.

```mermaid
graph TB
    MatchExpr["MatchExpr<br/>{op, arg/lhs, rhs}"]
    MatchArg["MatchArg<br/>{inst, val/var}"]
    MatchVal["MatchVal<br/>{type, value}"]
    MatchVar["MatchVar<br/>{match, set, idx, field}"]
    
    MatchOp["MatchOp<br/>MATCH_OP_*"]
    MatchInst["MatchInst<br/>INST_VAL/VAR/EMPTY"]
    MatchType["MatchType<br/>TYPE_INTEGER/STRING/..."]
    MatchKind["MatchKind<br/>MATCH_ADDRESS/SIZE/..."]
    
    MatchExpr -->|"op"| MatchOp
    MatchExpr -->|"arg (if leaf)"| MatchArg
    MatchExpr -->|"lhs, rhs (if binary)"| MatchExpr
    
    MatchArg -->|"inst"| MatchInst
    MatchArg -->|"val (if INST_VAL)"| MatchVal
    MatchArg -->|"var (if INST_VAR)"| MatchVar
    
    MatchVal -->|"type"| MatchType
    MatchVar -->|"match"| MatchKind
    
    style MatchExpr fill:#e8f4f8
    style MatchArg fill:#fff4e1
    style MatchVal fill:#f0e8f8
    style MatchVar fill:#e8f8e8
```

**Sources:** [src/e9tool/e9action.h:361-387](), [src/e9tool/e9action.h:304-325](), [src/e9tool/e9action.h:86-167](), [src/e9tool/e9action.h:271-289]()

### MatchExpr Structure

`MatchExpr` represents expression nodes in the AST. Each node contains:

| Field | Type | Description |
|-------|------|-------------|
| `op` | `MatchOp` | Operator type (AND, OR, EQ, LT, etc.) |
| `arg` / `lhs` | `MatchArg` / `MatchExpr*` | Left operand (union based on operator) |
| `rhs` | `MatchExpr*` | Right operand (for binary operators) |

**Sources:** [src/e9tool/e9action.h:361-387]()

### MatchArg Structure

`MatchArg` represents arguments to operators, which can be either constants or variables:

| Field | Type | Description |
|-------|------|-------------|
| `inst` | `MatchInst` | Instantiation type: `INST_VAL`, `INST_VAR`, or `INST_EMPTY` |
| `val` | `MatchVal*` | Constant value (if `inst == INST_VAL`) |
| `var` | `MatchVar*` | Variable reference (if `inst == INST_VAR`) |

**Sources:** [src/e9tool/e9action.h:304-325]()

### MatchVal Structure

`MatchVal` represents constant values with a typed union:

| Type Flag | Union Field | Description |
|-----------|-------------|-------------|
| `MATCH_TYPE_INTEGER` | `i` | Integer constant |
| `MATCH_TYPE_STRING` | `str` | String constant |
| `MATCH_TYPE_OPERAND` | `op` | Operand type (imm/reg/mem) |
| `MATCH_TYPE_ACCESS` | `access` | Access type (r/w/rw) |
| `MATCH_TYPE_REGISTER` | `reg` | Register enumeration |
| `MATCH_TYPE_MEMORY` | `mem` | Memory operand specification |
| `MATCH_TYPE_REGEX` | `regex` | Regular expression pattern |
| `MATCH_TYPE_SET` | `vals` | Array of values (for `in` operator) |

**Sources:** [src/e9tool/e9action.h:86-167](), [src/e9tool/e9action.h:73-83]()

### MatchVar Structure

`MatchVar` represents references to instruction properties:

| Field | Type | Description |
|-------|------|-------------|
| `set` | `MatchSet` | Instruction set: `MATCH_Is`, `MATCH_BBs`, `MATCH_Fs` |
| `i` | `int` | Set index (e.g., `I[0]`, `BB[1]`) |
| `match` | `MatchKind` | Variable name (e.g., `MATCH_ADDRESS`, `MATCH_SIZE`) |
| `j` | `int` | Variable index (e.g., `op[0]`, `src[1]`) |
| `field` | `MatchField` | Field selector (e.g., `.type`, `.size`) |
| `basename` | `const char*` | CSV basename (for CSV imports) |
| `plugin` | `Plugin*` | Plugin reference (for plugin variables) |

**Sources:** [src/e9tool/e9action.h:271-289](), [src/e9tool/e9action.h:245-250](), [src/e9tool/e9action.h:172-240]()

---

## Match Operators

The matching DSL supports a comprehensive set of operators for building complex match expressions.

### Operator Precedence and Types

```mermaid
graph TB
    subgraph "Comparison Operators"
        EQ["MATCH_OP_EQ<br/>=="]
        NEQ["MATCH_OP_NEQ<br/>!="]
        LT["MATCH_OP_LT<br/>&lt;"]
        LEQ["MATCH_OP_LEQ<br/>&lt;="]
        GT["MATCH_OP_GT<br/>&gt;"]
        GEQ["MATCH_OP_GEQ<br/>&gt;="]
        IN["MATCH_OP_IN<br/>in"]
    end
    
    subgraph "Logical Operators"
        NOT["MATCH_OP_NOT<br/>not"]
        AND["MATCH_OP_AND<br/>and"]
        OR["MATCH_OP_OR<br/>or"]
        DEFINED["MATCH_OP_DEFINED<br/>defined()"]
    end
    
    subgraph "Arithmetic Operators"
        NEG["MATCH_OP_NEG<br/>unary -"]
        ADD["MATCH_OP_ADD<br/>+"]
        SUB["MATCH_OP_SUB<br/>-"]
        MUL["MATCH_OP_MUL<br/>*"]
        DIV["MATCH_OP_DIV<br/>/"]
        MOD["MATCH_OP_MOD<br/>%"]
    end
    
    subgraph "Bitwise Operators"
        BIT_NOT["MATCH_OP_BIT_NOT<br/>~"]
        BIT_AND["MATCH_OP_BIT_AND<br/>&"]
        BIT_OR["MATCH_OP_BIT_OR<br/>|"]
        BIT_XOR["MATCH_OP_BIT_XOR<br/>^"]
        LSHIFT["MATCH_OP_LSHIFT<br/>&lt;&lt;"]
        RSHIFT["MATCH_OP_RSHIFT<br/>&gt;&gt;"]
    end
    
    style AND fill:#e8f4f8
    style EQ fill:#fff4e1
    style ADD fill:#f0e8f8
    style BIT_AND fill:#e8f8e8
```

**Sources:** [src/e9tool/e9action.h:330-356]()

### Operator Table

| Category | Operators | Description |
|----------|-----------|-------------|
| **Logical** | `not`, `and`, `or` | Boolean logic (also `!`, `&&`, `\|\|`) |
| **Comparison** | `==`, `!=`, `<`, `<=`, `>`, `>=` | Value comparison |
| **Set** | `in` | Set membership or subset test |
| **Arithmetic** | `+`, `-`, `*`, `/`, `%` | Integer arithmetic |
| **Bitwise** | `&`, `\|`, `^`, `~`, `<<`, `>>` | Bit manipulation |
| **Special** | `defined()` | Check if value is defined (not undefined) |

**Sources:** [doc/e9tool-user-guide.md:304-348]()

---

## Match Variables and Attributes

Match variables reference properties of instructions, basic blocks, or functions. The variable name determines what property is accessed.

### Instruction Variables

The most commonly used variables reference properties of the current instruction (`I`):

```mermaid
graph LR
    subgraph "Basic Properties"
        addr["addr<br/>Virtual Address"]
        offset["offset<br/>File Offset"]
        size["size<br/>Byte Length"]
        asm["asm<br/>Assembly String"]
        mnemonic["mnemonic<br/>Instruction Name"]
        section["section<br/>Section Name"]
    end
    
    subgraph "Instruction Type"
        jmp["jmp<br/>Is Jump?"]
        jcc["jcc<br/>Is Conditional Jump?"]
        call["call<br/>Is Call?"]
        ret["ret<br/>Is Return?"]
        target["target<br/>Jump/Call Target"]
    end
    
    subgraph "Instruction Format"
        bytes["bytes[i]<br/>Byte Array"]
        rex["rex<br/>REX Prefix"]
        modrm["modrm<br/>ModRM Byte"]
        sib["sib<br/>SIB Byte"]
        disp8["disp8<br/>8-bit Displacement"]
        disp32["disp32<br/>32-bit Displacement"]
        imm8["imm8<br/>8-bit Immediate"]
        imm32["imm32<br/>32-bit Immediate"]
    end
    
    subgraph "Operands"
        op["op[i]<br/>i-th Operand"]
        src["src[i]<br/>i-th Source"]
        dst["dst[i]<br/>i-th Destination"]
        reg["reg[i]<br/>i-th Register"]
        mem["mem[i]<br/>i-th Memory"]
        imm["imm[i]<br/>i-th Immediate"]
    end
    
    subgraph "Extensions"
        x87["x87<br/>FPU Instruction?"]
        mmx["mmx<br/>MMX Instruction?"]
        sse["sse<br/>SSE Instruction?"]
        avx["avx<br/>AVX Instruction?"]
        avx2["avx2<br/>AVX2 Instruction?"]
        avx512["avx512<br/>AVX512 Instruction?"]
    end
```

**Sources:** [doc/e9tool-user-guide.md:354-595](), [src/e9tool/e9action.h:172-240]()

### Operand Fields

Each operand variable (e.g., `op[0]`, `src[1]`) can be further qualified with field selectors:

| Field | Description | Example |
|-------|-------------|---------|
| `.type` | Operand type: `imm`, `reg`, or `mem` | `op[0].type == reg` |
| `.access` | Access pattern: `-`, `r`, `w`, or `rw` | `dst[0].access == w` |
| `.size` | Size in bytes | `mem[0].size == 8` |
| `.seg` | Segment register (memory operands) | `mem[0].seg == fs` |
| `.displ` | Displacement (memory operands) | `mem[0].displ == 0x10` |
| `.base` | Base register (memory operands) | `mem[0].base == rsp` |
| `.index` | Index register (memory operands) | `mem[0].index == rax` |
| `.scale` | Scale factor (memory operands) | `mem[0].scale == 8` |

**Sources:** [doc/e9tool-user-guide.md:456-595](), [src/e9tool/e9action.h:255-267]()

### Basic Block and Function Variables

When control-flow recovery is enabled (see [Control Flow Recovery](#3.5)), additional variables become available:

| Variable | Description |
|----------|-------------|
| `BB[i].addr` | Basic block address |
| `BB[i].size` | Basic block size |
| `BB[i].len` | Number of instructions |
| `BB[i].entry` | Is BB entry? |
| `BB[i].exit` | Is BB exit? |
| `F[i].addr` | Function address |
| `F[i].size` | Function size |
| `F[i].len` | Number of instructions |
| `F[i].name` | Function name |
| `F[i].entry` | Is function entry? |

**Sources:** [doc/e9tool-user-guide.md:597-692]()

---

## Expression Evaluation

The evaluation process walks the expression tree and recursively evaluates each node based on its operator type.

### Evaluation Flow

```mermaid
graph TB
    Start["matchEval(expr, I)<br/>e9action.cpp"]
    
    OpCheck{"expr->op"}
    
    ArgNode["MATCH_OP_ARG<br/>Leaf Node"]
    UnaryNode["Unary Operators<br/>NOT, NEG, BIT_NOT, DEFINED"]
    BinaryNode["Binary Operators<br/>AND, OR, EQ, LT, ADD, etc."]
    
    GetArg["getMatchValue(arg, I)<br/>Extract Value"]
    
    InstCheck{"arg.inst?"}
    ValNode["INST_VAL<br/>Return Constant"]
    VarNode["INST_VAR<br/>Query Instruction"]
    
    GetVar["getValue(var, I)<br/>Extract Property"]
    
    VarCheck{"var.match?"}
    SimpleVar["MATCH_ADDRESS<br/>MATCH_SIZE<br/>etc."]
    OpVar["MATCH_OP<br/>MATCH_SRC<br/>etc."]
    BBVar["MATCH_BB_*<br/>Requires CFR"]
    FVar["MATCH_F_*<br/>Requires CFR"]
    
    Result["Return MatchVal"]
    
    Start --> OpCheck
    
    OpCheck -->|"MATCH_OP_ARG"| ArgNode
    OpCheck -->|"Unary"| UnaryNode
    OpCheck -->|"Binary"| BinaryNode
    
    ArgNode --> GetArg
    GetArg --> InstCheck
    
    InstCheck -->|"INST_VAL"| ValNode
    InstCheck -->|"INST_VAR"| VarNode
    
    ValNode --> Result
    VarNode --> GetVar
    
    GetVar --> VarCheck
    
    VarCheck -->|"Basic"| SimpleVar
    VarCheck -->|"Operand"| OpVar
    VarCheck -->|"BB"| BBVar
    VarCheck -->|"Function"| FVar
    
    SimpleVar --> Result
    OpVar --> Result
    BBVar --> Result
    FVar --> Result
    
    UnaryNode -->|"Recurse"| Start
    BinaryNode -->|"Recurse L/R"| Start
    
    style Start fill:#e8f4f8
    style GetVar fill:#fff4e1
    style Result fill:#e8f8e8
```

**Sources:** [src/e9tool/e9action.cpp:1500-2000]() (estimated location based on file structure)

### Value Extraction

The `getValue()` function extracts instruction properties based on the `MatchVar` specification:

1. **Set Selection**: Determine if querying instruction (`I`), basic block (`BB`), or function (`F`)
2. **Index Resolution**: Resolve set index (e.g., `I[0]` vs `I[-1]`)
3. **Property Access**: Extract the requested property
4. **Field Selection**: If a field is specified (e.g., `.type`), extract subfield

For operand variables, additional logic handles:
- Operand classification (source/destination/immediate/register/memory)
- Operand indexing with bounds checking
- Field extraction from complex operand structures

**Sources:** [src/e9tool/e9action.cpp]() (getValue implementation)

---

## Type System

The matching system includes a simple type system to ensure type-safe operations and comparisons.

### Type Hierarchy

```mermaid
graph TB
    Undefined["MATCH_TYPE_UNDEFINED<br/>Uninitialized"]
    Nil["MATCH_TYPE_NIL<br/>null/nil/_"]
    
    Integer["MATCH_TYPE_INTEGER<br/>intptr_t"]
    String["MATCH_TYPE_STRING<br/>const char*"]
    
    Operand["MATCH_TYPE_OPERAND<br/>OpType enum"]
    Access["MATCH_TYPE_ACCESS<br/>Access enum"]
    Register["MATCH_TYPE_REGISTER<br/>Register enum"]
    Memory["MATCH_TYPE_MEMORY<br/>MemOp struct"]
    
    Regex["MATCH_TYPE_REGEX<br/>std::regex"]
    Set["MATCH_TYPE_SET<br/>MatchVal[]"]
    
    Undefined -.-> Nil
    Integer -.-> String
    String -.-> Regex
    Operand -.-> Register
    Register -.-> Memory
    
    style Undefined fill:#ffcccc
    style Integer fill:#cceeff
    style String fill:#ffffcc
    style Set fill:#ccffcc
```

**Sources:** [src/e9tool/e9action.h:73-83](), [src/e9tool/e9action.h:86-167]()

### Type Compatibility Rules

| Operation | Left Type | Right Type | Result Type |
|-----------|-----------|------------|-------------|
| Arithmetic (`+`, `-`, `*`, `/`, `%`) | INTEGER | INTEGER | INTEGER |
| Bitwise (`&`, `\|`, `^`, `<<`, `>>`) | INTEGER | INTEGER | INTEGER |
| Comparison (`==`, `!=`, `<`, etc.) | T | T | INTEGER (boolean) |
| String Match (`==`, `!=`) | STRING | REGEX | INTEGER (boolean) |
| Set Membership (`in`) | T | SET | INTEGER (boolean) |
| Logical (`and`, `or`) | INTEGER | INTEGER | INTEGER |

**Sources:** [src/e9tool/e9action.cpp]() (operator evaluation)

The `compare()` method in `MatchVal` handles type conversions and comparisons:

```cpp
int MatchVal::compare(const MatchVal &val) const
```

This method implements the comparison logic for all supported type combinations, handling special cases like:
- String-to-regex matching
- Register enum comparison
- Memory operand equivalence
- Set membership testing

**Sources:** [src/e9tool/e9action.cpp]() (MatchVal::compare implementation)

---

## Matching Cache

To optimize performance, E9Tool caches matching results to avoid redundant evaluations.

### Cache Structure

```mermaid
graph LR
    subgraph "MatchingCache Structure"
        Cache["MatchingCache<br/>e9tool.cpp:449"]
        Map["cache<br/>map&lt;Matching*, size_t&gt;"]
        Vec["matchings<br/>vector&lt;Matching*&gt;"]
    end
    
    subgraph "Matching Structure"
        Matching["Matching<br/>e9tool.cpp:423"]
        Actions["actions<br/>vector&lt;Action*&gt;"]
    end
    
    subgraph "Per-Instruction Result"
        InstrResult["Matching Index<br/>size_t"]
    end
    
    Cache --> Map
    Cache --> Vec
    
    Map -->|"key"| Matching
    Map -->|"value"| InstrResult
    
    Vec -->|"[idx]"| Matching
    
    Matching --> Actions
    
    style Cache fill:#e8f4f8
    style Matching fill:#fff4e1
```

**Sources:** [src/e9tool/e9tool.cpp:423-453]()

### Cache Operations

#### Saving a Matching

```mermaid
sequenceDiagram
    participant Loop as "Instruction Loop"
    participant Match as "match()"
    participant Save as "saveMatching()"
    participant Cache as "MatchingCache"
    
    Loop->>Match: Evaluate actions
    Match->>Match: Build action vector
    Match->>Save: matching vector
    
    Save->>Cache: Check cache.find()
    
    alt Already cached
        Cache-->>Save: Return existing idx
    else New matching
        Save->>Save: Validate (max 1 replace)
        Save->>Cache: Insert new Matching*
        Cache-->>Save: Return new idx
    end
    
    Save-->>Loop: Return idx
```

**Sources:** [src/e9tool/e9tool.cpp:473-509]()

The `saveMatching()` function performs important validation:
- Ensures at most one `replace` trampoline per instruction
- Detects conflicting `break` statements
- Deduplicates identical action sets

#### Cache Lookup

After all instructions are processed, the cache provides efficient lookup during the patching phase. Each instruction stores only a small index into the `matchings` vector, rather than duplicating the full action list.

**Sources:** [src/e9tool/e9tool.cpp:449-453]()

---

## Match Expression Parsing

The parser converts DSL strings into the expression tree structure through recursive descent parsing.

### Parsing Pipeline

```mermaid
graph TB
    Input["Match String<br/>'-M expression'"]
    
    Lexer["Lexer<br/>e9parser.cpp:getToken()"]
    TokenStream["Token Stream"]
    
    ParseMatch["parseMatch()<br/>e9action.cpp"]
    
    subgraph "Recursive Descent"
        ParseOr["parseMatchOr()"]
        ParseAnd["parseMatchAnd()"]
        ParseCmp["parseMatchCmp()"]
        ParseAdd["parseMatchAdd()"]
        ParseMul["parseMatchMul()"]
        ParseUnary["parseMatchUnary()"]
        ParseArg["parseMatchArg()"]
    end
    
    BuildExpr["Build MatchExpr Tree"]
    Result["MatchExpr*"]
    
    Input --> Lexer
    Lexer --> TokenStream
    TokenStream --> ParseMatch
    
    ParseMatch --> ParseOr
    ParseOr --> ParseAnd
    ParseAnd --> ParseCmp
    ParseCmp --> ParseAdd
    ParseAdd --> ParseMul
    ParseMul --> ParseUnary
    ParseUnary --> ParseArg
    
    ParseArg --> BuildExpr
    BuildExpr --> Result
    
    style Lexer fill:#e8f4f8
    style ParseMatch fill:#fff4e1
    style Result fill:#e8f8e8
```

**Sources:** [src/e9tool/e9parser.cpp](), [src/e9tool/e9action.cpp:290-383]()

### Token Recognition

The lexer recognizes tokens based on a static token table:

| Token Class | Examples | Token ID |
|-------------|----------|----------|
| Keywords | `and`, `or`, `not`, `defined` | `TOKEN_AND`, `TOKEN_OR`, etc. |
| Registers | `rax`, `rbx`, `xmm0` | `TOKEN_REGISTER` |
| Attributes | `addr`, `size`, `mnemonic` | `TOKEN_ADDR`, `TOKEN_SIZE`, etc. |
| Operators | `==`, `!=`, `<=`, `>>` | `TOKEN_EQ`, `TOKEN_NEQ`, etc. |
| Literals | `123`, `"string"`, `/regex/` | `TOKEN_INTEGER`, `TOKEN_STRING`, `TOKEN_REGEX` |
| Delimiters | `(`, `)`, `[`, `]`, `.` | Character codes |

**Sources:** [src/e9tool/e9parser.cpp:47-305]()

### Parser State

The `Parser` structure maintains parsing state:

```cpp
struct Parser {
    const ELF *elf;          // ELF context for symbol resolution
    const char *mode;        // "matching" or "patching"
    const char *buf;         // Input string
    size_t pos;              // Current position
    size_t prev;             // Previous position (for error messages)
    int peek;                // Lookahead token
    intptr_t i;              // Integer value (for TOKEN_INTEGER)
    char s[TOKEN_MAXLEN+1];  // String value (for TOKEN_STRING, TOKEN_NAME)
};
```

**Sources:** [src/e9tool/e9parser.h:157-186]()

The parser uses single-token lookahead (`peek`) for efficient parsing and clear error messages with context.

---

## Usage Examples

### Basic Matching

Match all jump instructions:
```bash
-M 'jmp'
```
This is syntactic sugar for `jmp == true`.

Match instructions at specific address:
```bash
-M 'addr == 0x401000'
```

Match instructions in `.text` section:
```bash
-M 'section == ".text"'
```

**Sources:** [doc/e9tool-user-guide.md:20-78]()

### Operand Matching

Match `mov` instructions with register destination:
```bash
-M 'mnemonic == "mov" and dst[0].type == reg'
```

Match memory writes to stack:
```bash
-M 'mem[0].access == w and mem[0].base == rsp'
```

Match instructions with immediate values:
```bash
-M 'imm.size > 0 and imm[0] >= 0x1000'
```

**Sources:** [doc/e9tool-user-guide.md:356-472]()

### Complex Expressions

Match conditional jumps in specific range:
```bash
-M 'jcc and addr >= 0x400000 and addr < 0x500000'
```

Match instructions accessing specific memory location:
```bash
-M 'mem.size > 0 and &mem[0] == 0x601020'
```

Match using regular expressions:
```bash
-M 'asm == /mov.*%rsp.*/'
```

**Sources:** [doc/e9tool-user-guide.md:596-692]()

---

# Page: Patching System

# Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



## Purpose and Scope

The Patching System is a core component of E9Tool's frontend that defines **how** matching instructions should be instrumented or modified. It provides a domain-specific language for specifying patch actions, generates trampoline templates, and produces metadata for instrumentation calls. This system translates high-level patch specifications (e.g., `-P print`, `-P call[...]`) into low-level trampoline messages that are sent to the E9Patch backend for binary transformation.

For information about **which** instructions to patch, see the Matching System [3.3](#3.3). For how trampolines are instantiated in the final binary, see the E9Patch Backend documentation [4](#4).

**Sources:** [doc/e9tool-user-guide.md:21-37](), [src/e9tool/e9action.h:390-455]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Input"
        PatchSpec["Patch Specification<br/>-P 'action'"]
    end
    
    subgraph "E9Tool Patching System"
        Parser["parsePatch()<br/>e9action.cpp"]
        PatchStruct["Patch Structure<br/>e9action.h"]
        
        subgraph "Patch Types"
            BuiltinPatch["Builtin Patches<br/>empty, trap, print,<br/>exit, signal"]
            CallPatch["Call Patches<br/>call[...@func(...)]"]
            PluginPatch["Plugin Patches<br/>plugin[...]"]
        end
        
        MetadataGen["Metadata Generator<br/>e9metadata.cpp<br/>sendMetadata()"]
        TrampolineGen["Trampoline Generator<br/>e9frontend.cpp<br/>send*TrampolineMessage()"]
    end
    
    subgraph "JSON-RPC Output"
        TrampolineMsg["trampoline message<br/>{name, template}"]
        PatchMsg["patch message<br/>{offset, trampoline,<br/>metadata}"]
    end
    
    PatchSpec --> Parser
    Parser --> PatchStruct
    PatchStruct --> BuiltinPatch
    PatchStruct --> CallPatch
    PatchStruct --> PluginPatch
    
    BuiltinPatch --> TrampolineGen
    CallPatch --> MetadataGen
    PluginPatch --> MetadataGen
    
    MetadataGen --> TrampolineGen
    TrampolineGen --> TrampolineMsg
    PatchStruct --> PatchMsg
    
    TrampolineMsg --> Backend["E9Patch Backend"]
    PatchMsg --> Backend
```

**Sources:** [src/e9tool/e9tool.cpp:568-618](), [src/e9tool/e9action.cpp:1234-1647](), [src/e9tool/e9metadata.cpp:1-2894]()

---

## Patch Specification Language

Patches are specified via the `-P` or `--patch` command-line option. The general syntax is:

```
-P [POS@]ACTION
```

Where:
- **POS** (optional): Patch position - `before`, `after`, or `replace` (default: `replace`)
- **ACTION**: The patch action to perform

### Patch Grammar

The patch specification follows this high-level grammar:

```
PATCH  ::= [POSITION '@'] ACTION
POSITION ::= 'before' | 'after' | 'replace'
ACTION ::= BUILTIN | CALL | PLUGIN | 'break'
BUILTIN ::= 'empty' | 'trap' | 'print' | EXIT | SIGNAL
EXIT ::= 'exit' '(' STATUS ')'
SIGNAL ::= 'signal' '(' SIGNUM ')'
CALL ::= [ABI '@'] 'call' '[' FILENAME ']' '@' ENTRY '(' ARGS ')'
ABI ::= 'clean' | 'naked' | 'state'
PLUGIN ::= 'plugin' '(' NAME ')'
```

**Sources:** [src/e9tool/e9action.cpp:1234-1300](), [doc/e9tool-user-guide.md:579-641]()

---

## Patch Types

### Overview

The system supports eight distinct patch types, defined by the `PatchKind` enum:

| Patch Kind | Purpose | Template Required |
|------------|---------|-------------------|
| `PATCH_EMPTY` | No-op patch | Yes (empty) |
| `PATCH_BREAK` | Break trampoline chain | No |
| `PATCH_TRAP` | Insert int3 instruction | Yes (0xcc) |
| `PATCH_PRINT` | Print instruction info | Yes (complex) |
| `PATCH_EXIT` | Terminate program | Yes (syscall) |
| `PATCH_SIGNAL` | Send signal | Yes (syscall) |
| `PATCH_CALL` | Call instrumentation | Metadata-driven |
| `PATCH_PLUGIN` | Plugin-defined patch | Plugin-driven |

**Sources:** [src/e9tool/e9action.h:390-402](), [src/e9tool/e9action.cpp:1300-1647]()

---

### Builtin Patches

Builtin patches provide simple, pre-defined instrumentation without requiring external code.

#### Empty Patch

```
-P empty
```

The empty patch does nothing but can be used as a placeholder or for testing.

**Trampoline Template:** An empty byte array `[]`

**Sources:** [src/e9tool/e9frontend.cpp:454-464]()

---

#### Trap Patch

```
-P trap
```

Inserts an `int3` (0xcc) instruction, causing a `SIGTRAP` signal.

**Trampoline Template:** `[0xcc]` (single int3 byte)

**Sources:** [src/e9tool/e9frontend.cpp:469-479](), [doc/e9tool-user-guide.md:645-658]()

---

#### Print Patch

```
-P print
```

Prints a string representation of the instruction to stderr using a system call.

**Trampoline Template:** Complex assembly sequence that:
1. Saves caller-saved registers on the stack
2. Sets up a `write()` system call (Linux) or `NtWriteFile()` (Windows)
3. Writes the instruction string (defined via metadata macros)
4. Restores registers

The actual instruction string is provided via metadata macros like `$ASM@print` and `$ASM_LEN@print`.

**Sources:** [src/e9tool/e9frontend.cpp:556-732](), [doc/e9tool-user-guide.md:659-666]()

---

#### Exit Patch

```
-P exit(STATUS)
```

Terminates the program with the specified exit status using the `exit()` system call.

**Trampoline Template:** Assembly sequence:
```asm
mov $STATUS, %edi      # Exit status
mov $60, %eax          # SYS_exit
syscall
```

**Sources:** [src/e9tool/e9frontend.cpp:737-764](), [src/e9tool/e9action.cpp:1377-1388]()

---

#### Signal Patch

```
-P signal(SIGNUM)
```

Sends the specified signal to the current process using `kill(gettid(), sig)`.

**Trampoline Template:** Assembly sequence that:
1. Saves registers
2. Calls `gettid()` syscall
3. Calls `kill(tid, signum)` syscall
4. Restores registers

**Sources:** [src/e9tool/e9frontend.cpp:484-551](), [src/e9tool/e9action.cpp:1390-1401]()

---

### Call Patches

Call patches invoke external instrumentation functions. This is the most powerful and commonly used patch type.

```mermaid
graph LR
    subgraph "Patch Specification"
        CallSpec["-P call[lib.so]@func(args)"]
    end
    
    subgraph "Patch Structure"
        Patch["Patch struct"]
        Fields["filename: lib.so<br/>entry: func<br/>abi: clean/naked<br/>jmp: none/break/goto<br/>args: vector<Argument>"]
    end
    
    subgraph "Metadata Generation"
        ArgMeta["Generate Argument<br/>Metadata"]
        SaveRegs["Save/Restore<br/>Registers"]
        SetupCall["Setup Call<br/>Arguments"]
        GenCode["Generate Code<br/>in sendMetadata()"]
    end
    
    subgraph "Trampoline Template"
        Template["Machine Code Bytes<br/>+ Macros ($name)<br/>+ Labels (.Lname)<br/>+ Data (int32/64)"]
    end
    
    CallSpec --> Patch
    Patch --> Fields
    Fields --> ArgMeta
    ArgMeta --> SaveRegs
    SaveRegs --> SetupCall
    SetupCall --> GenCode
    GenCode --> Template
```

**Sources:** [src/e9tool/e9action.cpp:1403-1560](), [src/e9tool/e9metadata.cpp:1591-2894]()

---

#### Call Patch Syntax

```
-P [ABI@]call[FILENAME]@ENTRY(ARGUMENTS)
```

Components:
- **ABI** (optional): Calling convention
  - `clean`: Preserves all registers except %rax (default)
  - `naked`: Minimal register saving
  - `state`: Full CPU state preservation
- **FILENAME**: Path to shared library or instrumentation binary
- **ENTRY**: Entry point function name
- **ARGUMENTS**: Comma-separated list of argument expressions

**Example:**
```bash
-P clean@call[mylib.so]@instrument(&addr, asm, op[0])
```

**Sources:** [src/e9tool/e9action.cpp:1403-1495](), [doc/e9tool-user-guide.md:683-735]()

---

#### Call ABIs

The `CallInfo` class manages different calling conventions:

| ABI | Register Saving | Use Case |
|-----|----------------|----------|
| `ABI_CLEAN` | Caller-saved + clobbered | General instrumentation |
| `ABI_NAKED` | Minimal (manual control) | Performance-critical code |
| State mode | All registers + flags | Full transparency |

**Register Save Strategy:**
- Clean ABI: Saves %rax, %rcx, %rdx, %rdi, %rsi, %r8-r11, and %rflags
- Naked ABI: No automatic saving (user responsible)
- State mode: Saves all registers including %rbx, %rbp, %r12-r15

**Sources:** [src/e9tool/e9metadata.cpp:40-357](), [src/e9tool/e9action.cpp:1403-1450]()

---

#### Call Arguments

Call patches support rich argument expressions using the matching language. Arguments are evaluated and passed to the instrumentation function via registers or stack.

**Common argument types:**
- `&addr` - Address of instruction
- `asm` - Assembly string representation
- `op[i]` - Operand value
- `&op[i]` - Pointer to operand
- Register values (e.g., `%rax`, `%rsp`)
- Integer constants
- String constants
- Memory operands

**Argument Passing Convention (System V AMD64 ABI):**
- Integer/pointer args 1-6: %rdi, %rsi, %rdx, %rcx, %r8, %r9
- Additional args: Pushed to stack
- Return value: %rax

**Sources:** [src/e9tool/e9metadata.cpp:1591-2894](), [doc/e9tool-user-guide.md:737-1018]()

---

#### Conditional Calls

Call patches support conditional execution and control flow:

```
-P call[lib.so]@func(...)if
-P call[lib.so]@func(...)break
-P call[lib.so]@func(...)goto
```

- **if**: Only execute call if previous patch returned non-zero
- **break**: Break trampoline chain if function returns non-zero
- **goto**: Jump to address returned by function (if non-zero)

**Sources:** [src/e9tool/e9action.cpp:1514-1530](), [doc/e9tool-user-guide.md:1037-1070]()

---

### Plugin Patches

```
-P plugin(NAME)
```

Plugin patches delegate code generation to loaded plugins via the plugin API.

**Plugin Functions Called:**
1. `e9_plugin_code()` - Generate trampoline code
2. `e9_plugin_patch()` - Generate patch metadata
3. `e9_plugin_data()` - Generate additional data

**Sources:** [src/e9tool/e9action.cpp:1562-1575](), [src/e9tool/e9tool.cpp:574-583]()

---

## Patch Positions

Patches can be applied at three different positions relative to the instruction:

```mermaid
graph TB
    subgraph "Instruction Flow"
        Before["before@patch<br/>(POS_BEFORE)"]
        Instr["Original Instruction"]
        After["after@patch<br/>(POS_AFTER)"]
        Replace["replace@patch<br/>(POS_REPLACE)<br/>[default]"]
    end
    
    Before --> Instr
    Instr --> After
    Replace -.replaces.-> Instr
    
    style Replace fill:#f9f9f9
```

### Position Semantics

| Position | Enum | Behavior | Original Instruction |
|----------|------|----------|----------------------|
| `before` | `POS_BEFORE` | Execute before instruction | Preserved |
| `replace` | `POS_REPLACE` | Replace instruction | Removed |
| `after` | `POS_AFTER` | Execute after instruction | Preserved |

**Default:** If no position is specified, `replace` is assumed.

**Example:**
```bash
-P before@call[lib.so]@pre()    # Execute before
-P replace@trap                  # Replace instruction (default)
-P after@call[lib.so]@post()    # Execute after
```

**Sources:** [src/e9tool/e9tool.h:72-78](), [src/e9tool/e9action.cpp:1262-1275]()

---

## Trampoline Templates

Trampoline templates are the machine-code representations of patches sent to E9Patch. They consist of raw bytes, macros, labels, and data fields that are instantiated during binary rewriting.

### Template Structure

```mermaid
graph LR
    subgraph "Template Entry Types"
        Bytes["Raw Bytes<br/>(machine code)"]
        Macros["Macros<br/>$name"]
        Labels["Labels<br/>.Lname"]
        Data["Data<br/>{int8/16/32/64,<br/>rel32}"]
    end
    
    subgraph "Template Array"
        Array["JSON Array:<br/>[entry1, entry2, ...]"]
    end
    
    Bytes --> Array
    Macros --> Array
    Labels --> Array
    Data --> Array
    
    Array --> E9Patch["E9Patch Backend<br/>Trampoline System"]
```

**Template Format (JSON Array):**
```json
[
  <byte>,           // Raw byte (0-255)
  "$macro",         // Macro reference
  ".Llabel",        // Label reference
  {"int32": <val>}, // 32-bit immediate
  {"rel32": "..."}  // PC-relative reference
]
```

**Sources:** [src/e9tool/e9frontend.cpp:454-764](), [doc/e9tool-user-guide.md:1341-1436]()

---

### Builtin Trampoline Generation

Each builtin patch type has a corresponding function that generates its trampoline template:

| Function | Patch Type | Template Complexity |
|----------|-----------|---------------------|
| `sendEmptyTrampolineMessage()` | empty | Trivial (empty array) |
| `sendTrapTrampolineMessage()` | trap | Simple (1 byte) |
| `sendPrintTrampolineMessage()` | print | Complex (50+ bytes) |
| `sendExitTrampolineMessage()` | exit | Medium (10-15 bytes) |
| `sendSignalTrampolineMessage()` | signal | Complex (40+ bytes) |

**Print Trampoline (Linux ELF):**
```cpp
// Pseudo-assembly representation:
lea -0x4000(%rsp), %rsp      // Allocate stack space
push %rdi; push %rsi; ...    // Save registers
leaq .Lasm(%rip), %rsi       // Address of string macro
mov $ASM_LEN, %edx           // Length macro
mov $2, %edi                 // stderr
mov $1, %eax                 // SYS_write
syscall                      // Execute system call
pop %r11; pop %rdx; ...      // Restore registers
lea 0x4000(%rsp), %rsp       // Deallocate stack space
```

**Sources:** [src/e9tool/e9frontend.cpp:556-732]()

---

### Metadata-Driven Trampolines (Call Patches)

For call patches, trampolines are generated dynamically based on the call specification and arguments. The `sendMetadata()` function orchestrates this process.

```mermaid
graph TB
    subgraph "Metadata Generation Process"
        CallSpec["Call Patch<br/>Specification"]
        
        subgraph "Analysis Phase"
            AnalyzeArgs["Analyze Arguments<br/>Types & Dependencies"]
            BuildCallInfo["Build CallInfo<br/>Register State"]
        end
        
        subgraph "Code Generation Phase"
            SaveRegs["Generate Register<br/>Save Code"]
            LoadArgs["Generate Argument<br/>Load Code"]
            SetupCall["Generate Call<br/>Setup Code"]
            RestoreRegs["Generate Register<br/>Restore Code"]
        end
        
        Template["Complete Trampoline<br/>Template"]
    end
    
    CallSpec --> AnalyzeArgs
    AnalyzeArgs --> BuildCallInfo
    BuildCallInfo --> SaveRegs
    SaveRegs --> LoadArgs
    LoadArgs --> SetupCall
    SetupCall --> RestoreRegs
    RestoreRegs --> Template
```

**Sources:** [src/e9tool/e9metadata.cpp:1591-2894]()

---

## Metadata Generation

Metadata generation is the process of translating call patch specifications into executable machine code. The `sendMetadata()` function is the main entry point.

### Metadata Generation Flow

```mermaid
graph TB
    Start["sendMetadata()"] --> InitCallInfo["Initialize CallInfo<br/>Setup register tracking"]
    InitCallInfo --> ProcessArgs["Process Arguments<br/>For each arg..."]
    
    ProcessArgs --> DetermineType["Determine Argument Type<br/>Integer, String, Pointer, etc."]
    DetermineType --> SaveDeps["Save Register<br/>Dependencies"]
    SaveDeps --> GenLoadCode["Generate Load Code<br/>into argument register"]
    
    GenLoadCode --> NextArg{More args?}
    NextArg -->|Yes| ProcessArgs
    NextArg -->|No| GenCallSeq["Generate Call Sequence<br/>call/jmp instruction"]
    
    GenCallSeq --> HandleReturn{Conditional?}
    HandleReturn -->|break| GenBreak["Generate Break Logic"]
    HandleReturn -->|goto| GenGoto["Generate Goto Logic"]
    HandleReturn -->|No| RestoreRegs["Restore Registers"]
    
    GenBreak --> RestoreRegs
    GenGoto --> RestoreRegs
    RestoreRegs --> End["Complete Template"]
```

**Key Functions:**
- `sendMetadata()` - Main orchestrator [e9metadata.cpp:1591-2894]()
- `sendLoadValueMetadata()` - Load constants [e9metadata.cpp:442-450]()
- `sendLoadPointerMetadata()` - Load pointers [e9metadata.cpp:456-471]()
- `sendLoadFromMemOpToR64()` - Load from memory operands [e9metadata.cpp:586-1034]()

**Sources:** [src/e9tool/e9metadata.cpp:1591-2894]()

---

### Argument Metadata

For each argument, metadata is generated to load the argument value into the appropriate register:

**Argument Types Supported:**

| Argument Kind | Example | Metadata Action |
|---------------|---------|-----------------|
| `ARGUMENT_INTEGER` | `0x1234` | Load immediate into register |
| `ARGUMENT_ADDR` | `&addr` | Load instruction address |
| `ARGUMENT_NEXT` | `&next` | Load next instruction address |
| `ARGUMENT_OFFSET` | `offset` | Load file offset |
| `ARGUMENT_REG` | `%rax` | Move register value |
| `ARGUMENT_ASM_STR` | `asm` | Load pointer to asm string |
| `ARGUMENT_ASM_LEN` | `asmlen` | Load length of asm string |
| `ARGUMENT_OP` | `op[0]` | Load operand value |
| `ARGUMENT_MEMOP` | `mem32<(%rax)>` | Load memory value |
| `ARGUMENT_USER` | Custom | Plugin-defined |

**Sources:** [src/e9tool/e9metadata.cpp:1591-2894](), [src/e9tool/e9types.h:1-400]()

---

### Register State Management

The `CallInfo` class tracks register state during metadata generation:

**CallInfo Responsibilities:**
1. Track which registers are saved on the stack
2. Track which registers are clobbered
3. Track which registers are currently in use
4. Allocate scratch registers when needed
5. Calculate stack offsets for saved registers

**Register State Operations:**
```cpp
CallInfo info(...);
info.push(REGISTER_RAX);        // Save register
info.save(REGISTER_RBX);         // Mark as saved
info.clobber(REGISTER_RCX);      // Mark as clobbered
info.restore(REGISTER_RCX);      // Restore to original
info.getScratch(exclude);        // Get unused register
```

**Sources:** [src/e9tool/e9metadata.cpp:40-357]()

---

## Integration with E9Patch Backend

The patching system communicates with E9Patch via JSON-RPC messages. Two message types are used:

### Trampoline Message

Defines a named trampoline template:

```json
{
  "jsonrpc": "2.0",
  "method": "trampoline",
  "params": {
    "name": "$print",
    "template": [0x48, 0x8d, 0xa4, 0x24, ...]
  },
  "id": 123
}
```

**Sent by:** `send*TrampolineMessage()` functions
**Purpose:** Register trampoline templates with E9Patch

**Sources:** [src/e9tool/e9frontend.cpp:454-764]()

---

### Patch Message

Associates a trampoline with an instruction:

```json
{
  "jsonrpc": "2.0",
  "method": "patch",
  "params": {
    "offset": 12345,
    "trampoline": "$print",
    "metadata": {
      "$ASM@print": ["0x48", "0x89", "..."],
      "$ASM_LEN@print": 15
    }
  },
  "id": 124
}
```

**Sent by:** Main patching loop in e9tool.cpp
**Purpose:** Instruct E9Patch to apply a specific trampoline

**Sources:** [src/e9tool/e9tool.cpp:568-618](), [src/e9tool/e9tool.cpp:1977-2318]()

---

## Patch Processing Pipeline

```mermaid
graph TB
    subgraph "E9Tool Main Loop"
        MatchPhase["Match Instructions<br/>Against Match Expr"]
        GroupPhase["Group by Matching<br/>Create Matching Cache"]
    end
    
    subgraph "Per-Matching Processing"
        GenTrampoline["Generate Trampolines<br/>sendTrampoline()"]
        CollectMetadata["Collect Metadata<br/>For each action"]
    end
    
    subgraph "Message Emission"
        SendTrampolineMsg["Send Trampoline<br/>Messages"]
        SendInstrMsg["Send Instruction<br/>Messages"]
        SendPatchMsg["Send Patch<br/>Messages<br/>(reverse order)"]
    end
    
    MatchPhase --> GroupPhase
    GroupPhase --> GenTrampoline
    GenTrampoline --> CollectMetadata
    CollectMetadata --> SendTrampolineMsg
    SendTrampolineMsg --> SendInstrMsg
    SendInstrMsg --> SendPatchMsg
    
    SendPatchMsg --> E9Patch["E9Patch Backend<br/>Apply Patches"]
```

**Key Points:**
1. Instructions are matched and grouped by their matching set
2. For each unique matching, trampolines are generated once
3. Metadata is collected for all patches in the matching
4. Patch messages are sent in **reverse order** (highest offset first)
5. This ensures that patches at higher addresses don't affect offset calculations for lower addresses

**Sources:** [src/e9tool/e9tool.cpp:1977-2318](), [src/e9tool/e9tool.cpp:568-618]()

---

## Patch Data Structures

### Patch Structure

The `Patch` struct is the main data structure representing a patch:

```cpp
struct Patch {
    const char *name;               // Patch name
    const PatchKind kind;           // Patch type
    const PatchPos pos;             // Position (before/replace/after)
    
    union {
        int status;                 // Exit status
        int signal;                 // Signal number
    };
    const char *filename;           // Library filename (for calls)
    const char *entry;              // Entry point (for calls)
    const CallABI abi;              // Call ABI
    const CallJump jmp;             // Jump behavior
    const std::vector<Argument> args; // Call arguments
    mutable const Call *call;       // Compiled call object
    Plugin *plugin;                 // Plugin (for plugin patches)
};
```

**Sources:** [src/e9tool/e9action.h:407-455]()

---

### Action Structure

Actions combine matching expressions with patches:

```cpp
struct Action {
    const MatchExpr *match;         // Matching expression
    const std::vector<const Patch *> patch; // Patches to apply
};
```

Multiple patches can be applied to the same matching instruction, executed in order unless a `break` patch is encountered.

**Sources:** [src/e9tool/e9action.h:460-470]()

---

## Example Workflows

### Example 1: Simple Print Patch

```bash
$ e9tool -M 'call' -P 'print' binary
```

**Processing Steps:**
1. Parse `-P 'print'` → Create `Patch` with `kind=PATCH_PRINT`
2. Call `sendPrintTrampolineMessage()` to generate template
3. For each matching call instruction:
   - Collect metadata (instruction string, length)
   - Send patch message with trampoline reference `$print`

**Sources:** [src/e9tool/e9frontend.cpp:556-732]()

---

### Example 2: Call Patch with Arguments

```bash
$ e9tool -M 'asm=/mov.*/' -P 'call[lib.so]@log(&addr, asm)' binary
```

**Processing Steps:**
1. Parse `-P 'call[lib.so]@log(&addr, asm)'`
   - Create `Patch` with `kind=PATCH_CALL`
   - Parse arguments: `&addr` (ARGUMENT_ADDR), `asm` (ARGUMENT_ASM_STR)
2. Call `sendMetadata()` to generate trampoline:
   - Save caller-saved registers
   - Load instruction address into %rdi
   - Load pointer to asm string into %rsi
   - Generate call to `log@lib.so`
   - Restore registers
3. Send trampoline and patch messages

**Sources:** [src/e9tool/e9metadata.cpp:1591-2894](), [src/e9tool/e9action.cpp:1403-1560]()

---

### Example 3: Conditional Break

```bash
$ e9tool -M 'true' \
    -P 'call[check.so]@should_skip(&addr)break' \
    -P 'call[log.so]@record()' \
    binary
```

**Processing Steps:**
1. First patch checks condition via `should_skip()`
   - If returns non-zero: break chain (skip second patch)
   - If returns zero: continue to next patch
2. Second patch executes `record()` only if first didn't break
3. Metadata generation includes conditional jump logic

**Sources:** [src/e9tool/e9action.cpp:1514-1530](), [doc/e9tool-user-guide.md:1037-1070]()

---

## Summary

The Patching System is a sophisticated component that:

1. **Parses** high-level patch specifications into structured `Patch` objects
2. **Generates** trampoline templates with raw machine code, macros, and data
3. **Produces** metadata for parameterized patches (especially call patches)
4. **Manages** register state and calling conventions
5. **Coordinates** with E9Patch backend via JSON-RPC messages

The system supports multiple patch types (builtin, call, plugin), multiple positions (before, replace, after), and complex argument expressions, making it a flexible and powerful instrumentation framework.

**Key Design Principles:**
- **Separation of Concerns:** Patching system defines "what" and "how", E9Patch handles "where" and "when"
- **Template-Based:** Trampolines are reusable templates instantiated per instruction
- **Metadata-Driven:** Call patches use metadata to customize trampolines
- **Composable:** Multiple patches can be chained together

**Sources:** [src/e9tool/e9action.cpp:1-2000](), [src/e9tool/e9metadata.cpp:1-2894](), [src/e9tool/e9frontend.cpp:454-764]()

---

# Page: Control Flow Recovery

# Control Flow Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch.1](doc/e9patch.1)
- [doc/e9tool.1](doc/e9tool.1)
- [src/e9patch/e9CFR.cpp](src/e9patch/e9CFR.cpp)
- [src/e9tool/e9cfg.cpp](src/e9tool/e9cfg.cpp)
- [src/e9tool/e9csv.cpp](src/e9tool/e9csv.cpp)
- [src/e9tool/e9csv.h](src/e9tool/e9csv.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9misc.cpp](src/e9tool/e9misc.cpp)
- [src/e9tool/e9misc.h](src/e9tool/e9misc.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



Control Flow Recovery (CFR) in e9patch is a heuristic-based analysis mechanism that identifies jump targets, basic blocks, and function boundaries in binaries. It enables optimizations that can significantly improve the performance of rewritten binaries by providing structural information about the code, though at the potential cost of accuracy in some cases.

The CFR functionality is disabled by default but can be enabled with the `-CFR` or `-X` flag in e9tool, or the `-OCFR` option in e9patch directly.

## Purpose and Functionality

The primary purpose of Control Flow Recovery is to analyze binary code to identify:

1. **Jump/Call Targets**: Instructions that are destinations of control flow transfers
2. **Basic Blocks**: Contiguous sequences of instructions with a single entry point and exit point
3. **Functions**: Related collections of basic blocks with recognizable boundaries

This information helps e9patch make more intelligent patching decisions and optimizations when modifying binaries.

```mermaid
flowchart TD
    subgraph "Control Flow Recovery Process"
        input["Input Binary"] --> TargetAnalysis["Target Analysis"]
        TargetAnalysis --> BasicBlockAnalysis["Basic Block Analysis"]
        BasicBlockAnalysis --> FunctionAnalysis["Function Analysis"]
        FunctionAnalysis --> CFRData["CFR Data\n(Targets, BBs, Functions)"]
    end
    
    CFRData --> Optimization["Patch Optimization"]
    Optimization --> PatchingProcess["Binary Patching Process"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TargetAnalysis,BasicBlockAnalysis,FunctionAnalysis,Optimization process;
```

Sources: [src/e9tool/e9cfg.cpp:18-30](), [src/e9patch/e9CFR.cpp:98-637]()

## Architecture and Components

The CFR system consists of several key components that work together to analyze and recover control flow information:

```mermaid
flowchart LR
    subgraph "CFR Components"
        direction TB
        TargetAnalyzer["Target Analyzer\n(buildTargets)"] --> TargetsDB[("Targets\nDatabase")]
        TargetsDB --> BBAnalyzer["Basic Block Analyzer\n(buildBBs)"]
        BBAnalyzer --> BBsDB[("Basic Blocks\nDatabase")]
        BBsDB --> FuncAnalyzer["Function Analyzer\n(buildFs)"]
        FuncAnalyzer --> FsDB[("Functions\nDatabase")]
    end
    
    Binary["Input Binary"] --> TargetAnalyzer
    SymbolInfo["Symbol Information"] --> FuncAnalyzer
    
    FsDB --> Consumers["Consumers\n(Patch Generator)"]
    BBsDB --> Consumers
    TargetsDB --> Consumers
```

Sources: [src/e9tool/e9cfg.cpp:364-637](), [src/e9patch/e9CFR.cpp:98-637]()

### Target Analysis

This component analyzes the binary to identify potential targets of control flow transfers:

1. **Direct Targets**: Identified from direct call and jump instructions
2. **Indirect Targets**: Potential targets of indirect calls/jumps (function pointers, etc.)
3. **Function Entries**: Entry points of identified functions

Target analysis has specialized logic for different binary formats (ELF, PE) and considers features like Intel CET (Control-flow Enforcement Technology).

```mermaid
flowchart TD
    subgraph "Target Analysis Process"
        direction TB
        CFGCodeAnalysis["CFGCodeAnalysis()\nAnalyze executable code"] --> Tables["Jump Tables Set"]
        CFGDataAnalysis["CFGDataAnalysis()\nAnalyze data sections"] --> RawTargets["Raw Targets"]
        Tables --> CFGDataAnalysis
        RawTargets --> Cleanup["Clean and normalize targets"]
        Cleanup --> FinalTargets["Final Targets Map"]
    end
    
    BinaryInput["Binary Input"] --> CFGCodeAnalysis
    BinaryInput --> CFGDataAnalysis
    
    subgraph "Target Sources"
        direction LR
        DirectJumps["Direct Jump/Call Instructions"]
        RelocationInfo["Relocation Information"]
        JumpTables["Jump Tables"]
        DataPointers["Data Pointers to Code"]
        SymbolTable["Symbol Table Entries"]
        EndbInstructions["ENDBR Instructions (Intel CET)"]
    end
    
    DirectJumps --> CFGCodeAnalysis
    JumpTables --> CFGCodeAnalysis
    EndbInstructions --> CFGCodeAnalysis
    SymbolTable --> CFGCodeAnalysis
    RelocationInfo --> CFGDataAnalysis
    DataPointers --> CFGDataAnalysis
```

Sources: [src/e9tool/e9cfg.cpp:108-435](), [src/e9patch/e9CFR.cpp:98-448]()

### Basic Block Analysis

Using the identified targets, this component constructs basic blocks by finding instruction sequences that:

1. Start at a target address
2. End with a control flow transfer (jump, call, return)
3. Have no internal targets (except at the beginning)

```mermaid
flowchart LR
    subgraph "Basic Block Construction"
        direction TB
        FindTarget["Locate Target Address"] --> LocateInstruction["Find Corresponding Instruction"]
        LocateInstruction --> ExtendBlock["Extend Block Forward"]
        ExtendBlock --> CheckCFT{"Is Control\nFlow Transfer?"}
        CheckCFT -->|"Yes"| FinalizeBlock["Finalize Basic Block"]
        CheckCFT -->|"No"| CheckTarget{"Is Next Instr\na Target?"}
        CheckTarget -->|"Yes"| FinalizeBlock
        CheckTarget -->|"No"| ExtendBlock
        FinalizeBlock --> NextTarget["Process Next Target"]
    end
    
    Targets[("Targets Database")] --> FindTarget
    Instructions["Instruction List"] --> LocateInstruction
    NextTarget --> FindTarget
    FinalizeBlock --> BBsCollection[("Basic Blocks Collection")]
```

Sources: [src/e9tool/e9cfg.cpp:440-502]()

### Function Analysis

The function analyzer identifies function boundaries using:

1. Symbol table information when available
2. Heuristics like function prologue/epilogue patterns
3. Call targets marked in the targets database

```mermaid
flowchart TD
    subgraph "Function Identification"
        direction TB
        CollectNames["Collect Function Names\nfrom Symbol Tables"] --> IdentifyEntries["Identify Function Entry Points"]
        IdentifyEntries --> ProcessEntries["Process Each Entry"]
        ProcessEntries --> ExtendFunc["Extend Function Boundary"]
        ExtendFunc --> CheckEnd{"End of\nFunction?"}
        CheckEnd -->|"Yes"| FinalizeFunc["Finalize Function Record"]
        CheckEnd -->|"No"| ExtendFunc
        FinalizeFunc --> NextFunc["Process Next Function"]
        NextFunc --> ProcessEntries
    end
    
    Targets[("Targets Database")] --> IdentifyEntries
    SymbolInfo["Symbol Tables"] --> CollectNames
    BBs[("Basic Blocks")] --> ExtendFunc
    FinalizeFunc --> FunctionsDB[("Functions Database")]
```

Sources: [src/e9tool/e9cfg.cpp:526-618]()

## Implementation Details

The CFR implementation uses several heuristic-based approaches to identify control flow structures:

### Target Identification Heuristics

The system uses various heuristics to identify potential targets:

- Direct detection of jump/call instructions and their operands
- Function identification from symbol tables
- Jump table recognition in data sections
- Recognizing Intel CET markers (`endbr64` instructions)
- Looking for code pointers in data sections

Table: CFR Heuristic Approaches

| Component | Heuristic Approach | Implementation |
|-----------|-------------------|----------------|
| Target Analysis | Identify byte patterns resembling call/jump instructions | [src/e9patch/e9CFR.cpp:153-166]() |
| Target Analysis | Identify potential jump tables in data sections | [src/e9tool/e9cfg.cpp:249-325]() |
| Target Analysis | Use symbol table information to identify functions | [src/e9tool/e9cfg.cpp:232-247]() |
| Basic Block Analysis | Find instruction sequences ending with control flow transfers | [src/e9tool/e9cfg.cpp:456-490]() |
| Function Analysis | Use symbol names and call targets to identify functions | [src/e9tool/e9cfg.cpp:530-545]() |

Sources: [src/e9tool/e9cfg.cpp:108-435](), [src/e9patch/e9CFR.cpp:153-448]()

### Code to Data Structure Mapping

The analysis process builds several key data structures:

```mermaid
classDiagram
    class Targets {
        map<intptr_t, TargetKind>
        +insert(target, kind)
        +find(address)
    }
    
    class BB {
        uint32_t lb
        uint32_t ub
        uint32_t best
    }
    
    class BBs {
        vector<BB>
        +reserve(size)
        +push_back(bb)
    }
    
    class F {
        const char* name
        uint32_t lb
        uint32_t ub
        uint32_t best
    }
    
    class Fs {
        vector<F>
        +reserve(size)
        +push_back(f)
    }
    
    Targets --> BB : used to build
    BB --> BBs : stored in
    BBs --> F : used to build
    F --> Fs : stored in
```

Sources: [src/e9tool/e9tool.h:52-69](), [src/e9tool/e9cfg.cpp:440-637]()

## Usage and Configuration

CFR is disabled by default in e9patch/e9tool, but can be enabled with command-line options:

- In e9tool: Use `-CFR` or `-X` flag
- In e9patch directly: Use `-OCFR[=true/false]`

Additional options that affect CFR behavior:

- `-OCFR-hacks[=false]`: Makes CFR more conservative for binaries with non-standard relocations
- `-Oprologue`/`-Oepilogue`: Related optimizations that can enhance the effectiveness of CFR

Table: CFR Command-Line Options

| Option | Purpose | Default |
|--------|---------|---------|
| `-CFR` / `-X` | Enable Control Flow Recovery | Disabled |
| `-OCFR` | Enable CFR in e9patch directly | Disabled |
| `-OCFR-hacks` | More conservative CFR for unusual binaries | Disabled |
| `--dump-all` | Dump all analysis info (including CFR) to CSV | N/A |
| `--use-targets FILE` | Use custom target information instead of built-in CFR | N/A |

Sources: [doc/e9patch.1:52-61](), [doc/e9tool.1:113-117](), [src/e9tool/e9misc.cpp:223-344]()

## Benefits and Limitations

### Benefits

- **Performance**: Rewritten binaries typically run much faster when CFR is enabled
- **Optimization**: Enables more sophisticated patching strategies
- **Structure Recovery**: Provides valuable information about code organization

### Limitations

- **Heuristic-Based**: Not guaranteed to be accurate in all cases
- **Overapproximation**: Deliberately overapproximates the set of basic blocks
- **Compiler Assumptions**: Works best with standard compiler idioms
- **Potential Bugs**: Inaccurate analysis can lead to rewriting errors

## Integration with the e9patch System

The CFR functionality integrates with the larger e9patch framework as follows:

```mermaid
flowchart TD
    subgraph "E9Tool Frontend"
        direction TB
        Parser["Binary Parser"] --> Disassembler["Disassembler"]
        Disassembler --> CFR["Control Flow Recovery"]
        CFR --> Matcher["Instruction Matcher"]
        Matcher --> PatchGen["Patch Generator"]
    end
    
    subgraph "E9Patch Backend"
        direction TB
        PatchReceiver["Patch Receiver"] --> TacticSelector["Patching Tactic Selector"]
        TacticSelector --> TrampolineGen["Trampoline Generator"]
        TrampolineGen --> BinaryEmitter["Binary Emitter"]
    end
    
    InputBinary["Input Binary"] --> Parser
    PatchGen --> PatchReceiver
    BinaryEmitter --> OutputBinary["Rewritten Binary"]
    
    subgraph "CFR Components"
        direction TB
        TargetAnalysis["Target Analysis"] --> BBAnalysis["Basic Block Analysis"]
        BBAnalysis --> FunctionAnalysis["Function Analysis"]
    end
    
    CFR --> TargetAnalysis
```

Sources: [src/e9tool/e9cfg.cpp:364-637](), [doc/e9tool.1:113-117](), [doc/e9patch.1:52-58]()

## Implementation Notes

The CFR implementation in e9patch is intentionally designed to be conservative and to err on the side of identifying more targets rather than missing actual targets. This is important for avoiding critical bugs in the rewritten binary.

The system is also designed to handle common edge cases:

- Non-continuous instruction sequences (gaps in code)
- Data in code sections
- Jump tables with different formats
- Position-independent code (PIC)
- Intel Control-flow Enforcement Technology (CET) features

Sources: [src/e9tool/e9cfg.cpp:18-30](), [src/e9patch/e9CFR.cpp:98-117]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



The E9Patch Plugin System provides a flexible and powerful way to extend E9Tool's functionality without modifying its source code. Plugins allow you to implement custom matching and patching logic using C/C++, enabling complex binary instrumentation scenarios that might be difficult to express using E9Tool's built-in matching and patching languages. For simpler instrumentation needs, consider using [Call Trampolines](#5.1) instead.

## Plugin Architecture

The plugin system is designed to integrate smoothly with E9Tool's frontend-backend architecture. Plugins are implemented as shared libraries (.so files) that E9Tool loads dynamically at runtime.

```mermaid
flowchart TD
    User([User]) --> E9Tool["e9tool Frontend"]
    E9Tool --> PluginLoader["Plugin Loader"]
    PluginLoader --> Plugin["Plugin (.so)"]
    
    subgraph "Plugin API Functions"
        Plugin --> PluginInit["e9_plugin_init()"]
        Plugin --> PluginEvent["e9_plugin_event()"]
        Plugin --> PluginMatch["e9_plugin_match()"] 
        Plugin --> PluginCode["e9_plugin_code()"]
        Plugin --> PluginData["e9_plugin_data()"]
        Plugin --> PluginPatch["e9_plugin_patch()"]
        Plugin --> PluginFini["e9_plugin_fini()"]
    end
    
    E9Tool --> JSONRPC{"JSON-RPC Interface"}
    JSONRPC --> E9Patch["e9patch Backend"]
    Plugin -.-> JSONRPC
```

Sources: [src/e9tool/e9plugin.h:31-76](), [src/e9tool/e9tool.cpp:166-222]()

## Plugin Lifecycle

When a plugin is used with E9Tool, it goes through a well-defined lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant E9Tool
    participant Plugin
    participant E9Patch
    
    User->>E9Tool: ./e9tool -M 'plugin(example).match()' -P 'plugin(example).patch()' binary
    E9Tool->>Plugin: Load plugin with dlopen()
    E9Tool->>Plugin: e9_plugin_init()
    Plugin-->>E9Tool: Return context pointer
    Plugin->>E9Patch: Send reserve/trampoline messages
    
    loop For each instruction
        E9Tool->>Plugin: e9_plugin_match()
        Plugin-->>E9Tool: Return match result
    end
    
    E9Tool->>Plugin: e9_plugin_event(EVENT_MATCHING_COMPLETE)
    
    E9Tool->>Plugin: e9_plugin_code()
    Plugin->>E9Patch: Send code template
    
    E9Tool->>Plugin: e9_plugin_data()
    Plugin->>E9Patch: Send data template
    
    loop For each matching instruction
        E9Tool->>Plugin: e9_plugin_patch()
        Plugin->>E9Patch: Send patch metadata
    end
    
    E9Tool->>Plugin: e9_plugin_event(EVENT_PATCHING_COMPLETE)
    E9Tool->>Plugin: e9_plugin_fini()
    E9Tool->>E9Patch: Send emit message
    E9Patch->>User: Return patched binary
```

Sources: [src/e9tool/e9tool.cpp:167-222](), [src/e9tool/e9tool.cpp:227-288](), [src/e9tool/e9plugin.h:36-42]()

## Plugin API

E9Tool plugins implement a standardized C API defined in the `e9plugin.h` header. The API consists of several key functions and a context structure that provides information about the binary being patched.

### Context Structure

The context structure provides plugins with information about the current state of the binary patching process:

```mermaid
classDiagram
    class Context {
        unsigned api
        const char version[16]
        FILE *out
        const std::vector<char *> *argv
        void *context
        const e9tool::ELF *elf
        const std::vector<e9tool::Instr> *Is
        ssize_t idx
        const e9tool::InstrInfo *I
        intptr_t id
    }
    
    note for Context "Passed to all plugin API functions"
```

Fields in the context structure:
- `api`: API version number for compatibility checking
- `version`: E9Tool version string
- `out`: Output stream for sending JSON-RPC messages to E9Patch
- `argv`: Plugin command-line arguments
- `context`: User-defined context pointer from `e9_plugin_init()`
- `elf`: Pointer to the input ELF file structure
- `Is`: Pointer to all disassembled instructions
- `idx`: Current instruction index (-1 if not applicable)
- `I`: Current instruction information (NULL if not applicable)
- `id`: Current patch ID

Sources: [src/e9tool/e9plugin.h:47-59]()

### Plugin API Functions

The plugin API consists of seven main functions that plugins can implement:

1. **e9_plugin_init** - Required for plugin initialization
   ```c
   void *e9_plugin_init(const Context *cxt);
   ```

2. **e9_plugin_event** - Handles events from E9Tool
   ```c
   void e9_plugin_event(const Context *cxt, Event event);
   ```

3. **e9_plugin_match** - Determines if an instruction matches
   ```c
   intptr_t e9_plugin_match(const Context *cxt);
   ```

4. **e9_plugin_code** - Provides code for the trampoline template
   ```c
   void e9_plugin_code(const Context *cxt);
   ```

5. **e9_plugin_data** - Provides data for the trampoline template
   ```c
   void e9_plugin_data(const Context *cxt);
   ```

6. **e9_plugin_patch** - Provides metadata for a specific instruction
   ```c
   void e9_plugin_patch(const Context *cxt);
   ```

7. **e9_plugin_fini** - Cleans up resources before plugin unloading
   ```c
   void e9_plugin_fini(const Context *cxt);
   ```

Plugins don't need to implement all functions - only those relevant to their purpose.

Sources: [src/e9tool/e9plugin.h:61-75]()

## Using Plugins

### Creating a Plugin

To create a plugin, you need to:

1. Create a shared library that implements some or all of the plugin API functions
2. Compile it as a shared object (.so) file with appropriate flags
3. Use it with E9Tool via command-line options

Basic compilation example:
```
g++ -std=c++11 -fPIC -shared -o myplugin.so myplugin.cpp -I src/e9tool/
```

### Loading Plugins

E9Tool loads plugins via the `--plugin` option or the abbreviated form. The syntax is:

```
--plugin=pluginname:option
```

Where:
- `pluginname` is the name of the plugin (with or without .so extension)
- `option` is an optional argument passed to the plugin

Multiple plugin options can be specified by providing the `--plugin` argument multiple times.

Sources: [src/e9tool/e9tool.cpp:849-860](), [src/e9tool/e9tool.cpp:166-222]()

### Using Plugins for Matching and Patching

Once loaded, plugins can be used in E9Tool's matching and patching expressions:

For matching instructions:
```
-M 'plugin(pluginname).match()'
```

For patching matched instructions:
```
-P 'plugin(pluginname).patch()'
```

These expressions integrate with E9Tool's matching and patching languages, allowing plugins to be combined with other matching and patching mechanisms.

## Key Plugin API Functions in Detail

### e9_plugin_init

The initialization function is called once when the plugin is loaded:

```c
void *e9_plugin_init(const Context *cxt);
```

This function is used to:
- Parse plugin-specific command-line arguments
- Reserve memory in the patched binary
- Define trampoline templates
- Initialize plugin state
- Return a plugin-specific context pointer (or NULL if not needed)

Sources: [src/e9tool/e9tool.cpp:260-272](), [examples/plugins/example.cpp:62-178]()

### e9_plugin_match

The matching function is called for each instruction:

```c
intptr_t e9_plugin_match(const Context *cxt);
```

This function:
- Examines the current instruction (`cxt->I`)
- Returns a non-zero value if the instruction matches, zero otherwise
- The return value can be used later in `e9_plugin_patch()`

Sources: [src/e9tool/e9tool.cpp:244-256](), [examples/plugins/example.cpp:183-209]()

### e9_plugin_code and e9_plugin_data

These functions define the code and data parts of the trampoline template:

```c
void e9_plugin_code(const Context *cxt);
void e9_plugin_data(const Context *cxt);
```

They are called once to generate template code for all matching instructions. The output is written to `cxt->out` in the E9Patch trampoline template format.

Sources: [examples/plugins/example.cpp:214-236]()

### e9_plugin_patch

This function is called for each matching instruction:

```c
void e9_plugin_patch(const Context *cxt);
```

It provides metadata for instantiating the trampoline template for a specific instruction. The metadata is written to `cxt->out` as key-value pairs.

Sources: [src/e9tool/e9tool.cpp:566-618](), [examples/plugins/example.cpp:241-255]()

## Example Plugin

The E9Patch repository includes an example plugin that demonstrates key aspects of plugin development:

```mermaid
flowchart TD
    subgraph "Example Plugin Components"
        Init["e9_plugin_init()"] --> ParseArgs["Parse arguments"]
        ParseArgs --> ReserveMemory["Reserve memory for counters"]
        ReserveMemory --> DefineTrampoline["Define trampoline template"]
        
        Match["e9_plugin_match()"] --> CheckInstr["Check instruction type"]
        CheckInstr --> ReturnValue["Return match value"]
        
        Code["e9_plugin_code()"] --> EmitCode["Emit template code"]
        
        Patch["e9_plugin_patch()"] --> EmitMetadata["Emit counter address"]
    end
```

The example plugin demonstrates:
1. Argument parsing with getopt
2. Memory reservation for counters
3. Trampoline template definition using machine code
4. Instruction matching based on instruction type
5. Metadata generation for specific instructions

Sources: [examples/plugins/example.cpp:1-256]()

## Advanced Plugin Techniques

### Direct JSON-RPC Communication

Plugins can communicate directly with E9Patch through the JSON-RPC interface by writing to `cxt->out`. Common operations include:

- Reserving memory with `sendReserveMessage()`
- Defining trampolines with `sendTrampolineMessage()`
- Sending custom binary data with `sendBytes()`

### Plugin Command-line Arguments

Plugins receive command-line arguments via the `cxt->argv` parameter. This allows users to configure plugin behavior when invoking E9Tool.

### Context Sharing

The `context` field in the Context structure allows plugins to share state between different API function calls. The pointer returned by `e9_plugin_init()` is stored by E9Tool and then passed back in the `context` field for all subsequent function calls.

## Conclusion

The E9Patch Plugin System provides a powerful extension mechanism for E9Tool, allowing for complex binary instrumentation scenarios that would be difficult or impossible to achieve with the standard matching and patching languages. By implementing the plugin API functions, developers can create custom matching and patching logic that integrates seamlessly with E9Tool's workflow.

---

# Page: E9Patch Backend

# E9Patch Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/win64_demo.c](examples/win64_demo.c)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9elf.cpp](src/e9patch/e9elf.cpp)
- [src/e9patch/e9elf.h](src/e9patch/e9elf.h)
- [src/e9patch/e9loader.h](src/e9patch/e9loader.h)
- [src/e9patch/e9loader_elf.cpp](src/e9patch/e9loader_elf.cpp)
- [src/e9patch/e9loader_pe.cpp](src/e9patch/e9loader_pe.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9pe.cpp](src/e9patch/e9pe.cpp)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)

</details>



The E9Patch Backend is the core component of the E9Patch binary rewriting system that performs the actual binary modifications. While the [E9Tool Frontend](#3) is responsible for disassembly, instruction matching, and generating patch specifications, the backend handles the low-level details of patching the binary, ensuring that the modifications are safe and correct. This page provides a comprehensive overview of the E9Patch backend's architecture, components, and functionality.

## Backend Architecture

The E9Patch backend is designed with a modular architecture that handles different aspects of the binary rewriting process. It communicates with the frontend using a JSON-RPC protocol, processes binary patching instructions, manages memory allocations for trampolines, and generates the final patched binary.

```mermaid
flowchart TD
    JSONRPC["JSON-RPC Interface"]
    Backend["E9Patch Backend"]
    JSONRPC --> Backend
    
    subgraph "Backend Components"
        BinaryHandlers["Binary Format Handlers
        (ELF/PE)"]
        TrampolineSystem["Trampoline System"]
        PatchingTactics["Patching Tactics
        (B0,B1,B2,T1,T2,T3)"]
        MemoryManager["Memory Allocation
        & Management"]
        JSONParser["JSON Parser"]
        Processor["Patch Processor"]
        Emitter["Binary Emitter"]
        Relocator["Instruction Relocator"]
    end
    
    Backend --> JSONParser
    JSONParser --> Processor
    Processor --> BinaryHandlers
    Processor --> TrampolineSystem
    Processor --> PatchingTactics
    Processor --> MemoryManager
    BinaryHandlers --> Emitter
    TrampolineSystem --> Emitter
    PatchingTactics --> Emitter
    MemoryManager --> Emitter
    
    Emitter --> OutputBinary["Patched Binary"]
    TrampolineSystem --> Relocator
    
    class Backend,BinaryHandlers,TrampolineSystem,PatchingTactics,MemoryManager,Processor emphasis
```

Sources: [src/e9patch/e9patch.cpp:713-821](). [src/e9patch/e9api.cpp:442-523](), [src/e9patch/e9tactics.cpp:1-65]()

### Backend Execution Flow

The E9Patch backend follows a specific workflow to process patching instructions and generate the modified binary:

```mermaid
sequenceDiagram
    participant Frontend as "E9Tool Frontend"
    participant API as "E9API (JSON-RPC)"
    participant Parser as "JSON Message Parser"
    participant Patching as "Patch Processing"
    participant Tactics as "Patching Tactics"
    participant Trampolines as "Trampoline System"
    participant Allocator as "Memory Allocator"
    participant Emitter as "Binary Emitter"
    
    Frontend->>API: Send binary message
    API->>Parser: Parse message
    Parser->>API: Create Binary object
    
    Frontend->>API: Send instruction messages
    API->>Parser: Parse messages
    Parser->>API: Build instruction set
    
    Frontend->>API: Send patch messages
    API->>Parser: Parse messages
    Parser->>Patching: Queue patches
    
    Frontend->>API: Send emit message
    API->>Patching: Flush patch queue
    
    loop For each patch
        Patching->>Tactics: Apply patching tactics
        Tactics->>Allocator: Allocate trampoline space
        Tactics->>Trampolines: Generate trampoline
    end
    
    Patching->>Allocator: Build mappings
    Patching->>Emitter: Create patched binary
    Emitter->>API: Return patched binary
    API->>Frontend: Send response
```

Sources: [src/e9patch/e9api.cpp:40-137](), [src/e9patch/e9api.cpp:414-527]()

## JSON-RPC API

The E9Patch backend communicates with the frontend through a JSON-RPC interface. The API supports several message types that control different aspects of the patching process.

### Message Types

| Message Type  | Purpose                                          | Key Parameters                             |
|---------------|--------------------------------------------------|-------------------------------------------|
| binary        | Initialize a new binary for patching             | filename, mode, version                    |
| instruction   | Register an instruction for potential patching   | address, offset, length                    |
| patch         | Specify a patch to apply to an instruction       | offset, trampoline                         |
| emit          | Generate the patched binary                      | filename, format                           |
| reserve       | Reserve a memory region (for loader/trampolines) | address, length, protection                |
| options       | Set patching options                             | Various option flags                       |

Sources: [src/e9patch/e9api.cpp:131-412](), [src/e9patch/e9api.cpp:413-532](), [src/e9patch/e9api.cpp:532-653]()

### Message Processing Flow

The backend processes messages in a specific order:

1. The "binary" message initializes the binary for patching
2. "instruction" messages identify instructions that might be patched
3. "patch" messages specify how to patch specific instructions
4. The "emit" message generates the final patched binary

The backend also supports batch mode, where all patches are applied at once when the "emit" message is received, rather than incrementally as each patch message arrives.

Sources: [src/e9patch/e9api.cpp:96-126](), [src/e9patch/e9patch.cpp:741-749]()

## Trampoline System

Trampolines are the core mechanism used by E9Patch to redirect execution from patched locations to inserted code. The trampoline system manages the creation, placement, and optimization of these execution redirections.

### Trampoline Structure

```mermaid
flowchart TD
    subgraph "Trampoline Structure"
        Prologue["Prologue
        (Optional relocated
        preceding instructions)"]
        
        subgraph "User Trampoline"
            UserCode["User-Provided
            Instrumentation Code"]
            Instr["Original Instruction
            (relocated)"]
        end
        
        Epilogue["Epilogue
        (Optional relocated
        subsequent instructions)"]
        
        BreakReturn["$break
        (Return to main code)"]
    end
    
    Prologue --> UserCode --> Instr --> Epilogue --> BreakReturn
    
    class Prologue,UserCode,Instr,Epilogue,BreakReturn emphasize
```

Sources: [src/e9patch/e9trampoline.cpp:35-58](), [src/e9patch/e9trampoline.cpp:73-85]()

### Trampoline Template

A trampoline is defined by a template that specifies its contents:

```c
struct Trampoline {
    int prot:31;          // Memory protections
    int preload:1;        // Pre-load trampoline?
    unsigned num_entries; // Number of entries
    Entry entries[];      // Trampoline entries
};
```

Trampoline entries can include:
- Raw bytes
- Relocated instructions
- Labels and jumps
- Special operations (e.g., the `$break` operation to return to main code)

Sources: [src/e9patch/e9patch.h:217-223](), [src/e9patch/e9trampoline.cpp:217-288]()

### Trampoline Optimizations

E9Patch implements several optimizations for trampolines:

1. **Prologue Optimization**: Allows jumping to a trampoline early by including instructions that precede the patched instruction
2. **Epilogue Optimization**: Avoids unnecessary jumps by including instructions that follow the patched instruction
3. **Jump Peephole Optimization**: Eliminates redundant jumps between trampolines

These optimizations help reduce the performance overhead of the instrumentation.

Sources: [src/e9patch/e9trampoline.cpp:290-340](), [src/e9patch/e9trampoline.cpp:214-246]()

## Memory Allocation and Management

The E9Patch backend includes a sophisticated memory allocation system that manages both virtual address space for trampolines and physical memory mappings in the patched binary.

### Virtual Address Space Allocator

The virtual address allocator is responsible for finding suitable locations for trampolines within the program's address space. It uses an interval tree data structure to efficiently track allocated and free regions.

```mermaid
classDiagram
    class Allocator {
        +Tree tree
        +iterator begin()
        +iterator end()
        +iterator find(intptr_t addr)
    }
    
    class Tree {
        +Node* root
    }
    
    class Node {
        +Alloc alloc
        +struct entry
        +uint64_t gap
        +uint64_t color
        +intptr_t lb
        +intptr_t ub
    }
    
    class Alloc {
        +intptr_t lb
        +intptr_t ub
        +const Instr* I
        +const Trampoline* T
        +unsigned entry
    }
    
    Allocator --> Tree: contains
    Tree --> Node: root references
    Node --> Node: forms tree
    Node --> Alloc: contains
```

Sources: [src/e9patch/e9patch.h:336-394](), [src/e9patch/e9alloc.cpp:37-82]()

### Memory Mapping Optimization

To minimize the size of the patched binary, E9Patch optimizes the physical memory mappings by:

1. Grouping related trampolines into contiguous memory regions
2. Optimizing the allocation of physical pages
3. Sharing pages between multiple trampolines when possible

The backend supports different granularity levels for memory optimization:
- 128-byte granularity for finer control and potentially better compression
- 4096-byte (page) granularity for simpler allocation

Sources: [src/e9patch/e9mapping.cpp:19-34](), [src/e9patch/e9api.cpp:464-484]()

## Patching Tactics

E9Patch implements various tactics for patching instructions, each with different trade-offs in terms of compatibility, size, and efficiency.

### Tactic Overview

```mermaid
flowchart TD
    I["Original Instruction"] --> TryB1["Try B1: Replace with Jump"]
    
    TryB1 -->|Success| B1["B1: Direct Jump
    to Trampoline"]
    
    TryB1 -->|Failure| TryB2["Try B2: Punned Jump"]
    TryB2 -->|Success| B2["B2: Punned Jump
    to Trampoline"]
    
    TryB2 -->|Failure| TryT1["Try T1: Prefixed Punned Jump"]
    TryT1 -->|Success| T1["T1: Add Prefix and Jump
    to Trampoline"]
    
    TryT1 -->|Failure| TryT2["Try T2: Successor Eviction"]
    TryT2 -->|Success| T2["T2: Evict Successor
    and Jump to Trampoline"]
    
    TryT2 -->|Failure| TryT3["Try T3: Neighbor Eviction"]
    TryT3 -->|Success| T3["T3: Evict Neighbor
    and Jump to Trampoline"]
    
    TryT3 -->|Failure| TryB0["Try B0: Illegal Instruction"]
    TryB0 -->|Success| B0["B0: Replace with
    Illegal Instruction"]
    
    TryB0 -->|Failure| Failed["Patching Failed"]
```

Sources: [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:97-111]()

### Tactic Details

| Tactic | Description | Applicability |
|--------|-------------|---------------|
| B0 | Replace instruction with illegal instruction (trap) | Last resort, requires signal handler |
| B1 | Replace instruction with direct jump to trampoline | Instructions ≥ 5 bytes |
| B2 | Punned jump (partial instruction replacement) | Instructions < 5 bytes |
| T1 | Prefixed punned jump (adds instruction prefix) | Instructions < 5 bytes |
| T2 | Evict successor instruction to make room | Instructions < 5 bytes |
| T3 | Evict neighboring instruction to make room | Instructions < 5 bytes |

Each tactic is tried in order until one succeeds or all fail. This approach allows E9Patch to handle a wide variety of instruction patterns and constraints.

Sources: [src/e9patch/e9tactics.cpp:433-567](), [src/e9patch/e9tactics.cpp:972-1006]()

## Binary Format Handlers

The E9Patch backend includes handlers for different binary formats, with specialized support for ELF (Linux) and PE (Windows) formats.

### ELF Handler

The ELF handler is responsible for:
1. Parsing ELF headers and segments
2. Reserving occupied address space
3. Modifying ELF structures to include the loader
4. Handling dynamic linking information
5. Implementing the patching process for ELF binaries

A key feature is the injection of a dynamic loader into the patched binary, which applies the patches at runtime.

Sources: [src/e9patch/e9elf.cpp:78-263](), [src/e9patch/e9elf.cpp:447-821]()

### PE Handler

The PE handler provides similar functionality for Windows PE executables and DLLs:
1. Parsing PE headers and sections
2. Managing Windows-specific memory layouts
3. Handling relocation information
4. Injecting the Windows-compatible loader
5. Supporting TLS callbacks and other Windows features

The PE handler must address Windows-specific challenges such as rebasing and dynamic memory allocation requirements.

Sources: [src/e9patch/e9pe.cpp:163-256](), [src/e9patch/e9pe.cpp:283-499]()

### Loader Implementation

Each binary format has its own loader implementation that is injected into the patched binary:

1. **ELF Loader**: A compact loader that uses mmap() to apply patches at runtime
2. **PE Loader**: Uses Windows-specific APIs (CreateFileMapping, MapViewOfFileEx) to apply patches

The loaders are responsible for:
- Loading trampoline code into memory
- Applying patches to the original code
- Handling initialization and finalization
- Supporting trap-based patching (tactic B0)

Sources: [src/e9patch/e9loader_elf.cpp:62-328](), [src/e9patch/e9loader_pe.cpp:252-346]()

## Configuration and Options

The E9Patch backend provides numerous configuration options to control the patching process:

| Option Category | Examples | Purpose |
|-----------------|----------|---------|
| Tactics | `--tactic-B0`, `--tactic-B1`, etc. | Enable/disable specific patching tactics |
| Optimization | `-Opeephole`, `-Ocall`, `-OCFR` | Control optimization behavior |
| Memory | `--mem-granularity`, `--mem-mapping-size` | Configure memory allocation |
| Loader | `--loader-base`, `--loader-phdr` | Control loader placement |
| Debug | `--trap`, `--trap-all` | Insert debugging traps |

These options can be set via command-line arguments or through the JSON-RPC API using the "options" message type.

Sources: [src/e9patch/e9patch.cpp:40-78](), [src/e9patch/e9patch.cpp:233-393](), [src/e9patch/e9patch.cpp:455-710]()

## Statistics and Debugging

The backend maintains various statistics about the patching process:

- Number of successfully patched instructions
- Number of failed patches
- Number of patches applied with each tactic
- Memory usage (virtual and physical)
- Input and output file sizes

These statistics can be used to evaluate the effectiveness of different patching strategies and to diagnose issues.

Sources: [src/e9patch/e9patch.cpp:85-99](), [src/e9patch/e9patch.cpp:757-767]()

### Debugging Facilities

The backend includes several debugging facilities:
- Debug log messages (enabled with `--debug`)
- Warning messages for potential issues
- Error reporting with detailed information
- Trap insertion for debugging with external tools like GDB
- Entry-point trapping to debug loader execution

Sources: [src/e9patch/e9patch.cpp:103-152](), [src/e9patch/e9api.cpp:383-412]()

## Summary

The E9Patch backend is a sophisticated binary rewriting system that leverages multiple patching strategies, advanced memory management, and format-specific handling to safely and efficiently modify binaries. Its modular design allows for extensibility, while its optimization techniques minimize performance overhead.

For more information about how to use E9Patch through its frontend interface, see the [E9Tool Frontend](#3) page. For details on the instrumentation capabilities, refer to the [Instrumentation](#5) page.

---

# Page: JSON-RPC Protocol

# JSON-RPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [src/e9patch/e9json.cpp](src/e9patch/e9json.cpp)
- [src/e9patch/e9json.h](src/e9patch/e9json.h)

</details>



This page documents the JSON-RPC protocol used for communication between e9tool (frontend) and e9patch (backend). The protocol is based on JSON-RPC 2.0 and consists of a sequence of messages sent from the frontend to the backend over stdin. Each message describes a specific action the backend should perform, such as loading a binary, defining a trampoline template, or patching an instruction.

## Protocol Overview

E9Patch uses JSON-RPC 2.0 as its API protocol. The frontend (e9tool) sends a stream of JSON-RPC messages to the backend (e9patch) via stdin, and the backend processes these messages sequentially to perform binary rewriting operations. This design enables frontend-backend separation and allows frontends to be implemented in any programming language.

The protocol is stateful and requires messages to be sent in a specific order. The backend maintains context about the binary being rewritten, registered trampoline templates, and queued patches.

**Communication Flow Diagram:**
```mermaid
sequenceDiagram
    participant Frontend as "e9tool"
    participant Stream as "stdin (JSON-RPC)"
    participant Backend as "e9patch"
    
    Note over Frontend,Backend: Initialization Phase
    Frontend->>Stream: binary message
    Stream->>Backend: Initialize binary context
    
    Frontend->>Stream: options message (optional)
    Stream->>Backend: Configure settings
    
    Frontend->>Stream: reserve messages (optional)
    Stream->>Backend: Reserve address space
    
    Note over Frontend,Backend: Template Definition Phase
    Frontend->>Stream: trampoline messages
    Stream->>Backend: Register templates
    
    Note over Frontend,Backend: Instruction Phase
    loop For nearby instructions
        Frontend->>Stream: instruction message
        Stream->>Backend: Record instruction info
    end
    
    Note over Frontend,Backend: Patching Phase (REVERSE ORDER)
    loop From highest to lowest offset
        Frontend->>Stream: patch message
        Stream->>Backend: Queue and apply patch
    end
    
    Note over Frontend,Backend: Emission Phase
    Frontend->>Stream: emit message
    Stream->>Backend: Generate output binary
```

Sources: [doc/e9patch-programming-guide.md:129-178](), [src/e9patch/e9api.cpp:714-869]()

## Message Format

Each JSON-RPC message follows the JSON-RPC 2.0 specification with the following structure:

```json
{
    "jsonrpc": "2.0",
    "method": "<method_name>",
    "params": {
        "<param1>": <value1>,
        "<param2>": <value2>
    },
    "id": <message_id>
}
```

The `jsonrpc` field must always be `"2.0"`. The `method` field specifies the operation to perform. The `params` object contains method-specific parameters. The `id` field is an integer message identifier used for tracking and error reporting.

**Internal Message Representation:**
```mermaid
classDiagram
    class Message {
        +Method method
        +size_t lineno
        +unsigned id
        +unsigned num_params
        +Param params[PARAM_MAX]
    }
    
    class Method {
        <<enumeration>>
        METHOD_BINARY
        METHOD_EMIT
        METHOD_INSTRUCTION
        METHOD_OPTIONS
        METHOD_PATCH
        METHOD_RESERVE
        METHOD_TRAMPOLINE
    }
    
    class Param {
        +ParamName name
        +ParamValue value
    }
    
    class ParamValue {
        <<union>>
        +bool boolean
        +int64_t integer
        +const char* string
        +char** strings
        +Trampoline* trampoline
        +Metadata* metadata
    }
    
    Message --> Method
    Message --> Param
    Param --> ParamValue
```

Sources: [src/e9patch/e9json.h:30-40](), [src/e9patch/e9json.h:85-115](), [src/e9patch/e9json.cpp:1271-1329]()

### Parser Extensions

The E9Patch JSON parser implements a subset of JSON with two notable extensions:

1. **Hexadecimal String Numbers**: Numbers can be represented as hexadecimal strings for readability. For example, `"address": "0x40c734"` is equivalent to `"address": 4245300`.

2. **Large Numbers**: String format can represent numbers larger than 32 bits, which are parsed as 64-bit integers.

Sources: [doc/e9patch-programming-guide.md:165-174](), [src/e9patch/e9json.cpp:422-441]()

## Message Types

The protocol defines seven message types. Each message must be sent at the appropriate phase of the rewriting process.

### binary

The `binary` message must be the first message sent. It initializes the patching context by specifying which binary file to rewrite.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `filename` | string | Yes | Absolute or relative path to the binary file |
| `mode` | string | Yes | Binary type: `"elf.exe"`, `"elf.dso"`, `"pe.exe"`, or `"pe.dll"` |
| `version` | string | No | E9Patch version string for compatibility checking |

**Valid mode values:**
- `"elf.exe"`: ELF executable (non-PIC)
- `"elf.dso"`: ELF shared object (PIC)
- `"pe.exe"`: PE executable
- `"pe.dll"`: PE dynamic library

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "binary",
    "params": {
        "filename": "/usr/bin/xterm",
        "mode": "elf.exe"
    },
    "id": 0
}
```

**Backend Processing:**
The backend calls `parseBinary()` which loads the binary file, parses its format (ELF or PE), and initializes the `Binary` structure that maintains patching state.

Sources: [doc/e9patch-programming-guide.md:181-204](), [src/e9patch/e9api.cpp:131-251](), [src/e9patch/e9json.cpp:1211-1225]()

### trampoline

The `trampoline` message registers a reusable trampoline template. Templates are referenced by name in `patch` messages and can be instantiated multiple times with different metadata.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Template identifier, must start with `$` |
| `template` | array | Yes | Template specification (see Template Specification Language) |

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "trampoline",
    "params": {
        "name": "$print",
        "template": [
            72, 141, 164, 36, 0, 192, 255, 255,
            87, 86, 80, 81, 82, 65, 83,
            72, 141, 53, {"rel32": ".LasmStr"},
            186, "$asmStrLen",
            191, 2, 0, 0, 0,
            184, 1, 0, 0, 0,
            15, 5,
            65, 91, 90, 89, 88, 94, 95,
            72, 141, 164, 36, 0, 64, 0, 0,
            "$instr",
            "$BREAK",
            ".LasmStr",
            "$asmStr"
        ]
    },
    "id": 1
}
```

The template is stored in the backend's trampoline registry and can be referenced by name (`"$print"`) in subsequent `patch` messages.

Sources: [doc/e9patch-programming-guide.md:207-374](), [src/e9patch/e9json.cpp:858-931](), [src/e9patch/e9api.cpp:660-682]()

### reserve

The `reserve` message reserves regions of virtual address space in the patched binary. Reserved regions will not be used for trampoline allocation. This is typically used to embed instrumentation code or data.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | integer/string | Yes | Base address of reservation (relative for PIC, absolute if `absolute=true`) |
| `length` | integer | Conditional | Length in bytes (required if `bytes` not specified) |
| `bytes` | array | Conditional | Initialization bytes in template format (required if `length` not specified) |
| `absolute` | boolean | No | If true, treat `address` as absolute even for PIC binaries |
| `protection` | string | No | Memory permissions: `"r--"`, `"r-x"`, `"rw-"`, `"rwx"` (default: `"r-x"`) |
| `init` | integer/string | No | Address of initialization function called at load time |
| `fini` | integer/string | No | Address of finalization function called at exit |
| `mmap` | integer/string | No | Address of custom `mmap()` implementation for loader |
| `preinit` | array | No | Raw bytes executed before loader initialization |
| `postinit` | array | No | Raw bytes executed after loader initialization |

The reserved address range is implicitly rounded to page boundaries. Trampolines and reserved memory are disjoint at the page level.

**Example 1 - Reserve empty space:**
```json
{
    "jsonrpc": "2.0",
    "method": "reserve",
    "params": {
        "address": 2097152,
        "length": 65536,
        "protection": "r-x"
    },
    "id": 1
}
```

**Example 2 - Reserve with initialization data:**
```json
{
    "jsonrpc": "2.0",
    "method": "reserve",
    "params": {
        "address": 23687168,
        "protection": "r-x",
        "bytes": [127, 69, 76, 70, 2, 1, 1, 0, 0, 0]
    },
    "id": 2
}
```

Sources: [doc/e9patch-programming-guide.md:377-440](), [src/e9patch/e9api.cpp:532-656](), [src/e9patch/e9json.cpp:1040-1051]()

### instruction

The `instruction` message provides metadata about instructions in the binary. The backend does not disassemble or analyze the binary itself; it relies on the frontend to supply instruction information.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | integer/string | Yes | Virtual address of the instruction |
| `length` | integer | Yes | Instruction length in bytes |
| `offset` | integer | Yes | File offset in the input binary |

**Important:** It is not necessary to send `instruction` messages for every instruction in the binary. Only send messages for:
1. Instructions that will be patched
2. Instructions within the short jump distance ([-128, 127] bytes) of a patch location

This range is necessary because the backend may need to use nearby instructions when applying certain patching tactics (e.g., T2 successor eviction, T3 neighbor eviction).

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "instruction",
    "params": {
        "address": 4533271,
        "length": 3,
        "offset": 338967
    },
    "id": 10
}
```

The backend stores instruction information in its `Instr` structure and uses it during patch application.

Sources: [doc/e9patch-programming-guide.md:442-480](), [src/e9patch/e9api.cpp:256-356](), [src/e9patch/e9patch.h:113-155]()

### patch

The `patch` message instructs the backend to patch a specific instruction. This is the core operation of the rewriting process.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `offset` | integer | Yes | File offset identifying the instruction (must match a previous `instruction` message) |
| `trampoline` | string/array | Yes | Trampoline template name (e.g., `"$print"`) or inline template |
| `metadata` | object | No | Macro name-to-value mappings for template instantiation |

**Critical Ordering Requirement:** Patch messages must be sent in **reverse order** by file offset. The patch with the highest offset must be sent first, then the second highest, etc. This reverse execution order is essential for managing dependencies between patch locations.

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "patch",
    "params": {
        "trampoline": "$print",
        "metadata": {
            "$asmStr": "jmp 0x406ac0\n",
            "$asmStrLen": {"int32": 13}
        },
        "offset": 338996
    },
    "id": 43
}
```

**Backend Processing:**
The backend queues the patch and attempts to apply it using the patch tactic fallback chain (T0 → B1 → B2 → T1 → T2 → T3 → B0). The queue is flushed when a patch at a significantly different offset is received or when the `emit` message is received.

Sources: [doc/e9patch-programming-guide.md:482-522](), [src/e9patch/e9api.cpp:360-411](), [src/e9patch/e9api.cpp:57-126]()

### options

The `options` message allows the frontend to dynamically modify backend configuration options. Options apply to all subsequent messages.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `argv` | array | Yes | Array of command-line option strings |

Options use the same format as e9patch command-line arguments. Common options include:
- `--tactic-<name>=<bool>`: Enable/disable specific patching tactics
- `--mem-mapping-size=<size>`: Set memory mapping size
- `--mem-granularity=<size>`: Set memory allocation granularity
- `--static-loader`: Use static loader instead of dynamic
- `--trap-all`: Use trap-based patching for all instructions

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "options",
    "params": {
        "argv": ["--tactic-T3=false", "--mem-mapping-size=4096"]
    },
    "id": 777
}
```

Sources: [doc/e9patch-programming-guide.md:525-548](), [src/e9patch/e9patch.cpp:447-709](), [src/e9patch/e9json.cpp:1012-1036]()

### emit

The `emit` message finalizes the rewriting process and writes the output file. This must be the last message sent. The backend flushes any queued patches, optimizes trampolines, and generates the output binary.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `filename` | string | Yes | Path where the output file will be written |
| `format` | string | Yes | Output format type |

**Valid format values:**

| Format | Description |
|--------|-------------|
| `"binary"` | Complete ELF/PE binary with embedded loader |
| `"patch"` | Binary diff (only modified bytes) |
| `"patch.gz"` | Gzip-compressed binary diff |
| `"patch.bz2"` | Bzip2-compressed binary diff |
| `"patch.xz"` | XZ-compressed binary diff |

**Example:**
```json
{
    "jsonrpc": "2.0",
    "method": "emit",
    "params": {
        "filename": "a.out",
        "format": "binary"
    },
    "id": 82535
}
```

**Backend Processing:**
The backend performs the following steps:
1. Flush the patch queue by calling `queueFlush()`
2. Build the final trampoline entry set
3. Create and optimize memory mappings
4. Flatten all trampolines (convert templates to bytes)
5. Optimize jump instructions
6. Emit the output file in the requested format

Sources: [doc/e9patch-programming-guide.md:551-574](), [src/e9patch/e9api.cpp:416-527](), [src/e9patch/e9json.cpp:1194-1210]()

## Message Ordering Requirements

The protocol requires strict message ordering for correct operation.

### Required Message Sequence

1. **binary** - Must be first message
2. **options** - (Optional) Can appear anytime after `binary`
3. **trampoline** - Define templates before they are referenced in `patch` messages
4. **reserve** - (Optional) Should be sent before `instruction` messages
5. **instruction** - Send before corresponding `patch` messages
6. **patch** - **Must be in reverse order by file offset** (highest offset first)
7. **emit** - Must be last message

### Reverse Order Requirement for Patch Messages

Patch messages must be sent in reverse order by file offset. This is a critical requirement because:

1. **Relative Offset Calculation**: When a patch is applied, it may require calculating relative offsets to other patched instructions. Processing in reverse order ensures that higher-offset patches are already placed when lower-offset patches need to reference them.

2. **Dependency Management**: Patches at higher addresses may depend on the availability of space or specific bytes at lower addresses. Reverse order processing resolves these dependencies correctly.

3. **Tactic Selection**: Some patching tactics (e.g., T2 successor eviction) depend on the state of subsequent instructions. Reverse order ensures the correct state is available.

**Example Ordering:**
```
instruction offset=1000 (patch location 1)
instruction offset=2000 (patch location 2)
instruction offset=3000 (patch location 3)

patch offset=3000  (sent first)
patch offset=2000  (sent second)
patch offset=1000  (sent last)
```

**Violation Consequences:** If patches are not sent in reverse order, the backend may:
- Calculate incorrect relative offsets
- Select suboptimal patching tactics
- Fail to apply patches entirely

Sources: [doc/e9patch-programming-guide.md:499-504](), [src/e9patch/e9api.cpp:57-126]()

### Patch Queue Processing

The backend maintains a patch queue that is flushed when:
1. A new patch is received that is more than `option_batch` bytes away from the previous patch
2. The `emit` message is received

**Patch Queue Flow:**
```mermaid
flowchart TD
    PatchMsg["patch message received"]
    QueuePatch["queuePatch()"]
    CheckFlush{"Distance > batch threshold?"}
    Flush["queueFlush()"]
    QueueAdd["Add to patch queue"]
    ApplyPatch["patch()"]
    TryTactic["Try tactic T0"]
    TacticFail{"Success?"}
    NextTactic["Try next tactic"]
    Done["Patch applied"]
    
    PatchMsg --> QueuePatch
    QueuePatch --> CheckFlush
    CheckFlush -->|Yes| Flush
    CheckFlush -->|No| QueueAdd
    Flush --> ApplyPatch
    QueueAdd --> Done
    ApplyPatch --> TryTactic
    TryTactic --> TacticFail
    TacticFail -->|No| NextTactic
    NextTactic --> TacticFail
    TacticFail -->|Yes| Done
```

Sources: [src/e9patch/e9api.cpp:57-126](), [src/e9patch/e9tactics.cpp:52-649]()

## Template Specification Language

Trampoline templates use a low-level specification language that describes byte sequences, macros, labels, and data elements. The backend instantiates templates by replacing macros with instruction-specific values provided in the `metadata` parameter of `patch` messages.

### Template Elements

Templates are specified as JSON arrays containing the following element types:

| Element Type | JSON Representation | Description |
|--------------|---------------------|-------------|
| Byte | `0`-`255` | Raw byte value |
| Macro | `"$name"` | Placeholder expanded by metadata or builtin |
| Label | `".Lname"` | Address marker, referenced by relative offsets |
| int8 | `{"int8": <value>}` | Signed 8-bit integer |
| int16 | `{"int16": <value>}` | Signed 16-bit little-endian integer |
| int32 | `{"int32": <value>}` | Signed 32-bit little-endian integer |
| int64 | `{"int64": <value>}` | Signed 64-bit little-endian integer |
| rel8 | `{"rel8": "<label>"}` | 8-bit relative offset to label |
| rel32 | `{"rel32": "<label>"}` | 32-bit relative offset to label |
| string | `{"string": "<text>"}` | Null-terminated string |
| zeroes | `{"zeroes": <count>}` | Sequence of zero bytes |
| null | `null` | Empty element (no-op) |

Sources: [doc/e9patch-programming-guide.md:230-255](), [src/e9patch/e9json.cpp:586-853]()

### Builtin Macros

Several macros are implicitly defined and available in all templates:

| Macro | Description |
|-------|-------------|
| `$bytes` | Original instruction bytes (unmodified) |
| `$instr` | Relocated instruction bytes (adjusted for position) |
| `$break` | Thin break - single `jmp rel32` to next instruction |
| `$BREAK` | Fat break - optimized multi-instruction break sequence |
| `$take` | Jump to branch-taken target (for conditional jumps) |

**Thin vs Fat Breaks:**
- `$break`: Always implemented as a single 5-byte `jmp rel32` instruction
- `$BREAK`: May use multiple instructions for better optimization (e.g., `jmp rel32` to a trampoline that contains another `jmp`)

Each trampoline should use exactly one `$BREAK` and any additional breaks should use `$break` for optimal space usage.

Sources: [doc/e9patch-programming-guide.md:256-275](), [src/e9patch/e9json.cpp:606-650]()

### Builtin Labels

Several labels are implicitly defined:

| Label | Description |
|-------|-------------|
| `.Lbreak` | Address corresponding to `$break` macro |
| `.Ltake` | Address corresponding to `$take` macro |
| `.Linstr` | Address of the original instruction being patched |
| `.Lconfig` | Address of the E9Patch configuration structure |

Sources: [doc/e9patch-programming-guide.md:276-282](), [src/e9patch/e9trampoline.cpp:129-171]()

### Metadata Instantiation

User-defined macros in templates (e.g., `"$asmStr"`, `"$asmStrLen"`) are instantiated using the `metadata` parameter in `patch` messages. Each metadata entry maps a macro name to a value in template format.

**Example Template with Macros:**
```json
{
    "name": "$print",
    "template": [
        72, 141, 53, {"rel32": ".LasmStr"},
        186, "$asmStrLen",
        "$instr",
        "$BREAK",
        ".LasmStr",
        "$asmStr"
    ]
}
```

**Metadata for Instantiation:**
```json
{
    "metadata": {
        "$asmStr": {"string": "jmp 0x406ac0\n"},
        "$asmStrLen": {"int32": 13}
    }
}
```

The backend replaces `"$asmStr"` with the string bytes and `"$asmStrLen"` with the value `13` when instantiating the template.

Sources: [doc/e9patch-programming-guide.md:370-374](), [src/e9patch/e9json.cpp:970-1007](), [src/e9patch/e9trampoline.cpp:339-549]()

## Parser Implementation

E9Patch implements a custom JSON parser optimized for the protocol's specific needs. Most general-purpose C++ JSON parsers are too slow and memory-intensive for the high volume of messages processed during binary rewriting.

### Parser Structure

**Parser Class:**
```mermaid
classDiagram
    class Parser {
        +FILE* stream
        +size_t lineno
        +char peek
        +bool b
        +int32_t i
        +char s[STRING_MAX]
        +char getc()
        +void ungetc()
        +bool isPipe()
    }
    
    class getMessage {
        <<function>>
        +getMessage(FILE*, size_t, Message&)
    }
    
    class parseParams {
        <<function>>
        +parseParams(Parser&, Message&)
    }
    
    class parseTrampoline {
        <<function>>
        +parseTrampoline(Parser&)
    }
    
    Parser --> getMessage
    getMessage --> parseParams
    parseParams --> parseTrampoline
```

The parser maintains minimal state and uses a single-character lookahead (`peek`) for efficient tokenization.

Sources: [src/e9patch/e9json.cpp:80-114](), [src/e9patch/e9json.cpp:1271-1329]()

### Token Recognition

**Token Types:**
| Token | Code | Description |
|-------|------|-------------|
| `TOKEN_NONE` | `'\0'` | No token cached |
| `TOKEN_NULL` | `'0'` | JSON null value |
| `TOKEN_BOOL` | `'B'` | Boolean (true/false) |
| `TOKEN_STRING` | `'S'` | String value |
| `TOKEN_NUMBER` | `'N'` | Integer number |
| `:` | `':'` | Colon separator |
| `,` | `','` | Comma separator |
| `{` | `'{'` | Object open |
| `}` | `'}'` | Object close |
| `[` | `'['` | Array open |
| `]` | `']'` | Array close |
| `EOF` | `EOF` | End of file |

The tokenizer is implemented in `peekToken()` and `getToken()` functions which handle whitespace skipping, keyword recognition, and number parsing.

Sources: [src/e9patch/e9json.cpp:62-70](), [src/e9patch/e9json.cpp:225-376]()

### Caching and Deduplication

The parser implements caching for frequently duplicated data:

**String Cache:**
Strings are deduplicated using a `std::set<const char *, CStrCmp>` cache. Identical strings share the same memory allocation.

**Bytes Cache:**
Byte sequences are deduplicated using a `std::set<Bytes, BytesCmp>` cache that compares byte arrays by length and content.

**Trampoline Cache:**
Complete trampoline templates are cached using a `std::set<Trampoline *, TrampolineCmp>` to avoid redundant allocations.

This caching significantly reduces memory usage when the same strings, byte sequences, or trampolines appear in many messages.

Sources: [src/e9patch/e9json.cpp:153-220]()

## Error Handling

The E9Patch JSON-RPC API implements thorough error handling to provide meaningful error messages when something goes wrong.

1. **Invalid JSON**: Error messages include line numbers for easy debugging
2. **Missing Parameters**: Detailed errors for missing required parameters
3. **Invalid Parameter Values**: Type checking and value validation
4. **Patching Failures**: Statistics are provided for successful and failed patches

When errors occur, E9Patch attempts to provide specific information about the failure, including the message ID, parameter names, and expected values.

Sources: [src/e9patch/e9json.cpp:104-152](), [src/e9patch/e9patch.cpp:104-152]()

## Performance Considerations

The JSON-RPC API is designed for efficiency, with several optimizations:

1. **Custom JSON Parser**: A lightweight JSON parser optimized for the specific needs of E9Patch
2. **String and Bytes Caching**: Identical strings and byte arrays are cached to reduce memory usage
3. **Reverse Order Processing**: Patches are processed in reverse order to manage dependencies efficiently
4. **Batch Mode**: The `--batch` option allows for processing all patches at once instead of incrementally

These optimizations help ensure that the JSON-RPC communication doesn't become a bottleneck in the binary rewriting process.

Sources: [src/e9patch/e9json.cpp:170-196](), [src/e9patch/e9patch.cpp:40-43]()

---

# Page: Trampoline System

# Trampoline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)

</details>



The trampoline system is a core component of the E9Patch binary rewriting framework. It provides the mechanism for redirecting execution flow from original code locations to patched code, enabling E9Patch to apply instrumentation and modifications to binaries without changing their overall behavior. For information about higher-level instrumentation mechanisms that use the trampoline system, see [Call Trampolines](#5.1).

## Overview of Trampolines

In E9Patch, a trampoline is a dynamically generated code segment that gets inserted into the patched binary. When an instruction is patched, execution jumps to a corresponding trampoline, which executes the desired modifications and then returns control back to the original program flow.

```mermaid
flowchart LR
    subgraph "Original Binary"
        I1["Instruction 1"]
        I2["Instruction 2 (to be patched)"]
        I3["Instruction 3"]
        I1 --> I2 --> I3
    end
    
    subgraph "Patched Binary"
        P1["Instruction 1"]
        P2["Jump to Trampoline"]
        P3["Instruction 3"]
        
        P1 --> P2 --> T
        T --> P3
    end
    
    subgraph "Trampoline Space"
        T["Trampoline:\n1. Save state\n2. Execute custom code\n3. Execute original instruction\n4. Restore state\n5. Return to original flow"]
    end
```

Sources: [src/e9patch/e9trampoline.cpp:36-58](), [src/e9patch/e9patch.h:217-223]()

## Trampoline Structure

A trampoline in E9Patch consists of three main components:

```mermaid
flowchart LR
    subgraph "Trampoline Structure"
        P["PROLOGUE"] --> M["TRAMPOLINE"] --> E["EPILOGUE"]
    end
    
    style P fill:white,stroke:black
    style M fill:white,stroke:black
    style E fill:white,stroke:black
    
    P_DESC["Instructions from before\nthe patched instruction"] -.- P
    M_DESC["User-defined trampoline code"] -.- M
    E_DESC["Instructions from after\nthe patched instruction"] -.- E
```

1. **Prologue**: Contains relocated instructions from before the patched instruction. Serves as a "landing pad" for optimization purposes.
   
2. **Main Trampoline**: The core user-defined trampoline code that implements the desired modification or instrumentation.
   
3. **Epilogue**: Contains relocated instructions from after the patched instruction. Helps avoid unnecessary jumps back to the main program.

The prologue and epilogue components are optimizations that reduce the overhead of control flow transfers, significantly improving performance of the patched binary.

Sources: [src/e9patch/e9trampoline.cpp:36-58](), [src/e9patch/e9trampoline.cpp:290-338](), [src/e9patch/e9trampoline.cpp:214-288]()

## Trampoline Templates

Trampolines are defined using templates, which provide a flexible way to specify the code and data that should be included in the trampoline.

### Template Representation

A trampoline template is represented by the `Trampoline` structure, which contains:

- Protection flags (read/write/execute)
- Preload flag (whether to load the trampoline during initialization)
- Array of template entries

Each entry in the template can be one of several types:

| Entry Type | Description |
|------------|-------------|
| ENTRY_BYTES | Raw byte sequence |
| ENTRY_ZEROES | Sequence of zero bytes |
| ENTRY_LABEL | A named location in the trampoline |
| ENTRY_MACRO | A macro that expands to other entries |
| ENTRY_REL8/32 | 8-bit or 32-bit relative offset |
| ENTRY_INT8/16/32/64 | Integer value of various sizes |
| ENTRY_INSTR | Relocated instruction from original code |
| ENTRY_BREAK | Return to original program flow |
| ENTRY_TAKE | Branch taken case for conditional jumps |

Sources: [src/e9patch/e9patch.h:170-195](), [src/e9patch/e9patch.h:193-222](), [src/e9patch/e9trampoline.cpp:341-443]()

### Built-in Macros and Labels

E9Patch provides several built-in macros and labels that can be used in trampoline templates:

| Macro/Label | Description |
|-------------|-------------|
| $bytes | Original byte sequence of the patched instruction |
| $instr | Instruction sequence that emulates the patched instruction |
| $break | "Thin" break - returns control to the next instruction |
| $BREAK | "Fat" break - optimized return to program flow |
| $take | Redirects to branch-taken address for conditional jumps |
| .Lbreak | Address corresponding to $break |
| .Ltake | Address corresponding to $take |
| .Linstr | Address of the matching instruction |
| .Lconfig | Address of the E9Patch configuration structure |

Sources: [doc/e9patch-programming-guide.md:237-282](), [src/e9patch/e9trampoline.cpp:467-497]()

## Trampoline Building Process

The process of building and using trampolines involves several steps:

```mermaid
flowchart TD
    M["Match Instruction"] --> PA["Parse Template"]
    PA --> CS["Calculate Size"]
    CS --> AA["Allocate Address Space"]
    AA --> BT["Build Trampoline"]
    BT --> FT["Flatten Trampoline"]
    FT --> P["Patch Original Instruction"]
    P --> EX["Execute at Runtime"]
    
    CS --> OPT["Apply Optimizations\n(Prologue/Epilogue)"]
    OPT --> BT
```

1. **Template Parsing**: The trampoline template is parsed from the user specification.

2. **Size Calculation**: The size of the trampoline is calculated based on the template (`getTrampolineSize`).

3. **Address Space Allocation**: Virtual address space is allocated for the trampoline.

4. **Trampoline Building**: The trampoline is built according to the template, applying any optimizations.

5. **Flattening**: The trampoline template is converted to raw binary code (`flattenTrampoline`).

6. **Instruction Patching**: The original instruction is patched to jump to the trampoline.

Sources: [src/e9patch/e9trampoline.cpp:499-695](), [src/e9patch/e9api.cpp:358-411](), [src/e9patch/e9tactics.cpp:136-155]()

## Address Space Allocation

Trampolines require virtual address space to be allocated in the target binary. This allocation is managed through the `Alloc` structure, which tracks:

- Address range (lower and upper bounds)
- Associated instruction
- Trampoline template or flattened bytes
- Entry point offset

```mermaid
flowchart LR
    subgraph "Virtual Address Space"
        OS["OS Code"]
        BI["Binary Code"]
        TS["Trampoline Space"]
        DS["Data Space"]
    end
    
    subgraph "Allocator"
        IT["Interval Tree"]
    end
    
    BI -- "Patched Instruction\nJumps To" --> TS
    IT -- "Tracks\nAllocation" --> TS
```

The allocator is responsible for finding suitable locations for trampolines while respecting constraints like:

- Relative jump distance limitations
- Memory protection requirements
- Page boundary considerations

Sources: [src/e9patch/e9patch.h:320-331](), [src/e9patch/e9alloc.cpp](), [src/e9patch/e9tactics.cpp:241-302]()

## Entry Points and Mapping

E9Patch maintains a mapping from original instruction addresses to trampoline entry points using the `EntryPoint` structure and `EntrySet` map:

```mermaid
flowchart TD
    subgraph "EntrySet Map"
        A1["Address 1"] --> EP1["EntryPoint 1"]
        A2["Address 2"] --> EP2["EntryPoint 2"]
        A3["Address 3"] --> EP3["EntryPoint 3"]
    end
    
    subgraph "EntryPoint Structure"
        I["Original Instruction Pointer"]
        E["Trampoline Entry Address"]
        T8["Is 8-bit Jump Target?"]
        T32["Is 32-bit Jump Target?"]
    end
    
    EP2 --> I
    EP2 --> E
    EP2 --> T8
    EP2 --> T32
```

This mapping is crucial during patching to determine where each instruction should jump to, and during optimization to identify potential targets for peephole optimizations.

Sources: [src/e9patch/e9patch.h:470-478](), [src/e9patch/e9trampoline.cpp:700-733]()

## Trampoline Optimization

E9Patch implements several optimizations to improve the performance of trampolines:

### Prologue/Epilogue Optimization

By including instructions from before and after the patched instruction in the trampoline, E9Patch can reduce the number of jumps required, improving locality and performance.

### Peephole Optimization

When the `-Opeephole` option is enabled, E9Patch analyzes jump patterns and optimizes them by:

- Redirecting consecutive jumps directly to their final destination
- Grouping trampolines to improve code locality
- Reusing trampolines when possible

Sources: [src/e9patch/e9trampoline.cpp:214-288](), [src/e9patch/e9trampoline.cpp:290-338](), [src/e9patch/e9optimize.cpp]()

## Integration with Patching Tactics

E9Patch uses different patching tactics, each with a different approach to redirecting execution to trampolines:

```mermaid
flowchart TD
    inst["Instruction to Patch"]
    
    subgraph "Basic Tactics"
        B0["B0: SIGILL"]
        B1["B1: Jump"]
        B2["B2: Punned Jump"]
    end
    
    subgraph "Trampoline Tactics"
        T0["T0: Grouping"]
        T1["T1: Prefixed Punned Jump"]
        T2["T2: Successor Eviction"]
        T3["T3: Neighbor Eviction"]
    end
    
    inst --> B0
    inst --> B1
    inst --> B2
    inst --> T0
    inst --> T1
    inst --> T2
    inst --> T3
    
    B1 & B2 & T1 & T2 & T3 --> tramp["Trampoline"]
```

- **B0**: Replaces instruction with an illegal instruction that triggers a SIGTRAP
- **B1**: Replaces instruction with a jump to a trampoline
- **B2**: Uses a "punned jump" (reuses parts of the original instruction)
- **T0**: Groups multiple patches together
- **T1**: Uses a prefixed punned jump
- **T2**: Evicts the instruction after the patched instruction
- **T3**: Evicts a neighboring instruction

Each tactic has different trade-offs and constraints, and E9Patch selects the most appropriate one based on the context.

Sources: [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:433-880]()

## JSON-RPC Interface

E9Patch exposes the trampoline system through a JSON-RPC interface, allowing flexible definition of trampolines:

```json
{
  "jsonrpc": "2.0",
  "method": "trampoline",
  "params": {
    "name": "$print",
    "template": [
      72, 141, 164, 36, 0, 192, 255, 255,  // lea -0x4000(%rsp),%rsp
      87,                                  // push %rdi
      86,                                  // push %rsi
      /* ... more bytes ... */
      "$instr",                            // Execute the original instruction
      "$BREAK",                            // Return to original flow
      ".LasmStr",                          // Label for string data
      "$asmStr"                            // String to print
    ]
  },
  "id": 1
}
```

This interface allows frontend tools like E9Tool to generate and send custom trampolines to E9Patch.

Sources: [doc/e9patch-programming-guide.md:284-356](), [src/e9patch/e9json.cpp]()

## Loader Support

The E9Patch loader (`e9loader_elf.cpp` and `e9loader_pe.cpp`) provides runtime support for trampolines, including:

- Memory mapping and protection
- Trampoline loading and initialization
- Trap handling for illegal instruction tactics
- Platform-specific features (ELF vs. PE)

```mermaid
flowchart TD
    subgraph "E9Patch Loader"
        Config["Configuration Structure"]
        Maps["Memory Maps"]
        Traps["Trap Handlers"]
        Init["Initialization Code"]
        Fini["Finalization Code"]
    end
    
    subgraph "Runtime Flow"
        Load["Load Original Program"]
        Setup["Setup Trampolines"]
        Exec["Execute Program"]
        Handle["Handle Traps/Signals"]
        Clean["Cleanup"]
    end
    
    Load --> Setup
    Setup --> Exec
    Exec --> Handle
    Handle --> Exec
    Exec --> Clean
    
    Config --> Setup
    Maps --> Setup
    Traps --> Handle
    Init --> Setup
    Fini --> Clean
```

The loader handles the transition between the original program and trampolines, ensuring that state is properly saved and restored.

Sources: [src/e9patch/e9loader_elf.cpp:43-258](), [src/e9patch/e9loader.h:38-113](), [src/e9patch/e9elf.cpp:448-481]()

## Evictee Trampolines

E9Patch also supports "evictee" trampolines, which are special trampolines used when an instruction is evicted by a patching tactic:

```c
const Trampoline *evicteeTrampoline = nullptr;

void __attribute__((__constructor__(8000))) evicteeTrampolineInit(void)
{
    size_t num_entries = 2;
    uint8_t *ptr =
        new uint8_t[sizeof(Trampoline) + num_entries * sizeof(Entry)];
    Trampoline *T          = (Trampoline *)ptr;
    T->prot                = PROT_READ | PROT_EXEC;
    T->num_entries         = num_entries;
    T->preload             = false;
    T->entries[0].kind     = ENTRY_INSTR;
    T->entries[0].length   = 0;
    T->entries[0].bytes    = nullptr;
    T->entries[1].kind     = ENTRY_BREAK;
    T->entries[1].optimize = true;
    T->entries[1].bytes    = nullptr;

    evicteeTrampoline = T;
}
```

This trampoline is designed to execute the evicted instruction and then return to the original program flow, ensuring that the evicted instruction is still executed even though it has been displaced.

Sources: [src/e9patch/e9trampoline.cpp:62-85](), [src/e9patch/e9tactics.cpp:437-438]()

## Summary

The trampoline system is the core mechanism that enables E9Patch to rewrite binaries effectively. It provides:

1. A flexible template-based approach for defining code modifications
2. Efficient execution redirection through various patching tactics
3. Optimization mechanisms to minimize performance overhead
4. Platform-independent operation (supporting both ELF and PE formats)
5. Integration with the rest of the E9Patch framework

By understanding how trampolines work, developers can effectively leverage E9Patch for various binary instrumentation and modification tasks.

---

# Page: Instruction Relocation

# Instruction Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9patch/e9alloc.cpp](src/e9patch/e9alloc.cpp)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9patch/e9trampoline.h](src/e9patch/e9trampoline.h)
- [src/e9patch/e9x86_64.cpp](src/e9patch/e9x86_64.cpp)
- [src/e9patch/e9x86_64.h](src/e9patch/e9x86_64.h)
- [test/stresstest/stresstest.sh](test/stresstest/stresstest.sh)

</details>



## Purpose and Scope

This page documents the instruction relocation engine in E9Patch, which is responsible for rewriting x86-64 instructions so they can execute correctly at different virtual addresses. When instructions are moved from their original location to trampolines, position-dependent encodings must be adjusted to maintain correct program semantics.

For information about the trampoline system that uses instruction relocation, see [Trampoline System](#4.2). For details on how relocated instructions are used in patching strategies, see [Patching Tactics](#4.5).

---

## Overview

Instruction relocation is the process of adjusting an instruction's encoding so it executes correctly at a different address. This is necessary because:

1. **PC-relative addressing**: Many x86-64 instructions encode offsets relative to the program counter (RIP), which change when the instruction moves
2. **Position-independent code**: PIC binaries require special handling for call instructions to maintain correct return addresses
3. **Control-flow transfers**: Jump and call targets must be recalculated for the new location

E9Patch implements a custom "DIY decoder" rather than using a third-party disassembler. This approach is leaner and more efficient because only partial instruction decoding is required for relocation purposes.

**Sources**: [src/e9patch/e9x86_64.cpp:1-33](), [src/e9patch/e9x86_64.h:1-40]()

---

## Architecture

### DIY Decoder Design

```mermaid
graph TB
    Input["Instruction Bytes<br/>(uint8_t* bytes, size)"]
    
    subgraph "Decode Pipeline"
        DecodePrefix["decodePrefix()<br/>Extract REX, address override"]
        DecodeOpcode["decodeOpcode()<br/>Identify encoding & opcode"]
        ClassifyInstr["Classify Instruction<br/>PC-rel? Call? Jmp?"]
    end
    
    subgraph "Relocation Logic"
        NoPCRel["No PC-relative<br/>Copy as-is"]
        PCRel32["PC-relative 32-bit<br/>Adjust offset"]
        PCRel8["PC-relative 8-bit<br/>Adjust or expand"]
        CallInstr["Call instruction<br/>Special handling"]
    end
    
    Output["Relocated Bytes<br/>(Buffer* buf)"]
    
    Input --> DecodePrefix
    DecodePrefix --> DecodeOpcode
    DecodeOpcode --> ClassifyInstr
    
    ClassifyInstr -->|"No relocation"| NoPCRel
    ClassifyInstr -->|"Has rel32"| PCRel32
    ClassifyInstr -->|"Has rel8"| PCRel8
    ClassifyInstr -->|"Call/Jmp"| CallInstr
    
    NoPCRel --> Output
    PCRel32 --> Output
    PCRel8 --> Output
    CallInstr --> Output
```

**Diagram: DIY Decoder Pipeline**

The decoder operates in stages:
1. **Prefix decoding**: Extracts REX prefixes and segment/size overrides
2. **Opcode decoding**: Handles single-byte, two-byte (0F), and three-byte (0F38/0F3A) opcodes, plus VEX/EVEX encodings
3. **Classification**: Determines if the instruction requires relocation
4. **Relocation**: Applies appropriate transformation based on instruction type

**Sources**: [src/e9patch/e9x86_64.cpp:28-33](), [src/e9patch/e9x86_64.cpp:284-308]()

---

## Prefix and Opcode Decoding

### Prefix Decoding

The `decodePrefix()` function extracts instruction prefixes:

```mermaid
graph LR
    Start["Instruction Start"]
    
    subgraph "Recognized Prefixes"
        REX["REX (0x40-0x4F)<br/>Stored in rex"]
        Addr32["Address override (0x67)<br/>Sets addr32 flag"]
        Lock["LOCK (0xF0)"]
        Rep["REP/REPNE (0xF2/0xF3)"]
        Seg["Segment overrides<br/>(0x2E/0x36/0x3E/0x26/0x64/0x65)"]
        OpSize["Operand size (0x66)"]
    end
    
    FirstNonPrefix["First Non-Prefix Byte"]
    
    Start --> REX
    Start --> Addr32
    Start --> Lock
    Start --> Rep
    Start --> Seg
    Start --> OpSize
    
    REX --> FirstNonPrefix
    Addr32 --> FirstNonPrefix
    Lock --> FirstNonPrefix
    Rep --> FirstNonPrefix
    Seg --> FirstNonPrefix
    OpSize --> FirstNonPrefix
```

**Diagram: Instruction Prefix Recognition**

The function returns the index of the first non-prefix byte and outputs:
- `rex`: The REX prefix byte (0x40-0x4F) if present, otherwise 0
- `addr32`: True if 0x67 address-size override is present

**Sources**: [src/e9patch/e9x86_64.cpp:61-98]()

### Opcode Decoding

The `decodeOpcode()` function handles multiple encoding schemes:

| Encoding | Identification | Example Instructions |
|----------|---------------|---------------------|
| **Single-byte** | Opcode directly follows prefixes | `mov`, `push`, `pop` |
| **Two-byte (0F)** | Starts with `0x0F` | `movss`, `movaps`, conditional jumps |
| **Three-byte (0F38)** | Starts with `0x0F 0x38` | Various SSE/AVX extensions |
| **Three-byte (0F3A)** | Starts with `0x0F 0x3A` | Immediate-form SSE/AVX |
| **VEX (2-byte)** | Starts with `0xC5` | AVX instructions |
| **VEX (3-byte)** | Starts with `0xC4` | AVX instructions |
| **EVEX (4-byte)** | Starts with `0x62` | AVX-512 instructions |

**Sources**: [src/e9patch/e9x86_64.cpp:103-204]()

---

## PC-Relative Instruction Handling

### Identifying PC-Relative Operands

The `getInstrPCRelativeIndex()` function determines if an instruction contains a PC-relative operand and returns its byte offset within the instruction:

```mermaid
graph TB
    Instr["Instruction Bytes"]
    
    DecodeStep["Decode prefix/opcode"]
    
    CheckOpcode["Check opcode<br/>pattern"]
    
    subgraph "PC-Relative Patterns"
        RIPRel["RIP-relative<br/>ModRM: mod=00, rm=101"]
        RelJmp["Relative jump/call<br/>0xE8, 0xE9, 0xEB, etc."]
        CondJmp["Conditional jump<br/>0x70-0x7F, 0x0F 0x80-0x8F"]
        RelBranch["Relative branch<br/>0xE0-0xE3 (loop, etc.)"]
    end
    
    ReturnIdx["Return byte index<br/>or 0 if none"]
    
    Instr --> DecodeStep
    DecodeStep --> CheckOpcode
    
    CheckOpcode --> RIPRel
    CheckOpcode --> RelJmp
    CheckOpcode --> CondJmp
    CheckOpcode --> RelBranch
    
    RIPRel --> ReturnIdx
    RelJmp --> ReturnIdx
    CondJmp --> ReturnIdx
    RelBranch --> ReturnIdx
```

**Diagram: PC-Relative Operand Detection**

The function returns:
- `0`: Instruction has no PC-relative operand
- `> 0`: Byte index where the PC-relative immediate begins

This information is stored in the `Instr` structure as `pcrel32_idx` or `pcrel8_idx` for use during relocation.

**Sources**: [src/e9patch/e9x86_64.cpp:1078-1206](), [src/e9patch/e9patch.h:258-266]()

### Adjusting PC-Relative Offsets

When relocating an instruction with a PC-relative operand:

1. **Calculate original target**:
   ```
   target = original_addr + instr_size + old_offset
   ```

2. **Calculate new offset**:
   ```
   new_offset = target - (new_addr + instr_size)
   ```

3. **Check if offset fits**:
   - For 8-bit offsets: `-128 ≤ new_offset ≤ 127`
   - For 32-bit offsets: `-2³¹ ≤ new_offset ≤ 2³¹-1`

4. **Expand if necessary**:
   - Short jumps (rel8) that don't fit are expanded to near jumps (rel32)
   - If expansion fails, relocation fails (returns -1)

**Sources**: [src/e9patch/e9x86_64.cpp:384-1074]()

---

## Call Instruction Relocation

### The Return Address Problem

Call instructions present a special challenge in position-independent code (PIC):

```mermaid
graph TB
    subgraph "Original Execution"
        OrigCall["call 0x1000<br/>@ address 0x500"]
        OrigPush["Pushes 0x505<br/>(return address)"]
        OrigTarget["Target @ 0x1000"]
        
        OrigCall --> OrigPush
        OrigPush --> OrigTarget
    end
    
    subgraph "Naive Relocation (Incorrect)"
        NaiveCall["call 0x1000<br/>@ address 0x8000"]
        NaivePush["Pushes 0x8005<br/>(WRONG!)"]
        NaiveTarget["Target @ 0x1000"]
        NaiveRet["Returns to 0x8005<br/>Not 0x505!"]
        
        NaiveCall --> NaivePush
        NaivePush --> NaiveTarget
        NaiveTarget --> NaiveRet
    end
    
    subgraph "Correct Relocation"
        CorrectPush["Push correct<br/>return address 0x505"]
        CorrectJmp["jmp 0x1000<br/>@ address 0x8000"]
        CorrectTarget["Target @ 0x1000"]
        CorrectRet["Returns to 0x505<br/>(Correct!)"]
        
        CorrectPush --> CorrectJmp
        CorrectJmp --> CorrectTarget
        CorrectTarget --> CorrectRet
    end
```

**Diagram: Call Instruction Return Address Problem**

The solution transforms `call` instructions into:
1. Push the correct return address (original address + instruction size)
2. Convert `call` to `jmp`

**Sources**: [src/e9patch/e9x86_64.cpp:208-278](), [src/e9patch/e9x86_64.cpp:320-342]()

### Return Address Calculation Strategies

The `pushReturnAddress()` function implements different strategies based on context:

| Strategy | When Used | Code Sequence | Characteristics |
|----------|-----------|---------------|-----------------|
| **Direct Push** | Non-PIC, target fits in 32 bits | `push $target32` | Fast, simple (5 bytes) |
| **LEA + XCHG** | PIC, default | `push %rax`<br/>`lea diff(%rip),%rax`<br/>`xchg %rax,(%rsp)` | Slow but transparent (15 bytes) |
| **LEA + Scratch Stack** | PIC, `-Oscratch-stack` | `mov %rax,-0x4000(%rsp)`<br/>`lea diff(%rip),%rax`<br/>`push %rax`<br/>`mov -0x3ff8(%rsp),%rax` | Faster but uses red zone (23 bytes) |

The `XCHG` instruction has an implicit `LOCK` prefix and is very slow, but the scratch stack approach trades transparency for speed.

**Option Control**: The behavior is controlled by `option_Ocall` (disable correction entirely) and `option_Oscratch_stack` (enable fast mode).

**Sources**: [src/e9patch/e9x86_64.cpp:208-278]()

---

## The Relocation Algorithm

### Main Relocation Function

The `relocateInstr()` function signature:

```c++
int relocateInstr(intptr_t addr, int32_t offset32, 
                  const uint8_t *bytes, unsigned size, 
                  bool pic, Buffer *buf, bool relax)
```

**Parameters**:
- `addr`: Original instruction address
- `offset32`: Offset to new address (`new_addr = addr + offset32`)
- `bytes`: Original instruction bytes
- `size`: Instruction size
- `pic`: True if position-independent code
- `buf`: Output buffer (null for size calculation only)
- `relax`: True to allow partial relocation for size estimation

**Returns**: Number of bytes in relocated instruction, or -1 if relocation failed

**Sources**: [src/e9patch/e9x86_64.cpp:284-288]()

### Relocation Flow

```mermaid
graph TB
    Start["relocateInstr()"]
    
    DecodeCheck["Decode prefix/opcode"]
    
    CheckCFT{"Control-flow<br/>transfer?"}
    
    subgraph "CFT Handling"
        HandleCall["Handle CALL<br/>Push return + convert to JMP"]
        HandleJmp["Handle JMP<br/>Adjust target offset"]
        HandleJcc["Handle Jcc<br/>Adjust condition jump"]
        HandleRet["Handle RET<br/>No modification"]
    end
    
    CheckPCRel{"Has PC-relative<br/>operand?"}
    
    subgraph "PC-Relative Handling"
        CalcTarget["Calculate original target"]
        CalcNewOff["Calculate new offset"]
        CheckFit{"Offset fits<br/>in encoding?"}
        Expand["Expand encoding<br/>(e.g., rel8 -> rel32)"]
        Adjust["Adjust offset in place"]
    end
    
    CopyDirectly["Copy instruction<br/>without modification"]
    
    Output["Return relocated size"]
    Fail["Return -1 (failed)"]
    
    Start --> DecodeCheck
    DecodeCheck --> CheckCFT
    
    CheckCFT -->|"Yes"| HandleCall
    CheckCFT -->|"Yes"| HandleJmp
    CheckCFT -->|"Yes"| HandleJcc
    CheckCFT -->|"Yes"| HandleRet
    CheckCFT -->|"No"| CheckPCRel
    
    HandleCall --> Output
    HandleJmp --> Output
    HandleJcc --> Output
    HandleRet --> Output
    
    CheckPCRel -->|"Yes"| CalcTarget
    CheckPCRel -->|"No"| CopyDirectly
    
    CalcTarget --> CalcNewOff
    CalcNewOff --> CheckFit
    CheckFit -->|"Yes"| Adjust
    CheckFit -->|"No"| Expand
    
    Adjust --> Output
    Expand -->|"Success"| Output
    Expand -->|"Failure"| Fail
    
    CopyDirectly --> Output
```

**Diagram: Instruction Relocation Algorithm Flow**

**Sources**: [src/e9patch/e9x86_64.cpp:284-1074]()

### Special Case: ModRM Displacement Adjustment

For instructions with ModRM bytes that contain PC-relative addressing:

1. **Identify RIP-relative addressing**: ModRM with `mod=00` and `rm=101`
2. **Extract displacement**: 32-bit displacement follows ModRM (and SIB if present)
3. **Adjust displacement**: Same calculation as other PC-relative operands
4. **Handle complex addressing**: Account for SIB byte, scale factors

**Sources**: [src/e9patch/e9x86_64.cpp:621-808]()

---

## Integration with Trampolines

### Usage in Trampoline Building

The trampoline system uses instruction relocation through the `relocateInstr()` wrapper:

```c++
static int relocateInstr(const Instr *I, intptr_t addr, 
                         Buffer *buf = nullptr)
{
    bool relax   = (addr == INTPTR_MIN);
    off_t offset = (relax? 0: addr - I->addr);
    return relocateInstr(I->addr, offset, I->ORIG, I->size, 
                        I->pic, buf, relax);
}
```

**Two-Phase Execution**:
1. **Size calculation** (`addr = INTPTR_MIN`, `buf = nullptr`): Determine relocated size
2. **Byte generation** (`addr = actual`, `buf != nullptr`): Generate actual bytes

**Sources**: [src/e9patch/e9trampoline.cpp:154-161]()

### Relocation in Different Contexts

| Context | Purpose | Called From | Buffer |
|---------|---------|-------------|--------|
| **Size calculation** | Determine trampoline size | `getTrampolineSize()` | `nullptr` |
| **Prologue building** | Relocate preceding instructions | `buildPrologue()` | Provided |
| **Epilogue building** | Relocate succeeding instructions | `buildBreak()` | Provided |
| **Batch processing** | Relocate multiple instructions | `buildTrampoline()` for `ENTRY_BATCH` | Provided |
| **Evictee relocation** | Relocate evicted instructions | Tactic T2/T3 | Provided |

**Sources**: [src/e9patch/e9trampoline.cpp:266-276](), [src/e9patch/e9trampoline.cpp:314-334]()

---

## Limitations and Edge Cases

### Unsupported Instructions

Relocation may fail for:

1. **Large RIP-relative offsets**: If the new offset doesn't fit in 32 bits
2. **Complex memory operands**: Some addressing modes with displacement that can't be adjusted
3. **Instruction expansion failures**: When a short jump needs expansion but the new encoding doesn't fit

### The `relax` Parameter

When `relax = true`:
- Failures are tolerated for size estimation
- Returns approximate size even if precise relocation would fail
- Used during prologue/epilogue optimization to avoid over-constraining

**Sources**: [src/e9patch/e9x86_64.cpp:286-302]()

### Non-Relocatable Instructions

The following are generally safe to relocate without modification:
- Pure register operations (no memory, no branches)
- Instructions with absolute addressing (rare in x86-64)
- Stack operations (push/pop) that don't reference RIP

These require relocation:
- RIP-relative memory access
- All control-flow transfers (call, jmp, jcc, loop)
- Position-dependent instructions in PIC code

**Sources**: [src/e9patch/e9x86_64.cpp:297-302]()

---

## Performance Considerations

### DIY Decoder vs. Full Disassembler

The custom decoder approach provides:

| Aspect | DIY Decoder | Full Disassembler |
|--------|-------------|-------------------|
| **Code size** | ~1000 lines | 10,000+ lines |
| **Dependencies** | None | External library |
| **Decoding depth** | Prefix + opcode + ModRM | Complete instruction semantics |
| **Speed** | Very fast | Slower |
| **Maintenance** | Minimal | Follows CPU evolution |

E9Patch only needs to:
1. Identify PC-relative operands
2. Determine instruction boundaries
3. Classify control-flow transfers

Full instruction semantics are unnecessary, making the DIY approach optimal.

**Sources**: [src/e9patch/e9x86_64.cpp:28-33]()

### Optimization: Relax Mode

The `relax` parameter enables speculative size calculation:

```mermaid
graph LR
    Normal["Normal Mode<br/>(relax=false)"]
    Fail["Relocation Fails<br/>Return -1"]
    
    Relax["Relax Mode<br/>(relax=true)"]
    Approx["Return Approximate Size"]
    
    Normal -->|"Can't relocate"| Fail
    Relax -->|"Can't relocate"| Approx
    
    UseCase["Use Case:<br/>Epilogue size estimation"]
    
    UseCase --> Relax
```

**Diagram: Relax Mode Usage**

This prevents over-constraining the allocator during epilogue optimization when precise relocation might fail but approximate sizing is sufficient.

**Sources**: [src/e9patch/e9x86_64.cpp:286-287](), [src/e9patch/e9trampoline.cpp:157-160]()

---

## API Reference

### Core Functions

#### `relocateInstr()`

```c++
int relocateInstr(intptr_t addr, int32_t offset32, 
                  const uint8_t *bytes, unsigned size, 
                  bool pic, Buffer *buf = nullptr, 
                  bool relax = false)
```

Relocates an instruction to a new address, adjusting PC-relative operands and control-flow transfers.

**Returns**: Relocated instruction size in bytes, or -1 on failure

**Sources**: [src/e9patch/e9x86_64.cpp:284-1074]()

#### `getInstrPCRelativeIndex()`

```c++
unsigned getInstrPCRelativeIndex(const uint8_t *bytes, 
                                  unsigned size)
```

Determines if an instruction contains a PC-relative operand.

**Returns**: Byte index of PC-relative immediate, or 0 if none

**Sources**: [src/e9patch/e9x86_64.cpp:1078-1206]()

#### `isCFT()`

```c++
bool isCFT(const uint8_t *bytes, unsigned size, int flags)
```

Checks if an instruction is a control-flow transfer.

**Flags**:
- `CFT_CALL`: Match call instructions
- `CFT_RET`: Match return instructions
- `CFT_JMP`: Match unconditional jumps
- `CFT_JCC`: Match conditional jumps
- `CFT_ANY`: Match any CFT

**Sources**: [src/e9patch/e9x86_64.h:29-35]()

#### `getCFTTarget()`

```c++
intptr_t getCFTTarget(intptr_t addr, const uint8_t *bytes, 
                      unsigned size, int flags)
```

Extracts the target address of a control-flow transfer instruction.

**Returns**: Target address, or `INTPTR_MIN` if not a matching CFT or indirect

**Sources**: [src/e9patch/e9x86_64.h:36-37]()

### Internal Helper Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `decodePrefix()` | Extract instruction prefixes | [e9x86_64.cpp:61-98]() |
| `decodeOpcode()` | Decode opcode and encoding type | [e9x86_64.cpp:103-204]() |
| `pushReturnAddress()` | Generate return address push sequence | [e9x86_64.cpp:208-278]() |
| `getModRMSize()` | Calculate ModRM+SIB+displacement size | [e9x86_64.cpp:1210-1320]() |

**Sources**: [src/e9patch/e9x86_64.cpp:1-1320]()

---

# Page: Memory Allocation

# Memory Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9patch/e9alloc.cpp](src/e9patch/e9alloc.cpp)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9patch/e9trampoline.h](src/e9patch/e9trampoline.h)
- [src/e9patch/e9x86_64.cpp](src/e9patch/e9x86_64.cpp)
- [src/e9patch/e9x86_64.h](src/e9patch/e9x86_64.h)
- [test/stresstest/stresstest.sh](test/stresstest/stresstest.sh)

</details>



## Purpose and Scope

This document describes the virtual address space allocation system used by the E9Patch backend to manage trampoline placement. The allocator uses an interval tree data structure to efficiently track occupied and free regions of the virtual address space, enabling fast allocation with complex bounds constraints. For information about how trampolines are constructed and managed, see [Trampoline System](#4.2). For details on how patching tactics use the allocator, see [Patching Tactics](#4.5).

---

## Virtual Address Space Management

E9Patch must allocate virtual address space for trampolines while satisfying multiple constraints:

1. **Reachability constraints**: Trampolines must be within ±2GB of the patched instruction (for 32-bit relative jumps)
2. **Non-overlapping**: Allocations cannot overlap with existing code or data
3. **Page alignment**: Allocations respect page boundaries when required
4. **Performance**: Fast allocation even with thousands of trampolines

The allocator maintains a global view of the virtual address space and provides efficient search for suitable allocation regions.

**Key Statistics Tracked:**
- `stat_num_virtual_mappings` - Total virtual memory regions allocated
- `stat_num_physical_mappings` - Physical pages after optimization
- `stat_num_virtual_bytes` - Total virtual bytes allocated
- `stat_num_physical_bytes` - Physical bytes after deduplication

Sources: [src/e9patch/e9patch.h:318-394](), [src/e9patch/e9alloc.cpp:1-998]()

---

## Core Data Structures

### Alloc Structure

The `Alloc` structure represents a single allocated region in virtual address space:

| Field | Type | Description |
|-------|------|-------------|
| `lb` | `intptr_t` | Lower bound (start address) |
| `ub` | `intptr_t` | Upper bound (end address) |
| `I` | `const Instr *` | Instruction being patched |
| `T` | `const Trampoline *` | Trampoline template (or `bytes` if flattened) |
| `bytes` | `uint8_t *` | Flattened trampoline bytes (union with `T`) |
| `entry` | `unsigned` | Entry point offset within trampoline |

An allocation spans the address range `[lb, ub)` and is associated with a specific instruction and its trampoline.

Sources: [src/e9patch/e9patch.h:320-331]()

### Node Structure

Internal interval tree nodes combine red-black tree properties with interval tracking:

| Field | Type | Description |
|-------|------|-------------|
| `alloc` | `Alloc` | The allocation data |
| `entry.parent` | `Node *` | Red-black tree parent |
| `entry.left` | `Node *` | Red-black tree left child |
| `entry.right` | `Node *` | Red-black tree right child |
| `gap` | `uint64_t` | Largest free gap in subtree |
| `color` | `uint64_t` | Red-black tree color (0=black, 1=red) |
| `lb` | `intptr_t` | Minimum address in subtree |
| `ub` | `intptr_t` | Maximum address in subtree |

The `gap` field enables efficient allocation by tracking the largest free space in each subtree without traversing all nodes.

Sources: [src/e9patch/e9alloc.cpp:37-50]()

### Allocator Structure

The `Allocator` is the main interface for virtual address space management:

```cpp
struct Allocator
{
    Tree tree;                      // Interval tree root
    
    struct iterator { ... };        // Forward iterator
    
    iterator begin() const;
    static iterator end();
    iterator find(intptr_t addr) const;
};
```

The allocator provides STL-style iteration over all allocations in address order.

Sources: [src/e9patch/e9patch.h:345-394]()

---

## Interval Tree Architecture

```mermaid
graph TB
    subgraph "Allocator"
        A["Allocator<br/>{tree: Tree}"]
    end
    
    subgraph "Tree Structure"
        T["Tree<br/>{root: Node*}"]
        R["Root Node<br/>{lb: min, ub: max, gap: largest}"]
    end
    
    subgraph "Node Properties"
        N1["Left Child<br/>{alloc: [0x1000-0x2000]<br/>gap: 0x5000<br/>color: RED}"]
        N2["Right Child<br/>{alloc: [0x8000-0x9000]<br/>gap: 0x3000<br/>color: BLACK}"]
    end
    
    subgraph "Allocation Data"
        AL1["Alloc<br/>{lb: 0x1000<br/>ub: 0x2000<br/>I: Instr*<br/>T: Trampoline*}"]
        AL2["Alloc<br/>{lb: 0x8000<br/>ub: 0x9000<br/>I: Instr*<br/>T: Trampoline*}"]
    end
    
    A --> T
    T --> R
    R --> N1
    R --> N2
    N1 --> AL1
    N2 --> AL2
    
    style A fill:#f9f9f9
    style T fill:#f9f9f9
    style R fill:#e8e8e8
```

**Interval Tree Properties:**

1. **Red-Black Tree Balance**: Ensures O(log n) operations for insert/delete/search
2. **Interval Tracking**: Each node maintains `[lb, ub)` bounds for its subtree
3. **Gap Computation**: Each node tracks the largest free gap in its subtree
4. **Sorted Order**: Nodes are ordered by allocation start address (`lb`)

The tree maintains these invariants after every modification through the `fix()` function.

Sources: [src/e9patch/e9alloc.cpp:36-82]()

---

## Allocation Algorithm

### Allocation with Bounds

```mermaid
flowchart TD
    Start["allocate(B, lb, ub, T, I, single_page)"]
    CalcSize["size = getTrampolineSize(B, T, I)"]
    CalcPrologue["prologue_size = getTrampolinePrologueSize(B, I)"]
    AdjustBounds["Adjust lb/ub for prologue and size"]
    
    SearchGap["search(tree, lb, ub, size, single_page)"]
    FoundGap{"Gap found?"}
    
    CreateAlloc["Create Alloc{lb, ub, I, T, entry}"]
    InsertTree["insert(tree, alloc)"]
    UpdateEntry["Update Es entry point map"]
    UpdateStats["Update stat_num_virtual_bytes"]
    
    ReturnAlloc["return Alloc*"]
    ReturnNull["return nullptr"]
    
    Start --> CalcSize
    CalcSize --> CalcPrologue
    CalcPrologue --> AdjustBounds
    AdjustBounds --> SearchGap
    SearchGap --> FoundGap
    FoundGap -->|Yes| CreateAlloc
    FoundGap -->|No| ReturnNull
    CreateAlloc --> InsertTree
    InsertTree --> UpdateEntry
    UpdateEntry --> UpdateStats
    UpdateStats --> ReturnAlloc
    
    style Start fill:#e8e8e8
    style ReturnAlloc fill:#d4edda
    style ReturnNull fill:#f8d7da
```

The `allocate()` function performs the following steps:

1. **Size Calculation**: Compute trampoline size including prologue
2. **Bounds Adjustment**: Account for addressing constraints and prologue placement
3. **Gap Search**: Find suitable free gap using interval tree
4. **Allocation Creation**: Build `Alloc` structure with computed bounds
5. **Tree Insertion**: Insert allocation into interval tree
6. **Bookkeeping**: Update entry point map and statistics

**Single-Page Constraint**: When `single_page=true`, the allocation must not cross page boundaries. This is controlled by `option_mem_multi_page`.

Sources: [src/e9patch/e9alloc.cpp:634-780]()

### Gap Search Algorithm

The `search()` function finds a free gap that satisfies all constraints:

```cpp
static const Alloc *search(Node *node, intptr_t lb, intptr_t ub,
    size_t size, bool single_page)
{
    if (node == nullptr)
        return nullptr;
    if (node->gap < size)
        return nullptr;  // Subtree has no gap large enough
    
    // Search left subtree
    if (node->entry.left != nullptr && node->entry.left->gap >= size)
    {
        const Alloc *result = search(node->entry.left, lb, ub, size, single_page);
        if (result != nullptr)
            return result;
    }
    
    // Check gap before this node
    intptr_t gap_lb = (node->entry.left != nullptr? 
        node->entry.left->ub : INTPTR_MIN);
    intptr_t gap_ub = node->alloc.lb;
    
    if (gap_ub - gap_lb >= size)
    {
        // Found suitable gap
        intptr_t alloc_lb = std::max(gap_lb, lb);
        intptr_t alloc_ub = alloc_lb + size;
        
        if (alloc_ub <= std::min(gap_ub, ub))
        {
            if (!single_page || onSamePage(alloc_lb, alloc_ub))
                return createAlloc(alloc_lb, alloc_ub);
        }
    }
    
    // Search right subtree
    if (node->entry.right != nullptr && node->entry.right->gap >= size)
        return search(node->entry.right, lb, ub, size, single_page);
    
    return nullptr;
}
```

**Key Optimizations:**
- **Gap pruning**: Skip subtrees where `gap < size`
- **Left-first search**: Prefers lower addresses for better locality
- **Bounds checking**: Ensures allocation within `[lb, ub)` constraint

Sources: [src/e9patch/e9alloc.cpp:523-632]()

---

## Bounds Constraints

### Constraint Types

Allocations must satisfy multiple constraints derived from instruction properties:

```mermaid
graph TD
    subgraph "Constraint Sources"
        I["Instruction I at address A"]
        T["Trampoline T"]
        Opts["Global Options"]
    end
    
    subgraph "Computed Bounds"
        C1["Reachability:<br/>A ± 2GB"]
        C2["PC-relative:<br/>target ± 2GB"]
        C3["Trampoline:<br/>getTrampolineBounds(T)"]
        C4["User limits:<br/>option_mem_lb/ub"]
        C5["Loader space:<br/>< option_loader_base"]
    end
    
    subgraph "Final Bounds"
        LB["lb = max(all lower bounds)"]
        UB["ub = min(all upper bounds)"]
    end
    
    I --> C1
    I --> C2
    T --> C3
    Opts --> C4
    Opts --> C5
    
    C1 --> LB
    C2 --> LB
    C3 --> LB
    C4 --> LB
    C5 --> UB
    
    C1 --> UB
    C2 --> UB
    C3 --> UB
    C4 --> UB
    C5 --> UB
    
    LB --> Search["search(tree, lb, ub, size)"]
    UB --> Search
    
    style I fill:#e8e8e8
    style Search fill:#d4edda
```

### Bounds Calculation Example

From [src/e9patch/e9tactics.cpp:182-269](), the `makeBounds()` function computes:

1. **Mask for overlapping instructions**: Ensure jump doesn't overwrite neighboring code
2. **Relative jump range**: Calculate feasible `rel32` values for jump instruction
3. **Return address reachability**: Trampoline must be within ±2GB of return point
4. **Trampoline internal bounds**: Some trampolines have label addressing constraints
5. **PC-relative operands**: If instruction has PC-relative addressing, constrain trampoline placement
6. **User-specified bounds**: Apply `option_mem_lb` and `option_mem_ub`
7. **Loader reservation**: Avoid loader's reserved address space

Sources: [src/e9patch/e9tactics.cpp:182-269]()

---

## Allocation Operations

### Reserve Operation

The `reserve()` function marks an address range as occupied without associating a trampoline:

```cpp
bool reserve(Binary *B, intptr_t lb, intptr_t ub)
{
    if (lb >= ub)
        return true;
    
    // Check for conflicts
    auto i = B->allocator.find(lb);
    if (i != B->allocator.end())
    {
        const Alloc *a = *i;
        if (a->lb < ub)
            return false;  // Conflict detected
    }
    
    // Create reservation allocation
    Alloc *alloc = new Alloc;
    alloc->lb = lb;
    alloc->ub = ub;
    alloc->I = nullptr;
    alloc->T = nullptr;
    alloc->entry = 0;
    
    insert(&B->allocator.tree, alloc);
    return true;
}
```

**Use Cases:**
- Reserve space for loader initialization code
- Protect original binary sections from overwriting
- Reserve space for user-specified trampolines

Sources: [src/e9patch/e9alloc.cpp:782-864]()

### Deallocate Operation

The `deallocate()` function removes an allocation and updates the interval tree:

```cpp
void deallocate(Binary *B, const Alloc *alloc)
{
    if (alloc == nullptr)
        return;
    
    Node *node = find(&B->allocator.tree, alloc);
    if (node == nullptr)
        return;
    
    remove(&B->allocator.tree, node);
    stat_num_virtual_bytes -= (alloc->ub - alloc->lb);
    delete node;
}
```

Deallocation is primarily used during tactic backtracking when a patching strategy fails and must be undone.

Sources: [src/e9patch/e9alloc.cpp:866-886]()

---

## Integration with Patching System

### Allocation in Tactics

```mermaid
sequenceDiagram
    participant Tactic as "Tactic (e.g., B1, T2)"
    participant Bounds as "makeBounds()"
    participant Alloc as "allocate()"
    participant Tree as "Interval Tree"
    participant Patch as "Patch Structure"
    
    Tactic->>Bounds: Calculate constraints
    Bounds-->>Tactic: {lb, ub}
    Tactic->>Alloc: allocate(B, lb, ub, T, I)
    Alloc->>Tree: search(lb, ub, size)
    Tree-->>Alloc: Found gap at addr
    Alloc->>Tree: insert(alloc)
    Tree-->>Alloc: Success
    Alloc-->>Tactic: Return Alloc*
    Tactic->>Patch: Create Patch with Alloc*
    Note over Tactic,Patch: If tactic fails, Patch is undone<br/>and allocation is deallocated
```

Each patching tactic allocates virtual address space through specific functions:

| Tactic | Allocation Function | Constraints |
|--------|-------------------|-------------|
| **B0** (Trap) | `allocateTrap()` | Relaxed bounds (any reachable location) |
| **B1** (Jump) | `allocateJump()` | Standard 32-bit relative jump bounds |
| **B2** (Punned) | `allocatePunnedJump()` | Constrained by byte overlap pattern |
| **T1** (Prefixed) | `allocatePunnedJump()` | Tighter constraints due to prefix bytes |
| **T2** (Successor evict) | Multiple calls | Both original and evictee allocations |
| **T3** (Neighbor evict) | `allocatePunnedJump()` | Depends on short jump reachability |

Sources: [src/e9patch/e9tactics.cpp:273-302](), [src/e9patch/e9tactics.cpp:436-517]()

### Allocation and Entry Points

After allocation, the trampoline entry point is registered in the `EntrySet`:

```cpp
struct EntryPoint
{
    const Instr *I;        // Patched instruction
    intptr_t entry;        // Trampoline entry address
    bool target8;          // Is 8-bit relative jump target?
    bool target32;         // Is 32-bit relative jump target?
};
```

The entry point map (`Binary::Es`) maps instruction addresses to trampoline entry points, enabling the peephole optimizer to redirect jumps to trampolines instead of bouncing back to the main program.

Sources: [src/e9patch/e9patch.h:470-477](), [src/e9patch/e9tactics.cpp:146-156]()

---

## Address Space Layout

```mermaid
graph TB
    subgraph "Virtual Address Space Layout"
        direction TB
        
        Low["Low Memory<br/>option_mem_lb<br/>(default: -2^61)"]
        
        subgraph "Allocated Regions"
            A1["Allocation 1<br/>[0x1000-0x2000]<br/>Trampoline for 0x1234"]
            Gap1["Free Gap<br/>[0x2000-0x7000]<br/>gap=0x5000"]
            A2["Allocation 2<br/>[0x7000-0x8000]<br/>Reserved space"]
            Gap2["Free Gap<br/>[0x8000-0x10000]<br/>gap=0x8000"]
            A3["Allocation 3<br/>[0x10000-0x11000]<br/>Trampoline for 0x5678"]
        end
        
        Loader["Loader Base<br/>option_loader_base<br/>(default: 0x20e9e9000)"]
        
        High["High Memory<br/>option_mem_ub<br/>(default: +2^61)"]
    end
    
    Low --> A1
    A1 --> Gap1
    Gap1 --> A2
    A2 --> Gap2
    Gap2 --> A3
    A3 --> Loader
    Loader --> High
    
    style Low fill:#f0f0f0
    style High fill:#f0f0f0
    style Loader fill:#ffe6e6
    style Gap1 fill:#e6ffe6
    style Gap2 fill:#e6ffe6
```

**Memory Layout Notes:**

1. **User-specified bounds**: `option_mem_lb` and `option_mem_ub` define the searchable region
2. **Loader reservation**: Space at `option_loader_base` is reserved for the runtime loader
3. **Gap tracking**: The interval tree efficiently maintains free gaps between allocations
4. **Page alignment**: `option_mem_multi_page` controls whether allocations can span pages

Sources: [src/e9patch/e9patch.h:624-630](), [src/e9patch/e9patch.cpp:61-69]()

---

## Performance Characteristics

### Complexity Analysis

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| `allocate()` | O(log n) | Red-black tree search + trampoline size calculation |
| `reserve()` | O(log n) | Tree insertion with rebalancing |
| `deallocate()` | O(log n) | Tree removal with rebalancing |
| `find()` | O(log n) | Binary search by address |
| Iterator traversal | O(n) | In-order traversal of tree |

**Memory Usage:**
- Node overhead: 72 bytes per allocation (on 64-bit systems)
- Tree structure: Balanced with maximum depth of O(log n)
- No additional indexing structures required

### Optimization Strategies

1. **Gap caching**: Each node caches the largest gap in its subtree, avoiding deep traversals
2. **Early pruning**: Search skips subtrees where `gap < size`
3. **Left-biased search**: Prefers lower addresses for better memory locality
4. **Lazy updates**: Tree properties updated only on modification paths

Sources: [src/e9patch/e9alloc.cpp:67-82](), [src/e9patch/e9alloc.cpp:523-632]()

---

## Configuration Options

The memory allocator behavior is controlled by several global options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `option_mem_lb` | `intptr_t` | `RELATIVE_ADDRESS_MIN` | Minimum allocation address |
| `option_mem_ub` | `intptr_t` | `RELATIVE_ADDRESS_MAX` | Maximum allocation address |
| `option_mem_multi_page` | `bool` | `true` | Allow allocations across page boundaries |
| `option_mem_granularity` | `size_t` | `128` | Granularity for physical page grouping |
| `option_mem_mapping_size` | `size_t` | `PAGE_SIZE` | Size of virtual memory mappings |

These options are configurable via command-line arguments to `e9patch`.

Sources: [src/e9patch/e9patch.h:624-630](), [src/e9patch/e9patch.cpp:64-69]()

---

# Page: Patching Tactics

# Patching Tactics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)

</details>



This page documents the patching tactics used by E9Patch for binary rewriting. Patching tactics are the various strategies used to redirect execution flow from original instructions to trampolines containing instrumentation code. Each tactic represents a different approach to modifying instructions, with different tradeoffs in terms of applicability, overhead, and reliability.

## Overview

E9Patch uses a series of patching tactics labeled B0, B1, B2, T0, T1, T2, and T3. These tactics are tried in sequence until one succeeds for a given instruction. Tactics differ in how they modify instructions, how they handle space constraints, and what assumptions they make about the binary.

```mermaid
flowchart TD
    I["Original Instruction"] --> B0{"Try B0\n(Illegal Instr.)"}
    B0 -->|yes| B0Success["Replace with illegal instruction"]
    B0 -->|no| B1{"Try B1\n(Direct Jump)"}
    B1 -->|yes| B1Success["Replace with jump to trampoline"]
    B1 -->|no| B2{"Try B2\n(Punned Jump)"}
    B2 -->|yes| B2Success["Replace with short jump"]
    B2 -->|no| T0{"Try T0\n(Grouping)"}
    T0 -->|yes| T0Success["Use instruction grouping"]
    T0 -->|no| T1{"Try T1\n(Prefixed Jump)"}
    T1 -->|yes| T1Success["Use prefixed jump to trampoline"]
    T1 -->|no| T2{"Try T2\n(Successor Evict)"}
    T2 -->|yes| T2Success["Evict successor instruction"]
    T2 -->|no| T3{"Try T3\n(Neighbor Evict)"}
    T3 -->|yes| T3Success["Evict nearby instruction"]
    T3 -->|no| Failed["Patching failed"]
```

*Diagram: Patching Tactics Selection Flow*

Sources: [src/e9patch/e9tactics.cpp:51-61](), [src/e9patch/e9patch.cpp:43-50]()

## Basic Patching Strategy

At a high level, E9Patch applies patches by:

1. Replacing original instructions with jumps to trampolines
2. Executing instrumentation code in the trampoline
3. Executing the original instruction (relocated to the trampoline)
4. Jumping back to the next instruction in the original code

Different tactics implement this strategy in different ways, especially when there's not enough space for a standard jump instruction.

## Patching Tactic Categories

The patching tactics fall into two main categories:

1. **B-tactics** (Basic): Fundamental strategies for instruction patching
   - B0: Replace instruction with an illegal instruction (trap handler)
   - B1: Replace instruction with a direct jump to trampoline
   - B2: Replace instruction with a short jump to successor

2. **T-tactics** (Transformation): Advanced strategies when basic tactics cannot be applied
   - T0: Group multiple instructions together
   - T1: Use instruction prefixes with punned jump
   - T2: Evict successor instruction to make room
   - T3: Evict nearby instruction to make room

```mermaid
classDiagram
    class "Patching Tactics" {
        +B-tactics
        +T-tactics
    }
    
    class "B-tactics" {
        +B0: Illegal instruction
        +B1: Direct jump
        +B2: Punned short jump
    }
    
    class "T-tactics" {
        +T0: Instruction grouping
        +T1: Prefixed punned jump
        +T2: Successor eviction
        +T3: Neighbor eviction
    }
    
    "Patching Tactics" --> "B-tactics"
    "Patching Tactics" --> "T-tactics"
```

*Diagram: Patching Tactics Categorization*

Sources: [src/e9patch/e9tactics.cpp:51-61](), [src/e9patch/e9patch.cpp:43-50]()

## Detailed Tactic Descriptions

### B0: Illegal Instruction Tactic

This tactic replaces the instruction with an illegal instruction (`0x27`) that triggers a SIGILL signal when executed. It's typically used as a last resort when other tactics fail and the user has explicitly enabled it via the `--tactic-B0` option. 

```mermaid
flowchart LR
    subgraph "Original Code"
        Original["Instruction"]
    end
    
    subgraph "Patched Code"
        Illegal["0x27 (Illegal Instruction)"]
    end
    
    subgraph "Trampoline"
        TrampolineEntry["Entry Point"]
        OriginalInstr["Original Instruction (Relocated)"]
        InstrCode["Instrumentation Code"]
        JumpBack["Jump to Next Instruction"]
    end
    
    Original --> Illegal
    Illegal -->|"SIGILL Handler"| TrampolineEntry
    TrampolineEntry --> InstrCode --> OriginalInstr --> JumpBack
```

*Diagram: B0 Tactic Memory Layout*

**When to use**: Only when other tactics fail and 100% instruction coverage is absolutely required. Using B0 significantly impacts performance due to signal handling overhead.

**Implementation**: 
- Replaces the first byte of the instruction with an illegal opcode
- Marks remaining bytes as free
- Executes through signal handler interception

**Limitations**:
- Very slow due to signal handling overhead
- Disabled by default (enable with `--tactic-B0`)

Sources: [src/e9patch/e9tactics.cpp:389-404](), [src/e9patch/e9patch.cpp:43]()

### B1: Direct Jump Tactic

The B1 tactic is the simplest and preferred method. It replaces the original instruction with a direct `jmp` instruction to a trampoline. This tactic requires that the original instruction is at least 5 bytes long (the size of a `jmp` instruction), or that there is enough unallocated space after the instruction.

```mermaid
flowchart LR
    subgraph "Original Code"
        Original["Instruction (≥5 bytes)"]
        NextInstr["Next Instruction"]
    end
    
    subgraph "Patched Code"
        Jump["jmp <trampoline>"]
        NextInstr2["Next Instruction"]
    end
    
    subgraph "Trampoline"
        TrampolineEntry["Entry Point"]
        OriginalInstr["Original Instruction (Relocated)"]
        InstrCode["Instrumentation Code"]
        JumpBack["Jump to Next Instruction"]
    end
    
    Original --> Jump
    Jump --> TrampolineEntry
    JumpBack --> NextInstr2
    TrampolineEntry --> InstrCode --> OriginalInstr --> JumpBack
```

*Diagram: B1 Tactic Memory Layout*

**When to use**: When the instruction is at least 5 bytes long or when there's enough free space after it.

**Implementation**:
- Replaces the instruction with a 5-byte `jmp` instruction pointing to the trampoline
- The offset is a 32-bit value, giving a wide range for trampoline placement
- Marks any remaining bytes as free

**Advantages**:
- Simple and efficient
- Works with any instruction that can be relocated
- Default approach when space permits

Sources: [src/e9patch/e9tactics.cpp:405-425](), [src/e9patch/e9patch.cpp:44]()

### B2: Punned Jump Tactic

The B2 tactic uses a "punned" short jump. "Punning" means repurposing part of the original instruction. It is used when the instruction is at least 2 bytes long (the size of a short jump) and the following instruction is also going to be patched.

```mermaid
flowchart LR
    subgraph "Original Code"
        Original["Instruction (≥2 bytes)"]
        Successor["Successor (to be patched)"]
    end
    
    subgraph "Patched Code"
        ShortJump["jmp short <successor>"]
        SuccessorJump["jmp <trampoline>"]
    end
    
    subgraph "Trampoline"
        TrampolineEntry["Entry Point"]
        OriginalInstr["Original Instruction (Relocated)"]
        InstrCode["Instrumentation Code"]
        JumpBack["Jump to Next Instruction"]
    end
    
    Original --> ShortJump
    Successor --> SuccessorJump
    ShortJump --> SuccessorJump
    SuccessorJump --> TrampolineEntry
    TrampolineEntry --> InstrCode --> OriginalInstr --> JumpBack
```

*Diagram: B2 Tactic Memory Layout*

**When to use**: When the instruction is at least 2 bytes long but less than 5 bytes, and the successor instruction will also be patched.

**Implementation**:
- Replaces the instruction with a 2-byte short jump to the successor instruction
- The successor instruction is replaced with a jump to a trampoline
- This creates a "chain" of jumps

**Advantages**:
- Can patch instructions smaller than 5 bytes
- Useful when many consecutive instructions are patched

**Limitations**:
- Requires the successor instruction to be patched
- Has additional jump overhead

Sources: [src/e9patch/e9tactics.cpp:426-455](), [src/e9patch/e9patch.cpp:45]()

### T0: Instruction Grouping Tactic

The T0 tactic groups multiple instructions that need to be patched together into a single trampoline. This reduces overhead by avoiding multiple jumps back and forth between the original code and trampolines.

```mermaid
flowchart LR
    subgraph "Original Code"
        I1["Instruction 1 (to patch)"]
        I2["Instruction 2 (to patch)"]
        I3["Instruction 3 (to patch)"]
        I4["Next Instruction"]
    end
    
    subgraph "Patched Code"
        Jump["jmp <trampoline>"]
        Skip1["NOP (or free space)"]
        Skip2["NOP (or free space)"]
        I4_2["Next Instruction"]
    end
    
    subgraph "Trampoline"
        Entry["Entry Point"]
        Code1["Instrumentation for I1"]
        I1_["Relocated I1"]
        Code2["Instrumentation for I2"]
        I2_["Relocated I2"]
        Code3["Instrumentation for I3"]
        I3_["Relocated I3"]
        JumpBack["Jump to I4"]
    end
    
    I1 --> Jump
    I2 --> Skip1
    I3 --> Skip2
    Jump --> Entry
    Entry --> Code1 --> I1_ --> Code2 --> I2_ --> Code3 --> I3_ --> JumpBack
    JumpBack --> I4_2
```

*Diagram: T0 Tactic Memory Layout*

**When to use**: When multiple consecutive instructions need to be patched and control-flow recovery is enabled.

**Implementation**:
- Identifies groups of instructions that can be patched together
- Replaces the first instruction with a jump to a trampoline
- The trampoline handles all instructions in the group
- Only jumps back after the last instruction

**Advantages**:
- Reduces overhead by minimizing jumps
- Can significantly improve performance
- Works well with Control Flow Recovery (CFR)

**Limitations**:
- Only available when CFR is enabled via `-OCFR`
- Limited to T0_LIMIT (32) instructions per group

Sources: [src/e9patch/e9patch.h:89](), [src/e9patch/e9patch.cpp:46]()

### T1: Prefixed Punned Jump Tactic

The T1 tactic enhances the punned jump approach by preserving instruction prefixes. It works by keeping the prefix bytes of the original instruction and adding a jump after them.

```mermaid
flowchart LR
    subgraph "Original Code"
        Original["Prefix + Instruction"]
    end
    
    subgraph "Patched Code"
        PrefixedJump["Prefix + jmp <trampoline>"]
    end
    
    subgraph "Trampoline"
        TrampolineEntry["Entry Point"]
        OriginalInstr["Original Instruction (Relocated)"]
        InstrCode["Instrumentation Code"]
        JumpBack["Jump to Next Instruction"]
    end
    
    Original --> PrefixedJump
    PrefixedJump -->|"Prefix bytes preserved"| TrampolineEntry
    TrampolineEntry --> InstrCode --> OriginalInstr --> JumpBack
```

*Diagram: T1 Tactic Memory Layout*

**When to use**: When the instruction has prefix bytes that can be preserved, and the total size is at least 2 bytes.

**Implementation**:
- Preserves prefix bytes from the original instruction
- Adds a jump instruction after the prefix bytes
- The trampoline contains the original instruction without the preserved prefixes

**Advantages**:
- Can patch smaller instructions by leveraging prefix bytes
- Maintains some of the original instruction encoding
- Works well for instructions with multiple prefixes

**Limitations**:
- Requires the instruction to have prefix bytes
- Limited by the maximum number of prefix bytes (4)

Sources: [src/e9patch/e9tactics.cpp:456-483](), [src/e9patch/e9patch.cpp:47]()

### T2: Successor Eviction Tactic

The T2 tactic evicts (relocates) the successor instruction to make room for patching. It's used when the instruction itself is too small to be replaced with a jump.

```mermaid
flowchart LR
    subgraph "Original Code"
        Original["Small Instruction"]
        Successor["Successor Instruction"]
        NextInstr["Next Instruction"]
    end
    
    subgraph "Patched Code"
        Jump1["jmp <trampoline1>"]
        Jump2["jmp <trampoline2>"]
        NextInstr2["Next Instruction"]
    end
    
    subgraph "Trampoline 1 (Main)"
        Entry1["Entry Point"]
        InstrCode["Instrumentation Code"]
        OriginalInstr["Original Instruction (Relocated)"]
        JumpBack["Jump to Successor"]
    end
    
    subgraph "Trampoline 2 (Evictee)"
        Entry2["Entry Point"]
        SuccessorInstr["Successor Instruction (Relocated)"]
        JumpNext["Jump to Next Instruction"]
    end
    
    Original --> Jump1
    Successor --> Jump2
    Jump1 --> Entry1
    Jump2 --> Entry2
    JumpBack --> Jump2
    JumpNext --> NextInstr2
    
    Entry1 --> InstrCode --> OriginalInstr --> JumpBack
    Entry2 --> SuccessorInstr --> JumpNext
```

*Diagram: T2 Tactic Memory Layout*

**When to use**: When the instruction is too small for B1/B2 tactics, but the successor instruction can be evicted.

**Implementation**:
- Replaces both the original instruction and its successor with jumps
- The original instruction jumps to its trampoline
- The successor jumps to a separate evictee trampoline
- Both trampolines are connected appropriately

**Advantages**:
- Can patch instructions of any size
- Doesn't require special handling of prefixes

**Limitations**:
- Requires the successor to not be already patched
- Adds overhead for two jumps and trampolines

Sources: [src/e9patch/e9tactics.cpp:484-540](), [src/e9patch/e9patch.cpp:48]()

### T3: Neighbor Eviction Tactic

The T3 tactic evicts a nearby instruction (not necessarily the successor) to make room for patching. It's used when T2 can't be applied because the successor is already patched or can't be evicted.

```mermaid
flowchart LR
    subgraph "Original Code"
        I1["Instruction 1"]
        I2["Small Instruction (to patch)"]
        I3["Instruction 3"]
        I4["Instruction 4"]
    end
    
    subgraph "Patched Code"
        I1_2["Instruction 1"]
        Jump1["jmp <trampoline1>"]
        I3_2["Instruction 3"]
        Jump2["jmp <trampoline2>"]
    end
    
    subgraph "Trampoline 1 (Main)"
        Entry1["Entry Point"]
        InstrCode["Instrumentation Code"]
        I2_["Instruction 2 (Relocated)"]
        JumpBack["Jump to I3"]
    end
    
    subgraph "Trampoline 2 (Evictee)"
        Entry2["Entry Point"]
        I4_["Instruction 4 (Relocated)"]
        JumpNext["Jump to Next Instruction"]
    end
    
    I2 --> Jump1
    I4 --> Jump2
    Jump1 --> Entry1
    Jump2 --> Entry2
    
    Entry1 --> InstrCode --> I2_ --> JumpBack
    JumpBack --> I3_2
    Entry2 --> I4_ --> JumpNext
```

*Diagram: T3 Tactic Memory Layout*

**When to use**: When no other tactic applies and there's a nearby instruction that can be evicted.

**Implementation**:
- Finds a nearby instruction that can be evicted (using `findNearbyInstr`)
- Replaces both the original instruction and the neighbor with jumps
- Each instruction gets its own trampoline
- Execution flow is preserved through jumps

**Advantages**:
- Extremely flexible - can patch almost any instruction
- Works when successor eviction is not possible
- Can search backward or forward for eviction candidates

**Limitations**:
- Complex implementation
- Adds overhead for two jumps and trampolines
- May be affected by the `--tactic-backward-T3` option

Sources: [src/e9patch/e9tactics.cpp:541-602](), [src/e9patch/e9patch.cpp:49-50]()

## Patching Process and Decision Making

The overall patching process follows these steps:

1. Try each tactic in order (B1, B2, T0, T1, T2, T3, and finally B0 if enabled)
2. For each tactic:
   - Check if the tactic is enabled via configuration options
   - Check if the instruction meets the tactic's requirements
   - Try to allocate memory for trampolines if needed
   - Apply the patch if all checks succeed
3. If all tactics fail, the instruction remains unpatched

```mermaid
flowchart TD
    Start["Instruction to Patch"] --> CheckT0{"CFR Enabled?"}
    CheckT0 -->|"Yes"| TryT0["Try T0\n(Instruction Grouping)"]
    CheckT0 -->|"No"| CheckSize{"Size ≥ 5?"}
    
    TryT0 -->|"Success"| Success["Patching Successful"]
    TryT0 -->|"Fail"| CheckSize
    
    CheckSize -->|"Yes"| TryB1["Try B1\n(Direct Jump)"]
    CheckSize -->|"No"| CheckSuccessor{"Successor\nPatchable?"}
    
    TryB1 -->|"Success"| Success
    TryB1 -->|"Fail"| TryT1
    
    CheckSuccessor -->|"Yes"| TryB2["Try B2\n(Punned Jump)"]
    CheckSuccessor -->|"No"| TryT1["Try T1\n(Prefixed Jump)"]
    
    TryB2 -->|"Success"| Success
    TryB2 -->|"Fail"| TryT1
    
    TryT1 -->|"Success"| Success
    TryT1 -->|"Fail"| TryT2["Try T2\n(Successor Eviction)"]
    
    TryT2 -->|"Success"| Success
    TryT2 -->|"Fail"| TryT3["Try T3\n(Neighbor Eviction)"]
    
    TryT3 -->|"Success"| Success
    TryT3 -->|"Fail"| CheckB0{"B0 Enabled?"}
    
    CheckB0 -->|"Yes"| TryB0["Try B0\n(Illegal Instruction)"]
    CheckB0 -->|"No"| Fail["Patching Failed"]
    
    TryB0 -->|"Success"| Success
    TryB0 -->|"Fail"| Fail
```

*Diagram: Patching Decision Flow*

Sources: [src/e9patch/e9tactics.cpp:603-687]()

## Configuration Options

E9Patch provides configuration options to control which tactics are enabled:

| Option | Default | Description |
|--------|---------|-------------|
| `--tactic-B0` | Disabled | Enable the illegal instruction tactic (reduces performance) |
| `--tactic-B1` | Enabled | Enable the direct jump tactic |
| `--tactic-B2` | Enabled | Enable the punned jump tactic |
| `--tactic-T0` | Enabled | Enable the instruction grouping tactic |
| `--tactic-T1` | Enabled | Enable the prefixed punned jump tactic |
| `--tactic-T2` | Enabled | Enable the successor eviction tactic |
| `--tactic-T3` | Enabled | Enable the neighbor eviction tactic |
| `--tactic-backward-T3` | Enabled | Allow T3 to evict instructions before the target instruction |

The `-100` option (available in E9Tool) enables B0 to achieve "full coverage" mode, which attempts to patch 100% of matching instructions, even at the cost of performance.

Sources: [src/e9patch/e9patch.cpp:43-50](), [src/e9patch/e9patch.cpp:366-375](), [doc/e9patch.1:170-190]()

## Performance Considerations

The choice of patching tactics has significant implications for performance:

1. **B0** (Illegal Instruction): Very slow due to signal handling overhead. Only use when complete coverage is absolutely necessary.

2. **B1** (Direct Jump): Most efficient with minimal overhead.

3. **B2** (Punned Jump): Slightly more overhead than B1 due to additional jump.

4. **T0** (Instruction Grouping): Can significantly improve performance by reducing the number of jumps.

5. **T1** (Prefixed Jump): Similar to B1 in terms of performance.

6. **T2/T3** (Eviction Tactics): Higher overhead due to multiple jumps and trampolines.

For best performance:
- Keep B0 disabled unless complete coverage is essential
- Ensure that B1, B2, and T0 tactics are enabled
- Consider using Control Flow Recovery (`-OCFR`) to enable better T0 optimizations

Sources: [src/e9patch/e9patch.cpp:864-866](), [doc/e9tool.1:105-109]()

## Relationship with Trampolines

Patching tactics work closely with the trampoline system. Trampolines are sections of memory that contain:

1. The original instruction (relocated)
2. Instrumentation code
3. Code to return to the normal execution flow

The success of a patching tactic often depends on whether suitable trampolines can be allocated in memory. This involves checking:

- Memory bounds for relative jumps (32-bit offsets)
- Position-independent code constraints
- User-specified memory constraints

The trampoline system is highly configurable and is covered in more detail in the [Trampoline System](#4.2) section.

Sources: [src/e9patch/e9trampoline.cpp:31-58](), [src/e9patch/e9tactics.cpp:180-270]()

## Statistics and Monitoring

E9Patch maintains statistics about which tactics were used for patching:

```cpp
size_t stat_num_B0 = 0;
size_t stat_num_B1 = 0;
size_t stat_num_B2 = 0;
size_t stat_num_T0 = 0;
size_t stat_num_T1 = 0;
size_t stat_num_T2 = 0;
size_t stat_num_T3 = 0;
```

These statistics are displayed when patching is complete, allowing users to understand which tactics were most frequently applied. This can be useful for diagnosing performance issues or understanding why certain instructions couldn't be patched.

Sources: [src/e9patch/e9patch.cpp:87-93](), [src/e9patch/e9patch.cpp:801-825]()

## Summary

E9Patch's patching tactics provide a flexible and robust approach to binary rewriting. By implementing multiple strategies with different tradeoffs, E9Patch can handle a wide variety of instruction patterns while maintaining high success rates.

For most users, the default configuration (B1, B2, T0, T1, T2, T3 enabled; B0 disabled) provides a good balance between coverage and performance. Advanced users can tune these options to prioritize complete coverage (`--tactic-B0`) or optimize performance (using `-OCFR` to enhance T0).

---

# Page: Binary Format Handlers

# Binary Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/win64_demo.c](examples/win64_demo.c)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9elf.cpp](src/e9patch/e9elf.cpp)
- [src/e9patch/e9elf.h](src/e9patch/e9elf.h)
- [src/e9patch/e9loader.h](src/e9patch/e9loader.h)
- [src/e9patch/e9loader_elf.cpp](src/e9patch/e9loader_elf.cpp)
- [src/e9patch/e9loader_pe.cpp](src/e9patch/e9loader_pe.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9pe.cpp](src/e9patch/e9pe.cpp)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)

</details>



This page explains how E9Patch handles different binary formats (ELF and PE) during the binary rewriting process. The binary format handlers are responsible for parsing input binaries, facilitating patching operations, and generating correctly modified output binaries that preserve the original binary format's integrity. For information about the patching tactics applied to binaries, see [Patching Tactics](#4.4).

## Overview

E9Patch handles two binary formats through dedicated handlers in the backend:

| Format | File Extension | Handler File | Mode Constants |
|--------|---------------|--------------|----------------|
| **ELF** (Linux/Unix) | `.so`, executables | [e9elf.cpp]() | `MODE_ELF_EXE`, `MODE_ELF_DSO` |
| **PE** (Windows) | `.exe`, `.dll` | [e9pe.cpp]() | `MODE_PE_EXE`, `MODE_PE_DLL` |

**Binary Format Handler Flow**

```mermaid
flowchart TD
    Binary["Binary"] --> ParseBinary["parseBinary(Message)"]
    
    ParseBinary --> CheckMode{"B->mode"}
    
    CheckMode -->|"MODE_ELF_EXE\nMODE_ELF_DSO"| ParseELF["parseElf(Binary *B)"]
    CheckMode -->|"MODE_PE_EXE\nMODE_PE_DLL"| ParsePE["parsePE(Binary *B)"]
    
    ParseELF --> ElfInfo["Populate B->elf\n(ElfInfo)"]
    ParsePE --> PEInfo["Populate B->pe\n(PEInfo)"]
    
    ElfInfo --> ApplyPatches["Apply Patches via\ne9tactics.cpp"]
    PEInfo --> ApplyPatches
    
    ApplyPatches --> EmitPhase{"Emit Phase"}
    
    EmitPhase -->|"ELF"| EmitELF["emitElf(Binary *B,\nMappingSet, size_t)"]
    EmitPhase -->|"PE"| EmitPE["emitPE(Binary *B,\nMappingSet, size_t)"]
    
    EmitELF --> ElfOutput["Modified ELF\n+ e9loader_elf"]
    EmitPE --> PEOutput["Modified PE\n+ e9loader_pe"]
```

Sources: [src/e9patch/e9api.cpp:131-250](), [src/e9patch/e9elf.cpp:81](), [src/e9patch/e9pe.cpp:163](), [src/e9patch/e9api.cpp:490-499]()

## Binary Format Handler Interface

Both format handlers implement parsing and emission functions with format-specific logic:

| Function | Signature | Purpose | Returns |
|----------|-----------|---------|---------|
| `parseElf` | `bool parseElf(Binary *B)` | Parse ELF headers, program headers, reserve address space | `true` if PIC, `false` otherwise |
| `parsePE` | `void parsePE(Binary *B)` | Parse PE headers, section headers, reserve address space | void |
| `emitElf` | `size_t emitElf(Binary *B, const MappingSet &mappings, size_t mapping_size)` | Generate modified ELF with loader and patches | Final binary size |
| `emitPE` | `size_t emitPE(Binary *B, const MappingSet &mappings, size_t mapping_size)` | Generate modified PE with loader and patches | Final binary size |

**Helper Functions**

ELF-specific helpers:
- `emitRefactoredPatch()` [e9elf.cpp:272-327]() - Refactors patched pages for dynamic loading
- `emitLoaderMap()` [e9elf.cpp:332-366]() - Emits a single memory mapping descriptor
- `replaceInitFini()` [e9elf.cpp:398-443]() - Replaces initialization/finalization function pointers
- `addrToOffset()` [e9elf.cpp:371-393]() - Converts virtual address to file offset

PE-specific helpers:
- `findPEData()` [e9pe.cpp:261-278]() - Locates data in PE sections by RVA

Sources: [src/e9patch/e9elf.cpp:81](), [src/e9patch/e9elf.cpp:448](), [src/e9patch/e9pe.cpp:163](), [src/e9patch/e9pe.cpp:283]()

## Internal Data Structures

Each binary format has its own associated data structure to store format-specific information:

```mermaid
classDiagram
    class Binary {
        filename: const char*
        size: size_t
        output: const char*
        mode: Mode
        config: intptr_t
        pic: bool
        original: struct
        patched: struct
        ...
    }

    class ElfInfo {
        ehdr: Elf64_Ehdr*
        phdr_note: Elf64_Phdr*
        phdr_gnu_relro: Elf64_Phdr*
        phdr_gnu_stack: Elf64_Phdr*
        phdr_dynamic: Elf64_Phdr*
        features: uint32_t*
    }

    class PEInfo {
        file_hdr: PIMAGE_FILE_HEADER
        opt_hdr: PIMAGE_OPTIONAL_HEADER64
        shdr: PIMAGE_SECTION_HEADER
        free_shdr: PIMAGE_SECTION_HEADER
    }

    Binary o-- ElfInfo : "elf"
    Binary o-- PEInfo : "pe"
```

Sources: [src/e9patch/e9patch.h:399-407](), [src/e9patch/e9patch.h:412-428](), [src/e9patch/e9patch.h:530-572]()

## ELF Format Handler

The ELF format handler handles Linux executables and shared objects (DSO).

### Parsing ELF Binaries

The `parseElf()` function [e9elf.cpp:81-263]() performs format validation and reserves address space:

**Validation Checks**

```mermaid
flowchart TD
    Start["parseElf(Binary *B)"] --> CheckSize["Check size >= sizeof(Elf64_Ehdr)"]
    CheckSize --> CheckMagic["Verify e_ident[EI_MAG0..3]\n== ELFMAG0..3"]
    CheckMagic --> CheckClass["e_ident[EI_CLASS]\n== ELFCLASS64"]
    CheckClass --> CheckData["e_ident[EI_DATA]\n== ELFDATA2LSB"]
    CheckData --> CheckMachine["e_machine\n== EM_X86_64"]
    CheckMachine --> CheckType["e_type"]
    
    CheckType -->|"ET_EXEC"| ReserveLow["reserve(0x0, 0x10000)"]
    CheckType -->|"ET_DYN"| SetPIC["pic = true\npie = (mode == MODE_ELF_EXE)"]
    
    ReserveLow --> ProcessPHDRs["Iterate e_phnum PHDRs"]
    SetPIC --> ProcessPHDRs
    
    ProcessPHDRs --> HandlePTLOAD["PT_LOAD:\nreserve(p_vaddr, p_vaddr+p_memsz)"]
    HandlePTLOAD --> SavePointers["Save pointers:\nphdr_note, phdr_gnu_relro,\nphdr_gnu_stack, phdr_dynamic"]
    SavePointers --> CheckGNUProp["Check PT_GNU_PROPERTY\nfor Intel CET features"]
    CheckGNUProp --> PopulateInfo["Populate B->elf:\nehdr, phdr_*, features"]
    PopulateInfo --> ReturnPIC["return pic"]
```

**Key Data Extracted**

The parser populates `B->elf` (type `ElfInfo`) with:
- `ehdr`: Pointer to ELF header (`Elf64_Ehdr*`)
- `phdr_note`, `phdr_gnu_relro`, `phdr_gnu_stack`: Program headers for loader injection
- `phdr_dynamic`: Dynamic section for shared libraries
- `features`: Pointer to Intel CET feature flags (IBT/SHSTK)

Sources: [src/e9patch/e9elf.cpp:81-263](), [src/e9patch/e9patch.h:399-407]()

### Emitting Modified ELF Binaries

The `emitElf()` function [e9elf.cpp:448-820]() generates the final patched binary with embedded loader:

**Emission Process**

```mermaid
flowchart TD
    Start["emitElf(Binary *B,\nMappingSet &mappings,\nsize_t mapping_size)"] --> RoundUp["Round size to PAGE_SIZE"]
    
    RoundUp --> Refactor["emitRefactoredPatch()\nif !option_loader_static"]
    Refactor --> DisableCET["Disable Intel CET:\nfeatures &= ~IBT\nfeatures &= ~SHSTK"]
    
    DisableCET --> EmitMappings["flattenMapping()\nfor each mapping"]
    EmitMappings --> AlignLoader["Align to PAGE_SIZE"]
    
    AlignLoader --> BuildConfig["Build e9_config_s:\n- magic = 'E9PATCH'\n- version, base, mmap\n- preinits, postinits\n- inits, finis, traps"]
    
    BuildConfig --> EmitMaps["Emit e9_map_s arrays:\nlevel 0: reserves/refactors\nlevel 1: trampolines"]
    
    EmitMaps --> BuildEntry["Build entry trampoline:\nlea config(%rip), %rcx\njmp _init"]
    
    BuildEntry --> EmbedLoader["Embed e9loader_elf_bin\n(compiled loader code)"]
    
    EmbedLoader --> ModifyEntry{"B->mode"}
    
    ModifyEntry -->|"MODE_ELF_EXE"| ReplaceEEntry["ehdr->e_entry = entry"]
    ModifyEntry -->|"MODE_ELF_DSO"| ReplaceDTINIT["replaceInitFini(dyn_init)"]
    
    ReplaceEEntry --> ModifyPHDR["Convert PT_NOTE/PT_GNU_*/\nPT_GNU_STACK to PT_LOAD"]
    ReplaceDTINIT --> ModifyPHDR
    
    ModifyPHDR --> SetPHDRFields["phdr->p_type = PT_LOAD\nphdr->p_flags = PF_X|PF_R\nphdr->p_offset = config_offset\nphdr->p_vaddr = loader_base"]
    
    SetPHDRFields --> Return["return size"]
```

**e9_config_s Structure Layout**

The loader configuration structure contains:
- `magic[8]`: "E9PATCH\0" signature
- `base`: Loader base address relative to ELF base
- `entry`/`fini`: Original entry/fini function addresses
- `mmap`: Optional custom mmap function address
- `num_maps[2]`, `maps[2]`: Array of `e9_map_s` descriptors (level 0: reserves, level 1: trampolines)
- `num_traps`, `traps`: Array of `e9_trap_s` for B0 tactic trap handling
- `handler`: Offset to trap handler code

Sources: [src/e9patch/e9elf.cpp:448-820](), [src/e9patch/e9loader.h:57-80]()

## PE Format Handler

The PE format handler handles Windows executables and DLLs.

### Parsing PE Binaries

The `parsePE()` function [e9pe.cpp:163-256]() validates PE structure and prepares for patching:

**PE Parsing Steps**

```mermaid
flowchart TD
    Start["parsePE(Binary *B)"] --> CheckDOS["Check data[0:1] == 'MZ'"]
    CheckDOS --> GetPEOffset["pe_offset = *(uint32_t*)(data + 0x3c)"]
    GetPEOffset --> CheckPESig["Check data[pe_offset:pe_offset+4]\n== 'PE\\0\\0'"]
    
    CheckPESig --> GetHeaders["file_hdr = (PIMAGE_FILE_HEADER)\nopt_hdr = (PIMAGE_OPTIONAL_HEADER64)"]
    
    GetHeaders --> ValidateMachine["file_hdr->Machine\n== IMAGE_FILE_MACHINE_AMD64 (0x8664)"]
    ValidateMachine --> ValidateMagic["opt_hdr->Magic\n== PE64_MAGIC (0x020b)"]
    
    ValidateMagic --> CheckAligns["SectionAlignment: power-of-2\nFileAlignment: >= 512, power-of-2\nImageBase: % WINDOWS_VIRTUAL_ALLOC_SIZE == 0"]
    
    CheckAligns --> GetSections["shdr = PIMAGE_SECTION_HEADER\nfree_shdr = shdr + NumberOfSections"]
    
    GetSections --> CheckE9Load["Check no '.e9load' section\n(already patched?)"]
    
    CheckE9Load --> ReserveImage["reserve(0, ImageBase + SizeOfImage\n+ 16*WINDOWS_VIRTUAL_ALLOC_SIZE)"]
    
    ReserveImage --> ReserveLowAddr["reserve(ABSOLUTE_ADDRESS_MIN,\nABSOLUTE_ADDRESS(0x80000000))"]
    
    ReserveLowAddr --> PopulatePEInfo["Populate B->pe:\nfile_hdr, opt_hdr, shdr, free_shdr"]
    
    PopulatePEInfo --> SetConfig["B->config = opt_hdr->SizeOfImage"]
```

**PEInfo Structure**

The `B->pe` structure stores:
- `file_hdr`: Pointer to `IMAGE_FILE_HEADER` (machine type, section count, etc.)
- `opt_hdr`: Pointer to `IMAGE_OPTIONAL_HEADER64` (entry point, image base, alignment, etc.)
- `shdr`: Array of `IMAGE_SECTION_HEADER` structures
- `free_shdr`: Pointer to next available section header slot

Sources: [src/e9patch/e9pe.cpp:163-256](), [src/e9patch/e9patch.h:420-426]()

### Emitting Modified PE Binaries

The `emitPE()` function [e9pe.cpp:283-453]() creates the modified PE with loader and updates headers:

**PE Emission Process**

```mermaid
flowchart TD
    Start["emitPE(Binary *B,\nMappingSet &mappings,\nsize_t mapping_size)"] --> AlignSize["size = ALIGN(size,\nWINDOWS_VIRTUAL_ALLOC_SIZE)"]
    
    AlignSize --> FlattenMappings["flattenMapping()\nfor each mapping"]
    
    FlattenMappings --> AlignLoader["size = ALIGN(size, file_align)"]
    
    AlignLoader --> BuildConfig["Build e9_config_s +\ne9_config_pe_s:\n- base = SizeOfImage\n- safe_call, get_proc_address\n- nt_write_file, nt_read_file\n- stdin/stdout/stderr handles\n- ntdll, kernel32, user32 ptrs"]
    
    BuildConfig --> EmitMaps["Emit e9_map_s array\n(level 1: trampolines only)"]
    
    EmitMaps --> HandleTLS["Find TLS directory:\nopt_hdr->DataDirectory[IMAGE_DIRECTORY_ENTRY_TLS]"]
    
    HandleTLS --> AddCallback["Add e9init to TLS callbacks:\ntls->AddressOfCallBacks[n] = image_base + addr_of_entry"]
    
    AddCallback --> HandleRebase{"option_mem_rebase"}
    
    HandleRebase -->|"set"| DoRebase["Rebase image:\n- Update opt_hdr->ImageBase\n- Update base relocations\n- Update TLS callbacks\n- Update data directory RVAs"]
    HandleRebase -->|"not set"| AddSection
    
    DoRebase --> AddSection["Add .e9load section:\nshdr->Name = '.e9load'\nshdr->VirtualAddress = SizeOfImage\nshdr->VirtualSize = config_size\nshdr->Characteristics = EXECUTE|READ"]
    
    AddSection --> UpdateHeaders["opt_hdr->SizeOfImage += config_size\nfile_hdr->NumberOfSections++"]
    
    UpdateHeaders --> EmbedLoader["Embed e9loader_pe_bin"]
    
    EmbedLoader --> Return["return size"]
```

**PE-Specific Loader Injection**

PE uses TLS (Thread Local Storage) callbacks for initialization:
- Loader entry is registered in `AddressOfCallBacks` array
- `e9init()` function runs before main program entry
- Configuration includes Windows API function pointers for safe calling

Sources: [src/e9patch/e9pe.cpp:283-453](), [src/e9patch/e9loader.h:93-113]()

## Runtime Loader Components

Each binary format has an embedded runtime loader compiled and injected into the patched binary.

### Loader Data Structures

**Core Configuration Structure (e9_config_s)**

```mermaid
classDiagram
    class e9_config_s {
        +char magic[8]
        +char version[16]
        +uint32_t flags
        +uint32_t size
        +intptr_t base
        +intptr_t entry
        +intptr_t fini
        +intptr_t mmap
        +uint32_t num_maps[2]
        +uint32_t maps[2]
        +uint32_t num_preinits
        +uint32_t preinits
        +uint32_t num_postinits
        +uint32_t postinits
        +uint32_t num_inits
        +uint32_t inits
        +uint32_t num_finis
        +uint32_t finis
        +uint32_t num_traps
        +uint32_t traps
        +uint32_t handler
    }

    class e9_config_elf_s {
        +intptr_t dynamic
    }

    class e9_config_pe_s {
        +e9_safe_call_t safe_call
        +e9_get_proc_address_t get_proc_address
        +e9_nt_write_file_t nt_write_file
        +e9_nt_read_file_t nt_read_file
        +intptr_t stdin_handle
        +intptr_t stdout_handle
        +intptr_t stderr_handle
        +void* ntdll
        +void* kernel32
        +void* user32
    }

    class e9_map_s {
        +int32_t addr
        +uint32_t offset
        +uint32_t size_type_flags
    }

    class e9_trap_s {
        +intptr_t rip
        +intptr_t trampoline
    }

    e9_config_s "1" --> "1" e9_config_elf_s : ELF
    e9_config_s "1" --> "1" e9_config_pe_s : PE
    e9_config_s "1" --> "*" e9_map_s : maps
    e9_config_s "1" --> "*" e9_trap_s : traps
```

**Memory Map Descriptor (e9_map_s)**

Packs mapping information into a compact bitfield structure [e9loader.h:38-49]():
- `addr`: Base address divided by PAGE_SIZE (int32_t)
- `offset`: File offset divided by PAGE_SIZE (uint32_t)
- `size`: Size in pages (20 bits)
- `type`: Mapping type - `E9_TYPE_TRAMPOLINE`, `E9_TYPE_RESERVE`, or `E9_TYPE_REFACTOR` (2 bits)
- `r`, `w`, `x`: Permission flags (1 bit each)
- `abs`: Absolute address flag (1 bit)

**Trap Descriptor (e9_trap_s)**

Used for B0 tactic (trap-based patching) [e9loader.h:51-55]():
- `rip`: Instruction address where trap occurs
- `trampoline`: Target trampoline address to jump to

Sources: [src/e9patch/e9loader.h:57-113]()

### ELF Loader Implementation

The ELF loader [e9loader_elf.cpp]() is compiled to `e9loader_elf_bin` and embedded in patched binaries.

**Loader Entry Points**

```mermaid
flowchart TD
    ProgramStart["Program Start"] --> LoaderEntry["Loader Entry Point"]
    
    LoaderEntry -->|"MODE_ELF_EXE"| InitCode["_init:\ncallq e9init\npop %rdx, %rsi, %rdi\njmpq *%rax"]
    LoaderEntry -->|"MODE_ELF_DSO"| InitCode
    
    InitCode --> E9Init["e9init(int argc,\nchar **argv,\nchar **envp,\nconst e9_config_s *config)"]
    
    E9Init --> LoadMaps0["e9load_maps(maps[0], num_maps[0])\nLevel 0: reserves, refactors"]
    
    LoadMaps0 --> LoadMaps1["e9load_maps(maps[1], num_maps[1])\nLevel 1: trampolines"]
    
    LoadMaps1 --> InstallHandler["Install SIGILL handler:\ne9handler()"]
    
    InstallHandler --> RunPreinits["Run preinit functions"]
    
    RunPreinits --> ReturnOrigEntry["return original entry point"]
    
    ReturnOrigEntry --> MainProgram["Main Program Execution"]
    
    MainProgram -->|"trap instruction"| TrapHandler["e9handler(int sig,\nsiginfo_t *info,\nucontext_t *ctx,\nconst e9_config_s *config)"]
    
    TrapHandler --> BinarySearch["Binary search in\nconfig->traps array"]
    
    BinarySearch --> RestoreState["Restore CPU state:\nxrstor, registers"]
    
    RestoreState --> JumpTrampoline["jmpq *trampoline"]
    
    JumpTrampoline --> Trampoline["Trampoline Code"]
    
    Trampoline --> ReturnMain["Return to Main Program"]
    
    MainProgram -->|"fini functions"| FiniHandler["_fini:\ncallq e9fini\njmpq *%rax"]
    
    FiniHandler --> E9Fini["e9fini(const e9_config_s *config)"]
    
    E9Fini --> RunFinis["Run fini functions"]
    
    RunFinis --> ReturnOrigFini["return original fini"]
```

**Key Functions**

- `e9init()` [e9loader_elf.cpp:62](): Initialization entry point
  - Maps memory regions using `e9syscall(SYS_mmap, ...)`
  - Installs `e9handler` for SIGILL via `SYS_rt_sigaction`
  - Uses seccomp filter to prevent handler replacement [e9loader_elf.cpp:293-318]()

- `e9handler()` [e9loader_elf.cpp:215-285](): SIGILL trap handler
  - Binary searches `config->traps` array to find trampoline
  - Restores full CPU state (GPRs + xsave state)
  - Jumps to trampoline using `%fs:0x40` scratch register

- `e9syscall()` [e9loader_elf.cpp:96-108](): System call wrapper
  - Invokes Linux syscalls directly without libc

Sources: [src/e9patch/e9loader_elf.cpp:62-68](), [src/e9patch/e9loader_elf.cpp:73-93](), [src/e9patch/e9loader_elf.cpp:215-285]()

### PE Loader Implementation

The PE loader [e9loader_pe.cpp]() is compiled to `e9loader_pe_bin` and embedded in patched binaries.

**Loader Initialization Flow**

```mermaid
flowchart TD
    ProgramLoad["Program Load"] --> TLSInit["TLS Initialization"]
    
    TLSInit --> E9Init["e9init(void *unused,\nint reason,\nvoid *reserved)"]
    
    E9Init --> CheckReason{"reason ==\nDLL_PROCESS_ATTACH?"}
    
    CheckReason -->|"No"| Return["return 1"]
    CheckReason -->|"Yes"| GetPEB["Get PEB from %gs:0x60"]
    
    GetPEB --> FindKernel32["Find kernel32.dll in\nPEB->Ldr->InMemoryOrderModuleList"]
    
    FindKernel32 --> GetExports["Parse kernel32 exports:\nFindAddress(GetProcAddress)\nFindAddress(CreateFileA)\nFindAddress(CreateFileMappingA)\nFindAddress(MapViewOfFileEx)\nFindAddress(CloseHandle)"]
    
    GetExports --> OpenSelf["CreateFileA(exe_path, ...)"]
    
    OpenSelf --> CreateMapping["CreateFileMappingA(file_handle, ...)"]
    
    CreateMapping --> LoadMaps["MapViewOfFileEx()\nfor each e9_map_s"]
    
    LoadMaps --> SetProtect["VirtualProtect()\nset RWX permissions"]
    
    SetProtect --> PopulateConfig["Populate e9_config_pe_s:\nsafe_call, get_proc_address,\nnt_write_file, nt_read_file,\nstdin/stdout/stderr handles,\nntdll/kernel32/user32 DLLs"]
    
    PopulateConfig --> Return
```

**Safe Calling Convention**

PE loader uses `e9safe_call()` [e9loader_pe.cpp:388-419]() to wrap Windows API calls:
- Preserves all registers across calls
- Handles Microsoft x64 calling convention (shadow space)
- Protects against API function side effects

**Key Functions**

- `e9init()` [e9loader_pe.cpp:421-465](): TLS callback entry point
  - Invoked automatically before main program entry
  - Uses PEB (Process Environment Block) to locate kernel32.dll
  - Maps trampolines using `MapViewOfFileEx()`

- Safe Windows API wrappers for I/O [e9loader_pe.cpp:176-233]():
  - `e9error()`: Error reporting using `WriteConsole()`
  - `e9debug()`: Debug output

Sources: [src/e9patch/e9loader_pe.cpp:388-419](), [src/e9patch/e9loader_pe.cpp:421-465]()

## Integration with the Backend

The binary format handlers are integrated with the E9Patch backend through:

```mermaid
flowchart LR
    subgraph "E9Patch Backend Flow"
        ParseBinary["Parse Binary"] --> ApplyPatches["Apply Patches"]
        ApplyPatches --> BuildMappings["Build Mappings"]
        BuildMappings --> OptimizeMappings["Optimize Mappings"]
        OptimizeMappings --> FlattenTrampolines["Flatten Trampolines"]
        FlattenTrampolines --> OptimizeJumps["Optimize Jumps"]
        OptimizeJumps --> EmitBinary["Emit Binary"]
    end

    subgraph "Binary Format Handlers"
        direction TB
        ParsePhase["Parse Phase\nparseElf/parsePE"] --> EmitPhase["Emit Phase\nemitElf/emitPE"]
    end

    ParseBinary --> ParsePhase
    EmitPhase --> EmitBinary
```

Sources: [src/e9patch/e9api.cpp:131-255](), [src/e9patch/e9api.cpp:448-526]()

## Format-Specific Implementation Details

### ELF-Specific Features

**Program Header Injection**

ELF loader is injected by converting an existing program header to `PT_LOAD` [e9elf.cpp:781-812]():

```
Default selection order: PT_NOTE → PT_GNU_RELRO → PT_GNU_STACK
Can be controlled via --loader-phdr option
```

The selected PHDR is repurposed:
```c
phdr->p_type   = PT_LOAD;
phdr->p_flags  = PF_X | PF_R;  // Executable + Readable
phdr->p_offset = config_offset;
phdr->p_vaddr  = option_loader_base;  // Default: 0x20e9e9000
phdr->p_filesz = config_size;
phdr->p_memsz  = config_size;
phdr->p_align  = PAGE_SIZE;
```

**Entry Point Replacement**

For executables (`MODE_ELF_EXE`):
- `ehdr->e_entry` is replaced with loader entry address
- Original entry stored in `config->entry`

For shared objects (`MODE_ELF_DSO`):
- `DT_INIT` or first entry in `DT_INIT_ARRAY` is replaced via `replaceInitFini()` [e9elf.cpp:398-443]()
- May need to update `DT_RELA` relocations if entry is subject to relocation

**Intel CET Disabling**

Intel Control-flow Enforcement Technology flags are cleared [e9elf.cpp:464-471]():
```c
*features &= ~GNU_PROPERTY_X86_FEATURE_1_IBT;    // Indirect Branch Tracking
*features &= ~GNU_PROPERTY_X86_FEATURE_1_SHSTK;  // Shadow Stack
```

These features are incompatible with E9Patch's control-flow modifications.

**Page Refactoring**

For dynamic loading mode (default), `emitRefactoredPatch()` [e9elf.cpp:272-327]():
1. Identifies modified pages by comparing original vs. patched bytes
2. Writes copies of modified pages to end of file
3. Restores original pages in file
4. Loader dynamically patches at runtime by mapping refactored pages over original

This ensures compatibility with complex programs that have init-time checks.

Sources: [src/e9patch/e9elf.cpp:781-812](), [src/e9patch/e9elf.cpp:752-779](), [src/e9patch/e9elf.cpp:464-471](), [src/e9patch/e9elf.cpp:272-327]()

### PE-Specific Features

**Section Addition**

Loader is placed in new `.e9load` section [e9pe.cpp:403-423]():
```c
memcpy(shdr->Name, ".e9load", 7);
shdr->VirtualAddress = opt_hdr->SizeOfImage;
shdr->VirtualSize    = config_size;
shdr->SizeOfRawData  = config_size_aligned;
shdr->PointerToRawData = loader_offset;
shdr->Characteristics  = IMAGE_SCN_MEM_EXECUTE | IMAGE_SCN_MEM_READ;
```

File and optional headers are updated:
```c
opt_hdr->SizeOfImage += ALIGN(config_size, section_align);
file_hdr->NumberOfSections++;
```

**TLS Callback Injection**

Loader entry is added to TLS callback array [e9pe.cpp:349-358]():
```c
IMAGE_TLS_DIRECTORY64 *tls = findPEData(
    opt_hdr->DataDirectory[IMAGE_DIRECTORY_ENTRY_TLS].VirtualAddress);
intptr_t *callbacks = (intptr_t*)findPEData(tls->AddressOfCallBacks);

// Find first NULL slot and insert loader
for (size_t i = 0; callbacks[i] != 0; i++)
    ;
callbacks[i] = image_base + addr_of_entry;
```

**Base Relocation Handling**

When `--mem-rebase` is used [e9pe.cpp:367-385]():
1. Calculates new image base (manual/auto/random)
2. Updates all base relocations in `.reloc` section
3. Adjusts TLS callback pointers
4. Updates data directory RVAs (IMAGE_DATA_DIRECTORY entries)

**Windows API Safe Calling**

`e9safe_call()` [e9loader_pe.cpp:388-419]() wraps API calls:
- Saves all registers (including volatile)
- Allocates shadow space (32 bytes) per Windows x64 ABI
- Invokes function and restores state
- Prevents API functions from corrupting loader state

Sources: [src/e9patch/e9pe.cpp:403-423](), [src/e9patch/e9pe.cpp:349-358](), [src/e9patch/e9pe.cpp:367-385](), [src/e9patch/e9loader_pe.cpp:388-419]()

## Demo and Example Usage

E9Patch includes example code showing how to create instrumentation for both Linux and Windows binaries. For Windows PE binaries, special considerations are needed:

- Windows instrumentation requires the Microsoft ABI (`-mabi=ms`)
- Special handling for stdout/stderr is needed
- Different API functions must be used through safe wrappers

See the Windows demo instrumentation in [examples/win64_demo.c]() for a complete example of how to work with the PE format.

Sources: [examples/win64_demo.c:1-17](), [examples/win64_demo.c:34-53](), [examples/win64_demo.c:58-73]()

---

# Page: Runtime Loader

# Runtime Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/win64_demo.c](examples/win64_demo.c)
- [src/e9patch/e9elf.cpp](src/e9patch/e9elf.cpp)
- [src/e9patch/e9elf.h](src/e9patch/e9elf.h)
- [src/e9patch/e9loader.cpp](src/e9patch/e9loader.cpp)
- [src/e9patch/e9loader.h](src/e9patch/e9loader.h)
- [src/e9patch/e9loader_elf.cpp](src/e9patch/e9loader_elf.cpp)
- [src/e9patch/e9loader_pe.cpp](src/e9patch/e9loader_pe.cpp)
- [src/e9patch/e9pe.cpp](src/e9patch/e9pe.cpp)

</details>



## Purpose and Scope

The Runtime Loader is the embedded initialization code that executes when a patched binary starts. It is responsible for setting up the execution environment before transferring control to the original program. This page documents the loader's architecture, configuration structures, initialization sequence, and platform-specific implementations for both Linux ELF and Windows PE binaries.

For information about how the loader is embedded during binary emission, see [Binary Format Handlers](#4.6). For details on patching tactics that may require loader support, see [Patching Tactics](#4.5).

---

## Loader Architecture

The Runtime Loader consists of platform-specific implementations compiled separately and embedded into the patched binary as byte arrays. The loader executes before the original program's entry point to establish the instrumentation environment.

### Loader Components

```mermaid
graph TB
    subgraph "E9Patch Build Process"
        ElfLoader["e9loader_elf.cpp"]
        PeLoader["e9loader_pe.cpp"]
        Common["e9loader.cpp<br/>(Common utilities)"]
        Header["e9loader.h<br/>(Data structures)"]
        
        ElfLoader -->|includes| Common
        PeLoader -->|includes| Common
        ElfLoader -->|includes| Header
        PeLoader -->|includes| Header
        
        ElfLoader -->|compile| ElfBin["e9loader_elf binary"]
        PeLoader -->|compile| PeBin["e9loader_pe binary"]
        
        ElfBin -->|xxd| ElfArray["e9loader_elf.c<br/>(byte array)"]
        PeBin -->|xxd| PeArray["e9loader_pe.c<br/>(byte array)"]
    end
    
    subgraph "E9Patch Backend"
        ElfEmit["e9elf.cpp<br/>emitElf()"]
        PeEmit["e9pe.cpp<br/>emitPE()"]
        
        ElfArray -.embedded in.-> ElfEmit
        PeArray -.embedded in.-> PeEmit
    end
    
    subgraph "Patched Binary"
        Config["e9_config_s<br/>configuration data"]
        LoaderCode["Loader code<br/>(embedded bytes)"]
        ModifiedEntry["Modified entry point<br/>(jumps to loader)"]
        
        Config --- LoaderCode
        ModifiedEntry -.calls.-> LoaderCode
    end
    
    ElfEmit -->|generates| Config
    PeEmit -->|generates| Config
```

**Sources:** [src/e9patch/e9loader_elf.cpp:1-471](), [src/e9patch/e9loader_pe.cpp:1-647](), [src/e9patch/e9elf.cpp:40-42](), [src/e9patch/e9pe.cpp:32-33]()

---

## Configuration Structures

The loader reads its configuration from the `e9_config_s` structure, which is embedded in the patched binary immediately before the loader code.

### Core Configuration Structure

```mermaid
classDiagram
    class e9_config_s {
        +char magic[8]
        +char version[16]
        +uint32_t flags
        +uint32_t size
        +intptr_t base
        +intptr_t entry
        +intptr_t fini
        +intptr_t mmap
        +uint32_t num_maps[2]
        +uint32_t maps[2]
        +uint32_t num_preinits
        +uint32_t preinits
        +uint32_t num_postinits
        +uint32_t postinits
        +uint32_t num_inits
        +uint32_t inits
        +uint32_t num_finis
        +uint32_t finis
        +uint32_t num_traps
        +uint32_t traps
        +uint32_t handler
    }
    
    class e9_map_s {
        +int32_t addr
        +uint32_t offset
        +uint32_t size:20
        +uint32_t type:2
        +uint32_t r:1
        +uint32_t w:1
        +uint32_t x:1
        +uint32_t abs:1
    }
    
    class e9_trap_s {
        +intptr_t rip
        +intptr_t trampoline
    }
    
    class e9_config_elf_s {
        +intptr_t dynamic
    }
    
    class e9_config_pe_s {
        +e9_safe_call_t safe_call
        +e9_get_proc_address_t get_proc_address
        +e9_nt_write_file_t nt_write_file
        +e9_nt_read_file_t nt_read_file
        +intptr_t stdin_handle
        +intptr_t stdout_handle
        +intptr_t stderr_handle
        +const void* ntdll
        +const void* kernel32
        +const void* user32
    }
    
    e9_config_s "1" --> "*" e9_map_s : references
    e9_config_s "1" --> "*" e9_trap_s : references
    e9_config_s "1" --> "1" e9_config_elf_s : followed by (ELF)
    e9_config_s "1" --> "1" e9_config_pe_s : followed by (PE)
```

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `char[8]` | Magic string "E9PATCH\0" for validation |
| `version` | `char[16]` | E9Patch version string |
| `flags` | `uint32_t` | Flags (e.g., `E9_FLAG_EXE` for executables) |
| `size` | `uint32_t` | Total size of loader region (page-aligned) |
| `base` | `intptr_t` | Loader base address relative to image base |
| `entry` | `intptr_t` | Original entry point address |
| `fini` | `intptr_t` | Original finalization function address |
| `mmap` | `intptr_t` | Custom mmap function address, or 0x0 |
| `num_maps[0]` | `uint32_t` | Number of level 0 mappings (reserves, refactors) |
| `num_maps[1]` | `uint32_t` | Number of level 1 mappings (trampolines) |
| `maps[0]` | `uint32_t` | Offset to level 0 mapping array |
| `maps[1]` | `uint32_t` | Offset to level 1 mapping array |
| `num_traps` | `uint32_t` | Number of trap entries (for B0 tactic) |
| `traps` | `uint32_t` | Offset to trap table |
| `handler` | `uint32_t` | Offset to trap handler function |
| `preinits`, `inits`, `postinits`, `finis` | `uint32_t` | Offsets to initialization/finalization function arrays |

**Sources:** [src/e9patch/e9loader.h:57-80]()

### Memory Mapping Structure

The `e9_map_s` structure describes a memory region that the loader must map:

```c
struct e9_map_s {
    int32_t  addr;      // Address / PAGE_SIZE (relative or absolute)
    uint32_t offset;    // File offset / PAGE_SIZE
    uint32_t size:20;   // Size / PAGE_SIZE
    uint32_t type:2;    // E9_TYPE_TRAMPOLINE, E9_TYPE_RESERVE, or E9_TYPE_REFACTOR
    uint32_t r:1;       // Read permission
    uint32_t w:1;       // Write permission
    uint32_t x:1;       // Execute permission
    uint32_t abs:1;     // Absolute address flag
};
```

Addresses and sizes are stored divided by `PAGE_SIZE` (4096) to save space. The `abs` flag indicates whether `addr` is an absolute address or relative to the image base.

**Sources:** [src/e9patch/e9loader.h:38-49]()

### Trap Structure

For binaries using the B0 tactic (trap instruction patching), the loader maintains a sorted array of `e9_trap_s` structures for binary search:

```c
struct e9_trap_s {
    intptr_t rip;          // Trap instruction address (relative to image base)
    intptr_t trampoline;   // Corresponding trampoline address
};
```

**Sources:** [src/e9patch/e9loader.h:51-55]()

---

## ELF Loader Implementation

The ELF loader (`e9loader_elf.cpp`) handles initialization for Linux binaries. It is invoked by replacing the binary's entry point or DT_INIT/DT_INIT_ARRAY.

### ELF Loader Entry Points

```mermaid
graph LR
    subgraph "Assembly Entry"
        InitAsm["_init<br/>(offset +0)"]
        FiniAsm["_fini<br/>(offset +16)"]
        HandlerAsm["_handler<br/>(offset +24)"]
    end
    
    subgraph "C++ Implementation"
        InitC["e9init()"]
        FiniC["e9fini()"]
        HandlerC["e9handler()"]
    end
    
    InitAsm -->|"call"| InitC
    FiniAsm -->|"call"| FiniC
    HandlerAsm -->|"jmp"| HandlerC
    
    InitC -->|"returns"| OrigEntry["Original entry point"]
    FiniC -->|"returns"| OrigFini["Original fini"]
    HandlerC -->|"jumps to"| Trampoline["Trampoline"]
```

**Sources:** [src/e9patch/e9loader_elf.cpp:73-93]()

### ELF Initialization Sequence

The `e9init()` function performs the following steps:

```mermaid
sequenceDiagram
    participant Entry as Modified Entry Point
    participant Init as e9init()
    participant File as /proc/self/exe
    participant Mmap as mmap()
    participant Signal as rt_sigaction()
    participant User as User Init Functions
    participant Orig as Original Entry
    
    Entry->>Init: call (argc, argv, envp, config)
    
    Note over Init: Step 0: Validate magic number
    Init->>Init: Check "E9PATCH" magic
    
    Note over Init: Step 1: Execute preinit functions
    Init->>User: Call preinit[0..n]
    
    Note over Init: Step 2: Open binary file
    Init->>File: readlink("/proc/self/exe")
    Init->>File: open(binary_path, O_RDONLY)
    
    Note over Init: Step 3: Setup dummy TLS (if needed)
    Init->>Init: arch_prctl(ARCH_GET_FS)
    alt No TLS exists
        Init->>Init: Allocate scratch page
        Init->>Init: arch_prctl(ARCH_SET_FS)
    end
    
    Note over Init: Step 4: Map level 0 (reserves/refactors)
    Init->>Mmap: mmap() for each level 0 mapping
    
    Note over Init: Step 4b: Map level 1 (trampolines)
    Init->>Mmap: mmap() for each level 1 mapping
    Init->>File: close(fd)
    
    Note over Init: Step 5: Setup SIGILL handler (if traps exist)
    alt num_traps > 0
        Init->>Signal: rt_sigaction(SIGILL, e9handler)
        Init->>Init: seccomp() filter to prevent override
    end
    
    Note over Init: Step 6: Execute init functions
    Init->>User: Call init[0..n]
    
    Note over Init: Step 7: Execute postinit functions
    Init->>User: Call postinit[0..n]
    
    Note over Init: Step 8: Return original entry
    Init-->>Entry: return original_entry
    Entry->>Orig: jmp to original entry
```

**Sources:** [src/e9patch/e9loader_elf.cpp:337-451]()

### Memory Mapping Levels

The ELF loader maps memory in two levels with distinct purposes:

| Level | Type | Description | When Mapped |
|-------|------|-------------|-------------|
| 0 | Reserve | Reserved address space, refactored pages | Before user mmap available |
| 1 | Trampoline | Instrumentation trampolines | After user mmap (if provided) |

Level 0 mappings use the default `e9mmap()` wrapper around the `SYS_mmap` syscall. Level 1 mappings can optionally use a user-provided mmap function if `config->mmap != 0x0`.

**Sources:** [src/e9patch/e9loader_elf.cpp:401-410](), [src/e9patch/e9elf.cpp:566-623]()

### Refactoring Support

For dynamic binaries, the loader may need to restore original pages that were modified during patching:

```mermaid
graph TB
    subgraph "Binary Emission Phase"
        Original["Original pages<br/>(unmodified code)"]
        Modified["Modified pages<br/>(patched code)"]
        Refactor["Refactored pages<br/>(copy of modified)"]
        
        Original -->|"emitRefactoredPatch()"| Refactor
        Modified -->|"restore original"| Original
    end
    
    subgraph "Loader Phase"
        Map0["Level 0 mappings"]
        RefactorMap["Refactor mapping<br/>(type=E9_TYPE_REFACTOR)"]
        
        RefactorMap -->|"mmap() at runtime"| RestoredCode["Code executes<br/>from refactored copy"]
    end
    
    Refactor -.embedded in binary.-> RefactorMap
```

This allows the dynamic linker to load the original, unmodified code pages while the patched versions are mapped separately at runtime.

**Sources:** [src/e9patch/e9elf.cpp:266-327](), [src/e9patch/e9elf.cpp:610-621]()

---

## PE Loader Implementation

The PE loader (`e9loader_pe.cpp`) handles initialization for Windows binaries. Due to Windows kernel usage of extended registers, all Windows API calls must be wrapped with state preservation.

### PE Loader Entry Point

```mermaid
graph LR
    subgraph "Assembly Entry"
        EntryAsm["_entry"]
    end
    
    subgraph "C++ Implementation"
        LoaderC["e9loader()"]
    end
    
    subgraph "Initialization"
        PEB["Parse PEB structure"]
        GetFuncs["Resolve kernel32.dll functions"]
        OpenFile["Open binary file"]
        MapView["MapViewOfFileEx() trampolines"]
        SetupConfig["Setup e9_config_pe_s"]
    end
    
    EntryAsm -->|"call (PEB*, config)"| LoaderC
    LoaderC --> PEB
    PEB --> GetFuncs
    GetFuncs --> OpenFile
    OpenFile --> MapView
    MapView --> SetupConfig
    SetupConfig -->|"return"| OrigEntry["Original entry point"]
```

**Sources:** [src/e9patch/e9loader_pe.cpp:260-287](), [src/e9patch/e9loader_pe.cpp:459-646]()

### PE Initialization Sequence

```mermaid
sequenceDiagram
    participant Entry as Modified Entry/TLS Callback
    participant Loader as e9loader()
    participant PEB as Process Environment Block
    participant Kernel as kernel32.dll
    participant File as Binary File
    
    Entry->>Loader: call (peb, config)
    
    Note over Loader: Step 0: Check if already initialized
    alt Already initialized
        Loader-->>Entry: return original_entry
    end
    
    Note over Loader: Step 1: Parse PEB for DLLs
    Loader->>PEB: Walk InMemoryOrderModuleList
    Loader->>Loader: Find kernel32.dll, ntdll.dll, user32.dll
    
    Note over Loader: Step 2: Get critical functions
    Loader->>Kernel: e9get("GetProcAddress")
    Loader->>Kernel: GetProcAddress("AttachConsole")
    Loader->>Kernel: GetProcAddress("GetStdHandle")
    Loader->>Kernel: GetProcAddress("WriteConsoleA")
    
    Note over Loader: Step 3: Get loader functions
    Loader->>Kernel: GetProcAddress("CreateFileW")
    Loader->>Kernel: GetProcAddress("CreateFileMappingA")
    Loader->>Kernel: GetProcAddress("MapViewOfFileEx")
    Loader->>Kernel: GetProcAddress("CloseHandle")
    
    Note over Loader: Step 4: Load trampoline code
    Loader->>File: CreateFileW(self)
    Loader->>File: CreateFileMappingA()
    loop For each level 1 mapping
        Loader->>File: MapViewOfFileEx(addr, offset, size)
    end
    Loader->>File: CloseHandle()
    
    Note over Loader: Step 5: Setup platform-specific data
    Loader->>Loader: Populate e9_config_pe_s
    Loader->>Kernel: VirtualProtect(loader, PAGE_EXECUTE_READ)
    
    Loader-->>Entry: return original_entry
```

**Sources:** [src/e9patch/e9loader_pe.cpp:459-646]()

### Safe Call Wrapper

Windows kernel functions use extended CPU state (SSE, AVX registers), which must be preserved when calling from instrumented code:

```mermaid
graph TB
    subgraph "e9safe_call Wrapper"
        Entry["e9safe_call(func, ...)"]
        AlignStack["Align stack to 64 bytes"]
        SaveState["xsave extended state<br/>(x87, SSE, AVX, AVX512)"]
        CallFunc["call func(...)"]
        RestoreState["xrstor extended state"]
        Return["return result"]
        
        Entry --> AlignStack
        AlignStack --> SaveState
        SaveState --> CallFunc
        CallFunc --> RestoreState
        RestoreState --> Return
    end
```

The `e9safe_call()` function is implemented in assembly and uses the `xsave`/`xrstor` instructions to preserve up to 4KB of extended CPU state.

**Sources:** [src/e9patch/e9loader_pe.cpp:360-425]()

### Platform-Specific Configuration

The `e9_config_pe_s` structure provides function pointers for Windows API access:

```c
struct e9_config_pe_s {
    e9_safe_call_t safe_call;                  // Safe call wrapper
    e9_get_proc_address_t get_proc_address;    // GetProcAddress wrapper
    e9_nt_write_file_t nt_write_file;          // NtWriteFile wrapper
    e9_nt_read_file_t nt_read_file;            // NtReadFile wrapper
    intptr_t stdin_handle;                     // Standard input handle
    intptr_t stdout_handle;                    // Standard output handle
    intptr_t stderr_handle;                    // Standard error handle
    const void *ntdll;                         // ntdll.dll base address
    const void *kernel32;                      // kernel32.dll base address
    const void *user32;                        // user32.dll base address or NULL
};
```

Instrumentation code accesses these via the config pointer passed to trampolines.

**Sources:** [src/e9patch/e9loader.h:93-113](), [src/e9patch/e9loader_pe.cpp:616-634]()

---

## Trap Handling Mechanism

For the B0 tactic (trap instruction patching), the loader installs a `SIGILL` handler that performs binary search to locate the corresponding trampoline.

### Trap Handler Flow

```mermaid
sequenceDiagram
    participant Code as Executing Code
    participant Trap as int3/ud2 instruction
    participant Kernel as OS Kernel
    participant Handler as e9handler()
    participant Search as Binary Search
    participant Trampoline as Trampoline Code
    
    Code->>Trap: Execute trap instruction
    Trap->>Kernel: SIGILL signal
    Kernel->>Handler: Call handler(sig, info, ctx, config)
    
    Note over Handler: Extract %rip from context
    Handler->>Search: Binary search trap table
    Search->>Search: key = %rip - elf_base
    
    alt Trap found
        Search-->>Handler: Return trap index
        Handler->>Handler: trampoline = elf_base + traps[idx].trampoline
    else Trap not found
        Handler->>Handler: Try next handler (chaining)
        alt No next handler
            Handler->>Handler: Reset SIGILL to SIG_DFL
            Handler-->>Code: Return to %rip (will crash)
        end
    end
    
    Note over Handler: Restore CPU state
    Handler->>Handler: xrstor (restore extended state)
    Handler->>Handler: Restore GPRs from mcontext
    Handler->>Handler: Restore %rflags
    Handler->>Trampoline: jmp *trampoline (via %fs:0x40)
```

**Sources:** [src/e9patch/e9loader_elf.cpp:215-285]()

### Binary Search Implementation

The trap table is sorted by `rip` address, allowing efficient O(log n) lookup:

```c
int64_t lo = 0, hi = config->num_traps;
intptr_t key = rip - elf_base;
while (lo <= hi) {
    int64_t mid = (lo + hi) / 2;
    if (key < traps[mid].rip)
        hi = mid - 1;
    else if (key > traps[mid].rip)
        lo = mid + 1;
    else {
        idx = mid;
        break;
    }
}
```

**Sources:** [src/e9patch/e9loader_elf.cpp:224-241]()

### Handler Chaining

The loader supports multiple instrumented binaries in the same process by chaining handlers:

1. Allocate a scratch page below the loader
2. Store the previous SIGILL handler in `scratch->next`
3. If a trap is not found, call `scratch->next(sig, info, ctx)`

This allows multiple E9Patch-instrumented shared libraries to coexist.

**Sources:** [src/e9patch/e9loader_elf.cpp:159-172](), [src/e9patch/e9loader_elf.cpp:426-428]()

### Handler Protection

To prevent the instrumented program from overriding the SIGILL handler, the loader installs a seccomp filter:

```c
struct sock_filter filter[] = {
    BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
    BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, SYS_rt_sigaction, 0, 5),
    // ... check for SIGILL and backdoor flag ...
    BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ERRNO | ENOSYS),
    BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
};
```

The filter blocks `rt_sigaction(SIGILL, ...)` calls unless they use a backdoor flag (`E9_BACKDOOR = 0xe9e9e9e9`).

**Sources:** [src/e9patch/e9loader_elf.cpp:293-321]()

---

## Initialization and Finalization Functions

The loader supports custom initialization and finalization functions at multiple lifecycle points:

### Function Types

```mermaid
graph LR
    subgraph "Execution Timeline"
        Start([Program Start])
        PreInit["Pre-Init Functions"]
        LoadMaps["Map Memory"]
        Init["Init Functions"]
        PostInit["Post-Init Functions"]
        Main["Program Execution"]
        Fini["Fini Functions"]
        End([Program End])
        
        Start --> PreInit
        PreInit --> LoadMaps
        LoadMaps --> Init
        Init --> PostInit
        PostInit --> Main
        Main --> Fini
        Fini --> End
    end
    
    PreInit -.called before mmap.-> PreInit
    Init -.called after mmap.-> Init
    PostInit -.called after init.-> PostInit
    Fini -.called on exit.-> Fini
```

| Function Type | When Called | Signature | Use Case |
|---------------|-------------|-----------|----------|
| `preinit` | Before memory mapping | `void preinit(int argc, char **argv, char **envp, void *dynamic, void *config)` | Early setup |
| `init` | After memory mapping | `void init(int argc, char **argv, char **envp, void *dynamic, void *config)` | Standard initialization |
| `postinit` | After init functions | `void postinit(int argc, char **argv, char **envp, void *dynamic, void *config)` | Late initialization |
| `fini` | At program exit | `void fini(void *config)` | Cleanup |

**Sources:** [src/e9patch/e9loader_elf.cpp:354-361](), [src/e9patch/e9loader_elf.cpp:431-446](), [src/e9patch/e9loader_elf.cpp:461-466]()

### Function Storage

Initialization functions are stored in two formats:

1. **Relative offsets** (preinit/postinit): Stored as `uint32_t` offsets relative to the config structure. The actual code is embedded after the config.
2. **Addresses** (init/fini): Stored as `intptr_t` addresses that can be absolute or relative to the image base (using `E9_ABS_ADDR` flag).

**Sources:** [src/e9patch/e9elf.cpp:503-553]()

---

## Loader Embedding Process

The loader code is embedded into the patched binary during the emission phase:

### ELF Embedding

```mermaid
graph TB
    subgraph "emitElf() - Step 4"
        AlignPage["Align to page boundary"]
        WriteConfig["Write e9_config_s"]
        WriteElfConfig["Write e9_config_elf_s"]
        WritePreInit["Write preinit code"]
        WritePostInit["Write postinit code"]
        WriteInitAddrs["Write init addresses"]
        WriteFiniAddrs["Write fini addresses"]
        WriteTraps["Write trap table"]
        WriteEntry["Write entry point code:<br/>lea config(%rip), %rcx<br/>call e9init"]
        WriteFini["Write fini code:<br/>lea config(%rip), %rdi<br/>jmp e9fini"]
        WriteHandler["Write handler code:<br/>lea config(%rip), %rcx<br/>jmp e9handler"]
        EmbedLoader["Embed e9loader_elf_bin[]"]
        
        AlignPage --> WriteConfig
        WriteConfig --> WriteElfConfig
        WriteElfConfig --> WritePreInit
        WritePreInit --> WritePostInit
        WritePostInit --> WriteInitAddrs
        WriteInitAddrs --> WriteFiniAddrs
        WriteFiniAddrs --> WriteTraps
        WriteTraps --> WriteEntry
        WriteEntry --> WriteFini
        WriteFini --> WriteHandler
        WriteHandler --> EmbedLoader
    end
    
    subgraph "emitElf() - Step 5"
        ModifyEntry["Modify e_entry or DT_INIT"]
        ModifyFini["Modify DT_FINI (if needed)"]
        ModifyPhdr["Convert PT_NOTE to PT_LOAD"]
    end
    
    EmbedLoader --> ModifyEntry
    ModifyEntry --> ModifyFini
    ModifyFini --> ModifyPhdr
```

**Sources:** [src/e9patch/e9elf.cpp:482-713](), [src/e9patch/e9elf.cpp:754-779](), [src/e9patch/e9elf.cpp:781-812]()

### PE Embedding

```mermaid
graph TB
    subgraph "emitPE() - Loader Emission"
        AlignFile["Align to file alignment"]
        WriteConfig["Write e9_config_s"]
        WritePeConfig["Write e9_config_pe_s"]
        WriteMaps["Write mapping array"]
        WriteEntry["Write entry code:<br/>mov $1, %edx (DLL_PROCESS_ATTACH)<br/>lea config(%rip), %r9<br/>call e9loader"]
        EmbedLoader["Embed e9loader_pe_bin[]"]
        
        AlignFile --> WriteConfig
        WriteConfig --> WritePeConfig
        WritePeConfig --> WriteMaps
        WriteMaps --> WriteEntry
        WriteEntry --> EmbedLoader
    end
    
    subgraph "emitPE() - Header Update"
        CreateSection["Create .e9load section"]
        UpdateHeaders["Update PE headers:<br/>- SizeOfImage<br/>- NumberOfSections"]
        ModifyEntry["Modify AddressOfEntryPoint<br/>or TLS callbacks"]
    end
    
    EmbedLoader --> CreateSection
    CreateSection --> UpdateHeaders
    UpdateHeaders --> ModifyEntry
```

**Sources:** [src/e9patch/e9pe.cpp:302-393](), [src/e9patch/e9pe.cpp:395-417](), [src/e9patch/e9pe.cpp:348-368]()

---

## Platform-Specific Considerations

### Linux/ELF Specifics

1. **Entry Point Injection:**
   - **Executables (ET_EXEC/ET_DYN with MODE_ELF_EXE):** Modify `e_entry` in ELF header
   - **Shared Objects (ET_DYN with MODE_ELF_DSO):** Replace first entry in `DT_INIT_ARRAY` or `DT_INIT`

2. **TLS Handling:**
   - Check if Thread-Local Storage is initialized (`arch_prctl(ARCH_GET_FS)`)
   - If TLS is zero, allocate scratch page and initialize `%fs` register

3. **Binary Location:**
   - Executables: Use `/proc/self/exe` symbolic link
   - Shared objects: Use `/proc/self/map_files/ADDR-ADDR` to find specific mapping

4. **Intel CET Support:**
   - Disable `GNU_PROPERTY_X86_FEATURE_1_IBT` (Indirect Branch Tracking)
   - Disable `GNU_PROPERTY_X86_FEATURE_1_SHSTK` (Shadow Stack)

**Sources:** [src/e9patch/e9loader_elf.cpp:363-383](), [src/e9patch/e9loader_elf.cpp:386-399](), [src/e9patch/e9elf.cpp:464-471](), [src/e9patch/e9elf.cpp:752-779]()

### Windows/PE Specifics

1. **Entry Point Injection:**
   - **TLS Callbacks:** If binary has TLS callbacks, inject into first callback (executed before entry point)
   - **No TLS:** Modify `AddressOfEntryPoint` in optional header

2. **DLL Resolution:**
   - Parse Process Environment Block (PEB) to locate `kernel32.dll`, `ntdll.dll`, `user32.dll`
   - Manual implementation of `GetProcAddress` via export table binary search

3. **Extended State Preservation:**
   - All Windows API calls must use `e9safe_call()` wrapper
   - Preserve up to 0xe7 (x87, SSE, AVX, AVX512) with `xsave`/`xrstor`

4. **ASLR Handling:**
   - ASLR must be disabled (incompatible with static rewriting)
   - Clear `IMAGE_DLLCHARACTERISTICS_DYNAMIC_BASE` flag
   - Strip relocation directory

5. **File Mapping:**
   - Use `CreateFileW()` with binary path from PEB
   - Use `CreateFileMappingA()` and `MapViewOfFileEx()` instead of mmap

**Sources:** [src/e9patch/e9loader_pe.cpp:348-362](), [src/e9patch/e9loader_pe.cpp:360-425](), [src/e9patch/e9loader_pe.cpp:470-494](), [src/e9patch/e9pe.cpp:419-437](), [src/e9patch/e9pe.cpp:552-608]()

---

## Address Resolution

The loader uses a unified address representation where addresses can be relative to the image base or absolute:

```c
#define E9_ABS_ADDR  0x4000000000000000ll

static const void *e9addr(intptr_t addr, const uint8_t *elf_base) {
    if ((addr & E9_ABS_ADDR) != 0x0)
        return (const void *)(addr & ~E9_ABS_ADDR);  // Absolute
    else
        return (const void *)(elf_base + addr);       // Relative
}
```

This allows the loader to support both position-independent code (PIE/PIC) and absolute addressing.

**Sources:** [src/e9patch/e9loader_elf.cpp:326-332](), [src/e9patch/e9loader.h:36]()

---

## Common Utilities

Both loaders share common string formatting utilities for error reporting:

### Formatting Functions

| Function | Purpose |
|----------|---------|
| `e9write_str(char *str, const char *s)` | Copy string |
| `e9write_char(char *str, char c)` | Write single character |
| `e9write_hex(char *str, uint64_t x)` | Format hexadecimal number |
| `e9write_num(char *str, uint64_t x)` | Format decimal number |
| `e9write_format(char *str, const char *msg, va_list ap)` | Printf-style formatting |

These functions write to stack buffers without using libc, maintaining the zero-dependency principle.

**Sources:** [src/e9patch/e9loader.cpp:42-161]()

---

## Error Handling

### Linux Error Handling

```c
static NO_INLINE NO_RETURN void e9panic(const char *msg, ...) {
    char buf[BUFSIZ], *str = buf;
    str = e9write_str(str, "e9patch loader error: ");
    va_list ap;
    va_start(ap, msg);
    str = e9write_format(str, msg, ap);
    va_end(ap);
    str = e9write_char(str, '\n');
    
    size_t len = str - buf;
    e9syscall(SYS_write, STDERR_FILENO, buf, len);
    e9syscall(SYS_kill, 0, SIGABRT);
    while (true)
        asm volatile ("ud2");
}
```

**Sources:** [src/e9patch/e9loader_elf.cpp:113-128]()

### Windows Error Handling

```c
static inline void e9panic(void) {
    asm volatile (
        "mov $0x7, %ecx\n"  // FAST_FAIL_FATAL_APP_EXIT
        "int $0x29"         // __fast_fail
    );
    while (true)
        asm volatile ("ud2");
}
```

Windows uses the `__fast_fail` mechanism with `int 0x29`.

**Sources:** [src/e9patch/e9loader_pe.cpp:201-210]()

---

# Page: Instrumentation

# Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9compile.1](doc/e9compile.1)
- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [e9compile.sh](e9compile.sh)
- [examples/cov.c](examples/cov.c)
- [examples/state.c](examples/state.c)
- [examples/stdlib.c](examples/stdlib.c)
- [test/regtest/patch.cpp](test/regtest/patch.cpp)
- [test/regtest/qsort.exp](test/regtest/qsort.exp)
- [test/regtest/qsort.in](test/regtest/qsort.in)
- [test/regtest/stdio.exp](test/regtest/stdio.exp)
- [test/regtest/stdio.in](test/regtest/stdio.in)

</details>



Instrumentation in E9Patch refers to the process of inserting custom code into a binary at specific instruction locations. This allows monitoring, analysis, and modification of program behavior without requiring source code or dynamic instrumentation frameworks. E9Patch's instrumentation system is built around **call trampolines** that redirect execution to user-defined functions compiled with a specialized toolchain.

## Instrumentation Workflow

The complete instrumentation workflow involves four main stages:

**Workflow Diagram: From Source to Instrumented Binary**

```mermaid
flowchart TB
    subgraph "Stage 1: Write Instrumentation"
        A["User writes C/C++ code\n(e.g., examples/cov.c)"]
        B["Include examples/stdlib.c"]
        A --> B
    end
    
    subgraph "Stage 2: Compile with e9compile.sh"
        C["e9compile.sh script"]
        D["gcc with specific flags\n(-fno-stack-protector,\n-fpie, -nostdlib)"]
        E["Output: instrumentation binary\n(e.g., cov)"]
        C --> D --> E
    end
    
    subgraph "Stage 3: Apply with E9Tool"
        F["E9Tool frontend"]
        G["Match expression (-M)\nSelects instructions"]
        H["Patch expression (-P)\nSpecifies instrumentation"]
        I["Target binary"]
        J["JSON-RPC messages"]
        F --> G
        F --> H
        I --> F
        E --> F
        F --> J
    end
    
    subgraph "Stage 4: E9Patch Backend"
        K["E9Patch receives JSON-RPC"]
        L["Insert trampolines\nApply tactics"]
        M["Embed instrumentation binary"]
        N["Output: instrumented binary"]
        J --> K
        K --> L --> M --> N
    end
    
    B --> C
```

Sources: [e9compile.sh:1-144](), [doc/e9patch-programming-guide.md:49-127]()

## Call Trampolines Overview

Call trampolines are the mechanism that enables instrumentation. When an instruction matches the specified criteria, E9Patch redirects execution to a trampoline that:

1. Saves necessary CPU state (registers, flags)
2. Calls the instrumentation function (the `entry()` function)
3. Restores CPU state
4. Executes the original instruction
5. Returns to normal execution flow

The trampoline generation and state management are handled automatically by E9Tool when using the call trampoline syntax. Detailed information about call trampolines, including ABI handling and parameter passing, is covered in [page 5.1](#).

**Call Trampoline Execution Flow**

```mermaid
sequenceDiagram
    participant TB as "Target Binary\nExecution"
    participant TR as "Trampoline\n(generated by E9Patch)"
    participant ENTRY as "entry() function\n(user instrumentation)"
    participant STDLIB as "stdlib.c functions"
    
    TB->>TR: Reach patched instruction
    Note over TR: Save CPU state\n(rax, rcx, rdx, rbx,\nrsp, rbp, rsi, rdi,\nr8-r15, rflags)
    TR->>ENTRY: Call entry(addr, asm, ...)
    ENTRY->>STDLIB: fprintf(), malloc(), etc.
    STDLIB-->>ENTRY: Return
    ENTRY-->>TR: Return from entry()
    Note over TR: Restore CPU state
    Note over TR: Execute original instruction
    TR->>TB: Return to next instruction
```

Sources: [doc/e9patch-programming-guide.md:49-127](), [test/regtest/patch.cpp:1-50]()

## Key Components

### Instrumentation Code Structure

Instrumentation code is typically structured as C/C++ source files that define specific functions:

| Function | Purpose | Required |
|----------|---------|----------|
| `entry()` | Main instrumentation logic, called at each patched instruction | Yes |
| `init()` | Initialization, called once at program startup | Optional |
| `fini()` | Finalization, called once at program exit | Optional |

**Example Instrumentation Structure (from examples/cov.c)**

```mermaid
flowchart TB
    subgraph "Instrumentation Source File"
        A["#include examples/stdlib.c"]
        B["Global state variables\n(e.g., void *COV,\nmutex_t mutex)"]
        C["entry() function\n(called per instruction)"]
        D["init() function\n(startup initialization)"]
        E["fini() function\n(cleanup at exit)"]
        F["Helper functions"]
    end
    
    A --> B
    B --> C
    C --> F
    D --> B
    E --> B
    
    subgraph "Runtime Flow"
        G["Program starts"] --> D
        D --> H["Main execution"]
        H --> C
        C --> H
        H --> I["Program exits"]
        I --> E
    end
```

Sources: [examples/cov.c:118-215](), [examples/state.c:27-68]()

### Custom Standard Library (stdlib.c)

E9Patch provides [examples/stdlib.c](), a standalone C library replacement designed for instrumentation environments. Key design principles:

1. **State Isolation**: Maintains separate state from the target program's libc (separate `errno`, file streams, etc.)
2. **Clean ABI Compatibility**: Works without stack alignment or saved floating-point state
3. **No Dependencies**: Single-file inclusion, no external library dependencies
4. **Static Linking**: Only used functions are included in the final binary

The custom standard library is covered in detail in [page 5.2](#).

**stdlib.c Architecture**

```mermaid
flowchart LR
    subgraph "stdlib.c Components"
        A["System Calls\nsyscall(),\nSYS_read,\nSYS_write, etc."]
        B["I/O Functions\nfprintf(), fopen(),\nfread(), fwrite()"]
        C["Memory Management\nmalloc(), free(),\nrealloc()"]
        D["String Functions\nstrcmp(), strlen(),\nmemcpy()"]
        E["Synchronization\nmutex_t,\nmutex_lock(),\nmutex_unlock()"]
        F["Data Structures\ntsearch(), tfind(),\nqsort()"]
    end
    
    B --> A
    C --> A
    E --> A
    F --> C
    F --> D
    
    subgraph "Design Constraints"
        G["No libc dependency"]
        H["Clean ABI compatible"]
        I["Deadlock-resistant"]
    end
```

Sources: [examples/stdlib.c:31-85](), [examples/stdlib.c:1001-3968]()

### The e9compile.sh Toolchain

[e9compile.sh]() is a wrapper script around `gcc`/`g++` that ensures instrumentation code is compiled with the correct flags for E9Patch compatibility:

**Critical Compilation Flags**

| Flag | Purpose |
|------|---------|
| `-fno-stack-protector` | Disables stack canaries |
| `-fno-builtin` | Prevents builtin function substitution |
| `-fpie` | Position-independent code |
| `-nostdlib` | No standard library linking |
| `-mno-sse -mno-avx` | Disables SIMD instructions |
| `-fomit-frame-pointer` | Omits frame pointer |
| `-Wl,--entry=0x0` | No standard entry point |

The e9compile.sh toolchain is detailed in [page 5.3](#).

Sources: [e9compile.sh:66-89]()

## Using Instrumentation: Command-Line Syntax

Instrumentation is applied using E9Tool's `-M` (match) and `-P` (patch) options:

**Basic Syntax**
```bash
./e9tool -M <match-expression> -P <patch-expression> <target-binary>
```

**Common Match Expressions**

| Expression | Matches |
|------------|---------|
| `'asm=/j.*/'` | All jump instructions |
| `'asm=/call.*/'` | All call instructions |
| `'addr >= 0x401000'` | Instructions at or above address |
| `'true'` | All instructions |

**Patch Expression Syntax**

The patch expression specifies what instrumentation to apply:

```
entry(<parameters>)@<instrumentation-binary>
```

Where:
- `entry` is the function name in the instrumentation code
- `<parameters>` are values passed to the function (e.g., `addr`, `asm`, `state`)
- `@<instrumentation-binary>` is the compiled instrumentation file

**Example Commands**

```bash
# Print all jump instructions
./e9compile.sh examples/print.c
./e9tool -M 'asm=/j.*/' -P 'entry((static)addr,bytes,size,asm)@print' xterm

# Track coverage for calls and jumps
./e9compile.sh examples/cov.c
./e9tool --dump-all -M 'jmp or call' -P 'entry((static)BB,(static)next)@cov' xterm

# Print register state at specific address
./e9compile.sh examples/state.c
./e9tool -M 'addr == 0x401234' -P 'entry(state,asm)@state' xterm
```

**Parameter Types**

```mermaid
flowchart TB
    subgraph "Available Parameters"
        A["Static Parameters\n(computed at patch time)"]
        B["Dynamic Parameters\n(computed at runtime)"]
    end
    
    subgraph "Static Examples"
        C["addr - instruction address"]
        D["size - instruction size"]
        E["BB - basic block address"]
        F["asm - assembly string"]
    end
    
    subgraph "Dynamic Examples"
        G["state - CPU state"]
        H["%rax, %rcx, etc. - register values"]
        I["bytes - instruction bytes"]
    end
    
    A --> C & D & E & F
    B --> G & H & I
    
    subgraph "Usage in Patch Expression"
        J["(static)addr - force static\n'addr' - force dynamic"]
    end
```

Sources: [doc/e9patch-programming-guide.md:88-123]()

## Example Instrumentations

E9Patch includes several example instrumentation implementations that demonstrate common use cases:

| Example | File | Description |
|---------|------|-------------|
| Print | print.c | Prints instruction information (address, bytes, assembly) |
| State | state.c | Prints processor register state |
| Count | count.c | Counts instructions and reports periodically |
| Coverage | cov.c | Reports edge coverage information |
| Limit | limit.c | Limits execution of specific instructions |
| Delay | delay.c | Adds configurable delays to instructions |
| Hello | hello.c | Simple "Hello World" example |
| Trap | trap.c | Causes a trap (int3) for matching instructions |
| NOP | nop.c | Empty instrumentation (does nothing) |

### Basic Example: Print Instrumentation

The `print.c` example demonstrates how to print information about instructions:

```mermaid
flowchart LR
    A["Target Instruction"] --> B["Print Instrumentation"]
    B --> C["Output to stderr"]
    
    subgraph "Information Printed"
        D["Instruction Address"]
        E["Machine Code Bytes"]
        F["Assembly Representation"]
    end
    
    B --> D & E & F
```

Usage:
```
$ e9compile print.c
$ e9tool -M jmp -P 'entry((static)addr,bytes,size,asm)@print' target_binary
$ ./a.out
```

Sources: [examples/print.c:1-61]()

### Advanced Example: Coverage Instrumentation

The `cov.c` example implements edge coverage tracking for program analysis:

```mermaid
flowchart TD
    A["Program Control Flow"] --> B["Coverage Instrumentation"]
    B --> C["Edge Counter"]
    C --> D["CSV Output File\n(a.out.COV.csv)"]
    
    subgraph "Edge Tracking"
        E["From Basic Block"]
        F["To Basic Block"]
        G["Count (Edge Frequency)"]
    end
    
    C --> E & F & G
```

Usage:
```
$ e9compile cov.c
$ e9tool --dump-all -M "jmp or call" -P 'entry((static)BB,(static)next)@cov' target_binary
$ ./a.out
```

Sources: [examples/cov.c:1-216]()

## Plugin System

For more advanced instrumentation needs, E9Patch provides a plugin system that allows you to extend E9Tool's functionality. Plugins are implemented as shared libraries that can be loaded by E9Tool.

```mermaid
flowchart TD
    subgraph "Plugin System Architecture"
        A["Plugin Source Code"] --> B["Compiled Plugin (.so)"]
        B --> C["E9Tool"]
        C --> D["Instrumented Binary"]
    end
    
    subgraph "Plugin Interface Functions"
        E["e9_plugin_init()"]
        F["e9_plugin_match()"]
        G["e9_plugin_code()"]
        H["e9_plugin_data()"]
        I["e9_plugin_patch()"]
    end
    
    B --> E & F & G & H & I
```

To create a plugin:

1. Implement the required interface functions
2. Compile the plugin as a shared object
3. Use the plugin with E9Tool via the `plugin(name)` syntax

Example usage:
```
$ g++ -std=c++11 -fPIC -shared -o example.so example.cpp -I src/e9tool/
$ ./e9tool -M 'plugin(example).match()' -P 'plugin(example).patch()' program
```

Sources: [examples/plugins/example.cpp:1-256](), [src/e9tool/e9plugin.h:1-79]()

## Instrumentation Parameters and Entry Points

Most instrumentation examples provide an `entry()` function that serves as the main entry point for the instrumentation code. The parameters passed to this function depend on the specific instrumentation and are specified in the patching expression.

Common parameter patterns include:

| Parameter | Description |
|-----------|-------------|
| `addr` | Address of the instrumented instruction |
| `bytes` | Machine code bytes of the instruction |
| `size` | Size of the instruction in bytes |
| `asm` | Assembly representation of the instruction |
| `state` | Current processor state (registers) |
| `BB` | Basic block containing the instruction |
| `next` | Address of the next instruction |

Example patching expressions:
```
-P 'entry((static)addr,bytes,size,asm)@print'
-P 'entry(state,asm)@state'
-P 'entry((static)BB,(static)next)@cov'
```

The `(static)` qualifier indicates that the parameter's value is determined statically at instrumentation time rather than dynamically at runtime.

Sources: [examples/print.c:24-51](), [examples/state.c:27-60](), [examples/cov.c:118-141]()

## Initialization and Finalization

Instrumentation code can include optional `init()` and `fini()` functions:

- `init()`: Called once when the instrumented program starts
- `fini()`: Called once when the program exits normally

These functions can be used to set up initial state, configure logging, or perform cleanup operations.

```mermaid
sequenceDiagram
    participant T as "Target Program"
    participant I as "Instrumentation"
    
    Note over T: Program Start
    T->>I: Call init()
    Note over I: Initialize state
    
    loop During Execution
        T->>I: Call entry() at instrumented points
    end
    
    Note over T: Program Exit
    T->>I: Call fini()
    Note over I: Perform cleanup
    Note over T: Program Terminates
```

Sources: [examples/cov.c:146-191](), [examples/cov.c:196-214](), [examples/count.c:41-48]()

## Performance Considerations

When designing instrumentation, keep these performance considerations in mind:

1. **Frequency**: Instrumenting frequently executed instructions can significantly slow down the target program
2. **Complexity**: Complex instrumentation code takes longer to execute and has a greater impact on performance
3. **I/O Operations**: File and console I/O in instrumentation code can cause significant slowdowns
4. **Synchronization**: Thread synchronization (e.g., mutex locks) can affect performance in multi-threaded programs

For performance-sensitive applications, consider:
- Using sampling instead of instrumenting every instruction
- Buffering output and writing it in batches
- Minimizing the complexity of instrumentation code
- Using the `count.c` example to measure the impact of instrumentation

Sources: [examples/count.c:1-50](), [examples/delay.c:1-32]()

## Troubleshooting

Common issues with instrumentation include:

1. **Segmentation faults**: Often caused by accessing invalid memory in instrumentation code
2. **Deadlocks**: Can occur if instrumentation code uses locks that conflict with the target program
3. **Changed behavior**: The target program behaves differently when instrumented

To troubleshoot:
- Start with simple instrumentation like `print.c` to verify basic functionality
- Use the `state.c` instrumentation to examine the processor state at the point of failure
- Check for race conditions and deadlocks in multi-threaded programs
- Verify that the instrumentation code is not modifying state needed by the target program

Sources: [examples/stdlib.c:42-85](), [examples/state.c:1-70]()

---

# Page: Call Trampolines

# Call Trampolines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9compile.1](doc/e9compile.1)
- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [e9compile.sh](e9compile.sh)
- [examples/cov.c](examples/cov.c)
- [examples/state.c](examples/state.c)
- [examples/stdlib.c](examples/stdlib.c)
- [test/regtest/patch.cpp](test/regtest/patch.cpp)
- [test/regtest/qsort.exp](test/regtest/qsort.exp)
- [test/regtest/qsort.in](test/regtest/qsort.in)
- [test/regtest/stdio.exp](test/regtest/stdio.exp)
- [test/regtest/stdio.in](test/regtest/stdio.in)

</details>



Call trampolines are E9Patch's mechanism for instrumenting binaries by calling user-defined functions written in C, C++, or assembly. When E9Tool patches an instruction with a call trampoline, it generates a trampoline template that:

1. Saves CPU state (registers, flags, extended state)
2. Calls the user-defined function (the "entry point")
3. Restores CPU state
4. Executes the original instruction
5. Returns control flow to the next instruction

This abstraction hides the complexity of ABI handling, state preservation, and instruction relocation, allowing instrumentation to be written as ordinary functions.

Sources: [doc/e9patch-programming-guide.md:49-127](), [examples/stdlib.c:34-85]()

## Trampoline Execution Flow

When a patched instruction is executed, control transfers to a generated trampoline. The trampoline structure depends on the ABI selected (clean, standard, or naked), but follows this general pattern:

**Trampoline Execution Sequence**
```mermaid
sequenceDiagram
    participant OrigCode as "Original Code"
    participant Trampoline as "Generated Trampoline"
    participant UserFunc as "entry() Function"
    participant StdLib as "stdlib.c Functions"
    
    OrigCode->>Trampoline: Jump to trampoline
    Note over Trampoline: Save CPU state<br/>(clean ABI: minimal<br/>standard ABI: full)
    Trampoline->>UserFunc: Call entry(args...)
    UserFunc->>StdLib: fprintf(), malloc(), etc.
    StdLib-->>UserFunc: Return
    UserFunc-->>Trampoline: Return
    Note over Trampoline: Restore CPU state
    Note over Trampoline: Execute $instr<br/>(relocated original instruction)
    Trampoline->>OrigCode: Jump to next instruction ($break)
```

Sources: [doc/e9patch-programming-guide.md:49-127](), [doc/e9patch-programming-guide.md:320-370]()

The trampoline is constructed from a template sent via the `"trampoline"` JSON-RPC message. E9Tool generates this template using builtin macros like `$instr` (relocated instruction) and `$BREAK` (return jump), along with user-specified metadata for function arguments.

Sources: [doc/e9patch-programming-guide.md:207-375]()

## Compilation Toolchain

**Call Trampoline Build Process**
```mermaid
flowchart LR
    subgraph "Source Code"
        UserC["user.c<br/>#include stdlib.c<br/>void entry(...)"]
        StdLibC["examples/stdlib.c<br/>Custom libc replacement"]
    end
    
    subgraph "e9compile.sh"
        GCC1["gcc -fno-stack-protector<br/>-fpie -msoft-float<br/>-fno-exceptions"]
        GCC2["gcc -pie -nostdlib<br/>-Wl,--entry=0x0<br/>-Wl,--export-dynamic"]
    end
    
    subgraph "Output"
        ObjFile["user.o"]
        PatchBin["user (ELF binary)"]
    end
    
    UserC --> GCC1
    StdLibC --> GCC1
    GCC1 --> ObjFile
    ObjFile --> GCC2
    GCC2 --> PatchBin
    
    PatchBin --> E9Tool["E9Tool reads<br/>user binary"]
    E9Tool --> JSON["Sends 'reserve' message<br/>with ELF bytes"]
```

Sources: [e9compile.sh:1-144]()

The [e9compile.sh:1-144]() script compiles instrumentation code with specific flags:

| Flag | Purpose |
|------|---------|
| `-fno-stack-protector` | Disable stack canaries (incompatible with clean ABI) |
| `-fno-builtin` | Prevent compiler from using builtin functions |
| `-fpie` | Generate position-independent code |
| `-msoft-float` | Disable floating-point instructions |
| `-mno-mmx -mno-sse -mno-avx*` | Disable SIMD instructions to avoid extended state |
| `-nostdlib` | Don't link against system libc |
| `-Wl,--entry=0x0` | Set entry point to 0 (not executed as standalone) |
| `-Wl,--export-dynamic` | Export all symbols for E9Tool to find `entry()` |

The script validates the output to ensure no relocations exist [e9compile.sh:101-123]() and warns about SIMD instructions [e9compile.sh:125-141](), which would require extended state handling.

Sources: [e9compile.sh:66-90]()

### stdlib.c Integration

Instrumentation code includes [examples/stdlib.c:1-85]() to access system calls, I/O, memory allocation, and other utilities without linking against glibc:

```c
#include "stdlib.c"

void entry(void) {
    fprintf(stderr, "Hello from instrumentation\n");
}
```

Key characteristics of `stdlib.c`:
- All functions are `static` and unused ones are eliminated [examples/stdlib.c:40-42]()
- Maintains separate state from target binary's libc [examples/stdlib.c:46-49]()
- Direct system call wrappers (`SYS_write`, `SYS_read`, etc.) [examples/stdlib.c:107-432]()
- No initialization required; can be called from anywhere [examples/stdlib.c:71-72]()

Sources: [examples/stdlib.c:34-85]()

## Entry Function Signatures

The `entry()` function in instrumentation code can declare parameters that E9Tool will automatically populate from instruction metadata. E9Tool analyzes the function signature and generates trampoline code to pass the requested values.

**Supported Parameter Types**

| Type | Description | Example |
|------|-------------|---------|
| `const void *` | Instruction address | `const void *addr` |
| `const char *` | Assembly string | `const char *asm` |
| `const uint8_t *` | Instruction bytes | `const uint8_t *bytes` |
| `size_t` | Instruction size | `size_t size` |
| `const struct STATE *` | CPU state structure | `const struct STATE *state` |
| `intptr_t` | Register values | `intptr_t rax` (from `%rax`) |
| Integer types | Immediate values | `int32_t imm` |

Sources: [test/regtest/patch.cpp:18-245]()

The `STATE` structure is defined in [examples/stdlib.c]() and provides access to all general-purpose registers and flags:

```c
struct STATE {
    intptr_t rax, rbx, rcx, rdx;
    intptr_t rsi, rdi, rbp, rsp;
    intptr_t r8, r9, r10, r11, r12, r13, r14, r15;
    intptr_t rip;
    uint64_t rflags;
    uint16_t flags;  // Compact flags representation
};
```

Sources: [test/regtest/patch.cpp:175-176]()

### Lifecycle Functions

Besides `entry()`, instrumentation can define:

- `void init(int argc, char **argv, char **envp)`: Called before program starts [examples/cov.c:146-191]()
- `void fini(void)`: Called during normal program exit [examples/cov.c:196-214]()

These are registered via E9Tool's `"reserve"` message with `"init"` and `"fini"` parameters.

Sources: [examples/cov.c:146-214]()

## E9Tool Invocation

To apply call trampolines, use E9Tool's `-P` option with the syntax:

```bash
e9tool -M 'match-expr' -P 'entry(arg1,arg2,...)@binary' target
```

**E9Tool Call Trampoline Workflow**
```mermaid
flowchart TD
    Start["e9tool invoked"] --> ParseArgs["Parse -M and -P options"]
    ParseArgs --> LoadBinary["Load and disassemble target"]
    ParseArgs --> LoadInstr["Load instrumentation binary"]
    LoadInstr --> FindEntry["Find entry() symbol in .symtab"]
    FindEntry --> ParseSig["Parse function signature<br/>from DWARF .debug_info"]
    
    LoadBinary --> MatchInstrs["Evaluate match expression<br/>for each instruction"]
    MatchInstrs --> GenMetadata["Generate metadata for<br/>matched instructions"]
    
    ParseSig --> GenTrampoline["Generate trampoline template<br/>with argument setup code"]
    GenMetadata --> GenTrampoline
    
    GenTrampoline --> SendReserve["Send 'reserve' message<br/>with instrumentation binary"]
    SendReserve --> SendTrampoline["Send 'trampoline' message<br/>with template"]
    SendTrampoline --> SendPatches["Send 'patch' messages<br/>(reverse order)"]
    SendPatches --> SendEmit["Send 'emit' message"]
    SendEmit --> Done["Patched binary created"]
```

Sources: [doc/e9patch-programming-guide.md:88-123]()

### Argument Specification

Arguments in the patch expression map to entry function parameters:

```bash
# Pass instruction address and assembly string
-P 'entry(addr,asm)@print'

# Pass static values (computed once, not per-call)
-P 'entry((static)addr,(static)size)@inst_info'

# Pass register values
-P 'entry(%rax,%rbx)@reg_values'

# Pass CPU state
-P 'entry(state)@state_dump'
```

The `(static)` prefix indicates the value should be embedded in the trampoline as a constant rather than computed at runtime, improving performance for values that don't change per-call.

Sources: [doc/e9patch-programming-guide.md:94-109]()

## ABI Handling

Call trampolines support three ABIs that control how CPU state is preserved:

**ABI Comparison**

| ABI | CPU State Saved | Performance | Use Case |
|-----|----------------|-------------|----------|
| `clean` (default) | Caller-saved only (rax, rcx, rdx, rsi, rdi, r8-r11, rflags) | Fast | Most instrumentation |
| `standard` | All GPRs, rflags | Slower | State modification |
| `naked` | None (manual) | Fastest | Expert use |

Sources: [doc/e9patch-programming-guide.md:320-370]()

The clean ABI assumes the callee-saved registers (rbx, rbp, r12-r15) and the stack are preserved by the entry function, following standard x86-64 calling conventions. This is sufficient for most instrumentation that doesn't modify registers.

The standard ABI saves all registers, allowing the entry function to read and modify any register via the `STATE` structure. Used when the instrumentation needs to:
- Inspect or modify callee-saved registers
- Change the instruction pointer (`rip`)
- Alter the stack pointer (`rsp`)

The naked ABI provides no automatic state saving. The entry function must be written in assembly and manually preserve any registers it uses. Used for minimal overhead instrumentation.

Sources: [examples/stdlib.c:51-55]()

### State Modification Example

With the standard ABI, entry functions can modify the `STATE` structure to alter program execution:

```c
// test/regtest/patch.cpp example
void zero(void *state_0, const char *_asm)
{
    STATE *state = (STATE *)state_0;
    state->rax = state->rcx = state->rdx = 0x0;
    // ... zero other registers
}
```

Modifications take effect when the trampoline returns, affecting subsequent execution.

Sources: [test/regtest/patch.cpp:172-180]()

## Metadata Generation

E9Tool generates metadata for each patched instruction to populate function arguments. This metadata is sent via the `"patch"` message's `"metadata"` field.

**Metadata Generation Process**
```mermaid
flowchart TD
    Instr["Matched Instruction"] --> Extract["Extract properties:<br/>addr, size, bytes, asm"]
    Extract --> EvalArgs["Evaluate arguments<br/>in patch expression"]
    
    EvalArgs --> CheckStatic{"Static argument?"}
    CheckStatic -->|Yes| EmbedConst["Embed as int32/int64<br/>in template"]
    CheckStatic -->|No| GenCode["Generate code to<br/>load value at runtime"]
    
    EmbedConst --> BuildMetadata["Build metadata map:<br/>$name → value/template"]
    GenCode --> BuildMetadata
    
    BuildMetadata --> SendPatch["Send 'patch' message<br/>with metadata"]
```

Sources: [doc/e9patch-programming-guide.md:508-522]()

### Metadata Examples

For a patch expression `entry(addr,asm,(static)size)@print`:

```json
{
  "method": "patch",
  "params": {
    "trampoline": "$print",
    "metadata": {
      "$addr": ["lea", ".Linstr(%rip),%rdi"],
      "$asm": [".LasmStr", {"string": "jmp 0x406ac0\n"}],
      "$size": {"int32": 5}
    },
    "offset": 338996
  }
}
```

The `$addr` macro expands to code that loads the instruction address, `$asm` points to a string embedded in the trampoline, and `$size` is a constant integer.

Sources: [doc/e9patch-programming-guide.md:508-522]()

## Example Instrumentations

### Instruction Counter

Minimal instrumentation that counts executed instructions:

```c
#include "stdlib.c"

static unsigned long counter = 0;

void entry(void) {
    counter++;
}
```

Compilation and usage:
```bash
./e9compile.sh counter.c
./e9tool -M 'true' -P 'entry()@counter' target
```

For every matched instruction, `entry()` is called with the clean ABI (minimal state saving).

Sources: [doc/e9patch-programming-guide.md:64-118]()

### Edge Coverage Tracker

The [examples/cov.c:1-216]() example tracks control flow edges using a binary search tree:

```c
typedef struct {
    const uintptr_t from;
    const uintptr_t to;
    size_t count;
} ENTRY;

void *COV = NULL;  // Tree root
mutex_t mutex = MUTEX_INITIALIZER;

void entry(const void *bb, const void *next) {
    uintptr_t to = bb_lookup((uintptr_t)next);
    uintptr_t from = (uintptr_t)bb;
    ENTRY key = {from, to, 0};
    
    mutex_lock(&mutex);
    ENTRY *entry = tfind(&key, &COV, compare);
    if (entry == NULL) {
        entry = malloc(sizeof(ENTRY));
        memcpy(entry, &key, sizeof(ENTRY));
        tsearch(entry, &COV, compare);
    }
    entry->count++;
    mutex_unlock(&mutex);
}
```

Usage:
```bash
./e9compile.sh cov.c
./e9tool --dump-all -M 'jmp or call' \
  -P 'entry((static)BB,(static)next)@cov' target
```

The `init()` function reads the `.BBs.csv` file to map addresses to basic blocks, and `fini()` writes the coverage data to `.COV.csv`.

Sources: [examples/cov.c:40-214]()

### CPU State Inspection

The [examples/state.c:1-70]() example prints register values using the standard ABI:

```c
void entry(const struct STATE *state, const char *_asm) {
    mutex_lock(&mutex);
    fprintf(stderr, "%.16lx: %s\n", state->rip, _asm);
    fprintf(stderr, "\t%%rax = 0x%.16lx (%ld)\n", 
            state->rax, state->rax);
    // ... print all registers
    fprintf(stderr, "\t%%rflags = %c%c%c%c%c\n",
            (state->rflags & SF? 'S': '-'),
            (state->rflags & ZF? 'Z': '-'),
            // ... other flags
    mutex_unlock(&mutex);
}
```

Sources: [examples/state.c:27-60]()

### Register Modification

From [test/regtest/patch.cpp:172-191](), examples that modify CPU state:

```c
void zero_flags(uint16_t *flags, const char *_asm) {
    *flags = 0x0;  // Clear all flags
}

void rotate(void *state_0, const char *_asm) {
    STATE *state = (STATE *)state_0;
    int64_t tmp = state->rax;
    state->rax = state->rcx;
    state->rcx = state->rdx;
    // ... rotate all registers
    state->r15 = tmp;
}
```

These require the standard ABI to ensure all registers are saved and modifications are applied.

Sources: [test/regtest/patch.cpp:172-191](), [test/regtest/patch.cpp:363-387]()

## Best Practices and Limitations

### When to Use Call Trampolines

Call trampolines are best suited for:

- Quick prototyping and experimentation
- Simple instrumentation needs where performance is not critical
- Cases where ease of implementation is more important than efficiency

For more performance-critical or complex instrumentation needs, consider using the [E9Tool Plugin API](#3.5) or [E9Patch JSON-RPC Interface](#4.1).

Sources: [doc/e9patch-programming-guide.md:14-25]()

### Performance Considerations

Call trampolines introduce overhead in several ways:

1. CPU state saving and restoring for every instrumentation call
2. Function call overhead 
3. Potentially disruptive memory access patterns

For instrumentation that needs to be applied to frequently executed code paths, consider using more low-level approaches for better performance.

Sources: [doc/e9patch-programming-guide.md:21-25]()

### Thread Safety

If your instrumentation needs to be thread-safe, you should use mutexes from stdlib.c to protect shared resources:

```c
static mutex_t mutex = MUTEX_INITIALIZER;

void entry(void)
{
    if (mutex_lock(&mutex) < 0)
        return;
    
    // Thread-safe code here
    
    mutex_unlock(&mutex);
}
```

Sources: [examples/print.c:27-50](), [examples/state.c:29-59]()

## Conclusion

Call trampolines provide a high-level, easy-to-use mechanism for binary instrumentation with E9Patch. By abstracting away the complexities of binary rewriting and state management, they allow developers to focus on the instrumentation logic rather than low-level details. While they may not be the most efficient solution for all cases, they offer a quick and straightforward path to implementing binary instrumentation for a wide range of applications.

---

# Page: Custom Standard Library

# Custom Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9compile.1](doc/e9compile.1)
- [e9compile.sh](e9compile.sh)
- [examples/cov.c](examples/cov.c)
- [examples/state.c](examples/state.c)
- [examples/stdlib.c](examples/stdlib.c)
- [test/regtest/patch.cpp](test/regtest/patch.cpp)
- [test/regtest/qsort.exp](test/regtest/qsort.exp)
- [test/regtest/qsort.in](test/regtest/qsort.in)
- [test/regtest/stdio.exp](test/regtest/stdio.exp)
- [test/regtest/stdio.in](test/regtest/stdio.in)

</details>



This page documents E9Patch's custom standard library implementation (`stdlib.c`), a specialized no-libc runtime designed for call instrumentation. For information about how to compile instrumentation code using this library, see [E9Compile Toolchain](#5.3). For details on writing call trampolines that use this library, see [Call Trampolines](#5.1).

## Purpose and Design Rationale

The custom standard library is a single-file C/C++ standard library replacement that enables instrumentation code to execute without dependencies on the target binary's libc. This separation is critical for maintaining **transparency** — ensuring instrumentation does not interfere with the program's behavior.

### Why Not Use Standard Libc?

[examples/stdlib.c:43-85]() explains three fundamental problems with using standard libc:

1. **State Pollution**: Standard libc maintains internal state (errno, file streams, malloc heap) that would be shared with and potentially corrupted by the instrumented program
2. **ABI Incompatibility**: Standard library functions assume the SYSV ABI (aligned stack, saved floating point state), but E9Patch's "clean ABI" does not preserve these invariants
3. **Hostile Environment**: Instrumentation can be invoked at any point, including during libc operations, leading to deadlocks (e.g., acquiring a lock already held by the interrupted code)

```mermaid
graph TB
    subgraph "Target Program Space"
        TargetCode["Target Program Code"]
        TargetLibc["Target Program libc"]
        TargetErrno["errno (target)"]
        TargetHeap["malloc heap (target)"]
        TargetFiles["FILE* streams (target)"]
    end
    
    subgraph "Instrumentation Space"
        InstrCode["Instrumentation Code"]
        CustomStdlib["Custom stdlib.c"]
        CustomErrno["errno (instrumentation)"]
        CustomHeap["malloc heap (instrumentation)"]
        CustomFiles["FILE* streams (instrumentation)"]
    end
    
    subgraph "Kernel Space"
        Syscalls["System Calls"]
        FD["File Descriptors<br/>(shared)"]
    end
    
    TargetCode -->|"calls"| TargetLibc
    TargetLibc -->|"modifies"| TargetErrno
    TargetLibc -->|"manages"| TargetHeap
    TargetLibc -->|"operates on"| TargetFiles
    TargetLibc -->|"syscall"| Syscalls
    
    InstrCode -->|"calls"| CustomStdlib
    CustomStdlib -->|"modifies"| CustomErrno
    CustomStdlib -->|"manages"| CustomHeap
    CustomStdlib -->|"operates on"| CustomFiles
    CustomStdlib -->|"syscall"| Syscalls
    
    TargetFiles -.->|"uses"| FD
    CustomFiles -.->|"uses"| FD
    
    TargetLibc x-.-x|"NEVER MIX"| CustomStdlib
```

**Diagram: State Isolation Architecture**

Sources: [examples/stdlib.c:43-85]()

## Single-File Design

The custom standard library is implemented as a single header file that contains both declarations and static function definitions.

### Usage Pattern

Instrumentation code includes the entire library as follows:

```c
#include "stdlib.c"
```

[examples/cov.c:31](), [examples/state.c:14](), [test/regtest/patch.cpp:5]()

The functions are defined as `static`, allowing the compiler to eliminate unused functions through dead code elimination, keeping the final binary size minimal.

Sources: [examples/stdlib.c:34-41](), [examples/stdlib.c:66-69]()

## Provided Headers and Definitions

The library defines system call numbers, error codes, signals, types, and structures without depending on GLibc headers.

```mermaid
graph LR
    subgraph "Compiler-Provided Headers ONLY"
        StdArg["stdarg.h / cstdarg"]
        StdBool["stdbool.h / cstdbool"]
        StdDef["stddef.h / cstddef"]
        StdInt["stdint.h / cstdint"]
    end
    
    subgraph "stdlib.c Definitions"
        Syscalls["System Call Numbers<br/>SYS_read, SYS_write, etc.<br/>(lines 107-432)"]
        Errno["Error Codes<br/>EPERM, ENOENT, etc.<br/>(lines 434-567)"]
        Signals["Signal Numbers<br/>SIGHUP, SIGINT, etc.<br/>(lines 569-604)"]
        Types["Type Definitions<br/>mode_t, ssize_t, pid_t, etc.<br/>(lines 606-615)"]
        Structs["Structure Definitions<br/>stat, timeval, sockaddr, etc.<br/>(lines 713-994)"]
    end
    
    subgraph "Application Code"
        UserInstr["Instrumentation<br/>Functions"]
    end
    
    StdArg --> Syscalls
    StdBool --> Syscalls
    StdDef --> Syscalls
    StdInt --> Syscalls
    
    Syscalls --> UserInstr
    Errno --> UserInstr
    Signals --> UserInstr
    Types --> UserInstr
    Structs --> UserInstr
```

**Diagram: Dependency Structure**

Sources: [examples/stdlib.c:87-101](), [examples/stdlib.c:107-432](), [examples/stdlib.c:434-567](), [examples/stdlib.c:569-994]()

## Functional Categories

The custom stdlib provides comprehensive functionality organized into several categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **System Calls** | `syscall()` | Raw system call interface |
| **File I/O** | `open()`, `close()`, `read()`, `write()`, `lseek()`, `stat()`, `fstat()` | Low-level file operations |
| **Stream I/O** | `fopen()`, `fclose()`, `fread()`, `fwrite()`, `fprintf()`, `fscanf()`, `fgets()`, `fputs()` | Buffered FILE* operations |
| **Memory Management** | `malloc()`, `calloc()`, `realloc()`, `free()`, `mmap()`, `munmap()` | Dynamic memory allocation |
| **String Operations** | `strlen()`, `strcmp()`, `strcpy()`, `strcat()`, `memcpy()`, `memset()`, `memcmp()` | String and memory manipulation |
| **Formatted I/O** | `printf()`, `fprintf()`, `sprintf()`, `snprintf()`, `scanf()`, `fscanf()`, `sscanf()` | Format-based input/output |
| **String Conversion** | `atoi()`, `atol()`, `strtol()`, `strtoll()` | String to integer conversion |
| **Character Classification** | `isdigit()`, `isalpha()`, `isspace()`, `toupper()`, `tolower()` | Character testing and conversion |
| **Synchronization** | `mutex_lock()`, `mutex_unlock()`, `MUTEX_INITIALIZER` | Thread-safe critical sections |
| **Data Structures** | `tsearch()`, `tfind()`, `tdelete()`, `twalk()`, `tdestroy()`, `qsort()` | Tree operations and sorting |
| **Process Control** | `exit()`, `abort()`, `getpid()`, `fork()`, `execve()` | Process management |
| **Error Handling** | `errno`, `strerror()`, `perror()` | Error reporting |

### System Call Interface

All higher-level functions ultimately invoke the kernel through the `syscall()` function:

```mermaid
graph TB
    subgraph "Application Layer"
        fprintf["fprintf()"]
        fopen["fopen()"]
        malloc["malloc()"]
        strlen["strlen()"]
    end
    
    subgraph "Stream Layer"
        fwrite["fwrite()"]
        fread["fread()"]
        fflush["fflush()"]
    end
    
    subgraph "Low-Level Layer"
        write["write()"]
        read["read()"]
        open["open()"]
        close["close()"]
        mmap["mmap()"]
        brk["brk()"]
    end
    
    subgraph "Kernel Interface"
        syscall["syscall(callno, ...)"]
    end
    
    subgraph "Linux Kernel"
        SysWrite["SYS_write = 1"]
        SysRead["SYS_read = 0"]
        SysOpen["SYS_open = 2"]
        SysMmap["SYS_mmap = 9"]
        SysBrk["SYS_brk = 12"]
    end
    
    fprintf --> fwrite
    fopen --> open
    malloc --> brk
    malloc --> mmap
    strlen -.->|"no syscall"| strlen
    
    fwrite --> write
    fread --> read
    fflush --> write
    
    write --> syscall
    read --> syscall
    open --> syscall
    close --> syscall
    mmap --> syscall
    brk --> syscall
    
    syscall --> SysWrite
    syscall --> SysRead
    syscall --> SysOpen
    syscall --> SysMmap
    syscall --> SysBrk
```

**Diagram: Function Call Hierarchy**

The `syscall()` function uses inline assembly to invoke system calls directly, bypassing any libc wrapper.

Sources: [examples/stdlib.c:1001](), [examples/stdlib.c:107-432]()

## Stream I/O Implementation

The FILE* implementation maintains a completely separate stream state from the target program's libc:

```mermaid
graph TB
    subgraph "FILE Structure"
        fd["int fd<br/>(file descriptor)"]
        mode["int mode<br/>(read/write flags)"]
        buf["char *buf<br/>(buffer pointer)"]
        buf_size["size_t buf_size<br/>(buffer capacity)"]
        buf_mode["int buf_mode<br/>(_IOFBF/_IOLBF/_IONBF)"]
        buf_ptr["size_t buf_ptr<br/>(current position)"]
        buf_len["size_t buf_len<br/>(data in buffer)"]
        eof["bool eof<br/>(end-of-file flag)"]
        error["bool error<br/>(error flag)"]
    end
    
    subgraph "Global Stream State"
        stdout_struct["struct stdout_s"]
        stderr_struct["struct stderr_s"]
        stdin_struct["struct stdin_s"]
        stdout_ptr["FILE *stdout"]
        stderr_ptr["FILE *stderr"]
        stdin_ptr["FILE *stdin"]
    end
    
    subgraph "Kernel Resources (Shared)"
        FD0["fd 0 (stdin)"]
        FD1["fd 1 (stdout)"]
        FD2["fd 2 (stderr)"]
    end
    
    stdout_ptr --> stdout_struct
    stderr_ptr --> stderr_struct
    stdin_ptr --> stdin_struct
    
    stdout_struct --> FD1
    stderr_struct --> FD2
    stdin_struct --> FD0
```

**Diagram: FILE Stream Architecture**

The implementation provides three predefined streams (`stdin`, `stdout`, `stderr`) and allows dynamic allocation of additional streams via `fopen()`.

Sources: [examples/stdlib.c:1003-2088]() (FILE implementation sections)

## Memory Management

The custom stdlib implements a simple but functional memory allocator:

```mermaid
graph TB
    subgraph "malloc API"
        malloc["malloc(size)"]
        calloc["calloc(nmemb, size)"]
        realloc["realloc(ptr, size)"]
        free["free(ptr)"]
    end
    
    subgraph "Memory Block Structure"
        MAGIC["uint32_t magic<br/>(0xE9E9E9E9)"]
        SIZE["uint32_t size<br/>(allocation size)"]
        DATA["uint8_t data[]<br/>(user data)"]
    end
    
    subgraph "Kernel Memory"
        brk_syscall["brk(addr)<br/>SYS_brk = 12"]
        mmap_syscall["mmap(addr, len, ...)<br/>SYS_mmap = 9"]
    end
    
    malloc --> brk_syscall
    malloc --> mmap_syscall
    calloc --> malloc
    realloc --> malloc
    realloc --> free
    free -.->|"no syscall<br/>(simple impl)"| free
    
    malloc -->|"allocates"| MAGIC
    MAGIC -->|"followed by"| SIZE
    SIZE -->|"followed by"| DATA
    
    free -->|"validates"| MAGIC
```

**Diagram: Memory Management Architecture**

The allocator uses a header with a magic number for validation and tracks allocation size. Note that `free()` in the simple implementation may not actually return memory to the system.

Sources: [examples/stdlib.c:2090-2300]() (approximate range for malloc implementation)

## Integration with E9Compile

The [e9compile.sh:1-144]() script automatically includes the custom stdlib when compiling instrumentation:

```mermaid
graph LR
    subgraph "Input"
        InstSource["Instrumentation Source<br/>(*.c, *.cpp, *.s)"]
    end
    
    subgraph "e9compile.sh"
        CompileFlags["Compilation Flags<br/>-fno-stack-protector<br/>-fno-builtin<br/>-fpie<br/>-mno-sse<br/>-msoft-float<br/>-I examples/"]
        LinkFlags["Link Flags<br/>-nostdlib<br/>-Wl,--entry=0x0<br/>-pie"]
    end
    
    subgraph "Include Path"
        ExamplesDir["examples/ directory"]
        StdlibC["stdlib.c"]
    end
    
    subgraph "Output"
        InstBinary["Instrumentation Binary<br/>(position-independent)"]
    end
    
    InstSource -->|"compiles with"| CompileFlags
    CompileFlags -->|"includes from"| ExamplesDir
    ExamplesDir -->|"contains"| StdlibC
    CompileFlags -->|"links with"| LinkFlags
    LinkFlags -->|"produces"| InstBinary
```

**Diagram: E9Compile Integration**

Key compilation flags:
- `-I examples/` — Adds examples directory to include path
- `-fno-builtin` — Prevents compiler from replacing stdlib functions with built-ins
- `-mno-sse -msoft-float` — Disables floating point/SIMD to avoid clobbering extended CPU state
- `-nostdlib` — Links without standard library

Sources: [e9compile.sh:66-70](), [e9compile.sh:83-89]()

## Usage Examples

### Basic I/O Operations

```c
#include "stdlib.c"

void entry(const void *addr)
{
    fprintf(stderr, "Instruction at %p\n", addr);
    fflush(stderr);
}
```

[examples/state.c:14](), [examples/state.c:33-34]()

### Thread-Safe Logging

```c
#include "stdlib.c"

static mutex_t mutex = MUTEX_INITIALIZER;

void entry(void)
{
    if (mutex_lock(&mutex) < 0)
        return;
    
    fprintf(stderr, "Critical section\n");
    
    mutex_unlock(&mutex);
}
```

[examples/cov.c:48](), [examples/cov.c:74-81]()

### Dynamic Memory Allocation

```c
#include "stdlib.c"

void process_data(size_t count)
{
    int *data = (int *)malloc(count * sizeof(int));
    if (data == NULL)
    {
        fprintf(stderr, "malloc failed: %s\n", strerror(errno));
        return;
    }
    
    // Use data...
    
    free(data);
}
```

[examples/cov.c:132-134](), [test/regtest/patch.cpp:343]()

### File Operations

```c
#include "stdlib.c"

void save_results(const char *filename)
{
    FILE *stream = fopen(filename, "w");
    if (stream == NULL)
    {
        perror("fopen");
        return;
    }
    
    fprintf(stream, "result,%d\n", 42);
    fclose(stream);
}
```

[examples/cov.c:199-210]()

## State Isolation and Warnings

The custom stdlib maintains **completely separate state** from the target program's libc. This separation is essential for transparency but creates important constraints:

### Critical Warnings

1. **Do Not Mix Allocators**: Objects allocated with custom stdlib's `malloc()` cannot be freed with the target program's `free()`, and vice versa
2. **Separate errno**: The `errno` variable is distinct from the target program's errno
3. **Shared File Descriptors**: While FILE* streams are separate, the underlying file descriptors (0, 1, 2 for stdin/stdout/stderr) are shared with the target program

```mermaid
graph TB
    subgraph "Correct Usage"
        A1["Custom malloc()"]
        A2["Custom free()"]
        A1 -->|"OK"| A2
    end
    
    subgraph "Incorrect Usage (CRASH)"
        B1["Custom malloc()"]
        B2["Target free()"]
        B1 -->|"ERROR"| B2
        
        C1["Target malloc()"]
        C2["Custom free()"]
        C1 -->|"ERROR"| C2
    end
    
    subgraph "Shared Resources (Careful)"
        D1["Custom fprintf(stderr,...)"]
        D2["Target fprintf(stderr,...)"]
        D1 -.->|"Both use fd=2<br/>(interleaved output)"| D2
    end
```

**Diagram: State Isolation Rules**

Sources: [examples/stdlib.c:76-85]()

## Design Principles

The implementation follows several key design principles documented in [examples/stdlib.c:64-72]():

1. **Size Optimization**: Code is optimized for binary size and fast compilation rather than runtime performance
2. **Minimal Dependencies**: Functions minimize dependencies on each other to reduce code size
3. **No Initialization**: No global constructors or initialization required (except manual setup where noted, e.g., setting `environ` for `getenv()`)
4. **Graceful Degradation**: Designed to handle hostile environments (e.g., instrumentation during libc operations) without deadlocking

### ABI Compatibility

The custom stdlib is designed for E9Patch's "clean ABI" which differs from the standard SYSV ABI:

| Aspect | SYSV ABI | Clean ABI |
|--------|----------|-----------|
| Stack Alignment | Required (16-byte) | Not guaranteed |
| FP State | Saved/restored | Not preserved |
| Red Zone | Available | Not safe to use |
| Caller-Saved Regs | Per spec | May not be saved |

This is why custom stdlib functions use direct system calls and avoid standard libc: standard libc functions assume SYSV ABI and will fail or corrupt state under the clean ABI.

Sources: [examples/stdlib.c:51-56]()

## Compilation Validation

The [e9compile.sh:101-141]() script performs validation checks:

### Relocation Check

Warns if the instrumentation binary contains relocations, which E9Tool's call instrumentation does not support:

```
WARNING: the generated file contains relocations
```

Relocations typically arise from global pointer arrays. The script suggests rewriting code to avoid relocations.

[e9compile.sh:101-123]()

### SIMD Check

Warns if SIMD instructions are detected, as E9Tool does not save/restore extended CPU state:

```
WARNING: the generated file contains SIMD instructions
```

[e9compile.sh:125-141]()

Sources: [e9compile.sh:101-141]()

## Advanced Features

### Tree Data Structure

The custom stdlib includes a complete binary search tree implementation compatible with POSIX `tsearch()` API:

- `tsearch()` — Insert or find node
- `tfind()` — Find node
- `tdelete()` — Delete node
- `twalk()` — Walk tree in order
- `tdestroy()` — Destroy entire tree

[examples/cov.c:128](), [examples/cov.c:136](), [test/regtest/patch.cpp:1020]()

### Sorting

Provides `qsort()` for in-place sorting of arrays:

```c
int compare(const void *a, const void *b)
{
    return *(int*)a - *(int*)b;
}

qsort(array, count, sizeof(int), compare);
```

[test/regtest/patch.cpp:1061-1083]()

### Formatted I/O

Full `printf`/`scanf` family support with format specifiers:

| Specifier | Type | Example |
|-----------|------|---------|
| `%d`, `%i` | signed int | `fprintf(stderr, "%d", 42)` |
| `%u` | unsigned int | `fprintf(stderr, "%u", 42U)` |
| `%x`, `%X` | hexadecimal | `fprintf(stderr, "%#x", 0xFF)` |
| `%o` | octal | `fprintf(stderr, "%o", 0644)` |
| `%p` | pointer | `fprintf(stderr, "%p", ptr)` |
| `%s` | string | `fprintf(stderr, "%s", "hello")` |
| `%c` | char | `fprintf(stderr, "%c", 'A')` |
| `%ld`, `%zd` | long/size_t | `fprintf(stderr, "%zd", size)` |

[test/regtest/patch.cpp:766-768](), [test/regtest/stdio.exp:1-41]()

Sources: [examples/stdlib.c:1003-4000]() (approximate range for formatted I/O)

## Performance Considerations

The custom stdlib prioritizes **correctness and size** over performance:

- **No buffering optimizations**: Simple buffering strategy
- **No inline assembly optimizations**: Straightforward C implementations
- **System call overhead**: Direct syscalls for each operation (no batching)

However, this is acceptable for instrumentation code which typically executes infrequently relative to the target program.

Sources: [examples/stdlib.c:66-69]()

## Summary

The custom standard library is a critical component of E9Patch's instrumentation system, providing:

✓ Complete isolation from target program's libc state  
✓ Compatibility with E9Patch's clean ABI  
✓ Comprehensive functionality (I/O, memory, strings, data structures)  
✓ Thread-safe primitives for concurrent instrumentation  
✓ Single-file inclusion with automatic dead code elimination  
✓ Direct system call interface bypassing libc

This design enables transparent, robust binary instrumentation without interference or state corruption.

Sources: [examples/stdlib.c:1-4968](), [e9compile.sh:1-144]()

---

# Page: E9Compile Toolchain

# E9Compile Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [doc/e9compile.1](doc/e9compile.1)
- [e9compile.sh](e9compile.sh)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [examples/cov.c](examples/cov.c)
- [examples/state.c](examples/state.c)
- [examples/stdlib.c](examples/stdlib.c)
- [test/regtest/patch.cpp](test/regtest/patch.cpp)
- [test/regtest/qsort.exp](test/regtest/qsort.exp)
- [test/regtest/qsort.in](test/regtest/qsort.in)
- [test/regtest/stdio.exp](test/regtest/stdio.exp)
- [test/regtest/stdio.in](test/regtest/stdio.in)

</details>



This document describes the `e9compile` toolchain, which is a specialized GCC/G++ wrapper for compiling instrumentation code that will be embedded into patched binaries by E9Tool. For information about writing instrumentation code itself, see [Call Trampolines](#5.1) and [Custom Standard Library](#5.2). For practical examples of instrumentation, see [Example Instrumentations](#5.4).

## Overview

The E9Compile toolchain consists of a shell script wrapper ([e9compile.sh:1-144]()) that configures GCC/G++ with specific compilation and linking flags to produce instrumentation binaries compatible with E9Tool's call trampoline mechanism. The key requirement is that instrumentation code must be compiled without standard library dependencies, relocations, or SIMD instructions to safely execute within the constrained trampoline environment.

**Key Components:**
- **`e9compile.sh`**: Main compilation wrapper script
- **Custom stdlib**: No-libc standard library ([examples/stdlib.c:1-4950]())
- **Output**: Position-independent binary without relocations or SIMD

Sources: [e9compile.sh:1-144](), [doc/e9compile.1:1-19](), [Makefile:89-93]()

## Compilation Workflow

```mermaid
graph TB
    Input["Source File<br/>(*.c, *.cpp, *.s)"]
    CheckExt["Check Extension"]
    SetCompiler["Set Compiler<br/>(gcc or g++)"]
    
    CompileStep["Compile to Object File<br/>gcc/g++ with CFLAGS"]
    LinkStep["Link to Binary<br/>with LDFLAGS"]
    
    ValidateReloc["Check for Relocations<br/>readelf -r"]
    ValidateSIMD["Check for SIMD<br/>objdump -d"]
    
    Output["Instrumentation Binary<br/>(non-executable)"]
    
    Input --> CheckExt
    CheckExt -->|".c"| SetCompiler
    CheckExt -->|".cpp"| SetCompiler
    CheckExt -->|".s"| SetCompiler
    SetCompiler --> CompileStep
    CompileStep --> LinkStep
    LinkStep --> ValidateReloc
    ValidateReloc --> ValidateSIMD
    ValidateSIMD --> Output
    
    CompileStep -.includes.-> Stdlib["examples/stdlib.c"]
```

**Compilation Process:**

The compilation occurs in two phases executed by [e9compile.sh:1-144]():

1. **Object Compilation** ([e9compile.sh:66-80]())
   - Compiles source to `.o` file with strict flags
   - Includes `examples/` directory for `stdlib.c` access
   - Temporary object file is created

2. **Linking** ([e9compile.sh:83-99]())
   - Links with `-nostdlib` (no standard library)
   - Produces position-independent executable (PIE)
   - Entry point set to `0x0` (trampolines manage control flow)

3. **Validation** ([e9compile.sh:101-141]())
   - Checks for relocations that E9Tool cannot handle
   - Warns about SIMD instructions that could corrupt state
   - Makes output non-executable with `chmod a-x`

Sources: [e9compile.sh:35-100](), [e9compile.sh:101-144]()

## Compilation Flags

The compilation flags are carefully chosen to ensure compatibility with E9Tool's trampoline environment:

| Flag Category | Flags | Purpose |
|--------------|-------|---------|
| **Security** | `-fno-stack-protector`<br/>`-U_FORTIFY_SOURCE` | Disable stack canaries and fortification that require runtime support |
| **Optimization** | `-O2`<br/>`-fomit-frame-pointer` | Optimize for size and speed while omitting frame pointers |
| **ABI** | `-fpie`<br/>`-fno-builtin`<br/>`-fno-exceptions` | Position-independent code, no compiler builtins, no C++ exceptions |
| **SIMD Disable** | `-mno-mmx -mno-sse -mno-avx`<br/>`-mno-avx2 -mno-avx512f`<br/>`-msoft-float` | Prevent use of SIMD registers that aren't saved by clean call ABI |
| **Vectorization** | `-mstringop-strategy=loop`<br/>`-fno-tree-vectorize` | Force scalar operations, no automatic vectorization |
| **Includes** | `-I examples/` | Access to custom `stdlib.c` |

```mermaid
graph LR
    subgraph "Compilation Flags"
        Security["-fno-stack-protector<br/>-U_FORTIFY_SOURCE"]
        NoSIMD["-mno-sse -mno-avx<br/>-msoft-float"]
        PIE["-fpie"]
        Optimize["-O2 -fomit-frame-pointer"]
    end
    
    subgraph "Requirements"
        NoRuntime["No Runtime<br/>Dependencies"]
        NoExtState["No Extended<br/>CPU State"]
        Relocatable["Position<br/>Independent"]
        Compact["Small<br/>Code Size"]
    end
    
    Security --> NoRuntime
    NoSIMD --> NoExtState
    PIE --> Relocatable
    Optimize --> Compact
```

**Critical Constraints:**

- **No SIMD**: Clean call ABI only saves general-purpose registers, not `%xmm`, `%ymm`, `%zmm` ([e9compile.sh:125-141]())
- **No Stack Protector**: Stack canaries require `__stack_chk_fail` from libc ([e9compile.sh:66]())
- **No Builtins**: Compiler builtins may generate calls to unavailable functions ([e9compile.sh:66]())

Sources: [e9compile.sh:66-70](), [examples/stdlib.c:44-85]()

## Linking Configuration

The linking phase creates a specialized binary format suitable for E9Tool's trampoline loader:

```mermaid
graph TB
    ObjFile["Object File<br/>(.o)"]
    Linker["ld (via gcc)"]
    Binary["Instrumentation Binary"]
    
    ObjFile --> Linker
    
    subgraph "Linking Flags"
        NoStdlib["-nostdlib<br/>(no libc)"]
        PIE["-pie<br/>(position independent)"]
        PageSize["-Wl,-z,max-page-size=4096"]
        NoRelro["-Wl,-z,norelro"]
        StackSize["-Wl,-z,stack-size=0"]
        ExportDyn["-Wl,--export-dynamic"]
        Entry["-Wl,--entry=0x0"]
        Strip["-Wl,--strip-all"]
    end
    
    NoStdlib --> Linker
    PIE --> Linker
    PageSize --> Linker
    NoRelro --> Linker
    StackSize --> Linker
    ExportDyn --> Linker
    Entry --> Linker
    Strip --> Linker
    
    Linker --> Binary
```

**Linking Flags** ([e9compile.sh:83-89]()):

| Flag | Purpose |
|------|---------|
| `-pie` | Create position-independent executable |
| `-nostdlib` | Do not link against standard C library |
| `-Wl,-z,max-page-size=4096` | Set page alignment to 4KB |
| `-Wl,-z,norelro` | Disable RELRO (relocation read-only) |
| `-Wl,-z,stack-size=0` | No stack allocation (uses program stack) |
| `-Wl,--export-dynamic` | Export all symbols for E9Tool access |
| `-Wl,--entry=0x0` | Set entry point to 0x0 (trampolines control entry) |
| `-Wl,--strip-all` | Remove all symbol information for smaller size |

**Why These Flags:**

The instrumentation binary is not a normal executable. E9Tool extracts code sections and embeds them as trampolines. The special linking configuration ensures:
- Functions are accessible by name (`--export-dynamic`)
- Code is relocatable (`-pie`)
- No runtime initialization is required (`--entry=0x0`, `-nostdlib`)
- Minimal size overhead (`--strip-all`)

Sources: [e9compile.sh:83-99]()

## Output Validation

After linking, `e9compile.sh` performs validation checks to ensure the binary meets E9Tool's requirements:

### Relocation Check

```mermaid
graph LR
    Binary["Instrumentation Binary"]
    ReadElf["readelf -r"]
    CheckReloc{"Contains<br/>R_X86_64_*<br/>relocations?"}
    WarnReloc["WARNING:<br/>Binary contains<br/>relocations"]
    Success["Validation<br/>Passed"]
    
    Binary --> ReadElf
    ReadElf --> CheckReloc
    CheckReloc -->|"Yes"| WarnReloc
    CheckReloc -->|"No"| Success
```

The script checks for relocations using [e9compile.sh:101-123]():

```bash
if readelf -r "$BASENAME" | head -n 10 | grep -q 'R_X86_64_'
then
    echo "WARNING: the generated file contains relocations"
fi
```

**Why Relocations Are Problematic:**

E9Tool's call instrumentation does not apply relocations. Relocations typically arise from:
- **Global pointer arrays**: `const char *days[] = {"mon", "tue", ...}`
- **Function pointers in structs**: `struct ops { void (*fn)(void); }`
- **Static initializers**: Variables initialized with addresses

**Workaround**: Replace pointer arrays with padded character arrays ([e9compile.sh:118-121]()).

Sources: [e9compile.sh:101-123]()

### SIMD Check

The script checks for SIMD instructions using [e9compile.sh:125-141]():

```bash
if [ "$NO_SIMD_CHECK" = "" ]
then
    SIMD=`objdump -d "$BASENAME" | grep -E '%(x|y|z)mm[0-9]' | head -n 10`
    if [ ! -z "$SIMD" ]
    then
        echo "WARNING: the generated file contains SIMD instructions"
    fi
fi
```

**Why SIMD Is Problematic:**

The clean call ABI used by E9Tool only saves/restores general-purpose registers. SIMD instructions use extended state registers (`%xmm0-%xmm15`, `%ymm0-%ymm15`, `%zmm0-%zmm31`) that are **not preserved**. If instrumentation clobbers these registers, the program will exhibit undefined behavior.

**Prevention**: The compilation flags disable SIMD, but some library code or optimizations may still introduce it.

Sources: [e9compile.sh:125-141](), [examples/stdlib.c:51-55]()

## Integration with E9Tool

The compiled instrumentation binary is used by E9Tool in the patching workflow:

```mermaid
graph TB
    SourceCode["Instrumentation Source<br/>(e.g., count.c)"]
    E9Compile["e9compile count.c"]
    InstBinary["Instrumentation Binary<br/>(count)"]
    
    TargetBinary["Target Binary<br/>(e.g., xterm)"]
    E9Tool["e9tool"]
    
    PatchedBinary["Patched Binary<br/>(a.out)"]
    
    SourceCode --> E9Compile
    E9Compile --> InstBinary
    
    TargetBinary --> E9Tool
    InstBinary -->|"Referenced by<br/>-P 'call entry@count'"| E9Tool
    
    E9Tool --> PatchedBinary
    
    subgraph "E9Tool Process"
        Parse["Parse Instrumentation<br/>Binary (ELF)"]
        Extract["Extract Functions<br/>(e.g., 'entry')"]
        Generate["Generate Trampolines<br/>with Call to 'entry'"]
        Embed["Embed Trampolines<br/>in Target Binary"]
    end
    
    InstBinary --> Parse
    Parse --> Extract
    Extract --> Generate
    Generate --> Embed
```

**Usage Pattern:**

1. **Compile instrumentation** with `e9compile`:
   ```bash
   e9compile examples/count.c
   ```

2. **Reference in E9Tool** via `-P` (patch) option:
   ```bash
   e9tool -M 'true' -P 'call entry@count' xterm
   ```

3. **E9Tool processing**:
   - Parses `count` as ELF binary
   - Extracts the `entry` function code
   - Generates call trampolines that invoke `entry`
   - Embeds trampolines in patched binary

**Symbol Resolution:**

The `--export-dynamic` flag ensures all functions in the instrumentation binary are visible to E9Tool. E9Tool looks up functions by name (e.g., `entry`) and extracts their machine code.

Sources: [e9compile.sh:87](), [examples/count.c:1-27](), [examples/bounds.sh:25-43]()

## Binary Structure

The instrumentation binary produced by `e9compile` has a specific structure:

```mermaid
graph TB
    subgraph "Instrumentation Binary (ELF)"
        ElfHeader["ELF Header"]
        ProgHeaders["Program Headers"]
        
        subgraph "Sections"
            Text[".text<br/>(code)"]
            Rodata[".rodata<br/>(constants)"]
            Data[".data<br/>(initialized data)"]
            Bss[".bss<br/>(uninitialized data)"]
        end
        
        SymTab["Symbol Table<br/>(exported functions)"]
    end
    
    ElfHeader --> ProgHeaders
    ProgHeaders --> Text
    ProgHeaders --> Rodata
    ProgHeaders --> Data
    ProgHeaders --> Bss
    
    Text -.contains.-> Functions["entry()<br/>init()<br/>fini()<br/>..."]
    Rodata -.contains.-> Strings["String literals<br/>Format strings"]
    Data -.contains.-> Globals["Global variables"]
    
    SymTab -.references.-> Functions
```

**Key Properties:**

- **Position Independent**: Can be loaded at any address
- **No Relocations**: All addresses are PC-relative or computed at runtime
- **Self-Contained**: No external dependencies (except syscalls)
- **Non-Executable**: Marked non-executable by `chmod a-x` ([e9compile.sh:143]())

**Memory Layout in Patched Binary:**

When E9Tool embeds the instrumentation, it:
1. Allocates memory regions for trampolines
2. Copies code from `.text` section
3. Copies read-only data from `.rodata` section
4. Initializes writable data from `.data` and `.bss` sections
5. Adjusts PC-relative addresses to new locations

Sources: [e9compile.sh:83-99](), [e9compile.sh:143]()

## Common Issues

### Issue 1: Relocations in Output

**Symptom**: Warning message about `R_X86_64_*` relocations

**Cause**: Global variables containing pointers

**Example of problematic code**:
```c
const char *days[] = {"mon", "tue", "wed", ...};  // Creates relocations
```

**Solution**: Use padded arrays instead:
```c
const char days[][4] = {"mon", "tue", "wed", ...};  // No relocations
```

Sources: [e9compile.sh:107-122]()

### Issue 2: SIMD Instructions

**Symptom**: Warning about SIMD instructions

**Cause**: Compiler optimization or library code using SIMD

**Example triggers**:
- String operations (memcpy, memset)
- Floating-point operations
- Structure copies

**Solution**:
- Use custom stdlib implementations ([examples/stdlib.c:1002-1050]())
- Set `NO_SIMD_CHECK=1` if you know the instructions are safe

Sources: [e9compile.sh:125-141]()

### Issue 3: Undefined References

**Symptom**: Linker errors about undefined symbols (e.g., `printf`, `malloc`)

**Cause**: Code calls standard library functions

**Solution**: Include custom stdlib:
```c
#include "stdlib.c"
```

The custom stdlib provides implementations without libc dependencies.

Sources: [examples/stdlib.c:1-85](), [examples/count.c:4]()

### Issue 4: Crashes in Instrumentation

**Symptom**: Patched binary crashes or produces incorrect results

**Possible causes**:
1. **Stack overflow**: Instrumentation uses too much stack
2. **SIMD corruption**: SIMD instructions clobber extended state
3. **Reentrancy**: Instrumentation not reentrant-safe
4. **Global state**: Instrumentation assumes unshared state

**Debugging**:
- Simplify instrumentation to isolate issue
- Check for SIMD instructions with `objdump -d`
- Use mutex locks for shared state ([examples/cov.c:48-81]())

Sources: [examples/stdlib.c:56-62](), [examples/cov.c:48-81]()

## Command-Line Usage

```bash
e9compile file.c [GCC-OPTIONS...]
e9compile file.cpp [G++-OPTIONS...]
e9compile file.s [GCC-OPTIONS...]
```

**Examples:**

1. **Basic compilation**:
   ```bash
   e9compile examples/count.c
   ```

2. **With additional flags**:
   ```bash
   e9compile examples/bounds.c -DDEBUG -g
   ```

3. **C++ compilation**:
   ```bash
   e9compile examples/custom.cpp -std=c++17
   ```

**Output**: Instrumentation binary with same base name (e.g., `count.c` → `count`)

Sources: [e9compile.sh:35-62](), [doc/e9compile.1:5-8]()

## Installation

The `e9compile` script is installed as part of the E9Patch build process:

**Installation Location** ([Makefile:89-93]()):
- **Binary**: `$(PREFIX)/bin/e9compile`
- **Include Directory**: `$(PREFIX)/share/e9compile/include/`
- **stdlib.c**: `$(PREFIX)/share/e9compile/include/stdlib.c`

**Include Path Modification**:

During installation, the script is modified to reference the installed include directory:
```bash
sed -e 's#-I examples#-I $(PREFIX)/share/e9compile/include#g' e9compile.sh
```

This allows users to access `stdlib.c` after installation.

Sources: [Makefile:89-93](), [Makefile:132-133]()

## Performance Considerations

The compilation flags prioritize **compatibility and correctness** over maximum performance:

| Optimization | Impact | Rationale |
|--------------|--------|-----------|
| `-O2` | Good balance | Optimize without aggressive transformations |
| `-fomit-frame-pointer` | Saves register | Frees `%rbp` for general use |
| No SIMD | Slower string ops | Required for correctness |
| No vectorization | Slower loops | Prevents SIMD generation |

**Performance Tips**:
- Keep instrumentation logic simple and minimal
- Avoid expensive operations in hot paths
- Use static/inline functions to reduce call overhead
- Consider sampling (instrument 1/N instructions) for high-frequency events

Sources: [e9compile.sh:66-70](), [examples/stdlib.c:64-69]()

---

# Page: Example Instrumentations

# Example Instrumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [doc/e9compile.1](doc/e9compile.1)
- [e9compile.sh](e9compile.sh)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [examples/cov.c](examples/cov.c)
- [examples/state.c](examples/state.c)
- [examples/stdlib.c](examples/stdlib.c)
- [test/regtest/patch.cpp](test/regtest/patch.cpp)
- [test/regtest/qsort.exp](test/regtest/qsort.exp)
- [test/regtest/qsort.in](test/regtest/qsort.in)
- [test/regtest/stdio.exp](test/regtest/stdio.exp)
- [test/regtest/stdio.in](test/regtest/stdio.in)

</details>



This page documents the example instrumentation modules provided with E9Patch, demonstrating how to use the binary instrumentation framework for various common tasks. These examples serve as practical templates that can be adapted for custom instrumentation needs. For information about the custom standard library used by these instrumentations, see [Custom Standard Library](#5.2). For details on the call trampoline mechanism, see [Call Trampolines](#5.1).

## Available Example Instrumentations

E9Patch provides the following example instrumentations:

| Example | Description | Key Functions |
|---------|-------------|---------------|
| hello.c | Basic "Hello World" example | `entry()` |
| nop.c | No-operation baseline | `entry()` |
| trap.c | Debug trap (int3) | `entry()` |
| print.c | Print instruction information | `entry()` |
| printf.c | Formatted output example | `printf()` exported |
| state.c | Print CPU register state | `entry()` |
| count.c | Instruction counting | `entry()` |
| limit.c | Execution limit enforcement | `entry()` |
| delay.c | Execution delay injection | `entry()` |
| cov.c | Edge coverage tracking | `entry()`, `init()`, `fini()` |
| bounds.c | Memory bounds checking | `check()`, `init()` |
| skip.c | Conditional instruction skipping | `entry()` |
| cfi.c | Control-flow integrity | `entry()` |
| win64_demo.c | Windows x64 example | `entry()` |

Sources: [Makefile:110-129](), [examples/hello.c:1-24](), [examples/cov.c:1-216](), [examples/bounds.c:1-242]()

## Common Instrumentation Structure

The example instrumentations follow a consistent pattern:

```mermaid
flowchart TD
    subgraph "Instrumentation Module Structure"
        StdLib["#include 'stdlib.c'<br/>Custom libc replacement"]
        Entry["entry()<br/>Main instrumentation function"]
        Init["init()<br/>Optional initialization"]
        Fini["fini()<br/>Optional cleanup"]
        GlobalState["Global state<br/>(mutex, counters, trees)"]
        
        StdLib --> Entry
        StdLib --> Init
        StdLib --> Fini
        GlobalState --> Entry
        Init --> GlobalState
    end
```

Sources: [examples/print.c:1-61](), [examples/state.c:1-70](), [examples/cov.c:1-216](), [examples/bounds.c:1-242]()

## Compilation and Instrumentation Workflow

The following diagram illustrates how instrumentation modules are compiled and integrated:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant e9compile as e9compile.sh
    participant gcc as GCC Compiler
    participant e9tool as e9tool
    participant e9patch as e9patch
    participant Binary as Instrumented Binary

    Dev->>e9compile: Write instrumentation.c
    Note over e9compile: Includes examples/stdlib.c
    e9compile->>gcc: Compile with -fno-stack-protector<br/>-nostdlib -fpie
    gcc->>e9compile: Generate instrumentation.o
    e9compile->>gcc: Link with -Wl,--entry=0x0
    gcc->>e9compile: Generate instrumentation binary
    Dev->>e9tool: Invoke with -M (match) -P (patch)
    Note over e9tool: Match: Select instructions<br/>Patch: call(...@instrumentation)
    e9tool->>e9patch: Send JSON-RPC messages
    e9patch->>Binary: Generate patched binary
    Dev->>Binary: Execute instrumented program
    Note over Binary: Embedded loader maps<br/>trampolines and calls entry()
```

Sources: [e9compile.sh:1-144](), [examples/hello.c:7-12](), [examples/cov.c:7-29]()

## Basic Instrumentations

### Hello World

The simplest example prints "Hello World!" for each matching instruction:

```mermaid
flowchart LR
    JMP["JMP Instruction"] --> Entry["entry()"] --> Print["puts('Hello World!')"]
```

**Example usage:**
```
$ e9compile hello.c
$ e9tool -M jmp -P 'entry()@hello' xterm
$ ./a.out
```

Sources: [examples/hello.c:1-24]()

### No-operation (NOP)

The NOP instrumentation does nothing, serving as a baseline for measuring instrumentation overhead:

**Example usage:**
```
$ e9compile nop.c
$ e9tool -M jmp -P 'entry()@nop' xterm
$ ./a.out
```

Sources: [examples/nop.c:1-19]()

### Trap

Causes a trap (int3 instruction) for each matching instruction, useful for debugging:

**Example usage:**
```
$ e9compile trap.c
$ e9tool -M jmp -P 'entry()@trap' xterm
$ ./a.out
```

Sources: [examples/trap.c:1-19]()

## Debugging and Monitoring Instrumentations

### Instruction Printing

The `print.c` example displays information about the currently executing instruction. The `entry()` function receives metadata from E9Tool through the patch expression.

**Metadata Arguments:**
- `(static)addr` - Static instruction address before relocation
- `bytes` - Raw instruction bytes
- `size` - Instruction size
- `asm` - Assembly string representation

```mermaid
flowchart LR
    Instruction["Instruction<br/>e.g. mov %rsp,%rbp"] --> Trampoline["Trampoline<br/>saves state"]
    Trampoline --> entry["entry()<br/>addr, bytes, size, asm"]
    entry --> fprintf["fprintf(stderr, ...)"]
    fprintf --> Output["0x55b728db1070:<br/>48 89 e5<br/>mov %rsp,%rbp"]
```

**Example usage:**
```
$ e9compile print.c
$ e9tool -M jmp -P 'entry((static)addr,bytes,size,asm)@print' xterm
$ ./a.out
```

Sample output:
```
0x000055b728db1070: 48 89 e5          mov %rsp,%rbp
```

Sources: [examples/print.c:1-61]()

### Register State Printing

The `state.c` example prints the current CPU register state using the `STATE` structure provided by the E9Tool runtime.

**STATE Structure Members:**
- General purpose registers: `rax`, `rcx`, `rdx`, `rbx`, `rsp`, `rbp`, `rsi`, `rdi`, `r8`-`r15`
- Instruction pointer: `rip`
- Flags register: `rflags` (includes `SF`, `ZF`, `AF`, `PF`, `CF`, `OF` flags)

```mermaid
flowchart LR
    Instruction["Instruction"] --> Trampoline["Trampoline<br/>xsave state"]
    Trampoline --> state_ptr["STATE *state<br/>pointer to saved state"]
    state_ptr --> entry["entry(state, asm)"]
    entry --> ReadRegs["Read state->rax,<br/>state->rcx, etc."]
    ReadRegs --> fprintf["fprintf(stderr, ...)"]
    fprintf --> Output["Register dump<br/>with flags"]
```

**Example usage:**
```
$ e9compile state.c
$ e9tool -M jmp -P 'entry(state,asm)@state' xterm
$ ./a.out
```

Sample output shows register values and flags:
```
0x000055b728db1080: jmp 0x55b728db1100
	%rax    = 0x0000000000000000 (0)
	%rcx    = 0x0000000000000001 (1)
	%rdx    = 0x00007ffe2c7bf6e8 (140728378073832)
	%rbx    = 0x0000000000000000 (0)
	%rsp    = 0x00007ffe2c7bf5d0 (140728378073552)
	%rbp    = 0x00007ffe2c7bf5f0 (140728378073584)
	...
	%rflags = -ZA--
```

Sources: [examples/state.c:1-70](), [examples/stdlib.c:5000-5100]()

### Instruction Counting

The `count.c` example maintains a counter and periodically reports the number of instructions executed:

**Example usage:**
```
$ e9compile count.c
$ e9tool -M jmp -P 'entry()@count' xterm
$ FREQ=1000 ./a.out
```

Sample output:
```
count = 1000
count = 2000
count = 3000
```

Sources: [examples/count.c:1-50]()

## Advanced Instrumentations

### Edge Coverage

The `cov.c` example tracks which control-flow edges are executed during program execution. It uses a binary search tree (`tfind`, `tsearch`) to maintain edge counts and outputs coverage data to CSV format.

**Data Structures:**
- `ENTRY` structure: Contains `from`, `to` addresses and execution `count`
- `COV` global tree: Red-black tree storing all edge entries
- `BBs` array: Sorted list of basic block addresses for lookup
- `mutex_t mutex`: Synchronization for thread-safe updates

```mermaid
flowchart TD
    subgraph "Coverage Instrumentation Flow"
        JMP["JMP/CALL<br/>Instruction"] --> entry["entry(BB, next)"]
        entry --> bb_lookup["bb_lookup(next)<br/>Binary search in BBs.data[]"]
        bb_lookup --> LOCK["LOCK()<br/>mutex_lock(&mutex)"]
        LOCK --> tfind["tfind(&key, &COV, compare)<br/>Search for edge"]
        tfind --> Exists{Edge exists?}
        Exists -->|Yes| Increment["entry->count++"]
        Exists -->|No| malloc["malloc(sizeof(ENTRY))"]
        malloc --> tsearch["tsearch(entry, &COV, compare)<br/>Insert into tree"]
        tsearch --> Increment
        Increment --> UNLOCK["UNLOCK()<br/>mutex_unlock(&mutex)"]
        
        init["init(argc, argv, envp)"] --> ParseCSV["Parse a.out.BBs.csv<br/>Load basic blocks"]
        ParseCSV --> BBsArray["Populate BBs.data[]<br/>Sorted array"]
        
        fini["fini()"] --> tmin["tmin(&COV)<br/>Get first edge"]
        tmin --> tnext["tnext(node)<br/>Iterate tree"]
        tnext --> WriteOutput["fprintf(stream, from,to,count)<br/>Write a.out.COV.csv"]
    end
```

**Example usage:**
```
$ e9compile cov.c
$ e9tool --dump-all -M "jmp or call" -P 'entry((static)BB,(static)next)@cov' xterm
$ ./a.out
```

**Input:** `a.out.BBs.csv` (generated by `--dump-all` option)
**Output:** `a.out.COV.csv` with columns: from, to, count

Sources: [examples/cov.c:1-216](), [examples/cov.c:40-141]()

### Execution Limiting

The `limit.c` example tracks instruction execution counts and aborts when a specified limit is reached:

**Example usage:**
```
$ e9compile limit.c
$ e9tool -M jmp -P 'entry((static)addr)@limit' xterm
$ LIMIT=10000 ./a.out
```

Sample output when limit is reached:
```
limit=10000 reached @ addr=0x55b728db1080
```

Sources: [examples/limit.c:1-98]()

### Execution Delay

The `delay.c` example introduces a configurable busy-loop delay for each matching instruction:

**Example usage:**
```
$ e9compile delay.c
$ e9tool -M jmp -P 'entry()@delay' xterm
$ DELAY=100000 ./a.out
```

This slows down program execution by adding delays at instrumentation points.

Sources: [examples/delay.c:1-32]()

## Using stdio and printf

The `printf.c` example exports the stdio functionality from stdlib.c for direct use in instrumentation expressions:

**Example usage:**
```
$ e9compile printf.c
$ e9tool -M jmp -P 'printf("0x%lx: %s\n",(static)addr,asm)@printf' xterm
$ ./a.out
```

This allows for formatted printing directly in the patch expression.

Sources: [examples/printf.c:1-24]()

## Memory Safety Instrumentation

### Bounds Checking

The `bounds.c` example implements memory bounds checking to detect buffer overflows, underflows, and use-after-free errors. It works with the RedFat runtime library to track heap object metadata.

**RedFat Memory Layout:**
```
+--------+--------------+
| Size   |   Object     |
| (16B)  |   Data       |
+--------+--------------+
Redzone  User allocation
```

**Key Functions:**
- `redfat_index(ptr)` - Calculate region index from pointer
- `redfat_size(ptr)` - Get object size from metadata table
- `redfat_base(base, access)` - Find allocation base using magic multiplication
- `check(loc, base, access, sz, asm)` - Main bounds checking routine

```mermaid
flowchart TD
    subgraph "Bounds Checking Flow"
        MemInstr["Memory Instruction<br/>e.g. mov (%rax),%rcx"] --> check["check(loc, base, access, sz, asm)"]
        check --> redfat_base["redfat_base(base, access)<br/>Find allocation base"]
        redfat_base --> IsRedFat{meta != NULL?}
        IsRedFat -->|No| Return1["Return<br/>(Not RedFat pointer)"]
        IsRedFat -->|Yes| GetSize["size = *meta<br/>Read object size"]
        GetSize --> BoundsCheck{access in [lb..ub]<br/>and size < max?}
        BoundsCheck -->|Yes| Return2["Return<br/>(Valid access)"]
        BoundsCheck -->|No| DetectError["Detect error type:<br/>- out-of-bounds<br/>- use-after-free<br/>- metadata corruption"]
        DetectError --> PrintError["fprintf(stderr, error info)<br/>abort()"]
        
        init["init(argc, argv)"] --> CheckRedFat["msync(_REDFAT_MAGICS)<br/>Verify runtime loaded"]
        CheckRedFat --> RedFatOK{RedFat OK?}
        RedFatOK -->|No| ErrorMsg["fprintf(stderr, error)<br/>abort()"]
        RedFatOK -->|Yes| Ready["Instrumentation ready"]
    end
```

**Matching Expression:**
```
-M 'defined(mem[0]) and
    mem[0].access in {r,w,rw} and
    mem[0].seg == nil and
    mem[0].base != nil and
    mem[0].base != %rsp and
    mem[0].base != %rip'
```

**Patch Expression:**
```
-P 'check((static)addr,
          mem[0].base,
          &mem[0],
          mem[0].size,
          asm)@bounds'
```

**Example usage:**
```
$ e9compile bounds.c
$ e9tool -M '...' -P 'check(...)@bounds' --option --mem-lb=0x400000 xterm
$ LD_PRELOAD=/usr/share/redfat/libredfat.so ./a.out
```

**Error Output Example:**
```
MEMORY ERROR: out-of-bounds error detected!
	instruction = mov 0x10(%rax),%rcx [0x55b728db1080]
	access.ptr  = 0x7f8a4c000010
	access.size = 8
	access.obj  = [-16..0]
	base.ptr    = 0x7f8a4c000000 (0)
	base.obj    = [-16..8]
```

Sources: [examples/bounds.c:1-242](), [examples/bounds.c:146-222](), [examples/bounds.sh:1-49]()

## Plugin-based Instrumentation

E9Patch also supports a plugin API for more complex instrumentations. This example plugin implements a limit on control-flow transfer instructions.

**Plugin API Functions:**
- `e9_plugin_init_v1()` - Initialize plugin state and counters
- `e9_plugin_match_v1()` - Determine if instruction should be instrumented
- `e9_plugin_patch_v1()` - Generate patch metadata
- `e9_plugin_code_v1()` - Define trampoline template code
- `e9_plugin_data_v1()` - Define trampoline template data

```mermaid
flowchart TD
    subgraph "Plugin Components"
        Init["e9_plugin_init_v1()<br/>context->counters[3]<br/>context->templates"]
        Match["e9_plugin_match_v1()<br/>Check I->mnemonic<br/>(JMP/CALL/RET)"]
        Code["e9_plugin_code_v1()<br/>Emit template bytes:<br/>lea, add, cmp, jne, int3"]
        Data["e9_plugin_data_v1()<br/>Emit counter address"]
        Patch["e9_plugin_patch_v1()<br/>Send 'int32' metadata"]
    end
    
    subgraph "E9Tool Flow"
        LoadPlugin["dlopen(example.so)"] --> CallInit["Call e9_plugin_init_v1()"]
        CallInit --> ProcessInstr["For each instruction"]
        ProcessInstr --> CallMatch["Call e9_plugin_match_v1()"]
        CallMatch --> Matches{Matches?}
        Matches -->|Yes| CallPatch["Call e9_plugin_patch_v1()"]
        CallPatch --> CallCode["Call e9_plugin_code_v1()"]
        CallCode --> CallData["Call e9_plugin_data_v1()"]
    end
    
    LoadPlugin --> Init
    ProcessInstr --> Match
    CallPatch --> Patch
    CallCode --> Code
    CallData --> Data
```

**Example usage:**
```
$ g++ -std=c++11 -fPIC -shared -o example.so -O2 examples/plugins/example.cpp -I src/e9tool/
$ ./e9tool -M 'plugin(example).match()' -P 'plugin(example).patch()' program
$ LIMIT=1000 ./a.out
```

The plugin creates a counter for each type of control flow transfer (call, jump, return) and triggers a breakpoint (int3) when a specified limit is reached.

Sources: [examples/plugins/example.cpp:1-257](), [src/e9tool/e9plugin.h:1-79]()

## Instrumentation Test Cases

The E9Patch repository includes test cases that demonstrate instrumentation functionality:

| Test File | Description |
|-----------|-------------|
| qsort.in/exp | Tests instrumentation on the qsort algorithm |
| stdio.in/exp | Tests instrumentation with stdio functionality |

These test cases serve as additional examples of how to use instrumentations in practice.

Sources: [test/regtest/qsort.in:1-2](), [test/regtest/stdio.in:1-2](), [test/regtest/patch.cpp:1-1088]()

## Relationship to E9Patch System

The example instrumentations integrate with the larger E9Patch system as follows:

```mermaid
flowchart TD
    subgraph "E9Patch System"
        E9Tool["e9tool (Frontend)"]
        E9Patch["e9patch (Backend)"]
        CallTramp["Call Trampolines"]
        StdLib["stdlib.c"]
    end
    
    subgraph "Example Instrumentations"
        Basic["Basic Examples\nhello.c, nop.c, trap.c"]
        Debug["Debugging Examples\nprint.c, state.c"]
        Monitor["Monitoring Examples\ncount.c, cov.c"]
        Control["Control Examples\nlimit.c, delay.c"]
        IO["I/O Examples\nprintf.c"]
        Plugin["Plugin Example\nexample.cpp"]
    end
    
    StdLib --> Basic
    StdLib --> Debug
    StdLib --> Monitor
    StdLib --> Control
    StdLib --> IO
    
    E9Tool --> Plugin
    CallTramp --> Basic
    CallTramp --> Debug
    CallTramp --> Monitor
    CallTramp --> Control
    CallTramp --> IO
    
    E9Tool --> E9Patch
    E9Patch --> InstrBin["Instrumented Binary"]
```

Sources: [examples/stdlib.c:1-5000]()

## Summary

These example instrumentations demonstrate the range of capabilities available through E9Patch's binary instrumentation framework. They provide templates for common tasks like:

- Basic instrumentation (hello, nop, trap)
- Debugging and state inspection (print, state)
- Program analysis (cov)
- Execution control (limit, delay)
- Performance monitoring (count)
- Advanced instrumentation with plugins

Developers can use these examples as starting points for creating custom instrumentations tailored to specific needs.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [test/regtest/Makefile](test/regtest/Makefile)
- [test/regtest/stat.exp](test/regtest/stat.exp)
- [test/regtest/stat.in](test/regtest/stat.in)

</details>



This page provides information for developers working on E9Patch itself, including the build system, development workflow, testing infrastructure, and guidelines for extending the codebase. For information about using E9Patch to instrument binaries, see [User Guide](#7). For information about writing instrumentation code, see [Instrumentation](#5).

## Build System Overview

E9Patch uses a GNU Make-based build system with multiple build configurations. The primary build artifacts are the `e9tool` and `e9patch` binaries, along with embedded loader components and external dependencies.

### Build Configurations

The [Makefile:1-167]() defines five primary build targets:

| Target | Purpose | Optimization | Dependencies |
|--------|---------|--------------|--------------|
| `all` | Conventional build | Default `CXXFLAGS` | System libdw, libZydis |
| `dev` | Development build | Default | Local contrib/libdw, contrib/zydis |
| `release` | Release build | `-O2 -DNDEBUG`, stripped | Local contrib/* |
| `debug` | Debug build | `-O0 -g` | Local contrib/* |
| `sanitize` | Sanitizer build | `-O0 -g -fsanitize=address` | Local contrib/* |

**Build Target Relationships:**

```mermaid
graph TB
    all["all target"]
    dev["dev target"]
    release["release target"]
    debug["debug target"]
    sanitize["sanitize target"]
    
    sysLibdw["System libdw<br/>-ldw"]
    sysZydis["System libZydis<br/>-lZydis"]
    localLibdw["contrib/libdw/libdw.a"]
    localZydis["contrib/zydis/libZydis.a"]
    
    e9tool["e9tool binary"]
    e9patch["e9patch binary"]
    
    all -->|links with| sysLibdw
    all -->|links with| sysZydis
    all --> e9tool
    all --> e9patch
    
    dev -->|builds| localLibdw
    dev -->|builds| localZydis
    dev --> e9tool
    dev --> e9patch
    
    release -->|inherits from| dev
    release -->|adds strip| e9tool
    release -->|adds strip| e9patch
    
    debug -->|inherits from| dev
    sanitize -->|inherits from| dev
    
    style all fill:#f9f9f9
    style dev fill:#f9f9f9
    style release fill:#f9f9f9
```

Sources: [Makefile:48-166]()

### Component Build Process

The build produces two main binaries, each composed of multiple object files:

**E9Tool Object Files** ([Makefile:28-40]()):
- `e9action.o` - Action and patch specification handling
- `e9cfg.o` - Control flow graph construction
- `e9codegen.o` - Code generation for trampolines
- `e9csv.o` - CSV import/export functionality
- `e9dwarf.o` - DWARF debug information parsing
- `e9frontend.o` - Main frontend logic
- `e9metadata.o` - Metadata generation for instrumentation
- `e9parser.o` - Match/patch DSL parsing
- `e9tool.o` - Entry point and CLI handling
- `e9types.o` - Type system implementation
- `e9x86_64.o` - x86-64 specific analysis

**E9Patch Object Files** ([Makefile:12-26]()):
- `e9CFR.o` - Control flow recovery utilities
- `e9alloc.o` - Memory allocation and interval tree
- `e9api.o` - JSON-RPC protocol implementation
- `e9elf.o` - ELF format handling
- `e9emit.o` - Binary emission logic
- `e9json.o` - JSON parsing utilities
- `e9mapping.o` - Memory mapping management
- `e9optimize.o` - Optimization passes
- `e9patch.o` - Main patching entry point
- `e9pe.o` - PE format handling
- `e9tactics.o` - Patching tactics implementation
- `e9trampoline.o` - Trampoline generation
- `e9x86_64.o` - x86-64 instruction relocation

```mermaid
graph LR
    subgraph "E9Tool Build"
        e9toolSrc["E9Tool Sources<br/>*.cpp files"]
        zydis["Zydis Library<br/>disassembly"]
        libdw["libdw Library<br/>DWARF info"]
        e9toolBin["e9tool binary"]
        
        e9toolSrc --> e9toolBin
        zydis --> e9toolBin
        libdw --> e9toolBin
    end
    
    subgraph "E9Patch Build"
        e9patchSrc["E9Patch Sources<br/>*.cpp files"]
        loaderElf["e9loader_elf.cpp"]
        loaderPe["e9loader_pe.cpp"]
        loaderElfC["e9loader_elf.c<br/>embedded bytes"]
        loaderPeC["e9loader_pe.c<br/>embedded bytes"]
        e9patchBin["e9patch binary"]
        
        loaderElf -->|"compile + xxd"| loaderElfC
        loaderPe -->|"compile + xxd"| loaderPeC
        
        e9patchSrc --> e9patchBin
        loaderElfC --> e9patchBin
        loaderPeC --> e9patchBin
    end
    
    subgraph "External Dependencies"
        contribZydis["contrib/zydis/"]
        contribLibdw["contrib/libdw/"]
        
        contribZydis -->|"make"| zydis
        contribLibdw -->|"make"| libdw
    end
```

Sources: [Makefile:12-62](), [Makefile:147-156]()

### Embedded Loader Build

The runtime loaders are compiled separately, converted to C byte arrays, and embedded into the `e9patch` binary. This process is critical for the self-contained nature of E9Patch:

**Loader Compilation Process** ([Makefile:70-83]()):

1. **Compile loader source**: `e9loader_elf.cpp` or `e9loader_pe.cpp` compiled with specific flags
   - `-fno-stack-protector` - Disable stack protection
   - `-fPIC` - Position independent code
   - `-Os` - Size optimization
   - `-nostdlib` - No standard library

2. **Link as standalone binary**: Linked with custom linker script `e9loader.ld`
   - `-pie` - Position independent executable
   - `-T e9loader.ld` - Custom memory layout

3. **Convert to C array**: Use `xxd -i` to create C byte array representation

4. **Embed in e9patch**: Included as `src/e9patch/e9loader_elf.c` or `src/e9patch/e9loader_pe.c`

```mermaid
graph TD
    loaderCpp["e9loader_elf.cpp<br/>e9loader_pe.cpp"]
    compileStep["g++ compile<br/>-nostdlib -Os -fPIC"]
    loaderO["e9loader_*.o"]
    linkStep["g++ link<br/>-pie -T e9loader.ld"]
    loaderBin["e9loader_*.bin"]
    xxdStep["xxd -i"]
    loaderC["e9loader_*.c<br/>unsigned char array"]
    e9elfO["e9elf.o / e9pe.o"]
    
    loaderCpp --> compileStep
    compileStep --> loaderO
    loaderO --> linkStep
    linkStep --> loaderBin
    loaderBin --> xxdStep
    xxdStep --> loaderC
    loaderC --> e9elfO
    
    style loaderC fill:#f9f9f9
```

Sources: [Makefile:70-83]()

## Development Workflow

### Quick Start

The [build.sh:1-38]() script provides a simple development build:

```bash
./build.sh
```

This script:
1. Runs `make clean` to remove old build artifacts
2. Runs `make -j$(nproc) release` to build optimized binaries in parallel
3. Produces stripped `e9tool` and `e9patch` binaries

For development work, use the Makefile targets directly:

```bash
# Development build with local dependencies
make clean
make -j$(nproc) dev

# Debug build with symbols
make clean
make -j$(nproc) debug

# Sanitizer build for memory error detection
make clean
make -j$(nproc) sanitize
```

Sources: [build.sh:33-35]()

### Build Artifacts

The `.gitignore` configuration shows which files are generated during builds:

```
*.bin          # Loader binaries (e9loader_elf.bin, e9loader_pe.bin)
*.o            # Object files
*.a            # Static libraries
src/e9patch/e9loader_*.c  # Generated C byte arrays
e9patch        # Final e9patch binary
e9tool         # Final e9tool binary
```

Sources: [.gitignore:1-7]()

### Compiler Flags

The build system uses consistent C++11 flags across all targets ([Makefile:8-10]()):

- `-std=c++11` - C++11 standard
- `-Wall` - Enable all warnings
- `-Wno-reorder` - Disable reorder warnings
- `-fPIC` - Position independent code
- `-pie` - Position independent executable
- `-march=native` - CPU-specific optimizations (default, can be overridden)
- `-DVERSION=$(shell cat VERSION)` - Embed version information
- `-Wl,-rpath=$(PREFIX)/share/e9tool/lib/` - Runtime library path

**E9Tool Specific Flags** ([Makefile:43-45]()):

- `-Isrc/e9tool` - Include path for e9tool headers
- `-Wno-unused-function` - Allow unused helper functions
- `-Wl,--dynamic-list=src/e9tool/e9tool.syms` - Export plugin API symbols
- `-ldl -lz` - Dynamic loading and compression libraries

Sources: [Makefile:8-10](), [Makefile:43-45]()

## Testing Infrastructure

### Regression Test System

The regression test suite is located in `test/regtest/` and uses a Makefile-based build system to compile test binaries and instrumentation modules.

**Test Binary Compilation** ([test/regtest/Makefile:6-22]()):

```mermaid
graph TB
    subgraph "Test Binaries"
        testS["test.s<br/>assembly source"]
        testBin["test<br/>no-pie executable"]
        testPie["test.pie<br/>pie executable"]
        bugsS["bugs.s<br/>bug test cases"]
        bugsBin["bugs<br/>bug tests"]
        testLibcS["test_libc.s<br/>libc integration"]
        testLibc["test.libc<br/>with libc"]
        libTestS["libtest.s<br/>shared library"]
        libTest["libtest.so"]
    end
    
    subgraph "C Test Programs"
        testC["test_c.c"]
        testCBin["test_c<br/>stripped, optimized"]
        testCDebug["test_c.debug<br/>with debug info"]
    end
    
    subgraph "Instrumentation Modules"
        instC["inst.c"]
        patchCpp["patch.cpp"]
        dlC["dl.c"]
        initC["init.c"]
        finiC["fini.c"]
        
        instBin["inst<br/>instrumentation binary"]
        patchBin["patch<br/>C++ instrumentation"]
        dlBin["dl<br/>dynamic loading test"]
        initBin["init<br/>init function test"]
        finiBin["fini<br/>fini function test"]
    end
    
    subgraph "Plugin Test"
        exampleCpp["example.cpp"]
        exampleSo["example.so<br/>plugin"]
    end
    
    testS --> testBin
    testS --> testPie
    bugsS --> bugsBin
    testLibcS --> testLibc
    libTestS --> libTest
    
    testC -->|"-O2 strip"| testCBin
    testC -->|"-O0 -g"| testCDebug
    
    instC -->|"e9compile.sh"| instBin
    patchCpp -->|"e9compile.sh"| patchBin
    dlC -->|"e9compile.sh"| dlBin
    initC -->|"e9compile.sh"| initBin
    finiC -->|"e9compile.sh"| finiBin
    
    exampleCpp -->|"g++ -shared"| exampleSo
```

Sources: [test/regtest/Makefile:6-32]()

### Test Organization

The regression tests follow a simple input/expected-output pattern:

- `*.in` files contain e9tool command invocations
- `*.exp` files contain expected output
- The test harness compares actual output against expected output

**Example Test Case** ([test/regtest/stat.in:1-2](), [test/regtest/stat.exp:1-4]()):

```
# Input (stat.in):
./test -M 'addr == 0xa0001d9' -P 'test_stat("FILE.txt")@patch'

# Expected output (stat.exp):
mode = 100640
size = 4
PASSED
```

This test verifies that the instrumentation can correctly call system calls (stat) and retrieve file metadata.

Sources: [test/regtest/stat.in:1-2](), [test/regtest/stat.exp:1-4]()

### Special Build Flags

The test Makefile uses several special flags for compatibility:

**Control Flow Protection Detection** ([test/regtest/Makefile:1-4]()):

```makefile
FCF_NONE := $(shell \
    if gcc -fcf-protection=none --version 2>&1 | grep -q 'unrecognized'; \
        then true; \
        else echo -fcf-protection=none; fi)
```

This detects whether the compiler supports `-fcf-protection=none` and conditionally applies it to avoid Intel CET complications in testing.

**Test Binary Compilation Flags**:
- `-no-pie` / `-pie` - Test both position-dependent and position-independent executables
- `-nostdlib` - Build minimal test binaries without standard library
- `-Wl,--section-start=.text=0xa000000` - Fixed address for predictable testing
- `-Wl,-z -Wl,max-page-size=4096` - Consistent page size
- `-Wl,--export-dynamic` - Export symbols for dynamic loading tests

Sources: [test/regtest/Makefile:1-22]()

## Installation Process

The `install` target in the Makefile handles installation of binaries, documentation, headers, and examples to a system location (default `/usr`):

**Installation Layout** ([Makefile:85-141]()):

```
$(PREFIX)/
├── bin/
│   ├── e9patch              # Main backend binary
│   ├── e9tool               # Main frontend binary
│   └── e9compile            # Compilation wrapper script
├── share/
│   ├── doc/
│   │   ├── e9patch/
│   │   │   ├── e9patch-programming-guide.html
│   │   │   └── LICENSE
│   │   └── e9tool/
│   │       ├── e9tool-user-guide.html
│   │       └── LICENSE
│   ├── e9tool/examples/    # Example instrumentation code
│   └── e9compile/include/  # Instrumentation headers
│       ├── stdlib.c
│       └── e9loader.h
├── include/
│   └── e9tool/
│       ├── e9tool.h         # Public API header
│       └── e9plugin.h       # Plugin API header
└── share/man/man1/
    ├── e9patch.1.gz
    ├── e9tool.1.gz
    └── e9compile.1.gz
```

**Documentation Processing**:

The installation process transforms Markdown documentation to HTML using `markdown` and performs path substitution with `sed` to update internal links for the installed location.

Sources: [Makefile:85-141]()

## External Dependencies

E9Patch depends on two external libraries that are vendored in the `contrib/` directory:

### Zydis Disassembler

**Purpose**: x86-64 instruction decoding and disassembly  
**Usage**: Only linked with `e9tool` (frontend), not `e9patch` (backend)  
**Build**: [contrib/zydis/]() compiled via [Makefile:147-148]()  

The [Makefile.zydis:1-31]() shows the Zydis build configuration:

- **Core modules**: `Decoder`, `DecoderData`, `Formatter*`, `MetaInfo`, `Mnemonic`, `Register`
- **Dependencies**: Zycore library (allocator, data structures, string utilities)
- **Output**: `libZydis.a` static library

### libdw (DWARF Library)

**Purpose**: Parsing DWARF debug information for source-level analysis  
**Usage**: Only linked with `e9tool` (frontend)  
**Build**: [contrib/libdw/]() compiled via [Makefile:150-151]()

The library is customized for E9Patch's needs, as seen in the modified memory allocator implementation in [contrib/libdw/libdw_alloc.c:158-183]() which stubs out pthread functions for static linking.

**Why Local Builds?**

The `dev`, `release`, `debug`, and `sanitize` targets use local builds of dependencies ([Makefile:153-156]()):
- Ensures consistent versions across platforms
- Allows for E9Patch-specific modifications
- Enables static linking for easier deployment
- Avoids system library version conflicts

Sources: [Makefile:147-156](), [Makefile.zydis:1-31](), [contrib/libdw/libdw_alloc.c:158-183]()

## Code Organization for Developers

Understanding the source code organization helps when extending E9Patch:

**Frontend (e9tool) Source Structure**:
```
src/e9tool/
├── e9tool.cpp          # Main entry point, CLI parsing
├── e9frontend.cpp      # High-level workflow coordination
├── e9parser.cpp        # Match/patch DSL parsing
├── e9action.cpp        # Action specification handling
├── e9cfg.cpp           # Control flow graph construction
├── e9metadata.cpp      # Metadata generation for trampolines
├── e9codegen.cpp       # Trampoline code generation
├── e9csv.cpp           # CSV import/export
├── e9dwarf.cpp         # DWARF debug info parsing
├── e9types.cpp         # Type system implementation
├── e9x86_64.cpp        # x86-64 specific analysis
├── e9tool.h            # Public API header
└── e9plugin.h          # Plugin interface definition
```

**Backend (e9patch) Source Structure**:
```
src/e9patch/
├── e9patch.cpp         # Main entry point
├── e9api.cpp           # JSON-RPC protocol implementation
├── e9json.cpp          # JSON parsing utilities
├── e9tactics.cpp       # Patching tactics (T0-T3, B0-B2)
├── e9trampoline.cpp    # Trampoline instantiation
├── e9alloc.cpp         # Memory allocation (interval tree)
├── e9mapping.cpp       # Physical memory mapping
├── e9elf.cpp           # ELF format handling
├── e9pe.cpp            # PE format handling
├── e9emit.cpp          # Binary emission
├── e9optimize.cpp      # Optimization passes
├── e9CFR.cpp           # Control flow recovery utilities
├── e9x86_64.cpp        # Instruction relocation
├── e9loader_elf.cpp    # ELF runtime loader
├── e9loader_pe.cpp     # PE runtime loader
└── e9loader.h          # Loader interface
```

Sources: [Makefile:12-40]()

## Development Best Practices

### Building for Development

For active development, use the `debug` target to enable symbols and disable optimization:

```bash
make clean && make -j$(nproc) debug
```

This enables:
- Full debugging symbols (`-g`)
- No optimization (`-O0`)
- GDB support
- Easier single-stepping through code

### Memory Error Detection

Use the `sanitize` target to detect memory errors during development:

```bash
make clean && make -j$(nproc) sanitize
```

This enables AddressSanitizer (`-fsanitize=address`) which detects:
- Buffer overflows/underflows
- Use-after-free
- Memory leaks
- Stack corruption

### Testing Changes

After modifying code, rebuild and run regression tests:

```bash
# Rebuild e9tool and e9patch
make clean && make -j$(nproc) dev

# Rebuild test binaries and run regression tests
cd test/regtest
make clean && make
./regtest
```

The `regtest` binary ([test/regtest/Makefile:30]()) executes all test cases and reports failures.

Sources: [Makefile:162-166](), [test/regtest/Makefile:30]()

## Advanced Build Topics

### Cross-Compilation Considerations

While E9Patch is primarily designed for native x86-64 Linux builds, the build system provides hooks for customization:

- `PREFIX` - Installation prefix (default `/usr`)
- `CXXFLAGS` - Compiler flags (can add cross-compilation flags)
- `DESTDIR` - Installation root for packaging

### Dependency Override

For the `all` target, the build expects system-installed libraries:

```bash
# Requires: apt-get install libdw-dev zydis-dev
make clean && make -j$(nproc) all
```

This is faster for repeated builds during development but may have version compatibility issues.

### Loader Customization

The loaders ([src/e9patch/e9loader_elf.cpp](), [src/e9patch/e9loader_pe.cpp]()) can be modified for custom initialization behavior. After modifying a loader:

1. Clean loader artifacts: `rm -f src/e9patch/e9loader_*.c e9loader_*.o e9loader_*.bin`
2. Rebuild: `make -j$(nproc) dev`
3. The modified loader will be automatically recompiled and embedded

The loader compilation uses a custom linker script `e9loader.ld` to control memory layout.

Sources: [Makefile:70-83]()

## Documentation Generation

E9Patch includes comprehensive man pages and user guides. During development, you can regenerate HTML documentation:

```bash
# Convert markdown to HTML (requires markdown utility)
markdown doc/e9tool-user-guide.md > e9tool-user-guide.html
markdown doc/e9patch-programming-guide.md > e9patch-programming-guide.html
```

The `install` target automatically performs this conversion and applies path transformations to update internal links ([Makefile:95-105]()).

Sources: [Makefile:95-105]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [README.md](README.md)
- [VERSION](VERSION)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [install.sh](install.sh)

</details>



This document provides detailed instructions for building the E9Patch binary rewriting system from source code. It covers prerequisite dependencies, various build methods, and configuration options.

The build process creates two main executables:
- **e9patch**: The backend binary rewriter
- **e9tool**: The frontend disassembly and matching tool

For installation instructions after building, see [Installation](#6.4).

## Prerequisites

Before building E9Patch, ensure that you have the following dependencies installed on your system:

| Dependency | Purpose | Notes |
|------------|---------|-------|
| GCC/G++ | Compiler | Must support C++11 |
| GNU Make | Build system | |
| zlib | Compression library | |
| libdw | DWARF debugging library | Part of elfutils |
| Zydis | Disassembly library | Can use bundled version |

On Debian/Ubuntu systems, you can install the required system dependencies with:

```bash
sudo apt-get install build-essential libelf-dev zlib1g-dev libdw-dev
```

Note: E9Patch includes bundled versions of libdw and Zydis in the `contrib/` directory, which can be used if the system versions are unavailable.

Sources: [Makefile:9-10](), [Makefile:147-151]()

## Build Methods

There are two primary methods for building E9Patch from source:

### 1. Using the build.sh Script (Recommended)

The simplest method is to use the provided `build.sh` script, which automatically builds an optimized release version:

```bash
./build.sh
```

This script:
1. Cleans any previous build artifacts
2. Builds an optimized release version with bundled dependencies
3. Strips debug symbols to reduce binary size

Sources: [build.sh:33-36]()

### 2. Using Make Directly

For more control over the build process, you can use `make` directly with specific targets:

```mermaid
flowchart TD
    subgraph "Build Targets"
        A["make all"] -->|"System libraries"| SystemBuild["Standard Build"]
        D["make dev"] -->|"Bundled libraries"| DevBuild["Development Build"]
        R["make release"] -->|"Optimized + Stripped"| ReleaseBuild["Release Build"]
        DB["make debug"] -->|"Debug symbols"| DebugBuild["Debug Build"]
        S["make sanitize"] -->|"AddressSanitizer"| SanitizeBuild["Sanitized Build"]
    end
    
    SystemBuild --> E9["e9patch and e9tool"]
    DevBuild --> E9
    ReleaseBuild --> E9
    DebugBuild --> E9
    SanitizeBuild --> E9
```

#### Available Build Targets:

| Target | Description | Use Case |
|--------|------------|----------|
| `all` | Standard build using system libraries | Production use with system dependencies |
| `dev` | Build using bundled libraries | When system libraries are unavailable |
| `release` | Optimized build with bundled libraries | Production/distribution |
| `debug` | Debug build with symbols | Development and debugging |
| `sanitize` | Build with AddressSanitizer | Finding memory errors |

Examples:
```bash
# Standard build with system libraries
make all

# Build with bundled libraries
make dev

# Optimized release build
make release

# Debug build
make debug

# Build with sanitizer
make sanitize
```

Sources: [Makefile:46-166]()

## Build Process Architecture

The following diagram illustrates the E9Patch build process architecture and the relationships between components:

```mermaid
flowchart TD
    SRC["Source Files"] --> |"make"| OBJ["Object Files"]
    
    subgraph "Object Files"
        E9P_OBJ["E9Patch Objects\n(e9patch/*.o)"]
        E9T_OBJ["E9Tool Objects\n(e9tool/*.o)"]
        LOADER["E9Loader\n(e9loader_*.c)"]
    end
    
    subgraph "Libraries"
        ZYDIS["Zydis\n(Disassembler)"]
        LIBDW["LibDW\n(DWARF Parser)"]
    end
    
    E9P_OBJ --> E9PATCH["e9patch\n(Backend)"]
    E9T_OBJ --> E9TOOL["e9tool\n(Frontend)"]
    LOADER --> E9P_OBJ
    
    ZYDIS --> E9TOOL
    LIBDW --> E9TOOL
    
    SRC --> |"xxd -i"| LOADER
```

Sources: [Makefile:12-26](), [Makefile:28-40](), [Makefile:70-83]()

## Build Configuration Options

E9Patch's build can be customized using various configuration options:

### Installation Prefix

By default, E9Patch installs to `/usr`. To change this, set the `PREFIX` variable:

```bash
# Build and install to /usr/local
PREFIX=/usr/local make all
```

### Compiler Flags

Custom compiler flags can be passed through the `CXXFLAGS` variable:

```bash
# Build with specific optimization level
CXXFLAGS="-O3 -march=native" make all
```

Sources: [Makefile:7-10]()

## Build System Components

The following diagram shows the key components of the E9Patch build system:

```mermaid
classDiagram
    class Makefile {
        +all()
        +clean()
        +install()
        +dev()
        +release()
        +debug()
        +sanitize()
    }
    
    class build_sh {
        +clean()
        +make_release()
        +display_status()
    }
    
    class e9compile_sh {
        +compile_file()
        +link_file()
        +check_relocations()
        +check_simd()
    }
    
    class e9loader {
        +e9loader_elf.cpp
        +e9loader_pe.cpp
    }
    
    class contrib {
        +libdw/
        +zydis/
    }
    
    Makefile --> e9loader : generates
    Makefile --> contrib : uses
    build_sh --> Makefile : invokes
    e9compile_sh --> Makefile : compiles instrumentation
```

Sources: [Makefile:1-166](), [build.sh:1-38](), [e9compile.sh:1-144]()

## Building the Loaders

E9Patch requires special loader code to be compiled and embedded in the main binaries. The build process handles this automatically:

1. The loader source files (`e9loader_elf.cpp` and `e9loader_pe.cpp`) are compiled
2. The resulting binaries are converted to C arrays using `xxd -i`
3. These C arrays are then included in the final e9patch binary

This process enables E9Patch to inject the appropriate loader code into patched binaries.

Sources: [Makefile:70-83]()

## Building the Examples

E9Patch includes several example instrumentation files that can be compiled using the `e9compile.sh` script:

```bash
# Compile an example instrumentation
./e9compile.sh examples/print.c
```

The script handles compiling the code with appropriate flags for use with E9Patch.

Sources: [e9compile.sh:65-99]()

## Verification

After building, you should verify that the binaries were created correctly:

```bash
# Verify e9patch was built
./e9patch --version

# Verify e9tool was built
./e9tool --version
```

## Installation

To install E9Patch after building:

```bash
# Install to default location (/usr)
sudo make install

# Install to custom location
sudo PREFIX=/usr/local make install
```

The installation process:
1. Installs the binaries (`e9patch`, `e9tool`, `e9compile`)
2. Installs documentation and examples
3. Installs man pages and header files

Sources: [Makefile:85-141]()

## Troubleshooting

### Common Build Issues

1. **Missing dependencies**: Ensure all required dependencies are installed
2. **Compilation errors**: Check that your compiler supports C++11
3. **Library issues**: If system libraries are problematic, try building with `make dev` to use bundled libraries

### Building on Different Systems

E9Patch is primarily designed for Linux systems, but with appropriate dependencies, it can be built on other UNIX-like systems.

Sources: [Makefile:1-166](), [README.md:35-42]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [test/regtest/Makefile](test/regtest/Makefile)
- [test/regtest/stat.exp](test/regtest/stat.exp)
- [test/regtest/stat.in](test/regtest/stat.in)

</details>



## Purpose and Scope

This document describes E9Patch's regression testing framework, which validates the correctness of binary rewriting operations across various scenarios and configurations. The testing system is located in the `test/regtest/` directory and provides automated verification of patching tactics, instruction relocation, and instrumentation behavior.

For information about building E9Patch from source, see [Building from Source](#6.1). For guidance on extending E9Patch with new features that require testing, see [Extending E9Patch](#6.3).

---

## Testing Framework Architecture

The E9Patch testing framework follows a classic regression testing pattern where test cases specify input commands and expected outputs. The system builds specialized test binaries, applies various patching operations, and verifies that the results match expectations.

### System Overview

```mermaid
graph TB
    subgraph "Test Artifacts"
        TestBinaries["Test Binaries<br/>test, test.pie, bugs<br/>test.libc, libtest.so<br/>test_c, test_c.debug"]
        InstModules["Instrumentation Modules<br/>inst, patch, dl<br/>init, fini"]
        Plugins["Test Plugins<br/>example.so"]
        TestRunner["Test Runner<br/>regtest"]
    end
    
    subgraph "Test Cases"
        InFiles[".in Files<br/>Test Commands"]
        ExpFiles[".exp Files<br/>Expected Output"]
        TestData["Test Data<br/>FILE.txt"]
    end
    
    subgraph "Build System"
        RegtestMake["test/regtest/Makefile"]
        E9Compile["e9compile.sh"]
        GCC["gcc/g++"]
    end
    
    subgraph "E9Patch System"
        E9Tool["e9tool"]
        E9Patch["e9patch"]
    end
    
    subgraph "Test Execution"
        RunTests["Execute Test Cases"]
        CompareOutput["Compare Output"]
        Results["Test Results<br/>PASS/FAIL"]
    end
    
    RegtestMake --> GCC
    RegtestMake --> E9Compile
    GCC --> TestBinaries
    E9Compile --> InstModules
    GCC --> Plugins
    GCC --> TestRunner
    RegtestMake --> TestData
    
    TestBinaries --> RunTests
    InstModules --> RunTests
    InFiles --> RunTests
    E9Tool --> RunTests
    E9Patch --> RunTests
    
    RunTests --> CompareOutput
    ExpFiles --> CompareOutput
    CompareOutput --> Results
    
    style RegtestMake fill:#f9f9f9
    style RunTests fill:#e8f4f8
    style Results fill:#e8f8e8
```

**Test Execution Flow**

The test runner (`regtest`) processes test cases by:
1. Reading command specifications from `.in` files
2. Executing the commands with e9tool and e9patch
3. Capturing the output
4. Comparing against expected results in `.exp` files
5. Reporting PASS/FAIL status

Sources: [test/regtest/Makefile](), [test/regtest/stat.in](), [test/regtest/stat.exp]()

---

## Test Directory Structure

```mermaid
graph LR
    TestDir["test/"]
    RegtestDir["test/regtest/"]
    
    Makefile["Makefile"]
    TestSrc["Test Sources<br/>test.s<br/>test_libc.s<br/>libtest.s<br/>bugs.s<br/>test_c.c"]
    InstSrc["Instrumentation<br/>inst.c<br/>patch.cpp<br/>dl.c<br/>init.c<br/>fini.c"]
    TestCases["Test Cases<br/>*.in<br/>*.exp"]
    Runner["regtest.cpp"]
    
    TestDir --> RegtestDir
    RegtestDir --> Makefile
    RegtestDir --> TestSrc
    RegtestDir --> InstSrc
    RegtestDir --> TestCases
    RegtestDir --> Runner
    
    style RegtestDir fill:#f9f9f9
```

The `test/regtest/` directory contains all testing artifacts:

| Component | Purpose | Examples |
|-----------|---------|----------|
| **Test Binaries** | Target programs for rewriting | `test.s`, `test_libc.s`, `bugs.s`, `test_c.c` |
| **Instrumentation** | Patch implementations to test | `inst.c`, `patch.cpp`, `dl.c`, `init.c`, `fini.c` |
| **Test Cases** | Input/output specifications | `stat.in`, `stat.exp` |
| **Test Runner** | Orchestrates test execution | `regtest.cpp` |
| **Build System** | Compiles test artifacts | `Makefile` |

Sources: [test/regtest/Makefile]()

---

## Building Test Artifacts

The regression test Makefile builds a comprehensive set of test binaries with different configurations to validate E9Patch's handling of various binary formats and features.

### Test Binary Build Process

```mermaid
graph TB
    subgraph "Test Binary Compilation"
        TestS["test.s<br/>(Assembly)"]
        BugsS["bugs.s<br/>(Assembly)"]
        TestLibcS["test_libc.s<br/>(Assembly)"]
        LibTestS["libtest.s<br/>(Assembly)"]
        TestCC["test_c.c<br/>(C Source)"]
        
        TestS --> |"gcc -no-pie<br/>-nostdlib"| TestNoPIE["test<br/>(No-PIE)"]
        TestS --> |"gcc -pie<br/>-nostdlib"| TestPIE["test.pie<br/>(PIE)"]
        BugsS --> |"gcc -no-pie<br/>-nostdlib"| Bugs["bugs<br/>(No-PIE)"]
        TestLibcS --> |"gcc -pie"| TestLibc["test.libc<br/>(PIE+libc)"]
        LibTestS --> |"gcc -shared"| LibTest["libtest.so<br/>(Shared Lib)"]
        TestCC --> |"gcc -O2 -pie"| TestC["test_c<br/>(Stripped)"]
        TestCC --> |"gcc -O0 -g"| TestCDebug["test_c.debug<br/>(Debug Info)"]
    end
    
    subgraph "Instrumentation Compilation"
        InstC["inst.c"]
        PatchCpp["patch.cpp"]
        DlC["dl.c"]
        InitC["init.c"]
        FiniC["fini.c"]
        
        InstC --> |"e9compile.sh"| InstBin["inst"]
        PatchCpp --> |"e9compile.sh<br/>-std=c++11"| PatchBin["patch"]
        DlC --> |"e9compile.sh<br/>NO_SIMD_CHECK=1"| DlBin["dl"]
        InitC --> |"e9compile.sh"| InitBin["init"]
        FiniC --> |"e9compile.sh"| FiniBin["fini"]
    end
    
    subgraph "Plugin Compilation"
        ExampleCpp["examples/plugins/<br/>example.cpp"]
        ExampleCpp --> |"g++ -shared<br/>-fPIC"| ExampleSo["example.so"]
    end
    
    subgraph "Test Runner"
        RegtestCpp["regtest.cpp"]
        RegtestCpp --> |"g++ -pie"| RegtestBin["regtest"]
    end
    
    style TestNoPIE fill:#e8f4f8
    style TestPIE fill:#e8f4f8
    style InstBin fill:#f8e8e8
    style ExampleSo fill:#f8f8e8
```

**Binary Configurations Tested**

| Binary | Format | Features | Purpose |
|--------|--------|----------|---------|
| `test` | No-PIE | Custom sections at fixed addresses | Test absolute addressing |
| `test.pie` | PIE | Custom sections, exported symbols | Test position-independent code |
| `bugs` | No-PIE | Edge cases and known issues | Regression testing |
| `test.libc` | PIE | Links with libc | Test library interaction |
| `libtest.so` | Shared | Shared library | Test shared object patching |
| `test_c` | PIE | Stripped, optimized | Test real-world binaries |
| `test_c.debug` | PIE | Debug symbols (DWARF) | Test debug info handling |

Sources: [test/regtest/Makefile:6-22]()

### Build Commands

The Makefile specifies precise compiler flags for each test configuration:

**No-PIE Test Binary**
```
gcc -x assembler-with-cpp -o test test.s -no-pie -nostdlib \
    -Wl,--section-start=.text=0xa000000 -Wl,--section-start=.bss=0xc000000 \
    -Wl,-z -Wl,max-page-size=4096 -DPIE=0
```

Sources: [test/regtest/Makefile:7-9]()

**PIE Test Binary**
```
gcc -x assembler-with-cpp -o test.pie test.s -pie -nostdlib \
    -Wl,--section-start=.text=0xa000000 -Wl,--section-start=.bss=0xc000000 \
    -Wl,-z -Wl,max-page-size=4096 -DPIE=1 \
    -Wl,--export-dynamic
```

Sources: [test/regtest/Makefile:10-13]()

**Instrumentation Module**
```
../../e9compile.sh inst.c -I ../../examples/
```

Sources: [test/regtest/Makefile:23]()

**Test Plugin**
```
g++ -std=c++11 -fPIC -shared -o example.so -O2 \
    ../../examples/plugins/example.cpp -I ../../src/e9tool/
```

Sources: [test/regtest/Makefile:28-29]()

### Special Build Flags

The test binaries use several special compilation flags:

| Flag | Purpose |
|------|---------|
| `-nostdlib` | No standard library linking (for assembly tests) |
| `--section-start=.text=0xa000000` | Fixed text section address for deterministic testing |
| `-Wl,-z -Wl,max-page-size=4096` | Smaller page size for test efficiency |
| `DPIE=0/1` | Preprocessor flag to control PIE-specific code paths |
| `-fcf-protection=none` | Disable control-flow protection if supported |
| `-U_FORTIFY_SOURCE` | Disable fortification for predictable behavior |
| `NO_SIMD_CHECK=1` | Disable SIMD checks in instrumentation |

Sources: [test/regtest/Makefile:1-27]()

---

## Test File Format

Test cases are defined using two file types: `.in` files containing test commands and `.exp` files containing expected output.

### Test Case Structure

```mermaid
graph LR
    InFile[".in File<br/>Test Command"]
    TestRunner["regtest<br/>Test Runner"]
    E9Tool["e9tool"]
    E9Patch["e9patch"]
    PatchedBinary["Patched Binary"]
    Execute["Execute Binary"]
    ActualOutput["Actual Output"]
    ExpFile[".exp File<br/>Expected Output"]
    Compare["Compare"]
    Result["PASS/FAIL"]
    
    InFile --> TestRunner
    TestRunner --> E9Tool
    E9Tool --> E9Patch
    E9Patch --> PatchedBinary
    PatchedBinary --> Execute
    Execute --> ActualOutput
    ActualOutput --> Compare
    ExpFile --> Compare
    Compare --> Result
    
    style InFile fill:#e8f4f8
    style ExpFile fill:#f8e8e8
    style Result fill:#e8f8e8
```

**Input File Format (`.in`)**

Each `.in` file contains a command line for the test runner. The command specifies the test binary, matching patterns, and patching operations:

```
./test -M 'addr == 0xa0001d9' -P 'test_stat("FILE.txt")@patch'
```

Sources: [test/regtest/stat.in:1-2]()

**Format Breakdown:**
- `./test` - Test binary to instrument (resolved by test runner)
- `-M 'addr == 0xa0001d9'` - Match expression (specific instruction address)
- `-P 'test_stat("FILE.txt")@patch'` - Patch specification (call function with argument)

**Expected Output Format (`.exp`)**

The `.exp` file contains the expected stdout/stderr output from executing the patched binary:

```
mode = 100640
size = 4
PASSED
```

Sources: [test/regtest/stat.exp:1-4]()

This output represents:
- File mode information from `stat()` call
- File size information
- Success indicator from test function

### Test Case Categories

Test cases typically fall into these categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| **Tactic Testing** | Verify each patching tactic (T0, B1, B2, T1, T2, T3, B0) | Address-specific patches |
| **Relocation Testing** | Test PC-relative instruction adjustment | Jump/call relocations |
| **CFR Testing** | Validate control-flow recovery | Function boundaries, jump targets |
| **Format Testing** | Test ELF and PE handling | PIE vs no-PIE, stripped binaries |
| **Instrumentation Testing** | Verify call trampolines and metadata | Argument passing, state preservation |
| **Edge Cases** | Test boundary conditions and known bugs | `bugs` binary tests |

Sources: [test/regtest/Makefile](), [test/regtest/stat.in]()

---

## Running Tests

### Manual Test Execution

To build and run the test suite:

```bash
# Build test artifacts
cd test/regtest
make

# Run test runner (if implemented)
./regtest

# Run individual test manually
../../e9tool -M 'addr == 0xa0001d9' -P 'test_stat("FILE.txt")@patch' test
./a.out
```

### Test Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant Make as "make"
    participant GCC as "gcc/g++"
    participant E9Compile as "e9compile.sh"
    participant TestRunner as "regtest"
    participant E9Tool as "e9tool"
    participant E9Patch as "e9patch"
    participant Binary as "Patched Binary"
    
    User->>Make: make
    Make->>GCC: Compile test binaries
    GCC-->>Make: test, test.pie, etc.
    Make->>E9Compile: Compile instrumentation
    E9Compile-->>Make: inst, patch, etc.
    Make->>GCC: Compile regtest
    GCC-->>Make: regtest
    
    User->>TestRunner: ./regtest
    loop For each .in file
        TestRunner->>E9Tool: Read .in command
        E9Tool->>E9Patch: JSON-RPC messages
        E9Patch-->>E9Tool: Success
        E9Tool-->>TestRunner: a.out created
        TestRunner->>Binary: Execute ./a.out
        Binary-->>TestRunner: Actual output
        TestRunner->>TestRunner: Compare with .exp
        alt Output matches
            TestRunner->>User: PASS
        else Output differs
            TestRunner->>User: FAIL (show diff)
        end
    end
```

Sources: [test/regtest/Makefile](), [test/regtest/stat.in](), [test/regtest/stat.exp]()

### Verification Steps

For each test case, the framework verifies:

1. **Patching Success**: E9Patch completes without errors
2. **Binary Validity**: Output binary is valid ELF/PE format
3. **Execution Success**: Patched binary runs without crashes
4. **Output Correctness**: Actual output matches `.exp` file exactly
5. **Side Effects**: File operations, system calls behave correctly

---

## Adding New Tests

To add a new test case to the regression suite:

### Step 1: Create Test Binary (if needed)

Add new test source to `test/regtest/`:

```bash
# For assembly test
gcc -x assembler-with-cpp -o mytest mytest.s -no-pie -nostdlib

# For C test  
gcc -O2 -fPIC -pie -o mytest mytest.c
```

Or add build rules to `test/regtest/Makefile`:

```makefile
mytest: mytest.c
	gcc -O2 -fPIC -pie -o mytest mytest.c -Wl,--export-dynamic
```

### Step 2: Create Instrumentation (if needed)

Write instrumentation module:

```c
// myinst.c
#include "stdlib.c"

void my_function(void) {
    printf("Test output\n");
}
```

Add compilation to Makefile:

```makefile
../../e9compile.sh myinst.c -I ../../examples/
```

### Step 3: Create Test Input File

Create `mytest.in`:

```
./mytest -M 'mnemonic == "call"' -P 'my_function()@myinst'
```

### Step 4: Create Expected Output File

Run the test manually to capture output:

```bash
../../e9tool -M 'mnemonic == "call"' -P 'my_function()@myinst' mytest
./a.out > mytest.exp 2>&1
```

Edit `mytest.exp` to include only expected output (remove any warnings or debug info).

### Step 5: Add to Clean Target

Update Makefile clean target:

```makefile
clean:
	rm -f mytest myinst myinst.o mytest.in mytest.exp ...
```

### Step 6: Test Locally

```bash
cd test/regtest
make
# Run new test manually to verify
```

### Test Case Naming Convention

| Pattern | Purpose |
|---------|---------|
| `tactic_X.in/.exp` | Test specific patching tactic |
| `reloc_X.in/.exp` | Test instruction relocation |
| `format_X.in/.exp` | Test binary format handling |
| `bug_X.in/.exp` | Regression test for specific bug |
| `feature_X.in/.exp` | Test specific feature |

Sources: [test/regtest/Makefile:34-36](), [test/regtest/stat.in](), [test/regtest/stat.exp]()

---

## Test Data and Fixtures

The test framework creates auxiliary files needed by test cases:

```makefile
echo "XXX" > FILE.txt
chmod 0640 FILE.txt
```

Sources: [test/regtest/Makefile:31-32]()

This creates a test file with:
- **Content**: "XXX" (3 bytes + newline = 4 bytes)
- **Permissions**: 0640 (owner read/write, group read)
- **Purpose**: Test file system operations in instrumentation

The test verifies that instrumentation can correctly:
- Open files
- Read file metadata with `stat()`
- Report file attributes (mode, size)

Example verification in `stat.exp`:
```
mode = 100640    # Regular file with 0640 permissions
size = 4         # 4 bytes ("XXX\n")
PASSED
```

Sources: [test/regtest/stat.exp:1-3]()

---

## Example Test Workflow

Here's a complete example of the `stat` test case:

### Test Configuration

```mermaid
graph TB
    subgraph "Test Setup"
        FILE["FILE.txt<br/>Content: XXX<br/>Mode: 0640"]
        TestBin["test binary"]
        PatchMod["patch module<br/>test_stat()"]
    end
    
    subgraph "Test Execution"
        Match["Match: addr == 0xa0001d9"]
        Patch["Patch: test_stat('FILE.txt')@patch"]
        E9Tool["e9tool -M ... -P ..."]
        E9Patch["e9patch (backend)"]
    end
    
    subgraph "Runtime"
        PatchedBin["a.out<br/>(patched binary)"]
        Execute["Execute"]
        StatCall["stat('FILE.txt')"]
        Output["stdout:<br/>mode = 100640<br/>size = 4<br/>PASSED"]
    end
    
    subgraph "Verification"
        Expected["stat.exp:<br/>mode = 100640<br/>size = 4<br/>PASSED"]
        Compare["Compare"]
        Result["PASS"]
    end
    
    FILE --> E9Tool
    TestBin --> E9Tool
    PatchMod --> E9Tool
    Match --> E9Tool
    Patch --> E9Tool
    
    E9Tool --> E9Patch
    E9Patch --> PatchedBin
    
    PatchedBin --> Execute
    Execute --> StatCall
    StatCall --> Output
    
    Output --> Compare
    Expected --> Compare
    Compare --> Result
    
    style FILE fill:#f9f9f9
    style PatchedBin fill:#e8f4f8
    style Result fill:#e8f8e8
```

**Test Input** (`stat.in`):
```
./test -M 'addr == 0xa0001d9' -P 'test_stat("FILE.txt")@patch'
```

**Expected Output** (`stat.exp`):
```
mode = 100640
size = 4
PASSED
```

**Test Execution**:
1. Makefile builds `test` binary and `patch` instrumentation
2. Makefile creates `FILE.txt` with known content/permissions
3. Test runner executes command from `stat.in`
4. E9Tool matches instruction at address `0xa0001d9`
5. E9Tool instruments with call to `test_stat("FILE.txt")` from `patch` module
6. E9Patch applies patching tactics to insert trampoline
7. Patched binary executes, calls `test_stat()` at matched location
8. `test_stat()` calls `stat("FILE.txt")` and prints results
9. Test runner compares output against `stat.exp`
10. Result: PASS (output matches exactly)

Sources: [test/regtest/stat.in:1-2](), [test/regtest/stat.exp:1-4](), [test/regtest/Makefile:31-32]()

---

## Test Maintenance

### Clean Build Artifacts

```bash
cd test/regtest
make clean
```

This removes:
- Compiled test binaries
- Instrumentation modules (`.o` and executable)
- Patched output binaries (`.out`, `.exe`)
- Test logs (`.log`)
- Plugin shared objects

Sources: [test/regtest/Makefile:34-36]()

### Updating Tests

When updating E9Patch functionality:

1. **Verify existing tests still pass** - Ensure no regressions
2. **Add tests for new features** - Cover new match expressions, tactics, etc.
3. **Update expected outputs** - If output format changes intentionally
4. **Add edge cases** - Test boundary conditions and error handling
5. **Document test purpose** - Add comments explaining what each test validates

### Test Coverage Goals

The regression test suite should validate:

- ✓ All patching tactics (T0, B1, B2, T1, T2, T3, B0)
- ✓ Instruction relocation for all PC-relative instructions
- ✓ Both PIE and non-PIE binaries
- ✓ Stripped and debug binaries
- ✓ ELF and PE formats
- ✓ Shared libraries
- ✓ Various instrumentation calling conventions
- ✓ Edge cases and known bugs
- ✓ Performance characteristics (via benchmarks)

Sources: [test/regtest/Makefile]()

---

# Page: Extending E9Patch

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



This page provides guidance for developers who want to extend the E9Patch system with new functionality. It covers the key extension points and mechanisms for adding new features to both the frontend (e9tool) and backend (e9patch) components.

For information about using existing features, see [User Guide](#7). For building from source, see [Building from Source](#6.1).

## Extension Points Overview

The E9Patch system is designed with several extension mechanisms, allowing developers to add new functionality without modifying the core codebase. The main extension points are:

```mermaid
flowchart TD
    subgraph "Extension Points"
        A["Plugin System"] --> |"Custom instrumentation"| E9Tool
        B["New Command-line Options"] --> |"New behaviors"| E9Tool
        C["New Match Expressions"] --> |"Additional matching patterns"| E9Tool
        D["New Patch Actions"] --> |"Novel patching behavior"| E9Tool
        E["New Patching Tactics"] --> |"Optimization strategies"| E9Patch
        F["Custom Trampolines"] --> |"Advanced code injection"| E9Patch
    end
    
    E9Tool --> |"JSON-RPC"| E9Patch
    E9Patch --> RewrittenBinary
```

Sources: [src/e9tool/e9tool.cpp:161-228](), [src/e9patch/e9patch.h:402-479](), [src/e9patch/e9tactics.cpp:39-61]()

## Creating Plugins

The plugin system is the most flexible way to extend E9Patch without modifying the core codebase. Plugins can implement custom matching logic, generate code for patching, and manage data structures.

### Plugin Architecture

```mermaid
flowchart LR
    subgraph "Plugin Architecture"
        direction LR
        API["Plugin API\ne9plugin.h"] --> |"Defines"| Interface
        
        subgraph "Interface"
            Init["e9_plugin_init()"] 
            Match["e9_plugin_match()"]
            Code["e9_plugin_code()"]
            Patch["e9_plugin_patch()"]
            Event["e9_plugin_event()"]
            Fini["e9_plugin_fini()"]
        end
        
        Interface --> |"Implements"| CustomPlugin["Custom Plugin\n(.so file)"]
        
        E9Tool --> |"Loads"| CustomPlugin
        CustomPlugin --> |"Extends"| E9Tool
    end
```

Sources: [src/e9tool/e9plugin.h:31-76](), [src/e9tool/e9tool.cpp:167-221](), [examples/plugins/example.cpp:62-283]()

### Implementing a Plugin

To create a plugin, you need to implement some or all of the following functions:

1. **e9_plugin_init()**: Initializes the plugin and reserves any required resources
2. **e9_plugin_match()**: Determines if an instruction should be patched
3. **e9_plugin_code()**: Generates trampoline code for patching 
4. **e9_plugin_patch()**: Applies custom patches
5. **e9_plugin_event()**: Responds to system events
6. **e9_plugin_fini()**: Cleans up resources when the plugin is unloaded

All functions operate on a `Context` structure that provides access to the current state of the system:

```
struct Context {
    unsigned api;                           // API_VERSION
    const char version[16];                 // E9Tool version
    FILE *out;                              // The output stream
    const std::vector<char *> *argv;        // Plugin command-line args
    void *context;                          // The user context
    const e9tool::ELF * const elf;          // Input ELF file
    const std::vector<e9tool::Instr> *Is;   // All disasm instructions
    ssize_t idx;                            // Current instruction idx
    const e9tool::InstrInfo * const I;      // Current instruction info
    intptr_t id;                            // Current patch ID
}
```

Sources: [src/e9tool/e9plugin.h:46-59](), [examples/plugins/example.cpp:62-95]()

### Example Plugin

The example below shows how to compile and use a plugin:

```
# Compile the plugin
$ g++ -std=c++11 -fPIC -shared -o example.so -O2 examples/plugins/example.cpp -I src/e9tool/

# Use the plugin with e9tool
$ ./e9tool -M 'plugin(example).match()' -P 'plugin(example).patch()' program
```

When implementing a plugin, you can:
- Reserve memory for counters, data structures, or code
- Define trampoline templates for code injection
- Process command-line arguments to customize behavior
- Dynamically decide which instructions to patch
- Generate custom instrumentation code

Sources: [examples/plugins/example.cpp:26-40](), [examples/plugins/example.cpp:62-283]()

## Adding New Command-Line Options

You can extend e9tool's functionality by adding new command-line options in `e9tool.cpp`.

### Steps to Add a New Option:

1. Define a new option constant in the `Option` enum
2. Add the option to the `long_options` array
3. Handle the option in the `switch` statement in the main option parsing loop
4. Implement the behavior for the new option

```mermaid
flowchart TD
    Step1["1. Define option constant"] --> Step2
    Step2["2. Add to long_options array"] --> Step3
    Step3["3. Handle in switch statement"] --> Step4
    Step4["4. Implement behavior"] --> Done["Done"]
```

Sources: [src/e9tool/e9tool.cpp:623-733](), [src/e9tool/e9tool.cpp:754-932]()

### Example: Adding a New Option

For example, to add a new option called `--my-feature`:

1. Add to the `Option` enum:
   ```cpp
   enum Option
   {
       // ... existing options ...
       OPTION_MY_FEATURE,
       // ... other options ...
   };
   ```

2. Add to `long_options` array:
   ```cpp
   static const struct option long_options[] =
   {
       // ... existing options ...
       {"my-feature", required_argument, nullptr, OPTION_MY_FEATURE},
       // ... other options ...
   }
   ```

3. Handle in the `switch` statement:
   ```cpp
   switch (opt)
   {
       // ... existing cases ...
       case OPTION_MY_FEATURE:
           // Implementation for your feature
           break;
       // ... other cases ...
   }
   ```

Sources: [src/e9tool/e9tool.cpp:623-733](), [src/e9tool/e9tool.cpp:754-932]()

## Extending the Matching System

The matching system determines which instructions in the binary should be patched.

### Adding New Match Expressions

To add new matching capabilities:

1. Add new match tokens in the `TokenInfo` array in `e9parser.cpp`
2. Extend the parser to handle new token types and expressions
3. Implement the matching logic for the new expressions

```mermaid
flowchart TD
    subgraph "Matching System Extension"
        direction LR
        Token["Add Token\ne9parser.cpp"] --> Parser["Extend Parser\ne9parser.cpp"]
        Parser --> Logic["Implement Logic\ne9parser.cpp"]
    end
```

Sources: [src/e9tool/e9parser.cpp:47-311](), [src/e9tool/e9tool.cpp:458-468]()

## Extending the Patching System

The patching system defines how matched instructions are modified.

### Adding New Patch Actions

To add new patching capabilities:

1. Define a new patch kind in the `PatchKind` enum
2. Extend the patch parser to recognize your new action
3. Implement the action handler in the patching system

### Creating Custom Trampolines

Trampolines are the primary mechanism for code injection. You can create custom trampolines by:

1. Defining the trampoline template structure
2. Creating the necessary entries to be included in the trampoline
3. Registering the trampoline with the system

```mermaid
flowchart TD
    subgraph "Trampoline Creation"
        Template["Define Trampoline Template"] --> Entries["Create Template Entries"]
        Entries --> Register["Register with System"]
    end
```

Sources: [src/e9patch/e9trampoline.cpp:35-85](), [src/e9patch/e9patch.h:169-186]()

## Adding New Patching Tactics

E9Patch uses various tactics to apply patches efficiently. You can create new patching tactics to optimize for specific scenarios.

### Tactic Types

The existing tactics include:

- B0 (SIGILL): Uses illegal instruction exception handlers
- B1 (Jump): Replaces the instruction with a jump
- B2 (Punned Jump): Uses a specially crafted jump
- T0 (Grouping): Groups instructions for efficient patching
- T1 (Prefixed Punned Jump): B2 with a prefix
- T2 (Successor Eviction): Evicts a successor instruction
- T3 (Neighbor Eviction): Evicts a neighboring instruction

To add a new tactic:

1. Add a new tactic type to the `Tactic` enum
2. Implement the logic for the tactic
3. Add the tactic to the `patch()` function

```mermaid
flowchart LR
    subgraph "Patching Tactics"
        direction TB
        B0["B0 (SIGILL)"]
        B1["B1 (Jump)"]
        B2["B2 (Punned Jump)"]
        T0["T0 (Grouping)"]
        T1["T1 (Prefixed Jump)"]
        T2["T2 (Successor Eviction)"]
        T3["T3 (Neighbor Eviction)"]
        NewTactic["New Tactic"]
    end
    
    Input["Input Binary"] --> Matcher["Instruction Matcher"]
    Matcher --> PatchingSystem["Patching System"]
    PatchingSystem --> Tactics["Tactics Selection"]
    
    Tactics --> B0
    Tactics --> B1
    Tactics --> B2
    Tactics --> T0
    Tactics --> T1
    Tactics --> T2
    Tactics --> T3
    Tactics --> NewTactic
    
    B0 --> Output["Patched Binary"]
    B1 --> Output
    B2 --> Output
    T0 --> Output
    T1 --> Output
    T2 --> Output
    T3 --> Output
    NewTactic --> Output
```

Sources: [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:98-111]()

## Extending the JSON-RPC Interface

The frontend (e9tool) and backend (e9patch) communicate through a JSON-RPC interface. You may need to extend this interface to support new features.

### Adding New Message Types

To add a new message type:

1. Define the message structure in both frontend and backend
2. Implement serialization in the frontend
3. Implement deserialization and handling in the backend

```mermaid
sequenceDiagram
    participant Frontend as e9tool
    participant Backend as e9patch
    
    Frontend->>Frontend: Define new message type
    Frontend->>Frontend: Implement serialization
    Frontend->>Backend: Send JSON-RPC message
    Backend->>Backend: Define message structure
    Backend->>Backend: Implement deserialization
    Backend->>Backend: Handle message
    Backend->>Frontend: Send response (if needed)
```

Sources: [src/e9tool/e9frontend.cpp:132-358](), [src/e9patch/e9api.cpp:254-283]()

## Best Practices for Extension

When extending E9Patch, consider these best practices:

1. **Use plugins for user-facing extensions**: Plugins provide a clean way to add functionality without modifying the core codebase.

2. **Maintain compatibility**: Ensure your extensions work with the existing system and don't break backward compatibility.

3. **Follow the architectural patterns**: Observe how existing features are implemented and follow similar patterns.

4. **Consider performance implications**: E9Patch is designed to be efficient - ensure your extensions don't introduce significant overhead.

5. **Add appropriate error handling**: Add robust error handling to catch and report issues in your extensions.

6. **Document your extensions**: Provide clear documentation for users of your extensions.

## Example: Complete Plugin Implementation

Here's a skeleton of a complete plugin implementation that demonstrates the key extension points:

1. Include the necessary headers
2. Implement `e9_plugin_init()` to initialize resources
3. Implement `e9_plugin_match()` to select instructions
4. Implement `e9_plugin_code()` to generate code
5. Implement `e9_plugin_patch()` to apply patches
6. Implement `e9_plugin_fini()` to clean up resources

The plugin API allows for a wide range of customizations while maintaining a clean separation from the core codebase.

Sources: [examples/plugins/example.cpp:62-283](), [src/e9tool/e9plugin.h:31-76]()

## Summary

E9Patch provides several mechanisms for extending its functionality:

1. **Plugin system**: For custom instrumentation without modifying the core codebase
2. **Command-line options**: To add new user-facing features
3. **Match expressions**: To extend instruction matching capabilities
4. **Patch actions**: To implement new patching behaviors
5. **Patching tactics**: To optimize patch application for specific scenarios
6. **Trampolines**: To inject custom code into the binary
7. **JSON-RPC interface**: To extend the communication between frontend and backend

By understanding these extension points, you can add sophisticated new features to E9Patch while maintaining compatibility with the existing system.

Sources: [src/e9tool/e9tool.cpp:161-228](), [src/e9patch/e9patch.h:402-479](), [src/e9patch/e9tactics.cpp:39-61](), [examples/plugins/example.cpp:62-283]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This guide provides practical information for users instrumenting binaries with E9Patch. It covers command-line usage, common workflows, optimization options, and troubleshooting. For information about building E9Patch from source, see [Building from Source](#6.1). For writing custom instrumentation code, see [Instrumentation](#5). For architectural details about how E9Patch works internally, see [System Architecture](#2).

---

## Basic Command Structure

E9Patch is invoked through the `e9tool` frontend using the following basic pattern:

```bash
e9tool -M <match-expression> -P <patch-specification> <input-binary>
```

**Core Components:**

| Component | Flag | Purpose | Example |
|-----------|------|---------|---------|
| **Match Expression** | `-M` or `--match` | Specifies which instructions to patch | `-M 'asm=/jmp.*/` |
| **Patch Specification** | `-P` or `--patch` | Specifies how to patch matched instructions | `-P print` |
| **Input Binary** | (positional) | Target ELF executable or shared object | `xterm` |
| **Output File** | `-o` or `--output` | Output path (default: `a.out` or `a.so`) | `-o xterm.patched` |

Multiple match/patch pairs can be specified to apply different instrumentations to different instruction sets.

Sources: [doc/e9tool-user-guide.md:39-74](), [README.md:44-68]()

---

## Workflow Overview

The following diagram illustrates the typical E9Patch workflow from user perspective:

```mermaid
graph TB
    User["User"]
    
    subgraph "Input Preparation"
        Binary["Target Binary<br/>(ELF/PE)"]
        MatchSpec["Match Expression<br/>-M 'condition'"]
        PatchSpec["Patch Specification<br/>-P action"]
        InstCode["Instrumentation Code<br/>(optional .c/.cpp)"]
    end
    
    subgraph "Compilation Phase"
        E9Compile["e9compile.sh"]
        InstBinary["Instrumentation Binary<br/>(.so file)"]
    end
    
    subgraph "Rewriting Phase"
        E9Tool["e9tool"]
        Disasm["Disassembly"]
        Matching["Instruction Matching"]
        PatchGen["Patch Generation"]
    end
    
    subgraph "Backend Phase"
        E9Patch["e9patch"]
        Tactics["Patching Tactics"]
        Embedding["Loader Embedding"]
    end
    
    Output["Patched Binary<br/>(a.out/a.so)"]
    Execution["Program Execution"]
    
    User -->|"provides"| Binary
    User -->|"writes"| MatchSpec
    User -->|"writes"| PatchSpec
    User -->|"writes (optional)"| InstCode
    
    InstCode -->|"compiled by"| E9Compile
    E9Compile -->|"produces"| InstBinary
    
    Binary --> E9Tool
    MatchSpec --> E9Tool
    PatchSpec --> E9Tool
    InstBinary -->|"referenced in -P"| E9Tool
    
    E9Tool --> Disasm
    Disasm --> Matching
    Matching --> PatchGen
    PatchGen -->|"JSON-RPC"| E9Patch
    
    E9Patch --> Tactics
    Tactics --> Embedding
    Embedding --> Output
    
    Output --> Execution
```

Sources: [doc/e9tool-user-guide.md:39-74](), [README.md:44-111]()

---

## Common Usage Patterns

### Pattern 1: Print Instrumentation

Print the assembly representation of matching instructions to stderr:

```bash
# Print all jump instructions
e9tool -M jmp -P print xterm

# Print all instructions that modify %rax
e9tool -M 'rax in writes' -P print xterm

# Print all call instructions with Intel syntax
e9tool -M call -P print xterm --syntax=intel
```

**Output during execution:**
```
jz 0x4064d5
jnz 0x4092d0
call 0x405300
```

Sources: [doc/e9tool-user-guide.md:61-85](), [README.md:49-68]()

### Pattern 2: Empty Instrumentation

Insert instrumentation hooks with no side effects (useful for testing overhead):

```bash
# Instrument all conditional jumps with empty trampoline
e9tool -M jcc -P empty xterm

# Instrument all memory access instructions
e9tool -M 'mem.size > 0' -P empty xterm
```

Sources: [doc/e9tool-user-guide.md:72-76](), [README.md:72-76]()

### Pattern 3: Call Instrumentation

Call user-defined instrumentation functions:

```bash
# Compile instrumentation code
e9compile.sh examples/counter.c

# Instrument all jumps with instruction counter
e9tool -M jmp -P 'entry()@counter' xterm

# Run with environment variable
FREQ=10000 ./a.out
```

**Instrumentation function signature:**
```c
void entry(void);  // No arguments
void entry(const void *addr);  // Instruction address
void entry(const void *addr, const uint8_t *instr, size_t size);  // Full context
```

Sources: [doc/e9tool-user-guide.md:87-111](), [README.md:88-111]()

### Pattern 4: Conditional Patching

Apply patches based on runtime conditions:

```bash
# Only instrument if custom function returns non-zero
e9tool -M jmp -P 'if entry()@filter break' xterm

# Conditionally jump to address returned by function
e9tool -M call -P 'if entry()@router goto' xterm
```

Sources: [doc/e9tool-user-guide.md:956-1034]()

---

## Matching Language

The matching language is a Boolean expression DSL for selecting instructions to patch.

### Basic Matching Constructs

```mermaid
graph TB
    subgraph "Match Expression Components"
        Expr["Match Expression"]
        
        subgraph "Value Types"
            Integer["Integer<br/>123, 0x1000"]
            String["String<br/>'mov', 'main'"]
            Register["Register<br/>rax, rbx, xmm0"]
            MemOp["Memory Operand<br/>mem64<0x100(%rsp)>"]
            Set["Set<br/>{rax,rbx,rcx}"]
            Regex["Regular Expression<br/>/jmp.*/"]
        end
        
        subgraph "Variable Attributes"
            Basic["asm, mnemonic, addr<br/>size, section"]
            Operands["op[i], src[i], dst[i]<br/>reg[i], mem[i], imm[i]"]
            OpFields["op[i].type, op[i].size<br/>op[i].base, op[i].index"]
            ControlFlow["BB.addr, BB.entry<br/>F.addr, F.name"]
            Debug["file, line, basename"]
        end
        
        subgraph "Operators"
            Comparison["==, !=, <, <=, >, >="]
            Boolean["and, or, not"]
            Set_Op["in (set membership)"]
            Arithmetic["+, -, *, /, %"]
            Bitwise["&, |, ^, ~, <<, >>"]
        end
    end
    
    Expr --> Value_Types
    Expr --> Variable_Attributes
    Expr --> Operators
```

### Common Matching Examples

| Match Expression | Description |
|------------------|-------------|
| `true` | Match every instruction |
| `asm == /jmp.*/` | Match all jump instructions (regex) |
| `call` | Match all call instructions |
| `jcc` | Match all conditional jump instructions |
| `ret` | Match all return instructions |
| `addr >= 0x400000 and addr < 0x500000` | Match address range |
| `section == ".text"` | Match instructions in .text section |
| `mnemonic == "mov"` | Match specific mnemonic |
| `op.size > 2` | Match instructions with 3+ operands |
| `reg[0] == rax` | First register operand is %rax |
| `mem[0].base == rsp` | Memory operand uses %rsp as base |
| `rax in writes` | Instruction writes to %rax |
| `{rax,rbx} in reads` | Instruction reads both %rax and %rbx |
| `op[0] == op[1]` | First two operands are identical |
| `size == 2` | 2-byte instruction |
| `BB.entry` | First instruction in basic block |
| `F.name == "malloc"` | Instruction in function named "malloc" |

Sources: [doc/e9tool-user-guide.md:223-781](), [src/e9tool/e9parser.cpp:47-373]()

### Instruction Specifiers

Reference instructions relative to the current instruction:

```
I[offset]   - Instruction set (all instructions)
BB[offset]  - Basic block set (requires -CFR)
F[offset]   - Function set (requires -CFR)
```

**Examples:**
```bash
# Match conditional jumps preceded by comparison
e9tool -M 'jcc and BB[-1].mnemonic == "cmp"' -P print xterm

# Match function entry points
e9tool -M 'F.entry' -P print xterm

# Match instructions followed by a return
e9tool -M 'I[1].ret' -P print xterm
```

Sources: [doc/e9tool-user-guide.md:660-698]()

---

## Patching Language

The patching language specifies how to modify matched instructions.

### Patch Position

Patches can be inserted at three positions:

| Position | Keyword | Behavior |
|----------|---------|----------|
| **Before** | `before` | Execute patch before instruction, then execute instruction |
| **Replace** | `replace` | Replace instruction with patch (default) |
| **After** | `after` | Execute instruction, then execute patch |

**Example:**
```bash
# Print after executing the instruction
e9tool -M ret -P 'after print' xterm

# Replace instruction with custom code
e9tool -M nop -P 'replace entry()@handler' xterm
```

Sources: [doc/e9tool-user-guide.md:823-848]()

### Builtin Trampolines

| Trampoline | Description |
|------------|-------------|
| `empty` | No-op instrumentation (minimal overhead) |
| `print` | Print instruction assembly to stderr |
| `trap` | Trigger SIGTRAP (debugger breakpoint) |
| `break` | Skip instruction and continue |
| `exit(code)` | Terminate process with exit code |
| `signal(sig)` | Raise signal (e.g., SIGILL, SIGSEGV) |

Sources: [doc/e9tool-user-guide.md:857-881]()

### Call Trampolines

Call user-defined instrumentation functions with metadata about the instruction:

```bash
# Basic syntax
e9tool -M <match> -P 'entry(<args>)@<binary>' <input>
```

**Argument Types:**

| Argument | Type | Description |
|----------|------|-------------|
| `addr` | `const void *` | Instruction virtual address |
| `asm` | `const char *` | Assembly string representation |
| `base` | `const void *` | ELF base address |
| `instr` | `const uint8_t *` | Instruction bytes |
| `next` | `const void *` | Next instruction address |
| `offset` | `off_t` | ELF file offset |
| `size` | `size_t` | Instruction size in bytes |
| `target` | `const void *` | Jump/call target (if static) |
| `&reg` | Register pointer | Pass register by pointer (e.g., `&rax`) |
| `op[i]` | Operand value | Pass operand value |
| `&op[i]` | Operand pointer | Pass operand by pointer |
| `state` | `const void *` | Full CPU state snapshot |

**Example with arguments:**
```bash
# Pass instruction address, bytes, and size
e9tool -M jmp -P 'entry(addr,instr,size,asm)@print' xterm
```

Sources: [doc/e9tool-user-guide.md:882-1301]()

---

## Optimization Levels

E9Tool supports multiple optimization levels that control the performance of the rewritten binary:

```bash
e9tool -O<level> -M <match> -P <patch> <binary>
```

| Level | Option | Performance | Coverage | Description |
|-------|--------|-------------|----------|-------------|
| **-O0** | `-O0` | Low | Good | Disable all optimizations |
| **-O1** | `-O1` | Medium | Good | Conservative performance optimization |
| **-O2** | `-O2` (default) | High | Good | Aggressive performance optimization |
| **-O3** | `-O3` | Highest | Good | Very aggressive optimization |
| **-Os** | `-Os` | Medium | Good | Optimize for binary size |

**Recommendation:** Use the default `-O2` for most cases. Use `-O3` for maximum performance when patching coverage is sufficient.

Sources: [doc/e9tool-user-guide.md:77-88]()

---

## Rewriting Modes

E9Patch supports three rewriting modes with different trade-offs:

### Mode Comparison Table

| Mode | Option | Performance | Robustness | Coverage | Use Case |
|------|--------|-------------|------------|----------|----------|
| **Default** | (none) | ★★☆ | ★★★ | ★★☆ | Production, maximum robustness |
| **CFR** | `-CFR` | ★★★ | ★½☆ | ★★½ | Performance-critical, well-formed binaries |
| **100%** | `-100` | ☆☆☆ | ★★★ | ★★★ | Full coverage required, performance acceptable |

### Default Mode

Classic binary rewriting without control-flow recovery. Most robust and reliable.

```bash
# Standard rewriting
e9tool -M jmp -P print xterm
```

**Characteristics:**
- No CFR analysis required
- Conservative patching strategy
- Maximum compatibility
- Moderate performance
- Good but not complete coverage

Sources: [doc/e9tool-user-guide.md:103-114]()

### CFR Mode (Control-Flow Recovery)

Enables control-flow recovery analysis for improved performance and coverage:

```bash
# Enable CFR mode
e9tool -CFR -M jmp -P print xterm
```

**Advantages:**
- Faster rewritten binary (up to 2x improvement)
- Higher patching coverage
- Faster rewriting process
- Enables BB.* and F.* matching attributes

**Caveats:**
- Heuristic-based CFR may be incomplete
- Potential rewriting errors in edge cases
- Not suitable for obfuscated or hand-crafted assembly
- May fail on binaries mixing code and data

Sources: [doc/e9tool-user-guide.md:143-161]()

### 100% Mode (Full Coverage)

Ensures every matched instruction is patched, even at significant performance cost:

```bash
# Enable full coverage mode
e9tool -100 -M jmp -P print xterm

# Combine with CFR for best of both
e9tool -100 -CFR -M jmp -P print xterm
```

**Mechanism:**
- Uses illegal opcodes (`int3`, `ud2`) for unpatchable instructions
- Installs SIGILL signal handler for trap handling
- Binary search in trap table for instruction lookup

**Caveats:**
- **Significant performance overhead** (orders of magnitude slower)
- Program cannot install its own SIGILL handler (errno=ENOSYS)
- May still fail to reach 100% due to address space exhaustion
- Breaks transparency for SIGILL-dependent programs

**Use Cases:**
- Debugging and analysis tools
- Coverage-critical instrumentation
- Test environments where performance is acceptable

Sources: [doc/e9tool-user-guide.md:163-188]()

---

## Compression Control

Control the output binary size and memory mapping count:

```bash
e9tool -c <level> -M <match> -P <patch> <binary>
```

| Level | Mappings | Binary Size | Description |
|-------|----------|-------------|-------------|
| `0` | Fewest | Largest | Minimal compression |
| `5` | Moderate | Moderate | Balanced |
| `9` (default) | Most | Smallest | Maximum compression |

**Trade-off:**
- Higher compression = smaller binary + more mmap() calls (potentially thousands)
- Lower compression = larger binary + fewer mmap() calls

**Recommendation:** Use default `-c9` unless the binary fails to load due to excessive mappings.

Sources: [doc/e9tool-user-guide.md:90-101]()

---

## Input/Output Control

### Disassembly Override

Override the default linear disassembler with external disassembly:

```bash
# Use custom disassembly from CSV file
e9tool --use-disasm disasm.csv -M <match> -P <patch> <binary>
```

**File Format:** Single-column CSV file with instruction addresses (one per line):
```
0x400500
0x400507
0x40050a
...
```

**Use Cases:**
- Binaries mixing code and data in `.text`
- Integration with advanced disassemblers (IDA Pro, Ghidra)
- Working around linear disassembly limitations

Sources: [doc/e9tool-user-guide.md:190-205]()

### Control-Flow Override

Override the internal CFR analysis with external CFR data:

```bash
# Use custom CFR targets from CSV file
e9tool --use-targets targets.csv -M <match> -P <patch> <binary>
```

**File Format:** CSV file with one or two columns:
```
address[,is_function]
```

**Example:**
```
0x400500,1    # Function entry
0x400520,0    # Basic block entry
0x400540,1    # Function entry
```

**Behavior:**
- First column: Jump/call target addresses
- Second column (optional): `1` = function entry, `0` = basic block only
- Affects matching with `BB.*` and `F.*` attributes only
- Does **not** affect E9Patch's internal CFR (controlled by `-CFR`)

Sources: [doc/e9tool-user-guide.md:206-221]()

### Exclusion Ranges

Exclude address ranges from disassembly and rewriting:

```bash
e9tool -E <range> -M <match> -P <patch> <binary>
# or
e9tool --exclude <range> -M <match> -P <patch> <binary>
```

**Range Syntax:**
```
RANGE ::= ADDR [..ADDR]
ADDR  ::= value [+ offset]
value ::= integer | symbol | section[.start|.end]
```

**Examples:**
```bash
# Exclude specific address range
e9tool -E '0x401000..0x402000' -M true -P print xterm

# Exclude from .text start to ChromeMain function
e9tool -E '.text..ChromeMain' -M true -P print xterm

# Exclude .plt section entirely
e9tool -E '.plt' -M true -P print xterm

# Exclude malloc PLT entry (16 bytes)
e9tool -E 'malloc..malloc+16' -M true -P print xterm
```

**Semantics:**
- Range `[LB..UB)` - excludes `[LB, UB)`, resumes at `UB`
- Single address `LB` implies `[LB..LB)` (zero-length range)
- No disassembly occurs in excluded ranges

**Use Cases:**
- Data embedded in `.text` section
- Problematic code sections
- Performance optimization (skip uninteresting code)

Sources: [doc/e9tool-user-guide.md:783-821]()

---

## CSV Integration

Import external analysis data for matching:

```bash
# Match against CSV data
e9tool -M 'mydata[0] == 1 and mydata[2] == "important"' -P print xterm
```

**File Format:** `mydata.csv` with first column as address:
```
address,column1,column2,column3
0x400100,1,Monday,0xaaa
0x400105,2,Tuesday,0xbbb
0x40010a,3,Wednesday,0xccc
```

**Access Pattern:**
- `mydata[0]` = address of current row (e.g., `0x400105`)
- `mydata[1]` = first data column (e.g., `2`)
- `mydata[2]` = second data column (e.g., `"Tuesday"`)

**Value Types:**
- Integers: parsed as `intptr_t`
- Strings: enclosed in quotes, preserved as `const char *`

**Use Cases:**
- Integration with external analysis tools
- Taint analysis results
- Control-flow information from specialized analyzers
- Custom metrics from profiling tools

Sources: [doc/e9tool-user-guide.md:700-726]()

---

## Troubleshooting Common Issues

### Issue 1: Rewriting Fails with "insufficient space" Error

**Symptom:**
```
error: failed to find sufficient virtual address space for trampolines
```

**Causes:**
- Address space exhaustion (especially with `-100` mode)
- Large number of patches
- Complex instrumentation code

**Solutions:**
1. Reduce number of patches with more specific matching:
   ```bash
   # Instead of matching everything
   e9tool -M true -P 'entry()@handler' binary
   
   # Match only specific instructions
   e9tool -M 'F.entry' -P 'entry()@handler' binary
   ```

2. Disable 100% mode if not needed:
   ```bash
   # Remove -100 flag
   e9tool -M jmp -P print binary  # Without -100
   ```

3. Reduce compression level:
   ```bash
   # Try lower compression
   e9tool -c 0 -M jmp -P print binary
   ```

Sources: [doc/e9tool-user-guide.md:163-183]()

### Issue 2: Patched Binary Crashes or Behaves Incorrectly

**Symptom:** Segmentation fault, illegal instruction, or incorrect behavior

**Diagnosis Steps:**

1. **Test with empty instrumentation:**
   ```bash
   e9tool -M <match> -P empty binary
   ./a.out
   ```
   If this crashes, the problem is with matching/patching strategy, not instrumentation code.

2. **Test with print instrumentation:**
   ```bash
   e9tool -M <match> -P print binary
   ./a.out 2>&1 | head -20
   ```
   Verify which instructions are being patched.

3. **Use default mode instead of CFR:**
   ```bash
   # Remove -CFR flag
   e9tool -M <match> -P <patch> binary
   ```

4. **Check for excluded ranges:**
   ```bash
   # Exclude data sections if binary mixes code/data
   e9tool -E '.rodata' -M <match> -P <patch> binary
   ```

**Common Causes:**
- CFR mode on obfuscated/hand-written assembly
- Patching data instead of code
- Instrumentation code corrupts program state
- Register clobbering in naked ABI

Sources: [doc/e9tool-user-guide.md:143-161]()

### Issue 3: Poor Performance After Patching

**Symptom:** Rewritten binary runs much slower than expected

**Solutions:**

1. **Use higher optimization level:**
   ```bash
   e9tool -O3 -M <match> -P <patch> binary
   ```

2. **Enable CFR mode (if binary is well-formed):**
   ```bash
   e9tool -CFR -O3 -M <match> -P <patch> binary
   ```

3. **Remove 100% mode if enabled:**
   ```bash
   # 100% mode has severe performance overhead
   e9tool -M <match> -P <patch> binary  # Without -100
   ```

4. **Reduce instrumentation frequency:**
   ```bash
   # Instead of every instruction
   e9tool -M 'random % 100 == 0' -P <patch> binary  # 1% sampling
   
   # Or only at function entries
   e9tool -M 'F.entry' -P <patch> binary
   ```

5. **Use naked ABI (if safe):**
   ```bash
   # Naked ABI avoids register save/restore overhead
   e9tool -M <match> -P 'naked entry()@handler' binary
   ```

Sources: [doc/e9tool-user-guide.md:1173-1202](), [doc/e9tool-user-guide.md:77-88]()

### Issue 4: Undefined Matching Attributes

**Symptom:**
```
warning: attribute undefined for instruction at 0x400123
```

**Cause:** Using optional attributes not available for all instructions

**Examples of undefined attributes:**
- `op[3]` when instruction has only 2 operands
- `mem[0].base` when operand is not a memory operand
- `target` for indirect jumps
- `F.name` for stripped binaries or non-function code
- `file`, `line` when binary not compiled with `-g`

**Solution:** Use `defined()` operator:
```bash
# Check if attribute is defined
e9tool -M 'defined(target) and target == &malloc' -P print binary

# Check for debug info
e9tool -M 'defined(file) and file == "main.c"' -P print binary

# Check operand exists
e9tool -M 'defined(op[3])' -P print binary
```

Sources: [doc/e9tool-user-guide.md:605-624]()

### Issue 5: Cannot Install Signal Handler (100% Mode)

**Symptom:**
```
sigaction(SIGILL, ...): Function not implemented (errno=ENOSYS)
```

**Cause:** 100% mode intercepts SIGILL and prevents program from installing handlers

**Solution:** This is expected behavior in 100% mode. Options:

1. **Remove 100% mode if full coverage not required:**
   ```bash
   e9tool -M <match> -P <patch> binary  # Without -100
   ```

2. **Accept the limitation** - program cannot use SIGILL
3. **Patch the program** to use a different signal if possible

Sources: [doc/e9tool-user-guide.md:176-180]()

### Issue 6: Binary Size Explosion

**Symptom:** Output binary much larger than input

**Cause:** Low compression or many patches

**Solutions:**

1. **Increase compression:**
   ```bash
   e9tool -c 9 -M <match> -P <patch> binary  # Maximum compression
   ```

2. **Use optimization for size:**
   ```bash
   e9tool -Os -c 9 -M <match> -P <patch> binary
   ```

3. **Reduce number of patches:**
   ```bash
   # Use more selective matching
   e9tool -M 'BB.entry' -P <patch> binary  # Only BB entries
   ```

Sources: [doc/e9tool-user-guide.md:90-101]()

---

## Help and Version Information

```bash
# Display help message
e9tool --help

# Display version
e9tool --version

# Display available options
e9tool -h
```

Sources: [doc/e9tool-user-guide.md:74]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



## Purpose and Scope

This page provides a practical introduction to using E9Patch through the `e9tool` frontend. It covers the basic command-line interface, simple instruction matching, applying patches, and running instrumented binaries. This material is intended for users who want to get started quickly with common rewriting tasks.

For advanced features like optimization levels, rewriting modes (CFR, full coverage), and performance tuning, see [Advanced Usage](#7.2). For troubleshooting and common issues, see [Common Issues and Solutions](#7.3).

---

## Overview of the Basic Workflow

The typical E9Patch workflow consists of three steps: analyzing the target binary with match expressions, specifying patches to apply, and executing the rewritten binary.

```mermaid
graph LR
    Input["Input Binary<br/>(ELF/PE)"]
    E9Tool["e9tool<br/>Frontend"]
    Output["Patched Binary<br/>(a.out / a.so)"]
    Execute["Execute<br/>Patched Binary"]
    
    Input -->|"Binary file path"| E9Tool
    E9Tool -->|"-M MATCH<br/>-P PATCH"| E9Tool
    E9Tool -->|"Generates"| Output
    Output -->|"Run normally"| Execute
    
    Execute -->|"Instrumentation<br/>executes"| Execute
```

**Sources:** [README.md:44-69](), [doc/e9tool-user-guide.md:39-74]()

---

## Command-Line Structure

The `e9tool` command accepts a target binary and one or more match/patch pairs. The basic syntax is:

```bash
e9tool -M MATCH -P PATCH binary
```

Where:
- `binary` is the input binary to rewrite (executable or shared object)
- `-M MATCH` specifies which instructions to match (using the matching language)
- `-P PATCH` specifies how to patch the matched instructions (using the patching language)
- Multiple `-M`/`-P` pairs can be specified for different instrumentation rules

```mermaid
graph TD
    Command["e9tool command"]
    Match["-M MATCH<br/>Match Expression"]
    Patch["-P PATCH<br/>Patch Specification"]
    Binary["binary<br/>Input File"]
    Output["Output<br/>(a.out or a.so)"]
    
    Command --> Match
    Command --> Patch
    Command --> Binary
    Command --> Output
    
    Match -->|"Evaluated by<br/>parseMatch()"| MatchParser["src/e9tool/e9action.cpp<br/>parseMatch()"]
    Patch -->|"Evaluated by<br/>parsePatch()"| PatchParser["src/e9tool/e9action.cpp<br/>parsePatch()"]
```

**Sources:** [doc/e9tool-user-guide.md:46-57](), [src/e9tool/e9action.cpp:475-476]()

---

## First Example: Printing Instructions

The simplest example instruments jump instructions to print their assembly representation:

```bash
./e9tool -M jmp -P print xterm
```

This command:
1. Matches all jump instructions (`-M jmp`)
2. Applies the `print` builtin patch (`-P print`)
3. Writes the patched binary to `a.out`

Running the patched binary produces output like:

```bash
./a.out
jz 0x4064d5
jz 0x452c36
jnz 0x4092d0
...
```

**Sources:** [README.md:49-65](), [doc/e9tool-user-guide.md:61-73]()

---

## Basic Matching Expressions

The matching language selects which instructions to instrument. Match expressions can reference instruction attributes and use Boolean operators.

### Common Match Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `true` | Boolean | Match every instruction |
| `false` | Boolean | Match no instructions |
| `jmp` | Boolean | True for jump instructions |
| `jcc` | Boolean | True for conditional jumps |
| `call` | Boolean | True for call instructions |
| `ret` | Boolean | True for return instructions |
| `asm` | String | Assembly string representation |
| `mnemonic` | String | Instruction mnemonic |
| `addr` | Integer | Virtual address |
| `offset` | Integer | File offset |
| `size` | Integer | Instruction size in bytes |

**Sources:** [doc/e9tool-user-guide.md:356-572](), [src/e9tool/e9action.cpp:434-611]()

### Match Expression Examples

**Match by instruction type:**
```bash
-M jmp        # All jumps
-M call       # All calls
-M ret        # All returns
-M jcc        # Conditional jumps only
```

**Match by mnemonic:**
```bash
-M 'mnemonic == "mov"'    # Only MOV instructions
-M 'mnemonic == "xor"'    # Only XOR instructions
```

**Match by address range:**
```bash
-M 'addr >= 0x400000 and addr <= 0x500000'
```

**Match using regular expressions:**
```bash
-M 'asm == /xor.*/'           # Assembly matches regex
-M 'asm == /mov.*%rax.*/'     # MOV with RAX register
```

**Match by operand count:**
```bash
-M 'op.size == 2'    # Instructions with exactly 2 operands
-M 'op.size > 1'     # Instructions with more than 1 operand
```

```mermaid
graph TD
    MatchExpr["Match Expression<br/>(-M flag)"]
    Parser["Parser::getToken()<br/>e9parser.cpp"]
    Eval["matchEval()<br/>e9action.cpp"]
    Result["Boolean Result"]
    
    MatchExpr -->|"Tokenized by"| Parser
    Parser -->|"Parsed into<br/>MatchExpr tree"| Eval
    Eval -->|"Evaluated against<br/>InstrInfo"| Result
    
    Attributes["Match Attributes:<br/>MATCH_JMP, MATCH_CALL<br/>MATCH_ASSEMBLY, MATCH_MNEMONIC<br/>MATCH_ADDRESS, MATCH_SIZE"]
    Eval -.->|"References"| Attributes
```

**Sources:** [doc/e9tool-user-guide.md:223-781](), [src/e9tool/e9parser.cpp:461-665](), [src/e9tool/e9action.h:172-240]()

---

## Basic Patching Specifications

The patching language specifies what action to perform on matched instructions. Patches can be builtin trampolines or calls to custom instrumentation.

### Builtin Patch Types

| Patch | Description |
|-------|-------------|
| `print` | Print the instruction's assembly string to stderr |
| `empty` | Insert empty instrumentation (no-op, for testing) |
| `trap` | Replace with a trap instruction (INT3) |
| `break` | Insert a debugger breakpoint |
| `exit(N)` | Exit the program with status code N |
| `signal(N)` | Send signal N to the process |

**Sources:** [doc/e9tool-user-guide.md:823-869](), [src/e9tool/e9action.h:392-402]()

### Builtin Patch Examples

**Print instrumentation:**
```bash
./e9tool -M jmp -P print xterm
```

**Empty instrumentation (overhead measurement):**
```bash
./e9tool -M call -P empty xterm
```

**Exit on specific instruction:**
```bash
./e9tool -M 'addr == 0x401234' -P 'exit(99)' program
```

**Trap on function entry:**
```bash
./e9tool -M 'call and target == &malloc' -P trap program
```

```mermaid
graph TD
    PatchSpec["-P PATCH<br/>Patch Specification"]
    PatchKind["PatchKind<br/>(enum)"]
    Trampoline["Trampoline<br/>Generation"]
    Output["JSON-RPC to<br/>e9patch"]
    
    PatchSpec -->|"Parsed into"| PatchKind
    PatchKind -->|"PATCH_PRINT"| Print["print builtin"]
    PatchKind -->|"PATCH_EMPTY"| Empty["empty builtin"]
    PatchKind -->|"PATCH_TRAP"| Trap["trap builtin"]
    PatchKind -->|"PATCH_CALL"| Call["Call trampoline"]
    
    Print --> Trampoline
    Empty --> Trampoline
    Trap --> Trampoline
    Call --> Trampoline
    
    Trampoline --> Output
```

**Sources:** [doc/e9tool-user-guide.md:823-869](), [src/e9tool/e9action.h:392-455]()

---

## Output and Execution

### Output Files

By default, `e9tool` writes the patched binary to:
- `a.out` for executables
- `a.so` for shared objects

You can specify a custom output file with the `-o` option:

```bash
./e9tool -M jmp -P print -o patched_xterm xterm
```

### Running Patched Binaries

Patched binaries are drop-in replacements for the original. Simply execute them normally:

```bash
# After patching
./e9tool -M jmp -P print xterm

# Run the patched binary
./a.out
```

For shared objects, use `LD_PRELOAD` or link them as usual:

```bash
# Patch a shared library
./e9tool -M call -P print libc.so.6

# Preload the patched version
LD_PRELOAD=./a.so program
```

```mermaid
graph LR
    Input["Input Binary<br/>(e.g., xterm)"]
    E9Tool["e9tool -M jmp -P print"]
    Output["a.out<br/>(patched binary)"]
    Loader["e9loader<br/>(embedded)"]
    Runtime["Program Execution<br/>with instrumentation"]
    
    Input --> E9Tool
    E9Tool -->|"Generates"| Output
    Output -->|"Contains"| Loader
    Output -->|"Execute"| Runtime
    Loader -->|"Initializes<br/>at startup"| Runtime
```

**Sources:** [doc/e9tool-user-guide.md:58-60](), [README.md:54-65]()

---

## Combining Match and Patch Expressions

Multiple match/patch pairs can be specified to apply different instrumentation to different instruction classes:

```bash
# Print jumps, trap on calls to malloc
./e9tool \
  -M jmp -P print \
  -M 'call and target == &malloc' -P trap \
  program
```

Match expressions can be combined with Boolean operators:

```bash
# Match jumps OR calls
./e9tool -M 'jmp or call' -P print program

# Match calls excluding specific functions
./e9tool -M 'call and not (target == &printf)' -P print program

# Match instructions in address range
./e9tool -M 'jmp and addr >= 0x400000 and addr < 0x500000' -P print program
```

**Sources:** [doc/e9tool-user-guide.md:223-352]()

---

## Common Usage Patterns

### Pattern 1: Instruction Counting

Match all instructions and count them:

```bash
# Match everything
./e9tool -M true -P print program | wc -l
```

### Pattern 2: Function Entry Tracing

Match function entries using symbol information:

```bash
# Match calls to specific functions
./e9tool -M 'call and target == &main' -P print program
```

### Pattern 3: Conditional Jump Analysis

Instrument only conditional branches:

```bash
# All conditional jumps
./e9tool -M jcc -P print program
```

### Pattern 4: Address Range Instrumentation

Instrument instructions in a specific code section:

```bash
# Match .text section
./e9tool -M 'section == ".text"' -P print program

# Match address range
./e9tool -M 'addr >= .text.start and addr < .text.end' -P print program
```

```mermaid
graph TD
    UserTask["User Task"]
    MatchExpr["Match Expression"]
    PatchExpr["Patch Specification"]
    Result["Instrumented Binary"]
    
    UserTask -->|"Count instructions"| Count["M: true<br/>P: print"]
    UserTask -->|"Trace function calls"| Trace["M: call<br/>P: print"]
    UserTask -->|"Analyze branches"| Branch["M: jcc<br/>P: print"]
    UserTask -->|"Profile section"| Section["M: section == '.text'<br/>P: print"]
    
    Count --> MatchExpr
    Trace --> MatchExpr
    Branch --> MatchExpr
    Section --> MatchExpr
    
    MatchExpr --> Result
    PatchExpr --> Result
```

**Sources:** [README.md:71-110](), [doc/e9tool-user-guide.md:728-781]()

---

## Viewing Available Options

For a complete list of command-line options:

```bash
./e9tool --help
```

Key options include:
- `-M MATCH` / `--match MATCH` - Specify match expression
- `-P PATCH` / `--patch PATCH` - Specify patch specification
- `-o FILE` / `--output FILE` - Output file path
- `-O LEVEL` - Optimization level (0-3, s)
- `--help` - Show help message

**Sources:** [doc/e9tool-user-guide.md:74](), [README.md:66-68]()

---

## Next Steps

Once you are comfortable with basic matching and patching:

1. **Write custom instrumentation** - For calling custom C/C++ functions from instrumented code, see the instrumentation section [Call Trampolines](#5.1)
2. **Optimize performance** - For advanced optimization levels and rewriting modes, see [Advanced Usage](#7.2)
3. **Handle complex binaries** - For control-flow recovery and full coverage modes, see [Advanced Usage](#7.2)

**Sources:** [doc/e9tool-user-guide.md:1-221]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch.1](doc/e9patch.1)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [doc/e9tool.1](doc/e9tool.1)
- [src/e9patch/e9CFR.cpp](src/e9patch/e9CFR.cpp)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9cfg.cpp](src/e9tool/e9cfg.cpp)
- [src/e9tool/e9csv.cpp](src/e9tool/e9csv.cpp)
- [src/e9tool/e9csv.h](src/e9tool/e9csv.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9misc.cpp](src/e9tool/e9misc.cpp)
- [src/e9tool/e9misc.h](src/e9tool/e9misc.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This page covers advanced E9Tool features for users who are familiar with basic binary rewriting workflows. It focuses on optimization strategies, rewriting modes, external tool integration via CSV files, and performance tuning options.

For basic usage examples and getting started information, see [Basic Usage](#7.1). For troubleshooting and common problems, see [Common Issues and Solutions](#7.3).

---

## Optimization Levels

E9Tool provides several optimization levels that control the trade-off between rewriting speed, output binary size, and runtime performance of the rewritten binary. These are specified using the `-O` flag.

### Optimization Level Comparison

| Level | Rewriting Speed | Output Size | Runtime Performance | Use Case |
|-------|----------------|-------------|---------------------|----------|
| `-O0` | Fastest | Largest | Slowest | Debugging, rapid iteration |
| `-O1` | Fast | Large | Good | Conservative optimization |
| `-O2` | Moderate | Moderate | Very Good | Default, balanced performance |
| `-O3` | Slow | Small | Best | Production, performance-critical |
| `-Os` | Slow | Smallest | Good | Size-constrained environments |

**Default**: `-O2` (balanced optimization)

### Example Usage

```bash
# Disable optimization for faster rewriting during development
e9tool -O0 -M 'true' -P 'print' binary

# Optimize aggressively for production
e9tool -O3 -M 'call' -P 'entry()@instrument.so' binary

# Minimize output binary size
e9tool -Os -M 'jmp' -P 'print' binary
```

### Backend Optimization Options

E9Tool passes optimization flags to the E9Patch backend, which implements several optimization techniques:

```mermaid
graph TB
    subgraph "E9Tool Optimization Selection"
        OptFlag["-O Level"]
    end
    
    subgraph "E9Patch Backend Optimizations"
        Peephole["Jump Peephole<br/>-Opeephole"]
        Order["Trampoline Ordering<br/>-Oorder"]
        Prologue["Prologue Batching<br/>-Oprologue=N"]
        Epilogue["Epilogue Batching<br/>-Oepilogue=N"]
        ScratchStack["Scratch Stack<br/>-Oscratch-stack"]
    end
    
    subgraph "Output Characteristics"
        Size["Binary Size"]
        Speed["Runtime Speed"]
        Mappings["Number of mmap() Calls"]
    end
    
    OptFlag -->|"-O3 enables"| Peephole
    OptFlag -->|"-O2/O3 enables"| Order
    OptFlag -->|"-O3 sets"| Prologue
    OptFlag -->|"-O3 sets"| Epilogue
    
    Peephole -->|"Reduces"| Size
    Peephole -->|"Improves"| Speed
    Order -->|"Improves"| Peephole
    Prologue -->|"Enables more"| Peephole
    Epilogue -->|"Enables more"| Peephole
```

**Sources**: [doc/e9tool-user-guide.md:77-88](), [doc/e9patch.1:47-96]()

---

## Compression Levels

The compression level controls how aggressively E9Patch packs trampolines into physical memory pages. This is specified using the `-c` option with values from 0 (no compression) to 9 (maximum compression).

### Compression Trade-offs

```mermaid
graph LR
    subgraph "Low Compression (-c 0..3)"
        LowComp["Fewer Mappings<br/>Larger Files"]
    end
    
    subgraph "Medium Compression (-c 4..6)"
        MedComp["Balanced<br/>Moderate Size"]
    end
    
    subgraph "High Compression (-c 7..9)"
        HighComp["Many Mappings<br/>Smaller Files"]
    end
    
    LowComp -->|"Trade"| MedComp
    MedComp -->|"Trade"| HighComp
    
    LowComp -.->|"Fast mmap()"| Runtime1["Runtime Initialization"]
    HighComp -.->|"Slow mmap()"| Runtime2["Runtime Initialization"]
```

### Compression Level Characteristics

| Level | Output Size | Mappings | Initialization Time | Recommended For |
|-------|-------------|----------|---------------------|-----------------|
| 0-3 | Largest | Fewest (10s-100s) | Fastest | Size not a concern, many patches |
| 4-6 | Moderate | Moderate (100s) | Moderate | Balanced use cases |
| 7-9 | Smallest | Many (1000s) | Slowest | Size-critical, few patches |

**Default**: `-c 9` (maximum compression)

### Example Usage

```bash
# Low compression for faster initialization
e9tool -c 0 -M 'true' -P 'print' binary

# Balanced compression
e9tool -c 5 -M 'call' -P 'entry()@instrument.so' binary

# Maximum compression (default)
e9tool -c 9 -M 'jmp' -P 'print' binary
```

### Memory Granularity

The backend's `--mem-granularity` option works in conjunction with compression:

- `--mem-granularity=128` (default): Fine-grained packing, better compression
- `--mem-granularity=4096`: Page-aligned packing, faster but larger output

**Sources**: [doc/e9tool-user-guide.md:90-101](), [doc/e9patch.1:137-144]()

---

## Rewriting Modes

E9Tool supports three distinct rewriting modes that balance performance, robustness, and coverage differently.

### Mode Comparison

| Mode | Option | Performance | Robustness | Coverage | CFR Analysis |
|------|--------|-------------|------------|----------|--------------|
| **Default** | (none) | ★★☆ | ★★★ | ★★☆ | No |
| **CFR** | `-CFR` or `-X` | ★★★ | ★½☆ | ★★½ | Yes |
| **100%** | `-100` | ☆☆☆ | ★★★ | ★★★ | No |

### Mode Selection Diagram

```mermaid
graph TD
    Start["Choose Rewriting Mode"]
    
    Question1{"Need 100%<br/>coverage?"}
    Question2{"Can tolerate<br/>CFR heuristics?"}
    Question3{"Performance<br/>critical?"}
    
    Mode100["Use -100<br/>Full Coverage Mode"]
    ModeCFR["Use -CFR<br/>CFR Mode"]
    ModeDefault["Use Default Mode"]
    
    Start --> Question1
    Question1 -->|"Yes"| Mode100
    Question1 -->|"No"| Question2
    Question2 -->|"Yes"| Question3
    Question2 -->|"No"| ModeDefault
    Question3 -->|"Yes"| ModeCFR
    Question3 -->|"No"| ModeDefault
```

### Default Mode

The default mode performs classic binary rewriting without control-flow recovery. It is the most conservative and robust mode.

**Characteristics**:
- No CFR analysis performed
- Instructions may be skipped if they cannot be safely patched
- Most reliable for complex/obfuscated binaries
- Moderate performance

**Example**:
```bash
# Default mode (no special flags)
e9tool -M 'jmp' -P 'print' binary
```

### CFR Mode (Control-Flow Recovery)

CFR mode enables heuristic-based control-flow recovery analysis to enable more aggressive optimizations. This is specified with the `-CFR` or `-X` flag.

**Characteristics**:
- Performs target analysis to identify jump/call destinations
- Constructs basic blocks and functions
- Enables tactic optimizations (especially T0 batching)
- May introduce bugs if CFR analysis is inaccurate
- Significantly faster runtime performance

**Example**:
```bash
# Enable CFR mode
e9tool -CFR -M 'call' -P 'entry()@instrument.so' binary

# Alternative syntax
e9tool -X -M 'call' -P 'entry()@instrument.so' binary
```

**CFR Analysis Pipeline**:

```mermaid
graph TB
    subgraph "CFR Analysis (e9cfg.cpp)"
        CodeAnalysis["buildTargets()<br/>Code Analysis"]
        DataAnalysis["CFGDataAnalysis()<br/>Section Analysis"]
        Cleanup["Target Cleanup<br/>& Normalization"]
    end
    
    subgraph "Target Identification"
        DirectJumps["Direct Jumps/Calls<br/>(immediate operands)"]
        IndirectJumps["Indirect Jumps<br/>(endbr64, symbols)"]
        JumpTables["Jump Tables<br/>(PIC & non-PIC)"]
        Relocations["Relocations<br/>(R_X86_64_RELATIVE)"]
    end
    
    subgraph "CFG Construction"
        Targets["Target Set<br/>(address -> kind)"]
        BBs["Basic Blocks<br/>(buildBBs)"]
        Functions["Functions<br/>(buildFs)"]
    end
    
    CodeAnalysis --> DirectJumps
    CodeAnalysis --> IndirectJumps
    CodeAnalysis --> JumpTables
    DataAnalysis --> Relocations
    
    DirectJumps --> Targets
    IndirectJumps --> Targets
    JumpTables --> Targets
    Relocations --> Targets
    
    Targets --> Cleanup
    Cleanup --> BBs
    BBs --> Functions
```

**Backend CFR** (`-OCFR`):

E9Patch can also perform its own CFR analysis when invoked with `-OCFR`. This enables:
- More accurate instruction relocation
- Better tactic selection
- Batch patching (T0 tactic)

**Sources**: [doc/e9tool-user-guide.md:142-161](), [src/e9tool/e9cfg.cpp:18-30](), [src/e9tool/e9cfg.cpp:364-440](), [src/e9patch/e9CFR.cpp:98-248]()

### Full Coverage Mode (100%)

Full coverage mode aims to patch 100% of matching instructions, even if this significantly degrades performance. This is specified with the `-100` flag.

**Characteristics**:
- Uses trap instructions (`int3`) and `SIGILL` handlers when necessary
- Guarantees all matching instructions are patched (barring address space exhaustion)
- Significantly slower runtime due to signal handling
- Breaks transparency: program cannot install its own `SIGILL` handler

**Example**:
```bash
# Enable 100% coverage mode
e9tool -100 -M 'true' -P 'print' binary

# Combine with CFR for better performance
e9tool -100 -CFR -M 'jmp' -P 'entry()@instrument.so' binary
```

**Trap Handling Architecture**:

```mermaid
graph TB
    subgraph "Patched Instruction"
        OrigInstr["Original Instruction"]
        TrapInstr["Replaced with Trap<br/>(int3 or ud2)"]
    end
    
    subgraph "Runtime Trap Handling"
        SIGILLHandler["SIGILL Handler<br/>(e9handler)"]
        BinarySearch["Binary Search<br/>e9_trap_s array"]
        RestoreCPU["Restore CPU State<br/>(xrstor)"]
        Trampoline["Execute Trampoline"]
        Return["Return to Next Instruction"]
    end
    
    OrigInstr -.->|"Tactic B0"| TrapInstr
    TrapInstr -->|"Triggers"| SIGILLHandler
    SIGILLHandler --> BinarySearch
    BinarySearch --> RestoreCPU
    RestoreCPU --> Trampoline
    Trampoline --> Return
```

**Caveats**:
- Any attempt to install a `SIGILL` handler will fail with `errno=ENOSYS`
- Coverage may still be <100% due to address space constraints
- Not recommended for production unless coverage is critical

**Sources**: [doc/e9tool-user-guide.md:163-188](), [doc/e9patch.1:196-200]()

---

## CSV Import/Export

E9Tool supports integration with external disassemblers and analysis tools via CSV (comma-separated values) files. This enables using specialized tools for disassembly, control-flow recovery, or custom analysis.

### CSV Import Options

#### Custom Disassembly (`--use-disasm`)

Override E9Tool's built-in linear disassembler with a custom instruction list.

**Format**: Single-column CSV file with instruction addresses (one per line)

```csv
0x400100
0x400105
0x40010a
...
```

**Usage**:
```bash
# Use custom disassembly from IDA/Ghidra/etc.
e9tool --use-disasm disasm.csv -M 'true' -P 'print' binary
```

**Use Cases**:
- Binaries with code/data mixing
- Obfuscated binaries
- Specialized disassembly requirements

#### Custom Targets (`--use-targets`)

Override E9Tool's control-flow recovery with a custom target list.

**Format**: CSV file with 1 or 2 columns:
- Column 1: Target address (required)
- Column 2: Function entry flag (0 or 1, optional)

```csv
0x400100,1
0x400150,0
0x400200,1
...
```

**Usage**:
```bash
# Use custom CFR from external analysis
e9tool --use-targets targets.csv -M 'true' -P 'print' binary
```

**Important**: This only affects E9Tool's matching/patching, not E9Patch's internal CFR (for `-OCFR`).

**Sources**: [doc/e9tool-user-guide.md:190-221]()

### CSV Export (`--dump-all`)

Export all analysis information to CSV files for inspection or external processing.

**Generated Files**:
- `OUTPUT.DISASM.csv`: Disassembled instructions
- `OUTPUT.TARGETs.csv`: Identified jump/call targets
- `OUTPUT.BBs.csv`: Basic blocks (if CFR enabled)
- `OUTPUT.FUNCs.csv`: Functions (if CFR enabled)

**Usage**:
```bash
# Dump all analysis to CSV files
e9tool --dump-all -M 'true' -P 'print' -o output binary

# Generates: output.DISASM.csv, output.TARGETs.csv, etc.
```

### CSV Integration Workflow

```mermaid
graph TB
    subgraph "External Tools"
        IDA["IDA Pro / Ghidra"]
        CustomTool["Custom Analysis Tool"]
    end
    
    subgraph "CSV Files"
        DisasmCSV["disasm.csv"]
        TargetsCSV["targets.csv"]
    end
    
    subgraph "E9Tool Processing"
        Parser["CSV Parser<br/>(e9csv.cpp)"]
        Matching["Match Engine"]
        Patching["Patch Generation"]
    end
    
    subgraph "Output"
        Backend["E9Patch Backend"]
        RewrittenBinary["Rewritten Binary"]
    end
    
    IDA -->|"Export"| DisasmCSV
    CustomTool -->|"Export"| TargetsCSV
    
    DisasmCSV -->|"--use-disasm"| Parser
    TargetsCSV -->|"--use-targets"| Parser
    
    Parser --> Matching
    Matching --> Patching
    Patching --> Backend
    Backend --> RewrittenBinary
```

**CSV Format Implementation**:

The CSV parser in `e9csv.cpp` supports:
- Integer values (decimal or hexadecimal with `0x` prefix)
- String values (quoted with `"`)
- Empty entries (treated as undefined)
- Comments (lines starting with `#`)

**Sources**: [src/e9tool/e9csv.cpp:1-31](), [src/e9tool/e9csv.h:22-28]()

---

## Performance Tuning

### Tactic Selection

E9Patch uses a fallback chain of 7 tactics (T0, B1, B2, T1, T2, T3, B0) to patch instructions. Advanced users can disable specific tactics to control the rewriting strategy.

**Tactic Options**:
```bash
# Disable specific tactics
e9tool --option '--tactic-T1=false' -M 'jmp' -P 'print' binary
e9tool --option '--tactic-B2=false' -M 'call' -P 'entry()@instrument.so' binary

# Enable trap instruction tactic (normally only used in -100 mode)
e9tool --option '--tactic-B0=true' -M 'true' -P 'print' binary
```

**Tactic Characteristics**:

| Tactic | Speed | Coverage | Requires CFR | Description |
|--------|-------|----------|--------------|-------------|
| T0 | Fastest | High | Yes | Batch multiple instructions |
| B1 | Fast | Moderate | No | Replace with direct jump (≥5 bytes) |
| B2 | Fast | Moderate | No | Punned jump (<5 bytes) |
| T1 | Moderate | High | No | Add prefix to enable punning |
| T2 | Slow | High | No | Evict successor instruction |
| T3 | Slowest | Highest | No | Evict neighbor instruction |
| B0 | N/A | 100% | No | Trap instruction (requires -100) |

### Memory Configuration

Control memory allocation and address space constraints:

```bash
# Set address bounds for trampolines
e9tool --option '--mem-lb=0x200000' --option '--mem-ub=0x300000' \
    -M 'jmp' -P 'print' binary

# Set mapping size (larger = less mappings, worse compression)
e9tool --option '--mem-mapping-size=8192' -M 'call' -P 'entry()@instrument.so' binary

# Disable multi-page trampolines
e9tool --option '--mem-multi-page=false' -M 'jmp' -P 'print' binary
```

### Batch Mode

Process the binary in one batch rather than incrementally:

```bash
# Enable batch mode (required for -Oprologue)
e9tool --option '--batch=true' -M 'call' -P 'entry()@instrument.so' binary
```

**Batch mode enables**:
- Prologue batching (`-Oprologue`)
- Better global optimization
- Slower rewriting but potentially better output

### Loader Configuration

For ELF binaries, control how the loader is embedded:

```bash
# Use static loading (smaller runtime overhead, larger file)
e9tool --option '--loader-static=true' -M 'jmp' -P 'print' binary

# Set custom loader base address
e9tool --option '--loader-base=0x30000000' -M 'call' -P 'entry()@instrument.so' binary

# Use specific PHDR for loader (default: PT_NOTE)
e9tool --option '--loader-phdr=relro' -M 'jmp' -P 'print' binary
```

**Loader PHDR Options**:
- `note`: Use `PT_NOTE` (safest, preserves permissions)
- `relro`: Use `PT_GNU_RELRO` (may relax permissions)
- `stack`: Use `PT_GNU_STACK` (may relax permissions)
- `any`: Automatically select any of the above

### Performance Tuning Checklist

```mermaid
graph TD
    Start["Performance Issue"]
    
    Q1{"Slow runtime<br/>execution?"}
    Q2{"Large output<br/>file?"}
    Q3{"Slow rewriting<br/>process?"}
    Q4{"Many failed<br/>patches?"}
    
    Sol1["Enable CFR: -CFR<br/>Higher optimization: -O3<br/>Disable tactics: --tactic-T3=false"]
    Sol2["Lower compression: -c 3<br/>Increase granularity: --mem-granularity=4096<br/>Larger mappings: --mem-mapping-size=8192"]
    Sol3["Lower optimization: -O1<br/>Disable prologue/epilogue<br/>Reduce compression: -c 0"]
    Sol4["Enable CFR: -CFR<br/>Enable 100% mode: -100<br/>Check exclusions: -E"]
    
    Start --> Q1
    Start --> Q2
    Start --> Q3
    Start --> Q4
    
    Q1 -->|"Yes"| Sol1
    Q2 -->|"Yes"| Sol2
    Q3 -->|"Yes"| Sol3
    Q4 -->|"Yes"| Sol4
```

**Sources**: [doc/e9patch.1:46-207](), [doc/e9tool.1:105-118](), [src/e9tool/e9parser.cpp:44-373]()

---

## Advanced Example Workflows

### High-Performance Production Build

```bash
# Maximum runtime performance with CFR
e9tool -O3 -CFR -c 5 \
    -M 'call and defined(target)' \
    -P 'entry(addr,target)@instrument.so' \
    -o optimized.out \
    binary
```

### Size-Optimized Build

```bash
# Minimize output size
e9tool -Os -c 9 \
    --option '--mem-granularity=128' \
    -M 'jmp' \
    -P 'print' \
    -o small.out \
    binary
```

### Full Coverage with External Analysis

```bash
# Use external disassembly + 100% coverage
e9tool -100 -CFR \
    --use-disasm ida_disasm.csv \
    --use-targets ghidra_targets.csv \
    -M 'true' \
    -P 'entry()@instrument.so' \
    -o covered.out \
    binary
```

### Debug-Friendly Fast Iteration

```bash
# Fast rewriting, no optimization, enable traps for debugging
e9tool -O0 -c 0 \
    --option '--trap-all=true' \
    -M 'addr=0x401234' \
    -P 'entry()@debug.so' \
    -o debug.out \
    binary

# Debug with GDB
gdb debug.out
# Traps will break at each trampoline entry
```

**Sources**: [doc/e9tool-user-guide.md:1-73](), [doc/e9tool.1:39-104]()

---

# Page: Common Issues and Solutions

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This document provides guidance for identifying and resolving common issues encountered when working with E9Patch. It covers installation problems, binary compatibility issues, patching failures, and techniques for diagnosing and fixing errors.

## 1. Common Issues and Solutions

### 1.1 Installation Issues

E9Patch requires specific dependencies for proper functioning. If you encounter build failures, verify the following:

- Ensure you have all required system dependencies installed
- Check for proper compiler version (GCC recommended)
- For build-related issues, run the build script with verbose output:

```bash
./build.sh -v
```

Sources: [README.md:35-42]()

### 1.2 Binary Patching Failures

When e9tool fails to patch a binary, several issues might be responsible:

```mermaid
flowchart TD
    A["Patching Failure"] --> B["Unsupported Binary Format"]
    A --> C["Instruction Recognition Failure"]
    A --> D["Tactic Selection Failure"]
    A --> E["Memory Allocation Issues"]
    
    B --> B1["Check binary is x86_64 ELF"]
    C --> C1["Try different disassembler options"]
    D --> D1["Use alternative patching options"]
    E --> E1["Check for sufficient space in binary"]
```

**Binary Format Issues**: E9Patch primarily supports x86_64 Linux ELF binaries. Attempting to patch unsupported formats will fail.

**Solution**: Verify the binary format with:
```bash
file your_binary
```

**Instruction Recognition Failures**: Some complex or rare x86_64 instructions may not be properly recognized.

**Solution**: Consider using the `-z` option to switch to the Zydis disassembler which may provide better instruction recognition:
```bash
./e9tool -z -M '...' -P '...' binary
```

**Tactic Selection Failures**: When no patching tactic works for a particular instruction.

**Solution**: Try disabling specific patching tactics or specifying an alternative:
```bash
./e9tool -M '...' -P '...' --option.tactic=T1,T2,T3 binary
```

Sources: [README.md:140-141]()

### 1.3 Runtime Errors in Patched Binaries

If your patched binary crashes or behaves unexpectedly, the issue may be related to:

1. **Incompatible Instrumentation**: Your patch code may not be compatible with the context in which it's inserted.
2. **Missing Context Preservation**: The instrumentation might fail to preserve the necessary register or flag state.
3. **Stack Alignment Issues**: x86_64 requires 16-byte stack alignment for certain operations.

**Solutions**:

- Ensure your instrumentation preserves all registers it uses
- Check for proper stack alignment in your instrumentation code
- Use the call trampoline mechanism with proper entry/exit hooks

Sources: [test/regtest/regtest.cpp:130-140]()

## 2. Diagnosing Issues

### 2.1 Debug Mode and Verbose Output

E9Patch provides debugging options that can help identify the source of problems:

```bash
./e9tool -M '...' -P '...' --debug binary
```

The debug output can help identify:
- Which instructions are being matched
- Which patching tactics are being attempted
- Where in the process a failure occurs

For even more detailed output, combine with verbose mode:

```bash
./e9tool -M '...' -P '...' --debug --verbose binary
```

### 2.2 Analyzing Error Output

Common error messages and their meanings:

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| Failed to match instruction | Instruction recognition issue | Try alternative matcher or disassembler |
| Failed to patch instruction | No suitable patching tactic | Try alternative patching tactics |
| Failed to allocate trampoline | Insufficient space | Adjust memory allocation settings |
| Failed to load binary | File format or permission issue | Check file format and permissions |

### 2.3 Using Regression Tests

E9Patch includes a regression testing framework that can help diagnose issues by comparing with known-good outcomes:

```mermaid
flowchart LR
    A["Original Binary"] --> B["e9tool"]
    B --> C["Patched Binary"]
    C --> D["Execute"]
    D --> E["Compare Output"]
    E --> F{Match Expected?}
    F -->|Yes| G["Test Passed"]
    F -->|No| H["Test Failed"]
    H --> I["Diagnostic Information"]
```

To run the regression tests:

```bash
cd test/regtest
make
```

This can help identify if your issue is a known problem or a regression.

Sources: [test/regtest/regtest.cpp:51-192]()

## 3. Known Limitations and Workarounds

E9Patch has some known limitations that might cause issues in specific scenarios:

### 3.1 Stack Pointer-Relative Memory Operations

Calls using stack pointer-relative addressing can be problematic:

```
call *(%rsp)
call *(offset)(%rsp)
```

These instructions might not be correctly patched in some cases.

**Workaround**: Modify your code to avoid these instruction patterns when possible.

Sources: [test/regtest/bugs.s:79-96]()

### 3.2 Vector Scatter-Gather Instructions

Instructions like `vpgatherqd` can cause issues with the patching process.

**Workaround**: If your target binary uses these instructions and patching fails, you may need to exclude these instructions from patching using more specific matching expressions.

Sources: [test/regtest/bugs.s:71-77]()

### 3.3 Indirect Jumps and Calls

Patching indirect control flow instructions can be challenging due to the difficulty in determining their targets.

**Workaround**: Use the `-O2` optimization flag which enables Control Flow Recovery:

```bash
./e9tool -O2 -M '...' -P '...' binary
```

Sources: [README.md:155-157]()

## 4. Troubleshooting Steps

When encountering issues with E9Patch, follow these steps to diagnose and resolve the problem:

```mermaid
flowchart TD
    A["Encounter Issue"] --> B["Identify Issue Type"]
    B --> C["Build Issue"]
    B --> D["Patching Issue"]
    B --> E["Runtime Issue"]
    
    C --> C1["Check Dependencies"]
    C --> C2["Verify Compiler Version"]
    C --> C3["Run with Verbose Build"]
    
    D --> D1["Run with --debug"]
    D --> D2["Check Binary Compatibility"]
    D --> D3["Try Alternative Options"]
    
    E --> E1["Check Instrumentation Code"]
    E --> E2["Test with Regression Tests"]
    E --> E3["Examine Output with Debugging"]
```

### 4.1 Build Issues

1. Verify all dependencies are installed
2. Check that your compiler version is compatible
3. Examine build output for specific errors

### 4.2 Patching Issues

1. Run e9tool with the `--debug` flag to identify where patching fails
2. Verify that your binary is a supported format (x86_64 ELF)
3. Try alternative patching options like disassembler choice or tactic selection

### 4.3 Runtime Issues

1. Check your instrumentation code for register preservation
2. Use regression tests to verify basic functionality
3. Examine execution with debugging tools

Sources: [test/regtest/exec.sh:18-26]()

## 5. Advanced Troubleshooting

For persistent issues that are not resolved by the above approaches:

### 5.1 Manual Binary Analysis

Examine your binary to understand what might be causing issues:

```bash
objdump -d binary | less
```

Look for unusual instruction patterns or code structures that might challenge E9Patch.

### 5.2 Iterative Patching

Try patching smaller sections of the binary first to isolate problematic areas:

```bash
./e9tool -M 'addr >= 0x1000 && addr < 0x2000' -P '...' binary
```

This can help identify which specific sections are causing issues.

### 5.3 Creating Minimal Test Cases

If you encounter a persistent issue, try to create a minimal test case that reproduces the problem. This can help isolate the issue and make it easier to diagnose.

```bash
# Example of creating a test file
cat > test.s << EOF
.globl _start
_start:
    # Problematic instruction sequence
    ...
EOF

# Compile and test
as -o test.o test.s
ld -o test test.o
./e9tool -M '...' -P '...' test
```

Sources: [test/regtest/test.s:16-18]()

## 6. Getting Help

If you've tried the troubleshooting steps above and still face issues:

1. Check the existing issues on the GitHub repository: [https://github.com/GJDuck/e9patch/issues](https://github.com/GJDuck/e9patch/issues)
2. Open a new issue with detailed information about your problem, including:
   - E9Patch version
   - Operating system and architecture
   - Command line used
   - Debug output
   - A minimal reproducible example if possible

Sources: [README.md:143-147]()