# Page: Overview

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

# Page: AsmDude Visual Studio Extension

# AsmDude Visual Studio Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocKeyProcessorProvider.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocKeyProcessorProvider.cs)
- [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs](VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs)
- [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSourceProvider.cs](VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSourceProvider.cs)
- [VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTokenTagProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTokenTagProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj](VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj)
- [VS/CSHARP/asm-dude-vsix/source.extension.cs](VS/CSHARP/asm-dude-vsix/source.extension.cs)
- [VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest](VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest)

</details>



## Purpose and Scope

This document describes the architecture and main components of the AsmDude Visual Studio Extension (VSIX), which provides assembly language support to Microsoft Visual Studio. The extension enables developers to work with assembly code files more efficiently through features like syntax highlighting, code completion, and error detection.

For information about the low-level assembly processing capabilities, see [AsmTools Library](#4). For details on simulation and analysis features, see [Assembly Simulator](#3).

## Overview

AsmDude is a Visual Studio extension that enhances the development experience for assembly language programming. It supports various dialects of x86/x64 assembly including MASM, NASM with Intel syntax, and NASM with AT&T syntax.

```mermaid
graph TD
    VS["Visual Studio"]
    VSIX["AsmDude VSIX Extension"]
    EDITOR["Editor Services"]
    INTELLISENSE["IntelliSense Features"]
    CONTENTTYPE["Content Type Registration"]

    VS --- VSIX
    VSIX --- CONTENTTYPE
    VSIX --- EDITOR
    VSIX --- INTELLISENSE

    subgraph "Editor Services"
        SYNTAX["Syntax Highlighting"]
        FOLDING["Code Folding"]
        BRACE["Brace Matching"]
        HIGHLIGHT["Word Highlighting"]
        ASMREF["Assembly Documentation"]
        ERRORS["Error Detection"]
    end

    subgraph "IntelliSense Features"
        COMPLETION["Code Completion"]
        QUICKINFO["Quick Info"]
        SIGNATURE["Signature Help"]
    end

    CONTENTTYPE -.- SYNTAX
    CONTENTTYPE -.- INTELLISENSE
```

Sources: [VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest:1-35](), [VS/CSHARP/asm-dude-vsix/source.extension.cs:1-18](), [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs:42-54]()

## Extension Architecture

The AsmDude extension is built using the Visual Studio extensibility framework and the Managed Extensibility Framework (MEF). It registers itself as a handler for assembly language files and the Disassembly window, providing its functionality through a collection of service providers.

### Core Extension Components

```mermaid
graph TD
    PACKAGE["AsmDudePackage"]
    CONTENTTYPE["AsmDude Content Types"]
    PROVIDERS["MEF Service Providers"]
    
    PACKAGE --- CONTENTTYPE
    PACKAGE --- PROVIDERS
    
    subgraph "Content Types"
        ASM["asm! (Assembly Files)"]
        DISASM["Disassembly (Debug Window)"]
    end
    
    subgraph "Service Providers"
        TAGGER["Tagger Providers"]
        VIEWTAGGER["View Tagger Providers"]
        COMPLETION["Completion Source Provider"]
        KEYPROC["Key Processor Provider"]
    end
    
    CONTENTTYPE --- ASM
    CONTENTTYPE --- DISASM
    
    PROVIDERS --- TAGGER
    PROVIDERS --- VIEWTAGGER
    PROVIDERS --- COMPLETION
    PROVIDERS --- KEYPROC
```

Sources: [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs:36-53](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmContentTypeProvider.cs]()

### File Type Registration

AsmDude registers itself to handle the following file types:
- `.asm` - Assembly source files
- `.cod` - Compiler output files
- `.inc` - Include files
- `.s` - Assembly source files (GCC format)

It also provides enhanced visualization in the Visual Studio Disassembly window.

Sources: [VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest:3-13](), [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs:48-49]()

## Syntax Highlighting System

AsmDude implements a comprehensive syntax highlighting system for assembly language. This system is dialect-aware and can automatically detect and switch between MASM, NASM Intel, and NASM AT&T syntax styles.

### Syntax Classification Architecture

```mermaid
flowchart TD
    SOURCE["Assembly Source Text"]
    TOKENIZER["AsmTokenTagger"]
    CLASSIFIER["AsmClassifier"]
    EDITOR["VS Editor Display"]

    SOURCE --> TOKENIZER
    TOKENIZER --> |"AsmTokenTag"| CLASSIFIER
    CLASSIFIER --> |"ClassificationTag"| EDITOR

    subgraph "Token Taggers"
        MASM["MasmTokenTagger"]
        NASM_INTEL["NasmIntelTokenTagger"]
        NASM_ATT["NasmAttTokenTagger"]
    end

    TOKENIZER --> MASM
    TOKENIZER --> NASM_INTEL
    TOKENIZER --> NASM_ATT
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs:33-76](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs:32-54]()

### Syntax Detection

The extension can automatically detect the assembly dialect used in a file by analyzing its content:

```mermaid
flowchart TD
    DETECT["Dialect Detection"]
    MASM["MASM Syntax?"]
    INTEL["Intel Syntax?"]
    TAGGER_MASM["MasmTokenTagger"]
    TAGGER_NASM_INTEL["NasmIntelTokenTagger"]
    TAGGER_NASM_ATT["NasmAttTokenTagger"]

    DETECT --> MASM
    MASM -->|"Yes"| TAGGER_MASM
    MASM -->|"No"| INTEL
    INTEL -->|"Yes"| TAGGER_NASM_INTEL
    INTEL -->|"No"| TAGGER_NASM_ATT
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs:43-70]()

The extension applies similar detection logic for the Disassembly window, which typically uses either MASM-like or AT&T syntax depending on the compiler and debugger settings.

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTokenTagProvider.cs:39-65](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs:94-117]()

## IntelliSense Features

AsmDude provides several IntelliSense features to assist with assembly programming:

### Code Completion

The code completion system suggests mnemonics, registers, and labels as you type:

```mermaid
flowchart TD
    BUFFER["Text Buffer"]
    SOURCE["CodeCompletionSource"]
    FILTER["Filter & Match Items"]
    DISPLAY["Display Completion List"]
    
    BUFFER --> SOURCE
    SOURCE --> FILTER
    FILTER --> DISPLAY
    
    LABELGRAPH["Label Graph"] --> SOURCE
    ASMSIM["AsmSimulator"] --> SOURCE
```

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSourceProvider.cs:34-60]()

### Quick Info and Tooltips

When hovering over assembly mnemonics, registers, or other constructs, AsmDude provides detailed information:

- For instructions: opcode details, operand formats, CPU flags affected
- For registers: register type, size, and usage information
- For labels: definition location and usage information

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoController.cs](), [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs]()

### Signature Help

When typing instruction operands, AsmDude provides signature help that shows valid operand patterns:

```mermaid
flowchart TD
    TRIGGER["( or , Character"]
    SIG["AsmSignatureHelpSource"]
    DISPLAY["Display Signature Help"]
    
    TRIGGER --> SIG
    SIG --> DISPLAY
    
    DATABASE["Mnemonic Database"] --> SIG
```

Sources: [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSourceProvider.cs](), [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs]()

## Editor Enhancements

### Word Highlighting

When clicking on a word in the assembly code, AsmDude highlights all instances of that word in the editor:

```mermaid
flowchart LR
    SELECT["Select Word"]
    TAGGER["HighlightWordTagger"]
    SEARCH["TextSearchService"]
    HIGHLIGHT["Highlight All Matches"]
    
    SELECT --> TAGGER
    TAGGER --> SEARCH
    SEARCH --> HIGHLIGHT
```

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs:33-73]()

### Brace Matching

AsmDude provides brace matching to help visualize matching pairs of brackets, parentheses, and braces:

```mermaid
flowchart LR
    CARET["Caret Position"]
    TAGGER["BraceMatchingTagger"]
    HIGHLIGHT["Highlight Matching Pair"]
    
    CARET --> TAGGER
    TAGGER --> HIGHLIGHT
```

Sources: [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs:36-57]()

### Code Folding

The code folding feature allows collapsing sections of assembly code:

```mermaid
flowchart TD
    BUFFER["Text Buffer"]
    TAGGER["CodeFoldingTagger"]
    REGIONS["Create Folding Regions"]
    
    BUFFER --> TAGGER
    TAGGER --> REGIONS
    
    TOKENS["AsmTokenTag Aggregator"] --> TAGGER
```

Sources: [VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs:36-59]()

### Error Detection

AsmDude performs static analysis to detect potential errors in assembly code:

```mermaid
flowchart TD
    BUFFER["Text Buffer"]
    TAGGER["SquigglesTagger"]
    ANALYSIS["Static Analysis"]
    SQUIGGLES["Display Error Squiggles"]
    
    BUFFER --> TAGGER
    TAGGER --> ANALYSIS
    ANALYSIS --> SQUIGGLES
    
    LABELGRAPH["Label Graph"] --> TAGGER
    ASMSIM["AsmSimulator"] --> TAGGER
```

Sources: [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTaggerProvider.cs:35-60]()

## Assembly Documentation

AsmDude includes an embedded documentation system that provides information about assembly instructions:

```mermaid
flowchart TD
    DOC["AsmDoc System"]
    KEY["Ctrl+F1 Key Press"]
    PROCESS["AsmDocKeyProcessor"]
    DISPLAY["Show Documentation"]
    
    KEY --> PROCESS
    PROCESS --> DISPLAY
    
    DATABASE["Instruction Database"] --> DISPLAY
```

Sources: [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocKeyProcessorProvider.cs:29-46]()

## Integration with Other AsmDude Components

The VSIX extension is built on top of two core libraries:

1. **AsmTools Library** - Provides the fundamental parsing and analysis capabilities
2. **AsmSim Library** - Implements simulation and advanced code analysis

```mermaid
flowchart TD
    VSIX["AsmDude VSIX"]
    ASMTOOLS["AsmTools Library"]
    ASMSIM["AsmSim Library"]
    
    VSIX --> ASMTOOLS
    VSIX --> ASMSIM
    
    subgraph "VSIX Features"
        SYNTAX["Syntax Highlighting"]
        COMPLETION["Code Completion"]
        QUICKINFO["Quick Info"]
        FOLDING["Code Folding"]
        ERRORS["Error Detection"]
    end
    
    ASMTOOLS --> SYNTAX
    ASMTOOLS --> COMPLETION
    ASMTOOLS --> QUICKINFO
    ASMTOOLS --> FOLDING
    
    ASMSIM --> COMPLETION
    ASMSIM --> QUICKINFO
    ASMSIM --> ERRORS
```

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:308-315](), [VS/CSHARP/asm-dude-vsix/Tools/AsmSimulator.cs]()

## Project Structure

The AsmDude VSIX project is organized into several logical modules:

| Module | Description | Key Files |
|--------|-------------|-----------|
| Core Package | Main extension definition | AsmDudePackage.cs |
| Syntax Highlighting | Colorization of assembly syntax | AsmTaggerProvider.cs, AsmTokenTaggerProvider.cs |
| Code Completion | IntelliSense suggestions | CodeCompletionSource.cs, CodeCompletionSourceProvider.cs |
| Quick Info | Tooltips and information display | AsmQuickInfoSource.cs, AsmQuickInfoController.cs |
| Code Folding | Collapsible code regions | CodeFoldingTagger.cs, CodeFoldingTaggerProvider.cs |
| Error Detection | Inline error identification | SquigglesTagger.cs, SquigglesTaggerProvider.cs |
| Documentation | Instruction information | AsmDocKeyProcessor.cs, AsmDocKeyProcessorProvider.cs |
| Word Highlighting | Highlight word occurrences | HighlightWordTagger.cs, HighlightWordTaggerProvider.cs |
| Brace Matching | Matching bracket highlighting | BraceMatchingTagger.cs, BraceMatchingTaggerProvider.cs |
| Configuration | User settings and options | AsmDudeOptionsPage.cs |

Sources: [VS/CSHARP/asm-dude-vsix/asm-dude-vsix.csproj:170-296]()

## Extension Configuration

The extension has a dedicated options page that allows users to configure various aspects of its behavior:

```mermaid
flowchart TD
    OPTIONS["AsmDudeOptionsPage"]
    UI["AsmDudeOptionPageUI"]
    SETTINGS["Settings Storage"]
    
    OPTIONS --- UI
    OPTIONS --- SETTINGS
    
    subgraph "Configuration Categories"
        SYNTAX["Syntax Highlighting"]
        FOLDING["Code Folding"]
        COMPLETION["Code Completion"]
        ASMDOC["Assembly Documentation"]
    end
    
    UI --- SYNTAX
    UI --- FOLDING
    UI --- COMPLETION
    UI --- ASMDOC
```

Sources: [VS/CSHARP/asm-dude-vsix/AsmDudePackage.cs:41](), [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs](), [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs]()

## Extension Registration

AsmDude is registered within Visual Studio using the standard VSIX manifest structure. It targets Visual Studio versions 15.0 (VS 2017) through 17.0 (VS 2022).

Sources: [VS/CSHARP/asm-dude-vsix/source.extension.vsixmanifest:14-34]()

---

# Page: Syntax Highlighting

# Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocKeyProcessorProvider.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocKeyProcessorProvider.cs)
- [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSourceProvider.cs](VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSourceProvider.cs)
- [VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTokenTagProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTokenTagProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmDisassemblyTokenTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmDisassemblyTokenTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttDisassemblyTokenTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttDisassemblyTokenTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttTokenTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttTokenTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs)

</details>



This document explains the syntax highlighting system in AsmDude, which provides color-coded visualization of assembly language code within Visual Studio. The system distinguishes different elements like mnemonics, registers, labels, directives, and comments to improve code readability and comprehension.

For information about editor enhancements like word highlighting and brace matching, see [Editor Enhancements](#2.3). For intellisense features, see [IntelliSense Features](#2.2).

## System Overview

The syntax highlighting system in AsmDude uses Visual Studio's tagging mechanism to identify and colorize different elements in assembly code. The system supports multiple assembly dialects including MASM, NASM with Intel syntax, and NASM with AT&T syntax.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Syntax Highlighting System"
        TSP["AsmTokenTagProvider"]
        ATT["AsmTaggerProvider"]
        TKMT["MasmTokenTagger"]
        TKNI["NasmIntelTokenTagger"]
        TKNA["NasmAttTokenTagger"]
        TKDM["MasmDisassemblyTokenTagger"]
        TKDA["NasmAttDisassemblyTokenTagger"]
        AC["AsmClassifier"]
    end

    TSP --> |"Creates"| TKMT
    TSP --> |"Creates"| TKNI
    TSP --> |"Creates"| TKNA
    
    DTTP["AsmDisassemblyTokenTagProvider"] --> |"Creates"| TKDM
    DTTP["AsmDisassemblyTokenTagProvider"] --> |"Creates"| TKDA

    TKMT --> |"Produces"| TT["AsmTokenTag"]
    TKNI --> |"Produces"| TT
    TKNA --> |"Produces"| TT
    TKDM --> |"Produces"| TT
    TKDA --> |"Produces"| TT

    ATT --> |"Creates"| AC
    TT --> |"Consumed by"| AC
    AC --> |"Produces"| CT["ClassificationTag"]
    
    CT --> |"Applied in"| VS["Visual Studio Editor"]
    
    AST["AsmSourceTools"] --> |"Used by"| TKMT
    AST --> |"Used by"| TKNI
    AST --> |"Used by"| TKNA
    
    RT["RegisterTools"] --> |"Used by"| TKMT
    RT --> |"Used by"| TKNI
    RT --> |"Used by"| TKNA
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs:33-76](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs:35-54](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs:94-119]()

## Token Tagging System

The token tagging system is responsible for parsing assembly code and identifying different code elements. Token taggers analyze the text and apply appropriate tags to different elements based on their type.

### Token Types

AsmDude defines various token types to classify different elements in assembly code:

| Token Type | Description |
|------------|-------------|
| Mnemonic | Assembly instructions (e.g., MOV, ADD, XOR) |
| MnemonicOff | Deprecated/disabled instructions |
| Register | CPU registers (e.g., RAX, EBX, R10) |
| Remark | Comments in the code |
| Directive | Assembly directives (e.g., PROC, LABEL, INCLUDE) |
| Constant | Numeric or string constants |
| Jump | Jump instructions (e.g., JMP, CALL, JNE) |
| Label | References to code labels |
| LabelDef | Label definitions |
| Misc | Miscellaneous elements |
| UserDefined1/2/3 | User-defined token types |

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:39-53](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs:39-51]()

### Token Taggers

Each assembly dialect has its own token tagger implementation:

