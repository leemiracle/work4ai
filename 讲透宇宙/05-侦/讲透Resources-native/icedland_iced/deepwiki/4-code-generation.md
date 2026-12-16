<!-- source: DeepWiki mcp.deepwiki.com · repo icedland/iced · page 4 Code Generation · fetched 2026-11-16 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_16.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_32.txt)
- [src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt](src/UnitTests/Intel/InstructionInfo/InstructionInfoTest_64.txt)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDef.cs](src/csharp/Intel/Generator/Tables/InstructionDef.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerMultiByteNopTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerRegisterTests.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests16.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests32.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs)
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTestsBase.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs)
- [src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs](src/csharp/Intel/Iced/Intel/Assembler/AssemblerMemoryOperand.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InfoHandlerFlags.cs)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs)
- [src/rust/iced-x86/src/info/enums.rs](src/rust/iced-x86/src/info/enums.rs)
- [src/rust/iced-x86/src/info/factory.rs](src/rust/iced-x86/src/info/factory.rs)
- [src/rust/iced-x86/src/info/info_table.rs](src/rust/iced-x86/src/info/info_table.rs)

</details>



The Code Generation system in iced-x86 is responsible for automatically generating substantial portions of the codebase across all supported language implementations (C#, Rust, JavaScript, Python, Lua, and Java). This system ensures consistency and correctness across these implementations by generating code from a single authoritative source.

This page covers the design, implementation, and workflow of the code generation system. For information about the CodeAssembler API, which is a user-facing feature for programmatically creating x86 instructions, see [Code Assembler](#4.3).

## System Architecture

The code generation system reads instruction definitions from text files and generates various code artifacts including instruction information tables, assembler APIs, enumerations, and test cases.

```mermaid
graph TD
    subgraph "Source Data"
        InstructionDefs["InstructionDefs.txt"]
        RegisterDefs["Register Definitions"]
        OpCodeDefs["OpCode Definitions"]
        MemorySizeDefs["Memory Size Definitions"]
    end
    
    subgraph "Generator Components"
        Generator["C# Generator"]
        ASGen["AssemblerSyntaxGenerator"]
        EnumsGen["EnumsGenerator"]
        DefsReader["InstructionDefsReader"]
    end
    
    InstructionDefs --> DefsReader
    DefsReader --> Generator
    RegisterDefs --> Generator
    OpCodeDefs --> Generator
    MemorySizeDefs --> Generator
    
    Generator --> ASGen
    Generator --> EnumsGen
    
    subgraph "Generated Code"
        CSharpCode["C# Implementation"]
        RustCode["Rust Implementation"]
        PyCode["Python Bindings"]
        JSCode["JavaScript/WASM"]
        LuaCode["Lua Bindings"]
        JavaCode["Java Implementation"]
    end
    
    ASGen --> CSharpCode
    ASGen --> RustCode
    EnumsGen --> CSharpCode
    EnumsGen --> RustCode
    EnumsGen --> PyCode
    EnumsGen --> JSCode
    EnumsGen --> LuaCode
    EnumsGen --> JavaCode
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-47](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-47)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-65](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-65)

## Source Data

### Instruction Definitions

The primary source of data is the instruction definitions file (`InstructionDefs.txt`), which contains a structured definition of every x86 instruction supported by the library.

Here's an example of an instruction definition:

```
# Code: Add_rm8_r8
INSTRUCTION: 00 /r | ADD r/m8, r8 | INTEL8086
    ops: rw=rm r=reg | UInt8
    rflags: w=oszacp
    flags: lock xacquire xrelease
    gas: suffix=b
END
```

This defines:
- The instruction code (`Add_rm8_r8`)
- The encoding (`00 /r`)
- The mnemonic and operands (`ADD r/m8, r8`)
- The processor that introduced the instruction (`INTEL8086`)
- Operand access (`rw=rm r=reg`) - here register/memory operand is read and written, register operand is read
- Operand size (`UInt8`)
- Flags affected (`w=oszacp`) - writes to overflow, sign, zero, auxiliary carry, carry, and parity flags
- Instruction flags (`lock xacquire xrelease`) - supports lock prefix and xacquire/xrelease prefixes
- Assembler-specific information (`gas: suffix=b`) - Gas assembler uses 'b' suffix

Sources:
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70](src/csharp/Intel/Generator/Tables/InstructionDefs.txt:64-70)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:61-79](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:61-79)

## Generator Components

The code generation system consists of several key components that work together to parse the source data and generate code.

```mermaid
classDiagram
    class InstructionDefsReader {
        +Read(): InstructionDefs
        -ParseInstruction(): InstructionDef
        -ParseOperands(): OpCodeOperandKindDef[]
        -ParseFlags(): InstructionDefFlags
    }
    
    class AssemblerSyntaxGenerator {
        #defs: InstructionDef[]
        #regDefs: RegisterDef[]
        #Generate(): void
        #GenerateRegisters(): void
        #GenerateRegisterClasses(): void
        #GenerateMemorySizeFunctions(): void
        #GenerateOpCodes(): void
    }
    
    class CSharpAssemblerSyntaxGenerator {
        -GenerateCode(): void
        -GenerateDeclareDataCode(): void
        -GenerateTests(): void
    }
    
    class InstructionDef {
        +Code: EnumValue
        +Mnemonic: EnumValue
        +OpKindDefs: OpCodeOperandKindDef[]
        +Flags1: InstructionDefFlags1
        +Encoding: EncodingKind
    }
    
    AssemblerSyntaxGenerator <|-- CSharpAssemblerSyntaxGenerator
    AssemblerSyntaxGenerator --> InstructionDef : uses
    InstructionDefsReader --> InstructionDef : creates
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-96](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:17-96)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-37](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-37)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-127](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:20-127)

