<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 3 Supported Architectures · fetched 2026-11-16 -->

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [CREDITS.md](CREDITS.md)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TODO](TODO)
- [qiling/__init__.py](qiling/__init__.py)
- [qiling/arch/arch.py](qiling/arch/arch.py)
- [qiling/arch/arm.py](qiling/arch/arm.py)
- [qiling/arch/arm64.py](qiling/arch/arm64.py)
- [qiling/arch/cortex_m.py](qiling/arch/cortex_m.py)
- [qiling/arch/mips.py](qiling/arch/mips.py)
- [qiling/arch/ppc.py](qiling/arch/ppc.py)
- [qiling/arch/ppc_const.py](qiling/arch/ppc_const.py)
- [qiling/arch/register.py](qiling/arch/register.py)
- [qiling/arch/riscv.py](qiling/arch/riscv.py)
- [qiling/arch/riscv64.py](qiling/arch/riscv64.py)
- [qiling/arch/x86.py](qiling/arch/x86.py)
- [qiling/arch/x86_const.py](qiling/arch/x86_const.py)
- [qiling/arch/x86_utils.py](qiling/arch/x86_utils.py)

</details>



This page provides a comprehensive overview of the CPU architectures supported by the Qiling Framework. It details how Qiling abstracts different architectures, the specific architectures currently implemented, and how they are integrated into the framework. For information about the architecture abstraction layer specifically, see [Architecture Abstraction Layer](#3.1).

## Architecture Overview

Qiling Framework is designed to emulate a wide range of CPU architectures, allowing users to analyze binaries across different platforms. The architecture support is a fundamental component that enables Qiling's cross-platform emulation capabilities.

At its core, Qiling leverages Unicorn Engine for CPU emulation while providing a higher-level abstraction layer to make architecture-specific details accessible through a consistent interface.

Sources: [qiling/arch/arch.py:1-138](), [README.md:15-16]()

## Architecture Abstraction

Qiling implements a hierarchical architecture abstraction system through the `QlArch` base class. This design allows the framework to handle architecture-specific functionality while presenting a unified interface to the rest of the system.

```mermaid
classDiagram
    class QlArch {
        <<abstract>>
        +type: QL_ARCH
        +bits: int
        +uc: Unicorn
        +regs: QlRegisterManager
        +stack_push()
        +stack_pop()
        +stack_read()
        +stack_write()
        +save()
        +restore()
        +disassembler: Capstone
        +assembler: Keystone
        +endian: QL_ENDIAN
    }

    QlArch <|-- QlArchIntel
    QlArchIntel <|-- QlArchA8086
    QlArchIntel <|-- QlArchX86
    QlArchIntel <|-- QlArchX8664
    
    QlArch <|-- QlArchARM
    QlArch <|-- QlArchARM64
    QlArch <|-- QlArchMIPS
    QlArch <|-- QlArchRISCV
    QlArchRISCV <|-- QlArchRISCV64
    QlArch <|-- QlArchPPC
    QlArchARM <|-- QlArchCORTEX_M
```

The diagram above illustrates the inheritance hierarchy of architecture classes in Qiling, showing how specific architecture implementations inherit from the abstract `QlArch` class.

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/x86.py:22-149](), [qiling/arch/arm.py:22-136](), [qiling/arch/arm64.py:22-81](), [qiling/arch/mips.py:21-70](), [qiling/arch/riscv.py:23-80](), [qiling/arch/riscv64.py:22-49](), [qiling/arch/cortex_m.py:67-173](), [qiling/arch/ppc.py:21-63]()

## Current Architecture Support Matrix

Qiling currently supports the following architectures:

