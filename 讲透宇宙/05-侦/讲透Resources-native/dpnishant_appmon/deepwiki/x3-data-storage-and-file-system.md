<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Data Storage and File System · fetched 2026-11-16 -->

# Data Storage and File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/FileSystem/IO.js](scripts/Android/FileSystem/IO.js)
- [scripts/Android/SQLiteDatabase/SQLiteDatabase.js](scripts/Android/SQLiteDatabase/SQLiteDatabase.js)
- [scripts/Android/Syscall/libc.js](scripts/Android/Syscall/libc.js)

</details>



## Purpose and Scope

This document covers the Android data storage and file system monitoring capabilities within the AppMon framework. These monitoring scripts instrument SQLite database operations, file system access, and low-level system calls to provide comprehensive visibility into an application's storage behavior.

For network and communication monitoring, see [Network and Communication](#6.2.2). For cryptographic operations monitoring, see [Cryptographic Operations](#6.2.1).

## Architecture Overview

The data storage and file system monitoring system consists of three primary JavaScript instrumentation modules that hook into different layers of the Android storage stack:

```mermaid
graph TB
    subgraph "AppMon Core"
        MAIN["appmon.py"]
        DB[("SQLite Database<br/>api_captures")]
    end
    
    subgraph "Frida JavaScript Agents"
        SQLITE["SQLiteDatabase.js<br/>Database Operations"]
        FILEIO["IO.js<br/>File I/O Operations"] 
        SYSCALL["libc.js<br/>System Calls"]
    end
    
    subgraph "Android System Layers"
        SQLITEDB["android.database.sqlite.SQLiteDatabase"]
        CONTEXTWRAPPER["android.content.ContextWrapper"]
        LIBC["libc.so"]
    end
    
    subgraph "Target Android App"
        APP["Application Code"]
    end
    
    APP --> SQLITEDB
    APP --> CONTEXTWRAPPER
    APP --> LIBC
    
    SQLITE --> SQLITEDB
    FILEIO --> CONTEXTWRAPPER
    SYSCALL --> LIBC
    
    SQLITE --> MAIN
    FILEIO --> MAIN
    SYSCALL --> MAIN
    
    MAIN --> DB
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:1-1581](), [scripts/Android/FileSystem/IO.js:1-110](), [scripts/Android/Syscall/libc.js:1-181]()

## Database Operations Monitoring

The `SQLiteDatabase.js` script provides comprehensive monitoring of Android SQLite operations by hooking into the `android.database.sqlite.SQLiteDatabase` class. It captures all major database interactions including queries, insertions, updates, and database management operations.

### Monitored Database Methods

| Method Category | Methods | Purpose |
|-----------------|---------|---------|
| Query Operations | `query`, `rawQuery`, `queryWithFactory`, `rawQueryWithFactory` | SELECT statements and result retrieval |
| Data Modification | `insert`, `insertOrThrow`, `insertWithOnConflict`, `update`, `updateWithOnConflict` | INSERT and UPDATE operations |
| SQL Execution | `execSQL`, `compileStatement`, `validateSql` | Direct SQL execution and preparation |
| Database Management | `openDatabase`, `openOrCreateDatabase`, `getPath`, `create` | Database lifecycle management |

### Database Monitoring Flow

```mermaid
graph LR
    subgraph "Application Layer"
        APP_CODE["Application<br/>Database Calls"]
    end
    
    subgraph "SQLiteDatabase.js Hooks"
        EXEC_SQL["execSQL<br/>Lines 54-109"]
        INSERT["insert<br/>Lines 139-177"]
        QUERY["query<br/>Lines 430-898"]
        UPDATE["update<br/>Lines 1419-1467"]
        OPEN_DB["openDatabase<br/>Lines 269-350"]
        GET_PATH["getPath<br/>Lines 113-135"]
    end
    
    subgraph "Data Capture"
        PAYLOAD["JSON Payload<br/>txnType: 'SQLiteDatabase'"]
        CURSOR_DATA["Cursor Data<br/>Column Names & Values"]
    end
    
    APP_CODE --> EXEC_SQL
    APP_CODE --> INSERT
    APP_CODE --> QUERY
    APP_CODE --> UPDATE
    APP_CODE --> OPEN_DB
    APP_CODE --> GET_PATH
    
    EXEC_SQL --> PAYLOAD
    INSERT --> PAYLOAD
    QUERY --> PAYLOAD
    QUERY --> CURSOR_DATA
    UPDATE --> PAYLOAD
    OPEN_DB --> PAYLOAD
    GET_PATH --> PAYLOAD
    
    PAYLOAD --> SEND["send() to AppMon"]
    CURSOR_DATA --> SEND
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:50-1581]()

