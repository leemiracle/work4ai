<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 3 CPU Architectures · fetched 2026-11-16 -->

# CPU Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arm/debug.rb](metasm/cpu/arm/debug.rb)
- [metasm/cpu/arm/opcodes.rb](metasm/cpu/arm/opcodes.rb)
- [metasm/cpu/bpf.rb](metasm/cpu/bpf.rb)
- [metasm/cpu/bpf/opcodes.rb](metasm/cpu/bpf/opcodes.rb)
- [metasm/cpu/ia32/decode.rb](metasm/cpu/ia32/decode.rb)
- [metasm/cpu/ia32/encode.rb](metasm/cpu/ia32/encode.rb)
- [metasm/cpu/ia32/opcodes.rb](metasm/cpu/ia32/opcodes.rb)
- [metasm/cpu/x86_64/decode.rb](metasm/cpu/x86_64/decode.rb)
- [metasm/cpu/x86_64/encode.rb](metasm/cpu/x86_64/encode.rb)
- [metasm/cpu/x86_64/opcodes.rb](metasm/cpu/x86_64/opcodes.rb)

</details>



This page provides a high-level overview of how CPU backends are structured within Metasm and surveys the hardware and virtual architectures supported by the framework. In Metasm, a CPU backend encapsulates everything required to translate between human-readable assembly instructions and raw machine code bytes, alongside support for disassembly, emulation, debugging, and C compilation/decompilation.

