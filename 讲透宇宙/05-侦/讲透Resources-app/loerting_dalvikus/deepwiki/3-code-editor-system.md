<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 3 Code Editor System · fetched 2026-11-16 -->

# Code Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt)

</details>



The Code Editor System is the core editing interface of Dalvikus, providing comprehensive text editing capabilities optimized for Android reverse engineering workflows. This system handles multi-format code editing with specialized support for Smali assembly, Java decompilation, XML resources, and other file types commonly found in APK analysis.

For information about syntax highlighting implementation details, see [Syntax Highlighting](#3.2). For code assistance features, see [Code Assistance and Suggestions](#3.3). For integration with file loading and tab management, see [Tab Management System](#2.3).

## Architecture Overview

The Code Editor System follows a Model-View-ViewModel pattern with two primary components: `EditorView` for UI rendering and `EditorViewModel` for business logic and state management.

```mermaid
graph TB
    subgraph "Editor UI Layer"
        EditorView["EditorView"]
        EditorSearchOverlay["EditorSearchOverlay"]  
        LineNumberColumn["LineNumberColumn"]
        BasicTextField["BasicTextField"]
        FloatingActionButton["FloatingActionButton"]
    end
    
    subgraph "Editor Business Logic"
        EditorViewModel["EditorViewModel"]
        LayoutSnapshot["LayoutSnapshot"]
        SearchOptions["SearchOptions"]
    end
    
    subgraph "Content Processing"
        ContentProvider["TabElement.contentProvider"]
        HighlightCode["highlightCode()"]
        AssistPopupState["AssistPopupState"]
    end
    
    subgraph "Context Popups"
        AssistPopup["AssistPopup"]
        ErrorPopup["ErrorPopup"] 
        LookupPopup["LookupPopup"]
        HexPopup["HexPopup"]
    end
    
    subgraph "External Integration"
        TabElement["TabElement"]
        SnackbarManager["SnackbarManager"]
        ScrollState["ScrollState"]
    end
    
    EditorView --> EditorViewModel
    EditorView --> EditorSearchOverlay
    EditorView --> LineNumberColumn
    EditorView --> BasicTextField
    EditorView --> FloatingActionButton
    
    EditorViewModel --> ContentProvider
    EditorViewModel --> HighlightCode
    EditorViewModel --> AssistPopupState
    EditorViewModel --> LayoutSnapshot
    EditorViewModel --> SearchOptions
    
    EditorView --> AssistPopup
    EditorView --> ErrorPopup
    EditorView --> LookupPopup  
    EditorView --> HexPopup
    
    EditorViewModel --> TabElement
    EditorView --> SnackbarManager
    EditorView --> ScrollState
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:1-377](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:1-395]()

## Core Components

### EditorView Component

The `EditorView` is the main UI composable that renders the code editor interface. It coordinates multiple sub-components to create a fully-featured editing experience.

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `BasicTextField` | Core text input | Transparent text rendering, keyboard handling, focus management |
| `LineNumberColumn` | Line numbering | Synchronized scrolling, line count display |
| Scrollbars | Navigation | Vertical and horizontal scrolling with visual indicators |
| `FloatingActionButton` | Save action | Conditional display based on unsaved changes |
| Context Popups | Information display | Error messages, class lookups, hex conversion |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:64-345]()

### EditorViewModel State Management

The `EditorViewModel` manages all editor state and business logic, including content loading, modification tracking, and user interactions.

```mermaid
graph LR
    subgraph "Content State"
        isLoaded["isLoaded: Boolean"]
        internalContent["internalContent: TextFieldValue"]
        highlightedText["highlightedText: AnnotatedString"]
        openable["openable: Boolean"]
    end
    
    subgraph "Editing State" 
        editable["editable: Boolean"]
        isSaving["isSaving: Boolean"]
        hasUnsavedChanges["hasUnsavedChanges()"]
    end
    
    subgraph "UI State"
        assistPopupState["assistPopupState: AssistPopupState"]
        isSearchActive["isSearchActive: Boolean"]
        searchOptions["searchOptions: SearchOptions"]
    end
    
    subgraph "Configuration"
        fontSize["fontSize: TextUnit"]
        highlightColors["highlightColors: CodeHighlightColors"]
    end
    
    isLoaded --> internalContent
    internalContent --> highlightedText
    editable --> hasUnsavedChanges
    hasUnsavedChanges --> isSaving
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:35-65]()

## Content Processing Pipeline

