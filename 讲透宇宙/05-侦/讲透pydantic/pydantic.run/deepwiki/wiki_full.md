# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)

</details>



This document provides a technical overview of pydantic.run, a browser-based Python sandbox built on Pyodide. The system enables users to write, execute, and share Python code entirely within a web browser. This page covers the high-level architecture, key components, and core functionality of the pydantic.run system. For detailed information about specific subsystems, refer to [System Architecture](#2).

Sources: [README.md:1-7]()

## Purpose and Scope

Pydantic.run serves as a demonstration platform for key Pydantic ecosystem technologies:
- [Pydantic](https://docs.pydantic.dev)
- [PydanticAI](https://ai.pydantic.dev)
- [Pydantic Logfire](https://docs.pydantic.dev/logfire)

The system allows developers to write Python code, automatically handles dependency installation, and executes the code directly in the browser using WebAssembly technology. Code can optionally be saved to Cloudflare R2 storage for sharing and future reference, with a retention period of one year.

Sources: [README.md:3-7]()

## System Architecture

The pydantic.run system consists of two main environments: the browser environment where code execution happens and the cloud infrastructure for code persistence.

```mermaid
flowchart TD
    subgraph "Browser Environment"
        Frontend["Frontend Application
        (app.tsx, editor.tsx)"]
        Worker["Web Worker
        (worker.ts)"]
        PyodideRuntime["Pyodide Runtime
        (Python/WASM)"]
        
        Frontend -- "RunCode Messages" --> Worker
        Worker -- "Status/Output Messages" --> Frontend
        Worker -- "Python Execution" --> PyodideRuntime
        PyodideRuntime -- "Execution Results" --> Worker
    end
    
    subgraph "Cloud Infrastructure"
        CloudflareWorker["Cloudflare Worker
        (API Endpoints)"]
        R2Storage["Cloudflare R2 Storage
        (Code Persistence)"]
        
        CloudflareWorker -- "Store/Retrieve" --> R2Storage
    end
    
    User(["User"]) -- "Interaction" --> Frontend
    Frontend -- "Save/Load Code" --> CloudflareWorker
```

**Key characteristics:**
- All Python code runs client-side in the browser using Pyodide (WebAssembly)
- No server-side code execution, improving security and reducing backend complexity
- Optional code persistence using Cloudflare infrastructure
- Communication between frontend and execution environment occurs via Web Worker messages

Sources: [README.md:3-7]()

## System Components

Pydantic.run consists of three primary subsystems:

```mermaid
flowchart TD
    subgraph "Frontend UI System"
        App["App (app.tsx)"]
        Editor["Editor (editor.tsx)"]
        MonacoEditor["Monaco Editor"]
        Tabs["Tabs Component"]
        
        App --> Editor
        Editor --> MonacoEditor
        Editor --> Tabs
    end
    
    subgraph "Python Execution System"
        Worker["Web Worker (worker.ts)"]
        Pyodide["Pyodide Runtime"]
        DependencyManager["Dependency Manager
        (prepare_env.py)"]
        
        Worker --> Pyodide
        Pyodide --> DependencyManager
    end
    
    subgraph "Code Persistence System"
        Store["Store (store.ts)"]
        CloudflareAPI["Cloudflare API"]
        R2Storage["R2 Storage"]
        
        Store --> CloudflareAPI
        CloudflareAPI --> R2Storage
    end
    
    Frontend["Frontend UI System"] --> Worker
    Frontend --> Store
```

### 1. Frontend UI System
The user interface for code editing, file management, and execution control. Built using React components and Monaco Editor for code editing.

### 2. Python Execution System
Manages the initialization of Pyodide, Python code execution, and dependency installation. Communication with the main thread happens through a Web Worker to maintain UI responsiveness.

### 3. Code Persistence System
Handles saving, loading, and sharing code snippets through Cloudflare infrastructure. Manages sandbox creation and provides URL-based access to stored code.

Sources: [README.md:11-60]()

## Code Execution and Dependency Management

Pydantic.run handles dependency management automatically when code is executed. Dependencies can be specified in two ways:

1. **Inferred from imports**: The system analyzes import statements to determine required packages.
2. **Explicit metadata definition**: Using PEP 723 inline script metadata to declare dependencies.

```mermaid
sequenceDiagram
    participant Editor as "Editor Component"
    participant Worker as "Web Worker"
    participant Pyodide as "Pyodide Runtime"
    participant DependencyResolver as "Dependency Resolver"
    
    Editor->>Worker: RunCode {files: CodeFile[]}
    Worker->>Editor: Status: "Starting..."
    Worker->>Pyodide: Initialize (if needed)
    Worker->>Editor: Version Info
    
    Worker->>DependencyResolver: Analyze Code
    
    alt Has PEP 723 Metadata
        DependencyResolver->>DependencyResolver: Extract dependencies from metadata
    else No Metadata
        DependencyResolver->>DependencyResolver: Infer dependencies from imports
    end
    
    Worker->>Editor: Status: "Installing dependencies"
    Worker->>Pyodide: Install via micropip
    Worker->>Editor: Status: "Installed dependencies"
    
    Worker->>Editor: Status: "Running code"
    Worker->>Pyodide: Execute Python code
    
    loop During execution
        Pyodide->>Worker: Output chunks
        Worker->>Editor: Print output
    end
    
    alt Success
        Worker->>Editor: Status: "Ran code in Xms"
    else Error
        Worker->>Editor: Error details
    end
    
    Worker->>Editor: End signal
```

### Dependency Resolution Methods

1. **Inferred from imports**:
   When no explicit metadata is provided, the system analyzes import statements to determine required packages.
   
2. **Inline script metadata (PEP 723)**:
   Dependencies can be explicitly defined using comments at the top of the file:
   ```python
   # /// script
   # dependencies = ["package1", "package2>=1.0"]
   # ///
   ```
   
   This approach allows:
   - Using dependencies not directly imported in the code
   - Pinning specific versions for non-binary packages
   - More explicit control over the execution environment

Sources: [README.md:11-58]()

## Code Persistence and Sharing

Pydantic.run provides mechanisms for saving and sharing code:

```mermaid
flowchart TD
    A["User Edits Code"] --> B["Editor Updates CodeFile"]
    B --> C{"Auto-save Enabled?"}
    C -->|"Yes"| D["Debounced Save"]
    C -->|"No"| E["Manual Save"]
    
    D --> F["store() Function"]
    E --> F
    
    F --> G{"Has readKey?"}
    G -->|"Yes"| H{"Has writeKey?"}
    G -->|"No"| I["Create New Sandbox"]
    
    H -->|"Yes"| J["Update Existing Sandbox"]
    H -->|"No"| I
    
    I --> K["Store writeKey in localStorage"]
    I --> L["Update URL with New readKey"]
    
    J --> M["Update Content in R2 Storage"]
```

### CodeFile Structure
Each file in the system is represented by a `CodeFile` object with the following properties:
- `name`: String identifier for the file
- `content`: The actual code content 
- `activeIndex`: Optional numeric value indicating tab selection priority

### Programmatic Sandbox Creation
The system provides an API endpoint for programmatically creating sandboxes:
- Endpoint: `https://pydantic.run/new`
- Method: GET
- Parameter: `files` (JSON array of CodeFile objects)
- Response: 302 redirect to newly created sandbox

This allows external applications to generate sandboxes with pre-populated code for demonstration or sharing purposes.

Sources: [README.md:60-96]()

## Summary

Pydantic.run provides a fully client-side Python execution environment in the browser, enabling code execution without server-side processing. The system handles dependency management automatically and offers code persistence through Cloudflare infrastructure. Its primary purpose is demonstrating the Pydantic ecosystem, but it serves as a general-purpose Python sandbox for experimentation and code sharing.

For more detailed information about specific components, refer to:
- [System Architecture](#2) for a deeper dive into system design
- [Core Components](#3) for details about implementation specifics
- [Data Flow and Communication](#4) for process flows and interactions
- [Development Guide](#5) for contributor information

---

# Page: System Architecture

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

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/editor.tsx](src/frontend/src/editor.tsx)
- [src/frontend/src/style.scss](src/frontend/src/style.scss)

</details>



This document details the frontend architecture of pydantic.run, focusing on the user interface components, their hierarchy, state management, and key interactions. The frontend is built using SolidJS, a reactive JavaScript library, and is responsible for providing the code editing experience and displaying Python execution results.

For information about how Python code is executed in the browser, see [Python Execution System](#2.2). For details on how code is saved and shared, see [Code Persistence System](#2.3).

## Component Structure

The frontend follows a component-based architecture with clear separation of concerns. Below is a diagram showing the main components and their relationships:

```mermaid
graph TD
    subgraph "Main Application"
        App["App Component"] --> Header["Header"]
        App --> MainSection["Main Section"]
        App --> Worker["Worker Interface"]
    end
    
    subgraph "MainSection"
        MainSection --> EditorCol["Editor Column"]
        MainSection --> OutputCol["Output Column"]
    end
    
    subgraph "EditorCol"
        EditorCol --> TabsComponent["Tabs Component"]
        EditorCol --> MonacoEditor["Monaco Editor"]
        EditorCol --> FooterControls["Footer Controls"]
    end
    
    subgraph "OutputCol"
        OutputCol --> StatusDisplay["Status Display"]
        OutputCol --> InstalledDeps["Installed Dependencies"]
        OutputCol --> TerminalOutput["Terminal Output"]
        OutputCol --> VersionInfo["Version Info"]
    end
    
    Worker <-.-> PyodideRuntime["Python Execution System"]
    FooterControls --> Store["Code Persistence System"]
```

Sources: [src/frontend/src/app.tsx:11-91](), [src/frontend/src/editor.tsx:13-205]()

## UI Layout

The user interface uses a responsive design with a two-column layout on desktop (code editor on the left, output on the right) that switches to a vertical layout on mobile devices.

```mermaid
graph TD
    subgraph "UI Layout"
        MainContainer["main (100% height/width)"] --> Header["header (app title and links)"]
        MainContainer --> Section["section (flex container)"]
    end
    
    subgraph "Section (Two-Column Layout)"
        Section --> EditorColumn["Editor Column (.col)"]
        Section --> OutputColumn["Output Column (.col)"]
    end
    
    subgraph "EditorColumn"
        EditorColumn --> Tabs[".tabs (file management)"]
        EditorColumn --> EditorInstance[".editor (Monaco editor)"]
        EditorColumn --> Footer["footer (controls)"]
    end
    
    subgraph "Footer"
        Footer --> SaveToggle["Save Toggle"]
        Footer --> ForkButton["Fork Button"]
        Footer --> RunButton["Run Button"]
    end
    
    subgraph "OutputColumn"
        OutputColumn --> StatusMsg[".status (execution status)"]
        OutputColumn --> InstalledPackages[".installed (dependencies)"]
        OutputColumn --> OutputDisplay[".output (execution results)"]
        OutputColumn --> VersionsInfo["Versions (Python/Pyodide info)"]
    end
```

Sources: [src/frontend/src/style.scss:10-205](), [src/frontend/src/app.tsx:68-90](), [src/frontend/src/editor.tsx:155-204]()

## Component Responsibilities

### App Component
The App component (`app.tsx`) serves as the entry point and orchestrates the main application flow:
- Sets up communication with the web worker
- Manages global state (running status, output, etc.)
- Renders the main UI layout
- Processes and displays output from Python execution

### Editor Component
The Editor component (`editor.tsx`) handles all code editing functionality:
- Manages file tabs and content
- Integrates with Monaco Editor
- Provides controls for running code, saving, and forking
- Implements autosave functionality
- Handles file switching and tab management

Sources: [src/frontend/src/app.tsx:11-91](), [src/frontend/src/editor.tsx:13-205]()

## State Management

The application uses SolidJS's reactive state management through `createSignal` hooks. Below is a diagram showing the main state elements and their flow:

```mermaid
flowchart TD
    subgraph "App Component"
        AppState["App State"] --> Status["status (execution status)"]
        AppState --> Running["running (boolean)"]
        AppState --> Installed["installed (dependencies)"]
        AppState --> OutputHtml["outputHtml (terminal output)"]
        AppState --> Versions["versions (Python/Pyodide)"]
    end
    
    subgraph "Editor Component"
        EditorState["Editor State"] --> Files["files (CodeFile[])"]
        EditorState --> SaveActive["saveActive (boolean)"]
        EditorState --> SaveStatus["saveStatus (string)"]
        EditorState --> ShowSave["showSave (boolean)"]
        EditorState --> ShowFork["showFork (boolean)"]
    end
    
    Worker["Worker Events"] --> AppState
    Editor["Editor Actions"] --> RunCode["runCode(files)"]
    RunCode --> Worker
    EditorState --> Store["store(files, fork)"]
    Store --> CloudStorage["Code Persistence System"]
```

State updates follow a unidirectional flow:
1. User interactions trigger state changes
2. State changes trigger re-renders of affected components
3. The worker sends messages that update app state
4. State persistence happens through the store module

Sources: [src/frontend/src/app.tsx:12-16](), [src/frontend/src/editor.tsx:14-20]()

## Key Interactions

### Code Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant App
    participant Worker
    participant Python as "Pyodide Runtime"
    
    User->>Editor: Edit code
    User->>Editor: Click Run button
    Editor->>Editor: updateFiles(editor.getValue())
    Editor->>App: runCode(files)
    Editor->>Editor: save(files)
    App->>App: setRunning(true)
    App->>App: setStatus("Starting Python...")
    App->>App: Clear output
    App->>Worker: postMessage({files})
    Worker->>Python: Execute code
    loop During Execution
        Python-->>Worker: Output chunks
        Worker-->>App: onmessage({kind: "print", data})
        App-->>App: Update outputHtml
    end
    Worker-->>App: onmessage({kind: "end"})
    App->>App: setRunning(false)
```

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/editor.tsx:95-99](), [src/frontend/src/app.tsx:22-56]()

### Code Saving Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant Store as "store.ts"
    participant Cloud as "Cloudflare API"
    
    User->>Editor: Toggle Save switch
    Editor->>Editor: toggleSave(enabled)
    Editor->>Editor: updateFiles(editor.getValue())
    Editor->>Store: store(files, false)
    Store->>Cloud: Store files
    Cloud-->>Store: Response
    Store-->>Editor: Result
    Editor->>Editor: setSaveStatus(result.message)
    Editor->>Editor: Update UI (fade effect)
```

Sources: [src/frontend/src/editor.tsx:55-84](), [src/frontend/src/editor.tsx:101-106]()

## Code File Management

The application manages multiple code files through a tab-based interface. Each file is represented by a `CodeFile` object with the following structure:

```typescript
interface CodeFile {
  name: string;      // File name
  content: string;   // File content
  activeIndex: number; // Used for tab ordering
}
```

File operations include:
- Adding new files (`addFile`)
- Switching between files (`changeFile`)
- Closing files (`closeFile`)
- Auto-saving file content

The active file is determined by finding the highest `activeIndex` value among the files.

Sources: [src/frontend/src/editor.tsx:113-153](), [src/frontend/src/editor.tsx:20](), [src/frontend/src/editor.tsx:4]()

## Monaco Editor Integration

The application uses Monaco Editor (the editor that powers VS Code) for code editing. The editor is integrated through a wrapper class in `monacoEditor.ts`. Key features include:

- Syntax highlighting for Python
- Keyboard shortcuts for common actions:
  - Ctrl+Enter to run code
  - Ctrl+S to save changes
- Content change tracking for autosave functionality

The Monaco Editor is initialized with the active file's content and updated when files are switched.

Sources: [src/frontend/src/editor.tsx:27-52](), [src/frontend/src/editor.tsx:121]()

## Responsive Design

The UI adapts to different screen sizes using CSS media queries. On smaller screens (below 800px width), the layout changes from a horizontal two-column design to a vertical layout.

```mermaid
graph TD
    subgraph "Desktop Layout (>800px)"
        dMain["main container"] --> dSection["section (flex row)"]
        dSection --> dEditor["Editor Column (50%)"]
        dSection --> dOutput["Output Column (50%)"]
    end
    
    subgraph "Mobile Layout (≤800px)"
        mMain["main container"] --> mSection["section (flex column)"]
        mSection --> mEditor["Editor Column (top)"]
        mSection --> mOutput["Output Column (bottom)"]
    end
```

Sources: [src/frontend/src/style.scss:34-43]()

## Frontend to Worker Communication

Communication between the frontend and the web worker uses a message-based protocol:

```mermaid
classDiagram
    class RunCode {
        <<interface>>
        files: CodeFile[]
    }
    
    class WorkerResponse {
        <<interface>>
        kind: string
    }
    
    class PrintResponse {
        <<interface>>
        kind: "print"
        data: Uint8Array[]
    }
    
    class StatusResponse {
        <<interface>>
        kind: "status"
        message: string
    }
    
    class ErrorResponse {
        <<interface>>
        kind: "error"
        message: string
    }
    
    class InstalledResponse {
        <<interface>>
        kind: "installed"
        message: string
    }
    
    class VersionsResponse {
        <<interface>>
        kind: "versions"
        python: string
        pyodide: string
    }
    
    WorkerResponse <|-- PrintResponse
    WorkerResponse <|-- StatusResponse
    WorkerResponse <|-- ErrorResponse
    WorkerResponse <|-- InstalledResponse
    WorkerResponse <|-- VersionsResponse
```

Worker messages are processed in the `onmessage` handler in the App component, which updates the UI accordingly based on the message type.

Sources: [src/frontend/src/app.tsx:22-56](), [src/frontend/src/app.tsx:6]()

## Summary

The frontend architecture of pydantic.run provides a clean, responsive interface for editing and executing Python code directly in the browser. It uses a component-based design with SolidJS for reactivity, Monaco Editor for code editing, and a web worker for isolating Python execution. The UI is designed to be intuitive, with features like file tabs, execution status indicators, and terminal output display.

This architecture enables a seamless code editing and execution experience without requiring server-side processing for the Python code execution itself, as all execution happens in the browser through Pyodide.

---

# Page: Python Execution System

# Python Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/default_code.py](src/frontend/src/default_code.py)
- [src/frontend/src/prepare_env.py](src/frontend/src/prepare_env.py)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



This document details the Python Execution System in pydantic.run, which is responsible for running Python code directly in the browser using Pyodide (a WebAssembly port of Python). The system handles initializing the Python environment, resolving dependencies, executing user code, and streaming output back to the UI. For information about how the UI interacts with this system, see [Frontend Architecture](#2.1), and for details about code storage and sharing, see [Code Persistence System](#2.3).

## System Overview

The Python Execution System is built around a web worker that loads and manages the Pyodide runtime, executes Python code, and communicates with the main thread. This architecture isolates the potentially heavy Python execution from the main thread, ensuring the UI remains responsive during computation.

```mermaid
flowchart TD
    subgraph "Main Thread"
        UI["Frontend UI"]
    end
    
    subgraph "Python Execution System"
        Worker["Web Worker (worker.ts)"]
        Pyodide["Pyodide Runtime"]
        PrepareEnv["prepare_env.py"]
        
        Worker --> |"Initializes"| Pyodide
        Worker --> |"Loads"| PrepareEnv
        Pyodide --> |"Executes"| PrepareEnv
    end
    
    UI <--> |"Send code/Receive output"| Worker
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/app.tsx:58-65]()

## Execution Flow

The following sequence diagram illustrates the complete flow from code submission to output display:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend (app.tsx)"
    participant Worker as "Web Worker (worker.ts)"
    participant Pyodide as "Pyodide Runtime"
    participant PrepareEnv as "prepare_env.py"
    
    Frontend->>Worker: Send code files (RunCode message)
    Worker->>Frontend: Status: "Starting Python..."
    Worker->>+Pyodide: Initialize Pyodide
    Pyodide-->>-Worker: Return initialized runtime
    Worker->>Frontend: Send Python/Pyodide versions
    
    Worker->>+PrepareEnv: Call prepare_env() with files
    PrepareEnv->>PrepareEnv: Write files to virtual filesystem
    PrepareEnv->>PrepareEnv: Find dependencies (PEP 723 or imports)
    PrepareEnv->>+Pyodide: Install dependencies via micropip
    Pyodide-->>-PrepareEnv: Dependencies installed
    PrepareEnv->>PrepareEnv: Apply patches/workarounds
    PrepareEnv-->>-Worker: Return Success/Error
    
    alt Dependency installation succeeded
        Worker->>Frontend: Status: "Running code..."
        Worker->>+Pyodide: Execute Python code
        
        loop During execution
            Pyodide-->>Worker: Stream output chunks
            Worker->>Frontend: Send output chunks
        end
        
        Pyodide-->>-Worker: Execution complete
        Worker->>Frontend: Status: "Ran code in Xms"
    else Dependency installation failed
        Worker->>Frontend: Error: dependency error details
    end
    
    Worker->>Frontend: End execution signal
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/prepare_env.py:50-134](), [src/frontend/src/app.tsx:23-55]()

## Key Components

### Web Worker

The Web Worker (`worker.ts`) is the core of the Python execution system. It runs in a separate thread from the UI, preventing Python computation from blocking the interface.

#### Worker Communication Protocol

The worker communicates with the main thread using a well-defined message protocol:

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| `RunCode` | Main → Worker | Includes files to execute |
| `status` | Worker → Main | Status updates |
| `versions` | Worker → Main | Python/Pyodide version info |
| `print` | Worker → Main | Output data chunks |
| `installed` | Worker → Main | Installed dependencies |
| `error` | Worker → Main | Error messages |
| `end` | Worker → Main | Execution complete signal |

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/worker.ts:186-188](), [src/frontend/src/app.tsx:23-55]()

### Pyodide Runtime Initialization

The worker initializes the Pyodide runtime which provides a full Python environment in the browser:

```mermaid
flowchart TD
    A["getPyodideEnv()"] --> B["loadPyodide()"]
    B --> C["setupStreams()"]
    C --> D["Create /tmp/pydantic_run directory"]
    D --> E["Write prepare_env.py to filesystem"]
    E --> F["Import prepare_env module"]
    F --> G["Return Pyodide environment"]
```

Sources: [src/frontend/src/worker.ts:99-124](), [src/frontend/src/worker.ts:126-147]()

#### Stream Handling

The system sets up custom I/O streams to capture Python's stdout and stderr output:

1. Creates custom TTY devices for output
2. Redirects stdin, stdout, and stderr to these devices
3. Captures output chunks and forwards them to the main thread

Sources: [src/frontend/src/worker.ts:126-184]()

### Environment Preparation

The `prepare_env.py` module handles environment setup, including dependency resolution and installation:

#### Dependency Resolution Flow

```mermaid
flowchart TD
    A["prepare_env()"] --> B["Write files to filesystem"]
    B --> C["Find active file"]
    C --> D{"Has PEP 723 metadata?"}
    D -- "Yes" --> E["Extract dependencies from metadata"]
    D -- "No" --> F["Analyze imports with find_imports()"]
    E --> G["Add extra dependencies"]
    F --> G
    G --> H["Install dependencies with micropip"]
    H --> I{"Installation successful?"}
    I -- "Yes" --> J["Return Success"]
    I -- "No" --> K["Return Error"]
```

Sources: [src/frontend/src/prepare_env.py:50-134](), [src/frontend/src/prepare_env.py:176-233]()

#### Dependency Sources

The system can identify dependencies in two ways:

1. **PEP 723 Metadata**: Explicit dependencies declared in script metadata comments
   ```python
   # /// script
   # [dependencies]
   # requests = "*"
   # pydantic = ">=2.0.0"
   # ///
   ```

2. **Import Analysis**: Automatic detection by analyzing import statements in the code

Sources: [src/frontend/src/prepare_env.py:176-208](), [src/frontend/src/prepare_env.py:210-217]()

## Code Execution Process

After environment setup, the actual code execution follows these steps:

1. Find the active file to execute (the file with the highest `activeIndex`)
2. Execute the code using `pyodide.runPythonAsync()`
3. Flush stdout and stderr to ensure all output is captured
4. Send execution time and status back to the main thread

Sources: [src/frontend/src/worker.ts:41-52](), [src/frontend/src/worker.ts:190-191]()

## Error Handling

The system includes comprehensive error handling to present user-friendly error messages:

1. Python errors are captured and formatted to remove internal Pyodide stack frames
2. Browser compatibility errors are detected and appropriate messages are shown
3. Installation errors from micropip are captured and displayed with logs

```mermaid
flowchart TD
    A["Error during execution"] --> B{"Is Python Error?"}
    B -- "Yes" --> C["Remove internal Pyodide frames"]
    B -- "No" --> D["Add browser compatibility note"]
    C --> E["Return formatted error to UI"]
    D --> E
```

Sources: [src/frontend/src/worker.ts:53-58](), [src/frontend/src/worker.ts:62-71](), [src/frontend/src/prepare_env.py:102-109]()

## Output Streaming

The system uses a buffered approach to stream output from Python to the UI:

1. Output is collected in chunks (`Uint8Array` objects)
2. Chunks are periodically sent to the main thread (at least every 100ms)
3. The main thread decodes and renders the output with ANSI color support

This approach provides responsive feedback during long-running operations without overwhelming the UI with too frequent updates.

Sources: [src/frontend/src/worker.ts:149-184](), [src/frontend/src/app.tsx:8-53]()

## Custom Patches and Workarounds

The system includes several patches and workarounds to enhance compatibility:

1. Custom micropip wheel finding for specific packages (e.g., jiter)
2. Extra dependencies added to ensure transitive dependencies work correctly
3. Patch for httpx to prevent debug prints
4. Environment variables for proxying API requests (e.g., OpenAI)

Sources: [src/frontend/src/prepare_env.py:52-74](), [src/frontend/src/prepare_env.py:111-132](), [src/frontend/src/prepare_env.py:137-153](), [src/frontend/src/prepare_env.py:78]()

## System Limitations

The Python Execution System has some inherent limitations:

1. Recursion limit set to 400 to prevent browser crashes
2. Browser compatibility issues (some platforms like iPhones may not support WebAssembly fully)
3. Network access limitations due to browser security restrictions
4. Limited storage space in the browser environment

Sources: [src/frontend/src/prepare_env.py:76](), [src/frontend/src/worker.ts:64-65]()

---

# Page: Code Persistence System

# Code Persistence System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/frontend/src/store.ts](src/frontend/src/store.ts)

</details>



## Purpose and Scope

The Code Persistence System manages how Python code sandboxes are saved, retrieved, and shared in pydantic.run. This document details the storage mechanisms, data flow, and API endpoints that enable users to persist their code snippets to CloudFlare's R2 object storage and retrieve them later. For information about the Python execution environment, see [Python Execution System](#2.2).

## System Overview

The Code Persistence System provides a way to save Python code snippets and share them via unique URLs. When a user chooses to save their code, it's stored in CloudFlare's R2 object storage with a retention period of one year.

```mermaid
flowchart TD
    subgraph "Frontend"
        UI["User Interface"]
        Store["store.ts"]
    end
    
    subgraph "Backend"
        API["Cloudflare Workers API"]
        R2["Cloudflare R2 Storage"]
    end
    
    UI -->|"save code"| Store
    Store -->|"POST /api/store/new or\nPOST /api/store/{readKey}"| API
    API -->|"store data"| R2
    
    Store -->|"GET /api/store/{readKey}"| API
    API -->|"retrieve data"| R2
    
    Browser["Browser localStorage"] <-->|"cache writeKeys\nand content"| Store
```

### Key Components

1. **Frontend Storage Interface (`store.ts`)**: Provides functions to save and retrieve code files
2. **API Endpoints**: Cloudflare Workers that handle storage requests
3. **Storage Backend**: Cloudflare R2 Storage for persisting code files
4. **Browser localStorage**: Caches write keys and content to enable sandbox updates

Sources: [src/frontend/src/store.ts:1-114](), [README.md:7-7]()

### Data Model

The system works with code files represented as `CodeFile` objects:

```mermaid
classDiagram
    class CodeFile {
        name: string
        content: string
        activeIndex: number
    }
    
    class StorageKeys {
        readKey: string
        writeKey: string
    }
    
    class StoreResult {
        message: string
        newSandbox: boolean
    }
```

Each sandbox has:
- **Read Key**: Public identifier used in URLs to access the sandbox
- **Write Key**: Secret key stored in localStorage to authorize updates

Sources: [src/frontend/src/store.ts:1-1](), [src/frontend/src/store.ts:4-12](), [README.md:66-71]()

## Code Storage Flow

The storage process involves checking if a sandbox already exists and determining whether to update it or create a new one.

```mermaid
flowchart TD
    Start[/"User saves code"/] --> CheckReadKey{"URL has\nreadKey?"}
    
    CheckReadKey -->|"Yes"| GetWriteKey["Get writeKey from localStorage"]
    CheckReadKey -->|"No"| CreateNew["Create new sandbox"]
    
    GetWriteKey --> WriteKeyExists{"writeKey\nexists?"}
    WriteKeyExists -->|"Yes\n(and not forking)"| CheckChanged{"Content\nchanged?"}
    WriteKeyExists -->|"No\n(or forking)"| CreateNew
    
    CheckChanged -->|"Yes"| UpdateExisting["Update existing sandbox"]
    CheckChanged -->|"No"| Skip["Skip save\n(no changes)"]
    
    CreateNew --> SaveResponse["Store keys in localStorage"]
    CreateNew --> UpdateURL["Update URL with new readKey"]
    
    UpdateExisting --> CacheContent["Cache content in localStorage"]
    
    UpdateURL --> End[/"Complete"/]
    Skip --> End
    CacheContent --> End
```

### Creating New Sandboxes

When a user saves code for the first time or chooses to fork an existing sandbox:

1. The frontend calls `store()` with the code files
2. A POST request is sent to `/api/store/new`
3. The backend generates new read and write keys
4. The response includes these keys, which are stored in localStorage
5. The URL is updated to `/store/{readKey}`

Sources: [src/frontend/src/store.ts:14-55](), [src/frontend/src/store.ts:30-30](), [src/frontend/src/store.ts:32-38](), [src/frontend/src/store.ts:47-54]()

### Updating Existing Sandboxes

When a user modifies an existing sandbox:

1. The system retrieves the write key from localStorage using the read key from the URL
2. If content has changed, a POST request is sent to `/api/store/{readKey}?writeKey={writeKey}`
3. The updated content is cached in localStorage

Sources: [src/frontend/src/store.ts:19-29](), [src/frontend/src/store.ts:44-46]()

### Forking Sandboxes

Forking creates a new sandbox based on an existing one:

1. The `store()` function is called with `fork=true`
2. This forces the creation of a new sandbox even if a write key exists
3. A new read/write key pair is generated and stored

Sources: [src/frontend/src/store.ts:14-14](), [src/frontend/src/store.ts:21-22]()

## Code Retrieval Flow

```mermaid
flowchart TD
    Start[/"Page Load"/] --> CheckPath{"URL starts with\n/store/?"}
    
    CheckPath -->|"Yes"| ExtractKey["Extract readKey from URL"]
    CheckPath -->|"No"| LoadDefault["Load default code"]
    
    ExtractKey --> FetchStored["Fetch stored files from API"]
    FetchStored --> CheckResponse{"Response\nOK?"}
    
    CheckResponse -->|"Yes"| GetWriteKey["Check for writeKey in localStorage"]
    CheckResponse -->|"404"| LoadDefault
    CheckResponse -->|"Other Error"| ShowError["Show error message"]
    
    GetWriteKey --> SetupEditor["Setup editor with files"]
    LoadDefault --> SetupEditor
    
    GetWriteKey --> CheckWriteKey{"writeKey\nexists?"}
    CheckWriteKey -->|"Yes"| EnableSave["Enable save button"]
    CheckWriteKey -->|"No"| DisableSave["Disable save button"]
    
    EnableSave --> EnableFork["Enable fork button"]
    DisableSave --> EnableFork
```

When loading a page:

1. The application checks if the URL starts with `/store/`
2. If yes, it extracts the read key and fetches the stored files
3. The system then checks if a write key exists to determine if saving is allowed
4. If the URL doesn't contain a read key, default code is loaded

Sources: [src/frontend/src/store.ts:59-96](), [src/frontend/src/store.ts:98-110](), [src/frontend/src/store.ts:112-113]()

## Local Storage Usage

The system uses browser localStorage to maintain persistence state:

| Key Pattern | Purpose | Example |
|-------------|---------|---------|
| `getWriteKey:{readKey}` | Stores write key for sandbox updates | `getWriteKey:abc123` |
| `content:{readKey}` | Caches the last saved content | `content:abc123` |

This approach allows:
- Authorized updates to existing sandboxes
- Skipping unnecessary saves when content hasn't changed
- Maintaining write permission across page reloads

Sources: [src/frontend/src/store.ts:57-57](), [src/frontend/src/store.ts:113-113]()

## API Endpoints

The Code Persistence System interacts with these backend API endpoints:

```mermaid
flowchart LR
    Client["Frontend Client"]
    
    subgraph "API Endpoints"
        Create["POST /api/store/new"]
        Update["POST /api/store/{readKey}?writeKey={writeKey}"]
        Retrieve["GET /api/store/{readKey}"]
        ProgrammaticCreate["GET /pydantic.run/new?files={files}"]
    end
    
    Client -->|"Create new sandbox"| Create
    Client -->|"Update existing sandbox"| Update
    Client -->|"Retrieve sandbox"| Retrieve
    Client -->|"Programmatically create sandbox"| ProgrammaticCreate
    
    ProgrammaticCreate -->|"302 Redirect"| Created["GET /store/{readKey}"]
```

### Programmatic Sandbox Creation

Developers can create sandboxes programmatically by making a GET request to `https://pydantic.run/new` with a `files` parameter:

```
GET https://pydantic.run/new?files=[{"name":"main.py","content":"print('Hello')","activeIndex":1}]
```

The response is a 302 redirect to the newly created sandbox.

Sources: [README.md:60-96]()

## Integration with Other Systems

```mermaid
flowchart TD
    subgraph "Frontend UI"
        Editor["Editor Component"]
        SaveButton["Save Button"]
        ForkButton["Fork Button"]
    end
    
    subgraph "Code Persistence System"
        Store["store.ts"]
        LocalStorage["localStorage"]
    end
    
    subgraph "Backend"
        API["Cloudflare Workers"]
        R2["R2 Storage"]
    end
    
    Editor -->|"CodeFile objects"| Store
    SaveButton -->|"Trigger save"| Store
    ForkButton -->|"Trigger fork"| Store
    
    Store <-->|"Cache keys\nand content"| LocalStorage
    Store -->|"API requests"| API
    API <-->|"Store/Retrieve"| R2
```

The Code Persistence System interfaces with:
1. The Editor component that provides the CodeFile objects to save
2. UI controls that trigger save and fork operations
3. The backend API for actually storing and retrieving the code

Sources: [src/frontend/src/store.ts:1-114]()

## Security Considerations

The system implements a simple security model:
- Read Keys are public and used in URLs
- Write Keys are private and stored only in the user's localStorage
- Updates require the correct Write Key
- Forking is always allowed, creating a new sandbox with new keys

This ensures that only the original creator of a sandbox can modify it, while anyone can view and fork it.

Sources: [src/frontend/src/store.ts:19-22]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/editor.tsx](src/frontend/src/editor.tsx)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



This document provides an overview of the main components that make up the pydantic.run application. It explains the role of each component, their relationships, and how they work together to enable Python code execution in the browser.

For a higher-level understanding of the entire system, see [System Architecture](#2). For detailed explanations of each individual component, see [App Component](#3.1), [Editor Component](#3.2), and [Web Worker and Pyodide Integration](#3.3).

## Component Overview

The pydantic.run application consists of three core components that work together to provide a seamless Python execution environment in the browser:

```mermaid
flowchart TD
    subgraph "Core Components"
        App["App Component"]
        Editor["Editor Component"]
        Worker["Web Worker & Pyodide"]
    end

    User(["User"]) --> App
    App <--> Editor
    App <--> Worker
    Editor -- "Code Files" --> Worker
    Worker -- "Execution Results" --> App
```

Sources: [src/frontend/src/app.tsx:1-132](), [src/frontend/src/editor.tsx:1-205](), [src/frontend/src/worker.ts:1-191]()

| Component | Primary Responsibility |
|-----------|------------------------|
| App Component | Main application shell, handles UI orchestration and output display |
| Editor Component | Code editing, file management, and tab navigation |
| Web Worker | Python execution environment using Pyodide |

## App Component

The App component serves as the main application shell and orchestrates the interaction between the editor and the Python execution environment.

```mermaid
classDiagram
    class App {
        -status: Signal<string|null>
        -running: Signal<boolean>
        -installed: Signal<string>
        -outputHtml: Signal<string>
        -versions: Signal<Versions|null>
        -worker: Worker
        +runCode(files: CodeFile[])
    }

    class WorkerResponse {
        +kind: string
        +message?: string
        +data?: Uint8Array[]
    }

    App --> WorkerResponse: processes
    App --> "Worker": communicates with
    App --> "Editor": contains
```

Sources: [src/frontend/src/app.tsx:11-132]()

Key responsibilities:
- Initializes and manages the web worker that runs Python code
- Displays execution status and output
- Processes worker responses and converts ANSI output to HTML
- Shows Python and Pyodide version information

The App component maintains several reactive signals (using SolidJS):
- `status`: Current execution status message
- `running`: Boolean indicating if code is currently executing
- `installed`: Message about installed dependencies
- `outputHtml`: Rendered HTML output from Python execution
- `versions`: Python and Pyodide version information

When Python code is executed, the App component sends the code files to the worker and processes the responses, updating the UI accordingly.

## Editor Component

The Editor component provides the code editing interface and manages files, tabs, and code persistence.

```mermaid
flowchart TD
    subgraph "Editor Component"
        EditorUI["Monaco Editor"]
        Tabs["Tab Management"]
        SaveFork["Save/Fork Controls"]
    end

    EditorUI -- "updates" --> Files[("CodeFile[]")]
    Tabs -- "selects" --> Files
    SaveFork -- "persists" --> Store["store() function"]
    
    Files -. "onDidChangeModelContent" .-> AutoSave["Auto Save"]
    AutoSave --> Store
    
    Store --> CloudStorage[("Cloud Storage")]
```

Sources: [src/frontend/src/editor.tsx:13-205]()

Key responsibilities:
- Provides a code editing interface using Monaco Editor
- Manages multiple files with tab-based navigation
- Handles file creation, switching, and closing
- Implements auto-save functionality
- Provides manual save and fork capabilities

The Editor component maintains the following state:
- `files`: Array of `CodeFile` objects representing the user's code files
- `saveActive`: Boolean indicating if auto-save is enabled
- Various UI state signals for save status and notifications

The Editor component implements several functions for file management:
- `addFile(name)`: Creates a new file with the given name
- `changeFile(name)`: Switches to the file with the given name
- `closeFile(name)`: Closes the file with the given name
- `save(files, verbose, fork)`: Persists files to the backend storage
- `run()`: Triggers code execution via the parent App component

## Web Worker and Pyodide Integration

The Web Worker component handles Python code execution using Pyodide, running in a separate thread to prevent UI blocking.

```mermaid
sequenceDiagram
    participant App as "App Component"
    participant Worker as "worker.ts"
    participant Pyodide as "Pyodide Runtime"
    
    App->>Worker: postMessage({files}) 
    Worker->>App: {kind: "status", message: "Starting..."}
    Worker->>Pyodide: loadPyodide()
    Worker->>App: {kind: "versions", python: "x.y.z", pyodide: "x.y.z"}
    
    Worker->>Pyodide: preparePyEnv.prepare_env(files)
    Worker->>App: {kind: "installed", message: "dependencies"}
    
    Worker->>Pyodide: runPythonAsync(code)
    loop During execution
        Pyodide-->>Worker: print output
        Worker-->>App: {kind: "print", data: Uint8Array[]}
    end
    
    Worker->>App: {kind: "status", message: "ran code in Xms"}
    Worker->>App: {kind: "end"}
```

Sources: [src/frontend/src/worker.ts:15-191]()

Key responsibilities:
- Initializes and manages the Pyodide runtime
- Sets up the Python environment and installs dependencies
- Executes Python code and captures output
- Communicates execution status and results back to the main thread

The Worker component performs the following steps during code execution:

1. Receives code files from the main thread via the `onmessage` handler
2. Initializes Pyodide with required packages
3. Sets up Python streams for capturing stdout/stderr
4. Prepares the Python environment using `prepare_env.py`
5. Executes the Python code from the active file
6. Sends execution results back to the main thread

The communication between the main thread and the worker is done via messages with the following structure:

| Message Kind | Purpose |
|--------------|---------|
| `status` | Provides status updates during execution |
| `versions` | Reports Python and Pyodide versions |
| `installed` | Reports installed dependencies |
| `print` | Sends captured output chunks |
| `error` | Reports execution errors |
| `end` | Signals the end of execution |

## Component Interaction Flow

The following diagram illustrates how the core components interact during a typical code execution flow:

```mermaid
flowchart TD
    subgraph "User Actions"
        Edit["Edit Code"]
        Run["Click Run Button"]
    end
    
    subgraph "Editor Component"
        Files["CodeFile[]"]
        Monaco["Monaco Editor"]
        RunButton["Run Button"]
    end
    
    subgraph "App Component"
        AppRunCode["runCode() Function"]
        ProcessOutput["Process Output"]
        DisplayResults["Display Results"]
    end
    
    subgraph "Worker Component"
        WorkerOnMessage["onmessage Handler"]
        InitPyodide["Initialize Pyodide"]
        PrepareEnv["Prepare Environment"]
        ExecuteCode["Execute Python Code"]
        CaptureOutput["Capture Output"]
    end
    
    Edit --> Monaco
    Monaco --> Files
    Run --> RunButton
    RunButton --> |"props.runCode(files)"| AppRunCode
    
    AppRunCode --> |"worker.postMessage({files})"| WorkerOnMessage
    WorkerOnMessage --> InitPyodide
    InitPyodide --> PrepareEnv
    PrepareEnv --> ExecuteCode
    ExecuteCode --> CaptureOutput
    
    CaptureOutput --> |"self.postMessage(response)"| ProcessOutput
    ProcessOutput --> DisplayResults
```

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/editor.tsx:95-99](), [src/frontend/src/worker.ts:15-60]()

The execution flow starts when the user edits code in the Editor component and clicks the Run button. The Editor component calls the `runCode` function in the App component, which sends the code files to the Worker component. The Worker initializes Pyodide, prepares the environment, executes the code, and sends the results back to the App component, which processes and displays them.

## Data Structures

The core components use several key data structures to manage code and communication:

```mermaid
classDiagram
    class CodeFile {
        name: string
        content: string
        activeIndex: number
    }
    
    class RunCode {
        files: CodeFile[]
    }
    
    class WorkerResponse {
        kind: string
        message?: string
        data?: Uint8Array[]
        python?: string
        pyodide?: string
    }
    
    RunCode --> "1..*" CodeFile: contains
    WorkerResponse -- "status|error|versions|installed|print|end": kind
```

Sources: [src/frontend/src/worker.ts:4](), [src/frontend/src/app.tsx:6]()

| Data Structure | Purpose |
|----------------|---------|
| `CodeFile` | Represents a file in the editor with name, content, and active status |
| `RunCode` | Message sent from App to Worker to run code, containing CodeFile array |
| `WorkerResponse` | Messages sent from Worker to App with execution results |

These data structures facilitate the flow of code and execution results between the core components, ensuring a consistent and reliable execution environment.

---

# Page: App Component

# App Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/types.d.ts](src/frontend/src/types.d.ts)

</details>



The App Component serves as the main orchestrator for the pydantic.run application. It manages the overall user interface layout, coordinates the code editor and Python execution system, and handles communication with the web worker that runs Python code via Pyodide. For details about the Editor Component, see [Editor Component](#3.2), and for information about the Web Worker implementation, see [Web Worker and Pyodide Integration](#3.3).

## Position in the System Architecture

The App Component sits at the center of the frontend application, connecting the editor interface with the Python execution system.

```mermaid
graph TD
    subgraph "User Interface Layer"
        App["App Component (app.tsx)"]
        Editor["Editor Component"]
        UI["UI Elements (header, output display)"]
    end
    
    subgraph "Execution Layer"
        Worker["Web Worker"]
        Pyodide["Pyodide Runtime"]
    end
    
    User(["User"]) --> App
    App --> Editor
    App --> UI
    App <--> Worker
    Worker <--> Pyodide
    
    Editor --> |"runCode(files)"| App
```

Sources: [src/frontend/src/app.tsx:11-91]()

## Component Structure and State Management

The App Component is implemented as a SolidJS functional component that maintains several reactive states using signals.

```mermaid
graph TD
    App["App Component"]
    
    subgraph "State Signals"
        status["status: string | null"]
        running["running: boolean"]
        installed["installed: string"]
        outputHtml["outputHtml: string"]
        versions["versions: Versions | null"]
    end
    
    subgraph "Non-reactive State"
        terminalOutput["terminalOutput: string"]
        worker["worker: Worker"]
    end
    
    App --> status
    App --> running
    App --> installed
    App --> outputHtml
    App --> versions
    App --> terminalOutput
    App --> worker
```

Sources: [src/frontend/src/app.tsx:12-19]()

The state signals serve the following purposes:
- `status`: Shows current execution status messages
- `running`: Tracks whether Python code is currently being executed
- `installed`: Displays information about installed dependencies
- `outputHtml`: Stores HTML-formatted output from code execution
- `versions`: Contains Python and Pyodide version information

The non-reactive state `terminalOutput` accumulates raw output data before processing.

## Communication with the Web Worker

The App Component establishes bidirectional communication with a web worker that handles Python code execution.

```mermaid
sequenceDiagram
    participant App as "App Component"
    participant Worker as "Web Worker"
    
    Note over App: Component mounted
    App->>Worker: Create new Worker instance
    App->>App: Set up onmessage handler
    
    Note over App: User clicks Run
    App->>App: runCode(files)
    App->>App: Update UI state (running, status)
    App->>App: Clear previous output
    App->>Worker: postMessage({files})
    
    Worker->>App: {kind: "status", message: "Starting..."}
    Worker->>App: {kind: "versions", ...}
    Worker->>App: {kind: "installed", message: "..."}
    
    loop During execution
        Worker->>App: {kind: "print", data: Uint8Array[]}
        App->>App: Decode and process output
        App->>App: Update outputHtml signal
    end
    
    alt Error occurs
        Worker->>App: {kind: "error", message: "..."}
    end
    
    Worker->>App: {kind: "end"}
    App->>App: setRunning(false)
```

Sources: [src/frontend/src/app.tsx:21-65](), [src/frontend/src/types.d.ts:12-29]()

The App Component initializes the worker in the `onMount` lifecycle method and sets up an event handler to process different types of messages:
- `print`: Binary chunks of output to be decoded and displayed
- `status`: Status updates about execution progress
- `error`: Error messages from Python execution
- `installed`: Information about dependencies that were installed
- `versions`: Python and Pyodide version information
- `end`: Signal that execution has completed

## Running Python Code

The `runCode` function is the central method that initiates Python code execution:

```mermaid
flowchart TB
    runCode["runCode(files: CodeFile[])"]
    setRunning["setRunning(true)"]
    setStatus["setStatus('Starting Python...')"]
    clearOutput["Clear output state"]
    postMessage["worker.postMessage({files})"]
    
    runCode --> setRunning
    runCode --> setStatus
    runCode --> clearOutput
    runCode --> postMessage
```

Sources: [src/frontend/src/app.tsx:58-65]()

This function:
1. Sets the running state to true
2. Updates the status message
3. Clears any previous output and installed dependencies information
4. Resets the terminal output accumulator
5. Sends the code files to the web worker

## Output Processing

When the worker sends output data, the App Component processes it through several steps:

```mermaid
flowchart LR
    receiveData["Receive binary data"]
    decodeData["Decode data (TextDecoder)"]
    escapeHTML["Escape HTML characters"]
    replaceLinks["Replace ANSI links with HTML"]
    convertANSI["Convert ANSI codes to HTML"]
    updateOutput["Update outputHtml signal"]
    scrollOutput["Scroll to latest output"]
    
    receiveData --> decodeData --> escapeHTML --> replaceLinks --> convertANSI --> updateOutput --> scrollOutput
```

Sources: [src/frontend/src/app.tsx:25-54](), [src/frontend/src/app.tsx:94-107]()

The App Component uses:
- A `TextDecoder` to convert binary data to text
- An `escapeHTML` function to prevent HTML injection
- A `replaceAnsiLinks` function to convert terminal links to clickable HTML links
- The `ansi-to-html` library to convert ANSI color codes to HTML styling

## UI Structure

The App Component renders the following UI structure:

```mermaid
graph TD
    main["main element"]
    header["header element"]
    section["section element"]
    
    main --> header
    main --> section
    
    header --> h1["h1: pydantic.run"]
    header --> aside["aside: description and links"]
    
    section --> Editor["Editor component"]
    section --> col["div.col (output column)"]
    
    col --> statusDiv["div.status: execution status"]
    col --> installedDiv["div.installed: dependency info"]
    col --> outputPre["pre.output: execution output"]
    col --> Versions["Versions component"]
```

Sources: [src/frontend/src/app.tsx:68-90]()

The UI is divided into:
- A header with the application title and links
- A main section with two columns:
  - The Editor component for code input
  - An output column showing status, installed dependencies, execution output, and version information

## Versions Component

The App Component includes a nested `Versions` component that displays Python and Pyodide version information with links to their respective documentation.

```mermaid
graph TD
    Versions["Versions component"]
    versionsProps["props: {versions: Versions | null}"]
    versionsDiv["div.status.text-right.smaller"]
    pythonLink["a: Python {version}"]
    pyodideLink["a: Pyodide {version}"]
    
    Versions --> versionsProps
    Versions --> versionsDiv
    versionsDiv --> pythonLink
    versionsDiv --> pyodideLink
```

Sources: [src/frontend/src/app.tsx:110-132]()

## Data Types

The App Component uses several type definitions from the types.d.ts file:

| Type | Description | Properties |
|------|-------------|------------|
| `CodeFile` | Represents a file with code to execute | `name`, `content`, `activeIndex` |
| `RunCode` | Message to run code | `files: CodeFile[]` |
| `Print` | Worker response with output data | `kind: 'print'`, `data: Uint8Array[]` |
| `Message` | Worker response with status/error | `kind: 'status'/'error'/'installed'`, `message: string` |
| `Versions` | Worker response with version info | `kind: 'versions'`, `python: string`, `pyodide: string` |
| `EndRun` | Worker response signaling completion | `kind: 'end'` |
| `WorkerResponse` | Union of all worker response types | `Print \| Message \| Versions \| EndRun` |

Sources: [src/frontend/src/types.d.ts:1-29]()

## Integration with the System

The App Component integrates with other parts of the system primarily through:

1. Rendering the Editor component and passing it the `runCode` function
2. Creating and communicating with the Worker for Python execution
3. Updating the UI based on execution state and output

This makes it the central hub that connects the user interface with the Python execution environment.

Sources: [src/frontend/src/app.tsx:11-91]()

---

# Page: Editor Component

# Editor Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/editor.tsx](src/frontend/src/editor.tsx)
- [src/frontend/src/monacoEditor.ts](src/frontend/src/monacoEditor.ts)
- [src/frontend/src/tabs.tsx](src/frontend/src/tabs.tsx)

</details>



This document describes the Editor Component in pydantic.run, which provides the code editing interface for users to write and manage Python code files. The Editor Component is responsible for text editing functionality, file management through tabs, and code operations like saving, forking, and running.

For information about how the code is executed after being edited, see [Web Worker and Pyodide Integration](#3.3). For details on how code is persisted and shared, see [Code Storage and Retrieval](#4.2).

## Overview

The Editor Component is a core part of the frontend UI system, providing an interface for users to edit code files using Monaco Editor (the same editor powering VS Code). It manages multiple files through a tabbed interface and provides controls for running code, saving changes, and forking sandboxes.

```mermaid
graph TD
    subgraph "Editor Component"
        E["editor.tsx"] --> M["monacoEditor.ts"]
        E --> T["tabs.tsx"]
        E --> S("Store API")
    end
    
    U["User"] --> E
    E --> W("Web Worker")
    S --> CS("Code Storage")
    
    classDef component stroke-width:2px;
    class E,M,T component
```

Sources: [src/frontend/src/editor.tsx:1-205](), [src/frontend/src/monacoEditor.ts:1-88](), [src/frontend/src/tabs.tsx:1-67]()

## Component Architecture

The Editor Component consists of three main parts that work together to provide a complete code editing experience:

```mermaid
classDiagram
    class EditorComponent {
        -Editor editor
        -CodeFile[] files
        -boolean saveActive
        -boolean running
        +runCode()
        +save()
        +fork()
        +addFile()
        +changeFile()
        +closeFile()
    }
    
    class MonacoEditor {
        -IStandaloneCodeEditor editor
        -ILanguageExtensionPoint[] languages
        +getValue()
        +addCommand()
        +onDidChangeModelContent()
        +focus()
        +setFile()
        -getLanguage()
    }
    
    class TabsComponent {
        +files: CodeFile[]
        +addFile()
        +changeFile()
        +closeFile()
    }
    
    class CodeFile {
        +string name
        +string content
        +number activeIndex
    }
    
    EditorComponent *-- MonacoEditor : uses
    EditorComponent *-- TabsComponent : displays
    EditorComponent o-- CodeFile : manages
    TabsComponent o-- CodeFile : displays
    MonacoEditor --> CodeFile : edits
```

Sources: [src/frontend/src/editor.tsx:8-21](), [src/frontend/src/monacoEditor.ts:16-88](), [src/frontend/src/tabs.tsx:3-45]()

### Key Components

1. **Editor Component (`editor.tsx`)**: The main component that orchestrates the editing experience.
2. **Monaco Editor Wrapper (`monacoEditor.ts`)**: A wrapper around the Monaco Editor providing essential functionality.
3. **Tabs Component (`tabs.tsx`)**: Manages file tabs for switching between multiple files.

### Data Structures

The primary data structure used by the Editor Component is the `CodeFile`, which represents a single file being edited:

```typescript
interface CodeFile {
  name: string;       // Filename, used for tab display and language detection
  content: string;    // File content
  activeIndex: number; // Used to track the active file
}
```

Sources: [src/frontend/src/editor.tsx:3]()

## Initialization and State Management

The Editor Component initializes by:
1. Setting up state signals for files and UI state
2. Loading saved files from storage
3. Initializing the Monaco Editor
4. Setting up keyboard shortcuts

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "Editor Component"
    participant ME as "Monaco Editor"
    participant S as "Store"
    
    U->>E: Navigate to page
    E->>E: Initialize state signals
    
    E->>S: retrieve()
    S-->>E: {files, allowSave, allowFork}
    
    E->>ME: Initialize editor
    E->>ME: Set up keyboard shortcuts
    ME-->>E: Editor instance
    
    E->>E: Update UI based on returned state
    E->>U: Display editor with loaded files
```

Sources: [src/frontend/src/editor.tsx:27-53]()

## Key Functions

The Editor Component provides several key functions:

### File Management

```mermaid
flowchart TD
    A["addFile(name)"] --> B["Create new CodeFile"]
    B --> C["Update files state"]
    C --> D["Change to new file"]
    
    E["changeFile(name)"] --> F["Save current content"]
    F --> G["Update activeIndex"]
    G --> H["Load file content to editor"]
    
    I["closeFile(name)"] --> J["Remove file from files array"]
    J --> K["Save updated files list"]
```

Sources: [src/frontend/src/editor.tsx:113-153](), [src/frontend/src/tabs.tsx:10-43]()

### Code Operations

The Editor Component handles several operations on code:

1. **Run Code**: Executes the current code files in the web worker
2. **Save**: Persists changes to the current sandbox
3. **Fork**: Creates a new sandbox from the current state

```mermaid
flowchart TD
    subgraph "Code Operations"
        direction LR
        R["run()"] --> GV["Get editor value"]
        GV --> UF["Update files"]
        UF --> RC["runCode(files)"]
        RC --> S["save(files)"]
        
        SV["save(files, verbose, fork)"] --> C{"saveActive()?"}
        C -->|No| END["Return"]
        C -->|Yes| ST["store(files, fork)"]
        ST --> US["Update UI status"]
        
        F["fork()"] --> SA["Set saveActive to true"]
        SA --> FS["save(files, true, true)"]
    end
```

Sources: [src/frontend/src/editor.tsx:55-111]()

## Code Saving and Auto-Save

The Editor Component includes an auto-save feature that saves code changes after a delay. It also allows manual saving with keyboard shortcuts:

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "Editor Component"
    participant ME as "Monaco Editor"
    participant S as "Store"
    
    U->>ME: Edit code
    ME->>E: onDidChangeModelContent()
    E->>E: Clear previous timeout
    E->>E: Set timeout (1200ms)
    
    Note over E: After 1200ms
    E->>E: updateFiles()
    E->>S: store(files)
    S-->>E: Result
    E->>E: Update save status
    
    Note over U,E: Manual save (Ctrl+S)
    U->>ME: Press Ctrl+S
    ME->>E: Command handler
    E->>E: updateFiles()
    E->>S: store(files, true)
    S-->>E: Result
    E->>E: Update save status
```

Sources: [src/frontend/src/editor.tsx:47-52](), [src/frontend/src/editor.tsx:55-84]()

## Monaco Editor Integration

The Monaco Editor wrapper (`monacoEditor.ts`) provides the actual text editing capabilities. It handles:

1. Editor initialization with proper themes
2. Language detection based on file extension or content
3. Command binding
4. File switching

```mermaid
classDiagram
    class Editor {
        -IStandaloneCodeEditor editor
        -ILanguageExtensionPoint[] languages
        +constructor(element, file)
        +getValue()
        +addCommand(keybinding, handler)
        +onDidChangeModelContent(handler)
        +focus()
        +setFile(file)
        -getLanguage(file)
    }
    
    note for Editor "Wraps monaco-editor\nwith app-specific functionality"
```

The Editor class integrates with Monaco Editor to provide:
- Theme customization
- Language auto-detection based on file extension or content
- Special handling for unsupported languages (e.g., TOML)
- File content management

Sources: [src/frontend/src/monacoEditor.ts:7-88]()

## Tab Management

The Tabs component (`tabs.tsx`) provides a UI for managing multiple code files:

```mermaid
flowchart TD
    T["Tabs Component"] --> RT["Render tabs for each file"]
    T --> RN["Render new tab button"]
    
    RT --> HC["Handle click: switch tabs"]
    RT --> HX["Handle close: remove file"]
    
    RN --> HN["Handle new tab: prompt for name"]
    HN --> VN["Validate name is unique"]
    VN --> AF["Call addFile callback"]
```

The Tabs component:
- Displays a tab for each file
- Marks the active tab
- Provides UI for adding new tabs
- Provides UI for closing tabs
- Ensures unique file names

Sources: [src/frontend/src/tabs.tsx:10-67]()

## Interaction with Other Components

The Editor Component interacts with several other parts of the system:

```mermaid
flowchart TD
    EC["Editor Component"] -->|"runCode(files)"| WW["Web Worker"]
    EC -->|"store(files, fork)"| S["Store API"]
    EC -->|"retrieve()"| S
    
    T["Tabs Component"] -->|"Add/Change/Close File"| EC
    ME["Monaco Editor"] -->|"Content changes\nKeyboard shortcuts"| EC
    
    subgraph "User Input"
        UI1["Edit code"]
        UI2["Switch tabs"]
        UI3["Add/close files"]
        UI4["Save/Fork/Run"]
    end
    
    UI1 --> ME
    UI2 --> T
    UI3 --> T
    UI4 --> EC
```

Sources: [src/frontend/src/editor.tsx:9-11](), [src/frontend/src/editor.tsx:4](), [src/frontend/src/editor.tsx:95-98]()

## UI and Controls

The Editor Component renders a UI that includes:

1. Tabs for file management
2. The Monaco Editor for code editing
3. A footer with:
   - Save status message
   - Save toggle switch (when allowed)
   - Fork button (when allowed)
   - Run button

The interface provides visual feedback about saving status and temporarily disables certain controls when appropriate (e.g., disabling the Fork button temporarily after creating a new sandbox).

Sources: [src/frontend/src/editor.tsx:155-204]()

## Summary

The Editor Component is a central part of the pydantic.run frontend, providing a comprehensive code editing experience. It integrates Monaco Editor for powerful code editing, manages multiple files through tabs, and provides controls for running, saving, and forking code. The component maintains state for both the editor content and UI controls, and communicates with other parts of the system to execute code and persist changes.

---

# Page: Web Worker and Pyodide Integration

# Web Worker and Pyodide Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/default_code.py](src/frontend/src/default_code.py)
- [src/frontend/src/prepare_env.py](src/frontend/src/prepare_env.py)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



This document describes how pydantic.run executes Python code in the browser through the integration of Web Workers and Pyodide. It explains the communication protocols, execution flow, and environment setup that enable browser-based Python execution. For information about the frontend UI components, see [Frontend Architecture](#2.1).

## Purpose and Role

The Web Worker and Pyodide integration serves as the core execution engine of pydantic.run, allowing Python code to run directly in the browser without server-side processing. This system:

1. Executes Python code safely in a separate thread
2. Automatically detects and installs dependencies
3. Captures and streams output back to the UI
4. Handles errors and reports execution status

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/prepare_env.py:1-5]()

## Architecture Overview

### Main Components Diagram

```mermaid
flowchart TD
    subgraph "Main Thread"
        UI["UI Components"]
    end
    
    subgraph "Web Worker"
        WH["Message Handler"]
        PE["Pyodide Environment"]
        PP["Python Preparation"]
    end
    
    subgraph "Pyodide Runtime"
        PR["Python Interpreter"]
        MP["micropip"]
        FS["Virtual Filesystem"]
        IO["I/O Redirection"]
    end

    UI -- "RunCode{files: CodeFile[]}" --> WH
    WH --> PE
    PE --> PP
    PP --> PR
    PR --> MP
    PR --> FS
    PR --> IO
    IO -- "Output Chunks" --> WH
    WH -- "WorkerResponse" --> UI
```

The diagram illustrates the key components involved in Python code execution. The main thread communicates with the Web Worker, which manages the Pyodide environment and Python code preparation. The Pyodide runtime hosts the actual Python interpreter, along with micropip for package management and I/O redirection for capturing output.

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/worker.ts:99-124](), [src/frontend/src/prepare_env.py:50-134]()

## Communication Protocol

### Message Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant MT as "Main Thread"
    participant WW as "Web Worker (worker.ts)"
    participant PY as "Pyodide Runtime"
    participant PP as "prepare_env.py"
    
    MT->>WW: RunCode{files: CodeFile[]}
    Note over WW: self.onmessage handler
    WW->>MT: {kind: "status", message: "Started Python..."}
    WW->>PY: Initialize Pyodide
    WW->>MT: {kind: "versions", python: "x.y.z", pyodide: "v"}
    WW->>WW: Setup I/O redirection
    WW->>PP: prepare_env(files)
    PP->>PP: Detect dependencies
    PP->>PY: Install dependencies via micropip
    WW->>MT: {kind: "installed", message: "dependency list"}
    WW->>MT: {kind: "status", message: "running code..."}
    WW->>PY: Execute active Python file
    loop During execution
        PY-->>WW: Output chunks
        WW->>MT: {kind: "print", data: Uint8Array[]}
    end
    alt Success
        WW->>MT: {kind: "status", message: "ran code in Xms"}
    else Error
        WW->>MT: {kind: "error", message: "formatted error"}
    end
    WW->>MT: {kind: "end"}
```

This sequence diagram shows the communication flow between the main thread, web worker, and Pyodide runtime during code execution.

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/worker.ts:186-188](), [src/frontend/src/prepare_env.py:50-134]()

## Web Worker Implementation

The Web Worker implementation in `worker.ts` serves as the bridge between the UI and the Pyodide runtime. It handles:

1. Message processing from the main thread
2. Pyodide initialization and configuration
3. Python environment setup
4. Code execution
5. Error handling and reporting
6. Output streaming

### Message Handler

The worker's message handler receives a `RunCode` object containing files to execute:

```typescript
interface RunCode {
  files: CodeFile[]  // Array of code files to process
}

interface CodeFile {
  name: string       // Filename
  content: string    // Python code content
  activeIndex: number // Index determining which file to run
}
```

The handler sets up the environment, installs dependencies, and executes the code:

Sources: [src/frontend/src/worker.ts:15-60]()

### Output Streaming

The worker implements a custom output streaming mechanism by redirecting Python's standard output and error streams:

1. It replaces the default I/O streams with custom TTY devices
2. Captures output in chunks
3. Streams chunks back to the main thread periodically
4. Flushes any remaining output after execution

This approach provides real-time feedback during code execution.

Sources: [src/frontend/src/worker.ts:126-184]()

## Pyodide Initialization

### Initialization Flow

```mermaid
flowchart TD
    LPY["loadPyodide()"]
    IV["Initialize versions"]
    SS["setupStreams()"]
    CD["Create directories"]
    LP["Load prepare_env.py"]
    
    LPY --> IV
    IV --> SS
    SS --> CD
    CD --> LP
    
    subgraph "Stream Setup"
        CM["Create custom TTY devices"]
        RS["Redirect stdin/stdout/stderr"]
    end
    
    SS --> CM
    CM --> RS
```

The Web Worker initializes Pyodide by:

1. Loading Pyodide from a CDN
2. Setting up custom I/O streams for capturing output
3. Creating necessary directories in the virtual filesystem
4. Loading the `prepare_env.py` module for dependency management

Sources: [src/frontend/src/worker.ts:99-124](), [src/frontend/src/worker.ts:126-147]()

## Python Environment Preparation

The Python environment preparation is handled by the `prepare_env.py` module, which:

1. Sets up the environment for code execution
2. Detects and installs dependencies
3. Applies patches and workarounds for compatibility issues

### Dependency Detection

Dependencies are detected through two methods:

1. **PEP 723 Metadata**: Extracts dependencies from metadata blocks in Python scripts
2. **Import Analysis**: Analyzes import statements to determine required packages

### Dependency Resolution Process

```mermaid
flowchart TD
    PY["Python Code"]
    
    subgraph "Dependency Detection"
        PEP["Check for PEP 723 metadata"]
        IMP["Analyze import statements"]
    end
    
    subgraph "Package Installation"
        AED["Add extra dependencies"]
        MIP["Install via micropip"]
        LOG["Log installation process"]
    end
    
    subgraph "Post-Installation"
        PAT["Apply patches/workarounds"]
        ICH["Invalidate import caches"]
    end
    
    PY --> PEP
    PEP -- "Has metadata" --> AED
    PEP -- "No metadata" --> IMP
    IMP --> AED
    AED --> LOG
    LOG --> MIP
    MIP --> ICH
    ICH --> PAT
```

The diagram shows the dependency resolution process, from detection to installation and post-installation steps.

Sources: [src/frontend/src/prepare_env.py:50-134](), [src/frontend/src/prepare_env.py:176-233]()

## Execution Flow

The execution process follows these key steps:

1. Receive code files from the main thread
2. Initialize Pyodide if not already initialized
3. Prepare the Python environment and install dependencies
4. Find the active file to execute
5. Execute the Python code
6. Stream output back to the main thread
7. Handle errors and report execution status
8. Send completion notification

Throughout execution, timing information is collected and reported to provide performance metrics.

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/worker.ts:73-86]()

## Error Handling

The Web Worker implements comprehensive error handling:

1. Catches Python exceptions during execution
2. Formats error messages to be more user-friendly
3. Removes internal Pyodide frames from tracebacks
4. Adds platform compatibility warnings when needed

For browser environments that don't support WebAssembly or Pyodide, appropriate error messages are displayed.

Sources: [src/frontend/src/worker.ts:52-71]()

## Performance Optimization

Several performance optimizations are implemented:

1. **Timing Measurements**: Execution time is measured and reported for setup, dependency installation, and code execution
2. **Chunked Output**: Output is buffered and sent in chunks to reduce message passing overhead
3. **Debounced Output**: Output sending is throttled to prevent flooding the main thread
4. **Environment Reuse**: The Pyodide environment is reset between runs to prevent conflicts while avoiding full reinitialization

Sources: [src/frontend/src/worker.ts:73-86](), [src/frontend/src/worker.ts:165-184]()

## Special Considerations and Workarounds

The implementation includes several workarounds for Pyodide and browser limitations:

1. Custom dependency resolution for packages with issues
2. Environment variables setup for certain APIs (e.g., OpenAI)
3. Recursion limit settings for browser compatibility
4. Patching for problematic libraries (e.g., httpx debug prints)

These workarounds ensure maximum compatibility with a wide range of Python packages.

Sources: [src/frontend/src/prepare_env.py:50-134](), [src/frontend/src/prepare_env.py:137-153]()

---

# Page: Data Flow and Communication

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

# Page: UI to Worker Communication

# UI to Worker Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/app.tsx](src/frontend/src/app.tsx)
- [src/frontend/src/types.d.ts](src/frontend/src/types.d.ts)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



This document details the communication between the user interface components and the web worker in pydantic.run. This communication enables Python code execution in the browser using the Pyodide runtime. For information about code storage and retrieval mechanisms, see [Code Storage and Retrieval](#4.2), and for information about dependency resolution, see [Dependency Resolution and Management](#4.3).

## Communication Overview

The pydantic.run system uses a web worker to execute Python code in a separate thread from the main UI thread. This separation prevents the UI from freezing during code execution and provides a cleaner architecture. Communication between the UI and the worker is accomplished through message passing using the Web Worker API.

```mermaid
flowchart LR
    subgraph "Main Thread"
        UI["UI Components"]
        App["app.tsx"]
        Editor["editor.tsx"]
    end
    
    subgraph "Worker Thread"
        Worker["worker.ts"]
        Pyodide["Pyodide Runtime"]
    end
    
    UI --> Editor
    Editor --> App
    App -->|"postMessage({files})"|Worker
    Worker -->|"postMessage(response)"|App
    Worker --> Pyodide
```

Sources: [src/frontend/src/app.tsx:58-65](), [src/frontend/src/worker.ts:15-60]()

## Message Types and Structure

### UI to Worker Messages

The main thread sends a single message type to the worker to initiate code execution:

```mermaid
classDiagram
    class RunCode {
        files: CodeFile[]
    }
    
    class CodeFile {
        name: string
        content: string
        activeIndex: number
    }
    
    RunCode --> CodeFile : contains
```

The `RunCode` message contains an array of `CodeFile` objects, each representing a file in the editor. The `activeIndex` property determines which file should be executed (the one with the highest `activeIndex` value).

Sources: [src/frontend/src/types.d.ts:1-10](), [src/frontend/src/app.tsx:58-65]()

### Worker to UI Messages

The worker sends several types of messages back to the UI to report on status, output, and errors:

```mermaid
classDiagram
    class WorkerResponse {
        <<interface>>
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
    
    WorkerResponse <|-- Print
    WorkerResponse <|-- Message
    WorkerResponse <|-- Versions
    WorkerResponse <|-- EndRun
```

- **Print**: Contains chunks of output from Python code execution as `Uint8Array` objects
- **Message**: Contains status updates, error messages, or installed dependency information
- **Versions**: Reports the Python and Pyodide version information
- **EndRun**: Signals that code execution has completed

Sources: [src/frontend/src/types.d.ts:12-29](), [src/frontend/src/worker.ts:186-188]()

## Communication Sequence

The following diagram illustrates the sequence of messages exchanged during a typical code execution:

```mermaid
sequenceDiagram
    participant UI as "UI (app.tsx)"
    participant Worker as "Worker (worker.ts)"
    participant Pyodide as "Pyodide Runtime"
    
    UI->>Worker: postMessage({files: CodeFile[]})
    Note over Worker: Initialize worker
    Worker->>UI: {kind: "status", message: "Starting Python..."}
    
    Worker->>Pyodide: loadPyodide()
    Pyodide-->>Worker: pyodide instance
    
    Worker->>UI: {kind: "versions", python: "x.y.z", pyodide: "x.y.z"}
    
    Worker->>UI: {kind: "status", message: "Installing dependencies..."}
    Worker->>Pyodide: prepare_env(files)
    
    alt Dependencies installed successfully
        Pyodide-->>Worker: {kind: "success", message: "pkg1, pkg2..."}
        Worker->>UI: {kind: "installed", message: "pkg1, pkg2..."}
    else Error installing dependencies
        Pyodide-->>Worker: {kind: "error", message: "Error details"}
        Worker->>UI: {kind: "error", message: "Error details"}
        Worker->>UI: {kind: "end"}
    end
    
    Worker->>UI: {kind: "status", message: "Running code..."}
    
    Worker->>Pyodide: runPythonAsync(activeFile.content)
    
    loop During execution
        Pyodide-->>Worker: Console output
        Worker->>UI: {kind: "print", data: Uint8Array[]}
    end
    
    alt Execution successful
        Worker->>UI: {kind: "status", message: "Ran code in Xms"}
    else Execution error
        Worker->>UI: {kind: "error", message: "Error details"}
    end
    
    Worker->>UI: {kind: "end"}
```

Sources: [src/frontend/src/app.tsx:21-56](), [src/frontend/src/worker.ts:15-60]()

## UI Implementation

The main application component (`app.tsx`) handles communication with the worker from the UI side:

1. **Worker Initialization**: The worker is initialized in the `onMount` lifecycle hook.
2. **Message Handling**: The `onmessage` handler processes different message types from the worker.
3. **Code Execution**: The `runCode` function sends files to the worker for execution.

The UI maintains several state signals to track the execution status:

| Signal | Purpose |
|--------|---------|
| `status` | Displays the current status of code execution |
| `running` | Indicates whether code is currently being executed |
| `installed` | Shows information about installed dependencies |
| `outputHtml` | Contains the formatted HTML output of code execution |
| `versions` | Contains Python and Pyodide version information |

Sources: [src/frontend/src/app.tsx:11-32](), [src/frontend/src/app.tsx:58-65]()

## Worker Implementation

The worker component (`worker.ts`) acts as a bridge between the UI and the Pyodide runtime:

1. **Message Handling**: The `onmessage` handler receives messages from the UI.
2. **Pyodide Initialization**: The `getPyodideEnv` function initializes the Pyodide runtime.
3. **Environment Setup**: The worker sets up the Python environment using the `prepare_env.py` script.
4. **Code Execution**: The active file is executed using `pyodide.runPythonAsync`.
5. **Output Handling**: Output from Python code is captured and sent back to the UI.

```mermaid
flowchart TD
    Worker["worker.ts onmessage"]
    GetPyodide["getPyodideEnv()"]
    PrepareEnv["preparePyEnv.prepare_env(files)"]
    FindActive["findActive(files)"]
    RunCode["pyodide.runPythonAsync(activeFile.content)"]
    
    Worker --> GetPyodide
    Worker -->|"post({kind: 'status'})"|UI["UI Thread"]
    GetPyodide --> |"post({kind: 'versions'})"|UI
    GetPyodide --> PrepareEnv
    
    PrepareEnv -->|"Success"| InstallSuccess["post({kind: 'installed'})"]
    PrepareEnv -->|"Error"| InstallError["post({kind: 'error'})"]
    
    InstallSuccess --> FindActive
    FindActive --> RunCode
    
    RunCode -->|"Output"| PrintOutput["post({kind: 'print'})"]
    RunCode -->|"Success"| ExecSuccess["post({kind: 'status'})"]
    RunCode -->|"Error"| ExecError["post({kind: 'error'})"]
    
    PrintOutput --> UI
    ExecSuccess --> EndMessage["post({kind: 'end'})"]
    ExecError --> EndMessage
    EndMessage --> UI
```

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/worker.ts:99-124]()

## Stream Handling and Output Processing

The worker implements a custom stream handling mechanism to capture Python's stdout and stderr:

1. **Stream Setup**: The `setupStreams` function redirects Python's standard streams to custom handlers.
2. **Output Accumulation**: The `print` function accumulates output chunks.
3. **Output Transmission**: The `postPrint` function sends accumulated output to the UI.

The UI processes this output using:
1. A `TextDecoder` to convert binary data to text
2. An ANSI-to-HTML converter to process terminal escape sequences
3. A special function to handle ANSI links

Sources: [src/frontend/src/worker.ts:126-184](), [src/frontend/src/app.tsx:8-9](), [src/frontend/src/app.tsx:92-108]()

## Error Handling

Errors in Python code execution are captured by the worker and formatted for display:

1. The worker catches exceptions during code execution.
2. The `formatError` function processes Python errors to make them more readable.
3. Error messages are sent to the UI with the kind `"error"`.

The UI displays these error messages alongside regular output, visually distinguishing them through HTML formatting.

Sources: [src/frontend/src/worker.ts:53-58](), [src/frontend/src/worker.ts:62-71]()

---

# Page: Code Storage and Retrieval

# Code Storage and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/frontend/src/store.ts](src/frontend/src/store.ts)

</details>



This document explains the mechanisms used in pydantic.run for storing and retrieving code snippets, including how sandboxes are created, updated, and shared. For information about the UI to worker communication system, see [UI to Worker Communication](#4.1). For dependency resolution, see [Dependency Resolution and Management](#4.3).

## Overview

The pydantic.run platform allows users to save Python code snippets (referred to as "sandboxes") to persistent storage and retrieve them later via unique URLs. As stated in the README, "If you choose to save code, it's stored in CloudFlare's R2 object storage, and should be available for one year."

The storage system supports several key operations:
- Creating new sandboxes
- Retrieving existing sandboxes
- Updating sandboxes (when the user has write permission)
- Forking existing sandboxes (creating a new copy)
- Programmatically creating sandboxes via API

Sources: [README.md:7-7](), [src/frontend/src/store.ts:14-55]()

## Architecture and Key Components

### Storage System Architecture

```mermaid
flowchart TD
    subgraph "Browser"
        UI["Frontend UI"]
        Store["store() function"]
        Retrieve["retrieve() function"]
        LS["localStorage"]
    end
    
    subgraph "Backend"
        API["API Endpoints"]
        R2["CloudFlare R2 Storage"]
    end
    
    UI --> Store
    UI --> Retrieve
    
    Store --> |"POST"| API
    Retrieve --> |"GET"| API
    
    API <--> R2
    
    Store <--> LS
    Retrieve <--> LS
```

The storage system consists of the following key components:
- Frontend functions: `store()` and `retrieve()`
- Backend API endpoints under `/api/store/`
- CloudFlare R2 Storage for persistence
- Browser localStorage for storing keys and permissions

Sources: [src/frontend/src/store.ts:14-110](), [README.md:7-7]()

### Permission Management

The system uses a two-key architecture to manage access permissions:

```mermaid
flowchart TD
    subgraph "Access Keys"
        ReadKey["readKey (in URL path)"]
        WriteKey["writeKey (in localStorage)"]
    end
    
    ReadKey --> Permissions
    WriteKey --> Permissions
    
    subgraph "Permissions"
        Permissions{{"Permission Check"}}
        Permissions -->|"Has readKey only"| ReadOnly["Read-only access\n(Can fork but not save)"]
        Permissions -->|"Has readKey + writeKey"| ReadWrite["Read-write access\n(Can save and fork)"]
        Permissions -->|"Has neither"| NewSandbox["New sandbox\n(Default code)"]
    end
```

- **readKey**: Public identifier in URL path (e.g., `/store/{readKey}`)
- **writeKey**: Private token stored in browser localStorage that grants write permission

Sources: [src/frontend/src/store.ts:14-30](), [src/frontend/src/store.ts:65-77]()

## Storage and Retrieval Process

### Code Storage Flow

```mermaid
sequenceDiagram
    participant UI as Frontend UI
    participant Store as store()
    participant API as API Endpoints
    participant R2 as R2 Storage
    participant LS as localStorage
    
    UI->>Store: store(files, fork?)
    
    alt Existing sandbox with writeKey and not forking
        Store->>LS: Check writeKey for readKey
        Store->>LS: Compare with last saved content
        
        alt No changes
            Store->>UI: Skip save (no changes)
        else Has changes
            Store->>API: POST /api/store/{readKey}?writeKey={writeKey}
            API->>R2: Update existing sandbox
            API->>Store: Return success
            Store->>LS: Update saved content
            Store->>UI: Return success message
        end
    else New sandbox or forking
        Store->>API: POST /api/store/new
        API->>R2: Create new sandbox
        API->>Store: Return readKey and writeKey
        Store->>LS: Save writeKey for readKey
        Store->>LS: Save content hash
        Store->>UI: Update URL with new readKey
    end
```

The storage process follows these steps:
1. The UI calls `store()` with the files to save and an optional fork flag
2. If updating an existing sandbox:
   - The system checks for a writeKey in localStorage
   - If a writeKey exists and content has changed, it updates the existing sandbox
   - If content hasn't changed, it skips the save operation
3. For new sandboxes or when forking:
   - A new sandbox is created with fresh keys
   - The writeKey is stored in localStorage
   - The URL is updated with the new readKey

Sources: [src/frontend/src/store.ts:14-55]()

### Code Retrieval Flow

```mermaid
sequenceDiagram
    participant UI as Frontend UI
    participant Retrieve as retrieve()
    participant API as API Endpoints
    participant R2 as R2 Storage
    participant LS as localStorage
    
    UI->>Retrieve: retrieve()
    
    alt URL contains readKey
        Retrieve->>API: GET /api/store/{readKey}
        
        alt Sandbox exists
            API->>R2: Fetch sandbox files
            R2->>API: Return files
            API->>Retrieve: Return files
            Retrieve->>LS: Check for writeKey
            Retrieve->>UI: Return files with permissions
        else Not found
            API->>Retrieve: Return 404
            Retrieve->>UI: Return default code
        end
    else No readKey in URL
        Retrieve->>UI: Return default code
    end
```

The retrieval process follows these steps:
1. The UI calls `retrieve()` to get the initial file state
2. If the URL contains a readKey:
   - The system attempts to fetch the sandbox from the API
   - If found, it returns the files and checks for write permission
   - If not found, it returns default code
3. If the URL doesn't contain a readKey, it returns default code

Sources: [src/frontend/src/store.ts:65-110]()

## Implementation Details

### Code File Structure

```mermaid
classDiagram
    class CodeFile {
        string name
        string content
        number? activeIndex
    }
```

The system stores code as an array of `CodeFile` objects, each containing:
- `name`: The filename (e.g., "main.py")
- `content`: The file content as a string
- `activeIndex`: Optional numeric value to determine the active tab (highest value wins)

Sources: [src/frontend/src/store.ts:1-1](), [README.md:66-71]()

### Key Helper Functions

```mermaid
flowchart LR
    subgraph "Key Helper Functions"
        ReadKey["getReadKey(path)"]
        WriteKey["getWriteKey(readKey)"]
        ContentKey["getContentKey(readKey)"]
    end
    
    ReadKey --> |"Extracts readKey"| URL["URL path"]
    WriteKey --> |"Creates writeKey key"| LSWrite["localStorage key"]
    ContentKey --> |"Creates content key"| LSContent["localStorage key"]
```

The system uses these helper functions:
- `getReadKey(path)`: Extracts the readKey from a URL path
- `getWriteKey(readKey)`: Creates the localStorage key for storing the writeKey
- `getContentKey(readKey)`: Creates the localStorage key for caching content

Sources: [src/frontend/src/store.ts:57-57](), [src/frontend/src/store.ts:112-113]()

## Programmatic API

The system provides an API to programmatically create sandboxes with predefined code:

```mermaid
sequenceDiagram
    participant Client
    participant API as /new Endpoint
    participant Store as Storage API
    participant R2 as R2 Storage
    
    Client->>API: GET /new?files=JSON
    API->>Store: Request new sandbox
    Store->>R2: Create sandbox
    R2->>Store: Return keys
    Store->>API: Return keys
    API->>Client: 302 Redirect to /store/{readKey}
```

To use this API:
1. Make a GET request to `https://pydantic.run/new`
2. Include a `files` parameter with a JSON array of file objects
3. The server responds with a 302 redirect to the newly created sandbox

This allows external applications to create pydantic.run sandboxes with predefined code examples.

Sources: [README.md:60-96]()

## Local Storage Usage

The system uses browser localStorage to persist:
1. writeKeys: `writeKey:{readKey}`
2. Content cache: `content:{readKey}`

This approach allows:
- Stateless server implementation (no user accounts required)
- Persisting write access across browser sessions
- Avoiding unnecessary saves when content hasn't changed

Sources: [src/frontend/src/store.ts:20-27](), [src/frontend/src/store.ts:45-52]()

## Error Handling

During storage and retrieval operations, the system handles various error cases:
- When storage operations fail (non-OK status codes)
- When a sandbox cannot be found (404 responses)
- When API requests fail for other reasons

These errors are logged to the console and appropriate error messages are shown to users.

Sources: [src/frontend/src/store.ts:39-43](), [src/frontend/src/store.ts:100-107]()

---

# Page: Dependency Resolution and Management

# Dependency Resolution and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/frontend/src/default_code.py](src/frontend/src/default_code.py)
- [src/frontend/src/prepare_env.py](src/frontend/src/prepare_env.py)
- [src/frontend/src/worker.ts](src/frontend/src/worker.ts)

</details>



## Purpose and Scope

This document describes how the pydantic.run system resolves and manages Python package dependencies when executing code in the browser environment. It covers the methods for declaring dependencies, the resolution process, installation mechanisms, and special handling for certain packages. This process is a critical component of the Python execution system that allows users to utilize external packages in their code snippets.

For information about how code is executed after dependencies are installed, see [Python Execution System](#2.2).

Sources: [README.md:10-58](), [src/frontend/src/worker.ts:15-60]()

## Dependency Declaration Methods

The system supports two methods for declaring dependencies in code snippets:

### 1. Import-based Inference

When no explicit metadata is provided, the system automatically analyzes import statements in the code to determine which packages need to be installed.

```python
import pydantic

class Model(pydantic.BaseModel):
    x: int

print(Model(x='42'))
```

In this example, the system will automatically detect and install the `pydantic` package.

Sources: [README.md:18-28](), [src/frontend/src/prepare_env.py:210-232]()

### 2. PEP 723 Inline Script Metadata

Users can explicitly declare dependencies using PEP 723 inline script metadata at the top of their Python code files. This method is more explicit and offers several advantages:

```python
# /// script
# dependencies = ["pydantic", "email-validator"]
# ///
import pydantic

class Model(pydantic.BaseModel):
    email: pydantic.EmailStr

print(Model(email='hello@pydantic.dev'))
```

This method allows:
- Declaration of dependencies that aren't directly imported in the code
- Version pinning for non-binary packages
- More precise control over the execution environment

Sources: [README.md:30-58](), [src/frontend/src/prepare_env.py:176-207]()

## Dependency Resolution Process

### Dependency Resolution Flow

```mermaid
flowchart TD
    A["Python Code"] --> B{"Has PEP 723 Metadata?"}
    B -->|"Yes"| C["_find_pep723_dependencies()"]
    B -->|"No"| D["_find_import_dependencies()"]
    
    C --> E["Extract dependencies list"]
    D --> F["Analyze imports using find_imports()"]
    F --> G["Filter installable packages"]
    
    E --> H["_add_extra_dependencies()"]
    G --> H
    
    H --> I["Install via micropip"]
    I --> J["Apply patches/workarounds"]
    J --> K["Return success/error status"]
```

The system follows these key steps to resolve dependencies:

1. Examine the active file to check for PEP 723 metadata
2. If metadata exists, extract dependencies; otherwise analyze imports
3. Add necessary extra dependencies for compatibility
4. Install packages via micropip
5. Apply patches/workarounds for problematic packages
6. Return success or error status to the main thread

Sources: [src/frontend/src/prepare_env.py:50-134](), [src/frontend/src/worker.ts:26-34]()

### PEP 723 Metadata Parsing

When PEP 723 metadata is present, the system:
1. Uses regex pattern matching to find the metadata block
2. Extracts the TOML-formatted content
3. Parses it using the `tomllib` module
4. Retrieves the dependencies list

The metadata follows this format:
```python
# /// script
# dependencies = ["package1", "package2>=1.0", "package3<2.0"]
# ///
```

Sources: [src/frontend/src/prepare_env.py:176-207]()

### Import Analysis

When no metadata is present, the system:
1. Uses Pyodide's `find_imports` function to analyze the Python code
2. Filters the imports to identify which ones need installation
3. Maps module names to package names using Pyodide's internal mapping
4. Generates a list of packages to install

Sources: [src/frontend/src/prepare_env.py:210-232]()

## Special Handling and Workarounds

### Extra Dependencies

The system implements special handling for certain packages to ensure proper functionality in the browser environment:

```python
def _add_extra_dependencies(dependencies: list[str]) -> list[str]:
    """Add extra dependencies we know some packages need.
    Workaround for micropip not installing some required transitive dependencies.
    """
    extras = ['ssl', 'pygments'] if dependencies else []
    for d in dependencies:
        d = d.replace('-', '_').lower()
        if d.startswith('pydantic_ai'):
            extras.append('typing_extensions>=4.12')
    return dependencies + extras
```

This function adds:
- `ssl` and `pygments` to all dependency lists (needed for HTTPX, FastAPI, and Rich)
- `typing_extensions>=4.12` when `pydantic_ai` is requested

Sources: [src/frontend/src/prepare_env.py:137-153]()

### Custom Package Handling

The system includes custom handling for specific packages:

1. **jiter**: A custom wheel URL is provided for version 0.8.2
2. **httpx**: Debug print statements are suppressed by monkey-patching the `AsyncClient.send` method

These workarounds ensure compatibility with the Pyodide environment and improve the user experience.

Sources: [src/frontend/src/prepare_env.py:52-74](), [src/frontend/src/prepare_env.py:111-133]()

## Communication Flow

### Installation Status Communication

```mermaid
sequenceDiagram
    participant Main as "Main Thread (app.tsx)"
    participant Worker as "Web Worker (worker.ts)"
    participant PrepEnv as "prepare_env.py"
    participant Micropip as "micropip"
    
    Main->>Worker: "RunCode {files: CodeFile[]}"
    Worker->>Main: "{kind: 'status', message: 'Installing dependencies...'}"
    Worker->>PrepEnv: "prepare_env(files)"
    
    PrepEnv->>PrepEnv: "Find dependencies"
    PrepEnv->>Micropip: "micropip.install(dependencies)"
    
    alt Success
        Micropip-->>PrepEnv: "Installation complete"
        PrepEnv-->>Worker: "Success {message: deps}"
        Worker->>Main: "{kind: 'installed', message: dependencies}"
        Worker->>Main: "{kind: 'status', message: 'Running code...'}"
    else Error
        Micropip-->>PrepEnv: "Installation error"
        PrepEnv-->>Worker: "Error {message: error}"
        Worker->>Main: "{kind: 'status', message: 'Error occurred'}"
        Worker->>Main: "{kind: 'error', message: error}"
    end
    
    Worker->>Main: "{kind: 'end'}"
```

The system maintains consistent communication during the dependency resolution process:

1. The main thread initiates code execution with file content
2. The worker provides status updates about dependency installation
3. The `prepare_env` function resolves and installs dependencies
4. Success or error messages are communicated back to the main thread
5. The main thread updates the UI to reflect the current status

This communication flow ensures the user is informed about the progress of dependency installation.

Sources: [src/frontend/src/worker.ts:15-60](), [src/frontend/src/prepare_env.py:50-134]()

## Limitations and Considerations

### Package Version Constraints

| Package Type | Version Constraint | Explanation |
|--------------|-------------------|-------------|
| Binary packages (pydantic, numpy, etc.) | Single version only | Pyodide only includes one binary-compiled version |
| Pure Python packages | Version pinning supported | Can specify version constraints in PEP 723 metadata |

For binary packages that are pre-compiled in Pyodide (like `pydantic` and `numpy`), only a single version is available regardless of any version constraints specified.

For pure Python packages, users can specify version constraints using PEP 723 metadata:

```python
# /// script
# dependencies = ["rich<13"]
# ///
```

Sources: [README.md:48-58]()

### Environment Configuration

The system sets up certain environment variables to enable specific functionality:

```python
os.environ.update(
    OPENAI_BASE_URL='https://proxy.pydantic.run/proxy/openai', 
    OPENAI_API_KEY='proxy-key'
)
```

This configuration allows packages like `pydantic-ai` to function without requiring the user to provide API keys.

Sources: [src/frontend/src/prepare_env.py:78]()

### Recursion Limit

A lower recursion limit is set to prevent browser crashes:

```python
sys.setrecursionlimit(400)
```

This is necessary because the browser environment has more limited resources compared to a normal Python environment.

Sources: [src/frontend/src/prepare_env.py:76]()

## Conclusion

The dependency resolution and management system in pydantic.run enables users to leverage a wide range of Python packages directly in the browser. By supporting both automatic import analysis and explicit dependency declarations, it offers flexibility while handling the complexities of the browser-based Python environment.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide provides comprehensive information for developers who want to set up, understand, and contribute to the pydantic.run project. It covers the development environment setup, project structure, build processes, and contribution guidelines. For information about system architecture, see [System Architecture](#2).

## Project Setup and Environment

### Prerequisites

To work on pydantic.run, you'll need:

- Node.js (version 18 or higher)
- npm (usually comes with Node.js)
- Git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/pydantic/pydantic.run.git
   cd pydantic.run
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

This will install all the necessary dependencies for both the frontend and backend workspaces thanks to the workspace configuration in package.json.

Sources: [package.json:6-8](), [package.json:9-17]()

## Project Structure

pydantic.run uses a workspace structure with separate packages for the frontend and backend components.

```mermaid
graph TD
    subgraph "Project Root"
        PJ["package.json"]
        RC["README.md"]
        SRC["src/"]
    end
    
    subgraph "Source Directories"
        SRC --> FE["frontend/"]
        SRC --> BE["backend/"]
    end
    
    subgraph "Frontend Package"
        FE --> FE_SRC["src/"]
        FE --> FE_PJ["package.json"]
    end
    
    subgraph "Backend Package"
        BE --> BE_SRC["src/"]
        BE --> BE_PJ["package.json"]
    end
```

Sources: [package.json:6-8]()

### Key Files and Directories

- `/src/frontend`: Contains the React-based frontend application
- `/src/backend`: Contains the Cloudflare Workers backend for storing and retrieving code

### Development Scripts

The project includes several npm scripts to assist with development:

| Script | Description |
|--------|-------------|
| `npm run format` | Format all code using Prettier |
| `npm run lint` | Run ESLint and Prettier checks |
| `npm run typecheck` | Run TypeScript type checking across all workspaces |
| `npm run build` | Build the frontend application |
| `npm run dev` | Start the frontend development server |
| `npm run cf-typegen` | Generate TypeScript types for Cloudflare Worker |
| `npm run dev-backend` | Start the backend development server |

Sources: [package.json:9-17]()

## Development Workflow

### Running the Application Locally

To work on the frontend, run:

```bash
npm run dev
```

This starts a development server with hot reloading enabled.

To work on the backend, run:

```bash
npm run dev-backend
```

This runs the Cloudflare Worker locally using Wrangler.

Sources: [package.json:14-16]()

### Build Process

The build process compiles the frontend application for production:

```bash
npm run build
```

This creates optimized production assets in the frontend build directory.

Sources: [package.json:13]()

## Code Organization

The project is organized into two main components - the frontend and the backend. Let's look at how these components are structured.

```mermaid
graph TD
    subgraph "Frontend Components"
        App["app.tsx"] --> Editor["editor.tsx"]
        App --> Store["store.ts"]
        Editor --> Monaco["monacoEditor.ts"]
        Editor --> Tabs["tabs.tsx"]
    end
    
    subgraph "Python Execution"
        App --> Worker["worker.ts"]
        Worker --> Pyodide["Pyodide Runtime"]
        Pyodide --> PrepEnv["prepare_env.py"]
    end
    
    subgraph "Backend Components"
        Store --> CloudflareAPI["Cloudflare API"]
        CloudflareAPI --> R2Storage["R2 Storage"]
    end
```

Sources: [README.md:1-7]()

### Frontend Architecture

The frontend is built with React and includes several key components:

1. **App Component** - The main application container
2. **Editor Component** - Manages the code editor using Monaco Editor
3. **Store Module** - Handles state management and persistence
4. **Worker Module** - Communicates with the Pyodide runtime

### Backend Architecture

The backend uses Cloudflare Workers and R2 Storage:

1. **Cloudflare Worker** - Handles API requests for storing and retrieving code
2. **R2 Storage** - Persistent storage for code snippets

## Development Tasks

### Adding Dependencies

Dependencies in the pydantic.run Python sandbox are detected in two ways:

1. **Inferred from imports** - The system automatically detects imports in the code
2. **Inline script metadata** - Using PEP 723 format in comment blocks

When adding features that require new Python packages, you should test both dependency detection methods.

Sources: [README.md:11-58]()

### Working with the Python Execution Environment

The Python execution environment uses Pyodide to run Python code in the browser. The diagram below shows the communication flow between the main thread and the web worker that executes Python code:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Worker as "Web Worker"
    participant Pyodide as "Pyodide Runtime"
    
    Main->>Worker: "Send code files to execute"
    Worker->>Worker: "Initialize Pyodide"
    Worker->>Pyodide: "Set up environment"
    Worker->>Pyodide: "Install dependencies"
    Worker->>Pyodide: "Execute Python code"
    
    loop During execution
        Pyodide-->>Worker: "Output chunks"
        Worker-->>Main: "Output data"
    end
    
    Worker-->>Main: "Execution status"
    Worker-->>Main: "Completion signal"
```

When working with the Python execution environment, you need to understand:

1. The worker.ts file initializes Pyodide and manages the communication
2. prepare_env.py sets up the Python environment before code execution
3. Dependencies are installed using micropip

Sources: [README.md:11-58]()

### Creating a Sandbox via Link

You can programmatically create a sandbox with pre-filled code by using the `/new` endpoint:

```mermaid
graph TD
    subgraph "Sandbox Creation"
        A["Build files array"] --> B["Construct URL with files parameter"]
        B --> C["Make GET request to /new endpoint"]
        C --> D["Redirect to new sandbox"]
    end
```

The files parameter should be a JSON object containing the file configuration:

```javascript
[
  {
    name: "main.py",
    content: "print('Hello World')",
    activeIndex: 1
  }
]
```

Sources: [README.md:60-96]()

## Contributing Guidelines

### Code Style and Formatting

The project uses Prettier for code formatting with the following configuration:

- Single quotes
- No semicolons
- All trailing commas
- 2 spaces for tabs
- 119 character line width

Run the formatter before submitting code:

```bash
npm run format
```

Sources: [package.json:18-28]()

### TypeScript and Linting

The project uses TypeScript for type safety. Always run the type checker before submitting code:

```bash
npm run typecheck
```

For linting, run:

```bash
npm run lint
```

This ensures your code meets the project's style guidelines and catches potential issues.

Sources: [package.json:9-12]()

### Pull Request Process

When contributing to the project:

1. Create a new branch for your feature or bugfix
2. Implement your changes
3. Ensure all linting and type checks pass
4. Write tests if applicable
5. Submit a pull request with a clear description of the changes

## Deployment

The deployment process for pydantic.run involves deploying both the frontend assets and the Cloudflare Worker.

```mermaid
graph TD
    subgraph "Deployment Process"
        A["Build frontend assets"] --> B["Deploy frontend to hosting"]
        C["Deploy Cloudflare Worker"] --> D["Configure R2 storage"]
    end
```

### Frontend Deployment

The frontend is built with:

```bash
npm run build
```

The resulting assets can be deployed to any static hosting service.

### Backend Deployment

The Cloudflare Worker is deployed using Wrangler:

```bash
npm run --workspace=backend deploy
```

This deploys the worker to Cloudflare's edge network.

Sources: [package.json:13-16]()

## Troubleshooting

### Common Issues

When developing for pydantic.run, you might encounter these common issues:

1. **Python package compatibility** - Not all Python packages work in Pyodide
2. **Web Worker communication** - Issues with transferring data between threads
3. **Browser compatibility** - Pyodide has specific browser requirements

Always test your changes in multiple browsers to ensure compatibility.

## Conclusion

This development guide provides the essential information needed to set up, understand, and contribute to the pydantic.run project. By following these guidelines, you can effectively work with the codebase and contribute to its development.

---

# Page: Project Setup and Structure

# Project Setup and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document explains how to set up the development environment for the pydantic.run project and understand its overall structure. It provides guidance for developers who want to work on or contribute to the project.

For information about building and deploying the application, see [Build and Deployment](#5.2). For contribution guidelines, see [Contributing Guidelines](#5.3).

## 1. Project Overview

Pydantic.run is a browser-based Python sandbox powered by Pyodide. It allows users to write, run, and share Python code entirely in the browser. The project was built to demonstrate [Pydantic](https://docs.pydantic.dev), [PydanticAI](https://ai.pydantic.dev), and [Pydantic Logfire](https://docs.pydantic.dev/logfire).

The application consists of two main parts:
1. A frontend application that runs in the browser
2. A backend service using Cloudflare Workers for code sharing functionality

Code executed by users runs entirely in the browser using WebAssembly (Pyodide), and saved code snippets are stored in Cloudflare's R2 object storage.

Sources: [README.md:1-7]()

## 2. Repository Structure

The repository follows a workspace-based structure with the main components organized in the `src` directory.

```mermaid
flowchart TD
  subgraph "Repository Root"
    package["package.json - Root configuration"]
    src["src/ - Source code directory"]
    readme["README.md - Project documentation"]
    
    src --> frontend["src/frontend/ - UI application"]
    src --> backend["src/backend/ - Cloudflare Worker API"]
    
    frontend --> frontendSrc["src/ - Frontend source code"]
    frontend --> frontendPkg["package.json - Frontend dependencies"]
    
    backend --> backendSrc["src/ - Backend source code"] 
    backend --> backendPkg["package.json - Backend dependencies"]
  end
```

Sources: [package.json:6-8]()

## 3. Development Environment Setup

To set up the development environment for pydantic.run, follow these steps:

### 3.1 Prerequisites

Before starting, ensure you have:
- Node.js (latest LTS version recommended)
- npm (comes with Node.js)
- A Cloudflare account (for backend development)

### 3.2 Installation Steps

1. Clone the repository
2. Install dependencies:

```
npm install
```

This command will install all dependencies for the root project as well as all workspace packages due to the workspace configuration in the root package.json.

### 3.3 Development Scripts

The following npm scripts are available to assist with development:

| Script | Description |
|--------|-------------|
| `npm run format` | Format code using Prettier |
| `npm run lint` | Run ESLint to check for issues |
| `npm run typecheck` | Run TypeScript type checking across all workspaces |
| `npm run build` | Build the frontend application |
| `npm run dev` | Start the frontend development server |
| `npm run cf-typegen` | Generate TypeScript types for Cloudflare Workers |
| `npm run dev-backend` | Start the backend development server |

Sources: [package.json:9-17]()

## 4. Project Configuration

The project uses several configuration files to manage dependencies, formatting, and build settings.

### 4.1 Root Configuration

The root package.json file defines:
- Project metadata
- Workspace configuration
- Shared development scripts
- Root-level dependencies
- Formatting rules

```mermaid
graph TD
    subgraph "Root Configuration Files"
        rootPackage["package.json"]
    end
    
    rootPackage --> workspaces["Workspaces Configuration"]
    rootPackage --> scripts["Development Scripts"]
    rootPackage --> prettier["Prettier Configuration"]
    rootPackage --> deps["Core Dependencies"]
    
    deps --> cf["@cloudflare/workers-types"]
    deps --> eslint["@eslint/js"]
    deps --> formatter["prettier"]
    deps --> ts["typescript"]
    deps --> wrangler["wrangler - Cloudflare CLI"]
```

Prettier is configured with specific formatting rules to ensure consistent code style throughout the project:

```
prettier: {
  singleQuote: true,
  semi: false,
  trailingComma: all,
  tabWidth: 2,
  printWidth: 119,
  bracketSpacing: true
}
```

Sources: [package.json:18-28](), [package.json:29-37]()

## 5. Workspace Organization

The project uses npm workspaces to organize the codebase into distinct components. This approach allows for separation of concerns while still enabling shared development tooling and dependencies.

### 5.1 Frontend Workspace

The frontend workspace contains the browser-based application that users interact with. It includes the UI components, code editor, and Python execution environment.

Key components in the frontend workspace:

```mermaid
flowchart TD
    subgraph "Frontend Workspace"
        app["app.tsx - Main application component"]
        editor["editor.tsx - Code editor component"]
        monaco["monacoEditor.ts - Monaco editor integration"]
        tabs["tabs.tsx - Tab management"]
        store["store.ts - State management"]
        worker["worker.ts - Web Worker for Python execution"]
        pyodide["Pyodide integration"]
    end
    
    app --> editor
    app --> store
    app --> worker
    
    editor --> monaco
    editor --> tabs
    
    worker --> pyodide
```

### 5.2 Backend Workspace

The backend workspace contains the Cloudflare Worker that handles code storage and sharing functionality.

```mermaid
flowchart TD
    subgraph "Backend Workspace"
        worker["index.ts - Cloudflare Worker entry point"]
        routes["API routes"]
        storage["R2 storage integration"]
    end
    
    worker --> routes
    routes --> storage
```

Sources: [package.json:6-8]()

## 6. Development Workflow

The diagram below illustrates the typical development workflow for the pydantic.run project:

```mermaid
sequenceDiagram
    participant Developer
    participant Frontend
    participant Backend
    participant Cloud as "Cloudflare Services"
    
    Developer->>Frontend: Run "npm run dev"
    Frontend->>Developer: Local development server running
    
    Developer->>Backend: Run "npm run dev-backend"
    Backend->>Developer: Local Cloudflare Worker running
    
    Developer->>Frontend: Make changes to frontend code
    Frontend->>Developer: Hot reload with changes
    
    Developer->>Backend: Make changes to backend code
    Backend->>Developer: Worker restarts with changes
    
    Developer->>Frontend: Run "npm run build"
    Frontend->>Developer: Production build created
    
    Developer->>Backend: Deploy changes
    Backend->>Cloud: Deploy Worker to Cloudflare
```

### 6.1 Running the Frontend

To start the frontend development server:

```
npm run dev
```

This will start a local development server with hot reloading enabled.

### 6.2 Running the Backend

To start the backend development server:

```
npm run dev-backend
```

This utilizes Wrangler (Cloudflare's development tool) to run the Worker locally.

### 6.3 Type Checking and Linting

It's recommended to run type checking and linting regularly during development:

```
npm run typecheck
npm run lint
```

Sources: [package.json:9-17]()

## 7. Project Dependencies

The project depends on several key libraries and frameworks:

| Dependency | Purpose |
|------------|---------|
| TypeScript | Static typing for JavaScript |
| Wrangler | Cloudflare Workers development tool |
| Prettier | Code formatting |
| ESLint | Code linting |
| Pyodide | Python runtime for the browser |
| Monaco Editor | Code editor component |

Sources: [package.json:29-37]()

## 8. Repository Structure Visualization

Here's a comprehensive view of the repository structure showing how the different components relate to each other:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        root["pydantic.run Repository"]
        srcDir["src/ Directory"]
        configFiles["Configuration Files"]
        docs["Documentation"]
    end
    
    root --> srcDir
    root --> configFiles
    root --> docs
    
    srcDir --> frontendWorkspace["Frontend Workspace (src/frontend)"]
    srcDir --> backendWorkspace["Backend Workspace (src/backend)"]
    
    frontendWorkspace --> uiComponents["UI Components"]
    frontendWorkspace --> stateManagement["State Management"]
    frontendWorkspace --> pyodideIntegration["Pyodide Integration"]
    
    backendWorkspace --> workerLogic["Cloudflare Worker Logic"]
    backendWorkspace --> r2Integration["R2 Storage Integration"]
    backendWorkspace --> apiRoutes["API Routes"]
    
    configFiles --> packageJson["package.json"]
    configFiles --> tsConfig["TypeScript Configuration"]
    configFiles --> eslintConfig["ESLint Configuration"]
    
    docs --> readmeMd["README.md"]
    
    classDef important stroke-width:2px;
    class srcDir,frontendWorkspace,backendWorkspace important;
```

Sources: [package.json:6-8](), [README.md:1-7]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)

</details>



This document details the build and deployment processes for the pydantic.run project. It explains how the application is compiled, packaged, and deployed to different environments using automated workflows.

## Project Structure

The pydantic.run repository is structured as a monorepo with npm workspaces, as defined in the root package.json:

```mermaid
flowchart TD
    Root["pydantic-run (root)"] --> Packages["packages"]
    Packages --> Frontend["src/frontend"]
    Packages --> Backend["src/backend"]
    
    Root --> Configuration["Configuration Files"]
    Configuration --> Package["package.json"]
    Configuration --> Eslint[".eslintrc.json"]
    Configuration --> Prettier[".prettierrc"]
    
    Root --> CIConfig["CI Configuration"]
    CIConfig --> Workflows[".github/workflows/"]
```

Sources: [package-lock.json:1-22]()

## Build Process

The build process involves preparing both the frontend application and the backend Cloudflare Worker for deployment.

```mermaid
flowchart TD
    Install["npm install"] --> Lint["Lint Code"]
    Install --> BuildTest["Build & Test"]
    Lint --> CheckResult["Quality Checks"]
    BuildTest --> CheckResult
    CheckResult --> Deployment["Deployment Process"]
```

Sources: [.github/workflows/ci.yml:15-53]()

### Dependencies

The project depends on the following key tools and frameworks:

| Tool | Purpose |
|------|---------|
| Wrangler | Cloudflare Workers development and deployment tool |
| TypeScript | Typed JavaScript programming language |
| ESLint/Prettier | Code quality and formatting tools |
| Cloudflare Workers | Edge runtime platform |

Sources: [package-lock.json:14-21]()

## Deployment Pipeline

The deployment process is fully automated using GitHub Actions workflows. The CI/CD pipeline handles testing, building, and deploying the application to different environments.

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Pipeline"]
    Push["Push to main"] --> CI
    
    subgraph "CI Pipeline"
        Lint["lint job"] --> Check["check job"]
        Build["build job"] --> Check
    end
    
    Check --> DeployDecision{"Deployment
    Decision"}
    
    DeployDecision -->|"PR (from repo)"| DeployPreview["deploy-preview job"]
    DeployDecision -->|"main branch"| DeployProd["deploy job"]
    
    DeployPreview --> PreviewEnv["Preview Environment
    (URL from deploy output)"]
    
    DeployProd --> ProductionEnv["Production Environment
    (pydantic.run)"]
```

Sources: [.github/workflows/ci.yml:54-100]()

### Deployment Environments

The project uses two primary deployment environments:

1. **Preview Environment**: For testing changes before merging to main
2. **Production Environment**: The live application at pydantic.run

#### Preview Deployments

Preview deployments are automatically created for pull requests from within the repository. This allows reviewers to test changes in an isolated environment before merging.

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as "GitHub Actions"
    participant Wrangler as "Cloudflare Wrangler"
    participant Preview as "Preview Environment"
    
    Developer->>GitHub: Create PR
    GitHub->>GitHub: Run lint, build
    GitHub->>Wrangler: "wrangler deploy --environment previews"
    Wrangler->>Preview: Deploy worker
    Wrangler->>GitHub: Return deploy URL
    GitHub->>Developer: Add preview URL to PR
```

Sources: [.github/workflows/ci.yml:54-81]()

#### Production Deployment

Production deployments occur automatically when changes are pushed to the main branch:

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as "GitHub Actions"
    participant Wrangler as "Cloudflare Wrangler"
    participant Production as "pydantic.run (production)"
    
    Developer->>GitHub: Merge PR to main
    GitHub->>GitHub: Run lint, build
    GitHub->>Wrangler: "wrangler deploy"
    Wrangler->>Production: Deploy worker
    Production->>GitHub: Deployment successful
```

Sources: [.github/workflows/ci.yml:82-100]()

## Deployment Configuration

The deployment is managed through Cloudflare Wrangler, with configuration found in the backend directory.

### Wrangler Configuration

Wrangler uses environment variables and command-line arguments to configure the deployment:

```mermaid
flowchart LR
    Wrangler["wrangler deploy"] --> ApiToken["--api-token"]
    Wrangler --> Environment["--environment"]
    Wrangler --> Variables["--var"]
    
    ApiToken --> Auth["Cloudflare Authentication"]
    Environment --> Target["Target Environment"]
    Variables --> Runtime["Runtime Variables
    (e.g., GITHUB_SHA)"]
```

Sources: [.github/workflows/ci.yml:67-74](), [.github/workflows/ci.yml:95-100]()

### Environment Variables

Both preview and production deployments include a `GITHUB_SHA` environment variable to track which commit version is deployed.

## Continuous Integration

The CI process performs several quality checks before deployment:

1. **Linting**: Ensures code style and formatting standards are met
2. **Build Testing**: Verifies the application can be built successfully
3. **Dry Run Deployment**: Tests deployment configuration without publishing

```mermaid
flowchart TD
    Checkout["actions/checkout"] --> Setup["actions/setup-node"]
    Setup --> Install["npm install"]
    Install --> Lint["pre-commit hooks"]
    Install --> DryRun["wrangler deploy --dry-run"]
    
    Lint --> Results["Quality Check Results"]
    DryRun --> Results
```

Sources: [.github/workflows/ci.yml:15-42]()

## Manual Deployment Process

While the project primarily uses automated deployments, developers can also deploy manually using the following steps:

1. Install dependencies: `npm install`
2. Navigate to the backend directory: `cd src/backend`
3. Deploy using Wrangler: `npx wrangler deploy`

This requires proper Cloudflare credentials to be configured locally.

Sources: [.github/workflows/ci.yml:67-74]()

## Related Pages

For more information about the overall system architecture, see [System Architecture](#2) or for details about the frontend and backend components, see [Frontend Architecture](#2.1) and [Python Execution System](#2.2).

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document outlines the process and standards for contributing to the pydantic.run project. For information about the project setup and structure, see [Project Setup and Structure](#5.1). For information about building and deploying the application, see [Build and Deployment](#5.2).

## Overview of pydantic.run Contribution Process

pydantic.run is a browser-based Python sandbox that uses Pyodide to execute Python code directly in the browser. The project welcomes contributions including bug fixes, feature enhancements, documentation improvements, and performance optimizations.

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Fork Repository"]
    B --> C["Set Up Local Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Run Tests"]
    F --> G["Submit Pull Request"]
    G --> H["Code Review Process"]
    H --> I["Merge to Main Branch"]
```

Sources: `.gitignore`

## Development Environment Setup

### Prerequisites

To contribute to pydantic.run, you'll need:

- Node.js (LTS version recommended)
- npm or yarn
- Git
- A modern web browser (Chrome, Firefox, or Safari)

### Setting Up Your Development Environment

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install dependencies using `npm install` or `yarn`
4. Start the development server with `npm run dev` or `yarn dev`

The project includes:
- Node.js modules in `/node_modules`
- Build output in `/dist` and `/dist-ssr`
- Cloudflare Wrangler configuration in `.wrangler/`
- Python virtual environment in `.venv/`

Make sure to follow the `.gitignore` patterns to avoid committing unnecessary files.

Sources: `.gitignore`

## Code Style and Quality Standards

### TypeScript/React Guidelines

The frontend of pydantic.run is built with TypeScript and React. Follow these guidelines:

- Use TypeScript for type safety
- Follow the project's ESLint configuration
- Use functional components with React hooks
- Keep components focused on a single responsibility
- Structure code logically following the project organization

### Python Code Guidelines

For Python code (especially code that will run in Pyodide):

- Follow PEP 8 style guidelines
- Use type annotations where appropriate
- Write comprehensive docstrings
- Consider Pyodide-specific limitations and workarounds
- Avoid platform-specific code that won't run in the browser

### File Organization and Architecture

```mermaid
flowchart TD
    subgraph "Frontend Components"
        app["App Component (app.tsx)"] --> editor["Editor Component (editor.tsx)"]
        app --> tabs["Tabs Component (tabs.tsx)"]
        editor --> monacoEditor["Monaco Editor (monacoEditor.ts)"]
    end
    
    subgraph "Python Execution"
        worker["Web Worker (worker.ts)"] --> pyodide["Pyodide Runtime"]
        pyodide --> prepareEnv["Environment Setup (prepare_env.py)"]
    end
    
    subgraph "State Management"
        store["Store (store.ts)"] --> cloudflare["Cloudflare API"]
        cloudflare --> storage["R2 Storage"]
    end
    
    app --> worker
    app --> store
```

Sources: `.gitignore`

## Pull Request Process

### Branch Naming

Use descriptive branch names with prefixes that indicate the type of change:

- `feature/` for new features
- `fix/` for bug fixes
- `docs/` for documentation changes
- `refactor/` for code refactoring

### Commit Guidelines

- Write clear, concise commit messages
- Use the imperative mood ("Add feature" not "Added feature")
- Reference issue numbers when applicable

### Pull Request Workflow

1. Create a new branch from the main branch
2. Make your changes following the code style guidelines
3. Ensure all tests pass
4. Submit a pull request to the main repository
5. Address review feedback
6. Once approved, your PR will be merged

Sources: `.gitignore`

## Testing Requirements

### Frontend Testing

- Write unit tests for React components
- Test UI interactions and state changes
- Ensure responsive design works across different screen sizes

### Web Worker and Python Testing

- Test Python code execution in the Pyodide environment
- Verify proper error handling
- Test with different Python dependencies

### End-to-End Testing

- Test the full workflow from code editing to execution
- Verify sandbox persistence and sharing features
- Test in different browsers for compatibility

Sources: `.gitignore`

## Documentation Standards

### Code Documentation

- Use JSDoc comments for TypeScript/JavaScript functions and classes
- Write clear docstrings for Python functions and classes
- Document complex algorithms and workflows

### User Documentation

- Update user-facing documentation for new features
- Provide examples demonstrating functionality
- Keep documentation in sync with the implemented features

### Wiki Contributions

- Follow the same PR process for wiki contributions
- Maintain consistent style and formatting
- Update related wiki pages when necessary

## Working with the Codebase

### Key Files and Directories

| Path | Description |
|------|-------------|
| `src/` | Frontend source code (TypeScript/React) |
| `src/worker.ts` | Web Worker implementation for Python execution |
| `src/prepare_env.py` | Python environment setup script |
| `src/store.ts` | State management and persistence |
| `public/` | Static assets |
| `wrangler/` | Cloudflare Workers configuration |

### Common Development Tasks

| Task | Command |
|------|---------|
| Start development server | `npm run dev` or `yarn dev` |
| Run tests | `npm test` or `yarn test` |
| Build for production | `npm run build` or `yarn build` |
| Lint code | `npm run lint` or `yarn lint` |

Sources: `.gitignore`

## Getting Help

If you need help with the contribution process:

- Open an issue in the GitHub repository
- Reach out to maintainers
- Check existing documentation

Remember that pydantic.run is a browser-based Python sandbox, so all Python code needs to run within the constraints of the Pyodide environment.

Sources: `.gitignore`

---

# Page: APIs and Integration

# APIs and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [create_sandbox_demo.html](create_sandbox_demo.html)

</details>



This document covers the external APIs and integration points available for developers who want to integrate with or embed pydantic.run in their applications. For information about the internal architecture and systems, see [System Architecture](#2).

## Overview

pydantic.run provides a simple HTTP API that allows developers to programmatically create new sandboxes with predefined code files. This enables scenarios such as:

- Creating interactive code examples for documentation
- Generating shareable Python snippets with pre-populated content
- Embedding runnable code examples in blogs, tutorials, or educational materials

## Creating Sandboxes Programmatically

The primary integration point for pydantic.run is the `/new` API endpoint, which allows you to create sandboxes with specific file content.

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "/new Endpoint" as CloudflareWorker
    participant "store.ts" as Store
    participant "R2 Storage" as Storage
    
    Client->>CloudflareWorker: GET /new with files parameter
    CloudflareWorker->>Store: Process files data
    Store->>Storage: Save files content
    Storage-->>Store: Return readKey
    Store-->>CloudflareWorker: Return readKey
    CloudflareWorker-->>Client: 302 Redirect to /readKey
```

Sources: [README.md:60-96]()

### API Endpoint

The main API endpoint is:

```
https://pydantic.run/new
```

This endpoint accepts GET requests with parameters that define the code files to be included in the sandbox.

### Request Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `files` | JSON string | Array of file objects defining the code files for the sandbox |
| `tab` | string (optional) | Name of the file tab to open by default |

Each file object in the `files` array should have the following structure:

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | The name of the file |
| `content` | string | The content of the file |
| `activeIndex` | number (optional) | Indicates which file/tab is open by default (highest value wins) |

### Response Handling

The `/new` endpoint responds with a 302 redirect to the newly created sandbox URL. This means you can direct users to the endpoint URL, and they will be automatically redirected to the sandbox with your code.

If the same `files` parameter is provided in multiple requests, the system will reuse the same sandbox, ensuring consistent URLs for identical code snippets.

Sources: [README.md:60-73]()

## Code Persistence and Sandbox URL Structure

When a sandbox is created, the system generates unique identifiers:

```mermaid
graph TD
    A["Client Request"] --> B["CloudflareWorker (/new)"]
    B --> C{"store.ts Check<br/>Existing Sandbox"}
    
    C -->|"No match found"| D["Create New Sandbox"]
    D --> E["Generate readKey"]
    E --> F["Generate writeKey"]
    F --> G["Store in R2 Storage"]
    G --> H["Return readKey in URL"]
    H --> I["Store writeKey in localStorage"]
    
    C -->|"Match found"| J["Reuse Existing Sandbox"]
    J --> K["Return readKey in URL"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:60-73]()

### URL Structure

The resulting sandbox URL will be in the format:

```
https://pydantic.run/{readKey}
```

Where `{readKey}` is a unique identifier for the sandbox.

## Integration Example

Here's a simple example of how to create a link to a new sandbox with predefined content:

```html
<script>
  const files = [
    {
      name: 'main.py',
      content: 'print("This is an example!")',
      activeIndex: 1,
    },
    {
      name: 'another.py',
      content: 'x = 42\nprint(f"The answer is {x}")',
    },
  ]
  const redirectUrl = new URL('https://pydantic.run/new')
  redirectUrl.searchParams.append('files', JSON.stringify(files))
  
  // Create link element
  const link = document.createElement('a')
  link.href = redirectUrl.toString()
  link.textContent = 'Create sandbox'
  document.body.appendChild(link)
</script>
```

Sources: [create_sandbox_demo.html:1-17](), [README.md:74-96]()

### Tab Selection

You can use the `tab` parameter to specify which file should be selected by default when the sandbox loads. This is an alternative to using `activeIndex` in file objects and has the advantage of reusing the same sandbox URL for requests that only differ in the selected tab.

Sources: [README.md:72-73]()

## Embedding in Websites and Documentation

You can embed a pydantic.run sandbox in an iframe on your website:

```html
<iframe 
  src="https://pydantic.run/{readKey}" 
  width="100%" 
  height="500" 
  frameborder="0"
></iframe>
```

Replace `{readKey}` with the identifier of your sandbox.

## Common Use Cases

### Documentation Examples

pydantic.run is particularly useful for creating interactive code examples in documentation. For instance, to demonstrate how to use Pydantic models:

```javascript
const files = [{
  name: 'example.py',
  content: `
import pydantic

class User(pydantic.BaseModel):
    id: int
    name: str
    email: pydantic.EmailStr

user = User(id=1, name="John Doe", email="john@example.com")
print(user.model_dump_json(indent=2))
  `,
  activeIndex: 1
}]

const url = new URL('https://pydantic.run/new')
url.searchParams.append('files', JSON.stringify(files))
```

### Multi-file Examples

For more complex examples involving multiple files:

```javascript
const files = [
  {
    name: 'models.py',
    content: `
import pydantic

class Item(pydantic.BaseModel):
    name: str
    price: float
    is_offer: bool = False
    `
  },
  {
    name: 'main.py',
    content: `
from models import Item

item = Item(name="Laptop", price=999.99)
print(item.model_dump())
    `,
    activeIndex: 1
  }
]

const url = new URL('https://pydantic.run/new')
url.searchParams.append('files', JSON.stringify(files))
```

## Dependencies in Shared Code

When creating code examples, be aware that dependencies are handled in the following ways:

1. **Inferred from imports**: By default, the system will analyze import statements and install required packages.

2. **Explicit declaration**: For more control, you can use PEP 723 inline script metadata to specify dependencies:

```python
# /// script
# dependencies = ["pydantic", "email-validator"]
# ///
import pydantic

class User(pydantic.BaseModel):
    email: pydantic.EmailStr

print(User(email="user@example.com"))
```

Sources: [README.md:11-58]()

## Technical Implementation Details

The `/new` endpoint is implemented as a Cloudflare Worker that processes the request, checks for existing matching sandboxes, and interacts with Cloudflare's R2 object storage to persist the code files.

When a request is made:

1. The Cloudflare Worker parses the `files` parameter
2. It checks if a sandbox with identical content already exists
3. If found, it redirects to the existing sandbox
4. If not, it creates a new sandbox, storing the files in R2 storage
5. The user is redirected to the sandbox URL containing the read key

The storage system is designed to retain code snippets for approximately one year.

Sources: [README.md:7]()

## Limitations

- The pydantic.run API is designed for sandbox creation only; there's no public API for updating existing sandboxes without the writeKey
- Binary packages are limited to versions pre-compiled for Pyodide
- There are implicit limits on file sizes and request payload size

## Related Documentation

For more information on how the code persistence system works internally, see [Code Persistence System](#2.3).

For details on the Python execution environment, see [Python Execution System](#2.2).