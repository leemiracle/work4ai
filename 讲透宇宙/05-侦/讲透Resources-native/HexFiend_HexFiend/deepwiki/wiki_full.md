# Page: Overview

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

# Page: Core UI Framework

# Core UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexFiend_2.xcodeproj/project.pbxproj](HexFiend_2.xcodeproj/project.pbxproj)
- [framework/sources/HFController.h](framework/sources/HFController.h)
- [framework/sources/HFController.m](framework/sources/HFController.m)
- [framework/sources/HFRepresenterTextView.h](framework/sources/HFRepresenterTextView.h)
- [framework/sources/HFRepresenterTextView.m](framework/sources/HFRepresenterTextView.m)
- [framework/sources/HFTextRepresenter.h](framework/sources/HFTextRepresenter.h)
- [framework/sources/HFTextRepresenter.m](framework/sources/HFTextRepresenter.m)

</details>



The Core UI Framework is the central component of Hex Fiend that implements the Model-View-Controller (MVC) architecture. It provides a flexible and efficient system for displaying and editing binary data through multiple synchronized views. This framework enables Hex Fiend's ability to simultaneously show different representations of the same byte data (hexadecimal, ASCII, etc.) while keeping them synchronized.

For information about the overall architecture of Hex Fiend, see the [Overview](#1).

## MVC Architecture Overview

```mermaid
flowchart TD
    subgraph "Model Layer"
        HFByteArray["HFByteArray"]
        HFByteSlice["HFByteSlice"]
        HFFileReference["HFFileReference"]
    end
    
    subgraph "Controller Layer"
        HFController["HFController"]
    end
    
    subgraph "View Layer"
        subgraph "Representers"
            HFRepresenter["HFRepresenter"]
            HFTextRepresenter["HFTextRepresenter"]
            HFHexTextRepresenter["HFHexTextRepresenter"]
            HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
            HFLineCountingRepresenter["HFLineCountingRepresenter"]
            HFVerticalScrollerRepresenter["HFVerticalScrollerRepresenter"]
            HFStatusBarRepresenter["HFStatusBarRepresenter"]
        end
        
        subgraph "Views"
            HFRepresenterTextView["HFRepresenterTextView"]
            HFRepresenterHexTextView["HFRepresenterHexTextView"]
            HFRepresenterStringEncodingTextView["HFRepresenterStringEncodingTextView"]
        end
    end
    
    HFController -->|"Updates"| HFRepresenter
    HFRepresenter -->|"Updates"| Views
    HFController -->|"Reads/Writes"| HFByteArray
    HFController -->|"Tracks Selection"| HFController
    HFRepresenter -->|"Notifies"| HFController
    Views -->|"User Input"| HFRepresenter
```

Sources: [framework/sources/HFController.h](), [framework/sources/HFController.m](), [framework/sources/HFRepresenter.h]()

The Core UI Framework follows a strict MVC architecture:

- **Model**: `HFByteArray` and related classes that manage and store the binary data
- **Controller**: `HFController` coordinates between model and views
- **View**: A system of `HFRepresenter` objects and their associated views

## Key Components

### HFController (Controller)

`HFController` is the central coordinating class that manages:

- The byte array (model)
- Multiple representers (views)
- Selection state and editing operations
- Property changes and their propagation to views
- Undo/redo functionality

```swift
// Simplified representation of HFController properties
@interface HFController : NSObject <NSCoding> {
    NSMutableArray *representers;            // Collection of views
    HFByteArray *byteArray;                  // Model
    NSMutableArray *selectedContentsRanges;  // Current selection
    HFFPRange displayedLineRange;            // Current visible area
    NSUInteger bytesPerLine;                 // Display settings
    NSUInteger bytesPerColumn;
    NSUInteger currentPropertyChangeToken;   // For transaction system
    HFControllerPropertyBits propertiesToUpdateInCurrentTransaction;
}
```

Sources: [framework/sources/HFController.h:87-102](), [framework/sources/HFController.m:72-102]()

### HFRepresenter System (View Coordinator)

`HFRepresenter` objects act as intermediaries between the controller and actual views:

```mermaid
flowchart TD
    HFRepresenter["HFRepresenter"]
    HFTextRepresenter["HFTextRepresenter"]
    HFHexTextRepresenter["HFHexTextRepresenter"]
    HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
    HFBinaryTextRepresenter["HFBinaryTextRepresenter"]
    HFColumnRepresenter["HFColumnRepresenter"]
    HFLineCountingRepresenter["HFLineCountingRepresenter"]
    HFVerticalScrollerRepresenter["HFVerticalScrollerRepresenter"]
    HFStatusBarRepresenter["HFStatusBarRepresenter"]
    HFTextDividerRepresenter["HFTextDividerRepresenter"]
    
    HFRepresenter --> HFTextRepresenter
    HFRepresenter --> HFLineCountingRepresenter
    HFRepresenter --> HFVerticalScrollerRepresenter
    HFRepresenter --> HFStatusBarRepresenter
    HFRepresenter --> HFTextDividerRepresenter
    HFRepresenter --> HFColumnRepresenter
    HFTextRepresenter --> HFHexTextRepresenter
    HFTextRepresenter --> HFStringEncodingTextRepresenter
    HFTextRepresenter --> HFBinaryTextRepresenter
```

Sources: [framework/sources/HFTextRepresenter.h:13-20](), [framework/sources/HFController.m:152-163]()

Each representer is responsible for:
- Creating and managing its view
- Updating its view in response to controller changes
- Forwarding user interactions to the controller

### View Classes

The actual UI components that users see and interact with:

```mermaid
flowchart TD
    HFRepresenterTextView["HFRepresenterTextView"]
    HFRepresenterHexTextView["HFRepresenterHexTextView"]
    HFRepresenterStringEncodingTextView["HFRepresenterStringEncodingTextView"]
    HFRepresenterBinaryTextView["HFRepresenterBinaryTextView"]
    
    HFRepresenterTextView --> HFRepresenterHexTextView
    HFRepresenterTextView --> HFRepresenterStringEncodingTextView
    HFRepresenterTextView --> HFRepresenterBinaryTextView
```

Sources: [framework/sources/HFRepresenterTextView.h:27-143](), [framework/sources/HFRepresenterTextView.m:44-667]()

## Component Interaction

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant View as View
    participant Representer as Representer
    participant Controller as HFController
    participant Model as HFByteArray
    
    User->>View: User Interaction
    View->>Representer: Forward Event
    Representer->>Controller: Request Action
    Controller->>Model: Modify Data
    Controller->>Controller: Update State
    Controller->>Representer: controllerDidChange(bits)
    Representer->>View: Update Display
    View->>User: Visual Feedback
```

Sources: [framework/sources/HFController.m:156-165](), [framework/sources/HFTextRepresenter.m:274-327]()

### Property Change System

The controller notifies representers about changes using a property bit system:

```swift
// Example of how property bits work
typedef NS_OPTIONS(NSUInteger, HFControllerPropertyBits) {
    HFControllerContentValue = 1 << 0,      // Data content changed
    HFControllerContentLength = 1 << 1,      // Data length changed
    HFControllerDisplayedLineRange = 1 << 2, // Scroll position changed
    HFControllerSelectedRanges = 1 << 3,     // Selection changed
    // ... many more properties
};
```

When properties change, the controller:
1. Sets the appropriate property bits
2. Notifies all representers through the `controllerDidChange:` method
3. Each representer updates its view accordingly

Sources: [framework/sources/HFController.h:19-45](), [framework/sources/HFController.m:204-233]()

### Transaction System

To optimize performance, the controller uses transactions to batch property changes:

```mermaid
sequenceDiagram
    participant Controller as HFController
    participant Representers as Representers
    
    Controller->>Controller: beginPropertyChangeTransaction() → token
    Controller->>Controller: Change property A
    Controller->>Controller: _addPropertyChangeBits(A)
    Controller->>Controller: Change property B
    Controller->>Controller: _addPropertyChangeBits(B)
    Controller->>Controller: endPropertyChangeTransaction(token)
    Controller->>Controller: _firePropertyChanges()
    Controller->>Representers: notifyRepresentersOfChanges(A|B)
```

This prevents redundant view updates when multiple properties change at once.

Sources: [framework/sources/HFController.m:167-223](), [framework/sources/HFController.h:166-177]()

## Selection and Editing

### Selection Flow

```mermaid
sequenceDiagram
    participant User
    participant View
    participant Representer
    participant Controller
    
    User->>View: Mouse Down
    View->>Representer: beginSelection...
    Representer->>Controller: beginSelectionWithEvent:forByteIndex:
    User->>View: Mouse Drag
    View->>Representer: continueSelection...
    Representer->>Controller: continueSelectionWithEvent:forByteIndex:
    Controller->>Controller: Update selectedContentsRanges
    Controller->>Representer: controllerDidChange:(HFControllerSelectedRanges)
    Representer->>View: updateSelectedRanges
    User->>View: Mouse Up
    View->>Representer: endSelection...
    Representer->>Controller: endSelectionWithEvent:forByteIndex:
```

Sources: [framework/sources/HFController.m:451-494](), [framework/sources/HFRepresenterTextView.m:372-403]()

### Editing Operations

```mermaid
sequenceDiagram
    participant User
    participant View
    participant Representer
    participant Controller
    participant Model
    
    User->>View: Key Press
    View->>Representer: insertText:
    Representer->>Controller: insertData:...
    Controller->>Model: Replace Bytes
    Controller->>Representer: controllerDidChange:(HFControllerContentValue|...)
    Representer->>View: updateText
```

Sources: [framework/sources/HFController.h:358-374](), [framework/sources/HFTextRepresenter.m:458-462]()

## Key Classes Reference Table

| Class | Role | Key Responsibilities |
|-------|------|----------------------|
| `HFController` | Controller | Central coordinator, property change management, selection tracking |
| `HFRepresenter` | View Coordinator | Base class for all representers, view management |
| `HFTextRepresenter` | Text View Coordinator | Base class for text-based representers |
| `HFHexTextRepresenter` | Specialized Representer | Hexadecimal display of bytes |
| `HFStringEncodingTextRepresenter` | Specialized Representer | Text display of bytes using character encodings |
| `HFRepresenterTextView` | Base View | Text rendering, selection, caret management |
| `HFByteArray` | Model | Storage and manipulation of binary data |

Sources: [framework/sources/HFController.h](), [framework/sources/HFTextRepresenter.h](), [framework/sources/HFRepresenterTextView.h]()

## Initialize and Setup Flow

```mermaid
sequenceDiagram
    participant App
    participant Controller
    participant Representer
    participant View
    
    App->>Controller: Create HFController
    App->>Controller: setByteArray:(model)
    App->>Representer: Create representer(s)
    Representer->>View: createView
    App->>Controller: addRepresenter:(representer)
    Controller->>Representer: _setController:(self)
    Controller->>Representer: controllerDidChange:(-1)
    Representer->>View: initializeView
    App->>App: Add views to window
```

Sources: [framework/sources/HFController.m:72-102](), [framework/sources/HFController.m:235-249]()

## Summary

The Core UI Framework in Hex Fiend demonstrates a well-structured MVC architecture that enables multiple synchronized views of binary data. Key advantages include:

1. **Clean Separation of Concerns**: Model (`HFByteArray`), Controller (`HFController`), and Views (Representers and their views)
2. **Property Change System**: Efficient notification of view updates through property bits
3. **Transaction System**: Batching of multiple property changes to reduce view updates
4. **Flexible Representation**: Multiple representers can show the same data in different ways
5. **Extensibility**: New representers can be added to provide additional visualizations

This architecture enables Hex Fiend to efficiently handle large binary files while providing multiple synchronized views and maintaining responsive user interaction.

Sources: [framework/sources/HFController.h](), [framework/sources/HFController.m](), [framework/sources/HFTextRepresenter.h](), [framework/sources/HFTextRepresenter.m](), [framework/sources/HFRepresenterTextView.h](), [framework/sources/HFRepresenterTextView.m]()

---

# Page: HFController and Representers

# HFController and Representers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexFiend_2.xcodeproj/project.pbxproj](HexFiend_2.xcodeproj/project.pbxproj)
- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)
- [framework/sources/HFController.h](framework/sources/HFController.h)
- [framework/sources/HFController.m](framework/sources/HFController.m)
- [framework/sources/HFRepresenterTextView.h](framework/sources/HFRepresenterTextView.h)
- [framework/sources/HFRepresenterTextView.m](framework/sources/HFRepresenterTextView.m)
- [framework/sources/HFTextRepresenter.h](framework/sources/HFTextRepresenter.h)
- [framework/sources/HFTextRepresenter.m](framework/sources/HFTextRepresenter.m)

</details>



The HFController and Representers system forms the architectural core of Hex Fiend, implementing a Model-View-Controller (MVC) pattern to display and manipulate binary data. This page explains how HFController acts as the central coordinator between the byte array data model and the various view components (representers), enabling Hex Fiend to display and edit binary data in multiple formats simultaneously.

For details about the Document system that uses this framework, see [Document System](#3).

## Core Architecture

The HFController class serves as the central controller component that coordinates all interactions between the data model (HFByteArray) and views. Representers act as specialized view controllers that each manage a particular UI component (like hex view, ASCII view, line numbers, etc.).

```mermaid
flowchart TD
    subgraph Model["Model Layer"]
        HFByteArray["HFByteArray"] --- HFByteSlice["HFByteSlice"]
        HFByteArray --- HFByteRangeAttributeArray["HFByteRangeAttributeArray"]
    end

    subgraph Controller["Controller Layer"]
        HFController["HFController"]
    end

    subgraph Representers["Representer Layer (View Controllers)"]
        HFR["HFRepresenter (Base)"]
        HFTR["HFTextRepresenter"]
        HFHTR["HFHexTextRepresenter"]
        HFSETR["HFStringEncodingTextRepresenter"]
        HFLCR["HFLineCountingRepresenter"]
        HFSBR["HFStatusBarRepresenter"]
        HFDIR["DataInspectorRepresenter"]
        HFVSR["HFVerticalScrollerRepresenter"]
    end

    subgraph Views["View Layer"]
        HFRV["HFRepresenterTextView (Base)"]
        HFHTV["HFRepresenterHexTextView"]
        HFSETV["HFRepresenterStringEncodingTextView"]
        HFLCV["HFLineCountingView"]
        HFSBV["HFStatusBarView"]
        HDIV["DataInspectorView"]
        HFVSV["VerticalScrollerView"]
    end

    HFByteArray --> HFController
    HFController --> HFR
    
    HFR --> HFTR
    HFR --> HFLCR
    HFR --> HFSBR
    HFR --> HFDIR
    HFR --> HFVSR
    
    HFTR --> HFHTR
    HFTR --> HFSETR
    
    HFR --> HFRV
    HFHTR --> HFHTV
    HFSETR --> HFSETV
    HFLCR --> HFLCV
    HFSBR --> HFSBV
    HFDIR --> HDIV
    HFVSR --> HFVSV
    
    %% Data flow
    HFController -- "notifies changes" --> HFR
    HFR -- "updates" --> HFRV
    HFRV -- "user actions" --> HFR
    HFR -- "forwards actions" --> HFController
    HFController -- "modifies" --> HFByteArray
```

Sources: [framework/sources/HFController.h:97-101](), [framework/sources/HFController.m:153-165](), [framework/sources/HFTextRepresenter.h:13-17]()

## HFController

The HFController is the central coordinator class in Hex Fiend. It maintains the state of the editor and mediates all interactions between the data model and view components.

### Key Responsibilities

1. **Data Management**: Maintains reference to the byte array and provides methods to access and modify it
2. **Selection Management**: Tracks selected ranges within the byte array
3. **Display Coordination**: Controls which portion of the data is visible (displayed line range)
4. **Property Management**: Maintains shared properties like font, bytes per line, etc.
5. **Representer Coordination**: Notifies representers of changes to data or properties

### Property Change System

HFController implements a sophisticated property change notification system to batch updates to representers:

```mermaid
sequenceDiagram
    participant Client
    participant HFController
    participant HFRepresenter
    
    Client->>HFController: beginPropertyChangeTransaction()
    Note over HFController: Returns token
    Client->>HFController: setFont(newFont)
    HFController->>HFController: Add HFControllerFont to pending bits
    Client->>HFController: setBytesPerLine(newValue)
    HFController->>HFController: Add HFControllerBytesPerLine to pending bits
    Client->>HFController: endPropertyChangeTransaction(token)
    HFController->>HFRepresenter: controllerDidChange(propertyBits)
    HFRepresenter->>HFRepresenter: Update view based on property bits
```

Sources: [framework/sources/HFController.m:205-223](), [framework/sources/HFController.h:166-177](), [framework/sources/HFController.m:153-165]()

### Property Bits

The controller uses a bitmask of property bits to indicate what has changed:

```
typedef NS_OPTIONS(NSUInteger, HFControllerPropertyBits) {
    HFControllerContentValue = 1 << 0,
    HFControllerContentLength = 1 << 1,
    HFControllerDisplayedLineRange = 1 << 2,
    HFControllerSelectedRanges = 1 << 3,
    // ...many more
};
```

These bits allow representers to efficiently update only what has changed.

Sources: [framework/sources/HFController.h:22-44]()

## Representer System

Representers are specialized view controllers that handle specific aspects of the UI:

### Base HFRepresenter

The `HFRepresenter` class defines the base protocol for all representers:

1. Creates and manages a view
2. Receives notifications from the controller via `controllerDidChange:`
3. Updates its view in response to changes
4. Communicates user actions back to the controller

### Key Representer Types

| Representer Type | Purpose | View Type |
|------------------|---------|-----------|
| HFTextRepresenter | Base class for text display | HFRepresenterTextView |
| HFHexTextRepresenter | Displays data in hex format | HFRepresenterHexTextView |
| HFStringEncodingTextRepresenter | Displays data as text | HFRepresenterStringEncodingTextView |
| HFLineCountingRepresenter | Shows line numbers | HFLineCountingView |
| HFStatusBarRepresenter | Shows status information | HFStatusBarView |
| HFVerticalScrollerRepresenter | Provides scrolling | VerticalScrollerView |
| DataInspectorRepresenter | Data interpretation panel | DataInspectorView |

Sources: [framework/sources/HFTextRepresenter.h:13-17](), [app/sources/BaseDataDocument.m:666-678]()

### Representer Registration

Representers are added to the controller using the `addRepresenter:` method, which establishes the controller-representer relationship:

```mermaid
sequenceDiagram
    participant Document as BaseDataDocument
    participant Controller as HFController
    participant Representer as HFRepresenter
    
    Document->>Representer: initialize
    Document->>Controller: addRepresenter(representer)
    Controller->>Representer: _setController(self)
    Controller->>Representer: controllerDidChange(-1) // Initial update
```

Sources: [framework/sources/HFController.m:235-242](), [app/sources/BaseDataDocument.m:211-214]()

## Text Representation System

Text representers are particularly important in a hex editor as they provide the primary interfaces for viewing and editing data.

### HFTextRepresenter

The `HFTextRepresenter` is an abstract base class for text-based displays, providing:

1. Text layout and styling functionality
2. Methods to map between byte indices and screen coordinates
3. Selection highlighting and caret management

Its concrete subclasses specialize in different text representations:
- `HFHexTextRepresenter` - Shows binary data as hexadecimal values
- `HFStringEncodingTextRepresenter` - Shows data interpreted through character encodings

Sources: [framework/sources/HFTextRepresenter.m:21-346]()

### HFRepresenterTextView

The `HFRepresenterTextView` class handles:

1. Text drawing and layout
2. Caret blinking and display
3. Selection highlighting
4. Keyboard and mouse interaction
5. Visual style application

It maintains a relationship with its representer to communicate user actions and receive updates.

```mermaid
classDiagram
    class HFRepresenterTextView {
        -HFTextRepresenter* representer
        -NSData* data
        -NSArray* styles
        -NSArray* cachedSelectedRanges
        +updateSelectedRanges()
        +originForCharacterAtByteIndex()
        +indexOfCharacterAtPoint()
        +drawTextWithClip()
    }
    
    class HFTextRepresenter {
        -HFController* controller
        -HFRepresenterTextView* view
        +updateText()
        +stylesForRange()
        +locationOfCharacterAtByteIndex()
    }
    
    HFRepresenterTextView -- HFTextRepresenter : references
    HFRepresenterTextView <-- HFTextRepresenter : manages
```

Sources: [framework/sources/HFRepresenterTextView.m:44-516](), [framework/sources/HFRepresenterTextView.h:27-43]()

## Change Propagation

Changes flow through the system in a well-defined pattern:

```mermaid
flowchart TB
    UserAction["User Action (edit, select, scroll)"]
    ControllerUpdate["HFController Updates State"]
    PropertyBits["Property Bits Accumulate"]
    NotifyReps["Notify Representers"]
    UpdateViews["Views Update"]
    
    UserAction --> ControllerUpdate
    ControllerUpdate --> PropertyBits
    PropertyBits --> NotifyReps
    NotifyReps --> UpdateViews
    
    subgraph PropertyChangeBits["Property Change Bits"]
        Content["HFControllerContentValue"]
        Selection["HFControllerSelectedRanges"]
        DisplayRange["HFControllerDisplayedLineRange"]
        Font["HFControllerFont"]
        BytesPerLine["HFControllerBytesPerLine"]
    end
    
    PropertyBits --- PropertyChangeBits
```

When a property changes:

1. The controller updates its internal state
2. It sets appropriate bits in a property change bitmask
3. When a transaction completes, the controller calls `notifyRepresentersOfChanges:`
4. Each representer receives `controllerDidChange:` with the property bits
5. Representers update their views based on which bits are set

Sources: [framework/sources/HFController.m:156-165](), [framework/sources/HFTextRepresenter.m:274-327]()

## Integration with Document System

In the application layer, `BaseDataDocument` integrates the controller and representers:

```mermaid
flowchart TB
    subgraph "Application Layer"
        BDD["BaseDataDocument"]
        LR["HFLayoutRepresenter"]
        ContainerView["NSView (Container)"]
    end
    
    subgraph "Framework Layer"
        HFC["HFController"]
        Rep1["HFHexTextRepresenter"]
        Rep2["HFStringEncodingTextRepresenter"]
        Rep3["HFLineCountingRepresenter"]
        Rep4["Other Representers..."]
    end
    
    BDD --> HFC
    BDD --> Rep1
    BDD --> Rep2
    BDD --> Rep3
    BDD --> Rep4
    BDD --> LR
    
    HFC --> Rep1
    HFC --> Rep2
    HFC --> Rep3
    HFC --> Rep4
    HFC --> LR
    
    Rep1 --> View1["HFRepresenterHexTextView"]
    Rep2 --> View2["HFRepresenterStringEncodingTextView"]
    Rep3 --> View3["HFLineCountingView"]
    Rep4 --> View4["Other Views..."]
    
    LR --> LayoutView["Layout View"]
    LayoutView --> View1
    LayoutView --> View2
    LayoutView --> View3
    LayoutView --> View4
    
    ContainerView --> LayoutView
```

The document:

1. Creates an `HFController`
2. Creates and initializes representers
3. Adds representers to the controller
4. Sets up a layout representer to organize the views
5. Places the layout view in the window's content view

Sources: [app/sources/BaseDataDocument.m:500-533](), [app/sources/BaseDataDocument.m:666-678](), [app/sources/BaseDataDocument.m:195-203]()

## Common Use Patterns

### Showing and Hiding Representers

`BaseDataDocument` provides methods to show and hide representers:

```
- (void)showViewForRepresenter:(HFRepresenter *)rep {
    [controller addRepresenter:rep];
    [layoutRepresenter addRepresenter:rep];
}

- (void)hideViewForRepresenter:(HFRepresenter *)rep {
    [controller removeRepresenter:rep];
    [layoutRepresenter removeRepresenter:rep];
}
```

Sources: [app/sources/BaseDataDocument.m:204-225]()

### Property Changes with Transactions

Property changes are often wrapped in transactions to batch updates:

```
- (void)setFont:(HFFont *)val {
    if (val != _font) {
        CGFloat priorLineHeight = [self lineHeight];
        
        _font = [val copy];
        lineHeight = HFLineHeightForFont(_font);
        
        HFControllerPropertyBits bits = HFControllerFont;
        if (lineHeight != priorLineHeight) bits |= HFControllerLineHeight;
        [self _addPropertyChangeBits:bits];
        [self _insertPropertyChangeFence];
        [self _addPropertyChangeBits:HFControllerViewSizeRatios];
        [self _updateDisplayedRange];
    }
}
```

Sources: [framework/sources/HFController.m:286-301]()

## Example Flow: User Selection

When a user makes a selection in a text view:

1. User clicks in text view
2. View translates click position to byte index
3. View informs its representer of the selection change
4. Representer communicates with controller to update selection
5. Controller updates selection state and notifies all representers
6. All representers update their views to show the selection

This coordination ensures that the same selection appears in all views (hex, ASCII, etc.).

Sources: [framework/sources/HFRepresenterTextView.m:95-133](), [framework/sources/HFController.m:460-486]()

## Conclusion

The HFController and Representer system in Hex Fiend provides a flexible, modular architecture that allows multiple synchronized views of the same binary data. The property change notification system enables efficient updates, and the clear separation of responsibilities makes the codebase maintainable and extensible.

This architecture allows Hex Fiend to present multiple views (hex, ASCII, line counting, etc.) that remain perfectly synchronized as the user interacts with any of them, providing a seamless hex editing experience.

Sources: [framework/sources/HFController.h:87-101](), [framework/sources/HFController.m:72-100](), [framework/sources/HFTextRepresenter.h:13-17](), [app/sources/BaseDataDocument.m:62-78]()

---

# Page: Text Representation System

# Text Representation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexFiend_2.xcodeproj/project.pbxproj](HexFiend_2.xcodeproj/project.pbxproj)
- [framework/sources/HFController.h](framework/sources/HFController.h)
- [framework/sources/HFController.m](framework/sources/HFController.m)
- [framework/sources/HFHexPasteboardOwner.h](framework/sources/HFHexPasteboardOwner.h)
- [framework/sources/HFHexPasteboardOwner.m](framework/sources/HFHexPasteboardOwner.m)
- [framework/sources/HFHexTextRepresenter.m](framework/sources/HFHexTextRepresenter.m)
- [framework/sources/HFRepresenterStringEncodingTextView.m](framework/sources/HFRepresenterStringEncodingTextView.m)
- [framework/sources/HFRepresenterTextView.h](framework/sources/HFRepresenterTextView.h)
- [framework/sources/HFRepresenterTextView.m](framework/sources/HFRepresenterTextView.m)
- [framework/sources/HFStringEncodingTextRepresenter.m](framework/sources/HFStringEncodingTextRepresenter.m)
- [framework/sources/HFTextRepresenter.h](framework/sources/HFTextRepresenter.h)
- [framework/sources/HFTextRepresenter.m](framework/sources/HFTextRepresenter.m)
- [framework/sources/HFVerticalScrollerRepresenter.m](framework/sources/HFVerticalScrollerRepresenter.m)

</details>



The Text Representation System in Hex Fiend is responsible for displaying binary data in human-readable text formats (hexadecimal and character encodings) and managing user interactions with that data. It serves as the primary interface between the raw bytes and the user, enabling viewing and editing of binary data in intuitive text-based formats.

For information about the overall UI framework, see [Core UI Framework](#2), and for binary templates that interpret data structures, see [Binary Template System](#5).

## Architecture Overview

The Text Representation System consists of a hierarchy of classes that separate presentation logic from view implementation:

```mermaid
flowchart TD
    subgraph "Representer Classes"
        HFRepresenter["HFRepresenter"] --> HFTextRepresenter["HFTextRepresenter"]
        HFTextRepresenter --> HFHexTextRepresenter["HFHexTextRepresenter"]
        HFTextRepresenter --> HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
        HFTextRepresenter --> HFBinaryTextRepresenter["HFBinaryTextRepresenter"]
    end
    
    subgraph "View Classes"
        HFView["HFView"] --> HFRepresenterTextView["HFRepresenterTextView"]
        HFRepresenterTextView --> HFRepresenterHexTextView["HFRepresenterHexTextView"]
        HFRepresenterTextView --> HFRepresenterStringEncodingTextView["HFRepresenterStringEncodingTextView"]
        HFRepresenterTextView --> HFRepresenterBinaryTextView["HFRepresenterBinaryTextView"]
    end
    
    HFTextRepresenter -- "creates" --> HFRepresenterTextView
    HFHexTextRepresenter -- "creates" --> HFRepresenterHexTextView
    HFStringEncodingTextRepresenter -- "creates" --> HFRepresenterStringEncodingTextView
    HFBinaryTextRepresenter -- "creates" --> HFRepresenterBinaryTextView
    
    HFController["HFController"] -- "manages" --> HFTextRepresenter
```

Sources: [framework/sources/HFTextRepresenter.h](), [framework/sources/HFHexTextRepresenter.m](), [framework/sources/HFStringEncodingTextRepresenter.m]()

The architecture follows the Model-View-Controller pattern:
- `HFTextRepresenter` and its subclasses handle presentation logic
- `HFRepresenterTextView` and its subclasses handle display and user interaction
- `HFController` coordinates between the data model and the representers

## Base Classes

### HFTextRepresenter

`HFTextRepresenter` is an abstract base class that provides common functionality for all text-based representers:

```mermaid
classDiagram
    class HFTextRepresenter {
        +rowBackgroundColors: NSArray
        +behavesAsTextField: BOOL
        +updateText()
        +displayedSelectedContentsRanges()
        +locationOfCharacterAtByteIndex()
        +stylesForRange()
        +byteIndexForCharacterIndex()
    }
```

Sources: [framework/sources/HFTextRepresenter.h:20-45](), [framework/sources/HFTextRepresenter.m:21-507]()

Key responsibilities:
- Converting between byte indices and screen positions
- Managing selection and highlighting
- Processing styles for text rendering
- Coordinating with the controller for data and attribute access

### HFRepresenterTextView

`HFRepresenterTextView` provides the base functionality for text display:

```mermaid
classDiagram
    class HFRepresenterTextView {
        +data: NSData
        +font: HFFont
        +styles: NSArray
        +editable: BOOL
        +verticalOffset: CGFloat
        +drawRangesIfNecessary()
        +extractGlyphsForBytes()
        +updateSelectedRanges()
        +originForCharacterAtByteIndex()
        +indexOfCharacterAtPoint()
    }
```

Sources: [framework/sources/HFRepresenterTextView.h:27-143](), [framework/sources/HFRepresenterTextView.m:44-662]()

Key responsibilities:
- Text rendering with custom styling
- Selection highlighting and caret management
- Coordinate conversion between bytes and screen positions
- User interaction handling (mouse and keyboard)

## Concrete Implementations

### Hex Text Representation

The hex representation shows bytes as pairs of hexadecimal digits (00-FF):

```mermaid
flowchart LR
    subgraph "Hex Representation"
        HexTextRep["HFHexTextRepresenter"]
        HexTextView["HFRepresenterHexTextView"]
        
        HexTextRep -- "creates/updates" --> HexTextView
        HexTextView -- "user input" --> HexTextRep
        
        HexPasteboard["HFHexPasteboardOwner"]
        HexTextRep -- "uses for copy/paste" --> HexPasteboard
    end
```

Sources: [framework/sources/HFHexTextRepresenter.m:22-142](), [framework/sources/HFHexPasteboardOwner.m:18-82]()

Special features:
- Nybble-level editing (allowing editing half a byte at a time)
- Optionally hiding null (zero) bytes
- Grouping bytes into columns with configurable width

### String Encoding Representation

The string encoding representation displays bytes interpreted through a character encoding:

```mermaid
flowchart LR
    subgraph "String Encoding Representation"
        StringTextRep["HFStringEncodingTextRepresenter"]
        StringTextView["HFRepresenterStringEncodingTextView"]
        Encoding["HFStringEncoding"]
        
        StringTextRep -- "creates/updates" --> StringTextView
        StringTextRep -- "configures" --> Encoding
        StringTextView -- "uses" --> Encoding
        
        GlyphTable["HFGlyphTrie"]
        StringTextView -- "manages" --> GlyphTable
    end
```

Sources: [framework/sources/HFStringEncodingTextRepresenter.m:54-149](), [framework/sources/HFRepresenterStringEncodingTextView.m:166-335]()

Key features:
- Supports multiple character encodings (ASCII, UTF-8, UTF-16, etc.)
- Font substitution for characters not in the base font
- Background thread loading of glyphs for performance

## Display Pipeline

The text representation display pipeline involves several steps:

```mermaid
flowchart TD
    subgraph "Text Display Pipeline"
        Controller["HFController"]
        TextRep["HFTextRepresenter"]
        TextView["HFRepresenterTextView"]
        ByteArray["HFByteArray"]
        
        Controller -- "1. Notify changes" --> TextRep
        TextRep -- "2. Call updateText()" --> TextRep
        TextRep -- "3. Request data" --> Controller
        Controller -- "4. Get data" --> ByteArray
        ByteArray -- "5. Return data" --> Controller
        Controller -- "6. Return data" --> TextRep
        TextRep -- "7. Request attributes" --> Controller
        Controller -- "8. Return attributes" --> TextRep
        TextRep -- "9. Create styles" --> TextRep
        TextRep -- "10. Set data and styles" --> TextView
        TextView -- "11. Extract glyphs" --> TextView
        TextView -- "12. Draw text" --> TextView
    end
```

Sources: [framework/sources/HFTextRepresenter.m:234-242](), [framework/sources/HFController.m:274-327]()

The main stages are:
1. The controller notifies of property changes
2. The representer requests data for the displayed range
3. The representer converts byte attributes to visual styles
4. The text view extracts glyphs and renders the text

## Selection and Caret Handling

The text views implement a sophisticated selection and caret system:

```mermaid
flowchart TD
    subgraph "Selection and Caret"
        MouseEvents["Mouse Events"] --> TextView["HFRepresenterTextView"]
        KeyboardEvents["Keyboard Events"] --> TextView
        
        TextView -- "beginSelectionWithEvent" --> TextRep["HFTextRepresenter"]
        TextRep -- "beginSelectionWithEvent" --> Controller["HFController"]
        
        Controller -- "selectedContentsRanges" --> TextRep
        TextRep -- "displayedSelectedContentsRanges" --> TextView
        
        TextView -- "drawRangesIfNecessary" --> Render["Rendering"]
        TextView -- "drawCaretIfNecessary" --> Render
        
        CaretTimer["Caret Timer"] -- "blink" --> TextView
    end
```

Sources: [framework/sources/HFRepresenterTextView.m:135-148](), [framework/sources/HFRepresenterTextView.m:151-186](), [framework/sources/HFRepresenterTextView.m:578-585]()

Key features:
- Support for multiple selection ranges
- Caret blinking with timer control
- Selection pulse effect for search results
- Different selection colors for active/inactive states

## Text Input and Editing

The text representation system handles input differently based on the view type:

```mermaid
flowchart TD
    subgraph "Text Input Processing"
        UserInput["User Keyboard Input"] --> TextView["Text View"]
        
        TextView -- "insertText:" --> TextRep["Text Representer"]
        
        TextRep -- "HexTextRepresenter" --> HexProcessing["Process Hex Input\n(only hex chars allowed)"]
        TextRep -- "StringEncodingTextRepresenter" --> EncodingProcessing["Apply Character Encoding\n(convert text to bytes)"]
        
        HexProcessing --> BinaryData["Binary Data"]
        EncodingProcessing --> BinaryData
        
        BinaryData --> Controller["HFController"]
        Controller -- "insertData:replacingPreviousBytes:" --> ByteArray["HFByteArray"]
        Controller -- "controllerDidChange:" --> TextRep
    end
```

Sources: [framework/sources/HFHexTextRepresenter.m:59-97](), [framework/sources/HFStringEncodingTextRepresenter.m:97-120]()

Special handling:
- **Hex View**: Accepts only hexadecimal characters, supports nybble-level editing
- **String View**: Converts input characters according to the current encoding

## Copy/Paste Operations

The system includes specialized classes for clipboard operations:

```mermaid
flowchart LR
    subgraph "Copy/Paste System"
        PasteboardOwner["HFPasteboardOwner"] --> HexPasteboardOwner["HFHexPasteboardOwner"]
        PasteboardOwner --> StringPasteboardOwner["HFStringEncodingPasteboardOwner"]
        
        HexPasteboardOwner -- "formats as" --> HexString["Hex String"]
        StringPasteboardOwner -- "formats as" --> EncodedString["Encoded String"]
        
        HexTextRep["HFHexTextRepresenter"] -- "uses" --> HexPasteboardOwner
        StringTextRep["HFStringEncodingTextRepresenter"] -- "uses" --> StringPasteboardOwner
    end
```

Sources: [framework/sources/HFHexPasteboardOwner.h:12-20](), [framework/sources/HFStringEncodingTextRepresenter.m:16-51]()

Key features:
- Background processing for large data operations
- Format-specific data conversion
- Preservation of layout (bytes per line, column spacing)

## Customization Options

The text representation system offers various customization options:

| Option | Description | Source |
|--------|-------------|--------|
| Bytes Per Line | Number of bytes shown on each line | [framework/sources/HFController.h:197-199]() |
| Bytes Per Column | Grouping of bytes with space separators | [framework/sources/HFController.h:247-250]() |
| Font | Text font and size | [framework/sources/HFController.h:282]() |
| Color Bytes | Background color based on byte value | [framework/sources/HFController.h:294-296]() |
| Row Background Colors | Alternating colors for rows | [framework/sources/HFTextRepresenter.m:29-50]() |
| String Encoding | Character encoding for text view | [framework/sources/HFStringEncodingTextRepresenter.m:82-90]() |

Sources: [framework/sources/HFController.h:193-302](), [framework/sources/HFTextRepresenter.m:29-60]()

## Integration with Controller

The text representers integrate with the controller through a property change notification system:

```mermaid
flowchart LR
    subgraph "Controller Integration"
        Controller["HFController"] -- "controllerDidChange:" --> TextRep["HFTextRepresenter"]
        TextRep -- "updates based on changed properties" --> TextView["HFRepresenterTextView"]
        
        ByteArray["HFByteArray"] -- "provides data" --> Controller
        ByteRangeAttributes["HFByteRangeAttributeArray"] -- "provides attributes" --> Controller
        
        TextRep -- "representer:changedProperties:" --> Controller
        TextView -- "user actions" --> TextRep
        TextRep -- "commands" --> Controller
    end
```

Sources: [framework/sources/HFTextRepresenter.m:274-327](), [framework/sources/HFController.m:157-165]()

The controller sends bit flags indicating which properties changed:
- Content value or length changes
- Selection changes
- Display range changes
- Font or layout changes

## Summary

The Text Representation System provides a flexible and extensible framework for displaying and editing binary data in different text formats. Its modular design separates concerns between presentation logic and view implementation, making it easily maintainable and extensible.

The system's integration with the controller ensures consistent behavior across different views, while its specialized handling of text input and clipboard operations provides a seamless user experience tailored to each representation type.

Sources: [framework/sources/HFTextRepresenter.h:13-19](), [framework/sources/HFController.h:89-101]()

---

# Page: Line Counting and Status Display

# Line Counting and Status Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFLineCountingRepresenter.h](framework/sources/HFLineCountingRepresenter.h)
- [framework/sources/HFLineCountingRepresenter.m](framework/sources/HFLineCountingRepresenter.m)
- [framework/sources/HFLineCountingView.h](framework/sources/HFLineCountingView.h)
- [framework/sources/HFLineCountingView.m](framework/sources/HFLineCountingView.m)
- [framework/sources/HFStatusBarRepresenter.h](framework/sources/HFStatusBarRepresenter.h)
- [framework/sources/HFStatusBarRepresenter.m](framework/sources/HFStatusBarRepresenter.m)

</details>



This document describes two important UI components in Hex Fiend: the line counting system and the status bar display. These components provide essential context to users about their position in a binary file and information about the current selection. For information about the main text representation system, see [Text Representation System](#2.2).

## Line Counting System Overview

The line counting system displays line numbers in the gutter at the left edge of the hex editor. It can show line numbers in either decimal or hexadecimal format and automatically adjusts its width based on the file size.

```mermaid
flowchart TB
    subgraph "Controller Layer"
        HFController["HFController"]
    end
    
    subgraph "Line Counting Components"
        direction TB
        HFLineCountingRep["HFLineCountingRepresenter"]
        HFLineCountingView["HFLineCountingView"]
    end
    
    HFController --> |"controllerDidChange:"| HFLineCountingRep
    HFLineCountingRep --> |"Creates and configures"| HFLineCountingView
    HFLineCountingView --> |"mouseDown: (cycles format)"| HFLineCountingRep
    HFLineCountingRep -.-> |"Notifies via\nHFLineCountingRepresenterMinimumViewWidthChanged\nHFLineCountingRepresenterCycledLineNumberFormat"| Other["Other Components"]
```

Sources: [framework/sources/HFLineCountingRepresenter.h:15-19](), [framework/sources/HFLineCountingRepresenter.m:149-156]()

### Components and Responsibilities

| Component | Primary Responsibilities |
|-----------|--------------------------|
| `HFLineCountingRepresenter` | Coordinates between controller and view, manages line number format, calculates required width |
| `HFLineCountingView` | Draws the line numbers with appropriate styling, handles user clicks |

The line counting system supports two display formats:
- **Decimal**: Line numbers shown in base 10
- **Hexadecimal**: Line numbers shown in base 16 with appropriate digit count

Sources: [framework/sources/HFLineCountingRepresenter.h:15-19](), [framework/sources/HFLineCountingView.m:43-54]()

### Dynamic Width Calculation

The line counter automatically adjusts its width based on:
1. The number of digits required to represent the largest line number
2. A configurable minimum digit count (defaults to 2)
3. The current font's digit advancement width

```mermaid
flowchart TD
    Start["Update width"] --> ContentsLength["Get contentsLength from controller"]
    ContentsLength --> LineCount["Calculate lineCount = contentsLength / bytesPerLine"]
    LineCount --> DigitCount["Calculate digits required based on\nline number format (decimal/hex)"]
    DigitCount --> CompareMin["Take maximum of calculated digits\nand minimumDigitCount"]
    CompareMin --> WidthCalc["Calculate width = 10 + digitsToRepresentContentsLength * digitAdvance"]
    WidthCalc --> Notify["Notify observers if width changed"]
```

Sources: [framework/sources/HFLineCountingRepresenter.m:112-131](), [framework/sources/HFLineCountingRepresenter.m:104-110]()

### Line Number Rendering

Line numbers are drawn using the following process:
1. Determine current visible line range from controller
2. Create a string containing all visible line numbers with appropriate formatting
3. Draw this string with proper alignment and styling

The visual appearance adapts to system appearance settings (light/dark mode) with appropriate background and text colors.

Sources: [framework/sources/HFLineCountingView.m:202-227](), [framework/sources/HFLineCountingView.m:64-69]()

## Status Bar System

The status bar displays information about the current selection, cursor position, and total file size in the Hex Fiend editor.

```mermaid
flowchart TB
    subgraph "Controller Layer"
        HFController["HFController"]
    end
    
    subgraph "Status Bar Components"
        direction TB
        HFStatusBarRep["HFStatusBarRepresenter"]
        HFStatusBarView["HFStatusBarView (NSTextField subclass)"]
    end
    
    HFController --> |"controllerDidChange:"| HFStatusBarRep
    HFStatusBarRep --> |"Creates and configures"| HFStatusBarView
    HFStatusBarView --> |"mouseDown: (cycles display mode)"| HFStatusBarRep
    
    subgraph "Status Information Types"
        EmptySelection["Empty selection info"]
        SingleByte["Single byte selection info"]
        RangeSelection["Range selection info"]
        MultipleSelection["Multiple selections info"]
    end
    
    HFStatusBarRep --> EmptySelection
    HFStatusBarRep --> SingleByte
    HFStatusBarRep --> RangeSelection
    HFStatusBarRep --> MultipleSelection
```

Sources: [framework/sources/HFStatusBarRepresenter.h:13-17](), [framework/sources/HFStatusBarRepresenter.m:110-124]()

### Display Modes

The status bar supports three display formats, which can be cycled by clicking on the status bar:

| Mode | Description | Example |
|------|-------------|---------|
| `HFStatusModeDecimal` | Displays byte counts in decimal | "128 bytes selected at offset 24 out of 1024 bytes" |
| `HFStatusModeHexadecimal` | Displays byte counts in hexadecimal | "0x80 bytes selected at offset 0x18 out of 0x400 bytes" |
| `HFStatusModeApproximate` | Displays byte counts in human-readable form | "128 bytes selected at offset 0x18 out of 1 KB" |

Sources: [framework/sources/HFStatusBarRepresenter.h:13-17](), [framework/sources/HFStatusBarRepresenter.m:82-108]()

### Selection State Display

The status bar adapts its message based on the current selection state:

```mermaid
flowchart TD
    GetSelection["Get selected ranges from controller"] --> CheckCount{"How many\nranges?"}
    
    CheckCount -->|"1 range"| CheckLength{"Range length?"}
    CheckCount -->|"Multiple ranges"| MultipleMessage["Show total selection size\nacross multiple offsets"]
    
    CheckLength -->|"0 (cursor only)"| EmptyMessage["Show cursor position\nrelative to file size"]
    CheckLength -->|"1 byte"| SingleByteMessage["Show single byte\nselection information"]
    CheckLength -->|"Multiple bytes"| RangeMessage["Show range size and\nstarting offset information"]
```

Sources: [framework/sources/HFStatusBarRepresenter.m:126-156]()

### User Defaults Integration

The status bar remembers the last used display mode between application sessions by storing it in user defaults under the key `HFStatusBarDefaultModeUserDefaultsKey`.

Sources: [framework/sources/HFStatusBarRepresenter.m:21-27](), [framework/sources/HFStatusBarRepresenter.m:49-53]()

## Integration with Hex Fiend Architecture

Both the line counting and status bar components integrate into Hex Fiend's MVC architecture as shown:

```mermaid
flowchart LR
    subgraph "UI Layout"
        direction TB
        LineCountingArea["Line Counting Area"] ---|"Adjacent to"| HexTextArea["Hex Text Area"]
        StatusBarArea["Status Bar Area"] ---|"Below"| EditorArea["Editor Area"]
    end
    
    subgraph "MVC Structure"
        direction TB
        HFController["HFController"] --> HFLineCountingRep["HFLineCountingRepresenter"]
        HFController --> HFStatusBarRep["HFStatusBarRepresenter"]
        HFController --> OtherReps["Other Representers"]
        
        HFLineCountingRep --> HFLineCountingView["HFLineCountingView"]
        HFStatusBarRep --> HFStatusBarView["HFStatusBarView"]
    end
    
    HFLineCountingView -.->|"Renders to"| LineCountingArea
    HFStatusBarView -.->|"Renders to"| StatusBarArea
```

### Controller Notification System

Both representers receive updates from the controller via the `controllerDidChange:` method with property bit flags:

| Component | Property Bits Observed |
|-----------|------------------------|
| `HFLineCountingRepresenter` | `HFControllerDisplayedLineRange`, `HFControllerBytesPerLine`, `HFControllerFont`, `HFControllerLineHeight`, `HFControllerContentLength` |
| `HFStatusBarRepresenter` | `HFControllerContentLength`, `HFControllerSelectedRanges` |

Sources: [framework/sources/HFLineCountingRepresenter.m:166-171](), [framework/sources/HFStatusBarRepresenter.m:167-171]()

### Layout Position

Both components specify their default position in the editor layout:
- Line counting: Left edge (x=-1, y=0)
- Status bar: Bottom edge (x=0, y=-1)

Sources: [framework/sources/HFLineCountingRepresenter.m:186-188](), [framework/sources/HFStatusBarRepresenter.m:173-175]()

## Visual Styling and Appearance

Both components adapt to system appearance settings:
- In light mode: Light gray background with borders
- In dark mode: Dark background with appropriate contrast

The line counting view also supports customizable border drawing on different edges and an interior shadow for visual separation from the main editor.

Sources: [framework/sources/HFLineCountingView.m:57-69](), [framework/sources/HFLineCountingView.m:71-143]()

---

# Page: Document System

# Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)

</details>



The Document System in Hex Fiend provides the foundation for opening, displaying, and editing binary data from various sources. This system follows the macOS document-based application architecture and integrates with Hex Fiend's representers and controllers to provide a cohesive editing experience.

## Document Hierarchy

Hex Fiend's document system is built around two primary document classes that handle different use cases:

```mermaid
classDiagram
    class NSDocument {
        Base document class provided by AppKit
    }
    class BaseDataDocument {
        Core document class for displaying and editing binary data
        + byteArray() HFByteArray
        + readFromURL(absoluteURL, typeName, error) bool
        + controller HFController
        # representers Various UI components
    }
    class DiffDocument {
        Document for comparing two binary files
        + leftBytes HFByteArray
        + rightBytes HFByteArray
        + editScript HFByteArrayEditScript
        + compareDocument(document, otherDocument)
    }
    NSDocument <|-- BaseDataDocument
    BaseDataDocument <|-- DiffDocument
```

Sources: [app/sources/BaseDataDocument.h:18-66](), [app/sources/DiffDocument.h:7-31]()

## BaseDataDocument

The `BaseDataDocument` class serves as the primary document class for Hex Fiend. It's responsible for:

1. Loading and saving binary data
2. Coordinating the various UI representers
3. Managing editing operations and user interactions
4. Handling document state and configuration

### Core Components

```mermaid
flowchart TD
    subgraph "BaseDataDocument Components"
        direction TB
        Document["BaseDataDocument"]
        Controller["HFController"]
        Representers["Representer System"]
        BannerViews["Operation Views (Banners)"]
        
        Document --> Controller
        Document --> Representers
        Document --> BannerViews
        
        subgraph "Operation Views"
            FindReplace["findReplaceView"]
            MoveSelection["moveSelectionByView"]
            JumpToOffset["jumpToOffsetView"]
            SaveView["saveView"]
        end
    end

    subgraph "Document Data Flow"
        FileURL["File URL"] --> ByteSlice["HFFileByteSlice"]
        ByteSlice --> ByteArray["HFByteArray"]
        ByteArray --> Controller
    end
```

Sources: [app/sources/BaseDataDocument.m:62-738](), [app/sources/BaseDataDocument.h:18-66]()

### Document Initialization and Loading

When a document is created, the following initialization steps occur:

1. Creation of the controller, representers, and UI components
2. Loading of data from a URL if the document is opening a file
3. Setting up the window and view layout
4. Applying user preferences and default settings

The document system uses a `HFByteArray` to efficiently store and manipulate binary data, which allows for handling large files without loading them entirely into memory.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DocCtrl as "NSDocumentController"
    participant Doc as "BaseDataDocument"
    participant Controller as "HFController"
    participant FileRef as "HFFileReference"
    participant ByteArray as "HFByteArray"
    
    App->>DocCtrl: openDocumentWithContentsOfURL:
    DocCtrl->>Doc: initWithContentsOfURL:
    Doc->>Doc: readFromURL:ofType:error:
    Doc->>FileRef: initWithPath:error:
    FileRef-->>Doc: fileReference
    Doc->>ByteArray: insertByteSlice:inRange:
    ByteArray-->>Doc: byteArray
    Doc->>Controller: setByteArray:
    Doc->>Doc: windowControllerDidLoadNib:
    Doc->>Doc: setupWindowEnforcingBytesPerLine:
    Doc->>Doc: applyDefaultRepresentersToDisplay
```

Sources: [app/sources/BaseDataDocument.m:534-538](), [app/sources/BaseDataDocument.m:817-840]()

### Representers Management

The document manages various representers that handle different aspects of the UI:

| Representer | Purpose |
|-------------|---------|
| `lineCountingRepresenter` | Displays line numbers |
| `binaryRepresenter` | Shows binary representation |
| `hexRepresenter` | Shows hexadecimal representation |
| `asciiRepresenter` | Shows ASCII/text representation |
| `scrollRepresenter` | Provides vertical scrolling |
| `dataInspectorRepresenter` | Shows data interpretation |
| `statusBarRepresenter` | Shows status information |
| `binaryTemplateRepresenter` | Shows binary template interpretation |
| `textDividerRepresenter` | Divider between text views |
| `columnRepresenter` | Displays column headers |

The document controls which representers are shown and handles their layout:

```swift
- (NSArray *)representers {
    return @[
        lineCountingRepresenter,
        binaryRepresenter,
        hexRepresenter,
        asciiRepresenter,
        scrollRepresenter,
        dataInspectorRepresenter,
        statusBarRepresenter,
        textDividerRepresenter,
        binaryTemplateRepresenter,
        columnRepresenter,
    ];
}
```

Sources: [app/sources/BaseDataDocument.m:180-194](), [app/sources/BaseDataDocument.m:667-678]()

### Operation Views

The document provides several operation views implemented as banners that appear at the top of the document window:

1. **Find/Replace View**: For searching and replacing data
2. **Move Selection View**: For moving the selection by a specified amount
3. **Jump to Offset View**: For jumping to a specific byte offset
4. **Save View**: Shows save progress for large files

These operation views are managed through the `prepareBannerWithView:withTargetFirstResponder:` method that handles their presentation and animation.

Sources: [app/sources/BaseDataDocument.m:766-804]()

## DiffDocument

The `DiffDocument` extends `BaseDataDocument` to provide binary comparison functionality:

```mermaid
flowchart TB
    subgraph "DiffDocument Components"
        direction TB
        DiffDoc["DiffDocument"]
        LeftBytes["leftBytes: HFByteArray"]
        RightBytes["rightBytes: HFByteArray"]
        EditScript["editScript: HFByteArrayEditScript"]
        DiffTable["diffTable: NSTableView"]
        LeftTextView["leftTextView: HFTextView"]
        RightTextView["rightTextView: HFTextView"]
        
        DiffDoc --> LeftBytes
        DiffDoc --> RightBytes
        DiffDoc --> EditScript
        DiffDoc --> DiffTable
        DiffDoc --> LeftTextView
        DiffDoc --> RightTextView
    end
```

Sources: [app/sources/DiffDocument.h:7-31](), [app/sources/DiffDocument.m:44-87]()

### Diff Creation Process

The diff document can be created through several class methods:

1. `compareDocument:againstDocument:`: Compare two entire documents
2. `compareDocument:againstDocument:usingRange:`: Compare portions of two documents
3. `compareFrontTwoDocuments`: Compare the two frontmost documents
4. `compareByteArray:againstByteArray:usingRange:leftFileName:rightFileName:`: Low-level method for direct byte array comparison

When a diff is created, it:
1. Creates left and right byte arrays from the source documents
2. Creates a new DiffDocument to show the comparison
3. Computes differences using `HFByteArrayEditScript`
4. Displays the differences in a split view with synchronized scrolling

Sources: [app/sources/DiffDocument.m:31-87]()

### Diff Navigation

The `DiffDocument` provides specialized navigation capabilities:

1. Showing a table of differences
2. Synchronizing both document views
3. Allowing navigation between differences with keyboard shortcuts
4. Highlighting the current difference being examined

The diff document uses an overlay view to draw connection lines between matching sections in the two documents, making it easier to visualize changes.

Sources: [app/sources/DiffDocument.m:197-252]()

## Document-Controller-Representer Relationship

The document system interacts with the Core UI Framework through a well-defined relationship:

```mermaid
flowchart LR
    subgraph "Document System"
        BaseDataDocument
        DiffDocument
    end
    
    subgraph "Core UI Framework"
        HFController["HFController"]
        Representers["HFRepresenters"]
    end
    
    subgraph "Data Model"
        ByteArray["HFByteArray"]
        FileReference["HFFileReference"]
    end
    
    BaseDataDocument --"creates & configures"--> HFController
    BaseDataDocument --"manages"--> Representers
    DiffDocument --"creates & configures 2x"--> HFController
    HFController --"manages"--> ByteArray
    ByteArray --"may contain"--> FileReference
```

The document is responsible for:
1. Creating and configuring the controller
2. Adding appropriate representers to the controller
3. Managing the layout of representers
4. Handling document-specific operations (open, save, etc.)

The controller is responsible for:
1. Managing the byte array (data model)
2. Coordinating updates between representers
3. Handling editing operations

Sources: [app/sources/BaseDataDocument.m:196-240](), [app/sources/BaseDataDocument.m:495-533]()

## Document State and Persistence

Documents maintain several types of state:

1. **Content state**: The actual binary data being edited
2. **UI state**: Which representers are visible, window size/position
3. **Edit state**: Current edit mode (insert, overwrite, read-only)
4. **Selection state**: Current selection ranges

Some of this state is automatically persisted through NSUserDefaults:

```swift
- (void)saveWindowState {
    if (loadingWindow) {
        return;
    }
    NSInteger bpl = [controller bytesPerLine];
    NSUserDefaults *ud = [NSUserDefaults standardUserDefaults];
    [ud setInteger:bpl forKey:@"BytesPerLine"];
    const NSRect frame = [[self window] frame];
    [ud setDouble:frame.size.height forKey:@"WindowHeight"];
    [ud setObject:NSStringFromPoint(frame.origin) forKey:@"WindowOrigin"];
}
```

The document system also tracks the "clean" state (whether the document has unsaved changes) by monitoring the generation count of the byte array.

Sources: [app/sources/BaseDataDocument.m:452-463](), [app/sources/BaseDataDocument.m:244-281]()

## Live Reloading

The document system supports live reloading, which allows the document to automatically update when the underlying file changes on disk:

```mermaid
sequenceDiagram
    participant FileSystem
    participant Document as "BaseDataDocument"
    participant Timer as "liveReloadTimer"
    participant ByteArray as "HFByteArray"
    
    FileSystem->>FileSystem: File modified
    Timer->>Document: pollLiveReload
    Document->>Document: tryLiveReload
    Document->>FileSystem: Check modification date
    Document->>ByteArray: Update from file if changed
```

Live reloading is managed through a timer and only activated when the user enables it through the appropriate menu item.

Sources: [app/sources/BaseDataDocument.m:58-62](), [app/sources/BaseDataDocument.m:706-712]()

## Extensions and Customization Points

The document system provides several extension points:

1. **Document subclassing**: Creating specialized document types (like `DiffDocument`)
2. **Layout customization**: Controlling which representers are shown
3. **Operation views**: Adding custom operations through banner views
4. **User defaults**: Registering defaults for document appearance and behavior

Each document type can register its own default settings through the `registerDefaultDefaults` class method.

Sources: [app/sources/BaseDataDocument.m:93-139]()

## Relationship to Other Systems

The Document System serves as a bridge between several other components in Hex Fiend:

1. **Core UI Framework** (Section 2): Documents create and configure controllers and representers
2. **Data Model** (Section 4): Documents manage byte arrays and file references
3. **Binary Template System** (Section 5): Documents include the binary template representer

Documents coordinate these systems to provide a cohesive editing experience.

---

# Page: Document Opening and Management

# Document Opening and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/FileDataDocument.m](app/sources/FileDataDocument.m)
- [app/sources/HFClickableTextField.m](app/sources/HFClickableTextField.m)
- [app/sources/HFOpenAccessoryViewController.m](app/sources/HFOpenAccessoryViewController.m)
- [app/sources/MyDocumentController.m](app/sources/MyDocumentController.m)
- [app/sources/OpenDriveWindowController.h](app/sources/OpenDriveWindowController.h)
- [app/sources/OpenDriveWindowController.m](app/sources/OpenDriveWindowController.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)

</details>



This page describes how Hex Fiend opens, loads, and manages different types of binary data sources, including regular files, disk drives, and extended attributes. It covers the document class hierarchy, the opening process flow, and special handling for various data sources.

For information about the data model itself, see [ByteArray and ByteSlice](#4.1).

## Document Architecture

Hex Fiend organizes its document system around a class hierarchy extending from `BaseDataDocument`, which provides common functionality for all document types:

```mermaid
classDiagram
    NSDocument <|-- BaseDataDocument
    BaseDataDocument <|-- FileDataDocument
    BaseDataDocument <|-- DiffDocument
    BaseDataDocument <|-- ExtendedAttributeDataDocument
    
    class NSDocument {
        +makeWindowControllers()
        +readFromURL:ofType:error:
    }
    
    class BaseDataDocument {
        +HFController controller
        +HFLayoutRepresenter layoutRepresenter
        +Various HFRepresenters
        +NSView containerView
        +byteArray()
        +readFromURL:ofType:error:
        +setupWindowEnforcingBytesPerLine:
    }
    
    class FileDataDocument {
        +BOOL requiresOverwriteMode
        +readFromURL:ofType:error:
    }
    
    class DiffDocument {
        +HFByteArray leftBytes
        +HFByteArray rightBytes
        +HFByteArrayEditScript editScript
        +compareDocument:againstDocument:
    }
    
    class ExtendedAttributeDataDocument {
        +initWithAttributeName:forURL:
    }
```

Sources: [app/sources/BaseDataDocument.h:18-136](), [app/sources/FileDataDocument.m:14-50](), [app/sources/DiffDocument.h:7-47]()

- **BaseDataDocument**: The foundation class that manages the HFController, representers, and UI setup
- **FileDataDocument**: Handles regular files from the file system
- **DiffDocument**: Provides functionality for comparing binary data between two documents
- **ExtendedAttributeDataDocument**: Specifically for editing file extended attributes (xattrs)

## Document Opening Process

Hex Fiend provides multiple ways to open binary data, with a flow that handles various input sources:

```mermaid
flowchart TD
    Start["Document Open Request"] --> OpenType{"Open Type"}
    
    OpenType -->|"Regular File"| OpenPanel["NSOpenPanel with\nHFOpenAccessoryViewController"]
    OpenType -->|"Disk Drive"| OpenDrive["OpenDriveWindowController\nshowWindow:"]
    OpenType -->|"Drag & Drop"| DragDrop["performDragOperation:"]
    
    OpenPanel -->|"File Selected"| MakeDoc["makeDocumentWithContentsOfURL:ofType:error:"]
    OpenDrive -->|"Drive Selected"| OpenURL["openURL:completionHandler:"]
    DragDrop -->|"URLs Extracted"| NSDocCtrl["NSDocumentController\nopenDocumentWithContentsOfURL:"]
    
    OpenURL --> NSDocCtrl
    MakeDoc -->|"Normal File"| ReadURL["readFromURL:ofType:error:"]
    MakeDoc -->|"Extended Attribute"| CreateXattr["ExtendedAttributeDataDocument\ninitWithAttributeName:forURL:"]
    
    NSDocCtrl -->|"Before Display"| TransientCheck["Check for Transient Document\ntransientDocumentToReplace"]
    
    TransientCheck -->|"No Transient"| MakeWinCtrls["makeWindowControllers"]
    TransientCheck -->|"Has Transient"| ReplaceTransient["replaceTransientDocument:"]
    
    ReadURL --> ByteArray["Create ByteArray"]
    CreateXattr --> ByteArray
    
    ByteArray --> Controller["Set Controller's ByteArray"]
    
    ReplaceTransient --> AdoptWinCtrl["adoptWindowController:fromTransientDocument:"]
    MakeWinCtrls --> NSWinCtrl["Create NSWindowController with nib"]
    
    AdoptWinCtrl --> SetupWin["setupWindowEnforcingBytesPerLine:"]
    NSWinCtrl --> WinDidLoad["windowControllerDidLoadNib:"]
    
    WinDidLoad --> SetupWin
    
    SetupWin --> ShowWindows["showWindows"]
```

Sources: [app/sources/BaseDataDocument.m:828-839](), [app/sources/OpenDriveWindowController.m:223-249](), [app/sources/BaseDataDocument.m:806-815](), [app/sources/MyDocumentController.m:75-89]()

### Regular File Opening

Files are opened through NSOpenPanel with a custom accessory view controller (`HFOpenAccessoryViewController`) that allows users to choose between opening the file itself or one of its extended attributes.

The open panel includes special options:
- Showing hidden files (enabled by default)
- Resolving aliases (configurable)
- Treating file packages as directories (enabled to allow looking inside bundles)

Sources: [app/sources/MyDocumentController.m:99-110](), [app/sources/HFOpenAccessoryViewController.m:25-32]()

### Disk Drive Opening

Hex Fiend opens disk drives as binary data through the `OpenDriveWindowController`:

1. Uses the DiskArbitration framework to enumerate available drives
2. Displays drives in a table with BSD name, bus, and label information
3. When a drive is selected, attempts to open it via `/dev/[device]`
4. If a block device is busy, offers to open the corresponding character device instead

This feature is hidden when the application is sandboxed, as sandbox restrictions prevent access to raw device files.

Sources: [app/sources/OpenDriveWindowController.m:138-152](), [app/sources/OpenDriveWindowController.m:223-249](), [app/sources/OpenDriveWindowController.m:159-193]()

### Drag and Drop

Files can be dragged and dropped onto Hex Fiend. The `performDragOperation:` method extracts URLs from the pasteboard and opens them as documents.

Sources: [app/sources/BaseDataDocument.m:806-815]()

### Transient Documents

Similar to TextEdit, Hex Fiend implements a "transient document" feature:

1. New, empty documents are marked as transient
2. When a file is opened while a transient document is the only open document
3. The transient document's window is reused for the new document's content
4. This prevents accumulating empty windows when opening files

This is handled by `MyDocumentController` through methods like `transientDocumentToReplace` and `replaceTransientDocument:`.

Sources: [app/sources/MyDocumentController.m:37-47](), [app/sources/MyDocumentController.m:59-73](), [app/sources/MyDocumentController.m:90-97]()

## Byte Array Creation

When a document is opened, the file data is loaded into memory-efficient byte arrays:

```mermaid
flowchart LR
    URL["NSURL (File Path)"] --> FileReference["HFFileReference\ninitWithPath:error:"]
    FileReference --> FileByteSlice["HFFileByteSlice\ninitWithFile:"]
    FileByteSlice --> ByteArray["HFAttributedByteArray\ninsertByteSlice:inRange:"]
    ByteArray --> Controller["HFController\nsetByteArray:"]
    Controller --> Document["BaseDataDocument\ntracking cleanGenerationCount"]
```

Sources: [app/sources/BaseDataDocument.m:817-827](), [app/sources/BaseDataDocument.m:828-839]()

This process:

1. Creates an `HFFileReference` for the file path
2. Creates an `HFFileByteSlice` that efficiently accesses the file
3. Creates an `HFAttributedByteArray` and inserts the byte slice
4. Sets the byte array on the controller
5. Tracks the initial generation count to detect changes

The `HFByteArray` system enables Hex Fiend to handle very large files by only loading portions into memory as needed.

## Window Management

Document windows are created and managed through custom controller classes:

```mermaid
classDiagram
    NSWindowController <|-- MyDocumentWindowController
    NSDocumentController <|-- MyDocumentController
    
    class NSWindowController {
        +windowTitleForDocumentDisplayName:
        +synchronizeWindowTitleWithDocumentName
    }
    
    class MyDocumentWindowController {
        +windowTitleForDocumentDisplayName:
    }
    
    class NSDocumentController {
        +openDocumentWithContentsOfURL:display:completionHandler:
        +makeDocumentWithContentsOfURL:ofType:error:
    }
    
    class MyDocumentController {
        +HFOpenAccessoryViewController openAccessoryController
        +transientDocumentToReplace()
        +replaceTransientDocument:
        +openDocumentWithContentsOfURL:display:completionHandler:
        +makeDocumentWithContentsOfURL:ofType:error:
    }
```

Sources: [app/sources/BaseDataDocument.m:39-56](), [app/sources/MyDocumentController.m:20-123]()

The window setup process follows these steps:

1. `makeWindowControllers` creates a `MyDocumentWindowController` with the appropriate nib
2. `windowControllerDidLoadNib:` calls `setupWindowEnforcingBytesPerLine:`
3. `setupWindowEnforcingBytesPerLine:` creates the layout representer and configures representers based on user defaults
4. The window layout is adjusted to fit the content and user preferences

Sources: [app/sources/BaseDataDocument.m:352-362](), [app/sources/BaseDataDocument.m:535-538](), [app/sources/BaseDataDocument.m:495-533]()

The custom window controller enhances the document title with additional information like edit mode and operation progress.

Sources: [app/sources/BaseDataDocument.m:45-56](), [app/sources/BaseDataDocument.m:302-346]()

## Special Features

### Edit Modes

Documents can be opened in different edit modes depending on file type:

| Mode | Description | Notes |
|------|-------------|-------|
| Insert Mode | New bytes are inserted, pushing existing bytes forward | Default for most files |
| Overwrite Mode | New bytes replace existing bytes | Required for fixed-length device files |
| Read-Only Mode | No editing allowed | Used for privileged files |

The `FileDataDocument` determines if a file requires overwrite mode by checking if it's a fixed-length device.

Sources: [app/sources/FileDataDocument.m:33-37](), [app/sources/FileDataDocument.m:45-48]()

### Live Reload

Hex Fiend can monitor files for changes and automatically reload them:

1. When enabled, a timer periodically calls `pollLiveReload`
2. `tryLiveReload` checks if the file has changed and reloads it if necessary
3. This allows viewing a file in Hex Fiend while it's being modified by another application

Sources: [app/sources/BaseDataDocument.m:59-61](), [app/sources/BaseDataDocument.m:712-713]()

### Progress Tracking

For long-running operations, Hex Fiend provides progress tracking:

1. Operations create a `HFDocumentOperationView` with a progress indicator
2. Progress is shown both in the view and in the window title
3. Users can cancel operations in progress

Sources: [app/sources/BaseDataDocument.m:767-776](), [app/sources/BaseDataDocument.m:778-804](), [app/sources/StretchableProgressIndicator.m:25-99]()

### Special File Handling

Hex Fiend handles several special file types:

| File Type | Handling |
|-----------|----------|
| Block Devices | Attempts to open, falls back to character device if busy |
| Character Devices | Opened directly |
| Extended Attributes | Opened through `ExtendedAttributeDataDocument` |
| Large Files | Efficiently loaded using `HFFileByteSlice` |

This allows Hex Fiend to work with a wide range of binary data sources beyond regular files.

Sources: [app/sources/OpenDriveWindowController.m:159-193](), [app/sources/OpenDriveWindowController.m:235-246](), [app/sources/MyDocumentController.m:113-121]()

---

# Page: Diff Documents

# Diff Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)
- [framework/sources/HFByteArrayEditScript.h](framework/sources/HFByteArrayEditScript.h)
- [framework/sources/HFByteArrayEditScript.m](framework/sources/HFByteArrayEditScript.m)
- [framework/sources/HFByteRangeAttributeArray.h](framework/sources/HFByteRangeAttributeArray.h)
- [framework/sources/HFByteRangeAttributeArray.m](framework/sources/HFByteRangeAttributeArray.m)
- [framework/tests/Framework_Tests.m](framework/tests/Framework_Tests.m)
- [framework/tests/HFTestHashing.h](framework/tests/HFTestHashing.h)
- [framework/tests/HFTestHashing.m](framework/tests/HFTestHashing.m)

</details>



This document describes Hex Fiend's binary diff functionality, which allows users to compare two files or byte arrays to identify differences. The diff system provides visual highlighting of insertions, deletions, and replacements between files, along with navigation controls to easily move between differences.

## Overview of the Diff System

The diff functionality in Hex Fiend enables binary comparison between two documents or byte arrays. It displays both files side-by-side and highlights the differences between them, providing tools to navigate through each change.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI_LeftView["Left Text View"]
        UI_RightView["Right Text View"]
        UI_DiffTable["Diff Table"]
        UI_OverlayView["Diff Overlay View"]
        UI_Scroller["Abstract Space Scroller"]
    end
    
    subgraph "Document Model"
        DiffDoc["DiffDocument"]
        LeftBytes["Left ByteArray"]
        RightBytes["Right ByteArray"]
        EditScript["HFByteArrayEditScript"]
    end
    
    subgraph "Difference Computation"
        EditInstructions["Edit Instructions"]
        RangeAttributes["Byte Range Attributes"]
    end
    
    DiffDoc --> LeftBytes
    DiffDoc --> RightBytes
    DiffDoc --> EditScript
    EditScript --> EditInstructions
    DiffDoc --> UI_LeftView
    DiffDoc --> UI_RightView
    DiffDoc --> UI_DiffTable
    DiffDoc --> UI_OverlayView
    DiffDoc --> UI_Scroller
    EditInstructions --> RangeAttributes
    RangeAttributes --> UI_LeftView
    RangeAttributes --> UI_RightView
```

Sources: [app/sources/DiffDocument.h:1-48](), [app/sources/DiffDocument.m:1-50]()

## Diff Document Architecture

The diff system is built around the `DiffDocument` class, which extends `BaseDataDocument`. Unlike standard documents that operate on a single byte array, `DiffDocument` manages and displays two byte arrays simultaneously.

### Core Components

```mermaid
classDiagram
    BaseDataDocument <|-- DiffDocument
    DiffDocument --> "1" HFByteArrayEditScript : uses
    DiffDocument --> "2" HFByteArray : manages
    DiffDocument --> "1" DiffOverlayView : displays
    DiffDocument --> "2" HFTextView : displays
    DiffDocument --> "1" NSTableView : lists differences
    
    class DiffDocument {
        -HFByteArray leftBytes
        -HFByteArray rightBytes
        -HFByteArrayEditScript editScript
        -NSUInteger focusedInstructionIndex
        -unsigned long long totalAbstractLength
        +initWithLeftByteArray()
        +showInstructionsFromEditScript()
        +updateInstructionOverlayView()
        +setFocusedInstructionIndex()
        +selectInDirection()
    }
    
    class HFByteArrayEditScript {
        -HFByteArray source
        -HFByteArray destination
        -struct HFEditInstruction_t* insns
        +numberOfInstructions()
        +instructionAtIndex()
        +applyToByteArray()
    }
```

Sources: [app/sources/DiffDocument.h:7-48](), [framework/sources/HFByteArrayEditScript.h:25-64]()

### Document Creation Process

The `DiffDocument` class provides several static methods to create diff documents:

1. `compareDocument:againstDocument:` - Compares two documents entirely
2. `compareDocument:againstDocument:usingRange:` - Compares specific ranges within documents
3. `compareFrontTwoDocuments` - Compares the two most recently active documents
4. `compareByteArray:againstByteArray:usingRange:leftFileName:rightFileName:` - Directly compares byte arrays

The initialization flow for a diff document is:

```mermaid
sequenceDiagram
    participant User
    participant FrontEnd as "Menu Command"
    participant DiffDoc as "DiffDocument"
    participant ByteArray as "HFByteArray"
    participant EditScript as "HFByteArrayEditScript"
    
    User->>FrontEnd: Select "Compare Documents"
    FrontEnd->>DiffDoc: compareFrontTwoDocuments
    DiffDoc->>DiffDoc: getFrontTwoDocumentsForDiffing
    DiffDoc->>ByteArray: Extract byte arrays from documents
    DiffDoc->>DiffDoc: initWithLeftByteArray:rightByteArray:
    DiffDoc->>EditScript: Calculate differences
    DiffDoc->>DiffDoc: showInstructionsFromEditScript
    DiffDoc->>DiffDoc: makeWindowControllers
    DiffDoc->>User: Display diff window
```

Sources: [app/sources/DiffDocument.m:31-87]()

## Computing Differences

The core of the diff system is the `HFByteArrayEditScript` class, which computes the differences between two byte arrays. This class uses an optimized algorithm to find the minimal set of changes needed to transform one array into the other.

### Edit Script Generation

The diff computation is initiated through the `kickOffComputeDiff` method, which runs as a background operation to avoid blocking the UI:

```mermaid
flowchart TD
    Start["kickOffComputeDiff"]
    EditScript["Create HFByteArrayEditScript"]
    Progress["Track Progress"]
    Instructions["Process Edit Instructions"]
    Display["Update UI with Results"]
    
    Start --> EditScript
    EditScript --> Progress
    Progress --> Instructions
    Instructions --> Display
    
    subgraph "Background Computation"
        EditScript
        Progress
    end
    
    subgraph "UI Thread"
        Start
        Instructions
        Display
    end
```

Sources: [app/sources/DiffDocument.m:671-735](), [framework/sources/HFByteArrayEditScript.m:260-363]()

### Edit Instructions Structure

The differences are represented as a series of `HFEditInstruction_t` structures, each describing one change:

```
struct HFEditInstruction_t {
    HFRange src;  // Source range to be replaced
    HFRange dst;  // Destination range that replaces it
};
```

- If `src.length > 0` and `dst.length = 0`: This represents a deletion
- If `src.length = 0` and `dst.length > 0`: This represents an insertion
- If both lengths are non-zero: This represents a replacement of content

Sources: [framework/sources/HFByteArrayEditScript.h:25-31]()

## Visualizing Differences

The diff view provides several visual elements to help users understand the differences between files.

### UI Components

```mermaid
flowchart TB
    subgraph "Diff Window"
        LeftView["Left Text View"]
        RightView["Right Text View"]
        TableView["Diff Table"]
        Overlay["Diff Overlay"]
        Scroller["Abstract Space Scroller"]
    end
    
    LeftView --- Overlay
    RightView --- Overlay
    TableView --- LeftView
    TableView --- RightView
    Scroller --- LeftView
    Scroller --- RightView
```

Sources: [app/sources/DiffDocument.m:640-666]()

### Highlighting Mechanism

Differences are highlighted using the `HFByteRangeAttributeArray` system:

1. Each text view has its own attribute array
2. The `kHFAttributeDiffInsertion` attribute is applied to ranges that are unique to each side
3. The `kHFAttributeFocused` attribute is applied to the currently selected difference

```mermaid
sequenceDiagram
    participant DiffDoc as "DiffDocument"
    participant EditScript as "HFByteArrayEditScript"
    participant LeftAttr as "Left ByteRangeAttributeArray"
    participant RightAttr as "Right ByteRangeAttributeArray"
    participant UI as "UI Views"
    
    DiffDoc->>EditScript: instructionAtIndex:
    EditScript->>DiffDoc: Return HFEditInstruction_t
    DiffDoc->>LeftAttr: addAttribute:kHFAttributeFocused range:leftRange
    DiffDoc->>RightAttr: addAttribute:kHFAttributeFocused range:rightRange
    DiffDoc->>UI: updateOverlayViewForLeftRange:rightRange:
    DiffDoc->>UI: updateTableViewSelection
```

Sources: [app/sources/DiffDocument.m:98-134](), [app/sources/DiffDocument.m:202-259](), [framework/sources/HFByteRangeAttributeArray.m:96-103]()

## Navigation and User Interaction

The diff document provides several mechanisms for navigating through differences.

### Navigation Controls

1. **Table View**: Users can click on entries in the diff table to jump to specific differences
2. **Arrow Keys**: Up/Down arrow keys can be used to navigate to the previous/next difference
3. **Scroller**: The custom abstract space scroller allows navigating through the document

```mermaid
stateDiagram-v2
    [*] --> ViewingDiff
    
    state ViewingDiff {
        [*] --> NoDiffSelected
        
        NoDiffSelected --> DiffSelected: Select in table/Use arrow keys
        DiffSelected --> NoDiffSelected: Click elsewhere
        DiffSelected --> DiffSelected: Press Up/Down arrow
    }
    
    ViewingDiff --> [*]: Close document
```

Sources: [app/sources/DiffDocument.m:254-273](), [app/sources/DiffDocument.m:286-339]()

### Synchronization Between Views

A key aspect of the diff system is synchronizing the views to maintain context:

1. The left and right views are synchronized in terms of scrolling position
2. When a difference is selected, both views scroll to show the corresponding changes
3. Selection in one view is propagated to the corresponding location in the other view

Sources: [app/sources/DiffDocument.m:513-583]()

## Abstract Space Representation

The diff document uses an abstract space concept to handle differences in file sizes and structures.

### Abstract Length and Scrolling

```mermaid
flowchart LR
    subgraph "Abstract Space"
        AbstractLength["Total Abstract Length"]
        AbstractPosition["Current Scroll Position"]
    end
    
    subgraph "Left File"
        LeftPos["Left File Position"]
        LeftChanges["Length Changes"]
    end
    
    subgraph "Right File"
        RightPos["Right File Position"]
        RightChanges["Length Changes"]
    end
    
    AbstractPosition --> LeftPos
    AbstractPosition --> RightPos
    LeftChanges --> LeftPos
    RightChanges --> RightPos
```

The abstract space ensures that corresponding sections in both files remain aligned, even when insertions or deletions cause the files to have different lengths. The computation of abstract space involves tracking the cumulative effect of all edits.

Sources: [app/sources/DiffDocument.m:108-130](), [app/sources/DiffDocument.m:396-511]()

## Implementation Details

### Diff Algorithm Efficiency

The `HFByteArrayEditScript` class uses an optimized algorithm based on the Myers diff algorithm, with several key optimizations:

1. **SSE/SIMD Acceleration**: Uses vector instructions for faster comparison when available
2. **Concurrency**: Splits work across multiple threads for large files
3. **Heuristic-Based Approach**: Falls back to heuristics for extremely large files
4. **Memory Efficiency**: Uses a caching system to avoid loading entire files into memory

Sources: [framework/sources/HFByteArrayEditScript.m:174-257](), [framework/sources/HFByteArrayEditScript.m:428-536]()

### Progress Tracking

```mermaid
flowchart TD
    Start["Begin Diff Computation"]
    ShowView["Show Progress View"]
    ComputeDiff["Compute Differences"]
    TrackProgress["Update Progress Indicator"]
    CheckCancel["Check for Cancellation"]
    FinishCalc["Finish Calculation"]
    UpdateUI["Update UI with Results"]
    
    Start --> ShowView
    ShowView --> ComputeDiff
    ComputeDiff --> TrackProgress
    TrackProgress --> CheckCancel
    CheckCancel -->|"Not Cancelled"| ComputeDiff
    CheckCancel -->|"Cancelled"| UpdateUI
    ComputeDiff -->|"Complete"| FinishCalc
    FinishCalc --> UpdateUI
```

Diff computation tracks progress and allows cancellation through the `HFProgressTracker` system, ensuring the interface remains responsive during lengthy comparisons.

Sources: [app/sources/DiffDocument.m:671-735](), [app/sources/StretchableProgressIndicator.m:59-68]()

## Usage Examples

### Creating a Diff Document from Menu Commands

1. Open two documents you want to compare
2. Use the "Compare Front Documents" menu command
3. Navigate through differences using the table view or arrow keys

### Programmatic Diff Creation

```
// Get two documents to compare
NSArray *docs = [DiffDocument getFrontTwoDocumentsForDiffing];
if (docs) {
    // Compare the documents
    [DiffDocument compareDocument:docs[0] againstDocument:docs[1]];
}
```

Sources: [app/sources/DiffDocument.m:79-87]()

## Conclusion

The Diff Documents system in Hex Fiend provides a powerful tool for binary comparison, with an efficient diff algorithm and intuitive visualization. The architecture separates computation from presentation, allowing responsive performance even with large files.

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFByteArray.h](framework/sources/HFByteArray.h)
- [framework/sources/HFByteArray.m](framework/sources/HFByteArray.m)
- [framework/sources/HFByteArray_FindReplace.m](framework/sources/HFByteArray_FindReplace.m)
- [framework/sources/HFByteArray_Internal.h](framework/sources/HFByteArray_Internal.h)
- [framework/sources/HFFunctions.h](framework/sources/HFFunctions.h)
- [framework/sources/HFFunctions.m](framework/sources/HFFunctions.m)
- [framework/sources/HFRepresenterHexTextView.h](framework/sources/HFRepresenterHexTextView.h)
- [framework/sources/HFRepresenterHexTextView.m](framework/sources/HFRepresenterHexTextView.m)
- [framework/sources/HexFiend.h](framework/sources/HexFiend.h)

</details>



Hex Fiend's data model provides an efficient foundation for working with arbitrary-sized binary data. The model enables editing large files without loading them entirely into memory, supporting operations like insertions, deletions, and searches.

For information about how the data model interacts with the UI components, see [Core UI Framework](#2).

## Core Components

The data model consists of these primary components:

```mermaid
flowchart TD
    subgraph "Data Model Components"
        direction TB
        HFByteArray["HFByteArray"] --- HFByteSlice["HFByteSlice"]
        HFByteArray --- HFRangeUtils["Range Utilities (HFRange, HFRangeWrapper, HFRangeSet)"]
        HFByteArray --- HFFileReference["HFFileReference"]
        HFByteArray --- HFByteArrayEditScript["HFByteArrayEditScript"]
    end
```

Sources: [framework/sources/HexFiend.h:42-47](), [framework/sources/HFByteArray.h:34-37]()

### HFByteArray

`HFByteArray` is the principal model class that represents a mutable, resizable array of bytes with a 64-bit length. As an abstract class, it defines an interface that subclasses implement with different storage strategies.

```mermaid
classDiagram
    class HFByteArray {
        <<abstract>>
        -changeLockCounter: NSUInteger
        -changeGenerationCount: NSUInteger
        +length() unsigned long long
        +copyBytes(unsigned char* dst, HFRange range) void
        +insertByteSlice(HFByteSlice* slice, HFRange range) void
        +byteSlices() NSArray*
        +subarrayWithRange(HFRange range) HFByteArray*
        +incrementChangeLockCounter() void
        +decrementChangeLockCounter() void
        +changesAreLocked() BOOL
        +changeGenerationCount() NSUInteger
    }
    
    class HFBTreeByteArray {
        -treeImplementation
    }
    
    class HFAttributedByteArray {
        -byteRangeAttributeArray
    }
    
    HFByteArray <|-- HFBTreeByteArray
    HFByteArray <|-- HFAttributedByteArray
```

Sources: [framework/sources/HFByteArray.h:38-42](), [framework/sources/HFByteArray.h:59-94]()

Key methods in `HFByteArray` include:

#### Data Access
- `length` - Returns the total byte count
- `copyBytes:range:` - Copies bytes to a buffer
- `byteSlices` - Returns the underlying byte slices

#### Modification
- `insertByteSlice:inRange:` - Inserts or replaces bytes
- `deleteBytesInRange:` - Removes bytes
- `subarrayWithRange:` - Creates a new byte array from a range

#### Locking and Change Tracking
- `incrementChangeLockCounter` - Prevents modifications
- `decrementChangeLockCounter` - Allows modifications again
- `changeGenerationCount` - Returns the modification counter

Sources: [framework/sources/HFByteArray.h:59-121]()

### HFByteSlice

`HFByteSlice` represents an immutable array of bytes. Different subclasses source data from different storage types:

```mermaid
classDiagram
    class HFByteSlice {
        <<abstract>>
        +length() unsigned long long
        +copyBytes(unsigned char* dst, HFRange range) void
    }
    
    class HFFileByteSlice {
        -fileReference: HFFileReference*
        -range: HFRange
    }
    
    class HFFullMemoryByteSlice {
        -data: NSData*
    }
    
    class HFSharedMemoryByteSlice {
        -sharedMemory
    }
    
    HFByteSlice <|-- HFFileByteSlice
    HFByteSlice <|-- HFFullMemoryByteSlice
    HFByteSlice <|-- HFSharedMemoryByteSlice
```

Sources: [framework/sources/HexFiend.h:80-87]()

### Composition Relationship

An `HFByteArray` is composed of multiple `HFByteSlice` objects, which allows efficient representation of data from different sources.

```mermaid
flowchart TD
    subgraph "HFByteArray Structure"
        direction LR
        array["HFByteArray"] --- slice1["HFFileByteSlice"]
        array --- slice2["HFFullMemoryByteSlice"]
        array --- slice3["HFFileByteSlice"]
        array --- slice4["HFFullMemoryByteSlice"]
    end
    
    file1["File Data"] --- slice1
    memory1["Memory Data"] --- slice2
    file2["File Data"] --- slice3
    memory2["Memory Data"] --- slice4
```

Sources: [framework/sources/HFByteArray.h:71-77](), [framework/sources/HFByteArray.m:45-59]()

## Range Utilities

Hex Fiend defines several types and utilities for working with byte ranges.

### HFRange

`HFRange` is a structure similar to `NSRange` but using 64-bit integers:

```c
typedef struct _HFRange {
    unsigned long long location;
    unsigned long long length;
} HFRange;
```

Sources: [framework/sources/HFFunctions.h:15-19]()

### Range Operations

Hex Fiend provides numerous functions for manipulating ranges:

```mermaid
flowchart LR
    subgraph "Range Utility Functions"
        direction TB
        make["HFRangeMake(loc, len)"] --> equals["HFRangeEqualsRange(a, b)"]
        equals --> max["HFMaxRange(a)"]
        max --> loc["HFLocationInRange(loc, range)"]
        loc --> sub["HFRangeIsSubrangeOfRange(needle, haystack)"]
        sub --> intersects["HFIntersectsRange(a, b)"]
        intersects --> union["HFUnionRange(a, b)"]
        union --> intersection["HFIntersectionRange(a, b)"]
    end
```

Sources: [framework/sources/HFFunctions.h:17-291]()

### HFRangeWrapper and HFRangeSet

For working with ranges as objects, Hex Fiend provides:

```mermaid
classDiagram
    class HFRangeWrapper {
        +HFRange range
        +HFRange() HFRange
        +withRange(HFRange range) HFRangeWrapper*
        +withRanges(const HFRange* ranges, NSUInteger count) NSArray*
        +organizeAndMergeRanges(NSArray* inputRanges) NSArray*
    }
    
    class HFRangeSet {
        -CFMutableArrayRef array
        +addRange(HFRange range) void
        +removeRange(HFRange range) void
        +clipToRange(HFRange range) void
        +containsAllRange(HFRange range) BOOL
        +overlapsAnyRange(HFRange range) BOOL
        +spanningRange() HFRange
    }
```

Sources: [framework/sources/HFFunctions.h:474-547]()

## Search Algorithms

Hex Fiend implements multiple search algorithms for finding patterns in the data:

```mermaid
flowchart TD
    subgraph "Search Algorithm Selection"
        start["indexOfBytesEqualToBytes:inRange:searchingForwards:trackingProgress:"]
        
        caseCheck{"Case-insensitive?"}
        lengthCheck{"Pattern length?"}
        
        naive["_byteSearchNaive: Byte-by-byte comparison"]
        boyer["_byteSearchBoyerMoore: Efficient pattern matching"]
        rolling["_byteSearchRollingHash: For very large patterns"]
        single["_byteSearchSingle: Optimized for single byte"]
        
        start --> caseCheck
        caseCheck -- "Yes" --> naive
        caseCheck -- "No" --> lengthCheck
        lengthCheck -- "1 byte" --> single
        lengthCheck -- "≤ 1MB" --> boyer
        lengthCheck -- "> 1MB" --> rolling
    end
```

Sources: [framework/sources/HFByteArray.m:131-151](), [framework/sources/HFByteArray_FindReplace.m:17-535]()

The search algorithm is selected based on:
- Whether case-insensitive search is enabled
- The length of the search pattern
- Memory efficiency considerations

The Boyer-Moore algorithm (for patterns ≤ 1MB) creates jump tables to skip unnecessary comparisons, while the rolling hash algorithm (for patterns > 1MB) uses a hash function to efficiently compare pattern candidates.

Sources: [framework/sources/HFByteArray_FindReplace.m:143-309](), [framework/sources/HFByteArray_FindReplace.m:434-535]()

## Change Management

`HFByteArray` includes mechanisms for preventing modifications and tracking changes:

```mermaid
stateDiagram-v2
    subgraph "HFByteArray Change Management"
        [*] --> Unlocked
        
        state Unlocked {
            [*] --> Gen1["Generation 1"]
            Gen1 --> Gen2["Generation 2"] : Modification
            Gen2 --> Gen3["Generation 3"] : Modification
        }
        
        Unlocked --> Locked : incrementChangeLockCounter
        Locked --> Unlocked : decrementChangeLockCounter
        
        state Locked {
            [*] --> LockedState["Modification Attempts Raise Exception"]
        }
    end
```

Sources: [framework/sources/HFByteArray.m:201-232]()

### Generation Count

The generation count is incremented whenever the byte array changes:
1. It starts at 0
2. `incrementGenerationOrRaiseIfLockedForSelector:` increments it during modification
3. External objects can check `changeGenerationCount` to detect changes
4. If locked, modification attempts raise an exception

Sources: [framework/sources/HFByteArray.h:114-121](), [framework/sources/HFByteArray.m:225-232]()

## File I/O

The `HFByteArray(HFFileWriting)` category provides methods for interacting with files:

```mermaid
flowchart TB
    subgraph "File I/O Process"
        write["writeToFile:trackingProgress:error:"]
        ranges["rangesOfFileModifiedIfSavedToFile:"]
        clear["clearDependenciesOnRanges:inFile:hint:"]
        
        write --> ranges
        ranges --> fileOps["File System Operations"]
        fileOps --> result["Result (Success/Failure)"]
        
        clear --> deps["Update Internal Dependencies"]
    end
```

Sources: [framework/sources/HFByteArray.h:142-167]()

The file I/O system efficiently handles:
- Writing to files that may also be sources for byte slices
- Determining which ranges would be modified by a save operation
- Breaking dependencies on file ranges to support operations like saving

## Implementation Details

### Insertion and Modification

When bytes are inserted or modified, `HFByteArray` manages the underlying byte slices efficiently:

```mermaid
sequenceDiagram
    participant Client
    participant ByteArray as HFByteArray
    participant ByteSlice as HFByteSlice
    
    Client->>ByteArray: insertByteSlice:inRange:
    ByteArray->>ByteArray: incrementGenerationOrRaiseIfLockedForSelector:
    ByteArray->>ByteArray: Update internal structure
    ByteArray-->>Client: Done
    
    Client->>ByteArray: deleteBytesInRange:
    ByteArray->>ByteArray: Insert empty slice to replace range
    ByteArray-->>Client: Done
```

Sources: [framework/sources/HFByteArray.m:84-107]()

### Data Access

`HFByteArray` provides methods to efficiently access the underlying data:

```mermaid
sequenceDiagram
    participant Client
    participant ByteArray as HFByteArray
    participant ByteSlice as HFByteSlice
    
    Client->>ByteArray: copyBytes:range:
    loop For each slice containing part of the range
        ByteArray->>ByteSlice: copyBytes:range:
        ByteSlice-->>ByteArray: Copied bytes
    end
    ByteArray-->>Client: Complete buffer
```

Sources: [framework/sources/HFByteArray.h:62-64]()

## Integration with MVC Architecture

The data model integrates with the rest of Hex Fiend's MVC architecture:

```mermaid
flowchart TD
    subgraph "MVC Integration"
        direction TB
        
        subgraph Model["Model Layer"]
            HFByteArray["HFByteArray"]
            HFByteSlice["HFByteSlice"]
        end
        
        subgraph Controller["Controller Layer"]
            HFController["HFController"]
        end
        
        subgraph View["View Layer"]
            HFRepresenters["HFRepresenter System"]
        end
        
        HFController --> HFByteArray
        HFController --> HFRepresenters
    end
```

Sources: [System architecture diagrams in context]

## Summary

Hex Fiend's data model provides a flexible, efficient foundation for binary data manipulation:

- `HFByteArray` provides a consistent interface for byte manipulation
- `HFByteSlice` enables efficient data storage from multiple sources
- Range utilities offer powerful operations for working with byte ranges
- Multiple search algorithms efficiently find patterns in the data
- Change management features track modifications and prevent concurrent changes
- File I/O capabilities allow efficient reading and writing of large files

This design allows Hex Fiend to efficiently handle files of any size while providing a consistent interface to the application.

---

# Page: ByteArray and ByteSlice

# ByteArray and ByteSlice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFByteArray.h](framework/sources/HFByteArray.h)
- [framework/sources/HFByteArray.m](framework/sources/HFByteArray.m)
- [framework/sources/HFByteArray_FindReplace.m](framework/sources/HFByteArray_FindReplace.m)
- [framework/sources/HFByteArray_Internal.h](framework/sources/HFByteArray_Internal.h)
- [framework/sources/HFByteSlice.h](framework/sources/HFByteSlice.h)
- [framework/sources/HFByteSlice.m](framework/sources/HFByteSlice.m)
- [framework/sources/HFFileByteSlice.m](framework/sources/HFFileByteSlice.m)
- [framework/sources/HFFileReference.h](framework/sources/HFFileReference.h)
- [framework/sources/HFFileReference.m](framework/sources/HFFileReference.m)
- [framework/sources/HFSharedMemoryByteSlice.h](framework/sources/HFSharedMemoryByteSlice.h)
- [framework/sources/HFSharedMemoryByteSlice.m](framework/sources/HFSharedMemoryByteSlice.m)
- [framework/sources/HexFiend.h](framework/sources/HexFiend.h)

</details>



ByteArray and ByteSlice form the core of Hex Fiend's data model, providing efficient manipulation of binary data with minimal memory usage. This document explains these foundational classes, their relationships, and how they enable Hex Fiend to edit arbitrarily large files without loading the entire file into memory.

For information about file I/O operations, see [File I/O System](#4.3). For information about how the UI interacts with the data model, see [HFController and Representers](#2.1).

## Overview and Architecture

ByteArray and ByteSlice are abstract base classes designed to represent binary data. ByteArray is mutable and contains a collection of immutable ByteSlices. This architecture allows the editor to handle large files efficiently by only loading the necessary portions into memory.

### Class Hierarchy

```mermaid
classDiagram
    HFByteArray <|-- HFBTreeByteArray
    HFByteArray <|-- HFFullMemoryByteArray
    HFByteArray <|-- HFAttributedByteArray
    HFByteSlice <|-- HFFileByteSlice
    HFByteSlice <|-- HFSharedMemoryByteSlice
    HFByteSlice <|-- HFFullMemoryByteSlice
    
    class HFByteArray {
        +length() unsigned long long
        +copyBytes(dst, range) void
        +insertByteSlice(slice, range) void
        +deleteBytesInRange(range) void
        +byteSlices() NSArray
        +changeGenerationCount() NSUInteger
    }
    
    class HFByteSlice {
        +length() unsigned long long
        +copyBytes(dst, range) void
        +subsliceWithRange(range) HFByteSlice
        +isSourcedFromFile() BOOL
    }
    
    class HFFileByteSlice {
        -fileReference: HFFileReference
        -offset: unsigned long long
        -length: unsigned long long
    }
    
    class HFSharedMemoryByteSlice {
        -data: NSMutableData
        -offset: NSUInteger
        -length: NSUInteger
        -inlineTail: unsigned char[]
    }
```

Sources: [framework/sources/HexFiend.h:20-89](), [framework/sources/HFByteArray.h:1-40](), [framework/sources/HFByteSlice.h:14-44]()

### Relationship Between ByteArray and ByteSlice

```mermaid
flowchart TD
    subgraph "ByteArray System (Mutable)"
        direction TB
        ByteArray["`HFByteArray`"]
        ByteArray --> Slice1["`HFByteSlice 1`"]
        ByteArray --> Slice2["`HFByteSlice 2`"]
        ByteArray --> SliceN["`HFByteSlice N`"]
    end
    
    subgraph "ByteSlice Sources (Immutable)"
        direction TB
        Slice1 -.- FileSlice["`HFFileByteSlice\n(File-backed data)`"]
        Slice2 -.- MemorySlice["`HFSharedMemoryByteSlice\n(Memory-backed data)`"]
    end
    
    FileSlice --> FileRef["`HFFileReference`"]
    MemorySlice --> MemData["`NSMutableData`"]
```

Sources: [framework/sources/HFByteArray.h:20-35](), [framework/sources/HFByteSlice.h:14-20]()

## HFByteArray

HFByteArray is the primary mutable data structure in Hex Fiend. It represents a 64-bit addressable array of bytes, somewhat analogous to a very large NSMutableData.

### Key Characteristics

- Abstract class (cannot be instantiated directly)
- Manages a sequence of HFByteSlice objects
- Supports insertions, deletions, and modifications
- Uses a generation count for tracking changes
- Provides change locking to prevent modifications when needed

### Core Methods

```
// Basic operations
- (unsigned long long)length;
- (void)copyBytes:(unsigned char *)dst range:(HFRange)range;
- (NSArray *)byteSlices;
- (NSEnumerator *)byteSliceEnumerator;

// Modification operations
- (void)insertByteSlice:(HFByteSlice *)slice inRange:(HFRange)range;
- (void)insertByteArray:(HFByteArray *)array inRange:(HFRange)range;
- (void)deleteBytesInRange:(HFRange)range;

// Change management
- (void)incrementChangeLockCounter;
- (void)decrementChangeLockCounter;
- (BOOL)changesAreLocked;
- (NSUInteger)changeGenerationCount;
```

Sources: [framework/sources/HFByteArray.h:59-120](), [framework/sources/HFByteArray.m:14-40]()

### ByteArray Implementation Details

1. **Abstract Base Class**: HFByteArray itself is abstract and will raise an exception if instantiated directly:

```mermaid
flowchart LR
    Client["`Client Code`"] -- "HFByteArray alloc/init" --> Check{"`Check class`"}
    Check -- "Is HFByteArray" --> Exception["`Raise Exception`"]
    Check -- "Is Subclass" --> Create["`Create Instance`"]
```

2. **Change Tracking**: Each ByteArray maintains a generation count that's incremented when the array is modified, allowing dependent objects to detect changes:

```mermaid
flowchart TD
    Start["`Begin Operation`"] --> Locked{"`Changes Locked?`"}
    Locked -- "Yes" --> Exception["`Raise Exception`"]
    Locked -- "No" --> Increment["`Increment Generation Count`"]
    Increment --> Modify["`Perform Modification`"]
```

Sources: [framework/sources/HFByteArray.m:15-40](), [framework/sources/HFByteArray.m:201-232]()

## HFByteSlice

HFByteSlice represents an immutable sequence of bytes. It's an abstract class with concrete subclasses for different data sources.

### Key Characteristics

- Abstract class (must be subclassed)
- Immutable (cannot be modified after creation)
- Provides random access to its bytes
- Has a well-defined length

### Core Methods

```
- (unsigned long long)length;
- (void)copyBytes:(unsigned char *)dst range:(HFRange)range;
- (HFByteSlice *)subsliceWithRange:(HFRange)range;
- (HFByteSlice *)byteSliceByAppendingSlice:(HFByteSlice *)slice;
- (BOOL)isSourcedFromFile;
```

Sources: [framework/sources/HFByteSlice.h:23-42](), [framework/sources/HFByteSlice.m:14-26]()

### ByteSlice Implementations

#### HFFileByteSlice

Represents bytes sourced from a file:

- Wraps an HFFileReference with an offset and length
- Reads data from disk only when requested
- Returns its source file and range when queried

```mermaid
flowchart LR
    Client["`Client Code`"] -- "copyBytes(range)" --> FileSlice["`HFFileByteSlice`"]
    FileSlice -- "readBytes(offset, length)" --> FileRef["`HFFileReference`"]
    FileRef -- "pread()" --> OS["`Operating System`"]
    OS -- "File Data" --> FileRef
    FileRef -- "Bytes" --> FileSlice
    FileSlice -- "Bytes" --> Client
```

Sources: [framework/sources/HFFileByteSlice.m:16-41](), [framework/sources/HFFileReference.m:263-316]()

#### HFSharedMemoryByteSlice

Represents bytes stored in memory:

- Uses NSMutableData as backing store
- Can share backing data between multiple instances
- Includes optimization for "tails" (small amounts of data stored inline)
- Provides efficient appending without copying entire data

```mermaid
flowchart TD
    subgraph "HFSharedMemoryByteSlice"
        direction LR
        BackingData["`NSMutableData\n(Shared)`"]
        Offset["`offset`"]
        Length["`length`"]
        InlineTail["`inlineTail\n(15 bytes max)`"]
    end
    
    Client["`Client Code`"] -- "copyBytes(range)" --> Locate{"`Determine location`"}
    Locate -- "In main data" --> BackingData -- "Return bytes" --> Client
    Locate -- "In inline tail" --> InlineTail -- "Return bytes" --> Client
```

Sources: [framework/sources/HFSharedMemoryByteSlice.h:19-25](), [framework/sources/HFSharedMemoryByteSlice.m:19-67](), [framework/sources/HFSharedMemoryByteSlice.m:75-94]()

## Large File Handling

The key benefit of Hex Fiend's ByteArray and ByteSlice architecture is efficient handling of large files without loading them entirely into memory.

```mermaid
flowchart LR
    subgraph "File (Potentially GB/TB in size)"
        direction TB
        FullFile["`Complete File`"]
    end
    
    subgraph "Memory Usage (Minimal)"
        direction TB
        VisibleSlice["`HFFileByteSlice\n(Currently Visible Region)`"]
        ModifiedSlice["`HFSharedMemoryByteSlice\n(Edited Content)`"]
        FileReference["`HFFileReference\n(File Handle)`"]
    end
    
    FullFile -->|"Only references via handle"| FileReference
    FileReference -->|"Loads on demand"| VisibleSlice
    FileReference -->|"Provides context for"| ModifiedSlice
```

### Memory Efficiency Features

1. **On-demand Loading**: ByteSlices only load data when explicitly requested
2. **Shared References**: Multiple ByteSlices can share the same FileReference
3. **Modified Data Management**: ByteArray tracks original and modified data separately
4. **Intelligent Slicing**: The system avoids large memory allocations by working with slices

Sources: [framework/sources/HexFiend.h:5-7](), [framework/sources/HFFileByteSlice.m:33-40]()

## Operations and Usage Patterns

### Reading Data

When data is read from a ByteArray, the request is delegated to the underlying ByteSlices:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant BA as "HFByteArray"
    participant BS1 as "HFByteSlice 1"
    participant BS2 as "HFByteSlice 2"
    participant FR as "HFFileReference"
    
    Client->>BA: copyBytes(buffer, range)
    BA->>BA: Find slice(s) containing range
    BA->>BS1: copyBytes(buffer, subrange1)
    BS1->>FR: readBytes(offset, length)
    FR-->>BS1: Bytes from file
    BS1-->>BA: Bytes
    BA->>BS2: copyBytes(buffer+offset, subrange2)
    BS2-->>BA: Bytes
    BA-->>Client: Complete buffer
```

Sources: [framework/sources/HFByteArray.m:41-42](), [framework/sources/HFFileByteSlice.m:35-40](), [framework/sources/HFSharedMemoryByteSlice.m:75-94]()

### Writing Data

Modifying a ByteArray involves creating or inserting ByteSlices:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant BA as "HFByteArray"
    participant BS as "HFByteSlice"
    
    Client->>BA: insertByteSlice(slice, range)
    BA->>BA: incrementGenerationOrRaiseIfLocked()
    BA->>BA: Insert the slice
    BA-->>Client: Done
    
    Client->>BA: deleteBytesInRange(range)
    BA->>BS: Create empty ByteSlice
    BA->>BA: insertByteSlice(emptySlice, range)
    BA-->>Client: Done
```

Sources: [framework/sources/HFByteArray.m:42-43](), [framework/sources/HFByteArray.m:103-107]()

### Search Operations

ByteArray implements several search algorithms:

1. **Single Byte**: Fast search for a single byte value
2. **Boyer-Moore**: Efficient algorithm for small to medium patterns
3. **Rolling Hash**: Algorithm used for very large patterns
4. **Case-Insensitive**: Special handling for case-insensitive searches

Sources: [framework/sources/HFByteArray.m:131-151](), [framework/sources/HFByteArray_FindReplace.m:11-535]()

## Implementation Optimizations

### Shared Memory Management in HFSharedMemoryByteSlice

1. **Inline Tail Buffer**: The class reserves 15 bytes of inline storage for small data or the end of larger data blocks
2. **Smart Appending**: The `byteSliceByAppendingSlice:` method can efficiently combine slices without copying all data
3. **Buffer Reuse**: When appending, the class intelligently determines whether to use existing buffer space

Sources: [framework/sources/HFSharedMemoryByteSlice.h:19-25](), [framework/sources/HFSharedMemoryByteSlice.m:132-203]()

### File I/O Optimizations

1. **Non-caching I/O**: HFFileReference uses F_NOCACHE for better performance with large files
2. **Block Device Handling**: Special handling for block devices ensures reads are properly aligned
3. **Direct Seek and Read**: Uses pread() to avoid seek+read race conditions

Sources: [framework/sources/HFFileReference.m:105-111](), [framework/sources/HFFileReference.m:263-316]()

## Thread Safety Considerations

1. ByteArray and ByteSlice follow standard non-concurrent data structure rules:
   - Safe to read concurrently from multiple threads
   - Not safe to read while being modified from another thread
   - Not safe to modify simultaneously from multiple threads

2. ByteArray provides locking to help prevent modifications:
   - `incrementChangeLockCounter` prevents modifications
   - `decrementChangeLockCounter` allows modifications again
   - Modification methods check the lock counter before proceeding

Sources: [framework/sources/HFByteArray.h:32-34](), [framework/sources/HFByteArray.m:201-232]()

---

# Page: Range Functions and Utilities

# Range Functions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFByteArrayEditScript.h](framework/sources/HFByteArrayEditScript.h)
- [framework/sources/HFByteArrayEditScript.m](framework/sources/HFByteArrayEditScript.m)
- [framework/sources/HFByteRangeAttributeArray.h](framework/sources/HFByteRangeAttributeArray.h)
- [framework/sources/HFByteRangeAttributeArray.m](framework/sources/HFByteRangeAttributeArray.m)
- [framework/sources/HFFunctions.h](framework/sources/HFFunctions.h)
- [framework/sources/HFFunctions.m](framework/sources/HFFunctions.m)
- [framework/sources/HFRepresenterHexTextView.h](framework/sources/HFRepresenterHexTextView.h)
- [framework/sources/HFRepresenterHexTextView.m](framework/sources/HFRepresenterHexTextView.m)
- [framework/tests/Framework_Tests.m](framework/tests/Framework_Tests.m)
- [framework/tests/HFTestHashing.h](framework/tests/HFTestHashing.h)
- [framework/tests/HFTestHashing.m](framework/tests/HFTestHashing.m)

</details>



The Range Functions and Utilities in Hex Fiend provide a comprehensive framework for working with byte ranges in binary data. These utilities are fundamental to core operations such as selection, searching, diffing, and attribute management. This page documents the range-related types, functions, and classes that serve as building blocks for efficiently manipulating large binary files.

For information about the byte arrays that utilize these range utilities, see [ByteArray and ByteSlice](4.1).

## HFRange Structure

The foundation of Hex Fiend's range handling is the `HFRange` structure, which uses 64-bit unsigned integers to handle files larger than 4GB:

```c
typedef struct {
    unsigned long long location;
    unsigned long long length;
} HFRange;
```

A constant for the empty range is also provided:
```c
#define HFZeroRange (HFRange){0, 0}
```

Sources: [framework/sources/HFFunctions.h:14-19]()

## Range Functions

Hex Fiend includes numerous utility functions for working with ranges, designed to handle edge cases and avoid integer overflow when dealing with large files.

### Basic Range Operations

| Function | Description |
|----------|-------------|
| `HFRangeMake(loc, len)` | Creates an HFRange |
| `HFLocationInRange(location, range)` | Checks if a location is within a range |
| `HFRangeEqualsRange(a, b)` | Tests if two ranges are equal |
| `HFMaxRange(range)` | Returns the maximum position (location + length) |
| `HFRangeToString(range)` | Converts a range to a string representation |

### Range Relationship Functions

| Function | Description |
|----------|-------------|
| `HFRangeIsSubrangeOfRange(needle, haystack)` | Tests if needle is contained within haystack |
| `HFIntersectsRange(a, b)` | Checks if two ranges share any positions |
| `HFRangeExtendsPastRange(a, b)` | Checks if the end of range a extends past the end of b |

### Range Transformations

| Function | Description |
|----------|-------------|
| `HFUnionRange(a, b)` | Returns a range containing both input ranges |
| `HFIntersectionRange(a, b)` | Returns the overlap between two ranges |
| `HFRangeSplitAboutSubrange(range, subrange, outPrefix, outSuffix)` | Splits a range around a subrange |

Sources: [framework/sources/HFFunctions.h:17-291]()

## Range Operations Diagram

```mermaid
flowchart TD
    subgraph "Range Operations"
        direction LR
        range1["HFRange A {100, 50}"]
        range2["HFRange B {130, 40}"]
        range3["HFRange C {200, 30}"]

        subgraph "Results"
            direction TB
            op1["HFIntersectsRange(A, B) = true"]
            op2["HFIntersectsRange(A, C) = false"]
            op3["HFUnionRange(A, B) = {100, 70}"]
            op4["HFIntersectionRange(A, B) = {130, 20}"]
            op5["HFRangeIsSubrangeOfRange(B, A) = false"]
        end
    end
```

## Safe Integer Operations

Hex Fiend provides specialized functions for safe integer operations, crucial when dealing with very large files:

| Function | Description |
|----------|-------------|
| `HFSumDoesNotOverflow(a, b)` | Checks if a + b would overflow |
| `HFSum(a, b)` | Returns a + b, asserting on overflow |
| `HFSumIntSaturate(a, b)` | Returns a + b, saturating at maximum value |
| `HFSubtract(a, b)` | Returns a - b, asserting on underflow |
| `HFProductDoesNotOverflow(a, b)` | Checks if a * b would overflow |
| `HFProductULL(a, b)` | Returns a * b, asserting on overflow |
| `HFRoundUpToMultiple(a, b)` | Returns smallest multiple of b ≥ a |

Sources: [framework/sources/HFFunctions.h:55-152]()

## HFRangeWrapper

`HFRangeWrapper` is an object wrapper for HFRange that allows ranges to be stored in collections like NSArray:

```objc
@interface HFRangeWrapper : NSObject <NSCopying>
    // Public HFRange struct
    @public
    HFRange range;
    
    // Returns the encapsulated HFRange
    - (HFRange)HFRange;
    
    // Factory methods
    + (HFRangeWrapper *)withRange:(HFRange)range;
    + (NSArray *)withRanges:(const HFRange *)ranges count:(NSUInteger)count;
    
    // Range processing method
    + (NSArray *)organizeAndMergeRanges:(NSArray *)inputRanges;
@end
```

The `organizeAndMergeRanges:` method is particularly useful, as it sorts and merges overlapping ranges in an array.

Sources: [framework/sources/HFFunctions.h:474-494](), [framework/sources/HFFunctions.m:4-85]()

## HFRangeSet

`HFRangeSet` provides a more sophisticated representation of a set of ranges with optimized operations:

```mermaid
flowchart TD
    subgraph "HFRangeSet Operations"
        direction TB
        set["HFRangeSet with {10, 20} and {50, 30}"]
        
        subgraph "Methods"
            direction LR
            add["addRange: {25, 15}"]
            remove["removeRange: {15, 10}"]
            clip["clipToRange: {0, 40}"]
            toggle["toggleRange: {40, 20}"]
        end
        
        subgraph "Results"
            direction TB
            res1["Result: {10, 30}, {50, 30}"]
            res2["Result: {10, 5}, {50, 30}"]
            res3["Result: {10, 20}"]
            res4["Result: {10, 20}, {40, 10}, {60, 20}"]
        end
    end
    
    set --> add --> res1
    set --> remove --> res2
    set --> clip --> res3
    set --> toggle --> res4
```

The `HFRangeSet` class maintains a set of non-overlapping ranges, internally represented using "fenceposts":

```objc
@interface HFRangeSet : NSObject <NSCopying, NSSecureCoding>
    // Creation methods
    + (HFRangeSet *)withRange:(HFRange)range;
    + (HFRangeSet *)withRanges:(const HFRange *)ranges count:(NSUInteger)count;
    
    // Modification methods
    - (void)addRange:(HFRange)range;            // Union with range
    - (void)removeRange:(HFRange)range;         // Subtract range
    - (void)clipToRange:(HFRange)range;         // Intersect with range
    - (void)toggleRange:(HFRange)range;         // Symmetric difference
    
    // Query methods
    - (BOOL)containsAllRange:(HFRange)range;    // Is range fully contained?
    - (BOOL)overlapsAnyRange:(HFRange)range;    // Does range overlap any part?
    - (HFRange)spanningRange;                   // Range covering entire set
    - (BOOL)isEmpty;                            // Is the set empty?
@end
```

Sources: [framework/sources/HFFunctions.h:496-546](), [framework/sources/HFFunctions.m:87-541]()

## Byte Range Attributes

The `HFByteRangeAttributeArray` classes provide functionality for associating named attributes with byte ranges, used for features like highlighting, bookmarks, and diff visualization:

```objc
@interface HFByteRangeAttributeArray : NSObject <NSMutableCopying>
    // Query methods
    - (NSSet *)attributesAtIndex:(unsigned long long)index length:(unsigned long long *)length;
    - (NSSet *)attributesInRange:(HFRange)range;
    - (HFRange)rangeOfAttribute:(NSString *)attribute;
    
    // Modification methods
    - (void)addAttribute:(NSString *)attributeName range:(HFRange)range;
    - (void)removeAttribute:(NSString *)attributeName range:(HFRange)range;
    - (void)removeAttribute:(NSString *)attributeName;
    
    // Content change notification
    - (void)byteRange:(HFRange)srcRange wasReplacedByBytesOfLength:(unsigned long long)replacementLength;
@end
```

Two implementations are provided:
- `HFNaiveByteRangeAttributeArray`: Simple implementation for smaller files
- `HFAnnotatedTreeByteRangeAttributeArray`: Tree-based implementation for better performance with many attributes

Sources: [framework/sources/HFByteRangeAttributeArray.h:15-65](), [framework/sources/HFByteRangeAttributeArray.m:62-93]()

## Edit Script System

The `HFByteArrayEditScript` class uses range utilities to efficiently represent and apply differences between byte arrays:

```mermaid
flowchart LR
    subgraph "HFByteArrayEditScript"
        direction TB
        source["Source ByteArray"]
        dest["Destination ByteArray"]
        script["Edit Script"]
        
        subgraph "EditInstruction_t[]"
            direction TB
            ins1["src:{10,5}, dst:{10,3}"]
            ins2["src:{20,0}, dst:{18,2}"]
            ins3["src:{30,10}, dst:{30,0}"]
        end
        
        subgraph "Operations"
            direction TB
            op1["Replace 5 bytes with 3 bytes"]
            op2["Insert 2 bytes"]
            op3["Delete 10 bytes"]
        end
    end
    
    source & dest --> script
    script --> ins1 & ins2 & ins3
    ins1 --> op1
    ins2 --> op2
    ins3 --> op3
```

The edit script system consists of:

```objc
// Edit instruction structure
struct HFEditInstruction_t {
    HFRange src;  // Source range to be replaced
    HFRange dst;  // Destination range that does the replacing
};

// Edit script class
@interface HFByteArrayEditScript : NSObject
    // Create an edit script from two byte arrays
    - (instancetype)initWithDifferenceFromSource:(HFByteArray *)src
                                  toDestination:(HFByteArray *)dst
                                    onlyReplace:(BOOL)onlyReplace
                             skipOneByteMatches:(BOOL)skipOneByteMatches
                               trackingProgress:(HFProgressTracker *)progressTracker;
    
    // Apply the edit script to transform a byte array
    - (void)applyToByteArray:(HFByteArray *)byteArray;
    
    // Access the instructions
    - (NSUInteger)numberOfInstructions;
    - (struct HFEditInstruction_t)instructionAtIndex:(NSUInteger)index;
@end
```

The implementation uses an optimized diff algorithm that identifies matching "snakes" of bytes and constructs a minimal set of edit instructions.

Sources: [framework/sources/HFByteArrayEditScript.h:16-66](), [framework/sources/HFByteArrayEditScript.m:260-736]()

## Usage Examples

### Range Relationship Testing

```objc
HFRange outer = HFRangeMake(100, 100);
HFRange inner = HFRangeMake(120, 50);
HFRange separate = HFRangeMake(300, 50);

BOOL isSubrange = HFRangeIsSubrangeOfRange(inner, outer);    // YES
BOOL intersects1 = HFIntersectsRange(inner, outer);         // YES
BOOL intersects2 = HFIntersectsRange(outer, separate);      // NO
```

### Merging Overlapping Ranges

```objc
// Create array of range wrappers
NSArray *ranges = @[
    [HFRangeWrapper withRange:HFRangeMake(100, 50)],
    [HFRangeWrapper withRange:HFRangeMake(140, 30)],
    [HFRangeWrapper withRange:HFRangeMake(130, 20)]
];

// Get organized and merged ranges
NSArray *merged = [HFRangeWrapper organizeAndMergeRanges:ranges];
// Result contains a single range: {100, 70}
```

### Range Splitting

```objc
HFRange range = HFRangeMake(10, 100);
HFRange subrange = HFRangeMake(30, 40);
HFRange prefix, suffix;

HFRangeSplitAboutSubrange(range, subrange, &prefix, &suffix);
// Result: prefix = {10, 20}, suffix = {70, 40}
```

Sources: [framework/tests/Framework_Tests.m:119-187]()

## Performance Considerations

1. The range functions carefully handle edge cases and prevent integer overflow, vital when working with large files.

2. For simple range collections, use `HFRangeWrapper` with `organizeAndMergeRanges:`. For more complex range operations, use `HFRangeSet`.

3. Choose the appropriate `HFByteRangeAttributeArray` implementation based on your needs:
   - `HFNaiveByteRangeAttributeArray` for simple cases
   - `HFAnnotatedTreeByteRangeAttributeArray` for better performance with many attributes

4. The edit script functionality is optimized for minimizing the number of edit operations and memory usage, making it efficient for diffing large files.

Sources: [framework/sources/HFByteArrayEditScript.m:365-495]()

---

# Page: File I/O System

# File I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFByteArray_FileWriting.m](framework/sources/HFByteArray_FileWriting.m)
- [framework/sources/HFByteSlice.h](framework/sources/HFByteSlice.h)
- [framework/sources/HFByteSlice.m](framework/sources/HFByteSlice.m)
- [framework/sources/HFByteSliceFileOperation.h](framework/sources/HFByteSliceFileOperation.h)
- [framework/sources/HFByteSliceFileOperation.m](framework/sources/HFByteSliceFileOperation.m)
- [framework/sources/HFByteSliceFileOperationQueueEntry.h](framework/sources/HFByteSliceFileOperationQueueEntry.h)
- [framework/sources/HFByteSliceFileOperationQueueEntry.m](framework/sources/HFByteSliceFileOperationQueueEntry.m)
- [framework/sources/HFFileByteSlice.m](framework/sources/HFFileByteSlice.m)
- [framework/sources/HFFileReference.h](framework/sources/HFFileReference.h)
- [framework/sources/HFFileReference.m](framework/sources/HFFileReference.m)
- [framework/sources/HFObjectGraph.h](framework/sources/HFObjectGraph.h)
- [framework/sources/HFObjectGraph.m](framework/sources/HFObjectGraph.m)
- [framework/sources/HFSharedMemoryByteSlice.h](framework/sources/HFSharedMemoryByteSlice.h)
- [framework/sources/HFSharedMemoryByteSlice.m](framework/sources/HFSharedMemoryByteSlice.m)

</details>



This document describes the file I/O architecture in Hex Fiend, detailing how the application efficiently reads from and writes to files. This system is a critical part of Hex Fiend's ability to handle arbitrarily large files without loading them entirely into memory. For information about the higher-level byte array data model, see [ByteArray and ByteSlice](#4.1).

## Core Components

The file I/O system consists of several key components that work together to provide efficient file access with minimal memory overhead.

```mermaid
classDiagram
    direction TB
    class HFFileReference {
        +fileDescriptor: int
        +fileLength: unsigned long long
        +initWithPath(path, error)
        +initWritableWithPath(path, error)
        +readBytes(buff, length, offset)
        +writeBytes(buff, length, offset)
        +setLength(length, error)
        +close()
    }
    
    class HFFileByteSlice {
        +fileReference: HFFileReference
        +offset: unsigned long long
        +length: unsigned long long
        +copyBytes(dst, range)
        +subsliceWithRange(range)
    }
    
    class HFByteArray {
        +writeToFile(url, tracker, error)
        +clearDependenciesOnRanges(ranges, file, hint)
    }
    
    class HFByteSliceFileOperation {
        <<abstract>>
        +sourceRange: HFRange
        +targetRange: HFRange
        +costToWrite()
        +writeToFile(file, tracker, error)
    }
    
    HFFileByteSlice --> HFFileReference : references
    HFByteArray --> HFFileByteSlice : contains
    HFByteArray --> HFByteSliceFileOperation : uses for writing
    HFByteSliceFileOperation --> HFFileReference : writes to
```

Sources: [framework/sources/HFFileReference.h:13-61](), [framework/sources/HFFileByteSlice.m:16-80](), [framework/sources/HFByteArray_FileWriting.m:23-556]()

### HFFileReference

`HFFileReference` is the primary class that encapsulates access to a file. It provides a thin wrapper around POSIX file operations with additional error handling and convenience methods. Key features include:

1. **Shared Access**: Multiple byte slices can reference the same `HFFileReference` to avoid opening the same file multiple times
2. **Non-caching I/O**: Sets `F_NOCACHE` for efficient handling of large files
3. **Privileged Access**: Support for accessing files that require elevated permissions
4. **Device Support**: Handles both regular files and block/character devices

```mermaid
flowchart TB
    subgraph "HFFileReference Usage"
        A["Client Code"] --> B["Create HFFileReference"]
        B --> C["Read/Write Operations"]
        C --> D["Close File"]
    end
    
    subgraph "Internal Implementation"
        B1["initWithPath/\ninitWritableWithPath"] --> B2["Open file descriptor"]
        B2 --> B3["Get file details\n(size, mode, etc.)"]
        B3 --> B4["Set F_NOCACHE"]
        
        C1["readBytes"] --> C2["POSIX pread()"]
        C3["writeBytes"] --> C4["POSIX pwrite()"]
        C5["setLength"] --> C6["POSIX ftruncate()"]
    end
    
    B --> B1
    C --> C1
    C --> C3
    C --> C5
    D --> D1["close file descriptor"]
```

Sources: [framework/sources/HFFileReference.m:19-61](), [framework/sources/HFFileReference.m:202-417]()

### HFFileByteSlice

`HFFileByteSlice` is a subclass of `HFByteSlice` that provides access to data stored in a file. It holds a reference to an `HFFileReference` and a range (offset and length) within the file. When data is requested, it reads from the file on demand, avoiding loading the entire file into memory.

Key methods include:
- `copyBytes:range:` - Reads data from the file into a provided buffer
- `subsliceWithRange:` - Creates a new slice representing a subrange of the receiver
- `sourceRangeForFile:` - Reports the range this slice occupies in a given file

Sources: [framework/sources/HFFileByteSlice.m:16-80]()

## File Operations

### Reading From Files

Reading from files is straightforward with the `HFFileReference` class:

```mermaid
sequenceDiagram
    participant Client
    participant HFFileReference
    participant POSIX as "POSIX File System"
    
    Client->>HFFileReference: initWithPath(path, error)
    HFFileReference->>POSIX: open(path, O_RDONLY)
    POSIX-->>HFFileReference: fileDescriptor
    HFFileReference->>POSIX: fstat(fileDescriptor)
    POSIX-->>HFFileReference: file information
    HFFileReference->>POSIX: fcntl(F_NOCACHE, true)
    
    Client->>HFFileReference: readBytes(buffer, length, offset)
    HFFileReference->>POSIX: pread(fileDescriptor, buffer, length, offset)
    POSIX-->>HFFileReference: data
    HFFileReference-->>Client: data in buffer
    
    Client->>HFFileReference: close()
    HFFileReference->>POSIX: close(fileDescriptor)
```

Sources: [framework/sources/HFFileReference.m:263-316]()

Special handling is in place for block devices and character devices, which may have specific alignment requirements. The system automatically detects these requirements and adjusts read operations accordingly.

Sources: [framework/sources/HFFileReference.m:271-311]()

### Writing To Files

File writing is significantly more complex than reading, particularly when modifying an existing file. The system must carefully manage dependencies to avoid corrupting data when parts of a file are moved to different locations.

```mermaid
flowchart TD
    subgraph "File Writing Process"
        direction TB
        A["Categorize Byte Slices"] --> B["Compute Dependencies"]
        B --> C["Find Strongly Connected Components"]
        C --> D["Create Acyclic Component Graph"]
        D --> E["Topologically Sort Components"]
        E --> F["Write Internal Operations"]
        F --> G["Write External Operations"]
        G --> H["Adjust File Length"]
    end
    
    subgraph "Operation Categories"
        direction TB
        Cat1["Identity\n(Data stays in place)"]
        Cat2["Internal\n(Data moves within file)"]
        Cat3["External\n(Data from another source)"]
    end
    
    A --> Cat1
    A --> Cat2
    A --> Cat3
```

Sources: [framework/sources/HFByteArray_FileWriting.m:25-42](), [framework/sources/HFByteArray_FileWriting.m:271-399]()

#### File Writing Strategy

The writing system follows this strategy:

1. **Categorize byte slices** into:
   - **Identity**: References data in the file that is not moving (no action needed)
   - **External**: Source data is in memory or in another file
   - **Internal**: Source data is in the file but needs to move
   
2. **Compute dependencies** between internal operations to determine which operations depend on others

3. **Find strongly connected components** in the dependency graph (cycles where operations depend on each other)

4. **Create an acyclic graph** of the components for proper ordering

5. **Topologically sort** the components to determine the execution order

6. **Execute operations** in the correct order

Sources: [framework/sources/HFByteArray_FileWriting.m:44-70](), [framework/sources/HFByteArray_FileWriting.m:154-176](), [framework/sources/HFByteArray_FileWriting.m:179-221]()

#### Internal Operation Handling

Internal operations (where data moves within the same file) are particularly complex because they can have cyclical dependencies. The system breaks these cycles by:

1. **Identifying strongly connected components** (sets of operations that depend on each other)
2. **Chaining these operations** so they can be executed as a unit
3. **Creating temporary buffers** to hold data during the process
4. **Managing memory usage** to avoid excessive allocation

Sources: [framework/sources/HFByteSliceFileOperation.m:329-427]()

## ByteSlice Integration

The file I/O system integrates with the larger ByteSlice framework through specialized implementations:

```mermaid
classDiagram
    direction TB
    class HFByteSlice {
        <<abstract>>
        +length()
        +copyBytes(dst, range)
        +subsliceWithRange(range)
        +isSourcedFromFile()
        +sourceRangeForFile(reference)
    }
    
    class HFFileByteSlice {
        +fileReference: HFFileReference
        +offset: unsigned long long
        +length: unsigned long long
    }
    
    class HFSharedMemoryByteSlice {
        +data: NSMutableData
        +offset: NSUInteger
        +length: NSUInteger
        +inlineTail: unsigned char[]
    }
    
    HFByteSlice <|-- HFFileByteSlice
    HFByteSlice <|-- HFSharedMemoryByteSlice
```

Sources: [framework/sources/HFByteSlice.h:14-55](), [framework/sources/HFFileByteSlice.m:16-80](), [framework/sources/HFSharedMemoryByteSlice.h:12-36]()

### File to Memory Integration 

When saving a file that other byte arrays depend on, the system needs to handle breaking these dependencies:

1. For file segments that will be overwritten, the system copies the data into memory
2. This ensures that references to the original file content remain valid
3. A memory budget is enforced to prevent excessive memory usage

Sources: [framework/sources/HFByteArray_FileWriting.m:427-555]()

## Advanced Features

### Privileged File Access

Hex Fiend supports accessing files that require elevated privileges through a privileged helper mechanism:

1. When a file cannot be opened due to permissions (EACCES error)
2. The system attempts to use a privileged helper if available
3. This allows editing system files without running the entire application as root

Sources: [framework/sources/HFFileReference.m:196-198](), [framework/sources/HFFileReference.m:214-221]()

### Device Support

The file I/O system includes special handling for block and character devices:

1. **Detection**: Identifies device files using `S_ISBLK` and `S_ISCHR` macros
2. **Block Size**: Uses `ioctl` calls to get device geometry (block size and count)
3. **Alignment**: Ensures reads and writes align with device block boundaries

This allows Hex Fiend to edit disk devices directly, with proper handling of their specific requirements.

Sources: [framework/sources/HFFileReference.m:238-252](), [framework/sources/HFFileReference.m:271-311](), [framework/sources/HFFileReference.m:318-390]()

### Error Handling

Error handling in the file I/O system is comprehensive:

| Error Type | Handling Mechanism |
|------------|-------------------|
| File Not Found | NSFileReadNoSuchFileError |
| Permission Denied | NSFileReadNoPermissionError |
| Invalid File Name | NSFileReadInvalidFileNameError |
| Unsupported File Type | Custom error with description |
| Out of Space | NSFileWriteOutOfSpaceError |
| Read-Only Volume | NSFileWriteVolumeReadOnlyError |
| Other POSIX Errors | NSPOSIXErrorDomain with errno code |

Sources: [framework/sources/HFFileReference.m:23-74](), [framework/sources/HFFileReference.m:86-102]()

## Integration with Other Systems

The file I/O system integrates with other Hex Fiend components:

```mermaid
flowchart TD
    subgraph "Data Model"
        HFByteArray["HFByteArray"]
        HFByteSlice["HFByteSlice"]
        HFFileByteSlice["HFFileByteSlice"]
    end
    
    subgraph "File I/O System"
        HFFileReference["HFFileReference"]
        FileOps["File Operations\n(Read/Write/Truncate)"]
    end
    
    subgraph "UI Layer"
        Controller["HFController"]
        Representers["HFRepresenters"]
    end
    
    subgraph "Document System"
        DocumentModel["BaseDataDocument"]
        FileDocument["FileDataDocument"]
    end
    
    HFByteArray --> HFByteSlice : contains
    HFByteSlice <|-- HFFileByteSlice : implements
    HFFileByteSlice --> HFFileReference : uses
    HFFileReference --> FileOps : performs
    
    DocumentModel --> HFByteArray : manages
    FileDocument --> HFFileReference : creates
    Controller --> HFByteArray : modifies
    Controller --> Representers : updates
```

Sources: [framework/sources/HFByteArray_FileWriting.m:271-399]()

### Progress Tracking

For long-running file operations, the system integrates with `HFProgressTracker` to:

1. Estimate the cost of operations before starting
2. Update progress during execution
3. Support cancellation of operations in progress

Sources: [framework/sources/HFByteArray_FileWriting.m:320-324](), [framework/sources/HFByteSliceFileOperation.m:376-426]()

## Memory Management

The file I/O system employs several strategies to manage memory efficiently:

1. **Shared File References**: Multiple byte slices can share the same file reference
2. **Non-caching I/O**: Avoids duplicate caching in both the OS and application
3. **On-demand Reading**: Only reads data when needed
4. **Memory Budgets**: Enforces limits on memory used during operations
5. **Buffer Reuse**: Reuses buffers where possible to reduce allocation overhead

Sources: [framework/sources/HFByteArray_FileWriting.m:434-555](), [framework/sources/HFByteSliceFileOperation.m:361-375]()

The system imposes memory limits when breaking file dependencies:
- Maximum memory for dependency breaking: 16 MB per byte array
- Maximum memory for file operations: Dynamically calculated based on operation type

Sources: [framework/sources/HFByteArray_FileWriting.m:19](), [framework/sources/HFByteSliceFileOperationQueueEntry.m:14]()

This comprehensive file I/O system enables Hex Fiend to efficiently handle very large files with minimal memory overhead, while still providing the flexibility to modify files in complex ways.

---

# Page: Binary Template System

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

# Page: TCL Templates

# TCL Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Hex Fiend Tests/HFTclTemplateControllerTests.swift](Hex Fiend Tests/HFTclTemplateControllerTests.swift)
- [Hex Fiend Tests/Hex_Fiend_Tests-Bridging-Header.h](Hex Fiend Tests/Hex_Fiend_Tests-Bridging-Header.h)
- [app/sources/HFTclTemplateController.m](app/sources/HFTclTemplateController.m)
- [app/sources/HFTemplateController.h](app/sources/HFTemplateController.h)
- [app/sources/HFTemplateController.m](app/sources/HFTemplateController.m)
- [app/sources/HFTemplateNode.h](app/sources/HFTemplateNode.h)
- [app/sources/HFTemplateNode.m](app/sources/HFTemplateNode.m)
- [docs/ReleaseNotes.html](docs/ReleaseNotes.html)
- [templates/Executables/Mach-O.tcl](templates/Executables/Mach-O.tcl)
- [templates/Images/DNG.tcl](templates/Images/DNG.tcl)
- [templates/Images/JPEG.tcl](templates/Images/JPEG.tcl)
- [templates/Images/PNG.tcl](templates/Images/PNG.tcl)
- [templates/Metadata/Exif.tcl](templates/Metadata/Exif.tcl)
- [templates/Utility/General.tcl](templates/Utility/General.tcl)
- [version.h](version.h)

</details>



TCL Templates are a powerful feature of Hex Fiend that allows users to interpret binary data structures using the TCL (Tool Command Language) scripting language. This page explains how the TCL template system works within Hex Fiend, its architecture, and how templates are evaluated against binary data. For information on how templates are integrated into the UI, see [Template UI Integration](#5.2).

## TCL Template System Architecture

The TCL Template system in Hex Fiend is built around several core components that work together to interpret binary data according to user-defined templates.

```mermaid
classDiagram
    direction TB
    class HFTemplateController {
        +evaluateScript(path, controller, error)
        +position
        +length
        +endian
        +readUInt64()
        +readInt32()
        +readBytes()
        +beginSection()
        +endSection()
    }
    
    class HFTclTemplateController {
        -Tcl_Interp* _interp
        +evaluateScript(path)
        +runCommand(command, objc, objv)
        +runTypeCommand(command, objc, objv)
    }
    
    class HFTemplateNode {
        +label
        +value
        +isGroup
        +parent
        +children
        +range
    }
    
    class HFBinaryTemplateController {
        +uses HFTclTemplateController
    }
    
    class HFBinaryTemplateRepresenter {
        +creates HFBinaryTemplateController
    }
    
    HFTemplateController <|-- HFTclTemplateController
    HFTclTemplateController --> HFTemplateNode : creates
    HFBinaryTemplateController --> HFTclTemplateController : uses
    HFBinaryTemplateRepresenter --> HFBinaryTemplateController : creates
```

**TCL Template Component Model**

Sources:
- [app/sources/HFTclTemplateController.m:9-19]()
- [app/sources/HFTemplateController.h:9-27]()
- [app/sources/HFTemplateNode.h:9-31]()

The core components involved in the TCL Template system are:

1. **HFTemplateController**: Abstract base class that provides template evaluation and binary data reading capabilities.
   
2. **HFTclTemplateController**: Concrete implementation that integrates with the TCL interpreter, registers binary data processing commands, and evaluates TCL scripts.
   
3. **HFTemplateNode**: Represents nodes in the template parsing tree, with possible children, labels, values, and ranges.
   
4. **HFBinaryTemplateController**: Coordinates the template evaluation and provides results to the UI.
   
5. **HFBinaryTemplateRepresenter**: UI component that displays the template results in the Hex Fiend interface.

## Template Evaluation Process

When a template is applied to binary data in Hex Fiend, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant HFBTemplateRep as "HFBinaryTemplateRepresenter"
    participant HFBTemplateCtrl as "HFBinaryTemplateController"
    participant HFTclTemplateCtrl as "HFTclTemplateController"
    participant TclInterp as "Tcl_Interp"
    participant HFController
    participant HFByteArray
    
    User->>HFBTemplateRep: Select template
    HFBTemplateRep->>HFBTemplateCtrl: Create controller
    HFBTemplateCtrl->>HFTclTemplateCtrl: evaluateScript(path)
    HFTclTemplateCtrl->>TclInterp: Tcl_CreateInterp()
    HFTclTemplateCtrl->>TclInterp: Register commands
    
    loop For each TCL command in template
        TclInterp->>HFTclTemplateCtrl: Call runCommand()
        HFTclTemplateCtrl->>HFController: Request data
        HFController->>HFByteArray: Read bytes
        HFByteArray-->>HFController: Return data
        HFController-->>HFTclTemplateCtrl: Return data
        HFTclTemplateCtrl->>HFTclTemplateCtrl: Process data
        HFTclTemplateCtrl->>HFTemplateNode: Create node for result
    end
    
    HFTclTemplateCtrl-->>HFBTemplateCtrl: Return template node tree
    HFBTemplateCtrl-->>HFBTemplateRep: Return results
    HFBTemplateRep->>User: Display interpreted data
```

**Template Evaluation Flow**

Sources:
- [app/sources/HFTclTemplateController.m:136-214]()
- [app/sources/HFTclTemplateController.m:222-242]()
- [app/sources/HFTemplateController.m:36-56]()

## TCL Template Commands

The TCL Template system provides a rich set of commands for interpreting binary data. These commands are registered with the TCL interpreter during initialization and available for use in template scripts.

### Data Type Reading Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `uint64` | Read unsigned 64-bit integer | `uint64 "Magic Number"` |
| `int64` | Read signed 64-bit integer | `int64 "Value"` |
| `uint32` | Read unsigned 32-bit integer | `uint32 "Size"` |
| `int32` | Read signed 32-bit integer | `int32 "Offset"` |
| `uint24` | Read unsigned 24-bit integer | `uint24 "RGB Color"` |
| `uint16` | Read unsigned 16-bit integer | `uint16 "Version"` |
| `int16` | Read signed 16-bit integer | `int16 "Temperature"` |
| `uint8` / `byte` | Read unsigned 8-bit integer | `uint8 "Flags"` |
| `int8` | Read signed 8-bit integer | `int8 "Delta"` |
| `float` | Read 32-bit floating point | `float "Scale"` |
| `double` | Read 64-bit floating point | `double "Value"` |

Sources:
- [app/sources/HFTclTemplateController.m:154-164]()
- [app/sources/HFTclTemplateController.m:797-877]()
- [app/sources/HFTemplateController.m:158-350]()

### Specialized Data Type Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `macdate` | Read Mac OS date (seconds since 1904-01-01) | `macdate "Creation Date"` |
| `fatdate` | Read FAT filesystem date (2-byte format) | `fatdate "File Date"` |
| `fattime` | Read FAT filesystem time (2-byte format) | `fattime "File Time"` |
| `unixtime32` | Read 32-bit Unix timestamp | `unixtime32 "Timestamp"` |
| `unixtime64` | Read 64-bit Unix timestamp | `unixtime64 "Timestamp"` |
| `uuid` | Read 16-byte UUID | `uuid "Identifier"` |
| `uleb128` | Read unsigned LEB128 variable-length number | `uleb128 "Length"` |
| `sleb128` | Read signed LEB128 variable-length number | `sleb128 "Value"` |

Sources:
- [app/sources/HFTclTemplateController.m:96-100]()
- [app/sources/HFTemplateController.m:420-511]()
- [app/sources/HFTemplateController.m:354-398]()

### String Reading Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `bytes` | Read raw bytes | `bytes 16 "Header"` |
| `hex` | Read bytes and display as hex | `hex 4 "Signature"` |
| `ascii` | Read ASCII text | `ascii 32 "Name"` |
| `utf16` | Read UTF-16 text | `utf16 12 "Unicode String"` |
| `str` | Read string with specified encoding | `str 10 "utf8" "Description"` |
| `cstr` | Read null-terminated string | `cstr "utf8" "Filename"` |

Sources:
- [app/sources/HFTclTemplateController.m:103-108]()
- [app/sources/HFTclTemplateController.m:320-422]()
- [app/sources/HFTemplateController.m:98-156]()

### Positioning Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `move` | Move relative to current position | `move 4` |
| `goto` | Jump to absolute position | `goto 128` |
| `pos` | Get current position | `set current [pos]` |
| `len` | Get remaining length | `if {[len] < 4} { ... }` |
| `end` | Check if at end of file | `if {[end]} { ... }` |

Sources:
- [app/sources/HFTclTemplateController.m:110-114]()
- [app/sources/HFTclTemplateController.m:424-463]()
- [app/sources/HFTemplateController.m:574-584]()

### Section Management Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `section` | Begin a new section | `section "Header" { ... }` |
| `endsection` | End current section | `endsection` |
| `sectionname` | Set section name | `sectionname "New Name"` |
| `sectionvalue` | Set section value | `sectionvalue "64 bytes"` |
| `sectioncollapse` | Mark section as initially collapsed | `sectioncollapse` |

Sources:
- [app/sources/HFTclTemplateController.m:118-122]()
- [app/sources/HFTclTemplateController.m:517-580]()
- [app/sources/HFTemplateController.m:587-636]()

### Utility Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `entry` | Add a custom entry | `entry "Count" $value` |
| `include` | Include another template file | `include "Utility/General.tcl"` |
| `requires` | Check for specific byte pattern | `requires 0 "89 50 4E 47"` |
| `zlib_uncompress` | Decompress zlib data | `set data [zlib_uncompress $bytes]` |
| `big_endian` | Switch to big endian mode | `big_endian` |
| `little_endian` | Switch to little endian mode | `little_endian` |
| `hf_min_version_required` | Set minimum Hex Fiend version | `hf_min_version_required 2.15` |

Sources:
- [app/sources/HFTclTemplateController.m:100-126]()
- [app/sources/HFTclTemplateController.m:464-605]()

### Bit Field Commands

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `uint8_bits` | Extract bits from an 8-bit value | `uint8_bits "7,6,5" "Flags"` |
| `uint16_bits` | Extract bits from a 16-bit value | `uint16_bits "15,14,13" "Mode"` |
| `uint32_bits` | Extract bits from a 32-bit value | `uint32_bits "31,30,29" "Options"` |
| `uint64_bits` | Extract bits from a 64-bit value | `uint64_bits "63,62,61" "Features"` |

Sources:
- [app/sources/HFTclTemplateController.m:124-128]()
- [app/sources/HFTclTemplateController.m:639-669]()
- [app/sources/HFTemplateController.m:655-751]()

## Creating TCL Templates

TCL templates in Hex Fiend are TCL scripts that use the commands provided by the TCL Template system to interpret binary data. Templates can be organized into sections, can include other templates, and can perform complex data transformations.

### Basic Template Structure

```tcl
# Example template structure
big_endian  # Set endianness
requires 0 "89 50 4E 47 0D 0A 1A 0A"  # Check file signature (PNG)

# Read and interpret header
section "Header" {
    uint32 "Width"
    uint32 "Height"
    uint8 "Bit Depth"
    uint8 "Color Type"
    uint8 "Compression Method"
    uint8 "Filter Method"
    uint8 "Interlace Method"
}

# Process data chunks
while {![end]} {
    section "Chunk" {
        set length [uint32 "Length"]
        set type [ascii 4 "Type"]
        sectionname $type
        
        # Process chunk data based on type
        if {$type == "IHDR"} {
            # Process IHDR chunk
        } elseif {$type == "IDAT"} {
            # Process IDAT chunk
            bytes $length "Image Data"
        } else {
            # Process other chunk types
            hex $length "Data"
        }
    }
}
```

Sources:
- [templates/Images/PNG.tcl:7-243]()
- [templates/Utility/General.tcl:6-166]()

### Template Composition with `include`

Templates can include other templates for reusability and organization:

```tcl
# Include utility templates
include "Utility/General.tcl"
include "Metadata/Exif.tcl"

# Main template logic follows
```

The `include` command searches for templates in:
1. The user's template directory (stored in the controller's `templatesFolder` property)
2. The application bundle's built-in templates directory

Sources:
- [app/sources/HFTclTemplateController.m:464-486]()
- [templates/Images/PNG.tcl:9-10]()

### Error Handling

TCL templates can use regular TCL error handling mechanisms, and the template system also provides utilities like the `main_guard` function to catch errors and display them in the UI:

```tcl
# From Utility/General.tcl
main_guard {
    # Template code that might cause errors
    if {[catch {
        # Some operation that might fail
    } err]} {
        entry "Error" $err
    }
}
```

Sources:
- [templates/Utility/General.tcl:130-136]()
- [app/sources/HFTclTemplateController.m:222-242]()

## Template Execution Environment

The TCL Template system creates a secure, controlled environment for template execution:

1. **Timeout Mechanism**: Templates have a timeout (configurable via user defaults) to prevent infinite loops or long-running scripts.

2. **Command Registration**: Only specific commands are registered with the TCL interpreter, limiting what templates can do.

3. **Error Reporting**: Detailed error information is captured and displayed to help with debugging.

```mermaid
flowchart TD
    Start["Template Selection"] --> Init["Initialize TCL Interpreter"]
    Init --> Register["Register Binary Commands"]
    Register --> Load["Load Template Script"]
    Load --> Timeout["Set Execution Timeout"]
    Timeout --> Eval["Evaluate Script"]
    
    Eval --> Error{"Error Occurred?"}
    Error -->|Yes| Report["Format Error Report"]
    Error -->|No| CreateTree["Build Template Node Tree"]
    
    Report --> DisplayErr["Display Error in UI"]
    CreateTree --> Display["Display Template Tree in UI"]
    
    subgraph "TCL Interpreter Environment"
        Register
        Load
        Timeout
        Eval
    end
```

**Template Execution Process**

Sources:
- [app/sources/HFTclTemplateController.m:222-242]()
- [app/sources/HFTemplateController.m:36-56]()

### Command Options and Arguments

Many template commands support options to modify their behavior:

1. **-hex**: For numeric types to display as hexadecimal
   ```tcl
   uint32 -hex "Address"  # Shows as 0x12345678
   ```

2. **-utcOffset**: For date/time types to specify timezone
   ```tcl
   unixtime32 -utcOffset 0 "GMT Timestamp"
   ```

3. **-cmd**: Transform values using a TCL procedure
   ```tcl
   proc format_value {val} {
       return "Value: $val"
   }
   uint32 -cmd format_value "Formatted Number"
   ```

4. **-collapsed**: For sections to start in collapsed state
   ```tcl
   section -collapsed "Details" {
       # Section content
   }
   ```

Sources:
- [app/sources/HFTclTemplateController.m:709-797]()
- [docs/ReleaseNotes.html:32-33]()

## Example TCL Templates

Hex Fiend includes several example templates that demonstrate effective use of the TCL Template system. Here are some patterns from these templates:

### File Format Validation

```tcl
# Check file signature at start
requires 0 "89 50 4E 47 0D 0A 1A 0A"  # PNG signature
```

### Utility Functions

```tcl
# From Utility/General.tcl
proc human_size {size} {
    if {$size == 0} { return "0 bytes" }

    switch [::tcl::mathfunc::int [::tcl::mathfunc::floor [::tcl::mathfunc::log10 $size]]] {
        3 -
        4 -
        5 {
            set size [expr $size / 1024.0]
            return [format "%.2f KB" $size]
        }
        # Other cases...
    }
}
```

### Field Interpretation

```tcl
# Read a value and interpret it
set color_mode [uint8 "Color Type"]
switch $color_mode {
    0 { set color_mode_str "Grayscale" }
    2 { set color_mode_str "RGB" }
    3 { set color_mode_str "Indexed Color" }
    4 { set color_mode_str "Grayscale + Alpha" }
    6 { set color_mode_str "RGB + Alpha" }
    default { set color_mode_str "Invalid" }
}
sectionvalue "${width}x$height ${bpp}-bit $color_mode_str"
```

Sources:
- [templates/Images/PNG.tcl:13-243]()
- [templates/Utility/General.tcl:138-166]()

## TCL Template Integration

The TCL Template system is integrated with the rest of Hex Fiend through the `HFBinaryTemplateController` and `HFBinaryTemplateRepresenter` classes. These handle the UI aspects of template selection, execution, and result display.

```mermaid
flowchart LR
    subgraph "UI Layer"
        BinaryTemplateView["Binary Template View"]
        TemplateOutlineView["NSOutlineView\n(Template Display)"]
    end
    
    subgraph "Controller Layer"
        BinaryTemplateRep["HFBinaryTemplateRepresenter"]
        BinaryTemplateCtrl["HFBinaryTemplateController"]
    end
    
    subgraph "Template System"
        TclTemplateCtrl["HFTclTemplateController"]
        TemplateNode["HFTemplateNode"]
    end
    
    subgraph "Data Layer"
        Controller["HFController"]
        ByteArray["HFByteArray"]
    end
    
    BinaryTemplateView --> BinaryTemplateRep
    BinaryTemplateRep --> TemplateOutlineView
    BinaryTemplateRep --> BinaryTemplateCtrl
    BinaryTemplateCtrl --> TclTemplateCtrl
    TclTemplateCtrl --> TemplateNode
    TclTemplateCtrl --> Controller
    Controller --> ByteArray
    TemplateNode --> TemplateOutlineView
```

**TCL Template Integration with Hex Fiend**

Sources:
- [app/sources/HFTclTemplateController.m:132-989]()
- [app/sources/HFTemplateController.m:28-754]()

### Recent Enhancements

Recent versions of Hex Fiend have added several enhancements to the TCL Template system:

- Added `-cmd` argument to type commands for value customization
- Added `-utcOffset` argument to time commands
- Improved nested section error handling
- Added `uleb128` and `sleb128` commands for variable-length numbers
- Added `sectioncollapse` command and `-collapsed` option to `section`
- Added `include` command for template composition
- Added template metadata in header comment blocks
- Added auto-detection of file types for template selection
- Added `hf_min_version_required` command

Sources:
- [docs/ReleaseNotes.html:27-60]()

## Conclusion

The TCL Template system provides a powerful and flexible way to interpret binary data structures within Hex Fiend. By combining the expressiveness of TCL with specialized binary data reading commands, templates can decode even complex file formats in a readable and maintainable way.

Templates can be shared, composed, and extended to build a comprehensive library of binary format interpreters, making Hex Fiend an even more powerful tool for binary data analysis.

---

# Page: Template UI Integration

# Template UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/sources/HFBinaryTemplateController.h](app/sources/HFBinaryTemplateController.h)
- [app/sources/HFBinaryTemplateController.m](app/sources/HFBinaryTemplateController.m)
- [app/sources/HFBinaryTemplateRepresenter.h](app/sources/HFBinaryTemplateRepresenter.h)
- [app/sources/HFBinaryTemplateRepresenter.m](app/sources/HFBinaryTemplateRepresenter.m)
- [app/sources/HFTclTemplateController.h](app/sources/HFTclTemplateController.h)

</details>



This document details how binary templates are integrated into the Hex Fiend user interface, enabling users to interactively visualize and navigate structured binary data. For information about how templates are defined using TCL scripts, see [TCL Templates](#5.1).

## Overview

The Binary Template UI system provides an interactive interface that displays structured interpretations of binary data. The system parses binary files according to template definitions and presents the results in an outline view that users can navigate, allowing them to quickly analyze complex file formats.

```mermaid
flowchart TD
    subgraph "Template UI Components"
        HFBinaryTemplateRepresenter["HFBinaryTemplateRepresenter"] -->|creates| HFBinaryTemplateController["HFBinaryTemplateController"]
        HFBinaryTemplateController -->|manages| OutlineView["NSOutlineView (Template Structure)"]
        HFBinaryTemplateController -->|uses| TemplatePopup["NSPopUpButton (Template Selection)"]
        HFBinaryTemplateController -->|displays| ErrorView["NSTextField (Error Messages)"]
    end

    subgraph "Template Processing"
        HFTclTemplateController["HFTclTemplateController"] -->|produces| HFTemplateNode["HFTemplateNode (Parsed Structure)"]
        HFBinaryTemplateController -->|uses| HFTclTemplateController
    end

    subgraph "Integration Points"
        HFController["HFController (Editor)"] -->|provides data| HFTclTemplateController
        HFBinaryTemplateRepresenter -->|responds to| HFController
        OutlineView -->|selection triggers| ByteHighlighting["Byte Highlighting in Editor"]
        EditorContextMenu["Editor Context Menu"] -->|anchors| HFBinaryTemplateController
    end
```

Sources: [app/sources/HFBinaryTemplateRepresenter.m:22-37](), [app/sources/HFBinaryTemplateController.m:40-67]()

## Class Structure and Responsibilities

The Template UI integration is implemented through two primary classes:

1. **HFBinaryTemplateRepresenter**: A specialized representer that integrates the template view into the editor's UI framework, creating the view and handling interactions between the template and the editor.

2. **HFBinaryTemplateController**: A view controller that manages the template UI components, loads and applies templates, and handles user interactions with the template view.

```mermaid
classDiagram
    class HFRepresenter {
        +createView()
        +controllerDidChange()
    }
    
    class HFBinaryTemplateRepresenter {
        -viewController: HFBinaryTemplateController
        -menuPosition: NSUInteger
        +viewWidth: CGFloat
        +createView()
        +controllerDidChange()
        +representerTextView:menu:forEvent:atPosition:
        -anchorTemplatesAt:
        -showInTemplateAt:
    }
    
    class HFBinaryTemplateController {
        -outlineView: NSOutlineView
        -errorTextField: NSTextField
        -templatesPopUp: NSPopUpButton
        -controller: HFController
        -node: HFTemplateNode
        -templates: NSArray~HFTemplateFile~
        -selectedFile: HFTemplateFile
        -colorRange: HFColorRange
        +hasTemplate: BOOL
        +rerunTemplateWithController:
        +anchorTo:
        +showInTemplateAt:
    }
    
    HFRepresenter <|-- HFBinaryTemplateRepresenter
    HFBinaryTemplateRepresenter *-- HFBinaryTemplateController
```

Sources: [app/sources/HFBinaryTemplateRepresenter.h:13-17](), [app/sources/HFBinaryTemplateController.h:15-24](), [app/sources/HFBinaryTemplateRepresenter.m:14-21]()

## Template UI Components

The Binary Template UI consists of several key components:

1. **Template Selection Popup**: Allows users to select from available templates stored either locally or bundled with the application.

2. **Template Outline View**: Displays the structured interpretation of the binary data according to the selected template.

3. **Error Display**: Shows any errors encountered when parsing a template or applying it to data.

### Template Selection

Templates are loaded from two locations:
- User templates in the Application Support directory
- Bundled templates included with Hex Fiend

The popup menu organizes templates hierarchically and provides options to refresh the template list, open the templates folder, and show a welcome popup with template information.

Sources: [app/sources/HFBinaryTemplateController.m:124-139](), [app/sources/HFBinaryTemplateController.m:206-266]()

### Template Outline View

The outline view displays the hierarchical structure of the parsed binary data, showing:
- Field names
- Field values
- Nested structures (expandable/collapsible groups)

The view is implemented as a custom `HFTemplateOutlineView` class with support for contextual menus.

Sources: [app/sources/HFBinaryTemplateController.m:25-38](), [app/sources/HFBinaryTemplateController.m:377-402]()

## Integration with the Editor

The template UI integrates with the main Hex Fiend editor in several ways:

1. **Content Updates**: When the editor's content changes, the template is reapplied to reflect the new data.

2. **Byte Selection and Highlighting**: Selecting a field in the template outline highlights the corresponding bytes in the editor and vice versa.

3. **Navigation**: Users can navigate through the binary data by clicking on template fields, which scrolls the editor to the relevant position.

4. **Context Menu Integration**: The template system adds template-specific options to the editor's context menu.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "HFController (Editor)"
    participant Representer as "HFBinaryTemplateRepresenter"
    participant TemplateController as "HFBinaryTemplateController"
    participant OutlineView as "Template Outline View"
    
    User->>Editor: Select bytes in editor
    Editor->>Representer: Notify selection changed
    User->>OutlineView: Select field in template
    OutlineView->>TemplateController: Selection changed
    TemplateController->>Editor: Set byte highlighting
    TemplateController->>Editor: Scroll to position
    User->>Editor: Right-click in editor
    Editor->>Representer: Request context menu
    Representer->>Editor: Add template menu items
    User->>Representer: Select "Anchor Template"
    Representer->>TemplateController: anchorTo:(position)
    TemplateController->>Editor: Update template view
```

Sources: [app/sources/HFBinaryTemplateRepresenter.m:42-67](), [app/sources/HFBinaryTemplateController.m:476-511]()

### Editor Context Menu Integration

The template system integrates with the editor's context menu to provide template-specific operations:

1. **Anchor Template at Offset**: Sets the starting position for template parsing.
2. **Show in Template**: Locates and selects the template field corresponding to the current byte position.

Sources: [app/sources/HFBinaryTemplateRepresenter.m:48-76]()

### Template Interaction Options

The template outline view provides several ways to interact with the binary data:

1. **Single-click Actions**: Configurable to do nothing, scroll to offset, or select bytes.
2. **Double-click Actions**: Similar configuration options as single-click.
3. **Context Menu**: Provides options to:
   - Scroll to the field's offset in the editor
   - Copy the field's value
   - Select the field's bytes in the editor

These interactions are customizable through user preferences.

Sources: [app/sources/HFBinaryTemplateController.m:493-555]()

## Template Highlighting

When a field is selected in the template outline, the corresponding bytes are highlighted in the editor using the `HFColorRange` system. The highlight color is configurable through user preferences.

Sources: [app/sources/HFBinaryTemplateController.m:448-492]()

## Template Application Process

When a template is selected or the file content changes, the template is applied to the current binary data:

```mermaid
flowchart TD
    SelectTemplate["Select Template"] -->|triggers| RerunTemplate["rerunTemplate"]
    EditorContentChange["Editor Content Change"] -->|triggers| RerunTemplate
    RerunTemplate -->|uses| TclTemplateController["HFTclTemplateController"]
    TclTemplateController -->|evaluates| TemplateScript["Template Script"]
    TemplateScript -->|produces| TemplateNode["HFTemplateNode"]
    TemplateNode -->|displayed in| OutlineView["Outline View"]
    OutlineView -->|user selects| FieldNode["Field Node"]
    FieldNode -->|highlights| ByteRange["Byte Range in Editor"]
```

Sources: [app/sources/HFBinaryTemplateController.m:342-375]()

## Template Autodetection

The system includes an autodetection feature that attempts to select an appropriate template based on the current file:

1. When a file is opened, the system checks if any template's `supportedTypes` metadata matches the file.
2. If a match is found, that template is automatically selected and applied.

Sources: [app/sources/HFBinaryTemplateController.m:636-648]()

## User Preference Integration

The template UI respects several user preferences:

1. **Selection Color**: Configurable color for highlighting selected bytes.
2. **Single-click Action**: What happens when clicking on a template field.
3. **Double-click Action**: What happens when double-clicking a template field.
4. **Auto-collapse Valued Groups**: Whether groups with values are automatically collapsed.

Sources: [app/sources/HFBinaryTemplateController.m:75-83](), [app/sources/HFBinaryTemplateController.m:448-467]()

## Summary

The Template UI Integration system provides a seamless interface between binary templates and the Hex Fiend editor. It allows users to visualize and navigate complex binary structures through an intuitive outline view while maintaining tight integration with the editor's selection and navigation capabilities.

---

# Page: Additional Components

# Additional Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/resources/Base.lproj/DataInspectorView.xib](app/resources/Base.lproj/DataInspectorView.xib)
- [app/resources/Base.lproj/MainMenu.xib](app/resources/Base.lproj/MainMenu.xib)
- [app/sources/AppDelegate.h](app/sources/AppDelegate.h)
- [app/sources/AppDelegate.m](app/sources/AppDelegate.m)
- [app/sources/ChooseStringEncodingWindowController.swift](app/sources/ChooseStringEncodingWindowController.swift)
- [app/sources/DataInspectorRepresenter.h](app/sources/DataInspectorRepresenter.h)
- [app/sources/DataInspectorRepresenter.m](app/sources/DataInspectorRepresenter.m)

</details>



This page documents important auxiliary components in Hex Fiend that complement the core functionality. These components enhance usability and provide additional features beyond the basic hex editing capabilities. For information about the core UI framework, see [Core UI Framework](#2), and for the data model, see [Data Model](#4).

## Data Inspector

The Data Inspector is a powerful component that interprets selected bytes in various formats. It allows users to view binary data as different data types such as integers, floating point values, and strings with immediate visual feedback.

```mermaid
flowchart TD
    subgraph "DataInspector Component"
        DataInspectorRepresenter["DataInspectorRepresenter"] --> |"Creates and manages"| TableView["NSTableView"]
        DataInspectorRepresenter --> |"Contains"| Inspectors["Inspectors Array"]
        Inspectors --> |"Multiple instances of"| DataInspector["DataInspector"]
        DataInspectorRepresenter --> |"Receives updates from"| HFController["HFController"]
        DataInspector --> |"Interprets data with"| InspectorTypes["Inspector Types"]
    end

    subgraph "UI Integration"
        TableView --> InspectorTypeColumn["Type Column"]
        TableView --> SubtypeColumn["Subtype Column (Endianness/Base)"]
        TableView --> ValueColumn["Value Column"]
        TableView --> AddRemoveButtons["Add/Remove Buttons"]
    end

    subgraph "Data Flow"
        HFController --> |"Selected bytes"| DataInspectorRepresenter
        DataInspector --> |"Formatted values"| ValueColumn
        User["User"] --> |"Can edit values"| ValueColumn
        ValueColumn --> |"Modified values"| HFController
    end

    InspectorTypes --> SignedInt["Signed Int"]
    InspectorTypes --> UnsignedInt["Unsigned Int"]
    InspectorTypes --> Float["Floating Point"]
    InspectorTypes --> UTF8["UTF-8"]
    InspectorTypes --> SLEB["SLEB128"]
    InspectorTypes --> ULEB["ULEB128"]
    InspectorTypes --> Binary["Binary"]
```

Sources: [app/sources/DataInspectorRepresenter.m](), [app/sources/DataInspectorRepresenter.h](), [app/resources/Base.lproj/DataInspectorView.xib]()

### Architecture

The Data Inspector consists of the following key components:

1. **DataInspectorRepresenter**: A subclass of `HFRepresenter` that creates and manages the Data Inspector view and responds to controller changes.

2. **DataInspector**: The model class that knows how to interpret binary data in various formats.

3. **Inspector Types**: Various data interpretation modes including:
   - Signed integers
   - Unsigned integers
   - Floating point numbers
   - UTF-8 strings
   - SLEB128/ULEB128 variable-length quantities
   - Binary representation

### Implementation Details

The Data Inspector provides a table-based interface where each row represents a different interpretation of the selected data:

```mermaid
classDiagram
    class DataInspectorRepresenter {
        -NSTableView table
        -NSMutableArray inspectors
        +createView()
        +initializeView()
        +refreshTableValues()
        +addRow(sender)
        +removeRow(sender)
        +controllerDidChange(bits)
    }
    
    class DataInspector {
        -InspectorType type
        -Endianness endianness
        -NumberBase numberBase
        +valueForController(controller, ranges, isError)
        +acceptStringValue(string, byteCount, data)
    }
    
    DataInspectorRepresenter "1" --> "*" DataInspector : contains
    DataInspectorRepresenter --> NSTableView : manages
    HFRepresenter <|-- DataInspectorRepresenter
    HFController "1" --> "1" DataInspectorRepresenter : updates
```

Key implementation features:

- The Data Inspector integrates with the selection mechanism in Hex Fiend, automatically updating when the selection changes ([app/sources/DataInspectorRepresenter.m:340-345]()).
- Users can add or remove inspector rows to view data in multiple formats simultaneously ([app/sources/DataInspectorRepresenter.m:272-291]()).
- The component supports in-place editing, allowing users to modify data by entering values in supported formats ([app/sources/DataInspectorRepresenter.m:170-188]()).
- Inspector configurations (type, endianness, number base) are persisted between application launches ([app/sources/DataInspectorRepresenter.m:50-75]()).

Sources: [app/sources/DataInspectorRepresenter.m](), [app/sources/DataInspectorRepresenter.h]()

## Application Menu System

Hex Fiend includes a comprehensive menu system managed by the `AppDelegate` class. This system handles application initialization, dynamic menu creation, and various application-wide settings.

```mermaid
flowchart TD
    subgraph "Menu System Components"
        AppDelegate["AppDelegate"] --> |"Builds and manages"| Menus["Dynamic Menus"]
        AppDelegate --> |"Stores"| AppSettings["Application Settings"]
        AppDelegate --> |"Initializes"| Helper["Privileged Helper Connection"]
    end

    subgraph "Dynamic Menus"
        Menus --> FontMenu["Font Menu"]
        Menus --> EncodingMenu["String Encoding Menu"]
        Menus --> ByteGroupingMenu["Byte Grouping Menu"]
        Menus --> ByteThemeMenu["Byte Theme Menu"]
        Menus --> BookmarksMenu["Bookmarks Menu"]
    end

    subgraph "Menu Generation Methods"
        AppDelegate --> |"Populates fonts"| BuildFontMenu["buildFontMenu:"]
        AppDelegate --> |"Populates encodings"| BuildEncodingMenu["buildEncodingMenu"]
        AppDelegate --> |"Populates byte grouping"| BuildByteGroupingMenu["buildByteGroupingMenu"]
        AppDelegate --> |"Populates themes"| BuildByteThemeMenu["buildByteThemeMenu"]
    end

    subgraph "Application Flow"
        ApplicationLaunch["Application Launch"] --> |"Triggers"| AppInitialization["applicationDidFinishLaunching:"]
        AppInitialization --> BuildMenus["Build Dynamic Menus"]
        AppInitialization --> CommandLineArgs["Process Command Line Arguments"]
        AppInitialization --> SetupNotifications["Setup Distributed Notifications"]
    end
```

Sources: [app/sources/AppDelegate.m](), [app/sources/AppDelegate.h](), [app/resources/Base.lproj/MainMenu.xib]()

### Menu Initialization

When Hex Fiend launches, the `AppDelegate` initializes various dynamic menus:

1. **Font Menu**: Built asynchronously to list available fixed-width fonts ([app/sources/AppDelegate.m:222-274]())
2. **String Encoding Menu**: Populated with system encodings and custom encodings ([app/sources/AppDelegate.m:125-153]())
3. **Byte Grouping Menu**: Created with options for grouping bytes in the hex display ([app/sources/AppDelegate.m:155-173]())
4. **Byte Theme Menu**: Populated with byte coloring themes from bundle and application support directory ([app/sources/AppDelegate.m:175-220]())

The menu system also handles the Debug menu, which is conditionally displayed based on user defaults ([app/sources/AppDelegate.m:69-74]()).

### Menu Updating

Several menus are dynamically updated based on the current document or application state:

- **Bookmarks Menu**: Updated when opened to show bookmarks for the current document ([app/sources/AppDelegate.m:338-361]())
- **String Encoding Menu**: Updated to check the currently selected encoding ([app/sources/AppDelegate.m:365-381]())
- **Diff Documents Menu**: Titles dynamically updated based on the names of the front documents ([app/sources/AppDelegate.m:297-323]())

Sources: [app/sources/AppDelegate.m]()

## Text Encoding Management

Hex Fiend provides comprehensive text encoding support for interpreting binary data as text. This includes system encodings and custom encoding definitions.

```mermaid
flowchart TD
    subgraph "Text Encoding System"
        AppDelegate["AppDelegate"] --> |"Owns"| Encodings["Encodings"]
        Encodings --> |"Manages"| SystemEncodings["System Encodings"]
        Encodings --> |"Manages"| CustomEncodings["Custom Encodings"]
        
        HFEncodingManager["HFEncodingManager"] --> |"Provides"| SystemEncodings
        HFEncodingManager --> |"Loads"| CustomEncodings
        
        AppDelegate --> |"Builds"| EncodingMenu["String Encoding Menu"]
        EncodingMenu --> |"Shows"| MenuSystemEncodings["Menu System Encodings"]
        EncodingMenu --> |"Shows"| MenuCustomEncodings["Menu Custom Encodings"]
        
        EncodingMenu --> |"Has option"| CustomizeOption["Customize... Option"]
        CustomizeOption --> |"Opens"| EncodingsWindow["Encodings Window"]
    end
    
    subgraph "Encoding Customization"
        EncodingsWindow --> ChooseEncodingController["ChooseStringEncodingWindowController"]
        ChooseEncodingController --> |"Lists"| AllSystemEncodings["All System Encodings"]
        ChooseEncodingController --> |"Allows selection of"| EncodingsForMenu["Encodings for Menu"]
    end
    
    subgraph "Default Encoding"
        AppDelegate --> |"Provides"| DefaultEncoding["defaultStringEncoding"]
        DefaultEncoding --> |"Used by"| Documents["Documents"]
        DefaultEncoding --> |"Stored in"| UserDefaults["NSUserDefaults"]
    end
```

Sources: [app/sources/AppDelegate.m](), [app/sources/ChooseStringEncodingWindowController.swift]()

### Encoding Management Features

Hex Fiend offers several features for managing text encodings:

1. **System Encodings**: All standard system text encodings are available for use
2. **Custom Encodings**: Support for user-defined encodings stored in the Application Support directory
3. **Default Encoding**: A user-configurable default encoding that persists between application sessions
4. **Encoding Customization**: Interface for selecting which encodings appear in the main menu

The text encoding system provides:

- Ability to customize which encodings appear in the menu for quick access ([app/sources/ChooseStringEncodingWindowController.swift]())
- Storage of encoding preferences in user defaults ([app/sources/AppDelegate.m:387-428]())
- Display of encoding names and identifiers in the selection interface
- Support for both standard NSStringEncoding-based encodings and custom encoding definitions

Sources: [app/sources/AppDelegate.m](), [app/sources/ChooseStringEncodingWindowController.swift]()

## Command Line Integration

Hex Fiend includes command line integration capabilities, allowing it to be controlled via command line arguments or through distributed notifications.

Key features:

- Processing command line arguments for opening files ([app/sources/AppDelegate.m:449-487]())
- Support for launching into diff mode with two files specified on command line
- Installation of command line tools for integration with terminal
- Distributed notification support for external control of the application ([app/sources/AppDelegate.m:87-122]())

The application supports several command line operations:

| Operation | Command Line Argument | Function |
|-----------|------------------------|----------|
| Open File | -HFOpenFile [path] | Opens the specified file |
| Compare Files | -HFDiffLeftFile [path1] -HFDiffRightFile [path2] | Opens diff view comparing the two files |
| Open Raw Data | -HFOpenData [base64data] | Opens a new document with the provided data |

Sources: [app/sources/AppDelegate.m]()

---

# Page: Data Inspector

# Data Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/resources/Base.lproj/DataInspectorView.xib](app/resources/Base.lproj/DataInspectorView.xib)
- [app/sources/DataInspectorRepresenter.h](app/sources/DataInspectorRepresenter.h)
- [app/sources/DataInspectorRepresenter.m](app/sources/DataInspectorRepresenter.m)

</details>



The Data Inspector provides a real-time view of selected binary data interpreted in multiple formats simultaneously (integers, floats, strings, etc.). This page documents the Data Inspector's purpose, architecture, and functionality within Hex Fiend. Unlike the Binary Template system described in [Binary Template System](#5), which provides a structured view of an entire file format, the Data Inspector focuses on interpreting individual selections of bytes.

## Purpose and Components

The Data Inspector serves as an essential tool for binary analysis, allowing users to:

1. View selected bytes interpreted as different data types
2. Edit values in human-readable formats, automatically updating the underlying binary data
3. Customize which data interpretations to display
4. Persist inspector configurations between sessions

```mermaid
flowchart TD
    subgraph "Data Inspector System"
        direction TB
        DataInspectorRepresenter["DataInspectorRepresenter"] --> |"creates/manages"| DataInspector["DataInspector (multiple instances)"]
        DataInspectorRepresenter --> |"configures"| TableView["NSTableView"]
        TableView --> |"displays"| TypeColumn["Type Column (PopUpButton)"]
        TableView --> |"displays"| SubtypeColumn["Subtype Column (PopUpButton)"]
        TableView --> |"displays"| ValueColumn["Value Column (TextField)"]
        TableView --> |"includes"| AddButton["+ Button"]
        TableView --> |"includes"| RemoveButton["- Button"]
        DataInspector --> |"interprets"| BinaryData["Selected Binary Data"]
        DataInspector --> |"produces"| InterpretedValue["Interpreted Value"]
    end
    
    HFController["HFController"] --> |"notifies of selection changes"| DataInspectorRepresenter
    DataInspectorRepresenter --> |"updates binary data"| HFController
```

Sources: [app/sources/DataInspectorRepresenter.h:1-25](), [app/sources/DataInspectorRepresenter.m:9-19]()

## Data Inspector Architecture

The Data Inspector consists of two primary classes:

1. **DataInspectorRepresenter**: Extends `HFRepresenter` and serves as the coordinator that:
   - Creates and configures the table view UI
   - Manages a collection of `DataInspector` objects (one per row)
   - Handles user interactions (adding/removing rows, editing values)
   - Updates the display when selection changes
   - Persists configurations to user defaults

2. **DataInspector**: Represents a single data interpretation and is responsible for:
   - Converting between binary data and human-readable formats
   - Validating user input when editing values
   - Supporting different endianness and number base options where applicable

```mermaid
classDiagram
    class HFRepresenter {
        <<abstract>>
        +createView()
        +initializeView()
        +controllerDidChange(bits)
    }
    
    class DataInspectorRepresenter {
        -NSTableView* table
        -NSMutableArray* inspectors
        +createView()
        +initializeView()
        +controllerDidChange(bits)
        +loadDefaultInspectors()
        +saveDefaultInspectors()
        +refreshTableValues()
        +addRow(sender)
        +removeRow(sender)
    }
    
    class DataInspector {
        +type
        +endianness
        +numberBase
        +valueForController(controller, ranges, isError)
        +acceptStringValue(value, byteCount, data)
        +propertyListRepresentation()
        +setPropertyListRepresentation(dict)
    }
    
    HFRepresenter <|-- DataInspectorRepresenter
    DataInspectorRepresenter "1" *-- "many" DataInspector
```

Sources: [app/sources/DataInspectorRepresenter.m:28-40](), [app/sources/DataInspectorRepresenter.m:122-125]()

## Supported Data Types

The Data Inspector can interpret binary data in the following formats:

| Data Type | Description | Available Options |
|-----------|-------------|------------------|
| Signed Integer | Interprets data as a signed integer | Endianness, Number Base (dec/hex) |
| Unsigned Integer | Interprets data as an unsigned integer | Endianness, Number Base (dec/hex) |
| Floating Point | Interprets data as a floating-point number | Endianness |
| UTF-8 | Interprets data as UTF-8 encoded text | None |
| SLEB128 | Signed Little Endian Base 128 | None |
| ULEB128 | Unsigned Little Endian Base 128 | None |
| Binary | Interprets data as binary digits | None |

Sources: [app/resources/Base.lproj/DataInspectorView.xib:37-62](), [app/sources/DataInspectorRepresenter.m:198-253]()

## Data Flow

### Displaying Data

When a user selects data in the hex editor, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Controller as "HFController"
    participant Representer as "DataInspectorRepresenter"
    participant Inspector as "DataInspector"
    participant TableView as "NSTableView"
    
    User->>Controller: Select bytes
    Controller->>Representer: controllerDidChange(bits)
    activate Representer
    Representer->>Representer: refreshTableValues()
    Representer->>TableView: reloadData()
    TableView->>Representer: tableView:objectValueForTableColumn:row:
    Representer->>Inspector: valueForController:ranges:isError:
    Inspector-->>Representer: Return interpreted value
    Representer-->>TableView: Return value to display
    deactivate Representer
```

Sources: [app/sources/DataInspectorRepresenter.m:335-345](), [app/sources/DataInspectorRepresenter.m:122-125]()

### Editing Data

When a user edits a value in the Data Inspector:

```mermaid
sequenceDiagram
    participant User as "User"
    participant TableView as "NSTableView"
    participant Representer as "DataInspectorRepresenter"
    participant Inspector as "DataInspector"
    participant Controller as "HFController"
    
    User->>TableView: Edit value
    TableView->>Representer: tableView:setObjectValue:forTableColumn:row:
    Representer->>Representer: selectedByteCountForEditing()
    Representer->>Inspector: acceptStringValue:replacingByteCount:intoData:
    alt Valid input
        Inspector-->>Representer: Return true and converted binary data
        Representer->>Controller: insertData:replacingPreviousBytes:allowUndoCoalescing:
        Controller->>Representer: controllerDidChange(bits)
        Representer->>TableView: reloadData()
    else Invalid input
        Inspector-->>Representer: Return false
    end
```

Sources: [app/sources/DataInspectorRepresenter.m:149-195](), [app/sources/DataInspectorRepresenter.m:114-120]()

## User Interface

The Data Inspector UI is implemented as a table view with columns for:

1. **Type**: A popup button to select the data type (signed integer, float, UTF-8, etc.)
2. **Subtype**: A popup button for endianness and number base options (where applicable)
3. **Value**: A text field displaying the interpreted value (editable when selection is valid)
4. **Buttons**: "+" and "-" buttons to add and remove inspector rows

To enable user interaction:
- Double-clicking a value allows editing if the selection is valid for editing
- Clicking "+" adds a new inspector row with a type not currently in use
- Clicking "-" removes the corresponding inspector row

Sources: [app/resources/Base.lproj/DataInspectorView.xib:17-156](), [app/sources/DataInspectorRepresenter.m:293-305]()

## Persistence

The Data Inspector persists its configuration between application sessions using NSUserDefaults:

1. When initializing, it loads the saved configuration using the key "DataInspectorDefaults"
2. When the user modifies the configuration, changes are saved to the same key
3. If no saved configuration exists, a default inspector is created

```mermaid
flowchart LR
    Init["Initialization"] --> LoadDefaults["Load from NSUserDefaults"]
    UserAction["User adds/removes/changes row"] --> SaveDefaults["Save to NSUserDefaults"]
    LoadDefaults --> Default["Create default if none exists"]
    
    subgraph "NSUserDefaults"
        UserDefaultsKey["DataInspectorDefaults key"]
    end
    
    LoadDefaults -->|"Reads from"| UserDefaultsKey
    SaveDefaults -->|"Writes to"| UserDefaultsKey
```

Sources: [app/sources/DataInspectorRepresenter.m:23-23](), [app/sources/DataInspectorRepresenter.m:50-65](), [app/sources/DataInspectorRepresenter.m:67-75]()

## Integration with Hex Fiend

The Data Inspector integrates with Hex Fiend's MVC architecture:

1. It implements the `HFRepresenter` protocol, making it a standard view component
2. It receives updates when selection or content changes via `controllerDidChange:`
3. It updates the binary data through the controller when a user edits a value

The Data Inspector's position in the overall application architecture is as one of several representers that provide different views of the same binary data, all coordinated by the central `HFController`.

Sources: [app/sources/DataInspectorRepresenter.m:340-345](), [app/sources/DataInspectorRepresenter.m:100-102]()

## Implementation Notes

1. The Data Inspector has a maximum editable byte count (not explicitly shown in the provided code, but referenced as `MAX_EDITABLE_BYTE_COUNT`)
2. The UI automatically resizes based on the number of rows displayed
3. Row selection is disabled to preserve focus on the content being edited
4. The system handles multiple byte orders and numerical bases for appropriate data types

Sources: [app/sources/DataInspectorRepresenter.m:21-21](), [app/sources/DataInspectorRepresenter.m:256-270]()

---

# Page: App Initialization and Menu System

# App Initialization and Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Info.plist](app/Info.plist)
- [app/resources/Base.lproj/MainMenu.xib](app/resources/Base.lproj/MainMenu.xib)
- [app/sources/AppDelegate.h](app/sources/AppDelegate.h)
- [app/sources/AppDelegate.m](app/sources/AppDelegate.m)
- [app/sources/ChooseStringEncodingWindowController.swift](app/sources/ChooseStringEncodingWindowController.swift)
- [framework/HexFiend_Framework-Info.plist](framework/HexFiend_Framework-Info.plist)
- [framework/HexFiend_Framework_iOS-Info.plist](framework/HexFiend_Framework_iOS-Info.plist)
- [helper_subprocess/FortunateSon-Info.plist](helper_subprocess/FortunateSon-Info.plist)
- [helper_subprocess/FortunateSon-Launchd.plist](helper_subprocess/FortunateSon-Launchd.plist)

</details>



## Purpose and Scope

This document describes the initialization process of the Hex Fiend application and the architecture of its menu system. It covers the application launch sequence, how menus are dynamically built, menu validation, and command-line argument processing. It focuses on the `AppDelegate` class that orchestrates these operations and how it integrates with other components of the application.

For details about the document system that handles file opening after initialization, see [Document System](#3).

## Application Initialization Flow

Hex Fiend's initialization process follows a specific sequence to ensure all necessary components are properly configured before presenting the user interface. The process is primarily managed by the `AppDelegate` class.

```mermaid
sequenceDiagram
    participant "NSApplication" as App
    participant "AppDelegate" as AppDel
    participant "MyDocumentController" as DocCtrl
    participant "HFPrivilegedHelperConnection" as PrivHelper
    participant "NSDistributedNotificationCenter" as NotifCenter
    
    App->>AppDel: "applicationWillFinishLaunching:"
    AppDel->>DocCtrl: "sharedDocumentController"
    Note over DocCtrl: Ensure custom document controller is installed
    
    App->>AppDel: "applicationDidFinishLaunching:"
    
    alt Not compiled for Mac App Store
        AppDel->>PrivHelper: "setPrivilegedHelperShared:"
        Note over PrivHelper: Configure privileged operations
    end
    
    opt Debug menu not enabled
        AppDel->>App: Remove Debug menu
    end
    
    AppDel->>AppDel: "buildFontMenu:" (background thread)
    AppDel->>AppDel: "buildEncodingMenu"
    AppDel->>AppDel: "buildByteGroupingMenu"
    AppDel->>AppDel: "buildByteThemeMenu"
    
    AppDel->>AppDel: "processCommandLineArguments"
    
    AppDel->>NotifCenter: Register for "HFOpenFileNotification"
    AppDel->>NotifCenter: Register for "HFDiffFilesNotification"
    AppDel->>NotifCenter: Register for "HFOpenDataNotification"
    
    Note over AppDel: Application ready for user interaction
```

Sources: [app/sources/AppDelegate.m:54-123](), [app/sources/AppDelegate.m:475-487]()

### Custom Document Controller Initialization

During application launch, Hex Fiend ensures that its custom document controller (`MyDocumentController`) is installed rather than the default `NSDocumentController`. This happens in `applicationWillFinishLaunching:` by simply calling `[MyDocumentController sharedDocumentController]`, which leverages the singleton pattern to initialize and return the shared instance.

Sources: [app/sources/AppDelegate.m:54-58]()

### Privileged Helper Setup

For operations requiring elevated privileges (such as editing system files), Hex Fiend configures a privileged helper:

```mermaid
flowchart TD
    subgraph "App Process"
        AppDelegate["AppDelegate"]
        HFFileReference["HFFileReference"]
    end
    
    subgraph "Helper Process"
        HelperConnection["HFPrivilegedHelperConnection"]
        FortunateSon["com.ridiculousfish.HexFiend.PrivilegedHelper"]
    end
    
    AppDelegate -->|"setPrivilegedHelperShared:"| HFFileReference
    HFFileReference -->|"Uses"| HelperConnection
    HelperConnection -->|"Communicates with"| FortunateSon
    
    style AppDelegate fill:#f9f9f9,stroke:#333
    style HFFileReference fill:#f9f9f9,stroke:#333
    style HelperConnection fill:#f9f9f9,stroke:#333
    style FortunateSon fill:#f9f9f9,stroke:#333
```

Sources: [app/sources/AppDelegate.m:63-67](), [helper_subprocess/FortunateSon-Info.plist](), [helper_subprocess/FortunateSon-Launchd.plist]()

### Command Line Arguments Processing

Hex Fiend supports several command-line arguments to open files, perform comparisons, or open arbitrary data:

```mermaid
flowchart TD
    CLI["Command Line Arguments"]
    Parser["parseCommandLineArguments"]
    Processor["processCommandLineArguments"]
    OpenFile["openFile:"]
    Compare["compareLeftFile:againstRightFile:"]
    OpenData["openData:"]
    
    CLI -->|"Passed to"| Parser
    Parser -->|"Sets properties on AppDelegate"| Processor
    Processor -->|"-HFOpenFile args"| OpenFile
    Processor -->|"-HFDiffLeftFile/-HFDiffRightFile args"| Compare
    Processor -->|"-HFOpenData arg"| OpenData
    
    OpenFile -->|"Creates"| Document1["FileDataDocument"]
    Compare -->|"Creates"| Document2["DiffDocument"]
    OpenData -->|"Populates"| Document3["BaseDataDocument"]
```

Command-line argument formats:
- `-HFOpenFile <path>`: Opens a file at the specified path
- `-HFDiffLeftFile <path> -HFDiffRightFile <path>`: Compares two files
- `-HFOpenData <base64>`: Opens a document with Base64-encoded data

Sources: [app/sources/AppDelegate.m:449-486](), [app/sources/AppDelegate.m:489-536]()

### Distributed Notifications Setup

Hex Fiend registers to receive three distributed notifications, allowing other applications to interact with it:

| Notification Name | Purpose | Data Expected |
|-------------------|---------|--------------|
| HFOpenFileNotification | Open one or more files | Dictionary with "files" array of file paths |
| HFDiffFilesNotification | Compare two files | Dictionary with "files" array containing two file paths |
| HFOpenDataNotification | Open arbitrary data | Dictionary with "data" containing NSData |

Sources: [app/sources/AppDelegate.m:87-122]()

## Menu System Architecture

Hex Fiend's menu system combines static menu definitions in Interface Builder with dynamic menu building in code. The `AppDelegate` class is responsible for building and updating various menus.

```mermaid
flowchart TD
    subgraph "Interface Builder"
        MainMenu["MainMenu.xib"]
    end
    
    subgraph "Dynamic Menu Building"
        FontMenu["buildFontMenu:"]
        EncodingMenu["buildEncodingMenu"]
        ByteGroupingMenu["buildByteGroupingMenu"]
        ByteThemeMenu["buildByteThemeMenu"]
    end
    
    subgraph "Menu Management"
        Validation["validateMenuItem:"]
        Updates["menuNeedsUpdate:"]
        BookmarksMenuUpdater["Bookmarks Menu Dynamic Updates"]
    end
    
    MainMenu -->|"Static structure"| AppDelegate["AppDelegate"]
    AppDelegate -->|"Builds"| FontMenu
    AppDelegate -->|"Builds"| EncodingMenu
    AppDelegate -->|"Builds"| ByteGroupingMenu
    AppDelegate -->|"Builds"| ByteThemeMenu
    
    AppDelegate -->|"Implements"| Validation
    AppDelegate -->|"Implements"| Updates
    Updates -->|"Updates"| BookmarksMenuUpdater
```

Sources: [app/resources/Base.lproj/MainMenu.xib](), [app/sources/AppDelegate.m:125-273](), [app/sources/AppDelegate.h:18-29]()

### Font Menu Building

The font menu is built in a background thread to avoid blocking the UI during application launch:

1. A background thread collects all fixed-pitch fonts available in the system
2. Fonts are filtered to ensure they support the minimum required character set
3. Font names are sorted alphabetically
4. The main thread receives the fonts and populates the menu
5. Each font name is displayed in its own font for preview

Sources: [app/sources/AppDelegate.m:227-274]()

### String Encoding Menu Building

```mermaid
flowchart TD
    EncodingManager["HFEncodingManager"]
    MenuSysEncodings["self.encodings.menuSystemEncodings"]
    CustomEncodings["Custom Encodings Directory"]
    EncodingMenu["stringEncodingMenu"]
    
    EncodingManager -->|"Provides"| MenuSysEncodings
    EncodingManager -->|"Loads from"| CustomEncodings
    MenuSysEncodings -->|"Added to"| EncodingMenu
    CustomEncodings -->|"Added to"| EncodingMenu
    EncodingMenu -->|"Adds 'Customize' option"| EncodingsWindow["Encodings Window"]
```

The string encoding menu combines:
1. System encodings selected for display in the menu
2. Custom encodings loaded from the application support directory
3. A "Customize..." option that opens a configuration window

Sources: [app/sources/AppDelegate.m:125-153](), [app/sources/ChooseStringEncodingWindowController.swift]()

### Byte Grouping Menu and Byte Theme Menu

The byte grouping menu offers options for how bytes are grouped in the hex editor view:
1. Default options (None, 1, 2, 3, 4, 8, 16, 32)
2. Custom grouping from user defaults
3. "Custom..." option for arbitrary values

The byte theme menu loads themes from:
1. The application bundle
2. The user's Application Support directory

Sources: [app/sources/AppDelegate.m:155-220]()

## Menu Validation and Updates

Hex Fiend implements a robust menu validation system to ensure menu items are appropriately enabled or disabled based on the current context.

### Menu Item Validation

The `validateMenuItem:` method handles validation for several types of menu items:

1. **Font items**: Checked if they match the current document's font
2. **Diff menu items**: 
   - Dynamically updates the menu title to show actual document names
   - Disabled if fewer than two documents are open
3. **Other menu items**: Enabled or disabled based on application state

Sources: [app/sources/AppDelegate.m:285-325]()

### Dynamic Menu Updates

The `menuNeedsUpdate:` method updates menus right before they're displayed:

1. **Bookmarks Menu**: 
   - Clears previous bookmark items
   - Gets current bookmarks from the active document
   - Adds them to the menu
   - Shows/hides the "No Bookmarks" item

2. **Font Menu**: No dynamic updates needed

3. **String Encoding Menu**:
   - Checks the menu item corresponding to the current document's encoding
   - If no document is open, selects the default encoding

Sources: [app/sources/AppDelegate.m:338-385]()

## Debug Menu Management

Hex Fiend includes a Debug menu that's hidden by default unless specifically enabled:

```mermaid
flowchart TD
    Launch["Application Launch"]
    CheckDefaults["Check UserDefaults for 'HFDebugMenu'"]
    
    Launch -->|"During initialization"| CheckDefaults
    
    CheckDefaults -->|"If false"| RemoveMenu["Remove Debug menu"]
    CheckDefaults -->|"If true"| KeepMenu["Keep Debug menu"]
```

The Debug menu can be enabled by setting the `HFDebugMenu` user default to `true`.

Sources: [app/sources/AppDelegate.m:69-74]()

## Mac App Store Compatibility

Hex Fiend has conditional compilation to handle differences between the Mac App Store version and the direct download version:

```mermaid
flowchart TD
    AppCompilation["App Compilation"]
    
    AppCompilation -->|"MacAppStore=0"| RegularBuild["Regular Build"]
    AppCompilation -->|"MacAppStore=1"| MASBuild["Mac App Store Build"]
    
    RegularBuild -->|"Includes"| PrivilegedHelper["Privileged Helper"]
    RegularBuild -->|"Includes"| UpdaterSystem["Sparkle Updater"]
    
    MASBuild -->|"Excludes"| PrivilegedHelper
    MASBuild -->|"Hides"| UpdaterMenuItem["Update Menu Item"]
    MASBuild -->|"Uses"| StubUpdater["SUUpdater Stub Class"]
```

For Mac App Store builds, a stub implementation of the `SUUpdater` class hides the "Check for Updates" menu item.

Sources: [app/sources/AppDelegate.m:540-562]()

## Integration with Other Systems

The menu system and initialization code integrate with several other components of Hex Fiend:

1. **Document System**: The application delegate interacts with the document controller to open, compare, and manage documents
2. **String Encoding System**: Menu items allow for selection and customization of string encodings
3. **Binary Template System**: Menu items toggle the visibility of the Binary Templates view
4. **Command Line Tool**: The menu includes an option to install the command line tool

The AppDelegate serves as a central coordinator that connects these various systems together during application initialization and through menu actions.

Sources: [app/sources/AppDelegate.m:41-45](), [app/resources/Base.lproj/MainMenu.xib:40-45]()

---

# Page: Operations and Progress Tracking

# Operations and Progress Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/sources/AppDebugging.m](app/sources/AppDebugging.m)
- [app/sources/BaseDataDocument.h](app/sources/BaseDataDocument.h)
- [app/sources/BaseDataDocument.m](app/sources/BaseDataDocument.m)
- [app/sources/DiffDocument.h](app/sources/DiffDocument.h)
- [app/sources/DiffDocument.m](app/sources/DiffDocument.m)
- [app/sources/HFDocumentOperationView.h](app/sources/HFDocumentOperationView.h)
- [app/sources/HFDocumentOperationView.m](app/sources/HFDocumentOperationView.m)
- [app/sources/StretchableProgressIndicator.m](app/sources/StretchableProgressIndicator.m)
- [framework/sources/HFPasteboardOwner.h](framework/sources/HFPasteboardOwner.h)
- [framework/sources/HFPasteboardOwner.m](framework/sources/HFPasteboardOwner.m)

</details>



This page documents how Hex Fiend handles long-running operations (such as file saving, searching, diffing) and tracks their progress. It explains the architecture used to run operations in the background while providing visual feedback and cancellation options to users.

## Overview

Hex Fiend's operations system provides a consistent framework for executing potentially time-intensive tasks while keeping the user interface responsive. It includes:

1. Background execution of operations
2. Visual progress tracking
3. Operation cancellation
4. Progress reporting in window titles
5. Special handling for large data operations

```mermaid
flowchart TD
    subgraph "Operation Tracking System"
        direction TB
        HFDocOpView["HFDocumentOperationView"] --> HFProgressTracker
        HFProgressTracker --> ProgressIndicator["NSProgressIndicator/StretchableProgressIndicator"]
        HFDocOpView --> BackgroundThread["Background Thread"]
        HFDocOpView --> CancelButton["Cancel Button"]
    end

    subgraph "Document System"
        BaseDataDoc["BaseDataDocument"] --> |"creates and manages"| OpViews["Operation Views"]
        BaseDataDoc --> |"updates window title"| WindowTitle["Document Window Title"]
        OpViews --> |"find/replace"| FindReplaceView
        OpViews --> |"move selection"| MoveSelectionView
        OpViews --> |"jump to offset"| JumpToOffsetView
        OpViews --> |"save"| SaveView
        DiffDoc["DiffDocument"] --> |"diff computation"| DiffCompView["Diff Computation View"]
    end

    OpViews --> HFDocOpView
    DiffCompView --> HFDocOpView
    HFProgressTracker --> |"updates"| WindowTitle
```

Sources: [app/sources/HFDocumentOperationView.m:15-219](), [app/sources/BaseDataDocument.m:291-299]()

## Core Components

### HFDocumentOperationView

The centerpiece of Hex Fiend's operation system is the `HFDocumentOperationView`, which is a UI component that:

1. Displays operation status
2. Shows progress visually
3. Offers cancellation option
4. Manages background execution

The view is typically loaded from a nib file and integrated into the document window as a banner.

```mermaid
classDiagram
    class HFDocumentOperationView {
        -NSProgressIndicator* progressIndicator
        -NSButton* cancelButton
        -HFProgressTracker* tracker
        -dispatch_group_t waitGroup
        -void (^completionHandler)(id result)
        +viewWithNibNamed(name, owner)
        +startOperation(block, completionHandler)
        +cancelViewOperation(sender)
        +operationIsRunning()
        +progress()
    }
    class HFProgressTracker {
        -NSProgressIndicator* progressIndicator
        -id delegate
        -BOOL cancelRequested
        +beginTrackingProgress()
        +endTrackingProgress()
        +setProgress(fraction)
        +requestCancel(sender)
    }
    HFDocumentOperationView --> HFProgressTracker: uses
```

Sources: [app/sources/HFDocumentOperationView.h:10-50](), [app/sources/HFDocumentOperationView.m:24-223]()

### HFProgressTracker

The `HFProgressTracker` is responsible for:

1. Tracking operation progress (0.0 to 1.0)
2. Updating the progress indicator
3. Handling cancellation requests
4. Notifying its delegate about progress changes

### Document Integration

The `BaseDataDocument` class manages multiple operation views for different tasks:

```mermaid
flowchart TD
    subgraph "BaseDataDocument"
        FindReplaceView["findReplaceView"]
        MoveSelectionByView["moveSelectionByView"]
        JumpToOffsetView["jumpToOffsetView"]
        SaveView["saveView"]
        OperationView["operationView (active view)"]
        PrepareMethod["prepareBannerWithView()"]
        NewViewMethod["newOperationViewForNibName()"]
    end

    NewViewMethod --> |"creates"| FindReplaceView
    NewViewMethod --> |"creates"| MoveSelectionByView
    NewViewMethod --> |"creates"| JumpToOffsetView
    NewViewMethod --> |"creates"| SaveView
    
    PrepareMethod --> |"activates"| OperationView
    FindReplaceView --> |"can become"| OperationView
    MoveSelectionByView --> |"can become"| OperationView
    JumpToOffsetView --> |"can become"| OperationView
    SaveView --> |"can become"| OperationView
```

Sources: [app/sources/BaseDataDocument.m:35-42](), [app/sources/BaseDataDocument.m:767-776](), [app/sources/BaseDataDocument.m:778-804]()

## Operation Lifecycle

The lifecycle of an operation in Hex Fiend follows these steps:

1. **Creation**: A document creates an operation view for a specific task
2. **Preparation**: The view is prepared as a banner in the document window
3. **Execution**: The operation starts in a background thread
4. **Progress Tracking**: Progress is monitored and displayed
5. **Completion/Cancellation**: The operation completes or is cancelled
6. **Cleanup**: The banner is removed and resources are freed

```mermaid
sequenceDiagram
    participant Document as BaseDataDocument
    participant OpView as HFDocumentOperationView
    participant Tracker as HFProgressTracker
    participant Thread as Background Thread
    
    Document->>OpView: newOperationViewForNibName(name, displayName)
    Document->>OpView: prepareBannerWithView(view, target)
    Document->>OpView: startOperation(block, completionHandler)
    
    OpView->>Tracker: beginTrackingProgress()
    OpView->>Thread: dispatch_group_async(block)
    
    loop During Operation
        Thread->>Tracker: setProgress(fraction)
        Tracker->>OpView: progressTracker:didChangeProgressTo:(fraction)
        OpView->>Document: KVO notification for "progress"
        Document->>Document: updateDocumentWindowTitle()
    end
    
    alt Operation Completes
        Thread->>Tracker: noteFinished()
        Tracker->>OpView: progressTrackerDidFinish()
    else User Cancels
        Document->>OpView: cancelViewOperation()
        OpView->>Tracker: requestCancel()
        Thread-->>Tracker: checks cancelRequested
    end
    
    OpView->>Document: completionHandler(result)
    Document->>Document: hideBanner()
```

Sources: [app/sources/HFDocumentOperationView.m:195-217](), [app/sources/HFDocumentOperationView.m:161-177](), [app/sources/BaseDataDocument.m:778-804]()

## Progress Display

Hex Fiend displays operation progress in several ways:

1. **Progress Bar**: In the operation banner
2. **Window Title**: Shows percentage for background operations
3. **Modal Dialog**: For large data operations (e.g., copying to clipboard)

### Document Window Title

The document window title is updated to include progress information for operations running in the background. This is particularly useful when an operation is running but its view is not currently visible.

```
MyFile.bin (Find: 75%, Save: 45%)
```

This is implemented in `documentWindowTitleFormatString` which formats the title to include all running operations and their progress percentages.

Sources: [app/sources/BaseDataDocument.m:302-346](), [app/sources/BaseDataDocument.m:347-350]()

### StretchableProgressIndicator

For some operations, Hex Fiend uses a custom `StretchableProgressIndicator` that draws an efficiently updating progress bar:

```mermaid
classDiagram
    class StretchableProgressIndicator {
        -NSGradient* gradient
        +drawRect(rect)
        +setDoubleValue(newValue)
    }
    class NSProgressIndicator {
    }
    StretchableProgressIndicator --|> NSProgressIndicator: inherits from
```

Sources: [app/sources/StretchableProgressIndicator.m:24-101]()

## Cancellation Support

All operations in Hex Fiend can be cancelled by the user:

1. Each operation view includes a cancel button
2. Clicking the button sets `cancelRequested` flag in the progress tracker
3. The background operation periodically checks this flag and terminates if set
4. The completion handler is called with appropriate result

The cancellation system uses a cooperative model where the operation must check for cancellation requests rather than being forcibly terminated.

Sources: [app/sources/HFDocumentOperationView.m:183-191]()

## Specific Operation Types

Hex Fiend includes several specific operation types:

### File Save Operation

When saving files, especially large ones, Hex Fiend:
1. Shows a save operation view with progress tracking
2. Performs the save in a background thread
3. Updates the progress in the window title
4. Allows cancellation during saving

Sources: [app/sources/BaseDataDocument.m:35-42]()

### Find and Replace

The find/replace operation:
1. Shows a find/replace view with search options
2. Performs searching in the background
3. Updates progress as searching proceeds
4. Allows cancellation

Sources: [app/sources/BaseDataDocument.m:35-42]()

### Diff Computation

The diff operation, specific to `DiffDocument`:
1. Shows a diff computation view
2. Computes differences between files in background
3. Tracks progress of the computation
4. Allows cancellation

```mermaid
flowchart TD
    DiffDocument -->|"creates"| DiffComputationView["diffComputationView"]
    DiffComputationView -->|"inherits from"| HFDocumentOperationView
    DiffComputationView -->|"manages"| EditScript["HFByteArrayEditScript"]
    DiffComputationView -->|"updates"| DiffTable["diffTable"]
    DiffComputationView -->|"tracks progress with"| HFProgressTracker
```

Sources: [app/sources/DiffDocument.m:614-617](), [app/sources/DiffDocument.m:672-680]()

## Large Data Operations

Hex Fiend includes special handling for operations involving large amounts of data:

### Pasteboard Operations

When copying large amounts of data to the clipboard:

1. Warns the user if the data exceeds thresholds (5MB/500MB)
2. Offers options to copy a smaller portion
3. Shows a modal progress dialog for large copies
4. Performs the copy in a background thread
5. Allows cancellation

```mermaid
flowchart TD
    HFPasteboardOwner --> |"creates"| ProgressDialog["Modal Progress Dialog"]
    HFPasteboardOwner --> |"uses"| HFProgressTracker
    HFPasteboardOwner --> |"launches"| BackgroundThread["Background Copy Thread"]
    
    subgraph "Size Thresholds"
        SmallData["Data < 5MB: Copy directly"]
        MediumData["Data 5MB-500MB: Warn user"]
        LargeData["Data > 500MB: Warn + size limit"]
    end
    
    User --> |"copy command"| HFPasteboardOwner
    MediumData --> ProgressDialog
    LargeData --> ProgressDialog
    ProgressDialog --> |"track progress"| HFProgressTracker
    BackgroundThread --> |"update progress"| HFProgressTracker
    BackgroundThread --> |"write data to"| Pasteboard["NSPasteboard"]
```

Sources: [framework/sources/HFPasteboardOwner.m:178-234](), [framework/sources/HFPasteboardOwner.m:292-360]()

## Tracking Multiple Operations

Hex Fiend can track multiple operations simultaneously:

1. The document maintains a list of running operation views
2. Each operation reports its progress independently
3. The window title is updated to show all running operations
4. Each operation view handles its own UI and background task

This is managed through the `runningOperationViews` method which returns an array of views with currently running operations.

Sources: [app/sources/BaseDataDocument.m:291-299](), [app/sources/DiffDocument.m:611-617]()

## Related Pages

For more information about specific document types that use operations:
- Document System [Document System](#3)
- Diff Documents [Diff Documents](#3.2)

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme)
- [app/Notarization.entitlements](app/Notarization.entitlements)
- [app/tcl/build.sh](app/tcl/build.sh)
- [dist.sh](dist.sh)

</details>



This document provides technical details about the build system and distribution mechanisms for Hex Fiend. It covers the Xcode project configuration, build schemes, codesigning, notarization, and distribution processes for both direct distribution and Mac App Store deployment.

## Build Configuration

Hex Fiend uses a standard Xcode project with multiple build configurations and schemes for different development and distribution scenarios.

### Build Schemes

The Hex Fiend project includes several shared Xcode schemes for different purposes:

| Scheme | Purpose | Configuration | Debug Menu | Code Signing |
|--------|---------|---------------|------------|--------------|
| Debug | Development | Debug | Enabled | Not required |
| Debug + CodeSign | Development with signing | Debug+CodeSign | Enabled | Required |
| Debug + UnitTests | Testing | Debug+UnitTests | Enabled | Not required |
| Release | Standard release | Release | Disabled | Not required |
| Release + CodeSign | Distributable release | Release+CodeSign | Disabled | Required |
| Release + MAS | Mac App Store release | Release+MAS | Disabled | Required |
| Framework Only (Debug) | Framework development | Debug | N/A | Not required |
| Framework Only (Release) | Framework distribution | Release | N/A | Not required |
| HexFiendling | Sample app development | Debug/Release | N/A | Not required |
| Documentation Generation | Generate documentation | Debug | N/A | Not required |

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme]()

### Build Configuration Relationships

```mermaid
flowchart TD
    subgraph "Development Configurations"
        direction LR
        Debug["Debug"]
        DebugCodeSign["Debug+CodeSign"]
        DebugUnitTests["Debug+UnitTests"]
    end

    subgraph "Distribution Configurations"
        direction LR
        Release["Release"] 
        ReleaseCodeSign["Release+CodeSign"]
        ReleaseMAS["Release+MAS"]
    end

    subgraph "Framework Configurations"
        direction LR
        FrameworkDebug["Framework-Only Debug"]
        FrameworkRelease["Framework-Only Release"]
        FrameworkiOS["Framework iOS"]
    end

    Debug --> Release
    DebugCodeSign --> ReleaseCodeSign
    DebugUnitTests --"After Testing"--> Release
    Release --> ReleaseCodeSign
    ReleaseCodeSign --"Direct Distribution"--> DMG["DMG Package"]
    ReleaseMAS --"App Store Distribution"--> MAS["Mac App Store"]
    
    FrameworkDebug --> FrameworkRelease
    FrameworkRelease --"Integration"--> OtherApps["Third-Party Apps"]
```

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme]()

## Dependencies and Build Process

Hex Fiend depends on a few key components that are either built during the build process or included as part of the project.

### TCL Framework

Hex Fiend uses TCL (Tool Command Language) for its binary template system. The TCL framework is built using a custom build script.

```mermaid
flowchart LR
    subgraph "TCL Build Process"
        Download["Download TCL 8.6.13"] --> Extract["Extract Source"]
        Extract --> Configure["Configure Build"]
        Configure --> BuildUniversal["Build Universal Binary\n(arm64 + x86_64)"]
        BuildUniversal --> FixInstallName["Fix Framework Install Name"]
        FixInstallName --> CleanupFiles["Remove Problematic Files"]
    end
    
    CleanupFiles --> Framework["Tcl.framework"]
    Framework --> AppBundle["Hex Fiend.app Bundle"]
```

Sources: [app/tcl/build.sh]()

### Key Build Components

```mermaid
flowchart TD
    subgraph "Hex Fiend Components"
        App["Hex Fiend.app"]
        Framework["HexFiend.framework"]
        SparkleFramework["Sparkle.framework"]
        TclFramework["Tcl.framework"]
        BinaryTemplates["Binary Template Scripts"]
        AutoupdateApp["Autoupdate.app"]
        Resources["Resources\n(Icons, XIBs, etc.)"]
    end
    
    App --> Framework
    App --> SparkleFramework
    App --> TclFramework
    App --> BinaryTemplates
    App --> Resources
    SparkleFramework --> AutoupdateApp
```

Sources: [dist.sh:61-65]()

## Distribution Process

Hex Fiend uses a distribution script (`dist.sh`) to create signed, notarized packages for distribution outside the Mac App Store. The Mac App Store version is built using the Release+MAS scheme and submitted through App Store Connect.

### Direct Distribution Process

```mermaid
flowchart TD
    subgraph "Build"
        BuildApp["Build With Release+CodeSign Scheme"] --> CodeSignFrameworks["Sign Frameworks\n(Sparkle, TCL, etc.)"]
        CodeSignFrameworks --> CodeSignApp["Sign Application Bundle"]
    end
    
    subgraph "Package"
        CreateFolder["Create Version Folder"] --> CopyFiles["Copy App, Release Notes, License"]
        CopyFiles --> CreateDMG["Create DMG Package"]
        CreateDMG --> SignDMG["Sign DMG Package"]
    end
    
    subgraph "Notarization"
        SubmitNotarization["Submit to Apple Notary Service"] --> WaitApproval["Wait for Approval"]
        WaitApproval --> StapleDMG["Staple Notarization Ticket to DMG"]
    end
    
    BuildApp --> CreateFolder
    SignDMG --> SubmitNotarization
    StapleDMG --> DistributeDMG["Distribute DMG"]
```

Sources: [dist.sh]()

### Distribution Requirements

To build a distributable version of Hex Fiend, you need:

1. Xcode 13 or greater
2. A Developer ID certificate for code signing
3. An App Store Connect account for notarization
4. An app-specific password for notarization (stored in the keychain)

To set up notarization credentials:

```
xcrun notarytool store-credentials HexFiendNotarization --apple-id [APPLEID] --team-id [TEAMID] --password [PASSWORD]
```

Then run the distribution script with your Developer ID certificate name:

```
./dist.sh "Developer ID Application: My Cool Company"
```

Sources: [dist.sh:1-16]()

## Code Signing

Code signing is a critical part of the distribution process. The application must be properly signed to run on modern macOS systems and pass Apple's notarization requirements.

### Signing Components

During the distribution process, several components need to be signed:

1. The main application bundle
2. The Sparkle framework for auto-updates
3. The Autoupdate.app helper inside Sparkle
4. The TCL framework
5. The DMG package itself

The signing process includes timestamps and runtime hardening options to ensure compatibility and security.

```
codesign --timestamp --options runtime -f -s "${CODESIGN}" --deep "${AUTOUPDATEAPP}"
codesign --timestamp --options runtime -f -s "${CODESIGN}" "${SPARKLE}"
codesign --timestamp --options runtime -f -s "${CODESIGN}" "${APP}"
```

Sources: [dist.sh:62-65]()

### Notarization

Notarization is Apple's process for verifying that software distributed outside the Mac App Store doesn't contain malware. The distribution script handles notarization by:

1. Submitting the signed DMG to Apple's notary service
2. Waiting for approval
3. Stapling the notarization ticket to the DMG

```
xcrun notarytool submit "${DMG}" --wait --keychain-profile HexFiendNotarization
xcrun stapler staple "${DMG}"
```

Sources: [dist.sh:77-78]()

## Framework Distribution

Hex Fiend also provides its core functionality as a framework that can be integrated into other applications. The framework is built using the Framework Only schemes.

The framework is available for both macOS and iOS, allowing for integration in different types of applications.

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme]()

## Testing

Unit tests are incorporated into the build process through the Debug + UnitTests scheme. This allows developers to validate changes before committing or distributing the application.

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme]()

