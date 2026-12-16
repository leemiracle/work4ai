# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)

</details>



## Purpose and Scope

PolyTracker is a dynamic information flow tracking framework that instruments programs to trace how input data propagates through execution. This document provides a comprehensive overview of PolyTracker's architecture, core components, and capabilities.

PolyTracker enables researchers and developers to:
- Track the provenance of every input byte through program execution
- Generate context-free grammars from parser behavior
- Perform input-output mapping analysis 
- Detect program "cavities" (input regions that don't affect output)
- Visualize control flow and data flow relationships

For specific usage instructions, see [Quick Start Guide](#2.2). For detailed analysis techniques, see [Analysis Capabilities](#5). For implementation details, see [Architecture Deep Dive](#7).

## System Architecture

PolyTracker operates as a three-stage pipeline: instrumentation at build time, data collection at runtime, and offline analysis of collected traces.

```mermaid
graph TB
    subgraph "Build-Time Instrumentation"
        SRC["Source Code"] --> GCLANG["gclang/gclang++"]
        BC["Build Configuration"] --> POLYBUILD["polytracker build"]
        GCLANG --> POLYBUILD
        POLYBUILD --> BLIGHT["blight_journal.jsonl"]
        POLYBUILD --> CLEAN["Clean Binary"]
        CLEAN --> EXTRACT["polytracker extract-bc"]
        EXTRACT --> BITCODE["LLVM Bitcode"]
        BITCODE --> INSTRUMENT["polytracker instrument-bc"]
        INSTRUMENT --> PASSES["PolyTracker LLVM Passes"]
        PASSES --> DFSAN["DataFlowSanitizer"]
        DFSAN --> INSTRUMENTED["Instrumented Binary"]
    end
    
    subgraph "Runtime Data Collection"
        INSTRUMENTED --> EXEC["Program Execution"]
        INPUT["Input Files"] --> EXEC
        EXEC --> TDAG["polytracker.tdag"]
        EXEC --> SHADOW["Shadow Memory"]
        SHADOW --> TDAG
    end
    
    subgraph "Offline Analysis (Python)"
        TDAG --> TDFILE["TDFile"]
        TDFILE --> TRACE["PolyTrackerTrace"]
        TRACE --> FOREST["TaintForest"]
        TRACE --> GRAMMAR["Grammar Extraction"]
        TRACE --> MAPPING["InputOutputMapping"]
        TRACE --> CAVITIES["Cavity Detection"]
        FOREST --> VISUALIZATIONS["Control Flow Graphs"]
    end
    
    style TDAG fill:#f9f,stroke:#333,stroke-width:3px
    style PASSES fill:#e1f5fe,stroke:#333,stroke-width:2px
    style FOREST fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**System Architecture Overview**
This diagram shows PolyTracker's three-layer architecture with specific code entities and file formats.

Sources: [README.md:95-137](), [polytracker/include/polytracker/passes](), [polytracker/taint_dag.py]()

## Core Components

### Instrumentation Infrastructure

PolyTracker's instrumentation system is built on LLVM infrastructure and uses several key components:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `gclang`/`gclang++` | Compiler wrappers that embed LLVM bitcode | [polytracker/src/compiler-rt]() |
| LLVM Passes | Static instrumentation insertion | [polytracker/include/polytracker/passes]() |
| DataFlowSanitizer | Shadow memory and taint propagation | [polytracker/src/dfsan_rt]() |
| Runtime Library | Taint tracking and TDAG generation | [polytracker/src/taintdag]() |

```mermaid
graph LR
    subgraph "LLVM Pass Pipeline"
        FUNC_ENTRY["FunctionEntryPass"] --> TAINT_CREATION["TaintCreationPass"]
        TAINT_CREATION --> DFSAN_PASS["DFSanPass"]
        DFSAN_PASS --> CONTROL_FLOW["ControlFlowPass"]
    end
    
    subgraph "Runtime Components"
        DFSAN_RUNTIME["dfsan_runtime"] --> TDAG_WRITER["TDAGWriter"]
        TAINT_SOURCES["TaintSources"] --> DFSAN_RUNTIME
        TAINT_SINKS["TaintSinks"] --> DFSAN_RUNTIME
        TDAG_WRITER --> OUTPUT_FILE["outputfile.h"]
    end
    
    CONTROL_FLOW --> DFSAN_RUNTIME
```

**LLVM Instrumentation Pipeline**
Shows the specific LLVM passes and runtime components used for instrumentation.

Sources: [polytracker/include/polytracker/passes](), [polytracker/src/dfsan_rt](), [polytracker/include/taintdag/outputfile.h]()

### TDAG File Format

The Tainted Directed Acyclic Graph (TDAG) file format stores all runtime information collected during execution:

```mermaid
graph TB
    subgraph "TDAG File Structure"
        HEADER["FileHeader"] --> SOURCES_SEC["Sources Section"]
        HEADER --> LABELS_SEC["Labels Section"] 
        HEADER --> SINKS_SEC["Sinks Section"]
        HEADER --> STRINGS_SEC["String Table"]
        HEADER --> FUNCTIONS_SEC["Functions Section"]
        HEADER --> EVENTS_SEC["Events Section"]
        HEADER --> CONTROL_FLOW_SEC["Control Flow Log"]
        
        SOURCES_SEC --> SOURCE_INDEX["Source Label Index (Bitmap)"]
        LABELS_SEC --> TAINT_LABELS["taint_t storage_t"]
        CONTROL_FLOW_SEC --> FUNC_ENTRIES["Function Entry Records"]
        CONTROL_FLOW_SEC --> FUNC_EXITS["Function Exit Records"]
    end
    
    subgraph "Python Analysis Classes"
        TDFILE_CLASS["TDFile"] --> TDAG_NODES["TDRangeNode, TDUnionNode"]
        TDFILE_CLASS --> SOURCES_CLASS["TaintSource"]
        TDFILE_CLASS --> SINKS_CLASS["TaintSink"]
        TDAG_NODES --> FOREST_CLASS["TaintForest"]
    end
    
    HEADER -.-> TDFILE_CLASS
    LABELS_SEC -.-> TDAG_NODES
    SOURCES_SEC -.-> SOURCES_CLASS
```

**TDAG File Format and Python Classes**
Maps TDAG file sections to their corresponding Python analysis classes.

Sources: [docs/tdag.md:21-44](), [polytracker/taint_dag.py](), [polytracker/include/taintdag]()

## Data Flow Pipeline

PolyTracker traces data from input sources through program execution to output sinks:

```mermaid
flowchart TD
    subgraph "Input Sources"
        FILE_INPUT["File Input"] --> SOURCE_LABELS["Source Labels (uint32_t)"]
        STDIN["stdin (POLYTRACKER_STDIN_SOURCE)"] --> SOURCE_LABELS
        ARGV["argv (POLYTRACKER_TAINT_ARGV)"] --> SOURCE_LABELS
    end
    
    subgraph "Shadow Memory Operations"
        SOURCE_LABELS --> SHADOW_MEM["Shadow Memory"]
        SHADOW_MEM --> UNION_OPS["Union Operations"]
        SHADOW_MEM --> RANGE_OPS["Range Operations"]
        UNION_OPS --> INTERMEDIATE_LABELS["Intermediate Labels"]
        RANGE_OPS --> INTERMEDIATE_LABELS
    end
    
    subgraph "Control Flow Tracking"
        INTERMEDIATE_LABELS --> BRANCH_CHECK{"Affects Control Flow?"}
        BRANCH_CHECK -->|Yes| CONTROL_FLOW_FLAG["affects_control_flow = true"]
        BRANCH_CHECK -->|No| CONTINUE["Continue Propagation"]
        CONTROL_FLOW_FLAG --> CONTINUE
    end
    
    subgraph "Output Sinks"
        CONTINUE --> STDOUT_SINK["stdout (POLYTRACKER_STDOUT_SINK)"]
        CONTINUE --> STDERR_SINK["stderr (POLYTRACKER_STDERR_SINK)"]
        CONTINUE --> FILE_OUTPUT["File Output"]
    end
    
    INTERMEDIATE_LABELS --> TDAG_WRITE["Write to TDAG"]
    CONTROL_FLOW_FLAG --> TDAG_WRITE
```

**Data Flow Through PolyTracker**
Shows how taint labels flow from sources through program execution to sinks.

Sources: [docs/tdag.md:66-87](), [README.md:194-217](), [polytracker/include/taintdag/taint.h]()

## Key Data Structures

### Taint Labels

PolyTracker uses a sophisticated labeling system to track data provenance:

| Label Type | Description | Storage | Code Reference |
|------------|-------------|---------|----------------|
| Source Labels | Initial input byte labels | `uint32_t` | [polytracker/include/taintdag/taint.h]() |
| Union Labels | Combination of multiple labels | `uint64_t storage_t` | [polytracker/include/taintdag/encoding.h]() |
| Range Labels | Consecutive source bytes | Optimized storage | [polytracker/src/taintdag/encoding.cpp]() |

### Analysis Classes

The Python analysis framework provides several key classes:

```mermaid
classDiagram
    class PolyTrackerTrace {
        +load(path) PolyTrackerTrace
        +tdfile TDFile
        +taint_forest TaintForest
    }
    
    class TDFile {
        +nodes Iterator[TaintDAGNode]
        +sources List[TaintSource]
        +sinks List[TaintSink]
        +functions List[Function]
    }
    
    class TaintForest {
        +get_node(label) ForestNode
        +get_parents(node) List[ForestNode]
        +affects_control_flow Boolean
    }
    
    class TaintDAGNode {
        <<abstract>>
        +affects_control_flow Boolean
    }
    
    class TDRangeNode {
        +first uint32_t
        +last uint32_t
    }
    
    class TDUnionNode {
        +left_child TaintDAGNode
        +right_child TaintDAGNode
    }
    
    PolyTrackerTrace --> TDFile
    PolyTrackerTrace --> TaintForest
    TDFile --> TaintDAGNode
    TaintDAGNode <|-- TDRangeNode
    TaintDAGNode <|-- TDUnionNode
```

**Python Analysis Class Hierarchy**
Core classes for analyzing TDAG files and extracting taint information.

Sources: [polytracker/taint_dag.py](), [README.md:145-167]()

## Analysis Capabilities

PolyTracker provides several analysis modes through its Python API:

### Grammar Extraction
Automatically generates context-free grammars from parser execution traces by analyzing control flow patterns and function call sequences.

### Input-Output Mapping  
Maps specific input byte ranges to their corresponding output locations, enabling precise understanding of data transformations.

### Cavity Detection
Identifies "dead" regions in input files that don't affect program output, useful for understanding parser robustness and optimization opportunities.

### Visualization
Generates control flow graphs, taint flow diagrams, and other visual representations of program behavior.

Sources: [README.md:22-26](), [README.md:355-367]()

## Environment Configuration

PolyTracker accepts several environment variables for runtime configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `POLYDB` | Output TDAG file path | `polytracker.tdag` |
| `WLLVM_ARTIFACT_STORE` | Build artifact storage | None |
| `POLYTRACKER_TAINT_ARGV` | Use argv as taint source | Disabled |
| `POLYTRACKER_STDIN_SOURCE` | Use stdin as taint source | Disabled |
| `POLYTRACKER_STDOUT_SINK` | Use stdout as taint sink | Disabled |
| `POLYTRACKER_STDERR_SINK` | Use stderr as taint sink | Disabled |

Sources: [README.md:194-217]()

This overview provides the foundation for understanding PolyTracker's architecture and capabilities. For specific implementation details, consult the referenced sections and source files.

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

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



This document covers the installation and initial setup of PolyTracker, including environment configuration and verification of the installation. This focuses on getting PolyTracker ready to instrument and analyze programs. For information about using PolyTracker's build commands and instrumentation workflow, see [Build System Integration](#4.2). For running your first analysis, see [Quick Start Guide](#2.2).

## Installation Methods

PolyTracker can be installed through three primary methods, with Docker being the recommended approach for most users due to its comprehensive pre-configured environment.

### Docker Installation (Recommended)

PolyTracker provides a Docker-based installation that includes all required dependencies and a pre-configured build environment.

#### Using Pre-built Images

Pull the latest PolyTracker Docker image:

```bash
polytracker docker pull
```

The Docker system automatically manages image versions and provides commands for container lifecycle management through the `DockerContainer` class and related commands.

**Installation Method Selection**
```mermaid
flowchart TD
    Start["Want to install PolyTracker?"]
    
    Start --> Docker{"Use Docker?"}
    Docker -->|"Yes (Recommended)"| PreBuilt{"Use pre-built image?"}
    Docker -->|"No"| Source["Source Installation"]
    
    PreBuilt -->|"Yes"| PullCmd["polytracker docker pull"]
    PreBuilt -->|"No"| BuildCmd["polytracker docker rebuild"]
    
    PullCmd --> Verify["polytracker docker run"]
    BuildCmd --> Verify
    Source --> SourceSteps["Install dependencies + build"]
    SourceSteps --> Verify
    
    Verify --> Ready["PolyTracker Ready"]
```

Sources: [polytracker/containerization.py:248-260](), [polytracker/containerization.py:358-409]()

#### Building from Source (Docker)

If the pre-built image is unavailable or you need to build from local modifications:

```bash
polytracker docker rebuild
```

The rebuild process uses the multi-stage `Dockerfile` to create a complete PolyTracker environment with instrumented C++ libraries and LLVM toolchain.

**Docker Build Pipeline**
```mermaid
flowchart LR
    subgraph "Base Stage"
        Ubuntu["ubuntu:jammy"]
        Deps["Build Dependencies"]
        GLLVM["gllvm tools"]
    end
    
    subgraph "LibC++ Stages"
        CleanCXX["clean-libcxx"]
        PolyCXX["poly-libcxx"]
    end
    
    subgraph "PolyTracker Stage"
        CMakeBuild["cmake build"]
        PyInstall["pip install"]
        EnvSetup["Environment Setup"]
    end
    
    Ubuntu --> Deps
    Deps --> GLLVM
    GLLVM --> CleanCXX
    CleanCXX --> PolyCXX
    PolyCXX --> CMakeBuild
    CMakeBuild --> PyInstall
    PyInstall --> EnvSetup
```

Sources: [Dockerfile:1-138](), [polytracker/containerization.py:411-449]()

### Source Installation

For native installation without Docker, PolyTracker requires building LLVM components and installing Python dependencies.

#### Prerequisites

The source installation requires several system dependencies as specified in the `Dockerfile` base stage:

- Ubuntu 22.04 LTS (jammy) or compatible Linux distribution
- `clang-12` and LLVM tools
- `cmake` and `ninja-build`
- Python 3.8+ development headers
- Go compiler (for GLLVM tools)

#### Build Process

1. **Install GLLVM tools:**
```bash
GO111MODULE=off go get github.com/SRI-CSL/gllvm/cmd/...
```

2. **Install Python package:**
```bash
pip3 install -e .
```

3. **Build C++ components:**
```bash
cmake -GNinja -Bbuild -S. -DCMAKE_BUILD_TYPE=Release
cmake --build build --target install
```

The build system creates instrumented C++ libraries and PolyTracker's LLVM passes in the specified installation directories.

Sources: [Dockerfile:15-41](), [setup.py:94-139](), [polytracker/CMakeLists.txt:1-23]()

### PyPI Installation

PolyTracker is available as a Python package, though this provides limited functionality without the LLVM components:

```bash
pip install polytracker
```

This installation method is primarily useful for trace analysis capabilities but cannot perform program instrumentation.

Sources: [setup.py:94-139]()

## Environment Configuration

PolyTracker requires several environment variables to locate its components and configure the instrumentation process.

### Required Environment Variables

The build system expects these environment variables to be properly configured:

| Variable | Purpose | Docker Default |
|----------|---------|----------------|
| `COMPILER_DIR` | PolyTracker passes and tools | `/polytracker-install/share/polytracker` |
| `CXX_LIB_PATH` | Instrumented C++ libraries | `/cxx_lib` |
| `DFSAN_LIB_PATH` | DataFlowSanitizer runtime | `/polytracker-install/lib/linux/libclang_rt.dfsan-x86_64.a` |
| `WLLVM_BC_STORE` | Bitcode storage directory | `/project_bitcode` |
| `WLLVM_ARTIFACT_STORE` | Build artifacts storage | `/project_artifacts` |

### Runtime Configuration

Additional environment variables control PolyTracker's runtime behavior:

- `DFSAN_OPTIONS="strict_data_dependencies=0"` - DataFlowSanitizer configuration
- `POLYDB` - Output file for trace data (TDAG format)
- `POLYTRACKER_STDIN_SOURCE` - Enable stdin as taint source
- `POLYTRACKER_LOG_CONTROL_FLOW` - Enable control flow logging

Sources: [polytracker/build.py:17-30](), [Dockerfile:127-137]()

**Environment Setup Dependencies**
```mermaid
graph TB
    subgraph "Environment Variables"
        COMPILER_DIR["COMPILER_DIR"]
        CXX_LIB_PATH["CXX_LIB_PATH"] 
        DFSAN_LIB_PATH["DFSAN_LIB_PATH"]
        WLLVM_BC_STORE["WLLVM_BC_STORE"]
        WLLVM_ARTIFACT_STORE["WLLVM_ARTIFACT_STORE"]
    end
    
    subgraph "File System Locations"
        PassPlugin["libPolytrackerPass.so"]
        AbiLists["abi_lists/"]
        CleanLibs["clean_build/lib/"]
        PolyLibs["poly_build/lib/"]
        DfsanLib["libclang_rt.dfsan-x86_64.a"]
    end
    
    COMPILER_DIR --> PassPlugin
    COMPILER_DIR --> AbiLists
    CXX_LIB_PATH --> CleanLibs
    CXX_LIB_PATH --> PolyLibs
    DFSAN_LIB_PATH --> DfsanLib
```

Sources: [polytracker/build.py:24-30](), [polytracker/build.py:89-102](), [polytracker/build.py:177-186]()

## Verification

### Command Line Interface

Verify the installation by checking the PolyTracker CLI:

```bash
polytracker --version
```

The CLI provides access to all PolyTracker functionality through the `Command` plugin system. Without arguments, it launches an interactive REPL environment.

```bash
polytracker  # Launches interactive REPL
```

### Docker Environment Testing

For Docker installations, verify the environment with:

```bash
polytracker docker run polytracker --version
```

This command uses the `DockerRun.run_on()` method to execute commands within the containerized environment.

Sources: [polytracker/__main__.py:8-50](), [polytracker/containerization.py:470-529]()

### Build System Verification

Test the build system components by checking for required tools:

```bash
# Check GLLVM tools
which gclang gclang++

# Check LLVM tools  
which opt llvm-link

# Check blight (build interception)
which blight-exec
```

The build system uses these tools through the functions in `polytracker.build` module for program instrumentation.

**Verification Flow**
```mermaid
flowchart TD
    Start["Installation Complete"]
    
    Start --> CLITest["polytracker --version"]
    CLITest --> CLIPass{"CLI Works?"}
    CLIPass -->|"No"| Debug["Check PATH and installation"]
    CLIPass -->|"Yes"| DockerTest["polytracker docker run"]
    
    DockerTest --> DockerPass{"Docker Works?"}
    DockerPass -->|"No"| DockerDebug["Check Docker installation"]
    DockerPass -->|"Yes"| BuildTest["Check build tools"]
    
    BuildTest --> ToolsPass{"Tools Available?"}
    ToolsPass -->|"No"| ToolsDebug["Check environment variables"]
    ToolsPass -->|"Yes"| Ready["Setup Complete"]
    
    Debug --> CLITest
    DockerDebug --> DockerTest
    ToolsDebug --> BuildTest
```

Sources: [polytracker/__main__.py:25-38](), [polytracker/build.py:36-82]()

## Next Steps

After successful installation and verification:

1. **Quick Start**: Follow [Quick Start Guide](#2.2) to instrument and analyze your first program
2. **Build Integration**: Learn about [Build System Integration](#4.2) for complex projects  
3. **Analysis Tools**: Explore [Analysis Capabilities](#5) for understanding PolyTracker's features

The installation provides access to the complete PolyTracker workflow: build interception with `blight`, bitcode instrumentation with LLVM passes, and trace analysis with Python tools.

Sources: [polytracker/plugins.py:367-379](), [polytracker/build.py:249-448]()

---

# Page: Quick Start Guide

# Quick Start Guide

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



This guide demonstrates PolyTracker's basic workflow by walking through instrumenting and analyzing a simple C program. It covers the essential steps from source code to trace analysis, showing the key commands and file transformations involved.

For detailed installation instructions, see [Installation and Setup](#2.1). For in-depth explanations of the underlying concepts, see [Core Concepts](#3).

## Overview of the PolyTracker Workflow

PolyTracker transforms your source code through several stages to enable taint tracking and program analysis:

```mermaid
graph LR
    SOURCE["Source Code\n(test.c)"] --> BUILD["polytracker build"]
    BUILD --> CLEAN["Clean Binary\n(test.bin)"]
    CLEAN --> EXTRACT["polytracker extract-bc"]
    EXTRACT --> BC["LLVM Bitcode\n(test.bc)"]
    BC --> OPT["polytracker opt-bc"]
    OPT --> OPTBC["Optimized Bitcode\n(test.opt.bc)"]
    OPTBC --> INSTRUMENT["polytracker instrument-bc"]
    INSTRUMENT --> INSTBC["Instrumented Bitcode\n(test.instrumented.bc)"]
    INSTBC --> LOWER["polytracker lower-bc"]
    LOWER --> INSTRUMENTED["Instrumented Binary\n(test.instrumented)"]
    INSTRUMENTED --> EXEC["Program Execution"]
    EXEC --> TDAG["Trace File\n(program.tdag)"]
    TDAG --> ANALYSIS["Python Analysis Tools"]
```

Sources: [polytracker/build.py:249-448](), [tests/conftest.py:24-40]()

## Setting Up Your Environment

PolyTracker runs inside a Docker container that provides all necessary dependencies. First, ensure you have Docker installed, then pull the PolyTracker image:

```bash
# Pull the latest PolyTracker Docker image
polytracker docker pull

# Or run directly (will auto-pull if needed)
polytracker docker run
```

This starts an interactive shell inside the container with your current directory mounted at `/workdir`.

Sources: [polytracker/containerization.py:358-409](), [Dockerfile:1-138]()

## Step 1: Prepare Your Source Code

Create a simple C program to demonstrate taint tracking:

```c
// test.c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <input_file>\n", argv[0]);
        return 1;
    }
    
    FILE* file = fopen(argv[1], "r");
    if (!file) {
        perror("fopen");
        return 1;
    }
    
    char buffer[256];
    size_t bytes_read = fread(buffer, 1, sizeof(buffer), file);
    fclose(file);
    
    // Simple processing that depends on input content
    if (bytes_read > 0 && buffer[0] == 'A') {
        printf("Found magic byte!\n");
        if (bytes_read > 1 && buffer[1] == 'B') {
            printf("Found second magic byte!\n");
        }
    }
    
    return 0;
}
```

Also create a test input file:

```bash
echo "ABCDEF" > input.txt
```

## Step 2: Build the Program with PolyTracker

The `polytracker build` command uses `gclang` to compile your program while embedding LLVM bitcode:

```bash
polytracker build clang -g -o test.bin test.c
```

This creates both a clean binary (`test.bin`) and a blight journal (`blight_journal.jsonl`) that tracks the build process.

```mermaid
graph TB
    subgraph "Build Process"
        GCLANG["gclang compiler"] --> BINARY["test.bin"]
        GCLANG --> BITCODE["Embedded Bitcode"]
        BUILD_CMD["polytracker build"] --> BLIGHT["blight_journal.jsonl"]
        BUILD_CMD --> BINARY
    end
```

Sources: [polytracker/build.py:36-82](), [tests/conftest.py:24-35]()

## Step 3: Extract and Process Bitcode

Extract the embedded LLVM bitcode from the binary:

```bash
polytracker extract-bc test.bin -o test.bc
```

Optimize the bitcode for better performance:

```bash
polytracker opt-bc test.bc -o test.opt.bc
```

Sources: [polytracker/build.py:140-148](), [polytracker/build.py:266-282]()

## Step 4: Instrument with Taint Tracking

Add PolyTracker's instrumentation passes to enable taint tracking and function tracing:

```bash
polytracker instrument-bc test.opt.bc -o test.instrumented.bc --taint --ftrace
```

The instrumentation process applies several LLVM passes:

```mermaid
graph LR
    INPUT["test.opt.bc"] --> TAINT["pt-taint pass"]
    TAINT --> FTRACE["pt-ftrace pass"] 
    FTRACE --> DFSAN["pt-dfsan pass"]
    DFSAN --> RMATTR["pt-rm-fn-attr pass"]
    RMATTR --> OUTPUT["test.instrumented.bc"]
```

Sources: [polytracker/build.py:170-230](), [polytracker/src/passes/pass_plugin.cpp:18-47]()

## Step 5: Create Instrumented Binary

Lower the instrumented bitcode back to an executable:

```bash
polytracker lower-bc test.instrumented.bc -t test.bin -o test.instrumented
```

This links the instrumented code with PolyTracker's runtime libraries and DataFlowSanitizer.

Sources: [polytracker/build.py:84-138](), [polytracker/build.py:348-381]()

## Step 6: Execute and Collect Traces

Run the instrumented program to collect taint propagation data:

```bash
export POLYDB=trace.tdag
./test.instrumented input.txt
```

The execution produces a TDAG (Taint Directed Acyclic Graph) file containing:

```mermaid
graph TB
    subgraph "TDAG File Structure"
        SOURCES["Taint Sources Section\n(input bytes)"]
        LABELS["Labels Section\n(taint labels)"]
        SINKS["Sinks Section\n(output operations)"]
        FUNCTIONS["Functions Section\n(function calls)"]
        EVENTS["Events Section\n(control flow)"]
    end
    
    EXEC["Program Execution"] --> SOURCES
    EXEC --> LABELS  
    EXEC --> SINKS
    EXEC --> FUNCTIONS
    EXEC --> EVENTS
```

Sources: [tests/conftest.py:77-89](), [polytracker/build.py:427-447]()

## Step 7: Analyze the Trace

Load and analyze the trace using PolyTracker's Python API:

```python
import polytracker

# Load the trace file
trace = polytracker.PolyTrackerTrace.load("trace.tdag")

# Examine taint sources (input bytes)
print("Taint sources:")
for source in trace.sources:
    print(f"  {source}")

# Analyze function calls and taint propagation
main_func = trace.get_function("main")
print(f"Main function touched {len(main_func.taints())} tainted bytes")

# Generate input/output mapping
mapping = trace.input_output_mapping()
print("Bytes that affect output:", mapping.affecting_bytes)
```

You can also use PolyTracker's interactive REPL:

```bash
polytracker
>>> trace = load("trace.tdag")
>>> trace.taint_forest
```

Sources: [tests/test_polytracker.py:14-21](), [polytracker/__main__.py:32-36]()

## All-in-One Example

For convenience, PolyTracker provides an `instrument-targets` command that automates steps 3-5:

```bash
# Build the program
polytracker build clang -g -o test.bin test.c

# Instrument in one step
polytracker instrument-targets test.bin --taint --ftrace

# Run the instrumented version
export POLYDB=trace.tdag
./test.instrumented input.txt

# Analyze results
polytracker
>>> trace = load("trace.tdag")
>>> trace.sources
```

Sources: [polytracker/build.py:383-448](), [tests/conftest.py:37-40]()

## Key CLI Commands Reference

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `polytracker build` | Compile with bitcode embedding | Uses `gclang`/`gclang++` |
| `polytracker extract-bc` | Extract LLVM bitcode | `-o` for output file |
| `polytracker opt-bc` | Optimize bitcode | Uses `-O3` optimization |
| `polytracker instrument-bc` | Add instrumentation passes | `--taint`, `--ftrace`, `--ignore-lists` |
| `polytracker lower-bc` | Create instrumented binary | `-t` for target, `-o` for output |
| `polytracker instrument-targets` | All-in-one instrumentation | Same options as `instrument-bc` |

Sources: [polytracker/build.py:249-448](), [polytracker/__main__.py:8-24]()

## Next Steps

After completing this quick start:

- Explore [Grammar Extraction](#5.1) to automatically derive input grammars
- Learn about [Taint Forest Analysis](#5.2) for detailed data flow understanding  
- Try [Input/Output Mapping](#5.3) to identify which input bytes affect output
- Review the [PDF Processing Examples](#6.1) for real-world use cases

Sources: [setup.py:87-89](), [polytracker/plugins.py:367-379]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)

</details>



This document explains the fundamental concepts and architecture of PolyTracker's taint tracking system. It covers the instrumentation process, data collection mechanisms, and analysis workflow that enable comprehensive program analysis. For specific usage instructions, see [Using PolyTracker](#4). For detailed analysis capabilities, see [Analysis Capabilities](#5).

## Taint Tracking Fundamentals

PolyTracker implements dynamic taint analysis by tracking the flow of data through a program during execution. The system assigns unique labels to input data and propagates these labels through program operations to understand data provenance and influence.

### Key Concepts

**Taint Sources**: Input data that is marked for tracking. By default, file input is tainted byte-by-byte. Environment variables `POLYTRACKER_STDIN_SOURCE` and `POLYTRACKER_TAINT_ARGV` enable additional sources.

**Taint Labels**: Unique identifiers assigned to data. Each label represents either a source byte or a derived value from operations on other labeled data.

**Taint Propagation**: The process of creating new labels when operations combine existing labeled data. PolyTracker handles both union operations (combining multiple labels) and range operations (consecutive source bytes).

**Control Flow Influence**: Detection when tainted data affects program control flow decisions, marked with the `affects_control_flow` property.

Sources: [README.md:12-38](), [docs/tdag.md:67-75](), [polytracker/src/polytracker/main.cpp:25-29]()

## Instrumentation Architecture

PolyTracker uses LLVM passes to statically instrument programs with taint tracking capabilities. The instrumentation is built on DataFlowSanitizer (DFSan) and adds PolyTracker-specific functionality.

### Instrumentation Pipeline

```mermaid
graph TB
    subgraph "Build Process"
        gclang["gclang/gclang++"]
        bitcode["LLVM Bitcode Generation"]
        extract["polytracker extract-bc"]
        opt["polytracker opt-bc"]
        instrument["polytracker instrument-bc"]
        lower["polytracker lower-bc"]
    end
    
    subgraph "LLVM Passes"
        dfsan["DataFlowSanitizer Pass"]
        polypass["PolyTracker Passes"]
        funclog["Function Logging Pass"]
        ctrlflow["Control Flow Pass"]
    end
    
    subgraph "Runtime Hooks"
        union_table["__polytracker_union_table"]
        func_entry["__polytracker_log_func_entry"]
        func_exit["__polytracker_log_func_exit"]
        branch_log["__polytracker_log_conditional_branch"]
    end
    
    gclang --> bitcode
    bitcode --> extract
    extract --> opt
    opt --> instrument
    instrument --> dfsan
    instrument --> polypass
    dfsan --> lower
    polypass --> funclog
    polypass --> ctrlflow
    funclog --> func_entry
    funclog --> func_exit
    ctrlflow --> branch_log
    polypass --> union_table
    lower --> "Instrumented Binary"
```

**DataFlowSanitizer Integration**: PolyTracker extends DFSan's shadow memory system to track label provenance beyond DFSan's limitations.

**Function Instrumentation**: The `__polytracker_log_func_entry` and `__polytracker_log_func_exit` hooks capture function call boundaries for control flow reconstruction.

**Union Operations**: The `__polytracker_union_table` function handles label combination when operations merge multiple tainted values.

Sources: [polytracker/src/polytracker/polytracker.cpp:24-46](), [polytracker/src/polytracker/main.cpp:98-159](), [README.md:95-137]()

## TDAG Data Format

The Tainted Directed Acyclic Graph (TDAG) file format stores execution traces as structured binary data. Each TDAG contains multiple sections that capture different aspects of program execution.

### TDAG Structure

```mermaid
graph TB
    subgraph "TDAG File Sections"
        header["File Header"]
        labels["Labels Section"]
        sources["Sources Section"]
        sourceidx["Source Label Index"]
        sinks["Sinks Section"]
        strings["String Table"]
        functions["Functions Section"]
        events["Events Section"]
        ctrllog["Control Flow Log"]
    end
    
    subgraph "Python Access Classes"
        tdfile["TDFile"]
        tdnodes["TDNode Types"]
        tdsource["TDSourceNode"]
        tdunion["TDUnionNode"]
        tdrange["TDRangeNode"]
    end
    
    header --> labels
    labels --> sources
    sources --> sourceidx
    sourceidx --> sinks
    sinks --> strings
    strings --> functions
    functions --> events
    events --> ctrllog
    
    tdfile --> tdnodes
    tdnodes --> tdsource
    tdnodes --> tdunion
    tdnodes --> tdrange
```

**Labels Section**: Contains the taint labels with their provenance relationships. Each label stores parent relationships and control flow influence flags.

**Sources Section**: Maps input byte offsets to their initial taint labels, enabling reconstruction of data provenance.

**Control Flow Log**: Records function entry/exit events with timestamps, allowing reconstruction of the call stack during taint propagation.

**Node Types**: Python analysis uses `TDSourceNode`, `TDUnionNode`, and `TDRangeNode` classes to represent different label types from the Labels section.

Sources: [docs/tdag.md:21-44](), [docs/tdag.md:66-87](), [polytracker/taint_dag.py:451]()

## Runtime Data Collection

During execution, the instrumented program captures taint information through the PolyTracker runtime system. The `taintdag::PolyTracker` class coordinates data collection.

### Runtime Components

```mermaid
graph LR
    subgraph "Runtime System"
        polytracker_tdag["polytracker_tdag instance"]
        shadow_memory["Shadow Memory"]
        label_storage["Label Storage"]
        file_tracking["File Tracking"]
    end
    
    subgraph "Data Collection Points"
        taint_start["taint_start()"]
        union_labels["union_labels()"]
        function_entry["function_entry()"]
        function_exit["function_exit()"]
        affects_control["affects_control_flow()"]
    end
    
    subgraph "Environment Configuration"
        polydb["POLYDB"]
        stdout_sink["POLYTRACKER_STDOUT_SINK"]
        stderr_sink["POLYTRACKER_STDERR_SINK"]
        stdin_source["POLYTRACKER_STDIN_SOURCE"]
        argv_taint["POLYTRACKER_TAINT_ARGV"]
    end
    
    taint_start --> polytracker_tdag
    union_labels --> shadow_memory
    function_entry --> label_storage
    function_exit --> label_storage
    affects_control --> label_storage
    polydb --> file_tracking
    stdout_sink --> file_tracking
    stderr_sink --> file_tracking
    stdin_source --> file_tracking
    argv_taint --> file_tracking
```

**Initialization**: The `taint_start()` function initializes the runtime system and sets up file tracking based on environment variables.

**Label Management**: The `union_labels()` method creates new labels when operations combine existing tainted data, implementing both union and range optimizations.

**Function Tracking**: The `function_entry()` and `function_exit()` methods record the call stack structure needed for analysis.

Sources: [polytracker/src/polytracker/main.cpp:150-159](), [polytracker/src/polytracker/polytracker.cpp:40-46](), [polytracker/src/polytracker/main.cpp:59-96]()

## Analysis Workflow

After execution, Python tools process the TDAG file to extract insights about program behavior. The analysis workflow connects runtime traces to high-level program understanding.

### Analysis Components

```mermaid
graph TB
    subgraph "TDAG Loading"
        tdag_file["polytracker.tdag"]
        polytrace["PolyTrackerTrace.load()"]
        tdfile_obj["TDFile object"]
    end
    
    subgraph "Core Analysis Classes"
        taint_forest["TaintForest"]
        forest_node["ForestNode"]
        input_output["InputOutputMapping"]
        cavities["CavityDetection"]
    end
    
    subgraph "Advanced Analysis"
        grammar_extract["Grammar Extraction"]
        control_flow["Control Flow Graphs"]
        visualizations["GraphViz Output"]
        datalog_rules["Datalog Rules"]
    end
    
    tdag_file --> polytrace
    polytrace --> tdfile_obj
    tdfile_obj --> taint_forest
    taint_forest --> forest_node
    tdfile_obj --> input_output
    input_output --> cavities
    
    taint_forest --> grammar_extract
    forest_node --> control_flow
    control_flow --> visualizations
    grammar_extract --> datalog_rules
```

**Trace Loading**: The `PolyTrackerTrace.load()` method memory-maps the TDAG file and provides access through the `TDFile` interface.

**Taint Forest Analysis**: The `TaintForest` class reconstructs the complete provenance tree for tainted data, with `ForestNode` objects representing individual labels.

**Input/Output Mapping**: The `InputOutputMapping` class determines which input bytes influence which output bytes, enabling precise dependency analysis.

**Advanced Capabilities**: Grammar extraction, cavity detection, and control flow analysis build on the foundational taint tracking data.

Sources: [README.md:145-167](), [README.md:175-177](), [docs/tdag.md:61-65]()

---

# Page: How PolyTracker Works

# How PolyTracker Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)

</details>



This document explains PolyTracker's internal architecture and workflow, from source code instrumentation through runtime execution to trace analysis. It covers the technical mechanisms that enable PolyTracker to track data flow and control flow through instrumented programs.

For information about using PolyTracker's command-line tools, see [Command Line Interface](#4.1). For details about analyzing the resulting traces, see [Trace Analysis Overview](#3.3). For the technical specification of the output format, see [TDAG File Format](#3.2).

## Overall Architecture and Workflow

PolyTracker operates as a three-stage pipeline that transforms source code into analyzable execution traces:

```mermaid
graph TB
    subgraph "Stage 1: Build-Time Instrumentation"
        SRC["Source Code"] --> GCLANG["gclang/gclang++"]
        GCLANG --> BC["LLVM Bitcode"]
        BC --> EXTRACT["polytracker extract-bc"]
        EXTRACT --> OPT["polytracker opt-bc"] 
        OPT --> INSTR["polytracker instrument-bc"]
        INSTR --> PASSES["PolyTracker LLVM Passes"]
        PASSES --> LOWER["polytracker lower-bc"]
        LOWER --> INSTRUMENTED["Instrumented Binary"]
    end
    
    subgraph "Stage 2: Runtime Execution"
        INSTRUMENTED --> EXEC["Program Execution"]
        EXEC --> TAINT["__polytracker_union_table"]
        EXEC --> FUNC["__polytracker_log_func_entry"]
        EXEC --> BRANCH["__polytracker_log_conditional_branch"]
        TAINT --> TDAG["polytracker.tdag"]
        FUNC --> TDAG
        BRANCH --> TDAG
    end
    
    subgraph "Stage 3: Analysis"
        TDAG --> TDFILE["TDFile"]
        TDFILE --> FOREST["TaintForest"]
        TDFILE --> GRAMMAR["Grammar Extraction"]
        TDFILE --> VIZ["Visualizations"]
    end
