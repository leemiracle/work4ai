# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- src/documentmanager.cpp
- src/documentmanager.h
- src/mainwindow.cpp
- src/outlinewidget.h

</details>



ghostwriter is a distraction-free Markdown editor designed to provide a clean, focused writing environment for authors, bloggers, students, and anyone who works with Markdown text. This document provides a high-level overview of ghostwriter's architecture, key components, and workflows.

For information about building and deploying ghostwriter, see [Building and Packaging](#5).

## What is ghostwriter?

ghostwriter is a specialized text editor for Markdown, a plain text markup format created by John Gruber. The application provides a relaxing, distraction-free environment suitable for various writing tasks, from blog posts to academic papers and novels.

Key features include:
- Distraction-free writing environment with focus modes
- Live HTML preview of Markdown rendering
- Flexible theming system with light and dark modes
- Full-screen mode for immersive writing
- Multiple Markdown processor support (cmark-gfm, Pandoc, MultiMarkdown)

Sources: [README.md:1-12](), [CHANGELOG.md:14-19]()

## Core Architecture

Title: Core Architecture of ghostwriter

```mermaid
graph TD
    MainWindow["MainWindow"] --> DocumentManager["DocumentManager"]
    MainWindow --> MarkdownEditor["MarkdownEditor"]
    MainWindow --> HtmlPreview["HtmlPreview"]
    MainWindow --> Sidebar["Sidebar"]
    MainWindow --> ThemeRepo["ThemeRepository"]
    MainWindow --> AppSettings["AppSettings"]
    
    DocumentManager --> MarkdownDocument["MarkdownDocument"]
    MarkdownEditor --> SpellCheckDecorator["SpellCheckDecorator"]
    MarkdownEditor --> MarkdownHighlighter["MarkdownHighlighter"]
    MarkdownEditor --> FindReplace["FindReplace"]
    
    Sidebar --> OutlineWidget["OutlineWidget"]
    Sidebar --> DocumentStatsWidget["DocumentStatisticsWidget"]
    Sidebar --> SessionStatsWidget["SessionStatisticsWidget"]
    Sidebar --> CheatSheetWidget["Markdown Cheat Sheet"]
```

ghostwriter follows a modular architecture centered around the `MainWindow` class, which coordinates various components:

- `DocumentManager`: Manages file operations (open, save, export)
- `MarkdownEditor`: Handles text editing with syntax highlighting
- `HtmlPreview`: Renders Markdown content as HTML in real-time
- `Sidebar`: Contains navigation tools and statistics panels
- `ThemeRepository`: Manages themes for consistent application styling
- `AppSettings`: Centralizes application configuration

Sources: [src/mainwindow.cpp:75-160](), [src/documentmanager.cpp:172-249]()

## Document Processing Flow

Title: Document Processing and Rendering Flow

```mermaid
flowchart LR
    User["User"] --> |"Input"| Editor["MarkdownEditor"]
    
    Editor --> |"Text changes"| Document["MarkdownDocument"]
    Document --> |"Parse"| Highlighter["MarkdownHighlighter"]
    Document --> |"Text content"| Preview["HtmlPreview"]
    
    Highlighter --> |"Format text"| Editor
    Preview --> |"HTML"| WebView["Web View"]
    
    Editor --> |"Save request"| DocManager["DocumentManager"]
    DocManager --> |"Write to disk"| FileSystem[("File System")]
    DocManager --> |"Export"| ExportDialog["ExportDialog"]
    
    ExportDialog --> |"HTML/PDF/etc."| ExportedFile[("Exported File")]
```

The document workflow in ghostwriter:
1. User edits text in the `MarkdownEditor`
2. Changes are stored in the `MarkdownDocument` model
3. The `MarkdownHighlighter` parses the content to apply syntax highlighting
4. The `HtmlPreview` renders the Markdown as HTML for immediate feedback
5. The `DocumentManager` handles saving and exporting operations

Sources: [src/documentmanager.cpp:623-686](), [src/mainwindow.cpp:322-334]()

## Core Components in Detail

### MainWindow

The `MainWindow` class ([src/mainwindow.cpp:75-160]()) serves as the central controller for the application, providing:

- Application initialization and setup
- UI component coordination
- Theme management
- Menu and action handling
- Event processing

The main window creates and coordinates all other major components including the document manager, editor, preview, and sidebar. It handles user events such as key presses and window resizing, and manages the application's state.

Sources: [src/mainwindow.cpp:75-160](), [src/mainwindow.cpp:851-893]()

### DocumentManager

The `DocumentManager` ([src/documentmanager.cpp:172-249]()) handles all document-related operations:

| Responsibility | Description |
|----------------|-------------|
| File Operations | Opening, saving, and closing files |
| File Monitoring | Detecting external changes to open files |
| Autosave | Automatically saving drafts and modified files |
| Export | Converting documents to other formats |
| Session Management | Tracking recently opened files |

The document manager works with the `MarkdownDocument` model to maintain the document state and handle file I/O operations. It also provides functionality for creating untitled documents, managing draft files, and handling file backups.

Sources: [src/documentmanager.h:20-232](), [src/documentmanager.cpp:172-609]()

### MarkdownEditor

The `MarkdownEditor` provides the main text editing interface with features including:

- Syntax highlighting for Markdown elements
- Focus modes (sentence, paragraph, typewriter)
- Hemingway mode (disables backspace/delete for forward-only writing)
- Spell checking integration
- Line numbering and navigation
- Custom formatting commands for Markdown syntax

The editor integrates with the `SpellCheckDecorator` for real-time spell checking and the `MarkdownHighlighter` for syntax highlighting. It handles various text editing operations like indentation, list creation, and formatting options for Markdown.

Sources: [src/mainwindow.cpp:858-893](), [src/mainwindow.cpp:324-331](), [src/mainwindow.cpp:767-796]()

### HtmlPreview

The HTML Preview component renders Markdown as HTML in real-time:

- Supports multiple Markdown processors (cmark-gfm, Pandoc, MultiMarkdown)
- Updates dynamically as you type
- Implements customizable styling
- Renders math equations with MathJax

The preview connects to the selected Markdown processor to convert content and display it in a web view component, providing users with immediate visual feedback of how their Markdown will render.

Sources: [src/mainwindow.cpp:317-322]()

## User Interface Components

Title: User Interface Component Organization

```mermaid
graph TD
    MainWindowUI["MainWindow"] --> MenuBar["MenuBar"]
    MainWindowUI --> EditorArea["Editor Area"]
    MainWindowUI --> SidebarArea["Sidebar"]
    MainWindowUI --> StatusBar["StatusBar"]
    
    EditorArea --> EditorPane["MarkdownEditor Pane"]
    EditorArea --> PreviewPane["HTML Preview Pane"]
    EditorArea --> FindReplacePanel["Find/Replace Panel"]
    
    SidebarArea --> OutlineTab["Outline Widget"]
    SidebarArea --> DocStatsTab["Document Statistics Widget"]
    SidebarArea --> SessionStatsTab["Session Statistics Widget"]
    SidebarArea --> CheatSheetTab["Markdown Cheat Sheet"]
    
    StatusBar --> StatisticsIndicator["Statistics Indicator"]
    StatusBar --> DarkModeButton["Dark Mode Toggle"]
    StatusBar --> HTMLPreviewButton["Preview Toggle"]
    StatusBar --> SidebarButton["Sidebar Toggle"]
    StatusBar --> TimeIndicator["Time Indicator (Full Screen)"]
```

The ghostwriter user interface is organized into several key regions:

1. **Editor Area**: Contains the Markdown editor and optional HTML preview in a split pane
2. **Sidebar**: Houses navigation tools (outline), statistics, and a Markdown reference
3. **Menu Bar**: Provides access to all application functions
4. **Status Bar**: Displays document statistics and quick-access buttons
5. **Find/Replace Panel**: Appears at the bottom when searching text

The sidebar can be toggled on/off and contains different tabs for document navigation, statistics tracking, and Markdown reference. In full-screen mode, additional features like the time indicator are available, and the menu bar can be configured to auto-hide.

Sources: [src/mainwindow.cpp:851-893](), [src/mainwindow.cpp:66-73](), [src/mainwindow.cpp:348-393]()

## Focus Modes and Writing Experience

ghostwriter provides several focus modes to enhance the writing experience:

| Mode | Description |
|------|-------------|
| Distraction-Free | Hides UI elements to focus on content |
| Full Screen | Expands editor to fill the entire screen |
| Focus Mode | Highlights current sentence, paragraph, or line |
| Hemingway Mode | Disables deletion to encourage forward writing |
| Typewriter Mode | Keeps cursor centered vertically on screen |

These modes can be combined to create a customized writing environment. The application also features a dark mode toggle for comfortable writing in different lighting conditions.

Sources: [src/mainwindow.cpp:324-349](), [src/mainwindow.cpp:351-393](), [CHANGELOG.md:301-316]()

## File Management

ghostwriter handles various file operations through the DocumentManager class:

- Opening Markdown files with multiple format support (`.md`, `.markdown`, `.mdown`, etc.)
- Autosaving drafts of untitled documents
- Creating file backups before saving
- Monitoring files for external changes
- Exporting to various formats (HTML, PDF, ODT, EPUB) via external processors

The application maintains a history of recently opened files and can restore the last session on startup if configured to do so.

Sources: [src/documentmanager.cpp:342-366](), [src/documentmanager.cpp:500-563](), [README.md:113-129]()

## External Markdown Processors

ghostwriter has built-in support for cmark-gfm and can detect and use additional Markdown processors:

- Pandoc: Full-featured document converter with extensive format support
- MultiMarkdown: Extended Markdown implementation with tables and metadata
- cmark: CommonMark specification implementation

These processors are used for both the live HTML preview and for exporting to different file formats. The application auto-detects installed processors at startup.

Sources: [README.md:127-130](), [CHANGELOG.md:259-261]()

## Conclusion

ghostwriter provides a clean, distraction-free environment for Markdown writing with powerful features like real-time preview, multiple focus modes, and flexible export options. The application's modular architecture allows for easy extension and customization.

For more detailed information about specific components, please refer to the following pages:
- [Core Architecture](#2)
- [Main Window and Document Management](#2.1)
- [Markdown Editor and Highlighting](#2.2)
- [HTML Preview System](#2.3)
- [UI Components and Styling](#4)

Sources: [README.md:1-12](), [CHANGELOG.md:14-39]()

---

# Page: Core Architecture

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

# Page: Main Window and Document Management

# Main Window and Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- resources/banner.png
- src/documentmanager.cpp
- src/documentmanager.h
- src/mainwindow.cpp
- src/mainwindow.h
- src/outlinewidget.h

</details>



## Purpose and Scope

This document details the MainWindow class and DocumentManager class which together form the backbone of the ghostwriter application. The MainWindow serves as the primary container for all UI components, while the DocumentManager handles the entire lifecycle of document files including creation, opening, saving, and monitoring for external changes.

For information about the Markdown editor component specifically, see [Markdown Editor and Highlighting](#2.2). For details about the HTML preview functionality, see [HTML Preview System](#2.3).

## Main Window Overview

The MainWindow class creates and manages the application's user interface, including the editor, sidebar, HTML preview, and status indicators. It's responsible for handling application-level events, coordinating interactions between components, and managing application state.

### Component Architecture

**Title: Main Window and Document Manager Architecture**

```mermaid
graph TD
    subgraph "Main Application"
        MainWindow["MainWindow"] -->|"creates/owns"| DocumentManager["DocumentManager"]
        MainWindow -->|"contains"| Editor["MarkdownEditor"]
        MainWindow -->|"contains"| HTMLPreview["HtmlPreview"]
        MainWindow -->|"contains"| Sidebar["Sidebar"]
        MainWindow -->|"contains"| StatusBar["Status Bar Widgets"]
        MainWindow -->|"uses"| AppSettings["AppSettings"]
        MainWindow -->|"uses"| Theme["Theme"]
        
        Sidebar -->|"contains"| OutlineWidget["OutlineWidget"]
        Sidebar -->|"contains"| DocStats["DocumentStatisticsWidget"]
        Sidebar -->|"contains"| SessionStats["SessionStatisticsWidget"]
        Sidebar -->|"contains"| CheatSheet["CheatSheetWidget"]
        
        StatusBar -->|"contains"| FindReplace["FindReplace"]
        StatusBar -->|"contains"| StatsIndicator["StatisticsIndicator"]
        
        DocumentManager -->|"manages"| MarkdownDocument["MarkdownDocument"]
        DocumentManager -->|"uses"| AsyncWriter["AsyncTextWriter"]
        DocumentManager -->|"monitors with"| FileWatcher["QFileSystemWatcher"]
    end
```

Sources: [src/mainwindow.h:46-152](), [src/mainwindow.cpp:73-110](), [src/documentmanager.h:18-233]()

## MainWindow Class

### Initialization and Structure

When ghostwriter starts, the MainWindow initializes in the following sequence:

1. Loads the application settings and theme
2. Sets up the UI components and actions
3. Establishes signal/slot connections between components
4. Shows the window and applies the theme
5. Loads an existing file (if specified) or creates a new document

**Title: MainWindow Initialization Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MW as "MainWindow"
    participant Gui as "UI Components"
    participant DM as "DocumentManager"
    participant Theme as "ThemeRepository"
    
    App->>MW: "Create MainWindow with filePath"
    MW->>MW: "Load appSettings"
    MW->>Theme: "loadTheme()"
    MW->>MW: "setupGui()"
    MW->>MW: "setupActions()"
    MW->>MW: "Connect signals/slots"
    MW->>MW: "show()"
    MW->>MW: "applyTheme()"
    MW->>MW: "adjustEditor()"
    
    alt "Valid filePath exists"
        MW->>DM: "openFileAt(fileToOpen)"
    else "No valid file"
        MW->>DM: "createUntitled()"
    end
```

Sources: [src/mainwindow.cpp:73-160]()

### Key UI Components

The MainWindow class manages several key UI components:

| Component | Type | Purpose |
|-----------|------|---------|
| editor | MarkdownEditor | Central text editing component |
| documentManager | DocumentManager | Handles document file operations |
| htmlPreview | HtmlPreview | Displays rendered Markdown preview |
| sidebar | Sidebar | Contains outline, statistics, and cheat sheet |
| findReplace | FindReplace | Search and replace functionality |
| spelling | SpellCheckDecorator | Provides spell checking |
| statusIndicator | QLabel | Shows operation status messages |
| statisticsIndicator | StatisticsIndicator | Displays document statistics |
| timeIndicator | TimeLabel | Shows current time in full screen |

These components are created and configured in the `setupGui()` method:

Sources: [src/mainwindow.cpp:851-913](), [src/mainwindow.h:98-118]()

### Event Handling

MainWindow handles various application-level events:

1. **Keyboard Events**: Processes keyboard shortcuts and Escape key for exiting full screen
2. **Window Events**: Manages resize, close, and focus changes
3. **Menu Bar Events**: Handles menu activation in full screen mode
4. **State Changes**: Manages transitions between normal, focus, and full screen modes

Key event processing is implemented in the `keyPressEvent()` method:

Sources: [src/mainwindow.cpp:205-239]()

## DocumentManager Class

The DocumentManager class handles the complete lifecycle of document files within the application.

### Document Lifecycle Management

**Title: Document Lifecycle State Diagram**

```mermaid
stateDiagram-v2
    [*] --> Untitled: "createUntitled()"
    Untitled --> SavedFile: "saveAs()"
    SavedFile --> SavedFile: "save()"
    SavedFile --> Modified: "Edit document"
    Modified --> SavedFile: "save()"
    Modified --> Untitled: "close() & createUntitled()"
    SavedFile --> Untitled: "close() & createUntitled()"
    Untitled --> [*]: "Application exit"
    SavedFile --> [*]: "Application exit"
    Modified --> [*]: "Save & exit"
```

DocumentManager controls the following aspects of a document's lifecycle:

1. **Creation**: Creating new untitled documents
2. **Opening**: Loading files from disk
3. **Saving**: Saving documents to disk (with auto-save options)
4. **Closing**: Closing documents and handling unsaved changes
5. **Monitoring**: Watching for external file changes

Sources: [src/documentmanager.cpp:172-225](), [src/documentmanager.h:24-232]()

### File Operations

The DocumentManager provides methods for various file operations:

| Method | Purpose |
|--------|---------|
| open() | Prompts user to select a file to open |
| openFileAt(location) | Opens a specified file at a given cursor position |
| createUntitled() | Creates a new empty document |
| saveFile() | Smart save (saveAs if draft, save otherwise) |
| save() | Saves current document to its file path |
| saveAs() | Saves document to a new location |
| reload() | Reloads the file from disk |
| rename() | Renames the current document file |
| close() | Closes the current document |
| exportFile() | Exports the document to other formats |

Sources: [src/documentmanager.cpp:343-621](), [src/documentmanager.h:139-228]()

### Document Saving Process

**Title: Document Save Process Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant MW as "MainWindow"
    participant DM as "DocumentManager"
    participant Writer as "AsyncTextWriter"
    participant FS as "FileSystem"
    
    User->>MW: "Trigger save action"
    MW->>DM: "saveFile()"
    
    alt "Is draft or new document"
        DM->>DM: "saveAs()"
        DM->>User: "Show file dialog"
        User->>DM: "Select file path"
    else "Existing document"
        DM->>DM: "save()"
    end
    
    DM->>DM: "saveFile() implementation"
    DM->>Writer: "write(document->toPlainText())"
    Writer->>FS: "Write file asynchronously"
    Writer-->>DM: "writeComplete signal"
    DM-->>MW: "documentModifiedChanged(false)"
    MW->>MW: "Update window title and UI"
```

Sources: [src/documentmanager.cpp:502-523](), [src/documentmanager.cpp:682-716](), [src/mainwindow.cpp:495-504]()

### File Change Monitoring

DocumentManager monitors open files for external changes using QFileSystemWatcher. When a file is modified externally, it prompts the user to reload:

```cpp
void DocumentManagerPrivate::onFileChangedExternally(const QString &path)
{
    // Check if file was modified externally
    if (!saveInProgress && (fileInfo.lastModified() > document->timestamp())) {
        // Prompt user to reload
        int response = MessageBoxHelper::question(
            editor,
            DocumentManager::tr("The document has been modified by another program."),
            DocumentManager::tr("Would you like to reload the document?")
        );

        if (QMessageBox::Yes == response) {
            q->reload();
        }
    }
}
```

Sources: [src/documentmanager.cpp:623-680]()

### Autosave and Backup Functionality

DocumentManager provides automatic saving and backup functionality:

1. **Autosave**: Periodically saves documents when enabled
2. **Backup**: Creates backup copies of files before saving
3. **Draft Management**: Automatically saves untitled documents to a draft folder

The autosave timer is initialized in the constructor:

```cpp
// Set up auto-save timer to save the file once every minute
d->autoSaveTimer = new QTimer(this);
d->autoSaveTimer->start(60000);

connect(d->autoSaveTimer, &QTimer::timeout, [d]() {
    d->autoSaveFile();
});
```

Sources: [src/documentmanager.cpp:221-227](), [src/documentmanager.cpp:950-957](), [src/documentmanager.cpp:911-948]()

## Interaction Between MainWindow and DocumentManager

### Signal-Slot Connections

MainWindow establishes connections with DocumentManager to respond to document changes:

```cpp
connect(documentManager, &DocumentManager::documentDisplayNameChanged, 
        this, &MainWindow::changeDocumentDisplayName);
connect(documentManager, &DocumentManager::documentModifiedChanged, 
        this, &MainWindow::setWindowModified);
connect(documentManager, &DocumentManager::operationStarted, 
        this, &MainWindow::onOperationStarted);
connect(documentManager, &DocumentManager::operationFinished, 
        this, &MainWindow::onOperationFinished);
```

Sources: [src/mainwindow.cpp:902-907]()

### Operation Progress Indicators

When DocumentManager performs lengthy operations like file loading, signals are emitted to update the UI:

1. `operationStarted`: Signals the beginning of an operation with a description
2. `operationUpdate`: Provides updates during the operation
3. `operationFinished`: Signals completion of the operation

MainWindow responds to these signals by updating the status indicators:

```cpp
void MainWindow::onOperationStarted(const QString &description)
{
    if (!description.isNull()) {
        statusIndicator->setText(description);
    }

    statisticsIndicator->hide();
    statusIndicator->show();
    this->update();
    qApp->processEvents();
}

void MainWindow::onOperationFinished()
{
    statusIndicator->setText(QString());
    statisticsIndicator->show();
    statusIndicator->hide();
    this->update();
    qApp->processEvents();
}
```

Sources: [src/mainwindow.cpp:506-525](), [src/documentmanager.h:88-121]()

## Special Features

### Session Management

DocumentManager integrates with the Library class to provide session management:

1. **Last Opened File**: Records and restores the last opened file
2. **Cursor Position**: Preserves cursor position between sessions
3. **Recent Files History**: Maintains a list of recently opened files

The MainWindow provides UI for interacting with the session history:

```cpp
void MainWindow::refreshRecentFiles()
{
    if (appSettings->fileHistoryEnabled()) {
        Library library;
        BookmarkList recentFiles = library.recentFiles(MAX_RECENT_FILES);

        for (int i = 0; i < recentFilesActions.size(); i++) {
            QAction *action = recentFilesActions.at(i);

            if (i < recentFiles.size()) {
                QString path = recentFiles.at(i).filePath();
                action->setText(path);
                action->setData(path);
                action->setVisible(true);
            } else {
                action->setText("");
                action->setData(QVariant());
                action->setVisible(false);
            }
        }

        appAction(AppActions::ReopenLastClosed)->setEnabled(!recentFiles.isEmpty());
    } else {
        appAction(AppActions::ReopenLastClosed)->setEnabled(false);
    }
}
```

Sources: [src/mainwindow.cpp:456-481](), [src/documentmanager.cpp:575-578]()

### Window State Management

MainWindow provides various window states:

1. **Normal Mode**: Standard editing view
2. **Focus Mode**: Distraction-free editing with minimal UI
3. **Full Screen Mode**: Expanded editing area with optional hidden menu bar
4. **HTML Preview**: Split view with live preview of rendered Markdown

These states can be toggled through menu actions and keyboard shortcuts:

Sources: [src/mainwindow.cpp:323-393]()

## Conclusion

The MainWindow and DocumentManager form the architectural foundation of ghostwriter. The MainWindow manages the user interface and coordinates interactions between components, while the DocumentManager handles document lifecycle and file operations. Together, they provide a robust framework for document editing with features like auto-save, file monitoring, and session management.

Sources: [src/mainwindow.cpp](), [src/documentmanager.cpp]()

---

# Page: Markdown Editor and Highlighting

# Markdown Editor and Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- src/editor/markdowneditor.cpp
- src/editor/markdownhighlighter.cpp
- src/findreplace.h
- src/markdown/cmarkgfmapi.cpp
- src/markdown/markdownnode.cpp
- src/markdown/markdownnode.h
- widgets.qss

</details>



This document provides a detailed technical overview of the Markdown editing and syntax highlighting system in ghostwriter. It explains how the editor processes Markdown text, applies syntax highlighting, and implements features like auto-pairing and block rendering. For information about the HTML preview functionality, see [HTML Preview System](#2.3).

## Overview

The Markdown editing and highlighting system consists of several key components that work together to provide a distraction-free writing experience with real-time syntax highlighting. The system uses the cmark-gfm library (CommonMark with GitHub Flavored Markdown extensions) to parse Markdown text into an Abstract Syntax Tree (AST), which is then used for highlighting and other features.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Markdown Editing System"
        ME["MarkdownEditor"] --> MH["MarkdownHighlighter"]
        ME --> MD["MarkdownDocument"]
        MH --> MD
        MD --> AST["MarkdownAST"]
        AST --> MN["MarkdownNode"]
        MD --> CGFM["CmarkGfmAPI"]
    end
    
    subgraph "Supporting Components"
        ME --> FR["FindReplace"]
        ME --> CS["ColorScheme"]
        ME --> KB["Keyboard Handling"]
    end
    
    KB --> AP["Auto-Pairing"]
    KB --> LF["List Formatting"]
```

Sources: [src/editor/markdowneditor.cpp:210-333](), [src/editor/markdownhighlighter.cpp:82-118]()

## MarkdownEditor Class

The `MarkdownEditor` class is the central component of the editing system. It extends Qt's `QPlainTextEdit` to provide Markdown-specific editing capabilities.

### Key Features

- Syntax highlighting with customizable color schemes
- Auto-pairing of characters like `*`, `_`, brackets, and quotes
- Line break visualization
- Focus mode (highlighting only the current paragraph/sentence)
- Hemingway mode (disabling backspace and delete keys)
- Support for block elements (blockquotes, code blocks)
- Intelligent list handling
- Image drag-and-drop support

### Initialization and Setup

The `MarkdownEditor` constructor initializes the editor with:
- A `MarkdownDocument` that holds the text content
- A `ColorScheme` for syntax highlighting
- Various regular expressions for identifying Markdown structures
- Event connections for cursor position changes and text content changes

Sources: [src/editor/markdowneditor.cpp:210-333](), [src/editor/markdowneditor.cpp:625-672]()

### Architecture Diagram

```mermaid
classDiagram
    class MarkdownEditor {
        -MarkdownDocument textDocument
        -MarkdownHighlighter highlighter
        -bool autoMatchEnabled
        -bool bulletPointCyclingEnabled
        -bool hemingwayModeEnabled
        -FocusMode focusMode
        +paintEvent(QPaintEvent)
        +keyPressEvent(QKeyEvent)
        +setColorScheme(ColorScheme)
        +setHemingWayModeEnabled(bool)
        +setFocusMode(FocusMode)
    }
    
    class MarkdownHighlighter {
        -ColorScheme colors
        -MarkdownEditor editor
        +highlightBlock(QString)
        +setColorScheme(ColorScheme)
        +setFont(QString, double)
    }
    
    class MarkdownDocument {
        -MarkdownAST* markdownAST
        +parseDocument()
    }
    
    MarkdownEditor --> MarkdownHighlighter: creates
    MarkdownEditor --> MarkdownDocument: uses
    MarkdownHighlighter --> MarkdownDocument: highlights
```

Sources: [src/editor/markdowneditor.cpp:59-184](), [src/editor/markdownhighlighter.cpp:33-80]()

## Text Rendering and Painting

The `MarkdownEditor` overrides the `paintEvent` method to provide custom rendering of Markdown elements:

1. It renders backgrounds for block elements (blockquotes, code blocks)
2. Draws line break symbols when a line ends with two spaces
3. Renders unbreakable spaces with a special indicator
4. Custom-draws the text cursor

The rendering process traverses visible text blocks and applies appropriate formatting based on their Markdown structure.

Sources: [src/editor/markdowneditor.cpp:347-610]()

### Rendering Process Flow

```mermaid
flowchart TD
    PE["paintEvent()"] --> RBG["Render Block Backgrounds"]
    RBG --> DT["Draw Text (QPlainTextEdit::paintEvent)"]
    DT --> RLB["Render Line Breaks"]
    RLB --> RUS["Render Unbreakable Spaces"]
    RUS --> RC["Render Cursor"]
    
    subgraph "Block Background Rendering"
        RBG --> FB["Find First Visible Block"]
        FB --> LBT["Loop Through Blocks"]
        LBT --> IBA{"Inside Block Area?"}
        IBA -->|"Yes"| UBR["Update Block Rectangle"]
        IBA -->|"No"| NBA{"New Block Area?"}
        NBA -->|"Yes"| SBR["Start Block Rectangle"]
        NBA -->|"No"| EBA{"End Block Area?"}
        EBA -->|"Yes"| DBR["Draw Block Rectangle"]
    end
```

Sources: [src/editor/markdowneditor.cpp:347-497]()

## Syntax Highlighting System

The `MarkdownHighlighter` class extends `QSyntaxHighlighter` to provide syntax highlighting for Markdown text. It works by:

1. Processing the document's AST (Abstract Syntax Tree)
2. Identifying different Markdown elements (headings, lists, emphasis, etc.)
3. Applying appropriate text formatting based on the element type

### Highlighting Process

The highlighter uses the `highlightBlock` method to format each line of text. For each block, it:

1. Finds the corresponding Markdown node in the AST
2. Determines the formatting based on the node type (heading, list, code, etc.)
3. Applies the formatting using the color scheme
4. Sets block state for multi-line elements (like code blocks or blockquotes)

Sources: [src/editor/markdownhighlighter.cpp:138-193](), [src/editor/markdownhighlighter.cpp:271-616]()

### Node Formatting Table

| Node Type | Formatting Applied |
|-----------|-------------------|
| Heading | Bold, larger font size (optional), heading color |
| Blockquote | Blockquote color, italic (optional) |
| List Item | Bold for markup, list color |
| Code Block | Code color, special background |
| Emphasis | Italic or underline (configurable) |
| Strong | Bold |
| Link | Link color |
| Image | Image color |

Sources: [src/editor/markdownhighlighter.cpp:271-616]()

## Markdown Parsing System

Ghostwriter uses the cmark-gfm library for parsing Markdown text. The parsing system consists of:

1. `CmarkGfmAPI` - A wrapper around the cmark-gfm library
2. `MarkdownAST` - A representation of the document's Abstract Syntax Tree
3. `MarkdownNode` - Individual nodes in the AST representing Markdown elements

### Node Hierarchy Diagram

```mermaid
graph TD
    subgraph "Node Types"
        Document --> BlockTypes
        Document --> InlineTypes
        
        BlockTypes --> BQ["BlockQuote"]
        BlockTypes --> Lists["Lists (Numbered/Bullet/Task)"]
        BlockTypes --> CB["CodeBlock"]
        BlockTypes --> Para["Paragraph"]
        BlockTypes --> Head["Heading"]
        BlockTypes --> Table["Table Elements"]
        
        InlineTypes --> Text
        InlineTypes --> EM["Emphasis"]
        InlineTypes --> ST["Strong"]
        InlineTypes --> CD["Code"]
        InlineTypes --> LN["Link"]
        InlineTypes --> IM["Image"]
        InlineTypes --> STR["Strikethrough"]
    end
```

Sources: [src/markdown/markdownnode.h:24-63](), [src/markdown/markdownnode.cpp:226-240]()

### Parsing Process

```mermaid
sequenceDiagram
    participant ME as MarkdownEditor
    participant MD as MarkdownDocument
    participant CGFM as CmarkGfmAPI
    participant AST as MarkdownAST
    participant MH as MarkdownHighlighter
    
    ME->>MD: setPlainText(text)
    MD->>CGFM: parse(text)
    CGFM->>AST: create AST from cmark-gfm tree
    AST->>MD: store AST
    ME->>MH: document changed
    MH->>AST: find nodes for current block
    MH->>ME: apply formatting
```

Sources: [src/markdown/cmarkgfmapi.cpp:55-88](), [src/editor/markdowneditor.cpp:612-622]()

## Editor Features

### Auto-Pairing

The editor automatically inserts matching pairs of characters when typing the opening character:

- Quotes (`"`, `'`)
- Brackets (`(`, `[`, `{`)
- Markdown markers (`*`, `_`, `` ` ``)

This behavior is implemented in the `keyPressEvent` handler with helper methods that check context to determine when auto-pairing should be applied.

Sources: [src/editor/markdowneditor.cpp:963-1026](), [src/editor/markdowneditor.cpp:59-184]()

### List Formatting

The editor provides intelligent list handling:

- Auto-continuation of lists when pressing Enter
- Support for various list markers (asterisks, plus signs, minus signs)
- Numbered list continuation with automatic numbering
- Task list support with checkboxes

These features are implemented through methods like `handleCarriageReturn()` and `insertPrefixForBlocks()`.

Sources: [src/editor/markdowneditor.cpp:1154-1202]()

### Focus Modes

The editor supports several focus modes to improve concentration:

- `FocusModeDisabled` - Normal editing
- `FocusModeSentence` - Highlights only the current sentence
- `FocusModeParagraph` - Highlights only the current paragraph
- `FocusModeTypewriter` - Keeps the current line centered vertically

Focus modes are implemented by adjusting text opacity for non-focused areas during rendering.

Sources: [src/editor/markdowneditor.cpp:648-672]()

### Appearance Customization

The editor's appearance can be customized with:

- Color schemes for syntax highlighting
- Font selection and sizing
- Editor width settings (narrow, medium, wide)
- Corner style (rounded or square)

The highlighter and editor work together to apply these customizations across the document.

Sources: [src/editor/markdowneditor.cpp:674-693](), [src/editor/markdownhighlighter.cpp:218-263]()

## Integration with Find/Replace

The editor integrates with the `FindReplace` class to provide search functionality:

- In-document text search
- Case-sensitive or case-insensitive search
- Regular expression support
- Replace and replace all operations

The `FindReplace` widget is typically displayed above or below the editor and interacts with the editor to perform search operations.

Sources: [src/findreplace.h:16-105]()

## Style and Appearance

The editor's visual appearance is defined through Qt stylesheets and the application's theming system. The `widgets.qss` file contains style definitions for various editor components, including:

- Scrollbars
- Text colors
- Selection colors
- Background colors
- Spacing and margins

The editor receives a `ColorScheme` object that defines colors for different Markdown elements, which are then applied by the highlighter.

Sources: [widgets.qss:228-240](), [src/editor/markdowneditor.cpp:674-693]()

This modular design allows for complete customization of the editor's appearance while maintaining consistent styling across the application.

---

# Page: HTML Preview System

# HTML Preview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/react/LICENSE
- 3rdparty/react/react-dom.production.min.js
- 3rdparty/react/react.production.min.js
- resources.qrc
- resources/preview.css
- resources/preview.html

</details>



This document details the HTML Preview system in ghostwriter, which provides a real-time rendered view of Markdown content as users type. The preview system automatically converts markdown syntax into formatted HTML, including support for math expressions via MathJax.

## Overview

The HTML Preview System is a core component of ghostwriter that displays a rendered HTML representation of the markdown document being edited. It updates dynamically as the user types, providing immediate visual feedback on how the final document will appear.

Key features include:
- Live rendering of markdown syntax
- Mathematical equation support via MathJax
- Automatic scrolling to edited content
- Synchronized styling with the application theme

### Architecture Diagram

```mermaid
graph TD
    subgraph "Application"
        MarkdownEditor["MarkdownEditor"]
        HtmlPreview["HtmlPreview"]
        PreviewProxy["PreviewProxy"]
    end
    
    subgraph "WebView"
        ReactApp["React Application"]
        LivePreview["LivePreview Component"]
        MathJax["MathJax Library"]
    end
    
    MarkdownEditor -->|"Text changes"| HtmlPreview
    HtmlPreview -->|"Updates HTML"| PreviewProxy
    PreviewProxy -->|"Qt WebChannel"| ReactApp
    ReactApp -->|"Renders"| LivePreview
    LivePreview -->|"Math processing"| MathJax
    
    PreviewProxy -->|"styleSheet"| LivePreview
    PreviewProxy -->|"htmlContent"| LivePreview
    PreviewProxy -->|"mathEnabled"| LivePreview
```

Sources: [resources/preview.html:66-83]()

## Communication Architecture

The preview system uses the Qt WebChannel to enable communication between the C++ application and the web-based preview. This creates a bridge between the native application and the HTML/JavaScript environment.

```mermaid
sequenceDiagram
    participant Editor as "MarkdownEditor"
    participant Preview as "HtmlPreview"
    participant Proxy as "PreviewProxy"
    participant WebView as "WebView"
    participant React as "React LivePreview"
    participant MathJax as "MathJax"
    
    Editor->>Preview: Text changes
    Preview->>Proxy: Update HTML content
    Preview->>Proxy: Update CSS styling
    Proxy->>WebView: Send via Qt WebChannel
    WebView->>React: Update state (HTML/CSS)
    React->>React: Re-render content
    React->>MathJax: Process math expressions
    React->>WebView: Update DOM
```

Sources: [resources/preview.html:68-83]()

## Component Structure

### HTML Preview Template

The preview system is built around a React-based HTML template. This template establishes the structure of the preview and handles the dynamic updating of content.

The core HTML template:
- Loads MathJax for math equation rendering
- Loads React libraries for component rendering
- Establishes a Qt WebChannel connection
- Defines React components for updating the preview

Sources: [resources/preview.html:1-33]()

### LivePreview React Component

The `LivePreview` React component is the central element that manages the preview content. It receives updates from the Qt application and renders them in the WebView.

Key responsibilities of the LivePreview component:
- Initializing the WebChannel connection with the Qt application
- Updating HTML content when changes occur
- Loading and applying stylesheet changes
- Enabling/disabling MathJax processing
- Handling scrolling to keep the view focused on edited content

```mermaid
graph TD
    subgraph "React Component Hierarchy"
        ReactDOM["ReactDOM.render()"]
        ErrorBoundary["ErrorBoundary"]
        LivePreview["LivePreview"]
        HTMLParser["HTMLReactParser"]
    end
    
    ReactDOM -->|"Renders"| ErrorBoundary
    ErrorBoundary -->|"Contains"| LivePreview
    LivePreview -->|"Uses"| HTMLParser
    LivePreview -->|"State"| PreviewState["State: 
        - livePreviewHTML
        - mathEnabled"]
    
    PreviewState -->|"Affects rendering"| HTMLParser
```

Sources: [resources/preview.html:35-177]()

## Communication Protocol

The preview uses a simple message passing protocol through the Qt WebChannel. The PreviewProxy object exposes properties and signals that the LivePreview component connects to.

### PreviewProxy Interface

The PreviewProxy provides three key pieces of information:

1. **htmlContent** - The converted HTML from the markdown text
2. **styleSheet** - CSS styling to match the application theme
3. **mathEnabled** - Flag to toggle math processing

```mermaid
graph LR
    subgraph "Qt C++ Side"
        PreviewProxy["PreviewProxy"]
    end
    
    subgraph "JavaScript Side"
        Channel["QWebChannel"]
        LivePreview["LivePreview Component"]
    end
    
    PreviewProxy -->|"htmlChanged signal"| Channel
    PreviewProxy -->|"styleSheetChanged signal"| Channel
    PreviewProxy -->|"mathToggled signal"| Channel
    
    Channel -->|"htmlContent"| LivePreview
    Channel -->|"styleSheet"| LivePreview
    Channel -->|"mathEnabled"| LivePreview
```

Sources: [resources/preview.html:72-83]()

## Preview Styling

The preview's appearance is synchronized with the application theme through dynamic CSS updates.

Key styling features:
- Stylesheet is sent from the application to the preview
- CSS variables handle theme colors and fonts
- Standard markdown elements (headings, lists, code blocks, etc.) are styled consistently

The CSS defines styles for:
- Scrollbars
- Typography (headings, paragraphs, etc.)
- Code blocks with syntax highlighting
- Tables and grid layouts
- Blockquotes and horizontal rules
- Interactive elements

Sources: [resources/preview.css:1-167]()

## Math Rendering

MathJax integration enables the preview to render mathematical expressions written in LaTeX syntax.

```mermaid
graph TD
    subgraph "Math Processing"
        LaTeX["LaTeX Math Syntax"]
        MathJaxConfig["MathJax Configuration"]
        MathJaxProcessor["MathJax Processor"]
        SVGOutput["SVG Math Rendering"]
    end
    
    LaTeX -->|"Contained in"| MarkdownText["Markdown Text"]
    MarkdownText -->|"Converted to"| HTML["HTML Content"]
    HTML -->|"Processed by"| MathJaxProcessor
    MathJaxConfig -->|"Configures"| MathJaxProcessor
    MathJaxProcessor -->|"Generates"| SVGOutput
    SVGOutput -->|"Displayed in"| Preview["Preview"]
```

MathJax is configured to process:
- Inline math expressions between `$` symbols
- Block expressions between `\[` and `\]`
- Supporting both inline and display math modes

Sources: [resources/preview.html:10-16](), [resources/preview.html:25](), [resources/preview.html:102-110]()

## Preview Updates and DOM Handling

The LivePreview component uses several mechanisms to ensure smooth updates:

1. **React State Updates**: HTML content is stored in React state and updated when changes occur
2. **MathJax Processing**: When math is enabled, MathJax processes the content after each update
3. **Mutation Observer**: Tracks DOM changes to handle scrolling to the edited content
4. **Error Boundary**: Catches rendering errors to prevent the entire preview from crashing

Sources: [resources/preview.html:45-61](), [resources/preview.html:102-123](), [resources/preview.html:130-171](), [resources/preview.html:179-197]()

## Scrolling Synchronization

A key user experience feature is the ability for the preview to automatically scroll to show the content currently being edited. This is implemented using a MutationObserver that monitors DOM changes.

```mermaid
graph TD
    subgraph "Scroll Synchronization"
        Editor["Editor Position"]
        DOM["Preview DOM"]
        Observer["MutationObserver"]
        ScrollFunc["scrollToChange()"]
    end
    
    Editor -->|"Edit causes"| ContentChange["Content Change"]
    ContentChange -->|"Updates"| DOM
    DOM -->|"Monitored by"| Observer
    Observer -->|"Triggers"| ScrollFunc
    ScrollFunc -->|"Scrolls to"| ChangedElement["Changed Element"]
```

The scrolling logic:
1. Detects which DOM element has changed
2. For attributes, uses the target element
3. For character data, uses the parent node
4. For child list changes, uses the added/removed nodes
5. Calls `scrollIntoView()` on the identified element

Sources: [resources/preview.html:45-61](), [resources/preview.html:130-171]()

## Integration with the Editor

The HTML Preview system is tightly integrated with the markdown editor:

1. **Real-time Updates**: Changes in the editor immediately trigger preview updates
2. **Theme Synchronization**: Preview styling automatically matches the application theme
3. **Feature Toggles**: Settings like math rendering can be enabled/disabled through the application

This creates a seamless editing experience where users can write in markdown syntax while seeing the formatted output in real-time.

Sources: [resources/preview.html:72-83]()

## External Libraries

The preview system relies on several external JavaScript libraries:

| Library | Purpose |
|---------|---------|
| React | UI component library for rendering the preview |
| ReactDOM | DOM manipulation for React components |
| HTML-React-Parser | Converts HTML strings to React elements |
| MathJax | Mathematical expression rendering |
| Qt WebChannel | Communication with the Qt application |

The use of these libraries enables advanced rendering capabilities while maintaining performance and stability.

Sources: [resources/preview.html:25-29](), [resources.qrc:7-67]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- poqm/ca/ghostwriter_qt.po
- poqm/ca@valencia/ghostwriter_qt.po
- poqm/de/ghostwriter_qt.po
- poqm/es/ghostwriter_qt.po
- poqm/fr/ghostwriter_qt.po
- poqm/ja/ghostwriter_qt.po
- poqm/ka/ghostwriter_qt.po
- poqm/nl/ghostwriter_qt.po
- poqm/pt/ghostwriter_qt.po
- poqm/sk/ghostwriter_qt.po
- poqm/sl/ghostwriter_qt.po
- poqm/tr/ghostwriter_qt.po
- poqm/uk/ghostwriter_qt.po
- poqm/zh_CN/ghostwriter_qt.po
- poqm/zh_TW/ghostwriter_qt.po

</details>



## Purpose and Overview

This document provides a comprehensive overview of Ghostwriter's internationalization (i18n) system, which enables the application to be translated and used in multiple languages. The internationalization framework in Ghostwriter leverages Qt's translation mechanisms to provide a seamless multilingual experience for users.

## Translation System Architecture

The internationalization system in Ghostwriter follows the standard Qt translation workflow, with source strings being marked for translation in the code, extracted to template files, translated, and then loaded at runtime.

```mermaid
flowchart TD
    subgraph "Development Phase"
        SourceCode["Source Code\nwith tr() calls"] --> POTFile["Template (.pot) File"]
        POTFile --> |"Translation"| POFiles["Language-specific .po Files"]
    end
    
    subgraph "Build/Distribution Phase"
        POFiles --> |"Compilation"| QMFiles["Binary .qm Files"]
    end
    
    subgraph "Runtime Phase"
        QMFiles --> TranslationLoader["Translation Loader"]
        LocaleSettings["User Locale Settings"] --> TranslationLoader
        TranslationLoader --> UI["Translated User Interface"]
    end
    
    classDef phase fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Development Phase" phase;
    class "Build/Distribution Phase" phase;
    class "Runtime Phase" phase;
```

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`

### Source String Marking

In the source code, strings that need translation are marked with Qt's `tr()` function or related translation methods. This makes the strings available for extraction:

```cpp
// Example of how strings are marked in the source code
setWindowTitle(tr("Set Application Language"));
```

When extracted, these strings become the source strings (`msgid`) in translation files.

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1021`

## Translation Files Organization

### File Structure

Ghostwriter's translation files are organized in the `poqm` directory with the following structure:

```
poqm/
├── zh_CN/
│   └── ghostwriter_qt.po     # Chinese (Simplified)
├── de/
│   └── ghostwriter_qt.po     # German
├── fr/
│   └── ghostwriter_qt.po     # French
├── es/
│   └── ghostwriter_qt.po     # Spanish
└── ...                       # Other language files
```

Each `.po` file contains translations for a specific language, and all follow the standard Portable Object (PO) format used by the gettext system.

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`, `poqm/ca@valencia/ghostwriter_qt.po`, `poqm/ca/ghostwriter_qt.po`

### PO File Format

Each translation entry in a PO file includes:

1. Source file reference comments showing where the string appears in code
2. Message context information (typically the class name and namespace)
3. Original string (`msgid`)
4. Translated string (`msgstr`)

Example from the Chinese translation file:

```
#: src/settings/localedialog.cpp:36
msgctxt "ghostwriter::LocaleDialog|"
msgid "Set Application Language"
msgstr "设置应用程序语言"
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1021`

### Message Contexts

Qt uses message contexts to disambiguate identical strings that might need different translations depending on where they appear. In Ghostwriter, these contexts typically include the class name and namespace:

```
msgctxt "ghostwriter::DocumentManager|"
msgid "Open File"
msgstr "打开文件"
```

This ensures that if the same string "Open File" appears in different places with potentially different translations, the correct translation will be used based on context.

Sources: `poqm/zh_CN/ghostwriter_qt.po:551-553`

## Supported Languages

Ghostwriter includes translations for numerous languages, including:

| Language Code | Language Name |
|---------------|---------------|
| zh_CN         | Chinese (Simplified) |
| de            | German |
| fr            | French |
| es            | Spanish |
| ca            | Catalan |
| ca@valencia   | Catalan (Valencian) |
| tr            | Turkish |
| sl            | Slovenian |
| uk            | Ukrainian |
| nl            | Dutch |
| pt            | Portuguese |
| ja            | Japanese |

Sources: All `.po` files in the `poqm` directory

## Language Selection System

Ghostwriter provides a user interface for selecting the application language through the `LocaleDialog` class.

```mermaid
sequenceDiagram
    participant User
    participant LocaleDialog as "LocaleDialog"
    participant TranslationSystem as "Translation System"
    participant QTranslator as "QTranslator"
    participant Application

    User->>LocaleDialog: Open language settings
    LocaleDialog->>TranslationSystem: Request available translations
    TranslationSystem-->>LocaleDialog: Return list of languages
    LocaleDialog-->>User: Display language options
    User->>LocaleDialog: Select language
    LocaleDialog->>QTranslator: Load selected translation
    
    alt Translation loads successfully
        QTranslator-->>LocaleDialog: Success
        LocaleDialog->>User: "Please restart the application for changes to take effect"
        LocaleDialog->>Application: Save language preference
    else Translation fails to load
        QTranslator-->>LocaleDialog: Failure
        LocaleDialog->>User: "Could not load translation"
    end
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

### LocaleDialog Implementation

The LocaleDialog class provides the interface for language selection. From the translation strings, we can infer the following functionality:

1. It displays a list of available translations
2. It allows the user to select a language
3. It handles error cases (e.g., no translations available, failed to load translation)
4. It instructs the user to restart the application for changes to take effect

Key message strings from the translations:

```
"Set Application Language"
"No translations are available!"
"Please reinstall this application for more language options."
"Could not load translation."
"Please restart the application for changes to take effect."
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Handling Plurals

Different languages have different rules for pluralization. Each translation file contains a header that defines the plural form rules for that language:

```
# Chinese (Simplified)
Plural-Forms: nplurals=1; plural=0;

# German
Plural-Forms: nplurals=2; plural=(n != 1);

# French
Plural-Forms: nplurals=2; plural=(n > 1);
```

Ghostwriter uses these rules to handle plurals correctly in each language. For example, in the string for reporting the number of replacements:

```
msgctxt "ghostwriter::FindReplace|"
msgid "%Ln replacement(s)"
msgid_plural "%Ln replacement(s)"
msgstr[0] "%Ln 个替换"
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:841-845`, `poqm/de/ghostwriter_qt.po:13`, `poqm/fr/ghostwriter_qt.po:13`

## Runtime Translation Loading

When Ghostwriter starts, it checks the user's language preference and attempts to load the corresponding translation file. The general process is:

1. Determine the user's preferred language (from settings or system locale)
2. Attempt to load the translation file for that language
3. If successful, apply the translations to the UI
4. If loading fails, fall back to the default language (usually English)

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Translation Workflow for Contributors

For translators who want to contribute to Ghostwriter:

1. Start with the template file (.pot) containing all original strings
2. Create or update translations in the language-specific .po file
3. Ensure all strings are translated and properly formatted
4. Submit the translation for inclusion in Ghostwriter

The translation process typically involves using tools like Qt Linguist, Lokalize, or other PO file editors.

## Limitations and Error Handling

The translation system includes error handling for various scenarios:

1. **Missing Translations**: If no translations are available, a message informs the user
2. **Failed Loading**: If a translation cannot be loaded, an error is displayed
3. **Application Restart**: Changes to language require an application restart, and users are notified of this

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Relationship with Other Systems

The internationalization system interacts with several other components of Ghostwriter:

```mermaid
graph TD
    subgraph "Core Application"
        MainWindow[MainWindow]
        DocumentManager[DocumentManager]
        MarkdownEditor[MarkdownEditor]
        Settings[Settings System]
    end
    
    subgraph "Internationalization"
        TranslationSystem["Translation System"]
        LocaleDialog["LocaleDialog"]
        POFiles["Translation (.po) Files"]
        QMFiles["Compiled (.qm) Files"]
    end
    
    MainWindow --> TranslationSystem
    Settings --> LocaleDialog
    LocaleDialog --> TranslationSystem
    TranslationSystem --> POFiles
    POFiles --> QMFiles
    QMFiles --> TranslationSystem
    TranslationSystem --> MainWindow
    TranslationSystem --> DocumentManager
    TranslationSystem --> MarkdownEditor
```

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`

## Conclusion

Ghostwriter's internationalization system provides robust support for multiple languages through Qt's translation framework. The system is designed to be maintainable and extensible, allowing for easy addition of new languages and updates to existing translations. By separating the UI strings from the source code and providing a clear workflow for translation, Ghostwriter ensures that the application can reach users worldwide in their preferred languages.

---

# Page: Translation Files Structure

# Translation Files Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- poqm/cs/ghostwriter_qt.po
- poqm/de/ghostwriter_qt.po
- poqm/en_GB/ghostwriter_qt.po
- poqm/eo/ghostwriter_qt.po
- poqm/fi/ghostwriter_qt.po
- poqm/fr/ghostwriter_qt.po
- poqm/gl/ghostwriter_qt.po
- poqm/hi/ghostwriter_qt.po
- poqm/ja/ghostwriter_qt.po
- poqm/ka/ghostwriter_qt.po
- poqm/ko/ghostwriter_qt.po
- poqm/pt_BR/ghostwriter_qt.po
- poqm/sa/ghostwriter_qt.po
- poqm/sk/ghostwriter_qt.po
- poqm/sv/ghostwriter_qt.po
- poqm/zh_CN/ghostwriter_qt.po

</details>



This document details the structure and organization of translation files in the Ghostwriter application. It explains how the PO (Portable Object) translation files are formatted, organized, and their relationship to the application's internationalization system. 

For information about the complete translation process from source code to user interface, see [Translation Workflow](#3.2).

## Overview of Translation File Organization

Ghostwriter uses the standard Qt internationalization system where translatable strings in the source code are extracted into translation files that are organized by language. These translation files follow a hierarchical structure to maintain clarity and organization.

```mermaid
graph TD
    subgraph "Translation File Structure"
        A["poqm/ directory"] --> B["zh_CN/"]
        A --> C["de/"]
        A --> D["fr/"]
        A --> E["pt_BR/"]
        A --> F["Other language directories"]
        
        B --> G["ghostwriter_qt.po"]
        C --> H["ghostwriter_qt.po"]
        D --> I["ghostwriter_qt.po"]
        E --> J["ghostwriter_qt.po"]
        F --> K["ghostwriter_qt.po"]
    end
```

Sources: [poqm/zh_CN/ghostwriter_qt.po:1-5](), [poqm/de/ghostwriter_qt.po:1-5](), [poqm/fr/ghostwriter_qt.po:1-5](), [poqm/pt_BR/ghostwriter_qt.po:1-5]()

## PO File Format and Components

Each `.po` file follows a standardized format consisting of a header section followed by multiple message entries. This format is designed to be both machine-readable and human-editable.

```mermaid
graph TD
    subgraph "PO File Structure"
        A["PO File"] --> B["Header Section"]
        A --> C["Message Entries"]
        
        B --> D["Project Information"]
        B --> E["Language Information"]
        B --> F["Character Encoding"]
        B --> G["Plural Forms Definition"]
        B --> H["Meta Information (X-* fields)"]
        
        C --> I["Message Entry 1"]
        C --> J["Message Entry 2"]
        C --> K["..."]
        
        I --> L["Source Reference (#: file:line)"]
        I --> M["Context (msgctxt)"]
        I --> N["Original String (msgid)"]
        I --> O["Translated String (msgstr)"]
    end
```

Sources: [poqm/zh_CN/ghostwriter_qt.po:1-16](), [poqm/de/ghostwriter_qt.po:1-16](), [poqm/fr/ghostwriter_qt.po:1-15]()

### Header Section

The header section of a PO file contains metadata about the translation, including:

```
msgid ""
msgstr ""
"Project-Id-Version: kdeorg\n"
"PO-Revision-Date: 2024-04-21 04:52\n"
"Language-Team: Chinese Simplified\n"
"Language: zh_CN\n"
"MIME-Version: 1.0\n"
"Content-Type: text/plain; charset=UTF-8\n"
"Content-Transfer-Encoding: 8bit\n"
"X-Qt-Contexts: true\n"
"Plural-Forms: nplurals=1; plural=0;\n"
"X-Crowdin-Project: kdeorg\n"
"X-Crowdin-Project-ID: 269464\n"
"X-Crowdin-Language: zh-CN\n"
"X-Crowdin-File: /kf6-trunk/messages/ghostwriter/ghostwriter_qt.pot\n"
"X-Crowdin-File-ID: 54424\n"
```

Key header fields include:
- **Project-Id-Version**: Identifies the project and version
- **PO-Revision-Date**: Last modification date of the translation
- **Language**: ISO language code (and optional region)
- **Plural-Forms**: Defines how plurals are handled in this language
- **X-Qt-Contexts**: Indicates that Qt context information is included

Sources: [poqm/zh_CN/ghostwriter_qt.po:1-16](), [poqm/de/ghostwriter_qt.po:1-16](), [poqm/fr/ghostwriter_qt.po:1-15]()

### Message Entries

Each translatable string is represented by a message entry with this structure:

```
#: src/appactions.cpp:74
msgctxt "ghostwriter::AppActions|"
msgid "Reopen Last Closed File"
msgstr "最近关闭的文件重新打开"
```

The components are:
- **Source reference** (`#: src/appactions.cpp:74`): File and line where the string appears
- **Context** (`msgctxt "ghostwriter::AppActions|"`): Usually the C++ class and namespace
- **Original message** (`msgid "Reopen Last Closed File"`): The source string in English
- **Translated message** (`msgstr "最近关闭的文件重新打开"`): The translated string

Sources: [poqm/zh_CN/ghostwriter_qt.po:18-21](), [poqm/de/ghostwriter_qt.po:17-21](), [poqm/fr/ghostwriter_qt.po:17-21]()

## Language-Specific Considerations

### Plural Forms

Different languages handle plurals differently. The `Plural-Forms` header field defines the plural rule for a language:

| Language | Plural Forms Header | Description |
|----------|---------------------|-------------|
| Chinese | `Plural-Forms: nplurals=1; plural=0;` | No distinction between singular and plural |
| German | `Plural-Forms: nplurals=2; plural=(n != 1);` | Two forms: singular (n=1) and plural (n≠1) |
| French | `Plural-Forms: nplurals=2; plural=(n > 1);` | Two forms: singular (n≤1) and plural (n>1) |

When a string has plural forms, the message entry includes an additional `msgid_plural` and numbered `msgstr` variants:

```
#: src/findreplace.cpp:439
msgctxt "ghostwriter::FindReplace|"
msgid "%Ln replacement(s)"
msgid_plural "%Ln replacement(s)"
msgstr[0] "%Ln 个替换"
```

Sources: [poqm/zh_CN/ghostwriter_qt.po:10-11](), [poqm/de/ghostwriter_qt.po:13-14](), [poqm/fr/ghostwriter_qt.po:13-14](), [poqm/zh_CN/ghostwriter_qt.po:841-845]()

### Translation Completeness

Not all strings are translated in all languages. Untranslated strings appear with empty `msgstr` values:

```
#: src/appactions.cpp:123
msgctxt "ghostwriter::AppActions|"
msgid "Formats the current line or selected lines as a block quote."
msgstr ""
```

When a string is not translated, the application will show the original message (typically in English) as a fallback.

Sources: [poqm/de/ghostwriter_qt.po:134-136](), [poqm/ja/ghostwriter_qt.po:132-135]()

## Integration with Qt's Translation System

The translation files in Ghostwriter are designed to work with Qt's translation system. Some important aspects of this integration include:

### Qt Contexts

The `X-Qt-Contexts: true` header indicates that the file uses Qt-style contexts. These contexts (the `msgctxt` fields) typically include the C++ namespace and class name followed by a pipe character (|).

```
msgctxt "ghostwriter::AppActions|"
```

This context information helps disambiguate identical strings that appear in different parts of the application.

### Qt Translation Markers

In the source code, strings are marked for translation using Qt's `tr()` function:

```mermaid
graph LR
    A["Source Code\nwith tr() calls"] --> B["POT Template"]
    B --> C["Language PO Files"]
    C --> D["QM Binary Files"]
    D --> E["Application UI"]
```

The `tr()` function is part of Qt's internationalization system and allows for context-aware translation.

## Cross-Platform Considerations

Ghostwriter's translation files are designed to work across different platforms. Key considerations include:

- **Character Encoding**: Files use UTF-8 encoding to support characters from any language
- **Path Separators**: File paths in comments use forward slashes for cross-platform compatibility
- **Line Endings**: Text files adhere to Unix-style line endings (LF)

These decisions ensure that translation files can be used consistently across Windows, macOS, and Linux.

Sources: [poqm/zh_CN/ghostwriter_qt.po:8](), [poqm/de/ghostwriter_qt.po:12](), [poqm/fr/ghostwriter_qt.po:12]()

## Relationship between File Types

The translation system involves several file types with specific relationships:

```mermaid
graph LR
    A["Source Code\n(C++ with tr() calls)"] --> B["POT Template\n(.pot file)"]
    B --> C["PO Translation Files\n(.po files)"]
    C --> D["Compiled QM Files\n(.qm binary files)"]
    D --> E["Runtime Translation Loading"]
    
    subgraph "Development Phase"
        A
        B
        C
    end
    
    subgraph "Build Phase"
        D
    end
    
    subgraph "Runtime Phase"
        E
    end
```

- **POT file**: A template containing all translatable strings extracted from source code
- **PO files**: Human-readable translation files containing both source and translated strings
- **QM files**: Binary compiled versions of PO files used at runtime for efficiency

The POT template serves as the master reference for creating all language-specific PO files.

Sources: [poqm/zh_CN/ghostwriter_qt.po:15]()

## Conclusion

Ghostwriter's translation file structure follows industry standards for Qt applications, with PO files organized by language in the `poqm` directory. This structure allows for efficient management of translations across multiple languages while maintaining compatibility with Qt's internationalization system.

For information about the translation workflow, including the process of creating, updating, and managing translations, see [Translation Workflow](#3.2).

---

# Page: Translation Workflow

# Translation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- poqm/ca/ghostwriter_qt.po
- poqm/ca@valencia/ghostwriter_qt.po
- poqm/de/ghostwriter_qt.po
- poqm/es/ghostwriter_qt.po
- poqm/fr/ghostwriter_qt.po
- poqm/ja/ghostwriter_qt.po
- poqm/ka/ghostwriter_qt.po
- poqm/nl/ghostwriter_qt.po
- poqm/pt/ghostwriter_qt.po
- poqm/sk/ghostwriter_qt.po
- poqm/sl/ghostwriter_qt.po
- poqm/tr/ghostwriter_qt.po
- poqm/uk/ghostwriter_qt.po
- poqm/zh_CN/ghostwriter_qt.po
- poqm/zh_TW/ghostwriter_qt.po
- resources/widgets.qss
- src/appmain.cpp

</details>



This document describes the complete translation workflow for ghostwriter, from how translation strings are marked in the source code through to how they are presented to the user in the application. It covers the process for developers marking text for translation, how translators add new language support, and how the application integrates and loads the translations at runtime.

For details about the file organization of translation files, see [Translation Files Structure](#3.1).

## Overview of the Translation System

The ghostwriter application uses the Qt translation framework, which is extended with KDE's localization tools and workflow. This enables ghostwriter to be available in multiple languages with a consistent translation process.

The translation workflow follows these basic stages:

1. Developers mark strings for translation in the source code
2. Translation template files (.pot) are generated
3. Translators create or update language-specific files (.po) 
4. Translation files are compiled into binary format (.qm)
5. The application loads the appropriate translations at runtime
6. Users can select their preferred language through a settings dialog

### Translation System Architecture

```mermaid
flowchart TD
    subgraph "Development"
        SourceCode["Source Code with tr() calls"] --> POTExtract["Extract Strings (.pot file)"]
    end

    subgraph "Translation"
        POTExtract --> POFiles["Language .po Files"]
        POFiles --> CompileQM["Compile to .qm Files"]
    end

    subgraph "Runtime"
        CompileQM --> LoadTranslations["QTranslator Loads .qm Files"]
        LoadTranslations --> UIDisplay["Translated User Interface"]
        LocaleDialog["LocaleDialog"] --> LanguageSelection["Language Selection"]
        LanguageSelection --> LoadTranslations
    end

    style Development fill:#f9f9f9,stroke:#666
    style Translation fill:#f9f9f9,stroke:#666
    style Runtime fill:#f9f9f9,stroke:#666
```

Sources: 
- `poqm/zh_CN/ghostwriter_qt.po` 
- `poqm/de/ghostwriter_qt.po`
- `src/appmain.cpp`

## Source Code Translation Markings

Ghostwriter uses Qt's translation mechanism, where strings that need translation are marked with the `tr()` function. This function is available in all QObject-derived classes.

Example of marked strings in the source code:

```
// From a class derived from QObject
tr("Save File")

// With context
tr("Export failed: ")

// With plural forms
tr("%Ln replacement(s)", "", replacementCount)
```

Each marked string is automatically extracted during the build process to create translation template files. The context (typically the class name) is preserved to help translators understand the usage of each string.

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`

## Translation File Processing

```mermaid
graph LR
    code["Source Code\ntr() calls"] --extract--> pot["Template File\n(.pot)"]
    pot --translate--> po["Translation Files\n(.po)"]
    po --compile--> qm["Binary Files\n(.qm)"]
    qm --runtime load--> app["Application UI"]
    
    classDef code fill:#f9f9f9,stroke:#333
    classDef files fill:#f9f9f9,stroke:#333
    classDef app fill:#f9f9f9,stroke:#333
    
    class code,app code
    class pot,po,qm files
```

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`

### Template Files (.pot)

Template files contain all translatable strings extracted from the source code. They serve as the foundation for creating new translations. For each string, the .pot file includes:

- The context (usually the class name)
- The original message in English
- A reference to the source file and line number

Example of a .pot entry from the ghostwriter_qt.pot file:

```
#: src/documentmanager.cpp:430
msgctxt "ghostwriter::DocumentManager|"
msgid "The document has been modified."
msgstr ""
```

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`

### Translation Files (.po)

Translation files are created for each supported language. They are based on the .pot template and contain the translated strings for a specific language.

Each .po file includes:

- Header information with metadata (language, charset, plurals)
- The original message with context
- The translated message

Example of a translation entry in Chinese (zh_CN) .po file:

```
#: src/documentmanager.cpp:430
msgctxt "ghostwriter::DocumentManager|"
msgid "The document has been modified."
msgstr "该文档已被修改。"
```

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`
- `poqm/fr/ghostwriter_qt.po`
- `poqm/ca@valencia/ghostwriter_qt.po`

### Binary Translation Files (.qm)

The .po files are compiled into binary .qm files for efficient loading at runtime. These binary files are what the application actually uses to display translated strings to users. They are loaded by the `QTranslator` class at application startup.

Sources:
- `src/appmain.cpp`

## Runtime Translation Loading

At application startup, ghostwriter determines the user's locale and loads the appropriate translation files. This process involves:

1. Creating instances of `QTranslator` for Qt translations and application-specific translations
2. Loading the appropriate .qm files based on the user's locale or preference
3. Installing the translators into the application

```mermaid
sequenceDiagram
    participant App as Application
    participant Settings as AppSettings
    participant Translator as QTranslator
    participant UI as User Interface
    
    App->>Settings: Get user locale preference
    Settings-->>App: Return locale (or system default)
    App->>Translator: Create Qt translator
    App->>Translator: Create application translator
    App->>Translator: Load Qt translations for locale
    App->>Translator: Load app translations for locale
    App->>App: Install translators
    App->>UI: Initialize UI with translations
    
    Note over App,UI: When locale changes, restart needed
```

Sources:
- `src/appmain.cpp`
- `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Language Selection with LocaleDialog

The application provides a dialog for users to change the display language. This is implemented in the `LocaleDialog` class, which:

1. Displays available translations
2. Allows selecting a different language
3. Warns if a selected translation can't be loaded
4. Informs users that a restart is required for changes to take effect

When a language is selected:
1. The preference is saved in the application settings
2. The user is prompted to restart the application

```mermaid
classDiagram
    class LocaleDialog {
        -QListWidget* languageListWidget
        -QStringList availableTranslations
        +LocaleDialog(QWidget* parent)
        +findTranslations()
        +selectLocale(const QString& locale)
        +getSelectedLocale() QString
    }
    
    LocaleDialog --> AppSettings : Saves locale preference
    LocaleDialog --> QListWidget : Displays available languages
    
    note for LocaleDialog "Shows language selection UI\nand handles locale changes"
```

Sources:
- `poqm/zh_CN/ghostwriter_qt.po:1018-1046`
- `poqm/de/ghostwriter_qt.po:1024-1054`

## Translation Markup and Context

Ghostwriter uses context information to help translators understand how and where strings are used. This is particularly important for short strings that might have different translations depending on their usage.

### Context Mechanism

In the translation files, each string has a context typically in the format `namespace::Class|` which helps translators understand where and how the string is used.

For example:

```
msgctxt "ghostwriter::DocumentManager|"
msgid "Open File"
msgstr "打开文件"  // Chinese translation
```

Here, the context `ghostwriter::DocumentManager|` indicates this string is used in the `DocumentManager` class in the `ghostwriter` namespace.

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`

### Plurals Handling

The translation system supports plural forms, which vary across languages. Plural rules are defined in the .po file headers:

```
"Plural-Forms: nplurals=1; plural=0;\n"  // Chinese has a single plural form
"Plural-Forms: nplurals=2; plural=(n != 1);\n"  // German has two plural forms
```

When using plural forms in the code:

```cpp
tr("%Ln replacement(s)", "", replacementCount)
```

This allows proper translation of phrases that change based on quantities.

Sources:
- `poqm/zh_CN/ghostwriter_qt.po:3-16`
- `poqm/de/ghostwriter_qt.po:3-15`
- `poqm/fr/ghostwriter_qt.po:3-15`

## Developer Guidelines

When adding new strings to the application, developers should follow these guidelines:

1. **Use `tr()` for all user-visible strings**:
   ```cpp
   QString message = tr("File has been modified.");
   ```

2. **Add context when needed with comments**:
   ```cpp
   // Shown in the file dialog when saving
   tr("Save File");
   ```

3. **Use placeholders for dynamic content**:
   ```cpp
   tr("Error saving %1").arg(filename);
   ```

4. **Handle plurals properly**:
   ```cpp
   tr("%Ln match(es)", "", matchCount);
   ```

5. **Avoid concatenating translated strings**:
   Instead of:
   ```cpp
   tr("File") + " " + tr("saved");
   ```
   Use:
   ```cpp
   tr("File saved");
   ```

6. **Restart the application to see translation changes**:
   When testing translations, a full application restart is required after changing languages.

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/zh_CN/ghostwriter_qt.po:1046`

## Translation Collaboration

The ghostwriter project uses KDE's translation infrastructure, which allows translators to contribute through:

1. The KDE translation system (Crowdin platform)
2. Direct contributions to the .po files

The project files contain metadata about the translation system:

```
"X-Crowdin-Project: kdeorg"
"X-Crowdin-Project-ID: 269464"
"X-Crowdin-Language: zh-CN"
"X-Crowdin-File: /kf6-trunk/messages/ghostwriter/ghostwriter_qt.pot"
"X-Crowdin-File-ID: 54424"
```

This information helps manage translations across the KDE ecosystem.

Sources:
- `poqm/zh_CN/ghostwriter_qt.po:12-16`

## Translation Testing

When developing translations:

1. After adding new translations, compile the .po files to .qm format
2. Place the .qm files in the appropriate location
3. Change the application language in the settings dialog
4. Restart the application to apply the new translations
5. Verify that all UI elements display correctly in the new language

Sources:
- `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Common Translation Issues

Some common issues to watch for when working with translations:

1. **Length differences**: Some languages require more space than English
2. **Right-to-left languages**: Ensure the UI adapts properly
3. **Pluralization rules**: Different languages have different plural forms
4. **Context-dependent translations**: The same English word might translate differently depending on context
5. **Missing translations**: Untranslated strings fall back to English

Sources:
- `poqm/zh_CN/ghostwriter_qt.po`
- `poqm/de/ghostwriter_qt.po`
- `poqm/fr/ghostwriter_qt.po`

---

# Page: UI Components and Styling

# UI Components and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- resources/banner.png
- resources/widgets.qss
- src/appmain.cpp
- src/mainwindow.h

</details>



This document provides a technical overview of ghostwriter's user interface components and styling system. It explains the core UI elements, their organization, and how theming is applied across the application. For information about the Markdown editor implementation specifically, see [Markdown Editor and Highlighting](#2.2).

## UI Architecture

Ghostwriter follows a modular UI architecture where components are organized hierarchically with the `MainWindow` as the container for all other UI elements. The UI is designed to be clean, distraction-free, and highly customizable through themes.

```mermaid
graph TD
    subgraph "MainWindow"
        MW["MainWindow"] --> ED["MarkdownEditor"]
        MW --> HP["HtmlPreview"]
        MW --> SB["Sidebar"]
        MW --> STB["StatusBar"]
        
        SB --> OW["OutlineWidget"]
        SB --> DSW["DocumentStatisticsWidget"]
        SB --> SSW["SessionStatisticsWidget"]
        SB --> CSW["CheatSheetWidget"]
        
        STB --> SI["StatisticsIndicator"]
        STB --> TI["TimeIndicator"]
        STB --> STAI["StatusIndicator"]
        
        HP --> PP["PreviewProxy"]
        
        ED --> FR["FindReplace"]
        ED --> SC["SpellCheckDecorator"]
    end
    
    subgraph "Theming"
        TR["ThemeRepository"] --> TH["Theme"]
        TH --> CSS["QSS Stylesheets"]
    end
    
    TR --> MW
```

Sources: [src/mainwindow.h:46-100]()

## Main UI Components

The ghostwriter interface consists of several key components that work together to provide a distraction-free editing experience.

### MainWindow

The `MainWindow` class serves as the primary container for all UI components. It manages the layout and coordinates interactions between different parts of the application.

Key responsibilities of `MainWindow`:
- Creating and initializing all UI components
- Setting up actions and menus
- Managing the theme application
- Coordinating document handling
- Toggling UI modes (focus mode, full screen, etc.)

```mermaid
classDiagram
    class MainWindow {
        -MarkdownEditor* editor
        -SpellCheckDecorator* spelling
        -FindReplace* findReplace
        -QSplitter* previewSplitter
        -QSplitter* splitter
        -DocumentManager* documentManager
        -ThemeRepository* themeRepo
        -Theme theme
        -Sidebar* sidebar
        -HtmlPreview* htmlPreview
        -SvgIconTheme* primaryIconTheme
        -SvgIconTheme* secondaryIconTheme
        +setupGui()
        +setupMenuBar()
        +setupStatusBar()
        +setupSidebar()
        +toggleHtmlPreview(bool)
        +toggleFocusMode(bool)
        +toggleFullScreen(bool)
        +applyTheme()
    }
```

Sources: [src/mainwindow.h:98-149]()

### Editing Area

The editing area consists of the `MarkdownEditor` and optional `HtmlPreview`, arranged in a splitter for flexible sizing:

- **MarkdownEditor**: The primary text editing component with Markdown syntax highlighting
- **HtmlPreview**: A live preview of the rendered Markdown content
- **FindReplace**: A pane for search and replace functionality
- **SpellCheckDecorator**: Provides spell checking functionality for the editor

The main editor is styled to provide a clean, distraction-free writing environment with customizable font, colors, and spacing.

Sources: [src/mainwindow.h:98-100](), [resources/widgets.qss:226-254]()

### Sidebar

The `Sidebar` provides additional functionality through several specialized widgets:

| Widget | Purpose |
|--------|---------|
| OutlineWidget | Displays document headings and structure |
| DocumentStatisticsWidget | Shows document statistics (word count, etc.) |
| SessionStatisticsWidget | Displays writing session statistics |
| CheatSheetWidget | Provides Markdown syntax reference |

The sidebar can be toggled to be visible or hidden, allowing users to focus on writing when needed.

```mermaid
graph LR
    SB["Sidebar"] --> AB["ActivityBar"]
    SB --> SW["StackedWidget"]
    
    AB --> OB["OutlineButton"]
    AB --> DSB["DocStatsButton"]
    AB --> SSB["SessionStatsButton"]
    AB --> CSB["CheatSheetButton"]
    
    SW --> OW["OutlineWidget"]
    SW --> DSW["DocumentStatisticsWidget"]
    SW --> SSW["SessionStatisticsWidget"]
    SW --> CSW["CheatSheetWidget"]
    
    OB --> OW
    DSB --> DSW
    SSB --> SSW
    CSB --> CSW
```

Sources: [src/mainwindow.h:111-117](), [resources/widgets.qss:257-370]()

### Status Bar

The status bar provides information and quick access to common functions:

- **StatisticsIndicator**: Displays current writing statistics
- **StatusIndicator**: Shows application status messages
- **TimeIndicator**: Displays the current time (optional)

The status bar is styled to be minimal and non-intrusive, with subtle separator lines and appropriate spacing.

Sources: [src/mainwindow.h:107-109](), [resources/widgets.qss:371-483]()

## Theming System

Ghostwriter implements a flexible theming system that allows customization of the application's appearance.

### Theme Repository

The `ThemeRepository` class manages a collection of available themes. It's responsible for:
- Loading built-in and user-created themes
- Providing a list of available themes
- Retrieving theme details

The main window interacts with the theme repository to apply selected themes to the UI.

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant TR as "ThemeRepository"
    participant TH as "Theme"
    participant UI as "UI Components"
    
    MW->>TR: Request theme by name
    TR->>TH: Load theme
    TR-->>MW: Return theme
    MW->>MW: applyTheme()
    MW->>UI: Apply CSS styling
```

Sources: [src/mainwindow.h:104](), [src/mainwindow.h:144]()

### Theme Application

The theme application process involves:

1. Loading the theme from the repository
2. Applying CSS variables to the stylesheet
3. Updating icon themes based on the selected theme
4. Refreshing all UI components with the new styling

Sources: [src/mainwindow.h:144]()

## CSS Styling System

The ghostwriter UI is styled using Qt Style Sheets (QSS), which is similar to CSS but adapted for Qt widgets.

### Stylesheet Structure

The stylesheet is organized by component sections:

1. Scrollbars
2. Menu Bar
3. Popup Menus
4. Editor
5. Sidebar and Activity Bar
6. Status Bar
7. Find and Replace Pane

Each section contains specific styling for its respective components, including colors, spacing, borders, and interaction states (hover, pressed, etc.).

```mermaid
graph TD
    QSS["widgets.qss"] --> SC["Scrollbars Styling"]
    QSS --> MB["Menu Bar Styling"]
    QSS --> PM["Popup Menus Styling"]
    QSS --> ED["Editor Styling"]
    QSS --> SB["Sidebar Styling"]
    QSS --> STB["Status Bar Styling"]
    QSS --> FR["Find/Replace Styling"]
    
    SB --> ACT["Activity Bar Tabs"]
    SB --> BTN["Activity Bar Buttons"]
    SB --> SW["Stacked Widgets"]
```

Sources: [resources/widgets.qss:7-605]()

### Theme Variables

The stylesheet uses variables (prefixed with `$`) that are replaced with theme-specific values when a theme is applied:

| Variable | Purpose |
|----------|---------|
| $background-color | Main application background |
| $text-color | Main text color |
| $label-color | Color for labels and headings |
| $secondary-label-color | Color for secondary text |
| $selected-text-bg-color | Background for selected text |
| $selected-text-fg-color | Foreground for selected text |
| $fill-color, $fill-color-hover | Background for interactive elements |
| $accent-color | Highlight color for emphasis |
| $editor-font-family | Font family for the editor |
| $editor-font-size | Font size for the editor |

These variables allow consistent styling across the application while enabling easy theme switching.

Sources: [resources/widgets.qss:233-238](), [resources/widgets.qss:143-152]()

## Widget-Specific Styling

### Editor Styling

The Markdown editor is styled for optimal readability with customizable font family and size. It uses the theme's text and background colors, with specific selection colors for highlighting.

```
QMainWindow QPlainTextEdit {
    border: 0;
    margin: 0;
    padding: 5px;
    background-color: $background-color;
    color: $text-color;
    selection-color: $selected-text-fg-color;
    selection-background-color: $selected-text-bg-color;
    font-family: $editor-font-family;
    font-size: $editor-font-size;
}
```

Sources: [resources/widgets.qss:229-239]()

### Sidebar Styling

The sidebar is styled with a clean, minimal design that includes:
- Activity bar tabs with icon-based navigation
- Distinct styling for selected and hover states
- List widgets for content display
- Custom scrollbars that match the theme

The sidebar uses consistent spacing and subtle visual cues to indicate active elements without distracting from the content.

Sources: [resources/widgets.qss:261-370]()

### Find and Replace Styling

The Find and Replace panel has custom styling for its buttons and text inputs:
- Text inputs with themed background and border
- Buttons with appropriate hover and pressed states
- Clear visual distinction between regular and toggle buttons

```
ghostwriter--FindReplace QLineEdit {
    color: $text-color;
    background-color: $tertiary-fill-color;
    border: 0px;
    border-radius: 3px;
    selection-color: $selected-text-fg-color;
    selection-background-color: $selected-text-bg-color;
}
```

Sources: [resources/widgets.qss:487-604]()

## Application Initialization

During application initialization, the UI components are created and styled based on the selected theme:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "QApplication"
    participant MW as "MainWindow"
    participant AS as "AppSettings"
    participant TR as "ThemeRepository"
    
    Main->>App: Create QApplication
    Main->>AS: Initialize AppSettings
    Main->>MW: Create MainWindow
    MW->>TR: Initialize ThemeRepository
    MW->>MW: setupGui()
    MW->>MW: setupMenuBar()
    MW->>MW: setupStatusBar()
    MW->>MW: setupSidebar()
    MW->>TR: Get theme
    MW->>MW: applyTheme()
    Main->>MW: show()
    Main->>App: exec()
```

Sources: [src/appmain.cpp:179-182]()

## Key UI Customization Options

Ghostwriter provides several UI customization options via the `AppSettings`:

- Editor width (narrow, medium, wide, full)
- Interface style (light, dark, system)
- Focus mode (sentence, paragraph, none)
- Full screen mode
- Menu bar visibility in full screen
- HTML preview visibility

These settings influence how the UI components are displayed and how the theme is applied.

Sources: [src/mainwindow.h:65-94]()

---

# Page: Theme System

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- resources/widgets.qss
- src/appmain.cpp
- src/findreplace.cpp
- src/timelabel.cpp

</details>



## Purpose and Scope

The Theme System in ghostwriter provides a flexible way to customize the application's appearance through theming. This page documents how themes are structured, loaded, and applied to the application's user interface. The system manages color schemes, spacings, and icon styles to create a consistent visual experience throughout the application.

The theme system operates by dynamically generating stylesheets from theme definitions and applying them to the various UI components in the application.

## Theme Architecture

The theme system in ghostwriter is built around a central theme repository that manages theme definitions and a stylesheet builder that applies these definitions to UI components.

### Theme Repository and Structure

```mermaid
flowchart TD
    subgraph "Theme System"
        ThemeRepo["ThemeRepository"] --> ThemeDefinitions["Theme Definitions"]
        ThemeDefinitions --> LightTheme["Light Theme"]
        ThemeDefinitions --> DarkTheme["Dark Theme"]
        ThemeDefinitions --> CustomThemes["Custom Themes"]
        
        ThemeRepo --> StylesheetBuilder["StylesheetBuilder"]
        StylesheetBuilder --> QSSTemplate["QSS Template\nwidgets.qss"]
        
        StylesheetBuilder --> VariableSubstitution["Variable Substitution"]
        VariableSubstitution --> FinalStylesheet["Final Stylesheet"]
        
        ThemeRepo --> ActiveTheme["Current Active Theme"]
    end
    
    subgraph "UI Components"
        FinalStylesheet --> MainWindow["MainWindow"]
        FinalStylesheet --> Editor["MarkdownEditor"]
        FinalStylesheet --> Preview["HtmlPreview"]
        FinalStylesheet --> Sidebar["Sidebar"]
        FinalStylesheet --> FindReplace["FindReplace"]
    end
```

The Theme System centers around the `ThemeRepository` class which manages both built-in and custom themes. Each theme defines a set of variables like colors, font sizes, and border radii that are substituted into QSS templates to create the final stylesheets applied to the UI.

Sources: [resources/widgets.qss:1-605]()

### Theme Variables and Substitution

The theme system uses variable substitution to apply themes. The QSS template uses placeholder variables (prefixed with `$`) that get replaced with actual values from the theme definition:

```mermaid
flowchart LR
    subgraph "Theme Definition"
        ThemeVariables["Theme Variables"]
        BackgroundColor["$background-color: #FFFFFF"]
        TextColor["$text-color: #333333"]
        AccentColor["$accent-color: #0078D7"]
        FontFamily["$editor-font-family: 'Source Code Pro'"]
        FontSize["$editor-font-size: 12pt"]
    end
    
    subgraph "QSS Template"
        QSSWithVars["QSS with Variables
        background-color: $background-color;
        color: $text-color;"]
    end
    
    subgraph "Final CSS"
        ProcessedCSS["Processed CSS
        background-color: #FFFFFF;
        color: #333333;"]
    end
    
    ThemeVariables --> BackgroundColor & TextColor & AccentColor & FontFamily & FontSize
    BackgroundColor & TextColor & AccentColor & FontFamily & FontSize --> Substitution["Variable Substitution Process"]
    QSSWithVars --> Substitution
    Substitution --> ProcessedCSS
```

The `widgets.qss` file contains CSS-like styling with variables that get substituted with theme-specific values when the theme is applied.

Sources: [resources/widgets.qss:7-123](), [resources/widgets.qss:226-239]()

## Core Theme Variables

The theme system uses a set of core variables that define the visual language of the application. These variables are referenced throughout the QSS stylesheets:

| Variable | Purpose |
|----------|---------|
| `$background-color` | Main application background |
| `$secondary-background-color` | Used for popup menus and dialogs |
| `$text-color` | Primary text color for content |
| `$label-color` | Text color for UI labels |
| `$secondary-label-color` | Used for less important text |
| `$accent-color` | Highlighting and emphasis color |
| `$selected-text-bg-color` | Background for selected text |
| `$selected-text-fg-color` | Foreground for selected text |
| `$fill-color` | Background for UI controls |
| `$fill-color-hover` | Control background on hover |
| `$fill-color-pressed` | Control background when pressed |
| `$secondary-separator-color` | Color for UI dividers |
| `$editor-font-family` | Font used in the editor |
| `$editor-font-size` | Font size for the editor |
| `$scrollbar-border-radius` | Border radius for scrollbars |
| `$default-border-radius` | Default border radius for UI elements |

These variables are substituted in the stylesheet to maintain a consistent look across all UI components.

Sources: [resources/widgets.qss:43-55](), [resources/widgets.qss:123-149](), [resources/widgets.qss:237-240]()

## Component Styling

The theme system applies styling to several key components of the application:

```mermaid
flowchart TB
    subgraph "Theme System Components"
        ThemeSystem["Theme System"] --> Scrollbars["Scrollbars"]
        ThemeSystem --> MenuBar["Menu Bar"]
        ThemeSystem --> PopupMenus["Popup Menus"]
        ThemeSystem --> Editor["Text Editor"]
        ThemeSystem --> Sidebar["Sidebar"]
        ThemeSystem --> StatusBar["Status Bar"]
        ThemeSystem --> FindReplace["Find and Replace"]
    end
    
    subgraph "Component Style Properties"
        Scrollbars --> ScrollbarProps["Border radius\nColors\nDimensions"]
        MenuBar --> MenuBarProps["Colors\nBorders\nSpacing"]
        PopupMenus --> PopupProps["Background\nItem selection\nIndicators"]
        Editor --> EditorProps["Colors\nFont\nSelection\nMargins"]
        Sidebar --> SidebarProps["Buttons\nLists\nBorders"]
        StatusBar --> StatusBarProps["Separators\nLabels\nButtons"]
        FindReplace --> FindReplaceProps["Buttons\nFields\nLayout"]
    end
```

Each component has specific styling applied through the QSS system, with properties that determine their appearance across different themes.

Sources: [resources/widgets.qss:7-117](), [resources/widgets.qss:119-224](), [resources/widgets.qss:226-247](), [resources/widgets.qss:259-453](), [resources/widgets.qss:489-604]()

## Icon Theming

The theme system also manages icons to ensure they match the selected theme. This is handled programmatically through setter methods in UI classes:

```mermaid
flowchart LR
    subgraph "Icon Theming"
        ThemeIcons["Theme Icons"] --> IconSets["Icon Sets"]
        IconSets --> LightIcons["Light Theme Icons"]
        IconSets --> DarkIcons["Dark Theme Icons"]
        
        ThemeIcons --> IconApplier["Icon Application"]
        IconApplier --> FindReplace["FindReplace Component"]
    end
    
    subgraph "FindReplace Icon Methods"
        FindReplace --> SetRegexIcon["setRegexSearchIcon()"]
        FindReplace --> SetMatchCaseIcon["setMatchCaseIcon()"]
        FindReplace --> SetWholeWordIcon["setWholeWordIcon()"]
        FindReplace --> SetHighlightIcon["setHighlightMatchesIcon()"]
        FindReplace --> SetFindNextIcon["setFindNextIcon()"]
        FindReplace --> SetFindPrevIcon["setFindPreviousIcon()"]
        FindReplace --> SetReplaceIcon["setReplaceIcon()"]
        FindReplace --> SetReplaceAllIcon["setReplaceAllIcon()"]
        FindReplace --> SetCloseIcon["setCloseIcon()"]
    end
```

UI components like `FindReplace` provide methods to set icons, which are called when a theme is applied to update icons to match the current theme.

Sources: [src/findreplace.cpp:223-293]()

## Theme Application Process

When a theme is applied, the following process occurs:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MainWindow as "MainWindow"
    participant ThemeRepo as "ThemeRepository"
    participant StyleBuilder as "StylesheetBuilder"
    participant UIComponents as "UI Components"
    
    User->>MainWindow: Select theme
    MainWindow->>ThemeRepo: Set active theme
    ThemeRepo->>StyleBuilder: Generate stylesheet
    StyleBuilder->>StyleBuilder: Process QSS template
    StyleBuilder->>StyleBuilder: Substitute variables
    StyleBuilder->>MainWindow: Return final stylesheet
    MainWindow->>UIComponents: Apply stylesheet
    MainWindow->>UIComponents: Update component icons
```

The theme selection triggers the generation of a new stylesheet with the appropriate variable substitutions, which is then applied to all UI components.

Sources: [src/appmain.cpp:151-151]()

## Theme Customization

Ghostwriter also supports user customization of themes through settings. Theme preferences are stored in the application settings and restored when the application launches.

The application's theme state is initialized early in the application lifecycle:

```
AppSettings::instance();
```

This ensures that theme settings are loaded before the UI is fully constructed, allowing the theme to be applied consistently from startup.

Sources: [src/appmain.cpp:151-151]()

## Integration with UI Components

The theme system is tightly integrated with all UI components. For example, the `FindReplace` component is styled according to the theme with specific styling for buttons, fields, and indicators:

```mermaid
flowchart TD
    subgraph "FindReplace Component Theming"
        FRTheme["FindReplace Theme"] --> FRButtons["Button Styling"]
        FRTheme --> FRFields["Text Field Styling"]
        FRTheme --> FRLayout["Layout Elements"]
        
        FRButtons --> StandardBtn["Standard Buttons"]
        FRButtons --> ToggleBtn["Toggle Buttons"]
        FRButtons --> FlatBtn["Flat Buttons"]
        
        StandardBtn --> NormalState["Normal State"]
        StandardBtn --> HoverState["Hover State"]
        StandardBtn --> PressedState["Pressed State"]
        StandardBtn --> DisabledState["Disabled State"]
    end
```

The component applies theme-specific styling to different button states, text fields, and layout elements to maintain a consistent look across the application.

Sources: [src/findreplace.cpp:80-181](), [resources/widgets.qss:489-604]()

## Conclusion

The Theme System in ghostwriter provides a flexible and extensible way to customize the application's appearance. By using variable substitution in QSS templates and programmatic control of icons, the system maintains a consistent visual experience across all components of the application. The theme can be switched at runtime, with changes immediately reflected throughout the interface.

---

# Page: Find and Replace

# Find and Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/findreplace.cpp
- src/findreplace.h
- src/timelabel.cpp

</details>



This document details the Find and Replace functionality in ghostwriter, a distraction-free Markdown editor. The Find and Replace system allows users to search for text within the document and optionally replace occurrences with new text. This page covers the implementation, user interface, and behavior of this feature.

## Overview

The Find and Replace system in ghostwriter provides a non-modal interface that appears at the top of the editor. It offers standard text search capabilities with options for case sensitivity, whole word matching, regular expressions, and highlighting all matches.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Find and Replace System"
        FindReplace["FindReplace Class"] --> FindReplacePrivate["FindReplacePrivate"]
        FindReplace --> UIComponents["UI Components"]
        FindReplace --> SearchLogic["Search Logic"]
        FindReplace --> ReplaceLogic["Replace Logic"]
    end

    subgraph "External Components"
        Editor["QPlainTextEdit (editor)"]
        DocumentContents["Document Contents"]
    end

    FindReplace ---> Editor
    Editor <--> DocumentContents
    
    subgraph "User Interactions"
        KeyboardShortcuts["Keyboard Shortcuts"]
        UIInteractions["UI Button Clicks"]
    end
    
    KeyboardShortcuts --> FindReplace
    UIInteractions --> FindReplace
```

Sources: [src/findreplace.h:21-26](), [src/findreplace.cpp:29-78]()

## Core Components

The Find and Replace system is implemented using a primary `FindReplace` class that follows the private implementation (PIMPL) pattern with `FindReplacePrivate` handling the internal details.

```mermaid
classDiagram
    class FindReplace {
        +FindReplace(QPlainTextEdit*, QWidget*)
        +showFindView()
        +showReplaceView()
        +findNext()
        +findPrevious()
        +replace()
        +replaceAll()
    }
    
    class FindReplacePrivate {
        -QPlainTextEdit* editor
        -QLineEdit* findField
        -QLineEdit* replaceField
        -QPushButton* matchCaseButton
        -QPushButton* wholeWordButton
        -QPushButton* regularExpressionButton
        -QPushButton* highlightMatchesButton
        -bool findMatch(QTextCursor&, bool, bool)
        -void highlightMatches(bool)
        -void setQueryFromSelection()
        -void startHighlightTimer()
        -void closeFindReplace()
    }
    
    FindReplace *-- FindReplacePrivate : has
    FindReplace --> QPlainTextEdit : operates on
```

Sources: [src/findreplace.h:17-104](), [src/findreplace.cpp:29-78]()

### Key Class Relationships:

- `FindReplace`: Public interface widget that provides search and replace functionality
- `FindReplacePrivate`: Private implementation that handles the underlying functionality
- `QPlainTextEdit`: The editor widget that the Find and Replace system operates on

## User Interface

The Find and Replace UI consists of two main views:

1. **Find View**: Shows only search-related controls
2. **Replace View**: Shows both search and replace controls

### UI Components

The UI includes the following components:

| Component | Type | Purpose |
|-----------|------|---------|
| Find field | QLineEdit | Text to search for |
| Replace field | QLineEdit | Text to replace matches with |
| Match case button | QPushButton | Toggle case sensitivity |
| Whole word button | QPushButton | Toggle whole word matching |
| Regular expression button | QPushButton | Toggle regex matching |
| Highlight matches button | QPushButton | Toggle highlighting all matches |
| Find Next/Prev buttons | QPushButton | Navigate between matches |
| Replace/Replace All buttons | QPushButton | Perform replacement operations |
| Status label | QLabel | Display status information |

Sources: [src/findreplace.cpp:54-74](), [src/findreplace.cpp:90-146]()

### Layout

The UI is arranged in a grid layout with the Find controls in the first row and the Replace controls in the second row. The Replace row can be shown or hidden depending on whether the user wants to perform replacements.

```mermaid
graph TD
    subgraph "FindReplace Widget"
        subgraph "Row 1 - Find"
            CloseBtn["closeButton"]
            MatchCase["matchCaseButton"]
            WholeWord["wholeWordButton"]
            RegexBtn["regularExpressionButton"]
            HighlightBtn["highlightMatchesButton"]
            FindLabel["Find: Label"]
            FindField["findField"]
            StatusLabel["statusLabel"]
            FindPrevBtn["findPrevButton"]
            FindNextBtn["findNextButton"]
        end
        
        subgraph "Row 2 - Replace (toggleable)"
            ReplaceLabel["Replace with: Label"]
            ReplaceField["replaceField"]
            ReplaceBtn["replaceButton"]
            ReplaceAllBtn["replaceAllButton"]
        end
    end
```

Sources: [src/findreplace.cpp:154-178]()

## Search Functionality

The search functionality is implemented in the `findMatch` method of `FindReplacePrivate`. It supports various search options and handles text wrapping when reaching the end or beginning of the document.

### Search Process Flow

```mermaid
flowchart TD
    Start["User initiates search"] --> SearchText{"Is search text empty?"}
    SearchText -- No --> CheckRegex{"Using regex?"}
    SearchText -- Yes --> End["Do nothing"]
    
    CheckRegex -- Yes --> CreateRegex["Create QRegularExpression"]
    CheckRegex -- No --> SimpleSearch["Use document.find()"]
    
    CreateRegex --> RegexSearch["Use document.find() with regex"]
    
    SimpleSearch --> FoundMatch{"Match found?"}
    RegexSearch --> FoundMatch
    
    FoundMatch -- Yes --> SelectMatch["Select matched text"] --> UpdateUI["Update status label"] --> End
    FoundMatch -- No --> CheckWrap{"Allow wrapping?"}
    
    CheckWrap -- Yes --> Wrap["Move cursor to start/end\nof document"] --> WrapMessage["Show 'Search wrapped' message"] --> Restart["Restart search"]
    CheckWrap -- No --> NoResults["Show 'No results' message"] --> End
    
    Restart --> FoundMatch
```

Sources: [src/findreplace.cpp:443-501]()

### Highlighting Matches

When the "Highlight matches" option is enabled, all occurrences of the search term are highlighted in the document:

1. The system uses `QTextEdit::ExtraSelection` to create highlights
2. A timer (`highlightTimer`) is used to delay highlighting during typing
3. Highlights are updated when the document content changes

Sources: [src/findreplace.cpp:503-540](), [src/findreplace.cpp:564-589]()

## Replace Functionality

The replace functionality provides two operations:

1. **Single Replace**: Replaces the currently selected match
2. **Replace All**: Replaces all occurrences in the document

### Replace Process

For a single replace:
- If no text is selected, find the next match
- Replace the selected text with the content of the replace field

For replace all:
- Start at the beginning of the document
- Find each match and replace it
- Count the number of replacements and display in the status label

Sources: [src/findreplace.cpp:402-417](), [src/findreplace.cpp:419-441]()

## Integration with Editor

The Find and Replace system integrates with the editor through:

1. Direct manipulation of the editor's text cursor
2. Connecting to the document's `contentsChanged` signal to update highlights
3. Setting extra selections for highlighting matches

### Key Event Handling

The widget handles key events for common operations:

| Key | Action |
|-----|--------|
| Enter | Find next when in find/replace fields |
| Tab | Switch between find and replace fields |
| Escape | Close the find/replace widget |

Sources: [src/findreplace.cpp:301-334]()

## Persistence and Settings

User preferences for the Find and Replace options are saved between sessions:

| Setting | Description |
|---------|-------------|
| matchCase | Case sensitivity option |
| wholeWord | Whole word matching option |
| regularExpression | Regular expression option |
| highlightMatches | Highlighting all matches option |

Settings are saved when the FindReplace object is destroyed and restored when it's created.

Sources: [src/findreplace.cpp:83-96](), [src/findreplace.cpp:212-221]()

## API Usage Example

The FindReplace widget is typically used by:

1. Creating an instance with a reference to the editor
2. Connecting keyboard shortcuts (e.g., Ctrl+F) to `showFindView()`
3. Connecting Ctrl+R to `showReplaceView()`
4. Setting icons for buttons using the provided setter methods

The implementer should connect keyboard shortcuts to the appropriate slots for user convenience.

Sources: [src/findreplace.h:65-100]()

---

# Page: Spell Checking

# Spell Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- doc/CMakeLists.txt
- doc/man-ghostwriter.1.docbook
- resources/preview.css
- src/CMakeLists.txt
- src/markdown/memoryarena.cpp
- src/spelling/spellcheckdecorator.cpp

</details>



This document describes the spell checking system in ghostwriter, explaining how the application detects and highlights spelling errors, provides suggestions, and allows users to manage custom dictionaries. The spell checking functionality is built on top of KDE's Sonnet framework, which provides a robust foundation for multilingual spell checking capabilities.

## Overview of Spell Checking Architecture

The spell checking system in ghostwriter is primarily implemented through the `SpellCheckDecorator` class, which decorates the markdown editor with spell checking capabilities. It integrates with KDE's Sonnet library to perform the actual spell checking operations.

```mermaid
graph TD
    subgraph "Editor Components"
        MarkdownEditor["MarkdownEditor"]
        TextDocument["QTextDocument"]
        TextBlocks["QTextBlocks"]
    end

    subgraph "Spell Checking System"
        SpellCheckDecorator["SpellCheckDecorator"]
        SpellCheckDialog["SpellCheckDialog"]
        SonnetSpeller["Sonnet::Speller"]
        SonnetSettings["Sonnet::Settings"]
        GuessLanguage["Sonnet::GuessLanguage"]
    end

    MarkdownEditor --> SpellCheckDecorator
    SpellCheckDecorator --> TextDocument
    TextDocument --> TextBlocks
    SpellCheckDecorator --> SonnetSpeller
    SpellCheckDecorator --> SonnetSettings
    SpellCheckDecorator --> GuessLanguage
    SpellCheckDecorator --> SpellCheckDialog
```

Sources: [src/spelling/spellcheckdecorator.cpp:81-113](), [src/CMakeLists.txt:48-50](), [src/CMakeLists.txt:123-127]()

## Core Components

### SpellCheckDecorator

The `SpellCheckDecorator` class is the central component of the spell checking system. It attaches to a `QPlainTextEdit` editor (in this case, the `MarkdownEditor`) and provides the following functionality:

- Real-time spell checking of text blocks
- Visual highlighting of misspelled words with underlines
- Context menu integration for spelling suggestions
- Support for adding words to personal dictionaries
- Integration with the "Check Spelling" dialog

The decorator listens for content changes in the text document and updates spell checking as needed.

### SpellCheckDialog

The `SpellCheckDialog` class provides a comprehensive interface for checking spelling throughout the document, offering an alternative to the real-time inline checking. It's launched from the context menu's "Check spelling..." option.

### Sonnet Integration

Ghostwriter leverages the KDE Sonnet library for the core spell checking functionality:

- `Sonnet::Speller`: Provides the actual spell checking capabilities
- `Sonnet::Settings`: Manages configuration settings for spell checking
- `Sonnet::GuessLanguage`: Used for automatic language detection in text

```mermaid
sequenceDiagram
    participant Editor as "MarkdownEditor"
    participant Decorator as "SpellCheckDecorator"
    participant Speller as "Sonnet::Speller"
    participant Layout as "QTextLayout"
    
    Editor->>Decorator: Text changes
    Decorator->>Decorator: onContentsChanged()
    loop For each changed block
        Decorator->>Decorator: spellCheckBlock()
        loop For each sentence
            Decorator->>Decorator: sentenceBreaks()
            opt If auto-detect language enabled
                Decorator->>Speller: setLanguage()
            end
            loop For each word
                Decorator->>Decorator: wordBreaks()
                Decorator->>Speller: isMisspelled()
                alt Word is misspelled
                    Decorator->>Layout: Add SpellCheckUnderline format
                end
            end
        end
    end
    Editor->>Decorator: Context menu requested
    Decorator->>Decorator: getMisspelledWordAtCursor()
    alt Word is misspelled
        Decorator->>Speller: suggest()
        Decorator->>Editor: Show spelling suggestions in context menu
    end
```

Sources: [src/spelling/spellcheckdecorator.cpp:392-427](), [src/spelling/spellcheckdecorator.cpp:429-474](), [src/spelling/spellcheckdecorator.cpp:170-233]()

## Spell Checking Process

### Real-time Spell Checking

Ghostwriter performs spell checking in real-time as the user types. The process works as follows:

1. When text changes in the editor, the `onContentsChanged()` method is triggered on the `SpellCheckDecorator`.
2. The decorator identifies the affected text blocks and calls `spellCheckBlock()` for each one.
3. The text is split into sentences using `sentenceBreaks()`.
4. If automatic language detection is enabled, the language is identified for each sentence.
5. Each sentence is split into words using `wordBreaks()`.
6. Each word is checked against the Sonnet speller to determine if it's misspelled.
7. Misspelled words are highlighted with a spell check underline using custom formatting.

### Context Menu Integration

The spell checking system integrates with the editor's context menu to provide spelling suggestions and options:

1. When the user right-clicks on text, the `eventFilter()` method intercepts the context menu event.
2. The decorator checks if the word under the cursor is misspelled using `getMisspelledWordAtCursor()`.
3. If the word is misspelled, a spelling menu is created with:
   - A list of suggested corrections
   - An option to add the word to the dictionary
4. When the user selects a suggestion, the misspelled word is replaced with the suggestion.

Sources: [src/spelling/spellcheckdecorator.cpp:266-344](), [src/spelling/spellcheckdecorator.cpp:347-390]()

## Language Support and Detection

### Language Settings

Ghostwriter's spell checking system supports multiple languages through Sonnet. The language settings can be configured in two ways:

1. A default language is set in the application preferences
2. Automatic language detection can be enabled to detect the language of text on-the-fly

### Automatic Language Detection

When automatic language detection is enabled:

1. The `GuessLanguage` class from Sonnet analyzes each sentence to identify its language.
2. The detected language is set for the Sonnet speller.
3. If language detection fails, the default language is used as a fallback.

This allows for spell checking of multilingual documents, where different parts of the text might be written in different languages.

```mermaid
flowchart TD
    Start["Text edited"] --> CheckEnabled{"Spell checking\nenabled?"}
    CheckEnabled -- "Yes" --> GetBlock["Get affected text blocks"]
    CheckEnabled -- "No" --> End["No spell checking"]
    
    GetBlock --> ProcessBlock["Process each block"]
    ProcessBlock --> SplitSentences["Split into sentences"]
    
    SplitSentences --> AutoDetect{"Auto-detect\nlanguage?"}
    AutoDetect -- "Yes" --> DetectLanguage["Detect language\nusing Sonnet::GuessLanguage"]
    AutoDetect -- "No" --> UseDefault["Use default language"]
    
    DetectLanguage --> LanguageFound{"Language\ndetected?"}
    LanguageFound -- "Yes" --> SetLanguage["Set detected language"]
    LanguageFound -- "No" --> UseDefault
    
    SetLanguage --> CheckWords["Check words in sentence"]
    UseDefault --> CheckWords
    
    CheckWords --> WordMisspelled{"Word\nmisspelled?"}
    WordMisspelled -- "Yes" --> AddUnderline["Add spell check\nunderline formatting"]
    WordMisspelled -- "No" --> NextWord["Process next word"]
    
    AddUnderline --> NextWord
    NextWord --> MoreWords{"More words?"}
    MoreWords -- "Yes" --> CheckWords
    MoreWords -- "No" --> NextSentence["Process next sentence"]
    
    NextSentence --> MoreSentences{"More sentences?"}
    MoreSentences -- "Yes" --> SplitSentences
    MoreSentences -- "No" --> NextBlock["Process next block"]
    
    NextBlock --> MoreBlocks{"More blocks?"}
    MoreBlocks -- "Yes" --> ProcessBlock
    MoreBlocks -- "No" --> End
```

Sources: [src/spelling/spellcheckdecorator.cpp:429-474](), [src/spelling/spellcheckdecorator.cpp:274-291]()

## Custom Dictionary Management

Ghostwriter allows users to add words to a personal dictionary, which prevents those words from being flagged as misspelled in the future:

1. When a user right-clicks on a misspelled word, the context menu includes an "Add word to dictionary" option.
2. Selecting this option adds the word to the user's personal dictionary using `Sonnet::Speller::addToPersonal()`.
3. The document is then rehighlighted to remove the spell check formatting from the added word.

This functionality allows users to customize the spell checker for specialized terminology, names, or other words that might not be in the standard dictionaries.

Sources: [src/spelling/spellcheckdecorator.cpp:296-307]()

## Visual Formatting

### Error Highlighting

Misspelled words are visually highlighted with a spell check underline. The appearance of this underline is controlled by:

1. The `QTextCharFormat::SpellCheckUnderline` style, which is a standard Qt underline style specifically for spell checking.
2. A customizable error color, which can be set via the `setErrorColor()` method.

### Clearing Formatting

When spell checking is disabled or when words are corrected or added to the dictionary, the spell check formatting needs to be cleared:

1. The `clearSpellCheckFormatting()` method removes all spell check underlines from a text block.
2. The document is then marked as dirty to ensure proper redrawing.

Sources: [src/spelling/spellcheckdecorator.cpp:476-496](), [src/spelling/spellcheckdecorator.cpp:143-168]()

## Implementation Details

### Word and Sentence Boundary Detection

The spell checking system needs to accurately identify word and sentence boundaries to properly check spelling. This is accomplished using `QTextBoundaryFinder`:

1. The `wordBreaks()` method uses `QTextBoundaryFinder::Word` to identify individual words.
2. The `sentenceBreaks()` method uses `QTextBoundaryFinder::Sentence` to identify sentences.

These methods return positions that indicate where each word or sentence begins and ends in the text.

### Integration with the Markdown Editor

The `SpellCheckDecorator` is designed to work with any `QPlainTextEdit`, but in ghostwriter, it's specifically integrated with the `MarkdownEditor`:

1. The `MarkdownEditor` creates a `SpellCheckDecorator` instance.
2. The decorator attaches to the editor via event filters and document signals.
3. The editor's context menu is extended to include spelling functionality.

This integration ensures that spell checking works seamlessly within the Markdown editing experience.

Sources: [src/spelling/spellcheckdecorator.cpp:500-566]()

## Technical Dependencies

The spell checking system in ghostwriter has the following dependencies:

| Dependency | Purpose |
|------------|---------|
| Qt6::Core | Core Qt functionality |
| Qt6::Gui | GUI elements and text handling |
| Qt6::Widgets | Widget framework |
| KF6::SonnetCore | Core spell checking functionality |
| KF6::SonnetUi | UI components for spell checking |

These dependencies are specified in the CMakeLists.txt file and are required for the spell checking system to function properly.

Sources: [src/CMakeLists.txt:123-127]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CONTRIBUTING.md
- README.md
- doc/CMakeLists.txt
- doc/man-ghostwriter.1.docbook
- src/CMakeLists.txt
- src/markdown/memoryarena.cpp
- src/spelling/spellcheckdecorator.cpp

</details>



This page documents the build system and packaging process for Ghostwriter, a distraction-free Markdown editor. It covers the build dependencies, platform-specific build instructions, and the continuous integration setup. For information about contributing to Ghostwriter, see [Contributing to ghostwriter](#6).

## Overview of the Build System

Ghostwriter uses CMake as its build system and relies on several external dependencies including Qt 6 and KDE Frameworks 6. The project is structured to support cross-platform development with platform-specific configurations for Linux, Windows, macOS, and FreeBSD.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CMakeConfig["CMakeLists.txt"]
        SrcCMake["src/CMakeLists.txt"]
        DocCMake["doc/CMakeLists.txt"]
    end

    subgraph "External Dependencies"
        Qt6["Qt 6.5+"]
        KF6["KDE Frameworks 6"]
        CMarkGFM["cmark-gfm Library"]
    end

    subgraph "Build Process"
        Configure["cmake .."]
        Build["make/ninja"]
        Install["make install"]
    end

    CMakeConfig --> SrcCMake
    CMakeConfig --> DocCMake
    CMakeConfig --> CMarkGFM
    
    SrcCMake --> CMarkGFM
    
    Configure --> Build
    Build --> Install
    
    Qt6 --> Configure
    KF6 --> Configure
    CMarkGFM --> Configure
```

Sources: [CMakeLists.txt:1-150](), [src/CMakeLists.txt:1-137]()

## Dependencies

Ghostwriter requires the following dependencies to build:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| Qt | 6.5.0 | Core UI framework |
| KDE Frameworks | 6.0.0 | Additional UI components and services |
| CMake | 3.16 | Build system |
| C++ Compiler | C++20 support | Core development |

### Required Qt Components

- Qt::Concurrent
- Qt::Core
- Qt::Gui
- Qt::Svg
- Qt::WebChannel
- Qt::WebEngineWidgets
- Qt::Widgets

### Required KDE Framework Components

- KF6::ConfigCore
- KF6::ConfigWidgets
- KF6::CoreAddons
- KF6::SonnetCore (for spell checking)
- KF6::SonnetUi
- KF6::XmlGui

### Built-in Dependencies

The project includes the cmark-gfm library (CommonMark with GitHub Flavored Markdown extensions) that's compiled as part of the build process.

```mermaid
graph TD
    subgraph "Ghostwriter Application"
        MainApp["ghostwriter executable"]
        
        subgraph "Core Components"
            MarkdownEditor["MarkdownEditor"]
            DocumentManager["DocumentManager"]
            HtmlPreview["HtmlPreview"]
        end
        
        subgraph "Supporting Components"
            SpellCheck["SpellCheckDecorator"]
            MarkdownParser["MarkdownAST"]
        end
    end
    
    subgraph "Build Dependencies"
        CMake["CMake Build System"]
        Qt6["Qt 6 Framework"]
        KF6["KDE Frameworks 6"]
        CMarkGFM["cmark-gfm Library"]
    end
    
    CMake --> MainApp
    Qt6 --> MainApp
    KF6 --> MainApp
    CMarkGFM --> MarkdownParser
    MarkdownParser --> MainApp
    
    KF6 --> SpellCheck
```

Sources: [CMakeLists.txt:21-27](), [src/CMakeLists.txt:80-130]()

## Build Instructions

### General Build Process

The general build process follows these steps:

1. Configure the build with CMake
2. Compile the source code
3. Install the application

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant Compiler
    participant System
    
    User->>CMake: cmake ..
    CMake->>CMake: Configure build
    CMake->>CMake: Find dependencies
    CMake->>Compiler: Generate build files
    User->>Compiler: make/ninja
    Compiler->>Compiler: Compile sources
    Compiler->>Compiler: Link libraries
    User->>System: make install
    System->>System: Install application
```

Sources: [README.md:47-112](), [CMakeLists.txt:5-45]()

### Platform-Specific Build Instructions

#### Linux

To build on Linux distributions like Debian/Ubuntu:

1. Install the dependencies:
```
sudo apt install g++ qtbase5-dev libqt5svg5-dev qtmultimedia5-dev qtwebengine5-dev libqt5concurrent5 qttools5-dev-tools qttools5-dev libkf5coreaddons-dev libkf5xmlgui-dev libkf5configwidgets-dev libkf5sonnet-dev libkf5doctools5 libkf5doctools-dev cmake extra-cmake-modules
```

2. Clone the repository and build:
```
mkdir build
cd build
cmake ..
make
sudo make install
```

For Fedora:
```
sudo dnf install qt-devel qt5-qtbase-devel qt5-qtsvg-devel qt5-qtmultimedia-devel qt5-qtwebengine-devel qt5-linguist kf5-kcoreaddons-devel kf5-kwidgetsaddons-devel kf5-kconfigwidgets-devel kf5-kxmlgui-devel kf5-sonnet-devel kf5-kdoctools kf5-kdoctools-devel cmake extra-cmake-modules
```

Sources: [README.md:64-85]()

#### Windows

Building on Windows requires Visual Studio and follow general KDE application Windows build instructions. When building against Qt 6, there are specific considerations regarding OpenGL rendering:

- The default OpenGL implementation in Qt 6 for Windows can cause issues in full-screen mode
- Consider using the `--disable-gpu` option when launching the application

Sources: [README.md:53-61](), [README.md:113-125]()

#### macOS

Building on macOS requires installing Qt 6 via Homebrew and following the KDE development guide for building KDE applications on macOS.

Sources: [README.md:86-89]()

#### FreeBSD

To build on FreeBSD:

1. Install dependencies:
```
sudo pkg install cmake ninja kf6-extra-cmake-modules kf6-kconfigwidgets kf6-kcoreaddons kf6-kdoctools kf6-kwidgetsaddons kf6-kxmlgui kf6-sonnet qt6-base qt6-svg qt6-tools qt6-webengine
```

2. Clone and build:
```
git clone https://invent.kde.org/office/ghostwriter
cd ghostwriter
mkdir build
cd build
cmake ..
make
sudo make install
```

Sources: [README.md:90-111]()

## CMake Build System

The CMake build system is configured through several key files:

1. Root `CMakeLists.txt` - Main build configuration
2. `src/CMakeLists.txt` - Application source build configuration
3. `doc/CMakeLists.txt` - Documentation build configuration

### Root CMakeLists.txt

The root CMakeLists.txt file defines:

- Minimum CMake version (3.16)
- Qt and KDE Frameworks dependencies
- C++ standard (C++20)
- Version information from KDE Release Service
- Icon installation
- Documentation building when KF6DocTools is available

Sources: [CMakeLists.txt:5-27](), [CMakeLists.txt:70-83]()

### Source Build Configuration

The src/CMakeLists.txt file defines:

- Application executable target
- Source files to be compiled
- Qt and KDE Framework components needed
- Library linking configuration
- Platform-specific executable properties

For MSVC builds, there's a specific configuration for linking with cmark-gfm:

```
if (MSVC)
    set(CMARK_LIBS
        libcmark-gfm
        libcmark-gfm-extensions
    )
else()
    set(CMARK_LIBS
        libcmark-gfm_static
        libcmark-gfm-extensions_static
    )
endif()
```

Sources: [src/CMakeLists.txt:80-113](), [src/CMakeLists.txt:132-136]()

### Documentation Build

The documentation build is managed by KDocTools which creates the man page from the DocBook XML source:

```
kdoctools_create_manpage(man-ghostwriter.1.docbook 1 INSTALL_DESTINATION ${KDE_INSTALL_MANDIR})
```

Sources: [doc/CMakeLists.txt:1-5](), [doc/man-ghostwriter.1.docbook:1-91]()

## Continuous Integration

Ghostwriter uses continuous integration to ensure the application builds correctly on different platforms.

```mermaid
flowchart TD
    subgraph "CI Platforms"
        GH["GitHub Actions"]
        KDE_CI["KDE CI System"]
    end
    
    subgraph "Build Process"
        CheckoutCode["Checkout Code"]
        InstallDeps["Install Dependencies"]
        Configure["Configure with CMake"]
        Build["Build Application"]
        Test["Run Tests"]
        Package["Create Packages"]
    end
    
    subgraph "Outputs"
        Binaries["Application Binaries"]
        Installers["Platform Installers"]
    end
    
    GH --> CheckoutCode
    KDE_CI --> CheckoutCode
    
    CheckoutCode --> InstallDeps
    InstallDeps --> Configure
    Configure --> Build
    Build --> Test
    Test --> Package
    
    Package --> Binaries
    Package --> Installers
```

Sources: [CONTRIBUTING.md:92-98](), [README.md:15-17]()

### KDE Binary Factory

The KDE Binary Factory provides automated builds for:

- Windows nightly builds
- Future macOS builds (planned)

Sources: [README.md:15-17](), [README.md:43-45]()

### Testing

The CMake configuration includes a BUILD_TESTING option to enable the building and running of automated tests:

```
if (NOT BUILD_TESTING)
    set (BUILD_TESTING OFF)
endif()

if(BUILD_TESTING)
   add_subdirectory(autotest)
endif()
```

Sources: [CMakeLists.txt:15-17](), [CMakeLists.txt:101-103]()

## Packaging

### Desktop Integration

Ghostwriter installs desktop integration files for Linux:

- Application desktop file: `org.kde.ghostwriter.desktop`
- AppStream metadata: `org.kde.ghostwriter.metainfo.xml`
- Application icons in various sizes

```
install(
    PROGRAMS ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.desktop
    DESTINATION ${KDE_INSTALL_APPDIR}
)

install(
    FILES ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.metainfo.xml
    DESTINATION ${KDE_INSTALL_METAINFODIR}
)
```

Sources: [CMakeLists.txt:129-143]()

### macOS Bundle

For macOS, the CMake configuration creates an application bundle with appropriate metadata:

```
if(APPLE)
    string(TIMESTAMP CURRENT_YEAR "%Y")

    set_property(
        TARGET ghostwriter
        PROPERTY MACOSX_BUNDLE_INFO_PLIST ${CMAKE_CURRENT_SOURCE_DIR}/resources/mac/MacOSBundleInfo.plist.in
    )

    # These are substituted by CMake into MacOSBundleInfo.plist.in.
    set(MACOSX_BUNDLE_DISPLAY_NAME "ghostwriter")
    set(MACOSX_BUNDLE_GUI_IDENTIFIER "org.kde.ghostwriter")
    set(MACOSX_BUNDLE_BUNDLE_NAME "ghostwriter")
    set(MACOSX_BUNDLE_DISPLAY_NAME "ghostwriter")
    set(MACOSX_BUNDLE_INFO_STRING "ghostwriter - A Markdown Editor")
    set(MACOSX_BUNDLE_LONG_VERSION_STRING "ghostwriter ${RELEASE_SERVICE_VERSION}")
    set(MACOSX_BUNDLE_SHORT_VERSION_STRING "${RELEASE_SERVICE_VERSION_MAJOR}.${RELEASE_SERVICE_VERSION_MINOR}")
    set(MACOSX_BUNDLE_BUNDLE_VERSION "${RELEASE_SERVICE_VERSION}")
    set(MACOSX_BUNDLE_COPYRIGHT "2014-${CURRENT_YEAR} the ghostwriter authors")
endif()
```

Sources: [CMakeLists.txt:106-125]()

### Windows Executable

For Windows, the executable is configured as a Windows application rather than a console application:

```
set_target_properties(ghostwriter PROPERTIES
    WIN32_EXECUTABLE ON
    MACOSX_BUNDLE ON
)
```

Sources: [src/CMakeLists.txt:132-135]()

## Version Management

Ghostwriter uses the KDE Release Service versioning scheme:

```
set(RELEASE_SERVICE_VERSION_MAJOR "25")
set(RELEASE_SERVICE_VERSION_MINOR "07")
set(RELEASE_SERVICE_VERSION_MICRO "70")
set(RELEASE_SERVICE_VERSION "${RELEASE_SERVICE_VERSION_MAJOR}.${RELEASE_SERVICE_VERSION_MINOR}.${RELEASE_SERVICE_VERSION_MICRO}")
```

This version information is embedded in the application:

```
target_compile_definitions(ghostwriter PRIVATE APPVERSION="${RELEASE_SERVICE_VERSION}")
```

Sources: [CMakeLists.txt:33-39](), [src/CMakeLists.txt:12-12]()

## Additional Markdown Processors

While the application includes the cmark-gfm processor by default, it can also detect and use other Markdown processors if they are installed and available in the system's PATH:

- Pandoc
- MultiMarkdown
- cmark

These additional processors provide more options for HTML preview and export.

Sources: [README.md:127-129]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CONTRIBUTING.md
- README.md
- doc/CMakeLists.txt
- doc/man-ghostwriter.1.docbook
- src/CMakeLists.txt
- src/markdown/memoryarena.cpp
- src/spelling/spellcheckdecorator.cpp

</details>



This page documents the CMake build system used by ghostwriter to configure, compile, and install the application across different platforms. The build system manages dependencies, configures compile-time options, and handles platform-specific requirements to produce consistent builds.

For information about continuous integration and automated builds, see the Continuous Integration page [5.2](#5.2). For details about the release process, see the Release Process page [5.3](#5.3).

## Build System Architecture

The ghostwriter build system is based on CMake and follows KDE application conventions. It incorporates Extra CMake Modules (ECM) from KDE and is organized into a hierarchy of configuration files:

```mermaid
graph TD
    subgraph "Build System Structure"
        RootCMake["CMakeLists.txt<br>Root configuration"] --> SrcCMake["src/CMakeLists.txt<br>Application build"]
        RootCMake --> DocCMake["doc/CMakeLists.txt<br>Documentation build"]
        RootCMake --> ThirdPartyCMake["3rdparty/cmark-gfm<br>Markdown processor"]
        
        SrcCMake --> ApplicationExe["ghostwriter executable"]
        DocCMake --> Documentation["Man pages"]
        ThirdPartyCMake --> CMarkLib["cmark-gfm libraries"]
        
        ApplicationExe --> CMarkLib
    end
```

Sources: [CMakeLists.txt:5-145](), [src/CMakeLists.txt:1-136](), [doc/CMakeLists.txt:1-5]()

## Core Configuration

The root `CMakeLists.txt` establishes fundamental project settings:

- Requires CMake 3.16 or higher
- Sets default build type to "Release" if not specified
- Configures for Qt 6.5.0+ and KDE Frameworks 6.0.0+
- Uses C++20 standard
- Sets up application version using KDE Release Service versioning scheme

```mermaid
flowchart TD
    subgraph "Core Configuration Flow"
        CMakeMin["Set minimum<br>CMake version (3.16)"] --> BuildType["Set default<br>build type (Release)"]
        BuildType --> QtKF["Configure Qt and KF<br>version requirements"]
        QtKF --> CppStd["Set C++20 standard"]
        CppStd --> Version["Configure application<br>version"]
        Version --> ProjectDef["Define project"]
        ProjectDef --> ECM["Find and setup ECM"]
        ECM --> KDEConfig["Include KDE<br>CMake modules"]
    end
```

Sources: [CMakeLists.txt:5-59]()

Key version configuration excerpt:
```
set(QT_MAJOR_VERSION 6)
set(QT_MIN_VERSION "6.5.0")
set(KF_MAJOR_VERSION 6)
set(KF_DEP_VERSION "6.0.0")
set(KF_MIN_VERSION "6.0.0")
```

Sources: [CMakeLists.txt:21-26]()

## Dependencies

Ghostwriter relies on several external libraries, with dependencies managed through CMake's `find_package` mechanism:

| Dependency | Components | Required Version | Purpose |
|------------|------------|------------------|---------|
| Qt | Core, Concurrent, Gui, Svg, WebChannel, WebEngineWidgets, Widgets | 6.5.0+ | UI framework and core functionality |
| KDE Frameworks | ConfigWidgets, CoreAddons, Sonnet, WidgetsAddons, XmlGui | 6.0.0+ | KDE integration and additional widgets |
| cmark-gfm | - | - | Markdown processing (bundled) |
| KF6DocTools | - | 6.0.0+ | Documentation generation (optional) |

The build system automatically handles bundled dependencies like cmark-gfm, while finding system-installed dependencies through CMake's mechanisms.

Sources: [src/CMakeLists.txt:81-100](), [CMakeLists.txt:70-74](), [CMakeLists.txt:76-77]()

## Application Build Configuration

The `src/CMakeLists.txt` file defines how to build the ghostwriter application:

```mermaid
graph TD
    subgraph "Application Build Process"
        DefineExe["Define executable target<br>with resource files"] --> CompileDefs["Set compile<br>definitions"]
        CompileDefs --> IncludeDirs["Configure include<br>directories"]
        IncludeDirs --> QmLoader["Create QM loader<br>for translations"]
        QmLoader --> AddSources["Add source files<br>to target"]
        AddSources --> FindDeps["Find dependencies<br>(Qt6, KF6)"]
        FindDeps --> ConfigCMark["Configure cmark-gfm<br>library options"]
        ConfigCMark --> LinkLibs["Link dependencies<br>to target"]
        LinkLibs --> SetProps["Set target properties<br>(WIN32, MACOSX)"]
    end
```

Sources: [src/CMakeLists.txt:10-135]()

The build includes specialized handling for the cmark-gfm library with special cases for MSVC:

```
if (MSVC)
    set(CMARK_LIBS
        libcmark-gfm
        libcmark-gfm-extensions
    )
else()
    set(CMARK_LIBS
        libcmark-gfm_static
        libcmark-gfm-extensions_static
    )
endif()
```

Sources: [src/CMakeLists.txt:102-113]()

## Platform-Specific Configuration

The build system adapts to different platforms with specialized configurations:

### Windows

- Builds as WIN32_EXECUTABLE (Windows GUI application)
- Special handling for cmark-gfm library with MSVC compiler
- Icon resources properly bundled into the executable

### macOS

- Builds as MACOSX_BUNDLE
- Configures bundle information through property settings
- Customizes bundle metadata through variables like MACOSX_BUNDLE_INFO_STRING

```
if(APPLE)
    string(TIMESTAMP CURRENT_YEAR "%Y")

    set_property(
        TARGET ghostwriter
        PROPERTY MACOSX_BUNDLE_INFO_PLIST ${CMAKE_CURRENT_SOURCE_DIR}/resources/mac/MacOSBundleInfo.plist.in
    )

    # These are substituted by CMake into MacOSBundleInfo.plist.in.
    set(MACOSX_BUNDLE_DISPLAY_NAME "ghostwriter")
    set(MACOSX_BUNDLE_GUI_IDENTIFIER "org.kde.ghostwriter")
    # ...additional macOS settings...
endif()
```

Sources: [CMakeLists.txt:106-125]()

### Linux/FreeBSD

- Installs desktop files and metadata for system integration
- Follows KDE installation directory conventions
- Properly installs application icons

## Installation Configuration

The build system handles installation of various components:

- The main application executable
- Application icons
- Desktop integration files
- Documentation (if KF6DocTools is available)

```
install(TARGETS ghostwriter ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})

ecm_install_icons(
    ICONS ${ICON_FILES}
    DESTINATION ${KDE_INSTALL_ICONDIR}
    THEME hicolor
)

install(
    PROGRAMS ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.desktop
    DESTINATION ${KDE_INSTALL_APPDIR}
)

install(
    FILES ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.metainfo.xml
    DESTINATION ${KDE_INSTALL_METAINFODIR}
)
```

Sources: [CMakeLists.txt:127-143]()

## Documentation Build

If KF6DocTools is found, the build system generates and installs man pages:

```
if(KF${QT_MAJOR_VERSION}DocTools_FOUND)
    kdoctools_install(po)
    add_subdirectory(doc)
endif()
```

Sources: [CMakeLists.txt:80-83](), [doc/CMakeLists.txt:1-5]()

The man page is generated from DocBook XML using KDE's documentation tools:

```
kdoctools_create_manpage(man-ghostwriter.1.docbook 1 INSTALL_DESTINATION ${KDE_INSTALL_MANDIR})
```

Sources: [doc/CMakeLists.txt:5](), [doc/man-ghostwriter.1.docbook:1-90]()

## Build Process

### Required Dependencies

Before building, you need to install the necessary development packages:

#### Debian/Ubuntu:

```
sudo apt install g++ qtbase5-dev libqt5svg5-dev qtmultimedia5-dev qtwebengine5-dev libqt5concurrent5 qttools5-dev-tools qttools5-dev libkf5coreaddons-dev libkf5xmlgui-dev libkf5configwidgets-dev libkf5sonnet-dev libkf5doctools5 libkf5doctools-dev cmake extra-cmake-modules
```

#### Fedora:

```
sudo dnf install qt-devel qt5-qtbase-devel qt5-qtsvg-devel qt5-qtmultimedia-devel qt5-qtwebengine-devel qt5-linguist kf5-kcoreaddons-devel kf5-kwidgetsaddons-devel kf5-kconfigwidgets-devel kf5-kxmlgui-devel kf5-sonnet-devel kf5-kdoctools kf5-kdoctools-devel cmake extra-cmake-modules
```

#### FreeBSD:

```
sudo pkg install cmake ninja kf6-extra-cmake-modules kf6-kconfigwidgets kf6-kcoreaddons kf6-kdoctools kf6-kwidgetsaddons kf6-kxmlgui kf6-sonnet qt6-base qt6-svg qt6-tools qt6-webengine
```

Sources: [README.md:65-98]()

### Building from Source

The standard build process follows these steps:

```mermaid
flowchart LR
    subgraph "Build Workflow"
        Clone["Clone repository"] --> CreateBuild["Create build directory"]
        CreateBuild --> RunCMake["Run CMake configuration"]
        RunCMake --> BuildApp["Build application"]
        BuildApp --> Install["Install application"]
    end
```

Command-line build steps:

```
cd <ghostwriter_source_directory>
mkdir build
cd build
cmake ..
make
sudo make install
```

Sources: [README.md:78-84](), [README.md:103-111]()

## Testing Configuration

The build system includes support for automated testing:

```
if(BUILD_TESTING)
   add_subdirectory(autotest)
endif()
```

Sources: [CMakeLists.txt:101-103]()

By default, testing is disabled but can be enabled with the `BUILD_TESTING` CMake option.

## Code Quality Tools

The build system integrates several code quality tools:

- ClangFormat for code formatting
- Git pre-commit hooks for code quality checks

```
file(GLOB_RECURSE ALL_CLANG_FORMAT_SOURCE_FILES src/**/*.cpp src/**/*.h)
kde_clang_format(${ALL_CLANG_FORMAT_SOURCE_FILES})
kde_configure_git_pre_commit_hook(CHECKS CLANG_FORMAT)
```

Sources: [CMakeLists.txt:147-149]()

These tools ensure consistent code style following the KDE Frameworks coding guidelines.

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- .gitlab-ci.yml
- .kde-ci.yml
- LICENSES/CC0-1.0.txt
- src/settings/localedialog.cpp
- src/theme/themeeditordialog.cpp

</details>



This page documents the continuous integration (CI) systems used in the Ghostwriter project. It covers how automated builds and tests are configured across multiple platforms to ensure code quality and cross-platform compatibility. For information about the CMake build system, see [CMake Build System](#5.1), and for the release process, see [Release Process](#5.3).

## CI Systems Overview

Ghostwriter employs three different CI systems to ensure the application builds correctly across various platforms and environments:

1. **GitHub Actions** - Provides CI for the GitHub repository
2. **GitLab CI** - Implements KDE's standard CI templates
3. **KDE CI** - Integrates with KDE's infrastructure for testing

These systems run automatically when code changes are pushed to the repository, helping to catch build and compatibility issues early.

### CI Systems Architecture

```mermaid
flowchart TD
    subgraph "Code Repository"
        SourceCode["Ghostwriter Source Code"]
    end

    subgraph "CI Systems"
        GitHub["GitHub Actions"]
        GitLab["GitLab CI"]
        KDE["KDE CI"]
    end

    subgraph "Build Environments"
        Linux["Linux Builds"]
        FreeBSD["FreeBSD Builds"]
        Windows["Windows Builds"]
    end

    SourceCode --> GitHub
    SourceCode --> GitLab
    SourceCode --> KDE

    GitHub --> Linux
    GitLab --> Linux
    GitLab --> FreeBSD
    GitLab --> Windows
    KDE --> Linux
    KDE --> FreeBSD
    KDE --> Windows
```

Sources: [.github/workflows/main.yml](), [.gitlab-ci.yml](), [.kde-ci.yml]()

## GitHub Actions Configuration

GitHub Actions is configured to build Ghostwriter on Ubuntu using the Qt5 toolchain. The workflow is defined in the `.github/workflows/main.yml` file.

### Workflow Triggers

The GitHub Actions workflow is triggered on:
- Push events to the `master` branch
- Pull requests targeting the `master` branch
- Manual execution through the GitHub Actions UI

### GitHub Actions Workflow

```mermaid
flowchart TD
    Start["Workflow Trigger"]
    Checkout["Checkout Repository"]
    InstallDeps["Install Dependencies"]
    Compile["Compile with qmake-qt5"]
    Install["Install Application"]
    End["Workflow Complete"]

    Start --> Checkout
    Checkout --> InstallDeps
    InstallDeps --> Compile
    Compile --> Install
    Install --> End
```

Sources: [.github/workflows/main.yml:9-40]()

### Dependencies and Build Steps

The GitHub Actions workflow installs the following dependencies:
- Qt5 Base Development libraries
- Qt5 SVG libraries
- Qt5 Multimedia libraries
- Qt5 WebEngine libraries
- Hunspell libraries
- Other required packages for building

The build process uses the Qt5 qmake build system rather than CMake, reflecting an earlier build configuration that is maintained for compatibility.

| Build Step | Command | Description |
|------------|---------|-------------|
| Compile | `qmake -qt5` followed by `make` | Configures and builds the application |
| Install | `sudo make install` | Installs the application system-wide |

Sources: [.github/workflows/main.yml:29-40]()

## GitLab CI Configuration

Ghostwriter's GitLab CI configuration leverages KDE's standard CI templates for building on multiple platforms with Qt6. The configuration is defined in the `.gitlab-ci.yml` file.

### Template Inclusion

The GitLab CI configuration includes templates from the KDE sysadmin CI utilities repository:
- Linux with Qt6
- Linux with Qt6-next (development version)
- FreeBSD with Qt6
- Windows with Qt6

This ensures the application is tested on all major supported platforms.

### GitLab CI Pipeline Structure

```mermaid
flowchart TD
    Repo["GitLab Repository"]
    subgraph "KDE Templates"
        LinuxQt6["linux-qt6.yml"]
        LinuxQt6Next["linux-qt6-next.yml"]
        FreeBSDQt6["freebsd-qt6.yml"]
        WindowsQt6["windows-qt6.yml"]
    end
    
    subgraph "Build Jobs"
        LinuxBuild["Linux Qt6 Build"]
        LinuxNextBuild["Linux Qt6-next Build"]
        FreeBSDBuild["FreeBSD Qt6 Build"]
        WindowsBuild["Windows Qt6 Build"]
    end
    
    Repo --> LinuxQt6
    Repo --> LinuxQt6Next
    Repo --> FreeBSDQt6
    Repo --> WindowsQt6
    
    LinuxQt6 --> LinuxBuild
    LinuxQt6Next --> LinuxNextBuild
    FreeBSDQt6 --> FreeBSDBuild
    WindowsQt6 --> WindowsBuild
```

Sources: [.gitlab-ci.yml:4-10]()

## KDE CI Configuration

The KDE CI system is configured through the `.kde-ci.yml` file, which defines dependencies and testing requirements for the Ghostwriter application within the KDE ecosystem.

### Dependencies

The KDE CI configuration specifies the following framework dependencies:
- `extra-cmake-modules` (latest KF6 version)
- `sonnet` (latest KF6 version)
- `kcoreaddons` (latest KF6 version)
- `kxmlgui` (latest KF6 version)
- `kconfigwidgets` (latest KF6 version)

These dependencies are required for building Ghostwriter with KDE Frameworks 6 integration.

### Testing Requirements

The KDE CI configuration requires passing tests on:
- Linux
- FreeBSD
- Windows

This ensures cross-platform compatibility across all major supported operating systems.

```mermaid
flowchart LR
    subgraph "KDE CI Dependencies"
        CMake["extra-cmake-modules"]
        Sonnet["sonnet"]
        KCoreAddons["kcoreaddons"]
        KXmlGui["kxmlgui"]
        KConfigWidgets["kconfigwidgets"]
    end

    subgraph "Testing Platforms"
        Linux["Linux"]
        FreeBSD["FreeBSD"]
        Windows["Windows"]
    end

    KDE_CI["KDE CI System"] --> CMake & Sonnet & KCoreAddons & KXmlGui & KConfigWidgets
    KDE_CI --> Linux & FreeBSD & Windows
```

Sources: [.kde-ci.yml:4-14]()

## CI License Compliance

All CI configuration files in the Ghostwriter repository include a SPDX license identifier at the top, indicating they are released under a permissive license:

- GitHub Actions: GPL-3.0-or-later
- GitLab CI and KDE CI: CC0-1.0 (Creative Commons Zero)

This ensures legal compliance and enables reuse of CI configurations.

Sources: [.github/workflows/main.yml:1-3](), [.gitlab-ci.yml:1-2](), [.kde-ci.yml:1-2](), [LICENSES/CC0-1.0.txt]()

## Integration with Application Code

The CI systems interact with various components of the Ghostwriter application, particularly when testing internationalization and theme functionality.

### Internationalization Testing

CI builds verify that the application's translation system works correctly, testing the `LocaleDialog` and related components to ensure language files are properly loaded.

Sources: [src/settings/localedialog.cpp]()

### Theme System Testing

CI builds also test the theme system, verifying that theme files can be properly loaded, edited, and saved across different platforms.

Sources: [src/theme/themeeditordialog.cpp]()

## CI Workflow Summary

```mermaid
sequenceDiagram
    actor Developer
    participant Repo as "Repository"
    participant GH as "GitHub Actions"
    participant GL as "GitLab CI"
    participant KDE as "KDE CI"
    participant Build as "Build Systems"
    
    Developer->>Repo: Push code changes
    Repo->>GH: Trigger workflow
    Repo->>GL: Trigger pipeline
    Repo->>KDE: Trigger builds
    
    GH->>Build: Run Ubuntu Qt5 build
    GL->>Build: Run Linux/FreeBSD/Windows Qt6 builds
    KDE->>Build: Run KDE framework integration tests
    
    Build-->>GH: Return build status
    Build-->>GL: Return build status
    Build-->>KDE: Return build status
    
    GH-->>Developer: Notify of results
    GL-->>Developer: Notify of results
    KDE-->>Developer: Notify of results
```

Sources: [.github/workflows/main.yml](), [.gitlab-ci.yml](), [.kde-ci.yml]()

## Cross-Platform Testing Strategy

Ghostwriter's CI systems work together to ensure comprehensive testing across multiple platforms and configurations:

| CI System | Primary Focus | Build Systems | Qt Version |
|-----------|---------------|---------------|------------|
| GitHub Actions | Ubuntu Linux | qmake | Qt5 |
| GitLab CI | Linux, FreeBSD, Windows | CMake | Qt6, Qt6-next |
| KDE CI | KDE Framework integration | CMake | KF6 |

This multi-layered approach ensures that Ghostwriter maintains compatibility with both older Qt5 systems and newer Qt6/KF6 environments, providing a smooth transition path as the application evolves.

Sources: [.github/workflows/main.yml](), [.gitlab-ci.yml](), [.kde-ci.yml]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .release-it.json
- CONTRIBUTING.md
- README.md

</details>



This document outlines the automated release process for ghostwriter, detailing how versions are managed, how releases are created and published, and how the codebase is updated during a release. For information about the continuous integration workflows, see [Continuous Integration](#5.2).

## Overview

ghostwriter uses an automated release process powered by the `release-it` tool to streamline version management, file updates, and release publishing. This system ensures consistent versioning across all project files and simplifies the creation of GitHub releases. Additionally, ghostwriter is part of the KDE Gears release cycle, which provides distribution through official KDE channels.

### Release Workflow

The release process follows these high-level steps:

```mermaid
flowchart TD
    A["Decision to create new release"] --> B["Run release-it tool"]
    B --> C["Version numbers automatically updated"]
    C --> D["Git commit, tag, and push"]
    D --> E["Generate release notes"]
    E --> F["Create GitHub draft release"]
    F --> G["Review and publish release"]
    G --> H["KDE Gears distribution"]
```

Sources: [.release-it.json]()

## Version Management System

The `release-it` tool is configured through a JSON file that defines which files need to be updated during a release and how version numbers should be formatted.

```mermaid
flowchart LR
    A["release-it tool"] --> B["Version Update Process"]
    B --> C1["ghostwriter.pro\nVERSION = x.y.z"]
    B --> C2["resources/linux/ghostwriter.appdata.xml\nrelease version attribute"]
    B --> C3["resources/linux/ghostwriter.1\nman page date"]
    B --> C4["ghostwriter.spec\nappver and changelog_date"]
    B --> C5["debian/changelog\nversion and date"]
    B --> C6["appveyor.yml\nversion and appver"]
    B --> C7["CHANGELOG.md\nversion and date"]
```

Sources: [.release-it.json:36-86]()

### Files Updated During Release

The following table shows the specific files and patterns that are automatically updated:

| File | Update Pattern | Description |
|------|---------------|-------------|
| `ghostwriter.pro` | `VERSION = x.y.z` | Main project version number |
| `resources/linux/ghostwriter.appdata.xml` | `<release version="x.y.z" date="YYYY-MM-DD" type="stable"/>` | Linux AppStream metadata |
| `resources/linux/ghostwriter.1` | Date in man page header | Man page documentation |
| `ghostwriter.spec` | `%global appver x.y.z` | RPM package specification |
| `debian/changelog` | Version and timestamp | Debian package changelog |
| `appveyor.yml` | `version: x.y.z` and `appver: x.y.z` | CI configuration |
| `CHANGELOG.md` | `[x.y.z] - YYYY-MM-DD` | User-facing changelog |

Sources: [.release-it.json:36-86]()

## Git Operations

The release process integrates with Git to manage version control:

1. Changes to version numbers are committed with the message "Version bump to ${version}"
2. A Git tag is created with the annotation "Release ${version}"
3. Changes and tags are pushed to the repository with `--follow-tags`

Key requirements:
- The process doesn't require a clean working directory
- Upstream remote must be configured
- Process runs on the master branch

Sources: [.release-it.json:3-20]()

## GitHub Release Creation

After Git operations are complete, a GitHub release is created:

```mermaid
flowchart TD
    A["Git tag created"] --> B["releaseNotes.py script executed"]
    B --> C["Draft GitHub release created"]
    C -->|"Name: ghostwriter ${version}"| D["Manual review"]
    D --> E["Publish release"]
    
    subgraph "GitHub Release Configuration"
        C --> F["Release notes from script"]
        C --> G["COPYING file attached"]
        C --> H["Draft status"]
    end
```

The GitHub release is configured with:
- Release name: "ghostwriter ${version}"
- Release notes generated by `./releaseNotes.py ${version}`
- Initial draft status (requires manual publishing)
- COPYING file attached as an asset

Sources: [.release-it.json:21-34]()

## KDE Gears Integration

Ghostwriter versions 2.2.0 and above are provided with KDE Gears releases, making the application available through standard Linux distribution repositories:

```mermaid
flowchart LR
    A["Ghostwriter Release"] --> B["KDE Gears Release"]
    B --> C1["Debian/Ubuntu\napt install ghostwriter"]
    B --> C2["Fedora\ndnf install ghostwriter"]
    B --> C3["Other Linux Distributions"]
    B --> C4["Windows Installer\nKDE binary factory"]
    B --> C5["MacOS Installer\n(planned)"]
```

Sources: [README.md:15-45]()

## Platform-Specific Release Considerations

### Windows
- Installers are provided through the KDE binary factory
- Nightly builds are available for testing

### Linux
- Distributed through KDE Gears releases
- Available via standard package managers (apt, dnf)
- Legacy versions (2.1.6 and earlier) available in developer's personal repositories

### MacOS
- Installers planned for future releases via KDE binary factory
- Currently requires building from source

Sources: [README.md:15-45](), [CONTRIBUTING.md:92-98]()

## Running a Release

To execute a release:

1. Ensure you have appropriate repository permissions
2. Install the `release-it` tool
3. Configure the `GITHUB_TOKEN` environment variable
4. Run `release-it` and follow the interactive prompts
5. Review the draft GitHub release
6. Publish the release when ready

## Post-Release Activities

After publishing a release:

1. Verify the new version is correctly tagged in the repository
2. Confirm the GitHub release is publicly visible
3. Check that CI builds complete successfully
4. Monitor for any immediate issues reported by users
5. Update documentation as needed

## Troubleshooting

Common release process issues:

- Missing GitHub token: Ensure `GITHUB_TOKEN` is set with appropriate permissions
- Git repository issues: Verify you're on the master branch with proper upstream configuration
- Version update failures: Check that no files have been moved or renamed from those configured in `.release-it.json`

---

# Page: Contributing to ghostwriter

# Contributing to ghostwriter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- src/documentmanager.cpp
- src/documentmanager.h
- src/mainwindow.cpp
- src/outlinewidget.h

</details>



This page provides comprehensive guidelines for contributing to ghostwriter, a distraction-free Markdown editor. Whether you want to report bugs, submit code changes, help with translations, or improve documentation, this guide will help you get started.

For information about the application's architecture and components, see [Core Architecture](#2).

## Bug Reports

Found a bug? Please report it on the GitHub issue tracker using the provided template, which requires:

- Description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- Operating system and ghostwriter version
- Screenshots (if applicable)

**Warning:** Failing to provide the requested information will result in your bug report being automatically closed.

Sources: [CONTRIBUTING.md:7-10]()

## Contribution Workflow

The following diagram illustrates the process for contributing code to ghostwriter:

```mermaid
flowchart TD
    A["Identify Bug/Feature"] --> B["Submit Issue on GitHub"]
    B --> C["Discuss Implementation"]
    C --> D["Code Your Changes"]
    D --> E["Follow KDE Coding Style"]
    E --> F["Test Your Changes"]
    F --> G["Squash Commits"]
    G --> H["Submit Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J --> K["Testing by Volunteers"]
    K --> L["PR Approval (2+ testers)"]
    L --> M["Merge into Master"]
```

### Step-by-Step Process

1. **Submit an Issue**: Before writing any code, create an issue on the GitHub issue tracker to discuss your feature or bug fix.
2. **Code Your Changes**: After discussion, implement your solution following the KDE Frameworks coding style.
3. **Submit a Pull Request**: Create a PR against the master branch. **Important**: Squash your commits before submission!
4. **Review Process**: Wait for code review and at least two volunteer testers.
5. **Iterate**: Update your code based on feedback.
6. **Merge**: Once approved by at least two volunteer testers, your PR will be merged.

Sources: [CONTRIBUTING.md:13-22]()

## Code Style Guidelines

ghostwriter follows the KDE Frameworks coding style. Key points include:

- Use camelCase for variable and function names
- Class names start with capital letters
- Indent with 4 spaces, not tabs
- Properly parenthesize complex conditions
- Place literals on the left side of comparison operators

```cpp
// Wrong
if (variable == 1);

// Correct - prevents accidental assignment
if (1 == variable);
```

Sources: [CONTRIBUTING.md:37-65]()

## Code Review Contributions

When reviewing pull requests, look for:

- Adherence to KDE coding style
- Code readability with comments for non-obvious code
- Error handling and "pessimistic" programming approach
- Proper parenthesization in conditions
- Literals on the left side of equality checks

Sources: [CONTRIBUTING.md:24-65]()

## Testing Contributions

To test pull requests:

1. Volunteer to test a PR in the GitHub comments
2. Build the PR on your platform
3. Test the feature/fix and try to break it
4. Provide detailed feedback on test results
5. Continue testing until you're confident the code works
6. Approve the PR with a comment

Sources: [CONTRIBUTING.md:67-78]()

## CodeBase Architecture Overview

Understanding ghostwriter's architecture helps you contribute more effectively. The following diagram shows the main components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        MainWindow["MainWindow"] --> DocumentManager["DocumentManager"]
        MainWindow --> MarkdownEditor["MarkdownEditor"]
        MainWindow --> HtmlPreview["HtmlPreview"]
        MainWindow --> Sidebar["Sidebar"]
        MainWindow --> AppSettings["AppSettings"]
        
        DocumentManager --> MarkdownDocument["MarkdownDocument"]
        MarkdownEditor --> SpellCheckDecorator["SpellCheckDecorator"]
        MarkdownEditor --> MarkdownHighlighter["MarkdownHighlighter"]
        MarkdownEditor --> FindReplace["FindReplace"]
        
        Sidebar --> OutlineWidget["OutlineWidget"]
        Sidebar --> Statistics["StatisticsWidgets"]
        Sidebar --> CheatSheet["CheatSheetWidget"]
    end
    
    subgraph "Supporting Systems"
        ThemeSystem["Theme System"] --> ThemeRepository["ThemeRepository"]
        ThemeSystem --> StylesheetBuilder["StylesheetBuilder"]
        
        ExportSystem["Export System"] --> ExportDialog["ExportDialog"]
        ExportSystem --> Exporters["Markdown Processors"]
    end
    
    MainWindow --> ThemeSystem
    MainWindow --> ExportSystem
```

Sources: [src/mainwindow.cpp:75-850](), [src/documentmanager.h:18-233](), [src/outlinewidget.h:16-55]()

## Contribution Entry Points

This diagram shows where different types of contributions typically interface with the codebase:

```mermaid
flowchart LR
    subgraph "Contribution Types"
        BugFixes["Bug Fixes"]
        Features["New Features"]
        Translations["Translations"]
        Documentation["Documentation"]
        Testing["Testing"]
        BuildSystem["Build System"]
    end
    
    subgraph "Code Components"
        MainWindow["MainWindow"]
        DocManager["DocumentManager"]
        Editor["MarkdownEditor"]
        Preview["HtmlPreview"]
        TransFiles["Translation Files"]
        CMakeFiles["CMake Files"]
        Wiki["Wiki Pages"]
    end
    
    BugFixes --> MainWindow
    BugFixes --> DocManager
    BugFixes --> Editor
    BugFixes --> Preview
    
    Features --> MainWindow
    Features --> DocManager
    Features --> Editor
    
    Translations --> TransFiles
    Documentation --> Wiki
    BuildSystem --> CMakeFiles
    Testing --> MainWindow
```

Sources: [src/mainwindow.cpp:75-850](), [src/documentmanager.cpp:172-986]()

## Translation Contributions

You can translate ghostwriter using Qt Linguist:

1. Open the `.ts` files in the `translations/` directory
2. Translate the strings
3. Submit a pull request with your translation changes

Sources: [CONTRIBUTING.md:80-82]()

## Building From Source

Before contributing code, you'll need to build ghostwriter from source:

### Linux

```bash
$ cd ghostwriter
$ mkdir build
$ cd build
$ cmake ..
$ make
```

### Windows

Windows builds require Visual Studio. See the README for detailed instructions.

Sources: [README.md:77-85](), [README.md:53-61]()

## Key Files and Directories

| Directory/File | Description |
|----------------|-------------|
| `src/mainwindow.cpp` | Main application window and central control point |
| `src/documentmanager.cpp` | Handles document loading, saving, and management |
| `src/editor/` | Editor components including syntax highlighting |
| `src/theme/` | Theme system and styling |
| `src/export/` | Export functionality for different formats |
| `translations/` | Translation files for localization |

Sources: [src/mainwindow.cpp:1-12](), [src/documentmanager.cpp:1-12](), [src/outlinewidget.h:1-12]()

## Documentation Contributions

Found a workaround for a common issue? Have useful tips? Document your insights on the project's wiki.

Sources: [CONTRIBUTING.md:86-87]()

## Technical Support

Knowledgeable about Linux or building for MacOS? Your answering of user questions and troubleshooting in the GitHub issue tracker would be appreciated.

Sources: [CONTRIBUTING.md:89-91]()

## Automated Builds

The project uses continuous integration for Windows and Linux builds. Sadly, automated builds for MacOS have not been implemented. If you have experience with MacOS, please consider creating automated builds that provide an installer for the application.

Additionally, help with improving the Windows installer creation would be welcomed.

Sources: [CONTRIBUTING.md:93-99]()

By following these guidelines, you can make meaningful contributions to ghostwriter and help improve this distraction-free Markdown editor for users worldwide.