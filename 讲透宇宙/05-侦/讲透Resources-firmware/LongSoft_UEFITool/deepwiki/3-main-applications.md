<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 3 Main Applications · fetched 2026-11-16 -->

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

