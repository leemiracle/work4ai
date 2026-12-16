<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 5 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/arch/arm/analyzer.c](plasma/lib/arch/arm/analyzer.c)
- [plasma/lib/arch/mips/analyzer.c](plasma/lib/arch/mips/analyzer.c)
- [plasma/lib/arch/x86/analyzer.c](plasma/lib/arch/x86/analyzer.c)

</details>



This document covers PLASMA's multi-architecture support system, which provides specialized analysis modules for different processor families. PLASMA supports x86/x64, ARM, and MIPS architectures through a combination of C extensions for performance-critical register simulation and Python modules for output generation.

For detailed information about specific architectures, see [x86/x64 Architecture](#5.1), [Instruction Rendering](#5.2), and [MIPS Architecture](#5.3).

## Architecture Support Framework

PLASMA's architecture support is built around a modular framework where each supported processor family has its own specialized analysis module implemented as a C extension for performance.

```mermaid
graph TB
    subgraph "Core Analysis Engine"
        ANALYZER["Background Analyzer"]
        API["API Layer"]
    end
    
    subgraph "Architecture Modules"
        X86_C["x86_analyzer.c<br/>Register Simulation"]
        ARM_C["arm_analyzer.c<br/>Register Simulation"] 
        MIPS_C["mips_analyzer.c<br/>Register Simulation"]
    end
    
    subgraph "Capstone Integration"
        CAPSTONE["Capstone Engine<br/>Multi-Architecture Disassembler"]
        X86_CS["X86 Instructions"]
        ARM_CS["ARM Instructions"]
        MIPS_CS["MIPS Instructions"]
    end
    
    subgraph "Python Output Modules"
        X86_PY["x86 Output Generation"]
        ARM_PY["ARM Output Generation"]
        MIPS_PY["MIPS Output Generation"]
    end
    
    ANALYZER --> X86_C
    ANALYZER --> ARM_C
    ANALYZER --> MIPS_C
    
    CAPSTONE --> X86_CS
    CAPSTONE --> ARM_CS
    CAPSTONE --> MIPS_CS
    
    X86_CS --> X86_C
    ARM_CS --> ARM_C
    MIPS_CS --> MIPS_C
    
    X86_C --> X86_PY
    ARM_C --> ARM_PY
    MIPS_C --> MIPS_PY
    
    X86_PY --> API
    ARM_PY --> API
    MIPS_PY --> API
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:1-976](), [plasma/lib/arch/arm/analyzer.c:1-585](), [plasma/lib/arch/mips/analyzer.c:1-717]()

## C Extension Module Pattern

All architecture modules follow a consistent C extension pattern with standardized interfaces and data structures. Each module implements the same core functions while providing architecture-specific behavior.

```mermaid
graph LR
    subgraph "Common Interface Functions"
        NEW["new_regs_context()"]
        CLONE["clone_regs_context()"]
        ANALYZE["analyze_operands()"]
        REG_VALUE["reg_value()"]
        SET_SP["set_sp()"]
        GET_SP["get_sp()"]
        SET_WORDSIZE["set_wordsize()"]
    end
    
    subgraph "Architecture-Specific Implementation"
        X86_IMPL["x86 Implementation<br/>Complex Register Aliasing"]
        ARM_IMPL["ARM Implementation<br/>PC-Relative Addressing"]
        MIPS_IMPL["MIPS Implementation<br/>GP Register Support"]
    end
    
    NEW --> X86_IMPL
    NEW --> ARM_IMPL
    NEW --> MIPS_IMPL
    
    ANALYZE --> X86_IMPL
    ANALYZE --> ARM_IMPL
    ANALYZE --> MIPS_IMPL
```

**Common Module Functions:**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `new_regs_context()` | Create register context | Architecture-specific register count and initialization |
| `clone_regs_context()` | Deep copy register state | Copy all register values and flags |
| `analyze_operands()` | Main instruction analysis | Architecture-specific operand handling |
| `reg_value()` | Get register value | Return current register value if defined |
| `set_wordsize()` | Set architecture word size | Configure 32/64-bit mode |
| `get_sp()` / `set_sp()` | Stack pointer access | Architecture-specific stack register |

**Sources:** [plasma/lib/arch/x86/analyzer.c:955-965](), [plasma/lib/arch/arm/analyzer.c:564-574](), [plasma/lib/arch/mips/analyzer.c:696-706]()

## Register Simulation System

Each architecture module maintains a register context that tracks register values, definition status, and stack relationships during analysis. The register simulation enables precise tracking of data flow and stack frame analysis.

```mermaid
graph TB
    subgraph "Register Context Structure"
        REGS["regs[]<br/>Current Values"]
        IS_DEF["is_def[]<br/>Definition Status"]
        IS_SET["is_set[]<br/>Assignment Status"]
        IS_STACK["is_stack[]<br/>Stack Relationship"]
    end
    
    subgraph "Register Operations"
        MOV["reg_mov()<br/>Move Value"]
        ADD["reg_add()<br/>Add Operation"]
        SUB["reg_sub()<br/>Subtract Operation"]
        AND_OP["reg_and()<br/>Bitwise AND"]
        OR_OP["reg_or()<br/>Bitwise OR"]
        XOR_OP["reg_xor()<br/>Bitwise XOR"]
    end
    
    subgraph "Analysis Features"
        STACK_VAR["Stack Variable<br/>Detection"]
        IMM_ANALYSIS["Immediate Value<br/>Analysis"]
        REG_TRACKING["Register Value<br/>Tracking"]
    end
    
    REGS --> MOV
    IS_DEF --> MOV
    IS_SET --> MOV
    IS_STACK --> STACK_VAR
    
    MOV --> REG_TRACKING
    ADD --> REG_TRACKING
    SUB --> REG_TRACKING
    
    REG_TRACKING --> STACK_VAR
    REG_TRACKING --> IMM_ANALYSIS
```

**x86 Register Context Structure:**
```c
struct regs_context {
    PyObject_HEAD
    long **regs;        // Pointers to register values (handles aliasing)
    bool **is_def;      // Definition status pointers
    bool **is_set;      // Assignment status pointers
    bool *is_stack;     // Stack relationship flags
    long *reg_values;   // Actual register value storage
    bool *is_def_values;// Actual definition status storage
    bool *is_set_values;// Actual assignment status storage
};
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:42-51](), [plasma/lib/arch/arm/analyzer.c:46-53](), [plasma/lib/arch/mips/analyzer.c:47-54]()

