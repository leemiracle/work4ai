<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 3 Document System · fetched 2026-11-16 -->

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

