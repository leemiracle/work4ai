<!-- source: DeepWiki mcp.deepwiki.com · repo solemnwarning/rehex · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.hpp](src/App.hpp)
- [src/AppMain.cpp](src/AppMain.cpp)
- [src/AppTestable.cpp](src/AppTestable.cpp)
- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [src/SafeWindowPointer.hpp](src/SafeWindowPointer.hpp)
- [src/SharedDocumentPointer.hpp](src/SharedDocumentPointer.hpp)
- [src/Tab.cpp](src/Tab.cpp)
- [src/Tab.hpp](src/Tab.hpp)
- [src/buffer.cpp](src/buffer.cpp)
- [src/buffer.hpp](src/buffer.hpp)
- [src/document.cpp](src/document.cpp)
- [src/document.hpp](src/document.hpp)
- [src/mainwindow.cpp](src/mainwindow.cpp)
- [src/mainwindow.hpp](src/mainwindow.hpp)
- [src/shared_mutex.hpp](src/shared_mutex.hpp)
- [tests/BufferTest1.cpp](tests/BufferTest1.cpp)
- [tests/BufferTest2.cpp](tests/BufferTest2.cpp)
- [tests/BufferTest3.cpp](tests/BufferTest3.cpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/Document.cpp](tests/Document.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)
- [tests/main.cpp](tests/main.cpp)

</details>



