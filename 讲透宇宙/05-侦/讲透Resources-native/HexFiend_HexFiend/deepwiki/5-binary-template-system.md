<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 5 Binary Template System · fetched 2026-11-16 -->

# Binary Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Hex Fiend Tests/HFTclTemplateControllerTests.swift](Hex Fiend Tests/HFTclTemplateControllerTests.swift)
- [Hex Fiend Tests/Hex_Fiend_Tests-Bridging-Header.h](Hex Fiend Tests/Hex_Fiend_Tests-Bridging-Header.h)
- [app/sources/HFBinaryTemplateController.h](app/sources/HFBinaryTemplateController.h)
- [app/sources/HFBinaryTemplateController.m](app/sources/HFBinaryTemplateController.m)
- [app/sources/HFBinaryTemplateRepresenter.h](app/sources/HFBinaryTemplateRepresenter.h)
- [app/sources/HFBinaryTemplateRepresenter.m](app/sources/HFBinaryTemplateRepresenter.m)
- [app/sources/HFTclTemplateController.h](app/sources/HFTclTemplateController.h)
- [app/sources/HFTclTemplateController.m](app/sources/HFTclTemplateController.m)
- [app/sources/HFTemplateController.h](app/sources/HFTemplateController.h)
- [app/sources/HFTemplateController.m](app/sources/HFTemplateController.m)
- [app/sources/HFTemplateNode.h](app/sources/HFTemplateNode.h)
- [app/sources/HFTemplateNode.m](app/sources/HFTemplateNode.m)

</details>



This document describes the Binary Template System in Hex Fiend, which allows users to interpret and visualize binary file formats using template scripts. The system parses binary data according to format definitions and presents it in a hierarchical view.

## Overview

The Binary Template System enables users to make sense of binary data by applying templates that define how to interpret the bytes. It uses TCL (Tool Command Language) scripts to specify the structure of binary files, allowing for dynamic analysis and visualization of complex file formats.

Key capabilities include:
- Interpreting various data types (integers, floats, strings, etc.)
- Supporting both big and little endian byte ordering
- Creating hierarchical representations of file structures
- Navigating through complex file formats
- Visualizing and selecting binary data based on its logical structure

```mermaid
flowchart TD
    subgraph "User Interaction"
        User["User"]
    end
    
    subgraph "Template System"
        TemplateSelector["Template Selector"]
        TCLTemplates["TCL Template Scripts"]
        TemplateController["Template Controller"]
        TemplateView["Template View/Outline"]
    end
    
    subgraph "Binary Data"
        HexEditor["Hex Editor View"]
        ByteArray["Binary Data"]
    end
    
    User --> TemplateSelector
    TemplateSelector --> TCLTemplates
    TCLTemplates --> TemplateController
    TemplateController --> TemplateView
    ByteArray --> TemplateController
    TemplateView --> HexEditor
    User --> HexEditor
```

Sources: 
- [app/sources/HFTclTemplateController.m]()
- [app/sources/HFBinaryTemplateController.m]()
- [app/sources/HFTemplateController.m]()

## System Architecture

The Binary Template System follows a layered architecture with distinct components for template evaluation, data representation, and UI integration.

```mermaid
flowchart TD
    subgraph "Core Template Classes"
        HFTemplateController["HFTemplateController\n(Base Template Class)"]
        HFTclTemplateController["HFTclTemplateController\n(TCL Script Evaluation)"]
        HFTemplateNode["HFTemplateNode\n(Template Tree Structure)"]
    end

    subgraph "UI Components"
        HFBinaryTemplateController["HFBinaryTemplateController\n(UI Controller)"]
        HFBinaryTemplateRepresenter["HFBinaryTemplateRepresenter\n(UI Integration)"]
        OutlineView["NSOutlineView\n(Template Display)"]
    end

    subgraph "Data Sources"
        TCLScripts["TCL Template Scripts"]
        HFController["HFController\n(Data Access)"]
        HFByteArray["HFByteArray\n(Binary Data)"]
    end

    HFTemplateController --> HFTclTemplateController
    HFTclTemplateController -- "Creates" --> HFTemplateNode
    TCLScripts -- "Evaluated by" --> HFTclTemplateController
    HFController -- "Provides data to" --> HFTclTemplateController
    HFByteArray -- "Accessed by" --> HFTclTemplateController
    HFBinaryTemplateRepresenter -- "Creates" --> HFBinaryTemplateController
    HFBinaryTemplateController -- "Uses" --> HFTclTemplateController
    HFBinaryTemplateController -- "Manages" --> OutlineView
    HFTemplateNode -- "Displayed in" --> OutlineView
```