### Query Result Processing

The database monitoring script includes sophisticated cursor processing that extracts both column metadata and actual data values from query results:

```mermaid
graph TD
    CURSOR["Cursor Object<br/>from Query"]
    
    GET_COLUMNS["getColumnCount()<br/>getColumnName()"]
    MOVE_FIRST["moveToFirst()"]
    
    CURSOR --> GET_COLUMNS
    CURSOR --> MOVE_FIRST
    
    GET_COLUMNS --> COLUMN_LOOP["For each column<br/>Lines 522-544"]
    MOVE_FIRST --> COLUMN_LOOP
    
    COLUMN_LOOP --> CHECK_NULL["isNull(i)"]
    CHECK_NULL --> TRY_STRING["getString()<br/>Lines 527-528"]
    CHECK_NULL --> TRY_BLOB["getBlob()<br/>Lines 530-533"]
    
    TRY_STRING --> OUTPUT["queryOutput String"]
    TRY_BLOB --> NORMALIZE["normalize()<br/>Lines 29-38"]
    NORMALIZE --> OUTPUT
    
    OUTPUT --> ARTIFACT["artifact.push()<br/>Returned Columns"]
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:518-548](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:29-38]()

## File System Access Monitoring

The `IO.js` script monitors file operations through the `android.content.ContextWrapper` class, which provides the primary interface for Android applications to access private file storage.

### Monitored File Operations

| Method | Purpose | Data Captured |
|--------|---------|---------------|
| `openFileInput` | Read access to app private files | File name |
| `openFileOutput` | Write access to app private files | File name, output mode |
| `deleteFile` | File deletion operations | File name |

### File I/O Monitoring Implementation

```mermaid
graph TB
    subgraph "ContextWrapper Hooks"
        OPEN_INPUT["openFileInput<br/>Lines 24-48"]
        OPEN_OUTPUT["openFileOutput<br/>Lines 52-81"] 
        DELETE["deleteFile<br/>Lines 85-105"]
    end
    
    subgraph "Payload Structure"
        HEADER["txnType: 'File I/O'<br/>lib: 'android.content.ContextWrapper'"]
        FILENAME["artifact: fileName"]
        MODE["artifact: mode (output only)"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["FileNotFoundException<br/>for missing files"]
    end
    
    OPEN_INPUT --> HEADER
    OPEN_OUTPUT --> HEADER
    DELETE --> HEADER
    
    OPEN_INPUT --> FILENAME
    OPEN_OUTPUT --> FILENAME
    OPEN_OUTPUT --> MODE
    DELETE --> FILENAME
    
    OPEN_INPUT --> EXCEPTION
```

**Sources:** [scripts/Android/FileSystem/IO.js:22-106]()

## System Call Monitoring

The `libc.js` script monitors low-level file system operations by intercepting native system calls in `libc.so`. This provides visibility into file permission and ownership changes that occur below the Java layer.

### Monitored System Calls

| System Call | Purpose | Parameters Captured |
|-------------|---------|-------------------|
| `chmod` | Change file permissions | Pathname, mode |
| `fchmod` | Change file permissions by descriptor | File descriptor, mode |
| `chown` | Change file ownership | Pathname, owner, group |

### System Call Interception Architecture

```mermaid
graph LR
    subgraph "Native Layer"
        LIBC["libc.so<br/>System Library"]
    end
    
    subgraph "Frida Interceptors"
        CHMOD_INT["chmod Interceptor<br/>Lines 47-86"]
        FCHMOD_INT["fchmod Interceptor<br/>Lines 90-129"]
        CHOWN_INT["chown Interceptor<br/>Lines 133-180"]
    end
    
    subgraph "Data Extraction"
        ON_ENTER["onEnter:<br/>Capture Arguments"]
        ON_LEAVE["onLeave:<br/>Capture Return Value"]
    end
    
    subgraph "Payload Generation"
        SYSCALL_PAYLOAD["txnType: 'syscall'<br/>lib: 'libc.so'"]
        STATUS["Status: Success/Error<br/>Based on return value"]
    end
    
    LIBC --> CHMOD_INT
    LIBC --> FCHMOD_INT  
    LIBC --> CHOWN_INT
    
    CHMOD_INT --> ON_ENTER
    CHMOD_INT --> ON_LEAVE
    FCHMOD_INT --> ON_ENTER
    FCHMOD_INT --> ON_LEAVE
    CHOWN_INT --> ON_ENTER
    CHOWN_INT --> ON_LEAVE
    
    ON_ENTER --> SYSCALL_PAYLOAD
    ON_LEAVE --> STATUS
    STATUS --> SYSCALL_PAYLOAD
```

**Sources:** [scripts/Android/Syscall/libc.js:47-180]()

## Data Payload Structure

All monitoring scripts follow a consistent JSON payload structure for sending captured data to the AppMon core system:

### Common Payload Format

```mermaid
graph TB
    PAYLOAD["JSON Payload"]
    
    subgraph "Header Fields"
        TIME["time: new Date()"]
        TXN_TYPE["txnType: Operation Category"]
        LIB["lib: Target Library/Class"]
        METHOD["method: Hooked Method Name"]
    end
    
    subgraph "Body Structure"
        ARTIFACT_ARRAY["artifact: []"]
        ARTIFACT_ITEM["Individual Artifact:<br/>{name, value, argSeq}"]
    end
    
    PAYLOAD --> TIME
    PAYLOAD --> TXN_TYPE
    PAYLOAD --> LIB
    PAYLOAD --> METHOD
    PAYLOAD --> ARTIFACT_ARRAY
    
    ARTIFACT_ARRAY --> ARTIFACT_ITEM
```

### Transaction Types by Script

| Script | txnType Value | Library Target |
|--------|---------------|----------------|
| SQLiteDatabase.js | `'SQLiteDatabase'` | `'android.database.sqlite.SQLiteDatabase'` |
| IO.js | `'File I/O'` | `'android.content.ContextWrapper'` |
| libc.js | `'syscall'` | `'libc.so'` |

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:57-69](), [scripts/Android/FileSystem/IO.js:27-39](), [scripts/Android/Syscall/libc.js:55-67]()

## Integration with AppMon Core

The monitoring scripts send captured data to the AppMon core system using Frida's `send()` function. This data flows through the main orchestrator and is stored in the SQLite database for analysis and reporting.

### Data Flow Integration

```mermaid
graph TB
    subgraph "JavaScript Agents"
        DB_SCRIPT["SQLiteDatabase.js<br/>send(JSON.stringify)"]
        IO_SCRIPT["IO.js<br/>send(JSON.stringify)"]
        SYS_SCRIPT["libc.js<br/>send(JSON.stringify)"]
    end
    
    subgraph "Frida Bridge"
        FRIDA_SEND["Frida send() Function"]
    end
    
    subgraph "AppMon Core"
        ORCHESTRATOR["appmon.py<br/>Message Handler"]
        API_CAPTURES["api_captures Table<br/>SQLite Database"]
    end
    
    DB_SCRIPT --> FRIDA_SEND
    IO_SCRIPT --> FRIDA_SEND
    SYS_SCRIPT --> FRIDA_SEND
    
    FRIDA_SEND --> ORCHESTRATOR
    ORCHESTRATOR --> API_CAPTURES
    
    API_CAPTURES --> WEB_UI["Web Interface<br/>Real-time Monitoring"]
```

The captured storage and file system data becomes part of the comprehensive security analysis provided by the AppMon framework, enabling security researchers to understand how applications handle sensitive data persistence and file system interactions.

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:69](), [scripts/Android/FileSystem/IO.js:41](), [scripts/Android/Syscall/libc.js:84]()

---

