<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 6 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [026_llvm.md](026_llvm.md)
- [img/ModRM.png](img/ModRM.png)

</details>



## Purpose and Scope

Code generation is the backend phase of the ProtoHaskell compiler that transforms high-level language constructs into executable machine code. This document covers the compilation pipeline from intermediate representations to native code execution, including just-in-time (JIT) compilation techniques and LLVM-based code generation.

For information about the Core language intermediate representation that feeds into code generation, see [Core Language](#4.4). For details about the LLVM-specific backend implementation, see [LLVM Backend](#6.1).

## Code Generation Pipeline Overview

The code generation system transforms the compiler's intermediate representations through multiple stages before producing executable code:

```mermaid
graph TD
    subgraph "Input Representations"
        A["Core.Expr"]
        B["STG.Expr"] 
        C["PHOAS ExprP"]
    end
    
    subgraph "Code Generation Targets"
        D["JIT Machine Code"]
        E["LLVM IR"]
        F["C Code"]
    end
    
    subgraph "Execution Environments"  
        G["Direct Interpretation"]
        H["JIT Execution"]
        I["Native Binary"]
    end
    
    A --> D
    A --> E
    B --> E
    C --> G
    D --> H
    E --> I
    F --> I
    
    subgraph "Code Generation Components"
        J["X86 Assembler"]
        K["LLVM Backend"] 
        L["Memory Management"]
    end
    
    D --> J
    E --> K
    H --> L
```

**Code Generation Architecture**

Sources: [026_llvm.md:20-50]()

## JIT Compilation System

The Write You a Haskell tutorial implements a complete JIT (Just-In-Time) compilation system that dynamically generates executable machine code at runtime.

### JIT Memory Management

The JIT system manages executable memory through direct system calls:

```mermaid
graph TD
    subgraph "JIT Memory Pipeline"
        A["allocateMemory"] --> B["mmap syscall"]
        B --> C["Executable Memory Block"]
        C --> D["Machine Code Assembly"]
        D --> E["jit function"]
        E --> F["Function Pointer"]
        F --> G["Native Execution"]
    end
    
    subgraph "Memory Permissions"
        H["PROT_READ | PROT_WRITE"]
        I["PROT_EXEC"]
    end
    
    B --> H
    E --> I
```

**JIT Memory Management Flow**

The `JITMem` data structure tracks the compilation state:

| Field | Type | Purpose |
|-------|------|---------|
| `_instrs` | `[Instr]` | High-level instruction sequence |
| `_mach` | `[Word8]` | Assembled machine code bytes |
| `_icount` | `Word32` | Instruction counter |
| `_memptr` | `Word32` | Memory base pointer |
| `_memoff` | `Word32` | Current memory offset |

Sources: [026_llvm.md:228-240](), [026_llvm.md:249-284]()

### X86-64 Assembly Generation

The JIT system provides a domain-specific language for x86-64 assembly generation:

```mermaid
graph TD
    subgraph "Assembly DSL"
        A["Instr ADT"]
        B["Val ADT"] 
        C["Reg ADT"]
    end
    
    subgraph "Machine Code Components"
        D["Opcodes"]
        E["ModR/M Bytes"]
        F["REX Prefixes"]
        G["Immediate Data"]
    end
    
    subgraph "Instruction Types"
        H["mov (R dst) (R src)"]
        I["add (R l) (I r)"]
        J["call (A addr)"]
        K["ret"]
    end
    
    A --> D
    B --> E
    C --> F
    H --> G
    I --> G
    J --> G
```

**X86 Assembly Code Generation**

The `Instr` type defines the available assembly instructions:

- `Ret` - Function return
- `Mov Val Val` - Move data between operands  
- `Add Val Val` - Addition operation
- `Sub Val Val` - Subtraction operation
- `IMul Val Val` - Integer multiplication
- `Call Val` - Function call
- `Loop Val` - Loop with counter

Sources: [026_llvm.md:437-455](), [026_llvm.md:796-804]()

## LLVM Intermediate Representation

The compiler also supports LLVM IR as a more portable intermediate representation for code generation:

### LLVM Type System

```mermaid
graph TD
    subgraph "LLVM Primitive Types"
        A["i1 - Boolean"]
        B["i8 - Byte"] 
        C["i32 - Integer"]
        D["i64 - Long"]
        E["float - 32-bit Float"]
        F["double - 64-bit Float"]
    end
    
    subgraph "LLVM Aggregate Types"
        G["[n x type] - Arrays"]
        H["{type...} - Structs"]
        I["<n x type> - Vectors"]
        J["type* - Pointers"]
    end
    
    subgraph "LLVM Control Flow"
        K["Basic Blocks"]
        L["Phi Nodes"]
        M["Branch Instructions"]
        N["Call Instructions"]
    end
```

**LLVM Type and Control Flow System**

Sources: [026_llvm.md:1162-1236](), [026_llvm.md:1358-1375]()

### LLVM Code Generation Pipeline

The LLVM backend transforms high-level constructs into LLVM IR, which can then be optimized and compiled to native code:

| LLVM Component | Purpose | Example |
|----------------|---------|---------|
| `@global` symbols | Global functions and data | `@add` |
| `%local` symbols | Local variables and temporaries | `%1`, `%result` |
| Basic blocks | Control flow units | `entry:`, `loop:` |
| SSA form | Single static assignment | Each variable assigned once |

Sources: [026_llvm.md:1273-1290](), [026_llvm.md:1391-1394]()

## Machine Code Generation Details

### Instruction Encoding

The x86-64 instruction encoding follows a complex format with multiple components:

```mermaid
graph LR
    subgraph "x86-64 Instruction Format"
        A["REX Prefix<br/>1 byte"] --> B["Opcode<br/>1-3 bytes"]
        B --> C["ModR/M<br/>1 byte"] 
        C --> D["SIB<br/>1 byte"]
        D --> E["Displacement<br/>1-4 bytes"]
        E --> F["Immediate<br/>1-4 bytes"]
    end
    
    subgraph "ModR/M Byte Structure"
        G["mod (2 bits)"]
        H["reg (3 bits)"]
        I["r/m (3 bits)"]
    end
    
    C --> G
    C --> H  
    C --> I
```

**x86-64 Instruction Encoding Structure**

The ModR/M byte encoding determines addressing modes:

| mod value | Meaning |
|-----------|---------|
| `00` | Register indirect memory addressing |
| `01` | Base + displacement addressing |
| `10` | Base + displacement + offset addressing |
| `11` | Register direct addressing |

Sources: [026_llvm.md:612-647](), [026_llvm.md:674-747]()

### Register Management

The x86-64 register system provides 16 general-purpose 64-bit registers:

```mermaid
graph TD
    subgraph "General Purpose Registers"
        A["RAX (0) - Accumulator"]
        B["RBX (1) - Base"]
        C["RCX (2) - Counter"] 
        D["RDX (3) - Data"]
        E["RSP (4) - Stack Pointer"]
        F["RBP (5) - Base Pointer"]
        G["RSI (6) - Source Index"]
        H["RDI (7) - Destination Index"]
    end
    
    subgraph "Register Sizes"
        I["64-bit: rax, rbx, rcx..."]
        J["32-bit: eax, ebx, ecx..."]  
        K["16-bit: ax, bx, cx..."]
    end
```

**x86-64 Register Architecture**

Sources: [026_llvm.md:94-158]()

## Integration with Compiler Pipeline

The code generation phase integrates with the broader compiler pipeline through several interfaces:

```mermaid
graph TD
    subgraph "Compiler Frontend" 
        A["Parser"]
        B["Type Checker"]
        C["Desugarer"]
    end
    
    subgraph "Intermediate Representations"
        D["Frontend.Expr"]
        E["Core.Expr"] 
        F["STG.Expr"]
    end
    
    subgraph "Code Generation Backends"
        G["CoreEval - PHOAS Interpreter"]
        H["JIT Compiler - x86 Assembly"]
        I["LLVM Backend - LLVM IR"]
    end
    
    subgraph "Execution Targets"
        J["Direct Evaluation"]
        K["JIT Native Code"]  
        L["LLVM Optimized Binary"]
    end
    
    A --> D
    B --> D
    C --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> J
    H --> K
    I --> L
```

**Compiler Pipeline Integration**

The `X86` monad provides the primary interface for JIT code generation:

```haskell
type X86 a = StateT JITMem (Except String) a
```

This monad manages the assembly process through stateful operations that build machine code incrementally.

Sources: [026_llvm.md:244-246](), [026_llvm.md:462-467]()

## Function Call Conventions

The code generation system implements the System V ABI calling convention for function calls:

| Register | Purpose | Argument Position |
|----------|---------|-------------------|
| `RDI` | First argument | 1 |  
| `RSI` | Second argument | 2 |
| `RDX` | Third argument | 3 |
| `RCX` | Fourth argument | 4 |
| `R8` | Fifth argument | 5 |
| `R9` | Sixth argument | 6 |

The calling convention also defines stack frame management through prologue and epilogue sequences that handle register preservation and stack pointer management.

Sources: [026_llvm.md:1017-1057](), [026_llvm.md:1064-1097]()

---

