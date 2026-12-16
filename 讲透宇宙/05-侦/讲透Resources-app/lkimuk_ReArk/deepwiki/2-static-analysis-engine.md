<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 2 Static Analysis Engine · fetched 2026-11-16 -->

# Static Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/DecompilerController.cpp](src/controller/DecompilerController.cpp)
- [src/controller/DecompilerController.h](src/controller/DecompilerController.h)
- [src/core/HyleDecompiler.cpp](src/core/HyleDecompiler.cpp)
- [src/core/HyleDecompiler.h](src/core/HyleDecompiler.h)
- [src/ui/qml/main.qml](src/ui/qml/main.qml)

</details>



The **Static Analysis Engine** is the core subsystem of ReArk responsible for parsing, decompiling, and extracting intelligence from HarmonyOS application packages (`.hap`, `.app`) and Ark Bytecode (`.abc`) files. It provides the foundation for both the interactive UI workspace and the automated AI agent analysis.

The engine is built around three primary components:
1.  **HyleDecompiler**: The low-level interface to the `hyle` library for heavy-duty parsing and extraction [src/core/HyleDecompiler.h:20-53]().
2.  **ABC Evidence System**: A specialized pipeline for recovering strings, cross-references, and literal arrays from bytecode [src/core/HyleDecompiler.h:152-228]().
3.  **DecompilerController**: The central orchestrator that manages the lifecycle of analysis sessions and bridges the backend to the QML presentation layer [src/controller/DecompilerController.h:22-85]().

### Analysis Pipeline Overview

The static analysis flow begins when a user opens a file via `DecompilerController::decompileFile`. The engine determines the package type, initializes a session, and builds a hierarchical view of the application's structure.

```mermaid
graph TD
    subgraph "Natural Language Space (User/UI)"
        UI["main.qml / MainWorkspace.qml"]
        UI -- "decompileFile(filePath)" --> DC["DecompilerController"]
        UI -- "requestAbcXrefs(query, kind)" --> DC
    end

    subgraph "Code Entity Space (Static Engine)"
        DC -- "openFile()" --> HD["HyleDecompiler::openFile()"]
        DC -- "findAbcXrefs()" --> HD["HyleDecompiler::findAbcXrefs()"]
        HD -- "SessionContext" --> HyleLib["hyle library (Native)"]
        
        DC -- "populates" --> STM["SourceTreeModel"]
        DC -- "populates" --> TBM["OpenFileTabsModel"]
    end

    subgraph "Evidence Space"
        HD -- "Literal Arrays" --> ABC_E["readAbcLiteralEvidence()"]
        HD -- "Strings/Xrefs" --> ABC_E["searchAbcStrings() / findAbcXrefEvidence()"]
    end

    DC -- "AgentSnapshot" --> AI["rearkAgentController"]
```
Sources: [src/ui/qml/main.qml:8-50](), [src/controller/DecompilerController.h:22-85](), [src/core/HyleDecompiler.h:125-228]()

---

### Core Components

#### HyleDecompiler: Package Parsing and Decompilation
The `HyleDecompiler` acts as a C++ wrapper for the `hyle` library. It handles the extraction of source code from `.abc` files, processes application resources (such as icons and JSON configurations), and manages the `SessionContext` which tracks temporary files and thread-safe execution states [src/core/HyleDecompiler.h:30-43]().

*   **Package Parsing**: Supports recursive parsing of `.app` bundles into individual `.hap` modules via `openFile`.
*   **Disassembly**: Provides raw Ark Bytecode disassembly for `.abc` files through `disassembleSourceFileText`.
*   **Resource Handling**: Extracts and composites layered icons for HarmonyOS NEXT applications.

For details, see [HyleDecompiler: Package Parsing and Decompilation](#2.1).

Sources: [src/core/HyleDecompiler.h:20-53](), [src/core/HyleDecompiler.cpp:87-111]()

#### ABC Evidence: Cross-References, Strings, and Literals
Beyond simple decompilation, the engine includes an "Evidence" system designed for deep forensics. This system searches the Ark Bytecode for hidden constants, literal arrays, and function call patterns that are often crucial for understanding obfuscated logic or CTF challenges [src/core/HyleDecompiler.h:152-228]().

*   **Xref Tracking**: Finding where specific methods or strings are used via `findAbcXrefs` and `findAbcXrefEvidence` [src/core/HyleDecompiler.h:203-219]().
*   **Literal Analysis**: Recovering static data structures and arrays via `readAbcLiteralEvidence` [src/core/HyleDecompiler.h:152-158]().
*   **Flow Analysis**: Mapping argument flows to specific API calls via `findAbcCallArgumentFlowEvidence` [src/core/HyleDecompiler.h:220-228]().

For details, see [ABC Evidence: Cross-References, Strings, and Literals](#2.2).

Sources: [src/core/HyleDecompiler.h:152-228](), [src/controller/DecompilerController.cpp:152-185]()

#### DecompilerController: UI Integration and Background Loading
The `DecompilerController` manages the asynchronous nature of static analysis. It ensures that large packages are loaded in the background without freezing the UI, maintains the `SourceTreeModel` for file navigation, and generates `AgentSnapshot` objects to give the AI Agent context about the current project [src/controller/DecompilerController.h:24-85]().

*   **Background Loading**: Uses a priority queue and `QFutureWatcher` to pre-load source files in batches [src/controller/DecompilerController.cpp:28-31]().
*   **Navigation**: Handles the logic for "Quick Open" and jumping between cross-references in the code via `navigateToAbcXref` [src/controller/DecompilerController.h:124-137]().
*   **State Management**: Tracks which files are open in tabs and which content mode (Text, Hex, or Disassembly) is active.

For details, see [DecompilerController: UI Integration and Background Loading](#2.3).

Sources: [src/controller/DecompilerController.h:55-139](), [src/controller/DecompilerController.cpp:28-31]()

---

### Data Models and UI Bridge

The engine exposes its findings through several specialized models that the QML layer consumes to render the workspace.

| Model Class | Role | Code Reference |
| :--- | :--- | :--- |
| `SourceTreeModel` | Hierarchical view of the HAP/APP file structure. | [src/model/SourceTreeModel.h]() |
| `OpenFileTabsModel` | Manages the list of currently open files and their states. | [src/model/OpenFileTabsModel.h]() |
| `HexDocumentModel` | Provides a memory-efficient way to view large binary files. | [src/model/HexDocumentModel.h]() |

```mermaid
classDiagram
    class DecompilerController {
        +SourceTreeModel* treeModel
        +OpenFileTabsModel* tabsModel
        +HexDocumentModel* hexModel
        +decompileFile(QString filePath)
        +requestAbcXrefs(QString query, QString kind)
        +navigateToNode(int nodeIndex)
    }
    class HyleDecompiler {
        <<namespace>>
        +openFile()
        +decompileSourceFile()
        +findAbcXrefs()
    }
    class SessionContext {
        +thread_pool_executor executor
        +stop_source stopSource
        +std::unique_ptr~QTemporaryDir~ appTempDir
    }
    DecompilerController --> HyleDecompiler : "invokes"
    HyleDecompiler --> SessionContext : "manages"
```
Sources: [src/controller/DecompilerController.h:24-30](), [src/core/HyleDecompiler.h:30-43]()

---

