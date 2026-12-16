<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page x86/x86_64 Architecture · fetched 2026-11-16 -->

# x86/x86_64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.build_number](.build_number)
- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Semantics.cpp](src/libtriton/arch/x86/x86Semantics.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Semantics.hpp](src/libtriton/includes/triton/x86Semantics.hpp)
- [src/testers/x86/unicorn_test_x86.py](src/testers/x86/unicorn_test_x86.py)

</details>



## Overview

Triton provides comprehensive support for both x86 (32-bit) and x86-64 (64-bit) architectures through two dedicated CPU implementations: `x86Cpu` and `x8664Cpu`. These classes manage the concrete CPU state, handle disassembly via Capstone, and work in conjunction with the `x86Semantics` class to provide symbolic execution capabilities for over 200 x86 instructions.

The x86/x86-64 architecture support is one of Triton's most mature implementations, featuring:
- Complete register hierarchies including overlapping sub-registers (RAX/EAX/AX/AH/AL)
- Extensive SIMD support (MMX, SSE, AVX, AVX-512)
- x87 FPU register state
- Precise flag calculations (CF, PF, AF, ZF, SF, OF)
- System registers (control, debug, segment)

For other architectures, see AArch64 (page 2.2.3) or ARM32 (page 2.2.4).

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:26-32](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-32]()

## Architecture Components

The x86/x86-64 architecture implementation consists of three main components:

**Architecture Component Diagram**
```mermaid
flowchart TD
    subgraph "Architecture Selection"
        Architecture["Architecture Class"]
        Architecture -->|"ARCH_X86"| x86Cpu["x86Cpu (32-bit)"]
        Architecture -->|"ARCH_X86_64"| x8664Cpu["x8664Cpu (64-bit)"]
    end
    
    subgraph "CPU State Management"
        x86Cpu --> x86Specs["x86Specifications"]
        x8664Cpu --> x86Specs
        x86Specs --> CapstoneIDs["Capstone ID Mapping"]
        x86Specs --> RegisterDefs["Register Definitions"]
        x86Cpu --> ConcreteState32["Concrete State (32-bit)<br/>EAX, EBX, ..., YMM0-7"]
        x8664Cpu --> ConcreteState64["Concrete State (64-bit)<br/>RAX, RBX, ..., ZMM0-31"]
    end
    
    subgraph "Disassembly"
        x86Cpu --> CapstoneX86["Capstone CS_MODE_32"]
        x8664Cpu --> CapstoneX64["Capstone CS_MODE_64"]
        CapstoneX86 --> Disasm["disassembly() Method"]
        CapstoneX64 --> Disasm
    end
    
    subgraph "Instruction Semantics"
        x86Semantics["x86Semantics Class"]
        x86Semantics --> InstructionHandlers["200+ Instruction Handlers<br/>add_s, sub_s, mov_s, etc."]
        InstructionHandlers --> FlagHandlers["Flag Calculation Methods<br/>cf_s, of_s, zf_s, etc."]
    end
    
    Architecture --> x86Semantics
```

Sources: [src/libtriton/arch/architecture.cpp:53-71](), [src/libtriton/arch/x86/x86Cpu.cpp:26-58](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-58]()

## CPU Implementation Classes

Both `x86Cpu` and `x8664Cpu` inherit from `CpuInterface` and `x86Specifications`, providing a common interface for CPU state management while maintaining architecture-specific details.