## Ignored Files

The project includes a `.gitignore` file that specifies which files should not be tracked by version control:

- macOS metadata (.DS_Store)
- Xcode user-specific files
- Build outputs (DerivedData)
- TCL build artifacts

These files are typically generated during the build process or are user-specific and should not be committed to the repository.

Sources: [.gitignore]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexFiend_2.xcodeproj/project.pbxproj](HexFiend_2.xcodeproj/project.pbxproj)
- [docs/ReleaseNotes.html](docs/ReleaseNotes.html)
- [framework/sources/HFByteArray.h](framework/sources/HFByteArray.h)
- [framework/sources/HFByteArray.m](framework/sources/HFByteArray.m)
- [framework/sources/HFByteArray_FindReplace.m](framework/sources/HFByteArray_FindReplace.m)
- [framework/sources/HFByteArray_Internal.h](framework/sources/HFByteArray_Internal.h)
- [framework/sources/HFController.h](framework/sources/HFController.h)
- [framework/sources/HFController.m](framework/sources/HFController.m)
- [framework/sources/HFRepresenterTextView.h](framework/sources/HFRepresenterTextView.h)
- [framework/sources/HFRepresenterTextView.m](framework/sources/HFRepresenterTextView.m)
- [framework/sources/HFTextRepresenter.h](framework/sources/HFTextRepresenter.h)
- [framework/sources/HFTextRepresenter.m](framework/sources/HFTextRepresenter.m)
- [framework/sources/HexFiend.h](framework/sources/HexFiend.h)
- [templates/Executables/Mach-O.tcl](templates/Executables/Mach-O.tcl)
- [templates/Images/DNG.tcl](templates/Images/DNG.tcl)
- [templates/Images/JPEG.tcl](templates/Images/JPEG.tcl)
- [templates/Images/PNG.tcl](templates/Images/PNG.tcl)
- [templates/Metadata/Exif.tcl](templates/Metadata/Exif.tcl)
- [templates/Utility/General.tcl](templates/Utility/General.tcl)
- [version.h](version.h)

