<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- TS/docs/script_reference.html
- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot
- platform/osx/Info.plist
- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/lobster_impl.cpp
- src/main.cpp
- src/script_interface.h
- src/selection.h
- src/system.h
- src/text.h
- src/treesheets_impl.h
- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the TreeSheets project. It serves as a technical reference for engineers to map conceptual logic to specific code entities.

## 1. Core Data Structures

The fundamental hierarchy of a TreeSheets document is composed of recursive `Cell` and `Grid` objects.

### Cell
The `Cell` is the primary unit of data. It can contain text, an image, and/or a nested `Grid`.
*   **Implementation**: Defined in `src/cell.h` [src/cell.h:22]().
*   **Key Members**:
    *   `text`: A `Text` object holding the cell's string content and styling [src/cell.h:34]().
    *   `grid`: A pointer to a child `Grid` object, or `nullptr` if the cell is a leaf [src/cell.h:35]().
    *   `celltype`: Defines the evaluation behavior (e.g., `CT_DATA`, `CT_CODE`, `CT_VARD`) [src/cell.h:33]().
*   **Methods**:
    *   `Layout()`: Calculates the size required to render the cell and its contents [src/cell.h:88-133]().
    *   `Render()`: Draws the cell, its background, and its header onto the device context [src/cell.h:135-182]().

### Grid
A `Grid` is a 2D array of `Cell` pointers.
*   **Implementation**: Defined in `src/grid.h` [src/grid.h:1]().
*   **Key Members**:
    *   `cells`: A vector of `unique_ptr<Cell>` representing the 2D grid in row-major order [src/grid.h:5]().
    *   `xs`, `ys`: The horizontal and vertical dimensions of the grid [src/grid.h:9-10]().
    *   `colwidths`: A vector storing the calculated width for each column [src/grid.h:7]().
*   **Methods**:
    *   `C(x, y)`: A helper function to access a cell at specific coordinates [src/grid.h:20-28]().
    *   `Layout()`: Handles recursive size calculation for the grid and its children [src/grid.h:118-162]().

### Selection
Represents the user's current focus, which can range from a single cursor position in text to a sub-rectangle of cells across a grid.
*   **Implementation**: Defined in `src/selection.h` [src/selection.h:1-11]().
*   **Logic**: A selection tracks the target `Grid`, the coordinates `x, y`, and the dimensions `xs, ys`. It also tracks text cursor positions (`cursor`, `cursorend`) for fine-grained editing [src/selection.h:13-14]().

**Data Model Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document"]
        Table["Grid/Table"]
        Item["Cell/Item"]
    end

    subgraph "Code Entity Space"
        Document["struct Document"]
        Grid["struct Grid"]
        Cell["struct Cell"]
        Text["struct Text"]
    end

    Doc --> Document
    Table --> Grid
    Item --> Cell

    Document -- "root" --> Cell
    Cell -- "grid" --> Grid
    Grid -- "cells" --> Cell
    Cell -- "text" --> Text
```
Sources: [src/cell.h:22-43](), [src/grid.h:1-18](), [src/document.h:11-35](), [src/text.h:1-9](), [src/selection.h:1-14]()

---

## 2. System and Lifecycle

### System
A global singleton that manages application-wide state, configuration, and shared resources like the image list and the formula evaluator.
*   **Implementation**: `struct System` in `src/system.h` [src/system.h:1]().
*   **Responsibilities**:
    *   `cfg`: Interface for `wxConfigBase` to persist user preferences [src/system.h:13]().
    *   `imagelist`: Global repository of all `Image` objects used across all open documents to ensure deduplication via hashing [src/system.h:18]().
    *   `evaluator`: The engine responsible for processing formula cells [src/system.h:15]().

### TSFrame
The main window of the application, inheriting from `wxFrame`. It manages the `wxAuiNotebook` (tabs) and the menu system.
*   **Implementation**: Referenced as `sys->frame` [src/system.h:2]().
*   **Key Functions**:
    *   `NewTabDoc()`: Creates a new document and associated canvas [src/system.h:118-122]().

### TSCanvas
The drawing surface where a `Document` is rendered. It handles mouse and keyboard events and translates them into document actions.
*   **Implementation**: Referenced as a member in `Document` [src/document.h:12]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "UI Layer"
        TSFrame["TSFrame (Main Window)"]
        TSCanvas["TSCanvas (Drawing Area)"]
    end

    subgraph "Logic Layer"
        System["System (Global State)"]
        Document["Document (Active File)"]
    end

    TSFrame -- "contains" --> TSCanvas
    TSCanvas -- "references" --> Document
    Document -- "uses" --> System
    System -- "manages" --> TSFrame
```
Sources: [src/system.h:1-65](), [src/document.h:11-35](), [src/system.h:118-122]()

