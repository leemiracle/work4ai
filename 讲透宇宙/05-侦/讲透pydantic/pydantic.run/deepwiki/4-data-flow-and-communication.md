<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic.run · page 4 Data Flow and Communication · fetched 2026-11-25 -->

# Data Flow and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/types.d.ts](src/frontend/src/types.d.ts)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



This page documents the data flow and communication patterns within the pydantic.run application. It focuses on how different components of the system exchange information, the message formats used, and how data transformations occur throughout the execution pipeline.

For details about specific components, see [System Architecture](#2) and [Core Components](#3).

## Communication Overview

Pydantic.run uses a web worker architecture to execute Python code without blocking the main UI thread. This section describes the overall flow of data between components.

```mermaid
graph TD
    User(["User"])
    Frontend["app.tsx (Main Thread)"]
    Worker["worker.ts (Web Worker)"]
    Pyodide["Pyodide Runtime"]
    
    User -->|"Code Input"| Frontend
    Frontend -->|"postMessage(RunCode)"| Worker
    Worker -->|"loadPyodide()"| Pyodide
    Worker -->|"preparePyEnv.prepare_env()"| Pyodide
    Worker -->|"runPythonAsync()"| Pyodide
    Pyodide -->|"Output via TTY"| Worker
    Worker -->|"postMessage(WorkerResponse)"| Frontend
    Frontend -->|"Display Results"| User
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/app.tsx:23-56]()

## Message Types and Data Structures

Communication between the main thread and web worker is facilitated through a set of defined message types.

### Main Thread to Worker Messages

The main thread sends a single message type to the worker:

| Message Type | Purpose | Structure |
|--------------|---------|-----------|
| `RunCode` | Initiates Python code execution | `{ files: CodeFile[] }` |

### Worker to Main Thread Messages

The worker sends several types of messages to the main thread, all implementing the `WorkerResponse` type:

| Message Type | Purpose | Structure |
|--------------|---------|-----------|
| `Print` | Streams output from Python execution | `{ kind: 'print', data: Uint8Array[] }` |
| `Message` | Provides status updates or errors | `{ kind: 'status'/'error'/'installed', message: string }` |
| `Versions` | Reports Python/Pyodide versions | `{ kind: 'versions', python: string, pyodide: string }` |
| `EndRun` | Signals completion of execution | `{ kind: 'end' }` |

```mermaid
classDiagram
    class WorkerResponse {
        <<type>>
    }
    class Print {
        kind: "print"
        data: Uint8Array[]
    }
    class Message {
        kind: "status" | "error" | "installed"
        message: string
    }
    class Versions {
        kind: "versions"
        python: string
        pyodide: string
    }
    class EndRun {
        kind: "end"
    }
    class RunCode {
        files: CodeFile[]
    }
    class CodeFile {
        name: string
        content: string
        activeIndex: number
    }
    
    WorkerResponse <|-- Print
    WorkerResponse <|-- Message
    WorkerResponse <|-- Versions
    WorkerResponse <|-- EndRun
    RunCode -- CodeFile : contains
```

Sources: [src/frontend/src/types.d.ts:1-29]()

## Complete Communication Flow Sequence

This diagram illustrates the complete sequence of communication between the main thread and web worker during code execution.

```mermaid
sequenceDiagram
    participant App as "app.tsx (Main Thread)"
    participant Worker as "worker.ts (Web Worker)"
    participant Pyodide as "Pyodide Runtime"
    
    App->>Worker: postMessage({files: CodeFile[]})
    Worker->>App: {kind: "status", message: "Starting Python..."}
    Worker->>Pyodide: loadPyodide()
    Worker->>App: {kind: "versions", python: "x.y.z", pyodide: "x.y.z"}
    Worker->>Pyodide: setupStreams()
    Worker->>Pyodide: preparePyEnv.prepare_env(files)
    Worker->>App: {kind: "status", message: "Installing dependencies..."}
    Worker->>App: {kind: "installed", message: "..."}
    Worker->>App: {kind: "status", message: "running code..."}
    Worker->>Pyodide: runPythonAsync(activeFile.content)
    
    loop During execution
        Pyodide->>Worker: put_char() / fsync()
        Worker->>App: {kind: "print", data: chunks}
    end
    
    alt Success
        Worker->>App: {kind: "status", message: "ran code in XXms"}
    else Error
        Worker->>App: {kind: "error", message: formatError(err)}
    end
    
    Worker->>App: {kind: "end"}
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/app.tsx:23-56]()