```mermaid
classDiagram
    class ITagger~AsmTokenTag~ {
        <<interface>>
        +GetTags(NormalizedSnapshotSpanCollection) IEnumerable~ITagSpan~AsmTokenTag~~
    }
    
    class MasmTokenTagger {
        -ITextBuffer buffer_
        -AsmDudeTools asmDudeTools_
        -AsmTokenTag mnemonic_
        -AsmTokenTag register_
        -AsmTokenTag remark_
        -AsmTokenTag directive_
        +GetTags(NormalizedSnapshotSpanCollection) IEnumerable~ITagSpan~AsmTokenTag~~
    }
    
    class NasmIntelTokenTagger {
        -ITextBuffer buffer_
        -AsmDudeTools asmDudeTools_
        -AsmTokenTag mnemonic_
        -AsmTokenTag register_
        -AsmTokenTag remark_
        -AsmTokenTag directive_
        +GetTags(NormalizedSnapshotSpanCollection) IEnumerable~ITagSpan~AsmTokenTag~~
    }
    
    class NasmAttTokenTagger {
        -ITextBuffer buffer_
        -AsmDudeTools asmDudeTools_
        -AsmTokenTag mnemonic_
        -AsmTokenTag register_
        -AsmTokenTag remark_
        -AsmTokenTag directive_
        +GetTags(NormalizedSnapshotSpanCollection) IEnumerable~ITagSpan~AsmTokenTag~~
    }
    
    ITagger~AsmTokenTag~ <|.. MasmTokenTagger
    ITagger~AsmTokenTag~ <|.. NasmIntelTokenTagger
    ITagger~AsmTokenTag~ <|.. NasmAttTokenTagger
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:34-613](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs:34-457](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttTokenTagger.cs:34-466]()

## Token Tagging Process

The token tagging process analyzes assembly code and applies the appropriate tags to different code elements. Here's how it works:

1. Text is processed line by line
2. Each line is split into keywords/tokens
3. Each token is analyzed to determine its type (mnemonic, register, label, etc.)
4. For each identified token, an appropriate tag is created and applied
5. Special processing is done for context-dependent tokens (e.g., labels, jump targets)

```mermaid
flowchart TD
    IB["Input Buffer"] --> |"Process"| LL["Line by Line"]
    LL --> |"Split into"| TK["Keywords/Tokens"]
    TK --> |"Analyze"| TTD["Token Type Determination"]
    
    TTD --> |"Is remark?"| RM["Apply Remark Tag"]
    TTD --> |"Is label def?"| LD["Apply Label Tag"]
    TTD --> |"Is mnemonic?"| MN["Apply Mnemonic Tag"]
    TTD --> |"Is register?"| RG["Apply Register Tag"]
    TTD --> |"Is jump?"| JP["Apply Jump Tag"]
    TTD --> |"Is directive?"| DR["Apply Directive Tag"]
    TTD --> |"Is constant?"| CN["Apply Constant Tag"]
    TTD --> |"Unknown"| UN["Apply Unknown Tag"]
    
    RM --> CT["Collect Tags"]
    LD --> CT
    MN --> CT
    RG --> CT
    JP --> CT
    DR --> CT
    CN --> CT
    UN --> CT
    
    CT --> |"Return"| RT["Tag Collection"]
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:83-332](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs:79-277]()

### Key Implementation Details

The token tagging process includes several important steps:

1. **Line Splitting**: The `AsmSourceTools.SplitIntoKeywordPos` method splits each line into tokens and identifies label definitions.

2. **Token Type Identification**: Each token is analyzed to determine its type:
   - The `AsmDudeTools.Get_Token_Type_Intel` or `Get_Token_Type_Att` methods identify tokens based on dialect
   - Tokens are checked against lists of mnemonics, registers, directives, etc.
   - Context is used to identify tokens that could have multiple meanings

3. **Context-Aware Processing**: Some tokens require context to be properly identified:
   - Labels are associated with their procedures
   - Jump instructions have their targets identified
   - Local labels (starting with a dot) are associated with their parent labels

4. **Special Token Processing**:
   - For jump instructions, the target is also tagged
   - For directive-like constructs (e.g., "PROC", "ENDP"), procedure boundaries are identified
   - For constants, numeric values and strings are recognized

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:574-611](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs:350-455]()

## Dialect Detection and Tagger Selection

AsmDude supports multiple assembly dialects and automatically detects which one is being used. The `AsmTokenTagProvider` class is responsible for creating the appropriate tagger based on the detected dialect.

```mermaid
flowchart TD
    ATP["AsmTokenTagProvider"] --> |"Check for auto-detect"| AD["Auto Detect?"]
    
    AD -->|"Yes"| GS["Guess Syntax"]
    AD -->|"No"| CS["Check Selected Assembler"]
    
    GS --> |"Analyze file"| HM["Has MASM syntax?"]
    GS --> |"Analyze file"| HI["Has Intel syntax?"]
    
    HM -->|"Yes"| MT["Create MasmTokenTagger"]
    HM -->|"No"| HI2["Has Intel syntax?"]
    
    HI2 -->|"Yes"| NIT["Create NasmIntelTokenTagger"]
    HI2 -->|"No"| NAT["Create NasmAttTokenTagger"]
    
    CS -->|"MASM"| MT
    CS -->|"NASM_INTEL"| NIT
    CS -->|"NASM_ATT"| NAT
    
    MT --> RT["Return Tagger"]
    NIT --> RT
    NAT --> RT
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTaggerProvider.cs:40-74]()

The dialect detection process involves:

1. Checking if auto-detection is enabled in the settings
2. If enabled, analyzing a sample of the code to guess the dialect:
   - Checking for MASM-specific syntax patterns
   - Checking for Intel-style operand ordering
   - Falling back to AT&T syntax if neither is detected
3. If auto-detection is disabled, using the dialect selected in the settings

## Visual Classification

After tokens are tagged, the AsmClassifier converts token tags into Visual Studio classification tags, which are then used to apply appropriate styling (colors, fonts, etc.) to the code in the editor.

The classification process:

1. The `AsmTaggerProvider` creates an `AsmClassifier` instance
2. The `AsmClassifier` aggregates token tags from the token taggers
3. For each token tag, the classifier creates a corresponding classification tag
4. The classification tags are applied to the text in the Visual Studio editor

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTaggerProvider.cs:32-54]()

## Disassembly Window Support

AsmDude also provides syntax highlighting for the disassembly window in Visual Studio. This is implemented with specialized token taggers:

- `MasmDisassemblyTokenTagger`: For MASM-style disassembly
- `NasmAttDisassemblyTokenTagger`: For AT&T-style disassembly

These taggers include additional logic to handle disassembly-specific formatting and to distinguish between actual assembly code and source code lines mixed in the disassembly view.

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmDisassemblyTokenTagger.cs:34-312](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmAttDisassemblyTokenTagger.cs:34-296](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmDisassemblyTaggerProvider.cs:94-119]()

## Integration with Other AsmDude Features

The syntax highlighting system integrates with other AsmDude features:

1. **Code Folding**: Uses token tags to identify foldable regions like procedures
2. **Code Completion**: Uses token information to provide appropriate suggestions
3. **Quick Info**: Uses token type and position to show relevant information
4. **Brace Matching**: Uses token information to find matching braces
5. **Error Detection**: Uses token tagging to identify potential errors in code

This integration creates a cohesive development experience where all features work together based on a common understanding of the code structure.

Sources: [VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTaggerProvider.cs:33-60](), [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTaggerProvider.cs:33-74](), [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTaggerProvider.cs:31-57]()

## Performance Considerations

The syntax highlighting system includes performance monitoring to ensure it doesn't slow down the editor. Each token tagger includes timing code to measure the processing time and warn if it exceeds acceptable thresholds.

```mermaid
flowchart LR
    ST["Start Timer"] --> TP["Process Tokens"]
    TP --> ET["End Timer"]
    ET --> CD["Check Duration"]
    CD -->|"Duration > Threshold"| WL["Log Warning"]
    CD -->|"Duration ≤ Threshold"| EX["Continue"]
```

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:83-85](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/MasmTokenTagger.cs:331](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/NasmIntelTokenTagger.cs:81-277]()

---

# Page: IntelliSense Features

# IntelliSense Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocMouseHandler.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocMouseHandler.cs)
- [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionCommandFilter.cs](VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionCommandFilter.cs)
- [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs](VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs)
- [VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTagger.cs](VS/CSHARP/asm-dude-vsix/CodeFolding/CodeFoldingTagger.cs)
- [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs](VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmParameter.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmParameter.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignature.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignature.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureElement.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureElement.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureEnum.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureEnum.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpCommandFilter.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpCommandFilter.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpCommandProvider.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpCommandProvider.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs)
- [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSourceProvider.cs](VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSourceProvider.cs)
- [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs](VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/AsmDudeTools.cs](VS/CSHARP/asm-dude-vsix/Tools/AsmDudeTools.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/AsmDudeToolsStatic.cs](VS/CSHARP/asm-dude-vsix/Tools/AsmDudeToolsStatic.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/AsmSimulator.cs](VS/CSHARP/asm-dude-vsix/Tools/AsmSimulator.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs](VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/MnemonicStore.cs](VS/CSHARP/asm-dude-vsix/Tools/MnemonicStore.cs)
- [VS/CSHARP/asm-dude-vsix/Tools/PerformanceStore.cs](VS/CSHARP/asm-dude-vsix/Tools/PerformanceStore.cs)

</details>



This document covers the various IntelliSense features provided by AsmDude to assist developers writing assembly language code. These features make assembly programming more productive by providing contextual assistance directly in the editor.

For information about syntax highlighting, see [Syntax Highlighting](#2.1). For information about code folding and other editor enhancements, see [Editor Enhancements](#2.3).

## Core IntelliSense Components

AsmDude provides four main IntelliSense features, all integrated with the Visual Studio editor:

```mermaid
graph TD
    VS["Visual Studio Editor Interface"] --- VSEXT["AsmDude VSIX Extension"]
    
    subgraph "IntelliSense Features"
        CC["CodeCompletionSource"]
        QI["AsmQuickInfoSource"]
        SH["AsmSignatureHelpSource"]
        ES["SquigglesTagger"]
    end
    
    VSEXT --> CC
    VSEXT --> QI
    VSEXT --> SH
    VSEXT --> ES
    
    subgraph "Supporting Components"
        AT["AsmDudeTools"]
        LG["LabelGraph"]
        AS["AsmSimulator"]
        TK["AsmTokenTag"]
    end
    
    CC --> AT
    CC --> LG
    CC --> AS
    
    QI --> AT
    QI --> AS
    QI --> TK
    
    SH --> AT
    
    ES --> LG
    ES --> AS
    ES --> TK
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class CC,QI,SH,ES primary;
```

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs](), [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs](), [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs](), [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs]()

## Code Completion

Code completion suggests relevant assembly language constructs as you type, including mnemonics, registers, labels, and directives based on the current context.

### How Code Completion Works

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Visual Studio Editor"
    participant Filter as "CodeCompletionCommandFilter"
    participant Source as "CodeCompletionSource"
    participant AsmTools as "AsmDudeTools"
    participant LabelGraph
    participant AsmSim as "AsmSimulator"
    
    User->>Editor: Types text
    Editor->>Filter: KeyPress event
    Filter->>Filter: StartSession()
    Filter->>Source: AugmentCompletionSession()
    Source->>AsmTools: Get_Allowed_Mnemonics()
    Source->>AsmTools: Get_Allowed_Registers()
    Source->>LabelGraph: Label_Completions()
    opt If AsmSim enabled
        Source->>AsmSim: Get_Register_Value()
    end
    Source-->>Editor: Display completion list
    User->>Editor: Selects item
    Editor->>Filter: Complete()
    Filter->>Editor: Insert selected completion
```

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs:48-74](), [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionCommandFilter.cs:34-62]()

### Context-Aware Completions

The `CodeCompletionSource` class provides different types of completions based on the current context:

1. **Mnemonic context**: After typing a mnemonic, it suggests appropriate operands
2. **Jump instruction context**: After typing a jump instruction, it suggests labels
3. **General context**: When no specific context is detected, it suggests mnemonics, directives, and other keywords

```csharp
// After a jump mnemonic, suggest labels
if (AsmSourceTools.IsJump(AsmSourceTools.ParseMnemonic(previousKeyword_upcase, true)))
{
    IEnumerable<Completion> completions = this.Label_Completions(useCapitals, true);
    // ...
}
```

The system also filters completions based on the architectures enabled in the settings.

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs:180-222]()

### Register Value Display

When the AsmSimulator is enabled, code completion can show register values:

```csharp
if (use_AsmSim_In_Code_Completion && this.asmSimulator_.Tools.StateConfig.IsRegOn(RegisterTools.Get64BitsRegister(regName)))
{
    (string value, bool bussy) = this.asmSimulator_.Get_Register_Value(regName, lineNumber, true, false, false, AsmSourceTools.ParseNumeration(Settings.Default.AsmSim_Show_Register_In_Code_Completion_Numeration, false));
    if (!bussy)
    {
        additionalInfo = value;
        // ...
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs:247-254]()

### Configuration Options

Code completion behavior can be configured through the AsmDude settings:

| Setting | Description |
|---------|-------------|
| `CodeCompletion_On` | Enables/disables code completion |
| `AsmSim_Show_Register_In_Code_Completion` | Enables/disables register value display in completion items |
| `AsmSim_Show_Register_In_Code_Completion_Numeration` | Format for displaying register values (hex, decimal, etc.) |

Sources: [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs:77-81](), [VS/CSHARP/asm-dude-vsix/CodeCompletion/CodeCompletionSource.cs:236]()

## Quick Info (Tooltips)

Quick Info provides informative tooltips when hovering over assembly elements, showing descriptions, performance data, and other contextual information.

### Quick Info Information Flow

```mermaid
graph TD
    HOVER["User Hovers Over Element"] --> SESSION["IAsyncQuickInfoSession"]
    SESSION --> AQI["AsmQuickInfoSource"]
    AQI --> TOKEN["GetAsmTokenTag()"]
    TOKEN --> TYPE["Determine Token Type"]
    
    TYPE --> MNEM["Mnemonic"]
    TYPE --> REG["Register"]
    TYPE --> LAB["Label"]
    TYPE --> CONST["Constant"]
    TYPE --> OTHER["Other Elements"]
    
    MNEM --> MDESC["Get Mnemonic Description"]
    MNEM --> PERF["Get Performance Data"]
    REG --> RDESC["Get Register Description"]
    REG --> RVAL["Get Register Value"]
    LAB --> LDEF["Get Label Definition"]
    CONST --> CEVAL["Evaluate Constant"]
    
    MDESC --> CONTENT["Create Content Element"]
    PERF --> CONTENT
    RDESC --> CONTENT
    RVAL --> CONTENT
    LDEF --> CONTENT
    CEVAL --> CONTENT
    OTHER --> CONTENT
    
    CONTENT --> QTIP["Display QuickInfo Tooltip"]
```

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:89-117](), [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:124-465]()

### Token Type Detection

The `AsmQuickInfoSource` class uses the `AsmTokenTag` system to identify the type of element under the cursor and provide appropriate information:

```csharp
(AsmTokenTag tag, SnapshotSpan? keywordSpan) = AsmDudeToolsStatic.GetAsmTokenTag(this.aggregator_, triggerPoint.Value);
if (keywordSpan.HasValue)
{
    SnapshotSpan tagSpan = keywordSpan.Value;
    string keyword = tagSpan.GetText();
    string keyword_upcase = keyword.ToUpperInvariant();
    
    switch (tag.Type)
    {
        case AsmTokenType.Mnemonic:
        case AsmTokenType.Register:
        case AsmTokenType.Label:
        // ...
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:141-152]()

### Performance Information

For mnemonics, Quick Info can display detailed performance information for different CPU microarchitectures:

```csharp
if (AsmDude.Settings.Default.PerformanceInfo_On)
{
    // ...
    foreach (PerformanceItem item in this.asmDudeTools_.Performance_Store.GetPerformance(mnemonic, selectedMicroarchitures))
    {
        string msg = string.Format(
            AsmDudeToolsStatic.CultureUI,
            format,
            item.microArch_ + " ",
            item.instr_ + " " + item.args_ + " ",
            item.mu_Ops_Fused_ + " ",
            item.mu_Ops_Merged_ + " ",
            item.mu_Ops_Port_ + " ",
            item.latency_ + " ",
            item.throughput_ + " ",
            item.remark_);
    }
    // ...
}
```

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:239-284]()

### Register Value Display

When the AsmSimulator is enabled, Quick Info shows register values:

```csharp
if (use_AsmSim_In_Code_Completion && this.asmSimulator_.Tools.StateConfig.IsRegOn(RegisterTools.Get64BitsRegister(regName)))
{
    (string value, bool bussy) = this.asmSimulator_.Get_Register_Value(regName, lineNumber, true, false, false, AsmSourceTools.ParseNumeration(Settings.Default.AsmSim_Show_Register_In_Code_Completion_Numeration, false));
    if (!bussy)
    {
        additionalInfo = value;
        // ...
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:603-604]()

### Configuration Options

Quick Info behavior can be configured through AsmDude settings:

| Setting | Description |
|---------|-------------|
| `PerformanceInfo_On` | Enables/disables performance information display |
| `MaxNumberOfCharsInToolTips` | Maximum number of characters in tooltips |
| `AsmSim_Show_Register_Values` | Enables/disables register value display in tooltips |

Sources: [VS/CSHARP/asm-dude-vsix/QuickInfo/AsmQuickInfoSource.cs:239]()

## Signature Help

Signature Help provides assistance with instruction formats, showing possible operand combinations for assembly instructions.

### Signature Help Architecture

```mermaid
graph TD
    USER["User Types Comma"] --> FILTER["AsmSignatureHelpCommandFilter"]
    FILTER --> BROKER["ISignatureHelpBroker"]
    BROKER --> SESSION["ISignatureHelpSession"]
    SESSION --> SOURCE["AsmSignatureHelpSource"]
    SOURCE --> STORE["MnemonicStore"]
    
    STORE --> SIGS["Get AsmSignatureElements"]
    SIGS --> CONSTRAIN["Constrain_Signatures()"]
    CONSTRAIN --> CREATE["Create_Signature()"]
    CREATE --> DISPLAY["Display Signature Help"]
    
    subgraph "AsmSignatureElement Components"
        MNEM["mnemonic_: Mnemonic"]
        OPS["operands_: List<List<AsmSignatureEnum>>"]
        ARCH["arch_: List<Arch>"]
        DOC["doc_: string"]
    end
    
    STORE --- MNEM