</details>



This guide is intended for developers who want to work with the Hex Fiend codebase or incorporate Hex Fiend functionality into their own applications. It covers the architecture, key components, and integration points of the Hex Fiend framework. For information on how to use Hex Fiend as an end user, please refer to other documentation.

## Architecture Overview

Hex Fiend follows a Model-View-Controller (MVC) architecture with clean separation between components, making it highly extensible and maintainable.

```mermaid
flowchart TD
    subgraph "Model Layer"
        HFByteArray["HFByteArray"] --> HFByteSlice["HFByteSlice"]
        HFByteArray --> HFBTreeByteArray["HFBTreeByteArray"]
        HFByteArray --> HFAttributedByteArray["HFAttributedByteArray"]
    end
    
    subgraph "Controller Layer"
        HFController["HFController"]
    end
    
    subgraph "View Layer"
        HFRepresenter["HFRepresenter"] --> HFTextRepresenter["HFTextRepresenter"]
        HFTextRepresenter --> HFHexTextRepresenter["HFHexTextRepresenter"]
        HFTextRepresenter --> HFStringEncodingTextRepresenter["HFStringEncodingTextRepresenter"]
        HFRepresenter --> HFLineCountingRepresenter["HFLineCountingRepresenter"]
        HFRepresenter --> HFStatusBarRepresenter["HFStatusBarRepresenter"]
        HFRepresenter --> HFBinaryTemplateRepresenter["HFBinaryTemplateRepresenter"]
    end
    
    HFController --> HFByteArray
    HFController --> HFRepresenter
```

