<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 9 Developer Guide · fetched 2026-11-16 -->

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