### InstructionDefsReader

This component reads and parses the instruction definitions from `InstructionDefs.txt`. It builds internal structures that represent the instructions, their operands, and other properties.

Key features:
- Parses the instruction encoding
- Processes operand definitions
- Handles instruction flags and attributes
- Builds data structures used by other generator components

Sources:
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:127-190](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:127-190)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:390-450](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs:390-450)

### AssemblerSyntaxGenerator

This is the base class for all assembler syntax generators. It processes the instruction definitions and generates code for the assembler API.

Key methods:
- `GenerateRegisters()`: Generates register definitions
- `GenerateRegisterClasses()`: Generates register class implementations
- `GenerateMemorySizeFunctions()`: Generates functions for memory operand sizes
- `GenerateOpCodes()`: Generates methods for each instruction

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:208-218](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:208-218)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:270-448](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:270-448)

### Language-Specific Generators

The system includes language-specific generators that extend the base `AssemblerSyntaxGenerator`:

- `CSharpAssemblerSyntaxGenerator`: Generates C# code for the assembler

These generators handle the specifics of each language's syntax and features.

Sources:
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-29](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:16-29)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414)

## Generated Code

The code generation system produces various types of code for different languages:

### 1. Assembler API

For C#, the generator produces `Assembler.g.cs`, which implements the assembler API for creating x86 instructions.

Example of generated code:

```csharp
/// <summary>add instruction.<br/>
/// <br/>
/// <c>ADD r/m8, r8</c><br/>
/// <br/>
/// <c>00 /r</c><br/>
/// <br/>
/// <c>8086+</c><br/>
/// <br/>
/// <c>16/32/64-bit</c></summary>
public void add(AssemblerRegister8 dst, AssemblerRegister8 src) {
    AddInstruction(Instruction.Create(Code.Add_rm8_r8, dst, src));
}
```

The assembler API includes methods for every x86 instruction, with overloads for different operand types.

Sources:
- [src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:215-218](src/csharp/Intel/Iced/Intel/Assembler/Assembler.g.cs:215-218)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:647-675](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:647-675)

### 2. Instruction Information Tables

The generator produces instruction information tables for different languages, which contain data about each instruction's properties.

