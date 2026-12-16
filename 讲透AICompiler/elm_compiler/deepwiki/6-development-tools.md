<!-- source: DeepWiki mcp.deepwiki.com · repo elm/compiler · page 6 Development Tools · fetched 2026-11-17 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)
- [worker/elm.cabal](worker/elm.cabal)
- [worker/elm.json](worker/elm.json)
- [worker/outlines/compile/elm.json](worker/outlines/compile/elm.json)
- [worker/outlines/repl/elm.json](worker/outlines/repl/elm.json)
- [worker/src/Artifacts.hs](worker/src/Artifacts.hs)
- [worker/src/Cors.hs](worker/src/Cors.hs)
- [worker/src/Endpoint/Compile.hs](worker/src/Endpoint/Compile.hs)
- [worker/src/Endpoint/Quotes.hs](worker/src/Endpoint/Quotes.hs)
- [worker/src/Endpoint/Repl.hs](worker/src/Endpoint/Repl.hs)
- [worker/src/Errors.elm](worker/src/Errors.elm)
- [worker/src/Main.hs](worker/src/Main.hs)

</details>



This document provides an overview of the development tools included in the Elm compiler suite. These tools facilitate Elm development through interactive execution environments, local development servers, and web-based components. For information about installation and distribution of Elm itself, see [Installation and Distribution](#5).

## Overview of Development Tools

The Elm compiler includes several development tools designed to streamline the programming experience:

1. **REPL (Read-Eval-Print Loop)** - An interactive console for testing Elm expressions, declarations, and modules
2. **Reactor** - A local development server that helps with viewing and testing Elm files
3. **Web-based Components** - Tools that enable online compilation and code evaluation

```mermaid
flowchart TD
    subgraph "Elm Development Tools"
        REPL["REPL\n(terminal/src/Repl.hs)"]
        Reactor["Reactor\n(terminal/src/Develop.hs)"]
        WebTools["Web-based Tools\n(worker/src/Main.hs)"]
    end

    REPL --> ReplCLI["Command-line Interface"]
    REPL --> ReplState["State Management"]
    
    Reactor --> Server["Dev Server"]
    Reactor --> FileServe["Static File Serving"]
    Reactor --> ElmCompile["On-demand Compilation"]
    
    WebTools --> OnlineCompiler["Online Compiler\n(Endpoint/Compile.hs)"]
    WebTools --> WebRepl["Web REPL\n(Endpoint/Repl.hs)"]
    WebTools --> OtherServices["Other Services"]
```

Sources: [terminal/src/Repl.hs:1-894](), [terminal/src/Develop.hs:1-201](), [worker/src/Main.hs:1-80]()

## REPL (Read-Eval-Print Loop)

The REPL provides an interactive environment for evaluating Elm code. It maintains a state of imports, type definitions, and value declarations throughout a session.

### Usage and Commands

The REPL is accessed through the `elm repl` command in the terminal and supports several commands:

| Command | Description |
|---------|-------------|
| `:help` | Display help information |
| `:reset` | Reset the REPL state |
| `:exit` or `:quit` | Exit the REPL |

It accepts four main types of input:

1. **Expressions** - Evaluated and displayed immediately
2. **Declarations** - Added to the current session state
3. **Type definitions** - Added to the type environment
4. **Import statements** - Make modules available in the session

### Architecture

```mermaid
flowchart TD
    Input["User Input"] --> Categorize["categorize()"]
    Categorize --> InputType{"Input Type"}
    
    InputType -->|"Expression"| Expr["Expr ByteString"]
    InputType -->|"Declaration"| Decl["Decl Name ByteString"]
    InputType -->|"Type"| Type["Type Name ByteString"]
    InputType -->|"Import"| Import["Import ModuleName ByteString"]
    InputType -->|"Command"| Command["Command (Reset/Exit/Help)"]
    
    Expr --> Evaluate["eval()"]
    Decl --> Evaluate
    Type --> Evaluate
    Import --> Evaluate
    Command --> HandleCommand["handleCommand()"]
    
    Evaluate --> Compile["compile()"]
    Compile --> Output["Output Result"]
    
    subgraph "State Management"
        ReplState["State\n- imports\n- types\n- decls"]
    end
    
    Evaluate --> ReplState
    ReplState --> Evaluate
```

Sources: [terminal/src/Repl.hs:130-326](), [terminal/src/Repl.hs:426-539]()

The REPL implementation:

1. Reads user input through a loop
2. Categorizes the input as an expression, declaration, type, import, or command
3. Evaluates the input by:
   - Compiling the combined state with the new input
   - Updating the state with new declarations/imports
   - Rendering output to the user
4. Maintains persistent state between inputs

### Web-based REPL

The Elm ecosystem also includes a web-based REPL, implemented as part of the worker package and exposed through an HTTP endpoint.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Repl Endpoint"
    participant Compiler as "Elm Compiler"
    participant Artifacts as "Cached Artifacts"
    
    Client->>Server: POST /repl (state, entry)
    Server->>Compiler: compile(artifacts, state, entry)
    Compiler->>Artifacts: fetch interfaces & objects
    Artifacts-->>Compiler: return cached results
    Compiler-->>Server: return outcome
    
    alt Success with new definition
        Server-->>Client: Return JavaScript
    else Success with new import or type
        Server-->>Client: Return notification
    else Error
        Server-->>Client: Return error report
    end
```

Sources: [worker/src/Endpoint/Repl.hs:1-222](), [worker/src/Main.hs:38-46]()

## Reactor

The Reactor is a local development server that provides a convenient way to view and test Elm files without manual compilation steps.

### Features

- File system navigation through a web interface
- On-demand compilation of Elm files
- Automatic display of compilation errors
- Static file serving
- Live code highlighting for non-Elm files

### Architecture

```mermaid
flowchart TD
    Request["HTTP Request"] --> Router["Request Router"]
    
    Router --> ServeFiles["serveFiles()"]
    Router --> ServeDir["serveDirectoryWith()"]
    Router --> ServeAssets["serveAssets()"]
    Router --> Error404["error404()"]
    
    ServeFiles --> IsElm{"Is .elm file?"}
    
    IsElm -->|"Yes"| ServeElm["serveElm()"]
    IsElm -->|"No"| ServePretty["serveFilePretty()"]
    
    ServeElm --> Compile["compile()"]
    Compile --> BuildArtifacts["Build.fromPaths()"]
    BuildArtifacts --> GenerateJS["Generate.dev()"]
    GenerateJS --> WriteHTML["writeBuilder HTML"]
    
    subgraph "Error Handling"
        CompileError["Compilation Error"]
        CompileError --> RenderError["Help.makePageHtml()"]
    end
    
    Compile --> CompileError
```

Sources: [terminal/src/Develop.hs:50-166](), [terminal/src/Develop/Generate/Index.hs:1-195]()

### UI Components

The Reactor includes several UI components:

1. **Index page** - A directory listing with links to files and folders
2. **Error display** - Rich error messages with code highlighting
3. **Code viewer** - Syntax highlighting for various file types
4. **Application view** - Compiled Elm applications displayed in the browser

These components are built using a combination of server-side HTML generation and Elm code for the frontend.

Sources: [terminal/src/Develop/Generate/Help.hs:1-50](), [terminal/src/Develop/StaticFiles/Build.hs:1-74]()

## Web-based Components

The Elm toolchain includes web-based components that enable online development environments.

### Online Compiler

The online compiler allows Elm code to be compiled and run in the browser, without requiring a local installation.

```mermaid
flowchart TD
    Request["HTTP Request"] --> CompileEndpoint["compile endpoint"]
    
    CompileEndpoint --> ParseSource["Parse Source Code"]
    ParseSource --> CheckImports["Check Imports"]
    CheckImports --> CompileCode["Compile Code"]
    CompileCode --> GenerateJS["Generate JavaScript"]
    
    CompileCode -->|"Error"| RenderError["Render Error"]
    
    GenerateJS --> ResponseV1["HTML Response (V1)"]
    GenerateJS --> ResponseV2["JSON Response (V2)"]
    RenderError --> ErrorResponseV1["Error HTML (V1)"]
    RenderError --> ErrorResponseV2["Error JSON (V2)"]
```

Sources: [worker/src/Endpoint/Compile.hs:70-305](), [worker/src/Main.hs:38-46]()

The online compiler supports two versions of its API:
- **V1** - Returns HTML with embedded JavaScript
- **V2** - Returns JSON that can be processed by client applications

### Worker Architecture

The web-based components are implemented as a worker service with multiple endpoints:

```mermaid
flowchart LR
    Server["HTTP Server\n(worker/src/Main.hs)"] --> Endpoints
    
    subgraph Endpoints
        Compile["Compile (/compile, /compile/v2)"]
        Repl["REPL (/repl)"]
        Quotes["Quotes (/quotes)"]
        Slack["Slack Invites (/slack-invite)"]
        Static["Static Assets"]
    end
    
    subgraph "Shared Components"
        Artifacts["Artifacts\n- Interfaces\n- Object Code"]
        CORS["CORS Handling"]
    end
    
    Compile --> Artifacts
    Repl --> Artifacts
    Endpoints --> CORS
```

Sources: [worker/src/Main.hs:1-80](), [worker/src/Artifacts.hs:1-156](), [worker/src/Cors.hs:1-49]()

### Integration with Elm Websites

These web components are used on official Elm websites to provide interactive experiences:

- **Online Editor** - Allows writing and running Elm code in the browser
- **Package Documentation** - Interactive examples in package documentation
- **Elm Guide** - Code examples that can be modified and run

The worker service is designed with cross-origin resource sharing (CORS) controls to allow these interactions from approved domains.

Sources: [worker/src/Endpoint/Compile.hs:58-64](), [worker/src/Endpoint/Repl.hs:48-54]()

## Common Infrastructure

The development tools share common infrastructure components:

### Package Caching

Both REPL and Reactor use a package caching system to store downloaded packages and precomputed artifacts:

```mermaid
flowchart LR
    subgraph "Package Cache System"
        Cache["Stuff.PackageCache"]
        ElmHome["Elm Home Directory"]
        
        Cache --> Details["details()"]
        Cache --> Interfaces["interfaces()"]
        Cache --> Objects["objects()"]
        Cache --> ElmHome
    end
    
    REPL --> Cache
    Reactor --> Cache
    Worker --> Cache
```

Sources: [builder/src/Stuff.hs:1-180](), [worker/src/Artifacts.hs:44-50]()

### Build Process

All tools leverage the common build system for compilation:

1. **Build.fromPaths** - Compiles specific file paths (used by Reactor)
2. **Build.fromExposed** - Compiles all exposed modules (used by Make)
3. **Build.fromRepl** - Specialized for REPL compilation

Sources: [builder/src/Build.hs:187-219](), [builder/src/Build.hs:137-163](), [builder/src/Build.hs:872-917]()

## Backend Implementation Details

The development tools are implemented in Haskell using the following key components:

| Component | Purpose | Primary Files |
|-----------|---------|--------------|
| REPL | Interactive code evaluation | terminal/src/Repl.hs |
| Reactor | Development server | terminal/src/Develop.hs |
| Web Worker | Online compilation services | worker/src/Main.hs and worker/src/Endpoint/* |
| Build System | Compilation and artifacts | builder/src/Build.hs |
| Package Management | Dependency handling | builder/src/Elm/Details.hs, builder/src/Stuff.hs |

All these tools interact with the core Elm compiler components to provide a cohesive development experience.

---

