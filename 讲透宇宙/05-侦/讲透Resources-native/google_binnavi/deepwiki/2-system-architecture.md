<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build.xml](build.xml)
- [pom.xml](pom.xml)
- [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java](src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java)
- [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java](src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java)
- [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java](src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java)
- [src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java](src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java)

</details>



This document provides a technical overview of the BinNavi system architecture, describing its main components and their interactions. For information about building and installing BinNavi, see [Build and Installation](#3).

## Overview

BinNavi is a binary analysis IDE designed as a modular system with several key subsystems that work together to provide functionality for inspecting, navigating, and analyzing disassembled code. The architecture follows a layered approach with clear separation between the data storage, business logic, and presentation layers.

```mermaid
graph TD
    subgraph "Core Components"
        BinNavi["BinNavi Application"] --> DB["Database System"]
        BinNavi --> GUI["ZyGraph Visualization"]
        BinNavi --> REIL["REIL Translation System"]
        BinNavi --> Debug["Debug Client System"]
    end
    
    subgraph "External Dependencies"
        PostgreSQL[(PostgreSQL)]
        yFiles["yFiles Graph Library"]
        IDA["IDA Pro"]
        DynamoRIO["DynamoRIO"]
    end
    
    DB <--> PostgreSQL
    GUI --> yFiles
    BinNavi <--> IDA
    Debug <--> DynamoRIO
```

Sources: [README.md:6-12](), [README.md:16-24]()

## Database System

The Database System is responsible for storing and retrieving all analysis data, including disassembled code, user comments, graph layouts, and project organization. BinNavi uses PostgreSQL as its backing store.

```mermaid
graph TD
    subgraph "Database System Components"
        SQLAPI["SQL Provider API"] --> PostgreSQLProvider["PostgreSQL Provider"]
        PostgreSQLProvider --> Functions["Database Functions"]
        Functions --> DataModel["Data Model"]
    end
    
    subgraph "Function Types"
        Functions --> DBFuncs["PostgreSQLDatabaseFunctions"]
        Functions --> SectionFuncs["PostgreSQLSectionFunctions"]
        Functions --> CommentFuncs["PostgreSQLCommentFunctions"]
        Functions --> ImportFuncs["PostgreSQLDataImporter"]
    end
    
    subgraph "Data Objects"
        DataModel --> Module["Module"]
        DataModel --> Project["Project"]
        DataModel --> Function["Function"]
        DataModel --> Instruction["Instruction"]
        DataModel --> Comment["Comment"]
    end
    
    API["External API Layer"] --> SQLAPI
    API --> DataModel
```

The `Database` class serves as the main interface for interacting with the database system. It provides methods for connecting to the database, loading data, and accessing projects and modules stored in the database.

Key responsibilities of the Database System:
- Establishing and maintaining database connections
- Loading and saving disassembly data
- Managing projects, modules, and other data objects
- Providing transaction support for data operations

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:39-47]()

## Graph Visualization System (ZyGraph)

The Graph Visualization System is centered around ZyGraph, which is a wrapper around the commercial yFiles graph visualization library. It provides components for displaying and manipulating control flow graphs and callgraphs.

```mermaid
graph TD
    subgraph "ZyGraph System"
        ZyGraph["ZyGraph"] --> yFiles["yFiles Library (obfuscated)"]
        ZyGraph --> NodeTypes["Node Types"]
        ZyGraph --> EditMode["Edit Mode"]
        ZyGraph --> Highlighter["Node/Edge Highlighter"]
    end
    
    subgraph "Node Types"
        NodeTypes --> CodeNode["Code Node"]
        NodeTypes --> GroupNode["Group Node"]
        NodeTypes --> TextNode["Text Node"]
        NodeTypes --> FunctionNode["Function Node"]
    end
    
    subgraph "Graph Windows"
        GraphWindows["Graph Windows"] --> CGraphDialogs["CGraphDialogs"]
        GraphWindows --> CGraphPrinter["CGraphPrinter"]
    end
    
    ZyGraph <--> GraphWindows
    
    subgraph "Visualization Operations"
        Layout["Graph Layout"] --> Circular["CircularLayouter"]
        Layout --> Hierarchic["IncrementalHierarchicLayouter"]
        Layout --> Orthogonal["OrthogonalLayouter"]
        ZyGraph --> Layout
    end
```

