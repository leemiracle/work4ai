<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 8 Development Tools · fetched 2026-11-24 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Actor.hs](src/lib/Actor.hs)
- [src/lib/IncState.hs](src/lib/IncState.hs)
- [src/lib/Live/Eval.hs](src/lib/Live/Eval.hs)
- [src/lib/Live/Web.hs](src/lib/Live/Web.hs)
- [src/lib/RenderHtml.hs](src/lib/RenderHtml.hs)
- [src/lib/SourceIdTraversal.hs](src/lib/SourceIdTraversal.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)
- [static/dynamic.html](static/dynamic.html)
- [static/index.ts](static/index.ts)
- [static/style.css](static/style.css)

</details>



## Purpose and Scope

This document describes the development tools available in Dex for interacting with the language system. These tools provide different interfaces and workflows for developing Dex code, including command-line interactions, script execution, browser-based development, and documentation generation. For information about the language itself, see the other wiki pages covering the compiler pipeline, intermediate representations, and standard library.

## Overview

Dex provides four main development interfaces:

1. **REPL Mode**: Interactive command-line interface for exploring Dex expressions
2. **Script Mode**: Execute Dex script files (.dx) as complete programs
3. **Web Mode**: Browser-based interactive development environment with live code updates
4. **HTML Generation**: Create static HTML documentation from Dex source files

These tools share the same core evaluation infrastructure but provide different user experiences suited to various development workflows.

```mermaid
flowchart TB
    subgraph "User Interfaces"
        CLI["Command Line Interface (dex)"]
        CLI --> REPL["REPL Mode"]
        CLI --> Script["Script Mode"]
        CLI --> Web["Web Interface"]
        CLI --> HTML["HTML Generation"]
    end
    
    subgraph "Core Infrastructure"
        TopLevel["TopLevel.hs
        Evaluation Engine"]
        
        REPL --> TopLevel
        Script --> TopLevel
        Web --> TopLevel
        HTML --> TopLevel
    end
    
    subgraph "Rendering"
        RenderHtml["RenderHtml.hs"]
        HTML --> RenderHtml
        Web --> RenderHtml
    end
    
    subgraph "Live Environment"
        LiveEval["Live/Eval.hs"]
        IncState["IncState.hs"]
        Actor["Actor.hs"]
        
        Web --> LiveEval
        LiveEval --> TopLevel
        LiveEval --> IncState
        LiveEval --> Actor
    end
```

Sources: [src/dex.hs:42-70](), [src/lib/TopLevel.hs:1-16](), [src/lib/RenderHtml.hs:1-11](), [src/lib/Live/Web.hs:1-7]()

## Command Line Interface

The command-line interface is implemented in `dex.hs` and provides access to all development tools. The following table shows the main commands and their purposes:

| Command | Description | Main Options |
|---------|-------------|--------------|
| `repl` | Interactive REPL mode | `--lib-path`, `--prelude` |
| `script FILE` | Run a Dex script file | `--outfmt`, `-O` (optimize) |
| `web FILE` | Launch web server for a file | `--backend`, `--lib-path` |
| `generate-html FILE DEST` | Generate HTML documentation | `--lib-path` |
| `clean` | Clear cached results | None |

Common options across all commands include:

- `--backend`: Select execution backend (LLVM, LLVM-MC, LLVM-CUDA)
- `--lib-path`: Path to Dex libraries
- `--prelude`: Custom prelude file
- `-O`: Enable optimization
- `--print`: Select print backend (haskell/dex)
- `--loglevel`: Set log level (normal/debug)

Sources: [src/dex.hs:42-70](), [src/dex.hs:110-154](), [dex.cabal:224-259]()

## REPL Mode

The REPL (Read-Eval-Print Loop) provides an interactive command-line interface for exploratory programming and experimentation.

### Features

- Incremental code entry and evaluation
- Command history navigation
- Tab completion for variable names and keywords
- Multi-line input support
- Error reporting with source location information

### Implementation

The REPL is implemented in `dex.hs` and uses Haskeline for terminal interaction:

