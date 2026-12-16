<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 7 Presentation Layer · fetched 2026-11-16 -->

# Presentation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/presentation/CodeEditorItem.cpp](src/presentation/CodeEditorItem.cpp)
- [src/presentation/CodeEditorItem.h](src/presentation/CodeEditorItem.h)
- [src/presentation/MarkdownRenderer.cpp](src/presentation/MarkdownRenderer.cpp)
- [src/presentation/MarkdownRenderer.h](src/presentation/MarkdownRenderer.h)
- [src/ui/qml/ReArk/CodeView.qml](src/ui/qml/ReArk/CodeView.qml)
- [src/ui/qml/ReArk/FileTreeIcon.qml](src/ui/qml/ReArk/FileTreeIcon.qml)
- [src/ui/qml/ReArk/HexView.qml](src/ui/qml/ReArk/HexView.qml)
- [src/ui/qml/ReArk/MarkdownMessage.qml](src/ui/qml/ReArk/MarkdownMessage.qml)
- [src/ui/qml/ReArk/StatusBar.qml](src/ui/qml/ReArk/StatusBar.qml)

</details>



The Presentation Layer in ReArk provides a suite of high-performance UI components and utilities for visualizing complex data types encountered during HarmonyOS reverse engineering. This layer bridges the gap between raw data (Markdown, source code, binary buffers) and the user interface through custom C++ `QQuickItem` implementations and specialized QML wrappers.

### System Overview

The presentation subsystem is divided into three primary functional areas:
1.  **Markdown Rendering**: An asynchronous pipeline for transforming LLM responses and documentation into rich QML layouts.
2.  **Code Visualization**: A syntax-highlighted editor supporting large files and Tree-sitter integration for ArkTS/TypeScript.
3.  **Binary Inspection**: A specialized hex viewer for analyzing raw HAP/ABC content.

#### Code Entity to UI Mapping
The following diagram illustrates how specific C++ classes and QML components collaborate to render different content types, bridging the natural language/presentation space to concrete code entities.

**Content Presentation Mapping**
```mermaid
graph TD
    subgraph "Presentation Layer"
        MarkdownRenderer["MarkdownRenderer"] -->|"renderBlocksAsync"| MarkdownMessage["MarkdownMessage.qml"]
        CodeEditorItem["CodeEditorItem"] -->|"QQuickPaintedItem"| CodeView["CodeView.qml"]
        HexViewerItem["HexViewerItem"] -->|"QQuickPaintedItem"| HexView["HexView.qml"]
    end

    subgraph "Code Entities"
        MarkdownMessage -->|"Loader"| MarkdownCodeBlock["MarkdownCodeBlock.qml"]
        MarkdownMessage -->|"Loader"| MarkdownTableBlock["MarkdownTableBlock.qml"]
        CodeEditorItem -->|"uses"| CodeLineHighlighter["CodeLineHighlighter"]
        CodeEditorItem -->|"uses"| SyntaxThemeProvider["SyntaxThemeProvider"]
    end

    subgraph "External Integration"
        MarkdownRenderer -.->|"Optional"| CmarkGfm["cmark-gfm"]
        CodeEditorItem -.->|"Optional"| TreeSitter["tree-sitter"]
    end
```
Sources: [src/presentation/MarkdownRenderer.h:9-27](), [src/ui/qml/ReArk/MarkdownMessage.qml:126-137](), [src/ui/qml/ReArk/CodeView.qml:208-217](), [src/ui/qml/ReArk/HexView.qml:150-158]()

---

### Markdown Rendering System