Sources: [framework/sources/HexFiend.h:1-123](), [framework/sources/HFController.h:1-466]()

## Core Components

### HFController

`HFController` is the central class that acts as the controller layer in Hex Fiend's MVC architecture. It:

1. Manages a collection of `HFRepresenter` objects
2. Owns the `HFByteArray` that contains the data
3. Handles selection and editing operations
4. Manages property changes and notifications
5. Implements undo/redo functionality

```mermaid
classDiagram
    class HFController {
        -HFByteArray byteArray
        -NSMutableArray representers
        -NSMutableArray selectedContentsRanges
        -NSMutableArray colorRanges
        -HFFPRange displayedLineRange
        +addRepresenter(HFRepresenter)
        +removeRepresenter(HFRepresenter)
        +setByteArray(HFByteArray)
        +selectedContentsRanges()
        +beginPropertyChangeTransaction()
        +endPropertyChangeTransaction(token)
        +bytesPerLine
        +bytesPerColumn
        +editMode
    }
    
    HFController "1" --> "*" HFRepresenter: owns
    HFController "1" --> "1" HFByteArray: owns
```

Key responsibilities:
- Managing representers (adding, removing)
- Property change transactions (batching UI updates)
- Selection management
- Edit operations (insert, delete, replace)
- Layout configuration (bytes per line, bytes per column)