```mermaid
flowchart TB
    User["User Input"] --> ReadLine["readMultiline
    (Haskeline)"]
    
    ReadLine --> Parse["parseTopDeclRepl"]
    Parse --> SourceBlock["SourceBlock"]
    
    SourceBlock --> Eval["evalSourceBlockRepl"]
    Eval --> TopLevel["TopLevel.evalSourceBlockIO"]
    
    TopLevel --> Result["Evaluation Result"]
    Result --> StdOut["Standard Output"]
    
    subgraph "Completion"
        TabKey["Tab Key"] --> CompletionFn["dexCompletions"]
        CompletionFn --> Keywords["Keywords"]
        CompletionFn --> VarNames["Variable Names"]
    end
```

The REPL processes user input through a loop that:
1. Reads a block of code using `readSourceBlock`
2. Evaluates it using `evalSourceBlockRepl`
3. Outputs the results
4. Returns to step 1

Sources: [src/dex.hs:77-108](), [src/dex.hs:59-66](), [src/TopLevel.hs:169-193]()

## Script Mode

Script mode executes Dex source files as complete programs, supporting different output formats.

### Features

- Execution of standalone .dx script files
- Multiple output formats:
  - `literate`: Default format showing both code and results
  - `result-only`: Shows only evaluation results
- Optimization support for better performance

### Implementation

Script mode execution flow:

```mermaid
flowchart TB
    Script["Dex Script (.dx)"] --> ReadFile["readFileText"]
    ReadFile --> Parse["parseSourceBlocks"]
    Parse --> Blocks["[SourceBlock]"]
    
    Blocks --> ForEachBlock["For each block"]
    ForEachBlock --> Eval["evalSourceBlockRepl"]
    Eval --> TopLevel["TopLevel.evalSourceBlockIO"]
    
    TopLevel --> Output["Output (based on format)"]
    Output --> Format{"Output Format"}
    Format -->|"literate"| TextDoc["Show Code & Results"]
    Format -->|"result-only"| ResultOnly["Show Only Results"]
```

Sources: [src/dex.hs:46-56](), [src/TopLevel.hs:169-193]()

## Web Mode

Web mode provides a browser-based interactive development environment with live updates as code changes.

### Features

- Live updates as source files are modified
- Syntax highlighting with hoverable code elements
- Visual status indicators for execution state
- Rich output display (text, HTML, visualizations)
- Code structure visualization
- Error highlighting with source location

### Architecture

The web interface consists of server and client components:

```mermaid
flowchart TB
    Source["Source File"] --> FileWatcher["FileWatcher
    (Actor.hs)"]
    
    FileWatcher --> CellParser["CellParser
    (Live/Eval.hs)"]
    
    CellParser --> DagEvaluator["DagEvaluator
    (Live/Eval.hs)"]
    
    DagEvaluator --> TopLevel["TopLevel.evalSourceBlockIO"]
    TopLevel --> DagEvaluator
    
    DagEvaluator --> RenderResults["renderResults
    (RenderHtml.hs)"]
    
    RenderResults --> WebServer["HTTP Server
    (Live/Web.hs)"]
    
    WebServer --> SSE["Server-Sent Events
    (/getnext)"]
    
    WebServer --> StaticAssets["Static Assets
    (index.js, style.css)"]
    
    SSE --> Browser["Web Browser"]
    StaticAssets --> Browser
    
    Browser --> DOM["DOM Manipulation
    (index.ts)"]
```

This architecture uses:

- **Actor Model**: Concurrent components that communicate via messages
- **Incremental Computation**: Efficient updates by tracking what has changed
- **Server-Sent Events**: Pushing updates to the browser in real-time

The web interface visually displays:
- Source code with syntax highlighting
- Execution status (waiting, running, complete, error)
- Output results (text, HTML, errors)
- Hover information for code elements

Sources: [src/lib/Live/Web.hs:1-75](), [src/lib/Live/Eval.hs:1-386](), [src/lib/Actor.hs:1-226](), [src/lib/IncState.hs:1-280](), [static/index.ts:1-416](), [static/dynamic.html:1-15]()

## HTML Generation

HTML generation creates static HTML documentation from Dex source files, useful for tutorials, examples, and documentation.

### Features

