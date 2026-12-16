<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page CPU Interface and Specifications · fetched 2026-11-16 -->

# CPU Interface and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



## Purpose and Scope

This page documents the abstraction layer that enables Triton's multi-architecture support. The CPU Interface defines a uniform API for interacting with different CPU architectures, while Architecture Specifications handle the translation between Capstone disassembler identifiers and Triton's internal representation. 

For information about specific architecture semantics and instruction implementations, see [x86/x86_64 Architecture](#2.2.2), [AArch64 Architecture](#2.2.3), and [ARM32 Architecture](#2.2.4). For the higher-level orchestration, see [Architecture Support](#2.2).

---

## CpuInterface Abstract Base Class

The `CpuInterface` class defines the contract that all CPU implementations must fulfill. It serves as the abstract base class for architecture-specific CPU classes.

### Core Interface Methods

```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +clear() void
        +getEndianness() endianness_e
        +isFlag(regId) bool
        +isRegister(regId) bool
        +isRegisterValid(regId) bool
        +numberOfRegisters() uint32
        +gprSize() uint32
        +gprBitSize() uint32
        +getAllRegisters() unordered_map
        +getParentRegisters() set
        +getRegister(id) Register
        +getRegister(name) Register
        +getParentRegister(reg) Register
        +getProgramCounter() Register
        +getStackPointer() Register
        +disassembly(inst) void
        +getConcreteMemoryValue(addr) uint8
        +getConcreteRegisterValue(reg) uint512
        +setConcreteMemoryValue(addr, value) void
        +setConcreteRegisterValue(reg, value) void
    }
    
    class x86Cpu {
        -handle: size_t
        -memory: unordered_map
        -eax[4]: uint8
        -ebx[4]: uint8
        +isGPR(regId) bool
        +isMMX(regId) bool
        +isSSE(regId) bool
        +isAVX256(regId) bool
    }
    
    class x8664Cpu {
        -handle: size_t
        -memory: unordered_map
        -rax[8]: uint8
        -rbx[8]: uint8
        +isGPR(regId) bool
        +isMMX(regId) bool
        +isSSE(regId) bool
        +isAVX512(regId) bool
    }
    
    class Arm32Cpu {
        -handleArm: size_t
        -handleThumb: size_t
        -r0[4]: uint8
        -r1[4]: uint8
        -thumb: bool
        +isGPR(regId) bool
        +isThumb() bool
        +setThumb(state) void
    }
    
    class AArch64Cpu {
        -handle: size_t
        -memory: unordered_map
        -x0[8]: uint8
        -x1[8]: uint8
        +isGPR(regId) bool
        +isScalarRegister(regId) bool
        +isVectorRegister(regId) bool
        +isSystemRegister(regId) bool
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    CpuInterface <|-- Arm32Cpu
    CpuInterface <|-- AArch64Cpu
```

**Sources:** [src/libtriton/includes/triton/cpuInterface.hpp:40-143](), [src/libtriton/includes/triton/x86Cpu.hpp:52-300](), [src/libtriton/includes/triton/x8664Cpu.hpp:52-348](), [src/libtriton/includes/triton/arm32Cpu.hpp:60-234](), [src/libtriton/includes/triton/aarch64Cpu.hpp:60-288]()

### Register and Memory State Management

Each CPU implementation maintains concrete state through:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **memory** | `unordered_map<uint64, uint8>` mapping addresses to byte values | All architectures |
| **Register arrays** | Raw byte arrays for each register (e.g., `rax[8]`, `x0[8]`, `r0[4]`) | Architecture-specific |
| **Capstone handle** | Disassembler context handle(s) | `handle` field or `handleArm`/`handleThumb` for ARM32 |
| **id2reg** | Map from register enum to Register object | Inherited from Specifications |
| **name2id** | Map from register name string to register enum | Inherited from Specifications |

The register arrays use fixed-size byte buffers that overlay the register hierarchy. For example, in x86_64:
- `rax[8]` stores the full 64-bit register
- Reading `EAX` accesses `rax[0-3]`
- Reading `AX` accesses `rax[0-1]`
- Reading `AH` accesses `rax[1]`
- Reading `AL` accesses `rax[0]`

**Sources:** [src/libtriton/includes/triton/x8664Cpu.hpp:79-276](), [src/libtriton/includes/triton/x86Cpu.hpp:79-213](), [src/libtriton/arch/x86/x8664Cpu.cpp:669-831]()

---

## Architecture Specifications

Architecture Specifications classes provide the mapping layer between Capstone's enum values and Triton's internal representation. Each architecture has a corresponding Specifications class.

### Capstone to Triton ID Translation Flow

```mermaid
flowchart TD
    Capstone["Capstone Disassembler<br/>cs_insn* insn<br/>cs_x86_op* operand"]
    
    CapstoneReg["Capstone Register ID<br/>X86_REG_RAX = 35"]
    CapstoneIns["Capstone Instruction ID<br/>X86_INS_ADD = 8"]
    
    SpecReg["capstoneRegisterToTritonRegister()"]
    SpecIns["capstoneInstructionToTritonInstruction()"]
    
    TritonReg["Triton Register ID<br/>ID_REG_X86_RAX"]
    TritonIns["Triton Instruction ID<br/>ID_INS_ADD"]
    
    RegMap["id2reg map<br/>ID_REG_X86_RAX → Register object"]
    
    RegObj["Register Object<br/>name: 'rax'<br/>parent: ID_REG_X86_RAX<br/>high: 63, low: 0"]
    
    Capstone --> CapstoneReg
    Capstone --> CapstoneIns
    
    CapstoneReg --> SpecReg
    CapstoneIns --> SpecIns
    
    SpecReg --> TritonReg
    SpecIns --> TritonIns
    
    TritonReg --> RegMap
    RegMap --> RegObj
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:63-82](), [src/libtriton/arch/x86/x86Specifications.cpp:85-5447]()

### Specifications Class Structure

Each architecture inherits from its Specifications class:

| Architecture | CPU Class | Specifications Class | Spec File |
|--------------|-----------|---------------------|-----------|
| x86 | `x86Cpu` | `x86Specifications` | `triton/x86.spec` |
| x86_64 | `x8664Cpu` | `x86Specifications` | `triton/x86.spec` |
| ARM32 | `Arm32Cpu` | `Arm32Specifications` | `triton/arm32.spec` |
| AArch64 | `AArch64Cpu` | `AArch64Specifications` | `triton/aarch64.spec` |
| RISC-V 32 | `riscv32Cpu` | `riscvSpecifications` | `triton/riscv32.spec` |
| RISC-V 64 | `riscv64Cpu` | `riscvSpecifications` | `triton/riscv64.spec` |

The Specifications classes contain two key methods:

1. **`capstoneRegisterToTritonRegister(uint32 id)`** - Converts Capstone register enums to Triton register enums
2. **`capstoneInstructionToTritonInstruction(uint32 id)`** - Converts Capstone instruction enums to Triton instruction enums

**Sources:** [src/libtriton/includes/triton/x86Specifications.hpp:46-127](), [src/libtriton/arch/x86/x86Specifications.cpp:22-60]()

---

## Register Enumeration System

The register enumeration system maps register identifiers to `Register` objects containing metadata about each register.

### Register Specification Format

Registers are defined using the `REG_SPEC` macro in architecture-specific `.spec` files. For x86/x86_64, the format is:

```
REG_SPEC(UPPER_NAME, LOWER_NAME, X86_64_UPPER, X86_64_LOWER, X86_64_PARENT, X86_UPPER, X86_LOWER, X86_PARENT, X86_AVAIL)
```

Example from `x86.spec`:
```
REG_SPEC(RAX, rax, 63, 0, RAX, -, -, -, 0)
REG_SPEC(EAX, eax, 31, 0, RAX, 31, 0, EAX, 1)
REG_SPEC(AX,  ax,  15, 0, RAX, 15, 0, EAX, 1)
REG_SPEC(AH,  ah,  15, 8, RAX, 15, 8, EAX, 1)
REG_SPEC(AL,  al,   7, 0, RAX,  7, 0, EAX, 1)
```

### Register Hierarchy and Mappings

```mermaid
graph TD
    subgraph "Register Definition (.spec file)"
        Spec["REG_SPEC(RAX, rax, 63, 0, RAX, -, -, -, 0)"]
    end
    
    subgraph "Specifications Constructor"
        Build["x86Specifications::x86Specifications()"]
        CreateReg["Create Register object:<br/>id = ID_REG_X86_RAX<br/>name = 'rax'<br/>parent = ID_REG_X86_RAX<br/>high = 63, low = 0"]
        
        Build --> CreateReg
    end
    
    subgraph "Internal Mappings"
        ID2Reg["id2reg map<br/>ID_REG_X86_RAX → Register(...)"]
        Name2ID["name2id map<br/>'rax' → ID_REG_X86_RAX"]
        
        CreateReg --> ID2Reg
        CreateReg --> Name2ID
    end
    
    subgraph "Public API"
        GetByID["getRegister(ID_REG_X86_RAX)"]
        GetByName["getRegister('rax')"]
        GetParent["getParentRegister(Register&)"]
        
        ID2Reg --> GetByID
        Name2ID --> GetByName
        GetByName --> GetByID
    end
    
    Spec --> Build
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:22-60](), [src/libtriton/arch/x86/x8664Cpu.cpp:470-497]()

