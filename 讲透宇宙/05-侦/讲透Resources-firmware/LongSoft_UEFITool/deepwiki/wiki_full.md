# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/treeitem.cpp](common/treeitem.cpp)
- [common/treeitem.h](common/treeitem.h)
- [common/treemodel.cpp](common/treemodel.cpp)
- [common/treemodel.h](common/treemodel.h)
- [common/types.cpp](common/types.cpp)
- [common/types.h](common/types.h)

</details>



This document describes the overall architecture of UEFITool and how its various components interact to provide firmware analysis and modification capabilities. For specific information about individual components, refer to the respective sections in [Core Components](#2.1) and [Data Model](#2.2).

UEFITool is designed as a modular system with a clear separation between core parsing logic and user interfaces, allowing for both graphical and command-line applications to share the same underlying engine. The architecture follows a tree-based approach to represent the hierarchical nature of UEFI firmware components.

## System Architecture Overview

The UEFITool system is built around a central parser engine that processes firmware images and populates a tree-structured data model. This model is then used by various front-end tools for visualization, extraction, and modification.

```mermaid
graph TD
    subgraph "Core Components"
        FfsParser["FfsParser"] --> TreeModel["TreeModel"]
        NvramParser["NvramParser"] --> TreeModel
        MeParser["MeParser"] --> TreeModel
        FitParser["FitParser"] --> TreeModel
    end
    
    subgraph "User Interfaces"
        UEFIToolGUI["UEFITool GUI"] --> FfsParser
        UEFIExtract["UEFIExtract CLI"] --> FfsParser
        UEFIFind["UEFIFind CLI"] --> FfsParser
    end
    
    subgraph "Auxiliary Services"
        FfsFinder["FfsFinder"] --> TreeModel
        FfsOperations["FfsOperations"] --> TreeModel
        FfsReport["FfsReport"] --> TreeModel
    end
    
    UEFIToolGUI --> FfsFinder
    UEFIToolGUI --> FfsOperations
    UEFIToolGUI --> FfsReport
```

Sources: [common/ffsparser.h:76-204](), [UEFITool/uefitool.cpp:43-49](), [UEFITool/uefitool.cpp:147-150]()

## Component Relationships and Responsibilities

The diagram below shows the main components of UEFITool and their responsibilities:

```mermaid
classDiagram
    class TreeModel {
        -TreeItem* rootItem
        +addItem()
        +findByBase()
        +type()
        +subtype()
        +header()
        +body()
        +info()
    }
    
    class TreeItem {
        -itemType
        -itemSubtype
        -itemName
        -itemHeader
        -itemBody
        -itemTail
        +appendChild()
        +child()
    }
    
    class FfsParser {
        -TreeModel* model
        -imageBase
        -addressDiff
        +parse()
        +parseRawArea()
        +parseVolumeHeader()
        +parseFileHeader()
        +parseSectionHeader()
    }
    
    class NvramParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseNvramVolumeBody()
    }
    
    class MeParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseMeRegionBody()
    }
    
    class FitParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseFitTable()
    }
    
    TreeModel "1" *-- "many" TreeItem : contains
    FfsParser --> TreeModel : populates
    NvramParser --> TreeModel : populates
    MeParser --> TreeModel : populates
    FitParser --> TreeModel : populates
    NvramParser --> FfsParser : uses
    MeParser --> FfsParser : uses
    FitParser --> FfsParser : uses
```

Sources: [common/treemodel.h:93-214](), [common/treeitem.h:24-114](), [common/ffsparser.h:76-204]()

## Data Flow

The following diagram illustrates how data flows through the UEFITool system, from firmware image input to user interaction:

```mermaid
flowchart TD
    subgraph "Input Sources"
        FirmwareImage["Firmware Image"]
        CapsuleFile["UEFI Capsule"]
        IntelImage["Intel Image"]
    end
    
    subgraph "Parsing Process"
        FfsParser["FfsParser"]
        SpecializedParsers["Specialized Parsers\n(NVRAM, ME, FIT)"]
        FfsParser --> SpecializedParsers
    end
    
    subgraph "Data Model"
        TreeModel["TreeModel"]
        TreeItems["TreeItems"]
        TreeModel --- TreeItems
    end
    
    subgraph "Applications"
        UEFIToolGUI["UEFITool GUI"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end
    
    FirmwareImage --> FfsParser
    CapsuleFile --> FfsParser
    IntelImage --> FfsParser
    
    FfsParser --> TreeModel
    SpecializedParsers --> TreeModel
    
    TreeModel --> UEFIToolGUI
    TreeModel --> UEFIExtract
    TreeModel --> UEFIFind
    
    UEFIToolGUI --> |"Extract/Search/Modify"| TreeModel
```

Sources: [common/ffsparser.cpp:81-108](), [UEFITool/uefitool.cpp:621-704]()

## UEFI Firmware Structure Representation

UEFITool represents UEFI firmware according to its hierarchical structure, which is accurately modeled in the TreeModel and TreeItem classes:

```mermaid
graph TD
    Image["Image\n(Types::Image)"] --> Capsule["Capsule\n(Types::Capsule)"]
    Image --> Descriptor["Descriptor Region\n(Types::Region)"]
    Image --> BiosRegion["BIOS Region\n(Types::Region)"]
    Image --> MeRegion["ME Region\n(Types::Region)"]
    Image --> GbeRegion["GbE Region\n(Types::Region)"]
    Image --> PdrRegion["PDR Region\n(Types::Region)"]
    
    BiosRegion --> Volume["Volume\n(Types::Volume)"]
    Volume --> FfsFile["FFS File\n(Types::File)"]
    FfsFile --> Section["Section\n(Types::Section)"]
    
    Section --> CompressedSection["Compressed Section"]
    Section --> GuidedSection["GUID-defined Section"]
    Section --> PeSection["PE/COFF Image Section"]
    
    MeRegion --> MeStructure["ME Structures"]
```

Sources: [common/types.h:35-79](), [common/types.h:81-199]()

## Type System 

UEFITool uses a comprehensive type system to categorize different elements of UEFI firmware. The table below shows the main item types and their purposes:

| Type Constant | Description | Related Subtypes |
|---------------|-------------|-----------------|
| `Types::Image` | Top-level firmware image | `Subtypes::IntelImage`, `Subtypes::UefiImage` |
| `Types::Capsule` | UEFI update capsule | `Subtypes::UefiCapsule`, `Subtypes::AptioSignedCapsule` |
| `Types::Region` | Flash regions | `Subtypes::BiosRegion`, `Subtypes::MeRegion`, etc. |
| `Types::Volume` | Firmware volumes | `Subtypes::Ffs2Volume`, `Subtypes::Ffs3Volume` |
| `Types::File` | FFS (Firmware File System) files | Various file types defined in UEFI specs |
| `Types::Section` | Sections within FFS files | Various section types defined in UEFI specs |
| `Types::Padding` | Padding between regions | `Subtypes::ZeroPadding`, `Subtypes::OnePadding` |

Sources: [common/types.h:35-79](), [common/types.h:81-199](), [common/types.cpp:18-280]()

## Parsing Process

The firmware parsing process in UEFITool follows a structured approach:

1. **First Pass**: The `FfsParser` attempts to identify the type of firmware image (UEFI Capsule, Intel Image, or generic UEFI image)
2. **Specialized Parsing**: Depending on the image type, specific parsers handle different regions (BIOS, ME, GbE, etc.)
3. **Tree Construction**: As parsing progresses, a hierarchical tree representation is built, with each node representing a firmware component
4. **Second Pass** (when applicable): Additional information is collected, and cross-references are resolved

```mermaid
stateDiagram-v2
    [*] --> PerformFirstPass
    
    state PerformFirstPass {
        [*] --> ParseCapsule
        ParseCapsule --> ParseIntelImage: Not a capsule
        ParseIntelImage --> ParseGenericImage: Not an Intel image
    }
    
    PerformFirstPass --> ParseRegions: Success
    
    state ParseRegions {
        [*] --> ParseBiosRegion
        [*] --> ParseMeRegion
        [*] --> ParseGbeRegion
        [*] --> ParsePdrRegion
    }
    
    ParseRegions --> ParseVolumes
    
    state ParseVolumes {
        [*] --> ParseVolumeHeader
        ParseVolumeHeader --> ParseVolumeBody
    }
    
    ParseVolumes --> ParseFiles
    
    state ParseFiles {
        [*] --> ParseFileHeader
        ParseFileHeader --> ParseFileBody
    }
    
    ParseFiles --> ParseSections
    
    state ParseSections {
        [*] --> ParseSectionHeader
        ParseSectionHeader --> ParseSectionBody
    }
    
    ParseSections --> PerformSecondPass: If VTF found
    PerformSecondPass --> [*]
```

Sources: [common/ffsparser.cpp:81-108](), [common/ffsparser.cpp:110-129](), [common/ffsparser.cpp:132-144]()

## Main Parser Components

The `FfsParser` class is the central component responsible for parsing firmware images. It works with several specialized parsers to handle specific aspects of firmware:

| Parser | Responsibility |
|--------|----------------|
| `FfsParser` | Main parsing engine that handles overall firmware structure |
| `NvramParser` | Parses NVRAM (Non-Volatile RAM) data structures |
| `MeParser` | Parses Intel Management Engine regions |
| `FitParser` | Parses Firmware Interface Table (FIT) |

The parsers are instantiated in the `FfsParser` constructor:

```cpp
FfsParser::FfsParser(TreeModel* treeModel) : model(treeModel),
imageBase(0), addressDiff(0x100000000ULL), protectedRegionsBase(0) {
    fitParser = new FitParser(treeModel, this);
    nvramParser = new NvramParser(treeModel, this);
    meParser = new MeParser(treeModel, this);
}
```

Sources: [common/ffsparser.cpp:43-48](), [common/ffsparser.h:110-151]()

## User Interface Integration

The UEFITool GUI provides a visual interface to the parsing engine, allowing users to view, search, extract, and modify firmware components:

```mermaid
sequenceDiagram
    participant User
    participant GUI as UEFITool GUI
    participant Parser as FfsParser
    participant Model as TreeModel
    
    User->>GUI: Open firmware image
    GUI->>Parser: parse(buffer)
    Parser->>Model: addItem(...)
    Parser-->>GUI: Return result
    GUI->>GUI: Display tree
    
    User->>GUI: Select component
    GUI->>Model: Query component info
    Model-->>GUI: Return info
    GUI->>GUI: Display info
    
    User->>GUI: Extract component
    GUI->>Model: Get component data
    Model-->>GUI: Return data
    GUI->>User: Save to file
```

The GUI initializes the necessary components in its constructor and `init()` method:

```cpp
void UEFITool::init()
{
    // Create new model ...
    delete model;
    model = new TreeModel();
    ui->structureTreeView->setModel(model);
    // ... and ffsParser
    delete ffsParser;
    ffsParser = new FfsParser(model);
    
    // Connect signals to slots
    connect(ui->structureTreeView->selectionModel(), SIGNAL(currentChanged(const QModelIndex &, const QModelIndex &)),
            this, SLOT(populateUi(const QModelIndex &)));
    // ...
}
```

Sources: [UEFITool/uefitool.cpp:110-173](), [UEFITool/uefitool.cpp:621-704]()

## Cross-Platform Considerations

UEFITool's architecture is designed to be cross-platform, with abstractions that allow it to run on Windows, macOS, Linux, and FreeBSD. The code includes conditional compilation directives to handle platform-specific requirements:

```cpp
#if defined(QT_CORE_LIB)
// Use Qt classes
#include <QAbstractItemModel>
// ...
#else
// Use own implementation
// ...
#endif
```

The TreeModel class, which is central to the architecture, can be compiled with or without Qt, allowing the core parsing engine to be used in both GUI and console applications.

Sources: [common/treemodel.h:29-40](), [common/treemodel.h:93-144]()

## Summary

UEFITool's architecture is organized around a central parsing engine (`FfsParser`) that creates a hierarchical representation of firmware structure (using `TreeModel` and `TreeItem`). This model is then used by different front-end tools for viewing, analyzing, and modifying firmware images.

The architecture follows several key design principles:
1. Separation of parsing logic from user interfaces
2. Hierarchical representation of firmware structure
3. Specialized parsers for different firmware components
4. Cross-platform compatibility

This modular design allows UEFITool to support multiple interfaces (GUI and command-line) while sharing the same core parsing logic, ensuring consistent behavior across all tools in the suite.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [UEFITool/uefitool.h](UEFITool/uefitool.h)
- [UEFITool/uefitool.ui](UEFITool/uefitool.ui)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/fitparser.cpp](common/fitparser.cpp)
- [common/fitparser.h](common/fitparser.h)
- [common/treeitem.cpp](common/treeitem.cpp)
- [common/treeitem.h](common/treeitem.h)
- [common/treemodel.cpp](common/treemodel.cpp)
- [common/treemodel.h](common/treemodel.h)

</details>



This page documents the core components of UEFITool and how they work together to parse, analyze, and represent UEFI firmware images. These components form the foundation upon which the entire application is built, providing the essential functionality for firmware parsing and representation.

For information about the overall architecture, see [Architecture](#2). For details about specific parsers like the ME Parser or NVRAM Parser, see [Specialized Parsers](#4).

## Architectural Overview

The core components of UEFITool consist of several key classes that work together to parse firmware images and represent their structure in memory. These components are designed to be modular, allowing for specialized parsing of different firmware elements while maintaining a consistent representation.

```mermaid
classDiagram
    class TreeModel {
        -TreeItem* rootItem
        +addItem()
        +findByBase()
        +setMarking()
    }
    
    class TreeItem {
        -itemOffset
        -itemType
        -itemSubtype
        -itemHeader
        -itemBody
        -itemTail
        +appendChild()
        +setInfo()
    }
    
    class FfsParser {
        -TreeModel* model
        -UByteArray openedImage
        -fitParser
        -nvramParser
        -meParser
        +parse()
        +getMessages()
    }
    
    class FitParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseFit()
        +getFitTable()
    }
    
    class NvramParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseNvramVariable()
    }
    
    class MeParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseMeRegionBody()
    }
    
    TreeModel "1" *-- "many" TreeItem : contains
    FfsParser --> TreeModel : populates
    FfsParser "1" *-- "1" FitParser : has
    FfsParser "1" *-- "1" NvramParser : has
    FfsParser "1" *-- "1" MeParser : has
    FitParser --> TreeModel : accesses
    NvramParser --> TreeModel : accesses
    MeParser --> TreeModel : accesses
    FitParser --> FfsParser : references
    NvramParser --> FfsParser : references
    MeParser --> FfsParser : references
```

Sources: [common/ffsparser.h:43-47](), [common/ffsparser.cpp:43-55](), [common/fitparser.h:35-36](), [common/treemodel.h:96-104](), [common/treeitem.h:24-114]()

## TreeModel: Firmware Structure Representation

The `TreeModel` class provides a hierarchical representation of the firmware image structure. It manages the containment relationships between various firmware components and serves as the core data structure for the application.

### Key Components of the TreeModel

```mermaid
graph TD
    subgraph "TreeModel Structure"
        TM["TreeModel"] --> |"root"| RI["RootItem"]
        RI --> |"children"| CI1["ChildItem #1"]
        RI --> |"children"| CI2["ChildItem #2"]
        CI1 --> |"children"| CI11["ChildItem #1.1"]
        CI1 --> |"children"| CI12["ChildItem #1.2"]
    end
    
    subgraph "TreeItem Attributes"
        TI["TreeItem"] --- TI_OFF["offset"]
        TI --- TI_TYPE["type"]
        TI --- TI_SUBTYPE["subtype"]
        TI --- TI_NAME["name"]
        TI --- TI_INFO["info"]
        TI --- TI_DATA["data (header/body/tail)"]
        TI --- TI_FIXED["fixed"]
        TI --- TI_COMP["compressed"]
    end
```

Each `TreeItem` represents a component in the firmware image, such as a capsule, volume, file, or section. Key attributes include:

- **Type and Subtype**: Identifies what kind of component it is (e.g., volume, file, section)
- **Offset**: Position within the parent item
- **Data**: Split into header, body, and tail sections
- **Fixed flag**: Indicates if the item cannot be modified
- **Compressed flag**: Indicates if the item is compressed

The `TreeModel` provides methods to:
- Add new items to the tree
- Find items by their base address
- Get and set various attributes of items
- Navigate the tree structure

Sources: [common/treemodel.h:96-214](), [common/treemodel.cpp:19-614](), [common/treeitem.h:24-114](), [common/treeitem.cpp:17-101]()

## FfsParser: Central Parsing Engine

The `FfsParser` is the central component responsible for parsing firmware images. It takes a binary firmware image and constructs a hierarchical representation using the `TreeModel`.

### Parsing Process

```mermaid
flowchart TD
    I["Input Firmware Image"] --> FP["FfsParser.parse()"]
    FP --> PFP["performFirstPass()"]
    PFP --> PCAP["parseCapsule()"]
    PFP --> PINTEL["parseIntelImage()"]
    PFP --> PGEN["parseGenericImage()"]
    
    PINTEL --> PREG["Parse Regions"]
    PREG --> PBIOS["parseBiosRegion()"]
    PREG --> PME["parseMeRegion()"]
    PREG --> PGBE["parseGbeRegion()"]
    PREG --> PPDR["parsePdrRegion()"]
    
    PBIOS --> PRAW["parseRawArea()"]
    PRAW --> PVOL["parseVolumeHeader()"]
    PVOL --> PVOLB["parseVolumeBody()"]
    
    PVOLB --> PF["parseFileHeader()"]
    PF --> PFB["parseFileBody()"]
    
    PFB --> PS["parseSectionHeader()"]
    PS --> PSB["parseSectionBody()"]
    
    FP --> PSP["performSecondPass()"]
    PSP --> AIR["addInfoRecursive()"]
    
    FP --> TM["TreeModel"]
```

The `FfsParser` follows these main steps:

1. **Initial Image Assessment**: Determines if the image is a capsule, Intel image, or generic image
2. **Region Parsing**: For Intel images, parses different regions (BIOS, ME, GbE, etc.)
3. **Component Parsing**: Within regions, parses:
   - Volumes: Container structures for firmware files
   - Files: EFI firmware files (FFS files)
   - Sections: Components within files (PE32, compression, GUIDed sections)
4. **Secondary Pass**: Performs additional operations like Boot Guard marking and protected range verification
5. **Tree Population**: Throughout the process, populates the TreeModel with items representing the parsed components

The parser also integrates with specialized parsers for specific components:
- Uses `FitParser` for Firmware Interface Table parsing
- Uses `NvramParser` for NVRAM variable parsing
- Uses `MeParser` for Management Engine region parsing

Sources: [common/ffsparser.h:75-203](), [common/ffsparser.cpp:43-108](), [common/ffsparser.cpp:110-658]()

## Specialized Parsers

The core architecture includes several specialized parsers that handle specific firmware components:

| Parser | Purpose | Key Methods |
|--------|---------|-------------|
| FitParser | Parses Intel Firmware Interface Tables | `parseFit()`, `getFitTable()` |
| NvramParser | Parses NVRAM variable stores | `parseNvramVariable()`, `parseNvramVarstoreBody()` |
| MeParser | Parses Intel Management Engine regions | `parseMeRegionBody()`, `parseFptStore()` |

These specialized parsers are instantiated by the `FfsParser` and work together with it to handle specific firmware components. The parsers report their findings through messages that are collected by the `FfsParser` and can be displayed to the user.

Sources: [common/ffsparser.cpp:43-47](), [common/ffsparser.cpp:58-74](), [common/fitparser.h:31-66](), [common/fitparser.cpp:32-201]()

## Data Flow and Processing

The following diagram illustrates how data flows through the core components:

```mermaid
sequenceDiagram
    participant UI as UEFITool UI
    participant FP as FfsParser
    participant TM as TreeModel
    participant SP as Specialized Parsers
    
    UI->>FP: parse(imageBuffer)
    FP->>FP: performFirstPass()
    
    loop For each component
        FP->>FP: Identify component type
        FP->>TM: addItem(componentData)
        
        alt If specialized component
            FP->>SP: Parse specialized data
            SP->>TM: Update or add item information
            SP-->>FP: Return parsing status
        end
    end
    
    FP->>FP: performSecondPass()
    FP->>TM: addInfoRecursive()
    FP-->>UI: Return status
    
    UI->>TM: Query data for display
    TM-->>UI: Return formatted data
```

The data flow process involves:

1. The UI initiates parsing by calling `FfsParser::parse()`
2. `FfsParser` processes the image and identifies components
3. For each component, `FfsParser` adds an item to the `TreeModel`
4. When specialized components are found, the relevant specialized parser is invoked
5. The specialized parsers can update existing items or add new ones to the `TreeModel`
6. After parsing, the UI can query the `TreeModel` to display the firmware structure

Sources: [UEFITool/uefitool.cpp:620-705](), [common/ffsparser.cpp:81-108](), [common/ffsparser.cpp:110-181]()

## Core Data Types

The core components rely on several key data types for representing firmware components:

| Data Type | Purpose | Key Properties |
|-----------|---------|----------------|
| `UByteArray` | Stores binary data | Similar to Qt's QByteArray, provides binary data handling |
| `UString` | Stores text data | Similar to Qt's QString, provides text handling |
| `UModelIndex` | References tree items | Allows navigation through the tree model |
| `REGION_INFO` | Stores region details | offset, length, type, and data properties |
| `PROTECTED_RANGE` | Defines protected areas | Used for Boot Guard verification |

These data types form the foundation for data exchange between components and provide consistent representation across the application.

Sources: [common/ffsparser.h:27-33](), [common/ffsparser.h:53-70](), [common/treemodel.h:56-90]()

## Initialization and Setup

The core components are initialized in a specific order to ensure proper functionality:

```mermaid
flowchart TD
    UI["UEFITool::init()"] --> TM["Create TreeModel"]
    TM --> FP["Create FfsParser with TreeModel"]
    UI --> OF["openImageFile()"]
    OF --> FP_P["ffsParser->parse()"]
    FP_P --> NP["Create NvramParser"]
    FP_P --> MP["Create MeParser"]
    FP_P --> FIT["Create FitParser"]
    FP_P --> PARSE["Parse Image"]
    PARSE --> SM["Show Messages"]
    PARSE --> SFT["Show FIT Table"]
    PARSE --> SSI["Show Security Info"]
    OF --> FF["Create FfsFinder"]
    OF --> FO["Create FfsOperations"]
    OF --> FR["Create FfsReport"]
```

During initialization:

1. The UI creates a `TreeModel` instance
2. A `FfsParser` is created with the `TreeModel`
3. When an image is opened, `FfsParser::parse()` is called
4. The parser creates specialized parsers as needed
5. After parsing, the results are displayed in the UI
6. Additional components like `FfsFinder` and `FfsOperations` are initialized for further analysis

Sources: [UEFITool/uefitool.cpp:110-204](), [UEFITool/uefitool.cpp:620-705](), [common/ffsparser.cpp:43-55]()

## Error Handling and Reporting

The core components include a robust error reporting system:

1. Each parser maintains a list of messages with associated model indices
2. The `FfsParser` collects messages from itself and specialized parsers
3. Messages are reported to the UI and displayed to the user
4. Error codes are standardized using the `USTATUS` enumeration

This approach ensures that users receive detailed feedback about parsing issues while allowing the application to continue processing valid components.

Sources: [common/ffsparser.h:83-86](), [common/ffsparser.cpp:58-74](), [UEFITool/uefitool.cpp:662-663]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ffs.cpp](common/ffs.cpp)
- [common/ffs.h](common/ffs.h)
- [common/ffsbuilder.cpp](common/ffsbuilder.cpp)
- [common/ffsbuilder.h](common/ffsbuilder.h)
- [common/treeitem.cpp](common/treeitem.cpp)
- [common/treeitem.h](common/treeitem.h)
- [common/treemodel.cpp](common/treemodel.cpp)
- [common/treemodel.h](common/treemodel.h)
- [common/types.cpp](common/types.cpp)
- [common/types.h](common/types.h)

</details>