```

Sources: [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs:97-134](), [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureElement.cs:32-85]()

### Signature Filtering

When signature help is triggered, the system filters the available signatures based on:

1. **Current operands**: Matches signatures that accept the operands already provided
2. **Architecture settings**: Only shows signatures applicable to the enabled processor architectures

```csharp
public static IEnumerable<AsmSignatureElement> Constrain_Signatures(
        IEnumerable<AsmSignatureElement> data,
        IList<Operand> operands,
        ISet<Arch> selectedArchitectures)
{
    foreach (AsmSignatureElement asmSignatureElement in data)
    {
        bool allowed = true;

        // Constrain on architecture
        if (!asmSignatureElement.Is_Allowed(selectedArchitectures))
        {
            allowed = false;
        }

        // Constrain on operands
        if (allowed && operands != null && operands.Count > 0)
        {
            for (int i = 0; i < operands.Count; ++i)
            {
                if (operand != null && !asmSignatureElement.Is_Allowed(operand, i))
                {
                    allowed = false;
                    break;
                }
            }
        }

        if (allowed)
        {
            yield return asmSignatureElement;
        }
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs:52-95]()

### Signature Representation

Each signature is represented by the `AsmSignatureElement` class, which contains:

- The mnemonic (instruction)
- Lists of possible operand types at each position
- Architectural constraints
- Documentation

```csharp
public class AsmSignatureElement
{
    private readonly Mnemonic mnemonic_;
    private readonly IList<IList<AsmSignatureEnum>> operands_;
    private readonly IList<Arch> arch_;
    // ...
}
```

Sources: [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureElement.cs:32-44]()

### Configuration Options

Signature Help can be configured through AsmDude settings:

| Setting | Description |
|---------|-------------|
| `SignatureHelp_On` | Enables/disables signature help |

Sources: [VS/CSHARP/asm-dude-vsix/SignatureHelp/AsmSignatureHelpSource.cs:102-105]()

## Error Detection (Squiggles)

The error detection system identifies issues in assembly code and marks them with squiggles in the editor.

### Error Detection Architecture

```mermaid
graph TD
    SOURCE["Assembly Source Code"] --> TOKENS["AsmTokenTagger"]
    TOKENS --> LG["LabelGraph"]
    TOKENS --> ASIM["AsmSimulator"]
    
    LG --> DETECT["Error Detection Logic"]
    ASIM --> DETECT
    
    DETECT --> ST["SquigglesTagger"]
    
    subgraph "Error Types"
        UL["Undefined Labels"]
        CL["Clashing Labels"]
        UI["Undefined Includes"]
        SE["Syntax Errors"]
        UOU["Usage of Undefined"]
        RI["Redundant Instructions"]
        URI["Unreachable Instructions"]
    end
    
    LG --- UL
    LG --- CL
    LG --- UI
    
    ASIM --- SE
    ASIM --- UOU
    ASIM --- RI
    ASIM --- URI
    
    ST --> VS["Visual Studio Editor"]
    ST --> EL["Error List"]
```

Sources: [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs:41-96](), [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:38-118]()

### Label Analysis

The `LabelGraph` class analyzes label usage and detects issues:

1. **Undefined labels**: Labels that are used but not defined
2. **Clashing labels**: Multiple definitions of the same label
3. **Undefined includes**: Included files that cannot be found

```csharp
public IEnumerable<(uint key, string value)> Undefined_Labels
{
    get
    {
        AssemblerEnum usedAssember = AsmDudeToolsStatic.Used_Assembler;
        SortedDictionary<uint, string> result = new SortedDictionary<uint, string>();
        lock (this.updateLock_)
        {
            foreach (KeyValuePair<string, IList<uint>> entry in this.usedAt_)
            {
                string full_Qualified_Label = entry.Key;
                if (this.defAt_.ContainsKey(full_Qualified_Label))
                {
                    continue;
                }
                // Check variations of the label...
                // Add to results if not found
            }
        }
        // Return results
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:199-246]()

### Simulator-Based Error Detection

The `AsmSimulator` class performs static and dynamic analysis to detect issues:

1. **Syntax errors**: Invalid instruction formats
2. **Usage of undefined**: Using registers or memory that hasn't been initialized
3. **Redundant instructions**: Instructions that have no effect
4. **Unreachable instructions**: Code that will never execute

```csharp
private void PreCalculate_LOCAL()
{
    bool update_Syntax_Error = Settings.Default.AsmSim_On && (Settings.Default.AsmSim_Show_Syntax_Errors || Settings.Default.AsmSim_Decorate_Syntax_Errors);
    bool decorate_Not_Implemented = Settings.Default.AsmSim_On && Settings.Default.AsmSim_Decorate_Unimplemented;
    bool update_Usage_Undefined = Settings.Default.AsmSim_On && (Settings.Default.AsmSim_Show_Usage_Of_Undefined || Settings.Default.AsmSim_Decorate_Usage_Of_Undefined);
    bool update_Redundant_Instruction = Settings.Default.AsmSim_On && (Settings.Default.AsmSim_Show_Redundant_Instructions || Settings.Default.AsmSim_Decorate_Redundant_Instructions);
    bool update_Unreachable_Instruction = Settings.Default.AsmSim_On && Settings.Default.AsmSim_Decorate_Unreachable_Instructions;
    // ...
}
```

Sources: [VS/CSHARP/asm-dude-vsix/Tools/AsmSimulator.cs:378-387]()

### Squiggle Visualization

The `SquigglesTagger` class marks errors with squiggles in the editor:

```csharp
public IEnumerable<ITagSpan<IErrorTag>> GetTags(NormalizedSnapshotSpanCollection spans)
{
    // ...
    foreach (IMappingTagSpan<AsmTokenTag> asmTokenTag in this.aggregator_.GetTags(spans))
    {
        SnapshotSpan tagSpan = asmTokenTag.Span.GetSpans(this.sourceBuffer_)[0];
        
        switch (asmTokenTag.Tag.Type)
        {
            case AsmTokenType.Label:
                if (decorate_Undefined_Labels)
                {
                    // Check if label is undefined
                    // If so, yield an error tag
                }
                break;
            // Handle other token types...
        }
    }
}
```

Sources: [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs:96-264]()

### Configuration Options

Error detection can be configured through AsmDude settings:

| Setting | Description |
|---------|-------------|
| `IntelliSense_Label_Analysis_On` | Enables/disables label analysis |
| `IntelliSense_Decorate_Undefined_Labels` | Enables/disables decoration of undefined labels |
| `IntelliSense_Decorate_Clashing_Labels` | Enables/disables decoration of clashing labels |
| `AsmSim_On` | Enables/disables the assembly simulator for error detection |
| `AsmSim_Decorate_Syntax_Errors` | Enables/disables decoration of syntax errors |
| `AsmSim_Decorate_Usage_Of_Undefined` | Enables/disables decoration of usage of undefined values |
| `AsmSim_Decorate_Redundant_Instructions` | Enables/disables decoration of redundant instructions |

Sources: [VS/CSHARP/asm-dude-vsix/Squiggles/SquigglesTagger.cs:114-127](), [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:109]()

## Performance Considerations

The IntelliSense features include performance safeguards to prevent slowdowns when working with large files:

1. **File size limits**: Features automatically disable for very large files
   ```csharp
   if (buffer.CurrentSnapshot.LineCount >= AsmDudeToolsStatic.MaxFileLines)
   {
       this.enabled_ = false;
       AsmDudeToolsStatic.Output_WARNING("...switching off code folding");
   }
   ```

2. **Asynchronous processing**: Many operations run asynchronously to avoid blocking the UI
   ```csharp
   this.delay_ = new Delay(AsmDudePackage.MsSleepBeforeAsyncExecution, 100, AsmDudeTools.Instance.Thread_Pool);
   ```

3. **Cancellation**: Long-running operations can be cancelled when new changes occur
   ```csharp
   if ((this.thread_Result_ != null) && !this.thread_Result_.IsCompleted && !this.thread_Result_.IsCanceled)
   {
       this.thread_Result_.Cancel();
   }
   ```

Sources: [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:111-114](), [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:107](), [VS/CSHARP/asm-dude-vsix/Tools/LabelGraph.cs:127-129]()

## Related Systems

The IntelliSense features in AsmDude build on several core systems:

1. **AsmDudeTools**: Provides access to mnemonics, registers, and other assembly language information
2. **LabelGraph**: Tracks labels and their usage throughout the codebase
3. **AsmSimulator**: Performs static and dynamic analysis of assembly code

For more details on these systems, see:
- [Assembly Tools Library](#4)
- [Assembly Simulator](#3)

---

# Page: Editor Enhancements

# Editor Enhancements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocMouseHandlerProvider.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocMouseHandlerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTagger.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTagger.cs)
- [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTaggerProvider.cs](VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTaggerProvider.cs)
- [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs](VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs)
- [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs](VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmClassificationDefinition.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmClassificationDefinition.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmClassificationFormat.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmClassificationFormat.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTagger.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTagger.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTag.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTag.cs)
- [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTypes.cs](VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTypes.cs)

</details>



## Overview

This page documents the editor enhancement features provided by AsmDude to improve the assembly code editing experience in Visual Studio. These features enhance code readability and navigation beyond basic syntax highlighting covered in [Syntax Highlighting](#2.1) and IntelliSense features covered in [IntelliSense Features](#2.2).

The editor enhancements include:
- Keyword highlighting
- Brace matching
- Documentation underline and hover functionality

These features work together to provide a richer editing experience when working with assembly language code in Visual Studio.

## Architecture

The editor enhancements in AsmDude are implemented using Visual Studio's tagging architecture, which allows extensions to decorate text in the editor with visual elements without modifying the underlying text.

```mermaid
graph TD
    VS["Visual Studio Editor"] --- TAGAGG["Tag Aggregator"]
    
    subgraph "AsmDude Editor Enhancements"
        HLWORD["Highlight Word System"]
        BRMATCH["Brace Matching System"]
        DOCUND["Documentation Underline System"]
    end
    
    TAGAGG --> HLWORD
    TAGAGG --> BRMATCH
    TAGAGG --> DOCUND
    
    HLWORD --> RENDER["Visual Rendering"]
    BRMATCH --> RENDER
    DOCUND --> RENDER
    
    RENDER --> VS
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class HLWORD,BRMATCH,DOCUND primary;
```

Each editor enhancement feature implements the ITagger interface and provides tags that the Visual Studio rendering system uses to apply visual effects to text in the editor.

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:80-347](), [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs:36-256](), [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTagger.cs:32-99]()

## Keyword Highlighting

The keyword highlighting feature highlights all instances of the word currently under the cursor. This makes it easier to track the usage of registers, constants, and other identifiers throughout your assembly code.

```mermaid
sequenceDiagram
    participant "VS Editor" as VS
    participant "HighlightWordTagger" as HWT
    participant "TextSearchService" as TSS
    
    VS->>HWT: Caret position changed
    HWT->>HWT: UpdateAtCaretPosition()
    HWT->>HWT: Get word at caret
    alt word found
        HWT->>TSS: Find all instances of word
        TSS-->>HWT: Return matching spans
        HWT->>VS: TagsChanged event
        VS->>HWT: GetTags()
        HWT-->>VS: Return tag spans
        VS->>VS: Highlight matching words
    end
```

The `HighlightWordTagger` class implements the highlighting functionality with these key features:

1. **Smart Register Handling**: Recognizes register names and highlights related registers
2. **Constant Value Matching**: Recognizes numeric constants and highlights related representations of the same value
3. **Performance Optimization**: Includes safeguards for large files to prevent performance issues

The highlighting is customizable with user-defined background and border colors through the extension's settings.

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:80-347]()

## Brace Matching

The brace matching feature highlights matching braces, brackets, and parentheses when the cursor is positioned next to one of these characters. This helps with navigating complex nested expressions in assembly code.

```mermaid
graph TD
    subgraph "BraceMatchingTagger"
        START["Cursor positioned near brace"]
        CHECK["Check character at cursor"]
        SEARCH1["Search for matching close brace"]
        SEARCH2["Search for matching open brace"]
        TAG["Create tag spans for both braces"]
        RENDER["Return tags to Visual Studio"]
        
        START --> CHECK
        CHECK --> |"Open brace ({ [ ("| SEARCH1
        CHECK --> |"Close brace }) ]"| SEARCH2
        SEARCH1 --> |"Match found"| TAG
        SEARCH2 --> |"Match found"| TAG
        TAG --> RENDER
    end
```

The `BraceMatchingTagger` class handles the following pairs:
- Parentheses: `(` and `)`
- Square brackets: `[` and `]`
- Curly braces: `{` and `}`

The implementation includes algorithms for finding matching braces both forward and backward in the document, with safeguards to limit search depth to a configurable maximum number of lines.

Sources: [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs:36-256]()

## Documentation Underline and Mouse Handling

AsmDude provides interactive documentation features that underline keywords when a modifier key is pressed (typically Ctrl) and display documentation popups when clicked.

```mermaid
graph TD
    subgraph "Documentation System"
        MOUSE["AsmDocMouseHandler"]
        TAGGER["AsmDocUnderlineTagger"]
        CTRLSTATE["CtrlKeyState"]
        
        CTRLSTATE --> |"Ctrl key pressed"| TAGGER
        TAGGER --> |"Underline keywords"| RENDER["Visual Studio Editor"]
        MOUSE --> |"Handle mouse clicks"| POPUP["Documentation Popup"]
    end
```

The system consists of several components:

1. **AsmDocUnderlineTagger**: Applies underline formatting to keywords when the Ctrl key is pressed
2. **AsmDocMouseHandler**: Handles mouse clicks on underlined keywords to display documentation
3. **CtrlKeyState**: Tracks the state of the Ctrl key to trigger underlining

This feature provides quick access to documentation for assembly instructions, registers, and other language elements without leaving the editor context.

Sources: [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTagger.cs:32-99](), [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocMouseHandlerProvider.cs:31-50](), [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTaggerProvider.cs:32-69]()

## Tagging System Architecture

All editor enhancements are built on Visual Studio's tagging architecture. This system allows extensions to add visual decorations to text without modifying it.

```mermaid
classDiagram
    class ITagger {
        +GetTags(spans) IEnumerable~ITagSpan~
        +TagsChanged EventHandler
    }
    
    class HighlightWordTagger {
        -ITextView view_
        -ITextBuffer sourceBuffer_
        -ITextSearchService textSearchService_
        -ITextStructureNavigator textStructureNavigator_
        +GetTags(spans) IEnumerable~ITagSpan~
        -UpdateAtCaretPosition(caretPosition)
        -Update_Word_Adornments()
    }
    
    class BraceMatchingTagger {
        -ITextView view_
        -ITextBuffer sourceBuffer_
        -Dictionary~char,char~ braceList_
        +GetTags(spans) IEnumerable~ITagSpan~
        -FindMatchingCloseChar()
        -FindMatchingOpenChar()
    }
    
    class AsmDocUnderlineTagger {
        -ITextView textView_
        -IClassificationType classificationType_
        -SnapshotSpan? underlineSpan_
        +GetTags(spans) IEnumerable~ITagSpan~
        +SetUnderlineSpan(span)
    }
    
    ITagger <|-- HighlightWordTagger
    ITagger <|-- BraceMatchingTagger
    ITagger <|-- AsmDocUnderlineTagger
```

Each tagger implements the `ITagger<T>` interface where T is the specific tag type used by that feature:

- `HighlightWordTagger` uses `HighlightWordTag`
- `BraceMatchingTagger` uses `TextMarkerTag`
- `AsmDocUnderlineTagger` uses `ClassificationTag`

The taggers respond to editor events such as caret movement or key presses to update their tags, and Visual Studio renders these tags as visual decorations in the editor.

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:80-347](), [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs:36-256](), [VS/CSHARP/asm-dude-vsix/AsmDoc/AsmDocUnderlineTagger.cs:32-99]()

## Performance Considerations

AsmDude includes several optimizations to ensure the editor enhancements don't impact performance, especially for large files:

1. **File Size Limits**: Enhancement features automatically disable for files larger than a configured threshold (defined by `AsmDudeToolsStatic.MaxFileLines`)

2. **Asynchronous Processing**: Word highlighting uses the thread pool to perform expensive searches in the background

3. **Caching**: Results are cached where possible to prevent redundant processing

4. **Limited Search Scope**: Brace matching limits its search to a configurable number of lines from the current position

These optimizations help maintain a responsive editing experience even when working with large assembly files.

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:111-128](), [VS/CSHARP/asm-dude-vsix/BraceMatching/BraceMatchingTagger.cs:48-65]()

## Configuration

The editor enhancements can be customized through the extension's settings. The primary configuration options include:

| Feature | Configuration Options |
|---------|----------------------|
| Keyword Highlighting | Enable/disable, background color, border color |
| Brace Matching | Maximum search lines |
| Documentation Underlining | Modifier key (typically Ctrl) |

These settings are accessible through the Visual Studio Options dialog under the AsmDude section, and are stored in the `Settings.Default` class referenced throughout the codebase.

Sources: [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:50-58](), [VS/CSHARP/asm-dude-vsix/HighlightWord/HighlightWordTagger.cs:138-146]()

## Integration with Other Features

The editor enhancements integrate with other AsmDude features to provide a comprehensive editing experience:

1. **Syntax Highlighting**: Word highlighting builds on the token classification from the syntax highlighting system

2. **IntelliSense**: Documentation underlines and popups complement the IntelliSense quick info feature

3. **Assembly Simulator**: Register and label highlighting uses information from the assembly simulator for more accurate recognition

By working together with these other systems, the editor enhancements contribute to making assembly code more readable and easier to navigate in Visual Studio.

Sources: [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmTokenTypes.cs:25-32](), [VS/CSHARP/asm-dude-vsix/SyntaxHighlighting/AsmClassificationDefinition.cs:29-100]()

---

# Page: Configuration and Options

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml](VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml)
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs](VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs)
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs](VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs)
- [VS/CSHARP/asm-dude-vsix/Settings.Designer.cs](VS/CSHARP/asm-dude-vsix/Settings.Designer.cs)
- [VS/CSHARP/asm-dude-vsix/Settings.settings](VS/CSHARP/asm-dude-vsix/Settings.settings)
- [VS/CSHARP/asm-dude-vsix/app.config](VS/CSHARP/asm-dude-vsix/app.config)
- [VS/CSHARP/asm-tools-lib/Arch.cs](VS/CSHARP/asm-tools-lib/Arch.cs)

</details>



This page documents the configuration system within AsmDude, explaining the available options and how to customize the extension to suit your workflow. The configuration system allows users to control various aspects of AsmDude's functionality, including syntax highlighting, code folding, IntelliSense features, and assembly simulator settings.

For information about the actual implementation of editor enhancements, see [Editor Enhancements](#2.3).

## Configuration System Overview

AsmDude uses Visual Studio's integrated settings management system to store and retrieve user preferences. The configuration is accessible through the Visual Studio Options dialog and persisted between sessions. All settings are defined in a central location and are exposed through a dedicated options page in Visual Studio.

```mermaid
flowchart TD
    VS["Visual Studio Options Dialog"] --> OPT["AsmDude Options Page"]
    OPT --> UI["AsmDude Options Page UI"]
    UI --> CAT1["Global Settings"]
    UI --> CAT2["Assembly Flavour"]
    UI --> CAT3["Syntax Highlighting"]
    UI --> CAT4["Documentation"]
    UI --> CAT5["Folding"]
    UI --> CAT6["Keyword Highlighting"]
    UI --> CAT7["Performance Info"]
    UI --> CAT8["IntelliSense"]
    UI --> CAT9["Assembly Simulator"]
    UI --> CAT10["Architectures"]
    
    OPT --> SM["Settings Management"]
    SM --> VS_SET["Visual Studio Settings Storage"]
```

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs:42-126]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:6-323]()

## Accessing Configuration Settings

The AsmDude configuration page can be accessed through Visual Studio's Options dialog:

1. In Visual Studio, go to **Tools > Options**
2. Navigate to the **AsmDude** section in the left panel

The options are organized into several categories as shown in the options page UI.

## Configuration Categories

### Global Settings

These settings affect the overall behavior of AsmDude.

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Max File Size | Maximum number of lines in a file before certain performance-intensive features are disabled (Code Folding, Keyword Highlighting, Brace Matching, Label Analysis) | 50,000 |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:9-21]()
- [VS/CSHARP/asm-dude-vsix/app.config:478-480]()

### Assembly Flavour

Controls which assembly language syntax is used for parsing and editing.

```mermaid
graph TD
    subgraph "Assembly Flavour Settings"
        MW["Main Window"] --> |"Options"| AUTO["Auto Detect"]
        MW --> |"Options"| MASM["Intel MASM"]
        MW --> |"Options"| NASM_INTEL["Intel NASM"]
        MW --> |"Options"| NASM_ATT["AT&T NASM"]
        
        DW["Disassembly Window"] --> |"Options"| D_AUTO["Auto Detect"]
        DW --> |"Options"| D_MASM["Intel MASM"]
        DW --> |"Options"| D_ATT["AT&T NASM"]
    end
```

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:22-46]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:173-272]()

### Syntax Highlighting

Controls which elements of assembly code receive syntax highlighting and what colors are used.

| Setting Category | Description |
|------------------|-------------|
| Enable syntax highlighting | Master toggle for syntax highlighting |
| Element Colors | Colors for mnemonics, registers, remarks, directives, constants, jumps, labels, and misc |
| Element Styles | Whether each element type should be displayed in italic |
| User-defined Elements | Three user-defined categories that can be configured in AsmDudeData.xml |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:48-120]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:318-454]()
- [VS/CSHARP/asm-dude-vsix/app.config:10-37]()

### Documentation

Controls settings related to assembly instruction documentation.

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Enable documentation | Enables/disables documentation lookups | True |
| Documentation URL | URL base for documentation | https://github.com/HJLebbink/asm-dude/wiki/ |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:122-136]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:276-287]()
- [VS/CSHARP/asm-dude-vsix/app.config:49-54]()

### Code Folding

Controls how code regions can be collapsed and expanded.

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Enable code folding | Enables/disables code folding | True |
| Default collapsed | Whether folding regions are collapsed by default | True |
| Start tag | The tag that starts a folding region | #region |
| End tag | The tag that ends a folding region | #endregion |

Note: Folding tags should be placed in remarks to avoid assembler errors, e.g., `;#region`

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:138-162]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:290-312]()
- [VS/CSHARP/asm-dude-vsix/app.config:37-45]()