### Register Access Methods

The `CpuInterface` provides several methods for register lookup:

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `getRegister` | `register_e id` | `const Register&` | Retrieve register by enum ID |
| `getRegister` | `string name` | `const Register&` | Retrieve register by name (case-insensitive) |
| `getParentRegister` | `Register& reg` | `const Register&` | Get the parent register of a sub-register |
| `getParentRegister` | `register_e id` | `const Register&` | Get parent register by ID |
| `getAllRegisters` | none | `unordered_map<register_e, Register>&` | Get all registers |
| `getParentRegisters` | none | `set<const Register*>` | Get only top-level parent registers |

Example usage patterns:
- `getRegister(ID_REG_X86_AL)` → returns Register for AL
- `getRegister("al")` → same, via name lookup
- `getParentRegister(AL_register)` → returns Register for RAX

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:470-507](), [src/libtriton/includes/triton/cpuInterface.hpp:88-113]()

---

## Instruction Enumeration System

The instruction enumeration maps Capstone instruction IDs to Triton instruction IDs, enabling architecture-independent instruction processing.

### Instruction ID Translation

```mermaid
flowchart LR
    subgraph Capstone
        CINS["capstone::X86_INS_ADD<br/>value: 8"]
    end
    
    subgraph "Specifications"
        Switch["switch(id)<br/>case X86_INS_ADD:"]
        Map["return ID_INS_ADD"]
    end
    
    subgraph Triton
        TINS["triton::arch::x86::ID_INS_ADD"]
    end
    
    subgraph "Instruction Object"
        InstType["Instruction::setType(ID_INS_ADD)"]
    end
    
    CINS --> Switch
    Switch --> Map
    Map --> TINS
    TINS --> InstType
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:85-5447](), [src/libtriton/arch/x86/x8664Cpu.cpp:545-546]()

### Instruction Prefix and Metadata

Beyond instruction type, the Specifications handle additional instruction metadata:

| Metadata | Method | Description |
|----------|--------|-------------|
| Prefix | `capstonePrefixToTritonPrefix()` | Maps instruction prefixes (REP, LOCK, etc.) |
| Condition Code | `capstoneConditionToTritonCondition()` | Maps conditional codes (ARM/AArch64) |
| Shift Type | `capstoneShiftToTritonShift()` | Maps shift operations (ARM/AArch64) |
| Extend Type | `capstoneExtendToTritonExtend()` | Maps extend operations (AArch64) |
| VAS Type | `capstoneVASToTritonVAS()` | Maps vector arrangement specifiers (AArch64) |

Example from x86 prefix handling:
```cpp
// In x86Specifications.cpp
triton::arch::x86::prefix_e capstonePrefixToTritonPrefix(triton::uint32 id) {
  switch (id) {
    case triton::extlibs::capstone::X86_PREFIX_LOCK:
      return triton::arch::x86::ID_PREFIX_LOCK;
    case triton::extlibs::capstone::X86_PREFIX_REP:
      return triton::arch::x86::ID_PREFIX_REP;
    // ... more cases
  }
}
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:5449-5558](), [src/libtriton/arch/x86/x8664Cpu.cpp:548]()

