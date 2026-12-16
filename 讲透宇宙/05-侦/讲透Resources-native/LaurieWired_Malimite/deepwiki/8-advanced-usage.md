<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 8 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java](src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java](src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java)
- [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java](src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java](src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java](src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java)

</details>



This document provides a high-level overview of advanced techniques and workflows for power users of Malimite. It covers sophisticated features that allow for more efficient and in-depth analysis of iOS and macOS applications, including UI customization, runtime symbol handling, and deep cross-reference navigation.

## Syntax Highlighting and Customization

Malimite utilizes a sophisticated syntax highlighting pipeline based on `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:13-13](). Beyond standard C++ highlighting, Malimite implements a `CustomTokenMaker` [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:8-8]() that intercepts the token stream to identify specialized iOS runtime symbols.

### Runtime Symbol Identification
The system specifically targets Swift and Objective-C runtime methods (e.g., `_swift_retain`, `_objc_msgSend`) and assigns them a unique `RUNTIME_METHOD` token type [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:10-10](). These symbols are categorized by the `RuntimeMethodHandler` [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:9-9]() into groups such as "Memory Management", "Dynamic Casting", and "Concurrency" [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:28-42]().

### Theme Integration
The `SyntaxHighlighter` dynamically adjusts color palettes based on the system's dark or light theme [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:54-54](). It applies specific `Style` objects to tokens, ensuring that critical reverse-engineering identifiers remain legible across different UI states [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:64-64]().

For details on the token pipeline and color definitions, see [Syntax Highlighting and Customization](#8.1).

**Syntax Highlighting Logic Flow**
```mermaid
flowchart TD
    subgraph "Code_Entity_Space"
        TM["CustomTokenMaker"]
        RMH["RuntimeMethodHandler"]
        SH["SyntaxHighlighter"]
    end

    subgraph "Natural_Language_Space"
        Text["Decompiled Code Text"]
        Theme["UI Theme (Dark/Light)"]
    end

    Text --> TM
    TM -->|"Check Prefix (_swift_/_objc_)"| RMH
    RMH -->|"Identify Category"| TM
    TM -->|"Assign RUNTIME_METHOD Token"| SH
    Theme --> SH
    SH -->|"Apply Style/Color"| FinalView["Highlighted Editor View"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:40-65](), [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:20-29](), [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:8-25]()

## Advanced Cross-Reference Analysis

Malimite enables deep navigation through the binary's call graph and data usage via its cross-reference (XREF) system. This system bridges the gap between static code display and the underlying relational database.

### The References Dialog
The `ReferencesDialog` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-13]() serves as the central hub for XREF data. It distinguishes between function calls and local variable usage by querying the `SQLiteDBHandler` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146](). This allows users to track where a specific method is invoked or where a variable is modified across the entire executable.

### Keyboard Workflows
To facilitate rapid analysis, Malimite binds the `x` key to the XREF action via `KeyboardShortcuts` [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:17-17]() and `ReferenceHandler` [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:19-19](). Pressing `x` while a word is selected or under the cursor triggers a lookup in the `Classes`, `Functions`, or `LocalVariableReferences` tables [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:96-102]().

For details on navigating the call graph and using XREF shortcuts, see [Advanced Cross-Reference Analysis](#8.2).

**Cross-Reference Resolution Path**
```mermaid
flowchart LR
    subgraph "UI_Action_Space"
        KeyX["Press 'x' Key"]
        RightClick["Right-Click -> Find References"]
    end

    subgraph "Code_Entity_Space"
        RH["ReferenceHandler"]
        RD["ReferencesDialog"]
        DB["SQLiteDBHandler"]
    end

    KeyX --> RH
    RightClick --> RD
    RH -->|"getWordAtCursor()"| RD
    RD -->|"isFunctionName() / getLocalVariableReferences()"| DB
    DB -->|"Query SQLite Tables"| RD
    RD -->|"Populate JTable"| UserView["References Table View"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-24](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:15-24](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146]()

## Summary of Advanced Components

| Component | Role | Primary Files |
| :--- | :--- | :--- |
| **Syntax Pipeline** | Customizes code appearance and identifies runtime symbols. | `SyntaxHighlighter.java`, `CustomTokenMaker.java` |
| **Runtime Handler** | Categorizes Objective-C and Swift internal methods. | `RuntimeMethodHandler.java` |
| **XREF Engine** | Manages the discovery and display of code relationships. | `ReferencesDialog.java`, `ReferenceHandler.java` |
| **Shortcut System** | Maps physical user inputs to analysis actions. | `KeyboardShortcuts.java` |

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:33-40](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-19](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:12-15]()

---

