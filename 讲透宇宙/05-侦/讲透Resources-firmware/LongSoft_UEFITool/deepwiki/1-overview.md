<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFIExtract/meson.build](UEFIExtract/meson.build)
- [UEFIFind/meson.build](UEFIFind/meson.build)
- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [appstream/UEFITool.png](appstream/UEFITool.png)
- [appstream/appdata.xml](appstream/appdata.xml)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [meson.build](meson.build)
- [version.h](version.h)

</details>



UEFITool is a cross-platform application designed for viewing, analyzing, and modifying UEFI firmware images. This document provides a high-level overview of the UEFITool repository architecture, its main components, and how they interact to process firmware images.

For detailed information about specific components, please refer to their respective documentation pages: [Architecture](#2), [Core Components](#2.1), or [Main Applications](#3).

## Repository Structure

The UEFITool repository consists of three main applications:

1. **UEFITool** - A graphical user interface (GUI) application for viewing and navigating firmware structures
2. **UEFIExtract** - A command-line utility for extracting components from firmware images
3. **UEFIFind** - A command-line utility for searching patterns within firmware images

All three applications share a common core that handles firmware parsing, represented by the `FfsParser` class and related components.

Sources: [README.md:16-32](), [CMakeLists.txt:1-8]()

## High-Level Architecture

### System Component Relationships

```mermaid
graph TD
    subgraph "Core Parsing Engine"
        FfsParser["FfsParser"] --> TreeModel["TreeModel"]
        NvramParser["NvramParser"] --> TreeModel
        MeParser["ME Parser"] --> TreeModel
        FitParser["FIT Parser"] --> TreeModel
    end
    
    subgraph "Applications"
        UEFITool_GUI["UEFITool GUI"] --> FfsParser
        UEFIExtract["UEFIExtract CLI"] --> FfsParser
        UEFIFind["UEFIFind CLI"] --> FfsParser
    end
    
    FfsParser --> |"Parses"| FirmwareStructures["Firmware Structures"]
    
    subgraph "Supporting Components"
        GuidDatabase["GUID Database"]
        Compression["Compression Utilities"]
        Cryptography["Cryptographic Functions"]
    end
    
    FfsParser --> GuidDatabase
    FfsParser --> Compression
    FfsParser --> Cryptography
```

UEFITool's architecture follows a modular design where the core parsing functionality is separated from the user interfaces. This allows the same parsing engine to be used by both the GUI and command-line applications.

Sources: [common/ffsparser.h:12-207](), [common/ffsparser.cpp:42-55]()

### Data Processing Flow

```mermaid
flowchart LR
    FirmwareImage["Firmware Image"]
    
    subgraph "Parsing Process"
        FirstPass["First Pass\n(Structure Identification)"]
        SecondPass["Second Pass\n(Additional Analysis)"]
    end
    
    FirmwareImage --> FirstPass
    FirstPass --> |"Create Tree"| TreeModel["TreeModel"]
    TreeModel --> SecondPass
    SecondPass --> |"Add Info"| EnhancedTreeModel["Enhanced TreeModel"]
    
    EnhancedTreeModel --> Applications
    
    subgraph "Applications"
        direction TB
        UEFITool["UEFITool GUI\n(Visualization)"]
        UEFIExtract["UEFIExtract\n(Component Extraction)"]
        UEFIFind["UEFIFind\n(Pattern Search)"]
    end
```

The data flow begins with a firmware image file that is processed by the parsing engine. The parsing is performed in multiple passes - the first pass identifies structural elements, while the second pass adds additional information and performs more detailed analysis. The resulting tree model is then used by the various applications.

Sources: [common/ffsparser.cpp:80-108]()

## Core Components

### FfsParser

The `FfsParser` is the central component responsible for parsing and analyzing firmware images. It includes methods to:

- Parse various firmware formats (capsules, Intel images, generic UEFI)
- Extract and identify firmware volumes, files, and sections
- Process specialized regions (ME, GbE, PDR, etc.)
- Verify image integrity

The parser maintains a hierarchical representation of the firmware structure using the `TreeModel` class.

Sources: [common/ffsparser.cpp:42-55](), [common/ffsparser.h:76-204]()

### Specialized Parsers

Several specialized parsers extend the functionality of the core `FfsParser`:

- **FitParser**: Parses the Firmware Interface Table, which contains pointers to critical components like microcode updates
- **NvramParser**: Parses NVRAM structures containing configuration variables
- **MeParser**: Parses Intel Management Engine regions

These parsers are instantiated by the main `FfsParser` and work together to provide comprehensive firmware analysis.

Sources: [common/ffsparser.cpp:43-47]()

### TreeModel

The `TreeModel` class provides a hierarchical representation of the firmware structure, making it easy to navigate and display the nested components of a firmware image. It is based on Qt's model-view architecture for the GUI application but is also used by the command-line tools for structural representation.

Sources: [common/ffsparser.cpp:43]()

## Applications

### UEFITool GUI

The GUI application provides a user-friendly interface for viewing and interacting with firmware images. Key features include:

- Tree view of firmware structure
- Hex viewing capabilities
- Component extraction
- Pattern searching
- Reporting functions
- Boot Guard security info display

The GUI is built using the Qt framework and follows the model-view-controller pattern, with `TreeModel` as the model component.

Sources: [UEFITool/uefitool.cpp:22-95]()

### UEFIExtract

`UEFIExtract` is a command-line utility that extracts components from firmware images to the filesystem. It uses the same core parsing engine as the GUI application but provides a non-interactive interface suitable for scripts and automation.

Sources: [UEFIExtract/meson.build:1-18]()

### UEFIFind

`UEFIFind` is a command-line utility for searching specific patterns within firmware images. It's particularly useful for identifying components or finding specific code within firmware.

Sources: [UEFIFind/meson.build:1-17]()

## UEFI Firmware Structure

Understanding the structure of UEFI firmware is essential for working with UEFITool. Here's a simplified representation of a typical firmware image:

```mermaid
graph TD
    FirmwareImage["Firmware Image"] --> Descriptor["Flash Descriptor"]
    FirmwareImage --> Regions["Regions"]
    
    Regions --> BiosRegion["BIOS Region"]
    Regions --> MeRegion["ME Region"]
    Regions --> GbeRegion["GbE Region"]
    Regions --> OtherRegions["Other Regions"]
    
    BiosRegion --> Volumes["Firmware Volumes"]
    
    Volumes --> Files["FFS Files"]
    
    Files --> Sections["Sections"]
    
    Sections --> |"Types"| SectionTypes["Section Types\n(PE/COFF, Compressed, GUID, etc.)"]
```

This hierarchical structure is reflected in the tree view presented by UEFITool, allowing users to navigate through these different layers of the firmware.

Sources: [common/ffsparser.cpp:127-129]()

## Cross-Platform Support

UEFITool is designed to work across multiple operating systems:

| Platform | Build System | Qt Version | Status |
|----------|--------------|------------|--------|
| Windows 32-bit | CMake/qmake | Qt 5.6.3 (static) | Supported |
| Windows 64-bit | CMake | Qt 6.5.0 (static) | Supported |
| macOS (universal) | CMake | Qt 6.5.0 (static) | Supported |
| Linux | CMake/Meson | Qt 6 (shared) | Supported |
| FreeBSD | CMake/Meson | Qt 6 (shared) | Supported |

The project uses a continuous integration pipeline via GitHub Actions to ensure compatibility across all supported platforms.

Sources: [.github/workflows/main.yml:1-400](), [meson.build:1-13]()

## Version Information

The current version of UEFITool is "NE alpha 71" as defined in the version header file. The versioning scheme uses "NE" (New Engine) to distinguish it from older versions.

Sources: [version.h:17]()

## License

UEFITool and its components are licensed under the BSD License, making it open source and freely available for both personal and commercial use.

Sources: [README.md:3](), [appstream/appdata.xml:21-22]()

---

