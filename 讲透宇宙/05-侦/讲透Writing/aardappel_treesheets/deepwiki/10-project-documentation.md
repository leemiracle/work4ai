<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 10 Project Documentation · fetched 2026-11-12 -->

# Project Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- TODO.txt
- TS/docs/donations.html
- TS/readme.html

</details>



This page provides an overview of TreeSheets project documentation, development processes, and sources of information for contributors and maintainers. For specific planned features and enhancement ideas, see [Roadmap and TODO](#10.1). For current bugs and platform-specific issues, see [Known Issues](#10.2).

## Purpose and Scope

This documentation covers:

- **Project structure**: Organization of source code, resources, and documentation.
- **Development processes**: Version management, release workflows, and CI/CD.
- **Contributing guidelines**: Code standards and submission requirements.
- **Documentation sources**: Where to find information about features, bugs, and development plans.

For build system configuration, see [Build Configuration](#5.1). For CI/CD implementation details, see [CI/CD Pipeline](#5.3).

## Project Structure

TreeSheets follows a clear directory organization that separates source code, user-facing resources, and platform-specific files.

### Directory Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/<br/>C++ Source Code"]
    Root --> TS["TS/<br/>User-Facing Files"]
    Root --> Github[".github/<br/>CI/CD Workflows"]
    Root --> Config["Build Configuration"]
    
    Src --> MainCpp["main.cpp<br/>Application Entry"]
    Src --> Headers["*.h Headers"]
    Src --> Impl["Implementation Files"]
    
    TS --> Docs["docs/<br/>Documentation"]
    TS --> Examples["examples/<br/>Tutorial Files"]
    TS --> Images["images/<br/>UI Resources"]
    TS --> Scripts["scripts/<br/>Lobster Scripts"]
    TS --> Translations["translations/<br/>Gettext Catalogs"]
    
    Config --> CMake["CMakeLists.txt"]
    Config --> TODO["TODO.txt"]
    Config --> README["README.md"]
```

**Sources:** [TODO.txt:1-176](), [TS/readme.html:211-244]()

### Key Directories

| Directory | Purpose | Install Location |
|-----------|---------|------------------|
| `src/` | C++ source code (headers and implementation) | Compiled into executable |
| `TS/docs/` | User documentation (HTML files) | Application Doc Dir |
| `TS/examples/` | Tutorial and example files | Application Doc Dir |
| `TS/images/` | Icons, toolbar images, UI resources | Application Data Dir |
| `TS/scripts/` | Lobster script examples | Application Data Dir |
| `TS/translations/` | Compiled `.mo` translation catalogs | Platform-specific locale paths |

**Sources:** [TS/readme.html:211-244](), [TODO.txt:65-65]()

## Version Management

TreeSheets uses a versioning scheme that tracks both major releases and continuous development. The native file format version is managed independently of the application version to ensure backward compatibility.

### File Format Versioning
The `.cts` binary format uses a specific version identifier to manage the structure of serialized `Cell` and `Grid` objects.

```mermaid
graph LR
    subgraph "File Structure Persistence"
        Header["magic: 'TSFF'"]
        Ver["version_id"]
    end
    
    Ver --> Reader["Document::Load"]
    Reader --> CellData["class Cell"]
    Reader --> GridData["class Grid"]
    Reader --> ImageData["class Image"]
```

**Sources:** [TODO.txt:77-80](), [TODO.txt:138-141]()

## Development Workflow

### Contributing Process

TreeSheets follows specific contribution guidelines to maintain code quality and consistency.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repository"
    participant PR as "Pull Request"
    participant CI as "GitHub Actions"
    participant Review as "Code Review"
    participant Master as "master Branch"
    
    Dev->>Fork: Clone & create branch
    Dev->>Fork: Implement changes
    Note over Dev,Fork: Follow existing code style<br/>No over-engineering<br/>Extensive testing
    Dev->>PR: Submit pull request
    PR->>CI: Trigger build pipeline
    Review->>PR: Review code quality
    Note over Review: Check: format, style, performance,<br/>economic features
    Review-->>Dev: Request changes or approve
    Dev->>PR: Address feedback
    PR->>Master: Merge if approved
```

**Sources:** [TODO.txt:1-176](), [TS/readme.html:241-242]()

### Code Standards

Contributors should adhere to the following principles based on the codebase philosophy:

| Principle | Description |
|-----------|-------------|
| **Format consistency** | Match existing formatting and naming conventions. |
| **Code style** | Use non-redundant style—avoid copy-pasting and needless abstractions. |
| **Feature economy** | New UI elements have cost; features for few users may not belong in master [TODO.txt:168-170](). |
| **Performance** | Performance is critical; TreeSheets aims to use minimal memory (e.g., 5MB for 100 pages) [TS/readme.html:233-236](). |

**Sources:** [TS/readme.html:233-236](), [TODO.txt:168-170]()

## Documentation Sources

### Primary Documentation

| Resource | Location | Purpose |
|----------|----------|---------|
| **TODO.txt** | Repository root | Future features, known issues, development notes [TODO.txt:1-176]() |
| **TS/readme.html** | User-facing | Download links, feature overview [TS/readme.html:1-244]() |
| **TS/docs/donations.html** | History | Sponsor information and historical project support [TS/docs/donations.html:1-68]() |

### Development Notes

The `TODO.txt` file contains unstructured development notes organized into categories, including platform-specific bug tracking and future scripting API improvements.

```mermaid
graph TD
    "TODO.txt" --> "Feature Requests"
    "TODO.txt" --> "Known Bugs"
    "TODO.txt" --> "Scripting System"
    
    "Feature Requests" --> "JSON export"
    "Feature Requests" --> "Spellchecker"
    "Feature Requests" --> "Excel style formulas"
    
    "Known Bugs" --> "OSX: IME input"
    "Known Bugs" --> "Linux: Undo log fix"
    "Known Bugs" --> "Windows: Debug messages"
    
    "Scripting System" --> "ts_goto_child error handling"
```

**Sources:** [TODO.txt:1-176](), [TODO.txt:3-3](), [TODO.txt:50-52](), [TODO.txt:55-55](), [TODO.txt:96-96](), [TODO.txt:138-138](), [TODO.txt:160-160]()

## Project Metadata

### Author and Copyright

- **Author**: Wouter van Oortmerssen [TS/readme.html:244]()
- **Copyright**: Historically supported by donations 2008-2018. The total amount donated from 2008 to 2018 was $2007 [TS/docs/donations.html:61-62]().
- **License**: Open Source [TS/readme.html:158]()

**Sources:** [TS/readme.html:244](), [TS/docs/donations.html:61-62]()

### Supported Localizations

TreeSheets supports several languages via Gettext. Localized documentation and tutorial files are provided in the distribution.
- English (default) [TS/readme.html:1]()

For detailed translation information, see [Supported Languages](#6.2) and [Translation Workflow](#6.3). For information on how to manage external file imports or export formats like JSON and XML, see [Roadmap and TODO](#10.1).

**Sources:** [TODO.txt:10-14](), [TODO.txt:77-78](), [TODO.txt:138-138]()

---