**CPU Class Hierarchy**
```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +clear() void
        +getEndianness() endianness_e
        +isFlag(register_e) bool
        +isRegister(register_e) bool
        +gprSize() uint32
        +gprBitSize() uint32
        +disassembly(Instruction) void
        +getConcreteRegisterValue(Register) uint512
        +setConcreteRegisterValue(Register, uint512) void
        +getConcreteMemoryValue(uint64) uint8
        +setConcreteMemoryValue(uint64, uint8) void
    }
    
    class x86Specifications {
        +capstoneInstructionToTritonInstruction(id) instruction_e
        +capstoneRegisterToTritonRegister(id) register_e
        +id2reg unordered_map
        +name2id unordered_map
    }
    
    class x86Cpu {
        -handle size_t
        -memory unordered_map~uint64, uint8~
        -eax uint8[4]
        -ebx uint8[4]
        -ecx uint8[4]
        -ymm0 uint8[32]
        +x86Cpu(Callbacks*)
        +disassInit() void
        +isGPR(register_e) bool
        +isSSE(register_e) bool
        +isAVX256(register_e) bool
        +gprSize() 4
        +gprBitSize() 32
    }
    
    class x8664Cpu {
        -handle size_t
        -memory unordered_map~uint64, uint8~
        -rax uint8[8]
        -rbx uint8[8]
        -rcx uint8[8]
        -zmm0 uint8[64]
        +x8664Cpu(Callbacks*)
        +disassInit() void
        +isGPR(register_e) bool
        +isSSE(register_e) bool
        +isAVX256(register_e) bool
        +isAVX512(register_e) bool
        +gprSize() 8
        +gprBitSize() 64
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    x86Specifications <|-- x86Cpu
    x86Specifications <|-- x8664Cpu
```

Sources: [src/libtriton/includes/triton/x86Cpu.hpp:52-53](), [src/libtriton/includes/triton/x8664Cpu.hpp:52-53](), [src/libtriton/includes/triton/cpuInterface.hpp:42-162]()

## Register Architecture

### Register Hierarchies

x86/x86-64 features complex register hierarchies where smaller registers are sub-parts of larger ones. This is particularly evident in general-purpose registers:

**Register Hierarchy Example (RAX Family)**
```mermaid
graph TD
    RAX["RAX (64-bit)<br/>ID_REG_X86_RAX<br/>Bits 0-63"] --> EAX["EAX (32-bit)<br/>ID_REG_X86_EAX<br/>Bits 0-31"]
    EAX --> AX["AX (16-bit)<br/>ID_REG_X86_AX<br/>Bits 0-15"]
    AX --> AL["AL (8-bit low)<br/>ID_REG_X86_AL<br/>Bits 0-7"]
    AX --> AH["AH (8-bit high)<br/>ID_REG_X86_AH<br/>Bits 8-15"]
    
    RAX2["Note: Writing to EAX<br/>zero-extends to RAX<br/>(clears upper 32 bits)"]
    
    style RAX2 fill:#fff,stroke:#333,stroke-width:1px
```

The CPU classes store the full parent register (RAX/EAX) as a byte array, and sub-registers are accessed via pointer arithmetic. For example, in `x8664Cpu`:
- `rax[8]` stores the full 64-bit RAX register
- `EAX` accesses `rax[0..3]` 
- `AX` accesses `rax[0..1]`
- `AL` accesses `rax[0]`
- `AH` accesses `rax[1]`

Sources: [src/libtriton/arch/x86/x8664Cpu.cpp:677-681](), [src/libtriton/includes/triton/x8664Cpu.hpp:81-117]()

### General Purpose Registers

| Register Set | x86 (32-bit) | x86-64 (64-bit) Additional |
|--------------|--------------|---------------------------|
| Accumulator  | EAX/AX/AH/AL | RAX |
| Base         | EBX/BX/BH/BL | RBX |
| Counter      | ECX/CX/CH/CL | RCX |
| Data         | EDX/DX/DH/DL | RDX |
| Source Index | ESI/SI | RSI |
| Dest Index   | EDI/DI | RDI |
| Base Pointer | EBP/BP | RBP |
| Stack Pointer| ESP/SP | RSP |
| Instruction Pointer | EIP | RIP |
| Extended GPRs | - | R8-R15 (with R8D, R8W, R8B sub-registers) |

The `gprSize()` method returns 4 bytes for x86 and 8 bytes for x86-64, representing the size of the primary general-purpose registers.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:317-324](), [src/libtriton/arch/x86/x8664Cpu.cpp:396-403]()