---

## Disassembly Integration

Each CPU implementation integrates with Capstone for disassembly through the `disassembly()` method. This method populates an `Instruction` object with operands and metadata.

### Disassembly Workflow

```mermaid
flowchart TD
    Input["Instruction object<br/>opcode bytes<br/>address"]
    
    CapstoneCall["cs_disasm(handle, opcode, size, addr, 0, &insn)"]
    
    CapstoneResult["cs_insn* insn<br/>cs_detail* detail"]
    
    ExtractOps["Extract operands<br/>detail->x86.operands[]<br/>detail->arm.operands[]"]
    
    TypeConv["Convert types:<br/>capstoneRegisterToTritonRegister()<br/>capstoneInstructionToTritonInstruction()"]
    
    BuildOps["Build OperandWrapper objects:<br/>Register<br/>MemoryAccess<br/>Immediate"]
    
    PopulateInst["Populate Instruction:<br/>setType()<br/>setDisassembly()<br/>operands.push_back()"]
    
    Input --> CapstoneCall
    CapstoneCall --> CapstoneResult
    CapstoneResult --> ExtractOps
    ExtractOps --> TypeConv
    TypeConv --> BuildOps
    BuildOps --> PopulateInst
```

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:510-622](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:249-542](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:369-737]()

### Architecture-Specific Disassembly Details