| Architecture | Bits | Endianness | File Formats | Operating Systems |
|--------------|------|------------|--------------|-------------------|
| 8086         | 16   | Little     | COM, MBR     | DOS, MBR          |
| x86          | 32   | Little     | PE, ELF, MachO | Windows, Linux, macOS, UEFI |
| x86_64       | 64   | Little     | PE, ELF, MachO | Windows, Linux, macOS, UEFI |
| ARM          | 32   | Both       | ELF          | Linux, Android    |
| ARM64        | 64   | Little     | ELF, MachO   | Linux, Android, macOS |
| MIPS         | 32   | Both       | ELF          | Linux             |
| RISC-V       | 32/64| Little     | ELF          | Linux             |
| PowerPC      | 32   | Big        | ELF          | Linux             |
| Cortex-M     | 32   | Little     | Raw binary   | MCU firmware      |

Sources: [README.md:15-18](), [ChangeLog:133-137](), [ChangeLog:239-246]()

## Architecture Implementation Details

The following diagram shows the key components and relationships in Qiling's architecture implementation:

```mermaid
graph TD
    subgraph "Architecture Framework"
        QlArch["QlArch (Abstract Base Class)"]
        QlRegs["QlRegisterManager"]
        UC["Unicorn Engine"]
        CS["Capstone Disassembler"]
        KS["Keystone Assembler"]
        
        QlArch --> QlRegs
        QlArch --> UC
        QlArch --> CS
        QlArch --> KS
    end
    
    subgraph "Specific Architectures"
        X86["QlArchX86/X8664"]
        ARM["QlArchARM"]
        ARM64["QlArchARM64"]
        MIPS["QlArchMIPS"]
        RISCV["QlArchRISCV/RISCV64"]
        PPC["QlArchPPC"]
        CORTEXM["QlArchCORTEX_M"]
        
        QlArch --> X86
        QlArch --> ARM
        QlArch --> ARM64
        QlArch --> MIPS
        QlArch --> RISCV
        QlArch --> PPC
        ARM --> CORTEXM
    end
    
    subgraph "Architecture Features"
        RegAccess["Register Access"]
        Stack["Stack Operations"]
        MemOps["Memory Operations"]
        Disasm["Disassembly"]
        Asm["Assembly"]
        
        QlRegs --> RegAccess
        QlArch --> Stack
        QlArch --> MemOps
        CS --> Disasm
        KS --> Asm
    end
```

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/register.py:11-110]()

### Common Architectural Interface

All architecture implementations in Qiling provide the following key capabilities:

1. **CPU Emulation**: Access to Unicorn Engine for the specific architecture
2. **Register Management**: Mapping and access to architecture-specific registers
3. **Stack Operations**: Architecture-aware stack manipulation
4. **Disassembly and Assembly**: Integration with Capstone and Keystone
5. **State Management**: Save and restore CPU state

Sources: [qiling/arch/arch.py:32-137]()

## Architecture-Specific Components

### Register Management

Each architecture in Qiling has its own register set defined in the corresponding `*_const.py` files. The `QlRegisterManager` class provides a unified interface to access these registers.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant QlArch as "QlArch Subclass"
    participant QlRegMgr as "QlRegisterManager"
    participant UC as "Unicorn Engine"
    
    User->>QlArch: ql.arch.regs.eax (read register)
    QlArch->>QlRegMgr: forwards to regs.eax
    QlRegMgr->>QlRegMgr: convert "eax" to UC_X86_REG_EAX
    QlRegMgr->>UC: uc.reg_read(UC_X86_REG_EAX)
    UC-->>QlRegMgr: return register value
    QlRegMgr-->>QlArch: return register value
    QlArch-->>User: return register value
    
    User->>QlArch: ql.arch.regs.eax = 0x123 (write register)
    QlArch->>QlRegMgr: forwards to regs.eax = 0x123
    QlRegMgr->>QlRegMgr: convert "eax" to UC_X86_REG_EAX
    QlRegMgr->>UC: uc.reg_write(UC_X86_REG_EAX, 0x123)
