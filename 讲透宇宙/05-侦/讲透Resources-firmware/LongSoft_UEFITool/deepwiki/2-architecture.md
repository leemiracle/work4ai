<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 2 Architecture · fetched 2026-11-16 -->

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