### Key Components

1. **HFTemplateController**: Base class that provides the foundation for template processing
2. **HFTclTemplateController**: Evaluates TCL scripts and converts commands into data reading operations
3. **HFTemplateNode**: Represents a node in the template hierarchy (value, group, or section)
4. **HFBinaryTemplateController**: Manages template selection, execution, and display in the UI
5. **HFBinaryTemplateRepresenter**: Integrates the template system into the main Hex Fiend interface

Sources:
- [app/sources/HFTemplateController.h:14-24]()
- [app/sources/HFTclTemplateController.h:13-15]()
- [app/sources/HFBinaryTemplateController.h:15-26]()
- [app/sources/HFBinaryTemplateRepresenter.h:13-18]()

## Template Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant HFBinaryTemplateRepresenter as Representer
    participant HFBinaryTemplateController as UIController
    participant HFTclTemplateController as TclController
    participant HFByteArray as ByteArray
    participant HFTemplateNode as TemplateNode

    User->>Representer: Select template
    Representer->>UIController: rerunTemplateWithController
    UIController->>TclController: evaluateScript:forController:error:
    TclController->>ByteArray: Read bytes
    TclController->>TclController: Execute TCL commands
    TclController->>TemplateNode: Create node hierarchy
    TclController->>UIController: Return root node
    UIController->>UIController: Update outline view
    UIController->>Representer: Update display
    Representer->>User: Display interpreted data
```

Sources:
- [app/sources/HFBinaryTemplateController.m:344-375]()
- [app/sources/HFTclTemplateController.m:222-242]()
- [app/sources/HFTemplateController.m:37-56]()

## Template Components

### Template Nodes

The system builds a hierarchical representation of the binary data using `HFTemplateNode` objects. Each node represents either a single data element or a group of related elements.

```mermaid
classDiagram
    class HFTemplateNode {
        +label: NSString
        +value: NSString
        +isGroup: BOOL
        +parent: HFTemplateNode
        +children: NSMutableArray
        +range: HFRange
        +initWithLabel(label, value)
        +initGroupWithLabel(label, parent)
    }
```

Node types:
- **Value nodes**: Represent individual data elements (integers, strings, etc.)
- **Group nodes**: Contain child nodes, used for logical grouping
- **Section nodes**: Special group nodes with a label, representing file sections

Sources:
- [app/sources/HFTemplateNode.h:13-28]()
- [app/sources/HFTemplateNode.m:19-41]()

### Template Controller

The `HFTemplateController` class provides the foundation for template processing:

```mermaid
classDiagram
    class HFTemplateController {
        +anchor: NSUInteger
        +position: unsigned long long
        +endian: HFEndian
        +evaluateScript(path, controller, error)
        +readBytes(buffer, size)
        +readUInt32(result, label, asHex)
        +readInt16(value, label)
        +beginSectionWithLabel(label, collapsed)
        +endSection(error)
    }
```

This class includes methods for:
- Reading various data types (integers, floats, strings)
- Managing endianness (big/little)
- Creating and managing sections
- Handling position and navigation within the file

Sources:
- [app/sources/HFTemplateController.h:15-95]()
- [app/sources/HFTemplateController.m:29-752]()

## TCL Template System

The Binary Template System uses TCL (Tool Command Language) as its scripting language. The `HFTclTemplateController` class evaluates TCL scripts and maps TCL commands to data reading operations.

### Command Registration

The template system registers a variety of commands with the TCL interpreter:

```mermaid
flowchart LR
    TCLInterpreter["TCL Interpreter"]
    
    subgraph "Data Type Commands"
        UInt8["uint8/byte"]
        Int8["int8"]
        UInt16["uint16"]
        Int16["int16"]
        UInt32["uint32"]
        Int32["int32"]
        UInt64["uint64"]
        Int64["int64"]
        Float["float"]
        Double["double"]
    end
    
    subgraph "String Commands"
        Bytes["bytes"]
        Hex["hex"]
        ASCII["ascii"]
        UTF16["utf16"]
        Str["str"]
        CStr["cstr"]
    end
    
    subgraph "Structure Commands"
        Section["section"]
        EndSection["endsection"]
        SectionName["sectionname"]
        SectionValue["sectionvalue"]
    end
    
    subgraph "Navigation Commands"
        Move["move"]
        Goto["goto"]
        Pos["pos"]
        Len["len"]
        End["end"]
    end
    
    TCLInterpreter --> UInt8
    TCLInterpreter --> Int8
    TCLInterpreter --> UInt16
    TCLInterpreter --> Int16
    TCLInterpreter --> UInt32
    TCLInterpreter --> Int32
    TCLInterpreter --> UInt64
    TCLInterpreter --> Int64
    TCLInterpreter --> Float
    TCLInterpreter --> Double
    
    TCLInterpreter --> Bytes
    TCLInterpreter --> Hex
    TCLInterpreter --> ASCII
    TCLInterpreter --> UTF16
    TCLInterpreter --> Str
    TCLInterpreter --> CStr
    
    TCLInterpreter --> Section
    TCLInterpreter --> EndSection
    TCLInterpreter --> SectionName
    TCLInterpreter --> SectionValue
    
    TCLInterpreter --> Move
    TCLInterpreter --> Goto
    TCLInterpreter --> Pos
    TCLInterpreter --> Len
    TCLInterpreter --> End