Sources: [framework/sources/HFController.h:88-445](), [framework/sources/HFController.m:72-224]()

### HFByteArray

`HFByteArray` is an abstract class that represents a mutable array of bytes with a 64-bit length. It's designed to efficiently handle large files through various storage mechanisms.

```mermaid
classDiagram
    class HFByteArray {
        -NSUInteger changeLockCounter
        -NSUInteger changeGenerationCount
        +length() unsigned long long
        +copyBytes(buffer, range)
        +insertByteSlice(slice, range)
        +deleteBytesInRange(range)
        +subarrayWithRange(range)
        +byteSlices()
        +byteSliceEnumerator()
        +changesAreLocked()
    }
    
    class HFByteSlice {
        +length() unsigned long long
        +copyBytes(buffer, range)
    }
    
    HFByteArray "1" --> "*" HFByteSlice: composed of
    
    class HFBTreeByteArray {
    }
    
    class HFAttributedByteArray {
        -HFByteRangeAttributeArray attributes
    }
    
    HFByteArray <|-- HFBTreeByteArray
    HFByteArray <|-- HFAttributedByteArray
```

Important features:
- Efficient memory management for large files
- Support for undo/redo via generation counts
- Locking mechanism to prevent modifications
- Composed of immutable `HFByteSlice` objects
- Various concrete implementations (BTree, memory-based)

