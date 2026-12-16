<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [soot-infoflow-android/pom.xml](soot-infoflow-android/pom.xml)
- [soot-infoflow-cmd/pom.xml](soot-infoflow-cmd/pom.xml)
- [soot-infoflow-integration/pom.xml](soot-infoflow-integration/pom.xml)
- [soot-infoflow-summaries/pom.xml](soot-infoflow-summaries/pom.xml)
- [soot-infoflow/pom.xml](soot-infoflow/pom.xml)
- [soot-infoflow/src/soot/jimple/infoflow/solver/executors/InterruptableExecutor.java](soot-infoflow/src/soot/jimple/infoflow/solver/executors/InterruptableExecutor.java)

</details>



This document provides a high-level introduction to the FlowDroid framework, explaining its purpose, architecture, and core components. FlowDroid is a static taint analysis tool designed to detect information flows in Java and Android applications.

**Scope**: This page covers the overall architecture, module structure, and how the major components fit together. For detailed information about specific subsystems, refer to:
- Core analysis engine internals: [Core Framework](#2)
- Android-specific features: [Android Analysis](#5)
- Method summaries (StubDroid): [Method Summaries](#4)
- Entry point generation: [Entry Point Creation](#3)

## What is FlowDroid?

FlowDroid is a **context-sensitive, flow-sensitive, field-sensitive, and object-sensitive** static data flow analysis framework. It tracks how data propagates through a program to detect potential security vulnerabilities, specifically focusing on:

- **Information leaks**: Data flows from sensitive sources (e.g., location, contacts) to public sinks (e.g., network, logs)
- **Java applications**: General-purpose taint analysis for Java bytecode
- **Android applications**: Specialized analysis modeling Android-specific concepts like component lifecycles, callbacks, and inter-component communication

The framework uses **IFDS (Interprocedural Finite Distributive Subset)** problem formulation, leveraging the Heros solver to perform efficient interprocedural analysis.

**Sources:**
- [pom.xml:1-165]()
- [soot-infoflow/pom.xml:1-193]()
- [soot-infoflow-android/pom.xml:1-179]()

## Maven Module Structure

FlowDroid is organized as a multi-module Maven project with five main modules:

```mermaid
graph TB
    parent["parent<br/>(de.fraunhofer.sit.sse.flowdroid:parent)"]
    core["soot-infoflow<br/>Core analysis engine"]
    android["soot-infoflow-android<br/>Android-specific extensions"]
    summaries["soot-infoflow-summaries<br/>StubDroid method summaries"]
    cmd["soot-infoflow-cmd<br/>Command-line interface"]
    integration["soot-infoflow-integration<br/>End-to-end tests"]
    
    parent --> core
    parent --> android
    parent --> summaries
    parent --> cmd
    parent --> integration
    
    android --> core
    summaries --> core
    cmd --> android
    cmd --> summaries
    integration -.test dependency.-> core
    integration -.test dependency.-> android
    integration -.test dependency.-> summaries
```

**Module Details:**

| Artifact ID | Purpose | Main Entry Points |
|-------------|---------|------------------|
| `soot-infoflow` | Core data flow tracking engine for Java bytecode | `Infoflow`, `AbstractInfoflow` classes |
| `soot-infoflow-android` | Android-specific analysis (manifest parsing, callbacks, ICC) | `SetupApplication` orchestrator |
| `soot-infoflow-summaries` | Method summary system (StubDroid) for modeling library methods | `SummaryTaintWrapper`, `XMLSourceSinkParser` |
| `soot-infoflow-cmd` | Command-line utility for running analyses | `MainClass` |
| `soot-infoflow-integration` | Integration test suite validating end-to-end functionality | JUnit test classes |

**Sources:**
- [pom.xml:64-70]()
- [soot-infoflow/pom.xml:6-9]()
- [soot-infoflow-android/pom.xml:5-8]()
- [soot-infoflow-summaries/pom.xml:5-8]()
- [soot-infoflow-cmd/pom.xml:5-8]()

## External Framework Dependencies

FlowDroid builds on two critical external frameworks:

```mermaid
graph LR
    subgraph "FlowDroid Modules"
        Infoflow["soot.jimple.infoflow.Infoflow<br/>Main analysis class"]
        InfoflowProblem["soot.jimple.infoflow.problems.InfoflowProblem<br/>IFDS problem definition"]
        SetupApplication["soot.jimple.infoflow.android.SetupApplication<br/>Android orchestrator"]
    end
    
    subgraph "External Frameworks"
        Soot["Soot 4.8.0<br/>Java bytecode framework<br/>org.soot-oss:soot"]
        Heros["Heros 1.2.4<br/>IFDS/IDE solver<br/>org.soot-oss:heros"]
        
        SootClasses["Scene, SootClass, SootMethod<br/>Jimple intermediate representation"]
        IFDSSolver["IFDSSolver, IDESolver<br/>Tabulation algorithm"]
    end
    
    Infoflow --> Soot
    InfoflowProblem --> Heros
    SetupApplication --> Soot
    
    Soot --> SootClasses
    Heros --> IFDSSolver
```

### Soot Framework
- **Purpose**: Provides Java bytecode analysis infrastructure
- **Role in FlowDroid**: Parses Java/Android bytecode, builds call graphs, provides Jimple intermediate representation
- **Version**: 4.8.0
- **Key Classes Used**: `Scene`, `SootClass`, `SootMethod`, `Body`, `Unit`, `Value`

### Heros Framework
- **Purpose**: Implements IFDS/IDE tabulation algorithm for interprocedural data flow analysis
- **Role in FlowDroid**: Solves the IFDS problem defined by FlowDroid, propagating taint abstractions through the program
- **Version**: 1.2.4
- **Key Classes Used**: `IFDSSolver`, `IDESolver`, `FlowFunctions`, `ZeroedFlowFunctions`

**Sources:**
- [soot-infoflow/pom.xml:110-119]()
- [pom.xml:38]()

## Architecture Layers

FlowDroid is organized into distinct architectural layers:

```mermaid
graph TB
    subgraph "Application Layer"
        CMD["soot.jimple.infoflow.cmd.MainClass<br/>Command-line entry point"]
        Setup["soot.jimple.infoflow.android.SetupApplication<br/>Android analysis orchestrator"]
    end
    
    subgraph "Analysis Configuration Layer"
        Config["soot.jimple.infoflow.InfoflowConfiguration<br/>Algorithm selection and parameters"]
        SourceSink["soot.jimple.infoflow.sourcesSinks.manager.ISourceSinkManager<br/>Source/sink definitions"]
    end
    
    subgraph "Core Analysis Layer"
        Infoflow["soot.jimple.infoflow.Infoflow<br/>Analysis engine coordinator"]
        Problem["soot.jimple.infoflow.problems.InfoflowProblem<br/>IFDS problem formulation"]
        Manager["soot.jimple.infoflow.data.FlowDroidMemoryManager<br/>Memory management"]
    end
    
    subgraph "Taint Propagation Layer"
        Wrapper["soot.jimple.infoflow.methodSummary.taintWrappers.SummaryTaintWrapper<br/>Library method modeling"]
        FlowFunctions["Flow Functions<br/>Normal/Call/Return"]
        Abstraction["soot.jimple.infoflow.data.Abstraction<br/>Taint representation"]
    end
    
    subgraph "Foundation Layer"
        Soot["Soot Framework<br/>Bytecode analysis, call graphs, ICFG"]
        Heros["Heros Framework<br/>IFDSSolver implementation"]
    end
    
    CMD --> Setup
    Setup --> Config
    Setup --> SourceSink
    Config --> Infoflow
    SourceSink --> Infoflow
    Infoflow --> Problem
    Infoflow --> Manager
    Problem --> FlowFunctions
    Problem --> Wrapper
    FlowFunctions --> Abstraction
    Wrapper --> Abstraction
    Problem --> Heros
    Infoflow --> Soot
```

**Layer Responsibilities:**

1. **Application Layer**: Entry points for different use cases (command-line, Android, programmatic API)
2. **Analysis Configuration Layer**: Configures algorithms, sources/sinks, and analysis parameters
3. **Core Analysis Layer**: Coordinates the analysis lifecycle and problem formulation
4. **Taint Propagation Layer**: Defines how taints flow through statements and method calls
5. **Foundation Layer**: Provides bytecode analysis and IFDS solving infrastructure

**Sources:**
- [pom.xml:1-165]()
- High-level architecture diagrams provided

## Analysis Workflow

The typical FlowDroid analysis follows this workflow:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    Initialize: Initialize Soot Framework<br/>soot.G.reset()<br/>Scene.loadNecessaryClasses()
    
    Initialize --> BuildCallGraph
    
    BuildCallGraph: Build Call Graph<br/>CHATransformer/SparkTransformer<br/>Construct ICFG
    
    BuildCallGraph --> CreateEntryPoint
    
    CreateEntryPoint: Generate Entry Points<br/>AndroidEntryPointCreator<br/>BaseEntryPointCreator
    
    CreateEntryPoint --> LoadSourcesSinks
    
    LoadSourcesSinks: Load Sources and Sinks<br/>XMLSourceSinkParser<br/>AndroidSourceSinkManager
    
    LoadSourcesSinks --> RunTaintAnalysis
    
    RunTaintAnalysis: Execute IFDS Analysis<br/>InfoflowProblem.solve()<br/>IFDSSolver.solve()
    
    RunTaintAnalysis --> BuildPaths
    
    BuildPaths: Reconstruct Paths<br/>ContextSensitivePathBuilder<br/>BackwardsInfoflowProblem
    
    BuildPaths --> GenerateResults
    
    GenerateResults: Generate Results<br/>InfoflowResults<br/>InfoflowResultsSerializer
    
    GenerateResults --> [*]
```

**Key Classes in Workflow:**

| Phase | Primary Classes | Purpose |
|-------|----------------|---------|
| **Initialize** | `soot.G`, `Scene` | Reset Soot state, configure classpath, load classes |
| **Build Call Graph** | `CHATransformer`, `SparkTransformer`, `JimpleBasedInterproceduralCFG` | Construct interprocedural control flow graph |
| **Create Entry Point** | `AndroidEntryPointCreator`, `BaseEntryPointCreator` | Generate dummy main method simulating execution |
| **Load Sources/Sinks** | `XMLSourceSinkParser`, `AndroidSourceSinkManager` | Parse and configure taint sources and sinks |
| **Run Taint Analysis** | `InfoflowProblem`, `IFDSSolver`, `Abstraction` | Propagate taints using IFDS algorithm |
| **Build Paths** | `ContextSensitivePathBuilder`, `BackwardsInfoflowProblem` | Reconstruct paths from sinks back to sources |
| **Generate Results** | `InfoflowResults`, `InfoflowResultsSerializer` | Structure and serialize detected leaks |

**Sources:**
- Analysis lifecycle state diagram provided
- [soot-infoflow/pom.xml:1-193]()

## Core Concepts

### Abstractions and Access Paths

FlowDroid represents tainted data using **abstractions** that contain **access paths**:

- **Abstraction** (`soot.jimple.infoflow.data.Abstraction`): Represents a piece of tainted data at a specific program point
- **AccessPath** (`soot.jimple.infoflow.data.AccessPath`): Represents the memory location of tainted data (e.g., `base.field1.field2`)

### IFDS Problem Formulation

The analysis is formulated as an IFDS problem:

- **InfoflowProblem** (`soot.jimple.infoflow.problems.InfoflowProblem`): Forward taint propagation
- **BackwardsInfoflowProblem** (`soot.jimple.infoflow.problems.BackwardsInfoflowProblem`): Backward path reconstruction
- **Flow Functions**: Define how taints propagate at normal statements, call sites, and return sites

### Taint Wrappers

For library methods without source code:

- **SummaryTaintWrapper** (`soot.jimple.infoflow.methodSummary.taintWrappers.SummaryTaintWrapper`): Applies pre-defined method summaries
- **EasyTaintWrapper**: Simple pattern-based taint propagation rules
- **Method Summaries**: XML files defining flows for Java/Android library methods

**Sources:**
- Core analysis architecture diagram provided
- [soot-infoflow-summaries/pom.xml:1-255]()

## Execution Model

FlowDroid supports both single-threaded and multi-threaded execution:

```mermaid
graph TB
    Executor["InterruptableExecutor<br/>Thread pool management"]
    IFDSSolver["IFDSSolver<br/>IFDS tabulation algorithm"]
    Tasks["Analysis Tasks<br/>Propagate abstractions"]
    
    subgraph "Configuration"
        Config["InfoflowConfiguration<br/>numThreads parameter"]
    end
    
    subgraph "Memory Management"
        MemMgr["FlowDroidMemoryManager<br/>Path data erasure<br/>AccessPath caching"]
    end
    
    Config --> Executor
    Executor --> IFDSSolver
    IFDSSolver --> Tasks
    Tasks --> MemMgr
```

**Key Classes:**

- **InterruptableExecutor** (`soot.jimple.infoflow.solver.executors.InterruptableExecutor`): Thread pool that can be interrupted during analysis
- **FlowDroidMemoryManager** (`soot.jimple.infoflow.data.FlowDroidMemoryManager`): Manages memory consumption through caching and selective path data erasure
- **InfoflowConfiguration**: Configures thread count and execution parameters

**Sources:**
- [soot-infoflow/src/soot/jimple/infoflow/solver/executors/InterruptableExecutor.java:1-121]()
- Memory management diagram provided

## Use Cases

FlowDroid supports multiple use cases through different entry points:

### 1. Android APK Analysis
**Entry Point**: `SetupApplication.runInfoflow()`
- Parses AndroidManifest.xml
- Discovers callbacks
- Models Android component lifecycles
- Analyzes inter-component communication

### 2. Java Application Analysis
**Entry Point**: `Infoflow.computeInfoflow()`
- Analyzes plain Java bytecode
- Requires explicit entry points
- No Android-specific modeling

### 3. Command-Line Execution
**Entry Point**: `soot.jimple.infoflow.cmd.MainClass.main()`
- Unified command-line interface
- Supports both Android and Java analysis
- Configurable via command-line arguments

**Sources:**
- [soot-infoflow-cmd/pom.xml:40-43]()
- [soot-infoflow-android/pom.xml:45-48]()

## Result Format

Analysis results are represented by:

- **InfoflowResults** (`soot.jimple.infoflow.results.InfoflowResults`): Container for all detected leaks
- **ResultSourceInfo** (`soot.jimple.infoflow.results.ResultSourceInfo`): Information about taint sources
- **ResultSinkInfo** (`soot.jimple.infoflow.results.ResultSinkInfo`): Information about taint sinks
- **Serialization**: Results can be serialized to XML format for persistence

For details on result processing, see [Results Processing](#7).

**Sources:**
- Results processing architecture provided
- Module structure from [pom.xml:64-70]()

---

This overview provides the foundation for understanding FlowDroid's architecture. For detailed information about specific subsystems, proceed to the relevant sections of the wiki.

---