### EFLAGS/RFLAGS

The flags register contains condition codes updated by arithmetic and logical operations:

| Flag | Bit | Name | Purpose |
|------|-----|------|---------|
| CF | 0 | Carry Flag | Unsigned overflow |
| PF | 2 | Parity Flag | Even parity of low byte |
| AF | 4 | Adjust Flag | BCD arithmetic carry |
| ZF | 6 | Zero Flag | Result is zero |
| SF | 7 | Sign Flag | Result is negative |
| OF | 11 | Overflow Flag | Signed overflow |
| DF | 10 | Direction Flag | String operation direction |
| IF | 9 | Interrupt Flag | Interrupt enable |

In Triton, flags are modeled as individual register entities (e.g., `ID_REG_X86_ZF`, `ID_REG_X86_CF`) that are sub-registers of EFLAGS/RFLAGS. The `isFlag()` method identifies these flag registers.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:219-226](), [src/libtriton/arch/x86/x8664Cpu.cpp:283-292]()

### SIMD and FPU Registers

**x87 FPU Registers:**
- **ST0-ST7**: 80-bit floating point registers (10 bytes each)
- **FCW**: FPU Control Word (16-bit)
- **FSW**: FPU Status Word (16-bit)
- **FTW**: FPU Tag Word (16-bit)
- **FOP**: FPU Opcode (16-bit)
- **FIP/FCS**: FPU Instruction Pointer
- **FDP/FDS**: FPU Data Pointer

**MMX Registers:**
- **MM0-MM7**: 64-bit registers (aliased to ST0-ST7 mantissa)

**SSE Registers:**
- **XMM0-XMM7** (x86): 128-bit registers
- **XMM0-XMM15** (x86-64): 128-bit registers
- **MXCSR**: SSE control/status register (32-bit)
- **MXCSR_MASK**: Valid MXCSR bits mask

**AVX Registers:**
- **YMM0-YMM7** (x86): 256-bit registers (extends XMM)
- **YMM0-YMM15** (x86-64): 256-bit registers

**AVX-512 Registers (x86-64 only):**
- **ZMM0-ZMM31**: 512-bit registers (extends YMM)
- **XMM16-XMM31**: Additional 128-bit registers
- **YMM16-YMM31**: Additional 256-bit registers

The CPU classes provide type-checking methods: `isSTX()`, `isMMX()`, `isSSE()`, `isAVX256()`, `isAVX512()`.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:257-294](), [src/libtriton/arch/x86/x8664Cpu.cpp:324-375](), [src/libtriton/includes/triton/x8664Cpu.hpp:133-229]()

### System Registers

**Control Registers (CR0-CR15):**
Control various CPU operation modes and features. Used by `isControl()`.

**Debug Registers (DR0-DR7):**
Hardware breakpoint support. Used by `isDebug()`.

**Segment Registers:**
- **CS**: Code Segment
- **DS**: Data Segment
- **ES**: Extra Segment
- **FS, GS**: Additional segments (often used for thread-local storage)
- **SS**: Stack Segment

**Other System Registers:**
- **EFER**: Extended Feature Enable Register (MSR)
- **TSC**: Time Stamp Counter

Sources: [src/libtriton/arch/x86/x8664Cpu.cpp:376-388](), [src/libtriton/includes/triton/x8664Cpu.hpp:230-280]()

## Memory Management

### Concrete Memory Storage

Both `x86Cpu` and `x8664Cpu` maintain a sparse memory model using `std::unordered_map<uint64, uint8>`:
- Keys represent memory addresses
- Values represent 8-bit concrete values
- Unallocated memory returns 0x00 by default

**Memory Access Methods:**