Sources: [framework/sources/HFByteArray.h:20-139](), [framework/sources/HFByteArray.m:13-234](), [framework/sources/HFByteArray_FindReplace.m:17-105]()

### HFRepresenter System

`HFRepresenter` is the base class for all view components in Hex Fiend. Each representer is responsible for creating and managing a view that displays binary data in a specific way.

```mermaid
classDiagram
    class HFRepresenter {
        -HFController controller
        -HFView view
        +createView()
        +controllerDidChange(bits)
        +displayedSelectedContentsRanges()
    }
    
    class HFTextRepresenter {
        -BOOL behavesAsTextField
        -NSArray rowBackgroundColors
        +bytesPerCharacter()
        +byteArrayDataStringType()
        +updateText()
    }
    
    class HFRepresenterTextView {
        -HFTextRepresenter representer
        -NSData data
        -CGFloat verticalOffset
        -BOOL editable
        +bytesPerLine()
        +bytesPerColumn()
        +updateSelectedRanges()
    }
    
    HFRepresenter <|-- HFTextRepresenter
    HFTextRepresenter <|-- HFHexTextRepresenter
    HFTextRepresenter <|-- HFStringEncodingTextRepresenter
    HFTextRepresenter --> HFRepresenterTextView
```

Representer hierarchy:
- `HFRepresenter`: Base class for all representers
- `HFTextRepresenter`: Base class for text-based representers
- `HFHexTextRepresenter`: Shows data in hexadecimal format
- `HFStringEncodingTextRepresenter`: Shows data as text using a specific encoding
- `HFLineCountingRepresenter`: Shows line numbers
- `HFStatusBarRepresenter`: Shows status information
- `HFBinaryTemplateRepresenter`: Shows interpreted binary data using templates