#### x86/x86_64

- Single Capstone handle initialized in `disassInit()` with `CS_MODE_32` or `CS_MODE_64`
- Operand types: `X86_OP_IMM`, `X86_OP_MEM`, `X86_OP_REG`
- Memory operands include segment, base, index, displacement, and scale
- PC-relative addressing detected via base register check

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:48-58](), [src/libtriton/arch/x86/x8664Cpu.cpp:554-603]()

#### ARM32

- Dual Capstone handles: `handleArm` and `handleThumb` for ARM and Thumb modes
- Mode switching via `thumb` boolean flag
- IT block processing for conditional execution
- Shift and subtract flags on register and immediate operands

**Sources:** [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:60-81](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:311-344]()

#### AArch64

- Single Capstone handle with `CS_MODE_ARM`
- Extended operand metadata: VAS (Vector Arrangement Specifier), extend type, shift type
- System register handling via `capstoneRegisterToTritonRegister()`
- Memory operands include barrier and index modes

**Sources:** [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:49-58](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:418-625]()

---

## Python Namespace Generation

The register and instruction enumerations are exposed to Python through namespace generation in the bindings layer.

### Register Namespace Structure

```mermaid
graph TD
    subgraph "Python REG Namespace"
        REG["REG"]
        X86["REG.X86"]
        X8664["REG.X86_64"]
        AARCH64["REG.AARCH64"]
        ARM32["REG.ARM32"]
        
        REG --> X86
        REG --> X8664
        REG --> AARCH64
        REG --> ARM32
    end
    
    subgraph "X86_64 Registers"
        RAX["REG.X86_64.RAX = ID_REG_X86_RAX"]
        EAX["REG.X86_64.EAX = ID_REG_X86_EAX"]
        AX["REG.X86_64.AX = ID_REG_X86_AX"]
        
        X8664 --> RAX
        X8664 --> EAX
        X8664 --> AX
    end
    
    subgraph "Generation Process"
        Spec["#define REG_SPEC macro"]
        Init["initRegNamespace()"]
        Dict["xPyDict_SetItemString()"]
        
        Spec --> Init
        Init --> Dict
    end
    
    Dict --> X8664
```

