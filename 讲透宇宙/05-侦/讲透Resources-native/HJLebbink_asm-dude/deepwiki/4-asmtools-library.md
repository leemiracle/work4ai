<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 4 AsmTools Library · fetched 2026-11-16 -->

# AsmTools Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/AsmDude.sln](VS/AsmDude.sln)
- [VS/CSHARP/asm-irony/App.config](VS/CSHARP/asm-irony/App.config)
- [VS/CSHARP/asm-irony/asm-irony.csproj](VS/CSHARP/asm-irony/asm-irony.csproj)
- [VS/CSHARP/asm-sim-lib/asm-sim-lib.csproj](VS/CSHARP/asm-sim-lib/asm-sim-lib.csproj)
- [VS/CSHARP/asm-sim-main/asm-sim-main.csproj](VS/CSHARP/asm-sim-main/asm-sim-main.csproj)
- [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs](VS/CSHARP/asm-tools-lib/AsmSourceTools.cs)
- [VS/CSHARP/asm-tools-lib/Mnemonic.cs](VS/CSHARP/asm-tools-lib/Mnemonic.cs)
- [VS/CSHARP/asm-tools-lib/Operand.cs](VS/CSHARP/asm-tools-lib/Operand.cs)
- [VS/CSHARP/asm-tools-lib/RegisterTools.cs](VS/CSHARP/asm-tools-lib/RegisterTools.cs)
- [VS/CSHARP/asm-tools-lib/asm-tools-lib.csproj](VS/CSHARP/asm-tools-lib/asm-tools-lib.csproj)

</details>