### Keyword Highlighting

Controls highlighting of the currently selected word throughout the document.

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Use background color | Whether to highlight with background color | True |
| Background color | Color used for highlighting backgrounds | Yellow |
| Use border color | Whether to highlight with border color | True |
| Border color | Color used for highlighting borders | Red |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:163-180]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:458-492]()
- [VS/CSHARP/asm-dude-vsix/app.config:55-60]()
- [VS/CSHARP/asm-dude-vsix/app.config:250-273]()

### Latency and Throughput Information

Controls display of CPU-specific performance information in tooltips.

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Enable | Enables/disables performance information | True |
| Default collapsed | Whether performance info is collapsed by default | False |
| CPU Architecture Options | Toggle for each CPU generation (Ivy Bridge, Haswell, Broadwell, Skylake, Skylake-X) | Varies |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:181-206]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:497-553]()
- [VS/CSHARP/asm-dude-vsix/app.config:253-270]()
- [VS/CSHARP/asm-dude-vsix/app.config:425-437]()

### IntelliSense

Controls code completion, signature help, and label analysis features.

| Setting Category | Description | Default Value |
|------------------|-------------|---------------|
| Enable code completion | Controls code completion popups | True |
| Enable signature help | Controls signature help tooltips | True |
| Enable label analysis | Controls label analysis for completion and warnings | True |
| Undefined Labels | Show in error list and/or decorate with squiggles | Both True |
| Clashing Labels | Show in error list and/or decorate with squiggles | Both True |
| Undefined Includes | Show in error list and/or decorate with squiggles | Both True |

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:207-237]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:557-567]()
- [VS/CSHARP/asm-dude-vsix/app.config:46-48]()
- [VS/CSHARP/asm-dude-vsix/app.config:70-81]()
- [VS/CSHARP/asm-dude-vsix/app.config:202-204]()
- [VS/CSHARP/asm-dude-vsix/app.config:247-249]()
- [VS/CSHARP/asm-dude-vsix/app.config:298-300]()

### Assembly Simulator

Controls the experimental assembly code simulator (note: only supported in AsmDude 2.0).

```mermaid
graph TD
    subgraph "Assembly Simulator Settings"
        TOGGLE["Enable Assembly Simulator"] --> CONFIG["Configuration Settings"]
        CONFIG --> PERF["Performance Settings"]
        CONFIG --> DISPLAY["Display Settings"]
        CONFIG --> ERROR["Error Handling"]
        
        PERF --> Z3["Z3 Timeout (ms)"]
        PERF --> THREADS["Worker Threads"]
        PERF --> MODE["64-bit/32-bit Mode"]
        
        DISPLAY --> CC["Show in Code Completion"]
        DISPLAY --> RT["Show in Register Tooltips"]
        DISPLAY --> IT["Show in Instruction Tooltips"]
        DISPLAY --> NUM["Number Format (HEX/BIN/DEC/OCT)"]
        
        ERROR --> SYNTAX["Syntax Errors"]
        ERROR --> UNDEF["Usage of Undefined"]
        ERROR --> REDUND["Redundant Instructions"]
        ERROR --> UNREACH["Unreachable Instructions"]
        ERROR --> REG["Known Registers"]
        ERROR --> UNIMPL["Unimplemented Instructions"]
        ERROR --> PRAGMA["Pragma Assume Tag"]
    end
```

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:240-322]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml.cs:139-161]()
- [VS/CSHARP/asm-dude-vsix/app.config:274-297]()
- [VS/CSHARP/asm-dude-vsix/app.config:316-402]()

### Architectures

Controls which CPU instruction set architectures are enabled for code completion and signature help. This is organized into groups:

1. **Processors** - 8086, 186, 286, 386, 486, PENT, P6
2. **SIMD** - MMX, SSE, SSE2, SSE3, SSSE3, SSE4.1, SSE4.2, AVX, AVX2, etc.
3. **AVX512** - Various AVX512 extensions
4. **Miscellaneous** - Additional instruction set extensions (BMI, FMA, etc.)

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionPageUI.xaml:324-564]()
- [VS/CSHARP/asm-tools-lib/Arch.cs:31-239]()
- [VS/CSHARP/asm-tools-lib/Arch.cs:373-456]()
- [VS/CSHARP/asm-dude-vsix/app.config:82-196]()
- [VS/CSHARP/asm-dude-vsix/app.config:205-246]()

## Configuration Data Flow

This diagram illustrates how configuration data flows through the system:

```mermaid
flowchart TD
    VS["Visual Studio Options"] --> OPT["AsmDudeOptionsPage"]
    OPT --> UI["AsmDudeOptionsPageUI"]
    
    UI -.-> |"Display"| SettVals["Current Setting Values"]
    SettVals -.-> |"Display"| UI
    
    OPT --> |"Get/Set"| Settings["Settings Class"]
    Settings --> |"Load/Save"| ConfigFile["Configuration File"]
    
    subgraph "Application"
        Features["AsmDude Features"] --> |"Query"| Settings
        Features --> |"Use"| SettVals
    end
    
    subgraph "Change Process"
        UIChange["User Changes UI Value"] --> OPT_Check["OnDeactivate Checks Changes"]
        OPT_Check --> |"If Changed"| Prompt["Prompt User to Save"]
        Prompt --> |"Yes"| Save["Save Settings"]
        Prompt --> |"No"| Discard["Discard Changes"]
        Save --> ConfigFile
    end
```

Sources:
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs:139-207]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs:376-492]()
- [VS/CSHARP/asm-dude-vsix/OptionsPage/AsmDudeOptionsPage.cs:514-675]()

## Settings Storage

AsmDude settings are stored and managed using the .NET Configuration framework and Visual Studio's settings integration. The settings are:

1. **UserScoped** - Settings are per-user rather than per-machine
2. **Persisted** - Settings are saved between Visual Studio sessions
3. **Strongly Typed** - Each setting has a specific type (boolean, color, integer, string)

The settings are defined in `Settings.settings` and generated into C# code in `Settings.Designer.cs`. The default values are also stored in `app.config`.

```mermaid
graph LR
    subgraph "Settings Definition"
        SS["Settings.settings"]
        AC["app.config"]
        SD["Settings.Designer.cs"]
    end
    
    subgraph "Settings Usage"
        SC["Settings Class"] --> VS["Visual Studio Settings Storage"]
        OPP["AsmDudeOptionsPage"] --> SC
        Features["AsmDude Features"] --> SC
    end
    
    SS --> |"Defines"| SD
    AC --> |"Defaults"| VS
    SD --> |"Implements"| SC
```

Sources:
- [VS/CSHARP/asm-dude-vsix/Settings.settings:1-476]()
- [VS/CSHARP/asm-dude-vsix/Settings.Designer.cs:10-1035]()
- [VS/CSHARP/asm-dude-vsix/app.config:1-484]()

## Conclusion

The configuration system in AsmDude provides extensive customization capabilities through a well-structured options interface. By adjusting these settings, users can tailor the extension to their specific needs, enabling or disabling features as required and customizing the appearance and behavior of the assembly language editing experience.

For more details about specific features that these settings control, see the corresponding feature documentation pages:
- [Syntax Highlighting](#2.1)
- [IntelliSense Features](#2.2)
- [Editor Enhancements](#2.3)
- [Assembly Simulator](#3)

---

# Page: Assembly Simulator

# Assembly Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](VS/CSHARP/asm-sim-lib/DynamicFlow.cs)
- [VS/CSHARP/asm-sim-lib/ExecutionTree.cs](VS/CSHARP/asm-sim-lib/ExecutionTree.cs)
- [VS/CSHARP/asm-sim-lib/GraphTools.cs](VS/CSHARP/asm-sim-lib/GraphTools.cs)
- [VS/CSHARP/asm-sim-lib/Mnemonics.cs](VS/CSHARP/asm-sim-lib/Mnemonics.cs)
- [VS/CSHARP/asm-sim-lib/Runner.cs](VS/CSHARP/asm-sim-lib/Runner.cs)
- [VS/CSHARP/asm-sim-lib/State.cs](VS/CSHARP/asm-sim-lib/State.cs)
- [VS/CSHARP/asm-sim-lib/StateUpdate.cs](VS/CSHARP/asm-sim-lib/StateUpdate.cs)
- [VS/CSHARP/asm-sim-lib/StaticFlow.cs](VS/CSHARP/asm-sim-lib/StaticFlow.cs)
- [VS/CSHARP/asm-sim-lib/Tools.cs](VS/CSHARP/asm-sim-lib/Tools.cs)
- [VS/CSHARP/asm-sim-lib/ToolsZ3.cs](VS/CSHARP/asm-sim-lib/ToolsZ3.cs)
- [VS/CSHARP/asm-sim-main/ProgramZ3.cs](VS/CSHARP/asm-sim-main/ProgramZ3.cs)

</details>



The Assembly Simulator is a sophisticated component of the AsmDude system that enables advanced analysis of assembly code through static and dynamic flow analysis combined with symbolic execution. It allows the system to reason about possible program states, detect errors, and provide intelligent code completion and tooltips.

## Overview

The Assembly Simulator uses symbolic execution techniques to analyze assembly code without actually executing it on hardware. It leverages the Z3 theorem prover to reason about possible values of registers, flags, and memory after executing assembly instructions. This capability powers many of the advanced features in AsmDude, including:

- Detecting potential errors in assembly code
- Providing semantic information for IntelliSense features
- Analyzing code paths and their conditions
- Determining possible register and flag values at any point in the code

For information about the Visual Studio extension features that use the simulator's results, see [AsmDude Visual Studio Extension](#2). For details about the core assembly parsing library, see [AsmTools Library](#4).

Sources: [VS/CSHARP/asm-sim-main/ProgramZ3.cs:33-111]()

## Architecture

The Assembly Simulator architecture consists of several interconnected components that work together to analyze assembly code:

```mermaid
flowchart TD
    subgraph "Assembly Simulator"
        STATICFLOW["StaticFlow"]
        DYNAMICFLOW["DynamicFlow"]
        STATE["State"]
        STATEUPDATE["StateUpdate"]
        RUNNER["Runner"]
        Z3["Z3 Theorem Prover"]
        
        STATICFLOW --> DYNAMICFLOW
        DYNAMICFLOW --> STATE
        STATE --> STATEUPDATE
        RUNNER --> STATEUPDATE
        STATEUPDATE --> STATE
        STATE --> Z3
        Z3 --> STATE
    end
    
    ASM["Assembly Code"] --> STATICFLOW
    DYNAMICFLOW --> RESULTS["Analysis Results"]
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:23-33](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:23-35](), [VS/CSHARP/asm-sim-lib/State.cs:23-34](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:23-35](), [VS/CSHARP/asm-sim-lib/Runner.cs:23-31]()

## Key Components

### StaticFlow Analysis

StaticFlow represents the static control flow graph of an assembly program. It parses assembly code and constructs a directed graph where:

- Nodes represent individual assembly instructions
- Edges represent possible control flow paths
- Tags on edges indicate whether they are regular paths or conditional branches

The StaticFlow analysis identifies key points in the code structure such as:
- Branch points (instructions with multiple outgoing paths)
- Merge points (instructions with multiple incoming paths)
- Loop structures

```mermaid
classDiagram
    class StaticFlow {
        -BidirectionalGraph~int, TaggedEdge~ graph_
        -IList~parsed_Code~ parsed_Code_A_
        -IList~parsed_Code~ parsed_Code_B_
        +boolean Update(string programStr)
        +StateConfig Create_StateConfig()
        +boolean HasLine(int lineNumber)
        +boolean Is_Branch_Point(int lineNumber)
        +boolean Is_Merge_Point(int lineNumber)
        +boolean Is_Loop_Branch_Point(int lineNumber)
    }
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:34-116](), [VS/CSHARP/asm-sim-lib/StaticFlow.cs:277-312]()

### DynamicFlow Analysis

DynamicFlow builds upon the StaticFlow graph to perform symbolic execution of the assembly code. It tracks program state changes along different execution paths and can analyze:

- Effects of instructions on registers and flags
- Possible values at different points in the code
- Conditions under which branches are taken
- State transfer across multiple execution paths

```mermaid
classDiagram
    class DynamicFlow {
        -BidirectionalGraph~string, TaggedEdge~ graph_
        -IDictionary~int, string~ lineNumber_2_Key_
        -IDictionary~string, int~ key_2_LineNumber_
        +void Reset(StaticFlow sFlow, boolean forward)
        +State Create_State_Before(string key)
        +State Create_State_After(string key)
        +IEnumerable~State~ Create_Leafs
        +State Create_EndState
    }
```

Sources: [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:34-234](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:341-461]()

### State and StateUpdate

The State class represents the complete processor state at a given point in execution, including:

- Register values
- Flag values
- Memory contents

StateUpdate represents transitions between states that occur when instructions are executed. It captures:

- Changes to registers
- Changes to flags
- Memory modifications
- Branch conditions

```mermaid
classDiagram
    class State {
        -Tools tools_
        -Context ctx_
        -Solver Solver
        -Solver Solver_U
        -string HeadKey
        -string TailKey
        +Tools Tools
        +void Update(StateUpdate stateUpdate)
        +Tv GetTv(Flags flagName)
        +Tv[] GetTvArray(Rn regName)
        +Tv IsConsistent
    }
    
    class StateUpdate {
        -Tools tools_
        -Context ctx_
        -string nextKey_
        -string prevKey_Regular_
        -BranchInfo branchInfo_
        +void Set(Rn reg, BitVecExpr value)
        +void Set(Flags flag, BoolExpr value)
        +void Set_Mem(ArrayExpr value)
        +void Update(State state)
    }
    
    State --> StateUpdate: applies
    StateUpdate --> State: updates
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:33-108](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:35-160]()

### Symbolic Execution Engine

The symbolic execution engine is the core of the Assembly Simulator. It uses Microsoft's Z3 theorem prover to reason about the possible states of the processor after executing assembly instructions.

```mermaid
flowchart LR
    subgraph "Symbolic Execution"
        INSTRUCTION["Assembly Instruction"] --> OPCODE["OpcodeBase Class"]
        OPCODE --> EXECUTE["Execute()"]
        EXECUTE --> CONSTRAINTS["Z3 Constraints"]
        CONSTRAINTS --> SOLVER["Z3 Solver"]
        SOLVER --> RESULTS["Possible States"]
    end
```

The execution engine handles over 100 x86-64 instructions, including:
- Arithmetic operations (ADD, SUB, MUL, etc.)
- Logical operations (AND, OR, XOR, etc.)
- Control flow instructions (JMP, Jcc, LOOP, etc.)
- Data movement instructions (MOV, PUSH, POP, etc.)
- SIMD instructions (at a basic level)

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:232-528](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-445]()

## State Representation and Tracking

The Assembly Simulator uses a sophisticated approach to track processor state:

### State Representation

Each state is identified by a unique key and contains:

1. **Registers**: 64-bit general purpose registers (RAX, RBX, etc.) and SIMD registers
2. **Flags**: Status flags like CF, ZF, SF, etc.
3. **Memory**: Represented as an array theory in Z3
4. **State transitions**: Links to other states through state updates

Each state is tracked in three dimensions:
- Known/unknown (whether a value is known)
- Defined/undefined (whether a value is reliably defined)
- Consistent/inconsistent (whether constraints are satisfiable)

```mermaid
stateDiagram-v2
    [*] --> "Initial State"
    "Initial State" --> "State after MOV" : MOV RAX, 5
    "State after MOV" --> "State after ADD (ZF=0)" : ADD RAX, 1 (When result ≠ 0)
    "State after MOV" --> "State after ADD (ZF=1)" : ADD RAX, 1 (When result = 0)
    "State after ADD (ZF=0)" --> "State after JNZ (taken)" : JNZ label
    "State after ADD (ZF=1)" --> "State after JNZ (not taken)" : JNZ label
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:109-272](), [VS/CSHARP/asm-sim-lib/State.cs:452-527]()

### Z3 Integration

The Assembly Simulator uses the Z3 theorem prover to reason about possible values and conditions:

| Feature | Implementation |
|---------|---------------|
| Constants | Direct Z3 BitVec constants |
| Variables | Symbolic BitVec variables |
| Flags | Boolean variables in Z3 |
| Memory | Z3 Array theory (address → byte) |
| Conditions | Boolean formulas in Z3 |
| State checking | Z3 solver queries |

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:33-158](), [VS/CSHARP/asm-sim-lib/Tools.cs:221-264]()

## Execution Process

Here's how the Assembly Simulator processes assembly code:

```mermaid
sequenceDiagram
    participant ASM as "Assembly Code"
    participant SF as "StaticFlow"
    participant DF as "DynamicFlow"
    participant RUN as "Runner"
    participant OP as "OpcodeBase"
    participant ST as "State"
    participant Z3 as "Z3 Solver"
    
    ASM->>SF: Parse assembly code
    SF->>SF: Construct control flow graph
    SF->>DF: Initialize with control flow
    DF->>RUN: Request execution of instruction
    RUN->>OP: Instantiate opcode for instruction
    OP->>OP: Execute()
    OP->>ST: Generate state update
    ST->>Z3: Create constraints
    Z3->>ST: Solve constraints
    ST->>DF: Update state tracking
    DF->>DF: Record execution path
```

The execution process involves:

1. **Parsing**: Assembly code is parsed into a sequence of instructions
2. **Static Analysis**: A control flow graph is constructed
3. **Dynamic Analysis**: Instructions are executed symbolically
4. **State Tracking**: Possible processor states are tracked
5. **Constraint Solving**: Z3 solves constraints to determine possible values

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:57-108](), [VS/CSHARP/asm-sim-lib/Runner.cs:156-198]()