```

**Sources:** [README.md:95-137](), [polytracker/src/polytracker/polytracker.cpp:24-102](), [docs/tdag.md:1-124]()

## Stage 1: Build-Time Instrumentation

PolyTracker uses LLVM passes to insert instrumentation into programs during compilation. The instrumentation process begins with `gclang`/`gclang++` which embeds LLVM bitcode into compiled objects, then extracts and processes this bitcode through several stages.

### LLVM Pass Integration

The instrumentation relies on DataFlowSanitizer (DFSan) as the foundation, extending it with custom functionality:

```mermaid
graph LR
    subgraph "LLVM Pass Pipeline"
        DFSAN["DataFlowSanitizer"] --> UNION["Union Callback"]
        DFSAN --> BRANCH["Branch Callback"] 
        DFSAN --> FUNC["Function Tracking"]
        UNION --> CUSTOM["__polytracker_union_table"]
        BRANCH --> COND["__polytracker_log_conditional_branch"]
        FUNC --> ENTRY["__polytracker_log_func_entry"]
        FUNC --> EXIT["__polytracker_log_func_exit"]
    end
    
    subgraph "Runtime Hooks"
        CUSTOM --> TDAG_UNION["get_polytracker_tdag().union_labels"]
        COND --> AFFECTS["get_polytracker_tdag().affects_control_flow"]
        ENTRY --> FUNC_ENTRY["get_polytracker_tdag().function_entry"]
        EXIT --> FUNC_EXIT["get_polytracker_tdag().function_exit"]
    end
```

The key runtime callbacks inserted by the instrumentation include:

- `__polytracker_union_table()` - Called when taint labels are combined
- `__polytracker_log_conditional_branch()` - Tracks control flow dependencies
- `__polytracker_log_func_entry()` and `__polytracker_log_func_exit()` - Function call tracing

**Sources:** [polytracker/src/polytracker/polytracker.cpp:40-102](), [polytracker/include/polytracker/polytracker.h:1-30]()

## Stage 2: Runtime Execution and Data Collection

During execution, the instrumented program calls PolyTracker runtime functions that build up the taint directed acyclic graph (TDAG) in memory and write it to disk.

### Initialization and Configuration

The runtime system initializes through `taint_start()` which reads environment variables and sets up the global `PolyTracker` instance:

```mermaid
graph TB
    START["__taint_start()"] --> SETTINGS["polytracker_get_settings()"]
    SETTINGS --> ENV["polytracker_parse_env()"]
    ENV --> DEFAULTS["set_defaults()"]
    DEFAULTS --> CONSTRUCT["PolyTracker Constructor"]
    CONSTRUCT --> SINKS["sink_streams()"]
    SINKS --> SOURCES["stdin_source()"]
    SOURCES --> ATEXIT["atexit(polytracker_end)"]
    
    subgraph "Environment Variables"
        POLYDB["POLYDB"]
        STDOUT["POLYTRACKER_STDOUT_SINK"] 
        STDERR["POLYTRACKER_STDERR_SINK"]
        STDIN["POLYTRACKER_STDIN_SOURCE"]
        ARGV["POLYTRACKER_TAINT_ARGV"]
    end
```

**Sources:** [polytracker/src/polytracker/main.cpp:150-159](), [polytracker/src/polytracker/main.cpp:89-96](), [polytracker/src/polytracker/main.cpp:59-79]()

### Taint Label Management

The core of PolyTracker's runtime is the taint label union operation. When two tainted values are combined, `__polytracker_union_table()` creates a new label representing their union:

| Function | Purpose | TDAG Impact |
|----------|---------|-------------|
| `__polytracker_union_table()` | Combines two taint labels | Creates union/range nodes |
| `__polytracker_log_conditional_branch()` | Marks labels affecting control flow | Sets affects_control_flow bit |
| `__polytracker_log_func_entry()` | Logs function entry | Adds to function call trace |
| `__polytracker_log_func_exit()` | Logs function exit | Completes function call trace |

The runtime distinguishes between union labels (arbitrary combinations) and range labels (consecutive memory regions) for efficiency.

**Sources:** [polytracker/src/polytracker/polytracker.cpp:40-56](), [docs/tdag.md:88-112]()

## Stage 3: TDAG File Structure

The runtime writes execution data to a binary TDAG file with multiple sections:

```mermaid
graph TB
    subgraph "TDAG File Layout"
        HEADER["File Header<br/>Magic + Metadata"]
        LABELS["Labels Section<br/>Taint DAG Nodes"]
        SOURCES["Sources Section<br/>Input Byte Mappings"] 
        SINKS["Sinks Section<br/>Output Byte Mappings"]
        FUNCTIONS["Functions Section<br/>Function Metadata"]
        EVENTS["Events Section<br/>Call/Return Events"]
        STRINGS["String Table<br/>Function Names"]
        CONTROLFLOW["Control Flow Log<br/>Execution Trace"]
    end
    
    HEADER --> LABELS
    LABELS --> SOURCES
    SOURCES --> SINKS
    SINKS --> FUNCTIONS
    FUNCTIONS --> EVENTS
    EVENTS --> STRINGS
    STRINGS --> CONTROLFLOW
```

Each section has a predefined structure accessed by tag through the `TDFile` class. The labels section typically dominates file size, containing the full taint DAG with provenance relationships.

**Sources:** [docs/tdag.md:21-44](), [docs/tdag.md:66-87]()

## Stage 4: Analysis Framework

The Python analysis framework provides multiple ways to examine execution traces:

```mermaid
graph TB
    subgraph "Python Analysis Classes"
        TDFILE["TDFile<br/>Raw TDAG access"] --> TRACE["PolyTrackerTrace<br/>High-level interface"]
        TRACE --> FOREST["TaintForest<br/>Provenance analysis"]
        TRACE --> MAPPING["InputOutputMapping<br/>Byte influence tracking"]
        FOREST --> CAVITIES["Cavity Detection<br/>Dead code identification"]
        FOREST --> GRAMMAR["Grammar Extraction<br/>CFG generation"]
    end
    
    subgraph "Analysis Outputs"
        GRAMMAR --> TREES["Parse Trees"]
        MAPPING --> INFLUENCE["Input→Output Maps"]
        CAVITIES --> BLIND["Blind Spots"]
        FOREST --> DATAFLOW["Data Flow Graphs"]
    end
```

The analysis workflow typically follows this pattern:

1. Load TDAG file with `PolyTrackerTrace.load()`
2. Access raw data through `trace.tdfile` 
3. Build higher-level structures like `trace.taint_forest`
4. Perform specific analyses (grammar extraction, cavity detection, etc.)

**Sources:** [README.md:145-167](), [docs/tdag.md:15-20]()

## Key Data Structures and Algorithms

### Label Types and Operations

PolyTracker maintains three types of labels in the TDAG:

| Label Type | Description | Storage |
|------------|-------------|---------|
| Source | Input bytes from files/stdin | `uint32_t` with metadata bits |
| Union | Arbitrary label combinations | Parent pointers in DAG |
| Range | Consecutive source bytes | First/last byte indices |

The union operation implements the core taint propagation logic, deciding whether to create union or range labels based on memory adjacency.

### Shadow Memory Usage

PolyTracker uses shadow memory differently from standard DFSan. Labels are cached in shadow memory only after being written to the TDAG file, enabling efficient lookup of intermediate results while maintaining the full provenance graph on disk.

**Sources:** [docs/tdag.md:76-87](), [docs/tdag.md:88-112]()

## Performance Characteristics

PolyTracker's design prioritizes:

- **Scalability**: Can track up to 2³¹-1 simultaneous taint labels
- **Low Runtime Overhead**: Negligible performance impact for most programs  
- **Complete Provenance**: Maintains full taint relationships unlike sampling approaches
- **Post-hoc Analysis**: Enables offline analysis without runtime computation overhead

The worst-case performance occurs when single memory locations accumulate taint from many input bytes simultaneously, common in compression and cryptographic algorithms.

**Sources:** [README.md:28-38](), [README.md:349-354]()

---

# Page: TDAG File Format

# TDAG File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)
- [examples/Dockerfile-acropalypse.demo](examples/Dockerfile-acropalypse.demo)
- [polytracker/__init__.py](polytracker/__init__.py)
- [polytracker/mapping.py](polytracker/mapping.py)
- [polytracker/taint_dag.py](polytracker/taint_dag.py)

</details>



This document describes the Tainted Directed Acyclic Graph (TDAG) binary file format used by PolyTracker to store execution traces and taint tracking information. For information about analyzing TDAG files, see [Trace Analysis Overview](#3.3). For details on the instrumentation that produces TDAG files, see [How PolyTracker Works](#3.1).

## Purpose and Structure

TDAG files serve as the primary data artifact that connects PolyTracker's instrumentation phase to its analysis phase. When an instrumented binary executes, it generates a `.tdag` file containing structured information about data flow, control flow, and taint propagation during program execution.

The TDAG format stores several complementary types of runtime information:
- **Taint labels** representing data flow relationships
- **Source and sink mappings** connecting input bytes to output bytes  
- **Control flow logs** for call stack reconstruction
- **Function metadata** for symbolic analysis

Sources: [polytracker/taint_dag.py:1-894](), [docs/tdag.md:1-124]()

## File Layout

TDAG files use a sectioned binary format with a fixed header followed by variable-length sections. The `TDFile` class handles parsing this structure using memory mapping for efficient access to large trace files.

### High-Level File Structure

```mermaid
graph TB
    subgraph "TDAG File Structure"
        TDFileMeta["TDFileMeta<br/>File Header"]
        SectionHeaders["Section Headers<br/>(TDSectionMeta[])"]
        
        subgraph "Data Sections"
            Sources["TDSourceSection<br/>Input Sources"]
            Labels["TDLabelSection<br/>Taint Labels"]
            Strings["TDStringSection<br/>String Table"]
            Sinks["TDSinkSection<br/>Output Sinks"]
            SourceIndex["TDSourceIndexSection<br/>Source Bitmap"]
            Functions["TDFunctionsSection<br/>Function Names"]
            Events["TDEventsSection<br/>Function Events"]
            ControlFlow["TDControlFlowLogSection<br/>Call Stack Log"]
        end
    end
    
    TDFileMeta --> SectionHeaders
    SectionHeaders --> Sources
    SectionHeaders --> Labels
    SectionHeaders --> Strings
    SectionHeaders --> Sinks
    SectionHeaders --> SourceIndex
    SectionHeaders --> Functions
    SectionHeaders --> Events
    SectionHeaders --> ControlFlow
```

Sources: [polytracker/taint_dag.py:46-94](), [polytracker/taint_dag.py:439-487]()

### File Header Format

The file begins with `TDFileMeta` containing magic bytes and section metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `tdag` | `c_char[4]` | Magic bytes identifying TDAG format |
| `magic` | `c_uint16` | Format version identifier |
| `section_count` | `c_uint16` | Number of sections in file |

Each section is described by `TDSectionMeta` with tag, alignment, offset, and size information.

Sources: [polytracker/taint_dag.py:46-61](), [polytracker/taint_dag.py:63-78]()

## Section Types and Data Structures

### Taint Label Section

The `TDLabelSection` contains the core taint tracking data as 64-bit encoded values. Each label represents either a source taint or a derived taint created through program operations.

```mermaid
graph LR
    subgraph "Taint Label Types"
        TDSourceNode["TDSourceNode<br/>Source Taint<br/>(idx, offset)"]
        TDRangeNode["TDRangeNode<br/>Consecutive Labels<br/>(first, last)"]
        TDUnionNode["TDUnionNode<br/>Combined Taints<br/>(left, right)"]
        TDUntaintedNode["TDUntaintedNode<br/>Clean Data"]
    end
    
    subgraph "Label Encoding"
        RawLabel["Raw Label<br/>(uint64_t)"]
        Decoder["decode_node()"]
        
        RawLabel --> Decoder
        Decoder --> TDSourceNode
        Decoder --> TDRangeNode  
        Decoder --> TDUnionNode
        Decoder --> TDUntaintedNode
    end
```

The `decode_node()` method in `TDFile` interprets the bit-packed label format:
- **Source taints**: Reference input file index and byte offset
- **Range nodes**: Represent consecutive taint labels efficiently  
- **Union nodes**: Combine two parent labels
- **Control flow bit**: Indicates if taint affected branching

Sources: [polytracker/taint_dag.py:358-404](), [polytracker/taint_dag.py:539-560]()

### Input/Output Mapping Sections

The `TDSourceSection` and `TDSinkSection` enable mapping between input bytes and output bytes:

| Section | Structure | Content |
|---------|-----------|---------|
| `TDSourceSection` | `TDFDHeader[]` | File descriptors and input sources |
| `TDSinkSection` | `TDSink[]` | Output locations with taint labels |
| `TDSourceIndexSection` | Bitmap | Index of which labels are source taints |

Sources: [polytracker/taint_dag.py:81-94](), [polytracker/taint_dag.py:265-278](), [polytracker/taint_dag.py:310-318]()

### Control Flow Sections

Function tracing and call stack reconstruction use three related sections:

```mermaid
graph TB
    subgraph "Control Flow Data"
        TDStringSection["TDStringSection<br/>Function Names"]
        TDFunctionsSection["TDFunctionsSection<br/>Function Headers<br/>(TDFnHeader[])"]
        TDEventsSection["TDEventsSection<br/>Entry/Exit Events<br/>(TDEvent[])"]
        TDControlFlowLogSection["TDControlFlowLogSection<br/>Compressed Call Log"]
    end
    
    subgraph "Event Types"
        EnterEvent["TDEnterFunctionEvent"]
        LeaveEvent["TDLeaveFunctionEvent"] 
        TaintedEvent["TDTaintedControlFlowEvent"]
    end
    
    TDControlFlowLogSection --> EnterEvent
    TDControlFlowLogSection --> LeaveEvent
    TDControlFlowLogSection --> TaintedEvent
    
    TDFunctionsSection --> TDStringSection
    TDEventsSection --> TDFunctionsSection
```

The `TDControlFlowLogSection` uses varint encoding to compactly store function entry/exit events and control flow influence.

Sources: [polytracker/taint_dag.py:190-263](), [polytracker/taint_dag.py:320-336](), [polytracker/taint_dag.py:133-188]()

## Reading and Parsing

### TDFile Class Interface

The `TDFile` class provides the primary interface for reading TDAG files:

```python
# Core file operations
tdfile = TDFile(binary_file_object)
node = tdfile.decode_node(label_id) 
raw_value = tdfile.read_node(label_id)

# Section access
for source_label in tdfile.input_labels():
    node = tdfile.decode_node(source_label)
    
for sink in tdfile.sinks:
    print(f"Output at {sink.offset}: label {sink.label}")
```

The class uses memory mapping via `mmap()` for efficient access to large files and caches decoded nodes to avoid repeated parsing.

Sources: [polytracker/taint_dag.py:439-580]()

### High-Level Trace Interface

`TDProgramTrace` provides a higher-level interface that integrates TDAG data with analysis tools:

```mermaid
graph TB
    subgraph "Analysis Interface"
        TDProgramTrace["TDProgramTrace<br/>High-level trace API"]
        TDFile["TDFile<br/>Low-level file access"]
        TDTaintForest["TDTaintForest<br/>Taint relationship graph"]
    end
    
    subgraph "Analysis Operations"
        InputMapping["inputs property<br/>Source file enumeration"]
        OutputTaints["output_taints property<br/>Sink enumeration"]
        ControlFlow["inputs_affecting_control_flow()<br/>Branch influence analysis"]
        FileOffsets["file_offset()<br/>Source location mapping"]
    end
    
    TDProgramTrace --> TDFile
    TDProgramTrace --> TDTaintForest
    TDProgramTrace --> InputMapping
    TDProgramTrace --> OutputTaints
    TDProgramTrace --> ControlFlow
    TDProgramTrace --> FileOffsets
```

This interface abstracts away the binary format details and provides methods for common analysis tasks like input/output mapping and control flow analysis.

Sources: [polytracker/taint_dag.py:590-691](), [polytracker/taint_dag.py:734-815]()

## Command Line Tools

The `TDInfo` command provides inspection capabilities for TDAG files:

```bash
# Basic file information
polytracker info trace.tdag

# Print specific sections
polytracker info --print-fd-headers trace.tdag
polytracker info --print-taint-sinks trace.tdag
polytracker info --print-control-flow-log trace.tdag
```

Sources: [polytracker/taint_dag.py:817-894]()

---

# Page: Trace Analysis Overview

# Trace Analysis Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/cache.py](polytracker/cache.py)
- [polytracker/cfg.py](polytracker/cfg.py)
- [polytracker/datalog.py](polytracker/datalog.py)
- [polytracker/diffing.py](polytracker/diffing.py)
- [polytracker/grammars.py](polytracker/grammars.py)
- [polytracker/graphs.py](polytracker/graphs.py)
- [polytracker/parsing.py](polytracker/parsing.py)
- [polytracker/polytracker.py](polytracker/polytracker.py)
- [polytracker/taint_forest.py](polytracker/taint_forest.py)
- [polytracker/tracing.py](polytracker/tracing.py)
- [polytracker/visualizations.py](polytracker/visualizations.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



This page provides an overview of the analysis capabilities available for PolyTracker execution traces. Once PolyTracker has instrumented a program and captured its execution in TDAG files, a variety of analysis techniques can be applied to understand program behavior, extract grammars, identify security vulnerabilities, and map input-to-output relationships.

For detailed information about specific analysis techniques, see [Grammar Extraction](#5.1), [Taint Forest Analysis](#5.2), [Input/Output Mapping](#5.3), [Cavity Detection](#5.4), and [Visualizations and Reports](#5.5). For information about the TDAG file format that stores trace data, see [TDAG File Format](#3.2).

## Trace Data Model

PolyTracker represents program execution traces using a hierarchical model of events and data structures. The core abstractions provide multiple levels of granularity for analysis.

### Core Trace Data Structures

```mermaid
graph TB
    ProgramTrace["ProgramTrace"]
    Function["Function"]
    BasicBlock["BasicBlock"] 
    TraceEvent["TraceEvent"]
    FunctionEntry["FunctionEntry"]
    FunctionReturn["FunctionReturn"]
    BasicBlockEntry["BasicBlockEntry"]
    TaintAccess["TaintAccess"]
    Input["Input"]
    Taints["Taints"]
    
    ProgramTrace --> Function
    ProgramTrace --> Input
    Function --> BasicBlock
    BasicBlock --> BasicBlockEntry
    TraceEvent --> FunctionEntry
    TraceEvent --> FunctionReturn
    TraceEvent --> BasicBlockEntry
    BasicBlockEntry --> TaintAccess
    TaintAccess --> Taints
    Taints --> Input
    
    subgraph "Static Structure"
        Function
        BasicBlock
    end
    
    subgraph "Runtime Events"
        TraceEvent
        FunctionEntry
        FunctionReturn
        BasicBlockEntry
        TaintAccess
    end
    
    subgraph "Taint Data"
        Input
        Taints
    end
```

**Sources:** [polytracker/tracing.py:371-426](), [polytracker/tracing.py:503-609](), [polytracker/tracing.py:215-369]()

The `ProgramTrace` class serves as the entry point for all analysis, providing access to functions, inputs, and trace events. Static structures like `Function` and `BasicBlock` represent the program's structure, while runtime events like `FunctionEntry` and `BasicBlockEntry` capture the dynamic execution sequence.

## Analysis Workflow

Trace analysis in PolyTracker follows a consistent pattern from TDAG files to actionable insights:

### Analysis Pipeline

```mermaid
graph LR
    TDAG["TDAG Files"]
    TDFile["TDFile Parser"]
    ProgramTrace["ProgramTrace"]
    
    subgraph "Analysis Types"
        GrammarExtraction["trace_to_grammar()"]
        TaintForest["TaintForest Analysis"]
        ParseTrees["trace_to_tree()"]
        InputOutput["InputOutputMapping"]
        Diffing["TraceDiff"]
        Visualizations["Visualization Tools"]
    end
    
    subgraph "Output Formats"
        CFG["Control Flow Graphs"]
        DOT["GraphViz DOT"]
        Datalog["Datalog Rules"]
        Images["Image Files"]
        Reports["Analysis Reports"]
    end
    
    TDAG --> TDFile
    TDFile --> ProgramTrace
    ProgramTrace --> GrammarExtraction
    ProgramTrace --> TaintForest
    ProgramTrace --> ParseTrees
    ProgramTrace --> InputOutput
    ProgramTrace --> Diffing
    ProgramTrace --> Visualizations
    
    GrammarExtraction --> DOT
    GrammarExtraction --> Datalog
    TaintForest --> CFG
    ParseTrees --> DOT
    Diffing --> Reports
    Visualizations --> Images
```

**Sources:** [polytracker/grammars.py:982-1048](), [polytracker/parsing.py:255-303](), [polytracker/diffing.py:121-458](), [polytracker/taint_forest.py:51-105]()

## Analysis Capabilities

### Grammar Extraction

PolyTracker can automatically extract context-free grammars from program execution traces by analyzing how input bytes flow through function calls and basic blocks. The `trace_to_grammar()` function in [polytracker/grammars.py]() converts execution traces into `Grammar` objects with `Production` rules.

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| Grammar Generation | Extract CFG from traces | `Grammar`, `Production`, `Rule` |
| Parse Tree Construction | Build hierarchical parse representations | `ParseTree`, `ImmutableParseTree`, `MutableParseTree` |
| Earley Parsing | Parse inputs against extracted grammars | `EarleyParser`, `EarleyState` |

**Sources:** [polytracker/grammars.py:982-1048](), [polytracker/parsing.py:29-119]()

### Taint Forest Analysis

The `TaintForest` abstraction represents the provenance graph of how tainted data propagates through program execution. Each `TaintForestNode` represents a taint label with optional parent relationships showing data flow dependencies.

```mermaid
graph TB
    TaintForest["TaintForest"]
    TaintForestNode["TaintForestNode"]
    Input["Input"]
    DAG["DAG[TaintForestNode]"]
    
    TaintForest --> TaintForestNode
    TaintForestNode --> Input
    TaintForest --> DAG
    
    TaintForestNode --> ParentOne["parent_one"]
    TaintForestNode --> ParentTwo["parent_two"]
    ParentOne --> TaintForestNode
    ParentTwo --> TaintForestNode
```

**Sources:** [polytracker/taint_forest.py:11-84]()

### Input/Output Mapping

Analysis tools can map which input bytes influence which output bytes or program behaviors. The `Taints` class provides methods to analyze tainted regions and track data provenance through `TaintedRegion` objects.

### Trace Comparison and Diffing

The `TraceDiff` class enables comparison between multiple execution traces to identify:
- Functions called in one trace but not another
- Different input bytes that affected control flow
- Byte regions accessed only in specific traces

**Sources:** [polytracker/diffing.py:121-458]()

### Visualization and Reporting

PolyTracker provides several visualization capabilities:
- Temporal animations showing input byte access over time
- File difference visualizations using PIL images
- Control flow graphs in GraphViz DOT format
- Taint forest diagrams

## Data Formats and Representations

### Parse Trees

PolyTracker supports multiple parse tree representations for different analysis needs:

| Tree Type | Mutability | Use Case |
|-----------|------------|----------|
| `ParseTree[V]` | Abstract base | Generic tree operations |
| `ImmutableParseTree[V]` | Immutable | Functional analysis, safe sharing |
| `MutableParseTree[V]` | Mutable | Tree construction, modification |
| `NonGeneralizedParseTree` | Mutable | Trace-specific analysis with byte ranges |

**Sources:** [polytracker/parsing.py:29-181](), [polytracker/parsing.py:309-605]()

### Taint Representations

The taint system provides several levels of granularity:

- `ByteOffset`: Single byte taint (extends `TaintedRegion`)
- `TaintedRegion`: Contiguous region of tainted bytes  
- `Taints`: Collection of tainted regions with analysis methods
- `TaintAccess`: Individual taint access event during execution

**Sources:** [polytracker/tracing.py:74-369]()

### Export Formats

Analysis results can be exported to multiple formats:
- **GraphViz DOT**: For control flow graphs and parse trees
- **Datalog**: For logic programming and formal analysis
- **Images**: PNG/GIF for visualizations and animations
- **CSV**: Via Datalog output declarations for structured data

**Sources:** [polytracker/datalog.py:179-238](), [polytracker/visualizations.py:36-69](), [polytracker/graphs.py:138-183]()

---

# Page: Using PolyTracker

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/__main__.py](polytracker/__main__.py)
- [polytracker/containerization.py](polytracker/containerization.py)
- [polytracker/plugins.py](polytracker/plugins.py)
- [polytracker/repl.py](polytracker/repl.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_polytracker.py](tests/test_polytracker.py)

</details>



This document covers PolyTracker's command line interface, including the main `polytracker` command, interactive REPL mode, and the extensible plugin system for adding new commands. For information about specific build and instrumentation commands, see [Build System Integration](#4.2). For details about Docker containerization commands, this page covers the `docker` subcommand structure.

## Main CLI Entry Point

PolyTracker's command line interface is implemented through a main entry point that provides both direct command execution and interactive modes. The CLI uses Python's `argparse` module and a plugin-based architecture for extensibility.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["polytracker.__main__.main()"]
        PARSER["ArgumentParser"]
        VERSION["--version/-v flag"]
    end
    
    subgraph "Execution Modes"
        COMMANDS["Command Execution"]
        REPL["Interactive REPL"]
        HELP["Help Display"]
    end
    
    subgraph "Plugin System"
        PLUGINS["plugins.PLUGINS"]
        COMMANDS_DICT["plugins.COMMANDS"]
        SUBPARSERS["add_command_subparsers()"]
    end
    
    MAIN --> PARSER
    PARSER --> VERSION
    PARSER --> SUBPARSERS
    SUBPARSERS --> PLUGINS
    SUBPARSERS --> COMMANDS_DICT
    
    MAIN --> COMMANDS
    MAIN --> REPL
    MAIN --> HELP
    
    COMMANDS --> PLUGINS
```

The main entry point determines execution mode based on command line arguments and terminal context:

| Condition | Mode | Action |
|-----------|------|--------|
| `--version` flag | Version | Print version and exit |
| Valid command args | Command | Execute specific command |
| Interactive terminal | REPL | Start interactive session |
| Non-interactive | Help | Display help message |

**Sources:** [polytracker/__main__.py:8-49](), [polytracker/plugins.py:367-379]()

## Interactive REPL Mode

PolyTracker provides an interactive Read-Eval-Print Loop (REPL) that combines Python execution with specialized PolyTracker commands. The REPL is automatically started when running `polytracker` without arguments in an interactive terminal.

```mermaid
graph LR
    subgraph "REPL Components"
        SESSION["PromptSession"]
        COMPLETER["PolyTrackerCompleter"]
        LEXER["PygmentsLexer"]
        COMMANDS["REPLCommand objects"]
    end
    
    subgraph "REPL State"
        STATE["self.state dict"]
        GLOBALS["registered_globals"]
        BUILTINS["Python builtins"]
    end
    
    subgraph "Command Registration"
        REGISTER["@PolyTrackerREPL.register()"]
        COMMAND_DICT["PolyTrackerREPL.commands"]
        FUNC_WRAPPER["REPLCommand wrapper"]
    end
    
    SESSION --> COMPLETER
    SESSION --> LEXER
    COMPLETER --> COMMANDS
    
    REGISTER --> FUNC_WRAPPER
    FUNC_WRAPPER --> COMMAND_DICT
    COMMAND_DICT --> STATE
    
    GLOBALS --> STATE
    BUILTINS --> STATE
```

### REPL Command System

The REPL supports both Python code execution and specialized PolyTracker commands. Commands are registered using decorators and wrapped in `REPLCommand` objects:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `REPLCommand` | Command wrapper | [polytracker/repl.py:99-148]() |
| `@register()` decorator | Command registration | [polytracker/repl.py:190-205]() |
| `PolyTrackerCompleter` | Tab completion | [polytracker/repl.py:21-97]() |
| Multi-line support | Python code blocks | [polytracker/repl.py:242-344]() |

**Sources:** [polytracker/repl.py:160-417](), [polytracker/__main__.py:32-36]()

## Plugin Architecture

PolyTracker uses a sophisticated plugin system that allows for extensible command implementation through metaclasses and inheritance hierarchies.

```mermaid
graph TB
    subgraph "Plugin Base Classes"
        PLUGIN["Plugin (ABC)"]
        COMMAND["Command (ABC)"]
        SUBCOMMAND["Subcommand[C]"]
        EXTENSION["CommandExtension[C]"]
    end
    
    subgraph "Registration System"
        PLUGINMETA["PluginMeta"]
        PLUGINS_DICT["PLUGINS dict"]
        COMMANDS_DICT["COMMANDS dict"]
        AUTO_REGISTER["Automatic registration"]
    end
    
    subgraph "Command Hierarchy"
        ABSTRACT_CMD["AbstractCommand"]
        PARENT_PARSERS["parent_parsers"]
        SUBPARSER["subparser creation"]
        INIT_ARGS["__init_arguments__()"]
    end
    
    PLUGIN --> PLUGINMETA
    COMMAND --> PLUGINMETA
    PLUGINMETA --> AUTO_REGISTER
    AUTO_REGISTER --> PLUGINS_DICT
    AUTO_REGISTER --> COMMANDS_DICT
    
    COMMAND --> ABSTRACT_CMD
    ABSTRACT_CMD --> PARENT_PARSERS
    ABSTRACT_CMD --> SUBPARSER
    ABSTRACT_CMD --> INIT_ARGS
    
    SUBCOMMAND --> COMMAND
    EXTENSION --> PLUGIN
```

### Command Implementation Pattern

Commands are implemented by extending the `Command` class and defining required attributes:

```python
class ExampleCommand(Command):
    name = "example"
    help = "Example command description"
    
    def __init_arguments__(self, parser: ArgumentParser):
        parser.add_argument("--option", help="Command option")
    
    def run(self, args: Namespace):
        # Command implementation
        return 0
```

**Sources:** [polytracker/plugins.py:103-130](), [polytracker/plugins.py:238-243]()

## Docker Integration Commands

PolyTracker provides seamless Docker integration through the `docker` command and its subcommands. This allows users to run PolyTracker in containerized environments without local installation.

```mermaid
graph TB
    subgraph "Docker Command Structure"
        DOCKER_CMD["DockerCommand"]
        DOCKER_CONTAINER["DockerContainer"]
        DOCKERFILE["Dockerfile helper"]
    end
    
    subgraph "Docker Subcommands"
        EXISTS["DockerExists"]
        PULL["DockerPull"]
        REBUILD["DockerRebuild"]
        RUN["DockerRun"]
    end
    
    subgraph "Container Management"
        IMAGE_CHECK["exists() method"]
        BUILD_TIME["last_build_time()"]
        OUT_OF_DATE["out_of_date_sources()"]
        RUN_CONTAINER["run() method"]
    end
    
    DOCKER_CMD --> DOCKER_CONTAINER
    DOCKER_CMD --> DOCKERFILE
    
    EXISTS --> IMAGE_CHECK
    PULL --> DOCKER_CONTAINER
    REBUILD --> BUILD_TIME
    REBUILD --> OUT_OF_DATE
    RUN --> RUN_CONTAINER
    
    DOCKER_CONTAINER --> IMAGE_CHECK
    DOCKER_CONTAINER --> BUILD_TIME
    DOCKER_CONTAINER --> OUT_OF_DATE
    DOCKER_CONTAINER --> RUN_CONTAINER
```

### Docker Command Functionality

| Subcommand | Purpose | Key Methods |
|------------|---------|-------------|
| `exists` | Check if image exists | `DockerContainer.exists()` |
| `pull` | Pull from DockerHub | `DockerContainer.pull()` |
| `rebuild` | Rebuild from source | `DockerContainer.rebuild()` |
| `run` | Execute in container | `DockerContainer.run()` |

The Docker integration includes automatic detection of out-of-date source files and interactive prompts for rebuilding containers when necessary.

**Sources:** [polytracker/containerization.py:88-317](), [polytracker/containerization.py:319-530]()

## Command Execution Flow

The CLI processes commands through a structured flow that handles argument parsing, command resolution, and execution:

```mermaid
graph TD
    START["polytracker command"]
    PARSE_ARGS["ArgumentParser.parse_args()"]
    HAS_FUNC{"hasattr(args, 'func')"}
    VERSION_CHECK{"args.version"}
    TTY_CHECK{"sys.stdin.isatty() && sys.stdout.isatty()"}
    
    PRINT_VERSION["print(polytracker.version())"]
    START_REPL["PolyTrackerREPL().run()"]
    PRINT_HELP["parser.print_help()"]
    EXEC_FUNC["args.func(args)"]
    
    RETURN_CODE["Process return code"]
    
    START --> PARSE_ARGS
    PARSE_ARGS --> HAS_FUNC
    
    HAS_FUNC -->|No| VERSION_CHECK
    VERSION_CHECK -->|Yes| PRINT_VERSION
    VERSION_CHECK -->|No| TTY_CHECK
    TTY_CHECK -->|Yes| START_REPL
    TTY_CHECK -->|No| PRINT_HELP
    
    HAS_FUNC -->|Yes| EXEC_FUNC
    
    PRINT_VERSION --> RETURN_CODE
    START_REPL --> RETURN_CODE
    PRINT_HELP --> RETURN_CODE
    EXEC_FUNC --> RETURN_CODE
```

### Return Code Handling

The CLI normalizes return values from commands according to these rules:

| Return Value | Normalized Code | Meaning |
|--------------|-----------------|---------|
| `None` | `0` | Success |
| `int` | Same value | Explicit code |
| Truthy | `0` | Success |
| Falsy | `1` | Failure |

**Sources:** [polytracker/__main__.py:25-49]()

## Extension and Customization

The plugin system supports two types of extensions:

### Subcommands
Add new subcommands to existing commands by extending `Subcommand[ParentType]`:

```python
class ExampleSubcommand(Subcommand[ParentCommand]):
    name = "sub"
    help = "Subcommand help"
    parent_type = ParentCommand
```

### Command Extensions
Extend existing commands with additional functionality through `CommandExtension[ParentType]`:

```python
class ExampleExtension(CommandExtension[ParentCommand]):
    name = "extension"
    parent_type = ParentCommand
    
    def run(self, command: ParentCommand, args: Namespace):
        # Extension logic runs after parent command
```

**Sources:** [polytracker/plugins.py:258-336](), [polytracker/plugins.py:338-365]()

---

# Page: Build System Integration

# Build System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [polytracker/CMakeLists.txt](polytracker/CMakeLists.txt)
- [polytracker/build.py](polytracker/build.py)
- [polytracker/custom_abi/CMakeLists.txt](polytracker/custom_abi/CMakeLists.txt)
- [polytracker/src/CMakeLists.txt](polytracker/src/CMakeLists.txt)
- [polytracker/src/passes/pass_plugin.cpp](polytracker/src/passes/pass_plugin.cpp)
- [setup.py](setup.py)
- [tests/test_cf_log.cpp](tests/test_cf_log.cpp)
- [tests/test_cf_log.py](tests/test_cf_log.py)
- [unittests/src/taintdag/CMakeLists.txt](unittests/src/taintdag/CMakeLists.txt)
- [unittests/src/taintdag/fnmapping.cpp](unittests/src/taintdag/fnmapping.cpp)
- [unittests/src/taintdag/fntrace.cpp](unittests/src/taintdag/fntrace.cpp)

</details>



This document covers how to integrate PolyTracker with existing build systems to instrument C/C++ applications. It explains the build pipeline commands, their dependencies, and how they work together to transform source code into instrumented binaries that can generate taint traces.