For Rust:
```rust
pub(crate) static TABLE: [(u32, u32); 4936] = [
    (0x0000_0000, 0x0090_0000),// INVALID
    (0x0000_0000, 0x0090_0000),// DeclareByte
    (0x0000_0000, 0x0090_0000),// DeclareWord
    // ...
];
```

For C#:
```csharp
internal static readonly uint[] Data = new uint[9872] {
    0x00000000, 0x00900000,// INVALID
    0x00000000, 0x00900000,// DeclareByte
    0x00000000, 0x00900000,// DeclareWord
    // ...
};
```

These tables encode information about each instruction, such as:
- Flags affected
- Operand access (read/write)
- Implicit registers used
- Flow control behavior

Sources:
- [src/rust/iced-x86/src/info/info_table.rs:7-25](src/rust/iced-x86/src/info/info_table.rs:7-25)
- [src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-21](src/csharp/Intel/Iced/Intel/InstructionInfoInternal/InstrInfoTable.g.cs:11-21)

### 3. Test Code

The generator produces test code to verify the correctness of the assembler implementation.

```csharp
[Fact]
public void add_r8_r8() {
    TestAssembler(c => c.add(dl, bl), Instruction.Create(Code.Add_rm8_r8, Register.DL, Register.BL));
}

[Fact]
public void add_m_r8() {
    TestAssembler(c => c.add(__byte_ptr[rcx], bl), Instruction.Create(Code.Add_rm8_r8, 
        new MemoryOperand(Register.RCX, Register.None, 1, 0x0, 0, false, Register.None), Register.BL));
}
```

The tests cover all instructions and operand combinations, ensuring that the assembler API works correctly.

Sources:
- [src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs:214-222](src/csharp/Intel/Iced.UnitTests/Intel/AssemblerTests/AssemblerTests64.g.cs:214-222)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:454-487](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:454-487)

## Code Generation Process

The code generation process involves several steps, from reading the source data to producing the final code files.

```mermaid
sequenceDiagram
    participant Generator
    participant Reader as "InstructionDefsReader"
    participant ASG as "AssemblerSyntaxGen"
    participant FileSystem
    
    Generator->>Reader: Read instruction definitions
    Reader->>Generator: Return parsed definitions
    Generator->>ASG: Initialize with definitions
    
    ASG->>ASG: GenerateRegisters()
    ASG->>ASG: GenerateRegisterClasses()
    ASG->>ASG: GenerateMemorySizeFunctions()
    ASG->>ASG: GenerateOpCodes()
    
    ASG->>FileSystem: Write assembler code
    ASG->>FileSystem: Write test code
    Generator->>FileSystem: Write instruction info tables
    Generator->>FileSystem: Write enumerations
```

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:212-218](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:212-218)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:380-414)

## Handling Complexity

The code generation system handles various complexities inherent in the x86 instruction set:

### 1. Different Encoding Formats

The system handles different instruction encoding formats:
- Legacy encoding
- VEX encoding (for AVX instructions)
- EVEX encoding (for AVX-512 instructions)

```mermaid
graph TD
    subgraph "Instruction Encodings"
        Legacy["Legacy Format"]
        VEX["VEX Format (AVX)"]
        EVEX["EVEX Format (AVX-512)"]
    end
    
    subgraph "OpCode Selection"
        Selector["OpCodeSelector"]
    end
    
    Legacy --> Selector
    VEX --> Selector
    EVEX --> Selector
    
    subgraph "Generated Code"
        Method["Assembler Method"]
    end
    
    Selector --> Method
```

The generator includes logic for selecting the appropriate encoding based on the instruction, operands, and assembler preferences.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:284-294](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:284-294)
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:713-723](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:713-723)

### 2. Different Operand Types

The generator handles various operand types and their combinations:

| Operand Type  | Example                 | Generated Method                              |
|---------------|-------------------------|-----------------------------------------------|
| Register      | `ADD rax, rcx`          | `add(AssemblerRegister64, AssemblerRegister64)` |
| Memory        | `ADD [rax], rcx`        | `add(AssemblerMemoryOperand, AssemblerRegister64)` |
| Immediate     | `ADD rax, 5`            | `add(AssemblerRegister64, int)`               |
| Branch Target | `JMP label`             | `jmp(Label)`                                  |