## Instruction Processing

Assembly instructions are processed through a hierarchy of classes derived from `OpcodeBase`. Each instruction type has a corresponding implementation that defines its semantics:

```mermaid
classDiagram
    OpcodeBase <|-- Opcode0Base
    OpcodeBase <|-- Opcode1Base
    OpcodeBase <|-- Opcode2Base
    OpcodeBase <|-- Opcode3Base
    OpcodeBase <|-- OpcodeNBase
    
    Opcode2Base <|-- Opcode2Type1
    
    Opcode2Base <|-- Mov
    Opcode2Base <|-- Add
    Opcode1Base <|-- Inc
    Opcode0Base <|-- Nop
    
    class OpcodeBase {
        +Mnemonic mnemonic_
        +Tools tools_
        +Context ctx_
        +BitVecExpr Get(Rn regName)
        +BoolExpr Get(Flags flagName)
        +BitVecExpr GetMem(...)
        +virtual void Execute()
    }
```

For each instruction:
1. An appropriate opcode class is instantiated
2. The `Execute()` method is called
3. The method updates register, flag, and memory state
4. For branching instructions, both paths are tracked
5. State updates are generated and applied

Sources: [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-447](), [VS/CSHARP/asm-sim-lib/Runner.cs:232-409]()

## Integration with AsmDude

The Assembly Simulator integrates with other components of AsmDude to provide enhanced functionality in the Visual Studio extension:

```mermaid
flowchart TD
    subgraph "AsmDude System"
        ASM_TOOLS["Assembly Tools Library"]
        ASM_SIM["Assembly Simulator"]
        VS_EXT["VS Extension"]
        
        ASM_TOOLS --> ASM_SIM
        ASM_SIM --> VS_EXT
    end
    
    VS_EXT --> CODE_COMPLETION["Code Completion"]
    VS_EXT --> QUICK_INFO["Quick Info Tooltips"]
    VS_EXT --> ERROR_DETECTION["Error Detection"]
    
    ASM_SIM --> STATIC["Static Analysis"]
    ASM_SIM --> DYNAMIC["Dynamic Analysis"]
    ASM_SIM --> SYMBOLIC["Symbolic Execution"]
```

The simulator provides:
- Register and flag value predictions for tooltips
- Error detection for problematic code patterns
- Enhanced code completion with context-aware suggestions
- Jump target information for navigation features

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:31-56](), [VS/CSHARP/asm-sim-main/ProgramZ3.cs:33-47]()

## Conclusion

The Assembly Simulator is a powerful component of the AsmDude system that provides deep analysis of assembly code through static and dynamic flow analysis combined with symbolic execution. It enables advanced features like error detection, code completion, and enhanced tooltips by reasoning about the possible states of the processor after executing assembly instructions.

The simulator demonstrates how formal methods and symbolic execution can be applied to practical development tools to enhance the developer experience when working with low-level assembly code.

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](VS/CSHARP/asm-sim-lib/DynamicFlow.cs)
- [VS/CSHARP/asm-sim-lib/ExecutionTree.cs](VS/CSHARP/asm-sim-lib/ExecutionTree.cs)
- [VS/CSHARP/asm-sim-lib/GraphTools.cs](VS/CSHARP/asm-sim-lib/GraphTools.cs)
- [VS/CSHARP/asm-sim-lib/Mnemonics.cs](VS/CSHARP/asm-sim-lib/Mnemonics.cs)
- [VS/CSHARP/asm-sim-lib/Runner.cs](VS/CSHARP/asm-sim-lib/Runner.cs)
- [VS/CSHARP/asm-sim-lib/State.cs](VS/CSHARP/asm-sim-lib/State.cs)
- [VS/CSHARP/asm-sim-lib/StateUpdate.cs](VS/CSHARP/asm-sim-lib/StateUpdate.cs)
- [VS/CSHARP/asm-sim-lib/StaticFlow.cs](VS/CSHARP/asm-sim-lib/StaticFlow.cs)
- [VS/CSHARP/asm-sim-lib/Tools.cs](VS/CSHARP/asm-sim-lib/Tools.cs)
- [VS/CSHARP/asm-sim-lib/ToolsZ3.cs](VS/CSHARP/asm-sim-lib/ToolsZ3.cs)
- [VS/CSHARP/asm-sim-main/ProgramZ3.cs](VS/CSHARP/asm-sim-main/ProgramZ3.cs)

</details>



Symbolic execution is a key component of AsmDude's Assembly Simulator system, enabling static analysis of assembly code without concrete input values. It uses the Z3 theorem prover to reason about possible program states and behaviors by representing register values, CPU flags, and memory as symbolic expressions rather than concrete values.

This page explains the architecture and functionality of the symbolic execution engine. For information about the broader Assembly Simulator system, see [Assembly Simulator](#3).

## Overview

The symbolic execution engine analyzes assembly code by tracking the symbolic state of CPU components (registers, flags, memory) throughout execution paths. Rather than using concrete values like traditional execution, it uses symbolic variables and formulas to represent the possible values and constraints at each point in a program.

```mermaid
flowchart TD
    ASM["Assembly Code"] --> STATICFLOW["Static Flow Analysis"]
    STATICFLOW --> CFG["Control Flow Graph"]
    CFG --> DYNFLOW["Dynamic Flow Analysis"]
    
    subgraph "Symbolic Execution Engine"
        STATE["State"]
        STATEUPDATE["State Update"]
        Z3["Z3 Theorem Prover"]
        
        STATE --> Z3
        Z3 --> STATEUPDATE
        STATEUPDATE --> STATE
    end
    
    DYNFLOW --> STATE
    STATE --> RESULTS["Analysis Results"]
```

This approach allows the system to:
1. Reason about all possible execution paths simultaneously
2. Detect unreachable code
3. Find potential runtime errors
4. Determine register and flag values at any point in execution
5. Verify program properties without executing the code with concrete values

Sources: [VS/CSHARP/asm-sim-lib/State.cs](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](), [VS/CSHARP/asm-sim-lib/StaticFlow.cs]()

## Core Components

The symbolic execution system consists of several key components that work together to analyze assembly code:

```mermaid
classDiagram
    class State {
        +Tools Tools
        +Context Ctx
        +Solver Solver
        +string HeadKey
        +string TailKey
        +GetTv(Flags flag)
        +GetTvArray(Rn reg)
        +IsConsistent
    }
    
    class StateUpdate {
        +string NextKey
        +Set(Rn reg, BitVecExpr value)
        +Set(Flags flag, BoolExpr value)
        +Set_Mem(ArrayExpr mem)
        +Update(State state)
    }
    
    class Tools {
        +StateConfig StateConfig
        +Random Rand
        +CreateKey(Random rand)
        +Create_Key(Rn reg, string key, Context ctx)
        +Create_Key(Flags flag, string key, Context ctx)
    }
    
    class Runner {
        +SimpleStep_Forward(string line, State state)
        +SimpleStep_Backward(string line, State state)
        +InstantiateOpcode(Mnemonic m, string[] args)
    }
    
    class DynamicFlow {
        +Graph Graph
        +Reset(StaticFlow sFlow, bool forward)
        +Create_State_Before(int lineNumber)
        +Create_State_After(int lineNumber)
    }
    
    DynamicFlow --> State : creates
    Runner --> StateUpdate : generates
    Runner ..> DynamicFlow : populates
    StateUpdate --> State : modifies
    State --> Tools : uses
```

### State

The `State` class represents the symbolic state of the CPU at a particular execution point, tracking:
- Register values
- Flag values
- Memory contents
- Path constraints

Each state has a unique key identifier and maintains two Z3 solvers:
- One for normal constraints
- One for undefined behavior constraints

Sources: [VS/CSHARP/asm-sim-lib/State.cs:33-1171]()

### StateUpdate

The `StateUpdate` class captures the changes made to a state by executing an assembly instruction. It contains:
- Symbolic expressions for modified registers
- Symbolic expressions for modified flags
- Symbolic memory updates
- Branch conditions

Each instruction execution produces one or two `StateUpdate` objects - one for the regular execution path and potentially another for a branch path.

Sources: [VS/CSHARP/asm-sim-lib/StateUpdate.cs:35-797]()

### Runner

The `Runner` class handles the symbolic execution process by:
1. Instantiating the appropriate opcode implementation for each instruction
2. Executing the instruction symbolically
3. Generating state updates
4. Advancing the execution state

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:30-233]()

### DynamicFlow

The `DynamicFlow` class maintains a graph of execution paths through the code, tracking:
- Execution points (vertices)
- State transitions (edges)
- Branch points where execution can follow multiple paths
- Merge points where different paths converge

Sources: [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:34-700]()

## Symbolic Execution Process

The symbolic execution process follows these key steps:

```mermaid
sequenceDiagram
    participant ASM as Assembly Code
    participant SFLOW as StaticFlow
    participant DFLOW as DynamicFlow
    participant RUNNER as Runner
    participant STATE as State
    participant Z3 as Z3 Solver
    
    ASM->>SFLOW: Parse
    SFLOW->>DFLOW: Build initial graph
    
    loop For each path
        DFLOW->>RUNNER: Execute next instruction
        RUNNER->>STATE: Create symbolic constraints
        STATE->>Z3: Check feasibility
        Z3->>STATE: Return constraints/models
        STATE->>DFLOW: Update execution graph
    end
    
    DFLOW->>RUNNER: Return analysis results
```

1. **Static Flow Analysis**: The assembly code is parsed to build a control flow graph using the `StaticFlow` class.

2. **Dynamic Flow Analysis**: The `DynamicFlow` class builds and explores execution paths through the code.

3. **Instruction Execution**: For each instruction:
   - An appropriate `OpcodeBase` subclass is instantiated
   - The instruction is executed symbolically, generating state updates
   - The updates are applied to the current state

4. **Path Analysis**: As execution progresses:
   - Branches create multiple potential execution paths
   - Z3 is used to determine which paths are feasible
   - Constraints are accumulated along each path

5. **Result Generation**: The final states represent the possible outcomes of executing the code.

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:58-108](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:341-461]()

## Z3 Integration

The symbolic execution engine uses Microsoft's Z3 theorem prover to represent and reason about program states. Key aspects of this integration include:

```mermaid
flowchart TD
    subgraph "Z3 Integration"
        BV["BitVecExpr (Registers)"]
        BOOL["BoolExpr (Flags)"]
        ARRAY["ArrayExpr (Memory)"]
        SOLVER["Z3 Solver"]
        
        BV --> SOLVER
        BOOL --> SOLVER
        ARRAY --> SOLVER
        
        SOLVER --> |"sat/unsat"| RESULT["Path Feasibility"]
        SOLVER --> |"model"| VALUES["Possible Values"]
        SOLVER --> |"unsat core"| CONSTRAINTS["Critical Constraints"]
    end
```

1. **Symbolic Representation**:
   - Registers are represented as bit-vectors (`BitVecExpr`)
   - Flags are represented as booleans (`BoolExpr`)
   - Memory is represented as arrays (`ArrayExpr`)

2. **Constraint Solving**:
   - Path feasibility is determined by checking constraint satisfiability
   - Register values are derived from solver models
   - Undefined behavior is tracked with separate constraints

3. **State Validation**:
   - Three-valued logic (`Tv` enum) represents definite truths, definite falsehoods, and symbolic values
   - Consistency checking ensures the state doesn't contain contradictory constraints

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:33-189](), [VS/CSHARP/asm-sim-lib/Tools.cs:221-264]()

## Key Design Concepts

### State Keys

Each execution point has a unique key identifier used to track the state at that point. These keys are used to:
- Link states across execution points
- Identify versions of registers and flags
- Connect state updates to specific program points

The system uses three key types:
- `prevKey`: Identifies the state before an instruction
- `nextKey`: Identifies the state after normal execution
- `nextKeyBranch`: Identifies the state after taking a branch

Sources: [VS/CSHARP/asm-sim-lib/Tools.cs:78-82](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:85-98]()

### Three-Valued Logic

The system uses a three-valued logic system (`Tv` enum) to represent:
- `ZERO`: Definitely false
- `ONE`: Definitely true
- `UNDEFINED`: Symbolically undetermined (could be either)
- `UNKNOWN`: Not analyzed yet
- `INCONSISTENT`: Represents a contradiction

This allows the engine to track both concrete and symbolic values throughout execution.

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:457-531]()

### Instruction Modeling

Each assembly instruction is modeled by a class extending `OpcodeBase` that implements its symbolic semantics:

```mermaid
flowchart TD
    OB["OpcodeBase (Abstract)"] --> O0["Opcode0Base\n(No operands)"]
    OB --> O1["Opcode1Base\n(One operand)"]
    OB --> O2["Opcode2Base\n(Two operands)"]
    OB --> O3["Opcode3Base\n(Three operands)"]
    
    O2 --> O2T1["Opcode2Type1\n(Common pattern)"]
    
    O2T1 --> INSTS["Instruction Implementations\n(Add, Sub, Mov, etc.)"]
    O1 --> INSTS
    O0 --> INSTS
    O3 --> INSTS
```

The instruction implementation:
1. Creates symbolic constraints representing the instruction's semantics
2. Updates registers, flags, and memory accordingly
3. Handles branches by creating conditional constraints
4. Manages undefined behavior by tracking "undef" constraints separately

Sources: [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-447]()

### Memory Model

Memory is modeled as an array from 64-bit addresses to 8-bit values using Z3's array theory. This allows the engine to:
- Read and write to symbolic addresses
- Reason about pointer arithmetic
- Handle complex memory operations

Sources: [VS/CSHARP/asm-sim-lib/Tools.cs:259-271](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:174-254]()

## Example Workflow

A typical example of the symbolic execution process for a simple code sequence would be:

1. Parse the assembly code into a `StaticFlow` object
2. Create a `DynamicFlow` object to explore execution paths
3. Initialize a `State` with symbolic values for inputs
4. For each instruction:
   - Instantiate the appropriate opcode implementation
   - Execute it symbolically to generate state updates
   - Apply the updates to advance the state
5. Query the state to determine:
   - Possible register values at the end
   - Path conditions that lead to specific outcomes
   - Whether the code can reach certain points
   - If any undefined behavior is possible

In more complex scenarios, multiple paths may be explored simultaneously, with the Z3 solver determining which paths are feasible.

Sources: [VS/CSHARP/asm-sim-main/ProgramZ3.cs:125-146](), [VS/CSHARP/asm-sim-lib/Runner.cs:58-108]()

## Limitations and Considerations

The symbolic execution engine has some limitations to be aware of:

1. **State Explosion**: The number of possible paths can grow exponentially with the number of branches.

2. **Solver Limitations**: Some complex constraints may be difficult or impossible for Z3 to solve efficiently.

3. **Memory Model Simplifications**: The memory model may not capture all nuances of real hardware.

4. **External Interactions**: System calls, I/O, and other external interactions are modeled abstractly.

5. **Timing and Performance**: Symbolic execution cannot accurately predict execution time or performance characteristics.

Despite these limitations, the symbolic execution engine provides valuable insights into assembly code behavior without requiring concrete execution.

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:185-257]()

## Integration with Visual Studio Extension

The symbolic execution engine integrates with the AsmDude Visual Studio extension, providing:

1. **Static Error Detection**: Finding potential runtime errors or unreachable code.

2. **Enhanced Tooltips**: Showing possible register values at specific points.

3. **Better Code Completion**: Using symbolic analysis to suggest appropriate registers or instructions.

4. **Branch Analysis**: Highlighting conditional branches and their potential outcomes.

