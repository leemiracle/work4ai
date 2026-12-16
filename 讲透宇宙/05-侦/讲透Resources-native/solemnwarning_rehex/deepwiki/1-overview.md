<!-- source: DeepWiki mcp.deepwiki.com · repo solemnwarning/rehex · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [COMPILING.md](COMPILING.md)
- [Makefile.msvc](Makefile.msvc)
- [README.md](README.md)
- [help/pages/bt-funcs.tt](help/pages/bt-funcs.tt)
- [msvc/.gitignore](msvc/.gitignore)
- [plugins/binary-template/executor.lua](plugins/binary-template/executor.lua)
- [plugins/binary-template/executor_spec.lua](plugins/binary-template/executor_spec.lua)
- [plugins/binary-template/parser.lua](plugins/binary-template/parser.lua)
- [plugins/binary-template/parser_spec.lua](plugins/binary-template/parser_spec.lua)
- [src/CharacterEncoding.luadoc](src/CharacterEncoding.luadoc)

</details>



REHex (Reverse Engineers' Hex Editor) is a powerful cross-platform hex editor specifically designed for reverse engineering binary files. This document provides a high-level overview of the REHex architecture, key components, and how they interact to provide its comprehensive feature set.

For specific details about installation, see [Installation](#1.1).

## Purpose and Key Features

REHex serves as a specialized tool for analyzing and modifying binary data with features targeted at reverse engineers. Key capabilities include:

- Large file support (1TB+)
- Decoding of integer/floating point value types
- Inline disassembly of machine code
- Highlighting and annotation of data
- Side-by-side file comparison
- Lua scripting and plugins
- Virtual address mapping
- Support for multiple text encodings
- Binary template system for automatic structure annotation
- Bit-level data manipulation
- Visual data analysis tools

Sources: [README.md:1-22](), [CHANGES.txt:1-397]()

## Core Architecture

REHex follows a modular design with several distinct layers working together to provide its functionality.

```mermaid
graph TD
    subgraph "Application Core"
        App["App"]
        MainWindow["MainWindow"]
        DocumentCtrl["DocumentCtrl"]
        Document["Document"]
        Buffer["Buffer"]
    end
    
    subgraph "Tools & UI Systems"
        ToolDock["ToolDock System"]
        ToolPanels["Tool Panels"]
        SearchEngine["Search Engine"]
        DiffSystem["File Comparison"]
    end
    
    subgraph "Extension Mechanisms"
        PluginSystem["Plugin System"]
        LuaPlugins["Lua Plugins"]
        BinaryTemplates["Binary Templates"]
        ThreadPool["Thread Pool"]
    end
    
    App --> MainWindow
    MainWindow --> DocumentCtrl
    DocumentCtrl --> Document
    Document --> Buffer
    
    MainWindow --> ToolDock
    ToolDock --> ToolPanels
    MainWindow --> SearchEngine
    MainWindow --> DiffSystem
    
    App --> PluginSystem
    PluginSystem --> LuaPlugins
    LuaPlugins --> BinaryTemplates
    App --> ThreadPool
```

The REHex architecture consists of several key layers:

1. **Application Core**: The fundamental components that manage the application lifecycle and document handling
2. **Tools & UI Systems**: Interface elements for data visualization and manipulation
3. **Extension Mechanisms**: Systems that provide extensibility through plugins and scripting

At the highest level, the application is managed by the `App` class, which creates and manages one or more `MainWindow` instances. Each window can display multiple document tabs, with each document being rendered by a `DocumentCtrl` component that interfaces with the underlying `Document` and `Buffer` classes.

Sources: [README.md:7-22](), [CHANGES.txt:300-317]()

## Document System

The Document System is the core of REHex's functionality, handling the storage, access, and annotation of binary data.

```mermaid
graph LR
    subgraph "Document System"
        Document["Document"]
        Buffer["Buffer"]
        ByteRangeSet["ByteRangeSet"]
        Metadata["Metadata"]
    end
    
    subgraph "Metadata Types"
        Comments["Comments"]
        Highlights["Highlights"]
        DataTypes["Data Types"]
        VirtualAddresses["Virtual Addresses"]
    end
    
    Buffer --> Document
    Document --> ByteRangeSet
    Document --> Metadata
    
    Metadata --> Comments
    Metadata --> Highlights
    Metadata --> DataTypes
    Metadata --> VirtualAddresses
    
    subgraph "UI Representation"
        DocumentCtrl["DocumentCtrl"]
        Regions["Display Regions"]
    end
    
    Document --> DocumentCtrl
    DocumentCtrl --> Regions
```

The Document System consists of:

- **Buffer**: Manages the actual binary data, providing efficient access even to very large files
- **Document**: Coordinates between the raw data and metadata overlays
- **ByteRangeSet**: Efficiently manages operations on ranges of bytes
- **Metadata**: Stores annotations (comments, highlights, data types) associated with data ranges
- **DocumentCtrl**: Renders the document content with visual indicators for metadata

The Document is the central component that ties together the raw binary data in the Buffer with various metadata overlays. It supports features such as:

- Adding comments and annotations to specific byte ranges
- Applying data type interpretations to view binary data as structured types
- Creating virtual address mappings for working with memory dumps
- Maintaining undo/redo history for document modifications

Sources: [README.md:7-22](), [CHANGES.txt:16-18](), [CHANGES.txt:313-317]()

## Tool Panel System

REHex provides a comprehensive set of specialized tool panels that enhance data analysis capabilities.

```mermaid
graph TD
    subgraph "Tool Management"
        ToolDock["ToolDock"]
        ToolNotebook["ToolNotebooks"]
        ToolFrame["Floating Tool Frames"]
    end
    
    subgraph "Tool Panels"
        ToolPanel["ToolPanel base class"]
        Disassembler["Disassembler"]
        CommentTree["Comment Tree"]
        DecodePanel["Decode Panel"]
        BitmapTool["Bitmap Visualizer"]
        DataHistogram["Data Histogram"]
        BitEditor["Bit Editor"]
        Checksum["Checksum Tool"]
        StringsTool["Strings Tool"]
    end
    
    ToolDock --> ToolNotebook
    ToolDock --> ToolFrame
    
    ToolPanel --> Disassembler
    ToolPanel --> CommentTree
    ToolPanel --> DecodePanel
    ToolPanel --> BitmapTool
    ToolPanel --> DataHistogram
    ToolPanel --> BitEditor
    ToolPanel --> Checksum
    ToolPanel --> StringsTool
    
    ToolNotebook --> ToolPanel
    ToolFrame --> ToolPanel
```

Each tool panel provides specialized functionality:

- **Disassembler**: Shows assembly code for machine instructions
- **Comment Tree**: Hierarchical view of document comments
- **Decode Panel**: Interprets binary data as various data types
- **Bitmap Visualizer**: Renders data as bitmap images
- **Data Histogram**: Shows statistical distribution of byte values
- **Bit Editor**: Allows bit-level manipulation of data
- **Checksum Tool**: Calculates various checksums/hashes
- **Strings Tool**: Identifies and lists ASCII/Unicode strings

The tool panels communicate with the document through a shared document pointer mechanism and can be docked, tabbed, or floated as needed to customize the workspace.

Sources: [CHANGES.txt:63-65](), [CHANGES.txt:85-86](), [CHANGES.txt:214-216](), [CHANGES.txt:65-68]()

## Binary Template System

One of REHex's powerful features is its Binary Template system, which allows automatic annotation and interpretation of binary file structures.

```mermaid
graph TD
    subgraph "Binary Template System"
        BinaryTemplatePlugin["BinaryTemplatePlugin"]
        Parser["Template Parser"]
        Executor["Template Executor"]
        LuaAPI["Lua API"]
    end
    
    subgraph "Template Language Features"
        Structs["Struct Definitions"]
        Functions["Functions"]
        DataTypeDecl["Data Type Declarations"]
        Comments["Comment Generation"]
    end
    
    BinaryTemplatePlugin --> Parser
    BinaryTemplatePlugin --> Executor
    Executor --> LuaAPI
    
    Parser --> Structs
    Parser --> Functions
    Parser --> DataTypeDecl
    Parser --> Comments
    
    subgraph "Document Integration"
        Document["Document"]
        Annotations["Annotations"]
        DataTypes["Data Types"]
    end
    
    BinaryTemplatePlugin --> Document
    Executor --> Annotations
    Executor --> DataTypes
```

The Binary Template system provides:

- A template language similar to C struct definitions
- Automatic parsing and annotation of complex file formats
- Dynamic analysis of file structures
- Support for applying templates at any offset
- Conditional processing based on file content
- Generation of comments and data type annotations

Binary templates help automate the process of analyzing complex binary formats by defining structures and providing semantic interpretations of binary data, significantly speeding up reverse engineering workflows.

Sources: [README.md:19](), [CHANGES.txt:216-217](), [plugins/binary-template/executor.lua:1-1005](), [plugins/binary-template/parser.lua:1-630]()

## Extension Mechanisms

REHex provides several extension mechanisms to customize and extend functionality:

```mermaid
graph TD
    subgraph "Plugin System"
        PluginSystem["Plugin System"]
        PluginLoader["Plugin Loader"]
        LuaPluginLoader["Lua Plugin Loader"]
    end
    
    subgraph "Lua Integration"
        LuaBindings["REHex Lua API"]
        wxBindings["wxWidgets Lua Bindings"]
        PluginAPI["Plugin API"]
        DocumentAPI["Document API"]
        UIHelpers["UI Helper Functions"]
    end
    
    subgraph "Threading Model"
        ThreadPool["Thread Pool"]
        BackgroundTasks["Background Tasks"]
    end
    
    PluginSystem --> PluginLoader
    PluginLoader --> LuaPluginLoader
    
    LuaPluginLoader --> LuaBindings
    LuaPluginLoader --> wxBindings
    LuaBindings --> PluginAPI
    LuaBindings --> DocumentAPI
    LuaBindings --> UIHelpers
    
    PluginSystem --> ThreadPool
    ThreadPool --> BackgroundTasks
```

REHex supports various extension mechanisms:

1. **Lua Plugins**: Custom tools written in Lua that integrate with the editor
2. **Binary Templates**: For interpreting and annotating binary formats
3. **Thread Pool**: For running background tasks without blocking the UI

The Lua scripting support is particularly powerful, allowing users to:
- Create custom tool panels
- Add menu items and commands
- Access and modify document data and metadata
- Process files and generate reports
- Create custom data visualizations
- Automate repetitive tasks

Sources: [README.md:14](), [CHANGES.txt:300-302](), [src/CharacterEncoding.luadoc:1-41]()

## Data Flow

Understanding how data flows through REHex helps visualize the relationships between components:

```mermaid
graph LR
    subgraph "Input Sources"
        Files["Binary Files"]
        ImportedData["Imported Data (HEX, etc.)"]
        UserInput["User Edits"]
    end
    
    subgraph "Core Processing"
        Buffer["Buffer"]
        Document["Document"]
        Search["Search Engine"]
        Diff["Diff Engine"]
    end
    
    subgraph "Analysis & Annotation"
        DataTypes["Data Type Analysis"]
        Comments["Comments"]
        Templates["Binary Templates"]
        Plugins["Lua Plugins"]
    end
    
    subgraph "Visualization"
        HexView["Hex View"]
        TextView["Text View"]
        ToolPanels["Tool Panels"]
    end
    
    Files --> Buffer
    ImportedData --> Buffer
    UserInput --> Document
    
    Buffer --> Document
    Document --> Search
    Document --> Diff
    
    Document --> DataTypes
    Document --> Comments
    Document <--> Templates
    Document <--> Plugins
    
    Document --> HexView
    Document --> TextView
    Document --> ToolPanels
    
    Templates --> Comments
    Templates --> DataTypes
    Plugins --> Comments
    Plugins --> DataTypes
```

The data flow in REHex follows these general patterns:

1. **Input**: Binary data enters the system from files, imports, or user edits
2. **Storage**: The Buffer manages raw data which the Document wraps with metadata
3. **Processing**: Analysis tools (search, diff, templates, plugins) interpret the data
4. **Annotation**: Results from analysis can be stored as metadata (comments, types)
5. **Visualization**: The DocumentCtrl and tool panels present the data and annotations

This architecture allows REHex to maintain separation between the raw data, its interpretation, and the visualization layers, making it flexible for different reverse engineering tasks.

Sources: [README.md:7-22](), [CHANGES.txt:125-128](), [CHANGES.txt:234-238]()

## User Interface Design

The REHex user interface is designed to provide both power and flexibility:

```mermaid
graph TD
    subgraph "Main UI Components"
        MainWindow["MainWindow"]
        DocumentTabs["Document Tabs"]
        Menus["Menu System"]
        StatusBar["Status Bar"]
    end
    
    subgraph "Document View"
        DocumentCtrl["DocumentCtrl"]
        HexView["Hex View"]
        TextView["Text View"]
        OffsetView["Offset Column"]
        InlineComments["Inline Comments"]
    end
    
    subgraph "Tool Areas"
        ToolPanelDocks["Tool Panel Docks"]
        FloatingTools["Floating Tools"]
        ToolTabs["Tool Tabs"]
    end
    
    MainWindow --> DocumentTabs
    MainWindow --> Menus
    MainWindow --> StatusBar
    MainWindow --> ToolPanelDocks
    
    DocumentTabs --> DocumentCtrl
    
    DocumentCtrl --> HexView
    DocumentCtrl --> TextView
    DocumentCtrl --> OffsetView
    DocumentCtrl --> InlineComments
    
    ToolPanelDocks --> ToolTabs
    ToolPanelDocks --> FloatingTools
```

The user interface includes:

- A main window with document tabs for multiple files
- Customizable hex view with adjustable bytes per line
- Text view with support for various encodings
- Dockable and floating tool panels
- Status bar with position and selection information
- A comprehensive menu system
- Inline annotations and comments
- Visual indicators for modified data
- Keyboard shortcuts for common operations

The UI is designed to maximize screen space for the document while providing easy access to tools and maintaining flexibility in workspace organization.

Sources: [CHANGES.txt:31-33](), [CHANGES.txt:35-37](), [CHANGES.txt:179-182](), [CHANGES.txt:303-306]()

---