This page documents the core data model used by UEFITool to represent UEFI firmware structures. It explains how firmware components are organized hierarchically, their types, attributes, and how they relate to actual firmware binary data. For information about the parsing process that populates this model, see [Parsing Process](#2.3).

## Overview

UEFITool uses a tree-based data model to represent the hierarchical structure of UEFI firmware. The model organizes firmware components (volumes, files, sections, etc.) as nodes in a tree, where each node contains metadata and binary data for a specific firmware component. This allows UEFITool to accurately represent the nested structure of UEFI firmware while providing a flexible framework for viewing, analyzing, and modifying firmware components.

### Model Architecture

```mermaid
classDiagram
    class TreeModel {
        +TreeItem* rootItem
        +addItem()
        +index()
        +parent()
        +rowCount()
        +columnCount()
        +data()
        +type()
        +subtype()
        +name()
        +text()
        +info()
        +header()
        +body()
        +tail()
    }
    class TreeItem {
        +UINT32 offset
        +UINT8 type
        +UINT8 subtype
        +UINT8 action
        +UString name
        +UString text
        +UString info
        +UByteArray header
        +UByteArray body
        +UByteArray tail
        +bool fixed
        +bool compressed
        +appendChild()
        +prependChild()
        +child()
        +childCount()
    }
    
    TreeModel "1" --> "*" TreeItem : contains
    TreeItem "1" --> "*" TreeItem : parent-child
```

Sources: [common/treemodel.h](), [common/treeitem.h]()

## Core Components

### TreeModel

The `TreeModel` class serves as the container for the entire tree structure and provides methods to access and manipulate tree nodes. It's designed to be compatible with Qt's model/view framework but also has a non-Qt implementation for command-line tools. The model starts with a root item that represents the top level of the firmware image.

Key methods include:
- `addItem`: Creates a new node in the tree
- `index`, `parent`, `rowCount`, `columnCount`: Navigation methods for traversing the tree
- Getters and setters for node properties (type, subtype, name, text, info, etc.)
- Search methods (`findParentOfType`, `findLastParentOfType`, `findByBase`)

Sources: [common/treemodel.h:94-214](), [common/treemodel.cpp:15-614]()

### TreeItem

Each `TreeItem` represents a single node in the tree, corresponding to a firmware component. Items have the following key properties:

| Property | Type | Description |
|----------|------|-------------|
| offset | UINT32 | Offset of the component in its parent |
| type | UINT8 | Type of firmware component (Volume, File, Section, etc.) |
| subtype | UINT8 | Subtype of the component (specific volume type, file type, etc.) |
| action | UINT8 | Action to perform on this component (NoAction, Create, Replace, etc.) |
| name | UString | Human-readable name of the component |
| text | UString | Additional textual information |
| info | UString | Detailed information for tooltips/details view |
| header | UByteArray | Binary data for the component's header |
| body | UByteArray | Binary data for the component's body |
| tail | UByteArray | Binary data for the component's tail |
| fixed | bool | Whether the component is fixed in place |
| compressed | bool | Whether the component is compressed |

Sources: [common/treeitem.h:24-116](), [common/treeitem.cpp:14-102]()

## Item Types and Subtypes

UEFITool uses a type system to categorize different kinds of firmware components. This is defined in the `Types` and `Subtypes` namespaces.

### Main Item Types

```mermaid
graph TD
    Root["Root"] --> Image["Image"]
    Image --> Region["Region"]
    Region --> Volume["Firmware Volume"]
    Volume --> File["FFS File"]
    File --> Section["Section"]
    
    Region --> Padding["Padding"]
    Volume --> FreeSpace["Free Space"]
    Volume --> NvramStore["NVRAM Store"]
</pre>
```

Sources: [common/types.h:34-79]()

Each item type has a set of possible subtypes. For example:

| Type | Possible Subtypes |
|------|-------------------|
| Image | IntelImage, UefiImage |
| Region | BiosRegion, MeRegion, GbeRegion, etc. |
| Volume | Ffs2Volume, Ffs3Volume, NvramVolume, etc. |
| File | Various EFI file types (Raw, Freeform, DXE Core, PEI Core, etc.) |
| Section | Various section types (Compressed, PE32, TE, UI, Raw, etc.) |

Sources: [common/types.h:81-198](), [common/types.cpp:42-178]()

## Data Representation

Each TreeItem contains binary data divided into three parts:

```mermaid
graph LR
    subgraph "TreeItem Binary Data"
        Header["Header"] --> Body["Body"] --> Tail["Tail"]
    end
```

1. **Header**: Contains the structure header (e.g., volume header, file header, section header)
2. **Body**: Contains the main data of the component
3. **Tail**: Contains any trailing data (rare, mostly used for special cases)

For example, an FFS File node would have:
- Header: The `EFI_FFS_FILE_HEADER` structure
- Body: The file's content (which may contain section nodes)
- Tail: Any trailing data

Sources: [common/treeitem.h:63-71]()

## Mapping to UEFI Firmware Structures

The data model directly maps to UEFI firmware structures defined in the UEFI PI specification. Each type of firmware component has a corresponding structure defined in `ffs.h`.

```mermaid
graph LR
    subgraph "TreeItem Types"
        Volume["Volume Node"]
        File["File Node"]
        Section["Section Node"]
    end
    
    subgraph "UEFI Structures"
        EFI_FV["EFI_FIRMWARE_VOLUME_HEADER"]
        EFI_FILE["EFI_FFS_FILE_HEADER"]
        EFI_SECTION["EFI_COMMON_SECTION_HEADER"]
    end
    
    Volume -..-> EFI_FV
    File -..-> EFI_FILE
    Section -..-> EFI_SECTION
```

Key structure mappings:

| TreeItem Type | UEFI Structure |
|---------------|---------------|
| Volume | EFI_FIRMWARE_VOLUME_HEADER |
| File | EFI_FFS_FILE_HEADER or EFI_FFS_FILE_HEADER2 |
| Section | EFI_COMMON_SECTION_HEADER or EFI_COMMON_SECTION_HEADER2 |
| Capsule | EFI_CAPSULE_HEADER |

Sources: [common/ffs.h:34-113](), [common/ffs.h:258-301](), [common/ffs.h:380-423]()

## Item Actions and Status

Each item in the tree has an associated action that indicates what operation should be performed on it during the build process:

| Action | Description |
|--------|-------------|
| NoAction | No changes to the item |
| Create | Create a new item |
| Insert | Insert an item into an existing container |
| Replace | Replace an existing item |
| Remove | Remove an item |
| Rebuild | Rebuild the item from its components |
| Rebase | Change the base address of the item |

Sources: [common/types.h:20-32](), [common/types.cpp:197-210]()

## Working with the Model

### Adding Items

To add a new item to the tree:

```
UModelIndex newIndex = model->addItem(
    offset,             // Offset within parent
    Types::File,        // Item type
    fileType,           // Item subtype
    name,               // Item name
    text,               // Additional text
    info,               // Detailed information
    header,             // Binary header data
    body,               // Binary body data
    tail,               // Binary tail data
    Fixed,              // Fixed state
    parentIndex         // Parent item
);
```

Sources: [common/treemodel.h:205-209](), [common/treemodel.cpp:502-555]()

### Finding Items

The model provides methods to search for items:

- `findParentOfType`: Find the nearest parent of a specific type
- `findLastParentOfType`: Find the farthest parent of a specific type
- `findByBase`: Find an item by its base address in the firmware image

Sources: [common/treemodel.h:211-212](), [common/treemodel.cpp:557-614]()

### Building Firmware from the Model

The `FfsBuilder` class is responsible for converting the tree model back into a firmware binary. It recursively processes the tree, applying the specified actions to each item.

```mermaid
graph TD
    Build["build()"] --> |Root type?| Decision
    Decision -->|"Capsule"| BuildCapsule["buildCapsule()"]
    Decision -->|"Image (Intel)"| BuildIntelImage["buildIntelImage()"]
    Decision -->|"Image (UEFI)"| BuildRawArea["buildRawArea()"]
    
    BuildRawArea --> |For each child| ChildType
    ChildType -->|"Volume"| BuildVolume["buildVolume()"]
    ChildType -->|"Padding"| BuildPadding["buildPadding()"]
    
    BuildVolume --> |For each child| VolumeChildType
    VolumeChildType -->|"File"| BuildFile["buildFile()"]
    VolumeChildType -->|"FreeSpace"| BuildFreeSpace["buildFreeSpace()"]
    
    BuildFile --> |For each child| FileChildType
    FileChildType -->|"Section"| BuildSection["buildSection()"]
```

Sources: [common/ffsbuilder.h:13-57](), [common/ffsbuilder.cpp:13-417]()

## Compression and Special Handling

The data model handles compressed firmware components through the `compressed` flag in TreeItem. When a component is compressed:

1. The original compressed data is stored in the item's binary data
2. The uncompressed data is stored separately in `itemUncompressedData`
3. Child items are created based on the uncompressed data
4. During rebuild, children are reconstructed and then compressed

The model also handles fixed components through the `fixed` flag, which indicates that the component cannot be moved or resized.

Sources: [common/treeitem.h:79-91](), [common/treemodel.cpp:297-339]()

## Conclusion

The UEFITool data model provides a flexible, hierarchical representation of UEFI firmware components. By organizing firmware as a tree of typed items with binary data, it enables the viewing, analysis, and modification of complex firmware images while maintaining their structural integrity.

---

# Page: Parsing Process

# Parsing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/basetypes.h](common/basetypes.h)
- [common/ffs.cpp](common/ffs.cpp)
- [common/ffs.h](common/ffs.h)
- [common/ffsbuilder.cpp](common/ffsbuilder.cpp)
- [common/ffsbuilder.h](common/ffsbuilder.h)
- [common/ffsops.cpp](common/ffsops.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/parsingdata.h](common/parsingdata.h)
- [common/utility.cpp](common/utility.cpp)
- [common/utility.h](common/utility.h)

</details>



This document describes the end-to-end process UEFITool uses to parse a firmware image, transforming raw binary data into a structured tree representation that can be analyzed and modified. This process is foundational to all of UEFITool's functionality, as proper parsing of the firmware image is required before any viewing, analysis, or modification can occur.

For information about how the structured data is represented after parsing, see [Data Model](#2.2).

## Overview of the Parsing Process

The parsing process begins when a user opens a firmware image file in either the GUI or through one of the command-line tools. The process employs a two-pass approach:

1. **First Pass**: Detects the image type, parses its structure, and builds a tree representation.
2. **Second Pass**: Performs additional checks and analyses when a Volume Top File (VTF) is found.

The process is hierarchical, mirroring the structure of UEFI firmware images, where a firmware image contains regions, regions contain volumes, volumes contain files, and files contain sections.

```mermaid
flowchart TD
    Start["Read Binary Image"] --> ParseImage["Parse Image"]
    
    subgraph "First Pass"
        ParseImage --> DetectType["Detect Image Type"]
        DetectType -->|"Capsule"| ParseCapsule["Parse Capsule"]
        DetectType -->|"Intel Image"| ParseIntel["Parse Intel Image"]
        DetectType -->|"Generic"| ParseGeneric["Parse Generic Image"]
        
        ParseCapsule --> ProcessBody["Process Body"]
        ParseIntel --> ParseRegions["Parse Regions"]
        ParseGeneric --> ParseRawArea["Parse Raw Area"]
        
        ParseRegions -->|"BIOS Region"| ParseBios["Parse BIOS Region"]
        ParseRegions -->|"ME Region"| ParseMe["Parse ME Region"]
        ParseRegions -->|"Other Regions"| ParseOther["Parse Other Regions"]
        
        ParseBios --> ParseRawArea
        ParseRawArea --> FindVolumes["Find Volumes"]
        FindVolumes --> ParseVolumes["Parse Volumes"]
        ParseVolumes --> ParseFiles["Parse Files"]
        ParseFiles --> ParseSections["Parse Sections"]
    end
    
    subgraph "Second Pass"
        SecondPassChecks["Perform Additional Checks"]
        CheckProtectedRanges["Check Protected Ranges"]
        ParseResetVector["Parse Reset Vector"]
    end
    
    subgraph "Finalization"
        AddInfo["Add Supplementary Info"]
    end
    
    ParseImage -->|"VTF Found"| SecondPassChecks
    SecondPassChecks --> CheckProtectedRanges
    CheckProtectedRanges --> ParseResetVector
    
    ParseImage -->|"No VTF"| AddInfo
    ParseResetVector --> AddInfo
    
    AddInfo --> Complete["Complete Parsing"]
```

Sources: [common/ffsparser.cpp:81-108](), [common/ffsparser.cpp:110-129]()

## Entry Point and Initialization

The parsing process is initiated by the `FfsParser::parse()` method, which takes a binary buffer containing the firmware image as input and returns a status code indicating success or failure.

```mermaid
classDiagram
    class FfsParser {
        -TreeModel* model
        -FitParser* fitParser
        -NvramParser* nvramParser
        -MeParser* meParser
        -UByteArray openedImage
        -UModelIndex lastVtf
        -UINT32 imageBase
        -UINT64 addressDiff
        +FfsParser(TreeModel* treeModel)
        +~FfsParser()
        +parse(UByteArray buffer) USTATUS
        -performFirstPass(UByteArray buffer, UModelIndex& index) USTATUS
        -performSecondPass(UModelIndex index) USTATUS
    }

    class TreeModel {
        +addItem(...) UModelIndex
    }

    FfsParser --> TreeModel : populates
    FfsParser --> "1" FitParser : owns
    FfsParser --> "1" NvramParser : owns
    FfsParser --> "1" MeParser : owns
```

When a new instance of `FfsParser` is created, it initializes specialized parsers for specific components:
- `FitParser` for Intel Firmware Interface Table parsing
- `NvramParser` for NVRAM variable store parsing
- `MeParser` for Intel Management Engine parsing

These specialized parsers are used during the parsing process to handle specific firmware components.

Sources: [common/ffsparser.cpp:43-48](), [common/ffsparser.cpp:81-108]()

## First Pass: Image Type Detection and Parsing

The first pass begins with detecting the type of firmware image. UEFITool supports several types of images:

1. **UEFI Capsules**: Firmware update packages with a specific header structure
2. **Intel Images**: Images with an Intel Flash Descriptor
3. **Generic Images**: Any other firmware images

Based on the detected type, the appropriate parsing method is called.

```mermaid
flowchart TD
    FirstPass["performFirstPass()"] --> DetectType["Attempt to detect image type"]
    
    DetectType -->|"Try as Capsule"| CapsuleCheck["Check Capsule signature"]
    CapsuleCheck -->|"Found"| ParseCapsule["parseCapsule()"]
    CapsuleCheck -->|"Not found"| IntelCheck["Check Intel signature"]
    
    IntelCheck -->|"Found"| ParseIntel["parseIntelImage()"]
    IntelCheck -->|"Not found"| ParseGeneric["parseGenericImage()"]
    
    ParseCapsule --> ExtractBody["Extract capsule body"]
    ExtractBody --> DetectInnerType["Detect body type"]
    DetectInnerType -->|"Intel Image"| ParseIntel
    DetectInnerType -->|"Other"| ParseGeneric
```

Sources: [common/ffsparser.cpp:110-129](), [common/ffsparser.cpp:146-286]()

### Capsule Parsing

Capsules are firmware update packages with a standardized header structure. The parser supports various capsule formats:

- Standard EFI Capsules (identified by specific GUIDs)
- Toshiba-specific Capsules
- AMI Aptio extended Capsules (both signed and unsigned)

The parser extracts the capsule body and continues parsing it as either an Intel image or a generic image.

Sources: [common/ffsparser.cpp:146-286](), [common/ffs.h:32-86]()

### Intel Image Parsing

Intel images contain a Flash Descriptor that defines the layout of the image, dividing it into regions like:

- BIOS Region (contains UEFI firmware)
- ME Region (Intel Management Engine)
- GbE Region (Gigabit Ethernet)
- Various other regions

```mermaid
flowchart TD
    ParseIntel["parseIntelImage()"] --> CheckDescriptor["Check Flash Descriptor signature"]
    CheckDescriptor -->|"Valid"| ParseMap["Parse Descriptor Map"]
    ParseMap --> ExtractRegions["Extract Regions from image"]
    
    ExtractRegions --> ValidateRegions["Validate Regions"]
    ValidateRegions --> SortRegions["Sort Regions by offset"]
    SortRegions --> CheckIntersections["Check for intersections/paddings"]
    
    CheckIntersections --> AddDescriptor["Add Descriptor to tree"]
    AddDescriptor --> ProcessRegions["Process each Region"]
    
    ProcessRegions -->|"BIOS Region"| ParseBiosRegion["parseBiosRegion()"]
    ProcessRegions -->|"ME Region"| ParseMeRegion["parseMeRegion()"]
    ProcessRegions -->|"GbE Region"| ParseGbeRegion["parseGbeRegion()"]
    ProcessRegions -->|"Other Regions"| ParseOtherRegions["parseGenericRegion()"]
    ProcessRegions -->|"Padding"| AddPadding["Add padding to tree"]
```

The Intel image parsing process:
1. Verifies the Flash Descriptor signature
2. Parses the descriptor map to identify region locations
3. Extracts each region from the image
4. Validates and sorts the regions
5. Checks for intersections or padding between regions
6. Processes each region with specialized parsers

Sources: [common/ffsparser.cpp:288-658]()

### Generic Image Parsing

Generic images are treated as raw binary data. The parser adds the image to the tree model and attempts to find UEFI firmware volumes within it using the `parseRawArea()` method.

Sources: [common/ffsparser.cpp:131-144]()

## Region Parsing

Different regions require different parsing approaches:

### BIOS Region Parsing

The BIOS region contains UEFI firmware volumes and is the most complex part of the image. It's parsed using the `parseRawArea()` method, which searches for UEFI firmware volume signatures and processes each volume found.

Sources: [common/ffsparser.cpp:816-931]()

### ME Region Parsing

The Management Engine region is parsed to extract version information and other metadata. If a valid ME signature is found, the `MeParser` is used to further analyze the ME region contents.

Sources: [common/ffsparser.cpp:685-750]()

### Other Region Parsing

Other regions (GbE, PDR, etc.) are parsed to extract basic metadata and add them to the tree model. Some regions, like PDR, may also be parsed as raw areas to search for UEFI volumes.

Sources: [common/ffsparser.cpp:660-814]()

## Volume Parsing

UEFI firmware volumes are a core component of the firmware image. The volume parsing process involves:

1. **Volume Header Parsing**: Extracts volume metadata, including GUID, size, attributes, and revision
2. **Volume Body Parsing**: Processes the files contained within the volume

```mermaid
flowchart TD
    ParseRawArea["parseRawArea()"] --> FindVolumes["Find Volume signatures"]
    FindVolumes -->|"Volume found"| ParseVolumeHeader["parseVolumeHeader()"]
    ParseVolumeHeader --> AddToTree["Add Volume to tree"]
    AddToTree --> ParseVolumeBody["parseVolumeBody()"]
    
    ParseVolumeBody --> FindFiles["Find FFS Files"]
    FindFiles -->|"File found"| ParseFileHeader["parseFileHeader()"]
    ParseFileHeader --> AddFileToTree["Add File to tree"]
    AddFileToTree --> ParseFileBody["parseFileBody()"]
    
    ParseVolumeBody -->|"No more files"| CompleteVolume["Volume parsing complete"]
    
    FindVolumes -->|"No more volumes"| CompleteRawArea["Raw area parsing complete"]
```

UEFITool supports various volume types:
- Standard EFI firmware volumes
- Apple-specific volumes (immutable, authentication, microcode)
- Intel-specific volumes
- Sony-specific volumes

Sources: [common/ffsparser.cpp:1089-1235](), [common/ffsparser.cpp:1236-1381](), [common/ffs.h:89-225]()

## File Parsing

Files within volumes are parsed based on their type and structure:

1. **File Header Parsing**: Extracts file metadata, including GUID, type, attributes, and size
2. **File Body Parsing**: Processes the sections contained within the file based on file type

```mermaid
flowchart TD
    ParseFileHeader["parseFileHeader()"] --> CheckFileHeader["Check file header validity"]
    CheckFileHeader --> DetermineSize["Determine file size"]
    DetermineSize -->|"Standard size"| StandardFile["Process standard file"]
    DetermineSize -->|"Large file"| LargeFile["Process large file"]
    
    StandardFile --> AddFileToTree["Add file to tree model"]
    LargeFile --> AddFileToTree
    
    AddFileToTree --> ParseFileBody["parseFileBody()"]
    
    ParseFileBody -->|"Raw/Pad file"| HandleRawPad["Handle Raw/Pad file"]
    ParseFileBody -->|"Other file types"| ParseSections["Parse sections in file"]
```

UEFITool recognizes many file types:
- Raw files
- Freeform files
- SEC/PEI/DXE core files
- PEIM/DXE driver files
- Applications
- SMM modules
- Firmware volume image files
- And more

Special handling is implemented for files like PEI/DXE apriori files, volume top files, and pad files.

Sources: [common/ffsparser.cpp:1382-1529](), [common/ffsparser.cpp:1530-1596](), [common/ffs.h:258-366]()

## Section Parsing

Sections are the smallest logical units within a firmware image. The section parsing process involves:

1. **Section Header Parsing**: Extracts section metadata, including type and size
2. **Section Body Parsing**: Processes the section content based on its type

```mermaid
flowchart TD
    ParseSections["parseSections()"] --> IterateSections["Iterate through sections"]
    IterateSections --> CheckHeader["Check section header"]
    
    CheckHeader -->|"Standard section"| CommonHeader["parseCommonSectionHeader()"]
    CheckHeader -->|"Compressed section"| CompressedHeader["parseCompressedSectionHeader()"]
    CheckHeader -->|"GUID-defined section"| GuidedHeader["parseGuidedSectionHeader()"]
    CheckHeader -->|"Other section types"| OtherHeaders["Parse other section headers"]
    
    CommonHeader --> AddToTree["Add section to tree"]
    CompressedHeader --> AddToTree
    GuidedHeader --> AddToTree
    OtherHeaders --> AddToTree
    
    AddToTree --> ParseSectionBody["parseSectionBody()"]
    
    ParseSectionBody -->|"Compressed section"| DecompressSection["Decompress section"]
    ParseSectionBody -->|"GUID-defined section"| ProcessGuidedSection["Process guided section"]
    ParseSectionBody -->|"PE/COFF section"| ProcessPeImage["Process PE/COFF image"]
    ParseSectionBody -->|"Other section types"| ProcessOtherSections["Process other section types"]
```

UEFITool handles many section types:
- Compressed sections (standard, LZMA, GZIP, etc.)
- GUID-defined sections
- PE/COFF executable sections
- TE image sections
- UI sections
- Version sections
- Dependency expressions
- Raw sections
- And more

Compressed sections are decompressed to reveal their contents, and nested sections are recursively parsed.

Sources: [common/ffsparser.cpp:1617-2205](), [common/ffs.h:377-504]()

## Second Pass

If a Volume Top File (VTF) is found during the first pass, a second pass is performed to:

1. Check for protected ranges (Boot Guard, verified boot)
2. Parse reset vector data
3. Add supplementary information to the tree model

```mermaid
flowchart TD
    SecondPass["performSecondPass()"] --> CheckProtectedRanges["checkProtectedRanges()"]
    CheckProtectedRanges --> MarkProtectedRanges["Mark protected regions"]
    MarkProtectedRanges --> ParseResetVector["parseResetVectorData()"]
    ParseResetVector --> CompleteSecondPass["Second pass complete"]
```

The second pass is important for security analysis, as it identifies protected regions that cannot be modified without breaking firmware verification.

Sources: [common/ffsparser.cpp:6254-6304](), [common/ffsparser.cpp:6305-6359]()

## Finalizing the Parsing Process

After both passes are complete, additional information is added to the tree model, including:

- Security information
- Firmware Interface Table (FIT) data
- Parser messages and warnings

The final step in the `parse()` method calls `addInfoRecursive()` to add this supplementary information to all nodes in the tree.

Sources: [common/ffsparser.cpp:106](), [common/ffsparser.cpp:6360-6400]()

## Parser Interaction with the UI

In the UEFITool GUI, the parsing process is initiated when a firmware image is opened:

```mermaid
sequenceDiagram
    participant User
    participant GUI as "UEFITool GUI"
    participant Parser as "FfsParser"
    participant Model as "TreeModel"
    
    User->>GUI: Open firmware image
    GUI->>GUI: openImageFile()
    GUI->>GUI: Read file to buffer
    GUI->>Parser: parse(buffer)
    
    Parser->>Parser: performFirstPass()
    Parser->>Model: addItem() for each element
    
    alt VTF Found
        Parser->>Parser: performSecondPass()
    end
    
    Parser->>Parser: addInfoRecursive()
    Parser->>GUI: Return status
    
    GUI->>GUI: showParserMessages()
    GUI->>GUI: showFitTable()
    GUI->>GUI: showSecurityInfo()
    GUI->>User: Display parsed firmware
```

When parsing is complete, the GUI displays:
1. The hierarchical structure of the firmware in the tree view
2. Parser messages in the Messages tab
3. FIT table information (if present)
4. Security information (if available)

Sources: [UEFITool/uefitool.cpp:620-705]()

## Error Handling and Messages

The parsing process includes comprehensive error handling. When issues are encountered, the parser adds messages to a message vector instead of immediately failing. This allows the parser to continue even when parts of the image cannot be fully parsed.

Messages are collected from the main `FfsParser` as well as the specialized parsers (`NvramParser`, `MeParser`, `FitParser`) and can be retrieved using the `getMessages()` method.

Common parsing errors include:
- Invalid or truncated images
- Unsupported firmware formats
- Corrupted firmware structures
- Failed decompression

Sources: [common/ffsparser.cpp:58-67](), [common/ffsparser.cpp:106-107]()

## Conclusion

The parsing process in UEFITool is a sophisticated system that handles the complexity of UEFI firmware images. It transforms raw binary data into a structured tree representation that can be analyzed, viewed, and modified.

The two-pass approach allows for comprehensive parsing and analysis, first building the basic structure of the firmware image and then performing additional security and verification checks. The modular design with specialized parsers for specific components enables the tool to handle a wide variety of firmware formats and structures.

Understanding this parsing process is essential for anyone working with or extending UEFITool, as it forms the foundation upon which all other functionality is built.

---

# Page: Main Applications

# Main Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/ffsdumper.cpp](UEFIExtract/ffsdumper.cpp)
- [UEFIExtract/ffsdumper.h](UEFIExtract/ffsdumper.h)
- [UEFIExtract/uefiextract_main.cpp](UEFIExtract/uefiextract_main.cpp)
- [UEFIFind/uefifind.cpp](UEFIFind/uefifind.cpp)
- [UEFIFind/uefifind.h](UEFIFind/uefifind.h)
- [UEFIFind/uefifind_main.cpp](UEFIFind/uefifind_main.cpp)
- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)

</details>



The UEFITool repository contains three main applications that provide different interfaces for analyzing and modifying UEFI firmware images. This document describes each application's purpose, functionality, and command-line interface where applicable. For information about the core components and parsing process that powers these applications, see [Core Components](#2.1) and [Parsing Process](#2.3).

## Overview of Applications

UEFITool provides three complementary applications that serve different user needs:

```mermaid
flowchart TD
    subgraph "Core Parser Components"
        FfsParser["FfsParser"]
        TreeModel["TreeModel"]
        FfsParser --> TreeModel
    end

    subgraph "Main Applications"
        UEFITool["UEFITool GUI"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end

    UEFITool --> FfsParser
    UEFIExtract --> FfsParser
    UEFIFind --> FfsParser

    FfsFinder["Pattern Finder"] --> UEFITool
    FfsOps["Operations"] --> UEFITool
    FfsDumper["FFS Dumper"] --> UEFIExtract
    FfsReport["Report Generator"] --> |"Used by both"| UEFITool
    FfsReport --> UEFIExtract
```

Sources:
- [UEFITool/uefitool.cpp:146-149](UEFITool/uefitool.cpp:146-149)
- [UEFIExtract/uefiextract_main.cpp:85-87](UEFIExtract/uefiextract_main.cpp:85-87)
- [UEFIFind/uefifind.cpp:21-23](UEFIFind/uefifind.cpp:21-23)

## UEFITool GUI

UEFITool GUI is the primary graphical application for viewing, analyzing, and modifying UEFI firmware images.

### Features and Capabilities

The GUI application provides comprehensive functionality for working with firmware images:

- Parse and display the hierarchical structure of UEFI firmware images
- View hex representations of any component in the firmware
- Extract components as raw files or bodies
- Search for patterns, GUIDs, or text strings within firmware
- Generate reports on firmware content
- Analyze security features and FIT (Firmware Interface Table)
- Navigate to specific memory addresses

```mermaid
flowchart TD
    subgraph "UEFITool GUI Components"
        MainWindow["UEFITool Main Window"]
        TreeView["Structure TreeView"]
        InfoPanel["Information Panel"]
        MessageTabs["Message Tabs"]
        SearchDialog["Search Dialog"]
        HexView["Hex View Dialog"]
    end

    MainWindow --> TreeView
    MainWindow --> InfoPanel
    MainWindow --> MessageTabs
    MainWindow --> SearchDialog
    MainWindow --> HexView

    subgraph "Message Tabs"
        ParserMessages["Parser Messages"]
        SearchResults["Search Results"]
        FitTable["FIT Table"]
        SecurityInfo["Security Info"]
    end

    MessageTabs --> ParserMessages
    MessageTabs --> SearchResults
    MessageTabs --> FitTable
    MessageTabs --> SecurityInfo

    FfsParser["FfsParser"] --> TreeView
    FfsFinder["FfsFinder"] --> SearchResults
    FfsOps["FfsOperations"] --> MainWindow
```

Sources:
- [UEFITool/uefitool.cpp:22-45](UEFITool/uefitool.cpp:22-45)
- [UEFITool/uefitool.cpp:110-173](UEFITool/uefitool.cpp:110-173)

### User Interface Structure

The UEFITool GUI interface is organized into several key components:

1. **Structure Tree View**: Displays the hierarchical structure of the firmware image, showing all regions, volumes, files, and sections.

2. **Information Panel**: Shows detailed information about the currently selected component.

3. **Message Tabs**:
   - **Parser Messages**: Displays messages generated during parsing
   - **Search Results**: Shows matches from pattern searches
   - **FIT Table**: Displays the Firmware Interface Table if present
   - **Security Info**: Shows security-related information about the firmware

4. **Dialogs**:
   - **Search Dialog**: Allows searching for hex patterns, GUIDs, or text strings
   - **Hex View Dialog**: Displays binary content in hexadecimal format
   - **Go To Address/Base**: Navigates to specific memory locations

Sources:
- [UEFITool/uefitool.cpp:31-41](UEFITool/uefitool.cpp:31-41)
- [UEFITool/uefitool.cpp:110-120](UEFITool/uefitool.cpp:110-120)

### Key Operations

UEFITool GUI supports various operations on firmware components:

| Operation | Description | Function |
|-----------|-------------|----------|
| Extract | Extract component as-is | `extractAsIs()` |
| Extract Body | Extract only the body data | `extractBody()` |
| Extract Uncompressed | Extract uncompressed content | `extractBodyUncompressed()` |
| Search | Find patterns within the firmware | `search()` |
| Hex View | View component in hex editor | `hexView()`, `bodyHexView()` |
| Go To Address | Navigate to specific memory address | `goToAddress()` |

Sources:
- [UEFITool/uefitool.cpp:490-569](UEFITool/uefitool.cpp:490-569)
- [UEFITool/uefitool.cpp:305-378](UEFITool/uefitool.cpp:305-378)

## UEFIExtract

UEFIExtract is a command-line utility for extracting components from UEFI firmware images. It's designed for batch processing and automated extraction scenarios.

### Command Line Interface

UEFIExtract accepts various command-line parameters for different extraction modes:

```
UEFIExtract imagefile        - generate report and GUID database, then dump only leaf tree items
UEFIExtract imagefile all    - generate report and GUID database, then dump all tree items
UEFIExtract imagefile unpack - generate report, then dump all tree items (legacy mode)
UEFIExtract imagefile dump   - only generate dump, no report or GUID database
UEFIExtract imagefile report - only generate report, no dump or GUID database
UEFIExtract imagefile guids  - only generate GUID database, no dump or report
UEFIExtract imagefile GUID_1 ... [ -o FILE_1 ... ] [ -m MODE_1 ... ] [ -t TYPE_1 ... ]
                             - Dump only specific FFS files matching provided GUIDs
```

Sources:
- [UEFIExtract/uefiextract_main.cpp:33-46](UEFIExtract/uefiextract_main.cpp:33-46)

### Extraction Process

UEFIExtract follows this general workflow:

```mermaid
flowchart TD
    InputFile["Input Firmware File"] --> Parse["Parse Image\n(FfsParser)"]
    Parse --> Mode{"Determine\nExtraction Mode"}
    
    Mode -->|"default"| ExtractLeaf["Extract Leaf Items\n+ Report + GUIDs"]
    Mode -->|"all"| ExtractAll["Extract All Items\n+ Report + GUIDs"]
    Mode -->|"dump"| ExtractOnly["Extract Only\nNo Report/GUIDs"]
    Mode -->|"report"| ReportOnly["Generate Report Only"]
    Mode -->|"guids"| GuidsOnly["Extract GUIDs Only"]
    Mode -->|"specific GUIDs"| ExtractSpecific["Extract Specific\nComponent by GUID"]
    
    ExtractLeaf --> FfsDumper["FfsDumper"]
    ExtractAll --> FfsDumper
    ExtractOnly --> FfsDumper
    ExtractSpecific --> FfsDumper
    
    FfsDumper --> OutputDir["Output Directory (.dump)"]
    ReportOnly --> ReportFile["Report File (.report.txt)"]
    GuidsOnly --> GuidsFile["GUID Database (.guids.csv)"]
```

Sources:
- [UEFIExtract/uefiextract_main.cpp:81-218](UEFIExtract/uefiextract_main.cpp:81-218)
- [UEFIExtract/ffsdumper.cpp:18-43](UEFIExtract/ffsdumper.cpp:18-43)

### Extraction Modes

UEFIExtract supports several extraction modes through the `FfsDumper` class:

| Mode | Enum Value | Description |
|------|------------|-------------|
| DUMP_CURRENT | Current item only | Extract just the selected item |
| DUMP_ALL | All items | Extract everything, including parent items |
| DUMP_BODY | Body only | Extract only the body portion of components |
| DUMP_UNC_DATA | Uncompressed data | Extract decompressed content |
| DUMP_HEADER | Headers only | Extract component headers |
| DUMP_INFO | Information | Generate text information about components |
| DUMP_FILE | Full file | Extract as complete FFS files |

Sources:
- [UEFIExtract/ffsdumper.h:29-37](UEFIExtract/ffsdumper.h:29-37)
- [UEFIExtract/ffsdumper.cpp:91-201](UEFIExtract/ffsdumper.cpp:91-201)

## UEFIFind

UEFIFind is a command-line tool for searching patterns within UEFI firmware images, primarily designed for identifying specific components by their content.

### Command Line Interface

UEFIFind accepts various command-line parameters for different search modes:

```
UEFIFind imagefile {header | body | all} {list | count} pattern
UEFIFind imagefile file patternsfile
```

The first form searches for a single pattern, while the second form allows batch searching using patterns from a file.

Sources:
- [UEFIFind/uefifind_main.cpp:22-28](UEFIFind/uefifind_main.cpp:22-28)

### Search Process

UEFIFind follows this general workflow:

```mermaid
flowchart TD
    InputFile["Input Firmware File"] --> ParseImage["Parse Image\n(FfsParser)"]
    ParseImage --> SearchMode{"Determine\nSearch Mode"}
    
    SearchMode -->|"Single Pattern"| SinglePattern["Process Single Pattern"]
    SearchMode -->|"Patterns File"| PatternsFile["Read Patterns File"]
    
    SinglePattern --> SearchScope{"Search Scope:\nheader/body/all"}
    PatternsFile --> ProcessLines["Process Each Line"]
    ProcessLines --> SearchScope
    
    SearchScope --> FindPattern["Find Pattern\n(recursiveDump)"]
    FindPattern --> ResultType{"Result Type:\nlist/count"}
    
    ResultType -->|"count"| CountResults["Count Matches"]
    ResultType -->|"list"| ListResults["List Matching GUIDs"]
    
    CountResults --> Output["Output Results"]
    ListResults --> Output
```

Sources:
- [UEFIFind/uefifind_main.cpp:30-192](UEFIFind/uefifind_main.cpp:30-192)
- [UEFIFind/uefifind.cpp:115-148](UEFIFind/uefifind.cpp:115-148)

### Search Modes and Scopes

UEFIFind provides several search options:

| Search Mode | Description |
|-------------|-------------|
| header | Search only in component headers |
| body | Search only in component bodies |
| all | Search in both headers and bodies |

| Result Type | Description |
|-------------|-------------|
| list | List the GUIDs of matching components |
| count | Count the number of matches only |

The recursive search function traverses the entire firmware structure to find matches to the specified pattern.

Sources:
- [UEFIFind/uefifind_main.cpp:56-67](UEFIFind/uefifind_main.cpp:56-67)
- [UEFIFind/uefifind.cpp:47-113](UEFIFind/uefifind.cpp:47-113)

## Common Framework

All three applications rely on the same core components:

1. **FfsParser**: Parses UEFI firmware images and constructs a hierarchical representation
2. **TreeModel**: Stores the parsed firmware structure as a tree
3. **Specialized Parsers**: Handle specific firmware components (NVRAM, ME, FIT)

This common framework ensures consistent behavior across all applications, with each application providing a different interface (GUI or CLI) and specialized functionality.

Sources:
- [common/ffsparser.h:76-204](common/ffsparser.h:76-204)
- [common/ffsparser.cpp:42-55](common/ffsparser.cpp:42-55)

---

# Page: UEFITool GUI

# UEFITool GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/ffsfinder.cpp](UEFITool/ffsfinder.cpp)
- [UEFITool/ffsfinder.h](UEFITool/ffsfinder.h)
- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [UEFITool/uefitool.h](UEFITool/uefitool.h)
- [UEFITool/uefitool.ui](UEFITool/uefitool.ui)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/fitparser.cpp](common/fitparser.cpp)
- [common/fitparser.h](common/fitparser.h)