This integration enhances the development experience by providing deeper insights into assembly code behavior during editing.

Sources: [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:35-71]()

---

# Page: Static and Dynamic Flow Analysis

# Static and Dynamic Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](VS/CSHARP/asm-sim-lib/DynamicFlow.cs)
- [VS/CSHARP/asm-sim-lib/ExecutionTree.cs](VS/CSHARP/asm-sim-lib/ExecutionTree.cs)
- [VS/CSHARP/asm-sim-lib/GraphTools.cs](VS/CSHARP/asm-sim-lib/GraphTools.cs)
- [VS/CSHARP/asm-sim-lib/Mnemonics.cs](VS/CSHARP/asm-sim-lib/Mnemonics.cs)
- [VS/CSHARP/asm-sim-lib/Runner.cs](VS/CSHARP/asm-sim-lib/Runner.cs)
- [VS/CSHARP/asm-sim-lib/State.cs](VS/CSHARP/asm-sim-lib/State.cs)
- [VS/CSHARP/asm-sim-lib/StateUpdate.cs](VS/CSHARP/asm-sim-lib/StateUpdate.cs)
- [VS/CSHARP/asm-sim-lib/StaticFlow.cs](VS/CSHARP/asm-sim-lib/StaticFlow.cs)
- [VS/CSHARP/asm-sim-lib/Tools.cs](VS/CSHARP/asm-sim-lib/Tools.cs)
- [VS/CSHARP/asm-sim-lib/ToolsZ3.cs](VS/CSHARP/asm-sim-lib/ToolsZ3.cs)
- [VS/CSHARP/asm-sim-main/ProgramZ3.cs](VS/CSHARP/asm-sim-main/ProgramZ3.cs)

</details>



This document describes AsmDude's system for analyzing assembly code execution paths both statically (without execution) and dynamically (with symbolic execution). The system forms the backbone of advanced IDE features like error detection, code completion, and analysis of register values at different execution points. For more information about the Assembly Simulator as a whole, see [Assembly Simulator](#3).

## Overview

AsmDude implements a two-phase approach to analyze assembly code:

1. **Static Flow Analysis** - Analyzes code structure and control flow without execution
2. **Dynamic Flow Analysis** - Performs symbolic execution to determine possible states at different points

Together, these systems enable AsmDude to reason about code behavior, detect potential issues, and provide valuable information to users.

```mermaid
flowchart TD
    ASM["Assembly Code"] --> SF["Static Flow Analysis"]
    SF --> CFG["Control Flow Graph"]
    CFG --> DF["Dynamic Flow Analysis"]
    DF --> Z3["Z3 Theorem Prover"]
    Z3 --> SSE["Symbolic State Execution"]
    SSE --> RESULTS["Analysis Results"]
    
    RESULTS --> CC["Code Completion"]
    RESULTS --> ED["Error Detection"]
    RESULTS --> TT["Tooltips"]
    
    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SF,DF,Z3,SSE main;
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](), [VS/CSHARP/asm-sim-lib/State.cs]()

## Static Flow Analysis

Static Flow Analysis examines assembly code structure without execution to build a control flow graph (CFG) representing all possible execution paths. The system tracks branch points, merge points, and loop structures.

### Control Flow Graph Construction

The `StaticFlow` class builds a bidirectional graph where:
- Nodes represent code lines
- Edges represent execution flow between lines
- Edge tags indicate whether the flow is conditional (branch) or unconditional

```mermaid
classDiagram
    class StaticFlow {
        -BidirectionalGraph~int, TaggedEdge~int, bool~~ graph_
        +Create_StateConfig()
        +HasCodePath(int from, int to)
        +Is_Branch_Point(int lineNumber)
        +Is_Merge_Point(int lineNumber)
        +Is_Loop_Branch_Point(int lineNumber)
        +Is_Loop_Merge_Point(int lineNumber)
        +Update(string programStr)
    }
    
    class TaggedEdge {
        +Source: int
        +Target: int
        +Tag: bool
    }
    
    StaticFlow -- TaggedEdge : contains
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:34-464]()

### Branch and Merge Points

The system identifies key points in the control flow:

- **Branch Points**: Instructions with two possible next execution paths (e.g., conditional jumps)
- **Merge Points**: Instructions where multiple execution paths converge
- **Loop Branch Points**: Branch points that decide between staying in or exiting a loop
- **Loop Merge Points**: Merge points that connect back to an earlier point in the code

```mermaid
flowchart TD
    A["Line 1: mov rax, 3"] --> B["Line 2: label1:"]
    B --> C["Line 3: dec rax"]
    C --> D["Line 4: jnz label1"]
    D -- "branch: false" --> E["Line 5: mov rbx, 10"]
    D -- "branch: true" --> B
    
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Control flow graph showing a branch point (Line 4) and a loop merge point (Line 2)*

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:302-311](), [VS/CSHARP/asm-sim-lib/StaticFlow.cs:226-270](), [VS/CSHARP/asm-sim-lib/ProgramZ3.cs:126-152]()

### Loop Detection

The system detects loops by identifying code paths that lead back to previous instructions. This is essential for understanding code structure and potential infinite loops.

```
Loop Branch Point Analysis:
1. Identify branch points (instructions with two outgoing paths)
2. For each branch path, check if it can reach the branch point again
3. If one path leads back to the branch (loop) and one doesn't (exit), it's a loop branch point
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:226-245]()

## Dynamic Flow Analysis

While Static Flow Analysis provides the structure of the program, Dynamic Flow Analysis simulates execution to determine possible states at different execution points. It uses symbolic execution with Microsoft's Z3 theorem prover to explore execution paths.

### Execution State Representation

A key concept in dynamic analysis is the `State` class, which represents the complete machine state at a specific point in execution:

```mermaid
classDiagram
    class State {
        +HeadKey: string
        +TailKey: string
        +Tools: Tools
        +Solver: Solver
        +Solver_U: Solver
        +IsConsistent: Tv
        +GetTv(Flags flagName): Tv
        +GetTvArray(Rn regName): Tv[]
        +Simplify()
        +Create(Flags flagName): BoolExpr
        +Create(Rn regName): BitVecExpr
        +Update(StateUpdate stateUpdate)
    }
    
    class StateUpdate {
        -prevKey_Regular_: string
        -nextKey_: string
        -branch_Condition_: BoolExpr
        +Set(Rn reg, BitVecExpr value)
        +Set(Flags flag, BoolExpr value)
        +Set_Mem(ArrayExpr memory)
        +Update(State state)
    }
    
    State -- StateUpdate : updated by
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:33-566](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:35-180]()

### Dynamic Flow Analysis Process

The `DynamicFlow` class builds an execution tree by running symbolic execution forward or backward from a specified starting point:

```mermaid
classDiagram
    class DynamicFlow {
        -graph_: BidirectionalGraph
        -lineNumber_2_Key_: Dictionary
        -key_2_LineNumber_: Dictionary
        +Reset(StaticFlow sFlow, bool forward)
        +Create_States_Before(int lineNumber)
        +Create_States_After(int lineNumber)
        +Create_EndState()
    }
    
    class Runner {
        +Construct_DynamicFlow_Forward(StaticFlow sFlow, Tools tools)
        +Construct_DynamicFlow_Backward(StaticFlow sFlow, Tools tools)
        +SimpleStep_Forward(string line, State state)
        +SimpleStep_Backward(string line, State state)
        +Execute(StaticFlow sFlow, int lineNumber, keys, Tools tools)
    }
    
    DynamicFlow -- Runner : uses
```

Sources: [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:34-457](), [VS/CSHARP/asm-sim-lib/Runner.cs:30-233]()

### Symbolic Execution with Z3

The system uses Microsoft's Z3 theorem prover to symbolically reason about execution paths and variable values:

```mermaid
flowchart TD
    DF["DynamicFlow"] --> |"Execute instruction"| RUNNER["Runner"]
    RUNNER --> |"Instantiate opcode"| OPCODE["OpcodeBase"]
    OPCODE --> |"Execute symbolically"| SU["StateUpdate"]
    SU --> |"Update state"| STATE["State"]
    STATE --> |"Solve constraints"| Z3["Z3 Solver"]
    Z3 --> |"Determine values"| RESULTS["Analysis Results"]
```

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:232-236](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-105]()

The system can:
- Determine if registers have specific values or are undefined
- Find conditions under which flags are set
- Detect unreachable code
- Identify potential runtime errors

## States and State Updates

The dynamic analysis system tracks states through execution using a versioning mechanism with keys:

### State Key Mechanism

Each state is identified by keys that mark points in execution:
- `HeadKey` - Identifies the current state version
- `TailKey` - Identifies the original state version

When executing instructions:
- Forward execution updates the HeadKey
- Backward execution updates the TailKey

```mermaid
flowchart LR
    subgraph "State Update Mechanism"
        direction LR
        STATE1["State (TailKey: !0, HeadKey: !0)"] --> |"Execute Instruction"| SU["StateUpdate (prevKey: !0, nextKey: !1)"]
        SU --> STATE2["State (TailKey: !0, HeadKey: !1)"]
    end
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:411-436](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:128-161]()

### Branch Handling

When handling conditional branches, the system creates two possible state updates:
1. Regular update - The state if the branch is not taken
2. Branch update - The state if the branch is taken

```mermaid
flowchart TD
    S1["State before JNZ"] --> |"Execute JNZ"| RUNNER["Runner.Execute()"]
    RUNNER --> |"Create branch condition"| JCC["JZ opcode"]
    JCC --> |"RegularUpdate (Z=1)"| SU1["StateUpdate: branch not taken"]
    JCC --> |"BranchUpdate (Z=0)"| SU2["StateUpdate: branch taken"]
    SU1 --> S2["State after: not taken path"]
    SU2 --> S3["State after: taken path"]
```

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:156-198](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:58-83]()

## Handling Memory and Complex Operations

### Memory Modeling

Memory is represented as an array theory in Z3, modeling a map from 64-bit addresses to 8-bit values. This allows for symbolic reasoning about memory operations:

- Reading from memory with unknown address
- Writing to memory with symbolic values
- Reasoning about aliasing (whether two operations access the same memory)

Sources: [VS/CSHARP/asm-sim-lib/Tools.cs:259-271](), [VS/CSHARP/asm-sim-lib/ProgramZ3.cs:156-518]()

### SIMD Operations

The system handles SIMD (Single Instruction, Multiple Data) registers and operations through a specialized representation in the state:

```mermaid
flowchart TD
    STATE["State"] --> |"Access"| REG["Register"]
    REG --> GPR["General Purpose Register (64-bit)"]
    REG --> SIMD["SIMD Register (128/256/512-bit)"]
    SIMD --> XMM["XMM (128-bit)"]
    SIMD --> YMM["YMM (256-bit)"]
    SIMD --> ZMM["ZMM (512-bit)"]
```

Sources: [VS/CSHARP/asm-sim-lib/Tools.cs:115-218](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:759-764]()

## Integration with Visual Studio

The Static and Dynamic Flow Analysis systems integrate with Visual Studio to provide several IDE features:

1. **Error Detection** - Identifies potential runtime issues
2. **Code Completion** - Suggests register values based on analysis
3. **Tooltips** - Shows register values at different execution points
4. **Control Flow Visualization** - Aids in understanding program structure

```mermaid
flowchart LR
    ASM["Assembly Code"] --> PARSE["AsmSourceTools"]
    PARSE --> SF["StaticFlow"]
    SF --> CFG["Control Flow Graph"]
    CFG --> DF["DynamicFlow"]
    DF --> |"Analysis Results"| FEAT["VS Features"]
    FEAT --> ERR["Error Detection"]
    FEAT --> COMP["Code Completion"]
    FEAT --> TOOL["Tooltips"]
```

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:58-108]()

## Future Development

The current implementation has some limitations that future development may address:

1. **Performance** - Symbolic execution with Z3 can be resource-intensive
2. **Complex Instructions** - Some instructions aren't fully modeled
3. **Context-Sensitivity** - Analysis might benefit from more context-awareness
4. **Path Explosion** - Managing the exponential growth of execution paths

Sources: [VS/CSHARP/asm-sim-lib/ProgramZ3.cs:52-75]()

## Technical Details

### Three-Valued Logic

The analysis uses a three-valued logic system (`Tv` enum) to represent values:
- `ONE` - Definitely true
- `ZERO` - Definitely false
- `UNDEFINED` - Cannot be determined statically
- `UNKNOWN` - Not analyzed yet
- `INCONSISTENT` - Represents contradictory constraints

This allows the system to reason about uncertain values during analysis.

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:118-157]()

### Z3 Solver Configuration

The system configures Z3 solvers with specialized settings for performance:

```
Solver configurations:
- Timeout settings to prevent long-running analyses
- Model generation control
- Proof generation settings
- Unsat core generation
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:88-100](), [VS/CSHARP/asm-sim-lib/ProgramZ3.cs:100-108]()

---

# Page: AsmTools Library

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

# Page: Assembly Language Parsing

# Assembly Language Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs](VS/CSHARP/asm-tools-lib/AsmSourceTools.cs)
- [VS/CSHARP/asm-tools-lib/Mnemonic.cs](VS/CSHARP/asm-tools-lib/Mnemonic.cs)
- [VS/CSHARP/asm-tools-lib/Operand.cs](VS/CSHARP/asm-tools-lib/Operand.cs)
- [VS/CSHARP/asm-tools-lib/RegisterTools.cs](VS/CSHARP/asm-tools-lib/RegisterTools.cs)

</details>



## Purpose and Scope

This document describes the assembly language parsing system in AsmDude, explaining how raw assembly code is tokenized, analyzed, and converted into structured data for syntax highlighting, code completion, and other IDE features. The parser handles different assembly syntaxes (Intel, AT&T, MASM) and recognizes various assembly language constructs including mnemonics, registers, memory references, and immediate values.

For information about how the parsed data is used for syntax highlighting, see [Syntax Highlighting](#2.1). For symbolic execution of the parsed code, see [Assembly Simulator](#3).

## Parsing Architecture Overview

The assembly language parsing system consists of several key components that work together to analyze assembly source code:

```mermaid
graph TD
    ASM["Assembly Source Code"] --> SRCTOOLS["AsmSourceTools"]
    SRCTOOLS --> TOK["Tokenization"]
    SRCTOOLS --> SYNTAX["Syntax Detection"]
    SRCTOOLS --> PARSELINE["Line Parsing"]
    
    TOK --> TOKENS["AsmTokens"]
    
    SYNTAX --> INTEL["Intel Syntax Detection"]
    SYNTAX --> ATT["AT&T Syntax Detection"]
    SYNTAX --> MASM["MASM Syntax Detection"]
    
    PARSELINE --> LABEL["Label Extraction"]
    PARSELINE --> MNEM["Mnemonic Identification"]
    PARSELINE --> ARGS["Operand Parsing"]
    PARSELINE --> REM["Remark Detection"]
    
    MNEM --> MNEMONICENUM["Mnemonic Enum"]
    
    ARGS --> OPERANDCLASS["Operand Class"]
    OPERANDCLASS --> REGPARSE["Register Parsing"]
    OPERANDCLASS --> MEMPARSE["Memory Reference Parsing"]
    OPERANDCLASS --> IMMPARSE["Immediate Value Parsing"]
    
    REGPARSE --> REGTOOLS["RegisterTools"]
</mermaid>

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:32-1366]()

## Parsing Process

The assembly parsing process follows a linear flow that breaks down assembly code into its fundamental components:

```mermaid
sequenceDiagram
    participant ASM as "Assembly Code"
    participant PARSER as "AsmSourceTools"
    participant TOKENIZER as "SplitIntoKeywordsList"
    participant PARSELINE as "ParseLine"
    participant REGTOOLS as "RegisterTools"
    participant OPERAND as "Operand Class"
    
    ASM->>PARSER: Code line
    PARSER->>TOKENIZER: Extract tokens
    TOKENIZER-->>PARSER: Tokens list
    
    PARSER->>PARSELINE: Parse tokens
    PARSELINE->>PARSELINE: Extract label
    PARSELINE->>PARSELINE: Identify mnemonic
    
    PARSELINE->>REGTOOLS: Check for registers
    REGTOOLS-->>PARSELINE: Register information
    
    PARSELINE->>OPERAND: Create operands
    OPERAND->>OPERAND: Classify operand type
    OPERAND-->>PARSELINE: Operand object
    
    PARSELINE-->>PARSER: Structured line data
    PARSER-->>ASM: Parsed representation
</mermaid>

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:190-308](), [VS/CSHARP/asm-tools-lib/Operand.cs:42-104]()

## Assembly Syntax Detection

AsmDude automatically detects which assembly syntax is being used in the source code by analyzing code patterns:

### Intel vs AT&T Syntax Detection

The `Guess_Intel_Syntax` method examines code characteristics such as:
- Register prefixes (AT&T uses % prefix)
- Constant prefixes (AT&T uses $ prefix)
- Mnemonic suffixes (AT&T adds size suffixes)

```
# AT&T Syntax Example
movl %eax, %ebx    # Registers prefixed with %

# Intel Syntax Example
mov eax, ebx       # No register prefixes
```

### MASM Syntax Detection

The `Guess_Masm_Syntax` method looks for MASM-specific directives and patterns:
- `PTR` keyword
- `@B` and `@F` local label references
- `EXTRN` and `EXTERN` declarations

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:38-185]()

## Token Types and Classification

Assembly code is broken down into tokens of different types that are classified during parsing:

```mermaid
graph TD
    TOKEN["Assembly Token"] --> LABEL["Label Definition"]
    TOKEN --> MNEMONIC["Mnemonic"]
    TOKEN --> OPERAND["Operand"]
    TOKEN --> REMARK["Remark/Comment"]
    TOKEN --> UNKNOWN["Unknown"]
    
    OPERAND --> REG["Register"]
    OPERAND --> MEM["Memory Reference"]
    OPERAND --> IMM["Immediate Value"]
    
    REG --> REGTYPE["Register Types"]
    REGTYPE --> GP["General Purpose"]
    REGTYPE --> VEC["Vector (XMM/YMM/ZMM)"]
    REGTYPE --> SEG["Segment"]
    REGTYPE --> CTRL["Control"]
    REGTYPE --> DBG["Debug"]
    REGTYPE --> MSK["Mask (K0-K7)"]
    
    MEM --> MEMCOMPONENTS["Memory Components"]
    MEMCOMPONENTS --> BASE["Base Register"]
    MEMCOMPONENTS --> INDEX["Index Register"]
    MEMCOMPONENTS --> SCALE["Scale (1,2,4,8)"]
    MEMCOMPONENTS --> DISP["Displacement"]
