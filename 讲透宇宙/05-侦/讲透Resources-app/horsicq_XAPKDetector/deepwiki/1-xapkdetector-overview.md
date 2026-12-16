<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XAPKDetector · page 1 XAPKDetector Overview · fetched 2026-11-16 -->

# XAPKDetector Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [global.h](global.h)

</details>



**XAPKDetector** is a cross-platform (Windows, Linux, macOS) analysis tool designed to identify build tools, libraries, and protection mechanisms within Android-related files, specifically APK and DEX formats [[README.md:6-9]](). It serves as a specialized frontend for a vast ecosystem of binary analysis libraries, providing both a graphical user interface and a headless command-line interface.

The project is built on the Qt framework and leverages an extensive micro-repository architecture consisting of over 50 git submodules [[.gitmodules:1-165]](). This modular design allows XAPKDetector to share core scanning, parsing, and visualization components with other tools in the "Detect-It-Easy" (DIE) family.

### Key Capabilities

*   **Deep Static Analysis**: Identification of compilers, obfuscators, packers, and third-party SDKs using the `Detect-It-Easy` scripting engine [[.gitmodules:112-114]]() and `XYara` rule matching [[.gitmodules:136-138]]().
*   **Multi-Format Support**: Native parsing of Android-specific formats (DEX, APK) as well as standard binary formats (ELF, PE, Mach-O) via the `Formats` and `XDEX` submodules [[.gitmodules:1-3]]() [[.gitmodules:13-15]]().
*   **Interactive Inspection**: Advanced visualization tools including Hex editors, Disassemblers, Entropy graphs, and Archive browsers [[.gitmodules:55-60]]() [[.gitmodules:40-42]]().
*   **Symbol Resolution**: C++ demangling and symbol browsing to aid in reverse engineering native libraries found within APKs [[.gitmodules:70-75]]().

### System Architecture

XAPKDetector acts as an orchestrator for several specialized layers. The high-level relationship between these subsystems is illustrated below.

#### Subsystem Interaction Map
```mermaid
graph TD
    subgraph "Frontend Layer"
        GUI["GuiMainWindow (Qt)"]
        CLI["xapkdc (Console)"]
    end

    subgraph "Orchestration Layer"
        XSE["XScanEngine"]
        SA["SpecAbstract"]
    end

    subgraph "Analysis Layer"
        DIE["die_script (Signatures)"]
        YARA["XYara (Rules)"]
        XBA["XBinary (Parsers)"]
    end

    subgraph "Data Layer"
        XA["XArchive (APK/ZIP)"]
        XDEX["XDEX (Dalvik)"]
        XELF["Formats (ELF)"]
    end

    GUI --> XSE
    CLI --> XSE
    XSE --> SA
    SA --> DIE
    SA --> YARA
    DIE --> XBA
    XBA --> XA
    XBA --> XDEX
    XBA --> XELF
```
**Sources:** [[.gitmodules:1-15]](), [[.gitmodules:112-114]](), [[.gitmodules:136-138]](), [[.gitmodules:151-153]]()

### Code Entity Mapping

To bridge the gap between natural language features and the codebase, the following diagram maps major functional areas to their primary code entry points and classes.

#### Functional Entity Mapping
```mermaid
graph LR
    subgraph "Core Engines"
        "StaticScan"["StaticScan Submodule"]
        "XScanEngine"["XScanEngine Class"]
        "SpecAbstract"["SpecAbstract Class"]
    end

    subgraph "Format Handlers"
        "XBinary"["XBinary Class"]
        "XArchive"["XArchive Class"]
        "XDEX"["XDEX Class"]
    end

    subgraph "UI Components"
        "GuiMainWindow"["GuiMainWindow Class"]
        "archive_widget"["archive_widget Submodule"]
        "XHexView"["XHexView Class"]
    end

    "GuiMainWindow" -- "Invokes" --> "XScanEngine"
    "XScanEngine" -- "Inherits" --> "SpecAbstract"
    "SpecAbstract" -- "Uses" --> "XBinary"
    "XBinary" -- "Specialized by" --> "XDEX"
    "XBinary" -- "Specialized by" --> "XArchive"
    "archive_widget" -- "Visualizes" --> "XArchive"
```
**Sources:** [[.gitmodules:1-15]](), [[.gitmodules:52-57]](), [[.gitmodules:151-153]](), [[global.h:26-27]]()

### Project Configuration

The application identifies itself internally as `xapkd` with the display name `XAPKDetector` [[global.h:26-27]](). It maintains configuration state across sessions using two primary INI files:
*   **Settings**: `xapkd.ini` (defined via `X_OPTIONSFILE`) [[global.h:31]]()
*   **Keybindings**: `shortcuts.ini` (defined via `X_SHORTCUTSFILE`) [[global.h:32]]()

### Further Information

For detailed technical documentation on specific areas of XAPKDetector, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for cloning the repository with its ~50 submodules and building the project using Qt, CMake, or qmake across different platforms.
*   **[Repository Structure and Submodule Architecture](#1.2)**: A deep dive into the micro-repository pattern, explaining how the `Formats`, `StaticScan`, and `Controls` layers are wired together into a cohesive application.

---
**Sources:**
* [[.gitmodules:1-165]]()
* [[global.h:1-35]]()
* [[README.md:1-36]]()
* [[LICENSE:1-21]]()

---

