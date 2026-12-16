<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 7 Operations and Progress Tracking · fetched 2026-11-16 -->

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