```

Sources:
- [app/sources/HFTclTemplateController.m:25-72]()
- [app/sources/HFTclTemplateController.m:147-202]()

### Available Commands

#### Basic Data Types

| Command | Description | Size (bytes) |
|---------|-------------|--------------|
| `uint8` / `byte` | Unsigned 8-bit integer | 1 |
| `int8` | Signed 8-bit integer | 1 |
| `uint16` | Unsigned 16-bit integer | 2 |
| `int16` | Signed 16-bit integer | 2 |
| `uint24` | Unsigned 24-bit integer | 3 |
| `uint32` | Unsigned 32-bit integer | 4 |
| `int32` | Signed 32-bit integer | 4 |
| `uint64` | Unsigned 64-bit integer | 8 |
| `int64` | Signed 64-bit integer | 8 |
| `float` | 32-bit floating point | 4 |
| `double` | 64-bit floating point | 8 |

#### Special Data Types

| Command | Description |
|---------|-------------|
| `macdate` | Mac OS date (seconds since January 1, 1904) |
| `fatdate` | FAT filesystem date |
| `fattime` | FAT filesystem time |
| `unixtime32` | Unix timestamp (32-bit) |
| `unixtime64` | Unix timestamp (64-bit) |
| `uuid` | UUID (16 bytes) |
| `uleb128` | ULEB128 (variable-length encoding for unsigned integers) |
| `sleb128` | SLEB128 (variable-length encoding for signed integers) |

#### String Commands

| Command | Description |
|---------|-------------|
| `bytes` | Read raw bytes |
| `hex` | Read bytes and display as hex values |
| `ascii` | Read ASCII string |
| `utf16` | Read UTF-16 string |
| `str` | Read string with specified encoding |
| `cstr` | Read null-terminated string |

#### Structure Commands

| Command | Description |
|---------|-------------|
| `section` | Begin a new section/group |
| `endsection` | End the current section |
| `sectionname` | Set the name of the current section |
| `sectionvalue` | Set the value of the current section |
| `sectioncollapse` | Mark the section to be initially collapsed |

#### Navigation and Control

| Command | Description |
|---------|-------------|
| `big_endian` | Switch to big-endian mode |
| `little_endian` | Switch to little-endian mode |
| `move` | Move relative to current position |
| `goto` | Go to absolute position |
| `pos` | Get current position |
| `len` | Get remaining length |
| `end` | Check if at end of file |

#### Other Commands

| Command | Description |
|---------|-------------|
| `include` | Include another template file |
| `requires` | Check for specific byte pattern |
| `entry` | Add an entry with custom offset/length |
| `zlib_uncompress` | Decompress zlib-compressed data |
| `uint8_bits` / `uint16_bits` / `uint32_bits` / `uint64_bits` | Extract specific bits from integers |

Sources:
- [app/sources/HFTclTemplateController.m:290-704]()
- [app/sources/HFTclTemplateController.m:709-968]()
- [app/sources/HFTemplateController.m:63-650]()

## Template Example

Here's a simplified example of a TCL template for parsing a basic file header:

```tcl
# Set endianness (big or little)
big_endian

# Read and label a 4-byte signature
bytes 4 "Signature"

# Read and display a 32-bit version number
uint32 "Version"

# Create a section for file metadata
section "Metadata" {
    uint32 "Created Date"
    uint16 "Flags"
    
    # Create a nested section
    section "Dimensions" {
        uint16 "Width"
        uint16 "Height"
    }
}