| Method | Purpose |
|--------|---------|
| `getConcreteMemoryValue(addr)` | Read single byte from address |
| `getConcreteMemoryValue(MemoryAccess)` | Read multi-byte value with proper endianness |
| `getConcreteMemoryAreaValue(baseAddr, size)` | Read contiguous memory region |
| `setConcreteMemoryValue(addr, value)` | Write single byte to address |
| `setConcreteMemoryValue(MemoryAccess, value)` | Write multi-byte value |
| `setConcreteMemoryAreaValue(baseAddr, values)` | Write contiguous memory region |

### Endianness

x86/x86-64 uses **little-endian** byte order. The `getEndianness()` method returns `LE_ENDIANNESS`. Multi-byte reads/writes are automatically handled with little-endian semantics.

For example, reading a 32-bit value at address 0x1000:
- Byte at 0x1000 becomes bits 0-7 (least significant)
- Byte at 0x1001 becomes bits 8-15
- Byte at 0x1002 becomes bits 16-23
- Byte at 0x1003 becomes bits 24-31 (most significant)

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:214-216](), [src/libtriton/arch/x86/x8664Cpu.cpp:278-280](), [src/libtriton/arch/x86/x8664Cpu.cpp:625-656]()

## Disassembly

### Capstone Integration

Both CPU implementations use Capstone as the disassembly engine:
- `x86Cpu` initializes Capstone with `CS_ARCH_X86` and `CS_MODE_32`
- `x8664Cpu` initializes Capstone with `CS_ARCH_X86` and `CS_MODE_64`
- Both use Intel syntax (`CS_OPT_SYNTAX_INTEL`)
- Detail mode is enabled (`CS_OPT_DETAIL`) for operand information

**Disassembly Process Flow**
```mermaid
sequenceDiagram
    participant Inst as Instruction
    participant CPU as x86Cpu/x8664Cpu
    participant Capstone as Capstone Library
    
    Inst->>CPU: disassembly(instruction)
    CPU->>CPU: Check opcode and size defined
    CPU->>Capstone: cs_disasm(handle, opcode, size, addr, 0, &insn)
    Capstone-->>CPU: Disassembled instruction
    CPU->>CPU: Extract mnemonic and operands
    CPU->>CPU: Build OperandWrapper objects
    Note over CPU: Register operands: OperandWrapper(Register)
    Note over CPU: Memory operands: OperandWrapper(MemoryAccess)
    Note over CPU: Immediate operands: OperandWrapper(Immediate)
    CPU->>CPU: Set instruction type (ID_INS_*)
    CPU->>CPU: Set instruction prefix
    CPU->>CPU: Mark branch/control flow
    CPU->>Capstone: cs_free(insn, count)
    CPU-->>Inst: Instruction fully populated
```

### Operand Extraction

The `disassembly()` method extracts three types of operands:

1. **Register Operands**: Mapped from Capstone register IDs to Triton register IDs via `capstoneRegisterToTritonRegister()`
2. **Memory Operands**: Decomposed into segment, base, index, displacement, and scale components
3. **Immediate Operands**: Direct constant values with appropriate size

Memory operands support PC-relative addressing. If the base register is the program counter (EIP/RIP), the `setPcRelative()` method is called with the next instruction address.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:432-542](), [src/libtriton/arch/x86/x8664Cpu.cpp:510-622](), [src/libtriton/arch/x86/x86Cpu.cpp:48-58]()

## Instruction Semantics

### The x86Semantics Class

The `x86Semantics` class implements instruction-level behavior for symbolic execution. It implements the `SemanticsInterface` and provides a `buildSemantics()` method that dispatches to specific instruction handlers.

**x86Semantics Components**
```mermaid
classDiagram
    class SemanticsInterface {
        <<interface>>
        +buildSemantics(Instruction) exception_e
    }
    
    class x86Semantics {
        -Architecture* architecture
        -SymbolicEngine* symbolicEngine
        -TaintEngine* taintEngine
        -SharedModes modes
        -SharedAstContext astCtxt
        -exception_e exception
        +x86Semantics(...)
        +buildSemantics(Instruction) exception_e
        -add_s(Instruction) void
        -sub_s(Instruction) void
        -mov_s(Instruction) void
        -push_s(Instruction) void
        -pop_s(Instruction) void
        -cfAdd_s(...) void
        -ofAdd_s(...) void
        -zf_s(...) void
        -sf_s(...) void
        -pf_s(...) void
    }
    
    SemanticsInterface <|-- x86Semantics
```

