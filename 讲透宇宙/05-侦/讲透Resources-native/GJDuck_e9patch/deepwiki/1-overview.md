<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 1 Overview · fetched 2026-11-16 -->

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

