<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 3 Assembly Processing Pipeline · fetched 2026-11-16 -->

# Assembly Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/include/llvm/MC/MCAsmLayout.h](llvm/include/llvm/MC/MCAsmLayout.h)
- [llvm/include/llvm/MC/MCAssembler.h](llvm/include/llvm/MC/MCAssembler.h)
- [llvm/lib/MC/ELFObjectWriter.cpp](llvm/lib/MC/ELFObjectWriter.cpp)
- [llvm/lib/MC/MCAsmBackend.cpp](llvm/lib/MC/MCAsmBackend.cpp)
- [llvm/lib/MC/MCAssembler.cpp](llvm/lib/MC/MCAssembler.cpp)
- [llvm/lib/MC/MCFragment.cpp](llvm/lib/MC/MCFragment.cpp)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



## Purpose

This page documents the internal process that transforms assembly source code into machine code in the Keystone Engine. It covers the step-by-step flow from parsing raw assembly text to generating executable binary output, including the handling of operands, expressions, and relocations.

For details about specific target architecture implementations, see [Target Architecture Support](#4), and for information about the API used to interact with this pipeline, see [Core API](#2).

## Assembly Processing Overview

The Keystone assembler processes assembly code through a pipeline consisting of two main phases:

1. **Parsing Phase**: Transforms assembly text into internal instruction representations
2. **Encoding Phase**: Converts these representations into machine code

```mermaid
flowchart LR
    Input["Assembly Source"] --> Parsing
    Parsing --> MCInst["Internal Representation\n(MCInst)"]
    MCInst --> Encoding
    Encoding --> Output["Machine Code"]
    
    subgraph "Parsing Phase"
        Parsing
    end
    
    subgraph "Encoding Phase"
        Encoding
    end
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:267-270](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:818-819]()

## Parsing Phase

The parsing phase transforms raw assembly text into an internal representation that the assembler can process. This involves lexical analysis, instruction parsing, and operand handling.

### Lexical Analysis

Assembly source code is first processed by a lexical analyzer that breaks the input into tokens, such as:
- Instruction mnemonics
- Registers
- Immediate values
- Memory operand expressions
- Directives

The lexer processes the input stream one token at a time, handling both assembly syntax and comments, according to the appropriate assembly dialect (AT&T or Intel).

```mermaid
flowchart LR
    Source["Assembly Source"] --> Lexer["Lexer (AsmLexer)"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Parser (MCAsmParser)"]
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:120-126](), [llvm/lib/MC/MCParser/AsmParser.cpp:599-671]()

### Instruction Parsing

The parser consumes the token stream to recognize instructions and their operands. It creates an internal representation for each instruction using `MCInst` objects, which store:

- The instruction opcode
- Operands (registers, immediates, memory references)
- Any prefixes or modifiers

For x86 assembly, this process is handled differently based on the assembly dialect:

```mermaid
flowchart TD
    Parser["Parser"] --> SyntaxCheck["Check Syntax Type"]
    SyntaxCheck -->|AT&T Syntax| ATTParser["ParseATTOperand()"]
    SyntaxCheck -->|Intel Syntax| IntelParser["ParseIntelOperand()"]
    ATTParser --> CreateMCInst["Create MCInst"]
    IntelParser --> CreateMCInst
    CreateMCInst --> Verify["Verify and Adjust Operands"]
    
    subgraph "Instruction Operand Parsing"
        SyntaxCheck
        ATTParser
        IntelParser
        Verify
    end
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-796](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:911-912]()

### Expression Handling

The parser also handles complex expressions that may appear in assembly code, such as:
- Arithmetic expressions (e.g., `[base + index*scale + disp]` in Intel syntax)
- Label references
- Section-relative addresses

Expressions are parsed into an abstract syntax tree represented by `MCExpr` objects, which can later be evaluated to concrete values during encoding.

```mermaid
flowchart TD
    Parser["Parser"] --> Expr["Parse Expression"]
    Expr --> BinOp["Parse Binary Operator"]
    Expr --> Paren["Parse Parenthesized Expression"]
    Expr --> Value["Parse Primary Value"]
    
    BinOp --> AST["Expression AST (MCExpr)"]
    Paren --> AST
    Value --> AST
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:246-253](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:797-802]()