# Read a null-terminated string
cstr ascii "File Name"
```

When applied to a binary file, this template would create a hierarchical view showing:

```
├── Signature: "ABCD"
├── Version: 1
├── Metadata
│   ├── Created Date: 1577836800
│   ├── Flags: 0x0001
│   └── Dimensions
│       ├── Width: 640
│       └── Height: 480
└── File Name: "example.dat"
```

Sources:
- [app/sources/HFTclTemplateController.m:517-541]()
- [Hex Fiend Tests/HFTclTemplateControllerTests.swift:186-199]()

## UI Integration

The Binary Template System is integrated into the Hex Fiend UI through several components:

### Template Selection

The system provides a dropdown menu to select from available templates:
- User-defined templates from the templates folder
- Built-in templates from the application bundle

```mermaid
flowchart TD
    TemplatesPopUp["Templates Pop-up Menu"]
    UserTemplates["User Templates\n(Application Support/Templates)"]
    BundleTemplates["Bundle Templates\n(Application Resources)"]
    
    TemplatesPopUp --> UserTemplates
    TemplatesPopUp --> BundleTemplates
    UserTemplates --> TemplateSelection["Template Selection"]
    BundleTemplates --> TemplateSelection
    TemplateSelection --> TemplateExecution["Template Execution"]
```

Sources:
- [app/sources/HFBinaryTemplateController.m:206-258]()
- [app/sources/HFBinaryTemplateController.m:260-326]()

### Template Display

Templates are displayed in an outline view that shows the hierarchical structure of the interpreted data:

```mermaid
flowchart TD
    outlineView["NSOutlineView"]
    templateNode["HFTemplateNode Hierarchy"]
    selectionHandling["Selection Handling"]
    colorRange["HFColorRange"]
    
    templateNode --> outlineView
    outlineView --> selectionHandling
    selectionHandling --> colorRange
    colorRange --> ByteHighlighting["Byte Highlighting in Hex View"]
```

The outline view supports:
- Expanding and collapsing sections
- Selecting nodes to highlight corresponding bytes
- Navigation to the corresponding byte offset
- Copying node values

Sources:
- [app/sources/HFBinaryTemplateController.m:376-426]()
- [app/sources/HFBinaryTemplateController.m:474-493]()

### Context Menu Integration

The Binary Template System adds options to the hex editor's context menu:

```mermaid
flowchart TD
    ContextMenu["Context Menu"]
    AnchorTemplate["Anchor Template at Offset"]
    ShowInTemplate["Show in Template"]
    
    ContextMenu --> AnchorTemplate
    ContextMenu --> ShowInTemplate
    AnchorTemplate --> TemplateRerun["Re-run Template at New Anchor"]
    ShowInTemplate --> ScrollToNode["Scroll to Corresponding Node"]
```

These options allow users to:
- Anchor the template at a specific offset
- Find a binary offset in the template structure

Sources:
- [app/sources/HFBinaryTemplateRepresenter.m:48-68]()
- [app/sources/HFBinaryTemplateRepresenter.m:70-76]()
- [app/sources/HFBinaryTemplateController.m:570-597]()

## Template File Management

The system manages template files from multiple sources:

1. **User templates folder**: `~/Library/Application Support/com.ridiculousfish.HexFiend/Templates/`
2. **Bundle templates**: Templates included with the application

The user can:
- Create new templates in the user templates folder
- Open the templates folder through the UI
- Refresh the template list to detect new templates

Sources:
- [app/sources/HFBinaryTemplateController.m:121-123]()
- [app/sources/HFBinaryTemplateController.m:146-158]()
- [app/sources/HFBinaryTemplateController.m:206-211]()

## Template Autodetection

The system includes a template autodetection feature that tries to identify the appropriate template for a file based on:
- File extension
- Magic bytes at the beginning of the file
- Other file metadata

When a file is opened, the system attempts to automatically select the most appropriate template.

Sources:
- [app/sources/HFBinaryTemplateController.m:623-648]()
- [app/sources/HFBinaryTemplateController.m:55-56]()
- [app/sources/HFBinaryTemplateController.m:90-91]()

## Conclusion

The Binary Template System is a powerful feature in Hex Fiend that enables structured analysis of binary files. By using TCL templates, users can define how to interpret and visualize complex binary formats, making it easier to understand and navigate binary data.

The system's flexible architecture allows for a wide variety of file formats to be supported, and its deep integration with the Hex Fiend UI provides a seamless experience for binary file analysis.

---

