<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 7 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/main/help/help/topics/ntrghidra/help.html](src/main/help/help/topics/ntrghidra/help.html)

</details>



This section provides reference materials for NTRGhidra, including licensing information and help resources. These materials serve as supplementary documentation for users and developers.

For information about building the project and development setup, see [Development Guide](#5). For advanced implementation details, see [Advanced Topics](#6).

## Help System Integration

NTRGhidra integrates with Ghidra's built-in help system to provide contextual documentation. The help content is located in [src/main/help/help/topics/ntrghidra/help.html:1-24]() and is accessible through Ghidra's standard help interface.

### Help File Structure

```mermaid
graph TB
    GhidraHelp["Ghidra Help System"]
    HelpIndex["Help Index<br/>(Built-in)"]
    NTRHelp["NTRGhidra Help Topic<br/>help.html"]
    HelpAnchor["#HelpAnchor<br/>(Named Anchor)"]
    CSS["DefaultStyle.css<br/>(Shared Styles)"]
    
    GhidraHelp --> HelpIndex
    HelpIndex --> NTRHelp
    NTRHelp --> HelpAnchor
    NTRHelp --> CSS
    
    subgraph "help/topics/ntrghidra/"
        NTRHelp
    end
    
    subgraph "help/shared/"
        CSS
    end
```

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24]()

### Help Content Location

The help file follows Ghidra's standard help topic structure:

| Component | Value | Purpose |
|-----------|-------|---------|
| **Directory** | `src/main/help/help/topics/ntrghidra/` | Topic-specific directory |
| **File** | `help.html` | Main help content |
| **Anchor** | `HelpAnchor` | Default navigation target |
| **Stylesheet** | `help/shared/DefaultStyle.css` | Consistent styling with Ghidra |
| **Format** | HTML 4.01 Transitional | Ghidra-compatible markup |

The help file is packaged with the extension and becomes available in Ghidra's help menu after installation. Users can access it by:
- Selecting **Help → Contents** from Ghidra's menu bar
- Navigating to the NTRGhidra section in the help index
- Pressing **F1** when using NTRGhidra features (context-sensitive help)

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24]()

### Current Help Status

The current help file at [src/main/help/help/topics/ntrghidra/help.html:17-21]() is a skeleton template. The file structure is in place, but substantive content has not been added. The template indicates:

> "This is a simple skeleton help topic. For a better description of what should and should not go in here, see the 'sample' Ghidra extension in the Extensions/Ghidra directory"

Future enhancements may expand this help content to include:
- Quick start guide for loading NDS ROMs
- Overlay management instructions
- Hardware register reference tables
- Troubleshooting common issues

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:17-21]()

## License Information

NTRGhidra is distributed under the Apache License 2.0, a permissive open-source license that allows for both commercial and non-commercial use.

```mermaid
graph LR
    License["Apache License 2.0"]
    Terms["Terms & Conditions<br/>Sections 1-9"]
    Grant["Copyright Grant<br/>Section 2"]
    Patent["Patent Grant<br/>Section 3"]
    Redistribution["Redistribution Rules<br/>Section 4"]
    Warranty["Warranty Disclaimer<br/>Section 7"]
    Liability["Liability Limitation<br/>Section 8"]
    
    License --> Terms
    Terms --> Grant
    Terms --> Patent
    Terms --> Redistribution
    Terms --> Warranty
    Terms --> Liability
```

**Sources**: [LICENSE:1-202]()

### Key License Provisions

| Provision | Description |
|-----------|-------------|
| **Copyright Grant** | Grants perpetual, worldwide, non-exclusive, royalty-free rights to use, modify, and distribute |
| **Patent Grant** | Grants patent rights for contributions, with termination clause for patent litigation |
| **Redistribution** | Allows redistribution with modifications, requires license inclusion and change notices |
| **Attribution** | Requires retention of copyright, patent, trademark notices in redistributed source |
| **Warranty** | Software provided "AS IS" without warranties of any kind |
| **Liability** | Contributors not liable for damages arising from use of the software |

**Sources**: [LICENSE:66-174]()

For the complete license text and detailed terms, see [License](#7.1).

## Documentation Structure

NTRGhidra's documentation is organized across multiple formats to serve different user needs:

```mermaid
graph TB
    Docs["NTRGhidra Documentation"]
    
    subgraph "Wiki Documentation"
        Wiki["GitHub Wiki"]
        GettingStarted["Getting Started"]
        Architecture["Architecture"]
        HardwareRef["Hardware Reference"]
        DevGuide["Development Guide"]
        Advanced["Advanced Topics"]
    end
    
    subgraph "In-Extension Resources"
        HelpSystem["Ghidra Help System<br/>help.html"]
    end
    
    subgraph "Repository Files"
        README["README.md"]
        LicenseFile["LICENSE"]
        IssueTemplates[".github/ISSUE_TEMPLATE/"]
    end
    
    subgraph "Source Code Documentation"
        JavaDoc["Inline JavaDoc"]
        Comments["Code Comments"]
    end
    
    Docs --> Wiki
    Docs --> HelpSystem
    Docs --> Repository
    Docs --> JavaDoc
    
    Wiki --> GettingStarted
    Wiki --> Architecture
    Wiki --> HardwareRef
    Wiki --> DevGuide
    Wiki --> Advanced
    
    Repository --> README
    Repository --> LicenseFile
    Repository --> IssueTemplates
    
    SourceCode --> JavaDoc
    SourceCode --> Comments
```

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

### Documentation Access Points

| Documentation Type | Location | Purpose | Audience |
|-------------------|----------|---------|----------|
| **Wiki** | GitHub repository wiki | Comprehensive guides and architecture documentation | All users |
| **Help System** | Ghidra Help menu | Context-sensitive assistance | End users |
| **README** | Repository root | Quick start and installation | New users |
| **LICENSE** | Repository root | Legal terms and conditions | All users |
| **Issue Templates** | `.github/ISSUE_TEMPLATE/` | Structured bug reports and feature requests | Contributors |
| **Source Comments** | Java source files | Implementation details | Developers |

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

## Additional Resources

For further information beyond this reference section:

- **Installation**: See [Installation](#2.1) for setup instructions
- **Usage**: See [Loading NDS ROMs](#2.2) for ROM analysis workflows  
- **Development**: See [Building from Source](#5.1) for development environment setup
- **Contributing**: See [Contributing](#5.3) for contribution guidelines
- **Function Databases**: See [Function Identification Database](#6.1) for library function detection

**Sources**: [src/main/help/help/topics/ntrghidra/help.html:1-24](), [LICENSE:1-202]()

---