This document explains the high-level design of REHex (Reverse Engineers' Hex Editor) and how its core components interact to provide a powerful and flexible hex editing experience. For information about specific subsystems, see the related pages in the wiki, such as [Document System](#2.1), [Buffer Management](#2.2), and [User Interface](#3).

## Overview and Design Philosophy

REHex follows a layered architecture with clear separation between data management and presentation. The core components enable a feature-rich hex editor with robust undo/redo, custom data visualization, and extensibility through plugins.

```mermaid
graph TD
    subgraph "Application Layer"
        App["App"]
        MainWindow["MainWindow"]
    end
    
    subgraph "Document Layer"
        Document["Document"]
        Buffer["Buffer"]
        SharedDocPtr["SharedDocumentPointer"]
    end
    
    subgraph "Presentation Layer"
        DocumentCtrl["DocumentCtrl"]
        Tab["Tab"]
        ToolDock["ToolDock"]
        Region["Display Regions"]
    end
    
    App --> MainWindow
    MainWindow --> Tab
    Tab --> Document
    Tab --> DocumentCtrl
    Document --> Buffer
    DocumentCtrl --> Document
    SharedDocPtr --> Document
    Tab --> ToolDock
    DocumentCtrl --> Region
```

Sources: [src/App.hpp:17-26](), [src/document.hpp:17-59](), [src/DocumentCtrl.hpp:17-50](), [src/Tab.hpp:17-62](), [src/buffer.hpp:17-49](), [src/mainwindow.hpp:17-38]()

## Core Component Relationships

### Document and Buffer System

The Document class is the central component for managing file data and metadata. It provides an abstraction around file data through the Buffer class and maintains all metadata associated with that data.

```mermaid
classDiagram
    class Document {
        -Buffer* buffer
        -BitRangeTree~Comment~ comments
        -BitRangeMap~int~ highlights
        -BitRangeMap~TypeInfo~ types
        -ByteRangeMap~off_t~ mappings
        -list~Transaction~ undo_stack
        -list~Transaction~ redo_stack
        +read_data(BitOffset, off_t)
        +overwrite_data(BitOffset, void*, off_t)
        +insert_data(off_t, void*, off_t)
        +erase_data(off_t, off_t)
        +set_comment(BitOffset, BitOffset, Comment)
        +set_highlight(BitOffset, BitOffset, int)
        +set_data_type(BitOffset, BitOffset, string)
        +undo()
        +redo()
    }
    
    class Buffer {
        -vector~Block~ blocks
        -Block* _block_by_virt_offset(off_t)
        +read_data(BitOffset, off_t)
        +read_bits(BitOffset, size_t)
        +overwrite_data(BitOffset, const void*, off_t)
        +insert_data(off_t, const void*, off_t)
        +erase_data(off_t, off_t)
        +write_inplace()
        +write_inplace(string)
    }
    
    Document --> Buffer : "owns"
```

Sources: [src/document.hpp:58-138](), [src/document.cpp:58-72](), [src/buffer.hpp:48-60](), [src/buffer.cpp:51-84]()

The Document class is responsible for:
- Managing file data through Buffer
- Tracking metadata (comments, highlights, data types)
- Implementing undo/redo functionality
- Maintaining cursor state and position
- Handling file I/O operations
- Emitting events when changes occur

The Buffer class handles:
- Paged access to file data (loading only needed portions)
- Efficient memory management for large files
- File I/O operations
- Change detection for external file modifications

Document methods such as `overwrite_data()`, `insert_data()`, and `erase_data()` orchestrate changes to both the data and metadata, ensuring consistency and supporting undo/redo capabilities.

Sources: [src/document.cpp:381-458](), [src/document.cpp:529-641](), [src/buffer.cpp:419-601]()

### SharedDocumentPointer and Reference Management

REHex uses reference counting through the `SharedDocumentPointer` class to manage Document instances. This allows multiple components to share access to the same document while ensuring proper cleanup.

```mermaid
classDiagram
    class SharedDocumentPointer {
        -Document* doc
        -unsigned int* ref_count
        +operator->()
        +auto_cleanup_bind()
        +static make()
        +static make(string)
    }
    
    SharedDocumentPointer --> Document : "references"
    Tab --> SharedDocumentPointer : "uses"
    DocumentCtrl --> SharedDocumentPointer : "uses"
```

Sources: [src/SharedDocumentPointer.hpp:1-9](), [src/Tab.cpp:67-74](), [src/DocumentCtrl.cpp:79-91]()

### Presentation Layer

The presentation layer consists of several key components:

1. **DocumentCtrl**: The visual editor component that renders document content and handles user interaction
2. **Tab**: Contains a document and associated UI elements
3. **MainWindow**: The application's main frame that manages tabs and menus
4. **Regions**: Different types of display regions within DocumentCtrl

```mermaid
classDiagram
    class DocumentCtrl {
        -SharedDocumentPointer doc
        -vector~Region*~ regions
        -vector~GenericDataRegion*~ data_regions
        -BitOffset cpos_off
        -bool insert_mode
        +draw()
        +set_cursor_position()
        +set_selection_raw()
        +get_bytes_per_line()
        +get_show_ascii()
    }
    
    class Region {
        #int64_t y_offset
        #int64_t y_lines
        #int indent_depth
        +virtual calc_width()
        +virtual calc_height()
        +virtual draw()
    }
    
    class GenericDataRegion {
        +const BitOffset d_offset
        +const BitOffset d_length
        +virtual offset_at_xy()
        +virtual cursor_left_from()
        +virtual cursor_right_from()
    }
    
    class DataRegion {
        -int offset_text_x
        -int hex_text_x
        -int ascii_text_x
    }
    
    class Tab {
        +SharedDocumentPointer doc
        +DocumentCtrl* doc_ctrl
        -ToolDock* tool_dock
        -InlineCommentMode inline_comment_mode
        -DataMapScrollbar* data_map_scrollbar
        +tool_create()
        +tool_destroy()
        +repopulate_regions()
    }
    
    Region <|-- GenericDataRegion
    GenericDataRegion <|-- DataRegion
    DocumentCtrl --> Region : "contains"
    DocumentCtrl --> GenericDataRegion : "tracks"
    Tab --> DocumentCtrl : "owns"
```

Sources: [src/DocumentCtrl.hpp:50-140](), [src/DocumentCtrl.hpp:169-268](), [src/Tab.hpp:62-112]()

The DocumentCtrl is responsible for:
- Rendering document content (hex, ASCII, and custom views)
- Handling user input (keyboard, mouse)
- Managing cursor and selection
- Delegating rendering to specific region types
- Scrolling and navigation

Each Tab contains:
- A Document (via SharedDocumentPointer)
- A DocumentCtrl for visualizing and editing the document
- Tool panels for additional functionality
- State and settings specific to the document view

Sources: [src/DocumentCtrl.cpp:763-826](), [src/Tab.cpp:118-137]()

## Data Flow and Events

REHex uses an event system to communicate changes between components. This enables loose coupling and flexibility.

```mermaid
sequenceDiagram
    participant User
    participant DocumentCtrl
    participant Document
    participant Buffer
    participant ToolPanels
    
    User->>DocumentCtrl: Edit operation
    DocumentCtrl->>Document: overwrite/insert/erase data
    Document->>Buffer: Modify data
    Document-->>Document: Update metadata
    Document->>Document: Add to undo stack
    Document-->>DocumentCtrl: Emit DATA_OVERWRITE event
    Document-->>ToolPanels: Emit DATA_OVERWRITE event
    DocumentCtrl-->>DocumentCtrl: Update display
    ToolPanels-->>ToolPanels: Update views
```

Main events include:
- **DATA_ERASE**, **DATA_INSERT**, **DATA_OVERWRITE**: Triggered when document data changes
- **CURSOR_UPDATE**: When cursor position or state changes
- **EV_SELECTION_CHANGED**: When selection changes
- **EV_COMMENT_MODIFIED**, **EV_HIGHLIGHTS_CHANGED**, **EV_TYPES_CHANGED**: When metadata changes
- **EV_UNDO_UPDATE**, **EV_BECAME_DIRTY**, **EV_BECAME_CLEAN**: Document state changes

Sources: [src/document.hpp:40-51](), [src/document.cpp:46-56](), [src/DocumentCtrl.cpp:241-245]()

## Transaction System and Undo/Redo

Document changes are managed through a transaction system that enables robust undo/redo functionality:

```mermaid
classDiagram
    class Document {
        -list~Transaction~ undo_stack
        -list~Transaction~ redo_stack
        -transact_step(TransOpFunc, string)
        -_op_overwrite_undo()
        -_op_overwrite_redo()
        -_op_insert_undo()
        -_op_insert_redo()
        +undo()
        +redo()
    }
    
    class Transaction {
        +const string desc
        +bool complete
        +list~TransOpFunc~ ops
        +BitOffset old_cpos_off
        +CursorState old_cursor_state
        +BitRangeTree~Comment~ old_comments
        +BitRangeMap~int~ old_highlights
    }
    
    class TransOpFunc {
        +const function~TransOpFunc()~ func
        +operator()()
    }
    
    class ScopedTransaction {
        -Document* doc
        -bool committed
        +commit()
    }
    
    Document --> Transaction : "maintains"
    Transaction --> TransOpFunc : "contains"
    ScopedTransaction --> Document : "uses"
```

When changes are made to a document:
1. A transaction is created with a description
2. The operation is performed
3. An undo function is created and stored
4. The transaction is committed

When undoing:
1. The most recent transaction is retrieved
2. Its operations are reversed
3. Redo functions are stored

Sources: [src/document.hpp:338-378](), [src/document.cpp:422-719]()

## Region System for Display

The DocumentCtrl uses a region system to display different types of content:

```mermaid
graph TD
    subgraph "Region Hierarchy"
        Region["Region<br>(Abstract Base)"]
        GenericDataRegion["GenericDataRegion<br>(Abstract)"]
        DataRegion["DataRegion<br>(Standard Hex View)"]
        DisassemblyRegion["DisassemblyRegion"]
        CommentRegion["CommentRegion"]
        FixedSizeValueRegion["FixedSizeValueRegion"]
        TypeRegions["Type-Specific Regions<br>(Integer, Float, etc.)"]
    end
    
    Region --> GenericDataRegion
    GenericDataRegion --> DataRegion
    GenericDataRegion --> DisassemblyRegion
    GenericDataRegion --> FixedSizeValueRegion
    Region --> CommentRegion
    FixedSizeValueRegion --> TypeRegions
```

The region system allows:
- Different visualization styles for different data types
- Custom rendering of comments and annotations
- Specialized views like disassembly
- User interaction specific to each region type

Sources: [src/DocumentCtrl.hpp:66-325](), [src/DisassemblyRegion.hpp:1-19](), [src/BasicDataTypes.hpp:37-54]()

## Tool System

REHex uses a tool system to provide additional functionality through dockable panels:

```mermaid
classDiagram
    class ToolDock {
        -wxMultiSplitter* splitter
        -vector~ToolPanel*~ panels
        +AddMainPanel()
        +CreateTool()
        +DestroyTool()
    }
    
    class ToolPanel {
        #DocumentCtrl* doc_ctrl
        #SharedDocumentPointer doc
        +virtual OnDataModified()
        +virtual SaveState()
        +virtual LoadState()
    }
    
    class ToolPanelRegistry {
        +static register_tool_panel()
        +static begin()
        +static end()
    }
    
    class Tab {
        -ToolDock* tool_dock
    }
    
    Tab --> ToolDock : "owns"
    ToolDock --> ToolPanel : "manages"
    ToolPanelRegistry --> ToolPanel : "registers"
```

Tools provide specialized functionality such as:
- Binary disassembly
- Comments tree
- Data type inspection
- Search functionality
- Visualization tools

Sources: [src/Tab.hpp:40-41](), [src/Tab.cpp:85-85]()

## Application Initialization and Startup Flow

```mermaid
sequenceDiagram
    participant App
    participant MainWindow
    participant Tab
    participant Document
    participant DocumentCtrl
    
    App->>App: OnInit()
    App->>App: Initialize thread_pool
    App->>App: Setup config
    App->>MainWindow: Create
    MainWindow->>MainWindow: Setup UI
    MainWindow->>MainWindow: Create menus
    MainWindow->>MainWindow: Setup event handlers
    App->>App: Process command line args
    
    alt Open file specified
        App->>MainWindow: open_file()
        MainWindow->>Document: Create from file
        MainWindow->>Tab: Create with Document
        MainWindow->>Tab: Add to notebook
    else New file
        App->>MainWindow: new_file()
        MainWindow->>Document: Create empty
        MainWindow->>Tab: Create with Document
        MainWindow->>Tab: Add to notebook
    end
    
    Tab->>DocumentCtrl: Create
    Tab->>Tab: repopulate_regions()
    Tab->>Tab: init_default_tools()
```

Sources: [src/AppMain.cpp:46-346](), [src/mainwindow.cpp:262-643](), [src/Tab.cpp:67-206]()

## Integration Points for Extension

REHex provides several integration points for extensions:

1. **Plugin Systems**: Support for Lua plugins
2. **Tool Panel System**: Custom dockable panels
3. **Data Type System**: Custom data type visualization
4. **Binary Templates**: Automated file structure parsing

These systems allow for extensive customization without modifying the core codebase.

Sources: [src/mainwindow.hpp:173-201](), [src/mainwindow.cpp:412-418]()

## Component Lifecycle Management

REHex carefully manages component lifecycles to prevent memory leaks and invalid references:

1. **SharedDocumentPointer**: Reference counting for documents
2. **Event Bindings**: Auto-cleanup bindings for event handlers
3. **Region Management**: DocumentCtrl owns and deletes regions
4. **Tool Panel Management**: ToolDock handles tool panel lifecycles

Sources: [src/SharedDocumentPointer.hpp:1-9](), [src/DocumentCtrl.cpp:164-177](), [src/Tab.cpp:96-105]()

## Thread Model

REHex uses a hybrid threading model:

1. **Main Thread**: Handles UI and document modifications
2. **Thread Pool**: Used for background processing like search, disassembly, and data visualization
3. **File I/O**: Buffer operations may occur in background threads

The thread pool and synchronized access patterns allow REHex to remain responsive even when working with large files or performing complex operations.

Sources: [src/AppMain.cpp:64](), [src/DocumentCtrl.cpp:938-947]()

## Summary

The core architecture of REHex provides a solid foundation for a powerful hex editor with:

1. Clear separation between data (Document/Buffer) and presentation (DocumentCtrl/Regions)
2. Robust transaction system for reliable undo/redo
3. Flexible event system for component communication
4. Extensible design with multiple integration points
5. Efficient memory management for handling large files

This architecture enables REHex to provide a comprehensive hex editing experience tailored for reverse engineers while maintaining performance and extensibility.

---