The AsmTools Library is the core component within the AsmDude project that provides fundamental functionality for parsing and processing assembly language code. It serves as the foundation for both the original AsmDude Visual Studio extension and the newer Language Server Protocol (LSP) based implementation (for more information on the LSP implementation, see [AsmDude2 LSP Architecture](#6)).

This library provides a comprehensive set of tools for working with x86/x64 assembly code, including mnemonic definitions, assembly parsing, register management, and operand processing. It focuses on the technical aspects of assembly language representation and manipulation rather than the Visual Studio integration, which is handled by the [AsmDude Visual Studio Extension](#2).

## Core Components

The AsmTools Library consists of several key components that work together to provide assembly language processing capabilities:

```mermaid
graph TD
    AsmTools["AsmTools Library"] --> Mnemonic["Mnemonic<br>Definition"]
    AsmTools --> AsmSourceTools["AsmSourceTools<br>Parsing & Analysis"]
    AsmTools --> RegisterTools["RegisterTools<br>Register Handling"]
    AsmTools --> Operand["Operand<br>Processing"]
    
    Mnemonic --> InstructionEnum["Instruction Enumeration<br>(MOV, ADD, JMP, etc.)"]
    
    AsmSourceTools --> Parsing["Parsing Methods"]
    AsmSourceTools --> SyntaxDetection["Syntax Detection<br>(Intel vs. AT&T)"]
    AsmSourceTools --> TokenExtraction["Token Extraction"]
    
    RegisterTools --> RegisterEnum["Register Enumeration"]
    RegisterTools --> RegParsing["Register Parsing"]
    RegisterTools --> RegProperties["Register Properties"]
    
    Operand --> OperandTypes["Operand Types<br>(Register, Immediate, Memory)"]
    Operand --> OperandParsing["Operand Parsing"]
    Operand --> ValueExtension["Value Extension Methods"]
```

Sources: [VS/CSHARP/asm-tools-lib/asm-tools-lib.csproj](), [VS/CSHARP/asm-tools-lib/Mnemonic.cs](), [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs](), [VS/CSHARP/asm-tools-lib/RegisterTools.cs](), [VS/CSHARP/asm-tools-lib/Operand.cs]()

### Mnemonic Definition

The `Mnemonic` enum in `Mnemonic.cs` defines all the assembly instructions supported by AsmTools. This comprehensive enumeration includes instructions categorized by functionality:

- Data Transfer Instructions (MOV, CMOVE, XCHG, etc.)
- Binary Arithmetic Instructions (ADD, SUB, MUL, DIV, etc.)
- Logical Instructions (AND, OR, XOR, NOT)
- Control Transfer Instructions (JMP, JE, CALL, RET, etc.)
- SIMD/Vector Instructions (AVX, SSE)
- And many more specialized instruction types

Each mnemonic is documented with XML comments explaining its purpose, making it a valuable reference for assembly language operations.

Example from the enumeration:

```
/// <summary>Move data between general-purpose registers; move data between memory and general purpose or segment registers; move immediates to general-purpose registers</summary>
MOV,
/// <summary>Conditional move if equal (ZF=1) (CMOVE=CMOVZ)</summary>
CMOVE,
```

Sources: [VS/CSHARP/asm-tools-lib/Mnemonic.cs:29-1035]()

### Assembly Source Processing

The `AsmSourceTools` class provides the core parsing functionality for assembly code. It contains methods for detecting assembly syntax, parsing lines into their components, and extracting tokens and keywords from assembly code.

Key capabilities include:

- **Syntax Detection**: Methods like `Guess_Intel_Syntax()` and `Guess_Masm_Syntax()` to determine the syntax style of assembly code
- **Line Parsing**: `ParseLine()` breaks down assembly lines into labels, mnemonics, arguments, and remarks
- **Token Extraction**: Methods to split assembly code into meaningful tokens
- **Constant Evaluation**: Functionality to evaluate and parse numeric constants
- **Memory Operand Parsing**: Processing memory addressing expressions like `[base + index*scale + displacement]`

```mermaid
flowchart LR
    ASM["Assembly Code"] --> PARSER["AsmSourceTools.ParseLine()"]
    PARSER --> TOKENS["Tokens"]
    
    TOKENS --> LABEL["Label"]
    TOKENS --> MNEMONIC["Mnemonic"]
    TOKENS --> ARGS["Arguments"]
    TOKENS --> REMARK["Remark"]
    
    ARGS --> OPERANDS["AsmSourceTools.MakeOperands()"]
    OPERANDS --> OPERAND["Operand Objects"]
    
    OPERAND --> REG["Register Operands"]
    OPERAND --> IMM["Immediate Operands"]
    OPERAND --> MEM["Memory Operands"]
```

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:32-645]()

### Register Management

The `RegisterTools` class provides utilities for working with CPU registers. It includes functionality for:

- **Register Identification**: Methods to parse register names from strings (`ParseRn()`, `IsRn()`)
- **Register Properties**: Functions to determine register bit widths (`NBits()`) and types (`GetRegisterType()`)
- **Register Relations**: Utilities to find registers that are aliases or parts of others (e.g., RAX, EAX, AX, AL are related)

The class works with the `Rn` (Register Number) enum that defines all supported registers across different categories:

- General-purpose registers (RAX, RBX, etc.)
- Segment registers (CS, DS, etc.)
- Vector registers (XMM, YMM, ZMM)
- Special registers (control, debug, etc.)

Example register relationships handled by RegisterTools:

| Base Register | Related Registers |
|---------------|-------------------|
| RAX           | RAX, EAX, AX, AH, AL |
| XMM0          | XMM0, YMM0, ZMM0    |
| R8            | R8, R8D, R8W, R8B   |

Sources: [VS/CSHARP/asm-tools-lib/RegisterTools.cs:46-760]()

### Operand Processing

The `Operand` class represents operands in assembly instructions. It handles the three main types of operands:

1. **Register Operands**: References to CPU registers
2. **Immediate Operands**: Constant values
3. **Memory Operands**: References to memory locations with complex addressing modes

The class provides functionality for:

- Parsing and validating operand strings
- Determining operand types and properties
- Extracting register references, immediate values, or memory addressing components
- Performing sign and zero extension for immediate values

Memory operands are represented as a tuple containing:
- Base register
- Index register
- Scale factor
- Displacement value

Sources: [VS/CSHARP/asm-tools-lib/Operand.cs:28-170]()

## Integration with AsmDude Systems

The AsmTools Library serves as the foundation for multiple components within the AsmDude ecosystem:

```mermaid
graph TD
    subgraph "Consumers"
        VSEXT["AsmDude VSIX Extension"]
        LSP["AsmDude2 LSP Server"]
        ASMSIM["Assembly Simulator"]
    end
    
    subgraph "AsmTools Library"
        MNEMONIC["Mnemonic.cs"]
        SOURCE["AsmSourceTools.cs"]
        REGISTERS["RegisterTools.cs"]
        OPERANDS["Operand.cs"]
    end
    
    VSEXT --> SOURCE
    VSEXT --> MNEMONIC
    VSEXT --> REGISTERS
    
    LSP --> SOURCE
    LSP --> MNEMONIC
    LSP --> REGISTERS
    
    ASMSIM --> SOURCE
    ASMSIM --> MNEMONIC
    ASMSIM --> REGISTERS
    ASMSIM --> OPERANDS
```

Sources: [VS/AsmDude.sln:29-32](), [VS/CSHARP/asm-sim-lib/asm-sim-lib.csproj:21-22]()

The library is used by:

1. **AsmDude VSIX Extension**: For syntax highlighting, code completion, and other editor features in Visual Studio
2. **AsmDude2 LSP Server**: For language processing in the Language Server Protocol implementation
3. **Assembly Simulator**: For parsing and analyzing assembly code before simulation

This centralized approach ensures consistent handling of assembly language constructs across different parts of the system.

## Key Features and Capabilities

### Assembly Syntax Detection

AsmTools can automatically detect whether assembly code uses Intel or AT&T syntax by analyzing register prefixes, instruction suffixes, and operand ordering:

```csharp
// Guess whether code uses Intel syntax (true) or AT&T syntax (false)
bool isIntelSyntax = AsmSourceTools.Guess_Intel_Syntax(codeLines);

// Guess whether code uses MASM syntax (true) or GAS syntax (false)
bool isMasmSyntax = AsmSourceTools.Guess_Masm_Syntax(codeLines);
```

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:38-185]()

### Assembly Line Parsing

The library can parse assembly lines into their constituent components:

```csharp
// Parse a line of assembly code
var (keywords, label, mnemonic, args, remark) = 
    AsmSourceTools.ParseLine("start: mov rax, [rbx + 8] ; load value", lineNumber, fileID);

// Results:
// label = "start"
// mnemonic = Mnemonic.MOV
// args = ["rax", "[rbx + 8]"]
// remark = "load value"
```

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:190-308]()

