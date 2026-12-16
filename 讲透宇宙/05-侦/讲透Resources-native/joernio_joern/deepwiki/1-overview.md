<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 1 Overview · fetched 2026-11-16 -->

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

