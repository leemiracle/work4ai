# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/containers.yml](.github/workflows/containers.yml)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-github.yml](.github/workflows/release-github.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-deps.yml](.github/workflows/upgrade-deps.yml)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [console/build.sbt](console/build.sbt)
- [joern-cli/build.sbt](joern-cli/build.sbt)
- [joern-cli/src/universal/schema-extender.sh](joern-cli/src/universal/schema-extender.sh)
- [joern-cli/src/universal/schema-extender/project/build.properties](joern-cli/src/universal/schema-extender/project/build.properties)
- [joern-install.sh](joern-install.sh)
- [project/Projects.scala](project/Projects.scala)
- [project/Versions.scala](project/Versions.scala)
- [project/build.properties](project/build.properties)
- [querydb/README.md](querydb/README.md)
- [querydb/build.sbt](querydb/build.sbt)
- [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala](querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala)
- [testDistro.py](testDistro.py)

</details>



## Purpose and Scope

Joern is an open-source static analysis platform and bug-hunting workbench designed to analyze source code, bytecode, and binary executables by generating and querying Code Property Graphs (CPGs) [README.md:9-16](). This document provides a high-level introduction to Joern's core components, language frontends, platform capabilities, and build infrastructure. 

Because this is a parent overview page, technical details are kept concise. For deep dives into system organization, data flow, and frontends interaction, see [Architecture](#1.1). For fundamental definitions of Code Property Graphs, AST nodes, type resolution, and dataflow semantics, see [Key Concepts](#1.2).

Sources: [README.md:9-16]()

## What is Joern

Joern bridges natural language vulnerability descriptions and precise code entities by parsing multi-language source code into unified Code Property Graphs (CPGs) [README.md:9-16](). A CPG merges traditional Abstract Syntax Trees (ASTs), Control Flow Graphs (CFGs), Program Dependence Graphs (PDGs), and Call Graphs into a single graph database representation [README.md:9-16](). This representation enables security researchers and automated tools to express complex static analysis and taint-tracking queries as Scala-based traversals [README.md:9-16]().

The platform version schema and core graph engine dependencies are managed centrally in [build.sbt:1-10]() and [project/Versions.scala:1-65]().

Sources: [README.md:9-16](), [build.sbt:1-10](), [project/Versions.scala:1-65]()

## System Components

Joern's modular architecture separates interactive consoles, plugin databases, graph traversal engines, and language-specific frontends [build.sbt:3-23](). 

Diagram: "JoernCoreSystemArchitecture"
```mermaid
graph TB
    subgraph "CLI and Console"
        joerncli["io.joern.joerncli<br/>(joern-cli)"]
        console["io.joern.console<br/>(Console REPL)"]
    end
    
    subgraph "Query and Analysis Libraries"
        semanticcpg["io.joern.semanticcpg<br/>(Traversal DSL)"]
        dataflowengineoss["io.joern.dataflowengineoss<br/>(Taint Analysis)"]
        querydb["io.joern.querydb<br/>(Query Database)"]
        macros["io.joern.macros<br/>(DSL Macros)"]
    end
    
    subgraph "Shared Frontend Infrastructure"
        x2cpg["io.joern.x2cpg<br/>(Frontend Framework)"]
    end
    
    joerncli --> console
    console --> semanticcpg
    console --> dataflowengineoss
    querydb --> console
    semanticcpg --> macros
    dataflowengineoss --> semanticcpg
```

**Core Module Roles:**

| Module Name | Code Entity / Package | Role / Responsibility |
|-------------|----------------------|-----------------------|
| `joerncli` | [joern-cli/build.sbt:16]() | Distribution packaging, CLI scripts, and binary integration |
| `console` | [console/build.sbt:1]() | Interactive Scala REPL and workspace management |
| `semanticcpg` | [build.sbt:8]() | High-level CPG traversal domain-specific language (DSL) |
| `dataflowengineoss` | [build.sbt:6]() | Interprocedural dataflow and taint analysis engine |
| `querydb` | [build.sbt:4]() | Pre-packaged vulnerability query rules and bundles |
| `x2cpg` | [build.sbt:11]() | Shared AST creation and frontend utility framework |

Sources: [build.sbt:3-23](), [joern-cli/build.sbt:16-35](), [console/build.sbt:1-28]()

## Language Frontend Support

Joern supports a wide array of programming languages, bytecode formats, and binary architectures [README.md:9-10](). Each language frontend normalizes its input language into the shared CPG schema using [x2cpg Framework](#2.1).

Diagram: "LanguageFrontendPipeline"
```mermaid
graph LR
    subgraph "Language Frontends"
        c2cpg["io.joern.c2cpg<br/>(C/C++)"]
        javasrc2cpg["io.joern.javasrc2cpg<br/>(Java Source)"]
        jssrc2cpg["io.joern.jssrc2cpg<br/>(JS/TS)"]
        pysrc2cpg["io.joern.pysrc2cpg<br/>(Python)"]
        kotlin2cpg["io.joern.kotlin2cpg<br/>(Kotlin)"]
        jimple2cpg["io.joern.jimple2cpg<br/>(Bytecode)"]
        ghidra2cpg["io.joern.ghidra2cpg<br/>(Binaries)"]
    end
    
    subgraph "Framework"
        x2cpg["io.joern.x2cpg<br/>(AstCreatorBase)"]
    end
    
    subgraph "Storage"
        cpg["io.shiftleft.codepropertygraph<br/>(Unified CPG)"]
    end
    
    c2cpg --> x2cpg
    javasrc2cpg --> x2cpg
    jssrc2cpg --> x2cpg
    pysrc2cpg --> x2cpg
    kotlin2cpg --> x2cpg
    jimple2cpg --> x2cpg
    ghidra2cpg --> x2cpg
    
    x2cpg --> cpg
```

**Frontend Parser Implementations:**

| Frontend Module | Parser / Compiler Tooling | Version Reference |
|-----------------|---------------------------|-------------------|
| `c2cpg` | Eclipse CDT Parser | [project/Versions.scala:17]() (`eclipseCdt`) |
| `javasrc2cpg` | JavaParser & JavaSymbolSolver | [project/Versions.scala:23]() (`javaParser`) |
| `jimple2cpg` | Soot Framework | [project/Versions.scala:36]() (`soot`) |
| `ghidra2cpg` | Ghidra Decompiler Engine | [project/Versions.scala:20]() (`ghidra`) |
| `php2cpg` | PHP-Parser | [project/Versions.scala:28]() (`phpParser`) |

Sources: [build.sbt:9-23](), [project/Versions.scala:17-38]()

## Core Capabilities and Architecture Overview

Joern delivers analysis capabilities across several integrated layers:
- **CPG Generation:** Frontends parse code into nodes (`METHOD`, `TYPE_DECL`, `CALL`, `IDENTIFIER`) and edges (`AST`, `CFG`, `PDG`, `REACHING_DEF`). For details on how frontends and core components interact, see [Architecture](#1.1).
- **Interactive Querying:** The `console` module provides a REPL environment powered by `semanticcpg` traversals. For details on traversal extensions and node starters, see [Key Concepts](#1.2).
- **Vulnerability Scanning:** Automated discovery via `querydb` and scripts like `joern-scan`.
- **Taint Analysis:** Precise interprocedural taint tracking via `dataflowengineoss`.

Sources: [build.sbt:3-8](), [joern-cli/build.sbt:16-35]()

## Build System and Distribution

The project is built using SBT (Scala Build Tool) with a multi-project configuration defined in [build.sbt:1-120]() and central version management in [project/Versions.scala:1-65](). Distribution artifacts are packaged as platform-specific archives (`joern-cli-<platform>.zip`) via `joerncli/stage` and `querydb/createDistribution` [README.md:105-113](), and installed via [joern-install.sh:1-210]().

Sources: [build.sbt:1-120](), [project/Versions.scala:1-65](), [joern-install.sh:1-210](), [README.md:105-113]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala)

</details>



## Purpose and Scope

This document describes the high-level architecture of Joern, a platform for analyzing source code across multiple programming languages. It explains the layered design, core components, and how they interact to transform source code into queryable Code Property Graphs (CPGs). This page focuses on the structural organization, execution models (including server mode via `FrontendHTTPServer`), and component relationships. For details about specific concepts like CPGs and dataflow analysis, see [Key Concepts](#1.2). For implementation details of individual language frontends, see [Language Frontends](#3).

---

## Layered Architecture Overview

Joern follows a layered architecture that separates concerns between user interaction, analysis capabilities, language processing, and data storage. This design allows new language frontends to be added without modifying core analysis infrastructure.

```mermaid
graph TB
    subgraph UserLayer["User Interface Layer"]
        JoernCLI["joern CLI<br/>(interactive shell)"]
        JoernScan["joern-scan<br/>(automated scanning)"]
        JoernSlice["joern-slice<br/>(program slicing)"]
    end
    
    subgraph AnalysisLayer["Query & Analysis Layer"]
        Console["console module<br/>io.joern.console.Console"]
        QueryDB["querydb module<br/>(vulnerability patterns)"]
        SemanticCPG["semanticcpg module<br/>io.shiftleft.semanticcpg"]
        DataflowEngineOSS["dataflowengineoss module<br/>io.joern.dataflowengineoss"]
    end
    
    subgraph FrontendLayer["Language Frontend Layer"]
        C2CPG["c2cpg<br/>io.joern.c2cpg"]
        JavaSrc2CPG["javasrc2cpg<br/>io.joern.javasrc2cpg"]
        JSSrc2CPG["jssrc2cpg<br/>io.joern.jssrc2cpg"]
        PySrc2CPG["pysrc2cpg<br/>io.joern.pysrc2cpg"]
        OtherFrontends["x2cpg Framework<br/>io.joern.x2cpg.X2CpgMain"]
    end
    
    subgraph CoreLayer["Core Infrastructure Layer"]
        X2CPG["x2cpg module<br/>io.joern.x2cpg.X2CpgConfig"]
        HTTPServer["FrontendHTTPServer<br/>io.joern.x2cpg.utils.server.FrontendHTTPServer"]
        CPGSchema["CPG Schema<br/>io.shiftleft.codepropertygraph"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        FlatGraph["FlatGraph database<br/>(CPG persistence)"]
    end
    
    JoernCLI --> Console
    JoernScan --> QueryDB
    JoernScan --> Console
    JoernSlice --> Console
    
    Console --> SemanticCPG
    QueryDB --> SemanticCPG
    SemanticCPG --> DataflowEngineOSS
    
    C2CPG --> X2CPG
    JavaSrc2CPG --> X2CPG
    JSSrc2CPG --> X2CPG
    PySrc2CPG --> X2CPG
    OtherFrontends --> X2CPG
    
    X2CPG --> HTTPServer
    X2CPG --> CPGSchema
    SemanticCPG --> CPGSchema
    DataflowEngineOSS --> SemanticCPG
    
    CPGSchema --> FlatGraph
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:1-125](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:1-58](), [build.sbt:1-120]()

---

## Core Component Relationships

The core modules provide the foundation for all analysis capabilities. They are managed as separate SBT subprojects that depend on each other in a well-defined hierarchy. Frontends inherit from `X2CpgMain` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:138-173]() and can run interactively or via an embedded `FrontendHTTPServer` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-58]() which communicates through `FrontendHTTPClient` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:21-67]().

```mermaid
graph TB
    subgraph BuildConfig["Build Configuration"]
        RootBuild["build.sbt<br/>(root aggregator)"]
        Projects["Projects object<br/>(subproject definitions)"]
        Versions["Versions.scala<br/>(dependency versions)"]
    end
    
    subgraph CoreModules["Core Analysis Modules"]
        Macros["macros<br/>(annotation macros)"]
        SemanticCPG["semanticcpg<br/>io.shiftleft.semanticcpg.language"]
        DataflowEngineOSS["dataflowengineoss<br/>io.joern.dataflowengineoss.layers.dataflows.OssDataFlow"]
        X2CPG["x2cpg<br/>io.joern.x2cpg.X2CpgMain"]
    end
    
    subgraph InterfaceModules["Interface Modules"]
        Console["console<br/>io.joern.console.Console"]
        JoernCLI["joerncli<br/>(JoernScan, JoernSlice)"]
        QueryDB["querydb<br/>(QueryBundle, Query)"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        CPG["codepropertygraph<br/>io.shiftleft.codepropertygraph.generated.Cpg"]
        ScalaReplPP["scala-repl-pp<br/>(REPL server)"]
    end
    
    RootBuild --> Projects
    RootBuild --> Versions
    Projects --> Macros
    Projects --> SemanticCPG
    Projects --> DataflowEngineOSS
    Projects --> X2CPG
    Projects --> Console
    Projects --> JoernCLI
    Projects --> QueryDB
    
    SemanticCPG --> CPG
    DataflowEngineOSS --> SemanticCPG
    X2CPG --> SemanticCPG
    Console --> SemanticCPG
    Console --> ScalaReplPP
    JoernCLI --> Console
    JoernCLI --> DataflowEngineOSS
    QueryDB --> Console
```

Sources: [build.sbt:1-120](), [project/Versions.scala:1-65](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:119-173](), [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/layers/dataflows/OssDataFlow.scala:18-26]()

### Module Descriptions

| Module | Purpose | Key Components / Classes |
|--------|---------|--------------------------|
| `semanticcpg` | Provides high-level traversal API for querying CPGs | `HasStoreMethod`, `NewNodeSteps`, traversal steps for methods, calls, types |
| `dataflowengineoss` | Implements dataflow analysis algorithms | `OssDataFlow`, `ReachingDefPass`, taint tracking, call graph resolution |
| `x2cpg` | Shared utilities for building language frontends | `X2CpgMain`, `X2CpgConfig`, `FrontendHTTPServer`, `FrontendHTTPClient`, `Base`, `CallGraph` |
| `macros` | Annotation processing for query database | `@q` annotation for marking queries |
| `console` | Interactive REPL and programmatic API | `Console`, `Run`, `Commit`, `BridgeBase` for frontend integration |
| `joerncli` | Command-line tools and distribution packaging | `JoernScan`, `JoernSlice`, frontend aggregation |
| `querydb` | Pre-packaged vulnerability detection queries | `QueryBundle` trait, security pattern queries |

Sources: [semanticcpg/build.sbt:1-15](), [dataflowengineoss/build.sbt:1-22](), [x2cpg/build.sbt:1-26](), [console/src/main/scala/io/joern/console/Run.scala:13-28](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-58]()

---

## Language Frontend Integration & Server Mode

All language frontends inherit from `X2CpgMain` and leverage the `x2cpg` module. Frontends can operate either in standard CLI invocation mode or in an embedded HTTP server mode managed by `FrontendHTTPServer` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-58]().

```mermaid
graph LR
    subgraph FrontendMain["Frontend Main Classes"]
        JSSrcMain["io.joern.jssrc2cpg.Main"]
        JimpleMain["io.joern.jimple2cpg.Main"]
        C2CPGMain["io.joern.c2cpg.Main"]
    end
    
    subgraph X2CpgInfra["x2cpg Infrastructure"]
        X2CpgMain["io.joern.x2cpg.X2CpgMain"]
        Server["io.joern.x2cpg.utils.server.FrontendHTTPServer"]
        Client["io.joern.x2cpg.utils.server.FrontendHTTPClient"]
    end
    
    subgraph ExecutionTargets["Execution Flow"]
        CliRun["frontend.run(config)"]
        HttpRun["POST /run endpoint"]
    end
    
    JSSrcMain --> X2CpgMain
    JimpleMain --> X2CpgMain
    C2CPGMain --> X2CpgMain
    
    X2CpgMain --> Server
    Client --> Server
    Server --> HttpRun
    X2CpgMain --> CliRun
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:119-178](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-128](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:21-47]()

### Server Mode Mechanics
1. **Startup**: The frontend initializes a `FrontendHTTPServer` bound to an available port [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-84]().
2. **Requests**: `FrontendHTTPClient` sends HTTP POST requests to the `/run` endpoint with input and output arguments formatted as JSON [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:21-47]().
3. **Execution**: `FrontendHTTPServer` parses incoming arguments, executes `handleRequest`, and tracks active connections concurrently [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:85-138]().

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:85-138](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:21-67]()

---

## Build and Distribution System

The build system uses SBT with a multi-project structure. The root project aggregates all subprojects, and the `createDistribution` task orchestrates packaging. Post-processing passes and layers are managed via `LayerCreator` implementations such as `Base`, `CallGraph`, and `OssDataFlow` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala:9-39](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala:8-30](), [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/layers/dataflows/OssDataFlow.scala:8-26]().

Sources: [build.sbt:1-120](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala:9-39](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala:8-30](), [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/layers/dataflows/OssDataFlow.scala:8-26]()

---

## Data Flow Through the System

Source code flows through frontends, core analysis passes, and query layers to produce vulnerability findings and program slices.

Sources: [README.md:9-16](), [joern-cli/build.sbt:1-112]()

---

## Installation and Deployment

Joern is distributed through GitHub releases with automated installation via the `joern-install.sh` script, supporting wrapper configurations and plugin management.

Sources: [.github/workflows/release.yml:1-59](), [joern-install.sh:1-208]()

---

## Testing Infrastructure

Joern uses a comprehensive testing strategy including unit tests, HTTP server integration tests (e.g. `JsSrc2CpgHTTPServerTests` and `Jimple2CpgHTTPServerTests`), and end-to-end distribution checks.

Sources: [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/io/JsSrc2CpgHTTPServerTests.scala:18-86](), [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/io/Jimple2CpgHTTPServerTests.scala:18-89]()

---

## Plugin System

Plugins are managed via `PluginManager` and custom layers can be dynamically injected into the console environment using `io.joern.console.Run` and `io.joern.console.Commit`.

Sources: [console/src/main/scala/io/joern/console/Run.scala:11-28](), [console/src/main/scala/io/joern/console/Commit.scala:8-33]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/Commit.scala](console/src/main/scala/io/joern/console/Commit.scala)
- [console/src/main/scala/io/joern/console/Run.scala](console/src/main/scala/io/joern/console/Run.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala)

</details>



This page defines the fundamental concepts and data structures used throughout Joern's architecture. These concepts form the foundation for understanding how Joern parses source code, represents it as a graph, and enables code analysis and vulnerability detection.

For information about the overall architecture and how these concepts fit together, see [Architecture](#1.1). For details on specific language frontends, see [Language Frontends](#3).

---

## Code Property Graph (CPG)

The **Code Property Graph (CPG)** is Joern's core data structure—a graph-based intermediate representation that unifies multiple program representations (AST, Control Flow Graph, Program Dependence Graph, and call graph) into a single queryable structure backed by FlatGraph.

### CPG Structure

Title: "CPG Representations and Storage Architecture"
```mermaid
graph TB
    subgraph "CPG Representations"
        AST["Abstract Syntax Tree (AST)<br/>Parent-child relationships"]
        CFG["Control Flow Graph (CFG)<br/>Execution order"]
        PDG["Program Dependence Graph<br/>Data dependencies"]
        CG["Call Graph<br/>Method invocations"]
    end
    
    subgraph "Storage and Construction"
        FlatGraph["FlatGraph Database<br/>Serialized on disk"]
        DiffGraphBuilder["io.shiftleft.codepropertygraph.generated.DiffGraphBuilder<br/>Incremental graph construction"]
    end
    
    subgraph "Query Interface"
        SemanticCPG["Semantic CPG Layer<br/>High-level traversals"]
        Traversals["cpg.method, cpg.call<br/>cpg.typeDecl, etc."]
    end
    
    AST --> FlatGraph
    CFG --> FlatGraph
    PDG --> FlatGraph
    CG --> FlatGraph
    
    DiffGraphBuilder --> FlatGraph
    
    FlatGraph --> SemanticCPG
    SemanticCPG --> Traversals
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-30]()

---

## CPG Schema: Nodes and Edges

The CPG schema defines the types of nodes and edges that can exist in the graph. Frontends create nodes conforming to this schema, and analysis passes add edges to represent relationships.

### Core Node Types

| Node Type | Purpose | Key Properties |
|-----------|---------|----------------|
| `METHOD` | Represents a function/method | `name`, `fullName`, `signature` |
| `CALL` | Represents a method invocation | `name`, `methodFullName`, `signature`, `dispatchType` |
| `TYPE_DECL` | Represents a class/struct/enum | `name`, `fullName`, `inheritsFromTypeFullName` |
| `MEMBER` | Represents a class field | `name`, `typeFullName` |
| `METHOD_PARAMETER_IN` | Method parameter | `name`, `typeFullName`, `index` |
| `METHOD_RETURN` | Method return value | `typeFullName` |
| `LOCAL` | Local variable | `name`, `typeFullName` |
| `IDENTIFIER` | Variable reference | `name`, `typeFullName` |
| `LITERAL` | Constant value | `code`, `typeFullName` |
| `BLOCK` | Code block | `typeFullName` |
| `CONTROL_STRUCTURE` | if/while/for/etc. | `controlStructureType` |

### Core Edge Types

| Edge Type | Connects | Purpose |
|-----------|----------|---------|
| `AST` | Parent to child | Abstract syntax tree structure |
| `CFG` | Statement to statement | Control flow between statements |
| `REF` | Identifier to declaration | Links variable use to definition |
| `CALL` | Call to method | Links call site to method definition |
| `ARGUMENT` | Call to argument | Links call to its arguments |
| `RECEIVER` | Call to receiver | Links call to receiver object |
| `BINDS` | Type to binding | Virtual method dispatch binding |

### CPG Node Creation Pattern (Natural Language to Code Entity Space)

Title: "Mapping Frontend AST Creation to FlatGraph via DiffGraphBuilder"
```mermaid
graph LR
    Frontend["io.joern.x2cpg.AstCreatorBase"] --> AstCreator["createAst(): DiffGraphBuilder<br/>joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala"]
    AstCreator --> DiffGraph["io.shiftleft.codepropertygraph.generated.DiffGraphBuilder"]
    
    DiffGraph --> AddNode["addNode()<br/>Create CPG nodes"]
    DiffGraph --> AddEdge["addEdge()<br/>Create relationships"]
    
    AddNode --> Nodes["METHOD, CALL, TYPE_DECL<br/>IDENTIFIER, LITERAL, etc."]
    AddEdge --> Edges["AST, CFG, REF<br/>CALL, ARGUMENT, etc."]
    
    Nodes --> FlatGraph["FlatGraph Storage"]
    Edges --> FlatGraph
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:1-42]()

---

## AST and `DiffGraphBuilder`

Frontends transform source code into CPG nodes using the `AstCreatorBase` pattern [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-28](). The `DiffGraphBuilder` allows incremental construction of the graph [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:30]().

### AST Creation Helpers

The `AstCreatorBase` class provides helper methods for creating common AST patterns:

Title: "AstCreatorBase AST Helper Architecture"
```mermaid
graph TB
    subgraph "AstCreatorBase Methods"
        methodAst["methodAst()<br/>Creates METHOD node"]
        callAst["callAst()<br/>Creates CALL node"]
        controlStructureAst["controlStructureAst()<br/>Creates control structures"]
        blockAst["blockAst()<br/>io.joern.x2cpg.AstCreatorBase.blockAst()"]
        wrapMultipleInBlock["wrapMultipleInBlock()<br/>io.joern.x2cpg.AstCreatorBase.wrapMultipleInBlock()"]
    end
    
    methodAst --> Ast["Ast object<br/>Composite structure"]
    callAst --> Ast
    controlStructureAst --> Ast
    blockAst --> Ast
    wrapMultipleInBlock --> Ast
    
    Ast --> DiffGraph["io.shiftleft.codepropertygraph.generated.DiffGraphBuilder<br/>Collects nodes and edges"]
    
    DiffGraph --> FlatGraph["FlatGraph Database"]
```

**Key Methods**:
- `globalNamespaceBlock()` - Creates a global namespace block for the file [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:51-59]()
- `wrapMultipleInBlock()` - Wraps multiple ASTs in a block when necessary [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:72-78]()
- `blockAst()` - Creates an AST rooted at a block node [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:87-89]()
- `setArgumentIndices()` - Assigns 1-based argument indices to expressions [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:101-108]()

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-188]()

---

## Type System

Joern represents types using fully-qualified names. The type system handles primitives, reference types, generics, arrays, and unresolved types through language-specific type resolvers and base traits.

### Type Representation

Title: "Type Resolution and Constants Flow"
```mermaid
graph TB
    subgraph "Type Resolution Process"
        SourceType["Type in Source<br/>e.g., 'String', 'List&lt;Integer&gt;'"]
        
        SymbolResolver["SymbolResolver<br/>Language-specific resolution"]
        
        ResolvedType["ResolvedType<br/>Fully qualified name"]
        
        TypeFullName["typeFullName property<br/>e.g., 'java.lang.String'<br/>'java.util.List'"]
    end
    
    SourceType --> SymbolResolver
    SymbolResolver --> ResolvedType
    ResolvedType --> TypeFullName
    
    subgraph "Special Type Values"
        ANY["'ANY'<br/>Unresolved or multiple types"]
        UnresolvedNamespace["'&lt;unresolvedNamespace&gt;'<br/>Unknown package"]
        Null["'null'<br/>Null type"]
    end
    
    ResolvedType -.falls back to.-> ANY
```

### Type Constants

From `io.joern.x2cpg.Defines`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `Defines.Any` | `"ANY"` | Unresolved type or multiple possible types |
| `Defines.UnresolvedNamespace` | `"<unresolvedNamespace>"` | Unknown package/namespace |
| `Defines.UnresolvedSignature` | `"<unresolvedSignature>"` | Cannot determine exact signature |
| `TypeConstants.Null` | `"null"` | Null type |
| `TypeConstants.Object` | `"java.lang.Object"` | Object base type (Java) |

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:1-42]()

---

## Method Identification

Methods in the CPG are uniquely identified by their **full name**, which combines the type declaration, method name, and signature.

### Method Full Name Structure

Title: "Method Full Name Composition"
```mermaid
graph LR
    FullName["Method Full Name"] --> TypeDecl["Type Declaration<br/>'com.example.Foo'"]
    FullName --> MethodName["Method Name<br/>'bar'"]
    FullName --> Signature["Signature<br/>'int(java.lang.String,int)'"]
    
    Example["Example:<br/>'com.example.Foo.bar:int(java.lang.String,int)'"]
    
    TypeDecl --> Example
    MethodName --> Example
    Signature --> Example
```

**Format**: `<typeDeclFullName>.<methodName>:<returnType>(<param1Type>,<param2Type>,...)`

### Dispatch Types

Call nodes have a `dispatchType` property indicating how the method is invoked:

| Dispatch Type | Meaning | Example |
|---------------|---------|---------|
| `STATIC_DISPATCH` | Direct call, resolved at compile time | Static method, super call, constructor |
| `DYNAMIC_DISPATCH` | Virtual call, resolved at runtime | Instance method call |

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-30]()

---

## Scope and Variable Resolution

The CPG tracks variable scope using stack-based structures and creates `REF` edges from variable uses to their declarations.

### Scope Management (Natural Language to Code Entity Space)

Title: "Scope Resolution and REF Edge Generation"
```mermaid
graph TB
    subgraph "Scope Implementation Classes"
        ScopeClass["io.joern.x2cpg.datastructures.Scope<br/>Tracks nested scopes"]
        ScopeNode["pushNewScope() / popScope()<br/>Scope state management"]
        Lookup["lookupVariable()<br/>Resolves IDENTIFIER to LOCAL or PARAMETER"]
    end
    
    subgraph "Graph Entities"
        IdentifierNode["IDENTIFIER node<br/>Variable use"]
        Declaration["LOCAL or METHOD_PARAMETER_IN"]
        RefEdge["REF edge<br/>Connects use to definition"]
    end
    
    ScopeClass --> ScopeNode
    ScopeNode --> Lookup
    Lookup --> IdentifierNode
    IdentifierNode --> RefEdge
    RefEdge --> Declaration
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-42]()

---

## Summary

These key concepts form the foundation of Joern's code analysis:

1. **CPG** - Unified graph representation combining AST, CFG, PDG, and call graph.
2. **Node/Edge Schema** - Strictly typed nodes (`METHOD`, `CALL`, etc.) and edges (`AST`, `CFG`, `REF`, etc.).
3. **Type System** - Fully-qualified type names with special handling for unresolved types via `Defines`.
4. **Method Identification** - Unique `fullName` combining type, name, and signature.
5. **Scope and Variable Resolution** - Stack-based tracking via `Scope` and `REF` edges.

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:1-188]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala)

</details>



This page documents the shared infrastructure and cross-cutting systems that support all language frontends in Joern. The core components provide common utilities for AST creation, type inference, CPG passes, dependency resolution, and server infrastructure that are reused across different programming languages.

For information about specific language frontends that use these components, see [Language Frontends](#3). For architectural details, see [Architecture](#1.1).

## 2.1. x2cpg Framework

The `x2cpg` framework provides shared utilities and base classes used across all language frontends [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:1-178](). Key components include `AstCreatorBase` for translating language ASTs into CPG nodes via `DiffGraphBuilder`, `SourceFiles` for file discovery, `VariableScopeManager` for tracking scopes, `ProgramSummary` for cross-language summaries, and `FrontendHTTPServer` for running frontends in an HTTP server mode [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:1-58]().

```mermaid
graph TB
    subgraph "io.joern.x2cpg"
        X2CpgMain["X2CpgMain<br/>[X2Cpg.scala]"]
        FrontendHTTPServer["FrontendHTTPServer<br/>[FrontendHTTPServer.scala]"]
        FrontendHTTPClient["FrontendHTTPClient<br/>[FrontendHTTPClient.scala]"]
        AstCreatorBase["AstCreatorBase<br/>[X2Cpg.scala]"]
    end
    X2CpgMain --> FrontendHTTPServer
    FrontendHTTPServer --> AstCreatorBase
    FrontendHTTPClient --> FrontendHTTPServer

    style X2CpgMain fill:#f9f9f9
    style FrontendHTTPServer fill:#f9f9f9
    style FrontendHTTPClient fill:#f9f9f9
    style AstCreatorBase fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:1-178](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:1-58](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala:1-21]()

For details, see [x2cpg Framework](#2.1).

## 2.2. Type Recovery System

The `XTypeRecovery` system infers and propagates type information through iterative static analysis [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:20-248](). It utilizes a thread-safe `SymbolTable` to track types of local variables, call aliases, and collections, and relies on `XTypeHintCallLinker` to link unresolved calls to actual method declarations. This is particularly crucial for dynamically-typed languages.

```mermaid
graph TB
    subgraph "io.joern.x2cpg.passes.frontend"
        XTypeRecovery["XTypeRecovery<br/>[XTypeRecovery.scala]"]
        SymbolTable["SymbolTable<br/>[SymbolTable.scala]"]
        XTypeHintCallLinker["XTypeHintCallLinker<br/>[XTypeHintCallLinker.scala]"]
    end
    XTypeRecovery --> SymbolTable
    XTypeRecovery --> XTypeHintCallLinker

    style XTypeRecovery fill:#f9f9f9
    style SymbolTable fill:#f9f9f9
    style XTypeHintCallLinker fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:20-248]()

For details, see [Type Recovery System](#2.2).

## 2.3. CPG Passes: CFG, CDG, and Call Graph

Shared post-processing passes transform the initial AST-based CPG into an enriched Code Property Graph containing control flow graphs (CFG via `CfgCreator`/`CfgCreationPass`), control dependence graphs (CDG via `CdgPass`), method stubs (`MethodStubCreator`), call graph linkers, and type relation passes [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:4-9](). These layers enable precise static analysis and dataflow queries.

```mermaid
graph TB
    subgraph "io.shiftleft.semanticcpg.layers"
        Base["Base<br/>[Base.scala]"]
        ControlFlow["ControlFlow<br/>[ControlFlow.scala]"]
        CallGraph["CallGraph<br/>[CallGraph.scala]"]
        TypeRelations["TypeRelations<br/>[TypeRelations.scala]"]
    end
    Base --> ControlFlow
    ControlFlow --> CallGraph
    CallGraph --> TypeRelations

    style Base fill:#f9f9f9
    style ControlFlow fill:#f9f9f9
    style CallGraph fill:#f9f9f9
    style TypeRelations fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:4-9]()

For details, see [CPG Passes: CFG, CDG, and Call Graph](#2.3).

## 2.4. Dependency Resolution and External Tooling

Frontends often interact with external build tools, package managers, and binary parsers [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:100-116](). This subsystem covers Gradle/Maven dependency resolution for Java/JVM frontends, `astgen` binary runners for JavaScript/TypeScript and C#, external command execution, and per-language dependency downloaders that fetch libraries to enrich type resolution.

```mermaid
graph TB
    subgraph "External Tooling Infrastructure"
        AstGenRunner["AstGenRunner<br/>External Binary Runner"]
        DependencyDownloader["DependencyDownloader<br/>Gradle/Maven/Composer/Pip"]
        ExternalCmd["External Command Execution"]
    end
    AstGenRunner --> ExternalCmd
    DependencyDownloader --> ExternalCmd

    style AstGenRunner fill:#f9f9f9
    style DependencyDownloader fill:#f9f9f9
    style ExternalCmd fill:#f9f9f9
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:100-116]()

For details, see [Dependency Resolution and External Tooling](#2.4).

---

# Page: x2cpg Framework

# x2cpg Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/FileDefaults.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/FileDefaults.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/ExcludeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/ExcludeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/FileHandlingTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/FileHandlingTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/FileTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/FileTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/AstC2CpgSuite.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/AstC2CpgSuite.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/C2CpgSuite.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/C2CpgSuite.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/CCfgTestCpg.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/CCfgTestCpg.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Main.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Main.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstSummaryVisitor.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstSummaryVisitor.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/passes/DependencyPass.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/passes/DependencyPass.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DependencyDownloader.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DependencyDownloader.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DotNetAstGenRunner.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DotNetAstGenRunner.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/ProjectParseTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/ProjectParseTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/DependencyTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/DependencyTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/MetaDataPassTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/MetaDataPassTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FileTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FileTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/NamespaceTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/NamespaceTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/UsingDirectiveTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/UsingDirectiveTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/Main.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ConfigPass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ConfigPass.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstSummaryVisitor.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstSummaryVisitor.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/CfgCreationPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/CfgCreationPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPClient.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/AstTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/AstTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/SourceFilesTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/SourceFilesTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/datastructures/ProgramSummaryTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/datastructures/ProgramSummaryTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/RetryableAssertionTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/server/FrontendHTTPServerTests.scala)

</details>



The `x2cpg` framework provides shared infrastructure, base classes, file utilities, summary data structures, and an HTTP server backend used across all language frontends in Joern to generate Code Property Graphs (CPGs). It eliminates code duplication and ensures uniform handling of command-line configurations, file traversal, AST construction, and cross-module type scoping.

## Overview and Architecture

The framework coordinates the entire frontend pipeline—from command-line parsing and server execution (`X2CpgMain`, `X2CpgConfig`) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:19-178]() to tree-to-graph translation (`AstCreatorBase`, `Ast`) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]() [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala:85-106]() and type/summary resolution (`ProgramSummary`) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala:21-55]().

```mermaid
graph TB
    subgraph "Execution Layer"
        Main["X2CpgMain"]
        Server["FrontendHTTPServer"]
        Config["X2CpgConfig / GenericConfig"]
    end
    
    subgraph "File Handling"
        Files["SourceFiles"]
        Visitor["FailsafeFileVisitor"]
    end
    
    subgraph "Graph Generation Layer"
        Creator["AstCreatorBase"]
        AstNode["AstBuilder / Ast"]
        DiffGraph["DiffGraphBuilder"]
    end
    
    subgraph "Summary & Scope"
        Summary["ProgramSummary"]
        TypedScope["TypedScope"]
    end
    
    Main --> Server
    Main --> Config
    Server --> Main
    Main --> Files
    Files --> Visitor
    Files --> Creator
    Creator --> AstNode
    AstNode --> DiffGraph
    Summary --> TypedScope
    TypedScope --> Creator
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:19-178](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:13-78]()

---

## AstCreatorBase and Ast Construction

`AstCreatorBase` is the abstract base class implemented by language-specific AST builders [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:11-28](). It mixes in specialized builder traits for annotations, calls, methods, and control structures, managing a shared `DiffGraphBuilder` instance [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-30]().

### Key Methods and Responsibilities

- **`createAst(): DiffGraphBuilder`**: Abstract entry point implemented by frontends to traverse parsed ASTs and populate graph mutations [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:34-42]().
- **`globalNamespaceBlock(): NewNamespaceBlock`**: Generates the top-level file namespace node using `MetaDataPass` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:43-59]().
- **`wrapMultipleInBlock(asts: Seq[Ast], lineNumber: Option[Int]): Ast`**: Wraps multiple statement ASTs into a single `NewBlock` node, returning single elements or empty blocks as appropriate [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:61-78]().
- **`setArgumentIndices(arguments: Seq[Ast], start: Int)`**: Assigns sequential 1-based argument indices to expression AST roots [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:101-108]().

The `Ast` case class encapsulates collections of `NewNode` and `AstEdge` objects (such as condition edges, true/false bodies, receiver edges, and argument edges) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala:85-106](). It handles automatic tree nesting via `withChild` / `withChildren` and schema validation when enabled [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala:53-81]() [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala:114-162]().

```mermaid
graph LR
    subgraph "AST Representation"
        Ast["Ast (nodes, edges)"]
        AstNode["NewNode / ExpressionNew"]
        DiffGraph["DiffGraphBuilder"]
    end
    
    subgraph "AstCreatorBase Operations"
        CreateAst["createAst()"]
        Wrap["wrapMultipleInBlock()"]
        Indices["setArgumentIndices()"]
    end
    
    CreateAst --> Ast
    Wrap --> Ast
    Indices --> AstNode
    Ast -->|"Ast.storeInDiffGraph()"| DiffGraph
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-188](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala:44-162]()

---

## File Traversal and Filtering (`SourceFiles`)

The `SourceFiles` object handles locating source files under an input path while applying file extension filters, default ignore regex patterns, custom ignore regexes, and explicit exclude paths [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:13-47]().

### Core Components

- **`FailsafeFileVisitor`**: A robust `FileVisitor[Path]` implementation that continues traversal even when encountering permission denied errors, cyclic symlinks, or missing files, while pruning excluded subtrees early via `preVisitDirectory` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:41-78]().
- **Size Checking**: Enforces `DefaultMaxFileSizeBytes` (`Integer.MAX_VALUE - 2L`) to prevent loading files exceeding JVM string/byte array allocation limits [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:17-21]() [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:130-141]().
- **Path Normalization**: Provides robust relative path computation (`toRelativePath`) supporting platform-specific path separators and temporary directories [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:117]().

```mermaid
graph TB
    subgraph "SourceFiles Input"
        Input["inputPath: String"]
        Extensions["sourceFileExtensions: Set[String]"]
        Ignores["ignoredFiles / Regex / Default"]
    end
    
    subgraph "Traversal & Filtering"
        Visitor["FailsafeFileVisitor"]
        CheckSize["isTooLarge() check"]
        Filter["filterFile() evaluation"]
    end
    
    subgraph "Output"
        Paths["Array[Path] of valid sources"]
    end
    
    Input --> Visitor
    Extensions --> Visitor
    Ignores --> Filter
    Visitor --> CheckSize
    CheckSize --> Filter
    Filter --> Paths
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/SourceFiles.scala:13-165]()

---

## Program Summaries and Type Scoping (`ProgramSummary` & `TypedScope`)

`ProgramSummary` provides a hierarchical data structure storing pre-parsed types, methods, and fields from local projects or external library stubs [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala:9-21]().

### Key Classes

- **`ProgramSummary[T, M, F]`**: Maintains mapping between namespaces and declared types (`namespaceToType`), supporting merging (`ProgramSummary.merge`) and deduplication of stubbed types [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala:21-108]().
- **`TypedScope`**: Extends scope tracking to resolve shorthand type references, method invocations, and field accesses against visible types and imports in scope [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala:119-185]().
- **Frontend Implementations**: Specific summaries like `CSharpProgramSummary` and `RubyProgramSummary` load built-in JSON summaries or zip archives containing type stubs for external libraries [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala:28-116]() [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala:23-78]().

```mermaid
graph TB
    subgraph "ProgramSummary Hierarchy"
        BaseSummary["ProgramSummary[T, M, F]<br/>namespaceToType: mutable.Map"]
        CSummary["CSharpProgramSummary<br/>namespaceToType, imports, globalImports"]
        RSummary["RubyProgramSummary<br/>namespaceToType, pathToType"]
    end
    
    subgraph "Resolution & Scoping"
        TypedScope["TypedScope<br/>typesInScope, membersInScope, aliasedTypes"]
        TryResolve["tryResolveTypeReference()<br/>tryResolveMethodInvocation()"]
    end
    
    CSummary --> BaseSummary
    RSummary --> BaseSummary
    BaseSummary --> TypedScope
    TypedScope --> TryResolve
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala:21-185](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala:28-72](), [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala:23-38]()

---

## Frontend HTTP Server and Concurrency (`FrontendHTTPServer`)

To support fast incremental parsing and client-server workflows, frontends extending `X2CpgMain` can operate in an HTTP server mode powered by `FrontendHTTPServer` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:138-178]() [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:32-58]().

### Concurrency and Server Architecture

- **Execution Executors**: Supports single-threaded (`singleThreadExecutor`) and cached thread-pool (`cachedThreadPoolExecutor`) models [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:18-30]().
- **Thread Safety**: Uses an `AtomicReference[HttpServer]` (`httpServerRef`) for lock-free liveness checks (`isRunning`), alongside an intrinsic monitor protecting active request counters (`runningRequests`) and idle timeouts [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:37-84]().
- **Request Handling (`RunHandler`)**: Listens on `/run` POST endpoints, parsing JSON payloads into command-line arguments to execute `frontend.run(config)` while preserving context classloaders [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:85-138]().

```mermaid
graph TB
    subgraph "Client / HTTP Request"
        Client["HTTP POST /run<br/>JSON payload (input, output, args)"]
    end
    
    subgraph "FrontendHTTPServer"
        Handler["RunHandler.handle()"]
        Context["Context ClassLoader Preservation"]
        Executor["ExecutorService<br/>(Cached / Single Thread)"]
    end
    
    subgraph "Execution Target"
        FrontendRun["X2CpgMain / frontend.run(config)"]
    end
    
    Client --> Handler
    Handler --> Context
    Context --> Executor
    Executor --> FrontendRun
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendHTTPServer.scala:18-138](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/X2Cpg.scala:138-178]()

---

# Page: Type Recovery System

# Type Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/TernaryPointerCallTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/TernaryPointerCallTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/ForEachLoopTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/ForEachLoopTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/JavaScriptTypeNodePass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/JavaScriptTypeNodePass.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/TypeRecoveryPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/TypeRecoveryPassTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/AssignCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/AssignCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/CallCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/CallCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ComprehensionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ComprehensionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ModuleFunctionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ModuleFunctionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/TypeRecoveryPassTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/TypeRecoveryPassTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ClosureBindingsPass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ClosureBindingsPass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/SwiftTypeNodePass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/SwiftTypeNodePass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ClosureWithCompilerTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ClosureWithCompilerTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ConstClosurePass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ConstClosurePass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptImportResolverPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptImportResolverPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ObjectPropertyCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ObjectPropertyCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/SwiftTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/SwiftTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodStubCreator.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodStubCreator.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/DynamicCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/DynamicCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/TypeNodePass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/TypeNodePass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeHintCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeHintCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableAsNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableAsNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableTraversal.scala)

</details>



## Overview

The Type Recovery System is a core subsystem within Joern's `x2cpg` framework designed to perform iterative type inference and propagation, particularly for dynamically-typed languages such as Python, JavaScript, and Ruby. Because source code in dynamic languages lacks explicit type annotations, the parser frontend initially produces Code Property Graphs (CPGs) where expressions, local variables, and calls often possess ambiguous or unknown types (e.g., `ANY`). The `XTypeRecovery` system fills this gap by analyzing assignments, imports, method invocations, and field accesses across multiple passes, enriching CPG nodes with precise type hints stored in properties like `dynamicTypeHintFullName` and `possibleTypes` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:1-176]().

This component is separate from language frontends that leverage native compiler binding contexts (such as Kotlin's `BindingContext` or Java's `JavaSymbolSolver`). Instead, it offers a shared, language-agnostic pipeline that can be subclassed by individual frontends (e.g., `PythonTypeRecovery` or `JavaScriptTypeRecovery`) to handle language-specific syntax while reusing the robust iterative propagation engine.

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:1-176]()

## Architecture

The architecture of the Type Recovery System centers around iterative analysis passes driven by `XTypeRecoveryPassGenerator`, working in tandem with compilation-unit-level workers (`RecoverForXCompilationUnit`), a thread-safe `SymbolTable`, and a post-processing `XTypeHintCallLinker`.

Title: "TypeRecovery Architecture Component Interaction"
```mermaid
graph TB
    Config["XTypeRecoveryConfig<br/>iterations: Int<br/>enabledDummyTypes: Boolean"]
    Generator["XTypeRecoveryPassGenerator<br/>generate(): List[CpgPassBase]"]
    State["XTypeRecoveryState<br/>currentIteration: Int<br/>isFinalIteration: Boolean"]
    Pass["XTypeRecovery<br/>(extends ForkJoinParallelCpgPass)"]
    CompUnit["RecoverForXCompilationUnit<br/>symbolTable: SymbolTable<br/>run()"]
    SymbolTable["SymbolTable[LocalKey]<br/>table: Map[K, Set[String]]<br/>append/get/contains"]
    Keys["SBKey Hierarchy<br/>LocalVar<br/>CallAlias<br/>CollectionVar"]
    CallLinker["XTypeHintCallLinker<br/>linkCalls()<br/>createMethodStub()"]
    
    Config --> Generator
    Generator --> State
    Generator --> Pass
    Pass --> CompUnit
    CompUnit --> SymbolTable
    SymbolTable --> Keys
    Pass -.iteration complete.-> CallLinker
    
    subgraph "Per Compilation Unit"
        CompUnit
        SymbolTable
    end
```

Sources: 
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:89-176]()
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:1-155]()
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeHintCallLinker.scala:1-160]()

## Core Components

### XTypeRecoveryConfig

Configuration for type recovery behavior controls iteration limits and placeholder generation:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `iterations` | Int | 2 | Number of type propagation iterations |
| `enabledDummyTypes` | Boolean | true | Whether to create placeholder dummy types during the final iteration |

Command-line parameters parsed by `XTypeRecoveryConfig`:
- `--no-dummyTypes`: Disables dummy type generation [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:49]()
- `--type-prop-iterations <n>`: Configures maximum iterations [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:50]() (1 = intra-procedural only, >1 = enables inter-procedural flow).

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:20-87]()

### XTypeRecoveryState

`XTypeRecoveryState` tracks iteration progress across multiple passes [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:89-107]():
- `currentIteration`: Retrieves the zero-based index of the current execution pass.
- `isFinalIteration`: Determines if the pass is running the final configured iteration.
- `enableDummyTypesForThisIteration`: Evaluates whether placeholder types should be materialized.

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:89-107]()

### XTypeRecoveryPassGenerator

`XTypeRecoveryPassGenerator` is an abstract base class responsible for creating the sequence of recovery passes [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:151-176]():

Title: "XTypeRecoveryPassGenerator Generation Flow"
```mermaid
graph LR
    Generator["XTypeRecoveryPassGenerator.generate()"]
    Pass0["XTypeRecovery<br/>iteration=0<br/>(intra-procedural)"]
    Pass1["XTypeRecovery<br/>iteration=1<br/>(inter-procedural)"]
    PassN["XTypeRecovery<br/>iteration=N"]
    Linker["linkMembersToTheirRefs()<br/>(post-processing)"]
    
    Generator --> Pass0
    Generator --> Pass1
    Generator --> PassN
    Generator --> Linker
    
    Pass0 -.next.-> Pass1
    Pass1 -.next.-> PassN
    PassN -.next.-> Linker
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:151-176]()

## Type Inference Algorithm

The type recovery algorithm executes iteratively over compilation units (represented by `RecoverForXCompilationUnit` subclasses), resolving symbol bindings and propagating type sets through assignments and calls.

Title: "RecoverForXCompilationUnit Execution Flow"
```mermaid
graph TB
    Start["Start: RecoverForXCompilationUnit.run()"]
    Step1["1. visitImport()<br/>Process imports and populate symbol table<br/>with external type information"]
    Step2["2. prepopulateSymbolTable()<br/>Extract existing type hints from<br/>identifiers, calls, locals, parameters"]
    Step3["3. postVisitImports()<br/>Prune import entries by checking<br/>against methods in CPG"]
    Step4["4. visitAssignments()<br/>Process assignments to infer types<br/>from RHS to LHS"]
    Step5["5. visitReturns()<br/>Propagate types from return values<br/>to method return types"]
    Step6["6. setTypeInformation()<br/>Persist findings to CPG<br/>via DiffGraphBuilder"]
    Step7["7. postSetTypeInformation()<br/>Optional: Language-specific<br/>post-processing"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:1-176]()

## Symbol Table

The `SymbolTable` class manages type sets for intraprocedural and interprocedural identifiers [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:64-155]():

Title: "SymbolTable Data Structures and Operations"
```mermaid
graph TB
    subgraph "SymbolTable Structure"
        Table["SymbolTable[LocalKey]<br/>table: Map[LocalKey, Set[String]]"]
        LocalVar["LocalVar('x')<br/>→ {'__builtin.int', '__builtin.str'}"]
        CallAlias["CallAlias('func', receiver='obj')<br/>→ {'module.Class.func'}"]
        CollectionVar["CollectionVar('arr', idx='*')<br/>→ {'__builtin.list'}"]
        
        Table --> LocalVar
        Table --> CallAlias
        Table --> CollectionVar
    end
    
    subgraph "Operations"
        Put["put(key, types)<br/>Replace types"]
        Append["append(key, types)<br/>Union with existing"]
        Get["get(key)<br/>Retrieve types"]
        Contains["contains(key)<br/>Check existence"]
    end
```

### SBKey Hierarchy

`SBKey` and its subclasses categorize syntactic entities into distinct lookup keys [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:13-61]():

| Key Class | Fields | Purpose |
|-----------|--------|---------|
| `LocalVar` | `identifier: String` | Local variables, parameters, and fields [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:52]() |
| `CollectionVar` | `identifier: String`, `idx: String` | Elements inside collection structures [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:56]() |
| `CallAlias` | `identifier: String`, `receiverName: Option[String]` | Callable entities or method references [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:60]() |

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/SymbolTable.scala:13-155]()

## Call Linking

Once types are recovered, `XTypeHintCallLinker` processes call sites to establish `CALL` edges to actual or stubbed methods [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeHintCallLinker.scala:21-160]():

Title: "XTypeHintCallLinker Resolution and Stubbing"
```mermaid
graph TB
    Call["Call Node<br/>name: 'send'<br/>dynamicTypeHintFullName:<br/>['sendgrid.py:<module>.SendGridAPIClient.send']"]
    Lookup["Look up methods in CPG<br/>cpg.method.fullNameExact(...)"]
    Found{{"Method<br/>Found?"}}
    Link["Create CALL edge<br/>Set methodFullName<br/>Set typeFullName from return"]
    Stub["Create Method Stub<br/>isExternal = true<br/>namespace = '<speculatedMethods>'"]
    
    Call --> Lookup
    Lookup --> Found
    Found -->|Yes| Link
    Found -->|No| Stub
    Stub --> Link
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeHintCallLinker.scala:21-160]()

## Python-Specific Implementation

Python type recovery (`PythonTypeRecovery` and `RecoverForPythonFile`) extends the base classes to handle Python imports, dynamic decorators, built-in types (e.g., `__builtin.int`, `__builtin.list`), and class constructor heuristics [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala:12-238]().

Title: "Python Type Recovery Pipeline"
```mermaid
graph TB
    PythonCPG["Python CPG<br/>(after AST creation)"]
    TypeRecovery["PythonTypeRecovery<br/>extends XTypeRecoveryPassGenerator"]
    IterPass["XTypeRecovery<br/>compilationUnits: Iterator[File]"]
    FileRecovery["RecoverForPythonFile<br/>extends RecoverForXCompilationUnit"]
    BuiltIns["Python Built-in Mapping<br/>int → __builtin.int<br/>str → __builtin.str"]
    ImportTags["Import Tag Resolution<br/>ResolvedMethod<br/>UnknownTypeDecl"]
    CallLinker["XTypeHintCallLinker"]
    
    PythonCPG --> TypeRecovery
    TypeRecovery --> IterPass
    IterPass --> FileRecovery
    FileRecovery --> BuiltIns
    FileRecovery --> ImportTags
    IterPass -.after iterations.-> CallLinker
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala:12-238]()

## Configuration and Usage

Frontends supporting `TypeRecoveryParserConfig` allow configuring iterations and dummy types via command-line options [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:55-85]().

```bash
# Disable dummy types
pysrc2cpg --no-dummyTypes input/ -o output.bin

# Set iteration count
pysrc2cpg --type-prop-iterations 3 input/ -o output.bin
```

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:55-85]()

---

# Page: CPG Passes: CFG, CDG, and Call Graph

# CPG Passes: CFG, CDG, and Call Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/Commit.scala](console/src/main/scala/io/joern/console/Commit.scala)
- [console/src/main/scala/io/joern/console/Run.scala](console/src/main/scala/io/joern/console/Run.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/ControlStructureTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/ControlStructureTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/cfg/CfgCreationPassTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/cfg/CfgCreationPassTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/excluded/excluded.properties](joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/excluded/excluded.properties)
- [joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/hibernate.cfg.xml](joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/hibernate.cfg.xml)
- [joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/persistence.xml](joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/persistence.xml)
- [joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/pom.xml](joern-cli/frontends/javasrc2cpg/src/test/resources/config_tests/pom.xml)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/passes/ConfigFileCreationPassTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/passes/ConfigFileCreationPassTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ConstClosurePassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ConstClosurePassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/InheritanceFullNamePassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/InheritanceFullNamePassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/ControlStructureTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/ControlStructureTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/SimpleAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/SimpleAstCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/DependencyCfgCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/DependencyCfgCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/MixedCfgCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/MixedCfgCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/SimpleCfgCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/SimpleCfgCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/types/TSTypesTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/types/TSTypesTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/CfgCreationPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/CfgCreationPassTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/ConfigFileCreationPass.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/ConfigFileCreationPass.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/ConfigPassTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/ConfigPassTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ConfigFileCreationPass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ConfigFileCreationPass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/EnumTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/EnumTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/config/ConfigFileCreationPassTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/config/ConfigFileCreationPassTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/FileCreationPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/FileCreationPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeEvalPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeEvalPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeRefPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeRefPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/MethodRefLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/MethodRefLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/StaticCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/StaticCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/Cfg.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/Cfg.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgdominator/CpgCfgAdapter.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgdominator/CpgCfgAdapter.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgdominator/ReverseCpgCfgAdapter.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgdominator/ReverseCpgCfgAdapter.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CpgPostDomTreeAdapter.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CpgPostDomTreeAdapter.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XConfigFileCreationPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XConfigFileCreationPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/ConcurrentTaskUtil.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/ConcurrentTaskUtil.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/LinkingUtil.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/LinkingUtil.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/passes/CfgCreationControlStructureEdgeTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/passes/CfgCreationControlStructureEdgeTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/CfgTestFixture.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/CfgTestFixture.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/ConcurrentTaskUtilTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/ConcurrentTaskUtilTests.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/FileUtil.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/FileUtil.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/expressions/ControlStructureTraversalTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/expressions/ControlStructureTraversalTests.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/FileUtilTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/FileUtilTests.scala)

</details>



### Purpose and Scope
This page details the shared post-processing passes executed across language frontends in Joern. While language-specific frontends (`x2cpg` implementations) produce initial Abstract Syntax Trees (ASTs), type declarations, and basic scoping, the core analysis engine relies on a sequence of standardized graph passes to build control flow, control dependence, call graphs, type resolution overlays, and semantic analysis layers.

---

## 1. Control Flow Graph (CFG) Generation (`CfgCreator`)

The conversion of abstract syntax trees into Control Flow Graphs (CFGs) is performed recursively by `CfgCreator` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala:43-67]() and wrapped in frontend-specific `CpgPass` implementations.

### Implementation and Algorithm
Instead of introducing artificial entry and exit nodes, Joern designates the `METHOD` node as the entry and the `METHOD_RETURN` node as the exit [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala:48-56](). The CFG generation problem decomposes into:
1. **Single Node CFGs**: Wrapping individual `CfgNode` instances with an entry point and an outgoing `AlwaysEdge` fringe [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala:80-82]().
2. **Child Sequencing**: Evaluating AST child nodes from left to right and appending their CFGs [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala:85-86]().
3. **Control Structure Dispatch**: Special handling for conditional expressions (`x ? y : z`), short-circuit operators (`&&`, `||`), loops (`while`, `for`, `do`), exceptions (`try`), and jumps (`goto`, `break`, `continue`).

Diagram: CFG Creation Data Flow
```mermaid
graph TD
    subcode["Code Entity Space"]
    CFG_CR["CfgCreator"] -->|inspects AST| AST_NODES["AstNode / CfgNode"]
    AST_NODES -->|matches control type| DISPATCH["cfgFor(node)"]
    DISPATCH -->|logical operator| LOGIC["cfgForAndExpression / cfgForOrExpression"]
    DISPATCH -->|control structure| CTRL["cfgForControlStructure"]
    DISPATCH -->|standard node| SINGLE["cfgForSingleNode"]
    LOGIC -->|emits edges| DIFF["DiffGraphBuilder"]
    CTRL -->|emits edges| DIFF
    SINGLE -->|emits edges| DIFF
    DIFF -->|adds EdgeTypes.CFG| CPG["Code Property Graph"]
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/cfgcreation/CfgCreator.scala:43-129]()

---

## 2. Control Dependence Graph (`CdgPass`)

Following CFG construction, the Control Dependence Graph (CDG) pass (`CdgPass`) computes post-dominance trees to determine execution dependencies [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala:23-64]().

### Key Operations
* Computes the post-dominator tree over the method's CFG nodes using `CfgDominatorFrontier`.
* Identifies control dependence frontiers where a branch node dictates whether a subsequent block executes [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala:33-38]().
* Adds `EdgeTypes.CDG` edges connecting conditional decision nodes to the controlled execution blocks [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala:42]().

Diagram: CDG Post-Dominance Data Flow
```mermaid
graph TD
    subcode["Code Entity Space"]
    CFG_EDGES["EdgeTypes.CFG"] -->|consumed by| CDG_PASS["CdgPass"]
    CDG_PASS -->|computes post-dominators| POST_DOM["PostDominatorTree"]
    POST_DOM -->|identifies dominance frontiers| FRONTIER["ControlDependenceFrontier"]
    FRONTIER -->|adds EdgeTypes.CDG| CPG_OUT["Code Property Graph"]
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/controlflow/codepencegraph/CdgPass.scala:23-64]()

---

## 3. Method Stubs and Call Graph Linking

To connect invocation sites to their targets across disparate compilation units or external libraries, Joern executes a sequence of call-graph passes: `MethodStubCreator`, `StaticCallLinker`, `DynamicCallLinker`, and `MethodRefLinker`.

### `MethodStubCreator`
When a call references a `methodFullName` that cannot be resolved within the current CPG, `MethodStubCreator` inspects call arguments and constructs synthetic method stubs (`NewMethod`, `NewMethodParameterIn`, `NewBlock`, and `NewMethodReturn`) to satisfy graph invariants [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodStubCreator.scala:24-91]().

### Call Linkers (`StaticCallLinker` & `DynamicCallLinker`)
* **`StaticCallLinker`**: Connects `CALL` nodes with static dispatch types (`DispatchTypes.STATIC_DISPATCH`) directly to matching `METHOD` nodes via `EdgeTypes.CALL` where `call.methodFullName == method.fullName` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/StaticCallLinker.scala:21-40]().
* **`DynamicCallLinker`**: Resolves virtual and dynamic method calls by traversing class hierarchies (`TypeDecl` nodes connected via `INHERITS_FROM`) and linking dynamic calls to all potential overriding implementations.
* **`MethodRefLinker`**: Resolves `METHOD_REF` nodes, ensuring first-class function references point to valid method definitions [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/MethodRefLinker.scala]().

Diagram: Call Graph Resolution Flow
```mermaid
graph TD
    subcode["Code Entity Space"]
    CALL_NODES["cpg.call"] -->|unresolved fullName| STUB["MethodStubCreator"]
    STUB -->|creates NewMethod stub| CPG_GRAPH["CPG Graph"]
    CALL_NODES -->|static dispatch| STATIC["StaticCallLinker"]
    STATIC -->|links exact fullName| CPG_GRAPH
    CALL_NODES -->|dynamic dispatch| DYNAMIC["DynamicCallLinker"]
    DYNAMIC -->|traverses TypeDecl hierarchy| SUBCLASSES["allSubclasses / staticLookup"]
    SUBCLASSES -->|adds EdgeTypes.CALL| CPG_GRAPH
    REF_NODES["cpg.methodRef"] -->|links references| REF_LINKER["MethodRefLinker"]
    REF_LINKER -->|adds REF edge| CPG_GRAPH
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodStubCreator.scala:24-91](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/StaticCallLinker.scala:21-40](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/callgraph/DynamicCallLinker.scala:30-83]()

---

## 4. Type Relation Passes and Layer Creators

Type resolution and overlay layers structure the CPG into consumable analysis tiers.

### Key Passes and Components
* **`TypeRefPass`**: Ensures that every type reference corresponds to a valid `TypeDecl` or `Type` node [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeRefPass.scala]().
* **`TypeEvalPass`**: Evaluates expression type fullnames and propagates type hints [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/TypeEvalPass.scala]().
* **`LayerCreator`**: Encapsulates passes into named overlays (e.g., `Base`, `CallGraph`, `TypeRelations`) managed via `LayerCreatorContext` and invoked via the Joern console or command-line interface [console/src/main/scala/io/joern/console/Run.scala:13-28]().

Diagram: Type Resolution and Layer Creation Pipeline
```mermaid
graph TD
    subcode["Code Entity Space"]
    RAW_CPG["Raw CPG from Frontend"] -->|TypeRefPass| TYPE_REF["Type References Resolved"]
    TYPE_REF -->|TypeEvalPass| TYPE_EVAL["Expression Types Evaluated"]
    TYPE_EVAL -->|LayerCreator Context| LAYERS["Overlays: Base, CallGraph, TypeRelations"]
    LAYERS -->|commits diffgraph| FINAL_CPG["Queryable CPG"]
```
Sources: [console/src/main/scala/io/joern/console/Run.scala:13-28](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala]()

---

# Page: Dependency Resolution and External Tooling

# Dependency Resolution and External Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/GccSpecificExternalCommand.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/GccSpecificExternalCommand.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/IncludeAutoDiscovery.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/IncludeAutoDiscovery.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/utils/GoAstGenRunner.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/utils/GoAstGenRunner.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MultiModuleTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MultiModuleTests.scala)
- [joern-cli/frontends/jssrc2cpg/README.md](joern-cli/frontends/jssrc2cpg/README.md)
- [joern-cli/frontends/jssrc2cpg/src/main/resources/application.conf](joern-cli/frontends/jssrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/parser/BabelJsonParser.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/parser/BabelJsonParser.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ImportsPass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ImportsPass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/PrivateKeyFilePass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/PrivateKeyFilePass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/PackageJsonParser.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/PackageJsonParser.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsAstCreationPassTests.scala)
- [joern-cli/frontends/php2cpg/src/main/resources/ClassParser.php](joern-cli/frontends/php2cpg/src/main/resources/ClassParser.php)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Main.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Main.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/ClassParser.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/ClassParser.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/AstCreationPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencyPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencyPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencySymbolsPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencySymbolsPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/ComposerAutoloadPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/ComposerAutoloadPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDependencyPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDependencyPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDownloadDependenciesTest.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDownloadDependenciesTest.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpTypeRecoveryPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpTypeRecoveryPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/PocTest.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/PocTest.scala)
- [joern-cli/frontends/swiftsrc2cpg/README.md](joern-cli/frontends/swiftsrc2cpg/README.md)
- [joern-cli/frontends/swiftsrc2cpg/src/main/resources/application.conf](joern-cli/frontends/swiftsrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/Main.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/Main.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/AstGenRunner.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/AstGenRunner.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/ExternalCommand.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/ExternalCommand.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/JavaTypeHintCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/JavaTypeHintCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/JavaTypeRecoveryPassGenerator.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/JavaTypeRecoveryPassGenerator.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/package.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/javasrc2cpg/package.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/package.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/package.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/ComposerAutoloadPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/ComposerAutoloadPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeHintCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeHintCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeStubsParser.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeStubsParser.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/Environment.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/Environment.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyResolver.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyResolver.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/GradleDependencies.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/GradleDependencies.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenCoordinates.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenCoordinates.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenDependencies.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenDependencies.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/dependency/DependencyResolverTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/dependency/DependencyResolverTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/dependency/MavenCoordinatesTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/utils/dependency/MavenCoordinatesTests.scala)
- [joern-cli/src/test/resources/testcode/SlimAndroid/app/build.gradle](joern-cli/src/test/resources/testcode/SlimAndroid/app/build.gradle)
- [joern-cli/src/test/resources/testcode/SlimAndroid/app/src/main/java/com/example/slimandroid/MainActivity.kt](joern-cli/src/test/resources/testcode/SlimAndroid/app/src/main/java/com/example/slimandroid/MainActivity.kt)
- [joern-cli/src/test/resources/testcode/SlimAndroid/app/src/main/res/layout/activity_main.xml](joern-cli/src/test/resources/testcode/SlimAndroid/app/src/main/res/layout/activity_main.xml)
- [joern-cli/src/test/resources/testcode/SlimAndroid/gradle.properties](joern-cli/src/test/resources/testcode/SlimAndroid/gradle.properties)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/ExternalCommandTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/ExternalCommandTest.scala)

</details>





### Purpose and Scope

The dependency resolution and external tooling infrastructure provides shared utilities and language-specific runners that allow Joern frontends to interact with external build systems (Gradle, Maven), execute native language parsers and AST generators (`astgen` binaries), handle external process lifecycles (`ExternalCommand`), and fetch remote third-party library dependencies (such as PHP Composer/Packagist packages). This subsystem bridges the gap between raw source code directories and fully resolved, multi-module Code Property Graphs (CPGs) containing external type information.

---

## 1. External Command Infrastructure (`ExternalCommand`)

Joern frontends frequently need to invoke external CLI tools, compilers, build systems, or parsers (e.g., `mvn`, `gradle`, `php`, `astgen`). The `ExternalCommand` utility encapsulates JVM process creation, stream redirection, timeout monitoring, and working directory management.

### Implementation and Data Flow

The core execution logic resides in `ExternalCommand.run(...)`, which configures a Java `ProcessBuilder`, redirects output streams into temporary files to prevent pipe buffer deadlocks, enforces execution timeouts, and collects structured results (`ExternalCommandResult`) [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala:18-60]().

Additionally, `ExternalCommand.executableDir(...)` resolves the absolute path to a frontend's `bin/` directory by examining class protection domains, SBT output directory layouts (`target/out/...`), or Bloop configuration files [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala:97-113]().

Diagram: External Command Execution Architecture
```mermaid
graph TD
    Client["X2CpgFrontend"] -->|Calls| EC["ExternalCommand.run()"]
    sub5["ExternalCommand.scala"] -->|Configures| PB["ProcessBuilder"]
    PB -->|Spawns| Proc["Native Process"]
    Proc -->|Redirects stdout/stderr| TempFiles["Temporary Files"]
    TempFiles -->|Parsed into| ECR["ExternalCommandResult"]
    ECR -->|Returns exit code & lines| Client
```
*Sources: `semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala:18-60`*

---

## 2. Build Tool Dependency Resolution (Gradle & Maven)

For JVM-based languages (Java, Kotlin, Android), Joern relies on build tools to extract compile-time classpaths and library dependencies so that symbol and type recovery passes can resolve external method signatures and inheritance hierarchies.

### Dependency Resolver Orchestration

`DependencyResolver` scans project directories for supported build files (`pom.xml`, `build.gradle`, `build.gradle.kts`), deduplicates nested definitions, and dispatches resolution tasks to the appropriate backend [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyResolver.scala:26-84]().

Table: Build File Handlers in `DependencyResolver`
| Build File Type | File Suffixes | Handler Object | Primary Mechanism |
| :--- | :--- | :--- | :--- |
| **Gradle** | `.gradle`, `.gradle.kts` | `GradleDependencies` | Gradle Tooling API + Init Script |
| **Maven** | `pom.xml` | `MavenDependencies` | `mvn dependency:build-classpath` |

### Gradle Dependency Resolution (`GradleDependencies`)

The `GradleDependencies` module uses the Gradle Tooling API (`GradleConnector`) to connect to the target project directory, query the running Gradle version, and inject a custom Groovy initialization script (`dependency-fetcher-init.gradle`) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/GradleDependencies.scala:39-122](). This init script registers a copy task that resolves all compile-time and runtime dependency artifacts and jars into a temporary directory.

### Maven Dependency Resolution (`MavenDependencies`)

The `MavenDependencies` module executes Maven with arguments `--fail-never -B dependency:build-classpath -DincludeScope=compile` [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenDependencies.scala:19-27](). It captures standard output, parses lines following `Dependencies classpath:`, and splits entries using path separators to assemble the list of classpath jar paths [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenDependencies.scala:51-80]().

Diagram: Build Tool Resolution Flow
```mermaid
graph TD
    DR["DependencyResolver.getDependencies()"] -->|Finds build files| Scan["DependencyResolver.findSupportedBuildFiles()"]
    Scan -->|Gradle file| Grad["GradleDependencies.get()"]
    Scan -->|Maven file| Mav["MavenDependencies.get()"]
    Grad -->|Uses Tooling API & Init Script| GradleProc["Gradle Daemon"]
    Mav -->|Executes CLI command| MavenCLI["mvn dependency:build-classpath"]
    GradleProc -->|Copies Jars| TempDir["Dependency Output Directory"]
    MavenCLI -->|Outputs Classpath Strings| TempDir
```
*Sources: `joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyResolver.scala:65-84`, `joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/GradleDependencies.scala:39-122`, `joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/MavenDependencies.scala:51-80`*

---

## 3. AST Generation Binary Runners (`AstGenRunner`)

Many modern Joern frontends (such as `gosrc2cpg`, `csharpsrc2cpg`, `swiftsrc2cpg`, `rust2cpg`) delegate concrete syntax tree parsing to external standalone binaries compiled via `astgen` frameworks.

### Metadata and Binary Selection

The `AstGenRunner` base class interacts with `AstGenProgramMetaData` to determine the correct binary executable name based on the host operating system (`Environment.OperatingSystemType`) and CPU architecture (`Environment.ArchitectureType`) [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala:53-156](). 

Supported platform combinations include:
* Windows (`win.exe`, `win-arm.exe`)
* Linux (`linux`, `linux-arm`)
* macOS (`macos`, `macos-arm`)

The runner verifies that the resolved binary file exists, is regular, and has executable permissions before invoking it on input source trees to produce JSON-serialized AST files [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala:66-80]().

Sources: `joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala:53-156`

---

## 4. Per-Language Dependency Downloaders (e.g., PHP Packagist)

Frontends like `php2cpg` support remote dependency resolution via package managers (Composer / Packagist). When enabled (`--download-dependencies`), `Php2Cpg` runs a dedicated workflow to fetch third-party libraries [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:44-64]().

### `DependencyDownloader` Architecture

The `DependencyDownloader` class queries the Packagist API (`repo.packagist.org/p2`) for each unresolved dependency found in the CPG [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala:25-69](). 

1. **Version Matching**: Parses semantic version ranges using `com.github.sh4869.semver_parser.Range` to find compatible package releases [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala:56-85]().
2. **Download & Unpack**: Downloads distribution ZIP archives via HTTP connections into temporary directories and extracts PHP and JSON files while protecting against path traversal vulnerabilities ("Zip Slip") [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala:115-170]().
3. **Symbol Incorporation**: Passes the extracted dependency directory to `DependencySymbolsPass` so external classes and methods populate the CPG with high-level nodes (`isExternal = true`) [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:58-64]().

Diagram: PHP Dependency Download Workflow
```mermaid
graph TD
    Php2Cpg["Php2Cpg.createCpg()"] -->|Detects composer.json| DepPass["DependencyPass"]
    DepPass -->|Finds dependencies| Downloader["DependencyDownloader.download()"]
    Downloader -->|Queries Packagist API| Packagist["repo.packagist.org"]
    Packagist -->|Returns package JSON| Downloader
    Downloader -->|Downloads ZIP archive| Unzip["DependencyDownloader.unzipDependency()"]
    Unzip -->|Extracts PHP files| SymPass["DependencySymbolsPass"]
    SymPass -->|Populates external nodes| CPG["Code Property Graph"]
```
*Sources: `joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:44-64`, `joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala:25-170`*

---

# Page: Language Frontends

# Language Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala)
- [dataflowengineoss/build.sbt](dataflowengineoss/build.sbt)
- [joern-cli/frontends/c2cpg/build.sbt](joern-cli/frontends/c2cpg/build.sbt)
- [joern-cli/frontends/ghidra2cpg/build.sbt](joern-cli/frontends/ghidra2cpg/build.sbt)
- [joern-cli/frontends/javasrc2cpg/build.sbt](joern-cli/frontends/javasrc2cpg/build.sbt)
- [joern-cli/frontends/jimple2cpg/build.sbt](joern-cli/frontends/jimple2cpg/build.sbt)
- [joern-cli/frontends/kotlin2cpg/build.sbt](joern-cli/frontends/kotlin2cpg/build.sbt)
- [joern-cli/frontends/php2cpg/build.sbt](joern-cli/frontends/php2cpg/build.sbt)
- [joern-cli/frontends/pysrc2cpg/build.sbt](joern-cli/frontends/pysrc2cpg/build.sbt)
- [joern-cli/frontends/x2cpg/build.sbt](joern-cli/frontends/x2cpg/build.sbt)
- [macros/build.sbt](macros/build.sbt)
- [semanticcpg/build.sbt](semanticcpg/build.sbt)

</details>



## Purpose and Scope

Language frontends are the components responsible for parsing source code in various programming languages and converting it into Joern's unified Code Property Graph (CPG) representation. Each frontend implements language-specific parsing logic while adhering to a common architectural pattern provided by the `x2cpg` framework [joern-cli/frontends/x2cpg/build.sbt:1-29]() to enable consistent CPG generation across all supported languages.

This page provides a high-level overview of all language frontends and their common processing patterns: parsing, AST creation, type resolution, and CPG generation. Because this is a parent page, deep technical details are delegated to dedicated child pages for each frontend.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

---

## Overview of Supported Frontends

Joern includes twelve language frontends distributed as part of the `joern-cli` package, supporting source code, bytecode, binaries, and intermediate representations.

| Frontend | Language / Target | Module Name | Parser / Engine Technology | Child Page Link |
|----------|-------------------|-------------|----------------------------|-----------------|
| `rubysrc2cpg` | Ruby | `rubysrc2cpg` | `ruby_ast_gen` & JRuby | [Ruby Frontend](#3.1) |
| `kotlin2cpg` | Kotlin | `kotlin2cpg` | IntelliJ PSI & Kotlin Compiler API | [Kotlin Frontend](#3.2) |
| `c2cpg` | C/C++ | `c2cpg` | Eclipse CDT [joern-cli/frontends/c2cpg/build.sbt:11-17]() | [C/C++ Frontend](#3.3) |
| `jssrc2cpg` | JavaScript/TypeScript | `jssrc2cpg` | Babel JSON AST via `astgen` | [JavaScript/TypeScript Frontend](#3.4) |
| `javasrc2cpg` | Java (source) | `javasrc2cpg` | JavaParser & JavaSymbolSolver [joern-cli/frontends/javasrc2cpg/build.sbt:11-18]() | [Java Frontend](#3.5) |
| `php2cpg` | PHP | `php2cpg` | PHP-Parser via PHP Composer [joern-cli/frontends/php2cpg/build.sbt:5-65]() | [PHP Frontend](#3.6) |
| `csharpsrc2cpg` | C# | `csharpsrc2cpg` | `dotnetastgen` (Roslyn-based) | [C# Frontend](#3.7) |
| `pysrc2cpg` | Python | `pysrc2cpg` | JavaCC Python grammar & Visitor [joern-cli/frontends/pysrc2cpg/build.sbt:1-38]() | [Python Frontend](#3.8) |
| `swiftsrc2cpg` | Swift | `swiftsrc2cpg` | `SwiftAstGen` syntax tree | [Swift Frontend](#3.9) |
| `rust2cpg` | Rust | `rust2cpg` | `rust_ast_gen` runner | [Rust Frontend](#3.10) |
| `gosrc2cpg` | Go | `gosrc2cpg` | `goastgen` parser AST | [Go Frontend](#3.11) |
| `jimple2cpg` / `ghidra2cpg` | Bytecode & Binaries | `jimple2cpg`, `ghidra2cpg` | Soot [joern-cli/frontends/jimple2cpg/build.sbt:11-17]() / Ghidra PCode [joern-cli/frontends/ghidra2cpg/build.sbt:17-24]() | [Bytecode and Binary Frontends](#3.12) |

Sources: [joern-cli/frontends/c2cpg/build.sbt:11-17](), [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), [joern-cli/frontends/php2cpg/build.sbt:5-65](), [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), [joern-cli/frontends/ghidra2cpg/build.sbt:17-24](), [joern-cli/frontends/pysrc2cpg/build.sbt:1-38]()

---

## Common Processing Patterns

Regardless of the target language, every Joern frontend follows a standardized four-stage processing pipeline to transform raw source artifacts into rich CPG graphs, mediated by shared infrastructure in `x2cpg`.

### Frontend Pipeline Architecture
```mermaid
graph TD
    Source["Source Code / Binaries"] --> Parsing["1. Parsing & AST Generation"]
    Parsing --> ASTCreation["2. AstCreator / AST Building"]
    ASTCreation --> TypeResolution["3. Type Resolution & Scope Management"]
    TypeResolution --> CPGGen["4. DiffGraphBuilder CPG Emission"]

    Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()
```

### Frontend-to-Code Entity Mapping
```mermaid
graph TD
    PythonGen["PythonSrcCpgGenerator"] --> PyParse["pysrc2cpg (PythonGrammar.jj)"]
    JavaGen["JavaCpgGenerator"] --> JavaParse["javasrc2cpg (JavaParser)"]
    CPlusPlusGen["CCpgGenerator"] --> CDTParse["c2cpg (Eclipse CDT)"]
    BytecodeGen["JimpleCpgGenerator"] --> SootParse["jimple2cpg (Soot)"]

    PyParse --> DiffGraph["DiffGraphBuilder"]
    JavaParse --> DiffGraph
    CDTParse --> DiffGraph
    SootParse --> DiffGraph

    Sources: [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30](), [joern-cli/frontends/x2cpg/build.sbt:1-29]()
```

### 1. Parsing and AST Generation
Frontends either embed native compiler parser libraries or invoke external binary parsers. For instance, `c2cpg` integrates the Eclipse CDT core libraries [joern-cli/frontends/c2cpg/build.sbt:11-17](), `javasrc2cpg` uses JavaParser and JavaSymbolSolver [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), `jimple2cpg` utilizes Soot for Java bytecode [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), `pysrc2cpg` compiles a JavaCC grammar [joern-cli/frontends/pysrc2cpg/build.sbt:1-38](), and `php2cpg` manages external PHP-Parser phar artifacts [joern-cli/frontends/php2cpg/build.sbt:5-65]().

Sources: [joern-cli/frontends/c2cpg/build.sbt:11-17](), [joern-cli/frontends/javasrc2cpg/build.sbt:11-18](), [joern-cli/frontends/jimple2cpg/build.sbt:11-17](), [joern-cli/frontends/pysrc2cpg/build.sbt:1-38](), [joern-cli/frontends/php2cpg/build.sbt:5-65]()

### 2. AST Creation (`AstCreator`)
The frontend's `AstCreator` classes traverse parsed AST nodes, mapping language-specific syntax elements to standard CPG nodes (`METHOD`, `CALL`, `LOCAL`, `IDENTIFIER`, `BLOCK`, etc.). This phase relies heavily on `x2cpg` base traits and builders.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

### 3. Type Resolution and Scope Management
During or after AST creation, frontends utilize symbol tables, scope managers, and type recovery configurations (such as `PythonSrcCpgGenerator` wrapping `XTypeRecoveryConfig` [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30]()) to resolve local variables, methods, and member references.

Sources: [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala:12-30](), [joern-cli/frontends/x2cpg/build.sbt:1-29]()

### 4. CPG Generation
Changes are accumulated into a `DiffGraphBuilder` structure provided by `codepropertygraph`. Once traversal completes, graph modifications are atomically applied to produce the final CPG output file.

Sources: [joern-cli/frontends/x2cpg/build.sbt:1-29]()

---

## Frontend Details and Child Pages

For comprehensive technical documentation on each language frontend, refer to the respective child pages:

- **Ruby:** For architecture details including `AstCreator`, `RubyIntermediateAst`, `RubyScope`, and type recovery, see [Ruby Frontend](#3.1).
- **Kotlin:** For integration with Kotlin compiler BindingContext and PSI utilities, see [Kotlin Frontend](#3.2).
- **C/C++:** For Eclipse CDT integration, macro handling, and compilation databases, see [C/C++ Frontend](#3.3).
- **JavaScript/TypeScript:** For Babel AST processing and AstGen runners, see [JavaScript/TypeScript Frontend](#3.4).
- **Java:** For JavaParser, JavaSymbolSolver, and Delombok support, see [Java Frontend](#3.5).
- **PHP:** For PHP-Parser domain model and scope management, see [PHP Frontend](#3.6).
- **C#:** For `dotnetastgen` JSON AST processing and CSharpScope, see [C# Frontend](#3.7).
- **Python:** For JavaCC grammar parsing and ContextStack management, see [Python Frontend](#3.8).
- **Swift:** For SwiftAstGen syntax tree processing and type providers, see [Swift Frontend](#3.9).
- **Rust:** For `rust_ast_gen` integration, visitor dispatch, and trait/impl naming, see [Rust Frontend](#3.10).
- **Go:** For `goastgen` parser AST and GoGlobal shared state, see [Go Frontend](#3.11).
- **Bytecode & Binaries:** For Soot/Jimple bytecode and Ghidra PCode analysis, see [Bytecode and Binary Frontends](#3.12).

Sources: [joern-cli/frontends/jimple2cpg/build.sbt:1-17](), [joern-cli/frontends/ghidra2cpg/build.sbt:17-24]()

---

# Page: Ruby Frontend

# Ruby Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/rubysrc2cpg/src/main/resources/application.conf](joern-cli/frontends/rubysrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/Main.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/Main.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForControlStructuresCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForControlStructuresCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForStatementsCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForStatementsCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForTypesCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForTypesCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyScope.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyScope.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/parser/RubyAstGenRunner.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/parser/RubyAstGenRunner.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/parser/RubyJsonToNodeCreator.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/parser/RubyJsonToNodeCreator.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/ConfigFileCreationPass.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/ConfigFileCreationPass.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/Defines.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/passes/Defines.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/CallTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/CallTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/ConditionalTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/ConditionalTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/ControlStructureTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/ControlStructureTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/MethodReturnTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/MethodReturnTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/SingleAssignmentTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/dataflow/SingleAssignmentTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/passes/ConfigFileCreationPassTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/passes/ConfigFileCreationPassTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/passes/RubyTypeRecoveryTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/passes/RubyTypeRecoveryTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ArrayTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ArrayTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/CallTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/CallTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/CaseTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/CaseTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ClassTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ClassTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ControlStructureTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ControlStructureTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DependencyTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DependencyTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DestructuredAssignmentsTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DestructuredAssignmentsTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DoBlockTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DoBlockTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ErbTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ErbTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/HashTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/HashTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ImportTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ImportTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/LiteralTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/LiteralTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodModifierTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodModifierTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodReturnTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodReturnTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ModuleTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ModuleTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/SingleAssignmentTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/SingleAssignmentTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/testfixtures/RubyCode2CpgFixture.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/testfixtures/RubyCode2CpgFixture.scala)

</details>



## Purpose and Scope

The Ruby Frontend (`rubysrc2cpg`) converts Ruby source code into Code Property Graphs (CPGs) for analysis by Joern. This document describes the architecture, components, and Ruby-specific features of the frontend implementation.

For information about other language frontends and their common patterns, see [Language Frontends](#3). For details on the type recovery system that may be applied to Ruby CPGs, see [Type Recovery System](#2.2).

---

## Architecture Overview

The Ruby frontend follows Joern's standard frontend architecture pattern, orchestrating file discovery, AST generation via external parsers/runners, JSON intermediate representation deserialization, intermediate AST translation (`RubyIntermediateAst`), scope-tracked AST creation (`AstCreator`), and CPG serialization via `DiffGraphBuilder`.

```mermaid
graph TB
    subgraph "Input Layer"
        RUBY["Ruby Source Files<br/>.rb"]
    end
    
    subgraph "Parsing & JSON Pipeline"
        RUNNER["io.joern.rubysrc2cpg.parser.RubyAstGenRunner<br/>joern-rubysrc-astgen"]
        PARSER["io.joern.rubysrc2cpg.parser.RubyJsonParser"]
        NODE_CREATOR["io.joern.rubysrc2cpg.parser.RubyJsonToNodeCreator"]
        INTER_AST["io.joern.rubysrc2cpg.astcreation.RubyIntermediateAst<br/>Sealed trait hierarchy"]
    end
    
    subgraph "AST Creation Layer"
        AST_CREATOR["io.joern.rubysrc2cpg.astcreation.AstCreator"]
        EXPR_CREATOR["io.joern.rubysrc2cpg.astcreation.AstForExpressionsCreator"]
        STMT_CREATOR["io.joern.rubysrc2cpg.astcreation.AstForStatementsCreator"]
        FUNC_CREATOR["io.joern.rubysrc2cpg.astcreation.AstForFunctionsCreator"]
        TYPE_CREATOR["io.joern.rubysrc2cpg.astcreation.AstForTypesCreator"]
        CTRL_CREATOR["io.joern.rubysrc2cpg.astcreation.AstForControlStructuresCreator"]
        HELPER["io.joern.rubysrc2cpg.astcreation.AstCreatorHelper"]
    end
    
    subgraph "Context Management"
        SCOPE["io.joern.rubysrc2cpg.datastructures.RubyScope<br/>Symbol table & resolution"]
        SCOPE_TYPES["NamespaceScope<br/>TypeScope<br/>MethodScope<br/>BlockScope"]
    end
    
    subgraph "Output Layer"
        DIFF_GRAPH["DiffGraphBuilder"]
        CPG["CPG Nodes & Edges"]
    end
    
    RUBY --> RUNNER
    RUNNER --> PARSER
    PARSER --> NODE_CREATOR
    NODE_CREATOR --> INTER_AST
    INTER_AST --> AST_CREATOR
    
    AST_CREATOR -.->|"extends"| EXPR_CREATOR
    AST_CREATOR -.->|"extends"| STMT_CREATOR
    AST_CREATOR -.->|"extends"| FUNC_CREATOR
    AST_CREATOR -.->|"extends"| TYPE_CREATOR
    AST_CREATOR -.->|"extends"| CTRL_CREATOR
    AST_CREATOR -.->|"extends"| HELPER
    
    AST_CREATOR --> SCOPE
    SCOPE --> SCOPE_TYPES
    
    AST_CREATOR --> DIFF_GRAPH
    DIFF_GRAPH --> CPG
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala:24-85](), [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:15-132]()

---

## Core Components

### RubySrc2Cpg and Parser Pipeline

The entry point for the frontend is `RubySrc2Cpg`, which implements `X2CpgFrontend`. It manages metadata passes, config file creation, dependency resolution, and invokes `RubyAstGenRunner` to parse source files into JSON format. The resulting JSON files are read by `RubyJsonParser` and transformed into intermediate nodes by `RubyJsonToNodeCreator`.

| Component | Role / Class |
|-----------|--------------|
| **Frontend Coordinator** | `RubySrc2Cpg` [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala:24-85]() |
| **AST File Processor** | `RubySrc2Cpg.processAstGenRunnerResults` [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala:91-111]() |
| **JSON Reader** | `RubyJsonParser` |
| **Node Creator** | `RubyJsonToNodeCreator` |

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/RubySrc2Cpg.scala:24-111]()

---

### AstCreator

The main orchestrator class that coordinates AST creation from `RubyIntermediateAst` structures. It extends `AstCreatorBase` and mixes in specialized trait creators for different language constructs.

| Property | Description |
|----------|-------------|
| **Class** | `AstCreator` |
| **Location** | [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:15-132]() |
| **Extends** | `AstCreatorBase`, `AstCreatorHelper`, `AstForStatementsCreator`, `AstForExpressionsCreator`, `AstForControlStructuresCreator`, `AstForFunctionsCreator`, `AstForTypesCreator`, `AstSummaryVisitor` |
| **Key Fields** | `scope: RubyScope`, `programSummary: RubyProgramSummary`, `fileNode: Option[NewFile]` |

**Key Methods:**
- `createAst()`: Entry point that generates the CPG diff graph for a Ruby file [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:66-70]()
- `astForRubyFile()`: Creates the file structure with `FILE` → `NAMESPACE_BLOCK` → `METHOD` hierarchy [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:76-92]()

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:15-132]()

---

### RubyIntermediateAst

A sealed trait hierarchy representing Ruby's abstract syntax as an intermediate representation before CPG generation.

```mermaid
graph TB
    ROOT["RubyExpression<br/>Base trait"]
    
    subgraph "Statements"
        STMT["RubyStatement"]
        STMT_LIST["StatementList"]
        TYPE_DECL["TypeDeclaration"]
        METHOD_DECL["MethodDeclaration"]
        ASSIGNMENT["SingleAssignment"]
    end
    
    subgraph "Expressions"
        LITERAL["LiteralExpr<br/>StaticLiteral<br/>DynamicLiteral"]
        CALL["RubyCall<br/>SimpleCall<br/>MemberCall"]
        IDENTIFIER["RubyIdentifier<br/>SimpleIdentifier<br/>TypeIdentifier"]
        FIELD_ID["RubyFieldIdentifier<br/>InstanceFieldIdentifier<br/>ClassFieldIdentifier"]
    end
    
    subgraph "Control Flow"
        CTRL["ControlFlowStatement"]
        IF_EXPR["IfExpression"]
        WHILE_EXPR["WhileExpression"]
        CASE_EXPR["CaseExpression"]
    end
    
    subgraph "Type Declarations"
        CLASS_DECL["ClassDeclaration"]
        MODULE_DECL["ModuleDeclaration"]
        ANON_CLASS["AnonymousTypeDeclaration"]
    end
    
    ROOT --> STMT
    ROOT --> LITERAL
    ROOT --> CALL
    ROOT --> IDENTIFIER
    ROOT --> CTRL
    
    STMT --> STMT_LIST
    STMT --> TYPE_DECL
    STMT --> METHOD_DECL
    STMT --> ASSIGNMENT
    
    TYPE_DECL --> CLASS_DECL
    TYPE_DECL --> MODULE_DECL
    TYPE_DECL --> ANON_CLASS
    
    CTRL --> IF_EXPR
    CTRL --> WHILE_EXPR
    CTRL --> CASE_EXPR
    
    IDENTIFIER --> FIELD_ID
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala:1-206]()

**Key Node Types:**

| Node Type | Description |
|-----------|-------------|
| `StatementList` | List of statements with span information [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala:63-72]() |
| `ClassDeclaration` / `ModuleDeclaration` | Type declarations with fields and base classes [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala:98-122]() |
| `MethodDeclaration` | Method with parameters and body [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala:158-163]() |
| `SingleAssignment` | Assignment with LHS, operator, and RHS |

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/RubyIntermediateAst.scala:1-206]()

---

## AST Creation Traits

The `AstCreator` delegates to specialized traits for different language constructs:

### AstForExpressionsCreator

Handles expression nodes including literals, operators, calls, and assignments.

```mermaid
graph LR
    EXPR["astForExpression()"]
    
    EXPR --> LITERAL["StaticLiteral<br/>→ literalNode"]
    EXPR --> DYNAMIC["DynamicLiteral<br/>→ formatString call"]
    EXPR --> UNARY["UnaryExpression<br/>→ operator call"]
    EXPR --> BINARY["BinaryExpression<br/>→ operator call"]
    EXPR --> ASSIGN["SingleAssignment<br/>→ assignment call"]
    EXPR --> INDEX["IndexAccess<br/>→ indexAccess operator"]
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala:21-67]()

**Key Lowerings:**

| Ruby Construct | CPG Representation |
|----------------|-------------------|
| `"hello #{x}"` | `formatString` call with `formattedValue` arguments [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala:82-125]() |
| `x + y` | Binary operator call |
| `obj.method(args)` | Dynamic dispatch with receiver, base, and arguments |
| `x[0]` | `indexAccess` operator call [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala:31-31]() |

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForExpressionsCreator.scala:21-137]()

---

### AstForStatementsCreator

Handles statement-level constructs including control flow, assignments, and implicit returns. Defined in `AstForStatementsCreator.scala`.

**Key Features:**
- **Control Flow Clauses**: If/elsif/else chains are folded into nested control structures [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForStatementsCreator.scala:76-82]().
- **Statement Lists**: Evaluated within a new `BlockScope` [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForStatementsCreator.scala:106-112]().

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForStatementsCreator.scala:12-147]()

---

### AstForFunctionsCreator

Handles method declarations, parameters, closures, and singleton methods.

```mermaid
graph TB
    METHOD_DECL["astForMethodDeclaration()"]
    
    METHOD_DECL --> METHOD_NODE["NewMethod<br/>with fullName"]
    METHOD_DECL --> PARAMS["Parameter nodes<br/>self + user params"]
    METHOD_DECL --> BODY["Method body AST"]
    METHOD_DECL --> TYPE_DECL["NewTypeDecl<br/>for method type"]
    
    subgraph "Closure Handling"
        CLOSURE["isClosure = true"]
        CLOSURE --> TYPE_REF["NewTypeRef<br/>lambda type"]
        CLOSURE --> METHOD_REF["NewMethodRef<br/>for invocation"]
    end
    
    METHOD_DECL --> CLOSURE
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala:29-155]()

**Key Behaviors:**
- **Constructors**: Functions named `initialize` within a type declaration are treated as constructors [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala:35-36]().
- **`self` Parameter**: Automatic addition of `self` parameter with index `0` for instance methods [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala:76-88]().

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForFunctionsCreator.scala:14-158]()

---

### AstForTypesCreator

Handles class and module declarations, including singleton classes and field declarations.

**Ruby's Dual-Class System:**
Ruby distinguishes between regular classes (instance methods/fields) and singleton classes (class methods/fields). The frontend models this with two `TYPE_DECL` nodes:
- `ClassName` - for instance methods and `@field` members
- `ClassName<class>` - for class methods and `@@field` members

Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstForTypesCreator.scala:22-149]()

---

## Scope Management with RubyScope

`RubyScope` extends scope management infrastructure to provide Ruby-specific symbol resolution, type tracking, and variable management.

```mermaid
graph TB
    RUBY_SCOPE["RubyScope"]
    
    subgraph "Scope Stack Elements"
        NAMESPACE["NamespaceScope"]
        PROGRAM["ProgramScope"]
        MODULE["ModuleScope"]
        TYPE["TypeScope"]
        METHOD["MethodScope"]
        CONSTRUCTOR["ConstructorScope"]
        BLOCK["BlockScope"]
    end
    
    RUBY_SCOPE --> NAMESPACE
    RUBY_SCOPE --> PROGRAM
    RUBY_SCOPE --> MODULE
    RUBY_SCOPE --> TYPE
    RUBY_SCOPE --> METHOD
    RUBY_SCOPE --> CONSTRUCTOR
    RUBY_SCOPE --> BLOCK
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyScope.scala:1-280]()

---

## File Structure and Entry Point

Every Ruby file generates a CPG with the following hierarchy:

```mermaid
graph TB
    FILE["NewFile<br/>relativeFileName"]
    
    FILE --> NAMESPACE["NewNamespaceBlock<br/>&lt;global&gt;"]
    
    NAMESPACE --> MAIN_METHOD["NewMethod<br/>&lt;main&gt;<br/>Virtual + Module"]
    
    MAIN_METHOD --> SELF_PARAM["Parameter 0<br/>self"]
    MAIN_METHOD --> BODY["Block<br/>file statements"]
    MAIN_METHOD --> RETURN["NewMethodReturn"]
```
Sources: [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstCreator.scala:76-92]()

---

## Testing Structure

The Ruby frontend includes comprehensive tests organized by feature under `src/test/scala/io/joern/rubysrc2cpg/querying/`:

| Test Suite | Coverage |
|------------|----------|
| `MethodTests` | Method declarations, parameters, default values, return statements [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodTests.scala:1-61]() |
| `ClassTests` | Class declarations, inheritance, fields, constructors, singleton classes [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ClassTests.scala:1-62]() |
| `DoBlockTests` | Closures, block parameters, captured variables [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/DoBlockTests.scala:1-65]() |
| `ControlStructureTests` | If/while/case statements, break/next [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ControlStructureTests.scala:1-109]() |

Sources: [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/MethodTests.scala:1-61](), [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/querying/ClassTests.scala:1-62]()

---

# Page: Kotlin Frontend

# Kotlin Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Constants.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Constants.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Main.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Main.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForExpressionsCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForExpressionsCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForPrimitivesCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForPrimitivesCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/compiler/CompilerAPI.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/compiler/CompilerAPI.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/files/SourceFilesPicker.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/files/SourceFilesPicker.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/passes/AstCreationPass.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/passes/ConfigPass.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/passes/ConfigPass.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/psi/PsiUtils.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/psi/PsiUtils.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeConstants.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeConstants.scala)
- [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala](joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/compiler/CompilerAPITests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/compiler/CompilerAPITests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/DestructuringTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/DestructuringTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/ScopeFunctionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/ScopeFunctionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/TypeDeclTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/dataflow/TypeDeclTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/AnnotationsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/AnnotationsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/AnonymousFunctionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/AnonymousFunctionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ArrayAccessExprsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ArrayAccessExprsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallGraphTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallGraphTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallableReferenceTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallableReferenceTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallbackTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallbackTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallsToConstructorTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallsToConstructorTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallsToFieldAccessTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallsToFieldAccessTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CollectionAccessTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CollectionAccessTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CompanionObjectTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CompanionObjectTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ConstructorTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ConstructorTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ControlStructureTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ControlStructureTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DataClassTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DataClassTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DefaultContentRootsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DefaultContentRootsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DestructuringTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/DestructuringTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/EnumTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/EnumTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ExtensionTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ExtensionTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/FieldAccessTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/FieldAccessTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/FileTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/FileTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/GenericsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/GenericsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/IfExpressionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/IfExpressionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/InnerClassesTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/InnerClassesTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalClassesTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalClassesTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalFunctionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalFunctionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LocalTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MemberTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MemberTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodParameterTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodParameterTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodReturnTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodReturnTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/MethodTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/NamespaceBlockTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/NamespaceBlockTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ObjectExpressionTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ObjectExpressionTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/QualifiedExpressionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/QualifiedExpressionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/SafeQualifiedExpressionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/SafeQualifiedExpressionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ScopeFunctionTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ScopeFunctionTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/SpecialOperatorsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/SpecialOperatorsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/StdLibTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/StdLibTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/StringInterpolationTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/StringInterpolationTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TryExpressionsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TryExpressionsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeAliasTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeAliasTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeDeclTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeDeclTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/UnaryOpTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/UnaryOpTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/WhenExpressionTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/WhenExpressionTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/ArgumentIndexTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/ArgumentIndexTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/DefaultImportsTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/DefaultImportsTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/IdentifierReferencesTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/IdentifierReferencesTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/PrimitiveArrayTypeMappingTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/PrimitiveArrayTypeMappingTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/UnitTypeMappingTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/UnitTypeMappingTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/ValidationTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/ValidationTests.scala)
- [joern-cli/frontends/x2cpg/src/main/resources/io/joern/x2cpg/utils/dependency/dependency-fetcher-init-v2.gradle](joern-cli/frontends/x2cpg/src/main/resources/io/joern/x2cpg/utils/dependency/dependency-fetcher-init-v2.gradle)
- [joern-cli/frontends/x2cpg/src/main/resources/io/joern/x2cpg/utils/dependency/dependency-fetcher-init.gradle](joern-cli/frontends/x2cpg/src/main/resources/io/joern/x2cpg/utils/dependency/dependency-fetcher-init.gradle)

</details>



## Purpose and Scope

The Kotlin frontend (`kotlin2cpg`) converts Kotlin source code into Code Property Graphs (CPGs) by integrating directly with the Kotlin compiler infrastructure [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:1-70](). This frontend leverages the Kotlin compiler's Program Structure Interface (PSI) and `BindingContext` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89-96]() to produce fully type-resolved CPGs with accurate method signatures, call dispatch information, and support for advanced Kotlin language features including lambdas [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:1-44](), extension functions [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallTests.scala:180-196](), data classes [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeDeclTests.scala:115-172](), and object expressions.

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:1-70](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89-96]()

---

## Architecture Overview

The Kotlin frontend integrates directly with the Kotlin compiler to obtain complete semantic information during CPG generation. This approach differs from parser-based frontends by utilizing the compiler's full type resolution and binding capabilities.

### High-Level Components

```mermaid
graph TB
    subgraph "Input Processing"
        KtFiles["KtFileWithMeta"]
        KtPSI["PsiElement"]
    end
    
    subgraph "Kotlin Compiler Integration"
        CompilerAPI["CompilerAPI"]
        BindingContext["BindingContext"]
        PSIElements["KtExpression / KtDeclaration"]
    end
    
    subgraph "Frontend Core"
        AstCreator["AstCreator"]
        TypeInfoProvider["TypeInfoProvider"]
        NameRenderer["NameRenderer"]
        BindingUtils["BindingContextUtils"]
    end
    
    subgraph "AST Creation Traits"
        DeclarationsCreator["AstForDeclarationsCreator"]
        ExpressionsCreator["AstForExpressionsCreator"]
        FunctionsCreator["AstForFunctionsCreator"]
        StatementsCreator["AstForStatementsCreator"]
        PrimitivesCreator["AstForPrimitivesCreator"]
    end
    
    subgraph "CPG Output"
        CPGNodes["NewMethod / NewCall / NewTypeDecl"]
        DiffGraph["DiffGraphBuilder"]
    end
    
    KtFiles --> CompilerAPI
    CompilerAPI --> BindingContext
    CompilerAPI --> PSIElements
    
    PSIElements --> AstCreator
    BindingContext --> AstCreator
    
    AstCreator --> TypeInfoProvider
    AstCreator --> NameRenderer
    AstCreator --> BindingUtils
    
    TypeInfoProvider --> BindingContext
    BindingUtils --> BindingContext
    
    AstCreator --> DeclarationsCreator
    AstCreator --> ExpressionsCreator
    AstCreator --> FunctionsCreator
    AstCreator --> StatementsCreator
    AstCreator --> PrimitivesCreator
    
    DeclarationsCreator --> CPGNodes
    ExpressionsCreator --> CPGNodes
    FunctionsCreator --> CPGNodes
    StatementsCreator --> CPGNodes
    PrimitivesCreator --> CPGNodes
    
    CPGNodes --> DiffGraph
```

**Main Components:**

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| `AstCreator` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89]() | Main orchestrator | Traverses Kotlin PSI tree, coordinates AST creation, manages scope [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:117]() |
| `TypeInfoProvider` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:36]() | Semantic queries | Determines dispatch types, constructor calls, static methods, extension functions [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:40-152]() |
| `BindingContext` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:91]() | Compiler integration | Provides type information, resolved calls, descriptor mappings |
| `NameRenderer` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:120]() | Name formatting | Generates full names and signatures for methods and types |
| `BindingContextUtils` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:121]() | Descriptor utilities | Helper methods to query function/variable descriptors [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:146-172]() |

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89-122](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:36-165]()

---

## Type Resolution System

The Kotlin frontend achieves high-fidelity type resolution by directly consuming the Kotlin compiler's `BindingContext`, which contains complete semantic information about the source code including resolved types, function descriptors, and call targets. Additionally, post-processing is executed via `KotlinTypeRecoveryPassGenerator` and `KotlinTypeHintCallLinker` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:64-67]().

### BindingContext Integration

```mermaid
graph TB
    subgraph "Kotlin Compiler Output"
        BC["BindingContext"]
        Slices["ReadOnlySlice<br/>CALL / RESOLVED_CALL / REFERENCE_TARGET"]
        Descriptors["DeclarationDescriptor<br/>FunctionDescriptor / PropertyDescriptor"]
    end
    
    subgraph "Type Resolution Queries"
        TIP["TypeInfoProvider"]
        
        IsConstructor["isConstructorCall()"]
        BindingKind["bindingKind()"]
        IsStaticMethod["isStaticMethodCall()"]
        UsedAsExpression["usedAsImplicitThis()"]
        IsRefToClass["isReferenceToClass()"]
    end
    
    subgraph "Use Cases in AstCreator"
        CallResolution["Call Node Creation<br/>methodFullName, dispatchType"]
        TypeNames["Type Full Names<br/>for identifiers & parameters"]
        SignatureGen["Method Signatures<br/>with generic substitution"]
    end
    
    BC --> Slices
    BC --> Descriptors
    
    Slices --> TIP
    Descriptors --> TIP
    
    TIP --> IsConstructor
    TIP --> BindingKind
    TIP --> IsStaticMethod
    TIP --> UsedAsExpression
    TIP --> IsRefToClass
    
    IsConstructor --> CallResolution
    BindingKind --> CallResolution
    IsStaticMethod --> CallResolution
    UsedAsExpression --> TypeNames
    IsRefToClass --> TypeNames
```

**Type Resolution Capabilities:**

| Query Method | Purpose | Example Use Case |
|--------------|---------|------------------|
| `isConstructorCall()` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:116]() | Detect constructor invocations | Distinguish `Foo()` from function call [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallTests.scala:115-123]() |
| `bindingKind()` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:131]() | Determine dispatch type | Static vs. dynamic vs. extension call [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:131-152]() |
| `isStaticMethodCall()` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:54]() | Check if call is static | Java static methods via `BinaryJavaMethod` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:54-61]() |
| `usedAsImplicitThis()` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:40]() | Implicit receiver detection | Property access with implicit `this` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:40-51]() |
| `isReferenceToClass()` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:154]() | Class reference detection | `Foo::class` class literals [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:154-160]() |

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:40-165](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:64-67]()

### Descriptor-Based Type Resolution

The frontend uses Kotlin's descriptor system to obtain fully-qualified type names and method signatures:

**Descriptor Types:**
- `FunctionDescriptor`: Method and function declarations [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:18-19]()
- `PropertyDescriptor`: Fields and properties [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:11]()
- `CallableDescriptor`: Base for callable entities [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:10]()
- `ClassConstructorDescriptorImpl`: Constructor information [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:8]()
- `LazyJavaClassDescriptor`: Java interop types [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:12]()

**Type Name Resolution Flow:**
```mermaid
graph LR
    PSIElement["KtExpression"]
    BCQuery["BindingContext"]
    Descriptor["FunctionDescriptor"]
    NameRenderer["NameRenderer"]
    FullName["pkg.Class.method:returnType"]
    
    PSIElement --> BCQuery
    BCQuery --> Descriptor
    Descriptor --> NameRenderer
    NameRenderer --> FullName
```

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:146-172](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:97-105]()

---

## Lambda and Closure Support

Kotlin's lambda expressions are translated into method nodes with appropriate type declarations and closure bindings [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:12-44](). The frontend handles implicit parameters (`it`, `this`), parameter destructuring, and capture of enclosing scope variables [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:63-100]().

### Lambda AST Structure

```mermaid
graph TB
    subgraph "Lambda Expression"
        LambdaExpr["KtLambdaExpression"]
    end
    
    subgraph "CPG Representation"
        TypeDecl["NewTypeDecl"]
        Method["NewMethod"]
        MethodReturn["NewMethodReturn"]
        Param["NewMethodParameterIn"]
        Block["NewBlock"]
        
        Binding1["NewBinding"]
    end
    
    subgraph "Closure Bindings"
        MethodRef["NewMethodRef"]
        ClosureBinding["NewClosureBinding"]
        CapturedLocal["NewLocal"]
        
        MethodRef -->|CAPTURE| ClosureBinding
        ClosureBinding -->|REF| CapturedLocal
    end
    
    LambdaExpr --> TypeDecl
    LambdaExpr --> Method
    
    TypeDecl --> Binding1
    Binding1 -.binds to.-> Method
    
    Method --> MethodReturn
    Method --> Param
    Method --> Block
```

**Lambda Creation Process:**

1. **Lambda Detection**: `KtLambdaExpression` PSI elements are identified during expression traversal.
2. **Type Declaration**: A `NewTypeDecl` node is created inheriting from appropriate `kotlin.FunctionN` interface [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/validation/ValidationTests.scala:28-32]().
3. **Method Node**: A `METHOD` node is created with a generated name like `<lambda>0` [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:27]().
4. **Parameters**: Lambda parameters (explicit or implicit like `it`) become `METHOD_PARAMETER_IN` nodes.
5. **Bindings**: `BINDING` nodes connect the type declaration to the method [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala:38-68]().
6. **Closure Bindings**: Captured variables from enclosing scope create `CLOSURE_BINDING` nodes [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:24-31]().

Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:12-44](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala:38-68]()

### Implicit Lambda Parameters

Kotlin supports several implicit parameter types in lambdas:

| Parameter Type | Example | CPG Representation |
|----------------|---------|-------------------|
| Implicit `it` | `list.map { it + 1 }` | `METHOD_PARAMETER_IN` with `name = "it"` |
| Receiver `this` | `str.apply { println(this) }` | `METHOD_PARAMETER_IN` with `name = "this"` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala:133-148]() |
| Destructured params | `map.forEach { (k, v) -> }` | Synthetic parameter + component calls [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala:60-108]() |

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForFunctionsCreator.scala:133-148](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala:60-108]()

### Closure Capture

Variables from enclosing scopes are captured and represented with `CLOSURE_BINDING` nodes [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:24-31]():

**Closure Binding Properties:**
- `evaluationStrategy`: Always `EvaluationStrategies.BY_REFERENCE` for Kotlin [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:26]()
- `closureBindingId`: Format `<parent_fullname>.<lambda_name>.<captured_var_name>` [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:27]()
- Connected via `CAPTURE` edge from `METHOD_REF` to `CLOSURE_BINDING` [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:14-17]()
- Connected via `REF` edge from `CLOSURE_BINDING` to captured variable node [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:29-30]()

Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/LambdaTests.scala:24-31](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:32-37]()

---

## Call Resolution

The Kotlin frontend determines call types, dispatch methods, and resolves method full names for standard library functions, user-defined methods, extension functions, and operators using `TypeInfoProvider` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:36-165]().

### Dispatch Type Determination

```mermaid
graph TB
    QualifiedExpr["KtQualifiedExpression"]
    TypeInfoProvider["TypeInfoProvider.bindingKind()"]
    
    CheckStructure["Structural Checks"]
    CheckSuper["KtSuperExpression?"]
    CheckThis["KtThisExpression?"]
    CheckArrayAccess["KtArrayAccessExpression?"]
    
    CheckDescriptor["Descriptor Checks"]
    IsExtension["DescriptorUtils.isExtension()"]
    IsStatic["DescriptorUtils.isStaticDeclaration()"]
    HasStaticDesc["hasStaticDesc()"]
    
    Result["CallKind"]
    StaticCall["StaticCall"]
    DynamicCall["DynamicCall"]
    ExtensionCall["ExtensionCall"]
    Unknown["Unknown"]
    
    QualifiedExpr --> TypeInfoProvider
    TypeInfoProvider --> CheckStructure
    TypeInfoProvider --> CheckDescriptor
    
    CheckStructure --> CheckSuper
    CheckStructure --> CheckThis
    CheckStructure --> CheckArrayAccess
    
    CheckSuper -->|Yes| StaticCall
    CheckThis -->|Yes| DynamicCall
    CheckArrayAccess -->|Yes| DynamicCall
    
    CheckDescriptor --> IsExtension
    CheckDescriptor --> IsStatic
    CheckDescriptor --> HasStaticDesc
    
    IsExtension -->|Yes| ExtensionCall
    IsStatic -->|Yes| StaticCall
    HasStaticDesc -->|Yes| StaticCall
    
    StaticCall --> Result
    DynamicCall --> Result
    ExtensionCall --> Result
    Unknown --> Result
```

**Dispatch Type Mapping:**

| Call Kind | CPG DispatchType | Example | Characteristics |
|-----------|-----------------|---------|-----------------|
| `StaticCall` | `DispatchTypes.STATIC_DISPATCH` | `Math.max(1, 2)` | No receiver parameter, static method [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:127-129]() |
| `DynamicCall` | `DispatchTypes.DYNAMIC_DISPATCH` | `obj.method()` | Instance method with receiver [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:135-140]() |
| `ExtensionCall` | `DispatchTypes.STATIC_DISPATCH` | `"str".capitalize()` | Extension function, first arg is receiver [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:144-147]() |
| `Unknown` | Fallback logic | Unresolved calls | Uses AST-derived heuristics |

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/types/TypeInfoProvider.scala:131-152](), [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/CallTests.scala:180-196]()

### Method Full Name Resolution

The frontend constructs fully-qualified method names with signatures using `AstCreator.calleeFullnameAndSignature` combined with `NameRenderer` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:120]():

**Resolution Priority:**
1. **Binding Context Resolution**: Query `BindingContext` for `FunctionDescriptor` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:178]()
2. **Ambiguous Resolution Fallback**: If multiple candidates exist, check if all have same full name/signature [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:146-164]()
3. **AST-Derived Fallback**: Use receiver type and method name from AST structure [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:173-181]()

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:146-181]()

---

## Special Kotlin Features

### Data Classes

Data classes automatically generate `componentN()` methods for destructuring. The frontend creates these methods in the CPG [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeDeclTests.scala:115-172]().

**Generated Methods for Data Classes:**
- `component1()`, `component2()`, etc. - One per constructor parameter
- Each returns the corresponding property value
- Used in destructuring declarations [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala:136-150]()

Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeDeclTests.scala:115-172]()

### Object Expressions (Anonymous Objects)

Object expressions create anonymous classes that implement interfaces or extend classes via `AstCreator.AnonymousObjectContext` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:33]().

**Object Expression Processing:**
1. **Type Declaration**: Generate `NewTypeDecl` with name `anonymous_obj` and unique full name [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala:45-84]()
2. **Temporary Variable**: Create `NewLocal` node to hold the object instance
3. **Allocation**: Generate `<operator>.alloc` call
4. **Initialization**: Generate `<init>` call
5. **Usage**: Replace object expression with identifier referencing temporary

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:33](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala:45-84]()

### Type Aliases

Type aliases create `NewTypeDecl` nodes with the `aliasTypeFullName` property set [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeAliasTests.scala:8-31](). Constructor calls on type aliases resolve to the aliased type's constructor.

Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/TypeAliasTests.scala:8-31]()

### Destructuring Declarations

Destructuring declarations (`KtDestructuringDeclaration`) are lowered into component calls (`component1()`, `component2()`, etc.) and temporary assignment blocks [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala:60-138]().

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForStatementsCreator.scala:60-138]()

---

## AST Creation Pipeline

The complete flow from Kotlin source code to CPG nodes:

```mermaid
graph TB
    subgraph "1. Input & Compilation"
        KtSource["KtFileWithMeta"]
        KotlinCompiler["KotlinToJVMBytecodeCompiler"]
        KtFile["KtFile"]
        BC["BindingContext"]
    end
    
    subgraph "2. Initialization"
        AstCreatorInit["AstCreator"]
        TypeReg["registerType()"]
        CreateAst["createAst()"]
    end
    
    subgraph "3. File-Level Processing"
        FileAst["astForFile()"]
        Namespace["NewNamespaceBlock"]
    end
    
    subgraph "4. Declaration Processing"
        DeclLoop["astsForDeclaration()"]
        ClassDecl["astForClassOrObject()"]
        FunctionDecl["astForMethod()"]
    end
    
    subgraph "5. Expression Processing"
        ExprLoop["astsForExpression()"]
        Calls["astsForCall()"]
        Lambdas["astForLambda()"]
    end
    
    subgraph "6. CPG Node Creation"
        Scope["Scope"]
        DiffGraphBuild["DiffGraphBuilder"]
    end
    
    subgraph "7. Output"
        CPG["Cpg"]
    end
    
    KtSource --> KotlinCompiler
    KotlinCompiler --> KtFile
    KotlinCompiler --> BC
    
    KtFile --> AstCreatorInit
    BC --> AstCreatorInit
    AstCreatorInit --> TypeReg
    TypeReg --> CreateAst
    CreateAst --> FileAst
    
    FileAst --> Namespace
    Namespace --> DeclLoop
    
    DeclLoop --> ClassDecl
    DeclLoop --> FunctionDecl
    
    ClassDecl --> ExprLoop
    FunctionDecl --> ExprLoop
    
    ExprLoop --> Calls
    ExprLoop --> Lambdas
    
    Calls --> Scope
    Lambdas --> Scope
    
    Scope --> DiffGraphBuild
    DiffGraphBuild --> CPG
```

**Key Processing Steps:**

1. **Compilation Phase**: Kotlin compiler produces PSI tree and `BindingContext` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:31-39]()
2. **Initialization**: `AstCreator` is instantiated with file metadata, binding context, and global state [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89-96]()
3. **File Processing**: Imports and namespace structure are created first [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:124-130]()
4. **Declaration Traversal**: Classes, functions, and properties are processed recursively [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala:45-86]()
5. **Expression Handling**: Each expression type has specialized handling based on PSI node type
6. **Scope Tracking**: Variable and type scopes are maintained during traversal via `Scope` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:117]()
7. **DiffGraph Building**: All CPG nodes and edges are accumulated in the `DiffGraphBuilder` [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:124-130]()

Sources: [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/Kotlin2Cpg.scala:31-39](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstCreator.scala:89-130](), [joern-cli/frontends/kotlin2cpg/src/main/scala/io/joern/kotlin2cpg/ast/AstForDeclarationsCreator.scala:45-86]()

---

# Page: C/C++ Frontend

# C/C++ Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/README.md](joern-cli/frontends/c2cpg/README.md)
- [joern-cli/frontends/c2cpg/eclipse-cdt/CCorePlugin.java](joern-cli/frontends/c2cpg/eclipse-cdt/CCorePlugin.java)
- [joern-cli/frontends/c2cpg/eclipse-cdt/LICENSE](joern-cli/frontends/c2cpg/eclipse-cdt/LICENSE)
- [joern-cli/frontends/c2cpg/eclipse-cdt/eclipse-cdt-core-publish.sh](joern-cli/frontends/c2cpg/eclipse-cdt/eclipse-cdt-core-publish.sh)
- [joern-cli/frontends/c2cpg/eclipse-cdt/pom-extra](joern-cli/frontends/c2cpg/eclipse-cdt/pom-extra)
- [joern-cli/frontends/c2cpg/eclipse-cdt/pom.xml.template](joern-cli/frontends/c2cpg/eclipse-cdt/pom.xml.template)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/C2Cpg.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/C2Cpg.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForExpressionsCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForExpressionsCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForFunctionsCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForFunctionsCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForPrimitivesCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForPrimitivesCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForStatementsCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForStatementsCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/BasicTypeNames.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/BasicTypeNames.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/Defines.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/Defines.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/MacroHandler.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/MacroHandler.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/TypeNameProvider.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/TypeNameProvider.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CdtParser.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CdtParser.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CustomFileContentProvider.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CustomFileContentProvider.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/DefaultDefines.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/DefaultDefines.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/JSONCompilationDatabaseParser.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/JSONCompilationDatabaseParser.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/ParseProblemsLogger.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/ParseProblemsLogger.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/ParserConfig.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/ParserConfig.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/AstCreationPass.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/PreprocessorPass.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/PreprocessorPass.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/astcreation/BasicTypeNamesTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/astcreation/BasicTypeNamesTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/config/DefineValueTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/config/DefineValueTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/cpp/features17/Cpp17FeaturesTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/cpp/features17/Cpp17FeaturesTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/JSONCompilationDatabaseParserTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/JSONCompilationDatabaseParserTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/LogFromCCorePluginTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/LogFromCCorePluginTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/macros/MacroHandlingTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/macros/MacroHandlingTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/AstCreationPassTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/AstCreationPassTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/CallTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/CallTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MemberTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MemberTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MsvcIntegerTypesTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MsvcIntegerTypesTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/StaticMemberDefinitionTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/StaticMemberDefinitionTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/ClassTypeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/ClassTypeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/EnumReferenceTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/EnumReferenceTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/EnumTypeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/EnumTypeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/NamespaceTypeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/NamespaceTypeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/StructTypeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/StructTypeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/TemplateTypeTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/TemplateTypeTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/TypeNodePassTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/types/TypeNodePassTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocalQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocalQueryTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSwiftTokenCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSwiftTokenCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/SwiftVariableScopeManager.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/SwiftVariableScopeManager.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AsyncSyntaxTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AsyncSyntaxTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/DeclarationTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/DeclarationTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ExpressionTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ExpressionTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ExtensionTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ExtensionTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/TypealiasTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/TypealiasTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/VarLetTupleTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/VarLetTupleTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/VariableScopeManager.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/VariableScopeManager.scala)
- [querydb/src/main/scala/io/joern/scanners/c/SignedLeftShift.scala](querydb/src/main/scala/io/joern/scanners/c/SignedLeftShift.scala)
- [querydb/src/test/scala/io/joern/scanners/c/SignedLeftShiftTests.scala](querydb/src/test/scala/io/joern/scanners/c/SignedLeftShiftTests.scala)

</details>



## Purpose and Scope

The C/C++ frontend (`c2cpg`) converts C and C++ source code into Joern's Code Property Graph (CPG) representation. It uses the Eclipse CDT (C/C++ Development Tooling) library via `io.joern.c2cpg.parser.CdtParser` to parse source files into an `IASTTranslationUnit`, then transforms CDT's AST nodes into CPG nodes and edges through the `io.joern.c2cpg.astcreation.AstCreator` class and its associated trait mixins.

The frontend handles both C and C++ language features, including preprocessor macros, templates, lambdas, inheritance, compilation databases, include auto-discovery, and complex type resolution scenarios. It maintains full binding information from CDT to resolve qualified names, method signatures, and type relationships.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:16-35]()`, `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CdtParser.scala:96-116]()`

## Architecture Overview

### Trait Composition Pattern

The frontend uses Scala trait mixins to modularize AST creation logic. The `AstCreator` class `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:16-35]()` extends `AstCreatorBase` and mixes in specialized traits:

**Trait Composition and Code Entities**

```mermaid
graph TD
    AstCreatorBase["AstCreatorBase"] --> AstCreator["AstCreator"]
    
    AstCreator --> AstForTypesCreator["AstForTypesCreator"]
    AstCreator --> AstForFunctionsCreator["AstForFunctionsCreator"]
    AstCreator --> AstForPrimitivesCreator["AstForPrimitivesCreator"]
    AstCreator --> AstForInitializersCreator["AstForInitializersCreator"]
    AstCreator --> AstForStatementsCreator["AstForStatementsCreator"]
    AstCreator --> AstForExpressionsCreator["AstForExpressionsCreator"]
    AstCreator --> AstCreatorHelper["AstCreatorHelper"]
    AstCreator --> FullNameProvider["FullNameProvider"]
    AstCreator --> TypeNameProvider["TypeNameProvider"]
    AstCreator --> MacroHandler["MacroHandler"]
```

Each trait implements the pattern `this: AstCreator =>` to access shared state and methods.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:16-35]()`

### Eclipse CDT Parser and Compilation Database Integration

The frontend integrates with Eclipse CDT via `io.joern.c2cpg.parser.CdtParser` and coordinates multi-file processing through `io.joern.c2cpg.passes.AstCreationPass`. It supports JSON compilation databases (`compile_commands.json`) as well as directory scanning with include auto-discovery.

**Parser and Compilation Database Data Flow**

```mermaid
graph LR
    SourceFiles["SourceFiles"] --> AstCreationPass["AstCreationPass"]
    CompDB["JSONCompilationDatabaseParser"] --> AstCreationPass
    
    AstCreationPass --> HeaderFileFinder["HeaderFileFinder"]
    HeaderFileFinder --> CdtParser["CdtParser"]
    
    CdtParser --> ScannerInfo["ParserConfig"]
    ScannerInfo --> CDT["ILanguage"]
    
    CDT --> IASTTranslationUnit["IASTTranslationUnit"]
    IASTTranslationUnit --> AstCreator["AstCreator"]
    AstCreator --> DiffGraphBuilder["DiffGraphBuilder"]
```

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/AstCreationPass.scala:76-129]()`, `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/parser/CdtParser.scala:96-141]()`

## Core Components

### AstCreator - Main Orchestrator

The `AstCreator` class coordinates all AST creation activities and maintains shared state:

| Component | Type | Purpose |
|-----------|------|---------|
| `filename` | `String` | Source file being processed `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:17]()` |
| `accumulator` | `AstCreationPass.Accumulator` | Collects types, method declarations, and header languages `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:18]()` |
| `config` | `Config` | Frontend configuration settings `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:19]()` |
| `cdtAst` | `IASTTranslationUnit` | CDT's parsed AST root `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:20]()` |
| `scope` | `CVariableScopeManager` | Tracks variable declarations and reference links `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:38]()` |
| `methodAstParentStack` | `Stack[NewNode]` | Parent context for nested declarations `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:43]()` |

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:16-44]()`

### AstCreatorHelper - Utility Methods

The `AstCreatorHelper` trait provides safe CDT binding resolution, uniqueness helpers, and type/method registration:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `createCallAst` | Creates call ASTs with custom base/receiver edge handling `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala:30-62]()` | `Ast` |
| `scopeLocalUniqueName` | Generates unique names for anonymous/local constructs `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala:64-71]()` | `String` |
| `registerType` | Registers a type in the accumulator registry `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala:112-116]()` | `String` |
| `safeCdtCall` | Wraps CDT binding/evaluation calls to catch `StackOverflowError` and non-fatal exceptions `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala:134-140]()` | `Option[T]` |

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreatorHelper.scala:19-140]()`

## Name and Type Resolution

### FullNameProvider

The `FullNameProvider` trait resolves qualified names and signatures using CDT's binding information and AST structure:

| Method | Parameters | Purpose | Example |
|--------|-----------|---------|---------|
| `fullName` | `node: IASTNode` | Resolves fully qualified name `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:129]()` | `std::vector::push_back` |
| `shortName` | `node: IASTNode` | Extracts simple identifier/name `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:106]()` | `push_back` |
| `methodFullNameInfo` | `methodLike: MethodLike` | Returns name, fullName, signature, returnType `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:97-104]()` | `MethodFullNameInfo` |
| `stripTemplateTags` | `input: String` | Strips template arguments while preserving special tags like `<lambda>` `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:52-78]()` | `std::vector` |

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:16-83]()`

### TypeNameProvider

The `TypeNameProvider` trait extracts and normalizes type information from CDT specifiers and types, handling edge cases, unresolved types, and primitive keywords.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/TypeNameProvider.scala:1-135]()`

## AST Creation Pipeline

### Dispatcher Pattern

The frontend dispatches CDT nodes to specialized handler traits:
- **Statements**: Managed by `AstForStatementsCreator` (`astsForStatement`, `astForBlockStatement`, `astsForIf`, etc.) `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForStatementsCreator.scala:17-72]()`.
- **Expressions**: Managed by `AstForExpressionsCreator` (`astForExpression`, binary/unary operators, calls) `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForExpressionsCreator.scala:28-113]()`.
- **Types & Declarations**: Managed by `AstForTypesCreator` (`astForDeclarator`, composite types, enums, typedefs) `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala:14-77]()`.
- **Functions & Lambdas**: Managed by `AstForFunctionsCreator` (function definitions, parameters, implicit `this`) `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForFunctionsCreator.scala:20-155]()`.
- **Primitives & Literals**: Managed by `AstForPrimitivesCreator` (`astForIdentifier`, `astForLiteral`, `astForComment`) `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForPrimitivesCreator.scala:17-82]()`.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstCreator.scala:25-31]()`

## Language Feature Support

### Macro Handling

The `MacroHandler` trait intercepts AST nodes expanded from preprocessor macros, creating synthetic call nodes and method stubs for call resolution.

**Macro Processing and Code Entities**

```mermaid
graph TD
    IASTNode["IASTNode"] --> MacroCheck["MacroHandler.asChildOfMacroCall"]
    MacroCheck --> ExtractMatch["extractMatchingMacro"]
    ExtractMatch --> CreateCall["createMacroCallAst"]
    CreateCall --> CreateStub["createMacroMethodStub"]
    CreateStub --> Accumulator["AstCreationPass.Accumulator"]
```

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/MacroHandler.scala:19-170]()`

### Templates, Inheritance, and Lambdas

- **Templates**: `ICPPASTTemplateDeclaration` nodes are unwrapped and their inner declarations processed `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala:252-301]()`, while template parameter angle brackets are cleaned via `stripTemplateTags` `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:52-78]()`.
- **Inheritance**: Composite type specifiers extract base specifiers via `getBaseSpecifiers()` and register base types in the CPG `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala:382-432]()`.
- **Lambdas**: `ICPPASTLambdaExpression` nodes are lowered into synthetic method definitions and closure type declarations `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForFunctionsCreator.scala:186-190]()`.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/AstForTypesCreator.scala:252-432]()`, `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/astcreation/FullNameProvider.scala:52-78]()`

## Integration Points

The C/C++ frontend integrates into Joern by populating `AstCreationPass.Accumulator` states, feeding subsequent linker passes (such as `MethodStubCreator` and call graph linkers), and producing a valid `DiffGraphBuilder` for CPG storage.

Sources: `[joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/AstCreationPass.scala:30-117]()`

---

# Page: JavaScript/TypeScript Frontend

# JavaScript/TypeScript Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/utils/GoAstGenRunner.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/utils/GoAstGenRunner.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MultiModuleTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MultiModuleTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ImportTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ImportTests.scala)
- [joern-cli/frontends/jssrc2cpg/README.md](joern-cli/frontends/jssrc2cpg/README.md)
- [joern-cli/frontends/jssrc2cpg/src/main/resources/application.conf](joern-cli/frontends/jssrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForDeclarationsCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForDeclarationsCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForFunctionsCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForFunctionsCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForPrimitivesCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForPrimitivesCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForStatementsCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForStatementsCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTemplateDomCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTemplateDomCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTypesCreator.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTypesCreator.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/TypeHelper.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/TypeHelper.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/parser/BabelJsonParser.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/parser/BabelJsonParser.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ImportsPass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/ImportsPass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/PrivateKeyFilePass.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/passes/PrivateKeyFilePass.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala)
- [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/PackageJsonParser.scala](joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/PackageJsonParser.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ImportsPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ImportsPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/JsClassesAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/JsClassesAstCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/MixedAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/MixedAstCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsAstCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsClassesAstCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/ast/TsClassesAstCreationPassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/JsClassesCfgCreationPassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/cfg/JsClassesCfgCreationPassTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ImportTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/querying/ImportTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/UseTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/UseTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/README.md](joern-cli/frontends/swiftsrc2cpg/README.md)
- [joern-cli/frontends/swiftsrc2cpg/src/main/resources/application.conf](joern-cli/frontends/swiftsrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/Main.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/Main.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/AstGenRunner.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/AstGenRunner.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstNodeBuilder.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstNodeBuilder.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/astgen/AstGenRunner.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/Environment.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/Environment.scala)

</details>



## Purpose and Scope

The JavaScript/TypeScript frontend (`jssrc2cpg`) converts JavaScript and TypeScript source code into Code Property Graphs (CPG). It relies on `AstGenRunner` to invoke the Babel parser (`@babel/parser`), producing a JSON AST representation that `AstCreator` transforms into CPG nodes and edges. This frontend handles ES6 modules, classes, arrow functions, destructuring, EJS templates via `EjsPreprocessor`, and TypeScript-specific constructs such as interfaces, enums, and type annotations.

For information about type recovery across dynamic languages, see [Type Recovery System](#2.2). For details on common frontend utilities, see [x2cpg Framework](#2.1).

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:91-107](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala:28-41]()

## Architecture Overview

The JavaScript/TypeScript frontend follows the modular trait composition pattern in `AstCreator` to handle various syntactic constructs.

### Diagram: JavaScript/TypeScript Frontend Architecture

```mermaid
graph TB
    subgraph EntryPoint ["Entry Point"]
        JsSrc2Cpg["JsSrc2Cpg"]
        Config["Config"]
    end
    
    subgraph ParsingLayer ["Parsing Layer"]
        AstGenRunner["AstGenRunner"]
        EjsPreprocessor["EjsPreprocessor"]
        JsonAst["JSON AST Output"]
    end
    
    subgraph ASTCreationCore ["AST Creation Core"]
        AstCreator["AstCreator"]
        BabelNodeInfo["BabelNodeInfo"]
    end
    
    subgraph ModularTraits ["Modular AST Creation Traits"]
        AstForExpressionsCreator["AstForExpressionsCreator"]
        AstForFunctionsCreator["AstForFunctionsCreator"]
        AstForTypesCreator["AstForTypesCreator"]
        AstForDeclarationsCreator["AstForDeclarationsCreator"]
        AstForStatementsCreator["AstForStatementsCreator"]
        AstForPrimitivesCreator["AstForPrimitivesCreator"]
        AstForTemplateDomCreator["AstForTemplateDomCreator"]
        AstNodeBuilder["AstNodeBuilder"]
        TypeHelper["TypeHelper"]
        AstCreatorHelper["AstCreatorHelper"]
    end
    
    subgraph ContextManagement ["Context Management"]
        VariableScopeManager["VariableScopeManager"]
        Stacks["methodAstParentStack & localAstParentStack"]
    end
    
    subgraph OutputLayer ["Output"]
        Cpg["Code Property Graph"]
    end
    
    JsSrc2Cpg -->|configures| Config
    JsSrc2Cpg -->|creates| AstGenRunner
    AstGenRunner -->|preprocesses via| EjsPreprocessor
    EjsPreprocessor -->|produces| JsonAst
    JsonAst -->|parsed by| AstCreator
    
    AstCreator -->|wraps nodes in| BabelNodeInfo
    AstCreator -.->|extends| AstForExpressionsCreator
    AstCreator -.->|extends| AstForFunctionsCreator
    AstCreator -.->|extends| AstForTypesCreator
    AstCreator -.->|extends| AstForDeclarationsCreator
    AstCreator -.->|extends| AstForStatementsCreator
    AstCreator -.->|extends| AstForPrimitivesCreator
    AstCreator -.->|extends| AstForTemplateDomCreator
    AstCreator -.->|extends| AstNodeBuilder
    AstCreator -.->|extends| TypeHelper
    AstCreator -.->|extends| AstCreatorHelper
    
    AstCreator -->|uses| VariableScopeManager
    AstCreator -->|maintains| Stacks
    
    AstCreator -->|generates| Cpg
```

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:91-107](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala:28-41]()

## Babel AST Processing and Node Wrapping

The frontend processes Babel JSON nodes by wrapping each node in `BabelNodeInfo` via `AstCreatorHelper.createBabelNodeInfo`. This wrapper extracts source offsets, line numbers, column numbers, and node type information.

### Diagram: BabelNodeInfo Processing

```mermaid
graph TB
    subgraph JSONAST ["JSON AST"]
        JsonValue["ujson.Value"]
    end
    
    subgraph HelperModule ["io.joern.jssrc2cpg.astcreation.AstCreatorHelper"]
        nodeTypeOf["nodeTypeOf"]
        start["start & end offsets"]
        getLineOfSource["getLineOfSource"]
        columnFor["columnFor"]
        codeForOffsets["codeForOffsets"]
    end
    
    subgraph NodeInfoClass ["io.joern.jssrc2cpg.parser.BabelNodeInfo"]
        BabelNodeInfo["BabelNodeInfo instance"]
    end
    
    JsonValue --> nodeTypeOf
    JsonValue --> start
    start --> getLineOfSource
    getLineOfSource --> columnFor
    start --> codeForOffsets
    nodeTypeOf --> BabelNodeInfo
    codeForOffsets --> BabelNodeInfo
    columnFor --> BabelNodeInfo
```

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreatorHelper.scala:18-32]()

## AstGenRunner and EJS Preprocessing

`AstGenRunner` configures and executes the external AST generation tool (`astgen`), passing configuration arguments such as type-checking (`--no-tsTypes`) and file exclusion patterns [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:97-107](). It filters source files, distinguishing minified files and transpiled outputs, and incorporates `EjsPreprocessor` for Embedded JavaScript templates where applicable [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:124-146]().

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:91-146]()

## Import, Export, and Const-Closure Handling

The frontend lowers ES6 module imports and exports into CommonJS-style `require` calls and property assignments.

Imports (`import { foo } from 'bar'`) are translated into variable declarations initialized with `require("bar").foo` and associated with `NewImport` and dependency nodes [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForDeclarationsCreator.scala:101-148](). Exports (`export { foo }`) are lowered to assignments on an `exports` object (`exports.foo = foo`) [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForDeclarationsCreator.scala:101-148](). Variable scope management and reference linking are handled through `VariableScopeManager` to resolve closures and constant bindings across method scopes [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala:45-76]().

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForDeclarationsCreator.scala:101-148](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala:45-76]()

## Class, Type, and Function Handling

`AstForTypesCreator` handles class declarations, interfaces, enums, and type aliases. Classes use a metaclass pattern separating instance type declarations from metaclass type declarations (hosting static members and constructors) [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTypesCreator.scala:22-72]().

Functions, methods, and arrow functions are processed in `AstForFunctionsCreator`. Parameters supporting destructuring, rest elements (`...args`), and default values are lowered into temporary variables and assignment expressions within the method body block [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForFunctionsCreator.scala:15-150]().

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForTypesCreator.scala:22-72](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForFunctionsCreator.scala:15-150]()

## Expression Desugaring and Lowering

`AstForExpressionsCreator` and `AstNodeBuilder` desugar complex expressions, such as index access, field access, ternary operators, array literals, object literals, await expressions, and method calls. For instance, array and object literals are desugared into blocks using temporary variables (`_tmp`) initialized via factory calls and populated through element/property assignments [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala:12-111](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala:36-95]().

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala:12-111](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala:36-95]()

## Type Recovery Integration and Post-Processing Passes

The frontend integrates with `XTypeRecovery` and registers types seen during AST creation via type passes to refine type resolution for dynamically-typed code [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala:19-44](). After AST creation, passes run sequentially to finalize metadata, dependencies, and import links [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala:19-44]().

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/JsSrc2Cpg.scala:19-44]()

## Key Implementation Classes and Their Roles

| Class / Trait | File Path | Role |
|---------------|-----------|------|
| `AstCreator` | [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala]() | Main traversal engine composing modular AST traits |
| `AstGenRunner` | [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala]() | Manages astgen execution and file filtering |
| `BabelNodeInfo` | [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/parser/BabelNodeInfo.scala]() | Encapsulates Babel JSON nodes and position properties |
| `AstForExpressionsCreator` | [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala]() | Desugars expressions and calls |
| `AstNodeBuilder` | [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala]() | Constructs CPG operators and helper nodes |

Sources: [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstCreator.scala:28-41](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/utils/AstGenRunner.scala:91-107](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstForExpressionsCreator.scala:12-111](), [joern-cli/frontends/jssrc2cpg/src/main/scala/io/joern/jssrc2cpg/astcreation/AstNodeBuilder.scala:12-100]()

---

# Page: Java Frontend

# Java Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/JavaSrc2Cpg.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/JavaSrc2Cpg.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/Main.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/Main.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/AstForMethodsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/AstForMethodsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/AstForTypeDeclsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/AstForTypeDeclsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/BinarySignatureCalculator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/declarations/BinarySignatureCalculator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForCallExpressionsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForCallExpressionsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForLambdasCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForLambdasCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForNameExpressionsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForNameExpressionsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForPatternExpressionsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForPatternExpressionsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForSimpleExpressionsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForSimpleExpressionsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForVarDeclAndAssignsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/expressions/AstForVarDeclAndAssignsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForForLoopsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForForLoopsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForSimpleStatementsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForSimpleStatementsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForStatementsCreator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/astcreation/statements/AstForStatementsCreator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/jpastprinter/JavaParserAstPrinter.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/jpastprinter/JavaParserAstPrinter.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/OuterClassRefPass.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/OuterClassRefPass.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/TypeInferencePass.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/TypeInferencePass.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/JavaScopeElement.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/JavaScopeElement.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/Scope.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/Scope.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/BytecodeIndexedClassPath.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/BytecodeIndexedClassPath.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/EagerSourceTypeSolver.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/EagerSourceTypeSolver.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/JrtRuntimeImageClassPath.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/JrtRuntimeImageClassPath.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/SimpleCombinedTypeSolver.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/SimpleCombinedTypeSolver.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/TypeInfoCalculator.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/TypeInfoCalculator.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/noncaching/JarTypeSolver.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/typesolvers/noncaching/JarTypeSolver.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/BindingTable.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/BindingTable.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/BindingTableAdapterImpls.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/BindingTableAdapterImpls.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/Delombok.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/Delombok.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/DelombokStderrFilter.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/DelombokStderrFilter.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/PackageRootFinder.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/PackageRootFinder.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/SourceParser.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/SourceParser.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/Util.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/Util.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/AnnotationTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/AnnotationTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ArithmeticOperationsTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ArithmeticOperationsTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ArrayTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ArrayTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/BindingTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/BindingTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/BooleanOperationsTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/BooleanOperationsTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CapturingTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CapturingTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ConditionalTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ConditionalTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ConstructorInvocationTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ConstructorInvocationTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ControlStructureTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ControlStructureTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/EnumTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/EnumTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/GenericSignatureTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/GenericSignatureTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/GenericsTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/GenericsTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/InferenceJarTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/InferenceJarTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LambdaTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LambdaTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LocalClassTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LocalClassTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LocalRecordTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LocalRecordTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LombokTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/LombokTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MemberTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MemberTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodParameterTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodParameterTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodReturnTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodReturnTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/MethodTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/PatternExprTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/PatternExprTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/RecordTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/RecordTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/SpecialOperatorTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/SpecialOperatorTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeDeclTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeDeclTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeInferenceTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeInferenceTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/TypeTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/VarDeclTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/VarDeclTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/testfixtures/JavaSrcCodeToCpgFixture.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/testfixtures/JavaSrcCodeToCpgFixture.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/typesolvers/JrtRuntimeImageClassPathTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/typesolvers/JrtRuntimeImageClassPathTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/util/DelombokStderrFilterTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/util/DelombokStderrFilterTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/util/PackageRootFinderTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/util/PackageRootFinderTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Defines.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Defines.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyGraph.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/dependency/DependencyGraph.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/CpgFormat.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/CpgFormat.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/ExecutableLocator.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/ExecutableLocator.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendExecutor.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/FrontendExecutor.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/HttpExecutor.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/server/HttpExecutor.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommandResult.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommandResult.scala)

</details>



The Java Frontend (`javasrc2cpg`) is a component of Joern that parses Java source code and converts it into Code Property Graph (CPG) representations. This frontend handles Java-specific language constructs, type resolution via JavaParser and JavaSymbolSolver, and integrates with advanced features such as Delombok support, binding tables, and type inference passes.

Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/JavaSrc2Cpg.scala:17-40]()

## Architecture Overview

The Java Frontend processes Java source code through a multi-pass architecture managed by `io.joern.javasrc2cpg.JavaSrc2Cpg`. The pipeline executes a sequence of code property graph generation and transformation passes.

### Diagram: Frontend Execution Pipeline
```mermaid
graph TB
    subCode["Source Files (.java)"] --> SourceParser["io.joern.javasrc2cpg.util.SourceParser"]
    SourceParser --> JavaParser["CompilationUnit"]
    JavaParser --> AstCreationPass["io.joern.javasrc2cpg.passes.AstCreationPass"]
    AstCreationPass --> AstCreator["io.joern.javasrc2cpg.astcreation.AstCreator"]
    AstCreationPass --> OuterClassRefPass["io.joern.javasrc2cpg.passes.OuterClassRefPass"]
    OuterClassRefPass --> TypeNodePass["io.joern.x2cpg.passes.frontend.TypeNodePass"]
    TypeNodePass --> TypeInferencePass["io.joern.javasrc2cpg.passes.TypeInferencePass"]
    TypeInferencePass --> CPG["Code Property Graph (Cpg)"]
```
Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/JavaSrc2Cpg.scala:23-38](), [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala:24-74]()

## Core Components

### JavaSrc2Cpg

The `io.joern.javasrc2cpg.JavaSrc2Cpg` class implements the `X2CpgFrontend` trait and controls the overall workflow: initializing metadata, running parallel AST creation, processing outer class references, adding configuration files, registering types, and executing the type inference pass.

Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/JavaSrc2Cpg.scala:17-38]()

### AstCreationPass

The `io.joern.javasrc2cpg.passes.AstCreationPass` class extends `ForkJoinParallelCpgPassWithAccumulator` to process compilation units in parallel. Each file is parsed via `SourceParser`, injected with symbol solvers, and handed over to `io.joern.javasrc2cpg.astcreation.AstCreator`.

Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala:24-74]()

## JavaParser and JavaSymbolSolver Integration

Symbol resolution in `javasrc2cpg` is powered by `com.github.javaparser.symbolsolver.JavaSymbolSolver` backed by a combined type solver implementation.

### Diagram: Type Solver Hierarchy
```mermaid
graph TB
    JavaSymbolSolver["com.github.javaparser.symbolsolver.JavaSymbolSolver"] --> SimpleCombinedTypeSolver["io.joern.javasrc2cpg.typesolvers.SimpleCombinedTypeSolver"]
    SimpleCombinedTypeSolver --> EagerSourceTypeSolver["io.joern.javasrc2cpg.typesolvers.EagerSourceTypeSolver"]
    SimpleCombinedTypeSolver --> JarTypeSolver["io.joern.javasrc2cpg.typesolvers.JarTypeSolver"]
    SimpleCombinedTypeSolver --> JdkJarTypeSolver["io.joern.javasrc2cpg.typesolvers.noncaching.JarTypeSolver"]
```
Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala:123-164]()

### Type Solver Responsibilities

| Class | Role |
|-------|------|
| `io.joern.javasrc2cpg.typesolvers.noncaching.JarTypeSolver` | Resolves JDK built-in types from `.jar` or `.jmod` files. |
| `io.joern.javasrc2cpg.typesolvers.EagerSourceTypeSolver` | Pre-loads and caches types from local project source files. |
| `io.joern.javasrc2cpg.typesolvers.JarTypeSolver` | Resolves types from external dependency inference jars. |

Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/AstCreationPass.scala:123-165]()

## BindingTable and Generic Type Handling

The `io.joern.javasrc2cpg.util.BindingTable` maps method signatures to implementing method full names, enabling correct virtual dispatch resolution across interfaces, abstract classes, and generic type parameters.

```mermaid
graph TD
    GenericInterface["Consumer<T>.accept(T)"] --> ConcreteImpl["SomeConsumer.accept(Integer i)"]
    ConcreteImpl --> BindingTable["io.joern.javasrc2cpg.util.BindingTable"]
    BindingTable --> DirectEntry["Direct Binding: accept : void(java.lang.Integer)"]
    BindingTable --> ErasedEntry["Erased Binding: accept : void(java.lang.Object)"]
```
Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/BindingTable.scala:1-50]()

## Constructor Invocation Lowering

Constructor invocations (e.g., `new Foo(42)`) are lowered into an allocation call (`Operators.alloc`) followed by an initialization call to `<init>` using `io.joern.x2cpg.Defines.ConstructorMethodName`.

```mermaid
graph TD
    Allocation["ObjectCreationExpr"] --> InitCall["NewCall: <init> (io.joern.x2cpg.Defines.ConstructorMethodName)"]
    InitCall --> Receiver["Argument 0: Receiver Object Identifier"]
    InitCall --> Arguments["Argument 1..N: Constructor Parameters"]
```
Sources: [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ConstructorInvocationTests.scala:12-198]()

## TypeInferencePass

The `io.joern.javasrc2cpg.passes.TypeInferencePass` scans the CPG for method calls containing `<unresolvedSignature>`, extracts candidate methods matching the call name, and verifies parameter counts and argument types to bind the call to its concrete definition.

```mermaid
graph TD
    Unresolved["Calls with <unresolvedSignature>"] --> MatchCandidates["Lookup Candidate Methods by Name"]
    MatchCandidates --> CheckCriteria["Verify Parameter Count & Argument Types"]
    CheckCriteria --> UniqueMatch{"Unique Match Found?"}
    UniqueMatch -->|Yes| UpdateCall["Update methodFullName, signature, typeFullName"]
    UniqueMatch -->|No| LeaveUnresolved["Skip Call"]
```
Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/passes/TypeInferencePass.scala:17-106]()

## Configuration System and Lombok Support

Configuration is handled by `io.joern.javasrc2cpg.Config`, exposing command-line options like `inferenceJarPaths`, `fetchDependencies`, `jdkPath`, and `delombokMode`. Lombok code preprocessing is integrated through `io.joern.javasrc2cpg.util.Delombok`.

Sources: [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/Main.scala:17-99](), [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/Delombok.scala:15-23]()

---

# Page: PHP Frontend

# PHP Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/GccSpecificExternalCommand.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/GccSpecificExternalCommand.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/IncludeAutoDiscovery.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/utils/IncludeAutoDiscovery.scala)
- [joern-cli/frontends/php2cpg/src/main/resources/ClassParser.php](joern-cli/frontends/php2cpg/src/main/resources/ClassParser.php)
- [joern-cli/frontends/php2cpg/src/main/resources/builtin_functions.txt](joern-cli/frontends/php2cpg/src/main/resources/builtin_functions.txt)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Main.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Main.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForControlStructuresCreator.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForControlStructuresCreator.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForExpressionsCreator.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForExpressionsCreator.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForFunctionsCreator.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForFunctionsCreator.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForTypesCreator.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstForTypesCreator.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/PhpBuiltins.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/PhpBuiltins.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/ClassParser.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/ClassParser.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/AstCreationPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencyPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencyPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencySymbolsPass.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/passes/DependencySymbolsPass.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/DependencyDownloader.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala)
- [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/ScopeElement.scala](joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/ScopeElement.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/ComposerAutoloadPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/ComposerAutoloadPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDependencyPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDependencyPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDownloadDependenciesTest.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpDownloadDependenciesTest.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpTypeRecoveryPassTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/passes/PhpTypeRecoveryPassTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/AnnotationTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/AnnotationTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ArrayTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ArrayTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/CallTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/CallTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/CfgTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/CfgTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ClosureTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ClosureTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ControlStructureTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/ControlStructureTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/MemberTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/MemberTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/MethodTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/MethodTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/NamespaceTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/NamespaceTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/OperatorTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/OperatorTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/PocTest.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/PocTest.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/TypeDeclTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/querying/TypeDeclTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/ExternalCommand.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/ExternalCommand.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/ComposerAutoloadPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/ComposerAutoloadPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeHintCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeHintCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/php2cpg/PhpTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeStubsParser.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeStubsParser.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/utils/ExternalCommand.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/ExternalCommandTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/utils/ExternalCommandTest.scala)

</details>



## Purpose and Scope

The PHP frontend (`php2cpg`) converts PHP source code into Code Property Graphs (CPGs) for static analysis and vulnerability discovery within Joern. It handles PHP 7+ and PHP 8+ syntax, including object-oriented constructs, namespaces, closures, expressions, control structures, and package dependencies via Composer. This document covers the parser domain model, AST creation logic, scope management, closure handling, and external dependency integration.

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:21-74](), [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:18-162]()

---

## Parser Domain Model and Parsing Pipeline

The frontend relies on an external PHP parser (`php-parser`) invoked via `PhpParser` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:18-25]`) to process source files into JSON dumps. The method `PhpParser.parseFiles` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:27-56]()`) runs the external php process, streams the stdout lines into `linesToJsonValues` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:105-161]()`), and translates them into the Scala domain model via `Domain.fromJson` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:26-189]()`).

### Parsing Pipeline and Code Entities

```mermaid
graph TD
    PhpSource["PhpSourceCode"] -->|inputPath| PhpParserExec["io.joern.php2cpg.parser.PhpParser.parseFiles"]
    PhpParserExec -->|processStdout| JsonStream["JsonStdoutStream"]
    JsonStream -->|linesToJsonValues| JsonValues["io.joern.php2cpg.parser.PhpParser.linesToJsonValues"]
    JsonValues -->|ujson.read| DomainModel["io.joern.php2cpg.parser.Domain.fromJson"]
    DomainModel --> PhpFileNode["io.joern.php2cpg.parser.Domain.PhpFile"]

    Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:27-70]()
```

The domain model defines Scala case classes mirroring PHP language syntax nodes extending `PhpNode`.

### Core Domain Model Classes

| Class / Trait | Role in Domain Model | Code Entity |
|---------------|----------------------|-------------|
| `PhpNode` | Root trait for all PHP parser domain nodes, carrying `PhpAttributes` | `io.joern.php2cpg.parser.Domain.PhpNode` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:144-146]()`) |
| `PhpFile` | Root container for a parsed PHP file holding a list of `PhpStmt` children | `io.joern.php2cpg.parser.Domain.PhpFile` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:148-156]()`) |
| `PhpStmt` | Sealed trait for statements (declarations, control flow, expressions used as statements) | `io.joern.php2cpg.parser.Domain.PhpStmt` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:185-188]()`) |
| `PhpExpr` | Sealed trait for expressions (calls, variables, binary/unary ops, scalars) | `io.joern.php2cpg.parser.Domain.PhpExpr` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:20-56]()`) |
| `PhpMethodDecl` | Represents function and method declarations | `io.joern.php2cpg.parser.Domain.PhpMethodDecl` |
| `PhpClassLikeStmt` | Represents classes, traits, interfaces, and enums | `io.joern.php2cpg.parser.Domain.PhpClassLikeStmt` |

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/Domain.scala:26-189](), [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:18-70]()

---

## AST Creation

The `AstCreator` class (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala:20-51]()`) traverses the `PhpFile` domain model and builds CPG nodes using `AstCreatorBase` and several specialized expression/statement traits (`AstForExpressionsCreator`, `AstForControlStructuresCreator`, `AstForDeclarationsCreator`, `AstForFunctionsCreator`, `AstForTypesCreator`).

### AstCreator Architecture and Code Entities

```mermaid
graph TD
    AstCreator["io.joern.php2cpg.astcreation.AstCreator"] --> AstCreatorBase["io.joern.x2cpg.AstCreatorBase"]
    AstCreator --> AstForExpressionsCreator["io.joern.php2cpg.astcreation.AstForExpressionsCreator"]
    AstCreator --> AstForControlStructuresCreator["io.joern.php2cpg.astcreation.AstForControlStructuresCreator"]
    AstCreator --> AstForDeclarationsCreator["io.joern.php2cpg.astcreation.AstForDeclarationsCreator"]
    AstCreator --> AstForFunctionsCreator["io.joern.php2cpg.astcreation.AstForFunctionsCreator"]
    AstCreator --> AstForTypesCreator["io.joern.php2cpg.astcreation.AstForTypesCreator"]
    AstCreator --> AstCreatorHelper["io.joern.php2cpg.astcreation.AstCreatorHelper"]

    Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala:20-33]()
```

When processing a PHP file, `AstCreator.astForPhpFile` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala:82-111]()`) sets up the global namespace scope, partitions global statements, builds a synthetic global method via `globalMethodDeclStmt` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala:62-80]()`), wraps them in a synthetic global class-like structure, and populates the diff graph.

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreator.scala:20-146]()

---

## Scope Management

The PHP frontend implements scope tracking via `Scope` (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala:17-51]()`), which extends `X2CpgScope`. It manages nested scoping levels for namespaces (`NamespaceScope`), classes/traits (`TypeScope`), methods (`MethodScope`), and statement blocks (`BlockScope`).

### Scope Management Diagram

```mermaid
graph TD
    Scope["io.joern.php2cpg.utils.Scope"] --> X2CpgScope["io.joern.x2cpg.datastructures.Scope"]
    Scope --> NamespaceScope["io.joern.php2cpg.utils.NamespaceScope"]
    Scope --> TypeScope["io.joern.php2cpg.utils.TypeScope"]
    Scope --> MethodScope["io.joern.php2cpg.utils.MethodScope"]
    Scope --> BlockScope["io.joern.php2cpg.utils.BlockScope"]

    Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala:17-51]()
```

`Scope` tracks temporary variables (`getNewVarTmp`), class temporaries (`getNewClassTmp`), method references, and imported symbols to correctly resolve fully qualified names for functions and types (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala:25-140]()`).

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/utils/Scope.scala:17-163]()

---

## Closures and Capture Handling

Closures and arrow functions are processed in `AstForFunctionsCreator` and helper methods in `AstCreatorHelper`. When a closure captures surrounding local variables or parameters (via `use` clauses or implicit arrow function binding), the frontend creates `ClosureBinding` nodes and links them with `REF` edges to the original local variables (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreatorHelper.scala:144-162]()`).

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/astcreation/AstCreatorHelper.scala:144-162]()

---

## Composer Autoload and Dependency Downloading

The frontend supports PHP project dependency integration via Composer (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:57-63]()`).

### Dependency Processing Pipeline

```mermaid
graph TD
    Php2Cpg["io.joern.php2cpg.Php2Cpg.createCpg"] --> MetaDataPass["io.joern.x2cpg.passes.frontend.MetaDataPass"]
    Php2Cpg --> DependencyPass["io.joern.php2cpg.passes.DependencyPass"]
    Php2Cpg --> DependencyDownloader["io.joern.php2cpg.utils.DependencyDownloader.download"]
    DependencyDownloader --> DependencySymbolsPass["io.joern.php2cpg.passes.DependencySymbolsPass"]
    DependencySymbolsPass --> SymbolSummaryPass["io.joern.php2cpg.passes.SymbolSummaryPass"]
    SymbolSummaryPass --> AstCreationPass["io.joern.php2cpg.passes.AstCreationPass"]

    Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:55-74]()
```

1. `DependencyPass`: Identifies `composer.json` files in the input path (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:57]()`).
2. `DependencyDownloader`: Fetches external package dependencies when enabled (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:58-60]()`).
3. `DependencySymbolsPass`: Parses downloaded dependency code and populates symbols (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:62]()`).
4. `SymbolSummaryPass`: Scans all namespaces across sources and dependencies before full AST generation to ensure robust cross-file and library symbol resolution (`[joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:70]()`).

Sources: [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/Php2Cpg.scala:44-74](), [joern-cli/frontends/php2cpg/src/main/scala/io/joern/php2cpg/parser/PhpParser.scala:18-70]()

---

# Page: C# Frontend

# C# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/csharpsrc2cpg/src/main/resources/application.conf](joern-cli/frontends/csharpsrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Constants.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Constants.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Main.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/Main.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForDeclarationsCreator.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForDeclarationsCreator.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForPrimitivesCreator.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForPrimitivesCreator.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForStatementsCreator.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForStatementsCreator.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstSummaryVisitor.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstSummaryVisitor.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpProgramSummary.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/parser/DotNetJsonAst.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/parser/DotNetJsonAst.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/passes/DependencyPass.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/passes/DependencyPass.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DependencyDownloader.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DependencyDownloader.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DotNetAstGenRunner.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/DotNetAstGenRunner.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/Utils.scala](joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/Utils.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/ProjectParseTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/ProjectParseTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/DependencyTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/DependencyTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/MetaDataPassTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/passes/MetaDataPassTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/CallTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/CallTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ClassDeclarationTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ClassDeclarationTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ConditionalAccessTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ConditionalAccessTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ConditionalTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ConditionalTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ControlStructureTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ControlStructureTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ExtensionMethodTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ExtensionMethodTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FieldAccessTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FieldAccessTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FileTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/FileTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/InheritanceFullNameTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/InheritanceFullNameTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/LambdaTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/LambdaTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MemberAccessTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MemberAccessTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MemberTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MemberTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MethodTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/MethodTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/NamespaceTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/NamespaceTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ObjectCreationTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/ObjectCreationTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/PropertyGetterTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/PropertyGetterTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/PropertySetterTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/PropertySetterTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/TopLevelStatementTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/TopLevelStatementTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/TypeDeclTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/TypeDeclTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/UsingDirectiveTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/ast/UsingDirectiveTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/dataflow/MethodsAndCallDataflowsTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/querying/dataflow/MethodsAndCallDataflowsTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/ConditionalsTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/ConditionalsTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/TypeDeclContainer.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/scope/TypeDeclContainer.scala)
- [joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/NameConstants.scala](joern-cli/frontends/javasrc2cpg/src/main/scala/io/joern/javasrc2cpg/util/NameConstants.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstSummaryVisitor.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/astcreation/AstSummaryVisitor.scala)
- [joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala](joern-cli/frontends/rubysrc2cpg/src/main/scala/io/joern/rubysrc2cpg/datastructures/RubyProgramSummary.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/Ast.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/datastructures/ProgramSummary.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/ListUtils.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/utils/ListUtils.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/AstTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/AstTests.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/datastructures/ProgramSummaryTests.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/datastructures/ProgramSummaryTests.scala)

</details>



## Purpose and Scope

The C# Frontend (`csharpsrc2cpg`) converts C# source code into Code Property Graph (CPG) representation for analysis by Joern. This frontend processes C# source files by parsing them with the Roslyn compiler (via an external tool called `dotnetastgen`) and transforming the resulting JSON AST into CPG nodes and edges.

This page documents the C# frontend's architecture, AST creation process, and key features including property lowering, extension method resolution, implicit usings, and top-level statement processing. For general frontend patterns shared across languages, see [x2cpg Framework](#2.1). For information on type recovery, see [Type Recovery System](#2.2).

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:1-199](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:34-69]()

## Architecture Overview

The C# frontend follows a pipeline architecture orchestrated by `CSharpSrc2Cpg` where Roslyn-generated JSON is parsed into intermediate representations and then transformed into CPG nodes through `AstCreator` and specialized creator traits.

Title: C# Frontend Processing Pipeline Architecture
```mermaid
graph TB
subgraph "Input Processing"
    CSharpSource["C# Source Files"]
    DotNetAstGen["DotNetAstGenRunner<br/>executes dotnetastgen v0.43.0"]
    JsonAst["ParserResult<br/>JSON AST Output"]
end

subgraph "AST Creator Pipeline"
    AstCreatorCls[io.joern.csharpsrc2cpg.astcreation.AstCreator]
    AstForDecl["AstForDeclarationsCreator<br/>Classes, Methods, Fields"]
    AstForExpr["AstForExpressionsCreator<br/>Expressions + Property Lowering"]
    AstForStmt["AstForStatementsCreator<br/>Control Flow"]
    AstHelper["AstCreatorHelper<br/>Utilities + Type Mapping"]
end

subgraph "Scope Management"
    CSharpScopeCls[io.joern.csharpsrc2cpg.datastructures.CSharpScope]
    ProgramSummary["CSharpProgramSummary<br/>Global Type Information"]
end

subgraph "CPG Output"
    DiffGraph["DiffGraphBuilder<br/>CPG Nodes/Edges"]
    CPGNodes["METHOD, TYPE_DECL,<br/>CALL, MEMBER, etc."]
end

CSharpSource --> DotNetAstGen
DotNetAstGen --> JsonAst
JsonAst --> AstCreatorCls

AstCreatorCls --> AstForDecl
AstCreatorCls --> AstForExpr
AstCreatorCls --> AstForStmt
AstCreatorCls --> AstHelper

AstCreatorCls --> CSharpScopeCls
CSharpScopeCls --> ProgramSummary

AstForDecl --> DiffGraph
AstForExpr --> DiffGraph
AstForStmt --> DiffGraph
DiffGraph --> CPGNodes
```

**C# Frontend Architecture**: The frontend parses C# source using the external `DotNetAstGenRunner` tool [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:44](), which leverages the Roslyn compiler (version configured via `csharpsrc2cpg.dotnetastgen_version`) to produce a JSON AST [joern-cli/frontends/csharpsrc2cpg/src/main/resources/application.conf:1-3](). This AST is processed by `AstCreator` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:26-38]() and its specialized trait mixins to generate CPG nodes via `DiffGraphBuilder` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:46-56](). The `CSharpScope` manages variable and type resolution throughout the process [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:14-17]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:26-56](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:34-69](), [joern-cli/frontends/csharpsrc2cpg/src/main/resources/application.conf:1-3]()

## Parser and AST Processing Pipeline

The C# frontend uses a JSON-based AST format from the Roslyn compiler. Each node in the JSON tree is wrapped in a `DotNetNodeInfo` object constructed by `createDotNetNodeInfo` that provides convenient access to node properties.

Title: AST Parsing and Node Dispatch Pipeline
```mermaid
graph LR
subgraph "Parser Domain Model"
    DotNetJsonParser["io.joern.csharpsrc2cpg.parser.DotNetJsonParser"]
    ParserResult["ParserResult<.json, .fullPath, .fileContent>"]
    CompilationUnitNode[CompilationUnit]
    DotNetNodeInfoObj["DotNetNodeInfo<br/>node, json, code, lineNumber"]
end

subgraph "Dispatch and Traits"
    AstCreatorCore[io.joern.csharpsrc2cpg.astcreation.AstCreator]
    AstForCompilationUnit[astForCompilationUnit]
    AstForNode[astForNode]
    AstForStatement[astForStatement]
    AstForExpression[astForExpression]
end

DotNetJsonParser --> ParserResult
ParserResult --> CompilationUnitNode
CompilationUnitNode --> DotNetNodeInfoObj
DotNetNodeInfoObj --> AstCreatorCore
AstCreatorCore --> AstForCompilationUnit
AstForCompilationUnit --> AstForNode
AstForNode --> AstForStatement
AstForNode --> AstForExpression
```

**Parser Node Type Hierarchy**: The Roslyn JSON AST defines node types under `DotNetJsonAst` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/parser/DotNetJsonAst.scala:23-45](). Each node has metadata including kind, code, line, and column information. The `astForNode` method in `AstCreator` uses pattern matching on node types to dispatch to specialized processing methods [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:149-184]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/parser/DotNetJsonAst.scala:23-45](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:149-184](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala:22-44]()

## Key Components

### AST Creation Core

The `AstCreator` class orchestrates the entire AST-to-CPG conversion process [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:26-38](). It is composed of multiple trait mixins, each handling a specific category of AST nodes.

| Trait / Class | Responsibility | Key Methods / Members |
|---------------|---------------|-----------------------|
| `AstCreator` | Main orchestrator, compilation unit processing | `createAst`, `astForCompilationUnit`, `astForNode` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:26-38]() |
| `AstForDeclarationsCreator` | Type/method/field/property declarations | `astForNamespaceDeclaration`, `astForClassDeclaration`, `astForMethodDeclaration` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForDeclarationsCreator.scala:25-89]() |
| `AstForExpressionsCreator` | Expression handling, property lowering | `astForExpression`, `astForInvocationExpression`, `tryResolveSetterInvocation`, `lowerSetterAssignmentRhs` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:16-124]() |
| `AstForStatementsCreator` | Control flow statements | `astForStatement`, `astForIfStatement`, `astForWhileStatement`, `astForForStatement` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForStatementsCreator.scala:12-76]() |
| `AstForPrimitivesCreator` | Identifiers, literals, imports | `astForIdentifier`, `astForLiteralExpression` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:34]() |
| `AstCreatorHelper` | Utilities and type mapping | `nodeTypeFullName`, `nameFromNode`, `binaryOperatorsMap` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala:16-125]() |

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:26-38](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForDeclarationsCreator.scala:25](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:16-124]()

### Property Setter/Getter Lowering

A critical feature of the C# frontend is property lowering, which transforms C# properties (syntactic sugar for getter and setter methods) into explicit method calls via `tryResolveSetterInvocation`, `lowerSetterAssignmentRhs`, and `astForMemberAccessSetterAssignment` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:50-137]().

Title: Property Setter Lowering and Compound Assignment
```mermaid
graph TB
subgraph "Assignment Expression"
    AssignExpr["x.P += RHS"]
    TryResolveSetter["tryResolveSetterInvocation<br/>returns (CSharpMethod, baseType)"]
    LowerRhs["lowerSetterAssignmentRhs<br/>expands P += RHS"]
end

subgraph "Getter and Operator Resolution"
    TryResolveGetter["scope.tryResolveGetterInvocation<br/>finds get_P()"]
    StripOp["stripAssignmentFromOperator<br/>+= -> +"]
    OperatorCall["operatorCallNode<br/>plus(get_P(), RHS)"]
end

subgraph "Lowered Call"
    SetterCall["set_P(x, get_P() + RHS)<br/>CALL Node"]
end

AssignExpr --> TryResolveSetter
TryResolveSetter --> LowerRhs
LowerRhs --> TryResolveGetter
TryResolveGetter --> StripOp
StripOp --> OperatorCall
OperatorCall --> SetterCall
```

**Property Lowering Mechanism**: Properties are transformed into `get_` and `set_` prefixed methods [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:97-123](). Compound assignments like `P += RHS` are lowered into `set_P(get_P() + RHS)` using `lowerSetterAssignmentRhs` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:90-124]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstForExpressionsCreator.scala:47-137]()

### Extension Methods

C# extension methods are static methods that can be called as instance methods. The frontend resolves these using `tryResolveExtensionMethodInvocation` and `extensionsInScopeFor` in `CSharpScope` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:129-172]().

Title: Extension Method Resolution Workflow
```mermaid
graph TB
subgraph "Call Resolution"
    CallInvocation["x.DoStuff(arg)"]
    TryResolveMethod["tryResolveMethodInvocation<br/>searches normal scope"]
    FallbackExt["tryResolveExtensionMethodInvocation<br/>baseTypeFullName, callName, argTypes"]
end

subgraph "Scope Inspection"
    ExtensionsInScope["extensionsInScopeFor<br/>filters typesInScope"]
    MatchingExtMethod["matchingExtensionMethod<br/>checks isStatic, name, first param type"]
end

subgraph "Result"
    FoundExtension["Returns (CSharpMethod, typeName)"]
end

CallInvocation --> TryResolveMethod
TryResolveMethod -->|Not found| FallbackExt
FallbackExt --> ExtensionsInScope
ExtensionsInScope --> MatchingExtMethod
MatchingExtMethod --> FoundExtension
```

**Extension Method Resolution**: When a method call on an instance cannot be resolved normally, `CSharpScope.tryResolveExtensionMethodInvocation` searches `typesInScope` for static methods where the first parameter matches the receiver type [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:129-172]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:129-172]()

### Scope Management

The `CSharpScope` class manages variable, field, and type visibility throughout AST creation [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:14-17](). It extends `Scope` and `TypedScope` to track types in scope from program summaries and `using` directives [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:14-23]().

Key methods in `CSharpScope`:
- `tryResolveTypeReference`: Resolves type names, handling `Constants.This` and fully-qualified names [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:66-79]()
- `pushNewScope` / `popScope`: Manages stack operations and adds/removes types under namespaces [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:98-116]()
- `tryResolveGetterInvocation` / `tryResolveSetterInvocation`: Resolves property accessors [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:62-63](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:174-180]()

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/datastructures/CSharpScope.scala:14-189]()

## Implicit Usings and Dependency Resolution

C# projects often define implicit global usings in project files or compilation settings. The `ImplicitUsingsCollector` collects global imports from build files (`.csproj`), which are then added to the `CSharpProgramSummary` via `CSharpSrc2Cpg` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:46-50](). Furthermore, `DependencyPass` and `DependencyDownloader` fetch external dependencies and resolve their symbols for additional types when dependency downloading is enabled [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:54-60]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/CSharpSrc2Cpg.scala:46-60](), [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/utils/ImplicitUsingsCollector.scala:1-30]()

## Top-Level Statements

C# 9+ allows top-level statements outside any explicit class declaration. The frontend processes these in `AstCreator.astForTopLevelStatements` by wrapping them inside a fictitious class and main method (`Constants.TopLevelMainMethodName`) [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:58-131]().

Title: Top-Level Statement Wrapping
```mermaid
graph TB
subgraph "Compilation Unit"
    GlobalStmts["Global Statements (Top-Level)"]
end

subgraph "AstCreator Wrapping"
    ComposeClassName["composeTopLevelClassName(relativeFileName)"]
    CreateClassNode["NewTypeDecl for Program"]
    CreateMainMethod["NewMethod for <Main>$"]
end

subgraph "CPG Structure"
    TypeDeclNode["TYPE_DECL node"]
    MethodNode["METHOD node: <Main>$"]
    BlockNode["BLOCK node containing statements"]
end

GlobalStmts --> ComposeClassName
ComposeClassName --> CreateClassNode
CreateClassNode --> CreateMainMethod
CreateClassNode --> TypeDeclNode
CreateMainMethod --> MethodNode
MethodNode --> BlockNode
```

**Top-Level Statement Processing**: When `globalStatements` are present in a compilation unit, `AstCreator.astForCompilationUnit` invokes `astForTopLevelStatements` to construct an internal class and a static `&lt;Main&gt;$` method holding the statements [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:58-131]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreator.scala:58-131]()

## Type Resolution and Built-in Types

The frontend maps C# types using `nodeTypeFullName` in `AstCreatorHelper` [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala:127-191]() and built-in mappings (`BuiltinTypes.DotNetTypeMap`) [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala:263-313]().

Sources: [joern-cli/frontends/csharpsrc2cpg/src/main/scala/io/joern/csharpsrc2cpg/astcreation/AstCreatorHelper.scala:127-313]()

---

# Page: Python Frontend

# Python Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/pysrc2cpg/pythonGrammar.jj](joern-cli/frontends/pysrc2cpg/pythonGrammar.jj)
- [joern-cli/frontends/pysrc2cpg/src/main/java/io/joern/pythonparser/PositionToken.java](joern-cli/frontends/pysrc2cpg/src/main/java/io/joern/pythonparser/PositionToken.java)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/CodeToCpg.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/CodeToCpg.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/ContextStack.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/ContextStack.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/LineAndColumn.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/LineAndColumn.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Main.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Main.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeBuilder.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeBuilder.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeToCode.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeToCode.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2Cpg.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2Cpg.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2CpgOnFileSystem.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2CpgOnFileSystem.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitor.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitor.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitorHelpers.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitorHelpers.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/RedefinitionCalculator.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/RedefinitionCalculator.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/memop/MemoryOperationCalculator.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/memop/MemoryOperationCalculator.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/memop/ScopeNameCollection.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/memop/ScopeNameCollection.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/AstPrinter.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/AstPrinter.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/AstVisitor.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/AstVisitor.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/CharStreamImpl.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/CharStreamImpl.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/PyParser.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/PyParser.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/ast/Ast.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/ast/Ast.scala)
- [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/ast/AttributeProvider.scala](joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pythonparser/ast/AttributeProvider.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/AssignCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/AssignCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/CallCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/CallCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ClassCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ClassCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ClassRedefinitionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ClassRedefinitionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ComprehensionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ComprehensionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/FunctionDefCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/FunctionDefCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/FunctionRedefinitionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/FunctionRedefinitionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ImportCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ImportCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/MemberCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/MemberCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/MethodCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/MethodCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ModuleFunctionCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ModuleFunctionCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ParsingErrorHandlingTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ParsingErrorHandlingTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ReturnCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/ReturnCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/TemporaryVariableNameTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/TemporaryVariableNameTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/VariableReferencingCpgTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/cpg/VariableReferencingCpgTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/ImportsPassTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/passes/ImportsPassTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pythonparser/ParserTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pythonparser/ParserTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ConstClosurePass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ConstClosurePass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptImportResolverPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptImportResolverPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/JavaScriptTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ObjectPropertyCallLinker.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/jssrc2cpg/ObjectPropertyCallLinker.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/ImportsPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/ImportsPass.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/SwiftTypeRecovery.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/SwiftTypeRecovery.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableAsNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableAsNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/ModuleVariableTraversal.scala)

</details>



The Python frontend (`pysrc2cpg`) parses Python source code and converts it into Code Property Graph (CPG) representations. This document covers the Python-specific parsing logic using JavaCC, the `PythonAstVisitor` implementation, scope management via `ContextStack`, the imports pass, and integration with the type recovery system.

For information about the common CPG generation framework shared across all languages, see [x2cpg Framework](#2.1). For details about type recovery and inference systems, see [Type Recovery System](#2.2).

## Architecture Overview

The Python frontend follows a multi-stage compilation pipeline: filesystem scanning and input gathering via `Py2CpgOnFileSystem` and `Py2Cpg`, parsing through the JavaCC grammar into an AST, AST traversal and lowering via `PythonAstVisitor`, followed by AST-to-CPG building, import resolution, and iterative type recovery.

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TB
subgraph "InputSpace"
    PythonSource["PythonSourceFiles:.py"]
    Config["Py2CpgOnFileSystemConfig"]
end

subgraph "FrontendPipeline"
    FileSystem["Py2CpgOnFileSystem"]
    PyEngine["Py2Cpg"]
    Parser["PyParser:pythonGrammar.jj"]
end

subgraph "AstVisitorAndBuilders"
    Visitor["PythonAstVisitor"]
    Context["ContextStack"]
    Builder["NodeBuilder"]
end

subgraph "PostProcessingAndRecovery"
    Imports["ImportsPass"]
    TypeRec["PythonTypeRecovery"]
    CallLinker["XTypeHintCallLinker"]
end

PythonSource --> FileSystem
Config --> FileSystem
FileSystem --> PyEngine
PyEngine --> Parser
Parser --> Visitor
Visitor --> Context
Visitor --> Builder
Builder --> Imports
Imports --> TypeRec
TypeRec --> CallLinker
```
Sources: [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2CpgOnFileSystem.scala:56-103](), [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/Py2Cpg.scala:28-48](), [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitor.scala:32-132]()

## JavaCC Python Grammar and Parser

The Python frontend relies on a custom JavaCC-based parser defined in `pythonGrammar.jj` and exposed through `io.joern.pythonparser.PyParser`. 

- **Grammar Definition**: `joern-cli/frontends/pysrc2cpg/pythonGrammar.jj` defines the lexical and syntactic rules for Python, supporting both Python 2 and Python 3 constructs, indentation handling, parentheses tracking, and format string parsing.
- **Ambiguity Rewriting**: The parser handles dialect ambiguities, such as Python 2 vs Python 3 `print` statements, via methods like `printStatmentToPython2StyleRewrite()` inside `pythonGrammar.jj`.
- **AST Generation**: Parsing results in an AST data model rooted at `io.joern.pythonparser.ast.Module`, containing statements (`istmt`) and expressions (`iexpr`).

Sources: [joern-cli/frontends/pysrc2cpg/pythonGrammar.jj:1-106]()

## PythonAstVisitor and Node Generation

`PythonAstVisitor` extends `AstCreatorBase[ast.iast, PythonAstVisitor]` and serves as the main conversion engine, implementing a visitor pattern to traverse Python AST nodes and convert them to CPG representation.

### Diagram: Visitor and Node Generation Pipeline

```mermaid
graph LR
subgraph "InputASTNodes"
    Module["ast.Module"]
    FuncDef["ast.FunctionDef"]
    ClassDef["ast.ClassDef"]
    Assign["ast.Assign"]
end

subgraph "io.joern.pysrc2cpg.PythonAstVisitor"
    ConvertMod["convertModule"]
    ConvertFunc["convertFunctionDef"]
    ConvertClass["convertClassDef"]
    ConvertAssign["convertAssign"]
end

subgraph "io.joern.pysrc2cpg.NodeBuilder"
    MethodNode["NewMethod"]
    TypeDeclNode["NewTypeDecl"]
    CallNode["NewCall"]
end

Module --> ConvertMod --> MethodNode
FuncDef --> ConvertFunc --> MethodNode
ClassDef --> ConvertClass --> TypeDeclNode
Assign --> ConvertAssign --> CallNode
```
Sources: [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitor.scala:32-132](), [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeBuilder.scala:11-193]()

`PythonAstVisitor` works closely with `NodeBuilder` to instantiate CPG nodes (`NewMethod`, `NewTypeDecl`, `NewCall`, `NewIdentifier`, etc.) and `PythonAstVisitorHelpers` for complex lowering operations such as `try`/`except`/`finally` blocks, variable unpacking assignments, and desugared loops.

Sources: [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitor.scala:32-132](), [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/NodeBuilder.scala:11-193](), [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitorHelpers.scala:17-182]()

## ContextStack and Scope Management

`io.joern.pysrc2cpg.ContextStack` manages nested scoping contexts during AST traversal, handling Python's scoping rules (LEGB) and deferred identifier resolution.

- **MethodContext**: Tracks variables, reserved names, and temporary variable counters within function scopes.
- **ClassContext**: Manages scopes associated with `ast.ClassDef`.
- **SpecialBlockContext**: Handles comprehension variables and exception handlers.
- **Identifier Linking**: After visiting an AST, `ContextStack.createIdentifierLinks()` resolves `NewIdentifier` nodes to their corresponding `NewLocal` or parameter nodes via `REF` edges and captures closure bindings when global/nonlocal declarations are present.

Sources: [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/ContextStack.scala:27-192]()

## Imports Pass and Type Recovery Integration

### Imports Pass

Imports in Python are initially lowered to `__import__` call representations or special import assignment nodes by `PythonAstVisitor`. The imports pass (`io.joern.x2cpg.frontendspecific.pysrc2cpg.ImportsPass`) runs across the CPG to process import statements, generating appropriate `TAG` nodes that encode external module and symbol linkages.

Sources: [joern-cli/frontends/pysrc2cpg/src/main/scala/io/joern/pysrc2cpg/PythonAstVisitorHelpers.scala:93-134](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/ImportsPass.scala:1-40]()

### Integration with Type Recovery

Because Python is dynamically typed, `pysrc2cpg` integrates with `io.joern.x2cpg.frontendspecific.pysrc2cpg.PythonTypeRecovery` to perform iterative type propagation and method call resolution.

### Diagram: Type Recovery & Call Linking Flow

```mermaid
graph TB
subgraph "io.joern.x2cpg.frontendspecific.pysrc2cpg.PythonTypeRecovery"
    TypeRecoveryGen["PythonTypeRecoveryPassGenerator"]
    RecoveryPass["PythonTypeRecovery"]
    SymbolTable["SymbolTable"]
end

subgraph "ResolutionPasses"
    ImportVisit["visitImport"]
    AssignVisit["visitAssignments"]
    CallLinker["XTypeHintCallLinker"]
end

TypeRecoveryGen --> RecoveryPass
RecoveryPass --> SymbolTable
SymbolTable --> ImportVisit
SymbolTable --> AssignVisit
ImportVisit --> CallLinker
AssignVisit --> CallLinker
```
Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala:1-80](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:301-435]()

- **Pass Generation**: `PythonTypeRecoveryPassGenerator` configures iteration counts and dummy type generation for unresolved symbols.
- **Symbol Table**: Tracks possible types for variables, members, and call aliases using `LocalKey` hierarchies (`LocalVar`, `CallAlias`, `CollectionVar`).
- **Call Linking**: `XTypeHintCallLinker` resolves `dynamicTypeHintFullName` properties on calls, creating `CALL` edges to target methods or generating external stubs via `MethodStubCreator`.

Sources: [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/pysrc2cpg/PythonTypeRecovery.scala:1-80](), [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/frontend/XTypeRecovery.scala:301-435]()

---

# Page: Swift Frontend

# Swift Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForDeclSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForDeclSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForExprSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForExprSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForPatternSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForPatternSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSyntaxCollectionCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSyntaxCollectionCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForTypeSyntaxCreator.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForTypeSyntaxCreator.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstNodeBuilder.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstNodeBuilder.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/parser/SwiftJsonParser.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/parser/SwiftJsonParser.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/parser/SwiftNodeSyntax.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/parser/SwiftNodeSyntax.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/DependenciesPass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/DependenciesPass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ExtensionsPass.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ExtensionsPass.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/FullnameProvider.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/FullnameProvider.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/GsonTypeInfoReader.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/GsonTypeInfoReader.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala](joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/dataflow/DataFlowTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/dataflow/DataFlowTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AsyncTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AsyncTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AvailabilityQueryTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/AvailabilityQueryTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/BorrowExprTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/BorrowExprTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/BuiltinWordTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/BuiltinWordTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/CallTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/CallTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ConflictMarkersTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ConflictMarkersTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/CopyExprTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/CopyExprTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/DirectiveTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/DirectiveTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ForeachTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ForeachTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/GuardTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/GuardTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/GuardTopLevelTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/GuardTopLevelTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/InheritanceMultiModuleTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/InheritanceMultiModuleTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/LabeledParamSignatureTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/LabeledParamSignatureTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/MatchingPatternsTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/MatchingPatternsTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/SimpleAstCreationPassTest.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/SimpleAstCreationPassTest.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/StatementTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/StatementTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/SuperTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/SuperTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ToplevelLibraryTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/ToplevelLibraryTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/WhileTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/ast/WhileTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/dependency/DependenciesPassTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/dependency/DependenciesPassTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/inheritance/ClassExtensionWithCompilerTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/passes/inheritance/ClassExtensionWithCompilerTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/FullnameProviderTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/FullnameProviderTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/GsonTypeInfoReaderTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/GsonTypeInfoReaderTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/SwiftCompilerFullnameTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/SwiftCompilerFullnameTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/SwiftCompilerTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/utils/SwiftCompilerTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/Defines.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/frontendspecific/swiftsrc2cpg/Defines.scala)

</details>



The Swift frontend (`swiftsrc2cpg`) processes Swift source code to generate Code Property Graphs (CPGs). It parses syntax trees produced by Apple's Swift compiler tooling (via `SwiftAstGen` and `SwiftJsonParser`), transforms Swift-specific language constructs, and constructs CPG nodes representing program structure, control flow, data flow, and type relationships.

For information on the broader `x2cpg` framework providing shared utilities, see [x2cpg Framework](#2.1). For general type recovery systems, see [Type Recovery System](#2.2).

## Architecture Overview

The Swift frontend is organized around `AstCreator` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:21-37](), which coordinates multiple specialized AST creation traits and helper classes.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["SwiftSrc2Cpg"]
        Config["Config"]
        AstGen["AstGenRunner"]
    end
    
    subgraph "Parsing"
        SwiftJsonParser["SwiftJsonParser"]
        ParseResult["ParseResult"]
    end
    
    subgraph "Type Providers"
        SwiftTypesProvider["SwiftTypesProvider"]
        FullnameProvider["FullnameProvider"]
    end
    
    subgraph "AST Creation"
        AstCreator["AstCreator"]
        DeclCreator["AstForDeclSyntaxCreator"]
        ExprCreator["AstForExprSyntaxCreator"]
        StmtCreator["AstForStmtSyntaxCreator"]
        TypeCreator["AstForTypeSyntaxCreator"]
        PatternCreator["AstForPatternSyntaxCreator"]
        Helper["AstCreatorHelper"]
    end
    
    subgraph "Scope & Output"
        Scope["SwiftVariableScopeManager"]
        DiffGraph["DiffGraphBuilder"]
    end
    
    Main --> Config
    Main --> AstGen
    AstGen --> SwiftJsonParser
    SwiftJsonParser --> ParseResult
    ParseResult --> AstCreator
    
    Config --> SwiftTypesProvider
    SwiftTypesProvider --> FullnameProvider
    FullnameProvider --> AstCreator
    
    AstCreator --> DeclCreator
    AstCreator --> ExprCreator
    AstCreator --> StmtCreator
    AstCreator --> TypeCreator
    AstCreator --> PatternCreator
    AstCreator --> Helper
    AstCreator --> Scope
    
    DeclCreator --> DiffGraph
    ExprCreator --> DiffGraph
    StmtCreator --> DiffGraph
```
Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:17-57](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:21-37]()

## Frontend Pipeline

The execution flow through `SwiftSrc2Cpg.createCpg` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:21-56]() proceeds through parsing, AST creation, and post-processing passes:

```mermaid
graph LR
    subgraph "Execution Pipeline"
        Input["Swift Source Code"] --> AstGen["AstGenRunner"]
        AstGen --> JsonAST["JSON Syntax Trees"]
        JsonAST --> ParsePass["AstCreationPass"]
        ParsePass --> MetaPass["MetaDataPass"]
        MetaPass --> BuiltinPass["BuiltinTypesPass"]
        BuiltinPass --> TypeNodePass["SwiftTypeNodePass"]
        TypeNodePass --> DepPass["DependenciesPass"]
        DepPass --> ExtPass["ExtensionsPass"]
        ExtPass --> FinalPasses["ObjcCallFullNamePass & ClosureBindingsPass"]
    end
```
Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:21-56](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/AstCreationPass.scala:24-103]()

## AST Creator Components

`AstCreator` mixes in several traits to handle distinct grammatical categories of Swift syntax:

| Trait / Class | Responsibility | Key File |
|----------------|----------------|----------|
| `AstCreator` | Orchestrates traversal and root fake method creation | `io/joern/swiftsrc2cpg/astcreation/AstCreator.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:21-37]() |
| `AstForDeclSyntaxCreator` | Classes, structs, protocols, functions, variables | `io/joern/swiftsrc2cpg/astcreation/AstForDeclSyntaxCreator.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForDeclSyntaxCreator.scala:15-35]() |
| `AstForExprSyntaxCreator` | Expressions, closures, calls, member access | `io/joern/swiftsrc2cpg/astcreation/AstForExprSyntaxCreator.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForExprSyntaxCreator.scala:15-30]() |
| `AstForStmtSyntaxCreator` | Control flow, loops (`for`, `while`), `do-catch`, `guard` | `io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala:12-20]() |
| `AstCreatorHelper` | Type cleaning, string normalization, helper predicates | `io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala:14-121]() |
| `FullnameProvider` | Resolves fully qualified names using type maps | `io/joern/swiftsrc2cpg/utils/FullnameProvider.scala` |
| `SwiftTypesProvider` | Extracts compiler type data (`-dump-ast-format json`) | `io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala` [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala:26-97]() |

Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:21-37](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala:26-97]()

## Type Resolution: SwiftTypesProvider & FullnameProvider

When compiler integration is enabled, `SwiftTypesProvider` invokes `swiftc` with `-dump-ast` to generate JSON type information [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala:26-41](). 

`FullnameProvider` queries `SwiftFileLocalTypeMapping` to resolve precise declaration and type fullnames for AST nodes during generation [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:42](). Without compiler integration, `AstCreatorHelper.cleanType` normalizes raw syntax tokens into canonical CPG type names [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala:76-112]().

Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreator.scala:42](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala:76-112](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/utils/SwiftTypesProvider.scala:26-41]()

## Desugaring Transformations

### Guard and Optional-Binding Desugaring

`AstCreatorHelper` and statement creators handle complex control flow desugaring, notably `guard` statements and optional bindings (`if let`, `guard let`).

A `guard` statement is transformed into an inverted `if-else` control structure, ensuring continuation statements execute in the true branch while early exits occupy the false branch [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala:146-165]().

```mermaid
graph TD
    GuardStmt["GuardStmtSyntax<br/>guard let x = opt else { return }"] --> Transform["Inverted If-Else Transform"]
    Transform --> IfNode["CONTROL_STRUCTURE (IF)"]
    IfNode --> Condition["Condition / Optional Binding Check"]
    IfNode --> TrueBranch["Continuation Block"]
    IfNode --> FalseBranch["Else / Early Exit Block"]
```
Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstCreatorHelper.scala:146-165]()

### For-Loop Desugaring

Swift `for-in` loops are desugared into `while` loops with iterator calls and temporary variables [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala:87-170]().

Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/astcreation/AstForStmtSyntaxCreator.scala:87-170]()

## Extensions Pass

Swift extensions (`ExtensionDeclSyntax`) add properties, methods, and protocol conformances to existing types. The `ExtensionsPass` processes these collected extension members and inheritance mappings post-AST generation [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:39-47](), updating type declarations and method resolution tables.

```mermaid
graph LR
    ExtensionDecl["ExtensionDeclSyntax<br/>extension MyType : Protocol"] --> AstPass["AstCreationPass<br/>collects extension members & inherits"]
    AstPass --> ExtPass["ExtensionsPass<br/>merges members into TYPE_DECL"]
    ExtPass --> CPG["Updated CPG with Extension Methods & Protocols"]
```
Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:39-47](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/ExtensionsPass.scala]()

Sources: [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/SwiftSrc2Cpg.scala:39-47](), [joern-cli/frontends/swiftsrc2cpg/src/main/scala/io/joern/swiftsrc2cpg/passes/AstCreationPass.scala:30-41]()

---

# Page: Rust Frontend

# Rust Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODULE.bazel](MODULE.bazel)
- [joern-cli/frontends/rust2cpg/src/main/resources/application.conf](joern-cli/frontends/rust2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/Main.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/Main.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/AstCreator.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/ContextStack.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/ContextStack.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustFullNames.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustFullNames.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustVisitor.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustVisitor.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astgen/RustAstGenRunner.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astgen/RustAstGenRunner.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/parser/RustJsonParser.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/parser/RustJsonParser.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/astgen/RustAstGenRunnerTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/astgen/RustAstGenRunnerTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/parser/RustJsonParserTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/parser/RustJsonParserTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/AnnotationTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/AnnotationTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/CallTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/CallTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ControlStructureTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ControlStructureTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/DeclarationTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/DeclarationTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/EnumTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/EnumTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/FileTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/FileTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ForTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ForTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ImplTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/ImplTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/LiteralTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/LiteralTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MacroTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MacroTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MatchTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MatchTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MetaDataTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MetaDataTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MethodTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MethodTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/NamespaceBlockTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/NamespaceBlockTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/OperatorTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/OperatorTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/RangeTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/RangeTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/StructTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/StructTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TraitTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TraitTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TupleTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TupleTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TypeAliasTests.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/TypeAliasTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/testfixtures/Rust2CpgSuite.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/testfixtures/Rust2CpgSuite.scala)

</details>



## Purpose and Scope

The Rust frontend (`rust2cpg`) is responsible for analyzing Rust source code and translating it into a Code Property Graph (CPG). It integrates with an external parser binary (`rust_ast_gen`), parses JSON Abstract Syntax Trees (ASTs), maps them through a pattern-matching visitor infrastructure, manages lexical scopes via a context stack, computes Rust-specific fully qualified names (including traits and trait implementations), lowers compiler adjustments (such as implicit dereferences and borrows), and handles macro expansions.

---

## 1. Rust AstGen Integration (`RustAstGenRunner` & `rust_ast_gen`)

The frontend relies on the external `rust_ast_gen` tool (pinned via configuration properties such as `rust_ast_gen_version` in `joern-cli/frontends/rust2cpg/src/main/resources/application.conf:1-3`()) to traverse Rust source directories and emit detailed JSON representations of the syntax tree. 

`RustAstGenRunner` manages the invocation of this binary across different platforms, passing command-line flags and handling output directory resolution.

Diagram: AstGen Execution Flow
```mermaid
graph TD
    A["UserInputSourceDir"] --> B["Rust2Cpg.createCpg"]
    B --> C["io.joern.rust2cpg.astgen.RustAstGenRunner.run"]
    C -->|Executes binary| D["rust_ast_gen"]
    D -->|Writes JSON files| E["JsonOutputDirectory"]
    E --> F["io.joern.rust2cpg.parser.RustJsonParser.readFile"]
    
    subgraph "Code Entity Space"
      B["io.joern.rust2cpg.Rust2Cpg"]
      C["io.joern.rust2cpg.astgen.RustAstGenRunner"]
      F["io.joern.rust2cpg.parser.RustJsonParser"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/resources/application.conf:1-3`(), `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/AstCreator.scala:27-50`()

---

## 2. JSON Parsing (`RustJsonParser`)

Once `rust_ast_gen` produces JSON files, `RustJsonParser` deserializes them into strongly-typed Scala case classes defined under `RustNodeSyntax`. These nodes model Rust constructs such as `SourceFile`, `Fn`, `Struct`, `Enum`, `Impl`, `BinExpr`, and various adjustments or attributes.

Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustVisitor.scala:4-18()`

---

## 3. Visitor Dispatch (`RustVisitor`)

`RustVisitor` provides pattern-matching dispatch functions that map individual parsed AST node types to corresponding CPG generation methods. The visitor differentiates between top-level items (`visitItem`), statements (`visitStmt`), and expressions (`visitExpr`).

Diagram: Visitor Dispatch Flow
```mermaid
graph TD
    A["RustVisitor.visitSourceFile"] --> B["RustVisitor.visitItem"]
    B -->|Const, Enum, Fn| C["Create CPG Nodes"]
    B -->|Impl| D["RustVisitor.visitImpl"]
    B -->|MacroCall| E["RustVisitor.visitMacroCall"]
    A --> F["RustVisitor.astInFakeMethod"]
    
    subgraph "Code Entity Space"
      A["RustVisitor.visitSourceFile"]
      B["RustVisitor.visitItem"]
      D["RustVisitor.visitImpl"]
      E["RustVisitor.visitMacroCall"]
      F["RustVisitor.astInFakeMethod"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustVisitor.scala:22-72()`

---

## 4. Scoping and Context Management (`ContextStack`)

To correctly attribute methods, type declarations, local variables, and closures to their enclosing scopes, `AstCreator` utilizes a `ContextStack` (`io.joern.rust2cpg.astcreation.ContextStack`). 

The context stack maintains the nesting of modules, functions, and structures, ensuring that parent/child relationships (`astParentType`, `astParentFullName`) and variable references (`REF` edges) are resolved accurately.

Diagram: Context Management Flow
```mermaid
graph TD
    A["ContextStack.pushNamespace"] --> B["ContextStack.pushGlobalMethod"]
    B --> C["Enter Lexical Block"]
    C --> D["Track Local Variables"]
    D --> E["AstCreator.createAst"]
    
    subgraph "Code Entity Space"
      A["io.joern.rust2cpg.astcreation.ContextStack"]
      E["io.joern.rust2cpg.astcreation.AstCreator"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/AstCreator.scala:34-50()`

---

## 5. Full Name Resolution and Traits/Impls (`RustFullNames`)

`RustFullNames` computes fully qualified names following Rust path separation conventions (`crate::module::item`). For trait implementations, it constructs trait-associated full names using the specialized syntax `<implTypeFullName as traitTypeFullName>`.

Diagram: FullName Resolution
```mermaid
graph TD
    A["RustFullNames.composeRustFullName"] --> B["crate::module::item"]
    C["RustFullNames.traitImplFullName"] --> D["<implTypeFullName as traitTypeFullName>"]
    
    subgraph "Code Entity Space"
      A["RustFullNames.composeRustFullName"]
      C["RustFullNames.traitImplFullName"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustFullNames.scala:14-24()`

---

## 6. Adjustments Lowering

Rust expressions can undergo compiler adjustments such as automatic dereferencing (`Deref`), borrowing (`Borrow`), casting (`Cast`), or overloaded dereferencing (`OverloadedDeref`). 

`RustVisitor` inspects these adjustments on expression nodes and wraps or transforms the base expression AST accordingly via `lowerAdjustment`.

Diagram: Adjustment Lowering Pipeline
```mermaid
graph TD
    A["RustVisitor.visitExpr"] --> B["RustVisitor.dispatchVisitExpr"]
    B --> C["Extract adjustments.getOrElse(Nil)"]
    C --> D["RustVisitor.lowerAdjustment"]
    D --> E["Deref / Borrow / Cast / OverloadedDeref"]

    subgraph "Code Entity Space"
      A["RustVisitor.visitExpr"]
      B["RustVisitor.dispatchVisitExpr"]
      D["RustVisitor.lowerAdjustment"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/RustVisitor.scala:99-103()`

---

## 7. Macro Handling

Rust macros (`macro_rules!`, macro invocations, and attributes) are processed by expanding token trees and preserving outer macro call metadata for line and column mapping. When macro calls expand to multiple statements or expressions, they are flattened into the enclosing block context.

Diagram: Macro Expansion Handling
```mermaid
graph TD
    A["RustVisitor.visitMacroCall"] --> B["AstCreator.withMacroCall"]
    B --> C["Check isMacroExpanded"]
    C -->|Yes| D["AstCreator.line"]
    C -->|No| E["Inline Expanded AST Stmt / Expr"]

    subgraph "Code Entity Space"
      A["RustVisitor.visitMacroCall"]
      B["AstCreator.withMacroCall"]
      D["AstCreator.line"]
    end
```
Sources: `joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/astcreation/AstCreator.scala:37-97()`, `joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/passes/ast/MacroTests.scala:12-42()`

---

# Page: Go Frontend

# Go Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/gosrc2cpg/src/main/resources/application.conf](joern-cli/frontends/gosrc2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForExpressionCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForExpressionCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForFunctionsCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForFunctionsCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForGenDeclarationCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForGenDeclarationCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForLambdaCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForLambdaCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForMethodCallExpressionCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForMethodCallExpressionCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForPackageConstructorCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForPackageConstructorCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForPrimitivesCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForPrimitivesCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForStatementsCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForStatementsCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForTypeDeclCreator.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForTypeDeclCreator.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/Defines.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/Defines.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/DependencySrcProcessor.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/DependencySrcProcessor.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/InitialMainSrcProcessor.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/InitialMainSrcProcessor.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/datastructures/GoGlobal.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/datastructures/GoGlobal.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/model/GoMod.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/model/GoMod.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/AstCreationPass.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/BasePassForAstProcessing.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/BasePassForAstProcessing.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala)
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/PackageCtorCreationPass.scala](joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/PackageCtorCreationPass.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/AnonymousFuncDataflowTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/AnonymousFuncDataflowTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/ArrayDataflowTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/ArrayDataflowTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/OperatorDataflowTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/dataflow/OperatorDataflowTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/model/GoModTest.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/model/GoModTest.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/AnonymousFuncTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/AnonymousFuncTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/BuiltInMethodCallTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/BuiltInMethodCallTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/DownloadDependencyTest.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/DownloadDependencyTest.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/ExpressionsTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/ExpressionsTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/FileTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/FileTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/GlobalVariableAndConstantTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/GlobalVariableAndConstantTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MethodCallTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MethodCallTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MethodTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/MethodTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/NamespaceBlockTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/NamespaceBlockTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/SwitchTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/SwitchTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeDeclMembersAndMemberMethodsTest.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeDeclMembersAndMemberMethodsTest.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeDeclMethodCallTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeDeclMethodCallTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeFullNameTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/passes/ast/TypeFullNameTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/testfixtures/GoCodeToCpgSuite.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/testfixtures/GoCodeToCpgSuite.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/ParameterIndexCompatPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/ParameterIndexCompatPass.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/Overlays.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/Overlays.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/AssignmentTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/AssignmentTraversal.scala)

</details>



## Purpose and Scope
This document details the architecture and implementation of `gosrc2cpg`, the Go language frontend for Joern. It explains how source code is parsed into JSON using `goastgen`, mapped to parser AST nodes via `ParserAst`, translated into Code Property Graph (CPG) structures using modular `AstCreator` traits, managed globally through `GoGlobal`, and augmented with package constructors and downloaded dependencies.

---

## 1. Architecture and Pipeline (`GoSrc2Cpg` and `goastgen`)

The entry point for the Go frontend is the `GoSrc2Cpg` class, which extends `X2CpgFrontend` [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:19](). It manages temporary directories, executes metadata creation passes, invokes the external `goastgen` AST generator binary, and coordinates multi-pass analysis.

The pipeline execution flow initializes a new empty CPG, extracts module information via `GoModHelper`, processes the main source files, handles global package variables, downloads dependencies if requested, and builds the complete CPG via `AstCreationPass` [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:26-56]().

### Pipeline Execution Flow
```mermaid
graph TD
    A["GoSrc2Cpg.createCpg"] --> B["MetaDataPass"]
    B --> C["GoAstGenRunner.executeForGo"]
    C --> D["GoModHelper"]
    D --> E["InitialMainSrcPass"]
    E --> F{"Package-level vars?"}
    F -- "Yes" --> G["PackageCtorCreationPass"]
    F -- "No" --> H{"fetchDependencies?"}
    G --> H
    H -- "Yes" --> I["DownloadDependenciesPass"]
    H -- "No" --> J["AstCreationPass"]
    I --> J
    J --> K["Cpg"]

    subgraph "Code Entity Space"
    A --- L["io.joern.gosrc2cpg.GoSrc2Cpg"]
    B --- M["io.joern.x2cpg.passes.frontend.MetaDataPass"]
    C --- N["io.joern.gosrc2cpg.utils.GoAstGenRunner"]
    D --- O["io.joern.gosrc2cpg.model.GoModHelper"]
    E --- P["io.joern.gosrc2cpg.passes.InitialMainSrcPass"]
    G --- Q["io.joern.gosrc2cpg.passes.PackageCtorCreationPass"]
    I --- R["io.joern.gosrc2cpg.passes.DownloadDependenciesPass"]
    J --- S["io.joern.gosrc2cpg.passes.AstCreationPass"]
    end
```
Sources: [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:19-60]()

---

## 2. Parser AST Mapping (`ParserAst` and `GoAstJsonParser`)

`gosrc2cpg` consumes JSON AST representations emitted by `goastgen`. The `ParserAst` object defines Scala trait representations for Go AST nodes such as `BinaryExpr`, `AssignStmt`, `FuncDecl`, `GenDecl`, `BasicLit`, and `Ident` [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala:7-71]().

The `fromString` method dynamically maps Go AST type strings (e.g., `ast.FuncDecl`) to corresponding Scala singleton objects using reflection, defaulting to `NotHandledType` for unrecognized nodes [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala:11-20](). `ParserKeys` defines string constants corresponding to JSON keys in the parser output (e.g., `ParserKeys.NodeType`, `ParserKeys.Decls`, `ParserKeys.Body`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala:73-121]().

Sources: [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/parser/ParserAst.scala:7-121]()

---

## 3. AST Creation System (`AstCreator` and Traits)

The core translation logic resides in `AstCreator`, which extends `AstCreatorBase` and mixes in specialized traits covering different language constructs [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:20-40]().

### AstCreator Trait Composition
```mermaid
graph TD
    A["AstCreator"] --> B["AstCreatorHelper"]
    A --> C["AstForGenDeclarationCreator"]
    A --> D["AstForExpressionCreator"]
    A --> E["AstForFunctionsCreator"]
    A --> F["AstForPrimitivesCreator"]
    A --> G["AstForStatementsCreator"]
    A --> H["AstForTypeDeclCreator"]
    A --> I["AstForMethodCallExpressionCreator"]

    subgraph "Code Entity Space"
    A --- J["io.joern.gosrc2cpg.astcreation.AstCreator"]
    B --- K["io.joern.gosrc2cpg.astcreation.AstCreatorHelper"]
    C --- L["io.joern.gosrc2cpg.astcreation.AstForGenDeclarationCreator"]
    D --- M["io.joern.gosrc2cpg.astcreation.AstForExpressionCreator"]
    E --- N["io.joern.gosrc2cpg.astcreation.AstForFunctionsCreator"]
    F --- O["io.joern.gosrc2cpg.astcreation.AstForPrimitivesCreator"]
    G --- P["io.joern.gosrc2cpg.astcreation.AstForStatementsCreator"]
    H --- Q["io.joern.gosrc2cpg.astcreation.AstForTypeDeclCreator"]
    I --- R["io.joern.gosrc2cpg.astcreation.AstForMethodCallExpressionCreator"]
    end
```
Sources: [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:20-40]()

### Translation Unit and Scoping
`AstCreator.createAst()` reads the parsed JSON and starts translation at the root translation unit (`astForTranslationUnit`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:56-62](). For each file, a fake global method is created (`methodNode`) with a `MODULE` modifier, enclosing all package-level declarations and statements [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:64-98]().

Variable and parameter scopes are maintained using a stack-based `Scope` implementation (`io.joern.x2cpg.datastructures.Scope`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:45](). Identifiers resolve either to local variables/parameters via scope lookup or to package-level fields (`astForPackageGlobalFieldAccess`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstForPrimitivesCreator.scala:67-83]().

### Node Caching and Helpers
`AstCreatorHelper` caches parser node info structures in a `TreeMap` keyed by `node_id` to ensure efficient retrieval during AST traversal and reference resolution (`createParserNodeInfo`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala:16-65](). It also computes line-number code snippets and resolves modifiers (export status based on uppercase/lowercase initial letters) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala:94-137]().

Sources: 
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreator.scala:20-115]()
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala:14-171]()

---

## 4. Shared State and Module Management (`GoGlobal` and `GoModHelper`)

* `GoGlobal`: Manages global shared state across multiple files and dependency analysis passes. It tracks method metadata signatures, package-level variable/constant ASTs, and namespace mappings.
* `GoModHelper`: Parses `go.mod` files to determine module names, root paths, and external dependency definitions.

Sources: 
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:35-50]()
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/astcreation/AstCreatorHelper.scala:148-166]()

---

## 5. Package Constructors and Dependency Resolution

### Package-Level Initializers
When package-level variables or constants contain initializers, `GoSrc2Cpg` invokes `PackageCtorCreationPass` if `goGlobal.pkgLevelVarAndConstantAstMap` is non-empty [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:45-47](). This synthesizes package initialization functions to execute global assignments prior to entry points.

### Dependency Download Passes
When `config.fetchDependencies` is enabled, `DownloadDependenciesPass` executes:
1. Initializes a temporary Go module (`go mod init joern.io/temp`) [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala:25-29]().
2. Iterates over active dependencies and runs `go get` [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala:30-43]().
3. Uses a background `DependencyProcessorQueue` thread to parse downloaded dependency source trees in `GOPATH/pkg/mod` and apply `DependencySrcProcessorPass` [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala:53-96]().

Sources: 
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/GoSrc2Cpg.scala:48-52]()
- [joern-cli/frontends/gosrc2cpg/src/main/scala/io/joern/gosrc2cpg/passes/DownloadDependenciesPass.scala:19-97]()

---

# Page: Bytecode and Binary Frontends

# Bytecode and Binary Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [console/src/main/scala/io/joern/console/cpgcreation/AbapSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/AbapSrcCpgGenerator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/AccessPathUsage.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/AccessPathUsage.scala)
- [joern-cli/frontends/abap2cpg/README.md](joern-cli/frontends/abap2cpg/README.md)
- [joern-cli/frontends/abap2cpg/architecture.md](joern-cli/frontends/abap2cpg/architecture.md)
- [joern-cli/frontends/abap2cpg/src/main/resources/application.conf](joern-cli/frontends/abap2cpg/src/main/resources/application.conf)
- [joern-cli/frontends/abap2cpg/src/main/scala/io/joern/abap2cpg/parser/AbapAstGenRunner.scala](joern-cli/frontends/abap2cpg/src/main/scala/io/joern/abap2cpg/parser/AbapAstGenRunner.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/FullNameUniquenessPass.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/passes/FullNameUniquenessPass.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/ReachingDefTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/ReachingDefTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/FullNameUniquenessPassTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/FullNameUniquenessPassTests.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/Ghidra2Cpg.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/Ghidra2Cpg.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/FunctionPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/FunctionPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/JumpPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/JumpPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/LiteralPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/LiteralPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/MetaDataPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/MetaDataPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/NamespacePass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/NamespacePass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/PCodePass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/PCodePass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/arm/ArmFunctionPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/arm/ArmFunctionPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/LoHiPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/LoHiPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsFunctionPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsFunctionPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsReturnEdgesPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsReturnEdgesPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/ReturnEdgesPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/ReturnEdgesPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/X86FunctionPass.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/X86FunctionPass.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/processors/X86Processor.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/processors/X86Processor.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/utils/PCodeMapper.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/utils/PCodeMapper.scala)
- [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/utils/Utils.scala](joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/utils/Utils.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/CallArgumentsTest.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/CallArgumentsTest.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/DataFlowThroughLoHiRegistersTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/DataFlowThroughLoHiRegistersTests.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/FileTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/FileTests.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/NamespaceBlockTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/NamespaceBlockTests.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Jimple2Cpg.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Jimple2Cpg.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Main.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Main.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/AstCreationPass.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/DeclarationRefPass.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/DeclarationRefPass.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/SootAstCreationPass.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/SootAstCreationPass.scala)
- [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/util/ProgramHandlingUtil.scala](joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/util/ProgramHandlingUtil.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/CfgTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/CfgTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/ConstructorInvocationTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/ConstructorInvocationTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/EnumTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/EnumTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/FileTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/FileTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/LocalTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/LocalTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodParameterTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodParameterTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodReturnTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodReturnTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/MethodTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/NamespaceBlockTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/NamespaceBlockTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SpecialOperatorTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SpecialOperatorTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/StaticCallGraphTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/StaticCallGraphTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SwitchTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SwitchTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SynchronizedTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/SynchronizedTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/dataflow/OperatorTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/dataflow/OperatorTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/unpacking/JarUnpackingTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/unpacking/JarUnpackingTests.scala)
- [joern-cli/frontends/rust2cpg/src/test/resources/log4j2-test.xml](joern-cli/frontends/rust2cpg/src/test/resources/log4j2-test.xml)
- [joern-cli/src/main/resources/scripts/binary/gadgets.sc](joern-cli/src/main/resources/scripts/binary/gadgets.sc)
- [joern-cli/src/universal/abap2cpg](joern-cli/src/universal/abap2cpg)
- [joern-cli/src/universal/abap2cpg.bat](joern-cli/src/universal/abap2cpg.bat)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CallGraphGenerator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CallGraphGenerator.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CdgGenerator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CdgGenerator.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CfgGenerator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/CfgGenerator.scala)

</details>



This page details the implementation of Joern's bytecode and binary analysis frontends—specifically `jimple2cpg` for Java bytecode and APK analysis, `ghidra2cpg` for multi-architecture native binary analysis using Ghidra, and an overview of the ABAP frontend (`abap2cpg`). These frontends bridge compiled artifacts or specialized enterprise languages into the Code Property Graph (CPG) framework.

---

## 1. jimple2cpg: Java Bytecode and Archive Unpacking

The `jimple2cpg` frontend converts compiled Java bytecode (`.class`, `.jar`, `.war`, `.apk`, `.dex`) into the CPG. Rather than analyzing raw bytecode instructions directly, it leverages the Soot bytecode analysis framework to transform bytecode into Jimple, a typed three-address intermediate representation.

### Architecture and Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        Input["ArchiveAndClassFiles<br/>.jar, .class, .apk"]
    end
    
    subgraph "io.joern.jimple2cpg"
        ProgramHandling["ProgramHandlingUtil<br/>loadClassFiles / extractClassesInPackageLayout"]
        JimpleFrontend["Jimple2Cpg.scala<br/>sootLoad / sootLoadApk"]
        SootEngine["SootFramework<br/>Scene.v().loadClassAndSupport"]
        AstCreationPass["AstCreationPass.scala<br/>AstCreator"]
    end
    
    subgraph "Storage / CPG"
        CPG["Cpg<br/>Code Property Graph"]
    end
    
    Input --> ProgramHandling
    ProgramHandling --> JimpleFrontend
    JimpleFrontend --> SootEngine
    SootEngine --> AstCreationPass
    AstCreationPass --> CPG
```

**jimple2cpg Processing Pipeline**

**Sources:** [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Jimple2Cpg.scala:27-160](), [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/util/ProgramHandlingUtil.scala:20-179]()

### Key Classes and Functions

- **`io.joern.jimple2cpg.Jimple2Cpg`**: The core frontend driver extending `X2CpgFrontend`. It configures Soot options via `configureSoot`, manages temporary directories, and invokes either `AstCreationPass` or `SootAstCreationPass` depending on whether the input is an APK/DEX or standard Java class files/JARs [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Jimple2Cpg.scala:27-160]().
- **`io.joern.jimple2cpg.util.ProgramHandlingUtil`**: Responsible for recursive archive extraction (`unfoldArchives`), validating ZIP files (`isValidZipFile`), preventing zip-slip vulnerabilities (`isZipSlip`), and preserving package directory layouts (`extractClassesToTmp`) [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/util/ProgramHandlingUtil.scala:20-179]().
- **`io.joern.jimple2cpg.passes.AstCreationPass`**: A parallel CPG pass (`ForkJoinParallelCpgPassWithAccumulator`) that loads classes via `Scene.v().loadClassAndSupport` and delegates AST generation to `AstCreator` [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/AstCreationPass.scala:25-78]().

**Sources:** [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/Jimple2Cpg.scala:27-160](), [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/util/ProgramHandlingUtil.scala:20-179](), [joern-cli/frontends/jimple2cpg/src/main/scala/io/joern/jimple2cpg/passes/AstCreationPass.scala:25-78]()

---

## 2. ghidra2cpg: Binary Analysis via Ghidra

The `ghidra2cpg` frontend embeds the NSA's Ghidra reverse engineering engine to parse, disassemble, and decompile native executables (ELF, PE, Mach-O) across architectures such as x86, x86-64, ARM, AARCH64, and MIPS.

### Architecture and Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        Binary["NativeBinaryFile<br/>ELF, PE, Mach-O"]
    end
    
    subgraph "io.joern.ghidra2cpg"
        GhidraDriver["Ghidra2Cpg.scala<br/>createCpg / GhidraProject"]
        ProcessorRouter["ProcessorDispatcher<br/>MIPS / AARCH64 / X86"]
        FunctionPasses["FunctionPass implementations<br/>MipsFunctionPass / ArmFunctionPass / X86FunctionPass"]
        PCode["PCodeMapper.scala<br/>PCodeOp translation"]
    end
    
    subgraph "Storage / CPG"
        CPG["Cpg<br/>Code Property Graph"]
    end
    
    Binary --> GhidraDriver
    GhidraDriver --> ProcessorRouter
    ProcessorRouter --> FunctionPasses
    FunctionPasses --> PCode
    PCode --> CPG
```

**ghidra2cpg Processing Pipeline**

**Sources:** [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/Ghidra2Cpg.scala:33-152](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/FunctionPass.scala:23-29]()

### Key Classes and Functions

- **`io.joern.ghidra2cpg.Ghidra2Cpg`**: Initializes headless Ghidra via `initGhidra`, loads target binaries into a temporary `GhidraProject`, triggers auto-analysis, and routes processing to architecture-specific passes [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/Ghidra2Cpg.scala:33-152]().
- **`io.joern.ghidra2cpg.passes.FunctionPass`**: An abstract base class extending `ForkJoinParallelCpgPass[Function]` that iterates over program functions, resolves local variables, parameters, and instruction boundaries [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/FunctionPass.scala:23-29]().
- **Architecture-Specific Passes**:
  - `io.joern.ghidra2cpg.passes.x86.X86FunctionPass`: Handles x86 control flow structures, conditional/unconditional jumps (`JMP`), and return edge insertion [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/X86FunctionPass.scala:14-68]().
  - `io.joern.ghidra2cpg.passes.arm.ArmFunctionPass`: Constructs method nodes, blocks, and parameter binding for ARM/AARCH64 binaries [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/arm/ArmFunctionPass.scala:13-43]().
  - `io.joern.ghidra2cpg.passes.mips.MipsFunctionPass`: Resolves register nodes, constants, and MIPS-specific PCode operations [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsFunctionPass.scala:21-28]().
- **`io.joern.ghidra2cpg.utils.PCodeMapper`**: Maps Ghidra intermediate PCode operations (`PCodeOp`) to standard CPG operator calls (e.g., `<operator>.assignment`, `<operator>.addition`, `<operator>.division`).
- **`io.joern.ghidra2cpg.processors.X86Processor`**: Maps native x86 instruction mnemonics to semantic operator strings (e.g., `ADD` -> `<operator>.incBy`, `MOV` -> `<operator>.assignment`) [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/processors/X86Processor.scala:5-161]().

**Sources:** [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/Ghidra2Cpg.scala:33-152](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/FunctionPass.scala:23-29](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/x86/X86FunctionPass.scala:14-68](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/arm/ArmFunctionPass.scala:13-43](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/passes/mips/MipsFunctionPass.scala:21-28](), [joern-cli/frontends/ghidra2cpg/src/main/scala/io/joern/ghidra2cpg/processors/X86Processor.scala:5-161]()

---

## 3. ABAP Frontend (`abap2cpg`)

The ABAP frontend parses SAP Advanced Business Application Programming source files into CPG nodes. It adapts the standard `x2cpg` infrastructure to handle enterprise-specific syntax structures, modularization units (reports, function groups, classes), and database open-SQL statements, integrating them into the uniform query and dataflow analysis engine via underlying parser wrappers.

**Sources:** [joern-cli/frontends/abap2cpg/architecture.md]()

---

## Summary Table

| Frontend | Target Artifact | Core Engine / Library | Key CPG Output Features |
|----------|-----------------|----------------------|-------------------------|
| **jimple2cpg** | `.class`, `.jar`, `.apk` | Soot Framework [joern-cli/frontends/jimple2cpg/build.sbt:11]() | Typed 3-address Jimple representation, package layout recovery |
| **ghidra2cpg** | ELF, PE, Mach-O binaries | Ghidra Decompiler [project/Versions.scala:19]() | PCode operator mapping, architecture-specific function passes |
| **abap2cpg** | ABAP source files (`.abap`) | ABAP Parser | Enterprise application structures, Open SQL dataflows |

**Sources:** [joern-cli/frontends/jimple2cpg/build.sbt:11](), [project/Versions.scala:19]()

---

# Page: Query Language and Analysis Engines

# Query Language and Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala)

</details>



Joern's query language and analysis engines form the core interface for querying, analyzing, and transforming Code Property Graphs (CPGs). Built as a Scala-based Domain Specific Language (DSL), the query layer enables concise static analysis, interprocedural dataflow tracking, program slicing, and multi-format visualization. 

---

## 4.1 semanticcpg Traversal DSL

The `semanticcpg` library provides the foundational CPG traversal DSL used in Joern's interactive REPL and analysis scripts. It extends the raw graph representation generated by language frontends with a rich set of traversal steps, node extensions, and helper utilities. Implicits defined in `semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala` automatically convert generated node types (such as `Method`, `Call`, `Identifier`, and `Local`) into extended traversal wrappers (`MethodMethods`, `CallMethods`, `IdentifierMethods`, `LocalMethods`) [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:34-51]().

Starter steps like `cpg.method`, `cpg.call`, and custom starters defined in `NodeTypeStarters` provide entry points into the graph [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:14-92](). Node methods such as `CfgNodeMethods` and `AstNodeMethods` enable fine-grained navigation through AST, CFG, and control structures [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:15-161](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:10-145]().

For details on `NodeTypeStarters`, custom node methods, and traversal extensions for operators, types, and code dumping utilities, see [semanticcpg Traversal DSL](#4.1).

### Traversal DSL Node Extensions

```mermaid
graph TD
    UserQuery[""NaturalLanguageQuery: cpg.method("foo").call""] --> Implicits[""ImplicitConversion: package.scala""]
    Implicits --> AstNodeExt[""AstNodeMethods [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:10-145]()""]
    Implicits --> MethodExt[""MethodMethods [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:40]()""]
    Implicits --> CallExt[""CallMethods [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:42]()""]
    Implicits --> IdentExt[""IdentifierMethods [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:47]()""]
    
    AstNodeExt --> FlatgraphNode[""Flatgraph Underlying StoredNode""]
    MethodExt --> FlatgraphNode
    CallExt --> FlatgraphNode
    IdentExt --> FlatgraphNode
```
*Sources: `semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala`, `semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala`*

---

## 4.2 Dataflow Engine

The `dataflowengineoss` package implements interprocedural dataflow analysis on top of the semantic CPG. It computes reaching definitions via components such as `DdgGenerator` and `ReachingDefProblem`, evaluates tracking queries using `Engine`, `TaskCreator`, and `TaskSolver`, and enforces flow restrictions defined via grammar files like `Semantics.g4`. 

Implicit conversions in `dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala` bridge standard graph nodes to extended dataflow paths and filters like `PassesExt` [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala:11-43]().

For information on reaching definitions, edge validation, flow semantics, path rendering, and access paths, see [Dataflow Engine](#4.2).

### Dataflow Analysis Architecture

```mermaid
graph TD
    QueryEngine[""DataflowQuery: cpg.call.arithmetic.flows""] --> TaskCreator[""TaskCreator & TaskSolver""]
    TaskCreator --> DdgGen[""DdgGenerator & ReachingDefProblem""]
    DdgGen --> SemanticsParser[""SemanticsParser: Semantics.g4""]
    SemanticsParser --> PathRenderer[""PathRenderer & PassesExt [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala:31-43]()""]
```
*Sources: `dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala`*

---

## 4.3 Export, Slicing and Visualization

Joern provides extensive facilities for exporting CPG layers and intermediate representations into visual or interchange formats. These include DOT graph generators for Abstract Syntax Trees (AST), Control Flow Graphs (CFG), Control Dependence Graphs (CDG), Data Dependence Graphs (DDG), call graphs, and type hierarchies, as well as program slicing utilities (`DataFlowSlicing`, `UsageSlicing`), vectorization encoders (`JoernVectors`), and SARIF conversion modules.

For detailed documentation on graph serialization, slicing passes, and reporting formats, see [Export, Slicing and Visualization](#4.3).

---

# Page: semanticcpg Traversal DSL

# semanticcpg Traversal DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/scan/package.scala](console/src/main/scala/io/joern/console/scan/package.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CodeDumperTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CodeDumperTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/OffsetTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/OffsetTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeSteps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeSteps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/importresolver/ResolvedImportAsTagTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/importresolver/ResolvedImportAsTagTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/Implicits.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/Implicits.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/OpNodes.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/OpNodes.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/README.md](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/README.md)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/nodemethods/ModuleVariableAsNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/nodemethods/ModuleVariableAsNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/nodemethods/ModuleVariableMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/modulevariable/nodemethods/ModuleVariableMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/IdentifierMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/IdentifierMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/LiteralMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/LiteralMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/LocalMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/LocalMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodParameterInMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodParameterInMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodParameterOutMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodParameterOutMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodRefMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodRefMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodReturnMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodReturnMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/NodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/NodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/StoredNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/StoredNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/OpNodes.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/OpNodes.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/nodemethods/OpAstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/nodemethods/OpAstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/nodemethods/TargetMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/operatorextension/nodemethods/TargetMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/CallTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/CallTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/propertyaccessors/SourceCodeAccessors.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/propertyaccessors/SourceCodeAccessors.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/testing/DummyNode.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/testing/DummyNode.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/testing/MockCpg.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/testing/MockCpg.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala)

</details>



This page documents the internal architecture and implementation of the `semanticcpg` Traversal Domain Specific Language (DSL). The traversal DSL provides the primary query interface for Joern, allowing static analysis scripts and interactive REPL users to query Code Property Graphs (CPGs) efficiently. It is built on top of underlying graph storage engines (OverflowDB/Flatgraph) and defines starter points, step extensions, node method wrappers, operator extensions, code dumping utilities, and graph validation passes.

---

## 1. NodeTypeStarters and Entry Points

The entry point for any CPG query is the `Cpg` instance. `NodeTypeStarters` provides the initial traversal steps that anchor queries into the graph by exposing collections of core node types such as methods, parameters, calls, and control structures.

Key starter methods defined in `NodeTypeStarters` include:
- `argument`: Traverses to all actual parameters (`Expression` nodes passed into calls) [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:16-20]().
- `parameter`: Traverses to all formal input parameters (`MethodParameterIn` nodes) [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:71-74]().
- Control structure starters such as `break`, `continue`, `ifBlock`, `whileBlock`, `tryBlock`, and `switchBlock`, which filter `ControlStructure` nodes by their respective types [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:25-90]().
- `methodRefWithName(name: String)`: Disambiguates method references by filtering on the referenced method's name [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:68-69]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["QueryEntryNode"] --> B["AllArguments"]
        A --> B2["FormalParameters"]
        A --> B3["ControlStructures"]
    end
    subgraph "Code Entity Space"
        C["Cpg"] --> D["NodeTypeStarters"]
        D --> E["NodeTypeStarters.argument"]
        D --> F["NodeTypeStarters.parameter"]
        D --> G["NodeTypeStarters.ifBlock"]
    end
    B --> E
    B2 --> F
    B3 --> G
```

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:1-92]()

---

## 2. Node Methods and Traversal Extensions

Traversal extensions enrich underlying CPG nodes with domain-specific methods. When users invoke methods on node iterators or single nodes, implicit conversions map them to extension classes like `CallMethods`, `CfgNodeMethods`, `AstNodeMethods`, and `MethodMethods` [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:32-51]().

### Call Methods (`CallMethods`)
`CallMethods` handles call dispatch characteristics, receiver objects, arguments, and expression classification:
- Dispatch checks: `isStatic`, `isDynamic`, and `isInline` inspect the `dispatchType` property against `DispatchTypes` [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala:17-25]().
- Arguments: `argument`, `arguments(index)`, and `arguments(pattern)` extract actual parameter expressions [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala:29-41]().
- Operator Classification: `isAssignment`, `isArithmetic`, `isArrayAccess`, and `isFieldAccess` check `methodFullName` against known operator sets to cast calls into specialized operator node types [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala:55-65]().

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala:1-66]()

### Control Flow Graph Node Methods (`CfgNodeMethods`)
`CfgNodeMethods` provides navigation over the Control Flow Graph (CFG) and dependency structures:
- `cfgNext` and `cfgPrev`: Traverse direct or n-step CFG successors and predecessors [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:18-40]().
- Control Dependencies & Domination: `controlledBy`, `controls`, `dominatedBy`, `dominates`, `postDominatedBy`, and `postDominates` perform exhaustive graph expansions over CDG and domination edges [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:42-88]().
- Enclosing Method Resolution: The `method` method resolves the enclosing `Method` for any `CfgNode` (expressions, parameters, jump targets, annotations) by navigating containment edges or AST parents [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:110-126]().

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:1-161]()

### Abstract Syntax Tree Node Methods (`AstNodeMethods`)
`AstNodeMethods` provides structural tree inspections:
- Type checks: `isControlStructure`, `isIdentifier`, `isCall`, `isExpression`, `isLocal`, `isMethod`, etc., provide fast runtime type checks [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:12-49]().
- Tree Navigation: `astParent`, `astChildren`, `astSiblings`, and `ast` navigate parent-child relationships ordered by the `order` property [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:67-90]().
- Source Code Resolution: `sourceCode` uses file content offsets or falls back to the node's `code` attribute [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:103-111]().

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:1-145]()

### Method Methods (`MethodMethods`)
`MethodMethods` provides method-level analysis utilities:
- Scope and Body: `body`, `local`, `topLevelExpressions`, and `annotation` traverse method internals [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala:10-24]().
- Ordering: `postOrder` and `reversePostOrder` compute linear traversals of method CFG nodes [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala:45-57]().
- Stubs: `isStub` checks whether a method contains only a `MethodReturn` node in its CFG out-set [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala:61-62]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["CheckIfCallIsStatic"] --> M1["CallMethods.isStatic"]
        N2["TraverseCfgSuccessors"] --> M2["CfgNodeMethods.cfgNext"]
        N3["FindAstParentNode"] --> M3["AstNodeMethods.astParent"]
        N4["RetrieveMethodBody"] --> M4["MethodMethods.body"]
    end
    subgraph "Code Entity Space"
        M1 --> E1["DispatchTypes.STATIC_DISPATCH"]
        M2 --> E2["_cfgOutEdgeExpansion"]
        M3 --> E3["_astInEdgeLoneElement"]
        M4 --> E4["BlockNodeViaContainsAst"]
    end
```

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CallMethods.scala:1-66](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:1-161](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala:1-145](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/MethodMethods.scala:1-85]()

---

## 3. Traversal Execution, Output Formats and Serialization

Traversals are evaluated lazily via Scala iterators. The base class `Steps[A]` defines execution operators such as `exec()`, `toList`, `toBuffer()`, `toStream()`, and conversion helpers [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala:21-43]().

- **Pretty Printing (`p`)**: Renders traversal results using implicit `Show[A]` instances, supporting custom pretty-printing or default node representation (`(label,id): properties`) [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala:51-52]() [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:165-174]().
- **JSON Serialization (`toJson`, `toJsonPretty`)**: Serializes CPG nodes and product objects using `JsonRenderer`, including node labels (`_label`) and IDs (`_id`) for stored nodes [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala:65-77,90-97]().
- **Location Information (`LocationInfo`, `LazyLocation`)**: Maps graph nodes back to source code locations (filename, line number, method name, class name, and package name) for reporting [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala:11-22,66-104]().

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala:1-112](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala:1-166]()

---

## 4. Code Dumping Utilities

The `CodeDumper` object (`io.shiftleft.semanticcpg.codedumper.CodeDumper`) bridges graph nodes back to physical source code files, supporting interactive debugging and vulnerability report generation.

- **Supported Languages**: Explicitly supports languages including C, CSharpSrc, NewC, Ghidra, Java, JavaSrc, JsSrc, SwiftSrc, and Rust [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:18-29]().
- **Dump Flow**:
  1. Resolves the enclosing `Method`, `Expression`, or `Local` from the target node [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:60-65]().
  2. Extracts raw source lines using line numbers (`lineNumber` and `lineNumberEnd`) or file offset slicing [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:68-87]().
  3. Injects source comment arrows (`/* <=== methodFullName */`) pointing to the active vulnerability or query match location [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:16]().
  4. Optionally applies syntax highlighting via `SourceHighlighter` [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:89-93]().

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/codedumper/CodeDumper.scala:1-139]()

---

## 5. Graph Validation Infrastructure

To ensure that frontends produce structurally sound Code Property Graphs, `semanticcpg` includes validation mechanisms that inspect graph constraints, ensure unique method/type names, and verify correct edge connections across AST, CFG, and CDG layers.

Sources: [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:1-407]()

---

# Page: Dataflow Engine

# Dataflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/passthrough_semantics.md](changelog/passthrough_semantics.md)
- [dataflowengineoss/src/main/antlr4/io/joern/dataflowengineoss/Semantics.g4](dataflowengineoss/src/main/antlr4/io/joern/dataflowengineoss/Semantics.g4)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/DefaultSemantics.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/DefaultSemantics.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/dotgenerator/DdgGenerator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/dotgenerator/DdgGenerator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/Path.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/Path.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExpressionMethods.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExpressionMethods.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/layers/dataflows/OssDataFlow.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/layers/dataflows/OssDataFlow.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/package.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DataFlowProblem.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DataFlowProblem.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DataFlowSolver.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DataFlowSolver.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DdgGenerator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DdgGenerator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/EdgeValidator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/EdgeValidator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefPass.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefPass.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/SourcesToStartingPoints.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/SourcesToStartingPoints.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemantics.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemantics.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemanticsParser.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemanticsParser.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/Semantics.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/semanticsloader/Semantics.scala)
- [dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/queryengine/AccessPathUsageTests.scala](dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/queryengine/AccessPathUsageTests.scala)
- [dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemanticsParserTests.scala](dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/semanticsloader/FullNameSemanticsParserTests.scala)
- [dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/testfixtures/SemanticTestCpg.scala](dataflowengineoss/src/test/scala/io/joern/dataflowengineoss/testfixtures/SemanticTestCpg.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/DataFlowTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/dataflow/DataFlowTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotDdgGeneratorTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotDdgGeneratorTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/QualifiedNameReceiverTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/QualifiedNameReceiverTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/AnonymousClassTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/AnonymousClassTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ReturnTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ReturnTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/dataflow/IntraMethodDataflowTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/dataflow/IntraMethodDataflowTests.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/dataflow/DataFlowTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/dataflow/DataFlowTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodDecoratorPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/base/MethodDecoratorPass.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/accesspath/TrackedBase.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/accesspath/TrackedBase.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/AccessPathHandling.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/AccessPathHandling.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/ExpressionMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/ExpressionMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/ExpressionTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/ExpressionTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/MethodParameterOutTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/MethodParameterOutTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/MethodParameterTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/MethodParameterTraversal.scala)

</details>



## Purpose and Scope
The dataflow engine (`dataflowengineoss`) provides inter-procedural and intra-procedural data flow and taint analysis capabilities for Joern's Code Property Graph (CPG). It enables security analysts and query developers to track how values propagate from arbitrary **sources** to **sinks** through assignments, control flow structures, and across method boundaries. This page details the reaching-definitions passes, the parallel query engine architecture, custom flow semantics, path rendering, and access path tracking.

Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:18-22]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-38]()`

---

## 1. Reaching-Definitions Passes

Data dependence graph (DDG) construction relies on solving a standard dataflow problem known as the reaching definitions problem. The `dataflowengineoss` package implements this via specific problem descriptors, transfer functions, and graph generators.

### ReachingDefProblem and FlowGraph
`ReachingDefProblem` sets up the dataflow analysis problem for a given method, defining the flow graph structure, transfer functions, and meet operations (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala:22-31]()`). 
- `ReachingDefFlowGraph` wraps the CPG method's control flow graph (`CFG`), managing nodes, parameters, and entry/exit points (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala:37-60]()`).
- `ReachingDefTransferFunction` or `OptimizedReachingDefTransferFunction` computes the `gen` and `kill` sets for each control flow node, tracking variable definitions and assignments (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala:152-160]()`).

### DdgGenerator
Once reaching definitions are computed across a method, `DdgGenerator` creates explicit data dependence edges (`REACHING_DEF` or custom DDG edges) between definition points and usage points (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DdgGenerator.scala:16-35]()`). It handles special constructs such as block initializations, call site arguments, return statements, and captured variables in closures (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DdgGenerator.scala:57-175]()`).

### EdgeValidator
During graph traversal and query execution, `EdgeValidator` ensures that dataflow edges respect specific flow constraints and semantic rules (e.g., verifying whether an argument taints a return value based on active method semantics).

Diagram: Reaching Definitions and DDG Construction
```mermaid
graph TD
    classDef default stroke:#333,fill:none;
    ReachingDefProblem["ReachingDefProblem.create()"] -->|Instantiates| ReachingDefFlowGraph["ReachingDefFlowGraph"]
    ReachingDefProblem -->|Uses| OptimizedReachingDefTransferFunction["OptimizedReachingDefTransferFunction"]
    OptimizedReachingDefTransferFunction -->|Computes Gen/Kill| Solution["Solution[CfgNode, mutable.BitSet]"]
    Solution -->|Feeds| DdgGenerator["DdgGenerator.addReachingDefEdges()"]
    DdgGenerator -->|Validates via| EdgeValidator["EdgeValidator"]
    EdgeValidator -->|Adds Edges to| DiffGraphBuilder["DiffGraphBuilder"]
```
Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/ReachingDefProblem.scala:22-60]`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/passes/reachingdef/DdgGenerator.scala:16-35]()`

---

## 2. Query Engine Architecture

The query engine evaluates dataflow queries backwards from sinks to sources. It operates concurrently using a work-stealing thread pool.

### Core Query Classes
- **`Engine`**: Coordinates overall path exploration. It takes lists of sinks and starting points, initializes worker tasks, manages task completion via an `ExecutorCompletionService`, and aggregates final results (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:23-54]()`).
- **`TaskSolver`**: Implements Java's `Callable[TaskSummary]` to solve individual `ReachableByTask` items recursively within an intra-procedural scope (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala:23-45]()`).
- **`TaskCreator`**: Generates new tasks when a dataflow path crosses procedure boundaries (e.g., transitioning from a `MethodParameterIn` back to call-site arguments, or from output arguments to method return nodes) (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala:11-31]()`).
- **`SourcesToStartingPoints`**: Resolves high-level source definitions (such as literals or module-level variables) into concrete CFG starting points for the query engine (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/SourcesToStartingPoints.scala:23-49]()`).

Diagram: Query Engine Execution Flow
```mermaid
graph TD
    classDef default stroke:#333,fill:none;
    UserQuery["User Traversal reachableByFlows()"] -->|Invokes| ExtendedCfgNode["ExtendedCfgNode.reachableByInternal()"]
    ExtendedCfgNode -->|Starts Sources| SourcesToStartingPoints["SourcesToStartingPoints.sourceTravsToStartingPoints()"]
    ExtendedCfgNode -->|Delegates to| Engine["Engine.backwards()"]
    Engine -->|Submits Tasks via ExecutorCompletionService| TaskSolver["TaskSolver.call()"]
    TaskSolver -->|Performs Intra-procedural DFS| IntraProc["TaskSolver.results()"]
    IntraProc -->|Hits Parameter / OutArg Boundary| TaskCreator["TaskCreator.createFromResults()"]
    TaskCreator -->|Spawns New Inter-procedural Tasks| Engine
```
Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-63]`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:23-54]`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala:23-45]`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala:11-31]()`

---

## 3. Flow Semantics

To handle external libraries, standard functions, and operators whose source code is unavailable, Joern uses **flow semantics**. Semantics dictate how data flows through a method call (e.g., mapping argument positions to return values or receiver objects).

### Semantics Grammar and Definitions
- **`Semantics.g4`**: ANTLR4 grammar defining the parser structure for custom semantics configuration files (`[dataflowengineoss/src/main/antlr4/io/joern/dataflowengineoss/Semantics.g4:1-1]()`).
- **`DefaultSemantics`**: Programmatically defines built-in flow mappings for common operators (`Operators.addition`, `Operators.assignment`, etc.), standard C library functions (`strcpy`, `free`, `memcpy`), and Java/Android API functions (`java.lang.String.split`, `PreparedStatement.setString`) (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/DefaultSemantics.scala:9-17]()`).

Diagram: Flow Semantics Configuration and Lookup
```mermaid
graph LR
    classDef default stroke:#333,fill:none;
    SemanticsG4["Semantics.g4"] -->|Parsed by| FullNameSemanticsParser["FullNameSemanticsParser"]
    DefaultSemantics["DefaultSemantics.apply()"] -->|Supplies Base Flows| FullNameSemantics["FullNameSemantics"]
    FullNameSemanticsParser -->|Builds| FullNameSemantics
    FullNameSemantics -->|Passed in EngineContext| TaskSolver["TaskSolver"]
    TaskSolver -->|Consults Semantics for Inter-procedural Taint| EdgeValidator["EdgeValidator"]
```
Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/DefaultSemantics.scala:9-17]`, `[dataflowengineoss/src/main/antlr4/io/joern/dataflowengineoss/Semantics.g4:1-1]()`

---

## 4. Path Rendering and Access Paths

Once dataflow paths are calculated, they can be queried, inspected, and rendered in various formats for the REPL or export tools.

### ExtendedCfgNode and Path
- **`ExtendedCfgNode`**: Provides traversal extension methods on `CfgNode` such as `ddgIn`, `reachableBy`, `reachableByFlows`, and `reachableByDetailed` (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-63]()`).
- **`Path`**: Represents a sequence of `AstNode` elements forming a valid dataflow path. It provides formatting utilities (`Path.show`) to render paths as readable ASCII tables in the REPL showing node types, tracked expressions, line numbers, method names, and file paths (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/Path.scala:9-56]()`).

### Access Path Tracking
Access path tracking handles complex expressions involving member selections, pointers, and array indices (e.g., tracking `obj.field` independently of `obj.otherField`). This is supported via `TrackedBase` and related access path utilities in `semanticcpg`.

Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-63]`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/Path.scala:9-56]`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/accesspath/TrackedBase.scala:1-1]()`

---

# Page: Export, Slicing and Visualization

# Export, Slicing and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala)
- [joern-cli/JOERN_SLICE.md](joern-cli/JOERN_SLICE.md)
- [joern-cli/frontends/c2cpg/CPP_Features.md](joern-cli/frontends/c2cpg/CPP_Features.md)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/cpp/features20/Cpp20FeaturesTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/cpp/features20/Cpp20FeaturesTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotAstGeneratorTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotAstGeneratorTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotCdgGeneratorTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotCdgGeneratorTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotCfgGeneratorTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/dotgenerator/DotCfgGeneratorTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/AnnotationTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/AnnotationTests.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/CpgBasedTool.scala](joern-cli/src/main/scala/io/joern/joerncli/CpgBasedTool.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/JoernProject.scala](joern-cli/src/main/scala/io/joern/joerncli/console/JoernProject.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/RunBeforeCode.scala](joern-cli/src/main/scala/io/joern/joerncli/console/RunBeforeCode.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/CpgBasedToolTests.scala](joern-cli/src/test/scala/io/joern/joerncli/CpgBasedToolTests.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/JoernExportTests.scala](joern-cli/src/test/scala/io/joern/joerncli/JoernExportTests.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/JoernParseTests.scala](joern-cli/src/test/scala/io/joern/joerncli/JoernParseTests.scala)
- [joern-cli/src/universal/joern-vectors](joern-cli/src/universal/joern-vectors)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotTypeHierarchyGenerator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotTypeHierarchyGenerator.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/TypeHierarchyGenerator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/TypeHierarchyGenerator.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/SarifExtension.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/SarifExtension.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/dotextension/InterproceduralNodeDot.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/dotextension/InterproceduralNodeDot.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/SarifConfig.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/SarifConfig.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/SarifSchema.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/SarifSchema.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/ScanResultToSarifConverter.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/ScanResultToSarifConverter.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/JoernScanResultToSarifConverter.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/JoernScanResultToSarifConverter.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/Schema.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/Schema.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala)
- [tests/code/javasrc/SliceTest.java](tests/code/javasrc/SliceTest.java)

</details>



### Purpose and Scope
This document details Joern's export facilities, program slicing engines, vectorization tools, and SARIF result conversion capabilities. These subsystems allow analysts to visualize intermediate graph representations (AST, CFG, CDG, DDG, Call Graphs, Type Hierarchies), extract structured program slices (data-flow and object-usage slices), convert graph-based analysis findings into standard SARIF (Static Analysis Results Interchange Format) reports, and produce vector representations for machine learning applications.

---

## 1. DOT Generators and Graph Export

Joern provides command-line utilities and programmatic APIs to export parts of the Code Property Graph (CPG) or overlay representations into standard interchange formats, primarily DOT, GraphML, GraphSON, and Neo4j-CSV. 

The primary command-line tool for exporting representations is `JoernExport` (`[joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:23-73]()`), which invokes specialized formatters depending on the requested representation and format.

### Representation and Format Options
`JoernExport` supports multiple representations (`Representation` enum) and output formats (`Format` enum):
* **Representations**: `Ast`, `Cfg`, `Ddg`, `Cdg`, `Pdg`, `Cpg14`, `Cpg`, `All` (`[joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:34-36]()`).
* **Formats**: `Dot`, `Neo4jCsv`, `Graphml`, `Graphson` (`[joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:48-50]()`).

When `Format.Dot` is selected for intraprocedural representations (`Ast`, `Cfg`, `Ddg`, `Cdg`, `Pdg`, `Cpg14`), Joern leverages `DotSerializer` (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:14-141]()`) to serialize graph vertices, edges, and subgraphs into DOT language syntax.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Export Command & Representation Space"]
        JE["JoernExport"] -->|"--repr ast|cfg|ddg|cdg|pdg"| EX["exportDot()"]
        JE -->|"--format dot|graphml|graphson"| EF["exportWithFlatgraphFormat()"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EX -->|"new DumpAst() / new DumpCfg()"| DS["DotSerializer.dotGraph()"]
        DS -->|"nodeToDot() / edgeToDot()"| DOT["DOT File Output"]
        EF -->|"flatgraph Exporter"| FGRAPH["GraphML / GraphSON / CSV"]
    end
```
*Sources:* `[joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:99-136]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:40-54]()`

### DotSerializer Implementation
`DotSerializer` manages graph serialization by constructing node labels, escaping HTML entities via Apache Commons `StringEscapeUtils`, and bounding string lengths with `JOERN_MAX_DOT_CODE_LENGTH` (defaulting to 50 characters) (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:14-20]()`). 

Key serialization routines include:
* `stringRepr(vertex: StoredNode)`: Extracts properties such as line numbers, code snippets, method names, and variable types depending on node concrete types (`Call`, `ControlStructure`, `Expression`, `Method`, `Local`, etc.) (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:73-97]()`).
* `toCfgNode(node: StoredNode)`: Maps identifiers, literals, and member accesses to their corresponding CFG nodes (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:99-111]()`).
* `dotGraph(...)`: Combines vertex formatting, edge mapping, and cluster subgraphs into a single DOT digraph block (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:40-54]()`).

Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/dotgenerator/DotSerializer.scala:1-142]()`, `[joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:99-136]()`

---

## 2. Program Slicing

Joern's slicing engine (`io.joern.dataflowengineoss.slicing`) extracts compact, analyzable subgraphs from the CPG for tasks such as machine learning model feature generation, vulnerability pattern matching, and API misuse detection.

### JoernSlice CLI Tool and Slicing Configuration
The `JoernSlice` tool (`[joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:17-111]()`) exposes two primary slice modes via command-line subcommands:
1. `data-flow`: Extracts backward data-flow slices along reaching definition edges (`REACHING_DEF`) up to a configurable depth (`sliceDepth`) (`[joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:55-82]()`).
2. `usages`: Extracts object usage slices representing the lifecycle of local variables and parameters from definition to final usage (`[joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:83-110]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["CLI & Configuration Space"]
        JS["JoernSlice (main)"] -->|"cmd: data-flow"| DFC["DataFlowConfig"]
        JS -->|"cmd: usages"| USC["UsagesConfig"]
    end

    subgraph CodeEntitySpace["Slicing Engine Space"]
        DFC -->|"DataFlowSlicing.calculateDataFlowSlice()"| DFS["DataFlowSlice"]
        USC -->|"UsageSlicing.calculateUsageSlice()"| USS["ProgramUsageSlice"]
        DFS -->|"toJson / toJsonPretty"| JSON1["JSON Slice File"]
        USS -->|"toJson / toJsonPretty"| JSON2["JSON Slice File"]
    end
```
*Sources:* `[joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:55-148]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala:76-88]()`

### DataFlowSlicing Implementation
`DataFlowSlicing` computes backward data-flow slices starting from sink expressions (`DataFlowConfig.sinkPatternFilter`) (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:19-40]()`).
* For each target sink/call, `TrackDataFlowTask` traverses incoming dataflow edges (`ddgIn`) up to `sliceDepth` (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:42-60]()`).
* Collected CPG nodes are mapped to `SliceNode` entities capturing identifiers, types, line numbers, and parent scopes (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:67-88]()`).
* Internal edges (`REACHING_DEF`) connecting these nodes are translated into `SliceEdge` records (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:49-53]()`).

Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:1-90]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala:134-169]()`

### UsageSlicing Implementation
`UsageSlicing` inspects declarations (`Local` variables and `MethodParameterIn` nodes) and extracts `ObjectUsageSlice` objects (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala:34-48]()`).
* Tasks iterate over variable references to collect invoked methods (`invokedCalls`) and argument position mappings (`argToCalls`) (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala:106-135]()`).
* Results are grouped per method and packaged into `MethodUsageSlice` structures containing the raw method source code (optionally dumped via `CodeDumper`) (`[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala:52-85]()`).

Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala:20-85]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala:181-213]()`

---

## 3. JoernVectors

Joern provides vectorization utilities (accessed via the `joern-vectors` script `[joern-cli/src/universal/joern-vectors]()`) that transform CPG graph patterns and program slices into numerical vector representations. These vectors serve as features for machine learning models used in source code embedding, vulnerability classification, and similarity scoring.

Sources: `[joern-cli/src/universal/joern-vectors]()`

---

## 4. SARIF Result Conversion

Joern supports converting query findings and static analysis results into SARIF (Static Analysis Results Interchange Format) version 2.1.0 (`[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/SarifExtension.scala]()`, `[semanticcpg/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:1-28]()`).

### SARIF Conversion Workflow
When analysis rules yield `Finding` nodes in the CPG, they can be serialized to SARIF objects or JSON strings using extension methods (`cpg.finding.toSarif()`, `cpg.finding.toSarifJson()`) (`[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:17-71]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Query & Finding Space"]
        FIND["CPG Finding Nodes (cpg.finding)"] -->|".toSarif()"| EXT["SarifExtension"]
    end

    subgraph CodeEntitySpace["Conversion & Serialization Space"]
        EXT -->|"JoernScanResultToSarifConverter"| MODEL["SARIF v2.1.0 Object Model (Run, Tool, Result)"]
        MODEL -->|".toSarifJson()"| JSON["SARIF JSON Output File"]
    end
```
*Sources:* `[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:13-71]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/JoernScanResultToSarifConverter.scala:12-36]()`

The converter constructs compliant SARIF outputs containing:
* **Tool Driver Metadata**: Name ("Joern"), organization ("Joern.io"), and driver rules corresponding to finding rule IDs (`[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:21-48]()`).
* **Results and Locations**: Physical locations, start lines, code snippets, severity levels (`error`), and associated code flows (`[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:49-68]()`).

Sources: `[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/SarifTests.scala:1-173]`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/sarif/v2_1_0/JoernScanResultToSarifConverter.scala:1-98]()`

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [console/build.sbt](console/build.sbt)
- [joern-cli/build.sbt](joern-cli/build.sbt)
- [joern-cli/src/universal/schema-extender.sh](joern-cli/src/universal/schema-extender.sh)
- [joern-cli/src/universal/schema-extender/project/build.properties](joern-cli/src/universal/schema-extender/project/build.properties)
- [project/Projects.scala](project/Projects.scala)
- [project/Versions.scala](project/Versions.scala)
- [project/build.properties](project/build.properties)
- [querydb/build.sbt](querydb/build.sbt)

</details>



This page provides a high-level overview of how the Joern codebase is structured, built, tested, and distributed. Joern uses a multi-project SBT build system (`build.sbt` [build.sbt:1-175]()) to coordinate core components, query engines, and over a dozen language frontends into unified distribution artifacts. 

For detailed technical explanations, configuration specifics, and workflow steps, refer to the following child pages:
- [Project Structure](#5.1) — Organization of the root project, subprojects, frontend modules via `Projects.scala` [project/Projects.scala:1-35](), and dependency management through `Versions.scala` [project/Versions.scala:1-65]().
- [Build System](#5.2) — SBT build configuration, plugins, linter rules, frontend staging, and distribution packaging tasks (`createDistribution` in `build.sbt` [build.sbt:28-28]() and `querydb/build.sbt` [querydb/build.sbt:1-74]()).
- [Release Process and Containers](#5.3) — Automated release workflows, daily builds, cross-platform testing, Sonatype publishing (`publishingSettings` in `build.sbt` [build.sbt:31-46]()), and container images.
- [Testing Infrastructure](#5.4) — Test fixture frameworks, `TestCpg`/`Code2CpgFixture` implementations, dataflow test suites, and distribution testing scripts.

---

## 5.1 Project Structure

Joern is organized as a multi-project SBT build defined in `build.sbt` [build.sbt:1-175]() and `project/Projects.scala` [project/Projects.scala:1-35](). The root project aggregates core analysis libraries, the interactive console, the query database, and numerous frontend modules located under `joern-cli/frontends`. External and internal dependency versions are centrally managed in `project/Versions.scala` [project/Versions.scala:1-65](), which extracts version constants from `build.sbt`.

```mermaid
graph TB
    subgraph "RootBuild"
        root["root [build.sbt:119]"]
    end
    
    subgraph "CoreModules"
        joerncli["joerncli [project/Projects.scala:7]"]
        console["console [project/Projects.scala:9]"]
        semanticcpg["semanticcpg [project/Projects.scala:12]"]
        x2cpg["x2cpg [project/Projects.scala:16]"]
    end
    
    subgraph "LanguageFrontends"
        c2cpg["c2cpg [project/Projects.scala:14]"]
        javasrc2cpg["javasrc2cpg [project/Projects.scala:21]"]
        pysrc2cpg["pysrc2cpg [project/Projects.scala:17]"]
        kotlin2cpg["kotlin2cpg [project/Projects.scala:23]"]
    end

    root --> joerncli
    root --> console
    root --> semanticcpg
    root --> x2cpg
    root --> c2cpg
    root --> javasrc2cpg
    root --> pysrc2cpg
    root --> kotlin2cpg

    joerncli --> console
    console --> semanticcpg
    c2cpg --> x2cpg
    javasrc2cpg --> x2cpg
```
*Figure 5.1: High-level multi-project aggregation linking build definitions to code entities.*

For deep dives into project layout, module dependencies, and version synchronization scripts, see [Project Structure](#5.1).

Sources: `[build.sbt:1-176]`, `[project/Projects.scala:1-35]`, `[project/Versions.scala:1-65]()`

---

## 5.2 Build System

The build system leverages SBT (configured via `project/build.properties` [project/build.properties:1]()) with plugins such as `sbt-native-packager` to compile sources, execute linter rules, stage individual language frontends, and generate standalone distribution archives. Tasks like `createDistribution` in `build.sbt` [build.sbt:28-28]() package the core CLI tools along with all frontend binaries into release-ready zip files, while auxiliary tasks like `createDistribution` in `querydb/build.sbt` [querydb/build.sbt:1-74]() build separate extension packages.

```mermaid
graph LR
    subgraph "BuildTasks"
        compilerSettings["compilerSettings [build.sbt:49]"]
        stage["FrontendStage [joern-cli/build.sbt:44]"]
        pkg["UniversalPackageBin [joern-cli/build.sbt:24]"]
    end
    
    subgraph "ArtifactOutputs"
        cliZip["JoernCliZip [build.sbt:152]"]
        querydbZip["QueryDbZip [querydb/build.sbt:34]"]
    end

    compilerSettings --> stage
    stage --> pkg
    pkg --> cliZip
    compilerSettings --> querydbZip
```
*Figure 5.2: Compilation, frontend staging, and packaging tasks mapping to build code entities.*

For details on SBT configuration, linter rules, frontend staging, and artifact generation, see [Build System](#5.2).

Sources: `[build.sbt:28-95]`, `[joern-cli/build.sbt:1-112]`, `[querydb/build.sbt:1-74]`, `[project/build.properties:1]()`

---

## 5.3 Release Process and Containers

Releases and CI/CD operations are driven by GitHub Actions workflows that execute automated testing across Linux, macOS, and Windows platforms. Verified builds trigger tagging, publishing to Maven Central via Sonatype (`publishingSettings` in `build.sbt` [build.sbt:31-46]()), and the generation of GitHub releases containing distribution zips, checksums, and container definitions.

```mermaid
sequenceDiagram
    participant CI as GitHubActions
    participant SBT as SbtBuild [build.sbt:119]
    participant Sonatype as SonatypeOSS [build.sbt:41]
    participant GH as GitHubReleases

    CI->>SBT: sbt test
    SBT-->>CI: TestsPassed
    CI->>SBT: sbt ciReleaseSonatype
    SBT->>Sonatype: PublishArtifacts
    CI->>SBT: sbt createDistribution
    SBT-->>CI: joern-cli.zip
    CI->>GH: CreateReleaseAndUploadAssets
```
*Figure 5.3: Automated release workflow sequence mapping to SBT tasks.*

For details on release workflows, environment matrix configurations, and container images, see [Release Process and Containers](#5.3).

Sources: `[build.sbt:31-46]`, `[build.sbt:119-158]()`

---

## 5.4 Testing Infrastructure

Joern's testing infrastructure centers around reusable test fixtures provided by `x2cpg` and language-specific modules. Utilities such as `TestCpg`, `Code2CpgFixture`, and `LanguageFrontend` enable concise integration testing of AST creation, semantic passes, and dataflow queries. Additionally, end-to-end distribution tests validate staged frontends, analysis scripts, and query plugins in simulated user environments (such as `schema-extender.sh` [joern-cli/src/universal/schema-extender.sh:1-6]()).

```mermaid
graph TB
    subgraph "TestingFramework"
        testCpg["TestCpg / Code2CpgFixture"]
        languageFrontend["LanguageFrontend"]
        schemaExtender["schema-extender.sh [joern-cli/src/universal/schema-extender.sh:3]"]
    end

    subgraph "VerificationPasses"
        astCheck["AstAndCpgValidation"]
        flowCheck["DataflowAndQueryTests"]
        scriptCheck["ScriptSmokeTests"]
    end

    testCpg --> astCheck
    languageFrontend --> astCheck
    testCpg --> flowCheck
    schemaExtender --> scriptCheck
```
*Figure 5.4: Overview of testing layers linking test fixtures and execution scripts to validation tasks.*

For documentation on test fixtures, frontend test suites, and integration scripts, see [Testing Infrastructure](#5.4).

Sources: `[joern-cli/build.sbt:18-35]`, `[console/build.sbt:26]`, `[querydb/build.sbt:19]`, `[joern-cli/src/universal/schema-extender.sh:1-6]()`

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [console/build.sbt](console/build.sbt)
- [dataflowengineoss/build.sbt](dataflowengineoss/build.sbt)
- [joern-cli/build.sbt](joern-cli/build.sbt)
- [joern-cli/frontends/abap2cpg/build.sbt](joern-cli/frontends/abap2cpg/build.sbt)
- [joern-cli/frontends/c2cpg/build.sbt](joern-cli/frontends/c2cpg/build.sbt)
- [joern-cli/frontends/csharpsrc2cpg/build.sbt](joern-cli/frontends/csharpsrc2cpg/build.sbt)
- [joern-cli/frontends/ghidra2cpg/build.sbt](joern-cli/frontends/ghidra2cpg/build.sbt)
- [joern-cli/frontends/gosrc2cpg/build.sbt](joern-cli/frontends/gosrc2cpg/build.sbt)
- [joern-cli/frontends/javasrc2cpg/build.sbt](joern-cli/frontends/javasrc2cpg/build.sbt)
- [joern-cli/frontends/jimple2cpg/build.sbt](joern-cli/frontends/jimple2cpg/build.sbt)
- [joern-cli/frontends/jssrc2cpg/build.sbt](joern-cli/frontends/jssrc2cpg/build.sbt)
- [joern-cli/frontends/kotlin2cpg/build.sbt](joern-cli/frontends/kotlin2cpg/build.sbt)
- [joern-cli/frontends/php2cpg/build.sbt](joern-cli/frontends/php2cpg/build.sbt)
- [joern-cli/frontends/pysrc2cpg/build.sbt](joern-cli/frontends/pysrc2cpg/build.sbt)
- [joern-cli/frontends/rubysrc2cpg/build.sbt](joern-cli/frontends/rubysrc2cpg/build.sbt)
- [joern-cli/frontends/rust2cpg/build.sbt](joern-cli/frontends/rust2cpg/build.sbt)
- [joern-cli/frontends/swiftsrc2cpg/build.sbt](joern-cli/frontends/swiftsrc2cpg/build.sbt)
- [joern-cli/frontends/x2cpg/build.sbt](joern-cli/frontends/x2cpg/build.sbt)
- [joern-cli/src/universal/schema-extender.sh](joern-cli/src/universal/schema-extender.sh)
- [joern-cli/src/universal/schema-extender/project/build.properties](joern-cli/src/universal/schema-extender/project/build.properties)
- [macros/build.sbt](macros/build.sbt)
- [project/Projects.scala](project/Projects.scala)
- [project/Versions.scala](project/Versions.scala)
- [project/build.properties](project/build.properties)
- [querydb/build.sbt](querydb/build.sbt)
- [semanticcpg/build.sbt](semanticcpg/build.sbt)
- [updateDependencies.sh](updateDependencies.sh)

</details>



This page documents the organization of the Joern codebase, covering the SBT multi-project build setup, root project configuration, subproject boundaries, language frontend modules, and dependency management via `project/Versions.scala` and helper scripts.

---

## 1. Root Project and Multi-Project Organization

Joern is organized as an SBT multi-project build defined by the root `build.sbt` file [build.sbt:1-157](). The root project aggregates all core infrastructure components, distribution wrappers, and language frontends, while disabling publishing for itself via `publish / skip := true` [build.sbt:151](). Subprojects are centrally referenced through the `Projects` object, allowing type-safe dependency declarations across the entire workspace.

**Root Project Aggregation to Code Entities**

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        RootProject["Root Aggregator"]
        CLIModule["Joern CLI Distribution"]
        QueryModule["Query Database Plugin"]
        FrontendModules["Language Frontends"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RootBuild["build.sbt: root project"]
        JoernCliRef["Projects.joerncli"]
        QueryDbRef["Projects.querydb"]
        X2cpgRef["Projects.x2cpg"]
        JsSrcRef["Projects.jssrc2cpg"]
        JavaSrcRef["Projects.javasrc2cpg"]
    end

    RootProject --> RootBuild
    CLIModule --> JoernCliRef
    QueryModule --> QueryDbRef
    FrontendModules --> X2cpgRef
    FrontendModules --> JsSrcRef
    FrontendModules --> JavaSrcRef

    RootBuild -->|aggregates| JoernCliRef
    RootBuild -->|aggregates| QueryDbRef
    RootBuild -->|aggregates| X2cpgRef
    RootBuild -->|aggregates| JsSrcRef
    RootBuild -->|aggregates| JavaSrcRef

    style RootBuild fill:#f9f9f9
    style JoernCliRef fill:#f9f9f9
    style QueryDbRef fill:#f9f9f9
```

The root `build.sbt` configures global build parameters under `ThisBuild`, including Scala version `3.9.0` [build.sbt:50](), `javacOptions` targeting Java 17 [build.sbt:51-55](), and strict compiler warnings (`-Werror`, `-Wshadow:type-parameter-shadow`, etc.) [build.sbt:62-72](). It also implements the `createDistribution` task [build.sbt:28](), which resolves operating system and architecture variants to package the universal ZIP distribution.

Sources: [build.sbt:1-157]()

---

## 2. Subproject Layout and Frontend Modules

The codebase divides subprojects into core infrastructure modules (such as `semanticcpg`, `x2cpg`, `dataflowengineoss`, and `console`) [build.sbt:5-11]() and language-specific frontends (`c2cpg`, `jssrc2cpg`, `javasrc2cpg`, `kotlin2cpg`, etc.) [build.sbt:9-23](). Most frontend modules reside within the `joern-cli/frontends/` directory and are integrated into the main `joern-cli` distribution package [joern-cli/build.sbt:44-57]().

**Frontend Packaging Mapping to Code Entities**

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        UniversalPackager["Universal Package Staging"]
        JavaScriptFrontend["JavaScript Frontend"]
        KotlinFrontend["Kotlin Frontend"]
        JavaFrontend["Java Frontend"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        JoernCliBuild["joern-cli/build.sbt: Universal / mappings"]
        JsStage["jssrc2cpg / stage"]
        KotlinStage["kotlin2cpg / stage"]
        JavaStage["javasrc2cpg / stage"]
        FrontendMappingFunc["frontendMappings()"]
    end

    UniversalPackager --> JoernCliBuild
    JavaScriptFrontend --> JsStage
    KotlinFrontend --> KotlinStage
    JavaFrontend --> JavaStage

    JoernCliBuild --> FrontendMappingFunc
    FrontendMappingFunc -->|stagedProject| JsStage
    FrontendMappingFunc -->|stagedProject| KotlinStage
    FrontendMappingFunc -->|stagedProject| JavaStage

    style JoernCliBuild fill:#f9f9f9
    style FrontendMappingFunc fill:#f9f9f9
```

The `joern-cli/build.sbt` file defines `frontendMappings` [joern-cli/build.sbt:1-8]() to collect staged build outputs from each frontend subproject and place them into the `frontends/<frontendName>/` directory within the universal archive [joern-cli/build.sbt:44-57]().

Sources: [joern-cli/build.sbt:1-112]()

---

## 3. Centralized Dependency Management

Dependency versions across all subprojects are governed centrally by `project/Versions.scala` [project/Versions.scala:1-65]() alongside `build.sbt` [build.sbt:1-157](). External library versions (such as ASM, ANTLR, ScalaTest, Eclipse CDT, and Ghidra) are declared as static fields within the `Versions` object [project/Versions.scala:2-43]().

The CPG version is parsed dynamically from `build.sbt` using the `parseVersion` helper method [project/Versions.scala:50-63]() to prevent version skew between Joern and the underlying Code Property Graph libraries:

```scala
object Versions {
  val cpg = parseVersion("cpgVersion")
  val asm = "9.9.1"
  val antlr = "4.7.2"
  // ...
}
```[project/Versions.scala:2-8]()

Additionally, dependency updates and version synchronizations across modules are assisted by maintenance scripts such as `updateDependencies.sh`.

Sources: [build.sbt:1-2](), [project/Versions.scala:1-65]()

---

## 4. External Tool Integration and Build Tasks

Several frontends rely on external native binaries or parsers (e.g., `astgen` for JavaScript/TypeScript, `goastgen` for Go, and `php-parser.phar` for PHP). These dependencies are automatically downloaded, verified, and staged during the compile phase using custom SBT task keys defined in individual frontend `build.sbt` files [joern-cli/frontends/jssrc2cpg/build.sbt:23-73](), [joern-cli/frontends/php2cpg/build.sbt:10-58]().

For instance, `jssrc2cpg` implements `astGenDownloadTask` and `astGenStageTask` to fetch and provision platform-specific binaries [joern-cli/frontends/jssrc2cpg/build.sbt:23-71](), and `php2cpg` implements `phpParserDownloadTask` and `phpParserStageTask` to fetch and wrap the PHP parser [joern-cli/frontends/php2cpg/build.sbt:10-58]().

Sources: [joern-cli/frontends/jssrc2cpg/build.sbt:23-73](), [joern-cli/frontends/php2cpg/build.sbt:10-58]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.scalafmt.conf](.scalafmt.conf)
- [BUILD](BUILD)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [bazel.md](bazel.md)
- [bazel/BUILD](bazel/BUILD)
- [bazel/reexports/BUILD](bazel/reexports/BUILD)
- [bazel/scala.bzl](bazel/scala.bzl)
- [dataflowengineoss/BUILD](dataflowengineoss/BUILD)
- [joern-cli/frontends/c2cpg/BUILD](joern-cli/frontends/c2cpg/BUILD)
- [joern-cli/frontends/javasrc2cpg/BUILD](joern-cli/frontends/javasrc2cpg/BUILD)
- [joern-cli/frontends/jssrc2cpg/BUILD](joern-cli/frontends/jssrc2cpg/BUILD)
- [joern-cli/frontends/kotlin2cpg/BUILD](joern-cli/frontends/kotlin2cpg/BUILD)
- [joern-cli/frontends/php2cpg/BUILD](joern-cli/frontends/php2cpg/BUILD)
- [joern-cli/frontends/pysrc2cpg/BUILD](joern-cli/frontends/pysrc2cpg/BUILD)
- [joern-cli/frontends/rubysrc2cpg/BUILD](joern-cli/frontends/rubysrc2cpg/BUILD)
- [joern-cli/frontends/rust2cpg/BUILD](joern-cli/frontends/rust2cpg/BUILD)
- [joern-cli/frontends/swiftsrc2cpg/BUILD](joern-cli/frontends/swiftsrc2cpg/BUILD)
- [joern-cli/frontends/x2cpg/BUILD](joern-cli/frontends/x2cpg/BUILD)
- [joern-cli/src/universal/schema-extender/build.sbt](joern-cli/src/universal/schema-extender/build.sbt)
- [linter-rules/BUILD](linter-rules/BUILD)
- [linter-rules/build.sbt](linter-rules/build.sbt)
- [linter-rules/input/BUILD](linter-rules/input/BUILD)
- [maven_install.json](maven_install.json)
- [project/SbtHelper.scala](project/SbtHelper.scala)
- [project/meta-build.sbt](project/meta-build.sbt)
- [project/plugins.sbt](project/plugins.sbt)
- [semanticcpg/BUILD](semanticcpg/BUILD)

</details>



This page explains the SBT build configuration, plugins, scalafmt/scalafix linter rules, the experimental Bazel build, frontend staging, and the generation of distribution artifacts for the Joern codebase.

Sources: [project/plugins.sbt:1-6](), [bazel.md:1-45]()

## SBT Build Configuration and Versions

Joern uses SBT (Scala Build Tool) as its primary build system, configured to compile Scala `3.9.0` code [joern-cli/src/universal/schema-extender/build.sbt:6]() with Java 13+ compatibility enforced in meta-build configurations [project/meta-build.sbt:2-6](). The build infrastructure manages plugins, meta-build dependencies (such as `better-files`, `os-lib`, `zip4j`, and `javacc`) [project/meta-build.sbt:8-15](), and exclusion rules to prevent classpath conflicts between Scala 2.13 and Scala 3 dependencies [project/meta-build.sbt:17-24]().

```mermaid
graph TB
    subgraph "Meta-Build & Plugins"
        MetaBuildSbt["project/meta-build.sbt<br/>JDK13+ & Library Dependencies"]
        PluginsSbt["project/plugins.sbt<br/>SBT Plugins"]
    end
    
    subgraph "Build Targets"
        SchemaExtender["joern-cli/src/universal/schema-extender/build.sbt<br/>Scala 3.9.0 & Schema Extender"]
        LinterRules["linter-rules/build.sbt<br/>Scalafix Core & Testkit"]
    end
    
    MetaBuildSbt --> SchemaExtender
    PluginsSbt --> LinterRules
```

Sources: [project/meta-build.sbt:1-24](), [joern-cli/src/universal/schema-extender/build.sbt:4-10]()

## Build Plugins and Linter Rules

The build leverages several SBT plugins defined in `project/plugins.sbt` to handle code packaging, parsing, formatting, linting, and releases [project/plugins.sbt:1-6]().

```mermaid
graph TB
    subgraph "Plugin Definitions"
        PluginsSbt["project/plugins.sbt"]
    end
    
    subgraph "SBT Plugins"
        NativePackager["sbt-native-packager<br/>Universal Packaging"]
        Scalafmt["sbt-scalafmt<br/>.scalafmt.conf"]
        Scalafix["sbt-scalafix<br/>linter-rules module"]
        Antlr4["sbt-antlr4<br/>Antlr4 Grammar Generation"]
        Dynver["sbt-dynver<br/>Dynamic Versioning"]
        CiRelease["sbt-ci-release-early<br/>Early Releases"]
    end
    
    PluginsSbt --> NativePackager
    PluginsSbt --> Scalafmt
    PluginsSbt --> Scalafix
    PluginsSbt --> Antlr4
    PluginsSbt --> Dynver
    PluginsSbt --> CiRelease
```

Code formatting is enforced via `sbt-scalafmt` using configuration rules in `.scalafmt.conf` (targeting Scala 3 dialect, version `3.11.5`, and a 120-column limit, excluding SBT and worksheet files) [.scalafmt.conf:1-8](). Custom static analysis and refactoring rules are provided by the `linter-rules` subproject using `sbt-scalafix` and `scalafix-testkit`, generating properties to bind input classpaths and source directories for rule testing [linter-rules/build.sbt:1-53]().

Sources: [project/plugins.sbt:1-6](), [.scalafmt.conf:1-8](), [linter-rules/build.sbt:1-53]()

## Project Structure and Dependencies

The repository organizes core subsystems, language frontends, and utilities into dedicated modules (e.g., `semanticcpg`, `x2cpg`, `javasrc2cpg`, `swiftsrc2cpg`, `rubysrc2cpg`) with specific build files and target configurations.

```mermaid
graph TB
    subgraph "Root / Core Modules"
        SemanticCpgBuild["semanticcpg/BUILD"]
        X2cpgBuild["joern-cli/frontends/x2cpg/BUILD"]
    end
    
    subgraph "Language Frontends"
        SwiftBuild["joern-cli/frontends/swiftsrc2cpg/BUILD"]
        RubyBuild["joern-cli/frontends/rubysrc2cpg/BUILD"]
    end
    
    SemanticCpgBuild --> X2cpgBuild
    X2cpgBuild --> SwiftBuild
    X2cpgBuild --> RubyBuild
```

Sources: [semanticcpg/BUILD:1-17](), [joern-cli/frontends/x2cpg/BUILD:1-49](), [joern-cli/frontends/swiftsrc2cpg/BUILD:1-36](), [joern-cli/frontends/rubysrc2cpg/BUILD:1-41]()

## Frontend Staging and Distribution Artifacts

Language frontends are packaged using module build definitions and rules. For instance, `swiftsrc2cpg` and `rubysrc2cpg` utilize Bazel filegroups or SBT tasks to bundle AST generators (`*_astgen`) across multiple platform architectures (Linux, macOS, Windows) alongside Scala library targets and binary entry points [joern-cli/frontends/swiftsrc2cpg/BUILD:5-75](), [joern-cli/frontends/rubysrc2cpg/BUILD:5-85](). 

The schema extender subproject (`joern-cli/src/universal/schema-extender/build.sbt`) dynamically compiles domain classes from the CPG schema and copies generated JAR artifacts directly into the Joern CLI distribution directory [joern-cli/src/universal/schema-extender/build.sbt:10-34]().

```mermaid
graph TD
    subgraph "Schema Extender & Packaging"
        SchemaExtenderBuild["joern-cli/src/universal/schema-extender/build.sbt"]
        DomainClasses["domainClasses / packageBin"]
        TargetJar["io.shiftleft.codepropertygraph-domain-classes_3.jar"]
    end
    
    subgraph "Frontend Distributions"
        SwiftDist["swiftsrc2cpg-dist<br/>pkg_tar"]
        RubyDist["rubysrc2cpg-dist<br/>pkg_tar"]
    end
    
    SchemaExtenderBuild --> DomainClasses
    DomainClasses --> TargetJar
    TargetJar --> SwiftDist
    TargetJar --> RubyDist
```

Sources: [joern-cli/src/universal/schema-extender/build.sbt:10-34](), [joern-cli/frontends/swiftsrc2cpg/BUILD:70-75](), [joern-cli/frontends/rubysrc2cpg/BUILD:80-85]()

## Experimental Bazel Build

Joern provides an experimental Bazel build configuration defined via `.bazelrc`, `MODULE.bazel`, and custom Starlark rules in `bazel/scala.bzl` and `bazel/java.bzl` [bazel.md:1-10](), [bazel/scala.bzl:1-41]().

```mermaid
graph TB
    subgraph "Bazel Tooling"
        BazelScala["bazel/scala.bzl<br/>make_scala_rules(scala_version = '3.9.0')"]
        MavenLock["maven_install.json<br/>Locked External Dependencies"]
        BazelRc[".bazelrc<br/>Disk Cache & Flags"]
    end
    
    subgraph "Targets"
        SemanticCpgTarget["semanticcpg/BUILD<br/>scala_library"]
        X2cpgTarget["joern-cli/frontends/x2cpg/BUILD<br/>x2cpg & x2cpg_java"]
    end
    
    BazelScala --> SemanticCpgTarget
    BazelScala --> X2cpgTarget
    MavenLock --> SemanticCpgTarget
    BazelRc --> BazelScala
```

The Bazel configuration sets compiler flags for Scala `3.9.0` (such as `-java-output-version 17`, `-no-indent`, and deprecation/shadowing warnings) [bazel/scala.bzl:4-14](), manages external dependencies through `maven_install.json` [maven_install.json:1-55](), and supports multi-platform AST generator packaging through select rules [joern-cli/frontends/swiftsrc2cpg/BUILD:5-20]().

Sources: [bazel.md:1-50](), [bazel/scala.bzl:1-41](), [maven_install.json:1-55](), [joern-cli/frontends/swiftsrc2cpg/BUILD:5-20]()

---

# Page: Release Process and Containers

# Release Process and Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/containers.yml](.github/workflows/containers.yml)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-github.yml](.github/workflows/release-github.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-deps.yml](.github/workflows/upgrade-deps.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ci/Dockerfile.alma](ci/Dockerfile.alma)
- [ci/Dockerfile.alma8](ci/Dockerfile.alma8)
- [ci/Dockerfile.slim](ci/Dockerfile.slim)
- [joern-install.sh](joern-install.sh)
- [querydb/README.md](querydb/README.md)
- [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala](querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala)
- [testDistro.py](testDistro.py)

</details>



This document details Joern's automated release pipeline, cross-platform testing infrastructure, distribution mechanisms, and containerized deployment images under `ci/`. The release architecture ensures strict quality control through multi-platform validation, automated dependency checks, Sonatype staging, GitHub release publishing, and daily container image builds.

For information about the build system configuration, see [Build System](#5.2). For details about project structure and module organization, see [Project Structure](#5.1).

Sources: [.github/workflows/release.yml:1-6](), [.github/workflows/containers.yml:1-10](), [.github/workflows/pr.yml:1-6]()

## 1. Overview and Release Architecture

Joern utilizes an automated pipeline orchestrated via GitHub Actions workflows and local testing scripts. The system handles continuous integration on pull requests, nightly dependency validation, and daily scheduled releases.

```mermaid
graph TB
    subgraph "TriggerSources"
        Daily["schedule: 0 7 * * *"]
        Manual["workflow_dispatch"]
        Push["push: master/main"]
    end
    
    subgraph "Workflows"
        ReleaseWorkflow[".github/workflows/release.yml"]
        GitHubWorkflow[".github/workflows/release-github.yml"]
        ContainerWorkflow[".github/workflows/containers.yml"]
    end
    
    subgraph "ValidationAndTesting"
        PrWorkflow[".github/workflows/pr.yml"]
        DistroTest["testDistro.py"]
    end
    
    subgraph "PublishingTargets"
        Sonatype["Maven Central (Sonatype)"]
        GitHubReleases["GitHub Releases"]
        GHCR["GitHub Container Registry (ghcr.io)"]
    end
    
    Daily --> ReleaseWorkflow
    Manual --> ReleaseWorkflow
    Push --> ReleaseWorkflow
    
    ReleaseWorkflow --> DistroTest
    ReleaseWorkflow --> Sonatype
    ReleaseWorkflow --> GitHubWorkflow
    
    GitHubWorkflow --> GitHubReleases
    ContainerWorkflow --> GHCR
    PrWorkflow --> DistroTest
```
*Figure: Overview of Joern's release and publishing architecture bridging workflow definitions to deployment targets.*

Sources: [.github/workflows/release.yml:1-6](), [.github/workflows/release-github.yml:1-4](), [.github/workflows/containers.yml:1-7]()

## 2. CI/CD Workflows and Pipeline Flow

The release process is governed by several dedicated GitHub Actions workflows, each targeting a specific phase of the lifecycle.

### Core Workflows Summary

| Workflow File | Trigger | Purpose | Key Actions |
|---------------|---------|---------|-------------|
| `.github/workflows/release.yml` | Daily cron (`0 7 * * *`), manual dispatch | Main orchestrator for version tagging, Sonatype publishing, and triggering GitHub releases | Tests, Sonatype release tasks, version bumping, and REST dispatch [.github/workflows/release.yml:3-5, 41-49]() |
| `.github/workflows/release-github.yml` | Workflow dispatch (from `release.yml`) | Builds multi-platform distribution archives and publishes GitHub release assets | Cross-platform builds (`ubuntu`, `macos`, `windows`), checksum generation, release creation [.github/workflows/release-github.yml:3-4, 32-46, 151-170]() |
| `.github/workflows/containers.yml` | Daily cron (`0 8 * * *`), manual dispatch | Builds and pushes multi-architecture Docker/container images | QEMU/Buildx setup, building `ci/Dockerfile.alma`, `ci/Dockerfile.alma8`, and `ci/Dockerfile.slim` [.github/workflows/containers.yml:4-8, 38-86]() |
| `.github/workflows/pr.yml` | Pull requests | Pre-merge validation across operating systems | Formatting checks (`scalafmtCheck`), linting (`scalafix`), and full test suites [.github/workflows/pr.yml:2-24, 38-91]() |
| `.github/workflows/upgrade-deps.yml` | Nightly cron (`0 2 * * *`) | Dependency upgrade verification | Runs `./updateDependencies.sh --non-interactive` and executes full tests [.github/workflows/upgrade-deps.yml:8-35]() |

Sources: [.github/workflows/release.yml:1-6](), [.github/workflows/release-github.yml:1-4](), [.github/workflows/containers.yml:1-7](), [.github/workflows/pr.yml:1-8](), [.github/workflows/upgrade-deps.yml:1-10]()

```mermaid
sequenceDiagram
    participant Scheduler as "GitHub Scheduler"
    participant ReleaseYml as ".github/workflows/release.yml"
    participant DistroScript as "testDistro.py"
    participant SonatypeStep as "ciReleaseSonatype"
    participant GitHubYml as ".github/workflows/release-github.yml"
    participant GHRelease as "GitHub Releases"
    
    Scheduler->>ReleaseYml: "Trigger cron (0 7 * * *)"
    ReleaseYml->>ReleaseYml: "Setup JDK 21, Ruby 2.7, Swift, Rust, SBT"
    ReleaseYml->>DistroScript: "Run sbt joerncli/stage querydb/createDistribution & testDistro.py"
    DistroScript-->>ReleaseYml: "Tests passed successfully"
    ReleaseYml->>SonatypeStep: "Execute ciReleaseSkipIfAlreadyReleased & ciReleaseSonatype"
    SonatypeStep-->>ReleaseYml: "Published to Maven Central"
    ReleaseYml->>GitHubYml: "HTTP POST /dispatches (release-github.yml)"
    GitHubYml->>GHRelease: "Build multi-platform zips & upload artifacts"
```
*Figure: Sequence flow of the daily release execution showing coordination between workflow files and test scripts.*

Sources: [.github/workflows/release.yml:38-59](), [.github/workflows/release-github.yml:1-4]()

## 3. Testing Pipeline and Quality Gates

Before any release artifact is published, the codebase undergoes rigorous validation via multi-platform test matrices and integration scripts.

### Distribution Testing (`testDistro.py`)
The `testDistro.py` script executes end-to-end integration tests on the built distribution package, validating interactive console execution, frontend CPG generation, slicing, and query execution.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TestRunnerCls["TestRunner class in testDistro.py"]
        CleanWsMethod["TestRunner.clean_workspace()"]
        FrontendsTest["TestRunner.frontends_tests()"]
        ScriptsTest["TestRunner.scripts_test()"]
        RunCmdMethod["TestRunner.run_command()"]
    end
    
    subgraph "NaturalLanguageSpace"
        WorkspaceClean["Clean Workspace Directory"]
        Smoketests["Frontend Smoketests"]
        ScriptValid["Predefined Script Tests"]
    end
    
    WorkspaceClean --> TestRunnerCls
    TestRunnerCls --> CleanWsMethod
    Smoketests --> FrontendsTest
    ScriptValid --> ScriptsTest
    FrontendsTest --> RunCmdMethod
    ScriptsTest --> RunCmdMethod
```
*Figure: Bridging natural language test concepts to CodeEntitySpace methods within `testDistro.py`.*

Sources: [testDistro.py:41-180]()

### Frontend Validation Matrix
The testing infrastructure validates language frontends against expected CPG output structures:

| Frontend | Expected Minimum Methods | Target Symbol / Function | Validation Purpose |
|----------|--------------------------|--------------------------|--------------------|
| `c` | 2 | `print_number` | C/C++ CDT parser & header discovery [testDistro.py:55]() |
| `jssrc` | 3 | `lookForProperty` | JavaScript/TypeScript Babel pipeline [testDistro.py:56]() |
| `javasrc` | 7 | `callsExternalMethod` | Java source parsing & type solvers [testDistro.py:57]() |
| `java` | 7 | `callsExternalMethod` | Java bytecode analysis (Jimple/Soot) [testDistro.py:58]() |
| `ghidra` | 8 | `_printf` | Binary & PCode decompiler mapping [testDistro.py:59]() |
| `pythonsrc` | 2 | `my_fun` | Python grammar & type recovery [testDistro.py:60]() |
| `php` | 3 | `foo` | PHP parser & composer autoloader [testDistro.py:61]() |

Sources: [.github/workflows/pr.yml:61-113](), [testDistro.py:54-62]()

## 4. Distribution Artifacts and Publishing

The release pipeline generates platform-specific archives, checksums, and metadata files uploaded to GitHub Releases and Sonatype.

### Artifact Inventory
* **CLI Archives**: `joern-cli-linux-x86_64.zip`, `joern-cli-linux-arm64.zip`, `joern-cli-macos-x86_64.zip`, `joern-cli-macos-arm64.zip`, `joern-cli-windows-x86_64.zip`, `joern-cli-windows-arm64.zip` [.github/workflows/release-github.yml:28-46]()
* **Checksums**: `.sha512` files generated for every distribution zip via `sha512sum` or PowerShell `Get-FileHash` [.github/workflows/release-github.yml:80-88]()
* **Query Database**: `querydb.zip` and `querydb.json` built via `querydb/runMain io.joern.dumpq.Main` [.github/workflows/release-github.yml:97-113]()
* **Installer**: `./joern-install.sh` script for auto-detecting platforms and setting up local paths [joern-install.sh:157-191](), [.github/workflows/release-github.yml:160]()

Sources: [.github/workflows/release-github.yml:28-154](), [joern-install.sh:157-191]()

## 5. Container Images and CI Deployment

Joern maintains automated daily builds for containerized execution. These are defined under the `ci/` directory and published to the GitHub Container Registry (`ghcr.io`).

### Container Workflows and Images
Managed by `.github/workflows/containers.yml`, container builds run daily via cron or manual dispatch, pushing images for multiple Linux architectures (`linux/amd64`, `linux/arm64`) [.github/workflows/containers.yml:4-8, 43]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        AlmaBuild["ci/Dockerfile.alma"]
        Alma8Build["ci/Dockerfile.alma8"]
        SlimBuild["ci/Dockerfile.slim"]
        ScriptInstall["joern-install.sh"]
    end

    subgraph "NaturalLanguageSpace"
        AlmaContainer["AlmaLinux 9 Container Image"]
        Alma8Container["AlmaLinux 8 Container Image"]
        SlimContainer["Slim Ubuntu/Alpine Image"]
    end

    AlmaContainer --> AlmaBuild
    Alma8Container --> Alma8Build
    SlimContainer --> SlimBuild
    AlmaBuild --> ScriptInstall
    Alma8Build --> ScriptInstall
```
*Figure: Container images mapping to Dockerfile definitions and script-based installations.*

Sources: [.github/workflows/containers.yml:38-86](), [ci/Dockerfile.alma:1-37](), [ci/Dockerfile.alma8:1-37](), [joern-install.sh:157-191]()

### Container Image Configurations

#### 1. AlmaLinux 9 (`ci/Dockerfile.alma`)
* **Base Image**: `almalinux/9-minimal:latest` [ci/Dockerfile.alma:1]()
* **Environment**: Sets `JOERN_HOME=/opt/joern/joern-cli`, `JAVA_HOME`, and configures `PATH` variables [ci/Dockerfile.alma:14-22]().
* **Execution**: Installs system packages (`gcc`, `php`, `python3`, `java-17-openjdk-headless`, `graphviz`, etc.), downloads and runs `joern-install.sh`, and sets up a non-root `joern` user [ci/Dockerfile.alma:24-33]().
* **Default Command**: `CMD [ "joern" ]` [ci/Dockerfile.alma:37]()

Sources: [ci/Dockerfile.alma:1-37]()

#### 2. AlmaLinux 8 (`ci/Dockerfile.alma8`)
* **Base Image**: `almalinux/8-minimal:latest` [ci/Dockerfile.alma8:1]()
* **Purpose**: Provided for legacy environments or systems lacking SSE4.2 CPU instruction support required by newer AlmaLinux 9 builds [README.md:97-100]().
* **Configuration**: Mirrors the AlmaLinux 9 setup with Java 17 and microdnf package management [ci/Dockerfile.alma8:14-33]().

Sources: [ci/Dockerfile.alma8:1-37](), [README.md:97-100]()

Sources: [.github/workflows/containers.yml:1-86](), [ci/Dockerfile.alma:1-37](), [ci/Dockerfile.alma8:1-37]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/C2CpgHTTPServerTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/io/C2CpgHTTPServerTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/AstC2CpgFrontend.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/AstC2CpgFrontend.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/C2CpgFrontend.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/C2CpgFrontend.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/DataFlowCodeToCpgSuite.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/DataFlowCodeToCpgSuite.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/CSharp2CpgHTTPServerTests.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/CSharp2CpgHTTPServerTests.scala)
- [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/testfixtures/CSharpCode2CpgFixture.scala](joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/testfixtures/CSharpCode2CpgFixture.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/fixtures/DataFlowBinToCpgSuite.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/fixtures/DataFlowBinToCpgSuite.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/arm/CallNodeTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/arm/CallNodeTests.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/DataFlowTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/mips/DataFlowTests.scala)
- [joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/DataFlowTests.scala](joern-cli/frontends/ghidra2cpg/src/test/scala/io/joern/ghidra2cpg/querying/x86/DataFlowTests.scala)
- [joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/io/GoSrc2CpgHTTPServerTests.scala](joern-cli/frontends/gosrc2cpg/src/test/scala/io/joern/go2cpg/io/GoSrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/io/JavaSrc2CpgHTTPServerTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/io/JavaSrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/testfixtures/SourceCodeFixture.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/testfixtures/SourceCodeFixture.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/io/Jimple2CpgHTTPServerTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/io/Jimple2CpgHTTPServerTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/testfixtures/JimpleCodeToCpgFixture.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/testfixtures/JimpleCodeToCpgFixture.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/io/JsSrc2CpgHTTPServerTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/io/JsSrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/RequirePassTests.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/passes/RequirePassTests.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/testfixtures/DataFlowCodeToCpgSuite.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/testfixtures/DataFlowCodeToCpgSuite.scala)
- [joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/testfixtures/JsSrc2CpgFrontend.scala](joern-cli/frontends/jssrc2cpg/src/test/scala/io/joern/jssrc2cpg/testfixtures/JsSrc2CpgFrontend.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/io/Kotlin2CpgHTTPServerTests.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/io/Kotlin2CpgHTTPServerTests.scala)
- [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala](joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/io/Php2CpgHTTPServerTests.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/io/Php2CpgHTTPServerTests.scala)
- [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/testfixtures/PhpCode2CpgFixture.scala](joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/testfixtures/PhpCode2CpgFixture.scala)
- [joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/io/PySrc2CpgHTTPServerTests.scala](joern-cli/frontends/pysrc2cpg/src/test/scala/io/joern/pysrc2cpg/io/PySrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/io/RubySrc2CpgHTTPServerTests.scala](joern-cli/frontends/rubysrc2cpg/src/test/scala/io/joern/rubysrc2cpg/io/RubySrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/passes/AstCreationPass.scala](joern-cli/frontends/rust2cpg/src/main/scala/io/joern/rust2cpg/passes/AstCreationPass.scala)
- [joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/testfixtures/Rust2CpgFrontend.scala](joern-cli/frontends/rust2cpg/src/test/scala/io/joern/rust2cpg/testfixtures/Rust2CpgFrontend.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/dataflow/ReachingDefTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/dataflow/ReachingDefTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/io/SwiftSrc2CpgHTTPServerTests.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/io/SwiftSrc2CpgHTTPServerTests.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/DataFlowCodeToCpgSuite.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/DataFlowCodeToCpgSuite.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/SwiftCompilerSrc2CpgFrontend.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/SwiftCompilerSrc2CpgFrontend.scala)
- [joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/SwiftSrc2CpgFrontend.scala](joern-cli/frontends/swiftsrc2cpg/src/test/scala/io/joern/swiftsrc2cpg/testfixtures/SwiftSrc2CpgFrontend.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/Code2CpgFixture.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/Code2CpgFixture.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/LanguageFrontend.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/LanguageFrontend.scala)
- [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/TestCpg.scala](joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/TestCpg.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/DefaultOverlays.scala](joern-cli/src/main/scala/io/joern/joerncli/DefaultOverlays.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/JoernConsole.scala](joern-cli/src/main/scala/io/joern/joerncli/console/JoernConsole.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/validation/validation.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/validation/validation.scala)

</details>



## Purpose and Scope
The testing infrastructure in Joern provides a robust, extensible framework for verifying language frontends, post-processing passes, graph validation rules, and inter-procedural dataflow analysis. Built primarily around ScalaTest and the `x2cpg` test fixture module, the framework enables developers to write concise unit and integration tests where source code snippets are automatically compiled into Code Property Graphs (CPGs) and queried using the semanticcpg traversal DSL.

---

## 1. Core Test Fixture Framework: `x2cpg`

The foundation of Joern's testing framework lies in `io.joern.x2cpg.testfixtures`, which defines the lifecycle for writing code-to-CPG tests [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/TestCpg.scala:12-65](). 

### Key Classes and Traits
* **`LanguageFrontend`**: A trait that each language frontend implements. It defines the configuration type (`ConfigType`), file extensions (`fileSuffix`), and the core execution entry point `execute(sourceCodeFile: File): Cpg` [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala:21-47]().
* **`TestCpg`**: An abstract class extending `Cpg` that mixes in `LanguageFrontend` and `TestCodeWriter`. It lazily builds the CPG upon the first access to the underlying graph [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/TestCpg.scala:9-60](). It writes test code snippets to a temporary directory, executes the frontend, applies requested overlay passes, and cleans up afterwards.
* **`Code2CpgFixture`**: A ScalaTest fixture wrapper that instantiates a `TestCpg`, exposes query methods, and manages test lifecycle hooks [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/Code2CpgFixture.scala:17-46]().

```mermaid
graph TD
    Code2CpgFixture["Code2CpgFixture"] -->|creates| TestCpg["TestCpg"]
    TestCpg -->|mixes in| LanguageFrontend["LanguageFrontend"]
    TestCpg -->|mixes in| TestCodeWriter["TestCodeWriter"]
    LanguageFrontend -->|implements execute| FrontendImpl["KotlinFrontend / PhpFrontend / Jimple2CpgFrontend"]
    FrontendImpl -->|returns| Cpg["Cpg"]
    TestCpg -->|applies passes| Passes["applyPasses() / applyPostProcessingPasses()"]

    classDef default stroke:#000,fill:#fff;
```
Sources: [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/TestCpg.scala:12-65](), [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala:21-47](), [joern-cli/frontends/x2cpg/src/test/scala/io/joern/x2cpg/testfixtures/Code2CpgFixture.scala:17-46]()

---

## 2. Per-Frontend Test Fixtures and Graph Validation

Each language frontend (`kotlin2cpg`, `php2cpg`, `csharpsrc2cpg`, `jssrc2cpg`, `jimple2cpg`, etc.) extends the core `Code2CpgFixture` and `LanguageFrontend` traits to supply language-specific dependencies, classpaths, compiler options, and post-processing passes.

### Post-Frontend Validation (`PostFrontendValidator`)
To guarantee that generated CPGs conform strictly to schema invariants and structural rules (such as unique method fullnames, single outgoing `REF` edges, and valid AST/CFG links), frontends invoke `PostFrontendValidator` inside their `execute` implementations [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala:44](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/validation/validation.scala:86-91]().

```mermaid
graph TD
    SourceCode["SourceCodeSnippet"] -->|written by| TestCodeWriter["TestCodeWriter"]
    TestCodeWriter -->|passed to| FrontendExecute["LanguageFrontend.execute()"]
    FrontendExecute -->|generates raw graph| RawCpg["Cpg"]
    RawCpg -->|validated by| PostFrontendValidator["PostFrontendValidator"]
    PostFrontendValidator -->|checks levels V0-V3| ValidationChecks["AbstractValidator / ErrorType"]
    ValidationChecks -->|success| ValidatedCpg["Validated Cpg"]
    ValidationChecks -->|violation| ValidationError["ValidationError Exception"]

    classDef default stroke:#000,fill:#fff;
```
Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala:35-46](), [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/validation/validation.scala:29-91]()

### Examples of Frontend Fixtures
* **Kotlin**: `KotlinCode2CpgFixture` configures jar content roots and test resource paths via `KotlinTestCpg`, mixing in `SemanticTestCpg` for dataflow evaluation [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/testfixtures/KotlinCodeToCpgFixture.scala:49-77]().
* **PHP**: `PhpCode2CpgFixture` executes `Php2Cpg` and manages `ICallResolver` bindings [joern-cli/frontends/php2cpg/src/test/scala/io/joern/php2cpg/testfixtures/PhpCode2CpgFixture.scala:40-52]().
* **C#**: `CSharpCode2CpgFixture` provides boilerplate generators (`basicBoilerplate`) for wrapping test snippets into valid namespace, class, and method structures [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/testfixtures/CSharpCode2CpgFixture.scala:19-59]().
* **Jimple / Java Bytecode**: `JimpleCode2CpgFixture` compiles Java source code programmatically using the system Java compiler before running `Jimple2Cpg` [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/testfixtures/JimpleCodeToCpgFixture.scala:32-48]().

---

## 3. Dataflow Test Suites

Dataflow analysis tests verify inter-procedural taint tracking, reaching definitions, and expression evaluation using the `dataflowengineoss` module. Test suites mix in `SemanticTestCpg` and `OssDataFlow` layer creators [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/DataFlowCodeToCpgSuite.scala:13-33]().

### DataFlowCodeToCpgSuite Architecture
The `DataFlowCodeToCpgSuite` extends `Code2CpgFixture` with a `DataFlowTestCpg` instance [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/DataFlowCodeToCpgSuite.scala:13-33](). During CPG construction, default overlays and the Open Source Data Flow layer are applied.

```mermaid
graph TD
    DataFlowCodeToCpgSuite["DataFlowCodeToCpgSuite"] -->|instantiates| DataFlowTestCpg["DataFlowTestCpg"]
    DataFlowTestCpg -->|mixes in| C2CpgFrontend["C2CpgFrontend"]
    DataFlowTestCpg -->|invokes applyPasses| ApplyOverlays["X2Cpg.applyDefaultOverlays"]
    ApplyOverlays -->|runs layer creator| OssDataFlow["OssDataFlow.run()"]
    OssDataFlow -->|populates DDG/Dataflow edges| FinalCpg["CPG with Dataflow Edges"]
    FinalCpg -->|queried via| PathTraversal["path.resultPairs()"]

    classDef default stroke:#000,fill:#fff;
```
Sources: [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/testfixtures/DataFlowCodeToCpgSuite.scala:13-33]()

---

## 4. Frontend HTTP Server Tests

In addition to programmatic API tests, Joern frontends include HTTP server integration tests (e.g., `Kotlin2CpgHTTPServerTests`, `JavaSrc2CpgHTTPServerTests`, `Php2CpgHTTPServerTests`, `CSharp2CpgHTTPServerTests`) [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/io/Kotlin2CpgHTTPServerTests.scala]() [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/CSharp2CpgHTTPServerTests.scala](). These tests spin up the frontend HTTP server interface defined in `x2cpg`, submit source archives or JSON payloads via HTTP requests, and verify that CPG generation endpoints respond correctly with serialized output or status codes.

Sources: [joern-cli/frontends/kotlin2cpg/src/test/scala/io/joern/kotlin2cpg/io/Kotlin2CpgHTTPServerTests.scala](), [joern-cli/frontends/csharpsrc2cpg/src/test/scala/io/joern/csharpsrc2cpg/io/CSharp2CpgHTTPServerTests.scala]()

---

# Page: CLI and Tools

# CLI and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/BridgeBase.scala](console/src/main/scala/io/joern/console/BridgeBase.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala](joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala)
- [querydb/src/main/scala/io/joern/dumpq/Main.scala](querydb/src/main/scala/io/joern/dumpq/Main.scala)
- [querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala](querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala)
- [tests/test-additionalfuncs.sc](tests/test-additionalfuncs.sc)
- [tests/test-cpg-callotherscript.sc](tests/test-cpg-callotherscript.sc)
- [tests/test-cpg.sc](tests/test-cpg.sc)

</details>



This page provides a high-level overview of the command-line interface (CLI) tools, interactive console, packaging, and plugin systems provided by Joern. These tools act as the primary interface for generating Code Property Graphs (CPGs), conducting interactive code exploration, running automated vulnerability scans, and integrating external extensions.

As a parent page, this section summarizes each major CLI sub-topic. For comprehensive technical details, command parameters, and implementation specifics, refer to the respective child pages:
- For the interactive REPL and `BridgeBase`, see [joern CLI and Console](#6.1).
- For automated vulnerability scanning and query execution (`JoernScan`), see [joern-scan](#6.2).
- For installation procedures and environment setup, see [Installation and Setup](#6.3).
- For the Query Database plugin system and pre-packaged rules, see [Query Database](#6.4).
- For parser wrappers (`joern-parse`), slicing (`joern-slice`), exporters, vector extraction (`JoernVectors`), and analysis scripts, see [Other Tools and Scripts](#6.5).

---

## Distribution Structure and Launcher Scripts

Joern is packaged as a unified distribution containing JVM launcher scripts, configuration files, frontends, and core analysis modules. The distribution launcher scripts configure G1 garbage collection, string deduplication, and Log4j2 parameters before invoking the underlying Java binaries.

```mermaid
graph TB
    subgraph "CLI_Distribution"
        direction TB
        Bin["bin/ Launcher Scripts"]
        Conf["conf/ Log4j2 Configuration"]
        Frontends["frontends/ Language Parsers"]
        
        subgraph "Launchers"
            JScript["joern<br/>joern-cli/src/universal/joern"]
            ScanScript["joern-scan<br/>joern-cli/src/universal/joern-scan"]
            ParseScript["joern-parse<br/>joern-cli/src/universal/joern-parse"]
        end
        
        Bin --> JScript
        Bin --> ScanScript
        Bin --> ParseScript
    end
```

Sources: [joern-cli/src/universal/joern:1-17](), [joern-cli/src/universal/joern-scan:1-24](), [joern-cli/src/universal/joern-parse:1-16](), [joern-cli/src/universal/conf/log4j2.xml:1-18]()

---

## 6.1 joern CLI and Console

The `joern` executable launches an interactive Scala REPL session built on top of `scala-repl-pp` and the `BridgeBase` framework [console/src/main/scala/io/joern/console/BridgeBase.scala:55-55](). It allows users to load CPGs, inspect graph nodes using the semanticcpg traversal DSL, manage multiple workspace projects, and run automated analysis scripts [io/joern/joerncli/console/ReplBridge.scala:1-20]().

For detailed information on `BridgeBase`, project management, and REPL scripting support, see [joern CLI and Console](#6.1).

Sources: [console/src/main/scala/io/joern/console/BridgeBase.scala:55-55](), [joern-cli/src/universal/joern:1-17]()

---

## 6.2 joern-scan

The `joern-scan` tool (`JoernScan`) automates vulnerability discovery by executing predefined security queries against target codebases [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43-54](). It automatically detects the language frontend, generates or loads a CPG, applies rules from the Query Database plugin, and formats findings into structured JSON or SARIF outputs [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:119-131]().

For details on query execution pipelines and output formats, see [joern-scan](#6.2).

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43-182](), [joern-cli/src/universal/joern-scan:1-24]()

---

## 6.3 Installation and Setup

Joern provides installation automation via `joern-install.sh`. The script handles downloading release archives or building local distributions via SBT, configuring installation paths, creating symbolic links, and setting up default plugins.

For installation flags, non-interactive configuration, and environment setup, see [Installation and Setup](#6.3).

Sources: [joern-install.sh:1-208]()

---

## 6.4 Query Database

The Query Database is a dynamic plugin framework containing pre-packaged security queries for languages such as C, Java, PHP, and Android. It relies on reflection-based annotation discovery and query metadata (scoring, tags, crew authorship) to organize rules into discoverable bundles [querydb/src/main/scala/io/joern/dumpq/Main.scala:16-23]().

For details on custom query authoring and plugin integration, see [Query Database](#6.4).

Sources: [querydb/src/main/scala/io/joern/dumpq/Main.scala:10-37](), [querydb/README.md:1-155]()

---

## 6.5 Other Tools and Scripts

In addition to the main console and scanner, Joern bundles several specialized command-line utilities:
- `joern-parse`: Standalone CPG generator wrapper.
- `joern-slice`: Program slicing utility for extracting control and data flow dependencies.
- `joern-export`: Exporter for converting CPG layers into DOT graphs or exchange formats.
- `joern-vectors` (`JoernVectors`): Machine learning feature vector and embedding extraction from code property graphs [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala:127-158]().
- Bundled `.sc` analysis scripts [tests/test-cpg.sc:1-4]() and test suites.

For detailed usage guidelines on these utilities, see [Other Tools and Scripts](#6.5).

Sources: [joern-cli/src/universal/joern-parse:1-16](), [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala:127-183](), [tests/test-cpg.sc:1-4]()

---

# Page: joern CLI and Console

# joern CLI and Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/BridgeBase.scala](console/src/main/scala/io/joern/console/BridgeBase.scala)
- [console/src/main/scala/io/joern/console/Commit.scala](console/src/main/scala/io/joern/console/Commit.scala)
- [console/src/main/scala/io/joern/console/Console.scala](console/src/main/scala/io/joern/console/Console.scala)
- [console/src/main/scala/io/joern/console/ConsoleConfig.scala](console/src/main/scala/io/joern/console/ConsoleConfig.scala)
- [console/src/main/scala/io/joern/console/Run.scala](console/src/main/scala/io/joern/console/Run.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CSharpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CSharpSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CSharpSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/CpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala](console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GhidraCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/GoCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala](console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JavaSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/JsSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/KotlinCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/LlvmCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PhpCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/PythonSrcCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/RustCpgGenerator.scala](console/src/main/scala/io/joern/console/cpgcreation/RustCpgGenerator.scala)
- [console/src/main/scala/io/joern/console/cpgcreation/package.scala](console/src/main/scala/io/joern/console/cpgcreation/package.scala)
- [console/src/test/scala/io/joern/console/ConsoleTests.scala](console/src/test/scala/io/joern/console/ConsoleTests.scala)
- [console/src/test/scala/io/joern/console/LanguageHelperTests.scala](console/src/test/scala/io/joern/console/LanguageHelperTests.scala)
- [console/src/test/scala/io/joern/console/testing/ConsoleFixture.scala](console/src/test/scala/io/joern/console/testing/ConsoleFixture.scala)
- [joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/Main.scala](joern-cli/frontends/c2cpg/src/main/scala/io/joern/c2cpg/Main.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/FieldAccessTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/ScopeTests.scala)
- [joern-cli/frontends/rust2cpg/rust2cpg.sh](joern-cli/frontends/rust2cpg/rust2cpg.sh)
- [joern-cli/frontends/rust2cpg/src/main/resources/log4j2.xml](joern-cli/frontends/rust2cpg/src/main/resources/log4j2.xml)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/Base.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/CallGraph.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/ControlFlow.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/layers/TypeRelations.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/passes/typerelations/FieldAccessLinkerPass.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala](joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/AbstractJoernCliTest.scala](joern-cli/src/test/scala/io/joern/joerncli/AbstractJoernCliTest.scala)
- [querydb/src/main/scala/io/joern/dumpq/Main.scala](querydb/src/main/scala/io/joern/dumpq/Main.scala)
- [querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala](querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewNodeSteps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NewTagNodePairTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/layers/LayerCreator.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/NewNodeStepsTests.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/types/structure/MethodTests.scala)
- [tests/test-additionalfuncs.sc](tests/test-additionalfuncs.sc)
- [tests/test-cpg-callotherscript.sc](tests/test-cpg-callotherscript.sc)
- [tests/test-cpg.sc](tests/test-cpg.sc)

</details>



## Overview and Purpose

The `joern` CLI and interactive console provide the primary environment for interacting with Code Property Graphs (CPGs) in Joern. Built on top of an enhanced Scala REPL (`scala-repl-pp`), the console integrates language frontends, workspace management, query execution via the `semanticcpg` traversal DSL, and scripting support.

This section details the architecture and implementation of the interactive shell, configuration handling via `BridgeBase` [console/src/main/scala/io/joern/console/BridgeBase.scala:12-55](), workspace and project management via `Console` [console/src/main/scala/io/joern/console/Console.scala:23-38](), CPG generation via `ImportCode` and `CpgGeneratorFactory` [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:16-50](), [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:34-97](), and scripting execution capabilities.

Sources: [console/src/main/scala/io/joern/console/BridgeBase.scala:1-55](), [console/src/main/scala/io/joern/console/Console.scala:23-38](), [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:16-50](), [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:34-97]()

---

## Configuration and Argument Parsing (`BridgeBase`)

The command-line interface configuration and parsing logic are encapsulated in `BridgeBase` and its associated `Config` case class [console/src/main/scala/io/joern/console/BridgeBase.scala:12-55](). `BridgeBase` mixes in traits for interactive shells, script execution, plugin handling, and server mode.

### `Config` Structure
The `Config` case class defines command-line options including:
- Script execution (`scriptFile`, `params`, `predefFiles`) [console/src/main/scala/io/joern/console/BridgeBase.scala:13-16]()
- Lifecycle hooks (`runBefore`, `runAfter`) [console/src/main/scala/io/joern/console/BridgeBase.scala:17-18]()
- Classpath and dependency management (`additionalClasspathEntries`, `dependencies`, `resolvers`) [console/src/main/scala/io/joern/console/BridgeBase.scala:19-21,38-39]()
- Plugin management (`addPlugin`, `rmPlugin`, `pluginToRun`, `listPlugins`) [console/src/main/scala/io/joern/console/BridgeBase.scala:20-23]()
- Target source/language (`src`, `language`, `overwrite`, `store`) [console/src/main/scala/io/joern/console/BridgeBase.scala:24-27]()
- HTTP REST server options (`server`, `serverHost`, `serverPort`, `serverAuthUsername`, `serverAuthPassword`) [console/src/main/scala/io/joern/console/BridgeBase.scala:28-32]()

### Argument Parser Implementation
Using the `scopt` library, `BridgeBase.parseConfig` builds the command-line option parser [console/src/main/scala/io/joern/console/BridgeBase.scala:59-188](). It supports options such as `--script`, `--param`, `--import`, `--dep`, `--server`, and positional CPG path arguments.

Title: CLI Argument Flow to Script Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User executes 'joern --script analysis.sc --param inputPath=src/'"] --> ParseArgs["Command Line Parser"]
    end
    
    subgraph "Code Entity Space"
        ParseArgs -->|Populates| ConfigObj["io.joern.console.Config<br/>(BridgeBase.scala)"]
        ConfigObj -->|Passed to| BridgeTrait["io.joern.console.BridgeBase<br/>(InteractiveShell / ScriptExecution)"]
        BridgeTrait -->|Executes| ReplRunner["replpp.scripting.ScriptRunner"]
    end
```

Sources: [console/src/main/scala/io/joern/console/BridgeBase.scala:12-188]()

---

## Interactive Console and Workspace Management (`Console`)

The `Console[T]` class serves as the central runtime environment for workspace management, project state, and active CPG bindings [console/src/main/scala/io/joern/console/Console.scala:23-38]().

### Workspaces and Projects
Joern projects are organized within a workspace directory (defaulting to `$INSTALL_DIR/workspace` or `workspace/` in the working directory) [console/src/main/scala/io/joern/console/Console.scala:33-35](). 
- `workspace`: Provides access to `WorkspaceManager[T]`, enabling programmatic operations like `workspace.open`, `workspace.close`, `workspace.remove`, and `workspace.reset` [console/src/main/scala/io/joern/console/Console.scala:65-98]().
- `project`: Returns the currently active `Project` instance associated with the active CPG [console/src/main/scala/io/joern/console/Console.scala:121-124]().
- `cpg`: Implicitly returns the `Cpg` root object of the active project, serving as the entry point for all `semanticcpg` traversals [console/src/main/scala/io/joern/console/Console.scala:125-143]().

Title: Workspace and CPG Binding Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        ActiveProject["Active Project & CPG Explorer"] --> WorkspaceMethods["workspace.open() / workspace.remove()"]
    end
    
    subgraph "Code Entity Space"
        WorkspaceMethods --> WorkspaceMgr["io.joern.console.workspacehandling.WorkspaceManager"]
        WorkspaceMgr --> ProjectClass["io.joern.console.workspacehandling.Project"]
        ProjectClass --> CpgInstance["io.shiftleft.codepropertygraph.generated.Cpg"]
        CpgInstance --> SemanticCpgDSL["io.shiftleft.semanticcpg.language.*"]
    end
```

Sources: [console/src/main/scala/io/joern/console/Console.scala:23-145]()

---

## Code Import and CpgGeneratorFactory (`ImportCode`)

Code import and CPG generation inside the console are managed by `ImportCode` and `CpgGeneratorFactory` [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:16-50](), [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:34-97]().

### `ImportCode` Frontends
`ImportCode` exposes convenient builder methods for each supported language frontend:
- Source-based frontends (`c`, `cpp`, `java`, `kotlin`, `python`, `golang`, `javascript`, `jssrc`, `swiftsrc`, `csharpsrc`, `php`, `ruby`, `rust`, `abap`) [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:52-76]()
- Binary/bytecode frontends (`jvm`, `ghidra`, `csharp`, `llvm`) [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:55-72]()

When `importCode(inputPath)` is called without an explicit language argument, Joern delegates to `CpgGeneratorFactory.forCodeAt(inputPath)`, which heuristically inspects the files and directories (via `guessLanguage`) to determine the appropriate generator [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:35-50](), [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:37-45](), [console/src/main/scala/io/joern/console/cpgcreation/package.scala:48-122]().

`CpgGeneratorFactory` also handles running generators and post-processing/converting proto CPG outputs into Flatgraph databases via `convertProtoCpgToFlatgraph` [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:59-93]().

Sources: [console/src/main/scala/io/joern/console/cpgcreation/ImportCode.scala:1-152](), [console/src/main/scala/io/joern/console/cpgcreation/CpgGeneratorFactory.scala:34-97](), [console/src/main/scala/io/joern/console/cpgcreation/package.scala:1-131]()

---

## Scripting Support and Execution

Joern supports automated and batch analysis through Scala script files (`.sc`). 

- **Script Execution**: Invoking `joern --script <file.sc>` runs the script using `ScriptRunner` [console/src/main/scala/io/joern/console/BridgeBase.scala:7]().
- **Parameters**: CLI parameters passed via `--param key=value` are bound and made available to script entry points [console/src/main/scala/io/joern/console/BridgeBase.scala:69-80]().
- **Predefs and Hooks**: Additional source files can be compiled and added to the classpath using `--import`, while startup and shutdown code can be executed via `--runBefore` and `--runAfter` [console/src/main/scala/io/joern/console/BridgeBase.scala:81-100]().

Sources: [console/src/main/scala/io/joern/console/BridgeBase.scala:1-110]()

---

# Page: joern-scan

# joern-scan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/BridgeBase.scala](console/src/main/scala/io/joern/console/BridgeBase.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala](joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala)
- [querydb/src/main/scala/io/joern/dumpq/Main.scala](querydb/src/main/scala/io/joern/dumpq/Main.scala)
- [querydb/src/main/scala/io/joern/scanners/Crew.scala](querydb/src/main/scala/io/joern/scanners/Crew.scala)
- [querydb/src/main/scala/io/joern/scanners/QueryTags.scala](querydb/src/main/scala/io/joern/scanners/QueryTags.scala)
- [querydb/src/main/scala/io/joern/scanners/java/SpringExpressionLanguageInjection.scala](querydb/src/main/scala/io/joern/scanners/java/SpringExpressionLanguageInjection.scala)
- [querydb/src/main/scala/io/joern/scanners/php/MagicHash.scala](querydb/src/main/scala/io/joern/scanners/php/MagicHash.scala)
- [querydb/src/main/scala/io/joern/scanners/php/PhpJoern.scala](querydb/src/main/scala/io/joern/scanners/php/PhpJoern.scala)
- [querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala](querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala)
- [querydb/src/main/scala/io/joern/scanners/php/ShellExec.scala](querydb/src/main/scala/io/joern/scanners/php/ShellExec.scala)
- [querydb/src/test/scala/io/joern/scanners/php/MagicHashTests.scala](querydb/src/test/scala/io/joern/scanners/php/MagicHashTests.scala)
- [querydb/src/test/scala/io/joern/scanners/php/PHPJoernTests.scala](querydb/src/test/scala/io/joern/scanners/php/PHPJoernTests.scala)
- [querydb/src/test/scala/io/joern/suites/PHPQueryTestSuite.scala](querydb/src/test/scala/io/joern/suites/PHPQueryTestSuite.scala)
- [querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala](querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala)
- [tests/test-additionalfuncs.sc](tests/test-additionalfuncs.sc)
- [tests/test-cpg-callotherscript.sc](tests/test-cpg-callotherscript.sc)
- [tests/test-cpg.sc](tests/test-cpg.sc)

</details>



`joern-scan` is a command-line tool for batch execution of security queries against source code. It processes code through language frontends to generate Code Property Graphs (CPGs), then executes queries from the querydb plugin to identify vulnerabilities. Results are output in SARIF format for integration with security tooling.

This page documents the shell wrapper, query execution mechanism, SARIF output format, and integration with the querydb plugin. For interactive analysis, see the Joern console documentation. For query authoring and management, see the Query Database documentation.

## Architecture and Main Entry Point

`joern-scan` operates as a standalone command-line tool that orchestrates CPG generation, query execution, and result reporting. It is implemented via `io.joern.joerncli.JoernScan`, which extends `io.joern.console.BridgeBase` to leverage Joern's REPL infrastructure and plugin management system [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CLI["joern-scan CLI command"]
        DUMP["Query Dump & Metadata"]
        SCAN["Vulnerability Scanning"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MAIN["io.joern.joerncli.JoernScan.main()<br/>joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala"]
        CONFIG["io.joern.joerncli.JoernScanConfig<br/>joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala"]
        BRIDGE["io.joern.console.BridgeBase<br/>console/src/main/scala/io/joern/console/BridgeBase.scala"]
        DUMPQ["io.joern.dumpq.Main<br/>querydb/src/main/scala/io/joern/dumpq/Main.scala"]
    end

    CLI --> MAIN
    MAIN --> CONFIG
    CONFIG --> BRIDGE
    MAIN --> DUMPQ

    DUMP -.-> DUMPQ
    SCAN -.-> BRIDGE
```

**Figure 1**: Bridging Natural Language concepts to `JoernScan` and `BridgeBase` code entities.

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43-54](), [console/src/main/scala/io/joern/console/BridgeBase.scala:55-55]()

## Command-Line Interface and Configuration

The command-line arguments for `joern-scan` are parsed via an `scopt` option parser defined in `JoernScan.optionParser`, populating an instance of `JoernScanConfig` [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:27-117](). 

### `JoernScanConfig` Options

The configuration class `JoernScanConfig` holds operational parameters:
- `src`: Source code directory to scan [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:28]()
- `overwrite`: Overwrite CPG if it already exists [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:29]()
- `store`: Store graph changes made by the scanner [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:30]()
- `dump`: Dump available queries to JSON [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:31]()
- `dumpDestination`: Target file path for the query JSON dump [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:32]()
- `listQueryNames`: Print a list of available query names [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:33]()
- `updateQueryDb`: Trigger query database update [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:34]()
- `queryDbVersion`: Version string for query database installation [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:35]()
- `maxCallDepth`: Call depth limit for interprocedural analysis (`depth`) [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:36]()
- `names`: Comma-separated query names filter [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:37]()
- `tags`: Comma-separated query tags filter [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:38]()
- `language`: Target source language [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:39]()
- `listLanguages`: List available language options [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:40]()

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:27-41]()

## Query Database and Reflection Discovery

Queries executed by `joern-scan` are packaged inside plugins or modules leveraging `QueryDatabase` and `QueryBundle`. 

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        QUERY_DEF["Security Query Definition"]
        TAGS["Query Tags & Authors"]
        DB_SERIALIZATION["JSON Query Serialization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        QDB["io.joern.console.QueryDatabase<br/>console/src/main/scala/io/joern/console/QueryDatabase.scala"]
        BUNDLE["io.joern.console.QueryBundle<br/>console/src/main/scala/io/joern/console/QueryBundle.scala"]
        TAGS_OBJ["io.joern.scanners.QueryTags<br/>querydb/src/main/scala/io/joern/scanners/QueryTags.scala"]
        CREW["io.joern.scanners.Crew<br/>querydb/src/main/scala/io/joern/scanners/Crew.scala"]
        SERIALIZER["io.joern.console.QueryJsonSerialization<br/>console/src/main/scala/io/joern/console/QueryJsonSerialization.scala"]
    end

    QUERY_DEF --> BUNDLE
    TAGS --> TAGS_OBJ
    TAGS --> CREW
    DB_SERIALIZATION --> SERIALIZER

    QDB --> BUNDLE
    SERIALIZER --> QDB
```

**Figure 2**: Mapping query management concepts to `QueryDatabase`, `QueryBundle`, and serialization classes.

Sources: [querydb/src/main/scala/io/joern/scanners/QueryTags.scala:3-29](), [querydb/src/main/scala/io/joern/scanners/Crew.scala:3-15](), [querydb/src/main/scala/io/joern/dumpq/Main.scala:1-37]()

## Execution Flow and Plugin Integration

When `joern-scan` executes without special metadata flags (such as `--dump` or `--updatedb`), it invokes `runScanPlugin(config, frontendArgs)` [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:119-131]().

```mermaid
graph TB
    subgraph ExecutionFlow["joern-scan Execution Flow"]
        MAIN["JoernScan.main(args)"]
        PARSE["scopt parses JoernScanConfig"]
        CHECK_MODE{{"Mode check"}}
        DUMP["dumpQueriesAsJson()"]
        UPDATE["updateQueryDatabase()"]
        SCAN["runScanPlugin()"]
        INIT_OPTS["Configure Scan.defaultOpts<br/>names, tags, maxCallDepth"]
        RUN_SHELL["Run io.joern.console.Config<br/>with pluginToRun = Some('scan')"]
    end

    MAIN --> PARSE
    PARSE --> CHECK_MODE
    CHECK_MODE -->|"--dump"| DUMP
    CHECK_MODE -->|"--updatedb"| UPDATE
    CHECK_MODE -->|Standard scan| SCAN
    SCAN --> INIT_OPTS
    INIT_OPTS --> RUN_SHELL
```

**Figure 3**: Control flow within `JoernScan`.

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:48-182]()

## Output Formats: JSON Dump and SARIF

`joern-scan` supports exporting query metadata to JSON via `dumpQueriesAsJson` using `QueryJsonSerialization` [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:133-139]() and `io.joern.dumpq.Main` [querydb/src/main/scala/io/joern/dumpq/Main.scala:16-23]():

```scala
  private def dumpQueriesAsJson(outFileName: String): Unit = {
    implicit val engineContext: EngineContext = EngineContext(NoSemantics)
    val queryDb                               = new QueryDatabase(new JoernDefaultArgumentProvider(0))
    val outFile                               = Paths.get(outFileName)
    Files.writeString(outFile, QueryJsonSerialization.write(queryDb.allQueries))
    println(s"Queries written to: $outFileName")
  }
```
[joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:133-139]()

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:133-139](), [querydb/src/main/scala/io/joern/dumpq/Main.scala:16-23]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/containers.yml](.github/workflows/containers.yml)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-github.yml](.github/workflows/release-github.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-deps.yml](.github/workflows/upgrade-deps.yml)
- [README.md](README.md)
- [c2cpg.sh](c2cpg.sh)
- [joern-cli/src/universal/c2cpg.sh](joern-cli/src/universal/c2cpg.sh)
- [joern-cli/src/universal/conf/log4j2.xml](joern-cli/src/universal/conf/log4j2.xml)
- [joern-cli/src/universal/ghidra2cpg](joern-cli/src/universal/ghidra2cpg)
- [joern-cli/src/universal/javasrc2cpg](joern-cli/src/universal/javasrc2cpg)
- [joern-cli/src/universal/jimple2cpg](joern-cli/src/universal/jimple2cpg)
- [joern-cli/src/universal/joern](joern-cli/src/universal/joern)
- [joern-cli/src/universal/joern-cpg2scpg](joern-cli/src/universal/joern-cpg2scpg)
- [joern-cli/src/universal/joern-parse](joern-cli/src/universal/joern-parse)
- [joern-cli/src/universal/joern-scan](joern-cli/src/universal/joern-scan)
- [joern-install.sh](joern-install.sh)
- [querydb/README.md](querydb/README.md)
- [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala](querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala)
- [testDistro.py](testDistro.py)

</details>



This page provides instructions for installing Joern using the automated installation script `joern-install.sh`, container images, and source builds. It details option handling, platform detection, dependency management, plugin configuration, and verification suites.

---

## System Requirements

Joern requires a modern Java runtime environment and supports major operating systems through pre-built CLI distributions or container runtimes.

| Component | Requirement / Specification | Purpose |
|-----------|---------------------------|---------|
| JDK | Version 21 (Temurin / OpenJDK) | Core runtime environment for Scala/Java platform [README.md:32](), [.github/workflows/pr.yml:16-17]() |
| Operating System | Linux (x86_64, arm64), macOS (x86_64, arm64), Windows (x86_64, arm64) | Cross-platform host support [.github/workflows/release-github.yml:31-42]() |
| Optional Tooling | `gcc` and `g++` | Auto-discovery of C/C++ system headers during CPG generation [README.md:33]() |
| Build Tooling | `sbt` (Scala Build Tool) | Building and packaging from source [README.md:62]() |

Sources: [.github/workflows/pr.yml:16-17](), [.github/workflows/release-github.yml:31-42](), [README.md:30-34]()

---

## Installation Script (`joern-install.sh`)

The `joern-install.sh` script automates downloading, extracting, and linking the Joern CLI distribution for Linux and macOS environments.

### Command-Line Arguments and Options

The script parses command-line flags using a `while` loop that shifts arguments [joern-install.sh:45-72]():

- `--interactive`: Prompts the user interactively for installation directory, symbolic links, and version selection [joern-install.sh:48-50](), [joern-install.sh:91-120]().
- `--no-download`: Skips remote artifact fetching, performing local distribution creation via `sbt createDistribution` [joern-install.sh:51-53](), [joern-install.sh:179-181]().
- `--reinstall`: Permits overwriting an existing installation directory [joern-install.sh:54-56](), [joern-install.sh:135-144]().
- `--without-plugins`: Disables installation of default plugins (`INSTALL_DEFAULT_PLUGINS=false`) [joern-install.sh:57-59]().
- `--install-dir=*`: Specifies a custom target directory (`CUSTOM_INSTALL_DIR`) [joern-install.sh:60-62]().
- `--version=*`: Targets a specific Joern release version/tag (`CUSTOM_VERSION`) [joern-install.sh:63-65]().

Sources: [joern-install.sh:45-72](), [joern-install.sh:91-120](), [joern-install.sh:135-181]()

### Platform Detection and Artifact Retrieval

The script detects the host operating system and hardware architecture via `detect_platform()` [joern-install.sh:157-174]() to select the appropriate archive:

```mermaid
graph TD
    Start["joern-install.sh Execution"] --> ParseArgs["Parse CLI Arguments<br/>[joern-install.sh:45-72]"]
    ParseArgs --> CheckRoot{"Root User?"}
    
    CheckRoot -- "Yes" --> SetRootPath["JOERN_DEFAULT_INSTALL_DIR=/opt/joern<br/>[joern-install.sh:76-78]"]
    CheckRoot -- "No" --> SetUserPath["JOERN_DEFAULT_INSTALL_DIR=~/bin/joern<br/>[joern-install.sh:74-75]"]
    
    SetRootPath --> DetectPlatform["detect_platform()<br/>[joern-install.sh:157-174]"]
    SetUserPath --> DetectPlatform
    
    DetectPlatform --> CheckOS{"uname -s"}
    CheckOS -- "Linux" --> CheckArchLinux{"uname -m"}
    CheckArchLinux -- "aarch64 / arm64" --> LinuxArm["linux-arm64"]
    CheckArchLinux -- "default" --> LinuxX64["linux-x86_64"]
    
    CheckOS -- "Darwin" --> CheckArchMac{"uname -m"}
    CheckArchMac -- "arm64" --> MacArm["macos-arm64"]
    CheckArchMac -- "default" --> MacX64["macos-x86_64"]
    
    LinuxArm --> BuildZipName["JOERN_ZIP=joern-cli-PLATFORM.zip<br/>[joern-install.sh:176-177]"]
    LinuxX64 --> BuildZipName
    MacArm --> BuildZipName
    MacX64 --> BuildZipName
    
    BuildZipName --> DownloadCurl["curl GitHub Releases API<br/>[joern-install.sh:183-188]"]
    DownloadCurl --> ExtractUnzip["unzip joern-cli.zip to JOERN_INSTALL_DIR<br/>[joern-install.sh:190]"]
    ExtractUnzip --> LinkBinaries["Create Symlinks in JOERN_LINK_DIR<br/>[joern-install.sh:197-211]"]
```

Sources: [joern-install.sh:45-78](), [joern-install.sh:157-211]()

---

## Containerized Deployment

Joern publishes multi-architecture container images via GitHub Actions workflows [.github/workflows/containers.yml:1-49]() hosted under `ghcr.io/joernio/`.

### Container Image Variants

| Image Name | Base Environment | Platform Support | Target Use Case |
|------------|------------------|------------------|-----------------|
| `ghcr.io/joernio/joern` | AlmaLinux | `linux/amd64`, `linux/arm64` | Standard production analysis [.github/workflows/containers.yml:43]() |
| `ghcr.io/joernio/joern-slim` | Slim Runtime | `linux/amd64` | Minimal footprint environments [.github/workflows/containers.yml:62]() |
| `ghcr.io/joernio/joern-alma8` | AlmaLinux 8 | `linux/amd64` | Legacy hosts without SSE4.2 CPU flags [README.md:97-98](), [.github/workflows/containers.yml:81]() |

### Container Execution Examples

Run Joern interactively mounting the current working directory:
```bash
docker run --rm -it -v /tmp:/tmp -v $(pwd):/app:rw -w /app -t ghcr.io/joernio/joern joern
```

Run Joern in server mode:
```bash
docker run --rm -it -v /tmp:/tmp -v $(pwd):/app:rw -w /app -t ghcr.io/joernio/joern joern --server
```

Sources: [.github/workflows/containers.yml:1-86](), [README.md:85-100]()

---

## Plugin Management and QueryDB Setup

Joern supports extensible runtime modules through its plugin architecture, managed by `PluginManager`.

### Plugin Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
        PluginManager["PluginManager"]
        PluginDir["pluginDir: Option[Path]<br/>installDir / 'lib'"]
        AddMethod["add(zipFileName: String)"]
        RmMethod["rm(pluginName: String)"]
        ListMethod["listPlugins(): List[String]"]
    end
    
    subgraph "Filesystem / Artifacts"
        QueryDbZip["querydb.zip<br/>Pre-packaged vulnerability queries"]
        ExtractedJars["joernext-{name}-{version}.jar"]
    end
    
    QueryDbZip --> AddMethod
    PluginManager --> PluginDir
    AddMethod --> ExtractedJars
    ExtractedJars --> PluginDir
    PluginManager --> RmMethod
    PluginManager --> ListMethod
```

The `PluginManager` handles extraction of plugin archive files (`.zip`), verifies target directories (`installDir / 'lib'`), and extracts plugin JARs so they are loaded upon subsequent JVM initialization.

Sources: [.github/workflows/release-github.yml:97-114]()

---

## Installation Verification (`testDistro.py`)

The distribution testing suite `testDistro.py` validates built artifacts across frontends, scripting engines, query databases, and dataflow slicing tools.

### Test Workflow Architecture

```mermaid
graph LR
    subgraph "Test Execution"
        TestRunner["TestRunner<br/>[testDistro.py:41-119]"]
        FrontendSmoke["frontends_smoketest()<br/>[testDistro.py:132-138]"]
        FrontendTests["frontends_tests()<br/>[testDistro.py:140-159]"]
        ScriptsTest["scripts_test()<br/>[testDistro.py:161-180]"]
    end
    
    TestRunner --> FrontendSmoke
    FrontendSmoke --> FrontendTests
    FrontendTests --> ScriptsTest
```

The test runner validates language frontends against expected method counts and signature names (e.g., verifying `c` frontends discover `print_number` and `javasrc` discovers `callsExternalMethod`) [testDistro.py:54-62]().

Sources: [testDistro.py:41-180]()

---

## Development Environment Setup

For contributors building Joern from source, the development environment utilizes `sbt` and an optional containerized setup.

### Source Build and Test Procedure

1. **Verify Prerequisites**: Ensure JDK 21 and `sbt` are installed on your host system [README.md:60-63]().
2. **Stage Frontends**: Staging compiles frontend binary dependencies required for integration testing [README.md:67-75]():
   ```bash
   sbt "c2cpg/stage ; jssrc2cpg/stage ; javasrc2cpg/stage"
   ```
3. **Run Full Test Suite**:
   ```bash
   sbt testFull
   ```

Sources: [.github/workflows/pr.yml:16-22](), [README.md:60-81]()

---

## Troubleshooting

| Symptom / Error | Root Cause | Remediation |
|-----------------|------------|-------------|
| `Unsupported major.minor version` | Host is running an older JDK version instead of JDK 21 | Ensure `JAVA_HOME` points to JDK 21 [README.md:32]() |
| Permission denied on `/usr/local/bin` | Non-root execution attempting to write system-wide symlinks | Run `joern-install.sh` with `sudo`, or install to local bin directory `~/bin/joern` [joern-install.sh:74-78](), [joern-install.sh:192-211]() |
| Missing C/C++ header resolution | Host lacks system compilation toolchains | Install `gcc` and `g++` on the host system [README.md:33]() |
| `astgen` binary execution failure | Unsupported host platform architecture | Reinstall using the platform-specific release archive matching your CPU architecture |

Sources: [README.md:30-34](), [joern-install.sh:74-78](), [joern-install.sh:192-211]()

---

# Page: Query Database

# Query Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [querydb/src/main/scala/io/joern/scanners/Crew.scala](querydb/src/main/scala/io/joern/scanners/Crew.scala)
- [querydb/src/main/scala/io/joern/scanners/QueryTags.scala](querydb/src/main/scala/io/joern/scanners/QueryTags.scala)
- [querydb/src/main/scala/io/joern/scanners/c/CopyLoops.scala](querydb/src/main/scala/io/joern/scanners/c/CopyLoops.scala)
- [querydb/src/main/scala/io/joern/scanners/c/CredentialDrop.scala](querydb/src/main/scala/io/joern/scanners/c/CredentialDrop.scala)
- [querydb/src/main/scala/io/joern/scanners/c/DangerousFunctions.scala](querydb/src/main/scala/io/joern/scanners/c/DangerousFunctions.scala)
- [querydb/src/main/scala/io/joern/scanners/c/FileOpRace.scala](querydb/src/main/scala/io/joern/scanners/c/FileOpRace.scala)
- [querydb/src/main/scala/io/joern/scanners/c/HeapBasedOverflow.scala](querydb/src/main/scala/io/joern/scanners/c/HeapBasedOverflow.scala)
- [querydb/src/main/scala/io/joern/scanners/c/IntegerTruncations.scala](querydb/src/main/scala/io/joern/scanners/c/IntegerTruncations.scala)
- [querydb/src/main/scala/io/joern/scanners/c/MissingLengthCheck.scala](querydb/src/main/scala/io/joern/scanners/c/MissingLengthCheck.scala)
- [querydb/src/main/scala/io/joern/scanners/c/NullTermination.scala](querydb/src/main/scala/io/joern/scanners/c/NullTermination.scala)
- [querydb/src/main/scala/io/joern/scanners/c/QueryLangExtensions.scala](querydb/src/main/scala/io/joern/scanners/c/QueryLangExtensions.scala)
- [querydb/src/main/scala/io/joern/scanners/c/RetvalChecks.scala](querydb/src/main/scala/io/joern/scanners/c/RetvalChecks.scala)
- [querydb/src/main/scala/io/joern/scanners/c/UseAfterFree.scala](querydb/src/main/scala/io/joern/scanners/c/UseAfterFree.scala)
- [querydb/src/main/scala/io/joern/scanners/ghidra/UserInputIntoDangerousFunctions.scala](querydb/src/main/scala/io/joern/scanners/ghidra/UserInputIntoDangerousFunctions.scala)
- [querydb/src/main/scala/io/joern/scanners/java/CertificateChecks.scala](querydb/src/main/scala/io/joern/scanners/java/CertificateChecks.scala)
- [querydb/src/main/scala/io/joern/scanners/java/CrossSiteScripting.scala](querydb/src/main/scala/io/joern/scanners/java/CrossSiteScripting.scala)
- [querydb/src/main/scala/io/joern/scanners/java/SQLInjection.scala](querydb/src/main/scala/io/joern/scanners/java/SQLInjection.scala)
- [querydb/src/main/scala/io/joern/scanners/java/SpringExpressionLanguageInjection.scala](querydb/src/main/scala/io/joern/scanners/java/SpringExpressionLanguageInjection.scala)
- [querydb/src/main/scala/io/joern/scanners/php/MagicHash.scala](querydb/src/main/scala/io/joern/scanners/php/MagicHash.scala)
- [querydb/src/main/scala/io/joern/scanners/php/PhpJoern.scala](querydb/src/main/scala/io/joern/scanners/php/PhpJoern.scala)
- [querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala](querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala)
- [querydb/src/main/scala/io/joern/scanners/php/ShellExec.scala](querydb/src/main/scala/io/joern/scanners/php/ShellExec.scala)
- [querydb/src/test/scala/io/joern/scanners/php/MagicHashTests.scala](querydb/src/test/scala/io/joern/scanners/php/MagicHashTests.scala)
- [querydb/src/test/scala/io/joern/scanners/php/PHPJoernTests.scala](querydb/src/test/scala/io/joern/scanners/php/PHPJoernTests.scala)
- [querydb/src/test/scala/io/joern/suites/PHPQueryTestSuite.scala](querydb/src/test/scala/io/joern/suites/PHPQueryTestSuite.scala)

</details>



## Purpose and Scope

The Query Database (`querydb`) is a plugin system for Joern that provides pre-packaged vulnerability detection queries and code quality checks. It transforms Joern from a code analysis framework into a ready-to-run code scanning tool. The database is distributed both as a standalone library and as a Joern extension that can be dynamically loaded at runtime.

Sources: [querydb/README.md:1-22](), [README.md:133-141]()

## Architecture Overview

The Query Database implements a plugin architecture where queries are organized into bundles and automatically discovered at runtime through annotations and reflection over the `io.joern.scanners` package.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        QueryDatabaseSystem[""Query Database Plugin System""]
        QueryCollection[""Pre-Packaged Vulnerability Queries""]
        DynamicLoading[""Runtime Plugin Discovery""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        QueryDatabaseClass["io.joern.console.QueryDatabase"]
        QueryBundleTrait["io.joern.scanners.QueryBundle"]
        QueryMacro["io.joern.macros.QueryMacros.@q"]
        PluginManagerClass["io.joern.console.PluginManager"]
    end

    QueryDatabaseSystem --> QueryDatabaseClass
    QueryCollection --> QueryBundleTrait
    DynamicLoading --> PluginManagerClass
    QueryBundleTrait --> QueryMacro
```
**Diagram: Natural Language to Code Entity Mapping for Query DB**
Sources: [querydb/README.md:13-21](), [console/src/test/scala/io/joern/console/PluginManagerTests.scala:1-78](), [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala:1-23]()

```mermaid
graph TB
    subgraph "Plugin Distribution"
        QueryDBZip["querydb.zip<br/>Release Artifact"]
        JARFiles["JAR Files<br/>Compiled Queries"]
        QueryDBZip --> JARFiles
    end
    
    subgraph "Installation"
        PluginManager["PluginManager<br/>PluginManager.scala"]
        PluginDir["Plugin Directory<br/>~/.joern/plugins/"]
        PluginManager -->|"extracts to"| PluginDir
    end
    
    subgraph "Runtime Loading"
        JoernCLI["joern / joern-scan"]
        QueryDatabase["QueryDatabase<br/>io.joern.console.QueryDatabase"]
        ArgumentProvider["QDBArgumentProvider"]
        JoernCLI --> QueryDatabase
        QueryDatabase --> ArgumentProvider
    end
    
    subgraph "Query Organization"
        PackageRoot["io.joern.scanners"]
        QueryBundles["QueryBundle Objects<br/>e.g., HeapBasedOverflow, NullTermination"]
        AnnotatedQueries["@q Annotated Methods<br/>Individual Queries"]
        
        PackageRoot --> QueryBundles
        QueryBundles --> AnnotatedQueries
    end
    
    subgraph "Query Structure"
        QueryMake["Query.make()<br/>Factory Method"]
        QueryMetadata["name, author, title,<br/>description, score, tags"]
        TraversalFunc["cpg => Traversal<br/>CPG Query Logic"]
        
        AnnotatedQueries --> QueryMake
        QueryMake --> QueryMetadata
        QueryMake --> TraversalFunc
    end
    
    JARFiles -.->|"loaded by"| PluginManager
    QueryDatabase -.->|"discovers"| QueryBundles
    AnnotatedQueries -.->|"executed via"| JoernCLI
```
**Diagram: Query Database Plugin Architecture**
Sources: [querydb/README.md:13-21](), [console/src/test/scala/io/joern/console/PluginManagerTests.scala:1-78](), [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala:1-23]()

### Core Components

| Component | Purpose | Key Classes/Files |
|-----------|---------|-------------------|
| **PluginManager** | Manages installation, removal, and listing of plugins | `io.joern.console.PluginManager` |
| **QueryDatabase** | Discovers and organizes all available queries at runtime | `io.joern.console.QueryDatabase` |
| **QueryBundle** | Base class for organizing related queries into logical groups | `io.joern.scanners.QueryBundle` |
| **Query** | Represents an individual security or quality check with metadata | `Query.make()` factory method |
| **@q Annotation** | Marks methods as automatically discoverable queries | `io.joern.macros.QueryMacros.@q` |

Sources: [querydb/README.md:49-95](), [console/src/test/scala/io/joern/console/PluginManagerTests.scala:24-50]()

## Pre-Packaged Vulnerability Queries

The Query Database includes pre-packaged queries targeting multiple languages including C, Java, PHP, and Android. These are structured under language-specific packages.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Vulnerability Domain Space"]
        CHeapOverflows[""C Heap Buffer Overflows""]
        PHPSqlInjections[""PHP SQL Injections""]
        AndroidMisconfig[""Android App Misconfigurations""]
    end

    subgraph CodeEntitySpace["Scala Query Implementation Space"]
        CHeapOverflowsModule["io.joern.scanners.c.HeapBasedOverflow"]
        CNullTermModule["io.joern.scanners.c.NullTermination"]
        CUafModule["io.joern.scanners.c.UseAfterFree"]
        PhpSqlModule["io.joern.scanners.php.SQLInjection"]
        AndroidMisconfigModule["io.joern.scanners.android.Misconfigurations"]
    end

    CHeapOverflows --> CHeapOverflowsModule
    CHeapOverflows --> CNullTermModule
    CHeapOverflows --> CUafModule
    PHPSqlInjections --> PhpSqlModule
    AndroidMisconfig --> AndroidMisconfigModule
```
**Diagram: Vulnerability Domains Mapped to Query Packages**
Sources: [querydb/src/main/scala/io/joern/scanners/c/HeapBasedOverflow.scala:11-69](), [querydb/src/main/scala/io/joern/scanners/c/NullTermination.scala:11-83](), [querydb/src/main/scala/io/joern/scanners/c/UseAfterFree.scala:12-257](), [querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala:1-39]()

### C/C++ Queries
C queries focus on low-level memory safety vulnerabilities, integer overflows, and string handling issues:
- **Heap-Based Overflows**: Implemented in `io.joern.scanners.c.HeapBasedOverflow` [querydb/src/main/scala/io/joern/scanners/c/HeapBasedOverflow.scala:11-69](), detecting dangerous copy operations into heap-allocated buffers (`mallocMemcpyIntOverflow`).
- **Null Termination**: Implemented in `io.joern.scanners.c.NullTermination` [querydb/src/main/scala/io/joern/scanners/c/NullTermination.scala:11-83](), identifying missing null terminations in functions like `strncpy` (`strncpyNoNullTerm`).
- **Use-After-Free**: Implemented in `io.joern.scanners.c.UseAfterFree` [querydb/src/main/scala/io/joern/scanners/c/UseAfterFree.scala:12-202](), tracking un-reassigned freed structure fields and returned values (`freeFieldNoReassign`, `freeReturnedValue`, `freePostDominatesUsage`).
- **Copy Loops**: Implemented in `io.joern.scanners.c.CopyLoops` [querydb/src/main/scala/io/joern/scanners/c/CopyLoops.scala:8-64](), finding array indexing patterns inside loops.

Sources: [querydb/src/main/scala/io/joern/scanners/c/HeapBasedOverflow.scala:1-69](), [querydb/src/main/scala/io/joern/scanners/c/NullTermination.scala:1-83](), [querydb/src/main/scala/io/joern/scanners/c/UseAfterFree.scala:1-80](), [querydb/src/main/scala/io/joern/scanners/c/CopyLoops.scala:1-64]()

### PHP, Java and Android Queries
- **PHP**: Contains modules for SQL Injection (`io.joern.scanners.php.SQLInjection`), Shell Execution (`io.joern.scanners.php.ShellExec`), and Magic Hash comparisons (`io.joern.scanners.php.MagicHash`).
- **Java**: Includes framework-specific checks like Spring Expression Language (SpEL) injection (`io.joern.scanners.java.SpringExpressionLanguageInjection`).
- **Android**: Provides checks for manifest and component misconfigurations (`io.joern.scanners.android.Misconfigurations`), arbitrary file writes (`io.joern.scanners.android.ArbitraryFileWrites`), and unprotected application components (`io.joern.scanners.android.UnprotectedAppParts`).

Sources: [querydb/src/main/scala/io/joern/scanners/php/SQLInjection.scala:1-39](), [querydb/src/main/scala/io/joern/scanners/java/SpringExpressionLanguageInjection.scala:1-87](), [querydb/src/main/scala/io/joern/scanners/php/MagicHash.scala:1-49]()

## Query Tags and Crew Metadata

Queries are organized using standard taxonomy metadata defined in `io.joern.scanners.QueryTags` and author attribution defined in `io.joern.scanners.Crew`.

### Query Tags (`QueryTags`)
`QueryTags` defines categorization constants used across bundles:
- **Default/Scope**: `QueryTags.default`, `QueryTags.posix`, `QueryTags.android` [querydb/src/main/scala/io/joern/scanners/QueryTags.scala:5-8]()
- **Vulnerability Types**: `QueryTags.raceCondition`, `QueryTags.alloc`, `QueryTags.badfn`, `QueryTags.badimpl`, `QueryTags.setxid`, `QueryTags.metrics`, `QueryTags.uaf`, `QueryTags.xss`, `QueryTags.integers`, `QueryTags.strings`, `QueryTags.sqlInjection`, `QueryTags.misconfiguration`, `QueryTags.insecureNetworkTraffic`, `QueryTags.pathTraversal`, `QueryTags.cryptography`, `QueryTags.remoteCodeExecution`, `QueryTags.magicHash` [querydb/src/main/scala/io/joern/scanners/QueryTags.scala:10-28]()

Sources: [querydb/src/main/scala/io/joern/scanners/QueryTags.scala:1-29]()

### Crew Metadata (`Crew`)
Author handles are centralized in `io.joern.scanners.Crew`:
- `Crew.suchakra` (`@tuxology`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:5-5]()
- `Crew.niko` (`@0x4D5A`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:6-6]()
- `Crew.fabs` (`@fabsx00`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:7-7]()
- `Crew.claudiu` (`@ursachec`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:8-8]()
- `Crew.malte` (`@maltek`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:9-9]()
- `Crew.dave` (`@DavidBakerEffendi`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:10-10]()
- `Crew.SJ1iu` (`@piggyctf`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:11-11]()
- `Crew.yichao` (`@yichaoxu`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:12-12]()
- `Crew.penghui` (`@peng-hui`) [querydb/src/main/scala/io/joern/scanners/Crew.scala:13-13]()

Sources: [querydb/src/main/scala/io/joern/scanners/Crew.scala:1-15]()

## Plugin Installation and Management

```mermaid
graph LR
    subgraph "Installation Methods"
        JoernInstall["joern-install.sh<br/>--install-default-plugins"]
        ManualInstall["joern --add-plugin<br/>querydb.zip"]
        UpdateDB["joern-scan --updatedb<br/>--dbversion VERSION"]
    end
    
    subgraph "Plugin Manager Operations"
        AddPlugin["PluginManager.add()<br/>Extract ZIP"]
        CopyJARs["Copy JARs to<br/>Plugin Directory"]
        ValidateZIP["Validate ZIP<br/>Structure"]
        
        AddPlugin --> ValidateZIP
        ValidateZIP --> CopyJARs
    end
    
    subgraph "Plugin Directory"
        PluginPath["~/.joern/plugins/ or<br/>/opt/joern/plugins/"]
        PluginJARs["joernext-*.jar<br/>Query Implementations"]
        
        PluginPath --> PluginJARs
    end
    
    subgraph "Plugin Removal"
        RemovePlugin["PluginManager.rm('name')"]
        DeleteJARs["Delete Plugin JARs"]
        
        RemovePlugin --> DeleteJARs
    end
    
    JoernInstall --> AddPlugin
    ManualInstall --> AddPlugin
    UpdateDB --> AddPlugin
    CopyJARs --> PluginPath
    DeleteJARs -.->|"removes from"| PluginPath
```
**Diagram: Plugin Installation and Management Flow**
Sources: [console/src/test/scala/io/joern/console/PluginManagerTests.scala:13-50]()

## Writing Custom Queries

### Query Development Rules
1. **Package Location**: Place custom queries in sub-packages of `io.joern.scanners`.
2. **QueryBundle**: Extend `QueryBundle` in a Scala `object`.
3. **Annotation**: Annotate query methods with `@q`.
4. **Parameters**: Provide default values for all parameters to allow parameterless execution.
5. **Metadata**: Build queries via `Query.make()`, supplying name, author, title, description, score, traversal logic, and tags.

Sources: [querydb/README.md:49-60]()

### Example Query Implementation
```scala
object Metrics extends QueryBundle {

  @q
  def tooManyParameters(n: Int = 4): Query =
    Query.make(
      name = "too-many-params",
      author = Crew.fabs,
      title = s"Number of parameters larger than $n",
      description = s"This query identifies functions with more than $n formal parameters",
      score = 1.0,
      withStrRep({ cpg =>
        cpg.method.internal.filter(_.parameter.size > n)
      }),
      tags = List(QueryTags.metrics)
    )
}
```
Sources: [querydb/README.md:64-96]()

## Testing and Validation

Queries are validated via unit tests and automated test suites. The `AllBundlesTestSuite` ensures that query names remain globally unique across all query bundles.

```mermaid
graph TB
    subgraph "Test Structure"
        TestClass["class MetricsTests<br/>extends Suite"]
        TestCode["override val code<br/>= Test Source Code"]
        TestMethod["'test description' in {...}"]
        
        TestClass --> TestCode
        TestClass --> TestMethod
    end
    
    subgraph "Test Execution"
        CreateCPG["Implicit CPG Creation<br/>from code String"]
        ExecuteQuery["Metrics.tooManyParameters(4)(cpg)"]
        ValidateResults["Match on Results<br/>Verify Evidence"]
        
        TestCode --> CreateCPG
        TestMethod --> ExecuteQuery
        CreateCPG --> ExecuteQuery
        ExecuteQuery --> ValidateResults
    end
    
    subgraph "Assertions"
        CheckEvidence["results.map(_.evidence)"]
        VerifyMethod["method.name shouldBe 'expected'"]
        
        ValidateResults --> CheckEvidence
        CheckEvidence --> VerifyMethod
    end
```
**Diagram: Query Testing Framework**
Sources: [querydb/README.md:98-121](), [querydb/src/test/scala/io/joern/suites/AllBundlesTestSuite.scala:1-23]()

---

# Page: Other Tools and Scripts

# Other Tools and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c2cpg.sh](c2cpg.sh)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/package.scala)
- [joern-cli/JOERN_SLICE.md](joern-cli/JOERN_SLICE.md)
- [joern-cli/src/main/resources/scripts/c/const-ish.sc](joern-cli/src/main/resources/scripts/c/const-ish.sc)
- [joern-cli/src/main/resources/scripts/c/malloc-leak.sc](joern-cli/src/main/resources/scripts/c/malloc-leak.sc)
- [joern-cli/src/main/resources/scripts/c/malloc-overflow.sc](joern-cli/src/main/resources/scripts/c/malloc-overflow.sc)
- [joern-cli/src/main/resources/scripts/c/pointer-to-int.sc](joern-cli/src/main/resources/scripts/c/pointer-to-int.sc)
- [joern-cli/src/main/resources/scripts/c/syscalls.sc](joern-cli/src/main/resources/scripts/c/syscalls.sc)
- [joern-cli/src/main/resources/scripts/c/userspace-memory-access.sc](joern-cli/src/main/resources/scripts/c/userspace-memory-access.sc)
- [joern-cli/src/main/scala/io/joern/joerncli/CpgBasedTool.scala](joern-cli/src/main/scala/io/joern/joerncli/CpgBasedTool.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/JoernProject.scala](joern-cli/src/main/scala/io/joern/joerncli/console/JoernProject.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/CpgBasedToolTests.scala](joern-cli/src/test/scala/io/joern/joerncli/CpgBasedToolTests.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/JoernExportTests.scala](joern-cli/src/test/scala/io/joern/joerncli/JoernExportTests.scala)
- [joern-cli/src/test/scala/io/joern/joerncli/JoernParseTests.scala](joern-cli/src/test/scala/io/joern/joerncli/JoernParseTests.scala)
- [joern-cli/src/universal/c2cpg.sh](joern-cli/src/universal/c2cpg.sh)
- [joern-cli/src/universal/conf/log4j2.xml](joern-cli/src/universal/conf/log4j2.xml)
- [joern-cli/src/universal/ghidra2cpg](joern-cli/src/universal/ghidra2cpg)
- [joern-cli/src/universal/javasrc2cpg](joern-cli/src/universal/javasrc2cpg)
- [joern-cli/src/universal/jimple2cpg](joern-cli/src/universal/jimple2cpg)
- [joern-cli/src/universal/joern](joern-cli/src/universal/joern)
- [joern-cli/src/universal/joern-cpg2scpg](joern-cli/src/universal/joern-cpg2scpg)
- [joern-cli/src/universal/joern-parse](joern-cli/src/universal/joern-parse)
- [joern-cli/src/universal/joern-scan](joern-cli/src/universal/joern-scan)
- [joern-cli/src/universal/joern-vectors](joern-cli/src/universal/joern-vectors)
- [tests/code/javasrc/SliceTest.java](tests/code/javasrc/SliceTest.java)

</details>



This page documents auxiliary command-line utilities, export facilities, slicing engines, and analysis script suites included in the Joern distribution. These tools leverage core infrastructure (`x2cpg`, `semanticcpg`, and `flatgraph`) to provide non-interactive CPG generation, graph exports, code slicing, and script-based vulnerability validation.

---

## 1. joern-parse (`JoernParse`)

The `joern-parse` executable (`io.joern.joerncli.JoernParse`) provides a non-interactive command-line interface for generating and post-processing Code Property Graphs (CPGs) from source code [joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala:15-27](). Unlike the interactive Joern console, `joern-parse` executes the appropriate language frontend, applies default overlays, runs post-processing passes, and exits.

### Implementation and Data Flow

The tool parses command-line arguments using `scopt`, splits frontend-specific arguments using `CpgBasedTool.splitArgs`, infers the target programming language via `guessLanguage`, invokes the resolved `CpgGenerator`, and applies default overlays (`DefaultOverlays`) [joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala:70-179]().

```mermaid
graph TB
    CLI["JoernParse.main"] --> SPLIT["CpgBasedTool.splitArgs"]
    SPLIT --> PARSE["parseConfig"]
    PARSE --> GUESS["guessLanguage"]
    GUESS --> GEN["cpgGeneratorForLanguage"]
    GEN --> RUNGEN["CpgGenerator.generate"]
    RUNGEN --> OVERLAYS["DefaultOverlays.create"]
    OVERLAYS --> POST["applyPostProcessingPasses"]
    
    subgraph "Code Entity Space"
      CLI
      SPLIT
      PARSE
      GUESS
      GEN
      RUNGEN
      OVERLAYS
      POST
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```

**Sources:** [joern-cli/src/main/scala/io/joern/joerncli/JoernParse.scala:15-190](), [joern-cli/src/main/scala/io/joern/joerncli/CpgBasedTool.scala:58-69]()

---

## 2. joern-slice (`JoernSlice`)

The `joern-slice` utility (`io.joern.joerncli.JoernSlice`) extracts fine-grained program slices from a CPG [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:17-22](). It supports two primary slicing modes configured via command-line options: **Data-Flow Slicing** (`DataFlowConfig`) and **Object Usage Slicing** (`UsagesConfig`) [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:55-110]().

### Slicing Execution Architecture

When invoked, `JoernSlice` verifies whether the input requires temporary CPG generation (if source code or a non-CPG file is provided), ensures that default overlays and the data-flow overlay (`OssDataFlow`) are present, and runs the requested slicing task via concurrent thread pools (`ConcurrentTaskUtil`) [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:113-163]().

```mermaid
graph TB
    MAIN["JoernSlice.main"] --> LOAD["CpgBasedTool.loadFromFile"]
    LOAD --> OVERLAY["checkAndApplyOverlays"]
    OVERLAY --> COND{"Config Type?"}
    COND -->|DataFlowConfig| DFS["DataFlowSlicing.calculateDataFlowSlice"]
    COND -->|UsagesConfig| US["UsageSlicing.calculateUsageSlice"]
    DFS --> SAVE["saveSlice"]
    US --> SAVE

    subgraph "Code Entity Space"
      MAIN
      LOAD
      OVERLAY
      DFS
      US
      SAVE
    end
```

**Sources:** [joern-cli/src/main/scala/io/joern/joerncli/JoernSlice.scala:17-148](), [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/DataFlowSlicing.scala:19-40](), [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/slicing/UsageSlicing.scala:34-48]()

---

## 3. joern-export (`JoernExport`)

The `joern-export` utility (`io.joern.joerncli.JoernExport`) dumps intermediate graph representations or entire CPGs into standard interchange formats [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:23-73]().

### Representations and Formats

`JoernExport` supports two enums defining the export scope and serialization format:
* **`Representation`**: `Ast`, `Cfg`, `Ddg`, `Cdg`, `Pdg`, `Cpg14`, `Cpg`, `All` [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:34-36]()
* **`Format`**: `Dot`, `Neo4jCsv`, `Graphml`, `Graphson` [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:48-50]()

```mermaid
graph LR
    ARGS["parseConfig"] --> LOAD["CpgBasedTool.loadFromFile"]
    LOAD --> EXPORT["exportCpg"]
    EXPORT --> CHECK["addDataFlowOverlayIfNonExistent"]
    CHECK --> FORMAT{"Format Match"}
    FORMAT -->|Dot + Repr| DUMP["exportDot"]
    FORMAT -->|Flatgraph Exporters| FLAT["exportWithFlatgraphFormat"]

    subgraph "Code Entity Space"
      ARGS
      LOAD
      EXPORT
      CHECK
      DUMP
      FLAT
    end
```

**Sources:** [joern-cli/src/main/scala/io/joern/joerncli/JoernExport.scala:23-136]()

---

## 4. joern-vectors and CLI Utilities

The distribution includes additional helper binaries under `joern-cli/src/universal/` such as `joern-vectors` [joern-cli/src/universal/joern-vectors]() and `joern-flow` (`io.joern.joerncli.JoernFlow`), which extract numerical vector representations or trace data flows for machine learning and downstream auditing tasks.

**Sources:** [joern-cli/src/universal/joern-vectors]()

---

## 5. Bundled Analysis Scripts (`.sc` Files)

Joern bundles a repository of Scala CLI scripts (`.sc`) under `joern-cli/src/main/resources/scripts/` to perform automated vulnerability detection and static analysis checks. These scripts integrate with the `assertions.sc` testing framework.

### Representative Analysis Scripts

| Script Path | Primary Focus | Key Traversal Logic |
|-------------|---------------|---------------------|
| `c/malloc-leak.sc` | Memory Leaks | Compares `malloc` allocations in assignments against `free` argument reachability [joern-cli/src/main/resources/scripts/c/malloc-leak.sc:3-13]() |
| `c/const-ish.sc` | Const Correctness | Identifies internal methods where assignments reach parameters containing `const` [joern-cli/src/main/resources/scripts/c/const-ish.sc:3-19]() |
| `c/pointer-to-int.sc` | Unsafe Pointer Arithmetic | Detects subtractions on pointer expressions resulting in scalar integers |
| `c/userspace-memory-access.sc` | Kernel Memory Safety | Checks for dangerous kernel-space memory calls |

```mermaid
graph TB
    CLI["joern CLI"] --> SCRIPT["Script File (.sc)"]
    SCRIPT --> IMPORT["importCode(inputPath)"]
    IMPORT --> CPG["CPG Traversal cpg.*"]
    CPG --> CHECK["assertContains"]
    CHECK --> OUT["Console Output / Exit Status"]

    subgraph "Code Entity Space"
      CLI
      SCRIPT
      IMPORT
      CPG
      CHECK
    end
```

**Sources:** [joern-cli/src/main/resources/scripts/c/malloc-leak.sc:1-13](), [joern-cli/src/main/resources/scripts/c/const-ish.sc:1-19]()

---

## 6. Script-Based Smoke Tests (`tests/`)

The `tests/` directory and distribution test scripts (`testDistro.py`) run end-to-end smoke tests validating frontends, export tools, slicing engines, and analysis scripts.

### Test Execution Pipeline

```mermaid
graph LR
    DIST["Distro Build"] --> SMOKE["frontends_smoketest"]
    SMOKE --> SCRIPTTEST["scripts_test"]
    SCRIPTTEST --> SLICETEST["slice_test"]
    SLICETEST --> EXPORTTEST["export_test"]

    subgraph "Code Entity Space"
      DIST
      SMOKE
      SCRIPTTEST
      SLICETEST
      EXPORTTEST
    end
```

**Sources:** [joern-cli/src/test/scala/io/joern/joerncli/JoernParseTests.scala](), [joern-cli/src/test/scala/io/joern/joerncli/JoernExportTests.scala]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/nodemethods/ExtendedCfgNodeMethods.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/package.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskCreator.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala)
- [dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala](dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/package.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/passes/ast/MethodParameterTests.scala)
- [joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala](joern-cli/frontends/c2cpg/src/test/scala/io/joern/c2cpg/querying/LocationQueryTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CallGraphTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/CfgTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/FunctionCallTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/LambdaTests.scala)
- [joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala](joern-cli/frontends/javasrc2cpg/src/test/scala/io/joern/javasrc2cpg/querying/dataflow/ObjectTests.scala)
- [joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala](joern-cli/frontends/jimple2cpg/src/test/scala/io/joern/jimple2cpg/querying/TypeTests.scala)
- [joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala](joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Location.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/Steps.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationLiteralNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AnnotationNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/AstNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/AstNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/expressions/generalizations/CfgNodeTraversal.scala)
- [semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala](semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/types/structure/ConfigFileTraversal.scala)
- [semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala](semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala)

</details>



## Purpose and Scope
This page defines core codebase-specific terminology, architectural jargon, abbreviations, and domain concepts used throughout the Joern platform and its underlying libraries (such as `codepropertygraph`, `x2cpg`, `semanticcpg`, and `dataflowengineoss`). Each entry provides precise technical descriptions along with direct file pointers and class references to assist developers and security researchers navigating the repository.

---

## 1. Core Architecture & Infrastructure Terms

### Code Property Graph (CPG)
A unified, graph-based intermediate representation of source code that combines Abstract Syntax Trees (ASTs), Control Flow Graphs (CFGs), Control Dependence Graphs (CDGs), and Data Dependence Graphs (DDGs). In Joern, the CPG is stored using `flatgraph` or `codepropertygraph` formats and is queried via traversal domain-specific languages (DSLs).
- Defined in external library: `io.shiftleft.codepropertygraph.generated.Cpg`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:3-14]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:4-6]()`

### x2cpg
The shared framework providing common infrastructure, traits, and AST-building blocks for all language frontends (`pysrc2cpg`, `javasrc2cpg`, `gosrc2cpg`, etc.). It normalizes frontend output into standard CPG structures via `AstCreatorBase`.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-28]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-28]()`

### AstCreator
The abstract base class (`AstCreatorBase`) and concrete per-frontend implementations responsible for walking parser-specific syntax trees and translating them into CPG nodes and edges.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`

### DiffGraphBuilder
A transactional graph mutation buffer used during CPG generation and analysis passes (`Cpg.newDiffGraphBuilder`). Instead of modifying the graph in-place immediately, AST creators and passes append nodes, edges, and property modifications to a `DiffGraphBuilder`, which is later batched and applied to the CPG.
- Defined in: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:30-31]()`
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:30-31]()`

Diagram: Natural Language Space to Code Entity Space for CPG Generation
```mermaid
graph TD
    A["SourceCode"] --> B["ParserAST"]
    B --> C["AstCreatorBase"]
    C -->| "AccumulatesMutations" | D["DiffGraphBuilder"]
    D -->| "AppliedBatch" | E["Cpg"]

    subgraph "x2cpg Framework"
        C
        D
    end
    subgraph "Core Storage"
        E
    end
```
*Figure 1: Mapping natural language concepts to `AstCreatorBase`, `DiffGraphBuilder`, and `Cpg` entities.*
Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:23-42]()`

---

## 2. Graph Nodes & Structural Concepts

### TYPE_DECL
A CPG node representing a type declaration (class, struct, interface, enum, or trait). It contains members, modifier information, and pointers to base types, forming the basis of the type hierarchy layer.
- Defined in generated schema: `io.shiftleft.codepropertygraph.generated.nodes.TypeDecl`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:16-18]()`, `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:6-10]()`

### Fake Global Method
A synthetic `METHOD` node created by frontends to encapsulate top-level statements, module-level variable declarations, and unbound code that does not reside inside an explicit user-defined function or class. It ensures every instruction in a file belongs to a callable method structure.
- Created via: `io.joern.x2cpg.passes.frontend.MetaDataPass` and file scope builders (`globalNamespaceBlock`).
- Sources: `[joern-cli/frontends/x2cpg/src/main/scala/io/joern/x2cpg/AstCreatorBase.scala:51-59]()`

### Overlay / Layer
An optional post-processing pass or enrichment module applied to an existing base CPG. Layers add specialized edges and nodes—such as control flow edges (`CfgNodeMethods`), interprocedural call graphs, or data dependence graphs (`ExtendedCfgNode`)—without mutating the underlying AST base layer.
- Implemented via: `io.shiftleft.semanticcpg.language.nodemethods.CfgNodeMethods` and `io.joern.dataflowengineoss.language.ExtendedCfgNode`.
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:15-48]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:15-22]()`

Diagram: Natural Language Space to Code Entity Space for Graph Layers
```mermaid
graph TD
    F["OverlayLayer"] --> G["CfgNodeMethods"]
    G --> H["BaseASTLayer"]
    G --> I["CFGAndCDGLayer"]
    G --> J["DDGDataflowLayer"]
    
    subgraph "CPG Enrichment"
        H
        I
        J
    end
```
*Figure 2: Mapping overlay and layer concepts to `CfgNodeMethods` and graph enrichment passes.*
Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/nodemethods/CfgNodeMethods.scala:42-88]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:17-29]()`

---

## 3. Analysis, Engine & Dataflow Terms

### Semantics
Declarative rules defining how data flows through system and library function calls (e.g., whether data passes from the first argument to the return value of a function like `taintSource` or `concat`). Defined via ANTLR grammars or default semantics configurations (`DefaultSemantics`, `Semantics`).
- Defined in: `io.joern.dataflowengineoss.semanticsloader.Semantics` and `io.joern.dataflowengineoss.DefaultSemantics`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:3-7]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:17-22]()`

### Reaching Definitions
A standard dataflow analysis problem tracking which variable assignments (definitions) reach a particular program point without being intermediate-reassigned. Used internally to build the Data Dependence Graph (DDG) via `Engine`, `TaskSolver`, and `TaskCreator`.
- Implemented in: `io.joern.dataflowengineoss.queryengine.Engine` and `io.joern.dataflowengineoss.queryengine.TaskSolver`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/Engine.scala:43-54]()`, `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/queryengine/TaskSolver.scala:30-45]()`

### Slicing
The process of extracting a sub-graph of the CPG relevant to a specific variable, line, or security concern (Program Slicing). Joern supports data-flow reachability queries via `reachableBy`, `reachableByFlows`, and `reachableByDetailed`.
- Implemented in: `io.joern.dataflowengineoss.language.ExtendedCfgNode`
- Sources: `[dataflowengineoss/src/main/scala/io/joern/dataflowengineoss/language/ExtendedCfgNode.scala:31-70]()`

### SARIF (Static Analysis Results Interchange Format)
An industry-standard JSON-based format for outputting static analysis scan results. Joern includes extensions to export query findings and dataflow paths directly into SARIF format for CI/CD integration.
- Implemented in: `io.shiftleft.semanticcpg.language.SarifExtension`
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/package.scala:1-8]()`

---

## 4. Tooling & Ecosystem Terms

### astgen
External language-specific binary AST parser tools (implemented in TypeScript/JavaScript, Rust, or Swift depending on the frontend) that parse source files into intermediate JSON AST structures, which are subsequently consumed by frontends like `jssrc2cpg`, `rust2cpg`, and `swiftsrc2cpg`.
- Invoked via: `io.joern.x2cpg.utils.AstGenRunner` (or frontend-specific binary runners).
- Sources: `[semanticcpg/src/main/scala/io/shiftleft/semanticcpg/language/NodeTypeStarters.scala:1-14]()`

### querydb
The pre-packaged vulnerability query database module containing security queries for C/C++, Java, PHP, Android, and other languages. It provides metadata tagging (`cwe`, `owasp`, `cred`) and execution fixtures for automated scanning.
- Defined in querydb module and executed via console search/scan infrastructure.
- Sources: `[semanticcpg/src/test/scala/io/shiftleft/semanticcpg/language/StepsTest.scala:1-15]()`