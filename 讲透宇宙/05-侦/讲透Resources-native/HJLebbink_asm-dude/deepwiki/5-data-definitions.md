<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 5 Data Definitions · fetched 2026-11-16 -->

# Data Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml](VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml)
- [VS/CSHARP/asm-dude-vsix/Resources/signature-hand-1.txt](VS/CSHARP/asm-dude-vsix/Resources/signature-hand-1.txt)

</details>



## Purpose and Scope

This document describes the data definitions used by AsmDude to provide assembly language support. These definitions form the fundamental knowledge base that powers features such as syntax highlighting, code completion, and tooltips. The data definitions include assembly registers, directives, miscellaneous decorators, and user-defined elements.

The data definitions serve as a bridge between raw assembly language and the AsmDude extension's features. They define the vocabulary that the parser can recognize and the properties associated with each assembly language element.

For information about how these definitions are parsed and processed, see [Assembly Language Parsing](#4.1).

## Overview of Data Definition Structure

The AsmDude extension uses XML-based data definition files to store information about assembly language elements. The primary data definition file is `AsmDudeData.xml`.

```mermaid
graph TD
    subgraph "AsmDudeData.xml Structure"
        XML["XML Root Element<br/>asmdudedata"]
        UD["User Defined<br/>userdefined"]
        MISC["Miscellaneous<br/>miscs"]
        DIR["Directives<br/>directives"]
        REG["Registers<br/>registers"]
        
        XML --> UD
        XML --> MISC
        XML --> DIR
        XML --> REG
        
        UD --> UD1["userdefined1"]
        UD --> UD2["userdefined2"]
        UD --> UD3["userdefined3"]
        
        MISC --> MISC_ELEM["misc elements<br/>(AVX512, etc.)"]
        
        DIR --> DIR_ELEM["directive elements<br/>(MASM, NASM)"]
        
        REG --> REG_ELEM["register elements<br/>(by type and arch)"]
    end
```

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:1-1470]()

## Integration with AsmDude System

The data definitions play a central role in the AsmDude extension's functionality, providing the reference information needed for various features.

```mermaid
flowchart TD
    subgraph "Data Flow in AsmDude"
        XML["AsmDudeData.xml"]
        
        subgraph "Assembly Tools Library"
            PARSER["Assembly Parser"]
            REG_TOOLS["Register Tools"]
            MNEM_STORE["Mnemonic Store"]
        end
        
        subgraph "AsmDude VSIX Features"
            SYNTAX["Syntax Highlighting"]
            COMPL["Code Completion"]
            QINFO["Quick Info Tooltips"]
            ERR["Error Detection"]
        end
        
        XML --> PARSER
        XML --> REG_TOOLS
        XML --> MNEM_STORE
        
        PARSER --> SYNTAX
        PARSER --> COMPL
        REG_TOOLS --> QINFO
        REG_TOOLS --> ERR
        MNEM_STORE --> COMPL
        MNEM_STORE --> QINFO
    end
```

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:1-1470]()

## User-Defined Elements

The `userdefined` section allows for the specification of custom elements such as macros. These elements can be organized into different categories (userdefined1, userdefined2, etc.) and include optional descriptions.

```xml
<userdefined>
  <userdefined1 name="MY_MACRO_A1">
    <description>BLAH 1</description>
  </userdefined1>
  <userdefined2 name="MY_MACRO_B1">
    <description>BLAH 3</description>
  </userdefined2>
  <userdefined3 name="MY_MACRO_C1" />
</userdefined>
```

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:5-16]()

## Miscellaneous Directives

The `miscs` section contains special directives or decorators typically used with specific instruction sets. For example, AVX-512 uses decorators like `{Z}` for zeroing masking and `{SAE}` for suppressing all exceptions.

Each miscellaneous item includes:
- A name (how it appears in code)
- The architecture it belongs to
- A description (used in tooltips)

Example of AVX-512 decorators:

| Name | Architecture | Description |
|------|--------------|-------------|
| Z | AVX512VL | Zero Mask {Z} |
| SAE | AVX512VL | Suppress all Exceptions {SAE} |
| RN-SAE | AVX512VL | Rounding Mode: round nearest even {RN-SAE} |
| 1TO16 | AVX512VL | Broadcast 1 to 16 {1TO16} |

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:18-46]()

## Assembly Directives

The `directives` section defines assembly language directives supported by different assemblers (primarily MASM and NASM). These are the non-instruction elements of assembly language that control the assembly process, define data, or provide meta-information.

Each directive includes:
- A name
- The assembler tool(s) it is applicable to
- A description of its purpose

Directives can be categorized as follows:

### Data Definition Directives

These directives declare data of various sizes:

| Directive | Tool | Purpose |
|-----------|------|---------|
| DB, BYTE | MASM, NASM | Byte (1 byte, 8 bit) |
| DW, WORD | MASM, NASM | Word (2 bytes, 16 bit) |
| DD, DWORD | MASM, NASM | Double Word (4 bytes, 32 bit) |
| DQ, QWORD | MASM, NASM | Quad Word (8 bytes, 64 bit) |
| DT, TBYTE | MASM, NASM | 10 bytes (80 bit, extended precision) |
| DO, OWORD | MASM, NASM | 16 bytes (128 bit) |
| DY, YWORD | MASM, NASM | 32 bytes (256 bit) |
| DZ, ZWORD | MASM, NASM | 64 bytes (512 bit) |

