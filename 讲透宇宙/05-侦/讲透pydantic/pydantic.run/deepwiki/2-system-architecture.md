<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic.run · page 2 System Architecture · fetched 2026-11-25 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



## Purpose and Scope

This document describes the overall architecture of pydantic.run, a Python browser sandbox that allows users to write, run, and share Python code directly in the browser. It covers the high-level system design, key components, and their interactions. For more specific details about individual components, see the following pages:

- For details on the frontend UI components, see [Frontend Architecture](#2.1)
- For in-depth information on Python execution, see [Python Execution System](#2.2)
- For information on how code is saved and shared, see [Code Persistence System](#2.3)

## High-Level Architecture Overview

pydantic.run is built around a browser-based architecture that executes Python code directly in the browser using Pyodide, a WebAssembly port of the Python interpreter. This eliminates the need for server-side execution and allows code to run entirely on the client side.

### System Components Diagram

```mermaid
graph TD
    User(["User"])
    
    subgraph "Browser Environment"
        Frontend["Frontend Application<br>(app.tsx)"]
        Worker["Web Worker<br>(worker.ts)"]
        PyodideRuntime["Pyodide Runtime<br>(Python + WASM)"]
        LocalStorage["Browser LocalStorage<br>(code storage)"]
        
        Frontend -- "runCode(files)" --> Worker
        Worker -- "postMessage(response)" --> Frontend
        Worker -- "loadPyodide()" --> PyodideRuntime
        Frontend -- "read/write" --> LocalStorage
    end
    
    subgraph "Cloud Infrastructure"
        CloudflareWorker["Cloudflare Worker API"]
        R2Storage["Cloudflare R2 Storage<br>(code persistence)"]
        
        CloudflareWorker --> R2Storage
    end
    
    User --> Frontend
    Frontend -- "HTTP requests" --> CloudflareWorker
```

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/worker.ts:15-60](), [README.md:7-7]()

### Core Systems

The pydantic.run architecture consists of three primary systems:

1. **Frontend System**: Manages the user interface, code editing, and interactions
2. **Python Execution System**: Handles code execution through a web worker and Pyodide
3. **Code Persistence System**: Manages saving, loading, and sharing code snippets

## Python Execution Architecture

The Python execution architecture is built around a web worker that runs Pyodide to isolate Python execution from the main UI thread. This prevents the UI from freezing during code execution and provides a clean separation of concerns.

### Python Execution Flow Diagram

```mermaid
sequenceDiagram
    participant App as "App Component<br>(app.tsx)"
    participant Worker as "Web Worker<br>(worker.ts)"
    participant Pyodide as "Pyodide Runtime"
    participant PrepareEnv as "prepare_env.py"
    
    App->>Worker: runCode({files})
    Worker->>App: {kind: "status", message: "Starting..."}
    
    Worker->>Pyodide: loadPyodide()
    Pyodide-->>Worker: PyodideInterface
    Worker->>App: {kind: "versions", python: "x.y.z", pyodide: "x.y.z"}
    
    Worker->>PrepareEnv: prepare_env(files)
    Note over PrepareEnv: Install dependencies
    PrepareEnv-->>Worker: {kind: "success", message: "packages"}
    Worker->>App: {kind: "installed", message: "packages"}
    
    Worker->>App: {kind: "status", message: "running code..."}
    Worker->>Pyodide: runPythonAsync(code)
    
    Pyodide-->>Worker: Output chunks
    Worker->>App: {kind: "print", data: Uint8Array[]}
    
    Pyodide-->>Worker: Execution result
    Worker->>App: {kind: "status", message: "ran code in Xms"}
    Worker->>App: {kind: "end"}
```

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/worker.ts:15-60]()

## Worker and Pyodide Integration

The web worker is responsible for initializing Pyodide, preparing the Python environment, and executing code. It communicates with the main thread using message passing.

### Worker Component Diagram

```mermaid
classDiagram
    class AppComponent {
        +runCode(files: CodeFile[])
        +worker: Worker
        +outputHtml: string
        +status: string
    }
    
    class WebWorker {
        +onmessage(event)
        +postMessage(response)
        +getPyodideEnv(): PyodideEnv
        +setupStreams(pyodide)
        +formatError(err): string
    }
    
    class PyodideInterface {
        +runPythonAsync(code, options)
        +pyimport(module)
        +toPy(obj)
    }
    
    class PrepareEnv {
        +prepare_env(files): PrepareResponse
    }
    
    AppComponent --> WebWorker: creates
    WebWorker --> PyodideInterface: loads
    WebWorker --> PrepareEnv: imports
    
    note for WebWorker "Defined in worker.ts"
    note for AppComponent "Defined in app.tsx"
    note for PrepareEnv "Defined in prepare_env.py"
```

Sources: [src/frontend/src/worker.ts:15-123](), [src/frontend/src/app.tsx:11-65]()

### Worker Initialization and Code Execution

The web worker is initialized when the app mounts and handles Python code execution through a series of steps:

1. **Environment Setup**: The worker loads Pyodide and sets up the Python environment
2. **Dependency Management**: Dependencies are resolved and installed using micropip
3. **Code Execution**: The Python code is executed in the Pyodide runtime
4. **Output Handling**: Output from the Python code is streamed back to the main thread

```mermaid
graph TD
    A["onMount()"] --> B["Create Worker"]
    B --> C["Set onmessage handler"]
    
    D["runCode(files)"] --> E["postMessage({files})"]
    
    F["Worker.onmessage"] --> G["Initialize Pyodide"]
    G --> H["preparePyEnv.prepare_env(files)"]
    H --> I["Install dependencies"]
    I --> J["Find active file"]
    J --> K["pyodide.runPythonAsync(code)"]
    K --> L["Post results to main thread"]
    
    subgraph "Main Thread (app.tsx)"
        A
        B
        C
        D
        E
    end
    
    subgraph "Web Worker (worker.ts)"
        F
        G
        H
        I
        J
        K
        L
    end
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/app.tsx:21-56]()

## Dependency Management System

One of the key features of pydantic.run is its ability to automatically detect and install Python dependencies. This is handled by the `prepare_env.py` module, which is loaded by the worker.

### Dependency Resolution Flow

```mermaid
graph TD
    A["Code with imports"] --> B{"Has PEP 723 metadata?"}
    B -- Yes --> C["Extract dependencies from metadata"]
    B -- No --> D["Analyze import statements"]
    
    C --> E["micropip.install(dependencies)"]
    D --> E
    
    E --> F["Return installed packages"]
    F --> G["Report to main thread"]
    
    subgraph "prepare_env.py"
        B
        C
        D
        E
        F
    end
    
    subgraph "worker.ts"
        A
        G
    end
```

Sources: [src/frontend/src/worker.ts:26-38](), [README.md:11-58]()

## Communication Protocol

Communication between the main thread and the web worker is handled via message passing. The worker sends various types of messages to update the UI with execution status, output, and errors.

### Message Types Table

| Message Type | Direction | Purpose | Code Reference |
|--------------|-----------|---------|----------------|
| `RunCode` | Main → Worker | Send code files to execute | [src/frontend/src/app.tsx:58-65]() |
| `status` | Worker → Main | Update execution status | [src/frontend/src/worker.ts:23-39]() |
| `print` | Worker → Main | Stream output chunks | [src/frontend/src/worker.ts:182-184]() |
| `error` | Worker → Main | Report execution errors | [src/frontend/src/worker.ts:56-57]() |
| `installed` | Worker → Main | Report installed dependencies | [src/frontend/src/worker.ts:35-35]() |
| `versions` | Worker → Main | Report Python/Pyodide versions | [src/frontend/src/worker.ts:106-110]() |
| `end` | Worker → Main | Signal execution completion | [src/frontend/src/worker.ts:59-59]() |

Sources: [src/frontend/src/worker.ts:15-188](), [src/frontend/src/app.tsx:23-56]()

## Output Handling

Output from Python code execution is streamed from the worker to the main thread as it becomes available. The output is processed to handle ANSI escape codes and convert them to HTML for display.

```mermaid
graph TD
    A["Python print()"] --> B["TTY put_char"]
    B --> C["Accumulate chunks"]
    C --> D["postMessage({kind: 'print', data: chunks})"]
    D --> E["Main thread receives data"]
    E --> F["decoder.decode(chunk)"]
    F --> G["Process ANSI codes"]
    G --> H["Set HTML output"]
    
    subgraph "Output Processing"
        F
        G
        H
    end
    
    subgraph "Web Worker"
        A
        B
        C
        D
    end
    
    subgraph "Main Thread"
        E
    end
```

Sources: [src/frontend/src/worker.ts:149-184](), [src/frontend/src/app.tsx:24-54]()

## Cloud Infrastructure

While code execution happens entirely in the browser, pydantic.run uses Cloudflare's infrastructure for code persistence.

```mermaid
graph TD
    A["Code Save Request"] --> B["Cloudflare Worker API"]
    B --> C["Generate unique key"]
    C --> D["Store code in R2"]
    D --> E["Return read/write keys"]
    
    F["Code Load Request"] --> G["Fetch from R2"]
    G --> H["Return code files"]
    
    subgraph "Browser"
        A
        F
    end
    
    subgraph "Cloudflare Infrastructure"
        B
        C
        D
        E
        G
        H
    end
```

Sources: [README.md:7-7](), [README.md:60-96]()

## Summary

The pydantic.run architecture is designed to provide a seamless Python sandbox experience directly in the browser. By leveraging Pyodide and web workers, it enables Python code execution without requiring server-side processing. The system efficiently manages dependencies, handles code execution, and provides a responsive user interface.

The architecture is organized into three main systems:
1. Frontend UI system for user interaction
2. Python execution system for running code in the browser
3. Code persistence system for saving and sharing code snippets

Each of these systems is designed to work independently but communicate effectively to provide a cohesive user experience.

---