The system also handles special cases like:
- Immediate operands of different sizes
- Sign-extended immediates
- Memory operands with different addressing modes
- Broadcasting (for SIMD instructions)

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:452-491](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:452-491)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:542-632](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:542-632)

### 3. Different Bitness Modes

The system generates code that works correctly in all x86 bitness modes:
- 16-bit
- 32-bit
- 64-bit

```mermaid
graph TD
    subgraph "Bitness Detection"
        Detect["InstructionBitnessDetector"]
        OpCodeSelector["OpCodeSelector"]
    end
    
    subgraph "Test Generation"
        Test16["AssemblerTests16.g.cs"]
        Test32["AssemblerTests32.g.cs"]
        Test64["AssemblerTests64.g.cs"]
    end
    
    Detect --> OpCodeSelector
    OpCodeSelector --> Test16
    OpCodeSelector --> Test32
    OpCodeSelector --> Test64
```

The generator includes logic for detecting the bitness supported by each instruction and generating appropriate code and tests.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:790-833](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs:790-833)
- [src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-453](src/csharp/Intel/Generator/Assembler/CSharp/CSharpAssemblerSyntaxGenerator.cs:450-453)

## Generation of Instruction Information

An important part of the generation process is creating instruction information tables that encode details about each instruction's behavior.

```mermaid
graph TD
    InstructionDef["InstructionDef"]
    InfoGenerator["InstructionInfoGenerator"]
    InfoTable["Instruction Info Table"]
    
    subgraph "Information Types"
        FlagsInfo["Flags Affected"]
        OperandAccess["Operand Access (R/W)"]
        ImplicitRegs["Implicit Registers"]
        FlowControl["Flow Control Type"]
    end
    
    InstructionDef --> InfoGenerator
    FlagsInfo --> InfoGenerator
    OperandAccess --> InfoGenerator
    ImplicitRegs --> InfoGenerator
    FlowControl --> InfoGenerator
    
    InfoGenerator --> InfoTable
    
    subgraph "Runtime Usage"
        InfoTable --> InstructionInfoFactory["InstructionInfoFactory"]
        InstructionInfoFactory --> InstructionInfo["InstructionInfo"]
    end
```

The generated instruction information is used at runtime by components like the `InstructionInfoFactory` to provide detailed information about each instruction.

Sources:
- [src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:36-70](src/csharp/Intel/Iced/Intel/InstructionInfoFactory.cs:36-70)
- [src/rust/iced-x86/src/info/factory.rs:54-80](src/rust/iced-x86/src/info/factory.rs:54-80)

## Benefits of Code Generation

The code generation approach provides several key benefits:

1. **Consistency**: Ensures all language implementations share the same behavior and capabilities
2. **Maintenance**: Centralizes changes to a single source, simplifying updates and bug fixes
3. **Correctness**: Generates comprehensive tests that verify implementation correctness
4. **Completeness**: Makes it easier to support the full x86 instruction set across all languages

This is especially valuable for the x86 instruction set, which is extremely large (thousands of instructions) and complex (with many encoding variants and special cases).

## Conclusion

The code generation system is a fundamental part of the iced-x86 project infrastructure. By generating code from a single source of truth, it ensures consistency across multiple language implementations while handling the complexity of the x86 instruction set.

This approach enables the project to support a wide range of languages and platforms while maintaining high quality and correctness standards. It also provides a solid foundation for adding new instructions and features as the x86 architecture continues to evolve.

Sources:
- [src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs](src/csharp/Intel/Generator/Assembler/AssemblerSyntaxGenerator.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs](src/csharp/Intel/Generator/Tables/InstructionDefsReader.cs)
- [src/csharp/Intel/Generator/Tables/InstructionDefs.txt](src/csharp/Intel/Generator/Tables/InstructionDefs.txt)

---

