<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 2 Core UI Framework · fetched 2026-11-16 -->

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

