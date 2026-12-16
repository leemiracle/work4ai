<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 2 AsmDude Visual Studio Extension · fetched 2026-11-16 -->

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

