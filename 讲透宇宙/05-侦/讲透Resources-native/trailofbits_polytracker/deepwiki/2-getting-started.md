<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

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



This page provides an overview of how to get PolyTracker installed and begin your first program analysis. It covers the essential workflow and prerequisites needed to use PolyTracker effectively for taint tracking and program analysis.

For detailed installation instructions, see [Installation and Setup](#2.1). For a complete walkthrough of your first analysis, see [Quick Start Guide](#2.2). For background on what PolyTracker is and how it works, see [Overview](#1).

## Prerequisites

PolyTracker requires a Linux environment with Docker support. The system is built around LLVM 13 and requires specific toolchain components that are pre-configured in the Docker container.

**System Requirements:**
- Linux operating system (Ubuntu 20.04+ recommended)
- Docker installed and accessible to your user
- At least 4GB of available disk space for the container
- C/C++ source code to analyze

**Sources:** [Dockerfile:15-41]()

## Installation Options

PolyTracker provides two primary installation methods, each suited for different use cases:

```mermaid
graph TB
    USER[User] --> CHOICE{Installation Method}
    CHOICE --> DOCKER["Docker Container<br/>(Recommended)"]
    CHOICE --> SOURCE["Source Install<br/>(Development)"]
    
    DOCKER --> PULL["polytracker docker pull"]
    DOCKER --> BUILD["polytracker docker rebuild"]
    
    SOURCE --> PIP["pip3 install polytracker"]
    SOURCE --> CLONE["git clone + pip install -e ."]
    
    PULL --> CONTAINER[trailofbits/polytracker:latest]
    BUILD --> CONTAINER
    PIP --> CLI[polytracker CLI]
    CLONE --> CLI
    
    CONTAINER --> READY[Ready to Use]
    CLI --> DEPS[Install Dependencies]
    DEPS --> READY
```

**Docker Installation (Recommended):** The simplest approach uses the pre-built Docker container with all dependencies configured. The `DockerContainer` class handles container management automatically.

**Source Installation:** Install the Python package directly and manage LLVM dependencies manually. This approach requires more setup but provides greater flexibility for development.

**Sources:** [polytracker/containerization.py:88-138](), [setup.py:94-139]()

## Core Workflow Overview

PolyTracker follows a three-phase workflow that transforms source code into analyzable execution traces:

```mermaid
graph LR
    subgraph "Phase 1: Build & Instrument"
        SOURCE["Source Code"] --> GCLANG["gclang/gclang++"]
        GCLANG --> BLIGHT["blight_journal.jsonl"]
        BLIGHT --> EXTRACT["polytracker extract-bc"]
        EXTRACT --> INSTRUMENT["polytracker instrument-bc"]
        INSTRUMENT --> BINARY["Instrumented Binary"]
    end
    
    subgraph "Phase 2: Execute"
        BINARY --> RUN["./instrumented_program"]
        INPUT["Input Files"] --> RUN
        RUN --> TDAG["program.tdag"]
    end
    
    subgraph "Phase 3: Analyze"
        TDAG --> PYTHON["Python Analysis Tools"]
        PYTHON --> FOREST["TaintForest"]
        PYTHON --> GRAMMAR["Grammar Extraction"]
        PYTHON --> VIZ["Visualizations"]
    end
```

### Phase 1: Build and Instrumentation

The build process uses the `Build` command class to orchestrate compilation with `gclang`/`gclang++` compilers, which embed LLVM bitcode into binaries. The `blight` tool tracks build metadata in `blight_journal.jsonl`.

Key commands:
- `polytracker build` - Compile with instrumentation support
- `polytracker extract-bc` - Extract LLVM bitcode from binaries  
- `polytracker instrument-bc` - Apply taint tracking passes
- `polytracker lower-bc` - Generate final instrumented executable

### Phase 2: Execution

Run the instrumented program with input data. The runtime system captures taint propagation and control flow events, storing them in TDAG (Taint Directed Acyclic Graph) files.

Environment variables control runtime behavior:
- `POLYDB` - Path to output TDAG file
- `POLYTRACKER_STDIN_SOURCE` - Track stdin as taint source
- `DFSAN_OPTIONS` - DataFlowSanitizer configuration

### Phase 3: Analysis

Use Python analysis tools to process TDAG files and extract insights about data flow, program structure, and input processing behavior.

**Sources:** [polytracker/build.py:36-82](), [polytracker/build.py:140-230](), [tests/conftest.py:24-89]()

## Command Line Interface

PolyTracker provides a unified CLI through the `polytracker` command, implemented in the main module with a plugin-based architecture:

```mermaid
graph TB
    CLI["polytracker"] --> DOCKER["docker"]
    CLI --> BUILD["build"]
    CLI --> EXTRACT["extract-bc"] 
    CLI --> OPT["opt-bc"]
    CLI --> INSTRUMENT["instrument-bc"]
    CLI --> LOWER["lower-bc"]
    CLI --> TARGETS["instrument-targets"]
    CLI --> REPL["Interactive REPL"]
    
    DOCKER --> PULL["pull"]
    DOCKER --> REBUILD["rebuild"] 
    DOCKER --> RUN["run"]
    DOCKER --> EXISTS["exists"]
    
    BUILD --> BLIGHT_EXEC["blight-exec --guess-wrapped"]
    EXTRACT --> GET_BC["get-bc -o output.bc"]
    INSTRUMENT --> OPT_PASSES["opt -load libPolytrackerPass.so"]
    LOWER --> CLANG_LINK["clang++ with dfsan libraries"]
```

The CLI supports both direct command execution and an interactive REPL mode. When run without arguments in a TTY, it launches the `PolyTrackerREPL` for exploratory analysis.

**Common Command Patterns:**
- `polytracker docker run` - Enter containerized environment
- `polytracker build make` - Build project with instrumentation
- `polytracker instrument-targets --taint binary_name` - Add taint tracking
- `polytracker` - Launch interactive analysis REPL

**Sources:** [polytracker/__main__.py:8-50](), [polytracker/plugins.py:367-379](), [polytracker/repl.py:160-416]()

## Docker Integration

The Docker integration provides seamless access to a pre-configured environment without manual dependency management:

```mermaid
graph TB
    HOST["Host System"] --> DOCKER_CMD["polytracker docker run"]
    DOCKER_CMD --> CONTAINER["trailofbits/polytracker"]
    
    subgraph "Container Environment"
        CONTAINER --> WORKDIR["/workdir"]
        WORKDIR --> GCLANG["gclang/gclang++"]
        WORKDIR --> POLYTRACKER_CLI["polytracker commands"]
        WORKDIR --> LLVM_TOOLS["LLVM bitcode tools"]
    end
    
    HOST_FILES["Host Files"] --> MOUNT["Volume Mount"]
    MOUNT --> WORKDIR
    
    CONTAINER --> ENV_VARS["Environment Variables<br/>COMPILER_DIR<br/>CXX_LIB_PATH<br/>DFSAN_LIB_PATH"]
```

The `DockerContainer` class automatically handles:
- Container lifecycle management
- Volume mounting of current working directory
- Environment variable configuration
- Version compatibility checking

**Sources:** [polytracker/containerization.py:88-261](), [Dockerfile:106-138]()

## Getting Help

PolyTracker provides multiple help mechanisms:

- `polytracker --help` - General command overview
- `polytracker command --help` - Specific command documentation  
- `polytracker commands` - List all available commands
- `polytracker` (no args) - Interactive REPL with `help` and `commands`

The plugin system in `plugins.py` automatically generates help text from command docstrings and argument definitions.

**Sources:** [polytracker/plugins.py:103-131](), [polytracker/repl.py:347-357]()

## Next Steps

After reviewing this overview:

1. **Installation:** Follow [Installation and Setup](#2.1) for detailed installation instructions
2. **First Analysis:** Complete the [Quick Start Guide](#2.2) to instrument and analyze a simple program
3. **Core Concepts:** Read [Core Concepts](#3) to understand taint tracking and TDAG files
4. **Advanced Usage:** Explore [Using PolyTracker](#4) for build system integration and instrumentation options

The Docker approach is recommended for first-time users as it eliminates dependency management complexity and provides a consistent environment for experimentation.

---

