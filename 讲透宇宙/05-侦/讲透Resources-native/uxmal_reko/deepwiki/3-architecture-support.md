<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 3 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Cil/CilInstruction.cs](src/Arch/Cil/CilInstruction.cs)
- [src/Arch/Loongson/LoongArchRewriter.Alu.cs](src/Arch/Loongson/LoongArchRewriter.Alu.cs)
- [src/Arch/Loongson/LoongArchRewriter.Fpu.cs](src/Arch/Loongson/LoongArchRewriter.Fpu.cs)
- [src/Arch/Mips/MipsProcessorState.cs](src/Arch/Mips/MipsProcessorState.cs)
- [src/Arch/Mos6502/Disassembler.cs](src/Arch/Mos6502/Disassembler.cs)
- [src/Arch/Mos6502/FlagM.cs](src/Arch/Mos6502/FlagM.cs)
- [src/Arch/Mos6502/Instruction.cs](src/Arch/Mos6502/Instruction.cs)
- [src/Arch/Mos6502/Mos6502ProcessorState.cs](src/Arch/Mos6502/Mos6502ProcessorState.cs)
- [src/Arch/Mos6502/Rewriter.cs](src/Arch/Mos6502/Rewriter.cs)
- [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs](src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs)
- [src/Arch/PowerPC/PowerPcInstruction.cs](src/Arch/PowerPC/PowerPcInstruction.cs)
- [src/Arch/PowerPC/PowerPcState.cs](src/Arch/PowerPC/PowerPcState.cs)
- [src/Arch/Sparc/SparcInstruction.cs](src/Arch/Sparc/SparcInstruction.cs)
- [src/Arch/Sparc/SparcProcessorState.cs](src/Arch/Sparc/SparcProcessorState.cs)
- [src/Arch/X86/ProcessorMode.cs](src/Arch/X86/ProcessorMode.cs)
- [src/Arch/X86/Registers.cs](src/Arch/X86/Registers.cs)
- [src/Arch/X86/X86ProcessorArchitecture.cs](src/Arch/X86/X86ProcessorArchitecture.cs)
- [src/Arch/X86/X86State.cs](src/Arch/X86/X86State.cs)
- [src/Core/IProcessorArchitecture.cs](src/Core/IProcessorArchitecture.cs)
- [src/Core/Machine/BitfieldDecoder.cs](src/Core/Machine/BitfieldDecoder.cs)
- [src/Core/Machine/ConditionalDecoder.cs](src/Core/Machine/ConditionalDecoder.cs)
- [src/Core/Machine/Decoder.cs](src/Core/Machine/Decoder.cs)
- [src/Core/Machine/DisassemblerBase.cs](src/Core/Machine/DisassemblerBase.cs)
- [src/Core/Machine/MachineInstruction.cs](src/Core/Machine/MachineInstruction.cs)
- [src/Core/Machine/MachineOperand.cs](src/Core/Machine/MachineOperand.cs)
- [src/Core/Machine/MaskDecoder.cs](src/Core/Machine/MaskDecoder.cs)
- [src/Core/Machine/Mutator.cs](src/Core/Machine/Mutator.cs)
- [src/Core/Machine/NyiDecoder.cs](src/Core/Machine/NyiDecoder.cs)
- [src/Core/Rtl/RtlAssignment.cs](src/Core/Rtl/RtlAssignment.cs)
- [src/Core/Rtl/RtlBranch.cs](src/Core/Rtl/RtlBranch.cs)
- [src/Core/Rtl/RtlCall.cs](src/Core/Rtl/RtlCall.cs)
- [src/Core/Rtl/RtlEmitter.cs](src/Core/Rtl/RtlEmitter.cs)
- [src/Core/Rtl/RtlGoto.cs](src/Core/Rtl/RtlGoto.cs)
- [src/Core/Rtl/RtlIf.cs](src/Core/Rtl/RtlIf.cs)
- [src/Core/Rtl/RtlInstruction.cs](src/Core/Rtl/RtlInstruction.cs)
- [src/Core/Rtl/RtlInstructionMatcher.cs](src/Core/Rtl/RtlInstructionMatcher.cs)
- [src/Core/Rtl/RtlInstructionVisitor.cs](src/Core/Rtl/RtlInstructionVisitor.cs)
- [src/Core/Rtl/RtlInvalid.cs](src/Core/Rtl/RtlInvalid.cs)
- [src/Core/Rtl/RtlLocation.cs](src/Core/Rtl/RtlLocation.cs)
- [src/Core/Rtl/RtlMicroGoto.cs](src/Core/Rtl/RtlMicroGoto.cs)
- [src/Core/Rtl/RtlNop.cs](src/Core/Rtl/RtlNop.cs)
- [src/Core/Rtl/RtlReturn.cs](src/Core/Rtl/RtlReturn.cs)
- [src/Core/Rtl/RtlSideEffect.cs](src/Core/Rtl/RtlSideEffect.cs)
- [src/Core/Rtl/RtlSwitch.cs](src/Core/Rtl/RtlSwitch.cs)
- [src/Decompiler/Scanning/BlockConstantPropagator.cs](src/Decompiler/Scanning/BlockConstantPropagator.cs)
- [src/Environments/C64/C64Basic.cs](src/Environments/C64/C64Basic.cs)
- [src/Environments/C64/C64BasicInstruction.cs](src/Environments/C64/C64BasicInstruction.cs)
- [src/Environments/C64/C64BasicReader.cs](src/Environments/C64/C64BasicReader.cs)
- [src/Environments/C64/C64BasicRewriter.cs](src/Environments/C64/C64BasicRewriter.cs)
- [src/Environments/C64/DirectoryEntry.cs](src/Environments/C64/DirectoryEntry.cs)
- [src/ImageLoaders/MachO/Arch/ArchSpecific.cs](src/ImageLoaders/MachO/Arch/ArchSpecific.cs)
- [src/ImageLoaders/MachO/Arch/ArmSpecific.cs](src/ImageLoaders/MachO/Arch/ArmSpecific.cs)
- [src/ImageLoaders/MachO/Arch/M68kSpecific.cs](src/ImageLoaders/MachO/Arch/M68kSpecific.cs)
- [src/ImageLoaders/MachO/Arch/MipsSpecific.cs](src/ImageLoaders/MachO/Arch/MipsSpecific.cs)
- [src/ImageLoaders/MachO/Arch/PowerPCSpecific.cs](src/ImageLoaders/MachO/Arch/PowerPCSpecific.cs)
- [src/ImageLoaders/MachO/Arch/X86Specific.cs](src/ImageLoaders/MachO/Arch/X86Specific.cs)
- [src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs](src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs)
- [src/UnitTests/Arch/Mos6502/RewriterTests.cs](src/UnitTests/Arch/Mos6502/RewriterTests.cs)
- [src/UnitTests/Core/ProcedureStateTests.cs](src/UnitTests/Core/ProcedureStateTests.cs)
- [src/UnitTests/Environments/C64/C64BasicRewriterTests.cs](src/UnitTests/Environments/C64/C64BasicRewriterTests.cs)
- [src/UnitTests/Mocks/FakeArchitecture.cs](src/UnitTests/Mocks/FakeArchitecture.cs)
- [src/UnitTests/Mocks/FakeInstruction.cs](src/UnitTests/Mocks/FakeInstruction.cs)