The editor processes file content through a multi-stage pipeline that handles loading, highlighting, and modification tracking.

### Loading and Initialization

The content loading process ensures files are appropriately sized and formatted for editing:

```mermaid
flowchart TD
    TabElement["TabElement"] --> ContentProvider["contentProvider"]
    ContentProvider --> SizeCheck{"Size < maxFileBytes?"}
    SizeCheck -->|No| NotOpenable["openable = false"]
    SizeCheck -->|Yes| LoadContent["loadContent()"]
    LoadContent --> DecodeContent["decodeToString()"]
    DecodeContent --> InitializeTextField["internalContent = TextFieldValue()"]
    InitializeTextField --> TriggerHighlight["refreshHighlight()"]
    TriggerHighlight --> SetLoaded["isLoaded = true"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:108-127]()

### Content Change Handling

The editor implements sophisticated change tracking with automatic formatting assistance:

| Feature | Implementation | Trigger |
|---------|---------------|---------|
| Auto-indentation | Preserves leading whitespace on newlines | `\n` insertion |
| Bracket matching | Auto-closes brackets and quotes | `{`, `(`, `"` insertion |
| Smali completion | Adds semicolon after class references | `L` insertion |
| Highlight update | Mimics old highlighting temporarily | Any text change |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:135-220]()

## User Interaction Features

### Search and Navigation

The editor provides comprehensive search functionality with configurable options:

```mermaid
graph TB
    SearchTrigger["Ctrl+F / Cmd+F"] --> ActivateSearch["isSearchActive = true"]
    ActivateSearch --> EditorSearchOverlay["EditorSearchOverlay"]
    EditorSearchOverlay --> SearchOptions["SearchOptions"]
    SearchOptions --> CreateMatcher["createSearchMatcher()"]
    CreateMatcher --> FindMatches["Find all matches"]
    FindMatches --> SelectMatch["Select match"]
    SelectMatch --> ScrollToMatch["Animate scroll to match"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:327-341](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:347-394]()

### Keyboard Shortcuts and Input Handling

The editor handles various keyboard shortcuts and input events:

| Shortcut | Action | Context |
|----------|--------|---------|
| `Ctrl/Cmd + S` | Save file | When editable |
| `Ctrl/Cmd + F` | Activate search | Always |
| `Ctrl/Cmd + Space` | Show assist popup | When editable |
| `Arrow Keys` | Navigate assist suggestions | When popup active |
| `Enter` | Accept suggestion | When popup active |
| `Escape` | Dismiss popup | When popup active |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:66-106](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:243-255]()

### Context-Sensitive Popups

The editor displays contextual information based on cursor position and text annotations:

```mermaid
graph TD
    CursorPosition["Cursor Position"] --> CheckAnnotations["Check text annotations"]
    CheckAnnotations --> ErrorAnnotation{"Error annotation?"}
    CheckAnnotations --> ClassAnnotation{"Class annotation?"}  
    CheckAnnotations --> HexAnnotation{"Hex annotation?"}
    
    ErrorAnnotation -->|Yes| ErrorPopup["ErrorPopup"]
    ClassAnnotation -->|Yes| LookupPopup["LookupPopup"] 
    HexAnnotation -->|Yes| HexPopup["HexPopup"]
    
    SmaliTab["SmaliTab context"] --> AssistPopup["AssistPopup"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:271-306]()

## Performance Optimizations

### Viewport-Based Rendering

The editor implements viewport clipping to handle large files efficiently:

The `drawBehind` modifier calculates visible lines based on scroll position and only renders text within the viewport plus a small buffer. This prevents performance degradation with large files.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:197-226]()

### Incremental Highlighting

The highlighting system uses incremental updates to maintain responsiveness:

The `mimicOldHighlight` function preserves existing highlighting spans and only updates the changed portions, providing immediate visual feedback while full highlighting occurs in the background.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:222-253]()

## Integration Points

### Tab System Integration

The editor integrates tightly with the tab management system through `TabElement`:

| Integration Point | Purpose |
|------------------|---------|
| `contentProvider` | File content access and modification |
| `hasUnsavedChanges` | Change tracking for UI indicators |
| `editorViewModel` | Persistent editor state across tab switches |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:67-71](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:35]()

### Settings Integration

The editor respects user configuration through `dalvikusSettings`:

- `font_size`: Controls editor text size
- `max_file_size`: Limits openable file size in KB

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:44-61]()

---

