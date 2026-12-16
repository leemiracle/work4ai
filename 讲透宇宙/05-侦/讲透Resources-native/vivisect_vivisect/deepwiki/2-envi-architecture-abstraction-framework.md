<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 2 envi: Architecture Abstraction Framework · fetched 2026-11-16 -->

# envi: Architecture Abstraction Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/__init__.py](envi/__init__.py)
- [envi/bits.py](envi/bits.py)
- [envi/cli.py](envi/cli.py)
- [envi/memcanvas/__init__.py](envi/memcanvas/__init__.py)
- [envi/memcanvas/renderers/__init__.py](envi/memcanvas/renderers/__init__.py)
- [envi/memory.py](envi/memory.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [vivisect/cli.py](vivisect/cli.py)
- [vivisect/const.py](vivisect/const.py)
- [vivisect/exc.py](vivisect/exc.py)

</details>



The `envi` framework is a multi-architecture abstraction layer designed to provide a unified interface for binary analysis, disassembly, and emulation. It allows higher-level tools like Vivisect and VDB to interact with different instruction set architectures (ISAs) using a common API.

By abstracting the complexities of specific CPUs, `envi` enables developers to write architecture-agnostic analysis scripts and tools.

### Architecture Support Matrix

`envi` defines architecture modules through a registration system that maps architecture constants to specific implementation classes. [envi/__init__.py:48-241]()

| Architecture | Constant | Module Class | Features |
| --- | --- | --- | --- |
| **i386** | `ARCH_I386` | `i386Module` | Disasm, Emu, Symboliks |
| **AMD64** | `ARCH_AMD64` | `Amd64Module` | Disasm, Emu, Symboliks |
| **ARMv7** | `ARCH_ARMV7` | `ArmModule` | Disasm, Emu |
| **Thumb** | `ARCH_THUMB` | `ThumbModule` | Disasm, Emu |
| **AArch64** | `ARCH_A64` | `A64Module` | Disasm, Emu |
| **MSP430** | `ARCH_MSP430` | `Msp430Module` | Disasm, Emu |
| **H8** | `ARCH_H8` | `H8Module` | Disasm, Emu |

Sources: [envi/__init__.py:21-45](), [envi/__init__.py:48-141]()

---

### The Core Triad: Memory, Registers, and Emulator

The framework is built around three primary abstractions that simulate the state and behavior of a computing system.

#### 1. IMemory: The Memory Interface
`IMemory` defines the standard API for memory interactions, including reading/writing bytes, handling endianness, and managing memory maps. [envi/memory.py:54-62]()

*   **Key Methods**: `readMemory`, `writeMemory`, `protectMemory`, and `addMemoryMap`. [envi/memory.py:114-167]()
*   **Implementations**: Includes `MemoryObject` for local analysis and `MemoryCache` for optimizing remote or slow memory backends. [envi/tests/test_memory.py:11-14]()

#### 2. RegisterContext: The CPU State
Every architecture implements a `RegisterContext` to track the values of general-purpose, floating-point, and control registers. It provides a unified way to access registers by name or index.

#### 3. Emulator: The Execution Engine
The `Emulator` class combines `IMemory` and `RegisterContext` with an instruction-specific execution logic. It follows a standard lifecycle:
1.  **Parse**: `parseOpcode` transforms raw bytes into an `Opcode` object.
2.  **Execute**: `executeOpcode` updates the emulator state based on the instruction's semantics.

For details on these foundational interfaces, see [Core Abstractions: Memory, Registers, and Emulator](#2.1).

**Architecture Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Virtual Address Space"]
        B["CPU State"]
        C["Instruction Execution"]
    end

    subgraph "Code Entity Space"
        A --- IM["IMemory interface"]
        B --- RC["RegisterContext class"]
        C --- EM["Emulator class"]
        
        IM --> MO["MemoryObject [envi/memory.py]"]
        RC --> ArchRC["Arch-specific Regs (e.g., i386RegisterContext)"]
        EM --> ArchEmu["Arch-specific Emu (e.g., ArmEmulator)"]
    end
```
Sources: [envi/memory.py:54-130](), [envi/__init__.py:1-4]()

---

### Architecture Implementations

`envi` provides specialized modules for various ISAs, each implementing its own disassembler and emulator logic.

*   **x86 / x86-64**: High-performance implementation of the Intel/AMD instruction sets, including complex prefix handling and symbolic translation. For details, see [x86 / x86-64 Architecture Support](#2.2).
*   **ARM / AArch64**: Comprehensive support for ARMv7 (A32), Thumb/Thumb2 (T32), and 64-bit ARMv8 (A64). For details, see [ARM / Thumb / AArch64 Architecture Support](#2.3).
*   **Embedded Architectures**: Support for specialized microcontrollers like the Renesas H8, TI MSP430, and Zilog Z80. For details, see [H8, MSP430, and Z80 Architecture Support](#2.4).

---

### Utilities and User Interfaces

Beyond the core architecture modules, `envi` provides several subsystems for interacting with and visualizing data.

#### CLI and Expressions
The `EnviCli` class provides a base for building interactive command-line tools like `vdb`. It integrates with an expression evaluator that can resolve complex memory addresses (e.g., `poi(esp+4)`). [envi/cli.py:134-167]()

#### Memory Canvas
The `MemoryCanvas` system handles the rendering of memory and instructions into different formats (Text, HTML, or Qt widgets). It uses `MemoryRenderer` objects to format specific data types like bytes, strings, or opcodes. [envi/memcanvas/__init__.py:50-64]()

**CLI Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Cmd["Command Execution"]
        Out["Formatted Output"]
    end

    subgraph "Code Entity Space"
        User --> Cli["EnviCli.onecmd() [envi/cli.py]"]
        Cli --> Expr["envi.expression.parseExpression()"]
        Cli --> Exec["do_&lt;command&gt; methods"]
        Exec --> Canv["MemoryCanvas.addText() [envi/memcanvas/__init__.py]"]
        Canv --> Out
    end
```
Sources: [envi/cli.py:134-237](), [envi/memcanvas/__init__.py:50-160]()

For details on these utilities, see [CLI, Memory Canvas, and Expression Evaluator](#2.5).

---

