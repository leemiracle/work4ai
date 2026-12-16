<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 4 Using PolyTracker · fetched 2026-11-16 -->

# Using PolyTracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [polytracker/CMakeLists.txt](polytracker/CMakeLists.txt)
- [polytracker/__main__.py](polytracker/__main__.py)
- [polytracker/build.py](polytracker/build.py)
- [polytracker/containerization.py](polytracker/containerization.py)
- [polytracker/custom_abi/CMakeLists.txt](polytracker/custom_abi/CMakeLists.txt)
- [polytracker/plugins.py](polytracker/plugins.py)
- [polytracker/repl.py](polytracker/repl.py)
- [polytracker/src/passes/pass_plugin.cpp](polytracker/src/passes/pass_plugin.cpp)
- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cf_log.cpp](tests/test_cf_log.cpp)
- [tests/test_cf_log.py](tests/test_cf_log.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_polytracker.py](tests/test_polytracker.py)

</details>



This document provides a practical guide to using PolyTracker's tools and building instrumented programs. It covers the primary workflows for instrumenting applications, running them to collect traces, and performing analysis. For detailed installation instructions, see [Installation and Setup](#2.1). For understanding the underlying concepts, see [Core Concepts](#3). For comprehensive CLI reference, see [Command Line Interface](#4.1).

## Primary Usage Workflows

PolyTracker supports two main usage patterns: Docker-based workflow (recommended) and native workflow. Both follow the same core instrumentation pipeline but differ in their execution environment.

### Docker-Based Workflow

```mermaid
flowchart TD
    Start["User starts analysis"]
    CheckDocker["polytracker docker exists"]
    PullBuild["polytracker docker pull<br/>or<br/>polytracker docker rebuild"]
    RunDocker["polytracker docker run"]
    Container["Inside Docker Container"]
    BuildApp["polytracker build <build_cmd>"]
    Instrument["polytracker instrument-targets <target>"]
    Execute["Run instrumented binary"]
    Analyze["Analyze TDAG traces"]
    
    Start --> CheckDocker
    CheckDocker -->|"Image missing"| PullBuild
    CheckDocker -->|"Image exists"| RunDocker
    PullBuild --> RunDocker
    RunDocker --> Container
    Container --> BuildApp
    BuildApp --> Instrument
    Instrument --> Execute
    Execute --> Analyze
```

**Docker Workflow Overview**

The Docker workflow provides a pre-configured environment with all dependencies installed. The `DockerContainer` class manages container lifecycle and automatically mounts the current working directory to `/workdir`.

Sources: [polytracker/containerization.py:88-530](), [polytracker/__main__.py:32-35]()

### Native Workflow

```mermaid
flowchart TD
    NativeStart["Native Environment"]
    SetupEnv["Set environment variables:<br/>COMPILER_DIR, CXX_LIB_PATH,<br/>DFSAN_LIB_PATH, WLLVM_ARTIFACT_STORE"]
    BuildCmd["polytracker build"]
    ExtractBC["polytracker extract-bc"]
    OptBC["polytracker opt-bc"]
    InstrumentBC["polytracker instrument-bc"]
    LowerBC["polytracker lower-bc"]
    RunInst["Execute instrumented binary"]
    
    NativeStart --> SetupEnv
    SetupEnv --> BuildCmd
    BuildCmd --> ExtractBC
    ExtractBC --> OptBC
    OptBC --> InstrumentBC
    InstrumentBC --> LowerBC
    LowerBC --> RunInst
```

**Native Environment Requirements**

The native workflow requires manual setup of environment variables and dependencies. Key environment variables include:

- `COMPILER_DIR`: Path to PolyTracker compiler components
- `CXX_LIB_PATH`: Path to instrumented C++ standard library
- `DFSAN_LIB_PATH`: Path to DataFlowSanitizer runtime library
- `WLLVM_ARTIFACT_STORE`: Directory for build artifacts

Sources: [polytracker/build.py:24-42](), [Dockerfile:127-138]()

## Core Instrumentation Pipeline

PolyTracker's instrumentation follows a multi-stage LLVM bitcode transformation pipeline:

```mermaid
flowchart LR
    Source["C/C++ Source Code"]
    Gclang["gclang/gclang++<br/>(bitcode embedding)"]
    Binary["Binary with<br/>embedded bitcode"]
    Extract["get-bc<br/>(bitcode extraction)"]
    Bitcode["LLVM Bitcode"]
    Optimize["opt -O3<br/>(optimization)"]
    OptBC["Optimized Bitcode"]
    Instrument["PolyTracker Passes<br/>(pt-taint, pt-ftrace, pt-dfsan)"]
    InstBC["Instrumented Bitcode"]
    Lower["Linking with<br/>PolyTracker runtime"]
    InstBinary["Instrumented Executable"]
    
    Source --> Gclang
    Gclang --> Binary
    Binary --> Extract
    Extract --> Bitcode
    Bitcode --> Optimize
    Optimize --> OptBC
    OptBC --> Instrument
    Instrument --> InstBC
    InstBC --> Lower
    Lower --> InstBinary
```

