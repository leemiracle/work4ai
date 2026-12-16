<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 6 AsmDude2 LSP Architecture · fetched 2026-11-16 -->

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