The `buildSemantics()` method uses a large switch statement to dispatch based on instruction type (e.g., `ID_INS_ADD`, `ID_INS_SUB`). Each case calls a corresponding handler method (e.g., `add_s()`, `sub_s()`).

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:425-444](), [src/libtriton/arch/x86/x86Semantics.cpp:447-1076]()

### Instruction Handler Pattern

Each instruction handler follows a common pattern:
1. Extract operands from the instruction
2. Get symbolic AST nodes for operands via `symbolicEngine->getOperandAst()`
3. Create AST node representing the operation (e.g., `astCtxt->bvadd(op1, op2)`)
4. Create symbolic expression linking the result to the destination
5. Spread taint from source(s) to destination
6. Update affected flags by calling flag helper methods
7. Call `controlFlow_s()` to update the program counter

**Instruction Processing Example (Simplified ADD)**
```mermaid
sequenceDiagram
    participant IB as IrBuilder
    participant Sem as x86Semantics
    participant SE as SymbolicEngine
    participant AST as AstContext
    
    IB->>Sem: buildSemantics(instruction)
    Sem->>Sem: Switch on instruction type
    Sem->>Sem: call add_s(instruction)
    Sem->>SE: getOperandAst(instruction, dst)
    SE-->>Sem: dstAst
    Sem->>SE: getOperandAst(instruction, src)
    SE-->>Sem: srcAst
    Sem->>AST: bvadd(dstAst, srcAst)
    AST-->>Sem: addNode
    Sem->>SE: createSymbolicExpression(inst, addNode, dst)
    SE-->>Sem: expression (parent)
    Sem->>Sem: cfAdd_s(inst, parent, dst, dstAst, srcAst)
    Sem->>Sem: ofAdd_s(inst, parent, dst, dstAst, srcAst)
    Sem->>Sem: zf_s(inst, parent, dst)
    Sem->>Sem: sf_s(inst, parent, dst)
    Sem->>Sem: pf_s(inst, parent, dst)
    Sem->>Sem: controlFlow_s(inst)
    Sem-->>IB: NO_FAULT
```

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:447-550]()

### Flag Calculation Methods

The `x86Semantics` class contains specialized methods for each flag, tailored to different operation types. These methods create symbolic AST expressions that precisely model flag behavior.

**Common Flag Methods:**

| Method Pattern | Purpose | Example Methods |
|----------------|---------|-----------------|
| `af_s()` | Adjust Flag calculation | `af_s()`, `afAaa_s()`, `afNeg_s()` |
| `cfXXX_s()` | Carry Flag for operation XXX | `cfAdd_s()`, `cfSub_s()`, `cfMul_s()`, `cfShl_s()` |
| `ofXXX_s()` | Overflow Flag for operation XXX | `ofAdd_s()`, `ofSub_s()`, `ofMul_s()`, `ofShl_s()` |
| `pf_s()` | Parity Flag (even parity of low byte) | `pf_s()`, `pfShl_s()` |
| `sf_s()` | Sign Flag (MSB of result) | `sf_s()`, `sfShl_s()` |
| `zf_s()` | Zero Flag (result == 0) | `zf_s()`, `zfShl_s()` |

Each flag method:
1. Creates an AST expression for the flag's new value
2. Creates a symbolic expression associating the AST with the flag register
3. Propagates taint from the parent operation to the flag

Sources: [src/libtriton/includes/triton/x86Semantics.hpp:100-430]()

## Supported Instructions

The x86Semantics implementation supports **over 200 instructions** covering the full range of x86 and x86-64 operation modes. Each instruction has a dedicated semantic handler (e.g., `add_s()`, `mov_s()`).