</mermaid>

The parsing system identifies and classifies tokens using the `SplitIntoKeywordsType` method, which examines characters to determine token boundaries and types.

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:388-467](), [VS/CSHARP/asm-tools-lib/RegisterTools.cs:28-45]()

## Line Parsing

The core method for parsing assembly lines is `ParseLine`, which takes a line of text and breaks it down into its components:

```
(KeywordID[] keywords, string label, Mnemonic mnemonic, string[] args, string remark) = ParseLine(lineStr, lineNumber, fileID)
```

The method follows these steps:
1. Identifies label definitions at the start of the line
2. Extracts remarks/comments using `GetRemarkPos`
3. Isolates the code portion of the line
4. Identifies the mnemonic (instruction)
5. Handles special prefixed instructions (REP, REPE, etc.)
6. Extracts operands/arguments

### Example Parsing Process

For a line like `start: mov eax, [ebx + 4*ecx + 10h] ; Load value`:

1. Label = "start"
2. Mnemonic = MOV
3. Args = ["eax", "[ebx + 4*ecx + 10h]"]
4. Remark = "Load value"

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:190-308]()

## Register Parsing

RegisterTools handles the identification and classification of CPU registers:

```mermaid
graph TD
    REGTOOLS["RegisterTools"] --> PARSE["ParseRn Method"]
    REGTOOLS --> CHECK["IsRn Method"]
    REGTOOLS --> BITS["NBits Method"]
    REGTOOLS --> TYPE["GetRegisterType Method"]
    
    PARSE --> RN["Rn Enum"]
    RN --> GP8["8-bit (AL, BL, etc.)"]
    RN --> GP16["16-bit (AX, BX, etc.)"]
    RN --> GP32["32-bit (EAX, EBX, etc.)"]
    RN --> GP64["64-bit (RAX, RBX, etc.)"]
    RN --> VEC["Vector (XMM0-31, YMM0-31, ZMM0-31)"]
    RN --> SEG["Segment (CS, DS, etc.)"]
    RN --> CTRL["Control (CR0-CR8)"]
    
    TYPE --> REGTYPE["RegisterType Enum"]
    REGTYPE --> BIT8["BIT8"]
    REGTYPE --> BIT16["BIT16"]
    REGTYPE --> BIT32["BIT32"]
    REGTYPE --> BIT64["BIT64"]
    REGTYPE --> MMX["MMX"]
    REGTYPE --> XMM["XMM"]
    REGTYPE --> YMM["YMM"]
    REGTYPE --> ZMM["ZMM"]
    REGTYPE --> SEGMENT["SEGMENT"]
    REGTYPE --> CONTROL["CONTROL"]
    REGTYPE --> OPMASK["OPMASK"]
</mermaid>

The `RegisterTools` class provides several key functions:
- `ParseRn`: Converts a string to a register enum value
- `IsRn`: Checks if a string represents a valid register
- `NBits`: Determines the bit width of a register
- `GetRegisterType`: Classifies registers by type (general-purpose, vector, etc.)
- `GetRelatedRegister`: Finds related registers (e.g., RAX, EAX, AX, AL for the same register)

Sources: [VS/CSHARP/asm-tools-lib/RegisterTools.cs:68-1004]()

## Operand Parsing

The `Operand` class represents instruction operands, which can be registers, memory references, or immediate values:

```mermaid
graph TD
    OPERAND["Operand Class"] --> CONSTRUCTOR["Constructor"]
    CONSTRUCTOR --> CLASSIFY["Classify Operand Type"]
    
    CLASSIFY --> REGCHECK["Check if Register"]
    CLASSIFY --> IMMCHECK["Check if Immediate"]
    CLASSIFY --> MEMCHECK["Check if Memory Reference"]
    
    REGCHECK --> ISREG["IsReg = true"]
    IMMCHECK --> ISIMM["IsImm = true"]
    MEMCHECK --> ISMEM["IsMem = true"]
    
    OPERAND --> PROPERTIES["Properties"]
    PROPERTIES --> TYPE["Type (Ot1)"]
    PROPERTIES --> REGISTER["Rn (if register)"]
    PROPERTIES --> IMMEDIATE["Imm (if immediate)"]
    PROPERTIES --> MEMORY["Mem (if memory)"]
    PROPERTIES --> NBITS["NBits"]
    
    OPERAND --> METHODS["Methods"]
    METHODS --> SIGNEXTEND["SignExtend"]
    METHODS --> ZEROEXTEND["ZeroExtend"]
</mermaid>

The operand parsing process:
1. Attempts to parse as a register using `RegisterTools.ToRn`
2. If not a register, tries to parse as an immediate value using `AsmSourceTools.Evaluate_Constant`
3. If neither, attempts to parse as a memory reference using `AsmSourceTools.Parse_Mem_Operand`
4. Sets properties based on the operand type

Sources: [VS/CSHARP/asm-tools-lib/Operand.cs:28-170]()

## Memory Reference Parsing

Memory references in assembly (like `[ebx + 4*ecx + 10h]`) are parsed into their components:

```
(bool valid, Rn baseReg, Rn indexReg, int scale, long displacement, int nBits, string errorMessage) = Parse_Mem_Operand(token)
```

The parsing process:
1. Extracts the content between square brackets
2. Determines the size specifier (BYTE, WORD, DWORD, etc.)
3. Checks for negative displacements
4. Splits the expression on '+' characters
5. Identifies the base register, index register, scale factor, and displacement

### Memory Size Detection

The parser recognizes various memory size specifiers:
- BYTE (8 bits)
- WORD (16 bits)
- DWORD (32 bits)
- QWORD (64 bits)
- TWORD (80 bits)
- OWORD/XMMWORD (128 bits)
- YMMWORD (256 bits)
- ZMMWORD (512 bits)

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:659-915]()

## Mnemonic Recognition

AsmDude supports a comprehensive set of x86/x64 instruction mnemonics, categorized by functionality:

| Category | Examples | Count |
|----------|----------|-------|
| Data Transfer | MOV, XCHG, PUSH, POP | ~40 |
| Arithmetic | ADD, SUB, MUL, DIV, INC, DEC | ~20 |
| Logical | AND, OR, XOR, NOT | ~5 |
| Shift/Rotate | SHL, SHR, ROL, ROR | ~10 |
| Control Flow | JMP, CALL, RET, Jcc (conditional jumps) | ~50 |
| String Operations | MOVS, CMPS, SCAS, REP prefixes | ~30 |
| SIMD/Vector | Many AVX/SSE instructions | ~1000 |

The `ParseMnemonic` method identifies mnemonics from tokens, and handles special cases like repeated string instructions with prefixes (e.g., REP MOVS becomes REP_MOVS).

Sources: [VS/CSHARP/asm-tools-lib/Mnemonic.cs:29-1680]()

## Integration with IDE Features

The parsed assembly structure is used by other components in AsmDude:

```mermaid
graph TD
    PARSER["AsmSourceTools.ParseLine"] --> TOKENS["Parsed Tokens"]
    
    TOKENS --> HIGHLIGHTING["Syntax Highlighting"]
    TOKENS --> COMPLETION["Code Completion"]
    TOKENS --> FOLDING["Code Folding"]
    TOKENS --> SIGNATURE["Signature Help"]
    TOKENS --> QUICKINFO["Quick Info"]
    
    TOKENS --> LABELGRAPH["Label Graph"]
    TOKENS --> SIMULATOR["Assembly Simulator"]
    
    LABELGRAPH --> ERRORS["Error Detection"]
    SIMULATOR --> ANALYSIS["Flow Analysis"]
</mermaid>

The parsing system is foundational to AsmDude's IDE integration, providing the structured information needed for all editor features.

Sources: [VS/CSHARP/asm-tools-lib/AsmSourceTools.cs:190-308]()

---

# Page: CPU Flags and Registers

# CPU Flags and Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-dude-vsix/.editorconfig](VS/CSHARP/asm-dude-vsix/.editorconfig)
- [VS/CSHARP/asm-tools-lib/AssemblerEnum.cs](VS/CSHARP/asm-tools-lib/AssemblerEnum.cs)
- [VS/CSHARP/asm-tools-lib/Flags.cs](VS/CSHARP/asm-tools-lib/Flags.cs)
- [VS/CSHARP/asm-tools-lib/MicroArch.cs](VS/CSHARP/asm-tools-lib/MicroArch.cs)
- [VS/CSHARP/asm-tools-lib/OperandType.cs](VS/CSHARP/asm-tools-lib/OperandType.cs)

</details>



This page documents how CPU flags and registers are represented and managed in the AsmDude codebase. These components are fundamental to assembly language programming and are implemented in the AsmTools library to support syntax highlighting, code completion, and assembly code simulation.

## 1. CPU Flags

The CPU flags represent the status of the processor after operations are performed. They are stored in a special register (typically called the FLAGS register in x86 architecture) and are used for conditional branching, status checking, and controlling specific CPU behaviors.

### 1.1 Flag Representation

AsmDude represents CPU flags using the `Flags` enum in the AsmTools library, defined as a bit field where each flag is assigned a specific bit position.

```mermaid
classDiagram
    class "Flags" {
        <<enum>>
        +NONE = 0
        +CF = 1 << 0
        +PF = 1 << 1
        +AF = 1 << 2
        +ZF = 1 << 3
        +SF = 1 << 4
        +OF = 1 << 5
        +DF = 1 << 6
        +IF = 1 << 7
        +ALL = CF | PF | AF | ZF | SF | OF | DF
    }
    
    class "FlagTools" {
        +SingleFlag(Flags flags) bool
        +Parse(string str, bool strIsCapitals) Flags
        +ToString(Flags flags) string
        +GetFlags(Flags flags) IEnumerable~Flags~
        +GetFlags() IEnumerable~Flags~
    }
```

Each flag is represented with its symbolic name and serves a specific purpose:

| Flag | Bit Position | Purpose |
|------|-------------|---------|
| CF | 0 | Carry Flag - Set if an arithmetic operation generates a carry or borrow |
| PF | 1 | Parity Flag - Set if result contains an even number of 1 bits |
| AF | 2 | Auxiliary Flag - Set if an operation generates a carry from bit 3 |
| ZF | 3 | Zero Flag - Set if the result is zero |
| SF | 4 | Sign Flag - Set if the most significant bit of the result is set |
| OF | 5 | Overflow Flag - Set if signed integer operation results in overflow |
| DF | 6 | Direction Flag - Controls direction of string operations |
| IF | 7 | Interrupt Flag - Controls whether CPU responds to maskable interrupts |

Sources: [VS/CSHARP/asm-tools-lib/Flags.cs:30-85]()

### 1.2 Flag Manipulation

The `FlagTools` static class provides utility methods for working with flags:

1. **Parsing flags from strings**: Converts string representations to `Flags` enum values
2. **Converting flags to strings**: Represents flag combinations as readable strings
3. **Testing for single flags**: Determines if a flag value represents a single flag
4. **Enumerating flags**: Iterates through individual flags in a combined flag value

```mermaid
flowchart LR
    subgraph "Flag Operations"
        A["String Representation\n(e.g., 'CF', 'ZF')"] --> B["FlagTools.Parse()"]
        B --> C["Flags Enum Value"]
        C --> D["FlagTools.ToString()"]
        D --> A
        
        C --> E["FlagTools.GetFlags()"]
        E --> F["Individual Flags\n(Enumeration)"]
        
        C --> G["FlagTools.SingleFlag()"]
        G --> H["Is Single Flag?\n(Boolean)"]
    end
```

Sources: [VS/CSHARP/asm-tools-lib/Flags.cs:87-181]()

## 2. Operand Types and Registers

Assembly language operations typically work with different types of operands, including registers. AsmDude classifies operands into distinct types to support correct syntax highlighting and code completion.

### 2.1 Operand Type Classification

The codebase defines the following operand types:

```mermaid
classDiagram
    class "Ot1" {
        <<enum>>
        +reg = 1 << 0
        +mem = 1 << 1
        +imm = 1 << 2
        +UNKNOWN = 1 << 3
    }
    
    class "Ot2" {
        <<enum>>
        +reg_reg
        +reg_mem
        +reg_imm
        +mem_reg
        +...other combinations
    }
    
    class "Ot3" {
        <<enum>>
        +reg_reg_reg
        +reg_mem_reg
        +reg_imm_reg
        +...other combinations
    }
    
    class "AsmSourceTools" {
        +ToString(Ot1 ot) string
        +ToString(Ot2 ot2) string
        +ToString(Ot3 ot) string
        +SplitOt(Ot2 optup) (Ot1, Ot1)
        +MergeOt(Ot1 ot1, Ot1 ot2) Ot2
        +MergeOt(Ot1 ot1, Ot1 ot2, Ot1 ot3) Ot3
    }
```

The `Ot1` enum defines the basic operand types:
- `reg`: Register operand
- `mem`: Memory operand
- `imm`: Immediate (constant) value
- `UNKNOWN`: Unrecognized operand type

The `Ot2` and `Ot3` enums represent combinations of these basic types for operations with multiple operands.

Sources: [VS/CSHARP/asm-tools-lib/OperandType.cs:23-260]()

### 2.2 Register Classification System

While not explicitly shown in the provided code snippets, AsmDude implements a register classification system that organizes CPU registers into categories based on their size, purpose, and architecture. This classification helps with syntax highlighting and providing appropriate suggestions during code completion.

The register system likely works together with the microarchitecture definitions to provide accurate information about available registers for different CPU generations.

```mermaid
flowchart TD
    subgraph "Register Classification"
        R["CPU Register"] --> R1["General Purpose\n(e.g., RAX, EAX, AX, AL)"]
        R --> R2["SIMD Registers\n(e.g., XMM, YMM, ZMM)"]
        R --> R3["Control Registers\n(e.g., CR0, CR3)"]
        R --> R4["Debug Registers\n(e.g., DR0-DR7)"]
        R --> R5["Segment Registers\n(e.g., CS, DS, SS)"]
        R --> R6["Special Registers\n(e.g., RIP, RFLAGS)"]
    end
    
    subgraph "Architecture Support"
        M["MicroArch Enum"] --> M1["Intel Core\n(Sandy Bridge to Tiger Lake)"]
        M --> M2["Intel Xeon Phi\n(Knights Corner, Knights Landing)"]
    end
    
    M -.-> R
```

Sources: [VS/CSHARP/asm-tools-lib/MicroArch.cs:23-72]()

## 3. Integration with Assembler Dialects

Different assembler dialects may have different conventions for referring to flags and registers. AsmDude supports multiple assembler dialects through the `AssemblerEnum` type.

```mermaid
classDiagram
    class "AssemblerEnum" {
        <<enum>>
        +UNKNOWN = 0
        +MASM = 1 << 0
        +NASM_INTEL = 1 << 1
        +NASM_ATT = 1 << 2
        +ALL = NASM_INTEL | NASM_ATT | MASM
        +AUTO_DETECT = 1 << 3
    }
    
    class "AsmSourceTools" {
        +ParseAssembler(string str, bool strIsCapitals) AssemblerEnum
    }
```

The system adapts its handling of registers and flags based on the detected or configured assembler:

1. **MASM** (Microsoft Assembler): Uses a specific syntax for referring to flags and registers
2. **NASM_INTEL** (NASM with Intel syntax): Uses Intel-style operand order and register naming
3. **NASM_ATT** (NASM with AT&T syntax): Uses AT&T-style operand order with % prefix for registers

Sources: [VS/CSHARP/asm-tools-lib/AssemblerEnum.cs:23-59]()

## 4. Usage in the AsmDude System

The CPU flags and register systems are core components of the AsmTools library and are used throughout the AsmDude extension to provide:

1. **Syntax highlighting**: Correctly identifying and coloring register names in assembly code
2. **Code completion**: Suggesting appropriate registers based on instruction context
3. **Quick info tooltips**: Showing information about flags affected by instructions
4. **Assembly simulation**: Tracking flag and register states during symbolic execution

```mermaid
flowchart LR
    subgraph "AsmTools Library Components"
        F["Flags Enum\n& FlagTools"]
        R["Register System"]
        OT["Operand Types\n(Ot1, Ot2, Ot3)"]
    end
    
    subgraph "AsmDude VSIX Features"
        SH["Syntax Highlighting"]
        CC["Code Completion"]
        QI["Quick Info"]
        SIM["Assembly Simulator"]
    end
    
    F --> SH
    F --> CC
    F --> QI
    F --> SIM
    
    R --> SH
    R --> CC
    R --> QI
    R --> SIM
    
    OT --> CC
    OT --> QI
    OT --> SIM
```

This integration allows AsmDude to provide a comprehensive and accurate development experience for assembly language programming, with proper understanding of how CPU flags and registers behave in different contexts.

Sources: [VS/CSHARP/asm-tools-lib/Flags.cs](), [VS/CSHARP/asm-tools-lib/OperandType.cs]()

---

# Page: Data Definitions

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

# Page: AsmDude2 LSP Architecture

# AsmDude2 LSP Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VS/CSHARP/asm-dude-vsix/LICENSE.txt](VS/CSHARP/asm-dude-vsix/LICENSE.txt)

</details>



## Purpose and Scope

This document details the architecture of AsmDude2, which represents a significant architectural evolution from the original AsmDude extension. AsmDude2 is built around the Language Server Protocol (LSP) and provides assembly language support for Visual Studio 2022. This document focuses on the design and implementation of the LSP-based architecture, the communication between the client and server components, and how various features are implemented within this architecture.

For information about the original AsmDude Visual Studio Extension architecture, see [AsmDude Visual Studio Extension](#2).

Sources: [README.md:1-8]()

## Architectural Overview

AsmDude2 adopts the Language Server Protocol (LSP) architecture, which separates the concerns of the editor integration from the language processing logic. This represents a fundamental shift from the monolithic design of the original AsmDude extension.

```mermaid
graph TD
    subgraph "Visual Studio 2022"
        IDE["Visual Studio IDE"]
        CLIENT["AsmDude2 VS Extension<br>(LSP Client)"]
    end
    
    subgraph "Server Process"
        SERVER["AsmDude2 Language Server"]
        ASMTOOLS["Assembly Tools Library"]
    end
    
    IDE --- CLIENT
    CLIENT <-->|"LSP Protocol"| SERVER
    SERVER --- ASMTOOLS
    
    style CLIENT stroke-width:2px
    style SERVER stroke-width:2px
