<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/malimite_features_github.png](media/malimite_features_github.png)
- [media/malimite_logo.png](media/malimite_logo.png)
- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)
- [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java](src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java)
- [src/main/java/com/lauriewired/malimite/files/InfoPlist.java](src/main/java/com/lauriewired/malimite/files/InfoPlist.java)
- [src/main/java/com/lauriewired/malimite/files/Macho.java](src/main/java/com/lauriewired/malimite/files/Macho.java)
- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java](src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java](src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java](src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java)

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used throughout the Malimite project. It serves as a reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their specific implementations in the Malimite source code.

## Core System Terms

### DecompilerBridge
The communication layer and protocol used to interface the Java-based Malimite UI with the Ghidra headless analyzer. It utilizes a socket-based architecture to stream decompilation data and metadata from Ghidra scripts to the Malimite database.
*   **Implementation**: Managed by `GhidraProject` which starts a `ServerSocket` on a port (starting at `8765`) to receive data [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:31-68]().
*   **Data Flow**: Ghidra executes `DumpClassData.java` which connects back to Malimite to send class, function, and Mach-O metadata [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:85-159]().

### Mach-O (Universal / Fat Binary)
The executable file format used by iOS and macOS. Malimite handles "Universal" binaries which contain multiple architecture "slices" (e.g., arm64 and x86_64) in a single file.
*   **Implementation**: The `Macho` class parses the magic numbers (`0xcafebabe` or `0xbebafeca`) to detect universal headers [src/main/java/com/lauriewired/malimite/files/Macho.java:18-26]().
*   **Key Function**: `extractSlice` is used to pull a specific architecture out of a fat binary for analysis [src/main/java/com/lauriewired/malimite/files/Macho.java:74-93]().

### Runtime Methods
Specific symbols prefixed with `_swift_` or `_objc_` that represent internal calls to the Swift or Objective-C runtimes. Malimite provides specialized syntax highlighting for these to distinguish them from user-defined logic.
*   **Implementation**: `RuntimeMethodHandler` categorizes these symbols (e.g., "Memory Management", "Dynamic Casting") [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:9-25]().
*   **UI Mapping**: `CustomTokenMaker` identifies these lexemes during the syntax parsing phase and assigns them the `RUNTIME_METHOD` token type [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:13-32]().

---

## Technical Concept Mapping

The following diagram illustrates how natural language concepts used by reverse engineers map to specific classes and data structures within the Malimite codebase.

### Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Metadata"]
        B["Binary Executable"]
        C["Code Search"]
        D["AI Translation"]
    end

    subgraph "Code Entity Space"
        A --> E["InfoPlist.java"]
        B --> F["Macho.java"]
        C --> G["SQLiteDBHandler.java"]
        D --> H["AIBackend.java"]
    end

    subgraph "Implementation Details"
        E --> E1["extractCFBundleExecutable()"]
        F --> F1["processUniversalMacho()"]
        G --> G1["searchCodebase()"]
        H --> H1["sendToModel()"]
    end
```
**Sources**: [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:63-73](), [src/main/java/com/lauriewired/malimite/files/Macho.java:45-51](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:67-108](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

---

## Domain Vocabulary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **analyzeHeadless** | The Ghidra utility used to run scripts without a GUI. | [GhidraProject.java:71-95]() |
| **CFBundleExecutable** | The key in `Info.plist` that identifies the main binary. | [InfoPlist.java:63-73]() |
| **CustomTokenMaker** | An extension of `CPlusPlusTokenMaker` for custom syntax. | [CustomTokenMaker.java:8-10]() |
| **Heartbeat** | The initial "HEARTBEAT" string sent by Ghidra to confirm connection. | [GhidraProject.java:127-131]() |
| **WAL Mode** | SQLite "Write-Ahead Logging" used for concurrent database access. | [SQLiteDBHandler.java:47-48]() |
| **Xref (Cross-Reference)** | A link between a calling function and a target function. | [SQLiteDBHandler.java:86-96]() |

---

## System Architecture Overview

This diagram shows the relationship between the different subsystems defined in this glossary and how data flows through the application during a typical analysis session.

### Data Flow Architecture
```mermaid
sequenceDiagram
    participant UI as "AnalysisWindow (UI)"
    participant GP as "GhidraProject"
    participant DB as "SQLiteDBHandler"
    participant AI as "AIBackend"

    UI->>GP: "decompileMacho()"
    GP->>GP: "start ServerSocket"
    GP->>GP: "run analyzeHeadless"
    Note over GP: Ghidra Script connects
    GP->>DB: "insertClass() / insertFunction()"
    DB->>DB: "Commit Transaction"
    UI->>DB: "getAllClassesAndFunctions()"
    UI->>AI: "sendToModel(prompt)"
    AI-->>UI: "Translated/Summarized Code"
```
**Sources**: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:48-159](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:42-131](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

---

## AI Specific Terminology

### Prompt Actions
Malimite uses predefined system prompts to guide the LLM behavior based on user selection in the Function Assist panel.
*   **Auto Fix**: Instructs the model to translate decompiled C-style code back into high-level Swift or Objective-C [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:82-86]().
*   **Summarize**: Generates a markdown description of the function's logic [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:87-89]().
*   **Find Vulnerabilities**: Scans for memory safety and logic issues [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:90-92]().

### Delimiters
To parse LLM responses accurately, Malimite expects specific markers:
*   `BEGIN_FUNCTION` / `END_FUNCTION`: Used to wrap individual translated methods so the UI can separate them from conversational text [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-63]().

**Sources**:
* `src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java`
* `src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java`
* `src/main/java/com/lauriewired/malimite/files/Macho.java`
* `src/main/java/com/lauriewired/malimite/files/InfoPlist.java`
* `src/main/java/com/lauriewired/malimite/tools/AIBackend.java`
* `src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java`
* `src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java`
* `src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java`