</details>



This page provides an overview of how Reko supports multiple CPU architectures through a common interface. It describes the architecture abstraction model and explains how processor-specific details are encapsulated to enable the decompiler to work with binaries from different hardware platforms.

## Architecture Interface

At the heart of Reko's architecture support is the `IProcessorArchitecture` interface [src/Core/IProcessorArchitecture.cs:43-195](). This interface defines the contract that all processor architecture implementations must satisfy, providing a uniform way for the decompiler to interact with architecture-specific code.

### Code Entity Space: Architecture Abstraction
The following diagram maps the high-level architecture concepts to the specific C# interfaces and base classes used in the codebase.

```mermaid
classDiagram
    class IProcessorArchitecture {
        <<interface>>
        +CreateDisassembler(imageReader)
        +CreateRewriter(rdr, state, binder, host)
        +CreateProcessorState()
        +CreatePointerScanner(map, rdr, known, flags)
        +WordWidth: PrimitiveType
        +Endianness: EndianServices
        +StackRegister: RegisterStorage
    }
    
    class ProcessorArchitecture {
        <<abstract>>
        +CarryFlag: FlagGroupStorage
        +DefaultBase: int
        +Description: string
        +InstructionBitSize: int
        +PointerType: PrimitiveType
    }
    
    class IntelArchitecture {
        +mode: ProcessorMode
        +Registers: RegisterBank
        +CreateDisassembler()
        +CreateRewriter()
    }
    
    class FakeArchitecture {
        +rewriters: RtlTraceBuilder
        +CreateRewriter()
        +Test_AddTrace(trace)
    }
    
    IProcessorArchitecture <|.. ProcessorArchitecture
    ProcessorArchitecture <|-- IntelArchitecture
    ProcessorArchitecture <|-- FakeArchitecture
```
Sources: [src/Core/IProcessorArchitecture.cs:43-195](), [src/Arch/X86/X86ProcessorArchitecture.cs:66-88](), [src/UnitTests/Mocks/FakeArchitecture.cs:45-85]()

