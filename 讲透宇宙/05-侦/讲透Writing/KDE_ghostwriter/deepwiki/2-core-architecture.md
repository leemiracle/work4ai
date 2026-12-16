<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- resources/widgets.qss
- src/appmain.cpp
- src/documentmanager.cpp
- src/documentmanager.h
- src/mainwindow.cpp
- src/outlinewidget.h

</details>



This document provides a high-level overview of ghostwriter's core architecture, explaining the main components that make up the application and how they interact. It focuses on the foundational elements that enable ghostwriter to function as a distraction-free Markdown editor. For more specific information about individual components, please refer to their respective wiki pages.

## Application Overview

Ghostwriter is built as a Qt-based application with a modular architecture centered around a document-based editing workflow. The application leverages KDE Frameworks to provide a modern, feature-rich editing experience.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Main Application"
        MW["MainWindow"] --> DM["DocumentManager"]
        MW --> ME["MarkdownEditor"]
        MW --> HP["HtmlPreview"]
        MW --> SB["Sidebar"]
        MW --> TR["ThemeRepository"]
        
        DM --> MD["MarkdownDocument"]
        ME --> MD
        ME --> SCD["SpellCheckDecorator"]
        ME --> MH["MarkdownHighlighter"]
        ME --> FR["FindReplace"]
        
        HP --> PP["PreviewProxy"]
        
        SB --> OW["OutlineWidget"]
        SB --> DS["DocumentStatistics"]
        SB --> SS["SessionStatistics"]
        SB --> CS["CheatSheet"]
    end

    style MW stroke-width:2px
    style DM stroke-width:2px
    style ME stroke-width:2px
    style HP stroke-width:2px
```

Sources: [src/mainwindow.cpp:58-97](), [src/mainwindow.cpp:852-931]()

## Key Component Responsibilities

### MainWindow

The `MainWindow` class serves as the central container for all UI components and coordinates interaction between them. It initializes the application, sets up the user interface, connects signals and slots, and manages the application's lifecycle.

```mermaid
graph TD
    subgraph "MainWindow Responsibilities"
        MW["MainWindow"] --> A["UI Component Creation"]
        MW --> B["Theme Management"]
        MW --> C["Action Handling"]
        MW --> D["Window State Management"]
        MW --> E["User Preferences"]
        MW --> F["Component Coordination"]
    end
```

Sources: [src/mainwindow.cpp:75-160](), [src/mainwindow.cpp:700-849]()

The `MainWindow` is instantiated when the application starts in [src/appmain.cpp:179]() and acts as the primary controller for the entire application. It creates and manages all major components, handles user input through menus and keyboard shortcuts, and coordinates the application state.

### DocumentManager

The `DocumentManager` class handles all document-related operations including loading, saving, and monitoring files for changes. It also manages drafts, backups, and autosave functionality.

```mermaid
graph TD
    subgraph "DocumentManager Responsibilities"
        DM["DocumentManager"] --> A["File Loading/Saving"]
        DM --> B["File Change Monitoring"]
        DM --> C["Autosave Management"]
        DM --> D["Session History Tracking"]
        DM --> E["Draft Management"]
        DM --> F["Backup Creation"]
    end
    
    A --> FS["FileSystem"]
    B --> FSW["FileSystemWatcher"]
    C --> AT["AutoSaveTimer"]
    D --> LIB["Library"]
```

Sources: [src/documentmanager.cpp:172-222](), [src/documentmanager.h:20-232]()

The `DocumentManager` is closely tied to the `MarkdownDocument` class, which represents the document being edited. When file operations occur, the `DocumentManager` emits signals that allow other components to respond appropriately.

### MarkdownEditor

The `MarkdownEditor` component is responsible for displaying the document text and handling user input. It provides text editing capabilities with specialized features for Markdown, including syntax highlighting and formatting assistance.

### HtmlPreview

The `HtmlPreview` component renders the Markdown content as HTML in real-time, allowing users to see how their document will appear when processed. It uses various Markdown processors to convert the document text to HTML.

### Sidebar

The `Sidebar` contains various utility panels that provide additional information and functionality:

- `OutlineWidget`: Displays document headings for easy navigation
- Document Statistics: Shows metrics about the document (word count, etc.)
- Session Statistics: Tracks writing session information
- Markdown Cheat Sheet: Provides quick reference for Markdown syntax

```mermaid
graph TD
    subgraph "Sidebar Structure"
        SB["Sidebar"] --> OW["OutlineWidget"]
        SB --> DS["DocumentStatisticsWidget"]
        SB --> SS["SessionStatisticsWidget"]
        SB --> CS["CheatSheetWidget"]
    end
    
    OW --> ME["MarkdownEditor"]
    DS --> DOC["Document Data"]
    SS --> SESSION["Session Data"]
