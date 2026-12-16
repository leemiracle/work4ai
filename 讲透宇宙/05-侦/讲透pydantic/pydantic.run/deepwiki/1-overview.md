<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic.run · page 1 Overview · fetched 2026-11-25 -->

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

