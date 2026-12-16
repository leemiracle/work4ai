<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 3 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Project.java](src/main/java/com/lauriewired/malimite/configuration/Project.java)
- [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java](src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java)
- [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java](src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java)
- [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java](src/main/java/com/lauriewired/malimite/utils/PlistUtils.java)

</details>



The Decompilation System is the core component of Malimite responsible for converting iOS and macOS Mach-O executables into readable code. This document covers the technical architecture of how Malimite interfaces with Ghidra, processes Mach-O binaries, and makes the decompiled code available for analysis.

## Overview

The Decompilation System takes Mach-O executables from iOS or macOS applications and performs the following operations:

1. Extracts architecture-specific slices from universal binaries if necessary.
2. Interfaces with Ghidra to perform decompilation via `GhidraProject`.
3. Processes decompiled output and extracts metadata through a socket-based bridge.
4. Handles Swift symbol detection and demangling.
5. Organizes code into a class and function hierarchy.
6. Stores all data in a SQLite database via `SQLiteDBHandler` for retrieval by the UI.

The system is designed to work across multiple platforms and supports both Swift and Objective-C codebases.

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:25-46](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:32-105]()

## Architecture

The Decompilation System follows a layered architecture that separates concerns between the UI interaction, processing logic, and data storage.

**System Component Mapping**
```mermaid
flowchart TD
    subgraph "UI Layer"
        UI["AnalysisWindow"] -- "Initiates decompilation" --> DD["DynamicDecompile"]
        DD -- "Updates UI" --> FileTree["JTree (fileTree)"]
    end
    
    subgraph "Processing Layer"
        DD -- "Controls process" --> GP["GhidraProject"]
        DD -- "Creates" --> MachoObj["Macho Object"]
        MachoObj -- "Provides binary info" --> GP
        GP -- "Executes" --> GHA["Ghidra analyzeHeadless"]
        GP -- "Communicates via socket" --> GS["DumpClassData.java (Ghidra Script)"]
        GS -- "Extracts data" --> CD["Class Data"]
        GS -- "Extracts data" --> FD["Function Data"]
        GS -- "Extracts data" --> SD["String Data"]
    end
    
    subgraph "Data Layer"
        GP -- "Stores data" --> DBH["SQLiteDBHandler"]
        DBH -- "Persists" --> SQLite[(SQLite Database)]
    end
    
    subgraph "Configuration"
        LD["LibraryDefinitions"] -- "getActiveLibraries()" --> GP
        Conf["Config"] -- "getAnalyzeHeadlessPath()" --> GP
    end
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:35-46](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:35-99](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:71-75]()

## Decompilation Workflow

The decompilation process is orchestrated by `DynamicDecompile`, which utilizes a `SwingWorker` to perform heavy lifting off the Event Dispatch Thread (EDT).

**Decompilation Sequence**
```mermaid
sequenceDiagram
    participant UI as "AnalysisWindow"
    participant DD as "DynamicDecompile"
    participant Macho as "Macho"
    participant GP as "GhidraProject"
    participant Ghidra as "Ghidra Headless"
    participant Script as "DumpClassData.java"
    participant DB as "SQLiteDBHandler"
    
    UI->>DD: decompileFile()
    Note over DD: Shows JDialog progress
    DD->>Macho: new Macho(extractedMachoPath)
    Note over Macho: Analyzes Mach-O headers
    
    DD->>GP: new GhidraProject()
    DD->>GP: decompileMacho()
    
    GP->>GP: Create ServerSocket (Port 8765+)
    GP->>Ghidra: ProcessBuilder.start()
    Ghidra->>Script: Run script with port arg
    Script->>GP: Socket connection & HEARTBEAT
    
    Script->>GP: Stream Class/Function/String data
    Note right of Script: Ends with END_CLASS_DATA, etc.
    
    GP->>DB: insertClass() / updateFunctionDecompilation()
    
    DD->>UI: populateDecompiledNode()
    Note over UI: Refresh JTree
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:65-152](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:48-155]()

### Process Initiation
Decompilation begins in `DynamicDecompile.decompileFile()`. This method sets up a `JDialog` with a `JProgressBar` and a `JTextArea` for real-time console output from Ghidra. The background `SwingWorker` manages the lifecycle of the `GhidraProject` and updates the `fileTree` upon completion.

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:35-63](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:117-147]()

### Communication Bridge
The `GhidraProject` class implements a custom socket protocol to receive decompilation results from Ghidra. It attempts to bind to `BASE_PORT` (8765) and increments the port if it is already in use. It specifically looks for a `HEARTBEAT` message followed by `CONNECTED` before accepting data streams.

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:31-32](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:127-148]()

## Core Components

### Ghidra Integration
Malimite executes Ghidra's `analyzeHeadless` utility. It passes a set of specific arguments to optimize iOS/macOS analysis, such as enabling the "Objective-C" and "String Extraction" analyzers while disabling "DWARF" to speed up the process. For details, see [Ghidra Integration](#3.1).

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:77-95]()

### Mach-O Processing
The `Macho` class and `Project` configuration handle the complexities of Apple's binary format. This includes identifying if a binary is a "Universal Binary" (Fat Mach-O) and listing its architectures. It also tracks whether the project is Swift-based. For details, see [Mach-O Processing](#3.2).

Sources: [src/main/java/com/lauriewired/malimite/configuration/Project.java:28-41](), [src/main/java/com/lauriewired/malimite/configuration/Project.java:54-65]()

### Cross-Reference (Xref) Analysis
Once decompilation is complete, Malimite uses an ANTLR4-based parser to scan the resulting C-style code for references. This allows the UI to provide "Go to Definition" and "Find References" functionality. For details, see [Cross-Reference Analysis](#3.3).

## Data Storage and UI Mapping

The decompilation results are structured into the SQLite database. The `GhidraProject` parses the incoming socket stream and calls `dbHandler` methods to persist classes and functions.

| Data Type | Persistence Method | Target Table |
| :--- | :--- | :--- |
| Class Metadata | `dbHandler.insertClass()` | `Classes` |
| Decompiled Code | `dbHandler.updateFunctionDecompilation()` | `Functions` |
| Mach-O Strings | `dbHandler.insertMachoString()` | `MachoStrings` |

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:259-281]()

After the database is populated, `DynamicDecompile.populateDecompiledNode()` is called to transform the flat database records into the hierarchical `DefaultMutableTreeNode` structure displayed in the sidebar.

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:176-222]()

## Child Pages
- [Ghidra Integration](#3.1) — Explanation of how Malimite interfaces with Ghidra for decompilation, including the DecompilerBridge socket protocol, DumpClassData.java script, analyzeHeadless invocation, and the setup-ghidra-libs.sh dependency script.
- [Mach-O Processing](#3.2) — Details on how Malimite processes Mach-O binaries, including handling of universal binaries (fat headers, architecture slices), Swift detection heuristics, and the DynamicDecompile orchestration lifecycle.
- [Cross-Reference Analysis](#3.3) — How Malimite analyzes and extracts cross-references from decompiled code using the ANTLR4-based SyntaxParser (CPP14 grammar), CrossReferenceVisitor, and how results are stored and queried via the database.

---