Key features of the ZyGraph System:
- Visualization of control flow graphs
- Different node types (code, group, text, function)
- Graph editing functionality
- Node and edge highlighting
- Graph printing and export capabilities
- Multiple layout algorithms (circular, hierarchical, orthogonal)

Sources: [src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java:32-35](), [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java:42-44](), [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java:33-34]()

## REIL Translation System

The REIL (Reverse Engineering Intermediate Language) Translation System converts architecture-specific instructions into a simplified, architecture-independent representation that can be used for analysis.

```mermaid
graph TD
    subgraph "REIL Translation System"
        InstructionToREIL["Architecture-Specific Translators"] --> REILInstr["REIL Instructions"]
        REILInstr --> Interpreter["REIL Interpreter"]
        
        subgraph "Architecture Translators"
            X86["x86 Translator"]
            ARM["ARM Translator"]
            MIPS["MIPS Translator"]
            PPC["PowerPC Translator"]
        end
        
        X86 --> InstructionToREIL
        ARM --> InstructionToREIL
        MIPS --> InstructionToREIL
        PPC --> InstructionToREIL
    end
    
    subgraph "Analysis Using REIL"
        Interpreter --> Analysis["Analysis Engine"]
        Analysis --> StaticAnalysis["Static Analysis"]
        Analysis --> SymbolicExecution["Symbolic Execution"]
    end
```

The REIL Translation System provides several benefits:
- Architecture independence (same analysis code works for x86, ARM, MIPS, etc.)
- Simplified instruction set (only 17 instruction types)
- Explicit representation of all operations (no implicit flags or side effects)
- Support for static analysis and symbolic execution

Sources: [README.md:30-38]()

## Debug Client System

The Debug Client System enables dynamic analysis of binary code by allowing users to run and debug programs while monitoring their execution.

```mermaid
graph TD
    subgraph "Debug Client System"
        DebugClient["Debug Client"] --> WinDebugger["Windows Debugger"]
        DebugClient --> WinDynamoRIO["DynamoRIO Integration"]
        
        WinDebugger --> ExceptionHandler["Exception Handler"]
        WinDebugger --> DebugEvents["Debug Events"]
        
        WinDynamoRIO --> PipeComm["Named Pipe Communication"]
        WinDynamoRIO --> CommandReader["Command Reader"]
    end
    
    subgraph "Target Process"
        DebuggeeProcess["Debuggee Process"]
    end
    
    DebugClient <--> DebuggeeProcess
    WinDynamoRIO --> Instrumentation["Dynamic Instrumentation"]
    Instrumentation --> DebuggeeProcess
```

Key capabilities of the Debug Client System:
- Native Windows debugging API integration
- Dynamic binary instrumentation via DynamoRIO
- Exception handling and event processing
- Command execution and control of the debugged process
- Collection of runtime information (register values, memory content)

Sources: [README.md:30-38]()

## Component Interactions

The following diagram illustrates how the major components of BinNavi interact with each other:

```mermaid
sequenceDiagram
    participant User
    participant BinNaviApp as "BinNavi Application"
    participant DB as "Database System"
    participant IDA as "IDA Pro (BinExport Plugin)"
    participant ZyGraph as "ZyGraph System"
    participant REIL as "REIL Translation System"
    participant Debug as "Debug Client System"
    
    User->>IDA: Disassemble binary
    IDA->>DB: Export disassembly
    User->>BinNaviApp: Open BinNavi
    BinNaviApp->>DB: Connect & load data
    DB->>BinNaviApp: Return modules/projects
    User->>BinNaviApp: Open module/function
    BinNaviApp->>ZyGraph: Create graph view
    ZyGraph->>BinNaviApp: Display graph
    User->>BinNaviApp: Analyze code
    BinNaviApp->>REIL: Translate instructions
    REIL->>BinNaviApp: Return REIL representation
    User->>BinNaviApp: Debug program
    BinNaviApp->>Debug: Start debugging session
    Debug->>BinNaviApp: Return debug events
```

Sources: [README.md:84-93](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:48-108]()

## Data Model

BinNavi's data model consists of several key entities that represent disassembled code:

| Entity | Description |
|--------|-------------|
| Module | A disassembled binary file |
| Project | A collection of modules and views |
| Function | A function within a module |
| Instruction | A single instruction within a function |
| View | A visualization of code (function, control flow graph, etc.) |
| Comment | User annotations attached to code elements |
| Tag | Labels for categorizing elements |
| DebuggerTemplate | Configuration for debugging environments |

The Database class serves as the primary entry point for accessing these entities:

```mermaid
classDiagram
    class Database {
        +connect()
        +load()
        +getModules()
        +getProjects()
        +getViewTagManager()
        +getNodeTagManager()
        +getDebuggerTemplateManager()
    }
    
    class Module {
        +getContent()
        +getCallgraph()
        +getFunctions()
    }
    
    class Project {
        +getContent()
        +addModule()
        +getModules()
    }
    
    class Function {
        +getBasicBlocks()
        +getInstructions()
        +getGraph()
    }
    
    Database --> "0..*" Module: contains
    Database --> "0..*" Project: contains
    Project --> "0..*" Module: references
    Module --> "0..*" Function: contains
```

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:48-165]()

## Package Structure

BinNavi's codebase is organized into several packages, with a separation between regular code and the yFiles integration:

```mermaid
graph TD
    subgraph "Main Packages"
        Root["com.google.security.zynamics"]
        Root --> BinNavi["binnavi"]
        Root --> ZyLib["zylib"]
        Root --> REIL["reil"]
        Root --> Common["common"]
    end
    
    subgraph "YFiles Integration"
        BinNavi --> BinNaviYFiles["binnavi.yfileswrap"]
        ZyLib --> ZyLibYFiles["zylib.yfileswrap"]
        REIL --> REILYFiles["reil.yfileswrap"]
    end
    
    subgraph "BinNavi Packages"
        BinNavi --> API["API"]
        BinNavi --> Database["Database"]
        BinNavi --> Disassembly["disassembly"]
        BinNavi --> GUI["Gui"]
        BinNavi --> Debug["debug"]
        BinNavi --> ZyGraph["ZyGraph"]
    end
```

The package structure shows a separation of concerns:
- `binnavi`, `zylib`, and `reil` represent core functionality
- `.yfileswrap` packages contain code that interfaces with the yFiles library
- Separation allows contributors to work on most code without needing a commercial yFiles license

Sources: [README.md:28-51]()

## Dependencies

BinNavi has several key dependencies:

| Dependency | Purpose | Integration Point |
|------------|---------|-------------------|
| PostgreSQL | Database storage | Database System |
| yFiles | Graph visualization | ZyGraph System |
| IDA Pro | Initial disassembly | BinExport Plugin |
| DynamoRIO | Dynamic instrumentation | Debug Client System |
| Java 11+ | Runtime environment | All components |

The dependencies are managed via Maven, but the actual build is performed using Ant.

Sources: [pom.xml:34-116](), [build.xml:17-32](), [README.md:75-83]()

## Deployment Architecture

The deployment architecture of BinNavi consists of these components:

```mermaid
graph TD
    subgraph "User Environment"
        BinNavi["BinNavi Application"]
        IDA["IDA Pro"]
        BinExport["BinExport Plugin for IDA"]
    end
    
    subgraph "Database Environment"
        PostgreSQL[(PostgreSQL Database)]
        BinNaviSchema["BinNavi Database Schema"]
    end
    
    subgraph "Target Environment"
        TargetBinary["Target Binary"]
        DebuggedProcess["Debugged Process"]
    end
    
    IDA -- "disassembles" --> TargetBinary
    BinExport -- "exports" --> PostgreSQL
    BinNavi -- "analyzes" --> PostgreSQL
    BinNavi -- "debugs" --> DebuggedProcess
    DebuggedProcess -- "runs" --> TargetBinary
    PostgreSQL -- "uses" --> BinNaviSchema
```

The workflow typically involves:
1. Using IDA Pro with the BinExport plugin to disassemble a binary and export it to PostgreSQL
2. Opening BinNavi and connecting to the PostgreSQL database to load the exported data
3. Analyzing the disassembled code within BinNavi
4. Optionally, debugging the target program while monitoring its execution

Sources: [README.md:114-126]()

---