Sources: [framework/sources/HFTextRepresenter.h:13-46](), [framework/sources/HFTextRepresenter.m:21-240](), [framework/sources/HFRepresenterTextView.h:26-153](), [framework/sources/HFRepresenterTextView.m:44-200]()

## Working with the Framework

### Setting Up a Controller

To use Hex Fiend in your application:

```swift
// Create a controller
let controller = HFController()

// Create representers
let hexRepresenter = HFHexTextRepresenter()
let asciiRepresenter = HFStringEncodingTextRepresenter()
let lineCountRepresenter = HFLineCountingRepresenter()

// Add representers to controller
controller.addRepresenter(hexRepresenter)
controller.addRepresenter(asciiRepresenter)
controller.addRepresenter(lineCountRepresenter)

// Create a byte array with data
let byteArray = HFBTreeByteArray()
// Load data into byte array...

// Set the byte array
controller.byteArray = byteArray

// Add representer views to your UI
containerView.addSubview(hexRepresenter.view)
containerView.addSubview(asciiRepresenter.view)
containerView.addSubview(lineCountRepresenter.view)
```

### Property Changes and Notifications

The controller uses a property change transaction system to batch updates to representers:

```objc
// Begin a transaction
NSUInteger token = [controller beginPropertyChangeTransaction];

// Make multiple changes
[controller setBytesPerLine:16];
[controller setBytesPerColumn:1];
[controller setFont:[NSFont fontWithName:@"Menlo" size:12]];

// End transaction to notify representers of all changes at once
[controller endPropertyChangeTransaction:token];
```