## Code Execution Flow

When the user triggers code execution, the following process occurs:

1. The main thread posts a `RunCode` message to the worker
2. The worker initializes Pyodide if needed
3. The worker prepares the Python environment and installs dependencies
4. The worker executes the active Python file
5. Output is streamed back to the main thread as it's generated
6. Status updates and errors are communicated back to the main thread
7. The worker sends an `EndRun` message to signal completion

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/worker.ts:15-60]()

## Output Streaming Mechanism

A key feature of pydantic.run is the ability to stream output from Python execution back to the UI in real-time. This is accomplished through a custom TTY implementation.

```mermaid
flowchart TD
    PyodideExec["Python Code Execution"]
    -->|"stdout/stderr write"| TTYOps["TTY put_char/fsync"]
    -->|"Buffer chunks"| WorkerChunks["worker.ts: chunks array"]
    -->|"postMessage periodically"| AppHandler["app.tsx: worker.onmessage"]
    -->|"TextDecoder.decode()"| Decoder["Decode UTF-8 bytes"]
    -->|"ansiConverter.toHtml()"| ANSIConverter["Convert ANSI to HTML"]
    -->|"setOutputHtml()"| OutputDisplay["Update output element"]
```

When Python code writes to `stdout` or `stderr`:

1. The custom TTY implementation in the worker captures the output bytes
2. Output is collected in chunks and buffered
3. Chunks are periodically sent to the main thread (every 100ms or on buffer flush)
4. The main thread decodes the bytes to text
5. ANSI escape sequences are converted to HTML formatting
6. The formatted HTML is displayed in the output element

Sources: [src/frontend/src/worker.ts:126-188](), [src/frontend/src/app.tsx:22-54]()

## Error Handling

Errors during Python execution are captured and formatted before being sent back to the main thread.

```mermaid
flowchart TD
    PyodideError["Python Error"]
    -->|"catch(err)"| WorkerCatch["worker.ts error handler"]
    -->|"formatError(err)"| Formatter["Error formatter"]
    -->|"postMessage"| ErrorMsg["{kind: 'error', message: string}"]
    -->|"worker.onmessage"| AppHandler["app.tsx message handler"]
    -->|"Update UI"| OutputDisplay["Display error in output"]
```

The error formatter:
1. Converts Python errors to readable messages
2. Removes internal Pyodide stack frames
3. Adds helpful context for platform-specific issues

Sources: [src/frontend/src/worker.ts:52-70](), [src/frontend/src/app.tsx:32-34]()

## Performance Timing

The system tracks and reports execution time for various phases:

1. Python startup time
2. Dependency installation time
3. Code execution time

These timings are sent back to the main thread as status messages and displayed to the user.

Sources: [src/frontend/src/worker.ts:19-52](), [src/frontend/src/worker.ts:73-86]()

## Message Processing in Main Thread

The main thread handles messages from the worker through the `onmessage` event handler in `app.tsx`.

```mermaid
flowchart TD
    WorkerMsg["Worker Message"]
    -->|"worker.onmessage"| Handler["Message Handler"]
    
    Handler -->|"kind: 'print'"| PrintHandler["Process output chunks"]
    Handler -->|"kind: 'status'"| StatusHandler["Update status message"]
    Handler -->|"kind: 'error'"| ErrorHandler["Display error message"]
    Handler -->|"kind: 'installed'"| InstalledHandler["Show installed dependencies"]
    Handler -->|"kind: 'end'"| EndHandler["Set running state to false"]
    Handler -->|"kind: 'versions'"| VersionsHandler["Display Python/Pyodide versions"]
    
    PrintHandler --> OutputUpdate["Update terminal output"]
    StatusHandler --> StatusUpdate["Update status display"]
    ErrorHandler --> OutputUpdate
    InstalledHandler --> DependencyUpdate["Update dependency display"]
    EndHandler --> RunningUpdate["Update run button state"]
    VersionsHandler --> VersionUpdate["Update version display"]
```

Sources: [src/frontend/src/app.tsx:23-56]()

## Summary

The data flow in pydantic.run follows a well-defined pattern of communication between the main thread and web worker, with the worker handling Python execution through Pyodide. This architecture allows for responsive UI interaction while performing computationally intensive tasks, with a robust message protocol for status updates, output streaming, and error reporting.

---

