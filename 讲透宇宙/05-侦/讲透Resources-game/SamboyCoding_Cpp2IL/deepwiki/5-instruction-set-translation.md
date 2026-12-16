<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 5 Instruction Set Translation · fetched 2026-11-16 -->

# Instruction Set Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs](Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs)
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs](Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs](Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)

</details>



The Instruction Set Translation system in Cpp2IL is responsible for converting architecture-specific machine code (x86/x64, ARM64, ARMv7, WebAssembly) into a unified intermediate representation called ISIL (Instruction Set Independent Language). This abstraction layer enables Cpp2IL to analyze IL2CPP-compiled binaries from any platform using a consistent set of algorithms.

For information about the specific ISIL language itself, see [Instruction Set Independent Language (ISIL)](#5.1). For details on how specific CPUs are handled, see [Architecture-Specific Instruction Sets](#5.2).

## System Architecture

The Instruction Set Translation system is built around the abstract `Cpp2IlInstructionSet` class [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83](), which defines the interface that all architecture-specific translators must implement. The system follows a clear workflow to convert native instructions to ISIL.

### Translation Workflow
```mermaid
flowchart TD
    A["MethodAnalysisContext [MethodAnalysisContext.cs]"] --> B["Cpp2IlInstructionSet.GetRawBytesForMethod()"]
    B --> C["Native Instructions (Iced/Disarm/WasmDisassembler)"]
    C --> D["Architecture-Specific Translator [NewArmV8InstructionSet.cs]"]
    D --> E["ISIL Instruction [Instruction.cs]"]
    E --> F["Jump Resolution [X86InstructionSet.cs:75-96]"]
    F --> G["Final ISIL Representation"]
    G --> H["Control Flow Graph [ISILControlFlowGraph.cs]"]
```

Sources:
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-35]()
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:54-99]()
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:139-166]()
- [Cpp2IL.Core/ISIL/Instruction.cs:10-57]()

## Core Components

The translation system consists of several key components that bridge native code to the analysis engine:

### Instruction Translation Class Hierarchy
```mermaid
classDiagram
    class "Cpp2IlInstructionSet" {
        <<abstract>>
        +GetRawBytesForMethod(context, isAttributeGenerator) BinarySlice
        +GetIsilFromMethod(context) List~Instruction~
        +CreateKeyFunctionAddressesInstance() BaseKeyFunctionAddresses
        +PrintAssembly(context) string
    }
    
    class "X86InstructionSet" {
        +GetRawBytesForMethod()
        +GetIsilFromMethod()
        -FormatInstruction()
    }
    
    class "NewArmV8InstructionSet" {
        +GetRawBytesForMethod()
        +GetIsilFromMethod()
        -NormalizeRegister()
    }
    
    class "Instruction" {
        +OpCode OpCode
        +OperandList Operands
        +GetSources()
        +Destination
    }
    
    "Cpp2IlInstructionSet" <|-- "X86InstructionSet"
    "Cpp2IlInstructionSet" <|-- "NewArmV8InstructionSet"
    "X86InstructionSet" ..> "Instruction" : creates
    "NewArmV8InstructionSet" ..> "Instruction" : creates
```

Sources:
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83]()
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-167]()
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-166]()
- [Cpp2IL.Core/ISIL/Instruction.cs:10-134]()

## Translation Process

The translation process involves several steps:

