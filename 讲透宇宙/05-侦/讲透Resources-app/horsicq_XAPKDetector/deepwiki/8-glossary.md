<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XAPKDetector · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [global.h](global.h)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and domain concepts used within the XAPKDetector project. It serves as a reference for onboarding engineers to understand the relationship between architectural concepts and their implementation in the code.

## System Architecture Concepts

XAPKDetector is built on a modular architecture using Git submodules. This design decouples the core analysis logic from the user interface and platform-specific implementations.

### Core Engine Terms

| Term | Definition | Primary Code Entity |
|:---|:---|:---|
| **SpecAbstract** | The base abstraction layer for all file-type detection. It defines how signatures are applied to binary data. | `SpecAbstract` submodule [[.gitmodules:7-9]()] |
| **XScanEngine** | The central coordinator for scanning operations. It manages multi-threading and aggregates results from various parsers. | `XScanEngine` submodule [[.gitmodules:151-153]()] |
| **DIE (Detect-It-Easy)** | A scripting-based signature system used to identify compilers, linkers, and packers. | `die_script` [[.gitmodules:112-114]()], `die_widget` [[.gitmodules:142-144]()] |
| **XBinary** | The foundation class for all file format parsing, providing safe access to file offsets, virtual addresses, and memory mapping. | `Formats` submodule [[.gitmodules:1-3]()] |
| **Virtual Record** | A logical file representation within an archive (like an APK) that can be analyzed as if it were a standalone file on disk. | `XArchive` [[.gitmodules:10-12]()] |

**Sources:** [[.gitmodules:1-153]()]

### UI and Interaction Terms

| Term | Definition | Primary Code Entity |
|:---|:---|:---|
| **Widget-Engine Split** | A design pattern where the UI logic (`Widget`) is strictly separated from the data processing logic (`Core`). | e.g., `XDisasmView` vs `XDisasmCore` [[.gitmodules:58-60, 154-156]()] |
| **XOptions** | The configuration management system that handles global settings stored in `xapkd.ini`. | `XOptions` submodule [[.gitmodules:16-18]()], `global.h:31` [[global.h:31-31]()] |
| **XShortcuts** | The keyboard shortcut management system, persisting user-defined keys to `shortcuts.ini`. | `XShortcuts` submodule [[.gitmodules:61-63]()], `global.h:32` [[global.h:32-32]()] |

**Sources:** [[.gitmodules:16-63](), [global.h:31-32]()]

## Natural Language to Code Mapping

The following diagrams map common domain concepts to the specific code entities that implement them.

### Analysis Pipeline Mapping
This diagram shows how a "File Scan" request moves from the user interface through the detection logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests 'Scan'"]
        B["Identify File Type"]
        C["Extract Signatures"]
    end

    subgraph "Code Entity Space"
        A --> D["GuiMainWindow"]
        D --> E["XScanEngine::scanDevice()"]
        E --> F["SpecAbstract::process()"]
        F --> G["die_script::evaluate()"]
        G --> H["signatures/crypto.db"]
    end
```
**Sources:** [[.gitmodules:7-9, 67-69, 112-114, 151-153]()]

### Binary Inspection Mapping
This diagram maps the conceptual "Binary Tools" to their respective submodules and classes.

```mermaid
graph LR
    subgraph "Conceptual Tool"
        T1["Hex Editor"]
        T2["Disassembler"]
        T3["Archive Browser"]
        T4["Entropy Map"]
    end

    subgraph "Code Implementation"
        T1 --- C1["XHexEdit / XHexView"]
        T2 --- C2["XDisasmView / XCapstone"]
        T3 --- C3["archive_widget / XArchive"]
        T4 --- C4["XEntropyWidget / XQwt"]
    end
```
**Sources:** [[.gitmodules:10-12, 28-30, 40-42, 46-48, 52-57, 64-66]()]

## Submodule Directory

The project relies on over 50 submodules. Below are the most critical ones for an onboarding engineer.

| Submodule Name | Purpose | Implementation Detail |
|:---|:---|:---|
| `Formats` | Core file format parsing logic. | Implements `XBinary`, `XELF`, `XMACH`, etc. [[.gitmodules:1-3]()] |
| `XDEX` | Dalvik Executable (Android) parser. | Handles `.dex` files within APKs. [[.gitmodules:13-15]()] |
| `XArchive` | Generic archive handling (ZIP, APK, IPA). | Provides the `XArchive` class for decompression. [[.gitmodules:10-12]()] |
| `XYara` | Integration with the YARA pattern matching engine. | Used for advanced malware/signature detection. [[.gitmodules:136-138]()] |
| `XDemangle` | C++ symbol demangling. | Supports LLVM and GCC (cppfilt) backends. [[.gitmodules:70-72]()] |
| `XStyles` | Application theming and QSS. | Manages dark/light modes and custom Qt skins. [[.gitmodules:19-21]()] |
| `XTranslation` | Internationalization (i18n). | Contains `.ts` and `.qm` files for multi-language support. [[.gitmodules:22-24]()] |
| `XInfoDB` | Internal database for symbol and type information. | Stores metadata during deep analysis. [[.gitmodules:100-102]()] |

**Sources:** [[.gitmodules:1-165]()]

## Application Constants

Defined in `global.h`, these constants govern the application's identity and filesystem footprint.

*   **`X_APPLICATIONDISPLAYNAME`**: "XAPKDetector" [[global.h:26-26]()]
*   **`X_APPLICATIONNAME`**: "xapkd" [[global.h:27-27]()]
*   **`X_OPTIONSFILE`**: "xapkd.ini" (Storage for `XOptions`) [[global.h:31-31]()]
*   **`X_SHORTCUTSFILE`**: "shortcuts.ini" (Storage for `XShortcuts`) [[global.h:32-32]()]

**Sources:** [[global.h:26-32]()]