The `IProcessorArchitecture` interface exposes properties and methods that provide:
- **Processor characteristics**: Native word width (`WordWidth`), endianness (`Endianness`), and instruction alignment (`InstructionBitSize`) [src/Core/IProcessorArchitecture.cs:66-141]().
- **Instruction Stream**: Methods to create disassemblers and rewriters [src/Core/IProcessorArchitecture.cs:155-175]().
- **State Management**: Creation of `ProcessorState` objects to track register and flag values [src/Core/IProcessorArchitecture.cs:162-162]().

## Disassembler and Rewriter Pattern

Reko uses a two-stage process to convert raw bytes into a machine-independent intermediate representation (IR).

### 1. Disassembler
The disassembler converts machine code bytes into architecture-specific `MachineInstruction` objects [src/Core/Machine/MachineInstruction.cs:1-20](). Architectures typically implement `DisassemblerBase<TInstr, TMnemonic>` [src/Core/Machine/DisassemblerBase.cs:39-42]() and use `Decoder` classes to handle opcode bit-masking [src/Core/Machine/Decoder.cs:35-38]().
- For details, see [x86 Architecture](#3.1) and [ARM Architecture](#3.2).

### 2. Rewriter
The rewriter translates `MachineInstruction` objects into `RtlInstruction` clusters [src/Core/Rtl/RtlInstruction.cs:32-37](). This translation is performed via the `CreateRewriter` method [src/Core/IProcessorArchitecture.cs:170-174](). The rewriter uses an `RtlEmitter` to generate machine-independent operations like `Assign`, `Branch`, and `Call` [src/Core/Rtl/RtlEmitter.cs:31-165]().

### Code Entity Space: Translation Pipeline
This diagram illustrates how data flows from raw memory through the architecture-specific decoders into the common RTL IR.

```mermaid
flowchart LR
    subgraph "Native Layer"
        Rdr["EndianImageReader"]
        Dasm["DisassemblerBase"]
        Dec["Decoder.Decode()"]
        MInstr["MachineInstruction"]
    end

    subgraph "Intermediate Layer (RTL)"
        Rewriter["IRewriter / X86Rewriter"]
        Emit["RtlEmitter"]
        Cluster["RtlInstructionCluster"]
    end

    Rdr --> Dasm
    Dasm --> Dec
    Dec --> MInstr
    MInstr --> Rewriter
    Rewriter --> Emit
    Emit --> Cluster
```
Sources: [src/Core/IProcessorArchitecture.cs:155-175](), [src/Core/Machine/Decoder.cs:40-45](), [src/Core/Rtl/RtlEmitter.cs:48-61](), [src/Arch/X86/X86ProcessorArchitecture.cs:168-171]()

## Register and Flag Representation

Registers are abstracted as `RegisterStorage` objects, which define a name, a hardware index, and a `DataType` [src/Arch/X86/Registers.cs:32-150](). Flags are handled through `FlagGroupStorage`, allowing the decompiler to reason about condition codes (e.g., Carry, Zero, Sign) independently of the specific CPU status register layout [src/Core/IProcessorArchitecture.cs:50-50]().

- **Stack Pointer**: Accessed via `StackRegister` [src/Core/IProcessorArchitecture.cs:136-136]().
- **Floating Point**: Handled via `FpuStackRegister` where applicable [src/Core/IProcessorArchitecture.cs:71-71]().

Sources: [src/Core/IProcessorArchitecture.cs:43-141](), [src/Arch/X86/Registers.cs:32-150](), [src/UnitTests/Mocks/FakeArchitecture.cs:73-85]()

## Specific Architecture Support

Reko supports a wide variety of architectures, each implemented as a plugin or a built-in module.

- **[x86 Architecture](#3.1)**: Supports 16-bit (Real/Segmented), 32-bit (Flat), and 64-bit modes. It utilizes a `ProcessorMode` abstraction to handle the vast differences between these execution environments [src/Arch/X86/ProcessorMode.cs:39-45]().
- **[ARM Architecture](#3.2)**: Supports AArch32 (ARM/Thumb) and AArch64.
- **[Other Architectures](#3.3)**: Includes support for PowerPC, MIPS, RISC-V, 6502, and more. These follow the same `IProcessorArchitecture` patterns, often using `MaskDecoder` or `BitfieldDecoder` for efficient instruction matching [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs:81-115]().

Sources: [src/Arch/X86/X86ProcessorArchitecture.cs:66-88](), [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs:36-44](), [src/UnitTests/Mocks/FakeArchitecture.cs:45-60]()

---