## Encoding Phase

Once instructions are parsed into the internal representation, they must be encoded into the appropriate machine code.

### Pattern Matching

For each parsed instruction, the assembler needs to determine the correct machine code pattern:

1. The parsed instruction is matched against target-specific instruction patterns
2. The best matching pattern is selected based on operand types and constraints
3. If no match is found, an error is reported

```mermaid
flowchart TD
    MCInst["MCInst"] --> Match["Match Instruction Pattern"]
    Match --> |Found| FoundPattern["Select Best Pattern"]
    Match --> |Not Found| Error["Error Handling"]
    FoundPattern --> Encode["Emit Machine Code"]
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:827-841]()

### Instruction Encoding

The encoding step transforms the matched instruction into its binary representation:

1. The target-specific `MCCodeEmitter` is used to produce the machine code
2. Special encodings for prefixes, opcodes, ModR/M bytes, and SIB bytes are applied
3. Operands are encoded according to their type and instruction format

```mermaid
flowchart LR
    MCInst["MCInst"] --> CodeEmitter["MCCodeEmitter"]
    CodeEmitter --> EncodeOpcode["Encode Opcode/Prefix"]
    EncodeOpcode --> EncodeOperands["Encode Operands"]
    EncodeOperands --> EncodeMemOp["Encode Memory Operands"]
    EncodeOperands --> EncodeImm["Encode Immediates"]
    EncodeMemOp --> Output["Machine Code"]
    EncodeImm --> Output
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-158](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-629]()

### Fixups and Relocations

Some references in assembly code can't be fully resolved during assembly, requiring fixups or relocations:

1. References to labels or symbols whose addresses aren't yet known
2. PC-relative addressing that requires computing offsets
3. References that may need to be adjusted by a linker

The assembler handles these through a fixup mechanism:

```mermaid
flowchart TD
    Encoding["Encoding"] --> Fixups["Detect Fixup Needs"]
    Fixups --> |Can Resolve| Evaluate["Evaluate Fixup"]
    Fixups --> |Can't Resolve| Record["Record Relocation"]
    Evaluate --> Apply["Apply Fixup Value"]
    Record --> Output["Output with Relocation Info"]
    Apply --> Output
```

Sources: [llvm/lib/MC/MCAssembler.cpp:147-262](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-381]()

## End-to-End Pipeline

The following diagram presents the complete assembly processing pipeline in Keystone:

```mermaid
flowchart TD
    AsmSource["Assembly Source"] --> Lexer["Lexer (AsmLexer)"]
    Lexer --> TokenStream["Token Stream"]
    TokenStream --> Parser["Parser (MCAsmParser)"]
    Parser --> TargetParser["Target Parser (X86AsmParser)"]
    TargetParser --> CreateMCInst["Create MCInst"]
    CreateMCInst --> MatchInst["Match & Validate Instruction"]
    MatchInst --> Emitter["Code Emitter (X86MCCodeEmitter)"]
    Emitter --> EncodeInst["Encode Instruction"]
    EncodeInst --> Fixups["Process Fixups"]
    Fixups --> MachineCode["Machine Code"]
    
    subgraph "Parsing Phase"
        Lexer
        TokenStream
        Parser
        TargetParser
        CreateMCInst
        MatchInst
    end
    
    subgraph "Encoding Phase"
        Emitter
        EncodeInst
        Fixups
    end
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:710-714](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:827-828](), [llvm/lib/MC/MCAssembler.cpp:472-488]()

## Key Components and Their Interactions

The following diagram illustrates the key classes involved in the assembly processing pipeline and their interactions:

```mermaid
classDiagram
    class MCAsmParser {
        +parseStatement()
        +parseExpression()
        +Lex()
    }
    
    class MCTargetAsmParser {
        +ParseInstruction()
        +MatchAndEmitInstruction()
    }
    
    class X86AsmParser {
        +ParseRegister()
        +ParseATTOperand()
        +ParseIntelOperand()
    }
    
    class MCInst {
        +getOpcode()
        +getOperand()
        +addOperand()
    }
    
    class MCCodeEmitter {
        +encodeInstruction()
    }
    
    class X86MCCodeEmitter {
        +EmitByte()
        +EmitImmediate()
        +EmitMemModRMByte()
    }
    
    class MCAssembler {
        +evaluateFixup()
        +layoutFragment()
        +writeObject()
    }
    
    class MCAsmLayout {
        +getFragmentOffset()
        +getSymbolOffset()
    }
    
    MCAsmParser --> MCTargetAsmParser : uses
    MCTargetAsmParser <|-- X86AsmParser : implements
    X86AsmParser --> MCInst : creates
    MCInst --> MCCodeEmitter : input to
    MCCodeEmitter <|-- X86MCCodeEmitter : implements
    X86MCCodeEmitter --> MCAssembler : uses
    MCAssembler --> MCAsmLayout : creates
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:120-130](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-916](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-172](), [llvm/lib/MC/MCAssembler.cpp:46-52]()