- Syntax highlighting
- Rich output display (text, HTML, visualizations)
- Code structure visualization
- Error reporting with source location
- Markdown rendering for prose blocks

### Implementation

HTML generation process:

```mermaid
flowchart TB
    Source["Source File"] --> EvalFile["evalFileNonInteractive"]
    EvalFile --> CellsState["CellsState"]
    
    CellsState --> RenderResults["renderResults"]
    RenderResults --> RenderUpdate["RenderingUpdate"]
    
    RenderUpdate --> RenderHTML["renderStandaloneHTML"]
    RenderHTML --> HTMLFile["HTML File"]
    RenderHTML --> JSONFile["JSON File (data)"]
    
    subgraph "Rendering Pipeline"
        RenderCell["renderCell"]
        RenderSourceBlock["renderSourceBlock"]
        RenderOutputs["renderOutputs"]
        
        RenderCell --> RenderSourceBlock
        RenderCell --> RenderOutputs
    end
```

The HTML output includes:
- Syntax-highlighted source code
- Evaluation results (text, HTML, errors)
- CSS styling for visual presentation
- JavaScript for interactive features

Sources: [src/lib/Live/Web.hs:36-42](), [src/lib/RenderHtml.hs:269-298](), [src/lib/Live/Eval.hs:50-66]()

## Incremental Computation and Live Updates

The web interface and HTML generation rely on an incremental computation system that efficiently updates only what has changed.

### Core Components

1. **IncState**: Type class for state that can be updated incrementally
   - Defines the `Delta` type family for change representations
   - Provides `applyDiff` method to apply changes to state

2. **Actor System**: Concurrent components that communicate via messages
   - `Mailbox`: Message-passing interface
   - `StateServer`: Shared state with subscription model

3. **Live Evaluation**: Real-time evaluation engine
   - `FileWatcher`: Monitors source files for changes
   - `CellParser`: Parses source into blocks
   - `DagEvaluator`: Manages evaluation dependencies

```mermaid
flowchart TB
    subgraph "Incremental State Model"
        IncState["IncState Type Class"]
        Delta["Delta Type Family"]
        ApplyDiff["applyDiff Method"]
        
        IncState --> Delta
        IncState --> ApplyDiff
    end
    
    subgraph "Actor Model"
        Actor["Actor Type Class"]
        Mailbox["Mailbox"]
        StateServer["StateServer"]
        
        Actor --> Mailbox
        Mailbox --> StateServer
    end
    
    subgraph "Live Evaluation"
        FileWatcher["FileWatcher"]
        CellParser["CellParser"]
        DagEvaluator["DagEvaluator"]
        
        FileWatcher --> CellParser
        CellParser --> DagEvaluator
        DagEvaluator --> StateServer
    end
    
    IncState --> FileWatcher
    IncState --> CellParser
    IncState --> DagEvaluator
    
    Actor --> FileWatcher
    Actor --> CellParser
    Actor --> DagEvaluator
```

This incremental computation system is crucial for maintaining responsiveness in the web interface, as it allows for efficient updates when code changes.

Sources: [src/lib/IncState.hs:1-280](), [src/lib/Actor.hs:1-226](), [src/lib/Live/Eval.hs:83-193]()

## Cache System

Dex includes a caching system that improves performance across multiple runs by storing:

1. **Module Evaluations**: Compiled modules with their dependencies
2. **Parsed Dependencies**: Module import relationships
3. **Object Code**: Compiled native code

The cache is managed through:
- `loadCache`: Load cached state at startup
- `storeCache`: Store state to disk
- `clearCache`: Remove the cache file

Sources: [src/lib/TopLevel.hs:720-788](), [src/dex.hs:70]()

## Conclusion

Dex's development tools provide a comprehensive set of interfaces for different workflows, from interactive exploration in the REPL to rich visualization in the web interface. All tools share the same core evaluation infrastructure, ensuring consistent behavior across different interfaces.

The incremental computation model and actor system enable efficient updates and a responsive development experience in the web interface, while the HTML generation capability makes it easy to create rich documentation and tutorials.

These tools, together with the core language features, form a complete environment for developing array programs in Dex.

---