### Uninitialized Data Directives

NASM provides specific directives for uninitialized data:

| Directive | Tool | Purpose |
|-----------|------|---------|
| RESB | MASM, NASM | Reserve Bytes |
| RESW | MASM, NASM | Reserve Words |
| RESD | MASM, NASM | Reserve Double Words |
| RESQ | MASM, NASM | Reserve Quad Words |
| REST | MASM, NASM | Reserve Ten Bytes |
| RESO | MASM, NASM | Reserve 16 Bytes |
| RESY | MASM, NASM | Reserve 32 Bytes |
| RESZ | MASM, NASM | Reserve 64 Bytes |

### Control Flow Directives

| Directive | Tool | Purpose |
|-----------|------|---------|
| IF, ELSE, ENDIF | MASM | Conditional assembly |
| .IF, .ELSE, .ENDIF | MASM | Runtime conditional code generation |
| .WHILE, .ENDW | MASM | Loop generation |
| .REPEAT, .UNTIL | MASM | Loop generation |
| %IF, %ELSE, %ENDIF | NASM | Conditional assembly |

### Macro Directives

| Directive | Tool | Purpose |
|-----------|------|---------|
| MACRO, ENDM | MASM | Define multi-line macros |
| LOCAL | MASM | Define local labels within macros |
| %MACRO, %ENDMACRO | NASM | Define multi-line macros |
| %DEFINE | NASM | Define single-line macros |

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:48-835]()

## Register Definitions

The `registers` section defines all CPU registers recognized by AsmDude, grouped by type, size, and architecture. Each register definition includes:

- Name (e.g., RAX, XMM0)
- Bit width (size)
- Architecture where it was introduced
- Description

The register hierarchy is structured as follows:

```mermaid
graph TD
    subgraph "Register Categories"
        GP["General Purpose<br/>Registers"]
        SEG["Segment<br/>Registers"]
        CTRL["Control<br/>Registers"]
        DBG["Debug<br/>Registers"]
        VEC["Vector<br/>Registers"]
        MSK["Mask<br/>Registers"]
        BND["Bound<br/>Registers"]
        
        GP --> GP64["64-bit (RAX, RBX, etc.)"]
        GP --> GP32["32-bit (EAX, EBX, etc.)"]
        GP --> GP16["16-bit (AX, BX, etc.)"]
        GP --> GP8["8-bit (AL, AH, etc.)"]
        
        SEG --> SEG16["16-bit (CS, DS, etc.)"]
        
        CTRL --> CTRL32["CR0-CR7"]
        CTRL --> CTRL64["CR8"]
        
        DBG --> DBG32["DR0-DR7"]
        
        VEC --> MMX["64-bit (MM0-MM7)"]
        VEC --> XMM["128-bit (XMM0-XMM31)"]
        VEC --> YMM["256-bit (YMM0-YMM31)"]
        VEC --> ZMM["512-bit (ZMM0-ZMM31)"]
        
        MSK --> K["64-bit (K0-K7)"]
        
        BND --> BND128["128-bit (BND0-BND3)"]
    end
```

### Register Sets by Architecture

Registers are defined with their respective architectures, allowing AsmDude to provide appropriate support based on the target architecture:

| Architecture | Register Types |
|--------------|---------------|
| 8086 | 16-bit GPRs (AX, BX, etc.), 8-bit GPRs (AL, AH, etc.), Segment Registers |
| 386 | 32-bit GPRs (EAX, EBX, etc.), Control Registers, Debug Registers |
| X64 | 64-bit GPRs (RAX, RBX, etc.), Extended GPRs (R8-R15) |
| MMX | MM0-MM7 |
| SSE | XMM0-XMM7 |
| SSE2 | XMM8-XMM15 |
| AVX | YMM0-YMM15 |
| AVX512VL | XMM16-XMM31, YMM16-YMM31, K0-K7 |
| AVX512F | ZMM0-ZMM31 |
| MPX | BND0-BND3 |

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:837-1469]()

## Usage in AsmDude Features

The data definitions from `AsmDudeData.xml` are used across various AsmDude features:

1. **Syntax Highlighting**: Registers, directives, and other defined elements are highlighted distinctly based on their type.

2. **IntelliSense/Auto-completion**: When typing code, AsmDude suggests appropriate registers and directives based on these definitions.

3. **Quick Info Tooltips**: Hovering over a register or directive shows its description from the data definitions.

4. **Error Detection**: The system can identify misused directives or inappropriate registers for the current architecture.

5. **Register Tracking**: The AsmDude simulator uses register definitions to track register states during static analysis.

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:1-1470]()

## Extensibility

The XML-based format of AsmDudeData.xml allows for potential extensibility:

1. **Supporting New Architectures**: Additional registers for new processor extensions can be added with appropriate architecture tags.

2. **Custom Directives**: Users might extend the directives section with custom or domain-specific directives.

3. **User-Defined Macros**: The userdefined section provides a framework for custom user macros.

However, note that modifications to this file should be done carefully, as it is a core component of the AsmDude extension's functionality.

Sources: [VS/CSHARP/asm-dude-vsix/Resources/AsmDudeData.xml:1-1470]()

---