### Memory Operand Parsing

AsmTools can parse complex memory addressing expressions:

```csharp
// Parse a memory operand like [RAX+4*RCX+8]
var (valid, baseReg, indexReg, scale, displacement, nBits, errorMessage) = 
    AsmSourceTools.Parse_Mem_Operand("[RAX+4*RCX+8]");

// Results:
// baseReg = Rn.RAX
// indexReg = Rn.RCX
// scale = 4
// displacement = 8
// nBits = 64
```

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:659-858]()

## Technical Details

### Development Environment

The AsmTools Library is built with:

- .NET 7.0 for Windows
- C# with nullable reference types enabled
- 64-bit architecture target

Sources: [VS/CSHARP/asm-tools-lib/asm-tools-lib.csproj:3-10]()

### Dependencies

The library has minimal external dependencies:

- Microsoft.CodeAnalysis.CSharp.Scripting: Used for expression evaluation

Sources: [VS/CSHARP/asm-tools-lib/asm-tools-lib.csproj:12-14]()

### Data Flow Architecture

The following diagram illustrates how data flows through the AsmTools Library when processing assembly code:

```mermaid
flowchart LR
    CODE["Assembly Code"] --> PARSE["AsmSourceTools.ParseLine()"]
    PARSE --> COMPONENTS["Line Components<br>(Label, Mnemonic, Args)"]
    
    COMPONENTS --> MNEMONIC_PARSER["ParseMnemonic()"]
    COMPONENTS --> ARGS_PARSER["MakeOperands()"]
    
    MNEMONIC_PARSER --> MNEMONIC["Mnemonic Enum"]
    ARGS_PARSER --> OPERANDS["List<Operand>"]
    
    OPERANDS --> REG_PARSER["RegisterTools.ParseRn()"]
    OPERANDS --> IMM_PARSER["Evaluate_Constant()"]
    OPERANDS --> MEM_PARSER["Parse_Mem_Operand()"]
    
    REG_PARSER --> REG_INFO["Register Information"]
    IMM_PARSER --> IMM_VALUE["Immediate Value"]
    MEM_PARSER --> MEM_COMPONENTS["Memory Components"]
```

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:190-308](), [VS/CSHARP/asm-tools-lib/Operand.cs:42-104]()

## Conclusion

The AsmTools Library provides essential functionality for parsing, analyzing, and processing assembly language code. As a core component of the AsmDude project, it enables features like syntax highlighting, code completion, and assembly simulation. Its modular design and comprehensive coverage of assembly language constructs make it a versatile foundation for assembly development tools.

For information on how assembly language is parsed and represented at a more detailed level, see [Assembly Language Parsing](#4.1). For details about CPU flags and registers representation, see [CPU Flags and Registers](#4.2).

---