1.  **Raw Byte Extraction**: Retrieving the raw machine code bytes via `GetRawBytesForMethod`. For x86, this uses `X86Utils.GetRawManagedOrCaCacheGenMethodBody` [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:40](). For ARM64, it uses `NewArm64Utils.GetArm64MethodBodyAtVirtualAddress` [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:61]().
2.  **Disassembly**: Converting bytes to native architecture-specific instructions (e.g., using `Iced` for x86 [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:145]() or `Disarm` for ARM64 [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:99]()).
3.  **ISIL Construction**: Mapping each native instruction to ISIL `Instruction` objects with a specific `OpCode` [Cpp2IL.Core/ISIL/Instruction.cs:14-25]().
4.  **Jump Resolution**: Resolving relative jump targets by matching target addresses against the list of disassembled instruction addresses [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:75-96]().
5.  **Local Variable Analysis**: Converting registers and memory operands into `LocalVariable` instances via `LocalVariables.CreateAll` [Cpp2IL.Core/Analysis/LocalVariables.cs:16-69]().
6.  **Metadata Cleanup**: Removing IL2CPP-specific boilerplate like runtime metadata initialization guards using `MetadataInitGuardRemover` [Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs:13-31]().

## X86/X64 Instruction Translation

The `X86InstructionSet` handles translation for Intel/AMD architectures. It maps complex x86 instructions into simpler ISIL equivalents using the `Iced` library [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:9-15]().

### X86 Mapping Examples
- **Instruction Iteration**: Uses `X86Utils.Iterate(context)` to process native instructions [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:48-59]().
- **Return Handling**: Automatically appends ISIL `Return` instructions if missing, using `rax` or `xmm0` based on the return type [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:63-73]().
- **Calling Conventions**: Uses `X64CallingConventionResolver` to resolve parameter operands [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:19-21, 104-107]().

Sources:
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-107]()
- [Cpp2IL.Core/Analysis/LocalVariables.cs:150-156]()

## ARM64 Instruction Translation

The `NewArmV8InstructionSet` handles ARM64 (AArch64). It includes sophisticated logic for ARM-specific patterns like `ADRP` (Address Page) and `BL` (Branch with Link) [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:112-126]().

### ARM64 Specifics
- **ADRP Tracking**: The translator uses a `ThreadStatic` dictionary `adrpOffsets` to track page offsets during disassembly [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:16-17, 143-147]().
- **Register Normalization**: Maps various ARM64 register widths (W, X, V, D, S, H, B) to a normalized ISIL register name (e.g., `W0` and `X0` both map to `X0`) [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:26-36]().
- **Throw Helper Inspection**: Scans instruction windows to identify data references and call targets for exception handling analysis [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:81-137]().

Sources:
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-166]()
- [Cpp2IL.Core/Analysis/LocalVariables.cs:85-146]()

## ISIL Operation Set

ISIL provides a set of universal mnemonics defined in the `OpCode` enum. These cover:
- **Data**: `Move`, `Phi`, `Newobj`, `Box` [Cpp2IL.Core/ISIL/Instruction.cs:94-115]()
- **Arithmetic**: `Add`, `Subtract`, `Multiply`, `Divide`, `Modulo`, `ShiftLeft`, `ShiftRight` [Cpp2IL.Core/ISIL/Instruction.cs:96-102, 159-162]()
- **Logic**: `And`, `Or`, `Xor`, `Not`, `Negate` [Cpp2IL.Core/ISIL/Instruction.cs:103-107]()
- **Control Flow**: `Call`, `CallVoid`, `Return`, `Jump`, `ConditionalJump`, `IndirectJump`, `Throw` [Cpp2IL.Core/ISIL/Instruction.cs:34-41, 123-132]()
- **Comparison**: `CheckEqual`, `CheckGreater`, `CheckLess`, `CheckNotEqual`, `CheckGreaterOrEqual`, `CheckLessOrEqual` [Cpp2IL.Core/ISIL/Instruction.cs:108-113]()

For a full list of opcodes and operand types, see [Instruction Set Independent Language (ISIL)](#5.1).

## Architecture Support Details

The `InstructionSetRegistry` manages the mapping between binary architectures and these translation classes. Each architecture also implements a `BaseKeyFunctionAddresses` class to find critical IL2CPP functions like `il2cpp_codegen_initialize_method` [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:42]().

For details on specific architecture implementations, see [Architecture-Specific Instruction Sets](#5.2).

---