Sources: [framework/sources/HFController.m:184-223]()

### Key Controller Properties and Methods

| Property/Method | Description |
|-----------------|-------------|
| `byteArray` | The binary data being edited |
| `representers` | Array of attached representers |
| `selectedContentsRanges` | Current selection (array of ranges) |
| `displayedLineRange` | Visible portion of the data |
| `bytesPerLine` | Number of bytes shown per line |
| `bytesPerColumn` | Grouping of bytes in columns |
| `font` | Font used for text display |
| `editMode` | Current edit mode (insert/overwrite/readonly) |
| `addRepresenter:` | Add a representer to the controller |
| `removeRepresenter:` | Remove a representer from the controller |

Sources: [framework/sources/HFController.h:154-293]()

## Binary Template System

Hex Fiend includes a powerful binary template system that allows interpretation of binary data according to format specifications.

```mermaid
flowchart TD
    subgraph "Binary Template System"
        direction TB
        TemplateController["HFTemplateController"] --> TclTemplateController["HFTclTemplateController"]
        TclTemplateController --> BinaryTemplateController["HFBinaryTemplateController"]
        TemplateNode["HFTemplateNode"]
        TCLScripts["TCL Template Scripts"]
    end
    
    subgraph "Integration"
        BinaryTemplateRepresenter["HFBinaryTemplateRepresenter"]
        OutlineView["NSOutlineView"]
    end
    
    subgraph "Core"
        HFController["HFController"]
        ByteArray["HFByteArray"]
    end
    
    TclTemplateController -- "Evaluates" --> TCLScripts
    TclTemplateController -- "Creates" --> TemplateNode
    BinaryTemplateController -- "Uses" --> TclTemplateController
    BinaryTemplateRepresenter -- "Creates" --> BinaryTemplateController
    HFController -- "Provides Data" --> TclTemplateController
    ByteArray -- "Accessed By" --> TclTemplateController
    BinaryTemplateController -- "Populates" --> OutlineView
```

### Template Scripts

Templates are written in TCL and define how to interpret binary data. Example template snippet:

```tcl
big_endian
requires 0 "89 50 4E 47 0D 0A 1A 0A"  # PNG signature
bytes 8 "Signature"

section "Header" {
    uint32 "Width"
    uint32 "Height"
    uint8 "Bit Depth"
    uint8 "Color Type"
    uint8 "Compression Method"
    uint8 "Filter Method"
    uint8 "Interlace Method"
}
```

The template system supports:
- Different data types (integers, floats, strings)
- Conditionals and loops
- Custom functions and procedures
- Nested sections
- Endianness specification

Sources: [templates/Images/PNG.tcl:6-208](), [templates/Executables/Mach-O.tcl:6-31](), [templates/Utility/General.tcl:6-86]()

## Extending Hex Fiend

### Creating Custom Representers

To create a custom representer:

1. Subclass `HFRepresenter` or one of its subclasses
2. Implement `createView` to create your custom view
3. Override `controllerDidChange:` to handle updates from the controller
4. Implement any custom functionality needed

```objc
@interface MyCustomRepresenter : HFRepresenter
@end

@implementation MyCustomRepresenter

- (HFView *)createView {
    MyCustomView *view = [[MyCustomView alloc] initWithFrame:NSMakeRect(0, 0, 100, 100)];
    // Configure view
    return view;
}

- (void)controllerDidChange:(HFControllerPropertyBits)bits {
    if (bits & HFControllerContentValue) {
        // Handle content changes
    }
    if (bits & HFControllerSelectedRanges) {
        // Handle selection changes
    }
    // Call super to handle other property changes
    [super controllerDidChange:bits];
}

@end
```

### Creating Custom Binary Templates

To create a custom binary template:

1. Create a TCL script file
2. Define the format using template commands
3. Place it in the templates directory

Template commands include:
- Data types: `uint8`, `uint16`, `uint32`, `float`, `double`, `bytes`, etc.
- Control flow: `section`, `if`, `for`, `while`
- Utility: `requires`, `big_endian`, `little_endian`, `goto`

Sources: [templates/Images/JPEG.tcl:1-69](), [templates/Metadata/Exif.tcl:8-180]()

## Performance Considerations

Hex Fiend is designed to efficiently handle large files through:

1. **Lazy Loading**: Only loads the portions of a file that are being viewed
2. **B-Tree Structure**: Efficiently manages insertions and deletions
3. **Byte Slices**: Immutable chunks of data that can be shared and reused
4. **Property Batching**: Groups UI updates to minimize redraws

When working with large files:
- Use `HFBTreeByteArray` instead of `HFFullMemoryByteArray`
- Batch property changes using transactions
- Be mindful of the ranges you're accessing with `copyBytes:range:`

## Framework Integration

To integrate Hex Fiend into your application:

1. Add `HexFiend.framework` to your project
2. Import the necessary headers:

```objc
#import <HexFiend/HexFiend.h>
```

3. Create a controller and representers
4. Add the views to your UI

The framework can be used in different ways:
- As a complete hex editor by adding all standard representers
- For specific functionality (e.g., just binary data handling)
- For utilizing just the binary template system

Sources: [framework/sources/HexFiend.h:1-123](), [version.h:1]()

## Debug and Development Tools

Hex Fiend includes several tools for debugging and development:

1. **Generation Counting**: Track changes to byte arrays
2. **Change Locking**: Prevent modifications during critical operations
3. **Debug Methods**: Various methods for comparing byte arrays and data

For development, you can use:
- `_debugIsEqual:` to compare byte arrays
- `_debugIsEqualToData:` to compare byte arrays with NSData
- Change lock counter to prevent modifications

Sources: [framework/sources/HFByteArray.m:153-199](), [framework/sources/HFByteArray_Internal.h:5-19]()

## Version Compatibility

The current version of Hex Fiend is 2.18.1. When developing with the framework, be aware of potential API changes between versions.

Sources: [version.h:1](), [docs/ReleaseNotes.html:22-36]()