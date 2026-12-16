<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Elf/__init__.py](Elf/__init__.py)
- [Elf/elf_lookup.py](Elf/elf_lookup.py)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/__init__.py](envi/__init__.py)
- [envi/archs/arm/__init__.py](envi/archs/arm/__init__.py)
- [envi/archs/arm/const.py](envi/archs/arm/const.py)
- [envi/archs/arm/disasm.py](envi/archs/arm/disasm.py)
- [envi/archs/arm/emu.py](envi/archs/arm/emu.py)
- [envi/archs/arm/regs.py](envi/archs/arm/regs.py)
- [envi/archs/thumb16/disasm.py](envi/archs/thumb16/disasm.py)
- [envi/bits.py](envi/bits.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/exc.py](envi/exc.py)
- [envi/expression.py](envi/expression.py)
- [envi/memory.py](envi/memory.py)
- [envi/tests/test_arch_arm.py](envi/tests/test_arch_arm.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/arm/emulation.py](vivisect/analysis/arm/emulation.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/monitor.py](vivisect/impemu/monitor.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)
- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/elf.py](vivisect/parsers/elf.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/symboliks/common.py](vivisect/symboliks/common.py)
- [vivisect/symboliks/effects.py](vivisect/symboliks/effects.py)
- [vivisect/symboliks/expression.py](vivisect/symboliks/expression.py)
- [vivisect/symboliks/reducers.py](vivisect/symboliks/reducers.py)
- [vivisect/symboliks/tests/test_constraints.py](vivisect/symboliks/tests/test_constraints.py)
- [vivisect/symboliks/tests/test_reduce.py](vivisect/symboliks/tests/test_reduce.py)
- [vivisect/tests/stabilitydata/redxor.stability.json](vivisect/tests/stabilitydata/redxor.stability.json)
- [vivisect/tests/stabilitydata/sudo.stability.json](vivisect/tests/stabilitydata/sudo.stability.json)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/defs/constants/elf.py](vstruct/defs/constants/elf.py)
- [vstruct/defs/elf.py](vstruct/defs/elf.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Vivisect framework and its constituent libraries (`envi`, `vtrace`, `vdb`, `vstruct`, `cobra`, and `visgraph`).

## Core Framework Concepts

### Workspace (VivWorkspace)
The central object in Vivisect that manages a binary analysis session. It acts as the coordinator for memory, symbols, cross-references, locations, and analysis modules. It inherits from `envi.memory.MemoryObject` and `vivisect.base.VivWorkspaceCore`.
*   **Implementation**: `VivWorkspace` class in `vivisect/__init__.py`.
*   **Data Flow**: Events are fired through the workspace, which distributes them to registered listeners (like the GUI or analysis modules).
*   **Sources**: [vivisect/__init__.py:61-190](), [vivisect/base.py:158-202]()

### Location (LOC)
A defined region of memory within a workspace that has a specific type (e.g., code, data, string, structure).
*   **Key Types**:
    *   `LOC_OP`: An opcode (instruction).
    *   `LOC_STRUCT`: A `vstruct` instance.
    *   `LOC_IMPORT`: An imported function pointer.
    *   `LOC_STRING`: An ASCII string.
*   **Sources**: [vivisect/__init__.py:50-50](), [vivisect/base.py:210-220]()

### Xref (Cross-Reference)
A relationship between two addresses in the workspace.
*   **Types**:
    *   `REF_CODE`: A code-to-code reference (e.g., a branch or call).
    *   `REF_DATA`: A code-to-data reference (e.g., loading a global variable).
    *   `REF_PTR`: A data-to-data reference (e.g., a pointer in a structure).
*   **Sources**: [vivisect/__init__.py:116-118]()

### VA (Virtual Address)
The address of a byte in the memory space of the analyzed binary or the debugged process.

## Architecture Abstraction (envi)

### Architecture Module
A class providing architecture-specific logic for disassembly, emulation, and register management.
*   **Implementation**: Inherits from `envi.ArchitectureModule`.
*   **Example**: `ArmModule` in `envi/archs/arm/__init__.py`.
*   **Sources**: [envi/__init__.py:2-4](), [envi/archs/arm/emu.py:14-14]()

### Emulator
An object that simulates instruction execution for a specific architecture.
*   **Implementation**: `envi.Emulator` base class. Architecture-specific implementations (e.g., `ArmEmulator`) manage register states and flag logic.
*   **Sources**: [envi/archs/arm/emu.py:190-211](), [envi/memory.py:64-71]()

### Register Context
Manages the register state for an emulator or a debugger trace.
*   **Implementation**: `envi.RegisterContext`.
*   **Sources**: [envi/archs/arm/emu.py:190-190]()

## Diagram: Natural Language to Code Entity Mapping (Analysis)

The following diagram maps high-level binary analysis concepts to the specific classes and files that implement them in Vivisect.

"Analysis Mapping"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Disassembly"]
        B["Emulation"]
        C["Function Discovery"]
        D["Memory Management"]
    end

    subgraph "Code Entity Space"
        A1["envi.archs.arm.disasm.ArmDisasm"]
        B1["envi.archs.arm.emu.ArmEmulator"]
        C1["vivisect.base.VivCodeFlowContext"]
        D1["envi.memory.IMemory"]
        D2["envi.memory.MemoryObject"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    D1 --> D2
```
*   **Sources**: [envi/archs/arm/disasm.py:2054-2054](), [envi/archs/arm/emu.py:190-190](), [vivisect/base.py:12-12](), [envi/memory.py:54-54]()

## Debugging and Tracing (vtrace)

### Trace
The primary object for controlling a process being debugged. It provides methods like `stepi`, `run`, `readMemory`, and `writeMemory`.
*   **Implementation**: `vtrace.TracerBase`.
*   **Sources**: [vtrace/platforms/base.py:1-20]() (implied by module role)

### Breakpoint
A mechanism to interrupt execution at a specific address.
*   **Implementation**: `vtrace.breakpoints.Breakpoint`.
*   **Specialized Types**: `FastBreak` (non-notifying), `HookBreakpoint` (executes code).
*   **Sources**: [vtrace/breakpoints.py:1-10]() (implied by module role)

## Binary Structures (vstruct)

### VStruct
A class used to define and parse binary data structures. It allows fields to be accessed as Python attributes.
*   **Implementation**: `vstruct.VStruct`.
*   **Primitives**: `v_uint8`, `v_uint32`, `v_ptr`, etc.
*   **Sources**: [vstruct/primitives.py:1-20]() (implied by module role), [vivisect/base.py:185-186]()

## Remote Interaction (cobra)

### CobraProxy / CobraDaemon
Components of the RMI (Remote Method Invocation) framework used for collaborative analysis and remote debugging.
*   **CobraDaemon**: Shares objects over a socket.
*   **CobraProxy**: A local client-side object that forwards method calls to a remote `CobraDaemon`.
*   **Sources**: [cobra/__init__.py:1-10]() (implied by module role), [vivisect/remote/server.py:1-10]() (implied by module role)

## Diagram: System Architecture Data Flow

This diagram illustrates the relationship between the parser, the workspace, and the architecture-specific modules during file loading.

"Data Flow Architecture"
```mermaid
graph LR
    [FileOnDisk] --> P["vivisect.parsers.elf.parseFile"]
    P --> L["loadElfIntoWorkspace"]
    L --> VW["vivisect.VivWorkspace"]
    VW --> ARCH["envi.archs.arm.ArmModule"]
    VW --> MEM["envi.memory.MemoryObject"]
    VW --> CF["vivisect.base.VivCodeFlowContext"]
    
    subgraph "Workspace Core"
        VW
        MEM
        CF
    end
```
*   **Sources**: [vivisect/parsers/elf.py:30-33](), [vivisect/__init__.py:61-100](), [vivisect/base.py:130-130]()

## Common Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VA** | Virtual Address | Memory addressing |
| **RVA** | Relative Virtual Address | PE/ELF loading offsets |
| **VW** | VivWorkspace | The main workspace object |
| **EMU** | Emulator | Instruction simulation |
| **FVA** | Function Virtual Address | The entry point of a function |
| **CB** | Code Block | A basic block in a CFG |
| **CFG** | Control Flow Graph | Visualization of code paths |

*   **Sources**: [vivisect/__init__.py:124-134](), [vivisect/base.py:158-185](), [vivisect/parsers/pe.py:127-128]()