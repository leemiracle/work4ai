<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs](VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs)
- [VS/CSHARP/asm-dude-vsix/LICENSE.txt](VS/CSHARP/asm-dude-vsix/LICENSE.txt)
- [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj](VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj)
- [VS/CSHARP/asm-dude-vsix/source.extension.cs](VS/CSHARP/asm-dude-vsix/source.extension.cs)
- [VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest](VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest)

</details>



This document provides a comprehensive introduction to AsmDude, a Visual Studio extension for assembly language programming. AsmDude enhances the development experience for assembly programmers by providing features like syntax highlighting, code completion, and advanced assembly code analysis.

## What is AsmDude?

AsmDude is an open-source Visual Studio extension designed to provide rich support for assembly language development. The repository contains two generations of the tool:

1. **AsmDude** - The original implementation as a monolithic Visual Studio extension for VS2015/17/19
2. **AsmDude2** - A newer implementation based on Language Server Protocol (LSP) for VS2022

```mermaid
graph TD
    subgraph "Evolution"
        AD["AsmDude (Original)"]
        AD2["AsmDude2 (LSP-based)"]
        AD --> AD2
    end
    
    subgraph "Assembly Language Support"
        X86["x86/x64"]
        SSE["SSE"]
        AVX["AVX/AVX2"]
        AVX512["AVX-512"]
        XPhi["Xeon Phi"]
        MASM["MASM Directives"]
        NASM["NASM Directives"]
    end
    
    AD --- X86 & SSE & AVX & AVX512 & XPhi & MASM & NASM
    AD2 --- X86 & SSE & AVX & AVX512 & XPhi & MASM & NASM
```

Sources: [README.md:1-21](), [source.extension.vsixmanifest:1-35](), [source.extension.cs:1-18]()

## System Architecture

AsmDude consists of three major subsystems that work together to provide assembly language support within Visual Studio:

```mermaid
graph TD
    VS["Visual Studio IDE"]
    VSEXT["AsmDude VSIX Extension"]
    ASMTOOLS["Assembly Tools Library"]
    ASMSIM["Assembly Simulator"]
    
    VS --- VSEXT
    VSEXT --- ASMTOOLS
    VSEXT --- ASMSIM
    
    subgraph "Main Components"
        ASMTOOLS --- PARSER["Assembly Parser"]
        ASMTOOLS --- REGISTERS["Register Tools"]
        ASMTOOLS --- MNEMONICS["MnemonicStore"]
        
        ASMSIM --- FLOW["Flow Analysis"]
        ASMSIM --- Z3["Z3 Theorem Prover"]
        
        VSEXT --- HIGHLIGHT["AsmTagger/AsmTokenTagger"]
        VSEXT --- COMPLETION["CodeCompletionSource"]
        VSEXT --- QUICKINFO["AsmQuickInfoSource"]
        VSEXT --- CODEFOLDING["CodeFoldingTagger"]
        VSEXT --- ERRORS["SquigglesTagger"]
        VSEXT --- SIGHELP["AsmSignatureHelpSource"]
    end
```

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:208-296](), [AsmDudePackage.cs:43-53]()

### Data Flow Through Components

The following diagram illustrates how assembly code flows through the system:

```mermaid
flowchart LR
    ASM["Assembly Code"] --> PARSER["AsmSourceTools"]
    PARSER --> TOKENS["AsmTokens"]
    
    TOKENS --> SH["SyntaxHighlighting (AsmTagger)"]
    TOKENS --> CC["CodeCompletion (CodeCompletionSource)"]
    TOKENS --> QI["QuickInfo (AsmQuickInfoSource)"]
    TOKENS --> CF["CodeFolding (CodeFoldingTagger)"]
    TOKENS --> SIG["SignatureHelp (AsmSignatureHelpSource)"]
    
    TOKENS --> LG["LabelGraph"]
    TOKENS --> ASMSIM["AsmSimulator"]
    
    LG --> ED["ErrorDetection (SquigglesTagger)"]
    ASMSIM --> ED
    ASMSIM --> QI
    LG --> CC
    
    SH --> IDE["Visual Studio Editor"]
    CC --> IDE
    QI --> IDE
    CF --> IDE
    ED --> IDE
    SIG --> IDE
```

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:236-287]()

## Key Features

### Syntax Highlighting

AsmDude provides syntax highlighting for a wide range of assembly instructions and directives:
- x86 and x64 instruction sets
- SSE, AVX, AVX2 instructions
- Xeon-Phi (Knights Corner) instructions
- AVX-512 instructions
- MASM and NASM directives

The syntax highlighting is implemented through dedicated tagger classes for different assembly dialects:
- `MasmTokenTagger` for MASM syntax
- `NasmIntelTokenTagger` for NASM with Intel syntax
- `NasmAttTokenTagger` for NASM with AT&T syntax
- Additional taggers for disassembly windows

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:236-240](), [README.md:15-20]()