### Instruction Categories

| Category | Count | Example Instructions |
|----------|-------|---------------------|
| **Arithmetic** | ~30 | ADD, ADC, SUB, SBB, MUL, IMUL, DIV, IDIV, INC, DEC, NEG, ADCX |
| **Logical** | ~20 | AND, OR, XOR, NOT, ANDN, TEST |
| **Bit Manipulation** | ~25 | SHL, SHR, SAR, ROL, ROR, RCL, RCR, SHLD, SHRD, BT, BTC, BTR, BTS, BSF, BSR, BSWAP |
| **Data Transfer** | ~40 | MOV, MOVABS, MOVSX, MOVZX, MOVSXD, MOVBE, PUSH, POP, XCHG, XADD, LEA, CMOV*, CMPXCHG |
| **String Operations** | ~12 | MOVS*, LODS*, STOS*, CMPS*, SCAS* (B/W/D/Q variants) |
| **Control Flow** | ~30 | JMP, Jcc (JE, JNE, JA, JB, etc.), CALL, RET, LOOP, JCXZ, JECXZ, JRCXZ |
| **Stack Operations** | ~8 | PUSH, POP, PUSHF*, POPF*, PUSHA*, POPA*, ENTER, LEAVE |
| **MMX/SSE** | ~40 | MOVD, MOVQ, MOVDQA, MOVDQU, PADDB, PADDW, PADDD, PADDQ, PSUBB, PAND, POR, PXOR, PCMPEQ*, PCMPGT*, PMAXUB, PMINUB |
| **SSE2/SSE3/SSE4** | ~30 | MOVAPD, MOVAPS, MOVUPD, MOVUPS, ANDPD, ANDPS, ORPD, ORPS, XORPD, XORPS, PEXTRB, PEXTRD, PEXTRQ, PEXTRW, PINSRB, PINSRD, PINSRQ, PINSRW |
| **AVX/AVX2** | ~35 | VMOVD, VMOVQ, VMOVDQA, VMOVDQU, VMOVAPS, VMOVUPS, VPADDB, VPADDD, VPADDW, VPAND, VPANDN, VPOR, VPXOR, VEXTRACTI128, VPERM2I128, VPERMQ |
| **BMI1/BMI2** | ~10 | ANDN, BEXTR, BLSI, BLSMSK, BLSR, TZCNT, LZCNT, MULX, RORX, SARX, SHLX, SHRX |
| **System/Privileged** | ~15 | CPUID, RDTSC, SYSENTER, SYSCALL, CLI, STI, CLC, CLD, CMC, STC, STD, CLTS, INVD, INVLPG, CLFLUSH |
| **FPU x87** | ~5 | FXSAVE, FXSAVE64, FXRSTOR, FXRSTOR64, WAIT |
| **Misc** | ~15 | NOP, ENDBR32, ENDBR64, INT3, LAHF, SAHF, CBW, CWDE, CDQE, CWD, CDQ, CQO, POPCNT, EXTRACTPS, LDMXCSR, STMXCSR |

### Full Instruction List

The complete instruction list with extensions and descriptions is documented in [src/libtriton/arch/x86/x86Semantics.cpp:27-417](). This includes:

**Sample of Supported Instructions:**
- **AAA**: ASCII Adjust After Addition
- **AAD**: ASCII Adjust AX Before Division  
- **AAM**: ASCII Adjust AX After Multiply
- **AAS**: ASCII Adjust AL After Subtraction
- **ADC**: Add with Carry
- **ADCX** (adx): Unsigned Integer Addition with Carry Flag
- **ADD**: Add
- **AND**: Logical AND
- **ANDN** (bmi1): Logical AND NOT
- **ANDNPD** (sse2): Bitwise Logical AND NOT of Packed Double-Precision
- **ANDNPS** (sse1): Bitwise Logical AND NOT of Packed Single-Precision
- **ANDPD** (sse2): Bitwise Logical AND of Packed Double-Precision
- **ANDPS** (sse1): Bitwise Logical AND of Packed Single-Precision
- **BEXTR** (bmi1/tbm): Bit Field Extract
- **BLSI** (bmi1): Extract Lowest Set Isolated Bit
- **BLSMSK** (bmi1): Get Mask Up to Lowest Set Bit
- **BLSR** (bmi1): Reset Lowest Set Bit
- ...and 200+ more