For detailed information on specific architecture families, refer to the following child pages:
- [x86 / IA32 and x86_64](#3.1)
- [ARM, ARM64, MIPS, PPC and other RISC backends](#3.2)
- [Bytecode and VM Targets](#3.3)
- [Microcontroller and Retro CPUs](#3.4)

---

## CPU Backend Structure and Pipeline

Metasm CPU backends follow a modular directory structure under `metasm/cpu/`. Each architecture implements a shared set of capabilities through standardized classes and methods. A typical CPU backend consists of several discrete components handling instruction definition, decoding, encoding, parsing, rendering, debugging, and decompilation.

The core pipeline components and their respective responsibilities are organized as follows:

| Component File | Primary Role & Responsibilities | Key Classes & Methods |
| :--- | :--- | :--- |
| `main.rb` | Defines the CPU class, register sets, default word size, endianness, and architecture-specific constants. | `Metasm::Ia32`, `Metasm::X86_64`, `Metasm::ARM` |
| `opcodes.rb` | Registers the instruction set via definition DSL helpers, opcode masks, and properties. | `addop`, `Metasm::Opcode`, `init_cpu_constants` [metasm/cpu/ia32/opcodes.rb:11-33]() |
| `decode.rb` | Consumes `EncodedData` streams, resolves prefixes, decodes ModRM/SIB bytes, and produces `DecodedInstruction` objects. | `decode_findopcode`, `decode_instr_op`, `Metasm::Ia32::ModRM.decode` [metasm/cpu/ia32/decode.rb:13-70]() |
| `encode.rb` | Serializes assembly instructions and operands back into raw machine code bytes, managing prefixes and relocations. | `encode_instr_op`, `Metasm::X86_64::ModRM#encode` [metasm/cpu/x86_64/encode.rb:18-105]() |
| `parse.rb` / `render.rb` | Translates textual assembly syntax into internal instruction structures and formats instructions back into strings. | Parsing rules, formatting routines |
| `debug.rb` | Provides live debugging hooks, register lists, flag mapping, and single-step criteria. | `dbg_register_list`, `dbg_need_stepover` [metasm/cpu/arm/debug.rb:11-37]() |

### Diagram: CPU Backend Execution Pipeline

The following diagram illustrates how raw binary streams and textual assembly flow through the core CPU backend components during disassembly, assembly, and execution tracking:

```mermaid
graph TD
    subgraph "Natural Language Space"
        AsmText["Assembly Text"] --> Parser["cpu/parse.rb"]
        DisasmOutput["Rendered Instruction"] <-- Renderer["cpu/render.rb"]
    end

    subgraph "Code Entity Space"
        Parser --> OpcodeList["Metasm::Opcode (opcodes.rb)"]
        OpcodeList --> Encoder["encode.rb / encode_instr_op"]
        
        RawBytes["EncodedData Byte Stream"] --> Decoder["decode.rb / decode_findopcode"]
        Decoder --> ModRM["ModRM.decode (ia32/x86_64)"]
        ModRM --> DecIns["DecodedInstruction"]
        DecIns --> Renderer
        
        DecIns --> Debugger["debug.rb / dbg_register_list"]
    end

    Encoder --> BinOutput["Binary Machine Code"]
    RawBytes --> Decoder
```

Sources: [metasm/cpu/ia32/decode.rb:13-180](), [metasm/cpu/ia32/opcodes.rb:11-33](), [metasm/cpu/x86_64/encode.rb:18-110](), [metasm/cpu/arm/debug.rb:11-37]()

---

## Architecture Backend Mapping

Metasm bridges high-level architecture concepts to specific Ruby classes across hardware platforms and virtual machine targets. 

### Diagram: Architecture to Code Entity Mapping

```mermaid
graph TD
    subgraph "Architecture Concepts"
        IA32["IA32 / x86"] --> X86Class["Metasm::Ia32"]
        X64["x86_64"] --> X64Class["Metasm::X86_64"]
        ARM["ARM / ARM64"] --> ARMClass["Metasm::ARM"]
        VM["Bytecode / BPF"] --> BPFClass["Metasm::BPF"]
        Retro["Retro CPUs (Z80, MCS51)"] --> RetroClass["Metasm::MCS51"]
    end

    subgraph "Code Entity Space"
        X86Class --> Ia32Files["metasm/cpu/ia32/"]
        X64Class --> X64Files["metasm/cpu/x86_64/"]
        ARMClass --> ArmFiles["metasm/cpu/arm/"]
        BPFClass --> BpfFiles["metasm/cpu/bpf/opcodes.rb"]
        RetroClass --> RetroFiles["metasm/cpu/mcs51/"]
    end
```

Sources: [metasm/cpu/ia32/opcodes.rb:7-10](), [metasm/cpu/x86_64/opcodes.rb:7-11](), [metasm/cpu/arm/opcodes.rb:7-10](), [metasm/cpu/bpf/opcodes.rb:6-10]()

---

## Supported Architectures Overview

Metasm supports a wide variety of hardware architectures and virtual execution targets, ranging from mainstream desktop processors to specialized microcontrollers and JIT/bytecode interpreters.

### 3.1 x86 / IA32 and x86_64
The x86 and x86_64 backends are the most feature-complete in Metasm, supporting complex opcode decoding, ModRM and SIB byte parsing, REX/VEX prefix handling, full assembly parsing and rendering, as well as dedicated C compilation and decompilation backends.
* For details, see [x86 / IA32 and x86_64](#3.1).

### 3.2 ARM, ARM64, MIPS, PPC and other RISC backends
Supports major RISC architectures including ARM (v6/v7), ARM64 (AArch64), MIPS, PowerPC (PPC), SuperH (SH4), OpenRISC, ST20, and ARC. These backends provide instruction definitions, fixed-width decoders, and architecture-specific debugging support.
* For details, see [ARM, ARM64, MIPS, PPC and other RISC backends](#3.2).

### 3.3 Bytecode and VM Targets
Non-hardware execution targets designed for analysis, compilation, or emulation. This category includes WebAssembly (WASM), Dalvik (Android DEX), Python bytecode (`PYC`), BPF/eBPF packet filters, and DWARF expression virtual machines.
* For details, see [Bytecode and VM Targets](#3.3).

### 3.4 Microcontroller and Retro CPUs
Supports resource-constrained and vintage hardware architectures such as Intel MCS51 (8051), MSP430, Zilog Z80, Calendar/Compute CY16, and Microchip PIC16C, complete with test coverage in the test suite.
* For details, see [Microcontroller and Retro CPUs](#3.4).

Sources: [metasm/cpu/ia32/decode.rb:1-20](), [metasm/cpu/x86_64/opcodes.rb:1-15](), [metasm/cpu/arm/opcodes.rb:1-20](), [metasm/cpu/bpf/opcodes.rb:1-15]()

---

