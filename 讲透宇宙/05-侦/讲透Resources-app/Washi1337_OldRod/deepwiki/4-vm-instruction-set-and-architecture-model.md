<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 4 VM Instruction Set and Architecture Model · fetched 2026-11-16 -->

# VM Instruction Set and Architecture Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/ILCode.cs](src/OldRod.Core/Architecture/ILCode.cs)
- [src/OldRod.Core/Architecture/ILOpCodes.cs](src/OldRod.Core/Architecture/ILOpCodes.cs)
- [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs)
- [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs)

</details>



## Purpose and Scope

This page provides a high-level overview of OldRod's internal architectural model for KoiVM. Because KoiVM bytecode is stack-based, obfuscated, and uses dynamic constants, OldRod abstracts the raw stream into a robust Intermediate Language (`ILCode`), defines metadata and constant mapping structures, and implements instruction emulation to infer program state.

As a parent page, this section introduces the core components of the instruction set and architecture model. For deep technical details, implementation specifics, and edge cases, please refer to the child pages:
- [ILCode, ILOpCode and Pseudo-Opcodes](#4.1)
- [Koi Stream and VM Constants](#4.2)
- [Instruction Emulation](#4.3)

---

## Architecture Overview

OldRod decouples raw KoiVM bytecode interpretation from high-level analysis by mapping raw opcode bytes to structured `ILCode` members and defining helper classes for instruction metadata, flag operations, and stack emulation.

```mermaid
graph TD
    subcode["Code Entity Space"]
    subgraph Architecture ["Architecture & Instruction Model"]
        ILCodeEnum["ILCode.cs\n(ILCode Enum)"]
        ILOpCodesClass["ILOpCodes.cs\n(ILOpCode Definitions)"]
        FlagSimplifier["FlagOperationSimplifier.cs\n(VMConstants & VMFlags)"]
    end

    ILCodeEnum -->| "Defines Opcodes & Pseudo-Opcodes" | ILOpCodesClass
    ILOpCodesClass -->| "Used by Pipeline & Transforms" | FlagSimplifier

    style Architecture fill:none
```
*Figure 4.1: High-level relationship between architecture definitions and instruction models [src/OldRod.Core/Architecture/ILCode.cs:19-149]().*

---

## 4.1. ILCode, ILOpCode and Pseudo-Opcodes

OldRod defines its own intermediate instruction set via the `ILCode` enumeration [src/OldRod.Core/Architecture/ILCode.cs:19-149]() and `ILOpCodes` definitions [src/OldRod.Core/Architecture/ILOpCodes.cs:21-126](). These structures model stack operations, local/register manipulation, arithmetic, control flow, and a set of `__pseudo` opcodes introduced during AST simplification (such as `__NOT_DWORD`, `__NEG_DWORD`, and relational comparisons).

```mermaid
graph TD
    subgraph InstructionModel ["Instruction & Simplification Model"]
        ILCodeFile["ILCode.cs\n(ILCode Enum)"]
        LogicSimplifierFile["LogicSimplifier.cs\n(Pseudo-Opcode Patterns)"]
        FlagSimplifierFile["FlagOperationSimplifier.cs\n(Flag Optimization)"]
    end

    ILCodeFile -->| "Declares __NOT, __NEG, __AND" | LogicSimplifierFile
    ILCodeFile -->| "Declares CMP and FL logic" | FlagSimplifierFile

    style InstructionModel fill:none
```
*Figure 4.2: Instruction model and pseudo-opcode usage in transformation passes [src/OldRod.Core/Architecture/ILCode.cs:111-149]().*

For detailed instruction definitions, flow control semantics, stack behaviors, `VMFlags`, and pseudo-opcodes, see [ILCode, ILOpCode and Pseudo-Opcodes](#4.1).

Sources:
- `src/OldRod.Core/Architecture/ILCode.cs` [1-150]()
- `src/OldRod.Core/Architecture/ILOpCodes.cs` [1-126]()
- `src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs` [33-149]()

---

## 4.2. Koi Stream and VM Constants

Devirtualisation requires parsing the `#Koi` metadata stream embedded within protected .NET modules to recover constant pools, export tables, function signatures, ECall opcodes, and exception handler structures. OldRod maps these runtime constants into strongly-typed representations such as `VMConstants` and `VMFlags` [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:84-89]().

For details on stream parsing, export resolution, and constant mapping, see [Koi Stream and VM Constants](#4.2).

Sources:
- `src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs` [84-125]()

---

## 4.3. Instruction Emulation

To resolve dynamic jumps, evaluate register states, and track stack modifications during disassembly, OldRod utilizes an instruction emulation layer. This includes classes like `InstructionEmulator`, `VMSlot`, and associated register state tracking mechanisms that infer concrete or symbolic values at compile time.

For details on register state inference and slot tracking, see [Instruction Emulation](#4.3).

---