Each instruction entry documents:
- Mnemonic
- Required CPU extension (if any)
- Description

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:27-417]()

## Integration with Symbolic Engine

The x86Semantics module relies heavily on the SymbolicEngine to create and manage symbolic expressions. This integration is key to Triton's ability to perform symbolic execution of x86 code.

```mermaid
sequenceDiagram
    participant Inst as Instruction
    participant x86Sem as x86Semantics
    participant SymEngine as SymbolicEngine
    participant AstCtx as AstContext
    
    Inst->>x86Sem: buildSemantics(instruction)
    x86Sem->>x86Sem: Identify instruction type
    x86Sem->>x86Sem: Call handler (e.g., add_s)
    x86Sem->>SymEngine: getOperandAst(instruction, operand)
    SymEngine-->>x86Sem: Returns AST for operand
    x86Sem->>AstCtx: bvadd(op1, op2)
    AstCtx-->>x86Sem: Returns new AST node
    x86Sem->>SymEngine: createSymbolicExpression(inst, node, dest, comment)
    SymEngine-->>x86Sem: Returns symbolic expression
    x86Sem->>x86Sem: Update flags (af_s, cf_s, etc.)
    x86Sem->>SymEngine: createSymbolicExpression(inst, flagExpr, flagReg, comment)
    SymEngine-->>x86Sem: Returns flag symbolic expression
    x86Sem->>x86Sem: controlFlow_s(instruction)
    x86Sem-->>Inst: Return exception status
```

Key interactions include:
1. Getting AST representations of operands 
2. Creating AST nodes for operations
3. Creating symbolic expressions for results
4. Creating symbolic expressions for flags

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:677-697](), [src/libtriton/arch/x86/x86Semantics.cpp:447-550]()

## Using x86 Semantics in Triton

### Python Usage Example

Using x86 semantics in Triton typically involves:
1. Creating a TritonContext
2. Setting the architecture to x86 or x86-64
3. Processing instructions

```python
from triton import TritonContext, ARCH

# Create a Triton context
ctx = TritonContext()

# Set the architecture to x86-64
ctx.setArchitecture(ARCH.X86_64)

# Create an instruction
instruction = Instruction(b"\x48\x01\xd8")  # add rax, rbx

# Process the instruction (disassembly + symbolic execution)
ctx.processing(instruction)

# Access symbolic expressions created during processing
for expr in instruction.getSymbolicExpressions():
    print(expr)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:307-313]()

## Implementation Details

### Memory and Register Handling

The x86 semantics module interfaces with the symbolic engine to handle memory and register accesses:

1. **Register Access**: Uses `getRegisterAst` to get symbolic representations of registers
2. **Memory Access**: Uses `getMemoryAst` to get symbolic representations of memory
3. **Expression Creation**: Uses `createSymbolicExpression` to create new expressions

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:222-227](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:177-220]()

### Flag Update Process

When updating flags, the semantics module:

1. Creates an AST node representing the flag's new value
2. Creates a symbolic expression tying the flag to its new value
3. Propagates taint information from the parent operation to the flag

Sources: [src/libtriton/includes/triton/x86Semantics.hpp:100-290]()

## Conclusion

The x86 Semantics module is a vital component of Triton's ability to analyze x86 and x86-64 code. By accurately modeling the behavior of x86 instructions, including their effects on flags and registers, it enables sophisticated symbolic execution and taint analysis.

The module interfaces closely with the Symbolic Engine to create and manage symbolic expressions, which form the basis for Triton's capabilities in vulnerability discovery, exploit development, and reverse engineering.

---