**Pipeline Stages**

1. **Build with bitcode embedding**: Uses `gclang`/`gclang++` to embed LLVM bitcode in binaries
2. **Bitcode extraction**: Extracts embedded bitcode using `get-bc`
3. **Optimization**: Applies standard LLVM optimizations
4. **Instrumentation**: Applies PolyTracker LLVM passes for taint tracking and function tracing
5. **Lowering**: Links instrumented bitcode with PolyTracker runtime libraries

Sources: [polytracker/build.py:140-447](), [polytracker/src/passes/pass_plugin.cpp:18-47]()

## Command Interface Structure

```mermaid
classDiagram
    class PolyTrackerCLI {
        +main()
        +version
        +REPL mode
    }
    
    class BuildCommands {
        +build
        +extract-bc
        +opt-bc
        +instrument-bc
        +lower-bc
        +instrument-targets
    }
    
    class DockerCommands {
        +docker exists
        +docker pull
        +docker rebuild
        +docker run
    }
    
    class AnalysisCommands {
        +REPL functions
        +trace analysis
        +visualization
    }
    
    PolyTrackerCLI --> BuildCommands
    PolyTrackerCLI --> DockerCommands
    PolyTrackerCLI --> AnalysisCommands
```

**Command Categories**

- **Build Commands**: Handle compilation and instrumentation pipeline
- **Docker Commands**: Manage containerized execution environment
- **Analysis Commands**: Process execution traces and generate reports

Sources: [polytracker/__main__.py:8-49](), [polytracker/plugins.py:367-379]()

## Build System Integration

PolyTracker integrates with existing build systems through the `blight` build interception framework:

```mermaid
flowchart TD
    BuildCmd["Original build command"]
    BlightExec["blight-exec --guess-wrapped"]
    GClang["gclang/gclang++ wrapper"]
    Journal["blight_journal.jsonl"]
    Artifacts["Build artifacts in<br/>WLLVM_ARTIFACT_STORE"]
    
    BuildCmd --> BlightExec
    BlightExec --> GClang
    GClang --> Journal
    GClang --> Artifacts
```

**Blight Integration Components**

- **Build interception**: `blight-exec` wraps the build process
- **Compiler wrapping**: Replaces `clang`/`clang++` with `gclang`/`gclang++`
- **Artifact tracking**: Records inputs/outputs in JSON lines format
- **Flag injection**: Adds necessary compilation flags automatically

Sources: [polytracker/build.py:36-82](), [polytracker/build.py:241-247]()

## Runtime Execution Environment

When executing instrumented binaries, PolyTracker requires specific runtime configuration:

```mermaid
flowchart LR
    EnvVars["Environment Variables"]
    InstBinary["Instrumented Binary"]
    TaintRuntime["Taint Tracking Runtime"]
    TDAGFile["TDAG Output File"]
    
    EnvVars --> InstBinary
    InstBinary --> TaintRuntime
    TaintRuntime --> TDAGFile
    
    EnvVars -.-> |"POLYDB=trace.db"| TDAGFile
    EnvVars -.-> |"DFSAN_OPTIONS"| TaintRuntime
    EnvVars -.-> |"POLYTRACKER_STDIN_SOURCE=1"| TaintRuntime
```

**Runtime Environment Variables**

- `POLYDB`: Specifies output file path for TDAG trace data
- `DFSAN_OPTIONS`: Configuration for DataFlowSanitizer runtime
- `POLYTRACKER_STDIN_SOURCE`: Enables stdin as taint source
- `POLYTRACKER_LOG_CONTROL_FLOW`: Enables control flow logging

Sources: [tests/conftest.py:77-89](), [tests/test_cf_log.py:23-29](), [Dockerfile:131-134]()

## Interactive Analysis Environment

PolyTracker provides an interactive REPL for trace analysis:

```mermaid
classDiagram
    class PolyTrackerREPL {
        +run()
        +commands
        +state: Dict
        +registered_globals
    }
    
    class REPLCommand {
        +name: str
        +func: Callable
        +help: str
        +discardable: bool
    }
    
    class PolyTrackerCompleter {
        +get_completions()
        +current_help
    }
    
    PolyTrackerREPL --> REPLCommand
    PolyTrackerREPL --> PolyTrackerCompleter
```

**REPL Features**

- **Command registration**: Functions can be registered as REPL commands using decorators
- **Auto-completion**: Context-aware completion for variables and commands
- **Multi-line support**: Handles complex Python expressions across multiple lines
- **Help system**: Integrated help for commands and functions

Sources: [polytracker/repl.py:160-417](), [polytracker/__main__.py:32-38]()

---

