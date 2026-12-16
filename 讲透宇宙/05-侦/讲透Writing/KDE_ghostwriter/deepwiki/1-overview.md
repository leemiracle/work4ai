<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 1 Overview · fetched 2026-11-12 -->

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