```

Sources: [src/mainwindow.cpp:66-73](), [src/outlinewidget.h:15-55]()

## Document Processing Flow

The following diagram illustrates how a document flows through the system from user input to display:

```mermaid
flowchart LR
    subgraph "User Interaction"
        UI["User Input"] --> ME["MarkdownEditor"]
    end
    
    subgraph "Document Processing"
        ME --> MD["MarkdownDocument"]
        MD --> MH["MarkdownHighlighter"]
        MD --> HP["HtmlPreview"]
        ME --> SCD["SpellCheckDecorator"]
    end
    
    subgraph "Output Display"
        MH --> |"Syntax Highlighting"| ME
        HP --> |"Rendered HTML"| VIEW["Preview View"]
        SCD --> |"Spell Check"| ME
    end
    
    subgraph "File Operations"
        MD <--> DM["DocumentManager"]
        DM <--> FS["File System"]
    end
```

Sources: [src/mainwindow.cpp:857-880](), [src/documentmanager.cpp:682-716]()

When a user types in the editor:
1. Input is captured by the `MarkdownEditor`
2. Text is stored in the `MarkdownDocument`
3. `MarkdownHighlighter` analyzes and applies syntax highlighting
4. `SpellCheckDecorator` checks spelling if enabled
5. `HtmlPreview` renders the updated document in real-time
6. `DocumentManager` handles saving changes (manually or via autosave)

## Application Startup Process

The application startup process begins in [src/appmain.cpp]() and follows this sequence:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "QApplication"
    participant AppSettings as "AppSettings"
    participant MainWindow as "MainWindow"
    participant DocManager as "DocumentManager"
    
    Main->>App: create
    Main->>AppSettings: instance()
    Main->>MainWindow: create(filePath)
    MainWindow->>MainWindow: setupGui()
    MainWindow->>MainWindow: loadTheme()
    MainWindow->>MainWindow: setupActions()
    MainWindow->>DocManager: create
    
    alt fileToOpen.isValid()
        MainWindow->>DocManager: openFileAt(fileToOpen)
    else
        MainWindow->>DocManager: createUntitled()
    end
    
    Main->>App: exec()
```

Sources: [src/appmain.cpp:24-182](), [src/mainwindow.cpp:75-160]()

## Theme System

Ghostwriter implements a flexible theming system that controls the appearance of the application. Themes are managed through the `ThemeRepository` class and applied using stylesheets generated by the `StyleSheetBuilder`.

```mermaid
graph TD
    subgraph "Theme System"
        TR["ThemeRepository"] --> TH["Theme"]
        TH --> LCS["LightColorScheme"]
        TH --> DCS["DarkColorScheme"]
        TH --> SSB["StyleSheetBuilder"]
        SSB --> QSS["Qt Style Sheets"]
    end
    
    TR --> TSD["ThemeSelectionDialog"]
    QSS --> UI["UI Components"]
```

Sources: [src/mainwindow.cpp:664-697](), [src/mainwindow.cpp:294-306]()

## Settings and Configuration

The application uses the `AppSettings` class to manage user preferences, which are persisted between sessions.

```mermaid
graph TD
    subgraph "Settings Management"
        AS["AppSettings"] --> QS["QSettings"]
        AS --> MW["MainWindow"]
        AS --> DM["DocumentManager"]
        AS --> ME["MarkdownEditor"]
        AS --> HP["HtmlPreview"]
    end
    
    MW --> PD["PreferencesDialog"]
    PD --> AS
```

Sources: [src/mainwindow.cpp:109-121](), [src/appmain.cpp:151]()

## State Management and Persistence

Ghostwriter maintains state across sessions through several mechanisms:

1. **Window State**: Window geometry and splitter positions are saved in [src/mainwindow.cpp:278-282]()
2. **Session History**: Recently opened files are tracked through the `Library` class
3. **Document Position**: Cursor position is stored when files are closed and restored on reopen
4. **User Preferences**: Settings are persisted through `AppSettings`

```mermaid
graph TD
    subgraph "State Persistence"
        QS["QSettings"] --> WS["Window State"]
        QS --> SP["Splitter Positions"]
        LIB["Library"] --> REC["Recent Files"]
        LIB --> LP["Last Position"]
        AS["AppSettings"] --> UP["User Preferences"]
    end
    
    WS --> MW["MainWindow"]
    SP --> MW
    REC --> DM["DocumentManager"]
    LP --> DM
    UP --> APP["Application Components"]
```

Sources: [src/mainwindow.cpp:274-292](), [src/documentmanager.cpp:567-578]()

## Conclusion

The core architecture of ghostwriter is built around a clean separation of concerns, with well-defined components that handle specific aspects of the application's functionality. The `MainWindow` serves as the central coordinator, while specialized components like `DocumentManager`, `MarkdownEditor`, and `HtmlPreview` provide the features that make ghostwriter a powerful Markdown editor.

By understanding this architecture, developers can more easily navigate the codebase, implement new features, and fix issues within the appropriate components.

---

