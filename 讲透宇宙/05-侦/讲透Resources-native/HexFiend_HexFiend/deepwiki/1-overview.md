<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexFiend_2.xcodeproj/project.pbxproj](HexFiend_2.xcodeproj/project.pbxproj)
- [README.md](README.md)
- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)
- [docs/ProjectsUsingHexFiend.md](docs/ProjectsUsingHexFiend.md)
- [docs/index.html](docs/index.html)
- [framework/sources/HFController.h](framework/sources/HFController.h)
- [framework/sources/HFController.m](framework/sources/HFController.m)
- [framework/sources/HFRepresenterTextView.h](framework/sources/HFRepresenterTextView.h)
- [framework/sources/HFRepresenterTextView.m](framework/sources/HFRepresenterTextView.m)
- [framework/sources/HFTextRepresenter.h](framework/sources/HFTextRepresenter.h)
- [framework/sources/HFTextRepresenter.m](framework/sources/HFTextRepresenter.m)

</details>



This page provides a comprehensive introduction to Hex Fiend, an open-source hex editor for macOS. It covers the high-level architecture, core components, and how they interact to provide Hex Fiend's capabilities. This document serves as a starting point for developers who want to understand the codebase structure or contribute to the project.

For information about the Binary Template System specifically, see [Binary Template System](#5).

Sources: [README.md:1-21](), [docs/index.html:1-227]()

## Architecture Overview

Hex Fiend follows a Model-View-Controller (MVC) architecture pattern with some additional layers to enable its efficiency and flexibility. The architecture is designed to handle large files without loading them entirely into memory.

```mermaid
flowchart TD
    subgraph "Model Layer"
        HFByteArray["HFByteArray"] --- HFByteSlice["HFByteSlice"]
        HFByteArray --- HFFileReference["HFFileReference"]
        HFByteArray --- HFByteRangeAttributeArray["HFByteRangeAttributeArray"]
    end

    subgraph "Controller Layer"
        HFController["HFController"] --- BaseDataDocument["BaseDataDocument"]
    end

    subgraph "Representer Layer (View Controllers)"
        HFRepresenter["HFRepresenter"] --- HFTextRepresenter["HFTextRepresenter"]
        HFTextRepresenter --- HFHexTextRepresenter["HFHexTextRepresenter"]
        HFTextRepresenter --- HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
        HFRepresenter --- HFLineCountingRepresenter["HFLineCountingRepresenter"]
        HFRepresenter --- HFStatusBarRepresenter["HFStatusBarRepresenter"]
        HFRepresenter --- HFBinaryTemplateRepresenter["HFBinaryTemplateRepresenter"]
    end

    subgraph "View Layer"
        HFTextView["HFRepresenterTextView"] --- HFHexTextView["HFRepresenterHexTextView"]
        HFTextView --- HFStringEncodingTextView["HFRepresenterStringEncodingTextView"]
    end

    HFController --- HFByteArray
    HFController --- HFRepresenter
    HFRepresenter --- HFTextView
```

Sources: [framework/sources/HFController.h:1-46](), [framework/sources/HFController.m:1-100](), [framework/sources/HFRepresenterTextView.h:1-154](), [framework/sources/HFTextRepresenter.h:1-46]()

## Core Data Flow

Hex Fiend's key innovation is its ability to handle large files efficiently. This is accomplished through a data flow architecture that minimizes memory usage while providing fast access.

```mermaid
flowchart LR
    subgraph "Input Sources"
        Files["Files"]
        Drives["Disk Drives"]
        ExtAttributes["Extended Attributes"]
        Clipboard["System Pasteboard"]
    end

    subgraph "Data Management"
        FileReference["HFFileReference"]
        ByteSlice["HFByteSlice System"]
        ByteArray["HFByteArray"]
    end

    subgraph "Controller"
        HFController["HFController"]
    end

    subgraph "User Interface"
        Representers["HFRepresenters"]
        DocumentSystem["Document System"]
    end

    Files --> FileReference
    Drives --> FileReference
    ExtAttributes --> FileReference
    FileReference --> ByteSlice
    ByteSlice --> ByteArray
    ByteArray --> HFController
    Clipboard --> HFController
    HFController --> Representers
    Representers --> DocumentSystem
```

Sources: [framework/sources/HFController.m:72-206](), [app/sources/BaseDataDocument.m:1-105]()

## Core Components

### HFController

The `HFController` class acts as the central coordinator in the Hex Fiend architecture. It mediates between the byte array (data model) and the representers (views), maintaining the current state of the editor including selection, display range, and edit mode.

Key responsibilities:
- Manages the byte array and representers
- Handles selection and editing operations
- Provides undo/redo functionality
- Manages property changes and notifies representers

```mermaid
flowchart TD
    subgraph "HFController Key Relationships"
        HFController["HFController"]
        ByteArray["HFByteArray"]
        Representers["Representers Array"]
        Selection["Selected Ranges"]
        Properties["Properties"]
        UndoManager["NSUndoManager"]
    end
    
    HFController --> ByteArray
    HFController --> Representers
    HFController --> Selection
    HFController --> Properties
    HFController --> UndoManager
    
    subgraph "Property Changes"
        PropertyBits["Property Bits"]
        Transactions["Property Transactions"]
    end
    
    HFController --- PropertyBits
    HFController --- Transactions
```

Sources: [framework/sources/HFController.h:89-104](), [framework/sources/HFController.m:72-233]()

### Byte Array System

The byte array system is responsible for efficiently managing binary data, potentially of very large size. 

```mermaid
flowchart TD
    HFByteArray["HFByteArray (Abstract Base)"] --> HFFullMemoryByteArray["HFFullMemoryByteArray"]
    HFByteArray --> HFBTreeByteArray["HFBTreeByteArray"]
    HFByteArray --> HFAttributedByteArray["HFAttributedByteArray"]
    
    HFByteSlice["HFByteSlice (Abstract Base)"] --> HFFullMemoryByteSlice["HFFullMemoryByteSlice"]
    HFByteSlice --> HFFileByteSlice["HFFileByteSlice"]
    HFByteSlice --> HFSharedMemoryByteSlice["HFSharedMemoryByteSlice"]
    
    HFByteArray --- HFByteSlice
    
    HFFileReference["HFFileReference"] --- HFFileByteSlice
```

Key classes:
- `HFByteArray`: Abstract base class for managing collections of bytes
- `HFByteSlice`: Represents a contiguous sequence of bytes
- `HFFileReference`: Handles file operations with efficient memory mapping
- `HFAttributedByteArray`: Extends the byte array with attributes for visual styling

Sources: [framework/sources/HFController.m:68-70]()

### Representer System

Representers act as view controllers, mediating between the `HFController` and the actual UI components. Each representer is responsible for a specific aspect of the UI.

```mermaid
flowchart TD
    subgraph "Representer Hierarchy"
        HFRepresenter["HFRepresenter (Base)"]
        HFTextRepresenter["HFTextRepresenter"]
        OtherRepresenters["Other Representers"]
        
        HFRepresenter --> HFTextRepresenter
        HFRepresenter --> OtherRepresenters
        
        HFTextRepresenter --> HFHexTextRepresenter["HFHexTextRepresenter"]
        HFTextRepresenter --> HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
        HFTextRepresenter --> HFBinaryTextRepresenter["HFBinaryTextRepresenter"]
        
        OtherRepresenters --> HFLineCountingRepresenter["HFLineCountingRepresenter"]
        OtherRepresenters --> HFStatusBarRepresenter["HFStatusBarRepresenter"]
        OtherRepresenters --> HFVerticalScrollerRepresenter["HFVerticalScrollerRepresenter"]
        OtherRepresenters --> HFBinaryTemplateRepresenter["HFBinaryTemplateRepresenter"]
    end
    
    subgraph "Views"
        HFRepresenterTextView["HFRepresenterTextView"]
        SpecificViews["Specific View Classes"]
        
        HFRepresenterTextView --> SpecificViews
    end
    
    HFTextRepresenter --- HFRepresenterTextView
```

Key representers:
- `HFHexTextRepresenter`: Displays data in hexadecimal format
- `HFStringEncodingTextRepresenter`: Displays data as text using a specified encoding
- `HFLineCountingRepresenter`: Shows line numbers/addresses
- `HFStatusBarRepresenter`: Displays status information
- `HFBinaryTemplateRepresenter`: Visualizes binary structure using templates

Sources: [framework/sources/HFTextRepresenter.m:21-144](), [framework/sources/HFRepresenterTextView.m:1-150]()

### Document System

The document system handles file operations and provides the main user interface through NSDocument subclasses.

```mermaid
flowchart TD
    subgraph "Document Classes"
        NSDocument["NSDocument"]
        BaseDataDocument["BaseDataDocument"]
        FileDataDocument["FileDataDocument"]
        DiffDocument["DiffDocument"]
        
        NSDocument --> BaseDataDocument
        BaseDataDocument --> FileDataDocument
        BaseDataDocument --> DiffDocument
    end
    
    subgraph "Document Components"
        Controller["HFController"]
        Representers["HFRepresenters"]
        LayoutRepresenter["HFLayoutRepresenter"]
        OperationViews["Operation Views"]
    end
    
    BaseDataDocument --- Controller
    BaseDataDocument --- Representers
    BaseDataDocument --- LayoutRepresenter
    BaseDataDocument --- OperationViews
```

Key classes:
- `BaseDataDocument`: Base document class handling common functionality
- `FileDataDocument`: Document subclass for regular file editing
- `DiffDocument`: Document subclass for binary diffing between two files

Sources: [app/sources/BaseDataDocument.h:1-136](), [app/sources/BaseDataDocument.m:1-105](), [app/sources/DiffDocument.h:1-49](), [app/sources/DiffDocument.m:1-200]()

## Key Features Implementation

### Large File Handling

Hex Fiend efficiently handles large files through:
1. Lazy loading of file data using memory mapping
2. Representing data as a series of byte slices, only loading what's needed
3. Using a tree structure for the byte array to efficiently handle insertions and deletions

```mermaid
flowchart LR
    subgraph "Large File Handling"
        File["File on Disk"] --> FileReference["HFFileReference"]
        FileReference --> FileByteSlice["HFFileByteSlice"]
        FileByteSlice --> BTreeByteArray["HFBTreeByteArray"]
        BTreeByteArray --> HFController["HFController"]
        HFController --> DisplayedRange["Only Display Visible Range"]
        DisplayedRange --> Views["Views"]
    end
```

Sources: [framework/sources/HFController.m:254-280]()

### Binary Diff

The binary diff feature allows comparing two files, taking into account insertions and deletions.

```mermaid
flowchart TD
    subgraph "Binary Diff System"
        LeftByteArray["Left ByteArray"] --> DiffDocument["DiffDocument"]
        RightByteArray["Right ByteArray"] --> DiffDocument
        DiffDocument --> EditScript["HFByteArrayEditScript"]
        EditScript --> InstructionTable["Diff Instruction Table"]
        EditScript --> VisualDiff["Visual Diff Display"]
    end
```

Key components:
- `DiffDocument`: Manages the diff display and navigation
- `HFByteArrayEditScript`: Contains the sequence of edit instructions that transform one file into another
- Synchronized scrolling between the two files

Sources: [app/sources/DiffDocument.m:29-125]()

### User Interface Layout

Hex Fiend's UI is built around a system of representers that can be shown or hidden as needed.

```mermaid
flowchart TD
    subgraph "UI Layout"
        BaseDataDocument["BaseDataDocument"] --> LayoutRepresenter["HFLayoutRepresenter"]
        BaseDataDocument --> Representers["HFRepresenters"]
        
        Representers --> LineCountingRepresenter["Line Counting"]
        Representers --> HexRepresenter["Hex View"]
        Representers --> AsciiRepresenter["ASCII View"]
        Representers --> OtherRepresenters["Other Components"]
        
        LayoutRepresenter --> ArrangeViews["Arrange Views in Window"]
    end
```

The layout system supports:
- Showing/hiding different views
- Dynamic resizing of components
- Saving and restoring layout preferences

Sources: [app/sources/BaseDataDocument.m:179-225](), [app/sources/BaseDataDocument.m:493-533]()

## Customization and Extension Points

Hex Fiend is designed to be extensible and embeddable, making it easy to incorporate into other applications.

Key extension points:
1. Creating custom representers for specialized data views
2. Binary templates for visualizing file structures
3. Using the HexFiend framework in other applications

Sources: [docs/ProjectsUsingHexFiend.md:1-11]()

---