---

## 3. Specialized Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TSFF** | "TreeSheets File Format". The 4-byte magic header for `.cts` files. | [src/document.h:168]() |
| **RelSize** | "Relative Size". An integer representing font size relative to the default. | [src/text.h:5](), [src/text.h:88-91]() |
| **Tiny** | A rendering state where a cell is too small to display text, rendered as a line or line segment. | [src/cell.h:39](), [src/grid.h:118-122]() |
| **StyleBits** | A bitmask representing text formatting (Bold=1, Italic=2, Fixed=4, Underline=8, Strikethrough=16). | [src/main.cpp:268-273]() |
| **Folded** | A state where a Grid is hidden, and its parent cell displays a "fold" icon. | [src/grid.h:18](), [src/text.h:16]() |
| **Evaluation Type** | The role of a cell in the calculation engine (Data, Code, Variable Assign, etc.). | [src/cell.h:9]() |
| **DS_...** | "Draw Style". Enum for cell visual representation (DS_GRID, DS_BLOBSHIER, DS_BLOBLINE). | [src/cell.h:14]() |
| **TS_VERSION** | The current internal file format version number (currently 25). | [src/main.cpp:3](), [src/document.h:169]() |

Sources: [src/main.cpp:3](), [src/main.cpp:268-273](), [src/cell.h:9-14](), [src/text.h:5-16](), [src/grid.h:18](), [src/document.h:168-169]()

---

## 4. Scripting and Automation

### Lobster Integration
TreeSheets embeds the Lobster programming language to allow users to programmatically manipulate documents.
*   **ScriptInterface**: An abstract interface defining the operations a script can perform on the codebase [src/script_interface.h]().
*   **TreeSheetsScriptImpl**: The concrete implementation of `ScriptInterface` that maps Lobster calls to internal `Document` and `Cell` mutations [src/treesheets_impl.h:1-210]().

**Scripting Data Flow**
```mermaid
graph TD
    subgraph "Lobster VM Space"
        LScript["User Script (.lobster)"]
        LBuiltins["Native Functions (lobster_impl.cpp)"]
    end

    subgraph "Bridge Entity"
        TSImpl["struct TreeSheetsScriptImpl"]
    end

    subgraph "Core Entity Space"
        Doc["struct Document"]
        CurrentCell["Cell* current"]
    end

    LScript --> LBuiltins
    LBuiltins -- "calls si->" --> TSImpl
    TSImpl -- "mutates" --> Doc
    TSImpl -- "navigates" --> CurrentCell
```
Sources: [src/treesheets_impl.h:1-12](), [src/treesheets_impl.h:107-123](), [src/lobster_impl.cpp:13-197]()

---

## 5. Build and Distribution Terms

*   **A_... Enums**: Action IDs used for menu items and command dispatching (e.g., `A_SAVEALL`, `A_ZOOMIN`). [src/main.cpp:41-265]().
*   **Zlib Compression**: The method used to compress the `Grid` data within the `.cts` binary format. [src/document.h:188]().
*   **Portable Mode**: A state where configuration is read from `TreeSheets.ini` in the working directory rather than system-wide config. [src/system.h:65-67]().
*   **Gettext / .pot**: The system used for internationalization. The `.pot` template file contains all translatable strings. [TS/translations/ts.pot:1-19]()
*   **Stdafx.h**: The precompiled header containing core dependencies (wxWidgets, STL). [src/stdafx.h:1-90]().
*   **CI/CD Build Matrix**: Automated builds for Windows (x64/ARM64), Linux (x64/ARM64), and macOS Universal via GitHub Actions. [.github/workflows/build.yml:12-169]().
*   **FetchContent**: The CMake mechanism used to pull and build dependencies like `wxWidgets 3.3.3` and `Lobster v2026.4`. [CMakeLists.txt:71-86]().

Sources: [src/main.cpp:41-265](), [src/document.h:188](), [src/system.h:65-67](), [TS/translations/ts.pot:1-19](), [src/stdafx.h:1-90](), [.github/workflows/build.yml:12-169](), [CMakeLists.txt:71-86]()