For information about the resulting trace analysis, see [Trace Analysis Overview](#3.3). For details about instrumenting specific applications, see [Instrumenting Applications](#4.3).

## Overview

PolyTracker's build system integration revolves around capturing an existing build process, extracting LLVM bitcode, instrumenting it with taint tracking passes, and linking it into instrumented executables. The process uses `blight` for build capture and `gclang`/`gclang++` for bitcode embedding, followed by a series of PolyTracker-specific transformation steps.

The workflow supports both manual step-by-step instrumentation and automated target instrumentation for convenience.

## Build Pipeline Architecture

The build system integration consists of several interconnected components that transform source code through multiple stages:

**Build Pipeline Components**

```mermaid
graph LR
    subgraph "Source Build"
        SRC["Source Files"]
        BUILD["Build System\n(make, cmake, etc)"]
    end
    
    subgraph "PolyTracker Build Commands"
        POLYBUILD["polytracker build"]
        EXTRACT["polytracker extract-bc"]
        OPT["polytracker opt-bc"]
        INSTRUMENT["polytracker instrument-bc"]
        LOWER["polytracker lower-bc"]
        TARGETS["polytracker instrument-targets"]
    end
    
    subgraph "Intermediate Artifacts"
        BINARY["Clean Binary"]
        BC["LLVM Bitcode"]
        OPTBC["Optimized Bitcode"]
        INSTBC["Instrumented Bitcode"]
        JOURNAL["blight_journal.jsonl"]
    end
    
    subgraph "Final Output"
        INSTBIN["Instrumented Binary"]
    end
    
    SRC --> BUILD
    BUILD --> POLYBUILD
    POLYBUILD --> BINARY
    POLYBUILD --> JOURNAL
    
    BINARY --> EXTRACT
    EXTRACT --> BC
    BC --> OPT
    OPT --> OPTBC
    OPTBC --> INSTRUMENT
    INSTRUMENT --> INSTBC
    INSTBC --> LOWER
    JOURNAL --> LOWER
    LOWER --> INSTBIN
    
    POLYBUILD --> TARGETS
    TARGETS --> INSTBIN
```

Sources: [polytracker/build.py:1-448]()

## Core Build Commands

PolyTracker provides several commands that work together to instrument existing projects. Each command handles a specific stage of the transformation pipeline.

### Build Command (`polytracker build`)

The `Build` class captures the original build process using `blight` instrumentation:

**Build Process Flow**

```mermaid
graph TD
    subgraph "Environment Setup"
        ENV_CHECK["_ensure_env_set()"]
        COMPILER_DIR["COMPILER_DIR"]
        CXX_LIB_PATH["CXX_LIB_PATH"]
        ARTIFACT_STORE["WLLVM_ARTIFACT_STORE"]
    end
    
    subgraph "Blight Configuration"
        BLIGHT_ACTIONS["BLIGHT_ACTIONS"]
        INJECT_FLAGS["InjectFlags"]
        RECORD["Record"]
        FIND_IO["FindInputs/FindOutputs"]
        IGNORE_FLAGS["IgnoreFlags"]
    end
    
    subgraph "Compiler Wrapping"
        GCLANG["gclang"]
        GCLANGXX["gclang++"]
        WRAPPED_CC["BLIGHT_WRAPPED_CC"]
        WRAPPED_CXX["BLIGHT_WRAPPED_CXX"]
    end
    
    subgraph "Build Execution"
        BLIGHT_EXEC["blight-exec"]
        USER_CMD["User Build Command"]
        JOURNAL_OUT["blight_journal.jsonl"]
        ARTIFACTS["Build Artifacts"]
    end
    
    ENV_CHECK --> BLIGHT_ACTIONS
    COMPILER_DIR --> INJECT_FLAGS
    CXX_LIB_PATH --> INJECT_FLAGS
    ARTIFACT_STORE --> FIND_IO
    
    BLIGHT_ACTIONS --> BLIGHT_EXEC
    INJECT_FLAGS --> BLIGHT_EXEC
    RECORD --> BLIGHT_EXEC
    FIND_IO --> BLIGHT_EXEC
    IGNORE_FLAGS --> BLIGHT_EXEC
    
    GCLANG --> WRAPPED_CC
    GCLANGXX --> WRAPPED_CXX
    WRAPPED_CC --> BLIGHT_EXEC
    WRAPPED_CXX --> BLIGHT_EXEC
    
    BLIGHT_EXEC --> USER_CMD
    USER_CMD --> JOURNAL_OUT
    USER_CMD --> ARTIFACTS
```

Sources: [polytracker/build.py:36-82](), [polytracker/build.py:249-264]()

### Bitcode Extraction (`polytracker extract-bc`)

The `ExtractBitcode` class extracts embedded LLVM bitcode from compiled binaries:

```mermaid
graph LR
    INPUT["Input Binary\n(executable/library)"]
    GET_BC["get-bc command"]
    OUTPUT["Output Bitcode\n(.bc file)"]
    
    INPUT --> GET_BC
    GET_BC --> OUTPUT
```

This uses the `get-bc` utility from `gllvm` to extract bitcode that was embedded during the build process.

Sources: [polytracker/build.py:140-143](), [polytracker/build.py:266-283]()

### Optimization (`polytracker opt-bc`)

The `OptimizeBitcode` class applies LLVM optimizations to the extracted bitcode:

```mermaid
graph LR
    INPUT_BC["Input Bitcode"]
    OPT_CMD["opt -O3"]
    OUTPUT_BC["Optimized Bitcode"]
    
    INPUT_BC --> OPT_CMD
    OPT_CMD --> OUTPUT_BC
```

Sources: [polytracker/build.py:145-148](), [polytracker/build.py:285-302]()

### Instrumentation (`polytracker instrument-bc`)

The `InstrumentBitcode` class applies PolyTracker's LLVM passes for taint tracking and function tracing:

**Instrumentation Pass Pipeline**

```mermaid
graph TD
    subgraph "Input Configuration"
        INPUT_BC["Input Bitcode"]
        TAINT_FLAG["--taint flag"]
        FTRACE_FLAG["--ftrace flag"]
        IGNORE_LISTS["--ignore-lists"]
    end
    
    subgraph "Pass Loading"
        POLY_PASS["libPolytrackerPass.so"]
        LOAD_PASS["-load"]
        LOAD_PLUGIN["-load-pass-plugin"]
    end
    
    subgraph "Pass Pipeline"
        PT_TAINT["pt-taint"]
        PT_FTRACE["pt-ftrace"]
        PT_DFSAN["pt-dfsan"]
        PT_RM_ATTR["pt-rm-fn-attr"]
    end
    
    subgraph "ABI Lists"
        POLY_ABI["polytracker_abilist.txt"]
        DFSAN_ABI["dfsan_abilist.txt"]
        CUSTOM_ABI["Custom ABI Lists"]
    end
    
    INPUT_BC --> POLY_PASS
    TAINT_FLAG --> PT_TAINT
    FTRACE_FLAG --> PT_FTRACE
    IGNORE_LISTS --> CUSTOM_ABI
    
    POLY_PASS --> LOAD_PASS
    LOAD_PASS --> LOAD_PLUGIN
    LOAD_PLUGIN --> PT_TAINT
    PT_TAINT --> PT_FTRACE
    PT_FTRACE --> PT_DFSAN
    PT_DFSAN --> PT_RM_ATTR
    
    POLY_ABI --> PT_TAINT
    DFSAN_ABI --> PT_DFSAN
    CUSTOM_ABI --> PT_TAINT
    CUSTOM_ABI --> PT_DFSAN
```

Sources: [polytracker/build.py:170-230](), [polytracker/build.py:304-346]()

### Binary Lowering (`polytracker lower-bc`)

The `LowerBitcode` class links instrumented bitcode into executable binaries using build information from the blight journal:

**Lowering Process**

```mermaid
graph TD
    subgraph "Input Sources"
        INST_BC["Instrumented Bitcode"]
        JOURNAL["blight_journal.jsonl"]
        TARGET["Target Name"]
    end
    
    subgraph "Journal Processing"
        READ_JOURNAL["_read_blight_journal()"]
        FIND_TARGET["_find_target()"]
        BLIGHT_CMD["Build Command Info"]
    end
    
    subgraph "Library Dependencies"
        POLY_LIB["libPolytracker.a"]
        CXX_LIBS["libc++.a\nlibc++abi.a"]
        DFSAN_LIB["libclang_rt.dfsan"]
        SYSTEM_LIBS["-lm -ltinfo -lstdc++"]
    end
    
    subgraph "Link Command"
        COMPILER["Original Compiler"]
        LINK_ARGS["Original Args"]
        LIB_GROUP["-Wl,--start-group\n...\n-Wl,--end-group"]
        OUTPUT_BIN["Instrumented Binary"]
    end
    
    INST_BC --> READ_JOURNAL
    JOURNAL --> READ_JOURNAL
    TARGET --> FIND_TARGET
    READ_JOURNAL --> FIND_TARGET
    FIND_TARGET --> BLIGHT_CMD
    
    BLIGHT_CMD --> COMPILER
    BLIGHT_CMD --> LINK_ARGS
    POLY_LIB --> LIB_GROUP
    CXX_LIBS --> LIB_GROUP
    DFSAN_LIB --> LIB_GROUP
    SYSTEM_LIBS --> LIB_GROUP
    
    COMPILER --> OUTPUT_BIN
    LINK_ARGS --> OUTPUT_BIN
    LIB_GROUP --> OUTPUT_BIN
```

Sources: [polytracker/build.py:84-138](), [polytracker/build.py:348-381]()

## Environment Configuration

PolyTracker's build commands depend on several environment variables that specify the locations of compiler components and libraries:

| Environment Variable | Purpose | Default/Source |
|---------------------|---------|----------------|
| `COMPILER_DIR` | PolyTracker installation directory | Set by Docker container |
| `CXX_LIB_PATH` | Custom libc++ installation path | `/cxx_lib` in container |
| `DFSAN_LIB_PATH` | DataFlowSanitizer runtime library | Container build path |
| `WLLVM_ARTIFACT_STORE` | Storage for build artifacts | `/project_artifacts` |
| `WLLVM_BC_STORE` | Storage for bitcode files | `/project_bitcode` |

**Environment Setup Validation**

```mermaid
graph LR
    subgraph "Validation Functions"
        ENSURE_ENV["_ensure_env_set()"]
        ENSURE_PATH["_ensure_path_exists()"]
        COMPILER_DIR_PATH["_compiler_dir_path()"]
        CXX_DIR_PATH["_cxx_dir_path()"]
    end
    
    subgraph "Required Paths"
        COMPILER_DIR_VAR["COMPILER_DIR"]
        CXX_LIB_PATH_VAR["CXX_LIB_PATH"]
        POLY_PASS["libPolytrackerPass.so"]
        POLY_LIB["libPolytracker.a"]
        ABI_LISTS["ABI List Files"]
    end
    
    ENSURE_ENV --> COMPILER_DIR_VAR
    ENSURE_ENV --> CXX_LIB_PATH_VAR
    ENSURE_PATH --> POLY_PASS
    ENSURE_PATH --> POLY_LIB
    ENSURE_PATH --> ABI_LISTS
    
    COMPILER_DIR_PATH --> POLY_PASS
    COMPILER_DIR_PATH --> POLY_LIB
    CXX_DIR_PATH --> CXX_LIB_PATH_VAR
```

Sources: [polytracker/build.py:17-30](), [Dockerfile:127-138]()

## Automated Target Instrumentation

The `InstrumentTargets` class provides a high-level interface that combines all the individual steps into a single command:

**Complete Target Instrumentation Flow**

```mermaid
graph TD
    subgraph "Input"
        TARGETS["Target Names"]
        JOURNAL["Blight Journal"]
        FLAGS["Instrumentation Flags\n(--taint, --ftrace, --cflog)"]
    end
    
    subgraph "Processing Loop"
        FIND_TARGET["Find Target in Journal"]
        EXTRACT_BC["Extract Bitcode"]
        PREOPT_CHECK["Control Flow Logging?"]
        PREOPT_INST["Pre-optimization\nInstrumentation"]
        OPTIMIZE["Optimize Bitcode"]
        INSTRUMENT["Instrument Bitcode"]
        LOWER["Lower to Binary"]
    end
    
    subgraph "Output"
        INST_BINARY["Instrumented Binary"]
    end
    
    TARGETS --> FIND_TARGET
    JOURNAL --> FIND_TARGET
    FLAGS --> PREOPT_CHECK
    FLAGS --> INSTRUMENT
    
    FIND_TARGET --> EXTRACT_BC
    EXTRACT_BC --> PREOPT_CHECK
    PREOPT_CHECK -->|Yes| PREOPT_INST
    PREOPT_CHECK -->|No| OPTIMIZE
    PREOPT_INST --> OPTIMIZE
    OPTIMIZE --> INSTRUMENT
    INSTRUMENT --> LOWER
    LOWER --> INST_BINARY
```

The `--cflog` flag enables control flow logging, which requires pre-optimization instrumentation using the `_preopt_instrument_bitcode()` function.

Sources: [polytracker/build.py:383-448](), [polytracker/build.py:150-168]()

## Integration with CMake Build System

PolyTracker's own build system demonstrates integration patterns that can be applied to other projects:

**CMake Configuration Structure**

```mermaid
graph TD
    subgraph "Root CMake"
        ROOT_CMAKE["CMakeLists.txt"]
        TAPP_PROJECT["project(TAPP)"]
        SUBMODULES["Git Submodules Check"]
    end
    
    subgraph "PolyTracker CMake"
        POLY_CMAKE["polytracker/CMakeLists.txt"]
        POLY_PROJECT["project(polytracker)"]
        INSTALL_DIRS["Installation Directories"]
    end
    
    subgraph "Source CMake"
        SRC_CMAKE["polytracker/src/CMakeLists.txt"]
        LLVM_CONFIG["find_package(LLVM 12)"]
        PASS_CONFIG["LLVMPassConfig"]
        COMPILER_RT["compiler-rt subdirectory"]
        POLYTRACKER_LIB["Polytracker library"]
    end
    
    subgraph "Installation Paths"
        BIN_DIR["POLYTRACK_BIN_DIR"]
        LIB_DIR["POLYTRACK_LIB_DIR"]
        PASS_DIR["POLYTRACK_PASS_DIR"]
        RULE_DIR["POLYTRACK_RULE_DIR"]
    end
    
    ROOT_CMAKE --> POLY_CMAKE
    POLY_CMAKE --> SRC_CMAKE
    SRC_CMAKE --> LLVM_CONFIG
    LLVM_CONFIG --> PASS_CONFIG
    SRC_CMAKE --> COMPILER_RT
    SRC_CMAKE --> POLYTRACKER_LIB
    
    POLY_CMAKE --> INSTALL_DIRS
    INSTALL_DIRS --> BIN_DIR
    INSTALL_DIRS --> LIB_DIR
    INSTALL_DIRS --> PASS_DIR
    INSTALL_DIRS --> RULE_DIR
```

Sources: [CMakeLists.txt:1-35](), [polytracker/CMakeLists.txt:1-23](), [polytracker/src/CMakeLists.txt:1-66]()

The build system creates symbolic links for easy access to PolyTracker tools and ensures all components are installed in a consistent directory structure that the Python build commands can locate.

---

# Page: Instrumenting Applications

# Instrumenting Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [examples/Dockerfile-listgen.demo](examples/Dockerfile-listgen.demo)
- [examples/Dockerfile-mupdf.demo](examples/Dockerfile-mupdf.demo)
- [examples/Dockerfile-png.demo](examples/Dockerfile-png.demo)
- [examples/Dockerfile-poppler.demo](examples/Dockerfile-poppler.demo)
- [examples/Dockerfile-qpdf.demo](examples/Dockerfile-qpdf.demo)
- [polytracker/CMakeLists.txt](polytracker/CMakeLists.txt)
- [polytracker/build.py](polytracker/build.py)
- [polytracker/custom_abi/CMakeLists.txt](polytracker/custom_abi/CMakeLists.txt)
- [polytracker/src/passes/pass_plugin.cpp](polytracker/src/passes/pass_plugin.cpp)
- [setup.py](setup.py)
- [tests/test_cf_log.cpp](tests/test_cf_log.cpp)
- [tests/test_cf_log.py](tests/test_cf_log.py)

</details>



This page provides a comprehensive guide for instrumenting applications with PolyTracker to enable taint tracking and program analysis. It covers the complete workflow from building applications with embedded bitcode to generating instrumented binaries ready for analysis.

For information about PolyTracker's command-line interface and available commands, see [Command Line Interface](#4.1). For details about integrating with specific build systems and automation, see [Build System Integration](#4.2).

## Instrumentation Overview

PolyTracker's instrumentation process transforms applications to track data flow and control flow during execution. The process uses LLVM bitcode as an intermediate representation, allowing PolyTracker to insert its analysis passes at the LLVM IR level.

```mermaid
flowchart TD
    SRC["Source Code (.c/.cpp)"] --> GCLANG["gclang/gclang++ Build"]
    GCLANG --> BINARY["Binary with Embedded Bitcode"]
    BINARY --> EXTRACT["extract-bc"]
    EXTRACT --> BC["LLVM Bitcode (.bc)"]
    BC --> OPT["opt-bc (Optimization)"]
    OPT --> OPTBC["Optimized Bitcode (.opt.bc)"]
    OPTBC --> INSTRUMENT["instrument-bc"]
    INSTRUMENT --> INSTBC["Instrumented Bitcode (.instrumented.bc)"]
    INSTBC --> LOWER["lower-bc"]
    LOWER --> FINAL["Instrumented Executable"]
    
    BINARY --> TARGETS["instrument-targets (Combined)"]
    TARGETS --> FINAL
```

**Instrumentation Workflow from Source to Instrumented Binary**

Sources: [polytracker/build.py:140-447](), [Dockerfile:39-41](), [examples/Dockerfile-qpdf.demo:19-27]()

## Core Instrumentation Steps

### 1. Building with Bitcode Embedding

The first step requires building the application using `gclang` and `gclang++` compilers, which embed LLVM bitcode into the resulting binaries. This is handled by the `polytracker build` command.

```mermaid
flowchart LR
    BUILD["polytracker build make"] --> BLIGHT["Blight Journal Recording"]
    BLIGHT --> GCLANG["gclang/gclang++ Compilation"]
    GCLANG --> OUTPUT["Binary + Embedded Bitcode"]
    
    ENV["Environment Setup"] --> BUILD
    FLAGS["Compiler Flags Injection"] --> GCLANG
```

**Build Process with Bitcode Embedding**

The build process configures several environment variables and uses Blight to record build metadata:

- `BLIGHT_WRAPPED_CC=gclang` and `BLIGHT_WRAPPED_CXX=gclang++` specify the wrapped compilers
- `WLLVM_BC_STORE` defines where bitcode files are stored
- `BLIGHT_JOURNAL_PATH` records build commands and artifacts

Sources: [polytracker/build.py:36-82](), [Dockerfile:39-41](), [Dockerfile:133-136]()

### 2. Bitcode Extraction and Processing

Once binaries are built with embedded bitcode, PolyTracker extracts and processes the bitcode through several stages:

```mermaid
flowchart TD
    BINARY["Binary with Embedded Bitcode"] --> GETBC["get-bc Command"]
    GETBC --> RAWBC["Raw Bitcode (.bc)"]
    
    RAWBC --> OPT3["opt -O3 Optimization"]
    OPT3 --> OPTBC["Optimized Bitcode (.opt.bc)"]
    
    OPTBC --> PTPASSES["PolyTracker Passes"]
    PTPASSES --> TAINT["pt-taint Pass"]
    PTPASSES --> FTRACE["pt-ftrace Pass"]  
    PTPASSES --> DFSAN["pt-dfsan Pass"]
    PTPASSES --> RMATTR["pt-rm-fn-attr Pass"]
    
    TAINT --> INSTBC["Instrumented Bitcode"]
    FTRACE --> INSTBC
    DFSAN --> INSTBC
    RMATTR --> INSTBC
    
    INSTBC --> LINK["Linking with PolyTracker Runtime"]
    LINK --> FINAL["Instrumented Executable"]
```

**Bitcode Processing Pipeline**

Sources: [polytracker/build.py:140-229](), [polytracker/src/passes/pass_plugin.cpp:18-47]()

### 3. Pass Configuration and Options

The instrumentation process supports several configuration options that control which analysis capabilities are enabled:

| Pass | Purpose | Command Flag | Environment Variable |
|------|---------|--------------|---------------------|
| `pt-taint` | Taint tracking instrumentation | `--taint` | Required for data flow analysis |
| `pt-ftrace` | Function call tracing | `--ftrace` | Enables function entry/exit logging |
| `pt-dfsan` | DataFlowSanitizer integration | Automatic with `--taint` | Provides taint propagation runtime |
| `pt-tcf` | Tainted control flow logging | `--cflog` | Tracks control flow decisions |

Sources: [polytracker/build.py:196-229](), [polytracker/src/passes/pass_plugin.cpp:24-44]()

## Working with Real Applications

### Example: PDF Processing Tools

The example Dockerfiles demonstrate instrumenting real-world applications. Here's how qpdf is instrumented:

```mermaid
flowchart TD
    QSRC["qpdf Source Code"] --> QBUILD["polytracker build cmake"]
    QBUILD --> QBIN["qpdf Binary"]
    QBIN --> QINST["polytracker instrument-targets"]
    QINST --> QTRACK["qpdf_track (Instrumented)"]
    
    DEPS["libjpeg Dependencies"] --> DEPBUILD["polytracker build make install"]
    DEPBUILD --> QBUILD
    
    IGNORE["--ignore-lists libz"] --> QINST
    FLAGS["--taint --ftrace"] --> QINST
```

**qpdf Instrumentation Example**

The command used is:
```bash
polytracker instrument-targets --taint --ftrace qpdf --ignore-lists libz
```

This instruments the `qpdf` target with both taint tracking and function tracing, while ignoring functions from the `libz` library to reduce noise.

Sources: [examples/Dockerfile-qpdf.demo:19-27](), [examples/Dockerfile-poppler.demo:47-50]()

### Ignore Lists and Library Handling

PolyTracker provides ignore lists to exclude certain functions or libraries from instrumentation. This is crucial for:

- Reducing instrumentation overhead
- Avoiding analysis of uninteresting library code
- Preventing conflicts with certain system libraries

Available ignore lists include:

```mermaid
flowchart LR
    CUSTOM["Custom ABI Lists"] --> LIBZ["libz"]
    CUSTOM --> FREETYPE["freetype"] 
    CUSTOM --> FONTCONFIG["fontconfig"]
    CUSTOM --> SSL["ssl"]
    CUSTOM --> XML2["xml2"]
    CUSTOM --> GMP["gmp"]
    
    DFSAN["dfsan_abilist.txt"] --> RUNTIME["Runtime Exclusions"]
    POLY["polytracker_abilist.txt"] --> CORE["Core PolyTracker Exclusions"]
```

**Available Ignore Lists for Common Libraries**

Sources: [polytracker/custom_abi/CMakeLists.txt:1-10](), [polytracker/build.py:213-224]()

## Advanced Configuration

### Control Flow Logging

For applications requiring detailed control flow analysis, PolyTracker supports tainted control flow logging through the `pt-tcf` pass:

```mermaid
flowchart TD
    SOURCE["Source with Control Flow"] --> PREOPT["Pre-optimization Instrumentation"]
    PREOPT --> TCF["pt-tcf Pass"]
    TCF --> OPT["Optimization"]
    OPT --> NORMAL["Normal Instrumentation Pipeline"]
    NORMAL --> CFLOG["Control Flow Logging Enabled"]
```

**Control Flow Logging Pipeline**

This is enabled using the `--cflog` flag and must be applied before optimization to properly capture control flow decisions.

Sources: [polytracker/build.py:434-436](), [tests/test_cf_log.py:17-29]()

### Runtime Environment Variables

The instrumented applications require specific environment variables to function correctly:

- `POLYDB`: Path to the output TDAG file for trace storage
- `POLYTRACKER_STDIN_SOURCE`: Enable stdin as a taint source
- `POLYTRACKER_LOG_CONTROL_FLOW`: Enable control flow logging
- `DFSAN_OPTIONS="strict_data_dependencies=0"`: Configure DataFlowSanitizer

Sources: [Dockerfile:131](), [tests/test_cf_log.py:24-28]()

## Troubleshooting Common Issues

### Linking Issues

The most common problems during instrumentation involve linking with the correct libraries. PolyTracker requires specific versions of `libc++` and links with several runtime libraries:

- PolyTracker runtime library (`libPolytracker.a`)
- Instrumented `libc++` and `libc++abi`
- DataFlowSanitizer runtime library
- System libraries (`-lm`, `-ltinfo`, `-lstdc++`, `-ldl`)

Sources: [polytracker/build.py:89-99](), [polytracker/build.py:121-137]()

### Build System Compatibility

PolyTracker works best with build systems that support:
- CMake-based builds (as shown in the examples)
- Makefile-based builds
- Any build system that can use custom compilers

For complex build systems, the Blight journal captures the necessary build metadata to recreate linking commands with the instrumented bitcode.

Sources: [examples/Dockerfile-qpdf.demo:23-26](), [examples/Dockerfile-poppler.demo:19-44](), [examples/Dockerfile-mupdf.demo:24-26]()

---

# Page: Analysis Capabilities

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/cache.py](polytracker/cache.py)
- [polytracker/cfg.py](polytracker/cfg.py)
- [polytracker/datalog.py](polytracker/datalog.py)
- [polytracker/diffing.py](polytracker/diffing.py)
- [polytracker/grammars.py](polytracker/grammars.py)
- [polytracker/graphs.py](polytracker/graphs.py)
- [polytracker/parsing.py](polytracker/parsing.py)
- [polytracker/polytracker.py](polytracker/polytracker.py)
- [polytracker/taint_forest.py](polytracker/taint_forest.py)
- [polytracker/tracing.py](polytracker/tracing.py)
- [polytracker/visualizations.py](polytracker/visualizations.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



This document provides a comprehensive overview of PolyTracker's analysis features and capabilities. It covers the core analysis workflow, key data structures, and the types of analysis results that can be generated from instrumented program traces.

For specific implementation details of each analysis type, see: [Grammar Extraction](#5.1), [Taint Forest Analysis](#5.2), [Input/Output Mapping](#5.3), [Cavity Detection](#5.4), and [Visualizations and Reports](#5.5).

## Analysis Workflow Overview

PolyTracker's analysis capabilities operate on TDAG (Taint Directed Acyclic Graph) files produced during instrumented program execution. The analysis pipeline transforms low-level trace data into high-level insights about program behavior and input processing.

**Core Analysis Pipeline**
```mermaid
graph TB
    subgraph "Input Data"
        TDAG["TDAG File"]
        INPUT["Input Files"]
    end
    
    subgraph "Core Data Structures"
        TRACE["ProgramTrace"]
        FUNCTIONS["Function Objects"]
        EVENTS["TraceEvent Objects"]
        TAINTS["Taints Collection"]
    end
    
    subgraph "Analysis Engines"
        GRAMMAR["Grammar Extraction"]
        FOREST["TaintForest Analysis"] 
        PARSING["Parse Tree Generation"]
        DIFF["Trace Diffing"]
        VIZ["Visualizations"]
    end
    
    subgraph "Analysis Results"
        PRODUCTIONS["Grammar Productions"]
        TREES["Parse Trees"]
        GRAPHS["Taint Graphs"]
        MAPPINGS["Input/Output Mappings"]
        REPORTS["Analysis Reports"]
    end
    
    TDAG --> TRACE
    INPUT --> TRACE
    TRACE --> FUNCTIONS
    TRACE --> EVENTS
    TRACE --> TAINTS
    
    FUNCTIONS --> GRAMMAR
    EVENTS --> GRAMMAR
    TAINTS --> FOREST
    TRACE --> PARSING
    TRACE --> DIFF
    TRACE --> VIZ
    
    GRAMMAR --> PRODUCTIONS
    PARSING --> TREES
    FOREST --> GRAPHS
    TAINTS --> MAPPINGS
    DIFF --> REPORTS
    VIZ --> REPORTS
```

Sources: [polytracker/tracing.py:1-1000](), [polytracker/grammars.py:1-100](), [polytracker/taint_forest.py:1-100]()

## Key Data Structures

PolyTracker's analysis capabilities are built around several core data structures that represent different aspects of program execution and taint propagation.

**Core Analysis Data Structures**
```mermaid
graph TB
    subgraph "Trace Representation"
        ProgramTrace["ProgramTrace"]
        Function["Function"]
        BasicBlock["BasicBlock"]
        TraceEvent["TraceEvent"]
    end
    
    subgraph "Taint Analysis"
        Taints["Taints"]
        TaintedRegion["TaintedRegion"]
        ByteOffset["ByteOffset"]
        TaintForest["TaintForest"]
        TaintForestNode["TaintForestNode"]
    end
    
    subgraph "Grammar Analysis"
        Grammar["Grammar"]
        Production["Production"]
        Rule["Rule"]
        Terminal["Terminal"]
    end
    
    subgraph "Parse Trees"
        ParseTree["ParseTree"]
        ImmutableParseTree["ImmutableParseTree"]
        MutableParseTree["MutableParseTree"]
    end
    
    ProgramTrace --> Function
    Function --> BasicBlock
    BasicBlock --> TraceEvent
    TraceEvent --> Taints
    
    Taints --> TaintedRegion
    TaintedRegion --> ByteOffset
    
    TaintForest --> TaintForestNode
    
    Grammar --> Production
    Production --> Rule
    Rule --> Terminal
    
    ParseTree --> ImmutableParseTree
    ImmutableParseTree --> MutableParseTree
    
    ProgramTrace -.-> Grammar
    TraceEvent -.-> TaintForest
    Grammar -.-> ParseTree
```

Sources: [polytracker/tracing.py:371-610](), [polytracker/grammars.py:54-390](), [polytracker/parsing.py:29-181](), [polytracker/taint_forest.py:11-85]()

## Core Analysis Capabilities

### Grammar Extraction

The `Grammar` class in [polytracker/grammars.py:982-1100]() provides the core grammar extraction functionality. The `trace_to_grammar` function analyzes program traces to automatically extract context-free grammars that describe input structure.

Key components:
- `Production`: Represents grammar productions with rules
- `Rule`: Represents individual grammar rules 
- `Terminal`: Represents terminal symbols from input
- `EarleyParser`: Implements Earley parsing algorithm for extracted grammars

The grammar extraction process analyzes function call patterns and taint propagation to infer how input bytes are structured and parsed by the target program.

### Taint Forest Analysis

The `TaintForest` and `TaintForestNode` classes in [polytracker/taint_forest.py:51-85]() provide analysis of taint label propagation through program execution. This reveals how input bytes flow through computations and influence program state.

Key capabilities:
- Track parent-child relationships between taint labels
- Identify canonical vs. derived taint labels
- Generate directed acyclic graphs of taint dependencies
- Export taint forests to GraphViz format

### Input/Output Mapping

The `Taints` and `TaintedRegion` classes in [polytracker/tracing.py:215-370]() enable mapping between input byte ranges and their effects on program execution. This analysis reveals which input bytes influence which parts of program behavior.

Features include:
- Contiguous region identification from individual byte offsets
- Source-aware taint tracking for multiple input files
- Diff operations between different taint sets
- Search capabilities for specific byte sequences

### Parse Tree Generation

The parsing module in [polytracker/parsing.py:255-606]() provides functionality to convert program traces into parse trees that represent the hierarchical structure of input processing.

Key functions:
- `trace_to_tree`: Converts traces to parse trees
- `trace_to_non_generalized_tree`: Generates specialized parse trees with byte range information
- Tree verification and simplification algorithms

## Analysis Result Types

| Analysis Type | Primary Classes | Key Outputs |
|---------------|----------------|-------------|
| Grammar Extraction | `Grammar`, `Production`, `Rule` | Context-free grammars, production rules |
| Taint Forests | `TaintForest`, `TaintForestNode` | Taint dependency graphs, DOT files |
| Parse Trees | `ParseTree`, `NonGeneralizedParseTree` | Hierarchical input structure |
| Input/Output Mapping | `Taints`, `TaintedRegion` | Byte range mappings, provenance info |
| Trace Diffing | `TraceDiff`, `ControlFlowDiff` | Differential analysis reports |
| Visualizations | Image objects | Timeline animations, diff visualizations |

### Datalog Export

The datalog module in [polytracker/datalog.py:179-239]() provides functionality to export extracted grammars in Datalog format for use with logic programming tools and formal analysis frameworks.

### Control Flow Analysis

The CFG module in [polytracker/cfg.py:120-141]() provides control flow graph analysis capabilities, including dominator analysis and function call relationship tracking.

Sources: [polytracker/grammars.py:982-1100](), [polytracker/tracing.py:215-610](), [polytracker/parsing.py:255-606](), [polytracker/taint_forest.py:51-106](), [polytracker/diffing.py:121-459](), [polytracker/visualizations.py:10-70](), [polytracker/datalog.py:179-300](), [polytracker/cfg.py:120-141]()

---

# Page: Grammar Extraction

# Grammar Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/datalog.py](polytracker/datalog.py)
- [polytracker/diffing.py](polytracker/diffing.py)
- [polytracker/grammars.py](polytracker/grammars.py)
- [polytracker/parsing.py](polytracker/parsing.py)
- [polytracker/tracing.py](polytracker/tracing.py)

</details>



Grammar extraction is one of PolyTracker's core analysis capabilities that automatically infers context-free grammars from program execution traces. This system analyzes how instrumented programs consume input data and generates formal grammars that describe the structure of valid inputs.

This page covers the grammar extraction workflow, parse tree generation, and working with extracted grammars. For information about other analysis capabilities, see [Taint Forest Analysis](#5.2) and [Input/Output Mapping](#5.3).

## Overview and Workflow

PolyTracker's grammar extraction process transforms program execution traces into formal context-free grammars by analyzing the sequence of function calls and basic block executions that touched tainted input data.

### Grammar Extraction Workflow

```mermaid
flowchart TD
    ProgramTrace["ProgramTrace"] --> trace_to_grammar["trace_to_grammar()"]
    trace_to_grammar --> Grammar["Grammar"]
    Grammar --> Production1["Production"]
    Grammar --> Production2["Production"]
    Grammar --> ProductionN["Production..."]
    
    Production1 --> Rule1["Rule"]
    Production1 --> Rule2["Rule"]
    Production2 --> Rule3["Rule"]
    
    Rule1 --> Terminal1["Terminal"]
    Rule1 --> NonTerminal1["NonTerminal"]
    Rule2 --> Terminal2["Terminal"]
    
    Grammar --> EarleyParser["EarleyParser"]
    EarleyParser --> Match["Match"]
    Match --> ParseTree["ParseTree"]
    
    Grammar --> DatalogGrammar["DatalogGrammar"]
    DatalogGrammar --> DatalogClause["DatalogClause"]
```

*Sources: [polytracker/grammars.py:982-1075](), [polytracker/datalog.py:179-238]()*

### Core Grammar Components

The grammar extraction system is built around several key classes that represent different aspects of formal grammars:

```mermaid
classDiagram
    class Grammar {
        +productions: Dict[NonTerminal, Production]
        +used_by: Dict[NonTerminal, Set[NonTerminal]]
        +start: Optional[Production]
        +match(sentence) Match
        +load(raw_grammar)
        +remove(production)
    }
    
    class Production {
        +name: str
        +rules: Set[Rule]
        +grammar: Grammar
        +can_produce_terminal: bool
        +add(rule)
        +remove_recursive_rules()
    }
    
    class Rule {
        +sequence: Tuple[Symbol, ...]
        +has_terminals: bool
        +grammar: Grammar
        +combine_terminals()
        +replace_sub_production()
    }
    
    class Terminal {
        +terminal: bytes
        +__add__(other)
        +__str__()
    }
    
    Grammar "1" --> "*" Production : contains
    Production "1" --> "*" Rule : contains  
    Rule "*" --> "*" Terminal : references
    Rule "*" --> "*" Production : references
```

*Sources: [polytracker/grammars.py:54-148](), [polytracker/grammars.py:149-389](), [polytracker/grammars.py:982-1075]()*

## Grammar Extraction Process

### From Trace to Grammar

The main entry point for grammar extraction is the `trace_to_grammar` function, which analyzes a `ProgramTrace` and generates a `Grammar` object:

```mermaid
sequenceDiagram
    participant User
    participant trace_to_grammar
    participant ProgramTrace
    participant Grammar
    participant Production
    participant Rule
    participant Terminal
    
    User->>trace_to_grammar: trace_to_grammar(trace)
    trace_to_grammar->>ProgramTrace: analyze execution flow
    trace_to_grammar->>Grammar: Grammar()
    
    loop For each function call sequence
        trace_to_grammar->>Production: Production(grammar, name)
        trace_to_grammar->>Rule: Rule(grammar, *sequence)
        Rule->>Terminal: Terminal(consumed_bytes)
        trace_to_grammar->>Production: add(rule)
        trace_to_grammar->>Grammar: add production
    end
    
    trace_to_grammar->>Grammar: return grammar
    Grammar->>User: extracted grammar
```

*Sources: [polytracker/grammars.py:982-1075](), [polytracker/tracing.py:1006-1124]()*

### Rule Generation

Grammar rules are created by analyzing the sequence of operations that touched tainted data. The `Rule` class combines adjacent terminals and maintains the relationship between terminals and non-terminals:

```mermaid
flowchart LR
    FunctionCall["Function Call"] --> BasicBlockSequence["Basic Block Sequence"]
    BasicBlockSequence --> TaintedRegions["Tainted Regions"]
    TaintedRegions --> Terminal1["Terminal('data')"]
    TaintedRegions --> Terminal2["Terminal('more')"]
    
    Terminal1 --> CombineTerminals["Rule.combine_terminals()"]
    Terminal2 --> CombineTerminals
    CombineTerminals --> CombinedRule["Rule('datamore')"]
    
    NonTerminalRef["<function_name>"] --> RuleSequence["Rule Sequence"]
    CombinedRule --> RuleSequence
    RuleSequence --> Production["Production"]
```

*Sources: [polytracker/grammars.py:60-84](), [polytracker/grammars.py:355-365]()*

## Parse Tree Generation

### ParseTree Hierarchy

PolyTracker provides several parse tree implementations for different use cases:

```mermaid
classDiagram
    class ParseTree~V~ {
        <<abstract>>
        +value: V
        +children: List[ParseTree]
        +to_dag() DAG
        +preorder_traversal()
        +postorder_traversal()
        +clone()
    }
    
    class ImmutableParseTree~V~ {
        +_children: List[ImmutableParseTree]
        +clone() ImmutableParseTree
    }
    
    class MutableParseTree~V~ {
        +add_child(child)
        +children setter
    }
    
    class NonGeneralizedParseTree {
        +intervals: IntervalTree
        +begin_offset: int
        +end_offset: int
        +matches() bytes
        +verify_bounds()
        +simplify()
    }
    
    ParseTree <|-- ImmutableParseTree
    ImmutableParseTree <|-- MutableParseTree  
    MutableParseTree <|-- NonGeneralizedParseTree
```

*Sources: [polytracker/parsing.py:29-119](), [polytracker/parsing.py:124-165](), [polytracker/parsing.py:170-180](), [polytracker/parsing.py:309-547]()*

### Trace to Parse Tree Conversion

The `trace_to_tree` function converts program traces into parse trees by walking through function invocations and basic block entries:

```mermaid
flowchart TD
    ProgramTrace["ProgramTrace"] --> trace_to_tree["trace_to_tree()"]
    trace_to_tree --> StartNode["ParseTree(Start())"]
    
    StartNode --> EntryPoint["trace.entrypoint"]
    EntryPoint --> FunctionStack["function_stack"]
    
    FunctionStack --> FunctionLoop["For each function"]
    FunctionLoop --> BasicBlockLoop["For each basic block"]
    BasicBlockLoop --> ChildNode["ParseTree(bb)"]
    
    ChildNode --> CheckTaint{"bb.touched_taint?"}
    CheckTaint -->|Yes| AddTerminals["Add Terminal nodes"]
    CheckTaint -->|No| SkipTerminals["Skip terminals"]
    
    AddTerminals --> CheckFunctionCall{"bb.called_function?"}
    CheckFunctionCall -->|Yes| AddSubFunction["Add function to stack"]
    CheckFunctionCall -->|No| NextBasicBlock["Next basic block"]
    
    AddSubFunction --> FunctionStack
    NextBasicBlock --> BasicBlockLoop
    SkipTerminals --> NextBasicBlock
```

*Sources: [polytracker/parsing.py:255-303]()*

## Working with Extracted Grammars

### Grammar Matching and Parsing

The `Grammar` class provides methods for matching input strings against the extracted grammar using an Earley parser:

```mermaid
flowchart TD
    Grammar["Grammar"] --> match["grammar.match(sentence)"]
    match --> EarleyParser["EarleyParser(grammar, sentence)"]
    
    EarleyParser --> ParseStates["Parse States"]
    ParseStates --> Prediction["Prediction"]
    ParseStates --> ScannedTerminal["ScannedTerminal"]  
    ParseStates --> Completion["Completion"]
    ParseStates --> EmptyProduction["EmptyProduction"]
    
    Prediction --> predict["_predict()"]
    ScannedTerminal --> scan["_scan()"]
    Completion --> complete["_complete()"]
    
    EarleyParser --> Match["Match"]
    Match --> ParseTreeResult["parse_tree: ParseTree"]
```

*Sources: [polytracker/grammars.py:681-814](), [polytracker/grammars.py:988-992]()*

### Grammar Simplification

Grammars can be simplified by removing empty productions and optimizing rule structures:

```mermaid
flowchart LR
    RawGrammar["Raw Grammar"] --> RemoveEmpty["Remove empty productions"]
    RemoveEmpty --> CombineTerminals["Combine adjacent terminals"]
    CombineTerminals --> RemoveRecursive["Remove direct recursion"]
    RemoveRecursive --> OptimizeRules["Optimize rule structures"]
    OptimizeRules --> SimplifiedGrammar["Simplified Grammar"]
    
    RemoveEmpty --> Production_can_produce_terminal["Production.can_produce_terminal"]
    RemoveRecursive --> Production_remove_recursive_rules["Production.remove_recursive_rules()"]
```

*Sources: [polytracker/grammars.py:255-261](), [polytracker/grammars.py:263-293]()*

## Advanced Features

### Datalog Grammar Generation

PolyTracker can convert extracted grammars into Datalog format for advanced analysis and querying:

```mermaid
flowchart TD
    Grammar["Grammar"] --> DatalogGrammar["DatalogGrammar(trace)"]
    DatalogGrammar --> ExtractRules["extract_datalog_grammar()"]
    
    ExtractRules --> RuleDecls["DatalogRuleDecl"]
    ExtractRules --> OutputDecls["DatalogOutputDecl"] 
    ExtractRules --> Clauses["DatalogClause"]
    
    RuleDecls --> DeclFormat[".decl production_name(x: number, y: number)"]
    OutputDecls --> OutputFormat[".output production_name"]
    Clauses --> ClauseFormat["Head(a,c) :- Body1(a,b), Body2(b,c)."]
    
    Production["Production"] --> DatalogRule["DatalogRule"]
    Rule["Rule"] --> DatalogRuleList["DatalogRuleList"]
    Terminal["Terminal"] --> DatalogFact["DatalogFact"]
```

*Sources: [polytracker/datalog.py:179-238](), [polytracker/datalog.py:89-176]()*

### Partial Matching

The grammar system supports partial matching to find all possible parse trees that could match a given input prefix:

```mermaid
sequenceDiagram
    participant User
    participant Grammar
    participant Production
    participant PartialMatch
    
    User->>Grammar: find_partial_trees(sentence)
    Grammar->>Production: partial_match(sentence)
    
    loop For each rule
        Production->>Production: process symbols
        Production->>PartialMatch: PartialMatch(tree, remaining_symbols, remaining_bytes)
        PartialMatch->>Production: yield match
    end
    
    Production->>Grammar: return partial matches
    Grammar->>User: Iterator[ParseTree]
```

*Sources: [polytracker/grammars.py:172-253](), [polytracker/grammars.py:994-1001]()*

The grammar extraction system provides a powerful foundation for understanding input structure and can be extended with custom analysis logic for specific file formats or protocols.

---

# Page: Taint Forest Analysis

# Taint Forest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-acropalypse.demo](examples/Dockerfile-acropalypse.demo)
- [polytracker/__init__.py](polytracker/__init__.py)
- [polytracker/cache.py](polytracker/cache.py)
- [polytracker/cfg.py](polytracker/cfg.py)
- [polytracker/graphs.py](polytracker/graphs.py)
- [polytracker/mapping.py](polytracker/mapping.py)
- [polytracker/polytracker.py](polytracker/polytracker.py)
- [polytracker/taint_dag.py](polytracker/taint_dag.py)
- [polytracker/taint_forest.py](polytracker/taint_forest.py)
- [polytracker/visualizations.py](polytracker/visualizations.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



This page covers PolyTracker's taint forest analysis capabilities, which provide a structured way to understand data flow relationships and taint propagation through program execution. For information about extracting context-free grammars from taint data, see [Grammar Extraction](#5.1). For mapping specific input bytes to output bytes, see [Input/Output Mapping](#5.3).

## Overview

The taint forest represents the hierarchical relationships between taint labels in a program trace. Each taint label corresponds to a node in the forest, and the structure shows how complex taint labels are derived from simpler ones through program operations like unions and ranges. This analysis enables understanding of data provenance, identifying which input bytes influence specific program behaviors, and detecting unused input regions.

## Core Concepts

### Forest Structure

A taint forest is a collection of directed acyclic graphs (DAGs) where each node represents a taint label and edges represent derivation relationships. The forest structure captures how taint propagates through program execution:

```mermaid
graph TD
    subgraph "Taint Forest Example"
        src1["Source Node 1<br/>Label: 1000<br/>Input: file.txt:0"]
        src2["Source Node 2<br/>Label: 1001<br/>Input: file.txt:1"]
        src3["Source Node 3<br/>Label: 1002<br/>Input: file.txt:2"]
        
        union1["Union Node<br/>Label: 2000<br/>Parents: 1000,1001"]
        range1["Range Node<br/>Label: 3000<br/>Range: 1001-1002"]
        
        final["Final Union<br/>Label: 4000<br/>Parents: 2000,3000"]
        
        src1 --> union1
        src2 --> union1
        src2 --> range1
        src3 --> range1
        union1 --> final
        range1 --> final
    end
```

Sources: [polytracker/taint_forest.py:51-84](), [polytracker/taint_dag.py:734-815]()

### Node Types

The taint forest uses different node types to represent various taint relationships:

| Node Type | Purpose | Properties |
|-----------|---------|------------|
| `TDSourceNode` | Represents input data | `idx` (file index), `offset` (byte position) |
| `TDUnionNode` | Combines two taint labels | `left`, `right` (parent label IDs) |
| `TDRangeNode` | Represents contiguous label range | `first`, `last` (label boundaries) |
| `TDUntaintedNode` | Represents clean data | No parents, label 0 |

```mermaid
graph LR
    subgraph "Node Type Hierarchy"
        TDNode["TDNode<br/>(Base Class)"]
        TDSourceNode["TDSourceNode<br/>affects_control_flow<br/>idx, offset"]
        TDUnionNode["TDUnionNode<br/>affects_control_flow<br/>left, right"]
        TDRangeNode["TDRangeNode<br/>affects_control_flow<br/>first, last"]
        TDUntaintedNode["TDUntaintedNode<br/>affects_control_flow: false"]
        
        TDNode --> TDSourceNode
        TDNode --> TDUnionNode
        TDNode --> TDRangeNode
        TDNode --> TDUntaintedNode
    end
```

Sources: [polytracker/taint_dag.py:358-404](), [polytracker/taint_dag.py:693-732]()

## Implementation Architecture

### Class Relationships

The taint forest implementation follows an abstract base class pattern with concrete implementations for TDAG files:

```mermaid
graph TB
    subgraph "Abstract Layer"
        TaintForest["TaintForest<br/>(Abstract Base)"]
        TaintForestNode["TaintForestNode<br/>(Abstract Base)"]
    end
    
    subgraph "TDAG Implementation"
        TDTaintForest["TDTaintForest<br/>trace: TDProgramTrace<br/>node_cache: Dict[int, TDTaintForestNode]<br/>synth_label_cnt: int"]
        TDTaintForestNode["TDTaintForestNode<br/>forest: TDTaintForest<br/>parents: Tuple[int,int]"]
    end
    
    subgraph "Supporting Classes"
        TDProgramTrace["TDProgramTrace<br/>tdfile: TDFile<br/>tforest: TDTaintForest"]
        TDFile["TDFile<br/>sections_by_type<br/>raw_nodes: Dict[int,int]"]
    end
    
    TaintForest -.-> TDTaintForest
    TaintForestNode -.-> TDTaintForestNode
    TDTaintForest --> TDTaintForestNode
    TDProgramTrace --> TDTaintForest
    TDTaintForest --> TDProgramTrace
    TDTaintForest --> TDFile
```

Sources: [polytracker/taint_forest.py:51-84](), [polytracker/taint_dag.py:734-815](), [polytracker/taint_dag.py:590-691]()

### Node Creation and Caching

The `TDTaintForest` implements lazy node creation with caching for performance:

```mermaid
graph TD
    subgraph "Node Creation Process"
        request["get_node(label)"]
        cache_check{"Node in cache?"}
        return_cached["Return cached node"]
        create_new["create_node(label)"]
        decode["tdfile.decode_node(label)"]
        
        subgraph "Node Type Creation"
            source_check{"TDSourceNode?"}
            union_check{"TDUnionNode?"}
            range_check{"TDRangeNode?"}
            
            create_source["Create source node<br/>with Input reference"]
            create_union["Create union node<br/>with parent labels"]
            create_range["Unfold range into<br/>union tree with<br/>synthetic labels"]
        end
        
        cache_store["Store in cache"]
        return_new["Return new node"]
        
        request --> cache_check
        cache_check -->|Yes| return_cached
        cache_check -->|No| create_new
        create_new --> decode
        decode --> source_check
        source_check -->|Yes| create_source
        source_check -->|No| union_check
        union_check -->|Yes| create_union
        union_check -->|No| range_check
        range_check -->|Yes| create_range
        
        create_source --> cache_store
        create_union --> cache_store
        create_range --> cache_store
        cache_store --> return_new
    end
```

Sources: [polytracker/taint_dag.py:798-808](), [polytracker/taint_dag.py:756-796]()

## Working with Taint Forests

### Accessing the Forest

Taint forests are accessed through the `ProgramTrace` interface:

```python
# Load trace and access taint forest
trace = TDProgramTrace.load("trace.tdag")
forest = trace.taint_forest

# Get specific nodes
node = forest.get_node(label=1234)
print(f"Node source: {node.source}")
print(f"Affects control flow: {node.affected_control_flow}")
```

### Node Navigation

Navigate the forest structure using parent-child relationships:

```mermaid
graph TD
    subgraph "Node Navigation"
        current["Current Node<br/>label: 4000"]
        
        parent_check{"Has parents?"}
        get_parents["parent_one<br/>parent_two"]
        
        parent1["Parent Node 1<br/>label: 2000"]
        parent2["Parent Node 2<br/>label: 3000"]
        
        is_canonical{"is_canonical()?"}
        source_node["Source Node<br/>No parents"]
        
        current --> parent_check
        parent_check -->|Yes| get_parents
        get_parents --> parent1
        get_parents --> parent2
        parent_check -->|No| is_canonical
        is_canonical -->|True| source_node
    end
```

Sources: [polytracker/taint_forest.py:11-49](), [polytracker/taint_dag.py:693-732]()

### Range Node Expansion

Range nodes are automatically expanded into union trees to maintain binary tree structure:

```mermaid
graph TD
    subgraph "Range Node Expansion"
        range["Range Node<br/>first: 100, last: 103"]
        
        synth1["Synthetic Node<br/>label: -1<br/>parents: (100, 101)"]
        synth2["Synthetic Node<br/>label: -2<br/>parents: (-1, 102)"]
        final["Final Node<br/>original label<br/>parents: (-2, 103)"]
        
        leaf100["Label 100"]
        leaf101["Label 101"] 
        leaf102["Label 102"]
        leaf103["Label 103"]
        
        leaf100 --> synth1
        leaf101 --> synth1
        synth1 --> synth2
        leaf102 --> synth2
        synth2 --> final
        leaf103 --> final
        
        range -.->|"Expands to"| final
    end
```

Sources: [polytracker/taint_dag.py:769-794](), [polytracker/taint_dag.py:751-754]()

## Analysis Capabilities

### Data Provenance Tracking

Use the forest to trace data origins:

```python
def trace_provenance(forest, label):
    """Trace all source inputs contributing to a label"""
    node = forest.get_node(label)
    sources = set()
    
    def collect_sources(n):
        if n.source is not None:
            sources.add((n.source.path, n.offset))
        if n.parent_one:
            collect_sources(n.parent_one)
        if n.parent_two:
            collect_sources(n.parent_two)
    
    collect_sources(node)
    return sources
```

### Control Flow Impact Analysis

Identify nodes that affected program control flow:

```python
def find_control_flow_influences(forest):
    """Find all input bytes that influenced control flow"""
    influences = []
    for node in forest.nodes():
        if node.affected_control_flow and node.source:
            influences.append((node.source.path, node.offset))
    return influences
```

Sources: [polytracker/taint_dag.py:681-690](), [polytracker/mapping.py:113-115]()

## Export and Visualization

### GraphViz Export

Convert the taint forest to a DOT graph for visualization:

```python
# Export forest to GraphViz format
graph = forest.to_graph()
graph.to_dot().save("taint_forest.dot")

# Render to PDF
# dot -Tpdf -o taint_forest.pdf taint_forest.dot
```

### Command Line Interface

Use the CLI to export taint forests:

```bash
# Export taint forest to DOT format
polytracker forest trace.tdag output.dot

# Generate PDF visualization
dot -Tpdf -o forest.pdf output.dot
```

Sources: [polytracker/taint_forest.py:86-105](), [polytracker/taint_forest.py:65-76]()

### Integration with Other Analyses

The taint forest integrates with other PolyTracker analyses:

```mermaid
graph LR
    subgraph "Analysis Integration"
        forest["TaintForest"]
        
        mapping["InputOutputMapping<br/>dfs_walk()"]
        cavities["FileCavities<br/>marker arrays"]
        grammar["Grammar Extraction<br/>parse trees"]
        
        forest --> mapping
        forest --> cavities
        forest --> grammar
        
        mapping_out["Input→Output mappings"]
        cavities_out["Unused input regions"]
        grammar_out["Context-free grammars"]
        
        mapping --> mapping_out
        cavities --> cavities_out
        grammar --> grammar_out
    end
```

Sources: [polytracker/mapping.py:24-52](), [polytracker/mapping.py:79-151]()

---

# Page: Input/Output Mapping

# Input/Output Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-acropalypse.demo](examples/Dockerfile-acropalypse.demo)
- [polytracker/__init__.py](polytracker/__init__.py)
- [polytracker/mapping.py](polytracker/mapping.py)
- [polytracker/taint_dag.py](polytracker/taint_dag.py)

</details>



This page documents PolyTracker's input/output mapping capabilities, which determine precisely which bytes from input files influence which bytes in output files. This analysis is built on top of the taint tracking data collected during program execution and stored in TDAG files.

For information about the underlying taint tracking mechanism, see [Taint Forest Analysis](#5.2). For details about the TDAG file format that stores the execution trace data, see [TDAG File Format](#3.2).

## Purpose and Scope

Input/output mapping provides two primary capabilities:

1. **Byte-level provenance tracking**: Determining which specific input file bytes influenced specific output file bytes during program execution
2. **Cavity detection**: Identifying regions of input files that had no effect on any program outputs

These capabilities are essential for understanding data flow in complex programs, reverse engineering file formats, and identifying unused or redundant portions of input data.

## Core Data Flow

The input/output mapping process operates on the taint tracking data captured during instrumented program execution:

```mermaid
graph TB
    subgraph "Instrumented Execution"
        INPUT["Input Files"]
        PROGRAM["Instrumented Program"]
        OUTPUT["Output Files"]
    end
    
    subgraph "TDAG File Contents"
        SOURCES["TDSourceNode<br/>Input byte taints"]
        UNIONS["TDUnionNode<br/>Taint combinations"]
        RANGES["TDRangeNode<br/>Byte ranges"]
        SINKS["TDSink<br/>Output byte taints"]
    end
    
    subgraph "Analysis Results"
        MAPPING["Input→Output<br/>Byte Mapping"]
        CAVITIES["Input Byte<br/>Cavities"]
    end
    
    INPUT --> PROGRAM
    PROGRAM --> OUTPUT
    PROGRAM --> SOURCES
    SOURCES --> UNIONS
    UNIONS --> RANGES
    RANGES --> SINKS
    
    SOURCES --> MAPPING
    UNIONS --> MAPPING
    RANGES --> MAPPING
    SINKS --> MAPPING
    
    SOURCES --> CAVITIES
    UNIONS --> CAVITIES
    SINKS --> CAVITIES
```

Sources: [polytracker/mapping.py:53-62](), [polytracker/taint_dag.py:366-403]()

## Key Classes and Architecture

The input/output mapping functionality is implemented through several key classes:

```mermaid
graph TB
    subgraph "Core Classes"
        TDFile["TDFile<br/>TDAG file parser"]
        InputOutputMapping["InputOutputMapping<br/>Main analysis class"]
        TDSourceNode["TDSourceNode<br/>Input byte reference"]
        TDUnionNode["TDUnionNode<br/>Taint combination"]
        TDRangeNode["TDRangeNode<br/>Byte range"]
        TDSink["TDSink<br/>Output byte sink"]
    end
    
    subgraph "CLI Commands"
        MapInputsToOutputs["MapInputsToOutputs<br/>mapping command"]
        FileCavities["FileCavities<br/>cavities command"]
    end
    
    subgraph "Type Definitions"
        LabelType["LabelType = int"]
        OffsetType["OffsetType = int"]
        FileOffsetType["FileOffsetType = Tuple[Path, OffsetType]"]
        CavityType["CavityType = Tuple[OffsetType, OffsetType]"]
    end
    
    TDFile --> InputOutputMapping
    InputOutputMapping --> TDSourceNode
    InputOutputMapping --> TDUnionNode
    InputOutputMapping --> TDRangeNode
    InputOutputMapping --> TDSink
    
    MapInputsToOutputs --> InputOutputMapping
    FileCavities --> InputOutputMapping
    
    InputOutputMapping --> FileOffsetType
    FileCavities --> CavityType
```

Sources: [polytracker/mapping.py:14-18](), [polytracker/mapping.py:20-22](), [polytracker/mapping.py:154-164](), [polytracker/mapping.py:190-202]()

## Mapping Algorithm

The `InputOutputMapping.mapping()` method implements the core algorithm for tracing input bytes to output bytes:

### Algorithm Overview

| Phase | Description | Key Operations |
|-------|-------------|----------------|
| **Sink Iteration** | Process each output sink | Iterate through `TDFile.sinks` |
| **Taint Tree Traversal** | Walk taint dependency graph | DFS using `dfs_walk()` method |
| **Source Node Detection** | Identify original input bytes | Find `TDSourceNode` instances |
| **Mapping Construction** | Build input→output relationships | Map `(input_path, input_offset)` to `(output_path, output_offset)` |

### Taint Tree Traversal

The `dfs_walk()` method performs depth-first traversal of the taint dependency tree:

```mermaid
graph TB
    subgraph "DFS Walk Process"
        START["Start with sink label"]
        STACK["Initialize stack"]
        POP["Pop label from stack"]
        DECODE["Decode taint node"]
        
        subgraph "Node Type Handling"
            SOURCE["TDSourceNode<br/>Record source info"]
            UNION["TDUnionNode<br/>Add left & right to stack"]
            RANGE["TDRangeNode<br/>Add range [first, last] to stack"]
        end
        
        YIELD["Yield (label, node)"]
        CHECK["Stack empty?"]
        END["Complete"]
    end
    
    START --> STACK
    STACK --> POP
    POP --> DECODE
    DECODE --> SOURCE
    DECODE --> UNION
    DECODE --> RANGE
    SOURCE --> YIELD
    UNION --> YIELD
    RANGE --> YIELD
    YIELD --> CHECK
    CHECK -->|No| POP
    CHECK -->|Yes| END
```

Sources: [polytracker/mapping.py:24-52]()

### Mapping Data Structure

The mapping result is a dictionary with the following structure:

```python
Dict[FileOffsetType, Set[FileOffsetType]]
# Maps: (input_file_path, input_byte_offset) -> {(output_file_path, output_byte_offset), ...}
```

Sources: [polytracker/mapping.py:53-62]()

## Cavity Detection

Cavity detection identifies input bytes that do not contribute to any program output. The `file_cavities()` method implements a two-phase algorithm:

### Phase 1: Control Flow Marking

```mermaid
graph LR
    subgraph "Control Flow Analysis"
        SOURCES["Iterate input labels"]
        CHECK_CF["Check affects_control_flow"]
        MARK_CF["Mark in marker array"]
        NEXT["Continue to next"]
    end
    
    SOURCES --> CHECK_CF
    CHECK_CF -->|True| MARK_CF
    CHECK_CF -->|False| NEXT
    MARK_CF --> NEXT
    NEXT --> SOURCES
```

### Phase 2: Output Contribution Marking

```mermaid
graph LR
    subgraph "Output Analysis"
        SINKS["Iterate all sinks"]
        WALK["DFS walk taint tree"]
        FIND_SOURCES["Find TDSourceNode instances"]
        MARK_OUTPUT["Mark contributing bytes"]
        NEXT_SINK["Continue to next sink"]
    end
    
    SINKS --> WALK
    WALK --> FIND_SOURCES
    FIND_SOURCES --> MARK_OUTPUT
    MARK_OUTPUT --> NEXT_SINK
    NEXT_SINK --> SINKS
```

### Cavity Range Calculation

The `marker_to_ranges()` method converts the binary marker arrays into contiguous ranges of unused bytes:

| Marker Value | Meaning | Action |
|--------------|---------|---------|
| `0` | Byte not used | Include in cavity |
| `1` | Byte used | End current cavity |

Sources: [polytracker/mapping.py:79-151](), [polytracker/mapping.py:64-77]()

## Command Line Interface

PolyTracker provides two CLI commands for input/output mapping:

### Mapping Command

```bash
polytracker mapping TDAG_FILE
```

The `MapInputsToOutputs` command generates a complete mapping showing which input bytes influence which output bytes.

### Cavities Command

```bash
polytracker cavities TDAG_FILE [--print-bytes]
```

The `FileCavities` command identifies unused input byte ranges. With `--print-bytes`, it displays the actual byte content around cavities for analysis.

Example output format:
```
/path/to/input.dat,42,108
/path/to/input.dat,200,250
```

Sources: [polytracker/mapping.py:154-164](), [polytracker/mapping.py:190-226]()

## Implementation Details

### File Header Management

The mapping system tracks multiple file descriptors that may reference the same physical file:

```python
# File headers stored as: List[Tuple[Path, TDFDHeader]]
self.tdfile.fd_headers[file_index]  # Returns (path, header)
```

### Memory Optimization

The cavity detection algorithm uses several optimizations:

- **Lazy marker allocation**: Marker arrays are only created when needed for files that have source taints
- **Size hints**: Uses file size from headers to pre-allocate marker arrays when possible
- **Duplicate file merging**: Combines markers for the same file opened multiple times

### Taint Node Encoding

The system handles three types of taint nodes during traversal:

| Node Type | Encoding | Traversal Behavior |
|-----------|----------|-------------------|
| `TDSourceNode` | Original input byte | Terminal node - record source info |
| `TDUnionNode` | Combination of two taints | Traverse both left and right children |
| `TDRangeNode` | Contiguous byte range | Expand to individual labels in range |

Sources: [polytracker/mapping.py:90-151](), [polytracker/taint_dag.py:366-403]()

---

# Page: Cavity Detection

# Cavity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_in_docker/file_cavity_detection.py](build_in_docker/file_cavity_detection.py)
- [build_in_docker/mutate_cavities.py](build_in_docker/mutate_cavities.py)
- [build_in_docker/verify_cavities.py](build_in_docker/verify_cavities.py)

</details>



Cavity detection identifies regions of input files that do not influence a program's output. These "cavities" represent bytes that can be modified without changing the program's behavior, making them useful for understanding input sensitivity, creating test cases, and analyzing program behavior.

For information about the underlying taint tracking system that enables cavity detection, see [Taint Forest Analysis](#5.2). For mapping which input bytes influence output bytes more generally, see [Input/Output Mapping](#5.3).

## Overview

Cavity detection in PolyTracker works by running instrumented programs on input files to generate taint tracking data, then analyzing this data to identify input regions that never influence the output. The process combines runtime taint tracking with post-execution analysis to produce precise cavity location information.

```mermaid
graph TB
    subgraph "Input Processing"
        IF["Input File"]
        INST["Instrumented Tool"]
        OF["Output File"]
    end
    
    subgraph "Taint Analysis"
        TDAG["TDAG File"]
        CAVITY_CMD["polytracker cavities"]
        CSV["cavities.csv"]
    end
    
    subgraph "Verification"
        MUT["Mutate Cavities"]
        VERIFY["Verify Output Unchanged"]
        STATS["Verification Statistics"]
    end
    
    IF --> INST
    INST --> OF
    INST --> TDAG
    TDAG --> CAVITY_CMD
    CAVITY_CMD --> CSV
    CSV --> MUT
    IF --> MUT
    MUT --> VERIFY
    VERIFY --> STATS
```

**Cavity Detection Workflow Overview**

Sources: [build_in_docker/file_cavity_detection.py:320-388](), [build_in_docker/verify_cavities.py:33-88]()

## Detection Process

The cavity detection system is built around the `Tool` abstraction which defines how to run instrumented and non-instrumented versions of target applications.

### Tool Architecture

```mermaid
graph TB
    subgraph "Tool Interface"
        TOOL["Tool (ABC)"]
        IMG_INST["image_instrumented()"]
        IMG_NON["image_non_instrumented()"]
        CMD_INST["command_instrumented()"]
        CMD_NON["command_non_instrumented()"]
    end
    
    subgraph "Concrete Tools"
        MUTOOL["MuTool"]
        OPENJPEG["OpenJPEG"]
        LIBJPEG["LibJPEG"]
    end
    
    subgraph "Docker Execution"
        DOCKER["docker run"]
        CONTAINER["Container Environment"]
        TDAG_OUT["TDAG Output"]
    end
    
    TOOL --> MUTOOL
    TOOL --> OPENJPEG
    TOOL --> LIBJPEG
    
    MUTOOL --> IMG_INST
    MUTOOL --> CMD_INST
    IMG_INST --> DOCKER
    CMD_INST --> DOCKER
    DOCKER --> CONTAINER
    CONTAINER --> TDAG_OUT
```

**Tool Architecture for Cavity Detection**

The main cavity detection workflow is implemented in the `file_cavity_detection` function:

| Step | Action | Output |
|------|--------|--------|
| 1 | Run instrumented tool on input file | Output file + TDAG file |
| 2 | Execute `polytracker cavities` on TDAG | Cavity ranges (first, last) |
| 3 | Return CSV format: `filename,cavityfirst,cavitylast` | Cavity database |

Sources: [build_in_docker/file_cavity_detection.py:22-84](), [build_in_docker/file_cavity_detection.py:320-388]()

### Supported Tools

The system includes built-in support for several document and image processing tools:

| Tool Class | Docker Image | Input Format | Output Format | Binary |
|------------|-------------|-------------|---------------|---------|
| `MuTool` | `trailofbits/polytracker-demo-mupdf` | `.pdf` | `.ps` | `mutool_track` |
| `OpenJPEG` | `trailofbits/polytracker-demo-openjpeg` | `.jp2` | `.bmp` | `opj_decompress_track` |
| `LibJPEG` | `trailofbits/polytracker-demo-libjpeg` | `.jpg` | `.bmp` | `djpeg_track` |

Sources: [build_in_docker/file_cavity_detection.py:180-284](), [build_in_docker/file_cavity_detection.py:457-461]()

## Verification System

The verification system validates detected cavities by mutating them and confirming that the program output remains unchanged.

### Verification Workflow

```mermaid
graph TB
    subgraph "Input Preparation"
        ORIG_FILE["Original Input File"]
        CAVITY_DB["cavities.csv"]
        FMI["FileMutatorInfo"]
    end
    
    subgraph "Mutation Process"
        MUTATOR["FileMutator"]
        METHODS["Mutation Methods"]
        MUT_FILE["Mutated File"]
    end
    
    subgraph "Output Comparison"
        ORIG_OUT["Original Output"]
        MUT_OUT["Mutated Output"]
        CHECKSUM["Checksum Comparison"]
    end
    
    ORIG_FILE --> FMI
    CAVITY_DB --> FMI
    FMI --> MUTATOR
    MUTATOR --> METHODS
    METHODS --> MUT_FILE
    
    ORIG_FILE --> ORIG_OUT
    MUT_FILE --> MUT_OUT
    ORIG_OUT --> CHECKSUM
    MUT_OUT --> CHECKSUM
```

**Cavity Verification Process**

The verification process supports two main modes:

1. **All Cavities**: Mutates all detected cavities simultaneously using `verify_cavities`
2. **Single Byte**: Tests individual cavity bytes and samples non-cavity bytes using `verify_in_container`

Sources: [build_in_docker/verify_cavities.py:33-88](), [build_in_docker/verify_cavities.py:101-200]()

### Verification Statistics

The single-byte verification mode produces detailed statistics:

```mermaid
graph LR
    subgraph "Cavity Analysis"
        CAV_COUNT["cavity.count"]
        CAV_EQ["cavity.checksum_eq"]
        CAV_DIFF["cavity.checksum_diff"]
        CAV_NO["cavity.no_output"]
    end
    
    subgraph "Non-Cavity Analysis"
        NON_COUNT["non-cavity.count"]
        NON_EQ["non-cavity.checksum_eq"]
        NON_DIFF["non-cavity.checksum_diff"]
        NON_NO["non-cavity.no_output"]
    end
    
    subgraph "Output"
        STATS_JSON["stats.json"]
    end
    
    CAV_COUNT --> STATS_JSON
    CAV_EQ --> STATS_JSON
    CAV_DIFF --> STATS_JSON
    CAV_NO --> STATS_JSON
    NON_COUNT --> STATS_JSON
    NON_EQ --> STATS_JSON
    NON_DIFF --> STATS_JSON
    NON_NO --> STATS_JSON
```

**Verification Statistics Structure**

Sources: [build_in_docker/verify_cavities.py:142-199]()

## Mutation Methods

The system provides multiple cavity mutation strategies through the `method_mapping` dictionary:

| Method | Function | Description |
|--------|----------|-------------|
| `zero` | `method_zero` | Replace cavity bytes with zeros |
| `rand` | `method_random` | Replace with random bytes |
| `reverse` | `method_reverse` | Reverse the byte order |
| `flip` | `method_flip` | Bit-flip all bytes |

```mermaid
graph TB
    subgraph "Mutation Interface"
        CAVITY_BYTES["Cavity Bytes"]
        METHOD_MAP["method_mapping"]
    end
    
    subgraph "Mutation Functions"
        ZERO["method_zero()"]
        RAND["method_random()"]
        REV["method_reverse()"]
        FLIP["method_flip()"]
    end
    
    subgraph "Output"
        MUTATED["Mutated Bytes"]
    end
    
    CAVITY_BYTES --> METHOD_MAP
    METHOD_MAP --> ZERO
    METHOD_MAP --> RAND
    METHOD_MAP --> REV
    METHOD_MAP --> FLIP
    
    ZERO --> MUTATED
    RAND --> MUTATED
    REV --> MUTATED
    FLIP --> MUTATED
```

**Cavity Mutation Methods**

The `FileMutator` class handles in-memory file manipulation and supports both bulk mutations (via `mutate_cavities`) and single-byte mutations (via `write_mutated`).

Sources: [build_in_docker/mutate_cavities.py:18-46](), [build_in_docker/mutate_cavities.py:110-127]()

## Data Structures

### Cavity Information

The `FileMutatorInfo` class provides the interface for working with cavity data:

- `cavity_offsets`: Set of byte offsets identified as cavities
- `file_size`: Total size of the input file
- `is_cavity(offset)`: Check if a specific offset is a cavity
- `sample_non_cavity_bytes(fraction)`: Sample non-cavity bytes for control testing

### CSV Format

Cavity detection results are stored in CSV format with the structure:
```
filename,cavityfirst,cavitylast
```

Special values indicate error conditions:
- `-1`: Timeout during instrumented execution
- `-2`: Timeout during cavity computation
- `-3`: Error during instrumented execution  
- `-4`: Error during cavity computation

Sources: [build_in_docker/mutate_cavities.py:69-94](), [build_in_docker/file_cavity_detection.py:326-332](), [build_in_docker/file_cavity_detection.py:349-387]()

## Integration with PolyTracker

Cavity detection integrates with the broader PolyTracker system through:

- **TDAG Files**: Uses the same taint tracking data format as other analysis tools
- **CLI Integration**: Accessed via `polytracker cavities` command
- **Docker Infrastructure**: Leverages the same containerized build system
- **Parallel Processing**: Supports concurrent cavity detection across multiple files

The cavity detection capability demonstrates PolyTracker's ability to answer specific questions about program behavior beyond basic taint tracking, providing insights into input file structure and program sensitivity.

Sources: [build_in_docker/file_cavity_detection.py:358-388](), [build_in_docker/file_cavity_detection.py:399-453]()

---

# Page: Visualizations and Reports

# Visualizations and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/cache.py](polytracker/cache.py)
- [polytracker/cfg.py](polytracker/cfg.py)
- [polytracker/graphs.py](polytracker/graphs.py)
- [polytracker/polytracker.py](polytracker/polytracker.py)
- [polytracker/taint_forest.py](polytracker/taint_forest.py)
- [polytracker/visualizations.py](polytracker/visualizations.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



This page covers PolyTracker's capabilities for generating visual representations and reports from program traces. PolyTracker provides several types of visualizations including control flow graphs, taint forest diagrams, file difference visualizations, and temporal animations. These tools help analysts understand program behavior, data flow relationships, and the impact of input modifications on program execution.

For information about the underlying trace data structures that these visualizations are based on, see [TDAG File Format](#3.2). For details about specific analysis capabilities that generate reportable data, see [Taint Forest Analysis](#5.2) and [Input/Output Mapping](#5.3).

## Visualization System Architecture

The visualization system in PolyTracker operates as a layer between the trace analysis components and various output formats. The system transforms structured trace data into visual representations using multiple rendering backends.

### Visualization Pipeline Overview

```mermaid
graph TB
    subgraph "Trace Data Sources"
        TDAG["TDAG Files"]
        TRACE["ProgramTrace"]
        FOREST["TaintForest"]
        CFG_DATA["CFG Data"]
    end
    
    subgraph "Visualization Components"
        VIZ_MOD["visualizations.py"]
        CFG_MOD["cfg.py"]
        FOREST_MOD["taint_forest.py"]
        GRAPHS_MOD["graphs.py"]
    end
    
    subgraph "Graph Data Structures"
        DIGRAPH["DiGraph"]
        DAG["DAG"]
        FUNCTION_INFO["FunctionInfo"]
        TAINT_NODE["TaintForestNode"]
    end
    
    subgraph "Output Formats"
        DOT["GraphViz DOT"]
        IMG["PIL Images"]
        GIF["Animated GIF"]
        PDF["PDF Reports"]
    end
    
    TDAG --> TRACE
    TRACE --> FOREST
    TRACE --> CFG_DATA
    
    TRACE --> VIZ_MOD
    CFG_DATA --> CFG_MOD
    FOREST --> FOREST_MOD
    
    VIZ_MOD --> IMG
    VIZ_MOD --> GIF
    
    CFG_MOD --> FUNCTION_INFO
    FOREST_MOD --> TAINT_NODE
    FUNCTION_INFO --> DIGRAPH
    TAINT_NODE --> DAG
    
    DIGRAPH --> GRAPHS_MOD
    DAG --> GRAPHS_MOD
    
    GRAPHS_MOD --> DOT
    DOT --> PDF
    
    style TDAG fill:#f9f
    style DOT fill:#e1f5fe
    style GRAPHS_MOD fill:#f3e5f5
```

Sources: [polytracker/visualizations.py:1-70](), [polytracker/cfg.py:120-141](), [polytracker/taint_forest.py:65-84](), [polytracker/graphs.py:138-183]()

## Control Flow Graph Visualization

PolyTracker generates control flow graphs (CFGs) that show function call relationships and taint propagation information. The `CFG` class extends the `DiGraph` data structure and includes function-specific taint analysis data.

### CFG Components and Data Flow

```mermaid
graph TB
    subgraph "Function Analysis"
        FUNC_INFO["FunctionInfo"]
        DEMANGLED["demangled_name"]
        TAINT_SOURCES["taint_sources"]
        INPUT_BYTES["input_bytes"]
        CMP_BYTES["cmp_bytes"]
    end
    
    subgraph "CFG Generation"
        CFG_CLASS["CFG"]
        TO_DOT["to_dot()"]
        DIGRAPH_BASE["DiGraph[FunctionInfo]"]
    end
    
    subgraph "GraphViz Output"
        GRAPHVIZ_DOT["graphviz.Digraph"]
        NODE_FILTER["node_filter"]
        LABELER["labeler"]
    end
    
    subgraph "Visualization Features"
        FUNC_LABELS["Function Labels"]
        TAINT_CHUNKS["Tainted Chunks"]
        CALL_GRAPH["Call Relationships"]
    end
    
    FUNC_INFO --> DEMANGLED
    FUNC_INFO --> TAINT_SOURCES
    FUNC_INFO --> INPUT_BYTES
    FUNC_INFO --> CMP_BYTES
    
    FUNC_INFO --> CFG_CLASS
    CFG_CLASS --> DIGRAPH_BASE
    CFG_CLASS --> TO_DOT
    
    TO_DOT --> NODE_FILTER
    TO_DOT --> LABELER
    TO_DOT --> GRAPHVIZ_DOT
    
    DEMANGLED --> FUNC_LABELS
    TAINT_SOURCES --> TAINT_CHUNKS
    CFG_CLASS --> CALL_GRAPH
    
    FUNC_LABELS --> GRAPHVIZ_DOT
    TAINT_CHUNKS --> GRAPHVIZ_DOT
    CALL_GRAPH --> GRAPHVIZ_DOT
```

Sources: [polytracker/cfg.py:21-118](), [polytracker/cfg.py:120-141](), [polytracker/graphs.py:26-183]()

### FunctionInfo Analysis

The `FunctionInfo` class provides detailed analysis of individual functions within the CFG:

| Property | Purpose | Data Type |
|----------|---------|-----------|
| `name` | Function identifier | `str` |
| `demangled_name` | Human-readable function name | `str` |
| `taint_sources` | Input sources that taint this function | `KeysView[str]` |
| `input_bytes` | Byte offsets accessed from each source | `Dict[str, List[int]]` |
| `cmp_bytes` | Byte offsets used in comparisons | `Dict[str, List[int]]` |
| `called_from` | Functions that call this function | `FrozenSet[str]` |

The class includes methods for analyzing tainted data chunks:
- `tainted_chunks()` - Groups consecutive byte offsets into ranges
- `input_chunks()` - Iterates over tainted input byte ranges
- `cmp_chunks()` - Iterates over comparison byte ranges

Sources: [polytracker/cfg.py:21-94]()

## Taint Forest Visualization

Taint forests represent the hierarchical relationships between tainted values during program execution. The visualization system converts these forests into directed acyclic graphs (DAGs) suitable for GraphViz rendering.

### Taint Forest Export Command

PolyTracker provides the `forest` command for exporting taint forests to GraphViz format:

```bash
polytracker forest POLYTRACKER_DB OUTPUT_PATH
```

The `ExportTaintForest` command implementation:

| Component | Function |
|-----------|----------|
| Input | TDAG database file |
| Processing | `TaintForest.to_graph()` conversion |
| Output | GraphViz DOT file |
| Rendering | `dot -Tpdf` command suggestion |

Sources: [polytracker/taint_forest.py:86-105]()

### TaintForest Graph Conversion

The `TaintForest.to_graph()` method creates a NetworkX `DiGraph` from taint forest nodes:

```mermaid
graph TB
    subgraph "Taint Forest Structure"
        FOREST["TaintForest"]
        NODES["TaintForestNode"]
        PARENT_ONE["parent_one"]
        PARENT_TWO["parent_two"]
        LABEL["label"]
        SOURCE["source"]
    end
    
    subgraph "Graph Construction"
        TO_GRAPH["to_graph()"]
        NX_DIGRAPH["nx.DiGraph"]
        ADD_NODE["add_node(label)"]
        ADD_EDGE["add_edge(parent, child)"]
    end
    
    subgraph "DAG Output"
        DAG_CLASS["DAG[TaintForestNode]"]
        DOT_OUTPUT["to_dot()"]
    end
    
    FOREST --> NODES
    NODES --> PARENT_ONE
    NODES --> PARENT_TWO
    NODES --> LABEL
    NODES --> SOURCE
    
    FOREST --> TO_GRAPH
    TO_GRAPH --> NX_DIGRAPH
    TO_GRAPH --> ADD_NODE
    TO_GRAPH --> ADD_EDGE
    
    PARENT_ONE --> ADD_EDGE
    PARENT_TWO --> ADD_EDGE
    LABEL --> ADD_NODE
    
    NX_DIGRAPH --> DAG_CLASS
    DAG_CLASS --> DOT_OUTPUT
```

Sources: [polytracker/taint_forest.py:65-76](), [polytracker/taint_forest.py:11-49]()

## File Difference and Temporal Visualizations

PolyTracker includes specialized visualization functions for comparing files and showing temporal access patterns.

### File Difference Visualization

The `file_diff()` function creates visual comparisons between two sets of data:

| Parameter | Purpose | Type |
|-----------|---------|------|
| `num_bytes` | Total number of bytes to visualize | `int` |
| `in_first` | Function testing membership in first set | `Callable[[int], bool]` |
| `in_second` | Function testing membership in second set | `Callable[[int], bool]` |
| `aspect_ratio` | Image aspect ratio (default: golden ratio) | `float` |

The function generates a PIL `Image` with color-coded pixels:
- **Blue**: Bytes only in first set
- **Red**: Bytes only in second set  
- **Black**: Bytes in neither set
- **White**: Bytes in both sets

Sources: [polytracker/visualizations.py:10-33]()

### Temporal Animation Generation

The `temporal_animation()` function creates animated GIFs showing access patterns over time:

```mermaid
graph LR
    subgraph "Input Parameters"
        OUTPUT_PATH["output_path"]
        TRACE["ProgramTrace"]
        FOR_INPUT["for_input"]
        ASPECT_RATIO["aspect_ratio"]
    end
    
    subgraph "Frame Generation"
        ACCESS_SEQ["access_sequence()"]
        IMAGE_NEW["Image.new()"]
        BRIGHTNESS["ImageEnhance.Brightness"]
        PUT_PIXEL["putpixel()"]
    end
    
    subgraph "Animation Output"
        IMAGES_LIST["List[Image]"]
        SAVE_GIF["save() with append_images"]
        GIF_OUTPUT["Animated GIF"]
    end
    
    TRACE --> ACCESS_SEQ
    FOR_INPUT --> ACCESS_SEQ
    OUTPUT_PATH --> SAVE_GIF
    ASPECT_RATIO --> IMAGE_NEW
    
    ACCESS_SEQ --> IMAGE_NEW
    IMAGE_NEW --> BRIGHTNESS
    BRIGHTNESS --> PUT_PIXEL
    PUT_PIXEL --> IMAGES_LIST
    
    IMAGES_LIST --> SAVE_GIF
    SAVE_GIF --> GIF_OUTPUT
```

Sources: [polytracker/visualizations.py:36-69]()

## Graph Data Structures and Rendering

The underlying graph visualization system is built on NetworkX and provides GraphViz DOT output through the `DiGraph` and `DAG` classes.

### DiGraph to_dot() Method

The `to_dot()` method in the `DiGraph` class provides comprehensive GraphViz output with the following features:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Node filtering | Exclude specific nodes from output | `node_filter` parameter |
| Custom labeling | Override default node labels | `labeler` parameter |
| Root node grouping | Visual grouping of entry points | `rank="same"` attribute |
| Node ordering | Consistent layout within ranks | Invisible edges |

The method creates structured GraphViz output with:
- Root nodes in square shapes with same rank
- Inner nodes with default circular shapes
- Filtered edges based on node filter criteria

Sources: [polytracker/graphs.py:138-183]()

### Graph Analysis Features

The `DiGraph` class provides additional analysis capabilities that support visualization:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `path_length()` | Shortest path between nodes | `Union[int, float]` |
| `depth()` | Distance from root nodes | `Union[int, float]` |
| `ancestors()` | Ordered set of ancestor nodes | `OrderedSet[N]` |
| `descendants()` | Set of descendant nodes | `FrozenSet[N]` |
| `dominator_forest` | Dominator tree analysis | `DAG[N]` |

Sources: [polytracker/graphs.py:33-136]()

## Integration with Analysis Commands

The visualization system integrates with PolyTracker's command-line interface through plugin commands. The `ExportTaintForest` command demonstrates the typical pattern:

1. **Input Validation**: Accepts TDAG database path and output path
2. **Trace Loading**: Uses `PolyTrackerTrace.load()` to access trace data  
3. **Graph Generation**: Calls `taint_forest.to_graph()` for conversion
4. **Output Generation**: Saves GraphViz DOT file with `.save()`
5. **User Guidance**: Provides rendering command suggestions

This pattern can be extended for additional visualization types by creating new command classes that inherit from the `Command` base class and implement the required interface methods.

Sources: [polytracker/taint_forest.py:86-105](), [polytracker/plugins.py:1-10]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-listgen.demo](examples/Dockerfile-listgen.demo)
- [examples/Dockerfile-mupdf.demo](examples/Dockerfile-mupdf.demo)
- [examples/Dockerfile-png.demo](examples/Dockerfile-png.demo)
- [examples/Dockerfile-poppler.demo](examples/Dockerfile-poppler.demo)
- [examples/Dockerfile-qpdf.demo](examples/Dockerfile-qpdf.demo)
- [examples/analysis/ubet/Dockerfile](examples/analysis/ubet/Dockerfile)
- [examples/analysis/ubet/Dockerfile.nitro](examples/analysis/ubet/Dockerfile.nitro)
- [examples/analysis/ubet/Dockerfile.nitro.sanitizers](examples/analysis/ubet/Dockerfile.nitro.sanitizers)
- [examples/analysis/ubet/Dockerfile.polytracker](examples/analysis/ubet/Dockerfile.polytracker)
- [examples/analysis/ubet/README.md](examples/analysis/ubet/README.md)
- [examples/analysis/ubet/compress_tdag.py](examples/analysis/ubet/compress_tdag.py)
- [examples/analysis/ubet/run.sh](examples/analysis/ubet/run.sh)

</details>



This page demonstrates practical applications of PolyTracker across different domains, showing how to instrument real-world applications and perform meaningful analysis. The examples showcase PolyTracker's capabilities for taint tracking, grammar extraction, and program analysis in production software.

For detailed information about the instrumentation process, see [How PolyTracker Works](#3.1). For analysis techniques, see [Analysis Capabilities](#5). For build system integration details, see [Build System Integration](#4.2).

## Overview of Example Categories

PolyTracker includes several categories of examples that demonstrate different use cases:

| Category | Purpose | Key Tools |
|----------|---------|-----------|
| PDF Processing | File format analysis and grammar extraction | qpdf, poppler, mupdf |
| Security Research | Vulnerability detection and variability analysis | Nitro NITF parser |
| Image Processing | Binary format parsing analysis | libpng, image tools |
| General Applications | Template for other file format parsers | Various libraries |

## Example Workflow Architecture

```mermaid
graph TB
    subgraph "Source Applications"
        QPDF["qpdf (PDF processor)"]
        POPPLER["poppler tools (pdftotext, pdftops)"]
        MUPDF["mutool (MuPDF)"]
        NITRO["show_nitf++ (Nitro parser)"]
    end
    
    subgraph "PolyTracker Build Process"
        BUILD["polytracker build"]
        INSTRUMENT["polytracker instrument-targets"]
        FLAGS["--taint --ftrace --cflog"]
    end
    
    subgraph "Instrumented Executables"
        QPDF_TRACK["qpdf_track"]
        MUTOOL_TRACK["mutool_track"]
        NITRO_TRACK["nitro_trackRelease"]
        NITRO_DEBUG["nitro_trackDebug"]
    end
    
    subgraph "Analysis Scripts"
        EVAL_NITRO["eval_nitro.py"]
        COMPRESS["compress_tdag.py"]
        ANALYSIS["Domain-specific analysis"]
    end
    
    subgraph "Output Artifacts"
        TDAG["TDAG files"]
        REPORTS["Analysis reports"]
        GRAMMARS["Extracted grammars"]
    end
    
    QPDF --> BUILD
    POPPLER --> BUILD
    MUPDF --> BUILD
    NITRO --> BUILD
    
    BUILD --> INSTRUMENT
    INSTRUMENT --> FLAGS
    
    FLAGS --> QPDF_TRACK
    FLAGS --> MUTOOL_TRACK
    FLAGS --> NITRO_TRACK
    FLAGS --> NITRO_DEBUG
    
    QPDF_TRACK --> TDAG
    MUTOOL_TRACK --> TDAG
    NITRO_TRACK --> TDAG
    NITRO_DEBUG --> TDAG
    
    TDAG --> EVAL_NITRO
    TDAG --> COMPRESS
    TDAG --> ANALYSIS
    
    EVAL_NITRO --> REPORTS
    ANALYSIS --> GRAMMARS
    
    style TDAG fill:#f9f,stroke:#333,stroke-width:2px
    style BUILD fill:#e1f5fe,stroke:#333,stroke-width:2px
    style INSTRUMENT fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [examples/Dockerfile-qpdf.demo:19-27](), [examples/Dockerfile-poppler.demo:44-50](), [examples/Dockerfile-mupdf.demo:24-26](), [examples/analysis/ubet/Dockerfile.nitro:33-39]()

## PDF Processing Analysis

The PDF processing examples demonstrate PolyTracker's effectiveness for analyzing complex file format parsers. These examples instrument popular PDF processing tools to extract grammars and understand data flow patterns.

### QPDF Instrumentation

The QPDF example shows instrumentation of a complete PDF processing pipeline including JPEG dependency handling:

```mermaid
graph LR
    subgraph "Dependencies"
        JPEG["jpeg-9e library"]
        LIBJPEG["libjpeg-dev removal"]
    end
    
    subgraph "QPDF Build Process"
        CMAKE_CONFIG["cmake configuration"]
        CMAKE_BUILD["cmake build"]
        STATIC_LIBS["static libraries"]
    end
    
    subgraph "PolyTracker Integration"
        PT_BUILD["polytracker build"]
        PT_INSTRUMENT["polytracker instrument-targets"]
        IGNORE_LISTS["--ignore-lists libz"]
    end
    
    subgraph "Output"
        QPDF_INSTRUMENTED["qpdf.instrumented"]
        QPDF_TRACK["qpdf_track"]
    end
    
    JPEG --> PT_BUILD
    LIBJPEG --> PT_BUILD
    PT_BUILD --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> STATIC_LIBS
    STATIC_LIBS --> PT_INSTRUMENT
    PT_INSTRUMENT --> IGNORE_LISTS
    IGNORE_LISTS --> QPDF_INSTRUMENTED
    QPDF_INSTRUMENTED --> QPDF_TRACK
```

Key instrumentation command: `polytracker instrument-targets --taint --ftrace qpdf --ignore-lists libz`

**Sources:** [examples/Dockerfile-qpdf.demo:17-27]()

### Poppler Tools Analysis

The Poppler example demonstrates selective instrumentation of multiple related tools with shared dependencies:

**Configuration highlights:**
- Disables GUI components (`BUILD_GTK_TESTS=OFF`, `BUILD_QT5_TESTS=OFF`)
- Removes external dependencies (`ENABLE_BOOST=OFF`, `WITH_JPEG=OFF`)
- Instruments multiple targets: `pdftotext` and `pdftops`
- Uses ignore lists for system libraries: `--ignore-lists freetype fontconfig`

**Sources:** [examples/Dockerfile-poppler.demo:19-50]()

### MuPDF Integration

MuPDF demonstrates instrumentation of a recursive Git submodule project:

```mermaid
graph TB
    subgraph "Source Preparation"
        GIT_CLONE["git clone --recursive mupdf"]
        SUBMODULE["git submodule update --init"]
        CHECKOUT["git checkout specific commit"]
    end
    
    subgraph "Build Configuration"
        MAKE_CONFIG["make with custom flags"]
        NO_GUI["HAVE_X11=no HAVE_GLUT=no"]
        INSTALL_PREFIX["prefix=/usr/local"]
    end
    
    subgraph "Instrumentation"
        MUTOOL_BUILD["mutool binary"]
        PT_INSTRUMENT["polytracker instrument-targets"]
        MUTOOL_TRACK["mutool_track"]
    end
    
    GIT_CLONE --> SUBMODULE
    SUBMODULE --> CHECKOUT
    CHECKOUT --> MAKE_CONFIG
    MAKE_CONFIG --> NO_GUI
    NO_GUI --> INSTALL_PREFIX
    INSTALL_PREFIX --> MUTOOL_BUILD
    MUTOOL_BUILD --> PT_INSTRUMENT
    PT_INSTRUMENT --> MUTOOL_TRACK
```

**Sources:** [examples/Dockerfile-mupdf.demo:10-26]()

## Security Research Case Study

The UBet analysis represents a comprehensive security research application using PolyTracker to detect variability bugs in the Nitro NITF parser, as described in the LangSec '23 paper "Automatically Detecting Variability Bugs Through Hybrid Control and Data Flow Analysis."

### NITF Format Analysis

NITF (National Imagery Transmission Format) is a complex binary format with multiple incompatible specification versions:

| Specification | NITF Version | Description |
|---------------|--------------|-------------|
| MIL-STD-2500A | NITF 2.0 | Primary NITF 2.0 specification |
| MIL-STD-2500B | NITF 2.0 | Alternative NITF 2.0 mapping |
| MIL-STD-2500C | NITF 2.1 | Latest specification version |

The analysis targets the `show_nitf++` binary from the Nitro parser to understand how different NITF file variations affect parsing behavior.

**Sources:** [examples/analysis/ubet/README.md:16-22]()

### UBet Analysis Pipeline

```mermaid
graph TB
    subgraph "Build Configurations"
        RELEASE["Release build (nitro_Release)"]
        DEBUG["Debug build (nitro_Debug)"]
        INSTRUMENTED_REL["nitro_trackRelease"]
        INSTRUMENTED_DBG["nitro_trackDebug"]
    end
    
    subgraph "Instrumentation Flags"
        TAINT["--taint"]
        FTRACE["--ftrace"] 
        CFLOG["--cflog"]
    end
    
    subgraph "Analysis Tools"
        EVAL_SCRIPT["eval_nitro.py"]
        LOCATE["--locate flag"]
        COMPARE["--compare flag"]
        CFLOG_ANALYSIS["--cflog analysis"]
    end
    
    subgraph "Input Corpus"
        NITF_FILES["148 NITF files"]
        VALID["Valid files"]
        INVALID["Known-invalid files"]
    end
    
    subgraph "Analysis Outputs"
        VARIABILITY["Variability bug detection"]
        CONTROL_FLOW["Control flow analysis"]
        DATA_FLOW["Data flow patterns"]
    end
    
    RELEASE --> INSTRUMENTED_REL
    DEBUG --> INSTRUMENTED_DBG
    
    TAINT --> INSTRUMENTED_REL
    FTRACE --> INSTRUMENTED_REL
    CFLOG --> INSTRUMENTED_REL
    
    TAINT --> INSTRUMENTED_DBG
    FTRACE --> INSTRUMENTED_DBG
    CFLOG --> INSTRUMENTED_DBG
    
    INSTRUMENTED_REL --> EVAL_SCRIPT
    INSTRUMENTED_DBG --> EVAL_SCRIPT
    
    NITF_FILES --> VALID
    NITF_FILES --> INVALID
    VALID --> EVAL_SCRIPT
    INVALID --> EVAL_SCRIPT
    
    EVAL_SCRIPT --> LOCATE
    EVAL_SCRIPT --> COMPARE
    EVAL_SCRIPT --> CFLOG_ANALYSIS
    
    LOCATE --> VARIABILITY
    COMPARE --> CONTROL_FLOW
    CFLOG_ANALYSIS --> DATA_FLOW
```

**Key analysis commands:**
```bash
find nitfdir/ -type f | python3 eval_nitro.py --locate
mkdir output
python3 eval_nitro.py --cflog --compare output/U_2001E.NTF/
```

**Sources:** [examples/analysis/ubet/README.md:25-34](), [examples/analysis/ubet/Dockerfile.nitro:33-58]()

### Development Environment Setup

The UBet example includes multiple Docker configurations for different analysis needs:

| Dockerfile | Purpose | Key Features |
|------------|---------|--------------|
| `Dockerfile.nitro` | PolyTracker analysis | Full instrumentation with taint tracking |
| `Dockerfile.nitro.sanitizers` | Sanitizer comparison | ASan and UBSan for baseline |
| `Dockerfile.polytracker` | Clean environment | Minimal PolyTracker setup |
| `Dockerfile` | Analysis only | Python tools without LLVM environment |

**Sources:** [examples/analysis/ubet/README.md:10-14]()

## Common Instrumentation Patterns

### Build System Integration

All examples follow a consistent pattern using PolyTracker's build system integration:

1. **Source preparation:** Clone or download target application
2. **Dependency handling:** Build static libraries with `polytracker build`
3. **Application build:** Compile main application with `polytracker build`
4. **Instrumentation:** Apply taint tracking with `polytracker instrument-targets`

### Instrumentation Flags

| Flag | Purpose | Usage Pattern |
|------|---------|---------------|
| `--taint` | Enable taint tracking | Used in all examples |
| `--ftrace` | Function tracing | Used for control flow analysis |
| `--cflog` | Control flow logging | Used in UBet for detailed analysis |
| `--ignore-lists` | Skip system libraries | Common for freetype, fontconfig, libz |

### Docker Integration

All examples use multi-stage Docker builds with the base image `trailofbits/polytracker:latest` to ensure consistent environments and reproducible builds.

**Sources:** [examples/Dockerfile-qpdf.demo:26](), [examples/Dockerfile-poppler.demo:47-50](), [examples/Dockerfile-mupdf.demo:25](), [examples/analysis/ubet/Dockerfile.nitro:33-37]()

## Analysis Utilities

### TDAG Compression

The examples include utility scripts for optimizing TDAG file storage:

`compress_tdag.py` provides functionality to compact sparse TDAG files by removing unused space between sections while preserving the section alignment requirements.

Key functions:
- `copy_section()`: Efficiently copies TDAG sections using `os.copy_file_range()`
- `compact_section()`: Recalculates section offsets for dense packing

**Sources:** [examples/analysis/ubet/compress_tdag.py:10-34]()

### Evaluation Scripts

The `eval_nitro.py` script demonstrates domain-specific analysis capabilities:
- File corpus processing with `--locate` flag
- Comparative analysis with `--compare` flag  
- Control flow logging analysis with `--cflog` flag

**Sources:** [examples/analysis/ubet/README.md:31-33]()

---

# Page: PDF Processing Analysis

# PDF Processing Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-daedalus-pdf.demo](examples/Dockerfile-daedalus-pdf.demo)
- [examples/Dockerfile-ffmpeg.demo](examples/Dockerfile-ffmpeg.demo)
- [examples/Dockerfile-file.demo](examples/Dockerfile-file.demo)
- [examples/Dockerfile-jq.demo](examples/Dockerfile-jq.demo)
- [examples/Dockerfile-libjpeg.demo](examples/Dockerfile-libjpeg.demo)
- [examples/Dockerfile-listgen.demo](examples/Dockerfile-listgen.demo)
- [examples/Dockerfile-mupdf.demo](examples/Dockerfile-mupdf.demo)
- [examples/Dockerfile-openjpeg.demo](examples/Dockerfile-openjpeg.demo)
- [examples/Dockerfile-png.demo](examples/Dockerfile-png.demo)
- [examples/Dockerfile-poppler.demo](examples/Dockerfile-poppler.demo)
- [examples/Dockerfile-qpdf.demo](examples/Dockerfile-qpdf.demo)
- [examples/jq.sh](examples/jq.sh)
- [examples/mutool.sh](examples/mutool.sh)

</details>



This page demonstrates how to use PolyTracker to analyze PDF processing tools and libraries. It covers the instrumentation and analysis of popular PDF tools including qpdf, poppler, MuPDF, and experimental parsers like Daedalus. For general information about PolyTracker's analysis capabilities, see [Analysis Capabilities](#5). For details on the underlying taint tracking concepts, see [Core Concepts](#3).

## Overview

PDF processing tools are ideal candidates for PolyTracker analysis because they parse complex file formats with intricate data dependencies. By instrumenting these tools, you can:

- Understand which input bytes influence specific output operations
- Extract grammars that represent the PDF parsing logic
- Identify unused or "cavity" regions in PDF files
- Map data flow from PDF structure elements to rendered output
- Analyze security-relevant parsing behavior

PolyTracker provides pre-built Docker containers for several PDF processing tools, each configured with appropriate instrumentation settings and dependency handling.

## PDF Analysis Ecosystem

The following diagram shows the PDF processing tools available for analysis and their primary use cases:

```mermaid
graph TB
    subgraph "PDF Processing Tools"
        qpdf["qpdf"]
        pdftotext["pdftotext"]
        pdftops["pdftops"] 
        mutool["mutool"]
        parser_test["parser-test"]
    end
    
    subgraph "Tool Origins"
        qpdf_lib["QPDF Library"]
        poppler_lib["Poppler Library"]
        mupdf_lib["MuPDF Library"]
        daedalus_lib["Daedalus Framework"]
    end
    
    subgraph "Use Cases"
        manipulation["PDF Manipulation"]
        text_extract["Text Extraction"]
        rendering["PDF Rendering"]
        conversion["Format Conversion"]
        research["Research Parser"]
    end
    
    qpdf_lib --> qpdf
    poppler_lib --> pdftotext
    poppler_lib --> pdftops
    mupdf_lib --> mutool
    daedalus_lib --> parser_test
    
    qpdf --> manipulation
    pdftotext --> text_extract
    pdftops --> conversion
    mutool --> rendering
    parser_test --> research
    
    style qpdf fill:#e1f5fe
    style pdftotext fill:#f3e5f5
    style pdftops fill:#f3e5f5
    style mutool fill:#e8f5e8
    style parser_test fill:#fff3e0
```

Sources: [examples/Dockerfile-qpdf.demo:1-28](), [examples/Dockerfile-poppler.demo:1-50](), [examples/Dockerfile-mupdf.demo:1-29](), [examples/Dockerfile-daedalus-pdf.demo:1-34]()

## Instrumentation Workflow

The PDF tool instrumentation follows a standardized pattern across all tools. This diagram shows the build and instrumentation process:

```mermaid
graph TB
    subgraph "Source Preparation"
        git_clone["git clone"]
        wget_deps["wget dependencies"]
        source_stage["Multi-stage Docker build"]
    end
    
    subgraph "Build Process"
        polytracker_build["polytracker build"]
        configure["configure/cmake"]
        make_install["make install"]
    end
    
    subgraph "Instrumentation"
        instrument_targets["polytracker instrument-targets"]
        taint_flag["--taint"]
        ftrace_flag["--ftrace"] 
        ignore_lists["--ignore-lists"]
        target_binary["target binary"]
    end
    
    subgraph "Output Artifacts"
        clean_binary["Clean Binary"]
        instrumented_binary["Instrumented Binary"]
        track_suffix["_track suffix"]
    end
    
    git_clone --> source_stage
    wget_deps --> source_stage
    source_stage --> polytracker_build
    
    polytracker_build --> configure
    configure --> make_install
    make_install --> clean_binary
    
    clean_binary --> instrument_targets
    taint_flag --> instrument_targets
    ftrace_flag --> instrument_targets
    ignore_lists --> instrument_targets
    target_binary --> instrument_targets
    
    instrument_targets --> instrumented_binary
    instrumented_binary --> track_suffix
    
    style instrument_targets fill:#f9f
    style instrumented_binary fill:#f9f
```

Sources: [examples/Dockerfile-qpdf.demo:19-27](), [examples/Dockerfile-poppler.demo:19-50](), [examples/Dockerfile-mupdf.demo:24-26]()

## Tool-Specific Configuration

### QPDF Analysis

QPDF is a command-line tool for PDF manipulation and inspection. The instrumentation includes both qpdf itself and its JPEG dependency:

| Component | Version | Build Method | Instrumentation Command |
|-----------|---------|--------------|------------------------|
| qpdf | 11.5 | cmake | `polytracker instrument-targets --taint --ftrace qpdf --ignore-lists libz` |
| jpeg | 9e | configure/make | Static linking via LDFLAGS |

The QPDF container builds both dependencies and the main tool, creating `qpdf_track` as the instrumented binary.

Sources: [examples/Dockerfile-qpdf.demo:6-7](), [examples/Dockerfile-qpdf.demo:18-27]()

### Poppler Analysis  

Poppler provides multiple PDF processing utilities. The container instruments two key tools:

| Tool | Purpose | Instrumentation Command |
|------|---------|------------------------|
| `pdftotext` | Text extraction | `polytracker instrument-targets --taint --ftrace pdftotext --ignore-lists freetype fontconfig` |
| `pdftops` | PostScript conversion | `polytracker instrument-targets --taint --ftrace pdftops --ignore-lists freetype fontconfig` |

The build configuration disables unnecessary features to reduce complexity and focuses on core PDF processing functionality.

Sources: [examples/Dockerfile-poppler.demo:47-50](), [examples/Dockerfile-poppler.demo:19-42]()

### MuPDF Analysis

MuPDF's `mutool` provides comprehensive PDF manipulation capabilities:

```mermaid
graph LR
    subgraph "MuPDF Build"
        git_clone["git clone --recursive"]
        checkout["git checkout specific commit"]
        polytracker_build["polytracker build make"]
        instrument["polytracker instrument-targets"]
    end
    
    subgraph "Configuration"
        no_x11["HAVE_X11=no"]
        no_glut["HAVE_GLUT=no"] 
        release_build["build=release"]
        taint_ftrace["--taint --ftrace"]
    end
    
    subgraph "Output"
        mutool_track["mutool_track"]
        workdir_volume["/workdir volume"]
    end
    
    git_clone --> checkout
    checkout --> polytracker_build
    no_x11 --> polytracker_build
    no_glut --> polytracker_build
    release_build --> polytracker_build
    
    polytracker_build --> instrument
    taint_ftrace --> instrument
    instrument --> mutool_track
    mutool_track --> workdir_volume
```

Sources: [examples/Dockerfile-mupdf.demo:10-26](), [examples/mutool.sh:23]()

### Daedalus PDF Parser

Daedalus represents an experimental approach to PDF parsing using formal specifications:

| Component | Language | Build System | Purpose |
|-----------|----------|--------------|---------|
| Daedalus Core | Haskell | Cabal | Specification framework |
| PDF Parser | C++ | CMake | Generated parser implementation |
| parser-test | C++ | CMake | Test harness for analysis |

The instrumentation targets the `parser-test` binary with ignore lists for mathematical and cryptographic libraries.

Sources: [examples/Dockerfile-daedalus-pdf.demo:28-34]()

## Analysis Execution

### Running PDF Analysis

The execution workflow varies by tool but follows this general pattern:

```mermaid
graph TB
    subgraph "Docker Execution"
        mount_volume["Mount current directory"]
        set_env_vars["Set environment variables"]
        run_container["docker run"]
    end
    
    subgraph "Environment Variables"
        polytrace["POLYTRACE=1"]
        polypath["POLYPATH=input.pdf"]
        polydb["POLYDB=output.db"]
    end
    
    subgraph "Execution Flow"
        instrumented_tool["Instrumented Tool"]
        input_pdf["Input PDF File"]
        tdag_output["TDAG Trace File"]
    end
    
    subgraph "Post-Processing"
        trace_analysis["Trace Analysis"]
        grammar_extraction["Grammar Extraction"]
        visualization["Visualization"]
    end
    
    mount_volume --> run_container
    polytrace --> set_env_vars
    polypath --> set_env_vars  
    polydb --> set_env_vars
    set_env_vars --> run_container
    
    run_container --> instrumented_tool
    input_pdf --> instrumented_tool
    instrumented_tool --> tdag_output
    
    tdag_output --> trace_analysis
    trace_analysis --> grammar_extraction
    trace_analysis --> visualization
```

Sources: [examples/mutool.sh:23](), [examples/jq.sh:24]()

### MuPDF Example Usage

The `mutool.sh` script demonstrates the complete workflow:

```bash
# The script automatically builds containers if needed
./examples/mutool.sh input.pdf

# Internally runs:
docker run --read-only -ti --rm \
  -e POLYTRACE="1" \
  -e POLYPATH="input.pdf" \
  --mount type=bind,source="$(pwd)",target=/workdir \
  trailofbits/polytracker-demo-mupdf:latest \
  /polytracker/the_klondike/mupdf/build/debug/mutool_track draw "input.pdf"
```

This execution:
1. Mounts the current directory to `/workdir` in the container
2. Sets environment variables to enable tracing
3. Runs the instrumented `mutool_track` binary with the `draw` command
4. Generates a TDAG trace file capturing all taint propagation

Sources: [examples/mutool.sh:23]()

## Analysis Outputs and Insights

### Expected Trace Data

PDF processing analysis typically generates rich trace data including:

- **Taint Sources**: Input PDF bytes marked as they enter the parser
- **Function Traces**: Calls to parsing, rendering, and output functions  
- **Control Flow**: Branching decisions based on PDF structure
- **Taint Sinks**: Output operations influenced by specific input bytes

### Common Analysis Patterns

| Analysis Type | PDF Use Case | PolyTracker Feature |
|---------------|--------------|-------------------|
| Grammar Extraction | Understand PDF syntax parsing | [Grammar Extraction](#5.1) |
| Input/Output Mapping | Track text extraction accuracy | [Input/Output Mapping](#5.3) |
| Cavity Detection | Find unused PDF content | [Cavity Detection](#5.4) |
| Control Flow Analysis | Understand parsing logic | [Visualizations and Reports](#5.5) |

### Security Analysis Applications

PDF tools are frequent targets for security research. PolyTracker analysis can help identify:

- Input validation boundaries and bypass opportunities  
- Complex parsing states that may harbor vulnerabilities
- Data flow patterns that indicate potential injection points
- Performance bottlenecks that could enable denial-of-service attacks

Sources: [examples/Dockerfile-qpdf.demo:26](), [examples/Dockerfile-poppler.demo:47-50](), [examples/Dockerfile-mupdf.demo:25]()

---

# Page: Security Research Case Study

# Security Research Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/analysis/ubet/Dockerfile](examples/analysis/ubet/Dockerfile)
- [examples/analysis/ubet/Dockerfile.nitro](examples/analysis/ubet/Dockerfile.nitro)
- [examples/analysis/ubet/Dockerfile.nitro.sanitizers](examples/analysis/ubet/Dockerfile.nitro.sanitizers)
- [examples/analysis/ubet/Dockerfile.polytracker](examples/analysis/ubet/Dockerfile.polytracker)
- [examples/analysis/ubet/README.md](examples/analysis/ubet/README.md)
- [examples/analysis/ubet/compress_tdag.py](examples/analysis/ubet/compress_tdag.py)
- [examples/analysis/ubet/run.sh](examples/analysis/ubet/run.sh)

</details>



This document demonstrates PolyTracker's application to security research through the UBet analysis case study, which targets variability bugs in file format parsers. This example showcases how PolyTracker's taint tracking and control flow analysis capabilities can be used to systematically identify security-relevant implementation differences between program configurations.

For general information about PolyTracker's analysis capabilities, see [Analysis Capabilities](#5). For other application examples, see [PDF Processing Analysis](#6.1) and [Other Applications](#6.3).

## UBet Analysis Overview

The UBet (Undefined Behavior tracker) analysis demonstrates PolyTracker's use in academic security research, specifically for detecting variability bugs in the Nitro NITF parser. This research was published in the LangSec '23 paper "Automatically Detecting Variability Bugs Through Hybrid Control and Data Flow Analysis".

**Variability bugs** occur when different build configurations (e.g., Debug vs Release, different compiler flags) of the same program exhibit different behavior on identical inputs, potentially indicating undefined behavior or implementation-specific issues that could be exploited by attackers.

The analysis targets the **Nitro** parser, which processes NITF (National Imagery Transmission Format) files - a binary image format used for packaging visual data with metadata. Nitro's complexity stems from supporting multiple mutually incompatible versions of the NITF specification.

Sources: [examples/analysis/ubet/README.md:1-44]()

## Target Application: Nitro NITF Parser

The Nitro parser serves as an ideal target for variability bug detection due to its complexity and security-critical nature. The parser handles multiple NITF standard versions defined across different MIL-STD documents:

| Standard | NITF Version | Description |
|----------|--------------|-------------|
| MIL-STD-2500A | NITF 2.0 | Base specification |
| MIL-STD-2500B | NITF 2.0 | Alternative field mappings |
| MIL-STD-2500C | NITF 2.1 | Updated specification |

The analysis focuses on the `show_nitf++` binary, which is Nitro's primary NITF parsing utility. This target was chosen because:

- It processes untrusted binary input files
- It has complex parsing logic with multiple code paths
- It supports multiple incompatible format versions
- It exhibits different behavior between Debug and Release builds

**Analysis corpus**: 148 valid and known-invalid NITF files used to exercise different parser code paths and trigger potential variability bugs.

Sources: [examples/analysis/ubet/README.md:16-23](), [examples/analysis/ubet/Dockerfile.nitro:29-31]()

## Analysis Methodology

### UBet Analysis Workflow

```mermaid
graph TB
    subgraph "Input Corpus"
        NITF_FILES["NITF Test Files<br/>(148 samples)"]
        VALID["Valid NITF Files"]
        INVALID["Known-Invalid Files"]
    end
    
    subgraph "Build Configurations"
        DEBUG_BUILD["Debug Build<br/>nitro_Debug"]
        RELEASE_BUILD["Release Build<br/>nitro_Release"]
        INSTRUMENTED_DEBUG["Instrumented Debug<br/>nitro_trackDebug"]
        INSTRUMENTED_RELEASE["Instrumented Release<br/>nitro_trackRelease"]
    end
    
    subgraph "PolyTracker Analysis"
        TAINT_TRACK["--taint<br/>Taint Tracking"]
        FTRACE["--ftrace<br/>Function Tracing"]
        CFLOG["--cflog<br/>Control Flow Logging"]
    end
    
    subgraph "Data Collection"
        TDAG_DEBUG["Debug TDAG Files"]
        TDAG_RELEASE["Release TDAG Files"]
        TRACE_DATA["Execution Traces"]
    end
    
    subgraph "Comparison Analysis"
        EVAL_SCRIPT["eval_nitro.py"]
        DIFF_ANALYSIS["Behavioral Differences"]
        BUG_DETECTION["Variability Bug Detection"]
    end
    
    NITF_FILES --> VALID
    NITF_FILES --> INVALID
    
    DEBUG_BUILD --> INSTRUMENTED_DEBUG
    RELEASE_BUILD --> INSTRUMENTED_RELEASE
    
    INSTRUMENTED_DEBUG --> TAINT_TRACK
    INSTRUMENTED_DEBUG --> FTRACE
    INSTRUMENTED_DEBUG --> CFLOG
    
    INSTRUMENTED_RELEASE --> TAINT_TRACK
    INSTRUMENTED_RELEASE --> FTRACE
    INSTRUMENTED_RELEASE --> CFLOG
    
    TAINT_TRACK --> TDAG_DEBUG
    FTRACE --> TDAG_DEBUG
    CFLOG --> TDAG_DEBUG
    
    TAINT_TRACK --> TDAG_RELEASE
    FTRACE --> TDAG_RELEASE
    CFLOG --> TDAG_RELEASE
    
    TDAG_DEBUG --> TRACE_DATA
    TDAG_RELEASE --> TRACE_DATA
    TRACE_DATA --> EVAL_SCRIPT
    EVAL_SCRIPT --> DIFF_ANALYSIS
    DIFF_ANALYSIS --> BUG_DETECTION
    
    VALID --> INSTRUMENTED_DEBUG
    VALID --> INSTRUMENTED_RELEASE
    INVALID --> INSTRUMENTED_DEBUG
    INVALID --> INSTRUMENTED_RELEASE
```

The methodology compares execution traces between Debug and Release builds of the same program when processing identical inputs. Differences in taint propagation, function call sequences, or control flow indicate potential variability bugs.

Sources: [examples/analysis/ubet/README.md:24-34](), [examples/analysis/ubet/Dockerfile.nitro:33-58]()

### Docker Environment Architecture

```mermaid
graph TB
    subgraph "Base Images"
        UBUNTU["ubuntu:jammy"]
        POLYTRACKER_BASE["trailofbits/polytracker:latest"]
    end
    
    subgraph "Analysis Environments"
        BASIC_ENV["Dockerfile<br/>Basic Analysis Environment"]
        POLYTRACKER_ENV["Dockerfile.polytracker<br/>Clean PolyTracker Environment"]
        NITRO_ENV["Dockerfile.nitro<br/>Instrumented Nitro Environment"]
        SANITIZER_ENV["Dockerfile.nitro.sanitizers<br/>UBSan/ASan Environment"]
    end
    
    subgraph "Build Targets"
        NITRO_REPO["Nitro Repository<br/>b39ccc4c07e84e6c"]
        DEBUG_TARGET["show_nitf++<br/>Debug Build"]
        RELEASE_TARGET["show_nitf++<br/>Release Build"]
        INSTRUMENTED_TARGETS["Instrumented Binaries<br/>nitro_trackDebug<br/>nitro_trackRelease"]
    end
    
    subgraph "Analysis Scripts"
        RUN_SCRIPT["run.sh"]
        EVAL_SCRIPT["eval_nitro.py"]
        COMPRESS_SCRIPT["compress_tdag.py"]
    end
    
    UBUNTU --> BASIC_ENV
    POLYTRACKER_BASE --> POLYTRACKER_ENV
    POLYTRACKER_BASE --> NITRO_ENV
    UBUNTU --> SANITIZER_ENV
    
    NITRO_ENV --> NITRO_REPO
    SANITIZER_ENV --> NITRO_REPO
    
    NITRO_REPO --> DEBUG_TARGET
    NITRO_REPO --> RELEASE_TARGET
    DEBUG_TARGET --> INSTRUMENTED_TARGETS
    RELEASE_TARGET --> INSTRUMENTED_TARGETS
    
    RUN_SCRIPT --> NITRO_ENV
    RUN_SCRIPT --> SANITIZER_ENV
    EVAL_SCRIPT --> INSTRUMENTED_TARGETS
    COMPRESS_SCRIPT --> INSTRUMENTED_TARGETS
```

The analysis uses multiple Docker environments to isolate different analysis approaches:

- **Basic Environment**: Minimal setup with just PolyTracker Python analysis tools
- **PolyTracker Environment**: Full PolyTracker instrumentation capabilities
- **Nitro Environment**: Complete setup with instrumented Nitro builds
- **Sanitizer Environment**: Compiler-rt sanitizers for comparison baseline

Sources: [examples/analysis/ubet/Dockerfile:1-10](), [examples/analysis/ubet/Dockerfile.nitro:1-65](), [examples/analysis/ubet/Dockerfile.nitro.sanitizers:1-33](), [examples/analysis/ubet/run.sh:1-34]()

## Instrumentation Setup

### Build Configuration

The Nitro instrumentation process creates both Debug and Release builds with identical PolyTracker instrumentation:

```bash
# Release Build
polytracker build cmake ../.. \
    -DCMAKE_C_FLAGS="-w -D_POSIX_C_SOURCE=200809L -DCODA_OSS_NO_is_trivially_copyable" \
    -DCMAKE_CXX_FLAGS="-w -D_POSIX_C_SOURCE=200809L -DCODA_OSS_NO_is_trivially_copyable" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCODA_BUILD_TESTS=OFF \
    -DENABLE_PYTHON=OFF

# Instrumentation
polytracker instrument-targets \
    --taint \
    --ftrace \
    --cflog \
    show_nitf++
```

**Key instrumentation flags**:
- `--taint`: Enable taint tracking for input data flow analysis
- `--ftrace`: Enable function call tracing for execution path analysis  
- `--cflog`: Enable control flow logging for branch behavior analysis

**Build workarounds**: The analysis requires specific compiler flags to work around incompatibilities between Nitro's custom build system (coda-oss) and Clang, including disabling GCC-specific optimizations and Python bindings.

Sources: [examples/analysis/ubet/Dockerfile.nitro:22-58]()

### Instrumentation Data Flow

```mermaid
graph LR
    subgraph "Source Code"
        NITRO_SRC["Nitro C++ Source"]
        CODA_OSS["coda-oss Build System"]
    end
    
    subgraph "PolyTracker Build Process"
        GCLANG["gclang/gclang++<br/>Compiler Frontend"]
        BITCODE["LLVM Bitcode<br/>Generation"]
        PT_PASSES["PolyTracker Passes<br/>Taint + Function + CFLog"]
        INSTRUMENTED["Instrumented Binary<br/>show_nitf++.instrumented"]
    end
    
    subgraph "Runtime Data Collection"
        TAINT_RUNTIME["Taint Propagation<br/>Shadow Memory"]
        FUNCTION_TRACE["Function Call<br/>Sequence Logging"]
        CONTROL_FLOW["Control Flow<br/>Decision Logging"]
        TDAG_OUTPUT["TDAG File<br/>Execution Trace"]
    end
    
    NITRO_SRC --> GCLANG
    CODA_OSS --> GCLANG
    GCLANG --> BITCODE
    BITCODE --> PT_PASSES
    PT_PASSES --> INSTRUMENTED
    
    INSTRUMENTED --> TAINT_RUNTIME
    INSTRUMENTED --> FUNCTION_TRACE
    INSTRUMENTED --> CONTROL_FLOW
    
    TAINT_RUNTIME --> TDAG_OUTPUT
    FUNCTION_TRACE --> TDAG_OUTPUT
    CONTROL_FLOW --> TDAG_OUTPUT
```

The instrumentation captures three complementary data streams that enable comprehensive variability bug detection:

1. **Taint tracking**: Monitors how input bytes influence program state
2. **Function tracing**: Records the sequence of function calls
3. **Control flow logging**: Captures branch decisions and loop iterations

Sources: [examples/analysis/ubet/Dockerfile.nitro:33-39](), [examples/analysis/ubet/Dockerfile.nitro:52-58]()

## Running the Analysis

### Environment Setup

The analysis provides a convenient script for setting up the Docker environment:

```bash
# Build the container and run analysis
./run.sh -b -p "eval_nitro.py --help"

# Or run interactively
./run.sh -b
```

The `run.sh` script handles:
- Building the appropriate Docker image (`ub-container`)
- Mounting the current directory to `/polytracker/the_klondike/nitro/build/ubet`
- Providing access to analysis scripts and NITF test files

Sources: [examples/analysis/ubet/run.sh:10-34]()

### Analysis Execution

The core analysis uses the `eval_nitro.py` script to process NITF files and detect variability bugs:

```bash
# Locate NITF files in the corpus
find nitfdir/ -type f | python3 eval_nitro.py --locate

# Create output directory
mkdir output

# Run comparative analysis with control flow logging
python3 eval_nitro.py --cflog --compare output/U_2001E.NTF/
```

**Analysis workflow**:
1. **File discovery**: Locate NITF test files in the corpus
2. **Instrumented execution**: Run both Debug and Release builds on each file
3. **Trace collection**: Gather TDAG files containing execution traces
4. **Comparative analysis**: Identify behavioral differences between builds
5. **Bug detection**: Flag potential variability bugs based on trace differences

Sources: [examples/analysis/ubet/README.md:31-34]()

### TDAG File Management

The analysis generates large TDAG files that may require compression:

```python
# Compress sparse TDAG files
python3 compress_tdag.py -i input.tdag -o compressed.tdag
```

The `compress_tdag.py` utility optimizes TDAG file storage by:
- Compacting sparse sections
- Aligning section boundaries for efficient access
- Reducing file size while preserving trace data integrity

Sources: [examples/analysis/ubet/compress_tdag.py:36-86]()

## Security Research Applications

### Variability Bug Detection

The UBet analysis demonstrates PolyTracker's capability to detect subtle security issues that traditional testing might miss:

**Bug categories detected**:
- **Undefined behavior**: Different compiler optimizations exposing UB
- **Implementation-specific behavior**: GCC vs Clang differences
- **Configuration-dependent parsing**: Debug vs Release logic differences
- **Memory management inconsistencies**: Different allocation patterns

**Research impact**: This methodology enables systematic discovery of implementation flaws that could be exploited by attackers who can influence build configurations or compiler choices in target environments.

### Comparison with Traditional Methods

| Method | Coverage | Precision | Scalability | Implementation Effort |
|--------|----------|-----------|-------------|----------------------|
| Manual Code Review | Low | High | Poor | High |
| Compiler Sanitizers | Medium | Medium | Good | Medium |
| UBet + PolyTracker | High | High | Good | Medium |
| Fuzzing | High | Low | Excellent | Low |

The UBet approach provides comprehensive coverage of execution paths while maintaining high precision in bug detection, making it particularly valuable for security-critical parsers.

### Broader Applications

This case study methodology can be applied to other security research scenarios:

- **Protocol implementations**: Comparing different versions or configurations
- **Cryptographic libraries**: Detecting timing-dependent behavior
- **File format parsers**: Finding format-specific vulnerabilities
- **Network services**: Identifying configuration-dependent attack surfaces

Sources: [examples/analysis/ubet/README.md:1-44]()

---

# Page: Other Applications

# Other Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-nitro-nitf.demo](examples/Dockerfile-nitro-nitf.demo)
- [mutool-draw](mutool-draw)

</details>



This page demonstrates PolyTracker's versatility across various application domains beyond PDF processing and security research. It covers image processing tools, general file format analyzers, and automation patterns for orchestrating PolyTracker analysis workflows. For PDF-specific analysis examples, see [PDF Processing Analysis](#6.1). For security-focused case studies, see [Security Research Case Study](#6.2).

## Image Processing and Geospatial Analysis

PolyTracker's taint tracking capabilities extend naturally to image processing and geospatial data analysis tools. These applications often process complex binary formats where understanding data flow between input bytes and output rendering is crucial for format reverse engineering and security analysis.

### NITF Image Format Analysis

The National Imagery Transmission Format (NITF) is a complex military/intelligence standard for packaging imagery data. PolyTracker can instrument NITF processing libraries to understand how different parts of NITF files influence image rendering and metadata extraction.

```mermaid
graph TB
    subgraph "NITF Analysis Workflow"
        NITF_FILE["NITF Input File"]
        NITRO_LIB["nitro Library"]
        SHOW_NITF["show_nitf++ Tool"]
        INSTRUMENTED["nitro_track (Instrumented)"]
    end
    
    subgraph "PolyTracker Build Process"
        POLYTRACKER_BUILD["polytracker build cmake"]
        EXTRACT_BC["polytracker extract-bc"]
        INSTRUMENT["polytracker instrument-targets"]
        TDAG_OUTPUT["TDAG Trace Files"]
    end
    
    subgraph "Analysis Outputs"
        IMAGE_RENDER["Rendered Image Output"]
        METADATA["Extracted Metadata"]
        TAINT_FOREST["Taint Forest Analysis"]
        INPUT_MAPPING["Input Byte Mapping"]
    end
    
    NITF_FILE --> NITRO_LIB
    NITRO_LIB --> SHOW_NITF
    SHOW_NITF --> POLYTRACKER_BUILD
    POLYTRACKER_BUILD --> EXTRACT_BC
    EXTRACT_BC --> INSTRUMENT
    INSTRUMENT --> INSTRUMENTED
    
    NITF_FILE --> INSTRUMENTED
    INSTRUMENTED --> TDAG_OUTPUT
    INSTRUMENTED --> IMAGE_RENDER
    INSTRUMENTED --> METADATA
    
    TDAG_OUTPUT --> TAINT_FOREST
    TDAG_OUTPUT --> INPUT_MAPPING
```

The NITF analysis example demonstrates instrumenting the `nitro` library, which provides C++ tools for reading and writing NITF files. The build process uses PolyTracker's CMake integration to instrument the entire library and its dependencies.

**Sources:** [examples/Dockerfile-nitro-nitf.demo:1-27]()

### Build Configuration for Complex Libraries

The NITF example shows how to handle libraries with complex build requirements and dependencies. The instrumentation process requires specific compiler flags to handle the library's platform-specific code:

| Build Parameter | Value | Purpose |
|---|---|---|
| `CMAKE_C_FLAGS` | `-w -D_POSIX_C_SOURCE=200809L -DCODA_OSS_NO_is_trivially_copyable` | Suppress warnings and define POSIX compliance |
| `CMAKE_CXX_FLAGS` | `-w -D_POSIX_C_SOURCE=200809L -DCODA_OSS_NO_is_trivially_copyable` | Handle C++ template compatibility issues |
| `CODA_BUILD_TESTS` | `OFF` | Disable test building to reduce complexity |
| `ENABLE_PYTHON` | `OFF` | Disable Python bindings during instrumentation |

The instrumentation targets both taint tracking (`--taint`) and function tracing (`--ftrace`) to capture comprehensive execution information during NITF processing.

**Sources:** [examples/Dockerfile-nitro-nitf.demo:14-24]()

## Docker-Based Analysis Orchestration

PolyTracker analysis often requires careful orchestration of build processes, instrumentation, and execution. The Docker-based approach provides reproducible environments and simplifies dependency management for complex analysis workflows.

### Automated Analysis Pipeline Pattern

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT_FILE["Input File"]
        METADATA_EXTRACT["File Metadata Extraction"]
        CHECKSUM["SHA256 Checksum"]
    end
    
    subgraph "Docker Orchestration"
        BASE_IMAGE["trailofbits/polytracker"]
        DEMO_IMAGE["Application-Specific Image"]
        CONTAINER_RUN["docker run with constraints"]
        TIMEOUT["timeout command"]
    end
    
    subgraph "Execution Control"
        MEMORY_LIMIT["Memory Limits"]
        TIME_LIMIT["Time Limits"]
        READONLY_FS["Read-only Filesystem"]
        VOLUME_MOUNT["Bind Mount Workdir"]
    end
    
    subgraph "Output Collection"
        EXECUTION_LOGS["Container Logs"]
        TDAG_FILES["TDAG Trace Files"]
        EXIT_STATUS["Exit Code Analysis"]
        TIMING_DATA["Execution Timing"]
    end
    
    INPUT_FILE --> METADATA_EXTRACT
    METADATA_EXTRACT --> CHECKSUM
    INPUT_FILE --> BASE_IMAGE
    BASE_IMAGE --> DEMO_IMAGE
    DEMO_IMAGE --> CONTAINER_RUN
    CONTAINER_RUN --> TIMEOUT
    
    MEMORY_LIMIT --> CONTAINER_RUN
    TIME_LIMIT --> TIMEOUT
    READONLY_FS --> CONTAINER_RUN
    VOLUME_MOUNT --> CONTAINER_RUN
    
    TIMEOUT --> EXECUTION_LOGS
    TIMEOUT --> TDAG_FILES
    TIMEOUT --> EXIT_STATUS
    TIMEOUT --> TIMING_DATA
```

This pattern demonstrates a robust approach to running PolyTracker analysis with proper resource constraints and error handling. The orchestration script manages Docker container lifecycle, resource limits, and output collection.

**Sources:** [mutool-draw:120-165]()

### Resource Management and Monitoring

The orchestration pattern includes comprehensive resource management to handle potentially resource-intensive analysis workloads:

```mermaid
graph TB
    subgraph "Container Configuration"
        DETACHED["Detached Mode (-d)"]
        READONLY["Read-only Filesystem"]
        MEMORY["Memory Limit"]
        TIMEOUT_CMD["timeout Command"]
    end
    
    subgraph "Monitoring and Collection"
        LOGS_FOLLOW["docker logs -f"]
        WAIT_COMPLETION["docker wait"]
        INSPECT_STATE["docker inspect"]
        METADATA_JSON["Execution Metadata"]
    end
    
    subgraph "Cleanup and Recovery"
        CONTAINER_REMOVAL["docker rm -f"]
        SKIP_CLEANUP["--skip-cleanup flag"]
        ERROR_HANDLING["Exception Handling"]
    end
    
    DETACHED --> LOGS_FOLLOW
    READONLY --> MEMORY
    MEMORY --> TIMEOUT_CMD
    TIMEOUT_CMD --> WAIT_COMPLETION
    
    LOGS_FOLLOW --> INSPECT_STATE
    WAIT_COMPLETION --> INSPECT_STATE
    INSPECT_STATE --> METADATA_JSON
    
    METADATA_JSON --> CONTAINER_REMOVAL
    SKIP_CLEANUP --> CONTAINER_REMOVAL
    ERROR_HANDLING --> CONTAINER_REMOVAL
```

The monitoring system captures detailed execution metadata including exit codes, memory usage, timing information, and whether execution was terminated due to resource limits.

**Sources:** [mutool-draw:134-165]()

## File Format Analysis Patterns

PolyTracker's effectiveness across different file formats stems from common patterns in how parsers and processors handle structured binary data. These patterns apply broadly to document formats, media files, archives, and protocol buffers.

### Common Analysis Targets

| Domain | Example Tools | Key Analysis Goals |
|---|---|---|
| Image Processing | `nitro`, `ImageMagick`, `GIMP` | Header parsing, pixel data flow, metadata extraction |
| Document Processing | `libreoffice`, `pandoc`, `latex` | Structure parsing, content extraction, rendering pipeline |
| Archive Processing | `7zip`, `tar`, `zip` | Directory traversal, compression algorithms, metadata handling |
| Media Processing | `ffmpeg`, `gstreamer`, `vlc` | Codec analysis, stream processing, container format parsing |
| Network Protocols | `wireshark`, `tcpdump`, `nmap` | Packet parsing, protocol state machines, field extraction |

### Generic Instrumentation Workflow

```mermaid
graph TB
    subgraph "Preparation Phase"
        TARGET_APP["Target Application"]
        DEPS_ANALYSIS["Dependency Analysis"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "PolyTracker Integration"
        POLYTRACKER_BUILD["polytracker build"]
        BITCODE_EXTRACT["polytracker extract-bc"]
        INSTRUMENTATION["polytracker instrument-targets"]
        BINARY_GENERATION["Instrumented Binary"]
    end
    
    subgraph "Analysis Execution"
        TEST_INPUTS["Test Input Files"]
        TAINT_SOURCES["Taint Source Configuration"]
        EXECUTION["Instrumented Execution"]
        TDAG_COLLECTION["TDAG File Generation"]
    end
    
    subgraph "Post-Processing"
        TRACE_ANALYSIS["Trace Analysis"]
        GRAMMAR_EXTRACTION["Grammar Extraction"]
        VISUALIZATION["Data Flow Visualization"]
        DOCUMENTATION["Analysis Documentation"]
    end
    
    TARGET_APP --> DEPS_ANALYSIS
    DEPS_ANALYSIS --> BUILD_CONFIG
    BUILD_CONFIG --> POLYTRACKER_BUILD
    POLYTRACKER_BUILD --> BITCODE_EXTRACT
    BITCODE_EXTRACT --> INSTRUMENTATION
    INSTRUMENTATION --> BINARY_GENERATION
    
    TEST_INPUTS --> TAINT_SOURCES
    TAINT_SOURCES --> EXECUTION
    BINARY_GENERATION --> EXECUTION
    EXECUTION --> TDAG_COLLECTION
    
    TDAG_COLLECTION --> TRACE_ANALYSIS
    TRACE_ANALYSIS --> GRAMMAR_EXTRACTION
    TRACE_ANALYSIS --> VISUALIZATION
    GRAMMAR_EXTRACTION --> DOCUMENTATION
```

This workflow applies broadly across different application domains, with domain-specific customizations primarily occurring in the preparation phase and post-processing analysis.

**Sources:** [examples/Dockerfile-nitro-nitf.demo:14-26](), [mutool-draw:105-114]()

## Advanced Orchestration Features

Modern PolyTracker analysis workflows benefit from sophisticated orchestration capabilities that handle complex scenarios like long-running analysis, distributed processing, and integration with existing development workflows.

### Error Handling and Recovery

The orchestration system implements comprehensive error handling to manage failures gracefully and provide useful debugging information:

```mermaid
graph TB
    subgraph "Execution Monitoring"
        CONTAINER_START["Container Startup"]
        LOG_STREAMING["Log Streaming"]
        EXIT_MONITORING["Exit Code Monitoring"]
        RESOURCE_MONITORING["Resource Usage Monitoring"]
    end
    
    subgraph "Failure Detection"
        TIMEOUT_DETECTION["Timeout Detection (ExitCode 124)"]
        OOM_DETECTION["Out of Memory (OOMKilled)"]
        CRASH_DETECTION["Application Crash"]
        DOCKER_ERRORS["Docker Runtime Errors"]
    end
    
    subgraph "Recovery Actions"
        LOG_PRESERVATION["Log File Preservation"]
        METADATA_COLLECTION["Execution Metadata Collection"]
        CONTAINER_CLEANUP["Container Cleanup"]
        ERROR_REPORTING["Structured Error Reporting"]
    end
    
    CONTAINER_START --> LOG_STREAMING
    LOG_STREAMING --> EXIT_MONITORING
    EXIT_MONITORING --> RESOURCE_MONITORING
    
    RESOURCE_MONITORING --> TIMEOUT_DETECTION
    RESOURCE_MONITORING --> OOM_DETECTION
    EXIT_MONITORING --> CRASH_DETECTION
    CONTAINER_START --> DOCKER_ERRORS
    
    TIMEOUT_DETECTION --> LOG_PRESERVATION
    OOM_DETECTION --> LOG_PRESERVATION
    CRASH_DETECTION --> METADATA_COLLECTION
    DOCKER_ERRORS --> CONTAINER_CLEANUP
    LOG_PRESERVATION --> ERROR_REPORTING
```

The error handling system provides structured JSON output that includes execution timing, resource usage, and failure classification to support automated analysis and debugging workflows.

**Sources:** [mutool-draw:140-165]()

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/custom_abi/dfsan_abilist.txt](polytracker/custom_abi/dfsan_abilist.txt)
- [polytracker/custom_abi/polytracker_abilist.txt](polytracker/custom_abi/polytracker_abilist.txt)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/include/taintdag/polytracker.h](polytracker/include/taintdag/polytracker.h)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)
- [polytracker/src/taint_sources/taint_sources.cpp](polytracker/src/taint_sources/taint_sources.cpp)
- [polytracker/src/taint_sources/write_taints.cpp](polytracker/src/taint_sources/write_taints.cpp)
- [polytracker/src/taintdag/polytracker.cpp](polytracker/src/taintdag/polytracker.cpp)
- [polytracker/src/taintdag/util.cpp](polytracker/src/taintdag/util.cpp)

</details>



This document provides technical details of PolyTracker's internal architecture for developers and advanced users who need to understand the implementation details, modify the system, or debug instrumentation issues. It covers the C++ instrumentation runtime, TDAG file format internals, and the interaction between LLVM passes and the runtime system.

For information about using PolyTracker's analysis capabilities, see [Analysis Capabilities](#5). For details about the build system and development workflows, see [Development and Testing](#8).

## System Architecture Overview

PolyTracker's architecture consists of three main layers that work together to provide comprehensive taint tracking and program analysis capabilities.

### Core Architecture Components

```mermaid
graph TB
    subgraph "LLVM Instrumentation Layer"
        PASSES["LLVM Passes"]
        DFSAN["DataFlowSanitizer"]
        ABI["ABI Lists"]
        RUNTIME["Runtime Libraries"]
    end
    
    subgraph "Runtime Execution Layer" 
        PTDAG["taintdag::PolyTracker"]
        TSOURCES["Taint Sources"]
        TSINKS["Taint Sinks"]
        FNTRACE["Function Tracing"]
    end
    
    subgraph "Data Persistence Layer"
        SOURCES["Sources Section"]
        LABELS["Labels Section"] 
        SINKS["TaintSink Section"]
        FUNCTIONS["Functions Section"]
        EVENTS["Events Section"]
        STRINGS["StringTable Section"]
    end
    
    PASSES --> PTDAG
    DFSAN --> PTDAG
    ABI --> DFSAN
    RUNTIME --> PTDAG
    
    PTDAG --> TSOURCES
    PTDAG --> TSINKS
    PTDAG --> FNTRACE
    
    TSOURCES --> SOURCES
    TSINKS --> SINKS
    FNTRACE --> FUNCTIONS
    FNTRACE --> EVENTS
    PTDAG --> LABELS
    PTDAG --> STRINGS
    
    style PTDAG fill:#f9f,stroke:#333,stroke-width:3px
    style DFSAN fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/polytracker/main.cpp:1-159](), [polytracker/src/taintdag/polytracker.cpp:1-206](), [polytracker/include/taintdag/polytracker.h:1-109]()

### Instrumentation and Runtime Integration

The instrumentation system operates through a coordinated interaction between LLVM passes, DFSan, and the PolyTracker runtime. The following diagram shows the key function call relationships:

```mermaid
graph TB
    subgraph "Instrumentation Entry Points"
        MAIN["__taint_start()"]
        UNION["__polytracker_union_table()"]
        ENTRY["__polytracker_log_func_entry()"]
        EXIT["__polytracker_log_func_exit()"]
        BRANCH["__polytracker_log_conditional_branch()"]
    end
    
    subgraph "Runtime Core Functions"
        TSTART["taint_start()"]
        PTINIT["PolyTracker constructor"]
        ULABELS["union_labels()"]
        FENTRY["function_entry()"]
        FEXIT["function_exit()"]
        AFFECTS["affects_control_flow()"]
    end
    
    subgraph "TDAG File Operations"
        LABELS_SEC["Labels::union_taint()"]
        FUNCTIONS_SEC["Functions::add_mapping()"]
        EVENTS_SEC["Events::log_fn_event()"]
        SOURCES_SEC["Sources::add_source()"]
    end
    
    MAIN --> TSTART
    UNION --> ULABELS
    ENTRY --> FENTRY
    EXIT --> FEXIT
    BRANCH --> AFFECTS
    
    TSTART --> PTINIT
    ULABELS --> LABELS_SEC
    FENTRY --> FUNCTIONS_SEC
    FENTRY --> EVENTS_SEC
    FEXIT --> EVENTS_SEC
    AFFECTS --> LABELS_SEC
    
    style PTINIT fill:#f9f,stroke:#333,stroke-width:3px
    style TSTART fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/polytracker/polytracker.cpp:24-102](), [polytracker/src/polytracker/main.cpp:150-159](), [polytracker/src/taintdag/polytracker.cpp:25-204]()

## Runtime Initialization and Configuration

The PolyTracker runtime system initializes through a carefully orchestrated sequence that sets up taint tracking, file monitoring, and TDAG file generation.

### Initialization Sequence

| Phase | Function | Purpose | Configuration Source |
|-------|----------|---------|---------------------|
| 1 | `polytracker_get_settings()` | Parse environment variables | Environment variables |
| 2 | `taintdag::PolyTracker` constructor | Initialize TDAG file | `POLYDB` or default |
| 3 | `sink_streams()` | Set up stdout/stderr sinks | `POLYTRACKER_STDOUT_SINK`, `POLYTRACKER_STDERR_SINK` |
| 4 | `stdin_source()` | Set up stdin source | `POLYTRACKER_STDIN_SOURCE` |
| 5 | `atexit(polytracker_end)` | Register cleanup handler | Automatic |

**Key Configuration Variables:**

- `POLYDB`: Output TDAG file path (default: "polytracker.tdag")
- `POLYTRACKER_STDOUT_SINK`: Enable stdout as taint sink ("1" to enable)
- `POLYTRACKER_STDERR_SINK`: Enable stderr as taint sink ("1" to enable) 
- `POLYTRACKER_STDIN_SOURCE`: Enable stdin as taint source ("1" to enable)
- `POLYTRACKER_TAINT_ARGV`: Enable command-line arguments as taint source ("1" to enable)

**Sources:** [polytracker/src/polytracker/main.cpp:58-96](), [polytracker/src/polytracker/main.cpp:132-148]()

## Taint Tracking Architecture

The taint tracking system operates through DFSan integration with custom label management and source/sink tracking.

### Taint Source and Sink Flow

```mermaid
graph LR
    subgraph "Taint Sources"
        FILES["File I/O"]
        SOCKETS["Network Sockets"] 
        ARGV["Command Args"]
        STDIN["Standard Input"]
    end
    
    subgraph "DFSan Integration"
        LABELS["dfsan_label"]
        SHADOW["Shadow Memory"]
        CUSTOM["Custom Functions"]
    end
    
    subgraph "PolyTracker Runtime"
        SOURCE_TAINT["source_taint()"]
        UNION_LABELS["union_labels()"]
        TAINT_SINK["taint_sink()"]
        CREATE_SOURCE["create_source_taint()"]
    end
    
    subgraph "TDAG Storage"
        SOURCES_TBL["Sources Table"]
        LABELS_TBL["Labels Table"]
        SINKS_TBL["TaintSink Table"]
        SOURCE_IDX["SourceLabelIndex"]
    end
    
    FILES --> SOURCE_TAINT
    SOCKETS --> SOURCE_TAINT
    ARGV --> CREATE_SOURCE
    STDIN --> SOURCE_TAINT
    
    SOURCE_TAINT --> LABELS
    UNION_LABELS --> LABELS
    LABELS --> SHADOW
    CUSTOM --> TAINT_SINK
    
    SOURCE_TAINT --> SOURCES_TBL
    UNION_LABELS --> LABELS_TBL
    TAINT_SINK --> SINKS_TBL
    CREATE_SOURCE --> SOURCE_IDX
    
    style SOURCE_TAINT fill:#f9f,stroke:#333,stroke-width:2px
    style UNION_LABELS fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/taint_sources/taint_sources.cpp:78-154](), [polytracker/src/taintdag/polytracker.cpp:76-108](), [polytracker/src/taint_sources/write_taints.cpp:35-40]()

### Custom Function Wrappers

PolyTracker uses an extensive ABI list system to intercept and instrument key system functions. The custom function wrappers are categorized as follows:

| Wrapper Type | Purpose | Example Functions |
|-------------|---------|------------------|
| `custom` | Taint propagation or special handling | `read`, `write`, `fread`, `memcpy` |
| `uninstrumented` | Skip instrumentation | `malloc`, `free`, `printf` |
| `discard` | Zero taint labels | `getpid`, `time`, `rand` |
| `functional` | Preserve taint relationships | `strlen`, `strcmp`, `isalpha` |

**Key Custom Wrapper Implementations:**

- **File I/O**: `__dfsw_read()`, `__dfsw_fread()`, `__dfsw_write()`, `__dfsw_fwrite()`
- **Memory Management**: `__dfsw_mmap()`, `__dfsw_munmap()`
- **Network I/O**: `__dfsw_recv()`, `__dfsw_send()`, `__dfsw_accept()`

**Sources:** [polytracker/custom_abi/polytracker_abilist.txt:1-918](), [polytracker/src/taint_sources/taint_sources.cpp:159-520](), [polytracker/src/taint_sources/write_taints.cpp:60-108]()

## TDAG File Structure and Generation

The TDAG (Taint Directed Acyclic Graph) file serves as the central data artifact that bridges runtime execution with analysis tools.

### TDAG File Layout

```mermaid
graph TB
    subgraph "OutputFile Template Structure"
        HEADER["File Header"]
        SOURCES_SEC["Sources Section"]
        LABELS_SEC["Labels Section"] 
        STRINGS_SEC["StringTable Section"]
        SINKS_SEC["TaintSink Section"]
        BITMAP_SEC["SourceLabelIndex Section"]
        FUNCTIONS_SEC["Functions Section"]
        EVENTS_SEC["Events Section"]
        CFLOW_SEC["ControlFlowLog Section"]
    end
    
    subgraph "Runtime Data Flow"
        OPEN["open_file()"]
        STAINT["source_taint()"]
        UNION["union_labels()"]
        TSINK["taint_sink()"]
        FENTRY["function_entry()"]
        FEXIT["function_exit()"]
    end
    
    OPEN --> SOURCES_SEC
    STAINT --> LABELS_SEC
    STAINT --> BITMAP_SEC
    UNION --> LABELS_SEC
    TSINK --> SINKS_SEC
    FENTRY --> FUNCTIONS_SEC
    FENTRY --> EVENTS_SEC
    FEXIT --> EVENTS_SEC
    
    style LABELS_SEC fill:#f9f,stroke:#333,stroke-width:2px
    style SOURCES_SEC fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**ConcreteOutputFile Type Definition:**
```cpp
using ConcreteOutputFile = OutputFile<Sources, Labels, StringTable, TaintSink,
                                    SourceLabelIndexSection, Functions, Events, ControlFlowLog>;
```

**Sources:** [polytracker/include/taintdag/polytracker.h:96-99](), [polytracker/src/taintdag/polytracker.cpp:22-153]()

## Function and Control Flow Tracking

PolyTracker provides dual mechanisms for tracking function execution and control flow events:

### Function Tracking Systems

| System | Entry Point | Storage | Purpose |
|--------|-------------|---------|---------|
| Function Events | `__polytracker_log_func_entry()` | `Functions` + `Events` sections | Function call tracing |
| Control Flow | `__polytracker_enter_function()` | `ControlFlowLog` section | Tainted control flow analysis |

**Function Entry/Exit Workflow:**
1. `__polytracker_log_func_entry()` → `function_entry()` → `Functions::add_mapping()` + `Events::log_fn_event()`
2. `__polytracker_log_func_exit()` → `function_exit()` → `Events::log_fn_event()`

**Control Flow Workflow:**
1. `__polytracker_enter_function()` → `enter_function()` → `ControlFlowLog::enter_function()`
2. `__polytracker_log_conditional_branch()` → `affects_control_flow()` → `Labels::affects_control_flow()`

**Sources:** [polytracker/src/polytracker/polytracker.cpp:24-38](), [polytracker/src/taintdag/polytracker.cpp:174-204](), [polytracker/src/polytracker/polytracker.cpp:90-102]()

## Error Handling and Resource Management

PolyTracker implements robust error handling and resource cleanup mechanisms:

### Resource Cleanup Strategy

- **Automatic cleanup**: `atexit(polytracker_end)` ensures TDAG file finalization
- **Explicit destruction**: `get_polytracker_tdag().~PolyTracker()` flushes data to disk
- **File descriptor tracking**: `open_file()` and `close_file()` maintain fd-to-source mappings
- **Stream offset management**: Separate read/write offset tracking for stream-based sources

**Critical Error Paths:**
- `__assert_fail()` wrapper calls `polytracker_end()` before assertion failure
- Shadow memory management through `dfsan_set_label()` and `dfsan_read_label()`
- Offset overflow detection in `Offset::from_off_t()` with `max_source_offset` validation

**Sources:** [polytracker/src/polytracker/main.cpp:98-107](), [polytracker/src/taint_sources/taint_sources.cpp:402-410](), [polytracker/src/taintdag/util.cpp:70-82]()

For detailed information about the LLVM instrumentation passes, see [LLVM Instrumentation System](#7.1). For runtime taint tracking implementation details, see [Runtime Taint Tracking](#7.2). For analysis framework internals, see [Analysis Framework Internals](#7.3).

---

# Page: LLVM Instrumentation System

# LLVM Instrumentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/include/polytracker/passes/DataFlowSanitizer.h](polytracker/include/polytracker/passes/DataFlowSanitizer.h)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/src/passes/CMakeLists.txt](polytracker/src/passes/CMakeLists.txt)
- [polytracker/src/passes/DataFlowSanitizer.cpp](polytracker/src/passes/DataFlowSanitizer.cpp)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)

</details>



This document covers PolyTracker's LLVM-based instrumentation system that transforms programs to enable dynamic taint tracking. The system operates at the LLVM IR level, using custom LLVM passes to instrument memory operations, function calls, and control flow. For information about the runtime taint tracking that this instrumentation enables, see [Runtime Taint Tracking](#7.2). For details about the Python analysis tools that process the collected data, see [Analysis Framework Internals](#7.3).

## Architecture Overview

PolyTracker's LLVM instrumentation system builds upon LLVM's DataFlowSanitizer (DFSan) framework, extending it with additional capabilities for comprehensive program analysis. The system instruments programs at compile time to insert runtime tracking code that monitors data flow and control flow during execution.

```mermaid
graph TB
    subgraph "LLVM Pass Pipeline"
        IR["LLVM IR Input"] --> DFS["DataFlowSanitizerPass"]
        DFS --> TT["TaintTrackingPass"]
        TT --> FT["FunctionTracingPass"]
        FT --> TCF["TaintedControlFlowPass"]
        TCF --> RFA["RemoveFnAttrPass"]
        RFA --> OUT["Instrumented IR"]
    end
    
    subgraph "Shadow Memory Layout"
        APP["Application Memory<br/>0x700000008000"]
        UNION["Union Table<br/>0x300000000000"] 
        ORIGIN["Origin Memory<br/>0x200000008000"]
        SHADOW["Shadow Memory<br/>0x100000008000"]
    end
    
    subgraph "Runtime Callbacks"
        UNION_FN["__polytracker_union_table"]
        BRANCH_FN["__polytracker_log_conditional_branch"]
        FUNC_ENTRY["__polytracker_log_func_entry"]
        FUNC_EXIT["__polytracker_log_func_exit"]
    end
    
    OUT --> SHADOW
    OUT --> UNION_FN
    OUT --> BRANCH_FN
    OUT --> FUNC_ENTRY
    OUT --> FUNC_EXIT
```

**DataFlowSanitizer Memory Layout**

Sources: [polytracker/src/passes/DataFlowSanitizer.cpp:20-78](), [polytracker/src/passes/CMakeLists.txt:7-17]()

## Core LLVM Passes

The instrumentation system consists of several LLVM passes that work together to transform programs for taint tracking:

| Pass | File | Purpose |
|------|------|---------|
| `DataFlowSanitizerPass` | DataFlowSanitizer.cpp | Core taint propagation instrumentation |
| `TaintTrackingPass` | taint_tracking.cpp | Additional taint tracking logic |
| `FunctionTracingPass` | function_tracing.cpp | Function entry/exit instrumentation |
| `TaintedControlFlowPass` | tainted_control_flow.cpp | Control flow dependency tracking |
| `RemoveFnAttrPass` | remove_fn_attr.cpp | Function attribute cleanup |

### DataFlowSanitizer Pass

The `DataFlowSanitizerPass` is the foundation of PolyTracker's instrumentation system. It extends LLVM's DataFlowSanitizer with PolyTracker-specific functionality.

```mermaid
graph TB
    subgraph "DataFlowSanitizerPass"
        INIT["DataFlowSanitizer::init()"]
        VISIT["DFSanVisitor::visit()"]
        SHADOW["Shadow Value Management"]
        ORIGIN["Origin Tracking"]
    end
    
    subgraph "Instrumentation Types"
        LOAD["Load Instructions<br/>visitLoadInst()"]
        STORE["Store Instructions<br/>visitStoreInst()"]
        CALL["Function Calls<br/>visitCallBase()"]
        BRANCH["Conditional Branches<br/>visitCmpInst()"]
        ARITH["Arithmetic Operations<br/>visitBinaryOperator()"]
    end
    
    subgraph "Shadow Memory Operations"
        GET_SHADOW["getShadowAddress()"]
        COMBINE["combineShadows()"]
        UNION["DFSanUnionFn"]
    end
    
    INIT --> VISIT
    VISIT --> LOAD
    VISIT --> STORE
    VISIT --> CALL
    VISIT --> BRANCH
    VISIT --> ARITH
    
    LOAD --> GET_SHADOW
    STORE --> GET_SHADOW
    ARITH --> COMBINE
    COMBINE --> UNION
```

**DataFlowSanitizer Pass Architecture**

The pass implements several key instrumentation strategies:

- **Shadow Memory Management**: Each application memory location has corresponding shadow memory storing taint labels
- **Label Propagation**: Arithmetic and logical operations propagate taint from operands to results
- **Function Call Handling**: Taint information flows through function boundaries via ABI-specific mechanisms
- **Control Flow Tracking**: Conditional branches based on tainted data are logged

Sources: [polytracker/src/passes/DataFlowSanitizer.cpp:378-547](), [polytracker/include/polytracker/passes/DataFlowSanitizer.h:16-31]()

## Shadow Memory System

PolyTracker uses a shadow memory system where each byte of application memory has corresponding shadow bytes that store taint labels. The system supports different shadow widths based on configuration:

```mermaid
graph LR
    subgraph "Memory Mapping"
        APP_BYTE["Application Byte<br/>Value: 0x42"]
        SHADOW_BYTE["Shadow Byte(s)<br/>Taint Label: 0x1234"]
        
        APP_BYTE -.-> SHADOW_BYTE
    end
    
    subgraph "Shadow Width Modes"
        FAST8["Fast 8-bit Labels<br/>ShadowWidthBits = 8"]
        FAST16["Fast 16-bit Labels<br/>ShadowWidthBits = 16"] 
        LEGACY["Legacy Mode<br/>ShadowWidthBits = 32"]
    end
    
    subgraph "Address Translation"
        GET_OFFSET["getShadowOffset(Addr)"]
        GET_ADDR["getShadowAddress(Addr)"]
        MASK["ShadowPtrMask"]
        
        GET_OFFSET --> MASK
        MASK --> GET_ADDR
    end
```

**Shadow Memory Architecture**

The shadow memory address calculation depends on the target architecture:

- **x86_64**: Uses bit masking with `~0x700000000000LL` for most modes
- **AArch64**: Uses runtime-determined shadow mask via `__dfsan_shadow_ptr_mask`
- **MIPS64**: Uses architecture-specific masking constants

Sources: [polytracker/src/passes/DataFlowSanitizer.cpp:1056-1075](), [polytracker/src/passes/DataFlowSanitizer.cpp:1801-1850]()

## Runtime Callback Functions

The instrumented code calls runtime functions to perform taint operations. These callbacks are defined in the runtime system and called by the instrumented IR:

```mermaid
graph TB
    subgraph "Core Callbacks"
        UNION["__polytracker_union_table<br/>(l1, l2) -> label"]
        BRANCH["__polytracker_log_conditional_branch<br/>(label) -> void"]
        FUNC_ENTRY["__polytracker_log_func_entry<br/>(name, len) -> index"]
        FUNC_EXIT["__polytracker_log_func_exit<br/>(index) -> void"]
    end
    
    subgraph "DFSan Runtime Functions"
        DFSAN_UNION["__dfsan_union<br/>(l1, l2) -> label"]
        DFSAN_LOAD["__dfsan_union_load<br/>(addr, size) -> label"]
        DFSAN_SET["__dfsan_set_label<br/>(label, addr, size) -> void"]
    end
    
    subgraph "PolyTracker Runtime"
        TDAG["taintdag::PolyTracker"]
        INIT["taint_start()"]
        CLEANUP["polytracker_end()"]
    end
    
    UNION --> TDAG
    BRANCH --> TDAG
    FUNC_ENTRY --> TDAG
    FUNC_EXIT --> TDAG
    
    DFSAN_UNION -.-> UNION
    DFSAN_LOAD -.-> UNION
    
    INIT --> TDAG
    CLEANUP --> TDAG
```

**Runtime Callback Architecture**

The runtime callbacks provide the bridge between the instrumented code and PolyTracker's data collection system:

- **Union Operations**: `__polytracker_union_table` combines taint labels when values are merged
- **Control Flow Logging**: `__polytracker_log_conditional_branch` records when tainted data affects control flow
- **Function Tracing**: Entry and exit callbacks track function execution boundaries
- **Integration with DFSan**: PolyTracker callbacks wrap or replace standard DFSan runtime functions

Sources: [polytracker/src/polytracker/polytracker.cpp:24-102](), [polytracker/src/passes/DataFlowSanitizer.cpp:1254-1377]()

## Instrumentation ABI

PolyTracker supports two different Application Binary Interfaces (ABIs) for passing taint information through function calls:

### TLS ABI (`IA_TLS`)

In TLS mode, taint information is passed through thread-local storage variables:

```mermaid
graph LR
    subgraph "Function Call (TLS ABI)"
        CALLER["Caller Function"]
        ARG_TLS["__dfsan_arg_tls<br/>Thread-Local Storage"]
        RET_TLS["__dfsan_retval_tls<br/>Thread-Local Storage"]
        CALLEE["Callee Function"]
    end
    
    CALLER --> ARG_TLS
    ARG_TLS --> CALLEE
    CALLEE --> RET_TLS
    RET_TLS --> CALLER
```

### Args ABI (`IA_Args`)

In Args mode, taint information is passed as additional function parameters:

```mermaid
graph LR
    subgraph "Function Call (Args ABI)"
        ORIG_CALL["Original: func(int a, int b)"]
        INST_CALL["Instrumented: func(int a, int b, dfsan_label a_label, dfsan_label b_label)"]
        RET_STRUCT["Return: struct {int value; dfsan_label label}"]
    end
    
    ORIG_CALL --> INST_CALL
    INST_CALL --> RET_STRUCT
```

**Function Instrumentation ABIs**

The choice of ABI affects performance and compatibility:
- **TLS ABI**: More efficient for programs with many function calls, default mode
- **Args ABI**: Better for compatibility with certain calling conventions

Sources: [polytracker/src/passes/DataFlowSanitizer.cpp:384-393](), [polytracker/src/passes/DataFlowSanitizer.cpp:792-863]()

## Pass Configuration and Integration

The LLVM passes are configured and built as a shared library that can be loaded by LLVM tools:

```mermaid
graph TB
    subgraph "Build System"
        CMAKE["CMakeLists.txt"]
        SOURCES["Pass Source Files"]
        DEPS["Dependencies<br/>- LLVMPassConfig<br/>- spdlog<br/>- indicators"]
    end
    
    subgraph "Pass Plugin"
        PLUGIN["PolytrackerPass.so"]
        REGISTER["Pass Registration"]
        PIPELINE["Pass Pipeline Manager"]
    end
    
    subgraph "LLVM Integration"
        OPT["opt -load PolytrackerPass.so"]
        CLANG["clang -fpass-plugin=PolytrackerPass.so"]
        CUSTOM["polytracker instrument-bc"]
    end
    
    CMAKE --> SOURCES
    SOURCES --> PLUGIN
    DEPS --> PLUGIN
    PLUGIN --> REGISTER
    REGISTER --> PIPELINE
    
    PIPELINE --> OPT
    PIPELINE --> CLANG
    PIPELINE --> CUSTOM
```

**LLVM Pass Integration**

The passes are integrated into the LLVM ecosystem through:
- **Plugin Architecture**: Built as a shared library that can be dynamically loaded
- **Pass Manager Integration**: Registered with LLVM's new pass manager
- **Command Line Tools**: Used by PolyTracker's build commands like `polytracker instrument-bc`

Sources: [polytracker/src/passes/CMakeLists.txt:1-18](), [polytracker/include/polytracker/passes/DataFlowSanitizer.h:18-31]()

## Initialization and Configuration

The instrumentation system requires runtime initialization to set up data structures and configure behavior:

```mermaid
graph TB
    subgraph "Initialization Sequence"
        START["Program Start"]
        EARLY_INIT["Early Construction<br/>DECLARE_EARLY_CONSTRUCT"]
        TAINT_START["taint_start()"]
        SETTINGS["polytracker_get_settings()"]
        TDAG_INIT["PolyTracker TDAG Init"]
        ATEXIT["atexit(polytracker_end)"]
    end
    
    subgraph "Configuration Sources"
        ENV_VARS["Environment Variables<br/>- POLYDB<br/>- POLYTRACKER_STDOUT_SINK<br/>- POLYTRACKER_TAINT_ARGV"]
        DEFAULTS["Default Values<br/>- polytracker.tdag<br/>- TTL=32"]
    end
    
    START --> EARLY_INIT
    EARLY_INIT --> TAINT_START
    TAINT_START --> SETTINGS
    SETTINGS --> ENV_VARS
    SETTINGS --> DEFAULTS
    DEFAULTS --> TDAG_INIT
    TDAG_INIT --> ATEXIT
```

**Runtime Initialization Flow**

The initialization process configures:
- **Output Database**: Location for TDAG file output (via `POLYDB`)
- **Taint Sources**: Which inputs should be treated as tainted (stdin, argv, files)
- **Taint Sinks**: Which outputs should be monitored (stdout, stderr, files)
- **Tracking Options**: Function tracing, control flow logging, TTL settings

Sources: [polytracker/src/polytracker/main.cpp:89-159](), [polytracker/src/polytracker/main.cpp:58-96]()

---

# Page: Runtime Taint Tracking

# Runtime Taint Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/custom_abi/dfsan_abilist.txt](polytracker/custom_abi/dfsan_abilist.txt)
- [polytracker/custom_abi/polytracker_abilist.txt](polytracker/custom_abi/polytracker_abilist.txt)
- [polytracker/include/taintdag/fnmapping.h](polytracker/include/taintdag/fnmapping.h)
- [polytracker/include/taintdag/fntrace.h](polytracker/include/taintdag/fntrace.h)
- [polytracker/include/taintdag/polytracker.h](polytracker/include/taintdag/polytracker.h)
- [polytracker/src/taint_sources/taint_sources.cpp](polytracker/src/taint_sources/taint_sources.cpp)
- [polytracker/src/taint_sources/write_taints.cpp](polytracker/src/taint_sources/write_taints.cpp)
- [polytracker/src/taintdag/fnmapping.cpp](polytracker/src/taintdag/fnmapping.cpp)
- [polytracker/src/taintdag/fntrace.cpp](polytracker/src/taintdag/fntrace.cpp)
- [polytracker/src/taintdag/polytracker.cpp](polytracker/src/taintdag/polytracker.cpp)
- [polytracker/src/taintdag/util.cpp](polytracker/src/taintdag/util.cpp)
- [unittests/src/taintdag/taintdag.cpp](unittests/src/taintdag/taintdag.cpp)

</details>



This document covers PolyTracker's runtime taint tracking system, which monitors taint propagation during program execution and records it in TDAG files. For information about the LLVM instrumentation that enables this tracking, see [LLVM Instrumentation System](#7.1). For details about analyzing the collected taint data, see [Analysis Framework Internals](#7.3).

## Overview

The runtime taint tracking system operates during instrumented program execution to capture how data flows from input sources to output sinks. It integrates with LLVM's DataFlowSanitizer (DFSan) to maintain shadow memory that tracks taint labels throughout program execution.

```mermaid
graph TB
    subgraph "Instrumented Program Execution"
        APP["Instrumented Application"]
        INPUT["Input Sources<br/>(files, sockets, stdin)"]
        OUTPUT["Output Sinks<br/>(files, sockets, stdout)"]
    end
    
    subgraph "Runtime Taint Tracking Components"
        SOURCES["Taint Sources<br/>(__dfsw_read, __dfsw_fread, etc.)"]
        DFSAN["DFSan Shadow Memory<br/>(dfsan_set_label, dfsan_read_label)"]
        SINKS["Taint Sinks<br/>(__dfsw_write, __dfsw_fwrite, etc.)"]
        POLYTRACKER["PolyTracker Class<br/>(taintdag::PolyTracker)"]
    end
    
    subgraph "Output Generation"
        TDAG["TDAG File<br/>(polytracker.tdag)"]
        LABELS["Labels Section"]
        EVENTS["Events Section"]
        CONTROL["ControlFlowLog Section"]
    end
    
    INPUT --> SOURCES
    SOURCES --> DFSAN
    SOURCES --> POLYTRACKER
    APP --> DFSAN
    DFSAN --> SINKS
    SINKS --> POLYTRACKER
    SINKS --> OUTPUT
    POLYTRACKER --> LABELS
    POLYTRACKER --> EVENTS
    POLYTRACKER --> CONTROL
    LABELS --> TDAG
    EVENTS --> TDAG
    CONTROL --> TDAG
```

**Sources:** [polytracker/src/taint_sources/taint_sources.cpp](), [polytracker/src/taintdag/polytracker.cpp](), [polytracker/include/taintdag/polytracker.h]()

## Taint Source Interception

The runtime system intercepts file I/O and network operations to mark incoming data as tainted. Each intercepted function has a corresponding `__dfsw_` wrapper that handles taint assignment.

### File Operations

| Original Function | DFSan Wrapper | Purpose |
|------------------|---------------|---------|
| `open` | `__dfsw_open` | Register file descriptors as taint sources |
| `read` | `__dfsw_read` | Assign taint labels to read data |
| `fread` | `__dfsw_fread` | Assign taint labels to buffered read data |
| `fgetc` | `__dfsw_fgetc` | Assign taint to single character reads |
| `mmap` | `__dfsw_mmap` | Assign taint to memory-mapped file data |

```mermaid
graph LR
    subgraph "Taint Source Flow"
        OPEN["__dfsw_open"]
        READ["__dfsw_read"]
        IMPL["impl_read_recv_functions"]
        BUFFER["taint_source_buffer"]
        POLYTRACKER["get_polytracker_tdag().source_taint"]
        DFSAN["dfsan_set_label"]
    end
    
    OPEN --> |"register fd"| POLYTRACKER
    READ --> IMPL
    IMPL --> BUFFER
    BUFFER --> POLYTRACKER
    POLYTRACKER --> |"assign shadow memory"| DFSAN
```

**Sources:** [polytracker/src/taint_sources/taint_sources.cpp:223-251](), [polytracker/src/taint_sources/taint_sources.cpp:78-87]()

### Network Operations

Socket operations are treated as streaming taint sources:

```cpp
// Socket accept creates a new taint source
EXT_C_FUNC int __dfsw_accept(int socket, struct sockaddr *address,
                             socklen_t *address_len, ...);

// Socket receive assigns taint to received data
EXT_C_FUNC ssize_t __dfsw_recv(int socket, void *buff, size_t length, 
                               int flags, ...);
```

**Sources:** [polytracker/src/taint_sources/taint_sources.cpp:453-520]()

## Taint Propagation via DFSan

PolyTracker relies on LLVM's DataFlowSanitizer to automatically propagate taint labels through program operations. DFSan maintains shadow memory that mirrors application memory, storing taint labels alongside actual data.

### Shadow Memory Operations

```mermaid
graph TB
    subgraph "Application Memory"
        APPDATA["Application Data<br/>(char*, int, etc.)"]
    end
    
    subgraph "Shadow Memory"
        SHADOW["Shadow Memory<br/>(dfsan_label per byte)"]
        LABELS["Label Values<br/>(1, 2, 3, ...)"]
    end
    
    subgraph "DFSan Interface"
        SET["dfsan_set_label<br/>(assign taint)"]
        READ["dfsan_read_label<br/>(check taint)"]
        UNION["dfsan_union<br/>(combine taints)"]
    end
    
    APPDATA --> SET
    SET --> SHADOW
    SHADOW --> LABELS
    SHADOW --> READ
    READ --> UNION
    UNION --> SHADOW
```

### Label Management

The `PolyTracker::union_labels` method delegates to the `Labels` section to create union labels when multiple tainted values combine:

```cpp
label_t PolyTracker::union_labels(label_t l1, label_t l2) {
  return output_file_.section<Labels>().union_taint(l1, l2);
}
```

**Sources:** [polytracker/src/taintdag/polytracker.cpp:25-27](), [polytracker/include/taintdag/polytracker.h:34]()

## Taint Sink Tracking

The runtime intercepts output operations to record which tainted data flows to output destinations.

### Output Function Interception

```mermaid
graph LR
    subgraph "Taint Sink Operations"
        WRITE["__dfsw_write"]
        FWRITE["__dfsw_fwrite"]
        PUTC["__dfsw_putc"]
        IMPL["impl_write_send"]
        SINK["impl_taint_sink"]
        POLYTRACKER["get_polytracker_tdag().taint_sink"]
    end
    
    WRITE --> IMPL
    FWRITE --> SINK
    PUTC --> POLYTRACKER
    IMPL --> SINK
    SINK --> POLYTRACKER
```

### Sink Implementation

The `taint_sink` method reads taint labels from shadow memory and logs them to the TDAG file:

```cpp
void PolyTracker::taint_sink(int fd, util::Offset offset, void const *mem,
                             size_t length) {
  if (auto idx = output_file_.section<Sources>().mapping_idx(fd)) {
    std::span<uint8_t const> src{reinterpret_cast<uint8_t const *>(mem), length};
    for (auto &c : src) {
      auto lbl = dfsan_read_label(&c, sizeof(char));
      if (lbl > 0)
        output_file_.section<TaintSink>().log_single(offset_value, lbl, *idx);
    }
  }
}
```

**Sources:** [polytracker/src/taint_sources/write_taints.cpp:35-40](), [polytracker/src/taintdag/polytracker.cpp:125-153]()

## TDAG File Generation

The runtime writes taint information to structured TDAG files through the `ConcreteOutputFile` type:

```cpp
using ConcreteOutputFile =
    OutputFile<Sources, Labels, StringTable, TaintSink,
               SourceLabelIndexSection, Functions, Events, ControlFlowLog>;
```

### File Structure Management

```mermaid
graph TB
    subgraph "TDAG File Sections"
        SOURCES["Sources Section<br/>(file descriptors, paths)"]
        LABELS["Labels Section<br/>(taint label definitions)"]
        STRINGS["StringTable Section<br/>(string storage)"]
        SINKS["TaintSink Section<br/>(output taint records)"]
        INDEX["SourceLabelIndexSection<br/>(bitmap of source labels)"]
        FUNCTIONS["Functions Section<br/>(function mappings)"]
        EVENTS["Events Section<br/>(function entry/exit)"]
        CONTROL["ControlFlowLog Section<br/>(tainted control flow)"]
    end
    
    subgraph "Runtime Operations"
        OPENSRC["open_file()"]
        CREATELBL["create_source_taint()"]
        SINKTAINT["taint_sink()"]
        FUNCENTRY["function_entry()"]
    end
    
    OPENSRC --> SOURCES
    CREATELBL --> LABELS
    CREATELBL --> INDEX
    SINKTAINT --> SINKS
    FUNCENTRY --> FUNCTIONS
    FUNCENTRY --> EVENTS
```

**Sources:** [polytracker/include/taintdag/polytracker.h:96-99](), [polytracker/src/taintdag/polytracker.cpp:29-46]()

## Function and Control Flow Tracking

The runtime tracks function execution and tainted control flow decisions alongside data taint.

### Function Entry/Exit Logging

```cpp
Functions::index_t PolyTracker::function_entry(std::string_view name) {
  auto &functions{output_file_.section<Functions>()};
  auto maybe_index{functions.add_mapping(name)};
  auto &events{output_file_.section<Events>()};
  events.log_fn_event(Event::kind_t::entry, *maybe_index);
  return *maybe_index;
}
```

### Control Flow Influence

When tainted data affects conditional branches, the runtime logs this relationship:

```cpp
void PolyTracker::log_tainted_control_flow(label_t lbl, uint32_t function_id) {
  output_file_.section<ControlFlowLog>().tainted_control_flow(lbl, function_id);
}
```

**Sources:** [polytracker/src/taintdag/polytracker.cpp:190-204](), [polytracker/src/taintdag/polytracker.cpp:178-180]()

## Configuration via ABI Lists

The runtime behavior is controlled through ABI list files that specify how functions should be instrumented:

### Function Classification

| Classification | Purpose | Example Functions |
|---------------|---------|------------------|
| `custom` | Custom wrapper provided | `read`, `write`, `malloc` |
| `uninstrumented` | Skip instrumentation | `printf`, `strlen` |
| `discard` | Zero out taint labels | `free`, `close` |
| `functional` | Data-dependent output | `tolower`, `isdigit` |

### ABI List Structure

```
fun:read=uninstrumented
fun:read=custom
fun:printf=uninstrumented  
fun:printf=discard
fun:strlen=functional
```

**Sources:** [polytracker/custom_abi/polytracker_abilist.txt:24-27](), [polytracker/custom_abi/dfsan_abilist.txt:24-27]()

---

# Page: Analysis Framework Internals

# Analysis Framework Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/datalog.py](polytracker/datalog.py)
- [polytracker/diffing.py](polytracker/diffing.py)
- [polytracker/grammars.py](polytracker/grammars.py)
- [polytracker/parsing.py](polytracker/parsing.py)
- [polytracker/src/taintdag/encoding.cpp](polytracker/src/taintdag/encoding.cpp)
- [polytracker/src/taintdag/print.cpp](polytracker/src/taintdag/print.cpp)
- [polytracker/tracing.py](polytracker/tracing.py)

</details>



This document covers the implementation details of PolyTracker's Python-based analysis framework, including the core data structures, algorithms, and APIs used for processing TDAG files and extracting insights from program traces. This material is intended for developers working on PolyTracker's analysis capabilities and advanced users who need to understand the internal workings of the analysis tools.

For information about the LLVM instrumentation system that generates the data analyzed by this framework, see [LLVM Instrumentation System](#7.1). For details about the runtime taint tracking that produces TDAG files, see [Runtime Taint Tracking](#7.2).

## Core Analysis Architecture

The analysis framework is built around several key abstractions that work together to process execution traces and extract program semantics:

```mermaid
graph TB
    subgraph "TDAG File Processing"
        TDAG["TDAG Files"]
        TDFILE["TDFile Parser"]
        INPUTS["Input Sources"]
    end
    
    subgraph "Trace Representation"
        PTRACE["ProgramTrace"]
        FUNCTIONS["Function Objects"]
        BASICBLOCKS["BasicBlock Objects"]
        EVENTS["TraceEvent Objects"]
    end
    
    subgraph "Analysis Engines"
        GRAMMAR["Grammar Extraction"]
        PARSER["Earley Parser"]
        TAINTFOREST["TaintForest Analysis"]
        DIFFER["Trace Diffing"]
        DATALOG["Datalog Export"]
    end
    
    subgraph "Parse Tree Framework"
        PARSETREE["ParseTree Base"]
        IMMUTABLE["ImmutableParseTree"]
        MUTABLE["MutableParseTree"]
        NONGENERALIZED["NonGeneralizedParseTree"]
    end
    
    subgraph "Output Formats"
        VISUALIZATIONS["Visualizations"]
        GRAMMARS["Context-Free Grammars"]
        REPORTS["Analysis Reports"]
        DATALOGOUT["Datalog Rules"]
    end
    
    TDAG --> TDFILE
    TDFILE --> PTRACE
    INPUTS --> PTRACE
    PTRACE --> FUNCTIONS
    PTRACE --> BASICBLOCKS
    PTRACE --> EVENTS
    
    FUNCTIONS --> GRAMMAR
    BASICBLOCKS --> GRAMMAR
    EVENTS --> GRAMMAR
    
    GRAMMAR --> PARSER
    PARSER --> PARSETREE
    PARSETREE --> IMMUTABLE
    PARSETREE --> MUTABLE
    MUTABLE --> NONGENERALIZED
    
    PTRACE --> TAINTFOREST
    PTRACE --> DIFFER
    PTRACE --> DATALOG
    
    GRAMMAR --> GRAMMARS
    PARSER --> VISUALIZATIONS
    DIFFER --> REPORTS
    DATALOG --> DATALOGOUT
```

The framework follows a layered architecture where raw TDAG data is first parsed into structured trace representations, which are then processed by various analysis engines to produce different types of outputs.

**Sources:** [polytracker/tracing.py:1-50](), [polytracker/grammars.py:1-50](), [polytracker/parsing.py:1-50]()

## Parse Tree Framework

The parse tree framework provides a hierarchical data structure for representing the syntactic structure of program execution. It supports both immutable and mutable variants for different use cases:

```mermaid
classDiagram
    class ParseTree {
        <<abstract>>
        +value: V
        +children: List[ParseTree]
        +to_dag() DAG
        +descendants: int
        +postorder_traversal() Iterator
        +preorder_traversal() Iterator
        +clone() ParseTree
        +is_leaf() bool
        +leaves() Iterator
    }
    
    class ImmutableParseTree {
        -_children: List[ParseTree]
        +children: List[ParseTree]
        +clone() ImmutableParseTree
    }
    
    class MutableParseTree {
        +children: List[ParseTree]
        +add_child(ParseTree) void
        +__setitem__(int, ParseTree) void
    }
    
    class NonGeneralizedParseTree {
        +intervals: IntervalTree
        +begin_offset: int
        +end_offset: int
        +terminals() Iterator[Terminal]
        +matches() bytes
        +verify_bounds() void
        +simplify() void
        +best_partition(ParseTree) int
        +deconflict_sibling(ParseTree) void
    }
    
    class Terminal {
        +terminal: bytes
        +__add__(other) Terminal
        +__str__() str
    }
    
    class Start {
        +__str__() str
    }
    
    ParseTree <|-- ImmutableParseTree
    ImmutableParseTree <|-- MutableParseTree
    MutableParseTree <|-- NonGeneralizedParseTree
    ParseTree --> Terminal
    ParseTree --> Start
```

The `NonGeneralizedParseTree` class extends the base parse tree functionality with interval tracking and conflict resolution capabilities, essential for grammar extraction from execution traces.

**Sources:** [polytracker/parsing.py:29-181](), [polytracker/parsing.py:218-250](), [polytracker/parsing.py:309-606]()

## Grammar Extraction System

The grammar extraction system implements a sophisticated pipeline for deriving context-free grammars from program execution traces:

```mermaid
flowchart TD
    subgraph "Input Processing"
        TRACE["ProgramTrace"]
        FUNCTIONS["Function Invocations"]
        BASICBLOCKS["Basic Block Entries"]
        TAINTS["Taint Information"]
    end
    
    subgraph "Grammar Construction"
        GRAMMAR["Grammar Object"]
        PRODUCTIONS["Production Rules"]
        RULES["Rule Sequences"]
        SYMBOLS["Terminal/NonTerminal Symbols"]
    end
    
    subgraph "Parsing Engine"
        EARLEY["EarleyParser"]
        STATES["EarleyState Objects"]
        QUEUE["EarleyQueue"]
        PREDICTIONS["Prediction States"]
        COMPLETIONS["Completion States"]
        SCANNED["ScannedTerminal States"]
    end
    
    subgraph "Tree Generation"
        PARSETREES["Parse Trees"]
        VERIFICATION["Tree Verification"]
        SIMPLIFICATION["Tree Simplification"]
    end
    
    TRACE --> FUNCTIONS
    TRACE --> BASICBLOCKS
    TRACE --> TAINTS
    
    FUNCTIONS --> GRAMMAR
    BASICBLOCKS --> GRAMMAR
    TAINTS --> GRAMMAR
    
    GRAMMAR --> PRODUCTIONS
    PRODUCTIONS --> RULES
    RULES --> SYMBOLS
    
    GRAMMAR --> EARLEY
    EARLEY --> STATES
    STATES --> QUEUE
    QUEUE --> PREDICTIONS
    QUEUE --> COMPLETIONS
    QUEUE --> SCANNED
    
    EARLEY --> PARSETREES
    PARSETREES --> VERIFICATION
    VERIFICATION --> SIMPLIFICATION
```

The system uses an Earley parser implementation that can handle ambiguous grammars and generate multiple parse trees when the grammar admits multiple valid parses.

**Sources:** [polytracker/grammars.py:54-148](), [polytracker/grammars.py:149-389](), [polytracker/grammars.py:681-814](), [polytracker/grammars.py:982-1049]()

## Trace Analysis Infrastructure

The trace analysis infrastructure provides abstract base classes and concrete implementations for representing different aspects of program execution:

```mermaid
classDiagram
    class TraceEvent {
        <<abstract>>
        +uid: int
        +basic_block: BasicBlock
        +function: Function
        +taints() Taints
        +touched_taint: bool
        +previous_event: TraceEvent
        +next_event: TraceEvent
        +function_entry: FunctionEntry
    }
    
    class ControlFlowEvent {
        <<abstract>>
    }
    
    class FunctionEvent {
        <<abstract>>
    }
    
    class BasicBlockEntry {
        +entry_count() int
        +called_function: FunctionInvocation
        +next_basic_block_in_function() BasicBlockEntry
        +consumed_tokens: Iterable[bytes]
    }
    
    class FunctionEntry {
        +caller: BasicBlockEntry
        +entrypoint: BasicBlockEntry
        +function_return: FunctionReturn
    }
    
    class FunctionReturn {
        +returning_to: BasicBlockEntry
        +returning_from: Function
    }
    
    class FunctionInvocation {
        +function_entry: FunctionEntry
        +function_return: FunctionReturn
        +basic_blocks() Iterator[BasicBlockEntry]
        +touched_taint: bool
    }
    
    class TaintAccess {
        +access_id: int
        +event: TraceEvent
        +label: int
        +access_type: ByteAccessType
        +taints() Taints
    }
    
    TraceEvent <|-- ControlFlowEvent
    ControlFlowEvent <|-- FunctionEvent
    ControlFlowEvent <|-- BasicBlockEntry
    FunctionEvent <|-- FunctionEntry
    FunctionEvent <|-- FunctionReturn
    ControlFlowEvent <|-- FunctionInvocation
    TraceEvent --> TaintAccess
```

These classes provide a structured representation of execution traces that can be analyzed by various algorithms and exported to different formats.

**Sources:** [polytracker/tracing.py:503-609](), [polytracker/tracing.py:611-697](), [polytracker/tracing.py:779-848](), [polytracker/tracing.py:890-1014]()

## Taint Data Structures

The analysis framework includes sophisticated data structures for representing and manipulating taint information:

```mermaid
classDiagram
    class Taints {
        -_offsets_by_source: Dict[Input, List[ByteOffset]]
        +sources() Set[Input]
        +from_source(Input) Taints
        +regions() Iterator[TaintedRegion]
        +find(bytes) Iterator[TaintedRegion]
        +diff(Taints) TaintDiff
        +to_regions(Iterable[ByteOffset]) Iterator[TaintedRegion]
    }
    
    class TaintedRegion {
        +source: Input
        +offset: int
        +length: int
        +value: bytes
        +__getitem__(slice) TaintedRegion
    }
    
    class ByteOffset {
        +source: Input
        +offset: int
        +length: 1
    }
    
    class TaintDiff {
        +taints1: Taints
        +taints2: Taints
        +bytes_only_in_first: List[ByteOffset]
        +bytes_only_in_second: List[ByteOffset]
        +regions_only_in_first: Iterator[TaintedRegion]
        +regions_only_in_second: Iterator[TaintedRegion]
    }
    
    class ByteAccessType {
        <<enumeration>>
        UNKNOWN_ACCESS
        INPUT_ACCESS
        CMP_ACCESS
        READ_ACCESS
    }
    
    Taints --> TaintedRegion
    TaintedRegion <|-- ByteOffset
    Taints --> TaintDiff
    TaintedRegion --> ByteAccessType
```

The taint system efficiently tracks which input bytes influence program behavior and provides methods for analyzing taint propagation patterns.

**Sources:** [polytracker/tracing.py:74-156](), [polytracker/tracing.py:157-213](), [polytracker/tracing.py:215-369](), [polytracker/tracing.py:59-72]()

## Diffing and Comparison Tools

The framework includes comprehensive tools for comparing execution traces and identifying differences in program behavior:

```mermaid
flowchart TD
    subgraph "Input Traces"
        TRACE1["ProgramTrace 1"]
        TRACE2["ProgramTrace 2"]
    end
    
    subgraph "Diffing Engine"
        TRACEDIFF["TraceDiff"]
        CONTROLDIFF["ControlFlowDiff"]
        FUNCANALYSIS["Function Analysis"]
        TAINTANALYSIS["Taint Analysis"]
    end
    
    subgraph "Comparison Results"
        FUNCONLY1["Functions Only in Trace 1"]
        FUNCONLY2["Functions Only in Trace 2"]
        BYTESONLY1["Bytes Only in Trace 1"]
        BYTESONLY2["Bytes Only in Trace 2"]
        INTERVALDATA["Interval Trees"]
    end
    
    subgraph "Output Generation"
        TEXTREPORT["Text Report"]
        VISUALIZATION["Diff Visualization"]
        CONTEXT["File Context"]
    end
    
    TRACE1 --> TRACEDIFF
    TRACE2 --> TRACEDIFF
    TRACEDIFF --> CONTROLDIFF
    TRACEDIFF --> FUNCANALYSIS
    TRACEDIFF --> TAINTANALYSIS
    
    FUNCANALYSIS --> FUNCONLY1
    FUNCANALYSIS --> FUNCONLY2
    TAINTANALYSIS --> BYTESONLY1
    TAINTANALYSIS --> BYTESONLY2
    TAINTANALYSIS --> INTERVALDATA
    
    FUNCONLY1 --> TEXTREPORT
    FUNCONLY2 --> TEXTREPORT
    BYTESONLY1 --> TEXTREPORT
    BYTESONLY2 --> TEXTREPORT
    INTERVALDATA --> VISUALIZATION
    TEXTREPORT --> CONTEXT
```

The diffing system can identify both functional differences (which functions were called) and data flow differences (which input bytes influenced execution).

**Sources:** [polytracker/diffing.py:73-119](), [polytracker/diffing.py:121-458](), [polytracker/diffing.py:15-71]()

## Datalog Export System

The framework includes capabilities for exporting extracted grammars to Datalog format for use with external analysis tools:

```mermaid
classDiagram
    class DatalogGrammar {
        +trace: ProgramTrace
        +clause_decls: List[DatalogRuleDecl]
        +output_decls: List[DatalogOutputDecl]
        +clauses: List[DatalogClause]
        +extract_datalog_grammar() void
        +val: str
    }
    
    class DatalogRuleDecl {
        +name: str
        +val: str
    }
    
    class DatalogOutputDecl {
        +name: str
        +val: str
    }
    
    class DatalogClause {
        +head: DatalogRule
        +body: DatalogRuleList
        +val: str
    }
    
    class DatalogRule {
        +name: str
        +start_char: str
        +end_char: str
        +val: str
    }
    
    class DatalogRuleList {
        +rules: List[DatalogRule]
        +val: str
    }
    
    class DatalogFactDecl {
        +name: str
        +val: str
    }
    
    class DatalogFact {
        +name: str
        +start_pos: int
        +end_pos: int
        +val: str
    }
    
    DatalogGrammar --> DatalogRuleDecl
    DatalogGrammar --> DatalogOutputDecl
    DatalogGrammar --> DatalogClause
    DatalogClause --> DatalogRule
    DatalogClause --> DatalogRuleList
    DatalogRuleList --> DatalogRule
    DatalogGrammar --> DatalogFactDecl
    DatalogGrammar --> DatalogFact
```

The Datalog export system transforms extracted grammars into a format suitable for external constraint solvers and logic programming systems.

**Sources:** [polytracker/datalog.py:179-238](), [polytracker/datalog.py:58-177](), [polytracker/datalog.py:15-57]()

## Core Data Transformations

The analysis framework performs several key data transformations to convert raw trace data into actionable insights:

| Transformation | Input | Output | Purpose |
|---|---|---|---|
| `trace_to_tree` | `ProgramTrace` | `ParseTree[TraceEvent]` | Convert execution trace to hierarchical structure |
| `trace_to_non_generalized_tree` | `ProgramTrace` | `NonGeneralizedParseTree` | Create parse tree with interval tracking |
| `trace_to_grammar` | `ProgramTrace` | `Grammar` | Extract context-free grammar from execution |
| `Taints.to_regions` | `Iterable[ByteOffset]` | `Iterator[TaintedRegion]` | Merge adjacent tainted bytes into regions |
| `Grammar.match` | `Grammar`, `bytes` | `Match` | Parse input against extracted grammar |

These transformations enable different types of analysis, from basic trace visualization to advanced grammar-based program analysis.

**Sources:** [polytracker/parsing.py:255-304](), [polytracker/parsing.py:548-605](), [polytracker/grammars.py:988-1001](), [polytracker/tracing.py:257-284]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/test_fntrace.cpp](tests/test_fntrace.cpp)
- [tests/test_fntrace.py](tests/test_fntrace.py)
- [tests/test_tdag.cpp](tests/test_tdag.cpp)
- [tests/test_tdag.py](tests/test_tdag.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration setup for contributors working on PolyTracker itself. This includes how to set up a development environment, run tests, and understand the testing framework architecture.

For information about using PolyTracker to test and analyze other applications, see [Using PolyTracker](#4). For details on specific aspects of development, see [Build System Details](#8.1), [Testing Framework](#8.2), and [CI/CD and Release Process](#8.3).

## Development Workflow Overview

PolyTracker follows a standard GitHub-based development workflow with comprehensive automated testing. The development process involves building Docker containers, running test suites, and validating functionality across multiple example applications.

**Development Workflow Architecture**

```mermaid
graph TD
    DEV["Developer Changes"]
    PR["Pull Request"]
    BUILD["Docker Build"]
    TESTS["Test Suite"]
    EXAMPLES["Example Builds"]
    MERGE["Merge to Master"]
    RELEASE["Release Process"]

    DEV --> PR
    PR --> BUILD
    BUILD --> TESTS
    BUILD --> EXAMPLES
    TESTS --> MERGE
    EXAMPLES --> MERGE
    MERGE --> RELEASE

    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        FUNCTIONAL["Functional Tests"]
    end

    TESTS --> UNIT
    TESTS --> INTEGRATION
    TESTS --> FUNCTIONAL

    subgraph "Example Applications"
        MUPDF["mupdf"]
        POPPLER["poppler"]
        QPDF["qpdf"]
    end

    EXAMPLES --> MUPDF
    EXAMPLES --> POPPLER
    EXAMPLES --> QPDF
```

*Sources: .github/workflows/build.yml*

## Testing Infrastructure

PolyTracker uses `pytest` as its primary testing framework with custom fixtures and markers designed specifically for testing taint tracking functionality. The testing infrastructure is built around the concept of program traces generated from instrumented test programs.

**Testing Framework Architecture**

```mermaid
graph TB
    subgraph "Test Sources"
        TEST_CPP["test_tdag.cpp"]
        TEST_FN_CPP["test_fntrace.cpp"]
        OTHER_CPP["Other Test Programs"]
    end

    subgraph "pytest Framework"
        PYTEST["pytest Runner"]
        PROGRAM_TRACE["@pytest.mark.program_trace"]
        FIXTURES["Test Fixtures"]
    end

    subgraph "Test Categories"
        TDAG_TESTS["test_tdag.py"]
        FNTRACE_TESTS["test_fntrace.py"]
        OTHER_TESTS["Other Test Modules"]
    end

    subgraph "Core Testing Components"
        TDFILE["TDFile Testing"]
        TAINT_FOREST["TaintForest Testing"]
        IO_MAPPING["InputOutputMapping Testing"]
        CAVITY_DETECTION["Cavity Detection Testing"]
        FUNCTION_TRACING["Function Tracing Testing"]
    end

    TEST_CPP --> PROGRAM_TRACE
    TEST_FN_CPP --> PROGRAM_TRACE
    OTHER_CPP --> PROGRAM_TRACE

    PROGRAM_TRACE --> FIXTURES
    PYTEST --> FIXTURES
    FIXTURES --> TDAG_TESTS
    FIXTURES --> FNTRACE_TESTS
    FIXTURES --> OTHER_TESTS

    TDAG_TESTS --> TDFILE
    TDAG_TESTS --> TAINT_FOREST
    TDAG_TESTS --> IO_MAPPING
    TDAG_TESTS --> CAVITY_DETECTION
    FNTRACE_TESTS --> FUNCTION_TRACING
```

*Sources: tests/test_tdag.py, tests/test_fntrace.py*

The testing framework includes several key components:

### Custom Pytest Markers

The `@pytest.mark.program_trace` decorator is used to indicate tests that require a program trace from an instrumented test program. This marker automatically handles the instrumentation and execution of test programs to generate TDAG files for analysis.

### Test Programs

| Test Program | Purpose | Key Features |
|--------------|---------|--------------|
| `test_tdag.cpp` | TDAG functionality testing | File I/O, taint propagation, control flow effects |
| `test_fntrace.cpp` | Function tracing testing | Recursive function calls, entry/exit events |

*Sources: tests/test_tdag.cpp, tests/test_fntrace.cpp*

### Core Test Modules

The main test modules cover different aspects of PolyTracker's functionality:

- **TDAG Tests** ([tests/test_tdag.py:1-190]()): Comprehensive testing of TDAG file format, taint forest analysis, input/output mapping, and cavity detection
- **Function Trace Tests** ([tests/test_fntrace.py:1-26]()): Testing of function entry/exit event logging and function header parsing

## Continuous Integration Pipeline

PolyTracker uses GitHub Actions for continuous integration with a multi-stage pipeline that builds Docker images, runs tests, and validates example applications.

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request"]
        TAG["Tag Creation"]
        MANUAL["workflow_dispatch"]
    end

    subgraph "Build Stage"
        CHECKOUT["actions/checkout@v3"]
        BUILDX["docker/setup-buildx-action@v2"]
        BUILD["docker/build-push-action@v4"]
        ARTIFACT["actions/upload-artifact@v4"]
    end

    subgraph "Test Stage"
        DOWNLOAD["actions/download-artifact@v4"]
        LOAD["docker load"]
        RUN_TESTS["pytest /polytracker/tests"]
    end

    subgraph "Example Builds"
        MATRIX["Strategy Matrix"]
        BUILD_MUPDF["Build mupdf"]
        BUILD_POPPLER["Build poppler"]
        BUILD_QPDF["Build qpdf"]
    end

    PUSH --> CHECKOUT
    PR --> CHECKOUT
    TAG --> CHECKOUT
    MANUAL --> CHECKOUT

    CHECKOUT --> BUILDX
    BUILDX --> BUILD
    BUILD --> ARTIFACT

    ARTIFACT --> DOWNLOAD
    DOWNLOAD --> LOAD
    LOAD --> RUN_TESTS

    BUILD --> MATRIX
    MATRIX --> BUILD_MUPDF
    MATRIX --> BUILD_POPPLER
    MATRIX --> BUILD_QPDF
```

*Sources: .github/workflows/build.yml*

### Pipeline Stages

The CI pipeline consists of three main jobs:

1. **build_linux** ([.github/workflows/build.yml:18-44]()): Builds the main PolyTracker Docker image and uploads it as an artifact
2. **run_tests** ([.github/workflows/build.yml:45-64]()): Downloads the Docker image and runs the test suite using `pytest`
3. **build_example** ([.github/workflows/build.yml:66-100]()): Builds example application Docker images using a matrix strategy

### Test Execution

Tests are executed within the PolyTracker Docker container to ensure a consistent environment. The test command `pytest /polytracker/tests` runs all tests in the tests directory, including the TDAG and function tracing test suites.

## Development Environment

### Docker-Based Development

PolyTracker development is primarily Docker-based, with the main development environment provided by the `trailofbits/polytracker:latest` image. This ensures consistency across development and CI environments.

### Running Tests Locally

To run tests locally, developers can use the same Docker-based approach as the CI pipeline:

```bash
# Build the Docker image
docker build -t trailofbits/polytracker:latest .

# Run the test suite
docker run trailofbits/polytracker:latest pytest /polytracker/tests
```

### Test Development Guidelines

When developing new tests, follow these patterns established in the existing test suite:

- Use the `@pytest.mark.program_trace` decorator for tests requiring instrumented programs
- Create corresponding C/C++ test programs in the `tests/` directory
- Test both positive and negative cases for taint tracking functionality
- Verify expected properties of generated TDAG files and analysis results

*Sources: tests/test_tdag.py, tests/test_fntrace.py, .github/workflows/build.yml*

---

# Page: Build System Details

# Build System Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [polytracker/CMakeLists.txt](polytracker/CMakeLists.txt)
- [polytracker/build.py](polytracker/build.py)
- [polytracker/custom_abi/CMakeLists.txt](polytracker/custom_abi/CMakeLists.txt)
- [polytracker/src/CMakeLists.txt](polytracker/src/CMakeLists.txt)
- [polytracker/src/passes/pass_plugin.cpp](polytracker/src/passes/pass_plugin.cpp)
- [setup.py](setup.py)
- [tests/test_cf_log.cpp](tests/test_cf_log.cpp)
- [tests/test_cf_log.py](tests/test_cf_log.py)
- [unittests/src/taintdag/CMakeLists.txt](unittests/src/taintdag/CMakeLists.txt)
- [unittests/src/taintdag/fnmapping.cpp](unittests/src/taintdag/fnmapping.cpp)
- [unittests/src/taintdag/fntrace.cpp](unittests/src/taintdag/fntrace.cpp)

</details>



This document covers the technical details of PolyTracker's build system, including CMake configuration, LLVM integration, and the multi-stage build process. This page is intended for developers working on PolyTracker itself who need to understand how the various components are compiled and linked together.

For information about using PolyTracker's build commands to instrument user applications, see [Build System Integration](#4.2). For the overall development workflow including testing and CI/CD, see [CI/CD and Release Process](#8.3).

## Build System Architecture

PolyTracker uses a hybrid build system combining CMake for C++ components and Python setuptools for the analysis framework. The build process involves multiple stages due to the complex requirements of LLVM instrumentation and custom libc++ builds.

```mermaid
graph TB
    subgraph "Root Build System"
        ROOT_CMAKE["CMakeLists.txt"]
        SETUP_PY["setup.py"]
    end
    
    subgraph "C++ Build Components"
        POLY_CMAKE["polytracker/CMakeLists.txt"]
        SRC_CMAKE["polytracker/src/CMakeLists.txt"]
        PASSES_CMAKE["polytracker/src/passes/CMakeLists.txt"]
        ABI_CMAKE["polytracker/custom_abi/CMakeLists.txt"]
        UNITTEST_CMAKE["unittests/src/taintdag/CMakeLists.txt"]
    end
    
    subgraph "Third Party Dependencies"
        CATCH2["third_party/Catch2"]
        INDICATORS["third_party/indicators"]
        SPDLOG["third_party/spdlog"]
        COMPILER_RT["polytracker/src/compiler-rt"]
    end
    
    subgraph "Build Targets"
        POLYTRACKER_LIB["libPolytracker.a"]
        PASS_PLUGIN["libPolytrackerPass.so"]
        DFSAN_RT["libclang_rt.dfsan-x86_64.a"]
        CLEAN_LIBCXX["clean libc++"]
        POLY_LIBCXX["poly libc++"]
    end
    
    ROOT_CMAKE --> POLY_CMAKE
    ROOT_CMAKE --> CATCH2
    ROOT_CMAKE --> INDICATORS
    ROOT_CMAKE --> SPDLOG
    
    POLY_CMAKE --> SRC_CMAKE
    POLY_CMAKE --> ABI_CMAKE
    
    SRC_CMAKE --> PASSES_CMAKE
    SRC_CMAKE --> COMPILER_RT
    
    SRC_CMAKE --> POLYTRACKER_LIB
    PASSES_CMAKE --> PASS_PLUGIN
    COMPILER_RT --> DFSAN_RT
    
    UNITTEST_CMAKE --> POLYTRACKER_LIB
    
    SETUP_PY --> POLYTRACKER_LIB
    SETUP_PY --> PASS_PLUGIN
```

**CMake Build Hierarchy**

Sources: [CMakeLists.txt:1-35](), [polytracker/CMakeLists.txt:1-23](), [polytracker/src/CMakeLists.txt:1-66]()

## LLVM and Compiler-RT Integration

PolyTracker integrates deeply with LLVM infrastructure, requiring specific LLVM versions and custom DataFlowSanitizer runtime builds.

```mermaid
graph LR
    subgraph "LLVM Requirements"
        LLVM_CONFIG["LLVM 12 CONFIG"]
        LLVM_INCLUDES["LLVM_INCLUDE_DIRS"]
        LLVM_LIBS["LLVM_LIBRARY_DIRS"]
        LLVM_DEFS["LLVM_DEFINITIONS"]
    end
    
    subgraph "Pass Configuration"
        PASS_CONFIG["LLVMPassConfig"]
        NO_RTTI["-fno-rtti"]
        LLVM_VERSIONS["LLVM_VERSION_MAJOR/MINOR"]
    end
    
    subgraph "Compiler-RT Build"
        DFSAN_ONLY["COMPILER_RT_SANITIZERS_TO_BUILD=dfsan"]
        DISABLE_BUILTINS["COMPILER_RT_BUILD_BUILTINS=OFF"]
        DISABLE_CRT["COMPILER_RT_BUILD_CRT=OFF"]
        DISABLE_PROFILE["COMPILER_RT_BUILD_PROFILE=OFF"]
        DISABLE_XRAY["COMPILER_RT_BUILD_XRAY=OFF"]
        DISABLE_FUZZER["COMPILER_RT_BUILD_LIBFUZZER=OFF"]
        DISABLE_MEMPROF["COMPILER_RT_BUILD_MEMPROF=OFF"]
    end
    
    subgraph "Build Outputs"
        DFSAN_LIB["libclang_rt.dfsan-x86_64.a"]
        PASS_PLUGIN["libPolytrackerPass.so"]
    end
    
    LLVM_CONFIG --> PASS_CONFIG
    LLVM_INCLUDES --> PASS_CONFIG
    LLVM_LIBS --> PASS_CONFIG
    LLVM_DEFS --> PASS_CONFIG
    
    PASS_CONFIG --> NO_RTTI
    PASS_CONFIG --> LLVM_VERSIONS
    
    DFSAN_ONLY --> DFSAN_LIB
    DISABLE_BUILTINS --> DFSAN_LIB
    DISABLE_CRT --> DFSAN_LIB
    DISABLE_PROFILE --> DFSAN_LIB
    DISABLE_XRAY --> DFSAN_LIB
    DISABLE_FUZZER --> DFSAN_LIB
    DISABLE_MEMPROF --> DFSAN_LIB
    
    PASS_CONFIG --> PASS_PLUGIN
```

**LLVM Pass Plugin Architecture**

The LLVM pass system is configured through a plugin architecture that registers multiple analysis passes:

| Pass Name | Plugin ID | Purpose |
|-----------|-----------|---------|
| `DataFlowSanitizerPass` | `pt-dfsan` | DataFlowSanitizer instrumentation |
| `TaintTrackingPass` | `pt-taint` | Taint source/sink instrumentation |
| `RemoveFnAttrsPass` | `pt-rm-fn-attr` | Function attribute cleanup |
| `FunctionTracingPass` | `pt-ftrace` | Function entry/exit tracing |
| `TaintedControlFlowPass` | `pt-tcf` | Control flow logging |

Sources: [polytracker/src/CMakeLists.txt:1-26](), [polytracker/src/CMakeLists.txt:18-26](), [polytracker/src/passes/pass_plugin.cpp:18-52]()

## Docker Multi-Stage Build Process

The Docker build process implements a complex multi-stage build to handle the different libc++ requirements and LLVM toolchain setup.

```mermaid
graph TB
    subgraph "Stage 1: Base Environment"
        BASE["FROM ubuntu:jammy as base"]
        APT_DEPS["ninja-build, python3-pip, clang-12, cmake, git"]
        PIP_DEPS["pytest, blight"]
        GLLVM["GO111MODULE=off go get gllvm"]
        ALTERNATIVES["update-alternatives for clang-12"]
    end
    
    subgraph "Stage 2: LLVM Sources"
        LLVM_SOURCES["FROM base as llvm-sources"]
        CLONE_LLVM["git clone llvmorg-13.0.0"]
    end
    
    subgraph "Stage 3: Clean libc++"
        CLEAN_LIBCXX["FROM llvm-sources as clean-libcxx"]
        WLLVM_BC_STORE_CLEAN["/cxx_clean_bitcode"]
        CMAKE_CLEAN["cmake with gclang/gclang++"]
        INSTALL_CLEAN["/cxx_lib/clean_build"]
    end
    
    subgraph "Stage 4: Poly libc++"
        POLY_LIBCXX["FROM clean-libcxx as poly-libcxx"]
        WLLVM_BC_STORE_POLY["/cxx_poly_bitcode"]
        CMAKE_POLY["cmake with ABI_VERSION=2"]
        INSTALL_POLY["/cxx_lib/poly_build"]
    end
    
    subgraph "Stage 5: PolyTracker"
        POLYTRACKER["FROM poly-libcxx as polytracker"]
        PIP_INSTALL["pip3 install /polytracker"]
        CMAKE_POLYTRACKER["cmake polytracker build"]
        INSTALL_PT["/polytracker-install"]
    end
    
    BASE --> LLVM_SOURCES
    LLVM_SOURCES --> CLEAN_LIBCXX
    CLEAN_LIBCXX --> POLY_LIBCXX
    POLY_LIBCXX --> POLYTRACKER
    
    APT_DEPS --> ALTERNATIVES
    ALTERNATIVES --> GLLVM
    
    CLONE_LLVM --> CMAKE_CLEAN
    CMAKE_CLEAN --> INSTALL_CLEAN
    
    INSTALL_CLEAN --> CMAKE_POLY
    CMAKE_POLY --> INSTALL_POLY
    
    INSTALL_POLY --> CMAKE_POLYTRACKER
    CMAKE_POLYTRACKER --> INSTALL_PT
```

**Environment Variables and Paths**

The Docker build establishes several critical environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `DFSAN_LIB_PATH` | `/polytracker-install/lib/linux/libclang_rt.dfsan-x86_64.a` | DFSan runtime library |
| `CXX_LIB_PATH` | `/cxx_lib` | libc++ installation root |
| `COMPILER_DIR` | `/polytracker-install/share/polytracker` | PolyTracker tools directory |
| `WLLVM_BC_STORE` | `/project_bitcode` | User project bitcode storage |
| `WLLVM_ARTIFACT_STORE` | `/project_artifacts` | User project artifacts |

Sources: [Dockerfile:1-138](), [Dockerfile:55-105](), [Dockerfile:106-138]()

## Python Build Integration

The Python package build system integrates with the C++ components through setuptools and version extraction from C++ headers.

```mermaid
graph LR
    subgraph "Version Management"
        POLYTRACKER_H["polytracker/include/polytracker/polytracker.h"]
        VERSION_MAJOR["#define POLYTRACKER_VERSION_MAJOR"]
        VERSION_MINOR["#define POLYTRACKER_VERSION_MINOR"]  
        VERSION_REVISION["#define POLYTRACKER_VERSION_REVISION"]
        VERSION_SUFFIX["#define POLYTRACKER_VERSION_SUFFIX"]
    end
    
    subgraph "Python Setup"
        SETUP_PY["setup.py"]
        VERSION_FUNC["polytracker_version()"]
        VERSION_STRING["polytracker_version_string()"]
        CONSOLE_SCRIPTS["polytracker = polytracker.__main__:main"]
    end
    
    subgraph "Build Commands"
        BUILD_PY["polytracker/build.py"]
        BUILD_CMD["Build"]
        EXTRACT_BC["ExtractBitcode"]
        OPT_BC["OptimizeBitcode"]
        INSTRUMENT_BC["InstrumentBitcode"]
        LOWER_BC["LowerBitcode"]
        INSTRUMENT_TARGETS["InstrumentTargets"]
    end
    
    POLYTRACKER_H --> VERSION_FUNC
    VERSION_MAJOR --> VERSION_FUNC
    VERSION_MINOR --> VERSION_FUNC
    VERSION_REVISION --> VERSION_FUNC
    VERSION_SUFFIX --> VERSION_FUNC
    
    VERSION_FUNC --> VERSION_STRING
    VERSION_STRING --> SETUP_PY
    CONSOLE_SCRIPTS --> SETUP_PY
    
    BUILD_PY --> BUILD_CMD
    BUILD_PY --> EXTRACT_BC
    BUILD_PY --> OPT_BC
    BUILD_PY --> INSTRUMENT_BC
    BUILD_PY --> LOWER_BC
    BUILD_PY --> INSTRUMENT_TARGETS
```

**Build Command Environment Dependencies**

The Python build commands rely on several environment variables that must be configured:

| Environment Variable | Required Path | Purpose |
|---------------------|---------------|---------|
| `COMPILER_DIR` | PolyTracker installation share directory | Pass plugins and ABI lists |
| `CXX_LIB_PATH` | libc++ build directories | Clean and poly libc++ libraries |
| `DFSAN_LIB_PATH` | DFSan runtime library | DataFlowSanitizer runtime linking |
| `WLLVM_ARTIFACT_STORE` | Artifact storage directory | Blight build artifact storage |
| `WLLVM_BC_STORE` | Bitcode storage directory | LLVM bitcode extraction |

Sources: [setup.py:24-85](), [polytracker/build.py:24-30](), [polytracker/build.py:249-448]()

## Build Targets and Installation Layout

PolyTracker's installation creates a structured directory layout with specific locations for different component types.

```mermaid
graph TB
    subgraph "Installation Prefix Structure"
        PREFIX["${CMAKE_INSTALL_PREFIX}"]
        BIN_DIR["bin/"]
        SHARE_DIR["share/polytracker/"]
    end
    
    subgraph "Share Directory Contents"
        BIN_SHARE["bin/poly-link.py"]
        LIB_SHARE["lib/libPolytracker.a"]
        PASS_SHARE["pass/libPolytrackerPass.so"]
        ABI_SHARE["abi_lists/*.txt"]
        TESTS_SHARE["tests/"]
        TRACK_SHARE["track/"]
    end
    
    subgraph "Symlinks"
        POLY_LINK_SYM["bin/poly-link -> ../share/polytracker/bin/poly-link.py"]
    end
    
    subgraph "CMake Directory Variables"
        POLYTRACK_BIN_DIR["POLYTRACK_BIN_DIR"]
        POLYTRACK_LIB_DIR["POLYTRACK_LIB_DIR"]
        POLYTRACK_PASS_DIR["POLYTRACK_PASS_DIR"]
        POLYTRACK_RULE_DIR["POLYTRACK_RULE_DIR"]
        POLYTRACK_TESTS_DIR["POLYTRACK_TESTS_DIR"]
        POLYTRACK_TRACK_LIB_DIR["POLYTRACK_TRACK_LIB_DIR"]
    end
    
    PREFIX --> BIN_DIR
    PREFIX --> SHARE_DIR
    
    SHARE_DIR --> BIN_SHARE
    SHARE_DIR --> LIB_SHARE
    SHARE_DIR --> PASS_SHARE
    SHARE_DIR --> ABI_SHARE
    SHARE_DIR --> TESTS_SHARE
    SHARE_DIR --> TRACK_SHARE
    
    BIN_DIR --> POLY_LINK_SYM
    BIN_SHARE --> POLY_LINK_SYM
    
    POLYTRACK_BIN_DIR --> BIN_SHARE
    POLYTRACK_LIB_DIR --> LIB_SHARE
    POLYTRACK_PASS_DIR --> PASS_SHARE
    POLYTRACK_RULE_DIR --> ABI_SHARE
    POLYTRACK_TESTS_DIR --> TESTS_SHARE
    POLYTRACK_TRACK_LIB_DIR --> TRACK_SHARE
```

**Core Build Targets**

| Target | Type | Location | Purpose |
|--------|------|----------|---------|
| `Polytracker` | Static Library | `lib/libPolytracker.a` | Runtime taint tracking |
| `PolytrackerPass` | Shared Library | `pass/libPolytrackerPass.so` | LLVM analysis passes |
| `dfsan` | Static Library | `lib/linux/libclang_rt.dfsan-x86_64.a` | DataFlowSanitizer runtime |
| `tests-taintdag` | Executable | Unit test runner | TDAG component testing |

**ABI Lists and Configuration Files**

The build system installs several ABI (Application Binary Interface) lists that control instrumentation behavior:

- `dfsan_abilist.txt` - DataFlowSanitizer ignore list
- `polytracker_abilist.txt` - Core PolyTracker ignore list  
- Library-specific lists: `fontconfig`, `freetype`, `gmp`, `libz`, `ssl`, `xml2`

Sources: [CMakeLists.txt:11-17](), [polytracker/CMakeLists.txt:4-23](), [polytracker/custom_abi/CMakeLists.txt:1-11](), [unittests/src/taintdag/CMakeLists.txt:1-32]()

## PolyTracker Runtime Library Build

The core PolyTracker runtime library combines multiple source components and requires specific compilation flags for proper LLVM integration.

```mermaid
graph LR
    subgraph "Source Components"
        POLYTRACKER_SOURCES["polytracker/main.cpp, polytracker/polytracker.cpp"]
        TAINT_SOURCES["taint_sources/*.cpp"]
        TAINTDAG_SOURCES["taintdag/*.cpp"]
    end
    
    subgraph "Taint Sources Detail"
        TAINT_SOURCES_CPP["taint_sources.cpp"]
        STRING_TAINTS["string_taints.cpp"]
        MEMORY_TAINTS["memory_taints.cpp"] 
        WRITE_TAINTS["write_taints.cpp"]
        ARGV_CPP["argv.cpp"]
    end
    
    subgraph "TDAG Sources Detail"
        ENCODING_CPP["encoding.cpp"]
        ERROR_CPP["error.cpp"]
        POLYTRACKER_CPP["polytracker.cpp"]
        PRINT_CPP["print.cpp"]
        FNMAPPING_CPP["fnmapping.cpp"]
        FNTRACE_CPP["fntrace.cpp"]
        UTIL_CPP["util.cpp"]
    end
    
    subgraph "Compilation Configuration"
        STDLIB_LIBCXX["-stdlib=libc++"]
        NO_EXCEPTIONS["-fno-exceptions"]
        NO_RTTI["-fno-rtti"]
        WALL_WERROR["-Wall -Werror"]
        XRAY_INSTRUMENT["-fxray-instrument (optional)"]
        PIC["POSITION_INDEPENDENT_CODE ON"]
    end
    
    subgraph "Dependencies"
        CXX_LIB_PATH["CXX_LIB_PATH/include/c++/v1"]
        COMPILER_RT_INCLUDE["compiler-rt/include"]
        SPDLOG["spdlog::spdlog_header_only"]
        LIBCXX["c++"]
    end
    
    POLYTRACKER_SOURCES --> TAINT_SOURCES_CPP
    POLYTRACKER_SOURCES --> STRING_TAINTS
    POLYTRACKER_SOURCES --> MEMORY_TAINTS
    POLYTRACKER_SOURCES --> WRITE_TAINTS
    POLYTRACKER_SOURCES --> ARGV_CPP
    
    TAINT_SOURCES --> ENCODING_CPP
    TAINT_SOURCES --> ERROR_CPP
    TAINT_SOURCES --> POLYTRACKER_CPP
    TAINT_SOURCES --> PRINT_CPP
    TAINT_SOURCES --> FNMAPPING_CPP
    TAINT_SOURCES --> FNTRACE_CPP
    TAINT_SOURCES --> UTIL_CPP
    
    TAINTDAG_SOURCES --> STDLIB_LIBCXX
    ENCODING_CPP --> NO_EXCEPTIONS
    ERROR_CPP --> NO_RTTI
    POLYTRACKER_CPP --> WALL_WERROR
    PRINT_CPP --> PIC
    
    FNMAPPING_CPP --> CXX_LIB_PATH
    FNTRACE_CPP --> COMPILER_RT_INCLUDE
    UTIL_CPP --> SPDLOG
    ARGV_CPP --> LIBCXX
```

The runtime library uses conditional XRay instrumentation controlled by the `XRAY_ON` CMake variable, which adds `-fxray-instrument -fxray-instruction-threshold=1` compilation flags when enabled.

Sources: [polytracker/src/CMakeLists.txt:28-66]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_argv.py](tests/test_argv.py)
- [tests/test_control_flow.c](tests/test_control_flow.c)
- [tests/test_fntrace.cpp](tests/test_fntrace.cpp)
- [tests/test_fntrace.py](tests/test_fntrace.py)
- [tests/test_grammar_extraction_native.py](tests/test_grammar_extraction_native.py)
- [tests/test_grammar_extraction_python.py](tests/test_grammar_extraction_python.py)
- [tests/test_tdag.cpp](tests/test_tdag.cpp)
- [tests/test_tdag.py](tests/test_tdag.py)

</details>



This page documents PolyTracker's comprehensive testing framework, covering test infrastructure, test categories, and how to run and extend the test suite. The testing framework validates both the instrumentation system and analysis capabilities using pytest with custom fixtures and markers.

For information about the build system used in testing, see [Build System Details](#8.1). For details about the CI/CD infrastructure that runs these tests, see [CI/CD and Release Process](#8.3).

## Test Infrastructure Overview

PolyTracker's testing framework is built on pytest with custom extensions to support program instrumentation and trace analysis testing. The framework consists of three main components: test infrastructure, instrumented test programs, and analysis verification.

```mermaid
graph TB
    subgraph "Test Infrastructure"
        PYTEST["pytest Framework"]
        FIXTURES["Custom Fixtures"]
        MARKERS["Custom Markers"]
        ENV["Environment Setup"]
    end
    
    subgraph "Test Programs"
        C_PROGS["C Test Programs"]
        CPP_PROGS["C++ Test Programs"]
        MOCK_TRACE["Mock Trace System"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        ANALYSIS["Analysis Tests"]
        GRAMMAR["Grammar Tests"]
    end
    
    subgraph "Test Execution"
        INSTRUMENT["Program Instrumentation"]
        TRACE_GEN["Trace Generation"]
        ANALYSIS_VERIFY["Analysis Verification"]
    end
    
    PYTEST --> FIXTURES
    PYTEST --> MARKERS
    FIXTURES --> ENV
    
    MARKERS --> C_PROGS
    MARKERS --> CPP_PROGS
    FIXTURES --> MOCK_TRACE
    
    C_PROGS --> INSTRUMENT
    CPP_PROGS --> INSTRUMENT
    MOCK_TRACE --> ANALYSIS
    
    INSTRUMENT --> TRACE_GEN
    TRACE_GEN --> ANALYSIS_VERIFY
    
    UNIT --> ANALYSIS_VERIFY
    INTEGRATION --> ANALYSIS_VERIFY
    ANALYSIS --> ANALYSIS_VERIFY
    GRAMMAR --> ANALYSIS_VERIFY
```

**Sources:** [tests/test_tdag.py:1-190](), [tests/test_grammar_extraction_python.py:1-464](), [tests/test_fntrace.py:1-26]()

## Custom Test Markers and Fixtures

### Program Trace Marker

The `@pytest.mark.program_trace` decorator is the core testing mechanism for integration tests. This marker automatically instruments test programs and generates traces for analysis.

```mermaid
graph LR
    subgraph "Test Marking"
        MARKER["@pytest.mark.program_trace"]
        PROG_NAME["Program Name"]
        INPUT_DATA["Input Data"]
    end
    
    subgraph "Test Execution"
        INSTRUMENT["Instrument Program"]
        RUN["Execute Program"]
        COLLECT["Collect Traces"]
    end
    
    subgraph "Test Function"
        TRACE_PARAM["program_trace: ProgramTrace"]
        INPUT_PARAM["input_file: Path"]
        ASSERTIONS["Test Assertions"]
    end
    
    MARKER --> PROG_NAME
    MARKER --> INPUT_DATA
    
    PROG_NAME --> INSTRUMENT
    INPUT_DATA --> RUN
    INSTRUMENT --> RUN
    RUN --> COLLECT
    
    COLLECT --> TRACE_PARAM
    INPUT_DATA --> INPUT_PARAM
    TRACE_PARAM --> ASSERTIONS
    INPUT_PARAM --> ASSERTIONS
```

**Sources:** [tests/test_tdag.py:8-190](), [tests/test_fntrace.py:9-26](), [tests/test_argv.py:12-55]()

### Environment Configuration

Tests can configure environment variables through fixtures to control instrumentation behavior:

| Environment Variable | Purpose | Test Usage |
|---------------------|---------|------------|
| `POLYTRACKER_TAINT_ARGV` | Enable argument tainting | [tests/test_argv.py:9]() |

**Sources:** [tests/test_argv.py:7-10]()

## Test Program Categories

### TDAG Analysis Tests

The primary test suite validates TDAG file generation and analysis through [tests/test_tdag.cpp](), which exercises various taint tracking scenarios:

| Test Function | Purpose | Key Assertions |
|---------------|---------|----------------|
| `test_tdfile` | Basic TDAG structure | Label count, node types, file descriptors |
| `test_td_taint_forest` | Taint forest analysis | Node relationships, control flow effects |
| `test_input_output_mapping` | I/O byte mapping | Input-to-output correspondences |
| `test_cavity_detection` | Unused input detection | Cavity regions identification |
| `test_output_taints` | Output taint tracking | Taint label propagation |

**Sources:** [tests/test_tdag.py:8-190](), [tests/test_tdag.cpp:1-52]()

### Function Tracing Tests

Function call tracing is validated using [tests/test_fntrace.cpp](), which tests recursive function calls:

```mermaid
graph TB
    subgraph "test_fntrace.cpp"
        MAIN["main()"]
        FACTORIAL["factorial(int n)"]
        RECURSIVE["Recursive Calls"]
    end
    
    subgraph "Test Validation"
        FN_HEADERS["Function Headers"]
        ENTRY_EXIT["Entry/Exit Events"]
        EVENT_COUNT["Event Counting"]
    end
    
    MAIN --> FACTORIAL
    FACTORIAL --> RECURSIVE
    RECURSIVE --> FACTORIAL
    
    FACTORIAL --> FN_HEADERS
    RECURSIVE --> ENTRY_EXIT
    ENTRY_EXIT --> EVENT_COUNT
```

**Sources:** [tests/test_fntrace.py:9-26](), [tests/test_fntrace.cpp:1-13]()

### Grammar Extraction Tests

Grammar extraction testing uses two approaches:

1. **Mock-based Testing**: [tests/test_grammar_extraction_python.py]() implements a complete mock tracing system with `Tracer`, `TracedEvent`, and related classes
2. **Native Testing**: [tests/test_grammar_extraction_native.py]() (currently skipped) tests real program traces

The mock system simulates parsing a simple S-expression-like language to test grammar extraction algorithms:

```mermaid
graph TB
    subgraph "Mock Trace System"
        TRACER["Tracer Class"]
        FUNC_ENTRY["TracedFunctionEntry"]
        BB_ENTRY["TracedBasicBlockEntry"]
        FUNC_RETURN["TracedFunctionReturn"]
    end
    
    subgraph "Parser Functions"
        PARSE_PARENS["parse_parens()"]
        PARSE_LIST["parse_list()"]
        PARSE_TERMINAL["parse_terminal()"]
        PARSE_STRING["parse_string()"]
        PARSE_INT["parse_int()"]
    end
    
    subgraph "Grammar Pipeline"
        TRACE_TO_TREE["trace_to_non_generalized_tree()"]
        TREE_TO_GRAMMAR["parse_tree_to_grammar()"]
        SIMPLIFY["Grammar Simplification"]
    end
    
    TRACER --> FUNC_ENTRY
    TRACER --> BB_ENTRY
    TRACER --> FUNC_RETURN
    
    PARSE_PARENS --> PARSE_LIST
    PARSE_LIST --> PARSE_TERMINAL
    PARSE_TERMINAL --> PARSE_STRING
    PARSE_TERMINAL --> PARSE_INT
    
    TRACER --> TRACE_TO_TREE
    TRACE_TO_TREE --> TREE_TO_GRAMMAR
    TREE_TO_GRAMMAR --> SIMPLIFY
```

**Sources:** [tests/test_grammar_extraction_python.py:164-464](), [tests/test_grammar_extraction_native.py:1-21]()

## Test Data and Verification

### TDAG Structure Validation

Tests verify TDAG file structure through systematic checking of internal components:

| Component | Test Method | Expected Values |
|-----------|-------------|-----------------|
| Label Count | `tdfile.label_count` | 14 (8 source + 5 unions/ranges + zero-label) |
| Node Types | `tdfile.decode_node()` | `TDUntaintedNode`, `TDSourceNode`, `TDRangeNode` |
| File Descriptors | `len(tdfile.fd_headers)` | 2 |
| Sink Count | `len(list(tdfile.sinks))` | 6 |

**Sources:** [tests/test_tdag.py:12-35]()

### Input/Output Mapping Verification

The framework validates byte-level input-to-output mappings with specific offset tracking:

```mermaid
graph LR
    subgraph "Input Offsets"
        I0["Input[0]"]
        I1["Input[1]"]
        I2["Input[2]"]
        I3["Input[3]"]
        I4["Input[4]"]
        I7["Input[7]"]
    end
    
    subgraph "Output Offsets"
        O0["Output[0]"]
        O1["Output[1]"]
        O2["Output[2]"]
        O3["Output[3]"]
        O4["Output[4]"]
        O5["Output[5]"]
    end
    
    I0 --> O0
    I0 --> O1
    I0 --> O2
    I0 --> O3
    I0 --> O4
    
    I1 --> O0
    I1 --> O1
    I1 --> O2
    I1 --> O3
    
    I2 --> O0
    I2 --> O1
    I2 --> O2
    I2 --> O3
    
    I3 --> O0
    I3 --> O1
    I3 --> O2
    I3 --> O3
    
    I4 --> O5
    I7 --> O4
```

**Sources:** [tests/test_tdag.py:69-109]()

## Running Tests

### Basic Test Execution

```bash
# Run all tests
pytest tests/

# Run specific test categories
pytest tests/test_tdag.py
pytest tests/test_grammar_extraction_python.py

# Run with verbose output
pytest -v tests/
```

### Test Configuration

Tests require proper environment setup and may need specific PolyTracker build configurations. The test infrastructure automatically handles:

- Program instrumentation
- Input file generation
- Trace collection
- Cleanup of temporary files

**Sources:** [tests/test_tdag.py:138-139](), [tests/test_argv.py:7-10]()

## Adding New Tests

### Integration Test Pattern

To add new integration tests that instrument programs:

1. Create a test program (C/C++) that exercises specific functionality
2. Use the `@pytest.mark.program_trace` decorator with the program name
3. Accept `program_trace: ProgramTrace` parameter in your test function
4. Add assertions to verify expected trace properties

### Unit Test Pattern

For unit tests of analysis components:

1. Create mock data or use existing TDAG files
2. Instantiate analysis classes directly
3. Verify expected behavior and outputs

**Sources:** [tests/test_tdag.py:8-190](), [tests/test_grammar_extraction_python.py:427-464]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add_to_project.yml](.github/workflows/add_to_project.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish_docs.yml](.github/workflows/publish_docs.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [build_in_docker/cavity_results.py](build_in_docker/cavity_results.py)

</details>



This document describes PolyTracker's continuous integration, continuous deployment (CI/CD), and release management processes. It covers the automated workflows that build, test, and publish PolyTracker components including Docker images, Python packages, and documentation.

For information about the build system used during development, see [Build System Details](#8.1). For details about running tests locally, see [Testing Framework](#8.2).

## CI/CD Pipeline Overview

PolyTracker uses GitHub Actions for all CI/CD operations, with workflows that handle building, testing, and releasing multiple artifacts. The pipeline is designed around Docker-based builds to ensure reproducible environments and supports both development workflows and production releases.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        PUSH["Push to master"]
        TAG["Tag Push"]
        RELEASE["GitHub Release"]
    end
    
    subgraph "Build Workflows"
        BUILD["build.yml"]
        BUILDJOB["build_linux"]
        TESTJOB["run_tests"]
        EXAMPLEJOB["build_example"]
    end
    
    subgraph "Release Workflows"
        DOCS["publish_docs.yml"]
        PYPI["pythonpublish.yml"]
        PROJECT["add_to_project.yml"]
    end
    
    subgraph "Artifacts"
        DOCKER["Docker Images"]
        PYTHON["PyPI Package"]
        GHPAGES["GitHub Pages Docs"]
        EXAMPLES["Demo Images"]
    end
    
    PR --> BUILD
    PUSH --> BUILD
    PUSH --> DOCS
    TAG --> BUILD
    TAG --> DOCS
    RELEASE --> PYPI
    
    BUILD --> BUILDJOB
    BUILDJOB --> TESTJOB
    BUILDJOB --> EXAMPLEJOB
    
    BUILDJOB --> DOCKER
    EXAMPLEJOB --> EXAMPLES
    DOCS --> GHPAGES
    PYPI --> PYTHON
```

Sources: [.github/workflows/build.yml:1-100](), [.github/workflows/publish_docs.yml:1-75](), [.github/workflows/pythonpublish.yml:1-32](), [.github/workflows/add_to_project.yml:1-21]()

## Build and Test Workflow

The primary build workflow is defined in `build.yml` and executes on every pull request, push to master, and tag creation. It follows a three-stage process: build, test, and example builds.

### Build Workflow Jobs

```mermaid
graph TB
    subgraph "build_linux Job"
        CHECKOUT["actions/checkout@v3"]
        BUILDX["docker/setup-buildx-action@v2"]
        DOCKERBUILD["docker/build-push-action@v4"]
        UPLOAD["actions/upload-artifact@v4"]
    end
    
    subgraph "run_tests Job"
        DOWNLOAD["actions/download-artifact@v4"]
        LOAD["docker load"]
        PYTEST["pytest /polytracker/tests"]
    end
    
    subgraph "build_example Job"
        MATRIX["Matrix: mupdf, poppler, qpdf"]
        EXAMPLEBUILD["Build Demo Dockerfiles"]
    end
    
    CHECKOUT --> BUILDX
    BUILDX --> DOCKERBUILD
    DOCKERBUILD --> UPLOAD
    
    UPLOAD --> DOWNLOAD
    DOWNLOAD --> LOAD
    LOAD --> PYTEST
    
    UPLOAD --> MATRIX
    MATRIX --> EXAMPLEBUILD
    
    DOCKERBUILD -.-> |"trailofbits/polytracker:latest"| LOAD
    EXAMPLEBUILD -.-> |"polytracker-demo-*:latest"| MATRIX
```

### Build Process Details

The build process creates the main PolyTracker Docker image and runs comprehensive tests:

| Job | Purpose | Timeout | Dependencies |
|-----|---------|---------|--------------|
| `build_linux` | Build main Docker image | 32 minutes | None |
| `run_tests` | Execute pytest test suite | 32 minutes | `build_linux` |
| `build_example` | Build demo applications | 32 minutes | `build_linux` |

The `build_linux` job performs these steps:
1. Checks out repository with submodules ([.github/workflows/build.yml:23-27]())
2. Sets up Docker Buildx for advanced build features ([.github/workflows/build.yml:29-30]())
3. Builds and exports the Docker image ([.github/workflows/build.yml:32-37]())
4. Uploads the image as a workflow artifact ([.github/workflows/build.yml:39-43]())

The `run_tests` job downloads the built image and executes the test suite using `pytest /polytracker/tests` inside the Docker container ([.github/workflows/build.yml:60-64]()).

Sources: [.github/workflows/build.yml:17-65]()

### Example Builds

The `build_example` job uses a matrix strategy to build multiple demo applications in parallel:

```mermaid
graph LR
    subgraph "Matrix Strategy"
        MUPDF["mupdf"]
        POPPLER["poppler"] 
        QPDF["qpdf"]
    end
    
    subgraph "Build Process"
        CONTEXT["examples/ context"]
        DOCKERFILE["Dockerfile-*.demo"]
        OUTPUT["trailofbits/polytracker-demo-*"]
    end
    
    MUPDF --> CONTEXT
    POPPLER --> CONTEXT
    QPDF --> CONTEXT
    
    CONTEXT --> DOCKERFILE
    DOCKERFILE --> OUTPUT
```

Each example builds using `examples/Dockerfile-${{ matrix.example }}.demo` and produces images tagged as `trailofbits/polytracker-demo-${{ matrix.example }}:latest` ([.github/workflows/build.yml:66-100]()).

Sources: [.github/workflows/build.yml:66-100]()

## Release Workflows

PolyTracker has separate automated workflows for publishing documentation and Python packages, each triggered by different events.

### Documentation Publishing

The documentation workflow (`publish_docs.yml`) publishes Sphinx-generated documentation to GitHub Pages:

```mermaid
graph TB
    subgraph "Triggers"
        MASTERPUSH["Push to master"]
        TAGPUSH["Tag push (v*)"]
    end
    
    subgraph "Documentation Build"
        SETUPPY["Setup Python 3.x"]
        INSTALLDEPS["pip install .[dev]"]
        BUILDDOCS["make html"]
    end
    
    subgraph "GitHub Pages Deployment"
        CHECKOUTGH["Checkout gh-pages"]
        COPYFILES["Copy _build/html/*"]
        SYMLINK["Create 'latest' symlink"]
        COMMIT["Commit changes"]
        PUSH["Push to gh-pages"]
    end
    
    MASTERPUSH --> SETUPPY
    TAGPUSH --> SETUPPY
    
    SETUPPY --> INSTALLDEPS
    INSTALLDEPS --> BUILDDOCS
    BUILDDOCS --> CHECKOUTGH
    CHECKOUTGH --> COPYFILES
    COPYFILES --> SYMLINK
    SYMLINK --> COMMIT
    COMMIT --> PUSH
```

The workflow creates versioned documentation directories and maintains a `latest` symlink for master branch builds ([.github/workflows/publish_docs.yml:59-65]()).

Sources: [.github/workflows/publish_docs.yml:1-75]()

### PyPI Package Publishing

Python package releases are automated through `pythonpublish.yml`, which triggers on GitHub release creation:

```mermaid
graph TB
    subgraph "Release Trigger"
        GHRELEASE["GitHub Release Published"]
    end
    
    subgraph "Package Build"
        SETUPPY3["Setup Python 3.x"]
        INSTALLDEPS["pip install setuptools wheel twine"]
        BUILD["python setup.py sdist bdist_wheel"]
    end
    
    subgraph "PyPI Upload"
        SECRETS["TWINE_USERNAME/PASSWORD"]
        UPLOAD["twine upload dist/*"]
    end
    
    GHRELEASE --> SETUPPY3
    SETUPPY3 --> INSTALLDEPS
    INSTALLDEPS --> BUILD
    BUILD --> SECRETS
    SECRETS --> UPLOAD
```

The workflow builds both source distributions (`sdist`) and wheel distributions (`bdist_wheel`) before uploading to PyPI using stored credentials ([.github/workflows/pythonpublish.yml:25-31]()).

Sources: [.github/workflows/pythonpublish.yml:1-32]()

## Docker Image Management

PolyTracker's Docker images are central to the CI/CD process, serving both as build artifacts and runtime environments.

### Image Tagging Strategy

| Image | Tag | Purpose | Build Trigger |
|-------|-----|---------|---------------|
| `trailofbits/polytracker` | `latest` | Main development image | Every build |
| `trailofbits/polytracker-demo-mupdf` | `latest` | MuPDF analysis demo | Every build |
| `trailofbits/polytracker-demo-poppler` | `latest` | Poppler analysis demo | Every build |
| `trailofbits/polytracker-demo-qpdf` | `latest` | QPDF analysis demo | Every build |

The main image is built from the repository root using the default `Dockerfile`, while demo images use specialized Dockerfiles in the `examples/` directory ([.github/workflows/build.yml:96-99]()).

### Build Configuration

Docker builds use Docker Buildx for enhanced functionality and are configured with:
- Context: Repository root for main image, `examples/` for demos
- Build outputs: Image export to tar for artifact storage
- Submodule inclusion for complete source checkout

Sources: [.github/workflows/build.yml:29-37](), [.github/workflows/build.yml:93-99]()

## Contribution Workflow

New contributions automatically integrate with project management through the `add_to_project.yml` workflow.

### Automatic Project Integration

```mermaid
graph LR
    subgraph "GitHub Events"
        ISSUE["Issue Opened"]
        PR["Pull Request Opened"]
    end
    
    subgraph "Project Management"
        ACTION["actions/add-to-project@v0.3.0"]
        PROJECT["GitHub Project #12"]
        TOKEN["ADD_TO_PROJECT_PAT"]
    end
    
    ISSUE --> ACTION
    PR --> ACTION
    ACTION --> TOKEN
    TOKEN --> PROJECT
```

This workflow automatically adds new issues and pull requests to the TrailofBits organization project board using a personal access token for authentication ([.github/workflows/add_to_project.yml:17-20]()).

Sources: [.github/workflows/add_to_project.yml:1-21]()

## Workflow Configuration

All workflows share common configuration patterns for reliability and security.

### Environment Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| Runner OS | `ubuntu-22.04` | Consistent Linux environment |
| Timeout | 32 minutes | Prevent hung builds |
| Python Version | `3.x` | Latest Python 3 release |
| Checkout Depth | 1 | Minimal git history |

### Security Configuration

- PyPI credentials stored as repository secrets (`PYPI_USERNAME`, `PYPI_PASSWORD`)
- GitHub Pages deployment uses `contents: write` permission ([.github/workflows/publish_docs.yml:15-17]())
- Project management uses dedicated PAT (`ADD_TO_PROJECT_PAT`)

### Artifact Management

Build artifacts are managed through GitHub Actions artifact storage:
- Docker images exported as tar files for inter-job sharing
- 60-day default retention for build artifacts
- Artifact naming follows descriptive patterns (`polytracker docker image`)

Sources: [.github/workflows/build.yml:39-43](), [.github/workflows/build.yml:51-55](), [.github/workflows/publish_docs.yml:15-17](), [.github/workflows/pythonpublish.yml:26-28]()