```

*Diagram: High-level AsmDude2 Architecture*

Sources: [README.md:2-8]()

## LSP Client Component

The LSP client is implemented as a lightweight Visual Studio 2022 extension. It serves as the bridge between Visual Studio and the language server, translating IDE events into LSP requests and displaying the server's responses in the IDE.

```mermaid
graph TD
    subgraph "LSP Client Components"
        CLIENT["AsmDude2 VS Extension"]
        CONTENTTYPE["Assembly Content Type"]
        CLIENTHANDLER["LSP Client Handler"]
        UIHANDLERS["UI Feature Handlers"]
    end

    CONTENTTYPE -->|"Registers"| CLIENT
    CLIENT -->|"Initializes"| CLIENTHANDLER
    CLIENTHANDLER -->|"Populates"| UIHANDLERS

    subgraph "UI Feature Handlers"
        SYNTAXUI["Syntax Highlighting"]
        COMPLETIONUI["Code Completion UI"]
        HOVERUI["Hover Information"]
        SIGNATUREUI["Signature Help UI"]
        FOLDINGUI["Code Folding UI"]
    end
    
    UIHANDLERS --- SYNTAXUI
    UIHANDLERS --- COMPLETIONUI
    UIHANDLERS --- HOVERUI
    UIHANDLERS --- SIGNATUREUI
    UIHANDLERS --- FOLDINGUI
    
    CLIENTHANDLER <-->|"LSP Protocol"| SERVER["Language Server"]
```

*Diagram: LSP Client Component Architecture*

The client component is responsible for:

1. Registering assembly language content types with Visual Studio
2. Establishing and maintaining the connection to the language server
3. Translating Visual Studio editor events to LSP requests
4. Processing LSP notifications and responses to update the UI
5. Providing Visual Studio-specific UI for features like syntax highlighting, code completion, etc.

Sources: [README.md:2-8](), [README.md:14-47]()

## LSP Server Component

The LSP server contains the core language intelligence for assembly language. It processes requests from the client and provides language features such as syntax highlighting, code completion, signature help, etc.

```mermaid
graph TD
    CLIENT["LSP Client"] <-->|"LSP Protocol"| SERVER["AsmDude2 Language Server"]
    
    subgraph "Language Server Components"
        SERVER --- PARSER["Assembly Parser"]
        SERVER --- KEYWORD["Keyword Provider"]
        SERVER --- DESCPROVIDER["Description Provider"]
        SERVER --- COMPLETION["Completion Provider"]
        SERVER --- SIGNATURE["Signature Help Provider"]
        SERVER --- HIGHLIGHT["Syntax Highlighting Provider"]
        SERVER --- FOLDING["Code Folding Provider"]
    end
    
    PARSER --- ASMDATA["AsmDudeData.xml"]
    DESCPROVIDER --- ASMDATA
    KEYWORD --- ASMDATA
    
    subgraph "Assembly Models"
        INSTRUCTION["Instruction Model"]
        REGISTER["Register Model"]
        DIRECTIVE["Directive Model"]
    end
    
    PARSER --> INSTRUCTION
    PARSER --> REGISTER
    PARSER --> DIRECTIVE
```

*Diagram: LSP Server Component Architecture*

The server component includes:

1. A language parser for assembly code
2. Providers for different language features (completion, highlighting, etc.)
3. Access to assembly language data definitions (instructions, registers, etc.)
4. Processing logic for each language feature

The server uses an XML data file (`AsmDudeData.xml`) that contains descriptions for mnemonics, which can be modified by users to customize the information provided in tooltips.

Sources: [README.md:22-27]()

## LSP Communication Flow

This diagram illustrates the communication flow between the Visual Studio extension and the language server using the Language Server Protocol.

```mermaid
sequenceDiagram
    participant IDE as Visual Studio
    participant Client as AsmDude2 VS Extension
    participant Server as AsmDude2 Language Server
    
    IDE->>Client: Load assembly file
    Client->>Server: Initialize request
    Server-->>Client: Initialize response
    
    Client->>Server: textDocument/didOpen
    Server->>Server: Parse document
    Server-->>Client: textDocument/publishDiagnostics
    
    IDE->>Client: User triggers completion
    Client->>Server: textDocument/completion
    Server->>Server: Generate completions
    Server-->>Client: Completion items
    Client-->>IDE: Display completions
    
    IDE->>Client: User hovers over mnemonic
    Client->>Server: textDocument/hover
    Server->>Server: Find description
    Server-->>Client: Hover content
    Client-->>IDE: Display description
    
    IDE->>Client: User types instruction parameter
    Client->>Server: textDocument/signatureHelp
    Server->>Server: Find signature info
    Server-->>Client: Signature help
    Client-->>IDE: Display signature help
```

*Diagram: LSP Communication Flow*

The LSP communication involves:

1. Initialization between client and server
2. Document management (open, change, close)
3. Feature-specific requests (completion, hover, signature help)
4. Notifications and responses between client and server

Sources: [README.md:2-8](), [README.md:14-47]()

## Feature Implementation

AsmDude2 implements several features for assembly language development, leveraging the LSP architecture.

### Syntax Highlighting and Code Folding

Syntax highlighting is implemented for various assembly language constructs, including instruction mnemonics, registers, directives, and more. The extension supports x86 and x64 instruction sets, as well as SSE, AVX, AVX2, Xeon-Phi (Knights Corner), and AVX-512 instructions.

Code folding allows collapsing sections of assembly code for better readability.

Sources: [README.md:15-19]()

### Code Descriptions (Hover Information)

When hovering over a mnemonic, a popup displays descriptions of the instruction. These descriptions are sourced from the `AsmDudeData.xml` file, which can be customized by users.

```mermaid
graph LR
    IDE["Visual Studio Editor"] -->|"Hover event"| CLIENT["LSP Client"]
    CLIENT -->|"textDocument/hover"| SERVER["LSP Server"]
    SERVER -->|"Look up"| XML["AsmDudeData.xml"]
    XML -->|"Return description"| SERVER
    SERVER -->|"Hover response"| CLIENT
    CLIENT -->|"Display tooltip"| IDE
```

*Diagram: Hover Feature Implementation*

Currently, there is a known issue where the tooltip does not properly display Markdown formatting.

Sources: [README.md:22-31]()

### Code Completion

Code completion provides suggestions for assembly language keywords as users type. The completion lists are refined based on context.

Sources: [README.md:33-38]()

### Signature Help

Signature help (also called Parameter Info) displays the signature of an instruction in a tooltip when a user begins typing parameters. It highlights the current parameter as the user types and moves through parameters.

Sources: [README.md:40-46]()

## Benefits of LSP Architecture

The LSP-based architecture offers several advantages over the monolithic design of the original AsmDude:

1. **Separation of Concerns**: Cleanly separates the UI integration from language processing logic
2. **Potential for Multi-Editor Support**: The language server could potentially be used with other editors that support LSP
3. **Improved Maintainability**: Components can be developed and tested independently
4. **Performance**: Processing can happen in a separate process, potentially improving responsiveness
5. **Standardization**: Uses a standardized protocol for client-server communication

```mermaid
graph TD
    subgraph "Benefits"
        B1["Separation of Concerns"]
        B2["Multi-Editor Potential"]
        B3["Improved Maintainability"]
        B4["Performance"]
        B5["Standardization"]
    end
    
    subgraph "Challenges"
        C1["Feature Parity with Original"]
        C2["Markdown Support in Tooltips"]
        C3["Debug Window Integration"]
        C4["Performance with Large Files"]
    end
    
    LSP["AsmDude2 LSP Architecture"] --- B1
    LSP --- B2
    LSP --- B3
    LSP --- B4
    LSP --- B5
    
    LSP --- C1
    LSP --- C2
    LSP --- C3
    LSP --- C4
```

*Diagram: Benefits and Challenges of LSP Architecture*

Sources: [README.md:2-8]()

## Current Limitations and Future Development

AsmDude2 is still evolving, with some features from the original AsmDude yet to be implemented:

### Known Issues

1. The LSP client extension for Visual Studio 2022 does not properly display Markdown in tooltips
2. The Debug window does not trigger requests to the LSP
3. Large files (+10K lines) may not be handled gracefully by the LSP

### Planned Enhancements

| Feature | Description |
|---------|-------------|
| Sapphire Rapids Instructions | Update instruction set for Sapphire Rapids |
| AMX Support | Add support for Advanced Matrix Extensions |
| Label Analysis | Restore label analysis feature from original AsmDude |
| AsmSim | Restore assembly simulator from original AsmDude |
| Hyperlinks in Mnemonics | Restore hyperlink functionality in mnemonics |

Sources: [README.md:58-84]()

## Conclusion

AsmDude2 represents a significant architectural evolution from the original AsmDude extension, adopting the Language Server Protocol to separate UI concerns from language processing. While some features from the original extension are still being ported, the new architecture provides a foundation for better maintainability and potential multi-editor support in the future.

Sources: [README.md:1-8]()

---

# Page: Documentation Tools

# Documentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Go/.idea/Go.iml](Go/.idea/Go.iml)
- [Go/LoadIntelDoc/.idea/.gitignore](Go/LoadIntelDoc/.idea/.gitignore)
- [Go/LoadIntelDoc/Main.go](Go/LoadIntelDoc/Main.go)
- [VS/Python/intel-doc-2-md/copy.cmd](VS/Python/intel-doc-2-md/copy.cmd)
- [VS/Python/intel-doc-2-md/get-pip.py](VS/Python/intel-doc-2-md/get-pip.py)
- [VS/Python/intel-doc-2-md/intel-doc-2-md.pyproj](VS/Python/intel-doc-2-md/intel-doc-2-md.pyproj)
- [VS/Python/intel-doc-2-md/inteldoc2md/__init__.py](VS/Python/intel-doc-2-md/inteldoc2md/__init__.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/parser.py](VS/Python/intel-doc-2-md/inteldoc2md/parser.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/pile.py](VS/Python/intel-doc-2-md/inteldoc2md/pile.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/writer.py](VS/Python/intel-doc-2-md/inteldoc2md/writer.py)
- [VS/Python/intel-doc-2-md/main.py](VS/Python/intel-doc-2-md/main.py)
- [VS/Python/intel-doc-2-md/pile/__init__.py](VS/Python/intel-doc-2-md/pile/__init__.py)
- [VS/Python/intel-doc-2-md/pile/pile.py](VS/Python/intel-doc-2-md/pile/pile.py)
- [VS/Python/intel-doc-2-md/resources/architecture-instruction-set-extensions-programming-reference-selection.pdf](VS/Python/intel-doc-2-md/resources/architecture-instruction-set-extensions-programming-reference-selection.pdf)
- [VS/Python/intel-doc-2-md/resources/make.sh](VS/Python/intel-doc-2-md/resources/make.sh)
- [VS/Python/intel-doc-2-md/run.cmd](VS/Python/intel-doc-2-md/run.cmd)

</details>



This document describes the tools and processes used to generate technical documentation from Intel instruction manuals for the AsmDude system. These tools automate the extraction and conversion of assembly instruction information from PDF format to structured Markdown files, which are then used in the AsmDude documentation.

## Overview

The documentation tooling consists primarily of a Python-based PDF parsing and conversion system that extracts instruction specifications, descriptions, operations, and other details from Intel architecture manuals. This automated extraction ensures that instruction documentation is accurate and comprehensive, while maintaining a consistent format.

Sources: [VS/Python/intel-doc-2-md/main.py](), [VS/Python/intel-doc-2-md/inteldoc2md/writer.py:15-17]()

## System Architecture

The documentation generation system follows a structured pipeline from source PDF documents to formatted Markdown files.

### Documentation Generation Workflow

```mermaid
flowchart TD
    PDF["Intel PDF Manual"] --> Parser["PDF Parser"]
    Parser --> Piles["Content Piles"]
    Piles --> Writer["Markdown Writer"]
    Writer --> MD["Markdown Files"]
    MD --> Wiki["AsmDude Wiki Documentation"]
    
    subgraph "PDF Processing"
        Parser
        Piles
    end
    
    subgraph "Document Generation"
        Writer
        MD
    end
```

Sources: [VS/Python/intel-doc-2-md/main.py:21-28](), [VS/Python/intel-doc-2-md/inteldoc2md/parser.py]()

### Component Relationships

```mermaid
classDiagram
    class Parser {
        _document
        _device
        _interpreter
        _pages
        extract()
        parse()
        _read_file()
        _prepare_tools()
        _parse_page()
    }
    
    class Pile {
        verticals
        horizontals
        texts
        images
        parse_layout()
        split_piles()
        _get_instruction()
        _is_table()
        _is_opcode_table()
        gen_markdown()
    }
    
    class Writer {
        source
        write()
        close_file()
        _cleanup_hyphens()
        _find_prev_opcode_table()
        _find_next_opcode_table()
    }
    
    Parser --> Pile : creates
    Pile --> Writer : provides content to
    Writer --> "Markdown Files" : outputs
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/parser.py](), [VS/Python/intel-doc-2-md/inteldoc2md/pile.py](), [VS/Python/intel-doc-2-md/inteldoc2md/writer.py]()

## PDF Parsing System

The PDF parsing component uses the pdfminer library to extract content from Intel instruction manuals. It processes the PDF layout and organizes the content into "piles" that can be further processed.

### Parser Component

The Parser component (`inteldoc2md/parser.py`) is responsible for:

1. Opening and reading PDF files
2. Extracting pages using PDFMiner
3. Processing page layouts
4. Creating Pile objects to organize the extracted content

```python
# Key functionality
def extract(self, page_num_start=None, page_num_end=None):
    # Extracts pages from PDF document
    
def parse(self, page_num=None):
    # Parses extracted pages into piles
    # Returns list of piles
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/parser.py:21-76]()

### Content Organization

The core of the system is the `Pile` class, which organizes PDF content elements (text, tables, images) into structured collections that can be analyzed and processed.

```mermaid
flowchart TD
    A["PDF Page Layout"] --> B["MyPile.parse_layout()"]
    B --> C["Content Categorization"]
    C --> D1["Text Elements"]
    C --> D2["Table Elements"]
    C --> D3["Image Elements"]
    D1 --> E["Instruction Detection"]
    D2 --> F["Table Structure Analysis"]
    E --> G["Content Piles"]
    F --> G
    D3 --> G
    G --> H["Markdown Generation"]
```

The system detects instruction headings, descriptions, and related tables using format analysis and positioning within the PDF. Tables are particularly important for capturing instruction encoding details and opcodes.

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:19-162](), [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:235-264]()

## Markdown Generation

After parsing and organizing the content, the Writer component converts the structured data into Markdown files, one per instruction.

### Writer Component

The Writer (`inteldoc2md/writer.py`) handles:

1. Generating Markdown from the parsed piles
2. Formatting instruction details properly
3. Cleaning up text (handling hyphens, formatting)
4. Saving files with appropriate names

```python
# Key functionality
def write(self, piles):
    # Processes piles and generates markdown
    
def close_file(self, instruction, markdown):
    # Saves a markdown file for an instruction
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/writer.py:90-159]()

### Markdown Content Structure

The generated Markdown follows a consistent structure for each instruction:

| Section | Content |
|---------|---------|
| Header | Instruction name and brief description |
| Description | Detailed explanation of the instruction |
| Operation | Pseudocode showing instruction operation |
| Instruction Operand Encoding | Table showing operand encoding details |
| Flags Affected | Description of flag register effects |
| Exceptions | Details on exceptions the instruction may cause |

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:316-456]()

### Table Processing

The system has specialized handling for instruction tables, particularly opcode tables which are critical for instruction documentation.

```mermaid
flowchart TD
    A["Table Detection"] --> B["Table Structure Analysis"]
    B --> C["Row/Column Coordinates"]
    C --> D["Cell Content Extraction"]
    D --> E["Analyze Table Type"]
    E --> F1["Opcode Table"]
    E --> F2["Operand Encoding Table"]
    F1 --> G["Markdown Table Generation"]
    F2 --> G
```

The system detects table boundaries, extracts cell contents, and converts complex PDF tables into clean Markdown tables.

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:458-648]()

## Usage Process

The documentation generation process follows these steps:

1. Obtain the Intel architecture manual PDFs
2. (Optional) Use `resources/make.sh` to extract relevant pages
3. Run the conversion tool with `main.py` pointing to the source PDF
4. Generated Markdown files are created in the `output` directory
5. Files are copied to the AsmDude wiki documentation folder

### Command Line Usage

```
python main.py path/to/intel/manual.pdf
```

The system can also be configured to process specific page ranges:

```python
# To extract a selected range of pages
parser.extract(start_page, end_page)
```

Sources: [VS/Python/intel-doc-2-md/main.py:1-33](), [VS/Python/intel-doc-2-md/run.cmd](), [VS/Python/intel-doc-2-md/copy.cmd]()

## Alternative Text Extraction Tool

The repository also contains a Go-based tool for simpler PDF text extraction, which may be used for preliminary analysis of documentation files.

```mermaid
flowchart LR
    A["PDF Document"] --> B["Go Text Extractor"]
    B --> C["Raw Text Output"]
```

This tool uses the UniDoc PDF library to extract text content from PDFs but doesn't handle structure and formatting like the Python-based system.

Sources: [Go/LoadIntelDoc/Main.go:46-93]()

## Integration with AsmDude

The generated Markdown files are used to provide comprehensive instruction documentation for the AsmDude extension, enabling features like:

1. Quick information tooltips for instructions
2. Detailed instruction reference
3. Syntax highlighting based on instruction properties
4. Operand validation based on instruction specifications

This automated documentation extraction ensures that AsmDude's instruction reference stays accurate and complete, based directly on official Intel specifications.