### Code Completion

AsmDude provides intelligent code completion for assembly keywords, registers, and instructions. The system refines completion lists as you type to display the most relevant suggestions.

```mermaid
graph TD
    BUFFER["Text Buffer"] --> COMMAND["CodeCompletionCommandFilter"]
    COMMAND --> PROVIDER["CodeCompletionSourceProvider"]
    PROVIDER --> SOURCE["CodeCompletionSource"]
    SOURCE --> MNEMONIC["MnemonicStore"]
    SOURCE --> LABELGRAPH["LabelGraph"]
    SOURCE --> LIST["Completion List"]
```

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:244-247](), [README.md:33-38]()

### Quick Info and Tooltips

When hovering over an assembly mnemonic, register, or label, AsmDude displays detailed information in a tooltip. These descriptions can be customized by editing the AsmDudeData.xml file.

The quick info system consists of:
- `AsmQuickInfoSource` - Provides the content for tooltips
- `AsmQuickInfoController` - Manages the display and lifetime of tooltips
- Custom tooltip windows for different element types (`InstructionTooltipWindow`, `RegisterTooltipWindow`)

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:220-229](), [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:263-266](), [README.md:22-31]()

### Signature Help

Signature Help (also known as Parameter Info) displays the signature of an instruction in a tooltip as you type. It highlights the current parameter being entered.

The signature help system includes:
- `AsmSignatureHelpSource` - Generates signature information
- `AsmSignatureHelpCommandFilter` - Monitors typing to trigger signature help
- `AsmSignature` and `AsmParameter` classes - Represent instruction signatures

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:270-277](), [README.md:40-46]()

### Other Editor Enhancements

AsmDude includes several additional editor enhancements:

1. **Code Folding** - Allows collapsing logical blocks of assembly code
2. **Brace Matching** - Highlights matching braces when the cursor is placed on a brace
3. **Word Highlighting** - Highlights all instances of the selected word
4. **Error Detection** - Underlines potential errors with squiggles
5. **Documentation Links** - Provides hyperlinks to assembly documentation

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:248-249](), [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:242-243](), [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:254-255](), [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:251-252]()

## Assembly Simulator

The Assembly Simulator provides advanced analysis of assembly code using static and dynamic flow analysis with symbolic execution via the Z3 theorem prover. This feature helps identify potential issues in assembly code and provides more intelligent code completion and tooltips.

```mermaid
graph TD
    CODE["Assembly Code"] --> STATICFLOW["Static Flow Analysis"]
    STATICFLOW --> CFG["Control Flow Graph"]
    CFG --> DYNAMICFLOW["Dynamic Flow Analysis"]
    
    subgraph "Symbolic Execution"
        STATE["State"]
        STATEUPDATE["State Update"]
        Z3["Z3 Theorem Prover"]
        
        STATE --> Z3
        Z3 --> STATEUPDATE
        STATEUPDATE --> STATE
    end
    
    DYNAMICFLOW --> STATE
    STATE --> RESULTS["Analysis Results"]
```

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:241](), [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:100-109]()

## AsmDude2: LSP-based Architecture

AsmDude2 represents the evolution of AsmDude to a Language Server Protocol (LSP) based architecture. This separation of concerns allows for potentially supporting multiple editors and better maintenance.

```mermaid
graph TD
    subgraph "AsmDude (Original)"
        VS1["Visual Studio"]
        AD["AsmDude VSIX"]
        ASMTOOLS1["Assembly Tools Library"]
        ASMSIM1["Assembly Simulator"]
        
        VS1 --- AD
        AD --- ASMTOOLS1
        AD --- ASMSIM1
    end
    
    subgraph "AsmDude2 (LSP-based)"
        VS2["Visual Studio"]
        CLIENT["AsmDude2 Client VSIX"]
        SERVER["AsmDude2 Language Server"]
        ASMTOOLS2["Assembly Tools Library"]
        
        VS2 --- CLIENT
        CLIENT <--> |"LSP Protocol"| SERVER
        SERVER --- ASMTOOLS2
    end
```

Sources: [README.md:1-8]()

## Related Pages

For more detailed information about specific components:

- For Visual Studio Extension details, see [AsmDude Visual Studio Extension](#2)
- For Assembly Simulator details, see [Assembly Simulator](#3)
- For the core AsmTools Library, see [AsmTools Library](#4)
- For AsmDude2 LSP implementation, see [AsmDude2 LSP Architecture](#6)

## Licensing

AsmDude is released under the MIT License, allowing for free use, modification, and distribution.

Sources: [LICENSE:1-22](), [VS/CSHARP/asm-dude-vsix/LICENSE.txt:1-10]()

---