The register namespace is populated by processing `.spec` files with conditional compilation:

```cpp
// From initRegNamespace.cpp
#define REG_SPEC(UPPER_NAME, _1, _2, _3, _4, _5, _6, _7, _8) \
  xPyDict_SetItemString(x8664RegistersDict, #UPPER_NAME, \
    PyLong_FromUint32(triton::arch::ID_REG_X86_##UPPER_NAME));
#define REG_SPEC_NO_CAPSTONE REG_SPEC
#include "triton/x86.spec"
```

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:86-114](), [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp:44-97]()

---

## Architecture Initialization in Context

The `Architecture` class uses the CPU interface through a factory pattern:

```mermaid
flowchart TD
    User["User calls<br/>setArchitecture(ARCH_X86_64)"]
    
    Factory["Architecture::setArchitecture()"]
    
    Switch["switch(arch)"]
    
    CreateCPU["cpu.reset(new x8664Cpu(callbacks))"]
    
    CPUInit["x8664Cpu constructor:<br/>1. Initialize x86Specifications<br/>2. Build id2reg & name2id<br/>3. disassInit() - open Capstone"]
    
    Ready["cpu interface ready<br/>via Architecture::cpu"]
    
    User --> Factory
    Factory --> Switch
    Switch --> CreateCPU
    CreateCPU --> CPUInit
    CPUInit --> Ready
```

The initialization sequence:
1. User calls `Context::setArchitecture()` or `Architecture::setArchitecture()`
2. Factory creates appropriate CPU implementation (x86Cpu, x8664Cpu, Arm32Cpu, etc.)
3. CPU constructor calls Specifications base class constructor
4. Specifications constructor processes `.spec` file to build mappings
5. CPU constructor initializes Capstone disassembler
6. CPU instance stored in `Architecture::cpu` unique_ptr

**Sources:** [src/libtriton/arch/architecture.cpp:53-72](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-32](), [src/libtriton/arch/x86/x86Specifications.cpp:22-60]()

---

## Summary Table: Architecture-Specific Details

| Feature | x86 | x86_64 | ARM32 | AArch64 | RISC-V |
|---------|-----|--------|-------|---------|--------|
| **Endianness** | LE | LE | LE | LE | LE/BE |
| **GPR Size** | 4 bytes | 8 bytes | 4 bytes | 8 bytes | 4/8 bytes |
| **Capstone Handles** | 1 | 1 | 2 (ARM/Thumb) | 1 | 1 |
| **Register Count** | ~200 | ~500+ | ~20 | ~600+ | ~100 |
| **PC Register** | EIP | RIP | PC | PC | PC |
| **SP Register** | ESP | RSP | SP | SP | SP |
| **Special Features** | FPU, SSE, AVX-256 | FPU, SSE, AVX-512 | IT blocks, Thumb | VAS, System regs | CSR regs |
| **Conditional Execution** | Via Jcc | Via Jcc | On most instructions | On branches | On branches |
| **Memory Model** | Seg:Base+Index*Scale+Disp | Seg:Base+Index*Scale+Disp | Base+/-Index<<Shift+/-Disp | Base+Index<<Shift+Disp | Base+Disp |

**Sources:** [src/libtriton/arch/x86/x86Cpu.cpp:214-309](), [src/libtriton/arch/x86/x8664Cpu.cpp:278-403](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:140-177](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:229-281]()

---

