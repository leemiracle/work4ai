<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 6 Database System · fetched 2026-11-16 -->

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)

</details>



The Database System in Malimite is responsible for storing, retrieving, and managing all analysis data extracted from decompiled iOS and macOS applications. It serves as the central data repository that enables code navigation, cross-reference tracking, and search functionality throughout the application. For detailed information about searching the database, see [Search and Query Capabilities](#6.2).

## Overview

Malimite uses an SQLite database backend to store decompiled code, class structure information, function definitions, strings extracted from binaries, resource data, and cross-references between code elements. This lightweight database approach allows for efficient storage and retrieval of analysis data without external database dependencies. The system utilizes Write-Ahead Logging (WAL) mode and disables synchronous writes to optimize performance during heavy ingestion phases [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:47-48]().

### Data Flow Architecture

The following diagram illustrates how the `SQLiteDBHandler` bridges the gap between the "Natural Language Space" (Search/Analysis) and the "Code Entity Space" (Classes/Functions).

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        GhidraDecomp["Ghidra Decompilation"]
        MachoAnal["Mach-O Analysis"]
        ResParsing["Resource Parsing"]
        SyntaxParser["SyntaxParser"]
    end

    subgraph "Database Logic [SQLiteDBHandler]"
        DBInit["initializeDatabase()"]
        ClassOps["insertClass()"]
        FuncOps["insertFunction()"]
        RefOps["insertFunctionReference()"]
        TypeOps["insertTypeInformation()"]
    end

    subgraph "SQLite Storage [project.db]"
        ClassesTable["Classes"]
        FunctionsTable["Functions"]
        RefsTable["FunctionReferences"]
        StringsTable["MachoStrings"]
    end

    subgraph "Natural Language & Analysis Space"
        SearchUI["searchCodebase()"]
        XrefUI["getFunctionCrossReferences()"]
        AssistUI["Function Assist (AI)"]
    end

    GhidraDecomp --> FuncOps
    SyntaxParser --> RefOps
    MachoAnal --> StringsTable
    
    FuncOps --> FunctionsTable
    ClassOps --> ClassesTable
    RefOps --> RefsTable
    
    FunctionsTable --> SearchUI
    RefsTable --> XrefUI
    FunctionsTable --> AssistUI
```
Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26-131](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-635]()

## Database Schema

The Malimite database schema is designed to efficiently store and relate various components of decompiled applications. It uses composite primary keys (e.g., `ClassName` and `ExecutableName`) to support analysis of multi-binary bundles or universal binaries [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:62-69]().

For a detailed breakdown of all tables and their relationships, see [Database Schema](#6.1).

### Core Tables and Entities

The system maps code entities to the following schema structure:

```mermaid
erDiagram
    "Functions [Table]" {
        string FunctionName
        string ParentClass
        string DecompilationCode
        string ExecutableName
    }
    "Classes [Table]" {
        string ClassName
        string Functions "JSON List"
        string ExecutableName
    }
    "FunctionReferences [Table]" {
        string sourceFunction
        string targetFunction
        int lineNumber
    }
    
    "Classes [Table]" ||--|{ "Functions [Table]" : "contains"
    "Functions [Table]" ||--o{ "FunctionReferences [Table]" : "calls/called_by"
```

| Entity | Code Implementation | Table Name |
|------------|-------------|------------|
| Classes | `insertClass` | `Classes` |
| Functions | `insertFunction` | `Functions` |
| Mach-O Strings | `insertMachoString` | `MachoStrings` |
| Resources | `insertResourceString` | `ResourceStrings` |
| References | `insertFunctionReference` | `FunctionReferences` |

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:58-117]()

## SQLiteDBHandler

The `SQLiteDBHandler` class [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26]() provides a comprehensive API for interacting with the SQLite database. It encapsulates all database operations, including initialization, CRUD operations for all tables, and specialized queries for cross-reference analysis.

### Key Methods and Responsibilities

- **Initialization**: Sets up the environment using `PRAGMA journal_mode=WAL` for concurrent access [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:47]().
- **Data Ingestion**: `populateFunctionData` handles the bulk import of JSON-formatted decompilation results from the Ghidra bridge [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:171-177]().
- **State Management**: `GetTransaction` provides access to the active `java.sql.Connection` for atomic operations [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:133-135]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:37-135]()

## Cross-Reference Tracking

A key feature of the database system is its ability to track references between code elements, enabling the navigation and analysis of relationships in the codebase. This is primarily handled by the `SyntaxParser` which feeds data into the `FunctionReferences`, `LocalVariableReferences`, and `TypeInformation` tables [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:86-117]().

### Tracking Mechanisms
- **Function References**: Recorded via `insertFunctionReference` to map call graphs [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420]().
- **Variable Usage**: Tracked via `insertLocalVariableReference` to identify where specific registers or stack variables are accessed [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:453]().
- **Type Propagation**: Stored via `insertTypeInformation` to maintain context for decompiled types [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:515]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420-515]()

## Search and Query Capabilities

The database provides a comprehensive search function that allows users to find classes, functions, and variables across the codebase. The `searchCodebase` method performs a multi-table `UNION` query to aggregate results from `Classes`, `Functions`, and `LocalVariableReferences` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-660]().

For detailed information on how search is implemented and how to use the search UI, see [Search and Query Capabilities](#6.2).

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-702]()

## Integration with Syntax Parser

The database system works closely with the `SyntaxParser` to analyze code and extract references. When function code is updated (e.g., through AI renaming or manual edits), the `updateFunctionDecompilation` method performs the following reactive update cycle [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:254-260]():

1. **Purge**: Clears existing references for the function to avoid stale data.
2. **Update**: Writes the new `DecompilationCode` to the `Functions` table.
3. **Re-parse**: Invokes `SyntaxParser.parseAndStoreReferences` to populate the database with fresh analysis data.

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:254-306]()

---

