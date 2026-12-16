<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 6 Utilities · fetched 2026-11-16 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/tool.ts](src/tools/tool.ts)
- [src/utils/download-file.ts](src/utils/download-file.ts)
- [src/utils/fs.ts](src/utils/fs.ts)
- [src/utils/observe-listr.ts](src/utils/observe-listr.ts)
- [src/utils/observe-process.ts](src/utils/observe-process.ts)

</details>



The APK-MITM codebase includes a collection of utility modules that provide essential support functions used throughout the application. These utilities abstract common operations such as file system management, process observation, and external tool management to promote code reuse and maintainability.

This document covers the utility layer of APK-MITM, focusing on three main areas:
- Process and task observation utilities
- File system operation wrappers
- Tool download and caching mechanisms

For information about how these utilities are used in the APK patching process, see [APK Patching Process](#3.2). For details on external tool integration, see [External Tool Integration](#5).

## Utility Architecture Overview

```mermaid
graph TD
    subgraph "Utility Layer"
        FS["File System Operations<br>(fs.ts)"]
        OP["Process Observation<br>(observe-process.ts)"]
        OL["Listr Observation<br>(observe-listr.ts)"]
        DF["File Download<br>(download-file.ts)"]
        DT["Tool Download<br>(download-tool.ts)"]
        OA["Async Observation<br>(observe-async.ts)"]
    end

    subgraph "Core System"
        CLI["Command Line Interface"]
        APK["APK Patching"]
        Bundle["App Bundle Handling"]
    end

    subgraph "Tool Management"
        Tool["Tool Base Class"]
        Apktool["Apktool"]
        Signer["UberApkSigner"]
    end

    OP --> OA
    OP --> FS
    OL --> CLI
    OP --> CLI
    FS --> APK
    FS --> Bundle
    DF --> DT
    DT --> Tool
    Tool --> Apktool
    Tool --> Signer
```

Sources: [src/utils/fs.ts](), [src/utils/observe-process.ts](), [src/utils/observe-listr.ts](), [src/utils/download-file.ts](), [src/tools/tool.ts]()

## File System Operations

APK-MITM uses a set of Promise-based file system operations to simplify asynchronous file handling. The `fs.ts` utility module wraps Node.js's native file system functions to provide a consistent Promise-based API throughout the codebase.

```mermaid
classDiagram
    class FSUtilities {
        +createWriteStream(path)
        +readFile(path, options?)
        +writeFile(path, data, options?)
        +copyFile(src, dest, flags?)
        +exists(path)
        +unlink(path)
        +rename(oldPath, newPath)
        +mkdir(path, options?)
        +rm(path, options?)
        +stat(path)
    }

    class NodeFS {
        +fs.createWriteStream()
        +fs.readFile()
        +fsp.writeFile()
        +fsp.copyFile()
        +fs.exists()
        +fsp.unlink()
        +fsp.rename()
        +fsp.mkdir()
        +fsp.rm()
        +fsp.stat()
    }

    FSUtilities --> NodeFS : wraps
```

The module exposes the following file operations:

| Function | Purpose | Async |
|----------|---------|-------|
| `createWriteStream` | Creates a writable stream for files | No |
| `readFile` | Reads a file's contents | Yes |
| `writeFile` | Writes data to a file | Yes |
| `copyFile` | Copies a file from source to destination | Yes |
| `exists` | Checks if a file exists | Yes |
| `unlink` | Deletes a file | Yes |
| `rename` | Renames/moves a file | Yes |
| `mkdir` | Creates a directory | Yes |
| `rm` | Removes a file or directory | Yes |
| `stat` | Gets file information | Yes |

Sources: [src/utils/fs.ts:1-15]()

## Process and Task Observation

APK-MITM employs a reactive programming approach for monitoring processes and tasks, using Observable patterns to track and report execution progress.

### Process Observation

The `observe-process.ts` utility provides a function for wrapping external child processes in an Observable that emits process output. This allows the application to stream and log process output in real-time.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant OP as "observeProcess()"
    participant OA as "observeAsync()"
    participant FS as "File System"
    participant Proc as "Child Process"
    
    Client->>OP: observeProcess(childProcess, logName)
    OP->>OA: observeAsync(callback)
    OA-->>Client: Return Observable
    
    activate OP
    OP->>FS: mkdir('logs')
    OP->>FS: createWriteStream(logFileName)
    
    OP->>Proc: Register stdout listener
    OP->>Proc: Register stderr listener
    
    Proc-->>OP: stdout data
    OP-->>Client: Emit log message
    OP->>FS: Write to log file
    
    Proc-->>OP: stderr data
    OP->>FS: Write to log file
    
    alt Process succeeds
        Proc-->>OP: Process completes
        OP-->>Client: Complete Observable
    else Process fails
        Proc-->>OP: Process error
        OP->>FS: Rename log to .failed.log
        OP-->>Client: Emit error
    end
    
    OP->>FS: Close log stream
    deactivate OP
```

Key features of the process observation utility:
- Creates a structured log directory
- Streams and logs all process output (stdout and stderr)
- Renames log files to `.failed.log` when processes fail
- Returns an Observable for reactive progress monitoring

Sources: [src/utils/observe-process.ts:1-33]()

### Listr Task Observation

The `observe-listr.ts` utility provides functionality to observe and report on the progress of Listr task lists. This is especially useful for integrations where APK-MITM's output needs to be redirected from the standard output.

```mermaid
classDiagram
    class observeListr {
        +function(listr: Listr): Observable~string~
    }
    
    class ObservableRenderer {
        -subscriber: Subscriber~string~
        -tasks: ReadonlyArray~ListrTaskObject~
        +constructor(tasks)
        +render()
        +end(error)
        +static nonTTY: boolean
    }
    
    class Listr {
        +setRenderer()
        +run()
    }
    
    observeListr --> ObservableRenderer : creates
    observeListr --> Listr : configures
    ObservableRenderer --> "Subscriber" : emits to
```

The `observeListr` function:
1. Takes a Listr task list as input
2. Sets a custom renderer (ObservableRenderer) that redirects output to an Observable
3. Runs the task list and reports progress through the Observable
4. Handles task state changes and error reporting

Sources: [src/utils/observe-listr.ts:1-62]()

## Tool Download and Caching

APK-MITM requires external tools like Apktool and UberApkSigner to function. The utility modules for downloading and caching these tools ensure they're available when needed.

### File Download Utility

The `download-file.ts` utility provides a function to download files from URLs with progress reporting:

```mermaid
flowchart TD
    Start["downloadFile(url, path)"] --> CreateObs["Create Observable"]
    CreateObs --> HTTPGet["HTTPS GET request"]
    
    HTTPGet --> CheckStatus{"Status code = 200?"}
    CheckStatus -->|No| Error["Emit error"]
    CheckStatus -->|Yes| Setup["Setup file stream"]
    
    Setup --> Extract["Extract content length"]
    Extract --> Progress["Calculate & report progress"]
    Progress --> Pipe["Pipe response to file"]
    
    Pipe --> DataEvent["On data chunk"]
    DataEvent --> UpdateProgress["Update progress"]
    UpdateProgress --> Report["Emit progress message"]
    Report --> DataEvent
    
    Pipe --> ErrorEvent["On error"]
    ErrorEvent --> EmitError["Emit error"]
    
    Pipe --> CloseEvent["On close"]
    CloseEvent --> Complete["Complete Observable"]

```

Key features:
- Follows HTTP redirects automatically
- Reports download progress as percentage and bytes
- Creates a writable file stream for the target path
- Handles network errors gracefully

Sources: [src/utils/download-file.ts:1-50]()

### Tool Caching System

The tool caching system (referenced in `tool.ts`) provides a mechanism for downloading and caching external tools. The abstract `Tool` class uses the `getCachedPath` function to determine where tool JAR files are stored.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        #abstract name: string
        #abstract version: ToolVersion
        #jarPath(): string
    }
    
    class ToolVersion {
        <<interface>>
        +name: string
        +downloadUrl?: string
    }
    
    class DownloadTool {
        +getCachedPath(filename): string
        +downloadToolIfNeeded(url, filename): Observable
    }
    
    Tool --> ToolVersion : uses
    Tool --> DownloadTool : uses getCachedPath()
```

The tool caching system:
1. Defines a common interface for all external tools
2. Provides a standard way to reference tool JAR files
3. Downloads tools only when needed
4. Caches tools to avoid redundant downloads

Sources: [src/tools/tool.ts:1-16]()

## Integration with Other Components

The utility layer provides essential services to the rest of the APK-MITM system. The diagram below illustrates how these utilities are integrated with other components:

```mermaid
graph TD
    subgraph "Core Components"
        CLI["Command Line Interface"]
        APK["APK Patching"]
        Bundle["App Bundle Handling"]
        Patch["Patching Tasks"]
    end
    
    subgraph "Tool Management"
        Apktool["Apktool"]
        Signer["UberApkSigner"]
    end
    
    subgraph "Utility Layer"
        FS["File System (fs.ts)"]
        OP["Process Observation (observe-process.ts)"]
        OL["Listr Observation (observe-listr.ts)"]
        DL["Download Utilities"]
    end
    
    CLI -->|Uses| OL
    CLI -->|Configures| APK
    CLI -->|Configures| Bundle
    
    APK -->|Uses| FS
    APK -->|Uses| OP
    APK -->|Uses| Apktool
    APK -->|Uses| Signer
    
    Bundle -->|Uses| APK
    Bundle -->|Uses| FS
    
    Patch -->|Uses| FS
    
    Apktool -->|Uses| OP
    Signer -->|Uses| OP
    
    Apktool -->|Downloaded by| DL
    Signer -->|Downloaded by| DL
```

The utilities provide several key integration points:
- **File System Operations**: Used throughout the codebase for reading/writing configuration files, APK contents, and logs
- **Process Observation**: Used to monitor and log external tool execution (Apktool, UberApkSigner)
- **Listr Observation**: Used by the CLI to provide structured progress information
- **Download Utilities**: Used to acquire and manage external tool dependencies

Sources: [src/utils/fs.ts](), [src/utils/observe-process.ts](), [src/utils/observe-listr.ts](), [src/utils/download-file.ts]()

---