```

Sources: [qiling/arch/register.py:11-110](), [qiling/arch/x86_const.py:57-314]()

### Endianness Handling

Qiling supports both little-endian and big-endian architectures. The endianness is determined by the `endian` property of each architecture class:

- **Little-Endian**: x86, x86_64, ARM (configurable), ARM64, RISC-V, Cortex-M
- **Big-Endian**: ARM (configurable), MIPS (configurable), PowerPC

For architectures like ARM and MIPS that can operate in both endian modes, the endianness can be configured during initialization.

Sources: [qiling/arch/arm.py:68-71](), [qiling/arch/mips.py:68-70](), [qiling/arch/x86.py:42-43](), [qiling/arch/arm64.py:56-58](), [qiling/arch/riscv.py:52-54](), [qiling/arch/cortex_m.py:100-102](), [qiling/arch/ppc.py:57-59]()

## Architecture-Specific Features

### x86/x86_64

- **Model-Specific Registers (MSR)**: Support for x86 MSRs via `QlMsrManager`
- **Segment Registers**: Proper handling of segment registers (CS, DS, SS, ES, FS, GS)
- **Extended Register Sets**: Support for extended registers (XMM, YMM, ZMM)
- **CPU Models**: Support for various x86 CPU models

Sources: [qiling/arch/x86.py:22-149](), [qiling/arch/x86_utils.py:1-192]()

### ARM/ARM64

- **Thumb Mode**: Support for ARM Thumb instruction set
- **Dynamic Mode Switching**: Runtime switching between ARM and Thumb modes
- **Coprocessor Registers**: Access to ARM coprocessor registers
- **VFP Support**: Support for Vector Floating-Point operations
- **CPU Models**: Support for various ARM CPU models

Sources: [qiling/arch/arm.py:22-136](), [qiling/arch/arm64.py:22-81]()

### MIPS

- **Endianness Support**: Support for both little-endian and big-endian MIPS
- **Register Set**: Complete MIPS register set support

Sources: [qiling/arch/mips.py:21-70]()

### RISC-V

- **32-bit and 64-bit Support**: Both RV32 and RV64 architectures
- **Floating-Point Support**: Enable floating-point operations

Sources: [qiling/arch/riscv.py:23-80](), [qiling/arch/riscv64.py:22-49]()

### Cortex-M

- **Interrupt Handling**: Support for Cortex-M interrupt mechanism
- **Handler Mode**: Support for Thread and Handler modes
- **Exception Returns**: Proper handling of exception returns
- **MCU Features**: Specialized for microcontroller execution

Sources: [qiling/arch/cortex_m.py:25-173]()

### PowerPC

- **Register Set**: Complete PowerPC register set support
- **Floating-Point Support**: Enable floating-point operations
- **Big Endian**: PowerPC big endian support

Sources: [qiling/arch/ppc.py:21-63](), [qiling/arch/ppc_const.py:1-130]()

## Adding New Architecture Support

To add support for a new architecture in Qiling, developers need to:

1. Create a new architecture class that inherits from `QlArch`
2. Implement abstract methods like `uc`, `regs`, `disassembler`, `assembler`, and `endian`
3. Define a register map for the architecture
4. Implement any architecture-specific features

The modular design of Qiling's architecture system makes it relatively straightforward to add support for new architectures.

## Architecture Selection and Initialization

When initializing Qiling, the appropriate architecture is automatically selected based on the binary format. Users can override this selection when necessary.

```python
# Example of automatic architecture selection
ql = Qiling([r'binary.exe'], r'rootfs')

# Example of specifying CPU type
from qiling.const import QL_ARCH
ql = Qiling([r'binary.exe'], r'rootfs', archtype=QL_ARCH.X86)
```

Sources: [README.md:126-135]()

## Conclusion

Qiling's architecture support is both extensive and extensible, providing emulation capabilities for a wide range of CPU architectures through a consistent interface. This architecture abstraction is a key component that enables Qiling's cross-platform binary analysis capabilities.

---