## Architecture-Specific Features

Each architecture module implements specialized features to handle processor-specific characteristics and instruction semantics.

### x86/x64 Specializations

The x86 module handles complex register aliasing where multiple register names refer to different portions of the same physical register:

```mermaid
graph LR
    subgraph "x86 Register Aliasing"
        RAX["RAX (64-bit)"]
        EAX["EAX (32-bit)"]
        AX["AX (16-bit)"]
        AH["AH (8-bit high)"]
        AL["AL (8-bit low)"]
    end
    
    RAX --> EAX
    EAX --> AX
    AX --> AH
    AX --> AL
    
    subgraph "Memory Layout"
        RAX_MEM["reg_values[X86_REG_RAX]"]
        RAX_MEM --> EAX
        RAX_MEM --> AX
        RAX_MEM --> AH
        RAX_MEM --> AL
    end
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:173-206](), [plasma/lib/arch/x86/analyzer.c:64-122]()

### ARM Specializations

The ARM module handles PC-relative addressing and ARM-specific instruction formats:

- PC register handling for position-independent code
- PUSH/POP stack operations with multiple registers
- MVN (move not) instruction support
- Shift operations in memory addressing

**Sources:** [plasma/lib/arch/arm/analyzer.c:317-327](), [plasma/lib/arch/arm/analyzer.c:431-441]()

### MIPS Specializations

The MIPS module provides GP (Global Pointer) support and MIPS-specific instruction handling:

- Global Pointer register management for data section access
- Load/store instruction classification
- Delay slot considerations (though not fully implemented)
- MIPS32/MIPS64 word size handling

**Sources:** [plasma/lib/arch/mips/analyzer.c:61-97](), [plasma/lib/arch/mips/analyzer.c:443-454]()

## Integration with Analysis Engine

Architecture modules integrate with PLASMA's main analysis engine through the `analyze_operands()` function, which is called for each instruction during the analysis phase.

```mermaid
sequenceDiagram
    participant A as "Background Analyzer"
    participant C as "Capstone Disassembler"
    participant X as "Architecture Module"
    participant D as "Database"
    
    A->>C: Disassemble Instruction
    C->>A: Return Instruction Object
    A->>X: analyze_operands(analyzer, regs, insn, func, simulate)
    X->>X: Update Register Context
    X->>A: add_stack_variable() callback
    X->>A: analyze_imm() callback
    A->>D: Store Analysis Results
```

The `analyze_operands()` function performs several key operations:

1. **Operand Value Extraction** - Converts Capstone operand structures to concrete values
2. **Register Simulation** - Updates register context based on instruction semantics  
3. **Stack Analysis** - Identifies stack variable references
4. **Immediate Analysis** - Analyzes constant values for potential addresses or data

**Sources:** [plasma/lib/arch/x86/analyzer.c:665-952](), [plasma/lib/arch/arm/analyzer.c:409-561](), [plasma/lib/arch/mips/analyzer.c:496-693]()

## Capstone Integration

All architecture modules integrate with the Capstone disassembly engine, using Capstone's instruction and operand structures for cross-platform instruction analysis.

**Architecture-Capstone Mapping:**

| Architecture | Capstone Header | Instruction Types | Register Types |
|-------------|----------------|-------------------|----------------|
| x86/x64 | `capstone/x86.h` | `X86_INS_*` | `X86_REG_*` |
| ARM | `capstone/arm.h` | `ARM_INS_*` | `ARM_REG_*` |
| MIPS | `capstone/mips.h` | `MIPS_INS_*` | `MIPS_REG_*` |

Each module defines helper functions to extract information from Capstone structures:
- `get_op_type()` - Get operand type (register, immediate, memory)
- `get_op_reg()` - Extract register number
- `get_op_imm()` - Extract immediate value  
- `get_op_mem_*()` - Extract memory operand components

**Sources:** [plasma/lib/arch/x86/analyzer.c:25-27](), [plasma/lib/arch/arm/analyzer.c:26-28](), [plasma/lib/arch/mips/analyzer.c:27-29]()

---