The Markdown system is primarily used by the [AI Agent (Smart Analysis)](#3) to display streaming chat responses. It utilizes `MarkdownRenderer` to parse text into a structured `QVariantList` of blocks (HTML, code, or tables) to avoid the performance bottlenecks of rendering massive single-block `RichText` documents.

*   **Asynchronous Processing**: Uses `renderBlocksAsync` to perform parsing in background threads via `QtConcurrent`, preventing UI freezes during long LLM streams [src/presentation/MarkdownRenderer.cpp:12-16]().
*   **Block-Based Rendering**: `MarkdownMessage.qml` uses a `Repeater` to load specialized delegates for each block type, such as `MarkdownCodeBlock` and `MarkdownTableBlock` [src/ui/qml/ReArk/MarkdownMessage.qml:123-137]().
*   **Performance Optimization**: Implements an LRU cache (`kMaxCacheEntries = 96`) to store rendered block structures for frequently accessed content [src/presentation/MarkdownRenderer.cpp:166-168]().

For details, see [Markdown Rendering System](#7.1).

Sources: [src/presentation/MarkdownRenderer.h:15-27](), [src/ui/qml/ReArk/MarkdownMessage.qml:38-48]()

---

### Code Editor and Syntax Highlighting

ReArk features a custom `CodeEditorItem` (derived from `QQuickPaintedItem`) designed for the high-performance display of decompiled ArkTS and JavaScript source code. Unlike standard QML `TextEdit`, it is optimized for files exceeding 30,000 lines [src/presentation/CodeEditorItem.cpp:43-44]().

*   **Syntax Engines**: Supports basic regex-based highlighting and advanced `tree-sitter` integration for JavaScript and TypeScript/ArkTS [src/presentation/CodeEditorItem.cpp:26-31]().
*   **Search and Navigation**: Provides integrated search with support for Case Sensitivity, Whole Word, and Regular Expressions, managed via `updateSearch` and `moveSearchResult` [src/ui/qml/ReArk/CodeView.qml:74-95]().
*   **Theme Integration**: The `SyntaxThemeProvider` provides color schemes (e.g., "GitHub Dark") that adapt to the application's global theme state [src/ui/qml/ReArk/CodeView.qml:12-24]().

For details, see [Code Editor and Syntax Highlighting](#7.2).

Sources: [src/presentation/CodeEditorItem.h:17-36](), [src/ui/qml/ReArk/CodeView.qml:208-217]()

---

### Hex Viewer

For binary analysis of HAP resources and ABC files, ReArk provides a `HexView.qml` component powered by the `HexViewerItem` C++ backend.

*   **Layout**: Displays data in a standard three-column format: Offset/Address, Hexadecimal bytes (16 per row), and ASCII representation [src/ui/qml/ReArk/HexView.qml:104-138]().
*   **Data Handling**: Efficiently handles large binary buffers by only rendering the visible region of the file [src/ui/qml/ReArk/HexView.qml:150-158]().
*   **Metadata**: Displays file path, data kind, and total byte size in a dedicated header panel [src/ui/qml/ReArk/HexView.qml:44-68]().

**Hex View UI Components**
| Component | Responsibility |
| :--- | :--- |
| `HexView.qml` | Main container, header, and scroll management [src/ui/qml/ReArk/HexView.qml:7-9]() |
| `HexViewerItem` | C++ item responsible for painting the hex/ASCII grid [src/ui/qml/ReArk/HexView.qml:150-151]() |
| `hexModel` | Provides the raw byte data and metadata (size, path) [src/ui/qml/ReArk/HexView.qml:10]() |

Sources: [src/ui/qml/ReArk/HexView.qml:1-171]()

---

### Shared Presentation Utilities

The layer also includes minor UI utilities used across various workspaces:
*   **FileTreeIcon**: A logic-heavy QML component that determines icons and colors based on file extensions (e.g., `.ets`, `.abc`, `.json`) and specific HarmonyOS package nodes like "Package signature" [src/ui/qml/ReArk/FileTreeIcon.qml:12-44]().
*   **StatusBar**: Provides global context including the currently active file path and application version [src/ui/qml/ReArk/StatusBar.qml:28-40]().

Sources: [src/ui/qml/ReArk/FileTreeIcon.qml:1-108](), [src/ui/qml/ReArk/StatusBar.qml:1-42]()

---

