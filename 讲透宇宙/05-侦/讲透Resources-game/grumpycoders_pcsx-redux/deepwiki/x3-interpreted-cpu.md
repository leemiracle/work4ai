<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · extra page Interpreted CPU · fetched 2026-11-16 -->

# Interpreted CPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)

</details>



The Interpreted CPU is a MIPS R3000A processor emulation implementation that executes PlayStation instructions through interpretation rather than dynamic recompilation. It provides a reference implementation that prioritizes accuracy, compatibility, and debugging visibility over maximum execution speed, executing each instruction individually through lookup tables and function dispatch.

For information about the dynamic recompilers that provide faster execution, see [x86-64 Dynamic Recompiler](#2.1.2) and [ARM64 Dynamic Recompiler](#2.1.3). For details about the overall CPU emulation architecture, see [CPU Emulation](#2.1).

Sources: [src/core/psxinterpreter.cc:84-135](), [src/core/r3000a.h:259-270]()

## Architecture Overview

The Interpreted CPU is implemented as the `InterpretedCPU` class that inherits from the base `R3000Acpu` class. This design allows the emulator to switch between different CPU implementations (interpreter vs dynamic recompilers) at runtime via the `Cpus` factory method.

```mermaid
classDiagram
    class R3000Acpu {
        +psxRegisters m_regs
        +Execute() virtual
        +Init() virtual
        +Reset() virtual
        +exception(code, bd, cop0)
        +branchTest()
    }
    
    class InterpretedCPU {
        +Execute() override
        +execBlock~debug,trace~()
        +psxADD(uint32_t code)
        +psxSUB(uint32_t code)
        +psxLW(uint32_t code)
        +psxSW(uint32_t code)
        -s_pPsxBSC cIntFunc_t*
        -s_pPsxSPC cIntFunc_t*
    }
    
    class Cpus {
        +Interpreted() static
        +DynaRec() static
    }
    
    R3000Acpu <|-- InterpretedCPU
    Cpus ..> InterpretedCPU : "creates"
```

Sources: [src/core/psxinterpreter.cc:91-143](), [src/core/r3000a.cc:40-55]()

## Instruction Dispatch Mechanism and Execution Flow

The interpreter uses static function pointer tables to dispatch instructions based on their opcode fields. This provides efficient lookup while maintaining clean code organization across instruction types.

| Table Name | Purpose | Size | Opcode Field |
|------------|---------|------|--------------|
| `s_pPsxBSC` | Basic instructions | 64 entries | `_Op_` (bits 31-26) |
| `s_pPsxSPC` | SPECIAL instructions | 64 entries | `_Funct_` (bits 5-0) |
| `s_pPsxREG` | REGIMM instructions | 32 entries | `_Rt_` (bits 20-16) |
| `s_pPsxCP0` | COP0 instructions | 32 entries | `_Rs_` (bits 25-21) |
| `s_pPsxCP2` | COP2/GTE data instructions | 64 entries | `_Funct_` (bits 5-0) |
| `s_pPsxCP2BSC` | COP2/GTE control instructions | 32 entries | `_Rs_` (bits 25-21) |

The initialization of these tables occurs in `InterpretedCPU::Init`, where member function pointers are assigned to their respective slots.

```mermaid
flowchart TD
    A["Execute()"] --> B{"Debug/Trace Flags?"}
    B --> C["execBlock<debug, trace>()"]
    C --> D["m_mem->read32(_PC_, &code)"]
    D --> E["Decode Instruction Fields"]
    E --> F{"Opcode Field _Op_"}
    F -->|"SPECIAL"| G["s_pPsxSPC[_Funct_]"]
    F -->|"REGIMM"| H["s_pPsxREG[_Rt_]"]
    F -->|"Basic Opcode"| I["s_pPsxBSC[_Op_]"]
    G --> J["(this->*handler)(code)"]
    H --> J
    I --> J
    J --> K["Update PC / branchTest()"]
    K --> D
```

Sources: [src/core/psxinterpreter.cc:146-165](), [src/core/psxinterpreter.cc:1138-1229]()

## Key Implementation Features

### Load Delay Slot Emulation
The R3000A processor has a load delay slot where the result of a load instruction becomes available one instruction later. The `InterpretedCPU` implements this using `m_delayedLoadInfo` and `m_currentDelayedLoad`. When a load occurs, the value is buffered and only written to the target GPR after the subsequent instruction finishes execution.

Sources: [src/core/psxinterpreter.cc:96-139](), [src/core/r3000a.cc:63-65]()

### Branch Delay Slots and Exception Handling
All branch and jump instructions have a delay slot where the instruction immediately following the branch executes before the branch takes effect. The `exception()` method handles hardware and software exceptions (such as `Syscall` or `Break`). An exception taken in a branch delay slot cancels the pending branch, updates CP0 registers like `EPC` and `Cause`, and redirects the program counter to the appropriate exception vector.

Sources: [src/core/psxinterpreter.cc:101-125](), [src/core/r3000a.cc:80-109]()

### branchTest() Timing Mechanism
The `branchTest()` function synchronizes emulation cycles, updates timers and counters via `m_counters->update()`, and polls for pending interrupts between instruction blocks.

Sources: [src/core/r3000a.h:205-216]()

## PGXP Integration

The interpreter supports Parallel/Precision Geometry Xform Pipeline (PGXP). PGXP integration is handled through alternate instruction tables assigned dynamically via `SetPGXPMode()`.

```mermaid
graph TD
    A["SetPGXPMode(uint32_t pgxpMode)"] --> B{"pgxpMode value"}
    B -->|"0"| C["Standard Dispatch Tables"]
    B -->|"1"| D["PGXP Memory Tables"]
    B -->|"2"| E["PGXP Full Tables"]
    C --> F["Standard Handlers (psxLW, psxADD...)"]
    D --> G["pgxpPsxLW / Standard Math"]
    E --> H["pgxpPsxLW / pgxpPsxADD"]
```

PGXP functions wrap standard MIPS behavior with high-precision coordinate tracking, enabling sub-pixel precision correction during geometry transformations.

Sources: [src/core/psxinterpreter.cc:134-135](), [src/core/psxinterpreter.cc:1660-1690]()

---