</details>



The UEFITool GUI is the primary graphical interface component of the UEFITool application. It provides a user-friendly environment for viewing, analyzing, and modifying UEFI firmware images through a hierarchical tree representation. This document covers the GUI's structure, features, and interactions with the core parsing engine. For information about the command-line tools that share the same parsing core, see [UEFIExtract](#3.2) and [UEFIFind](#3.3).

## Overview

UEFITool GUI wraps the core [parsing functionality](#2.1) in a Qt-based graphical interface that allows users to:

1. Load and visualize UEFI firmware structures
2. Navigate through capsules, images, regions, volumes, files, and sections
3. Search for specific patterns within firmware components
4. View binary data in a hexadecimal editor
5. Extract components for further analysis
6. View security-related information (FIT table, Boot Guard components)

```mermaid
graph TD
    subgraph "UEFITool GUI Components"
        MainWindow["Main Window (UEFITool)"]
        TreeView["Structure Tree View"]
        InfoPanel["Information Panel"]
        MessageTabs["Message Tabs"]
        HexDialog["Hex View Dialog"]
        SearchDialog["Search Dialog"]
    end

    subgraph "Core Parsing Engine"
        Parser["FfsParser"]
        Finder["FfsFinder"]
        TreeModel["TreeModel"]
    end

    MainWindow --> TreeView
    MainWindow --> InfoPanel
    MainWindow --> MessageTabs
    MainWindow --> HexDialog
    MainWindow --> SearchDialog
    
    MainWindow --> Parser
    MainWindow --> Finder
    
    Parser --> TreeModel
    Finder --> TreeModel
    
    TreeView --> TreeModel
```

Sources: [UEFITool/uefitool.h:14-173](), [UEFITool/uefitool.cpp:22-108]()

## Main Window Layout

The UEFITool main window is divided into three primary areas:

1. **Structure Tree View**: Displays the hierarchical structure of the firmware
2. **Information Panel**: Shows details about the selected component
3. **Message Tabs**: Contains tabs for various types of messages and data:
   - Parser: Messages from the parsing process
   - FIT: Firmware Interface Table entries
   - Security: Security-related information
   - Search: Search results
   - Builder: Messages from the image building process (currently disabled)

```mermaid
graph TD
    subgraph "UEFITool Main Window"
        direction TB
        TreeView["Structure Tree View"]
        InfoPanel["Information Panel"]
        
        subgraph "Message Tabs"
            ParserTab["Parser Tab"]
            FitTab["FIT Tab"]
            SecurityTab["Security Tab"]
            SearchTab["Search Tab"]
            BuilderTab["Builder Tab (Disabled)"]
        end
    end
    
    User["User"] --> |"Selects component"| TreeView
    TreeView --> |"Updates info"| InfoPanel
    User --> |"Searches"| SearchTab
    User --> |"Views FIT"| FitTab
    User --> |"Views security info"| SecurityTab
```

Sources: [UEFITool/uefitool.ui:1-306](), [UEFITool/uefitool.cpp:110-204]()

## Key Features and Functionality

### Image Loading and Parsing

When a firmware image is opened, UEFITool:

1. Reads the file contents
2. Initializes the tree model
3. Parses the image using FfsParser
4. Populates the tree view with the parsed structure
5. Displays any parser messages in the Parser tab

```mermaid
sequenceDiagram
    participant User
    participant GUI as "UEFITool GUI"
    participant Parser as "FfsParser"
    participant Model as "TreeModel"
    
    User->>GUI: "Open image file"
    GUI->>GUI: "init()"
    GUI->>+Parser: "parse(buffer)"
    Parser->>Model: "addItem()"
    Parser->>-GUI: "Return status"
    GUI->>GUI: "showParserMessages()"
    GUI->>GUI: "showFitTable()"
    GUI->>GUI: "showSecurityInfo()"
    GUI->>User: "Display parsed image structure"
```

Sources: [UEFITool/uefitool.cpp:620-705]()

### Tree Navigation and Component Details

The tree view displays the hierarchical structure of the firmware image. When a component is selected:

1. The information panel is updated with details about the component
2. Context menus are enabled/disabled based on the component type
3. Available actions (view, extract, etc.) are updated based on the component properties

The component details include information such as:
- Component type and subtype
- Size information
- Type-specific details (e.g., GUID values, version numbers)

Sources: [UEFITool/uefitool.cpp:214-303]()

### Search Functionality

UEFITool supports searching through firmware components using three search methods:

1. **Hex Pattern**: Search for specific byte patterns
2. **GUID**: Search for GUID values (automatically converting to proper byte order)
3. **Text String**: Search for ASCII or Unicode text strings

The search dialog allows specifying:
- The search scope (header, body, or both)
- Case sensitivity (for text search)
- Unicode/ASCII option (for text search)

Search results are displayed in the Search tab, and clicking on a result navigates to the corresponding component in the tree view.

```mermaid
flowchart TD
    Start["User initiates search"] --> SearchDialog["Search Dialog"]
    SearchDialog --> |"Hex Pattern"| HexSearch["ffsFinder->findHexPattern()"]
    SearchDialog --> |"GUID"| GuidSearch["ffsFinder->findGuidPattern()"]
    SearchDialog --> |"Text"| TextSearch["ffsFinder->findTextPattern()"]
    
    HexSearch --> Results["Display results in Search tab"]
    GuidSearch --> Results
    TextSearch --> Results
    
    Results --> |"User clicks on result"| Navigate["Navigate to component in tree"]
```

Sources: [UEFITool/uefitool.cpp:305-357](), [UEFITool/ffsfinder.cpp:22-276]()

### Hex Viewing

UEFITool provides a hex viewer dialog for examining binary data in components. Three viewing modes are available:

1. **Full Hex View**: Displays the entire component (header, body, and tail)
2. **Body Hex View**: Displays only the body of the component
3. **Uncompressed Hex View**: Displays uncompressed data (for compressed sections)

Sources: [UEFITool/uefitool.cpp:360-388]()

### Component Extraction

Users can extract components from the firmware for further analysis. Three extraction modes are supported:

1. **Extract As Is**: Extracts the complete component (header, body, and tail)
2. **Extract Body**: Extracts only the body of the component
3. **Extract Body Uncompressed**: Extracts the uncompressed body (for compressed sections)

The extracted data is saved to a file, with a suggested filename based on the component type and name.

Sources: [UEFITool/uefitool.cpp:490-569]()

### FIT Table and Security Information

For images containing Intel Firmware Interface Tables (FIT), UEFITool:

1. Parses the FIT entries using FitParser
2. Displays the FIT entries in the FIT tab
3. Extracts security-related information (Boot Guard ACM, Key Manifest, Boot Policy)
4. Shows the security information in the Security tab

This provides insights into the security configuration of the firmware.

Sources: [common/fitparser.cpp:32-201]()

## Implementation Details

### Core Classes and Relationships

The UEFITool GUI is built on several key classes:

| Class | Purpose |
|-------|---------|
| `UEFITool` | Main window class that manages the UI and coordinates operations |
| `TreeModel` | Data model for the hierarchical firmware structure |
| `FfsParser` | Parser for firmware file system structures |
| `FfsFinder` | Component for searching within firmware structures |
| `FfsOperations` | Handles operations like extraction and insertion |
| `HexViewDialog` | Dialog for viewing binary data in hexadecimal format |
| `SearchDialog` | Dialog for configuring and initiating searches |

The `UEFITool` class serves as the central coordinator, interacting with parsers, finders, and other components to provide functionality to the user.

Sources: [UEFITool/uefitool.h:60-172](), [UEFITool/uefitool.cpp:22-108]()

### Qt Signal-Slot Connections

UEFITool uses Qt's signal-slot mechanism to handle user interactions. Key connections include:

- Menu actions to corresponding functions
- Tree view selection changes to information panel updates
- Message list double-clicks to tree navigation
- Search results to tree navigation

These connections are established in the constructor and `init()` method of the `UEFITool` class.

Sources: [UEFITool/uefitool.cpp:44-77](), [UEFITool/uefitool.cpp:156-167]()

### Tree Model Interaction

The GUI interacts with firmware data through the `TreeModel` class, which:

1. Stores the hierarchical structure of the firmware
2. Provides methods for accessing component properties
3. Facilitates navigation and searching within the structure

The tree model is populated by the FfsParser during image parsing and is used by the GUI to display and interact with the firmware structure.

```mermaid
flowchart LR
    subgraph "User Interface"
        TreeView["Structure Tree View"]
        InfoPanel["Information Panel"]
        SearchResults["Search Results"]
    end
    
    subgraph "Data Model"
        TreeModel["TreeModel"]
    end
    
    subgraph "Operations"
        Parser["FfsParser"]
        Finder["FfsFinder"]
        Ops["FfsOperations"]
    end
    
    TreeView <--> TreeModel
    InfoPanel <-- TreeModel
    SearchResults --> TreeView
    
    Parser --> TreeModel
    Finder --> TreeModel
    Ops --> TreeModel
```

Sources: [UEFITool/uefitool.cpp:142-146](), [common/ffsparser.cpp:42-55]()

## User Interface Flow

### Initialization and Setup

When UEFITool starts:

1. UI components are created and initialized
2. Signal-slot connections are established
3. The built-in GUID database is loaded
4. Settings are read from persistent storage

Sources: [UEFITool/uefitool.cpp:22-95](), [UEFITool/uefitool.cpp:110-204]()

### Opening and Parsing Images

The workflow for opening an image is:

1. User selects a file via menu or drag-and-drop
2. File contents are read into memory
3. UI is reset via `init()`
4. FfsParser parses the image
5. Tree view is populated with the parsed structure
6. Parser messages are displayed
7. FIT table and security information are shown (if available)

Sources: [UEFITool/uefitool.cpp:620-705](), [common/ffsparser.cpp:81-108]()

### Component Navigation and Analysis

After an image is loaded, users can:

1. Navigate through the tree structure
2. View details of selected components
3. Search for specific content
4. Extract components for further analysis
5. View binary data in the hex viewer

Each operation is handled by the corresponding method in the `UEFITool` class, which coordinates with the appropriate subsystem (parser, finder, etc.).

Sources: [UEFITool/uefitool.cpp:214-303](), [UEFITool/uefitool.cpp:305-357]()

## Conclusion

The UEFITool GUI provides a comprehensive interface for analyzing UEFI firmware images. It leverages the powerful parsing capabilities of the core engine while presenting the information in an accessible format. The GUI's ability to visualize hierarchical structures, search for patterns, and extract components makes it a valuable tool for firmware researchers and developers.

---

# Page: UEFIExtract

# UEFIExtract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/CMakeLists.txt](UEFIExtract/CMakeLists.txt)
- [UEFIExtract/ffsdumper.cpp](UEFIExtract/ffsdumper.cpp)
- [UEFIExtract/ffsdumper.h](UEFIExtract/ffsdumper.h)
- [UEFIExtract/uefiextract_main.cpp](UEFIExtract/uefiextract_main.cpp)
- [UEFIFind/CMakeLists.txt](UEFIFind/CMakeLists.txt)
- [UEFITool/CMakeLists.txt](UEFITool/CMakeLists.txt)
- [UEFITool/uefitool.pro](UEFITool/uefitool.pro)
- [common/meson.build](common/meson.build)
- [fuzzing/CMakeLists.txt](fuzzing/CMakeLists.txt)

</details>



## Overview

UEFIExtract is a command-line utility within the UEFITool repository designed for extracting, analyzing, and reporting on UEFI firmware images. It provides a non-interactive interface for tasks such as dumping firmware components, generating reports, and creating GUID databases. Unlike the graphical UEFITool application (see [UEFITool GUI](#3.1)), UEFIExtract is specifically designed for automated processing, scripting, and batch operations.

Sources: [UEFIExtract/uefiextract_main.cpp:1-47]()

## Architecture and Components

UEFIExtract shares the same core parser components with other tools in the UEFITool repository but provides a command-line interface rather than a graphical one. It primarily consists of two key components:

1. **Main Program Logic** - Handles command-line argument parsing and coordinates operations
2. **FfsDumper** - Performs the actual extraction of firmware components

The tool integrates with the common parsing framework to analyze firmware structures and extract components based on user-specified criteria.

### System Architecture

```mermaid
graph TD
    subgraph "UEFIExtract Components"
        Main["Main Program<br>(uefiextract_main.cpp)"] --> FfsDumper
        Main --> UEFIDumper["UEFIDumper<br>(Legacy Mode)"]
        FfsDumper --> FileSystem["Filesystem Operations"]
    end

    subgraph "Core Parsing Components"
        FfsParser --> TreeModel
        Main --> FfsParser
        FfsDumper --> TreeModel
    end

    subgraph "Supporting Components"
        GuidDatabase["GUID Database"]
        FfsReport["Report Generator"]
        Main --> GuidDatabase
        Main --> FfsReport
    end
```

Sources: [UEFIExtract/uefiextract_main.cpp:84-89](), [UEFIExtract/ffsdumper.cpp:18-43]()

## Operational Modes

UEFIExtract supports several different modes of operation, which can be specified through command-line arguments:

| Mode | Description |
|------|-------------|
| Default | Generate report and GUID database, then dump only leaf tree items |
| `all` | Generate report and GUID database, then dump all tree items |
| `unpack` | Generate report, then dump all tree items (legacy UEFIDump compatibility mode) |
| `dump` | Only generate dump, no report or GUID database |
| `report` | Only generate report, no dump or GUID database |
| `guids` | Only generate GUID database, no dump or report |
| GUID-specific | Dump only files with specific GUIDs |

Sources: [UEFIExtract/uefiextract_main.cpp:35-46]()

### Processing Flow

```mermaid
flowchart TD
    Start["Program Start"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> LoadBuffer["Load Firmware Image"]
    LoadBuffer --> CheckMode["Check Operation Mode"]
    
    CheckMode --> Unpack["Legacy Unpack Mode"]
    CheckMode --> DumpOnly["Dump Only Mode"]
    CheckMode --> GuidsOnly["GUID Database Only Mode"]
    CheckMode --> ReportOnly["Report Only Mode"]
    CheckMode --> DefaultOrAll["Default/All Mode"]
    CheckMode --> GuidSpecific["GUID-Specific Mode"]
    
    Unpack --> UEFIDumper["Use UEFIDumper"]
    
    DumpOnly --> CreateParser["Create FfsParser"]
    GuidsOnly --> CreateParser
    ReportOnly --> CreateParser
    DefaultOrAll --> CreateParser
    GuidSpecific --> CreateParser
    
    CreateParser --> ParseImage["Parse Firmware Image"]
    
    ParseImage --> ExecuteMode["Execute Selected Mode Operations"]
    
    UEFIDumper --> End["End Program"]
    ExecuteMode --> End
```

Sources: [UEFIExtract/uefiextract_main.cpp:49-218]()

## Dumping Functionality

The FfsDumper class provides the core extraction functionality. It supports various dumping modes that control what components are extracted and how:

| Dump Mode | Constant | Description |
|-----------|----------|-------------|
| Current | `DUMP_CURRENT` | Extract the current node |
| All | `DUMP_ALL` | Extract all nodes |
| Body | `DUMP_BODY` | Extract only body data |
| Uncompressed Data | `DUMP_UNC_DATA` | Extract only uncompressed data |
| Header | `DUMP_HEADER` | Extract only headers |
| Info | `DUMP_INFO` | Extract only information |
| File | `DUMP_FILE` | Extract complete files |

### Dumping Process

```mermaid
graph TD
    subgraph "FfsDumper Operation"
        Dump["dump()"] --> Check["Check/Create Directory"]
        Check --> RecursiveDump["recursiveDump()"]
        RecursiveDump --> CheckGUID["Check GUID Match"]
        CheckGUID -->|"Match"| ExtractData["Extract Data"]
        ExtractData --> ProcessChildren["Process Children"]
        CheckGUID -->|"No Match"| ProcessChildren
        ProcessChildren --> RecursiveDump
    end
    
    subgraph "Extraction Components"
        ExtractData --> ExtractHeader["Extract Header"]
        ExtractData --> ExtractBody["Extract Body"]
        ExtractData --> ExtractUncData["Extract Uncompressed Data"]
        ExtractData --> ExtractFile["Extract Complete File"]
        ExtractData --> ExtractInfo["Extract Information"]
    end
```

Sources: [UEFIExtract/ffsdumper.cpp:18-43](), [UEFIExtract/ffsdumper.cpp:44-231](), [UEFIExtract/ffsdumper.h:26-40]()

## Implementation Details

The core of UEFIExtract's functionality is implemented through a recursive traversal of the firmware component tree.

### FfsDumper Class

The FfsDumper class handles the extraction of firmware components to the filesystem. Its key methods include:

1. `dump()` - Main entry point that prepares for extraction operations
2. `recursiveDump()` - Recursive method that processes each node in the tree

The dumping process first checks if a node matches the specified criteria (e.g., GUID), and if so, extracts the relevant data. It then processes all child nodes recursively.

```mermaid
classDiagram
    class FfsDumper {
        -TreeModel* model
        -UString currentPath
        -bool dumped
        -int counterHeader
        -int counterBody
        -int counterUncData
        -int counterRaw
        -int counterInfo
        -std::set~UModelIndex~ fileList
        +dump(UModelIndex, UString, DumpMode, UINT8, UString)
        -recursiveDump(UModelIndex, UString, DumpMode, UINT8, UString)
    }
    
    class DumpMode {
        <<enumeration>>
        DUMP_CURRENT
        DUMP_ALL
        DUMP_BODY
        DUMP_UNC_DATA
        DUMP_HEADER
        DUMP_INFO
        DUMP_FILE
    }
    
    FfsDumper -- DumpMode
```

Sources: [UEFIExtract/ffsdumper.h:26-54](), [UEFIExtract/ffsdumper.cpp:18-43]()

## Command-Line Interface

UEFIExtract offers a comprehensive command-line interface that supports various extraction and reporting operations.

### Usage Syntax

```
UEFIExtract {-h | --help | -v | --version}
UEFIExtract imagefile
UEFIExtract imagefile all
UEFIExtract imagefile unpack
UEFIExtract imagefile dump
UEFIExtract imagefile report
UEFIExtract imagefile guids
UEFIExtract imagefile GUID_1 ... [ -o FILE_1 ... ] [ -m MODE_1 ... ] [ -t TYPE_1 ... ]
```

### Parameters for GUID-Specific Extraction

When extracting specific GUIDs, the following parameters can be used:

| Parameter | Description |
|-----------|-------------|
| `-i` | Specify input GUID (default mode) |
| `-o` | Specify output file path |
| `-m` | Specify dump mode (all, body, unc_data, header, info, file) |
| `-t` | Specify section type to extract |

Sources: [UEFIExtract/uefiextract_main.cpp:33-46](), [UEFIExtract/uefiextract_main.cpp:152-195]()

## Output Files

UEFIExtract generates several output files based on the extraction mode:

| File Extension | Content |
|----------------|---------|
| `.dump` | Directory containing extracted components |
| `.report.txt` | Report about firmware structure |
| `.guids.csv` | Database of GUIDs found in the firmware |

Within the dump directory, components are organized hierarchically according to their position in the firmware structure.

Sources: [UEFIExtract/uefiextract_main.cpp:105-106](), [UEFIExtract/uefiextract_main.cpp:114-116](), [UEFIExtract/uefiextract_main.cpp:136]()

## Integration with Other Components

UEFIExtract leverages several shared components from the UEFITool repository:

```mermaid
graph TD
    UEFIExtract --> Common["Common Library"]
    
    subgraph "Common Components"
        Common --> FfsParser["FFS Parser"]
        Common --> TreeModel["Tree Model"]
        Common --> GuidDatabase["GUID Database"]
        Common --> FfsReport["FFS Report"]
        Common --> FileSystem["Filesystem Operations"]
    end
    
    subgraph "Compression Components"
        Common --> LZMA["LZMA Decompression"]
        Common --> Tiano["Tiano Decompression"]
        Common --> ZLib["ZLib"]
    end
    
    subgraph "Specialized Parsers"
        FfsParser --> NvramParser["NVRAM Parser"]
        FfsParser --> MeParser["ME Parser"]
        FfsParser --> FitParser["FIT Parser"]
    end
```

Sources: [UEFIExtract/CMakeLists.txt:9-73](), [UEFIExtract/uefiextract_main.cpp:16-24]()

## Build System Integration

UEFIExtract is built using CMake and can be compiled on multiple platforms. The build configuration enables various parsing features:

| Feature Flag | Description |
|--------------|-------------|
| `U_ENABLE_NVRAM_PARSING_SUPPORT` | Enable NVRAM data parsing |
| `U_ENABLE_ME_PARSING_SUPPORT` | Enable Intel ME region parsing |
| `U_ENABLE_FIT_PARSING_SUPPORT` | Enable Firmware Interface Table parsing |
| `U_ENABLE_GUID_DATABASE_SUPPORT` | Enable GUID database functionality |

Sources: [UEFIExtract/CMakeLists.txt:75-80](), [UEFIExtract/CMakeLists.txt:82-91]()

## Conclusion

UEFIExtract is a powerful command-line utility for extracting and analyzing UEFI firmware components. By providing different operational modes and extraction options, it offers flexibility for various firmware analysis tasks. It shares the core parsing components with other tools in the UEFITool repository while providing a non-interactive interface suitable for automation and scripting.

---

# Page: UEFIFind

# UEFIFind

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/CMakeLists.txt](UEFIExtract/CMakeLists.txt)
- [UEFIFind/CMakeLists.txt](UEFIFind/CMakeLists.txt)
- [UEFIFind/uefifind.cpp](UEFIFind/uefifind.cpp)
- [UEFIFind/uefifind.h](UEFIFind/uefifind.h)
- [UEFIFind/uefifind_main.cpp](UEFIFind/uefifind_main.cpp)
- [UEFITool/CMakeLists.txt](UEFITool/CMakeLists.txt)
- [UEFITool/uefitool.pro](UEFITool/uefitool.pro)
- [common/meson.build](common/meson.build)
- [fuzzing/CMakeLists.txt](fuzzing/CMakeLists.txt)

</details>



## Introduction

UEFIFind is a command-line utility for searching binary patterns within UEFI firmware images. It provides a powerful mechanism to locate specific byte sequences, making it invaluable for firmware reverse engineering, vulnerability research, and UEFI development. Unlike the graphical UEFITool application (see [UEFITool GUI](#3.1)), UEFIFind is designed for automated scripting, batch processing, and integration into other tools.

Sources: [UEFIFind/uefifind_main.cpp:1-28]()

## Architecture

UEFIFind shares much of its underlying architecture with other UEFITool components. It uses the core parsing components to build a model of the firmware and then provides specialized functionality for searching patterns within this model.

```mermaid
graph TD
    subgraph "UEFIFind Components"
        UEFIFind_Main["uefifind_main.cpp"] --> UEFIFind_Class["UEFIFind class"]
        UEFIFind_Class --> FindRecursive["findFileRecursive()"]
        UEFIFind_Class --> Find["find()"]
    end
    
    subgraph "Core Components"
        FfsParser["FfsParser"] --> TreeModel["TreeModel"]
        UEFIFind_Class --> FfsParser
    end
    
    subgraph "Input/Output"
        FirmwareImage["Firmware Image"] --> UEFIFind_Main
        PatternFiles["Pattern Files"] --> UEFIFind_Main
        UEFIFind_Main --> Results["Search Results (GUIDs)"]
    end
```

Sources: [UEFIFind/uefifind.h:27-43](), [UEFIFind/uefifind.cpp:19-31]()

The main components of UEFIFind include:

1. **UEFIFind Class**: Core implementation that handles pattern searching functionality
2. **FfsParser**: Shared component that parses UEFI firmware structures
3. **TreeModel**: Representation of the firmware hierarchy used for navigation and searching

## Search Functionality

UEFIFind provides three distinct search modes to target different parts of firmware components:

| Search Mode | Option      | Description                                          |
|-------------|-------------|------------------------------------------------------|
| Header      | `header`    | Searches only in file headers                        |
| Body        | `body`      | Searches only in file bodies/contents                |
| All         | `all`       | Searches in both headers and bodies                  |

Search results can be presented in two formats:

| Result Type | Option      | Description                                          |
|-------------|-------------|------------------------------------------------------|
| List        | `list`      | Lists GUIDs of all files containing the pattern      |
| Count       | `count`     | Returns only the count of matching files             |

Sources: [UEFIFind/uefifind_main.cpp:51-94]()

## Pattern Search Process

UEFIFind's search process works recursively through the firmware structure hierarchy:

```mermaid
flowchart TD
    Start["Start Search"] --> ParseFirmware["Parse Firmware Image"]
    ParseFirmware --> BuildTree["Build TreeModel"]
    BuildTree --> ConvertPattern["Convert Pattern String to Byte Array"]
    ConvertPattern --> RecursiveSearch["Start Recursive Search at Root"]
    
    subgraph "For Each Node in Tree"
        CheckType["Check Node Type"]
        CheckType --> FetchData["Fetch Appropriate Data Based on Search Mode"]
        FetchData --> PatternMatch["Attempt Pattern Match"]
        PatternMatch --> |"Match Found?"| AddResult["Add to Results"]
        PatternMatch --> |"No Match"| Continue["Continue to Next Node"]
        AddResult --> ProcessChildren["Process Children"]
        Continue --> ProcessChildren
        ProcessChildren --> |"Has Children"| NextNode["Next Node"]
        ProcessChildren --> |"No More Children"| SearchComplete["Search Complete"]
    end
    
    RecursiveSearch --> CheckType
    SearchComplete --> FormatResults["Format Results"]
    FormatResults --> Output["Output Results"]
```

Sources: [UEFIFind/uefifind.cpp:47-113]()

## Pattern Format

UEFIFind uses a simple yet powerful pattern format that supports wildcards:

- Hexadecimal byte values (e.g., `4D 5A 90 00`)
- Wildcards represented as question marks (e.g., `4D 5A ?? 00`)
- Patterns can include spaces between bytes for readability

For instance, to find all PE files, you could search for the MS-DOS header with the pattern `4D 5A 90 00` in the body of files.

Sources: [UEFIFind/uefifind.cpp:54-66]()

## Command-Line Usage

UEFIFind supports two primary modes of operation:

### 1. Single Pattern Search

```
UEFIFind imagefile {header|body|all} {list|count} pattern
```

This searches for a single pattern in the specified firmware image and outputs the results.

### 2. Multiple Pattern Search from File

```
UEFIFind imagefile file patternsfile
```

This reads multiple patterns from a file and searches for them in the firmware image. The pattern file should contain one search per line in the format:

```
{header|body|all} {list|count} pattern
```

Lines beginning with `#` are treated as comments and ignored.

Sources: [UEFIFind/uefifind_main.cpp:23-28](), [UEFIFind/uefifind_main.cpp:95-187]()

## Implementation Details

The core search implementation is handled by the `findFileRecursive` method, which:

1. Converts the hex pattern string into a byte array with a mask for wildcards
2. Recursively traverses the firmware tree structure
3. Extracts the appropriate data based on the search mode (header/body/all)
4. Performs pattern matching on each node
5. Collects matching files into a result set

Results are formatted as GUIDs, which uniquely identify UEFI firmware files. For freeform subtype GUID sections, both the file GUID and the section GUID are reported.

```mermaid
classDiagram
    class UEFIFind {
        -TreeModel* model
        -FfsParser* ffsParser
        -bool initDone
        +init(path)
        +find(mode, count, hexPattern, result)
        -findFileRecursive(index, hexPattern, mode, files)
    }
    
    class FfsParser {
        +parse(buffer)
    }
    
    class TreeModel {
        +header(index)
        +body(index)
        +type(index)
        +subtype(index)
        +findParentOfType(index, type)
    }
    
    UEFIFind --> FfsParser : uses
    UEFIFind --> TreeModel : uses
    FfsParser --> TreeModel : populates
```

Sources: [UEFIFind/uefifind.h:27-43](), [UEFIFind/uefifind.cpp:114-148]()

## Example Usage

### Finding MS-DOS Header in all files

```
UEFIFind firmware.rom body list "4D 5A 90 00"
```

### Counting files with a specific GUID

```
UEFIFind firmware.rom header count "84 67 9C 1E 0E 42 D5 11 8B FA 00 AA 00 3F C8 22"
```

### Using a patterns file for multiple searches

Create a file `patterns.txt`:
```
# Find MS-DOS headers
body list 4D 5A 90 00
# Find UEFI GUID
header list 84 67 9C 1E 0E 42 D5 11 8B FA 00 AA 00 3F C8 22
```

Then run:
```
UEFIFind firmware.rom file patterns.txt
```

Sources: [UEFIFind/uefifind_main.cpp:95-187]()

## Integration with Other Tools

UEFIFind is designed to work alongside the other tools in the UEFITool suite:

- Use UEFITool GUI to visually inspect and analyze firmware structure
- Use UEFIFind to locate specific patterns within the firmware
- Use UEFIExtract to extract and rebuild components once identified

This modular approach allows for powerful firmware analysis workflows, where each tool performs a specialized task in the analysis process.

Sources: [UEFIFind/CMakeLists.txt:9-70]()

---

# Page: Specialized Parsers

# Specialized Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [UEFITool/Info.plist](UEFITool/Info.plist)
- [UEFITool/uefitool.h](UEFITool/uefitool.h)
- [UEFITool/uefitool.ui](UEFITool/uefitool.ui)
- [UEFITool/uefitool_main.cpp](UEFITool/uefitool_main.cpp)
- [common/descriptor.h](common/descriptor.h)
- [common/fitparser.cpp](common/fitparser.cpp)
- [common/fitparser.h](common/fitparser.h)
- [common/me.h](common/me.h)
- [common/meparser.cpp](common/meparser.cpp)
- [common/nvram.cpp](common/nvram.cpp)
- [common/nvram.h](common/nvram.h)
- [common/nvramparser.cpp](common/nvramparser.cpp)

</details>



## Overview

The Specialized Parsers are components that extend UEFITool's parsing capabilities to handle specific firmware structures that require specialized knowledge to interpret. Unlike the general FFS (Firmware File System) parser which handles the standard UEFI structures, these parsers focus on vendor-specific or platform-specific data formats that appear in firmware images.

UEFITool includes three main specialized parsers:

1. **NVRAM Parser** - For parsing Non-Volatile RAM variable stores
2. **ME Parser** - For parsing Intel Management Engine regions
3. **FIT Parser** - For parsing Firmware Interface Tables in Intel platforms

These parsers are integral to UEFITool's ability to provide comprehensive firmware analysis, as they can extract and interpret data that would otherwise appear as opaque binary blobs.

## Architecture and Integration

The specialized parsers work together with the core FFS parser to provide a complete view of firmware components.

```mermaid
flowchart TD
    FirmwareImage["Firmware Image"]
    
    FirmwareImage --> FfsParser["FfsParser"]
    
    subgraph "Specialized Parsers"
        NvramParser["NvramParser"]
        MeParser["MeParser"]
        FitParser["FitParser"]
    end
    
    FfsParser --> TreeModel["TreeModel"]
    FfsParser --> NvramParser
    FfsParser --> MeParser
    FfsParser --> FitParser
    
    NvramParser --> TreeModel
    MeParser --> TreeModel
    FitParser --> TreeModel
    
    TreeModel --> |"Displays in"| UEFIToolGUI["UEFITool GUI"]
    
    subgraph "User Interface"
        UEFIToolGUI
        Messages["Parser Messages"]
        SecurityInfo["Security Info"]
        FitTable["FIT Table"]
    end
    
    NvramParser --> |"Generates"| Messages
    MeParser --> |"Generates"| Messages
    FitParser --> |"Generates"| Messages
    FitParser --> |"Produces"| SecurityInfo
    FitParser --> |"Produces"| FitTable
```

Sources: [common/nvramparser.cpp](), [common/meparser.cpp](), [common/fitparser.cpp](), [UEFITool/uefitool.h:135-150]()

## Parser Enabling Configuration

The specialized parsers can be conditionally compiled into UEFITool through preprocessor definitions:

| Parser | Compilation Flag |
|--------|------------------|
| NVRAM Parser | `U_ENABLE_NVRAM_PARSING_SUPPORT` |
| ME Parser | `U_ENABLE_ME_PARSING_SUPPORT` |
| FIT Parser | `U_ENABLE_FIT_PARSING_SUPPORT` |

Each parser will provide a functional implementation when its flag is defined, or a stub implementation otherwise to maintain API compatibility.

Sources: [common/nvramparser.cpp:15](), [common/meparser.cpp:23](), [common/fitparser.cpp:15-16](), [common/fitparser.h:30-99]()

## NVRAM Parser

The NVRAM Parser handles various types of non-volatile variable stores found in UEFI firmware. These stores contain configuration settings, boot options, and other variables used by the firmware and operating systems.

### NVRAM Store Types

```mermaid
classDiagram
    class "NVRAM Parser" {
        +parseNvarStore()
        +parseNvramVolumeBody()
    }
    
    "NVRAM Parser" -- "NVAR Store"
    "NVRAM Parser" -- "VSS Store"
    "NVRAM Parser" -- "VSS2 Store"
    "NVRAM Parser" -- "FTW Store"
    "NVRAM Parser" -- "Apple Stores"
    "NVRAM Parser" -- "EVSA Store"
    
    class "NVAR Store" {
        +Signature: "NVAR"
        +Variables with GUID
        +Variables with names
    }
    
    class "VSS Store" {
        +Signature: "$VSS"
        +Standard variables
        +Authenticated variables
        +Intel legacy variables
        +Apple variables
    }
    
    class "VSS2 Store" {
        +Signature: GUID
        +Similar to VSS but with
        +different alignment
    }
    
    class "FTW Store" {
        +Fault Tolerant Write
        +Working block for safe
        +variable updates
    }
    
    class "Apple Stores" {
        +SYSF/GAID stores
        +Proprietary format
    }
    
    class "EVSA Store" {
        +Phoenix-specific
        +Variable storage
    }
```

Sources: [common/nvramparser.cpp:43-302](), [common/nvramparser.cpp:304-863](), [common/nvram.h:28-307]()

### NVRAM Store Formats

The NVRAM Parser processes several different storage formats:

1. **NVAR Store** - An older variable storage format identified by the "NVAR" signature, used in some UEFI implementations.
2. **VSS Store** - Variable Storage Store format (identified by "$VSS", "$SVS", or "$NSS" signatures) used in UEFI-compliant implementations.
3. **VSS2 Store** - A newer version of the VSS format identified by specific GUIDs rather than a fixed signature.
4. **FTW Store** - Fault Tolerant Write store, used to safely update NVRAM variables.
5. **Vendor-specific stores** - Including Apple SYSF/GAID stores, Insyde FDC stores, and Phoenix EVSA stores.

Each store contains variable entries with headers, names, and data. The parser identifies these structures, validates them, and adds them to the TreeModel for visualization.

Sources: [common/nvram.h:28-176](), [common/nvram.h:177-308]()

### NVRAM Parsing Process

```mermaid
flowchart TD
    NVRAMVolume["NVRAM Volume"]
    NVRAMVolume --> |"Find store header"| DetectStoreType["Detect Store Type"]
    
    DetectStoreType --> |"NVAR signature"| ParseNVAR["Parse NVAR Store"]
    DetectStoreType --> |"$VSS signature"| ParseVSS["Parse VSS Store"]
    DetectStoreType --> |"VSS2 GUID"| ParseVSS2["Parse VSS2 Store"]
    DetectStoreType --> |"FTW signature"| ParseFTW["Parse FTW Store"]
    DetectStoreType --> |"EVSA signature"| ParseEVSA["Parse EVSA Store"]
    DetectStoreType --> |"_FLASH_MAP signature"| ParseFlashMap["Parse Phoenix Flash Map"]
    DetectStoreType --> |"_FDC signature"| ParseFDC["Parse Insyde FDC"]
    DetectStoreType --> |"Fsys/Gaid signature"| ParseApple["Parse Apple Store"]
    
    subgraph "For each variable entry"
        ParseHeader["Parse Entry Header"]
        ExtractName["Extract Variable Name"]
        ExtractGUID["Extract Variable GUID"]
        ExtractData["Extract Variable Data"]
        ValidateEntry["Validate Entry"]
    end
    
    ParseNVAR --> ParseHeader
    ParseVSS --> ParseHeader
    ParseVSS2 --> ParseHeader
    ParseFTW --> ParseHeader
    ParseEVSA --> ParseHeader
    ParseFlashMap --> ParseHeader
    ParseFDC --> ParseHeader
    ParseApple --> ParseHeader
    
    ParseHeader --> ExtractName
    ExtractName --> ExtractGUID
    ExtractGUID --> ExtractData
    ExtractData --> ValidateEntry
    
    ValidateEntry --> |"Valid"| AddToModel["Add to TreeModel"]
    ValidateEntry --> |"Invalid"| MarkInvalid["Mark as Invalid Entry"]
    
    MarkInvalid --> AddToModel
```

Sources: [common/nvramparser.cpp:304-863]()

## ME Parser

The ME Parser handles Intel Management Engine regions, which contain firmware for the Intel ME subsystem. This subsystem operates independently from the main CPU and provides platform management features.

### ME Region Formats

```mermaid
classDiagram
    class "MEParser" {
        +parseMeRegionBody()
        +parseFptRegion()
        +parseIfwi16Region()
        +parseIfwi17Region()
    }
    
    "MEParser" -- "FPT Format"
    "MEParser" -- "IFWI 1.6 Format"
    "MEParser" -- "IFWI 1.7 Format"
    
    class "FPT Format" {
        +Signature: "$FPT"
        +Contains partitions
        +Traditional format
    }
    
    class "IFWI 1.6 Format" {
        +Integrated Firmware Image
        +Data and Boot partitions
        +Contains FPT in Data partition
    }
    
    class "IFWI 1.7 Format" {
        +Extended IFWI format
        +Additional fields
        +Contains FPT in Data partition
    }
    
    "FPT Format" -- "Partition"
    "IFWI 1.6 Format" -- "Data Partition"
    "IFWI 1.6 Format" -- "Boot Partitions"
    "IFWI 1.7 Format" -- "Data Partition" 
    "IFWI 1.7 Format" -- "Boot Partitions"
    "IFWI 1.7 Format" -- "Temp Page"
    
    class "Partition" {
        +Name (4 chars)
        +Offset
        +Size
        +Type
    }
    
    class "Data Partition" {
        +Contains FPT
        +ME firmware components
    }
    
    class "Boot Partitions" {
        +Up to 5 partitions
        +BPDT structure
    }
    
    class "Temp Page" {
        +Temporary storage
        +Used during updates
    }
```

Sources: [common/meparser.cpp:39-101](), [common/me.h:21-119]()

### ME Parsing Process

The ME Parser first identifies the format of the ME region:

1. **FPT Format** - Traditional format with a "$FPT" signature (possibly preceded by a ROM bypass vector).
2. **IFWI 1.6 Format** - Integrated Firmware Image with Data and Boot partitions.
3. **IFWI 1.7 Format** - Extended IFWI format with additional header fields.

Once the format is identified, the parser processes the partition table and extracts individual partitions. For data partitions containing FPT, it recursively parses the FPT structure. For boot partitions, it delegates to the FFS parser to handle BPDT (Boot Partition Descriptor Table) structures.

Sources: [common/meparser.cpp:39-101](), [common/meparser.cpp:103-332](), [common/meparser.cpp:334-491]()

## FIT Parser

The FIT (Firmware Interface Table) Parser handles the parsing of the Firmware Interface Table found in Intel platforms. This table contains pointers to critical firmware components needed during the platform initialization process.

### FIT Table Entries

```mermaid
classDiagram
    class "FitParser" {
        +parseFit()
        +parseFitEntryMicrocode()
        +parseFitEntryAcm()
        +parseFitEntryBootGuardKeyManifest()
        +parseFitEntryBootGuardBootPolicy()
    }
    
    "FitParser" -- "FIT Header"
    "FitParser" -- "Microcode Entries"
    "FitParser" -- "ACM Entries"
    "FitParser" -- "Boot Guard Entries"
    "FitParser" -- "Other Entries"
    
    class "FIT Header" {
        +Signature: "_FIT_"
        +Contains table size
        +Contains version
    }
    
    class "Microcode Entries" {
        +CPU microcode updates
        +Processor signatures
        +Revision information
    }
    
    class "ACM Entries" {
        +Authenticated Code Modules
        +Used for secure boot
        +Contains public keys
    }
    
    class "Boot Guard Entries" {
        +Key Manifest
        +Boot Policy
        +Security information
    }
    
    class "Other Entries" {
        +TXT Policy
        +TPM Policy
        +Various firmware components
    }
```

Sources: [common/fitparser.cpp:32-201](), [common/fitparser.cpp:251-277](), [common/fitparser.cpp:279-392](), [common/fitparser.cpp:394-627](), [common/fitparser.cpp:629-869]()

### FIT Security Validation

A key feature of the FIT Parser is its ability to validate the Boot Guard security components:

1. **ACM (Authenticated Code Module)** - Contains the code that initializes the platform security.
2. **Key Manifest** - Contains the keys used to verify the Boot Policy.
3. **Boot Policy** - Contains the policy for secure boot validation.

The parser extracts and validates these components, checking that:
- If an ACM is present, a Key Manifest should also be present
- If both are present, a Boot Policy should also be present
- The Key Manifest hash should match the hash of the public key in the Boot Policy

This validation helps identify potential security issues in the firmware's secure boot implementation.

Sources: [common/fitparser.cpp:182-198]()

### FIT Parsing Process

```mermaid
flowchart TD
    FirmwareImage["Firmware Image"]
    FirmwareImage --> |"Search for signature"| FindFitTable["Find FIT Table"]
    FindFitTable --> |"Validate signature"| ParseHeader["Parse FIT Header"]
    ParseHeader --> |"For each entry"| ProcessEntries["Process FIT Entries"]
    
    ProcessEntries --> |"Type: Microcode"| ParseMicrocode["Parse Microcode Entry"]
    ProcessEntries --> |"Type: ACM"| ParseACM["Parse ACM Entry"]
    ProcessEntries --> |"Type: Key Manifest"| ParseKeyManifest["Parse Key Manifest"]
    ProcessEntries --> |"Type: Boot Policy"| ParseBootPolicy["Parse Boot Policy"]
    ProcessEntries --> |"Other types"| StoreOtherEntry["Store Basic Entry Info"]
    
    ParseMicrocode --> |"Extract CPU info"| AddToTable["Add to FIT Table"]
    ParseACM --> |"Extract ACM info"| AddToTable
    ParseKeyManifest --> |"Extract key info"| AddToTable
    ParseBootPolicy --> |"Extract policy info"| AddToTable
    StoreOtherEntry --> AddToTable
    
    AddToTable --> ValidateBootGuard["Validate Boot Guard Components"]
    ValidateBootGuard --> |"Display results"| SecurityInfo["Security Info Tab"]
```

Sources: [common/fitparser.cpp:32-201](), [common/fitparser.cpp:203-249](), [UEFITool/uefitool.h:166-171]()

## Integration with UEFITool GUI

The specialized parsers are integrated into the UEFITool GUI through dedicated tabs and features:

1. **Parser Messages Tab** - Displays messages from all parsers, including specialized ones.
2. **FIT Tab** - Shows the parsed Firmware Interface Table entries.
3. **Security Tab** - Displays security-related information extracted by the FIT parser.

The parsers deliver their results to the TreeModel, which is displayed in the main UI structure tree. They also provide messages that are shown in the parser messages tab, and specialized information like the FIT table and security details.

Sources: [UEFITool/uefitool.h:135-171](), [UEFITool/uefitool.ui:139-246]()

## Practical Usage

The specialized parsers extend UEFITool's capabilities for advanced firmware analysis:

1. **NVRAM Analysis** - Extract and inspect configuration variables stored in NVRAM.
2. **ME Region Analysis** - Examine Intel ME firmware components.
3. **Security Analysis** - Validate Boot Guard implementation and security features.

These capabilities are essential for various firmware analysis tasks:
- Recovering lost BIOS passwords stored in NVRAM
- Examining vendor-specific firmware components
- Verifying proper implementation of security features
- Troubleshooting firmware configuration issues

## Conclusion

The specialized parsers in UEFITool provide the capability to analyze complex, vendor-specific structures within UEFI firmware. By handling NVRAM stores, ME regions, and FIT tables, these parsers enable comprehensive firmware analysis beyond the standard UEFI structures.

These parsers work together with the core FFS parser to build a complete representation of the firmware in the TreeModel, which is then presented to the user through the UEFITool GUI. The combination of standard UEFI parsing and specialized parsing makes UEFITool a powerful tool for firmware analysis and modification.

---

# Page: NVRAM Parser

# NVRAM Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/generated/ami_nvar.cpp](common/generated/ami_nvar.cpp)
- [common/generated/ami_nvar.h](common/generated/ami_nvar.h)
- [common/generated/edk2_vss.cpp](common/generated/edk2_vss.cpp)
- [common/generated/edk2_vss.h](common/generated/edk2_vss.h)
- [common/generated/edk2_vss2.cpp](common/generated/edk2_vss2.cpp)
- [common/generated/edk2_vss2.h](common/generated/edk2_vss2.h)
- [common/generated/insyde_fdc.cpp](common/generated/insyde_fdc.cpp)
- [common/ksy/ami_nvar.ksy](common/ksy/ami_nvar.ksy)
- [common/ksy/edk2_vss.ksy](common/ksy/edk2_vss.ksy)
- [common/ksy/edk2_vss2.ksy](common/ksy/edk2_vss2.ksy)
- [common/ksy/insyde_fdc.ksy](common/ksy/insyde_fdc.ksy)
- [common/nvram.cpp](common/nvram.cpp)
- [common/nvram.h](common/nvram.h)
- [common/nvramparser.cpp](common/nvramparser.cpp)
- [common/nvramparser.h](common/nvramparser.h)
- [kaitai_regenerate.sh](kaitai_regenerate.sh)

</details>



The NVRAM Parser is a specialized component within the UEFITool codebase responsible for parsing and interpreting NVRAM (Non-Volatile Random Access Memory) data structures found in UEFI firmware images. This parser handles various proprietary and standard NVRAM storage formats used by different firmware vendors, allowing the extraction and analysis of NVRAM variables and their properties.

## Overview and Architecture

The NVRAM Parser works as a secondary parser that typically processes sections of firmware after the main FFS (Firmware File System) parser has identified potential NVRAM volumes or stores. It integrates with the TreeModel system to represent parsed NVRAM contents hierarchically.

```mermaid
graph TD
    subgraph "NVRAM Parser Components"
        NP["NvramParser"] --> NVAR["NVAR Parser"]
        NP --> VSS["VSS Parser"]
        NP --> VSS2["VSS2 Parser"]
        NP --> FTW["FTW Parser"]
        NP --> Other["Other Formats<br/>(Apple, Insyde, etc.)"]
    end

    subgraph "Integration Points"
        FfsParser -- "Identifies NVRAM<br/>volumes" --> NP
        NP -- "Adds parsed items" --> TreeModel
    end

    subgraph "Entry Points"
        parseNvramVolumeBody["parseNvramVolumeBody()"] --> FormatDetection["Format Detection Logic"]
        parseNvarStore["parseNvarStore()"] --> NVAR
    end
```

Sources: [common/nvramparser.h:27-50](), [common/nvramparser.cpp:43-302](), [common/nvramparser.cpp:304-710]()

The NVRAM Parser is implemented as a class (`NvramParser`) with two primary parsing entry points and uses generated parsers derived from Kaitai Struct templates for specific formats. The parser supports conditional compilation with the `U_ENABLE_NVRAM_PARSING_SUPPORT` flag.

## Supported NVRAM Formats

The parser supports multiple NVRAM storage formats, each with distinct structures and characteristics:

### 1. NVAR Format (AMI Aptio)

NVAR is a common format used in AMI Aptio firmware. The parser handles the linked list structure of NVAR entries, each potentially containing variable names, GUIDs, and data.

```mermaid
classDiagram
    class NVAR_ENTRY_HEADER {
        +UINT32 Signature
        +UINT16 Size
        +UINT32 Next:24
        +UINT32 Attributes:8
    }
    
    class NVAR_Store {
        +NVAR_ENTRY[] Entries
        +GUID_Store GuidStore
    }
    
    NVAR_Store --> NVAR_ENTRY_HEADER: contains
    NVAR_ENTRY_HEADER --> "Variable Data": contains
```

Sources: [common/nvram.h:38-43](), [common/nvramparser.cpp:43-302](), [common/ksy/ami_nvar.ksy:1-163]()

### 2. VSS Format (Variable Storage Service)

VSS is the TianoCore standard variable storage format, used in many UEFI implementations. Variables are stored sequentially with standard, authenticated, or Apple-specific formats.

```mermaid
classDiagram
    class VSS_VARIABLE_STORE_HEADER {
        +UINT32 Signature
        +UINT32 Size
        +UINT8 Format
        +UINT8 State
        +UINT16 Reserved
        +UINT32 Reserved1
    }
    
    class VSS_VARIABLE_HEADER {
        +UINT16 StartId
        +UINT8 State
        +UINT8 Reserved
        +UINT32 Attributes
        +UINT32 NameSize
        +UINT32 DataSize
        +EFI_GUID VendorGuid
    }
    
    class VSS_AUTH_VARIABLE_HEADER {
        +UINT16 StartId
        +UINT8 State
        +UINT8 Reserved
        +UINT32 Attributes
        +UINT64 MonotonicCounter
        +EFI_TIME Timestamp
        +UINT32 PubKeyIndex
        +UINT32 NameSize
        +UINT32 DataSize
        +EFI_GUID VendorGuid
    }
    
    VSS_VARIABLE_STORE_HEADER --> VSS_VARIABLE_HEADER: contains
    VSS_VARIABLE_STORE_HEADER --> VSS_AUTH_VARIABLE_HEADER: contains
```

Sources: [common/nvram.h:84-92](), [common/nvram.h:93-139](), [common/ksy/edk2_vss.ksy:1-159]()

### 3. VSS2 Format

VSS2 is an updated version of the VSS format with a different header structure, identified by GUIDs rather than signatures, and with 4-byte alignment for entries.

```mermaid
classDiagram
    class VSS2_VARIABLE_STORE_HEADER {
        +EFI_GUID Signature
        +UINT32 Size
        +UINT8 Format
        +UINT8 State
        +UINT16 Reserved
        +UINT32 Reserved1
    }
    
    VSS2_VARIABLE_STORE_HEADER --> "VSS2 Variables": contains
```

Sources: [common/nvram.h:169-177](), [common/ksy/edk2_vss2.ksy:1-151]()

### 4. FTW (Fault Tolerant Working) Blocks

FTW blocks store data for fault-tolerant write operations during firmware updates.

```mermaid
classDiagram
    class EFI_FAULT_TOLERANT_WORKING_BLOCK_HEADER32 {
        +EFI_GUID Signature
        +UINT32 Crc
        +UINT8 State
        +UINT8 Reserved[3]
        +UINT32 WriteQueueSize
    }
    
    class EFI_FAULT_TOLERANT_WORKING_BLOCK_HEADER64 {
        +EFI_GUID Signature
        +UINT32 Crc
        +UINT8 State
        +UINT8 Reserved[3]
        +UINT64 WriteQueueSize
    }
```

Sources: [common/nvram.h:196-217]()

### 5. Other Supported Formats

The parser also supports:
- Apple SYSF/SVS/NSS store formats
- Insyde FDC (Factory Data Copy)
- Phoenix EVSA
- Phoenix Flash Map

## Parsing Process

The NVRAM parsing process follows a systematic approach to detect and handle various formats:

```mermaid
flowchart TD
    Start["parseNvramVolumeBody()"] --> TryVSS["Try parsing as VSS format"]
    TryVSS -- "Success" --> ParseVSS["Parse VSS variables"]
    TryVSS -- "Failure" --> TryVSS2["Try parsing as VSS2 format"]
    TryVSS2 -- "Success" --> ParseVSS2["Parse VSS2 variables"]
    TryVSS2 -- "Failure" --> TryFTW["Try parsing as FTW block"]
    TryFTW -- "Success" --> ParseFTW["Parse FTW data"]
    TryFTW -- "Failure" --> TryOthers["Try other formats<br/>(EVSA, Apple, etc.)"]
    
    ParseVSS --> AddTreeItems["Add parsed items to tree model"]
    ParseVSS2 --> AddTreeItems
    ParseFTW --> AddTreeItems
    TryOthers --> AddTreeItems
    
    subgraph "NVAR Specific Parsing"
        StartNVAR["parseNvarStore()"] --> IdentifyNVAR["Identify NVAR signature"]
        IdentifyNVAR --> ParseEntries["Parse NVAR entries"]
        ParseEntries --> ProcessGUIDs["Process GUID store"]
        ParseEntries --> ProcessSpecialEntries["Process special entries<br/>(links, data-only)"]
    end
```

Sources: [common/nvramparser.cpp:304-710](), [common/nvramparser.cpp:43-302]()

### Main Parsing Steps:

1. **Format Detection**: The parser attempts to identify the NVRAM format by checking signatures, header structures, and other format-specific markers.

2. **Structure Parsing**: Once a format is identified, the parser reads and interprets the structure according to the format's specification.

3. **Variable Extraction**: The parser extracts individual variables, including their names, GUIDs, attributes, and data.

4. **Tree Model Population**: Parsed elements are added to the tree model with appropriate types, subtypes, and information.

5. **Special Cases Handling**: The parser handles special cases like data-only entries, authentication data, checksum verification, and extended attributes.

## Kaitai Struct Integration

The NVRAM Parser leverages Kaitai Struct for format definition and parser generation:

```mermaid
graph LR
    subgraph "Kaitai Integration"
        KSY["KSY Format Files<br/>(common/ksy/)"] --> |"kaitai-struct-compiler"| GeneratedParsers["Generated C++ Parsers<br/>(common/generated/)"]
        GeneratedParsers --> |"Used by"| NvramParser
    end
```

Sources: [kaitai_regenerate.sh:1-67](), [common/nvramparser.cpp:26-37]()

The project uses Kaitai Struct templates (`.ksy` files) to define various NVRAM format structures declaratively. These templates are then compiled into C++ parser classes using the `kaitai-struct-compiler`. The regeneration process is handled by the `kaitai_regenerate.sh` script.

## Key Classes and Methods

### NvramParser Class

```mermaid
classDiagram
    class NvramParser {
        -TreeModel* model
        -FfsParser* ffsParser
        -std::vector<std::pair<UString, UModelIndex>> messagesVector
        +NvramParser(TreeModel*, FfsParser*)
        +parseNvramVolumeBody(UModelIndex, UINT32) USTATUS
        +parseNvarStore(UModelIndex) USTATUS
        +getMessages() std::vector<std::pair<UString, UModelIndex>>
        +clearMessages() void
    }
```

Sources: [common/nvramparser.h:27-50]()

### Key Methods:

1. **parseNvramVolumeBody**: Main entry point for parsing NVRAM volumes
   - Parameters: Index in the tree model, optional FDC store size override
   - Detects and parses various NVRAM store formats

2. **parseNvarStore**: Specific parser for NVAR format stores
   - Parameters: Index in the tree model
   - Parses NVAR entries and their related metadata

## Attribute Handling

The parser provides conversions between binary attribute flags and human-readable strings for different formats:

| Format | Attribute Conversion Function |
|--------|------------------------------|
| NVAR   | `nvarAttributesToUString()`, `nvarExtendedAttributesToUString()` |
| VSS/VSS2 | `vssAttributesToUString()` |
| EVSA   | `evsaAttributesToUString()` |

Sources: [common/nvram.cpp:78-141]()

## Conclusion

The NVRAM Parser is a comprehensive component capable of handling various NVRAM storage formats used in UEFI firmware. It integrates with the TreeModel system to present parsed NVRAM data in a hierarchical structure and leverages Kaitai Struct for efficient format handling. The parser's modular design allows for extension to support additional formats while maintaining a consistent interface for integration with the broader UEFITool framework.

---

# Page: Firmware Interface Table (FIT) Parser

# Firmware Interface Table (FIT) Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/uefitool.h](UEFITool/uefitool.h)
- [UEFITool/uefitool.ui](UEFITool/uefitool.ui)
- [common/ffs.cpp](common/ffs.cpp)
- [common/ffs.h](common/ffs.h)
- [common/ffsbuilder.cpp](common/ffsbuilder.cpp)
- [common/ffsbuilder.h](common/ffsbuilder.h)
- [common/fitparser.cpp](common/fitparser.cpp)
- [common/fitparser.h](common/fitparser.h)

</details>



The Firmware Interface Table (FIT) Parser is a specialized component in UEFITool that locates, parses, and validates the Intel Firmware Interface Table within firmware images. The FIT is a critical structure in Intel-based platforms that helps the CPU locate essential firmware components during boot, including microcode updates, authenticated code modules, and security elements like Boot Guard.

## Overview and Purpose

The FIT Parser analyzes firmware images to:

1. Locate the FIT table using its signature and reference pointer
2. Parse and validate FIT entries
3. Extract information about microcode updates, ACMs, and Boot Guard components
4. Validate Boot Guard security chains
5. Present the data in a structured format for analysis

For more general information about firmware parsing, see [Core Components](#2.1).

## Architecture and Integration

The FIT Parser is implemented in the `FitParser` class, which integrates with the UEFITool's model-view architecture. Its primary integration points are with the TreeModel (providing data structures) and the FfsParser (providing image context).

```mermaid
classDiagram
    class FitParser {
        -TreeModel* model
        -FfsParser* ffsParser
        -vector fitTable
        -UString securityInfo
        -bool bgAcmFound
        -bool bgKeyManifestFound
        -bool bgBootPolicyFound
        +parseFit(UModelIndex)
        -findFitRecursive()
        -parseFitEntryMicrocode()
        -parseFitEntryAcm()
        -parseFitEntryBootGuardKeyManifest()
        -parseFitEntryBootGuardBootPolicy()
    }
    
    class UEFITool {
        -FitParser* fitParser
        -showFitTable()
        -showSecurityInfo()
    }
    
    class TreeModel {
        +body(UModelIndex)
        +header(UModelIndex)
        +base(UModelIndex)
    }
    
    class FfsParser {
        +UINT32 addressDiff
        +UModelIndex lastVtf
    }
    
    UEFITool --> FitParser : creates
    FitParser --> TreeModel : accesses
    FitParser --> FfsParser : uses for addressing
    UEFITool --> "fitTableWidget" : displays FIT entries
    UEFITool --> "securityEdit" : displays security info
```

Sources: [common/fitparser.h:31-76](), [UEFITool/uefitool.h:137-141](), [UEFITool/uefitool.ui:196-202](), [UEFITool/uefitool.ui:229-241]()

## FIT Table Structure

The FIT is a table of entries that provide pointers to various firmware components. It must be located at a specific address in the firmware image, with the pointer to it stored in the last 4 bytes of the flash chip, offset by 16 bytes from the end.

```mermaid
graph TD
    subgraph "Flash Image"
        FITPointer["FIT Pointer\n(At Flash End - 16 bytes)"] --> FITTable
        
        subgraph "FIT Table"
            FITHeader["FIT Header\n(Type 0x00)"]
            
            MCEntry["Microcode Entry\n(Type 0x01)"] --> Microcode["CPU Microcode Update"]
            ACMEntry["ACM Entry\n(Type 0x02)"] --> ACM["Authenticated Code Module"]
            KMEntry["Key Manifest Entry\n(Type 0x0B)"] --> KeyManifest["Boot Guard Key Manifest"]
            BPEntry["Boot Policy Entry\n(Type 0x0C)"] --> BootPolicy["Boot Guard Boot Policy"]
            
            FITHeader --- MCEntry
            FITHeader --- ACMEntry
            FITHeader --- KMEntry
            FITHeader --- BPEntry
        end
    end
```

Each FIT entry has the following structure:

| Field | Size | Description |
|-------|------|-------------|
| Address | 8 bytes | Physical address of the component |
| Size | 3 bytes | Size of the component in 16-byte units |
| Reserved | 1 byte | Reserved field |
| Version | 2 bytes | Component version |
| Type | 1 byte | Entry type (e.g., 0x01 for microcode) |
| Checksum | 1 byte | Optional checksum of the entry |

Sources: [common/fitparser.cpp:67-70](), [common/fitparser.cpp:75-80](), [common/fitparser.cpp:204-249]()

## Parsing Process

The FIT parsing process follows a structured approach to discover and analyze the table:

```mermaid
flowchart TD
    Start["parseFit(index)"] --> ResetState["Reset parser state"]
    ResetState --> FindFIT["Find FIT table\nfindFitRecursive(index, fitIndex, fitOffset)"]
    
    FindFIT --> FITFound{"FIT found?"}
    FITFound -- "No" --> End["Return success\n(No FIT to parse)"]
    
    FITFound -- "Yes" --> ValidateHeader["Validate FIT header\nCheck signature and checksum"]
    ValidateHeader --> ProcessHeader["Process FIT header\nAdd to fitTable"]
    
    ProcessHeader --> ProcessEntries["Process FIT entries"]
    
    subgraph "Process each entry"
        ProcessEntries --> EntryLoop["For each entry i = 1 to header.Size"]
        EntryLoop --> CheckEntryType["Check entry type"]
        
        CheckEntryType --> MicrocodeType{"Type == Microcode?"}
        MicrocodeType -- "Yes" --> ParseMicrocode["parseFitEntryMicrocode()"]
        
        MicrocodeType -- "No" --> AcmType{"Type == ACM?"}
        AcmType -- "Yes" --> ParseAcm["parseFitEntryAcm()"]
        
        AcmType -- "No" --> KmType{"Type == Key Manifest?"}
        KmType -- "Yes" --> ParseKm["parseFitEntryBootGuardKeyManifest()"]
        
        KmType -- "No" --> BpType{"Type == Boot Policy?"}
        BpType -- "Yes" --> ParseBp["parseFitEntryBootGuardBootPolicy()"]
        
        ParseMicrocode --> AddToTable["Add entry to fitTable"]
        ParseAcm --> AddToTable
        ParseKm --> AddToTable
        ParseBp --> AddToTable
        
        AddToTable --> NextEntry["Next entry"]
        NextEntry --> EntryLoop
    end
    
    ProcessEntries --> CheckBootGuard["Check Boot Guard components\nvalidate security chain"]
    CheckBootGuard --> End
```

Sources: [common/fitparser.cpp:32-201](), [common/fitparser.cpp:204-249]()

## Entry Parsing Details

The parser handles different types of FIT entries with specialized methods:

### Microcode Parsing

Microcode entries point to CPU microcode updates. The parser validates the microcode header structure and extracts information such as processor signature, revision, and date.

```cpp
// Simplified microcode parsing logic
USTATUS FitParser::parseFitEntryMicrocode(const UByteArray & microcode, const UINT32 localOffset, 
                                         const UModelIndex & parent, UString & info, UINT32 &realSize)
{
    // Validate microcode header
    const INTEL_MICROCODE_HEADER* ucodeHeader = 
        (const INTEL_MICROCODE_HEADER*)(microcode.constData() + localOffset);
    
    // Extract information
    info = usprintf("CpuSignature: %08Xh, Revision: %08Xh, Date: %02X.%02X.%04X",
                    ucodeHeader->ProcessorSignature,
                    ucodeHeader->UpdateRevision,
                    ucodeHeader->DateDay,
                    ucodeHeader->DateMonth,
                    ucodeHeader->DateYear);
    realSize = ucodeHeader->TotalSize;
}
```

Sources: [common/fitparser.cpp:251-277]()

### Authenticated Code Module (ACM) Parsing

ACM entries point to Intel Authenticated Code Modules used for secure initialization. The parser uses the Kaitai Struct library to parse the ACM structure and extract details such as:

- Module type and subtype
- Header version
- ACM SVN (Security Version Number)
- RSA public key and signature

Sources: [common/fitparser.cpp:279-392]()

### Boot Guard Components

The FIT Parser handles two critical Boot Guard components:

#### Key Manifest

The Key Manifest contains the public key that verifies the Boot Policy. The parser supports both v1 and v2 of the Key Manifest structure and extracts:

- Key versions and SVNs
- Public keys and signatures
- Key hashes used for FPF (Field Programmable Fuses)

Sources: [common/fitparser.cpp:394-627]()

#### Boot Policy

The Boot Policy defines the measured boot policy and contains settings such as:

- Boot policy flags (debug, measured boot)
- IBB (Initial Boot Block) segments
- OBB (OEM Boot Block) segments
- TXT policy

The parser extracts these settings and validates that the public key hash in the Boot Policy matches the key in the Key Manifest.

Sources: [common/fitparser.cpp:629-1132]()

## Boot Guard Validation

When Boot Guard components are found, the parser performs additional validation to ensure security integrity:

1. Checks that both ACM and Key Manifest are present when one is found
2. Verifies that Boot Policy is present when ACM and Key Manifest are found
3. Validates that the key hash in the Key Manifest matches the hash of the public key in the Boot Policy

This validation helps identify misconfigured or potentially compromised Boot Guard implementations.

Sources: [common/fitparser.cpp:182-201]()

## Integration with UEFITool GUI

The FIT Parser is integrated into the UEFITool GUI through dedicated tabs:

1. **FIT Tab**: Displays the parsed FIT table entries in a tabular format with columns for:
   - Address
   - Size
   - Version
   - Checksum
   - Type
   - Additional information

2. **Security Tab**: Shows detailed security information extracted from Boot Guard components, including:
   - ACM details and RSA keys
   - Key Manifest details and hashes
   - Boot Policy settings and measurements

Users can click on entries in the FIT table to navigate to the corresponding component in the firmware structure tree.

```mermaid
sequenceDiagram
    participant User
    participant UEFITool
    participant FitParser
    
    User->>UEFITool: Open firmware image
    UEFITool->>FitParser: parseFit(rootIndex)
    FitParser-->>UEFITool: Return fitTable and securityInfo
    
    UEFITool->>UEFITool: showFitTable()
    UEFITool->>UEFITool: showSecurityInfo()
    
    UEFITool-->>User: Display data in FIT and Security tabs
    
    User->>UEFITool: Click on FIT entry
    UEFITool->>UEFITool: scrollTreeView() to component
    UEFITool-->>User: Highlight component in tree view
```

Sources: [UEFITool/uefitool.ui:176-242](), [UEFITool/uefitool.h:162-163]()

## Enabling FIT Parsing Support

The FIT Parser can be conditionally compiled with the `U_ENABLE_FIT_PARSING_SUPPORT` flag. When this flag is not defined, a stub implementation is provided to maintain API compatibility without the actual parsing functionality.

Sources: [common/fitparser.h:30-99]()

## Error Handling

The FIT Parser reports errors and warnings through a message system. These messages include:

- FIT table not found or invalid
- Invalid checksums
- Missing Boot Guard components
- Key hash mismatches

The messages are displayed in the UEFITool interface to help users identify and diagnose issues with the firmware's FIT implementation.

Sources: [common/fitparser.cpp:70-71](), [common/fitparser.cpp:82-83](), [common/fitparser.cpp:193-195]()

---

# Page: Management Engine (ME) Parser

# Management Engine (ME) Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [UEFITool/Info.plist](UEFITool/Info.plist)
- [UEFITool/uefitool_main.cpp](UEFITool/uefitool_main.cpp)
- [common/descriptor.h](common/descriptor.h)
- [common/ffs.cpp](common/ffs.cpp)
- [common/ffs.h](common/ffs.h)
- [common/ffsbuilder.cpp](common/ffsbuilder.cpp)
- [common/ffsbuilder.h](common/ffsbuilder.h)
- [common/me.h](common/me.h)
- [common/meparser.cpp](common/meparser.cpp)

</details>



## Purpose and Scope

The Management Engine (ME) Parser is a specialized component within UEFITool that analyzes and interprets Intel Management Engine regions found in firmware images. This component is responsible for parsing various ME region formats, extracting their internal structure, and presenting this information in a navigable tree format. This page covers the implementation details, data structures, and parsing workflow of the ME Parser.

For information about general parsing principles in UEFITool, see [Core Components](#2.1). For information about other specialized parsers, see [NVRAM Parser](#4.1) and [Firmware Interface Table (FIT) Parser](#4.2).

Sources: [common/meparser.cpp:13-16]()

## ME Region Overview

The Intel Management Engine (ME) is a microcontroller with its own operating system that runs independently from the main CPU. It has access to system memory, PCI configuration space, and can communicate with the network interface even when the main system is powered off. ME firmware is stored in a dedicated region of the system flash chip.

```mermaid
flowchart TD
    subgraph "ME Region Formats"
        FPT["FPT-based Format"] -->|"Older ME Versions"| FPTStructure["FPT Header + Partitions"]
        IFWI16["IFWI 1.6 Format"] -->|"Newer ME Versions"| IFWI16Structure["IFWI 1.6 Header + Partitions"]
        IFWI17["IFWI 1.7 Format"] -->|"Latest ME Versions"| IFWI17Structure["IFWI 1.7 Header + Partitions"]
    end
```

Sources: [common/me.h:1-121](), [common/meparser.cpp:39-101]()

## ME Region Structures

The ME Parser recognizes and handles three main types of ME region layouts, each with distinct data structures and organization.

### FPT-based Format

The traditional ME region format uses a Firmware Partition Table (FPT) structure. It begins with an optional 16-byte ROM bypass vector, followed by the FPT header and partition entries.

```mermaid
classDiagram
    class FPT_HEADER {
        +UINT32 Signature "$FPT"
        +UINT32 NumEntries
        +UINT8 HeaderVersion
        +UINT8 EntryVersion
        +UINT8 HeaderLength
        +UINT8 HeaderChecksum
        +UINT16 FlashCycleLife
        +UINT16 FlashCycleLimit
        +UINT32 UmaSize
        +UINT32 Flags
        +UINT16 FitcMajor
        +UINT16 FitcMinor
        +UINT16 FitcHotfix
        +UINT16 FitcBuild
    }
    
    class FPT_HEADER_ENTRY {
        +CHAR8 Name[4]
        +CHAR8 Owner[4]
        +UINT32 Offset
        +UINT32 Size
        +UINT32 Reserved[3]
        +UINT8 Type
        +UINT8 CopyToDramCache
        +UINT8 Reserved1
        +UINT8 BuiltWithLength1
        +UINT8 BuiltWithLength2
        +UINT8 Reserved2
        +UINT8 EntryValid
    }
    
    FPT_HEADER "1" -- "n" FPT_HEADER_ENTRY : contains
```

Sources: [common/me.h:33-87](), [common/meparser.cpp:103-332]()

### IFWI 1.6 Format

The IFWI 1.6 format (Integrated Firmware Image) represents a newer ME structure used in more recent Intel chipsets. It contains a 16-byte ROM bypass vector, followed by separate data and boot partitions.

```mermaid
classDiagram
    class IFWI_16_LAYOUT_HEADER {
        +UINT8 RomBypassVector[16]
        +IFWI_HEADER_ENTRY DataPartition
        +IFWI_HEADER_ENTRY BootPartition[5]
        +UINT64 Checksum
    }
    
    class IFWI_HEADER_ENTRY {
        +UINT32 Offset
        +UINT32 Size
    }
    
    IFWI_16_LAYOUT_HEADER "1" -- "6" IFWI_HEADER_ENTRY : contains
```

Sources: [common/me.h:90-101](), [common/meparser.cpp:334-501]()

### IFWI 1.7 Format

The IFWI 1.7 format is the latest ME structure, extending the 1.6 format with additional fields and a dedicated temporary page.

```mermaid
classDiagram
    class IFWI_17_LAYOUT_HEADER {
        +UINT8 RomBypassVector[16]
        +UINT16 HeaderSize
        +UINT8 Flags
        +UINT8 Reserved
        +UINT32 Checksum
        +IFWI_HEADER_ENTRY DataPartition
        +IFWI_HEADER_ENTRY BootPartition[5]
        +IFWI_HEADER_ENTRY TempPage
    }
    
    class IFWI_HEADER_ENTRY {
        +UINT32 Offset
        +UINT32 Size
    }
    
    IFWI_17_LAYOUT_HEADER "1" -- "7" IFWI_HEADER_ENTRY : contains
```

Sources: [common/me.h:104-113](), [common/meparser.cpp:503-781]()

## Parser Workflow

The ME Parser follows a specific sequence to analyze ME regions in firmware images.

```mermaid
flowchart TD
    Start["Start ME Parsing"] --> CheckSize["Check Region Size"]
    CheckSize --> DetectFormat["Detect ME Format"]
    
    DetectFormat -->|"FPT Signature Found"| ParseFPT["Parse FPT Region"]
    DetectFormat -->|"IFWI 1.6 Header Found"| ParseIFWI16["Parse IFWI 1.6 Region"]
    DetectFormat -->|"IFWI 1.7 Header Found"| ParseIFWI17["Parse IFWI 1.7 Region"]
    DetectFormat -->|"Unknown Format"| Error["Report Error"]
    
    ParseFPT --> ProcessPartitions["Process FPT Partitions"]
    ParseIFWI16 --> ProcessIFWI16["Process IFWI 1.6 Partitions"]
    ParseIFWI17 --> ProcessIFWI17["Process IFWI 1.7 Partitions"]
    
    ProcessPartitions --> CheckCPD["Check for CPD Signature"]
    ProcessIFWI16 --> CheckCPD
    ProcessIFWI17 --> CheckCPD
    
    CheckCPD -->|"CPD Found"| ParseCPD["Parse CPD Structure"]
    CheckCPD -->|"No CPD"| BuildTree["Build Tree Model"]
    
    ParseCPD --> BuildTree
    BuildTree --> End["End ME Parsing"]
```

Sources: [common/meparser.cpp:39-101]()

## Format Detection

The ME Parser uses a series of checks to determine the format of an ME region:

1. First, it checks for the FPT signature (`$FPT`, 0x54504624) at the beginning of the region or after a 16-byte ROM bypass vector.
2. If not found, it checks for IFWI 1.6 structure by examining the header size and structure.
3. If that fails, it checks for IFWI 1.7 structure.
4. If none of these formats are detected, the region is considered invalid or unsupported.

The detection logic prioritizes simpler, more common formats before attempting to parse more complex structures.

```mermaid
sequenceDiagram
    participant MeParser as "ME Parser"
    participant Region as "ME Region Data"
    participant TreeModel as "Tree Model"
    
    MeParser->>Region: Check for FPT signature
    alt FPT signature found
        MeParser->>MeParser: Call parseFptRegion()
        MeParser->>Region: Parse FPT header and entries
        MeParser->>TreeModel: Add FPT structure to model
    else IFWI 1.6 signature found
        MeParser->>MeParser: Call parseIfwi16Region()
        MeParser->>Region: Parse IFWI 1.6 header and partitions
        MeParser->>TreeModel: Add IFWI 1.6 structure to model
    else IFWI 1.7 signature found
        MeParser->>MeParser: Call parseIfwi17Region()
        MeParser->>Region: Parse IFWI 1.7 header and partitions
        MeParser->>TreeModel: Add IFWI 1.7 structure to model
    else No recognized format
        MeParser->>TreeModel: Report error, unknown ME format
    end
```

Sources: [common/meparser.cpp:56-100]()

## FPT Region Parsing

When parsing an FPT region, the parser performs the following steps:

1. Validates the FPT header signature and size
2. Determines if a ROM bypass vector is present
3. Extracts header information (version, entries, etc.)
4. Processes each partition entry, extracting name, offset, size, and type
5. Builds a consistent partition map, handling overlaps and gaps
6. Creates tree model entries for each partition
7. For code partitions (with CPD signature), triggers deeper parsing

The parser also handles special cases like FPT header version 2.1, which has a different structure than standard FPT headers.

Sources: [common/meparser.cpp:103-332]()

## IFWI Parsing

For IFWI 1.6 and 1.7 formats, the parsing process is similar:

1. Validate the IFWI header size and structure
2. Process the data partition, which typically contains an FPT structure
3. Process boot partitions, which can contain BPDT (Boot Partition Descriptor Table) structures
4. Handle padding areas between partitions
5. Build the tree model with the extracted information

The main difference between IFWI 1.6 and 1.7 parsing is the structure of the header and the presence of additional fields in 1.7.

Sources: [common/meparser.cpp:334-501](), [common/meparser.cpp:503-781]()

## Integration with UEFITool

The ME Parser is invoked by the main parsing engine when an ME region is detected in a firmware image. It integrates with other components as follows:

```mermaid
flowchart TD
    subgraph "UEFITool Components"
        FfsParser["FfsParser"] --> |"Detects ME Region"| MeParser["ME Parser"]
        MeParser --> |"Updates"| TreeModel["Tree Model"]
        MeParser --> |"Triggers for CPD parsing"| FfsParser
        TreeModel --> |"Displays in"| UI["UEFITool GUI"]
    end
```

The parser uses a common tree model structure to represent the ME region hierarchy. Each node in the tree corresponds to a specific element in the ME region (header, partition, etc.) and contains information like type, name, offset, size, and other relevant attributes.

When the ME Parser encounters a code partition with a CPD signature, it triggers the FFS Parser to continue parsing that partition, allowing for deeper analysis of ME modules.

Sources: [common/meparser.cpp:13-39]()

## Data Structures and Constants

The ME Parser relies on several key data structures and constants:

| Structure/Constant | Description | Location |
|-------------------|-------------|----------|
| `FPT_HEADER` | Defines the structure of FPT headers | [common/me.h:38-53]() |
| `FPT_HEADER_21` | Special version 2.1 of FPT header | [common/me.h:57-72]() |
| `FPT_HEADER_ENTRY` | Defines partition entries in FPT | [common/me.h:74-87]() |
| `IFWI_HEADER_ENTRY` | Base structure for IFWI partition entries | [common/me.h:90-93]() |
| `IFWI_16_LAYOUT_HEADER` | Structure for IFWI 1.6 headers | [common/me.h:96-101]() |
| `IFWI_17_LAYOUT_HEADER` | Structure for IFWI 1.7 headers | [common/me.h:104-113]() |
| `FPT_HEADER_SIGNATURE` | Signature for FPT headers ('$FPT') | [common/me.h:36]() |
| `ME_ROM_BYPASS_VECTOR_SIZE` | Size of ROM bypass vector (16 bytes) | [common/me.h:34]() |

These structures and constants are defined in `me.h` and used throughout the parsing process to interpret binary data from ME regions.

Sources: [common/me.h:1-121]()

## Helper Structures

The ME Parser uses several internal helper structures to organize and process partition information:

```mermaid
classDiagram
    class FPT_PARTITION_INFO {
        +FPT_HEADER_ENTRY ptEntry
        +UINT8 type
        +UModelIndex index
    }
    
    class IFWI_PARTITION_INFO {
        +IFWI_HEADER_ENTRY ptEntry
        +UINT8 type
        +UINT8 subtype
    }
    
    FPT_PARTITION_INFO -- FPT_HEADER_ENTRY : contains
    IFWI_PARTITION_INFO -- IFWI_HEADER_ENTRY : contains
```

These structures are used internally by the parser to track partitions as they're processed, handle sorting, and detect overlaps or gaps between partitions.

Sources: [common/meparser.cpp:25-37]()

## Parsing Process Example

To illustrate the complete parsing process, here's a typical sequence for analyzing an ME region:

1. The FFS Parser detects an ME region in the firmware image
2. The ME Parser is invoked with the ME region data
3. The parser checks the signature to determine the format
4. Based on the format, it processes the header and partitions
5. For each partition:
   - Extracts metadata (name, offset, size, type)
   - Adds to the tree model
   - For code partitions, triggers CPD parsing
6. The parser resolves gaps, creating padding entries as needed
7. The complete ME region structure is represented in the tree model

This process ensures that all components of the ME region are properly identified, organized, and displayed in the UEFITool interface.

Sources: [common/meparser.cpp:39-101]()

## Conclusion

The Management Engine (ME) Parser is a critical component of UEFITool that enables users to analyze and understand Intel ME firmware regions. It supports multiple ME formats and provides detailed information about the structure and contents of ME regions, facilitating firmware analysis and modification.

The parser's modular design and integration with the overall UEFITool architecture allow for extensibility and the ability to handle new ME formats as they emerge in future Intel platforms.

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/uefiextract.manifest](UEFIExtract/uefiextract.manifest)
- [common/basetypes.h](common/basetypes.h)
- [common/bstrlib/bstrlib.h](common/bstrlib/bstrlib.h)
- [common/bstrlib/bstrwrap.h](common/bstrlib/bstrwrap.h)
- [common/ffsops.cpp](common/ffsops.cpp)
- [common/ffsreport.cpp](common/ffsreport.cpp)
- [common/ffsreport.h](common/ffsreport.h)
- [common/filesystem.cpp](common/filesystem.cpp)
- [common/filesystem.h](common/filesystem.h)
- [common/guiddatabase.cpp](common/guiddatabase.cpp)
- [common/guiddatabase.h](common/guiddatabase.h)
- [common/parsingdata.h](common/parsingdata.h)
- [common/ustring.cpp](common/ustring.cpp)
- [common/ustring.h](common/ustring.h)
- [common/utility.cpp](common/utility.cpp)
- [common/utility.h](common/utility.h)
- [fuzzing/ffsparser_fuzzer.cpp](fuzzing/ffsparser_fuzzer.cpp)

</details>



This page documents the utility functions and support systems that provide foundational capabilities used throughout the UEFITool codebase. These components form the infrastructure layer that enables the core parsing, analysis, and modification features of the UEFITool project.

## Overview

The UEFITool project employs various utility and support systems to handle common tasks such as string manipulation, file I/O, compression, checksums, GUID management, and error handling. These utilities abstract platform-specific details and provide consistent interfaces across the entire codebase.

```mermaid
flowchart TD
    subgraph "Core Utilities"
        Utility["Utility Functions"]
        UString["String Handling"]
        UByteArray["Byte Array Utilities"]
        FileSystem["Filesystem Operations"]
    end

    subgraph "Specialized Support Systems"
        GuidDB["GUID Database"]
        Compression["Compression Utilities"]
        ErrorHandling["Error Handling"]
        Checksums["Checksum Calculation"]
        ReportGen["Report Generation"]
    end

    subgraph "Consumers"
        FfsParser["FFS Parser"]
        UEFITool["GUI Application"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end

    Utility --> UString
    Utility --> UByteArray
    Utility --> Compression
    Utility --> Checksums
    Utility --> ErrorHandling
    
    GuidDB --> FfsParser
    FileSystem --> UEFIExtract
    FileSystem --> UEFITool
    Utility --> FfsParser
    Utility --> UEFITool
    Utility --> UEFIExtract
    Utility --> UEFIFind
    ReportGen --> UEFITool
    ReportGen --> UEFIExtract
```

Sources: [common/utility.h:1-80](), [common/filesystem.h:1-27](), [common/guiddatabase.h:1-40]()

## String Handling System

UEFITool implements a flexible string handling system with cross-platform compatibility. The system provides a unified `UString` type that adapts to the available environment, using either Qt's QString (when building with Qt) or a custom BString implementation (for CLI tools).

```mermaid
flowchart TD
    subgraph "UString System"
        UString["UString Type"]
        
        subgraph "Platform Implementations"
            QtString["Qt QString\n(GUI builds)"]
            BstrLib["BString Library\n(CLI builds)"]
        end
        
        subgraph "String Utilities"
            usprintf["usprintf()\nFormat strings"]
            urepeated["urepeated()\nRepeat character"]
            uFromUcs2["uFromUcs2()\nConvert UCS2"]
            visibleAscii["visibleAsciiOrHex()\nFormat for display"]
            fixFileName["fixFileName()\nSanitize filenames"]
        end
    end
    
    UString --> QtString
    UString --> BstrLib
    
    UString --> usprintf
    UString --> urepeated
    UString --> uFromUcs2
    UString --> visibleAscii
    UString --> fixFileName
```

The string system provides several key functions:

- `usprintf()`: Formatted string creation with printf-style syntax
- `urepeated()`: Creates a string by repeating a character
- `uFromUcs2()`: Converts UCS2 strings to platform strings
- `visibleAsciiOrHex()`: Converts byte data to readable text or hex representation
- `fixFileName()`: Sanitizes strings for use as filenames

Sources: [common/ustring.h:1-39](), [common/ustring.cpp:1-123](), [common/utility.cpp:26-63](), [common/utility.cpp:117-145]()

## Compression Utilities

UEFITool supports multiple compression and decompression algorithms for handling UEFI firmware components. These utilities handle various compression formats encountered in UEFI firmware.

```mermaid
flowchart TD
    subgraph "Compression System"
        decompress["decompress()\nGeneral function"]
        
        subgraph "Compression Types"
            EFI_NOT_COMPRESSED["Not Compressed"]
            EFI_STANDARD_COMPRESSION["Standard EFI\nCompression"]
            EFI_CUSTOMIZED_COMPRESSION["LZMA\nCompression"]
            EFI_CUSTOMIZED_COMPRESSION_LZMAF86["LZMA F86\nCompression"]
        end
        
        subgraph "Algorithm Detection"
            EFI11["EFI 1.1 Algorithm"]
            Tiano["Tiano Algorithm"]
            LZMA["LZMA Algorithm"]
            LZMA_INTEL["LZMA Intel Legacy"]
            LZMAF86["LZMA F86"]
        end
        
        subgraph "Additional Utilities"
            gzipDecompress["gzipDecompress()"]
            zlibDecompress["zlibDecompress()"]
        end
    end
    
    decompress --> EFI_NOT_COMPRESSED
    decompress --> EFI_STANDARD_COMPRESSION
    decompress --> EFI_CUSTOMIZED_COMPRESSION
    decompress --> EFI_CUSTOMIZED_COMPRESSION_LZMAF86
    
    EFI_STANDARD_COMPRESSION --> EFI11
    EFI_STANDARD_COMPRESSION --> Tiano
    EFI_CUSTOMIZED_COMPRESSION --> LZMA
    EFI_CUSTOMIZED_COMPRESSION --> LZMA_INTEL
    EFI_CUSTOMIZED_COMPRESSION_LZMAF86 --> LZMAF86
```

The compression system provides these main functions:

- `decompress()`: Core function handling multiple compression algorithms
- `gzipDecompress()`: Specialized function for GZIP decompression
- `zlibDecompress()`: Specialized function for ZLIB decompression

The system detects and handles these compression types:
- Standard EFI compression (EFI 1.1 and Tiano algorithms)
- LZMA compression (standard and Intel legacy variant)
- LZMA F86 compression
- GZIP compression
- ZLIB compression

Sources: [common/utility.cpp:198-574](), [common/utility.h:42-48]()

## Checksum and Pattern Matching

UEFITool includes utilities for calculating checksums and finding patterns in binary data, which are essential for firmware analysis and validation.

### Checksum Utilities

The codebase provides several checksum calculation functions:

- `calculateSum8()`: Calculates 8-bit sum
- `calculateChecksum8()`: Calculates 8-bit checksum
- `calculateChecksum16()`: Calculates 16-bit checksum
- `calculateChecksum32()`: Calculates 32-bit checksum
- `getPaddingType()`: Determines the type of padding used

### Pattern Matching

Pattern matching utilities allow searching for byte patterns within binary data:

- `makePattern()`: Converts a hex string pattern (with wildcards) to binary form
- `findPattern()`: Searches for a binary pattern in data, with mask support

These utilities are critical for tools like UEFIFind that need to locate specific patterns in firmware images.

Sources: [common/utility.cpp:373-508](), [common/utility.h:50-70]()

## GUID Database System

The GUID Database system manages and looks up GUIDs (Globally Unique Identifiers) used throughout UEFI firmware to identify components.

```mermaid
flowchart TD
    subgraph "GUID Database System"
        GuidDatabase["GuidDatabase\n(std::map<EFI_GUID, UString>)"]
        
        subgraph "Core Functions"
            initGuidDatabase["initGuidDatabase()\nLoad database"]
            guidDatabaseLookup["guidDatabaseLookup()\nQuery database"]
            guidDatabaseFromTree["guidDatabaseFromTreeRecursive()\nExtract GUIDs from model"]
            guidDatabaseExport["guidDatabaseExportToFile()\nSave database"]
        end
        
        subgraph "File Format"
            GUIDCSVFile["CSV File\n'GUID,Name' format"]
        end
    end
    
    GUIDCSVFile --> initGuidDatabase
    initGuidDatabase --> GuidDatabase
    GuidDatabase --> guidDatabaseLookup
    guidDatabaseFromTree --> GuidDatabase
    GuidDatabase --> guidDatabaseExport
    guidDatabaseExport --> GUIDCSVFile
```

The GUID database system provides:

- Loading GUIDs from a CSV file into memory with `initGuidDatabase()`
- Looking up human-readable names for GUIDs with `guidDatabaseLookup()`
- Extracting GUIDs from parsed firmware with `guidDatabaseFromTreeRecursive()`
- Exporting discovered GUIDs to a file with `guidDatabaseExportToFile()`

The database is stored as a `std::map<EFI_GUID, UString>` with a custom comparator to properly handle GUID comparisons.

Sources: [common/guiddatabase.h:1-40](), [common/guiddatabase.cpp:1-143]()

## Error Handling System

UEFITool employs a consistent error handling system with standardized error codes and human-readable error messages.

```mermaid
flowchart LR
    subgraph "Error Handling System"
        USTATUS["USTATUS\n(Error codes)"]
        errorCodeToUString["errorCodeToUString()\nError descriptions"]
    end
    
    subgraph "Error Categories"
        General["General Errors\n(0-10)"]
        Parser["Parser Errors\n(11-30)"]
        Compression["Compression Errors\n(22-27)"]
        Filesystem["Filesystem Errors\n(34-36)"]
        Format["Format Errors\n(37-57)"]
    end
    
    USTATUS --> General
    USTATUS --> Parser
    USTATUS --> Compression
    USTATUS --> Filesystem
    USTATUS --> Format
    
    USTATUS --> errorCodeToUString
```

The system defines error codes as `USTATUS` values in `basetypes.h`, covering various categories of errors:

- General errors (invalid parameters, out of memory, etc.)
- Parsing errors (invalid volumes, files, sections)
- Compression/decompression errors
- Filesystem errors (directory operations)
- Format-specific errors (invalid headers, truncated images)

The `errorCodeToUString()` function converts numeric error codes to human-readable messages.

Sources: [common/basetypes.h:22-87](), [common/utility.cpp:147-196](), [common/utility.h:38-39]()

## Filesystem Operations

UEFITool includes a cross-platform filesystem abstraction layer to handle file and directory operations consistently across different operating systems.

```mermaid
flowchart TD
    subgraph "Filesystem Abstraction"
        filesystem["Filesystem Functions"]
        
        subgraph "Platform Implementations"
            Windows["Windows Implementation"]
            Unix["Unix Implementation"]
        end
        
        subgraph "Core Operations"
            isExistOnFs["isExistOnFs()\nCheck existence"]
            makeDirectory["makeDirectory()\nCreate directory"]
            changeDirectory["changeDirectory()\nChange directory"]
            removeDirectory["removeDirectory()\nRemove directory"]
            readFileIntoBuffer["readFileIntoBuffer()\nRead file"]
            getAbsPath["getAbsPath()\nGet absolute path"]
        end
    end
    
    filesystem --> Windows
    filesystem --> Unix
    
    filesystem --> isExistOnFs
    filesystem --> makeDirectory
    filesystem --> changeDirectory
    filesystem --> removeDirectory
    filesystem --> readFileIntoBuffer
    filesystem --> getAbsPath
```

The filesystem abstraction layer provides cross-platform functions for:

- Checking if a file or directory exists
- Creating, changing, and removing directories
- Reading file contents into memory
- Resolving absolute file paths

The implementation conditionally compiles different code for Windows and Unix-like systems, providing consistent behavior across platforms.

Sources: [common/filesystem.h:1-27](), [common/filesystem.cpp:1-113]()

## Report Generation

The Report Generation system creates human-readable reports about firmware structures by traversing the tree model.

```mermaid
flowchart TD
    subgraph "Report Generation System"
        FfsReport["FfsReport Class"]
        generate["generate()\nCreate report"]
        generateRecursive["generateRecursive()\nProcess tree nodes"]
        
        subgraph "Report Format"
            TableHeader["Column Headers"]
            ItemInfo["Item Type/Subtype"]
            ItemOffset["Base Address"]
            ItemSize["Size"]
            ItemCRC["CRC32"]
            ItemName["Name and Text"]
        end
    end
    
    FfsReport --> generate
    generate --> generateRecursive
    generateRecursive --> TableHeader
    generateRecursive --> ItemInfo
    generateRecursive --> ItemOffset
    generateRecursive --> ItemSize
    generateRecursive --> ItemCRC
    generateRecursive --> ItemName
```

The report generation system:

- Creates tabular reports with columns for type, subtype, base address, size, CRC32, and name
- Recursively traverses the firmware tree model to include all components
- Formats data for readability, with hierarchical indentation to show structure

Reports can be generated from any node in the tree model, providing flexibility for partial reports.

Sources: [common/ffsreport.h:1-41](), [common/ffsreport.cpp:1-76]()

## Metadata and Header Utilities

UEFITool includes utilities for working with UEFI metadata and headers:

- `fourCC()`: Converts a 32-bit value to a readable 4-character code
- `uniqueItemName()`: Generates unique names for firmware components based on their type and content
- `readUnaligned()`: Safely reads possibly misaligned data structures

These utilities are essential for correctly parsing and displaying UEFI firmware structures, which often contain header information that needs to be interpreted correctly.

Sources: [common/utility.cpp:65-115](), [common/utility.cpp:576-583](), [common/utility.h:27-35](), [common/utility.h:72-78]()

## Integration with Core Components

The utility and support systems are used throughout the codebase, providing essential services to the main parsing and analysis components.

```mermaid
flowchart TD
    subgraph "Utility Systems"
        Utilities["Utility Functions"]
        StringHandling["String Handling"]
        Compression["Compression"]
        FileSystem["Filesystem Operations"]
        GuidDB["GUID Database"]
        ErrorHandling["Error Handling"]
        ReportGen["Report Generation"]
    end
    
    subgraph "Core Components"
        FfsParser["FFS Parser"]
        TreeModel["Tree Model"]
        UEFIToolGUI["UEFITool GUI"]
        UEFIExtract["UEFIExtract CLI"]
        UEFIFind["UEFIFind CLI"]
    end
    
    Utilities --> FfsParser
    Utilities --> TreeModel
    Utilities --> UEFIToolGUI
    Utilities --> UEFIExtract
    Utilities --> UEFIFind
    
    StringHandling --> FfsParser
    StringHandling --> ReportGen
    StringHandling --> UEFIToolGUI
    
    Compression --> FfsParser
    
    FileSystem --> UEFIExtract
    FileSystem --> UEFIFind
    FileSystem --> UEFIToolGUI
    
    GuidDB --> FfsParser
    GuidDB --> TreeModel
    
    ErrorHandling --> FfsParser
    ErrorHandling --> UEFIToolGUI
    ErrorHandling --> UEFIExtract
    ErrorHandling --> UEFIFind
    
    ReportGen --> UEFIToolGUI
    ReportGen --> UEFIExtract
```

The utility and support systems provide a foundation that allows the core components to focus on their specific tasks rather than implementing these common functions repeatedly.

Sources: [common/utility.h:1-80](), [common/ffsparser.h]() (referenced in imports), [common/treemodel.h]() (referenced in imports)

---

# Page: GUID Database

# GUID Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ffs.cpp](common/ffs.cpp)
- [common/ffs.h](common/ffs.h)
- [common/ffsbuilder.cpp](common/ffsbuilder.cpp)
- [common/ffsbuilder.h](common/ffsbuilder.h)
- [common/guiddatabase.cpp](common/guiddatabase.cpp)
- [common/guiddatabase.h](common/guiddatabase.h)
- [fuzzing/ffsparser_fuzzer.cpp](fuzzing/ffsparser_fuzzer.cpp)

</details>



The GUID Database is a critical supporting system in UEFITool that maps GUID (Globally Unique Identifier) values to human-readable names. This system enables UEFITool to display meaningful information about firmware components rather than just showing raw GUID values, which would be difficult for users to interpret.

## Purpose and Functionality

The GUID Database serves as a translation layer that converts 16-byte GUID values (represented as 36-character strings in the format `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`) into descriptive labels that identify firmware components, protocols, or services. Without this translation capability, users would need to manually cross-reference GUIDs against specifications or other documentation.

```mermaid
graph LR
    subgraph "GUID Database System"
        GDB["GuidDatabase Map"] --> |"Converts"| Translation["GUID → Human-readable name"]
        GDBI["initGuidDatabase()"] --> |"Populates"| GDB
        GDL["guidDatabaseLookup()"] --> |"Queries"| GDB
    end
    
    subgraph "Data Sources"
        ExtFile["External GUID Database File"] --> |"Loaded by"| GDBI
        TreeExt["Tree Model Export"] --> |"guidDatabaseFromTreeRecursive()"] --> GDB
    end
    
    subgraph "Consumers"
        FfsParser --> |"Uses"| GDL
        UI["UI Components"] --> |"Display Name from"| GDL
    end
```

Sources: [common/guiddatabase.h:25-38](), [common/guiddatabase.cpp:16-26]()

## Database Structure

The GUID Database is implemented as a C++ `std::map` that associates EFI_GUID structures with their corresponding human-readable names (UString). A custom comparison operator ensures proper sorting of GUID keys.

```mermaid
classDiagram
    class GuidDatabase {
        std::map<EFI_GUID, UString, OperatorLessForGuids>
    }
    
    class OperatorLessForGuids {
        bool operator()(const EFI_GUID& lhs, const EFI_GUID& rhs)
    }
    
    class EFI_GUID {
        UINT32 Data1
        UINT16 Data2
        UINT16 Data3
        UINT8 Data4[8]
    }
    
    GuidDatabase --> OperatorLessForGuids : uses for comparison
    GuidDatabase --> EFI_GUID : stores as key
```

Sources: [common/guiddatabase.h:25-33](), [common/ffs.h:33-40]()

### File Format

The GUID Database can be loaded from and saved to external text files. This allows the database to be updated independently of the software and shared between different installations. The file format is simple:

- Lines starting with `#` are treated as comments
- Each GUID entry consists of a GUID string and a name, separated by a comma
- Empty lines are ignored

Example format:
```
# Example GUID Database
7A9354D9-0468-444A-81CE-0BF617D890DF,EFI_FIRMWARE_FILE_SYSTEM_GUID
8C8CE578-8A3D-4F1C-9935-896185C32DD3,EFI_FIRMWARE_FILE_SYSTEM2_GUID
```

Sources: [common/guiddatabase.cpp:58-68]()

## Core Operations

### Database Initialization

The GUID Database is initialized by reading from an external file through the `initGuidDatabase()` function. This function:

1. Clears any existing database entries
2. Reads the specified file line by line
3. Parses valid GUID-name pairs
4. Populates the global database instance

```mermaid
flowchart TD
    Start["initGuidDatabase()"] --> ClearDB["Clear existing database"]
    ClearDB --> OpenFile["Open database file"]
    OpenFile --> ReadLine["Read next line"]
    ReadLine --> CheckLine{"Is line valid?"}
    CheckLine -- "Comment or empty" --> ReadLine
    CheckLine -- "Valid entry" --> ParseLine["Parse GUID and name"]
    ParseLine --> ConvertGUID["Convert string to EFI_GUID"]
    ConvertGUID --> StoreEntry["Store in database"]
    StoreEntry --> CheckEOF{"End of file?"}
    CheckEOF -- "No" --> ReadLine
    CheckEOF -- "Yes" --> End["Return"]
```

Sources: [common/guiddatabase.cpp:53-89]()

### GUID Lookup

The `guidDatabaseLookup()` function retrieves the human-readable name for a given GUID. This function is called extensively throughout UEFITool whenever a GUID needs to be displayed to the user.

Sources: [common/guiddatabase.cpp:91-94](), [common/ffs.cpp:231-251]()

### Database Export

The database can be exported to a text file using the `guidDatabaseExportToFile()` function. This allows users to share their GUID databases or merge multiple databases together.

Sources: [common/guiddatabase.cpp:130-142]()

### Extracting GUIDs from Firmware

UEFITool can automatically extract GUIDs and their associated names from parsed firmware using the `guidDatabaseFromTreeRecursive()` function. This is especially useful for building a database of GUIDs specific to a particular firmware implementation.

```mermaid
flowchart TB
    subgraph "GUID Extraction Process"
        Start["guidDatabaseFromTreeRecursive()"] --> CheckValid{"Is index valid?"}
        CheckValid -- "No" --> ReturnEmpty["Return empty database"]
        CheckValid -- "Yes" --> ProcessChildren["Process children recursively"]
        ProcessChildren --> MergeDatabases["Merge child databases"]
        MergeDatabases --> CheckFile{"Is current node a File?"}
        CheckFile -- "No" --> ReturnMerged["Return merged database"]
        CheckFile -- "Yes" --> CheckName{"Has name?"}
        CheckName -- "No" --> ReturnMerged
        CheckName -- "Yes" --> ExtractGUID["Extract GUID from header"]
        ExtractGUID --> AddToDatabase["Add GUID-name pair to database"]
        AddToDatabase --> ReturnResult["Return completed database"]
    end
```

Sources: [common/guiddatabase.cpp:111-128]()

## Integration with UEFITool Components

The GUID Database is integrated with several UEFITool components, most notably the FFS Parser, which uses it to identify firmware components by their GUIDs.

### GUID to String Conversion

The `guidToUString()` function in `ffs.cpp` is the primary interface between the parser and the GUID Database. This function:

1. Attempts to look up a human-readable name from the GUID Database
2. If a name is found, returns it
3. If no name is found, formats the GUID as a string in the standard format

```mermaid
sequenceDiagram
    participant FP as FfsParser
    participant GT as guidToUString()
    participant GD as guidDatabaseLookup()
    participant DB as GuidDatabase
    
    FP->>GT: Convert GUID to string
    GT->>GD: Look up GUID
    GD->>DB: Query database
    DB-->>GD: Return name if found
    GD-->>GT: Return name or empty
    Note over GT: If no name found, format GUID
    GT-->>FP: Return readable name or formatted GUID
```

Sources: [common/ffs.cpp:231-251](), [common/ffs.h:25]()

### Default GUID Definitions

UEFITool includes a large number of predefined GUIDs for common UEFI components in `ffs.cpp`. These GUIDs are used as constants throughout the code, but they are also implicitly part of the GUID Database system, as they represent known values with established meanings.

Some important examples include:

| GUID | Description |
|------|-------------|
| EFI_FIRMWARE_FILE_SYSTEM_GUID | Standard file system GUID |
| EFI_FIRMWARE_FILE_SYSTEM2_GUID | Standard file system 2 GUID |
| EFI_FIRMWARE_FILE_SYSTEM3_GUID | Standard file system 3 GUID |
| EFI_GUIDED_SECTION_LZMA | LZMA compressed section GUID |
| EFI_PEI_APRIORI_FILE_GUID | PEI apriori file GUID |
| EFI_DXE_APRIORI_FILE_GUID | DXE apriori file GUID |

Sources: [common/ffs.cpp:23-158](), [common/ffs.h:47-150]()

## Build System Integration

The GUID Database support can be conditionally compiled using the `U_ENABLE_GUID_DATABASE_SUPPORT` preprocessor definition. When disabled, the GUID Database functions provide stub implementations that effectively disable the functionality.

```mermaid
flowchart TD
    subgraph "Compilation Options"
        Configuration["CMake Configuration"] -->|"Sets"| CompileFlag["U_ENABLE_GUID_DATABASE_SUPPORT"]
    end
    
    CompileFlag -->|"Defined"| FullImpl["Full GUID Database Implementation"]
    CompileFlag -->|"Not defined"| StubImpl["Stub Implementation"]
    
    FullImpl -->|"Provides"| Features["File Loading, Lookup, Export"]
    StubImpl -->|"Provides"| EmptyFunctions["Empty Functions with No Functionality"]
```

Sources: [common/guiddatabase.cpp:20-109]()

## Usage in UEFITool Applications

The GUID Database system is used by all three main applications in the UEFITool suite:

1. **UEFITool GUI**: Uses the GUID Database to display meaningful names for firmware components in the tree view.
2. **UEFIExtract**: Uses the GUID Database to provide meaningful labels in extraction output.
3. **UEFIFind**: Uses the GUID Database to help users search for specific components by name rather than by raw GUID.

The integration between these tools and the GUID Database enhances user productivity by translating low-level identifiers into human-readable information.

Sources: [fuzzing/ffsparser_fuzzer.cpp:13-32](), [common/ffsbuilder.cpp:13-21]()

## Practical Usage

In practical terms, the GUID Database enables UEFITool to:

1. Display meaningful names for firmware volumes, files, and sections
2. Identify the purpose of various firmware components
3. Allow users to search for components by their logical function rather than by GUID
4. Export information about firmware components for documentation or analysis

This translation layer is essential for making UEFI firmware analysis accessible to users who are not intimately familiar with the specific GUIDs used in a particular firmware implementation.

---

# Page: Compression Utilities

# Compression Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/LZMA/SDK/C/7zTypes.h](common/LZMA/SDK/C/7zTypes.h)
- [common/LZMA/SDK/C/Bra.c](common/LZMA/SDK/C/Bra.c)
- [common/LZMA/SDK/C/Compiler.h](common/LZMA/SDK/C/Compiler.h)
- [common/LZMA/SDK/C/CpuArch.c](common/LZMA/SDK/C/CpuArch.c)
- [common/basetypes.h](common/basetypes.h)
- [common/bstrlib/bstrlib.c](common/bstrlib/bstrlib.c)
- [common/ffsops.cpp](common/ffsops.cpp)
- [common/parsingdata.h](common/parsingdata.h)
- [common/utility.cpp](common/utility.cpp)
- [common/utility.h](common/utility.h)
- [common/zlib/deflate.c](common/zlib/deflate.c)
- [common/zlib/infback.c](common/zlib/infback.c)
- [common/zlib/inflate.c](common/zlib/inflate.c)
- [common/zlib/trees.c](common/zlib/trees.c)

</details>



The UEFITool Compression Utilities provide functionality for handling various compression and decompression operations commonly found in UEFI firmware images. These utilities support multiple compression algorithms used in UEFI firmware, including EFI standard compression, LZMA, GZIP, and ZLIB. The compression utilities are core components that enable UEFITool to properly extract, analyze, and rebuild firmware sections.

## Overview of Compression in UEFI Firmware

UEFI firmware commonly uses compression to reduce the size of firmware images. Compressed sections in UEFI firmware follow standard formats that indicate the compression algorithm used and other metadata. UEFITool's compression utilities provide the capability to detect, decompress, and process these compressed sections.

```mermaid
flowchart TD
    CompressedSection["Compressed Section"] --> DetectCompression["Compression Detection"]
    DetectCompression --> CompType{{"Compression Type"}}
    
    CompType -->|"EFI_NOT_COMPRESSED"| NoneAlgo["No Compression"]
    CompType -->|"EFI_STANDARD_COMPRESSION"| StandardAlgo["EFI Standard\n(EFI 1.1 or Tiano)"]
    CompType -->|"EFI_CUSTOMIZED_COMPRESSION"| LZMAAlgo["LZMA or\nLZMA Intel Legacy"]
    CompType -->|"EFI_CUSTOMIZED_COMPRESSION_LZMAF86"| LZMAF86Algo["LZMA with\nX86 Filtering"]
    CompType -->|"GZIP/ZLIB"| GZIPAlgo["GZIP/ZLIB\nDecompression"]
    
    NoneAlgo --> DecompressedData["Decompressed Data"]
    StandardAlgo --> DecompressedData
    LZMAAlgo --> DecompressedData
    LZMAF86Algo --> DecompressedData
    GZIPAlgo --> DecompressedData
    
    DecompressedData --> TreeModel["Tree Model\n(Parsed Data)"]
```

Sources: [common/utility.cpp:199-371](). [common/basetypes.h:130-140]().

## Supported Compression Algorithms

UEFITool supports multiple compression algorithms used in UEFI firmware. These algorithms are identified by constants defined in the codebase:

| Algorithm Constant | Value | Description |
|--------------------|-------|-------------|
| COMPRESSION_ALGORITHM_NONE | 1 | No compression, data is stored as-is |
| COMPRESSION_ALGORITHM_EFI11 | 2 | Original EFI 1.1 compression algorithm |
| COMPRESSION_ALGORITHM_TIANO | 3 | TIANO compression algorithm (Intel's version) |
| COMPRESSION_ALGORITHM_UNDECIDED | 4 | Used when both EFI11 and TIANO succeed |
| COMPRESSION_ALGORITHM_LZMA | 5 | Standard LZMA compression |
| COMPRESSION_ALGORITHM_LZMA_INTEL_LEGACY | 6 | Intel's legacy version of LZMA |
| COMPRESSION_ALGORITHM_LZMAF86 | 7 | LZMA with x86 filtering |
| COMPRESSION_ALGORITHM_GZIP | 8 | GZIP compression |
| COMPRESSION_ALGORITHM_ZLIB | 9 | ZLIB compression |

Sources: [common/basetypes.h:130-140]().

## Core Decompression API

The core decompression API is implemented through the `decompress()` function, which serves as the primary interface for all compression types except GZIP and ZLIB (which have dedicated functions).

```mermaid
classDiagram
    class DecompressFunction {
        +USTATUS decompress(UByteArray compressedData, 
                           UINT8 compressionType,
                           UINT8& algorithm, 
                           UINT32& dictionarySize,
                           UByteArray& decompressedData,
                           UByteArray& efiDecompressedData)
    }
    
    class GZIPDecompressFunction {
        +USTATUS gzipDecompress(UByteArray input,
                               UByteArray& output)
    }
    
    class ZLIBDecompressFunction {
        +USTATUS zlibDecompress(UByteArray input,
                               UByteArray& output)
    }
    
    class CompressionData {
        +UINT8 compressionType
        +UINT8 algorithm
        +UINT32 dictionarySize
        +UByteArray compressedData
        +UByteArray decompressedData
    }
    
    DecompressFunction --> CompressionData : "Processes"
    GZIPDecompressFunction --> CompressionData : "Processes"
    ZLIBDecompressFunction --> CompressionData : "Processes"
```

Sources: [common/utility.h:42-48](). [common/utility.cpp:199-371]().

### The `decompress()` Function

The `decompress()` function is the main entry point for decompression operations:

```cpp
USTATUS decompress(const UByteArray & compressedData, const UINT8 compressionType, 
                   UINT8 & algorithm, UINT32 & dictionarySize, 
                   UByteArray & decompressedData, UByteArray & efiDecompressedData)
```

This function handles different compression types:

1. **EFI_NOT_COMPRESSED (0)**: Returns the original data without processing
2. **EFI_STANDARD_COMPRESSION (1)**: Attempts both EFI 1.1 and Tiano decompression
3. **EFI_CUSTOMIZED_COMPRESSION (2)**: Uses LZMA decompression
4. **EFI_CUSTOMIZED_COMPRESSION_LZMAF86 (3)**: Uses LZMA with x86 filtering

The function populates:
- `algorithm`: The detected compression algorithm
- `dictionarySize`: The LZMA dictionary size (if applicable)
- `decompressedData`: The decompressed data
- `efiDecompressedData`: Used when both EFI 1.1 and Tiano decompression succeed

Sources: [common/utility.cpp:199-371]().

### EFI Standard Compression Handling

When handling EFI standard compression, the function attempts both EFI 1.1 and Tiano decompression algorithms:

```mermaid
flowchart TD
    Start["Standard Compression\nDetected"] --> CheckHeader["Check EFI_TIANO_HEADER"]
    
    CheckHeader --> GetInfo["Get Decompression Info"]
    GetInfo --> AllocateMemory["Allocate Memory\nfor Decompression"]
    
    AllocateMemory --> TryTiano["Try Tiano\nDecompression"]
    AllocateMemory --> TryEfi["Try EFI 1.1\nDecompression"]
    
    TryTiano --> TianoResult{{"Tiano Result"}}
    TryEfi --> EfiResult{{"EFI Result"}}
    
    TianoResult -->|"Success"| CheckEfiResult{"EFI Result?"}
    TianoResult -->|"Fail"| CheckEfiResult2{"EFI Result?"}
    
    CheckEfiResult -->|"Success"| UndecidedAlgorithm["Set Algorithm:\nUNDECIDED\nStore both results"]
    CheckEfiResult -->|"Fail"| TianoAlgorithm["Set Algorithm:\nTIANO"]
    
    CheckEfiResult2 -->|"Success"| EfiAlgorithm["Set Algorithm:\nEFI11"]
    CheckEfiResult2 -->|"Fail"| DecompressionFailed["Decompression\nFailed"]
```

Sources: [common/utility.cpp:221-280]().

### LZMA Decompression Handling

For LZMA-based compression, the function determines if it's standard LZMA or Intel's legacy LZMA format:

```mermaid
flowchart TD
    Start["Customized Compression\nDetected"] --> GetInfo["Get LZMA Info"]
    
    GetInfo --> InfoResult{{"Info Result"}}
    
    InfoResult -->|"Success"| SetAlgorithm["Set Algorithm:\nLZMA"]
    InfoResult -->|"Fail"| TryLegacy["Try Intel Legacy\nLZMA Format"]
    
    TryLegacy --> LegacyResult{{"Legacy Result"}}
    
    LegacyResult -->|"Success"| SetLegacyAlgorithm["Set Algorithm:\nLZMA_INTEL_LEGACY"]
    LegacyResult -->|"Fail"| DecompressionFailed["Decompression\nFailed"]
    
    SetAlgorithm --> AllocateMemory["Allocate Memory"]
    SetLegacyAlgorithm --> AllocateMemory
    
    AllocateMemory --> Decompress["Decompress LZMA Data"]
    
    Decompress --> GetDictionarySize["Extract Dictionary Size"]
    GetDictionarySize --> ReturnData["Return Decompressed Data"]
```

Sources: [common/utility.cpp:281-324]().

### LZMA with x86 Filtering

LZMA with x86 filtering is a specialized variant that includes additional processing for x86 architecture content:

```mermaid
flowchart TD
    Start["LZMAF86 Compression\nDetected"] --> GetInfo["Get LZMA Info"]
    
    GetInfo --> InfoResult{{"Info Result"}}
    
    InfoResult -->|"Success"| SetAlgorithm["Set Algorithm:\nLZMAF86"]
    InfoResult -->|"Fail"| DecompressionFailed["Decompression\nFailed"]
    
    SetAlgorithm --> AllocateMemory["Allocate Memory"]
    
    AllocateMemory --> Decompress["Decompress LZMA Data"]
    
    Decompress --> ApplyFilter["Apply x86 Branch\nConversion Filter"]
    
    ApplyFilter --> GetDictionarySize["Extract Dictionary Size"]
    GetDictionarySize --> ReturnData["Return Decompressed Data"]
```

Sources: [common/utility.cpp:325-365]().

## Specialized Decompression Functions

In addition to the main `decompress()` function, UEFITool provides specialized functions for GZIP and ZLIB decompression.

### GZIP Decompression

The `gzipDecompress()` function handles GZIP-compressed data:

```cpp
USTATUS gzipDecompress(const UByteArray & input, UByteArray & output)
```

This function uses the zlib library with specific initialization parameters for GZIP format.

Sources: [common/utility.cpp:510-541]().

### ZLIB Decompression

The `zlibDecompress()` function handles ZLIB-compressed data:

```cpp
USTATUS zlibDecompress(const UByteArray & input, UByteArray & output)
```

Similar to GZIP decompression but configured for the ZLIB format.

Sources: [common/utility.cpp:543-574]().

## Integration with UEFITool Components

The compression utilities are integrated with other components of UEFITool, particularly the parsing system and the tree model.

```mermaid
flowchart TD
    FfsParser["FfsParser"] --> |"Encounters\nCompressed Section"| CompressedSection["Compressed Section"]
    
    CompressedSection --> DecompressFunction["decompress()"]
    
    DecompressFunction --> |"Returns\nDecompressed Data"| ParseDecompressed["Parse Decompressed\nContent"]
    
    ParseDecompressed --> TreeModel["Tree Model"]
    
    TreeModel --> |"Stores\nCompression Metadata"| CompressionData["COMPRESSED_SECTION_\nPARSING_DATA"]
    
    CompressionData --> |"Used by"| FfsOperations["FfsOperations\nExtract/Replace"]
    
    FfsOperations --> |"extract()"| ExtractedData["Extracted Data\n(Compressed or Decompressed)"]
```

Sources: [common/parsingdata.h:50-55](). [common/ffsops.cpp:18-50]().

### Compression Metadata Storage

When a compressed section is parsed, UEFITool stores the compression metadata in a dedicated structure:

```cpp
typedef struct COMPRESSED_SECTION_PARSING_DATA_ {
    UINT32 uncompressedSize;
    UINT8  compressionType;
    UINT8  algorithm;
    UINT32 dictionarySize;
} COMPRESSED_SECTION_PARSING_DATA;
```

This metadata is stored with the tree model node representing the compressed section, allowing UEFITool to properly handle the section during operations like extraction.

Sources: [common/parsingdata.h:50-55]().

### Extraction Modes

When extracting data from firmware components, UEFITool supports different extraction modes for compressed sections:

| Mode Constant | Value | Description |
|---------------|-------|-------------|
| EXTRACT_MODE_AS_IS | 0 | Extract without decompressing |
| EXTRACT_MODE_BODY | 1 | Extract body without header/tail |
| EXTRACT_MODE_BODY_UNCOMPRESSED | 2 | Extract decompressed content |

These modes allow users to choose whether to work with the compressed data directly or with the decompressed content.

Sources: [common/basetypes.h:149-151](). [common/ffsops.cpp:18-50]().

## Error Handling

The compression utilities use a standardized error handling mechanism with specific error codes for compression-related issues:

| Error Code | Description |
|------------|-------------|
| U_STANDARD_COMPRESSION_FAILED | Failure in standard compression |
| U_CUSTOMIZED_COMPRESSION_FAILED | Failure in customized compression |
| U_STANDARD_DECOMPRESSION_FAILED | Failure in standard decompression |
| U_CUSTOMIZED_DECOMPRESSION_FAILED | Failure in customized decompression |
| U_GZIP_DECOMPRESSION_FAILED | Failure in GZIP decompression |
| U_ZLIB_DECOMPRESSION_FAILED | Failure in ZLIB decompression |
| U_UNKNOWN_COMPRESSION_TYPE | Unknown compression type |

These error codes are used throughout the codebase to indicate specific issues with compression or decompression operations, allowing for precise error reporting and handling.

Sources: [common/basetypes.h:45-80](). [common/utility.cpp:147-196]().

## Summary

The Compression Utilities in UEFITool provide essential functionality for handling compressed sections in UEFI firmware. By supporting multiple compression algorithms and providing a unified interface for decompression, these utilities enable UEFITool to properly extract and analyze all parts of firmware images, including compressed content. The integration with the parsing system and tree model ensures that compressed sections are handled correctly throughout the application.

---

# Page: Filesystem Operations

# Filesystem Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFIExtract/ffsdumper.cpp](UEFIExtract/ffsdumper.cpp)
- [UEFIExtract/ffsdumper.h](UEFIExtract/ffsdumper.h)
- [UEFIExtract/uefiextract.manifest](UEFIExtract/uefiextract.manifest)
- [UEFIExtract/uefiextract_main.cpp](UEFIExtract/uefiextract_main.cpp)
- [common/bstrlib/bstrlib.h](common/bstrlib/bstrlib.h)
- [common/bstrlib/bstrwrap.h](common/bstrlib/bstrwrap.h)
- [common/ffsreport.cpp](common/ffsreport.cpp)
- [common/ffsreport.h](common/ffsreport.h)
- [common/filesystem.cpp](common/filesystem.cpp)
- [common/filesystem.h](common/filesystem.h)
- [common/ustring.cpp](common/ustring.cpp)
- [common/ustring.h](common/ustring.h)

</details>



## Purpose and Scope

This document details the filesystem abstraction layer in UEFITool, which provides cross-platform file and directory operations. The functionality enables UEFITool components to perform consistent file operations across Windows, Linux, macOS, and FreeBSD without needing platform-specific code throughout the codebase.

For information about compression operations used alongside filesystem operations when handling firmware files, see [Compression Utilities](#5.2).

## Overview of Filesystem Operations

UEFITool's filesystem abstraction consists of a small set of core functions that handle common operations needed during firmware analysis, extraction, and reporting tasks. These operations allow the tool to read firmware images, create extraction directories, and write output files consistently across all supported platforms.

```mermaid
flowchart LR
    subgraph "Filesystem Interface"
        direction LR
        IsExist["isExistOnFs()"]
        MakeDir["makeDirectory()"]
        ChangeDir["changeDirectory()"]
        RemoveDir["removeDirectory()"]
        ReadFile["readFileIntoBuffer()"]
        GetAbsPath["getAbsPath()"]
    end

    subgraph "Platform Implementation"
        direction LR
        Windows["Windows API\n(_stat, _mkdir, etc.)"]
        Unix["UNIX API\n(stat, mkdir, etc.)"]
    end

    subgraph "Consumers"
        direction LR
        UEFITool["UEFITool GUI"]
        UEFIExtract["UEFIExtract"]
        UEFIFind["UEFIFind"]
        FfsDumper["FfsDumper"]
    end

    "Filesystem Interface" --> Windows
    "Filesystem Interface" --> Unix
    UEFITool --> "Filesystem Interface"
    UEFIExtract --> "Filesystem Interface"
    UEFIFind --> "Filesystem Interface"
    FfsDumper --> "Filesystem Interface"
```

Sources: [common/filesystem.h:1-28](), [common/filesystem.cpp:1-114]()

## Core Filesystem Functions

The filesystem abstraction layer is primarily defined in `filesystem.h` and implemented in `filesystem.cpp`. It exports six core functions that handle all necessary filesystem interactions:

| Function | Description | Platform Implementation |
|----------|-------------|-------------------------|
| `isExistOnFs(path)` | Checks if a file or directory exists | Uses `_stat` (Windows) or `stat` (Unix) |
| `makeDirectory(dir)` | Creates a new directory | Uses `_mkdir` (Windows) or `mkdir` (Unix) |
| `changeDirectory(dir)` | Changes current working directory | Uses `_chdir` (Windows) or `chdir` (Unix) |
| `removeDirectory(dir)` | Removes an empty directory | Uses `_rmdir` (Windows) or `rmdir` (Unix) |
| `readFileIntoBuffer(path, buf)` | Reads file content into a `UByteArray` | Uses standard C++ file streams |
| `getAbsPath(path)` | Converts relative path to absolute path | Uses `_fullpath` (Windows) or `realpath` (Unix) |

Each function accepts parameters of type `UString`, which is a string abstraction that bridges between Qt's `QString` and a custom string implementation based on bstrlib.

Sources: [common/filesystem.h:20-26](), [common/filesystem.cpp:18-33]()

## Platform-Specific Implementations

The filesystem operations are implemented with conditional compilation to support different platforms:

```mermaid
flowchart TB
    Start["Function Call\n(e.g., makeDirectory())"]
    
    Condition{"Platform?"}
    
    Windows["Windows Implementation\n(_mkdir(), etc.)"]
    Unix["Unix Implementation\n(mkdir(), etc.)"]
    
    Result["Standardized Return Value\n(Boolean success/failure)"]
    
    Start --> Condition
    Condition -->|"Windows\n(_WIN32 defined)"| Windows
    Condition -->|"Unix-like\n(Linux, macOS, etc.)"| Unix
    Windows --> Result
    Unix --> Result
```

### Windows Implementation

On Windows, the abstraction layer uses functions from `direct.h`:

- `_stat` to check file existence
- `_mkdir` to create directories
- `_chdir` to change directories
- `_rmdir` to remove directories
- `_fullpath` to get absolute paths

A special handling exists for the `removeDirectory` function on Windows to work around an issue where directories cannot be removed if they are the current working directory.

Sources: [common/filesystem.cpp:35-74]()

### Unix Implementation

On Unix-like systems (Linux, macOS, FreeBSD), the implementation uses standard POSIX functions:

- `stat` to check file existence
- `mkdir` to create directories 
- `chdir` to change directories
- `rmdir` to remove directories
- `realpath` to get absolute paths

Sources: [common/filesystem.cpp:76-113]()

## File Reading Implementation

The `readFileIntoBuffer` function is implemented using C++ standard library functionality and works the same way across all platforms:

```mermaid
flowchart TB
    Start["readFileIntoBuffer(path, buf)"]
    Exist{"File exists?"}
    Open["Open std::ifstream"]
    OpenFail{"Open succeeded?"}
    Read["Read file content\ninto std::vector<char>"]
    Convert["Convert to UByteArray"]
    Return["Return success"]
    Fail["Return failure"]
    
    Start --> Exist
    Exist -->|"Yes"| Open
    Exist -->|"No"| Fail
    Open --> OpenFail
    OpenFail -->|"Yes"| Read
    OpenFail -->|"No"| Fail
    Read --> Convert
    Convert --> Return
```

This function handles loading firmware images and other files needed by UEFITool components.

Sources: [common/filesystem.cpp:18-33]()

## Usage in UEFIExtract

The UEFIExtract tool makes extensive use of the filesystem operations for extracting firmware components:

```mermaid
flowchart TB
    LoadImage["readFileIntoBuffer()\nLoad firmware image"]
    ParseFirmware["Parse firmware\ninto tree model"]
    CreateDir["makeDirectory()\nCreate extraction directory"]
    ExtractComponents["Extract components\nto files"]
    CleanUp["removeDirectory()\nClean up empty directories"]
    
    LoadImage --> ParseFirmware
    ParseFirmware --> CreateDir
    CreateDir --> ExtractComponents
    ExtractComponents --> CleanUp
```

UEFIExtract uses `FfsDumper` to recursively traverse the firmware tree model and extract components to the filesystem. The `dump` method creates directories matching the firmware structure and writes individual components as files.

Sources: [UEFIExtract/uefiextract_main.cpp:74-92](), [UEFIExtract/ffsdumper.cpp:18-43]()

## Directory Structure Creation

When extracting firmware components, UEFITool creates a hierarchical directory structure that mirrors the firmware's logical organization:

```mermaid
flowchart TB
    Root["Root directory\n(image_name.dump)"]
    
    Volume1["Volume directory\n(0 Volume)"]
    Volume2["Volume directory\n(1 Volume)"]
    
    File1["File directory\n(0 File)"]
    File2["File directory\n(1 File)"]
    
    Section1["Section directory\n(0 PE32 Section)"]
    Section2["Section directory\n(1 UI Section)"]
    
    Root --> Volume1
    Root --> Volume2
    Volume1 --> File1
    Volume1 --> File2
    File1 --> Section1
    File1 --> Section2
    
    subgraph "Files Output"
        Header["header.bin"]
        Body["body.bin"]
        Info["info.txt"]
    end
    
    Section1 --> Header
    Section1 --> Body
    Section1 --> Info
```

The `recursiveDump` method in `FfsDumper` handles this creation process, making directories as needed and writing component files within them.

Sources: [UEFIExtract/ffsdumper.cpp:45-231](), [UEFIExtract/ffsdumper.h:26-54]()

## Handling Path Differences Across Platforms

Path handling is a common source of cross-platform issues. UEFITool addresses this with the `getAbsPath` function, which normalizes paths to absolute form:

| Platform | Input Path | `getAbsPath` Result |
|----------|------------|---------------------|
| Windows | `firmware\image.bin` | `C:\path\to\firmware\image.bin` |
| Unix | `firmware/image.bin` | `/path/to/firmware/image.bin` |

This ensures consistent path handling regardless of platform-specific path separators or relative path differences.

Sources: [common/filesystem.cpp:64-74](), [common/filesystem.cpp:102-112]()

## Integration with String Handling

The filesystem operations rely on UEFITool's custom string class, `UString`, which provides platform-independent string handling:

```mermaid
flowchart LR
    UString["UString\nAbstraction"]
    
    QtMode["Qt Mode\n(QString-based)"]
    StdMode["Standard Mode\n(bstrlib-based)"]
    
    FilesystemOps["Filesystem Operations"]
    
    UString -->|"#ifdef QT_CORE_LIB"| QtMode
    UString -->|"#else"| StdMode
    
    QtMode --> FilesystemOps
    StdMode --> FilesystemOps
    
    FilesystemOps -->|"Convert to local\nencodings via\ntoLocal8Bit()"| PlatformAPIs["Platform APIs"]
```

The `UString` class has a `toLocal8Bit()` method that converts the string to the local system encoding before passing it to platform APIs, ensuring proper handling of path encoding across platforms.

Sources: [common/ustring.h:1-39](), [common/ustring.cpp:1-122]()

## Error Handling

Filesystem operations use simple boolean return values to indicate success or failure. Functions return `true` on success and `false` on error. Error details are not propagated, so callers need to handle failures gracefully.

For example, `FfsDumper::dump` attempts to create directories and checks the return value. If directory creation fails, it reports an error:

```
if (!changeDirectory(path) && !makeDirectory(path)) {
    printf("Cannot use directory \"%s\" (recursiveDump part 1).\n", (const char*)path.toLocal8Bit());
    return U_DIR_CREATE;
}
```

Sources: [UEFIExtract/ffsdumper.cpp:56-60](), [UEFIExtract/ffsdumper.cpp:214-217]()

## Common Usage Patterns

The filesystem operations are typically used in the following patterns throughout the UEFITool codebase:

1. **Load Firmware Image**:
   ```cpp
   UByteArray buffer;
   UString path = getAbsPath(filename);
   if (!readFileIntoBuffer(path, buffer))
       return U_FILE_OPEN;
   ```

2. **Create Output Directory**:
   ```cpp
   UString outputPath = path + UString(".dump");
   if (!changeDirectory(outputPath) && !makeDirectory(outputPath))
       return U_DIR_CREATE;
   ```

3. **Check and Create Directory As Needed**:
   ```cpp
   if (!changeDirectory(path) && !makeDirectory(path)) {
       // Handle error
   }
   ```

4. **Clean Up Empty Directories**:
   ```cpp
   if (!dumped && removeDirectory(path)) {
       // Directory removed since nothing was dumped
   }
   ```

Sources: [UEFIExtract/uefiextract_main.cpp:74-76](), [UEFIExtract/ffsdumper.cpp:24-40]()

## Summary

The filesystem operations subsystem provides UEFITool with a platform-independent way to interact with the file system. This abstraction allows the same codebase to run on Windows, Linux, macOS, and FreeBSD without modification, simplifying development and maintenance.

The system consists of six core functions that handle all necessary filesystem interactions, with platform-specific implementations selected at compile-time. It integrates with UEFITool's string handling system to ensure proper encoding conversion between the application and the underlying operating system.

---

# Page: Building and CI/CD

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFIExtract/CMakeLists.txt](UEFIExtract/CMakeLists.txt)
- [UEFIExtract/meson.build](UEFIExtract/meson.build)
- [UEFIFind/CMakeLists.txt](UEFIFind/CMakeLists.txt)
- [UEFIFind/meson.build](UEFIFind/meson.build)
- [UEFITool/CMakeLists.txt](UEFITool/CMakeLists.txt)
- [UEFITool/uefitool.pro](UEFITool/uefitool.pro)
- [appstream/UEFITool.png](appstream/UEFITool.png)
- [appstream/appdata.xml](appstream/appdata.xml)
- [common/meson.build](common/meson.build)
- [fuzzing/CMakeLists.txt](fuzzing/CMakeLists.txt)
- [meson.build](meson.build)
- [version.h](version.h)

</details>



This document details the build systems and continuous integration/continuous deployment (CI/CD) pipeline for the UEFITool project. It covers how to build the project from source using various build systems, and explains how the automated build and release processes work.

## Overview

UEFITool uses multiple build systems to provide flexibility across different platforms and development environments. The project includes three main applications: the UEFITool GUI, UEFIExtract, and UEFIFind. These can be built using CMake (primary method), QMake (for the Qt-based GUI), or Meson (alternative build system).

The CI/CD pipeline uses GitHub Actions to automatically build, test, and deploy the software across multiple platforms, including Windows, macOS, Linux, and FreeBSD.

## Build Systems

UEFITool supports three primary build systems, each with different capabilities and use cases:

### Build System Comparison

| Build System | Components Supported | Prerequisites | Primary Use Case |
|--------------|----------------------|---------------|------------------|
| CMake        | All components       | CMake 3.22+   | Recommended for most users, works for all tools |
| QMake        | UEFITool GUI only    | Qt 5/6        | Traditional build method for the GUI application |
| Meson        | UEFIExtract, UEFIFind| Meson, Ninja  | Alternative for non-GUI components |

### CMake Build System

CMake is the primary build system and supports all components of the project. The repository contains multiple CMakeLists.txt files that define the build configuration:

- Root CMakeLists.txt: Configures the overall project
- UEFITool/CMakeLists.txt: Configures the GUI application
- UEFIExtract/CMakeLists.txt: Configures the UEFIExtract tool
- UEFIFind/CMakeLists.txt: Configures the UEFIFind tool
- fuzzing/CMakeLists.txt: Configures the fuzzing utilities

These files define the source files, dependencies, and build options for each component.

Sources: [CMakeLists.txt:1-8](), [UEFITool/CMakeLists.txt:1-146](), [UEFIExtract/CMakeLists.txt:1-92](), [UEFIFind/CMakeLists.txt:1-82]()

### Meson Build System

Meson provides an alternative build system primarily for the command-line tools. It's defined in:

- Root meson.build: Configures the overall project
- common/meson.build: Defines common libraries
- UEFIExtract/meson.build: Configures UEFIExtract
- UEFIFind/meson.build: Configures UEFIFind

Sources: [meson.build:1-13](), [common/meson.build:1-64](), [UEFIExtract/meson.build:1-18](), [UEFIFind/meson.build:1-17]()

### QMake Build System

For the Qt-based GUI application, a QMake project file is provided in UEFITool/uefitool.pro. This is the traditional method for building Qt applications and works with both Qt5 and Qt6.

Sources: [UEFITool/uefitool.pro:1-190]()

## Build Process Diagram

The following diagram illustrates the build process for the UEFITool project:

```mermaid
flowchart TD
    subgraph "Source Code"
        CommonCode["Common Code"]
        UEFIToolSource["UEFITool Source"]
        UEFIExtractSource["UEFIExtract Source"]
        UEFIFindSource["UEFIFind Source"]
    end

    subgraph "Build Systems"
        CMake["CMake Build System"]
        QMake["QMake Build System"]
        Meson["Meson Build System"]
    end

    subgraph "Dependencies"
        Qt["Qt Framework"]
        zlib["zlib Library"]
        lzma["LZMA Library"]
    end

    subgraph "Build Artifacts"
        UEFIToolGUI["UEFITool GUI"]
        UEFIExtractCLI["UEFIExtract CLI"]
        UEFIFindCLI["UEFIFind CLI"]
    end

    CommonCode --> CMake
    UEFIToolSource --> CMake
    UEFIExtractSource --> CMake
    UEFIFindSource --> CMake

    UEFIToolSource --> QMake
    CommonCode --> QMake

    CommonCode --> Meson
    UEFIExtractSource --> Meson
    UEFIFindSource --> Meson

    CMake --> UEFIToolGUI
    CMake --> UEFIExtractCLI
    CMake --> UEFIFindCLI

    QMake --> UEFIToolGUI

    Meson --> UEFIExtractCLI
    Meson --> UEFIFindCLI

    Qt --> QMake
    Qt --> CMake
    zlib --> CMake
    zlib --> Meson
    lzma --> CMake
    lzma --> Meson
```

Sources: [CMakeLists.txt:1-8](), [UEFITool/CMakeLists.txt:1-146](), [meson.build:1-13](), [UEFITool/uefitool.pro:1-190]()

## Building from Source

### Prerequisites

Before building UEFITool, ensure you have the necessary dependencies installed:

| Component | Dependency | Notes |
|-----------|------------|-------|
| All tools | C++11 compatible compiler | GCC, Clang, MSVC, etc. |
| UEFITool GUI | Qt 5.6.3+ or Qt 6.x | Qt 6 recommended for new builds |
| UEFIExtract, UEFIFind | zlib | For compression support |
| Build system | CMake 3.22+ | Primary build system |
| Alternative build | Meson | Optional alternative build system |

### Building with CMake

To build all components using CMake:

1. Clone the repository
2. Create a build directory
3. Run CMake to configure the project
4. Build the project

```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

For building the GUI application only:

```bash
cmake ../UEFITool
cmake --build . --config Release
```

For building UEFIExtract only:

```bash
cmake ../UEFIExtract
cmake --build . --config Release
```

For building UEFIFind only:

```bash
cmake ../UEFIFind
cmake --build . --config Release
```

Sources: [README.md:43-47](), [.github/workflows/main.yml:73-81]()

### Building with QMake

To build the GUI application using QMake:

```bash
cd UEFITool
qmake ./UEFITool/uefitool.pro
make release  # Or nmake release on Windows
```

Sources: [README.md:43-47](), [.github/workflows/main.yml:197-205]()

### Building with Meson

To build the command-line tools using Meson:

```bash
meson build
cd build
ninja
```

Sources: [.github/workflows/main.yml:284-287]()

## CI/CD Pipeline

UEFITool employs a comprehensive CI/CD pipeline implemented via GitHub Actions. This pipeline automatically builds, tests, and releases the software across multiple platforms.

### CI/CD Structure

The workflow is defined in `.github/workflows/main.yml` and consists of three main categories of jobs:

1. **Release Builds**: Create production-ready builds for each platform
2. **Build Tests**: Test building with different configurations and compilers
3. **Static Analysis**: Run code quality and security analysis tools

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push Event"]
        PullRequest["Pull Request"]
        WorkflowDispatch["Manual Trigger"]
        Release["Release Event"]
    end

    subgraph "Release Builds"
        MacOS["macOS Universal (Qt 6.5.0)"]
        Linux["Linux x64 (Qt 6)"]
        FreeBSD["FreeBSD x64 (Qt 6)"]
        Win32["Windows 32-bit (Qt 5.6.3)"]
        Win64["Windows 64-bit (Qt 6.5.0)"]
    end

    subgraph "Build Tests"
        MesonTest["Meson Build System Test"]
        MinGWTest["MinGW Compiler Test"]
        FuzzerTest["Fuzzer Build Test"]
    end

    subgraph "Static Analysis"
        Coverity["Coverity Static Analysis"]
        SonarCloud["SonarCloud Analysis"]
    end

    subgraph "Artifacts"
        Binaries["Build Artifacts"]
        GitHubRelease["GitHub Release"]
    end

    Push --> Release
    Push --> BuildTests
    Push --> StaticAnalysis
    PullRequest --> BuildTests
    WorkflowDispatch --> Release
    WorkflowDispatch --> BuildTests
    WorkflowDispatch --> StaticAnalysis
    Release --> Release
    
    MacOS --> Binaries
    Linux --> Binaries
    FreeBSD --> Binaries
    Win32 --> Binaries
    Win64 --> Binaries
    
    MesonTest --> BuildResult["Build Success/Failure"]
    MinGWTest --> BuildResult
    FuzzerTest --> Binaries
    
    Coverity --> AnalysisResults["Analysis Results"]
    SonarCloud --> AnalysisResults
    
    Binaries --> GitHubRelease
    Release["Release Event"] --> GitHubRelease
```

Sources: [.github/workflows/main.yml:1-400]()

### Build Matrix

The CI/CD pipeline builds UEFITool across a matrix of platforms and configurations:

| Job Name | OS | Architecture | Qt Version | Build Type | Output |
|----------|-------|--------------|------------|-----------|--------|
| build_release_macos | macOS | Universal (x86_64+ARM64) | 6.5.0 (static) | Release | Three .zip packages |
| build_release_linux | Ubuntu 22.04 | x64 | 6.x (shared) | Release | Three .zip packages |
| build_release_freebsd | FreeBSD 13.3 | x64 | 6.x (shared) | Release | Three .zip packages |
| build_release_windows_32 | Windows 2019 | x86 | 5.6.3 (static) | Release | Three .zip packages |
| build_release_windows_64 | Windows 2022 | x64 | 6.5.0 (static) | Release | Three .zip packages |

Sources: [.github/workflows/main.yml:12-272]()

### Build Tests

Several jobs are dedicated to testing different build configurations:

1. **Meson Build System Test**: Tests building with the Meson build system on Linux
2. **MinGW Compiler Test**: Tests building with MinGW compiler on Windows
3. **Fuzzer Build Test**: Tests building the fuzzer component with Clang on Linux

Sources: [.github/workflows/main.yml:275-332]()

### Static Analysis

The pipeline includes jobs for static code analysis:

1. **Coverity Scan**: Performs comprehensive static analysis using Coverity
2. **SonarCloud**: Analyzes code quality and security issues using SonarCloud

These jobs run only on the main repository (not on forks) and not for pull requests.

Sources: [.github/workflows/main.yml:335-400]()

### Release Process

When a GitHub release is published, the CI/CD pipeline:

1. Builds all platforms and configurations
2. Creates packages for each platform
3. Uploads the packages to the GitHub release

The version number is extracted from `version.h` during the build process.

Sources: [.github/workflows/main.yml:55-62](), [.github/workflows/main.yml:97-104](), [.github/workflows/main.yml:134-141](), [.github/workflows/main.yml:216-223](), [.github/workflows/main.yml:266-272](), [version.h:17]()

## Version Management

The project version is defined in `version.h` and follows the format "NE alpha X" where X is the version number. The CI/CD pipeline extracts this version to create appropriately named release packages.

```cpp
#define PROGRAM_VERSION "NE alpha 71" " (" __DATE__ ")"
```

For release packages, the version format is transformed to "AX" (e.g., "NE alpha 71" becomes "A71").

Sources: [version.h:17](), [.github/workflows/main.yml:42-43]()

## Platform-Specific Considerations

### Windows

- Supports both 32-bit and 64-bit builds
- 32-bit builds use Qt 5.6.3 with XP compatibility (v141_xp toolset)
- 64-bit builds use Qt 6.5.0
- Both use static linking for Qt to eliminate runtime dependencies
- UEFIExtract and UEFIFind include manifest files for long path support

Sources: [.github/workflows/main.yml:143-223](), [.github/workflows/main.yml:225-272](), [UEFIExtract/CMakeLists.txt:82](), [UEFIFind/CMakeLists.txt:72]()

### macOS

- Builds universal binaries supporting both Intel (x86_64) and Apple Silicon (arm64)
- Uses static Qt 6.5.0 to eliminate runtime dependencies
- Sets minimum macOS version to 11.0
- Includes code signing steps

Sources: [.github/workflows/main.yml:12-62]()

### Linux and FreeBSD

- Uses shared Qt libraries (typically from system packages)
- Linux builds use Ubuntu 22.04 as the build environment
- FreeBSD builds use FreeBSD 13.3 running in a VM within the GitHub Actions environment

Sources: [.github/workflows/main.yml:64-104](), [.github/workflows/main.yml:106-141]()

## Conclusion

UEFITool's build system and CI/CD pipeline provide a robust framework for building, testing, and releasing the software across multiple platforms. The flexible build system supports multiple build tools, and the automated CI/CD pipeline ensures consistent quality and platform compatibility.

For information about how to extend UEFITool with new functionality, refer to the Developer Guide [7](#7).

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/generated/ami_nvar.cpp](common/generated/ami_nvar.cpp)
- [common/generated/ami_nvar.h](common/generated/ami_nvar.h)
- [common/ksy/ami_nvar.ksy](common/ksy/ami_nvar.ksy)
- [common/nvramparser.h](common/nvramparser.h)
- [kaitai_regenerate.sh](kaitai_regenerate.sh)

</details>



This guide provides resources for developers who want to extend or modify UEFITool. It covers the architecture, components, and best practices for development within the UEFITool codebase. For general usage information of UEFITool, see [Overview](#1). For detailed architecture information, see [Architecture](#2).

## Development Environment Setup

### Prerequisites

To develop UEFITool, you need:

- C++ compiler with C++11 support
- Qt framework (5.6+ or 6+) for the GUI application
- CMake 3.22+ or Meson for the build system
- zlib and lzma libraries for compression support
- Kaitai Struct for parser generation (when modifying binary format parsers)

### Building from Source

UEFITool can be built using either CMake or Meson:

**Using CMake:**
```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build && cd build
cmake ..
cmake --build .
```

**Using Meson:**
```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build-meson
meson ./build-meson
ninja -C build-meson
```

Sources: [.github/workflows/main.yml:12-272](), [CMakeLists.txt:1-8]()

## Core Architecture and Components

UEFITool follows a modular architecture with a clear separation between the parsing engine, data model, and user interface components.

### Component Architecture

```mermaid
classDiagram
    class TreeModel {
        -items
        +addItem()
        +parent()
        +type()
        +subtype()
        +info()
        +hasEmptyHeader()
        +hasEmptyBody()
        +findByBase()
    }

    class FfsParser {
        -TreeModel* model
        -FitParser* fitParser
        -NvramParser* nvramParser
        -MeParser* meParser
        -std::vector messagesVector
        +parse(UByteArray)
        +getMessages()
        +performFirstPass()
        +performSecondPass()
        +parseRawArea()
    }

    class NvramParser {
        -TreeModel* model
        -FfsParser* ffsParser
        -std::vector messagesVector
        +parseNvramVolumeBody()
        +parseNvarStore()
    }

    class MeParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseMeRegionBody()
    }

    class FitParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +getFitTable()
        +getSecurityInfo()
    }

    class UEFITool {
        -TreeModel* model
        -FfsParser* ffsParser
        -FfsFinder* ffsFinder
        -UEFIExtract* uefiFinder
        +openImageFile()
        +search()
        +hexView()
        +extract()
    }

    FfsParser --> TreeModel : populates
    FfsParser --> NvramParser : creates/uses
    FfsParser --> MeParser : creates/uses
    FfsParser --> FitParser : creates/uses
    UEFITool --> TreeModel : displays
    UEFITool --> FfsParser : uses for parsing
    NvramParser --> TreeModel : populates
    MeParser --> TreeModel : populates
    FitParser --> TreeModel : populates
```

Sources: [common/ffsparser.h:13-206](), [common/ffsparser.cpp:13-93](), [UEFITool/uefitool.cpp:13-146]()

### Data Flow Process

The data flow in UEFITool follows a consistent pattern regardless of whether the GUI or command-line tools are used:

```mermaid
flowchart TD
    subgraph "Input"
        FirmwareImage["Firmware Image File"]
    end

    subgraph "Parsing Process"
        FfsParser["FfsParser::parse()"]
        FirstPass["performFirstPass()"]
        SecondPass["performSecondPass()"]
        ParseRaw["parseRawArea()"]
        SpecializedParsers["Specialized Parsers<br>(NVRAM, ME, FIT)"]
    end

    subgraph "Data Model"
        TreeModel["TreeModel (hierarchical representation)"]
    end

    subgraph "User Interfaces"
        GUI["UEFITool GUI (tree view)"]
        CLITools["UEFIExtract/UEFIFind"]
    end

    FirmwareImage --> FfsParser
    FfsParser --> FirstPass
    FirstPass --> |"if VTF found"| SecondPass
    FirstPass --> |"raw area detection"| ParseRaw
    ParseRaw --> |"specialized content"| SpecializedParsers
    FirstPass --> TreeModel
    SecondPass --> TreeModel
    ParseRaw --> TreeModel
    SpecializedParsers --> TreeModel
    TreeModel --> GUI
    TreeModel --> CLITools
```

Sources: [common/ffsparser.cpp:80-108]()

## Extending UEFITool

### Adding New Parsers

UEFITool's architecture makes it relatively straightforward to add support for new firmware formats or components:

```mermaid
flowchart TD
    subgraph "Parser Development Process"
        CreateClass["1. Create New Parser Class"]
        DefineInterface["2. Define Parser Interface"]
        ImplementParsing["3. Implement Parsing Logic"]
        IntegrateWithFfs["4. Integrate with FfsParser"]
        UpdateUI["5. Update UI Components (if needed)"]
        TestParser["6. Test with Sample Firmware"]
    end

    CreateClass --> DefineInterface
    DefineInterface --> ImplementParsing
    ImplementParsing --> IntegrateWithFfs
    IntegrateWithFfs --> UpdateUI
    UpdateUI --> TestParser
    TestParser --> |"Issues found"| ImplementParsing
```

The typical process for adding a new parser:

1. **Create a parser class** following patterns in existing parsers (see `NvramParser`, `MeParser`, or `FitParser`)
2. **Define the parser interface** with methods like `parseXYZ()` and proper message handling
3. **Implement the parsing logic** to extract structured data from binary blobs
4. **Integrate with FfsParser** by adding instance creation and method calls
5. **Update UI components** if your parser exposes new types of data that should be displayed
6. **Test thoroughly** with various firmware samples

Sources: [common/nvramparser.h:15-69](), [common/ffsparser.cpp:43-55]()

### Using Kaitai Struct for Binary Format Parsing

UEFITool uses Kaitai Struct for some of its binary format parsing. To add or modify a Kaitai-based parser:

```mermaid
flowchart TD
    subgraph "Kaitai Parser Workflow"
        CreateKSY["1. Create/Edit .ksy Definition File"]
        RunGenerator["2. Run kaitai_regenerate.sh"]
        ModifyGenerated["3. Modify Generated Code (if needed)"]
        IntegrateParser["4. Integrate Parser with Existing Code"]
        TestParser["5. Test with Sample Firmware"]
    end

    CreateKSY --> RunGenerator
    RunGenerator --> ModifyGenerated
    ModifyGenerated --> IntegrateParser
    IntegrateParser --> TestParser
    TestParser --> |"Issues found"| CreateKSY
```

The steps for working with Kaitai Struct:

1. Create or edit a `.ksy` definition file in `common/ksy/`
2. Generate C++ code using `./kaitai_regenerate.sh`
3. Make any necessary modifications to the generated code
4. Integrate the parser with the existing codebase
5. Test thoroughly with sample firmware

Sources: [kaitai_regenerate.sh:1-67](), [common/ksy/ami_nvar.ksy:1-163](), [common/generated/ami_nvar.h:1-396](), [common/generated/ami_nvar.cpp:1-383]()

## Cross-Platform Development

UEFITool is designed to work across multiple platforms. When contributing, consider these cross-platform guidelines:

### Platform Support Matrix

| Platform | Architecture | Qt Version | Build System | CI/CD Support |
|----------|--------------|------------|--------------|---------------|
| Windows  | x86 (32-bit) | Qt 5.6.3 (static) | CMake/MSVC | Yes |
| Windows  | x64 (64-bit) | Qt 6.5.0 (static) | CMake/MSVC | Yes |
| macOS    | Universal (x86_64/ARM64) | Qt 6.5.0 (static) | CMake | Yes |
| Linux    | x64 | Qt 6.x (shared) | CMake/Meson | Yes |
| FreeBSD  | x64 | Qt 6.x (shared) | CMake | Yes |

Sources: [.github/workflows/main.yml:12-272]()

### Platform-Specific Considerations

1. **Windows Considerations**
   - Be aware of path length limitations (MAX_PATH = 260 bytes)
   - Use Qt's file dialog for file operations to handle path conventions
   - Test both 32-bit and 64-bit builds

2. **macOS Considerations**
   - Support both Intel and Apple Silicon through universal binaries
   - Follow Apple's UI guidelines when making GUI changes
   - Handle case-sensitive and case-insensitive filesystems

3. **Linux/FreeBSD Considerations**
   - Assume case-sensitive filesystems
   - Use Qt's platform-independent facilities for file operations
   - Test with both shared and static Qt builds

4. **UI Adaptations**
   - Handle both light and dark themes (see `updateUiForNewColorScheme()` in `uefitool.cpp`)
   - Use Qt's style hints to detect system appearance
   - Scale UI elements appropriately for different screen densities

Sources: [UEFITool/uefitool.cpp:174-212]()

## Best Practices for UEFITool Development

### Code Structure

- Keep platform-specific code isolated and clearly marked with `#ifdef` guards
- Follow existing code style and naming conventions
- Use message vectors for error reporting rather than direct output
- Maintain separation between parsing logic and UI code

### Debug and Troubleshooting

- Use the built-in message system for reporting issues within parsers:
  ```cpp
  msg(usprintf("%s: descriptive error message", __FUNCTION__), index);
  ```
- Check return status values (USTATUS) throughout the parsing chain
- Use Qt debugging facilities for UI issues
- When submitting pull requests, include test firmware images when possible (if they contain no proprietary code)

### Continuous Integration

UEFITool uses GitHub Actions for CI/CD. When making changes:

1. Ensure your changes build on all supported platforms
2. Consider adding tests for new functionality
3. Check that existing functionality isn't affected

## Conclusion

This guide provides an overview of UEFITool's development architecture and guidelines. The modular design allows for relatively straightforward extension of functionality through new parsers or enhanced UI features.

For specific implementation details, refer to the existing parser implementations like `FfsParser`, `NvramParser`, or the various specialized parsers in the codebase. These provide practical examples of how to integrate new parsing capabilities into the UEFITool framework.

---

# Page: Adding New Parsers

# Adding New Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/generated/ami_nvar.cpp](common/generated/ami_nvar.cpp)
- [common/generated/ami_nvar.h](common/generated/ami_nvar.h)
- [common/ksy/ami_nvar.ksy](common/ksy/ami_nvar.ksy)
- [common/nvram.cpp](common/nvram.cpp)
- [common/nvram.h](common/nvram.h)
- [common/nvramparser.cpp](common/nvramparser.cpp)
- [common/nvramparser.h](common/nvramparser.h)
- [kaitai_regenerate.sh](kaitai_regenerate.sh)

</details>



This guide explains how to extend UEFITool with additional parsers for new firmware formats or data structures. UEFITool's architecture allows developers to add parsers that handle specific components of UEFI firmware, such as specialized storage formats or vendor-specific structures. This page focuses specifically on creating and integrating new parsers; for information about the overall architecture, see [Architecture](#2).

## Parser Architecture Overview

UEFITool employs a hierarchical parsing system where specialized parsers handle specific structures within the firmware image.

### Parser Hierarchy

```mermaid
graph TD
    FP["FfsParser"] --> |"creates & owns"| NP["NvramParser"]
    FP --> |"creates & owns"| MP["MeParser"]
    FP --> |"creates & owns"| FIT["FitParser"]
    
    FP --> |"populates"| TM["TreeModel"]
    NP --> |"populates"| TM
    MP --> |"populates"| TM
    FIT --> |"populates"| TM
    
    NP --> |"uses"| KP1["Kaitai Generated Parsers<br>(NVAR, VSS, etc.)"]
    MP --> |"uses"| KP2["Kaitai Generated Parsers<br>(ME-specific formats)"]
    FIT --> |"uses"| KP3["Kaitai Generated Parsers<br>(FIT tables)"]
    
    FP --> |"parses"| FI["Firmware Image"]
```

Sources: [common/ffsparser.h:72-75](), [common/ffsparser.cpp:43-55]()

### Parser Initialization Flow

The main `FfsParser` creates and initializes specialized parsers in its constructor, providing them with the tree model and a reference to itself.

```mermaid
sequenceDiagram
    participant App as UEFITool App
    participant FP as FfsParser
    participant NP as NvramParser
    participant MP as MeParser
    participant FIT as FitParser
    
    App->>FP: Create FfsParser(treeModel)
    FP->>NP: Create NvramParser(treeModel, this)
    FP->>MP: Create MeParser(treeModel, this)
    FP->>FIT: Create FitParser(treeModel, this)
    
    App->>FP: parse(buffer)
    FP->>FP: performFirstPass(buffer)
    FP->>FP: parseIntelImage/parseGenericImage
    FP->>NP: parseNvarStore/parseNvramVolumeBody
    FP->>MP: parseMeRegionBody
    FP->>FIT: parseFitTable
```

Sources: [common/ffsparser.cpp:43-48](), [common/ffsparser.cpp:746-747](), [common/ffsparser.cpp:795-796]()

## Creating a New Specialized Parser

Creating a new specialized parser involves defining a parser class that integrates with the FfsParser and follows the established pattern.

### Parser Class Structure

All specialized parsers share a common structure:

1. They take a `TreeModel` and `FfsParser` reference in their constructor
2. They implement specific parsing methods for their target formats
3. They maintain a collection of messages to report parsing errors and information
4. They use the TreeModel to add parsed items to the tree

Here's the typical structure for a specialized parser:

```cpp
class NewSpecializedParser
{
public:
    // Constructor and destructor
    NewSpecializedParser(TreeModel* treeModel, FfsParser* parser);
    ~NewSpecializedParser();

    // Returns messages
    std::vector<std::pair<UString, UModelIndex>> getMessages() const;
    // Clears messages
    void clearMessages();

    // Parsing methods - implement specialized parsing functions
    USTATUS parseNewFormat(const UModelIndex & index);
    
private:
    TreeModel *model;
    FfsParser *ffsParser;
    std::vector<std::pair<UString, UModelIndex>> messagesVector;
    
    // Helper to add messages
    void msg(const UString & message, const UModelIndex & index = UModelIndex());
};
```

Sources: [common/nvramparser.h:26-51](), [common/meparser.h]() (not shown in provided files)

### Implementing Parsing Methods

The core of your parser will be one or more parsing methods that analyze specific binary structures. These methods should:

1. Validate input parameters and check for sufficient data
2. Identify the format's signature or other identifying characteristics
3. Parse the structure, extracting relevant information
4. Add parsed items to the tree model
5. Return appropriate status codes

The `NvramParser::parseNvarStore` method provides a good example of this pattern:

```cpp
USTATUS NvramParser::parseNvarStore(const UModelIndex & index)
{
    // Sanity check
    if (!index.isValid())
        return U_INVALID_PARAMETER;

    UByteArray nvar = model->body(index);

    // Nothing to parse in an empty store
    if (nvar.isEmpty())
        return U_SUCCESS;
        
    // ... parsing logic ...
    
    // Add tree items with parsed content
    model->addItem(...);
    
    return U_SUCCESS;
}
```

Sources: [common/nvramparser.cpp:43-302]()

### Integrating with FfsParser

To integrate your new parser with FfsParser, you need to:

1. Add your parser as a member variable in `FfsParser`
2. Initialize it in the `FfsParser` constructor
3. Delete it in the `FfsParser` destructor
4. Make your parser class a friend of `FfsParser` if it needs access to internal methods
5. Collect messages from your parser in the `FfsParser::getMessages` method
6. Call your parser's methods at appropriate points in the parsing workflow

Example of these integration points:

```cpp
// In ffsparser.h:
class FfsParser
{
private:
    // Add your parser as a member
    NewSpecializedParser* newParser;
    
    // Make your parser a friend if needed
    friend class NewSpecializedParser;
};

// In ffsparser.cpp constructor:
FfsParser::FfsParser(TreeModel* treeModel) : model(treeModel) {
    // Initialize your parser
    newParser = new NewSpecializedParser(treeModel, this);
}

// In ffsparser.cpp destructor:
FfsParser::~FfsParser() {
    // Delete your parser
    delete newParser;
}

// In getMessages method:
std::vector<std::pair<UString, UModelIndex> > FfsParser::getMessages() const {
    // Add your parser's messages
    std::vector<std::pair<UString, UModelIndex> > newVector = newParser->getMessages();
    resultVector.insert(resultVector.end(), newVector.begin(), newVector.end());
}
```

Sources: [common/ffsparser.cpp:43-55](), [common/ffsparser.cpp:58-67](), [common/ffsparser.h:193-203]()

## Using Kaitai Struct for Binary Formats

UEFITool uses Kaitai Struct for parsing many binary formats. Kaitai Struct is a declarative language that describes binary structures, from which parser code is automatically generated.

### Creating a Kaitai Struct Definition

Kaitai definitions are written in YAML format with a `.ksy` extension. Here's a simplified example based on the `ami_nvar.ksy` file:

```yaml
meta:
  id: my_format
  title: My Binary Format
  endian: le

seq:
  - id: header
    type: header_type
  - id: entries
    type: entry
    repeat: until
    repeat-until: _.signature != 0x4E || _io.eof

types:
  header_type:
    seq:
      - id: signature
        contents: "MYFORMAT"
      - id: version
        type: u2
      - id: size
        type: u4
  
  entry:
    seq:
      - id: signature
        type: u1
      - id: type
        type: u1
      - id: size
        type: u2
      - id: data
        size: size - 4
```

Save this file as `common/ksy/my_format.ksy`.

Sources: [common/ksy/ami_nvar.ksy:1-163]()

### Generating Parser Code

Use the provided shell script to generate C++ parser code from your Kaitai definition:

```bash
./kaitai_regenerate.sh
```

This script will:
1. Compile all `.ksy` files in the `common/ksy/` directory
2. Generate C++ header and implementation files
3. Place the generated files in `common/generated/`
4. Fix include paths and silence some common warnings

Sources: [kaitai_regenerate.sh:1-67]()

### Using Generated Parsers

To use a Kaitai-generated parser in your specialized parser:

1. Include the generated header file
2. Create a parser instance using a memory stream
3. Access the parsed data through the generated class methods

Example usage pattern:

```cpp
#include "generated/my_format.h"

USTATUS MySpecializedParser::parseMyFormat(const UModelIndex & index)
{
    UByteArray data = model->body(index);
    
    try {
        // Create Kaitai parser and parse the data
        umemstream is(data.constData(), data.size());
        kaitai::kstream ks(&is);
        my_format_t parsed(&ks);
        
        // Access parsed data
        for (const auto & entry : *parsed.entries()) {
            // Process entries
            // Add to tree model
            // ...
        }
        
        return U_SUCCESS;
    }
    catch (...) {
        // Handle parsing errors
        return U_INVALID_FORMAT;
    }
}
```

Sources: [common/nvramparser.cpp:63-69](), [common/nvramparser.cpp:365-367]()

## Complete Integration Example

Let's walk through a complete example of how parsers are integrated in UEFITool.

### Parser Integration Flow

```mermaid
flowchart TD
    subgraph "1. Create Kaitai Definition"
        A["Define binary format<br>in .ksy file"]
        B["Generate parser code<br>with kaitai_regenerate.sh"]
    end
    
    subgraph "2. Create Specialized Parser"
        C["Create parser class header"]
        D["Implement parser methods"]
        E["Use Kaitai-generated parser<br>to parse binary formats"]
    end
    
    subgraph "3. Integrate with FfsParser"
        F["Add parser as FfsParser member"]
        G["Initialize in constructor"]
        H["Add friend declaration if needed"]
        I["Collect messages"]
        J["Call parser methods"]
    end
    
    subgraph "4. Update Build System"
        K["Update CMake files"]
        L["Add header to includes"]
    end
    
    A --> B
    B --> E
    C --> D
    D --> E
    E --> F
    F --> G --> H --> I --> J
    F --> K --> L
```

Sources: [common/ffsparser.cpp:43-48](), [common/ffsparser.cpp:58-67](), [common/nvramparser.cpp:63-69]()

### Real-World Example: NVAR Parsing

The NVAR format is a vendor-specific NVRAM variable storage format. Here's how UEFITool handles it:

1. **Format Definition**:
   - Defined in `common/ksy/ami_nvar.ksy`
   - Generated parser in `common/generated/ami_nvar.h` and `ami_nvar.cpp`

2. **Specialized Parser**:
   - `NvramParser` class defined in `common/nvramparser.h`
   - Implementation in `common/nvramparser.cpp`
   - `parseNvarStore` method handles NVAR parsing

3. **Integration with FfsParser**:
   - `NvramParser` created in `FfsParser` constructor
   - `FfsParser` calls `nvramParser->parseNvarStore()` when it encounters NVAR data
   - Messages from `NvramParser` collected in `FfsParser::getMessages()`

4. **Using the Kaitai Parser**:
   - `NvramParser` creates an `ami_nvar_t` parser instance
   - Processes entries from the parsed structure
   - Adds items to the tree model

Sources: [common/nvramparser.cpp:43-302](), [common/ffsparser.cpp:746-747]()

## Tips for Developing New Parsers

1. **Start with similar formats**: Look for existing parsers of similar formats as templates
2. **Test incrementally**: Parse step-by-step, checking intermediate results
3. **Handle errors gracefully**: Validate all inputs and check format signatures
4. **Document format structure**: Add comments explaining the binary format layout
5. **Add clear error messages**: Include detailed messages to help diagnose parsing issues

## Conclusion

Adding new parsers to UEFITool expands its capabilities to handle additional firmware formats. By following the established patterns for specialized parsers and using Kaitai Struct for format definitions, you can integrate support for new formats in a maintainable way.

For complex formats, consider breaking the parsing logic into multiple methods, each handling a specific aspect of the format. This makes the code more maintainable and easier to debug.

Remember to add appropriate error handling and validation at each step to ensure robustness when dealing with potentially malformed input data.

---

# Page: Cross-Platform Considerations

# Cross-Platform Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFIExtract/uefiextract.manifest](UEFIExtract/uefiextract.manifest)
- [common/basetypes.h](common/basetypes.h)
- [common/bstrlib/bstrlib.h](common/bstrlib/bstrlib.h)
- [common/bstrlib/bstrwrap.h](common/bstrlib/bstrwrap.h)
- [common/ffsops.cpp](common/ffsops.cpp)
- [common/ffsreport.cpp](common/ffsreport.cpp)
- [common/ffsreport.h](common/ffsreport.h)
- [common/filesystem.cpp](common/filesystem.cpp)
- [common/filesystem.h](common/filesystem.h)
- [common/parsingdata.h](common/parsingdata.h)
- [common/ustring.cpp](common/ustring.cpp)
- [common/ustring.h](common/ustring.h)
- [common/utility.cpp](common/utility.cpp)
- [common/utility.h](common/utility.h)

</details>



## Overview

This page documents the cross-platform architecture and design considerations for UEFITool. UEFITool is designed to run consistently across multiple operating systems including Windows, macOS, Linux, and FreeBSD. This document covers the abstractions, tools, and patterns used to achieve platform independence, including filesystem operations, string handling, build systems, and binary compatibility.

## Platform Support Matrix

UEFITool officially supports the following platforms:

| Platform | Architecture | Qt Version | Build System | Status |
|----------|--------------|------------|--------------|--------|
| Windows | x86 (32-bit) | Static Qt 5.6.3 | CMake | Supported |
| Windows | x64 (64-bit) | Static Qt 6.5.0 | CMake | Supported |
| macOS | Universal (x86_64/ARM64) | Static Qt 6.5.0 | CMake | Supported |
| Linux | x64 | Shared Qt 6 | CMake, Meson | Supported |
| FreeBSD | x64 | Shared Qt 6 | CMake | Supported |

Sources: [.github/workflows/main.yml:12-141](), [README.md:44-47]()

## Core Cross-Platform Abstraction Layers

UEFITool implements several key abstraction layers to ensure consistent behavior across different operating systems.

```mermaid
graph TD
    subgraph "Cross-Platform Abstraction Layers"
        A["UString Abstraction"] --> C["Platform-Independent Code"]
        B["Filesystem Abstraction"] --> C
        D["UByteArray Abstraction"] --> C
        E["Build System Abstraction"] --> C
    end

    subgraph "Platform-Specific Implementations"
        C --> F["Windows Implementation"]
        C --> G["Unix/Linux/macOS Implementation"]
        C --> H["FreeBSD Implementation"]
    end

    subgraph "Applications"
        F --> I["UEFITool GUI"]
        F --> J["UEFIExtract"]
        F --> K["UEFIFind"]
        G --> I
        G --> J
        G --> K
        H --> I
        H --> J
        H --> K
    end
```

Sources: [common/filesystem.cpp:13-113](), [common/ustring.h:13-38](), [common/utility.h:14-80]()

### String Handling (UString)

UEFITool implements a platform-independent string class called `UString` that conditionally uses either Qt's `QString` (when building with Qt) or a custom Bstrlib implementation (for command-line tools that don't require Qt).

```mermaid
graph LR
    subgraph "UString Abstraction"
        A["UString Definition"] --> B{"Qt Available?"}
        B -->|"Yes"| C["Use QString"]
        B -->|"No"| D["Use Bstrlib CBString"]
    end

    subgraph "String Utility Functions"
        E["usprintf()"] -.-> C
        E -.-> D
        F["urepeated()"] -.-> C
        F -.-> D
        G["uFromUcs2()"] -.-> C
        G -.-> D
    end
```

The `UString` abstraction provides consistent cross-platform string operations including:

- Formatted string creation with `usprintf()`
- Character repetition with `urepeated()`
- Conversion from UCS-2 encoding with `uFromUcs2()`
- Safe string manipulation regardless of platform

Sources: [common/ustring.h:13-38](), [common/ustring.cpp:13-123]()

### Filesystem Operations

To handle filesystem operations consistently across platforms, UEFITool implements a set of platform-specific functions with identical interfaces:

```mermaid
flowchart TD
    subgraph "Filesystem Operations API"
        A["isExistOnFs()"] 
        B["makeDirectory()"] 
        C["changeDirectory()"] 
        D["removeDirectory()"] 
        E["readFileIntoBuffer()"]
        F["getAbsPath()"]
    end

    subgraph "Platform Detection"
        G{"Windows or MinGW?"}
    end

    G -->|"Yes"| H["Windows Implementation"]
    G -->|"No"| I["Unix Implementation"]

    H --> J["Uses direct.h APIs"]
    I --> K["Uses unistd.h APIs"]

    A & B & C & D & E & F -.-> G
```

This abstraction handles key differences between Windows and Unix-like systems:

- Directory permission models
- Path separators and length limitations
- Directory traversal mechanisms
- Error handling modes

Sources: [common/filesystem.h:13-27](), [common/filesystem.cpp:13-113]()

## Platform-Specific Implementations

### Windows-Specific Considerations

Windows support requires special handling for:

1. **Path length limitations**: Windows has a traditional `MAX_PATH` limitation of 260 characters, which is addressed via a manifest file in UEFIExtract:

```
<asmv3:windowsSettings xmlns:ws2="http://schemas.microsoft.com/SMI/2016/WindowsSettings">
    <ws2:longPathAware>true</ws2:longPathAware>
</asmv3:windowsSettings>
```

2. **Directory handling**: Windows uses different functions for filesystem operations and doesn't allow removing the current working directory

```cpp
// Windows implementation for directory removal includes a special case
bool removeDirectory(const UString & dir) {
    int r = _rmdir(dir.toLocal8Bit());
    // Hack: unlike *nix, Windows does not permit deleting current directories
    if (r < 0 && errno == EACCES && changeDirectory(dir + UString("/../"))) {
        return (_rmdir(dir.toLocal8Bit()) == 0);
    }
    return (r == 0);
}
```

3. **File path formatting**: Windows uses backslashes as path separators and has drive letters

4. **Binary building**: Windows builds use either MSVC or MinGW, with slightly different build settings

Sources: [common/filesystem.cpp:36-74](), [UEFIExtract/uefiextract.manifest:1-8](), [.github/workflows/main.yml:143-272]()

### Unix/Linux/macOS Considerations

Unix-like systems (Linux, macOS, BSD) share common filesystem APIs but have some differences:

1. **Permissions**: Directory creation uses `ACCESSPERMS` for proper permission settings:

```cpp
bool makeDirectory(const UString & dir) {
    return (mkdir(dir.toLocal8Bit(), ACCESSPERMS) == 0);
}
```

2. **Path handling**: Unix systems use a standardized path resolution approach:

```cpp
UString getAbsPath(const UString & path) {
    char * abs = realpath(path.toLocal8Bit(), nullptr);
    // Last is a non-standard extension for non-existent files
    UString new_path;
    if (abs)
        new_path = UString(abs);
    else
        new_path = path;
    free(abs);
    return new_path;
}
```

3. **Architecture support**: macOS builds target universal binaries (Intel x86_64 and Apple Silicon ARM64)

Sources: [common/filesystem.cpp:75-113](), [.github/workflows/main.yml:12-62]()

## Build System Configuration

UEFITool supports multiple build systems to ensure compatibility across different platforms and development environments.

```mermaid
flowchart TD
    subgraph "Build Systems"
        A["CMake"] -->|"Primary"| B["Generate Platform-specific Build Files"]
        C["Meson"] -->|"Alternative"| B
    end

    subgraph "Platform-Specific Tools"
        B --> D["Windows (MSBuild/MSVC)"]
        B --> E["Windows (MinGW)"]
        B --> F["Linux/FreeBSD (Make)"]
        B --> G["macOS (Xcode/Make)"]
    end

    subgraph "CI/CD Pipeline"
        H["GitHub Actions"] --> I["Matrix Build"]
        I --> J["OS: Windows, macOS, Linux, FreeBSD"]
        I --> K["Architecture: x86, x64, ARM64"]
        I --> L["Compiler: MSVC, GCC, Clang"]
    end
```

Sources: [.github/workflows/main.yml:1-400](), [CMakeLists.txt:1-8](), [README.md:44-47]()

### CMake Configuration

CMake is the primary build system and supports all target platforms. Key CMake considerations include:

1. **Qt detection**: CMake automatically detects and configures Qt dependencies
2. **Conditional compilation**: Platform-specific code is selectively compiled based on detected OS
3. **Installation paths**: Different defaults for each operating system
4. **Compiler flags**: Platform-specific optimization and warning flags

### CI/CD Pipeline

The CI/CD pipeline uses GitHub Actions to ensure cross-platform compatibility by:

1. Building on all supported platforms (Windows, macOS, Linux, FreeBSD)
2. Testing with multiple compilers (MSVC, GCC, Clang)
3. Verifying both 32-bit and 64-bit builds
4. Testing alternative build configurations (Meson, MinGW)
5. Creating platform-specific packages

Sources: [.github/workflows/main.yml:10-333]()

## Binary Data Handling and Endianness

UEFITool handles binary data consistently across different processor architectures, particularly regarding endianness issues.

```mermaid
flowchart TD
    subgraph "Binary Data Handling"
        A["readUnaligned()"] -->|"Safe dereferencing of misaligned pointers"| B["Cross-Platform Memory Access"]
        C["UByteArray Abstraction"] --> B
    end

    subgraph "Endianness Handling"
        D["Platform-neutral data structures"] --> E["Explicit data conversion"]
        F["UEFI standards compliance"] --> E
    end

    B --> G["Consistent binary operations"]
    E --> G
```

Key techniques used to ensure consistent binary handling:

1. **Safe pointer access**: The `readUnaligned()` template function ensures safe access to potentially misaligned data:

```cpp
template <typename T>
inline T readUnaligned(const T *v) {
    T tmp = {};
    memcpy(reinterpret_cast<void*>(&tmp), reinterpret_cast<const void*>(v), sizeof(T));
    return tmp;
}
```

2. **Platform-independent types**: Using fixed-size types (`UINT8`, `UINT16`, `UINT32`, etc.) rather than platform-dependent types

3. **Explicit byte handling**: Handling byte order explicitly when reading binary structures

Sources: [common/utility.h:72-78](), [common/basetypes.h:90-102]()

## Cross-Platform File Naming

UEFITool handles file naming differences between platforms through a dedicated `fixFileName()` function that ensures filenames work consistently:

```cpp
void fixFileName(UString &name, bool replaceSpaces)
{
    // Replace some symbols with underscores for compatibility
    const char table[] = {
        '/', // Banned in *nix and Windows
        '<', '>', ':', '\"', '\\', '|', '?', '*', // Banned in Windows
    };
    // ... implementation details ...
}
```

This function:
1. Replaces characters that are problematic on Windows or Unix systems
2. Handles ASCII control characters that cause issues on different platforms
3. Optionally replaces spaces with underscores for better cross-platform compatibility

Sources: [common/utility.cpp:117-145]()

## Best Practices for Cross-Platform Development

When extending UEFITool, follow these practices to maintain cross-platform compatibility:

1. **Use abstraction layers**: Always use the provided cross-platform abstractions rather than direct OS APIs
2. **Test on all platforms**: Verify changes on all supported platforms before submitting
3. **Avoid platform-specific assumptions**: Don't assume file path formats, line endings, or default encodings
4. **Use conditional compilation sparingly**: When platform-specific code is necessary, clearly isolate it using preprocessor directives
5. **Favor Qt's cross-platform utilities**: When available, prefer Qt's built-in cross-platform functions

## Troubleshooting Common Cross-Platform Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| File paths not working on Windows | Forward slashes or invalid characters | Use the `fixFileName()` function |
| Build fails on specific platform | Missing dependencies or platform-specific code | Check platform-specific build requirements |
| Long paths on Windows | MAX_PATH limitation | Enable long path support via manifest |
| Endianness issues | Direct binary structure access | Use `readUnaligned()` and explicit byte conversion |
| String encoding problems | Different default encodings | Use `UString` consistently |