## Special Handling for X86 Architecture

The X86 architecture has several unique aspects in the assembly processing pipeline:

### Address Size and Operand Resolution

In x86 assembly, the same mnemonic might represent different instruction encodings based on:
- Operating mode (16/32/64-bit)
- Operand sizes (8/16/32/64-bit)
- Address forms (register base, scaled index, displacement)

The parser resolves these ambiguities by examining:
- Architecture mode
- Instruction prefixes
- Explicit size specifiers

```mermaid
flowchart TD
    ParseOp["Parse Operand"] --> CheckType["Check Operand Type"]
    CheckType -->|Register| ParseReg["Parse Register"]
    CheckType -->|Memory| ParseMem["Parse Memory Operand"]
    CheckType -->|Immediate| ParseImm["Parse Immediate"]
    
    ParseMem --> DetectForm["Detect Addressing Form"]
    DetectForm -->|Base+Offset| BaseOffset["Base+Displacement"]
    DetectForm -->|SIB| SIBForm["Scale-Index-Base"]
    DetectForm -->|RIP-relative| RIPRel["RIP-relative"]
    
    BaseOffset --> MemEncoding["Memory Encoding"]
    SIBForm --> MemEncoding
    RIPRel --> MemEncoding
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:384-424](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-424]()

### RIP-Relative Addressing

64-bit x86 code can use RIP-relative addressing, which is handled specially:

1. The parser identifies memory references using RIP as the base register
2. During encoding, these references are converted to PC-relative offsets
3. The fixup mechanism handles the calculation of the appropriate displacement

| Addressing Form | Syntax Example | Encoding Form |
|-----------------|----------------|---------------|
| RIP-relative | `[RIP+0x1000]` | ModR/M with special encoding |
| Absolute | `[0x401000]` | ModR/M with 32-bit displacement |
| Base+Index+Disp | `[RAX+RCX*2+0x10]` | ModR/M + SIB + displacement |

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:406-430]()

## Error Handling

Throughout the assembly processing pipeline, various error conditions are detected and handled:

1. **Parser errors**: Syntax errors, unknown mnemonics, invalid operands
2. **Encoding errors**: Instructions that can't be encoded in the current mode
3. **Fixup errors**: References that can't be resolved

Error handling in the pipeline uses a combination of:
- Early validation during parsing to catch syntax errors
- Later validation during matching/encoding to catch semantic errors
- Error codes propagated back to the API caller

```mermaid
flowchart TD
    Input["Input"] --> Parser["Parser"]
    Parser -->|Valid| Encoder["Encoder"]
    Parser -->|Invalid| ParserError["Parser Error"]
    Encoder -->|Valid| Output["Output"]
    Encoder -->|Invalid| EncoderError["Encoder Error"]
    
    ParserError --> ReturnError["Return Error Code"]
    EncoderError --> ReturnError
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:710-723](), [llvm/lib/MC/MCAssembler.cpp:147-164]()

## Integration with the Keystone API

The assembly processing pipeline is exposed to users through the Keystone API, primarily through the `ks_asm` function. The pipeline's components are initialized when a Keystone engine instance is created:

1. The appropriate target and syntax mode are selected
2. The parser, assembler, and encoder components are initialized
3. When the user calls `ks_asm()`, the pipeline processes the input and returns the output

Each stage reports errors through the API's error code mechanism, which can be queried by applications using the engine.

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:673-769](), [llvm/lib/MC/MCAssembler.cpp:476-471]()

---

